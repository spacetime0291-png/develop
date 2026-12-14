"""Step 04 (Generasi 2.5 V3/V6): Build data-driven scene.json for Web-Native Motion Player.

Reads master_produksi_v3.csv, output/scripts_json/{episode_id}.json,
curriculum_specs/{SUBTES}.json (for companion_reference_table + rich pedagogy),
and web_player/lessons/{episode_id}/timeline.json (or synthesizes deterministic mock
timeline from blocks[] + pacing_matrix when --allow-mock-timeline is enabled).

When --run-cdp is passed, connects to Chrome CDP (:9222) as an AI Visual Director V6
to choreograph audio-synced templates, SVG props, custom prop_opts, and word-level
trigger cues from timeline.json sentences/words (cached in director_v6.json).

Outputs:
- web_player/lessons/{episode_id}/director_v6.json (when --run-cdp is used)
- web_player/lessons/{episode_id}/scene.json (validated via src/scene_linter.py)
- web_player/lessons/manifest.json
- Updates status_scene = "DONE" in master_produksi_v3.csv (unless --no-csv-update)
"""

from __future__ import annotations

import argparse
import difflib
import importlib.util
import json
import os
import random
import re
import sys
import time
from datetime import datetime
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.csv_manager import get_batch_rows, load_config, load_rows, update_row
from src.manifest_sync import sync_manifest_with_timelines
from src.scene_linter import (
    COMPONENT_VARIANTS,
    CONTENT_TEMPLATES,
    GEOMETRY_PRESETS,
    compact_text,
    sanitize_and_lint,
    validate_v10_scene,
)

try:
    from scripts.v10_compiler_bahasa import compile_bahasa_v10_scene, load_v10_blueprint
except ImportError:
    from v10_compiler_bahasa import compile_bahasa_v10_scene, load_v10_blueprint

SCRIPTS_JSON_DIR = PROJECT_ROOT / "output" / "scripts_json"
SPECS_DIR = PROJECT_ROOT / "curriculum_specs"
WEB_LESSONS_DIR = PROJECT_ROOT / "web_player" / "lessons"

SVG_PROP_NAMES = (
    "cafe_neon_scene",
    "cracking_bridge",
    "paradox_clash",
    "tipping_balance",
    "target_bullseye",
    "venn_glow",
    "filter_funnel_dots",
    "bike_pollution_scene",
    "coord_plane_curve",
    "bar_chart_animated",
    "geometry_measure",
    "equation_machine",
    "number_line_hop",
    "ratio_beaker_scale",
    "data_table_scanner",
    "red_pen_proofread",
    "word_magnet_blocks",
    "magnifying_scan",
    "split_mirror_fix",
    "punctuation_gates",
    "trap_stamp_card",
    "open_book_glow",
    "highlighter_sweep_doc",
    "evidence_web",
    "compass_context",
    "chain_cause_effect",
    "step_stairs_climb",
    "quiz_context_badge",
    "ear_vs_eye_trap",
    "eyd_four_pillars",
    "proofread_workbench",
    "contrast_radar_lens",
    "medical_quiz_scene",
    "affix_position_map",
    "kpts_morph_forge",
    "action_direction_lab",
    "surgery_workbench_affix",
    "trap_meaning_duel",
    "survey_farm_quiz_scene",
    "affix_hook_trio",
    "eyd_vowel_consonant_lens",
    "eyd_table_bridge",
    "affix_table_bridge",
    "napas_izin_radar",
    "research_vs_recite_duel",
    "checklist_shield_radar",
)
SVG_PROP_SET = frozenset(SVG_PROP_NAMES)
STRIP_FRIENDLY_COMPARE_PROPS = (
    "red_pen_proofread",
    "split_mirror_fix",
    "trap_stamp_card",
    "equation_machine",
    "magnifying_scan",
    "word_magnet_blocks",
)

DEFAULT_SAMPLES = [
    "ppu-02-01-p1",
    "pbm-01-03",
]

QUIZ_VARIANT_BY_FORMAT = {
    "VERBAL_2OPT": "2opt",
    "PQ_4OPT": "pq_4opt",
    "DS_5OPT": "ds_5opt",
}


def _atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_name(f"{path.name}.tmp")
    try:
        with tmp_path.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise


def _split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", text or "").strip()
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    return [p.strip() for p in parts if p.strip()]


def _load_episode_spec(row: dict[str, str]) -> dict[str, Any] | None:
    subtes = row.get("subtes", "").strip().upper()
    ep_id = row.get("episode_id", "").strip()
    if not subtes or not ep_id:
        return None
    spec_path = SPECS_DIR / f"{subtes}.json"
    if not spec_path.exists():
        return None
    try:
        data = json.loads(spec_path.read_text(encoding="utf-8"))
        episodes = data.get("episodes", {})
        if isinstance(episodes, dict):
            return episodes.get(ep_id)
        for ep in episodes:
            if isinstance(ep, dict) and str(ep.get("episode_id", "")).strip() == ep_id:
                return ep
    except Exception:
        return None
    return None


def _get_transition_gap(from_role: str, to_role: str, profile: str, pacing_cfg: dict[str, Any]) -> float:
    prof_cfg = pacing_cfg.get(profile, pacing_cfg.get("A", {}))
    pauses = prof_cfg.get("pauses", {})
    rules = prof_cfg.get("transition_rules", [])
    for r in rules:
        fr = str(r.get("from_role", ""))
        tr = str(r.get("to_role", ""))
        if fr == from_role and (tr == to_role or tr == "*"):
            if r.get("inject") == "quiz_pause":
                return float(prof_cfg.get("quiz_pause_sec", 4.5 if profile == "A" else 5.0))
            pkey = str(r.get("pause_key", "default"))
            return float(pauses.get(pkey, pauses.get("default", 0.55)))
    return float(pauses.get("default", 0.55 if profile == "A" else 0.65))


def _synthesize_mock_timeline(
    episode_id: str,
    row: dict[str, str],
    script_data: dict[str, Any],
    config: dict[str, Any],
) -> dict[str, Any]:
    """Synthesize deterministic V3 timeline.json from blocks[] + pacing_matrix."""
    blocks = script_data.get("blocks", [])
    profile = row.get("pacing_profile", script_data.get("pacing_profile", "A")).strip().upper()
    if profile not in ("A", "B"):
        profile = "A"
    pacing_cfg = config.get("pacing_matrix", {})
    prof_cfg = pacing_cfg.get(profile, pacing_cfg.get("A", {}))
    quiz_pause_sec = float(prof_cfg.get("quiz_pause_sec", 4.5 if profile == "A" else 5.0))
    sec_per_word = 0.40 if profile == "A" else 0.44

    cursor = 0.18
    timeline_blocks: list[dict[str, Any]] = []
    sentences_out: list[dict[str, Any]] = []
    sent_idx = 0
    chapters_map: dict[int, dict[str, float]] = {}
    quiz_pause_info: dict[str, float] | None = None

    for idx, blk in enumerate(blocks):
        babak = int(blk.get("babak", 1))
        role = str(blk.get("role", "hook")).strip()
        text = str(blk.get("text", "")).strip()
        words = [w for w in text.split() if w]
        est_dur = max(1.4, round(len(words) * sec_per_word, 3))

        b_start = round(cursor, 3)
        b_end = round(b_start + est_dur, 3)

        if babak not in chapters_map:
            chapters_map[babak] = {"babak": babak, "start": b_start, "end": b_end}
        else:
            chapters_map[babak]["end"] = b_end

        mod_letter = "A" if babak <= 2 else ("B" if babak == 3 else "C")
        sents = _split_sentences(text) or [text]
        total_w = max(1, len(words))
        block_words_all: list[dict[str, Any]] = []
        s_cursor = b_start
        for s_text in sents:
            sw = [w for w in s_text.split() if w]
            s_dur = max(0.6, est_dur * (len(sw) / total_w))
            s_end = min(b_end, round(s_cursor + s_dur, 3))
            s_words: list[dict[str, Any]] = []
            sw_len = max(1, len(sw))
            w_step = (s_end - s_cursor) / sw_len
            for wi, w_tok in enumerate(sw):
                w_s = round(s_cursor + wi * w_step, 3)
                w_e = round(min(s_end, s_cursor + (wi + 0.92) * w_step), 3)
                w_obj = {"word": w_tok, "start": w_s, "end": max(w_s + 0.04, w_e)}
                s_words.append(w_obj)
                block_words_all.append(w_obj)
            sentences_out.append(
                {
                    "id": sent_idx,
                    "module": mod_letter,
                    "babak": babak,
                    "block_id": blk.get("id", f"b{idx+1}"),
                    "role": role,
                    "text": s_text,
                    "start": round(s_cursor, 3),
                    "end": round(s_end, 3),
                    "words": s_words,
                }
            )
            sent_idx += 1
            s_cursor = s_end

        timeline_blocks.append(
            {
                "id": blk.get("id", f"b{idx+1}"),
                "babak": babak,
                "role": role,
                "text": text,
                "start": b_start,
                "end": b_end,
                "words": block_words_all,
            }
        )

        next_role = str(blocks[idx + 1].get("role", "")).strip() if idx + 1 < len(blocks) else ""
        gap = _get_transition_gap(role, next_role, profile, pacing_cfg) if idx + 1 < len(blocks) else 0.45

        if role == "quiz_pause_cue":
            q_start = round(b_end + 0.05, 3)
            q_end = round(b_end + quiz_pause_sec, 3)
            quiz_pause_info = {
                "start": q_start,
                "end": q_end,
                "answer_start": q_end,
                "duration_sec": round(q_end - q_start, 3),
            }
            cursor = q_end
        else:
            cursor = round(b_end + gap, 3)

    total_dur = round(cursor, 3)
    chapters = [chapters_map[k] for k in sorted(chapters_map.keys())]
    mod_a_start = chapters_map.get(1, {}).get("start", 0.0)
    mod_a_end = chapters_map.get(2, chapters_map.get(1, {})).get("end", total_dur * 0.45)
    mod_b_start = chapters_map.get(3, {}).get("start", mod_a_end)
    mod_b_end = chapters_map.get(3, {}).get("end", total_dur * 0.7)
    mod_c_start = chapters_map.get(4, {}).get("start", mod_b_end)

    return {
        "episode_id": episode_id,
        "subbab_id": row.get("subbab_id", episode_id),
        "subtes": row.get("subtes", ""),
        "judul_episode": row.get("judul_episode", episode_id),
        "voice": row.get("voice", "Varo"),
        "pacing_profile": profile,
        "atempo": 0.96,
        "duration_sec": total_dur,
        "preview_only": True,
        "bgm_mixed": False,
        "quiz_pause": quiz_pause_info,
        "chapters": chapters,
        "modules": {
            "A": {"start": round(mod_a_start, 3), "end": round(mod_a_end, 3)},
            "B": {"start": round(mod_b_start, 3), "end": round(mod_b_end, 3)},
            "C": {"start": round(mod_c_start, 3), "end": total_dur},
        },
        "blocks": timeline_blocks,
        "sentences": sentences_out,
    }


def _infer_geometry_preset(text: str) -> str:
    low = text.lower()
    if "lingkar" in low or "singgung" in low or "busur" in low or "jari" in low:
        return "circle_tangent"
    if "kubus" in low or "diagonal ruang" in low:
        return "cube_3d"
    if "prisma" in low or "tabung" in low:
        return "prism_3d"
    if "limas" in low or "kerucut" in low:
        return "pyramid_3d"
    if "sebangun" in low or "kesebangunan" in low or "sejajar" in low:
        return "similar_triangles"
    return "right_triangle"


def _extract_syntax_rows(steps: list[str], spec_ep: dict[str, Any] | None) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    source_items = list(steps or [])
    if spec_ep and isinstance(spec_ep.get("worked_example"), dict):
        ex_steps = spec_ep["worked_example"].get("steps", [])
        if ex_steps and len(source_items) < 2:
            source_items.extend(str(s) for s in ex_steps)

    for raw in source_items[:3]:
        s = str(raw).strip()
        if "->" in s or "+" in s or "=" in s:
            left = re.split(r"->|=", s)[0]
            parts = [p.strip() for p in re.split(r"\+", left) if p.strip()]
            tokens = [
                {
                    "text": compact_text(p, 18)[0],
                    "role": "AFIKS" if idx == 0 else "MORFEM",
                    "tone": "affix" if idx == 0 else "neutral",
                }
                for idx, p in enumerate(parts[:3])
            ]
            rhs = re.split(r"->|=", s)[-1].strip() if ("->" in s or "=" in s) else ""
            if rhs:
                tokens.append({"text": compact_text(rhs, 18)[0], "role": "HASIL", "tone": "correct"})
            rows.append({"tokens": tokens, "has_result": bool(rhs), "meaning": compact_text(s, 68)[0]})
        else:
            words = s.split()
            rows.append(
                {
                    "tokens": [
                        {"text": compact_text(" ".join(words[:2]), 18)[0], "role": "UNSUR 1", "tone": "affix"},
                        {"text": compact_text(" ".join(words[2:5]) or "Pola", 22)[0], "role": "UNSUR 2", "tone": "neutral"},
                    ],
                    "has_result": False,
                    "meaning": compact_text(s, 68)[0],
                }
            )
    if not rows:
        rows.append(
            {
                "tokens": [
                    {"text": "meN-", "role": "PREFIKS", "tone": "affix"},
                    {"text": "kata dasar", "role": "DASAR", "tone": "neutral"},
                    {"text": "bentuk baku", "role": "HASIL", "tone": "correct"},
                ],
                "has_result": True,
                "meaning": "Cek peluluhan fonem K-P-T-S.",
            }
        )
    return rows


def _extract_katex_rows(steps: list[str], title: str) -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    for i, s in enumerate((steps or [])[:3]):
        txt = str(s).strip()
        if "=" in txt or "^" in txt or "f(" in txt or "x" in txt.lower():
            rows.append({"latex": compact_text(txt, 56)[0], "note": f"Langkah {i + 1}"})
        else:
            rows.append({"latex": rf"\text{{Langkah {i + 1}}}: \; \dots", "note": compact_text(txt, 68)[0]})
    if not rows:
        rows.append({"latex": r"f(x) = ax^2 + bx + c", "note": compact_text(title, 60)[0]})
    return rows[:3]


def _extract_arrow_pairs(steps: list[str]) -> list[tuple[str, str]]:
    """Extract (wrong, right) token pairs from step strings containing '->'."""
    pairs: list[tuple[str, str]] = []
    for raw in steps or []:
        # Strip leading step prefix like "Langkah 1:" or "Uji K-P-T-S:"
        body = re.sub(r"^[^:]{1,32}:\s*", "", str(raw).strip())
        for chunk in re.split(r"[;,|]", body):
            if "->" not in chunk:
                continue
            parts = chunk.split("->", 1)
            left = re.sub(r"\([^)]*\)", "", parts[0]).strip().split()
            right = re.sub(r"\([^)]*\)", "", parts[1]).strip().split()
            if left and right:
                w = left[-1].strip(" .,:;")
                r = right[0].strip(" .,:;/")
                if w and r and w.lower() != r.lower():
                    pairs.append((w, r))
    return pairs


def _extract_babak2_compare_data(
    script_data: dict[str, Any],
    vc: dict[str, Any],
    clean_pts: list[str],
) -> tuple[str, str, str, str, str, str]:
    """Extract (wrong_sentence, right_sentence, wrong_hl, right_hl, wrong_word, right_word) for Babak 2."""
    wrong_s = str(vc.get("babak_2_wrong", "")).strip()
    right_s = str(vc.get("babak_2_right", "")).strip()

    b2_blocks = [b for b in script_data.get("blocks", []) if int(b.get("babak", 0)) == 2]
    if not wrong_s:
        setup_blk = next((b for b in b2_blocks if b.get("role") == "setup"), None)
        if setup_blk:
            txt = str(setup_blk.get("text", "")).strip()
            if ":" in txt:
                after_colon = txt.split(":", 1)[1].strip()
                sents = _split_sentences(after_colon)
                wrong_s = sents[0] if sents else after_colon
            else:
                sents = _split_sentences(txt)
                # Prefer the longest informative sentence (usually the example sentence)
                cands = [s for s in sents if not s.lower().startswith(("mari bedah", "sekarang kita", "perhatikan", "sunting"))]
                wrong_s = cands[0] if cands else (sents[-1] if sents else "")

    if not right_s:
        end_blk = next((b for b in b2_blocks if b.get("role") == "chapter_end"), None)
        if end_blk:
            txt = str(end_blk.get("text", "")).strip()
            if ":" in txt:
                right_s = txt.split(":", 1)[1].strip()
            else:
                right_s = re.sub(
                    r"^(Jadi,\s*)?(hasil suntingan yang tepat adalah|kalimat hasil bedah yang baku berbunyi)\s*",
                    "",
                    txt,
                    flags=re.IGNORECASE,
                ).strip()
                if right_s:
                    right_s = right_s[0].upper() + right_s[1:]

    pairs = _extract_arrow_pairs(list(vc.get("babak_2_steps", []) or clean_pts))
    wrong_hl = "|".join(w for w, _ in pairs[:6])
    right_hl = "|".join(r for _, r in pairs[:6])
    wrong_word = pairs[0][0] if pairs else "Bentuk Keliru"
    right_word = f"✓ {pairs[0][1]}" if pairs else "✓ Bentuk Baku"

    if not wrong_s:
        wrong_s = str(vc.get("babak_3_wrong", clean_pts[0] if clean_pts else "Bentuk awal belum baku."))
    if not right_s:
        right_s = str(vc.get("babak_3_right", clean_pts[-1] if clean_pts else "Bentuk hasil suntingan baku."))

    return wrong_s, right_s, wrong_hl, right_hl, wrong_word, right_word


def _build_scene_payload(
    component: str,
    title: str,
    badge: str,
    points: list[str],
    row: dict[str, str],
    script_data: dict[str, Any],
    spec_ep: dict[str, Any] | None,
    babak: int,
    t_start: float,
    t_end: float,
    variant_override: str | None = None,
    svg_prop_override: str | None = None,
    prop_opts_override: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Construct validated template data dict for any of the 15 V3 content templates."""
    comp = component if component in CONTENT_TEMPLATES else "story_flow"
    vc = script_data.get("visual_cues", {})
    teaching_mode = row.get("teaching_mode", "POLA_A_DEEP_DIVE")
    tipe_materi = row.get("tipe_materi", "T01")
    clean_pts = [compact_text(str(p), 68)[0] for p in (points or []) if str(p).strip()][:4]
    if not clean_pts:
        clean_pts = [compact_text(row.get("cakupan_konsep", title), 68)[0]]

    if comp == "sentence_compare":
        is_proofread = (
            variant_override == "proofread_lens"
            if variant_override is not None
            else (teaching_mode == "POLA_B_RULE_MATRIX" or tipe_materi == "T08")
        )
        variant = variant_override or ("proofread_lens" if is_proofread else "contrast")
        if babak == 2:
            wrong_s, right_s, w_hl, r_hl, w_word, r_word = _extract_babak2_compare_data(script_data, vc, clean_pts)
            default_prop = "red_pen_proofread"
            default_opts: dict[str, Any] = {"strip": True, "wrong_word": compact_text(w_word, 20)[0], "right_word": compact_text(r_word, 22)[0]}
        else:
            wrong_s = str(vc.get("babak_3_wrong", "Bentuk kata/kalimat belum sesuai kaidah EYD."))
            right_s = str(vc.get("babak_3_right", "Bentuk baku sesuai kaidah struktur & ejaan."))
            w_hl, r_hl = "", ""
            default_prop = "split_mirror_fix"
            default_opts = {"left_short": "Jebakan ✕", "right_short": "Solusi Tepat ✓"}

        data: dict[str, Any] = {
            "variant": variant,
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "svg_prop": svg_prop_override or default_prop,
            "prop_opts": prop_opts_override if prop_opts_override is not None else default_opts,
            "wrong_label": "JEBAKAN / SALAH ❌",
            "right_label": "SOLUSI / BENAR ✅",
            "wrong_sentence": compact_text(wrong_s, 180)[0],
            "right_sentence": compact_text(right_s, 180)[0],
            "wrong_reason": compact_text(clean_pts[0] if clean_pts else "Cacat logika/struktur.", 70)[0],
            "right_reason": compact_text(clean_pts[-1] if len(clean_pts) > 1 else "Memenuhi seluruh kaidah.", 70)[0],
            "rule_note": compact_text((spec_ep or {}).get("key_concept", row.get("judul_episode", "")), 70)[0],
        }
        if w_hl:
            data["wrong_highlight"] = w_hl
        if r_hl:
            data["right_highlight"] = r_hl
        return data

    if comp == "syntax_blocks":
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "rows": _extract_syntax_rows(clean_pts, spec_ep),
            "note": compact_text(clean_pts[0], 70)[0],
        }

    if comp == "word_spell_morph":
        words_spec = prop_opts_override.get("words") if isinstance(prop_opts_override, dict) else None
        if not isinstance(words_spec, list) or not words_spec:
            pairs = _extract_arrow_pairs(clean_pts)
            words_spec = [
                {
                    "id": f"w_{i+1}",
                    "initial": w_src,
                    "target": w_dst,
                    "note": compact_text(clean_pts[i] if i < len(clean_pts) else "", 68)[0],
                    "ops": [{"type": "swap_char", "at_idx": 0, "del_len": len(w_src), "replacement": w_dst}],
                }
                for i, (w_src, w_dst) in enumerate(pairs[:3])
            ]
        return {
            "variant": variant_override or "sequential",
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "svg_prop": svg_prop_override or "word_magnet_blocks",
            "words": words_spec,
            "actions": (prop_opts_override.get("actions") if isinstance(prop_opts_override, dict) else []) or [],
        }

    if comp == "rule_transform_lab":
        rows_spec = prop_opts_override.get("rows") if isinstance(prop_opts_override, dict) else None
        if not isinstance(rows_spec, list) or not rows_spec:
            rows_spec = [
                {
                    "id": f"rule_{i+1}",
                    "tag": f"POLA {i+1}",
                    "label": compact_text(p, 50)[0],
                    "has_result": True,
                    "blocks": [{"text": compact_text(p, 32)[0], "tone": "affix"}],
                }
                for i, p in enumerate(clean_pts[:3])
            ]
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "svg_prop": svg_prop_override or "equation_machine",
            "rows": rows_spec,
            "takeaway": compact_text(clean_pts[-1], 68)[0] if clean_pts else "",
        }

    if comp == "sentence_surgery":
        segs = prop_opts_override.get("segments") if isinstance(prop_opts_override, dict) else None
        if not isinstance(segs, list) or not segs:
            segs = [{"text": compact_text(str(vc.get("babak_3_wrong", clean_pts[0])), 180)[0]}]
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "svg_prop": svg_prop_override or "red_pen_proofread",
            "segments": segs,
            "actions": (prop_opts_override.get("actions") if isinstance(prop_opts_override, dict) else []) or [],
            "initial_hint": compact_text(clean_pts[0], 68)[0] if clean_pts else "",
        }

    if comp == "contrast_duel":
        pairs_spec = prop_opts_override.get("pairs") if isinstance(prop_opts_override, dict) else None
        if not isinstance(pairs_spec, list) or not pairs_spec:
            pairs_spec = [
                {"id": f"pair_{i+1}", "wrong": w, "right": r, "rule": "EYD V"}
                for i, (w, r) in enumerate(_extract_arrow_pairs(clean_pts)[:4])
            ]
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "svg_prop": svg_prop_override or "split_mirror_fix",
            "pairs": pairs_spec,
        }

    if comp == "katex_stepper":
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "rows": _extract_katex_rows(clean_pts, title),
        }

    if comp == "cartesian_plot":
        eq_lbl = next((p for p in clean_pts if "=" in p), "y = f(x)")
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "curve_kind": "line" if "linear" in row.get("judul_episode", "").lower() else "parabola",
            "equation_label": compact_text(eq_lbl, 28)[0],
            "summary": compact_text(clean_pts[-1], 28)[0],
            "markers": [
                {"px": 300, "py": 135, "label": compact_text(clean_pts[0], 26)[0]},
                {"px": 420, "py": 192, "label": "Titik Puncak / Kunci"},
            ],
        }

    if comp == "geometry_canvas":
        preset = _infer_geometry_preset(f"{row.get('judul_episode', '')} {' '.join(clean_pts)}")
        if preset not in GEOMETRY_PRESETS:
            preset = "right_triangle"
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "preset": preset,
            "svg_preset": preset,
            "steps": [{"title": f"Langkah {i + 1}", "body": p} for i, p in enumerate(clean_pts[:3])],
        }

    if comp == "split_story_math":
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "story_tag": "KONTEKS SOAL",
            "math_tag": "MODEL MATEMATIKA",
            "story_points": clean_pts[:2],
            "formulas": [r"\text{Variabel} \rightarrow \text{Persamaan}"],
        }

    if comp == "flowchart_tracer":
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "nodes": [{"label": compact_text(p, 24)[0]} for p in clean_pts[:4]],
            "takeaway": compact_text(clean_pts[-1], 68)[0],
        }

    if comp == "slot_simulator":
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "slots": [
                {"label": f"Slot {i + 1}", "value": str(i + 1), "rule": compact_text(p, 22)[0]}
                for i, p in enumerate(clean_pts[:4])
            ],
            "result": compact_text(clean_pts[-1], 68)[0],
        }

    if comp == "data_chart":
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "variant": "bar",
            "bars": [{"label": f"P{i + 1}", "value": 40 + i * 18} for i in range(min(4, max(2, len(clean_pts))))],
            "takeaway": compact_text(clean_pts[0], 68)[0],
        }

    if comp == "text_highlight":
        passage = " ".join(clean_pts)
        if spec_ep and isinstance(spec_ep.get("worked_example"), dict):
            q_spec = str(spec_ep["worked_example"].get("question", "")).strip()
            if q_spec:
                passage = q_spec
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "variant": "excerpt",
            "source_tag": row.get("subtes", "LITERASI"),
            "passage": compact_text(passage, 185)[0],
            "highlight_phrase": compact_text(clean_pts[0], 40)[0],
            "points": [{"title": f"Bukti {i + 1}", "body": p} for i, p in enumerate(clean_pts[:3])],
        }

    if comp == "bridge_diagram":
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "svg_prop": svg_prop_override or "cracking_bridge",
            "left_label": "Premis / Awal",
            "bridge_label": "Jembatan Logika",
            "right_label": "Simpulan Sah",
            "cards": [{"tag": f"POIN {i + 1}", "title": f"Langkah {i + 1}", "text": p} for i, p in enumerate(clean_pts[:3])],
        }

    if comp == "venn_logic":
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "svg_prop": svg_prop_override or "venn_glow",
            "set_a": "Himpunan P",
            "set_b": "Himpunan Q",
            "overlap_label": "Irisan",
            "cards": [{"tag": "ATURAN", "title": f"Syarat {i + 1}", "text": p} for i, p in enumerate(clean_pts[:3])],
        }

    if comp == "scale_line":
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "svg_prop": svg_prop_override or "number_line_hop",
            "left_label": "Melemahkan",
            "right_label": "Memperkuat",
            "pointer_label": "Fokus Uji",
            "cards": [{"tag": "SKALA", "title": f"Poin {i + 1}", "text": p} for i, p in enumerate(clean_pts[:3])],
        }

    if comp == "balance_scale":
        return {
            "title": compact_text(title, 50)[0],
            "badge": badge,
            "svg_prop": svg_prop_override or "tipping_balance",
            "left_label": "Sisi Kiri",
            "right_label": "Sisi Kanan",
            "cards": [{"tag": "TIMBANG", "title": f"Uji {i + 1}", "text": p} for i, p in enumerate(clean_pts[:3])],
        }

    # Default / story_flow
    return {
        "title": compact_text(title, 50)[0],
        "badge": badge,
        "svg_prop": svg_prop_override or "open_book_glow",
        "cards": [
            {
                "tag": f"BABAK {babak} • {i + 1}",
                "title": compact_text(p.split(":")[0] if ":" in p else f"Poin {i + 1}", 36)[0],
                "text": p,
                "tone": "correct" if babak == 3 and i == len(clean_pts) - 1 else "accent",
            }
            for i, p in enumerate(clean_pts[:4])
        ],
    }


def _build_v3_quiz_scene(
    row: dict[str, str],
    timeline: dict[str, Any],
    script_data: dict[str, Any],
    t_start: float,
    t_end: float,
) -> dict[str, Any]:
    vc = script_data.get("visual_cues", {})
    q_obj = vc.get("babak_4_quiz", {})
    quiz_format = str(q_obj.get("format") or row.get("quiz_format") or "VERBAL_2OPT").strip().upper()
    variant = QUIZ_VARIANT_BY_FORMAT.get(quiz_format, "2opt")
    options_raw = q_obj.get("options", {})
    correct = str(q_obj.get("correct", "B")).strip().upper()
    anchor_text = str(q_obj.get("anchor_text", "Uji konsep inti sebelum memilih.")).strip()

    # Exact timings anchored on timeline blocks in Babak 4
    blocks_b4 = [b for b in timeline.get("blocks", []) if int(b.get("babak", 0)) == 4]
    role_start = {b["role"]: float(b["start"]) for b in blocks_b4}
    qp = timeline.get("quiz_pause") or {"start": round(t_start + 12.0, 3), "end": round(t_start + 16.5, 3), "answer_start": round(t_start + 16.5, 3)}
    overlay_in = round(t_start + 0.35, 3)
    premise_in = round(overlay_in + 0.15, 3)
    question_in = round(role_start.get("quiz_premise", overlay_in + 0.4), 3)
    opt_a_in = round(role_start.get("quiz_option", question_in + 1.2), 3)
    answer_start = float(qp["answer_start"])

    # V8 Thematic Quiz SVG + Word-Synced Spotlights
    episode_id = str(row.get("episode_id", "")).strip()
    quiz_svg_prop = "quiz_context_badge"
    quiz_cues: dict[str, Any] = {}
    quiz_actions: list[dict[str, Any]] = []
    b4_reveal_blk = next((b for b in blocks_b4 if b.get("role") == "quiz_reveal"), None)
    b4_premise_blk = next((b for b in blocks_b4 if b.get("role") == "quiz_premise"), None)
    b4_anchor_blk = next((b for b in blocks_b4 if b.get("role") == "memory_anchor"), None)

    def _find_tl_word_time(blk: dict[str, Any] | None, target_w: str, fb: float) -> float:
        if not blk:
            return round(fb, 3)
        tw = target_w.lower()
        for w in blk.get("words") or []:
            wn = re.sub(r"[^\w]+", "", str(w.get("word", "")).lower())
            if tw in wn:
                return round(max(t_start + 0.2, float(w["start"]) - 0.11), 3)
        return round(fb, 3)

    if episode_id == "pbm-01-03":
        quiz_svg_prop = "medical_quiz_scene"
        quiz_cues = {
            "spot1_at": _find_tl_word_time(b4_reveal_blk, "diagnosis", answer_start + 2.0),
            "spot2_at": _find_tl_word_time(b4_reveal_blk, "nasihat", answer_start + 5.2),
            "spot3_at": _find_tl_word_time(b4_reveal_blk, "apotek", answer_start + 9.0),
        }
        quiz_actions = [
            {"type": "quiz_premise", "at": premise_in, "target": "quiz-premise-row"},
            {"type": "quiz_opt", "at": _find_tl_word_time(b4_premise_blk, "diagnosa", opt_a_in), "target": "A"},
            {"type": "quiz_opt", "at": _find_tl_word_time(b4_premise_blk, "diagnosis", opt_a_in + 5.0), "target": "B"},
            {"type": "quiz_pause", "at": round(float(qp["start"]), 3), "target": "quiz-wait-bar"},
            {"type": "quiz_reveal_spot", "at": quiz_cues["spot1_at"], "target": "quiz-stethoscope"},
            {"type": "quiz_reveal_spot", "at": quiz_cues["spot2_at"], "target": "quiz-rx"},
            {"type": "quiz_reveal_spot", "at": quiz_cues["spot3_at"], "target": "quiz-apotek"},
        ]
    elif episode_id == "ppu-02-01-p1":
        quiz_svg_prop = "survey_farm_quiz_scene"
        quiz_cues = {
            "spot1_at": _find_tl_word_time(b4_reveal_blk, "menyurvei", answer_start + 6.5),
            "spot2_at": _find_tl_word_time(b4_reveal_blk, "memproses", answer_start + 12.0),
            "spot3_at": _find_tl_word_time(b4_reveal_blk, "menghadiahi", answer_start + 18.0),
        }
        quiz_actions = [
            {"type": "quiz_premise", "at": premise_in, "target": "quiz-premise-row"},
            {"type": "quiz_opt", "at": _find_tl_word_time(b4_premise_blk, "menyurvei", opt_a_in), "target": "A"},
            {"type": "quiz_opt", "at": _find_tl_word_time(b4_premise_blk, "mensurvei", opt_a_in + 6.5), "target": "B"},
            {"type": "quiz_pause", "at": round(float(qp["start"]), 3), "target": "quiz-wait-bar"},
            {"type": "quiz_reveal_spot", "at": quiz_cues["spot1_at"], "target": "quiz-survey"},
            {"type": "quiz_reveal_spot", "at": quiz_cues["spot2_at"], "target": "quiz-process"},
            {"type": "quiz_reveal_spot", "at": quiz_cues["spot3_at"], "target": "quiz-farm"},
        ]

    if b4_anchor_blk:
        quiz_actions.append({"type": "quiz_anchor", "at": round(float(b4_anchor_blk.get("start", t_end - 6.0)), 3), "target": "quiz-answer-banner"})

    # Densify Babak 4 speech actions across spoken words while ignoring the 4.5s quiz pause silence
    b4_words: list[dict[str, Any]] = []
    for blk in blocks_b4:
        for w in blk.get("words") or []:
            if isinstance(w, dict) and "start" in w:
                b4_words.append(w)
    b4_words.sort(key=lambda w: float(w["start"]))
    qp_s = float(qp.get("start", t_end))
    qp_e = float(qp.get("end", t_end))

    pts_q = sorted(set([round(t_start + 0.15, 3)] + [round(float(a.get("at", t_start)), 3) for a in quiz_actions] + [round(t_end - 0.15, 3)]))
    max_q_gap = 2.85
    changed_q = True
    while changed_q:
        changed_q = False
        pts_q.sort()
        for idx in range(len(pts_q) - 1):
            ta, tb = pts_q[idx], pts_q[idx + 1]
            eff_span = tb - ta
            if ta <= qp_s + 0.3 and tb >= qp_e - 0.3:
                eff_span -= max(0.0, qp_e - qp_s)
            if eff_span > max_q_gap:
                # Choose candidate outside [qp_s, qp_e]
                if ta <= qp_s + 0.3 and tb >= qp_e - 0.3:
                    mid = (qp_e + tb) * 0.5 if (tb - qp_e) > (qp_s - ta) else (ta + qp_s) * 0.5
                else:
                    mid = (ta + tb) * 0.5
                if qp_s - 0.15 <= mid <= qp_e + 0.15:
                    continue
                chosen_w = None
                best_dist = 999.0
                for w in b4_words:
                    ws = float(w["start"]) - 0.11
                    if qp_s - 0.15 <= ws <= qp_e + 0.15:
                        continue
                    if max(ta + 0.65, mid - 0.55) <= ws <= min(tb - 0.65, mid + 0.55):
                        d_w = abs(ws - mid)
                        if d_w < best_dist:
                            best_dist = d_w
                            chosen_w = w
                at_val = round(
                    max(t_start + 0.15, min(t_end - 0.2, (float(chosen_w["start"]) - 0.11) if chosen_w else mid)),
                    3,
                )
                if at_val not in pts_q and (ta + 0.2 < at_val < tb - 0.2) and not (qp_s - 0.15 <= at_val <= qp_e + 0.15):
                    pts_q.append(at_val)
                    quiz_actions.append({"type": "word_spotlight", "at": at_val, "word": str(chosen_w.get("word", "")) if chosen_w else ""})
                    changed_q = True
                    break
    quiz_actions.sort(key=lambda a: float(a.get("at", t_start)))

    data: dict[str, Any] = {
        "variant": variant,
        "badge": f"BABAK 4 • {quiz_format}",
        "premise_fact": "" if variant in ("ds_5opt", "pq_4opt") else compact_text(row.get("judul_episode", ""), 90)[0],
        "premise_conc": "",
        "question": compact_text(str(q_obj.get("question", "Pilih jawaban yang paling tepat:")), 135)[0],
        "option_a": compact_text(str(options_raw.get("A", "Opsi A")), 115)[0],
        "option_b": compact_text(str(options_raw.get("B", "Opsi B")), 115)[0],
        "correct": correct,
        "anchor_title_correct": f"✓ Tepat Sekali! — Kunci {correct}",
        "anchor_title_wrong": f"✕ Kurang Tepat — Jawabannya {correct}",
        "anchor_title_default": f"Kunci Jawaban: {correct}",
        "anchor_sub": compact_text(anchor_text, 125)[0],
        "svg_prop": quiz_svg_prop,
        "left_badge": row.get("subtes", "UTBK"),
        "left_footer_1": row.get("teaching_mode", "POLA_A_DEEP_DIVE"),
        "left_footer_2": quiz_format,
        "quiz_pause": qp,
        "cues": quiz_cues,
        "actions": quiz_actions,
        "timings": {
            "overlay_in": overlay_in,
            "premise_in": premise_in,
            "question_in": question_in,
            "opt_a_in": opt_a_in,
            "eliminate_wrong": round(answer_start + 1.8, 3),
        },
    }
    if variant in ("pq_4opt", "ds_5opt"):
        data["option_c"] = compact_text(str(options_raw.get("C", "P = Q" if variant == "pq_4opt" else "Keduanya bersama-sama cukup")), 115)[0]
        data["option_d"] = compact_text(str(options_raw.get("D", "Tidak cukup" if variant == "pq_4opt" else "Salah satu saja cukup")), 115)[0]
    if variant == "ds_5opt":
        data["option_e"] = compact_text(str(options_raw.get("E", "Pernyataan (1) dan (2) TIDAK CUKUP")), 115)[0]

    return {
        "id": "scene-quiz",
        "template": "quiz_split",
        "start": round(t_start, 3),
        "end": round(t_end, 3),
        "module": "C",
        "data": data,
    }


def _collect_timeline_sentences(timeline: dict[str, Any]) -> list[dict[str, Any]]:
    """Return ordered timeline sentences enriched with matching word-level timestamps."""
    sentences = list(timeline.get("sentences", []) or [])
    blocks = list(timeline.get("blocks", []) or [])
    all_words: list[dict[str, Any]] = []
    for b in blocks:
        for w in b.get("words", []) or []:
            if isinstance(w, dict) and "start" in w:
                all_words.append(w)

    enriched: list[dict[str, Any]] = []
    for idx, s in enumerate(sentences):
        s_start = float(s.get("start", 0.0))
        s_end = float(s.get("end", s_start + 1.0))
        s_words = list(s.get("words", []) or [])
        if not s_words and all_words:
            s_words = [
                w
                for w in all_words
                if float(w.get("start", 0.0)) >= s_start - 0.18 and float(w.get("start", 0.0)) <= s_end + 0.18
            ]
        enriched.append(
            {
                "id": int(s.get("id", idx)),
                "babak": int(s.get("babak", 1)),
                "role": str(s.get("role", "")),
                "text": str(s.get("text", "")),
                "start": s_start,
                "end": s_end,
                "words": s_words,
            }
        )
    return enriched


def _resolve_trigger_time(
    trigger: Any,
    sentences: list[dict[str, Any]],
    span_start: float,
    span_end: float,
    fallback_time: float,
    target_babak: int | None = None,
) -> float:
    """Resolve {sentence_idx, trigger_word} to an exact audio timestamp inside [span_start, span_end]."""
    lo = round(span_start + 0.15, 3)
    hi = round(max(lo + 0.1, span_end - 0.35), 3)
    fb = max(lo, min(hi, float(fallback_time)))
    if not sentences:
        return round(fb, 3)

    s_idx: int | None = None
    trig_word = ""
    if isinstance(trigger, int):
        s_idx = trigger
    elif isinstance(trigger, dict):
        if trigger.get("sentence_idx") is not None:
            try:
                s_idx = int(trigger["sentence_idx"])
            except (TypeError, ValueError):
                s_idx = None
        trig_word = str(trigger.get("trigger_word", "") or "").strip()
    elif isinstance(trigger, (float, int)):
        return round(max(lo, min(hi, float(trigger))), 3)

    if s_idx is None or s_idx < 0 or s_idx >= len(sentences):
        return round(fb, 3)

    sent = sentences[s_idx]
    if target_babak is not None and sent["babak"] != target_babak:
        babak_sents = [s for s in sentences if s["babak"] == target_babak]
        if not babak_sents:
            return round(fb, 3)
        # Keep fallback if sentence_idx pointed outside target babak
        return round(fb, 3)

    s_start = float(sent["start"])
    s_end = max(s_start + 0.3, float(sent["end"]))
    resolved = s_start

    if trig_word:
        toks = [re.sub(r"[^\w-]+", "", t.lower()) for t in trig_word.split() if re.sub(r"[^\w-]+", "", t.lower())]
        first_tok = toks[0] if toks else ""
        words = sent.get("words") or []
        matched_start: float | None = None
        if first_tok and words:
            for w in words:
                w_norm = re.sub(r"[^\w-]+", "", str(w.get("word", "")).lower())
                if w_norm == first_tok or (len(first_tok) >= 4 and first_tok in w_norm):
                    matched_start = float(w["start"])
                    break
        if matched_start is not None:
            resolved = matched_start
        else:
            pos = sent["text"].lower().find(trig_word.lower())
            if pos > 0 and len(sent["text"]) > 0:
                ratio = pos / max(1, len(sent["text"]))
                resolved = s_start + (s_end - s_start) * ratio

    return round(max(lo, min(hi, resolved)), 3)


def _apply_deterministic_v6_timings(
    scenes: list[dict[str, Any]],
    timeline: dict[str, Any],
) -> None:
    """Anchor scene item timings (`at`, `focus_end`) and `cues` onto real timeline blocks/sentences."""
    blocks = list(timeline.get("blocks", []) or [])
    for sc in scenes:
        tpl = sc.get("template")
        if tpl in ("chapter_stinger", "end_card", "quiz_split"):
            continue
        t0 = float(sc["start"])
        t1 = float(sc["end"])
        dur = max(2.5, t1 - t0)
        d = sc.get("data") or {}
        babak = 1 if sc["id"] == "scene-babak-1" else (2 if sc["id"] == "scene-babak-2" else 3)
        b_blocks = [b for b in blocks if int(b.get("babak", 0)) == babak]

        def clamp_t(val: float) -> float:
            return round(max(t0 + 0.15, min(t1 - 0.35, val)), 3)

        # Anchor sequential list items (cards, rows, steps, markers, nodes, slots, pairs)
        for key in ("cards", "rows", "steps", "markers", "nodes", "slots", "pairs"):
            items = d.get(key)
            if not isinstance(items, list) or not items:
                continue
            n = len(items)
            # Match setup/step/concept/end blocks when counts align
            cand_blocks = [b for b in b_blocks if b.get("role") in ("step", "subconcept", "hook", "wrong_example", "right_example")]
            if len(cand_blocks) >= n:
                times = [clamp_t(float(cand_blocks[i]["start"])) for i in range(n)]
            else:
                step_span = (dur * 0.72) / max(1, n)
                times = [clamp_t(t0 + 0.35 + i * step_span) for i in range(n)]
            for i, it in enumerate(items):
                if isinstance(it, dict):
                    if it.get("at") is not None:
                        continue
                    at_t = times[i]
                    if i > 0 and at_t <= items[i - 1].get("at", t0):
                        at_t = clamp_t(float(items[i - 1]["at"]) + 1.2)
                    it["at"] = at_t
                    if key in ("cards", "rows"):
                        next_t = times[i + 1] if i + 1 < n else (t1 - 0.35)
                        it["focus_end"] = round(max(at_t + 0.6, next_t), 3)

        cues = dict(d.get("cues") or {})
        if tpl == "sentence_compare":
            wrong_blk = next((b for b in b_blocks if b.get("role") in ("wrong_example", "setup")), None)
            right_blk = next((b for b in b_blocks if b.get("role") in ("right_example", "step")), None)
            end_blk = next((b for b in b_blocks if b.get("role") == "chapter_end"), None)
            w_at = clamp_t(float(wrong_blk["start"]) if wrong_blk else t0 + 0.35)
            s_at = clamp_t((float(wrong_blk["start"]) + float(wrong_blk["end"])) * 0.55 if wrong_blk else w_at + dur * 0.22)
            r_at = clamp_t(float(right_blk["start"]) if right_blk else max(s_at + 0.65, t0 + dur * 0.44))
            ru_at = clamp_t(float(end_blk["start"]) if end_blk else max(r_at + 0.8, t0 + dur * 0.76))
            cues.setdefault("wrong_at", w_at)
            cues.setdefault("strike_at", max(w_at + 0.45, s_at))
            cues.setdefault("right_at", max(cues["strike_at"] + 0.45, r_at))
            cues.setdefault("rule_at", max(cues["right_at"] + 0.5, ru_at))
            d["wrong_at"] = cues["wrong_at"]
            d["strike_at"] = cues["strike_at"]
            d["right_at"] = cues["right_at"]
            d["rule_at"] = cues["rule_at"]
        elif tpl == "balance_scale":
            cues.setdefault("tilt_at", clamp_t(t0 + dur * 0.28))
            cues.setdefault("strike_at", clamp_t(t0 + dur * 0.58))
        elif tpl == "scale_line":
            cues.setdefault("hop1_at", clamp_t(t0 + dur * 0.22))
            cues.setdefault("hop2_at", clamp_t(t0 + dur * 0.48))
            cues.setdefault("pill_at", clamp_t(t0 + dur * 0.72))
        elif tpl == "cartesian_plot":
            cues.setdefault("curve_at", clamp_t(t0 + 0.45))
            cues.setdefault("dot_at", clamp_t(t0 + dur * 0.38))

        if cues:
            d["cues"] = cues


def _load_cdp_helpers() -> Any:
    """Dynamically load CDP automation & anti-bot helpers from scripts/01_gen_script.py."""
    mod_path = PROJECT_ROOT / "scripts" / "01_gen_script.py"
    spec = importlib.util.spec_from_file_location("gen_script_cdp_v6", mod_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Tidak dapat memuat {mod_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _build_v6_director_prompt(
    episode_id: str,
    row: dict[str, str],
    script_data: dict[str, Any],
    timeline: dict[str, Any],
    sentences: list[dict[str, Any]],
) -> str:
    """Build the AI Visual Director V6 choreography prompt grounded in timeline.json sentences."""
    sent_lines = [
        f"{s['id']:02d} [Babak {s['babak']} | {s['role']}] ({s['start']:.2f}s-{s['end']:.2f}s): {s['text']}"
        for s in sentences
    ]
    vc = script_data.get("visual_cues", {})
    subtes = row.get("subtes", script_data.get("subtes", ""))
    judul = row.get("judul_episode", script_data.get("judul_episode", episode_id))
    q_obj = vc.get("babak_4_quiz", {})

    return (
        f"Anda adalah AI Visual Director V6 untuk Motion Lesson Player SkolAce (1280x720, audio-synced GSAP 60fps).\n"
        f"Episode: {episode_id} | Subtes: {subtes} | Tipe: {row.get('tipe_materi', '')} | Mode: {row.get('teaching_mode', '')}\n"
        f"Judul: {judul}\n\n"
        "TUGAS:\n"
        "Sutradarai koreografi V6 yang sinkron dengan MAKNA AUDIO narasi di bawah ini untuk Babak 1, 2, 3, dan 4.\n"
        "Setiap item visual & cue animasi wajib menunjuk `sentence_idx` dan `trigger_word` (1-2 kata persis yang terucap di kalimat tersebut).\n\n"
        f"Template Konten Valid (CONTENT_TEMPLATES):\n{sorted(CONTENT_TEMPLATES)}\n\n"
        f"Katalog 28 SVG Props Valid (svg_prop):\n{list(SVG_PROP_NAMES)}\n\n"
        "ATURAN KETAT:\n"
        "1. Babak 1, 2, 3, dan 4 WAJIB memakai `svg_prop` yang SEMUA BERBEDA (minimal 4 prop unik per episode, TIDAK BOLEH ada dua babak berurutan memakai template atau svg_prop sama).\n"
        "2. Jika memakai `sentence_compare` (sangat disarankan untuk Babak 3 Lab Kontras atau Babak 2 Proofread), pilih `variant` ('proofread_lens' atau 'contrast') dan `svg_prop` dari "
        f"{list(STRIP_FRIENDLY_COMPARE_PROPS)} dengan `prop_opts` spesifik isi materi (mis. `wrong_word`, `right_word`, `left_short`, `right_short`, `word_short`, `stamp`, `input_label`, `output_label`, `caption`).\n"
        "3. Budget teks ketat: `title` <= 50 char, poin/kartu/meaning <= 68 char, `wrong_sentence`/`right_sentence` <= 175 char, maks 3 baris untuk `katex_stepper` & `syntax_blocks`, maks 3-4 kartu untuk `balance_scale`/`scale_line`/`story_flow`.\n"
        "4. Untuk `syntax_blocks`, tiap row punya `tokens` (`[{text, role, tone}]`, tone: 'affix'|'neutral'|'correct'|'danger'), `has_result` (bool), `meaning`, dan `trigger` (`{sentence_idx, trigger_word}`).\n"
        "   Untuk episode ejaan/serapan/kebahasaan, tersedia juga primitive kinetik `word_spell_morph` (eja huruf per huruf + swap/insert/delete huruf via `words[]` & `actions[]`), `rule_transform_lab` (transformasi imbuhan/akhiran), `sentence_surgery` (bedah kalimat multi-cacat in-place), dan `contrast_duel` (duel Salah ❌ vs Benar ✅).\n"
        "5. Untuk `katex_stepper`, tiap row punya `latex`, `note`, dan `trigger` (`{sentence_idx, trigger_word}`).\n"
        "6. Untuk `cartesian_plot`, sertakan `curve_kind` ('parabola'|'line'), `equation_label` (<=26 char), `summary` (<=26 char), `markers` (2-3 titik `{px, py, label, trigger}`), dan `cues: {curve_trigger, dot_trigger}`.\n"
        "7. Untuk `babak_4` (kuis), pilih `svg_prop` yang relevan dengan topik soal (mis. `magnifying_scan`, `word_magnet_blocks`, `equation_machine`, `coord_plane_curve`, `data_table_scanner`, `compass_context`, `open_book_glow` — hindari teks generik yang tidak nyambung soal) + `prop_opts` ringkas + `keyword_mark` (1-2 kata di pertanyaan kuis untuk disorot).\n"
        "8. Keluarkan HANYA JSON valid di dalam blok ```json ... ``` yang diapit persis `<<<V6_DIRECTOR_START>>>` dan `<<<V6_DIRECTOR_END>>>`.\n\n"
        "SKEMA JSON OUTPUT:\n"
        "{\n"
        '  "episode_id": "...",\n'
        '  "babak_1": {"template": "...", "variant": null, "svg_prop": "...", "prop_opts": {...}, "title": "...", "badge": "BABAK 1 • KONSEP INTI", "items": [...], "cues": {...}},\n'
        '  "babak_2": {"template": "...", "variant": "...", "svg_prop": "...", "prop_opts": {...}, "title": "...", "badge": "BABAK 2 • BEDAH CONTOH", "items": [...], "wrong_sentence": "...", "right_sentence": "...", "wrong_highlight": "...", "right_highlight": "...", "wrong_reason": "...", "right_reason": "...", "rule_note": "...", "cues": {...}},\n'
        '  "babak_3": {"template": "sentence_compare", "variant": "contrast", "svg_prop": "...", "prop_opts": {...}, "title": "...", "badge": "BABAK 3 • RADAR JEBAKAN", "wrong_sentence": "...", "right_sentence": "...", "wrong_reason": "...", "right_reason": "...", "rule_note": "...", "cues": {"wrong_trigger": {"sentence_idx": 0, "trigger_word": "..."}, "strike_trigger": {...}, "right_trigger": {...}, "rule_trigger": {...}}},\n'
        '  "babak_4": {"svg_prop": "...", "prop_opts": {...}, "keyword_mark": "..."}\n'
        "}\n\n"
        f"Visual Cues Referensi:\n{json.dumps(vc, ensure_ascii=False, indent=2)}\n\n"
        f"Kuis Babak 4:\n{json.dumps(q_obj, ensure_ascii=False, indent=2)}\n\n"
        "Daftar Kalimat Audio Timeline Bernomor:\n" + "\n".join(sent_lines)
    )


def _extract_director_json(raw_text: str) -> dict[str, Any]:
    tagged = re.search(r"<<<V6_DIRECTOR_START>>>(.*?)<<<V6_DIRECTOR_END>>>", raw_text, flags=re.DOTALL)
    body = tagged.group(1) if tagged else raw_text
    fenced = re.search(r"```(?:json)?\s*(\{.*\})\s*```", body, flags=re.DOTALL)
    cand = fenced.group(1) if fenced else body
    if not fenced:
        s_idx = cand.find("{")
        e_idx = cand.rfind("}")
        if s_idx >= 0 and e_idx > s_idx:
            cand = cand[s_idx : e_idx + 1]
    data = json.loads(cand)
    if not isinstance(data, dict):
        raise ValueError("Output AI Visual Director bukan JSON object.")
    return data


def _build_director_repair_prompt(base_prompt: str, errors: list[str], last_raw: str) -> str:
    err_lines = "\n".join(f"{i}. {e}" for i, e in enumerate(errors[:12], start=1))
    snippet = (last_raw or "").strip()[:3200]
    return (
        "Output JSON AI Visual Director V6 sebelumnya GAGAL validasi:\n"
        f"{err_lines}\n\n"
        "Perbaiki seluruh kesalahan tersebut, pastikan JSON valid diapit `<<<V6_DIRECTOR_START>>>` dan `<<<V6_DIRECTOR_END>>>`, "
        "semua `template` ada di CONTENT_TEMPLATES, semua `svg_prop` ada di katalog 28 props, dan Babak 1–4 tidak ada prop sama.\n\n"
        f"Draf sebelumnya:\n{snippet}\n\n"
        f"Instruksi asli:\n{base_prompt}"
    )


def _build_scene_from_director(
    director_plan: dict[str, Any],
    episode_id: str,
    row: dict[str, str],
    script_data: dict[str, Any],
    spec_ep: dict[str, Any] | None,
    timeline: dict[str, Any],
    sentences: list[dict[str, Any]],
    span_map: dict[int, tuple[float, float]],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Build audio-synced Babak 1..3 scenes + Babak 4 overrides from validated AI Visual Director V6 JSON."""
    vc = script_data.get("visual_cues", {})
    judul = row.get("judul_episode", script_data.get("judul_episode", episode_id)).strip()
    subtes = row.get("subtes", script_data.get("subtes", "")).strip()

    b1_s, b1_e = span_map[1]
    b2_s, b2_e = span_map[2]
    b3_s, b3_e = span_map[3]

    used_props: set[str] = set()
    used_tpls: list[str] = []
    scenes_out: list[dict[str, Any]] = []

    def pick_unique_prop(cand: str | None, fallback_pool: tuple[str, ...]) -> str:
        if cand and cand in SVG_PROP_SET and cand not in used_props:
            used_props.add(cand)
            return cand
        for fp in fallback_pool:
            if fp not in used_props:
                used_props.add(fp)
                return fp
        return cand if (cand and cand in SVG_PROP_SET) else fallback_pool[0]

    def resolve_items_timings(items: list[Any], t0: float, t1: float, babak: int) -> list[Any]:
        if not items:
            return items
        n = len(items)
        step_span = (max(2.0, t1 - t0) * 0.72) / max(1, n)
        prev_at = t0 + 0.15
        for idx, it in enumerate(items):
            if not isinstance(it, dict):
                continue
            fb = t0 + 0.35 + idx * step_span
            trig = it.get("trigger") or it.get("at")
            at_t = _resolve_trigger_time(trig, sentences, t0, t1, fb, target_babak=babak)
            if idx > 0 and at_t <= prev_at + 0.25:
                at_t = round(min(t1 - 0.45, prev_at + 0.8), 3)
            it["at"] = at_t
            prev_at = at_t
        for idx, it in enumerate(items):
            if isinstance(it, dict):
                next_at = float(items[idx + 1]["at"]) if idx + 1 < n and isinstance(items[idx + 1], dict) else (t1 - 0.35)
                it["focus_end"] = round(max(float(it["at"]) + 0.55, next_at), 3)
        return items

    def append_stinger(sid: str, label: str, st_title: str, prev_end: float, next_start: float, mod_c: str) -> float:
        st_s = prev_end
        st_e = max(prev_end + 0.85, next_start)
        scenes_out.append(
            {
                "id": sid,
                "template": "chapter_stinger",
                "start": round(st_s, 3),
                "end": round(st_e, 3),
                "module": mod_c,
                "data": {"modul_label": label, "title": compact_text(st_title, 48)[0]},
            }
        )
        return round(st_e, 3)

    babak_defs = [
        (1, "babak_1", "A", "scene-babak-1", 0.0, b1_e, ("word_magnet_blocks", "tipping_balance", "open_book_glow", "coord_plane_curve")),
        (2, "babak_2", "A", "scene-babak-2", b2_s, b2_e, ("red_pen_proofread", "number_line_hop", "step_stairs_climb", "data_table_scanner")),
        (3, "babak_3", "B", "scene-babak-3", b3_s, b3_e, ("split_mirror_fix", "trap_stamp_card", "equation_machine", "chain_cause_effect")),
    ]

    actual_starts: dict[int, float] = {1: 0.0}
    for bk, key, mod, sid, s_start, s_end, prop_pool in babak_defs:
        if bk == 2:
            actual_starts[2] = append_stinger("chapter-2", "BABAK 02", "02 • Bedah Contoh Inti", b1_e, b2_s, "A")
            s_start = actual_starts[2]
            s_end = round(max(s_start + 2.0, s_end), 3)
        elif bk == 3:
            prev_end_2 = scenes_out[-1]["end"]
            actual_starts[3] = append_stinger("chapter-3", "BABAK 03", "03 • Lab Kontras & Radar Jebakan", prev_end_2, b3_s, "B")
            s_start = actual_starts[3]
            s_end = round(max(s_start + 2.0, s_end), 3)

        spec_bk = director_plan.get(key) or {}
        tpl = str(spec_bk.get("template") or "").strip()
        if tpl not in CONTENT_TEMPLATES:
            tpl = str(vc.get(f"babak_{bk}_component", "sentence_compare" if bk == 3 else "story_flow"))
        if used_tpls and tpl == used_tpls[-1] and tpl != "sentence_compare":
            tpl = "sentence_compare" if bk == 3 else ("split_story_math" if subtes in ("PK", "PM") else "story_flow")
        used_tpls.append(tpl)

        variant = spec_bk.get("variant")
        if tpl in COMPONENT_VARIANTS and variant not in COMPONENT_VARIANTS[tpl]:
            variant = "proofread_lens" if (bk == 2 and tpl == "sentence_compare") else ("contrast" if tpl == "sentence_compare" else COMPONENT_VARIANTS[tpl][0])

        prop_name = pick_unique_prop(spec_bk.get("svg_prop"), prop_pool)
        prop_opts = spec_bk.get("prop_opts") if isinstance(spec_bk.get("prop_opts"), dict) else {}
        if tpl == "sentence_compare" and prop_name == "red_pen_proofread":
            prop_opts = {"strip": True, **prop_opts}

        title = compact_text(str(spec_bk.get("title") or vc.get(f"babak_{bk}_title") or judul), 50)[0]
        badge = str(spec_bk.get("badge") or (
            "BABAK 1 • KONSEP INTI" if bk == 1 else ("BABAK 2 • BEDAH CONTOH" if bk == 2 else "BABAK 3 • RADAR JEBAKAN")
        ))

        raw_pts = vc.get(f"babak_{bk}_points") or vc.get(f"babak_{bk}_steps") or [vc.get("babak_3_wrong", ""), vc.get("babak_3_right", "")]
        payload = _build_scene_payload(
            tpl,
            title,
            badge,
            list(raw_pts),
            row,
            script_data,
            spec_ep,
            bk,
            s_start,
            s_end,
            variant_override=variant,
            svg_prop_override=prop_name,
            prop_opts_override=prop_opts or None,
        )

        # Override payload content with AI Director's audio-aligned semantic items/cues
        items = spec_bk.get("items")
        if isinstance(items, list) and items:
            if tpl == "syntax_blocks":
                cleaned_rows = []
                for it in items[:3]:
                    if isinstance(it, dict) and isinstance(it.get("tokens"), list):
                        toks = [
                            {
                                "text": compact_text(str(t.get("text", "")), 18)[0],
                                "role": compact_text(str(t.get("role", "MORFEM")), 16)[0],
                                "tone": t.get("tone") if t.get("tone") in ("affix", "neutral", "correct", "danger") else "neutral",
                            }
                            for t in it["tokens"][:4]
                            if isinstance(t, dict)
                        ]
                        cleaned_rows.append(
                            {
                                "tokens": toks,
                                "has_result": bool(it.get("has_result", True)),
                                "meaning": compact_text(str(it.get("meaning", "")), 68)[0],
                                "trigger": it.get("trigger"),
                            }
                        )
                if cleaned_rows:
                    payload["rows"] = resolve_items_timings(cleaned_rows, s_start, s_end, bk)
            elif tpl == "katex_stepper":
                cleaned_rows = [
                    {
                        "latex": compact_text(str(it.get("latex", "")), 56)[0],
                        "note": compact_text(str(it.get("note", f"Langkah {i + 1}")), 68)[0],
                        "trigger": it.get("trigger"),
                    }
                    for i, it in enumerate(items[:3])
                    if isinstance(it, dict) and it.get("latex")
                ]
                if cleaned_rows:
                    payload["rows"] = resolve_items_timings(cleaned_rows, s_start, s_end, bk)
            elif tpl in ("balance_scale", "scale_line", "story_flow", "bridge_diagram", "venn_logic"):
                cleaned_cards = [
                    {
                        "tag": compact_text(str(it.get("tag", f"POIN {i + 1}")), 22)[0],
                        "title": compact_text(str(it.get("title", f"Poin {i + 1}")), 34)[0],
                        "text": compact_text(str(it.get("text", "")), 68)[0],
                        "tone": it.get("tone") if it.get("tone") in ("accent", "correct", "danger", "muted") else "accent",
                        "trigger": it.get("trigger"),
                    }
                    for i, it in enumerate(items[:4])
                    if isinstance(it, dict) and it.get("text")
                ]
                if cleaned_cards:
                    payload["cards"] = resolve_items_timings(cleaned_cards, s_start, s_end, bk)
            elif tpl in ("word_spell_morph", "rule_transform_lab", "sentence_surgery", "contrast_duel"):
                for pass_key in ("words", "rows", "segments", "pairs", "actions"):
                    if isinstance(spec_bk.get(pass_key), list):
                        payload[pass_key] = spec_bk[pass_key]
            elif tpl == "cartesian_plot":
                markers = [
                    {
                        "px": int(it.get("px", 300 + i * 115)),
                        "py": int(it.get("py", 192 if i == 1 else 125)),
                        "label": compact_text(str(it.get("label", "")), 26)[0],
                        "trigger": it.get("trigger"),
                    }
                    for i, it in enumerate(items[:3])
                    if isinstance(it, dict) and it.get("label")
                ]
                if markers:
                    payload["markers"] = resolve_items_timings(markers, s_start, s_end, bk)

        if tpl == "cartesian_plot":
            if spec_bk.get("curve_kind") in ("parabola", "line"):
                payload["curve_kind"] = spec_bk["curve_kind"]
            if spec_bk.get("equation_label"):
                payload["equation_label"] = compact_text(str(spec_bk["equation_label"]), 28)[0]
            if spec_bk.get("summary"):
                payload["summary"] = compact_text(str(spec_bk["summary"]), 28)[0]

        if tpl == "sentence_compare":
            for sk, lim in (
                ("wrong_sentence", 180),
                ("right_sentence", 180),
                ("wrong_reason", 70),
                ("right_reason", 70),
                ("rule_note", 70),
            ):
                if spec_bk.get(sk):
                    payload[sk] = compact_text(str(spec_bk[sk]), lim)[0]
            for hk in ("wrong_highlight", "right_highlight"):
                if spec_bk.get(hk):
                    payload[hk] = str(spec_bk[hk])

        # Resolve named semantic cues -> exact timeline timestamps
        raw_cues = spec_bk.get("cues") if isinstance(spec_bk.get("cues"), dict) else {}
        dur_bk = max(2.5, s_end - s_start)
        resolved_cues: dict[str, float] = {}
        trigger_map = {
            "wrong_trigger": ("wrong_at", s_start + 0.35),
            "strike_trigger": ("strike_at", s_start + dur_bk * 0.25),
            "right_trigger": ("right_at", s_start + dur_bk * 0.45),
            "rule_trigger": ("rule_at", s_start + dur_bk * 0.75),
            "tilt_trigger": ("tilt_at", s_start + dur_bk * 0.28),
            "hop1_trigger": ("hop1_at", s_start + dur_bk * 0.22),
            "hop2_trigger": ("hop2_at", s_start + dur_bk * 0.48),
            "pill_trigger": ("pill_at", s_start + dur_bk * 0.72),
            "curve_trigger": ("curve_at", s_start + 0.45),
            "dot_trigger": ("dot_at", s_start + dur_bk * 0.38),
        }
        for tkey, (ckey, fb_val) in trigger_map.items():
            if tkey in raw_cues:
                resolved_cues[ckey] = _resolve_trigger_time(raw_cues[tkey], sentences, s_start, s_end, fb_val, target_babak=bk)
            elif ckey in raw_cues and isinstance(raw_cues[ckey], (int, float)):
                resolved_cues[ckey] = round(max(s_start + 0.15, min(s_end - 0.35, float(raw_cues[ckey]))), 3)

        if tpl == "sentence_compare":
            w_at = resolved_cues.get("wrong_at", s_start + 0.35)
            s_at = max(w_at + 0.45, resolved_cues.get("strike_at", s_start + dur_bk * 0.25))
            r_at = max(s_at + 0.45, resolved_cues.get("right_at", s_start + dur_bk * 0.45))
            ru_at = max(r_at + 0.5, resolved_cues.get("rule_at", s_start + dur_bk * 0.75))
            resolved_cues.update({"wrong_at": round(w_at, 3), "strike_at": round(min(s_end - 0.6, s_at), 3), "right_at": round(min(s_end - 0.45, r_at), 3), "rule_at": round(min(s_end - 0.3, ru_at), 3)})
            payload.update(resolved_cues)
        if resolved_cues:
            payload["cues"] = {**(payload.get("cues") or {}), **resolved_cues}

        scenes_out.append(
            {
                "id": sid,
                "template": tpl,
                "start": round(s_start, 3),
                "end": round(s_end, 3),
                "module": mod,
                "data": payload,
            }
        )

    # Ensure deterministic timings fill any missing fields
    _apply_deterministic_v6_timings(scenes_out, timeline)

    b4_raw = director_plan.get("babak_4") if isinstance(director_plan.get("babak_4"), dict) else {}
    b4_prop = pick_unique_prop(b4_raw.get("svg_prop"), ("quiz_context_badge", "compass_context", "magnifying_scan", "equation_machine"))
    b4_override = {
        "svg_prop": b4_prop,
        "prop_opts": b4_raw.get("prop_opts") if isinstance(b4_raw.get("prop_opts"), dict) else {},
        "keyword_mark": str(b4_raw.get("keyword_mark", "") or "").strip(),
    }
    return scenes_out, b4_override


def _resolve_stage_anchor_time(
    tl_block: dict[str, Any],
    phrase: str | None,
    anticipation_ms: int | float = -130,
    fallback: float | None = None,
) -> float:
    """Resolve stage_payload.sync_anchor_phrase against timeline block words[] with -130ms anticipation."""
    b_start = float(tl_block.get("start", 0.0))
    b_end = max(b_start + 0.4, float(tl_block.get("end", b_start + 2.0)))
    ant_sec = float(anticipation_ms) / 1000.0
    default_t = float(fallback) if fallback is not None else b_start

    raw_phrase = str(phrase or "").strip()
    if not raw_phrase:
        return round(max(b_start, min(b_end - 0.15, default_t)), 3)

    def _norm(tok: str) -> str:
        return re.sub(r"[^\w]+", "", str(tok or "").lower())

    p_toks = [_norm(t) for t in raw_phrase.split() if _norm(t)]
    words = list(tl_block.get("words") or [])
    anchor_start: float | None = None

    if words and p_toks:
        w_norms = [_norm(w.get("word", "")) for w in words]
        n_p = len(p_toks)
        # 1. Exact consecutive token sequence match
        for i in range(0, max(0, len(w_norms) - n_p + 1)):
            if w_norms[i : i + n_p] == p_toks:
                anchor_start = float(words[i]["start"])
                break

        # 2. Fuzzy sliding window match if alignment split/merged a token
        if anchor_start is None:
            best_score = 0.0
            best_idx = -1
            target_joined = " ".join(p_toks)
            for i in range(0, len(w_norms)):
                win_end = min(len(w_norms), i + n_p + 1)
                win_joined = " ".join(w_norms[i:win_end])
                score = difflib.SequenceMatcher(None, target_joined, win_joined).ratio()
                if score > best_score:
                    best_score = score
                    best_idx = i
            if best_score >= 0.72 and best_idx >= 0:
                anchor_start = float(words[best_idx]["start"])

    # 3. Proportional character/word-position fallback if words[] empty or phrase shifted
    if anchor_start is None:
        blk_text = str(tl_block.get("text", "") or "")
        pos = blk_text.lower().find(raw_phrase.lower())
        if pos >= 0 and len(blk_text) > 0:
            ratio = pos / float(len(blk_text))
            anchor_start = b_start + (b_end - b_start) * ratio
        elif p_toks and blk_text:
            blk_words = [_norm(w) for w in blk_text.split()]
            for wi, bw in enumerate(blk_words):
                if bw == p_toks[0]:
                    ratio = wi / float(max(1, len(blk_words)))
                    anchor_start = b_start + (b_end - b_start) * ratio
                    break

    if anchor_start is None:
        anchor_start = default_t

    resolved = anchor_start + ant_sec
    return round(max(b_start, min(b_end - 0.15, resolved)), 3)


def _build_scenes_from_stage_payload(
    episode_id: str,
    row: dict[str, str],
    script_data: dict[str, Any],
    timeline: dict[str, Any],
    span_map: dict[int, tuple[float, float]],
) -> list[dict[str, Any]]:
    """Build V8 Kinetic Letters + Bespoke SVG + Audio-Synced Spotlight scenes from stage_payload."""
    script_blocks = list(script_data.get("blocks", []) or [])
    tl_blocks_list = list(timeline.get("blocks", []) or [])
    tl_by_id = {str(b.get("id", "")): b for b in tl_blocks_list if b.get("id")}

    def get_tl(blk: dict[str, Any], idx: int) -> dict[str, Any]:
        bid = str(blk.get("id", ""))
        if bid and bid in tl_by_id:
            return tl_by_id[bid]
        if idx < len(tl_blocks_list):
            return tl_blocks_list[idx]
        return {"start": 0.0, "end": 2.0, "text": blk.get("text", ""), "words": []}

    def norm_tok(tok: str) -> str:
        return re.sub(r"[^\w]+", "", str(tok or "").lower())

    def extract_read_words(tl_blk: dict[str, Any], sentence: str, s_start: float, s_end: float) -> list[dict[str, Any]]:
        words = list(tl_blk.get("words") or [])
        s_toks = [norm_tok(t) for t in str(sentence or "").split() if norm_tok(t)]
        if not words or not s_toks:
            return []
        w_norms = [norm_tok(w.get("word", "")) for w in words]
        best_i = 0
        best_hits = -1
        for i in range(0, max(1, len(w_norms) - len(s_toks) + 1)):
            hits = sum(1 for k in range(len(s_toks)) if i + k < len(w_norms) and w_norms[i + k] == s_toks[k])
            if hits > best_hits:
                best_hits = hits
                best_i = i
        if best_hits <= 0:
            # Fallback: find first token match anywhere in block
            for i, wn in enumerate(w_norms):
                if wn == s_toks[0]:
                    best_i = i
                    break
        slice_words = words[best_i : min(len(words), best_i + len(s_toks) + 2)]
        out: list[dict[str, Any]] = []
        for w in slice_words:
            ws = max(s_start + 0.05, min(s_end - 0.15, float(w.get("start", s_start)) - 0.08))
            we = max(ws + 0.14, min(s_end - 0.1, float(w.get("end", ws + 0.25))))
            out.append({"word": str(w.get("word", "")), "start": round(ws, 3), "end": round(we, 3)})
        return out

    def densify_actions(
        actions: list[dict[str, Any]],
        run_items: list[tuple[int, dict[str, Any], dict[str, Any]]],
        s_start: float,
        s_end: float,
        max_gap: float = 2.9,
    ) -> list[dict[str, Any]]:
        """Guarantee max visual/highlight gap during spoken audio <= 3.0s using real words[]."""
        all_words: list[dict[str, Any]] = []
        for _, _, tblk in run_items:
            for w in tblk.get("words") or []:
                if isinstance(w, dict) and "start" in w:
                    all_words.append(w)
        all_words.sort(key=lambda w: float(w["start"]))

        def _pick_word(lo_b: float, hi_b: float, mid_t: float) -> tuple[float, str]:
            chosen_w = None
            best_dist = 999.0
            for w in all_words:
                ws = float(w["start"]) - 0.11
                if lo_b <= ws <= hi_b:
                    d = abs(ws - mid_t)
                    if d < best_dist:
                        best_dist = d
                        chosen_w = w
            if chosen_w is not None:
                return round(float(chosen_w["start"]) - 0.11, 3), str(chosen_w.get("word", ""))
            return round(mid_t, 3), ""

        existing = sorted(actions, key=lambda a: float(a.get("at", s_start)))
        out = list(existing)

        # Iterative midpoint subdivision guarantees strict interval <= max_gap + 0.25 (well under 3.5s)
        pts = sorted(set([round(s_start + 0.15, 3)] + [round(float(a.get("at", s_start)), 3) for a in existing] + [round(s_end - 0.15, 3)]))
        changed = True
        while changed:
            changed = False
            pts.sort()
            for idx in range(len(pts) - 1):
                t_a, t_b = pts[idx], pts[idx + 1]
                if t_b - t_a > max_gap:
                    mid = (t_a + t_b) * 0.5
                    lo_b = t_a + 0.7
                    hi_b = t_b - 0.7
                    if hi_b < lo_b:
                        at_val, w_txt = round(mid, 3), ""
                    else:
                        at_val, w_txt = _pick_word(max(lo_b, mid - 0.6), min(hi_b, mid + 0.6), mid)
                    at_val = round(max(s_start + 0.12, min(s_end - 0.18, at_val)), 3)
                    if at_val not in pts and (t_a + 0.2 < at_val < t_b - 0.2):
                        pts.append(at_val)
                        out.append({"type": "word_spotlight", "at": at_val, "word": w_txt})
                        changed = True
                        break

        out.sort(key=lambda a: float(a.get("at", s_start)))
        return out

    def resolve_v8_time(tl_blk: dict[str, Any], phrase: str | None, fallback: float) -> float:
        return _resolve_stage_anchor_time(tl_blk, phrase, -110, fallback=fallback)

    def find_word_in_block(tl_blk: dict[str, Any], word_sub: str, s_start: float, s_end: float, fallback: float) -> float:
        target = norm_tok(word_sub)
        for w in tl_blk.get("words") or []:
            if target and target in norm_tok(w.get("word", "")):
                return round(max(s_start + 0.1, min(s_end - 0.2, float(w["start"]) - 0.11)), 3)
        return round(max(s_start + 0.1, min(s_end - 0.2, fallback)), 3)

    indexed_blocks = [(idx, blk, get_tl(blk, idx)) for idx, blk in enumerate(script_blocks)]
    b1_items = [x for x in indexed_blocks if int(x[1].get("babak", 0)) == 1]
    b2_items = [x for x in indexed_blocks if int(x[1].get("babak", 0)) == 2]
    b3_items = [x for x in indexed_blocks if int(x[1].get("babak", 0)) == 3]

    b1_s, b1_e = span_map[1]
    b2_s, b2_e = span_map[2]
    b3_s, b3_e = span_map[3]

    scenes_out: list[dict[str, Any]] = []

    def add_stinger(sid: str, label: str, st_title: str, prev_end: float, next_start: float, mod: str) -> float:
        st_s = prev_end
        st_e = max(prev_end + 0.85, next_start)
        scenes_out.append(
            {
                "id": sid,
                "template": "chapter_stinger",
                "start": round(st_s, 3),
                "end": round(st_e, 3),
                "module": mod,
                "data": {"modul_label": label, "title": compact_text(st_title, 48)[0]},
            }
        )
        return round(st_e, 3)

    # =========================================================================
    # BABAK 1 — GRANULAR V8 SCENE BREAKDOWN (1 block / tight conceptual unit per scene)
    # =========================================================================
    is_ppu = episode_id.startswith("ppu")
    # Build individual runs: Seg 1 hook is run 0, each Seg 2 block becomes crisp scene (merging sub3+end on PBM)
    b1_groups: list[tuple[str, list[tuple[int, dict[str, Any], dict[str, Any]]]]] = []
    if not is_ppu:
        # pbm-01-03: [b1_hook], [b1_sub1], [b1_sub2], [b1_sub3 + b1_end]
        hook_blks = [x for x in b1_items if int(x[1].get("segmen", 1)) == 1]
        sub1 = [x for x in b1_items if x[1].get("id") == "b1_sub1"]
        sub2 = [x for x in b1_items if x[1].get("id") == "b1_sub2"]
        sub3_end = [x for x in b1_items if x[1].get("id") in ("b1_sub3", "b1_end")]
        if hook_blks:
            b1_groups.append(("seg1_hook", hook_blks))
        if sub1:
            b1_groups.append(("seg2a_k12", sub1))
        if sub2:
            b1_groups.append(("seg2b_k34", sub2))
        if sub3_end:
            b1_groups.append(("seg2c_bridge", sub3_end))
    else:
        # ppu-02-01-p1: [b1_hook], [b1_sub1], [b1_sub2], [b1_sub3], [b1_end]
        for bid, tag in (
            ("b1_hook", "seg1_hook"),
            ("b1_sub1", "seg2a_gol"),
            ("b1_sub2", "seg2b_kpts"),
            ("b1_sub3", "seg2c_dir"),
            ("b1_end", "seg2d_bridge"),
        ):
            grp = [x for x in b1_items if x[1].get("id") == bid]
            if grp:
                b1_groups.append((tag, grp))

    for g_idx, (gtag, run) in enumerate(b1_groups):
        s_start = 0.0 if g_idx == 0 else float(run[0][2]["start"])
        s_end = float(b1_groups[g_idx + 1][1][0][2]["start"]) if g_idx + 1 < len(b1_groups) else b1_e
        s_end = round(max(s_start + 1.8, s_end), 3)
        sid = f"scene-babak-1{chr(97 + g_idx)}"
        first_sp = run[0][1].get("stage_payload") or {}
        tl_blk = run[0][2]
        headline = compact_text(str(first_sp.get("headline", row.get("judul_episode", episode_id))), 50)[0]

        if gtag == "seg1_hook" and not is_ppu:
            # pbm-01-03 Segmen 1 Hook -> word_spell_morph + ear_vs_eye_trap
            words_spec: list[dict[str, Any]] = []
            actions_spec: list[dict[str, Any]] = []
            raw_items = list(first_sp.get("items") or [])
            prev_at = s_start + 0.15
            for wi, it in enumerate(raw_items[:4]):
                wid = str(it.get("id") or f"w_{wi + 1}")
                wrong_w = str(it.get("wrong", ""))
                right_w = str(it.get("right", wrong_w))
                bad_p = str(it.get("bad_part", ""))
                good_p = str(it.get("good_part", ""))
                at_idx = max(0, wrong_w.rfind(bad_p)) if bad_p else 0
                ops = [
                    {
                        "type": str(it.get("action_type", "char_swap")),
                        "at_idx": at_idx,
                        "del_len": len(bad_p) if bad_p else len(wrong_w),
                        "replacement": good_p or right_w,
                        "pill": str(it.get("pill", "")),
                    }
                ]
                w_at = resolve_v8_time(tl_blk, it.get("sync_phrase"), fallback=s_start + 0.4 + wi * 1.4)
                if wi == 0:
                    w_at = round(max(s_start + 0.2, min(s_start + 1.8, w_at)), 3)
                elif w_at <= prev_at + 0.25:
                    w_at = round(min(s_end - 1.5, prev_at + 0.7), 3)
                prev_at = w_at
                words_spec.append(
                    {
                        "id": wid,
                        "initial": wrong_w,
                        "target": right_w,
                        "pill": str(it.get("pill", "")),
                        "note": f"{wrong_w} → {right_w}",
                        "at": w_at,
                        "ops": ops,
                    }
                )
                actions_spec.append({"at": w_at, "target": wid, "type": "spell", "stagger": 0.032})

            ear_at = find_word_in_block(tl_blk, "telingamu", s_start, s_end, s_start + 7.8)
            trap_at = find_word_in_block(tl_blk, "salah", s_start, s_end, s_start + 13.5)
            eye_at = find_word_in_block(tl_blk, "empat", s_start, s_end, s_end - 3.5)
            for wi, wspec in enumerate(words_spec):
                swap_at = round(min(s_end - 0.5, max(wspec["at"] + 1.0, trap_at + wi * 1.0)), 3)
                actions_spec.append({"at": round(max(wspec["at"] + 0.4, swap_at - 0.65), 3), "target": wspec["id"], "type": "highlight_card", "tone": "danger"})
                actions_spec.append({"at": swap_at, "target": wspec["id"], "type": "swap_char", "op_idx": 0, "pill": wspec["pill"]})

            svg_hls = [
                {"part": "ear-trap", "at": ear_at, "end": round(max(ear_at + 1.5, trap_at + 1.2), 3), "tone": "danger", "scale": 1.06},
                {"part": "eye-lens", "at": round(max(s_start + 0.5, eye_at - 1.0), 3), "end": round(s_end - 0.2, 3), "tone": "correct", "scale": 1.06},
            ]
            actions_spec.extend({"type": "svg_spotlight", "at": h["at"], "target": h["part"]} for h in svg_hls)
            actions_spec = densify_actions(actions_spec, run, s_start, s_end, max_gap=2.8)

            scenes_out.append(
                {
                    "id": sid,
                    "template": "word_spell_morph",
                    "start": round(s_start, 3),
                    "end": s_end,
                    "module": "A",
                    "data": {
                        "editorial_v7": True,
                        "editorial_v8": True,
                        "primitive": "word_spell_morph",
                        "variant": "grid",
                        "title": headline,
                        "badge": "BABAK 1 • RADAR TELINGA VS MATA",
                        "svg_prop": "ear_vs_eye_trap",
                        "svg_highlights": svg_hls,
                        "words": words_spec,
                        "actions": actions_spec,
                    },
                }
            )

        elif gtag == "seg2a_k12" and not is_ppu:
            # pbm-01-03 Kelas 1 & 2 -> rule_transform_lab (taxonomy_tree) + eyd_four_pillars
            raw_items = list(first_sp.get("items") or [])
            branches = []
            prev_b = s_start + 0.2
            for bi, it in enumerate(raw_items[:2]):
                b_at = resolve_v8_time(tl_blk, it.get("sync_phrase"), fallback=s_start + 3.0 + bi * 14.0)
                if b_at <= prev_b + 0.5:
                    b_at = round(prev_b + 2.0, 3)
                prev_b = b_at
                branches.append(
                    {
                        "id": str(it.get("id") or f"k{bi + 1}"),
                        "tag": str(it.get("label", f"Kelas {bi + 1}")),
                        "label": compact_text(str(it.get("rule", "")), 52)[0],
                        "example": compact_text(str(it.get("example", "")), 48)[0],
                        "at": round(max(s_start + 0.2, min(s_end - 1.0, b_at)), 3),
                        "tone": "correct" if bi == 1 else "accent",
                    }
                )
            if len(branches) >= 2:
                branches[0]["focus_end"] = round(max(branches[0]["at"] + 1.0, branches[1]["at"] - 0.15), 3)
                branches[1]["focus_end"] = round(s_end - 0.25, 3)
            elif branches:
                branches[0]["focus_end"] = round(s_end - 0.25, 3)

            svg_hls = []
            if len(branches) >= 1:
                svg_hls.append({"part": "pilar-1", "at": branches[0]["at"], "end": branches[0]["focus_end"], "tone": "accent", "scale": 1.06})
            if len(branches) >= 2:
                svg_hls.append({"part": "pilar-2", "at": branches[1]["at"], "end": branches[1]["focus_end"], "tone": "correct", "scale": 1.06})

            actions_spec = [{"type": "branch_focus", "at": br["at"], "target": br["id"]} for br in branches]
            actions_spec.extend({"type": "svg_spotlight", "at": h["at"], "target": h["part"]} for h in svg_hls)
            actions_spec = densify_actions(actions_spec, run, s_start, s_end, max_gap=2.9)

            scenes_out.append(
                {
                    "id": sid,
                    "template": "rule_transform_lab",
                    "start": round(s_start, 3),
                    "end": s_end,
                    "module": "A",
                    "data": {
                        "editorial_v7": True,
                        "editorial_v8": True,
                        "primitive": "taxonomy_tree",
                        "title": "Kelas 1 & 2: Akhiran Asing & Bunyi f/v/p",
                        "badge": "BABAK 1 • PILAR 1 & 2 EYD V",
                        "svg_prop": "eyd_four_pillars",
                        "svg_highlights": svg_hls,
                        "branches": branches,
                        "rows": [
                            {
                                "id": br["id"],
                                "tag": br["tag"],
                                "label": br["label"],
                                "at": br["at"],
                                "focus_end": br["focus_end"],
                                "blocks": [{"text": br["example"], "tone": "correct"}],
                            }
                            for br in branches
                        ],
                        "actions": actions_spec,
                    },
                }
            )

        elif gtag == "seg2b_k34" and not is_ppu:
            # pbm-01-03 Kelas 3 & 4 -> word_spell_morph (resiko->risiko, sekedar->sekadar, karir->karier, ijin->izin)
            k34_specs = [
                {"id": "w_risiko", "initial": "resiko", "target": "risiko", "bad_part": "e", "good_part": "i", "at_idx": 1, "pill": "Vokal i", "find": "risiko"},
                {"id": "w_sekadar", "initial": "sekedar", "target": "sekadar", "bad_part": "e", "good_part": "a", "at_idx": 3, "pill": "Vokal a", "find": "sekadar"},
                {"id": "w_karier", "initial": "karir", "target": "karier", "bad_part": "i", "good_part": "ie", "at_idx": 3, "pill": "ka-ri-er", "find": "karier"},
                {"id": "w_izin", "initial": "ijin", "target": "izin", "bad_part": "j", "good_part": "z", "at_idx": 1, "pill": "Konsonan z", "find": "izin"},
            ]
            words_spec = []
            actions_spec = []
            prev_at = s_start + 0.15
            for wi, spc in enumerate(k34_specs):
                wrong_w, right_w, bad_p, good_p = spc["initial"], spc["target"], spc["bad_part"], spc["good_part"]
                at_idx = int(spc["at_idx"]) if "at_idx" in spc else max(0, wrong_w.rfind(bad_p))
                w_at = find_word_in_block(tl_blk, spc["find"], s_start, s_end, s_start + 4.0 + wi * 6.0)
                if w_at <= prev_at + 0.5:
                    w_at = round(min(s_end - 1.5, prev_at + 1.2), 3)
                spell_at = round(s_start + 0.25, 3) if wi == 0 else round(max(s_start + 0.2, w_at - 1.2), 3)
                prev_at = w_at
                words_spec.append(
                    {
                        "id": spc["id"],
                        "initial": wrong_w,
                        "target": right_w,
                        "pill": spc["pill"],
                        "note": f"{wrong_w} → {right_w}",
                        "at": spell_at,
                        "ops": [{"type": "char_swap", "at_idx": at_idx, "del_len": len(bad_p), "replacement": good_p, "pill": spc["pill"]}],
                    }
                )
                actions_spec.append({"at": spell_at, "target": spc["id"], "type": "spell", "stagger": 0.032})
                actions_spec.append({"at": round(max(spell_at + 0.35, w_at - 0.35), 3), "target": spc["id"], "type": "highlight_card", "tone": "accent"})
                actions_spec.append({"at": w_at, "target": spc["id"], "type": "swap_char", "op_idx": 0, "pill": spc["pill"]})

            # Also anchor asas & kompleks highlight notes
            asas_at = find_word_in_block(tl_blk, "asas", s_start, s_end, s_end - 6.0)
            komp_at = find_word_in_block(tl_blk, "kompleks", s_start, s_end, s_end - 3.0)
            svg_hls_k34 = [
                {"part": "lens-vowel", "at": round(s_start + 0.25, 3), "end": round(max(s_start + 2.0, words_spec[3]["at"] - 0.2), 3), "tone": "accent", "scale": 1.03},
                {"part": "shield-cons", "at": round(words_spec[3]["at"], 3), "end": round(s_end - 0.25, 3), "tone": "correct", "scale": 1.03},
            ]
            actions_spec.extend({"type": "svg_spotlight", "at": h["at"], "target": h["part"]} for h in svg_hls_k34)
            actions_spec.append({"type": "highlight_card", "target": "w_izin", "at": asas_at, "pill": "asas • kompleks", "note": "asas (satu s) & kompleks (-ks)"})
            actions_spec.append({"type": "note", "target": "w_izin", "at": komp_at, "pill": "kompleks (-ks)", "note": "izin • asas • kompleks"})
            actions_spec = densify_actions(actions_spec, run, s_start, s_end, max_gap=2.8)

            scenes_out.append(
                {
                    "id": sid,
                    "template": "word_spell_morph",
                    "start": round(s_start, 3),
                    "end": s_end,
                    "module": "A",
                    "data": {
                        "editorial_v7": True,
                        "editorial_v8": True,
                        "primitive": "word_spell_morph",
                        "variant": "grid",
                        "title": "Kelas 3 & 4: Vokal & Konsonan Serapan",
                        "badge": "BABAK 1 • PILAR 3 & 4 EYD V",
                        "svg_prop": "eyd_vowel_consonant_lens",
                        "svg_highlights": svg_hls_k34,
                        "words": words_spec,
                        "actions": actions_spec,
                    },
                }
            )

        elif gtag == "seg2c_bridge" and not is_ppu:
            # pbm-01-03 Segmen 2 Logika & Jembatan Tabel -> story_flow (split_left + open_book_glow)
            sub3_tl = run[0][2]
            end_tl = run[-1][2]
            end_sp = run[-1][1].get("stage_payload") or {}
            cards = [
                {"tag": "KELAS 1", "title": "Akhiran -sis/-ik", "text": "analisis • hipotesis", "tone": "accent", "at": find_word_in_block(end_tl, "akhiran", s_start, s_end, end_tl["start"] + 1.5)},
                {"tag": "KELAS 2", "title": "Bunyi f / v / p", "text": "aktivitas vs napas", "tone": "correct", "at": find_word_in_block(end_tl, "bunyi", s_start, s_end, end_tl["start"] + 3.0)},
                {"tag": "KELAS 3", "title": "Vokal i / e / a", "text": "risiko • karier • sekadar", "tone": "accent", "at": find_word_in_block(end_tl, "vokal", s_start, s_end, end_tl["start"] + 4.8)},
                {"tag": "KELAS 4", "title": "Konsonan Serapan", "text": "izin • asas • kompleks", "tone": "correct", "at": find_word_in_block(end_tl, "konsonan", s_start, s_end, end_tl["start"] + 6.5)},
            ]
            # Sort & stagger cleanly
            for ci, cd in enumerate(cards):
                if ci == 0:
                    cd["at"] = round(max(s_start + 0.3, min(cd["at"], s_start + 3.5)), 3)
                else:
                    cd["at"] = round(max(cards[ci - 1]["at"] + 0.65, cd["at"]), 3)
                cd["focus_end"] = round(min(s_end - 0.35, cd["at"] + 3.5), 3)

            tk_at = find_word_in_block(end_tl, "tabel", s_start, s_end, s_end - 2.8)
            card_spots = [{"idx": i, "at": c["at"], "end": c["focus_end"], "tone": c["tone"]} for i, c in enumerate(cards)]
            actions_spec = [{"type": "card_reveal", "at": c["at"], "target": c["tag"]} for c in cards]
            actions_spec.append({"type": "bridge_hint", "at": tk_at, "target": "companion_table"})
            actions_spec = densify_actions(actions_spec, run, s_start, s_end, max_gap=2.9)

            scenes_out.append(
                {
                    "id": sid,
                    "template": "story_flow",
                    "start": round(s_start, 3),
                    "end": s_end,
                    "module": "A",
                    "data": {
                        "editorial_v8": True,
                        "layout": "split_left",
                        "title": "Prinsip Peta 4 Kelas EYD V",
                        "badge": "BABAK 1 • LOGIKA & TABEL",
                        "svg_prop": "eyd_table_bridge",
                        "prop_opts": {"subtitle": "62 Entri di Tabel Bawah ↓"},
                        "cards": cards,
                        "card_spotlights": card_spots,
                        "takeaway": str(end_sp.get("table_bridge_hint", "Lengkap 62 Entri di Tabel Bawah ↓")),
                        "takeaway_at": tk_at,
                        "actions": actions_spec,
                    },
                }
            )

        elif gtag == "seg1_hook" and is_ppu:
            # ppu-02-01-p1 Segmen 1 Hook -> syntax_blocks (morph_split + word_magnet_blocks)
            mps = []
            prev_m = s_start + 0.2
            for mp in list(first_sp.get("morph_parts") or [])[:3]:
                m_at = resolve_v8_time(tl_blk, mp.get("sync_phrase"), fallback=prev_m + 2.0)
                if m_at <= prev_m + 0.6:
                    m_at = round(prev_m + 1.8, 3)
                prev_m = m_at
                mps.append({**mp, "at": round(max(s_start + 0.2, min(s_end - 0.8, m_at)), 3)})
            for mi, mp in enumerate(mps):
                mp["focus_end"] = round(mps[mi + 1]["at"] - 0.15 if mi + 1 < len(mps) else s_end - 0.25, 3)

            actions_spec = [{"type": "morph_reveal", "at": mp["at"], "target": mp.get("id", f"m_{i}")} for i, mp in enumerate(mps)]
            actions_spec = densify_actions(actions_spec, run, s_start, s_end, max_gap=2.8)

            scenes_out.append(
                {
                    "id": sid,
                    "template": "syntax_blocks",
                    "start": round(s_start, 3),
                    "end": s_end,
                    "module": "A",
                    "data": {
                        "editorial_v7": True,
                        "editorial_v8": True,
                        "primitive": "morph_split",
                        "title": headline,
                        "badge": "BABAK 1 • KONTRAS AFIKSASI",
                        "svg_prop": "affix_hook_trio",
                        "svg_highlights": [
                            {"part": "hook-1", "at": mps[0]["at"], "end": mps[0]["focus_end"], "tone": "correct", "scale": 1.04} if len(mps) > 0 else {},
                            {"part": "hook-2", "at": mps[1]["at"], "end": mps[1]["focus_end"], "tone": "accent", "scale": 1.04} if len(mps) > 1 else {},
                            {"part": "hook-3", "at": mps[2]["at"], "end": mps[2]["focus_end"], "tone": "correct", "scale": 1.04} if len(mps) > 2 else {},
                        ],
                        "morph_parts": mps,
                        "rows": [
                            {
                                "tokens": [
                                    {"text": mp.get("prefix", ""), "role": "AFIKS", "tone": "affix"},
                                    {"text": f"{mp.get('stem_head', '')}{mp.get('trigger_vowel', '')}{mp.get('stem_tail', '')}", "role": "DASAR", "tone": "neutral"},
                                    {"text": mp.get("result", ""), "role": "HASIL", "tone": "correct"},
                                ],
                                "has_result": True,
                                "meaning": compact_text(str(mp.get("pill", "")), 68)[0],
                                "at": mp["at"],
                                "focus_end": mp["focus_end"],
                            }
                            for mp in mps
                        ],
                        "actions": actions_spec,
                    },
                }
            )

        elif gtag == "seg2a_gol" and is_ppu:
            # ppu-02-01-p1 Segmen 2a Peta 4 Golongan -> rule_transform_lab + affix_position_map
            branches = []
            part_map = {"g1": "pos-prefiks", "g2": "pos-infiks", "g3": "pos-sufiks", "g4": "pos-konfiks"}
            prev_b = s_start + 0.2
            for bi, it in enumerate(list(first_sp.get("items") or [])[:4]):
                bid = str(it.get("id") or f"g{bi + 1}")
                b_at = resolve_v8_time(tl_blk, it.get("sync_phrase"), fallback=s_start + 2.5 + bi * 4.5)
                if b_at <= prev_b + 0.45:
                    b_at = round(prev_b + 1.5, 3)
                prev_b = b_at
                branches.append(
                    {
                        "id": bid,
                        "tag": str(it.get("label", f"Golongan {bi + 1}")),
                        "label": compact_text(str(it.get("rule", "")), 52)[0],
                        "example": compact_text(str(it.get("example", "")), 48)[0],
                        "at": round(max(s_start + 0.2, min(s_end - 0.8, b_at)), 3),
                        "svg_part": part_map.get(bid, "root-block"),
                    }
                )
            for bi, br in enumerate(branches):
                br["focus_end"] = round(branches[bi + 1]["at"] - 0.15 if bi + 1 < len(branches) else s_end - 0.25, 3)

            svg_hls = [{"part": br["svg_part"], "at": br["at"], "end": br["focus_end"], "tone": "accent", "scale": 1.06} for br in branches]
            actions_spec = [{"type": "branch_focus", "at": br["at"], "target": br["id"]} for br in branches]
            actions_spec.extend({"type": "svg_spotlight", "at": h["at"], "target": h["part"]} for h in svg_hls)
            actions_spec = densify_actions(actions_spec, run, s_start, s_end, max_gap=2.8)

            scenes_out.append(
                {
                    "id": sid,
                    "template": "rule_transform_lab",
                    "start": round(s_start, 3),
                    "end": s_end,
                    "module": "A",
                    "data": {
                        "editorial_v7": True,
                        "editorial_v8": True,
                        "primitive": "taxonomy_tree",
                        "title": headline,
                        "badge": "BABAK 1 • PETA 4 GOLONGAN AFIKS",
                        "svg_prop": "affix_position_map",
                        "svg_highlights": svg_hls,
                        "branches": branches,
                        "rows": [
                            {
                                "id": br["id"],
                                "tag": br["tag"],
                                "label": br["label"],
                                "at": br["at"],
                                "focus_end": br["focus_end"],
                                "blocks": [{"text": br["example"], "tone": "correct"}],
                            }
                            for br in branches
                        ],
                        "actions": actions_spec,
                    },
                }
            )

        elif gtag == "seg2b_kpts" and is_ppu:
            # ppu-02-01-p1 Segmen 2b 3 Syarat K-P-T-S -> syntax_blocks + kpts_morph_forge
            mps = []
            prev_m = s_start + 0.2
            for mi, mp in enumerate(list(first_sp.get("morph_parts") or [])[:4]):
                m_at = resolve_v8_time(tl_blk, mp.get("sync_phrase"), fallback=s_start + 4.0 + mi * 6.5)
                if m_at <= prev_m + 0.5:
                    m_at = round(prev_m + 2.0, 3)
                prev_m = m_at
                mps.append({**mp, "at": round(max(s_start + 0.2, min(s_end - 0.8, m_at)), 3)})
            for mi, mp in enumerate(mps):
                mp["focus_end"] = round(mps[mi + 1]["at"] - 0.15 if mi + 1 < len(mps) else s_end - 0.25, 3)

            svg_hls = [
                {"part": f"forge-{min(3, i + 1)}", "at": mp["at"], "end": mp["focus_end"], "tone": "correct" if mp.get("mode") == "morph_melt" else "accent", "scale": 1.05}
                for i, mp in enumerate(mps[:3])
            ]
            actions_spec = [{"type": "morph_step", "at": mp["at"], "target": mp.get("id", f"k_{i}")} for i, mp in enumerate(mps)]
            actions_spec.extend({"type": "svg_spotlight", "at": h["at"], "target": h["part"]} for h in svg_hls)
            actions_spec = densify_actions(actions_spec, run, s_start, s_end, max_gap=2.8)

            scenes_out.append(
                {
                    "id": sid,
                    "template": "syntax_blocks",
                    "start": round(s_start, 3),
                    "end": s_end,
                    "module": "A",
                    "data": {
                        "editorial_v7": True,
                        "editorial_v8": True,
                        "primitive": "morph_split",
                        "title": headline,
                        "badge": "BABAK 1 • BENGKEL PELULUHAN K-P-T-S",
                        "svg_prop": "kpts_morph_forge",
                        "svg_highlights": svg_hls,
                        "morph_parts": mps[:3],
                        "rows": [
                            {
                                "tokens": [
                                    {"text": mp.get("prefix", ""), "role": "AFIKS", "tone": "affix"},
                                    {"text": f"{mp.get('stem_head', '')}{mp.get('trigger_vowel', '')}{mp.get('stem_tail', '')}", "role": "DASAR", "tone": "neutral"},
                                    {"text": mp.get("result", ""), "role": "HASIL", "tone": "correct"},
                                ],
                                "has_result": True,
                                "meaning": compact_text(str(mp.get("pill", "")), 68)[0],
                                "at": mp["at"],
                                "focus_end": mp["focus_end"],
                            }
                            for mp in mps[:3]
                        ],
                        "actions": actions_spec,
                    },
                }
            )

        elif gtag == "seg2c_dir" and is_ppu:
            # ppu-02-01-p1 Segmen 2c Tes -kan vs -i -> story_flow (top_bottom) + action_direction_lab
            kan_at = find_word_in_block(tl_blk, "bergerak", s_start, s_end, s_start + 4.5)
            i_at = find_word_in_block(tl_blk, "diam", s_start, s_end, s_start + 11.5)
            cards = [
                {"tag": "-kan", "title": "Objek BERGERAK", "text": "melemparkan batu • menugaskan proyek", "tone": "accent", "at": kan_at, "focus_end": round(max(kan_at + 1.5, i_at - 0.2), 3)},
                {"tag": "-i", "title": "Sasaran DIAM", "text": "melempari jendela • menugasi relawan", "tone": "correct", "at": i_at, "focus_end": round(s_end - 0.25, 3)},
            ]
            svg_hls = [
                {"part": "dir-kan", "at": kan_at, "end": cards[0]["focus_end"], "tone": "accent", "scale": 1.05},
                {"part": "dir-i", "at": i_at, "end": cards[1]["focus_end"], "tone": "correct", "scale": 1.05},
            ]
            actions_spec = [{"type": "card_focus", "at": c["at"], "target": c["tag"]} for c in cards]
            actions_spec.extend({"type": "svg_spotlight", "at": h["at"], "target": h["part"]} for h in svg_hls)
            actions_spec = densify_actions(actions_spec, run, s_start, s_end, max_gap=2.8)

            scenes_out.append(
                {
                    "id": sid,
                    "template": "story_flow",
                    "start": round(s_start, 3),
                    "end": s_end,
                    "module": "A",
                    "data": {
                        "editorial_v8": True,
                        "layout": "top_bottom",
                        "title": headline,
                        "badge": "BABAK 1 • ARAH GERAK -KAN VS -I",
                        "svg_prop": "action_direction_lab",
                        "svg_highlights": svg_hls,
                        "cards": cards,
                        "card_spotlights": [{"idx": 0, "at": kan_at, "end": cards[0]["focus_end"], "tone": "accent"}, {"idx": 1, "at": i_at, "end": cards[1]["focus_end"], "tone": "correct"}],
                        "actions": actions_spec,
                    },
                }
            )

        elif gtag == "seg2d_bridge" and is_ppu:
            # ppu-02-01-p1 Segmen 2d Bridge to Companion Table -> rule_transform_lab + open_book_glow
            p_at = find_word_in_block(tl_blk, "prefiks", s_start, s_end, s_start + 1.4)
            in_at = find_word_in_block(tl_blk, "infiks", s_start, s_end, p_at + 0.9)
            su_at = find_word_in_block(tl_blk, "sufiks", s_start, s_end, in_at + 0.8)
            ko_at = find_word_in_block(tl_blk, "konfiks", s_start, s_end, su_at + 0.8)
            tk_at = find_word_in_block(tl_blk, "tabel", s_start, s_end, s_end - 1.5)
            branches = [
                {"id": "b1", "tag": "1. Prefiks", "label": "meN- • ber- • ter- • peN-", "example": "memproses", "at": p_at, "focus_end": in_at},
                {"id": "b2", "tag": "2. Infiks", "label": "-el- • -em- • -er-", "example": "gelembung", "at": in_at, "focus_end": su_at},
                {"id": "b3", "tag": "3. Sufiks", "label": "-kan (gerak) vs -i (diam)", "example": "menugasi", "at": su_at, "focus_end": ko_at},
                {"id": "b4", "tag": "4. Konfiks", "label": "ke-an • peN-an • per-an", "example": "kesejahteraan", "at": ko_at, "focus_end": round(s_end - 0.25, 3)},
            ]
            actions_spec = [{"type": "branch_focus", "at": b["at"], "target": b["id"]} for b in branches]
            actions_spec.append({"type": "bridge_hint", "at": tk_at, "target": "companion_table"})
            actions_spec = densify_actions(actions_spec, run, s_start, s_end, max_gap=2.6)

            scenes_out.append(
                {
                    "id": sid,
                    "template": "rule_transform_lab",
                    "start": round(s_start, 3),
                    "end": s_end,
                    "module": "A",
                    "data": {
                        "editorial_v7": True,
                        "editorial_v8": True,
                        "primitive": "taxonomy_tree",
                        "title": "Peta Lengkap 4 Golongan Afiks",
                        "badge": "BABAK 1 • JEMBATAN TABEL",
                        "svg_prop": "affix_table_bridge",
                        "branches": branches,
                        "rows": [{"id": b["id"], "tag": b["tag"], "label": b["label"], "at": b["at"], "focus_end": b["focus_end"], "blocks": [{"text": b["example"], "tone": "correct"}]} for b in branches],
                        "table_bridge_hint": str(first_sp.get("table_bridge_hint", "Matriks 20 Imbuhan di Tabel Bawah ↓")),
                        "cues": {"bridge_at": tk_at},
                        "actions": actions_spec,
                    },
                }
            )

    # =========================================================================
    # BABAK 2 — MULTI-DEFECT SURGERY + SLIDING WORKBENCH RAIL + WORD SWEEP
    # =========================================================================
    b2_actual_s = add_stinger("chapter-2", "BABAK 02", "02 • Bedah Kalimat Multi-Cacat", b1_e, b2_s, "A")
    b2_actual_e = round(max(b2_actual_s + 2.5, b2_e), 3)
    setup_item = next((x for x in b2_items if x[1].get("role") == "setup"), b2_items[0] if b2_items else None)
    setup_sp = (setup_item[1].get("stage_payload") or {}) if setup_item else {}
    setup_tl = setup_item[2] if setup_item else {"start": b2_actual_s, "end": b2_actual_s + 3.0, "text": "", "words": []}

    raw_sentence = str(setup_sp.get("sentence", ""))
    read_words = extract_read_words(setup_tl, raw_sentence, b2_actual_s, b2_actual_e)

    surg_actions: list[dict[str, Any]] = []
    phrase_at = resolve_v8_time(setup_tl, setup_sp.get("sync_anchor_phrase"), fallback=b2_actual_s + 0.25)
    surg_actions.append({"type": "phrase_reveal", "at": round(max(b2_actual_s + 0.1, min(b2_actual_e - 1.5, phrase_at)), 3)})

    step_fix_times: list[float] = []
    step_focus_times: list[float] = []
    prev_act_t = b2_actual_s + 0.25
    for _, blk, tl_blk in b2_items:
        role = blk.get("role")
        sp = blk.get("stage_payload") or {}
        la = sp.get("letter_action")
        if role == "step" and isinstance(la, dict):
            focus_at = round(max(prev_act_t + 0.25, min(b2_actual_e - 1.2, float(tl_blk["start"]) + 0.05)), 3)
            fix_at = resolve_v8_time(tl_blk, sp.get("sync_anchor_phrase"), fallback=focus_at + 1.5)
            fix_at = round(max(focus_at + 0.55, min(b2_actual_e - 0.5, fix_at)), 3)
            prev_act_t = fix_at
            step_focus_times.append(focus_at)
            step_fix_times.append(fix_at)
            surg_actions.append(
                {
                    "type": "focus_defect",
                    "target": la.get("target"),
                    "at": focus_at,
                    "note": f"Fokus: {sp.get('focus_word', la.get('from', ''))}",
                    "tag": "SOROT CACAT",
                    "tone": "danger",
                }
            )
            surg_actions.append(
                {
                    "type": "fix_defect",
                    "letter_type": la.get("type", "char_swap"),
                    "target": la.get("target"),
                    "from": la.get("from", ""),
                    "to": la.get("to", ""),
                    "pill": la.get("pill", ""),
                    "at": fix_at,
                    "note": la.get("note", ""),
                    "tag": la.get("pill", "KOREKSI"),
                    "tone": "correct",
                }
            )
        elif role == "chapter_end" and isinstance(la, dict):
            clean_at = resolve_v8_time(tl_blk, sp.get("sync_anchor_phrase"), fallback=float(tl_blk["start"]))
            clean_at = round(max(prev_act_t + 0.35, min(b2_actual_e - 0.3, clean_at)), 3)
            surg_actions.append(
                {
                    "type": "all_clean",
                    "at": clean_at,
                    "badge": la.get("pill", "✓ 100% BAKU"),
                    "note": la.get("note", "Seluruh cacat berhasil disunting."),
                    "tag": "SELESAI",
                    "tone": "correct",
                }
            )

    svg_hls_b2 = []
    for si in range(min(3, len(step_fix_times))):
        st_at = step_focus_times[si]
        st_end = step_focus_times[si + 1] - 0.2 if si + 1 < len(step_focus_times) else (b2_actual_e - 0.3)
        svg_hls_b2.append({"part": f"station-{si + 1}", "at": st_at, "end": round(st_end, 3), "tone": "correct", "scale": 1.05})

    # Populate dense speech-synced word spotlights alongside surgery actions
    surg_actions = densify_actions(surg_actions, b2_items, b2_actual_s, b2_actual_e, max_gap=2.9)

    b2_svg_prop = "surgery_workbench_affix" if is_ppu else "proofread_workbench"
    b2_cues = {
        "step1_at": step_fix_times[0] if len(step_fix_times) > 0 else round(b2_actual_s + 15.0, 3),
        "step2_at": step_fix_times[1] if len(step_fix_times) > 1 else round(b2_actual_s + 32.0, 3),
        "step3_at": step_fix_times[2] if len(step_fix_times) > 2 else round(b2_actual_s + 50.0, 3),
    }

    scenes_out.append(
        {
            "id": "scene-babak-2",
            "template": "sentence_surgery",
            "start": round(b2_actual_s, 3),
            "end": b2_actual_e,
            "module": "A",
            "data": {
                "editorial_v7": True,
                "editorial_v8": True,
                "primitive": "sentence_surgery",
                "title": compact_text(str(setup_sp.get("headline", "Bedah Kalimat Multi-Cacat")), 50)[0],
                "badge": "BABAK 2 • BEDAH KALIMAT",
                "svg_prop": b2_svg_prop,
                "svg_highlights": svg_hls_b2,
                "cues": b2_cues,
                "sentence": raw_sentence,
                "read_words": read_words,
                "segments": list(setup_sp.get("items") or []),
                "actions": surg_actions,
                "initial_hint": "Amati sapuan baca per kata & bedah huruf target.",
            },
        }
    )

    # =========================================================================
    # BABAK 3 — SPLIT PAIR 1, PAIR 2 & CHECKLIST SUMMARY (Unique SVG props!)
    # =========================================================================
    prev_end_2 = scenes_out[-1]["end"]
    b3_actual_s = add_stinger("chapter-3", "BABAK 03", "03 • Radar Jebakan Sejajar", prev_end_2, b3_s, "B")

    wrongs = [x for x in b3_items if x[1].get("role") == "wrong_example"]
    rights = [x for x in b3_items if x[1].get("role") == "right_example"]
    b3_end_item = next((x for x in b3_items if x[1].get("role") == "chapter_end"), None)

    pair_count = min(len(wrongs), len(rights))
    for p_idx in range(pair_count):
        w_blk, w_tl = wrongs[p_idx][1], wrongs[p_idx][2]
        r_blk, r_tl = rights[p_idx][1], rights[p_idx][2]
        w_sp = w_blk.get("stage_payload") or {}
        r_sp = r_blk.get("stage_payload") or {}

        ps_start = b3_actual_s if p_idx == 0 else scenes_out[-1]["end"]
        if p_idx + 1 < pair_count:
            ps_end = float(wrongs[p_idx + 1][2]["start"])
        elif b3_end_item:
            ps_end = float(b3_end_item[2]["start"])
        else:
            ps_end = b3_e
        ps_end = round(max(ps_start + 3.0, ps_end), 3)

        w_at = round(max(ps_start + 0.15, float(w_tl["start"]) + 0.1), 3)
        r_at = round(max(w_at + 1.0, min(ps_end - 0.8, float(r_tl["start"]) + 0.12)), 3)

        wrong_sent = str(w_sp.get("wrong_sentence", ""))
        right_sent = str(r_sp.get("right_sentence", w_sp.get("right_sentence", "")))
        w_read = extract_read_words(w_tl, wrong_sent, ps_start, ps_end)
        r_read = extract_read_words(r_tl, right_sent, ps_start, ps_end)

        dps = []
        raw_dps = list(r_sp.get("diff_pairs") or w_sp.get("diff_pairs") or [])
        for di, dp in enumerate(raw_dps):
            dp_at = find_word_in_block(r_tl, str(dp.get("right", "")), ps_start, ps_end, r_at + 0.5 + di * 2.5)
            dps.append({**dp, "at": dp_at, "end": round(min(ps_end - 0.25, dp_at + 3.2), 3)})

        if p_idx == 0:
            prop_name = "trap_meaning_duel" if is_ppu else "contrast_radar_lens"
            part_wrong = "duel-wrong" if is_ppu else "radar-wrong"
            part_right = "duel-right" if is_ppu else "radar-right"
        else:
            prop_name = "research_vs_recite_duel" if is_ppu else "napas_izin_radar"
            part_wrong = "left-broken"
            part_right = "right-fixed"

        svg_hls = [
            {"part": part_wrong, "at": w_at, "end": round(max(w_at + 1.0, r_at - 0.2), 3), "tone": "danger", "scale": 1.05},
            {"part": part_right, "at": r_at, "end": round(ps_end - 0.25, 3), "tone": "correct", "scale": 1.05},
        ]
        pair_actions = [
            {"type": "reveal_wrong", "at": w_at, "target": f"pair{p_idx + 1}_wrong"},
            {"type": "reveal_right", "at": r_at, "target": f"pair{p_idx + 1}_right"},
            *[ {"type": "badge_spot", "at": dp["at"], "target": dp.get("right", "")} for dp in dps ],
        ]
        pair_actions = densify_actions(pair_actions, [wrongs[p_idx], rights[p_idx]], ps_start, ps_end, max_gap=2.8)

        scenes_out.append(
            {
                "id": f"scene-babak-3{chr(97 + p_idx)}",
                "template": "sentence_compare",
                "start": round(ps_start, 3),
                "end": ps_end,
                "module": "B",
                "data": {
                    "editorial_v7": True,
                    "editorial_v8": True,
                    "primitive": "sentence_diff",
                    "variant": "contrast",
                    "title": compact_text(str(w_sp.get("headline", f"Radar Jebakan Pasangan {p_idx + 1}")), 50)[0],
                    "badge": f"BABAK 3 • PASANGAN {p_idx + 1}",
                    "svg_prop": prop_name,
                    "prop_opts": {"pair_key": f"pair{p_idx + 1}"},
                    "svg_highlights": svg_hls,
                    "wrong_label": "SALAH ❌",
                    "right_label": "BENAR ✅",
                    "wrong_sentence": wrong_sent,
                    "right_sentence": right_sent,
                    "pairs": [
                        {
                            "id": f"pair_{p_idx + 1}",
                            "wrong_sentence": wrong_sent,
                            "right_sentence": right_sent,
                            "diff_pairs": dps,
                            "wrong_read_words": w_read,
                            "right_read_words": r_read,
                            "wrong_at": w_at,
                            "right_at": r_at,
                            "at": w_at,
                        }
                    ],
                    "cues": {"wrong_at": w_at, "right_at": r_at},
                    "actions": pair_actions,
                },
            }
        )

    # Segmen 4 Summary Rekap Scene (b3_end)
    if b3_end_item:
        rec_s = scenes_out[-1]["end"]
        rec_e = round(max(rec_s + 2.5, b3_e), 3)
        e_blk, e_tl = b3_end_item[1], b3_end_item[2]
        e_sp = e_blk.get("stage_payload") or {}
        rule_note = str(e_sp.get("rule_note", "Cek kata dasar & huruf pembeda sebelum memilih."))
        t1_c = round(rec_s + 0.4, 3)
        t2_c = round(min(rec_e - 1.5, rec_s + 2.4), 3)
        cards = (
            [
                {"tag": "CEK 1", "title": "ubah vs rubah", "text": "makna & peluluhan s + u", "tone": "correct", "at": t1_c, "focus_end": t2_c},
                {"tag": "CEK 2", "title": "kaji vs aji • per-", "text": "mengkaji (riset) & awalan per-", "tone": "accent", "at": t2_c, "focus_end": round(rec_e - 0.25, 3)},
            ]
            if is_ppu
            else [
                {"tag": "CEK 1", "title": "sekadar • karier", "text": "vokal a bukan e • ie", "tone": "correct", "at": t1_c, "focus_end": t2_c},
                {"tag": "CEK 2", "title": "napas • izin", "text": "serapan lama p • Arab z", "tone": "accent", "at": t2_c, "focus_end": round(rec_e - 0.25, 3)},
            ]
        )
        rec_actions = densify_actions(
            [{"type": "card_focus", "at": c["at"], "target": c["tag"]} for c in cards],
            [b3_end_item],
            rec_s,
            rec_e,
            max_gap=2.4,
        )
        scenes_out.append(
            {
                "id": "scene-babak-3c",
                "template": "story_flow",
                "start": round(rec_s, 3),
                "end": rec_e,
                "module": "B",
                "data": {
                    "editorial_v8": True,
                    "layout": "split_right",
                    "title": compact_text(str(e_sp.get("headline", "Kunci Anti-Terkecoh Babak 3")), 50)[0],
                    "badge": "BABAK 3 • REKAP RADAR",
                    "svg_prop": "checklist_shield_radar",
                    "prop_opts": {"stamp": "✓ LOLOS RADAR • PPU" if is_ppu else "✓ LOLOS RADAR • EYD V"},
                    "cards": cards,
                    "takeaway": compact_text(rule_note, 68)[0],
                    "takeaway_at": round(min(rec_e - 0.4, rec_s + 3.8), 3),
                    "actions": rec_actions,
                },
            }
        )

    return scenes_out


def _find_babak_spans(timeline: dict[str, Any]) -> list[tuple[int, float, float]]:
    """Return 4 ordered (babak, start, end) spans derived from timeline blocks or chapters."""
    dur = float(timeline.get("duration_sec", 60.0))
    blocks = timeline.get("blocks", [])
    by_b: dict[int, list[dict[str, Any]]] = {}
    for b in blocks:
        by_b.setdefault(int(b.get("babak", 1)), []).append(b)
    if len(by_b) >= 4:
        spans: list[tuple[int, float, float]] = []
        for bk in (1, 2, 3, 4):
            blks = by_b.get(bk, [])
            if blks:
                spans.append((bk, float(blks[0]["start"]), float(blks[-1]["end"])))
        # Ensure Babak 4 extends to end of audio
        if spans and spans[-1][0] == 4:
            bk, bs, _ = spans[-1]
            spans[-1] = (bk, bs, dur)
        return spans

    # Fallback using chapters or proportions
    q1 = round(dur * 0.24, 3)
    q2 = round(dur * 0.56, 3)
    q3 = round(dur * 0.78, 3)
    return [(1, 0.0, q1), (2, q1, q2), (3, q2, q3), (4, q3, dur)]


def build_scene_for_episode(
    episode_id: str,
    row: dict[str, str],
    config: dict[str, Any],
    allow_mock_timeline: bool = False,
    director_plan: dict[str, Any] | None = None,
    use_v10: bool = False,
    legacy_v7: bool = False,
) -> tuple[dict[str, Any], bool, list[str], list[str]]:
    script_path = SCRIPTS_JSON_DIR / f"{episode_id}.json"
    if not script_path.exists():
        raise FileNotFoundError(f"Naskah V3 tidak ditemukan: {script_path}")
    script_data = json.loads(script_path.read_text(encoding="utf-8"))

    lesson_dir = WEB_LESSONS_DIR / episode_id
    timeline_path = lesson_dir / "timeline.json"
    audio_mp3 = lesson_dir / "audio_paced.mp3"

    if timeline_path.exists() and not allow_mock_timeline:
        timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
        preview_only = bool(timeline.get("preview_only", not audio_mp3.exists()))
    elif timeline_path.exists() and audio_mp3.exists():
        timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
        preview_only = False
    elif allow_mock_timeline:
        timeline = _synthesize_mock_timeline(episode_id, row, script_data, config)
        _atomic_write_json(timeline_path, timeline)
        preview_only = True
    else:
        raise FileNotFoundError(
            f"timeline.json tidak ditemukan di {timeline_path}. Jalankan 03b_pace_audio.py atau pakai --allow-mock-timeline."
        )

    director_cache_path = lesson_dir / "director_v6.json"
    if director_plan is None and director_cache_path.exists():
        try:
            director_plan = json.loads(director_cache_path.read_text(encoding="utf-8"))
        except Exception:
            director_plan = None

    spec_ep = _load_episode_spec(row)
    tipe_materi = str(row.get("tipe_materi") or script_data.get("tipe_materi") or "").strip().upper()
    if use_v10 or (tipe_materi in ("T07", "T08") and not legacy_v7):
        blueprint = director_plan if (isinstance(director_plan, dict) and (director_plan.get("stages") or director_plan.get("stage_props"))) else load_v10_blueprint(episode_id)
        raw_v10 = compile_bahasa_v10_scene(episode_id, row, script_data, timeline, spec_ep=spec_ep, blueprint=blueprint)
        raw_v10["preview_only"] = preview_only
        ok_v10, v10_errors, v10_metrics = validate_v10_scene(raw_v10, timeline)
        v10_warnings = [
            f"V10 lint metrics: exact={v10_metrics['exact_hits']}/{v10_metrics['total_queries']}, "
            f"cues={v10_metrics.get('total_cues')}, write={v10_metrics.get('write_cues')}, "
            f"svg={v10_metrics.get('svg_cues')}, props={v10_metrics.get('unique_svg_props')}, "
            f"gap={v10_metrics['max_speech_gap_sec']}s, syn={v10_metrics['synthetic_cue_ratio']}"
        ]
        if ok_v10:
            _atomic_write_json(lesson_dir / "scene.json", raw_v10)
        return raw_v10, ok_v10, v10_errors, v10_warnings

    dur = float(timeline["duration_sec"])
    subtes = row.get("subtes", script_data.get("subtes", "")).strip()
    judul = row.get("judul_episode", script_data.get("judul_episode", episode_id)).strip()
    vc = script_data.get("visual_cues", {})

    spans = _find_babak_spans(timeline)
    span_map = {bk: (s, e) for bk, s, e in spans}
    sentences = _collect_timeline_sentences(timeline)

    scenes: list[dict[str, Any]] = []
    b1_s, b1_e = span_map[1]
    b2_s, b2_e = span_map[2]
    b3_s, b3_e = span_map[3]
    b4_s, b4_e = span_map[4]

    # Ensure zero negative gap / zero excessive gap between scenes
    def add_stinger(sid: str, label: str, title: str, prev_end: float, next_start: float, mod: str) -> float:
        st_s = prev_end
        st_e = max(prev_end + 0.85, next_start)
        scenes.append(
            {
                "id": sid,
                "template": "chapter_stinger",
                "start": round(st_s, 3),
                "end": round(st_e, 3),
                "module": mod,
                "data": {"modul_label": label, "title": compact_text(title, 48)[0]},
            }
        )
        return round(st_e, 3)

    b4_override: dict[str, Any] = {}
    has_stage_payload = any(isinstance(b.get("stage_payload"), dict) for b in script_data.get("blocks", []))
    if has_stage_payload and not director_plan:
        scenes.extend(_build_scenes_from_stage_payload(episode_id, row, script_data, timeline, span_map))
        director_mode = "stage_payload_v7"
    elif isinstance(director_plan, dict) and all(k in director_plan for k in ("babak_1", "babak_2", "babak_3")):
        dir_scenes, b4_override = _build_scene_from_director(
            director_plan,
            episode_id,
            row,
            script_data,
            spec_ep,
            timeline,
            sentences,
            span_map,
        )
        scenes.extend(dir_scenes)
        director_mode = "cdp_v6"
    else:
        director_mode = "deterministic_v6"
        # Resolve component & SVG prop variety across Babak 1, 2, 3 so consecutive scenes
        # never share identical template/prop and each episode uses distinct visual props.
        comp1 = str(vc.get("babak_1_component", "story_flow"))
        comp2 = str(vc.get("babak_2_component", "katex_stepper"))
        comp3 = str(vc.get("babak_3_component", "sentence_compare"))

        b2_variant: str | None = None
        b2_prop: str | None = None
        b2_opts: dict[str, Any] | None = None
        b3_variant: str | None = None
        b3_prop: str | None = None
        b3_opts: dict[str, Any] | None = None

        if comp2 == comp1:
            if comp2 == "katex_stepper":
                comp2 = "split_story_math"
            elif comp2 == "sentence_compare":
                comp2 = "syntax_blocks"
            elif comp2 == "story_flow":
                comp2 = "flowchart_tracer"

        if comp2 == "sentence_compare" and comp3 == "sentence_compare":
            b2_variant = "proofread_lens"
            b2_prop = "red_pen_proofread"
            b3_variant = "contrast"
            b3_prop = "split_mirror_fix"
        elif comp3 in (comp1, comp2):
            comp3 = "sentence_compare"
            b3_variant = "contrast"
            if subtes in ("PK", "PM"):
                if comp1 != "balance_scale" and comp2 != "katex_stepper":
                    b3_prop = "trap_stamp_card"
                    b3_opts = {"word_short": "Cek Tanda a", "stamp": "✕ JEBAKAN D < 0"}
                elif comp1 != "story_flow" and comp2 != "story_flow":
                    b3_prop = "equation_machine"
                    b3_opts = {
                        "input_label": "ax²+bx+c",
                        "output_label": "-b/a & c/a",
                        "caption": "Bagi a & Minus Jumlah",
                    }
                else:
                    b3_prop = "trap_stamp_card"
                    b3_opts = {"word_short": "Cek Rumus", "stamp": "✕ JEBAKAN"}
            else:
                b3_prop = "split_mirror_fix"

        # Babak 1
        scenes.append(
            {
                "id": "scene-babak-1",
                "template": comp1,
                "start": 0.0,
                "end": round(b1_e, 3),
                "module": "A",
                "data": _build_scene_payload(
                    comp1,
                    str(vc.get("babak_1_title", f"Konsep Inti {judul}")),
                    "BABAK 1 • KONSEP INTI",
                    list(vc.get("babak_1_points", [])),
                    row,
                    script_data,
                    spec_ep,
                    1,
                    0.0,
                    b1_e,
                ),
            }
        )

        # Stinger 1->2
        b2_actual_s = add_stinger("chapter-2", "BABAK 02", "02 • Bedah Contoh Inti", b1_e, b2_s, "A")
        scenes.append(
            {
                "id": "scene-babak-2",
                "template": comp2,
                "start": b2_actual_s,
                "end": round(max(b2_actual_s + 2.0, b2_e), 3),
                "module": "A",
                "data": _build_scene_payload(
                    comp2,
                    str(vc.get("babak_2_title", f"Bedah Soal {judul}")),
                    "BABAK 2 • BEDAH CONTOH",
                    list(vc.get("babak_2_steps", [])),
                    row,
                    script_data,
                    spec_ep,
                    2,
                    b2_actual_s,
                    b2_e,
                    variant_override=b2_variant,
                    svg_prop_override=b2_prop,
                    prop_opts_override=b2_opts,
                ),
            }
        )

        # Stinger 2->3
        prev_end_2 = scenes[-1]["end"]
        b3_actual_s = add_stinger("chapter-3", "BABAK 03", "03 • Lab Kontras & Radar Jebakan", prev_end_2, b3_s, "B")
        scenes.append(
            {
                "id": "scene-babak-3",
                "template": comp3,
                "start": b3_actual_s,
                "end": round(max(b3_actual_s + 2.0, b3_e), 3),
                "module": "B",
                "data": _build_scene_payload(
                    comp3,
                    str(vc.get("babak_3_title", "Lab Kontras Salah vs Benar")),
                    "BABAK 3 • RADAR JEBAKAN",
                    [str(vc.get("babak_3_wrong", "")), str(vc.get("babak_3_right", ""))],
                    row,
                    script_data,
                    spec_ep,
                    3,
                    b3_actual_s,
                    b3_e,
                    variant_override=b3_variant,
                    svg_prop_override=b3_prop,
                    prop_opts_override=b3_opts,
                ),
            }
        )
        _apply_deterministic_v6_timings(scenes, timeline)

    # Stinger 3->4
    prev_end_3 = scenes[-1]["end"]
    b4_actual_s = add_stinger("chapter-4", "BABAK 04", "04 • Kuis Kilat UTBK", prev_end_3, b4_s, "C")
    quiz_scene = _build_v3_quiz_scene(row, timeline, script_data, b4_actual_s, max(b4_actual_s + 3.0, dur))
    if b4_override.get("svg_prop"):
        quiz_scene["data"]["svg_prop"] = b4_override["svg_prop"]
    if b4_override.get("prop_opts"):
        quiz_scene["data"]["prop_opts"] = b4_override["prop_opts"]
    if b4_override.get("keyword_mark"):
        quiz_scene["data"]["keyword_mark"] = b4_override["keyword_mark"]
    scenes.append(quiz_scene)

    scenes.append(
        {
            "id": "scene-end",
            "template": "end_card",
            "start": round(max(dur, scenes[-1]["end"]), 3),
            "end": round(max(dur, scenes[-1]["end"]) + 2.0, 3),
            "module": "C",
            "data": {
                "title": "skolace.my.id",
                "subtitle": f"Materi Selesai • {compact_text(judul, 36)[0]} ({episode_id.upper()})",
                "button_label": "↻ Ulangi Materi",
            },
        }
    )

    short_badge = compact_text(judul.split("(")[0].strip(), 24)[0]
    companion_code = str(row.get("companion_sheet", script_data.get("companion_sheet", "NONE"))).strip()
    companion_table = None
    if companion_code != "NONE":
        for tbl_src in (script_data, spec_ep or {}):
            cand_tbl = tbl_src.get("companion_reference_table") if isinstance(tbl_src, dict) else None
            if (
                isinstance(cand_tbl, dict)
                and isinstance(cand_tbl.get("columns"), list)
                and isinstance(cand_tbl.get("rows"), list)
                and len(cand_tbl["rows"]) > 0
            ):
                companion_table = cand_tbl
                break

    raw_scene: dict[str, Any] = {
        "episode_id": episode_id,
        "subbab_id": row.get("subbab_id", episode_id),
        "subtes": subtes,
        "judul": judul,
        "voice": row.get("voice", timeline.get("voice", "Varo")),
        "teaching_mode": row.get("teaching_mode", script_data.get("teaching_mode", "POLA_A_DEEP_DIVE")),
        "companion_sheet": companion_code,
        "choreography_version": "v7" if director_mode == "stage_payload_v7" else "v6",
        "director_mode": director_mode,
        "duration_sec": dur,
        "preview_only": preview_only,
        "badge_text": f"{subtes} • {short_badge}",
        "quiz_pause": timeline.get("quiz_pause"),
        "scenes": scenes,
    }
    if companion_table is not None:
        raw_scene["companion_reference_table"] = companion_table

    sanitized, ok, errors, warnings = sanitize_and_lint(raw_scene)
    if ok:
        _atomic_write_json(lesson_dir / "scene.json", sanitized)
    return sanitized, ok, errors, warnings


def update_manifest() -> Path:
    manifest_path, _ = sync_manifest_with_timelines(WEB_LESSONS_DIR)
    return manifest_path


def _run_cdp_visual_director(
    target_ids: list[str],
    all_rows: dict[str, dict[str, str]],
    config: dict[str, Any],
    args: argparse.Namespace,
) -> dict[str, dict[str, Any]]:
    """Run AI Visual Director V6 via Playwright CDP (:9222) and cache director_v6.json per episode."""
    from dotenv import load_dotenv
    from playwright.sync_api import sync_playwright

    load_dotenv(PROJECT_ROOT / ".env")
    cdp = _load_cdp_helpers()
    cdp.setup_logging()
    cdp_url = args.cdp_url or os.getenv("CDP_URL", "http://localhost:9222")
    chat_url = args.chat_url or os.getenv("LLM_CHAT_URL") or None
    target_model = args.model or cdp.DEFAULT_TARGET_MODEL
    rpm_pacer = cdp.AntiRPMPacing(max_rpm=args.max_rpm)

    plans: dict[str, dict[str, Any]] = {}
    pending_items: list[tuple[str, dict[str, str], dict[str, Any], dict[str, Any], list[dict[str, Any]]]] = []

    for eid in target_ids:
        row = all_rows.get(eid)
        if not row:
            continue
        lesson_dir = WEB_LESSONS_DIR / eid
        cache_path = lesson_dir / "director_v6.json"
        if cache_path.exists() and not args.force_cdp:
            try:
                cached = json.loads(cache_path.read_text(encoding="utf-8"))
                if isinstance(cached, dict) and all(k in cached for k in ("babak_1", "babak_2", "babak_3")):
                    print(f"[SKIP CDP] {eid}: memakai cache director_v6.json (pakai --force-cdp untuk regenerasi).")
                    plans[eid] = cached
                    continue
            except Exception:
                pass

        script_path = SCRIPTS_JSON_DIR / f"{eid}.json"
        timeline_path = lesson_dir / "timeline.json"
        if not script_path.exists():
            raise FileNotFoundError(f"Naskah V3 tidak ditemukan: {script_path}")
        script_data = json.loads(script_path.read_text(encoding="utf-8"))
        if timeline_path.exists():
            timeline = json.loads(timeline_path.read_text(encoding="utf-8"))
        elif args.allow_mock_timeline:
            timeline = _synthesize_mock_timeline(eid, row, script_data, config)
            _atomic_write_json(timeline_path, timeline)
        else:
            raise FileNotFoundError(f"timeline.json tidak ditemukan untuk {eid}: {timeline_path}")

        sentences = _collect_timeline_sentences(timeline)
        pending_items.append((eid, row, script_data, timeline, sentences))

    if not pending_items:
        return plans

    print(f"[CDP V6] Menghubungkan ke {cdp_url} | Target: {len(pending_items)} episode | Model: {target_model}")
    prompts_in_chat = 0

    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(cdp_url)
        page = cdp._pick_chat_page(browser, chat_url)
        cdp.check_page_health(page)
        if not args.no_model_switch:
            cdp.ensure_model_active(page, target_model=target_model)

        for idx, (eid, row, script_data, timeline, sentences) in enumerate(pending_items):
            print(f"\n[{idx + 1}/{len(pending_items)}] AI Visual Director V6 -> {eid} ({row.get('subtes')})")
            base_prompt = _build_v6_director_prompt(eid, row, script_data, timeline, sentences)
            last_raw = ""
            last_errors: list[str] = []
            plan_ok: dict[str, Any] | None = None

            for attempt in range(3):
                label = f"{eid}#v6#{attempt}" if attempt > 0 else f"{eid}#v6"
                try:
                    if attempt > 0:
                        time.sleep(random.uniform(args.delay_min, args.delay_max))
                    cdp.check_page_health(page)
                    if attempt > 0 or prompts_in_chat == 0 or prompts_in_chat >= 2:
                        cdp._open_new_chat(page, chat_url=chat_url)
                        prompts_in_chat = 0
                    if not args.no_model_switch:
                        cdp.ensure_model_active(page, target_model=target_model)

                    prompt_txt = (
                        base_prompt
                        if attempt == 0
                        else _build_director_repair_prompt(base_prompt, last_errors, last_raw)
                    )
                    last_raw = cdp._send_prompt_and_wait(
                        page,
                        prompt_txt,
                        label=label,
                        target_model=target_model,
                        no_model_switch=args.no_model_switch,
                        rpm_pacer=rpm_pacer,
                    )
                    prompts_in_chat += 1
                    parsed = _extract_director_json(last_raw)

                    errs: list[str] = []
                    for bk_key in ("babak_1", "babak_2", "babak_3"):
                        bk_obj = parsed.get(bk_key)
                        if not isinstance(bk_obj, dict):
                            errs.append(f"Field '{bk_key}' hilang atau bukan object.")
                            continue
                        tpl = str(bk_obj.get("template", "")).strip()
                        if tpl not in CONTENT_TEMPLATES:
                            errs.append(f"{bk_key}.template '{tpl}' tidak valid.")
                        prop = str(bk_obj.get("svg_prop", "")).strip()
                        if prop and prop not in SVG_PROP_SET:
                            errs.append(f"{bk_key}.svg_prop '{prop}' tidak ada di katalog 28 props.")

                    if errs:
                        last_errors = errs
                        print(f"  [!] Validasi V6 gagal: {errs[:3]}")
                        continue

                    parsed["episode_id"] = eid
                    parsed["generated_at"] = datetime.now().isoformat(timespec="seconds")
                    parsed["model"] = target_model

                    # Verify end-to-end build + scene_linter passes cleanly
                    _, lint_ok, lint_errs, _ = build_scene_for_episode(
                        eid,
                        row,
                        config=config,
                        allow_mock_timeline=args.allow_mock_timeline,
                        director_plan=parsed,
                    )
                    if not lint_ok:
                        last_errors = lint_errs
                        print(f"  [!] Lint scene.json V6 gagal: {lint_errs[:3]}")
                        continue

                    _atomic_write_json(WEB_LESSONS_DIR / eid / "director_v6.json", parsed)
                    plans[eid] = parsed
                    plan_ok = parsed
                    print(f"  [OK V6] {eid} director_v6.json tersimpan & tervalidasi.")
                    break
                except Exception as exc:
                    last_errors = [str(exc)]
                    print(f"  [ERR V6] {eid} attempt {attempt}: {exc}")
                    try:
                        cdp._abort_and_open_new_chat(page, chat_url=chat_url)
                        prompts_in_chat = 0
                    except Exception:
                        pass

            if plan_ok is None:
                print(f"  [WARN V6] {eid}: AI Visual Director fallback ke deterministic_v6 ({last_errors[:1]}).")

            if idx < len(pending_items) - 1:
                time.sleep(random.uniform(args.delay_min, args.delay_max))

    return plans


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build V3/V6 data-driven scene.json for Web Player.")
    parser.add_argument("--episode", help="Target episode_id tunggal atau comma-separated")
    parser.add_argument("--batch", help="Target batch_id (contoh: P05-S)")
    parser.add_argument("--samples", action="store_true", help="Proses 6 sampel pilot lintas pola")
    parser.add_argument("--all-ready", action="store_true", help="Proses semua episode dengan status_post == DONE & status_scene != DONE")
    parser.add_argument("--allow-mock-timeline", action="store_true", help="Buat timeline.json sintetis jika audio belum tersedia")
    parser.add_argument("--no-csv-update", action="store_true", help="Jangan update status_scene di master_produksi_v3.csv")
    parser.add_argument("--run-cdp", action="store_true", help="Sutradarai koreografi V6 berbasis makna audio via Playwright CDP (:9222)")
    parser.add_argument("--force-cdp", action="store_true", help="Regenerasi director_v6.json meski cache sudah ada")
    parser.add_argument("--cdp-url", type=str, default=None, help="Override CDP URL (default http://localhost:9222)")
    parser.add_argument("--chat-url", type=str, default=None, help="Override Gemini Web chat URL")
    parser.add_argument("--model", type=str, default="Neon Medium", help="Target model di Gemini Web saat --run-cdp")
    parser.add_argument("--no-model-switch", action="store_true", help="Nonaktifkan auto-switch model saat --run-cdp")
    parser.add_argument("--max-rpm", type=float, default=2.0, help="Batas kecepatan prompt per menit saat --run-cdp")
    parser.add_argument("--delay-min", type=float, default=4.0, help="Jeda minimum antar prompt CDP (detik)")
    parser.add_argument("--delay-max", type=float, default=8.0, help="Jeda maksimum antar prompt CDP (detik)")
    parser.add_argument("--v10", action="store_true", help="Kompilasi episode ke skema deklaratif V10 (stages + cues)")
    parser.add_argument("--legacy-v7", action="store_true", help="Paksa jalur legacy V7/V6 dan lewati auto-V10")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    config = load_config()
    all_rows = {r["episode_id"].strip(): r for r in load_rows()}

    target_ids: list[str] = []
    if args.episode:
        target_ids = [s.strip() for s in args.episode.split(",") if s.strip()]
    elif args.batch:
        target_ids = [r["episode_id"].strip() for r in get_batch_rows(args.batch.strip())]
    elif args.samples:
        target_ids = list(DEFAULT_SAMPLES)
    elif args.all_ready:
        target_ids = [
            r["episode_id"].strip()
            for r in all_rows.values()
            if r.get("status_post") == "DONE" and r.get("status_scene") != "DONE"
        ]
    else:
        print("[ERROR] Tentukan --episode, --batch, --samples, atau --all-ready.")
        return 1

    director_plans: dict[str, dict[str, Any]] = {}
    if args.run_cdp:
        v10_ids = [
            eid for eid in target_ids
            if args.v10 or (str((all_rows.get(eid) or {}).get("tipe_materi") or "").strip().upper() in ("T07", "T08") and not args.legacy_v7)
        ]
        v6_ids = [eid for eid in target_ids if eid not in v10_ids]
        if v10_ids:
            try:
                from scripts.v10_visual_director_cdp import run_cdp_for_episodes as _run_v10_cdp
            except ImportError:
                from v10_visual_director_cdp import run_cdp_for_episodes as _run_v10_cdp
            director_plans.update(
                _run_v10_cdp(
                    v10_ids,
                    all_rows,
                    cdp_url=args.cdp_url,
                    chat_url=args.chat_url,
                    target_model=args.model,
                    no_model_switch=args.no_model_switch,
                    max_rpm=args.max_rpm,
                    delay_min=args.delay_min,
                    delay_max=args.delay_max,
                    force=args.force_cdp,
                )
            )
        if v6_ids:
            director_plans.update(_run_cdp_visual_director(v6_ids, all_rows, config, args))

    had_error = False
    for eid in target_ids:
        row = all_rows.get(eid)
        if not row:
            print(f"[FAIL] {eid}: tidak ditemukan di master_produksi_v3.csv")
            had_error = True
            continue
        try:
            scene_data, ok, errors, warnings = build_scene_for_episode(
                eid,
                row,
                config=config,
                allow_mock_timeline=args.allow_mock_timeline,
                director_plan=director_plans.get(eid),
                use_v10=args.v10,
                legacy_v7=args.legacy_v7,
            )
            for w in warnings:
                print(f"  [WARN] {eid}: {w}")
            if not ok:
                had_error = True
                for e in errors:
                    print(f"  [ERR]  {eid}: {e}")
            else:
                if not args.no_csv_update:
                    update_row(eid, status_scene="DONE")
                mode = "PREVIEW" if scene_data["preview_only"] else "AUDIO"
                comp_flag = "YES" if scene_data.get("companion_reference_table") else "NO"
                is_v10 = str(scene_data.get("schema_version") or "") == "10.0"
                count_val = len(scene_data.get("stages") or []) if is_v10 else len(scene_data.get("scenes") or [])
                count_lbl = "stages" if is_v10 else "scenes"
                dir_mode = scene_data.get("director_mode") or ("v10" if is_v10 else "v6")
                print(
                    f"[OK] {eid} ({scene_data['subtes']}) | {count_lbl}={count_val} "
                    f"| dur={scene_data['duration_sec']:.2f}s | mode={mode} | director={dir_mode} | companion={comp_flag}"
                )
        except Exception as exc:
            had_error = True
            print(f"[FAIL] {eid}: {exc}")

    manifest_path = update_manifest()
    print(f"[MANIFEST] Updated {manifest_path}")
    return 1 if had_error else 0


if __name__ == "__main__":
    raise SystemExit(main())

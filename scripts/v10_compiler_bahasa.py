"""Data-driven Kit Bahasa (T07/T08) V10 scene.json compiler (blueprint + catalog driven, 0 synthetic spam)."""

from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.scene_linter import (
    _find_word_span_v10,
    _norm_v10,
    _resolve_anchor_v10,
    compact_text,
    validate_v10_scene,
)

CATALOG_PATH = PROJECT_ROOT / "web_player" / "js" / "v10" / "svg_packs" / "catalog.json"
BLUEPRINT_DIR = PROJECT_ROOT / "output" / "visual_director"

STAGE_ORDER = (
    "stage-01-hook",
    "stage-02-pillars",
    "stage-03-surgery",
    "stage-04-contrast",
    "stage-05-quiz",
    "stage-06-anchor",
)
STAGE_TO_BABAK = {
    "stage-01-hook": 1,
    "stage-02-pillars": 1,
    "stage-03-surgery": 2,
    "stage-04-contrast": 3,
    "stage-05-quiz": 4,
    "stage-06-anchor": 4,
}
STAGE_ROLE = {
    "stage-01-hook": "hook",
    "stage-02-pillars": "pillars",
    "stage-03-surgery": "surgery",
    "stage-04-contrast": "contrast",
    "stage-05-quiz": "quiz",
    "stage-06-anchor": "anchor",
}
STAGE_ACTOR_ID = {
    "stage-01-hook": "hook",
    "stage-02-pillars": "tax-slot-1",
    "stage-03-surgery": "surg",
    "stage-04-contrast": "trap-pane-1",
    "stage-05-quiz": "quiz-ctx",
    "stage-06-anchor": "anchor",
}

PILLAR_ICONS = (
    "suffix_tag",
    "fv_switch",
    "vowel_loupe",
    "consonant_lock",
    "affix_prefix",
    "rule_card",
)
QUIZ_VARIANT_MAP = {"VERBAL_2OPT": "2opt", "PQ_4OPT": "pq_4opt", "DS_5OPT": "ds_5opt"}
ANCHOR_VARIANTS = ("trophy", "shield", "compass_seal")
GENERIC_TAG_SYNONYMS: dict[str, tuple[str, ...]] = {
    "kesehatan": ("dokter", "pasien", "klinik", "rumah sakit", "obat", "resep", "medis", "penyakit", "terapi"),
    "medis": ("dokter", "pasien", "klinik", "terapi", "farmasi", "perawatan", "kesehatan"),
    "sains": ("laboratorium", "kimia", "fisika", "biologi", "eksperimen", "zat", "reaksi", "ilmiah"),
    "eksperimen": ("laboratorium", "uji", "tabung", "percobaan", "sampel"),
    "riset": ("penelitian", "ilmiah", "jurnal", "akademik", "observasi", "variabel", "data"),
    "sekolah": ("siswa", "murid", "guru", "kelas", "pelajaran", "ujian", "sekolah"),
    "geografi": ("gunung", "peta", "ekspedisi", "pendakian", "jalur", "wilayah", "wisata"),
    "sosial": ("masyarakat", "warga", "petani", "survei", "desa", "ekonomi", "lingkungan"),
    "imbuhan": ("afiks", "prefiks", "sufiks", "infiks", "konfiks", "awalan", "akhiran", "sisipan", "luluh"),
    "tanda_baca": ("koma", "titik", "tanda hubung", "petik", "baca", "jeda", "klausa"),
    "konjungsi": ("penghubung", "antarkalimat", "intrakalimat", "koherensi", "padahal", "sedangkan"),
    "kata_baku": ("baku", "serapan", "ejaan", "kamus", "eyd", "lafal", "huruf"),
}

_CATALOG_CACHE: tuple[list[dict[str, Any]], dict[str, dict[str, Any]]] | None = None


def load_svg_catalog() -> tuple[list[dict[str, Any]], dict[str, dict[str, Any]]]:
    """Load and cache the 30-prop SVG catalog from web_player/js/v10/svg_packs/catalog.json."""
    global _CATALOG_CACHE
    if _CATALOG_CACHE is None:
        raw = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
        entries = [dict(item) for item in raw if isinstance(item, dict) and item.get("id")]
        by_id = {str(item["id"]): item for item in entries}
        _CATALOG_CACHE = (entries, by_id)
    return _CATALOG_CACHE


def load_v10_blueprint(episode_id: str) -> dict[str, Any] | None:
    """Load cached AI Visual Director V10 blueprint if present on disk."""
    bp_path = BLUEPRINT_DIR / f"{episode_id}_v10_blueprint.json"
    if not bp_path.exists():
        return None
    try:
        data = json.loads(bp_path.read_text(encoding="utf-8"))
        if isinstance(data, dict) and isinstance(data.get("stage_props"), dict):
            return data
    except Exception:
        return None
    return None


def _toks(text: str) -> set[str]:
    return {_norm_v10(t) for t in re.split(r"\s+", str(text or "")) if len(_norm_v10(t)) >= 3}


def _det_score_hash(seed_key: str) -> int:
    digest = hashlib.sha256(seed_key.encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big")


def _extract_stage_text(script_data: dict[str, Any], stage_id: str) -> str:
    blocks = list(script_data.get("blocks") or [])
    babak = STAGE_TO_BABAK[stage_id]
    selected: list[str] = [str(script_data.get("judul_episode") or ""), str(script_data.get("subtes") or "")]
    for blk in blocks:
        role = str(blk.get("role") or "")
        b_num = int(blk.get("babak") or 1)
        if stage_id == "stage-01-hook" and role == "hook":
            selected.append(str(blk.get("text") or ""))
        elif stage_id == "stage-02-pillars" and b_num == 1 and role != "hook":
            selected.append(str(blk.get("text") or ""))
        elif stage_id == "stage-03-surgery" and b_num == 2:
            selected.append(str(blk.get("text") or ""))
        elif stage_id == "stage-04-contrast" and b_num == 3:
            selected.append(str(blk.get("text") or ""))
        elif stage_id == "stage-05-quiz" and b_num == 4 and role != "memory_anchor":
            selected.append(str(blk.get("text") or ""))
            selected.append(json.dumps(blk.get("stage_payload") or {}, ensure_ascii=False))
        elif stage_id == "stage-06-anchor" and role == "memory_anchor":
            selected.append(str(blk.get("text") or ""))
    if stage_id == "stage-05-quiz":
        qmeta = (script_data.get("visual_cues") or {}).get("babak_4_quiz") or {}
        selected.append(json.dumps(qmeta, ensure_ascii=False))
    if not any(s.strip() for s in selected[2:]):
        selected.extend(str(b.get("text") or "") for b in blocks if int(b.get("babak") or 1) == babak)
    return " ".join(selected).lower()


def _tag_relevance_score(prop: dict[str, Any], stage_text_lower: str) -> int:
    score = 0
    for raw_tag in prop.get("tags") or []:
        tag = str(raw_tag).lower().strip()
        if not tag or tag == "umum":
            continue
        tag_words = [w for w in tag.split("_") if len(w) >= 3]
        if any(w in stage_text_lower for w in tag_words):
            score += 12
        for kw in GENERIC_TAG_SYNONYMS.get(tag, ()):
            if kw in stage_text_lower:
                score += 10
    if "umum" in (prop.get("tags") or []):
        score += 1
    return score


def select_stage_props(
    episode_id: str,
    script_data: dict[str, Any],
    blueprint: dict[str, Any] | None = None,
) -> dict[str, dict[str, Any]]:
    """Select 6 distinct catalog SVG props with 0 consecutive-babak style collisions."""
    catalog, by_id = load_svg_catalog()
    bp_props = (blueprint or {}).get("stage_props") if isinstance((blueprint or {}).get("stage_props"), dict) else {}
    chosen: dict[str, dict[str, Any]] = {}
    used_ids: set[str] = set()
    prev_style: str | None = None
    babak_style: dict[int, str] = {}

    for stage_id in STAGE_ORDER:
        role = STAGE_ROLE[stage_id]
        babak = STAGE_TO_BABAK[stage_id]
        prev_babak_style = babak_style.get(babak - 1) if babak > 1 else None
        forbidden_styles = {s for s in (prev_style, prev_babak_style) if s}

        bp_entry = bp_props.get(stage_id) if isinstance(bp_props.get(stage_id), dict) else {}
        bp_pid = str(bp_entry.get("svg_prop") or "").strip()
        bp_prop = by_id.get(bp_pid)
        if (
            bp_prop is not None
            and bp_pid not in used_ids
            and (
                bp_prop.get("style") not in forbidden_styles
                or (stage_id == "stage-06-anchor" and bp_pid == "qz_anchor_trophy")
            )
        ):
            chosen_prop = bp_prop
        else:
            stage_txt = _extract_stage_text(script_data, stage_id)
            if stage_id == "stage-06-anchor" and "qz_anchor_trophy" not in used_ids:
                chosen_prop = by_id.get("qz_anchor_trophy", catalog[-1])
            else:
                pool = [p for p in catalog if p["id"] not in used_ids]
                fresh = [p for p in pool if p.get("style") not in forbidden_styles]
                if fresh:
                    pool = fresh
                role_pool = [p for p in pool if role in (p.get("roles") or [])]
                if role_pool:
                    pool = role_pool
                elif any(role in (p.get("roles") or []) for p in catalog if p["id"] not in used_ids):
                    pool = [p for p in catalog if p["id"] not in used_ids and role in (p.get("roles") or [])]

                scored = []
                for p in pool:
                    rel = _tag_relevance_score(p, stage_txt)
                    tie = _det_score_hash(f"{episode_id}::{stage_id}::{p['id']}") % 1000
                    scored.append((rel, -tie, p))
                scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
                chosen_prop = scored[0][2]

        pid = str(chosen_prop["id"])
        used_ids.add(pid)
        prev_style = str(chosen_prop.get("style") or "")
        if babak not in babak_style:
            babak_style[babak] = prev_style

        variant = bp_entry.get("prop_variant")
        if stage_id == "stage-06-anchor" and pid == "qz_anchor_trophy" and not variant:
            variant = ANCHOR_VARIANTS[_det_score_hash(f"{episode_id}::anchor_variant") % len(ANCHOR_VARIANTS)]

        pillar_icons = list(bp_entry.get("pillar_icons") or []) if isinstance(bp_entry.get("pillar_icons"), list) else []
        chosen[stage_id] = {
            "svg_prop": pid,
            "style": prev_style,
            "parts": list(chosen_prop.get("parts") or []),
            "prop_variant": variant,
            "pillar_icons": pillar_icons,
        }

    return chosen


def _char_diff(word: str, part: str, kind: str) -> dict[str, str] | None:
    if not word or not part:
        return None
    idx = word.lower().rfind(part.lower()) if kind == "old" else word.lower().find(part.lower())
    idx = word.lower().find(part.lower()) if idx < 0 else idx
    return (
        None
        if idx < 0
        else {"prefix": word[:idx], "diff": word[idx : idx + len(part)], "suffix": word[idx + len(part) :], "kind": kind}
    )


def _phrase_at(words: list[dict[str, Any]], bid: str, idx: int, span: int = 3, lead: float = -0.11) -> dict[str, Any]:
    if not words:
        return {"block": bid, "edge": "start"}
    i0 = max(0, min(len(words) - 1, idx))
    i1 = min(len(words), i0 + max(1, span))
    i0 = max(0, i1 - 2) if (i1 - i0 < 2 and i0 > 0) else i0
    toks = [str(w.get("word") or "") for w in words[i0:i1]]
    norm_t = [_norm_v10(t) for t in toks if _norm_v10(t)]
    wnorms = [_norm_v10(w.get("word", "")) for w in words]
    occ, seen = 1, 0
    for j in range(len(words) - len(norm_t) + 1):
        if norm_t and wnorms[j : j + len(norm_t)] == norm_t:
            seen += 1
            if j >= i0:
                occ = seen
                break
    return {"phrase": " ".join(toks).strip(), "occ": occ, "block_id": bid, "lead": lead}


def _match_phrase(words: list[dict[str, Any]], bid: str, desired: str | None, lead: float = -0.11) -> dict[str, Any] | None:
    cand = str(desired or "").strip()
    if not cand or not words:
        return None
    if _find_word_span_v10(words, cand, occ=1) is not None:
        return {"phrase": cand, "occ": 1, "block_id": bid, "lead": lead}
    c_toks = [_norm_v10(t) for t in cand.split() if _norm_v10(t)]
    wnorms = [_norm_v10(w.get("word", "")) for w in words]
    for width in (min(3, len(c_toks)), min(2, len(c_toks)), 1):
        for s in range(max(0, len(c_toks) - width + 1)) if width > 0 else ():
            for i in range(len(wnorms) - width + 1):
                if wnorms[i : i + width] == c_toks[s : s + width]:
                    return _phrase_at(words, bid, i, width, lead=lead)
    return None


def _find_anchor(words: list[dict[str, Any]], bid: str, desired: str | None = None, frac: float = 0.0, lead: float = -0.11) -> dict[str, Any]:
    return _match_phrase(words, bid, desired, lead=lead) or _phrase_at(
        words, bid, int((len(words) - 1) * max(0.0, min(1.0, frac))), 3, lead=lead
    )


def _end_span_anchor(words: list[dict[str, Any]], bid: str, start_anc: dict[str, Any], max_sec: float = 1.8) -> dict[str, Any] | None:
    if not words or "phrase" not in start_anc:
        return None
    hit = _find_word_span_v10(words, str(start_anc["phrase"]), int(start_anc.get("occ") or 1))
    if hit is None:
        return None
    t_goal = hit[0] + max_sec
    idx = min(range(len(words)), key=lambda i: abs(float(words[i]["end"]) - t_goal))
    if float(words[idx]["end"]) <= hit[1]:
        return None
    return _phrase_at(words, bid, idx, 2, lead=0.0)


def _end_span_for_phrase(words: list[dict[str, Any]], bid: str, phrase: str) -> dict[str, Any] | None:
    toks = [t for t in re.split(r"\s+", str(phrase or "").strip()) if _norm_v10(t)]
    if not toks or not words:
        return None
    hit = _find_word_span_v10(words, " ".join(toks), 1)
    if hit is None:
        return None
    idx = min(range(len(words)), key=lambda i: abs(float(words[i]["end"]) - hit[1]))
    return _phrase_at(words, bid, idx, 2, lead=0.0)


def _cue(cid: str, bid: str, babak: int, op: str, anchor: Any, **kw: Any) -> dict[str, Any]:
    return {"id": cid, "block_id": bid, "babak": babak, "op": op, "anchor": anchor, **{k: v for k, v in kw.items() if v is not None}}


def _resolve_cue_span(cue: dict[str, Any], timeline: dict[str, Any]) -> tuple[float, float] | None:
    bid = str(cue.get("block_id") or "")
    r1 = _resolve_anchor_v10(cue.get("anchor"), timeline, bid or None)
    if not r1["ok"]:
        return None
    r2 = _resolve_anchor_v10(cue["end_anchor"], timeline, bid or None) if cue.get("end_anchor") is not None else r1
    t0 = float(r1["start"])
    t1 = float(r2["end"]) if r2["ok"] else float(r1["end"])
    return (t0, max(t0, t1))


def _infer_icon(label: str, rule: str, idx: int) -> str:
    txt = f"{label} {rule}".lower()
    icons = (
        ("prefiks", "affix_prefix"),
        ("awalan", "affix_prefix"),
        ("infiks", "affix_infix"),
        ("sisipan", "affix_infix"),
        ("sufiks", "suffix_tag"),
        ("akhiran", "suffix_tag"),
        ("konfiks", "affix_confix"),
        ("apit", "affix_confix"),
        ("vokal", "vowel_loupe"),
        ("konsonan", "consonant_lock"),
    )
    return next((ic for kw, ic in icons if kw in txt), PILLAR_ICONS[idx % len(PILLAR_ICONS)])


def _parse_diagram(example: str, rule: str, label: str) -> dict[str, Any]:
    seg = re.split(r"[|;]", str(example or "").strip())[0].strip()
    if "→" in seg:
        left, right = [p.strip() for p in seg.split("→", 1)]
        if "+" in left:
            l1, l2 = [p.strip() for p in left.split("+", 1)]
            return {"mode": "prefix", "left": compact_text(l1, 10)[0], "mid": compact_text(l2, 10)[0], "right": compact_text(right, 15)[0]}
        return {"mode": "transform", "left": compact_text(left, 16)[0], "right": compact_text(right, 15)[0]}
    if " vs " in seg.lower():
        p0, p1 = re.split(r"\s+vs\s+", seg, maxsplit=1, flags=re.IGNORECASE)
        return {"mode": "transform", "left": compact_text(p0, 16)[0], "right": compact_text(p1, 15)[0]}
    return {"mode": "transform", "left": compact_text(re.sub(r"^\d+\.\s*", "", label or rule), 16)[0], "right": compact_text(seg or rule, 15)[0]}


def _build_hook_stage(
    hook_blk: dict[str, Any],
    next_bid: str,
    pillars: list[dict[str, Any]],
    words_map: dict[str, list[dict[str, Any]]],
    vc: dict[str, Any],
    judul: str,
    prop_cfg: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    bid, pl = str(hook_blk["id"]), hook_blk.get("stage_payload") or {}
    words, cards, sync_ph = words_map.get(bid, []), [], []
    if isinstance(pl.get("items"), list) and pl["items"]:
        for i, it in enumerate(pl["items"][:6]):
            w, r = str(it.get("wrong") or ""), str(it.get("right") or "")
            pill = str(it.get("pill") or it.get("action_type") or "Pola").strip()
            cards.append({
                "id": f"hook-card-{i+1}", "slot_id": f"hook-card-{i+1}", "tag": compact_text(pill, 22)[0],
                "tone": "danger" if i % 2 == 0 else "accent", "bad": w, "good": r,
                "bad_diff": _char_diff(w, str(it.get("bad_part") or ""), "old"),
                "good_diff": _char_diff(r, str(it.get("good_part") or ""), "new"),
                "rule": compact_text(pill, 28)[0],
            })
            sync_ph.append(str(it.get("sync_phrase") or w))
    elif isinstance(pl.get("morph_parts"), list) and pl["morph_parts"]:
        for i, mp in enumerate(pl["morph_parts"][:6]):
            stem = f"{mp.get('affix_mid','')}{mp.get('stem_head','')}{mp.get('trigger_vowel','')}{mp.get('stem_tail','')}".strip()
            res, mode, pill = str(mp.get("result") or "").strip(), str(mp.get("mode") or ""), str(mp.get("pill") or "Pola").strip()
            cards.append({
                "id": f"hook-card-{i+1}", "slot_id": f"hook-card-{i+1}", "tag": compact_text(pill, 22)[0],
                "tone": "danger" if "melt" in mode else "accent" if "lock" in mode else "correct",
                "bad": compact_text(f"{mp.get('prefix','')} + {stem}".strip(), 22)[0],
                "good": res, "rule": compact_text(pill, 28)[0],
            })
            sync_ph.append(str(mp.get("sync_phrase") or res))
    else:
        for i, pt in enumerate(list(vc.get("babak_1_points") or [])[:4]):
            cards.append({"id": f"hook-card-{i+1}", "slot_id": f"hook-card-{i+1}", "tag": f"Pola {i+1}", "tone": "accent", "good": compact_text(str(pt), 28)[0]})
            sync_ph.append("")
    if len(cards) < 2:
        cards.append({"id": "hook-card-2", "slot_id": "hook-card-2", "tag": "Kaidah", "tone": "correct", "good": compact_text(judul, 28)[0]})
        sync_ph.append("")

    chips = [{"id": f"hook-chip-{i+1}", "text": compact_text(re.sub(r"^\d+\.\s*", "", p["title"]), 20)[0], "tone": "correct" if i == 0 else ""} for i, p in enumerate(pillars[:3])]
    title = compact_text(str(pl.get("headline") or vc.get("babak_1_title") or judul), 52)[0]
    hint_cap = str((hook_blk.get("visual_hint") or {}).get("caption") or "TELINGA ≠ KAIDAH")
    actor_params: dict[str, Any] = {
        "id": "hook",
        "svg_prop": prop_cfg["svg_prop"],
        "badge": compact_text(hint_cap, 24)[0],
        "badge_tone": "danger",
        "vs_symbol": "≠",
        "cards": cards,
    }
    if prop_cfg.get("prop_variant"):
        actor_params["prop_variant"] = prop_cfg["prop_variant"]

    stage = {
        "id": "stage-01-hook",
        "block_id": bid,
        "title": title,
        "badge": "BABAK 1 • PEMBUKA",
        "enter": 0.0,
        "exit": {"block": next_bid, "edge": "start", "offset": -0.35},
        "layout": {
            "preset": "hero_hook",
            "mode": "split",
            "hero_id": "hook-hero",
            "grid_id": "hook-cards-grid",
            "slots": [{"id": c["slot_id"]} for c in cards],
            "foot": {"id": "hook-foot", "text_id": "hook-mission", "text": title, "chips": chips},
        },
        "actors": [{"type": "ear_vs_eye_duotone", "region": "hero", "params": actor_params}],
    }

    parts = list(prop_cfg.get("parts") or [])
    cues: list[dict[str, Any]] = [
        _cue("c-hook-title", bid, 1, "writeText", _phrase_at(words, bid, 0, 4), target="stage-01-hook:title"),
    ]
    if parts:
        cues.append(_cue("c-hook-svg-0", bid, 1, "drawSvgStroke", _phrase_at(words, bid, 1, 3), target=f"hook:{parts[0]}"))
    for i, c in enumerate(cards):
        anc = _find_anchor(words, bid, sync_ph[i] if i < len(sync_ph) else "", (i + 1) / (len(cards) + 1.8))
        cues.append(_cue(f"c-hook-card-{i+1}", bid, 1, "focusSlot", anc, target=c["slot_id"], tone=c.get("tone") or "accent", dim_others=False))
        cues.append(_cue(f"c-hook-w-{i+1}", bid, 1, "writeText", anc, target=f"{c['slot_id']}_tag"))
        if c.get("rule"):
            cues.append(_cue(f"c-hook-wr-{i+1}", bid, 1, "writeText", anc, target=f"{c['slot_id']}_rule"))
    if len(parts) > 1:
        mid_anc = _find_anchor(words, bid, pl.get("sync_anchor_phrase"), 0.58)
        cues.append(_cue("c-hook-svg-1", bid, 1, "drawSvgStroke", mid_anc, target=f"hook:{parts[1]}"))
        cues.append(_cue("c-hook-spot-1", bid, 1, "svgPartSpotlight", mid_anc, target=f"hook:{parts[min(2, len(parts) - 1)]}", tone="danger", end_anchor=_end_span_anchor(words, bid, mid_anc, 1.4)))
    miss_anc = _phrase_at(words, bid, max(0, len(words) - 6), 5)
    cues.append(_cue("c-hook-mission", bid, 1, "writeText", miss_anc, target="hook-mission", end_anchor=_phrase_at(words, bid, max(0, len(words) - 2), 2)))

    meta = {"cards": cards, "chips": chips, "parts": parts, "actor_id": "hook", "words": words}
    return stage, cues, meta


def _exact_or_ordered_match(words: list[dict[str, Any]], bid: str, desired: str | None, min_start: float = 0.0, lead: float = -0.11) -> dict[str, Any] | None:
    cand = str(desired or "").strip()
    if not cand or not words:
        return None
    hit = _find_word_span_v10(words, cand, occ=1)
    if hit is not None and hit[0] >= min_start - 0.05:
        return {"phrase": cand, "occ": 1, "block_id": bid, "lead": lead}
    c_toks = [_norm_v10(t) for t in cand.split() if _norm_v10(t)]
    wnorms = [_norm_v10(w.get("word", "")) for w in words]
    min_w = min(2, len(c_toks))
    for width in range(min(3, len(c_toks)), min_w - 1, -1):
        for s in range(max(0, len(c_toks) - width + 1)):
            for i in range(len(wnorms) - width + 1):
                if float(words[i]["start"]) >= min_start - 0.05 and wnorms[i : i + width] == c_toks[s : s + width]:
                    return _phrase_at(words, bid, i, width, lead=lead)
    return None


def _build_pillars_stage(
    sub_blks: list[dict[str, Any]],
    end_blk: dict[str, Any] | None,
    words_map: dict[str, list[dict[str, Any]]],
    vc: dict[str, Any],
    prop_cfg: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    primary = next((b for b in sub_blks if len((b.get("stage_payload") or {}).get("items") or []) >= 2), sub_blks[0])
    raw_items = list((primary.get("stage_payload") or {}).get("items") or [])
    if len(raw_items) < 2:
        raw_items = [{"id": f"p{i+1}", "label": str(pt), "rule": str(pt), "example": str(pt)} for i, pt in enumerate(vc.get("babak_1_points") or [])]

    _, catalog_by_id = load_svg_catalog()
    pillar_icons = list(prop_cfg.get("pillar_icons") or [])
    pillars: list[dict[str, Any]] = []
    p_sync: list[str] = []
    for idx, it in enumerate(raw_items[:6]):
        lbl = str(it.get("label") or f"Pilar {idx+1}").strip()
        rule = str(it.get("rule") or "").strip()
        ex = str(it.get("example") or "").strip()
        sid = f"tax-slot-{idx+1}"
        tone = "correct" if idx % 2 else "accent"
        chips = [compact_text(c.strip(), 24)[0] for c in re.split(r"[|,;]", ex or rule) if c.strip()][:2]
        p_obj: dict[str, Any] = {
            "id": sid,
            "slot_id": sid,
            "title": compact_text(lbl, 26)[0],
            "badge": compact_text(re.split(r"[|;]", rule)[0] or lbl, 22)[0],
            "badge_tone": tone,
            "focus_tone": tone,
            "icon_kind": _infer_icon(lbl, rule, idx),
            "diagram_parts": _parse_diagram(ex, rule, lbl),
            "chips": chips,
            "_toks": _toks(f"{lbl} {rule} {ex}"),
        }
        if idx == 0:
            p_obj["svg_prop"] = prop_cfg["svg_prop"]
        elif idx < len(pillar_icons) and str(pillar_icons[idx]) in catalog_by_id:
            p_obj["icon_prop"] = str(pillar_icons[idx])
        pillars.append(p_obj)
        p_sync.append(str(it.get("sync_phrase") or ""))

    end_pl = (end_blk or {}).get("stage_payload") or {}
    foot_txt = compact_text(str((end_blk or {}).get("visual_hint", {}).get("caption") or primary.get("stage_payload", {}).get("headline") or vc.get("babak_1_title") or "Peta Konsep"), 56)[0]
    stage = {
        "id": "stage-02-pillars",
        "block_id": str(primary["id"]),
        "badge": "BABAK 1 • PETA POLA",
        "title": compact_text(str((primary.get("stage_payload") or {}).get("headline") or vc.get("babak_1_title") or "Peta Konsep"), 52)[0],
        "enter": {"block": str(sub_blks[0]["id"]), "edge": "start", "offset": -0.2},
        "exit": {"block": str((end_blk or sub_blks[-1])["id"]), "edge": "end", "offset": 0.15},
        "layout": {
            "preset": "grid_2x2_tactile",
            "grid_id": "tax-grid",
            "slots": [{"id": p["id"]} for p in pillars],
            "foot": {"id": "tax-foot", "text_id": "tax-foot-text", "text": foot_txt, "pill_id": "tax-foot-pill", "pill": compact_text(str(end_pl.get("table_bridge_hint") or "Tabel Rujukan ↓"), 26)[0], "tone": "correct"},
        },
        "actors": [{"type": "tactile_pillar_card", "slot": p["id"], "params": {k: v for k, v in p.items() if k != "_toks"}} for p in pillars],
    }

    # Strictly sequential opening across sub_blks: tax-slot-1 -> tax-slot-2 -> ... -> tax-slot-N
    p0_words = words_map.get(str(sub_blks[0]["id"]), [])
    parts = list(prop_cfg.get("parts") or [])
    cues: list[dict[str, Any]] = [
        _cue("c-pil-title", str(sub_blks[0]["id"]), 1, "writeText", _phrase_at(p0_words, str(sub_blks[0]["id"]), 0, 4), target="stage-02-pillars:title"),
    ]
    if parts:
        cues.append(_cue("c-pil-svg-0", str(sub_blks[0]["id"]), 1, "drawSvgStroke", _phrase_at(p0_words, str(sub_blks[0]["id"]), 1, 3), target=f"tax-slot-1:{parts[0]}"))

    next_unopened = 0
    last_open_t = -1.0
    for b_idx, blk in enumerate(sub_blks):
        bid = str(blk["id"])
        words = words_map.get(bid, [])
        bpl = blk.get("stage_payload") or {}
        blk_opened_any = False

        # Try sequential match of unopened pillars in this block (never jump ahead via 1-word match)
        while next_unopened < len(pillars):
            p = pillars[next_unopened]
            sync_ph = p_sync[next_unopened]
            anc = _exact_or_ordered_match(words, bid, sync_ph, min_start=max(0.0, last_open_t))
            if anc is None:
                # Check if a later sub_blk has a better/exact match before forcing here
                in_later = any(
                    _exact_or_ordered_match(words_map.get(str(later_b["id"]), []), str(later_b["id"]), sync_ph) is not None
                    for later_b in sub_blks[b_idx + 1 :]
                )
                if in_later:
                    break
                if b_idx == len(sub_blks) - 1:
                    later_idx = next((i for i, w in enumerate(words) if float(w["start"]) >= last_open_t + 0.15), None)
                    frac_idx = int((len(words) - 1) * min(0.85, (next_unopened + 0.5) / max(1, len(pillars)))) if words else 0
                    chosen_idx = max(frac_idx, later_idx) if later_idx is not None else frac_idx
                    anc = _phrase_at(words, bid, chosen_idx, 3)
                else:
                    break
            res_anc = _resolve_anchor_v10(anc, {"blocks": [{"id": bid, "words": words}]}, bid)
            if res_anc["ok"]:
                last_open_t = max(last_open_t, float(res_anc["start"]))
            cues.extend([
                _cue(f"c-{bid}-slot-{next_unopened+1}", bid, 1, "focusSlot", anc, target=p["id"], tone=p["focus_tone"], dim_others=True),
                _cue(f"c-{bid}-wt-{next_unopened+1}", bid, 1, "writeText", anc, target=f"{p['id']}-title"),
                _cue(f"c-{bid}-wb-{next_unopened+1}", bid, 1, "writeText", anc, target=f"{p['id']}-badge"),
                _cue(f"c-{bid}-arr-{next_unopened+1}", bid, 1, "drawSvgStroke", anc, target=f"{p['id']}-diagram-arrow"),
            ])
            if next_unopened == 0 and len(parts) > 1:
                cues.append(_cue(f"c-{bid}-spot-p", bid, 1, "svgPartSpotlight", anc, target=f"tax-slot-1:{parts[1]}", tone=p["focus_tone"], end_anchor=_end_span_anchor(words, bid, anc, 1.5)))
            next_unopened += 1
            blk_opened_any = True

        if not blk_opened_any:
            sub_items = list(bpl.get("items") or bpl.get("morph_parts") or [{"sync_phrase": bpl.get("sync_anchor_phrase") or "", "label": blk.get("text", "")}])
            for s_idx, si in enumerate(sub_items):
                stoks = _toks(" ".join(str(si.get(k) or "") for k in ("label", "rule", "example", "pill", "result", "stem_tail")))
                cand = max(pillars, key=lambda p: len(stoks & p["_toks"])) if stoks else pillars[min(len(pillars) - 1, b_idx + s_idx)]
                best = cand if (stoks & cand["_toks"]) else pillars[min(len(pillars) - 1, b_idx + s_idx)]
                anc = _find_anchor(words, bid, str(si.get("sync_phrase") or bpl.get("sync_anchor_phrase") or ""), (s_idx + 0.3) / max(1, len(sub_items)))
                cues.append(_cue(f"c-{bid}-refoc-{s_idx+1}", bid, 1, "focusSlot", anc, target=best["id"], tone=best["focus_tone"], dim_others=True))
                cues.append(_cue(f"c-{bid}-wchip-{s_idx+1}", bid, 1, "writeText", anc, target=f"{best['id']}-chip-1" if best.get("chips") else f"{best['id']}-badge"))

    if end_blk:
        ebid, ewords = str(end_blk["id"]), words_map.get(str(end_blk["id"]), [])
        eanc = _find_anchor(ewords, ebid, end_pl.get("sync_anchor_phrase"), 0.55)
        cues.extend([
            _cue(f"c-{ebid}-all", ebid, 1, "focusSlot", _phrase_at(ewords, ebid, 0, 4), target=pillars[0]["id"], restore_all=True),
            _cue(f"c-{ebid}-ftxt", ebid, 1, "writeText", _phrase_at(ewords, ebid, 1, 4), target="tax-foot-text"),
            _cue(f"c-{ebid}-fpill", ebid, 1, "vocalHighlight", eanc, target="tax-foot-pill", tone="correct", end_anchor=_phrase_at(ewords, ebid, max(0, len(ewords) - 2), 2)),
        ])

    meta = {"pillars": pillars, "parts": parts, "actor_id": "tax-slot-1"}
    return stage, cues, pillars, meta


def _build_surgery_stage(
    ch2_blks: list[dict[str, Any]],
    words_map: dict[str, list[dict[str, Any]]],
    vc: dict[str, Any],
    prop_cfg: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    setup = next((b for b in ch2_blks if b.get("role") == "setup"), ch2_blks[0])
    steps = [b for b in ch2_blks if b.get("role") == "step"]
    end_b = next((b for b in ch2_blks if b.get("role") == "chapter_end"), ch2_blks[-1])
    spl, tokens, defects, char_pos, tok_idx = setup.get("stage_payload") or {}, [], {}, 0, 0
    for it in list(spl.get("items") or []):
        txt = str(it.get("text") or "").strip()
        if it.get("id") and it.get("wrong"):
            did, w, r = str(it["id"]), str(it["wrong"]), str(it.get("right") or txt)
            defects[did] = {"wrong": w, "right": r, "pos": char_pos}
            tokens.append({
                "defect_id": did, "text": w, "good": r,
                "bad_diff": _char_diff(w, str(it.get("bad_part") or ""), "old"),
                "good_diff": _char_diff(r, str(it.get("good_part") or ""), "new"),
            })
        else:
            for w in txt.split():
                tok_idx += 1
                tokens.append({"id": f"b2-w-{tok_idx}", "text": w})
        char_pos += len(txt) + 1

    panes = [{
        "id": "insp-p0",
        "tiles": [{"kind": "danger", "text": f"{max(1, len(defects))} Cacat"}],
        "rule_pill": compact_text(str((setup.get("visual_hint") or {}).get("caption") or "Scan Kalimat"), 34)[0],
        "tone": "danger",
    }]
    for idx, sb in enumerate(steps):
        la = (sb.get("stage_payload") or {}).get("letter_action") or {}
        dm = defects.get(str(la.get("target") or f"def_{idx+1}"), {})
        panes.append({
            "id": f"insp-p{idx+1}",
            "tone": "correct",
            "tiles": [{"kind": "strike", "text": dm.get("wrong") or str(la.get("from") or "?")}, {"kind": "arrow", "text": "→"}, {"kind": "correct", "text": dm.get("right") or str(la.get("to") or "?")}],
            "rule_pill": compact_text(str(la.get("pill") or la.get("note") or (sb.get("visual_hint") or {}).get("caption") or "Koreksi"), 36)[0],
        })
    ela = (end_b.get("stage_payload") or {}).get("letter_action") or {}
    clean_pane = {"id": "insp-clean", "tiles": [{"kind": "correct", "text": "✓ 100% BAKU"}], "rule_pill": compact_text(str(ela.get("note") or ela.get("pill") or "Semua cacat disunting!"), 42)[0], "tone": "correct"}
    actor_params: dict[str, Any] = {
        "id": "surg",
        "svg_prop": prop_cfg["svg_prop"],
        "rail_label": compact_text(str((setup.get("visual_hint") or {}).get("caption") or "RADAR BEDAH"), 22)[0],
        "lens_visible": False,
        "show_first_pane": True,
        "tokens": tokens,
        "inspector_panes": panes,
        "clean_pane": clean_pane,
    }
    stage = {
        "id": "stage-03-surgery",
        "block_id": str(setup["id"]),
        "title": compact_text(str(spl.get("headline") or vc.get("babak_2_title") or "Bedah Kalimat"), 52)[0],
        "badge": "BABAK 2 • BEDAH KALIMAT",
        "enter": {"block": str(setup["id"]), "edge": "start", "offset": -0.2},
        "exit": {"block": str(end_b["id"]), "edge": "end", "offset": 0.15},
        "layout": {"preset": "workbench_rail"},
        "actors": [{"type": "proofread_surgery_rail", "region": "wrap", "params": actor_params}],
    }

    sbid, swords = str(setup["id"]), words_map.get(str(setup["id"]), [])
    parts = list(prop_cfg.get("parts") or [])
    setup_sent = str(spl.get("sentence") or vc.get("babak_2_wrong") or "").strip()
    sent_anc = _find_anchor(swords, sbid, setup_sent or spl.get("sync_anchor_phrase"), 0.25)
    cues: list[dict[str, Any]] = [
        _cue("c-b2-title", sbid, 2, "writeText", _phrase_at(swords, sbid, 0, 4), target="stage-03-surgery:title"),
        _cue("c-b2-rail", sbid, 2, "drawSvgStroke", _phrase_at(swords, sbid, 0, 4), target="rail-track"),
    ]
    if parts:
        cues.append(_cue("c-b2-svg-0", sbid, 2, "drawSvgStroke", _phrase_at(swords, sbid, 1, 3), target=f"surg:{parts[0]}"))
    if setup_sent:
        cues.append(_cue(
            "c-b2-seq", sbid, 2, "writeWordSequence", sent_anc,
            target="surg-sentence", phrase=setup_sent,
            mark_words=[dm["wrong"] for dm in defects.values()],
            end_anchor=_end_span_for_phrase(swords, sbid, setup_sent) or _end_span_anchor(swords, sbid, sent_anc, 8.0) or _phrase_at(swords, sbid, max(0, len(swords) - 3), 3),
        ))
    for d_idx, (did, dm) in enumerate(defects.items()):
        anc = _find_anchor(swords, sbid, dm["wrong"], (d_idx + 1) / (len(defects) + 1.5))
        cues.append(_cue(f"c-b2-spot-{did}", sbid, 2, "vocalHighlight", anc, target=f"surg-{did}", tone="danger"))

    prev_pane, total_chars = "insp-p0", max(1, char_pos)
    for idx, sb in enumerate(steps):
        bid, words = str(sb["id"]), words_map.get(str(sb["id"]), [])
        la = (sb.get("stage_payload") or {}).get("letter_action") or {}
        did = str(la.get("target") or f"def_{idx+1}")
        dm = defects.get(did, {})
        curr_pane = f"insp-p{idx+1}"
        fix_anc = _find_anchor(words, bid, str((sb.get("stage_payload") or {}).get("sync_anchor_phrase") or dm.get("right") or ""), 0.62)
        cues.append(_cue(
            f"c-{bid}-surg", bid, 2, "charSurgery", _phrase_at(words, bid, 0, 4),
            defect_id=did, lens_x=min(860, max(60, int(90 + (dm.get("pos", 0) / total_chars) * 760))),
            hide_pane=prev_pane, show_pane=curr_pane, strike_delay=0.28, end_anchor=fix_anc,
        ))
        cues.append(_cue(f"c-{bid}-wrule", bid, 2, "writeText", _phrase_at(words, bid, 2, 4), target=f"{curr_pane}-rule"))
        if parts:
            cues.append(_cue(f"c-{bid}-svg", bid, 2, "svgPartSpotlight", fix_anc, target=f"surg:{parts[idx % len(parts)]}", tone="correct", end_anchor=_phrase_at(words, bid, max(0, len(words) - 2), 2)))
        cues.append(_cue(f"c-{bid}-hl", bid, 2, "vocalHighlight", fix_anc, target=f"surg-{did}", tone="correct", end_anchor=_phrase_at(words, bid, max(0, len(words) - 3), 3)))
        prev_pane = curr_pane

    ebid, ewords = str(end_b["id"]), words_map.get(str(end_b["id"]), [])
    first_did = next(iter(defects), None)
    clean_anc = _phrase_at(ewords, ebid, 0, 4)
    cues.extend([
        _cue(f"c-{ebid}-clean", ebid, 2, "charSurgery", clean_anc, clean=True, hide_pane=prev_pane, show_pane="insp-clean"),
        _cue(f"c-{ebid}-wclean", ebid, 2, "writeText", clean_anc, target="insp-clean-rule"),
        _cue(f"c-{ebid}-sent", ebid, 2, "vocalHighlight", _find_anchor(ewords, ebid, (end_b.get("stage_payload") or {}).get("sync_anchor_phrase"), 0.45), target=f"surg-{first_did}" if first_did else "b2-w-1", tone="correct", end_anchor=_phrase_at(ewords, ebid, max(0, len(ewords) - 3), 3)),
    ])

    meta = {"defects": defects, "parts": parts, "actor_id": "surg", "panes": panes, "total_chars": total_chars, "setup_sent": setup_sent}
    return stage, cues, meta


def _build_contrast_stage(
    ch3_blks: list[dict[str, Any]],
    words_map: dict[str, list[dict[str, Any]]],
    vc: dict[str, Any],
    prop_cfg: dict[str, Any],
) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, Any]]:
    wrongs = [b for b in ch3_blks if b.get("role") == "wrong_example"]
    rights = [b for b in ch3_blks if b.get("role") == "right_example"]
    end_b = next((b for b in ch3_blks if b.get("role") == "chapter_end"), None)
    pairs_data, cues = [], []
    headline = str((wrongs[0].get("stage_payload") or {}).get("headline") or vc.get("babak_3_title") or "Radar Jebakan")
    parts = list(prop_cfg.get("parts") or [])

    if wrongs:
        w0bid, w0words = str(wrongs[0]["id"]), words_map.get(str(wrongs[0]["id"]), [])
        cues.append(_cue("c-b3-title", w0bid, 3, "writeText", _phrase_at(w0words, w0bid, 0, 4), target="stage-04-contrast:title"))
        if parts:
            cues.append(_cue("c-b3-svg-0", w0bid, 3, "drawSvgStroke", _phrase_at(w0words, w0bid, 1, 3), target=f"trap-pane-1:{parts[0]}"))

    def _contrast_cue(bid: str, words: list[dict[str, Any]], sent: str, sid: str, dps: list[dict[str, Any]], key: str, tone: str, frac: float, sp: str | None) -> dict[str, Any]:
        anc = _find_anchor(words, bid, sent or sp, frac)
        if sent and _find_word_span_v10(words, sent, 1) is not None:
            end_anc = _end_span_for_phrase(words, bid, sent) or _end_span_anchor(words, bid, anc, 8.0)
            return _cue(f"c-{bid}-seq", bid, 3, "writeWordSequence", anc, target=sid, phrase=sent, mark_words=[str(d.get(key) or "") for d in dps], end_anchor=end_anc)
        return _cue(f"c-{bid}-wt", bid, 3, "writeText", anc, target=sid, end_anchor=_end_span_anchor(words, bid, anc, 1.5))

    block_pane_map: dict[str, str] = {}
    for i, wb in enumerate(wrongs):
        rb = rights[i] if i < len(rights) else None
        wpl, rpl = wb.get("stage_payload") or {}, (rb or {}).get("stage_payload") or {}
        wsent = str(wpl.get("wrong_sentence") or vc.get("babak_3_wrong") or "")
        rsent = str(wpl.get("right_sentence") or vc.get("babak_3_right") or "")
        dps = list(wpl.get("diff_pairs") or [])
        pid, wslot, rslot, wsid, rsid = f"trap-pane-{i+1}", f"trap{i+1}-wrong", f"trap{i+1}-right", f"trap{i+1}-wsent", f"trap{i+1}-rsent"
        p_dict: dict[str, Any] = {
            "id": pid,
            "art_kind": "ear-vs-eye" if i == 0 else "pair-badge",
            "wrong_badge": compact_text(str((wb.get("visual_hint") or {}).get("caption") or "JEBAKAN ❌"), 28)[0],
            "right_badge": compact_text(str(((rb or {}).get("visual_hint") or {}).get("caption") or "BAKU ✅"), 28)[0],
            "wrong_sentence": wsent, "right_sentence": rsent,
            "wrong_sent_id": wsid, "right_sent_id": rsid, "wrong_slot_id": wslot, "right_slot_id": rslot,
            "wrong_pills": [compact_text(f"{d.get('wrong','')} ({d.get('reason','')})", 30)[0] for d in dps[:2]],
            "right_pills": [compact_text(f"{d.get('right','')} ({d.get('reason','')})", 30)[0] for d in dps[:2]],
            "art_bad_caption": compact_text(str(dps[0].get("wrong")) if dps else "SALAH", 20)[0],
            "art_good_caption": compact_text(str(dps[0].get("right")) if dps else "BAKU", 20)[0],
        }
        if i == 0:
            p_dict["svg_prop"] = prop_cfg["svg_prop"]
        pairs_data.append(p_dict)

        wbid, wwords = str(wb["id"]), words_map.get(str(wb["id"]), [])
        block_pane_map[wbid] = pid
        if i > 0:
            cues.append(_cue(f"c-{wbid}-pane", wbid, 3, "charSurgery", _phrase_at(wwords, wbid, 0, 4), clean=True, hide_pane=f"trap-pane-{i}", show_pane=pid))
        spot_tgt = f"trap-pane-1:{parts[min(1, len(parts) - 1)]}" if (i == 0 and parts) else f"{pid}-art-wrong"
        cues.extend([
            _cue(f"c-{wbid}-art", wbid, 3, "svgPartSpotlight", _phrase_at(wwords, wbid, 0, 4), target=spot_tgt, tone="danger", end_anchor=_phrase_at(wwords, wbid, min(len(wwords) - 1, 5), 2)),
            _contrast_cue(wbid, wwords, wsent, wsid, dps, "wrong", "danger", 0.3, wpl.get("sync_anchor_phrase")),
        ])
        if rb:
            rbid, rwords = str(rb["id"]), words_map.get(str(rb["id"]), [])
            block_pane_map[rbid] = pid
            rspot = f"trap-pane-1:{parts[min(2, len(parts) - 1)]}" if (i == 0 and parts) else f"{pid}-art-right"
            cues.extend([
                _cue(f"c-{rbid}-art", rbid, 3, "svgPartSpotlight", _phrase_at(rwords, rbid, 0, 4), target=rspot, tone="correct", end_anchor=_phrase_at(rwords, rbid, min(len(rwords) - 1, 5), 2)),
                _contrast_cue(rbid, rwords, rsent, rsid, dps, "right", "correct", 0.45, rpl.get("sync_anchor_phrase")),
            ])

    note = str(((end_b or {}).get("stage_payload") or {}).get("rule_note") or (end_b or {}).get("text") or "Cek bentuk dasar & kaidah")
    seg_parts = [p.strip() for p in re.split(r"[→,;.\u2014\u2013&]|\s+-\s+|\blalu\b|\bdan\b", note) if len(p.strip()) >= 4] or [note, "Cek pola & hindari jebakan bunyi"]
    summary = [{"id": f"rule-sum-{k+1}", "tag": f"CEK {k+1}", "title": compact_text(pt, 26)[0], "sub": compact_text((end_b or {}).get("visual_hint", {}).get("caption") or "Aturan Cepat", 38)[0], "tone": "correct" if k == len(seg_parts[:3]) - 1 else "accent"} for k, pt in enumerate(seg_parts[:3])]
    if end_b:
        ebid, ewords = str(end_b["id"]), words_map.get(str(end_b["id"]), [])
        block_pane_map[ebid] = "contrast-summary"
        cues.append(_cue(f"c-{ebid}-sum", ebid, 3, "charSurgery", _phrase_at(ewords, ebid, 0, 4), clean=True, hide_pane=f"trap-pane-{max(1, len(pairs_data))}", show_pane="contrast-summary"))
        for k, sm in enumerate(summary):
            sanc = _phrase_at(ewords, ebid, int(len(ewords) * (k / max(1, len(summary)))), 3)
            cues.append(_cue(f"c-{ebid}-r{k+1}", ebid, 3, "drawSvgStroke", sanc, target=f"{sm['id']}-icon-stroke"))
            cues.append(_cue(f"c-{ebid}-wt{k+1}", ebid, 3, "writeText", sanc, target=f"{sm['id']}-title"))

    stage = {
        "id": "stage-04-contrast",
        "block_id": str(ch3_blks[0]["id"]),
        "title": compact_text(headline, 52)[0],
        "badge": "BABAK 3 • RADAR JEBAKAN",
        "enter": {"block": str(ch3_blks[0]["id"]), "edge": "start", "offset": -0.2},
        "exit": {"block": str(ch3_blks[-1]["id"]), "edge": "end", "offset": 0.15},
        "layout": {"preset": "contrast_vertical", "mode": "summary"},
        "actors": [{"type": "contrast_radar_duotone", "region": "stage", "params": {"id": "contrast-stage", "pairs": pairs_data, "rule_summary": summary, "summary_id": "contrast-summary"}}],
    }
    meta = {"pairs": pairs_data, "summary": summary, "parts": parts, "actor_id": "trap-pane-1", "block_pane_map": block_pane_map}
    return stage, cues, meta


def _build_quiz_and_anchor(
    ch4_blks: list[dict[str, Any]],
    words_map: dict[str, list[dict[str, Any]]],
    vc: dict[str, Any],
    row: dict[str, str],
    script_data: dict[str, Any],
    subtes: str,
    judul: str,
    quiz_prop_cfg: dict[str, Any],
    anchor_prop_cfg: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any], dict[str, Any]]:
    prem_b = next((b for b in ch4_blks if b.get("role") == "quiz_premise"), ch4_blks[0])
    cue_b = next((b for b in ch4_blks if b.get("role") == "quiz_pause_cue"), prem_b)
    rev_b = next((b for b in ch4_blks if b.get("role") == "quiz_reveal"), cue_b)
    anc_b = next((b for b in ch4_blks if b.get("role") == "memory_anchor"), ch4_blks[-1])

    qmeta = vc.get("babak_4_quiz") or {}
    variant = QUIZ_VARIANT_MAP.get(str(row.get("quiz_format") or script_data.get("quiz_format") or qmeta.get("format") or "VERBAL_2OPT").strip().upper(), "2opt")
    options = dict(qmeta.get("options") or {str(it["key"]).upper(): str(it["sentence"]) for it in (prem_b.get("stage_payload") or {}).get("items") or [] if it.get("key") and it.get("sentence")})
    correct = str(qmeta.get("correct") or "A").strip().upper()
    question = str(qmeta.get("question") or (prem_b.get("stage_payload") or {}).get("headline") or "Pilih jawaban paling tepat!")
    pts = list(dict.fromkeys(str(x) for it in (prem_b.get("stage_payload") or {}).get("items") or [] for x in (it.get("fixes") or it.get("defects") or []) if x))
    checkpoints = [{"id": f"qrow-{i}", "title": compact_text(p, 20)[0], "sub": f"Titik Uji {i+1}"} for i, p in enumerate(pts[:3])] or [
        {"id": f"qrow-{i}", "title": f"Opsi {k}", "sub": compact_text(str(v), 22)[0]} for i, (k, v) in enumerate(list(options.items())[:3])
    ]
    quiz_cfg = {"variant": variant, "correct": correct, "hide_premise": True, "phase_badge": "BABAK 4 • KUIS KILAT", "question_text": question, "options": options, "answer_sub": compact_text(str(rev_b.get("text") or ""), 130)[0]}

    quiz_params: dict[str, Any] = {
        **quiz_cfg,
        "id": "quiz-ctx",
        "svg_prop": quiz_prop_cfg["svg_prop"],
        "question": question,
        "header_pill": f"{len(checkpoints)} TITIK UJI",
        "checkpoints": checkpoints,
    }
    if quiz_prop_cfg.get("prop_variant"):
        quiz_params["prop_variant"] = quiz_prop_cfg["prop_variant"]

    st_quiz = {
        "id": "stage-05-quiz",
        "block_id": str(prem_b["id"]),
        "hide_head": True,
        "title": compact_text(str((prem_b.get("stage_payload") or {}).get("headline") or "Kuis Kilat"), 52)[0],
        "badge": "BABAK 4 • KUIS KILAT",
        "enter": {"block": str(prem_b["id"]), "edge": "start", "offset": -0.2},
        "exit": {"block": str(rev_b["id"]), "edge": "end", "offset": 0.18},
        "layout": {"preset": "quiz_v10_stage"},
        "actors": [{"type": "quiz_context_panel", "region": "leftPanel", "params": quiz_params}],
    }

    raw_anc = str(qmeta.get("anchor_text") or anc_b.get("text") or judul)
    r_parts = [p.strip() for p in re.split(r"[,;.]|\bsedangkan\b|\bdan\b", raw_anc) if len(p.strip()) >= 5] or [raw_anc, compact_text(judul, 56)[0]]
    rules = [{"id": f"anchor-rule-{i+1}", "num": str(i+1), "text": compact_text(rp, 64)[0], "tone": "correct" if i % 2 == 0 else "accent"} for i, rp in enumerate(r_parts[:4])]
    anc_params: dict[str, Any] = {
        "id": "anchor",
        "mode": "anchor_card",
        "init_hidden": True,
        "svg_prop": anchor_prop_cfg["svg_prop"],
        "brand_text": "skolace.my.id",
        "subtitle": compact_text(f"{subtes} • {judul}", 36)[0],
        "rules": rules,
        "replay_label": "↻ Ulangi Materi",
    }
    if anchor_prop_cfg.get("prop_variant"):
        anc_params["prop_variant"] = anchor_prop_cfg["prop_variant"]

    st_anc = {
        "id": "stage-06-anchor",
        "block_id": str(anc_b["id"]),
        "hide_top_badge": True,
        "title": compact_text(str((anc_b.get("stage_payload") or {}).get("headline") or "Jangkar Memori"), 52)[0],
        "badge": "RANGKUMAN AKHIR",
        "enter": {"block": str(anc_b["id"]), "edge": "start", "offset": -0.15},
        "exit": None,
        "layout": {"preset": "quiz_v10_stage", "mode": "anchor"},
        "actors": [{"type": "quiz_context_panel", "region": "wrap", "params": anc_params}],
    }

    pbid, cbid, rbid, abid = str(prem_b["id"]), str(cue_b["id"]), str(rev_b["id"]), str(anc_b["id"])
    pwords, cwords, rwords, awords = words_map.get(pbid, []), words_map.get(cbid, []), words_map.get(rbid, []), words_map.get(abid, [])
    q_parts = list(quiz_prop_cfg.get("parts") or [])
    a_parts = list(anchor_prop_cfg.get("parts") or [])

    cues: list[dict[str, Any]] = []
    if q_parts:
        cues.append(_cue("c-quiz-svg-0", pbid, 4, "drawSvgStroke", _phrase_at(pwords, pbid, 0, 4), target=f"quiz-ctx:{q_parts[0]}"))
    for idx, ok in enumerate(options.keys()):
        oanc = _find_anchor(pwords, pbid, f"Opsi {ok}", 0.35 + 0.3 * idx)
        cues.append(_cue(f"c-quiz-opt-{ok.lower()}", pbid, 4, "revealQuizOption", oanc, option=ok, show_wait_bar=idx == len(options) - 1))
        if idx < len(checkpoints):
            cues.append(_cue(f"c-quiz-wt-{idx}", pbid, 4, "writeText", oanc, target=f"qrow-{idx}-title"))
            if idx + 1 < len(q_parts):
                cues.append(_cue(f"c-quiz-qspot-{idx}", pbid, 4, "svgPartSpotlight", oanc, target=f"quiz-ctx:{q_parts[idx+1]}", tone="accent", end_anchor=_end_span_anchor(pwords, pbid, oanc, 1.3)))

    cues.extend([
        _cue("c-quiz-cue", cbid, 4, "svgPartSpotlight", _phrase_at(cwords, cbid, 0, 5), target="qrow-0", end_anchor=_phrase_at(cwords, cbid, max(0, len(cwords) - 3), 3)),
        _cue("c-quiz-reveal", rbid, 4, "revealQuizAnswer", {"quiz_pause": "answer_start"}, end_anchor={"block": rbid, "edge": "end", "offset": 0.15}),
        _cue("c-quiz-rev-hl", rbid, 4, "vocalHighlight", _phrase_at(rwords, rbid, 0, 4), target="qrow-0-status", tone="correct", end_anchor=_phrase_at(rwords, rbid, max(0, len(rwords) - 2), 2)),
    ])
    if q_parts:
        cues.append(_cue("c-quiz-rev-svg", rbid, 4, "svgPartSpotlight", _phrase_at(rwords, rbid, 2, 4), target=f"quiz-ctx:{q_parts[-1]}", tone="correct", end_anchor=_phrase_at(rwords, rbid, max(0, len(rwords) - 2), 2)))

    cues.append(_cue(
        "c-anchor-show", abid, 4, "showAnchor", _phrase_at(awords, abid, 0, 4),
        targets=[r["id"] for r in rules],
        end_anchor=_phrase_at(awords, abid, max(0, len(awords) - 3), 3),
    ))
    if a_parts:
        cues.append(_cue("c-anchor-svg", abid, 4, "svgPartSpotlight", _phrase_at(awords, abid, min(len(awords) - 1, 4), 4), target=f"anchor:{a_parts[1 % len(a_parts)]}", tone="correct", end_anchor=_phrase_at(awords, abid, max(0, len(awords) - 2), 2)))

    meta = {"checkpoints": checkpoints, "rules": rules, "quiz_parts": q_parts, "anchor_parts": a_parts, "options": list(options.keys())}
    return [st_quiz, st_anc], cues, quiz_cfg, meta


def _collect_valid_refs(
    hook_meta: dict[str, Any],
    pil_meta: dict[str, Any],
    surg_meta: dict[str, Any],
    con_meta: dict[str, Any],
    qa_meta: dict[str, Any],
) -> tuple[set[str], dict[str, list[str]]]:
    valid: set[str] = {
        "stage-01-hook:title", "stage-02-pillars:title", "stage-03-surgery:title", "stage-04-contrast:title",
        "hook-mission", "tax-foot-text", "tax-foot-pill", "rail-track", "surg-sentence", "insp-clean-rule",
        "contrast-summary", "trap-pane-1", "trap-pane-2",
    }
    stage_parts: dict[str, list[str]] = {}
    for c in hook_meta.get("cards") or []:
        cid = c["slot_id"]
        valid.update({cid, f"{cid}_tag", f"{cid}_rule", f"{cid}-rule"})
    for ch in hook_meta.get("chips") or []:
        valid.add(ch["id"])
    stage_parts["stage-01-hook"] = [f"hook:{p}" for p in hook_meta.get("parts") or []]
    valid.update(stage_parts["stage-01-hook"])

    for p in pil_meta.get("pillars") or []:
        pid = p["id"]
        valid.update({pid, f"{pid}-title", f"{pid}-badge", f"{pid}-diagram-arrow", f"{pid}-chip-1", f"{pid}-chip-2"})
    stage_parts["stage-02-pillars"] = [f"tax-slot-1:{p}" for p in pil_meta.get("parts") or []]
    valid.update(stage_parts["stage-02-pillars"])

    for did in surg_meta.get("defects") or {}:
        valid.add(f"surg-{did}")
    for pn in surg_meta.get("panes") or []:
        valid.add(f"{pn['id']}-rule")
    stage_parts["stage-03-surgery"] = [f"surg:{p}" for p in surg_meta.get("parts") or []]
    valid.update(stage_parts["stage-03-surgery"])

    for i, pr in enumerate(con_meta.get("pairs") or []):
        valid.update({pr["id"], pr["wrong_sent_id"], pr["right_sent_id"], pr["wrong_slot_id"], pr["right_slot_id"]})
        if not pr.get("svg_prop"):
            valid.update({f"{pr['id']}-art-wrong", f"{pr['id']}-art-right"})
    for sm in con_meta.get("summary") or []:
        valid.update({sm["id"], f"{sm['id']}-title", f"{sm['id']}-icon-stroke"})
    stage_parts["stage-04-contrast"] = [f"trap-pane-1:{p}" for p in con_meta.get("parts") or []]
    valid.update(stage_parts["stage-04-contrast"])

    for cp in qa_meta.get("checkpoints") or []:
        cid = cp["id"]
        valid.update({cid, f"{cid}-title", f"{cid}-status"})
    for r in qa_meta.get("rules") or []:
        valid.update({r["id"], f"{r['id']}-text"})
    stage_parts["stage-05-quiz"] = [f"quiz-ctx:{p}" for p in qa_meta.get("quiz_parts") or []]
    stage_parts["stage-06-anchor"] = [f"anchor:{p}" for p in qa_meta.get("anchor_parts") or []]
    valid.update(stage_parts["stage-05-quiz"])
    valid.update(stage_parts["stage-06-anchor"])
    return valid, stage_parts


def _normalize_target_alias(target: str, valid_refs: set[str]) -> str | None:
    t = str(target or "").strip()
    if not t:
        return None
    if t in valid_refs:
        return t
    if t.startswith("hook-art:"):
        cand = "hook:" + t.split(":", 1)[1]
        if cand in valid_refs:
            return cand
    if t.endswith("-title") and t.startswith("hook-card-"):
        cand = t[:-6] + "_rule"
        if cand in valid_refs:
            return cand
    if t.endswith("-subtitle") and t.startswith("tax-slot-"):
        cand = t[:-9] + "-badge"
        if cand in valid_refs:
            return cand
    if t.startswith("quiz-left:"):
        cand = "quiz-ctx:" + t.split(":", 1)[1]
        if cand in valid_refs:
            return cand
    return None


def _integrate_blueprint_cues(
    blueprint: dict[str, Any],
    base_cues: list[dict[str, Any]],
    blocks_by_id: dict[str, dict[str, Any]],
    words_map: dict[str, list[dict[str, Any]]],
    valid_refs: set[str],
    surg_meta: dict[str, Any],
    con_meta: dict[str, Any],
    qa_meta: dict[str, Any],
    timeline: dict[str, Any],
) -> list[dict[str, Any]]:
    """Compile AI Visual Director blueprint cues, anchored to timeline.json, merged with required structural ops."""
    bp_cues = list(blueprint.get("cues") or [])
    compiled: list[dict[str, Any]] = []
    seen_ops_targets: set[tuple[str, str, str]] = set()
    used_panes: list[str] = ["insp-p0"]

    for idx, bc in enumerate(bp_cues):
        if not isinstance(bc, dict) or bc.get("synthetic") is True:
            continue
        bid = str(bc.get("block_id") or "").strip()
        op = str(bc.get("op") or "").strip()
        if bid not in words_map or not words_map[bid]:
            continue
        blk = blocks_by_id.get(bid, {})
        babak = int(blk.get("babak") or 1)
        words = words_map[bid]
        trig = str(bc.get("trigger_word") or "").strip()
        anc = _match_phrase(words, bid, trig, lead=-0.11) or _phrase_at(words, bid, 0, 3, lead=-0.11)

        if op == "setTrapPane":
            pane_tgt = str(bc.get("target") or "trap-pane-2").strip()
            prev_pane = "trap-pane-1" if pane_tgt == "trap-pane-2" else "trap-pane-2"
            if pane_tgt in ("trap-pane-1", "trap-pane-2", "contrast-summary"):
                compiled.append(_cue(f"bp-{idx}", bid, babak, "charSurgery", anc, clean=True, hide_pane=prev_pane, show_pane=pane_tgt))
                seen_ops_targets.add((bid, "charSurgery", pane_tgt))
            continue

        norm_tgt = _normalize_target_alias(str(bc.get("target") or ""), valid_refs)
        if not norm_tgt:
            continue

        # Remap trap-pane-1:* targets on non-first contrast blocks to the actually visible pane/artwork
        if babak == 3 and norm_tgt.startswith("trap-pane-1:"):
            active_pane = (con_meta.get("block_pane_map") or {}).get(bid)
            if active_pane == "contrast-summary" and "rule-sum-1-icon-stroke" in valid_refs:
                norm_tgt = "rule-sum-1-icon-stroke"
            elif active_pane and active_pane != "trap-pane-1":
                suffix = "art-right" if ("right" in bid or bc.get("tone") == "correct") else "art-wrong"
                cand = f"{active_pane}-{suffix}"
                if cand in valid_refs:
                    norm_tgt = cand

        # Never run destructive WK.writeText directly on container slots; map to safe text leaf + focusSlot
        if op == "writeText":
            leaf_map = None
            if re.match(r"^hook-card-\d+$", norm_tgt):
                leaf_map = f"{norm_tgt}_rule" if f"{norm_tgt}_rule" in valid_refs else f"{norm_tgt}_tag"
                if (bid, "focusSlot", norm_tgt) not in seen_ops_targets:
                    compiled.append(_cue(f"bp-{idx}-slot", bid, babak, "focusSlot", anc, target=norm_tgt, tone="accent", dim_others=False))
                    seen_ops_targets.add((bid, "focusSlot", norm_tgt))
            elif re.match(r"^tax-slot-\d+$", norm_tgt):
                leaf_map = f"{norm_tgt}-title"
            elif re.match(r"^qrow-\d+$", norm_tgt):
                leaf_map = f"{norm_tgt}-title"
            elif re.match(r"^anchor-rule-\d+$", norm_tgt):
                leaf_map = f"{norm_tgt}-text"
            if leaf_map and leaf_map in valid_refs:
                norm_tgt = leaf_map

        extra: dict[str, Any] = {}
        if op == "writeWordSequence":
            if norm_tgt == "surg-sentence":
                sent = surg_meta.get("setup_sent") or ""
                extra["phrase"] = sent
                extra["mark_words"] = [dm["wrong"] for dm in (surg_meta.get("defects") or {}).values()]
                extra["end_anchor"] = _end_span_for_phrase(words, bid, sent) or _end_span_anchor(words, bid, anc, 8.0) or _phrase_at(words, bid, max(0, len(words) - 3), 3)
            else:
                pr = next((p for p in (con_meta.get("pairs") or []) if norm_tgt in (p["wrong_sent_id"], p["right_sent_id"])), None)
                if pr is None:
                    continue
                sent = pr["wrong_sentence"] if norm_tgt == pr["wrong_sent_id"] else pr["right_sentence"]
                if not sent or _find_word_span_v10(words, sent, 1) is None:
                    op = "writeText"
                else:
                    extra["phrase"] = sent
                    extra["end_anchor"] = _end_span_for_phrase(words, bid, sent) or _end_span_anchor(words, bid, anc, 8.0)
        elif op == "charSurgery":
            did = norm_tgt[5:] if norm_tgt.startswith("surg-") else str(bc.get("defect_id") or "")
            dm = (surg_meta.get("defects") or {}).get(did)
            if dm is None:
                continue
            d_idx = list((surg_meta.get("defects") or {}).keys()).index(did)
            curr_pane = f"insp-p{d_idx+1}"
            prev_pane = used_panes[-1]
            used_panes.append(curr_pane)
            extra.update({
                "defect_id": did,
                "lens_x": min(860, max(60, int(90 + (dm.get("pos", 0) / max(1, surg_meta.get("total_chars", 1))) * 760))),
                "hide_pane": prev_pane,
                "show_pane": curr_pane,
                "strike_delay": 0.28,
                "end_anchor": _end_span_anchor(words, bid, anc, 1.5),
            })
        elif op == "showAnchor":
            extra["targets"] = [r["id"] for r in (qa_meta.get("rules") or [])]
            extra["end_anchor"] = _phrase_at(words, bid, max(0, len(words) - 3), 3)
        elif op == "focusSlot":
            extra["tone"] = bc.get("tone") or "accent"
            extra["dim_others"] = norm_tgt.startswith("tax-slot-")
        elif op in ("svgPartSpotlight", "vocalHighlight"):
            extra["tone"] = bc.get("tone") or "accent"
            extra["end_anchor"] = _end_span_anchor(words, bid, anc, 1.4)

        compiled.append(_cue(f"bp-{idx}", bid, babak, op, anc, target=norm_tgt, **extra))
        seen_ops_targets.add((bid, op, norm_tgt))

    # Preserve essential structural cues (quiz, anchor, defects, sequential pillar slots, pane switches)
    for bc in base_cues:
        bid = str(bc.get("block_id") or "")
        op = str(bc.get("op") or "")
        tgt = str(bc.get("target") or bc.get("show_pane") or bc.get("option") or "")
        must_keep = op in ("revealQuizOption", "revealQuizAnswer", "showAnchor", "charSurgery", "focusSlot")
        if not must_keep and op in ("writeText", "writeWordSequence", "drawSvgStroke"):
            must_keep = (bid, op, tgt) not in seen_ops_targets and sum(1 for c in compiled if c.get("op") in ("writeText", "writeWordSequence")) < 14
        if must_keep and (bid, op, tgt) not in seen_ops_targets:
            compiled.append(bc)
            seen_ops_targets.add((bid, op, tgt))

    return _enforce_monotonic_and_cover_gaps(compiled, blocks_by_id, words_map, timeline, valid_refs, con_meta=con_meta)


def _enforce_monotonic_and_cover_gaps(
    cues: list[dict[str, Any]],
    blocks_by_id: dict[str, dict[str, Any]],
    words_map: dict[str, list[dict[str, Any]]],
    timeline: dict[str, Any],
    valid_refs: set[str],
    con_meta: dict[str, Any] | None = None,
) -> list[dict[str, Any]]:
    """Sort cues chronologically, enforce tax-slot-1..N ordering, and fill wide gaps with semantic active-stage cues (0 synthetic)."""
    # 1. Enforce sequential tax-slot-1..N first-appearance times (earliest cue per slot)
    earliest_slot: dict[int, tuple[float, dict[str, Any]]] = {}
    for c in cues:
        tgt = str(c.get("target") or "")
        m = re.match(r"^tax-slot-(\d+)$", tgt)
        if m and not c.get("restore_all"):
            s_num = int(m.group(1))
            sp = _resolve_cue_span(c, timeline)
            if sp is not None and (s_num not in earliest_slot or sp[0] < earliest_slot[s_num][0]):
                earliest_slot[s_num] = (sp[0], c)
    last_t = -1.0
    for slot_num in sorted(earliest_slot):
        t0, cue = earliest_slot[slot_num]
        if t0 < last_t:
            bid = str(cue.get("block_id") or "")
            words = words_map.get(bid, [])
            later = next((i for i, w in enumerate(words) if float(w["start"]) >= last_t + 0.15), None)
            if later is not None:
                cue["anchor"] = _phrase_at(words, bid, later, 3)
                t0 = float(words[later]["start"]) - 0.11
        last_t = max(last_t, t0)

    # 2. Fill any >1.75s intra-babak speech gap using ONLY non-synthetic active stage SVG/HTML semantic cues
    stage_active_targets = {
        1: [r for r in sorted(valid_refs) if r.startswith("hook:") or r.startswith("tax-slot-1:")],
        2: [r for r in sorted(valid_refs) if r.startswith("surg:")],
        3: [r for r in sorted(valid_refs) if r.startswith("trap-pane-1:") or r.endswith("-art-wrong") or r.endswith("-art-right")],
        4: [r for r in sorted(valid_refs) if r.startswith("quiz-ctx:") or r.startswith("anchor:")],
    }
    block_pane_map = (con_meta or {}).get("block_pane_map") or {}
    tl_blocks = list(timeline.get("blocks") or [])
    gap_idx = 0
    unfillable_gaps: set[tuple[float, float]] = set()
    for _ in range(60):
        # Check speech gaps using validate_v10_scene's gap calculation without triggering structural errors
        resolved = []
        for idx, c in enumerate(cues):
            sp = _resolve_cue_span(c, timeline)
            if sp is not None:
                bid = str(c.get("block_id") or "")
                bmeta = blocks_by_id.get(bid, {})
                resolved.append({"id": c.get("id"), "idx": idx, "block_id": bid, "babak": c.get("babak") or bmeta.get("babak"), "role": str(bmeta.get("role") or ""), "start": sp[0], "end": sp[1]})
        if len(resolved) < 2:
            break
        resolved.sort(key=lambda item: (item["start"], item["end"], item["idx"]))
        qp = timeline.get("quiz_pause") if isinstance(timeline.get("quiz_pause"), dict) else None
        active = resolved[0]
        active_end = active["end"]
        worst_gap, worst_pair = 0.0, None
        for curr in resolved[1:]:
            skip = (
                active["babak"] != curr["babak"]
                or (active["role"] == "chapter_end" and curr["block_id"] != active["block_id"])
                or (isinstance(qp, dict) and active["end"] <= float(qp.get("start", 0)) + 0.5 and curr["start"] >= float(qp.get("end", 0)) - 0.5)
                or (active["role"] == "quiz_pause_cue" and curr["role"] == "quiz_reveal")
            )
            if skip:
                active, active_end = curr, curr["end"]
                continue
            gap = curr["start"] - active_end
            pair_key = (round(active_end, 3), round(curr["start"], 3))
            if gap > worst_gap and pair_key not in unfillable_gaps:
                worst_gap, worst_pair = gap, pair_key
            if curr["end"] > active_end:
                active, active_end = curr, curr["end"]
        if worst_gap <= 1.75 or worst_pair is None:
            break

        gap_start, gap_end = worst_pair
        t_mid = min(gap_start + 1.35, (gap_start + gap_end) * 0.5)
        blk = next((b for b in tl_blocks if float(b.get("start", 0)) - 0.2 <= t_mid <= float(b.get("end", 0)) + 0.2), None)
        if blk is None:
            # Inter-block silence: pick block containing remaining uncovered speech in [gap_start, gap_end]
            blk = next(
                (
                    b for b in tl_blocks
                    if float(b.get("end", 0)) > gap_start + 0.25 and float(b.get("start", 0)) < gap_end - 0.25
                ),
                None,
            )
            if blk is None:
                unfillable_gaps.add(worst_pair)
                continue
            t_mid = max(float(blk.get("start", 0)) + 0.05, min(float(blk.get("end", 0)) - 0.1, gap_start + 1.35))
        bid = str(blk.get("id") or "")
        words = words_map.get(bid, [])
        if not words:
            unfillable_gaps.add(worst_pair)
            continue
        w_idx = min(range(len(words)), key=lambda i: abs(float(words[i]["start"]) - t_mid))
        babak = int(blk.get("babak") or 1)
        role = str(blk.get("role") or "")
        if babak == 1:
            pool = [r for r in valid_refs if r.startswith("hook:" if role == "hook" else "tax-slot-1:")]
        elif babak == 3:
            pane_id = block_pane_map.get(bid)
            if pane_id == "contrast-summary":
                pool = [r for r in valid_refs if re.match(r"^rule-sum-\d+-icon-stroke$", r)]
            elif pane_id == "trap-pane-1":
                pool = [r for r in valid_refs if r.startswith("trap-pane-1:")]
            elif pane_id:
                pool = [r for r in valid_refs if r.startswith(f"{pane_id}-art-")]
            else:
                pool = stage_active_targets.get(3, [])
        elif babak == 4 and role == "memory_anchor":
            pool = [r for r in valid_refs if r.startswith("anchor:")]
        elif babak == 4:
            pool = [r for r in valid_refs if r.startswith("quiz-ctx:")]
        else:
            pool = stage_active_targets.get(babak, [])
        if not pool:
            unfillable_gaps.add(worst_pair)
            continue
        tgt = sorted(pool)[gap_idx % len(pool)]
        gap_idx += 1
        anc = _phrase_at(words, bid, w_idx, 3)
        end_anc = _end_span_anchor(words, bid, anc, 1.3)
        sp_new = _resolve_cue_span({"block_id": bid, "anchor": anc, "end_anchor": end_anc}, timeline)
        if sp_new is None or sp_new[1] <= gap_start + 0.05:
            unfillable_gaps.add(worst_pair)
            continue
        cues.append(_cue(f"c-beat-{bid}-{gap_idx}", bid, babak, "svgPartSpotlight", anc, target=tgt, tone="accent", end_anchor=end_anc))

    def _sort_key(c: dict[str, Any]) -> tuple[float, int]:
        sp = _resolve_cue_span(c, timeline)
        return (sp[0] if sp is not None else 1e9, 0 if c.get("op") in ("focusSlot", "charSurgery", "revealQuizOption") else 1)

    cues.sort(key=_sort_key)
    return cues


def compile_bahasa_v10_scene(
    episode_id: str,
    row: dict[str, str],
    script_data: dict[str, Any],
    timeline: dict[str, Any],
    spec_ep: dict[str, Any] | None = None,
    blueprint: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compile output/scripts_json/<id>.json + timeline.json into V10 declarative scene.json."""
    tl_blocks = list(timeline.get("blocks") or [])
    blocks_by_id = {str(b["id"]): b for b in tl_blocks if b.get("id")}
    words_map = {str(b["id"]): [dict(w, _block_id=str(b["id"])) for w in (b.get("words") or [])] for b in tl_blocks if b.get("id")}
    by_ch: dict[int, list[dict[str, Any]]] = {1: [], 2: [], 3: [], 4: []}
    for b in script_data.get("blocks") or []:
        m = re.match(r"^b(\d+)_", str(b.get("id") or ""))
        by_ch.setdefault(int(b.get("babak") or (m.group(1) if m else 1)), []).append(b)

    active_bp = blueprint if blueprint is not None else load_v10_blueprint(episode_id)
    stage_props = select_stage_props(episode_id, script_data, blueprint=active_bp)

    subtes = str(row.get("subtes") or script_data.get("subtes") or "").strip()
    judul = str(row.get("judul_episode") or script_data.get("judul_episode") or episode_id).strip()
    vc = dict(script_data.get("visual_cues") or {})
    ch1_sub = [b for b in by_ch[1] if b.get("role") == "subconcept"] or by_ch[1][1:2]
    ch1_end = next((b for b in by_ch[1] if b.get("role") == "chapter_end"), None)
    hook_blk = next((b for b in by_ch[1] if b.get("role") == "hook"), by_ch[1][0])

    st_pil, cues_pil, pillars, pil_meta = _build_pillars_stage(ch1_sub, ch1_end, words_map, vc, stage_props["stage-02-pillars"])
    st_hook, cues_hook, hook_meta = _build_hook_stage(hook_blk, str(ch1_sub[0]["id"]), pillars, words_map, vc, judul, stage_props["stage-01-hook"])
    st_surg, cues_surg, surg_meta = _build_surgery_stage(by_ch[2], words_map, vc, stage_props["stage-03-surgery"])
    st_con, cues_con, con_meta = _build_contrast_stage(by_ch[3], words_map, vc, stage_props["stage-04-contrast"])
    sts_q, cues_q, quiz_cfg, qa_meta = _build_quiz_and_anchor(
        by_ch[4], words_map, vc, row, script_data, subtes, judul,
        stage_props["stage-05-quiz"], stage_props["stage-06-anchor"],
    )

    stg = lambda sid, lbl, t, pb, nb: {
        "id": sid, "type": "stinger", "modul_label": lbl, "title": compact_text(str(t), 42)[0],
        "enter": {"block": str(pb["id"]), "edge": "end", "offset": 0.15},
        "exit": {"block": str(nb["id"]), "edge": "start", "offset": -0.35},
    }
    stages = [
        st_hook,
        st_pil,
        stg("stinger-b2", "BABAK 02", vc.get("babak_2_title") or "Bedah Kalimat", ch1_end or ch1_sub[-1], by_ch[2][0]),
        st_surg,
        stg("stinger-b3", "BABAK 03", vc.get("babak_3_title") or "Radar Jebakan", by_ch[2][-1], by_ch[3][0]),
        st_con,
        stg("stinger-b4", "BABAK 04", "04 • Kuis Kilat UTBK", by_ch[3][-1], by_ch[4][0]),
        *sts_q,
    ]

    base_cues = [*cues_hook, *cues_pil, *cues_surg, *cues_con, *cues_q]
    valid_refs, _ = _collect_valid_refs(hook_meta, pil_meta, surg_meta, con_meta, qa_meta)
    if active_bp and isinstance(active_bp.get("cues"), list) and active_bp["cues"]:
        all_cues = _integrate_blueprint_cues(
            active_bp, base_cues, blocks_by_id, words_map, valid_refs, surg_meta, con_meta, qa_meta, timeline,
        )
        director_mode = str(active_bp.get("director_mode") or "ai_cdp")
    else:
        all_cues = _enforce_monotonic_and_cover_gaps(base_cues, blocks_by_id, words_map, timeline, valid_refs)
        director_mode = "v10_data_driven"

    comp_code = str(row.get("companion_sheet") or script_data.get("companion_sheet") or "NONE").strip()
    comp_tbl = next(
        (
            src["companion_reference_table"]
            for src in (script_data, spec_ep or {})
            if comp_code != "NONE" and isinstance(src, dict) and isinstance(src.get("companion_reference_table"), dict) and src["companion_reference_table"].get("rows")
        ),
        None,
    )
    scene: dict[str, Any] = {
        "schema_version": "10.0",
        "episode_id": episode_id,
        "subbab_id": row.get("subbab_id") or episode_id,
        "subtes": subtes,
        "judul": judul,
        "voice": row.get("voice") or timeline.get("voice") or "Varo",
        "teaching_mode": row.get("teaching_mode") or script_data.get("teaching_mode") or "POLA_B_RULE_MATRIX",
        "director_mode": director_mode,
        "companion_sheet": comp_code,
        "duration_sec": float(timeline["duration_sec"]),
        "preview_only": bool(timeline.get("preview_only", False)),
        "badge_text": f"{subtes} • {compact_text(judul.split('(')[0].strip(), 24)[0]}",
        "quiz_pause": timeline.get("quiz_pause"),
        "quiz": quiz_cfg,
        "stages": stages,
        "cues": all_cues,
    }
    if comp_tbl is not None:
        scene["companion_reference_table"] = comp_tbl
    return scene

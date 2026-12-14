"""AI Visual Director V10 via Chrome CDP (:9222) for Kit Bahasa (T07/T08).

Reads script JSON, summarized timeline.json (no raw word arrays), and the 30-prop
catalog.json to produce a semantic V10 blueprint:
  output/visual_director/{episode_id}_v10_blueprint.json
Validated locally with up to 2x auto-repair retries, then compiled into scene.json.
"""

from __future__ import annotations

import argparse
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

from src.csv_manager import get_batch_rows, load_rows, update_row
from src.manifest_sync import sync_manifest_with_timelines
from src.scene_linter import _find_word_span_v10, _norm_v10, validate_v10_scene

try:
    from scripts.v10_compiler_bahasa import (
        BLUEPRINT_DIR,
        STAGE_ACTOR_ID,
        STAGE_ORDER,
        STAGE_ROLE,
        STAGE_TO_BABAK,
        compile_bahasa_v10_scene,
        load_svg_catalog,
        load_v10_blueprint,
    )
except ImportError:
    from v10_compiler_bahasa import (
        BLUEPRINT_DIR,
        STAGE_ACTOR_ID,
        STAGE_ORDER,
        STAGE_ROLE,
        STAGE_TO_BABAK,
        compile_bahasa_v10_scene,
        load_svg_catalog,
        load_v10_blueprint,
    )

SCRIPTS_JSON_DIR = PROJECT_ROOT / "output" / "scripts_json"
WEB_LESSONS_DIR = PROJECT_ROOT / "web_player" / "lessons"
LOGS_DIR = PROJECT_ROOT / "output" / "logs"

ALLOWED_BLUEPRINT_OPS = frozenset(
    {
        "writeText",
        "writeWordSequence",
        "charSurgery",
        "drawSvgStroke",
        "svgPartSpotlight",
        "focusSlot",
        "vocalHighlight",
        "showAnchor",
        "setTrapPane",
    }
)


def _atomic_write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(path)


def _load_cdp_helpers() -> Any:
    mod_path = PROJECT_ROOT / "scripts" / "01_gen_script.py"
    spec = importlib.util.spec_from_file_location("gen_script_cdp_v10", mod_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Tidak dapat memuat {mod_path}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _summarize_script_for_prompt(script_data: dict[str, Any]) -> dict[str, Any]:
    """Return compact script metadata + blocks without bloated reference tables."""
    blocks_summary = []
    for b in script_data.get("blocks") or []:
        blocks_summary.append(
            {
                "id": b.get("id"),
                "babak": b.get("babak"),
                "role": b.get("role"),
                "visual_hint": b.get("visual_hint"),
                "stage_payload": b.get("stage_payload"),
            }
        )
    return {
        "episode_id": script_data.get("episode_id"),
        "subtes": script_data.get("subtes"),
        "tipe_materi": script_data.get("tipe_materi"),
        "teaching_mode": script_data.get("teaching_mode"),
        "quiz_format": script_data.get("quiz_format"),
        "judul_episode": script_data.get("judul_episode"),
        "visual_cues": script_data.get("visual_cues"),
        "blocks": blocks_summary,
    }


def _summarize_timeline_for_prompt(timeline: dict[str, Any]) -> list[dict[str, Any]]:
    """Summarize timeline blocks cleanly (id, babak, role, start, end, text) without words[]."""
    out: list[dict[str, Any]] = []
    for blk in timeline.get("blocks") or []:
        out.append(
            {
                "id": blk.get("id"),
                "babak": blk.get("babak"),
                "role": blk.get("role"),
                "start": round(float(blk.get("start") or 0.0), 2),
                "end": round(float(blk.get("end") or 0.0), 2),
                "text": str(blk.get("text") or "").strip(),
            }
        )
    return out


def _describe_valid_targets(script_data: dict[str, Any]) -> dict[str, list[str]]:
    """Derive exact non-SVG-<text> target IDs per stage directly from script_data."""
    blocks = list(script_data.get("blocks") or [])
    hook_blk = next((b for b in blocks if b.get("role") == "hook"), blocks[0] if blocks else {})
    h_pl = hook_blk.get("stage_payload") or {}
    h_items = list(h_pl.get("items") or h_pl.get("morph_parts") or [])
    h_count = max(2, min(6, len(h_items) or len((script_data.get("visual_cues") or {}).get("babak_1_points") or []) or 2))

    sub_blks = [b for b in blocks if b.get("babak") == 1 and b.get("role") == "subconcept"]
    primary_sub = next((b for b in sub_blks if len((b.get("stage_payload") or {}).get("items") or []) >= 2), sub_blks[0] if sub_blks else {})
    p_count = max(2, min(6, len((primary_sub.get("stage_payload") or {}).get("items") or []) or 4))

    b2_setup = next((b for b in blocks if b.get("babak") == 2 and b.get("role") == "setup"), {})
    defects = [str(it.get("id")) for it in (b2_setup.get("stage_payload") or {}).get("items") or [] if it.get("id") and it.get("wrong")]
    b2_steps = [b for b in blocks if b.get("babak") == 2 and b.get("role") == "step"]

    b3_wrongs = [b for b in blocks if b.get("babak") == 3 and b.get("role") == "wrong_example"]
    n_pairs = max(1, len(b3_wrongs))

    b4_prem = next((b for b in blocks if b.get("babak") == 4 and b.get("role") == "quiz_premise"), {})
    pts = list(dict.fromkeys(str(x) for it in (b4_prem.get("stage_payload") or {}).get("items") or [] for x in (it.get("fixes") or it.get("defects") or []) if x))
    q_rows = max(2, min(3, len(pts) or 2))

    qmeta = (script_data.get("visual_cues") or {}).get("babak_4_quiz") or {}
    b4_anc = next((b for b in blocks if b.get("babak") == 4 and b.get("role") == "memory_anchor"), {})
    raw_anc = str(qmeta.get("anchor_text") or b4_anc.get("text") or script_data.get("judul_episode") or "")
    r_parts = [p.strip() for p in re.split(r"[,;.]|\bsedangkan\b|\bdan\b", raw_anc) if len(p.strip()) >= 5] or [raw_anc]
    a_count = max(1, min(4, len(r_parts)))

    return {
        "stage-01-hook": [
            "stage-01-hook:title",
            *[f"hook-card-{i}" for i in range(1, h_count + 1)],
            *[f"hook-card-{i}_tag" for i in range(1, h_count + 1)],
            *[f"hook-card-{i}_rule" for i in range(1, h_count + 1)],
            "hook-mission",
            "hook:<part>",
        ],
        "stage-02-pillars": [
            "stage-02-pillars:title",
            *[f"tax-slot-{i}" for i in range(1, p_count + 1)],
            *[f"tax-slot-{i}-title" for i in range(1, p_count + 1)],
            *[f"tax-slot-{i}-badge" for i in range(1, p_count + 1)],
            *[f"tax-slot-{i}-diagram-arrow" for i in range(1, p_count + 1)],
            "tax-foot-text",
            "tax-foot-pill",
            "tax-slot-1:<part>",
        ],
        "stage-03-surgery": [
            "stage-03-surgery:title",
            "rail-track",
            "surg-sentence",
            *[f"surg-{d}" for d in defects],
            *[f"insp-p{i+1}-rule" for i in range(len(b2_steps))],
            "insp-clean-rule",
            "surg:<part>",
        ],
        "stage-04-contrast": [
            "stage-04-contrast:title",
            *[f"trap-pane-{i}" for i in range(1, n_pairs + 1)],
            "contrast-summary",
            *[f"trap{i}-wsent" for i in range(1, n_pairs + 1)],
            *[f"trap{i}-rsent" for i in range(1, n_pairs + 1)],
            *[f"rule-sum-{k}-title" for k in range(1, 4)],
            *[f"rule-sum-{k}-icon-stroke" for k in range(1, 4)],
            "trap-pane-1:<part>",
        ],
        "stage-05-quiz": [
            *[f"qrow-{i}" for i in range(q_rows)],
            *[f"qrow-{i}-title" for i in range(q_rows)],
            *[f"qrow-{i}-status" for i in range(q_rows)],
            "quiz-ctx:<part>",
        ],
        "stage-06-anchor": [
            *[f"anchor-rule-{i}" for i in range(1, a_count + 1)],
            *[f"anchor-rule-{i}-text" for i in range(1, a_count + 1)],
            "anchor:<part>",
        ],
    }


def build_director_prompt(
    episode_id: str,
    script_data: dict[str, Any],
    timeline: dict[str, Any],
) -> str:
    """Assemble a concise, self-contained AI Visual Director V10 prompt."""
    catalog, _ = load_svg_catalog()
    compact_script = _summarize_script_for_prompt(script_data)
    tl_summary = _summarize_timeline_for_prompt(timeline)
    valid_targets = _describe_valid_targets(script_data)

    return (
        "Anda adalah **Sutradara Visual Semantik V10** untuk Motion Lesson Player SkolAce (Kit Bahasa T07/T08, 1280x720, audio-synced GSAP).\n"
        f"Episode: {episode_id} | Subtes: {compact_script.get('subtes')} | Tipe: {compact_script.get('tipe_materi')} | Judul: {compact_script.get('judul_episode')}\n\n"
        "=== KATALOG 30 SVG PROPS (catalog.json) ===\n"
        f"{json.dumps(catalog, ensure_ascii=False, separators=(',', ':'))}\n\n"
        "=== TARGET ID VALID PER PANGGUNG ===\n"
        "(Ganti `<part>` dengan nama part nyata milik `svg_prop` panggung tersebut di catalog.json)\n"
        f"{json.dumps(valid_targets, ensure_ascii=False, indent=2)}\n\n"
        "=== ATURAN KOREOGRAFI WAJIB ===\n"
        "1. **stage_props**: Pilih tepat 1 `svg_prop` dari `catalog.json` untuk masing-masing 6 panggung "
        "(`stage-01-hook`, `stage-02-pillars`, `stage-03-surgery`, `stage-04-contrast`, `stage-05-quiz`, `stage-06-anchor`).\n"
        "   - Wajib relevan dengan topik & cerita soal (misalnya topik medis/klinis memilih `qz_clinic_pharmacy`, riset memilih `qz_research_desk`, dst.).\n"
        "   - **0 duplikat `svg_prop`** dalam 1 episode (keenam prop wajib berbeda!).\n"
        "   - **0 `style` sama pada babak berurutan**: `style(stage-01) != style(stage-02)`, `style(stage-02) != style(stage-03)`, `style(stage-03) != style(stage-04)`, `style(stage-04) != style(stage-05)`. Untuk `stage-06-anchor`, gunakan `qz_anchor_trophy` dengan `prop_variant` (`trophy`, `shield`, atau `compass_seal`).\n"
        "2. **cues**: Susun array instruksi koreografi kronologis berurutan per `block_id`:\n"
        "   - `block_id`: harus sama persis dengan `id` blok di ringkasan timeline.\n"
        "   - `trigger_word`: 1–3 kata verbatim yang BENAR-BENAR ada di `block.text` (sebagai jangkar waktu exact-match).\n"
        "   - `op`: HANYA boleh dari: `writeText`, `writeWordSequence`, `charSurgery`, `drawSvgStroke`, `svgPartSpotlight`, `focusSlot`, `vocalHighlight`, `showAnchor`, `setTrapPane`.\n"
        "   - `target`: ID ref/slot/part valid di atas.\n"
        "   - `note`: alasan pedagogis singkat (<10 kata).\n"
        "3. **WAJIB aktif memakai `writeText` & `writeWordSequence`** (minimal 12 cue penulisan!) saat judul, label/aturan kartu (`hook-card-1_tag`/`hook-card-1_rule`), pilar konsep (`tax-slot-1-title`), kalimat bedah (`surg-sentence`), pasangan kontras (`trap1-wsent`, `trap1-rsent`, dst.), dan aturan jangkar (`anchor-rule-1-text`) mulai dibicarakan. Gunakan `focusSlot` (bukan `writeText`) untuk membuka kontainer kartu `hook-card-*` dan `tax-slot-*`.\n"
        "4. **WAJIB aktif memakai `drawSvgStroke` & `svgPartSpotlight`** pada `<actor>:<part>` nyata sesuai `parts` dari `svg_prop` terpilih.\n"
        "5. **DILARANG KERAS**:\n"
        "   - Menyuntikkan highlight stabilo acak (`synthetic: true`).\n"
        "   - Melompati urutan slot (`tax-slot-3` tidak boleh muncul sebelum `tax-slot-1` dan `tax-slot-2`!).\n"
        "   - Menarget elemen SVG `<text>` (untuk kuis, `vocalHighlight` hanya boleh menarget elemen HTML `qrow-*-status`).\n\n"
        "=== FORMAT OUTPUT WAJIB ===\n"
        "Keluarkan HANYA JSON valid yang diapit delimiter persis `<<<JSON_START>>>` dan `<<<JSON_END>>>`:\n"
        "<<<JSON_START>>>\n"
        "{\n"
        f'  "episode_id": "{episode_id}",\n'
        '  "schema_version": "10.0",\n'
        '  "director_mode": "ai_cdp",\n'
        '  "stage_props": {\n'
        '    "stage-01-hook": {"svg_prop": "..."},\n'
        '    "stage-02-pillars": {"svg_prop": "..."},\n'
        '    "stage-03-surgery": {"svg_prop": "..."},\n'
        '    "stage-04-contrast": {"svg_prop": "..."},\n'
        '    "stage-05-quiz": {"svg_prop": "..."},\n'
        '    "stage-06-anchor": {"svg_prop": "qz_anchor_trophy", "prop_variant": "trophy"}\n'
        "  },\n"
        '  "cues": [\n'
        '    {"block_id": "b1_hook", "trigger_word": "...", "op": "writeText", "target": "stage-01-hook:title", "note": "Tulis judul pembuka saat narasi mulai"}\n'
        "  ]\n"
        "}\n"
        "<<<JSON_END>>>\n\n"
        "=== NASKAH & PAYLOAD EPISODE ===\n"
        f"{json.dumps(compact_script, ensure_ascii=False, indent=2)}\n\n"
        "=== RINGKASAN TIMELINE BLOK (TANPA words[]) ===\n"
        f"{json.dumps(tl_summary, ensure_ascii=False, indent=2)}\n"
    )


def extract_blueprint_json(raw_text: str) -> dict[str, Any]:
    """Parse JSON enclosed in <<<JSON_START>>> ... <<<JSON_END>>> (with fence fallback)."""
    tagged = re.search(r"<<<JSON_START>>>(.*?)<<<JSON_END>>>", raw_text, flags=re.DOTALL)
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
        raise ValueError("Output blueprint bukan JSON object.")
    return data


def validate_blueprint(
    blueprint: dict[str, Any],
    episode_id: str,
    script_data: dict[str, Any],
    timeline: dict[str, Any],
) -> tuple[bool, list[str]]:
    """Strictly validate AI Visual Director blueprint against catalog.json & timeline.json."""
    errors: list[str] = []
    _, by_id = load_svg_catalog()
    tl_blocks = {str(b.get("id")): b for b in (timeline.get("blocks") or []) if b.get("id")}
    words_map = {bid: list(blk.get("words") or []) for bid, blk in tl_blocks.items()}

    sp = blueprint.get("stage_props")
    if not isinstance(sp, dict):
        return False, ["Field 'stage_props' wajib berupa object."]

    used_props: list[str] = []
    stage_styles: dict[str, str] = {}
    stage_parts: dict[str, set[str]] = {}

    for stg_id in STAGE_ORDER:
        entry = sp.get(stg_id)
        if not isinstance(entry, dict):
            errors.append(f"stage_props['{stg_id}'] wajib berupa object.")
            continue
        pid = str(entry.get("svg_prop") or "").strip()
        if pid not in by_id:
            errors.append(f"stage_props['{stg_id}'].svg_prop '{pid}' tidak terdaftar di catalog.json.")
            continue
        if pid in used_props:
            errors.append(f"Duplikasi svg_prop '{pid}' dalam 1 episode.")
        used_props.append(pid)
        prop_meta = by_id[pid]
        stage_styles[stg_id] = str(prop_meta.get("style") or "")
        stage_parts[stg_id] = set(str(p) for p in (prop_meta.get("parts") or []))
        for p_icon in entry.get("pillar_icons") or []:
            if str(p_icon) not in by_id:
                errors.append(f"pillar_icons '{p_icon}' tidak terdaftar di catalog.json.")

    # Check 0 same style on consecutive stages / babak (allow Stage 5 + Stage 6 trophy in Babak 4)
    consecutive_pairs = [
        ("stage-01-hook", "stage-02-pillars"),
        ("stage-02-pillars", "stage-03-surgery"),
        ("stage-03-surgery", "stage-04-contrast"),
        ("stage-04-contrast", "stage-05-quiz"),
    ]
    for s_a, s_b in consecutive_pairs:
        if stage_styles.get(s_a) and stage_styles.get(s_a) == stage_styles.get(s_b):
            errors.append(
                f"Style berurutan sama antara '{s_a}' dan '{s_b}' ({stage_styles[s_a]}). Wajib berbeda!"
            )

    cues = blueprint.get("cues")
    if not isinstance(cues, list) or not cues:
        errors.append("Field 'cues' wajib berupa array non-kosong.")
        return False, errors

    actor_to_stage = {v: k for k, v in STAGE_ACTOR_ID.items()}
    actor_to_stage["hook-art"] = "stage-01-hook"

    write_count = 0
    svg_count = 0
    max_slot_seen = 0
    valid_targets_map = _describe_valid_targets(script_data)
    non_part_targets = {t for tlist in valid_targets_map.values() for t in tlist if ":<part>" not in t}

    for idx, cue in enumerate(cues):
        if not isinstance(cue, dict):
            errors.append(f"cue[{idx}] bukan object.")
            continue
        if cue.get("synthetic") is True:
            errors.append(f"cue[{idx}] dilarang memiliki synthetic: true.")
        bid = str(cue.get("block_id") or "").strip()
        if bid not in tl_blocks:
            errors.append(f"cue[{idx}].block_id '{bid}' tidak ada di timeline.json.")
            continue
        op = str(cue.get("op") or "").strip()
        if op not in ALLOWED_BLUEPRINT_OPS:
            errors.append(f"cue[{idx}].op '{op}' tidak valid.")
        if op in ("writeText", "writeWordSequence"):
            write_count += 1
        if op in ("drawSvgStroke", "svgPartSpotlight"):
            svg_count += 1

        trig = str(cue.get("trigger_word") or "").strip()
        if not trig:
            errors.append(f"cue[{idx}].trigger_word kosong.")
        elif _find_word_span_v10(words_map[bid], trig, occ=1) is None:
            blk_norm = " ".join(_norm_v10(w.get("word", "")) for w in words_map[bid])
            trig_norm = " ".join(_norm_v10(t) for t in trig.split() if _norm_v10(t))
            if not trig_norm or trig_norm not in blk_norm:
                errors.append(f"cue[{idx}].trigger_word '{trig}' tidak ditemukan di block '{bid}'.")

        tgt = str(cue.get("target") or "").strip()
        if not tgt:
            errors.append(f"cue[{idx}].target kosong.")
            continue
        if "<text" in tgt.lower() or tgt.lower().endswith(":text"):
            errors.append(f"cue[{idx}].target '{tgt}' dilarang menarget elemen SVG <text>.")

        if ":" in tgt and tgt not in non_part_targets:
            actor_prefix, part_name = tgt.split(":", 1)
            stg_for_actor = actor_to_stage.get(actor_prefix)
            if stg_for_actor is None:
                errors.append(f"cue[{idx}].target '{tgt}' memakai prefix aktor tidak dikenal.")
            elif part_name not in stage_parts.get(stg_for_actor, set()):
                errors.append(
                    f"cue[{idx}].target '{tgt}': part '{part_name}' tidak ada pada prop '{sp.get(stg_for_actor, {}).get('svg_prop')}' ({sorted(stage_parts.get(stg_for_actor, set()))})."
                )

        m_slot = re.match(r"^tax-slot-(\d+)$", tgt)
        if m_slot and op == "focusSlot":
            s_num = int(m_slot.group(1))
            if s_num < max_slot_seen:
                errors.append(f"cue[{idx}] melompati urutan slot: '{tgt}' muncul setelah 'tax-slot-{max_slot_seen}'.")
            max_slot_seen = max(max_slot_seen, s_num)

    if write_count < 12:
        errors.append(f"Minimal 12 cue writeText/writeWordSequence wajib ada (ditemukan {write_count}).")
    if svg_count < 4:
        errors.append(f"Minimal 4 cue drawSvgStroke/svgPartSpotlight wajib ada (ditemukan {svg_count}).")

    return len(errors) == 0, errors


def _build_repair_prompt(base_prompt: str, errors: list[str], last_raw: str) -> str:
    err_lines = "\n".join(f"{i}. {e}" for i, e in enumerate(errors[:12], start=1))
    snippet = (last_raw or "").strip()[:2600]
    return (
        "Output JSON blueprint V10 sebelumnya GAGAL validasi:\n"
        f"{err_lines}\n\n"
        "Perbaiki seluruh kesalahan tersebut dan keluarkan JSON lengkap valid diapit `<<<JSON_START>>>` dan `<<<JSON_END>>>`.\n\n"
        f"Cuplikan output gagal sebelumnya:\n{snippet}\n\n"
        f"Instruksi asli:\n{base_prompt}"
    )


def _normalize_blueprint(parsed: dict[str, Any], episode_id: str, model_name: str) -> dict[str, Any]:
    out = dict(parsed)
    out["episode_id"] = episode_id
    out["schema_version"] = "10.0"
    out["director_mode"] = "ai_cdp"
    out["model"] = model_name
    out["generated_at"] = datetime.now().isoformat(timespec="seconds")
    return out


def _compile_episode_from_blueprint(
    episode_id: str,
    row: dict[str, str],
    script_data: dict[str, Any],
    timeline: dict[str, Any],
    blueprint: dict[str, Any] | None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    scene = compile_bahasa_v10_scene(episode_id, row, script_data, timeline, blueprint=blueprint)
    ok, errs, metrics = validate_v10_scene(scene, timeline)
    if not ok:
        raise RuntimeError(f"Validasi scene V10 gagal untuk {episode_id}: {errs[:4]}")
    out_path = WEB_LESSONS_DIR / episode_id / "scene.json"
    _atomic_write_json(out_path, scene)
    return scene, metrics


def run_cdp_for_episodes(
    episode_ids: list[str],
    all_rows: dict[str, dict[str, str]],
    *,
    cdp_url: str | None = None,
    chat_url: str | None = None,
    target_model: str = "Neon Medium",
    no_model_switch: bool = False,
    max_rpm: float = 2.0,
    delay_min: float = 3.0,
    delay_max: float = 6.0,
    force: bool = False,
) -> dict[str, dict[str, Any]]:
    """Run AI Visual Director V10 over Chrome CDP (:9222) with max 2x auto-repair retries."""
    from dotenv import load_dotenv
    from playwright.sync_api import sync_playwright

    load_dotenv(PROJECT_ROOT / ".env")
    cdp = _load_cdp_helpers()
    cdp.setup_logging()
    eff_cdp_url = cdp_url or os.getenv("CDP_URL", "http://127.0.0.1:9222")
    eff_chat_url = chat_url or os.getenv("LLM_CHAT_URL") or None
    rpm_pacer = cdp.AntiRPMPacing(max_rpm=max_rpm)

    blueprints: dict[str, dict[str, Any]] = {}
    pending: list[tuple[str, dict[str, str], dict[str, Any], dict[str, Any]]] = []

    for eid in episode_ids:
        row = all_rows.get(eid)
        if not row:
            raise FileNotFoundError(f"Episode '{eid}' tidak ditemukan di master_produksi_v3.csv.")
        script_path = SCRIPTS_JSON_DIR / f"{eid}.json"
        timeline_path = WEB_LESSONS_DIR / eid / "timeline.json"
        if not script_path.exists():
            raise FileNotFoundError(f"Script JSON tidak ditemukan: {script_path}")
        if not timeline_path.exists():
            raise FileNotFoundError(f"timeline.json tidak ditemukan: {timeline_path}")
        script_data = json.loads(script_path.read_text(encoding="utf-8"))
        timeline = json.loads(timeline_path.read_text(encoding="utf-8"))

        cached = None if force else load_v10_blueprint(eid)
        if cached is not None:
            ok_bp, _ = validate_blueprint(cached, eid, script_data, timeline)
            if ok_bp:
                print(f"[SKIP CDP] {eid}: memakai cache blueprint {BLUEPRINT_DIR / f'{eid}_v10_blueprint.json'}")
                blueprints[eid] = cached
                continue
        pending.append((eid, row, script_data, timeline))

    if not pending:
        return blueprints

    print(f"[CDP V10] Menghubungkan ke {eff_cdp_url} | Target: {len(pending)} episode | Model: {target_model}")
    with sync_playwright() as pw:
        browser = pw.chromium.connect_over_cdp(eff_cdp_url)
        page = cdp._pick_chat_page(browser, eff_chat_url)
        cdp.check_page_health(page)
        if not no_model_switch:
            cdp.ensure_model_active(page, target_model=target_model)

        for idx, (eid, row, script_data, timeline) in enumerate(pending):
            print(f"\n[{idx + 1}/{len(pending)}] AI Visual Director V10 -> {eid} ({row.get('subtes')})")
            base_prompt = build_director_prompt(eid, script_data, timeline)
            last_raw = ""
            last_errors: list[str] = []
            bp_ok: dict[str, Any] | None = None

            for attempt in range(3):  # initial + max 2x auto-repair retry
                label = f"{eid}#v10#{attempt}" if attempt > 0 else f"{eid}#v10"
                try:
                    if attempt > 0:
                        time.sleep(random.uniform(delay_min, delay_max))
                    cdp.check_page_health(page)
                    cdp._open_new_chat(page, chat_url=eff_chat_url)
                    if not no_model_switch:
                        cdp.ensure_model_active(page, target_model=target_model)

                    prompt_txt = base_prompt if attempt == 0 else _build_repair_prompt(base_prompt, last_errors, last_raw)
                    last_raw = cdp._send_prompt_and_wait(
                        page,
                        prompt_txt,
                        label=label,
                        target_model=target_model,
                        no_model_switch=no_model_switch,
                        rpm_pacer=rpm_pacer,
                    )
                    parsed = extract_blueprint_json(last_raw)
                    ok_bp, errs = validate_blueprint(parsed, eid, script_data, timeline)
                    if not ok_bp:
                        last_errors = errs
                        print(f"  [!] Validasi blueprint gagal (attempt {attempt + 1}/3): {errs[:3]}")
                        continue

                    norm_bp = _normalize_blueprint(parsed, eid, target_model)
                    bp_path = BLUEPRINT_DIR / f"{eid}_v10_blueprint.json"
                    _atomic_write_json(bp_path, norm_bp)
                    blueprints[eid] = norm_bp
                    bp_ok = norm_bp
                    print(f"  [OK V10] Blueprint tersimpan: {bp_path}")
                    break
                except Exception as exc:
                    last_errors = [str(exc)]
                    print(f"  [ERR V10] {eid} attempt {attempt + 1}/3: {exc}")
                    try:
                        cdp._abort_and_open_new_chat(page, chat_url=eff_chat_url)
                    except Exception:
                        pass

            if bp_ok is None:
                raise RuntimeError(f"AI Visual Director V10 gagal untuk {eid} setelah 3 percobaan: {last_errors[:3]}")
            if idx < len(pending) - 1:
                time.sleep(random.uniform(delay_min, delay_max))

    return blueprints


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="AI Visual Director V10 via Chrome CDP (:9222).")
    parser.add_argument("--episode", help="Target episode_id tunggal atau comma-separated")
    parser.add_argument("--batch", help="Target batch_id (contoh: P05-S)")
    parser.add_argument("--run-cdp", action="store_true", help="Kirim ke Chrome CDP :9222 lalu kompilasi scene.json")
    parser.add_argument("--compile-only", action="store_true", help="Kompilasi scene.json dari blueprint cache di output/visual_director/")
    parser.add_argument("--dry-run", action="store_true", help="Simpan prompt sutradara ke output/logs/v10_director_prompt_<id>.txt tanpa Chrome")
    parser.add_argument("--force", action="store_true", help="Regenerasi blueprint meski cache sudah ada")
    parser.add_argument("--cdp-url", type=str, default=None, help="Override CDP URL (default http://127.0.0.1:9222)")
    parser.add_argument("--chat-url", type=str, default=None, help="Override Gemini Web chat URL")
    parser.add_argument("--model", type=str, default="Neon Medium", help="Target model di Gemini Web saat --run-cdp")
    parser.add_argument("--no-model-switch", action="store_true", help="Nonaktifkan auto-switch model")
    parser.add_argument("--max-rpm", type=float, default=2.0, help="Batas RPM prompt CDP")
    parser.add_argument("--delay-min", type=float, default=3.0, help="Jeda minimum antar prompt CDP (detik)")
    parser.add_argument("--delay-max", type=float, default=6.0, help="Jeda maksimum antar prompt CDP (detik)")
    parser.add_argument("--no-csv-update", action="store_true", help="Jangan update status_scene di master_produksi_v3.csv")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    all_rows = {r["episode_id"].strip(): r for r in load_rows()}
    target_ids: list[str] = []
    if args.episode:
        target_ids = [s.strip() for s in args.episode.split(",") if s.strip()]
    elif args.batch:
        target_ids = [r["episode_id"].strip() for r in get_batch_rows(args.batch.strip())]
    else:
        print("[ERROR] Tentukan --episode atau --batch.")
        return 1

    if not (args.dry_run or args.run_cdp or args.compile_only):
        print("[ERROR] Tentukan salah satu mode: --dry-run, --run-cdp, atau --compile-only.")
        return 1

    if args.dry_run:
        LOGS_DIR.mkdir(parents=True, exist_ok=True)
        for eid in target_ids:
            script_data = json.loads((SCRIPTS_JSON_DIR / f"{eid}.json").read_text(encoding="utf-8"))
            timeline = json.loads((WEB_LESSONS_DIR / eid / "timeline.json").read_text(encoding="utf-8"))
            prompt = build_director_prompt(eid, script_data, timeline)
            out_txt = LOGS_DIR / f"v10_director_prompt_{eid}.txt"
            out_txt.write_text(prompt, encoding="utf-8")
            print(f"[DRY-RUN] Prompt tersimpan ({len(prompt):,} chars): {out_txt}")
        return 0

    blueprints: dict[str, dict[str, Any]] = {}
    if args.run_cdp:
        blueprints = run_cdp_for_episodes(
            target_ids,
            all_rows,
            cdp_url=args.cdp_url,
            chat_url=args.chat_url,
            target_model=args.model,
            no_model_switch=args.no_model_switch,
            max_rpm=args.max_rpm,
            delay_min=args.delay_min,
            delay_max=args.delay_max,
            force=args.force,
        )

    for eid in target_ids:
        row = all_rows.get(eid)
        if not row:
            raise FileNotFoundError(f"Episode '{eid}' tidak ditemukan di master_produksi_v3.csv.")
        script_data = json.loads((SCRIPTS_JSON_DIR / f"{eid}.json").read_text(encoding="utf-8"))
        timeline = json.loads((WEB_LESSONS_DIR / eid / "timeline.json").read_text(encoding="utf-8"))
        bp = blueprints.get(eid) or load_v10_blueprint(eid)
        if args.compile_only and bp is None:
            raise FileNotFoundError(f"Blueprint cache belum ada untuk {eid}: {BLUEPRINT_DIR / f'{eid}_v10_blueprint.json'}")
        scene, metrics = _compile_episode_from_blueprint(eid, row, script_data, timeline, bp)
        if not args.no_csv_update:
            update_row(eid, status_scene="DONE")
        print(
            f"[COMPILED V10] {eid} | mode={scene.get('director_mode')} | cues={metrics.get('total_cues')} "
            f"| write={metrics.get('write_cues')} | svg={metrics.get('svg_cues')} | syn={metrics.get('synthetic_cue_ratio')} "
            f"| props={metrics.get('unique_svg_props')}"
        )

    sync_manifest_with_timelines(WEB_LESSONS_DIR)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

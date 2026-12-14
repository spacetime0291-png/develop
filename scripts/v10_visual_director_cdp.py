"""AI Visual Director V10 via Chrome CDP (:9222) — Audio-Complete Living Canvas.

Reads output/scripts_json/{episode_id}.json, full block+sentence timeline.json
(without bloated words[]), living_canvas_contract.json, and catalog.json to produce
a 10-14 stage dynamic Living Canvas blueprint:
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
from src.scene_linter import (
    V10_SVG_OPS,
    V10_TEXT_CONTENT_OPS,
    _find_word_span_v10,
    _norm_v10,
    _scan_hex_colors,
    compile_contract_ref_patterns,
    is_valid_living_canvas_target,
    load_living_canvas_contract,
    validate_v10_scene,
)

try:
    from scripts.v10_compiler_bahasa import (
        BLUEPRINT_DIR,
        compile_bahasa_v10_scene,
        load_svg_catalog,
        load_v10_blueprint,
    )
except ImportError:
    from v10_compiler_bahasa import (
        BLUEPRINT_DIR,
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
        "wordTransform",
        "charSurgery",
        "vocalHighlight",
        "focusItem",
        "markRowStatus",
        "drawSvgStroke",
        "svgPartSpotlight",
        "showAnchor",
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


def _summarize_contract_for_prompt() -> dict[str, Any]:
    """Extract concise 8-primitive schema, limits, and ops from living_canvas_contract.json."""
    contract = load_living_canvas_contract()
    prims_out: dict[str, Any] = {}
    for pname, pdef in (contract.get("primitives") or {}).items():
        ps = pdef.get("params_schema") or {}
        prims_out[pname] = {
            "purpose": pdef.get("purpose"),
            "repeatable": pdef.get("repeatable"),
            "default_id": pdef.get("default_id"),
            "required": ps.get("required"),
            "optional": ps.get("optional"),
            "limits": ps.get("limits"),
            "refs_by_id": pdef.get("refs_by_id"),
        }
    return {
        "schema_version": contract.get("schema_version"),
        "stage_count_range": [10, 14],
        "supported_ops": contract.get("supported_ops"),
        "op_options": contract.get("op_options"),
        "primitives": prims_out,
    }


def _summarize_script_for_prompt(script_data: dict[str, Any]) -> dict[str, Any]:
    """Return compact script metadata + blocks + quiz data."""
    blocks_summary = [
        {
            "id": b.get("id"),
            "babak": b.get("babak"),
            "role": b.get("role"),
            "visual_hint": b.get("visual_hint"),
            "stage_payload": b.get("stage_payload"),
        }
        for b in (script_data.get("blocks") or [])
    ]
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
    """Summarize all timeline blocks + numbered sentences (no raw words[])."""
    sents_by_block: dict[str, list[dict[str, Any]]] = {}
    for s in timeline.get("sentences") or []:
        if not isinstance(s, dict):
            continue
        bid = str(s.get("block_id") or "")
        sents_by_block.setdefault(bid, []).append(
            {
                "start": round(float(s.get("start") or 0.0), 2),
                "end": round(float(s.get("end") or 0.0), 2),
                "text": str(s.get("text") or "").strip(),
            }
        )

    out: list[dict[str, Any]] = []
    sent_counter = 1
    for blk in timeline.get("blocks") or []:
        bid = str(blk.get("id") or "")
        raw_sents = sents_by_block.get(bid)
        if not raw_sents:
            parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", str(blk.get("text") or "").strip()) if p.strip()]
            raw_sents = [
                {"start": round(float(blk.get("start") or 0.0), 2), "end": round(float(blk.get("end") or 0.0), 2), "text": p}
                for p in parts
            ]
        numbered = []
        for s in raw_sents:
            numbered.append({"no": sent_counter, "start": s["start"], "end": s["end"], "text": s["text"]})
            sent_counter += 1
        out.append(
            {
                "block_id": bid,
                "babak": blk.get("babak"),
                "role": blk.get("role"),
                "start": round(float(blk.get("start") or 0.0), 2),
                "end": round(float(blk.get("end") or 0.0), 2),
                "sentences": numbered,
            }
        )
    return out


def build_director_prompt(
    episode_id: str,
    script_data: dict[str, Any],
    timeline: dict[str, Any],
) -> str:
    """Assemble Audio-Complete Living Canvas AI Visual Director prompt."""
    catalog, _ = load_svg_catalog()
    compact_contract = _summarize_contract_for_prompt()
    compact_script = _summarize_script_for_prompt(script_data)
    tl_summary = _summarize_timeline_for_prompt(timeline)

    return (
        "Anda adalah **Sutradara Visual Semantik V10 (Audio-Complete Living Canvas)** untuk Motion Lesson Player SkolAce (1280x720, audio-synced GSAP).\n"
        f"Episode: {episode_id} | Subtes: {compact_script.get('subtes')} | Tipe: {compact_script.get('tipe_materi')} | Judul: {compact_script.get('judul_episode')}\n\n"
        "=== KONTRAK 8 PRIMITIF LIVING CANVAS (living_canvas_contract.json) ===\n"
        f"{json.dumps(compact_contract, ensure_ascii=False, separators=(',', ':'))}\n\n"
        "=== KATALOG 30 SVG PROPS (catalog.json) ===\n"
        f"{json.dumps(catalog, ensure_ascii=False, separators=(',', ':'))}\n\n"
        "=== ATURAN SUTRADARA WAJIB ===\n"
        "1. **BEBAS 10–14 STAGE DINAMIS**: Rancang rangkaian **10 hingga 14 stage** kronologis dari 8 primitif (`live_hook_board`, `pillar_overview_board`, `concept_deep_dive`, `sentence_surgery_board`, `contrast_duel_board`, `strategy_steps_board`, `quiz_live_board`, `anchor_recap_board`).\n"
        "   - WAJIB memanggil `concept_deep_dive` berulang kali (**2–4×**) untuk setiap sub-aturan atau kelas konsep yang dibahas rinci di audio.\n"
        "   - WAJIB memanggil `contrast_duel_board` **terpisah (1 pasang jebakan ❌ vs ✅ per kanvas)** agar ukuran font besar dan lega.\n"
        "   - Setiap stage memiliki `block_ids` berurutan dan seluruh blok bicara di timeline WAJIB terpetakan habis tanpa ada blok terlewat.\n"
        "   - Setiap stage memiliki `params.id` UNIK (mis. `hook`, `pillars`, `deep1`, `deep2`, `deep3`, `surg`, `duel1`, `duel2`, `steps`, `quiz-live`, `anchor`).\n"
        "2. **100% AUDIO-TO-VISUAL CONTENT COVERAGE**:\n"
        "   - SELURUH aturan, contoh kata, pasangan salah→benar, contoh kalimat, langkah strategi, dan poin pembahasan kunci yang diucapkan narator WAJIB muncul sebagai teks di `params` stage yang aktif pada blok tersebut. DILARANG membuang contoh kalimat atau pembahasan penting ke luar layar!\n"
        "   - Patuhi batas jumlah & panjang karakter `params_schema.limits` untuk setiap primitif.\n"
        "3. **KOREOGRAFI PER-KALIMAT (`beats[]`)**:\n"
        "   - Untuk SETIAP kalimat bernomor di timeline, buat minimal 1–2 beat konkret dengan `block_id` dan `trigger_phrase` (2–5 kata persis verbatim dari `sentences[].text` di blok itu).\n"
        "   - Saat konten baru pertama disebut → `writeText` / `writeWordSequence` (atau `wordTransform` pada `<id>-card-<i>`/`<id>-ex-<i>`, atau `charSurgery` pada `<id>-tok-<i>`).\n"
        "   - Saat konten yang sudah ditulis sedang dijelaskan/dirujuk ulang → `vocalHighlight` / `focusItem` (`dimSiblings: true`) pada kartu/baris/slot/kata kunci tersebut.\n"
        "   - Saat pembahasan kunci kuis (`quiz_reveal`) → `writeText` + `markRowStatus` (`status: 'correct'|'wrong'`) pada `<id>-row-<i>` + `vocalHighlight`.\n"
        "   - Setiap `target` WAJIB cocok persis dengan pola `refs_by_id` milik primitif stage tersebut (ganti `<id>` dengan `params.id` stage itu, dan `<part>` dengan nama part nyata milik `svg_prop_id` terpilih di `catalog.json`).\n"
        "4. **LARANGAN SVG-BLINK SPAM**:\n"
        "   - Setiap stage memilih tepat **1 `svg_prop_id` UNIK** dari `catalog.json` (**0 duplikat antar-stage**, `anchor_recap_board` memakai `qz_anchor_trophy`).\n"
        "   - Cukup 1 `drawSvgStroke` (`target: '<id>-svg'`) saat kanvas terbuka + maksimal **1–2** `svgPartSpotlight` (`target: '<id>-svg:<part>'`) pada momen puncak. DILARANG menambal jeda bicara dengan kedip SVG!\n"
        "5. **DILARANG KERAS**: `synthetic: true`, hardcoded hex `#...`, atau menarget elemen di luar `refs_by_id`.\n\n"
        "=== FORMAT OUTPUT WAJIB ===\n"
        "Keluarkan HANYA JSON valid diapit `<<<JSON_START>>>` dan `<<<JSON_END>>>`:\n"
        "<<<JSON_START>>>\n"
        "{\n"
        f'  "episode_id": "{episode_id}",\n'
        '  "schema_version": "10.0",\n'
        '  "preset": "living_canvas",\n'
        '  "director_mode": "ai_cdp",\n'
        '  "stages": [\n'
        "    {\n"
        '      "id": "stage-01-hook",\n'
        '      "primitive": "live_hook_board",\n'
        '      "block_ids": ["b1_hook"],\n'
        '      "svg_prop_id": "mt_ear_vs_eye",\n'
        '      "badge": "BABAK 1 • PEMBUKA",\n'
        '      "params": {"id": "hook", "title": "...", "badge": "...", "cards": [{"tag": "...", "wrong": "...", "right": "...", "note": "...", "tone": "danger"}], "takeaway": "..."},\n'
        '      "beats": [\n'
        '        {"block_id": "b1_hook", "trigger_phrase": "...", "op": "writeText", "target": "hook-title"},\n'
        '        {"block_id": "b1_hook", "trigger_phrase": "...", "op": "drawSvgStroke", "target": "hook-svg"},\n'
        '        {"block_id": "b1_hook", "trigger_phrase": "...", "op": "wordTransform", "target": "hook-card-1"}\n'
        "      ]\n"
        "    }\n"
        "  ]\n"
        "}\n"
        "<<<JSON_END>>>\n\n"
        "=== NASKAH, PAYLOAD & KUIS EPISODE ===\n"
        f"{json.dumps(compact_script, ensure_ascii=False, indent=2)}\n\n"
        "=== TIMELINE LENGKAP PER BLOK & KALIMAT BERNOMOR ===\n"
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


def _validate_stage_params_basic(
    primitive: str,
    params: dict[str, Any],
    stage_id: str,
    errors: list[str],
) -> None:
    if not str(params.get("title") or "").strip():
        errors.append(f"stage '{stage_id}' ({primitive}): params.title wajib diisi.")
    if primitive == "live_hook_board":
        cards = params.get("cards")
        if not isinstance(cards, list) or not (2 <= len(cards) <= 5):
            errors.append(f"stage '{stage_id}' (live_hook_board): params.cards wajib 2..5 item.")
    elif primitive == "pillar_overview_board":
        pil = params.get("pillars")
        if not isinstance(pil, list) or not (2 <= len(pil) <= 6):
            errors.append(f"stage '{stage_id}' (pillar_overview_board): params.pillars wajib 2..6 item.")
    elif primitive == "concept_deep_dive":
        if not str(params.get("rule") or "").strip():
            errors.append(f"stage '{stage_id}' (concept_deep_dive): params.rule wajib diisi.")
        exs = params.get("examples")
        if not isinstance(exs, list) or not (2 <= len(exs) <= 5):
            errors.append(f"stage '{stage_id}' (concept_deep_dive): params.examples wajib 2..5 item.")
    elif primitive == "sentence_surgery_board":
        toks = params.get("tokens")
        if not isinstance(toks, list) or not toks:
            errors.append(f"stage '{stage_id}' (sentence_surgery_board): params.tokens wajib non-kosong.")
        else:
            def_cnt = sum(1 for t in toks if isinstance(t, dict) and (t.get("defect_id") or (t.get("wrong") and (t.get("right") or t.get("good")))))
            if not (1 <= def_cnt <= 5):
                errors.append(f"stage '{stage_id}' (sentence_surgery_board): wajib 1..5 token cacat (ditemukan {def_cnt}).")
    elif primitive == "contrast_duel_board":
        for req in ("wrong_sentence", "right_sentence"):
            if not str(params.get(req) or "").strip():
                errors.append(f"stage '{stage_id}' (contrast_duel_board): params.{req} wajib diisi.")
    elif primitive == "strategy_steps_board":
        steps = params.get("steps")
        if not isinstance(steps, list) or not (2 <= len(steps) <= 4):
            errors.append(f"stage '{stage_id}' (strategy_steps_board): params.steps wajib 2..4 item.")
    elif primitive == "quiz_live_board":
        rows = params.get("rows")
        if not isinstance(rows, list) or not (2 <= len(rows) <= 4):
            errors.append(f"stage '{stage_id}' (quiz_live_board): params.rows wajib 2..4 item.")
    elif primitive == "anchor_recap_board":
        rules = params.get("rules")
        if not isinstance(rules, list) or not (2 <= len(rules) <= 4):
            errors.append(f"stage '{stage_id}' (anchor_recap_board): params.rules wajib 2..4 item.")


def validate_blueprint(
    blueprint: dict[str, Any],
    episode_id: str,
    script_data: dict[str, Any],
    timeline: dict[str, Any],
) -> tuple[bool, list[str]]:
    """Strictly validate Audio-Complete Living Canvas blueprint against contract, catalog, & timeline."""
    errors: list[str] = []
    if _scan_hex_colors(blueprint):
        errors.append("Blueprint mengandung hardcoded hex color (#...). Wajib 0 hex.")

    contract = load_living_canvas_contract()
    primitives = contract.get("primitives") or {}
    _, by_id = load_svg_catalog()
    tl_blocks = {str(b.get("id")): b for b in (timeline.get("blocks") or []) if b.get("id")}
    words_map = {bid: list(blk.get("words") or []) for bid, blk in tl_blocks.items()}

    stages = blueprint.get("stages")
    if not isinstance(stages, list) or not (8 <= len(stages) <= 16):
        cnt = len(stages) if isinstance(stages, list) else 0
        errors.append(f"Field 'stages' wajib berisi 8–16 stage (target 10–14), ditemukan {cnt}.")
        return False, errors

    used_props: set[str] = set()
    used_actor_ids: set[str] = set()
    covered_blocks: set[str] = set()
    blocks_with_content_beat: set[str] = set()
    total_beats = 0
    total_svg_beats = 0
    write_beats = 0

    for s_idx, st in enumerate(stages):
        if not isinstance(st, dict):
            errors.append(f"stages[{s_idx}] bukan object.")
            continue
        sid = str(st.get("id") or f"stage-{s_idx+1}").strip()
        prim = str(st.get("primitive") or "").strip()
        if prim not in primitives:
            errors.append(f"stages[{s_idx}:{sid}].primitive '{prim}' tidak terdaftar di living_canvas_contract.json.")
            continue

        pid = str(st.get("svg_prop_id") or st.get("svg_prop") or "").strip()
        if pid not in by_id:
            errors.append(f"stages[{s_idx}:{sid}].svg_prop_id '{pid}' tidak ada di catalog.json.")
            continue
        if pid in used_props:
            errors.append(f"Duplikasi svg_prop_id '{pid}' antar-stage dilarang.")
        used_props.add(pid)
        prop_parts = list(by_id[pid].get("parts") or [])

        bids = st.get("block_ids")
        if not isinstance(bids, list) or not bids:
            errors.append(f"stages[{s_idx}:{sid}].block_ids wajib array non-kosong.")
            continue
        for b in bids:
            bs = str(b).strip()
            if bs not in tl_blocks:
                errors.append(f"stages[{s_idx}:{sid}] block_id '{bs}' tidak ada di timeline.json.")
            else:
                covered_blocks.add(bs)

        params = st.get("params")
        if not isinstance(params, dict):
            errors.append(f"stages[{s_idx}:{sid}].params wajib object.")
            continue
        aid = str(params.get("id") or "").strip()
        if not aid:
            errors.append(f"stages[{s_idx}:{sid}].params.id wajib diisi unik.")
            aid = str(primitives[prim].get("default_id") or sid)
        elif aid in used_actor_ids:
            errors.append(f"stages[{s_idx}:{sid}].params.id '{aid}' duplikat dengan stage lain.")
        used_actor_ids.add(aid)
        _validate_stage_params_basic(prim, params, sid, errors)

        patterns = compile_contract_ref_patterns(prim, aid, prop_parts)
        beats = st.get("beats")
        if not isinstance(beats, list) or not beats:
            errors.append(f"stages[{s_idx}:{sid}].beats wajib array non-kosong.")
            continue

        stage_svg_beats = 0
        for b_idx, bt in enumerate(beats):
            if not isinstance(bt, dict):
                errors.append(f"{sid}.beats[{b_idx}] bukan object.")
                continue
            if bt.get("synthetic") is True:
                errors.append(f"{sid}.beats[{b_idx}] dilarang memiliki synthetic: true.")
            total_beats += 1
            bid = str(bt.get("block_id") or "").strip()
            if bid not in tl_blocks:
                errors.append(f"{sid}.beats[{b_idx}].block_id '{bid}' tidak ada di timeline.json.")
                continue
            op = str(bt.get("op") or "").strip()
            if op not in ALLOWED_BLUEPRINT_OPS:
                errors.append(f"{sid}.beats[{b_idx}].op '{op}' tidak valid.")
                continue
            if op in ("writeText", "writeWordSequence", "wordTransform", "charSurgery", "showAnchor"):
                write_beats += 1
            if op in V10_TEXT_CONTENT_OPS:
                blocks_with_content_beat.add(bid)
            if op in V10_SVG_OPS:
                total_svg_beats += 1
                stage_svg_beats += 1

            trig = str(bt.get("trigger_phrase") or bt.get("trigger_word") or "").strip()
            if not trig:
                errors.append(f"{sid}.beats[{b_idx}].trigger_phrase kosong.")
            elif _find_word_span_v10(words_map[bid], trig, occ=1) is None:
                blk_norm = " ".join(_norm_v10(w.get("word", "")) for w in words_map[bid])
                trig_norm = " ".join(_norm_v10(t) for t in trig.split() if _norm_v10(t))
                if not trig_norm or trig_norm not in blk_norm:
                    errors.append(f"{sid}.beats[{b_idx}].trigger_phrase '{trig}' tidak ditemukan di block '{bid}'.")

            tgt = str(bt.get("target") or "").strip()
            if op not in ("showAnchor",):
                if not tgt:
                    errors.append(f"{sid}.beats[{b_idx}].target kosong.")
                elif not is_valid_living_canvas_target(tgt, patterns):
                    errors.append(
                        f"{sid}.beats[{b_idx}].target '{tgt}' tidak cocok pola living_canvas_contract.json untuk '{prim}' (id='{aid}') atau part '{pid}'."
                    )

        if stage_svg_beats > 3:
            errors.append(f"stage '{sid}' memiliki {stage_svg_beats} beat SVG (> maks 3, dilarang SVG spam).")

    missing_blocks = [bid for bid, blk in tl_blocks.items() if (blk.get("words") or []) and bid not in covered_blocks]
    if missing_blocks:
        errors.append(f"Blok audio berikut belum terpetakan ke stage mana pun: {missing_blocks}")

    uncovered_content_blocks = [
        bid for bid, blk in tl_blocks.items()
        if (blk.get("words") or []) and str(blk.get("role") or "") != "quiz_pause_cue" and bid not in blocks_with_content_beat
    ]
    if uncovered_content_blocks:
        errors.append(f"Blok bicara berikut belum punya beat konten teks: {uncovered_content_blocks}")

    if write_beats < 20:
        errors.append(f"Jumlah beat tulis/transform terlalu sedikit ({write_beats} < 20).")
    if total_beats > 0 and (total_svg_beats / total_beats) > 0.25:
        errors.append(f"Rasio beat SVG terlalu tinggi ({total_svg_beats}/{total_beats} > 25%).")

    return len(errors) == 0, errors


def _build_repair_prompt(base_prompt: str, errors: list[str], last_raw: str) -> str:
    err_lines = "\n".join(f"{i}. {e}" for i, e in enumerate(errors[:15], start=1))
    snippet = (last_raw or "").strip()[:3000]
    return (
        "Output JSON blueprint Living Canvas sebelumnya GAGAL validasi:\n"
        f"{err_lines}\n\n"
        "Perbaiki seluruh kesalahan tersebut dan keluarkan JSON lengkap valid diapit `<<<JSON_START>>>` dan `<<<JSON_END>>>`.\n\n"
        f"Cuplikan output gagal sebelumnya:\n{snippet}\n\n"
        f"Instruksi asli:\n{base_prompt}"
    )


def _normalize_blueprint(parsed: dict[str, Any], episode_id: str, model_name: str) -> dict[str, Any]:
    out = dict(parsed)
    out["episode_id"] = episode_id
    out["schema_version"] = "10.0"
    out["preset"] = "living_canvas"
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

            for attempt in range(3):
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
            f"[COMPILED V10] {eid} | mode={scene.get('director_mode')} | stages={metrics.get('content_stages')} "
            f"| cues={metrics.get('total_cues')} | write={metrics.get('write_cues')} | hl={metrics.get('highlight_cues')} "
            f"| surg={metrics.get('surgery_cues')} | svg={metrics.get('svg_cues')} ({metrics.get('svg_ratio'):.1%}) "
            f"| content={metrics.get('content_ratio'):.1%} | cov={metrics.get('audio_block_coverage'):.0%} "
            f"| syn={metrics.get('synthetic_cue_ratio')} | gap={metrics.get('max_speech_gap_sec')}s"
        )

    sync_manifest_with_timelines(WEB_LESSONS_DIR)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

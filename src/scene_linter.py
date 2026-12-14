"""Strict Text-Budget & Schema Linter for Generasi 2.5 Web Player scene.json (15 Content + 3 Structural)."""

from __future__ import annotations

import copy
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

CONTENT_TEMPLATES = frozenset(
    {
        "story_flow",
        "bridge_diagram",
        "venn_logic",
        "scale_line",
        "balance_scale",
        "flowchart_tracer",
        "slot_simulator",
        "katex_stepper",
        "cartesian_plot",
        "geometry_canvas",
        "split_story_math",
        "data_chart",
        "syntax_blocks",
        "sentence_compare",
        "text_highlight",
        "word_spell_morph",
        "rule_transform_lab",
        "sentence_surgery",
        "contrast_duel",
    }
)

STRUCTURAL_TEMPLATES = frozenset(
    {
        "chapter_stinger",
        "quiz_split",
        "end_card",
    }
)

ALLOWED_TEMPLATES = CONTENT_TEMPLATES | STRUCTURAL_TEMPLATES

COMPONENT_VARIANTS: dict[str, tuple[str, ...]] = {
    "data_chart": ("bar", "line", "table"),
    "sentence_compare": ("contrast", "proofread_lens"),
    "text_highlight": ("excerpt", "paired", "forum_thread", "tone_meter"),
    "word_spell_morph": ("sequential", "dual", "grid"),
    "quiz_split": ("2opt", "pq_4opt", "ds_5opt"),
}

GEOMETRY_PRESETS = frozenset(
    {
        "right_triangle",
        "circle_tangent",
        "cube_3d",
        "prism_3d",
        "pyramid_3d",
        "similar_triangles",
    }
)

SVG_LABEL_TEMPLATES = frozenset(
    {
        "bridge_diagram",
        "venn_logic",
        "scale_line",
        "balance_scale",
        "flowchart_tracer",
        "slot_simulator",
        "cartesian_plot",
        "geometry_canvas",
    }
)

MAX_TITLE_CHARS = 52
MAX_ITEM_CHARS = 72
MAX_CARDS_PER_SCENE = 4
MAX_SVG_LABEL_CHARS = 30
MAX_PASSAGE_CHARS = 190
MAX_KATEX_ROWS = 3
MAX_QUIZ_OPTION_CHARS = 120
MAX_TIME_GAP_SEC = 0.55
MAX_TIME_OVERLAP_SEC = 0.05

V10_LAYOUT_PRESETS = frozenset(
    {
        "living_canvas",
        "hero_hook",
        "grid_2x2_tactile",
        "workbench_rail",
        "contrast_vertical",
        "quiz_v10_stage",
    }
)

V10_WRITE_OPS = frozenset({"writeText", "writeWordSequence"})
V10_HIGHLIGHT_OPS = frozenset({"vocalHighlight", "focusItem", "focusSlot", "dimSiblings", "markRowStatus"})
V10_SURGERY_OPS = frozenset({"charSurgery", "wordTransform", "strikethrough"})
V10_SVG_OPS = frozenset({"drawSvgStroke", "svgPartSpotlight"})
V10_TEXT_CONTENT_OPS = V10_WRITE_OPS | V10_HIGHLIGHT_OPS | V10_SURGERY_OPS | frozenset({"showAnchor"})
V10_CUE_OPS = V10_TEXT_CONTENT_OPS | V10_SVG_OPS | frozenset({"revealQuizOption", "revealQuizAnswer"})

MAX_V10_SPEECH_GAP_SEC = 2.2
MAX_V10_SYNTHETIC_RATIO = 0.0
MIN_V10_CONTENT_RATIO = 0.75
MAX_V10_SVG_RATIO = 0.22
MIN_V10_STAGES = 8
MIN_V10_WRITE_CUES = 12
MIN_V10_WRITE_CUES_LONG = 45
_HEX_COLOR_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
_V10_CONTAINER_TARGET_RE = re.compile(r"-(?:slot|step|row|card|ex|rule)-\d+$")
_V10_CATALOG_PATH = Path(__file__).resolve().parent.parent / "web_player" / "js" / "v10" / "svg_packs" / "catalog.json"
_V10_CONTRACT_PATH = Path(__file__).resolve().parent.parent / "web_player" / "js" / "v10" / "living_canvas_contract.json"
_V10_CATALOG_CACHE: dict[str, dict[str, Any]] | None = None
_V10_CONTRACT_CACHE: dict[str, Any] | None = None


def _get_v10_catalog_by_id() -> dict[str, dict[str, Any]]:
    global _V10_CATALOG_CACHE
    if _V10_CATALOG_CACHE is None:
        if _V10_CATALOG_PATH.exists():
            raw = json.loads(_V10_CATALOG_PATH.read_text(encoding="utf-8"))
            _V10_CATALOG_CACHE = {str(it["id"]): it for it in raw if isinstance(it, dict) and it.get("id")}
        else:
            _V10_CATALOG_CACHE = {}
    return _V10_CATALOG_CACHE


def _get_v10_catalog_ids() -> set[str]:
    return set(_get_v10_catalog_by_id().keys())


def load_living_canvas_contract() -> dict[str, Any]:
    """Load and cache web_player/js/v10/living_canvas_contract.json."""
    global _V10_CONTRACT_CACHE
    if _V10_CONTRACT_CACHE is None:
        if _V10_CONTRACT_PATH.exists():
            _V10_CONTRACT_CACHE = json.loads(_V10_CONTRACT_PATH.read_text(encoding="utf-8"))
        else:
            _V10_CONTRACT_CACHE = {"primitives": {}, "supported_ops": {}}
    return _V10_CONTRACT_CACHE


def compile_contract_ref_patterns(
    primitive_name: str,
    actor_id: str,
    valid_parts: set[str] | list[str] | None = None,
) -> list[re.Pattern[str]]:
    """Compile regex patterns for valid cue targets from living_canvas_contract.json refs_by_id."""
    contract = load_living_canvas_contract()
    prim = (contract.get("primitives") or {}).get(primitive_name) or {}
    refs = prim.get("refs_by_id") or []
    parts_list = sorted({str(p).strip() for p in (valid_parts or []) if str(p).strip()})
    part_pat = f"(?:{'|'.join(re.escape(p) for p in parts_list)})" if parts_list else r"[A-Za-z0-9_-]+"
    aid_esc = re.escape(str(actor_id or prim.get("default_id") or "lc"))
    patterns: list[re.Pattern[str]] = []
    for raw_pat in refs:
        p = str(raw_pat)
        # Escape literal characters first, then substitute placeholders
        esc = re.escape(p)
        esc = esc.replace(re.escape("<id>"), aid_esc)
        esc = esc.replace(re.escape("<i>"), r"\d+")
        esc = esc.replace(re.escape("<idx>"), r"\d+")
        esc = esc.replace(re.escape("<m>"), r"\d+")
        esc = esc.replace(re.escape("<part>"), part_pat)
        patterns.append(re.compile(f"^{esc}$"))
    return patterns


def collect_living_canvas_target_patterns(
    stages: list[dict[str, Any]],
    catalog_by_id: dict[str, dict[str, Any]] | None = None,
) -> tuple[bool, list[re.Pattern[str]]]:
    """Return (uses_living_canvas, compiled_patterns) for all actors across stages."""
    contract = load_living_canvas_contract()
    primitives = contract.get("primitives") or {}
    cat = catalog_by_id if catalog_by_id is not None else _get_v10_catalog_by_id()
    patterns: list[re.Pattern[str]] = []
    uses_lc = False
    for st in stages or []:
        if not isinstance(st, dict) or st.get("type") == "stinger":
            continue
        sid = str(st.get("id") or "").strip()
        if sid:
            patterns.append(re.compile(f"^{re.escape(sid)}:title$"))
        for actor in st.get("actors") or []:
            if not isinstance(actor, dict):
                continue
            atype = str(actor.get("type") or "").strip()
            if atype not in primitives:
                continue
            uses_lc = True
            params = actor.get("params") if isinstance(actor.get("params"), dict) else {}
            aid = str(params.get("id") or primitives[atype].get("default_id") or sid or "lc")
            pid = str(params.get("svg_prop") or params.get("prop_id") or "").strip()
            parts = (cat.get(pid) or {}).get("parts") or []
            patterns.extend(compile_contract_ref_patterns(atype, aid, parts))
    return uses_lc, patterns


def is_valid_living_canvas_target(target: str, patterns: list[re.Pattern[str]]) -> bool:
    t = str(target or "").strip()
    if not t:
        return False
    return any(rx.match(t) for rx in patterns)


def _collect_v10_svg_props(data: dict[str, Any]) -> list[str]:
    props: list[str] = []
    for stage in data.get("stages") or []:
        if not isinstance(stage, dict):
            continue
        for actor in stage.get("actors") or []:
            if not isinstance(actor, dict):
                continue
            params = actor.get("params")
            if not isinstance(params, dict):
                continue
            for key in ("svg_prop", "icon_prop", "prop_id"):
                val = str(params.get(key) or "").strip()
                if val:
                    props.append(val)
            for pair in params.get("pairs") or []:
                if isinstance(pair, dict):
                    for key in ("svg_prop", "prop_id"):
                        val = str(pair.get(key) or "").strip()
                        if val:
                            props.append(val)
    return props


def _norm_v10(s: str) -> str:
    """Normalize token identically to writing_kit.js normalizeToken() & gen_beat_audit.py."""
    normed = unicodedata.normalize("NFKD", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", "", normed)


def _find_word_span_with_block_v10(
    words: list[dict[str, Any]],
    phrase: str,
    occ: int = 1,
) -> tuple[float, float, str | None] | None:
    toks = [_norm_v10(t) for t in str(phrase or "").strip().split() if _norm_v10(t)]
    if not toks or not words or len(words) < len(toks):
        return None
    wnorms = [_norm_v10(w.get("word", "")) for w in words]
    matches: list[tuple[float, float, str | None]] = []
    for i in range(len(words) - len(toks) + 1):
        if wnorms[i : i + len(toks)] == toks:
            bid = words[i].get("_block_id")
            matches.append((float(words[i]["start"]), float(words[i + len(toks) - 1]["end"]), bid))
    occ_idx = max(1, int(occ or 1))
    if len(matches) >= occ_idx:
        return matches[occ_idx - 1]
    return None


def _find_word_span_v10(
    words: list[dict[str, Any]],
    phrase: str,
    occ: int = 1,
) -> tuple[float, float] | None:
    """Resolve exact contiguous normalized token span in words[] for occurrence occ (1-based)."""
    hit = _find_word_span_with_block_v10(words, phrase, occ=occ)
    return (hit[0], hit[1]) if hit is not None else None


def _build_timeline_index_v10(
    timeline_data: dict[str, Any],
) -> tuple[dict[str, dict[str, Any]], dict[str, list[dict[str, Any]]], list[dict[str, Any]]]:
    blocks_by_id: dict[str, dict[str, Any]] = {}
    block_words: dict[str, list[dict[str, Any]]] = {}
    all_words: list[dict[str, Any]] = []
    for blk in (timeline_data.get("blocks") or []):
        if not isinstance(blk, dict):
            continue
        bid = str(blk.get("id") or "")
        wlist: list[dict[str, Any]] = []
        for w in (blk.get("words") or []):
            if isinstance(w, dict):
                entry = dict(w)
                if bid:
                    entry["_block_id"] = bid
                wlist.append(entry)
                all_words.append(entry)
        if bid:
            blocks_by_id[bid] = blk
            block_words[bid] = wlist
    return blocks_by_id, block_words, all_words


def _resolve_anchor_v10(
    anchor_spec: Any,
    timeline_data: dict[str, Any],
    default_block_id: str | None = None,
    *,
    blocks_by_id: dict[str, dict[str, Any]] | None = None,
    block_words: dict[str, list[dict[str, Any]]] | None = None,
    all_words: list[dict[str, Any]] | None = None,
) -> dict[str, Any]:
    """Resolve a V10 stage/cue anchor against timeline_data['blocks'] & quiz_pause."""
    if blocks_by_id is None or block_words is None or all_words is None:
        blocks_by_id, block_words, all_words = _build_timeline_index_v10(timeline_data)

    if isinstance(anchor_spec, (int, float)) and not isinstance(anchor_spec, bool):
        t = float(anchor_spec)
        if t < 0:
            return {"ok": False, "is_query": False, "error": f"Anchor numerik negatif: {t}"}
        return {"ok": True, "is_query": False, "start": t, "end": t, "block_id": default_block_id, "error": None}

    if isinstance(anchor_spec, str):
        phrase = anchor_spec.strip()
        if not phrase:
            return {"ok": False, "is_query": True, "error": "Anchor phrase kosong."}
        pool = block_words.get(default_block_id) if default_block_id else all_words
        if default_block_id and pool is None:
            return {"ok": False, "is_query": True, "error": f"blockId '{default_block_id}' tidak ditemukan."}
        hit = _find_word_span_with_block_v10(pool or [], phrase, occ=1)
        if hit is None:
            return {"ok": False, "is_query": True, "error": f"Anchor phrase tidak ditemukan: '{phrase}' (block={default_block_id or 'global'})"}
        t_start = max(0.0, round(hit[0] - 0.18, 3))
        t_end = max(t_start, round(hit[1], 3))
        return {"ok": True, "is_query": True, "start": t_start, "end": t_end, "block_id": hit[2] or default_block_id, "error": None}

    if isinstance(anchor_spec, dict):
        if "phrase" in anchor_spec:
            phrase = str(anchor_spec.get("phrase") or "").strip()
            occ = int(anchor_spec.get("occ") or anchor_spec.get("occurrence") or 1)
            blk_id = anchor_spec.get("blockId") or anchor_spec.get("block_id") or default_block_id
            if not phrase:
                return {"ok": False, "is_query": True, "error": "Anchor dict.phrase kosong."}
            if blk_id:
                if str(blk_id) not in block_words:
                    return {"ok": False, "is_query": True, "error": f"blockId '{blk_id}' tidak ditemukan untuk '{phrase}'."}
                pool = block_words[str(blk_id)]
            else:
                pool = all_words
            hit = _find_word_span_with_block_v10(pool, phrase, occ=occ)
            if hit is None:
                return {"ok": False, "is_query": True, "error": f"Anchor phrase tidak ditemukan: '{phrase}' (occ={occ}, block={blk_id or 'global'})"}
            raw_lead = anchor_spec.get("lead")
            lead = -0.18 if raw_lead is None else float(raw_lead)
            raw_off = anchor_spec.get("at_offset") if anchor_spec.get("at_offset") is not None else anchor_spec.get("offset")
            at_offset = float(raw_off or 0.0)
            t_start = max(0.0, round(hit[0] + lead + at_offset, 3))
            t_end = max(t_start, round(hit[1] + at_offset, 3))
            return {"ok": True, "is_query": True, "start": t_start, "end": t_end, "block_id": hit[2] or (str(blk_id) if blk_id else None), "error": None}

        if "block" in anchor_spec:
            blk_id = str(anchor_spec.get("block") or "")
            if blk_id not in blocks_by_id:
                return {"ok": False, "is_query": False, "error": f"Block '{blk_id}' tidak ditemukan."}
            edge = str(anchor_spec.get("edge") or "start")
            if edge not in ("start", "end"):
                return {"ok": False, "is_query": False, "error": f"Edge '{edge}' tidak valid untuk block '{blk_id}'."}
            offset = float(anchor_spec.get("offset") or 0.0)
            t = max(0.0, round(float(blocks_by_id[blk_id].get(edge, 0.0)) + offset, 3))
            return {"ok": True, "is_query": False, "start": t, "end": t, "block_id": blk_id, "error": None}

        if "quiz_pause" in anchor_spec:
            qp = timeline_data.get("quiz_pause")
            qp_key = str(anchor_spec.get("quiz_pause") or "")
            if not isinstance(qp, dict) or qp_key not in ("start", "answer_start", "end") or qp.get(qp_key) is None:
                return {"ok": False, "is_query": False, "error": f"quiz_pause.{qp_key} tidak tersedia pada timeline."}
            offset = float(anchor_spec.get("offset") or 0.0)
            t = max(0.0, round(float(qp[qp_key]) + offset, 3))
            return {"ok": True, "is_query": False, "start": t, "end": t, "block_id": default_block_id, "error": None}

        return {"ok": False, "is_query": False, "error": f"Format anchor dict tidak dikenali: {sorted(anchor_spec.keys())}"}

    return {"ok": False, "is_query": False, "error": f"Tipe anchor tidak valid: {type(anchor_spec).__name__}"}


def _scan_hex_colors(obj: Any, path: str = "$") -> list[tuple[str, str]]:
    hits: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            hits.extend(_scan_hex_colors(v, f"{path}.{k}"))
    elif isinstance(obj, (list, tuple)):
        for idx, item in enumerate(obj):
            hits.extend(_scan_hex_colors(item, f"{path}[{idx}]"))
    elif isinstance(obj, str):
        for match in _HEX_COLOR_RE.findall(obj):
            hits.append((path, match))
    return hits


def _validate_v10_structure(data: dict[str, Any]) -> tuple[list[str], int]:
    errors: list[str] = []
    if str(data.get("schema_version") or "") != "10.0":
        errors.append(f"schema_version wajib '10.0', ditemukan '{data.get('schema_version')}'.")

    ep_id = data.get("episode_id") or data.get("subbab_id")
    if not isinstance(ep_id, str) or not ep_id.strip():
        errors.append("Field 'episode_id' (atau 'subbab_id') wajib berupa string non-kosong.")
    for req_str in ("subtes", "judul"):
        val = data.get(req_str)
        if not isinstance(val, str) or not val.strip():
            errors.append(f"Field '{req_str}' wajib berupa string non-kosong.")
    if not isinstance(data.get("preview_only"), bool):
        errors.append("Field 'preview_only' wajib berupa boolean.")
    dur = data.get("duration_sec")
    if not isinstance(dur, (int, float)) or float(dur) <= 0:
        errors.append("Field 'duration_sec' wajib bernilai angka > 0.")

    qp = data.get("quiz_pause")
    if qp is not None:
        if not isinstance(qp, dict):
            errors.append("Field 'quiz_pause' wajib berupa object atau null.")
        else:
            for qk in ("start", "end", "answer_start"):
                if not isinstance(qp.get(qk), (int, float)):
                    errors.append(f"'quiz_pause.{qk}' wajib berupa angka.")

    stages = data.get("stages")
    if not isinstance(stages, list) or not stages:
        errors.append("Field 'stages' wajib berupa array non-kosong.")
    else:
        for idx, stage in enumerate(stages):
            if not isinstance(stage, dict):
                errors.append(f"[stage[{idx}]] Item stage wajib berupa object.")
                continue
            sid = stage.get("id") or f"stage-{idx}"
            if stage.get("enter") is None:
                errors.append(f"[stage[{idx}:{sid}]] Field 'enter' wajib ada.")
            if stage.get("type") != "stinger":
                layout = stage.get("layout")
                preset = layout.get("preset") if isinstance(layout, dict) else None
                if not isinstance(preset, str) or preset not in V10_LAYOUT_PRESETS:
                    errors.append(
                        f"[stage[{idx}:{sid}]] layout.preset '{preset}' tidak valid. Harus salah satu dari {sorted(V10_LAYOUT_PRESETS)}."
                    )

    cues = data.get("cues")
    if not isinstance(cues, list) or not cues:
        errors.append("Field 'cues' wajib berupa array non-kosong.")
    else:
        for idx, cue in enumerate(cues):
            if not isinstance(cue, dict):
                errors.append(f"[cue[{idx}]] Item cue wajib berupa object.")
                continue
            cid = cue.get("id") or f"cue-{idx}"
            op = cue.get("op")
            if not isinstance(op, str) or op not in V10_CUE_OPS:
                errors.append(f"[cue[{idx}:{cid}]] cue.op '{op}' tidak valid. Harus salah satu dari {sorted(V10_CUE_OPS)}.")
            if cue.get("anchor") is None:
                errors.append(f"[cue[{idx}:{cid}]] Field 'anchor' wajib ada.")

    hex_hits = _scan_hex_colors(data)
    if hex_hits:
        sample = ", ".join(f"{p}={hx}" for p, hx in hex_hits[:5])
        errors.append(f"Ditemukan {len(hex_hits)} hardcoded hex color di scene V10: {sample}")
    return errors, len(hex_hits)


def _is_quiz_pause_transition(c1: dict[str, Any], c2: dict[str, Any], qp: dict[str, Any] | None) -> bool:
    if (c1["block_id"] == "b4_cue" and c2["block_id"] == "b4_reveal") or (
        c1["role"] == "quiz_pause_cue" and c2["role"] == "quiz_reveal"
    ):
        return True
    if isinstance(qp, dict) and isinstance(qp.get("start"), (int, float)) and isinstance(qp.get("end"), (int, float)):
        qp_start, qp_end = float(qp["start"]), float(qp["end"])
        if c1["end"] <= qp_start + 0.5 and c2["start"] >= qp_end - 0.5:
            return True
    return False


def validate_v10_scene(
    scene_data: dict[str, Any],
    timeline_data: dict[str, Any],
) -> tuple[bool, list[str], dict[str, Any]]:
    """Validate V10 scene.json against timeline.json, catalog.json, write/slot rules, and 0 hex."""
    data = scene_data if isinstance(scene_data, dict) else {}
    tl = timeline_data if isinstance(timeline_data, dict) else {}
    errors, hex_count = _validate_v10_structure(data)

    cues_raw = data.get("cues") if isinstance(data.get("cues"), list) else []
    stages_raw = data.get("stages") if isinstance(data.get("stages"), list) else []
    content_stages = [s for s in stages_raw if isinstance(s, dict) and s.get("type") != "stinger"]

    synthetic_cue_count = sum(1 for c in cues_raw if isinstance(c, dict) and c.get("synthetic") is True)
    synthetic_cue_ratio = round(synthetic_cue_count / max(1, len(cues_raw)), 4)
    write_cues = sum(1 for c in cues_raw if isinstance(c, dict) and c.get("op") in V10_WRITE_OPS)
    highlight_cues = sum(1 for c in cues_raw if isinstance(c, dict) and c.get("op") in V10_HIGHLIGHT_OPS)
    surgery_cues = sum(1 for c in cues_raw if isinstance(c, dict) and c.get("op") in V10_SURGERY_OPS)
    svg_cues = sum(1 for c in cues_raw if isinstance(c, dict) and c.get("op") in V10_SVG_OPS)
    content_cues = sum(1 for c in cues_raw if isinstance(c, dict) and c.get("op") in V10_TEXT_CONTENT_OPS)
    content_ratio = round(content_cues / max(1, len(cues_raw)), 4)
    svg_ratio = round(svg_cues / max(1, len(cues_raw)), 4)

    used_props = _collect_v10_svg_props(data)
    catalog_by_id = _get_v10_catalog_by_id()
    catalog_ids = set(catalog_by_id.keys())
    if catalog_ids:
        unknown_props = [p for p in used_props if p not in catalog_ids]
        if unknown_props:
            errors.append(f"svg_prop tidak terdaftar di catalog.json: {unknown_props}")
    seen_props: set[str] = set()
    dup_props: list[str] = []
    for p in used_props:
        if p in seen_props and p not in dup_props:
            dup_props.append(p)
        seen_props.add(p)
    if dup_props:
        errors.append(f"Duplikasi svg_prop dalam 1 episode dilarang: {dup_props}")

    if len(content_stages) < MIN_V10_STAGES:
        errors.append(
            f"Jumlah stage konten terlalu sedikit: {len(content_stages)} (< {MIN_V10_STAGES}, target 10-14)."
        )

    if synthetic_cue_count > 0 or synthetic_cue_ratio > MAX_V10_SYNTHETIC_RATIO:
        errors.append(
            f"synthetic_cue wajib 0 (ditemukan {synthetic_cue_count}, ratio={synthetic_cue_ratio:.4f})."
        )
    if content_ratio < MIN_V10_CONTENT_RATIO:
        errors.append(
            f"Dominasi cue konten aktif terlalu rendah: {content_ratio:.4f} (< {MIN_V10_CONTENT_RATIO})."
        )
    if svg_ratio > MAX_V10_SVG_RATIO:
        errors.append(
            f"Rasio cue SVG terlalu tinggi (SVG-blink spam): {svg_ratio:.4f} (> {MAX_V10_SVG_RATIO})."
        )

    blocks_tl = [b for b in (tl.get("blocks") or []) if isinstance(b, dict)]
    speech_dur = sum(max(0.0, float(b.get("end") or 0.0) - float(b.get("start") or 0.0)) for b in blocks_tl if b.get("words"))
    dur_sec = float(data.get("duration_sec") or tl.get("duration_sec") or 0.0)
    if dur_sec >= 180.0:
        min_writes = max(MIN_V10_WRITE_CUES_LONG, int(speech_dur / 8.5))
    else:
        min_writes = max(MIN_V10_WRITE_CUES, int(speech_dur / 8.5))
    if write_cues < min_writes:
        errors.append(
            f"Jumlah cue penulisan (writeText + writeWordSequence) kurang merata: {write_cues} (< {min_writes})."
        )

    uses_lc, lc_patterns = collect_living_canvas_target_patterns(stages_raw, catalog_by_id)
    if uses_lc and lc_patterns:
        invalid_targets: list[str] = []
        for idx, c in enumerate(cues_raw):
            if not isinstance(c, dict):
                continue
            op = str(c.get("op") or "")
            if op in ("revealQuizOption", "revealQuizAnswer"):
                continue
            cand_tgts: list[str] = []
            for key in ("target", "reason_target", "wrong_target", "right_target", "strike_target", "arrow_target", "summary_target", "badge_target", "prop_target", "replay_target"):
                val = c.get(key)
                if isinstance(val, str) and val.strip():
                    cand_tgts.append(val.strip())
            if isinstance(c.get("targets"), list):
                for val in c["targets"]:
                    if isinstance(val, str) and val.strip():
                        cand_tgts.append(val.strip())
            for tgt in cand_tgts:
                if not is_valid_living_canvas_target(tgt, lc_patterns):
                    invalid_targets.append(f"cue[{idx}:{c.get('id')}]={tgt}")
        if invalid_targets:
            errors.append(
                f"Target cue di luar pola living_canvas_contract.json ({len(invalid_targets)}): {invalid_targets[:5]}"
            )

    container_writes: list[str] = []
    write_target_counts: dict[str, int] = {}
    for idx, c in enumerate(cues_raw):
        if not isinstance(c, dict):
            continue
        if str(c.get("op") or "") not in V10_WRITE_OPS:
            continue
        tgts: list[str] = []
        if isinstance(c.get("target"), str) and c["target"].strip():
            tgts.append(c["target"].strip())
        if isinstance(c.get("targets"), list):
            for t in c["targets"]:
                if isinstance(t, str) and t.strip():
                    tgts.append(t.strip())
        for tgt in tgts:
            if _V10_CONTAINER_TARGET_RE.search(tgt):
                container_writes.append(f"cue[{idx}:{c.get('id')}]={tgt}")
            write_target_counts[tgt] = write_target_counts.get(tgt, 0) + 1
    dup_writes = {k: v for k, v in write_target_counts.items() if v > 1}
    if container_writes:
        errors.append(
            f"writeText/writeWordSequence dilarang menarget ID kontainer ({len(container_writes)}): {container_writes[:5]}"
        )
    if dup_writes:
        sample_dup = [f"{k}({v}x)" for k, v in list(dup_writes.items())[:5]]
        errors.append(
            f"Duplikasi cue write* pada target ID yang sama dilarang ({len(dup_writes)}): {sample_dup}"
        )

    metrics: dict[str, Any] = {
        "total_queries": 0,
        "exact_hits": 0,
        "misses": 0,
        "max_speech_gap_sec": 0.0,
        "max_gap_pair": [],
        "hex_count": hex_count,
        "content_stages": len(content_stages),
        "total_cues": len(cues_raw),
        "write_cues": write_cues,
        "highlight_cues": highlight_cues,
        "surgery_cues": surgery_cues,
        "svg_cues": svg_cues,
        "content_cues": content_cues,
        "content_ratio": content_ratio,
        "svg_ratio": svg_ratio,
        "audio_block_coverage": 0.0,
        "synthetic_cue_count": synthetic_cue_count,
        "synthetic_cue_ratio": synthetic_cue_ratio,
        "unique_svg_props": len(seen_props),
        "svg_props": used_props,
        "container_writes": len(container_writes),
        "duplicate_writes": len(dup_writes),
        "stage_overlaps": 0,
    }

    blocks = tl.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        errors.append("timeline_data wajib memiliki array 'blocks' non-kosong.")
        return False, errors, metrics

    blocks_by_id, block_words, all_words = _build_timeline_index_v10(tl)

    def _track_anchor(spec: Any, default_bid: str | None, label: str) -> dict[str, Any]:
        res = _resolve_anchor_v10(
            spec,
            tl,
            default_bid,
            blocks_by_id=blocks_by_id,
            block_words=block_words,
            all_words=all_words,
        )
        if res["is_query"]:
            metrics["total_queries"] += 1
            if res["ok"]:
                metrics["exact_hits"] += 1
            else:
                metrics["misses"] += 1
        if not res["ok"]:
            errors.append(f"[{label}] {res['error']}")
        return res

    resolved_stages: list[tuple[str, float, float | None]] = []
    for idx, stage in enumerate(data.get("stages") or []):
        if not isinstance(stage, dict):
            continue
        sid = str(stage.get("id") or f"stage-{idx}")
        s_bid = stage.get("block_id") or stage.get("blockId")
        ent_t: float | None = None
        ex_t: float | None = None
        if stage.get("enter") is not None:
            r_ent = _track_anchor(stage["enter"], s_bid, f"stage[{idx}:{sid}].enter")
            if r_ent["ok"]:
                ent_t = float(r_ent["start"])
        if stage.get("exit") is not None:
            r_ex = _track_anchor(stage["exit"], s_bid, f"stage[{idx}:{sid}].exit")
            if r_ex["ok"]:
                ex_t = float(r_ex["end"])
        if ent_t is not None:
            resolved_stages.append((sid, ent_t, ex_t))

    stage_overlaps: list[str] = []
    for idx_s in range(len(resolved_stages) - 1):
        sid_a, _, ex_a = resolved_stages[idx_s]
        sid_b, ent_b, _ = resolved_stages[idx_s + 1]
        if ex_a is not None and ex_a > ent_b + 1e-6:
            stage_overlaps.append(f"{sid_a}.exit={ex_a:.3f} > {sid_b}.enter={ent_b:.3f}")
    metrics["stage_overlaps"] = len(stage_overlaps)
    if stage_overlaps:
        errors.append(f"Stage overlap terdeteksi ({len(stage_overlaps)}): {stage_overlaps[:5]}")

    resolved_cues: list[dict[str, Any]] = []
    for idx, cue in enumerate(cues_raw):
        if not isinstance(cue, dict):
            continue
        cid = str(cue.get("id") or f"cue-{idx}")
        c_bid = cue.get("block_id") or cue.get("blockId")
        if cue.get("anchor") is None:
            metrics["total_queries"] += 1
            metrics["misses"] += 1
            continue
        a_res = _track_anchor(cue["anchor"], c_bid, f"cue[{idx}:{cid}].anchor")
        end_res = None
        if cue.get("end_anchor") is not None:
            end_res = _track_anchor(cue["end_anchor"], c_bid or a_res.get("block_id"), f"cue[{idx}:{cid}].end_anchor")
        if a_res["ok"]:
            eff_bid = str(a_res.get("block_id") or c_bid or "")
            blk_meta = blocks_by_id.get(eff_bid, {})
            babak = cue.get("babak") if cue.get("babak") is not None else blk_meta.get("babak")
            role = str(blk_meta.get("role") or "")
            c_start = float(a_res["start"])
            c_end = float(end_res["end"]) if (end_res and end_res["ok"]) else float(a_res["end"])
            if c_end < c_start:
                c_end = c_start
            resolved_cues.append(
                {
                    "id": cid,
                    "idx": idx,
                    "block_id": eff_bid,
                    "babak": babak,
                    "role": role,
                    "op": str(cue.get("op") or ""),
                    "target": cue.get("target"),
                    "restore_all": bool(cue.get("restore_all")),
                    "start": c_start,
                    "end": c_end,
                }
            )

    first_slot_times: dict[int, float] = {}
    for rc in resolved_cues:
        if rc["restore_all"]:
            continue
        tgt = str(rc.get("target") or "")
        m_slot = re.match(r"^tax-slot-(\d+)$", tgt)
        if m_slot:
            s_num = int(m_slot.group(1))
            if s_num not in first_slot_times or rc["start"] < first_slot_times[s_num]:
                first_slot_times[s_num] = rc["start"]
    if len(first_slot_times) >= 2:
        prev_num, prev_t = None, -1.0
        for s_num in sorted(first_slot_times):
            t_first = first_slot_times[s_num]
            if prev_num is not None and t_first + 1e-3 < prev_t:
                errors.append(
                    f"Urutan pembukaan slot tax-slot-{prev_num} ({prev_t:.3f}s) -> tax-slot-{s_num} ({t_first:.3f}s) melompat/tidak kronologis."
                )
            prev_num, prev_t = s_num, t_first

    if len(resolved_cues) >= 2:
        resolved_cues.sort(key=lambda item: (item["start"], item["end"], item["idx"]))
        qp = tl.get("quiz_pause") if isinstance(tl.get("quiz_pause"), dict) else None
        active_cue = resolved_cues[0]
        active_end = float(active_cue["end"])
        max_gap = 0.0
        max_pair: list[Any] = []
        for curr in resolved_cues[1:]:
            skip_transition = (
                active_cue["babak"] != curr["babak"]
                or (active_cue["role"] == "chapter_end" and curr["block_id"] != active_cue["block_id"])
                or _is_quiz_pause_transition(active_cue, curr, qp)
            )
            if skip_transition:
                active_cue = curr
                active_end = float(curr["end"])
                continue
            gap = round(max(0.0, float(curr["start"]) - active_end), 3)
            if gap > max_gap:
                max_gap = gap
                max_pair = [active_cue["id"], curr["id"], active_end, curr["start"], gap]
            if float(curr["end"]) > active_end:
                active_end = float(curr["end"])
                active_cue = curr
        metrics["max_speech_gap_sec"] = max_gap
        metrics["max_gap_pair"] = max_pair
        if max_gap > MAX_V10_SPEECH_GAP_SEC:
            errors.append(
                f"Celah visual antar-cue terlalu lebar: {max_gap:.3f}s (> {MAX_V10_SPEECH_GAP_SEC}s) pada {max_pair}."
            )

    # 100% Audio-block content coverage check (every non-transition speech block needs >= 1 text content cue)
    speech_blocks = [
        b for b in blocks
        if isinstance(b, dict)
        and (b.get("words") or [])
        and str(b.get("role") or "") not in ("stinger", "transition")
    ]
    uncovered_blocks: list[str] = []
    for blk in speech_blocks:
        bid = str(blk.get("id") or "")
        bs = float(blk.get("start") or 0.0)
        be = float(blk.get("end") or bs)
        has_content = any(
            rc["op"] in V10_TEXT_CONTENT_OPS
            and (rc["block_id"] == bid or (bs - 0.35 <= rc["start"] <= be + 0.35))
            for rc in resolved_cues
        )
        if not has_content:
            uncovered_blocks.append(bid)
    if speech_blocks:
        metrics["audio_block_coverage"] = round((len(speech_blocks) - len(uncovered_blocks)) / len(speech_blocks), 4)
    if uncovered_blocks:
        errors.append(
            f"Blok bicara berikut tidak memiliki cue konten teks aktif (kosong / SVG-only): {uncovered_blocks}"
        )

    return len(errors) == 0, errors, metrics


def compact_text(text: str, max_chars: int) -> tuple[str, bool]:
    """Compact text at a word boundary so len(result) <= max_chars.

    Never cuts inside a word; collapses redundant whitespace first.
    Returns (compacted_text, was_truncated).
    """
    cleaned = re.sub(r"\s+", " ", str(text or "")).strip()
    if len(cleaned) <= max_chars:
        return cleaned, False

    if max_chars <= 3:
        return cleaned[:max_chars], True

    limit = max_chars - 1
    candidate = cleaned[:limit].rstrip()
    if " " in candidate and len(cleaned) > limit:
        if cleaned[limit] != " ":
            last_space = candidate.rfind(" ")
            if last_space >= int(limit * 0.45):
                candidate = candidate[:last_space].rstrip(" ,;:-")
    return f"{candidate}…", True


def _apply_budget(
    obj: dict[str, Any],
    key: str,
    max_chars: int,
    context: str,
    warnings: list[str],
) -> None:
    val = obj.get(key)
    if not isinstance(val, str):
        return
    compacted, changed = compact_text(val, max_chars)
    if changed:
        warnings.append(
            f"[{context}] '{key}' melebihi {max_chars} karakter ({len(val)} -> {len(compacted)}), dipadatkan otomatis."
        )
    obj[key] = compacted


def sanitize_and_lint(
    scene_data: dict[str, Any],
    timeline_data: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], bool, list[str], list[str]]:
    """Sanitize character budgets on word boundaries and validate V3 or V10 scene.json payloads."""
    data = copy.deepcopy(scene_data) if isinstance(scene_data, dict) else {}
    errors: list[str] = []
    warnings: list[str] = []

    if str(data.get("schema_version") or "") == "10.0":
        if timeline_data is not None:
            ok_v10, v10_errors, _ = validate_v10_scene(data, timeline_data)
            return data, ok_v10, v10_errors, warnings
        v10_errors, _ = _validate_v10_structure(data)
        warnings.append("timeline_data tidak diberikan; validasi anchor sync & speech gap V10 dilewati.")
        return data, len(v10_errors) == 0, v10_errors, warnings

    required_top = ("subtes", "judul", "duration_sec", "preview_only", "scenes", "quiz_pause")
    for key in required_top:
        if key not in data:
            errors.append(f"Field wajib top-level '{key}' tidak ditemukan.")

    ep_id = data.get("episode_id") or data.get("subbab_id")
    if not isinstance(ep_id, str) or not ep_id.strip():
        errors.append("Field 'episode_id' (atau 'subbab_id') wajib berupa string non-kosong.")
    if not isinstance(data.get("subtes"), str) or not str(data.get("subtes")).strip():
        errors.append("Field 'subtes' wajib berupa string non-kosong.")
    if not isinstance(data.get("judul"), str) or not str(data.get("judul")).strip():
        errors.append("Field 'judul' wajib berupa string non-kosong.")
    if not isinstance(data.get("preview_only"), bool):
        errors.append("Field 'preview_only' wajib berupa boolean.")

    dur = data.get("duration_sec")
    if not isinstance(dur, (int, float)) or float(dur) <= 0:
        errors.append("Field 'duration_sec' wajib bernilai angka > 0.")

    qp = data.get("quiz_pause")
    if qp is not None:
        if not isinstance(qp, dict):
            errors.append("Field 'quiz_pause' wajib berupa object atau null.")
        else:
            for qk in ("start", "end", "answer_start"):
                if not isinstance(qp.get(qk), (int, float)):
                    errors.append(f"'quiz_pause.{qk}' wajib berupa angka.")

    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append("Field 'scenes' wajib berupa array non-kosong.")
        return data, False, errors, warnings

    prev_end: float | None = None
    has_quiz = False
    has_end = False

    for idx, scene in enumerate(scenes):
        ctx = f"scene[{idx}]"
        if not isinstance(scene, dict):
            errors.append(f"[{ctx}] Item scene wajib berupa object.")
            continue

        sid = scene.get("id") or f"scene-{idx}"
        ctx = f"scene[{idx}:{sid}]"

        tpl = scene.get("template")
        if not isinstance(tpl, str) or tpl not in ALLOWED_TEMPLATES:
            errors.append(f"[{ctx}] Template '{tpl}' tidak valid. Harus salah satu dari {sorted(ALLOWED_TEMPLATES)}.")
            continue

        if tpl == "quiz_split":
            has_quiz = True
        if tpl == "end_card":
            has_end = True

        t_start = scene.get("start")
        t_end = scene.get("end")
        if not isinstance(t_start, (int, float)) or not isinstance(t_end, (int, float)):
            errors.append(f"[{ctx}] 'start' dan 'end' wajib berupa angka.")
        else:
            t_start = float(t_start)
            t_end = float(t_end)
            if t_start < 0:
                errors.append(f"[{ctx}] 'start' ({t_start}) tidak boleh negatif.")
            if t_end <= t_start:
                errors.append(f"[{ctx}] 'end' ({t_end}) wajib lebih besar dari 'start' ({t_start}).")
            if prev_end is not None:
                if t_start < prev_end - MAX_TIME_OVERLAP_SEC:
                    errors.append(f"[{ctx}] Tabrakan waktu: start={t_start:.3f} < prev_end={prev_end:.3f}.")
                elif t_start - prev_end > MAX_TIME_GAP_SEC:
                    errors.append(
                        f"[{ctx}] Celah waktu terlalu lebar: start={t_start:.3f} - prev_end={prev_end:.3f} = {t_start - prev_end:.3f}s (> {MAX_TIME_GAP_SEC}s)."
                    )
            prev_end = t_end

        sdata = scene.get("data")
        if not isinstance(sdata, dict):
            errors.append(f"[{ctx}] Field 'data' wajib berupa object.")
            continue

        # Variant validation for variant-bearing components
        if tpl in COMPONENT_VARIANTS:
            variant = sdata.get("variant")
            allowed_v = COMPONENT_VARIANTS[tpl]
            if variant is not None and variant not in allowed_v:
                errors.append(f"[{ctx}] Variant '{variant}' tidak valid untuk '{tpl}'. Pilihan: {allowed_v}.")

        # Title / heading <= 52 chars
        _apply_budget(sdata, "title", MAX_TITLE_CHARS, ctx, warnings)
        _apply_budget(sdata, "heading", MAX_TITLE_CHARS, ctx, warnings)

        if tpl == "geometry_canvas":
            preset = sdata.get("preset")
            if not isinstance(preset, str) or preset not in GEOMETRY_PRESETS:
                errors.append(
                    f"[{ctx}] 'geometry_canvas' wajib menyertakan 'data.preset' dari {sorted(GEOMETRY_PRESETS)}."
                )

        if tpl == "katex_stepper":
            for list_key in ("formulas", "steps", "rows"):
                items = sdata.get(list_key)
                if isinstance(items, list):
                    if len(items) > MAX_KATEX_ROWS:
                        warnings.append(f"[{ctx}] '{list_key}' dipotong ke sliding window maks {MAX_KATEX_ROWS} baris.")
                        sdata[list_key] = items[:MAX_KATEX_ROWS]
                    for fi, fm in enumerate(sdata[list_key]):
                        if isinstance(fm, dict):
                            _apply_budget(fm, "label", MAX_SVG_LABEL_CHARS, f"{ctx}.{list_key}[{fi}]", warnings)
                            _apply_budget(fm, "note", MAX_ITEM_CHARS, f"{ctx}.{list_key}[{fi}]", warnings)
                            _apply_budget(fm, "text", MAX_ITEM_CHARS, f"{ctx}.{list_key}[{fi}]", warnings)
            _apply_budget(sdata, "insight", MAX_ITEM_CHARS, ctx, warnings)

        elif tpl == "story_flow":
            nodes = sdata.get("nodes")
            if isinstance(nodes, list):
                if len(nodes) > MAX_CARDS_PER_SCENE:
                    warnings.append(f"[{ctx}] nodes dipotong menjadi maks {MAX_CARDS_PER_SCENE}.")
                    sdata["nodes"] = nodes[:MAX_CARDS_PER_SCENE]
                for ni, n in enumerate(sdata["nodes"]):
                    if isinstance(n, dict):
                        _apply_budget(n, "label", MAX_SVG_LABEL_CHARS, f"{ctx}.nodes[{ni}]", warnings)
                        _apply_budget(n, "sub", MAX_SVG_LABEL_CHARS, f"{ctx}.nodes[{ni}]", warnings)
            cards = sdata.get("cards")
            if isinstance(cards, list):
                sdata["cards"] = cards[:MAX_CARDS_PER_SCENE]
                for ci, c in enumerate(sdata["cards"]):
                    if isinstance(c, dict):
                        _apply_budget(c, "text", MAX_ITEM_CHARS, f"{ctx}.cards[{ci}]", warnings)
            _apply_budget(sdata, "takeaway", MAX_ITEM_CHARS, ctx, warnings)

        elif tpl == "syntax_blocks":
            tokens = sdata.get("tokens") or sdata.get("blocks")
            if isinstance(tokens, list):
                for ti, tok in enumerate(tokens):
                    if isinstance(tok, dict):
                        _apply_budget(tok, "label", MAX_SVG_LABEL_CHARS, f"{ctx}.tokens[{ti}]", warnings)
                        _apply_budget(tok, "role", MAX_SVG_LABEL_CHARS, f"{ctx}.tokens[{ti}]", warnings)
                        _apply_budget(tok, "text", MAX_ITEM_CHARS, f"{ctx}.tokens[{ti}]", warnings)
            _apply_budget(sdata, "note", MAX_ITEM_CHARS, ctx, warnings)

        elif tpl == "split_story_math":
            _apply_budget(sdata, "story_quote", MAX_PASSAGE_CHARS, ctx, warnings)
            _apply_budget(sdata, "takeaway", MAX_ITEM_CHARS, ctx, warnings)
            mappings = sdata.get("mappings")
            if isinstance(mappings, list):
                sdata["mappings"] = mappings[:MAX_CARDS_PER_SCENE]
                for mi, mp in enumerate(sdata["mappings"]):
                    if isinstance(mp, dict):
                        _apply_budget(mp, "phrase", MAX_ITEM_CHARS, f"{ctx}.mappings[{mi}]", warnings)
                        _apply_budget(mp, "math", MAX_SVG_LABEL_CHARS, f"{ctx}.mappings[{mi}]", warnings)

        elif tpl == "text_highlight":
            _apply_budget(sdata, "passage", MAX_PASSAGE_CHARS, ctx, warnings)
            _apply_budget(sdata, "quote", MAX_PASSAGE_CHARS, ctx, warnings)
            _apply_budget(sdata, "excerpt", MAX_PASSAGE_CHARS, ctx, warnings)
            for list_key in ("points", "excerpts", "comments"):
                items = sdata.get(list_key)
                if isinstance(items, list):
                    sdata[list_key] = items[:MAX_CARDS_PER_SCENE]
                    for pi, p in enumerate(sdata[list_key]):
                        if isinstance(p, dict):
                            _apply_budget(p, "text", MAX_PASSAGE_CHARS if list_key in ("excerpts", "comments") else MAX_ITEM_CHARS, f"{ctx}.{list_key}[{pi}]", warnings)
                            _apply_budget(p, "author", MAX_SVG_LABEL_CHARS, f"{ctx}.{list_key}[{pi}]", warnings)

        elif tpl == "sentence_compare":
            _apply_budget(sdata, "wrong_sentence", MAX_PASSAGE_CHARS, ctx, warnings)
            _apply_budget(sdata, "right_sentence", MAX_PASSAGE_CHARS, ctx, warnings)
            _apply_budget(sdata, "wrong_reason", MAX_ITEM_CHARS, ctx, warnings)
            _apply_budget(sdata, "right_reason", MAX_ITEM_CHARS, ctx, warnings)
            _apply_budget(sdata, "rule_note", MAX_ITEM_CHARS, ctx, warnings)

        elif tpl == "word_spell_morph":
            if isinstance(sdata.get("words"), list):
                for wi, wobj in enumerate(sdata["words"]):
                    if isinstance(wobj, dict):
                        _apply_budget(wobj, "note", MAX_ITEM_CHARS, f"{ctx}.words[{wi}]", warnings)

        elif tpl == "rule_transform_lab":
            if isinstance(sdata.get("rows"), list):
                sdata["rows"] = sdata["rows"][:4]
                for ri, robj in enumerate(sdata["rows"]):
                    if isinstance(robj, dict):
                        _apply_budget(robj, "label", MAX_TITLE_CHARS, f"{ctx}.rows[{ri}]", warnings)
                        _apply_budget(robj, "note", MAX_ITEM_CHARS, f"{ctx}.rows[{ri}]", warnings)
            _apply_budget(sdata, "takeaway", MAX_ITEM_CHARS, ctx, warnings)

        elif tpl == "sentence_surgery":
            _apply_budget(sdata, "initial_hint", MAX_ITEM_CHARS, ctx, warnings)

        elif tpl == "contrast_duel":
            if isinstance(sdata.get("pairs"), list):
                sdata["pairs"] = sdata["pairs"][:4]
                for pi, pobj in enumerate(sdata["pairs"]):
                    if isinstance(pobj, dict):
                        _apply_budget(pobj, "rule", MAX_SVG_LABEL_CHARS, f"{ctx}.pairs[{pi}]", warnings)

        elif tpl == "data_chart":
            _apply_budget(sdata, "chart_title", MAX_TITLE_CHARS, ctx, warnings)
            _apply_budget(sdata, "x_label", MAX_SVG_LABEL_CHARS, ctx, warnings)
            _apply_budget(sdata, "y_label", MAX_SVG_LABEL_CHARS, ctx, warnings)
            if isinstance(sdata.get("key_points"), list):
                sdata["key_points"] = sdata["key_points"][:3]
                for ki, kp in enumerate(sdata["key_points"]):
                    if isinstance(kp, dict):
                        _apply_budget(kp, "text", MAX_ITEM_CHARS, f"{ctx}.key_points[{ki}]", warnings)

        elif tpl == "quiz_split":
            variant = str(sdata.get("variant", "2opt")).strip()
            _apply_budget(sdata, "premise_fact", 95, ctx, warnings)
            _apply_budget(sdata, "premise_conc", 95, ctx, warnings)
            _apply_budget(sdata, "question", 140, ctx, warnings)
            _apply_budget(sdata, "anchor_sub", 130, ctx, warnings)
            if variant == "2opt":
                valid_opt_keys: tuple[str, ...] = ("A", "B")
            elif variant == "pq_4opt":
                valid_opt_keys = ("A", "B", "C", "D")
            elif variant == "ds_5opt":
                valid_opt_keys = ("A", "B", "C", "D", "E")
            else:
                valid_opt_keys = ("A", "B")
            for ok in ("option_a", "option_b", "option_c", "option_d", "option_e"):
                _apply_budget(sdata, ok, MAX_QUIZ_OPTION_CHARS, ctx, warnings)
            corr = str(sdata.get("correct", "")).strip().upper()
            if corr not in valid_opt_keys:
                errors.append(f"[{ctx}] 'data.correct' wajib salah satu dari {valid_opt_keys} untuk variant '{variant}'.")
            else:
                sdata["correct"] = corr

        if tpl in SVG_LABEL_TEMPLATES:
            for svg_key in (
                "left_island", "left_sub", "right_island", "right_sub", "bridge_label",
                "strengthen_label", "weaken_label", "pointer_label", "left_label", "right_label",
                "overlap_label", "premise_p", "conclusion_q", "left_title", "right_title",
                "x_label", "y_label", "axis_label", "preset_label",
            ):
                _apply_budget(sdata, svg_key, MAX_SVG_LABEL_CHARS, ctx, warnings)
            if isinstance(sdata.get("labels"), list):
                new_labels = []
                for li, lb in enumerate(sdata["labels"][:8]):
                    comp, ch = compact_text(str(lb), MAX_SVG_LABEL_CHARS)
                    if ch:
                        warnings.append(f"[{ctx}.labels[{li}]] dipadatkan ke {MAX_SVG_LABEL_CHARS} karakter.")
                    new_labels.append(comp)
                sdata["labels"] = new_labels
            if isinstance(sdata.get("points"), list):
                new_pts = []
                for pi, pt in enumerate(sdata["points"][:6]):
                    if isinstance(pt, str):
                        comp, ch = compact_text(pt, MAX_SVG_LABEL_CHARS)
                        if ch:
                            warnings.append(f"[{ctx}.points[{pi}]] dipadatkan ke {MAX_SVG_LABEL_CHARS} karakter.")
                        new_pts.append(comp)
                    else:
                        new_pts.append(pt)
                sdata["points"] = new_pts
            if isinstance(sdata.get("cards"), list):
                sdata["cards"] = sdata["cards"][:MAX_CARDS_PER_SCENE]
                for ci, c in enumerate(sdata["cards"]):
                    if isinstance(c, dict):
                        _apply_budget(c, "text", MAX_ITEM_CHARS, f"{ctx}.cards[{ci}]", warnings)
            _apply_budget(sdata, "takeaway", MAX_ITEM_CHARS, ctx, warnings)

    if not has_quiz:
        warnings.append("Daftar scenes tidak memiliki template 'quiz_split'.")
    if not has_end:
        warnings.append("Daftar scenes tidak memiliki template 'end_card'.")

    return data, len(errors) == 0, errors, warnings

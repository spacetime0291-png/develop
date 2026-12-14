"""Data-driven Kit Bahasa (T07/T08) V10 Living Canvas scene.json compiler.

Supports:
1. AI Visual Director CDP blueprints (10-14 dynamic Living Canvas stages + per-sentence beats).
2. Generic data-driven fallback (8-12 dynamic Living Canvas stages from scripts_json + timeline.json).

Enforces:
- Write-as-spoken coverage on all text elements (0 dead static text).
- Active vocalHighlight / focusItem choreography with 100% audio block coverage.
- 0 synthetic cues, SVG cues <= 20% of total cues, 0 duplicate svg_prop, 0 hardcoded hex.
- Strict target validation against web_player/js/v10/living_canvas_contract.json + catalog.json.
"""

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
    V10_HIGHLIGHT_OPS,
    V10_SVG_OPS,
    V10_TEXT_CONTENT_OPS,
    V10_WRITE_OPS,
    _find_word_span_v10,
    _norm_v10,
    _resolve_anchor_v10,
    collect_living_canvas_target_patterns,
    compact_text,
    is_valid_living_canvas_target,
    load_living_canvas_contract,
)

CATALOG_PATH = PROJECT_ROOT / "web_player" / "js" / "v10" / "svg_packs" / "catalog.json"
BLUEPRINT_DIR = PROJECT_ROOT / "output" / "visual_director"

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

PRIMITIVE_ROLE_MAP = {
    "live_hook_board": "hook",
    "pillar_overview_board": "pillars",
    "concept_deep_dive": "pillars",
    "sentence_surgery_board": "surgery",
    "contrast_duel_board": "contrast",
    "strategy_steps_board": "pillars",
    "quiz_live_board": "quiz",
    "anchor_recap_board": "anchor",
}

_CATALOG_CACHE: tuple[list[dict[str, Any]], dict[str, dict[str, Any]]] | None = None


_CONTAINER_TARGET_RE = re.compile(r"-(?:slot|step|row|card|ex|rule)-\d+$")


def _normalize_quiz_status_icon(raw_status: Any) -> str:
    s = str(raw_status or "").strip().lower()
    if s in ("correct", "right", "true") or s.startswith("✓"):
        return "✓"
    if s in ("wrong", "danger", "false", "×") or s.startswith("✕"):
        return "✕"
    return "•"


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
    """Load cached Living Canvas AI Visual Director blueprint if present and schema-valid."""
    bp_path = BLUEPRINT_DIR / f"{episode_id}_v10_blueprint.json"
    if not bp_path.exists():
        return None
    try:
        data = json.loads(bp_path.read_text(encoding="utf-8"))
        if (
            isinstance(data, dict)
            and str(data.get("preset") or "") == "living_canvas"
            and isinstance(data.get("stages"), list)
            and len(data["stages"]) >= 8
        ):
            return data
    except Exception:
        return None
    return None


def _toks(text: str) -> set[str]:
    return {_norm_v10(t) for t in re.split(r"\s+", str(text or "")) if len(_norm_v10(t)) >= 3}


def _det_score_hash(seed_key: str) -> int:
    digest = hashlib.sha256(seed_key.encode("utf-8")).digest()
    return int.from_bytes(digest[:4], "big")


def _split_sentences(text: str) -> list[str]:
    cleaned = re.sub(r"\s+", " ", str(text or "")).strip()
    if not cleaned:
        return []
    parts = re.split(r"(?<=[.!?])\s+", cleaned)
    return [p.strip() for p in parts if p.strip()]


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


def _pick_unique_svg_prop(
    episode_id: str,
    stage_id: str,
    primitive: str,
    preferred_id: str | None,
    stage_text: str,
    used_ids: set[str],
    prev_style: str | None,
) -> dict[str, Any]:
    """Select 1 unique catalog SVG prop, respecting preferred_id if unused."""
    catalog, by_id = load_svg_catalog()
    pref = str(preferred_id or "").strip()
    if pref and pref in by_id and pref not in used_ids:
        chosen = by_id[pref]
        used_ids.add(pref)
        return chosen

    if primitive == "anchor_recap_board" and "qz_anchor_trophy" in by_id and "qz_anchor_trophy" not in used_ids:
        used_ids.add("qz_anchor_trophy")
        return by_id["qz_anchor_trophy"]

    role = PRIMITIVE_ROLE_MAP.get(primitive, "pillars")
    pool = [p for p in catalog if p["id"] not in used_ids]
    if not pool:
        pool = list(catalog)
    fresh = [p for p in pool if p.get("style") != prev_style]
    if fresh:
        pool = fresh
    role_pool = [p for p in pool if role in (p.get("roles") or [])]
    if role_pool:
        pool = role_pool

    txt_low = stage_text.lower()
    scored = []
    for p in pool:
        rel = _tag_relevance_score(p, txt_low)
        tie = _det_score_hash(f"{episode_id}::{stage_id}::{p['id']}") % 1000
        scored.append((rel, -tie, p))
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    chosen = scored[0][2]
    used_ids.add(str(chosen["id"]))
    return chosen


def _char_diff(word: str, part: str, kind: str) -> dict[str, str] | None:
    if not word or not part:
        return None
    idx = word.lower().rfind(part.lower()) if kind == "old" else word.lower().find(part.lower())
    if idx < 0:
        idx = word.lower().find(part.lower())
    if idx < 0:
        return None
    return {
        "prefix": word[:idx],
        "diff": word[idx : idx + len(part)],
        "suffix": word[idx + len(part) :],
        "kind": kind,
    }


def _phrase_at(words: list[dict[str, Any]], bid: str, idx: int, span: int = 3, lead: float = -0.11) -> dict[str, Any]:
    if not words:
        return {"block": bid, "edge": "start"}
    i0 = max(0, min(len(words) - 1, idx))
    i1 = min(len(words), i0 + max(1, span))
    if i1 - i0 < 2 and i0 > 0:
        i0 = max(0, i1 - 2)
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


def _match_phrase(
    words: list[dict[str, Any]],
    bid: str,
    desired: str | None,
    lead: float = -0.11,
    min_start: float = 0.0,
) -> dict[str, Any] | None:
    cand = str(desired or "").strip()
    if not cand or not words:
        return None
    hit = _find_word_span_v10(words, cand, occ=1)
    if hit is not None and hit[0] >= min_start - 0.05:
        return {"phrase": cand, "occ": 1, "block_id": bid, "lead": lead}
    c_toks = [_norm_v10(t) for t in cand.split() if _norm_v10(t)]
    wnorms = [_norm_v10(w.get("word", "")) for w in words]
    for width in (min(4, len(c_toks)), min(3, len(c_toks)), min(2, len(c_toks)), 1):
        if width <= 0:
            continue
        for s in range(max(0, len(c_toks) - width + 1)):
            sub = c_toks[s : s + width]
            if width == 1 and len(sub[0]) < 3:
                continue
            for i in range(len(wnorms) - width + 1):
                if float(words[i]["start"]) >= min_start - 0.05 and wnorms[i : i + width] == sub:
                    return _phrase_at(words, bid, i, width, lead=lead)
    return None


def _best_anchor_for_text(
    text: str,
    block_ids: list[str],
    words_map: dict[str, list[dict[str, Any]]],
    frac_hint: float = 0.2,
) -> tuple[str, dict[str, Any]]:
    """Find best block_id & anchor matching tokens of text; fallback to frac_hint."""
    t_toks = _toks(text)
    best_bid = block_ids[0]
    best_idx = 0
    best_score = 0
    if t_toks:
        for bid in block_ids:
            words = words_map.get(bid) or []
            for i, w in enumerate(words):
                wn = _norm_v10(w.get("word", ""))
                if not wn or wn not in t_toks:
                    continue
                win_toks = {_norm_v10(x.get("word", "")) for x in words[i : min(len(words), i + 6)]}
                sc = len(t_toks & win_toks) * 10 + len(wn)
                if sc > best_score:
                    best_score = sc
                    best_bid = bid
                    best_idx = i
    if best_score > 0:
        words = words_map.get(best_bid) or []
        return best_bid, _phrase_at(words, best_bid, best_idx, min(3, max(1, len(words) - best_idx)))

    target_pos = int(max(0, min(len(block_ids) - 1, round(frac_hint * max(0, len(block_ids) - 1)))))
    bid = block_ids[target_pos]
    words = words_map.get(bid) or []
    w_idx = int((len(words) - 1) * max(0.0, min(0.9, frac_hint))) if words else 0
    return bid, _phrase_at(words, bid, w_idx, 3)


def _end_span_anchor(words: list[dict[str, Any]], bid: str, start_anc: dict[str, Any], max_sec: float = 1.6) -> dict[str, Any] | None:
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


def _sanitize_actor_id(raw_id: str, fallback: str, used_actor_ids: set[str]) -> str:
    base = re.sub(r"[^a-zA-Z0-9_-]+", "-", str(raw_id or fallback).strip()).strip("-") or fallback
    cand = base
    n = 2
    while cand in used_actor_ids:
        cand = f"{base}-{n}"
        n += 1
    used_actor_ids.add(cand)
    return cand


def _build_word_seq_items(
    sentence: str,
    keys: list[str],
    key_prefix: str,
    tone: str,
) -> list[dict[str, Any]]:
    """Build writeWordSequence items[] preserving key span IDs so key refs remain valid."""
    words = [w for w in str(sentence or "").split() if w]
    key_norms = [(_norm_v10(k), idx + 1) for idx, k in enumerate(keys or []) if _norm_v10(k)]
    assigned: set[int] = set()
    items: list[dict[str, Any]] = []
    for w in words:
        wn = _norm_v10(w)
        entry: dict[str, Any] = {"text": w}
        for kn, m_idx in key_norms:
            if m_idx not in assigned and wn == kn:
                entry["id"] = f"{key_prefix}-{m_idx}" if key_prefix else ""
                entry["vocalMark"] = True
                entry["tone"] = tone
                assigned.add(m_idx)
                break
        if not entry.get("id"):
            entry.pop("id", None)
        items.append(entry)
    return items


def _normalize_stage_params(
    primitive: str,
    raw_params: dict[str, Any],
    actor_id: str,
    svg_prop_id: str,
    script_data: dict[str, Any],
    row: dict[str, str],
    block_ids: list[str],
    blocks_by_id: dict[str, dict[str, Any]],
) -> tuple[dict[str, Any], set[str], list[str]]:
    """Normalize params to match living_canvas_contract.json limits & record instantiated refs."""
    contract = load_living_canvas_contract()
    limits = ((contract.get("primitives") or {}).get(primitive) or {}).get("params_schema", {}).get("limits") or {}
    vc = script_data.get("visual_cues") or {}
    judul = str(row.get("judul_episode") or script_data.get("judul_episode") or "").strip()

    p = dict(raw_params or {})
    p["id"] = actor_id
    p["svg_prop"] = svg_prop_id
    p["init_hidden"] = True

    instantiated_text_refs: list[str] = []
    valid_refs: set[str] = {actor_id, f"{actor_id}-svg"}

    def _reg_text(ref_id: str) -> None:
        valid_refs.add(ref_id)
        if ref_id not in instantiated_text_refs:
            instantiated_text_refs.append(ref_id)

    p["title"] = compact_text(str(p.get("title") or judul or "Ringkasan Materi"), 64)[0]
    _reg_text(f"{actor_id}-title")

    if p.get("subtitle"):
        p["subtitle"] = compact_text(str(p["subtitle"]), 96)[0]
        _reg_text(f"{actor_id}-subtitle")
    else:
        p.pop("subtitle", None)

    if primitive == "live_hook_board":
        p["badge"] = compact_text(str(p.get("badge") or p.get("kicker") or "PEMBUKA"), 32)[0]
        p["badge_tone"] = str(p.get("badge_tone") or "danger")
        valid_refs.update({f"{actor_id}-badge", f"{actor_id}-kicker"})
        _reg_text(f"{actor_id}-badge")
        raw_cards = list(p.get("cards") or [])[: int(limits.get("cards_max", 5))]
        while len(raw_cards) < 2:
            raw_cards.append({"tag": "Pola", "wrong": "Bentuk A", "right": "Bentuk B", "note": "Perhatikan kaidah baku.", "tone": "accent"})
        cards: list[dict[str, Any]] = []
        for idx, c in enumerate(raw_cards):
            cid = f"{actor_id}-card-{idx + 1}"
            tag = compact_text(str(c.get("tag") or f"Pola {idx + 1}"), 24)[0]
            wrong = compact_text(str(c.get("wrong") or c.get("bad") or "Keliru"), int(limits.get("word_chars", 28)))[0]
            right = compact_text(str(c.get("right") or c.get("good") or "Baku"), int(limits.get("word_chars", 28)))[0]
            note = compact_text(str(c.get("note") or c.get("reason") or tag), int(limits.get("note_chars", 64)))[0]
            cards.append({
                "id": cid,
                "tag": tag,
                "tone": str(c.get("tone") or ("danger" if idx % 2 == 0 else "accent")),
                "wrong": wrong,
                "right": right,
                "note": note,
            })
            valid_refs.update({cid, f"{cid}-tag", f"{cid}-wrong", f"{cid}-strike", f"{cid}-arrow", f"{cid}-right", f"{cid}-note"})
            instantiated_text_refs.extend([f"{cid}-tag", f"{cid}-wrong", f"{cid}-right", f"{cid}-note"])
        p["cards"] = cards
        if p.get("takeaway"):
            p["takeaway"] = compact_text(str(p["takeaway"]), 96)[0]
            _reg_text(f"{actor_id}-takeaway")
        else:
            p.pop("takeaway", None)

    elif primitive == "pillar_overview_board":
        raw_pil = list(p.get("pillars") or p.get("slots") or [])[: int(limits.get("pillars_max", 6))]
        while len(raw_pil) < 2:
            raw_pil.append({"badge": f"Pilar {len(raw_pil)+1}", "title": "Aturan Inti", "rule": "Kenali pola dasar.", "example": "Contoh baku"})
        pillars: list[dict[str, Any]] = []
        for idx, pl in enumerate(raw_pil):
            sid = f"{actor_id}-slot-{idx + 1}"
            badge = compact_text(str(pl.get("badge") or f"Pilar {idx + 1}"), 24)[0]
            title = compact_text(str(pl.get("title") or f"Kaidah {idx + 1}"), 36)[0]
            rule = compact_text(str(pl.get("rule") or title), int(limits.get("rule_chars", 72)))[0]
            example = compact_text(str(pl.get("example") or rule), int(limits.get("example_chars", 48)))[0]
            pillars.append({
                "id": sid,
                "badge": badge,
                "title": title,
                "rule": rule,
                "example": example,
                "tone": str(pl.get("tone") or ("correct" if idx % 2 else "accent")),
            })
            valid_refs.update({sid, f"{sid}-badge", f"{sid}-title", f"{sid}-rule", f"{sid}-example"})
            instantiated_text_refs.extend([f"{sid}-badge", f"{sid}-title", f"{sid}-rule", f"{sid}-example"])
        p["pillars"] = pillars
        if p.get("takeaway"):
            p["takeaway"] = compact_text(str(p["takeaway"]), 96)[0]
            _reg_text(f"{actor_id}-takeaway")
        else:
            p.pop("takeaway", None)

    elif primitive == "concept_deep_dive":
        p["kicker"] = compact_text(str(p.get("kicker") or p.get("badge") or "KUPAS TUNTAS"), 32)[0]
        p["badge_tone"] = str(p.get("badge_tone") or "accent")
        _reg_text(f"{actor_id}-kicker")
        p["rule"] = compact_text(str(p.get("rule") or p["title"]), 140)[0]
        _reg_text(f"{actor_id}-rule")
        raw_ex = list(p.get("examples") or [])[: int(limits.get("examples_max", 5))]
        while len(raw_ex) < 2:
            raw_ex.append({"mode": "sentence", "text": p["rule"], "reason": "Terapkan kaidah ini pada soal."})
        examples: list[dict[str, Any]] = []
        for idx, ex in enumerate(raw_ex):
            eid = f"{actor_id}-ex-{idx + 1}"
            mode = str(ex.get("mode") or ("sentence" if (ex.get("text") or ex.get("sentence")) and not (ex.get("wrong") or ex.get("right")) else "pair"))
            if mode == "sentence":
                txt = compact_text(str(ex.get("text") or ex.get("sentence") or p["rule"]), int(limits.get("sentence_chars", 110)))[0]
                reason = compact_text(str(ex.get("reason") or ex.get("note") or "Perhatikan struktur kata."), int(limits.get("reason_chars", 64)))[0]
                key_raw = str(ex.get("key") or ex.get("keyword") or "").strip()
                if key_raw and key_raw.lower() not in txt.lower():
                    key_raw = ""
                if not key_raw:
                    long_toks = [re.sub(r"[^a-zA-Z0-9-]", "", w) for w in txt.split() if len(re.sub(r"[^a-zA-Z0-9-]", "", w)) >= 5]
                    key_raw = long_toks[0] if long_toks else ""
                ex_obj: dict[str, Any] = {
                    "id": eid,
                    "mode": "sentence",
                    "text": txt,
                    "reason": reason,
                    "tone": str(ex.get("tone") or "accent"),
                }
                if key_raw:
                    ex_obj["key"] = key_raw
                    valid_refs.add(f"{eid}-key")
                valid_refs.update({eid, f"{eid}-text", f"{eid}-reason"})
                instantiated_text_refs.extend([f"{eid}-text", f"{eid}-reason"])
                examples.append(ex_obj)
            else:
                wrong = compact_text(str(ex.get("wrong") or ex.get("bad") or "Bentuk keliru"), 36)[0]
                right = compact_text(str(ex.get("right") or ex.get("good") or "Bentuk baku"), 36)[0]
                reason = compact_text(str(ex.get("reason") or ex.get("note") or "Sesuai kaidah baku."), int(limits.get("reason_chars", 64)))[0]
                examples.append({"id": eid, "mode": "pair", "wrong": wrong, "right": right, "reason": reason})
                valid_refs.update({eid, f"{eid}-wrong", f"{eid}-strike", f"{eid}-arrow", f"{eid}-right", f"{eid}-reason"})
                instantiated_text_refs.extend([f"{eid}-wrong", f"{eid}-right", f"{eid}-reason"])
        p["examples"] = examples
        if p.get("callout"):
            p["callout"] = compact_text(str(p["callout"]), 110)[0]
            _reg_text(f"{actor_id}-callout")
        else:
            p.pop("callout", None)

    elif primitive == "sentence_surgery_board":
        p["instruction"] = compact_text(str(p.get("instruction") or "Temukan & koreksi cacat kalimat"), 80)[0]
        _reg_text(f"{actor_id}-instruction")
        valid_refs.update({f"{actor_id}-sentence", "surgeryTokens"})
        raw_toks = list(p.get("tokens") or [])[: int(limits.get("tokens_max", 28))]
        tokens: list[dict[str, Any]] = []
        summaries: list[dict[str, Any]] = []
        d_num = 0
        w_num = 0
        for idx, tk in enumerate(raw_toks):
            is_def = bool(tk.get("defect_id") or (tk.get("wrong") and (tk.get("right") or tk.get("good"))))
            if is_def and d_num < 5:
                d_num += 1
                tid = f"{actor_id}-tok-{d_num}"
                did = str(tk.get("defect_id") or f"def_{d_num}")
                wrong = str(tk.get("wrong") or tk.get("text") or "").strip()
                right = str(tk.get("good") or tk.get("right") or wrong).strip()
                reason = compact_text(str(tk.get("reason") or "Perbaiki sesuai kaidah."), 48)[0]
                bad_part = str(tk.get("bad_part") or "")
                good_part = str(tk.get("good_part") or "")
                tok_obj: dict[str, Any] = {
                    "id": tid,
                    "defect_id": did,
                    "text": wrong,
                    "wrong": wrong,
                    "good": right,
                    "reason": reason,
                }
                bd = tk.get("bad_diff") or _char_diff(wrong, bad_part, "old")
                gd = tk.get("good_diff") or _char_diff(right, good_part, "new")
                if bd:
                    tok_obj["bad_diff"] = bd
                    valid_refs.add(f"{tid}-old")
                if gd:
                    tok_obj["good_diff"] = gd
                    valid_refs.add(f"{tid}-new")
                tokens.append(tok_obj)
                valid_refs.update({tid, f"{tid}-bad", f"{tid}-strike", f"{tid}-good", f"{tid}-reason"})
                sid = f"{actor_id}-summary-{d_num}"
                summaries.append({"id": sid, "fix": f"{wrong} → {right}", "reason": reason})
                valid_refs.update({sid, f"{sid}-fix", f"{sid}-reason"})
                instantiated_text_refs.extend([f"{sid}-fix", f"{sid}-reason"])
            else:
                w_num += 1
                txt = str(tk.get("text") or "").strip()
                if txt:
                    wid = f"{actor_id}-w-{idx + 1}"
                    tokens.append({"id": wid, "text": txt})
                    valid_refs.add(wid)
        if not summaries:
            raw_sum = list(p.get("summaries") or [])[:5]
            for idx, sm in enumerate(raw_sum):
                sid = f"{actor_id}-summary-{idx + 1}"
                fix_txt = compact_text(str(sm.get("fix") or f"{sm.get('wrong','')} → {sm.get('right','')}"), 36)[0]
                r_txt = compact_text(str(sm.get("reason") or "Koreksi baku"), 52)[0]
                summaries.append({"id": sid, "fix": fix_txt, "reason": r_txt})
                valid_refs.update({sid, f"{sid}-fix", f"{sid}-reason"})
                instantiated_text_refs.extend([f"{sid}-fix", f"{sid}-reason"])
        else:
            raw_sum = list(p.get("summaries") or [])
            for idx, sm in enumerate(summaries):
                if idx < len(raw_sum) and isinstance(raw_sum[idx], dict):
                    if raw_sum[idx].get("fix"):
                        sm["fix"] = compact_text(str(raw_sum[idx]["fix"]), 36)[0]
                    if raw_sum[idx].get("reason"):
                        sm["reason"] = compact_text(str(raw_sum[idx]["reason"]), 52)[0]
        p["tokens"] = tokens
        p["summaries"] = summaries[:5]
        _reg_text(f"{actor_id}-sentence")

    elif primitive == "contrast_duel_board":
        p["kicker"] = compact_text(str(p.get("kicker") or "RADAR JEBAKAN"), 32)[0]
        _reg_text(f"{actor_id}-kicker")
        p["wrong_label"] = compact_text(str(p.get("wrong_label") or "JEBAKAN ❌"), 36)[0]
        p["wrong_sentence"] = compact_text(str(p.get("wrong_sentence") or ""), 130)[0]
        p["right_label"] = compact_text(str(p.get("right_label") or "BAKU ✅"), 36)[0]
        p["right_sentence"] = compact_text(str(p.get("right_sentence") or ""), 130)[0]
        p["bridge_note"] = compact_text(str(p.get("bridge_note") or "Bandingkan pembedanya"), 48)[0]
        p["reason"] = compact_text(str(p.get("reason") or "Periksa akar kata dan kaidah resmi."), 110)[0]

        wkeys = [str(k).strip() for k in (p.get("wrong_keys") or []) if str(k).strip() and str(k).strip().lower() in p["wrong_sentence"].lower()][:4]
        rkeys = [str(k).strip() for k in (p.get("right_keys") or []) if str(k).strip() and str(k).strip().lower() in p["right_sentence"].lower()][:4]
        p["wrong_keys"] = wkeys
        p["right_keys"] = rkeys
        valid_refs.update({
            f"{actor_id}-wrong-panel", f"{actor_id}-wrong-label", f"{actor_id}-wrong-sent",
            f"{actor_id}-bridge", f"{actor_id}-bridge-note",
            f"{actor_id}-right-panel", f"{actor_id}-right-label", f"{actor_id}-right-sent",
            f"{actor_id}-reason",
        })
        for m in range(1, len(wkeys) + 1):
            valid_refs.add(f"{actor_id}-wrong-key-{m}")
        for m in range(1, len(rkeys) + 1):
            valid_refs.add(f"{actor_id}-right-key-{m}")
        instantiated_text_refs.extend([
            f"{actor_id}-wrong-label", f"{actor_id}-wrong-sent", f"{actor_id}-bridge-note",
            f"{actor_id}-right-label", f"{actor_id}-right-sent", f"{actor_id}-reason",
        ])

    elif primitive == "strategy_steps_board":
        raw_steps = list(p.get("steps") or [])[:4]
        while len(raw_steps) < 2:
            raw_steps.append({"title": f"Langkah {len(raw_steps)+1}", "desc": "Cek pola kata pada kalimat.", "sample": "Uji bentuk baku"})
        steps: list[dict[str, Any]] = []
        for idx, st in enumerate(raw_steps):
            sid = f"{actor_id}-step-{idx + 1}"
            num = compact_text(str(st.get("num") or f"0{idx + 1}"), 8)[0]
            title = compact_text(str(st.get("title") or f"Langkah {idx + 1}"), 36)[0]
            desc = compact_text(str(st.get("desc") or title), int(limits.get("desc_chars", 96)))[0]
            sample = compact_text(str(st.get("sample") or desc), int(limits.get("sample_chars", 52)))[0]
            steps.append({"id": sid, "num": num, "title": title, "desc": desc, "sample": sample, "tone": str(st.get("tone") or ("correct" if idx == len(raw_steps) - 1 else "accent"))})
            valid_refs.update({sid, f"{sid}-num", f"{sid}-title", f"{sid}-desc", f"{sid}-sample"})
            instantiated_text_refs.extend([f"{sid}-num", f"{sid}-title", f"{sid}-desc", f"{sid}-sample"])
        p["steps"] = steps
        p["layout_direction"] = str(p.get("layout_direction") or ("grid" if len(steps) == 4 else "vertical"))

    elif primitive == "quiz_live_board":
        p["title"] = compact_text(str(p.get("title") or "Titik Uji Kuis"), 56)[0]
        p["kicker"] = compact_text(str(p.get("kicker") or "ANALISIS KILAT"), 28)[0]
        _reg_text(f"{actor_id}-kicker")
        qmeta = vc.get("babak_4_quiz") or {}
        prem_b = next((b for b in script_data.get("blocks") or [] if b.get("role") == "quiz_premise"), {})
        rev_b = next((b for b in script_data.get("blocks") or [] if b.get("role") == "quiz_reveal"), {})
        options = dict(qmeta.get("options") or {str(it["key"]).upper(): str(it["sentence"]) for it in (prem_b.get("stage_payload") or {}).get("items") or [] if it.get("key") and it.get("sentence")})
        variant = QUIZ_VARIANT_MAP.get(str(row.get("quiz_format") or script_data.get("quiz_format") or qmeta.get("format") or "VERBAL_2OPT").strip().upper(), "2opt")
        correct = str(qmeta.get("correct") or p.get("correct") or "A").strip().upper()
        question = str(qmeta.get("question") or p.get("question") or (prem_b.get("stage_payload") or {}).get("headline") or "Pilih jawaban paling tepat!")
        p["variant"] = variant
        p["correct"] = correct
        p["hide_premise"] = True
        p["phase_badge"] = "BABAK 4 • KUIS KILAT"
        p["question"] = question
        p["options"] = options
        p["answer_sub"] = compact_text(str(p.get("answer_sub") or rev_b.get("text") or ""), 130)[0]

        raw_rows = list(p.get("rows") or p.get("checkpoints") or [])[:4]
        if len(raw_rows) < 2:
            pts = list(dict.fromkeys(str(x) for it in (prem_b.get("stage_payload") or {}).get("items") or [] for x in (it.get("fixes") or it.get("defects") or []) if x))
            raw_rows = [{"text": pt, "status": f"Titik {i+1}"} for i, pt in enumerate(pts[:3])]
            while len(raw_rows) < 2:
                raw_rows.append({"text": f"Opsi {chr(65 + len(raw_rows))}", "status": "Uji"})
        rows_out: list[dict[str, Any]] = []
        for idx, r in enumerate(raw_rows):
            rid = f"{actor_id}-row-{idx + 1}"
            txt = compact_text(str(r.get("text") or r.get("title") or f"Titik {idx + 1}"), 54)[0]
            st = _normalize_quiz_status_icon(r.get("status") or r.get("sub") or "•")
            rows_out.append({"id": rid, "text": txt, "status": st})
            valid_refs.update({rid, f"{rid}-text", f"{rid}-status"})
            instantiated_text_refs.append(f"{rid}-text")
        p["rows"] = rows_out

    elif primitive == "anchor_recap_board":
        p["brand_text"] = str(p.get("brand_text") or "skolace.my.id")
        p["subtitle"] = compact_text(str(p.get("subtitle") or f"{row.get('subtes', '')} • {judul}".strip(" •")), 44)[0]
        p["closing"] = compact_text(str(p.get("closing") or "Kuasai polanya, amankan skor UTBK!"), 80)[0]
        p["replay_label"] = str(p.get("replay_label") or "↻ Ulangi Materi")
        if not p.get("prop_variant"):
            p["prop_variant"] = ANCHOR_VARIANTS[_det_score_hash(f"{script_data.get('episode_id','')}::anc") % len(ANCHOR_VARIANTS)]
        raw_rules = list(p.get("rules") or [])[:4]
        while len(raw_rules) < 2:
            anc_txt = str((vc.get("babak_4_quiz") or {}).get("anchor_text") or judul)
            raw_rules.append({"text": anc_txt})
        rules_out: list[dict[str, Any]] = []
        for idx, r in enumerate(raw_rules):
            rid = f"{actor_id}-rule-{idx + 1}"
            txt = compact_text(str(r.get("text") or r.get("title") or judul), 96)[0]
            rules_out.append({"id": rid, "num": str(r.get("num") or idx + 1), "text": txt, "tone": str(r.get("tone") or ("correct" if idx % 2 == 0 else "accent"))})
            valid_refs.update({rid, f"{rid}-num", f"{rid}-text"})
            instantiated_text_refs.append(f"{rid}-text")
        p["rules"] = rules_out
        valid_refs.update({f"{actor_id}-closing", "anchorRules", "anchorRuleTexts", "end-replay-btn"})
        _reg_text(f"{actor_id}-closing")

    return p, valid_refs, instantiated_text_refs


def _build_generic_living_canvas_stages(
    episode_id: str,
    row: dict[str, str],
    script_data: dict[str, Any],
    timeline: dict[str, Any],
) -> list[dict[str, Any]]:
    """Data-driven fallback building 10 dynamic Living Canvas stages across all 8 primitives."""
    blocks = list(script_data.get("blocks") or [])
    by_ch: dict[int, list[dict[str, Any]]] = {1: [], 2: [], 3: [], 4: []}
    for b in blocks:
        m = re.match(r"^b(\d+)_", str(b.get("id") or ""))
        by_ch.setdefault(int(b.get("babak") or (m.group(1) if m else 1)), []).append(b)
    vc = dict(script_data.get("visual_cues") or {})
    judul = str(row.get("judul_episode") or script_data.get("judul_episode") or episode_id).strip()
    stages: list[dict[str, Any]] = []

    # 1. live_hook_board (b1_hook)
    hook_b = next((b for b in by_ch[1] if b.get("role") == "hook"), by_ch[1][0])
    h_pl = hook_b.get("stage_payload") or {}
    hook_cards: list[dict[str, Any]] = []
    if isinstance(h_pl.get("items"), list) and h_pl["items"]:
        for i, it in enumerate(h_pl["items"][:5]):
            hook_cards.append({
                "tag": str(it.get("pill") or it.get("action_type") or f"Pola {i+1}"),
                "wrong": str(it.get("wrong") or ""),
                "right": str(it.get("right") or ""),
                "note": str(it.get("pill") or "Perhatikan kaidah bakunya"),
                "tone": "danger" if i % 2 == 0 else "accent",
            })
    elif isinstance(h_pl.get("morph_parts"), list) and h_pl["morph_parts"]:
        for i, mp in enumerate(h_pl["morph_parts"][:5]):
            stem = f"{mp.get('affix_mid','')}{mp.get('stem_head','')}{mp.get('trigger_vowel','')}{mp.get('stem_tail','')}".strip()
            hook_cards.append({
                "tag": str(mp.get("pill") or f"Pola {i+1}"),
                "wrong": f"{mp.get('prefix','')} + {stem}".strip(" +"),
                "right": str(mp.get("result") or ""),
                "note": str(mp.get("pill") or "Pola pembentukan kata"),
                "tone": "danger" if "melt" in str(mp.get("mode") or "") else "accent",
            })
    else:
        for i, pt in enumerate(list(vc.get("babak_1_points") or [])[:4]):
            hook_cards.append({"tag": f"Pola {i+1}", "wrong": "Pola Umum", "right": str(pt), "note": str(pt), "tone": "accent"})

    stages.append({
        "id": "stage-01-hook",
        "primitive": "live_hook_board",
        "block_ids": [str(hook_b["id"])],
        "badge": "BABAK 1 • PEMBUKA",
        "params": {
            "id": "hook",
            "title": str(h_pl.get("headline") or vc.get("babak_1_title") or judul),
            "badge": str((hook_b.get("visual_hint") or {}).get("caption") or "PEMICU"),
            "badge_tone": "danger",
            "cards": hook_cards,
            "takeaway": _split_sentences(str(hook_b.get("text") or ""))[-1] if hook_b.get("text") else judul,
        },
    })

    # 2. pillar_overview_board (b1_sub1)
    ch1_sub = [b for b in by_ch[1] if b.get("role") == "subconcept"] or by_ch[1][1:2]
    ch1_end = next((b for b in by_ch[1] if b.get("role") == "chapter_end"), None)
    p1_b = ch1_sub[0]
    p1_pl = p1_b.get("stage_payload") or {}
    raw_pil = list(p1_pl.get("items") or [])
    if len(raw_pil) < 2:
        raw_pil = [{"label": f"Pilar {i+1}", "rule": str(pt), "example": str(pt)} for i, pt in enumerate(vc.get("babak_1_points") or [])]
    pillars_data = [
        {
            "badge": f"Pilar {i+1}",
            "title": str(it.get("label") or f"Pilar {i+1}"),
            "rule": str(it.get("rule") or it.get("label") or ""),
            "example": str(it.get("example") or it.get("rule") or ""),
            "tone": "correct" if i % 2 else "accent",
        }
        for i, it in enumerate(raw_pil[:6])
    ]
    stages.append({
        "id": "stage-02-pillars",
        "primitive": "pillar_overview_board",
        "block_ids": [str(p1_b["id"])],
        "badge": "BABAK 1 • PETA KONSEP",
        "params": {
            "id": "pillars",
            "title": str(p1_pl.get("headline") or vc.get("babak_1_title") or "Peta Konsep"),
            "subtitle": str((p1_b.get("visual_hint") or {}).get("caption") or ""),
            "pillars": pillars_data,
        },
    })

    # 3 & 4. concept_deep_dive stages for remaining Babak 1 blocks
    rem_b1 = ch1_sub[1:] + ([ch1_end] if ch1_end else [])
    if not rem_b1:
        rem_b1 = [p1_b]
    deep_groups: list[list[dict[str, Any]]] = []
    if len(rem_b1) >= 2:
        deep_groups.append([rem_b1[0]])
        deep_groups.append(rem_b1[1:])
    else:
        deep_groups.append(rem_b1)

    for g_idx, grp in enumerate(deep_groups):
        g_bids = [str(b["id"]) for b in grp]
        g_main = grp[0]
        g_pl = g_main.get("stage_payload") or {}
        ex_list: list[dict[str, Any]] = []
        for b in grp:
            bpl = b.get("stage_payload") or {}
            if isinstance(bpl.get("morph_parts"), list) and bpl["morph_parts"]:
                for mp in bpl["morph_parts"]:
                    stem = f"{mp.get('affix_mid','')}{mp.get('stem_head','')}{mp.get('trigger_vowel','')}{mp.get('stem_tail','')}".strip()
                    ex_list.append({
                        "mode": "pair",
                        "wrong": f"{mp.get('prefix','')} + {stem}".strip(" +"),
                        "right": str(mp.get("result") or ""),
                        "reason": str(mp.get("pill") or ""),
                    })
            elif isinstance(bpl.get("items"), list) and bpl["items"]:
                for it in bpl["items"]:
                    ex_txt = str(it.get("example") or it.get("rule") or "")
                    if "→" in ex_txt:
                        left, right = [s.strip() for s in ex_txt.split("→", 1)]
                        ex_list.append({"mode": "pair", "wrong": left, "right": right, "reason": str(it.get("label") or it.get("rule") or "")})
                    else:
                        ex_list.append({"mode": "sentence", "text": f"{it.get('label','')}: {ex_txt or it.get('rule','')}".strip(": "), "reason": str(it.get("rule") or "")})
            if len(ex_list) < 2:
                for s in _split_sentences(str(b.get("text") or ""))[:2]:
                    ex_list.append({"mode": "sentence", "text": s, "reason": str((b.get("visual_hint") or {}).get("caption") or "Kaidah inti")})

        sents_g = _split_sentences(" ".join(str(b.get("text") or "") for b in grp))
        stages.append({
            "id": f"stage-0{3 + g_idx}-deep-{g_idx + 1}",
            "primitive": "concept_deep_dive",
            "block_ids": g_bids,
            "badge": f"BABAK 1 • PENDALAMAN {g_idx + 1}",
            "params": {
                "id": f"deep{g_idx + 1}",
                "kicker": str((g_main.get("visual_hint") or {}).get("caption") or f"PENDALAMAN {g_idx + 1}"),
                "title": str(g_pl.get("headline") or (g_main.get("visual_hint") or {}).get("caption") or "Pendalaman Kaidah"),
                "rule": sents_g[0] if sents_g else str(g_main.get("text") or ""),
                "examples": ex_list[:5],
                "callout": str((grp[-1].get("stage_payload") or {}).get("table_bridge_hint") or sents_g[-1] if sents_g else ""),
            },
        })

    # 5. sentence_surgery_board (Babak 2)
    b2_blks = by_ch[2]
    b2_setup = next((b for b in b2_blks if b.get("role") == "setup"), b2_blks[0])
    b2_steps = [b for b in b2_blks if b.get("role") == "step"]
    b2_pl = b2_setup.get("stage_payload") or {}
    surg_tokens: list[dict[str, Any]] = []
    step_by_target: dict[str, dict[str, Any]] = {}
    for sb in b2_steps:
        la = (sb.get("stage_payload") or {}).get("letter_action") or {}
        if la.get("target"):
            step_by_target[str(la["target"])] = la
    for it in list(b2_pl.get("items") or []):
        txt = str(it.get("text") or "").strip()
        if it.get("id") and it.get("wrong"):
            did = str(it["id"])
            la = step_by_target.get(did, {})
            surg_tokens.append({
                "defect_id": did,
                "text": str(it["wrong"]),
                "wrong": str(it["wrong"]),
                "good": str(it.get("right") or txt),
                "bad_part": str(it.get("bad_part") or ""),
                "good_part": str(it.get("good_part") or ""),
                "reason": str(la.get("pill") or it.get("pill") or "Koreksi baku"),
            })
        else:
            for w in txt.split():
                surg_tokens.append({"text": w})

    stages.append({
        "id": f"stage-{len(stages)+1:02d}-surgery",
        "primitive": "sentence_surgery_board",
        "block_ids": [str(b["id"]) for b in b2_blks],
        "badge": "BABAK 2 • BEDAH KALIMAT",
        "params": {
            "id": "surg",
            "title": str(b2_pl.get("headline") or vc.get("babak_2_title") or "Bedah Kalimat"),
            "instruction": str((b2_setup.get("visual_hint") or {}).get("caption") or "Koreksi kata demi kata"),
            "tokens": surg_tokens,
        },
    })

    # 6+. contrast_duel_board (1 stage per wrong/right pair in Babak 3)
    b3_blks = by_ch[3]
    wrongs = [b for b in b3_blks if b.get("role") == "wrong_example"]
    rights = [b for b in b3_blks if b.get("role") == "right_example"]
    b3_end = next((b for b in b3_blks if b.get("role") == "chapter_end"), None)

    for idx, wb in enumerate(wrongs):
        rb = rights[idx] if idx < len(rights) else None
        wpl = wb.get("stage_payload") or {}
        dps = list(wpl.get("diff_pairs") or [])
        bids = [str(wb["id"])] + ([str(rb["id"])] if rb else [])
        if idx == len(wrongs) - 1 and b3_end and len(wrongs) == 0:
            bids.append(str(b3_end["id"]))
        stages.append({
            "id": f"stage-{len(stages)+1:02d}-duel-{idx+1}",
            "primitive": "contrast_duel_board",
            "block_ids": bids,
            "badge": f"BABAK 3 • DUEL KONTRAS {idx + 1}",
            "params": {
                "id": f"duel{idx + 1}",
                "kicker": str((wb.get("visual_hint") or {}).get("caption") or f"JEBAKAN {idx + 1}"),
                "title": str(wpl.get("headline") or vc.get("babak_3_title") or "Radar Jebakan"),
                "wrong_label": str((wb.get("visual_hint") or {}).get("caption") or "BENTUK KELIRU ❌"),
                "wrong_sentence": str(wpl.get("wrong_sentence") or vc.get("babak_3_wrong") or ""),
                "wrong_keys": [str(d.get("wrong") or "") for d in dps if d.get("wrong")],
                "bridge_note": str(((rb or {}).get("visual_hint") or {}).get("caption") or "Perhatikan huruf & struktur pembeda"),
                "right_label": str(((rb or {}).get("visual_hint") or {}).get("caption") or "BENTUK BAKU ✅"),
                "right_sentence": str(wpl.get("right_sentence") or vc.get("babak_3_right") or ""),
                "right_keys": [str(d.get("right") or "") for d in dps if d.get("right")],
                "reason": " • ".join(f"{d.get('wrong','')} → {d.get('right','')} ({d.get('reason','')})" for d in dps[:2]) or "Cek pola baku.",
            },
        })

    # Strategy steps board (b3_end)
    if b3_end:
        e_pl = b3_end.get("stage_payload") or {}
        raw_note = str(e_pl.get("rule_note") or b3_end.get("text") or "")
        clauses = [c.strip() for c in re.split(r"[.,;—–]+|\bdan\b|\blalu\b", str(b3_end.get("text") or "")) if len(c.strip()) >= 8]
        if len(clauses) < 2 and raw_note:
            clauses = [c.strip() for c in re.split(r"[.,;—–&-]+", raw_note) if len(c.strip()) >= 6]
        step_items: list[dict[str, Any]] = []
        for si, cl in enumerate(clauses[:3]):
            step_items.append({
                "num": f"0{si + 1}",
                "title": compact_text(cl, 32)[0],
                "desc": cl,
                "sample": str(vc.get("babak_2_steps", [""])[si] if si < len(vc.get("babak_2_steps") or []) else raw_note),
                "tone": "correct" if si == len(clauses[:3]) - 1 else "accent",
            })
        while len(step_items) < 2:
            step_items.append({
                "num": f"0{len(step_items) + 1}",
                "title": "Verifikasi Kaidah",
                "desc": raw_note or "Pastikan pola kata sesuai EYD V.",
                "sample": str((vc.get("babak_2_steps") or ["Cek bentuk dasar"])[0]),
                "tone": "correct",
            })
        stages.append({
            "id": f"stage-{len(stages)+1:02d}-steps",
            "primitive": "strategy_steps_board",
            "block_ids": [str(b3_end["id"])],
            "badge": "BABAK 3 • STRATEGI CEPAT",
            "params": {
                "id": "steps",
                "title": str((b3_end.get("visual_hint") or {}).get("caption") or "Strategi Cepat Anti-Jebakan"),
                "subtitle": raw_note,
                "steps": step_items,
            },
        })

    # Quiz live board (b4_premise, b4_cue, b4_reveal)
    b4_blks = by_ch[4]
    prem_b = next((b for b in b4_blks if b.get("role") == "quiz_premise"), b4_blks[0])
    cue_b = next((b for b in b4_blks if b.get("role") == "quiz_pause_cue"), prem_b)
    rev_b = next((b for b in b4_blks if b.get("role") == "quiz_reveal"), cue_b)
    anc_b = next((b for b in b4_blks if b.get("role") == "memory_anchor"), b4_blks[-1])

    pts = list(dict.fromkeys(str(x) for it in (prem_b.get("stage_payload") or {}).get("items") or [] for x in (it.get("fixes") or it.get("defects") or []) if x))
    q_rows = [{"text": pt, "status": "Uji Kaidah"} for pt in pts[:4]]
    if len(q_rows) < 2:
        qmeta = vc.get("babak_4_quiz") or {}
        q_rows = [{"text": f"Opsi {k}: {str(v)[:40]}", "status": "Analisis"} for k, v in list((qmeta.get("options") or {}).items())[:3]]

    stages.append({
        "id": f"stage-{len(stages)+1:02d}-quiz",
        "primitive": "quiz_live_board",
        "block_ids": list(dict.fromkeys([str(prem_b["id"]), str(cue_b["id"]), str(rev_b["id"])])),
        "badge": "BABAK 4 • KUIS KILAT",
        "params": {
            "id": "quiz-live",
            "kicker": "BEDAH OPSI KUIS",
            "title": str((prem_b.get("stage_payload") or {}).get("headline") or "Kuis Kilat UTBK"),
            "rows": q_rows,
        },
    })

    # Anchor recap board (b4_anchor)
    qmeta = vc.get("babak_4_quiz") or {}
    raw_anc = str(qmeta.get("anchor_text") or anc_b.get("text") or judul)
    r_parts = [p.strip() for p in re.split(r"[,;.]|\bsedangkan\b|\bdan\b", raw_anc) if len(p.strip()) >= 5] or [raw_anc, judul]
    stages.append({
        "id": f"stage-{len(stages)+1:02d}-anchor",
        "primitive": "anchor_recap_board",
        "block_ids": [str(anc_b["id"])],
        "badge": "RANGKUMAN AKHIR",
        "params": {
            "id": "anchor",
            "title": str((anc_b.get("stage_payload") or {}).get("headline") or "Jangkar Memori"),
            "rules": [{"num": str(i + 1), "text": rp, "tone": "correct" if i % 2 == 0 else "accent"} for i, rp in enumerate(r_parts[:4])],
            "closing": "Kuasai polanya, taklukkan soal UTBK!",
        },
    })

    return stages


def _compile_stage_cues(
    st_spec: dict[str, Any],
    params: dict[str, Any],
    valid_refs: set[str],
    instantiated_text_refs: list[str],
    svg_parts: list[str],
    blocks_by_id: dict[str, dict[str, Any]],
    words_map: dict[str, list[dict[str, Any]]],
    timeline: dict[str, Any],
    script_data: dict[str, Any],
) -> list[dict[str, Any]]:
    """Compile explicit beats + write-as-spoken completeness + 0-SVG-spam cues for 1 stage."""
    primitive = str(st_spec["primitive"])
    aid = str(params["id"])
    block_ids = [str(b) for b in st_spec.get("block_ids") or [] if str(b) in blocks_by_id]
    if not block_ids:
        return []
    first_bid = block_ids[0]
    first_words = words_map.get(first_bid) or []
    first_babak = int((blocks_by_id.get(first_bid) or {}).get("babak") or 1)

    cues: list[dict[str, Any]] = []
    written_refs: set[str] = set()
    marked_quiz_rows: set[str] = set()
    used_surgery_defects: set[str] = set()
    svg_draw_done = False
    svg_spot_count = 0
    cue_seq = 0

    def _emit_write_or_focus(
        bid: str,
        babak: int,
        anc: Any,
        tgt: str,
        *,
        end_anc: Any = None,
        hl_on_write: bool = False,
        tone: str = "accent",
        dim_siblings: bool | None = None,
        duration: float | None = None,
    ) -> None:
        if _CONTAINER_TARGET_RE.search(tgt):
            if (re.search(r"-card-\d+$", tgt) or re.search(r"-ex-\d+$", tgt)) and f"{tgt}-wrong" in valid_refs and f"{tgt}-right" in valid_refs:
                if f"{tgt}-wrong" not in written_refs and f"{tgt}-right" not in written_refs:
                    cues.append(_cue(_next_cid("wt"), bid, babak, "wordTransform", anc, target=tgt, end_anchor=end_anc))
                    written_refs.update({f"{tgt}-wrong", f"{tgt}-right", f"{tgt}-note", f"{tgt}-reason"})
                    return
            if (re.search(r"-ex-\d+$", tgt) or re.search(r"-row-\d+$", tgt)) and f"{tgt}-text" in valid_refs:
                leaf_tgt = f"{tgt}-text"
                if leaf_tgt not in written_refs:
                    written_refs.add(leaf_tgt)
                    cues.append(_cue(
                        _next_cid("wr"), bid, babak, "writeText", anc,
                        target=leaf_tgt, highlightOnWrite=hl_on_write, tone=tone,
                        dimSiblings=True if dim_siblings else None, duration=duration, end_anchor=end_anc,
                    ))
                    return
            cues.append(_cue(
                _next_cid("hl"), bid, babak, "focusItem", anc,
                target=tgt, tone=tone, dimSiblings=True, end_anchor=end_anc,
            ))
            return

        if tgt in written_refs:
            cues.append(_cue(
                _next_cid("hl"), bid, babak, "focusItem", anc,
                target=tgt, tone=tone, dimSiblings=True if dim_siblings else False, end_anchor=end_anc,
            ))
            return

        written_refs.add(tgt)
        cues.append(_cue(
            _next_cid("wr"), bid, babak, "writeText", anc,
            target=tgt, highlightOnWrite=hl_on_write, tone=tone,
            dimSiblings=True if dim_siblings else None, duration=duration, end_anchor=end_anc,
        ))

    def _next_cid(tag: str) -> str:
        nonlocal cue_seq
        cue_seq += 1
        return f"c-{aid}-{tag}-{cue_seq}"

    def _resolve_target(raw_tgt: str) -> str | None:
        t = str(raw_tgt or "").strip()
        if not t:
            return None
        if t == f"{st_spec['id']}:title" and f"{aid}-title" in valid_refs:
            return f"{aid}-title"
        if t.startswith(f"{aid}:"):
            part = t.split(":", 1)[1]
            cand = f"{aid}-svg:{part}"
            if part in svg_parts:
                return cand
        if t.startswith(f"{aid}-svg:"):
            part = t.split(":", 1)[1]
            if part in svg_parts:
                return t
            return f"{aid}-svg:{svg_parts[0]}" if svg_parts else None
        if t in valid_refs:
            return t
        return None

    # 1. Process explicit beats from AI Director (if any)
    for bc in st_spec.get("beats") or []:
        if not isinstance(bc, dict) or bc.get("synthetic") is True:
            continue
        bid = str(bc.get("block_id") or first_bid).strip()
        if bid not in blocks_by_id:
            bid = first_bid
        words = words_map.get(bid) or []
        if not words:
            continue
        babak = int((blocks_by_id.get(bid) or {}).get("babak") or first_babak)
        op = str(bc.get("op") or "").strip()
        trig = str(bc.get("trigger_phrase") or bc.get("trigger_word") or "").strip()
        anc = _match_phrase(words, bid, trig, lead=-0.11) or _phrase_at(words, bid, 0, 3, lead=-0.11)
        end_anc = _end_span_anchor(words, bid, anc, 1.5)

        if op == "drawSvgStroke":
            if svg_draw_done:
                continue
            svg_draw_done = True
            cues.append(_cue(_next_cid("svg"), bid, babak, "drawSvgStroke", anc, target=f"{aid}-svg", duration=0.65))
            continue

        if op == "svgPartSpotlight":
            if svg_spot_count >= 1 or not svg_parts:
                continue
            tgt = _resolve_target(str(bc.get("target") or f"{aid}-svg:{svg_parts[0]}"))
            if not tgt or ":" not in tgt:
                tgt = f"{aid}-svg:{svg_parts[0]}"
            svg_spot_count += 1
            cues.append(_cue(_next_cid("spot"), bid, babak, "svgPartSpotlight", anc, target=tgt, tone=bc.get("tone") or "accent", end_anchor=end_anc))
            continue

        if op == "showAnchor" and primitive == "anchor_recap_board":
            rules = params.get("rules") or []
            cues.append(_cue(
                _next_cid("anchor"), bid, babak, "showAnchor", anc,
                targets=[r["id"] for r in rules],
                prop_target=f"{aid}-svg",
                replay_target="end-replay-btn",
                end_anchor=_phrase_at(words, bid, max(0, len(words) - 3), 3),
            ))
            for r in rules:
                written_refs.add(f"{r['id']}-text")
            continue

        if op == "charSurgery" and primitive == "sentence_surgery_board":
            raw_t = str(bc.get("target") or "")
            did = str(bc.get("defect_id") or "")
            tok_match = None
            for idx_t, tk in enumerate(t for t in (params.get("tokens") or []) if t.get("defect_id")):
                if tk.get("id") == raw_t or tk.get("defect_id") == did or raw_t == f"surg-{tk.get('defect_id')}":
                    tok_match = (idx_t + 1, tk)
                    break
            if tok_match and str(tok_match[1]["defect_id"]) not in used_surgery_defects:
                d_idx, tk = tok_match
                used_surgery_defects.add(str(tk["defect_id"]))
                tid = tk["id"]
                sid = f"{aid}-summary-{d_idx}"
                cues.append(_cue(
                    _next_cid("surg"), bid, babak, "charSurgery", anc,
                    target=tid, defect_id=tk["defect_id"],
                    reason_target=f"{tid}-reason" if f"{tid}-reason" in valid_refs else None,
                    summary_target=sid if sid in valid_refs else None,
                    strike_delay=0.25, end_anchor=end_anc,
                ))
                written_refs.add(f"{tid}-reason")
            continue

        if op == "wordTransform":
            tgt = _resolve_target(str(bc.get("target") or ""))
            if tgt and (re.search(r"-card-\d+$", tgt) or re.search(r"-ex-\d+$", tgt)):
                if f"{tgt}-wrong" in valid_refs and f"{tgt}-right" in valid_refs:
                    cues.append(_cue(_next_cid("wt"), bid, babak, "wordTransform", anc, target=tgt, end_anchor=end_anc))
                    written_refs.update({f"{tgt}-wrong", f"{tgt}-right", f"{tgt}-note", f"{tgt}-reason"})
                    continue
            op = "writeText"

        tgt = _resolve_target(str(bc.get("target") or ""))
        if not tgt:
            continue

        if op == "writeWordSequence":
            phrase_txt = ""
            seq_items = None
            if tgt == f"{aid}-sentence" and primitive == "sentence_surgery_board":
                if tgt in written_refs:
                    cues.append(_cue(_next_cid("hl"), bid, babak, "focusItem", anc, target=tgt, tone="accent", dimSiblings=False, end_anchor=end_anc))
                    continue
                phrase_txt = " ".join(str(t.get("text") or "") for t in (params.get("tokens") or []) if t.get("text"))
                marks = [str(t.get("wrong") or "") for t in (params.get("tokens") or []) if t.get("defect_id") and t.get("wrong")]
                if phrase_txt and _find_word_span_v10(words, phrase_txt, 1) is not None:
                    cues.append(_cue(
                        _next_cid("seq"), bid, babak, "writeWordSequence", anc,
                        target=tgt, phrase=phrase_txt, mark_words=marks,
                        end_anchor=_end_span_for_phrase(words, bid, phrase_txt) or _phrase_at(words, bid, max(0, len(words) - 2), 2),
                    ))
                    written_refs.add(tgt)
                else:
                    cues.append(_cue(_next_cid("wr"), bid, babak, "writeWordSequence", anc, target=tgt, phrase=phrase_txt or None, mark_words=marks, end_anchor=end_anc))
                    written_refs.add(tgt)
                continue

            if primitive == "contrast_duel_board" and tgt in (f"{aid}-wrong-sent", f"{aid}-right-sent"):
                if tgt in written_refs:
                    cues.append(_cue(_next_cid("hl"), bid, babak, "focusItem", anc, target=tgt, tone="danger" if tgt.endswith("-wrong-sent") else "correct", dimSiblings=False, end_anchor=end_anc))
                    continue
                is_wrong = tgt.endswith("-wrong-sent")
                phrase_txt = str(params.get("wrong_sentence" if is_wrong else "right_sentence") or "")
                keys = list(params.get("wrong_keys" if is_wrong else "right_keys") or [])
                if phrase_txt and _find_word_span_v10(words, phrase_txt, 1) is not None:
                    seq_items = _build_word_seq_items(phrase_txt, keys, f"{aid}-{'wrong' if is_wrong else 'right'}-key", "danger" if is_wrong else "correct")
                    cues.append(_cue(
                        _next_cid("seq"), bid, babak, "writeWordSequence", anc,
                        target=tgt, phrase=phrase_txt, items=seq_items,
                        end_anchor=_end_span_for_phrase(words, bid, phrase_txt) or _phrase_at(words, bid, max(0, len(words) - 2), 2),
                    ))
                    written_refs.add(tgt)
                    continue
                op = "writeText"
            else:
                op = "writeText"

        if op == "writeText":
            _emit_write_or_focus(
                bid, babak, anc, tgt,
                end_anc=end_anc,
                hl_on_write=bool(bc.get("highlightOnWrite", False)),
                tone=bc.get("tone") or "accent",
                dim_siblings=True if bc.get("dimSiblings") else None,
            )
        elif op in ("vocalHighlight", "focusItem", "focusSlot", "dimSiblings"):
            eff_op = "focusItem" if op == "focusSlot" else op
            cues.append(_cue(
                _next_cid("hl"), bid, babak, eff_op, anc,
                target=tgt, tone=bc.get("tone") or "accent",
                dimSiblings=True if bc.get("dimSiblings", True) else False,
                end_anchor=end_anc,
            ))
        elif op == "markRowStatus" and primitive == "quiz_live_board":
            st_val = str(bc.get("status") or "correct").lower()
            if tgt not in marked_quiz_rows:
                marked_quiz_rows.add(tgt)
                cues.append(_cue(
                    _next_cid("row"), bid, babak, "markRowStatus", anc,
                    target=tgt, status=st_val,
                    badge_text=_normalize_quiz_status_icon(bc.get("badge_text") or st_val),
                    dim_siblings=True, end_anchor=end_anc,
                ))
        elif op == "strikethrough":
            cues.append(_cue(_next_cid("str"), bid, babak, "strikethrough", anc, target=tgt))

    # 2. Ensure 1 drawSvgStroke on stage open
    if not svg_draw_done:
        cues.append(_cue(_next_cid("svg"), first_bid, first_babak, "drawSvgStroke", _phrase_at(first_words, first_bid, 0, 3), target=f"{aid}-svg", duration=0.65))

    # 3. Ensure primitive-specific structural cues (surgery defects, quiz options/answer, anchor)
    if primitive == "sentence_surgery_board":
        sent_ref = f"{aid}-sentence"
        if sent_ref not in written_refs:
            s_phrase = " ".join(str(t.get("text") or "") for t in (params.get("tokens") or []) if t.get("text"))
            marks = [str(t.get("wrong") or "") for t in (params.get("tokens") or []) if t.get("defect_id") and t.get("wrong")]
            s_bid, s_anc = _best_anchor_for_text(s_phrase, block_ids[:1], words_map, 0.25)
            s_words = words_map.get(s_bid) or []
            cues.append(_cue(
                _next_cid("seq"), s_bid, int((blocks_by_id.get(s_bid) or {}).get("babak") or 2),
                "writeWordSequence", s_anc, target=sent_ref, phrase=s_phrase, mark_words=marks,
                end_anchor=_end_span_for_phrase(s_words, s_bid, s_phrase) or _phrase_at(s_words, s_bid, max(0, len(s_words) - 2), 2),
            ))
            written_refs.add(sent_ref)
        defect_tokens = [(idx + 1, tk) for idx, tk in enumerate(t for t in (params.get("tokens") or []) if t.get("defect_id"))]
        step_bids = [b for b in block_ids if (blocks_by_id.get(b) or {}).get("role") == "step"] or block_ids
        for d_idx, tk in defect_tokens:
            did = str(tk["defect_id"])
            if did in used_surgery_defects:
                continue
            used_surgery_defects.add(did)
            s_bid = step_bids[min(d_idx - 1, len(step_bids) - 1)]
            s_words = words_map.get(s_bid) or []
            anc = _match_phrase(s_words, s_bid, str(tk.get("wrong") or "")) or _phrase_at(s_words, s_bid, 0, 3)
            fix_anc = _match_phrase(s_words, s_bid, str(tk.get("good") or "")) or _end_span_anchor(s_words, s_bid, anc, 1.8)
            tid = tk["id"]
            sid = f"{aid}-summary-{d_idx}"
            cues.append(_cue(
                _next_cid("surg"), s_bid, int((blocks_by_id.get(s_bid) or {}).get("babak") or 2),
                "charSurgery", anc, target=tid, defect_id=did,
                reason_target=f"{tid}-reason" if f"{tid}-reason" in valid_refs else None,
                summary_target=sid if sid in valid_refs else None,
                strike_delay=0.25, end_anchor=fix_anc,
            ))
            written_refs.add(f"{tid}-reason")
        end_bid = next((b for b in reversed(block_ids) if (blocks_by_id.get(b) or {}).get("role") == "chapter_end"), None)
        if end_bid and words_map.get(end_bid):
            ew = words_map[end_bid]
            cues.append(_cue(_next_cid("clean"), end_bid, int((blocks_by_id.get(end_bid) or {}).get("babak") or 2), "charSurgery", _phrase_at(ew, end_bid, 0, 3), clean=True))

    if primitive == "quiz_live_board":
        prem_bid = next((b for b in block_ids if (blocks_by_id.get(b) or {}).get("role") == "quiz_premise"), first_bid)
        cue_bid = next((b for b in block_ids if (blocks_by_id.get(b) or {}).get("role") == "quiz_pause_cue"), prem_bid)
        rev_bid = next((b for b in block_ids if (blocks_by_id.get(b) or {}).get("role") == "quiz_reveal"), cue_bid)
        p_words = words_map.get(prem_bid) or []
        c_words = words_map.get(cue_bid) or []
        r_words = words_map.get(rev_bid) or []
        options = params.get("options") or {}
        for o_idx, opt_k in enumerate(options.keys()):
            o_anc = _match_phrase(p_words, prem_bid, f"Opsi {opt_k}") or _phrase_at(p_words, prem_bid, int(len(p_words) * min(0.85, 0.35 + 0.25 * o_idx)), 3)
            cues.append(_cue(_next_cid("qopt"), prem_bid, 4, "revealQuizOption", o_anc, option=str(opt_k).upper(), show_wait_bar=(o_idx == len(options) - 1)))
        if c_words and not any(c.get("block_id") == cue_bid and c.get("op") in V10_TEXT_CONTENT_OPS for c in cues):
            cues.append(_cue(_next_cid("qcue"), cue_bid, 4, "focusItem", _phrase_at(c_words, cue_bid, 0, 4), target=f"{aid}-row-1", tone="accent", dimSiblings=False, end_anchor=_phrase_at(c_words, cue_bid, max(0, len(c_words) - 2), 2)))
        cues.append(_cue(_next_cid("qrev"), rev_bid, 4, "revealQuizAnswer", {"quiz_pause": "answer_start"}, end_anchor={"block": rev_bid, "edge": "end", "offset": 0.15}))
        for r_idx, row_item in enumerate(params.get("rows") or []):
            rid = row_item["id"]
            if rid in marked_quiz_rows:
                continue
            marked_quiz_rows.add(rid)
            r_anc = _best_anchor_for_text(row_item["text"], [rev_bid], words_map, (r_idx + 0.2) / max(1, len(params["rows"])))[1]
            cues.append(_cue(_next_cid("qm"), rev_bid, 4, "markRowStatus", r_anc, target=rid, status="correct", badge_text="✓", dim_siblings=True, end_anchor=_end_span_anchor(r_words, rev_bid, r_anc, 1.5)))

    if primitive == "anchor_recap_board":
        rules = params.get("rules") or []
        if not any(c.get("op") == "showAnchor" for c in cues):
            cues.append(_cue(
                _next_cid("anchor"), first_bid, 4, "showAnchor", _phrase_at(first_words, first_bid, 0, 4),
                targets=[r["id"] for r in rules], prop_target=f"{aid}-svg", replay_target="end-replay-btn",
                end_anchor=_phrase_at(first_words, first_bid, max(0, len(first_words) - 3), 3),
            ))
        for r in rules:
            written_refs.add(f"{r['id']}-text")

    # 4. Write-as-Spoken Completeness: ensure EVERY instantiated text element gets a write cue
    text_lookup = _build_ref_text_lookup(params, aid)
    total_refs = max(1, len(instantiated_text_refs))
    for r_idx, ref_id in enumerate(instantiated_text_refs):
        if ref_id in written_refs:
            continue
        txt = text_lookup.get(ref_id, "")
        frac = 0.02 if ref_id.endswith(("-title", "-kicker", "-badge", "-num")) else min(0.92, (r_idx + 0.5) / total_refs)
        m_sum = re.search(r"-summary-(\d+)-(?:fix|reason)$", ref_id) if primitive == "sentence_surgery_board" else None
        if m_sum:
            step_bids_s = [b for b in block_ids if (blocks_by_id.get(b) or {}).get("role") == "step"] or block_ids
            s_idx_num = int(m_sum.group(1))
            bid = step_bids_s[min(s_idx_num - 1, len(step_bids_s) - 1)]
            sw_list = words_map.get(bid) or []
            anc = _phrase_at(sw_list, bid, max(0, int(len(sw_list) * 0.62)), 3)
        elif ref_id.endswith(("-title", "-kicker", "-badge", "-num")):
            bid, anc = (first_bid, _phrase_at(first_words, first_bid, 0, 3))
        else:
            bid, anc = _best_anchor_for_text(txt, block_ids, words_map, frac)
        words = words_map.get(bid) or []
        babak = int((blocks_by_id.get(bid) or {}).get("babak") or first_babak)
        end_anc = _end_span_anchor(words, bid, anc, 1.4)

        if primitive == "contrast_duel_board" and ref_id in (f"{aid}-wrong-sent", f"{aid}-right-sent"):
            is_wrong = ref_id.endswith("-wrong-sent")
            keys = list(params.get("wrong_keys" if is_wrong else "right_keys") or [])
            if txt and _find_word_span_v10(words, txt, 1) is not None:
                seq_items = _build_word_seq_items(txt, keys, f"{aid}-{'wrong' if is_wrong else 'right'}-key", "danger" if is_wrong else "correct")
                cues.append(_cue(
                    _next_cid("seq"), bid, babak, "writeWordSequence", anc,
                    target=ref_id, phrase=txt, items=seq_items,
                    end_anchor=_end_span_for_phrase(words, bid, txt) or _phrase_at(words, bid, max(0, len(words) - 2), 2),
                ))
                continue

        hl_on_write = False
        tone = "danger" if ("wrong" in ref_id) else ("correct" if ("right" in ref_id or "closing" in ref_id) else "accent")
        _emit_write_or_focus(
            bid, babak, anc, ref_id,
            end_anc=end_anc,
            hl_on_write=hl_on_write,
            tone=tone,
            dim_siblings=None,
            duration=min(1.6, max(0.35, len(txt.split()) * 0.16)) if txt else 0.5,
        )

    # 5. Sentence-level vocalHighlight / focusItem for any spoken sentence in block_ids lacking a cue near its start
    focus_targets = _collect_focusable_targets(params, primitive, aid)
    for bid in block_ids:
        words = words_map.get(bid) or []
        blk = blocks_by_id.get(bid) or {}
        babak = int(blk.get("babak") or first_babak)
        sents = _split_sentences(str(blk.get("text") or ""))
        for s_idx, sent in enumerate(sents):
            s_anc = _match_phrase(words, bid, sent, lead=-0.11) or _phrase_at(words, bid, int((len(words) - 1) * (s_idx / max(1, len(sents)))), 3)
            sp_s = _resolve_cue_span({"block_id": bid, "anchor": s_anc}, timeline)
            if sp_s is None:
                continue
            already_near = any(
                (sp_c := _resolve_cue_span(c, timeline)) is not None
                and c.get("op") in V10_TEXT_CONTENT_OPS
                and abs(sp_c[0] - sp_s[0]) <= 1.25
                for c in cues
            )
            if not already_near and focus_targets:
                best_tgt = _pick_best_focus_target(sent, focus_targets, text_lookup, s_idx)
                tone = "danger" if "wrong" in best_tgt else ("correct" if "right" in best_tgt else "accent")
                cues.append(_cue(
                    _next_cid("hl"), bid, babak, "focusItem", s_anc,
                    target=best_tgt, tone=tone, dimSiblings=True,
                    end_anchor=_end_span_anchor(words, bid, s_anc, 1.7),
                ))

    return cues


def _build_ref_text_lookup(params: dict[str, Any], aid: str) -> dict[str, str]:
    out: dict[str, str] = {
        f"{aid}-title": str(params.get("title") or ""),
        f"{aid}-kicker": str(params.get("kicker") or params.get("badge") or ""),
        f"{aid}-badge": str(params.get("badge") or params.get("kicker") or ""),
        f"{aid}-subtitle": str(params.get("subtitle") or ""),
        f"{aid}-rule": str(params.get("rule") or ""),
        f"{aid}-takeaway": str(params.get("takeaway") or ""),
        f"{aid}-callout": str(params.get("callout") or ""),
        f"{aid}-instruction": str(params.get("instruction") or ""),
        f"{aid}-wrong-label": str(params.get("wrong_label") or ""),
        f"{aid}-wrong-sent": str(params.get("wrong_sentence") or ""),
        f"{aid}-bridge-note": str(params.get("bridge_note") or ""),
        f"{aid}-right-label": str(params.get("right_label") or ""),
        f"{aid}-right-sent": str(params.get("right_sentence") or ""),
        f"{aid}-reason": str(params.get("reason") or ""),
        f"{aid}-closing": str(params.get("closing") or ""),
    }
    for c in params.get("cards") or []:
        cid = c["id"]
        out.update({cid: f"{c.get('wrong','')} {c.get('right','')} {c.get('note','')}", f"{cid}-tag": str(c.get("tag") or ""), f"{cid}-wrong": str(c.get("wrong") or ""), f"{cid}-right": str(c.get("right") or ""), f"{cid}-note": str(c.get("note") or "")})
    for p in params.get("pillars") or []:
        pid = p["id"]
        out.update({pid: f"{p.get('title','')} {p.get('rule','')} {p.get('example','')}", f"{pid}-badge": str(p.get("badge") or ""), f"{pid}-title": str(p.get("title") or ""), f"{pid}-rule": str(p.get("rule") or ""), f"{pid}-example": str(p.get("example") or "")})
    for ex in params.get("examples") or []:
        eid = ex["id"]
        out.update({eid: f"{ex.get('wrong','')} {ex.get('right','')} {ex.get('text','')} {ex.get('reason','')}", f"{eid}-wrong": str(ex.get("wrong") or ""), f"{eid}-right": str(ex.get("right") or ""), f"{eid}-text": str(ex.get("text") or ""), f"{eid}-reason": str(ex.get("reason") or "")})
    for sm in params.get("summaries") or []:
        sid = sm["id"]
        out.update({sid: f"{sm.get('fix','')} {sm.get('reason','')}", f"{sid}-fix": str(sm.get("fix") or ""), f"{sid}-reason": str(sm.get("reason") or "")})
    for st in params.get("steps") or []:
        sid = st["id"]
        out.update({sid: f"{st.get('title','')} {st.get('desc','')} {st.get('sample','')}", f"{sid}-num": str(st.get("num") or ""), f"{sid}-title": str(st.get("title") or ""), f"{sid}-desc": str(st.get("desc") or ""), f"{sid}-sample": str(st.get("sample") or "")})
    for r in params.get("rows") or []:
        rid = r["id"]
        out.update({rid: f"{r.get('text','')} {r.get('status','')}", f"{rid}-text": str(r.get("text") or ""), f"{rid}-status": str(r.get("status") or "")})
    for r in params.get("rules") or []:
        rid = r["id"]
        out.update({rid: str(r.get("text") or ""), f"{rid}-text": str(r.get("text") or "")})
    return out


def _collect_focusable_targets(params: dict[str, Any], primitive: str, aid: str) -> list[str]:
    if primitive == "live_hook_board":
        return [c["id"] for c in params.get("cards") or []]
    if primitive == "pillar_overview_board":
        return [p["id"] for p in params.get("pillars") or []]
    if primitive == "concept_deep_dive":
        return [ex["id"] for ex in params.get("examples") or []]
    if primitive == "sentence_surgery_board":
        return [s["id"] for s in params.get("summaries") or []] or [f"{aid}-sentence"]
    if primitive == "contrast_duel_board":
        return [f"{aid}-wrong-panel", f"{aid}-right-panel", f"{aid}-reason"]
    if primitive == "strategy_steps_board":
        return [s["id"] for s in params.get("steps") or []]
    if primitive == "quiz_live_board":
        return [r["id"] for r in params.get("rows") or []]
    if primitive == "anchor_recap_board":
        return [r["id"] for r in params.get("rules") or []]
    return [aid]


def _pick_best_focus_target(
    text_window: str,
    focus_targets: list[str],
    text_lookup: dict[str, str],
    fallback_idx: int,
) -> str:
    w_toks = _toks(text_window)
    best_t = focus_targets[fallback_idx % len(focus_targets)]
    best_sc = 0
    for tgt in focus_targets:
        sc = len(w_toks & _toks(text_lookup.get(tgt, "")))
        if sc > best_sc:
            best_sc = sc
            best_t = tgt
    return best_t


def _fill_coverage_and_gaps(
    cues: list[dict[str, Any]],
    stage_entries: list[dict[str, Any]],
    blocks_by_id: dict[str, dict[str, Any]],
    words_map: dict[str, list[dict[str, Any]]],
    timeline: dict[str, Any],
) -> list[dict[str, Any]]:
    """Ensure 100% spoken-block coverage and max speech gap <= 1.85s using ONLY content cues."""
    block_to_stage: dict[str, dict[str, Any]] = {}
    for entry in stage_entries:
        for bid in entry["block_ids"]:
            block_to_stage[bid] = entry

    tl_blocks = [b for b in (timeline.get("blocks") or []) if isinstance(b, dict)]
    speech_blocks = [b for b in tl_blocks if (b.get("words") or []) and str(b.get("role") or "") not in ("stinger", "transition")]

    # 1. Guarantee 100% audio-block coverage with text content cues
    cov_idx = 0
    for blk in speech_blocks:
        bid = str(blk.get("id") or "")
        bs = float(blk.get("start") or 0.0)
        be = float(blk.get("end") or bs)
        has_content = any(
            (sp := _resolve_cue_span(c, timeline)) is not None
            and c.get("op") in V10_TEXT_CONTENT_OPS
            and (c.get("block_id") == bid or (bs - 0.35 <= sp[0] <= be + 0.35))
            for c in cues
        )
        if not has_content:
            st_entry = block_to_stage.get(bid) or stage_entries[-1]
            words = words_map.get(bid) or []
            if not words:
                continue
            cov_idx += 1
            tgt = _pick_best_focus_target(str(blk.get("text") or ""), st_entry["focus_targets"], st_entry["text_lookup"], cov_idx)
            anc = _phrase_at(words, bid, 0, min(3, len(words)))
            cues.append(_cue(
                f"c-cov-{bid}-{cov_idx}", bid, int(blk.get("babak") or 1), "focusItem", anc,
                target=tgt, tone="accent", dimSiblings=True,
                end_anchor=_end_span_anchor(words, bid, anc, 1.5),
            ))

    # 2. Fill intra-babak speech gaps > 1.80s using content cues (0 SVG blinks!)
    qp = timeline.get("quiz_pause") if isinstance(timeline.get("quiz_pause"), dict) else None
    unfillable: set[tuple[float, float]] = set()
    gap_seq = 0
    for _ in range(80):
        resolved = []
        for idx, c in enumerate(cues):
            sp = _resolve_cue_span(c, timeline)
            if sp is not None:
                bid = str(c.get("block_id") or "")
                bmeta = blocks_by_id.get(bid, {})
                resolved.append({
                    "id": c.get("id"), "idx": idx, "block_id": bid,
                    "babak": c.get("babak") or bmeta.get("babak"),
                    "role": str(bmeta.get("role") or ""),
                    "start": sp[0], "end": sp[1],
                })
        if len(resolved) < 2:
            break
        resolved.sort(key=lambda item: (item["start"], item["end"], item["idx"]))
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
            pk = (round(active_end, 3), round(curr["start"], 3))
            if gap > worst_gap and pk not in unfillable:
                worst_gap, worst_pair = gap, pk
            if curr["end"] > active_end:
                active, active_end = curr, curr["end"]

        if worst_gap <= 1.80 or worst_pair is None:
            break
        gap_s, gap_e = worst_pair
        t_mid = min(gap_s + 1.35, (gap_s + gap_e) * 0.5)
        blk = next((b for b in tl_blocks if float(b.get("start", 0)) - 0.2 <= t_mid <= float(b.get("end", 0)) + 0.2), None)
        if blk is None:
            blk = next((b for b in tl_blocks if float(b.get("end", 0)) > gap_s + 0.25 and float(b.get("start", 0)) < gap_e - 0.25), None)
            if blk is None:
                unfillable.add(worst_pair)
                continue
            t_mid = max(float(blk.get("start", 0)) + 0.05, min(float(blk.get("end", 0)) - 0.1, gap_s + 1.35))
        bid = str(blk.get("id") or "")
        words = words_map.get(bid) or []
        if not words:
            unfillable.add(worst_pair)
            continue
        w_idx = min(range(len(words)), key=lambda i: abs(float(words[i]["start"]) - t_mid))
        anc = _phrase_at(words, bid, w_idx, 3)
        end_anc = _end_span_anchor(words, bid, anc, 1.4)
        sp_new = _resolve_cue_span({"block_id": bid, "anchor": anc, "end_anchor": end_anc}, timeline)
        if sp_new is None or sp_new[1] <= gap_s + 0.05:
            unfillable.add(worst_pair)
            continue

        st_entry = block_to_stage.get(bid) or stage_entries[-1]
        win_txt = " ".join(str(w.get("word") or "") for w in words[max(0, w_idx - 2) : min(len(words), w_idx + 5)])
        gap_seq += 1
        tgt = _pick_best_focus_target(win_txt, st_entry["focus_targets"], st_entry["text_lookup"], gap_seq)
        tone = "danger" if "wrong" in tgt else ("correct" if "right" in tgt else "accent")
        cues.append(_cue(
            f"c-beat-{bid}-{gap_seq}", bid, int(blk.get("babak") or 1), "vocalHighlight", anc,
            target=tgt, tone=tone, dimSiblings=True, end_anchor=end_anc,
        ))

    def _sort_key(c: dict[str, Any]) -> tuple[float, int]:
        sp = _resolve_cue_span(c, timeline)
        return (sp[0] if sp is not None else 1e9, 0 if c.get("op") in ("writeText", "writeWordSequence", "charSurgery", "revealQuizOption") else 1)

    cues.sort(key=_sort_key)
    return cues


def _trim_excess_svg_cues(cues: list[dict[str, Any]], max_ratio: float = 0.20) -> list[dict[str, Any]]:
    """Ensure SVG cues never exceed max_ratio of total cues (drop spotlight first, keep drawSvgStroke)."""
    total = len(cues)
    svg_count = sum(1 for c in cues if c.get("op") in V10_SVG_OPS)
    if total == 0 or (svg_count / total) <= max_ratio:
        return cues
    keep: list[dict[str, Any]] = []
    drop_budget = svg_count - int(total * max_ratio)
    for c in cues:
        if drop_budget > 0 and c.get("op") == "svgPartSpotlight":
            drop_budget -= 1
            continue
        keep.append(c)
    if sum(1 for c in keep if c.get("op") in V10_SVG_OPS) / max(1, len(keep)) > max_ratio:
        out: list[dict[str, Any]] = []
        for c in keep:
            if c.get("op") == "drawSvgStroke" and (sum(1 for x in out if x.get("op") in V10_SVG_OPS) / max(1, len(keep))) >= max_ratio:
                continue
            out.append(c)
        return out
    return keep


def compile_bahasa_v10_scene(
    episode_id: str,
    row: dict[str, str],
    script_data: dict[str, Any],
    timeline: dict[str, Any],
    spec_ep: dict[str, Any] | None = None,
    blueprint: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Compile scripts_json + timeline.json (+ optional Living Canvas blueprint) into V10 scene.json."""
    tl_blocks = list(timeline.get("blocks") or [])
    blocks_by_id = {str(b["id"]): b for b in tl_blocks if b.get("id")}
    words_map = {str(b["id"]): [dict(w, _block_id=str(b["id"])) for w in (b.get("words") or [])] for b in tl_blocks if b.get("id")}
    subtes = str(row.get("subtes") or script_data.get("subtes") or "").strip()
    judul = str(row.get("judul_episode") or script_data.get("judul_episode") or episode_id).strip()
    vc = dict(script_data.get("visual_cues") or {})

    active_bp = blueprint if (isinstance(blueprint, dict) and isinstance(blueprint.get("stages"), list) and len(blueprint["stages"]) >= 8) else load_v10_blueprint(episode_id)
    if active_bp:
        raw_stage_specs = list(active_bp["stages"])
        director_mode = str(active_bp.get("director_mode") or "ai_cdp")
    else:
        raw_stage_specs = _build_generic_living_canvas_stages(episode_id, row, script_data, timeline)
        director_mode = "v10_living_canvas_fallback"

    # Sort stage specs chronologically by earliest block start time
    def _first_block_start(st: dict[str, Any]) -> float:
        bids = [str(b) for b in st.get("block_ids") or [] if str(b) in blocks_by_id]
        return float(blocks_by_id[bids[0]].get("start") or 0.0) if bids else 1e9

    raw_stage_specs.sort(key=_first_block_start)

    used_prop_ids: set[str] = set()
    used_actor_ids: set[str] = set()
    prev_style: str | None = None
    contract = load_living_canvas_contract()
    primitives = contract.get("primitives") or {}
    _, catalog_by_id = load_svg_catalog()

    compiled_entries: list[dict[str, Any]] = []
    all_cues: list[dict[str, Any]] = []
    quiz_cfg: dict[str, Any] = {}

    for idx, st in enumerate(raw_stage_specs):
        prim = str(st.get("primitive") or "concept_deep_dive").strip()
        if prim not in primitives:
            prim = "concept_deep_dive"
        default_aid = str(primitives[prim].get("default_id") or f"lc-{idx+1}")
        raw_params = dict(st.get("params") or {})
        aid = _sanitize_actor_id(str(raw_params.get("id") or default_aid), default_aid, used_actor_ids)
        bids = [str(b) for b in (st.get("block_ids") or []) if str(b) in blocks_by_id]
        if not bids:
            continue

        stage_txt = " ".join(
            [str(raw_params.get("title") or ""), str(raw_params.get("rule") or ""), *(str((blocks_by_id.get(b) or {}).get("text") or "") for b in bids)]
        )
        pref_prop = st.get("svg_prop_id") or st.get("svg_prop") or raw_params.get("svg_prop")
        prop_meta = _pick_unique_svg_prop(episode_id, str(st.get("id") or f"stage-{idx+1}"), prim, pref_prop, stage_txt, used_prop_ids, prev_style)
        prev_style = str(prop_meta.get("style") or "")
        svg_parts = list(prop_meta.get("parts") or [])

        norm_params, valid_refs, text_refs = _normalize_stage_params(
            prim, raw_params, aid, str(prop_meta["id"]), script_data, row, bids, blocks_by_id
        )
        if prim == "quiz_live_board":
            quiz_cfg = {k: norm_params[k] for k in ("variant", "correct", "hide_premise", "phase_badge", "question", "options", "answer_sub") if k in norm_params}
            quiz_cfg["question_text"] = quiz_cfg.pop("question", "")

        st_id = str(st.get("id") or f"stage-{idx+1:02d}-{prim.split('_')[0]}")
        babak = int((blocks_by_id.get(bids[0]) or {}).get("babak") or 1)
        st_cues = _compile_stage_cues(
            {**st, "id": st_id, "primitive": prim},
            norm_params,
            valid_refs,
            text_refs,
            svg_parts,
            blocks_by_id,
            words_map,
            timeline,
            script_data,
        )
        all_cues.extend(st_cues)
        compiled_entries.append({
            "id": st_id,
            "primitive": prim,
            "babak": babak,
            "block_ids": bids,
            "badge": str(st.get("badge") or f"BABAK {babak}"),
            "title": norm_params["title"],
            "params": norm_params,
            "focus_targets": _collect_focusable_targets(norm_params, prim, aid),
            "text_lookup": _build_ref_text_lookup(norm_params, aid),
        })

    # Build stages[] with clean sequential enter/exit windows + chapter stingers on babak transitions
    stages_out: list[dict[str, Any]] = []
    babak_titles = {
        2: str(vc.get("babak_2_title") or "Bedah Kalimat"),
        3: str(vc.get("babak_3_title") or "Radar Jebakan"),
        4: "04 • Kuis Kilat UTBK",
    }
    for i, entry in enumerate(compiled_entries):
        bids = entry["block_ids"]
        first_bid, last_bid = bids[0], bids[-1]
        is_first = i == 0
        is_last = i == len(compiled_entries) - 1
        next_entry = compiled_entries[i + 1] if not is_last else None

        enter_anc: Any = 0.0 if is_first else {"block": first_bid, "edge": "start", "offset": -0.15}
        last_end = float((blocks_by_id.get(last_bid) or {}).get("end") or 0.0)
        inject_stinger = False

        if is_last or entry["primitive"] == "anchor_recap_board":
            exit_anc: Any = None
        elif next_entry and next_entry["babak"] > entry["babak"]:
            next_first = next_entry["block_ids"][0]
            next_start = float((blocks_by_id.get(next_first) or {}).get("start") or last_end + 1.5)
            if next_start - last_end >= 1.2:
                inject_stinger = True
                exit_anc = {"block": last_bid, "edge": "end", "offset": 0.10}
            else:
                next_enter_t = next_start - 0.15
                target_exit = min(last_end + 0.05, next_enter_t - 0.16)
                exit_anc = {"block": last_bid, "edge": "end", "offset": round(target_exit - last_end, 3)}
        elif next_entry:
            next_first = next_entry["block_ids"][0]
            next_start = float((blocks_by_id.get(next_first) or {}).get("start") or last_end + 0.6)
            next_enter_t = next_start - 0.15
            cur_enter_t = 0.0 if is_first else float((blocks_by_id.get(first_bid) or {}).get("start") or 0.0) - 0.15
            target_exit = max(cur_enter_t + 0.40, next_enter_t - 0.38)
            if target_exit > next_enter_t - 0.16:
                target_exit = next_enter_t - 0.16
            exit_anc = {"block": last_bid, "edge": "end", "offset": round(target_exit - last_end, 3)}
        else:
            exit_anc = {"block": last_bid, "edge": "end", "offset": 0.10}

        stage_obj: dict[str, Any] = {
            "id": entry["id"],
            "block_id": first_bid,
            "title": entry["title"],
            "badge": entry["badge"],
            "enter": enter_anc,
            "exit": exit_anc,
            "layout": {"preset": "living_canvas"},
            "actors": [{"type": entry["primitive"], "params": entry["params"]}],
        }
        if entry["primitive"] == "anchor_recap_board":
            stage_obj["hide_top_badge"] = True
        stages_out.append(stage_obj)

        if inject_stinger and next_entry is not None:
            nb = next_entry["babak"]
            next_first = next_entry["block_ids"][0]
            stages_out.append({
                "id": f"stinger-b{nb}",
                "type": "stinger",
                "modul_label": f"BABAK 0{nb}",
                "title": compact_text(babak_titles.get(nb, next_entry["title"]), 42)[0],
                "enter": {"block": last_bid, "edge": "end", "offset": 0.50},
                "exit": {"block": next_first, "edge": "start", "offset": -0.55},
            })

    all_cues = _fill_coverage_and_gaps(all_cues, compiled_entries, blocks_by_id, words_map, timeline)
    all_cues = _trim_excess_svg_cues(all_cues, max_ratio=0.20)

    # Final contract filter + strict write deduplication & stage window clamping
    _, contract_patterns = collect_living_canvas_target_patterns(stages_out, catalog_by_id)
    dur_total = float(timeline.get("duration_sec") or 0.0)
    block_to_stage_win: dict[str, tuple[str, float, float]] = {}
    stage_by_id = {st["id"]: st for st in stages_out if isinstance(st, dict) and st.get("id")}
    for entry in compiled_entries:
        st_obj = stage_by_id.get(entry["id"])
        if not st_obj:
            continue
        r_ent = _resolve_anchor_v10(st_obj.get("enter"), timeline, st_obj.get("block_id"))
        st_enter = float(r_ent["start"]) if r_ent["ok"] else 0.0
        if st_obj.get("exit") is not None:
            r_ex = _resolve_anchor_v10(st_obj.get("exit"), timeline, st_obj.get("block_id"))
            st_exit = float(r_ex["end"]) if r_ex["ok"] else dur_total
        else:
            st_exit = dur_total
        for bid in entry["block_ids"]:
            block_to_stage_win[bid] = (entry["id"], st_enter, st_exit)

    def _shift_anchor(anc: Any, delta: float, is_end: bool = False) -> Any:
        if isinstance(anc, (int, float)) and not isinstance(anc, bool):
            return round(max(0.0, float(anc) + delta), 3)
        if isinstance(anc, dict):
            out = dict(anc)
            cur_off = float(out.get("at_offset") if out.get("at_offset") is not None else (out.get("offset") or 0.0))
            out["offset"] = round(cur_off + delta, 3)
            out.pop("at_offset", None)
            if is_end and "phrase" in out:
                out["edge"] = "end"
            return out
        return anc

    cleaned_cues: list[dict[str, Any]] = []
    seen_writes: set[str] = set()
    for c in all_cues:
        op = str(c.get("op") or "")
        if op not in ("revealQuizOption", "revealQuizAnswer"):
            tgt = c.get("target")
            if isinstance(tgt, str) and not is_valid_living_canvas_target(tgt, contract_patterns):
                continue
        if op in V10_WRITE_OPS:
            tgt = str(c.get("target") or "")
            if not tgt or _CONTAINER_TARGET_RE.search(tgt) or tgt in seen_writes:
                if tgt and not _CONTAINER_TARGET_RE.search(tgt):
                    c = {**c, "op": "vocalHighlight", "fade_after": True}
                else:
                    c = {**c, "op": "focusItem", "dimSiblings": True}
                c.pop("highlightOnWrite", None)
            else:
                seen_writes.add(tgt)

        bid = str(c.get("block_id") or "")
        win = block_to_stage_win.get(bid)
        if win is not None and not (isinstance(c.get("anchor"), dict) and "quiz_pause" in c["anchor"]):
            _, st_enter, st_exit = win
            win_min = st_enter + 0.05
            win_max = max(win_min + 0.20, st_exit - 0.15)
            a_res = _resolve_anchor_v10(c.get("anchor"), timeline, bid or None)
            if a_res["ok"]:
                t0 = float(a_res["start"])
                if t0 < win_min:
                    c["anchor"] = _shift_anchor(c["anchor"], win_min - t0, is_end=False)
                    t0 = win_min
                elif t0 > win_max - 0.12:
                    c["anchor"] = _shift_anchor(c["anchor"], (win_max - 0.12) - t0, is_end=False)
                    t0 = win_max - 0.12
                if c.get("duration") is not None:
                    c["duration"] = round(min(float(c["duration"]), max(0.20, win_max - t0)), 3)
                if c.get("end_anchor") is not None:
                    e_res = _resolve_anchor_v10(c["end_anchor"], timeline, bid or None)
                    if e_res["ok"]:
                        t1 = float(e_res["end"])
                        if t1 > win_max:
                            c["end_anchor"] = _shift_anchor(c["end_anchor"], win_max - t1, is_end=True)
                        elif t1 < t0:
                            c["end_anchor"] = _shift_anchor(c["end_anchor"], t0 - t1, is_end=True)
        cleaned_cues.append(c)

    # Prevent colliding sibling highlights/focus windows within the same stage
    hl_by_stage: dict[str, list[tuple[float, float, dict[str, Any], float]]] = {}
    for c in cleaned_cues:
        if c.get("op") in V10_HIGHLIGHT_OPS or c.get("highlightOnWrite"):
            bid = str(c.get("block_id") or "")
            win = block_to_stage_win.get(bid)
            if not win:
                continue
            st_id, _, st_exit = win
            sp = _resolve_cue_span(c, timeline)
            if sp is not None:
                c_end = float(sp[1])
                if c.get("duration") is not None:
                    c_end = max(c_end, float(sp[0]) + float(c["duration"]))
                elif c.get("end_anchor") is None:
                    c_end = float(sp[0]) + 0.9
                hl_by_stage.setdefault(st_id, []).append((float(sp[0]), c_end, c, st_exit - 0.15))

    for st_id, items in hl_by_stage.items():
        items.sort(key=lambda x: (x[0], x[1]))
        for idx_h in range(len(items) - 1):
            s0, e0, cue0, win_max = items[idx_h]
            s1 = items[idx_h + 1][0]
            max_e = max(s0 + 0.20, min(win_max, s1 - 0.04))
            if e0 > max_e:
                bid0 = str(cue0.get("block_id") or "")
                if cue0.get("end_anchor") is not None:
                    er = _resolve_anchor_v10(cue0["end_anchor"], timeline, bid0 or None)
                    if er["ok"] and float(er["end"]) > max_e:
                        cue0["end_anchor"] = _shift_anchor(cue0["end_anchor"], max_e - float(er["end"]), is_end=True)
                if cue0.get("duration") is not None:
                    cue0["duration"] = round(min(float(cue0["duration"]), max(0.20, max_e - s0)), 3)
                elif cue0.get("end_anchor") is None:
                    cue0["duration"] = round(min(0.9, max(0.20, max_e - s0)), 3)

    # Serialize writeText cues within each stage so <= 1 writing cursor is active at once
    wr_by_stage: dict[str, list[tuple[float, int, dict[str, Any], float, float]]] = {}
    for idx_c, c in enumerate(cleaned_cues):
        if c.get("op") != "writeText":
            continue
        bid = str(c.get("block_id") or "")
        win = block_to_stage_win.get(bid)
        if not win:
            continue
        st_id, st_enter, st_exit = win
        a_res = _resolve_anchor_v10(c.get("anchor"), timeline, bid or None)
        if a_res["ok"]:
            wr_by_stage.setdefault(st_id, []).append((float(a_res["start"]), idx_c, c, st_enter + 0.05, st_exit - 0.15))

    for st_id, wr_list in wr_by_stage.items():
        if len(wr_list) < 2:
            continue
        wr_list.sort(key=lambda x: (x[0], x[1]))
        cursor = wr_list[0][3]
        win_end = wr_list[0][4]
        for idx_w, (orig_s, _, cue, win_s, _) in enumerate(wr_list):
            remaining = len(wr_list) - idx_w
            latest_s = max(win_s, win_end - remaining * 0.28)
            new_s = min(latest_s, max(orig_s, cursor))
            if abs(new_s - orig_s) > 0.01:
                cue["anchor"] = _shift_anchor(cue["anchor"], new_s - orig_s, is_end=False)
            raw_dur = float(cue.get("duration") or 0.72)
            max_slot = max(0.24, (win_end - new_s) / remaining - 0.04)
            new_dur = min(raw_dur, 0.92, max_slot)
            cue["duration"] = round(max(0.24, new_dur), 3)
            if cue.get("end_anchor") is not None:
                er = _resolve_anchor_v10(cue["end_anchor"], timeline, str(cue.get("block_id") or "") or None)
                if er["ok"]:
                    cur_e = float(er["end"])
                    if cur_e < new_s + cue["duration"]:
                        target_e = min(win_end, new_s + cue["duration"])
                        cue["end_anchor"] = _shift_anchor(cue["end_anchor"], target_e - cur_e, is_end=True)
                    elif cur_e > win_end:
                        cue["end_anchor"] = _shift_anchor(cue["end_anchor"], win_end - cur_e, is_end=True)
            cursor = new_s + cue["duration"] + 0.03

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
        "preset": "living_canvas",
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
        "stages": stages_out,
        "cues": cleaned_cues,
    }
    if comp_tbl is not None:
        scene["companion_reference_table"] = comp_tbl
    return scene

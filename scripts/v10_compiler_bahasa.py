"""Data-driven Kit Bahasa (T07/T08) V10 scene.json compiler (<400 lines, 0 episode hardcodes)."""

from __future__ import annotations

import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.scene_linter import _find_word_span_v10, _norm_v10, _resolve_anchor_v10, compact_text, validate_v10_scene

PILLAR_ICONS = ("suffix_tag", "fv_switch", "vowel_loupe", "consonant_lock", "affix_prefix", "rule_card")
QUIZ_VARIANT_MAP = {"VERBAL_2OPT": "2opt", "PQ_4OPT": "pq_4opt", "DS_5OPT": "ds_5opt"}


def _toks(text: str) -> set[str]:
    return {_norm_v10(t) for t in re.split(r"\s+", str(text or "")) if len(_norm_v10(t)) >= 3}


def _char_diff(word: str, part: str, kind: str) -> dict[str, str] | None:
    if not word or not part:
        return None
    idx = word.lower().rfind(part.lower()) if kind == "old" else word.lower().find(part.lower())
    idx = word.lower().find(part.lower()) if idx < 0 else idx
    return None if idx < 0 else {"prefix": word[:idx], "diff": word[idx : idx + len(part)], "suffix": word[idx + len(part) :], "kind": kind}


def _phrase_at(words: list[dict[str, Any]], bid: str, idx: int, span: int = 3) -> dict[str, Any]:
    if not words:
        return {"block": bid, "edge": "start"}
    i0 = max(0, min(len(words) - 1, idx))
    i1 = min(len(words), i0 + max(1, span))
    i0 = max(0, i1 - 2) if (i1 - i0 < 2 and i0 > 0) else i0
    toks = [str(w.get("word") or "") for w in words[i0:i1]]
    norm_t, wnorms = [_norm_v10(t) for t in toks if _norm_v10(t)], [_norm_v10(w.get("word", "")) for w in words]
    occ, seen = 1, 0
    for j in range(len(words) - len(norm_t) + 1):
        if norm_t and wnorms[j : j + len(norm_t)] == norm_t:
            seen += 1
            if j >= i0:
                occ = seen
                break
    return {"phrase": " ".join(toks).strip(), "occ": occ, "block_id": bid}


def _match_phrase(words: list[dict[str, Any]], bid: str, desired: str | None) -> dict[str, Any] | None:
    cand = str(desired or "").strip()
    if not cand or not words:
        return None
    if _find_word_span_v10(words, cand, occ=1) is not None:
        return {"phrase": cand, "occ": 1, "block_id": bid}
    c_toks, wnorms = [_norm_v10(t) for t in cand.split() if _norm_v10(t)], [_norm_v10(w.get("word", "")) for w in words]
    for width in (min(3, len(c_toks)), min(2, len(c_toks)), 1):
        for s in range(max(0, len(c_toks) - width + 1)) if width > 0 else ():
            for i in range(len(wnorms) - width + 1):
                if wnorms[i : i + width] == c_toks[s : s + width]:
                    return _phrase_at(words, bid, i, width)
    return None


def _find_anchor(words: list[dict[str, Any]], bid: str, desired: str | None = None, frac: float = 0.0) -> dict[str, Any]:
    return _match_phrase(words, bid, desired) or _phrase_at(words, bid, int((len(words) - 1) * max(0.0, min(1.0, frac))), 4)


def _cue(cid: str, bid: str, babak: int, op: str, anchor: Any, **kw: Any) -> dict[str, Any]:
    return {"id": cid, "block_id": bid, "babak": babak, "op": op, "anchor": anchor, **{k: v for k, v in kw.items() if v is not None}}

def _rec_focus(fmap: list[tuple[float, str, str]], anc: dict[str, Any], bid: str, words: list[dict[str, Any]], target: str, tone: str) -> None:
    res = _resolve_anchor_v10(anc, {"blocks": [{"id": bid, "words": words}]}, bid)
    if res["ok"]:
        fmap.append((float(res["start"]), target, tone))

def _infer_icon(label: str, rule: str, idx: int) -> str:
    txt = f"{label} {rule}".lower()
    icons = (("prefiks", "affix_prefix"), ("awalan", "affix_prefix"), ("infiks", "affix_infix"), ("sisipan", "affix_infix"), ("sufiks", "suffix_tag"), ("akhiran", "suffix_tag"), ("konfiks", "affix_confix"), ("apit", "affix_confix"), ("vokal", "vowel_loupe"), ("konsonan", "consonant_lock"))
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

def _build_hook_stage(hook_blk: dict[str, Any], next_bid: str, pillars: list[dict[str, Any]], words_map: dict[str, list[dict[str, Any]]], vc: dict[str, Any], judul: str) -> tuple[dict[str, Any], list[dict[str, Any]], list[tuple[float, str, str]]]:
    bid, pl = str(hook_blk["id"]), hook_blk.get("stage_payload") or {}
    words, cards, sync_ph = words_map.get(bid, []), [], []
    if isinstance(pl.get("items"), list) and pl["items"]:
        for i, it in enumerate(pl["items"][:6]):
            w, r, pill = str(it.get("wrong") or ""), str(it.get("right") or ""), str(it.get("pill") or it.get("action_type") or "Pola").strip()
            cards.append({"id": f"hook-card-{i+1}", "slot_id": f"hook-card-{i+1}", "tag": compact_text(pill, 22)[0], "tone": "danger" if i % 2 == 0 else "accent", "bad": w, "good": r, "bad_diff": _char_diff(w, str(it.get("bad_part") or ""), "old"), "good_diff": _char_diff(r, str(it.get("good_part") or ""), "new"), "rule": compact_text(pill, 28)[0]})
            sync_ph.append(str(it.get("sync_phrase") or w))
    elif isinstance(pl.get("morph_parts"), list) and pl["morph_parts"]:
        for i, mp in enumerate(pl["morph_parts"][:6]):
            stem = f"{mp.get('affix_mid','')}{mp.get('stem_head','')}{mp.get('trigger_vowel','')}{mp.get('stem_tail','')}".strip()
            res, mode, pill = str(mp.get("result") or "").strip(), str(mp.get("mode") or ""), str(mp.get("pill") or "Pola").strip()
            cards.append({"id": f"hook-card-{i+1}", "slot_id": f"hook-card-{i+1}", "tag": compact_text(pill, 22)[0], "tone": "danger" if "melt" in mode else "accent" if "lock" in mode else "correct", "bad": compact_text(f"{mp.get('prefix','')} + {stem}".strip(), 22)[0], "good": res, "rule": compact_text(pill, 28)[0]})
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
    stage = {
        "id": "stage-01-hook", "block_id": bid, "title": title, "badge": "BABAK 1 • PEMBUKA", "enter": 0.0, "exit": {"block": next_bid, "edge": "start", "offset": -0.35},
        "layout": {"preset": "hero_hook", "mode": "split", "hero_id": "hook-hero", "grid_id": "hook-cards-grid", "slots": [{"id": c["slot_id"]} for c in cards], "foot": {"id": "hook-foot", "text_id": "hook-mission", "text": title, "chips": chips}},
        "actors": [{"type": "ear_vs_eye_duotone", "region": "hero", "params": {"id": "hook", "badge": compact_text(hint_cap, 24)[0], "badge_tone": "danger", "vs_symbol": "≠", "cards": cards}}],
    }
    cues = [_cue("c-hook-ear", bid, 1, "drawSvgStroke", _phrase_at(words, bid, 0, 5), target="hook-ear-stroke"), _cue("c-hook-eye", bid, 1, "drawSvgStroke", _find_anchor(words, bid, pl.get("sync_anchor_phrase"), 0.55), target="hook-eye-stroke")]
    fmap: list[tuple[float, str, str]] = [(0.0, "hook-mission", "accent")]
    for i, c in enumerate(cards):
        anc = _find_anchor(words, bid, sync_ph[i] if i < len(sync_ph) else "", (i + 1) / (len(cards) + 1.5))
        _rec_focus(fmap, anc, bid, words, f"{c['slot_id']}_rule", c.get("tone") or "accent")
        cues.append(_cue(f"c-hook-card-{i+1}", bid, 1, "focusSlot", anc, target=c["slot_id"], tone=c.get("tone") or "accent", dim_others=False))
    cues.append(_cue("c-hook-foot", bid, 1, "vocalHighlight", _phrase_at(words, bid, max(0, len(words) - 6), 6), target="hook-mission", tone="accent"))
    return stage, cues, fmap


def _build_pillars_stage(sub_blks: list[dict[str, Any]], end_blk: dict[str, Any] | None, words_map: dict[str, list[dict[str, Any]]], vc: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, list[tuple[float, str, str]]], list[dict[str, Any]]]:
    primary = next((b for b in sub_blks if len((b.get("stage_payload") or {}).get("items") or []) >= 2), sub_blks[0])
    raw_items = list((primary.get("stage_payload") or {}).get("items") or [])
    if len(raw_items) < 2:
        raw_items = [{"id": f"p{i+1}", "label": str(pt), "rule": str(pt), "example": str(pt)} for i, pt in enumerate(vc.get("babak_1_points") or [])]
    pillars, p_sync = [], []
    for idx, it in enumerate(raw_items[:6]):
        lbl, rule, ex = str(it.get("label") or f"Pilar {idx+1}").strip(), str(it.get("rule") or "").strip(), str(it.get("example") or "").strip()
        sid, tone = f"tax-slot-{idx+1}", ("correct" if idx % 2 else "accent")
        chips = [compact_text(c.strip(), 24)[0] for c in re.split(r"[|,;]", ex or rule) if c.strip()][:2]
        pillars.append({"id": sid, "slot_id": sid, "title": compact_text(lbl, 26)[0], "badge": compact_text(re.split(r"[|;]", rule)[0] or lbl, 22)[0], "badge_tone": tone, "focus_tone": tone, "icon_kind": _infer_icon(lbl, rule, idx), "diagram_parts": _parse_diagram(ex, rule, lbl), "chips": chips, "_toks": _toks(f"{lbl} {rule} {ex}")})
        p_sync.append(str(it.get("sync_phrase") or ""))

    end_pl = (end_blk or {}).get("stage_payload") or {}
    foot_txt = compact_text(str((end_blk or {}).get("visual_hint", {}).get("caption") or primary.get("stage_payload", {}).get("headline") or vc.get("babak_1_title") or "Peta Konsep"), 56)[0]
    stage = {
        "id": "stage-02-pillars", "block_id": str(primary["id"]), "badge": "BABAK 1 • PETA POLA",
        "title": compact_text(str((primary.get("stage_payload") or {}).get("headline") or vc.get("babak_1_title") or "Peta Konsep"), 52)[0],
        "enter": {"block": str(sub_blks[0]["id"]), "edge": "start", "offset": -0.2}, "exit": {"block": str((end_blk or sub_blks[-1])["id"]), "edge": "end", "offset": 0.15},
        "layout": {"preset": "grid_2x2_tactile", "grid_id": "tax-grid", "slots": [{"id": p["id"]} for p in pillars], "foot": {"id": "tax-foot", "text_id": "tax-foot-text", "text": foot_txt, "pill_id": "tax-foot-pill", "pill": compact_text(str(end_pl.get("table_bridge_hint") or "Tabel Rujukan ↓"), 26)[0], "tone": "correct"}},
        "actors": [{"type": "tactile_pillar_card", "slot": p["id"], "params": {k: v for k, v in p.items() if k != "_toks"}} for p in pillars],
    }
    cues, fmap = [], {}
    for b_idx, blk in enumerate(sub_blks):
        bid, words, bpl = str(blk["id"]), words_map.get(str(blk["id"]), []), blk.get("stage_payload") or {}
        fmap[bid] = []
        if blk is primary:
            for p_idx, p in enumerate(pillars):
                anc = _match_phrase(words, bid, p_sync[p_idx])
                if anc is None:
                    continue
                _rec_focus(fmap[bid], anc, bid, words, f"{p['id']}-title", p["focus_tone"])
                cues.extend([_cue(f"c-{bid}-p{p_idx+1}", bid, 1, "focusSlot", anc, target=p["id"], tone=p["focus_tone"], dim_others=True), _cue(f"c-{bid}-arr{p_idx+1}", bid, 1, "drawSvgStroke", anc, target=f"{p['id']}-diagram-arrow")])
        if not fmap[bid]:
            sub_items = list(bpl.get("items") or bpl.get("morph_parts") or [{"sync_phrase": bpl.get("sync_anchor_phrase") or "", "label": blk.get("text", "")}])
            for s_idx, si in enumerate(sub_items):
                stoks = _toks(" ".join(str(si.get(k) or "") for k in ("label", "rule", "example", "pill", "result", "stem_tail")))
                cand = max(pillars, key=lambda p: len(stoks & p["_toks"])) if stoks else pillars[(b_idx + s_idx) % len(pillars)]
                best = cand if (stoks & cand["_toks"]) else pillars[(b_idx + s_idx) % len(pillars)]
                anc = _find_anchor(words, bid, str(si.get("sync_phrase") or bpl.get("sync_anchor_phrase") or ""), s_idx / max(1, len(sub_items)))
                _rec_focus(fmap[bid], anc, bid, words, f"{best['id']}-title", best["focus_tone"])
                cues.append(_cue(f"c-{bid}-s{s_idx+1}", bid, 1, "focusSlot", anc, target=best["id"], tone=best["focus_tone"], dim_others=True))
    if end_blk:
        ebid, ewords = str(end_blk["id"]), words_map.get(str(end_blk["id"]), [])
        cues.extend([_cue(f"c-{ebid}-all", ebid, 1, "focusSlot", _phrase_at(ewords, ebid, 0, 5), target=pillars[0]["id"], restore_all=True), _cue(f"c-{ebid}-foot", ebid, 1, "vocalHighlight", _find_anchor(ewords, ebid, end_pl.get("sync_anchor_phrase"), 0.6), target="tax-foot-pill", tone="correct")])
        fmap[ebid] = [(0.0, "tax-foot-pill", "correct")]
    return stage, cues, fmap, pillars


def _build_surgery_stage(ch2_blks: list[dict[str, Any]], words_map: dict[str, list[dict[str, Any]]], vc: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, list[tuple[float, str, str]]]]:
    setup, steps = next((b for b in ch2_blks if b.get("role") == "setup"), ch2_blks[0]), [b for b in ch2_blks if b.get("role") == "step"]
    end_b = next((b for b in ch2_blks if b.get("role") == "chapter_end"), ch2_blks[-1])
    spl, tokens, defects, char_pos, tok_idx = setup.get("stage_payload") or {}, [], {}, 0, 0
    for it in list(spl.get("items") or []):
        txt = str(it.get("text") or "").strip()
        if it.get("id") and it.get("wrong"):
            did, w, r = str(it["id"]), str(it["wrong"]), str(it.get("right") or txt)
            defects[did] = {"wrong": w, "right": r, "pos": char_pos}
            tokens.append({"defect_id": did, "text": w, "good": r, "bad_diff": _char_diff(w, str(it.get("bad_part") or ""), "old"), "good_diff": _char_diff(r, str(it.get("good_part") or ""), "new")})
        else:
            for w in txt.split():
                tok_idx += 1
                tokens.append({"id": f"b2-w-{tok_idx}", "text": w})
        char_pos += len(txt) + 1

    panes = [{"id": "insp-p0", "tiles": [{"kind": "danger", "text": f"{max(1, len(defects))} Cacat"}], "rule_pill": compact_text(str((setup.get("visual_hint") or {}).get("caption") or "Scan Kalimat"), 34)[0], "tone": "danger"}]
    for idx, sb in enumerate(steps):
        la = (sb.get("stage_payload") or {}).get("letter_action") or {}
        dm = defects.get(str(la.get("target") or f"def_{idx+1}"), {})
        panes.append({"id": f"insp-p{idx+1}", "tone": "correct", "tiles": [{"kind": "strike", "text": dm.get("wrong") or str(la.get("from") or "?")}, {"kind": "arrow", "text": "→"}, {"kind": "correct", "text": dm.get("right") or str(la.get("to") or "?")}], "rule_pill": compact_text(str(la.get("pill") or la.get("note") or (sb.get("visual_hint") or {}).get("caption") or "Koreksi"), 36)[0]})
    ela = (end_b.get("stage_payload") or {}).get("letter_action") or {}
    clean_pane = {"id": "insp-clean", "tiles": [{"kind": "correct", "text": "✓ 100% BAKU"}], "rule_pill": compact_text(str(ela.get("note") or ela.get("pill") or "Semua cacat disunting!"), 42)[0], "tone": "correct"}
    stage = {
        "id": "stage-03-surgery", "block_id": str(setup["id"]), "title": compact_text(str(spl.get("headline") or vc.get("babak_2_title") or "Bedah Kalimat"), 52)[0], "badge": "BABAK 2 • BEDAH KALIMAT",
        "enter": {"block": str(setup["id"]), "edge": "start", "offset": -0.2}, "exit": {"block": str(end_b["id"]), "edge": "end", "offset": 0.15}, "layout": {"preset": "workbench_rail"},
        "actors": [{"type": "proofread_surgery_rail", "region": "wrap", "params": {"rail_label": compact_text(str((setup.get("visual_hint") or {}).get("caption") or "RADAR BEDAH"), 22)[0], "lens_visible": False, "show_first_pane": True, "tokens": tokens, "inspector_panes": panes, "clean_pane": clean_pane}}],
    }
    sbid, swords = str(setup["id"]), words_map.get(str(setup["id"]), [])
    first_did = next(iter(defects), None)
    cues, fmap = [_cue("c-b2-rail", sbid, 2, "drawSvgStroke", _phrase_at(swords, sbid, 0, 5), target="rail-track")], {sbid: [(0.0, f"surg-{first_did}" if first_did else "b2-w-1", "accent")]}
    for d_idx, (did, dm) in enumerate(defects.items()):
        anc = _find_anchor(swords, sbid, dm["wrong"], (d_idx + 1) / (len(defects) + 1.5))
        _rec_focus(fmap[sbid], anc, sbid, swords, f"surg-{did}", "danger")
        cues.append(_cue(f"c-b2-spot-{did}", sbid, 2, "vocalHighlight", anc, target=f"surg-{did}", tone="danger"))

    prev_pane, total_chars = "insp-p0", max(1, char_pos)
    for idx, sb in enumerate(steps):
        bid, words, la = str(sb["id"]), words_map.get(str(sb["id"]), []), (sb.get("stage_payload") or {}).get("letter_action") or {}
        did = str(la.get("target") or f"def_{idx+1}")
        dm = defects.get(did, {})
        curr_pane = f"insp-p{idx+1}"
        fix_anc = _find_anchor(words, bid, str((sb.get("stage_payload") or {}).get("sync_anchor_phrase") or dm.get("right") or ""), 0.62)
        cues.extend([
            _cue(f"c-{bid}-surg", bid, 2, "charSurgery", _phrase_at(words, bid, 0, 4), defect_id=did, lens_x=min(860, max(60, int(90 + (dm.get("pos", 0) / total_chars) * 760))), hide_pane=prev_pane, show_pane=curr_pane, strike_delay=0.28, end_anchor=fix_anc),
            _cue(f"c-{bid}-hl", bid, 2, "vocalHighlight", fix_anc, target=f"surg-{did}", tone="correct", end_anchor=_phrase_at(words, bid, max(0, len(words) - 3), 3)),
        ])
        fmap[bid], prev_pane = [(0.0, f"surg-{did}", "accent")], curr_pane

    ebid, ewords = str(end_b["id"]), words_map.get(str(end_b["id"]), [])
    cues.extend([_cue(f"c-{ebid}-clean", ebid, 2, "charSurgery", _phrase_at(ewords, ebid, 0, 5), clean=True, hide_pane=prev_pane, show_pane="insp-clean"), _cue(f"c-{ebid}-sent", ebid, 2, "vocalHighlight", _find_anchor(ewords, ebid, (end_b.get("stage_payload") or {}).get("sync_anchor_phrase"), 0.45), target=f"surg-{first_did}" if first_did else "b2-w-1", tone="correct", end_anchor=_phrase_at(ewords, ebid, max(0, len(ewords) - 3), 3))])
    fmap[ebid] = [(0.0, f"surg-{first_did}" if first_did else "b2-w-1", "correct")]
    return stage, cues, fmap


def _build_contrast_stage(ch3_blks: list[dict[str, Any]], words_map: dict[str, list[dict[str, Any]]], vc: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, Any]], dict[str, list[tuple[float, str, str]]]]:
    wrongs, rights = [b for b in ch3_blks if b.get("role") == "wrong_example"], [b for b in ch3_blks if b.get("role") == "right_example"]
    end_b = next((b for b in ch3_blks if b.get("role") == "chapter_end"), None)
    pairs_data, cues, fmap = [], [], {}
    headline = str((wrongs[0].get("stage_payload") or {}).get("headline") or vc.get("babak_3_title") or "Radar Jebakan")
    def _contrast_cue(bid: str, words: list[dict[str, Any]], sent: str, sid: str, dps: list[dict[str, Any]], key: str, tone: str, frac: float, sp: str | None) -> dict[str, Any]:
        return _cue(f"c-{bid}-seq", bid, 3, "writeWordSequence", _find_anchor(words, bid, sent, frac), target=sid, phrase=sent, mark_words=[str(d.get(key) or "") for d in dps]) if (sent and _find_word_span_v10(words, sent, 1) is not None) else _cue(f"c-{bid}-hl", bid, 3, "vocalHighlight", _find_anchor(words, bid, sp, frac), target=sid, tone=tone)
    for i, wb in enumerate(wrongs):
        rb = rights[i] if i < len(rights) else None
        wpl, rpl = wb.get("stage_payload") or {}, (rb or {}).get("stage_payload") or {}
        wsent, rsent, dps = str(wpl.get("wrong_sentence") or vc.get("babak_3_wrong") or ""), str(wpl.get("right_sentence") or vc.get("babak_3_right") or ""), list(wpl.get("diff_pairs") or [])
        pid, wslot, rslot, wsid, rsid = f"trap-pane-{i+1}", f"trap{i+1}-wrong", f"trap{i+1}-right", f"trap{i+1}-wsent", f"trap{i+1}-rsent"
        pairs_data.append({
            "id": pid, "art_kind": "ear-vs-eye" if i == 0 else "pair-badge",
            "wrong_badge": compact_text(str((wb.get("visual_hint") or {}).get("caption") or "JEBAKAN ❌"), 28)[0], "right_badge": compact_text(str(((rb or {}).get("visual_hint") or {}).get("caption") or "BAKU ✅"), 28)[0],
            "wrong_sentence": wsent, "right_sentence": rsent, "wrong_sent_id": wsid, "right_sent_id": rsid, "wrong_slot_id": wslot, "right_slot_id": rslot,
            "wrong_pills": [compact_text(f"{d.get('wrong','')} ({d.get('reason','')})", 30)[0] for d in dps[:2]], "right_pills": [compact_text(f"{d.get('right','')} ({d.get('reason','')})", 30)[0] for d in dps[:2]],
            "art_bad_caption": compact_text(str(dps[0].get("wrong")) if dps else "SALAH", 20)[0], "art_good_caption": compact_text(str(dps[0].get("right")) if dps else "BAKU", 20)[0],
        })
        wbid, wwords = str(wb["id"]), words_map.get(str(wb["id"]), [])
        if i > 0:
            cues.append(_cue(f"c-{wbid}-pane", wbid, 3, "charSurgery", _phrase_at(wwords, wbid, 0, 4), clean=True, hide_pane=f"trap-pane-{i}", show_pane=pid))
        cues.extend([_cue(f"c-{wbid}-art", wbid, 3, "svgPartSpotlight", _phrase_at(wwords, wbid, 0, 5), target=f"{pid}-art-wrong", tone="danger"), _contrast_cue(wbid, wwords, wsent, wsid, dps, "wrong", "danger", 0.3, wpl.get("sync_anchor_phrase"))])
        fmap[wbid] = [(0.0, f"{wsid}-pill-1" if dps else wsid, "danger")]
        if rb:
            rbid, rwords = str(rb["id"]), words_map.get(str(rb["id"]), [])
            cues.extend([_cue(f"c-{rbid}-art", rbid, 3, "svgPartSpotlight", _phrase_at(rwords, rbid, 0, 5), target=f"{pid}-art-right", tone="correct"), _contrast_cue(rbid, rwords, rsent, rsid, dps, "right", "correct", 0.45, rpl.get("sync_anchor_phrase"))])
            fmap[rbid] = [(0.0, f"{rsid}-pill-1" if dps else rsid, "correct")]

    note = str(((end_b or {}).get("stage_payload") or {}).get("rule_note") or (end_b or {}).get("text") or "Cek bentuk dasar & kaidah")
    parts = [p.strip() for p in re.split(r"[→,;.\u2014\u2013&]|\s+-\s+|\blalu\b|\bdan\b", note) if len(p.strip()) >= 4] or [note, "Cek pola & hindari jebakan bunyi"]
    summary = [{"id": f"rule-sum-{k+1}", "tag": f"CEK {k+1}", "title": compact_text(pt, 26)[0], "sub": compact_text((end_b or {}).get("visual_hint", {}).get("caption") or "Aturan Cepat", 38)[0], "tone": "correct" if k == len(parts[:3]) - 1 else "accent"} for k, pt in enumerate(parts[:3])]
    if end_b:
        ebid, ewords = str(end_b["id"]), words_map.get(str(end_b["id"]), [])
        cues.append(_cue(f"c-{ebid}-sum", ebid, 3, "charSurgery", _phrase_at(ewords, ebid, 0, 4), clean=True, hide_pane=f"trap-pane-{max(1, len(pairs_data))}", show_pane="contrast-summary"))
        cues.extend(_cue(f"c-{ebid}-r{k+1}", ebid, 3, "drawSvgStroke", _phrase_at(ewords, ebid, int(len(ewords) * (k / max(1, len(summary)))), 4), target=f"{sm['id']}-icon-stroke") for k, sm in enumerate(summary))
        fmap[ebid] = [(0.0, "rule-sum-1-title", "accent")]

    stage = {
        "id": "stage-04-contrast", "block_id": str(ch3_blks[0]["id"]), "title": compact_text(headline, 52)[0], "badge": "BABAK 3 • RADAR JEBAKAN",
        "enter": {"block": str(ch3_blks[0]["id"]), "edge": "start", "offset": -0.2}, "exit": {"block": str(ch3_blks[-1]["id"]), "edge": "end", "offset": 0.15},
        "layout": {"preset": "contrast_vertical", "mode": "summary"},
        "actors": [{"type": "contrast_radar_duotone", "region": "stage", "params": {"id": "contrast-stage", "pairs": pairs_data, "rule_summary": summary, "summary_id": "contrast-summary"}}],
    }
    return stage, cues, fmap


def _build_quiz_and_anchor(ch4_blks: list[dict[str, Any]], words_map: dict[str, list[dict[str, Any]]], vc: dict[str, Any], row: dict[str, str], script_data: dict[str, Any], subtes: str, judul: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, list[tuple[float, str, str]]], dict[str, Any]]:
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
    checkpoints = [{"id": f"qrow-{i}", "title": compact_text(p, 20)[0], "sub": f"Titik Uji {i+1}"} for i, p in enumerate(pts[:3])] or [{"id": f"qrow-{i}", "title": f"Opsi {k}", "sub": compact_text(str(v), 22)[0]} for i, (k, v) in enumerate(list(options.items())[:3])]
    quiz_cfg = {"variant": variant, "correct": correct, "hide_premise": True, "phase_badge": "BABAK 4 • KUIS KILAT", "question_text": question, "options": options, "answer_sub": compact_text(str(rev_b.get("text") or ""), 130)[0]}

    st_quiz = {
        "id": "stage-05-quiz", "block_id": str(prem_b["id"]), "hide_head": True, "title": compact_text(str((prem_b.get("stage_payload") or {}).get("headline") or "Kuis Kilat"), 52)[0], "badge": "BABAK 4 • KUIS KILAT",
        "enter": {"block": str(prem_b["id"]), "edge": "start", "offset": -0.2}, "exit": {"block": str(rev_b["id"]), "edge": "end", "offset": 0.18},
        "layout": {"preset": "quiz_v10_stage"},
        "actors": [{"type": "quiz_context_panel", "region": "leftPanel", "params": {**quiz_cfg, "question": question, "header_pill": f"{len(checkpoints)} TITIK UJI", "checkpoints": checkpoints}}],
    }
    raw_anc = str(qmeta.get("anchor_text") or anc_b.get("text") or judul)
    r_parts = [p.strip() for p in re.split(r"[,;.]|\bsedangkan\b|\bdan\b", raw_anc) if len(p.strip()) >= 5] or [raw_anc, compact_text(judul, 56)[0]]
    rules = [{"id": f"anchor-rule-{i+1}", "num": str(i+1), "text": compact_text(rp, 64)[0], "tone": "correct" if i % 2 == 0 else "accent"} for i, rp in enumerate(r_parts[:4])]
    st_anc = {
        "id": "stage-06-anchor", "block_id": str(anc_b["id"]), "hide_top_badge": True,
        "title": compact_text(str((anc_b.get("stage_payload") or {}).get("headline") or "Jangkar Memori"), 52)[0], "badge": "RANGKUMAN AKHIR",
        "enter": {"block": str(anc_b["id"]), "edge": "start", "offset": -0.15}, "exit": None, "layout": {"preset": "quiz_v10_stage", "mode": "anchor"},
        "actors": [{"type": "quiz_context_panel", "region": "wrap", "params": {"mode": "anchor_card", "init_hidden": True, "brand_text": "skolace.my.id", "subtitle": compact_text(f"{subtes} • {judul}", 36)[0], "rules": rules, "replay_label": "↻ Ulangi Materi"}}],
    }

    pbid, cbid, rbid, abid = str(prem_b["id"]), str(cue_b["id"]), str(rev_b["id"]), str(anc_b["id"])
    pwords, cwords, rwords, awords = words_map.get(pbid, []), words_map.get(cbid, []), words_map.get(rbid, []), words_map.get(abid, [])
    cues = [_cue(f"c-quiz-opt-{ok.lower()}", pbid, 4, "revealQuizOption", _find_anchor(pwords, pbid, f"Opsi {ok}", 0.35 + 0.3 * idx), option=ok, show_wait_bar=idx == len(options) - 1) for idx, ok in enumerate(options.keys())]
    cues.extend([
        _cue("c-quiz-cue", cbid, 4, "svgPartSpotlight", _phrase_at(cwords, cbid, 0, 5), target="qrow-0", end_anchor=_phrase_at(cwords, cbid, max(0, len(cwords) - 3), 3)),
        _cue("c-quiz-reveal", rbid, 4, "revealQuizAnswer", {"quiz_pause": "answer_start"}, end_anchor={"block": rbid, "edge": "end", "offset": 0.15}),
        _cue("c-quiz-rev-hl", rbid, 4, "svgPartSpotlight", _phrase_at(rwords, rbid, 0, 5), target=f"qrow-{min(1, len(checkpoints)-1)}", tone="correct"),
        _cue("c-anchor-show", abid, 4, "showAnchor", _phrase_at(awords, abid, 0, 4), end_anchor=_phrase_at(awords, abid, max(0, len(awords) - 3), 3)),
    ])
    return [st_quiz, st_anc], cues, {pbid: [(0.0, "qrow-0-status", "accent")], cbid: [(0.0, "qrow-0-status", "accent")], rbid: [(0.0, "qrow-0-status", "correct")], abid: [(0.0, "anchor-rule-1-text", "correct")]}, quiz_cfg


def _densify_speech_gaps(cues: list[dict[str, Any]], tl_blocks: list[dict[str, Any]], words_map: dict[str, list[dict[str, Any]]], fmap: dict[str, list[tuple[float, str, str]]], timeline: dict[str, Any]) -> list[dict[str, Any]]:
    syn_idx = 0
    def _syn(bid: str, babak: Any, idx: int, tag: str) -> dict[str, Any]:
        nonlocal syn_idx
        syn_idx += 1
        words, entries = words_map[bid], sorted(fmap.get(bid) or [], key=lambda x: x[0])
        chosen = max((e for e in entries if e[0] <= float(words[idx]["start"]) + 0.15), default=(entries[0] if entries else (0.0, "topBadge", "accent")), key=lambda x: x[0])
        return _cue(f"syn-{bid}-{tag}-{syn_idx}", bid, babak, "vocalHighlight", _phrase_at(words, bid, idx, 5), target=chosen[1], tone=chosen[2], fade_after=True, synthetic=True)
    for blk in tl_blocks:
        bid, words = str(blk.get("id") or ""), words_map.get(str(blk.get("id") or ""), [])
        if not bid or not words:
            continue
        spans = [(float(r1["start"]), max(float(r1["start"]), float(r2["end"]))) for c in cues if str(c.get("block_id") or "") == bid for r1 in [_resolve_anchor_v10(c.get("anchor"), timeline, bid)] for r2 in [_resolve_anchor_v10(c["end_anchor"], timeline, bid) if c.get("end_anchor") is not None else r1] if r1["ok"] and r2["ok"]]
        if not any(s <= float(words[0]["start"]) + 0.45 for s, _ in spans):
            cues.append(_syn(bid, blk.get("babak"), 0, "h"))
        if len(words) > 4 and not any(e >= float(words[-1]["end"]) - 0.45 for _, e in spans):
            cues.append(_syn(bid, blk.get("babak"), max(0, len(words) - 5), "t"))
    dummy, prev_gap = {"schema_version": "10.0", "episode_id": "x", "subtes": "X", "judul": "X", "preview_only": False, "duration_sec": float(timeline.get("duration_sec") or 10), "stages": [{"id": "s", "enter": 0, "layout": {"preset": "hero_hook"}}]}, None
    for _ in range(90):
        ok, _, m = validate_v10_scene({**dummy, "cues": cues}, timeline)
        gap = float(m.get("max_speech_gap_sec") or 0.0)
        if (ok and gap <= 1.95) or (prev_gap is not None and gap >= prev_gap - 1e-4 and ok):
            break
        pair, prev_gap = m.get("max_gap_pair") or [], gap
        if len(pair) < 4:
            break
        t_mid = min(float(pair[2]) + 1.45, (float(pair[2]) + float(pair[3])) * 0.5)
        blk = next((b for b in tl_blocks if float(b.get("start", 0)) - 0.2 <= t_mid <= float(b.get("end", 0)) + 0.2), min(tl_blocks, key=lambda b: abs(float(b.get("start", 0)) - t_mid)))
        bid, words = str(blk.get("id") or ""), words_map.get(str(blk.get("id") or ""), [])
        if not words:
            break
        cues.append(_syn(bid, blk.get("babak"), min(range(len(words)), key=lambda i: abs(float(words[i]["start"]) - t_mid)), "g"))
    return cues

def compile_bahasa_v10_scene(episode_id: str, row: dict[str, str], script_data: dict[str, Any], timeline: dict[str, Any], spec_ep: dict[str, Any] | None = None) -> dict[str, Any]:
    """Compile output/scripts_json/<id>.json + timeline.json into V10 declarative scene.json."""
    tl_blocks = list(timeline.get("blocks") or [])
    words_map = {str(b["id"]): [dict(w, _block_id=str(b["id"])) for w in (b.get("words") or [])] for b in tl_blocks if b.get("id")}
    by_ch: dict[int, list[dict[str, Any]]] = {1: [], 2: [], 3: [], 4: []}
    for b in script_data.get("blocks") or []:
        m = re.match(r"^b(\d+)_", str(b.get("id") or ""))
        by_ch.setdefault(int(b.get("babak") or (m.group(1) if m else 1)), []).append(b)
    subtes, judul, vc = str(row.get("subtes") or script_data.get("subtes") or "").strip(), str(row.get("judul_episode") or script_data.get("judul_episode") or episode_id).strip(), dict(script_data.get("visual_cues") or {})
    ch1_sub, ch1_end, hook_blk = [b for b in by_ch[1] if b.get("role") == "subconcept"] or by_ch[1][1:2], next((b for b in by_ch[1] if b.get("role") == "chapter_end"), None), next((b for b in by_ch[1] if b.get("role") == "hook"), by_ch[1][0])
    st_pil, cues_pil, fmap_pil, pillars = _build_pillars_stage(ch1_sub, ch1_end, words_map, vc)
    st_hook, cues_hook, fmap_hook = _build_hook_stage(hook_blk, str(ch1_sub[0]["id"]), pillars, words_map, vc, judul)
    st_surg, cues_surg, fmap_surg = _build_surgery_stage(by_ch[2], words_map, vc)
    st_con, cues_con, fmap_con = _build_contrast_stage(by_ch[3], words_map, vc)
    sts_q, cues_q, fmap_q, quiz_cfg = _build_quiz_and_anchor(by_ch[4], words_map, vc, row, script_data, subtes, judul)
    stg = lambda sid, lbl, t, pb, nb: {"id": sid, "type": "stinger", "modul_label": lbl, "title": compact_text(str(t), 42)[0], "enter": {"block": str(pb["id"]), "edge": "end", "offset": 0.15}, "exit": {"block": str(nb["id"]), "edge": "start", "offset": -0.35}}
    stages = [st_hook, st_pil, stg("stinger-b2", "BABAK 02", vc.get("babak_2_title") or "Bedah Kalimat", ch1_end or ch1_sub[-1], by_ch[2][0]), st_surg, stg("stinger-b3", "BABAK 03", vc.get("babak_3_title") or "Radar Jebakan", by_ch[2][-1], by_ch[3][0]), st_con, stg("stinger-b4", "BABAK 04", "04 • Kuis Kilat UTBK", by_ch[3][-1], by_ch[4][0]), *sts_q]
    all_cues = _densify_speech_gaps([*cues_hook, *cues_pil, *cues_surg, *cues_con, *cues_q], tl_blocks, words_map, {str(hook_blk["id"]): fmap_hook, **fmap_pil, **fmap_surg, **fmap_con, **fmap_q}, timeline)
    comp_code = str(row.get("companion_sheet") or script_data.get("companion_sheet") or "NONE").strip()
    comp_tbl = next((src["companion_reference_table"] for src in (script_data, spec_ep or {}) if comp_code != "NONE" and isinstance(src, dict) and isinstance(src.get("companion_reference_table"), dict) and src["companion_reference_table"].get("rows")), None)
    scene: dict[str, Any] = {
        "schema_version": "10.0", "episode_id": episode_id, "subbab_id": row.get("subbab_id") or episode_id, "subtes": subtes, "judul": judul,
        "voice": row.get("voice") or timeline.get("voice") or "Varo", "teaching_mode": row.get("teaching_mode") or script_data.get("teaching_mode") or "POLA_B_RULE_MATRIX",
        "companion_sheet": comp_code, "duration_sec": float(timeline["duration_sec"]), "preview_only": bool(timeline.get("preview_only", False)),
        "badge_text": f"{subtes} • {compact_text(judul.split('(')[0].strip(), 24)[0]}", "quiz_pause": timeline.get("quiz_pause"), "quiz": quiz_cfg, "stages": stages, "cues": all_cues,
    }
    if comp_tbl is not None:
        scene["companion_reference_table"] = comp_tbl
    return scene

"""Re-anchor beat_audit.json & sync scene.json metadata against updated timeline.json (V10)."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEB_LESSONS_DIR = PROJECT_ROOT / "web_player" / "lessons"


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", str(s or "").lower())
    return re.sub(r"[^a-z0-9]+", "", s)


def _find_span(words: list[dict[str, Any]], phrase: str, occ: int = 1) -> tuple[float, float] | None:
    toks = [_norm(t) for t in str(phrase or "").strip().split() if _norm(t)]
    if not toks or len(words) < len(toks):
        return None
    wnorms = [_norm(w.get("word", "")) for w in words]
    matches: list[tuple[float, float]] = []
    for i in range(len(words) - len(toks) + 1):
        if wnorms[i : i + len(toks)] == toks:
            matches.append((float(words[i]["start"]), float(words[i + len(toks) - 1]["end"])))
    if len(matches) >= occ:
        return matches[occ - 1]
    return None


def update_episode_audit(episode_id: str) -> dict[str, Any]:
    ep_dir = WEB_LESSONS_DIR / episode_id
    tl_path = ep_dir / "timeline.json"
    ba_path = ep_dir / "beat_audit.json"
    sc_path = ep_dir / "scene.json"

    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    ba = json.loads(ba_path.read_text(encoding="utf-8"))

    blocks_by_id = {b["id"]: b for b in tl.get("blocks", [])}
    all_words = [w for b in tl.get("blocks", []) for w in (b.get("words") or [])]

    misses = 0
    new_beats: list[dict[str, Any]] = []
    for beat in ba.get("beats", []):
        nb = dict(beat)
        if nb.get("svg_prop") == "svg_affix_4quadrant_hub":
            nb["svg_prop"] = "svg_affix_2x2_anatomy"
        blk = blocks_by_id.get(nb.get("block_id", ""))
        pool = (blk.get("words") or []) if blk else all_words
        if nb.get("beat_id") in ("beat_086", "beat_087", "beat_088") and blk:
            awal_sp = _find_span(pool, "awal.", 1)
            kata_sp = _find_span(pool, "Kata dasarnya", 1)
            if awal_sp and kata_sp and kata_sp[0] > awal_sp[1] + 1.0:
                slot_idx = {"beat_086": 0, "beat_087": 1, "beat_088": 2}[nb["beat_id"]]
                step_w = (kata_sp[0] - awal_sp[1]) / 3.0
                nb["start"] = round(awal_sp[1] + slot_idx * step_w + 0.15, 3)
                nb["end"] = round(awal_sp[1] + (slot_idx + 1) * step_w - 0.1, 3)
                new_beats.append(nb)
                continue
        span = _find_span(pool, nb.get("anchor_phrase", ""), int(nb.get("occurrence", 1)))
        if span is None and blk:
            span = _find_span(all_words, nb.get("anchor_phrase", ""), int(nb.get("occurrence", 1)))
        if span is None:
            misses += 1
        else:
            nb["start"] = round(span[0], 3)
            nb["end"] = round(span[1], 3)
        new_beats.append(nb)

    # Compute max gap between consecutive beats inside the same block or active speech
    max_gap = 0.0
    max_pair: list[Any] = []
    for i in range(len(new_beats) - 1):
        b1, b2 = new_beats[i], new_beats[i + 1]
        # Skip intentional chapter_end & quiz_pause transitions when measuring speech gap
        if b1["block_id"] == "b4_cue" and b2["block_id"] == "b4_reveal":
            continue
        if b1["babak"] != b2["babak"]:
            continue
        gap = round(float(b2["start"]) - float(b1["end"]), 3)
        if gap > max_gap:
            max_gap = gap
            max_pair = [b1["beat_id"], b2["beat_id"], b1["end"], b2["start"], gap]

    props_list = []
    for b in new_beats:
        p = b.get("svg_prop")
        if p and p not in props_list:
            props_list.append(p)

    out = {
        "episode_id": episode_id,
        "version": "v10_tactile_editorial",
        "duration_sec": tl["duration_sec"],
        "tempo": tl.get("tempo", 0.90),
        "tempo_filter": tl.get("tempo_filter", "rubberband"),
        "total_blocks": len(tl.get("blocks", [])),
        "covered_blocks": len({b["block_id"] for b in new_beats}),
        "total_sentences": len(tl.get("sentences", [])),
        "total_beats": len(new_beats),
        "anchor_misses": misses,
        "max_speech_gap_sec": max_gap,
        "max_speech_gap_pair": max_pair,
        "unique_svg_illustrations": props_list,
        "beats": new_beats,
    }
    ba_path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    if sc_path.exists():
        sc = json.loads(sc_path.read_text(encoding="utf-8"))
        sc["duration_sec"] = tl["duration_sec"]
        if tl.get("quiz_pause"):
            sc["quiz_pause"] = tl["quiz_pause"]
        sc_path.write_text(json.dumps(sc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return out


def main() -> int:
    parser = argparse.ArgumentParser(description="Re-anchor beat_audit.json against updated timeline.json.")
    parser.add_argument("--episode", default="ppu-02-01-p1")
    args = parser.parse_args()
    out = update_episode_audit(args.episode)
    print(
        f"[BEAT AUDIT OK] {out['episode_id']} | dur={out['duration_sec']}s (tempo={out['tempo']}) | "
        f"beats={out['total_beats']} | misses={out['anchor_misses']} | max_speech_gap={out['max_speech_gap_sec']}s {out['max_speech_gap_pair']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

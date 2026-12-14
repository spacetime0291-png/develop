"""Step 05: Automated Playwright Bounding-Box & Runtime QA Gate for Web Player.

Serves web_player/ on a temporary localhost HTTP server, opens each lesson at
Desktop (1280x720) and Mobile Landscape Fullscreen (800x360 with .is-pseudo-fullscreen),
jumps through every scene midpoint + quiz countdown/reveal checkpoints, checks:
  - 0 console errors & 0 console warnings & 0 page errors
  - 0% overflow below Bottom Safe Zone (y <= 585 in 1280x720 virtual coords)
  - 0% horizontal clipping (20 <= x <= 1260)
  - 0% clipped HTML card text (scrollHeight <= clientHeight + 2)
  - 0% card/column overlap (including left vs right columns in step_funnel & quiz_split)
  - Mobile 800x360 controls bar height <= 56px and no horizontal scroll
  - Smooth switching across all 4 themes (light, prism, velvet, dark)
Saves full JSON report to output/logs/web_qa_report.json.
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import os
import re
import socketserver
import sys
import threading
from datetime import datetime
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.csv_manager import get_batch_rows, load_rows, update_row
from src.scene_linter import _build_timeline_index_v10, _resolve_anchor_v10, validate_v10_scene

WEB_PLAYER_DIR = PROJECT_ROOT / "web_player"
WEB_LESSONS_DIR = WEB_PLAYER_DIR / "lessons"
LOGS_DIR = PROJECT_ROOT / "output" / "logs"
QA_REPORT_PATH = LOGS_DIR / "web_qa_report.json"
QA_SCREENSHOTS_DIR = LOGS_DIR / "qa_screenshots"

DEFAULT_SAMPLES = [
    "pu-01-04-p1",
    "pk-01-05-p1",
    "pk-01-05-p2",
    "ppu-02-01-p1",
    "pbm-01-03",
    "lbe-02-03",
]
THEMES = ["light", "prism", "velvet", "dark"]


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return


class _ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def _start_local_server() -> tuple[_ReusableTCPServer, int]:
    handler = functools.partial(_QuietHandler, directory=str(WEB_PLAYER_DIR))
    server = _ReusableTCPServer(("127.0.0.1", 0), handler)
    port = int(server.server_address[1])
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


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


def _build_checkpoints(scene_data: dict[str, Any]) -> list[dict[str, Any]]:
    checkpoints: list[dict[str, Any]] = []
    qp = scene_data.get("quiz_pause")
    for s in scene_data.get("scenes", []):
        t_start = float(s["start"])
        t_end = float(s["end"])
        tpl = s["template"]
        sid = s["id"]
        if tpl == "end_card":
            checkpoints.append({"label": f"{sid}_end", "template": tpl, "time": round(t_start + 0.85, 3)})
        elif tpl == "quiz_split":
            mid_q = round(min(t_start + 18.0, (t_start + (qp["start"] if qp else t_end)) * 0.55), 3)
            checkpoints.append({"label": f"{sid}_mid", "template": tpl, "time": mid_q})
            if qp:
                checkpoints.append(
                    {"label": f"{sid}_countdown", "template": tpl, "time": round(float(qp["start"]) + 0.5, 3)}
                )
                checkpoints.append(
                    {"label": f"{sid}_reveal", "template": tpl, "time": round(float(qp["answer_start"]) + 1.5, 3)}
                )
        else:
            mid = round(t_start + (t_end - t_start) * 0.62, 3)
            checkpoints.append({"label": f"{sid}_mid", "template": tpl, "time": mid})
    return checkpoints


_HEX_RE = re.compile(r"#[0-9a-fA-F]{3,8}\b")
_GENERIC_CODE_WORDS = frozenset(
    {
        "accent", "anchor", "arrow", "aturan", "badge", "baku", "block", "card",
        "cards", "chips", "clean", "correct", "danger", "default", "defect",
        "diagram", "enter", "example", "false", "focus", "frame", "good", "group",
        "headline", "hidden", "hook", "index", "input", "items", "kaidah",
        "kalimat", "kelas", "konteks", "koreksi", "label", "layout", "lesson",
        "materi", "neutral", "notes", "option", "output", "panel", "panels",
        "params", "parts", "phase", "pilar", "pillar", "pills", "preset",
        "premise", "quiz", "radar", "region", "right", "roles", "rules", "scale",
        "scene", "scenes", "score", "script", "search", "section", "setup",
        "sheet", "slots", "stage", "stages", "stinger", "strike", "style",
        "subtes", "summary", "syntax", "table", "target", "teaser", "template",
        "title", "tokens", "total", "trigger", "value", "variant", "wrong",
    }
)


def _extract_episode_literals(episode_id: str, scene_data: dict[str, Any]) -> list[str]:
    """Extract episode-specific lexical tokens dynamically for anti-hardcode checks."""
    found: set[str] = {episode_id.lower()}

    def _add_words(raw: Any) -> None:
        for tok in re.findall(r"[A-Za-z][A-Za-z-]{3,}", str(raw or "")):
            low = tok.lower().strip("-")
            if len(low) >= 5 and low not in _GENERIC_CODE_WORDS:
                found.add(low)

    for st in scene_data.get("stages") or []:
        for act in st.get("actors") or []:
            pr = act.get("params") or {}
            for card in pr.get("cards") or []:
                _add_words(card.get("bad"))
                _add_words(card.get("good"))
            for tk in pr.get("tokens") or []:
                if tk.get("defect_id") or tk.get("defectId"):
                    _add_words(tk.get("text"))
                    _add_words(tk.get("good"))
            for pair in pr.get("pairs") or []:
                _add_words(pair.get("art_bad_caption"))
                _add_words(pair.get("art_good_caption"))
                for wp in (pair.get("wrong_pills") or []) + (pair.get("right_pills") or []):
                    _add_words(str(wp).split("(", 1)[0])

    comp = scene_data.get("companion_reference_table") or {}
    for row in (comp.get("rows") or [])[:12]:
        if isinstance(row, list):
            for cell in row[1:3]:
                if len(str(cell or "").split()) <= 2:
                    _add_words(cell)

    script_path = PROJECT_ROOT / "output" / "scripts_json" / f"{episode_id}.json"
    if script_path.exists():
        try:
            sc_raw = json.loads(script_path.read_text(encoding="utf-8"))
            for blk in sc_raw.get("blocks") or []:
                pl = blk.get("stage_payload") or {}
                for it in pl.get("items") or []:
                    _add_words(it.get("wrong"))
                    _add_words(it.get("right"))
                for dp in pl.get("diff_pairs") or []:
                    _add_words(dp.get("wrong"))
                    _add_words(dp.get("right"))
        except Exception:
            pass

    return sorted(found)


def _audit_v10_codebase_hygiene(
    episode_id: str,
    scene_data: dict[str, Any],
    is_custom_v10: bool = False,
) -> tuple[list[str], list[str]]:
    """Verify 0 hardcoded hex in V10 files and 0 episode literals in compiler/V10 JS."""
    hex_issues: list[str] = []
    literal_issues: list[str] = []

    v10_js_files = sorted((WEB_PLAYER_DIR / "js" / "v10").glob("*.js"))
    v10_css_file = WEB_PLAYER_DIR / "css" / "v10_stage.css"
    compiler_file = PROJECT_ROOT / "scripts" / "v10_compiler_bahasa.py"

    for path in [v10_css_file, *v10_js_files, compiler_file]:
        if not path.exists():
            continue
        txt = path.read_text(encoding="utf-8")
        hits = _HEX_RE.findall(txt)
        if hits:
            rel = path.relative_to(PROJECT_ROOT)
            hex_issues.append(f"Hardcoded hex in {rel}: {hits[:5]}")

    if is_custom_v10:
        custom_js = WEB_PLAYER_DIR / "js" / "custom_lessons" / f"{episode_id}.js"
        if custom_js.exists():
            hits = _HEX_RE.findall(custom_js.read_text(encoding="utf-8"))
            if hits:
                literal_or_hex = hits[:5]
                hex_issues.append(f"Hardcoded hex in {custom_js.name}: {literal_or_hex}")
        player_css = WEB_PLAYER_DIR / "css" / "player.css"
        if player_css.exists():
            css_txt = player_css.read_text(encoding="utf-8")
            v10_idx = css_txt.find("V10 TACTILE EDITORIAL CRAFT")
            if v10_idx != -1:
                v10_hex = _HEX_RE.findall(css_txt[v10_idx:])
                if v10_hex:
                    hex_issues.append(f"Hardcoded hex in player.css V10 section: {v10_hex[:5]}")
            comp_idx = css_txt.find("Layer 2: Modern Companion Cheat Sheet Table")
            if comp_idx != -1:
                comp_end = css_txt.find("V6.1 KINETIC", comp_idx)
                seg = css_txt[comp_idx:comp_end] if comp_end != -1 else css_txt[comp_idx:]
                comp_hex = _HEX_RE.findall(seg)
                if comp_hex:
                    hex_issues.append(f"Hardcoded hex in player.css Companion section: {comp_hex[:5]}")

    literals = _extract_episode_literals(episode_id, scene_data)
    if literals:
        patterns = [(lit, re.compile(rf"\b{re.escape(lit)}\b", re.IGNORECASE)) for lit in literals]
        for path in [compiler_file, *v10_js_files]:
            if not path.exists():
                continue
            txt = path.read_text(encoding="utf-8")
            matched = [lit for lit, pat in patterns if pat.search(txt)]
            if matched:
                rel = path.relative_to(PROJECT_ROOT)
                literal_issues.append(f"Episode literals in {rel}: {matched[:8]}")

    return hex_issues, literal_issues


def _resolve_v10_time(
    spec: Any,
    timeline: dict[str, Any],
    default_bid: str | None,
    blocks_by_id: dict[str, dict[str, Any]],
    block_words: dict[str, list[dict[str, Any]]],
    all_words: list[dict[str, Any]],
    total_dur: float,
    *,
    use_end: bool = False,
) -> float | None:
    if spec is None:
        return None
    if isinstance(spec, dict):
        if "total_end" in spec:
            return max(0.0, round(total_dur + float(spec.get("offset") or 0.0), 3))
        if "sec" in spec:
            return max(0.0, round(float(spec["sec"]), 3))
    res = _resolve_anchor_v10(
        spec,
        timeline,
        default_bid,
        blocks_by_id=blocks_by_id,
        block_words=block_words,
        all_words=all_words,
    )
    if not res.get("ok"):
        return None
    return float(res["end"] if use_end else res["start"])


def _select_v10_checkpoint_subset(
    candidates: list[dict[str, Any]],
    min_count: int = 25,
    max_count: int = 35,
    target_count: int = 32,
) -> list[dict[str, Any]]:
    """Deduplicate nearby candidates and return 25-35 evenly distributed checkpoints."""
    ordered = sorted(candidates, key=lambda c: (float(c["time"]), int(c.get("priority", 3))))
    deduped: list[dict[str, Any]] = []
    for cand in ordered:
        if not deduped:
            deduped.append(cand)
            continue
        prev = deduped[-1]
        if abs(float(cand["time"]) - float(prev["time"])) < 0.45:
            if int(cand.get("priority", 3)) < int(prev.get("priority", 3)) or (
                cand.get("is_quiz_wait") and not prev.get("is_quiz_wait")
            ):
                deduped[-1] = cand
        else:
            deduped.append(cand)

    if len(deduped) > max_count:
        mandatory = [c for c in deduped if int(c.get("priority", 3)) == 1]
        optional = [c for c in deduped if int(c.get("priority", 3)) > 1]
        if len(mandatory) > max_count:
            step = len(mandatory) / float(max_count)
            selected = [mandatory[int(i * step)] for i in range(max_count)]
        else:
            budget = max(0, target_count - len(mandatory))
            if budget == 0 or not optional:
                selected = mandatory
            elif len(optional) <= budget:
                selected = mandatory + optional
            else:
                step = len(optional) / float(budget)
                chosen_opt = [optional[min(len(optional) - 1, int(i * step))] for i in range(budget)]
                selected = mandatory + chosen_opt
        deduped = sorted(selected, key=lambda c: float(c["time"]))

    # Ensure >= min_count if a compact episode still has room
    if len(deduped) < min_count and len(deduped) >= 2:
        t_min = float(deduped[0]["time"])
        t_max = float(deduped[-1]["time"])
        extra: list[dict[str, Any]] = list(deduped)
        slots_needed = min_count - len(extra)
        for k in range(1, slots_needed + 1):
            t_fill = round(t_min + (t_max - t_min) * (k / float(slots_needed + 1)), 3)
            if all(abs(t_fill - float(x["time"])) >= 0.35 for x in extra):
                extra.append(
                    {
                        "raw_label": "stage_sample",
                        "stage_id": "",
                        "preset": "",
                        "time": t_fill,
                        "priority": 3,
                        "is_quiz_wait": False,
                    }
                )
        deduped = sorted(extra, key=lambda c: float(c["time"]))[:max_count]

    out: list[dict[str, Any]] = []
    for idx, item in enumerate(deduped, start=1):
        raw = re.sub(r"[^a-zA-Z0-9_-]+", "_", str(item.get("raw_label") or "cp")).strip("_")
        out.append(
            {
                "label": f"{idx:02d}_{raw}",
                "stage_id": item.get("stage_id") or "",
                "preset": item.get("preset") or "",
                "time": round(float(item["time"]), 3),
                "is_quiz_wait": bool(item.get("is_quiz_wait")),
            }
        )
    return out


def _build_v10_checkpoints(scene_data: dict[str, Any], timeline: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Build 25-35 generic V10 checkpoints from stages[]/cues[] or timeline blocks[] + quiz_pause."""
    tl = timeline if isinstance(timeline, dict) else {}
    total_dur = float(tl.get("duration_sec") or scene_data.get("duration_sec") or 0.0)
    qp = tl.get("quiz_pause") if isinstance(tl.get("quiz_pause"), dict) else scene_data.get("quiz_pause")
    candidates: list[dict[str, Any]] = []

    stages = scene_data.get("stages")
    if isinstance(stages, list) and stages and tl.get("blocks"):
        blocks_by_id, block_words, all_words = _build_timeline_index_v10(tl)
        stage_spans: list[dict[str, Any]] = []
        stage_block_map: dict[str, str] = {}

        for idx, st in enumerate(stages):
            sid = str(st.get("id") or f"stage-{idx + 1}")
            bid = st.get("block_id") or st.get("blockId")
            if bid:
                stage_block_map[sid] = str(bid)
            t_enter = _resolve_v10_time(st.get("enter"), tl, bid, blocks_by_id, block_words, all_words, total_dur)
            t_enter = 0.0 if t_enter is None else t_enter
            t_exit = _resolve_v10_time(st.get("exit"), tl, bid, blocks_by_id, block_words, all_words, total_dur)
            if t_exit is None:
                t_exit = max(t_enter + 2.0, total_dur)
            preset = str((st.get("layout") or {}).get("preset") or ("stinger" if st.get("type") == "stinger" else ""))
            stage_spans.append({"id": sid, "enter": t_enter, "exit": t_exit, "preset": preset, "type": st.get("type")})

            if st.get("type") == "stinger":
                mid = round((t_enter + t_exit) * 0.5, 3)
                candidates.append(
                    {"raw_label": f"{sid}_mid", "stage_id": sid, "preset": "stinger", "time": mid, "priority": 1, "is_quiz_wait": False}
                )
            else:
                t_in = round(min(max(0.0, t_exit - 0.2), t_enter + 0.45), 3)
                t_out = round(max(t_in + 0.3, t_exit - 0.25), 3)
                candidates.append(
                    {"raw_label": f"{sid}_enter", "stage_id": sid, "preset": preset, "time": t_in, "priority": 1, "is_quiz_wait": False}
                )
                candidates.append(
                    {"raw_label": f"{sid}_end", "stage_id": sid, "preset": preset, "time": t_out, "priority": 1, "is_quiz_wait": False}
                )

        def _owner_stage(t: float) -> dict[str, Any] | None:
            for sp in stage_spans:
                if sp.get("type") != "stinger" and sp["enter"] - 0.25 <= t <= sp["exit"] + 0.1:
                    return sp
            return None

        for c_idx, cue in enumerate(scene_data.get("cues") or []):
            if not isinstance(cue, dict):
                continue
            def_bid = cue.get("block_id") or cue.get("blockId") or (stage_block_map.get(str(cue.get("stage") or "")))
            c_start = _resolve_v10_time(cue.get("anchor"), tl, def_bid, blocks_by_id, block_words, all_words, total_dur)
            if c_start is None:
                continue
            c_end = _resolve_v10_time(
                cue.get("end_anchor"), tl, def_bid, blocks_by_id, block_words, all_words, total_dur, use_end=True
            )
            if c_end is None:
                c_end = c_start + float(cue.get("duration") or 0.6)
            owner = _owner_stage(c_start)
            if not owner:
                continue
            op = str(cue.get("op") or "cue")
            is_syn = bool(cue.get("synthetic"))
            t_sample = min(owner["exit"] - 0.25, max(owner["enter"] + 0.45, c_start + min(0.45, max(0.28, (c_end - c_start) * 0.5))))
            candidates.append(
                {
                    "raw_label": f"{owner['id']}_{op}_{c_idx + 1}",
                    "stage_id": owner["id"],
                    "preset": owner["preset"],
                    "time": round(t_sample, 3),
                    "priority": 3 if is_syn else 2,
                    "is_quiz_wait": False,
                }
            )
            if op == "charSurgery" and cue.get("clean") is not True:
                t_fix = min(owner["exit"] - 0.25, max(c_start + 0.5, c_end + 0.45))
                candidates.append(
                    {
                        "raw_label": f"{owner['id']}_fix_{c_idx + 1}",
                        "stage_id": owner["id"],
                        "preset": owner["preset"],
                        "time": round(t_fix, 3),
                        "priority": 2,
                        "is_quiz_wait": False,
                    }
                )

        if isinstance(qp, dict) and qp.get("start") is not None:
            qp_start = float(qp["start"])
            ans_start = float(qp.get("answer_start") or qp.get("end") or qp_start + 4.5)
            q_owner = _owner_stage(qp_start) or stage_spans[-1]
            candidates.append(
                {"raw_label": "quiz_countdown", "stage_id": q_owner["id"], "preset": q_owner["preset"], "time": round(qp_start + 0.5, 3), "priority": 1, "is_quiz_wait": True}
            )
            candidates.append(
                {"raw_label": "quiz_reveal", "stage_id": q_owner["id"], "preset": q_owner["preset"], "time": round(ans_start + 0.85, 3), "priority": 1, "is_quiz_wait": False}
            )

        last_blk = (tl.get("blocks") or [None])[-1]
        if isinstance(last_blk, dict) and last_blk.get("end") is not None:
            anc_t = round(max(0.5, float(last_blk["end"]) - 0.25), 3)
            candidates.append(
                {"raw_label": f"{last_blk.get('id', 'anchor')}_end", "stage_id": stage_spans[-1]["id"], "preset": stage_spans[-1]["preset"], "time": anc_t, "priority": 1, "is_quiz_wait": False}
            )
    else:
        # Custom V10 lesson without V10 stages[]: derive uniformly from timeline["blocks"] + quiz_pause
        blocks = list(tl.get("blocks") or [])
        for idx, blk in enumerate(blocks):
            bid = str(blk.get("id") or f"blk_{idx + 1}")
            b_start = float(blk.get("start") or 0.0)
            b_end = float(blk.get("end") or b_start)
            b_dur = max(0.0, b_end - b_start)
            if idx > 0:
                prev_end = float(blocks[idx - 1].get("end") or b_start)
                if b_start - prev_end >= 0.6:
                    candidates.append(
                        {"raw_label": f"stinger_{bid}", "stage_id": "", "preset": "stinger", "time": round((prev_end + b_start) * 0.5, 3), "priority": 1, "is_quiz_wait": False}
                    )
            t_early = round(min(max(0.0, b_end - 0.2), b_start + min(0.85, b_dur * 0.3)), 3)
            candidates.append({"raw_label": f"{bid}_early", "stage_id": "", "preset": "", "time": t_early, "priority": 2, "is_quiz_wait": False})
            if b_dur >= 6.0:
                candidates.append({"raw_label": f"{bid}_mid", "stage_id": "", "preset": "", "time": round(b_start + b_dur * 0.55, 3), "priority": 2, "is_quiz_wait": False})
            if b_dur >= 3.0:
                candidates.append({"raw_label": f"{bid}_end", "stage_id": "", "preset": "", "time": round(max(b_start + 0.4, b_end - 0.25), 3), "priority": 2, "is_quiz_wait": False})

        if isinstance(qp, dict) and qp.get("start") is not None:
            qp_start = float(qp["start"])
            ans_start = float(qp.get("answer_start") or qp.get("end") or qp_start + 4.5)
            candidates.append({"raw_label": "quiz_countdown", "stage_id": "", "preset": "quiz_v10_stage", "time": round(qp_start + 0.5, 3), "priority": 1, "is_quiz_wait": True})
            candidates.append({"raw_label": "quiz_reveal", "stage_id": "", "preset": "quiz_v10_stage", "time": round(ans_start + 0.85, 3), "priority": 1, "is_quiz_wait": False})

        if blocks:
            last_b = blocks[-1]
            candidates.append(
                {"raw_label": f"{last_b.get('id', 'anchor')}_end", "stage_id": "", "preset": "quiz_v10_stage", "time": round(max(0.5, float(last_b.get("end") or total_dur) - 0.2), 3), "priority": 1, "is_quiz_wait": False}
            )

    return _select_v10_checkpoint_subset(candidates, min_count=25, max_count=35, target_count=32)


_JS_AUDIT_CHECKPOINT = r"""
(spec) => {
  const stage = document.getElementById("virtual-stage");
  const activeZone = document.getElementById("active-zone");
  const quizOverlay = document.getElementById("quiz-overlay");
  const playerShell = document.getElementById("player-shell");
  const controlsBar = document.getElementById("controls-bar");
  const sr = stage.getBoundingClientRect();
  const scale = sr.width / 1280.0;

  function toVirtual(rect) {
    return {
      x1: (rect.left - sr.left) / scale,
      y1: (rect.top - sr.top) / scale,
      x2: (rect.right - sr.left) / scale,
      y2: (rect.bottom - sr.top) / scale,
      w: rect.width / scale,
      h: rect.height / scale,
    };
  }

  function isVisible(el) {
    if (!el) return false;
    const cs = window.getComputedStyle(el);
    if (cs.display === "none" || cs.visibility === "hidden" || parseFloat(cs.opacity) < 0.05) {
      return false;
    }
    const r = el.getBoundingClientRect();
    return r.width > 1 && r.height > 1;
  }

  function intersectArea(a, b) {
    const ix = Math.max(0, Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1));
    const iy = Math.max(0, Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1));
    return ix * iy;
  }

  const violations = [];
  const metrics = {
    maxY2: 0,
    minX1: 1280,
    maxX2: 0,
    checkedElements: 0,
    textOverflowCount: 0,
    overlapCount: 0,
  };

  // 1. Check active HTML scene layers
  const sceneLayers = activeZone ? Array.from(activeZone.querySelectorAll(".sp-scene-layer")) : [];
  const visibleLayers = sceneLayers.filter((l) => isVisible(l));

  const leafBoxes = [];
  visibleLayers.forEach((layer) => {
    const selectors = ".sp-scene-head, .sp-card, .sp-quote-box, .sp-formula-card, .sp-table-wrap, .sp-kinetic-strip, .sp-svg-slot, .sp-quiz-left-svg-wrap, .sp-chapter-card, .sp-end-card, .sp-katex-row, .sp-syntax-row, .sp-split-panel, .sp-visual-frame, .sp-forum-post, .sp-tone-box";
    const els = Array.from(layer.querySelectorAll(selectors));
    els.forEach((el) => {
      if (!isVisible(el)) return;
      const vb = toVirtual(el.getBoundingClientRect());
      metrics.checkedElements += 1;
      metrics.maxY2 = Math.max(metrics.maxY2, vb.y2);
      metrics.minX1 = Math.min(metrics.minX1, vb.x1);
      metrics.maxX2 = Math.max(metrics.maxX2, vb.x2);

      if (vb.y2 > 585.5) {
        violations.push(`Bottom Safe Zone overflow: ${el.className} y2=${vb.y2.toFixed(1)} > 585`);
      }
      if (vb.x1 < 19.5 || vb.x2 > 1260.5) {
        violations.push(`Horizontal clip: ${el.className} x=[${vb.x1.toFixed(1)}, ${vb.x2.toFixed(1)}]`);
      }

      // Check text clipping inside card/container
      if (el.clientHeight > 0 && el.scrollHeight > el.clientHeight + 2) {
        metrics.textOverflowCount += 1;
        violations.push(`Text vertical clip: ${el.className} scrollH=${el.scrollHeight} > clientH=${el.clientHeight}`);
      }
      if (el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 2) {
        metrics.textOverflowCount += 1;
        violations.push(`Text horizontal clip: ${el.className} scrollW=${el.scrollWidth} > clientW=${el.clientWidth}`);
      }

      // Verify bespoke SVG inside slot actually rendered geometry
      if (el.classList.contains("sp-svg-slot") || el.classList.contains("sp-quiz-left-svg-wrap")) {
        const innerSvg = el.querySelector("svg");
        const shapes = innerSvg ? innerSvg.querySelectorAll("path, rect, circle, ellipse, polygon, polyline, line, text").length : 0;
        if (!innerSvg || shapes === 0) {
          violations.push(`Empty/missing SVG inside ${el.className}`);
        }
      }

      // Record independent boxes (skip parent container if checking children separately)
      if (!el.classList.contains("sp-scene-head")) {
        leafBoxes.push({ name: el.className, box: vb, el });
      }
    });
  });

  // Check pairwise overlaps among independent HTML boxes (exclude ancestor-descendant pairs)
  for (let i = 0; i < leafBoxes.length; i++) {
    for (let j = i + 1; j < leafBoxes.length; j++) {
      if (leafBoxes[i].el.contains(leafBoxes[j].el) || leafBoxes[j].el.contains(leafBoxes[i].el)) continue;
      const area = intersectArea(leafBoxes[i].box, leafBoxes[j].box);
      if (area > 4.0) {
        metrics.overlapCount += 1;
        violations.push(`Card overlap (${area.toFixed(1)}px2): '${leafBoxes[i].name}' vs '${leafBoxes[j].name}'`);
      }
    }
  }

  // 2. Check visible SVG scenes inside #camera-rig
  const svgScenes = Array.from(document.querySelectorAll("#camera-rig .sp-svg-scene"));
  svgScenes.forEach((sg) => {
    if (!isVisible(sg)) return;
    const primitives = Array.from(sg.querySelectorAll("path, rect, circle, ellipse, polygon, polyline, line, text"));
    let uX1 = Infinity, uY1 = Infinity, uX2 = -Infinity, uY2 = -Infinity;
    let visCount = 0;
    primitives.forEach((el) => {
      if (!isVisible(el)) return;
      const er = el.getBoundingClientRect();
      if (er.width <= 0.5 && er.height <= 0.5) return;
      const vb = toVirtual(er);
      visCount += 1;
      uX1 = Math.min(uX1, vb.x1);
      uY1 = Math.min(uY1, vb.y1);
      uX2 = Math.max(uX2, vb.x2);
      uY2 = Math.max(uY2, vb.y2);
    });
    if (visCount === 0) return;

    metrics.checkedElements += visCount;
    metrics.maxY2 = Math.max(metrics.maxY2, uY2);
    metrics.minX1 = Math.min(metrics.minX1, uX1);
    metrics.maxX2 = Math.max(metrics.maxX2, uX2);
    if (uY2 > 585.5) {
      violations.push(`SVG scene Bottom Safe Zone overflow: ${sg.id} y2=${uY2.toFixed(1)} > 585`);
    }
    if (uX1 < 19.5 || uX2 > 1260.5) {
      violations.push(`SVG scene horizontal clip: ${sg.id} x=[${uX1.toFixed(1)}, ${uX2.toFixed(1)}]`);
    }

    // step_funnel left SVG vs right HTML cards 0% overlap
    if (spec.template === "step_funnel") {
      const funnelCards = activeZone?.querySelector(`#html-${spec.id} .sp-funnel-cards`);
      if (funnelCards && isVisible(funnelCards)) {
        const fcVb = toVirtual(funnelCards.getBoundingClientRect());
        const area = intersectArea({ x1: uX1, y1: uY1, x2: uX2, y2: uY2 }, fcVb);
        if (area > 2.0) {
          metrics.overlapCount += 1;
          violations.push(`step_funnel left SVG overlaps right HTML cards (${area.toFixed(1)}px2)`);
        }
      }
    }
  });

  // 3. Check #quiz-overlay when active
  if (quizOverlay && isVisible(quizOverlay)) {
    const qVb = toVirtual(quizOverlay.getBoundingClientRect());
    metrics.maxY2 = Math.max(metrics.maxY2, qVb.y2);
    metrics.minX1 = Math.min(metrics.minX1, qVb.x1);
    metrics.maxX2 = Math.max(metrics.maxX2, qVb.x2);
    if (qVb.y2 > 585.5) {
      violations.push(`quiz-overlay Bottom Safe Zone overflow: y2=${qVb.y2.toFixed(1)} > 585`);
    }
    if (qVb.x1 < 19.5 || qVb.x2 > 1260.5) {
      violations.push(`quiz-overlay horizontal clip: x=[${qVb.x1.toFixed(1)}, ${qVb.x2.toFixed(1)}]`);
    }

    // Check quiz left vs right 0% overlap
    const leftSvgWrap = activeZone?.querySelector(`#html-${spec.id} .sp-quiz-left-svg-wrap`);
    const leftSvg = document.getElementById(`svg-${spec.id}`);
    const leftHtml = activeZone?.querySelector(`#html-${spec.id} .sp-quiz-left-panel`);
    const leftEl = (leftSvgWrap && isVisible(leftSvgWrap)) ? leftSvgWrap : ((leftHtml && isVisible(leftHtml)) ? leftHtml : ((leftSvg && isVisible(leftSvg)) ? leftSvg : null));
    if (leftEl) {
      const lVb = toVirtual(leftEl.getBoundingClientRect());
      const area = intersectArea(lVb, qVb);
      if (area > 2.0) {
        metrics.overlapCount += 1;
        violations.push(`quiz_split left panel overlaps right quiz-overlay (${area.toFixed(1)}px2)`);
      }
    }

    // Check internal quiz cards overflow & pairwise overlap
    const qCards = Array.from(quizOverlay.querySelectorAll(".quiz-premise-row, .quiz-question-box, .quiz-option-card, .quiz-answer-banner, .quiz-wait-bar"));
    const visQCards = [];
    qCards.forEach((el) => {
      if (!isVisible(el)) return;
      const vb = toVirtual(el.getBoundingClientRect());
      metrics.checkedElements += 1;
      if (vb.y2 > 585.5) {
        violations.push(`Quiz card overflow y2=${vb.y2.toFixed(1)} > 585 (${el.id || el.className})`);
      }
      if (el.clientHeight > 0 && el.scrollHeight > el.clientHeight + 2) {
        metrics.textOverflowCount += 1;
        violations.push(`Quiz text clip (${el.id || el.className}): scrollH=${el.scrollHeight} > clientH=${el.clientHeight}`);
      }
      visQCards.push({ name: el.id || el.className, box: vb });
    });
    if (spec.expectedQuizOpts && spec.isQuizWait) {
      const visOptCount = visQCards.filter((c) => c.name.startsWith("quiz-opt-")).length;
      if (visOptCount < spec.expectedQuizOpts) {
        violations.push(`Quiz option count mismatch at wait checkpoint: visible=${visOptCount} < expected=${spec.expectedQuizOpts}`);
      }
    }
    for (let i = 0; i < visQCards.length; i++) {
      for (let j = i + 1; j < visQCards.length; j++) {
        const area = intersectArea(visQCards[i].box, visQCards[j].box);
        if (area > 4.0) {
          metrics.overlapCount += 1;
          violations.push(`Quiz cards overlap (${area.toFixed(1)}px2): '${visQCards[i].name}' vs '${visQCards[j].name}'`);
        }
      }
    }
  }

  // 4. Mobile & Viewport layout metrics
  const controlsHeight = controlsBar ? controlsBar.getBoundingClientRect().height : 0;
  const docScrollW = document.documentElement.scrollWidth;
  const docClientW = document.documentElement.clientWidth;
  const playerScrollW = playerShell ? playerShell.scrollWidth : 0;
  const playerClientW = playerShell ? playerShell.clientWidth : 0;

  return {
    violations,
    metrics: {
      ...metrics,
      maxY2: Number(metrics.maxY2.toFixed(1)),
      minX1: Number(metrics.minX1.toFixed(1)),
      maxX2: Number(metrics.maxX2.toFixed(1)),
      controlsHeight: Number(controlsHeight.toFixed(1)),
      docHorizontalOverflow: docScrollW > docClientW + 1,
      playerHorizontalOverflow: playerScrollW > playerClientW + 1,
    },
  };
}
"""


_JS_CAPTURE_LIVENESS = """
(spec) => {
  const sid = spec.id;
  const roots = [
    document.getElementById(`html-${sid}`),
    document.getElementById(`svg-${sid}`),
  ].filter(Boolean);
  if (spec.template === "quiz_split") {
    const qo = document.getElementById("quiz-overlay");
    if (qo) roots.push(qo);
  }
  const snap = [];
  for (const r of roots) {
    const priorityNodes = Array.from(
      r.querySelectorAll(".sp-prop-svg, .sp-prop-svg [data-part], .sp-card, .sp-tree-branch, .sp-morph-row, .sp-diff-pair, .sp-read-word, .sp-char-tile, .sp-surg-token-v7, .quiz-option-card, .quiz-answer-banner")
    );
    const otherNodes = [r, ...Array.from(r.querySelectorAll("*")).filter((n) => !n.classList.contains("sp-char") || n.dataset.spot === "1")];
    const nodes = [...priorityNodes, ...otherNodes];
    for (let i = 0; i < nodes.length && snap.length < 260; i++) {
      const el = nodes[i];
      const cs = window.getComputedStyle(el);
      const cls = typeof el.className === "string" ? el.className : (el.className?.baseVal || "");
      snap.push([
        cs.transform,
        cs.opacity,
        cs.color,
        cs.backgroundColor,
        cs.borderColor,
        cs.strokeDashoffset,
        cs.boxShadow,
        el.getAttribute("transform") || "",
        el.getAttribute("cx") || "",
        el.getAttribute("cy") || "",
        cls,
        el.textContent && el.id === "quiz-ring-num" ? el.textContent : "",
      ].join("|"));
    }
  }
  const tl = window.__skolacePlayer && window.__skolacePlayer.masterTl;
  let activeTweens = 0;
  if (tl && typeof tl.getChildren === "function") {
    const tA = spec.tA;
    const tB = spec.tB;
    const kids = tl.getChildren(true, true, false);
    for (const tw of kids) {
      const s = typeof tw.startTime === "function" ? tw.startTime() : 0;
      const d = typeof tw.duration === "function" ? tw.duration() : 0;
      if (d > 0.05 && s < tB && (s + d) > tA) {
        activeTweens += 1;
      }
    }
  }
  return { snap, activeTweens };
}
"""


def _audit_choreography_sync(scene_data: dict[str, Any]) -> tuple[bool, list[str]]:
    """Verify audio-synced item and cue timestamps stay within each scene's span."""
    issues: list[str] = []
    for s in scene_data.get("scenes", []):
        tpl = s.get("template")
        if tpl in ("chapter_stinger", "end_card"):
            continue
        sid = s.get("id", tpl)
        t0 = float(s.get("start", 0.0))
        t1 = float(s.get("end", t0))
        d = s.get("data") or {}
        for key in ("cards", "rows", "steps", "markers", "nodes", "slots", "actions", "branches", "morph_parts"):
            items = d.get(key)
            if isinstance(items, list):
                for idx, it in enumerate(items):
                    if isinstance(it, dict) and it.get("at") is not None:
                        at_val = float(it["at"])
                        if at_val < t0 - 0.1 or at_val > t1 + 0.1:
                            issues.append(f"[{sid}.{key}[{idx}]] at={at_val:.2f}s di luar [{t0:.2f}, {t1:.2f}]")
        cues = d.get("cues")
        if isinstance(cues, dict):
            for ck, cv in cues.items():
                if isinstance(cv, (int, float)):
                    if float(cv) < t0 - 0.1 or float(cv) > t1 + 0.1:
                        issues.append(f"[{sid}.cues.{ck}] {cv:.2f}s di luar [{t0:.2f}, {t1:.2f}]")
    return len(issues) == 0, issues


def _audit_v8_density(scene_data: dict[str, Any]) -> tuple[bool, list[str], dict[str, Any]]:
    """Verify V8 action density >= 55 per episode and max gap between actions <= 3.5s during speech."""
    issues: list[str] = []
    total_actions = 0
    max_gap = 0.0
    max_gap_scene = ""

    for s in scene_data.get("scenes", []):
        tpl = s.get("template")
        if tpl in ("chapter_stinger", "end_card"):
            continue
        sid = s.get("id", tpl)
        t0 = float(s.get("start", 0.0))
        t1 = float(s.get("end", t0))
        d = s.get("data") or {}
        acts = list(d.get("actions") or [])
        total_actions += len(acts)
        # Skip quiz countdown pause window when computing active speech gap
        qp = d.get("quiz_pause") if isinstance(d.get("quiz_pause"), dict) else None
        qp_start = float(qp["start"]) if qp and "start" in qp else None
        qp_end = float(qp["end"]) if qp and "end" in qp else None

        times = sorted(float(a["at"]) for a in acts if isinstance(a, dict) and "at" in a)
        pts = [t0] + times + [t1]
        for i in range(len(pts) - 1):
            a_t, b_t = pts[i], pts[i + 1]
            # Subtract mandatory quiz pause duration (e.g. 4.5s) if gap spans the pause
            effective_gap = b_t - a_t
            if qp_start is not None and qp_end is not None and a_t <= qp_start + 0.3 and b_t >= qp_end - 0.3:
                effective_gap -= max(0.0, qp_end - qp_start)
            if effective_gap > max_gap:
                max_gap = effective_gap
                max_gap_scene = sid

    if total_actions < 55:
        issues.append(f"V8 total actions {total_actions} < 55")
    if max_gap > 3.5:
        issues.append(f"V8 max speech action gap {max_gap:.2f}s > 3.50s (pada {max_gap_scene})")

    return len(issues) == 0, issues, {
        "total_actions": total_actions,
        "max_gap_sec": round(max_gap, 3),
        "max_gap_scene": max_gap_scene,
    }


def _audit_viewport(
    browser,
    base_url: str,
    subbab_id: str,
    scene_data: dict[str, Any],
    vp_name: str,
    width: int,
    height: int,
    pseudo_fullscreen: bool,
    save_screenshots: bool,
) -> dict[str, Any]:
    context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
    page = context.new_page()

    console_errors: list[str] = []
    console_warnings: list[str] = []
    page_errors: list[str] = []
    failed_requests: list[str] = []

    def on_console(msg):
        if msg.type == "error":
            console_errors.append(msg.text)
        elif msg.type == "warning":
            console_warnings.append(msg.text)

    def on_request_failed(req):
        # Chromium cancels internal blob: media range reads on rapid seekTo() scrubbing
        if req.url.startswith("blob:") and req.failure == "net::ERR_ABORTED":
            return
        failed_requests.append(f"{req.url}: {req.failure}")

    page.on("console", on_console)
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on("requestfailed", on_request_failed)

    url = f"{base_url}/?lesson={subbab_id}"
    page.goto(url, wait_until="networkidle", timeout=30000)
    page.wait_for_function("() => Boolean(window.__skolacePlayer && window.__skolacePlayer.masterTl)", timeout=15000)
    page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")

    if pseudo_fullscreen:
        page.evaluate(
            """() => {
              const ps = document.getElementById("player-shell");
              if (ps) ps.classList.add("is-pseudo-fullscreen");
              document.body.classList.add("sp-no-scroll");
              window.__skolacePlayer.updateStageScale();
            }"""
        )
        page.wait_for_timeout(120)

    page.evaluate("() => window.__skolacePlayer.autoFit && window.__skolacePlayer.autoFit()")
    page.wait_for_timeout(80)

    checkpoints = _build_checkpoints(scene_data)
    scenes_by_id = {s["id"]: s for s in scene_data.get("scenes", [])}
    checkpoint_results: list[dict[str, Any]] = []
    all_violations: list[str] = []

    shot_dir = QA_SCREENSHOTS_DIR / subbab_id / vp_name
    if save_screenshots:
        shot_dir.mkdir(parents=True, exist_ok=True)

    for cp in checkpoints:
        scene_id_prefix = cp["label"].rsplit("_", 1)[0]
        scene_meta = scenes_by_id.get(scene_id_prefix, {"id": scene_id_prefix, "template": cp["template"]})
        expected_opts = None
        if cp["template"] == "quiz_split":
            variant = (scene_meta.get("data") or {}).get("variant", "2opt")
            expected_opts = 5 if variant == "ds_5opt" else (4 if variant == "pq_4opt" else 2)

        page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", cp["time"])
        page.wait_for_timeout(120)

        res = page.evaluate(
            _JS_AUDIT_CHECKPOINT,
            {
                "id": scene_meta["id"],
                "template": cp["template"],
                "expectedQuizOpts": expected_opts,
                "isQuizWait": cp["label"].endswith("_countdown"),
            },
        )
        cp_violations = list(res["violations"])
        m = res["metrics"]

        if pseudo_fullscreen:
            if m["controlsHeight"] > 56.5:
                cp_violations.append(f"Mobile controls bar height {m['controlsHeight']}px > 56px")
            if m["docHorizontalOverflow"] or m["playerHorizontalOverflow"]:
                cp_violations.append("Horizontal scroll overflow detected on mobile 800x360")

        if save_screenshots:
            shot_target = page.locator("#player-shell")
            shot_target.screenshot(path=str(shot_dir / f"{cp['label']}.png"))

        all_violations.extend([f"[{cp['label']}] {v}" for v in cp_violations])
        checkpoint_results.append(
            {
                "label": cp["label"],
                "template": cp["template"],
                "time": cp["time"],
                "pass": len(cp_violations) == 0,
                "violations": cp_violations,
                "metrics": m,
            }
        )

    # Liveness Gate (desktop): verify no static dead zones across early/mid/late scene windows
    liveness_windows: list[dict[str, Any]] = []
    liveness_issues: list[str] = []
    if not pseudo_fullscreen:
        for s in scene_data.get("scenes", []):
            tpl = s.get("template")
            if tpl in ("chapter_stinger", "end_card"):
                continue
            sid = s["id"]
            t0 = float(s["start"])
            t1 = float(s["end"])
            dur = max(1.0, t1 - t0)
            if dur < 2.2:
                continue
            for frac in (0.22, 0.52, 0.78):
                t_a = round(max(t0 + 0.3, min(t1 - 1.7, t0 + dur * frac)), 3)
                t_b = round(min(t1 - 0.25, t_a + 1.4), 3)
                if t_b - t_a < 0.5:
                    continue
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", t_a)
                page.wait_for_timeout(45)
                snap_a = page.evaluate(_JS_CAPTURE_LIVENESS, {"id": sid, "template": tpl, "tA": t_a, "tB": t_b})
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", t_b)
                page.wait_for_timeout(45)
                snap_b = page.evaluate(_JS_CAPTURE_LIVENESS, {"id": sid, "template": tpl, "tA": t_a, "tB": t_b})

                arr_a = snap_a.get("snap", [])
                arr_b = snap_b.get("snap", [])
                n_cmp = min(len(arr_a), len(arr_b))
                deltas = sum(1 for i in range(n_cmp) if arr_a[i] != arr_b[i])
                alive = deltas > 0
                liveness_windows.append(
                    {
                        "scene": sid,
                        "template": tpl,
                        "t_a": t_a,
                        "t_b": t_b,
                        "deltas": deltas,
                        "active_tweens": snap_b.get("activeTweens", 0),
                        "alive": alive,
                    }
                )
                if not alive:
                    msg = f"[liveness-gate] Frame statis pada {sid} ({t_a:.2f}s -> {t_b:.2f}s, deltas=0, tweens={snap_b.get('activeTweens', 0)})"
                    liveness_issues.append(msg)
                    all_violations.append(msg)

    # Check Layer 2 Companion Cheat Sheet Table (desktop non-fullscreen)
    comp_data = scene_data.get("companion_reference_table")
    if isinstance(comp_data, dict) and comp_data.get("rows") and not pseudo_fullscreen:
        comp_rows = comp_data.get("rows") or []
        comp_res = page.evaluate(
            """(expectedCount) => {
              const sec = document.getElementById("companion-sheet-section");
              if (!sec || sec.hidden) return { ok: false, reason: "companion-sheet-section hidden or missing" };
              const trs = sec.querySelectorAll("#companion-tbody tr").length;
              if (trs !== expectedCount) return { ok: false, reason: `row count mismatch ${trs} != ${expectedCount}` };
              const searchWrap = document.getElementById("companion-search-wrap");
              const searchInput = document.getElementById("companion-search-input");
              if (expectedCount > 20 && (!searchWrap || searchWrap.hidden)) {
                return { ok: false, reason: "companion search bar hidden despite > 20 rows" };
              }
              return { ok: true, rows: trs, hasSearch: Boolean(searchWrap && !searchWrap.hidden) };
            }""",
            len(comp_rows),
        )
        if not comp_res.get("ok"):
            all_violations.append(f"Companion table check failed: {comp_res.get('reason')}")

    # Quick 4-theme switch check
    theme_ok = True
    for th in THEMES:
        page.evaluate("(t) => window.__skolacePlayer.setTheme(t)", th)
        page.wait_for_timeout(40)
        applied = page.evaluate("() => document.getElementById('player-shell')?.getAttribute('data-theme')")
        if applied != th:
            theme_ok = False
            all_violations.append(f"Theme switch failed for '{th}' (got '{applied}')")
    page.evaluate("() => window.__skolacePlayer.setTheme('light')")

    context.close()

    vp_pass = (
        len(console_errors) == 0
        and len(console_warnings) == 0
        and len(page_errors) == 0
        and len(failed_requests) == 0
        and len(all_violations) == 0
        and theme_ok
    )

    return {
        "viewport": f"{width}x{height}",
        "name": vp_name,
        "pseudo_fullscreen": pseudo_fullscreen,
        "pass": vp_pass,
        "console_errors": console_errors,
        "console_warnings": console_warnings,
        "page_errors": page_errors,
        "failed_requests": failed_requests,
        "theme_switch_ok": theme_ok,
        "violation_count": len(all_violations),
        "violations": all_violations,
        "liveness": {
            "checked": len(liveness_windows),
            "alive": sum(1 for w in liveness_windows if w["alive"]),
            "ok": len(liveness_issues) == 0,
            "issues": liveness_issues,
            "windows": liveness_windows,
        },
        "checkpoints": checkpoint_results,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Automated Playwright QA Gate V3 for SkolAce Web Player.")
    parser.add_argument("--episode", help="Audit single or comma-separated episode_id")
    parser.add_argument("--subbab", help="Alias for --episode (legacy single ID)")
    parser.add_argument("--batch", help="Audit all episodes in batch_id")
    parser.add_argument("--samples", action="store_true", help="Audit 6 V3 sample episodes")
    parser.add_argument("--screenshots", action="store_true", help="Save PNG screenshots per scene")
    parser.add_argument("--no-csv-update", action="store_true", help="Do not update status_qa in master_produksi_v3.csv")
    return parser.parse_args()


def _launch_browser(p):
    for kwargs in (
        {"headless": True},
        {"headless": True, "channel": "chrome"},
        {"headless": True, "channel": "msedge"},
    ):
        try:
            return p.chromium.launch(**kwargs)
        except Exception:
            continue
    return p.chromium.launch(headless=True)


def _audit_prop_variety(scene_data: dict[str, Any]) -> tuple[bool, list[str], dict[str, Any]]:
    """Verify sufficient unique SVG props and no two consecutive scenes use the same prop."""
    scene_props: list[dict[str, Any]] = []
    unique_props: set[str] = set()
    prev_primary: str | None = None
    issues: list[str] = []

    default_template_props = {
        "story_flow": "cafe_neon_scene",
        "bridge_diagram": "cracking_bridge",
        "scale_line": "number_line_hop",
        "balance_scale": "tipping_balance",
        "quiz_split": "quiz_context_badge",
    }

    for s in scene_data.get("scenes", []):
        tpl = s.get("template")
        if tpl in ("chapter_stinger", "end_card"):
            continue
        d = s.get("data") or {}
        if isinstance(d.get("svg_props"), list) and d["svg_props"]:
            for p in d["svg_props"]:
                unique_props.add(str(p))
            primary = "+".join(str(p) for p in d["svg_props"])
            scene_props.append({"id": s.get("id"), "template": tpl, "props": d["svg_props"]})
        else:
            explicit_prop = d.get("svg_prop") or d.get("svg_preset") or d.get("preset")
            if not explicit_prop and tpl == "venn_logic":
                explicit_prop = "paradox_clash" if d.get("mode") == "implication" else "venn_glow"
            if not explicit_prop and tpl in default_template_props:
                explicit_prop = default_template_props[tpl]

            if explicit_prop:
                p_str = str(explicit_prop)
                if p_str == "quiz_context_badge" and (d.get("svg_preset") or d.get("left_mode")):
                    p_str = f"quiz_context_badge:{d.get('svg_preset') or d.get('left_mode')}"
            elif d.get("variant"):
                p_str = f"{tpl}:{d['variant']}"
            else:
                p_str = str(tpl)

            unique_props.add(p_str)
            primary = p_str
            scene_props.append({"id": s.get("id"), "template": tpl, "variant": d.get("variant"), "props": [p_str]})

        if prev_primary is not None and primary == prev_primary:
            issues.append(f"Adegan berurutan memakai prop sama: '{primary}' pada {s.get('id')}")
        prev_primary = primary

    content_scenes = [s for s in scene_data.get("scenes", []) if s.get("template") not in ("chapter_stinger", "end_card")]
    min_required = 3 if (scene_data.get("episode_id") or len(content_scenes) <= 5) else 5
    if len(unique_props) < min_required:
        issues.append(f"Variasi prop/template kurang dari {min_required} ({len(unique_props)}: {sorted(unique_props)})")

    return len(issues) == 0, issues, {
        "unique_count": len(unique_props),
        "unique_props": sorted(unique_props),
        "per_scene": scene_props,
    }


_JS_AUDIT_V10_STAGE = r"""
(spec) => {
  const stage = document.getElementById("virtual-stage");
  const activeZone = document.getElementById("active-zone");
  const quizOverlay = document.getElementById("quiz-overlay");
  const playerShell = document.getElementById("player-shell");
  const controlsBar = document.getElementById("controls-bar");
  const sr = stage.getBoundingClientRect();
  const scale = sr.width / 1280.0;

  function toVirtual(rect) {
    return {
      x1: (rect.left - sr.left) / scale,
      y1: (rect.top - sr.top) / scale,
      x2: (rect.right - sr.left) / scale,
      y2: (rect.bottom - sr.top) / scale,
      w: rect.width / scale,
      h: rect.height / scale,
    };
  }

  function isVisible(el) {
    if (!el) return false;
    const cs = window.getComputedStyle(el);
    if (cs.display === "none" || cs.visibility === "hidden" || parseFloat(cs.opacity) < 0.05) {
      return false;
    }
    const r = el.getBoundingClientRect();
    return r.width > 1 && r.height > 1;
  }

  function intersectArea(a, b) {
    const ix = Math.max(0, Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1));
    const iy = Math.max(0, Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1));
    return ix * iy;
  }

  const violations = [];
  const metrics = {
    minY1: 720,
    maxY2: 0,
    minX1: 1280,
    maxX2: 0,
    checkedElements: 0,
    textOverflowCount: 0,
    overlapCount: 0,
  };

  const stages = activeZone
    ? Array.from(activeZone.querySelectorAll(".sp-v10-stage, .sp-v10-stinger")).filter(isVisible)
    : [];
  const leafBoxes = [];
  const reservedSlots = {};

  stages.forEach((st) => {
    const stCs = window.getComputedStyle(st);
    const stageSettled = parseFloat(stCs.opacity) >= 0.98;
    const stageId = st.getAttribute("data-stage-id") || st.id || "stage";
    const geomSels = ".v10-card, .sp-v10-head, .sp-v10-tax-foot";

    Array.from(st.querySelectorAll(geomSels)).forEach((el) => {
      if (!isVisible(el)) return;
      const vb = toVirtual(el.getBoundingClientRect());
      metrics.checkedElements += 1;
      metrics.minY1 = Math.min(metrics.minY1, vb.y1);
      metrics.maxY2 = Math.max(metrics.maxY2, vb.y2);
      metrics.minX1 = Math.min(metrics.minX1, vb.x1);
      metrics.maxX2 = Math.max(metrics.maxX2, vb.x2);

      if (vb.y1 < 59.5) {
        violations.push(`Top Active Zone overflow: ${el.id || el.className} y1=${vb.y1.toFixed(1)} < 60`);
      }
      if (vb.y2 > 585.5) {
        violations.push(`Bottom overflow: ${el.id || el.className} y2=${vb.y2.toFixed(1)} > 585`);
      }
      if (vb.x1 < 19.5 || vb.x2 > 1260.5) {
        violations.push(`Horizontal clip: ${el.id || el.className} x=[${vb.x1.toFixed(1)}, ${vb.x2.toFixed(1)}]`);
      }
      if (!el.classList.contains("sp-v10-head")) {
        leafBoxes.push({ name: el.id || el.className, box: vb, el });
      }
    });

    // Strict scroll overflow check (0 clipped cards/content elements, tolerance +4px)
    // Note: .sp-v10-insp-pane checks visible inspector panes directly so hidden offscreen x-translated panes don't inflate .sp-v10-inspector scrollWidth.
    const clipSels = ".v10-card, .sp-v10-insp-pane, .sp-v10-head, .sp-v10-tax-foot, .sp-v10-pill, .sp-v10-quiz-row, .sp-v10-anchor-rule, .sp-v10-trap-card, .sp-v10-trik-card, .sp-v10-chamber, .sp-v10-tax-slot, .sp-v10-stinger-card, .sp-v10-hook-foot";
    Array.from(st.querySelectorAll(clipSels)).forEach((el) => {
      if (!isVisible(el)) return;
      if (parseFloat(window.getComputedStyle(el).opacity) < 0.5) return;
      if (el.clientHeight > 0 && el.scrollHeight > el.clientHeight + 4) {
        metrics.textOverflowCount += 1;
        violations.push(`Text vertical clip: ${el.id || el.className} scrollH=${el.scrollHeight} > clientH=${el.clientHeight}`);
      }
      if (!el.classList.contains("sp-v10-inspector") && el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 4) {
        metrics.textOverflowCount += 1;
        violations.push(`Text horizontal clip: ${el.id || el.className} scrollW=${el.scrollWidth} > clientW=${el.clientWidth}`);
      }
    });

    // Font size audit (>= 15.5px normal text, >= 14px pills)
    Array.from(st.querySelectorAll("*")).forEach((el) => {
      if (!isVisible(el)) return;
      if (el.children.length > 0 && !el.classList.contains("sp-ink-line")) return;
      if (!el.textContent || !el.textContent.trim()) return;
      const fs = parseFloat(window.getComputedStyle(el).fontSize);
      const isPill = el.classList.contains("sp-v10-pill") || Boolean(el.closest && el.closest(".sp-v10-pill"));
      const minFs = isPill ? 14.0 : 15.5;
      if (Number.isFinite(fs) && fs < minFs) {
        violations.push(`Small font (${fs.toFixed(1)}px < ${minFs}px): '${el.textContent.trim().slice(0, 30)}'`);
      }
    });

    // Capture visible reserved slots keyed by (stageId, slotId)
    if (stageSettled) {
      const slotNodes = Array.from(st.querySelectorAll(".sp-reserved-slot, [data-slot-id]:not(.sp-v10-surg-slot)"));
      slotNodes.forEach((sl, idx) => {
        const slCs = window.getComputedStyle(sl);
        const op = parseFloat(slCs.opacity);
        if (slCs.display === "none" || slCs.visibility === "hidden" || op < 0.2) return;
        const r = sl.getBoundingClientRect();
        if (r.width <= 1 || r.height <= 1) return;
        const vb = toVirtual(r);
        const slotId = sl.getAttribute("data-slot-id") || sl.id || `slot-${idx + 1}`;
        const key = `${stageId}::${slotId}`;
        reservedSlots[key] = {
          stageId,
          slotId,
          settled: op >= 0.98,
          x1: Math.round(vb.x1),
          y1: Math.round(vb.y1),
          w: Math.round(vb.w),
          h: Math.round(vb.h),
        };
      });
    }
  });

  // Pairwise card overlap
  for (let i = 0; i < leafBoxes.length; i++) {
    for (let j = i + 1; j < leafBoxes.length; j++) {
      if (leafBoxes[i].el.contains(leafBoxes[j].el) || leafBoxes[j].el.contains(leafBoxes[i].el)) continue;
      const area = intersectArea(leafBoxes[i].box, leafBoxes[j].box);
      if (area > 4.0) {
        metrics.overlapCount += 1;
        violations.push(`Card overlap (${area.toFixed(1)}px2): '${leafBoxes[i].name}' vs '${leafBoxes[j].name}'`);
      }
    }
  }

  // Optional directional crate vs trajectory arc collision check
  const dirKan = document.getElementById("dir-slot-kan");
  if (dirKan && isVisible(dirKan)) {
    const crateEl = dirKan.querySelector('[data-part="moving-crate"]');
    const arcEl = dirKan.querySelector('path[stroke-dasharray]');
    if (crateEl && arcEl && isVisible(crateEl) && isVisible(arcEl)) {
      const cVb = toVirtual(crateEl.getBoundingClientRect());
      const aVb = toVirtual(arcEl.getBoundingClientRect());
      const overlap = intersectArea(cVb, aVb);
      if (overlap > 1.0) {
        metrics.overlapCount += 1;
        violations.push(`Directional crate overlaps trajectory arc (${overlap.toFixed(1)}px2)`);
      }
    }
  }

  // Quiz overlay checks
  if (quizOverlay && isVisible(quizOverlay)) {
    const qVb = toVirtual(quizOverlay.getBoundingClientRect());
    metrics.minY1 = Math.min(metrics.minY1, qVb.y1);
    metrics.maxY2 = Math.max(metrics.maxY2, qVb.y2);
    metrics.minX1 = Math.min(metrics.minX1, qVb.x1);
    metrics.maxX2 = Math.max(metrics.maxX2, qVb.x2);
    if (qVb.y1 < 59.5) violations.push(`quiz-overlay top overflow y1=${qVb.y1.toFixed(1)} < 60`);
    if (qVb.y2 > 585.5) violations.push(`quiz-overlay overflow y2=${qVb.y2.toFixed(1)} > 585`);
    if (qVb.x1 < 19.5 || qVb.x2 > 1260.5) {
      violations.push(`quiz-overlay horizontal clip x=[${qVb.x1.toFixed(1)}, ${qVb.x2.toFixed(1)}]`);
    }

    const leftPanel = document.querySelector(".sp-v10-quiz-left");
    if (leftPanel && isVisible(leftPanel)) {
      const lVb = toVirtual(leftPanel.getBoundingClientRect());
      const area = intersectArea(lVb, qVb);
      if (area > 0.5) {
        metrics.overlapCount += 1;
        violations.push(`Quiz left overlaps right (${area.toFixed(1)}px2)`);
      }
    }
    if (activeZone) {
      Array.from(activeZone.querySelectorAll(".sp-v10-head")).filter(isVisible).forEach((hd) => {
        const hVb = toVirtual(hd.getBoundingClientRect());
        const area = intersectArea(hVb, qVb);
        if (area > 4.0) {
          metrics.overlapCount += 1;
          violations.push(`Stage head overlaps quiz-overlay (${area.toFixed(1)}px2)`);
        }
      });
    }

    const qCards = Array.from(
      quizOverlay.querySelectorAll(".quiz-premise-row, .quiz-question-box, .quiz-option-card, .quiz-answer-banner, .quiz-wait-bar")
    );
    const visQCards = [];
    qCards.forEach((el) => {
      if (!isVisible(el)) return;
      const vb = toVirtual(el.getBoundingClientRect());
      metrics.checkedElements += 1;
      if (vb.y1 < 59.5) {
        violations.push(`Quiz card top overflow y1=${vb.y1.toFixed(1)} < 60 (${el.id || el.className})`);
      }
      if (vb.y2 > 585.5) {
        violations.push(`Quiz card overflow y2=${vb.y2.toFixed(1)} > 585 (${el.id || el.className})`);
      }
      if (el.clientHeight > 0 && el.scrollHeight > el.clientHeight + 4) {
        metrics.textOverflowCount += 1;
        violations.push(`Quiz text clip (${el.id || el.className}): scrollH=${el.scrollHeight} > clientH=${el.clientHeight}`);
      }
      if (el.clientWidth > 0 && el.scrollWidth > el.clientWidth + 4) {
        metrics.textOverflowCount += 1;
        violations.push(`Quiz horizontal text clip (${el.id || el.className}): scrollW=${el.scrollWidth} > clientW=${el.clientWidth}`);
      }
      visQCards.push({ name: el.id || el.className, box: vb });
    });

    if (spec.isQuizWait) {
      const dsVariant = quizOverlay.dataset.variant || "2opt";
      const expectedOpts = dsVariant === "ds_5opt" ? 5 : dsVariant === "pq_4opt" ? 4 : 2;
      const visOptCount = visQCards.filter((c) => c.name.startsWith("quiz-opt-")).length;
      if (visOptCount < expectedOpts) {
        violations.push(`Quiz option count mismatch at wait checkpoint: visible=${visOptCount} < expected=${expectedOpts}`);
      }
    }
    for (let i = 0; i < visQCards.length; i++) {
      for (let j = i + 1; j < visQCards.length; j++) {
        const area = intersectArea(visQCards[i].box, visQCards[j].box);
        if (area > 4.0) {
          metrics.overlapCount += 1;
          violations.push(`Quiz cards overlap (${area.toFixed(1)}px2): '${visQCards[i].name}' vs '${visQCards[j].name}'`);
        }
      }
    }
  }

  const controlsHeight = controlsBar ? controlsBar.getBoundingClientRect().height : 0;
  const docScrollW = document.documentElement.scrollWidth;
  const docClientW = document.documentElement.clientWidth;
  const playerScrollW = playerShell ? playerShell.scrollWidth : 0;
  const playerClientW = playerShell ? playerShell.clientWidth : 0;

  return {
    violations,
    reservedSlots,
    metrics: {
      ...metrics,
      minY1: Number(metrics.minY1.toFixed(1)),
      maxY2: Number(metrics.maxY2.toFixed(1)),
      minX1: Number(metrics.minX1.toFixed(1)),
      maxX2: Number(metrics.maxX2.toFixed(1)),
      controlsHeight: Number(controlsHeight.toFixed(1)),
      docHorizontalOverflow: docScrollW > docClientW + 1,
      playerHorizontalOverflow: playerScrollW > playerClientW + 1,
    },
  };
}
"""


_JS_CAPTURE_V10_LIVENESS = """
(spec) => {
  const activeZone = document.getElementById("active-zone");
  const quizOverlay = document.getElementById("quiz-overlay");
  const topSvg = document.getElementById("svg");
  const roots = [];
  if (activeZone) {
    activeZone.querySelectorAll(".sp-v10-stage, .sp-v10-stinger").forEach((el) => {
      const cs = window.getComputedStyle(el);
      if (cs.display !== "none" && cs.visibility !== "hidden" && parseFloat(cs.opacity) >= 0.05) {
        roots.push(el);
      }
    });
  }
  if (quizOverlay) {
    const qCs = window.getComputedStyle(quizOverlay);
    if (qCs.display !== "none" && qCs.visibility !== "hidden" && parseFloat(qCs.opacity) >= 0.05) {
      roots.push(quizOverlay);
    }
  }
  if (topSvg) roots.push(topSvg);

  const snap = [];
  for (const r of roots) {
    const priorityNodes = Array.from(
      r.querySelectorAll(
        ".v10-card, .sp-reserved-slot, .sp-vocal-mark, .sp-ink-word, .sp-ink-line, .sp-v10-surg-slot, .sp-v10-surg-bad, .sp-v10-surg-good, .sp-v10-surg-strike, .sp-v10-insp-pane, .sp-v10-trap-pane, .sp-v10-trik-wrap, .sp-v10-pill, [data-part], path, circle, rect, line, .quiz-option-card, .quiz-answer-banner, .quiz-wait-bar, #quiz-ring-progress"
      )
    );
    const otherNodes = [r, ...Array.from(r.querySelectorAll("*"))];
    const seen = new Set();
    const nodes = [];
    for (const n of [...priorityNodes, ...otherNodes]) {
      if (!seen.has(n)) {
        seen.add(n);
        nodes.push(n);
      }
    }
    for (let i = 0; i < nodes.length && snap.length < 320; i++) {
      const el = nodes[i];
      const cs = window.getComputedStyle(el);
      const cls = typeof el.className === "string" ? el.className : (el.className?.baseVal || "");
      snap.push([
        cs.transform,
        cs.opacity,
        cs.visibility,
        cs.color,
        cs.backgroundColor,
        cs.borderColor,
        cs.strokeDashoffset,
        cs.boxShadow,
        cs.maxWidth,
        cs.clipPath,
        cs.filter,
        cs.fillOpacity,
        cs.getPropertyValue("--mark-progress").trim(),
        el.getAttribute("transform") || "",
        el.getAttribute("cx") || "",
        el.getAttribute("cy") || "",
        cls,
        el.id === "quiz-ring-num" ? el.textContent : "",
        el.style ? el.style.cssText : "",
      ].join("|"));
    }
  }
  const tl = window.__skolacePlayer && window.__skolacePlayer.masterTl;
  let activeTweens = 0;
  if (tl && typeof tl.getChildren === "function") {
    const tA = spec.tA;
    const tB = spec.tB;
    const kids = tl.getChildren(true, true, false);
    for (const tw of kids) {
      const s = typeof tw.startTime === "function" ? tw.startTime() : 0;
      const d = typeof tw.duration === "function" ? tw.duration() : 0;
      if (d > 0.05 && s < tB && (s + d) > tA) {
        activeTweens += 1;
      }
    }
  }
  return { snap, activeTweens };
}
"""


def _audit_v10_companion_desktop(page, comp_data: dict[str, Any] | None) -> dict[str, Any]:
    """Verify Companion Reference Table filter pills, dynamic search, and row count."""
    if not isinstance(comp_data, dict) or not comp_data.get("rows"):
        return {"present": False, "pass": True}

    comp_rows = list(comp_data.get("rows") or [])
    row_sel = "#companion-tbody tr:not(.companion-group-row):not(:has(.companion-empty-state))"
    sec_info = page.evaluate(
        """() => {
          const sec = document.getElementById("companion-sheet-section");
          const wrap = document.getElementById("companion-search-wrap");
          const badge = document.getElementById("companion-count-badge");
          return {
            present: Boolean(sec && !sec.hidden),
            searchVisible: Boolean(wrap && !wrap.hidden),
            badge: badge ? badge.innerText : "",
          };
        }"""
    )
    if not sec_info["present"]:
        return {"present": False, "pass": False, "reason": "companion-sheet-section hidden or missing"}

    initial_count = page.locator(row_sel).count()
    issues: list[str] = []
    if initial_count != len(comp_rows):
        issues.append(f"Companion initial row count {initial_count} != {len(comp_rows)}")

    # Expected category counts matching engine.js shortCatLabel
    cat_counts: dict[str, int] = {}
    for r in comp_rows:
        if isinstance(r, list) and r:
            raw_cat = str(r[0] or "").strip()
            short_cat = re.sub(r"\s*\([^)]*\)\s*", "", raw_cat).strip() or raw_cat
            cat_counts[short_cat] = cat_counts.get(short_cat, 0) + 1

    filter_results: dict[str, Any] = {}
    pills = page.locator("#companion-filter-bar .companion-filter-pill")
    pill_count = pills.count()
    semua_idx = -1
    for i in range(pill_count):
        pill = pills.nth(i)
        lbl = pill.locator("span").first.inner_text().strip()
        if lbl == "Semua":
            semua_idx = i
            continue
        pill.click()
        page.wait_for_timeout(70)
        rows_now = page.locator(row_sel).count()
        badge_now = page.locator("#companion-count-badge").inner_text().strip()
        exp = cat_counts.get(lbl)
        filter_results[lbl] = {"rows": rows_now, "expected": exp, "badge": badge_now}
        if exp is not None and rows_now != exp:
            issues.append(f"Companion filter '{lbl}' returned {rows_now} rows != expected {exp}")

    if semua_idx >= 0:
        pills.nth(semua_idx).click()
        page.wait_for_timeout(70)
        semua_rows = page.locator(row_sel).count()
        filter_results["Semua"] = {"rows": semua_rows, "expected": len(comp_rows)}
        if semua_rows != len(comp_rows):
            issues.append(f"Companion filter 'Semua' returned {semua_rows} rows != {len(comp_rows)}")

    search_token = ""
    search_expected = 0
    search_actual = 0
    if len(comp_rows) >= 6:
        if not sec_info["searchVisible"]:
            issues.append("Companion search bar hidden despite >= 6 rows")
        else:
            first_row = comp_rows[0] if isinstance(comp_rows[0], list) else []
            cands = re.findall(r"[A-Za-z][A-Za-z-]{3,}", " ".join(str(c or "") for c in first_row[1:]))
            if not cands and first_row:
                cands = [str(first_row[0]).strip()]
            scored = []
            for tok in cands:
                matches = sum(1 for r in comp_rows if any(tok.lower() in str(c or "").lower() for c in r))
                if matches >= 1:
                    scored.append((matches, -len(tok), tok))
            if scored:
                scored.sort()
                search_expected, _, search_token = scored[0]
            elif first_row and len(first_row) > 1:
                search_token = str(first_row[1]).strip()
                search_expected = sum(
                    1 for r in comp_rows if any(search_token.lower() in str(c or "").lower() for c in r)
                )

            if search_token:
                inp = page.locator("#companion-search-input")
                inp.fill(search_token)
                page.wait_for_timeout(80)
                search_actual = page.locator(row_sel).count()
                if search_actual != search_expected:
                    issues.append(
                        f"Companion search '{search_token}' returned {search_actual} rows != expected {search_expected}"
                    )
                inp.fill("")
                page.wait_for_timeout(70)
                restored = page.locator(row_sel).count()
                if restored != len(comp_rows):
                    issues.append(f"Companion search reset returned {restored} rows != {len(comp_rows)}")

    return {
        "present": True,
        "row_count": len(comp_rows),
        "initial_rendered": initial_count,
        "filter_results": filter_results,
        "search_token": search_token,
        "search_expected_rows": search_expected,
        "search_actual_rows": search_actual,
        "issues": issues,
        "pass": len(issues) == 0,
    }


def _audit_v10_companion_mobile_390(
    browser,
    base_url: str,
    subbab_id: str,
    has_rows: bool,
    save_screenshots: bool,
) -> dict[str, Any]:
    """Verify Companion Table at 390x844 mobile portrait causes 0 horizontal overflow."""
    ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=1)
    page = ctx.new_page()
    errors: list[str] = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(f"{base_url}/?lesson={subbab_id}", wait_until="networkidle", timeout=30000)
    page.wait_for_function("() => Boolean(window.__skolacePlayer && window.__skolacePlayer.masterTl)", timeout=15000)
    if has_rows:
        sec = page.locator("#companion-sheet-section")
        sec.scroll_into_view_if_needed()
        page.wait_for_timeout(120)
        if save_screenshots:
            shot_dir = QA_SCREENSHOTS_DIR / subbab_id / "companion_themes"
            shot_dir.mkdir(parents=True, exist_ok=True)
            sec.screenshot(path=str(shot_dir / "companion_mobile_390px.png"))
    overflow = page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
    ctx.close()
    return {
        "viewport": "390x844",
        "horizontal_overflow": bool(overflow),
        "page_errors": errors,
        "pass": (not overflow) and (len(errors) == 0),
    }


_JS_AUDIT_WRITE_TARGET = r"""
(targetId) => {
  const rt = window.__skolaceV10Runtime || {};
  const activeZone = document.getElementById("active-zone");
  const el = (rt.refsById && rt.refsById[targetId])
    || document.getElementById(targetId)
    || (activeZone && activeZone.querySelector(`[data-cue-id="${targetId}"]`));
  if (!el) return { ok: false, reason: `target '${targetId}' not found in DOM` };
  let cur = el;
  while (cur && cur !== activeZone && cur !== document.body && cur !== document.documentElement) {
    const cs = window.getComputedStyle(cur);
    const r = cur.getBoundingClientRect();
    const op = parseFloat(cs.opacity);
    if (cs.display === "none" || cs.visibility === "hidden" || !(op >= 0.9) || r.width <= 0 || r.height <= 0) {
      return {
        ok: false,
        reason: `node '${cur.id || cur.getAttribute("data-cue-id") || cur.className}' invisible (op=${op.toFixed(2)}, vis=${cs.visibility}, disp=${cs.display}, w=${r.width.toFixed(1)}, h=${r.height.toFixed(1)})`,
      };
    }
    cur = cur.parentElement;
  }
  const glyphs = Array.from(el.querySelectorAll(".sp-ink-glyphs"));
  const stuck = [];
  for (const g of glyphs) {
    const gcs = window.getComputedStyle(g);
    const gop = parseFloat(gcs.opacity);
    const cp = (gcs.clipPath || "").replace(/\s+/g, " ").trim();
    if (!(gop >= 0.9) || /100%/.test(cp)) {
      stuck.push({ text: (g.textContent || "").slice(0, 24), opacity: Number(gop.toFixed(2)), clipPath: cp });
    }
  }
  if (stuck.length > 0) {
    return { ok: false, reason: `stuck .sp-ink-glyphs (${stuck.length}): ${JSON.stringify(stuck.slice(0, 3))}` };
  }
  return { ok: true, target: targetId, glyphsChecked: glyphs.length };
}
"""

_JS_AUDIT_ANCHOR_RULES = r"""
(expectedIds) => {
  const rt = window.__skolaceV10Runtime || {};
  const activeZone = document.getElementById("active-zone");
  const ids = Array.isArray(expectedIds) && expectedIds.length > 0
    ? expectedIds
    : Array.from(activeZone ? activeZone.querySelectorAll('[data-slot-id^="anchor-rule-"]') : []).map(
        (n) => n.getAttribute("data-slot-id") || n.id
      );
  if (ids.length === 0) return { ok: false, reason: "no anchor-rule-1..N elements found", count: 0 };
  const details = [];
  for (const rid of ids) {
    const el = (rt.refsById && rt.refsById[rid])
      || document.getElementById(rid)
      || (activeZone && activeZone.querySelector(`[data-slot-id="${rid}"]`));
    if (!el) return { ok: false, reason: `anchor rule '${rid}' missing in DOM`, count: ids.length };
    const cs = window.getComputedStyle(el);
    const op = parseFloat(cs.opacity);
    const r = el.getBoundingClientRect();
    if (cs.display === "none" || cs.visibility === "hidden" || !(op >= 0.9) || r.width <= 0 || r.height <= 0) {
      return {
        ok: false,
        reason: `anchor rule '${rid}' not visible (op=${op.toFixed(2)}, vis=${cs.visibility}, w=${r.width.toFixed(1)}, h=${r.height.toFixed(1)})`,
        count: ids.length,
      };
    }
    const glyphs = Array.from(el.querySelectorAll(".sp-ink-glyphs"));
    for (const g of glyphs) {
      const gcs = window.getComputedStyle(g);
      const gop = parseFloat(gcs.opacity);
      const cp = (gcs.clipPath || "").replace(/\s+/g, " ").trim();
      if (!(gop >= 0.9) || /100%/.test(cp)) {
        return {
          ok: false,
          reason: `anchor rule '${rid}' has stuck .sp-ink-glyphs (op=${gop.toFixed(2)}, clip=${cp})`,
          count: ids.length,
        };
      }
    }
    details.push({ id: rid, opacity: Number(op.toFixed(2)), h: Number(r.height.toFixed(1)) });
  }
  return { ok: true, count: ids.length, details };
}
"""

_JS_AUDIT_SURGERY_STATE = r"""
(spec) => {
  const sent = document.getElementById("surg-sentence")
    || (window.__skolaceV10Runtime?.refsById?.["surg-sentence"]);
  if (!sent) return { ok: false, reason: "surg-sentence not found in DOM" };
  const slotNodes = Array.from(sent.querySelectorAll(".sp-v10-surg-slot"));
  const inkWords = Array.from(sent.querySelectorAll(".sp-ink-word"));
  if (slotNodes.length === 0 || inkWords.length === 0) {
    return { ok: false, reason: `surg-sentence tokens incomplete (slots=${slotNodes.length}, words=${inkWords.length})` };
  }
  const slotId = spec.target || "surg-def_1";
  const slotEl = document.getElementById(slotId) || (window.__skolaceV10Runtime?.refsById?.[slotId]);
  if (!slotEl || !sent.contains(slotEl)) {
    return { ok: false, reason: `defect slot '${slotId}' missing inside surg-sentence` };
  }
  const goodEl = slotEl.querySelector(".sp-v10-surg-good");
  const badEl = slotEl.querySelector(".sp-v10-surg-bad");
  const strikeEl = slotEl.querySelector(".sp-v10-surg-strike");
  const slotCs = window.getComputedStyle(slotEl);
  const goodCs = goodEl ? window.getComputedStyle(goodEl) : null;
  const goodRect = goodEl ? goodEl.getBoundingClientRect() : { width: 0, height: 0 };
  const badCs = badEl ? window.getComputedStyle(badEl) : null;
  const strikeCs = strikeEl ? window.getComputedStyle(strikeEl) : null;
  return {
    ok: true,
    slotCount: slotNodes.length,
    wordCount: inkWords.length,
    slotClasses: Array.from(slotEl.classList),
    slotOpacity: Number(parseFloat(slotCs.opacity).toFixed(2)),
    goodOpacity: goodCs ? Number(parseFloat(goodCs.opacity).toFixed(2)) : 0,
    goodWidth: Number(goodRect.width.toFixed(1)),
    goodHeight: Number(goodRect.height.toFixed(1)),
    badOpacity: badCs ? Number(parseFloat(badCs.opacity).toFixed(2)) : 0,
    strikeTransform: strikeCs ? strikeCs.transform : "",
  };
}
"""

_JS_AUDIT_TAX_SLOTS = r"""
(slotIds) => {
  const stage = document.getElementById("virtual-stage");
  const activeZone = document.getElementById("active-zone");
  const sr = stage.getBoundingClientRect();
  const scale = sr.width / 1280.0;
  const out = {};
  (slotIds || []).forEach((sid) => {
    const el = document.querySelector(`[data-slot-id="${sid}"]`)
      || document.getElementById(sid)
      || (window.__skolaceV10Runtime?.slotMap?.[sid]);
    if (!el) {
      out[sid] = { exists: false, visible: false, settled: false };
      return;
    }
    const st = el.closest(".sp-v10-stage");
    const stOp = st ? parseFloat(window.getComputedStyle(st).opacity) : 1.0;
    const cs = window.getComputedStyle(el);
    const op = parseFloat(cs.opacity);
    const r = el.getBoundingClientRect();
    const vis = stOp >= 0.5 && cs.display !== "none" && cs.visibility !== "hidden" && op >= 0.5 && r.width > 1 && r.height > 1;
    out[sid] = {
      exists: true,
      visible: vis,
      settled: stOp >= 0.98 && op >= 0.98 && vis,
      opacity: Number(op.toFixed(2)),
      x1: Math.round((r.left - sr.left) / scale),
      y1: Math.round((r.top - sr.top) / scale),
      w: Math.round(r.width / scale),
      h: Math.round(r.height / scale),
    };
  });
  return out;
}
"""

_JS_AUDIT_SVG_PROP_STAGE = r"""
(stageId) => {
  const stage = document.getElementById("virtual-stage");
  const sr = stage.getBoundingClientRect();
  const scale = sr.width / 1280.0;
  const st = document.querySelector(`[data-stage-id="${stageId}"]`) || document.getElementById(stageId);
  if (!st) return { ok: false, reason: `stage '${stageId}' not found` };
  const svgs = Array.from(st.querySelectorAll("svg.sp-v10-svg-prop"));
  if (svgs.length === 0) return { ok: false, reason: `no <svg class="sp-v10-svg-prop"> rendered in '${stageId}'` };
  const valid = [];
  const invalid = [];
  svgs.forEach((svg) => {
    const cs = window.getComputedStyle(svg);
    const r = svg.getBoundingClientRect();
    const w = r.width / scale;
    const h = r.height / scale;
    const parts = svg.querySelectorAll("[data-part]").length;
    const propId = svg.getAttribute("data-prop-id") || "";
    const vis = cs.display !== "none" && cs.visibility !== "hidden" && parseFloat(cs.opacity) >= 0.5;
    if (vis && w > 40 && h > 40 && parts >= 3) {
      valid.push({ propId, w: Number(w.toFixed(1)), h: Number(h.toFixed(1)), parts });
    } else {
      invalid.push({ propId, vis, w: Number(w.toFixed(1)), h: Number(h.toFixed(1)), parts });
    }
  });
  if (valid.length === 0) {
    return { ok: false, reason: `no valid active svg_prop (w>40, h>40, parts>=3) in '${stageId}': ${JSON.stringify(invalid)}` };
  }
  return { ok: true, valid };
}
"""


def _collect_v10_runtime_probes(
    scene_data: dict[str, Any],
    timeline: dict[str, Any] | None,
) -> dict[str, Any]:
    """Derive generic runtime verification probes & key screenshot times from V10 scene.json + timeline.json."""
    tl = timeline if isinstance(timeline, dict) else {}
    total_dur = float(tl.get("duration_sec") or scene_data.get("duration_sec") or 0.0)
    qp = tl.get("quiz_pause") if isinstance(tl.get("quiz_pause"), dict) else scene_data.get("quiz_pause")
    blocks_by_id, block_words, all_words = _build_timeline_index_v10(tl) if tl.get("blocks") else ({}, {}, [])

    stages = scene_data.get("stages") or []
    stage_spans: dict[str, dict[str, Any]] = {}
    stage_block_map: dict[str, str] = {}
    svg_prop_stages: list[dict[str, Any]] = []
    pillar_stage_info: dict[str, Any] | None = None
    surgery_stage_id: str | None = None
    contrast_stage_id: str | None = None
    anchor_stage_id: str | None = None
    anchor_rule_ids: list[str] = []

    for idx, st in enumerate(stages):
        if not isinstance(st, dict):
            continue
        sid = str(st.get("id") or f"stage-{idx + 1}")
        bid = st.get("block_id") or st.get("blockId")
        if bid:
            stage_block_map[sid] = str(bid)
        if st.get("type") == "stinger":
            continue
        t_enter = _resolve_v10_time(st.get("enter"), tl, bid, blocks_by_id, block_words, all_words, total_dur)
        t_enter = 0.0 if t_enter is None else t_enter
        t_exit = _resolve_v10_time(st.get("exit"), tl, bid, blocks_by_id, block_words, all_words, total_dur)
        if t_exit is None:
            t_exit = max(t_enter + 2.0, total_dur)
        layout = st.get("layout") or {}
        preset = str(layout.get("preset") or "")
        mode = str(layout.get("mode") or "")
        stage_spans[sid] = {"id": sid, "enter": t_enter, "exit": t_exit, "preset": preset, "mode": mode}

        stage_props: list[str] = []
        for act in st.get("actors") or []:
            if not isinstance(act, dict):
                continue
            pr = act.get("params") or {}
            for k in ("svg_prop", "prop_id"):
                if pr.get(k):
                    stage_props.append(str(pr[k]))
            for pair in pr.get("pairs") or []:
                if isinstance(pair, dict):
                    for k in ("svg_prop", "prop_id"):
                        if pair.get(k):
                            stage_props.append(str(pair[k]))
            if act.get("type") == "quiz_context_panel" and (pr.get("mode") == "anchor_card" or pr.get("show_anchor_panel")):
                anchor_stage_id = sid
                anchor_rule_ids = [str(r.get("id") or f"anchor-rule-{i + 1}") for i, r in enumerate(pr.get("rules") or [])]

        if stage_props:
            sample_t = round(min(max(t_enter + 0.15, t_exit - 0.35), t_enter + 0.85), 3)
            svg_prop_stages.append({"stage_id": sid, "props": stage_props, "sample_time": sample_t})
        if preset == "grid_2x2_tactile":
            slot_ids = [str(s.get("id") or f"tax-slot-{i + 1}") for i, s in enumerate(layout.get("slots") or [])]
            if not slot_ids:
                slot_ids = [f"tax-slot-{i + 1}" for i in range(1, 5)]
            pillar_stage_info = {"stage_id": sid, "enter": t_enter, "exit": t_exit, "slot_ids": slot_ids}
        elif preset == "workbench_rail":
            surgery_stage_id = sid
        elif preset == "contrast_vertical":
            contrast_stage_id = sid
        elif preset == "quiz_v10_stage" and mode == "anchor":
            anchor_stage_id = sid

    def _owner(t: float) -> dict[str, Any] | None:
        for sp in stage_spans.values():
            if sp["enter"] - 0.25 <= t <= sp["exit"] + 0.15:
                return sp
        return None

    # Resolve cues + pane hide times
    resolved_cues: list[dict[str, Any]] = []
    pane_hide_times: dict[str, float] = {}
    pane_show_times: dict[str, float] = {}
    for cue in scene_data.get("cues") or []:
        if not isinstance(cue, dict):
            continue
        def_bid = cue.get("block_id") or cue.get("blockId") or stage_block_map.get(str(cue.get("stage") or ""))
        c_start = _resolve_v10_time(cue.get("anchor"), tl, def_bid, blocks_by_id, block_words, all_words, total_dur)
        if c_start is None:
            continue
        c_end = _resolve_v10_time(cue.get("end_anchor"), tl, def_bid, blocks_by_id, block_words, all_words, total_dur, use_end=True)
        if c_end is None:
            c_end = c_start + float(cue.get("duration") or 0.8)
        owner = _owner(c_start)
        if cue.get("hide_pane"):
            hp = str(cue["hide_pane"])
            if hp not in pane_hide_times or c_start < pane_hide_times[hp]:
                pane_hide_times[hp] = c_start
        if cue.get("show_pane"):
            spn = str(cue["show_pane"])
            if spn not in pane_show_times or c_start < pane_show_times[spn]:
                pane_show_times[spn] = c_start
        resolved_cues.append({
            "cue": cue,
            "id": str(cue.get("id") or ""),
            "op": str(cue.get("op") or ""),
            "target": cue.get("target") or (cue.get("targets")[0] if isinstance(cue.get("targets"), list) and cue.get("targets") else None),
            "start": c_start,
            "end": max(c_start, c_end),
            "stage_id": owner["id"] if owner else "",
            "stage_enter": owner["enter"] if owner else 0.0,
            "stage_exit": owner["exit"] if owner else total_dur,
        })

    # Write visibility probes: 1 latest non-overwritten writeText/writeWordSequence per stage
    write_candidates_by_stage: dict[str, list[dict[str, Any]]] = {}
    last_write_time_by_target: dict[str, float] = {}
    for rc in resolved_cues:
        if rc["op"] in ("writeText", "writeWordSequence") and isinstance(rc["target"], str):
            tgt = rc["target"]
            if tgt not in last_write_time_by_target or rc["start"] > last_write_time_by_target[tgt]:
                last_write_time_by_target[tgt] = rc["start"]
    for rc in resolved_cues:
        if rc["op"] not in ("writeText", "writeWordSequence") or not isinstance(rc["target"], str) or not rc["stage_id"]:
            continue
        tgt = rc["target"]
        if rc["start"] < last_write_time_by_target.get(tgt, -1.0) - 0.01:
            continue
        upper_bound = rc["stage_exit"] - 0.15
        if tgt.startswith("trap1-") and "trap-pane-1" in pane_hide_times:
            upper_bound = min(upper_bound, pane_hide_times["trap-pane-1"] - 0.15)
        elif tgt.startswith("trap2-") and "trap-pane-2" in pane_hide_times:
            upper_bound = min(upper_bound, pane_hide_times["trap-pane-2"] - 0.15)
        elif tgt.startswith("insp-") and tgt.endswith("-rule"):
            pane_id = tgt[:-5]
            if pane_id in pane_hide_times:
                upper_bound = min(upper_bound, pane_hide_times[pane_id] - 0.15)
        finish_t = rc["end"] + 0.45 if rc["op"] == "writeWordSequence" else max(rc["end"] + 0.45, rc["start"] + 1.75)
        check_t = round(min(upper_bound, max(rc["start"] + 0.35, finish_t)), 3)
        if check_t > rc["start"] + 0.25 and check_t <= upper_bound + 0.01:
            write_candidates_by_stage.setdefault(rc["stage_id"], []).append({
                "cue_id": rc["id"],
                "op": rc["op"],
                "target": tgt,
                "stage_id": rc["stage_id"],
                "check_time": check_t,
            })

    write_probes: list[dict[str, Any]] = []
    for st_id in stage_spans:
        cands = write_candidates_by_stage.get(st_id) or []
        if cands:
            pref = [c for c in cands if c["op"] == "writeWordSequence"] or cands
            write_probes.append(pref[-1])

    # Surgery probe
    surgery_probe: dict[str, Any] | None = None
    if surgery_stage_id and surgery_stage_id in stage_spans:
        sp = stage_spans[surgery_stage_id]
        surg_writes = [rc for rc in resolved_cues if rc["stage_id"] == surgery_stage_id and rc["op"] == "writeWordSequence"]
        surg_ops = [rc for rc in resolved_cues if rc["stage_id"] == surgery_stage_id and rc["op"] == "charSurgery" and rc["cue"].get("clean") is not True]
        if surg_ops:
            first_op = surg_ops[0]
            last_op = surg_ops[-1]
            t_write_done = (surg_writes[0]["end"] + 0.35) if surg_writes else (sp["enter"] + 1.2)
            t_before = round(min(first_op["start"] - 0.12, max(sp["enter"] + 0.45, t_write_done)), 3)
            if t_before >= first_op["start"]:
                t_before = round(max(sp["enter"] + 0.35, first_op["start"] - 0.15), 3)
            first_fix = max(first_op["end"], first_op["start"] + 0.65)
            t_after_first = round(min(sp["exit"] - 0.2, first_fix + 0.45), 3)
            last_fix = max(last_op["end"], last_op["start"] + 0.65)
            t_after_all = round(min(sp["exit"] - 0.25, max(last_fix + 0.55, sp["exit"] - 0.45)), 3)
            tgt = str(first_op["target"] or (f"surg-{first_op['cue'].get('defect_id')}" if first_op["cue"].get("defect_id") else "surg-def_1"))
            surgery_probe = {
                "stage_id": surgery_stage_id,
                "target": tgt,
                "t_before": t_before,
                "t_after_first": t_after_first,
                "t_after_all": t_after_all,
            }

    # Anchor probe
    anchor_probe: dict[str, Any] | None = None
    if anchor_stage_id and anchor_stage_id in stage_spans:
        sp = stage_spans[anchor_stage_id]
        anc_cues = [rc for rc in resolved_cues if rc["stage_id"] == anchor_stage_id and rc["op"] in ("showAnchor", "writeText")]
        max_end = max((rc["end"] for rc in anc_cues), default=sp["enter"] + 1.5)
        check_t = round(min(total_dur - 0.15, max(sp["enter"] + 1.5, max_end + 1.65)), 3)
        anchor_probe = {
            "stage_id": anchor_stage_id,
            "rule_ids": anchor_rule_ids,
            "check_time": check_t,
        }

    # Tax slot probes (for stage-02-pillars or custom babak 1)
    tax_slot_probes: dict[str, Any] | None = None
    if pillar_stage_info:
        t0, t1 = pillar_stage_info["enter"], pillar_stage_info["exit"]
        pts = {round(t0 + 0.25, 3), round(max(t0 + 0.4, t1 - 0.25), 3)}
        for rc in resolved_cues:
            if rc["stage_id"] == pillar_stage_info["stage_id"]:
                pts.add(round(min(t1 - 0.15, rc["start"] + 0.35), 3))
                pts.add(round(min(t1 - 0.15, rc["end"] + 0.35), 3))
        cur_t = t0 + 0.5
        while cur_t < t1 - 0.2:
            pts.add(round(cur_t, 3))
            cur_t += 1.2
        tax_slot_probes = {
            "stage_id": pillar_stage_info["stage_id"],
            "slot_ids": pillar_stage_info["slot_ids"],
            "probe_times": sorted(t for t in pts if t0 <= t <= t1),
        }
    elif tl.get("blocks"):
        b1_blks = [b for b in tl["blocks"] if int(b.get("babak") or 1) == 1]
        if len(b1_blks) >= 2:
            t0 = float(b1_blks[1].get("start") or b1_blks[0].get("start") or 0.0)
            t1 = float(b1_blks[-1].get("end") or t0 + 10.0)
            pts = []
            cur_t = t0 + 0.4
            while cur_t < t1 - 0.2:
                pts.append(round(cur_t, 3))
                cur_t += 1.4
            tax_slot_probes = {
                "stage_id": "custom_b1",
                "slot_ids": [f"tax-slot-{i}" for i in range(1, 5)],
                "probe_times": pts,
            }

    # Key screenshot moments (10 desktop moments)
    key_shots: dict[str, float] = {}
    hook_sp = next((sp for sp in stage_spans.values() if sp["preset"] == "hero_hook"), None)
    if hook_sp:
        key_shots["01_hook_mid"] = round(max(hook_sp["enter"] + 0.5, hook_sp["exit"] - 0.35), 3)
    if pillar_stage_info:
        focus_cues = [
            rc for rc in resolved_cues
            if rc["stage_id"] == pillar_stage_info["stage_id"] and rc["op"] == "focusSlot" and not rc["cue"].get("restore_all")
        ]
        slot1_cues = [rc for rc in focus_cues if rc["target"] == "tax-slot-1"]
        slot2_cues = [rc for rc in focus_cues if rc["target"] == "tax-slot-2"]
        if slot1_cues:
            t_s1 = slot1_cues[0]["start"] + 0.55
            if slot2_cues and slot2_cues[0]["start"] > slot1_cues[0]["start"] + 0.3:
                t_s1 = min(t_s1, slot2_cues[0]["start"] - 0.12)
            key_shots["02_pillars_slot1"] = round(t_s1, 3)
        else:
            key_shots["02_pillars_slot1"] = round(pillar_stage_info["enter"] + 1.5, 3)
        key_shots["03_pillars_all4"] = round(max(pillar_stage_info["enter"] + 1.0, pillar_stage_info["exit"] - 0.4), 3)
    if surgery_probe:
        key_shots["04_surgery_before"] = surgery_probe["t_before"]
        key_shots["05_surgery_after"] = surgery_probe["t_after_all"]
    if contrast_stage_id and contrast_stage_id in stage_spans:
        csp = stage_spans[contrast_stage_id]
        t_p2 = pane_show_times.get("trap-pane-2", csp["enter"] + (csp["exit"] - csp["enter"]) * 0.45)
        t_sum = pane_show_times.get("contrast-summary", csp["exit"] - 0.5)
        key_shots["06_contrast_pane1"] = round(max(csp["enter"] + 0.5, t_p2 - 0.35), 3)
        key_shots["07_contrast_pane2"] = round(max(t_p2 + 0.5, t_sum - 0.35), 3)
    if isinstance(qp, dict) and qp.get("start") is not None:
        qp_start = float(qp["start"])
        ans_start = float(qp.get("answer_start") or qp.get("end") or qp_start + 4.5)
        key_shots["08_quiz_pause"] = round(qp_start + 0.5, 3)
        key_shots["09_quiz_reveal"] = round(ans_start + 0.85, 3)
    if anchor_probe:
        key_shots["10_anchor_end"] = anchor_probe["check_time"]

    return {
        "stage_spans": stage_spans,
        "svg_prop_stages": svg_prop_stages,
        "write_probes": write_probes,
        "surgery_probe": surgery_probe,
        "anchor_probe": anchor_probe,
        "tax_slot_probes": tax_slot_probes,
        "key_shots": key_shots,
    }


def _v10_liveness_windows(
    scene_data: dict[str, Any],
    timeline: dict[str, Any] | None,
) -> list[dict[str, Any]]:
    """Derive early/mid/late stage liveness windows generically from stages[] or timeline blocks."""
    tl = timeline if isinstance(timeline, dict) else {}
    total_dur = float(tl.get("duration_sec") or scene_data.get("duration_sec") or 0.0)
    spans: list[tuple[str, str, float, float]] = []

    stages = scene_data.get("stages")
    if isinstance(stages, list) and stages and tl.get("blocks"):
        blocks_by_id, block_words, all_words = _build_timeline_index_v10(tl)
        for idx, st in enumerate(stages):
            if st.get("type") == "stinger":
                continue
            sid = str(st.get("id") or f"stage-{idx + 1}")
            bid = st.get("block_id") or st.get("blockId")
            t0 = _resolve_v10_time(st.get("enter"), tl, bid, blocks_by_id, block_words, all_words, total_dur)
            t0 = 0.0 if t0 is None else t0
            t1 = _resolve_v10_time(st.get("exit"), tl, bid, blocks_by_id, block_words, all_words, total_dur)
            if t1 is None:
                t1 = max(t0 + 2.0, total_dur)
            preset = str((st.get("layout") or {}).get("preset") or "")
            spans.append((sid, preset, t0, t1))
    else:
        by_babak: dict[int, list[dict[str, Any]]] = {}
        for blk in tl.get("blocks") or []:
            bk = int(blk.get("babak") or 1)
            by_babak.setdefault(bk, []).append(blk)
        for bk, blks in sorted(by_babak.items()):
            t0 = float(blks[0].get("start") or 0.0)
            t1 = float(blks[-1].get("end") or t0)
            spans.append((f"babak-{bk}", "custom_v10", t0, t1))

    windows: list[dict[str, Any]] = []
    for sid, preset, t0, t1 in spans:
        dur = max(1.0, t1 - t0)
        if dur < 2.2:
            continue
        for frac in (0.22, 0.52, 0.78):
            t_a = round(max(t0 + 0.3, min(t1 - 2.5, t0 + dur * frac)), 3)
            t_b = round(min(t1 - 0.25, t_a + 2.3), 3)
            if t_b - t_a >= 0.8:
                t_mid = round((t_a + t_b) * 0.5, 3)
                windows.append({"scene": sid, "template": preset, "t_a": t_a, "t_mid": t_mid, "t_b": t_b})
    return windows


def _audit_v10_viewport(
    browser,
    base_url: str,
    subbab_id: str,
    scene_data: dict[str, Any],
    timeline: dict[str, Any] | None,
    checkpoints: list[dict[str, Any]],
    vp_name: str,
    width: int,
    height: int,
    pseudo_fullscreen: bool,
    save_screenshots: bool,
    is_v10_schema: bool = False,
    probes: dict[str, Any] | None = None,
) -> dict[str, Any]:
    context = browser.new_context(viewport={"width": width, "height": height}, device_scale_factor=1)
    page = context.new_page()

    console_errors: list[str] = []
    console_warnings: list[str] = []
    page_errors: list[str] = []
    failed_requests: list[str] = []

    def on_console(msg):
        if msg.type == "error":
            console_errors.append(msg.text)
        elif msg.type == "warning":
            console_warnings.append(msg.text)

    def on_request_failed(req):
        if req.url.startswith("blob:") and req.failure == "net::ERR_ABORTED":
            return
        failed_requests.append(f"{req.url}: {req.failure}")

    page.on("console", on_console)
    page.on("pageerror", lambda err: page_errors.append(str(err)))
    page.on("requestfailed", on_request_failed)

    page.goto(f"{base_url}/?lesson={subbab_id}", wait_until="networkidle", timeout=30000)
    page.wait_for_function("() => Boolean(window.__skolacePlayer && window.__skolacePlayer.masterTl)", timeout=15000)
    page.evaluate("() => document.fonts ? document.fonts.ready : Promise.resolve()")
    page.evaluate("() => { const h = document.getElementById('play-hero-overlay'); if (h) h.style.display = 'none'; }")

    if pseudo_fullscreen:
        page.evaluate(
            """() => {
              const ps = document.getElementById("player-shell");
              if (ps) ps.classList.add("is-pseudo-fullscreen");
              document.body.classList.add("sp-no-scroll");
              window.__skolacePlayer.updateStageScale();
            }"""
        )
        page.wait_for_timeout(120)

    page.evaluate("() => window.__skolacePlayer.autoFit && window.__skolacePlayer.autoFit()")
    page.wait_for_timeout(80)

    player_meta = page.evaluate(
        """() => {
          const p = window.__skolacePlayer || {};
          return {
            rendererMode: p.rendererMode || "",
            useCustomLesson: Boolean(p.useCustomLesson),
            useV10Engine: Boolean(p.useV10Engine),
            syncStats: p.syncClock && typeof p.syncClock.getStats === "function" ? p.syncClock.getStats() : null,
          };
        }"""
    )

    all_violations: list[str] = []
    sync_stats = player_meta.get("syncStats")
    if not sync_stats:
        all_violations.append("syncClock.getStats() unavailable on window.__skolacePlayer")
    else:
        if int(sync_stats.get("misses", 0)) > 0 or int(sync_stats.get("fuzzyFallbacks", 0)) > 0:
            all_violations.append(
                f"SyncClock imperfect: exact={sync_stats.get('exactHits')}/{sync_stats.get('totalQueries')}, "
                f"misses={sync_stats.get('misses')}, fuzzy={sync_stats.get('fuzzyFallbacks')}"
            )
        if int(sync_stats.get("totalQueries", 0)) <= 0 or int(sync_stats.get("exactHits", 0)) != int(sync_stats.get("totalQueries", 0)):
            all_violations.append(
                f"SyncClock exactHits mismatch: {sync_stats.get('exactHits')}/{sync_stats.get('totalQueries')}"
            )

    shot_dir = QA_SCREENSHOTS_DIR / subbab_id / vp_name
    key_shot_dir = LOGS_DIR / f"qa_v10_{subbab_id}_screenshots"
    if save_screenshots:
        shot_dir.mkdir(parents=True, exist_ok=True)
        key_shot_dir.mkdir(parents=True, exist_ok=True)

    checkpoint_results: list[dict[str, Any]] = []
    slot_ref_boxes: dict[str, dict[str, int]] = {}
    slot_shift_issues: list[str] = []
    shift_tol = 1

    for cp in checkpoints:
        page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", cp["time"])
        page.wait_for_timeout(400 if cp.get("is_quiz_wait") or cp.get("preset") == "quiz_v10_stage" else 120)
        res = page.evaluate(
            _JS_AUDIT_V10_STAGE,
            {"label": cp["label"], "isQuizWait": bool(cp.get("is_quiz_wait"))},
        )
        cp_violations = list(res["violations"])
        m = res["metrics"]

        if pseudo_fullscreen:
            if m["controlsHeight"] > 56.5:
                cp_violations.append(f"Mobile controls bar height {m['controlsHeight']}px > 56px")
            if m["docHorizontalOverflow"] or m["playerHorizontalOverflow"]:
                cp_violations.append("Horizontal scroll overflow detected on mobile 800x360")

        for key, box in (res.get("reservedSlots") or {}).items():
            dims = {"x1": int(box["x1"]), "y1": int(box["y1"]), "w": int(box["w"]), "h": int(box["h"])}
            if key not in slot_ref_boxes:
                if box.get("settled"):
                    slot_ref_boxes[key] = dims
            else:
                ref = slot_ref_boxes[key]
                diffs = {k: abs(dims[k] - ref[k]) for k in ("x1", "y1", "w", "h")}
                if any(v > shift_tol for v in diffs.values()):
                    msg = f"Slot shift at {cp['label']} ({key}): {dims} vs {ref}"
                    slot_shift_issues.append(msg)
                    cp_violations.append(msg)

        if save_screenshots:
            page.locator("#player-shell").screenshot(path=str(shot_dir / f"{cp['label']}.png"))

        all_violations.extend([f"[{cp['label']}] {v}" for v in cp_violations])
        checkpoint_results.append(
            {
                "label": cp["label"],
                "stage_id": cp.get("stage_id", ""),
                "preset": cp.get("preset", ""),
                "time": cp["time"],
                "pass": len(cp_violations) == 0,
                "violations": cp_violations,
                "metrics": m,
            }
        )

    # Gate 1: Engine Diagnostics (window.__v10Diagnostics)
    diag_summary: dict[str, Any] = {
        "checked": False,
        "available": False,
        "missingTargets": [],
        "svgTextHighlights": [],
        "writeCuesExecutedCount": 0,
    }
    if is_v10_schema:
        diag_raw = page.evaluate(
            """() => {
              const d = window.__v10Diagnostics;
              if (!d) return null;
              return {
                missingTargets: Array.isArray(d.missingTargets) ? d.missingTargets : [],
                svgTextHighlights: Array.isArray(d.svgTextHighlights) ? d.svgTextHighlights : [],
                writeCuesExecuted: Array.isArray(d.writeCuesExecuted) ? d.writeCuesExecuted : [],
              };
            }"""
        )
        diag_summary["checked"] = True
        if diag_raw is None:
            all_violations.append("[v10-diag] window.__v10Diagnostics tidak tersedia")
        else:
            diag_summary["available"] = True
            diag_summary["missingTargets"] = diag_raw["missingTargets"]
            diag_summary["svgTextHighlights"] = diag_raw["svgTextHighlights"]
            diag_summary["writeCuesExecutedCount"] = len(diag_raw["writeCuesExecuted"])
            if len(diag_raw["missingTargets"]) > 0:
                sample = diag_raw["missingTargets"][:4]
                all_violations.append(
                    f"[v10-diag] missingTargets={len(diag_raw['missingTargets'])} > 0: {sample}"
                )
            if len(diag_raw["svgTextHighlights"]) > 0:
                all_violations.append(
                    f"[v10-diag] svgTextHighlights={len(diag_raw['svgTextHighlights'])} > 0: {diag_raw['svgTextHighlights'][:3]}"
                )
            if len(diag_raw["writeCuesExecuted"]) < 12:
                all_violations.append(
                    f"[v10-diag] writeCuesExecuted={len(diag_raw['writeCuesExecuted'])} < 12"
                )

    liveness_windows: list[dict[str, Any]] = []
    liveness_issues: list[str] = []
    theme_ok = True
    companion_desktop: dict[str, Any] = {"present": False, "pass": True}
    write_probe_results: list[dict[str, Any]] = []
    anchor_probe_result: dict[str, Any] = {"checked": False, "ok": True}
    surgery_probe_result: dict[str, Any] = {"checked": False, "ok": True}
    tax_slot_order_result: dict[str, Any] = {"checked": False, "ok": True}
    svg_prop_stage_results: list[dict[str, Any]] = []

    probes = probes or {}

    if not pseudo_fullscreen:
        # Gate 2a: Real Write Visibility across stages (>= 3 samples)
        if is_v10_schema:
            w_probes = list(probes.get("write_probes") or [])
            if len(w_probes) < 3:
                all_violations.append(f"[write-gate] Hanya {len(w_probes)} sampel writeText/writeWordSequence (< 3)")
            for wp in w_probes:
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", wp["check_time"])
                page.wait_for_timeout(80)
                w_res = page.evaluate(_JS_AUDIT_WRITE_TARGET, wp["target"])
                entry = {**wp, **w_res}
                write_probe_results.append(entry)
                if not w_res.get("ok"):
                    all_violations.append(
                        f"[write-gate] {wp['stage_id']} ({wp['cue_id']} -> {wp['target']} @ {wp['check_time']}s): {w_res.get('reason')}"
                    )

            # Gate 2b: Stage 6 Anchor Rules visibility after showAnchor
            anc_p = probes.get("anchor_probe")
            if anc_p:
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", anc_p["check_time"])
                page.wait_for_timeout(100)
                anc_res = page.evaluate(_JS_AUDIT_ANCHOR_RULES, anc_p.get("rule_ids") or [])
                anchor_probe_result = {"checked": True, "check_time": anc_p["check_time"], **anc_res}
                if not anc_res.get("ok"):
                    all_violations.append(
                        f"[anchor-gate] Stage 6 ({anc_p['check_time']}s): {anc_res.get('reason')}"
                    )

            # Gate 2c: Stage 3 charSurgery token integrity & state change
            surg_p = probes.get("surgery_probe")
            if surg_p:
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", surg_p["t_before"])
                page.wait_for_timeout(80)
                before_res = page.evaluate(_JS_AUDIT_SURGERY_STATE, {"target": surg_p["target"]})
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", surg_p["t_after_first"])
                page.wait_for_timeout(80)
                after_res = page.evaluate(_JS_AUDIT_SURGERY_STATE, {"target": surg_p["target"]})
                surg_ok = True
                surg_err = None
                if not before_res.get("ok"):
                    surg_ok = False
                    surg_err = f"before charSurgery: {before_res.get('reason')}"
                elif not after_res.get("ok"):
                    surg_ok = False
                    surg_err = f"after charSurgery: {after_res.get('reason')}"
                elif (
                    after_res.get("slotCount") != before_res.get("slotCount")
                    or after_res.get("wordCount") != before_res.get("wordCount")
                ):
                    surg_ok = False
                    surg_err = f"surg-sentence tokens mutated: before={before_res} after={after_res}"
                elif "is-spot-correct" not in (after_res.get("slotClasses") or []) or after_res.get("goodOpacity", 0) < 0.9 or after_res.get("goodWidth", 0) <= 0:
                    surg_ok = False
                    surg_err = f"charSurgery did not transition '{surg_p['target']}' to fixed/visible state: {after_res}"
                surgery_probe_result = {
                    "checked": True,
                    "ok": surg_ok,
                    "error": surg_err,
                    "before": before_res,
                    "after": after_res,
                }
                if not surg_ok:
                    all_violations.append(f"[surgery-gate] {surg_err}")

            # Gate 4: Active Multi-Part SVG Prop per stage carrying svg_prop
            for sp_st in probes.get("svg_prop_stages") or []:
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", sp_st["sample_time"])
                page.wait_for_timeout(80)
                sp_res = page.evaluate(_JS_AUDIT_SVG_PROP_STAGE, sp_st["stage_id"])
                svg_prop_stage_results.append({**sp_st, **sp_res})
                if not sp_res.get("ok"):
                    all_violations.append(f"[svg-prop-gate] {sp_res.get('reason')}")

        # Gate 3: tax-slot-1..N Chronological Appearance & <=1px Layout Shift
        tax_p = probes.get("tax_slot_probes")
        if tax_p and tax_p.get("probe_times"):
            slot_ids = list(tax_p["slot_ids"])
            first_seen: dict[str, float] = {}
            tax_ref_boxes: dict[str, dict[str, int]] = {}
            tax_shift_errs: list[str] = []
            for pt in tax_p["probe_times"]:
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", pt)
                page.wait_for_timeout(55)
                snap = page.evaluate(_JS_AUDIT_TAX_SLOTS, slot_ids)
                for sid_k in slot_ids:
                    info = snap.get(sid_k) or {}
                    if info.get("visible") and sid_k not in first_seen:
                        first_seen[sid_k] = pt
                    if info.get("settled"):
                        cur_box = {"x1": int(info["x1"]), "y1": int(info["y1"]), "w": int(info["w"]), "h": int(info["h"])}
                        if sid_k not in tax_ref_boxes:
                            tax_ref_boxes[sid_k] = cur_box
                        else:
                            ref_b = tax_ref_boxes[sid_k]
                            if any(abs(cur_box[k] - ref_b[k]) > 1 for k in ("x1", "y1", "w", "h")):
                                err = f"[tax-slot-shift] {sid_k} shifted at {pt}s: {cur_box} vs {ref_b}"
                                tax_shift_errs.append(err)
                                slot_shift_issues.append(err)
            missing_slots = [s for s in slot_ids if s not in first_seen]
            order_errs: list[str] = []
            prev_t = -1.0
            prev_s = ""
            for s in slot_ids:
                if s in first_seen:
                    if first_seen[s] + 1e-3 < prev_t:
                        order_errs.append(f"{prev_s} ({prev_t:.3f}s) muncul sesudah {s} ({first_seen[s]:.3f}s)")
                    prev_t = max(prev_t, first_seen[s])
                    prev_s = s
            tax_ok = (len(missing_slots) == 0) and (len(order_errs) == 0) and (len(tax_shift_errs) == 0)
            tax_slot_order_result = {
                "checked": True,
                "ok": tax_ok,
                "first_seen": first_seen,
                "missing_slots": missing_slots,
                "order_errors": order_errs,
                "shift_errors": tax_shift_errs,
            }
            if missing_slots:
                all_violations.append(f"[tax-slot-gate] Slot tidak pernah muncul: {missing_slots}")
            for oe in order_errs:
                all_violations.append(f"[tax-slot-order] {oe}")
            all_violations.extend(tax_shift_errs)

        for win in _v10_liveness_windows(scene_data, timeline):
            t_a, t_mid, t_b = win["t_a"], win["t_mid"], win["t_b"]
            page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", t_a)
            page.wait_for_timeout(45)
            snap_a = page.evaluate(_JS_CAPTURE_V10_LIVENESS, {"tA": t_a, "tB": t_b})
            page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", t_mid)
            page.wait_for_timeout(45)
            snap_mid = page.evaluate(_JS_CAPTURE_V10_LIVENESS, {"tA": t_a, "tB": t_b})
            page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", t_b)
            page.wait_for_timeout(45)
            snap_b = page.evaluate(_JS_CAPTURE_V10_LIVENESS, {"tA": t_a, "tB": t_b})
            arr_a, arr_m, arr_b = snap_a.get("snap", []), snap_mid.get("snap", []), snap_b.get("snap", [])
            deltas_am = sum(1 for i in range(min(len(arr_a), len(arr_m))) if arr_a[i] != arr_m[i])
            deltas_ab = sum(1 for i in range(min(len(arr_a), len(arr_b))) if arr_a[i] != arr_b[i])
            deltas_mb = sum(1 for i in range(min(len(arr_m), len(arr_b))) if arr_m[i] != arr_b[i])
            deltas = max(deltas_am, deltas_ab, deltas_mb)
            alive = deltas > 0
            liveness_windows.append(
                {
                    **win,
                    "deltas": deltas,
                    "active_tweens": snap_b.get("activeTweens", 0),
                    "alive": alive,
                }
            )
            if not alive:
                msg = f"[liveness-gate] Frame statis pada {win['scene']} ({t_a:.2f}s -> {t_b:.2f}s, deltas=0, tweens={snap_b.get('activeTweens', 0)})"
                liveness_issues.append(msg)
                all_violations.append(msg)

        companion_desktop = _audit_v10_companion_desktop(page, scene_data.get("companion_reference_table"))
        if not companion_desktop.get("pass"):
            for ci in companion_desktop.get("issues") or [companion_desktop.get("reason", "Companion audit failed")]:
                all_violations.append(f"[companion] {ci}")

        # Gate 6: 4-theme switching + contrast/readability verification
        theme_check_t = (probes.get("key_shots") or {}).get("03_pillars_all4") or (checkpoints[1]["time"] if len(checkpoints) > 1 else 2.0)
        page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", theme_check_t)
        page.wait_for_timeout(90)
        theme_surfaces: dict[str, str] = {}
        for th in THEMES:
            btn = page.locator(f'.theme-btn[data-set-theme="{th}"]')
            if btn.count() > 0:
                btn.first.click()
            else:
                page.evaluate("(t) => window.__skolacePlayer.setTheme(t)", th)
            page.wait_for_timeout(70)
            th_res = page.evaluate(
                """() => {
                  const ps = document.getElementById('player-shell');
                  const cs = ps ? window.getComputedStyle(ps) : null;
                  const title = document.querySelector('#active-zone .sp-v10-title, #active-zone .sp-v10-tax-name, #active-zone .v10-card');
                  const card = document.querySelector('#active-zone .v10-card');
                  const tCs = title ? window.getComputedStyle(title) : null;
                  const cCs = card ? window.getComputedStyle(card) : null;
                  return {
                    theme: ps ? ps.getAttribute('data-theme') : '',
                    surface: cs ? cs.getPropertyValue('--v-surface').trim() : '',
                    ink: cs ? cs.getPropertyValue('--v-ink').trim() : '',
                    accent: cs ? cs.getPropertyValue('--v-accent').trim() : '',
                    textColor: tCs ? tCs.color : '',
                    cardBg: cCs ? cCs.backgroundColor : '',
                  };
                }"""
            )
            if (
                th_res["theme"] != th
                or not th_res["surface"]
                or not th_res["ink"]
                or not th_res["accent"]
                or not th_res["textColor"]
                or th_res["textColor"] == th_res["cardBg"]
            ):
                theme_ok = False
                all_violations.append(f"Theme switch/tokens/contrast failed for '{th}': {th_res}")
            theme_surfaces[th] = th_res["surface"]
            if save_screenshots and th == "dark" and is_v10_schema:
                page.locator("#player-shell").screenshot(path=str(key_shot_dir / "13_dark_pillars.png"))
            if save_screenshots and companion_desktop.get("present"):
                comp_shot_dir = QA_SCREENSHOTS_DIR / subbab_id / "companion_themes"
                comp_shot_dir.mkdir(parents=True, exist_ok=True)
                comp_loc = page.locator("#companion-sheet-section")
                comp_loc.scroll_into_view_if_needed()
                comp_loc.screenshot(path=str(comp_shot_dir / f"companion_{th}.png"))
        if theme_surfaces.get("light") and theme_surfaces.get("dark") and theme_surfaces["light"] == theme_surfaces["dark"]:
            theme_ok = False
            all_violations.append(f"Theme 'light' and 'dark' share identical --v-surface: {theme_surfaces['light']}")
        page.evaluate("() => window.__skolacePlayer.setTheme('light')")

        # Gate 7: Capture 10 desktop key moments into output/logs/qa_v10_<episode_id>_screenshots/
        if save_screenshots and is_v10_schema:
            for kname, kt in (probes.get("key_shots") or {}).items():
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", kt)
                page.wait_for_timeout(350 if "quiz" in kname else 140)
                page.locator("#player-shell").screenshot(path=str(key_shot_dir / f"{kname}.png"))
    else:
        # Gate 7: Capture 2 mobile 800x360 key moments
        if save_screenshots and is_v10_schema:
            kshots = probes.get("key_shots") or {}
            if "03_pillars_all4" in kshots:
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", kshots["03_pillars_all4"])
                page.wait_for_timeout(160)
                page.locator("#player-shell").screenshot(path=str(key_shot_dir / "11_mobile_pillars.png"))
            if "08_quiz_pause" in kshots:
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", kshots["08_quiz_pause"])
                page.wait_for_timeout(350)
                page.locator("#player-shell").screenshot(path=str(key_shot_dir / "12_mobile_quiz.png"))

    context.close()

    max_y2 = max((c["metrics"]["maxY2"] for c in checkpoint_results), default=0.0)
    min_y1 = min((c["metrics"].get("minY1", 720.0) for c in checkpoint_results), default=720.0)
    max_ctrl = max((c["metrics"]["controlsHeight"] for c in checkpoint_results), default=0.0)
    vp_pass = (
        len(console_errors) == 0
        and len(console_warnings) == 0
        and len(page_errors) == 0
        and len(failed_requests) == 0
        and len(all_violations) == 0
        and len(slot_shift_issues) == 0
        and theme_ok
    )

    return {
        "viewport": f"{width}x{height}",
        "name": vp_name,
        "pseudo_fullscreen": pseudo_fullscreen,
        "pass": vp_pass,
        "renderer_mode": player_meta.get("rendererMode", ""),
        "sync_clock": sync_stats,
        "diagnostics": diag_summary,
        "write_probes": write_probe_results,
        "anchor_probe": anchor_probe_result,
        "surgery_probe": surgery_probe_result,
        "tax_slot_order": tax_slot_order_result,
        "svg_prop_stages": svg_prop_stage_results,
        "minY1": min_y1,
        "maxY2": max_y2,
        "controls_height": max_ctrl,
        "slot_shift_issues": slot_shift_issues,
        "slot_boxes": slot_ref_boxes,
        "console_errors": console_errors,
        "console_warnings": console_warnings,
        "page_errors": page_errors,
        "failed_requests": failed_requests,
        "theme_switch_ok": theme_ok,
        "companion_desktop": companion_desktop,
        "violation_count": len(all_violations),
        "violations": all_violations,
        "liveness": {
            "checked": len(liveness_windows),
            "alive": sum(1 for w in liveness_windows if w["alive"]),
            "ok": len(liveness_issues) == 0,
            "issues": liveness_issues,
            "windows": liveness_windows,
        },
        "checkpoints": checkpoint_results,
    }


def _audit_manifest_duration_sync(sid: str, timeline: dict[str, Any] | None) -> tuple[bool, list[str], dict[str, Any]]:
    """Verify web_player/lessons/manifest.json duration_sec matches timeline.json duration_sec."""
    manifest_path = WEB_LESSONS_DIR / "manifest.json"
    if not manifest_path.exists():
        return False, ["web_player/lessons/manifest.json tidak ditemukan."], {}
    try:
        raw = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        return False, [f"Gagal membaca manifest.json: {exc}"], {}
    entries = raw.get("lessons") if isinstance(raw, dict) else raw
    entry = next(
        (
            it for it in (entries or [])
            if isinstance(it, dict) and (it.get("episode_id") == sid or it.get("subbab_id") == sid)
        ),
        None,
    )
    if entry is None:
        return False, [f"Episode '{sid}' tidak ditemukan di manifest.json."], {}
    tl_dur = float((timeline or {}).get("duration_sec") or 0.0)
    mf_dur = float(entry.get("duration_sec") or 0.0)
    diff = abs(mf_dur - tl_dur)
    issues: list[str] = []
    if tl_dur <= 0 or diff > 0.05:
        issues.append(f"Durasi manifest.json ({mf_dur:.3f}s) != timeline.json ({tl_dur:.3f}s)")
    return len(issues) == 0, issues, {"manifest_duration_sec": mf_dur, "timeline_duration_sec": tl_dur, "diff_sec": round(diff, 3)}


def _run_v10_episode_qa(
    browser,
    base_url: str,
    sid: str,
    scene_data: dict[str, Any],
    timeline: dict[str, Any] | None,
    is_v10_schema: bool,
    is_custom_v10: bool,
    save_screenshots: bool,
) -> tuple[bool, dict[str, Any]]:
    """Run full V10 Multi-State QA Gate for a V10 JSON or custom V10 episode."""
    lint_ok = True
    lint_errors: list[str] = []
    lint_metrics: dict[str, Any] = {
        "total_queries": 0,
        "exact_hits": 0,
        "misses": 0,
        "max_speech_gap_sec": 0.0,
        "max_gap_pair": [],
        "hex_count": 0,
        "synthetic_cue_count": 0,
        "synthetic_cue_ratio": 0.0,
        "unique_svg_props": 0,
        "svg_props": [],
    }

    if is_v10_schema:
        if not timeline:
            lint_ok = False
            lint_errors.append("timeline.json tidak ditemukan untuk scene V10.")
        else:
            lint_ok, lint_errors, lint_metrics = validate_v10_scene(scene_data, timeline)

    manifest_ok, manifest_issues, manifest_info = _audit_manifest_duration_sync(sid, timeline)
    hex_issues, literal_issues = _audit_v10_codebase_hygiene(sid, scene_data, is_custom_v10=is_custom_v10)
    checkpoints = _build_v10_checkpoints(scene_data, timeline)
    cp_count_ok = 25 <= len(checkpoints) <= 35
    probes = _collect_v10_runtime_probes(scene_data, timeline)

    vp_desktop = _audit_v10_viewport(
        browser, base_url, sid, scene_data, timeline, checkpoints, "desktop_1280x720", 1280, 720, False, save_screenshots,
        is_v10_schema=is_v10_schema, probes=probes,
    )
    vp_mobile = _audit_v10_viewport(
        browser, base_url, sid, scene_data, timeline, checkpoints, "mobile_800x360", 800, 360, True, save_screenshots,
        is_v10_schema=is_v10_schema, probes=probes,
    )
    comp_rows = (scene_data.get("companion_reference_table") or {}).get("rows") or []
    comp_mobile = _audit_v10_companion_mobile_390(browser, base_url, sid, bool(comp_rows), save_screenshots)

    renderer_mode = vp_desktop.get("renderer_mode") or vp_mobile.get("renderer_mode") or ""
    expected_mode = "custom_v10" if is_custom_v10 else "v10_json"
    mode_ok = renderer_mode == expected_mode

    sync_clock = vp_desktop.get("sync_clock") or {}
    liveness_info = vp_desktop.get("liveness", {"checked": 0, "alive": 0, "ok": True, "issues": []})
    slot_shift_issues = sorted(set((vp_desktop.get("slot_shift_issues") or []) + (vp_mobile.get("slot_shift_issues") or [])))
    min_y1 = min(float(vp_desktop.get("minY1", 720.0)), float(vp_mobile.get("minY1", 720.0)))
    max_y2 = max(float(vp_desktop.get("maxY2", 0.0)), float(vp_mobile.get("maxY2", 0.0)))
    controls_height = float(vp_mobile.get("controls_height", 0.0))

    comp_desktop = vp_desktop.get("companion_desktop") or {}
    companion_table = {
        "present": bool(comp_rows),
        **comp_desktop,
        "mobile_390_horizontal_overflow": comp_mobile.get("horizontal_overflow", False),
        "mobile_390": comp_mobile,
        "pass": bool(comp_desktop.get("pass", True)) and bool(comp_mobile.get("pass", True)),
    }

    svg_props_list = list(lint_metrics.get("svg_props") or [])
    unique_svg_props = int(lint_metrics.get("unique_svg_props") or len(set(svg_props_list)))
    unique_props_ok = (not is_v10_schema) or (len(svg_props_list) > 0 and unique_svg_props == len(svg_props_list))
    synth_ratio = float(lint_metrics.get("synthetic_cue_ratio", 0.0))
    synth_ok = (not is_v10_schema) or (synth_ratio <= 0.05)

    sub_pass = (
        lint_ok
        and manifest_ok
        and unique_props_ok
        and synth_ok
        and cp_count_ok
        and mode_ok
        and len(hex_issues) == 0
        and len(literal_issues) == 0
        and len(slot_shift_issues) == 0
        and vp_desktop["pass"]
        and vp_mobile["pass"]
        and comp_mobile["pass"]
        and min_y1 >= 59.5
        and max_y2 <= 585.5
        and controls_height <= 56.5
    )

    status_tag = "PASS" if sub_pass else "FAIL"
    synth_cnt = int(lint_metrics.get("synthetic_cue_count", 0))
    cues_total = len(scene_data.get("cues") or [])
    max_gap = float(lint_metrics.get("max_speech_gap_sec", 0.0))
    exact_hits = int(sync_clock.get("exactHits", 0))
    total_q = int(sync_clock.get("totalQueries", 0))
    misses = int(sync_clock.get("misses", 0))
    live_tag = f"{liveness_info['alive']}/{liveness_info['checked']}"
    diag_info = vp_desktop.get("diagnostics") or {}

    print(
        f"[{status_tag}] {sid} ({scene_data.get('subtes')}) | mode={renderer_mode} | "
        f"cp={len(checkpoints)} | exactHits={exact_hits}/{total_q} misses={misses} | "
        f"diag(miss={len(diag_info.get('missingTargets') or [])}, svgTxt={len(diag_info.get('svgTextHighlights') or [])}, write={diag_info.get('writeCuesExecutedCount', 0)}) | "
        f"props={unique_svg_props}/{len(svg_props_list)} | maxGap={max_gap:.3f}s | synthRatio={synth_ratio:.4f} ({synth_cnt}/{cues_total}) | "
        f"slotShift={len(slot_shift_issues)} | live={live_tag} | y=[{min_y1:.1f},{max_y2:.1f}] | "
        f"ctrlH={controls_height:.1f}px | hex={len(hex_issues)} lit={len(literal_issues)}"
    )
    if not cp_count_ok:
        print(f"   ! [checkpoints] count={len(checkpoints)} di luar [25, 35]")
    if not mode_ok:
        print(f"   ! [rendererMode] '{renderer_mode}' != expected '{expected_mode}'")
    for mi in manifest_issues:
        print(f"   ! [manifest-sync] {mi}")
    for le in lint_errors:
        print(f"   ! [v10-lint] {le}")
    for hi in hex_issues:
        print(f"   ! [hex] {hi}")
    for li in literal_issues:
        print(f"   ! [anti-hardcode] {li}")
    for v in vp_desktop["violations"] + vp_mobile["violations"]:
        print(f"   ! {v}")
    for ce in vp_desktop["console_errors"] + vp_mobile["console_errors"]:
        print(f"   ! [console.error] {ce}")
    for cw in vp_desktop["console_warnings"] + vp_mobile["console_warnings"]:
        print(f"   ! [console.warn]  {cw}")
    if not comp_mobile["pass"]:
        print(f"   ! [mobile-390] overflow={comp_mobile['horizontal_overflow']}, errors={comp_mobile['page_errors']}")

    v10_report: dict[str, Any] = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "pass": sub_pass,
        "episode_id": sid,
        "subbab_id": sid,
        "subtes": scene_data.get("subtes"),
        "judul": scene_data.get("judul"),
        "schema_version": scene_data.get("schema_version") or "custom_v10",
        "renderer_mode": renderer_mode,
        "duration_sec": float((timeline or scene_data).get("duration_sec") or 0.0),
        "manifest_sync": {"ok": manifest_ok, "issues": manifest_issues, **manifest_info},
        "preview_only": bool(scene_data.get("preview_only", False)),
        "checkpoint_count": len(checkpoints),
        "sync_clock": sync_clock,
        "diagnostics": diag_info,
        "unique_svg_props": unique_svg_props,
        "max_speech_gap_sec": max_gap,
        "synthetic_cue_count": synth_cnt,
        "synthetic_cue_ratio": synth_ratio,
        "v10_lint": {"ok": lint_ok, "errors": lint_errors, "metrics": lint_metrics},
        "slot_shift_issues": slot_shift_issues,
        "minY1": min_y1,
        "maxY2": max_y2,
        "controls_height": controls_height,
        "hardcoded_hex_issues": hex_issues,
        "hardcoded_episode_literals": literal_issues,
        "liveness": liveness_info,
        "companion_table": companion_table,
        "viewports": {
            "desktop_1280x720": vp_desktop,
            "mobile_800x360": vp_mobile,
            "mobile_companion_390x844": comp_mobile,
        },
    }
    _atomic_write_json(LOGS_DIR / f"qa_v10_{sid}_report.json", v10_report)
    return sub_pass, v10_report


def main() -> int:
    args = parse_args()
    all_csv_ids = {r["episode_id"].strip() for r in load_rows()}
    if args.episode:
        target_ids = [s.strip() for s in args.episode.split(",") if s.strip()]
    elif args.subbab:
        target_ids = [s.strip() for s in args.subbab.split(",") if s.strip()]
    elif args.batch:
        target_ids = [r["episode_id"].strip() for r in get_batch_rows(args.batch.strip())]
    elif args.samples:
        target_ids = list(DEFAULT_SAMPLES)
    else:
        print("[ERROR] Tentukan salah satu: --episode, --subbab, --batch, atau --samples.")
        return 1

    server, port = _start_local_server()
    base_url = f"http://127.0.0.1:{port}"
    print(f"[SERVER] Serving {WEB_PLAYER_DIR} at {base_url}")

    report_items: list[dict[str, Any]] = []
    all_passed = True

    try:
        with sync_playwright() as p:
            browser = _launch_browser(p)
            for sid in target_ids:
                scene_path = WEB_LESSONS_DIR / sid / "scene.json"
                if not scene_path.exists():
                    print(f"[FAIL] {sid}: {scene_path} belum dibuat.")
                    all_passed = False
                    report_items.append({"subbab_id": sid, "pass": False, "error": "scene.json not found"})
                    continue

                scene_data = json.loads(scene_path.read_text(encoding="utf-8"))
                tl_path = WEB_LESSONS_DIR / sid / "timeline.json"
                timeline_data = json.loads(tl_path.read_text(encoding="utf-8")) if tl_path.exists() else None
                is_v10_schema = str(scene_data.get("schema_version") or "") == "10.0"
                is_custom_v10 = (WEB_PLAYER_DIR / "js" / "custom_lessons" / f"{sid}.js").exists()

                if is_v10_schema or is_custom_v10:
                    sub_pass, v10_item = _run_v10_episode_qa(
                        browser,
                        base_url,
                        sid,
                        scene_data,
                        timeline_data,
                        is_v10_schema,
                        is_custom_v10,
                        args.screenshots,
                    )
                    if not sub_pass:
                        all_passed = False
                    if not args.no_csv_update and sid in all_csv_ids:
                        update_row(sid, status_qa="PASS" if sub_pass else "FAIL")
                    report_items.append(v10_item)
                    continue

                variety_ok, variety_issues, variety_info = _audit_prop_variety(scene_data)
                sync_ok, sync_issues = _audit_choreography_sync(scene_data)
                v8_ok, v8_issues, v8_info = _audit_v8_density(scene_data)
                vp_desktop = _audit_viewport(
                    browser, base_url, sid, scene_data, "desktop", 1280, 720, False, args.screenshots
                )
                vp_mobile = _audit_viewport(
                    browser, base_url, sid, scene_data, "mobile_landscape", 800, 360, True, args.screenshots
                )

                liveness_info = vp_desktop.get("liveness", {"checked": 0, "alive": 0, "ok": True, "issues": []})
                liveness_ok = bool(liveness_info.get("ok", True)) and sync_ok
                sub_pass = vp_desktop["pass"] and vp_mobile["pass"] and variety_ok and liveness_ok and v8_ok
                if not sub_pass:
                    all_passed = False
                if not args.no_csv_update and sid in all_csv_ids:
                    update_row(sid, status_qa="PASS" if sub_pass else "FAIL")

                status_tag = "PASS" if sub_pass else "FAIL"
                d_max_y = max((c["metrics"]["maxY2"] for c in vp_desktop["checkpoints"]), default=0)
                m_max_y = max((c["metrics"]["maxY2"] for c in vp_mobile["checkpoints"]), default=0)
                m_ctrl = max((c["metrics"]["controlsHeight"] for c in vp_mobile["checkpoints"]), default=0)
                live_tag = f"{liveness_info['alive']}/{liveness_info['checked']}"
                print(
                    f"[{status_tag}] {sid} ({scene_data.get('subtes')}) | scenes={len(scene_data.get('scenes', []))} | "
                    f"actions={v8_info['total_actions']} | maxGap={v8_info['max_gap_sec']}s | "
                    f"props={variety_info['unique_count']} | live={live_tag} | "
                    f"desktop(maxY={d_max_y}, err={len(vp_desktop['console_errors'])}, viol={vp_desktop['violation_count']}) | "
                    f"mobile(maxY={m_max_y}, ctrlH={m_ctrl}px, err={len(vp_mobile['console_errors'])}, viol={vp_mobile['violation_count']})"
                )
                for vi in variety_issues:
                    print(f"   ! [prop-variety] {vi}")
                for si in sync_issues:
                    print(f"   ! [sync-gate] {si}")
                for di in v8_issues:
                    print(f"   ! [v8-density] {di}")
                for v in vp_desktop["violations"] + vp_mobile["violations"]:
                    print(f"   ! {v}")
                for ce in vp_desktop["console_errors"] + vp_mobile["console_errors"]:
                    print(f"   ! [console.error] {ce}")
                for cw in vp_desktop["console_warnings"] + vp_mobile["console_warnings"]:
                    print(f"   ! [console.warn]  {cw}")

                report_items.append(
                    {
                        "subbab_id": sid,
                        "subtes": scene_data.get("subtes"),
                        "judul": scene_data.get("judul"),
                        "director_mode": scene_data.get("director_mode", "v3"),
                        "preview_only": scene_data.get("preview_only"),
                        "scene_count": len(scene_data.get("scenes", [])),
                        "v8_density": v8_info,
                        "v8_density_ok": v8_ok,
                        "v8_density_issues": v8_issues,
                        "prop_variety": variety_info,
                        "prop_variety_ok": variety_ok,
                        "prop_variety_issues": variety_issues,
                        "liveness": liveness_info,
                        "liveness_ok": liveness_ok,
                        "sync_issues": sync_issues,
                        "pass": sub_pass,
                        "viewports": {
                            "desktop": vp_desktop,
                            "mobile_landscape": vp_mobile,
                        },
                    }
                )
            browser.close()
    finally:
        server.shutdown()
        server.server_close()

    report = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "all_passed": all_passed,
        "total_lessons": len(report_items),
        "passed_lessons": sum(1 for x in report_items if x.get("pass")),
        "results": report_items,
    }
    _atomic_write_json(QA_REPORT_PATH, report)
    print(f"[REPORT] Saved {QA_REPORT_PATH} (passed={report['passed_lessons']}/{report['total_lessons']})")
    return 0 if all_passed else 1


if __name__ == "__main__":
    raise SystemExit(main())

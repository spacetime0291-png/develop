"""V10 Multi-State Playwright QA & Visual Inspection Gate for ppu-02-01-p1.

Verifies:
  - 35+ checkpoints at Desktop (1280x720) & Mobile Landscape Fullscreen (800x360)
  - 100% exactHits on createSyncClock / atWord() (0 misses, 0 fuzzyFallbacks)
  - 0% overlap (including -kan moving-crate vs trajectory arc & quiz left vs right)
  - 0% overflow below y=585 or horizontal outside [20, 1260]
  - 0px layout shift on 4 slots of Peta 4 Golongan (tax-slot-1..4)
  - 0 console errors / warnings / page errors
  - 0 hardcoded hex colors in V10 JS & CSS sections
  - Companion Cheat Sheet Table across 4 themes (light, prism, velvet, dark) + 390px mobile + filter/search
"""

from __future__ import annotations

import functools
import http.server
import json
import re
import socketserver
import sys
import threading
import unicodedata
from datetime import datetime
from pathlib import Path
from typing import Any

from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WEB_PLAYER_DIR = PROJECT_ROOT / "web_player"
LOGS_DIR = PROJECT_ROOT / "output" / "logs"
SHOTS_DIR = LOGS_DIR / "qa_v10_screenshots"
REPORT_PATH = LOGS_DIR / "qa_v10_report.json"

THEMES = ["light", "prism", "velvet", "dark"]


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format: str, *args: Any) -> None:
        return


class _ReusableTCPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def _start_server() -> tuple[_ReusableTCPServer, int]:
    handler = functools.partial(_QuietHandler, directory=str(WEB_PLAYER_DIR))
    server = _ReusableTCPServer(("127.0.0.1", 0), handler)
    port = int(server.server_address[1])
    t = threading.Thread(target=server.serve_forever, daemon=True)
    t.start()
    return server, port


def _norm(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", unicodedata.normalize("NFKD", str(s or "").lower()))


def _find_word_time(tl: dict[str, Any], block_id: str, phrase: str, occ: int = 1) -> tuple[float, float]:
    blk = next(b for b in tl["blocks"] if b["id"] == block_id)
    words = blk["words"]
    toks = [_norm(t) for t in phrase.split() if _norm(t)]
    wnorms = [_norm(w["word"]) for w in words]
    matches = []
    for i in range(len(words) - len(toks) + 1):
        if wnorms[i : i + len(toks)] == toks:
            matches.append((float(words[i]["start"]), float(words[i + len(toks) - 1]["end"])))
    return matches[occ - 1]


def _build_dynamic_checkpoints(tl: dict[str, Any]) -> list[dict[str, Any]]:
    blks = {b["id"]: b for b in tl["blocks"]}
    qp = tl["quiz_pause"]
    w = lambda bid, ph, occ=1: _find_word_time(tl, bid, ph, occ)

    b2_step1_awal_end = w("b2_step1", "awal.")[1]
    b2_step1_kata_start = w("b2_step1", "Kata dasarnya")[0]
    pause_mid = (b2_step1_awal_end + b2_step1_kata_start) * 0.5

    return [
        {"label": "01_hook_start", "time": round(blks["b1_hook"]["start"] + 0.9, 3)},
        {"label": "02_hook_pesona_melt", "time": round(w("b1_hook", "hilang")[1] + 0.15, 3)},
        {"label": "03_hook_proses_lock", "time": round(w("b1_hook", "memproses")[1] + 0.25, 3)},
        {"label": "04_hook_perhati_shield", "time": round(w("b1_hook", "memperhatikan")[1] + 0.2, 3)},
        {"label": "05_hook_mission_teasers", "time": round(blks["b1_hook"]["end"] - 0.1, 3)},
        {"label": "06_tax_intro", "time": round(blks["b1_sub1"]["start"] + 1.2, 3)},
        {"label": "07_tax_slot1_prefiks", "time": round(w("b1_sub1", "dan ber")[1] + 0.4, 3)},
        {"label": "08_tax_slot2_infiks", "time": round(w("b1_sub1", "pada gelembung")[1] + 0.45, 3)},
        {"label": "09_tax_slot3_sufiks", "time": round(w("b1_sub1", "seperti kan dan i")[1] + 0.45, 3)},
        {"label": "10_tax_slot4_konfiks", "time": round(w("b1_sub1", "dan per an")[1] + 0.45, 3)},
        {"label": "11_tax_all4_bag1_focus", "time": round(blks["b1_sub1"]["end"] - 0.2, 3)},
        {"label": "12_kpts_banner", "time": round(w("b1_sub2", "dan es")[1] + 0.25, 3)},
        {"label": "13_kpts_syarat1_memesona", "time": round(w("b1_sub2", "memesona")[1] + 0.45, 3)},
        {"label": "14_kpts_syarat2_memproses", "time": round(w("b1_sub2", "memproses")[1] + 0.45, 3)},
        {"label": "15_kpts_syarat3_contrast", "time": round(blks["b1_sub2"]["end"] - 0.2, 3)},
        {"label": "16_dir_kan_moving", "time": round(w("b1_sub3", "menugaskan proyek")[1] + 0.35, 3)},
        {"label": "17_dir_i_stationary", "time": round(w("b1_sub3", "menugasi relawan")[1] + 0.35, 3)},
        {"label": "18_dir_bridge_dock", "time": round(blks["b1_end"]["end"] - 0.2, 3)},
        {"label": "19_stinger_b2", "time": round((blks["b1_end"]["end"] + blks["b2_setup"]["start"]) * 0.5, 3)},
        {"label": "20_surg_sentence_full", "time": round(blks["b2_setup"]["end"] - 0.3, 3)},
        {"label": "21_surg_pause_alive", "time": round(pause_mid, 3)},
        {"label": "22_surg_step1_memesona", "time": round(blks["b2_step1"]["end"] - 0.2, 3)},
        {"label": "23_surg_step2_memengaruhi", "time": round(blks["b2_step2"]["end"] - 0.2, 3)},
        {"label": "24_surg_step3_menugasi", "time": round(blks["b2_step3"]["end"] - 0.2, 3)},
        {"label": "25_surg_clean_sweep", "time": round(blks["b2_end"]["end"] - 0.2, 3)},
        {"label": "26_stinger_b3", "time": round((blks["b2_end"]["end"] + blks["b3_wrong1"]["start"]) * 0.5, 3)},
        {"label": "27_trap1_wrong_fox", "time": round(blks["b3_wrong1"]["end"] - 0.2, 3)},
        {"label": "28_trap1_right_ubah", "time": round(blks["b3_right1"]["end"] - 0.2, 3)},
        {"label": "29_trap2_wrong_mengaji", "time": round(blks["b3_wrong2"]["end"] - 0.2, 3)},
        {"label": "30_trap2_right_mengkaji", "time": round(blks["b3_right2"]["end"] - 0.2, 3)},
        {"label": "31_trap_3step_trik", "time": round(blks["b3_end"]["end"] - 0.2, 3)},
        {"label": "32_quiz_opt_a_only", "time": round(w("b4_premise", "alat panen")[1] - 0.1, 3)},
        {"label": "33_quiz_opt_ab_countdown", "time": round(qp["start"] + 0.5, 3)},
        {"label": "34_quiz_reveal_a", "time": round(blks["b4_reveal"]["end"] - 0.3, 3)},
        {"label": "35_anchor_end", "time": round(blks["b4_anchor"]["end"] - 0.2, 3)},
    ]


_JS_AUDIT_STAGE = r"""
(spec) => {
  const stage = document.getElementById("virtual-stage");
  const activeZone = document.getElementById("active-zone");
  const quizOverlay = document.getElementById("quiz-overlay");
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
    if (cs.display === "none" || cs.visibility === "hidden" || parseFloat(cs.opacity) < 0.05) return false;
    const r = el.getBoundingClientRect();
    return r.width > 1 && r.height > 1;
  }

  function intersectArea(a, b) {
    const ix = Math.max(0, Math.min(a.x2, b.x2) - Math.max(a.x1, b.x1));
    const iy = Math.max(0, Math.min(a.y2, b.y2) - Math.max(a.y1, b.y1));
    return ix * iy;
  }

  const violations = [];
  let maxY2 = 0;
  let minX1 = 1280;
  let maxX2 = 0;

  const stages = activeZone ? Array.from(activeZone.querySelectorAll(".sp-v10-stage, .sp-v10-stinger")).filter(isVisible) : [];
  const leafBoxes = [];

  stages.forEach((st) => {
    const sels = ".v10-card, .sp-v10-head, .sp-v10-tax-foot";
    Array.from(st.querySelectorAll(sels)).forEach((el) => {
      if (!isVisible(el)) return;
      const vb = toVirtual(el.getBoundingClientRect());
      maxY2 = Math.max(maxY2, vb.y2);
      minX1 = Math.min(minX1, vb.x1);
      maxX2 = Math.max(maxX2, vb.x2);
      if (vb.y2 > 585.5) violations.push(`Bottom overflow: ${el.id || el.className} y2=${vb.y2.toFixed(1)} > 585`);
      if (vb.x1 < 19.5 || vb.x2 > 1260.5) violations.push(`Horizontal clip: ${el.id || el.className} x=[${vb.x1.toFixed(1)}, ${vb.x2.toFixed(1)}]`);
      if (el.clientHeight > 0 && el.scrollHeight > el.clientHeight + 2) {
        violations.push(`Text vertical clip: ${el.id || el.className} scrollH=${el.scrollHeight} > clientH=${el.clientHeight}`);
      }
      if (!el.classList.contains("sp-v10-head")) {
        leafBoxes.push({ name: el.id || el.className, box: vb, el });
      }
    });

    // Check font sizes >= 14px inside active stage (normal text >= 16px, micro-pills >= 14px)
    Array.from(st.querySelectorAll("*")).forEach((el) => {
      if (!isVisible(el)) return;
      if (el.children.length > 0 && !el.classList.contains("sp-ink-line")) return;
      if (!el.textContent || !el.textContent.trim()) return;
      const fs = parseFloat(window.getComputedStyle(el).fontSize);
      const isPill = el.classList.contains("sp-v10-pill") || (el.closest && el.closest(".sp-v10-pill"));
      const minFs = isPill ? 14.0 : 15.5;
      if (Number.isFinite(fs) && fs < minFs) {
        violations.push(`Small font (${fs.toFixed(1)}px < ${minFs}px): '${el.textContent.trim().slice(0, 30)}'`);
      }
    });
  });

  // Pairwise card overlap
  for (let i = 0; i < leafBoxes.length; i++) {
    for (let j = i + 1; j < leafBoxes.length; j++) {
      if (leafBoxes[i].el.contains(leafBoxes[j].el) || leafBoxes[j].el.contains(leafBoxes[i].el)) continue;
      const area = intersectArea(leafBoxes[i].box, leafBoxes[j].box);
      if (area > 4.0) {
        violations.push(`Card overlap (${area.toFixed(1)}px2): '${leafBoxes[i].name}' vs '${leafBoxes[j].name}'`);
      }
    }
  }

  // Stage 02C crate vs trajectory arc collision check
  const dirKan = document.getElementById("dir-slot-kan");
  if (dirKan && isVisible(dirKan)) {
    const crateEl = dirKan.querySelector('[data-part="moving-crate"]');
    const arcEl = dirKan.querySelector('path[stroke-dasharray]');
    if (crateEl && arcEl && isVisible(crateEl) && isVisible(arcEl)) {
      const cVb = toVirtual(crateEl.getBoundingClientRect());
      const aVb = toVirtual(arcEl.getBoundingClientRect());
      const overlap = intersectArea(cVb, aVb);
      if (overlap > 1.0) {
        violations.push(`Stage 02C crate overlaps trajectory arc (${overlap.toFixed(1)}px2)`);
      }
    }
  }

  // Quiz overlay checks
  if (quizOverlay && isVisible(quizOverlay)) {
    const qVb = toVirtual(quizOverlay.getBoundingClientRect());
    maxY2 = Math.max(maxY2, qVb.y2);
    if (qVb.y2 > 585.5) violations.push(`quiz-overlay overflow y2=${qVb.y2.toFixed(1)}`);
    const leftPanel = document.querySelector(".sp-v10-quiz-left");
    if (leftPanel && isVisible(leftPanel)) {
      const lVb = toVirtual(leftPanel.getBoundingClientRect());
      const area = intersectArea(lVb, qVb);
      if (area > 2.0) violations.push(`Quiz left overlaps right (${area.toFixed(1)}px2)`);
    }
  }

  // Capture 4 taxonomy slot coordinates
  const taxBoxes = {};
  ["tax-slot-1", "tax-slot-2", "tax-slot-3", "tax-slot-4"].forEach((tid) => {
    const el = document.getElementById(tid);
    if (el) {
      const vb = toVirtual(el.getBoundingClientRect());
      taxBoxes[tid] = { x1: Math.round(vb.x1), y1: Math.round(vb.y1), w: Math.round(vb.w), h: Math.round(vb.h) };
    }
  });

  const controlsHeight = controlsBar ? controlsBar.getBoundingClientRect().height : 0;
  return {
    violations,
    maxY2: Number(maxY2.toFixed(1)),
    minX1: Number(minX1.toFixed(1)),
    maxX2: Number(maxX2.toFixed(1)),
    controlsHeight: Number(controlsHeight.toFixed(1)),
    docHorizontalOverflow: document.documentElement.scrollWidth > document.documentElement.clientWidth + 1,
    taxBoxes,
  };
}
"""


def _check_zero_hardcoded_hex() -> list[str]:
    issues: list[str] = []
    js_path = WEB_PLAYER_DIR / "js" / "custom_lessons" / "ppu-02-01-p1.js"
    js_txt = js_path.read_text(encoding="utf-8")
    hex_hits = re.findall(r"#[0-9a-fA-F]{3,8}\b", js_txt)
    if hex_hits:
        issues.append(f"Hardcoded hex in ppu-02-01-p1.js: {hex_hits[:5]}")

    css_path = WEB_PLAYER_DIR / "css" / "player.css"
    css_txt = css_path.read_text(encoding="utf-8")
    v10_idx = css_txt.find("V10 TACTILE EDITORIAL CRAFT")
    comp_idx = css_txt.find("Layer 2: Modern Companion Cheat Sheet Table")
    if v10_idx != -1:
        v10_hex = re.findall(r"#[0-9a-fA-F]{3,8}\b", css_txt[v10_idx:])
        if v10_hex:
            issues.append(f"Hardcoded hex in V10 CSS: {v10_hex[:5]}")
    if comp_idx != -1:
        comp_end = css_txt.find("V6.1 KINETIC", comp_idx)
        comp_hex = re.findall(r"#[0-9a-fA-F]{3,8}\b", css_txt[comp_idx:comp_end])
        if comp_hex:
            issues.append(f"Hardcoded hex in Companion CSS: {comp_hex[:5]}")
    return issues


def main() -> int:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    (SHOTS_DIR / "desktop_1280x720").mkdir(parents=True, exist_ok=True)
    (SHOTS_DIR / "mobile_800x360").mkdir(parents=True, exist_ok=True)
    (SHOTS_DIR / "companion_themes").mkdir(parents=True, exist_ok=True)

    tl_path = WEB_PLAYER_DIR / "lessons" / "ppu-02-01-p1" / "timeline.json"
    tl = json.loads(tl_path.read_text(encoding="utf-8"))
    checkpoints = _build_dynamic_checkpoints(tl)
    hex_issues = _check_zero_hardcoded_hex()

    server, port = _start_server()
    base_url = f"http://127.0.0.1:{port}/?lesson=ppu-02-01-p1&theme=light"

    report: dict[str, Any] = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "episode_id": "ppu-02-01-p1",
        "duration_sec": tl["duration_sec"],
        "tempo": tl["tempo"],
        "hardcoded_hex_issues": hex_issues,
        "viewports": {},
        "companion_table": {},
    }

    all_pass = len(hex_issues) == 0

    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True, channel="chrome")
            except Exception:
                try:
                    browser = p.chromium.launch(headless=True, channel="msedge")
                except Exception:
                    browser = p.chromium.launch(headless=True)

            # 1. Desktop 1280x720 full 35-checkpoint QA + syncClock stats
            ctx = browser.new_context(viewport={"width": 1280, "height": 720})
            page = ctx.new_page()
            console_errors: list[str] = []
            console_warnings: list[str] = []
            page_errors: list[str] = []
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else (console_warnings.append(m.text) if m.type == "warning" else None))
            page.on("pageerror", lambda e: page_errors.append(str(e)))

            page.goto(base_url, wait_until="networkidle")
            page.wait_for_function("() => Boolean(window.__skolacePlayer && window.__skolacePlayer.masterTl)")
            page.evaluate("() => { const h = document.getElementById('play-hero-overlay'); if (h) h.style.display='none'; }")

            sync_stats = page.evaluate("() => window.__skolacePlayer.syncClock.getStats()")
            if sync_stats["misses"] > 0 or sync_stats["fuzzyFallbacks"] > 0:
                all_pass = False

            desk_results = []
            desk_violations = []
            tax_slot_history = []
            for cp in checkpoints:
                page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", cp["time"])
                page.wait_for_timeout(120)
                res = page.evaluate(_JS_AUDIT_STAGE, cp)
                if cp["label"].startswith(("07_", "08_", "09_", "10_", "11_")):
                    tax_slot_history.append((cp["label"], res["taxBoxes"]))
                if res["violations"]:
                    all_pass = False
                    desk_violations.append({"label": cp["label"], "violations": res["violations"]})
                desk_results.append({"label": cp["label"], "time": cp["time"], "maxY2": res["maxY2"], "violations": res["violations"]})
                page.locator("#player-shell").screenshot(path=str(SHOTS_DIR / "desktop_1280x720" / f"{cp['label']}.png"))

            # Verify 0px shift on 4 taxonomy slots
            tax_shift_issues = []
            if tax_slot_history:
                ref_boxes = tax_slot_history[0][1]
                for lbl, boxes in tax_slot_history[1:]:
                    for tid in ("tax-slot-1", "tax-slot-2", "tax-slot-3", "tax-slot-4"):
                        if boxes.get(tid) != ref_boxes.get(tid):
                            tax_shift_issues.append(f"{lbl} {tid} shifted: {boxes.get(tid)} vs {ref_boxes.get(tid)}")
            if tax_shift_issues or console_errors or console_warnings or page_errors:
                all_pass = False

            report["sync_clock"] = sync_stats
            report["viewports"]["desktop_1280x720"] = {
                "pass": len(desk_violations) == 0 and len(tax_shift_issues) == 0 and not console_errors and not console_warnings and not page_errors,
                "console_errors": console_errors,
                "console_warnings": console_warnings,
                "page_errors": page_errors,
                "tax_shift_issues": tax_shift_issues,
                "tax_slot_boxes": tax_slot_history[0][1] if tax_slot_history else {},
                "violations": desk_violations,
                "checkpoints": desk_results,
            }

            # 2. Companion Cheat Sheet Table QA across 4 themes + filter/search
            comp_filter_results = {}
            for cat_name in ["1. Prefiks", "2. Infiks", "3. Sufiks", "4. Konfiks", "Semua"]:
                page.locator(".companion-filter-pill", has_text=cat_name).click()
                page.wait_for_timeout(80)
                badge_txt = page.locator("#companion-count-badge").inner_text()
                row_cnt = page.locator("#companion-tbody tr:not(.companion-group-row):not(:has(.companion-empty-state))").count()
                comp_filter_results[cat_name] = {"badge": badge_txt, "rows": row_cnt}

            page.locator("#companion-search-input").fill("memesona")
            page.wait_for_timeout(80)
            search_rows = page.locator("#companion-tbody tr:not(.companion-group-row):not(:has(.companion-empty-state))").count()
            page.locator("#companion-search-input").fill("")
            page.wait_for_timeout(80)

            if comp_filter_results["1. Prefiks"]["rows"] != 8 or comp_filter_results["Semua"]["rows"] != 20 or search_rows != 1:
                all_pass = False

            for th in THEMES:
                page.locator(f'.theme-btn[data-set-theme="{th}"]').click()
                page.wait_for_timeout(120)
                comp_loc = page.locator("#companion-sheet-section")
                comp_loc.scroll_into_view_if_needed()
                comp_loc.screenshot(path=str(SHOTS_DIR / "companion_themes" / f"companion_{th}.png"))

            # Also capture stage themes on Hook & Peta 4 Golongan & -kan vs -i
            page.locator('.theme-btn[data-set-theme="dark"]').click()
            page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", checkpoints[10]["time"])
            page.wait_for_timeout(120)
            page.locator("#player-shell").screenshot(path=str(SHOTS_DIR / "companion_themes" / "stage_tax_dark.png"))
            page.locator('.theme-btn[data-set-theme="light"]').click()
            ctx.close()

            # 3. Mobile Companion Table 390x844
            m_comp_ctx = browser.new_context(viewport={"width": 390, "height": 844})
            m_comp_page = m_comp_ctx.new_page()
            m_comp_page.goto(base_url, wait_until="networkidle")
            m_comp_page.wait_for_function("() => Boolean(window.__skolacePlayer)")
            m_comp_overflow = m_comp_page.evaluate("() => document.documentElement.scrollWidth > document.documentElement.clientWidth + 1")
            comp_390 = m_comp_page.locator("#companion-sheet-section")
            comp_390.scroll_into_view_if_needed()
            m_comp_page.wait_for_timeout(120)
            comp_390.screenshot(path=str(SHOTS_DIR / "companion_themes" / "companion_mobile_390px.png"))
            if m_comp_overflow:
                all_pass = False
            m_comp_ctx.close()

            report["companion_table"] = {
                "filter_results": comp_filter_results,
                "search_memesona_rows": search_rows,
                "mobile_390_horizontal_overflow": m_comp_overflow,
            }

            # 4. Mobile Landscape Fullscreen 800x360
            m_ctx = browser.new_context(viewport={"width": 800, "height": 360})
            m_page = m_ctx.new_page()
            m_errors: list[str] = []
            m_page.on("pageerror", lambda e: m_errors.append(str(e)))
            m_page.goto(base_url, wait_until="networkidle")
            m_page.wait_for_function("() => Boolean(window.__skolacePlayer && window.__skolacePlayer.masterTl)")
            m_page.evaluate("() => { document.getElementById('player-shell').classList.add('is-pseudo-fullscreen'); const h = document.getElementById('play-hero-overlay'); if (h) h.style.display='none'; }")
            m_page.wait_for_timeout(120)

            mob_indices = [0, 4, 6, 7, 8, 9, 10, 12, 15, 16, 21, 26, 31, 33, 34]
            mob_violations = []
            mob_max_ctrl = 0.0
            for idx in mob_indices:
                cp = checkpoints[idx]
                m_page.evaluate("(t) => window.__skolacePlayer.seekTo(t)", cp["time"])
                m_page.wait_for_timeout(120)
                res = m_page.evaluate(_JS_AUDIT_STAGE, cp)
                mob_max_ctrl = max(mob_max_ctrl, res["controlsHeight"])
                if res["violations"] or res["controlsHeight"] > 56.5 or res["docHorizontalOverflow"]:
                    all_pass = False
                    mob_violations.append({"label": cp["label"], "violations": res["violations"], "ctrlH": res["controlsHeight"]})
                m_page.screenshot(path=str(SHOTS_DIR / "mobile_800x360" / f"{cp['label']}.png"))
            if m_errors:
                all_pass = False
            report["viewports"]["mobile_800x360"] = {
                "pass": len(mob_violations) == 0 and not m_errors,
                "max_controls_height": mob_max_ctrl,
                "page_errors": m_errors,
                "violations": mob_violations,
            }
            m_ctx.close()
            browser.close()
    finally:
        server.shutdown()

    report["pass"] = all_pass
    REPORT_PATH.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"[QA V10 {'PASS' if all_pass else 'FAIL'}] exactHits={sync_stats['exactHits']}/{sync_stats['totalQueries']} "
          f"misses={sync_stats['misses']} fuzzy={sync_stats['fuzzyFallbacks']} | hex_issues={len(hex_issues)} | "
          f"desk_viol={len(report['viewports']['desktop_1280x720']['violations'])} | "
          f"mob_viol={len(report['viewports']['mobile_800x360']['violations'])} | "
          f"tax_shift={len(report['viewports']['desktop_1280x720']['tax_shift_issues'])}")
    return 0 if all_pass else 1


if __name__ == "__main__":
    raise SystemExit(main())

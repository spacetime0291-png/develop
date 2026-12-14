# Specification — SkolAce V10 Data-Driven Architecture (Gelombang 1)

Status: FINALIZED

## Problem Statement

Currently only `ppu-02-01-p1` achieves V10 Tactile Editorial Craft quality via a bespoke 2,317-line script (`web_player/js/custom_lessons/ppu-02-01-p1.js`), `web_player/js/writing_kit.js`, and `scripts/qa_v10_pilot.py`. Other episodes such as `pbm-01-03` fall back to Path 2 (`scene_engine.js` + `templates/index.js`) with coarser synchronization, static frames, and no V10 multi-state QA gate.

## Goal (Gelombang 1)

Generalize V10 architecture (`writing_kit.js`, `createSyncClock` / `atWord` 100% exact sync, `reserveGrid` 0px layout shift, duotone SVG craft, and multi-state Playwright QA) into a modular data-driven runtime and compiler (`schema_version: "10.0"`), and prove it empirically on `pbm-01-03` without writing bespoke per-episode JS.

## Hard Constraints

1. **Zero Regression on Gold Reference:** Do NOT modify `web_player/js/custom_lessons/ppu-02-01-p1.js`.
2. **Modular File Budget:** Do NOT add code to monolithic `web_player/js/templates/index.js` or `web_player/css/player.css`. All new runtime modules go into `web_player/js/v10/` and `web_player/css/v10_stage.css`, each strictly `< 400` lines.
3. **Theme & Token Isolation:** 0 hardcoded hex colors (`#[0-9a-fA-F]{3,8}`); 100% `var(--v-*)` and `color-mix(in srgb, ...)` scoped under `.skolace-player` across all 4 themes (`light`, `prism`, `velvet`, `dark`).
4. **Scope Lock:** Gelombang 1 covers V10 engine foundation, Kit Bahasa (`T07`/`T08`) parametric actors, `pbm-01-03` V10 compilation, SSOT `manifest.json` + sync validator fixes, and generic V10 QA in `05_qa_web_player.py`. Do NOT build PK/PM, PU, or LBI/LBE kits yet.

## Definition of Done (Gelombang 1)

1. `pbm-01-03` compiles to `"schema_version": "10.0"` `scene.json` and renders 100% via `window.SkolAceV10Engine` with 0 lines in `custom_lessons/pbm-01-03.js`.
2. `.\.venv\Scripts\python.exe scripts\05_qa_web_player.py --subbab pbm-01-03` reports full **PASS**:
   - `sync_clock.misses == 0` and `exactHits == totalQueries`
   - `max_speech_gap <= 2.2s`
   - `0px layout shift` across reserved slots
   - `maxY2 <= 585`, `20 <= x <= 1260`
   - `0` hardcoded hex colors
   - `0` console/page errors on Desktop `1280×720` and Mobile `800×360` (`controls_height <= 56px`), 4 themes, and Companion Table filter/search/390px mobile.
3. `ppu-02-01-p1` passes `qa_v10_pilot.py` and `05_qa_web_player.py --subbab ppu-02-01-p1` without regression, and `web_player/lessons/manifest.json` matches actual `timeline.json` durations (`369.228s` for `ppu-02-01-p1`, `379.295s` for `pbm-01-03`).

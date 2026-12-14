---
phase: 1
plan: 6
wave: 3
depends_on:
  - "1-04"
  - "1-05"
files_modified:
  - scripts/05_qa_web_player.py
  - output/logs/qa_v10_pbm-01-03_report.json
  - output/logs/web_qa_report.json
autonomous: true
gap_closure: false
must_haves:
  truths:
    - "scripts/05_qa_web_player.py supports any V10 episode generically (25-35 dynamic checkpoints derived from stages[]/cues[] or timeline blocks, without per-episode hardcoding)"
    - "05_qa_web_player.py enforces sync_clock.misses == 0 & exactHits == totalQueries, max_speech_gap <= 2.2s, synthetic_cue_ratio tracked, 0px layout shift on reserved slots, maxY2 <= 585, 0 hardcoded hex, 0 pbm-01-03 literals in compiler/v10 JS, 0 console/page errors, Desktop 1280x720 + Mobile 800x360 (controls <= 56px), 4 themes, and Companion Table search/overflow"
    - "Terminal output is concise (PASS/FAIL summary + FAIL checkpoints only) and writes full details to output/logs/qa_v10_<id>_report.json"
    - "pbm-01-03 passes 05_qa_web_player.py --subbab pbm-01-03 via SkolAceV10Engine (rendererMode == v10_json), dry-compile passes on ppu-02-01-p1 without overwriting scene.json, AND ppu-02-01-p1 passes without regression"
  artifacts:
    - "scripts/05_qa_web_player.py upgraded with generic V10 multi-state QA gate"
    - "output/logs/qa_v10_pbm-01-03_report.json exists with pass: true"
  key_links:
    - "05_qa_web_player.py queries window.__skolacePlayer.syncClock.getStats(), validates V10 .sp-v10-stage/.sp-v10-stinger bounding boxes, and imports validate_v10_scene from src.scene_linter"
---

# Plan 1.6: Generic V10 QA Gate & Empirical Verification

<objective>
Lift all strict V10 checks from `scripts/qa_v10_pilot.py` into `scripts/05_qa_web_player.py` so it works generically for any V10 episode (25–35 dynamic checkpoints, 0px slot shift, 100% exactHits, `max_speech_gap <= 2.2s`, 0 hex, 4 themes, Companion Table, 1280×720 & 800×360, concise CLI output + `output/logs/qa_v10_<id>_report.json`), then prove Gelombang 1 end-to-end on `pbm-01-03` and `ppu-02-01-p1`.

Purpose: Establish one unified, automated V10 quality gate for scaling to 152 episodes and empirically verify Definition of Done Gelombang 1.
Output: Upgraded `scripts/05_qa_web_player.py` and passing QA reports for `pbm-01-03` and `ppu-02-01-p1`.
</objective>

<context>
Load for context:
- .gsd/SPEC.md
- scripts/qa_v10_pilot.py
- scripts/05_qa_web_player.py
- src/scene_linter.py
- web_player/lessons/manifest.json
</context>

<tasks>

<task type="auto">
  <name>Upgrade scripts/05_qa_web_player.py with generic V10 Multi-State QA Gate</name>
  <files>scripts/05_qa_web_player.py</files>
  <action>
    Upgrade `scripts/05_qa_web_player.py` (preserving legacy V3/V7 support while adding full V10 mode when `scene_data.get("schema_version") == "10.0"` OR `player.useCustomLesson` is true):
    1. **Generic V10 Dynamic Checkpoints (`_build_v10_checkpoints(scene_data, timeline)`):**
       - Automatically generate 25–35 checkpoints from `scene_data.stages[]` + `scene_data.cues[]` (stage enter+0.4s, cue midpoints sampled evenly across stages, stinger midpoints, quiz premise, `quiz_pause.start + 0.5s`, `quiz_reveal`, `b4_anchor` end) — ZERO hardcoded episode IDs or lesson-specific phrases! (When `useCustomLesson` has no V10 `stages[]`, derive 25–35 checkpoints uniformly from `timeline["blocks"]` + `quiz_pause`).
    2. **Generic V10 DOM & Layout Shift Audit (`_JS_AUDIT_V10_STAGE`):**
       - Inspect visible `.sp-v10-stage, .sp-v10-stinger` inside `#active-zone`, `.v10-card, .sp-v10-head, .sp-v10-tax-foot`, and `#quiz-overlay` + `.sp-v10-quiz-left`.
       - Enforce `maxY2 <= 585.5`, `20 <= x <= 1260`, `0` text clip, `0` pairwise card overlap, min font sizes (`>= 15.5px` normal, `>= 14px` `.sp-v10-pill`).
       - Capture bounding boxes of all visible `.sp-reserved-slot` / `[data-slot-id]` elements keyed by `(stageId, slotId)` across checkpoints and verify **0px layout shift** within each stage while slots reveal.
       - Check `window.__skolacePlayer.syncClock.getStats()` -> require `misses == 0`, `fuzzyFallbacks == 0`, `exactHits == totalQueries > 0`.
       - Verify `liveness` across stage windows (no static dead frames).
    3. **Pre-Flight Sync, Semantic Health & Anti-Hardcode Audit:**
       - For V10 `scene.json`, run `validate_v10_scene(scene_data, timeline)` -> assert `max_speech_gap_sec <= 2.2`, `hex_count == 0`, and surface `synthetic_cue_ratio` (and `synthetic_cue_count`) inside the report JSON & concise CLI summary.
       - Scan `web_player/css/v10_stage.css`, `web_player/js/v10/*.js`, and `scripts/v10_compiler_bahasa.py` for hardcoded hex colors (`#[0-9a-fA-F]{3,8}\b`) -> assert `0`, and assert `scripts/v10_compiler_bahasa.py` + `web_player/js/v10/*.js` contain `0` `pbm-01-03`-specific word literals (`analisa`, `aktifitas`, `resiko`, `sekadar`, `karier`).
    4. **Companion Table & Multi-Viewport / 4-Theme Audit:**
       - Desktop `1280×720` + Mobile Landscape `800×360` (`controlsHeight <= 56.5px`, `0` horizontal scroll) + Mobile Portrait `390×844` Companion Table overflow check + 4 themes (`light`, `prism`, `velvet`, `dark`) + Companion filter pills & search input check (read sample search token dynamically from first row of `companion_reference_table`, not hardcoded `"memesona"`!).
    5. **Concise Terminal Output + Per-Episode Report:**
       - Write detailed JSON to `output/logs/qa_v10_<id>_report.json` (and continue writing `output/logs/web_qa_report.json`).
       - Keep terminal stdout concise: 1 summary line per episode (`[PASS/FAIL] ... exactHits=... maxGap=... synthRatio=... maxY2=...`) plus ONLY failing checkpoints/violations if any.

    AVOID: Hardcoding `"pbm-01-03"`, `"ppu-02-01-p1"`, `"tax-slot-1"`, or `"memesona"` inside `05_qa_web_player.py`.
    USE: Dynamic discovery from `scene.json`, `timeline.json`, `.sp-reserved-slot`, and `companion_reference_table`.
  </action>
  <verify>
    `.\.venv\Scripts\python.exe -m py_compile scripts/05_qa_web_player.py` exits 0.
  </verify>
  <done>`scripts/05_qa_web_player.py` compiles cleanly and implements generic V10 multi-state QA checks, anti-hardcode checks, and `synthetic_cue_ratio` reporting.</done>
</task>

<task type="auto">
  <name>Run empirical QA verification on pbm-01-03 and regression check on ppu-02-01-p1</name>
  <files>output/logs/qa_v10_pbm-01-03_report.json, output/logs/web_qa_report.json</files>
  <action>
    Run the full empirical verification suite:
    1. Run `.\.venv\Scripts\python.exe scripts\05_qa_web_player.py --subbab pbm-01-03 --screenshots`
    2. Confirm `output/logs/qa_v10_pbm-01-03_report.json` shows `pass: true`, `renderer_mode: "v10_json"`, `sync_clock.misses == 0`, `sync_clock.exactHits == sync_clock.totalQueries`, `max_speech_gap_sec <= 2.2`, `synthetic_cue_ratio` recorded, `slot_shift_issues == []`, `maxY2 <= 585`, `hardcoded_hex_issues == []`, `hardcoded_episode_literals == []`, `0` console/page errors on Desktop `1280×720` & Mobile `800×360` (`controls_height <= 56`).
    3. If ANY checkpoint fails, inspect ONLY the FAIL PNG screenshot(s) (max 3 images per turn), diagnose and fix the root cause in the responsible V10 module or compiler, recompile if needed, and re-run `05_qa_web_player.py --subbab pbm-01-03 --screenshots` until full PASS.
    4. **Cross-Episode Generality Dry-Compile (`ppu-02-01-p1`):** Run non-destructive in-memory compile + `validate_v10_scene` on `output/scripts_json/ppu-02-01-p1.json` + `web_player/lessons/ppu-02-01-p1/timeline.json` (WITHOUT overwriting production `web_player/lessons/ppu-02-01-p1/scene.json`), confirming `ok == True`, `misses == 0`, `max_speech_gap_sec <= 2.2`, `hex_count == 0`, proving `v10_compiler_bahasa.py` works generically across `T07`/`T08`.
    5. Run regression checks on `ppu-02-01-p1`:
       - `.\.venv\Scripts\python.exe scripts\qa_v10_pilot.py`
       - `.\.venv\Scripts\python.exe scripts\05_qa_web_player.py --subbab ppu-02-01-p1 --no-csv-update`
       Verify both PASS and confirm `web_player/lessons/manifest.json` has `duration_sec == 369.228` for `ppu-02-01-p1` and `379.295` for `pbm-01-03`.
    6. Verify `web_player/js/custom_lessons/ppu-02-01-p1.js` and `web_player/lessons/ppu-02-01-p1/scene.json` are unmodified, and `web_player/js/custom_lessons/pbm-01-03.js` does not exist.

    AVOID: Bulk-opening PASS screenshots, relaxing QA thresholds, or overwriting production `ppu-02-01-p1/scene.json`.
    USE: Minimal visual inspection (FAIL screenshots only), strict empirical proof from saved JSON reports, anti-hardcode assertions, and non-destructive cross-episode dry-compile.
  </verify>
  <verify>
    1. `.\.venv\Scripts\python.exe scripts\05_qa_web_player.py --subbab pbm-01-03 --screenshots` exits 0
    2. Anti-hardcode assertion across `scripts/v10_compiler_bahasa.py` and `web_player/js/v10/*.js` exits 0
    3. Non-destructive `ppu-02-01-p1` dry-compile + `validate_v10_scene` check exits 0
    4. `.\.venv\Scripts\python.exe scripts\qa_v10_pilot.py` exits 0
    5. `.\.venv\Scripts\python.exe scripts\05_qa_web_player.py --subbab ppu-02-01-p1 --no-csv-update` exits 0
  </verify>
  <done>`pbm-01-03` passes full V10 multi-state QA via `SkolAceV10Engine`, anti-hardcode + `ppu-02-01-p1` dry-compile prove cross-episode generality, `ppu-02-01-p1` passes with zero regression, and `manifest.json` is SSOT-synced.</done>
</task>

</tasks>

<verification>
- [ ] `05_qa_web_player.py --subbab pbm-01-03 --screenshots` exits 0 with 100% exactHits, 0 misses, max_speech_gap <= 2.2s, synthetic_cue_ratio logged, 0px layout shift, maxY2 <= 585, 0 hardcoded hex
- [ ] `scripts/v10_compiler_bahasa.py` and `web_player/js/v10/*.js` contain 0 `pbm-01-03`-specific literals (`analisa`, `aktifitas`, `resiko`, `sekadar`, `karier`)
- [ ] Non-destructive dry-compile on `ppu-02-01-p1` passes `validate_v10_scene` without altering `ppu-02-01-p1/scene.json`
- [ ] `qa_v10_pilot.py` and `05_qa_web_player.py --subbab ppu-02-01-p1` pass with 0 regression
- [ ] `custom_lessons/pbm-01-03.js` does not exist; `ppu-02-01-p1.js`, `templates/index.js`, `css/player.css` untouched
- [ ] `manifest.json` synced to `369.228s` (`ppu-02-01-p1`) and `379.295s` (`pbm-01-03`)
</verification>

<success_criteria>
- Gelombang 1 Definition of Done 100% empirically verified
</success_criteria>

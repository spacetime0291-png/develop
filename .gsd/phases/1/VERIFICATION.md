---
phase: 1
verified: 2026-12-14T11:48:30+07:00
status: passed
score: 18/18 must-haves verified
is_re_verification: false
---

# Phase 1 Verification — Gelombang 1: V10 Core Engine, Kit Bahasa (`T07`/`T08`), SSOT Sync & `pbm-01-03` Proof

## Must-Haves

### Truths

| # | Truth | Status | Evidence |
|---|-------|--------|----------|
| 1 | Declarative `schema_version: "10.0"` stages, 5 layout presets (`hero_hook`, `grid_2x2_tactile`, `workbench_rail`, `contrast_vertical`, `quiz_v10_stage`), and word-anchored cues execute deterministically on `SkolAceWritingKit` with `0px` reserved-slot layout shift and flexible 2–6 card slots inside `.sp-active-zone` (`maxY2 <= 585`) | ✓ VERIFIED | Live Chromium test across `n=2..6` on `hero_hook` (`maxY2=585`) & `grid_2x2_tactile` (`maxY2=432..456`); `05_qa_web_player.py --subbab pbm-01-03` (`slotShift=0`, `maxY2=581.0`, `exactHits=112/112`, `misses=0`, `live=18/18`) |
| 2 | All 12 cue operations (`writeText`, `writeWordSequence`, `drawSvgStroke`, `vocalHighlight`, `svgPartSpotlight`, `charSurgery`, `strikethrough`, `focusSlot`, `dimSiblings`, `revealQuizOption`, `revealQuizAnswer`, `showAnchor`) preserve `.sp-ink-nib` finesse and scrub-safety | ✓ VERIFIED | Read `v10_ops.js` (lines 9–387, all 12 ops in `DISPATCH` + `tickRanges` cleanup in `stage_engine_v10.js:343–358`); Chromium execution of all 12 ops (`supportedOps=12`, `tlTweens=54`, `BROWSER_ERRORS=[]`) and scrub test on `pbm-01-03` (`nibs=75`, `0` errors) |
| 3 | Zero hardcoded hex colors and all selectors scoped under `.skolace-player`; every new V10 module `< 400` lines; 4 themes (`light`, `prism`, `velvet`, `dark`) work cleanly | ✓ VERIFIED | Regex scan `#[0-9a-fA-F]{3,8}\b` returned `0` hits across all 8 new V10 files & `pbm-01-03/scene.json`; every selector in `v10_stage.css` (280 lines) starts with `.skolace-player`; all 8 new modules strictly `< 400` lines; Playwright `theme_switch_ok: True` |
| 4 | All 5 Kit Bahasa parametric duotone SVG actors (`ear_vs_eye_duotone`, `tactile_pillar_card`, `proofread_surgery_rail`, `contrast_radar_duotone`, `quiz_context_panel`) accept dynamic params, expose `<g data-part="...">` hooks, and contain 0 episode literals | ✓ VERIFIED | Read `actors_bahasa.js` (371 lines) & `actors_bahasa_panels.js` (389 lines); verified 5 registered functions on `window.SkolAceV10Actors` in Chromium; literal scan `analisa|aktifitas|resiko|sekadar|karier|Akhiran Asing` returned `0` hits |
| 5 | `src/scene_linter.py` validates V10 scenes (`0` misses, `max_speech_gap <= 2.2s`, `0` hex) while keeping V3/V7 `sanitize_and_lint` intact | ✓ VERIFIED | `validate_v10_scene` passed on `pbm-01-03` (`exact_hits=108/108`, `misses=0`, `max_speech_gap_sec=1.948`, `hex_count=0`, `synthetic_cue_ratio=0.49`) and rejected injected hex (`hex_caught=1`) and missed phrase (`miss_caught=1`); 1-arg `sanitize_and_lint` passed on V7 `ppu-02-01-p1/scene.json` |
| 6 | `src/manifest_sync.py` syncs `web_player/lessons/manifest.json` from `timeline.json` durations (`369.228s` / `379.295s`), and `scripts/03b_pace_audio.py` calls it and logs `bgm_lofi.wav` status | ✓ VERIFIED | `03b_pace_audio.py --dry-run` exited 0 logging `[BGM] MISSING: bgm_mixed=False — siapkan assets_audio/bgm_lofi.wav untuk BGM -26/-23 dB`; `manifest.json` matches `timeline.json` (`ppu-02-01-p1: 369.228`, `pbm-01-03: 379.295`, `bgm_lofi_present: false`) |
| 7 | `web_player/index.html` and `web_player/js/engine.js` load V10 CSS/JS in dependency order and dispatch `schema_version === "10.0"` to `SkolAceV10Engine.build` with Path 1 preservation and `?renderer=v10json` override | ✓ VERIFIED | Inspected `index.html:25,519-525` and `engine.js:1106-1210,1948-1961`; Chromium verified `?lesson=ppu-02-01-p1` -> `custom_v10`, `?renderer=v10json` on V7 -> `data_v7`, and `?renderer=v10json` with mocked V10 JSON -> `v10_json` (`useV10Engine=True`, `schemaVersion="10.0"`) |
| 8 | `scripts/v10_compiler_bahasa.py` + `scripts/04_build_web_scene.py` compile `pbm-01-03` to `"schema_version": "10.0"` with `companion_reference_table`, exact `quiz_pause`, 0 custom JS, and dry-compile cleanly on `ppu-02-01-p1` | ✓ VERIFIED | `pbm-01-03/scene.json` (`schema_version="10.0"`, 9 stages, 100 cues, 62 companion rows, `quiz_pause: start=348.03, answer_start=352.53, duration_sec=379.295`); `custom_lessons/pbm-01-03.js` exists=`False`; `ppu-02-01-p1` dry-compile `validate_v10_scene` passed (`104/104` hits, `misses=0`, `gap=2.109s <= 2.2`, `hex=0`, `ppu-02-01-p1/scene.json` hash unchanged) |
| 9 | `scripts/05_qa_web_player.py` enforces generic V10 multi-state QA (25–35 checkpoints, sync, speech gap, slot shift, `maxY2 <= 585`, 0 hex/literals, 1280×720 + 800×360 `controls<=56px`, 4 themes, Companion Table + 390px mobile) with `pbm-01-03` PASS and `ppu-02-01-p1` zero regression | ✓ VERIFIED | `05_qa_web_player.py --subbab pbm-01-03 --screenshots` PASS; `qa_v10_pilot.py` PASS (`exactHits=139/139`); `05_qa_web_player.py --subbab ppu-02-01-p1,pbm-01-03 --no-csv-update` PASS (`passed=2/2`); protected gold reference SHA-256 hashes & timestamps untouched |

### Artifacts

| Artifact | Exists | Line Count / Size | Substantive | Wired | Static Hygiene |
|---|---|---|---|---|---|
| `web_player/css/v10_stage.css` | ✓ | 280 lines (`<400`) | ✓ (5 presets, `.v10-card`, surgery, stinger) | ✓ (`index.html:25`) | 0 hex, 100% `.skolace-player` |
| `web_player/js/v10/v10_layout.js` | ✓ | 331 lines (`<400`) | ✓ (`resolveAnchor`, `makeStage`, `makeStinger`, 5 presets) | ✓ (`index.html:520`, `stage_engine_v10.js`) | 0 hex, 0 literals, `node --check` 0 |
| `web_player/js/v10/v10_ops.js` | ✓ | 387 lines (`<400`) | ✓ (all 12 cue ops) | ✓ (`index.html:521`, `stage_engine_v10.js`) | 0 hex, 0 literals, `node --check` 0 |
| `web_player/js/v10/stage_engine_v10.js` | ✓ | 384 lines (`<400`) | ✓ (`SkolAceV10Engine.build`, quiz contract, runtime meta) | ✓ (`index.html:524`, `engine.js:1207`) | 0 hex, 0 literals, `node --check` 0 |
| `web_player/js/v10/actors_bahasa.js` | ✓ | 371 lines (`<400`) | ✓ (3 core duotone SVG actors + `data-part`) | ✓ (`index.html:522`, `SkolAceV10Actors`) | 0 hex, 0 literals, `node --check` 0 |
| `web_player/js/v10/actors_bahasa_panels.js` | ✓ | 389 lines (`<400`) | ✓ (`tactile_pillar_card`, `quiz_context_panel`) | ✓ (`index.html:523`, `SkolAceV10Actors`) | 0 hex, 0 literals, `node --check` 0 |
| `src/manifest_sync.py` | ✓ | 124 lines (`<400`) | ✓ (`sync_manifest_with_timelines`) | ✓ (`03b_pace_audio.py`, `04_build_web_scene.py`) | 0 hex, `py_compile` 0 |
| `scripts/v10_compiler_bahasa.py` | ✓ | 390 lines (`<400`) | ✓ (`compile_bahasa_v10_scene`, gap densifier) | ✓ (`04_build_web_scene.py:2574`) | 0 hex, 0 literals, `py_compile` 0 |
| `src/scene_linter.py` | ✓ | 808 lines | ✓ (`validate_v10_scene` + V3 `sanitize_and_lint`) | ✓ (`v10_compiler_bahasa.py`, `04_build_web_scene.py`, `05_qa_web_player.py`) | `py_compile` 0 |
| `scripts/03b_pace_audio.py` | ✓ | 1268 lines | ✓ (`_log_bgm_status`, `sync_manifest_with_timelines`) | ✓ (`--dry-run` exit 0) | `py_compile` 0 |
| `web_player/index.html` | ✓ | 527 lines | ✓ (`v10_stage.css` + 5 `js/v10/*.js` tags) | ✓ (loads before `engine.js`) | Valid load order |
| `web_player/js/engine.js` | ✓ | 1994 lines | ✓ (`useCustomLesson`, `useV10Engine`, `rendererMode`, `quiz.correct`) | ✓ (live Chromium routing) | `node --check` 0 |
| `scripts/04_build_web_scene.py` | ✓ | 3086 lines | ✓ (`--v10`, `--legacy-v7`, `validate_v10_scene`, `update_manifest`) | ✓ (produces V10 `scene.json`) | `py_compile` 0 |
| `web_player/lessons/pbm-01-03/scene.json` | ✓ | 9 stages / 100 cues | ✓ (`schema_version: "10.0"`, `62` table rows, `quiz_pause`) | ✓ (rendered by `SkolAceV10Engine`) | 0 hex, `108/108` exact hits |
| `web_player/lessons/manifest.json` | ✓ | 31 lines | ✓ (`ppu-02-01-p1: 369.228`, `pbm-01-03: 379.295`) | ✓ (SSOT from `timeline.json`) | Valid JSON |
| `scripts/05_qa_web_player.py` | ✓ | 2237 lines | ✓ (generic V10 QA gate, 32 checkpoints, companion/themes) | ✓ (`qa_v10_<id>_report.json`, `web_qa_report.json`) | `py_compile` 0, 0 episode hardcodes in logic |
| `output/logs/qa_v10_pbm-01-03_report.json` | ✓ | JSON report | ✓ (`pass: true`, `renderer_mode: "v10_json"`) | ✓ (generated by `05_qa_web_player.py`) | Valid JSON |
| `web_player/js/custom_lessons/pbm-01-03.js` | ✗ (expected absent) | — | N/A | N/A | `Test-Path == False` |

### Key Links

| From | To | Via | Status |
|---|---|---|---|
| `v10_layout.js` | `writing_kit.js` | `WK.reserveGrid`, `clock.atWord` / `wordSpan` / `blockSpan` | ✓ WIRED |
| `v10_ops.js` | `writing_kit.js` & `v10_layout.js` | `WK.writeText`, `WK.writeWordSequence`, `WK.drawSvgStroke`, `WK.vocalHighlight`, `WK.svgPartSpotlight`, `refsById` | ✓ WIRED |
| `stage_engine_v10.js` | `SkolAceV10Layout`, `SkolAceV10Actors`, `SkolAceV10Ops` | `build(masterTl, sceneData, timeline, ctx)` | ✓ WIRED |
| `actors_bahasa.js` & `actors_bahasa_panels.js` | `stage_engine_v10.js` | `window.SkolAceV10Actors` registry lookup | ✓ WIRED |
| `web_player/index.html` | `web_player/js/engine.js` | Strict `<script>` load order (`writing_kit` → `v10/*` → `engine.js`) | ✓ WIRED |
| `web_player/js/engine.js` | `window.SkolAceV10Engine` | `useV10Engine` dispatch on `schema_version === "10.0"` | ✓ WIRED |
| `scripts/04_build_web_scene.py` | `v10_compiler_bahasa.py`, `src/scene_linter.py`, `src/manifest_sync.py` | `compile_bahasa_v10_scene` → `validate_v10_scene` → `sync_manifest_with_timelines` | ✓ WIRED |
| `scripts/03b_pace_audio.py` | `src/manifest_sync.py` | `sync_manifest_with_timelines(WEB_LESSONS_DIR)` at end of `main()` | ✓ WIRED |
| `scripts/05_qa_web_player.py` | `src/scene_linter.py` & `window.__skolacePlayer` | `validate_v10_scene` + `syncClock.getStats()` + `.sp-v10-*` DOM audit | ✓ WIRED |

## Protected Reference & Anti-Pattern Audit

- **Gold Reference Preservation (SHA-256 & Timestamps Untouched):**
  - `web_player/js/custom_lessons/ppu-02-01-p1.js`: `12/13/2026 7:31:27 PM`, SHA256 `6647AC8BC0F4FD9488DC64239C6ED3F0C264B0DFE31B10A0979A02F3B52CC4C4`
  - `web_player/js/templates/index.js`: `12/12/2026 11:45:37 PM`, SHA256 `1A1B2FDC112D11840C1448A21C5C7679C9C8E30249E9FDB1FF2B97043C66A633`
  - `web_player/css/player.css`: `12/13/2026 7:30:49 PM`, SHA256 `40E19B8C5E5DF6715FA97992D4E97A724BEF2D8FD69ABEB6B0741CFC67E73BFA`
  - `web_player/lessons/ppu-02-01-p1/scene.json`: `12/13/2026 11:09:38 AM`, SHA256 `16146305467D13207CFE113BFBF4B9510B7B0197FF90C1EA8F968189D190C6C2`
- **Stub / Anti-Pattern Scan (`TODO|FIXME|XXX|HACK|PLACEHOLDER|coming soon`):** `0` hits across all 8 new V10 files (`v10_stage.css`, `v10_layout.js`, `v10_ops.js`, `stage_engine_v10.js`, `actors_bahasa.js`, `actors_bahasa_panels.js`, `src/manifest_sync.py`, `scripts/v10_compiler_bahasa.py`).
- **Hardcoded Episode-Specific Literals (`05_qa_web_player.py` & V10 runtime/compiler):** `0` hits in `scripts/v10_compiler_bahasa.py` and `web_player/js/v10/*.js`; in `scripts/05_qa_web_player.py`, `ppu-02-01-p1` and `pbm-01-03` appear only in `DEFAULT_SAMPLES` (lines 50–51) and `tax-slot-1` / `memesona` appear `0` times.

## Empirical Command Outputs

1. **Syntax & Static Hygiene:**
   - `node --check` on `v10_layout.js`, `v10_ops.js`, `stage_engine_v10.js`, `actors_bahasa.js`, `actors_bahasa_panels.js`, `engine.js` -> all `exit=0`.
   - `.\.venv\Scripts\python.exe -m py_compile src/scene_linter.py src/manifest_sync.py scripts/03b_pace_audio.py scripts/v10_compiler_bahasa.py scripts/04_build_web_scene.py scripts/05_qa_web_player.py` -> `exit=0`.
2. **Audio Pacing Dry-Run & SSOT Manifest:**
   - `.\.venv\Scripts\python.exe scripts\03b_pace_audio.py --dry-run` -> `exit=0`: `[BGM] MISSING: bgm_mixed=False — siapkan assets_audio/bgm_lofi.wav untuk BGM -26/-23 dB` and `[DRY-RUN OK] pacing_matrix & alignment fallback verified (match_ratio=0.75).`
   - `web_player/lessons/manifest.json` verified against `timeline.json`: `ppu-02-01-p1` (`369.228`, `v7`, `scene_count=14`), `pbm-01-03` (`379.295`, `10.0`, `scene_count=9`), `bgm_lofi_present: false`.
3. **Scene Linter & Cross-Episode Dry-Compile:**
   - `validate_v10_scene` on `pbm-01-03`: `exact_hits=108/108, misses=0, max_speech_gap_sec=1.948, hex_count=0, synthetic_cue_count=49, synthetic_cue_ratio=0.49`.
   - Non-destructive `ppu-02-01-p1` dry-compile via `compile_bahasa_v10_scene` + `validate_v10_scene`: `exact_hits=104/104, misses=0, max_speech_gap_sec=2.109, hex_count=0, synthetic_cue_count=45, synthetic_cue_ratio=0.4688, hash_unchanged=True`.
   - Negative linter tests: injected hex caught (`hex_caught=1`), missed phrase caught (`miss_caught=1`), V7 1-arg `sanitize_and_lint` `True`.
4. **Playwright QA & Regression Suite:**
   - `.\.venv\Scripts\python.exe scripts\05_qa_web_player.py --subbab pbm-01-03 --screenshots` -> `exit=0`:
     `[PASS] pbm-01-03 (PBM) | mode=v10_json | cp=32 | exactHits=112/112 misses=0 | maxGap=1.948s | synthRatio=0.4900 (49/100) | slotShift=0 | live=18/18 | maxY2=581.0 | ctrlH=52.0px | hex=0 lit=0`
   - `.\.venv\Scripts\python.exe scripts\qa_v10_pilot.py` -> `exit=0`:
     `[QA V10 PASS] exactHits=139/139 misses=0 fuzzy=0 | hex_issues=0 | desk_viol=0 | mob_viol=0 | tax_shift=0`
   - `.\.venv\Scripts\python.exe scripts\05_qa_web_player.py --subbab ppu-02-01-p1 --no-csv-update` -> `exit=0`:
     `[PASS] ppu-02-01-p1 (PPU) | mode=custom_v10 | cp=32 | exactHits=139/139 misses=0 | maxGap=0.000s | synthRatio=0.0000 (0/0) | slotShift=0 | live=12/12 | maxY2=581.0 | ctrlH=52.0px | hex=0 lit=0`
   - `.\.venv\Scripts\python.exe scripts\05_qa_web_player.py --subbab ppu-02-01-p1,pbm-01-03 --no-csv-update` -> `exit=0`: `Saved D:\audio final\output\logs\web_qa_report.json (passed=2/2)`.
   - Live Playwright behavioral probe (`?renderer=v10json`, `2-6` slots, all `12` cue ops, scrub + `.sp-ink-nib`): `OVERRIDE_V7={'mode':'data_v7','custom':False,'v10':False}`, `OVERRIDE_V10={'mode':'v10_json','custom':False,'v10':True,'rt':{'sv':'10.0','st':9,'cues':96},'stats':{'totalQueries':108,'exactHits':108,'misses':0}}`, `nibs=75`, `supportedOps=12`, `layoutBoxes` `maxY2 <= 585` for `n=2..6`, `BROWSER_ERRORS=[]`.
   - Note: `05_qa_web_player.py --samples --no-csv-update` exited 1 solely because `DEFAULT_SAMPLES` includes 4 unbuilt Phase 2 episodes (`pu-01-04-p1`, `pk-01-05-p1`, `pk-01-05-p2`, `lbe-02-03`) outside Gelombang 1 scope (`ppu-02-01-p1` and `pbm-01-03` both passed `2/2`).

## Verdict

All Phase 1 (Gelombang 1) must-haves, hard constraints, and Definition of Done criteria pass empirical verification with zero regressions and zero gaps.

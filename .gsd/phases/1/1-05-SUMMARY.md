---
phase: 1
plan: 5
completed_at: 2026-12-14T11:23:00+07:00
duration_minutes: 14
---

# Summary: Plan 1.5 — V10 `scene.json` Compiler & `pbm-01-03` Build

## Results
- 2/2 tasks completed
- Created modular, episode-agnostic Kit Bahasa (`T07`/`T08`) V10 compiler `scripts/v10_compiler_bahasa.py` (389 lines, `< 400`, 0 hardcoded hex colors, 0 episode-specific literals)
- Wired `--v10` / `--legacy-v7` compilation, `validate_v10_scene` gate, and `sync_manifest_with_timelines()` SSOT manifest sync into `scripts/04_build_web_scene.py`
- Compiled `web_player/lessons/pbm-01-03/scene.json` (`schema_version: "10.0"`, `9` stages, `99` cues, `duration_sec: 379.295`, `62`-row `companion_reference_table`, exact `quiz_pause`) and synced `web_player/lessons/manifest.json`
- Note on git: Workspace has no `.git` repository (`Test-Path .git` = `False`), so git commit steps were skipped per instructions (`none (no .git repo)`).

## Tasks Completed
| Task | Description | Commit | Status |
|------|-------------|--------|--------|
| 1 | Create modular Kit Bahasa V10 scene compiler (`scripts/v10_compiler_bahasa.py`) | none (no .git repo) | ✅ |
| 2 | Wire `--v10` compiler path in `scripts/04_build_web_scene.py` and compile `pbm-01-03` | none (no .git repo) | ✅ |

## Deviations Applied
None — executed as planned.

## Files Changed
- `scripts/v10_compiler_bahasa.py` (389 lines) — Exports `compile_bahasa_v10_scene(episode_id, row, script_data, timeline, spec_ep=None)` compiling `output/scripts_json/<id>.json` + `timeline.json` into `"schema_version": "10.0"` declarative `stages[]` (`hero_hook` + `ear_vs_eye_duotone`, `grid_2x2_tactile` + `tactile_pillar_card`, `workbench_rail` + `proofread_surgery_rail`, `contrast_vertical` + `contrast_radar_duotone`, `quiz_v10_stage` + `quiz_context_panel`, anchor mode, and 3 chapter stingers) and block-scoped word-anchored `cues[]` with semantic speech-gap densification.
- `scripts/04_build_web_scene.py` — Added `--v10` / `--legacy-v7` CLI flags (auto-enabling V10 for `T07`/`T08` unless `--legacy-v7` or `--run-cdp`), wired `compile_bahasa_v10_scene` + `src.scene_linter.validate_v10_scene` into `build_scene_for_episode()`, updated `main()` summary formatting for V10 `stages[]`, and delegated `update_manifest()` to `src.manifest_sync.sync_manifest_with_timelines()`.
- `web_player/lessons/pbm-01-03/scene.json` — Compiled V10 declarative payload (`schema_version: "10.0"`, `duration_sec: 379.295`, `quiz_pause: {start: 348.03, end: 352.53, answer_start: 352.53, duration_sec: 4.5}`, `companion_reference_table` preserved with 62 rows, 9 stages, 99 cues).
- `web_player/lessons/manifest.json` — SSOT-synced from `timeline.json` (`pbm-01-03`: `duration_sec: 379.295`, `schema_version: "10.0"`, `scene_count: 9`; `ppu-02-01-p1`: `duration_sec: 369.228`, `schema_version: "v7"`, `scene_count: 14`).

## Verification
- `py_compile` on `scripts/v10_compiler_bahasa.py` & `scripts/04_build_web_scene.py`: ✅ Passed (`PY_COMPILE OK`)
- Line count check on `scripts/v10_compiler_bahasa.py`: ✅ Passed (`389` lines `< 400`)
- Anti-hardcode scan (`analisa|aktifitas|resiko|sekadar|karier|Akhiran Asing`) on `scripts/v10_compiler_bahasa.py`: ✅ Passed (`0` hits)
- Non-destructive cross-episode dry-compile (`pbm-01-03` & `ppu-02-01-p1`) via `validate_v10_scene`: ✅ Passed
  - `pbm-01-03`: `ok=True`, `total_queries=107`, `exact_hits=107`, `misses=0`, `max_speech_gap_sec=1.948`, `hex_count=0`, `synthetic_cue_count=50`, `synthetic_cue_ratio=0.5051`
  - `ppu-02-01-p1`: `ok=True`, `total_queries=104`, `exact_hits=104`, `misses=0`, `max_speech_gap_sec=2.109`, `hex_count=0`, `synthetic_cue_count=45`, `synthetic_cue_ratio=0.4688` (`web_player/lessons/ppu-02-01-p1/scene.json` unmodified)
- Build command `.\.venv\Scripts\python.exe scripts\04_build_web_scene.py --episode pbm-01-03 --v10`: ✅ Exited 0 (`stages=9 | dur=379.30s | mode=AUDIO | director=v10 | companion=YES`)
- Post-build `validate_v10_scene` on `web_player/lessons/pbm-01-03/scene.json`: ✅ Passed (`misses=0`, `max_speech_gap_sec=1.948 <= 2.2`, `hex_count=0`)
- Node VM runtime smoke test (`writing_kit.js` + `v10_layout.js` + `v10_ops.js` + `actors_bahasa.js` + `actors_bahasa_panels.js` + `stage_engine_v10.js` against `pbm-01-03/scene.json` & `timeline.json`): ✅ Passed (`stages=9`, `cues=99`, `refs=199`, `syncStats exactHits=111/111`, `misses=0`, `547` GSAP timeline calls, `0` warnings)
- Zero custom JS check (`Test-Path web_player/js/custom_lessons/pbm-01-03.js`): ✅ Passed (`False`)
- Gold reference preservation (`ppu-02-01-p1.js`, `templates/index.js`, `css/player.css`, `ppu-02-01-p1/scene.json`): ✅ Untouched

## Deferred / Out-of-Scope Discoveries
- **Wave 1 (`v10_layout.js` vs `actors_bahasa.js` / `actors_bahasa_panels.js`) container duplication (for Wave 3 `1-06` Playwright QA inspection):**
  - `contrast_vertical` in `web_player/js/v10/v10_layout.js` always appends a `.sp-v10-trap-stage` (`flex: 1 1 0`) inside `.sp-v10-stage-body`, and `contrast_radar_duotone` (`web_player/js/v10/actors_bahasa.js`) also creates a sibling `.sp-v10-trap-stage` (`flex: 1 1 0`), which splits vertical height 50/50 unless `contrast_radar_duotone` mounts into/reuses `ctx.regions.stage` or `v10_layout.js` omits the extra wrapper when an actor supplies its own stage.
  - Similarly, `quiz_v10_stage` in `v10_layout.js` unconditionally creates `.v10-card.sp-v10-quiz-left` (or `.sp-v10-anchor-wrap` in `mode: "anchor"`), and `quiz_context_panel` (`web_player/js/v10/actors_bahasa_panels.js`) also creates `.v10-card.sp-v10-quiz-left` (or `.sp-v10-anchor-wrap`), which can cause nested scroll overflow (`left: 8px; top: 4px` inside `404x440`) or a 50/50 height split in anchor mode during real CSS layout. Both were left untouched per Parallel Wave Isolation.

---
phase: 1
plan: 5
wave: 2
depends_on:
  - "1-01"
  - "1-02"
  - "1-03"
files_modified:
  - scripts/v10_compiler_bahasa.py
  - scripts/04_build_web_scene.py
  - web_player/lessons/pbm-01-03/scene.json
  - web_player/lessons/manifest.json
autonomous: true
gap_closure: false
must_haves:
  truths:
    - "scripts/v10_compiler_bahasa.py compiles output/scripts_json/<id>.json + web_player/lessons/<id>/timeline.json into schema_version '10.0' scene.json with stages[], layout presets, parametric Bahasa actors, and word-anchored cues[]"
    - "Compiled pbm-01-03/scene.json passes src.scene_linter.validate_v10_scene with 0 misses, max_speech_gap <= 2.2s, and 0 hardcoded hex colors"
    - "pbm-01-03/scene.json preserves full companion_reference_table (TABLE_KATA_BAKU) and exact quiz_pause from timeline.json (start=348.03, answer_start=352.53, duration_sec=379.295)"
    - "update_manifest() in 04_build_web_scene.py uses src.manifest_sync.sync_manifest_with_timelines() so manifest.json matches timeline.json durations"
  artifacts:
    - "scripts/v10_compiler_bahasa.py exists (<400 lines)"
    - "scripts/04_build_web_scene.py supports --v10 / V10 compilation path and validates via validate_v10_scene"
    - "web_player/lessons/pbm-01-03/scene.json has schema_version == '10.0'"
    - "web_player/lessons/manifest.json has duration_sec == 379.295 for pbm-01-03 and 369.228 for ppu-02-01-p1"
  key_links:
    - "04_build_web_scene.py invokes v10_compiler_bahasa.compile_bahasa_v10_scene, validates with scene_linter.validate_v10_scene, and syncs manifest via manifest_sync.sync_manifest_with_timelines"
---

# Plan 1.5: V10 `scene.json` Compiler & `pbm-01-03` Build

<objective>
Implement the Kit Bahasa V10 `scene.json` compiler (`scripts/v10_compiler_bahasa.py` + `--v10` routing in `scripts/04_build_web_scene.py`) reading `output/scripts_json/<id>.json` and `web_player/lessons/<id>/timeline.json`, validate with `src/scene_linter.validate_v10_scene`, and compile `pbm-01-03` to `"schema_version": "10.0"` with synced `manifest.json`.

Purpose: Replace `pbm-01-03`'s coarse V7 `scene.json` (`344.125s`) with a 100% timeline-synced V10 declarative `scene.json` (`379.295s`) without any bespoke JS file.
Output: `scripts/v10_compiler_bahasa.py`, updated `scripts/04_build_web_scene.py`, compiled `web_player/lessons/pbm-01-03/scene.json`, synced `web_player/lessons/manifest.json`.
</objective>

<context>
Load for context:
- .gsd/SPEC.md
- output/scripts_json/pbm-01-03.json
- web_player/lessons/pbm-01-03/timeline.json (block IDs & durations)
- src/scene_linter.py
- src/manifest_sync.py
- scripts/04_build_web_scene.py (lines 2524-2835, 2993-3080)
</context>

<tasks>

<task type="auto">
  <name>Create modular Kit Bahasa V10 scene compiler (scripts/v10_compiler_bahasa.py)</name>
  <files>scripts/v10_compiler_bahasa.py</files>
  <action>
    Create `scripts/v10_compiler_bahasa.py` (<400 lines) exporting `compile_bahasa_v10_scene(episode_id, row, script_data, timeline, spec_ep=None) -> dict[str, Any]`:
    1. Build `"schema_version": "10.0"` top-level payload (`episode_id`, `subbab_id`, `subtes`, `judul`, `voice`, `teaching_mode`, `companion_sheet`, `duration_sec: float(timeline["duration_sec"])`, `preview_only`, `badge_text`, `quiz_pause: timeline.get("quiz_pause")`, `companion_reference_table`, `stages`, `cues`).
    2. **Zero Episode-Specific Hardcoding:** Extract ALL titles, hook cards, pillar labels/chips (supporting flexible **2–6** items), surgery sentences/defects/inspector rules, contrast pairs, quiz questions/options/checkpoints, and anchor rules dynamically from `script_data["blocks"]` (including each block's `stage_payload`, `visual_cues`, and `spoken_text`), `timeline["blocks"]`, and `spec_ep` (`curriculum_specs`).
       - Group blocks dynamically by `block["role"]` (`hook`, `subconcept`, `chapter_end`, `setup`, `step`, `wrong_example`, `right_example`, `quiz_premise`, `quiz_pause_cue`, `quiz_reveal`, `memory_anchor`) and chapter prefix/number (`b1`..`b4`), NEVER hardcoding `b1_sub1..b1_end` or `pbm-01-03`-specific texts/labels (`"Akhiran Asing"`, `"analisa→analisis"`, `"aktifitas"`, `"resiko"`, `"sekadar"`, `"karier"`, etc.) so the compiler works identically across all `T07`/`T08` episodes (kata baku, tanda baca, kalimat efektif, afiksasi, relasi makna).
       - Stage 1 (`hero_hook` + `ear_vs_eye_duotone`): derived from chapter-1 `hook` block + `stage_payload`.
       - Stage 2 (`grid_2x2_tactile` + `tactile_pillar_card`): derived from chapter-1 `subconcept` + `chapter_end` blocks (`2–6` cards dynamically sized).
       - Stinger B2 -> Stage 3 (`workbench_rail` + `proofread_surgery_rail`): derived from chapter-2 `setup`, `step`, `chapter_end` blocks & their `stage_payload`/`visual_cues` defects/inspections.
       - Stinger B3 -> Stage 4 (`contrast_vertical` + `contrast_radar_duotone`): derived from chapter-3 `wrong_example`, `right_example`, `chapter_end` blocks & pairs.
       - Stinger B4 -> Stage 5 (`quiz_v10_stage` + `quiz_context_panel`) & Stage 6 (anchor mode): derived from chapter-4 `quiz_premise`, `quiz_pause_cue`, `quiz_reveal`, `memory_anchor` blocks.
    3. Anchor every `stage.enter`/`stage.exit` and `cue.anchor` to unique contiguous phrases that resolve cleanly in `timeline["blocks"]` (using `src.scene_linter._find_word_span_v10`).
    4. **Semantic Speech-Gap Densifier:** For any active speech interval inside a block exceeding `1.95s` without a cue, insert `"synthetic": True` cues anchored to spoken words in that SAME block that ONLY target elements actively being explained in that block (`writeWordSequence` on the active text target in that block, or `vocalHighlight` on the active slot/pill associated with that block ID). Strictly forbid jumping randomly to sibling/unrelated slots!

    AVOID: Hardcoding timestamps (`start: 12.34`), hardcoding `#hex` colors, hardcoding `pbm-01-03`-specific literals/examples/block IDs, or duplicating episode logic inside `stage_engine_v10.js`.
    USE: Pure data-driven extraction from `script_data` + `timeline` + `spec_ep` with compile-time phrase verification and semantic block-scoped densification.
  </action>
  <verify>
    1. `.\.venv\Scripts\python.exe -c "import scripts.v10_compiler_bahasa as c; assert hasattr(c, 'compile_bahasa_v10_scene'); print('OK')"` exits 0; file line count < 400.
    2. Anti-hardcode scan on `scripts/v10_compiler_bahasa.py` finds 0 occurrences of `analisa|aktifitas|resiko|sekadar|karier|Akhiran Asing`.
    3. Non-destructive cross-episode dry-compile check: compile `ppu-02-01-p1` in-memory via `compile_bahasa_v10_scene` and assert `validate_v10_scene(sc, tl)` passes (`misses == 0`, `max_speech_gap_sec <= 2.2`, `hex_count == 0`) WITHOUT modifying `web_player/lessons/ppu-02-01-p1/scene.json`.
  </verify>
  <done>`scripts/v10_compiler_bahasa.py` exists (<400 lines), contains 0 episode-specific literals, uses semantic block-scoped densification, and dry-compiles both `pbm-01-03` and `ppu-02-01-p1` cleanly.</done>
</task>

<task type="auto">
  <name>Wire --v10 compiler path in 04_build_web_scene.py and compile pbm-01-03</name>
  <files>scripts/04_build_web_scene.py, web_player/lessons/pbm-01-03/scene.json, web_player/lessons/manifest.json</files>
  <action>
    1. Update `scripts/04_build_web_scene.py`:
       - Add `--v10` flag in `parse_args()` (default auto-enabled when `tipe_materi in ("T07", "T08")` and `scripts_json` exists, or explicitly passed via `--v10`; keep `--legacy-v7` escape hatch if ever needed).
       - In `build_scene_for_episode(..., use_v10: bool = False)`: when `use_v10` (or `tipe_materi in ("T07", "T08")` when `--v10` is passed), invoke `compile_bahasa_v10_scene(...)`, validate strictly via `validate_v10_scene(raw_scene, timeline)` from `src.scene_linter`, and write `scene.json` atomically only when `ok == True`.
       - Replace `update_manifest()` body to delegate to `sync_manifest_with_timelines()` from `src.manifest_sync` so `manifest.json` is always SSOT-synced with `timeline.json`.
    2. Compile `pbm-01-03` using:
       `.\.venv\Scripts\python.exe scripts\04_build_web_scene.py --episode pbm-01-03 --v10`
    3. Verify zero custom JS file exists for `pbm-01-03` (`Test-Path web_player/js/custom_lessons/pbm-01-03.js` is `False`).

    AVOID: Creating `web_player/js/custom_lessons/pbm-01-03.js` or editing `ppu-02-01-p1/scene.json` manually.
    USE: `04_build_web_scene.py --episode pbm-01-03 --v10` + `validate_v10_scene`.
  </action>
  <verify>
    `.\.venv\Scripts\python.exe scripts\04_build_web_scene.py --episode pbm-01-03 --v10` exits 0; AND `.\.venv\Scripts\python.exe -c "import json; from src.scene_linter import validate_v10_scene; sc=json.loads(open('web_player/lessons/pbm-01-03/scene.json',encoding='utf-8').read()); tl=json.loads(open('web_player/lessons/pbm-01-03/timeline.json',encoding='utf-8').read()); ok, errs, m = validate_v10_scene(sc, tl); assert ok and m['misses']==0 and m['max_speech_gap_sec']<=2.2 and m['hex_count']==0, (errs, m); print('V10 LINT OK:', m)"` exits 0.
  </verify>
  <done>`web_player/lessons/pbm-01-03/scene.json` has `"schema_version": "10.0"`, passes `validate_v10_scene` (`misses == 0`, `max_speech_gap <= 2.2s`, `0` hex), and `manifest.json` is synced.</done>
</task>

</tasks>

<verification>
- [ ] `web_player/lessons/pbm-01-03/scene.json` has `"schema_version": "10.0"` and `companion_reference_table`
- [ ] `validate_v10_scene` reports `misses == 0`, `max_speech_gap_sec <= 2.2`, `hex_count == 0`, and `synthetic_cue_ratio` metrics
- [ ] Anti-hardcode scan on `scripts/v10_compiler_bahasa.py` returns 0 matches for `analisa|aktifitas|resiko|sekadar|karier|Akhiran Asing`
- [ ] Non-destructive dry-compile on `ppu-02-01-p1` passes `validate_v10_scene` cleanly without modifying `web_player/lessons/ppu-02-01-p1/scene.json`
- [ ] `web_player/js/custom_lessons/pbm-01-03.js` does NOT exist
- [ ] `web_player/lessons/manifest.json` matches `timeline.json` durations (`379.295` and `369.228`)
</verification>

<success_criteria>
- `pbm-01-03` fully compiled to V10 declarative format and ready for runtime QA in Wave 3
</success_criteria>

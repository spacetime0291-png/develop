---
phase: 1
plan: 3
wave: 1
depends_on: []
files_modified:
  - src/scene_linter.py
  - src/manifest_sync.py
  - scripts/03b_pace_audio.py
autonomous: true
gap_closure: false
must_haves:
  truths:
    - "src/scene_linter.py validates schema_version '10.0' scenes against timeline.json with 0 cue anchor misses and max speech gap <= 2.2s"
    - "src/scene_linter.py rejects any hardcoded hex color inside V10 scene.json payloads"
    - "src/manifest_sync.py syncs web_player/lessons/manifest.json duration_sec and bgm_mixed directly from actual timeline.json (fixing ppu-02-01-p1 335.014 -> 369.228 and pbm-01-03 344.125 -> 379.295)"
    - "scripts/03b_pace_audio.py calls sync_manifest_with_timelines() on completion and explicitly reports assets_audio/bgm_lofi.wav status"
  artifacts:
    - "src/scene_linter.py exports validate_v10_scene(scene_data, timeline_data)"
    - "src/manifest_sync.py exports sync_manifest_with_timelines(lessons_dir)"
    - "scripts/03b_pace_audio.py invokes sync_manifest_with_timelines after processing batches"
  key_links:
    - "04_build_web_scene.py (Plan 1.5) will call validate_v10_scene and sync_manifest_with_timelines"
    - "03b_pace_audio.py calls sync_manifest_with_timelines so audio pacing never leaves manifest.json stale"
---

# Plan 1.3: V10 Pre-Flight Sync Validator & SSOT Manifest Sync

<objective>
Add a Pre-Flight Sync & Gap Validator for V10 `scene.json` payloads in `src/scene_linter.py` (using token-matching logic from `scripts/gen_beat_audit.py`), and close the `manifest.json` SSOT duration drift by creating `src/manifest_sync.py` and wiring it into `scripts/03b_pace_audio.py` alongside explicit `assets_audio/bgm_lofi.wav` status reporting.

Purpose: Guarantee at compile time that V10 scenes have `0` missed word anchors, `<= 2.2s` max speech gap, `0` hardcoded hex colors, and that `manifest.json` always reflects true `timeline.json` durations.
Output: Updated `src/scene_linter.py`, new `src/manifest_sync.py`, updated `scripts/03b_pace_audio.py`.
</objective>

<context>
Load for context:
- .gsd/SPEC.md
- src/scene_linter.py
- scripts/gen_beat_audit.py
- scripts/03b_pace_audio.py (lines 945-960, 1145-1251)
- web_player/lessons/manifest.json
</context>

<tasks>

<task type="auto">
  <name>Add V10 Pre-Flight Sync, Gap, and Zero-Hex Validator to src/scene_linter.py</name>
  <files>src/scene_linter.py</files>
  <action>
    Extend `src/scene_linter.py` (preserving existing V3 `sanitize_and_lint` intact for legacy scenes):
    1. Implement token normalization & exact phrase span lookup matching `writing_kit.js` `createSyncClock` and `scripts/gen_beat_audit.py` (`_norm_v10`, `_find_word_span_v10`, `_resolve_anchor_v10`).
    2. Implement `validate_v10_scene(scene_data: dict, timeline_data: dict) -> tuple[bool, list[str], dict[str, Any]]`:
       - Verify `schema_version == "10.0"`, non-empty `stages[]` and `cues[]`, valid `layout.preset` in `{"hero_hook", "grid_2x2_tactile", "workbench_rail", "contrast_vertical", "quiz_v10_stage"}`, and valid `cue.op` in the 12 supported V10 operations.
       - Resolve 100% of `cue.anchor` and `stage.enter`/`stage.exit` phrases against `timeline_data["blocks"]` (`misses == 0`).
       - Compute consecutive active-speech visual cue gaps per babak (skipping `chapter_end -> *` transitions and the `quiz_pause` window `[qp.start, qp.end]`, matching `gen_beat_audit.py` semantics): fail if `max_speech_gap > 2.2s`.
       - Recursively scan all string values in `scene_data` for hardcoded hex colors (`#[0-9a-fA-F]{3,8}\b`): fail if any found.
       - Compute `synthetic_cue_count` (count of cues with `cue.get("synthetic") is True`) and `synthetic_cue_ratio = round(synthetic_cue_count / max(1, len(cues)), 4)` so semantic densifier density is tracked cleanly in QA reports.
       - Return `(ok, errors, metrics)` where `metrics` includes `total_queries`, `exact_hits`, `misses`, `max_speech_gap_sec`, `max_gap_pair`, `hex_count`, `synthetic_cue_count`, `synthetic_cue_ratio`.
    3. Update `sanitize_and_lint(scene_data)` to detect `scene_data.get("schema_version") == "10.0"` and perform structural V10 checks (calling `validate_v10_scene` when `timeline_data` is passed as an optional kwarg `timeline_data=None`).

    AVOID: Breaking existing V3 `sanitize_and_lint(scene_data)` callers that pass only 1 argument.
    USE: Optional `timeline_data: dict[str, Any] | None = None` parameter and dedicated `validate_v10_scene()`.
  </action>
  <verify>
    `.\.venv\Scripts\python.exe -c "import src.scene_linter as sl; assert hasattr(sl, 'validate_v10_scene'); print('OK')"` exits 0.
  </verify>
  <done>`src/scene_linter.py` exposes `validate_v10_scene` enforcing 0 anchor misses, max speech gap <= 2.2s, and 0 hardcoded hex colors.</done>
</task>

<task type="auto">
  <name>Create shared SSOT manifest syncer and wire into 03b_pace_audio.py + BGM status check</name>
  <files>src/manifest_sync.py, scripts/03b_pace_audio.py</files>
  <action>
    1. Create `src/manifest_sync.py` with `sync_manifest_with_timelines(lessons_dir: Path | None = None) -> tuple[Path, dict[str, Any]]`:
       - Scans `web_player/lessons/*/timeline.json` and `scene.json` (only including dirs that have `scene.json` or `timeline.json` + audio/preview).
       - Uses `timeline.json["duration_sec"]` as the authoritative SSOT duration (falling back to `scene.json["duration_sec"]` only if `timeline.json` is absent).
       - Reads `bgm_mixed` from `timeline.json` (plus checks `assets_audio/bgm_lofi.wav` existence) and `schema_version` / `scene_count` (`len(stages)` for V10, `len(scenes)` for V3/V7) from `scene.json`.
       - Atomically writes `web_player/lessons/manifest.json` and returns `(manifest_path, summary)`.
    2. Update `scripts/03b_pace_audio.py`:
       - Import `sync_manifest_with_timelines` from `src.manifest_sync`.
       - Call `sync_manifest_with_timelines()` at the end of `main()` whenever batches were processed so `manifest.json` never drifts out of sync with `timeline.json`.
       - At startup of `process_batch_v3` / `main()`, check `ASSETS_AUDIO_DIR / "bgm_lofi.wav"` and print a clear `[BGM]` status line (`FOUND` vs `MISSING: bgm_mixed=False — siapkan assets_audio/bgm_lofi.wav untuk BGM -26/-23 dB`).
    3. Run `sync_manifest_with_timelines()` via Python one-liner to immediately repair `web_player/lessons/manifest.json` (`ppu-02-01-p1` -> `369.228`, `pbm-01-03` -> `379.295`).

    AVOID: Duplicating manifest writing logic across `03b_pace_audio.py` and `04_build_web_scene.py`, or fabricating fake `bgm_lofi.wav`.
    USE: Single shared helper `src/manifest_sync.py`.
  </action>
  <verify>
    `.\.venv\Scripts\python.exe scripts\03b_pace_audio.py --dry-run` exits 0; AND `.\.venv\Scripts\python.exe -c "import json; from src.manifest_sync import sync_manifest_with_timelines; p, s = sync_manifest_with_timelines(); d={x['episode_id']:x['duration_sec'] for x in json.loads(p.read_text(encoding='utf-8'))['lessons']}; assert d['ppu-02-01-p1']==369.228 and d['pbm-01-03']==379.295, d; print('MANIFEST OK:', d)"` exits 0.
  </verify>
  <done>`03b_pace_audio.py --dry-run` passes, `manifest.json` reports `ppu-02-01-p1 = 369.228` and `pbm-01-03 = 379.295`, and BGM absence is explicitly logged.</done>
</task>

</tasks>

<verification>
- [ ] `src/scene_linter.py` `validate_v10_scene` passes import & unit sanity checks
- [ ] `scripts/03b_pace_audio.py --dry-run` passes
- [ ] `web_player/lessons/manifest.json` synced to `timeline.json` (`ppu-02-01-p1 = 369.228`, `pbm-01-03 = 379.295`)
</verification>

<success_criteria>
- V10 pre-flight sync & gap validator ready for `04_build_web_scene.py`
- SSOT drift in `manifest.json` eliminated for both `03b_pace_audio.py` and `04_build_web_scene.py`
</success_criteria>

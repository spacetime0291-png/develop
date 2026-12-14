---
phase: 1
plan: 4
wave: 2
depends_on:
  - "1-01"
  - "1-02"
files_modified:
  - web_player/index.html
  - web_player/js/engine.js
autonomous: true
gap_closure: false
must_haves:
  truths:
    - "web_player/index.html loads v10_stage.css and js/v10/*.js modules cleanly without modifying ppu-02-01-p1.js, templates/index.js, or player.css"
    - "engine.js dispatches schema_version === '10.0' scenes to window.SkolAceV10Engine.build(...) unless Path 1 SkolAceCustomLessons[subbabId] applies without ?renderer=v10json"
    - "ppu-02-01-p1 continues using custom_lessons/ppu-02-01-p1.js by default with zero regression, and ?renderer=v10json allows testing V10 JSON rendering explicitly"
  artifacts:
    - "web_player/index.html includes v10_stage.css and js/v10/{v10_layout,v10_ops,actors_bahasa,actors_bahasa_panels,stage_engine_v10}.js"
    - "web_player/js/engine.js routes schema_version === '10.0' to window.SkolAceV10Engine.build and exposes rendererMode on __skolacePlayer"
  key_links:
    - "index.html script order loads writing_kit.js -> v10_layout.js -> v10_ops.js -> actors_bahasa.js -> actors_bahasa_panels.js -> stage_engine_v10.js -> engine.js"
    - "engine.js passes (masterTl, sceneData, timeline, ctx) to window.SkolAceV10Engine.build"
---

# Plan 1.4: Player Shell & Engine V10 Routing

<objective>
Wire the modular V10 CSS and JS runtime files into `web_player/index.html` and add V10 `"schema_version": "10.0"` routing in `web_player/js/engine.js` with Path 1 (`SkolAceCustomLessons`) preservation and `?renderer=v10json` override support.

Purpose: Connect the new V10 engine and Kit Bahasa actors into the live player while keeping `ppu-02-01-p1.js` intact as the gold reference.
Output: Updated `web_player/index.html` and `web_player/js/engine.js`.
</objective>

<context>
Load for context:
- .gsd/SPEC.md
- web_player/index.html (lines 20-30, 510-521)
- web_player/js/engine.js (lines 198-206, 1100-1198, 1930-1962)
</context>

<tasks>

<task type="auto">
  <name>Load V10 stylesheet and modular V10 scripts in web_player/index.html</name>
  <files>web_player/index.html</files>
  <action>
    Update `web_player/index.html`:
    1. In `<head>` right after `<link rel="stylesheet" href="css/player.css?v=10.0" />`, add:
       `<link rel="stylesheet" href="css/v10_stage.css?v=10.0" />`
    2. Before `<script src="js/engine.js?v=10.0"></script>` (and after `js/writing_kit.js?v=10.0`), add in strict dependency order:
       - `<script src="js/v10/v10_layout.js?v=10.0"></script>`
       - `<script src="js/v10/v10_ops.js?v=10.0"></script>`
       - `<script src="js/v10/actors_bahasa.js?v=10.0"></script>`
       - `<script src="js/v10/actors_bahasa_panels.js?v=10.0"></script>`
       - `<script src="js/v10/stage_engine_v10.js?v=10.0"></script>`
    3. Keep `js/custom_lessons/ppu-02-01-p1.js?v=10.0` and all existing scripts untouched.

    AVOID: Removing or reordering `writing_kit.js`, `motion_kit.js`, `ppu-02-01-p1.js`, or `templates/index.js`, or loading `v10_ops.js` before `v10_layout.js`.
    USE: Exact relative paths `css/v10_stage.css` and `js/v10/*.js` matching existing cache-bust query `?v=10.0`.
  </action>
  <verify>
    PowerShell check confirms `v10_stage.css` and all 5 `js/v10/*.js` tags (`v10_layout.js` strictly before `v10_ops.js`) appear in `web_player/index.html` before `js/engine.js`.
  </verify>
  <done>`web_player/index.html` loads `v10_stage.css` and all 5 V10 JS modules (`v10_layout.js` before `v10_ops.js`) in dependency order before `engine.js`.</done>
</task>

<task type="auto">
  <name>Add schema_version 10.0 and ?renderer=v10json routing in web_player/js/engine.js</name>
  <files>web_player/js/engine.js</files>
  <action>
    Update `web_player/js/engine.js` around lines 1102-1197 and 1931-1960:
    1. Read `const rendererOverride = (params.get("renderer") || "").trim().toLowerCase();`
    2. Compute routing flags:
       - `const customModule = window.SkolAceCustomLessons && window.SkolAceCustomLessons[subbabId];`
       - `const useCustomLesson = Boolean(rendererOverride !== "v10json" && customModule && typeof customModule.build === "function");`
       - `const useV10Engine = Boolean(!useCustomLesson && sceneData && String(sceneData.schema_version || "") === "10.0" && window.SkolAceV10Engine && typeof window.SkolAceV10Engine.build === "function");`
       - `const useDataDriven = Boolean(!useCustomLesson && !useV10Engine && sceneData && window.SkolAceSceneEngine && typeof window.SkolAceSceneEngine.build === "function");`
    3. Dispatch `sceneHooks`:
       - `useCustomLesson` -> `customModule.build(masterTl, timeline, ctx, sceneData) || {}`
       - `useV10Engine` -> `window.SkolAceV10Engine.build(masterTl, sceneData, timeline, ctx) || {}`
       - `useDataDriven` -> `window.SkolAceSceneEngine.build(masterTl, sceneData, timeline, ctx) || {}`
       - fallback -> `sceneModule.build(masterTl, timeline, ctx) || {}`
    4. Expose `rendererMode: useCustomLesson ? "custom_v10" : useV10Engine ? "v10_json" : useDataDriven ? "data_v7" : "legacy"` and `useV10Engine` on `window.__SKOLACE_PLAYER__` / `window.__skolacePlayer`.

    AVOID: Modifying `custom_lessons/ppu-02-01-p1.js`, `templates/index.js`, or `scene_engine.js`.
    USE: Clean conditional priority so Path 1 (`ppu-02-01-p1`) stays default unless `?renderer=v10json` is explicitly requested, while any `schema_version === "10.0"` lesson (like `pbm-01-03`) runs `SkolAceV10Engine`.
  </action>
  <verify>
    `node --check "web_player/js/engine.js"` exits 0; `rg -n "SkolAceV10Engine|rendererMode|v10json" web_player/js/engine.js` matches all routing hooks.
  </verify>
  <done>`web_player/js/engine.js` passes `node --check` and routes `schema_version === "10.0"` to `SkolAceV10Engine.build(...)` while preserving `ppu-02-01-p1` Path 1 priority.</done>
</task>

</tasks>

<verification>
- [ ] `node --check "web_player/js/engine.js"` passes
- [ ] `web_player/index.html` loads `v10_stage.css` and `js/v10/*.js` before `engine.js`
- [ ] `ppu-02-01-p1.js`, `templates/index.js`, `player.css` remain untouched
</verification>

<success_criteria>
- Runtime player shell and router ready to load `schema_version: "10.0"` scenes automatically via `?lesson=<id>`
</success_criteria>

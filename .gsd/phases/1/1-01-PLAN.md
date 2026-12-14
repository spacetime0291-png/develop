---
phase: 1
plan: 1
wave: 1
depends_on: []
files_modified:
  - web_player/css/v10_stage.css
  - web_player/js/v10/v10_layout.js
  - web_player/js/v10/v10_ops.js
  - web_player/js/v10/stage_engine_v10.js
autonomous: true
gap_closure: false
must_haves:
  truths:
    - "Declarative schema_version '10.0' stages, layout presets (via WK.reserveGrid), and word-anchored cues execute deterministically on top of SkolAceWritingKit"
    - "All 5 layout presets (hero_hook, grid_2x2_tactile, workbench_rail, contrast_vertical, quiz_v10_stage) lock slot coordinates at t=0 for 0px layout shift inside .sp-active-zone (x=40..1240, y=72..585) and support flexible 2-6 card slots"
    - "All 12 cue operations (writeText, writeWordSequence, drawSvgStroke, vocalHighlight, svgPartSpotlight, charSurgery, strikethrough, focusSlot, dimSiblings, revealQuizOption, revealQuizAnswer, showAnchor) preserve .sp-ink-nib writing finesse and scrub-safety"
    - "Zero hardcoded hex colors exist in v10_stage.css, v10_layout.js, v10_ops.js, or stage_engine_v10.js, and each file is strictly under 400 lines"
  artifacts:
    - "web_player/css/v10_stage.css exists (<400 lines, 0 hardcoded hex)"
    - "web_player/js/v10/v10_layout.js exists (<400 lines, 0 hex, exposes window.SkolAceV10Layout)"
    - "web_player/js/v10/v10_ops.js exists (<400 lines, 0 hex, exposes window.SkolAceV10Ops)"
    - "web_player/js/v10/stage_engine_v10.js exists (<400 lines, exposes window.SkolAceV10Engine.build)"
  key_links:
    - "v10_layout.js wraps SkolAceWritingKit.reserveGrid and createSyncClock anchor resolution"
    - "v10_ops.js consumes SkolAceWritingKit (.sp-ink-nib writeText/writeWordSequence, drawSvgStroke, vocalHighlight, svgPartSpotlight) and v10_layout grid handles"
    - "stage_engine_v10.js orchestrates SkolAceV10Layout, window.SkolAceV10Actors, and SkolAceV10Ops"
---

# Plan 1.1: V10 Declarative Stage Engine & Scoped CSS

<objective>
Create the modular V10 declarative runtime (`web_player/js/v10/v10_layout.js`, `web_player/js/v10/v10_ops.js`, `web_player/js/v10/stage_engine_v10.js`) and scoped stylesheet (`web_player/css/v10_stage.css`) that execute `"schema_version": "10.0"` `scene.json` payloads on top of `SkolAceWritingKit` with 0px layout shift and 100% `var(--v-*)` theming.

Purpose: Eliminate bespoke per-episode JS files while preserving the exact tactile craft, `.sp-ink-nib` writing finesse, word-level sync, and scrub-safety of `ppu-02-01-p1.js`.
Output: `web_player/css/v10_stage.css`, `web_player/js/v10/v10_layout.js`, `web_player/js/v10/v10_ops.js`, `web_player/js/v10/stage_engine_v10.js` (each <400 lines).
</objective>

<context>
Load for context:
- .gsd/SPEC.md
- .gsd/ARCHITECTURE.md
- web_player/js/writing_kit.js
- web_player/js/custom_lessons/ppu-02-01-p1.js (lines 40-115, 245-350, 535-600, 1310-1585, 1935-2315)
- web_player/css/tokens.css
- web_player/css/player.css (lines 5144-6042)
</context>

<tasks>

<task type="auto">
  <name>Create scoped V10 stylesheet with 5 layout presets and zero hardcoded hex</name>
  <files>web_player/css/v10_stage.css</files>
  <action>
    Create `web_player/css/v10_stage.css` (<400 lines) scoped strictly under `.skolace-player`.
    Define V10 layout & component rules using ONLY `var(--v-*)` tokens and `color-mix(in srgb, ...)` (plus `white`/`transparent` where `player.css` already does, NEVER `#rgb` or `#rrggbb` hex literals):
    1. Stage containers & headers: `.sp-v10-stage`, `.sp-v10-head`, `.sp-v10-title` (min 28-32px), `.sp-v10-pill` (`.is-correct`, `.is-danger`, `.is-neutral`), `.v10-card` & `.is-active-{accent,correct,danger}`, `.v10-tile` (`.is-affix`, `.is-danger`, `.is-correct`).
    2. Layout presets inside `.sp-active-zone` (1200×513 virtual space, `maxY2 <= 585`):
       - `hero_hook`: `.sp-v10-preset-hero_hook` (split or 3-slot hook grid + bottom mission strip)
       - `grid_2x2_tactile`: `.sp-v10-preset-grid_2x2_tactile` (`grid-template-columns: repeat(2, 584px); grid-template-rows: repeat(2, 186px); gap: 12px 24px;` + `.sp-v10-tax-foot`)
       - `workbench_rail`: `.sp-v10-preset-workbench_rail` (rail SVG 70px + `.sp-v10-surg-sentence` + `.sp-v10-inspector` 114px)
       - `contrast_vertical`: `.sp-v10-preset-contrast_vertical` (`336px 1fr` art left + vertical `1fr 1fr` Salah ❌ / Benar ✅ right + optional 3-step summary grid)
       - `quiz_v10_stage`: `.sp-v10-preset-quiz_v10_stage` (`.sp-v10-quiz-left` `left:8px;top:10px;width:404px;height:484px` + `.sp-v10-anchor-wrap` `356px 1fr`)
    3. Surgery & character diff classes (`.sp-v10-surg-slot`, `.sp-v10-surg-bad`, `.sp-v10-surg-strike`, `.sp-v10-surg-good`, `.sp-v10-char-diff`, `.sp-v10-char-old`, `.sp-v10-char-new`), `.sp-v10-stinger`, `.sp-v10-replay-btn`.
    4. Ensure minimum font sizes inside stage: normal text `>= 16px`, pills `>= 14.5px`.

    AVOID: Adding any styles to `web_player/css/player.css`, using global selectors outside `.skolace-player`, or writing any `#hex` color literal.
    USE: Distinct `.sp-v10-*` classes and `var(--v-*)` + `color-mix(in srgb, ...)` so `light`, `prism`, `velvet`, and `dark` themes work automatically.
  </action>
  <verify>
    PowerShell check:
    `(Get-Content "web_player/css/v10_stage.css").Count -lt 400` and `(Select-String -Path "web_player/css/v10_stage.css" -Pattern "#[0-9a-fA-F]{3,8}\b").Count -eq 0`
  </verify>
  <done>`web_player/css/v10_stage.css` exists, is <400 lines, has 0 hardcoded hex colors, and styles all 5 V10 layout presets + surgery/stinger/quiz states.</done>
</task>

<task type="auto">
  <name>Create V10 anchor resolver, stage/stinger lifecycle, and 5 reserveGrid layout presets</name>
  <files>web_player/js/v10/v10_layout.js</files>
  <action>
    Create `web_player/js/v10/v10_layout.js` (<400 lines) exporting `window.SkolAceV10Layout`.
    Implement:
    1. Anchor resolver `resolveAnchor(clock, anchorSpec, defaultBlockId)`:
       - Supports string phrase, `{ phrase, occ, lead, blockId, at_offset }`, `{ block: blockId, edge: "start"|"end", offset }`, or `{ quiz_pause: "start"|"answer_start"|"end", offset }`.
       - Uses `clock.atWord`, `clock.wordSpan`, `clock.phraseWordSpans`, `clock.blockSpan` so every query resolves against `timeline.json` words[].
    2. `makeStage(activeZone, masterTl, spec, startAt, exitAt)` and `makeStinger(activeZone, masterTl, WK, spec, startAt, endAt)` mirroring `ppu-02-01-p1.js` scrub-safe enter/exit transitions.
    3. `createLayoutPreset(WK, stageBody, layoutSpec)` using `WK.reserveGrid` for all 5 presets (`hero_hook`, `grid_2x2_tactile`, `workbench_rail`, `contrast_vertical`, `quiz_v10_stage`), returning `{ grid, slots, refsById }`.
       - Support flexible `2-6` card/pillar slots cleanly in `hero_hook` and `grid_2x2_tactile` (e.g., 2-col or 3-col adaptive `reserveGrid` tracks derived from `layoutSpec.slots.length`) while keeping `maxY2 <= 585` inside `.sp-active-zone`.

    AVOID: Hardcoding episode-specific text/timestamps, exceeding 400 lines, or using any `#hex` color literals.
    USE: Pre-reserved `.sp-reserved-slot` containers via `WK.reserveGrid` so slot reveal never shifts sibling geometry (`0px` shift).
  </action>
  <verify>
    `node --check "web_player/js/v10/v10_layout.js"` exits 0; PowerShell line count < 400 and hex regex count == 0.
  </verify>
  <done>`web_player/js/v10/v10_layout.js` passes `node --check`, is <400 lines, has 0 hardcoded hex colors, and exports `resolveAnchor`, `makeStage`, `makeStinger`, and all 5 `createLayoutPreset` builders.</done>
</task>

<task type="auto">
  <name>Build 12 V10 cue operation executors preserving .sp-ink-nib writing finesse</name>
  <files>web_player/js/v10/v10_ops.js</files>
  <action>
    Create `web_player/js/v10/v10_ops.js` (<400 lines) exporting `window.SkolAceV10Ops`.
    Implement `executeCueOp(opCtx, cue)` handling ALL 12 required V10 cue operations on `masterTl` at `tStart..tEnd`:
    - `writeText`: calls `WK.writeText(masterTl, targetEl, tStart, opts)` preserving `.sp-ink-nib` live writing finesse
    - `writeWordSequence`: resolves phrase word spans via `clock.phraseWordSpans` and calls `WK.writeWordSequence` with `.sp-ink-nib` nib tracking across word tokens
    - `drawSvgStroke`: calls `WK.drawSvgStroke(masterTl, targetSvgEl, tStart, dur)`
    - `vocalHighlight`: calls `WK.vocalHighlight(masterTl, targetEl, tStart, tEnd, opts)`
    - `svgPartSpotlight`: calls `WK.svgPartSpotlight(masterTl, partEl, siblings, tStart, tEnd, opts)`
    - `charSurgery`: animates defect word surgery (rail lens X glide via `[data-part="surgical-lens"]`, `strikethrough` old `.sp-v10-surg-bad`, `.sp-v10-surg-good` character morph expansion, inspector pane switch, and slot focus)
    - `strikethrough`: scales `.sp-v10-surg-strike` `scaleX: 1`
    - `focusSlot`: calls `grid.focusSlot` or toggles `.is-active-{accent,correct,danger}`
    - `dimSiblings`: tweens sibling elements to `opacity: opts.opacity ?? 0.28` and restores on `end` if specified
    - `revealQuizOption`: reveals `#quiz-opt-{a..e}` and wires click/highlight state
    - `revealQuizAnswer`: triggers `#quiz-wait-bar` exit, `#quiz-answer-banner` entry, option statuses
    - `showAnchor`: reveals memory anchor rule rows + replay button + bounded ambient crest life.

    AVOID: Hardcoding episode-specific text/literals, adding layout builders back into `v10_ops.js`, exceeding 400 lines, or using any `#hex` color literals.
    USE: `[data-cue-id="..."]`, `[data-slot-id="..."]`, `[data-part="..."]` target lookup inside `refsById` so declarative `scene.json` targets actors/slots cleanly.
  </action>
  <verify>
    `node --check "web_player/js/v10/v10_ops.js"` exits 0; PowerShell line count < 400 and hex regex count == 0.
  </verify>
  <done>`web_player/js/v10/v10_ops.js` passes `node --check`, is <400 lines, has 0 hardcoded hex colors, and implements all 12 V10 cue operations.</done>
</task>

<task type="auto">
  <name>Build declarative V10 stage engine orchestrator</name>
  <files>web_player/js/v10/stage_engine_v10.js</files>
  <action>
    Create `web_player/js/v10/stage_engine_v10.js` (<400 lines) exporting `window.SkolAceV10Engine = { build }`.
    Implement `build(masterTl, sceneData, timeline, ctx)`:
    1. Validate presence of `SkolAceWritingKit`, `SkolAceV10Layout`, `SkolAceV10Ops`, and `ctx.syncClock`. Clear `ctx.svg` and `ctx.activeZone`.
    2. Render top-left SVG `#top-badge` using `sceneData.badge_text` (fading out before final `showAnchor` stage).
    3. Iterate `sceneData.stages || []`:
       - Resolve `enter` and `exit` via `Layout.resolveAnchor(clock, ...)`.
       - If `stage.type === "stinger"`, call `Layout.makeStinger(...)`.
       - Else call `Layout.makeStage(...)`, build `.sp-v10-head` (title + status pill), build layout via `Layout.createLayoutPreset(...)`, mount declared `stage.actors[]` via `window.SkolAceV10Actors[actor.type](actorCtx)` into their designated `slot` or stage region, and register element refs in `refsById` (including `quizSlots`, `actorHandles`, `slotMap`, `badgeEl`, `titleEl`).
    4. Iterate `sceneData.cues || []`:
       - Resolve `cue.anchor` (`start`) and optional `cue.end_anchor` (`end`) via `Layout.resolveAnchor(clock, ...)`.
       - Dispatch to `Ops.executeCueOp(opCtx, cue)`.
    5. Wire native `#quiz-overlay` interactive contract (`quiz_pause`, `ctx.selectQuizOption`, `ctx.skipQuiz`, `ctx.replay`, `2opt` / `pq_4opt` / `ds_5opt` option hiding/showing) and return `{ onTick, onQuizSelect, onReset, autoFit }` compatible with `web_player/js/engine.js` and `ppu-02-01-p1.js`.
    6. Expose `window.__skolaceV10Runtime` metadata (`schemaVersion: "10.0"`, `stageCount`, `cueCount`, `reservedSlots` list) so generic QA can inspect all reserved slots for 0px layout shift.

    AVOID: Modifying `writing_kit.js` unless strictly needed (keep it untouched if `createSyncClock` + `reserveGrid` already satisfy needs) and avoid writing >400 lines or episode-specific literals.
    USE: Clean delegation to `SkolAceWritingKit`, `SkolAceV10Layout`, `SkolAceV10Ops`, and `SkolAceV10Actors`.
  </action>
  <verify>
    `node --check "web_player/js/v10/stage_engine_v10.js"` exits 0; PowerShell line count < 400 and hex regex count == 0.
  </verify>
  <done>`web_player/js/v10/stage_engine_v10.js` passes `node --check`, is <400 lines, has 0 hardcoded hex, and exports `window.SkolAceV10Engine.build`.</done>
</task>

</tasks>

<verification>
- [ ] `node --check` passes on `v10_layout.js`, `v10_ops.js`, and `stage_engine_v10.js`
- [ ] Line counts strictly `< 400` for `v10_stage.css`, `v10_layout.js`, `v10_ops.js`, `stage_engine_v10.js`
- [ ] Zero `#rgb`/`#rrggbb` hex literals in all 4 files
- [ ] `ppu-02-01-p1.js`, `templates/index.js`, `css/player.css` untouched
</verification>

<success_criteria>
- All 4 files created cleanly under `<400` lines each with 0 hardcoded hex colors
- Declarative `"schema_version": "10.0"` runtime contract complete for Wave 2 wiring and compilation
</success_criteria>

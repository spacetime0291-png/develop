---
phase: 1
plan: 2
wave: 1
depends_on: []
files_modified:
  - web_player/js/v10/actors_bahasa.js
  - web_player/js/v10/actors_bahasa_panels.js
autonomous: true
gap_closure: false
must_haves:
  truths:
    - "All 5 Kit Bahasa parametric duotone SVG actors (ear_vs_eye_duotone, tactile_pillar_card, proofread_surgery_rail, contrast_radar_duotone, quiz_context_panel) accept dynamic labels/words/rules from scene.json"
    - "Every actor exposes semantic <g data-part='...'> groups for svgPartSpotlight and drawSvgStroke animations"
    - "All SVG strokes, fills, and pills use 100% var(--v-*) and color-mix(in srgb, ...) with 0 hardcoded hex colors"
    - "Both actor files are strictly under 400 lines and do not touch templates/index.js or ppu-02-01-p1.js"
  artifacts:
    - "web_player/js/v10/actors_bahasa.js exists (<400 lines, 0 hex)"
    - "web_player/js/v10/actors_bahasa_panels.js exists (<400 lines, 0 hex)"
  key_links:
    - "Both files register into window.SkolAceV10Actors for lookup by stage_engine_v10.js"
---

# Plan 1.2: Parametric Duotone SVG Actor Catalog — Kit Bahasa

<objective>
Extract the tactile duotone SVG craft from `ppu-02-01-p1.js` into 5 reusable, data-driven parametric SVG actors for Kit Bahasa (`T07`/`T08`), split across two small modules (`actors_bahasa.js` and `actors_bahasa_panels.js`, each <400 lines) with `<g data-part="...">` hooks and 0 hardcoded hex colors.

Purpose: Give `pbm-01-03` and all future `T07`/`T08` episodes the exact multi-layered SVG editorial craft of `ppu-02-01-p1.js` driven purely by `scene.json` parameters.
Output: `web_player/js/v10/actors_bahasa.js`, `web_player/js/v10/actors_bahasa_panels.js`.
</objective>

<context>
Load for context:
- .gsd/SPEC.md
- web_player/js/writing_kit.js
- web_player/js/custom_lessons/ppu-02-01-p1.js (lines 245-460, 565-735, 1325-1470, 1620-1820, 1945-1992, 2130-2165)
- web_player/js/svg_props.js (lines 1460-1560 for ear_vs_eye_trap visual reference)
</context>

<tasks>

<task type="auto">
  <name>Create core Bahasa duotone actors (ear_vs_eye_duotone, proofread_surgery_rail, contrast_radar_duotone)</name>
  <files>web_player/js/v10/actors_bahasa.js</files>
  <action>
    Create `web_player/js/v10/actors_bahasa.js` (<400 lines) initializing `window.SkolAceV10Actors = window.SkolAceV10Actors || {}` and registering:
    1. `ear_vs_eye_duotone(ctx, params)`:
       - Left hook card / chamber: layered duotone ear + sound waves (`data-part="ear-trap"`, danger tint) vs right eye + EYD loupe (`data-part="eye-lens"`, correct/accent tint) + central mismatch connector (`data-part="trap-vs"`), plus optional `params.cards[]` tactile word tiles (flexible 2–6 items derived purely from `params.cards`) rendered inside pre-reserved slots with `data-slot-id` and `.sp-v10-char-diff` highlights.
       - All labels (`ear_label`, `eye_label`, `badge`, `cards[]`, `mission_text`, `teasers[]`) come strictly from `params` (zero episode-specific defaults).
    2. `proofread_surgery_rail(ctx, params)`:
       - Top rail SVG (`viewBox="0 0 1180 70"`) with dashed rail line + movable duotone magnifying-lens/surgical-pen group (`data-part="surgical-lens"`, `params.rail_label || ""`).
       - Sentence card (`.sp-v10-surg-sentence`) built from `params.tokens[]`: normal `.sp-ink-word` tokens + defect `.sp-v10-surg-slot` tokens (`id: surg-<defectId>`, `.sp-v10-surg-bad` + `.sp-v10-surg-strike` + `.sp-v10-surg-good` + optional char-level highlight spans).
       - Bottom inspector card (`.sp-v10-inspector`) building pre-mounted `.sp-v10-insp-pane` panes from `params.inspector_panes[]` (`id`, `tiles[]`, `rule_pill`, `tone`) plus final clean-sweep pane.
       - Registers all defect refs & inspector panes in `ctx.refsById` for `charSurgery` / `strikethrough` cues.
    3. `contrast_radar_duotone(ctx, params)`:
       - Two-column vertical contrast view: left duotone artwork card (`ear-vs-eye` / `cross-vs-check` / `pair-badge` with `<g data-part="...">` + `drawSvgStroke` connector path `data-part="contrast-connector"`), right `reserveGrid` vertical wrong vs right cards with token slots (`p1WSent`, `p1RSent`) and rule pills (`params.pairs[]` or single-pair pane + flexible 2–6 `rule_summary` cards).

    AVOID: Hardcoding any `pbm-01-03` or `ppu-02-01-p1` words/literals (e.g., `analisa`, `aktifitas`, `resiko`, `sekadar`, `karier`) inside `actors_bahasa.js` or exceeding 400 lines.
    USE: `SkolAceWritingKit.svgEl` and `SkolAceWritingKit.htmlEl`, with 100% `var(--v-*)` attributes and `data-part` hooks.
  </action>
  <verify>
    `node --check "web_player/js/v10/actors_bahasa.js"` exits 0; PowerShell line count < 400, hex regex count == 0, and anti-hardcode scan returns 0 matches for `analisa|aktifitas|resiko|sekadar|karier`.
  </verify>
  <done>`actors_bahasa.js` registers `ear_vs_eye_duotone`, `proofread_surgery_rail`, and `contrast_radar_duotone`, is <400 lines, has 0 hardcoded hex, and contains 0 episode-specific literals.</done>
</task>

<task type="auto">
  <name>Create tactile_pillar_card and quiz_context_panel actors</name>
  <files>web_player/js/v10/actors_bahasa_panels.js</files>
  <action>
    Create `web_player/js/v10/actors_bahasa_panels.js` (<400 lines) registering into `window.SkolAceV10Actors`:
    1. `tactile_pillar_card(ctx, params)`:
       - Renders into reserved layout slots supporting flexible **2–6** pillar/card items (2-col, 2×2 symmetrical, or 3×2 grid + optional bottom `.sp-v10-tax-foot` bridge bar).
       - Each pillar card accepts `{ id, title, badge, icon_kind, diagram_parts: { left, arrow_label, right, mode }, chips: [...], focus_tone }` strictly from `params`.
       - Builds duotone vector mini-icon + anatomical transformation diagram (`viewBox="0 0 540 64"`) with `<g data-part="diagram-input">`, `<path data-part="diagram-arrow">`, `<g data-part="diagram-output">` so `drawSvgStroke`, `svgPartSpotlight`, `focusSlot`, and `writeText` animate cleanly with 0px layout shift.
       - Supports `icon_kind` variants (`suffix_tag`, `fv_switch`, `vowel_loupe`, `consonant_lock`, `affix_prefix`, `affix_infix`, `affix_suffix`, `affix_confix`, `rule_card`).
    2. `quiz_context_panel(ctx, params)`:
       - Builds left `.sp-v10-quiz-left` contextual checklist/illustration SVG (`viewBox="0 0 384 464"`) with `params.header_pill` and `params.checkpoints[]` (flexible 2–4 tactile rows with duotone icon badges, `data-part="qrow-<idx>"`, and live status text refs for `revealQuizAnswer`).
       - Wires native `#quiz-overlay` content (`variant`: `2opt` | `pq_4opt` | `ds_5opt`, `phase_badge`, `premise_fact`, `premise_conc`, `question_html`, `options: { A..E }`, `correct`, `answer_sub`) cleanly into `ctx.refsById` so `revealQuizOption` and `revealQuizAnswer` cues control staged reveal and auto-pause.
       - Also supports `mode: "anchor_card"` (or `show_anchor_panel`) rendering the duotone memory crest SVG (`.sp-v10-anchor-art` with halo, ring, tick, ribbon, 3 sparkles) + flexible 2–6 tactile rule cards + `#end-replay-btn` wired to `ctx.replay()`.

    AVOID: Writing >400 lines, touching `templates/index.js`, hardcoding `#hex` colors, or embedding `pbm-01-03`-specific word literals (`analisa`, `aktifitas`, `resiko`, `sekadar`, `karier`).
    USE: Pure parameterized SVG builders with `<g data-part="...">` and `var(--v-*)` tokens.
  </action>
  <verify>
    `node --check "web_player/js/v10/actors_bahasa_panels.js"` exits 0; PowerShell line count < 400, hex regex count == 0, and anti-hardcode scan returns 0 matches.
  </verify>
  <done>`actors_bahasa_panels.js` registers `tactile_pillar_card` and `quiz_context_panel`, supports 2–6 cards dynamically, is <400 lines, and has 0 hardcoded hex or episode-specific literals.</done>
</task>

</tasks>

<verification>
- [ ] `node --check` passes on both `actors_bahasa.js` and `actors_bahasa_panels.js`
- [ ] Line counts strictly `< 400` per file
- [ ] Zero `#rgb`/`#rrggbb` hex literals in both files
- [ ] Zero `pbm-01-03`-specific literals (`analisa`, `aktifitas`, `resiko`, `sekadar`, `karier`) in both files
- [ ] All 5 required actor names registered on `window.SkolAceV10Actors` with flexible 2–6 item support
</verification>

<success_criteria>
- All 5 parametric Kit Bahasa duotone SVG actors ready for `stage_engine_v10.js` and `pbm-01-03`
- Modularity and theme-token rules 100% respected
</success_criteria>

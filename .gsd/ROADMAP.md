# Roadmap — SkolAce V10 Data-Driven Rollout

## Overview

Transition SkolAce UTBK-SNBT Generasi 2.5 from bespoke Path 1 (`custom_lessons/*.js`) and legacy Path 2 (`templates/index.js`) to a modular, data-driven V10 engine (`schema_version: "10.0"`) capable of scaling across all 152 episodes.

---

## Phase 1: Gelombang 1 — V10 Core Engine, Kit Bahasa (`T07`/`T08`), SSOT Sync & `pbm-01-03` Proof

**Goal:** Build the modular V10 declarative engine (`web_player/js/v10/stage_engine_v10.js`, `v10_layout.js`, `v10_ops.js`, `web_player/css/v10_stage.css`), parametric Kit Bahasa duotone SVG actors (`web_player/js/v10/actors_bahasa.js`, `actors_bahasa_panels.js`), Pre-Flight Sync & Gap Validator + SSOT `manifest.json` sync (`src/scene_linter.py`, `src/manifest_sync.py`, `scripts/03b_pace_audio.py`), V10 compiler (`scripts/04_build_web_scene.py`, `scripts/v10_compiler_bahasa.py`), and generic multi-state V10 QA gate (`scripts/05_qa_web_player.py`), verified empirically on `pbm-01-03` and regression-tested on `ppu-02-01-p1`.

**Status:** ✅ Complete (6/6 plans executed across 3 waves; verified 18/18 must-haves)

| Plan | Wave | Title | Key Outputs |
|---|---|---|---|
| `1-01` | 1 | V10 Declarative Stage Engine & CSS | `web_player/css/v10_stage.css`, `web_player/js/v10/v10_layout.js`, `web_player/js/v10/v10_ops.js`, `web_player/js/v10/stage_engine_v10.js` |
| `1-02` | 1 | Parametric Kit Bahasa Duotone SVG Actors | `web_player/js/v10/actors_bahasa.js`, `web_player/js/v10/actors_bahasa_panels.js` |
| `1-03` | 1 | Pre-Flight Sync/Gap Validator & SSOT Manifest Sync | `src/scene_linter.py`, `src/manifest_sync.py`, `scripts/03b_pace_audio.py` |
| `1-04` | 2 | Player Shell & Engine V10 Routing | `web_player/index.html`, `web_player/js/engine.js` |
| `1-05` | 2 | V10 Compiler & `pbm-01-03` Build | `scripts/v10_compiler_bahasa.py`, `scripts/04_build_web_scene.py`, `web_player/lessons/pbm-01-03/scene.json`, `web_player/lessons/manifest.json` |
| `1-06` | 3 | Generic V10 QA Gate & Empirical Verification | `scripts/05_qa_web_player.py`, `output/logs/qa_v10_pbm-01-03_report.json` |

---

## Phase 2 (Future — Out of Scope for Gelombang 1)
- Kit PK/PM (`T03`–`T06`), Kit PU (`T01`–`T02`), and Kit LBI/LBE (`T09`–`T10`) parametric V10 actors and compilers.

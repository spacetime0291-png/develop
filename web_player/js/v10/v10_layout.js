/**
 * SkolAce V10 Declarative Layout & Anchor Resolver (v10_layout.js)
 * Wraps SkolAceWritingKit.reserveGrid & createSyncClock anchor resolution.
 * Exports window.SkolAceV10Layout. Zero hardcoded hex colors.
 */
(function () {
  "use strict";

  function resolveAnchor(clock, anchorSpec, defaultBlockId = null, meta = {}) {
    if (anchorSpec === null || anchorSpec === undefined) return 0;
    if (typeof anchorSpec === "number") return Math.max(0, Number(anchorSpec));
    if (typeof anchorSpec === "string") {
      return clock.atWord(anchorSpec, 1, -0.18, defaultBlockId ? { blockId: defaultBlockId } : {});
    }
    if (typeof anchorSpec !== "object") return 0;
    if (typeof anchorSpec.sec === "number") return Math.max(0, Number(anchorSpec.sec));

    if (anchorSpec.quiz_pause) {
      const qp = meta.quizPause || {};
      const key = anchorSpec.quiz_pause;
      const base =
        key === "answer_start"
          ? Number(qp.answer_start ?? qp.end ?? 0)
          : key === "end"
          ? Number(qp.end ?? 0)
          : Number(qp.start ?? 0);
      return Math.max(0, Number((base + Number(anchorSpec.offset ?? 0)).toFixed(3)));
    }

    if (anchorSpec.total_end) {
      const base = Number(meta.totalDuration ?? 0);
      return Math.max(0, Number((base + Number(anchorSpec.offset ?? 0)).toFixed(3)));
    }

    if (anchorSpec.block) {
      const bs = clock.blockSpan(anchorSpec.block);
      const base = anchorSpec.edge === "end" ? Number(bs.end || 0) : Number(bs.start || 0);
      return Math.max(0, Number((base + Number(anchorSpec.offset ?? 0)).toFixed(3)));
    }

    if (anchorSpec.phrase) {
      const occ = Number(anchorSpec.occ ?? 1);
      const lead = Number(anchorSpec.lead ?? -0.18);
      const bid = anchorSpec.blockId || anchorSpec.block_id || defaultBlockId || null;
      const opts = bid ? { blockId: bid } : {};
      const extra = Number(anchorSpec.at_offset ?? anchorSpec.offset ?? 0);
      if (anchorSpec.edge === "end") {
        const sp = clock.wordSpan(anchorSpec.phrase, occ, opts);
        return Math.max(0, Number((Number(sp.end || 0) + extra).toFixed(3)));
      }
      return Math.max(0, Number((clock.atWord(anchorSpec.phrase, occ, lead, opts) + extra).toFixed(3)));
    }

    return 0;
  }

  function resolveSpan(clock, anchorSpec, defaultBlockId = null) {
    if (!anchorSpec) return { start: 0, end: 0, words: [] };
    if (typeof anchorSpec === "string") {
      return clock.wordSpan(anchorSpec, 1, defaultBlockId ? { blockId: defaultBlockId } : {});
    }
    if (anchorSpec.block) return clock.blockSpan(anchorSpec.block);
    if (anchorSpec.phrase) {
      const bid = anchorSpec.blockId || anchorSpec.block_id || defaultBlockId || null;
      return clock.wordSpan(anchorSpec.phrase, Number(anchorSpec.occ ?? 1), bid ? { blockId: bid } : {});
    }
    return { start: 0, end: 0, words: [] };
  }

  function makeStage(activeZone, masterTl, spec = {}, startAt = 0, exitAt = null) {
    const WK = window.SkolAceWritingKit;
    const preset = spec.layout?.preset || spec.preset || "";
    const layer = WK.htmlEl("div", {
      ...(spec.id ? { id: spec.id } : {}),
      class: "sp-v10-stage",
      ...(spec.id ? { "data-stage-id": spec.id } : {}),
      ...(preset ? { "data-preset": preset } : {}),
    });
    gsap.set(layer, { autoAlpha: 0, x: 24 });
    activeZone.appendChild(layer);

    if (startAt <= 0.05) {
      gsap.set(layer, { x: 0 });
      masterTl.set(layer, { autoAlpha: 1, x: 0 }, 0);
    } else {
      masterTl.to(layer, { autoAlpha: 1, x: 0, duration: 0.36, ease: "power3.out" }, startAt);
    }
    if (exitAt !== null && exitAt !== undefined) {
      masterTl.to(layer, { autoAlpha: 0, x: -24, duration: 0.3, ease: "power2.in" }, exitAt);
    }
    return layer;
  }

  function makeStinger(activeZone, masterTl, WK, spec = {}, startAt = 0, endAt = 1.6) {
    const { svgEl, htmlEl, drawSvgStroke, writeText } = WK;
    const wrap = htmlEl("div", { ...(spec.id ? { id: spec.id } : {}), class: "sp-v10-stinger" });
    const card = htmlEl("div", { class: "v10-card sp-v10-stinger-card" });
    const badge = htmlEl("div", { class: "sp-v10-pill" }, spec.modul_label || spec.badge || "");
    const lineSvg = svgEl("svg", { viewBox: "0 0 380 14", width: "380", height: "14", "aria-hidden": "true" });
    const line = svgEl("line", {
      x1: 20, y1: 7, x2: 360, y2: 7,
      stroke: "var(--v-accent)", "stroke-width": 4.5, "stroke-linecap": "round",
    });
    lineSvg.appendChild(line);
    const h2 = htmlEl("div", { class: "sp-v10-title", style: "text-align:center;font-size:32px;" }, spec.title || "");
    const track = htmlEl("div", { class: "sp-v10-stinger-track" });
    const fill = htmlEl("div", { class: "sp-v10-stinger-fill" });
    track.appendChild(fill);
    const dotsWrap = htmlEl("div", { class: "sp-v10-stinger-dots" });
    const dots = [0, 1, 2].map(() => htmlEl("span", { class: "sp-v10-stinger-dot" }));
    dots.forEach((d) => dotsWrap.appendChild(d));
    card.append(badge, lineSvg, h2, track, dotsWrap);
    wrap.appendChild(card);
    activeZone.appendChild(wrap);

    const holdDur = Math.max(0.6, endAt - (startAt + 0.25));
    gsap.set(wrap, { autoAlpha: 0, scale: 0.94 });
    gsap.set(fill, { scaleX: 0 });
    gsap.set(dots, { opacity: 0.35, scale: 0.85 });
    masterTl.to(wrap, { autoAlpha: 1, scale: 1, duration: 0.28, ease: "power3.out" }, startAt);
    drawSvgStroke(masterTl, line, startAt + 0.08, 0.52);
    if (spec.title) writeText(masterTl, h2, startAt + 0.14, { duration: 0.72 });
    masterTl.to(fill, { scaleX: 1, duration: holdDur, ease: "none" }, startAt + 0.22);
    const dotReps = Math.max(1, Math.floor(holdDur / 0.55) - 1);
    masterTl.to(
      dots,
      { opacity: 1, scale: 1.25, duration: 0.32, stagger: 0.12, repeat: dotReps, yoyo: true, ease: "sine.inOut" },
      startAt + 0.26
    );
    masterTl.to(wrap, { autoAlpha: 0, scale: 1.03, duration: 0.26, ease: "power2.in" }, endAt);
    return { wrap, card, badge, line, title: h2, fill, dots };
  }

  function normalizeSlotDefs(spec, defaultCount, baseClass) {
    const raw = Array.isArray(spec.slots) && spec.slots.length > 0
      ? spec.slots
      : Array.from({ length: Number(spec.slot_count || defaultCount) }, (_, i) => ({ id: `slot-${i + 1}` }));
    return raw.map((def, idx) => {
      const item = typeof def === "string" ? { id: def } : { ...def };
      item.id = item.id || `slot-${idx + 1}`;
      item.className = `${baseClass} ${item.className || ""}`.trim();
      return item;
    });
  }

  function registerSlots(grid, defs, slotMap, refsById) {
    if (!grid || !Array.isArray(grid.slots)) return;
    grid.slots.forEach((slot, idx) => {
      const def = defs[idx] || {};
      const sid = def.id || `slot-${idx + 1}`;
      slot.setAttribute("data-slot-id", sid);
      slotMap[sid] = slot;
      refsById[sid] = slot;
      if (def.initial_visible) gsap.set(slot, { autoAlpha: 1, y: 0 });
    });
  }

  function buildHookFoot(WK, footSpec, refsById) {
    if (!footSpec) return null;
    const { htmlEl } = WK;
    const cfg = typeof footSpec === "string" ? { text: footSpec } : footSpec;
    const foot = htmlEl("div", { ...(cfg.id ? { id: cfg.id } : {}), class: "v10-card sp-v10-hook-foot" });
    const txt = htmlEl("div", { class: "sp-v10-hook-mission", ...(cfg.text_id ? { "data-cue-id": cfg.text_id } : {}) }, cfg.text || "");
    foot.appendChild(txt);
    if (cfg.text_id) refsById[cfg.text_id] = txt;
    if (Array.isArray(cfg.chips) && cfg.chips.length > 0) {
      const row = htmlEl("div", { class: "sp-v10-teaser-row" });
      cfg.chips.forEach((ch, idx) => {
        const cCfg = typeof ch === "string" ? { text: ch } : ch;
        const chip = htmlEl("span", {
          class: `sp-v10-mini-chip ${cCfg.tone ? "is-" + cCfg.tone : ""}`.trim(),
          ...(cCfg.id ? { id: cCfg.id, "data-cue-id": cCfg.id } : {}),
        }, cCfg.text || "");
        if (cCfg.id) refsById[cCfg.id] = chip;
        refsById[`foot-chip-${idx + 1}`] = chip;
        row.appendChild(chip);
      });
      foot.appendChild(row);
    }
    if (cfg.id) refsById[cfg.id] = foot;
    return foot;
  }

  function createLayoutPreset(WK, stageBody, layoutSpec = {}) {
    const { htmlEl, reserveGrid } = WK;
    const hasExplicitSlots = Array.isArray(layoutSpec.slots) && layoutSpec.slots.length > 0;
    const preset = String(layoutSpec.preset || (hasExplicitSlots ? "grid_2x2_tactile" : "living_canvas"));
    const slotMap = {};
    const refsById = {};
    const regions = {};
    let grid = null;
    let slots = [];

    stageBody.classList.add(`sp-v10-preset-${preset}`);

    if (preset === "living_canvas") {
      return { preset, grid, slots, slotMap, refsById, regions };
    }

    if (preset === "hero_hook") {
      const isSplit = layoutSpec.mode === "split";
      const defs = normalizeSlotDefs(layoutSpec, isSplit ? 2 : 3, "v10-card sp-v10-chamber");
      const n = defs.length;
      if (isSplit) {
        stageBody.classList.add("is-split");
        const split = htmlEl("div", { class: "sp-v10-hook-split" });
        const hero = htmlEl("div", { class: "v10-card sp-v10-hook-hero", ...(layoutSpec.hero_id ? { id: layoutSpec.hero_id } : {}) });
        split.appendChild(hero);
        regions.hero = hero;
        if (layoutSpec.hero_id) refsById[layoutSpec.hero_id] = hero;
        const cols = n <= 2 ? "1fr" : "repeat(2, minmax(0, 1fr))";
        const rows = n <= 2 ? `repeat(${Math.max(1, n)}, minmax(0, 1fr))` : n <= 4 ? "repeat(2, minmax(0, 1fr))" : "repeat(3, minmax(0, 1fr))";
        grid = reserveGrid(split, defs, { id: layoutSpec.grid_id, className: "sp-v10-hook-grid", columns: cols, rows, gap: "10px 12px", fromY: 0 });
        stageBody.appendChild(split);
      } else {
        if (layoutSpec.hero_region) {
          const hero = htmlEl("div", { class: "v10-card sp-v10-hook-hero", ...(layoutSpec.hero_id ? { id: layoutSpec.hero_id } : {}) });
          stageBody.appendChild(hero);
          regions.hero = hero;
        }
        const cols = n === 1 ? "1fr" : (n === 2 || n === 4) ? "repeat(2, minmax(0, 1fr))" : "repeat(3, minmax(0, 1fr))";
        const rows = n >= 4 ? "repeat(2, minmax(0, 1fr))" : "minmax(0, 1fr)";
        grid = reserveGrid(stageBody, defs, { id: layoutSpec.grid_id, className: "sp-v10-hook-grid", columns: cols, rows, gap: "12px", fromY: 0 });
      }
      registerSlots(grid, defs, slotMap, refsById);
      slots = grid.slots;
      const foot = buildHookFoot(WK, layoutSpec.foot, refsById);
      if (foot) {
        stageBody.appendChild(foot);
        regions.foot = foot;
      }
    } else if (preset === "grid_2x2_tactile") {
      const wrap = htmlEl("div", { class: "sp-v10-tax-wrap" });
      const defs = normalizeSlotDefs(layoutSpec, 4, "v10-card sp-v10-tax-slot");
      const n = defs.length;
      const columns = n === 1 ? "minmax(0, 1fr)" : (n === 2 || n === 4) ? "repeat(2, minmax(0, 1fr))" : "repeat(3, minmax(0, 1fr))";
      grid = reserveGrid(wrap, defs, { id: layoutSpec.grid_id, className: "sp-v10-tax-grid", columns, gap: "12px", fromY: 0 });
      grid.gridEl.setAttribute("data-slot-count", String(n));
      registerSlots(grid, defs, slotMap, refsById);
      slots = grid.slots;
      if (layoutSpec.foot) {
        const fCfg = typeof layoutSpec.foot === "string" ? { text: layoutSpec.foot } : layoutSpec.foot;
        const foot = htmlEl("div", { class: "sp-v10-tax-foot", ...(fCfg.id ? { id: fCfg.id } : {}) });
        const fLeft = htmlEl("span", { ...(fCfg.text_id ? { "data-cue-id": fCfg.text_id } : {}) }, fCfg.text || "");
        foot.appendChild(fLeft);
        if (fCfg.pill) {
          const fPill = htmlEl("span", { class: `sp-v10-pill ${fCfg.tone ? "is-" + fCfg.tone : "is-correct"}` }, fCfg.pill);
          foot.appendChild(fPill);
          if (fCfg.pill_id) refsById[fCfg.pill_id] = fPill;
        }
        if (fCfg.id) refsById[fCfg.id] = foot;
        if (fCfg.text_id) refsById[fCfg.text_id] = fLeft;
        wrap.appendChild(foot);
        regions.foot = foot;
      }
      stageBody.appendChild(wrap);
      regions.wrap = wrap;
    } else if (preset === "workbench_rail") {
      const wrap = htmlEl("div", { class: "sp-v10-surg-wrap" });
      stageBody.appendChild(wrap);
      regions.wrap = wrap;
      if (Array.isArray(layoutSpec.slots) && layoutSpec.slots.length > 0) {
        const defs = normalizeSlotDefs(layoutSpec, layoutSpec.slots.length, "");
        grid = reserveGrid(wrap, defs, { id: layoutSpec.grid_id, columns: "1fr", gap: "12px", fromY: 0 });
        registerSlots(grid, defs, slotMap, refsById);
        slots = grid.slots;
      }
    } else if (preset === "contrast_vertical") {
      const stage = htmlEl("div", { class: "sp-v10-trap-stage" });
      stageBody.appendChild(stage);
      regions.stage = stage;
      const hasSlots = Array.isArray(layoutSpec.slots) && layoutSpec.slots.length > 0;
      if (hasSlots && layoutSpec.mode === "summary") {
        const sWrap = htmlEl("div", { class: "sp-v10-trik-wrap" });
        const defs = normalizeSlotDefs(layoutSpec, 3, "v10-card sp-v10-trik-card");
        const cols = defs.length === 2 || defs.length === 4 ? "repeat(2, minmax(0, 1fr))" : "repeat(3, minmax(0, 1fr))";
        grid = reserveGrid(sWrap, defs, { id: layoutSpec.grid_id, className: "sp-v10-trik-grid", columns: cols, fromY: 0 });
        registerSlots(grid, defs, slotMap, refsById);
        slots = grid.slots;
        stage.appendChild(sWrap);
        regions.summaryWrap = sWrap;
      } else if (hasSlots) {
        const pane = htmlEl("div", { class: "sp-v10-trap-pane" });
        const art = htmlEl("div", { class: "v10-card sp-v10-trap-art" });
        pane.appendChild(art);
        const defs = normalizeSlotDefs(layoutSpec, 2, "v10-card sp-v10-trap-card");
        if (defs[0] && !defs[0].className.includes("is-")) defs[0].className += " is-wrong";
        if (defs[1] && !defs[1].className.includes("is-")) defs[1].className += " is-right";
        grid = reserveGrid(pane, defs, { id: layoutSpec.grid_id, className: "sp-v10-trap-rows", columns: "1fr", rows: "1fr 1fr", gap: "12px", fromY: 0 });
        registerSlots(grid, defs, slotMap, refsById);
        slots = grid.slots;
        stage.appendChild(pane);
        regions.pane = pane;
        regions.art = art;
      }
    } else if (preset === "quiz_v10_stage") {
      if (layoutSpec.mode === "anchor") {
        const ancWrap = htmlEl("div", { class: "sp-v10-anchor-wrap" });
        stageBody.appendChild(ancWrap);
        regions.wrap = ancWrap;
        if (Array.isArray(layoutSpec.slots) && layoutSpec.slots.length > 0) {
          const art = htmlEl("div", { class: "v10-card sp-v10-anchor-art" });
          const rulesCol = htmlEl("div", { class: "sp-v10-anchor-rules" });
          ancWrap.append(art, rulesCol);
          regions.art = art;
          regions.rules = rulesCol;
          const defs = normalizeSlotDefs(layoutSpec, layoutSpec.slots.length, "v10-card sp-v10-anchor-rule");
          grid = reserveGrid(rulesCol, defs, { id: layoutSpec.grid_id, columns: "1fr", gap: "12px", fromY: 0 });
          registerSlots(grid, defs, slotMap, refsById);
          slots = grid.slots;
        }
      } else {
        const leftPanel = htmlEl("div", { class: "v10-card sp-v10-quiz-left" });
        stageBody.appendChild(leftPanel);
        regions.leftPanel = leftPanel;
        if (Array.isArray(layoutSpec.slots) && layoutSpec.slots.length > 0) {
          const defs = normalizeSlotDefs(layoutSpec, layoutSpec.slots.length, "");
          grid = reserveGrid(leftPanel, defs, { id: layoutSpec.grid_id, columns: "1fr", gap: "10px", fromY: 0 });
          registerSlots(grid, defs, slotMap, refsById);
          slots = grid.slots;
        }
      }
    }

    return { preset, grid, slots, slotMap, refsById, regions };
  }

  const FIT_TARGETS_SEL = [
    ".sp-v10-stage-body",
    ".sp-v10-lc-shell",
    ".sp-v10-lc-main",
    ".sp-v10-lc-list",
    ".sp-v10-lc-grid",
    ".sp-v10-lc-card",
    ".sp-v10-lc-pillar",
    ".sp-v10-lc-ex-row",
    ".sp-v10-lc-duel-card",
    ".sp-v10-step",
    ".sp-v10-quiz-left",
    ".sp-v10-lc-sentence-box",
    ".sp-v10-anchor-rules",
    ".sp-v10-anchor-rule",
  ].join(", ");

  function hasStageOverflow(stageEl) {
    if (!stageEl || stageEl.clientHeight <= 0) return false;
    if (stageEl.scrollHeight > stageEl.clientHeight + 3) return true;
    const nodes = stageEl.querySelectorAll(FIT_TARGETS_SEL);
    for (let i = 0; i < nodes.length; i++) {
      const n = nodes[i];
      if (n.clientHeight > 0 && n.scrollHeight > n.clientHeight + 3) return true;
    }
    return false;
  }

  function fitV10StageText(stageEl) {
    if (!stageEl || typeof Element === "undefined" || !(stageEl instanceof Element)) return 1;
    const steps = [
      { scale: 1, pad: 1 },
      { scale: 0.94, pad: 0.9 },
      { scale: 0.88, pad: 0.8 },
      { scale: 0.82, pad: 0.72 },
    ];
    let applied = 1;
    for (let i = 0; i < steps.length; i++) {
      const st = steps[i];
      stageEl.style.setProperty("--v10-fit-scale", String(st.scale));
      stageEl.style.setProperty("--v10-fit-pad", String(st.pad));
      stageEl.setAttribute("data-fit-scale", String(st.scale));
      applied = st.scale;
      if (!hasStageOverflow(stageEl)) break;
    }
    return applied;
  }

  window.SkolAceV10Layout = {
    resolveAnchor,
    resolveSpan,
    makeStage,
    makeStinger,
    createLayoutPreset,
    fitV10StageText,
  };
})();

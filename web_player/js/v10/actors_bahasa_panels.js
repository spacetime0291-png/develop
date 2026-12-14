/**
 * SkolAce V10 Kit Bahasa Parametric Duotone SVG Actors (Panels & Cards)
 * Exports: tactile_pillar_card, quiz_context_panel
 * Constraints: 100% var(--v-*) tokens, 0 hardcoded hex, <400 lines, 0 episode literals.
 */
(function () {
  "use strict";

  window.SkolAceV10Actors = window.SkolAceV10Actors || {};

  function getWK() {
    const WK = window.SkolAceWritingKit;
    if (!WK) throw new Error("SkolAceWritingKit is required for SkolAceV10Actors.");
    return WK;
  }

  function gSet(target, vars) {
    if (typeof gsap !== "undefined" && target) gsap.set(target, vars);
  }

  function resolveCtx(ctx, paramsArg) {
    const c = ctx || {};
    return {
      ctx: c,
      params: paramsArg || c.params || (c.actor && c.actor.params) || {},
      refs: c.refsById || (c.refsById = {}),
      mountEl: c.container || c.slotEl || c.slot || c.stageBody || c.stageEl || null,
      slots: Array.isArray(c.slots) ? c.slots : null,
    };
  }

  function regRef(refs, id, el) {
    if (!id || !el) return el;
    refs[id] = el;
    if (el instanceof Element && !el.getAttribute("data-cue-id")) el.setAttribute("data-cue-id", id);
    return el;
  }

  function tryMountSvgProp(containerEl, spec, refs, actorId, extra = {}) {
    const Reg = window.SkolAceV10SvgRegistry;
    const propId = spec && (spec.svg_prop || spec.prop_id);
    if (!Reg || !propId || (typeof Reg.hasProp === "function" && !Reg.hasProp(propId))) return null;
    const propParams = {
      ...(spec.prop_params && typeof spec.prop_params === "object" ? spec.prop_params : {}),
      ...(spec.prop_variant ? { variant: spec.prop_variant, prop_variant: spec.prop_variant } : {}),
      ...(spec.badge_tone || spec.tone ? { tone: spec.badge_tone || spec.tone } : {}),
      ...extra,
    };
    return Reg.mountPropInto(containerEl, propId, propParams, refs, actorId);
  }

  function toneSuffix(tone) {
    if (tone === "correct" || tone === "right") return "is-correct";
    if (tone === "danger" || tone === "wrong") return "is-danger";
    if (tone === "neutral") return "is-neutral";
    return "is-accent";
  }

  function buildPillarMiniIcon(svgEl, iconKind, tone) {
    const svg = svgEl("svg", { viewBox: "0 0 44 36", width: "38", height: "30", "aria-hidden": "true", style: "flex-shrink:0;" });
    const g = svgEl("g", { "data-part": "pillar-icon" });
    const col = tone === "correct" ? "var(--v-correct)" : tone === "danger" ? "var(--v-danger)" : "var(--v-accent)";
    const bg = tone === "correct" ? "var(--v-correct-bg)" : tone === "danger" ? "var(--v-danger-bg)" : "var(--v-accent-soft)";
    const k = iconKind || "rule_card";

    if (k === "suffix_tag" || k === "affix_suffix") {
      g.append(svgEl("rect", { x: 4, y: 8, width: 22, height: 20, rx: 5, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }), svgEl("rect", { x: 22, y: 6, width: 18, height: 24, rx: 6, fill: bg, stroke: col, "stroke-width": 2.2 }));
    } else if (k === "fv_switch") {
      g.append(svgEl("rect", { x: 3, y: 7, width: 38, height: 22, rx: 11, fill: bg, stroke: col, "stroke-width": 2.2 }), svgEl("circle", { cx: 30, cy: 18, r: 7, fill: col }), svgEl("circle", { cx: 14, cy: 18, r: 5, fill: "var(--v-surface)" }));
    } else if (k === "vowel_loupe") {
      g.append(svgEl("circle", { cx: 18, cy: 16, r: 10, fill: bg, stroke: col, "stroke-width": 2.4 }), svgEl("line", { x1: 26, y1: 23, x2: 36, y2: 32, stroke: col, "stroke-width": 3.5, "stroke-linecap": "round" }));
    } else if (k === "consonant_lock") {
      g.append(svgEl("path", { d: "M15 16 V11 A7 7 0 0 1 29 11 V16", fill: "none", stroke: col, "stroke-width": 2.5, "stroke-linecap": "round" }), svgEl("rect", { x: 10, y: 15, width: 24, height: 17, rx: 5, fill: bg, stroke: col, "stroke-width": 2.2 }));
    } else if (k === "affix_prefix") {
      g.append(svgEl("rect", { x: 4, y: 6, width: 18, height: 24, rx: 6, fill: bg, stroke: col, "stroke-width": 2.2 }), svgEl("rect", { x: 20, y: 8, width: 20, height: 20, rx: 5, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }));
    } else if (k === "affix_infix") {
      g.append(svgEl("rect", { x: 3, y: 9, width: 11, height: 18, rx: 4, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 1.8 }), svgEl("rect", { x: 16, y: 5, width: 12, height: 26, rx: 4, fill: bg, stroke: col, "stroke-width": 2.2 }), svgEl("rect", { x: 30, y: 9, width: 11, height: 18, rx: 4, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 1.8 }));
    } else if (k === "affix_confix") {
      g.append(svgEl("path", { d: "M10 8 V4 H34 V8", fill: "none", stroke: col, "stroke-width": 2.2, "stroke-linecap": "round" }), svgEl("rect", { x: 4, y: 11, width: 12, height: 20, rx: 4, fill: bg, stroke: col, "stroke-width": 2 }), svgEl("rect", { x: 17, y: 11, width: 10, height: 20, rx: 4, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 1.8 }), svgEl("rect", { x: 28, y: 11, width: 12, height: 20, rx: 4, fill: bg, stroke: col, "stroke-width": 2 }));
    } else {
      g.append(svgEl("rect", { x: 4, y: 5, width: 36, height: 26, rx: 7, fill: bg, stroke: col, "stroke-width": 2.2 }), svgEl("path", { d: "M12 18 L18 24 L31 12", fill: "none", stroke: col, "stroke-width": 2.8, "stroke-linecap": "round", "stroke-linejoin": "round" }));
    }
    svg.appendChild(g);
    return svg;
  }

  function buildPillarDiagram(svgEl, card, refs, cid) {
    const dp = card.diagram_parts || {};
    const mode = dp.mode || "transform";
    const dSvg = svgEl("svg", { viewBox: "0 0 540 64", "aria-hidden": "true" });
    const inG = regRef(refs, `${cid}-diagram-input`, svgEl("g", { "data-part": "diagram-input" }));
    const outG = regRef(refs, `${cid}-diagram-output`, svgEl("g", { "data-part": "diagram-output" }));

    const drawBox = (parent, x, y, w, h, txt, isAccent, isCorr) => {
      const fill = isCorr ? "var(--v-correct-bg)" : isAccent ? "var(--v-accent-soft)" : "var(--v-surface-alt)";
      const stroke = isCorr ? "var(--v-correct)" : isAccent ? "var(--v-accent)" : "var(--v-border)";
      const ink = isCorr ? "var(--v-correct)" : isAccent ? "var(--v-accent)" : "var(--v-ink)";
      parent.append(
        svgEl("rect", { x, y: y + 3, width: w, height: h, rx: 11, fill: stroke, opacity: "0.24" }),
        svgEl("rect", { x, y, width: w, height: h, rx: 11, fill, stroke, "stroke-width": isCorr || isAccent ? 2.5 : 2 }),
        svgEl("text", { x: x + w / 2, y: y + h * 0.65, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: ink }, txt || "")
      );
    };

    let arrX1 = 258;
    let arrX2 = 294;
    if (mode === "infix") {
      drawBox(inG, 4, 13, 66, 40, dp.left || "", false, false);
      drawBox(inG, 78, 11, 74, 42, dp.mid || "", true, false);
      drawBox(inG, 160, 13, 88, 40, dp.right_stem || "", false, false);
    } else if (mode === "confix") {
      inG.appendChild(svgEl("path", { d: "M38 12 V5 H242 V12", fill: "none", stroke: "var(--v-accent)", "stroke-width": 2.6, "stroke-linecap": "round" }));
      drawBox(inG, 4, 16, 72, 40, dp.left || "", true, false);
      drawBox(inG, 84, 16, 84, 40, dp.mid || "", false, false);
      drawBox(inG, 176, 16, 74, 40, dp.right_affix || "", true, false);
      arrX1 = 264;
      arrX2 = 298;
    } else if (dp.mid) {
      drawBox(inG, 4, 10, 112, 42, dp.left || "", mode === "prefix", false);
      inG.appendChild(svgEl("text", { x: 129, y: 37, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-muted)" }, "+"));
      drawBox(inG, 142, 10, 108, 42, dp.mid || "", mode !== "prefix", false);
    } else {
      drawBox(inG, 4, 10, 238, 42, dp.left || "", true, false);
    }

    const arr = regRef(refs, `${cid}-diagram-arrow`, svgEl("path", {
      "data-part": "diagram-arrow",
      d: `M${arrX1} 32 H${arrX2} M${arrX2 - 9} 24 L${arrX2 + 1} 32 L${arrX2 - 9} 40`,
      fill: "none", stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round",
    }));
    if (dp.arrow_label) {
      dSvg.appendChild(svgEl("text", { x: (arrX1 + arrX2) / 2, y: 16, "text-anchor": "middle", "font-size": 12.5, "font-weight": 800, fill: "var(--v-accent)" }, dp.arrow_label));
    }
    drawBox(outG, arrX2 + 16, 10, 520 - (arrX2 + 16), 42, dp.right || "", false, true);
    if (dp.output_hidden === true) gSet(outG, { autoAlpha: 0, x: -8 });
    dSvg.append(inG, arr, outG);
    return dSvg;
  }

  function populatePillarSlot(htmlEl, svgEl, slotEl, card, refs, idx) {
    const cid = card.id || card.slot_id || `pillar-${idx + 1}`;
    slotEl.setAttribute("data-slot-id", cid);
    if (card.focus_tone) slotEl.dataset.focusTone = card.focus_tone;
    regRef(refs, cid, slotEl);

    let iconNode;
    const iconPropId = card.icon_prop || card.svg_prop || card.prop_id;
    if (iconPropId && window.SkolAceV10SvgRegistry?.hasProp?.(iconPropId)) {
      iconNode = htmlEl("div", { class: "sp-v10-pillar-icon-prop" });
      tryMountSvgProp(iconNode, { ...card, svg_prop: iconPropId }, refs, cid, { compact: true });
    } else {
      iconNode = buildPillarMiniIcon(svgEl, card.icon_kind, card.focus_tone || "accent");
    }
    const headLeft = htmlEl("div", { style: "display:flex;align-items:center;gap:10px;min-width:0;" }, [
      iconNode,
      regRef(refs, `${cid}-title`, htmlEl("span", { class: "sp-v10-tax-name" }, card.title || "")),
    ]);
    const head = htmlEl("div", { class: "sp-v10-tax-slot-head" }, [
      headLeft,
      regRef(refs, `${cid}-badge`, htmlEl("span", { class: `sp-v10-pill ${toneSuffix(card.badge_tone || card.focus_tone || "accent")}` }, card.badge || "")),
    ]);
    const diagWrap = htmlEl("div", { class: "sp-v10-tax-diagram" }, buildPillarDiagram(svgEl, card, refs, cid));
    const chipsRow = htmlEl("div", { class: "sp-v10-tax-chips" });
    (card.chips || []).forEach((ch, ci) => {
      const isObj = ch && typeof ch === "object";
      const chId = (isObj && ch.id) || `${cid}-chip-${ci + 1}`;
      chipsRow.appendChild(regRef(refs, chId, htmlEl("span", { class: "sp-v10-affix-chip" }, isObj ? ch.text || "" : String(ch))));
    });
    slotEl.append(head, diagWrap, chipsRow);
  }

  /**
   * 4. tactile_pillar_card(ctx, params)
   * Flexible 2-6 pillar cards inside reserved grid + optional bottom bridge bar.
   */
  function tactile_pillar_card(ctx, paramsArg) {
    const { svgEl, htmlEl, reserveGrid } = getWK();
    const { params, refs, mountEl, slots } = resolveCtx(ctx, paramsArg);
    const list = params.pillars || params.cards || params.items;

    if (!Array.isArray(list)) {
      const target = mountEl || (slots && slots[0]);
      if (target) {
        target.classList.add("v10-card", "sp-v10-tax-slot");
        populatePillarSlot(htmlEl, svgEl, target, params, refs, 0);
      }
      return { root: target };
    }

    const items = list.slice(0, 6);
    const wrap = htmlEl("div", { class: "sp-v10-tax-wrap" });
    const cols = items.length <= 3 ? `repeat(${Math.max(1, items.length)}, minmax(0, 1fr))` : items.length === 4 ? "repeat(2, minmax(0, 1fr))" : "repeat(3, minmax(0, 1fr))";
    const rows = items.length <= 3 ? "minmax(0, 1fr)" : "repeat(2, minmax(0, 1fr))";
    const useExternal = Array.isArray(slots) && slots.length >= items.length;
    let grid = null;

    if (!useExternal) {
      grid = reserveGrid(
        wrap,
        items.map((it, idx) => ({ id: it.id || it.slot_id || `tax-slot-${idx + 1}`, className: "v10-card sp-v10-tax-slot" })),
        { id: params.grid_id || "tax-grid", className: "sp-v10-tax-grid", columns: cols, rows, fromY: 0 }
      );
      if (params.slots_initially_hidden !== true) gSet(grid.slots, { autoAlpha: 1, y: 0 });
    }
    items.forEach((it, idx) => {
      const sl = useExternal ? slots[idx] : grid.slots[idx];
      sl.classList.add("v10-card", "sp-v10-tax-slot");
      populatePillarSlot(htmlEl, svgEl, sl, it, refs, idx);
    });

    if (params.foot && (params.foot.left || params.foot.right)) {
      const footId = params.foot.id || "tax-foot";
      const footLeft = regRef(refs, params.foot.text_id || `${footId}-text`, htmlEl("span", {}, params.foot.left || ""));
      const footPill = params.foot.right ? regRef(refs, params.foot.pill_id || `${footId}-pill`, htmlEl("span", { class: "sp-v10-pill" }, params.foot.right)) : null;
      const foot = regRef(refs, footId, htmlEl("div", { class: "sp-v10-tax-foot" }, [footLeft, footPill]));
      wrap.appendChild(foot);
    }

    if (mountEl) mountEl.appendChild(wrap);
    return { root: wrap, grid };
  }

  function buildCheckIcon(svgEl, kind, cx, cy) {
    const g = svgEl("g", {});
    if (kind === "lock") {
      g.append(svgEl("path", { d: `M${cx - 7} ${cy - 1} V${cy - 7} A7 7 0 0 1 ${cx + 7} ${cy - 7} V${cy - 1}`, fill: "none", stroke: "var(--v-accent)", "stroke-width": 2.8, "stroke-linecap": "round" }), svgEl("rect", { x: cx - 11, y: cy - 1, width: 22, height: 15, rx: 4, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }));
    } else if (kind === "target") {
      g.append(svgEl("circle", { cx, cy, r: 17, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.4 }), svgEl("circle", { cx, cy, r: 8, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 2.4 }), svgEl("circle", { cx, cy, r: 3.5, fill: "var(--v-accent)" }));
    } else {
      g.append(svgEl("circle", { cx: cx - 3, cy: cy - 3, r: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.8 }), svgEl("line", { x1: cx + 6, y1: cy + 6, x2: cx + 15, y2: cy + 15, stroke: "var(--v-accent)", "stroke-width": 4, "stroke-linecap": "round" }));
    }
    return g;
  }

  function renderAnchorMode(ctxObj, params, refs, mountEl, svgEl, htmlEl) {
    const reuseWrap = Boolean(mountEl && mountEl.classList?.contains("sp-v10-anchor-wrap"));
    const wrap = regRef(refs, params.id || "anchor-wrap", reuseWrap ? mountEl : htmlEl("div", { class: "sp-v10-anchor-wrap" }));
    const reuseArt = Boolean(ctxObj.regions && ctxObj.regions.art);
    const art = regRef(refs, "anchor-art", reuseArt ? ctxObj.regions.art : htmlEl("div", { class: "v10-card sp-v10-anchor-art" }));
    const anchorActorId = params.id || "anchor";
    if (params.svg_prop || params.prop_id) {
      const inner = htmlEl("div", { class: "sp-v10-anchor-art-inner" });
      const propBox = htmlEl("div", { class: "sp-v10-anchor-prop" });
      if (tryMountSvgProp(propBox, params, refs, anchorActorId)) {
        const cap = htmlEl("div", { class: "sp-v10-anchor-caption" }, [
          htmlEl("div", { style: "font-size:22px;font-weight:800;color:var(--v-accent);line-height:1.15;" }, params.brand_text || "skolace.my.id"),
          params.subtitle || params.anchor_sub ? htmlEl("div", { style: "font-size:15px;font-weight:700;color:var(--v-muted);margin-top:2px;" }, params.subtitle || params.anchor_sub) : null,
        ]);
        inner.append(propBox, cap);
        art.appendChild(inner);
      }
    }
    if (!art.firstChild) {
      const svg = svgEl("svg", { viewBox: "0 0 320 360", "aria-hidden": "true" });
      const crest = regRef(refs, "anchor-crest", svgEl("g", { "data-part": "anchor-crest" }));
      const halo = regRef(refs, "crest-halo", svgEl("circle", { "data-part": "crest-halo", cx: 160, cy: 126, r: 94, fill: "var(--v-correct-bg)", "fill-opacity": "0.45" }));
      const ribbon = regRef(refs, "crest-ribbon", svgEl("path", { "data-part": "crest-ribbon", d: "M124 198 L138 228 L160 214 L182 228 L196 198", fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5, "stroke-linejoin": "round" }));
      const ring = regRef(refs, "crest-ring", svgEl("circle", { "data-part": "crest-ring", cx: 160, cy: 126, r: 78, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 4.5 }));
      const tick = regRef(refs, "crest-tick", svgEl("path", { "data-part": "crest-tick", d: "M124 128 L150 154 L198 100", fill: "none", stroke: "var(--v-correct)", "stroke-width": 8, "stroke-linecap": "round", "stroke-linejoin": "round" }));
      const s1 = regRef(refs, "crest-spark-1", svgEl("path", { "data-part": "crest-spark-1", d: "M58 56 L62 46 L66 56 L76 60 L66 64 L62 74 L58 64 L48 60 Z", fill: "var(--v-accent)" }));
      const s2 = regRef(refs, "crest-spark-2", svgEl("path", { "data-part": "crest-spark-2", d: "M260 66 L263 58 L266 66 L274 69 L266 72 L263 80 L260 72 L252 69 Z", fill: "var(--v-correct)" }));
      const s3 = regRef(refs, "crest-spark-3", svgEl("path", { "data-part": "crest-spark-3", d: "M248 182 L251 174 L254 182 L262 185 L254 188 L251 196 L248 188 L240 185 Z", fill: "var(--v-accent)" }));
      crest.append(halo, ribbon, ring, tick, s1, s2, s3);
      svg.append(
        crest,
        svgEl("text", { x: 160, y: 274, "text-anchor": "middle", "font-size": 25, "font-weight": 800, fill: "var(--v-accent)" }, params.brand_text || "skolace.my.id"),
        svgEl("text", { x: 160, y: 306, "text-anchor": "middle", "font-size": 17, "font-weight": 700, fill: "var(--v-muted)" }, params.subtitle || params.anchor_sub || "")
      );
      art.appendChild(svg);
    }

    const rules = (Array.isArray(params.rules) ? params.rules : params.cards || []).slice(0, 6);
    const compact = rules.length >= 4;
    const reuseRulesCol = Boolean(ctxObj.regions && ctxObj.regions.rules);
    const col = reuseRulesCol ? ctxObj.regions.rules : htmlEl("div", { class: "sp-v10-anchor-rules", style: compact ? "gap:8px;" : "" });
    const extSlots = Array.isArray(ctxObj.slots) && ctxObj.slots.length >= rules.length ? ctxObj.slots : null;
    const anchorRules = [];
    const anchorRuleTexts = [];
    rules.forEach((r, idx) => {
      const isObj = r && typeof r === "object";
      const rid = (isObj && r.id) || `anchor-rule-${idx + 1}`;
      const num = isObj && r.num !== undefined ? String(r.num) : String(idx + 1);
      const txt = isObj ? r.text || r.title || "" : String(r);
      const toneCls = isObj && r.tone === "accent" ? "" : "is-correct";
      const rTxt = regRef(refs, `${rid}-text`, htmlEl("span", { class: "sp-v10-anchor-text", "data-anchor-text": "1" }, txt));
      const numEl = regRef(refs, `${rid}-num`, htmlEl("span", { class: `sp-v10-pill ${toneCls}`.trim(), style: "font-size:17px;" }, num));
      let row;
      if (extSlots) {
        row = extSlots[idx];
        row.classList.add("v10-card", "sp-v10-anchor-rule");
        row.setAttribute("data-slot-id", rid);
        if (compact) row.style.cssText += ";padding:10px 16px;font-size:18px;gap:12px;";
        row.append(numEl, rTxt);
        regRef(refs, rid, row);
      } else {
        row = regRef(refs, rid, htmlEl("div", {
          id: rid,
          class: "v10-card sp-v10-anchor-rule",
          "data-slot-id": rid,
          style: compact ? "padding:10px 16px;font-size:18px;gap:12px;" : "",
        }, [numEl, rTxt]));
        col.appendChild(row);
      }
      row._textEl = rTxt;
      if (ctxObj.slotMap) ctxObj.slotMap[rid] = row;
      if (params.init_hidden) gSet(row, { autoAlpha: 0, y: 10 });
      anchorRules.push(row);
      anchorRuleTexts.push(rTxt);
    });
    refs.anchorRules = anchorRules;
    refs.anchorRuleTexts = anchorRuleTexts;

    const replayBtn = regRef(refs, "end-replay-btn", htmlEl("button", { type: "button", id: "end-replay-btn", class: "sp-v10-replay-btn" }, params.replay_label || "↻ Ulangi Materi"));
    replayBtn.addEventListener("click", () => {
      const fn = ctxObj.replay || (ctxObj.ctx && ctxObj.ctx.replay) || (ctxObj.playerCtx && ctxObj.playerCtx.replay);
      if (typeof fn === "function") fn();
    });
    if (params.init_hidden) gSet(replayBtn, { autoAlpha: 0, y: 10 });
    col.appendChild(replayBtn);

    if (!reuseArt) wrap.appendChild(art);
    if (!reuseRulesCol) wrap.appendChild(col);
    if (mountEl && !reuseWrap) mountEl.appendChild(wrap);
    return { root: wrap, art, replayBtn, anchorRules, anchorRuleTexts };
  }

  /**
   * 5. quiz_context_panel(ctx, params)
   * Checklist HTML Flexbox + native #quiz-overlay wiring OR anchor_card mode.
   */
  function quiz_context_panel(ctx, paramsArg) {
    const { svgEl, htmlEl } = getWK();
    const { ctx: c, params, refs, mountEl } = resolveCtx(ctx, paramsArg);

    if (params.mode === "anchor_card" || params.show_anchor_panel) {
      return renderAnchorMode(c, params, refs, mountEl, svgEl, htmlEl);
    }

    const reuseLeft = Boolean(mountEl && mountEl.classList?.contains("sp-v10-quiz-left"));
    const leftPanel = regRef(refs, params.id || "quiz-left", reuseLeft ? mountEl : htmlEl("div", { class: "v10-card sp-v10-quiz-left" }));
    const hPill = String(params.header_pill || "");
    if (hPill) {
      const pillEl = regRef(refs, "quiz-header-pill", htmlEl("span", { class: "sp-v10-pill", "data-part": "quiz-header-pill" }, hPill));
      leftPanel.appendChild(htmlEl("div", { class: "sp-v10-quiz-head" }, pillEl));
    }
    const quizPropId = params.svg_prop || params.prop_id;
    if (quizPropId && window.SkolAceV10SvgRegistry?.hasProp?.(quizPropId)) {
      const quizPropBox = htmlEl("div", { class: "sp-v10-quiz-prop" });
      if (tryMountSvgProp(quizPropBox, params, refs, params.id || "quiz-left")) {
        leftPanel.appendChild(quizPropBox);
      }
    }

    const cps = (Array.isArray(params.checkpoints) ? params.checkpoints : []).slice(0, 4);
    const rowsWrap = htmlEl("div", { class: "sp-v10-quiz-rows", "data-row-count": String(cps.length) });
    const icons = ["loupe", "lock", "target", "loupe"];
    cps.forEach((cp, idx) => {
      const rowId = cp.id || `qrow-${idx}`;
      const iconSvg = svgEl("svg", { viewBox: "0 0 48 48", width: "44", height: "44", "aria-hidden": "true" });
      iconSvg.append(
        svgEl("circle", { cx: 24, cy: 24, r: 21, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 2.4 }),
        buildCheckIcon(svgEl, cp.icon_kind || icons[idx % icons.length], 24, 24)
      );
      const iconBox = htmlEl("div", { class: "sp-v10-quiz-icon" }, iconSvg);
      const titleEl = regRef(refs, `${rowId}-title`, htmlEl("div", { class: "sp-v10-quiz-title" }, cp.title || ""));
      const statusEl = regRef(refs, `qrow-${idx}-status`, htmlEl("span", { class: "sp-v10-quiz-status" }, cp.sub || ""));
      if (`qrow-${idx}-title` !== `${rowId}-title`) refs[`qrow-${idx}-title`] = titleEl;
      if (cp.id && `${cp.id}-status` !== `qrow-${idx}-status`) refs[`${cp.id}-status`] = statusEl;
      const copyCol = htmlEl("div", { class: "sp-v10-quiz-copy" }, [titleEl, statusEl]);
      const rowEl = regRef(refs, rowId, htmlEl("div", {
        id: rowId,
        class: "sp-v10-quiz-row",
        "data-part": `qrow-${idx}`,
      }, [iconBox, copyCol]));
      if (rowId !== `qrow-${idx}`) refs[`qrow-${idx}`] = rowEl;
      rowEl._statusEl = statusEl;
      rowEl._titleEl = titleEl;
      rowEl._revealSub = cp.revealed_sub || cp.answer_text || "";
      if (params.init_hidden) gSet(rowEl, { autoAlpha: 0, y: 12 });
      rowsWrap.appendChild(rowEl);
    });
    leftPanel.appendChild(rowsWrap);
    if (mountEl && !reuseLeft) mountEl.appendChild(leftPanel);

    // Wire native #quiz-overlay
    const overlay = document.getElementById("quiz-overlay");
    const variant = params.variant || "2opt";
    const keyMap = { "2opt": ["A", "B"], pq_4opt: ["A", "B", "C", "D"], ds_5opt: ["A", "B", "C", "D", "E"] };
    const activeKeys = keyMap[variant] || Object.keys(params.options || {}).map((k) => k.toUpperCase());
    const correctKey = String(params.correct || "A").toUpperCase();

    if (overlay) {
      regRef(refs, "quiz-overlay", overlay);
      overlay.dataset.variant = variant;
      const pRow = regRef(refs, "quiz-premise-row", document.getElementById("quiz-premise-row"));
      const badge = overlay.querySelector(".quiz-phase-badge");
      const fact = overlay.querySelector(".quiz-premise-fact");
      const conc = overlay.querySelector(".quiz-premise-conc");
      if (pRow) pRow.hidden = !(params.premise_fact || params.premise_conc);
      if (badge && params.phase_badge) badge.textContent = params.phase_badge;
      if (fact) fact.textContent = params.premise_fact || "";
      if (conc) conc.textContent = params.premise_conc || "";

      const qBox = regRef(refs, "quiz-question-box", document.getElementById("quiz-question-box"));
      if (qBox) {
        if (params.question_html) qBox.innerHTML = params.question_html;
        else if (params.question) qBox.textContent = params.question;
        const kw = qBox.querySelector("#quiz-keyword-mark");
        if (kw) { regRef(refs, "quiz-keyword-mark", kw); gSet(kw, { "--mark-progress": 0 }); }
      }

      const opts = params.options || {};
      ["A", "B", "C", "D", "E"].forEach((k) => {
        const lk = k.toLowerCase();
        const optEl = document.getElementById(`quiz-opt-${lk}`);
        const stEl = document.getElementById(`quiz-opt-${lk}-status`);
        if (!optEl) return;
        const show = activeKeys.includes(k) && opts[k] !== undefined && opts[k] !== null;
        optEl.hidden = !show;
        regRef(refs, `quiz-opt-${lk}`, optEl);
        if (stEl) regRef(refs, `quiz-opt-${lk}-status`, stEl);
        if (!show) return;
        const tEl = optEl.querySelector(".quiz-opt-text");
        if (tEl) {
          const val = opts[k];
          if (val && typeof val === "object") { if (val.html) tEl.innerHTML = val.html; else tEl.textContent = val.text || ""; }
          else if (typeof val === "string" && val.includes("<")) tEl.innerHTML = val;
          else tEl.textContent = String(val);
          tEl.querySelectorAll("[id]").forEach((ch) => regRef(refs, ch.id, ch));
        }
        optEl.onclick = () => {
          const st = c.state || (c.ctx && c.ctx.state) || (c.playerCtx && c.playerCtx.state) || {};
          const selFn = c.selectQuizOption || (c.ctx && c.ctx.selectQuizOption) || (c.playerCtx && c.playerCtx.selectQuizOption);
          if (st.interactiveQuizEnabled && !st.quizAnswered && typeof selFn === "function") {
            if (k !== correctKey) { optEl.classList.remove("is-shaking"); void optEl.offsetWidth; optEl.classList.add("is-shaking"); }
            selFn(k);
          }
        };
      });

      const skipBtn = regRef(refs, "quiz-skip-btn", document.getElementById("quiz-skip-btn"));
      if (skipBtn) skipBtn.onclick = () => { const fn = c.skipQuiz || (c.ctx && c.ctx.skipQuiz) || (c.playerCtx && c.playerCtx.skipQuiz); if (typeof fn === "function") fn(); };
      const ringProg = regRef(refs, "quiz-ring-progress", document.getElementById("quiz-ring-progress"));
      if (ringProg) gSet(ringProg, { strokeDasharray: 2 * Math.PI * 26, strokeDashoffset: 0 });
      ["quiz-wait-bar", "quiz-ring-num", "quiz-wait-hint", "quiz-answer-banner", "quiz-ans-title", "quiz-ans-sub"].forEach((id) => regRef(refs, id, document.getElementById(id)));
      if (params.init_hidden !== false) gSet(overlay, { opacity: 0 });
      refs.__quizMeta = { variant, activeKeys, correct: correctKey, answer_sub: params.answer_sub || "", checkpoints: cps };
    }

    return { root: leftPanel, checkpoints: cps };
  }

  window.SkolAceV10Actors.tactile_pillar_card = tactile_pillar_card;
  window.SkolAceV10Actors.quiz_context_panel = quiz_context_panel;
})();

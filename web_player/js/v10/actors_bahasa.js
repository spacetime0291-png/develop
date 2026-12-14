/**
 * SkolAce V10 Kit Bahasa Parametric Duotone SVG Actors (Core)
 * Exports: ear_vs_eye_duotone, proofread_surgery_rail, contrast_radar_duotone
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
      ...(spec.vs_symbol ? { vs_symbol: spec.vs_symbol } : {}),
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

  function appendCharDiff(htmlEl, parent, spec, fallbackText) {
    const wrap = htmlEl("span", { class: "sp-v10-char-diff" });
    if (Array.isArray(spec) && spec.length > 0) {
      spec.forEach((s) => {
        if (typeof s === "string") wrap.appendChild(document.createTextNode(s));
        else wrap.appendChild(s.kind === "old" || s.kind === "new" ? htmlEl("span", { class: `sp-v10-char-${s.kind}` }, s.text || "") : document.createTextNode(s.text || ""));
      });
    } else if (spec && typeof spec === "object" && (spec.prefix || spec.diff || spec.suffix)) {
      if (spec.prefix) wrap.appendChild(document.createTextNode(spec.prefix));
      if (spec.diff) wrap.appendChild(htmlEl("span", { class: spec.kind === "old" ? "sp-v10-char-old" : "sp-v10-char-new" }, spec.diff));
      if (spec.suffix) wrap.appendChild(document.createTextNode(spec.suffix));
    } else wrap.textContent = String(fallbackText || "");
    parent.appendChild(wrap);
    return wrap;
  }

  function svgPill(svgEl, cx, cy, w, h, label, tone) {
    const g = svgEl("g", {});
    const fill = tone === "correct" ? "var(--v-correct-bg)" : tone === "danger" ? "var(--v-danger-bg)" : "var(--v-accent-soft)";
    const stroke = tone === "correct" ? "var(--v-correct)" : tone === "danger" ? "var(--v-danger)" : "var(--v-accent)";
    g.append(
      svgEl("rect", { x: cx - w / 2, y: cy - h / 2, width: w, height: h, rx: h / 2, fill, stroke, "stroke-width": 1.8 }),
      svgEl("text", { x: cx, y: cy + 5, "text-anchor": "middle", "font-size": 13, "font-weight": 800, fill: stroke }, label || "")
    );
    return g;
  }

  function buildEarTrapGroup(svgEl, ox, oy, label, refs, prefix) {
    const g = svgEl("g", { "data-part": "ear-trap" });
    const earOuter = regRef(refs, `${prefix}-ear-stroke`, svgEl("path", {
      "data-part": "ear-stroke",
      d: `M${ox + 82} ${oy + 52} C${ox + 50} ${oy + 52} ${ox + 42} ${oy + 92} ${ox + 60} ${oy + 116} C${ox + 70} ${oy + 129} ${ox + 68} ${oy + 148} ${ox + 88} ${oy + 148} C${ox + 104} ${oy + 148} ${ox + 108} ${oy + 132} ${ox + 102} ${oy + 120} C${ox + 96} ${oy + 108} ${ox + 108} ${oy + 98} ${ox + 108} ${oy + 82} C${ox + 108} ${oy + 62} ${ox + 96} ${oy + 52} ${ox + 82} ${oy + 52} Z`,
      fill: "var(--v-danger-bg)", "fill-opacity": "0.45", stroke: "var(--v-ink)", "stroke-width": 3, "stroke-linecap": "round",
    }));
    g.append(
      svgEl("rect", { x: ox, y: oy, width: 224, height: 190, rx: 22, fill: "var(--v-surface-alt)", stroke: "var(--v-danger)", "stroke-width": 2.5 }),
      earOuter,
      svgEl("path", { d: `M${ox + 82} ${oy + 72} C${ox + 68} ${oy + 72} ${ox + 66} ${oy + 94} ${ox + 78} ${oy + 104}`, fill: "none", stroke: "var(--v-danger)", "stroke-width": 2.8, "stroke-linecap": "round" }),
      regRef(refs, `${prefix}-ear-wave-1`, svgEl("path", { "data-part": "ear-wave-1", d: `M${ox + 128} ${oy + 68} Q${ox + 142} ${oy + 94} ${ox + 128} ${oy + 120}`, fill: "none", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linecap": "round" })),
      regRef(refs, `${prefix}-ear-wave-2`, svgEl("path", { "data-part": "ear-wave-2", d: `M${ox + 146} ${oy + 54} Q${ox + 166} ${oy + 94} ${ox + 146} ${oy + 134}`, fill: "none", stroke: "var(--v-danger)", "stroke-width": 2.6, "stroke-linecap": "round" }))
    );
    if (label) g.appendChild(svgPill(svgEl, ox + 112, oy + 166, 184, 30, label, "danger"));
    return regRef(refs, "ear-trap", g);
  }

  function buildEyeLensGroup(svgEl, ox, oy, label, loupeLabel, refs, prefix) {
    const g = svgEl("g", { "data-part": "eye-lens" });
    const eyeArc = regRef(refs, `${prefix}-eye-stroke`, svgEl("path", { "data-part": "eye-stroke", d: `M${ox + 34} ${oy + 88} Q${ox + 86} ${oy + 38} ${ox + 138} ${oy + 88} Q${ox + 86} ${oy + 138} ${ox + 34} ${oy + 88} Z`, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 3, "stroke-linejoin": "round" }));
    g.append(
      svgEl("rect", { x: ox, y: oy, width: 224, height: 190, rx: 22, fill: "var(--v-surface-alt)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
      eyeArc,
      svgEl("circle", { cx: ox + 86, cy: oy + 88, r: 17, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.8 }),
      svgEl("circle", { cx: ox + 86, cy: oy + 88, r: 7, fill: "var(--v-accent)" }),
      svgEl("circle", { cx: ox + 170, cy: oy + 80, r: 24, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 3 }),
      svgEl("line", { x1: ox + 187, y1: oy + 97, x2: ox + 204, y2: oy + 114, stroke: "var(--v-correct)", "stroke-width": 3.4, "stroke-linecap": "round" }),
      svgEl("text", { x: ox + 170, y: oy + 85, "text-anchor": "middle", "font-size": 12.5, "font-weight": 800, fill: "var(--v-correct)" }, loupeLabel || "")
    );
    if (label) g.appendChild(svgPill(svgEl, ox + 112, oy + 166, 184, 30, label, "correct"));
    return regRef(refs, "eye-lens", g);
  }

  /**
   * 1. ear_vs_eye_duotone(ctx, params)
   * Duotone ear-vs-eye chamber + flexible 2-6 tactile word slots + optional mission bar.
   */
  function ear_vs_eye_duotone(ctx, paramsArg) {
    const { svgEl, htmlEl, reserveGrid } = getWK();
    const { params, refs, mountEl, slots } = resolveCtx(ctx, paramsArg);
    const body = htmlEl("div", { class: "sp-v10-hook-body" });
    const prefix = params.id || "hook";

    const chamber = regRef(refs, `${prefix}-chamber`, htmlEl("div", { class: "v10-card sp-v10-chamber", "data-part": "ear-eye-chamber" }));
    if (params.badge) {
      chamber.appendChild(htmlEl("div", { class: `sp-v10-chamber-ribbon ${toneSuffix(params.badge_tone || "accent")}` }, [
        regRef(refs, `${prefix}-badge`, htmlEl("span", {}, params.badge)),
        params.badge_sub ? regRef(refs, `${prefix}-badge-sub`, htmlEl("span", { style: "font-size:16px;" }, params.badge_sub)) : null,
      ]));
    }

    const svgWrap = htmlEl("div", { class: "sp-v10-chamber-svg" });
    const mounted = tryMountSvgProp(svgWrap, params, refs, prefix);
    let svg;
    if (mounted) {
      svg = mounted.svg;
    } else {
      svg = svgEl("svg", { viewBox: "0 0 640 230", "aria-hidden": "true" });
      const midG = regRef(refs, "trap-vs", svgEl("g", { "data-part": "trap-vs" }));
      midG.append(
        regRef(refs, `${prefix}-bridge`, svgEl("line", { "data-part": "trap-bridge", x1: 260, y1: 115, x2: 380, y2: 115, stroke: "var(--v-border)", "stroke-width": 3, "stroke-linecap": "round", "stroke-dasharray": "8 6" })),
        svgEl("rect", { x: 289, y: 94, width: 62, height: 42, rx: 21, fill: "var(--v-mark-bg)", stroke: "var(--v-danger)", "stroke-width": 2.5 }),
        svgEl("text", { x: 320, y: 123, "text-anchor": "middle", "font-size": 22, "font-weight": 800, fill: "var(--v-mark-ink)" }, params.vs_symbol || "≠")
      );
      svg.append(buildEarTrapGroup(svgEl, 26, 20, params.ear_label || "", refs, prefix), midG, buildEyeLensGroup(svgEl, 390, 20, params.eye_label || "", params.loupe_label || "", refs, prefix));
      svgWrap.appendChild(svg);
    }
    chamber.appendChild(svgWrap);
    body.appendChild(chamber);

    const cards = Array.isArray(params.cards) ? params.cards.slice(0, 6) : [];
    let cardGrid = null;
    if (cards.length > 0) {
      const cols = cards.length <= 3 ? cards.length : cards.length === 4 ? 2 : 3;
      const useExternal = Array.isArray(slots) && slots.length >= cards.length;
      if (!useExternal) {
        cardGrid = reserveGrid(body, cards.map((c, idx) => ({ id: c.slot_id || c.id || `${prefix}-card-${idx + 1}`, className: "v10-card sp-v10-chamber" })), { id: `${prefix}-cards-grid`, className: "sp-v10-hook-grid", columns: `repeat(${cols}, minmax(0, 1fr))` });
        if (params.slots_initially_hidden !== true) gSet(cardGrid.slots, { autoAlpha: 1, y: 0 });
        cardGrid.gridEl.style.height = "auto";
      }
      cards.forEach((c, idx) => {
        const slotEl = useExternal ? slots[idx] : cardGrid.slots[idx];
        const cid = c.slot_id || c.id || `${prefix}-card-${idx + 1}`;
        slotEl.classList.add("v10-card", "sp-v10-chamber");
        slotEl.setAttribute("data-slot-id", cid);
        regRef(refs, cid, slotEl);
        if (c.tag || c.meta) {
          slotEl.appendChild(htmlEl("div", { class: `sp-v10-chamber-ribbon ${toneSuffix(c.tone || "accent")}` }, [
            regRef(refs, `${cid}_tag`, htmlEl("span", {}, c.tag || "")),
            c.meta ? regRef(refs, `${cid}_meta`, htmlEl("span", { style: "font-size:16px;" }, c.meta)) : null,
          ]));
        }
        const inner = htmlEl("div", { class: "sp-v10-chamber-inner" });
        const pairRow = htmlEl("div", { style: "display:flex;align-items:center;justify-content:center;gap:7px;flex-wrap:nowrap;" });
        if (c.bad || c.bad_diff) {
          const badTile = regRef(refs, `${cid}_bad`, htmlEl("span", { class: "v10-tile is-danger" }));
          appendCharDiff(htmlEl, badTile, c.bad_diff, c.bad);
          pairRow.appendChild(badTile);
        }
        if ((c.bad || c.bad_diff) && (c.good || c.good_diff)) pairRow.appendChild(htmlEl("span", { style: "font-size:20px;font-weight:800;color:var(--v-muted);" }, c.arrow || "→"));
        if (c.good || c.good_diff) {
          const goodTile = regRef(refs, `${cid}_good`, htmlEl("span", { class: "v10-tile is-correct" }));
          appendCharDiff(htmlEl, goodTile, c.good_diff, c.good);
          pairRow.appendChild(goodTile);
        }
        inner.appendChild(pairRow);
        if (c.rule) {
          const ruleEl = regRef(refs, `${cid}_rule`, htmlEl("div", { class: `sp-v10-chamber-rule ${c.tone === "danger" ? "is-danger" : "is-correct"}` }, c.rule));
          refs[`${cid}-rule`] = ruleEl;
          inner.appendChild(ruleEl);
        }
        slotEl.appendChild(inner);
      });
    }

    if (params.mission_text || (Array.isArray(params.teasers) && params.teasers.length > 0)) {
      const foot = regRef(refs, `${prefix}-foot`, htmlEl("div", { class: "v10-card sp-v10-hook-foot" }));
      const tRow = htmlEl("div", { class: "sp-v10-teaser-row" });
      (params.teasers || []).forEach((t, ti) => {
        const isObj = t && typeof t === "object";
        tRow.appendChild(regRef(refs, (isObj && t.id) || `${prefix}-teaser-${ti + 1}`, htmlEl("span", { class: `sp-v10-mini-chip ${isObj && t.tone === "correct" ? "is-correct" : ""}`.trim() }, isObj ? t.label || t.text || "" : String(t))));
      });
      foot.append(regRef(refs, `${prefix}-mission`, htmlEl("div", { class: "sp-v10-hook-mission" }, params.mission_text || "")), tRow);
      body.appendChild(foot);
    }

    if (mountEl) mountEl.appendChild(body);
    return { root: body, svg, chamber, cardGrid };
  }

  /**
   * 2. proofread_surgery_rail(ctx, params)
   * Top lens rail + sentence defect slots + bottom multi-pane inspector card.
   */
  function proofread_surgery_rail(ctx, paramsArg) {
    const { svgEl, htmlEl } = getWK();
    const { params, refs, mountEl } = resolveCtx(ctx, paramsArg);
    const reuseWrap = Boolean(mountEl && mountEl.classList?.contains("sp-v10-surg-wrap"));
    const wrap = reuseWrap ? mountEl : htmlEl("div", { class: "sp-v10-surg-wrap" });

    const railSvg = svgEl("svg", { viewBox: "0 0 1180 70", "aria-hidden": "true" });
    railSvg.appendChild(svgEl("line", { "data-part": "rail-track", x1: 24, y1: 58, x2: 1156, y2: 58, stroke: "var(--v-border)", "stroke-width": 2.5, "stroke-dasharray": "6 5" }));
    const lensGrp = regRef(refs, params.lens_id || "surgical-lens", svgEl("g", { "data-part": "surgical-lens" }));
    lensGrp.append(svgEl("circle", { cx: 28, cy: 26, r: 19, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 3.5 }), svgEl("path", { d: "M19 19 A11 11 0 0 1 32 16", fill: "none", stroke: "var(--v-surface)", "stroke-width": 2.5, "stroke-linecap": "round" }), svgEl("line", { x1: 42, y1: 40, x2: 58, y2: 55, stroke: "var(--v-accent)", "stroke-width": 5, "stroke-linecap": "round" }), svgEl("path", { "data-part": "surgical-nib", d: "M55 52 L64 58 L52 60 Z", fill: "var(--v-correct)" }));
    const rLbl = String(params.rail_label || "");
    if (rLbl) {
      const pw = Math.max(152, Math.min(310, rLbl.length * 10.5 + 46));
      lensGrp.append(svgEl("rect", { x: 68, y: 11, width: pw, height: 34, rx: 17, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 2 }), svgEl("text", { x: 68 + pw / 2, y: 34, "text-anchor": "middle", "font-size": 16, "font-weight": 800, fill: "var(--v-accent)" }, rLbl));
    }
    gSet(lensGrp, { x: params.lens_start_x ?? 60, autoAlpha: params.lens_visible ? 1 : 0 });
    railSvg.appendChild(lensGrp);
    const railBox = htmlEl("div", { class: "sp-v10-surg-rail" }, railSvg);
    const surgPropId = params.svg_prop || params.prop_id;
    const hasSurgProp = Boolean(surgPropId && window.SkolAceV10SvgRegistry?.hasProp?.(surgPropId));
    if (hasSurgProp) {
      const railRow = htmlEl("div", { class: "sp-v10-surg-rail-row" }, railBox);
      const propBox = htmlEl("div", { class: "sp-v10-surg-prop" });
      tryMountSvgProp(propBox, params, refs, params.id || "surg");
      railRow.appendChild(propBox);
      wrap.appendChild(railRow);
    } else {
      wrap.appendChild(railBox);
    }

    const sentBox = regRef(refs, params.sentence_id || "surg-sentence", htmlEl("div", { class: "v10-card sp-v10-surg-sentence" }));
    const tokens = Array.isArray(params.tokens) ? params.tokens : [];
    const surgeryTokens = [];
    const surgeryTokenMap = {};
    tokens.forEach((tk, idx) => {
      const dId = tk.defectId || tk.defect_id;
      if (dId) {
        const slotId = `surg-${dId}`;
        const slot = regRef(refs, slotId, htmlEl("span", { class: "sp-v10-surg-slot", id: slotId, "data-slot-id": slotId, "data-defect-id": dId }));
        const bad = regRef(refs, `${slotId}-bad`, htmlEl("span", { class: "sp-v10-surg-bad" }));
        if (tk.bad_diff) appendCharDiff(htmlEl, bad, tk.bad_diff, tk.text);
        else bad.textContent = String(tk.text || "");
        const strike = regRef(refs, `${slotId}-strike`, htmlEl("span", { class: "sp-v10-surg-strike" }));
        bad.appendChild(strike);
        const good = regRef(refs, `${slotId}-good`, htmlEl("span", { class: "sp-v10-surg-good" }));
        if (tk.good_diff) appendCharDiff(htmlEl, good, tk.good_diff, tk.good);
        else good.textContent = String(tk.good || "");
        const oldChar = bad.querySelector(".sp-v10-char-old");
        const newChar = good.querySelector(".sp-v10-char-new");
        if (oldChar) regRef(refs, `${slotId}-old`, oldChar);
        if (newChar) regRef(refs, `${slotId}-new`, newChar);
        gSet(strike, { scaleX: 0 });
        gSet(good, { autoAlpha: 0, maxWidth: 0, paddingLeft: 0, paddingRight: 0, borderWidth: 0 });
        slot.append(bad, good);
        sentBox.appendChild(slot);
        slot._defectParts = { slot, bad, strike, good, oldChar, newChar };
        refs[`defect_${dId}`] = { slot, bad, strike, good, oldChar, newChar };
        surgeryTokens.push(slot);
        surgeryTokenMap[slotId] = slot;
      } else {
        const wWrap = htmlEl("span", { class: "sp-ink-word", "data-word-token": String(tk.text || "") }, [
          htmlEl("span", { class: "sp-ink-glyphs" }, String(tk.text || "")),
          htmlEl("span", { class: "sp-ink-nib", "aria-hidden": "true" }),
        ]);
        sentBox.appendChild(wWrap);
        const wId = tk.id || `surg-w-${idx + 1}`;
        regRef(refs, wId, wWrap);
        surgeryTokenMap[wId] = wWrap;
        if (tk.partner_for || tk.isPartner) regRef(refs, `surg-${tk.partner_for || tk.isPartner}-partner`, wWrap);
        surgeryTokens.push(wWrap);
      }
      if (idx < tokens.length - 1 && tk.noSpace !== true) sentBox.appendChild(document.createTextNode(" "));
    });
    refs.surgeryTokens = surgeryTokens;
    refs.surgeryTokenMap = surgeryTokenMap;
    wrap.appendChild(sentBox);

    const insp = regRef(refs, params.inspector_id || "surg-inspector", htmlEl("div", { class: "v10-card sp-v10-inspector" }));
    const panes = [...(Array.isArray(params.inspector_panes) ? params.inspector_panes : [])];
    if (params.clean_pane && typeof params.clean_pane === "object") panes.push(params.clean_pane);
    panes.forEach((p, idx) => {
      const pid = p.id || `insp-p${idx + 1}`;
      const paneEl = regRef(refs, pid, htmlEl("div", { id: pid, class: "sp-v10-insp-pane" }));
      const left = regRef(refs, `${pid}-tiles`, htmlEl("div", { style: "display:flex;align-items:center;gap:10px;flex-wrap:wrap;" }));
      (p.tiles || []).forEach((t) => {
        const isObj = t && typeof t === "object";
        const kind = isObj ? t.kind || "normal" : "normal";
        const txt = isObj ? t.text || "" : String(t || "");
        if (kind === "arrow") left.appendChild(htmlEl("span", { style: "font-weight:800;font-size:22px;color:var(--v-muted);" }, txt));
        else {
          const tCls = kind === "affix" ? "is-affix" : kind === "danger" || kind === "strike" ? "is-danger" : kind === "correct" ? "is-correct" : "";
          left.appendChild(htmlEl("span", { class: `v10-tile ${tCls}`.trim(), ...(kind === "strike" ? { style: "text-decoration:line-through;" } : {}) }, txt));
        }
      });
      const pillTone = p.tone === "correct" ? "is-correct" : p.tone === "danger" ? "is-danger" : "";
      const rulePill = regRef(refs, `${pid}-rule`, htmlEl("span", { class: `sp-v10-pill ${pillTone}`.trim(), style: "font-size:17px;padding:7px 16px;" }, p.rule_pill || ""));
      paneEl.append(left, rulePill);
      const initShow = idx === 0 && params.show_first_pane === true;
      gSet(paneEl, { autoAlpha: initShow ? 1 : 0, x: 0 });
      insp.appendChild(paneEl);
    });
    wrap.appendChild(insp);

    if (mountEl && !reuseWrap) mountEl.appendChild(wrap);
    return { root: wrap, railSvg, lensGrp, sentBox, insp, surgeryTokens };
  }

  function buildContrastArtSvg(svgEl, pair, refs, paneId) {
    const svg = svgEl("svg", { viewBox: "0 0 300 340", "aria-hidden": "true" });
    const kind = pair.art_kind || "cross-vs-check";
    const wrongG = regRef(refs, `${paneId}-art-wrong`, svgEl("g", { "data-part": "contrast-wrong" }));
    wrongG.appendChild(svgEl("circle", { cx: 150, cy: 82, r: 66, fill: "var(--v-danger-bg)", "fill-opacity": "0.55" }));
    if (kind === "ear-vs-eye") {
      wrongG.append(svgEl("path", { d: "M138 40 C106 40 98 80 116 104 C126 117 124 136 144 136 C160 136 164 120 158 108", fill: "none", stroke: "var(--v-danger)", "stroke-width": 4, "stroke-linecap": "round" }), svgEl("path", { d: "M172 64 Q186 86 172 108 M188 52 Q208 86 188 120", fill: "none", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linecap": "round" }));
    } else if (kind === "pair-badge") {
      wrongG.append(svgEl("rect", { x: 56, y: 46, width: 188, height: 68, rx: 16, fill: "var(--v-surface)", stroke: "var(--v-danger)", "stroke-width": 3 }), svgEl("path", { d: "M76 58 L224 102 M224 58 L76 102", fill: "none", stroke: "var(--v-danger)", "stroke-width": 4.2, "stroke-linecap": "round", opacity: "0.7" }));
    } else {
      wrongG.append(svgEl("rect", { x: 86, y: 34, width: 128, height: 96, rx: 20, fill: "var(--v-surface)", stroke: "var(--v-danger)", "stroke-width": 3 }), svgEl("path", { d: "M122 54 L178 110 M178 54 L122 110", fill: "none", stroke: "var(--v-danger)", "stroke-width": 5.5, "stroke-linecap": "round" }));
    }
    wrongG.appendChild(svgEl("text", { x: 150, y: 156, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-danger)" }, pair.art_bad_caption || pair.wrong_label || ""));
    const conn = regRef(refs, `${paneId}-art-connector`, svgEl("path", { "data-part": "contrast-connector", d: "M150 166 V196 M140 186 L150 198 L160 186", fill: "none", stroke: "var(--v-accent)", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round" }));
    const rightG = regRef(refs, `${paneId}-art-right`, svgEl("g", { "data-part": "contrast-right" }));
    rightG.append(svgEl("rect", { x: 22, y: 208, width: 256, height: 112, rx: 18, fill: "var(--v-correct)", opacity: "0.2" }), svgEl("rect", { x: 22, y: 203, width: 256, height: 112, rx: 18, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.8 }));
    if (kind === "ear-vs-eye") {
      rightG.append(svgEl("path", { d: "M58 248 Q104 214 150 248 Q104 282 58 248 Z", fill: "var(--v-surface)", stroke: "var(--v-correct)", "stroke-width": 3 }), svgEl("circle", { cx: 104, cy: 248, r: 12, fill: "var(--v-correct)" }), svgEl("circle", { cx: 202, cy: 244, r: 22, fill: "var(--v-surface)", stroke: "var(--v-correct)", "stroke-width": 3 }), svgEl("line", { x1: 218, y1: 260, x2: 234, y2: 274, stroke: "var(--v-correct)", "stroke-width": 4.5, "stroke-linecap": "round" }));
    } else {
      rightG.append(svgEl("circle", { cx: 92, cy: 246, r: 22, fill: "var(--v-surface)", stroke: "var(--v-correct)", "stroke-width": 3 }), svgEl("path", { d: "M81 246 L90 255 L105 236", fill: "none", stroke: "var(--v-correct)", "stroke-width": 4, "stroke-linecap": "round", "stroke-linejoin": "round" }), svgEl("path", { d: "M138 246 H226 M214 235 L228 246 L214 257", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round" }));
    }
    rightG.appendChild(svgEl("text", { x: 150, y: 298, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-correct)" }, pair.art_good_caption || pair.right_label || ""));
    svg.append(wrongG, conn, rightG);
    return svg;
  }

  /**
   * 3. contrast_radar_duotone(ctx, params)
   * Vertical wrong-vs-right cards with duotone left artwork + optional 2-6 rule summary strip.
   */
  function contrast_radar_duotone(ctx, paramsArg) {
    const { svgEl, htmlEl, reserveGrid } = getWK();
    const { params, refs, mountEl } = resolveCtx(ctx, paramsArg);
    const reuseStage = Boolean(mountEl && mountEl.classList?.contains("sp-v10-trap-stage"));
    const stage = regRef(refs, params.id || "contrast-stage", reuseStage ? mountEl : htmlEl("div", { class: "sp-v10-trap-stage" }));
    const pairs = Array.isArray(params.pairs) && params.pairs.length > 0 ? params.pairs : [{
      id: params.pane_id || "trap-pane-1", art_kind: params.art_kind, wrong_badge: params.wrong_badge,
      right_badge: params.right_badge, wrong_sentence: params.wrong_sentence, right_sentence: params.right_sentence,
      wrong_pills: params.wrong_pills, right_pills: params.right_pills,
      art_bad_caption: params.art_bad_caption || params.wrong_label, art_good_caption: params.art_good_caption || params.right_label,
    }];

    pairs.forEach((p, i) => {
      const paneId = p.id || `trap-pane-${i + 1}`;
      const pane = regRef(refs, paneId, htmlEl("div", { id: paneId, class: "sp-v10-trap-pane" }));
      if (i > 0) gSet(pane, { autoAlpha: 0, x: 24 });
      const rows = reserveGrid(pane, [
        { id: p.wrong_slot_id || `trap${i + 1}-wrong`, className: "v10-card sp-v10-trap-card is-wrong" },
        { id: p.right_slot_id || `trap${i + 1}-right`, className: "v10-card sp-v10-trap-card is-right" },
      ], { className: "sp-v10-trap-rows" });
      if (params.slots_initially_hidden !== true) gSet(rows.slots, { autoAlpha: 1, y: 0 });
      const artCard = htmlEl("div", { class: "v10-card sp-v10-trap-art" });
      const propSpec = (p.svg_prop || p.prop_id) ? p : (i === 0 && (params.svg_prop || params.prop_id) ? params : null);
      if (!tryMountSvgProp(artCard, propSpec, refs, paneId)) {
        artCard.appendChild(buildContrastArtSvg(svgEl, p, refs, paneId));
      }
      pane.insertBefore(artCard, pane.firstChild);
      rows.slots.forEach((sl, si) => { const sid = sl.id || `${paneId}-row-${si}`; sl.setAttribute("data-slot-id", sid); regRef(refs, sid, sl); });
      const fillCard = (slotEl, badgeTxt, sentTxt, sentId, pills, isRight) => {
        const cls = isRight ? "is-correct" : "is-danger";
        const pWrap = htmlEl("div", { style: "display:flex;gap:8px;flex-wrap:wrap;" });
        (pills || []).forEach((pl, pi) => {
          const isObj = pl && typeof pl === "object";
          pWrap.appendChild(regRef(refs, (isObj && pl.id) || `${sentId}-pill-${pi + 1}`, htmlEl("span", { class: `sp-v10-pill ${cls}`, style: "font-size:15px;" }, isObj ? pl.text || "" : String(pl))));
        });
        const badgeEl = regRef(refs, `${sentId}-badge`, htmlEl("span", { class: `sp-v10-pill ${cls}`, style: "align-self:flex-start;" }, badgeTxt || ""));
        refs[`${paneId}-${isRight ? "right" : "wrong"}-badge`] = badgeEl;
        slotEl.append(badgeEl, regRef(refs, sentId, htmlEl("div", { id: sentId, class: "sp-v10-trap-sent" }, sentTxt || "")), pWrap);
      };
      fillCard(rows.slots[0], p.wrong_badge, p.wrong_sentence, p.wrong_sent_id || (i === 0 ? "p1WSent" : `${paneId}-wsent`), p.wrong_pills, false);
      fillCard(rows.slots[1], p.right_badge, p.right_sentence, p.right_sent_id || (i === 0 ? "p1RSent" : `${paneId}-rsent`), p.right_pills, true);
      stage.appendChild(pane);
    });

    const summary = Array.isArray(params.rule_summary) ? params.rule_summary.slice(0, 6) : [];
    if (summary.length > 0) {
      const sWrap = regRef(refs, params.summary_id || "contrast-summary", htmlEl("div", { class: "sp-v10-trik-wrap" }));
      if (!params.show_summary_initially) gSet(sWrap, { autoAlpha: 0, y: 14 });
      const cols = summary.length <= 3 ? summary.length : summary.length === 4 ? 2 : 3;
      const sGrid = reserveGrid(sWrap, summary.map((item, idx) => ({ id: item.id || `rule-sum-${idx + 1}`, className: "v10-card sp-v10-trik-card" })), { className: "sp-v10-trik-grid", columns: `repeat(${cols}, minmax(0, 1fr))` });
      if (params.slots_initially_hidden !== true) gSet(sGrid.slots, { autoAlpha: 1, y: 0 });
      summary.forEach((item, idx) => {
        const sl = sGrid.slots[idx];
        const sid = item.id || `rule-sum-${idx + 1}`;
        sl.setAttribute("data-slot-id", sid);
        regRef(refs, sid, sl);
        const tone = item.tone === "correct" ? "var(--v-correct)" : "var(--v-accent)";
        const toneBg = item.tone === "correct" ? "var(--v-correct-bg)" : "var(--v-accent-soft)";
        const iSvg = svgEl("svg", { viewBox: "0 0 140 72", width: "132", height: "68", "aria-hidden": "true" }, null);
        iSvg.append(
          svgEl("rect", { x: 8, y: 8, width: 124, height: 56, rx: 14, fill: toneBg, stroke: tone, "stroke-width": 2 }),
          regRef(refs, `${sid}-icon-stroke`, svgEl("path", { "data-part": `summary-icon-${idx + 1}`, d: item.tone === "correct" ? "M38 36 L60 50 L102 22" : "M32 36 H108 M92 24 L108 36 L92 48", fill: "none", stroke: tone, "stroke-width": 4, "stroke-linecap": "round", "stroke-linejoin": "round" }))
        );
        sl.append(
          regRef(refs, `${sid}-tag`, htmlEl("span", { class: `sp-v10-pill ${toneSuffix(item.tone || "accent")}` }, item.tag || "")),
          iSvg,
          regRef(refs, `${sid}-title`, htmlEl("div", { style: "font-size:21px;font-weight:800;color:var(--v-ink);line-height:1.25;" }, item.title || "")),
          regRef(refs, `${sid}-sub`, htmlEl("div", { style: "font-size:16px;font-weight:600;color:var(--v-muted);line-height:1.3;" }, item.sub || ""))
        );
      });
      stage.appendChild(sWrap);
    }

    if (mountEl && !reuseStage) mountEl.appendChild(stage);
    return { root: stage };
  }

  window.SkolAceV10Actors.ear_vs_eye_duotone = ear_vs_eye_duotone;
  window.SkolAceV10Actors.proofread_surgery_rail = proofread_surgery_rail;
  window.SkolAceV10Actors.contrast_radar_duotone = contrast_radar_duotone;
})();

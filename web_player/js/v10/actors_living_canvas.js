/**
 * SkolAce V10 Living Canvas Primitives (actors_living_canvas.js)
 * 8 editorial, write-as-spoken, active-highlight + sibling-dimming primitives:
 *   1. live_hook_board       2. pillar_overview_board
 *   3. concept_deep_dive     4. sentence_surgery_board
 *   5. contrast_duel_board   6. strategy_steps_board
 *   7. quiz_live_board       8. anchor_recap_board
 * Constraints: 100% var(--v-*) tokens, 0 hardcoded hex, 0 episode literals.
 */
(function () {
  "use strict";

  window.SkolAceV10Actors = window.SkolAceV10Actors || {};

  function getWK() {
    const WK = window.SkolAceWritingKit;
    if (!WK) throw new Error("SkolAceWritingKit is required for Living Canvas actors.");
    return WK;
  }

  function gSet(target, vars) {
    if (typeof gsap !== "undefined" && target) gsap.set(target, vars);
  }

  function resolveCtx(ctx, paramsArg, fallbackId) {
    const c = ctx || {};
    const params = paramsArg || c.params || (c.actor && c.actor.params) || {};
    const id = String(params.id || c.actorId || c.stageId || fallbackId || "lc");
    return {
      ctx: c,
      id,
      params,
      refs: c.refsById || (c.refsById = {}),
      mountEl: c.container || c.stageBody || c.stageEl || null,
      initHidden: params.init_hidden !== false,
    };
  }

  function regRef(refs, id, el) {
    if (!id || !el) return el;
    refs[id] = el;
    if (typeof Element !== "undefined" && el instanceof Element) {
      if (!el.id) el.id = id;
      if (!el.getAttribute("data-cue-id")) el.setAttribute("data-cue-id", id);
    }
    return el;
  }

  function markWriteReady(el, initHidden) {
    if (!el) return el;
    el.classList.add("sp-v10-write-ready");
    if (initHidden) {
      el.setAttribute("data-init-hidden", "1");
      gSet(el, { autoAlpha: 0 });
    }
    return el;
  }

  function markRevealNode(el, initHidden, yOffset = 8) {
    if (!el) return el;
    if (initHidden) {
      el.setAttribute("data-init-hidden", "1");
      gSet(el, { autoAlpha: 0, y: yOffset });
    }
    return el;
  }

  function toneCls(tone) {
    if (tone === "correct" || tone === "right") return "is-correct";
    if (tone === "danger" || tone === "wrong") return "is-danger";
    if (tone === "neutral") return "is-neutral";
    return "is-accent";
  }

  function pickAndMountSvg(containerEl, spec, refs, actorId, role, ctxObj) {
    const Reg = window.SkolAceV10SvgRegistry;
    if (!Reg || !containerEl) return null;
    let propId = spec.svg_prop || spec.prop_id || "";
    if (!propId || (typeof Reg.hasProp === "function" && !Reg.hasProp(propId))) {
      if (typeof Reg.pickVariant === "function") {
        const picked = Reg.pickVariant({
          episodeId: ctxObj?.sceneData?.episode_id || actorId,
          role: role || "hook",
          tags: Array.isArray(spec.tags) ? spec.tags : [],
        });
        propId = picked ? picked.id : "";
      }
    }
    if (!propId) return null;
    const propParams = {
      ...(spec.prop_params && typeof spec.prop_params === "object" ? spec.prop_params : {}),
      ...(spec.prop_variant ? { variant: spec.prop_variant, prop_variant: spec.prop_variant } : {}),
      ...(spec.badge_tone || spec.tone ? { tone: spec.badge_tone || spec.tone } : {}),
      compact: true,
    };
    return Reg.mountPropInto(containerEl, propId, propParams, refs, actorId);
  }

  function normalizeQuizRowStatus(rawStatus) {
    const s = String(rawStatus || "").trim().toLowerCase();
    if (s === "correct" || s === "right" || s === "true" || s.startsWith("✓")) {
      return { icon: "✓", toneClass: "is-correct" };
    }
    if (s === "wrong" || s === "danger" || s === "false" || s.startsWith("✕") || s === "×") {
      return { icon: "✕", toneClass: "is-danger" };
    }
    return { icon: "•", toneClass: "is-neutral" };
  }

  function buildHeaderBlock(htmlEl, id, params, refs, ctxObj, opts = {}) {
    const initH = params.init_hidden !== false;
    const header = htmlEl("div", { class: `sp-v10-lc-header ${opts.compact ? "is-compact" : ""}`.trim() });
    const left = htmlEl("div", { class: "sp-v10-head-copy sp-v10-lc-header-copy" });
    const topMeta = htmlEl("div", { class: "sp-v10-lc-meta-row" });

    const kickerText = params.kicker || params.badge || ctxObj?.stage?.badge || "";
    if (kickerText || opts.showBadge) {
      const kId = opts.badgeKey ? `${id}-${opts.badgeKey}` : `${id}-kicker`;
      const pill = markWriteReady(
        regRef(refs, kId, htmlEl("span", { class: `sp-v10-pill sp-v10-text-leaf ${toneCls(params.badge_tone || params.tone)}`.trim() }, kickerText)),
        initH
      );
      if (opts.alsoRegisterKicker && kId !== `${id}-kicker`) refs[`${id}-kicker`] = pill;
      if (opts.alsoRegisterBadge && kId !== `${id}-badge`) refs[`${id}-badge`] = pill;
      topMeta.appendChild(pill);
    }
    if (topMeta.childNodes.length > 0) left.appendChild(topMeta);

    const titleText = params.title ?? ctxObj?.stage?.title ?? "";
    const titleEl = markWriteReady(regRef(refs, `${id}-title`, htmlEl("h2", { class: "sp-v10-lc-title sp-v10-text-leaf" }, titleText)), initH);
    if (ctxObj?.stageId && !refs[`${ctxObj.stageId}:title`]) refs[`${ctxObj.stageId}:title`] = titleEl;
    if (ctxObj?.stage?.title_id && !refs[ctxObj.stage.title_id]) refs[ctxObj.stage.title_id] = titleEl;
    left.appendChild(titleEl);

    if (params.instruction) {
      const inst = markWriteReady(regRef(refs, `${id}-instruction`, htmlEl("div", { class: "sp-v10-lc-instruction sp-v10-text-leaf" }, params.instruction)), initH);
      left.appendChild(inst);
    }

    if (params.subtitle) {
      const subEl = markWriteReady(regRef(refs, `${id}-subtitle`, htmlEl("div", { class: "sp-v10-lc-subtitle sp-v10-text-leaf" }, params.subtitle)), initH);
      left.appendChild(subEl);
    }
    header.appendChild(left);

    if (opts.svgInHeader) {
      const svgSlot = htmlEl("div", { class: `v10-card sp-v10-lc-svg-badge ${opts.svgClass || ""}`.trim() });
      pickAndMountSvg(svgSlot, params, refs, id, opts.svgRole || "editorial", ctxObj);
      header.appendChild(svgSlot);
    }
    return header;
  }

  function buildPairMarkup(htmlEl, rowId, item, refs, initH, roleMode = "card") {
    const wrongTxt = item.wrong ?? item.bad ?? "";
    const rightTxt = item.right ?? item.good ?? "";
    const noteTxt = item.note ?? item.reason ?? "";
    const wrongEl = markWriteReady(
      regRef(refs, `${rowId}-wrong`, htmlEl("span", { class: "v10-tile is-danger sp-v10-lc-pair-wrong", "data-role": "wrong" }, [
        htmlEl("span", { class: "sp-v10-word-txt sp-v10-text-leaf" }, wrongTxt),
        regRef(refs, `${rowId}-strike`, htmlEl("span", { class: "sp-v10-word-strike" })),
      ])),
      initH
    );
    const strikeEl = refs[`${rowId}-strike`];
    gSet(strikeEl, { scaleX: 0 });

    const arrowEl = regRef(refs, `${rowId}-arrow`, htmlEl("span", { class: "sp-v10-pair-arrow", "data-role": "arrow" }, item.arrow || "→"));
    if (initH) gSet(arrowEl, { autoAlpha: 0, scaleX: 0 });

    const rightEl = markWriteReady(
      regRef(refs, `${rowId}-right`, htmlEl("span", { class: "v10-tile is-correct sp-v10-lc-pair-right", "data-role": "right" }, [
        htmlEl("span", { class: "sp-v10-word-txt sp-v10-text-leaf" }, rightTxt),
      ])),
      initH
    );
    rightEl.setAttribute("data-pair-right", "1");

    const noteKey = roleMode === "ex" ? `${rowId}-reason` : `${rowId}-note`;
    const noteEl = markWriteReady(
      regRef(refs, noteKey, htmlEl("div", { class: "sp-v10-lc-pair-note sp-v10-text-leaf", "data-role": "reason" }, noteTxt)),
      initH
    );
    return { wrongEl, arrowEl, rightEl, noteEl };
  }

  function appendSentenceWithKeys(htmlEl, container, sentence, keys, keyPrefix, refs, tone) {
    const text = String(sentence || "");
    const keyList = Array.isArray(keys) ? keys.filter(Boolean) : keys ? [String(keys)] : [];
    if (keyList.length === 0 || !text) {
      container.textContent = text;
      return;
    }
    const lower = text.toLowerCase();
    const ranges = [];
    keyList.forEach((k, idx) => {
      const kStr = String(k);
      const pos = lower.indexOf(kStr.toLowerCase());
      if (pos >= 0) ranges.push({ start: pos, end: pos + kStr.length, id: `${keyPrefix}-${idx + 1}` });
    });
    ranges.sort((a, b) => a.start - b.start);
    let cursor = 0;
    ranges.forEach((r) => {
      if (r.start < cursor) return;
      if (r.start > cursor) container.appendChild(document.createTextNode(text.slice(cursor, r.start)));
      const span = regRef(refs, r.id, htmlEl("span", { class: `sp-v10-duel-key ${toneCls(tone)}`.trim() }, text.slice(r.start, r.end)));
      container.appendChild(span);
      cursor = r.end;
    });
    if (cursor < text.length) container.appendChild(document.createTextNode(text.slice(cursor)));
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
    } else {
      wrap.textContent = String(fallbackText || "");
    }
    parent.appendChild(wrap);
    return wrap;
  }

  /** 1. live_hook_board — Pembuka / Hook Pemicu (~80% typography cards, ~20% compact SVG) */
  function live_hook_board(ctx, paramsArg) {
    const { htmlEl } = getWK();
    const { ctx: c, id, params, refs, mountEl, initHidden } = resolveCtx(ctx, paramsArg, "hook");
    const root = regRef(refs, id, htmlEl("div", { class: "sp-v10-lc-shell sp-v10-lc-hook" }));
    root.appendChild(buildHeaderBlock(htmlEl, id, params, refs, c, { showBadge: true, badgeKey: "badge", alsoRegisterKicker: true }));

    const bodyRow = htmlEl("div", { class: "sp-v10-lc-split-main" });
    const listCol = htmlEl("div", { class: "sp-v10-lc-list", "data-focus-group": `${id}-cards` });
    const cards = (Array.isArray(params.cards) ? params.cards : []).slice(0, 5);
    cards.forEach((card, idx) => {
      const cid = card.id || `${id}-card-${idx + 1}`;
      const row = markRevealNode(regRef(refs, cid, htmlEl("div", { class: "v10-card sp-v10-lc-card sp-v10-reveal-row sp-v10-focusable" })), initHidden);
      if (card.tag) {
        row.appendChild(markWriteReady(regRef(refs, `${cid}-tag`, htmlEl("span", { class: `sp-v10-pill sp-v10-text-leaf ${toneCls(card.tone)}`.trim() }, card.tag)), initHidden));
      }
      const pair = buildPairMarkup(htmlEl, cid, card, refs, initHidden, "card");
      const pairGroup = htmlEl("div", { class: "sp-v10-lc-pair-group" }, [pair.wrongEl, pair.arrowEl, pair.rightEl]);
      row.append(pairGroup, pair.noteEl);
      listCol.appendChild(row);
    });

    const aside = htmlEl("div", { class: "v10-card sp-v10-lc-svg-aside" });
    pickAndMountSvg(aside, params, refs, id, "hook", c);
    bodyRow.append(listCol, aside);
    root.appendChild(bodyRow);

    if (params.takeaway) {
      root.appendChild(markWriteReady(regRef(refs, `${id}-takeaway`, htmlEl("div", { class: "v10-card sp-v10-lc-takeaway sp-v10-text-leaf" }, params.takeaway)), initHidden));
    }
    if (mountEl) mountEl.appendChild(root);
    return { root };
  }

  /** 2. pillar_overview_board — Peta 2–6 Pilar Konsep */
  function pillar_overview_board(ctx, paramsArg) {
    const { htmlEl } = getWK();
    const { ctx: c, id, params, refs, mountEl, initHidden } = resolveCtx(ctx, paramsArg, "pillars");
    const root = regRef(refs, id, htmlEl("div", { class: "sp-v10-lc-shell sp-v10-lc-pillars" }));
    root.appendChild(buildHeaderBlock(htmlEl, id, params, refs, c, { compact: true, svgInHeader: true, svgRole: "pillars" }));

    const list = (Array.isArray(params.pillars) ? params.pillars : Array.isArray(params.slots) ? params.slots : params.cards || []).slice(0, 6);
    const grid = htmlEl("div", {
      class: "sp-v10-lc-grid",
      "data-slot-count": String(Math.max(1, list.length)),
      "data-focus-group": `${id}-slots`,
    });
    list.forEach((p, idx) => {
      const sid = p.id || `${id}-slot-${idx + 1}`;
      const card = markRevealNode(regRef(refs, sid, htmlEl("div", { class: "v10-card sp-v10-lc-pillar sp-v10-reveal-row sp-v10-focusable" })), initHidden);
      const top = htmlEl("div", { class: "sp-v10-lc-pillar-head" });
      if (p.badge) {
        top.appendChild(markWriteReady(regRef(refs, `${sid}-badge`, htmlEl("span", { class: `sp-v10-pill sp-v10-text-leaf ${toneCls(p.tone)}`.trim() }, p.badge)), initHidden));
      }
      top.appendChild(markWriteReady(regRef(refs, `${sid}-title`, htmlEl("div", { class: "sp-v10-lc-pillar-title sp-v10-text-leaf" }, p.title || "")), initHidden));
      const ruleEl = markWriteReady(regRef(refs, `${sid}-rule`, htmlEl("div", { class: "sp-v10-lc-pillar-rule sp-v10-text-leaf" }, p.rule || "")), initHidden);
      const exEl = markWriteReady(regRef(refs, `${sid}-example`, htmlEl("div", { class: "sp-v10-lc-pillar-ex sp-v10-text-leaf" }, p.example || "")), initHidden);
      card.append(top, ruleEl, exEl);
      grid.appendChild(card);
    });
    root.appendChild(grid);

    if (params.takeaway || params.foot) {
      const txt = typeof params.foot === "object" ? params.foot.text || params.foot.left || "" : (params.takeaway || params.foot || "");
      root.appendChild(markWriteReady(regRef(refs, `${id}-takeaway`, htmlEl("div", { class: "v10-card sp-v10-lc-takeaway sp-v10-text-leaf" }, txt)), initHidden));
    }
    if (mountEl) mountEl.appendChild(root);
    return { root };
  }

  /** 3. concept_deep_dive — Kanvas Inti Pembahasan Detail & Contoh (repeatable) */
  function concept_deep_dive(ctx, paramsArg) {
    const { htmlEl } = getWK();
    const { ctx: c, id, params, refs, mountEl, initHidden } = resolveCtx(ctx, paramsArg, "concept");
    const root = regRef(refs, id, htmlEl("div", { class: "sp-v10-lc-shell sp-v10-lc-deep" }));
    root.appendChild(buildHeaderBlock(htmlEl, id, params, refs, c, { showBadge: true, compact: true, svgInHeader: true, svgRole: "pillars" }));

    const ruleBox = markRevealNode(
      regRef(refs, `${id}-rule`, htmlEl("div", { class: "v10-card sp-v10-lc-rule-box sp-v10-text-leaf" }, params.rule || "")),
      initHidden,
      6
    );
    markWriteReady(ruleBox, initHidden);
    root.appendChild(ruleBox);

    const exList = htmlEl("div", { class: "sp-v10-lc-list sp-v10-lc-ex-list", "data-focus-group": `${id}-examples` });
    const examples = (Array.isArray(params.examples) ? params.examples : []).slice(0, 5);
    examples.forEach((ex, idx) => {
      const eid = ex.id || `${id}-ex-${idx + 1}`;
      const mode = ex.mode || ((ex.text || ex.sentence) && !ex.wrong && !ex.right ? "sentence" : "pair");
      const row = markRevealNode(regRef(refs, eid, htmlEl("div", { class: `v10-card sp-v10-lc-ex-row is-mode-${mode} sp-v10-reveal-row sp-v10-focusable` })), initHidden);
      if (mode === "sentence") {
        const sentEl = markWriteReady(regRef(refs, `${eid}-text`, htmlEl("div", { class: "sp-v10-lc-ex-sent sp-v10-text-leaf" })), initHidden);
        appendSentenceWithKeys(htmlEl, sentEl, ex.text || ex.sentence || "", ex.key || ex.keyword || ex.keys, `${eid}-key`, refs, ex.tone || "accent");
        if (refs[`${eid}-key-1`] && !refs[`${eid}-key`]) refs[`${eid}-key`] = refs[`${eid}-key-1`];
        const reasonEl = markWriteReady(regRef(refs, `${eid}-reason`, htmlEl("div", { class: "sp-v10-lc-pair-note sp-v10-text-leaf" }, ex.reason || ex.note || "")), initHidden);
        row.append(sentEl, reasonEl);
      } else {
        const pair = buildPairMarkup(htmlEl, eid, ex, refs, initHidden, "ex");
        const pairGroup = htmlEl("div", { class: "sp-v10-lc-pair-group" }, [pair.wrongEl, pair.arrowEl, pair.rightEl]);
        row.append(pairGroup, pair.noteEl);
      }
      exList.appendChild(row);
    });
    root.appendChild(exList);

    if (params.callout) {
      root.appendChild(markWriteReady(regRef(refs, `${id}-callout`, htmlEl("div", { class: "v10-card sp-v10-lc-callout sp-v10-text-leaf" }, params.callout)), initHidden));
    }
    if (mountEl) mountEl.appendChild(root);
    return { root };
  }

  /** 4. sentence_surgery_board — Bedah Kalimat Multi-Cacat */
  function sentence_surgery_board(ctx, paramsArg) {
    const { htmlEl } = getWK();
    const { ctx: c, id, params, refs, mountEl, initHidden } = resolveCtx(ctx, paramsArg, "surg");
    const root = regRef(refs, id, htmlEl("div", { class: "sp-v10-lc-shell sp-v10-lc-surgery" }));
    root.appendChild(buildHeaderBlock(htmlEl, id, params, refs, c, { compact: true, svgInHeader: true, svgRole: "surgery" }));

    const sentBox = markRevealNode(regRef(refs, `${id}-sentence`, htmlEl("div", { class: "v10-card sp-v10-lc-sentence-box" })), initHidden, 6);
    const tokens = Array.isArray(params.tokens) ? params.tokens : [];
    const surgeryTokens = [];
    const defects = [];
    let tokNum = 0;

    tokens.forEach((tk, idx) => {
      const isDefect = Boolean(tk.defect_id || tk.defectId || (tk.wrong && tk.right) || tk.good);
      if (isDefect) {
        tokNum += 1;
        const tid = tk.id || `${id}-tok-${tokNum}`;
        const slot = regRef(refs, tid, htmlEl("span", { class: "sp-v10-surg-slot", "data-slot-id": tid }));
        if (tk.defect_id || tk.defectId) refs[`surg-${tk.defect_id || tk.defectId}`] = slot;
        const bad = regRef(refs, `${tid}-bad`, htmlEl("span", { class: "sp-v10-surg-bad" }));
        if (tk.bad_diff) appendCharDiff(htmlEl, bad, tk.bad_diff, tk.text || tk.wrong);
        else bad.textContent = String(tk.text || tk.wrong || "");
        const strike = regRef(refs, `${tid}-strike`, htmlEl("span", { class: "sp-v10-surg-strike" }));
        bad.appendChild(strike);

        const good = regRef(refs, `${tid}-good`, htmlEl("span", { class: "sp-v10-surg-good" }));
        if (tk.good_diff) appendCharDiff(htmlEl, good, tk.good_diff, tk.good || tk.right);
        else good.textContent = String(tk.good || tk.right || "");

        const oldChar = bad.querySelector(".sp-v10-char-old");
        const newChar = good.querySelector(".sp-v10-char-new");
        if (oldChar) regRef(refs, `${tid}-old`, oldChar);
        if (newChar) regRef(refs, `${tid}-new`, newChar);

        const reasonPill = markWriteReady(regRef(refs, `${tid}-reason`, htmlEl("span", { class: "sp-v10-pill is-correct sp-v10-tok-reason" }, tk.reason || "")), true);
        gSet(strike, { scaleX: 0 });
        gSet(good, { autoAlpha: 0, maxWidth: 0, paddingLeft: 0, paddingRight: 0, borderWidth: 0 });
        slot.append(bad, good, reasonPill);
        slot._defectParts = { slot, bad, strike, good, oldChar, newChar, reason: reasonPill };
        sentBox.appendChild(slot);
        surgeryTokens.push(slot);
        defects.push({ idx: tokNum, wrong: tk.text || tk.wrong || "", right: tk.good || tk.right || "", reason: tk.reason || "" });
      } else {
        const wId = tk.id || `${id}-w-${idx + 1}`;
        const wWrap = regRef(refs, wId, htmlEl("span", { class: "sp-ink-word", "data-word-token": String(tk.text || "") }, [
          htmlEl("span", { class: "sp-ink-glyphs" }, String(tk.text || "")),
          htmlEl("span", { class: "sp-ink-nib", "aria-hidden": "true" }),
        ]));
        sentBox.appendChild(wWrap);
        surgeryTokens.push(wWrap);
      }
      if (idx < tokens.length - 1 && tk.noSpace !== true) sentBox.appendChild(document.createTextNode(" "));
    });
    refs.surgeryTokens = surgeryTokens;
    root.appendChild(sentBox);

    const summaries = Array.isArray(params.summaries) && params.summaries.length > 0 ? params.summaries : defects;
    const sumRow = htmlEl("div", { class: "sp-v10-lc-summary-strip", "data-focus-group": `${id}-summaries` });
    summaries.slice(0, 5).forEach((sm, idx) => {
      const sid = sm.id || `${id}-summary-${idx + 1}`;
      const card = markRevealNode(regRef(refs, sid, htmlEl("div", { class: "v10-card sp-v10-lc-summary-item sp-v10-reveal-row sp-v10-focusable" })), true);
      const fixTxt = sm.fix || (sm.wrong && sm.right ? `${sm.wrong} → ${sm.right}` : sm.right || "");
      const fixEl = markWriteReady(regRef(refs, `${sid}-fix`, htmlEl("div", { class: "sp-v10-lc-summary-title sp-v10-lc-summary-fix sp-v10-text-leaf" }, fixTxt)), true);
      refs[`${sid}-title`] = fixEl;
      const rEl = markWriteReady(regRef(refs, `${sid}-reason`, htmlEl("div", { class: "sp-v10-lc-summary-reason sp-v10-text-leaf" }, sm.reason || "")), true);
      card.append(fixEl, rEl);
      sumRow.appendChild(card);
    });
    root.appendChild(sumRow);
    if (mountEl) mountEl.appendChild(root);
    return { root, surgeryTokens };
  }

  /** 5. contrast_duel_board — Duel Kontras 1 Pasang Jebakan per Kanvas */
  function contrast_duel_board(ctx, paramsArg) {
    const { htmlEl } = getWK();
    const { ctx: c, id, params, refs, mountEl, initHidden } = resolveCtx(ctx, paramsArg, "duel");
    const root = regRef(refs, id, htmlEl("div", { class: "sp-v10-lc-shell sp-v10-lc-duel" }));
    root.appendChild(buildHeaderBlock(htmlEl, id, params, refs, c, { showBadge: true, compact: true, svgInHeader: true, svgRole: "contrast" }));

    const stack = htmlEl("div", { class: "sp-v10-lc-duel-stack", "data-focus-group": `${id}-panels` });

    const wrongPanel = markRevealNode(regRef(refs, `${id}-wrong-panel`, htmlEl("div", { class: "v10-card sp-v10-lc-duel-card is-wrong sp-v10-reveal-row sp-v10-focusable" })), initHidden);
    const wrongLbl = markWriteReady(regRef(refs, `${id}-wrong-label`, htmlEl("span", { class: "sp-v10-pill is-danger sp-v10-text-leaf" }, params.wrong_label || "")), initHidden);
    const wrongSent = markWriteReady(regRef(refs, `${id}-wrong-sent`, htmlEl("div", { class: "sp-v10-lc-duel-sent sp-v10-text-leaf" })), initHidden);
    appendSentenceWithKeys(htmlEl, wrongSent, params.wrong_sentence || "", params.wrong_keys, `${id}-wrong-key`, refs, "danger");
    wrongPanel.append(wrongLbl, wrongSent);

    const bridge = htmlEl("div", { class: "sp-v10-lc-duel-bridge" });
    const bridgeArr = regRef(refs, `${id}-bridge`, htmlEl("span", { class: "sp-v10-duel-arrow" }, "↓"));
    const bridgeNote = markWriteReady(regRef(refs, `${id}-bridge-note`, htmlEl("span", { class: "sp-v10-pill is-accent sp-v10-text-leaf" }, params.bridge_note || "")), initHidden);
    bridge.append(bridgeArr, bridgeNote);

    const rightPanel = markRevealNode(regRef(refs, `${id}-right-panel`, htmlEl("div", { class: "v10-card sp-v10-lc-duel-card is-right sp-v10-reveal-row sp-v10-focusable" })), initHidden);
    const rightLbl = markWriteReady(regRef(refs, `${id}-right-label`, htmlEl("span", { class: "sp-v10-pill is-correct sp-v10-text-leaf" }, params.right_label || "")), initHidden);
    const rightSent = markWriteReady(regRef(refs, `${id}-right-sent`, htmlEl("div", { class: "sp-v10-lc-duel-sent sp-v10-text-leaf" })), initHidden);
    appendSentenceWithKeys(htmlEl, rightSent, params.right_sentence || "", params.right_keys, `${id}-right-key`, refs, "correct");
    const reasonEl = markWriteReady(regRef(refs, `${id}-reason`, htmlEl("div", { class: "sp-v10-lc-duel-reason sp-v10-text-leaf" }, params.reason || "")), initHidden);
    rightPanel.append(rightLbl, rightSent, reasonEl);

    stack.append(wrongPanel, bridge, rightPanel);
    root.appendChild(stack);
    if (mountEl) mountEl.appendChild(root);
    return { root };
  }

  /** 6. strategy_steps_board — Algoritma / Trik Cepat Uji Soal */
  function strategy_steps_board(ctx, paramsArg) {
    const { htmlEl } = getWK();
    const { ctx: c, id, params, refs, mountEl, initHidden } = resolveCtx(ctx, paramsArg, "steps");
    const root = regRef(refs, id, htmlEl("div", { class: "sp-v10-lc-shell sp-v10-lc-strategy" }));
    root.appendChild(buildHeaderBlock(htmlEl, id, params, refs, c, { compact: true }));

    const bodyRow = htmlEl("div", { class: "sp-v10-lc-split-main is-left-svg" });
    const aside = htmlEl("div", { class: "v10-card sp-v10-lc-svg-aside is-strategy" });
    pickAndMountSvg(aside, params, refs, id, "pillars", c);

    const steps = (Array.isArray(params.steps) ? params.steps : []).slice(0, 4);
    const stepsCol = htmlEl("div", {
      class: `sp-v10-lc-steps ${params.layout_direction === "grid" || steps.length === 4 ? "is-grid" : ""}`.trim(),
      "data-focus-group": `${id}-steps`,
    });
    steps.forEach((st, idx) => {
      const sid = st.id || `${id}-step-${idx + 1}`;
      const card = markRevealNode(regRef(refs, sid, htmlEl("div", { class: "v10-card sp-v10-step sp-v10-reveal-row sp-v10-focusable" })), initHidden);
      const numTxt = st.num !== undefined ? String(st.num).replace(/^0+(\d)/, "$1") : String(idx + 1);
      const numEl = markWriteReady(regRef(refs, `${sid}-num`, htmlEl("span", { class: `sp-v10-pill sp-v10-step-badge sp-v10-text-leaf ${toneCls(st.tone)}`.trim() }, numTxt)), initHidden);
      const copyCol = htmlEl("div", { class: "sp-v10-step-copy" });
      const titleEl = markWriteReady(regRef(refs, `${sid}-title`, htmlEl("div", { class: "sp-v10-step-title sp-v10-text-leaf" }, st.title || "")), initHidden);
      const descEl = markWriteReady(regRef(refs, `${sid}-desc`, htmlEl("div", { class: "sp-v10-step-desc sp-v10-text-leaf" }, st.desc || "")), initHidden);
      const sampleEl = markWriteReady(regRef(refs, `${sid}-sample`, htmlEl("div", { class: "sp-v10-step-sample sp-v10-text-leaf" }, st.sample || "")), initHidden);
      copyCol.append(titleEl, descEl, sampleEl);
      card.append(numEl, copyCol);
      stepsCol.appendChild(card);
    });

    bodyRow.append(aside, stepsCol);
    root.appendChild(bodyRow);
    if (mountEl) mountEl.appendChild(root);
    return { root };
  }

  /** 7. quiz_live_board — Panel Kiri Kuis Hidup (416px strict, 0% overlap #quiz-overlay) */
  function quiz_live_board(ctx, paramsArg) {
    const { htmlEl } = getWK();
    const { ctx: c, id, params, refs, mountEl, initHidden } = resolveCtx(ctx, paramsArg, "quiz-live");
    const leftPanel = regRef(refs, id, htmlEl("div", { class: "v10-card sp-v10-quiz-left sp-v10-lc-quiz-left" }));

    const topBox = htmlEl("div", { class: "sp-v10-lc-quiz-top" });
    const headCopy = htmlEl("div", { class: "sp-v10-lc-quiz-head-copy" });
    if (params.kicker) {
      headCopy.appendChild(markWriteReady(regRef(refs, `${id}-kicker`, htmlEl("span", { class: "sp-v10-pill sp-v10-text-leaf" }, params.kicker)), initHidden));
    }
    headCopy.appendChild(markWriteReady(regRef(refs, `${id}-title`, htmlEl("div", { class: "sp-v10-lc-quiz-title sp-v10-text-leaf" }, params.title || "")), initHidden));
    const propBox = htmlEl("div", { class: "sp-v10-lc-quiz-svg-box" });
    pickAndMountSvg(propBox, params, refs, id, "quiz", c);
    topBox.append(headCopy, propBox);
    leftPanel.appendChild(topBox);

    const rowsData = (Array.isArray(params.rows) ? params.rows : Array.isArray(params.checkpoints) ? params.checkpoints : []).slice(0, 4);
    const rowsWrap = htmlEl("div", { class: "sp-v10-quiz-rows", "data-row-count": String(rowsData.length), "data-focus-group": `${id}-rows` });
    rowsData.forEach((r, idx) => {
      const rid = r.id || `${id}-row-${idx + 1}`;
      const rowEl = markRevealNode(regRef(refs, rid, htmlEl("div", { class: "sp-v10-quiz-row sp-v10-reveal-row sp-v10-focusable" })), initHidden);
      const textEl = markWriteReady(regRef(refs, `${rid}-text`, htmlEl("div", { class: "sp-v10-quiz-title sp-v10-text-leaf" }, r.text || r.title || "")), initHidden);
      const stMeta = normalizeQuizRowStatus(r.status || r.sub);
      const statusEl = markRevealNode(regRef(refs, `${rid}-status`, htmlEl("span", { class: `sp-v10-pill ${stMeta.toneClass} sp-v10-row-status`, "data-role": "status" }, stMeta.icon)), initHidden, 0);
      rowEl.append(textEl, statusEl);
      rowsWrap.appendChild(rowEl);
    });
    leftPanel.appendChild(rowsWrap);
    if (mountEl) mountEl.appendChild(leftPanel);

    const quizConfig = {};
    ["variant", "correct", "hide_premise", "phase_badge", "premise_fact", "premise_conc", "question_html", "options", "answer_sub"].forEach((k) => {
      if (params[k] !== undefined) quizConfig[k] = params[k];
    });
    if (params.question !== undefined && quizConfig.question_text === undefined) quizConfig.question_text = params.question;
    return { root: leftPanel, quizConfig };
  }

  /** 8. anchor_recap_board — Jangkar Memori Penutup */
  function anchor_recap_board(ctx, paramsArg) {
    const { htmlEl } = getWK();
    const { ctx: c, id, params, refs, mountEl, initHidden } = resolveCtx(ctx, paramsArg, "anchor");
    const root = regRef(refs, id, htmlEl("div", { class: "sp-v10-lc-shell sp-v10-lc-anchor" }));
    root.appendChild(buildHeaderBlock(htmlEl, id, params, refs, c, { compact: true }));

    const bodyRow = htmlEl("div", { class: "sp-v10-lc-split-main is-left-anchor" });
    const artCard = htmlEl("div", { class: "v10-card sp-v10-lc-svg-aside is-anchor" });
    const svgBox = htmlEl("div", { class: "sp-v10-anchor-prop" });
    pickAndMountSvg(svgBox, { svg_prop: "qz_anchor_trophy", ...params }, refs, id, "anchor", c);
    artCard.appendChild(svgBox);
    if (params.brand_text || params.subtitle) {
      artCard.appendChild(htmlEl("div", { class: "sp-v10-anchor-caption" }, [
        params.brand_text ? htmlEl("div", { class: "sp-v10-lc-brand" }, params.brand_text) : null,
        params.subtitle ? htmlEl("div", { class: "sp-v10-lc-brand-sub" }, params.subtitle) : null,
      ]));
    }

    const rulesCol = htmlEl("div", { class: "sp-v10-anchor-rules", "data-focus-group": `${id}-rules` });
    const rules = (Array.isArray(params.rules) ? params.rules : params.cards || []).slice(0, 4);
    const anchorRules = [];
    const anchorRuleTexts = [];
    rules.forEach((r, idx) => {
      const isObj = r && typeof r === "object";
      const rid = (isObj && r.id) || `${id}-rule-${idx + 1}`;
      const row = markRevealNode(regRef(refs, rid, htmlEl("div", { class: "v10-card sp-v10-anchor-rule sp-v10-reveal-row sp-v10-focusable", "data-slot-id": rid })), initHidden);
      const numEl = regRef(refs, `${rid}-num`, htmlEl("span", { class: `sp-v10-pill sp-v10-anchor-num ${toneCls(isObj ? r.tone || "correct" : "correct")}`.trim() }, isObj && r.num !== undefined ? String(r.num) : String(idx + 1)));
      const txtEl = markWriteReady(regRef(refs, `${rid}-text`, htmlEl("span", { class: "sp-v10-anchor-text sp-v10-text-leaf", "data-anchor-text": "1" }, isObj ? r.text || r.title || "" : String(r))), initHidden);
      row._textEl = txtEl;
      row.append(numEl, txtEl);
      rulesCol.appendChild(row);
      anchorRules.push(row);
      anchorRuleTexts.push(txtEl);
    });
    refs.anchorRules = anchorRules;
    refs.anchorRuleTexts = anchorRuleTexts;

    const footRow = htmlEl("div", { class: "sp-v10-lc-anchor-foot" });
    if (params.closing !== false) {
      footRow.appendChild(markWriteReady(regRef(refs, `${id}-closing`, htmlEl("div", { class: "sp-v10-lc-closing sp-v10-text-leaf" }, params.closing || "")), initHidden));
    }
    const replayBtn = markRevealNode(regRef(refs, "end-replay-btn", htmlEl("button", { type: "button", id: "end-replay-btn", class: "sp-v10-replay-btn" }, params.replay_label || "↻ Ulangi Materi")), initHidden);
    replayBtn.addEventListener("click", () => {
      const fn = c.replay || c.ctx?.replay;
      if (typeof fn === "function") fn();
    });
    footRow.appendChild(replayBtn);
    rulesCol.appendChild(footRow);

    bodyRow.append(artCard, rulesCol);
    root.appendChild(bodyRow);
    if (mountEl) mountEl.appendChild(root);
    return { root, anchorRules, anchorRuleTexts, replayBtn };
  }

  const LIVING_ACTORS = {
    live_hook_board,
    pillar_overview_board,
    concept_deep_dive,
    sentence_surgery_board,
    contrast_duel_board,
    strategy_steps_board,
    quiz_live_board,
    anchor_recap_board,
  };

  Object.entries(LIVING_ACTORS).forEach(([name, fn]) => {
    fn.isLivingCanvas = true;
    window.SkolAceV10Actors[name] = fn;
  });
})();

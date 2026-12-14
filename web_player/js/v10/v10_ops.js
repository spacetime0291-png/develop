/**
 * SkolAce V10 Cue Operation Executors (v10_ops.js)
 * Implements all 12 declarative cue ops on top of SkolAceWritingKit.
 * Exports window.SkolAceV10Ops. Zero hardcoded hex colors.
 */
(function () {
  "use strict";

  const SUPPORTED_OPS = [
    "writeText", "writeWordSequence", "drawSvgStroke", "vocalHighlight", "focusItem",
    "svgPartSpotlight", "charSurgery", "wordTransform", "strikethrough", "focusSlot",
    "dimSiblings", "markRowStatus", "revealQuizOption", "revealQuizAnswer", "showAnchor",
  ];

  const OP_CATEGORY = {
    writeText: "write",
    writeWordSequence: "write",
    vocalHighlight: "highlight",
    focusItem: "highlight",
    focusSlot: "highlight",
    dimSiblings: "highlight",
    markRowStatus: "highlight",
    charSurgery: "surgery",
    wordTransform: "surgery",
    strikethrough: "surgery",
    drawSvgStroke: "svg",
    svgPartSpotlight: "svg",
  };

  function classifyCueOp(op) {
    return OP_CATEGORY[op] || "other";
  }

  function resolveOne(opCtx, ref) {
    if (!ref) return null;
    if (typeof Element !== "undefined" && ref instanceof Element) return ref;
    const { refsById, slotMap, ctx } = opCtx;
    if (typeof ref === "string") {
      if (refsById[ref]) return refsById[ref];
      if (slotMap[ref]) return slotMap[ref];
      const byId = document.getElementById(ref);
      if (byId) return byId;
      const root = ctx.activeZone || document;
      const esc = ref.replace(/"/g, '\\"');
      return root.querySelector(`[data-cue-id="${esc}"]`) || root.querySelector(`[data-slot-id="${esc}"]`) || root.querySelector(`[data-part="${esc}"]`);
    }
    if (typeof ref === "object") {
      if (ref.id && refsById[ref.id]) return refsById[ref.id];
      const scope = (ref.stage && refsById[ref.stage]) || ctx.activeZone || document;
      const sel = ref.cue_id ? `[data-cue-id="${ref.cue_id}"]`
        : ref.slot ? `[data-slot-id="${ref.slot}"]`
        : ref.part ? `[data-part="${ref.part}"]`
        : ref.selector || null;
      if (sel) return scope.querySelector(sel);
    }
    return null;
  }

  function recordMissing(opCtx, cue, targetSpec, tStart) {
    const entry = {
      cueId: cue?.id || null,
      op: cue?.op || null,
      target: targetSpec ?? null,
      time: Number(tStart ?? 0),
    };
    if (opCtx?.diagnostics?.missingTargets) opCtx.diagnostics.missingTargets.push(entry);
    console.warn("[V10-DIAG] Missing cue target:", entry);
  }

  function recordWriteCue(opCtx, cue, el, tStart, extra = {}) {
    if (!opCtx?.diagnostics?.writeCuesExecuted) return;
    opCtx.diagnostics.writeCuesExecuted.push({
      cueId: cue?.id || null,
      op: cue?.op || null,
      target: el?.getAttribute?.("data-cue-id") || el?.id || cue?.target || null,
      time: Number(tStart ?? 0),
      ...extra,
    });
  }

  function recordSvgTextHighlight(opCtx, cue, el, tStart) {
    const entry = {
      cueId: cue?.id || null,
      op: cue?.op || null,
      target: el?.getAttribute?.("data-cue-id") || el?.id || cue?.target || null,
      tagName: el?.tagName || "text",
      time: Number(tStart ?? 0),
    };
    if (opCtx?.diagnostics?.svgTextHighlights) opCtx.diagnostics.svgTextHighlights.push(entry);
    console.warn("[V10-DIAG] vocalHighlight targeted SVG <text> (rerouted to SVG highlight):", entry);
  }

  function resolveTargets(opCtx, spec) {
    if (!spec) return [];
    const out = [];
    (Array.isArray(spec) ? spec : [spec]).forEach((item) => {
      const node = resolveOne(opCtx, item);
      if (node && !out.includes(node)) out.push(node);
    });
    return out;
  }

  function resolveTargetsWithDiag(opCtx, spec, cue, tStart) {
    if (!spec) {
      recordMissing(opCtx, cue, spec, tStart);
      return [];
    }
    const out = [];
    (Array.isArray(spec) ? spec : [spec]).forEach((item) => {
      const node = resolveOne(opCtx, item);
      if (!node) recordMissing(opCtx, cue, item, tStart);
      else if (!out.includes(node)) out.push(node);
    });
    return out;
  }

  function isHiddenAtRest(node) {
    if (!node || typeof Element === "undefined" || !(node instanceof Element)) return false;
    if (node.style && (node.style.visibility === "hidden" || node.style.opacity === "0")) return true;
    if (typeof gsap !== "undefined") {
      try {
        if (Number(gsap.getProperty(node, "opacity")) === 0) return true;
      } catch { /* ignore detached */ }
    }
    return false;
  }

  function markPaneRevealed(opCtx, paneEl, tAt) {
    if (!paneEl || !opCtx.masterTl) return;
    if (!opCtx.revealedPanes) opCtx.revealedPanes = new WeakMap();
    if (!opCtx.revealedPaneTweens) opCtx.revealedPaneTweens = new WeakMap();
    const prev = opCtx.revealedPanes.get(paneEl);
    const revealAt = Math.max(0, Number(tAt ?? 0));
    if (prev === undefined || revealAt < prev) {
      const oldTw = opCtx.revealedPaneTweens.get(paneEl);
      if (oldTw && typeof oldTw.kill === "function") oldTw.kill();
      opCtx.revealedPanes.set(paneEl, revealAt);
      const tw = opCtx.masterTl.to(
        paneEl,
        { autoAlpha: 1, x: 0, y: 0, duration: 0.24, ease: "power2.out", immediateRender: false },
        revealAt
      );
      opCtx.revealedPaneTweens.set(paneEl, tw);
    }
  }

  function needsReveal(node) {
    if (!node || !node.classList) return isHiddenAtRest(node);
    if (
      node.classList.contains("sp-v10-reveal-row") ||
      node.classList.contains("sp-v10-card") ||
      node.classList.contains("sp-v10-step") ||
      node.classList.contains("sp-v10-pane") ||
      node.hasAttribute("data-init-hidden")
    ) {
      return isHiddenAtRest(node) || node.hasAttribute("data-init-hidden");
    }
    return isHiddenAtRest(node);
  }

  function ensureAncestorsVisible(opCtx, el, tAt) {
    if (!el || typeof el.closest !== "function") return;
    const stopRoot = opCtx.ctx?.activeZone || null;
    const revealAt = Math.max(0, Number(tAt ?? 0) - 0.04);
    let cur = el;
    while (cur && cur !== stopRoot && cur !== document.body && cur !== document.documentElement) {
      if (cur.classList?.contains("sp-v10-stage")) break;
      if (cur.classList?.contains("sp-reserved-slot")) {
        if (!opCtx.revealedSlots.has(cur)) {
          opCtx.revealedSlots.add(cur);
          opCtx.masterTl.to(cur, { autoAlpha: 1, y: 0, duration: 0.26, ease: "power2.out", immediateRender: false }, revealAt);
        }
      } else if (needsReveal(cur)) {
        markPaneRevealed(opCtx, cur, revealAt);
      }
      cur = cur.parentElement;
    }
  }

  function ensureSlotRevealed(opCtx, el, tAt) {
    ensureAncestorsVisible(opCtx, el, tAt);
  }

  function addClassRange(opCtx, el, className, start, end = null, groupKey = null) {
    if (!el || !className) return;
    if (groupKey) {
      opCtx.tickRanges.forEach((r) => {
        if (r.groupKey === groupKey && r.end === null && start > r.start) r.end = start;
      });
    }
    opCtx.tickRanges.push({ kind: "class", el, className, start, end, groupKey });
  }

  function resolveFocusSiblings(opCtx, el, dimGroup) {
    if (!el) return { sibs: [], groupKey: "focus-default" };
    const stageEl = el.closest?.(".sp-v10-stage") || opCtx.ctx?.activeZone || document;
    const stageId = stageEl?.id || stageEl?.getAttribute?.("data-stage-id") || "stage";
    let groupNodes = [];
    let groupId = "parent";

    if (typeof dimGroup === "string" && dimGroup.trim()) {
      const sel = dimGroup.trim();
      groupNodes = Array.from(stageEl.querySelectorAll(sel));
      if (groupNodes.length === 0 && opCtx.ctx?.activeZone) {
        groupNodes = Array.from(opCtx.ctx.activeZone.querySelectorAll(sel));
      }
      groupId = `sel:${sel}`;
    } else {
      const groupContainer = el.closest?.("[data-focus-group]") || el.parentElement;
      if (groupContainer) {
        const direct = Array.from(groupContainer.children || []).filter((c) => c.classList?.contains("sp-v10-focusable"));
        groupNodes = direct.length > 0 ? direct : Array.from(groupContainer.querySelectorAll(".sp-v10-focusable"));
        groupId = groupContainer.getAttribute?.("data-focus-group") || groupContainer.id || "parent";
      }
    }
    const sibs = groupNodes.filter((n) => n && n !== el && !n.contains(el) && !el.contains(n));
    return { sibs, groupKey: `${stageId}::${groupId}` };
  }

  function isFocusableContainer(el) {
    if (!el || !el.classList) return false;
    return (
      el.classList.contains("sp-v10-focusable") ||
      el.classList.contains("sp-v10-card") ||
      el.classList.contains("sp-v10-reveal-row") ||
      el.classList.contains("sp-v10-step") ||
      el.classList.contains("v10-card")
    );
  }

  function toneToActiveClass(tone) {
    if (tone === "correct" || tone === "right") return "is-active-correct";
    if (tone === "danger" || tone === "wrong") return "is-active-danger";
    return "is-active-accent";
  }

  function applyFocusAndDim(opCtx, el, tStart, endT, opts = {}) {
    if (!el) return;
    const { sibs, groupKey } = resolveFocusSiblings(opCtx, el, opts.dimGroup);
    const activeCls = toneToActiveClass(opts.tone);
    const dimSibs = opts.dimSiblings !== false && sibs.length > 0;
    const finalEnd = endT !== null && endT !== undefined && endT > tStart ? endT : tStart + 1.1;
    const keepEnd = opts.keep ? null : finalEnd;

    if (keepEnd === null) {
      opCtx.tickRanges.forEach((r) => {
        if (r.kind === "focus" && r.groupKey === groupKey && r.end === null && tStart > r.start) r.end = tStart;
      });
    } else {
      opCtx.tickRanges.forEach((r) => {
        if (r.kind === "focus" && r.groupKey === groupKey && r.end !== null && r.end > tStart && r.start < tStart) {
          r.end = tStart;
        }
      });
    }

    opCtx.tickRanges.push({
      kind: "focus",
      el,
      sibs: dimSibs ? sibs : [],
      activeClass: activeCls,
      start: tStart,
      end: keepEnd,
      groupKey,
    });
  }

  function opWriteText(opCtx, cue, tStart, tEnd) {
    const hlOnWrite = Boolean(cue.highlightOnWrite ?? cue.highlight_on_write);
    resolveTargetsWithDiag(opCtx, cue.targets || cue.target, cue, tStart).forEach((el) => {
      ensureAncestorsVisible(opCtx, el, tStart);
      if (el.hasAttribute?.("data-pair-right") && el.previousElementSibling?.classList?.contains("sp-v10-pair-arrow") && isHiddenAtRest(el.previousElementSibling)) {
        opCtx.masterTl.to(el.previousElementSibling, { autoAlpha: 1, scaleX: 1, duration: 0.2, ease: "power2.out", immediateRender: false }, Math.max(0, tStart - 0.08));
      }
      const dur = cue.duration ?? (tEnd && tEnd > tStart ? Math.min(1.6, Math.max(0.32, tEnd - tStart)) : undefined);
      const built = opCtx.WK.writeText(opCtx.masterTl, el, tStart, {
        ...(cue.text !== undefined ? { text: cue.text } : {}),
        ...(dur !== undefined ? { duration: dur } : {}),
        ...(cue.highlight_words || cue.highlightWords ? { highlightWords: cue.highlight_words || cue.highlightWords } : {}),
      });
      if (hlOnWrite) {
        const calcDur = dur ?? Math.min(1.6, Math.max(0.32, Math.max(1, built.length) * 0.14));
        const endT = tEnd && tEnd > tStart ? tEnd : tStart + calcDur + 0.18;
        const focusEl = el.closest?.(".sp-v10-focusable") || el.closest?.(".sp-v10-card, .sp-v10-reveal-row, .sp-v10-step") || el;
        applyFocusAndDim(opCtx, focusEl, tStart, endT, {
          tone: cue.tone || "accent",
          dimSiblings: cue.dimSiblings ?? cue.dim_siblings ?? true,
          dimGroup: cue.dimGroup || cue.dim_group,
        });
      }
      recordWriteCue(opCtx, cue, el, tStart, { words: built.length });
    });
  }

  function animateExistingSurgerySequence(opCtx, cue, target, items, tStart) {
    const { masterTl } = opCtx;
    const leadSec = Number(cue.lead ?? -0.14);
    const children = Array.from(target.children);
    const firstClipAt = items.length > 0
      ? Math.min(tStart, ...items.map((it) => Math.max(0, Number(it.start ?? tStart) + leadSec)))
      : tStart;
    ensureAncestorsVisible(opCtx, target, firstClipAt);
    children.forEach((node, idx) => {
      const it = items[Math.min(idx, Math.max(0, items.length - 1))] || { start: tStart + idx * 0.15, end: tStart + idx * 0.15 + 0.25 };
      const wStart = Math.max(0, Number(it.start ?? tStart) + leadSec);
      const wDur = Math.max(0.16, Math.min(0.45, Number(it.end ?? wStart + 0.25) - Number(it.start ?? wStart) + 0.12));
      if (node.classList?.contains("sp-v10-surg-slot")) {
        if (typeof gsap !== "undefined") gsap.set(node, { autoAlpha: 0 });
        masterTl.to(node, { autoAlpha: 1, duration: 0.25, ease: "power2.out", immediateRender: false }, wStart);
        return;
      }
      const inner = node.querySelector?.(".sp-ink-glyphs");
      const nib = node.querySelector?.(".sp-ink-nib");
      if (inner && typeof gsap !== "undefined") {
        gsap.set(inner, { clipPath: "inset(0 100% 0 0)", opacity: 0 });
        if (nib) gsap.set(nib, { autoAlpha: 0, left: "0%" });
        masterTl.set(inner, { opacity: 1 }, wStart)
          .fromTo(inner, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: wDur, ease: "power1.out" }, wStart);
        if (nib) {
          masterTl.set(nib, { autoAlpha: 1, left: "0%" }, wStart)
            .to(nib, { left: "100%", duration: wDur, ease: "power1.out" }, wStart)
            .set(nib, { autoAlpha: 0 }, wStart + wDur + 0.02);
        }
      }
    });
    recordWriteCue(opCtx, cue, target, firstClipAt, { items: children.length, mode: "surgery_tokens" });
  }

  function opWriteWordSequence(opCtx, cue, tStart) {
    const target = resolveOne(opCtx, cue.target);
    if (!target) {
      recordMissing(opCtx, cue, cue.target, tStart);
      return;
    }
    const bid = cue.block_id || cue.blockId || null;
    const opts = bid ? { blockId: bid } : {};
    const marks = new Set((cue.mark_words || cue.vocal_words || []).map((w) => String(w).toLowerCase()));
    const toneMap = cue.tone_words || {};
    let items = [];

    if (Array.isArray(cue.items) && cue.items.length > 0 && typeof cue.items[0].start === "number") {
      items = cue.items;
    } else {
      const extractSurgeryPhrase = () => Array.from(target.children)
        .map((ch) => {
          if (ch.classList?.contains("sp-v10-surg-slot")) return ch.querySelector?.(".sp-v10-surg-bad")?.textContent || "";
          return ch.querySelector?.(".sp-ink-glyphs")?.textContent || ch.textContent || "";
        })
        .filter(Boolean)
        .join(" ");
      const phrase = cue.phrase || (Array.isArray(cue.items) ? cue.items.map((i) => i.text || i.word).join(" ") : (target.querySelector?.(".sp-v10-surg-slot") ? extractSurgeryPhrase() : target.textContent || ""));
      const rawWords = Array.isArray(cue.items) && cue.items.length > 0
        ? cue.items
        : String(phrase).trim().split(/\s+/).filter(Boolean).map((w) => ({ text: w }));
      const spans = opCtx.clock.phraseWordSpans(phrase, Number(cue.occ ?? 1), opts);
      items = rawWords.map((rw, idx) => {
        const sp = spans[idx] || opCtx.clock.wordSpan(rw.text || rw.word || "", 1, opts);
        const rawTok = String(rw.text || rw.word || "");
        const clean = rawTok.toLowerCase().replace(/[^a-z0-9]/g, "");
        const tone = rw.tone || toneMap[clean] || toneMap[rawTok] || "";
        return {
          text: rawTok,
          start: Number(rw.start ?? sp.start ?? tStart),
          end: Number(rw.end ?? sp.end ?? tStart + 0.3),
          vocalMark: Boolean(rw.vocalMark || marks.has(clean) || marks.has(rawTok.toLowerCase()) || tone),
          className: rw.className || (tone === "correct" ? "is-tone-correct" : tone === "danger" ? "is-tone-danger" : ""),
          id: rw.id,
          noSpace: rw.noSpace,
        };
      });
    }
    if (target.id === "surg-sentence" || target.querySelector?.(".sp-v10-surg-slot")) {
      animateExistingSurgerySequence(opCtx, cue, target, items, tStart);
      return;
    }
    const leadSec = Number(cue.lead ?? -0.18);
    const firstClipAt = items.length > 0
      ? Math.min(tStart, ...items.map((it) => Math.max(0, Number(it.start ?? tStart) + leadSec)))
      : tStart;
    ensureAncestorsVisible(opCtx, target, firstClipAt);
    const built = opCtx.WK.writeWordSequence(opCtx.masterTl, target, items, { leadSec });
    built.forEach((b) => {
      if (b?.item?.id && b.wrap) opCtx.refsById[b.item.id] = b.wrap;
    });
    if (cue.highlightOnWrite || cue.highlight_on_write) {
      const lastEnd = items.length > 0
        ? Math.max(...items.map((it) => Number(it.end ?? it.start ?? tStart)))
        : tStart + 0.8;
      const focusEl = target.closest?.(".sp-v10-focusable") || target.closest?.(".sp-v10-card, .sp-v10-reveal-row, .sp-v10-step") || target;
      applyFocusAndDim(opCtx, focusEl, firstClipAt, Math.max(firstClipAt + 0.35, lastEnd + 0.18), {
        tone: cue.tone || "accent",
        dimSiblings: cue.dimSiblings ?? cue.dim_siblings ?? true,
        dimGroup: cue.dimGroup || cue.dim_group,
      });
    }
    recordWriteCue(opCtx, cue, target, firstClipAt, { items: built.length });
  }

  function drawTargetStrokes(opCtx, el, startAt, dur, ease, customLen, childStag) {
    const tag = (el.tagName || "").toLowerCase();
    if (tag === "g" || tag === "svg") {
      let drawables = Array.from(el.querySelectorAll(".sp-v10-draw"));
      if (drawables.length === 0) {
        drawables = Array.from(el.querySelectorAll("path, line, circle, rect, polyline, polygon")).filter((n) => {
          const s = n.getAttribute("stroke");
          return Boolean(s && s !== "none");
        });
      }
      if (drawables.length > 0) {
        const step = Number(childStag ?? Math.min(0.08, dur / Math.max(2, drawables.length * 2)));
        const childDur = Math.max(0.2, dur - step * Math.max(0, drawables.length - 1));
        drawables.forEach((child, cIdx) => {
          opCtx.WK.drawSvgStroke(opCtx.masterTl, child, startAt + cIdx * step, childDur, ease, customLen);
        });
        return;
      }
    }
    opCtx.WK.drawSvgStroke(opCtx.masterTl, el, startAt, dur, ease, customLen);
  }

  function opDrawSvgStroke(opCtx, cue, tStart, tEnd) {
    const targets = resolveTargetsWithDiag(opCtx, cue.targets || cue.target, cue, tStart);
    const dur = Number(cue.duration ?? (tEnd && tEnd > tStart ? Math.max(0.25, Math.min(1.2, tEnd - tStart)) : 0.5));
    const stag = Number(cue.stagger ?? 0);
    const ease = cue.ease || "power2.out";
    targets.forEach((el, idx) => {
      ensureAncestorsVisible(opCtx, el, tStart);
      drawTargetStrokes(opCtx, el, tStart + idx * stag, dur, ease, cue.custom_len || null, cue.child_stagger);
    });
  }

  function opVocalHighlight(opCtx, cue, tStart, tEnd) {
    const endT = tEnd !== null && tEnd > tStart ? tEnd : tStart + Number(cue.duration ?? 0.9);
    const fadeAfter = Boolean(cue.fade_after ?? cue.fadeAfter);
    const dimOpt = cue.dimSiblings ?? cue.dim_siblings;
    const dimGroup = cue.dimGroup || cue.dim_group || null;
    resolveTargetsWithDiag(opCtx, cue.targets || cue.target, cue, tStart).forEach((el) => {
      ensureAncestorsVisible(opCtx, el, tStart);
      const isSvg = typeof SVGElement !== "undefined" && el instanceof SVGElement;
      if (isSvg) {
        if ((el.tagName || "").toLowerCase() === "text") recordSvgTextHighlight(opCtx, cue, el, tStart);
        if (typeof gsap !== "undefined") gsap.set(el, { transformBox: "fill-box", transformOrigin: "center center" });
        const hlTone = cue.tone === "correct" ? "var(--v-correct)" : cue.tone === "danger" ? "var(--v-danger)" : "var(--v-accent)";
        const hlVars = { scale: 1.06, filter: `drop-shadow(0 0 8px ${hlTone})`, duration: 0.24, ease: "power2.out" };
        if ((el.tagName || "").toLowerCase() !== "text" && el.getAttribute("stroke")) hlVars.stroke = hlTone;
        opCtx.masterTl.to(el, hlVars, tStart);
        if (fadeAfter || (tEnd !== null && tEnd > tStart + 0.1)) {
          opCtx.masterTl.to(el, { scale: 1, filter: "none", duration: 0.24, ease: "power2.inOut" }, endT);
        }
        return;
      }

      const containerMode = isFocusableContainer(el);
      const shouldDim = dimOpt !== undefined ? Boolean(dimOpt) : containerMode;
      const sweepEl = containerMode ? (el.querySelector?.(".sp-v10-focus-sweep") || el) : el;
      opCtx.WK.vocalHighlight(opCtx.masterTl, sweepEl, tStart, endT, {
        tone: cue.tone,
        fadeAfter,
      });

      if (containerMode || shouldDim) {
        applyFocusAndDim(opCtx, el, tStart, endT, {
          tone: cue.tone,
          dimSiblings: shouldDim,
          dimGroup,
          keep: Boolean(cue.keep),
        });
      }
    });
  }

  function opFocusItem(opCtx, cue, tStart, tEnd) {
    return opVocalHighlight(opCtx, {
      ...cue,
      dimSiblings: cue.dimSiblings ?? cue.dim_siblings ?? true,
    }, tStart, tEnd);
  }

  function opSvgPartSpotlight(opCtx, cue, tStart, tEnd) {
    const target = resolveOne(opCtx, cue.target);
    if (!target) {
      recordMissing(opCtx, cue, cue.target, tStart);
      return;
    }
    ensureAncestorsVisible(opCtx, target, tStart);
    let sibs = resolveTargets(opCtx, cue.siblings);
    if (sibs.length === 0 && target.parentElement) {
      const rootSvg = target.closest("svg") || target.parentElement;
      sibs = Array.from(rootSvg.querySelectorAll("[data-part]")).filter((n) => n !== target && !n.contains(target) && !target.contains(n));
    }
    const isSvg = typeof SVGElement !== "undefined" && target instanceof SVGElement;
    opCtx.WK.svgPartSpotlight(opCtx.masterTl, target, sibs, tStart, tEnd, {
      tone: cue.tone, dimOpacity: cue.dim_opacity ?? 0.35,
      scale: cue.scale ?? (isSvg ? 1.05 : 1), keep: cue.keep, glow: cue.glow,
    });
    if (isSvg && cue.glow !== false) {
      const spotCol = cue.tone === "correct" ? "var(--v-correct)" : cue.tone === "danger" ? "var(--v-danger)" : "var(--v-accent)";
      opCtx.masterTl.to(target, { filter: `drop-shadow(0 0 8px ${spotCol})`, duration: 0.24, ease: "power2.out" }, tStart);
      if (tEnd !== null && tEnd > tStart + 0.3 && !cue.keep) {
        opCtx.masterTl.to(target, { filter: "none", duration: 0.25, ease: "power2.inOut" }, tEnd);
      }
    }
    if (cue.text_target && cue.on_spot_text !== undefined) {
      const txtEl = resolveOne(opCtx, cue.text_target);
      if (!txtEl) recordMissing(opCtx, cue, cue.text_target, tStart);
      else {
        opCtx.tickRanges.push({
          kind: "text", el: txtEl, nextText: String(cue.on_spot_text),
          origText: txtEl.textContent, start: Number(cue.text_at ?? tStart), end: null,
        });
      }
    }
  }

  function resolveDefectBundle(opCtx, cue) {
    const ref = resolveOne(opCtx, cue.target || (cue.defect_id ? `surg-${cue.defect_id}` : null));
    if (ref && ref.slot) return ref;
    if (ref && ref._defectParts) return ref._defectParts;
    if (ref && typeof Element !== "undefined" && ref instanceof Element) {
      return {
        slot: ref, bad: ref.querySelector(".sp-v10-surg-bad"),
        strike: ref.querySelector(".sp-v10-surg-strike"), good: ref.querySelector(".sp-v10-surg-good"),
      };
    }
    return null;
  }

  function opCharSurgery(opCtx, cue, tStart, tEnd) {
    const { masterTl, refsById } = opCtx;
    const lens = resolveOne(opCtx, cue.lens_target || "surgical-lens");
    if (cue.hide_pane) {
      const hp = resolveOne(opCtx, cue.hide_pane);
      if (!hp) recordMissing(opCtx, cue, cue.hide_pane, tStart);
      else masterTl.to(hp, { autoAlpha: 0, duration: 0.22 }, tStart);
    }
    if (cue.show_pane) {
      const sp = resolveOne(opCtx, cue.show_pane);
      if (!sp) recordMissing(opCtx, cue, cue.show_pane, tStart);
      else markPaneRevealed(opCtx, sp, tStart + Number(cue.pane_delay ?? 0.35));
    }
    const rawToks = refsById.surgeryTokens;
    const allToks = Array.isArray(rawToks)
      ? rawToks
      : rawToks && typeof rawToks === "object"
      ? Object.values(rawToks)
      : [];
    if (cue.clean === true) {
      if (allToks.length > 0) masterTl.to(allToks, { opacity: 1, duration: 0.32 }, tStart);
      else if (!cue.hide_pane && !cue.show_pane) recordMissing(opCtx, cue, "surgeryTokens", tStart);
      if (lens) masterTl.to(lens, { autoAlpha: 0, duration: 0.25 }, tStart);
      return;
    }
    const bundle = resolveDefectBundle(opCtx, cue);
    if (!bundle || !bundle.slot) {
      recordMissing(opCtx, cue, cue.target || (cue.defect_id ? `surg-${cue.defect_id}` : null), tStart);
      return;
    }
    ensureAncestorsVisible(opCtx, bundle.slot, tStart);
    if (lens) masterTl.to(lens, { autoAlpha: 1, x: Number(cue.lens_x ?? 0), duration: Number(cue.lens_duration ?? 0.55), ease: "power2.inOut" }, tStart);

    const partner = bundle.partner || (cue.partner ? resolveOne(opCtx, cue.partner) : null);
    if (allToks.length > 0) {
      const keepSet = new Set([bundle.slot, ...(partner ? [partner] : [])]);
      const nonTargets = allToks.filter((n) => !keepSet.has(n));
      if (nonTargets.length > 0) masterTl.to(nonTargets, { opacity: Number(cue.dim_opacity ?? 0.26), duration: 0.28 }, tStart);
      masterTl.to(Array.from(keepSet), { opacity: 1, duration: 0.28 }, tStart);
    }

    const tStrike = Number(cue.strike_at ?? tStart + Number(cue.strike_delay ?? 0.25));
    const tFix = Number(cue.fix_at ?? (tEnd && tEnd > tStart + 0.3 ? tEnd : tStart + 0.65));
    const slotKey = bundle.slot.id || `surg-${tStart}`;
    addClassRange(opCtx, bundle.slot, "is-spot-danger", tStart, tFix, slotKey);
    addClassRange(opCtx, bundle.slot, "is-spot-correct", tFix, cue.clean_at ?? null, slotKey);
    if (bundle.strike) masterTl.to(bundle.strike, { scaleX: 1, duration: 0.28, ease: "power2.out" }, tStrike);
    if (bundle.bad) masterTl.to(bundle.bad, { opacity: 0.35, duration: 0.2 }, tFix);
    if (bundle.good) {
      masterTl.to(bundle.good, {
        autoAlpha: 1, maxWidth: Number(cue.good_max_width ?? 280),
        paddingLeft: 10, paddingRight: 10, borderWidth: 1.5, duration: 0.35, ease: "power3.out",
      }, tFix);
    }
    const reasonEl = (cue.reason_target ? resolveOne(opCtx, cue.reason_target) : null)
      || bundle.reason
      || (bundle.slot.id ? resolveOne(opCtx, `${bundle.slot.id}-reason`) : null);
    if (reasonEl) {
      ensureAncestorsVisible(opCtx, reasonEl, tFix + 0.06);
      masterTl.to(reasonEl, { autoAlpha: 1, y: 0, duration: 0.25, ease: "power2.out", immediateRender: false }, tFix + 0.06);
      if (cue.reason_text !== undefined || isHiddenAtRest(reasonEl)) {
        const builtReason = opCtx.WK.writeText(masterTl, reasonEl, tFix + 0.08, {
          ...(cue.reason_text !== undefined ? { text: cue.reason_text } : {}),
          duration: 0.42,
        });
        recordWriteCue(opCtx, cue, reasonEl, tFix + 0.08, { words: builtReason.length, role: "surgery_reason" });
      }
    }
    const summaryEl = cue.summary_target ? resolveOne(opCtx, cue.summary_target) : null;
    if (summaryEl) {
      ensureAncestorsVisible(opCtx, summaryEl, tFix + 0.1);
      masterTl.to(summaryEl, { autoAlpha: 1, y: 0, duration: 0.26, ease: "power2.out", immediateRender: false }, tFix + 0.1);
    }
  }

  function opWordTransform(opCtx, cue, tStart, tEnd) {
    const { masterTl, WK } = opCtx;
    const root = resolveOne(opCtx, cue.target);
    if (!root && !cue.wrong_target && !cue.right_target) {
      recordMissing(opCtx, cue, cue.target, tStart);
      return;
    }
    if (root) ensureAncestorsVisible(opCtx, root, tStart);
    const rid = root?.getAttribute?.("data-cue-id") || root?.id || "";
    const wrongEl = resolveOne(opCtx, cue.wrong_target) || root?.querySelector?.("[data-role='wrong']") || (rid ? resolveOne(opCtx, `${rid}-wrong`) : null);
    const strikeEl = resolveOne(opCtx, cue.strike_target)
      || wrongEl?.querySelector?.(".sp-v10-surg-strike, .sp-v10-word-strike")
      || (rid ? resolveOne(opCtx, `${rid}-strike`) : null);
    const arrowEl = resolveOne(opCtx, cue.arrow_target) || root?.querySelector?.("[data-role='arrow']") || (rid ? resolveOne(opCtx, `${rid}-arrow`) : null);
    const rightEl = resolveOne(opCtx, cue.right_target) || root?.querySelector?.("[data-role='right']") || (rid ? resolveOne(opCtx, `${rid}-right`) : null);
    const reasonEl = resolveOne(opCtx, cue.reason_target) || root?.querySelector?.("[data-role='reason']") || (rid ? resolveOne(opCtx, `${rid}-reason`) : null);

    if (wrongEl) {
      ensureAncestorsVisible(opCtx, wrongEl, tStart);
      masterTl.to(wrongEl, { autoAlpha: 1, y: 0, duration: 0.2, immediateRender: false }, tStart);
      const wrongTxt = wrongEl.querySelector?.(".sp-v10-word-txt") || wrongEl;
      if (cue.write_wrong !== false && (cue.wrong_text !== undefined || isHiddenAtRest(wrongEl))) {
        const builtW = WK.writeText(masterTl, wrongTxt, tStart, {
          ...(cue.wrong_text !== undefined ? { text: cue.wrong_text } : {}),
          duration: Number(cue.wrong_duration ?? 0.28),
        });
        if (strikeEl && !wrongTxt.contains(strikeEl) && !wrongEl.contains(strikeEl)) wrongEl.appendChild(strikeEl);
        recordWriteCue(opCtx, cue, wrongEl, tStart, { words: builtW.length, role: "transform_wrong" });
      }
    }

    const tStrike = tStart + Number(cue.strike_delay ?? 0.24);
    const tArrow = tStart + Number(cue.arrow_delay ?? 0.42);
    const tRight = tStart + Number(cue.right_delay ?? 0.54);
    const tReason = tStart + Number(cue.reason_delay ?? (tEnd && tEnd > tStart + 0.7 ? Math.max(0.7, tEnd - tStart - 0.35) : 0.78));

    if (strikeEl) {
      masterTl.to(strikeEl, { scaleX: 1, duration: 0.24, ease: "power2.out", immediateRender: false }, tStrike);
    }
    if (wrongEl) {
      masterTl.to(wrongEl, { opacity: 0.55, duration: 0.2, immediateRender: false }, tRight);
    }
    if (arrowEl) {
      ensureAncestorsVisible(opCtx, arrowEl, tArrow);
      masterTl.to(arrowEl, { autoAlpha: 1, scaleX: 1, duration: 0.22, ease: "power2.out", immediateRender: false }, tArrow);
    }
    if (rightEl) {
      ensureAncestorsVisible(opCtx, rightEl, tRight);
      masterTl.to(rightEl, { autoAlpha: 1, y: 0, duration: 0.2, immediateRender: false }, tRight);
      const rightTxt = rightEl.querySelector?.(".sp-v10-word-txt") || rightEl;
      const builtR = WK.writeText(masterTl, rightTxt, tRight, {
        ...(cue.right_text !== undefined ? { text: cue.right_text } : {}),
        duration: Number(cue.right_duration ?? 0.36),
      });
      recordWriteCue(opCtx, cue, rightEl, tRight, { words: builtR.length, role: "transform_right" });
    }
    if (reasonEl) {
      ensureAncestorsVisible(opCtx, reasonEl, tReason);
      masterTl.to(reasonEl, { autoAlpha: 1, y: 0, duration: 0.22, ease: "power2.out", immediateRender: false }, tReason);
      const builtNote = WK.writeText(masterTl, reasonEl, tReason + 0.02, {
        ...(cue.reason_text !== undefined ? { text: cue.reason_text } : {}),
        duration: Number(cue.reason_duration ?? 0.45),
      });
      recordWriteCue(opCtx, cue, reasonEl, tReason + 0.02, { words: builtNote.length, role: "transform_reason" });
    }
  }

  function opMarkRowStatus(opCtx, cue, tStart, tEnd) {
    const rowEl = resolveOne(opCtx, cue.target);
    if (!rowEl) {
      recordMissing(opCtx, cue, cue.target, tStart);
      return;
    }
    ensureAncestorsVisible(opCtx, rowEl, tStart);
    const rawStatus = String(cue.status || cue.state || "active").toLowerCase();
    const status = rawStatus === "danger" ? "wrong" : rawStatus;
    const rowId = rowEl.getAttribute?.("data-cue-id") || rowEl.id || `row-${tStart}`;
    const rowCls = status === "correct" ? "is-row-correct" : status === "wrong" ? "is-row-wrong" : "is-row-active";
    const activeCls = status === "correct" ? "is-active-correct" : status === "wrong" ? "is-active-danger" : "is-active-accent";
    const keepEnd = cue.end_anchor || cue.duration ? tEnd : null;

    addClassRange(opCtx, rowEl, rowCls, tStart, keepEnd, `${rowId}:status`);
    addClassRange(opCtx, rowEl, activeCls, tStart, keepEnd, `${rowId}:active`);

    const badgeEl = resolveOne(opCtx, cue.badge_target)
      || rowEl.querySelector?.("[data-role='status'], .sp-v10-row-status, .sp-v10-quiz-status")
      || (rowId ? resolveOne(opCtx, `${rowId}-status`) : null);
    if (badgeEl) {
      ensureAncestorsVisible(opCtx, badgeEl, tStart);
      opCtx.masterTl.to(badgeEl, { autoAlpha: 1, scale: 1, duration: 0.24, ease: "back.out(1.5)", immediateRender: false }, tStart);
      const bCls = status === "correct" ? "is-correct" : status === "wrong" ? "is-danger" : "is-accent";
      addClassRange(opCtx, badgeEl, bCls, tStart, keepEnd, `${rowId}:badge-tone`);
      const nextText = cue.badge_text ?? cue.status_text ?? cue.text;
      if (nextText !== undefined) {
        opCtx.tickRanges.push({
          kind: "text",
          el: badgeEl,
          nextText: String(nextText),
          origText: badgeEl.textContent,
          start: tStart,
          end: keepEnd,
        });
      }
    }

    if (cue.dim_siblings || cue.dimSiblings) {
      const endFocus = tEnd && tEnd > tStart ? tEnd : tStart + Number(cue.duration ?? 1.2);
      applyFocusAndDim(opCtx, rowEl, tStart, endFocus, {
        tone: status === "wrong" ? "danger" : status === "correct" ? "correct" : "accent",
        dimSiblings: true,
        dimGroup: cue.dim_group || cue.dimGroup,
        keep: Boolean(cue.keep),
      });
    }
  }

  function opStrikethrough(opCtx, cue, tStart) {
    resolveTargetsWithDiag(opCtx, cue.targets || cue.target, cue, tStart).forEach((raw) => {
      const el = raw && raw.strike ? raw.strike : raw && raw.slot ? raw.slot : raw;
      if (!el) return;
      ensureAncestorsVisible(opCtx, el, tStart);
      const strike = el.classList?.contains("sp-v10-surg-strike") ? el : el.querySelector?.(".sp-v10-surg-strike") || el;
      opCtx.masterTl.to(strike, { scaleX: 1, duration: Number(cue.duration ?? 0.28), ease: "power2.out" }, tStart);
    });
  }

  function opFocusSlot(opCtx, cue, tStart, tEnd) {
    const slot = resolveOne(opCtx, cue.target);
    if (!slot) {
      recordMissing(opCtx, cue, cue.target, tStart);
      return;
    }
    ensureAncestorsVisible(opCtx, slot, tStart);
    const gridEl = slot.closest(".sp-reserved-grid");
    const gridSibs = gridEl ? Array.from(gridEl.children).filter((c) => c !== slot) : [];
    if (cue.restore_all) {
      opCtx.masterTl.to(gridEl ? Array.from(gridEl.children) : [slot], { autoAlpha: 1, opacity: 1, duration: 0.28, ease: "power2.out" }, tStart);
      return;
    }
    if (cue.dim_others) {
      const revealedSibs = gridSibs.filter((s) => opCtx.revealedSlots.has(s));
      if (revealedSibs.length > 0) opCtx.masterTl.to(revealedSibs, { opacity: Number(cue.dim_opacity ?? 0.42), duration: 0.26, ease: "power2.out" }, tStart);
    }
    opCtx.masterTl.to(slot, { autoAlpha: 1, opacity: 1, duration: Number(cue.duration ?? 0.3), ease: "power2.out" }, tStart);
    addClassRange(opCtx, slot, `is-active-${cue.tone || "accent"}`, tStart, tEnd, gridEl ? gridEl.id || "grid-focus" : null);
  }

  function opDimSiblings(opCtx, cue, tStart, tEnd) {
    const keeps = resolveTargetsWithDiag(opCtx, cue.targets || cue.target, cue, tStart);
    const keepSet = new Set(keeps);
    let sibs = resolveTargets(opCtx, cue.siblings);
    if (sibs.length === 0 && keeps[0] && keeps[0].parentElement) {
      sibs = Array.from(keeps[0].parentElement.children).filter((c) => !keepSet.has(c));
    }
    if (cue.restore === true) {
      opCtx.masterTl.to([...keeps, ...sibs], { opacity: 1, duration: 0.28, ease: "power2.out" }, tStart);
      return;
    }
    if (sibs.length > 0) opCtx.masterTl.to(sibs, { opacity: Number(cue.opacity ?? 0.28), duration: 0.26, ease: "power2.out" }, tStart);
    if (keeps.length > 0) opCtx.masterTl.to(keeps, { opacity: 1, duration: 0.26, ease: "power2.out" }, tStart);
    if (tEnd !== null && tEnd > tStart + 0.1 && cue.keep !== true && sibs.length > 0) {
      opCtx.masterTl.to(sibs, { opacity: 1, duration: 0.26, ease: "power2.inOut" }, tEnd);
    }
  }

  function ensureQuizEntered(opCtx, tEnter) {
    const qs = opCtx.quizState;
    if (qs.entered) return;
    qs.entered = true;
    qs.overlayIn = Number(qs.overlayIn ?? tEnter);
    const { masterTl } = opCtx;
    const ov = document.getElementById("quiz-overlay");
    const prem = document.getElementById("quiz-premise-row");
    const qbox = document.getElementById("quiz-question-box");
    const qmark = document.getElementById("quiz-keyword-mark");
    if (ov) masterTl.to(ov, { opacity: 1, duration: 0.3 }, qs.overlayIn);
    if (prem) masterTl.to(prem, { opacity: 1, y: 0, duration: 0.36 }, qs.overlayIn + 0.12);
    if (qbox) masterTl.to(qbox, { opacity: 1, y: 0, duration: 0.36 }, Math.max(qs.overlayIn + 0.22, Number(qs.questionIn ?? qs.overlayIn + 0.25)));
    if (qmark && qs.keywordSpan) opCtx.WK.vocalHighlight(masterTl, qmark, qs.keywordSpan.start, qs.keywordSpan.end);
  }

  function ensureQuizWaitBar(opCtx, tWait) {
    const qs = opCtx.quizState;
    if (qs.waitScheduled) return;
    qs.waitScheduled = true;
    qs.waitIn = tWait;
    const waitBar = document.getElementById("quiz-wait-bar");
    if (waitBar) opCtx.masterTl.to(waitBar, { opacity: 1, duration: 0.3 }, tWait);
  }

  function opRevealQuizOption(opCtx, cue, tStart) {
    const qs = opCtx.quizState;
    ensureQuizEntered(opCtx, Math.max(0, tStart - 0.5));
    const key = String(cue.option || cue.target || "A").replace(/^quiz-opt-/i, "").trim().toUpperCase();
    const optEl = document.getElementById(`quiz-opt-${key.toLowerCase()}`);
    if (!optEl) recordMissing(opCtx, cue, `quiz-opt-${key.toLowerCase()}`, tStart);
    else {
      optEl.hidden = false;
      opCtx.masterTl.to(optEl, { opacity: 1, x: 0, duration: 0.36, ease: "power3.out" }, tStart);
      qs.optTimes[key] = Math.min(qs.optTimes[key] ?? tStart, tStart);
      if (qs.firstOptIn === null || tStart < qs.firstOptIn) qs.firstOptIn = tStart;
    }
    if (cue.row_target) {
      const rowEl = resolveOne(opCtx, cue.row_target);
      if (!rowEl) recordMissing(opCtx, cue, cue.row_target, tStart);
      else opCtx.masterTl.to(rowEl, { autoAlpha: 1, y: 0, duration: 0.32 }, tStart + Number(cue.row_delay ?? 0.14));
    }
    if (cue.wait_at !== undefined) ensureQuizWaitBar(opCtx, Number(cue.wait_at));
    else if (cue.show_wait_bar) ensureQuizWaitBar(opCtx, tStart);
  }

  function opRevealQuizAnswer(opCtx, cue, tStart, tEnd) {
    const qs = opCtx.quizState;
    const qp = opCtx.quizPause || {};
    ensureQuizEntered(opCtx, Math.max(0, (qp.start ?? tStart) - 2.0));
    const ansAt = Number(tStart || qp.answer_start || qp.end || 0);
    if (!qs.waitScheduled) ensureQuizWaitBar(opCtx, Math.max(0, (qp.start ?? ansAt - 1.5) - 0.4));
    qs.answerStart = ansAt;

    const waitBar = document.getElementById("quiz-wait-bar");
    const banner = document.getElementById("quiz-answer-banner");
    const ov = document.getElementById("quiz-overlay");
    if (waitBar) opCtx.masterTl.to(waitBar, { opacity: 0, duration: 0.2 }, Math.max(0, ansAt - 0.12));
    if (banner) opCtx.masterTl.to(banner, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, ansAt);
    const endAt = cue.quiz_end ?? tEnd;
    if (ov && endAt !== null && endAt > ansAt) {
      qs.quizEnd = endAt;
      opCtx.masterTl.to(ov, { opacity: 0, duration: 0.28 }, endAt);
    }
  }

  function pulseAmbient(masterTl, target, vars, halfDur, totalSpan, startAt) {
    if (!target) return;
    const repeat = Math.max(1, Math.floor(totalSpan / halfDur) - 1);
    masterTl.to(target, { ...vars, duration: halfDur, repeat, yoyo: true, ease: "sine.inOut" }, startAt);
  }

  function opShowAnchor(opCtx, cue, tStart, tEnd) {
    const { masterTl, WK, refsById } = opCtx;
    const rawTarget = cue.targets || cue.target || refsById.anchorRules || [];
    let rows = resolveTargets(opCtx, rawTarget);
    if (rows.length === 0 && opCtx.ctx?.activeZone) {
      rows = Array.from(opCtx.ctx.activeZone.querySelectorAll('[data-slot-id^="anchor-rule-"]'));
    }
    if (rows.length === 0) recordMissing(opCtx, cue, cue.targets || cue.target || "anchorRules", tStart);
    const stag = Number(cue.stagger ?? 0.35);
    rows.forEach((row, idx) => {
      const rt = tStart + idx * stag;
      ensureAncestorsVisible(opCtx, row, rt);
      if (isHiddenAtRest(row)) {
        masterTl.fromTo(row, { autoAlpha: 0, y: 10 }, { autoAlpha: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, rt);
      } else {
        masterTl.to(row, { autoAlpha: 1, y: 0, duration: 0.3, ease: "power2.out" }, rt);
      }
      const txtSpan = row._textEl || row.querySelector("[data-anchor-text]") || refsById[`${row.id}-text`] || row.children[1];
      if (txtSpan && cue.write_rules !== false) {
        const built = WK.writeText(masterTl, txtSpan, rt + 0.05, { duration: Number(cue.write_duration ?? 0.8) });
        recordWriteCue(opCtx, cue, txtSpan, rt + 0.05, { words: built.length, ruleIndex: idx + 1 });
      }
    });

    const ring = resolveOne(opCtx, cue.ring_target || "crest-ring");
    const tick = resolveOne(opCtx, cue.tick_target || "crest-tick");
    if (ring) drawTargetStrokes(opCtx, ring, tStart + 0.05, 0.55, "power2.out", null);
    if (tick) drawTargetStrokes(opCtx, tick, tStart + 0.35, 0.42, "power2.out", null);
    if (!ring && !tick) {
      const propSvg = resolveOne(opCtx, cue.prop_target || "anchor-svg") || resolveOne(opCtx, "anchor-wrap-svg");
      if (propSvg) drawTargetStrokes(opCtx, propSvg, tStart + 0.05, 0.75, "power2.out", null, 0.06);
    }

    const btn = resolveOne(opCtx, cue.replay_target || "end-replay-btn");
    const tReplayIn = Number(cue.replay_at ?? Math.min(opCtx.totalDuration - 1.5, tStart + Math.max(0.6, rows.length * stag + 0.3)));
    if (btn) {
      if (isHiddenAtRest(btn)) {
        masterTl.fromTo(btn, { autoAlpha: 0, y: 10 }, { autoAlpha: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, tReplayIn);
      } else {
        masterTl.to(btn, { autoAlpha: 1, y: 0, duration: 0.3 }, tReplayIn);
      }
      opCtx.quizState.anchorStart = Math.min(opCtx.quizState.anchorStart ?? tStart, tStart);
    }

    const ambStart = tStart + 0.9;
    const ambSpan = Math.max(1.8, Number(tEnd ?? opCtx.totalDuration) - 0.15 - ambStart);
    pulseAmbient(masterTl, resolveOne(opCtx, "crest-halo"), { scale: 1.09, fillOpacity: 0.82 }, 0.9, ambSpan, ambStart);
    pulseAmbient(masterTl, resolveOne(opCtx, "crest-ribbon"), { y: -3.5 }, 1.0, ambSpan, ambStart);
    const sparks = resolveTargets(opCtx, ["crest-spark-1", "crest-spark-2", "crest-spark-3"]);
    if (sparks.length > 0) pulseAmbient(masterTl, sparks, { autoAlpha: 0.95, scale: 1.15, rotation: 18, stagger: 0.22 }, 0.65, ambSpan, ambStart);
    if (btn) pulseAmbient(masterTl, btn, { scale: 1.04 }, 0.55, Math.max(0.8, opCtx.totalDuration - (tReplayIn + 0.35) - 0.1), tReplayIn + 0.35);
  }

  const DISPATCH = {
    writeText: opWriteText, writeWordSequence: opWriteWordSequence, drawSvgStroke: opDrawSvgStroke,
    vocalHighlight: opVocalHighlight, focusItem: opFocusItem, svgPartSpotlight: opSvgPartSpotlight,
    charSurgery: opCharSurgery, wordTransform: opWordTransform, strikethrough: opStrikethrough,
    focusSlot: opFocusSlot, dimSiblings: opDimSiblings, markRowStatus: opMarkRowStatus,
    revealQuizOption: opRevealQuizOption, revealQuizAnswer: opRevealQuizAnswer, showAnchor: opShowAnchor,
  };

  function executeCueOp(opCtx, cue) {
    if (!cue || !cue.op) return;
    const fn = DISPATCH[cue.op];
    if (typeof fn !== "function") return console.warn(`[V10Ops] Unknown cue op: '${cue.op}'`);
    if (opCtx?.diagnostics?.cueBreakdown) {
      const cat = classifyCueOp(cue.op);
      opCtx.diagnostics.cueBreakdown[cat] = (opCtx.diagnostics.cueBreakdown[cat] || 0) + 1;
    }
    const tStart = Number(cue.start ?? 0);
    const tEnd = cue.end !== undefined && cue.end !== null ? Number(cue.end) : null;
    fn(opCtx, cue, tStart, tEnd);
  }

  window.SkolAceV10Ops = { SUPPORTED_OPS, classifyCueOp, executeCueOp, resolveOne, resolveTargets };
})();

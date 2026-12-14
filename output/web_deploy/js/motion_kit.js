/**
 * SkolAce Living Motion Kit (V5+ Choreography Primitives)
 * Centralized GSAP 60 FPS helpers so NO frame ever sits static > 2 seconds.
 * All animations are timeline-scrubbable (100% deterministic via masterTl.time(t)).
 */

(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";

  function svgEl(tag, attrs = {}, text = null) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v !== null && v !== undefined) node.setAttribute(k, String(v));
    }
    if (text !== null && text !== undefined) node.textContent = String(text);
    return node;
  }

  function computeSvgLength(el) {
    if (!el) return 0;
    const tag = (el.tagName || "").toLowerCase();
    if (tag === "circle") {
      const r = parseFloat(el.getAttribute("r") || "0");
      if (r > 0) return Math.ceil(2 * Math.PI * r) + 4;
    } else if (tag === "rect") {
      const w = parseFloat(el.getAttribute("width") || "0");
      const h = parseFloat(el.getAttribute("height") || "0");
      if (w > 0 || h > 0) return Math.ceil(2 * (w + h)) + 4;
    } else if (tag === "line") {
      const x1 = parseFloat(el.getAttribute("x1") || "0");
      const y1 = parseFloat(el.getAttribute("y1") || "0");
      const x2 = parseFloat(el.getAttribute("x2") || "0");
      const y2 = parseFloat(el.getAttribute("y2") || "0");
      return Math.ceil(Math.hypot(x2 - x1, y2 - y1)) + 4;
    } else if (tag === "ellipse") {
      const rx = parseFloat(el.getAttribute("rx") || "0");
      const ry = parseFloat(el.getAttribute("ry") || "0");
      if (rx > 0 || ry > 0) {
        return Math.ceil(Math.PI * (3 * (rx + ry) - Math.sqrt((3 * rx + ry) * (rx + 3 * ry)))) + 4;
      }
    }
    try {
      if (typeof el.getTotalLength === "function") {
        const len = el.getTotalLength();
        if (Number.isFinite(len) && len > 1) return Math.ceil(len) + 4;
      }
    } catch {
      // Fallback below for detached elements
    }
    return 900;
  }

  function prepDraw(el, length = null) {
    if (!el) return 0;
    const len = length || computeSvgLength(el);
    gsap.set(el, { strokeDasharray: len, strokeDashoffset: len });
    return len;
  }

  function drawPath(tl, el, atTime, duration = 0.72, ease = "power2.out", length = null) {
    if (!el) return;
    prepDraw(el, length);
    tl.to(el, { strokeDashoffset: 0, duration, ease }, atTime);
    if (el.getAttribute && el.getAttribute("data-keep-dash") !== "1") {
      tl.set(el, { strokeDasharray: "none" }, atTime + duration);
    }
  }

  function marchingDash(tl, el, start, end, dash = "10 8", speedPx = 34) {
    if (!el || end <= start) return;
    const dur = Math.max(0.5, end - start);
    const totalOffset = -Math.round(dur * speedPx);
    gsap.set(el, { strokeDasharray: dash, strokeDashoffset: 0 });
    tl.to(el, { strokeDashoffset: totalOffset, duration: dur, ease: "none" }, start);
  }

  function ambientFloat(tl, el, start, end, ampY = 3, ampRot = 0) {
    if (!el || end - start < 1.2) return;
    const halfPeriod = 1.65;
    const cycles = Math.max(1, Math.floor((end - start) / (halfPeriod * 2)));
    const step = (end - start) / (cycles * 2);
    for (let i = 0; i < cycles; i++) {
      const tUp = start + i * 2 * step;
      const tDown = tUp + step;
      tl.to(
        el,
        { y: -ampY, rotation: ampRot, duration: step, ease: "sine.inOut" },
        tUp
      );
      tl.to(
        el,
        { y: 0, rotation: 0, duration: step, ease: "sine.inOut" },
        tDown
      );
    }
  }

  function attachCameraRig(tl, rig, start, end, cues = []) {
    if (!rig || end <= start) return;
    const dur = end - start;
    // Continuous subtle breathing drift when no custom cues override
    if (!cues || cues.length === 0) {
      const mid = start + dur * 0.5;
      tl.to(rig, { scale: 1.024, x: 0, y: 0, duration: dur * 0.48, ease: "sine.inOut" }, start + 0.1)
        .to(rig, { scale: 1.0, x: 0, y: 0, duration: dur * 0.48, ease: "sine.inOut" }, mid);
      return;
    }

    cues.forEach((cue) => {
      tl.to(
        rig,
        {
          scale: Math.min(1.09, Math.max(0.98, Number(cue.scale ?? 1.02))),
          x: Math.max(-36, Math.min(36, Number(cue.x ?? 0))),
          y: Math.max(-28, Math.min(28, Number(cue.y ?? 0))),
          duration: Number(cue.duration ?? 1.1),
          ease: cue.ease || "power2.inOut",
        },
        Number(cue.at ?? start)
      );
    });
    // Return gently to 1.0 before scene exit
    const settleAt = Math.max(start + 0.4, end - 0.85);
    tl.to(rig, { scale: 1, x: 0, y: 0, duration: 0.65, ease: "power2.inOut" }, settleAt);
  }

  function shakeCamera(tl, rig, atTime, amp = 3, dur = 0.18) {
    if (!rig) return;
    const q = dur / 4;
    tl.to(rig, { x: -amp, y: amp * 0.6, duration: q, ease: "none" }, atTime)
      .to(rig, { x: amp, y: -amp * 0.6, duration: q, ease: "none" }, atTime + q)
      .to(rig, { x: -amp * 0.6, y: amp * 0.4, duration: q, ease: "none" }, atTime + q * 2)
      .to(rig, { x: 0, y: 0, duration: q, ease: "none" }, atTime + q * 3);
  }

  function sparkBurst(tl, parentSvg, cx, cy, colorVar, atTime, count = 7, radius = 52) {
    if (!parentSvg) return [];
    const wrap = svgEl("g", { transform: `translate(${cx}, ${cy})` });
    const parts = [];
    for (let i = 0; i < count; i++) {
      const angle = (Math.PI * 2 * i) / count + 0.25;
      const dx = Math.cos(angle) * radius;
      const dy = Math.sin(angle) * radius;
      const shard = svgEl("circle", {
        cx: 0,
        cy: 0,
        r: i % 2 === 0 ? 5 : 3.5,
        fill: colorVar || "var(--v-accent)",
      });
      gsap.set(shard, { autoAlpha: 0, scale: 0.35, transformOrigin: "0px 0px" });
      wrap.appendChild(shard);
      parts.push({ shard, dx, dy });
    }
    parentSvg.appendChild(wrap);

    parts.forEach(({ shard, dx, dy }, idx) => {
      tl.to(shard, { autoAlpha: 1, scale: 1.15, duration: 0.11, ease: "power2.out" }, atTime + idx * 0.012);
      tl.to(
        shard,
        { x: dx, y: dy, autoAlpha: 0, scale: 0.2, duration: 0.45, ease: "power3.out" },
        atTime + 0.06 + idx * 0.012
      );
    });
    return parts;
  }

  function springSwing(tl, el, atTime, fromVars = {}, toVars = {}) {
    if (!el) return;
    gsap.set(el, { autoAlpha: 0, ...fromVars });
    tl.to(
      el,
      {
        autoAlpha: 1,
        x: 0,
        y: 0,
        rotation: 0,
        scale: 1,
        duration: 0.78,
        ease: "elastic.out(1, 0.55)",
        ...toVars,
      },
      atTime
    );
  }

  function pulseHalo(tl, el, atTime, count = 2) {
    if (!el) return;
    for (let i = 0; i < count; i++) {
      const t = atTime + i * 0.75;
      tl.to(el, { scale: 1.07, duration: 0.32, ease: "power2.out" }, t)
        .to(el, { scale: 1.0, duration: 0.38, ease: "power2.inOut" }, t + 0.32);
    }
  }

  function revealMaskText(tl, el, atTime, duration = 0.48) {
    if (!el) return;
    gsap.set(el, { opacity: 0, y: 14, clipPath: "inset(0% 0% 100% 0%)" });
    tl.to(
      el,
      {
        opacity: 1,
        y: 0,
        clipPath: "inset(0% 0% 0% 0%)",
        duration,
        ease: "power3.out",
      },
      atTime
    );
  }

  function sweepHighlighter(tl, markEl, atTime, duration = 0.65) {
    if (!markEl) return;
    gsap.set(markEl, { "--mark-progress": 0 });
    tl.to(markEl, { "--mark-progress": 1, duration, ease: "power2.out" }, atTime);
  }

  function strikeMultiLine(tl, strikeEls, atTime, duration = 0.42) {
    const els = Array.isArray(strikeEls) ? strikeEls : [strikeEls];
    els.forEach((el, idx) => {
      if (!el) return;
      if (el.tagName && el.tagName.toLowerCase() === "line") {
        drawPath(tl, el, atTime + idx * 0.14, duration, "power2.out");
      } else {
        gsap.set(el, { scaleX: 0, transformOrigin: "left center" });
        tl.to(el, { scaleX: 1, duration, ease: "power2.out" }, atTime + idx * 0.14);
      }
    });
  }

  function revealSlide(tl, el, atTime, dir = "up", dur = 0.52, sfxCtx = null, sfxName = null) {
    if (!el) return;
    const init = { opacity: 0 };
    const ease = dir === "pop" ? "back.out(1.32)" : "power3.out";
    if (dir === "left") {
      init.x = -26;
      init.y = 0;
    } else if (dir === "right") {
      init.x = 26;
      init.y = 0;
    } else if (dir === "pop") {
      init.scale = 0.92;
      init.y = 10;
    } else {
      init.y = 16;
      init.clipPath = "inset(0% 0% 100% 0%)";
    }
    gsap.set(el, init);
    if (sfxCtx && sfxName && typeof sfxCtx.sfx === "function") {
      tl.call(() => sfxCtx.sfx(sfxName), null, atTime);
    }
    tl.to(
      el,
      {
        opacity: 1,
        x: 0,
        y: 0,
        scale: 1,
        clipPath: "inset(0% 0% 0% 0%)",
        duration: dur,
        ease,
      },
      atTime
    );
  }

  function focusBand(tl, el, focusStart, focusEnd, opts = {}) {
    if (!el || focusEnd <= focusStart) return;
    const liftY = Number(opts.liftY ?? -3);
    const dimOpacity = Number(opts.dimOpacity ?? 0.84);
    tl.to(
      el,
      {
        y: liftY,
        opacity: 1,
        boxShadow: "0 0 0 2px var(--v-accent), 0 12px 26px var(--v-accent-soft)",
        duration: 0.34,
        ease: "power2.out",
      },
      focusStart
    );
    if (opts.settle !== false) {
      tl.to(
        el,
        {
          y: 0,
          opacity: dimOpacity,
          boxShadow: "0 0 0 0px transparent, 0 0 0 transparent",
          duration: 0.36,
          ease: "power2.inOut",
        },
        Math.max(focusStart + 0.4, focusEnd - 0.08)
      );
    }
  }

  function scheduleFocusSequence(tl, items, sceneEnd = null) {
    if (!Array.isArray(items) || items.length === 0) return;
    items.forEach((item, idx) => {
      if (!item || !item.el) return;
      const at = Number(item.at ?? 0);
      const nextAt = idx + 1 < items.length ? Number(items[idx + 1].at ?? at + 2.5) : null;
      const fEnd = Number(item.focusEnd ?? nextAt ?? (sceneEnd ? sceneEnd - 0.35 : at + 3.0));
      revealSlide(tl, item.el, at, item.dir || "up", item.dur || 0.5, item.ctx, item.sfx);
      if (fEnd > at + 0.55) {
        focusBand(tl, item.el, at + 0.12, fEnd, {
          dimOpacity: item.dimAfter !== false ? 0.86 : 1,
          settle: idx + 1 < items.length || (sceneEnd && sceneEnd - fEnd > 0.6),
        });
      }
    });
    if (sceneEnd && items.length > 1) {
      const lastRestore = Math.max(0.2, sceneEnd - 0.55);
      items.forEach((item) => {
        if (item && item.el) {
          tl.to(item.el, { opacity: 1, y: 0, boxShadow: "0 0 0 0px transparent", duration: 0.3 }, lastRestore);
        }
      });
    }
  }

  function spellLetters(tl, charEls, atTime, stagger = 0.045, sfxCtx = null) {
    const els = Array.isArray(charEls) ? charEls : Array.from(charEls || []);
    if (els.length === 0) return;
    gsap.set(els, { opacity: 0, y: 28, scale: 0.6 });
    if (sfxCtx && typeof sfxCtx.sfx === "function") {
      tl.call(() => sfxCtx.sfx("pop"), null, atTime);
    }
    els.forEach((el, idx) => {
      tl.to(
        el,
        {
          opacity: 1,
          y: 0,
          scale: 1,
          duration: 0.34,
          ease: "back.out(1.7)",
        },
        atTime + idx * stagger
      );
    });
  }

  function microShakeEl(tl, el, atTime, amp = 5, dur = 0.22) {
    if (!el) return;
    const q = dur / 4;
    tl.to(el, { x: -amp, duration: q, ease: "none" }, atTime)
      .to(el, { x: amp, duration: q, ease: "none" }, atTime + q)
      .to(el, { x: -amp * 0.6, duration: q, ease: "none" }, atTime + q * 2)
      .to(el, { x: 0, duration: q, ease: "none" }, atTime + q * 3);
  }

  function collapseTile(tl, el, atTime, dur = 0.26) {
    if (!el) return;
    tl.to(
      el,
      {
        maxWidth: 0,
        opacity: 0,
        scale: 0.2,
        paddingLeft: 0,
        paddingRight: 0,
        marginLeft: 0,
        marginRight: 0,
        borderLeftWidth: 0,
        borderRightWidth: 0,
        duration: dur,
        ease: "power2.in",
      },
      atTime
    );
  }

  function expandTile(tl, el, atTime, dur = 0.36, maxW = 240, padX = 12) {
    if (!el) return;
    gsap.set(el, {
      maxWidth: 0,
      opacity: 0,
      scale: 0.35,
      y: -18,
      paddingLeft: 0,
      paddingRight: 0,
      marginLeft: 0,
      marginRight: 0,
      borderLeftWidth: 0,
      borderRightWidth: 0,
    });
    tl.to(
      el,
      {
        maxWidth: maxW,
        opacity: 1,
        scale: 1,
        y: 0,
        paddingLeft: padX,
        paddingRight: padX,
        borderLeftWidth: 2,
        borderRightWidth: 2,
        duration: dur,
        ease: "back.out(1.85)",
      },
      atTime
    );
  }

  // =========================================================================
  // V7 EDITORIAL MOTION 3-LAYER PRIMITIVES
  // =========================================================================

  /** Layer 1: Natural 3-5 word phrase chunk upward glide + unblur */
  function phraseReveal(tl, chunkEls, atTime, stagger = 0.22, sfxCtx = null) {
    const els = Array.isArray(chunkEls) ? chunkEls : Array.from(chunkEls || []);
    if (els.length === 0) return;
    gsap.set(els, { opacity: 0, y: 10, filter: "blur(4px)" });
    if (sfxCtx && typeof sfxCtx.sfx === "function") {
      tl.call(() => sfxCtx.sfx("pop"), null, atTime);
    }
    els.forEach((el, idx) => {
      tl.to(
        el,
        {
          opacity: 1,
          y: 0,
          filter: "blur(0px)",
          duration: 0.42,
          ease: "power3.out",
        },
        atTime + idx * stagger
      );
    });
  }

  /** Layer 2: Softly dim context chunks and scale target focus word (1.06) */
  function focusDim(tl, dimEls, focusEl, atTime, dur = 0.26, dimOpacity = 0.28) {
    const dims = Array.isArray(dimEls) ? dimEls : Array.from(dimEls || []);
    if (dims.length > 0) {
      tl.to(dims, { opacity: dimOpacity, scale: 1, duration: dur, ease: "power2.out" }, atTime);
    }
    if (focusEl) {
      tl.to(focusEl, { opacity: 1, scale: 1.06, duration: dur, ease: "power2.out" }, atTime);
    }
  }

  /** Restore all elements to full clarity after surgical dissection */
  function restoreFocus(tl, allEls, atTime, dur = 0.3) {
    const els = Array.isArray(allEls) ? allEls : Array.from(allEls || []);
    if (els.length > 0) {
      tl.to(els, { opacity: 1, scale: 1, duration: dur, ease: "power2.out" }, atTime);
    }
  }

  /** Layer 3A: Letter swap / insert / suffix replace with smooth layout glide */
  function letterSwapGlide(tl, wrongGroup, strikeLine, rightGroup, atTime, sfxCtx = null) {
    if (wrongGroup) {
      if (sfxCtx && typeof sfxCtx.sfx === "function") {
        tl.call(() => sfxCtx.sfx("cross"), null, atTime);
      }
      tl.to(
        wrongGroup,
        {
          scale: 1.15,
          color: "var(--v-danger)",
          duration: 0.16,
          ease: "power2.out",
        },
        atTime
      );
      if (strikeLine) {
        drawPath(tl, strikeLine, atTime + 0.06, 0.2, "power2.out", 140);
      }
      tl.to(
        wrongGroup,
        {
          y: 12,
          opacity: 0,
          maxWidth: 0,
          paddingLeft: 0,
          paddingRight: 0,
          marginLeft: 0,
          marginRight: 0,
          borderLeftWidth: 0,
          borderRightWidth: 0,
          duration: 0.28,
          ease: "power2.in",
        },
        atTime + 0.24
      );
    }
    if (rightGroup) {
      const insAt = atTime + (wrongGroup ? 0.28 : 0.02);
      gsap.set(rightGroup, { maxWidth: 0, opacity: 0, y: -10, scale: 0.92 });
      tl.to(
        rightGroup,
        {
          maxWidth: 340,
          opacity: 1,
          y: 0,
          scale: 1,
          paddingLeft: 8,
          paddingRight: 8,
          borderLeftWidth: 1.5,
          borderRightWidth: 1.5,
          duration: 0.38,
          ease: "power3.out",
        },
        insAt
      );
      if (sfxCtx && typeof sfxCtx.sfx === "function") {
        tl.call(() => sfxCtx.sfx("correct"), null, insAt + 0.06);
      }
    }
  }

  /** Layer 3B: Morpheme fusion & K-P-T-S melting / locking */
  function morphMelt(tl, opts, atTime, mode = "morph_melt", sfxCtx = null) {
    const { prefixEl, headEl, vowelEl, tailEl, lockEl, resultEl } = opts || {};
    if (vowelEl) {
      tl.to(
        vowelEl,
        {
          scale: 1.16,
          color: "var(--v-accent)",
          backgroundColor: "var(--v-accent-soft)",
          borderColor: "var(--v-accent)",
          duration: 0.22,
          ease: "power2.out",
        },
        atTime
      );
    }
    if (mode === "morph_melt" && headEl) {
      if (sfxCtx && typeof sfxCtx.sfx === "function") {
        tl.call(() => sfxCtx.sfx("cross"), null, atTime + 0.14);
      }
      tl.to(
        headEl,
        {
          color: "var(--v-danger)",
          backgroundColor: "var(--v-danger-bg)",
          scale: 0.45,
          opacity: 0,
          maxWidth: 0,
          paddingLeft: 0,
          paddingRight: 0,
          marginLeft: 0,
          marginRight: 0,
          borderLeftWidth: 0,
          borderRightWidth: 0,
          duration: 0.32,
          ease: "power2.in",
        },
        atTime + 0.18
      );
    } else if (lockEl) {
      if (sfxCtx && typeof sfxCtx.sfx === "function") {
        tl.call(() => sfxCtx.sfx("correct"), null, atTime + 0.18);
      }
      gsap.set(lockEl, { autoAlpha: 0, scale: 0.5 });
      tl.to(lockEl, { autoAlpha: 1, scale: 1, duration: 0.3, ease: "back.out(1.7)" }, atTime + 0.18);
    }
    if (resultEl) {
      const resAt = atTime + 0.42;
      if (sfxCtx && typeof sfxCtx.sfx === "function") {
        tl.call(() => sfxCtx.sfx("correct"), null, resAt);
      }
      gsap.set(resultEl, { opacity: 0, y: 6, scale: 0.9 });
      tl.to(resultEl, { opacity: 1, y: 0, scale: 1, duration: 0.34, ease: "power3.out" }, resAt);
    }
    if (prefixEl && tailEl) {
      tl.to([prefixEl, tailEl], { borderColor: "var(--v-correct)", duration: 0.3 }, atTime + 0.42);
    }
  }

  /** V8 Pillar 1: Split text into kerning-safe .sp-word > .sp-char spans and animate organically */
  function splitTextToWordChars(el) {
    if (!el) return [];
    const existing = el.querySelectorAll(".sp-char");
    if (existing.length > 0) return Array.from(existing);
    const raw = (el.textContent || "").trim();
    if (!raw) return [];
    el.textContent = "";
    const chars = [];
    const words = raw.split(/\s+/);
    words.forEach((word, wIdx) => {
      const wSpan = document.createElement("span");
      wSpan.className = "sp-word";
      for (const ch of Array.from(word)) {
        const cSpan = document.createElement("span");
        cSpan.className = "sp-char";
        cSpan.textContent = ch;
        wSpan.appendChild(cSpan);
        chars.push(cSpan);
      }
      el.appendChild(wSpan);
      if (wIdx < words.length - 1) {
        el.appendChild(document.createTextNode(" "));
      }
    });
    return chars;
  }

  function revealLetters(tl, target, atTime, opts = {}) {
    if (!target || !tl) return [];
    const els = Array.isArray(target) ? target : [target];
    const isSentence = opts.mode === "sentence";
    const stagger = opts.stagger ?? (isSentence ? 0.014 : 0.032);
    const duration = opts.duration ?? (isSentence ? 0.24 : 0.32);
    const ease = opts.ease ?? (isSentence ? "power3.out" : "back.out(1.65)");
    const fromY = opts.y ?? (isSentence ? 8 : 20);
    const fromScale = opts.scale ?? (isSentence ? 0.96 : 0.72);
    const useBlur = opts.blur ?? !isSentence;

    const allChars = [];
    els.forEach((el) => {
      if (!el) return;
      allChars.push(...splitTextToWordChars(el));
    });
    if (allChars.length === 0) return [];

    // Cap total stagger window on very long headlines/sentences so text settles within speech cadence
    const maxWindow = isSentence ? 0.95 : 0.72;
    const effStagger = allChars.length > 1 ? Math.min(stagger, maxWindow / allChars.length) : stagger;

    const initVars = {
      display: "inline-block",
      opacity: 0,
      y: fromY,
      scale: fromScale,
    };
    if (useBlur) initVars.filter = "blur(3px)";
    gsap.set(allChars, initVars);

    const toVars = {
      opacity: 1,
      y: 0,
      scale: 1,
      duration,
      stagger: effStagger,
      ease,
    };
    if (useBlur) toVars.filter = "blur(0px)";
    tl.to(allChars, toVars, atTime);
    return allChars;
  }

  /** V8 Pillar 1: Hero Letter Surgery (enlarge danger + micro-shake + SVG stroke strike + spark + drop-out + spring pop-in + pill) */
  function heroLetterOp(tl, opts, atTime, mode = "char_swap", sfxCtx = null) {
    if (!tl || !opts) return;
    const {
      wrongGroup,
      rightGroup,
      strikeEl,
      pillEl,
      overlaySvg,
      burstX = 0,
      burstY = 0,
    } = opts;

    if (wrongGroup) {
      gsap.set(wrongGroup, { display: "inline-flex", transformOrigin: "center center" });
      tl.to(
        wrongGroup,
        {
          scale: 1.3,
          color: "var(--v-danger)",
          backgroundColor: "var(--v-danger-bg)",
          borderColor: "var(--v-danger)",
          duration: 0.16,
          ease: "power2.out",
        },
        atTime
      );
      microShakeEl(tl, wrongGroup, atTime + 0.06, 3, 0.2);

      if (strikeEl) {
        if (strikeEl.tagName && strikeEl.tagName.toLowerCase() !== "span") {
          drawPath(tl, strikeEl, atTime + 0.14, 0.22, "power2.out");
        } else {
          gsap.set(strikeEl, { scaleX: 0, transformOrigin: "left center" });
          tl.to(strikeEl, { scaleX: 1, duration: 0.22, ease: "power2.out" }, atTime + 0.14);
        }
      }
      if (overlaySvg) {
        sparkBurst(tl, overlaySvg, burstX, burstY, "var(--v-danger)", atTime + 0.16, 6, 26);
      }
      if (sfxCtx && typeof sfxCtx.sfx === "function") {
        tl.call(() => sfxCtx.sfx("cross"), null, atTime + 0.14);
      }

      if (mode !== "keep_wrong") {
        tl.to(
          wrongGroup,
          {
            y: 26,
            opacity: 0,
            scale: 0.65,
            maxWidth: 0,
            paddingLeft: 0,
            paddingRight: 0,
            marginLeft: 0,
            marginRight: 0,
            borderLeftWidth: 0,
            borderRightWidth: 0,
            duration: 0.26,
            ease: "power2.in",
          },
          atTime + 0.3
        );
      }
    }

    if (rightGroup) {
      const insAt = atTime + (wrongGroup ? 0.36 : 0.04);
      gsap.set(rightGroup, {
        display: "inline-flex",
        maxWidth: 0,
        opacity: 0,
        y: -24,
        scale: 1.25,
        transformOrigin: "center center",
      });
      tl.to(
        rightGroup,
        {
          maxWidth: 360,
          opacity: 1,
          y: 0,
          scale: 1,
          paddingLeft: 8,
          paddingRight: 8,
          borderLeftWidth: 1.5,
          borderRightWidth: 1.5,
          duration: 0.38,
          ease: "back.out(1.9)",
        },
        insAt
      );
      if (overlaySvg) {
        sparkBurst(tl, overlaySvg, burstX, burstY, "var(--v-correct)", insAt + 0.14, 6, 28);
      }
      if (sfxCtx && typeof sfxCtx.sfx === "function") {
        tl.call(() => sfxCtx.sfx("correct"), null, insAt + 0.08);
      }
    }

    if (pillEl) {
      const pillAt = atTime + (wrongGroup ? 0.52 : 0.22);
      gsap.set(pillEl, { autoAlpha: 0, y: 6, scale: 0.84 });
      tl.to(pillEl, { autoAlpha: 1, y: 0, scale: 1, duration: 0.28, ease: "back.out(1.7)" }, pillAt);
    }
  }

  /** V8 Pillar 2: Unified Audio-Synced Visual Spotlight (HTML or SVG <g data-part>) */
  function highlightTarget(tl, targetEl, siblingEls = [], atTime, endTime = null, opts = {}) {
    if (!tl || !targetEl) return;
    const tone = opts.tone || "accent";
    const scaleVal = opts.scale ?? 1.06;
    const dimOpacity = opts.dimOpacity ?? 0.28;
    const isSvg = targetEl instanceof SVGElement;
    const colorVar =
      tone === "correct"
        ? "var(--v-correct)"
        : tone === "danger"
        ? "var(--v-danger)"
        : tone === "warn"
        ? "var(--v-warn)"
        : "var(--v-accent)";

    const targetTo = {
      opacity: 1,
      scale: scaleVal,
      duration: 0.26,
      ease: "power2.out",
    };
    if (isSvg) {
      gsap.set(targetEl, { transformBox: "fill-box", transformOrigin: "center center" });
    } else if (!opts.skipBorderGlow) {
      targetTo.borderColor = colorVar;
      targetTo.boxShadow = `0 10px 26px rgba(15, 23, 42, 0.10), 0 0 0 2px ${colorVar}`;
    }

    tl.to(targetEl, targetTo, atTime);
    if (opts.markEl) {
      sweepHighlighter(tl, opts.markEl, atTime + 0.02, opts.markDuration ?? 0.48);
    }

    const validSibs = (siblingEls || []).filter((s) => s && s !== targetEl);
    if (validSibs.length > 0) {
      tl.to(validSibs, { opacity: dimOpacity, scale: 0.99, duration: 0.24, ease: "power2.out" }, atTime);
    }

    if (endTime !== null && endTime > atTime + 0.35 && !opts.keepFocused) {
      const resetTarget = { scale: 1, opacity: 1, duration: 0.28, ease: "power2.inOut" };
      if (!isSvg && !opts.skipBorderGlow) {
        resetTarget.boxShadow = "0 0 0 0 rgba(0,0,0,0)";
      }
      tl.to(targetEl, resetTarget, endTime);
      if (validSibs.length > 0) {
        tl.to(validSibs, { opacity: 1, scale: 1, duration: 0.28, ease: "power2.inOut" }, endTime);
      }
    }
  }

  /** V8 Pillar 2: Word-Synced Active Sentence Reading with wavy SVG underline on error tokens */
  function activeWordSweep(tl, wordItems = [], sfxCtx = null) {
    if (!tl || !Array.isArray(wordItems) || wordItems.length === 0) return;
    wordItems.forEach((item) => {
      if (!item || !item.el) return;
      const tStart = Number(item.start ?? 0);
      const tEnd = Math.max(tStart + 0.18, Number(item.end ?? tStart + 0.32));
      const el = item.el;
      if (item.isWrong) {
        tl.to(
          el,
          {
            color: "var(--v-danger)",
            backgroundColor: "var(--v-danger-bg)",
            borderRadius: "6px",
            scale: 1.07,
            duration: 0.16,
            ease: "power2.out",
          },
          tStart
        );
        if (item.waveEl) {
          drawPath(tl, item.waveEl, tStart + 0.04, 0.24, "power2.out");
        }
        if (sfxCtx && typeof sfxCtx.sfx === "function" && item.playSfx) {
          tl.call(() => sfxCtx.sfx("cross"), null, tStart + 0.04);
        }
        tl.to(el, { scale: 1.0, duration: 0.22, ease: "power2.inOut" }, tEnd + 0.18);
      } else if (item.isRight) {
        tl.to(
          el,
          {
            color: "var(--v-correct)",
            backgroundColor: "var(--v-correct-bg)",
            borderRadius: "6px",
            scale: 1.06,
            duration: 0.16,
            ease: "power2.out",
          },
          tStart
        );
        if (item.markEl) {
          sweepHighlighter(tl, item.markEl, tStart + 0.02, Math.max(0.22, tEnd - tStart));
        }
        tl.to(el, { scale: 1.0, duration: 0.22, ease: "power2.inOut" }, tEnd + 0.15);
      } else {
        tl.to(
          el,
          {
            color: "var(--v-accent)",
            backgroundColor: "var(--v-accent-soft)",
            borderRadius: "5px",
            duration: 0.12,
            ease: "power1.out",
          },
          tStart
        );
        tl.to(
          el,
          {
            color: "var(--v-ink)",
            backgroundColor: "transparent",
            duration: 0.18,
            ease: "power1.in",
          },
          tEnd + 0.08
        );
      }
    });
  }

  window.SkolAceMotionKit = {
    svgEl,
    prepDraw,
    drawPath,
    marchingDash,
    ambientFloat,
    attachCameraRig,
    shakeCamera,
    sparkBurst,
    springSwing,
    pulseHalo,
    revealMaskText,
    revealSlide,
    focusBand,
    scheduleFocusSequence,
    sweepHighlighter,
    strikeMultiLine,
    spellLetters,
    microShakeEl,
    collapseTile,
    expandTile,
    phraseReveal,
    focusDim,
    restoreFocus,
    letterSwapGlide,
    morphMelt,
    splitTextToWordChars,
    revealLetters,
    heroLetterOp,
    highlightTarget,
    activeWordSweep,
  };
})();

/**
 * SkolAce V9 Live-Writing & Sync Engine (writing_kit.js)
 * - Deterministic Word-Time Resolver (createSyncClock)
 * - Live Ink-Writing (left-to-right clip reveal + gliding ink nib cursor)
 * - SVG Stroke Draw-On (100% scrubbable backward/forward)
 * - Active Vocal Highlight & SVG Part Spotlight
 * - Progressive Slot Reservation (reserveGrid — 0px layout shift)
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

  function htmlEl(tag, attrs = {}, children = null) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v !== null && v !== undefined) node.setAttribute(k, String(v));
    }
    if (Array.isArray(children)) {
      children.forEach((ch) => {
        if (ch === null || ch === undefined) return;
        node.appendChild(typeof ch === "string" ? document.createTextNode(ch) : ch);
      });
    } else if (children !== null && children !== undefined) {
      if (typeof children === "string" || typeof children === "number") {
        node.textContent = String(children);
      } else {
        node.appendChild(children);
      }
    }
    return node;
  }

  function normalizeToken(str) {
    return String(str || "")
      .toLowerCase()
      .normalize("NFKD")
      .replace(/[^a-z0-9]+/g, "");
  }

  function tokenizePhrase(phrase) {
    return String(phrase || "")
      .trim()
      .split(/\s+/)
      .map(normalizeToken)
      .filter(Boolean);
  }

  /**
   * 1. Deterministic Word-Time Resolver
   * Resolves every animation cue directly against timeline.json words[].
   */
  function createSyncClock(timeline) {
    const blocks = Array.isArray(timeline?.blocks) ? timeline.blocks : [];
    const allWords = [];
    const blockWordsMap = new Map();

    blocks.forEach((blk) => {
      const bId = String(blk.id || "");
      const list = [];
      (blk.words || []).forEach((w, idx) => {
        const entry = {
          blockId: bId,
          word: String(w.word || ""),
          norm: normalizeToken(w.word),
          start: Number(w.start || 0),
          end: Number(w.end || 0),
          blockWordIdx: idx,
          globalIdx: allWords.length,
        };
        allWords.push(entry);
        list.push(entry);
      });
      blockWordsMap.set(bId, list);
    });

    const stats = {
      totalQueries: 0,
      exactHits: 0,
      fuzzyFallbacks: 0,
      misses: 0,
      details: [],
    };

    function searchInPool(pool, tokens, occurrence) {
      if (tokens.length === 0 || pool.length < tokens.length) return null;
      const matches = [];
      for (let i = 0; i <= pool.length - tokens.length; i++) {
        let ok = true;
        for (let j = 0; j < tokens.length; j++) {
          if (pool[i + j].norm !== tokens[j]) {
            ok = false;
            break;
          }
        }
        if (ok) {
          matches.push({
            start: pool[i].start,
            end: pool[i + tokens.length - 1].end,
            words: pool.slice(i, i + tokens.length),
            blockId: pool[i].blockId,
            matched: true,
          });
        }
      }
      if (matches.length >= occurrence) {
        return matches[occurrence - 1];
      }
      return null;
    }

    function fuzzySearchInPool(pool, tokens, occurrence) {
      if (tokens.length === 0 || pool.length === 0) return null;
      // Try matching all key tokens (length >= 3) in close proximity
      const keyToks = tokens.filter((t) => t.length >= 3);
      const anchorTok = keyToks[0] || tokens[0];
      const candidates = [];
      for (let i = 0; i < pool.length; i++) {
        if (pool[i].norm === anchorTok || (anchorTok.length >= 4 && pool[i].norm.includes(anchorTok))) {
          const endIdx = Math.min(pool.length - 1, i + tokens.length - 1);
          candidates.push({
            start: pool[i].start,
            end: pool[endIdx].end,
            words: pool.slice(i, endIdx + 1),
            blockId: pool[i].blockId,
            matched: true,
            fuzzy: true,
          });
        }
      }
      if (candidates.length >= occurrence) {
        return candidates[occurrence - 1];
      }
      return null;
    }

    function wordSpan(phrase, occurrence = 1, opts = {}) {
      stats.totalQueries += 1;
      const tokens = tokenizePhrase(phrase);
      const pool = opts.blockId && blockWordsMap.has(opts.blockId)
        ? blockWordsMap.get(opts.blockId)
        : allWords;

      const exact = searchInPool(pool, tokens, occurrence);
      if (exact) {
        stats.exactHits += 1;
        return exact;
      }

      const fuzzy = fuzzySearchInPool(pool, tokens, occurrence);
      if (fuzzy) {
        stats.fuzzyFallbacks += 1;
        stats.details.push({ type: "fuzzy", phrase, occurrence, blockId: opts.blockId || null, resolved: fuzzy.start });
        console.warn(`[SyncClock] Fuzzy match used for '${phrase}' (occ=${occurrence}, block=${opts.blockId || "global"}) -> ${fuzzy.start}s`);
        return fuzzy;
      }

      stats.misses += 1;
      stats.details.push({ type: "miss", phrase, occurrence, blockId: opts.blockId || null });
      console.warn(`[SyncClock] Missing word match for '${phrase}' (occ=${occurrence}, block=${opts.blockId || "global"})`);
      const fallbackStart = pool.length > 0 ? pool[0].start : 0;
      return {
        start: fallbackStart,
        end: fallbackStart + 0.5,
        words: [],
        blockId: opts.blockId || null,
        matched: false,
      };
    }

    function atWord(phrase, occurrence = 1, leadSec = -0.18, opts = {}) {
      const span = wordSpan(phrase, occurrence, opts);
      return Math.max(0, Number((span.start + leadSec).toFixed(3)));
    }

    function blockSpan(blockId) {
      const blk = blocks.find((b) => b.id === blockId);
      if (!blk) return { start: 0, end: 0, words: [] };
      return {
        start: Number(blk.start || 0),
        end: Number(blk.end || 0),
        words: blk.words || [],
      };
    }

    /**
     * Resolve an ordered word array from a full contiguous sentence/phrase so
     * repeated words (e.g. "yang", "ini", "kata") never match an earlier sentence.
     */
    function phraseWordSpans(phrase, occurrence = 1, opts = {}) {
      const tokens = tokenizePhrase(phrase);
      const pool = opts.blockId && blockWordsMap.has(opts.blockId)
        ? blockWordsMap.get(opts.blockId)
        : allWords;

      const exact = searchInPool(pool, tokens, occurrence);
      if (exact && exact.matched && Array.isArray(exact.words) && exact.words.length === tokens.length) {
        stats.totalQueries += 1;
        stats.exactHits += 1;
        return exact.words;
      }

      // Monotonic fallback: advance cursor forward through pool in order
      let cursor = 0;
      return tokens.map((tok) => {
        for (let i = cursor; i < pool.length; i++) {
          if (pool[i].norm === tok) {
            cursor = i + 1;
            return pool[i];
          }
        }
        return wordSpan(tok, 1, opts);
      });
    }

    return {
      atWord,
      wordSpan,
      phraseWordSpans,
      blockSpan,
      getStats: () => ({
        totalQueries: stats.totalQueries,
        exactHits: stats.exactHits,
        fuzzyFallbacks: stats.fuzzyFallbacks,
        misses: stats.misses,
        details: [...stats.details],
      }),
    };
  }

  /**
   * 2. Live Ink-Writing (Clip-Path Left-to-Right + Gliding Ink Nib Cursor)
   * Preserves whole words so lines never split mid-word.
   */
  function buildInkWords(el, rawText, opts = {}) {
    if (!el) return [];
    const text = String(rawText ?? el.textContent ?? "").trim();
    el.textContent = "";
    el.classList.add("sp-ink-line");

    const tokens = text.split(/\s+/).filter(Boolean);
    const wordObjs = [];

    tokens.forEach((tok, idx) => {
      const wrap = htmlEl("span", { class: "sp-ink-word" });
      const inner = htmlEl("span", { class: "sp-ink-glyphs" }, tok);
      const nib = htmlEl("span", { class: "sp-ink-nib", "aria-hidden": "true" });

      if (opts.highlightWords && opts.highlightWords[tok]) {
        wrap.classList.add(opts.highlightWords[tok]);
      }

      wrap.appendChild(inner);
      wrap.appendChild(nib);
      el.appendChild(wrap);
      if (idx < tokens.length - 1) {
        el.appendChild(document.createTextNode(" "));
      }

      gsap.set(inner, { clipPath: "inset(0 100% 0 0)", opacity: 0 });
      gsap.set(nib, { autoAlpha: 0, left: "0%" });

      wordObjs.push({ wrap, inner, nib, text: tok });
    });

    return wordObjs;
  }

  function writeText(tl, el, atTime, opts = {}) {
    if (!tl || !el) return [];
    const text = opts.text !== undefined ? opts.text : el.textContent;
    const wordObjs = buildInkWords(el, text, opts);
    if (wordObjs.length === 0) return [];

    const totalDur = Math.max(0.24, Number(opts.duration ?? Math.min(1.6, Math.max(0.32, wordObjs.length * 0.14))));
    const perWordSpan = totalDur / wordObjs.length;
    const wordDur = Math.max(0.16, Math.min(0.42, perWordSpan * 1.15));

    wordObjs.forEach((wo, idx) => {
      const wStart = atTime + idx * perWordSpan;
      const wEnd = wStart + wordDur;
      tl.set(wo.inner, { opacity: 1 }, wStart)
        .fromTo(
          wo.inner,
          { clipPath: "inset(0 100% 0 0)" },
          { clipPath: "inset(0 0% 0 0)", duration: wordDur, ease: "power1.out" },
          wStart
        )
        .set(wo.nib, { autoAlpha: 1, left: "0%" }, wStart)
        .to(wo.nib, { left: "100%", duration: wordDur, ease: "power1.out" }, wStart)
        .set(wo.nib, { autoAlpha: 0 }, wEnd + 0.02);
    });

    return wordObjs;
  }

  /**
   * Write a pre-timed sequence of segments/words locked to exact timeline.json word timestamps.
   * Each item: { text, start, end, className?, tone?, mark? }
   */
  function writeWordSequence(tl, containerEl, items, opts = {}) {
    if (!tl || !containerEl || !Array.isArray(items)) return [];
    containerEl.textContent = "";
    containerEl.classList.add("sp-ink-line");

    const built = [];
    items.forEach((it, idx) => {
      const wrap = htmlEl("span", {
        class: `sp-ink-word sp-seq-tok ${it.className || ""}`.trim(),
        ...(it.id ? { id: it.id } : {}),
        ...(it.dataRole ? { "data-role": it.dataRole } : {}),
      });
      const inner = htmlEl("span", { class: "sp-ink-glyphs" }, it.text);
      const nib = htmlEl("span", { class: "sp-ink-nib", "aria-hidden": "true" });

      wrap.appendChild(inner);
      wrap.appendChild(nib);
      containerEl.appendChild(wrap);
      if (idx < items.length - 1 && it.noSpace !== true) {
        containerEl.appendChild(document.createTextNode(" "));
      }

      const start = Math.max(0, Number(it.start) + Number(opts.leadSec ?? -0.18));
      const dur = Math.max(0.16, Math.min(0.55, Number(it.end || it.start + 0.25) - Number(it.start) + 0.14));

      gsap.set(inner, { clipPath: "inset(0 100% 0 0)", opacity: 0 });
      gsap.set(nib, { autoAlpha: 0, left: "0%" });

      tl.set(inner, { opacity: 1 }, start)
        .fromTo(
          inner,
          { clipPath: "inset(0 100% 0 0)" },
          { clipPath: "inset(0 0% 0 0)", duration: dur, ease: "power1.out" },
          start
        )
        .set(nib, { autoAlpha: 1, left: "0%" }, start)
        .to(nib, { left: "100%", duration: dur, ease: "power1.out" }, start)
        .set(nib, { autoAlpha: 0 }, start + dur + 0.02);

      if (it.vocalMark) {
        wrap.classList.add("sp-vocal-mark");
        gsap.set(wrap, { "--mark-progress": 0 });
        tl.fromTo(
          wrap,
          { "--mark-progress": 0 },
          { "--mark-progress": 1, duration: Math.max(0.18, dur * 0.85), ease: "power2.out" },
          Math.max(0, Number(it.start))
        );
      }

      built.push({ wrap, inner, nib, item: it });
    });

    return built;
  }

  /**
   * Scrub-safe SVG stroke draw-on animation (never loses strokeDasharray on backward scrub).
   */
  function computeSvgLength(el) {
    if (!el) return 400;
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
    }
    try {
      if (typeof el.getTotalLength === "function") {
        const len = el.getTotalLength();
        if (Number.isFinite(len) && len > 1) return Math.ceil(len) + 4;
      }
    } catch {
      // ignore detached
    }
    return 600;
  }

  function drawSvgStroke(tl, el, atTime, duration = 0.55, ease = "power2.out", customLen = null) {
    if (!tl || !el) return;
    const len = customLen || computeSvgLength(el);
    gsap.set(el, { strokeDasharray: len, strokeDashoffset: len });
    tl.fromTo(
      el,
      { strokeDashoffset: len },
      { strokeDashoffset: 0, duration, ease },
      atTime
    );
  }

  /**
   * 3. Active Vocal Highlight (Stabilo sweep + accent underline)
   */
  function vocalHighlight(tl, el, start, end, opts = {}) {
    if (!tl || !el) return;
    el.classList.add("sp-vocal-mark");
    if (opts.tone === "correct") el.classList.add("is-tone-correct");
    else if (opts.tone === "danger") el.classList.add("is-tone-danger");

    const dur = Math.max(0.18, Math.min(0.45, (end - start) * 0.8));
    gsap.set(el, { "--mark-progress": 0 });
    tl.fromTo(
      el,
      { "--mark-progress": 0 },
      { "--mark-progress": 1, duration: dur, ease: "power2.out" },
      start
    );

    if (opts.fadeAfter && end > start + 0.25) {
      tl.to(el, { "--mark-progress": 0.25, duration: 0.25, ease: "power2.inOut" }, end + 0.12);
    }
  }

  /**
   * SVG Part Spotlight: active <g data-part="..."> glows & scales 1.05, siblings dim to 0.35
   */
  function svgPartSpotlight(tl, targetEl, siblingEls, start, end = null, opts = {}) {
    if (!tl || !targetEl) return;
    const dimOpacity = Number(opts.dimOpacity ?? 0.35);
    const scale = Number(opts.scale ?? 1.05);
    const isSvg = targetEl instanceof SVGElement;

    if (isSvg) {
      gsap.set(targetEl, { transformBox: "fill-box", transformOrigin: "center center" });
    }

    const activeVars = {
      opacity: 1,
      scale,
      duration: 0.26,
      ease: "power2.out",
    };
    if (opts.glow !== false) {
      if (isSvg) {
        activeVars.filter = "var(--v-neon-glow)";
      } else {
        const col =
          opts.tone === "correct"
            ? "var(--v-correct)"
            : opts.tone === "danger"
            ? "var(--v-danger)"
            : "var(--v-accent)";
        activeVars.borderColor = col;
        activeVars.boxShadow = `0 10px 26px rgba(15, 23, 42, 0.10), 0 0 0 2px ${col}`;
      }
    }

    tl.to(targetEl, activeVars, start);

    const sibs = (siblingEls || []).filter((s) => s && s !== targetEl);
    if (sibs.length > 0) {
      sibs.forEach((s) => {
        if (s instanceof SVGElement) {
          gsap.set(s, { transformBox: "fill-box", transformOrigin: "center center" });
        }
      });
      tl.to(sibs, { opacity: dimOpacity, scale: 0.99, duration: 0.24, ease: "power2.out" }, start);
    }

    if (end !== null && end > start + 0.3 && !opts.keep) {
      const resetVars = { opacity: 1, scale: 1, duration: 0.25, ease: "power2.inOut" };
      if (!isSvg && opts.glow !== false) {
        resetVars.boxShadow = "0 0 0 0 rgba(0,0,0,0)";
      }
      tl.to(targetEl, resetVars, end);
      if (sibs.length > 0) {
        tl.to(sibs, { opacity: 1, scale: 1, duration: 0.25, ease: "power2.inOut" }, end);
      }
    }
  }

  /**
   * 4. Progressive Slot Reservation (reserveGrid)
   * All slots exist in fixed CSS grid from t=0 with visibility: hidden; opacity: 0.
   * Revealing any slot never shifts sibling coordinates.
   */
  function reserveGrid(containerEl, slotDefs, opts = {}) {
    const gridEl = htmlEl("div", {
      class: `sp-reserved-grid ${opts.className || ""}`.trim(),
      ...(opts.id ? { id: opts.id } : {}),
    });
    if (opts.columns) {
      gridEl.style.gridTemplateColumns = opts.columns;
    }
    if (opts.rows) {
      gridEl.style.gridTemplateRows = opts.rows;
    }
    if (opts.gap) {
      gridEl.style.gap = opts.gap;
    }

    const slots = (slotDefs || []).map((def, idx) => {
      const slot = htmlEl("div", {
        class: `sp-reserved-slot ${def.className || ""}`.trim(),
        ...(def.id ? { id: def.id } : {}),
        "data-slot-idx": String(idx),
      });
      gsap.set(slot, { autoAlpha: 0, y: opts.fromY ?? 10 });
      gridEl.appendChild(slot);
      return slot;
    });

    if (containerEl) containerEl.appendChild(gridEl);

    return {
      gridEl,
      slots,
      revealSlot(tl, idx, atTime, dur = 0.36) {
        const s = slots[idx];
        if (!s) return;
        tl.to(s, { autoAlpha: 1, y: 0, duration: dur, ease: "power2.out" }, atTime);
      },
      focusSlot(tl, idx, start, end = null, focusOpts = {}) {
        const s = slots[idx];
        if (!s) return;
        const sibs = slots.filter((x, i) => i !== idx && focusOpts.onlyVisible !== true);
        svgPartSpotlight(tl, s, focusOpts.siblings || sibs, start, end, focusOpts);
      },
      dimSlot(tl, idx, atTime, opacity = 0.42) {
        const s = slots[idx];
        if (!s) return;
        tl.to(s, { opacity, scale: 1, boxShadow: "0 0 0 0 rgba(0,0,0,0)", duration: 0.26, ease: "power2.out" }, atTime);
      },
      restoreAll(tl, atTime) {
        tl.to(slots, { autoAlpha: 1, opacity: 1, scale: 1, boxShadow: "0 0 0 0 rgba(0,0,0,0)", duration: 0.28, ease: "power2.out" }, atTime);
      },
    };
  }

  window.SkolAceWritingKit = {
    svgEl,
    htmlEl,
    createSyncClock,
    writeText,
    writeWordSequence,
    drawSvgStroke,
    vocalHighlight,
    svgPartSpotlight,
    reserveGrid,
  };
})();

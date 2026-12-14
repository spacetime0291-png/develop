/**
 * SkolAce Data-Driven Motion Lesson Templates (V5+ Living Motion & Multi-Part SVG Props)
 * Hybrid SVG + HTML Flexbox inside 1280x720 Virtual Stage (.sp-active-zone: x=40..1240, y=72..585)
 *
 * Consumes:
 *  - window.SkolAceMotionKit (camera rig, drawPath, marchingDash, ambientFloat, sparkBurst, springSwing, revealMaskText, sweepHighlighter, strikeMultiLine)
 *  - window.SkolAceSvgProps  (28 multi-part acting SVG props using 100% var(--v-*) tokens)
 */

(function () {
  "use strict";

  const MK = () => window.SkolAceMotionKit;
  const SP = () => window.SkolAceSvgProps;

  function htmlEl(tag, attrs = {}, children = null) {
    const node = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v === null || v === undefined) continue;
      if (k === "class") node.className = String(v);
      else if (k === "html") node.innerHTML = String(v);
      else node.setAttribute(k, String(v));
    }
    if (typeof children === "string") {
      node.textContent = children;
    } else if (Array.isArray(children)) {
      children.forEach((c) => {
        if (c) node.appendChild(c);
      });
    } else if (children instanceof Node) {
      node.appendChild(children);
    }
    return node;
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatRichText(str) {
    const safe = escapeHtml(str);
    return safe
      .replace(/\*([^*\n]+)\*/g, "<em>$1</em>")
      .replace(/`([^`\n]+)`/g, "<code>$1</code>");
  }

  function renderKatex(container, latex, displayMode = true) {
    if (!container) return;
    const tex = String(latex || "").trim();
    container.classList.add("sp-katex");
    if (window.katex && typeof window.katex.render === "function") {
      try {
        window.katex.render(tex, container, {
          displayMode: Boolean(displayMode),
          throwOnError: false,
          strict: false,
        });
        return;
      } catch {
        // Fallback below
      }
    }
    container.textContent = tex;
    container.classList.add("sp-katex-fallback");
  }

  function autoFitSvgBoxes(rootEl) {
    if (!rootEl) return;
    const padX = 14;
    const padY = 8;
    const groups = rootEl.querySelectorAll('[data-autofit="1"]');

    groups.forEach((grp) => {
      const rect = grp.querySelector('[data-autofit-rect="1"]');
      const texts = grp.querySelectorAll("text");
      if (!rect || !texts.length) return;

      let minX = Infinity;
      let minY = Infinity;
      let maxX = -Infinity;
      let maxY = -Infinity;

      texts.forEach((t) => {
        if (t.dataset.autofitIgnore === "1") return;
        try {
          const bb = t.getBBox();
          if (bb.width === 0 && bb.height === 0) return;
          if (bb.x < minX) minX = bb.x;
          if (bb.y < minY) minY = bb.y;
          if (bb.x + bb.width > maxX) maxX = bb.x + bb.width;
          if (bb.y + bb.height > maxY) maxY = bb.y + bb.height;
        } catch {
          // Ignore unrendered text elements
        }
      });

      if (!Number.isFinite(minX)) return;

      const padLeft = grp.dataset.padLeft ? parseFloat(grp.dataset.padLeft) : padX;
      const padRight = grp.dataset.padRight ? parseFloat(grp.dataset.padRight) : padX;
      const newX = minX - padLeft;
      const newY = minY - padY;
      const newW = maxX - minX + padLeft + padRight;
      const newH = maxY - minY + padY * 2;

      rect.setAttribute("x", newX.toFixed(1));
      rect.setAttribute("y", newY.toFixed(1));
      rect.setAttribute("width", newW.toFixed(1));
      rect.setAttribute("height", newH.toFixed(1));

      if (rect.dataset.pill === "1") {
        rect.setAttribute("rx", (newH / 2).toFixed(1));
      }

      const followEl = grp.parentElement?.querySelector('[data-autofit-follow="1"]');
      if (followEl) {
        followEl.setAttribute("x", (newX + newW + 16).toFixed(1));
      }
    });
  }

  function fitOverflowingContainers(rootEl) {
    if (!rootEl) return;
    const candidates = rootEl.querySelectorAll(
      '[data-autofit-text="1"], .sp-card, .sp-quote-box, .sp-formula-card, .sp-trap-card, .sp-step-card, .sp-table-wrap, .quiz-premise-row, .quiz-question-box, .quiz-option-card, .quiz-answer-banner'
    );
    const scales = [0.92, 0.85, 0.78, 0.72];

    candidates.forEach((box) => {
      if (!box || box.clientHeight === 0) return;

      const textTargets = box.querySelectorAll(
        "p, span, div, td, th, .sp-card-title, .sp-card-body, .sp-quote-text, .sp-trap-title, .sp-trap-desc, .sp-trap-fix, .sp-step-text, .quiz-premise-fact, .quiz-premise-conc, .quiz-opt-text, .quiz-ans-title, .quiz-ans-sub"
      );

      const allNodes = [box, ...textTargets];
      allNodes.forEach((n) => {
        if (!n.dataset.baseFs) {
          const cs = window.getComputedStyle(n);
          const px = parseFloat(cs.fontSize);
          if (Number.isFinite(px) && px > 0) n.dataset.baseFs = String(px);
        } else {
          n.style.fontSize = `${n.dataset.baseFs}px`;
        }
      });

      const isOverflow = () => box.scrollHeight > box.clientHeight + 2 || box.scrollWidth > box.clientWidth + 2;
      if (!isOverflow()) return;

      for (const sc of scales) {
        allNodes.forEach((n) => {
          const base = parseFloat(n.dataset.baseFs || "0");
          if (base > 0) n.style.fontSize = `${(base * sc).toFixed(1)}px`;
        });
        if (!isOverflow()) break;
      }
    });
  }

  function toneClass(tone) {
    if (tone === "correct") return "is-tone-correct";
    if (tone === "danger") return "is-tone-danger";
    if (tone === "muted") return "is-tone-muted";
    return "is-tone-accent";
  }

  function appendHeading(hLayer, title, badgeText, tl, t0) {
    const head = htmlEl("div", { class: "sp-scene-head" });
    if (badgeText) {
      head.appendChild(htmlEl("span", { class: "sp-head-pill" }, badgeText));
    }
    const titleEl = htmlEl("h2", { class: "sp-scene-title", html: formatRichText(title || "") });
    head.appendChild(titleEl);
    hLayer.appendChild(head);
    const mk = MK();
    if (!titleEl.querySelector("*") && mk.revealLetters) {
      mk.revealSlide(tl, head, t0 + 0.02, "up", 0.25);
      mk.revealLetters(tl, titleEl, t0 + 0.06, { stagger: 0.02, duration: 0.26, y: 12, scale: 0.85, blur: false });
    } else {
      mk.revealMaskText(tl, head, t0 + 0.05, 0.45);
    }
    return head;
  }

  /** V8: Apply Audio-Synced Visual Spotlight to SVG <g data-part="..."> groups + gentle camera rig */
  function applySvgSpotlight(svgEl, svgHighlights, tl, t0, t1) {
    if (!svgEl || !Array.isArray(svgHighlights) || svgHighlights.length === 0) return;
    const mk = MK();
    const allParts = Array.from(svgEl.querySelectorAll('[data-part]')).filter(
      (n) => n.getAttribute("data-part") !== "camera-rig"
    );
    const camCues = [];
    svgHighlights.forEach((h) => {
      if (!h || !h.part) return;
      const target = svgEl.querySelector(`[data-part="${h.part}"]`);
      if (!target) return;
      const at = Math.max(t0, Number(h.at ?? t0 + 0.2));
      const end = h.end != null ? Math.min(t1 - 0.15, Number(h.end)) : null;
      const sibs = h.dim_siblings === false ? [] : allParts.filter((n) => n !== target && !target.contains(n) && !n.contains(target));
      mk.highlightTarget(tl, target, sibs, at, end, {
        tone: h.tone || "accent",
        scale: h.scale ?? 1.05,
        dimOpacity: h.dim_opacity ?? 0.34,
        keepFocused: Boolean(h.keep_focused),
      });
      if (h.cam_x != null || h.cam_y != null || h.cam_scale != null) {
        camCues.push({
          at,
          scale: Math.min(1.07, Number(h.cam_scale ?? 1.04)),
          x: Number(h.cam_x ?? 0),
          y: Number(h.cam_y ?? 0),
          duration: 0.65,
        });
      }
    });
    const rig = svgEl.querySelector('[data-part="camera-rig"]');
    if (rig && camCues.length > 0) {
      mk.attachCameraRig(tl, rig, t0, t1, camCues);
    }
  }

  /** V8: Build word-by-word interactive sentence with smooth kinetic letters + SVG wavy error underlines */
  function renderKineticSentence(container, sentence, badTokens, goodTokens, readWords, tl, revealAt, ctx) {
    if (!container) return [];
    const mk = MK();
    const badSet = new Set((badTokens || []).map((t) => String(t || "").toLowerCase()));
    const goodSet = new Set((goodTokens || []).map((t) => String(t || "").toLowerCase()));
    const rawWords = String(sentence || "").split(/\s+/).filter(Boolean);
    const wordEls = [];
    const sweepItems = [];

    rawWords.forEach((w, idx) => {
      const clean = w.replace(/[.,?!;:"'()]/g, "").toLowerCase();
      const isWrong = badSet.has(clean);
      const isRight = goodSet.has(clean);
      const span = htmlEl("span", {
        class: `sp-read-word${isWrong ? " is-bad-tok" : isRight ? " is-good-tok" : ""}`,
      }, w);

      let waveEl = null;
      if (isWrong) {
        const waveSvg = mk.svgEl("svg", { viewBox: "0 0 60 8", preserveAspectRatio: "none", class: "sp-wave-svg", "aria-hidden": "true" });
        waveEl = mk.svgEl("path", {
          d: "M 2 5 Q 8 1 14 5 T 26 5 T 38 5 T 50 5 T 58 5",
          fill: "none", stroke: "var(--v-danger)", "stroke-width": 2.4, "stroke-linecap": "round",
        });
        waveSvg.appendChild(waveEl);
        mk.prepDraw(waveEl, 70);
        span.appendChild(waveSvg);
      }

      container.appendChild(span);
      if (idx < rawWords.length - 1) {
        container.appendChild(document.createTextNode(" "));
      }
      wordEls.push({ el: span, clean, isWrong, isRight, waveEl });
    });

    // Smooth per-letter entrance (preserving wavy SVG separately)
    const charsOnlyTargets = wordEls.map((it) => {
      // Split only the leading text node of each .sp-read-word so we don't nuke the waveSvg child
      const firstChild = it.el.firstChild;
      if (firstChild && firstChild.nodeType === 3) {
        const text = firstChild.nodeValue || "";
        const frag = document.createDocumentFragment();
        const chars = [];
        for (const ch of Array.from(text)) {
          const c = document.createElement("span");
          c.className = "sp-char";
          c.textContent = ch;
          frag.appendChild(c);
          chars.push(c);
        }
        it.el.replaceChild(frag, firstChild);
        return chars;
      }
      return [];
    }).flat();

    if (charsOnlyTargets.length > 0) {
      const effStagger = Math.min(0.014, 0.9 / Math.max(1, charsOnlyTargets.length));
      gsap.set(charsOnlyTargets, { display: "inline-block", opacity: 0, y: 8, scale: 0.96 });
      tl.to(charsOnlyTargets, { opacity: 1, y: 0, scale: 1, duration: 0.24, stagger: effStagger, ease: "power3.out" }, revealAt);
    }

    if (Array.isArray(readWords) && readWords.length > 0) {
      let cursor = 0;
      wordEls.forEach((we) => {
        // Match sequentially within small lookahead window
        let matched = null;
        for (let j = cursor; j < Math.min(readWords.length, cursor + 4); j++) {
          const rwClean = String(readWords[j].word || "").replace(/[.,?!;:"'()]/g, "").toLowerCase();
          if (rwClean === we.clean || rwClean.includes(we.clean) || we.clean.includes(rwClean)) {
            matched = readWords[j];
            cursor = j + 1;
            break;
          }
        }
        if (!matched && cursor < readWords.length && readWords.length === wordEls.length) {
          matched = readWords[cursor++];
        }
        if (matched) {
          sweepItems.push({
            el: we.el,
            start: Number(matched.start),
            end: Number(matched.end),
            isWrong: we.isWrong || Boolean(matched.isWrong),
            isRight: we.isRight || Boolean(matched.isRight),
            waveEl: we.waveEl,
            playSfx: we.isWrong,
          });
        }
      });
      if (sweepItems.length > 0) {
        mk.activeWordSweep(tl, sweepItems, ctx);
      }
    }
    return wordEls;
  }

  function renderPropSlot(propName, opts, anim, slotClass = "sp-svg-slot") {
    const slot = htmlEl("div", { class: slotClass });
    const res = SP().renderProp(propName, opts || {}, anim);
    if (res && res.svg) slot.appendChild(res.svg);
    return slot;
  }

  function makeCard(c, extraClass = "") {
    return htmlEl("div", { class: `sp-card ${toneClass(c.tone)} ${extraClass}`.trim(), "data-autofit-text": "1" }, [
      c.tag || c.label ? htmlEl("span", { class: "sp-card-tag" }, c.tag || c.label) : null,
      htmlEl("div", { class: "sp-card-body", html: formatRichText(c.text || "") }),
    ]);
  }

  // =========================================================================
  // 1. story_flow: Supports Hero, Split-Left, Split-Right, Top-Bottom layouts
  // =========================================================================
  function renderStoryFlow(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Konsep Inti", d.badge || "KONSEP", tl, t0);

    const layout = d.layout || (d.svg_prop === "cafe_neon_scene" ? "hero" : "top_bottom");
    const propName = d.svg_prop || "cafe_neon_scene";
    const propOpts = { ...(d.prop_opts || {}), wide: layout === "hero" || layout === "top_bottom" };
    const anim = { tl, t0, t1, ctx, mk, cues: d.cues };

    const cardsData = (d.cards || []).slice(0, 4);
    const stripText = d.takeaway || (cardsData[0] ? cardsData[0].text : "");

    if (layout === "hero" || layout === "top_bottom") {
      const stageCol = htmlEl("div", { class: "sp-layout-hero" });
      const svgSlot = renderPropSlot(propName, propOpts, anim, "sp-svg-slot sp-svg-hero-slot");
      stageCol.appendChild(svgSlot);
      const renderedSvg = svgSlot.querySelector("svg");
      if (renderedSvg && Array.isArray(d.svg_highlights)) {
        applySvgSpotlight(renderedSvg, d.svg_highlights, tl, t0, t1);
      }

      if (cardsData.length > 0 && layout === "top_bottom") {
        const row = htmlEl("div", { class: "sp-kinetic-row" });
        const step = (dur * 0.65) / Math.max(1, cardsData.length);
        const cardEls = [];
        const seq = cardsData.map((c, idx) => {
          const card = makeCard(c);
          row.appendChild(card);
          cardEls.push(card);
          const at = Number(c.at ?? (t0 + 0.55 + idx * step));
          const titleNode = card.querySelector(".sp-card-title");
          if (d.editorial_v8 && titleNode && !titleNode.querySelector("*")) {
            mk.revealLetters(tl, titleNode, at + 0.06, { stagger: 0.032, duration: 0.3, y: 16, scale: 0.75 });
          }
          return {
            el: card,
            at,
            focusEnd: c.focus_end != null ? Number(c.focus_end) : undefined,
            dir: c.dir || (idx % 2 === 0 ? "up" : "pop"),
            ctx,
            sfx: "pop",
          };
        });
        mk.scheduleFocusSequence(tl, seq, t1);
        if (d.editorial_v8 && Array.isArray(d.card_spotlights)) {
          d.card_spotlights.forEach((cs) => {
            const cTarget = cardEls[Number(cs.idx ?? 0)];
            if (cTarget) {
              mk.highlightTarget(tl, cTarget, cardEls, Number(cs.at), cs.end != null ? Number(cs.end) : null, {
                tone: cs.tone || "accent",
                scale: 1.02,
                dimOpacity: 0.34,
              });
            }
          });
        }
        stageCol.appendChild(row);
      } else if (stripText) {
        const strip = htmlEl("div", { class: "sp-kinetic-strip", "data-autofit-text": "1" }, [
          htmlEl("span", { class: "sp-card-tag is-danger-tag" }, d.twist?.label || "INTI KONSEP"),
          htmlEl("span", { class: "sp-takeaway-inline", html: formatRichText(stripText) }),
        ]);
        stageCol.appendChild(strip);
        const stripAt = Number(d.takeaway_at ?? (t0 + Math.min(dur * 0.7, dur - 2.0)));
        mk.revealSlide(tl, strip, stripAt, "pop", 0.5, ctx, "pop");
      }
      hLayer.appendChild(stageCol);
      return;
    }

    // split_left or split_right
    const split = htmlEl("div", { class: `sp-split-grid ${layout === "split_right" ? "is-reversed" : ""}` });
    const svgSlot = renderPropSlot(propName, { ...propOpts, wide: false }, anim, "sp-svg-slot sp-split-svg");
    const cardsCol = htmlEl("div", { class: "sp-split-cards" });

    const list = cardsData.length > 0
      ? cardsData
      : (d.nodes || []).slice(0, 3).map((n, i) => ({
          tag: `POIN ${i + 1}`,
          text: `${n.label}: ${n.sub || ""}`.trim(),
          tone: n.tone,
          at: n.at,
          focus_end: n.focus_end,
        }));

    const itemStep = (dur * 0.65) / Math.max(1, list.length);
    const seq = list.map((c, idx) => {
      const card = makeCard(c);
      cardsCol.appendChild(card);
      return {
        el: card,
        at: Number(c.at ?? (t0 + 0.45 + idx * itemStep)),
        focusEnd: c.focus_end != null ? Number(c.focus_end) : undefined,
        dir: c.dir || (layout === "split_right" ? "left" : "right"),
        ctx,
        sfx: "pop",
      };
    });

    if (d.takeaway && cardsData.length === 0) {
      const tk = makeCard({ tag: "KUNCI", text: d.takeaway, tone: "correct" });
      cardsCol.appendChild(tk);
      seq.push({
        el: tk,
        at: Number(d.takeaway_at ?? (t0 + dur * 0.68)),
        dir: "pop",
        ctx,
        sfx: "correct",
      });
    }

    mk.scheduleFocusSequence(tl, seq, t1);
    split.append(svgSlot, cardsCol);
    hLayer.appendChild(split);
  }

  // =========================================================================
  // 2. bridge_diagram: Full Hero Cracking Bridge + Bottom Kinetic Strip
  // =========================================================================
  function renderBridgeDiagram(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(4, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Jembatan Asumsi Argumen", d.badge || "STRUKTUR ARGUMEN", tl, t0);

    const wrap = htmlEl("div", { class: "sp-layout-hero" });
    wrap.appendChild(renderPropSlot(d.svg_prop || "cracking_bridge", d, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-svg-hero-slot"));

    const strip = htmlEl("div", { class: "sp-kinetic-strip", "data-autofit-text": "1" }, [
      htmlEl("span", { class: "sp-card-tag is-danger-tag" }, "PRINSIP KUNCI"),
      htmlEl("span", { class: "sp-takeaway-inline", html: formatRichText(d.takeaway || "Serang Jembatan = Runtuhkan Argumen") }),
    ]);
    wrap.appendChild(strip);
    hLayer.appendChild(wrap);
    mk.revealSlide(tl, strip, Number(d.takeaway_at ?? (t0 + dur * 0.72)), "pop", 0.5, ctx, "pop");
  }

  // =========================================================================
  // 3. scale_line: 5-Point Scale OR Number Line Hop + Bottom Cards
  // =========================================================================
  function renderScaleLine(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const mk = MK();

    appendHeading(hLayer, d.title || "Skala Evaluasi", d.badge || "EVALUASI", tl, t0);

    const dur = Math.max(2.5, t1 - t0);
    const split = htmlEl("div", { class: `sp-split-grid ${d.layout === "split_right" ? "is-reversed" : ""}` });
    split.appendChild(
      renderPropSlot(d.svg_prop || "number_line_hop", d.prop_opts || d, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-split-svg")
    );
    const cardsCol = htmlEl("div", { class: "sp-split-cards" });
    const list = (d.cards || []).slice(0, 3);
    const step = (dur * 0.6) / Math.max(1, list.length);
    const seq = list.map((c, idx) => {
      const card = makeCard(c);
      cardsCol.appendChild(card);
      return {
        el: card,
        at: Number(c.at ?? (t0 + 0.45 + idx * step)),
        focusEnd: c.focus_end != null ? Number(c.focus_end) : undefined,
        dir: c.dir || "right",
        ctx,
        sfx: "pop",
      };
    });
    mk.scheduleFocusSequence(tl, seq, t1);
    split.appendChild(cardsCol);
    hLayer.appendChild(split);
  }

  // =========================================================================
  // 4. venn_logic: Split Left/Right with paradox_clash or venn_glow + HTML Cards
  // =========================================================================
  function renderVennLogic(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const mk = MK();

    appendHeading(hLayer, d.title || "Logika Argumen", d.badge || "LOGIKA", tl, t0);

    const dur = Math.max(2.5, t1 - t0);
    const propName = d.svg_prop || (d.mode === "implication" ? "paradox_clash" : "venn_glow");
    const split = htmlEl("div", { class: `sp-split-grid ${d.layout === "split_right" ? "is-reversed" : ""}` });
    split.appendChild(renderPropSlot(propName, d, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-split-svg"));

    const rightCol = htmlEl("div", { class: "sp-split-cards" });
    const list = (d.cards || []).slice(0, 3);
    const step = (dur * 0.62) / Math.max(1, list.length);
    const seq = list.map((c, idx) => {
      const card = makeCard(c);
      rightCol.appendChild(card);
      return {
        el: card,
        at: Number(c.at ?? (t0 + 0.5 + idx * step)),
        focusEnd: c.focus_end != null ? Number(c.focus_end) : undefined,
        dir: c.dir || (idx === 0 ? "right" : "pop"),
        ctx,
        sfx: "pop",
      };
    });
    mk.scheduleFocusSequence(tl, seq, t1);
    split.appendChild(rightCol);
    hLayer.appendChild(split);
  }

  // =========================================================================
  // 5. balance_scale: Reversed Split (HTML Cards Left + Tipping Scale SVG Right)
  // =========================================================================
  function renderBalanceScale(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const mk = MK();

    appendHeading(hLayer, d.title || "Bandingkan Kualitas Bukti", d.badge || "NERACA BUKTI", tl, t0);

    const dur = Math.max(2.5, t1 - t0);
    const layout = d.layout || "split_right";
    const split = htmlEl("div", { class: `sp-split-grid ${layout === "split_right" ? "is-reversed" : ""}` });
    split.appendChild(renderPropSlot(d.svg_prop || "tipping_balance", d, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-split-svg"));

    const cardsCol = htmlEl("div", { class: "sp-split-cards" });
    const leftCards = (d.cards || [
      { tag: "PILIH INI ✓", text: `${d.left_title || "Fakta Objektif"} — ${d.left_sub || "Terukur & data jelas"}`, tone: "correct", at: d.cues?.tilt_at ?? (t0 + dur * 0.24) },
      { tag: "CORET INI ✕", text: `${d.right_title || "Opini Emosional"} — ${d.right_sub || "Tanpa dasar kuat"}`, tone: "danger", at: d.cues?.strike_at ?? (t0 + dur * 0.52) },
      { tag: "BOBOT BUKTI", text: d.takeaway || "Data objektif selalu mengalahkan opini emosional.", tone: "accent", at: d.takeaway_at ?? (t0 + dur * 0.72) },
    ]).slice(0, 3);
    const step = (dur * 0.65) / Math.max(1, leftCards.length);
    const seq = leftCards.map((c, idx) => {
      const card = makeCard(c);
      cardsCol.appendChild(card);
      return {
        el: card,
        at: Number(c.at ?? (t0 + 0.35 + idx * step)),
        focusEnd: c.focus_end != null ? Number(c.focus_end) : undefined,
        dir: c.dir || "left",
        ctx,
        sfx: c.tone === "danger" ? "cross" : "pop",
      };
    });
    mk.scheduleFocusSequence(tl, seq, t1);
    split.appendChild(cardsCol);
    hLayer.appendChild(split);
  }

  // =========================================================================
  // 6. target_scope: Top Wide Bullseye SVG + Bottom Kinetic Strip
  // =========================================================================
  function renderTargetScope(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Arah Panah Bukti & Lingkup", d.badge || "RELEVANSI", tl, t0);

    const wrap = htmlEl("div", { class: "sp-layout-hero" });
    wrap.appendChild(renderPropSlot(d.svg_prop || "target_bullseye", d, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-svg-hero-slot"));

    const strip = htmlEl("div", { class: "sp-kinetic-strip", "data-autofit-text": "1" }, [
      htmlEl("span", { class: "sp-card-tag is-correct-tag" }, d.hit_label || "TEPAT SASARAN"),
      htmlEl("span", { class: "sp-takeaway-inline", html: formatRichText(d.takeaway || "Bukti wajib langsung menuju inti kesimpulan.") }),
    ]);
    wrap.appendChild(strip);
    hLayer.appendChild(wrap);
    mk.revealSlide(tl, strip, Number(d.takeaway_at ?? (t0 + dur * 0.56)), "pop", 0.48, ctx, "correct");
  }

  // =========================================================================
  // 7. formula_katex: KaTeX Step-by-Step + Live Acting Math SVG Prop
  // =========================================================================
  function renderFormulaKatex(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(3, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Rumus Kunci", d.badge || "KONSEP RUMUS", tl, t0);

    const isRev = d.layout === "split_right";
    const grid = htmlEl("div", { class: `sp-formula-grid ${isRev ? "is-reversed" : ""}` });
    const leftCol = htmlEl("div", { class: "sp-formula-col" });
    const rightCol = htmlEl("div", { class: "sp-vars-col" });

    const formulas = (d.formulas || []).slice(0, 3);
    const step = Math.min(3.5, (dur * 0.65) / Math.max(1, formulas.length));

    const seq = formulas.map((f, idx) => {
      const mathBox = htmlEl("div", { class: "sp-formula-math" });
      renderKatex(mathBox, f.latex || "", true);
      const card = htmlEl("div", { class: "sp-formula-card", "data-autofit-text": "1" }, [
        htmlEl("div", { class: "sp-formula-top" }, [
          htmlEl("span", { class: "sp-card-tag" }, f.label || "RUMUS"),
          f.note ? htmlEl("span", { class: "sp-formula-note", html: formatRichText(f.note) }) : null,
        ]),
        mathBox,
      ]);
      leftCol.appendChild(card);

      return {
        el: card,
        at: Number(f.at ?? (t0 + 0.35 + idx * step)),
        focusEnd: f.focus_end != null ? Number(f.focus_end) : undefined,
        dir: "left",
        ctx,
        sfx: "pop",
      };
    });
    mk.scheduleFocusSequence(tl, seq, t1);

    // Right side combines live acting SVG prop (top) + concise variables/insight (bottom)
    if (d.svg_prop) {
      rightCol.appendChild(
        renderPropSlot(d.svg_prop, d.prop_opts || {}, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-vars-svg")
      );
    }

    const varsAt = Number(d.vars_at ?? (t0 + 0.75));
    const varsBox = htmlEl("div", { class: "sp-card sp-vars-panel is-tone-accent", "data-autofit-text": "1" }, [
      htmlEl("span", { class: "sp-card-tag" }, d.vars_title || "ARTI SIMBOL & KONDISI"),
    ]);
    const varsList = htmlEl("div", { class: "sp-vars-list" });
    const vars = (d.variables || []).slice(0, 3);
    const varStep = (dur * 0.5) / Math.max(1, vars.length);
    vars.forEach((v, idx) => {
      const symEl = htmlEl("span", { class: "sp-var-sym" });
      renderKatex(symEl, v.sym || "", false);
      const vRow = htmlEl("div", { class: "sp-var-row" }, [
        symEl,
        htmlEl("span", { class: "sp-var-desc", html: formatRichText(v.desc || "") }),
      ]);
      varsList.appendChild(vRow);
      mk.revealSlide(tl, vRow, Number(v.at ?? (varsAt + 0.25 + idx * varStep)), "up", 0.42);
    });
    varsBox.appendChild(varsList);
    if (d.insight) {
      const insightEl = htmlEl("div", { class: "sp-formula-insight", html: formatRichText(d.insight) });
      varsBox.appendChild(insightEl);
      mk.revealSlide(tl, insightEl, Number(d.insight_at ?? (t0 + dur * 0.7)), "pop", 0.48, ctx, "correct");
    }
    rightCol.appendChild(varsBox);
    mk.revealSlide(tl, varsBox, varsAt, "right", 0.5);

    grid.append(leftCol, rightCol);
    hLayer.appendChild(grid);
  }

  // =========================================================================
  // 8. graph_table: Acting Math SVG Prop + HTML Data Table & Key Points
  // =========================================================================
  function renderGraphTable(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(3, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Grafik & Analisis Data", d.badge || "VISUAL DATA", tl, t0);

    const layout = d.layout || "split_left";
    const propName = d.svg_prop || (d.chart_type === "bar" ? "bar_chart_animated" : "coord_plane_curve");
    const propOpts = {
      ...(d.prop_opts || {}),
      ...(d.curve || {}),
      bars: d.bars,
      wide: layout === "top_bottom",
    };

    if (layout === "top_bottom") {
      const wrap = htmlEl("div", { class: "sp-layout-hero" });
      wrap.appendChild(renderPropSlot(propName, propOpts, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-svg-hero-slot"));
      const row = htmlEl("div", { class: "sp-kinetic-row" });
      const kps = (d.key_points || []).slice(0, 3);
      const step = (dur * 0.55) / Math.max(1, kps.length);
      const seq = kps.map((kp, idx) => {
        const card = makeCard(kp);
        row.appendChild(card);
        return {
          el: card,
          at: Number(kp.at ?? (t0 + 0.8 + idx * step)),
          focusEnd: kp.focus_end != null ? Number(kp.focus_end) : undefined,
          dir: kp.dir || "pop",
          ctx,
          sfx: "pop",
        };
      });
      mk.scheduleFocusSequence(tl, seq, t1);
      wrap.appendChild(row);
      hLayer.appendChild(wrap);
      return;
    }

    const split = htmlEl("div", { class: `sp-split-grid ${layout === "split_right" ? "is-reversed" : ""}` });
    split.appendChild(renderPropSlot(propName, propOpts, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-split-svg"));

    const rightCol = htmlEl("div", { class: "sp-split-cards" });
    if (Array.isArray(d.table_headers) && Array.isArray(d.table_rows)) {
      const tableWrap = htmlEl("div", { class: "sp-table-wrap", "data-autofit-text": "1" });
      const table = htmlEl("table", { class: "sp-data-table" });
      const thead = htmlEl("thead");
      const trH = htmlEl("tr");
      d.table_headers.forEach((h) => trH.appendChild(htmlEl("th", { html: formatRichText(h) })));
      thead.appendChild(trH);
      table.appendChild(thead);

      const tbody = htmlEl("tbody");
      const rows = d.table_rows.slice(0, 5);
      const rowAts = Array.isArray(d.row_ats) ? d.row_ats : [];
      const rowStep = (dur * 0.5) / Math.max(1, rows.length);
      tableWrap.appendChild(table);
      rightCol.appendChild(tableWrap);
      mk.revealSlide(tl, tableWrap, Number(d.table_at ?? (t0 + 0.45)), "right", 0.46);

      rows.forEach((rowVals, rIdx) => {
        const tr = htmlEl("tr");
        rowVals.forEach((cell) => tr.appendChild(htmlEl("td", { html: formatRichText(cell) })));
        tbody.appendChild(tr);
        const rAt = Number(rowAts[rIdx] ?? (t0 + 0.8 + rIdx * rowStep));
        gsap.set(tr, { opacity: 0, y: 10 });
        tl.to(tr, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out" }, rAt)
          .to(tr, { backgroundColor: "var(--v-accent-soft)", duration: 0.25 }, rAt)
          .to(tr, { backgroundColor: "transparent", duration: 0.35 }, Math.min(t1 - 0.3, rAt + rowStep * 0.85));
      });
      table.appendChild(tbody);
    }

    const kpList = (d.key_points || []).slice(0, 2);
    const kpSeq = kpList.map((kp, idx) => {
      const card = makeCard({ ...kp, tone: kp.tone || "correct" });
      rightCol.appendChild(card);
      return {
        el: card,
        at: Number(kp.at ?? (t0 + dur * 0.58 + idx * 1.4)),
        focusEnd: kp.focus_end != null ? Number(kp.focus_end) : undefined,
        dir: "pop",
        ctx,
        sfx: "correct",
      };
    });
    mk.scheduleFocusSequence(tl, kpSeq, t1);

    split.appendChild(rightCol);
    hLayer.appendChild(split);
  }

  function highlightDiffPhrase(sentence, phrase, cls) {
    const raw = String(sentence || "");
    const tok = String(phrase || "").trim();
    if (!tok) return formatRichText(raw);
    const parts = tok.split("|").map((s) => s.trim()).filter(Boolean);
    let out = escapeHtml(raw);
    parts.forEach((p) => {
      const escP = escapeHtml(p);
      if (out.includes(escP)) {
        out = out.replace(escP, `<span class="${cls}">${escP}</span>`);
      }
    });
    return out
      .replace(/\*([^*\n]+)\*/g, "<em>$1</em>")
      .replace(/`([^`\n]+)`/g, "<code>$1</code>");
  }

  // =========================================================================
  // 9. sentence_compare: Interactive Sentence Surgery (contrast | proofread_lens | V7 sentence_diff)
  // =========================================================================
  function highlightWordsList(sentence, tokens, cls) {
    let out = escapeHtml(sentence || "");
    (tokens || []).forEach((tok) => {
      const t = String(tok || "").trim();
      if (!t) return;
      const esc = escapeHtml(t);
      const re = new RegExp(`(${esc.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")})`, "i");
      out = out.replace(re, `<span class="${cls}">$1</span>`);
    });
    return out;
  }

  function buildChunkedHtml(sentence, highlightTokens, cls) {
    const words = String(sentence || "").split(/\s+/).filter(Boolean);
    const hlSet = new Set((highlightTokens || []).map((t) => String(t || "").toLowerCase()));
    const chunks = [];
    for (let i = 0; i < words.length; i += 4) {
      const slice = words.slice(i, i + 4).map((w) => {
        const clean = w.replace(/[.,?!;:"']/g, "").toLowerCase();
        const esc = escapeHtml(w);
        if (hlSet.has(clean)) {
          return `<span class="${cls}">${esc}</span>`;
        }
        return esc;
      }).join(" ");
      chunks.push(`<span class="sp-phrase-chunk">${slice}</span>`);
    }
    return chunks.join("");
  }

  function renderSentenceDiffEditorial(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Radar Jebakan: Bandingkan Sejajar", d.badge || "BABAK 3 • RADAR JEBAKAN", tl, t0);

    const pairs = Array.isArray(d.pairs) && d.pairs.length > 0
      ? d.pairs
      : [{
          wrong_sentence: d.wrong_sentence || "",
          right_sentence: d.right_sentence || "",
          diff_pairs: d.diff_pairs || [],
          wrong_read_words: d.wrong_read_words || [],
          right_read_words: d.right_read_words || [],
          wrong_at: d.cues?.wrong_at ?? t0 + 0.35,
          right_at: d.cues?.right_at ?? t0 + dur * 0.45,
        }];

    const stage = htmlEl("div", { class: "sp-diff-editorial" });
    const mainRow = htmlEl("div", { class: d.svg_prop ? "sp-diff-with-svg" : "sp-diff-only" });

    let sideSvg = null;
    if (d.svg_prop) {
      const svgSlot = renderPropSlot(d.svg_prop, d.prop_opts || {}, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-diff-svg-slot");
      mainRow.appendChild(svgSlot);
      sideSvg = svgSlot.querySelector("svg");
      if (sideSvg && Array.isArray(d.svg_highlights)) {
        applySvgSpotlight(sideSvg, d.svg_highlights, tl, t0, t1);
      }
    }

    const pairLayer = htmlEl("div", { class: "sp-diff-stage-stack" });
    mainRow.appendChild(pairLayer);
    stage.appendChild(mainRow);

    pairs.forEach((p, idx) => {
      const pWrap = htmlEl("div", { class: "sp-diff-pair", "data-autofit-text": "1" });
      const badTokens = (p.diff_pairs || []).map((dp) => dp.wrong).filter(Boolean);
      const goodTokens = (p.diff_pairs || []).map((dp) => dp.right).filter(Boolean);

      const wAt = Number(p.wrong_at ?? (t0 + 0.35 + idx * (dur * 0.44)));
      const rAt = Number(p.right_at ?? (wAt + 1.8));
      const nextWAt = idx + 1 < pairs.length ? Number(pairs[idx + 1].wrong_at ?? (t0 + dur * 0.5)) : null;

      const wrongTextEl = htmlEl("div", { class: "sp-diff-text" });
      const wrongRow = htmlEl("div", { class: "sp-diff-line is-wrong" }, [
        htmlEl("span", { class: "sp-diff-pill is-danger" }, "SALAH ❌"),
        wrongTextEl,
      ]);
      const rightTextEl = htmlEl("div", { class: "sp-diff-text is-right" });
      const rightRow = htmlEl("div", { class: "sp-diff-line is-right" }, [
        htmlEl("span", { class: "sp-diff-pill is-correct" }, "BENAR ✅"),
        rightTextEl,
      ]);

      renderKineticSentence(wrongTextEl, p.wrong_sentence, badTokens, [], p.wrong_read_words || [], tl, wAt, ctx);
      renderKineticSentence(rightTextEl, p.right_sentence, [], goodTokens, p.right_read_words || [], tl, rAt, ctx);

      const badgesRow = htmlEl("div", { class: "sp-diff-badges-row" });
      const badgeEls = [];
      (p.diff_pairs || []).forEach((dp) => {
        const b = htmlEl("div", { class: "sp-diff-reason-badge" }, [
          htmlEl("span", { class: "sp-diff-b-old" }, dp.wrong || ""),
          htmlEl("span", { class: "sp-diff-b-arr" }, "→"),
          htmlEl("span", { class: "sp-diff-b-new" }, dp.right || ""),
          dp.reason ? htmlEl("span", { class: "sp-diff-b-why" }, `• ${dp.reason}`) : null,
        ]);
        badgesRow.appendChild(b);
        badgeEls.push({ el: b, dp });
      });

      pWrap.append(wrongRow, rightRow, badgesRow);
      pairLayer.appendChild(pWrap);

      gsap.set(pWrap, { autoAlpha: idx === 0 ? 1 : 0, y: idx === 0 ? 0 : 12 });
      if (idx > 0) {
        tl.to(pWrap, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power3.out" }, Math.max(t0, wAt - 0.15));
      }
      if (nextWAt !== null) {
        tl.to(pWrap, { autoAlpha: 0, y: -12, duration: 0.28, ease: "power2.in" }, Math.max(rAt + 0.5, nextWAt - 0.28));
      }

      gsap.set(rightRow, { opacity: 0 });
      tl.to(rightRow, { opacity: 1, duration: 0.22 }, rAt);
      tl.call(() => ctx.sfx("correct"), null, rAt + 0.1);
      mk.revealSlide(tl, badgesRow, rAt + 0.25, "up", 0.38);

      badgeEls.forEach(({ el: bEl, dp }) => {
        if (dp.at != null) {
          mk.highlightTarget(tl, bEl, badgeEls.map((x) => x.el), Number(dp.at), dp.end != null ? Number(dp.end) : Number(dp.at) + 3.0, {
            tone: "correct",
            scale: 1.07,
            dimOpacity: 0.38,
          });
        }
      });
    });

    if (d.rule_note) {
      const foot = htmlEl("div", { class: "sp-kinetic-strip", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag" }, "CEK CEPAT"),
        htmlEl("span", { class: "sp-takeaway-inline", html: formatRichText(d.rule_note) }),
      ]);
      stage.appendChild(foot);
      mk.revealSlide(tl, foot, Number(d.cues?.rule_at ?? (t1 - 2.2)), "pop", 0.45, ctx, "pop");
    }

    hLayer.appendChild(stage);
    mk.ambientFloat(tl, pairLayer, t0 + 0.6, t1 - 0.25, 1.8);
  }

  function renderSentenceCompare(scene, sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    if (d.editorial_v7 && d.primitive === "sentence_diff") {
      return renderSentenceDiffEditorial(scene, sGroup, hLayer, tl, ctx);
    }
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();
    const isProofread = d.variant === "proofread_lens" || Boolean(d.wrong_highlight || d.right_highlight);

    appendHeading(hLayer, d.title || "Perbandingan Penulisan", d.badge || d.rule_tag || (isProofread ? "KOREKSI EJAAN" : "KAIDAH BAHASA"), tl, t0);

    const wrap = htmlEl("div", { class: "sp-compare-shell" });
    if (d.svg_prop) {
      wrap.appendChild(
        renderPropSlot(d.svg_prop, d.prop_opts || {}, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-compare-svg")
      );
    }

    const grid = htmlEl("div", { class: "sp-compare-grid-v2" });

    const wrongHtml = isProofread && d.wrong_highlight
      ? highlightDiffPhrase(d.wrong_sentence || "", d.wrong_highlight, "sp-proof-del")
      : formatRichText(d.wrong_sentence || "");
    const rightHtml = isProofread && d.right_highlight
      ? highlightDiffPhrase(d.right_sentence || "", d.right_highlight, "sp-proof-add")
      : formatRichText(d.right_sentence || "");

    const wrongStrike = htmlEl("div", { class: "sp-compare-strike-bar" });
    const wrongCard = htmlEl("div", { class: "sp-card sp-compare-card is-tone-danger", "data-autofit-text": "1" }, [
      htmlEl("span", { class: "sp-card-tag is-danger-tag" }, d.wrong_label || "SALAH ❌"),
      htmlEl("div", { class: "sp-compare-sentence", html: wrongHtml }),
      wrongStrike,
      htmlEl("div", { class: "sp-compare-reason", html: formatRichText(d.wrong_reason || "") }),
    ]);

    const rightCard = htmlEl("div", { class: "sp-card sp-compare-card is-tone-correct", "data-autofit-text": "1" }, [
      htmlEl("span", { class: "sp-card-tag is-correct-tag" }, d.right_label || "BENAR ✅"),
      htmlEl("div", { class: "sp-compare-sentence is-right", html: rightHtml }),
      htmlEl("div", { class: "sp-compare-reason is-right", html: formatRichText(d.right_reason || "") }),
    ]);

    grid.append(wrongCard, rightCard);
    wrap.appendChild(grid);

    const wrongAt = Number(d.cues?.wrong_at ?? d.wrong_at ?? (t0 + 0.35));
    const strikeAt = Number(d.cues?.strike_at ?? d.strike_at ?? (wrongAt + Math.min(1.5, dur * 0.16)));
    const rightAt = Number(d.cues?.right_at ?? d.right_at ?? Math.max(strikeAt + 0.55, t0 + dur * 0.38));

    if (d.rule_note) {
      const foot = htmlEl("div", { class: "sp-kinetic-strip", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag" }, "ATURAN"),
        htmlEl("span", { class: "sp-takeaway-inline", html: formatRichText(d.rule_note) }),
      ]);
      wrap.appendChild(foot);
      mk.revealSlide(tl, foot, Number(d.cues?.rule_at ?? d.rule_at ?? (t0 + dur * 0.68)), "pop", 0.48, ctx, "pop");
    }

    hLayer.appendChild(wrap);

    mk.revealSlide(tl, wrongCard, wrongAt, "left", 0.5, ctx, "pop");
    mk.focusBand(tl, wrongCard, wrongAt + 0.1, rightAt);
    tl.call(() => ctx.sfx("cross"), null, strikeAt);
    mk.strikeMultiLine(tl, wrongStrike, strikeAt, 0.45);

    mk.revealSlide(tl, rightCard, rightAt, "right", 0.52, ctx, "correct");
    mk.focusBand(tl, rightCard, rightAt + 0.1, Number(d.cues?.rule_at ?? d.rule_at ?? (t1 - 0.35)), { dimOpacity: 1 });
    if (!d.svg_prop) {
      mk.ambientFloat(tl, rightCard, rightAt + 0.7, t1 - 0.2, 2);
    }
  }

  // =========================================================================
  // 10. text_highlight: excerpt | paired | forum_thread | tone_meter
  // =========================================================================
  function renderHighlightedPassage(text, phrase) {
    const passage = String(text || "");
    const tok = String(phrase || "").trim();
    if (tok && passage.includes(tok)) {
      const idx = passage.indexOf(tok);
      return `${formatRichText(passage.slice(0, idx))}<span class="sp-mark-sweep">${formatRichText(tok)}</span>${formatRichText(passage.slice(idx + tok.length))}`;
    }
    return formatRichText(passage);
  }

  function renderTextHighlight(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(3, t1 - t0);
    const mk = MK();
    const variant = d.variant || "excerpt";

    appendHeading(hLayer, d.title || "Analisis Kutipan Bacaan", d.badge || "LITERASI", tl, t0);

    if (variant === "paired") {
      const pairedGrid = htmlEl("div", { class: "sp-paired-grid" });
      const cardA = htmlEl("div", { class: "sp-quote-box", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag" }, d.tag_a || "TEKS 1"),
        htmlEl("blockquote", { class: "sp-quote-text", html: renderHighlightedPassage(d.passage_a || d.passage || "", d.highlight_phrase || "") }),
      ]);
      const cardB = htmlEl("div", { class: "sp-quote-box", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag" }, d.tag_b || "TEKS 2"),
        htmlEl("blockquote", { class: "sp-quote-text", html: renderHighlightedPassage(d.passage_b || "", d.highlight_phrase_b || "") }),
      ]);
      pairedGrid.append(cardA, cardB);
      hLayer.appendChild(pairedGrid);
      mk.revealSlide(tl, cardA, t0 + 0.25, "left", 0.5, ctx, "pop");
      mk.revealSlide(tl, cardB, t0 + 0.65, "right", 0.5, ctx, "pop");
      if (d.takeaway) {
        const strip = htmlEl("div", { class: "sp-kinetic-strip", "data-autofit-text": "1" }, [
          htmlEl("span", { class: "sp-card-tag" }, "BENANG MERAH"),
          htmlEl("span", { class: "sp-takeaway-inline", html: formatRichText(d.takeaway) }),
        ]);
        hLayer.appendChild(strip);
        mk.revealSlide(tl, strip, t0 + dur * 0.55, "pop", 0.45, ctx, "correct");
      }
      pairedGrid.querySelectorAll(".sp-mark-sweep").forEach((m, i) => mk.sweepHighlighter(tl, m, t0 + 1.1 + i * 0.6, 0.75));
      return;
    }

    if (variant === "forum_thread") {
      const posts = (d.posts || d.points || []).slice(0, 4);
      const list = htmlEl("div", { class: "sp-forum-list" });
      const step = (dur * 0.62) / Math.max(1, posts.length);
      const seq = posts.map((post, idx) => {
        const row = htmlEl("div", { class: "sp-forum-post", "data-autofit-text": "1" }, [
          htmlEl("span", { class: "sp-forum-author" }, post.author || post.title || `Penulis ${idx + 1}`),
          htmlEl("div", { class: "sp-forum-body", html: formatRichText(post.text || post.body || "") }),
        ]);
        list.appendChild(row);
        return { el: row, at: Number(post.at ?? (t0 + 0.35 + idx * step)), dir: "left", ctx, sfx: "pop" };
      });
      hLayer.appendChild(list);
      mk.scheduleFocusSequence(tl, seq, t1);
      return;
    }

    if (variant === "tone_meter") {
      const score = Math.max(5, Math.min(95, Number(d.tone_score ?? 68)));
      const box = htmlEl("div", { class: "sp-tone-box", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag" }, d.tone_label || "NADA PENULIS"),
        htmlEl("blockquote", { class: "sp-quote-text", html: renderHighlightedPassage(d.passage || "", d.highlight_phrase || "") }),
        htmlEl("div", { class: "sp-tone-track" }, [
          htmlEl("div", {
            style: `position:absolute;top:-5px;left:${score}%;width:24px;height:24px;border-radius:999px;background:var(--v-ink);border:3px solid var(--v-surface);transform:translateX(-50%);`,
          }),
        ]),
        htmlEl("div", { class: "sp-tone-labels" }, [
          htmlEl("span", {}, d.tone_left || "Skeptis / Kritis"),
          htmlEl("span", {}, d.tone_mid || "Netral / Objektif"),
          htmlEl("span", {}, d.tone_right || "Antusias / Pro"),
        ]),
      ]);
      hLayer.appendChild(box);
      mk.revealSlide(tl, box, t0 + 0.25, "pop", 0.5, ctx, "pop");
      const m = box.querySelector(".sp-mark-sweep");
      if (m) mk.sweepHighlighter(tl, m, t0 + 1.1, 0.8);
      return;
    }

    const grid = htmlEl("div", { class: "sp-text-grid" });
    const quoteBox = htmlEl("div", { class: "sp-quote-box", "data-autofit-text": "1" }, [
      htmlEl("span", { class: "sp-card-tag" }, d.source_tag || "KUTIPAN TEKS"),
      htmlEl("blockquote", { class: "sp-quote-text", html: renderHighlightedPassage(d.passage || "", d.highlight_phrase || "") }),
    ]);

    const rightCol = htmlEl("div", { class: "sp-text-points" });
    if (d.svg_prop) {
      rightCol.appendChild(
        renderPropSlot(d.svg_prop, d.prop_opts || {}, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-text-svg")
      );
    }

    const pts = (d.points || []).slice(0, 3);
    const step = (dur * 0.55) / Math.max(1, pts.length);
    const seq = pts.map((p, idx) => {
      const card = makeCard(p);
      rightCol.appendChild(card);
      return {
        el: card,
        at: Number(p.at ?? (t0 + 0.9 + idx * step)),
        focusEnd: p.focus_end != null ? Number(p.focus_end) : undefined,
        dir: "right",
        ctx,
        sfx: "pop",
      };
    });
    mk.scheduleFocusSequence(tl, seq, t1);

    grid.append(quoteBox, rightCol);
    hLayer.appendChild(grid);

    mk.revealSlide(tl, quoteBox, Number(d.quote_at ?? (t0 + 0.25)), "left", 0.52, ctx, "pop");

    const markSpan = quoteBox.querySelector(".sp-mark-sweep");
    if (markSpan) {
      mk.sweepHighlighter(tl, markSpan, Number(d.sweep_at ?? (t0 + Math.min(2.2, dur * 0.35))), 0.85);
    }
  }

  // =========================================================================
  // 11. trap_radar: 3-Column Contrast Cards, Each with Distinct Acting SVG Prop
  // =========================================================================
  function renderTrapRadar(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(3.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Radar Jebakan UTBK", d.badge || "MODUL 02 • JEBAKAN", tl, t0);

    const grid = htmlEl("div", { class: "sp-trap-grid" });
    const traps = (d.traps || []).slice(0, 4);
    const defaultProps = ["chain_cause_effect", "trap_stamp_card", "split_mirror_fix"];
    const step = Math.min(8.5, (dur * 0.76) / Math.max(1, traps.length));

    const seq = traps.map((tr, idx) => {
      const at = Number(tr.at ?? (t0 + 0.35 + idx * step));
      const nextAt = idx + 1 < traps.length ? Number(traps[idx + 1].at ?? (t0 + 0.35 + (idx + 1) * step)) : t1 - 0.3;
      const cardEnd = Math.min(t1, nextAt);
      const strikeAt = Number(tr.strike_at ?? (at + Math.max(1.2, Math.min(2.8, (cardEnd - at) * 0.42))));
      const fixAt = Number(tr.fix_at ?? Math.min(cardEnd - 0.4, strikeAt + 0.55));
      const propName = (Array.isArray(d.svg_props) && d.svg_props[idx]) || tr.svg_prop || defaultProps[idx % defaultProps.length];
      const svgSlot = renderPropSlot(propName, tr.prop_opts || { word: tr.badge, left_text: tr.badge, label: tr.title }, {
        tl, t0: at, t1: cardEnd, ctx, mk, cues: tr.cues,
      }, "sp-svg-slot sp-trap-svg-slot");

      const strikeBar = htmlEl("div", { class: "sp-trap-strike-line" });
      const fixEl = tr.fix ? htmlEl("div", { class: "sp-trap-fix", html: formatRichText(tr.fix) }) : null;
      const card = htmlEl("div", { class: "sp-card sp-trap-card", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag is-danger-tag" }, tr.num || `JEBAKAN 0${idx + 1}`),
        svgSlot,
        htmlEl("div", { class: "sp-trap-title", html: formatRichText(tr.title || "") }),
        tr.badge
          ? htmlEl("div", { class: "sp-trap-badge-wrap" }, [
              htmlEl("span", { class: "sp-trap-badge", html: formatRichText(tr.badge) }),
              strikeBar,
            ])
          : strikeBar,
        htmlEl("div", { class: "sp-trap-desc", html: formatRichText(tr.desc || "") }),
        fixEl,
      ]);
      grid.appendChild(card);

      tl.call(() => ctx.sfx("cross"), null, strikeAt);
      mk.strikeMultiLine(tl, strikeBar, strikeAt, 0.42);
      if (fixEl) {
        mk.revealSlide(tl, fixEl, fixAt, "pop", 0.45, ctx, "correct");
      }

      return {
        el: card,
        at,
        focusEnd: Number(tr.focus_end ?? cardEnd),
        dir: idx % 2 === 0 ? "up" : "pop",
        ctx,
        sfx: "pop",
      };
    });
    mk.scheduleFocusSequence(tl, seq, t1);

    hLayer.appendChild(grid);
  }

  // =========================================================================
  // 12. step_funnel: Split Acting Funnel / Stairs Prop + Right HTML Step Cards
  // =========================================================================
  function renderStepFunnel(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(4, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Algoritma Eliminasi 3 Langkah", d.badge || "ALGORITMA", tl, t0);

    const split = htmlEl("div", { class: `sp-split-grid ${d.layout === "split_right" ? "is-reversed" : ""}` });
    const propName = d.svg_prop || "filter_funnel_dots";
    split.appendChild(renderPropSlot(propName, { dots: d.dots, ...(d.prop_opts || {}) }, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-funnel-svg-slot"));

    const rightCol = htmlEl("div", { class: "sp-funnel-cards-v2" });
    const steps = (d.steps || []).slice(0, 3);
    const stepDur = (dur * 0.6) / Math.max(1, steps.length);
    const seq = steps.map((sp, idx) => {
      const card = htmlEl("div", { class: "sp-card sp-step-card", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag" }, sp.tag || `LANGKAH ${idx + 1}`),
        htmlEl("div", { class: "sp-step-text", html: formatRichText(sp.text || "") }),
      ]);
      rightCol.appendChild(card);
      return {
        el: card,
        at: Number(sp.at ?? (t0 + dur * 0.14 + idx * stepDur)),
        focusEnd: sp.focus_end != null ? Number(sp.focus_end) : undefined,
        dir: "right",
        ctx,
        sfx: "pop",
      };
    });

    if (d.priority && d.priority.text) {
      const prio = htmlEl("div", { class: "sp-card sp-step-card sp-priority-card is-tone-correct", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag is-correct-tag" }, d.priority.title || "★ ATURAN PRIORITAS"),
        htmlEl("div", { class: "sp-step-text", html: formatRichText(d.priority.text) }),
      ]);
      rightCol.appendChild(prio);
      seq.push({
        el: prio,
        at: Number(d.priority.at ?? (t0 + dur * 0.76)),
        focusEnd: t1 - 0.25,
        dir: "pop",
        ctx,
        sfx: "correct",
      });
    }

    mk.scheduleFocusSequence(tl, seq, t1);
    split.appendChild(rightCol);
    hLayer.appendChild(split);
  }

  // =========================================================================
  // 13V3. flowchart_tracer: Step-by-Step Algorithmic Flow Diagram (SVG)
  // =========================================================================
  function renderFlowchartTracer(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Pelacakan Alur Algoritma", d.badge || "LIVE TRACE", tl, t0);

    const nodes = (d.nodes || d.steps || []).slice(0, 5);
    const frame = htmlEl("div", { class: "sp-visual-frame" });
    const svg = mk.svgEl("svg", { viewBox: "0 0 1120 300", "aria-label": "Diagram Alur" });

    const count = Math.max(1, nodes.length);
    const boxW = Math.min(210, Math.floor((1040 - (count - 1) * 44) / count));
    const startX = Math.round((1120 - (count * boxW + (count - 1) * 44)) / 2);
    const cy = 150;

    nodes.forEach((node, i) => {
      const label = typeof node === "string" ? node : (node.label || node.title || `Step ${i + 1}`);
      const x = startX + i * (boxW + 44);
      const grp = mk.svgEl("g", { opacity: "0" });
      const rect = mk.svgEl("rect", {
        x, y: cy - 48, width: boxW, height: 96, rx: 14,
        fill: i === count - 1 ? "var(--v-correct-bg)" : "var(--v-surface-alt)",
        stroke: i === count - 1 ? "var(--v-correct)" : "var(--v-accent)",
        "stroke-width": 2.5,
      });
      const stepBadge = mk.svgEl("text", {
        x: x + boxW / 2, y: cy - 16, "text-anchor": "middle",
        fill: "var(--v-accent)", "font-size": 14, "font-weight": 800,
      }, `LANGKAH ${i + 1}`);
      const labelEl = mk.svgEl("text", {
        x: x + boxW / 2, y: cy + 16, "text-anchor": "middle",
        fill: "var(--v-ink)", "font-size": 16, "font-weight": 700,
      }, String(label).slice(0, 24));
      grp.append(rect, stepBadge, labelEl);
      svg.appendChild(grp);

      const at = Number((typeof node === "object" && node.at) ?? (t0 + 0.35 + i * ((dur * 0.65) / count)));
      tl.to(grp, { opacity: 1, duration: 0.4, ease: "power2.out" }, at);
      tl.call(() => ctx.sfx(i === count - 1 ? "correct" : "pop"), null, at);

      if (i < count - 1) {
        const ax1 = x + boxW + 6;
        const ax2 = x + boxW + 38;
        const line = mk.svgEl("line", {
          x1: ax1, y1: cy, x2: ax2, y2: cy,
          stroke: "var(--v-accent)", "stroke-width": 3, "stroke-linecap": "round",
        });
        svg.appendChild(line);
        mk.drawPath(tl, line, at + 0.15, 0.28);
      }
    });

    frame.appendChild(svg);
    hLayer.appendChild(frame);

    if (d.takeaway) {
      const strip = htmlEl("div", { class: "sp-kinetic-strip", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag" }, "HASIL TRACE"),
        htmlEl("span", { class: "sp-takeaway-inline", html: formatRichText(d.takeaway) }),
      ]);
      hLayer.appendChild(strip);
      mk.revealSlide(tl, strip, t0 + dur * 0.72, "pop", 0.45, ctx, "correct");
    }
  }

  // =========================================================================
  // 14V3. slot_simulator: Combinatorial / Cipher Slot Simulator (SVG)
  // =========================================================================
  function renderSlotSimulator(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Simulasi Pengisian Slot", d.badge || "SLOT SIMULATOR", tl, t0);

    const slots = (d.slots || d.items || []).slice(0, 6);
    const frame = htmlEl("div", { class: "sp-visual-frame" });
    const svg = mk.svgEl("svg", { viewBox: "0 0 1120 290", "aria-label": "Simulasi Slot" });
    const count = Math.max(1, slots.length);
    const slotW = Math.min(165, Math.floor((1040 - (count - 1) * 32) / count));
    const startX = Math.round((1120 - (count * slotW + (count - 1) * 32)) / 2);

    slots.forEach((sl, i) => {
      const x = startX + i * (slotW + 32);
      const grp = mk.svgEl("g", { opacity: "0" });
      const rect = mk.svgEl("rect", {
        x, y: 55, width: slotW, height: 130, rx: 14,
        fill: "var(--v-surface-alt)", stroke: "var(--v-accent)", "stroke-width": 2.5,
      });
      const hdr = mk.svgEl("text", {
        x: x + slotW / 2, y: 86, "text-anchor": "middle",
        fill: "var(--v-muted)", "font-size": 13, "font-weight": 800,
      }, String(sl.label || `Slot ${i + 1}`).slice(0, 18));
      const val = mk.svgEl("text", {
        x: x + slotW / 2, y: 135, "text-anchor": "middle",
        fill: "var(--v-ink)", "font-size": 28, "font-weight": 800,
      }, String(sl.value ?? sl.ways ?? "?").slice(0, 12));
      const rule = mk.svgEl("text", {
        x: x + slotW / 2, y: 168, "text-anchor": "middle",
        fill: "var(--v-accent)", "font-size": 12.5, "font-weight": 700,
      }, String(sl.rule || "").slice(0, 22));
      grp.append(rect, hdr, val, rule);
      svg.appendChild(grp);

      if (i < count - 1) {
        const mult = mk.svgEl("text", {
          x: x + slotW + 16, y: 128, "text-anchor": "middle",
          fill: "var(--v-accent)", "font-size": 22, "font-weight": 800,
        }, d.operator || "×");
        svg.appendChild(mult);
      }

      const at = Number(sl.at ?? (t0 + 0.35 + i * ((dur * 0.55) / count)));
      tl.to(grp, { opacity: 1, duration: 0.38, ease: "back.out(1.4)" }, at);
      tl.call(() => ctx.sfx("pop"), null, at);
    });

    frame.appendChild(svg);
    hLayer.appendChild(frame);

    if (d.result || d.takeaway) {
      const strip = htmlEl("div", { class: "sp-kinetic-strip", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag is-correct-tag" }, "TOTAL"),
        htmlEl("span", { class: "sp-takeaway-inline", html: formatRichText(d.result || d.takeaway) }),
      ]);
      hLayer.appendChild(strip);
      mk.revealSlide(tl, strip, t0 + dur * 0.72, "pop", 0.45, ctx, "correct");
    }
  }

  // =========================================================================
  // 15V3. katex_stepper: Sliding Window Derivation (Max 3 rows, old opacity 0.35)
  // =========================================================================
  function renderKatexStepper(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(3, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Penurunan Aljabar Bertahap", d.badge || "KATEX STEPPER", tl, t0);

    const rows = (d.rows || d.formulas || d.steps || []).slice(0, 3);
    const list = htmlEl("div", { class: "sp-katex-stepper-list" });
    const stepDur = (dur * 0.72) / Math.max(1, rows.length);
    const rowEls = [];

    rows.forEach((item, i) => {
      const eqTex = typeof item === "string" ? item : (item.latex || item.formula || item.expr || "");
      const note = typeof item === "object" ? (item.note || item.label || "") : "";
      const eqEl = htmlEl("div", { class: "sp-katex-row-eq" });
      renderKatex(eqEl, eqTex, false);

      const row = htmlEl("div", { class: "sp-katex-row", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-katex-row-num" }, String(i + 1)),
        eqEl,
        note ? htmlEl("span", { class: "sp-katex-row-note", html: formatRichText(note) }) : null,
      ]);
      list.appendChild(row);
      rowEls.push({ el: row, at: Number((typeof item === "object" && item.at) ?? (t0 + 0.35 + i * stepDur)) });
    });

    hLayer.appendChild(list);

    rowEls.forEach((entry, i) => {
      mk.revealSlide(tl, entry.el, entry.at, "left", 0.45, ctx, i === rowEls.length - 1 ? "correct" : "pop");
      tl.call(() => {
        rowEls.forEach((r, idx) => {
          r.el.classList.toggle("is-active", idx === i);
          r.el.classList.toggle("is-dimmed", idx < i);
        });
      }, null, entry.at + 0.02);
    });
    mk.ambientFloat(tl, list, t0 + 0.9, t1 - 0.25, 2.2);
  }

  // =========================================================================
  // 16V3. cartesian_plot: Coordinate Axes + Curve/Line + Labeled Points (SVG)
  // =========================================================================
  function renderCartesianPlot(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(3, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Grafik Bidang Kartesius", d.badge || "GRAFIK FUNGSI", tl, t0);

    const frame = htmlEl("div", { class: "sp-visual-frame" });
    const svg = mk.svgEl("svg", { viewBox: "0 0 1080 340", "aria-label": "Bidang Kartesius" });

    // Subtle grid + X/Y axes (center at 420, 175)
    const ox = 420;
    const oy = 175;
    for (let gx = 100; gx <= 740; gx += 64) {
      svg.appendChild(mk.svgEl("line", { x1: gx, y1: 25, x2: gx, y2: 315, stroke: "var(--v-border)", "stroke-width": 1 }));
    }
    for (let gy = 35; gy <= 315; gy += 56) {
      svg.appendChild(mk.svgEl("line", { x1: 90, y1: gy, x2: 750, y2: gy, stroke: "var(--v-border)", "stroke-width": 1 }));
    }
    svg.appendChild(mk.svgEl("line", { x1: 80, y1: oy, x2: 760, y2: oy, stroke: "var(--v-ink)", "stroke-width": 2.5 }));
    svg.appendChild(mk.svgEl("line", { x1: ox, y1: 20, x2: ox, y2: 320, stroke: "var(--v-ink)", "stroke-width": 2.5 }));
    svg.appendChild(mk.svgEl("text", { x: 768, y: oy + 5, fill: "var(--v-ink)", "font-size": 15, "font-weight": 800 }, "x"));
    svg.appendChild(mk.svgEl("text", { x: ox + 10, y: 26, fill: "var(--v-ink)", "font-size": 15, "font-weight": 800 }, "y"));

    // Curve path (parabola default or polyline from curve_points)
    const curveD = d.curve_kind === "line"
      ? "M 160 270 L 680 65"
      : "M 220 55 Q 420 330 620 55";
    const curve = mk.svgEl("path", {
      d: curveD, fill: "none", stroke: "var(--v-accent)", "stroke-width": 4, "stroke-linecap": "round",
    });
    svg.appendChild(curve);
    const curveAt = Number(d.cues?.curve_at ?? (t0 + 0.4));
    mk.drawPath(tl, curve, curveAt, 0.9);

    const markers = (d.markers || d.points || []).slice(0, 4);
    markers.forEach((pt, idx) => {
      const mx = Number(pt.px ?? (300 + idx * 115));
      const my = Number(pt.py ?? (idx === 1 ? 192 : 120));
      const dot = mk.svgEl("circle", { cx: mx, cy: my, r: 7, fill: "var(--v-correct)", stroke: "var(--v-surface)", "stroke-width": 2.5, opacity: "0" });
      const lbl = mk.svgEl("text", { x: mx + 12, y: my - 8, fill: "var(--v-ink)", "font-size": 14, "font-weight": 800, opacity: "0" }, String(pt.label || pt).slice(0, 26));
      svg.append(dot, lbl);
      const at = Number(pt.at ?? (t0 + 1.0 + idx * ((dur * 0.4) / Math.max(1, markers.length))));
      tl.to([dot, lbl], { opacity: 1, duration: 0.35 }, at);
      mk.ambientFloat(tl, dot, at + 0.4, t1 - 0.25, 2.5);
    });

    // Right legend box inside SVG
    const legTitle = mk.svgEl("text", { x: 805, y: 78, fill: "var(--v-accent)", "font-size": 17, "font-weight": 800 }, String(d.equation_label || "f(x) = ax² + bx + c").slice(0, 28));
    const legNote = mk.svgEl("text", { x: 805, y: 122, fill: "var(--v-ink)", "font-size": 15, "font-weight": 700 }, String(d.summary || "Cek titik potong & puncak").slice(0, 28));
    svg.append(legTitle, legNote);

    frame.appendChild(svg);
    hLayer.appendChild(frame);
    mk.revealSlide(tl, frame, t0 + 0.2, "pop", 0.45, ctx, "pop");
    mk.ambientFloat(tl, curve, curveAt + 0.95, t1 - 0.25, 2.2);
  }

  // =========================================================================
  // 17V3. geometry_canvas: 6 Geometry SVG Presets + Step Cards
  // =========================================================================
  function renderGeometryCanvas(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(3, t1 - t0);
    const mk = MK();
    const preset = d.svg_preset || d.preset || "right_triangle";

    appendHeading(hLayer, d.title || "Bedah Bangun Geometri", d.badge || "GEOMETRI", tl, t0);

    const grid = htmlEl("div", { class: "sp-split-math-grid" });
    const leftFrame = htmlEl("div", { class: "sp-visual-frame" });
    const svg = mk.svgEl("svg", { viewBox: "0 0 480 330", "aria-label": preset });

    const shapes = [];
    if (preset === "circle_tangent") {
      shapes.push(
        mk.svgEl("circle", { cx: 210, cy: 165, r: 95, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 3 }),
        mk.svgEl("line", { x1: 210, y1: 165, x2: 305, y2: 165, stroke: "var(--v-ink)", "stroke-width": 2.5 }),
        mk.svgEl("line", { x1: 305, y1: 45, x2: 305, y2: 285, stroke: "var(--v-correct)", "stroke-width": 3.5 }),
        mk.svgEl("text", { x: 252, y: 155, fill: "var(--v-ink)", "font-size": 15, "font-weight": 800 }, String(d.dim_r || "r")),
        mk.svgEl("text", { x: 318, y: 165, fill: "var(--v-correct)", "font-size": 14, "font-weight": 800 }, "90°")
      );
    } else if (preset === "cube_3d" || preset === "prism_3d") {
      shapes.push(
        mk.svgEl("rect", { x: 130, y: 105, width: 150, height: 150, fill: "none", stroke: "var(--v-accent)", "stroke-width": 3 }),
        mk.svgEl("rect", { x: 190, y: 55, width: 150, height: 150, fill: "none", stroke: "var(--v-ink)", "stroke-width": 2, "stroke-dasharray": "6 5" }),
        mk.svgEl("line", { x1: 130, y1: 105, x2: 190, y2: 55, stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        mk.svgEl("line", { x1: 280, y1: 105, x2: 340, y2: 55, stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        mk.svgEl("line", { x1: 280, y1: 255, x2: 340, y2: 205, stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        mk.svgEl("line", { x1: 130, y1: 255, x2: 190, y2: 205, stroke: "var(--v-muted)", "stroke-width": 2, "stroke-dasharray": "5 5" }),
        mk.svgEl("text", { x: 205, y: 278, fill: "var(--v-ink)", "font-size": 15, "font-weight": 800 }, String(d.dim_a || "s"))
      );
    } else if (preset === "pyramid_3d") {
      shapes.push(
        mk.svgEl("polygon", { points: "120,255 310,255 360,205 170,205", fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        mk.svgEl("line", { x1: 240, y1: 65, x2: 120, y2: 255, stroke: "var(--v-ink)", "stroke-width": 2.5 }),
        mk.svgEl("line", { x1: 240, y1: 65, x2: 310, y2: 255, stroke: "var(--v-ink)", "stroke-width": 2.5 }),
        mk.svgEl("line", { x1: 240, y1: 65, x2: 360, y2: 205, stroke: "var(--v-ink)", "stroke-width": 2.5 }),
        mk.svgEl("line", { x1: 240, y1: 65, x2: 240, y2: 230, stroke: "var(--v-correct)", "stroke-width": 2.5, "stroke-dasharray": "5 5" }),
        mk.svgEl("text", { x: 250, y: 160, fill: "var(--v-correct)", "font-size": 15, "font-weight": 800 }, String(d.dim_h || "t"))
      );
    } else if (preset === "similar_triangles") {
      shapes.push(
        mk.svgEl("polygon", { points: "90,265 390,265 210,60", fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 3 }),
        mk.svgEl("line", { x1: 150, y1: 162, x2: 300, y2: 162, stroke: "var(--v-correct)", "stroke-width": 3 }),
        mk.svgEl("text", { x: 225, y: 152, fill: "var(--v-correct)", "font-size": 14, "font-weight": 800 }, String(d.dim_top || "sejajar"))
      );
    } else {
      // right_triangle
      shapes.push(
        mk.svgEl("polygon", { points: "120,260 360,260 120,75", fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 3.5 }),
        mk.svgEl("polyline", { points: "120,235 145,235 145,260", fill: "none", stroke: "var(--v-ink)", "stroke-width": 2.5 }),
        mk.svgEl("text", { x: 240, y: 286, "text-anchor": "middle", fill: "var(--v-ink)", "font-size": 16, "font-weight": 800 }, String(d.dim_a || "alas")),
        mk.svgEl("text", { x: 96, y: 170, "text-anchor": "end", fill: "var(--v-ink)", "font-size": 16, "font-weight": 800 }, String(d.dim_b || "tinggi")),
        mk.svgEl("text", { x: 265, y: 155, fill: "var(--v-correct)", "font-size": 16, "font-weight": 800 }, String(d.dim_c || "miring"))
      );
    }
    shapes.forEach((s) => svg.appendChild(s));
    leftFrame.appendChild(svg);

    const rightCol = htmlEl("div", { class: "sp-cards-stack" });
    const pts = (d.steps || d.points || []).slice(0, 3);
    const step = (dur * 0.55) / Math.max(1, pts.length);
    const seq = pts.map((p, idx) => {
      const card = makeCard(typeof p === "string" ? { title: `Langkah ${idx + 1}`, body: p } : p);
      rightCol.appendChild(card);
      return { el: card, at: Number(p.at ?? (t0 + 0.5 + idx * step)), dir: "right", ctx, sfx: "pop" };
    });

    grid.append(leftFrame, rightCol);
    hLayer.appendChild(grid);
    mk.revealSlide(tl, leftFrame, t0 + 0.2, "left", 0.45, ctx, "pop");
    mk.scheduleFocusSequence(tl, seq, t1);
  }

  // =========================================================================
  // 18V3. split_story_math: Narrative Context (Left) + Math Model (Right)
  // =========================================================================
  function renderSplitStoryMath(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(3, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Dari Cerita ke Model Matematika", d.badge || "PEMODELAN PM", tl, t0);

    const grid = htmlEl("div", { class: "sp-split-math-grid" });
    const storyPanel = htmlEl("div", { class: "sp-split-panel", "data-autofit-text": "1" }, [
      htmlEl("span", { class: "sp-panel-tag" }, d.story_tag || "KONTEKS SOAL"),
    ]);
    (d.story_points || [d.story_text || ""]).slice(0, 3).forEach((txt) => {
      if (!txt) return;
      storyPanel.appendChild(htmlEl("div", { class: "sp-card-body", html: formatRichText(typeof txt === "string" ? txt : txt.body || txt.title || "") }));
    });

    const mathPanel = htmlEl("div", { class: "sp-split-panel is-math", "data-autofit-text": "1" }, [
      htmlEl("span", { class: "sp-panel-tag" }, d.math_tag || "MODEL MATEMATIKA"),
    ]);
    (d.formulas || d.math_steps || []).slice(0, 3).forEach((f) => {
      const box = htmlEl("div", { class: "sp-katex-row-eq", style: "font-size:21px;padding:6px 0;" });
      renderKatex(box, typeof f === "string" ? f : (f.latex || f.formula || ""), false);
      mathPanel.appendChild(box);
    });

    grid.append(storyPanel, mathPanel);
    hLayer.appendChild(grid);

    mk.revealSlide(tl, storyPanel, t0 + 0.25, "left", 0.45, ctx, "pop");
    mk.revealSlide(tl, mathPanel, t0 + Math.min(1.4, dur * 0.32), "right", 0.48, ctx, "correct");
  }

  // =========================================================================
  // 19V3. data_chart: bar | line | table
  // =========================================================================
  function renderDataChart(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const variant = d.variant || d.chart_type || "bar";
    if (variant === "table") {
      return renderGraphTable(scene, _sGroup, hLayer, tl, ctx);
    }

    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(3, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Pembacaan Grafik Data", d.badge || "ANALISIS DATA", tl, t0);

    const frame = htmlEl("div", { class: "sp-visual-frame" });
    const svg = mk.svgEl("svg", { viewBox: "0 0 1080 320", "aria-label": "Grafik Data" });
    const series = (d.bars || d.points || d.values || [
      { label: "Q1", value: 40 },
      { label: "Q2", value: 68 },
      { label: "Q3", value: 54 },
      { label: "Q4", value: 86 },
    ]).slice(0, 6);
    const maxVal = Math.max(1, ...series.map((s) => Number(s.value ?? s.y ?? 10)));

    svg.appendChild(mk.svgEl("line", { x1: 110, y1: 255, x2: 970, y2: 255, stroke: "var(--v-ink)", "stroke-width": 2.5 }));
    svg.appendChild(mk.svgEl("line", { x1: 110, y1: 35, x2: 110, y2: 255, stroke: "var(--v-ink)", "stroke-width": 2.5 }));

    const span = 780 / Math.max(1, series.length);
    if (variant === "line") {
      const pts = series.map((s, i) => {
        const px = Math.round(170 + i * span);
        const py = Math.round(240 - (Number(s.value ?? s.y ?? 0) / maxVal) * 175);
        return { px, py, label: s.label || `#${i + 1}`, val: s.value ?? s.y ?? 0 };
      });
      const polyD = pts.map((p, i) => `${i === 0 ? "M" : "L"} ${p.px} ${p.py}`).join(" ");
      const path = mk.svgEl("path", { d: polyD, fill: "none", stroke: "var(--v-accent)", "stroke-width": 4, "stroke-linecap": "round" });
      svg.appendChild(path);
      mk.drawPath(tl, path, t0 + 0.4, 0.85);
      pts.forEach((p, idx) => {
        const dot = mk.svgEl("circle", { cx: p.px, cy: p.py, r: 7, fill: "var(--v-correct)" });
        const lbl = mk.svgEl("text", { x: p.px, y: 282, "text-anchor": "middle", fill: "var(--v-ink)", "font-size": 14, "font-weight": 700 }, String(p.label).slice(0, 14));
        const valEl = mk.svgEl("text", { x: p.px, y: p.py - 12, "text-anchor": "middle", fill: "var(--v-accent)", "font-size": 14, "font-weight": 800 }, String(p.val));
        svg.append(dot, lbl, valEl);
        void idx;
      });
    } else {
      series.forEach((s, i) => {
        const val = Number(s.value ?? s.y ?? 0);
        const barH = Math.max(16, Math.round((val / maxVal) * 180));
        const bx = Math.round(145 + i * span);
        const by = 255 - barH;
        const rect = mk.svgEl("rect", {
          x: bx, y: by, width: Math.min(82, Math.floor(span * 0.58)), height: barH, rx: 8,
          fill: i === series.length - 1 ? "var(--v-correct)" : "var(--v-accent)", opacity: "0",
        });
        const lbl = mk.svgEl("text", { x: bx + Math.min(82, Math.floor(span * 0.58)) / 2, y: 282, "text-anchor": "middle", fill: "var(--v-ink)", "font-size": 14, "font-weight": 700 }, String(s.label || `Item ${i + 1}`).slice(0, 14));
        const valT = mk.svgEl("text", { x: bx + Math.min(82, Math.floor(span * 0.58)) / 2, y: by - 10, "text-anchor": "middle", fill: "var(--v-ink)", "font-size": 14, "font-weight": 800 }, String(val));
        svg.append(rect, lbl, valT);
        tl.to(rect, { opacity: 1, duration: 0.4 }, t0 + 0.3 + i * 0.2);
      });
    }

    frame.appendChild(svg);
    hLayer.appendChild(frame);
    if (d.takeaway) {
      const strip = htmlEl("div", { class: "sp-kinetic-strip", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag" }, "INSIGHT"),
        htmlEl("span", { class: "sp-takeaway-inline", html: formatRichText(d.takeaway) }),
      ]);
      hLayer.appendChild(strip);
      mk.revealSlide(tl, strip, t0 + dur * 0.68, "pop", 0.45, ctx, "correct");
    }
  }

  // =========================================================================
  // 20V3. syntax_blocks: Morphological / Syntactic Token Dissection (+ V7 morph_split)
  // =========================================================================
  function renderMorphSplitEditorial(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Logika Morfologi Hidup", d.badge || "AFIKSASI", tl, t0);

    const wrap = htmlEl("div", { class: "sp-morph-v8-wrap" });
    let svgNode = null;
    if (d.svg_prop) {
      const svgRail = renderPropSlot(d.svg_prop, { ...(d.prop_opts || {}), wide: true }, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-morph-svg-strip");
      wrap.appendChild(svgRail);
      svgNode = svgRail.querySelector("svg");
      if (svgNode && Array.isArray(d.svg_highlights)) {
        applySvgSpotlight(svgNode, d.svg_highlights, tl, t0, t1);
      }
    }

    const parts = (d.morph_parts || []).slice(0, 4);
    const stack = htmlEl("div", { class: "sp-morph-editorial" });
    const step = (dur * 0.65) / Math.max(1, parts.length);
    const rowEls = [];

    parts.forEach((mp, idx) => {
      const row = htmlEl("div", { class: "sp-morph-row", "data-autofit-text": "1" });
      const blocksWrap = htmlEl("div", { class: "sp-morph-blocks" });

      const prefEl = htmlEl("span", { class: "sp-morph-block is-affix" }, mp.prefix || "meN-");
      blocksWrap.appendChild(prefEl);

      let headEl = null;
      let vowelEl = null;
      let lockEl = null;
      const tailBlock = mp.stem_tail ? htmlEl("span", { class: "sp-morph-block is-stem-tail" }, mp.stem_tail) : null;

      if (mp.affix_mid) {
        const midEl = htmlEl("span", { class: "sp-morph-block is-affix" }, mp.affix_mid);
        blocksWrap.appendChild(midEl);
        lockEl = htmlEl("span", { class: "sp-morph-lock" }, "🔒 UTUH");
        blocksWrap.appendChild(lockEl);
      }
      if (mp.stem_head) {
        headEl = htmlEl("span", { class: "sp-morph-block is-stem-head" }, mp.stem_head);
        blocksWrap.appendChild(headEl);
      }
      if (mp.trigger_vowel) {
        vowelEl = htmlEl("span", { class: "sp-morph-block is-vowel" }, mp.trigger_vowel);
        blocksWrap.appendChild(vowelEl);
      }
      if (tailBlock) blocksWrap.appendChild(tailBlock);

      if (!mp.affix_mid && (mp.mode === "lock_cluster" || mp.mode === "keep_per" || mp.mode === "suffix_dir")) {
        lockEl = htmlEl("span", { class: "sp-morph-lock" }, mp.mode === "suffix_dir" ? "→ SASARAN" : "🔒 UTUH");
        blocksWrap.appendChild(lockEl);
      }

      const arrowEl = htmlEl("span", { class: "sp-morph-arrow" }, "→");
      const resultEl = htmlEl("span", { class: "sp-morph-result" }, mp.result || "");
      const pillEl = htmlEl("span", { class: "sp-morph-pill" }, mp.pill || "");

      row.append(blocksWrap, arrowEl, resultEl, pillEl);
      stack.appendChild(row);
      rowEls.push({ row, mp });

      const at = Number(mp.at ?? (t0 + 0.35 + idx * step));
      mk.revealSlide(tl, row, Math.max(t0 + 0.08, at - 0.15), "left", 0.34, ctx, "pop");
      mk.revealLetters(tl, [prefEl, vowelEl, tailBlock].filter(Boolean), Math.max(t0 + 0.1, at - 0.05), { stagger: 0.026, duration: 0.26, y: 12, scale: 0.8 });
      mk.morphMelt(
        tl,
        { prefixEl: prefEl, headEl, vowelEl, tailEl: resultEl, lockEl, resultEl },
        at + 0.16,
        mp.mode || "morph_melt",
        ctx
      );
      mk.revealLetters(tl, resultEl, at + 0.58, { stagger: 0.03, duration: 0.28, y: 14, scale: 0.78 });
    });

    // Audio-Synced Row Spotlight (dim siblings while current morph rule is taught)
    rowEls.forEach(({ row, mp }, idx) => {
      const startAt = Number(mp.at ?? (t0 + 0.35 + idx * step));
      const endAt = mp.focus_end != null
        ? Number(mp.focus_end)
        : (idx + 1 < rowEls.length ? Number(rowEls[idx + 1].mp.at ?? startAt + step) - 0.15 : t1 - 0.4);
      mk.highlightTarget(tl, row, rowEls.map((r) => r.row), startAt, endAt, {
        tone: mp.mode === "morph_melt" ? "correct" : "accent",
        scale: 1.015,
        dimOpacity: 0.36,
      });
    });

    wrap.appendChild(stack);
    hLayer.appendChild(wrap);

    if (d.table_bridge_hint) {
      const bridgePill = htmlEl("div", { class: "sp-tree-bridge-pill" }, d.table_bridge_hint);
      hLayer.appendChild(bridgePill);
      mk.revealSlide(tl, bridgePill, Number(d.cues?.bridge_at ?? (t1 - 2.4)), "pop", 0.45, ctx, "correct");
    }

    mk.ambientFloat(tl, stack, t0 + 0.7, t1 - 0.25, 1.8);
  }

  function renderSyntaxBlocks(scene, sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    if (d.editorial_v7 && d.primitive === "morph_split") {
      return renderMorphSplitEditorial(scene, sGroup, hLayer, tl, ctx);
    }
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(3, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Bedah Morfologi & Struktur", d.badge || "SISTEM KATA", tl, t0);

    const rows = (d.rows || d.examples || []).slice(0, 3);
    const stack = htmlEl("div", { class: "sp-syntax-stack" });
    const step = (dur * 0.65) / Math.max(1, rows.length);

    const seq = rows.map((row, idx) => {
      const tokensWrap = htmlEl("div", { class: "sp-syntax-tokens" });
      const tokens = row.tokens || [];
      tokens.forEach((tk, ti) => {
        const toneCls = tk.tone === "danger" ? "is-danger" : tk.tone === "correct" ? "is-correct" : tk.tone === "affix" ? "is-affix" : "";
        tokensWrap.appendChild(
          htmlEl("div", { class: `sp-syntax-token ${toneCls}` }, [
            htmlEl("span", { class: "sp-syntax-word" }, tk.text || tk.word || ""),
            tk.role ? htmlEl("span", { class: "sp-syntax-role" }, tk.role) : null,
          ])
        );
        if (ti < tokens.length - 1) {
          tokensWrap.appendChild(htmlEl("span", { class: "sp-syntax-arrow" }, ti === tokens.length - 2 && row.has_result ? "→" : "+"));
        }
      });

      const rowEl = htmlEl("div", { class: "sp-syntax-row", "data-autofit-text": "1" }, [
        tokensWrap,
        row.meaning ? htmlEl("div", { class: "sp-syntax-meaning", html: formatRichText(row.meaning) }) : null,
      ]);
      stack.appendChild(rowEl);
      return {
        el: rowEl,
        at: Number(row.at ?? (t0 + 0.35 + idx * step)),
        focusEnd: row.focus_end != null ? Number(row.focus_end) : undefined,
        dir: "left",
        ctx,
        sfx: "pop",
      };
    });

    hLayer.appendChild(stack);
    mk.scheduleFocusSequence(tl, seq, t1);
    mk.ambientFloat(tl, stack, t0 + 0.9, t1 - 0.25, 2.0);
  }

  // =========================================================================
  // 13. chapter_stinger (Structural)
  // =========================================================================
  function renderChapterStinger(scene, _sGroup, hLayer, tl) {
    const d = scene.data || {};
    const t0 = scene.start;
    const mk = MK();

    const lineSvg = MK().svgEl("svg", { viewBox: "0 0 360 16", class: "sp-chapter-line-svg", "aria-hidden": "true" });
    const linePath = MK().svgEl("line", { x1: 20, y1: 8, x2: 340, y2: 8, stroke: "var(--v-accent)", "stroke-width": 4, "stroke-linecap": "round" });
    lineSvg.appendChild(linePath);

    const card = htmlEl("div", { class: "sp-chapter-card", "data-autofit-text": "1" }, [
      htmlEl("div", { class: "sp-chapter-modul" }, d.modul_label || "MODUL"),
      lineSvg,
      htmlEl("div", { class: "sp-chapter-title", html: formatRichText(d.title || "") }),
    ]);
    hLayer.appendChild(card);
    mk.springSwing(tl, card, t0 + 0.04, { scale: 0.92, y: 10 });
    mk.drawPath(tl, linePath, t0 + 0.14, 0.55);
  }

  // =========================================================================
  // 14. quiz_split (Structural): Left SVG + Interactive Right Quiz (2opt | pq_4opt | ds_5opt)
  // =========================================================================
  function renderQuizSplit(scene, sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const mk = MK();
    const qp = ctx.timeline.quiz_pause || d.quiz_pause || { start: t0 + 27, end: t0 + 31.5, answer_start: t0 + 31.5 };
    const tm = d.timings || {};

    // Determine quiz variant & options list
    let optList = [];
    if (Array.isArray(d.options) && d.options.length > 0) {
      optList = d.options.map((o, i) => ({
        key: String(o.key || String.fromCharCode(65 + i)).toUpperCase(),
        text: String(o.text || o.label || ""),
      }));
    } else {
      const keys = ["A", "B", "C", "D", "E"];
      keys.forEach((k) => {
        const val = d[`option_${k.toLowerCase()}`];
        if (val !== undefined && val !== null && String(val).trim() !== "") {
          optList.push({ key: k, text: String(val) });
        }
      });
    }
    if (optList.length < 2) {
      optList = [
        { key: "A", text: d.option_a || "Opsi A" },
        { key: "B", text: d.option_b || "Opsi B" },
      ];
    }
    const variant = d.variant || (optList.length >= 5 ? "ds_5opt" : optList.length === 4 ? "pq_4opt" : "2opt");
    const activeKeys = optList.map((o) => o.key);
    const correctOpt = String(d.correct || "B").trim().toUpperCase();

    const countdownStart = qp.start;
    const answerStart = qp.answer_start;
    const overlayIn = Math.min(tm.overlay_in ?? t0 + 1.2, Math.max(t0 + 0.2, countdownStart - 5.0));
    const premiseIn = tm.premise_in ?? overlayIn + 0.15;
    const questionIn = Math.min(tm.question_in ?? overlayIn + 1.2, Math.max(premiseIn + 0.2, countdownStart - 3.6));
    const markIn = tm.mark_in ?? questionIn + 0.5;
    const optStartIn = Math.min(tm.opt_a_in ?? questionIn + 0.9, Math.max(questionIn + 0.3, countdownStart - 2.4));
    const availOptSpan = Math.max(0.8, countdownStart - 0.55 - optStartIn);
    const maxStagger = availOptSpan / Math.max(1, optList.length);
    const optStagger = optList.length > 2
      ? Math.min(0.45, maxStagger)
      : Math.min(tm.opt_b_in ? (tm.opt_b_in - optStartIn) : 2.2, maxStagger);
    const lastOptIn = optStartIn + Math.max(0, optList.length - 1) * optStagger;
    const waitIn = tm.wait_in ?? Math.min(countdownStart - 0.25, lastOptIn + 0.45);
    const eliminateAt = tm.eliminate_wrong ?? answerStart + 3.5;

    // Left panel: ALWAYS render an acting SVG prop inside .sp-quiz-left-svg-wrap (x: 48..452, y: 96..584)
    const leftWrap = htmlEl("div", { class: "sp-quiz-left-svg-wrap" });
    const propRes = SP().renderProp(
      d.svg_prop || "quiz_context_badge",
      {
        ...(d.prop_opts || {}),
        svg_preset: d.svg_preset || d.left_mode,
        left_mode: d.left_mode,
        left_badge: d.left_badge,
        left_footer_1: d.left_footer_1,
        left_footer_2: d.left_footer_2,
      },
      {
        tl,
        t0,
        t1,
        ctx,
        mk,
        cues: {
          ...(d.cues || {}),
          premise_at: premiseIn,
          question_at: questionIn,
          opt_a_at: optStartIn,
          opt_b_at: optStartIn + optStagger,
          answer_at: answerStart,
        },
      }
    );
    if (propRes && propRes.svg) {
      leftWrap.appendChild(propRes.svg);
      mk.ambientFloat(tl, propRes.svg, t0 + 1.0, t1 - 0.3, 2.2);
    }
    hLayer.appendChild(leftWrap);
    mk.revealMaskText(tl, leftWrap, t0 + 0.1, 0.45);

    const winGlowWrap = mk.svgEl("g", { transform: "translate(860, 430)" });
    const winGlowRing = mk.svgEl("circle", { cx: 0, cy: 0, r: 64, fill: "none", stroke: "var(--v-correct)", "stroke-width": 4, "stroke-opacity": "0.55" });
    gsap.set(winGlowRing, { autoAlpha: 0, scale: 0.6, transformOrigin: "0px 0px" });
    winGlowWrap.appendChild(winGlowRing);
    sGroup.appendChild(winGlowWrap);

    const quizOverlay = document.getElementById("quiz-overlay");
    const quizPremiseRow = document.getElementById("quiz-premise-row");
    const quizPhaseBadge = quizOverlay?.querySelector(".quiz-phase-badge");
    const quizFactEl = quizOverlay?.querySelector(".quiz-premise-fact");
    const quizConcEl = quizOverlay?.querySelector(".quiz-premise-conc");
    const quizQuestionBox = document.getElementById("quiz-question-box");
    const quizWaitBar = document.getElementById("quiz-wait-bar");
    const quizRingWrap = document.getElementById("quiz-ring-wrap");
    const quizRingProg = document.getElementById("quiz-ring-progress");
    const quizRingNum = document.getElementById("quiz-ring-num");
    const quizWaitHint = document.getElementById("quiz-wait-hint");
    const quizSkipBtn = document.getElementById("quiz-skip-btn");
    const quizAnswerBanner = document.getElementById("quiz-answer-banner");
    const quizAnsTitle = document.getElementById("quiz-ans-title");
    const quizAnsSub = document.getElementById("quiz-ans-sub");

    if (quizOverlay) quizOverlay.dataset.variant = variant;
    const hasPremise = Boolean((d.premise_fact && String(d.premise_fact).trim()) || (d.premise_conc && String(d.premise_conc).trim()));
    if (quizPremiseRow) quizPremiseRow.hidden = !hasPremise;
    if (quizPhaseBadge) quizPhaseBadge.textContent = d.badge || "KUIS KILAT • BABAK 4";
    if (quizFactEl) quizFactEl.innerHTML = formatRichText(d.premise_fact || "");
    if (quizConcEl) quizConcEl.innerHTML = formatRichText(d.premise_conc || "");
    if (quizQuestionBox) {
      const qRaw = String(d.question || "");
      const kw = String(d.keyword_mark || "").trim();
      if (kw && qRaw.toLowerCase().includes(kw.toLowerCase())) {
        const idx = qRaw.toLowerCase().indexOf(kw.toLowerCase());
        quizQuestionBox.innerHTML = `${formatRichText(qRaw.slice(0, idx))}<span id="quiz-keyword-mark" class="quiz-keyword-mark">${formatRichText(qRaw.slice(idx, idx + kw.length))}</span>${formatRichText(qRaw.slice(idx + kw.length))}`;
      } else {
        quizQuestionBox.innerHTML = formatRichText(qRaw);
      }
    }
    const quizKeywordMark = document.getElementById("quiz-keyword-mark");

    const allKeys = ["A", "B", "C", "D", "E"];
    const optEls = {};
    const optStatusEls = {};
    allKeys.forEach((k) => {
      const el = document.getElementById(`quiz-opt-${k.toLowerCase()}`);
      const stEl = document.getElementById(`quiz-opt-${k.toLowerCase()}-status`);
      const found = optList.find((o) => o.key === k);
      if (el) {
        if (found) {
          el.hidden = false;
          const txtEl = el.querySelector(".quiz-opt-text");
          if (txtEl) txtEl.innerHTML = formatRichText(found.text);
          optEls[k] = el;
          optStatusEls[k] = stEl;
        } else {
          el.hidden = true;
          el.onclick = null;
        }
      }
    });

    const ringCirc = 2 * Math.PI * 26;
    if (quizRingProg) gsap.set(quizRingProg, { strokeDasharray: ringCirc, strokeDashoffset: 0 });
    if (quizOverlay) gsap.set(quizOverlay, { opacity: 0 });
    if (quizPremiseRow && hasPremise) gsap.set(quizPremiseRow, { opacity: 0, y: 10 });
    if (quizQuestionBox) gsap.set(quizQuestionBox, { opacity: 0, y: 10 });
    activeKeys.forEach((k, idx) => {
      const el = optEls[k];
      if (el) gsap.set(el, { opacity: 0, x: idx % 2 === 0 ? -24 : 24 });
    });
    if (quizWaitBar) gsap.set(quizWaitBar, { opacity: 0 });
    if (quizAnswerBanner) gsap.set(quizAnswerBanner, { opacity: 0, y: 8 });
    if (quizKeywordMark) gsap.set(quizKeywordMark, { "--mark-progress": 0 });

    activeKeys.forEach((k) => {
      const el = optEls[k];
      if (!el) return;
      el.onclick = () => {
        if (ctx.state.interactiveQuizEnabled && !ctx.state.quizAnswered && ctx.state.currentTime >= optStartIn && ctx.state.currentTime < answerStart) {
          if (correctOpt !== k) {
            el.classList.remove("is-shaking");
            void el.offsetWidth;
            el.classList.add("is-shaking");
          }
          ctx.selectQuizOption(k);
        }
      };
    });
    if (quizSkipBtn) {
      quizSkipBtn.onclick = () => ctx.skipQuiz();
    }

    tl.to(quizOverlay, { opacity: 1, duration: 0.35 }, overlayIn);
    if (quizPremiseRow && hasPremise) {
      tl.to(quizPremiseRow, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, premiseIn);
    }
    tl.to(quizQuestionBox, { opacity: 1, y: 0, duration: 0.45, ease: "power3.out" }, questionIn);
    if (quizKeywordMark) {
      mk.sweepHighlighter(tl, quizKeywordMark, markIn, 0.55);
    }
    activeKeys.forEach((k, idx) => {
      const el = optEls[k];
      const optAt = Math.min(waitIn - 0.25, optStartIn + idx * optStagger);
      tl.call(() => ctx.sfx("pop"), null, optAt);
      if (el) tl.to(el, { opacity: 1, x: 0, duration: 0.42, ease: "power3.out" }, optAt);
    });

    tl.to(quizWaitBar, { opacity: 1, duration: 0.35, ease: "power2.out" }, waitIn);
    tl.call(() => ctx.sfx("tick"), null, countdownStart);
    tl.call(() => ctx.sfx("tick"), null, countdownStart + 1.06);
    tl.call(() => ctx.sfx("tick"), null, countdownStart + 2.13);
    if (quizRingProg) {
      tl.to(quizRingProg, { strokeDashoffset: ringCirc, duration: Math.max(0.5, answerStart - countdownStart), ease: "none" }, countdownStart);
    }
    tl.to(quizWaitBar, { opacity: 0, duration: 0.2 }, Math.max(waitIn + 0.4, answerStart - 0.14));

    tl.call(() => ctx.sfx("correct"), null, answerStart);
    tl.to(quizAnswerBanner, { opacity: 1, y: 0, duration: 0.5, ease: "power3.out" }, answerStart);
    tl.to(winGlowRing, { autoAlpha: 0.85, scale: 1.45, duration: 0.5, ease: "power2.out" }, answerStart)
      .to(winGlowRing, { autoAlpha: 0, scale: 1.7, duration: 0.45 }, answerStart + 0.5);
    mk.sparkBurst(tl, sGroup, 860, 430, "var(--v-correct)", answerStart + 0.04, 8, 95);
    tl.call(() => ctx.sfx("cross"), null, eliminateAt);
    tl.to(quizOverlay, { opacity: 0, duration: 0.3 }, scene.end - 0.32);

    return function onQuizTick(t) {
      const sel = ctx.state.selectedQuizOption;
      const interactive = ctx.state.interactiveQuizEnabled;
      const answered = ctx.state.quizAnswered;
      const revealed = t >= answerStart - 0.04;
      const optionsActive = t >= optStartIn - 0.05 && t < answerStart - 0.04 && interactive && !answered;

      if (quizOverlay) {
        quizOverlay.classList.toggle("is-active", t >= overlayIn - 0.3 && t < scene.end - 0.15);
      }
      activeKeys.forEach((k) => {
        optEls[k]?.classList.toggle("is-interactive", optionsActive);
      });
      if (quizWaitBar) {
        quizWaitBar.classList.toggle("is-interactive", optionsActive);
      }
      if (quizRingNum && t >= waitIn && t <= qp.end + 0.1) {
        const rem = Math.max(1, Math.ceil((qp.end - t) / (Math.max(0.3, qp.end - qp.start) / 3)));
        quizRingNum.textContent = String(Math.min(3, rem));
      }
      if (quizRingWrap && quizWaitHint && quizSkipBtn) {
        if (interactive) {
          quizRingWrap.style.display = "none";
          quizSkipBtn.style.display = answered ? "none" : "inline-flex";
          if (sel === correctOpt) quizWaitHint.textContent = "✓ Tepat Sekali! Lanjut ke pembahasan...";
          else if (sel && sel !== correctOpt) quizWaitHint.textContent = "✕ Kurang Tepat — simak pembahasannya";
          else quizWaitHint.textContent = "Pilih jawabanmu untuk melanjutkan";
        } else {
          quizRingWrap.style.display = "block";
          quizSkipBtn.style.display = "none";
          quizWaitHint.textContent = "Pikirkan jawabanmu (Mode Nonton)";
        }
      }

      if (!revealed) {
        activeKeys.forEach((k) => {
          const el = optEls[k];
          const st = optStatusEls[k];
          const isSel = sel === k;
          el?.classList.toggle("is-selected", isSel && !answered);
          el?.classList.toggle("is-correct", answered && isSel && k === correctOpt);
          el?.classList.toggle("is-wrong", answered && isSel && k !== correctOpt);
          el?.classList.remove("is-eliminated");
          if (st) {
            st.className = "quiz-opt-status" + (answered && isSel ? (k === correctOpt ? " is-correct" : " is-danger") : isSel ? " is-accent" : "");
            st.textContent = answered && isSel ? (k === correctOpt ? "✓ Tepat!" : "✕ Salah") : isSel ? "● Pilihanmu" : "";
          }
        });
      } else {
        activeKeys.forEach((k) => {
          const el = optEls[k];
          const st = optStatusEls[k];
          const isCorr = k === correctOpt;
          const isSelWrong = sel === k && !isCorr;
          el?.classList.remove("is-selected");
          el?.classList.toggle("is-correct", isCorr);
          el?.classList.toggle("is-wrong", isSelWrong);
          el?.classList.toggle("is-eliminated", !isCorr && t >= eliminateAt);
          if (st) {
            if (isCorr) {
              st.className = "quiz-opt-status is-correct";
              st.textContent = sel === correctOpt ? "✓ Pilihanmu Tepat!" : "✓ Kunci";
            } else {
              st.className = "quiz-opt-status is-danger";
              if (isSelWrong) st.textContent = "✕ Kurang Tepat";
              else if (t >= eliminateAt) st.textContent = "✕ Eliminasi";
              else st.textContent = "";
            }
          }
        });

        if (quizAnswerBanner && quizAnsTitle && quizAnsSub) {
          const isWrongSel = Boolean(sel && sel !== correctOpt);
          quizAnswerBanner.classList.toggle("is-wrong-pick", isWrongSel);
          if (sel === correctOpt) quizAnsTitle.textContent = d.anchor_title_correct || `✓ Tepat Sekali! — Kunci Opsi ${correctOpt}`;
          else if (isWrongSel) quizAnsTitle.textContent = d.anchor_title_wrong || `✕ Kurang Tepat — Jawabannya Opsi ${correctOpt}`;
          else quizAnsTitle.textContent = d.anchor_title_default || `Kunci: Opsi ${correctOpt}`;
          quizAnsSub.innerHTML = formatRichText(d.anchor_sub || "");
        }
      }
    };
  }

  // =========================================================================
  // 15. end_card (Structural)
  // =========================================================================
  function renderEndCard(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const mk = MK();

    const checkSvg = mk.svgEl("svg", { viewBox: "0 0 64 64", class: "sp-end-check-svg", "aria-hidden": "true" });
    const ring = mk.svgEl("circle", { cx: 32, cy: 32, r: 28, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 3.5 });
    const tick = mk.svgEl("path", { d: "M20 33 L28 41 L44 24", fill: "none", stroke: "var(--v-correct)", "stroke-width": 4.5, "stroke-linecap": "round", "stroke-linejoin": "round" });
    checkSvg.append(ring, tick);

    const replayBtn = htmlEl("button", { type: "button", id: "end-replay-btn", class: "sp-end-replay-btn" }, d.button_label || "↻ Ulangi Materi");
    replayBtn.addEventListener("click", () => ctx.replay());

    const brand = htmlEl("div", { class: "sp-end-brand" }, d.title || "skolace.my.id");
    const sub = htmlEl("div", { class: "sp-end-sub", html: formatRichText(d.subtitle || "Materi Selesai") });
    const card = htmlEl("div", { class: "sp-end-card", "data-autofit-text": "1" }, [
      checkSvg,
      brand,
      sub,
      replayBtn,
    ]);
    hLayer.appendChild(card);

    mk.springSwing(tl, card, Math.max(0, t0 - 0.08), { y: 18, scale: 0.96 });
    mk.drawPath(tl, ring, Math.max(0, t0), 0.45);
    mk.drawPath(tl, tick, Math.max(0, t0 + 0.2), 0.38);

    return function onEndTick(t) {
      replayBtn.style.pointerEvents = t >= t0 - 0.15 ? "auto" : "none";
    };
  }

  // =========================================================================
  // 16. word_spell_morph (Kinetic Letter-by-Letter Spell + Live Char Surgery)
  // =========================================================================
  function splitWordWithOps(wordSpec) {
    const initial = String(wordSpec.initial || wordSpec.word || "");
    const rawOps = Array.isArray(wordSpec.ops) ? wordSpec.ops : [];
    const ops = rawOps
      .map((op, idx) => ({
        opIdx: idx,
        type: op.type || "swap_char",
        atIdx: Math.max(0, Math.min(initial.length, Number(op.at_idx ?? op.index ?? 0))),
        delLen: Math.max(0, Number(op.del_len ?? (op.type === "insert_char" ? 0 : 1))),
        replacement: String(op.replacement ?? op.to ?? ""),
        pill: op.pill || wordSpec.pill || "",
      }))
      .sort((a, b) => a.atIdx - b.atIdx);

    const parts = [];
    let cursor = 0;
    ops.forEach((op) => {
      if (op.atIdx > cursor) {
        parts.push({ kind: "plain", text: initial.slice(cursor, op.atIdx) });
      }
      const deletedText = op.delLen > 0 ? initial.slice(op.atIdx, op.atIdx + op.delLen) : "";
      parts.push({
        kind: "op",
        opIdx: op.opIdx,
        type: op.type,
        deletedText,
        replacement: op.replacement,
        pill: op.pill,
      });
      cursor = Math.max(cursor, op.atIdx + op.delLen);
    });
    if (cursor < initial.length) {
      parts.push({ kind: "plain", text: initial.slice(cursor) });
    }
    return parts;
  }

  function renderWordSpellMorph(scene, sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    if (d.editorial_v7 && d.primitive === "morph_split") {
      return renderMorphSplitEditorial(scene, sGroup, hLayer, tl, ctx);
    }
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Bedah Huruf Kata Baku", d.badge || "EJAAN BAKU", tl, t0);

    const variant = d.variant || "sequential";
    const words = Array.isArray(d.words) ? d.words : [];
    const actions = Array.isArray(d.actions) ? d.actions : [];

    const root = htmlEl("div", { class: `sp-wsm-root is-${variant}` });
    if (d.svg_prop) {
      const svgStrip = renderPropSlot(d.svg_prop, { ...(d.prop_opts || {}), wide: true }, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-wsm-svg-strip");
      root.appendChild(svgStrip);
      const renderedSvg = svgStrip.querySelector("svg");
      if (renderedSvg && Array.isArray(d.svg_highlights)) {
        applySvgSpotlight(renderedSvg, d.svg_highlights, tl, t0, t1);
      }
    }
    const chipsBar = variant === "sequential" ? htmlEl("div", { class: "sp-wsm-chips" }) : null;
    if (chipsBar) root.appendChild(chipsBar);

    const stage = htmlEl("div", { class: `sp-wsm-stage is-${variant}` });
    root.appendChild(stage);
    hLayer.appendChild(root);

    const wordRefs = {};
    const chipRefs = {};

    words.forEach((w, wIdx) => {
      const wid = w.id || `word_${wIdx}`;
      const card = htmlEl("div", { class: "sp-card sp-wsm-card", "data-autofit-text": "1" });
      const topBar = htmlEl("div", { class: "sp-wsm-top-bar" });
      const badgeWrap = htmlEl("div", { class: "sp-wsm-badge-stack" });
      const badgeWrong = htmlEl("span", { class: "sp-wsm-badge is-danger" }, w.initial_badge || "TIDAK BAKU");
      const badgeRight = htmlEl("span", { class: "sp-wsm-badge is-correct" }, w.final_badge || "✓ BAKU");
      gsap.set(badgeWrong, { autoAlpha: w.starts_valid ? 0 : 1 });
      gsap.set(badgeRight, { autoAlpha: w.starts_valid ? 1 : 0 });
      badgeWrap.append(badgeWrong, badgeRight);

      const pillEl = htmlEl("span", { class: "sp-wsm-morph-pill" }, w.pill || "");
      gsap.set(pillEl, { autoAlpha: 0, y: 8 });
      topBar.append(badgeWrap, pillEl);

      const tilesRow = htmlEl("div", { class: "sp-wsm-tiles" });
      const parts = splitWordWithOps(w);
      const spellTiles = [];
      const opNodes = {};

      parts.forEach((pt) => {
        if (pt.kind === "plain") {
          for (const ch of pt.text) {
            const tile = htmlEl("span", { class: "sp-char-tile" }, ch);
            tilesRow.appendChild(tile);
            spellTiles.push(tile);
          }
        } else {
          const slotWrap = htmlEl("span", { class: "sp-char-slot" });
          let wrongGroup = null;
          let strikeLine = null;
          const wrongTiles = [];

          if (pt.deletedText) {
            wrongGroup = htmlEl("span", { class: "sp-char-wrong-group" });
            for (const ch of pt.deletedText) {
              const wt = htmlEl("span", { class: "sp-char-tile is-wrong-slot" }, ch);
              wrongGroup.appendChild(wt);
              wrongTiles.push(wt);
              spellTiles.push(wt);
            }
            const strikeSvg = mk.svgEl("svg", { viewBox: "0 0 100 100", preserveAspectRatio: "none", class: "sp-char-strike-svg", "aria-hidden": "true" });
            strikeLine = mk.svgEl("line", { x1: 8, y1: 86, x2: 92, y2: 14, stroke: "var(--v-danger)", "stroke-width": 10, "stroke-linecap": "round" });
            strikeSvg.appendChild(strikeLine);
            mk.prepDraw(strikeLine, 140);
            wrongGroup.appendChild(strikeSvg);
            slotWrap.appendChild(wrongGroup);
          }

          let rightGroup = null;
          if (pt.replacement) {
            rightGroup = htmlEl("span", { class: "sp-char-right-group" });
            for (const ch of pt.replacement) {
              const rt = htmlEl("span", { class: "sp-char-tile is-right-slot" }, ch);
              rightGroup.appendChild(rt);
            }
            gsap.set(rightGroup, { maxWidth: 0, opacity: 0, scale: 0.35, y: -18 });
            slotWrap.appendChild(rightGroup);
          }

          tilesRow.appendChild(slotWrap);
          opNodes[pt.opIdx] = { wrongGroup, wrongTiles, strikeLine, rightGroup, pill: pt.pill, type: pt.type };
        }
      });

      const noteEl = htmlEl("div", { class: "sp-wsm-note", html: formatRichText(w.note || "") });
      gsap.set(noteEl, { autoAlpha: w.note ? 0.88 : 0 });

      card.append(topBar, tilesRow, noteEl);
      stage.appendChild(card);

      if (variant === "sequential" || (d.editorial_v8 && variant === "grid")) {
        gsap.set(card, { autoAlpha: wIdx === 0 ? 1 : 0, y: wIdx === 0 ? 0 : 12 });
      } else {
        gsap.set(card, { autoAlpha: 1 });
      }

      if (chipsBar) {
        const chip = htmlEl("div", { class: "sp-wsm-chip" }, [
          htmlEl("span", { class: "sp-wsm-chip-old" }, w.initial || ""),
          htmlEl("span", { class: "sp-wsm-chip-arr" }, "→"),
          htmlEl("span", { class: "sp-wsm-chip-new" }, w.target || w.initial || ""),
        ]);
        gsap.set(chip, { autoAlpha: 0, scale: 0.85, maxWidth: 0, paddingLeft: 0, paddingRight: 0, borderWidth: 0 });
        chipsBar.appendChild(chip);
        chipRefs[wid] = chip;
      }

      wordRefs[wid] = { spec: w, card, badgeWrong, badgeRight, pillEl, noteEl, spellTiles, opNodes, idx: wIdx };
    });

    // Execute explicit audio-synced actions (or fallback auto-schedule if no actions passed)
    const effectiveActions = actions.length > 0
      ? actions
      : words.flatMap((w, idx) => {
          const wid = w.id || `word_${idx}`;
          const span = (dur * 0.85) / Math.max(1, words.length);
          const wt = t0 + 0.3 + idx * span;
          const evs = [{ at: wt, target: wid, type: "spell" }];
          if (Array.isArray(w.ops) && w.ops.length > 0) {
            evs.push({ at: wt + span * 0.45, target: wid, type: w.ops[0].type || "swap_char", op_idx: 0 });
          }
          if (variant === "sequential" && idx < words.length - 1) {
            evs.push({ at: wt + span * 0.88, target: wid, type: "dock_chip" });
          }
          return evs;
        });

    effectiveActions.forEach((act) => {
      const ref = wordRefs[act.target];
      if (!ref) return;
      const at = Math.max(t0, Math.min(t1 - 0.25, Number(act.at ?? t0 + 0.3)));
      const opIdx = Number(act.op_idx ?? 0);
      const op = ref.opNodes[opIdx];

      if (act.type === "spell") {
        if (variant === "sequential" || (d.editorial_v8 && variant === "grid")) {
          tl.to(ref.card, { autoAlpha: 1, scale: 1, y: 0, duration: 0.22, ease: "power2.out" }, Math.max(t0, at - 0.1));
        }
        if (d.editorial_v8 || d.editorial_v7) {
          mk.revealLetters(tl, ref.spellTiles, at, { stagger: Number(act.stagger ?? 0.032), duration: 0.32, y: 20, scale: 0.72 });
        } else {
          mk.spellLetters(tl, ref.spellTiles, at, Number(act.stagger ?? 0.042), ctx);
        }
        tl.to(ref.noteEl, { autoAlpha: act.hide_note ? 0 : 0.9, duration: 0.25 }, at + 0.2);
      } else if (act.type === "highlight_card") {
        const allCards = Object.values(wordRefs).map((r) => r.card);
        mk.highlightTarget(tl, ref.card, allCards, at, act.end != null ? Number(act.end) : at + 2.8, {
          tone: act.tone || "accent",
          scale: 1.05,
          dimOpacity: 0.32,
        });
      } else if (act.type === "highlight_char") {
        if (op && op.wrongTiles.length) {
          tl.call(() => ctx.sfx("cross"), null, at);
          op.wrongTiles.forEach((wt) => {
            tl.to(wt, {
              scale: 1.3,
              color: "var(--v-danger)",
              borderColor: "var(--v-danger)",
              backgroundColor: "var(--v-danger-bg)",
              duration: 0.2,
              ease: "back.out(1.7)",
            }, at);
          });
          mk.microShakeEl(tl, op.wrongGroup, at + 0.05, 3, 0.2);
        }
        if (act.pill || (op && op.pill)) {
          tl.set(ref.pillEl, { textContent: act.pill || op.pill }, at);
          tl.to(ref.pillEl, { autoAlpha: 1, y: 0, duration: 0.24, ease: "power2.out" }, at);
        }
      } else if (["swap_char", "swap_suffix", "insert_char", "delete_char"].includes(act.type)) {
        const burstX = variant === "dual" ? (ref.idx === 0 ? 360 : 920) : 640;
        const burstY = variant === "grid" ? (ref.idx < 2 ? 255 : 445) : 335;
        if ((d.editorial_v8 || d.editorial_v7) && op) {
          if (op.wrongTiles && op.wrongTiles.length) {
            op.wrongTiles.forEach((wt) => {
              tl.to(wt, { color: "var(--v-danger)", borderColor: "var(--v-danger)", backgroundColor: "var(--v-danger-bg)", duration: 0.16 }, at);
            });
          }
          mk.heroLetterOp(tl, {
            wrongGroup: op.wrongGroup,
            rightGroup: op.rightGroup,
            strikeEl: op.strikeLine,
            pillEl: ref.pillEl,
            overlaySvg: sGroup,
            burstX,
            burstY,
          }, at, act.type, ctx);
        } else {
          const hasDel = Boolean(op && op.wrongGroup);
          if (hasDel) {
            op.wrongTiles.forEach((wt) => {
              tl.to(wt, {
                scale: 1.22,
                color: "var(--v-danger)",
                borderColor: "var(--v-danger)",
                backgroundColor: "var(--v-danger-bg)",
                duration: 0.18,
              }, at);
            });
            mk.microShakeEl(tl, op.wrongGroup, at + 0.04, 5, 0.18);
            if (op.strikeLine) {
              mk.drawPath(tl, op.strikeLine, at + 0.12, 0.22, "power2.out", 140);
            }
            mk.collapseTile(tl, op.wrongGroup, at + 0.34, 0.24);
          }
          if (op && op.rightGroup) {
            const insAt = at + (hasDel ? 0.36 : 0.04);
            const rightTiles = Array.from(op.rightGroup.children || []);
            gsap.set(op.rightGroup, { maxWidth: 0, opacity: 0, scale: 0.35, y: -18 });
            tl.to(op.rightGroup, {
              maxWidth: Math.max(90, rightTiles.length * 76 + 16),
              opacity: 1,
              scale: 1,
              y: 0,
              duration: 0.38,
              ease: "back.out(1.9)",
            }, insAt);
          }
        }
        const fxAt = at + (op && op.wrongGroup ? 0.34 : 0.12);
        tl.call(() => ctx.sfx("correct"), null, fxAt);
        mk.sparkBurst(tl, sGroup, burstX, burstY, "var(--v-correct)", fxAt, 8, 56);
        tl.to(ref.badgeWrong, { autoAlpha: 0, duration: 0.18 }, fxAt);
        tl.to(ref.badgeRight, { autoAlpha: 1, duration: 0.26, ease: "back.out(1.6)" }, fxAt + 0.06);
        tl.to(ref.card, { borderColor: "var(--v-correct)", duration: 0.3 }, fxAt + 0.05);
        if (act.pill || (op && op.pill)) {
          tl.set(ref.pillEl, { textContent: act.pill || op.pill }, fxAt);
          tl.to(ref.pillEl, { autoAlpha: 1, y: 0, duration: 0.26 }, fxAt);
        }
        if (act.note) {
          tl.set(ref.noteEl, { textContent: act.note }, fxAt);
          tl.to(ref.noteEl, { autoAlpha: 1, duration: 0.24 }, fxAt);
        }
      } else if (act.type === "note") {
        if (act.pill) {
          tl.set(ref.pillEl, { textContent: act.pill }, at);
          tl.to(ref.pillEl, { autoAlpha: 1, scale: 1.08, duration: 0.2 }, at)
            .to(ref.pillEl, { scale: 1, duration: 0.2 }, at + 0.22);
        }
        if (act.note) {
          tl.set(ref.noteEl, { textContent: act.note }, at);
        }
      } else if (act.type === "dock_chip") {
        const chip = chipRefs[act.target];
        tl.to(ref.card, { autoAlpha: 0, scale: 0.88, y: -18, duration: 0.24, ease: "power2.in" }, at);
        if (chip) {
          tl.to(chip, {
            autoAlpha: 1,
            scale: 1,
            maxWidth: 320,
            paddingLeft: 12,
            paddingRight: 12,
            borderWidth: 1.5,
            duration: 0.34,
            ease: "back.out(1.5)",
          }, at + 0.08);
        }
      }
    });

    mk.ambientFloat(tl, stage, t0 + 0.8, t1 - 0.25, 2.0);
  }

  // =========================================================================
  // 17. rule_transform_lab (+ V7 Living Taxonomy Tree)
  // =========================================================================
  function renderTaxonomyTreeEditorial(scene, _sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Peta Klasifikasi Pola", d.badge || "BABAK 1 • PETA KONSEP", tl, t0);

    const branches = (d.branches || []).slice(0, 4);
    const outer = htmlEl("div", { class: "sp-tree-v8-wrap" });

    if (d.svg_prop) {
      const svgRail = renderPropSlot(d.svg_prop, { ...(d.prop_opts || {}), wide: true }, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-tree-svg-strip");
      outer.appendChild(svgRail);
      const renderedSvg = svgRail.querySelector("svg");
      if (renderedSvg && Array.isArray(d.svg_highlights)) {
        applySvgSpotlight(renderedSvg, d.svg_highlights, tl, t0, t1);
      }
    }

    const grid = htmlEl("div", { class: "sp-tree-editorial" });

    // Left trunk with animated SVG tree branches
    const trunkCol = htmlEl("div", { class: "sp-tree-trunk-col" });
    const rootNode = htmlEl("div", { class: "sp-tree-root-node", "data-autofit-text": "1" }, [
      htmlEl("span", { class: "sp-card-tag" }, "PETA POLA"),
      htmlEl("div", { class: "sp-tree-root-title" }, d.title || "Klasifikasi Inti"),
    ]);
    const treeSvg = mk.svgEl("svg", { viewBox: "0 0 120 300", class: "sp-tree-lines-svg", "aria-hidden": "true" });
    const spine = mk.svgEl("line", { x1: 20, y1: 24, x2: 20, y2: 274, stroke: "var(--v-accent)", "stroke-width": 3, "stroke-linecap": "round" });
    treeSvg.appendChild(spine);
    mk.drawPath(tl, spine, t0 + 0.15, 0.5);

    trunkCol.append(rootNode, treeSvg);
    mk.revealSlide(tl, rootNode, t0 + 0.1, "left", 0.42, ctx, "pop");

    const branchesCol = htmlEl("div", { class: "sp-tree-branches-col" });
    const step = (dur * 0.65) / Math.max(1, branches.length);
    const allBrEls = [];
    const seq = branches.map((br, idx) => {
      const yPos = 34 + idx * (branches.length <= 2 ? 120 : 74);
      const bLine = mk.svgEl("path", {
        d: `M 20 ${yPos} Q 65 ${yPos} 112 ${yPos}`,
        fill: "none", stroke: "var(--v-accent)", "stroke-width": 2.8, "stroke-linecap": "round",
      });
      treeSvg.appendChild(bLine);

      const exEl = htmlEl("span", { class: "sp-tree-branch-ex" }, br.example || "");
      const brEl = htmlEl("div", { class: "sp-tree-branch", "data-autofit-text": "1" }, [
        htmlEl("div", { class: "sp-tree-branch-head" }, [
          htmlEl("span", { class: "sp-card-tag" }, br.tag || `KELAS ${idx + 1}`),
          exEl,
        ]),
        htmlEl("div", { class: "sp-tree-branch-rule", html: formatRichText(br.label || "") }),
      ]);
      branchesCol.appendChild(brEl);
      allBrEls.push(brEl);

      const at = Number(br.at ?? (t0 + 0.45 + idx * step));
      mk.drawPath(tl, bLine, Math.max(t0 + 0.2, at - 0.12), 0.34);
      if (br.example) {
        mk.revealLetters(tl, exEl, at + 0.08, { stagger: 0.028, duration: 0.26, y: 12, scale: 0.8 });
      }
      return {
        el: brEl,
        at,
        focusEnd: br.focus_end != null ? Number(br.focus_end) : undefined,
        dir: "right",
        ctx,
        sfx: "pop",
      };
    });

    // V8 Pillar 2 Audio-Synced Branch Spotlight + Sibling Dim
    branches.forEach((br, idx) => {
      const brEl = allBrEls[idx];
      const at = Number(br.at ?? (t0 + 0.45 + idx * step));
      const end = br.focus_end != null ? Number(br.focus_end) : (idx + 1 < branches.length ? Number(branches[idx + 1].at ?? (at + step)) - 0.15 : t1 - 0.5);
      mk.highlightTarget(tl, brEl, allBrEls, at, end, {
        tone: br.tone || "accent",
        scale: 1.03,
        dimOpacity: 0.34,
      });
    });

    mk.scheduleFocusSequence(tl, seq, t1);
    grid.append(trunkCol, branchesCol);
    outer.appendChild(grid);
    hLayer.appendChild(outer);

    if (d.table_bridge_hint) {
      const bridgePill = htmlEl("div", { class: "sp-tree-bridge-pill" }, d.table_bridge_hint);
      hLayer.appendChild(bridgePill);
      mk.revealSlide(tl, bridgePill, Number(d.cues?.bridge_at ?? (t1 - 2.4)), "pop", 0.45, ctx, "correct");
    }

    mk.ambientFloat(tl, branchesCol, t0 + 0.8, t1 - 0.25, 1.8);
  }

  function renderRuleTransformLab(scene, sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    if (d.editorial_v7 && d.primitive === "taxonomy_tree") {
      return renderTaxonomyTreeEditorial(scene, sGroup, hLayer, tl, ctx);
    }
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Lab Transformasi Pola EYD V", d.badge || "POLA EYD V", tl, t0);

    const rows = (d.rows || []).slice(0, 4);
    const stack = htmlEl("div", { class: "sp-rtl-stack" });
    const rowRefs = {};
    const step = (dur * 0.65) / Math.max(1, rows.length);

    rows.forEach((row, rIdx) => {
      const rid = row.id || `rule_${rIdx}`;
      const rowEl = htmlEl("div", { class: "sp-card sp-rtl-row", "data-autofit-text": "1" });
      const head = htmlEl("div", { class: "sp-rtl-row-head" }, [
        htmlEl("span", { class: "sp-card-tag" }, row.tag || `POLA ${rIdx + 1}`),
        row.label ? htmlEl("span", { class: "sp-rtl-label", html: formatRichText(row.label) }) : null,
      ]);

      const eqRow = htmlEl("div", { class: "sp-rtl-eq" });
      const blocks = Array.isArray(row.blocks) ? row.blocks : [];
      const blockRefs = [];

      blocks.forEach((blk, bIdx) => {
        const tone = blk.tone === "danger" ? "is-danger" : blk.tone === "correct" ? "is-correct" : blk.tone === "affix" ? "is-affix" : "";
        const wrap = htmlEl("div", { class: `sp-rtl-block ${tone}` });
        const initText = htmlEl("span", { class: "sp-rtl-block-text" }, blk.text || "");
        wrap.appendChild(initText);

        let altText = null;
        if (blk.morph_to) {
          altText = htmlEl("span", { class: "sp-rtl-block-alt" }, blk.morph_to);
          gsap.set(altText, { autoAlpha: 0, maxWidth: 0 });
          wrap.appendChild(altText);
        }

        if (blk.role) {
          wrap.appendChild(htmlEl("span", { class: "sp-rtl-block-role" }, blk.role));
        }

        if (blk.appear_at != null) {
          gsap.set(wrap, { autoAlpha: 0, scale: 0.75, y: 12 });
        }
        eqRow.appendChild(wrap);
        blockRefs.push({ spec: blk, wrap, initText, altText });

        if (bIdx < blocks.length - 1) {
          const sep = htmlEl("span", { class: "sp-rtl-sep" }, blk.sep || (bIdx === blocks.length - 2 && row.has_result ? "→" : "+"));
          if (blk.sep_appear_at != null) gsap.set(sep, { autoAlpha: 0 });
          eqRow.appendChild(sep);
          blockRefs[blockRefs.length - 1].sep = sep;
        }
      });

      const noteEl = row.note ? htmlEl("div", { class: "sp-rtl-note", html: formatRichText(row.note) }) : null;
      rowEl.append(head, eqRow);
      if (noteEl) rowEl.appendChild(noteEl);
      stack.appendChild(rowEl);
      rowRefs[rid] = { el: rowEl, blockRefs, row, idx: rIdx };

      const rowAt = Number(row.at ?? (t0 + 0.35 + rIdx * step));
      const nextAt = rIdx + 1 < rows.length ? Number(rows[rIdx + 1].at ?? (t0 + 0.35 + (rIdx + 1) * step)) : t1 - 0.35;
      mk.revealSlide(tl, rowEl, rowAt, "left", 0.44, ctx, "pop");
      if (nextAt > rowAt + 0.45) {
        mk.focusBand(tl, rowEl, rowAt + 0.08, nextAt, { dimOpacity: 0.85, settle: rIdx + 1 < rows.length });
      }

      blockRefs.forEach((br) => {
        const bSpec = br.spec;
        if (bSpec.appear_at != null) {
          const apAt = Number(bSpec.appear_at);
          tl.call(() => ctx.sfx("pop"), null, apAt);
          tl.to(br.wrap, { autoAlpha: 1, scale: 1, y: 0, duration: 0.35, ease: "back.out(1.7)" }, apAt);
        }
        if (br.sep && bSpec.sep_appear_at != null) {
          tl.to(br.sep, { autoAlpha: 1, duration: 0.22 }, Number(bSpec.sep_appear_at));
        }
        if (bSpec.morph_to && bSpec.morph_at != null) {
          const mAt = Number(bSpec.morph_at);
          tl.call(() => ctx.sfx("correct"), null, mAt);
          tl.to(br.initText, { autoAlpha: 0, maxWidth: 0, duration: 0.22, ease: "power2.in" }, mAt);
          tl.to(br.altText, { autoAlpha: 1, maxWidth: 220, duration: 0.3, ease: "back.out(1.7)" }, mAt + 0.14);
          tl.to(br.wrap, { borderColor: "var(--v-correct)", backgroundColor: "var(--v-correct-bg)", duration: 0.28 }, mAt + 0.12);
        }
        if (bSpec.delete_at != null) {
          const dAt = Number(bSpec.delete_at);
          tl.call(() => ctx.sfx("cross"), null, dAt);
          tl.to(br.wrap, { borderColor: "var(--v-danger)", backgroundColor: "var(--v-danger-bg)", scale: 1.12, duration: 0.2 }, dAt);
          mk.microShakeEl(tl, br.wrap, dAt + 0.06, 4, 0.18);
          mk.collapseTile(tl, br.wrap, dAt + 0.32, 0.26);
        }
      });
    });

    if (d.takeaway) {
      const strip = htmlEl("div", { class: "sp-kinetic-strip", "data-autofit-text": "1" }, [
        htmlEl("span", { class: "sp-card-tag is-correct-tag" }, d.takeaway_tag || "INTI ATURAN"),
        htmlEl("span", { class: "sp-takeaway-inline", html: formatRichText(d.takeaway) }),
      ]);
      hLayer.appendChild(stack);
      hLayer.appendChild(strip);
      mk.revealSlide(tl, strip, Number(d.takeaway_at ?? (t1 - Math.min(2.6, dur * 0.25))), "pop", 0.45, ctx, "correct");
    } else {
      hLayer.appendChild(stack);
    }

    const actions = Array.isArray(d.actions) ? d.actions : [];
    actions.forEach((act) => {
      const ref = rowRefs[act.target];
      if (!ref) return;
      const at = Math.max(t0, Math.min(t1 - 0.2, Number(act.at ?? t0 + 1.0)));
      if (act.type === "spark") {
        tl.call(() => ctx.sfx("correct"), null, at);
        mk.sparkBurst(tl, sGroup, 980, 175 + ref.idx * 105, "var(--v-correct)", at, 7, 45);
      }
    });

    mk.ambientFloat(tl, stack, t0 + 0.8, t1 - 0.25, 1.8);
  }

  // =========================================================================
  // 18. sentence_surgery (Editorial Motion V7 3-Layer Dissection & Legacy Fallback)
  // =========================================================================
  function renderSentenceSurgeryEditorial(scene, sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const mk = MK();

    appendHeading(hLayer, d.title || "Bedah Kalimat Multi-Cacat", d.badge || "BABAK 2 • BEDAH KALIMAT", tl, t0);

    const segments = Array.isArray(d.segments) ? d.segments : [];
    const actions = Array.isArray(d.actions) ? d.actions : [];

    const layout = htmlEl("div", { class: "sp-surg-editorial-layout" });
    if (d.svg_prop) {
      const svgRail = renderPropSlot(d.svg_prop, { ...(d.prop_opts || {}), wide: true }, { tl, t0, t1, ctx, mk, cues: d.cues }, "sp-svg-slot sp-surg-svg-rail");
      layout.appendChild(svgRail);
      const renderedSvg = svgRail.querySelector("svg");
      if (renderedSvg && Array.isArray(d.svg_highlights)) {
        applySvgSpotlight(renderedSvg, d.svg_highlights, tl, t0, t1);
      }
    }

    const topMeta = htmlEl("div", { class: "sp-surg-editorial-meta" }, [
      htmlEl("span", { class: "sp-card-tag" }, "KALIMAT UJI"),
      htmlEl("span", { class: "sp-surg-status-badge" }, "PERLU SUNTING"),
    ]);
    const statusBadge = topMeta.querySelector(".sp-surg-status-badge");

    // Open editorial canvas — ZERO heavy border/box around sentence
    const stage = htmlEl("div", { class: "sp-surg-editorial-stage", "data-autofit-text": "1" });
    const sentenceWrap = htmlEl("div", { class: "sp-surg-editorial-sentence" });

    const allWordNodes = [];
    const defectRefs = {};
    let defectCounter = 0;

    segments.forEach((seg) => {
      if (seg.wrong || seg.right) {
        defectCounter += 1;
        const did = seg.id || `def_${defectCounter}`;
        const tok = htmlEl("span", { class: "sp-surg-token-v7 sp-read-word" });

        const wrongSpan = htmlEl("span", { class: "sp-surg-wrong-v7" });
        if (seg.bad_part && String(seg.wrong).includes(seg.bad_part)) {
          const wStr = String(seg.wrong);
          const idx = wStr.lastIndexOf(seg.bad_part);
          if (idx > 0) wrongSpan.appendChild(document.createTextNode(wStr.slice(0, idx)));
          wrongSpan.appendChild(htmlEl("span", { class: "sp-surg-bad-char" }, seg.bad_part));
          if (idx + seg.bad_part.length < wStr.length) {
            wrongSpan.appendChild(document.createTextNode(wStr.slice(idx + seg.bad_part.length)));
          }
        } else {
          wrongSpan.textContent = seg.wrong || "";
        }

        const strikeSvg = mk.svgEl("svg", { viewBox: "0 0 100 28", preserveAspectRatio: "none", class: "sp-surg-strike-svg", "aria-hidden": "true" });
        const strikeLine = mk.svgEl("line", { x1: 3, y1: 16, x2: 97, y2: 12, stroke: "var(--v-danger)", "stroke-width": 4, "stroke-linecap": "round" });
        strikeSvg.appendChild(strikeLine);
        mk.prepDraw(strikeLine, 110);
        wrongSpan.appendChild(strikeSvg);

        const rightSpan = htmlEl("span", { class: "sp-surg-right-v7" }, seg.right || "");
        gsap.set(rightSpan, { maxWidth: 0, opacity: 0, paddingLeft: 0, paddingRight: 0, borderWidth: 0 });

        const pillEl = seg.pill ? htmlEl("span", { class: "sp-surg-micro-pill" }, seg.pill) : null;
        if (pillEl) gsap.set(pillEl, { autoAlpha: 0, xPercent: -50, y: 4 });

        tok.append(wrongSpan, rightSpan);
        if (pillEl) tok.appendChild(pillEl);
        sentenceWrap.appendChild(tok);
        sentenceWrap.appendChild(document.createTextNode(" "));
        allWordNodes.push(tok);
        defectRefs[did] = { spec: seg, tok, wrongSpan, rightSpan, strikeLine, pillEl };
      } else if (seg.text) {
        const words = String(seg.text).split(/\s+/).filter(Boolean);
        words.forEach((w) => {
          const span = htmlEl("span", { class: "sp-read-word sp-surg-ctx-v7", "data-word": w.replace(/[.,?!;:"'()]/g, "").toLowerCase() }, w);
          sentenceWrap.appendChild(span);
          sentenceWrap.appendChild(document.createTextNode(" "));
          allWordNodes.push(span);
        });
      }
    });

    stage.appendChild(sentenceWrap);

    // Subtle horizontal editorial inspector rail (no heavy box)
    const inspector = htmlEl("div", { class: "sp-surg-inspector-v7" });
    const defaultInsp = htmlEl("div", { class: "sp-surg-insp-item is-active" }, [
      htmlEl("span", { class: "sp-card-tag" }, "BEDAH CEPAT"),
      htmlEl("span", { class: "sp-surg-insp-text", html: formatRichText(d.initial_hint || "Perhatikan frasa dan kata target.") }),
    ]);
    inspector.appendChild(defaultInsp);
    const inspItems = [{ el: defaultInsp, at: t0 }];

    layout.append(topMeta, stage, inspector);
    hLayer.appendChild(layout);

    const phraseAct = actions.find((a) => a.type === "phrase_reveal");
    const phraseAt = Number(phraseAct ? phraseAct.at : t0 + 0.15);
    // V8 Smooth per-letter entrance for sentence context words (and quick fade for token slots)
    const ctxWords = allWordNodes.filter((el) => el.classList.contains("sp-surg-ctx-v7"));
    mk.revealLetters(tl, ctxWords, phraseAt, { mode: "sentence", stagger: 0.014, duration: 0.24, y: 8 });
    const allTokenWraps = Object.values(defectRefs).map((r) => r.tok);
    gsap.set(allTokenWraps, { opacity: 0, y: 8 });
    tl.to(allTokenWraps, { opacity: 1, y: 0, duration: 0.28, stagger: 0.08, ease: "power3.out" }, phraseAt + 0.18);

    // V8 Pillar 2: Word-synced Active Sentence Reading sweep on context + defect words
    if (Array.isArray(d.read_words) && d.read_words.length > 0) {
      let wCursor = 0;
      const sweepList = [];
      allWordNodes.forEach((node) => {
        const clean = node.classList.contains("sp-surg-token-v7")
          ? String(Object.values(defectRefs).find((r) => r.tok === node)?.spec?.wrong || "").toLowerCase()
          : (node.dataset.word || "");
        let match = null;
        for (let j = wCursor; j < Math.min(d.read_words.length, wCursor + 4); j++) {
          const rClean = String(d.read_words[j].word || "").replace(/[.,?!;:"'()]/g, "").toLowerCase();
          if (rClean === clean || (clean && rClean.includes(clean))) {
            match = d.read_words[j];
            wCursor = j + 1;
            break;
          }
        }
        if (match) {
          sweepList.push({
            el: node,
            start: Number(match.start),
            end: Number(match.end),
            isWrong: node.classList.contains("sp-surg-token-v7"),
            playSfx: false,
          });
        }
      });
      if (sweepList.length > 0) {
        mk.activeWordSweep(tl, sweepList, ctx);
      }
    }

    actions.forEach((act, aIdx) => {
      if (act.type === "phrase_reveal") return;
      const at = Math.max(t0, Math.min(t1 - 0.15, Number(act.at ?? t0 + 0.8 + aIdx * 1.4)));
      const ref = act.target ? defectRefs[act.target] : null;

      if (act.type === "focus_defect" && ref) {
        tl.call(() => ctx.sfx("pop"), null, at);
        const dimTargets = [...ctxWords, ...allTokenWraps.filter((tw) => tw !== ref.tok)];
        mk.focusDim(tl, dimTargets, ref.tok, at, 0.26, 0.44);
        tl.to(ref.wrongSpan, {
          color: "var(--v-danger)",
          backgroundColor: "var(--v-danger-bg)",
          borderColor: "var(--v-danger)",
          scale: 1.08,
          duration: 0.22,
        }, at);
      } else if (act.type === "fix_defect" && ref) {
        const dimTargets = [...ctxWords, ...allTokenWraps.filter((tw) => tw !== ref.tok)];
        mk.focusDim(tl, dimTargets, ref.tok, at, 0.18, 0.44);
        mk.heroLetterOp(tl, {
          wrongGroup: ref.wrongSpan,
          rightGroup: ref.rightSpan,
          strikeEl: ref.strikeLine,
          pillEl: ref.pillEl,
          overlaySvg: sGroup,
          burstX: 640,
          burstY: 310,
        }, at, "char_swap", ctx);
        mk.restoreFocus(tl, allWordNodes, Math.min(t1 - 0.2, at + 1.05), 0.28);
      } else if (act.type === "all_clean") {
        tl.call(() => ctx.sfx("correct"), null, at);
        mk.restoreFocus(tl, allWordNodes, at, 0.32);
        tl.set(statusBadge, { textContent: act.badge || "✓ 100% BAKU" }, at);
        tl.to(statusBadge, { backgroundColor: "var(--v-correct-bg)", color: "var(--v-correct)", borderColor: "var(--v-correct)", duration: 0.3 }, at);
        mk.sparkBurst(tl, sGroup, 640, 290, "var(--v-correct)", at + 0.05, 9, 66);
      }

      if (act.note) {
        const itemEl = htmlEl("div", { class: `sp-surg-insp-item ${act.tone === "correct" ? "is-correct" : act.tone === "danger" ? "is-danger" : ""}` }, [
          htmlEl("span", { class: "sp-card-tag" }, act.tag || "BEDAH"),
          htmlEl("span", { class: "sp-surg-insp-text", html: formatRichText(act.note) }),
        ]);
        gsap.set(itemEl, { autoAlpha: 0, y: 6 });
        inspector.appendChild(itemEl);
        const prev = inspItems[inspItems.length - 1];
        if (prev) tl.to(prev.el, { autoAlpha: 0, duration: 0.16 }, at);
        tl.to(itemEl, { autoAlpha: 1, y: 0, duration: 0.24, ease: "power2.out" }, at + 0.06);
        inspItems.push({ el: itemEl, at });
      }
    });

    mk.ambientFloat(tl, stage, t0 + 0.8, t1 - 0.25, 1.6);
  }

  function renderSentenceSurgery(scene, sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    if (d.editorial_v7) {
      return renderSentenceSurgeryEditorial(scene, sGroup, hLayer, tl, ctx);
    }
    const t0 = scene.start;
    const t1 = scene.end;
    const mk = MK();

    appendHeading(hLayer, d.title || "Bedah Kalimat Multi-Cacat", d.badge || "SUNTING KALIMAT", tl, t0);

    const segments = Array.isArray(d.segments) ? d.segments : [];
    const actions = Array.isArray(d.actions) ? d.actions : [];

    const layout = htmlEl("div", { class: "sp-surg-layout" });
    const sentenceCard = htmlEl("div", { class: "sp-card sp-surg-card", "data-autofit-text": "1" });
    const sentenceTop = htmlEl("div", { class: "sp-surg-card-top" }, [
      htmlEl("span", { class: "sp-card-tag" }, d.stage_label || "KALIMAT UJI"),
      htmlEl("span", { class: "sp-surg-status-badge" }, d.status_initial || "PERLU SUNTING"),
    ]);
    const statusBadge = sentenceTop.querySelector(".sp-surg-status-badge");
    const sentenceWrap = htmlEl("div", { class: "sp-surg-sentence" });

    const ctxWords = [];
    const defectRefs = {};
    let defectCounter = 0;

    segments.forEach((seg) => {
      if (seg.wrong || seg.right) {
        defectCounter += 1;
        const did = seg.id || `def_${defectCounter}`;
        const tok = htmlEl("span", { class: "sp-surg-token" });

        const wrongSpan = htmlEl("span", { class: "sp-surg-wrong" });
        if (seg.bad_part && String(seg.wrong).includes(seg.bad_part)) {
          const wStr = String(seg.wrong);
          const idx = wStr.indexOf(seg.bad_part);
          if (idx > 0) wrongSpan.appendChild(document.createTextNode(wStr.slice(0, idx)));
          wrongSpan.appendChild(htmlEl("span", { class: "sp-surg-bad-char" }, seg.bad_part));
          if (idx + seg.bad_part.length < wStr.length) {
            wrongSpan.appendChild(document.createTextNode(wStr.slice(idx + seg.bad_part.length)));
          }
        } else {
          wrongSpan.textContent = seg.wrong || "";
        }

        const strikeSvg = mk.svgEl("svg", { viewBox: "0 0 100 28", preserveAspectRatio: "none", class: "sp-surg-strike-svg", "aria-hidden": "true" });
        const strikeLine = mk.svgEl("line", { x1: 3, y1: 16, x2: 97, y2: 12, stroke: "var(--v-danger)", "stroke-width": 4, "stroke-linecap": "round" });
        strikeSvg.appendChild(strikeLine);
        mk.prepDraw(strikeLine, 110);
        wrongSpan.appendChild(strikeSvg);

        const rightSpan = htmlEl("span", { class: "sp-surg-right" }, seg.right || "");
        if (d.starts_fixed) {
          gsap.set(wrongSpan, { maxWidth: 0, opacity: 0, paddingLeft: 0, paddingRight: 0 });
          gsap.set(rightSpan, { maxWidth: 320, opacity: 1 });
        } else {
          gsap.set(rightSpan, { maxWidth: 0, opacity: 0, paddingLeft: 0, paddingRight: 0, borderWidth: 0 });
        }

        tok.append(wrongSpan, rightSpan);
        sentenceWrap.appendChild(tok);
        sentenceWrap.appendChild(document.createTextNode(" "));
        defectRefs[did] = { spec: seg, tok, wrongSpan, rightSpan, strikeLine, idx: defectCounter - 1 };
      } else if (seg.text) {
        const words = String(seg.text).split(/\s+/).filter(Boolean);
        words.forEach((wd) => {
          const sp = htmlEl("span", { class: "sp-surg-ctx" }, wd);
          sentenceWrap.appendChild(sp);
          sentenceWrap.appendChild(document.createTextNode(" "));
          ctxWords.push(sp);
        });
      }
    });

    sentenceCard.append(sentenceTop, sentenceWrap);

    const inspector = htmlEl("div", { class: "sp-surg-inspector" });
    const inspItems = [];
    const defaultInsp = htmlEl("div", { class: "sp-surg-insp-item is-active" }, [
      htmlEl("span", { class: "sp-card-tag" }, "RADAR SUNTING"),
      htmlEl("span", { class: "sp-surg-insp-text", html: formatRichText(d.initial_hint || "Amati kata yang tersorot secara bertahap.") }),
    ]);
    inspector.appendChild(defaultInsp);
    inspItems.push({ el: defaultInsp, at: t0 });

    layout.append(sentenceCard, inspector);
    hLayer.appendChild(layout);
    mk.revealSlide(tl, sentenceCard, t0 + 0.12, "up", 0.46, ctx, "pop");

    const allTokenWraps = Object.values(defectRefs).map((r) => r.tok);

    actions.forEach((act, aIdx) => {
      const at = Math.max(t0, Math.min(t1 - 0.15, Number(act.at ?? t0 + 0.5 + aIdx * 1.5)));
      const ref = act.target ? defectRefs[act.target] : null;

      if (act.type === "focus_defect" && ref) {
        tl.call(() => ctx.sfx("pop"), null, at);
        tl.to(ctxWords, { opacity: 0.35, duration: 0.24 }, at);
        allTokenWraps.forEach((tw) => {
          if (tw !== ref.tok) tl.to(tw, { opacity: 0.45, duration: 0.24 }, at);
        });
        tl.to(ref.tok, { opacity: 1, scale: 1.08, duration: 0.26, ease: "back.out(1.6)" }, at);
        tl.to(ref.wrongSpan, {
          backgroundColor: "var(--v-danger-bg)",
          color: "var(--v-danger)",
          borderColor: "var(--v-danger)",
          duration: 0.24,
        }, at);
        mk.microShakeEl(tl, ref.wrongSpan, at + 0.04, 3, 0.18);
      } else if (act.type === "highlight_all") {
        tl.call(() => ctx.sfx("pop"), null, at);
        tl.to(ctxWords, { opacity: 0.35, duration: 0.25 }, at);
        allTokenWraps.forEach((tw, idx) => {
          tl.to(tw, { opacity: 1, scale: 1.06, duration: 0.26 }, at + idx * 0.05);
        });
      } else if (act.type === "fix_defect" && ref) {
        tl.to(ctxWords, { opacity: 0.35, duration: 0.2 }, at);
        allTokenWraps.forEach((tw) => {
          if (tw !== ref.tok) tl.to(tw, { opacity: 0.55, duration: 0.2 }, at);
        });
        tl.to(ref.tok, { opacity: 1, scale: 1.06, duration: 0.22 }, at);
        mk.drawPath(tl, ref.strikeLine, at + 0.04, 0.2, "power2.out", 110);
        mk.collapseTile(tl, ref.wrongSpan, at + 0.26, 0.2);
        tl.to(ref.rightSpan, {
          maxWidth: 340,
          opacity: 1,
          paddingLeft: 10,
          paddingRight: 10,
          borderWidth: 2,
          duration: 0.34,
          ease: "back.out(1.75)",
        }, at + 0.3);
        tl.call(() => ctx.sfx("correct"), null, at + 0.32);
        mk.sparkBurst(tl, sGroup, 640, 290, "var(--v-correct)", at + 0.34, 7, 52);
      } else if (act.type === "verify_word" && ref) {
        tl.call(() => ctx.sfx("correct"), null, at);
        tl.to(ref.rightSpan, {
          scale: 1.09,
          backgroundColor: "var(--v-correct-bg)",
          borderColor: "var(--v-correct)",
          color: "var(--v-correct)",
          duration: 0.24,
          ease: "back.out(1.6)",
        }, at);
        tl.to(ref.rightSpan, { scale: 1, duration: 0.24 }, at + 0.55);
      } else if (act.type === "all_clean") {
        tl.call(() => ctx.sfx("correct"), null, at);
        tl.to([ctxWords, allTokenWraps], { opacity: 1, scale: 1, duration: 0.3 }, at);
        tl.to(sentenceCard, { borderColor: "var(--v-correct)", duration: 0.35 }, at);
        tl.set(statusBadge, { textContent: act.badge || "✓ 100% BAKU" }, at);
        tl.to(statusBadge, { backgroundColor: "var(--v-correct-bg)", color: "var(--v-correct)", borderColor: "var(--v-correct)", duration: 0.3 }, at);
        mk.sparkBurst(tl, sGroup, 640, 270, "var(--v-correct)", at + 0.05, 9, 70);
      }

      if (act.note) {
        const itemEl = htmlEl("div", { class: `sp-surg-insp-item ${act.tone === "correct" ? "is-correct" : act.tone === "danger" ? "is-danger" : ""}` }, [
          htmlEl("span", { class: "sp-card-tag" }, act.tag || (ref ? ref.spec.pill || "BEDAH" : "RINGKASAN")),
          htmlEl("span", { class: "sp-surg-insp-text", html: formatRichText(act.note) }),
        ]);
        gsap.set(itemEl, { autoAlpha: 0 });
        inspector.appendChild(itemEl);
        const prev = inspItems[inspItems.length - 1];
        if (prev) tl.to(prev.el, { autoAlpha: 0, duration: 0.16 }, at);
        tl.to(itemEl, { autoAlpha: 1, duration: 0.22 }, at + 0.08);
        inspItems.push({ el: itemEl, at });
      }
    });

    mk.ambientFloat(tl, sentenceCard, t0 + 0.8, t1 - 0.25, 1.5);
  }

  // =========================================================================
  // 19. contrast_duel (Staggered Wrong ❌ vs Right ✅ EYD V Pairs)
  // =========================================================================
  function renderContrastDuel(scene, sGroup, hLayer, tl, ctx) {
    const d = scene.data || {};
    const t0 = scene.start;
    const t1 = scene.end;
    const dur = Math.max(2.5, t1 - t0);
    const mk = MK();

    appendHeading(hLayer, d.title || "Lab Kontras: Salah vs Benar", d.badge || "KONTRAS EYD V", tl, t0);

    const pairs = (d.pairs || []).slice(0, 4);
    const stack = htmlEl("div", { class: "sp-duel-stack" });
    const step = (dur * 0.72) / Math.max(1, pairs.length);
    const pairRefs = [];

    pairs.forEach((p, idx) => {
      const row = htmlEl("div", { class: "sp-duel-row", "data-autofit-text": "1" });

      const wrongBox = htmlEl("div", { class: "sp-card sp-duel-side is-wrong" });
      const wrongMark = htmlEl("span", { class: "sp-duel-icon is-danger" }, "✕");
      const wrongWord = htmlEl("span", { class: "sp-duel-word" });
      if (p.wrong_bad && String(p.wrong).includes(p.wrong_bad)) {
        const wStr = String(p.wrong);
        const pos = wStr.indexOf(p.wrong_bad);
        if (pos > 0) wrongWord.appendChild(document.createTextNode(wStr.slice(0, pos)));
        wrongWord.appendChild(htmlEl("span", { class: "sp-duel-hl is-danger" }, p.wrong_bad));
        if (pos + p.wrong_bad.length < wStr.length) wrongWord.appendChild(document.createTextNode(wStr.slice(pos + p.wrong_bad.length)));
      } else {
        wrongWord.textContent = p.wrong || "";
      }
      wrongBox.append(wrongMark, wrongWord);

      const arrowSvg = mk.svgEl("svg", { viewBox: "0 0 64 28", class: "sp-duel-arrow-svg", "aria-hidden": "true" });
      const shaft = mk.svgEl("line", { x1: 6, y1: 14, x2: 52, y2: 14, stroke: "var(--v-accent)", "stroke-width": 3.5, "stroke-linecap": "round" });
      const head = mk.svgEl("polyline", { points: "44,6 56,14 44,22", fill: "none", stroke: "var(--v-accent)", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round" });
      arrowSvg.append(shaft, head);
      mk.prepDraw(shaft, 56);
      mk.prepDraw(head, 36);

      const rightBox = htmlEl("div", { class: "sp-card sp-duel-side is-right" });
      const rightMark = htmlEl("span", { class: "sp-duel-icon is-correct" }, "✓");
      const rightWord = htmlEl("span", { class: "sp-duel-word" });
      if (p.right_good && String(p.right).includes(p.right_good)) {
        const rStr = String(p.right);
        const pos = rStr.indexOf(p.right_good);
        if (pos > 0) rightWord.appendChild(document.createTextNode(rStr.slice(0, pos)));
        rightWord.appendChild(htmlEl("span", { class: "sp-duel-hl is-correct" }, p.right_good));
        if (pos + p.right_good.length < rStr.length) rightWord.appendChild(document.createTextNode(rStr.slice(pos + p.right_good.length)));
      } else {
        rightWord.textContent = p.right || "";
      }
      const ruleTag = p.rule ? htmlEl("span", { class: "sp-duel-rule" }, p.rule) : null;
      rightBox.append(rightMark, rightWord);
      if (ruleTag) rightBox.appendChild(ruleTag);

      gsap.set(wrongBox, { opacity: 0, x: -24 });
      gsap.set(rightBox, { opacity: 0, x: 24, scale: 0.94 });

      row.append(wrongBox, arrowSvg, rightBox);
      stack.appendChild(row);
      pairRefs.push({ row, wrongBox, rightBox, shaft, head, idx });

      const wrongAt = Number(p.at ?? (t0 + 0.35 + idx * step));
      const rightAt = Number(p.fix_at ?? (wrongAt + 0.32));

      tl.call(() => ctx.sfx("cross"), null, wrongAt);
      tl.to(wrongBox, { opacity: 1, x: 0, duration: 0.34, ease: "power3.out" }, wrongAt);
      mk.drawPath(tl, shaft, rightAt - 0.1, 0.24, "power2.out", 56);
      mk.drawPath(tl, head, rightAt + 0.04, 0.2, "power2.out", 36);
      tl.call(() => ctx.sfx("correct"), null, rightAt);
      tl.to(rightBox, { opacity: 1, x: 0, scale: 1, duration: 0.38, ease: "back.out(1.65)" }, rightAt);
      mk.sparkBurst(tl, sGroup, 940, 155 + idx * 105, "var(--v-correct)", rightAt + 0.05, 6, 42);
    });

    hLayer.appendChild(stack);
    mk.ambientFloat(tl, stack, t0 + 0.8, t1 - 0.25, 1.8);
  }

  window.SkolAceTemplates = {
    svgEl: (tag, attrs, text) => MK().svgEl(tag, attrs, text),
    htmlEl,
    renderKatex,
    autoFitSvgBoxes,
    fitOverflowingContainers,
    renderers: {
      // 15 Content Templates (Generasi 2.5 Exact Enum)
      story_flow: renderStoryFlow,
      bridge_diagram: renderBridgeDiagram,
      venn_logic: renderVennLogic,
      scale_line: renderScaleLine,
      balance_scale: renderBalanceScale,
      flowchart_tracer: renderFlowchartTracer,
      slot_simulator: renderSlotSimulator,
      katex_stepper: renderKatexStepper,
      cartesian_plot: renderCartesianPlot,
      geometry_canvas: renderGeometryCanvas,
      split_story_math: renderSplitStoryMath,
      data_chart: renderDataChart,
      syntax_blocks: renderSyntaxBlocks,
      sentence_compare: renderSentenceCompare,
      text_highlight: renderTextHighlight,
      // Kinetic Letter & Word Acting Primitives (V6.1)
      word_spell_morph: renderWordSpellMorph,
      rule_transform_lab: renderRuleTransformLab,
      sentence_surgery: renderSentenceSurgery,
      contrast_duel: renderContrastDuel,
      // 3 Structural Templates
      chapter_stinger: renderChapterStinger,
      quiz_split: renderQuizSplit,
      end_card: renderEndCard,
      // Legacy V5 Backward-Compatibility Aliases
      target_scope: renderTargetScope,
      formula_katex: renderFormulaKatex,
      graph_table: renderGraphTable,
      trap_radar: renderTrapRadar,
      step_funnel: renderStepFunnel,
    },
  };
})();

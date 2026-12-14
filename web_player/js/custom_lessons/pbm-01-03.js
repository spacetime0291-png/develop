(function () {
  "use strict";

  window.SkolAceCustomLessons = window.SkolAceCustomLessons || {};

  function injectCustomCss() {
    if (document.getElementById("sp-custom-pbm-01-03-css")) return;
    const style = document.createElement("style");
    style.id = "sp-custom-pbm-01-03-css";
    style.textContent = `
      .pbm0103-stage {
        display: flex;
        flex-direction: column;
        gap: 10px;
        height: 100%;
        max-height: 513px;
        overflow: hidden;
        box-sizing: border-box;
      }
      .pbm0103-hook-grid {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 12px;
        flex: 1 1 0;
        min-height: 0;
        overflow: hidden;
      }
      .pbm0103-hook-card {
        display: flex;
        flex-direction: column;
        padding: 10px 12px;
        gap: 8px;
        min-height: 0;
        overflow: hidden;
        border: 1.5px solid var(--v-border);
        background: var(--v-surface);
        box-shadow: var(--v-card-shadow);
      }
      .pbm0103-hook-ribbon {
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 5px 10px;
        border-radius: 10px;
        font-size: 14.5px;
        font-weight: 800;
        background: var(--v-surface-alt);
        color: var(--v-muted);
        border: 1px solid var(--v-border);
      }
      .pbm0103-hook-ribbon.is-danger {
        background: var(--v-danger-bg);
        color: var(--v-danger);
        border-color: color-mix(in srgb, var(--v-danger) 40%, transparent);
      }
      .pbm0103-hook-ribbon.is-correct {
        background: var(--v-correct-bg);
        color: var(--v-correct);
        border-color: color-mix(in srgb, var(--v-correct) 40%, transparent);
      }
      .pbm0103-hook-svg {
        width: 100%;
        height: 128px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
      }
      .pbm0103-hook-svg svg {
        width: 100%;
        height: 100%;
        display: block;
      }
      .pbm0103-word-pair {
        display: flex;
        flex-direction: column;
        align-items: center;
        gap: 4px;
        text-align: center;
      }
      .pbm0103-word-wrong {
        font-size: 21px;
        font-weight: 800;
        color: var(--v-danger);
        letter-spacing: 0.2px;
      }
      .pbm0103-word-right {
        font-size: 21px;
        font-weight: 800;
        color: var(--v-correct);
        padding: 3px 12px;
        border-radius: 999px;
        background: var(--v-correct-bg);
        border: 1.5px solid color-mix(in srgb, var(--v-correct) 45%, transparent);
      }
      .pbm0103-hook-note {
        margin-top: auto;
        font-size: 16px;
        font-weight: 700;
        line-height: 1.28;
        text-align: center;
        color: var(--v-ink);
        padding: 6px 8px;
        border-radius: 10px;
        background: var(--v-surface-alt);
      }
      .pbm0103-verdict-bar {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 14px;
        padding: 10px 18px;
        border-radius: 14px;
        background: var(--v-surface);
        border: 1.5px solid var(--v-border);
        min-height: 52px;
        flex-shrink: 0;
      }
      .pbm0103-verdict-text {
        font-size: 18px;
        font-weight: 800;
        color: var(--v-ink);
      }
      .pbm0103-matrix-grid {
        display: grid;
        grid-template-columns: repeat(2, 1fr);
        grid-template-rows: repeat(2, 1fr);
        gap: 12px;
        flex: 1 1 0;
        min-height: 0;
        overflow: hidden;
      }
      .pbm0103-class-card {
        display: grid;
        grid-template-columns: 146px 1fr;
        gap: 12px;
        padding: 12px 14px;
        align-items: center;
        min-height: 0;
        overflow: hidden;
        border: 1.5px solid var(--v-border);
        background: var(--v-surface);
      }
      .pbm0103-class-art {
        width: 146px;
        height: 146px;
        border-radius: 14px;
        background: var(--v-surface-alt);
        border: 1px solid var(--v-border);
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
      }
      .pbm0103-class-art svg {
        width: 100%;
        height: 100%;
        display: block;
      }
      .pbm0103-class-body {
        display: flex;
        flex-direction: column;
        gap: 6px;
        min-width: 0;
        min-height: 0;
      }
      .pbm0103-class-head {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: nowrap;
      }
      .pbm0103-class-title {
        font-size: 19px;
        font-weight: 800;
        color: var(--v-ink);
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .pbm0103-class-rule {
        font-size: 16px;
        font-weight: 600;
        line-height: 1.32;
        color: var(--v-muted);
      }
      .pbm0103-chip-row {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-top: 2px;
      }
      .pbm0103-chip {
        display: inline-flex;
        align-items: center;
        padding: 4px 10px;
        border-radius: 999px;
        font-size: 15px;
        font-weight: 800;
        background: var(--v-surface-alt);
        color: var(--v-ink);
        border: 1.2px solid var(--v-border);
      }
      .pbm0103-chip.is-correct {
        background: var(--v-correct-bg);
        color: var(--v-correct);
        border-color: color-mix(in srgb, var(--v-correct) 45%, transparent);
      }
      .pbm0103-chip.is-danger {
        background: var(--v-danger-bg);
        color: var(--v-danger);
        border-color: color-mix(in srgb, var(--v-danger) 45%, transparent);
      }
      .pbm0103-chip.is-accent {
        background: var(--v-accent-soft);
        color: var(--v-accent);
        border-color: color-mix(in srgb, var(--v-accent) 45%, transparent);
      }
      .pbm0103-logic-bar {
        position: relative;
        height: 54px;
        flex-shrink: 0;
        border-radius: 14px;
        background: var(--v-surface);
        border: 1.5px solid var(--v-border);
        overflow: hidden;
      }
      .pbm0103-logic-pane {
        position: absolute;
        inset: 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
        padding: 0 18px;
        gap: 12px;
      }
      .pbm0103-surg-top {
        padding: 16px 20px;
        display: flex;
        flex-direction: column;
        gap: 12px;
        flex-shrink: 0;
        border: 1.5px solid var(--v-border);
        background: var(--v-surface);
      }
      .pbm0103-surg-sentence {
        font-size: 23px;
        font-weight: 800;
        line-height: 1.55;
        color: var(--v-ink);
      }
      .pbm0103-surg-slot {
        display: inline-flex;
        align-items: center;
        gap: 6px;
        padding: 2px 10px;
        border-radius: 10px;
        background: var(--v-surface-alt);
        border: 1.5px solid var(--v-border);
        vertical-align: baseline;
      }
      .pbm0103-surg-slot.is-spot-danger {
        background: var(--v-danger-bg);
        border-color: var(--v-danger);
        color: var(--v-danger);
      }
      .pbm0103-surg-slot.is-spot-correct {
        background: var(--v-correct-bg);
        border-color: var(--v-correct);
        color: var(--v-correct);
      }
      .pbm0103-surg-bad {
        position: relative;
        display: inline-block;
        color: var(--v-danger);
      }
      .pbm0103-surg-strike {
        position: absolute;
        left: -2px;
        right: -2px;
        top: 52%;
        height: 3px;
        background: var(--v-danger);
        border-radius: 2px;
        transform-origin: left center;
      }
      .pbm0103-surg-good {
        color: var(--v-correct);
        font-weight: 900;
      }
      .pbm0103-surg-bottom {
        display: grid;
        grid-template-columns: 336px 1fr;
        gap: 14px;
        flex: 1 1 0;
        min-height: 0;
        overflow: hidden;
      }
      .pbm0103-scanner-card {
        padding: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 0;
        overflow: hidden;
        border: 1.5px solid var(--v-border);
        background: var(--v-surface);
      }
      .pbm0103-scanner-card svg {
        width: 100%;
        height: 100%;
        display: block;
      }
      .pbm0103-steps-col {
        display: flex;
        flex-direction: column;
        gap: 10px;
        min-height: 0;
        overflow: hidden;
      }
      .pbm0103-step-row {
        flex: 1 1 0;
        min-height: 0;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 14px;
        padding: 10px 16px;
        border-radius: 14px;
        background: var(--v-surface);
        border: 1.5px solid var(--v-border);
      }
      .pbm0103-step-left {
        display: flex;
        flex-direction: column;
        gap: 4px;
        min-width: 0;
      }
      .pbm0103-step-head {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 17px;
        font-weight: 800;
        color: var(--v-ink);
      }
      .pbm0103-step-desc {
        font-size: 16px;
        font-weight: 600;
        color: var(--v-muted);
      }
      .pbm0103-contrast-shell {
        position: relative;
        flex: 1 1 0;
        min-height: 0;
        overflow: hidden;
      }
      .pbm0103-contrast-pane {
        position: absolute;
        inset: 0 0 4px 0;
        display: grid;
        grid-template-columns: 320px 1fr;
        gap: 14px;
        min-height: 0;
        overflow: hidden;
      }
      .pbm0103-radar-card {
        padding: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        border: 1.5px solid var(--v-border);
        background: var(--v-surface);
        min-height: 0;
        overflow: hidden;
      }
      .pbm0103-radar-card svg {
        width: 100%;
        height: 100%;
        display: block;
      }
      .pbm0103-pair-col {
        display: flex;
        flex-direction: column;
        gap: 12px;
        min-height: 0;
        overflow: hidden;
      }
      .pbm0103-sent-card {
        flex: 1 1 0;
        min-height: 0;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 8px;
        padding: 14px 18px;
        border-radius: 16px;
        background: var(--v-surface);
        border: 1.8px solid var(--v-border);
      }
      .pbm0103-sent-card.is-wrong {
        border-color: color-mix(in srgb, var(--v-danger) 55%, var(--v-border));
        background: color-mix(in srgb, var(--v-danger-bg) 42%, var(--v-surface));
      }
      .pbm0103-sent-card.is-right {
        border-color: color-mix(in srgb, var(--v-correct) 55%, var(--v-border));
        background: color-mix(in srgb, var(--v-correct-bg) 42%, var(--v-surface));
      }
      .pbm0103-sent-text {
        font-size: 20px;
        font-weight: 800;
        line-height: 1.45;
        color: var(--v-ink);
      }
      .pbm0103-sent-meta {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
        flex-wrap: wrap;
      }
      .pbm0103-sent-note {
        font-size: 16px;
        font-weight: 700;
        color: var(--v-muted);
      }
      .pbm0103-trik-pane {
        position: absolute;
        inset: 0;
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 16px;
        align-items: stretch;
        padding: 6px 0;
        overflow: hidden;
      }
      .pbm0103-trik-card {
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        text-align: center;
        gap: 14px;
        padding: 20px 18px;
        border-radius: 18px;
        background: var(--v-surface);
        border: 1.8px solid var(--v-border);
      }
      .pbm0103-trik-svg {
        width: 112px;
        height: 112px;
      }
      .pbm0103-trik-title {
        font-size: 22px;
        font-weight: 800;
        color: var(--v-ink);
      }
      .pbm0103-trik-desc {
        font-size: 17px;
        font-weight: 600;
        line-height: 1.4;
        color: var(--v-muted);
      }
      .pbm0103-inline-bad {
        color: var(--v-danger);
        background: var(--v-danger-bg);
        padding: 1px 7px;
        border-radius: 7px;
        font-weight: 900;
      }
      .pbm0103-inline-good {
        color: var(--v-correct);
        background: var(--v-correct-bg);
        padding: 1px 7px;
        border-radius: 7px;
        font-weight: 900;
      }
    `;
    document.head.appendChild(style);
  }

  function build(masterTl, timeline, ctx, sceneData) {
    const WK = window.SkolAceWritingKit;
    const MK = window.SkolAceMotionKit;
    if (!WK || !MK) {
      throw new Error("SkolAceWritingKit atau SkolAceMotionKit belum dimuat.");
    }

    injectCustomCss();

    const {
      svgEl,
      htmlEl,
      writeText,
      writeWordSequence,
      drawSvgStroke,
      vocalHighlight,
      svgPartSpotlight,
      reserveGrid,
    } = WK;
    const { svg, activeZone, syncClock: clock } = ctx;
    if (!clock) {
      throw new Error("syncClock tidak tersedia pada ctx.");
    }

    svg.innerHTML = "";
    if (activeZone) activeZone.innerHTML = "";

    const at = (phrase, occ = 1, lead = -0.16, blockId = null) =>
      clock.atWord(phrase, occ, lead, blockId ? { blockId } : {});
    const span = (phrase, occ = 1, blockId = null) =>
      clock.wordSpan(phrase, occ, blockId ? { blockId } : {});
    const sentenceSpans = (phrase, occ = 1, blockId = null) =>
      typeof clock.phraseWordSpans === "function"
        ? clock.phraseWordSpans(phrase, occ, blockId ? { blockId } : {})
        : phrase.split(/\s+/).map((w) => span(w, 1, blockId));
    const blk = (blockId) => clock.blockSpan(blockId);

    const qp = timeline.quiz_pause || {
      start: 348.03,
      end: 352.53,
      answer_start: 352.53,
      duration_sec: 4.5,
    };
    const totalEnd = ctx.totalDuration || timeline.duration_sec + 2.0;

    function makeStage(id, enterAt, exitAt) {
      const layer = htmlEl("div", { id, class: "sp-v10-stage pbm0103-stage" });
      gsap.set(layer, { autoAlpha: 0, x: 24 });
      activeZone.appendChild(layer);

      if (enterAt <= 0.05) {
        gsap.set(layer, { x: 0 });
        masterTl.set(layer, { autoAlpha: 1, x: 0 }, 0);
      } else {
        masterTl.to(layer, { autoAlpha: 1, x: 0, duration: 0.36, ease: "power3.out" }, enterAt);
      }
      if (exitAt !== null && exitAt !== undefined) {
        masterTl.to(layer, { autoAlpha: 0, x: -24, duration: 0.3, ease: "power2.in" }, exitAt);
      }
      return layer;
    }

    function makeStinger(id, modulLabel, titleText, startAt, endAt) {
      const wrap = htmlEl("div", { id, class: "sp-v10-stinger" });
      const card = htmlEl("div", { class: "v10-card sp-v10-stinger-card" });
      const badge = htmlEl("div", { class: "sp-v10-pill" }, modulLabel);
      const lineSvg = svgEl("svg", {
        viewBox: "0 0 380 14",
        width: "380",
        height: "14",
        "aria-hidden": "true",
      });
      const line = svgEl("line", {
        x1: 20,
        y1: 7,
        x2: 360,
        y2: 7,
        stroke: "var(--v-accent)",
        "stroke-width": 4.5,
        "stroke-linecap": "round",
      });
      lineSvg.appendChild(line);
      const h2 = htmlEl(
        "div",
        { class: "sp-v10-title", style: "text-align:center;font-size:30px;" },
        titleText
      );
      const track = htmlEl("div", { class: "sp-v10-stinger-track" });
      const fill = htmlEl("div", { class: "sp-v10-stinger-fill" });
      track.appendChild(fill);
      const dotsWrap = htmlEl("div", { class: "sp-v10-stinger-dots" });
      const dots = [0, 1, 2].map(() => htmlEl("span", { class: "sp-v10-stinger-dot" }));
      dots.forEach((d) => dotsWrap.appendChild(d));
      card.append(badge, lineSvg, h2, track, dotsWrap);
      wrap.appendChild(card);
      activeZone.appendChild(wrap);

      const holdDur = Math.max(0.6, endAt - (startAt + 0.24));
      gsap.set(wrap, { autoAlpha: 0, scale: 0.94 });
      gsap.set(fill, { scaleX: 0 });
      gsap.set(dots, { opacity: 0.35, scale: 0.85 });
      masterTl.to(wrap, { autoAlpha: 1, scale: 1, duration: 0.26, ease: "power3.out" }, startAt);
      drawSvgStroke(masterTl, line, startAt + 0.08, 0.48);
      writeText(masterTl, h2, startAt + 0.12, { duration: 0.65 });
      masterTl.to(fill, { scaleX: 1, duration: holdDur, ease: "none" }, startAt + 0.2);
      const dotReps = Math.max(1, Math.floor(holdDur / 0.55) - 1);
      masterTl.to(
        dots,
        {
          opacity: 1,
          scale: 1.25,
          duration: 0.3,
          stagger: 0.1,
          repeat: dotReps,
          yoyo: true,
          ease: "sine.inOut",
        },
        startAt + 0.22
      );
      masterTl.to(wrap, { autoAlpha: 0, scale: 1.03, duration: 0.24, ease: "power2.in" }, endAt);
    }

    function setCardTone(el, tone, atTime) {
      masterTl.call(
        () => {
          el.classList.remove("is-active-accent", "is-active-correct", "is-active-danger");
          if (tone) el.classList.add(`is-active-${tone}`);
        },
        null,
        atTime
      );
    }

    // =========================================================================
    // PERSISTENT TOP-LEFT STAGE BADGE (SVG #1, safe zone x=44..332, y=14..56)
    // =========================================================================
    const topBadge = svgEl("g", { id: "pbm0103-top-badge" });
    topBadge.appendChild(
      svgEl("rect", {
        x: 44,
        y: 14,
        width: 288,
        height: 42,
        rx: 21,
        fill: "var(--v-surface)",
        stroke: "var(--v-border)",
        "stroke-width": 1.6,
      })
    );
    topBadge.appendChild(svgEl("circle", { cx: 66, cy: 35, r: 5.5, fill: "var(--v-accent)" }));
    topBadge.appendChild(
      svgEl(
        "text",
        {
          x: 82,
          y: 41,
          "font-size": 17,
          "font-weight": 800,
          fill: "var(--v-ink)",
        },
        "PBM • Kata Serapan & Baku"
      )
    );
    gsap.set(topBadge, { autoAlpha: 0 });
    svg.appendChild(topBadge);
    masterTl.to(topBadge, { autoAlpha: 1, duration: 0.3 }, 0.04);

    // =========================================================================
    // STAGE 01: HOOK — 4 KATA AKRAB YANG MENJEBAK (b1_hook: 0.81..23.67s)
    // =========================================================================
    (function buildStage01Hook() {
      const bSub1 = blk("b1_sub1");
      const stg = makeStage("pbm0103-stage-01-hook", 0, bSub1.start - 0.35);

      const head = htmlEl("div", { class: "sp-v10-head" });
      const titleEl = htmlEl("h2", { class: "sp-v10-title" }, "4 Kata Akrab yang Sering Menjebak");
      const badgeEl = htmlEl("span", { class: "sp-v10-pill" }, "BABAK 1 • RADAR EYD V");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);

      writeText(masterTl, titleEl, at("Setiap hari", 1, -0.1, "b1_hook"), { duration: 1.1 });

      const grid = reserveGrid(
        stg,
        [
          { id: "pbm0103-hk-1", className: "v10-card pbm0103-hook-card" },
          { id: "pbm0103-hk-2", className: "v10-card pbm0103-hook-card" },
          { id: "pbm0103-hk-3", className: "v10-card pbm0103-hook-card" },
          { id: "pbm0103-hk-4", className: "v10-card pbm0103-hook-card" },
        ],
        { id: "pbm0103-hook-grid", className: "pbm0103-hook-grid" }
      );

      // Helper to build 4 distinct morph chamber SVGs (SVG #2, #3, #4, #5)
      const hookSpecs = [
        {
          num: "01",
          tag: "Akhiran -sis",
          wrong: "analisa",
          right: "analisis",
          note: "Akhiran -sis tetap utuh",
          syncWord: "analisa",
          buildArt: () => {
            const s = svgEl("svg", { viewBox: "0 0 256 126", "aria-hidden": "true" });
            s.append(
              svgEl("rect", { x: 14, y: 18, width: 122, height: 42, rx: 10, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
              svgEl("text", { x: 75, y: 46, "text-anchor": "middle", "font-size": 21, "font-weight": 800, fill: "var(--v-ink)" }, "analis")
            );
            const badBox = svgEl("g", {});
            badBox.append(
              svgEl("rect", { x: 146, y: 18, width: 46, height: 42, rx: 10, fill: "var(--v-danger-bg)", stroke: "var(--v-danger)", "stroke-width": 2.2 }),
              svgEl("text", { x: 169, y: 46, "text-anchor": "middle", "font-size": 22, "font-weight": 900, fill: "var(--v-danger)" }, "a")
            );
            const slash = svgEl("line", { x1: 152, y1: 52, x2: 186, y2: 26, stroke: "var(--v-danger)", "stroke-width": 3.5, "stroke-linecap": "round" });
            const arrow = svgEl("path", { d: "M128 66 V92 M118 82 L128 94 L138 82", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round" });
            const goodBox = svgEl("g", {});
            goodBox.append(
              svgEl("rect", { x: 198, y: 18, width: 46, height: 42, rx: 10, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.4 }),
              svgEl("text", { x: 221, y: 46, "text-anchor": "middle", "font-size": 22, "font-weight": 900, fill: "var(--v-correct)" }, "is")
            );
            const pillBg = svgEl("rect", { x: 46, y: 98, width: 164, height: 24, rx: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 1.4 });
            const pillTx = svgEl("text", { x: 128, y: 115, "text-anchor": "middle", "font-size": 14.5, "font-weight": 800, fill: "var(--v-accent)" }, "-sa → -sis");
            s.append(badBox, slash, goodBox, arrow, pillBg, pillTx);
            gsap.set([goodBox], { autoAlpha: 0, x: 14 });
            return { s, badBox, slash, arrow, goodBox };
          },
        },
        {
          num: "02",
          tag: "Bunyi f → v",
          wrong: "aktifitas",
          right: "aktivitas",
          note: "-if + -itas wajib pakai v",
          syncWord: "aktifitas",
          buildArt: () => {
            const s = svgEl("svg", { viewBox: "0 0 256 126", "aria-hidden": "true" });
            s.append(
              svgEl("rect", { x: 10, y: 18, width: 72, height: 42, rx: 10, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
              svgEl("text", { x: 46, y: 46, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-ink)" }, "akti"),
              svgEl("rect", { x: 174, y: 18, width: 72, height: 42, rx: 10, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
              svgEl("text", { x: 210, y: 46, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-ink)" }, "itas")
            );
            const badBox = svgEl("g", {});
            badBox.append(
              svgEl("rect", { x: 92, y: 18, width: 72, height: 42, rx: 10, fill: "var(--v-danger-bg)", stroke: "var(--v-danger)", "stroke-width": 2.2 }),
              svgEl("text", { x: 128, y: 46, "text-anchor": "middle", "font-size": 23, "font-weight": 900, fill: "var(--v-danger)" }, "f")
            );
            const slash = svgEl("line", { x1: 112, y1: 50, x2: 144, y2: 26, stroke: "var(--v-danger)", "stroke-width": 3.5, "stroke-linecap": "round" });
            const arrow = svgEl("path", { d: "M100 76 C116 94, 140 94, 156 76", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3.5, "stroke-linecap": "round" });
            const goodBox = svgEl("g", {});
            goodBox.append(
              svgEl("rect", { x: 92, y: 18, width: 72, height: 42, rx: 10, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
              svgEl("text", { x: 128, y: 46, "text-anchor": "middle", "font-size": 23, "font-weight": 900, fill: "var(--v-correct)" }, "v")
            );
            const pillBg = svgEl("rect", { x: 46, y: 98, width: 164, height: 24, rx: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 1.4 });
            const pillTx = svgEl("text", { x: 128, y: 115, "text-anchor": "middle", "font-size": 14.5, "font-weight": 800, fill: "var(--v-accent)" }, "f → v (-itas)");
            s.append(badBox, slash, goodBox, arrow, pillBg, pillTx);
            gsap.set([goodBox], { autoAlpha: 0, scale: 0.75, transformOrigin: "128px 39px" });
            return { s, badBox, slash, arrow, goodBox };
          },
        },
        {
          num: "03",
          tag: "Vokal e → i",
          wrong: "resiko",
          right: "risiko",
          note: "Vokal asli i bukan e",
          syncWord: "resiko",
          buildArt: () => {
            const s = svgEl("svg", { viewBox: "0 0 256 126", "aria-hidden": "true" });
            s.append(
              svgEl("rect", { x: 14, y: 18, width: 44, height: 42, rx: 10, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
              svgEl("text", { x: 36, y: 46, "text-anchor": "middle", "font-size": 21, "font-weight": 800, fill: "var(--v-ink)" }, "r"),
              svgEl("rect", { x: 138, y: 18, width: 104, height: 42, rx: 10, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
              svgEl("text", { x: 190, y: 46, "text-anchor": "middle", "font-size": 21, "font-weight": 800, fill: "var(--v-ink)" }, "siko")
            );
            const badBox = svgEl("g", {});
            badBox.append(
              svgEl("rect", { x: 68, y: 18, width: 60, height: 42, rx: 10, fill: "var(--v-danger-bg)", stroke: "var(--v-danger)", "stroke-width": 2.2 }),
              svgEl("text", { x: 98, y: 46, "text-anchor": "middle", "font-size": 23, "font-weight": 900, fill: "var(--v-danger)" }, "e")
            );
            const slash = svgEl("line", { x1: 82, y1: 50, x2: 114, y2: 26, stroke: "var(--v-danger)", "stroke-width": 3.5, "stroke-linecap": "round" });
            const arrow = svgEl("path", { d: "M98 66 V90 M89 81 L98 92 L107 81", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round" });
            const goodBox = svgEl("g", {});
            goodBox.append(
              svgEl("rect", { x: 68, y: 18, width: 60, height: 42, rx: 10, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
              svgEl("text", { x: 98, y: 46, "text-anchor": "middle", "font-size": 23, "font-weight": 900, fill: "var(--v-correct)" }, "i")
            );
            const pillBg = svgEl("rect", { x: 46, y: 98, width: 164, height: 24, rx: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 1.4 });
            const pillTx = svgEl("text", { x: 128, y: 115, "text-anchor": "middle", "font-size": 14.5, "font-weight": 800, fill: "var(--v-accent)" }, "vokal e → i");
            s.append(badBox, slash, goodBox, arrow, pillBg, pillTx);
            gsap.set([goodBox], { autoAlpha: 0, y: -12 });
            return { s, badBox, slash, arrow, goodBox };
          },
        },
        {
          num: "04",
          tag: "Deret i + e",
          wrong: "karir",
          right: "karier",
          note: "Sisipkan vokal e (ka-ri-er)",
          syncWord: "karir",
          buildArt: () => {
            const s = svgEl("svg", { viewBox: "0 0 256 126", "aria-hidden": "true" });
            s.append(
              svgEl("rect", { x: 14, y: 18, width: 108, height: 42, rx: 10, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
              svgEl("text", { x: 68, y: 46, "text-anchor": "middle", "font-size": 21, "font-weight": 800, fill: "var(--v-ink)" }, "kari"),
              svgEl("rect", { x: 190, y: 18, width: 52, height: 42, rx: 10, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
              svgEl("text", { x: 216, y: 46, "text-anchor": "middle", "font-size": 21, "font-weight": 800, fill: "var(--v-ink)" }, "r")
            );
            const badBox = svgEl("g", {});
            badBox.append(
              svgEl("rect", { x: 132, y: 18, width: 48, height: 42, rx: 10, fill: "var(--v-danger-bg)", stroke: "var(--v-danger)", "stroke-width": 2, "stroke-dasharray": "5 3" }),
              svgEl("text", { x: 156, y: 46, "text-anchor": "middle", "font-size": 20, "font-weight": 900, fill: "var(--v-danger)" }, "∅")
            );
            const slash = svgEl("path", { d: "M156 68 V88", fill: "none", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linecap": "round" });
            const arrow = svgEl("path", { d: "M156 90 V66 M147 75 L156 64 L165 75", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round" });
            const goodBox = svgEl("g", {});
            goodBox.append(
              svgEl("rect", { x: 132, y: 18, width: 48, height: 42, rx: 10, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
              svgEl("text", { x: 156, y: 46, "text-anchor": "middle", "font-size": 23, "font-weight": 900, fill: "var(--v-correct)" }, "e")
            );
            const pillBg = svgEl("rect", { x: 46, y: 98, width: 164, height: 24, rx: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 1.4 });
            const pillTx = svgEl("text", { x: 128, y: 115, "text-anchor": "middle", "font-size": 14.5, "font-weight": 800, fill: "var(--v-accent)" }, "sisip +e → ie");
            s.append(badBox, slash, goodBox, arrow, pillBg, pillTx);
            gsap.set([goodBox], { autoAlpha: 0, y: 16 });
            return { s, badBox, slash, arrow, goodBox };
          },
        },
      ];

      const hookCards = hookSpecs.map((spec, idx) => {
        const slot = grid.slots[idx];
        const ribbon = htmlEl("div", { class: "pbm0103-hook-ribbon" }, [
          htmlEl("span", {}, `${spec.num}`),
          htmlEl("span", {}, spec.tag),
        ]);
        const art = spec.buildArt();
        const svgWrap = htmlEl("div", { class: "pbm0103-hook-svg" }, art.s);
        const wWrong = htmlEl("div", { class: "pbm0103-word-wrong" }, spec.wrong);
        const wRight = htmlEl("div", { class: "pbm0103-word-right" }, spec.right);
        const pairWrap = htmlEl("div", { class: "pbm0103-word-pair" }, [wWrong, wRight]);
        const noteEl = htmlEl("div", { class: "pbm0103-hook-note" }, spec.note);
        gsap.set([wRight, noteEl], { autoAlpha: 0, y: 8 });
        slot.append(ribbon, svgWrap, pairWrap, noteEl);
        return { slot, ribbon, art, wWrong, wRight, noteEl, spec };
      });

      const verdictBar = htmlEl("div", { class: "pbm0103-verdict-bar" });
      const verdictText = htmlEl(
        "div",
        { class: "pbm0103-verdict-text" },
        "Terasa akrab di telinga, tapi SALAH telak menurut kaidah EYD V!"
      );
      const verdictPill = htmlEl("span", { class: "sp-v10-pill is-danger" }, "0/4 BAKU");
      verdictBar.append(verdictText, verdictPill);
      gsap.set(verdictBar, { autoAlpha: 0, y: 12 });
      stg.appendChild(verdictBar);

      // Reveal each of the 4 cards right as narrator names them
      hookCards.forEach((hc, idx) => {
        const wSp = span(hc.spec.syncWord, 1, "b1_hook");
        grid.revealSlot(masterTl, idx, wSp.start - 0.14, 0.36);
        writeText(masterTl, hc.wWrong, wSp.start - 0.08, { duration: 0.45 });
        vocalHighlight(masterTl, hc.wWrong, wSp.start, wSp.end, { tone: "danger", fadeAfter: true });
      });

      // Media sosial & telinga wajar pulse
      const tMedia = at("di media sosial", 1, -0.1, "b1_hook");
      masterTl.to(
        hookCards.map((h) => h.slot),
        { y: -4, duration: 0.3, stagger: 0.1, yoyo: true, repeat: 1, ease: "sine.inOut" },
        tMedia
      );

      const tTelinga = at("Telingamu menganggap", 1, -0.1, "b1_hook");
      masterTl.to(verdictBar, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power3.out" }, tTelinga);
      writeText(masterTl, verdictText, tTelinga + 0.05, { duration: 1.4 });

      // "Padahal, di lembar ujian tulis, keempatnya SALAH telak"
      const spSalah = span("keempatnya SALAH telak", 1, "b1_hook");
      hookCards.forEach((hc, idx) => {
        const tSlash = spSalah.start - 0.12 + idx * 0.16;
        drawSvgStroke(masterTl, hc.art.slash, tSlash, 0.32);
        masterTl.call(() => hc.ribbon.classList.add("is-danger"), null, tSlash);
        setCardTone(hc.slot, "danger", tSlash);
      });
      vocalHighlight(masterTl, verdictPill, spSalah.start, spSalah.end, { tone: "danger", fadeAfter: false });

      // Transform all 4 to baku on "kaidah ejaan EYD lima" -> "empat kelas pola penentunya"
      const tEyd = at("kaidah ejaan EYD lima", 1, -0.12, "b1_hook");
      hookCards.forEach((hc, idx) => {
        const tFix = tEyd + idx * 0.32;
        drawSvgStroke(masterTl, hc.art.arrow, tFix, 0.38);
        masterTl.to(hc.art.goodBox, { autoAlpha: 1, x: 0, y: 0, scale: 1, duration: 0.34, ease: "back.out(1.6)" }, tFix + 0.08);
        masterTl.to(hc.wRight, { autoAlpha: 1, y: 0, duration: 0.3, ease: "power2.out" }, tFix + 0.12);
        writeText(masterTl, hc.wRight, tFix + 0.14, { duration: 0.42 });
        masterTl.call(
          () => {
            hc.ribbon.classList.remove("is-danger");
            hc.ribbon.classList.add("is-correct");
          },
          null,
          tFix + 0.14
        );
        setCardTone(hc.slot, "correct", tFix + 0.14);
      });

      const tBedah = at("Hari ini kita bedah", 1, -0.1, "b1_hook");
      hookCards.forEach((hc, idx) => {
        masterTl.to(hc.noteEl, { autoAlpha: 1, y: 0, duration: 0.28 }, tBedah + idx * 0.14);
      });
      const spEmpat = span("empat kelas pola penentunya", 1, "b1_hook");
      masterTl.call(
        () => {
          verdictPill.classList.remove("is-danger");
          verdictPill.classList.add("is-correct");
          verdictPill.textContent = "4 KELAS POLA EYD V";
        },
        null,
        spEmpat.start - 0.1
      );
      vocalHighlight(masterTl, verdictPill, spEmpat.start, spEmpat.end, { tone: "correct", fadeAfter: false });
    })();

    // =========================================================================
    // STAGE 02: 4 KELAS POLA KATA BAKU EYD V (b1_sub1 .. b1_end: 25.52..134.30s)
    // =========================================================================
    (function buildStage02RuleMatrix() {
      const bSub1 = blk("b1_sub1");
      const bEnd = blk("b1_end");
      const stg = makeStage("pbm0103-stage-02-matrix", bSub1.start - 0.2, bEnd.end + 0.15);

      const head = htmlEl("div", { class: "sp-v10-head" });
      const titleEl = htmlEl("h2", { class: "sp-v10-title" }, "Peta 4 Kelas Pola Kata Baku EYD V");
      const badgeEl = htmlEl("span", { class: "sp-v10-pill" }, "BABAK 1 • KERANGKA ATURAN");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);

      writeText(masterTl, titleEl, at("Kunci utamanya", 1, -0.1, "b1_sub1"), { duration: 1.05 });

      const grid = reserveGrid(
        stg,
        [
          { id: "pbm0103-cls-1", className: "v10-card pbm0103-class-card" },
          { id: "pbm0103-cls-2", className: "v10-card pbm0103-class-card" },
          { id: "pbm0103-cls-3", className: "v10-card pbm0103-class-card" },
          { id: "pbm0103-cls-4", className: "v10-card pbm0103-class-card" },
        ],
        { id: "pbm0103-matrix-grid", className: "pbm0103-matrix-grid" }
      );

      // SVG #6a: Kelas 1 — Akhiran Asing (-sis, -ik)
      const art1 = svgEl("svg", { viewBox: "0 0 146 146", "aria-hidden": "true" });
      const a1Frame = svgEl("rect", { x: 14, y: 18, width: 118, height: 42, rx: 11, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.2 });
      const a1Txt = svgEl("text", { x: 73, y: 45, "text-anchor": "middle", "font-size": 19, "font-weight": 900, fill: "var(--v-accent)" }, "-sis • -ik");
      const a1Arrow = svgEl("path", { d: "M73 66 V90 M64 81 L73 92 L82 81", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3.2, "stroke-linecap": "round", "stroke-linejoin": "round" });
      const a1Good = svgEl("rect", { x: 10, y: 98, width: 126, height: 32, rx: 10, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2 });
      const a1GoodTxt = svgEl("text", { x: 73, y: 119, "text-anchor": "middle", "font-size": 13.5, "font-weight": 800, fill: "var(--v-correct)" }, "UTUH BUKAN -sa");
      art1.append(a1Frame, a1Txt, a1Arrow, a1Good, a1GoodTxt);

      // SVG #6b: Kelas 2 — Bunyi f / v / p
      const art2 = svgEl("svg", { viewBox: "0 0 146 146", "aria-hidden": "true" });
      const a2Top = svgEl("rect", { x: 8, y: 16, width: 130, height: 44, rx: 11, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2 });
      const a2TopTxt = svgEl("text", { x: 73, y: 43, "text-anchor": "middle", "font-size": 15, "font-weight": 900, fill: "var(--v-correct)" }, "-if + -itas → v");
      const a2Mid = svgEl("line", { x1: 24, y1: 73, x2: 122, y2: 73, stroke: "var(--v-border)", "stroke-width": 2, "stroke-dasharray": "5 4" });
      const a2Bot = svgEl("rect", { x: 8, y: 86, width: 130, height: 44, rx: 11, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2 });
      const a2BotTxt = svgEl("text", { x: 73, y: 113, "text-anchor": "middle", "font-size": 13.5, "font-weight": 900, fill: "var(--v-accent)" }, "Serapan lama → p");
      art2.append(a2Top, a2TopTxt, a2Mid, a2Bot, a2BotTxt);

      // SVG #6c: Kelas 3 — Vokal Jebakan
      const art3 = svgEl("svg", { viewBox: "0 0 146 146", "aria-hidden": "true" });
      const a3Node1 = svgEl("g", {});
      a3Node1.append(
        svgEl("rect", { x: 14, y: 14, width: 118, height: 34, rx: 9, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 1.8 }),
        svgEl("text", { x: 73, y: 36, "text-anchor": "middle", "font-size": 16, "font-weight": 800, fill: "var(--v-correct)" }, "i ≠ e  (risiko)")
      );
      const a3Node2 = svgEl("g", {});
      a3Node2.append(
        svgEl("rect", { x: 14, y: 56, width: 118, height: 34, rx: 9, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 1.8 }),
        svgEl("text", { x: 73, y: 78, "text-anchor": "middle", "font-size": 16, "font-weight": 800, fill: "var(--v-accent)" }, "a ≠ e (sekadar)")
      );
      const a3Node3 = svgEl("g", {});
      a3Node3.append(
        svgEl("rect", { x: 14, y: 98, width: 118, height: 34, rx: 9, fill: "var(--v-mark-bg)", stroke: "var(--v-accent)", "stroke-width": 1.8 }),
        svgEl("text", { x: 73, y: 120, "text-anchor": "middle", "font-size": 16, "font-weight": 800, fill: "var(--v-ink)" }, "deret ie (karier)")
      );
      art3.append(a3Node1, a3Node2, a3Node3);

      // SVG #6d: Kelas 4 — Konsonan Serapan
      const art4 = svgEl("svg", { viewBox: "0 0 146 146", "aria-hidden": "true" });
      const a4Ring = svgEl("circle", { cx: 73, cy: 73, r: 62, fill: "none", stroke: "var(--v-accent)", "stroke-width": 2, "stroke-dasharray": "6 4", opacity: "0.45" });
      const a4N1 = svgEl("g", {});
      a4N1.append(
        svgEl("rect", { x: 24, y: 20, width: 98, height: 30, rx: 9, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 1.8 }),
        svgEl("text", { x: 73, y: 40, "text-anchor": "middle", "font-size": 15, "font-weight": 800, fill: "var(--v-correct)" }, "z: izin")
      );
      const a4N2 = svgEl("g", {});
      a4N2.append(
        svgEl("rect", { x: 24, y: 58, width: 98, height: 30, rx: 9, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 1.8 }),
        svgEl("text", { x: 73, y: 78, "text-anchor": "middle", "font-size": 15, "font-weight": 800, fill: "var(--v-accent)" }, "s: asas")
      );
      const a4N3 = svgEl("g", {});
      a4N3.append(
        svgEl("rect", { x: 18, y: 96, width: 110, height: 30, rx: 9, fill: "var(--v-surface)", stroke: "var(--v-ink)", "stroke-width": 1.8 }),
        svgEl("text", { x: 73, y: 116, "text-anchor": "middle", "font-size": 14, "font-weight": 800, fill: "var(--v-ink)" }, "ks: kompleks")
      );
      art4.append(a4Ring, a4N1, a4N2, a4N3);

      function populateClassCard(slot, numLabel, title, ruleText, artSvg, chipDefs) {
        const artWrap = htmlEl("div", { class: "pbm0103-class-art" }, artSvg);
        const body = htmlEl("div", { class: "pbm0103-class-body" });
        const cHead = htmlEl("div", { class: "pbm0103-class-head" }, [
          htmlEl("span", { class: "sp-v10-pill" }, numLabel),
          htmlEl("div", { class: "pbm0103-class-title" }, title),
        ]);
        const cRule = htmlEl("div", { class: "pbm0103-class-rule" }, ruleText);
        const chipRow = htmlEl("div", { class: "pbm0103-chip-row" });
        const chips = chipDefs.map((cd) => {
          const ch = htmlEl("span", { class: `pbm0103-chip ${cd.cls || ""}` }, cd.text);
          gsap.set(ch, { autoAlpha: 0, scale: 0.9 });
          chipRow.appendChild(ch);
          return ch;
        });
        body.append(cHead, cRule, chipRow);
        slot.append(artWrap, body);
        return { slot, cHead, cRule, chips };
      }

      const c1 = populateClassCard(
        grid.slots[0],
        "KELAS 1",
        "Akhiran Asing",
        "Serapan Yunani & Inggris mempertahankan akhiran -sis utuh, bukan -sa.",
        art1,
        [
          { text: "analisis ✓", cls: "is-correct" },
          { text: "hipotesis ✓", cls: "is-correct" },
          { text: "bukan analisa ✕", cls: "is-danger" },
        ]
      );
      const c2 = populateClassCard(
        grid.slots[1],
        "KELAS 2",
        "Bunyi f / v / p",
        "Akhiran -if + -itas wajib pakai v; serapan lama memakai huruf p.",
        art2,
        [
          { text: "aktivitas ✓", cls: "is-correct" },
          { text: "produktivitas ✓", cls: "is-correct" },
          { text: "napas & pikir ✓", cls: "is-accent" },
        ]
      );
      const c3 = populateClassCard(
        grid.slots[2],
        "KELAS 3",
        "Vokal Jebakan",
        "Kunci vokal asli: i bukan e, a bukan e, dan deret vokal i + e.",
        art3,
        [
          { text: "risiko (i)", cls: "is-correct" },
          { text: "sekadar (a)", cls: "is-correct" },
          { text: "karier (ie)", cls: "is-accent" },
        ]
      );
      const c4 = populateClassCard(
        grid.slots[3],
        "KELAS 4",
        "Konsonan Serapan",
        "Jaga konsonan serapan Arab (z, s) dan gugus konsonan akhir (ks).",
        art4,
        [
          { text: "izin (z)", cls: "is-correct" },
          { text: "asas (s)", cls: "is-correct" },
          { text: "kompleks (ks)", cls: "is-accent" },
        ]
      );

      // Bottom bar: switches from Logika Pembeda (b1_sub3) to Tabel Rujukan Bridge (b1_end)
      const logicBar = htmlEl("div", { class: "pbm0103-logic-bar" });
      const logicPane1 = htmlEl("div", { class: "pbm0103-logic-pane" });
      const logicText1 = htmlEl(
        "div",
        { style: "font-size:17px;font-weight:800;color:var(--v-ink);" },
        "Prinsip Inti: Jangan percaya telinga santai — acuan baku adalah bentuk asal bahasa sumber & morfologi teratur."
      );
      const logicBadge1 = htmlEl("span", { class: "sp-v10-pill is-accent" }, "LOGIKA EYD V");
      logicPane1.append(logicBadge1, logicText1);

      const logicPane2 = htmlEl("div", { class: "pbm0103-logic-pane" });
      const bridgeArrowSvg = svgEl("svg", { viewBox: "0 0 36 36", width: "32", height: "32", "aria-hidden": "true" });
      const bridgePath = svgEl("path", {
        d: "M18 6 V28 M10 20 L18 29 L26 20",
        fill: "none",
        stroke: "var(--v-accent)",
        "stroke-width": 3.5,
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
      });
      bridgeArrowSvg.appendChild(bridgePath);
      const bridgeText = htmlEl(
        "div",
        { style: "font-size:17.5px;font-weight:800;color:var(--v-ink);" },
        "Daftar 62 pasangan kata baku siap disaring di Tabel Rujukan Bawah Layar!"
      );
      const bridgePill = htmlEl("span", { class: "sp-v10-pill is-correct" }, "TABEL BAWAH ↓");
      logicPane2.append(bridgeArrowSvg, bridgeText, bridgePill);

      gsap.set([logicBar, logicPane1, logicPane2], { autoAlpha: 0 });
      logicBar.append(logicPane1, logicPane2);
      stg.appendChild(logicBar);

      // --- Choreography b1_sub1: Kelas 1 & Kelas 2 ---
      const tK1 = at("Kelas satu", 1, -0.14, "b1_sub1");
      grid.revealSlot(masterTl, 0, tK1, 0.38);
      setCardTone(c1.slot, "accent", tK1);
      writeText(masterTl, c1.cRule, at("bahasa Yunani dan Inggris", 1, -0.1, "b1_sub1"), { duration: 1.4 });
      drawSvgStroke(masterTl, a1Arrow, at("mempertahankan akhiran sis", 1, -0.1, "b1_sub1"), 0.5);

      const spAnal = span("analisis", 1, "b1_sub1");
      masterTl.to(c1.chips[0], { autoAlpha: 1, scale: 1, duration: 0.3 }, spAnal.start - 0.12);
      vocalHighlight(masterTl, c1.chips[0], spAnal.start, spAnal.end, { tone: "correct", fadeAfter: true });

      const spHipo = span("hipotesis", 1, "b1_sub1");
      masterTl.to(c1.chips[1], { autoAlpha: 1, scale: 1, duration: 0.3 }, spHipo.start - 0.12);
      vocalHighlight(masterTl, c1.chips[1], spHipo.start, spHipo.end, { tone: "correct", fadeAfter: true });

      const spBukAn = span("bukan analisa", 1, "b1_sub1");
      masterTl.to(c1.chips[2], { autoAlpha: 1, scale: 1, duration: 0.3 }, spBukAn.start - 0.12);
      vocalHighlight(masterTl, c1.chips[2], spBukAn.start, spBukAn.end, { tone: "danger", fadeAfter: true });

      // Kelas 2
      const tK2 = at("Kelas dua", 1, -0.14, "b1_sub1");
      setCardTone(c1.slot, null, tK2);
      grid.revealSlot(masterTl, 1, tK2, 0.38);
      setCardTone(c2.slot, "accent", tK2);
      writeText(masterTl, c2.cRule, at("berakhiran if", 1, -0.1, "b1_sub1"), { duration: 1.5 });
      svgPartSpotlight(masterTl, a2Top, [a2Bot], at("WAJIB memakai huruf vee", 1, -0.1, "b1_sub1"), at("serapan lama", 1, -0.1, "b1_sub1"), { tone: "correct" });

      const spAkt = span("aktivitas", 1, "b1_sub1");
      masterTl.to(c2.chips[0], { autoAlpha: 1, scale: 1, duration: 0.3 }, spAkt.start - 0.12);
      vocalHighlight(masterTl, c2.chips[0], spAkt.start, spAkt.end, { tone: "correct", fadeAfter: true });

      const spProd = span("produktivitas", 1, "b1_sub1");
      masterTl.to(c2.chips[1], { autoAlpha: 1, scale: 1, duration: 0.3 }, spProd.start - 0.12);
      vocalHighlight(masterTl, c2.chips[1], spProd.start, spProd.end, { tone: "correct", fadeAfter: true });

      const tLama = at("serapan lama", 1, -0.1, "b1_sub1");
      svgPartSpotlight(masterTl, a2Bot, [a2Top], tLama, at("huruf pe bukan ef", 1, 0.5, "b1_sub1"), { tone: "accent" });
      const spNapas = span("napas", 1, "b1_sub1");
      masterTl.to(c2.chips[2], { autoAlpha: 1, scale: 1, duration: 0.3 }, spNapas.start - 0.12);
      vocalHighlight(masterTl, c2.chips[2], spNapas.start, span("huruf pe bukan ef", 1, "b1_sub1").end, { tone: "correct", fadeAfter: true });

      // --- Choreography b1_sub2: Kelas 3 & Kelas 4 ---
      const tK3 = at("Kelas tiga", 1, -0.14, "b1_sub2");
      setCardTone(c2.slot, null, tK3);
      grid.revealSlot(masterTl, 2, tK3, 0.38);
      setCardTone(c3.slot, "accent", tK3);
      writeText(masterTl, c3.cRule, at("i dengan e", 1, -0.1, "b1_sub2"), { duration: 1.6 });

      const spRis = span("risiko", 1, "b1_sub2");
      masterTl.to(c3.chips[0], { autoAlpha: 1, scale: 1, duration: 0.3 }, spRis.start - 0.12);
      svgPartSpotlight(masterTl, a3Node1, [a3Node2, a3Node3], spRis.start - 0.1, span("sekadar", 1, "b1_sub2").start - 0.15, { tone: "correct" });
      vocalHighlight(masterTl, c3.chips[0], spRis.start, spRis.end + 1.1, { tone: "correct", fadeAfter: true });

      const spSek = span("sekadar", 1, "b1_sub2");
      masterTl.to(c3.chips[1], { autoAlpha: 1, scale: 1, duration: 0.3 }, spSek.start - 0.12);
      svgPartSpotlight(masterTl, a3Node2, [a3Node1, a3Node3], spSek.start - 0.1, span("karier", 1, "b1_sub2").start - 0.15, { tone: "accent" });
      vocalHighlight(masterTl, c3.chips[1], spSek.start, spSek.end + 1.1, { tone: "correct", fadeAfter: true });

      const spKar = span("karier", 1, "b1_sub2");
      const spKaRiEr = span("ka ri er", 1, "b1_sub2");
      masterTl.to(c3.chips[2], { autoAlpha: 1, scale: 1, duration: 0.3 }, spKar.start - 0.12);
      svgPartSpotlight(masterTl, a3Node3, [a3Node1, a3Node2], spKar.start - 0.1, spKaRiEr.end + 0.6, { tone: "accent" });
      vocalHighlight(masterTl, c3.chips[2], spKar.start, spKaRiEr.end, { tone: "correct", fadeAfter: true });

      // Kelas 4
      const tK4 = at("Kelas empat", 1, -0.14, "b1_sub2");
      setCardTone(c3.slot, null, tK4);
      grid.revealSlot(masterTl, 3, tK4, 0.38);
      setCardTone(c4.slot, "accent", tK4);
      drawSvgStroke(masterTl, a4Ring, at("serapan ganda", 1, -0.1, "b1_sub2"), 0.7);
      writeText(masterTl, c4.cRule, at("serapan Arab", 1, -0.1, "b1_sub2"), { duration: 1.4 });

      const spIzin = span("izin", 1, "b1_sub2");
      masterTl.to(c4.chips[0], { autoAlpha: 1, scale: 1, duration: 0.3 }, spIzin.start - 0.12);
      svgPartSpotlight(masterTl, a4N1, [a4N2, a4N3], spIzin.start - 0.1, span("asas", 1, "b1_sub2").start - 0.15, { tone: "correct" });
      vocalHighlight(masterTl, c4.chips[0], spIzin.start, span("huruf zet bukan je", 1, "b1_sub2").end, { tone: "correct", fadeAfter: true });

      const spAsas = span("asas", 1, "b1_sub2");
      masterTl.to(c4.chips[1], { autoAlpha: 1, scale: 1, duration: 0.3 }, spAsas.start - 0.12);
      svgPartSpotlight(masterTl, a4N2, [a4N1, a4N3], spAsas.start - 0.1, span("kompleks", 1, "b1_sub2").start - 0.15, { tone: "accent" });
      vocalHighlight(masterTl, c4.chips[1], spAsas.start, span("huruf es bukan zet", 1, "b1_sub2").end, { tone: "correct", fadeAfter: true });

      const spKomp = span("kompleks", 1, "b1_sub2");
      masterTl.to(c4.chips[2], { autoAlpha: 1, scale: 1, duration: 0.3 }, spKomp.start - 0.12);
      svgPartSpotlight(masterTl, a4N3, [a4N1, a4N2], spKomp.start - 0.1, span("gugus ka dan es", 1, "b1_sub2").end + 0.4, { tone: "accent" });
      vocalHighlight(masterTl, c4.chips[2], spKomp.start, span("gugus ka dan es", 1, "b1_sub2").end, { tone: "correct", fadeAfter: true });

      // --- Choreography b1_sub3: Logika Pembeda ---
      const tLog = at("Logika pembedanya jelas", 1, -0.12, "b1_sub3");
      setCardTone(c4.slot, null, tLog);
      masterTl.to(logicBar, { autoAlpha: 1, duration: 0.3 }, tLog);
      masterTl.to(logicPane1, { autoAlpha: 1, duration: 0.3 }, tLog);
      writeText(masterTl, logicText1, at("Telinga kita sering tertipu", 1, -0.1, "b1_sub3"), { duration: 2.2 });
      const spSumber = span("bentuk asal bahasa sumber", 1, "b1_sub3");
      vocalHighlight(masterTl, logicBadge1, spSumber.start, span("perubahan morfologi yang teratur", 1, "b1_sub3").end, { tone: "correct", fadeAfter: true });

      // --- Choreography b1_end: Recap 4 classes + Bridge to Companion Table ---
      const tEnd1 = at("Daftar lengkap empat kelas pola", 1, -0.12, "b1_end");
      masterTl.to(logicPane1, { autoAlpha: 0, duration: 0.25 }, tEnd1);
      masterTl.to(logicPane2, { autoAlpha: 1, duration: 0.3 }, tEnd1 + 0.2);

      const recapTargets = [
        { sp: span("Akhiran Asing", 1, "b1_end"), slot: c1.slot },
        { sp: span("Bunyi ef vee pe", 1, "b1_end"), slot: c2.slot },
        { sp: span("Vokal Jebakan", 1, "b1_end"), slot: c3.slot },
        { sp: span("Konsonan Serapan", 1, "b1_end"), slot: c4.slot },
      ];
      recapTargets.forEach((rt) => {
        setCardTone(rt.slot, "correct", rt.sp.start - 0.1);
        masterTl.to(rt.slot, { scale: 1.02, duration: 0.25, yoyo: true, repeat: 1, ease: "sine.inOut" }, rt.sp.start);
      });

      const tTable = at("tabel rujukan bawah layar", 1, -0.12, "b1_end");
      writeText(masterTl, bridgeText, tTable - 0.2, { duration: 1.3 });
      drawSvgStroke(masterTl, bridgePath, tTable, 0.45);
      masterTl.to(bridgeArrowSvg, { y: 4, duration: 0.35, repeat: 3, yoyo: true, ease: "sine.inOut" }, tTable + 0.35);
      vocalHighlight(masterTl, bridgePill, tTable, span("kamu saring kapan saja", 1, "b1_end").end, { tone: "correct", fadeAfter: false });
    })();

    // =========================================================================
    // STINGER 1 -> BABAK 2 (134.45s .. 136.95s)
    // =========================================================================
    makeStinger("pbm0103-stinger-1", "BABAK 2 • WORKED EXAMPLE", "Bedah Kalimat 3 Cacat", 134.45, 136.95);

    // =========================================================================
    // STAGE 03: SENTENCE SURGERY (b2_setup .. b2_end: 137.20..228.10s)
    // =========================================================================
    (function buildStage03Surgery() {
      const bSetup = blk("b2_setup");
      const bEnd2 = blk("b2_end");
      const stg = makeStage("pbm0103-stage-03-surgery", bSetup.start - 0.2, bEnd2.end + 0.15);

      const head = htmlEl("div", { class: "sp-v10-head" });
      const titleEl = htmlEl("h2", { class: "sp-v10-title" }, "Bedah Kalimat Multi-Cacat (3 Cacat)");
      const badgeEl = htmlEl("span", { class: "sp-v10-pill is-danger" }, "3 CACAT TERDETEKSI");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);

      writeText(masterTl, titleEl, at("Sekarang mari bedah", 1, -0.1, "b2_setup"), { duration: 1.0 });

      // Top Sentence Surgery Card
      const topCard = htmlEl("div", { class: "v10-card pbm0103-surg-top" });
      const rail = htmlEl("div", { class: "sp-v10-surg-rail" });
      const railFill = htmlEl("div", {
        style: "height:6px;width:100%;border-radius:99px;background:var(--v-accent);transform-origin:left center;",
      });
      gsap.set(railFill, { scaleX: 0 });
      rail.appendChild(railFill);

      function makeSurgSlot(idPrefix, badWord, goodWord) {
        const slot = htmlEl("span", { id: `${idPrefix}-slot`, class: "pbm0103-surg-slot" });
        const badWrap = htmlEl("span", { class: "pbm0103-surg-bad" }, badWord);
        const strike = htmlEl("span", { class: "pbm0103-surg-strike" });
        gsap.set(strike, { scaleX: 0 });
        badWrap.appendChild(strike);
        const arrow = htmlEl("span", { style: "color:var(--v-muted);font-weight:800;" }, "→");
        const goodWrap = htmlEl("span", { class: "pbm0103-surg-good" }, goodWord);
        gsap.set([arrow, goodWrap], { autoAlpha: 0, display: "none" });
        slot.append(badWrap, arrow, goodWrap);
        return { slot, badWrap, strike, arrow, goodWrap };
      }

      const sDef1 = makeSurgSlot("pbm0103-d1", "Analisa", "Analisis");
      const sDef2 = makeSurgSlot("pbm0103-d2", "aktifitas", "aktivitas");
      const sDef3 = makeSurgSlot("pbm0103-d3", "resiko", "risiko");

      const seg1 = htmlEl("span", {}, " pakar ekonomi menunjukkan bahwa ");
      const seg2 = htmlEl("span", {}, " pasar digital memiliki ");
      const seg3 = htmlEl("span", {}, " fluktuasi tinggi.");

      const sentBox = htmlEl("div", { class: "pbm0103-surg-sentence" }, [
        sDef1.slot,
        seg1,
        sDef2.slot,
        seg2,
        sDef3.slot,
        seg3,
      ]);
      gsap.set([sDef1.slot, seg1, sDef2.slot, seg2, sDef3.slot, seg3], { autoAlpha: 0 });
      topCard.append(rail, sentBox);
      stg.appendChild(topCard);

      // Bottom Area: Left Scanner SVG (#7) + Right 3 Step Inspector Rows
      const bottomGrid = htmlEl("div", { class: "pbm0103-surg-bottom" });
      const scannerCard = htmlEl("div", { class: "v10-card pbm0103-scanner-card" });

      const scanSvg = svgEl("svg", { viewBox: "0 0 310 250", "aria-hidden": "true" });
      scanSvg.append(
        svgEl("rect", { x: 10, y: 10, width: 290, height: 34, rx: 10, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 1.5 }),
        svgEl("text", { x: 155, y: 32, "text-anchor": "middle", "font-size": 15, "font-weight": 800, fill: "var(--v-accent)" }, "LENSA BEDAH EYD V")
      );
      const lensRing = svgEl("circle", { cx: 74, cy: 138, r: 44, fill: "var(--v-surface-alt)", stroke: "var(--v-accent)", "stroke-width": 3.5 });
      const lensCrossH = svgEl("line", { x1: 42, y1: 138, x2: 106, y2: 138, stroke: "var(--v-accent)", "stroke-width": 1.8, "stroke-dasharray": "4 3" });
      const lensCrossV = svgEl("line", { x1: 74, y1: 106, x2: 74, y2: 170, stroke: "var(--v-accent)", "stroke-width": 1.8, "stroke-dasharray": "4 3" });
      const lensHandle = svgEl("line", { x1: 106, y1: 170, x2: 130, y2: 196, stroke: "var(--v-accent)", "stroke-width": 7, "stroke-linecap": "round" });
      const lensCenterTxt = svgEl("text", { x: 74, y: 145, "text-anchor": "middle", "font-size": 20, "font-weight": 900, fill: "var(--v-ink)" }, "3/3");

      function makeScanNode(y, label, code) {
        const g = svgEl("g", {});
        const r = svgEl("rect", { x: 146, y, width: 152, height: 50, rx: 12, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 });
        const dot = svgEl("circle", { cx: 168, cy: y + 25, r: 8, fill: "var(--v-danger)" });
        const t1 = svgEl("text", { x: 184, y: y + 22, "font-size": 14.5, "font-weight": 800, fill: "var(--v-ink)" }, label);
        const t2 = svgEl("text", { x: 184, y: y + 40, "font-size": 14, "font-weight": 700, fill: "var(--v-muted)" }, code);
        g.append(r, dot, t1, t2);
        scanSvg.appendChild(g);
        return { g, r, dot, t1, t2 };
      }

      scanSvg.append(lensRing, lensCrossH, lensCrossV, lensHandle, lensCenterTxt);
      const sn1 = makeScanNode(58, "Cacat 1", "-sa → -sis");
      const sn2 = makeScanNode(122, "Cacat 2", "f → v (-itas)");
      const sn3 = makeScanNode(186, "Cacat 3", "e → i (vokal)");
      scannerCard.appendChild(scanSvg);

      const stepsCol = htmlEl("div", { class: "pbm0103-steps-col" });
      function makeStepRow(num, headText, descText, pillText) {
        const row = htmlEl("div", { class: "pbm0103-step-row" });
        const left = htmlEl("div", { class: "pbm0103-step-left" });
        const hEl = htmlEl("div", { class: "pbm0103-step-head" }, [
          htmlEl("span", { class: "sp-v10-pill" }, num),
          htmlEl("span", {}, headText),
        ]);
        const dEl = htmlEl("div", { class: "pbm0103-step-desc" }, descText);
        left.append(hEl, dEl);
        const pill = htmlEl("span", { class: "pbm0103-chip is-correct" }, pillText);
        gsap.set(pill, { autoAlpha: 0, scale: 0.85 });
        row.append(left, pill);
        gsap.set(row, { autoAlpha: 0.32 });
        stepsCol.appendChild(row);
        return { row, hEl, dEl, pill };
      }

      const sr1 = makeStepRow("01", "Analisa → Analisis", "Serapan Yunani mempertahankan akhiran -sis (huruf i dan s), bukan -sa.", "KELAS 1 • -sis");
      const sr2 = makeStepRow("02", "aktifitas → aktivitas", "Kata dasar aktif + akhiran -itas wajib mengubah bunyi f menjadi v.", "KELAS 2 • f→v");
      const sr3 = makeStepRow("03", "resiko → risiko", "Serapan resmi bahasa Belanda memakai vokal asli i, bukan e.", "KELAS 3 • e→i");

      bottomGrid.append(scannerCard, stepsCol);
      stg.appendChild(bottomGrid);

      // --- Choreography b2_setup: Live sentence reveal ---
      const wSpans = sentenceSpans(
        "Analisa pakar ekonomi menunjukkan bahwa aktifitas pasar digital memiliki resiko fluktuasi tinggi",
        1,
        "b2_setup"
      );
      const tS1 = wSpans[0]?.start || at("Analisa", 1, -0.1, "b2_setup");
      const tSeg1 = wSpans[1]?.start || tS1 + 0.3;
      const tS2 = wSpans[5]?.start || at("aktifitas", 1, -0.1, "b2_setup");
      const tSeg2 = wSpans[6]?.start || tS2 + 0.5;
      const tS3 = wSpans[9]?.start || at("resiko", 1, -0.1, "b2_setup");
      const tSeg3 = wSpans[10]?.start || tS3 + 0.5;

      drawSvgStroke(masterTl, lensRing, at("tiga cacat sekaligus", 1, -0.1, "b2_setup"), 0.55);
      masterTl.to(sDef1.slot, { autoAlpha: 1, duration: 0.25 }, tS1 - 0.1);
      masterTl.to(seg1, { autoAlpha: 1, duration: 0.2 }, tSeg1 - 0.08);
      writeText(masterTl, seg1, tSeg1 - 0.06, { duration: Math.max(0.8, tS2 - tSeg1 - 0.15) });
      masterTl.to(sDef2.slot, { autoAlpha: 1, duration: 0.25 }, tS2 - 0.1);
      masterTl.to(seg2, { autoAlpha: 1, duration: 0.2 }, tSeg2 - 0.08);
      writeText(masterTl, seg2, tSeg2 - 0.06, { duration: Math.max(0.7, tS3 - tSeg2 - 0.15) });
      masterTl.to(sDef3.slot, { autoAlpha: 1, duration: 0.25 }, tS3 - 0.1);
      masterTl.to(seg3, { autoAlpha: 1, duration: 0.2 }, tSeg3 - 0.08);
      writeText(masterTl, seg3, tSeg3 - 0.06, { duration: 0.9 });

      // Highlight all 3 defects on "padahal tiga kata di dalamnya melanggar EYD lima"
      const tMelanggar = at("padahal tiga kata", 1, -0.1, "b2_setup");
      [sDef1.slot, sDef2.slot, sDef3.slot].forEach((sl, idx) => {
        masterTl.call(() => sl.classList.add("is-spot-danger"), null, tMelanggar + idx * 0.22);
      });
      const spMel = span("melanggar EYD lima", 1, "b2_setup");
      vocalHighlight(masterTl, badgeEl, spMel.start, spMel.end, { tone: "danger", fadeAfter: false });

      // Helper for each surgical step
      function runSurgeryStep(slotObj, scanNode, stepRow, sibNodes, tStart, tExplain, tFix, spGood, railProgress) {
        masterTl.to(stepRow.row, { autoAlpha: 1, duration: 0.3 }, tStart);
        setCardTone(stepRow.row, "accent", tStart);
        svgPartSpotlight(masterTl, scanNode.g, sibNodes.map((n) => n.g), tStart, spGood.end + 0.6, { tone: "accent" });
        writeText(masterTl, stepRow.dEl, tExplain, { duration: 1.5 });

        masterTl.to(slotObj.strike, { scaleX: 1, duration: 0.35, ease: "power2.out" }, tFix);
        masterTl.set([slotObj.arrow, slotObj.goodWrap], { display: "inline" }, tFix + 0.15);
        masterTl.to([slotObj.arrow, slotObj.goodWrap], { autoAlpha: 1, duration: 0.3 }, tFix + 0.16);
        writeText(masterTl, slotObj.goodWrap, tFix + 0.18, { duration: 0.48 });
        masterTl.call(
          () => {
            slotObj.slot.classList.remove("is-spot-danger");
            slotObj.slot.classList.add("is-spot-correct");
          },
          null,
          tFix + 0.2
        );
        masterTl.to(scanNode.dot, { attr: { fill: "var(--v-correct)" }, duration: 0.25 }, tFix + 0.2);
        masterTl.to(scanNode.r, { attr: { stroke: "var(--v-correct)" }, duration: 0.25 }, tFix + 0.2);
        masterTl.to(stepRow.pill, { autoAlpha: 1, scale: 1, duration: 0.3, ease: "back.out(1.6)" }, tFix + 0.24);
        setCardTone(stepRow.row, "correct", tFix + 0.24);
        masterTl.to(railFill, { scaleX: railProgress, duration: 0.5, ease: "power2.out" }, tFix + 0.2);
        vocalHighlight(masterTl, slotObj.goodWrap, spGood.start, spGood.end, { tone: "correct", fadeAfter: true });
      }

      // --- Step 1 (b2_step1) ---
      runSurgeryStep(
        sDef1,
        sn1,
        sr1,
        [sn2, sn3],
        at("Cacat pertama", 1, -0.14, "b2_step1"),
        at("kelas akhiran asing", 1, -0.1, "b2_step1"),
        at("kita ganti menjadi analisis", 1, -0.12, "b2_step1"),
        span("analisis", 1, "b2_step1"),
        0.33
      );

      // --- Step 2 (b2_step2) ---
      runSurgeryStep(
        sDef2,
        sn2,
        sr2,
        [sn1, sn3],
        at("Cacat kedua", 1, -0.14, "b2_step2"),
        at("Kata dasar aktif", 1, -0.1, "b2_step2"),
        at("Ubah aktifitas menjadi aktivitas", 1, -0.12, "b2_step2"),
        span("aktivitas", 1, "b2_step2"),
        0.66
      );

      // --- Step 3 (b2_step3) ---
      runSurgeryStep(
        sDef3,
        sn3,
        sr3,
        [sn1, sn2],
        at("Cacat ketiga", 1, -0.14, "b2_step3"),
        at("bahasa Belanda", 1, -0.1, "b2_step3"),
        at("perbaiki kata resiko menjadi risiko", 1, -0.12, "b2_step3"),
        span("risiko", 2, "b2_step3"),
        1.0
      );

      // --- b2_end: Final clean sweep ---
      const tClean = at("Setelah dibedah tuntas", 1, -0.12, "b2_end");
      masterTl.call(
        () => {
          badgeEl.classList.remove("is-danger");
          badgeEl.classList.add("is-correct");
          badgeEl.textContent = "✓ 100% BAKU EYD V";
          lensCenterTxt.textContent = "✓";
        },
        null,
        tClean
      );
      masterTl.to(lensRing, { attr: { stroke: "var(--v-correct)" }, duration: 0.35 }, tClean);

      const spEnd1 = span("analisis", 1, "b2_end");
      const spEnd2 = span("aktivitas", 1, "b2_end");
      const spEnd3 = span("risiko", 1, "b2_end");
      vocalHighlight(masterTl, sDef1.slot, spEnd1.start, spEnd1.end, { tone: "correct", fadeAfter: false });
      vocalHighlight(masterTl, sDef2.slot, spEnd2.start, spEnd2.end, { tone: "correct", fadeAfter: false });
      vocalHighlight(masterTl, sDef3.slot, spEnd3.start, spEnd3.end, { tone: "correct", fadeAfter: false });
    })();

    // =========================================================================
    // STINGER 2 -> BABAK 3 (228.25s .. 230.75s)
    // =========================================================================
    makeStinger("pbm0103-stinger-2", "BABAK 3 • LAB KONTRAS", "Radar Jebakan Sejajar", 228.25, 230.75);

    // =========================================================================
    // STAGE 04: LAB KONTRAS & 3 LANGKAH CEK CEPAT (b3_wrong1 .. b3_end)
    // =========================================================================
    (function buildStage04Contrast() {
      const bW1 = blk("b3_wrong1");
      const bW2 = blk("b3_wrong2");
      const bEnd3 = blk("b3_end");
      const stg = makeStage("pbm0103-stage-04-contrast", bW1.start - 0.2, bEnd3.end + 0.15);

      const head = htmlEl("div", { class: "sp-v10-head" });
      const titleEl = htmlEl("h2", { class: "sp-v10-title" }, "Radar Jebakan: Bandingkan Sejajar");
      const badgeEl = htmlEl("span", { class: "sp-v10-pill" }, "BABAK 3 • PASANGAN KONTRAS");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);

      writeText(masterTl, titleEl, at("Waspadai jebakan pertama", 1, -0.1, "b3_wrong1"), { duration: 1.0 });

      const shell = htmlEl("div", { class: "pbm0103-contrast-shell" });
      stg.appendChild(shell);

      // Helper to build a Contrast Pair Pane with custom Radar SVG (#8 and #9)
      function buildContrastPane(id, radarTitle, itemsMeta, wrongTokens, rightTokens, wrongNote, rightNote) {
        const pane = htmlEl("div", { id, class: "pbm0103-contrast-pane" });

        // Left Radar SVG
        const radarCard = htmlEl("div", { class: "v10-card pbm0103-radar-card" });
        const rSvg = svgEl("svg", { viewBox: "0 0 296 380", "aria-hidden": "true" });
        rSvg.append(
          svgEl("rect", { x: 14, y: 12, width: 268, height: 34, rx: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 1.5 }),
          svgEl("text", { x: 148, y: 34, "text-anchor": "middle", "font-size": 15, "font-weight": 800, fill: "var(--v-accent)" }, radarTitle)
        );
        const radarRing = svgEl("circle", { cx: 148, cy: 112, r: 44, fill: "var(--v-surface-alt)", stroke: "var(--v-danger)", "stroke-width": 2.5, "stroke-dasharray": "6 4" });
        const radarSweep = svgEl("path", { d: "M148 112 L182 86", fill: "none", stroke: "var(--v-accent)", "stroke-width": 3.5, "stroke-linecap": "round" });
        const radarDot = svgEl("circle", { cx: 148, cy: 112, r: 6, fill: "var(--v-accent)" });
        rSvg.append(radarRing, radarSweep, radarDot);

        const diffNodes = itemsMeta.map((im, idx) => {
          const y = 178 + idx * 96;
          const g = svgEl("g", {});
          const box = svgEl("rect", { x: 14, y, width: 268, height: 82, rx: 14, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 });
          const badT = svgEl("text", { x: 30, y: y + 32, "font-size": 18, "font-weight": 800, fill: "var(--v-danger)" }, `✕ ${im.bad}`);
          const arrT = svgEl("text", { x: 142, y: y + 32, "text-anchor": "middle", "font-size": 17, "font-weight": 900, fill: "var(--v-muted)" }, "→");
          const goodT = svgEl("text", { x: 164, y: y + 32, "font-size": 18, "font-weight": 900, fill: "var(--v-correct)" }, `✓ ${im.good}`);
          const subT = svgEl("text", { x: 30, y: y + 62, "font-size": 14.5, "font-weight": 700, fill: "var(--v-muted)" }, im.rule);
          g.append(box, badT, arrT, goodT, subT);
          gsap.set(goodT, { autoAlpha: 0 });
          rSvg.appendChild(g);
          return { g, box, badT, goodT, subT };
        });
        radarCard.appendChild(rSvg);

        // Right Column: Wrong Card + Right Card
        const pairCol = htmlEl("div", { class: "pbm0103-pair-col" });

        const wrongCard = htmlEl("div", { class: "pbm0103-sent-card is-wrong" });
        const wrongHead = htmlEl("div", { class: "pbm0103-sent-meta" }, [
          htmlEl("span", { class: "sp-v10-pill is-danger" }, "✕ JEBAKAN TIDAK BAKU"),
          htmlEl("span", { class: "pbm0103-sent-note" }, wrongNote),
        ]);
        const wrongSentEl = htmlEl("div", { class: "pbm0103-sent-text" });
        wrongCard.append(wrongHead, wrongSentEl);

        const rightCard = htmlEl("div", { class: "pbm0103-sent-card is-right" });
        const rightHead = htmlEl("div", { class: "pbm0103-sent-meta" }, [
          htmlEl("span", { class: "sp-v10-pill is-correct" }, "✓ KALIMAT BAKU EYD V"),
          htmlEl("span", { class: "pbm0103-sent-note" }, rightNote),
        ]);
        const rightSentEl = htmlEl("div", { class: "pbm0103-sent-text" });
        rightCard.append(rightHead, rightSentEl);

        gsap.set(rightCard, { autoAlpha: 0, y: 16 });
        pairCol.append(wrongCard, rightCard);
        pane.append(radarCard, pairCol);
        gsap.set(pane, { autoAlpha: 0 });
        shell.appendChild(pane);

        return { pane, radarRing, radarSweep, diffNodes, wrongCard, wrongSentEl, rightCard, rightSentEl, wrongHead, rightHead };
      }

      // --- Pane 1: sekedar/karir vs sekadar/karier ---
      const p1 = buildContrastPane(
        "pbm0103-contrast-1",
        "JEBAKAN 1 • VOKAL & DERET",
        [
          { bad: "sekedar", good: "sekadar", rule: "Dasar 'kadar' → pakai a" },
          { bad: "karir", good: "karier", rule: "Deret vokal i + e (ka-ri-er)" },
        ],
        null,
        null,
        "Terasa akrab di telinga, tapi menyalahi vokal asli",
        "Vokal a (kadar) + deret i-e (karier)"
      );

      masterTl.to(p1.pane, { autoAlpha: 1, duration: 0.3 }, bW1.start - 0.1);
      drawSvgStroke(masterTl, p1.radarRing, bW1.start, 0.55);
      masterTl.to(p1.radarSweep, { rotation: 360, transformOrigin: "148px 112px", duration: 2.2, repeat: 2, ease: "none" }, bW1.start + 0.2);

      const w1Spans = sentenceSpans(
        "Keputusan pindah divisi itu bukan sekedar ambisi pribadi melainkan strategi karir jangka panjang",
        1,
        "b3_wrong1"
      );
      const w1Items = w1Spans.map((ws) => ({
        text: ws.word,
        start: ws.start,
        end: ws.end,
        className: /sekedar|karir/i.test(ws.word) ? "pbm0103-inline-bad" : "",
        vocalMark: /sekedar|karir/i.test(ws.word),
      }));
      writeWordSequence(masterTl, p1.wrongSentEl, w1Items, { leadSec: -0.06 });

      const spErrSek = span("huruf e pada sekedar", 1, "b3_wrong1");
      svgPartSpotlight(masterTl, p1.diffNodes[0].g, [p1.diffNodes[1].g], spErrSek.start - 0.1, span("bunyi karir", 1, "b3_wrong1").start - 0.1, { tone: "danger" });
      const spErrKar = span("bunyi karir", 1, "b3_wrong1");
      svgPartSpotlight(masterTl, p1.diffNodes[1].g, [p1.diffNodes[0].g], spErrKar.start - 0.1, span("BUKAN bentuk baku", 1, "b3_wrong1").end, { tone: "danger" });

      // Reveal Right 1 (b3_right1)
      const tR1 = at("Kata dasarnya kadar", 1, -0.12, "b3_right1");
      masterTl.to(p1.rightCard, { autoAlpha: 1, y: 0, duration: 0.38, ease: "power3.out" }, tR1);
      const spFixSek = span("memakai huruf a menjadi sekadar", 1, "b3_right1");
      masterTl.to(p1.diffNodes[0].goodT, { autoAlpha: 1, duration: 0.3 }, spFixSek.start);
      masterTl.to(p1.diffNodes[0].box, { attr: { stroke: "var(--v-correct)" }, duration: 0.3 }, spFixSek.start);

      const spFixKar = span("karier memakai huruf i dan e", 1, "b3_right1");
      masterTl.to(p1.diffNodes[1].goodT, { autoAlpha: 1, duration: 0.3 }, spFixKar.start);
      masterTl.to(p1.diffNodes[1].box, { attr: { stroke: "var(--v-correct)" }, duration: 0.3 }, spFixKar.start);
      masterTl.to(p1.radarRing, { attr: { stroke: "var(--v-correct)" }, duration: 0.35 }, spFixKar.start);

      const r1Spans = sentenceSpans(
        "keputusan pindah divisi itu bukan sekadar ambisi pribadi melainkan strategi karier jangka panjang",
        1,
        "b3_right1"
      );
      const r1Items = r1Spans.map((ws, i) => ({
        text: i === 0 ? "Keputusan" : ws.word,
        start: ws.start,
        end: ws.end,
        className: /sekadar|karier/i.test(ws.word) ? "pbm0103-inline-good" : "",
        vocalMark: /sekadar|karier/i.test(ws.word),
      }));
      writeWordSequence(masterTl, p1.rightSentEl, r1Items, { leadSec: -0.06 });

      // Exit Pane 1 -> Enter Pane 2 (b3_wrong2)
      masterTl.to(p1.pane, { autoAlpha: 0, x: -20, duration: 0.3 }, bW2.start - 0.35);

      // --- Pane 2: nafas/ijin vs napas/izin ---
      const p2 = buildContrastPane(
        "pbm0103-contrast-2",
        "JEBAKAN 2 • KONSONAN SERAPAN",
        [
          { bad: "nafas", good: "napas", rule: "Serapan lama → pakai p bukan f" },
          { bad: "ijin", good: "izin", rule: "Serapan Arab → pakai z bukan j" },
        ],
        null,
        null,
        "Pengaruh bunyi Arab & Inggris menipu tulisan baku",
        "Serapan lama pakai p • serapan Arab pakai z"
      );

      masterTl.to(p2.pane, { autoAlpha: 1, duration: 0.32 }, bW2.start - 0.1);
      drawSvgStroke(masterTl, p2.radarRing, bW2.start, 0.55);
      masterTl.to(p2.radarSweep, { rotation: 360, transformOrigin: "148px 112px", duration: 2.2, repeat: 2, ease: "none" }, bW2.start + 0.2);

      const w2Spans = sentenceSpans(
        "Penyelam senior itu menahan nafas lebih lama setelah mengantongi ijin resmi dari panitia",
        1,
        "b3_wrong2"
      );
      const w2Items = w2Spans.map((ws) => ({
        text: ws.word,
        start: ws.start,
        end: ws.end,
        className: /nafas|ijin/i.test(ws.word) ? "pbm0103-inline-bad" : "",
        vocalMark: /nafas|ijin/i.test(ws.word),
      }));
      writeWordSequence(masterTl, p2.wrongSentEl, w2Items, { leadSec: -0.06 });

      const spErrNaf = span("nafas memakai ef", 1, "b3_wrong2");
      svgPartSpotlight(masterTl, p2.diffNodes[0].g, [p2.diffNodes[1].g], spErrNaf.start - 0.1, span("ijin memakai je", 1, "b3_wrong2").start - 0.1, { tone: "danger" });
      const spErrIjin = span("ijin memakai je", 1, "b3_wrong2");
      svgPartSpotlight(masterTl, p2.diffNodes[1].g, [p2.diffNodes[0].g], spErrIjin.start - 0.1, span("padahal SALAH", 1, "b3_wrong2").end, { tone: "danger" });

      // Reveal Right 2 (b3_right2)
      const tR2 = at("Serapan lama", 1, -0.12, "b3_right2");
      masterTl.to(p2.rightCard, { autoAlpha: 1, y: 0, duration: 0.38, ease: "power3.out" }, tR2);
      const spFixNap = span("menjadi napas", 1, "b3_right2");
      masterTl.to(p2.diffNodes[0].goodT, { autoAlpha: 1, duration: 0.3 }, spFixNap.start);
      masterTl.to(p2.diffNodes[0].box, { attr: { stroke: "var(--v-correct)" }, duration: 0.3 }, spFixNap.start);

      const spFixIz = span("huruf zet menjadi izin", 1, "b3_right2");
      masterTl.to(p2.diffNodes[1].goodT, { autoAlpha: 1, duration: 0.3 }, spFixIz.start);
      masterTl.to(p2.diffNodes[1].box, { attr: { stroke: "var(--v-correct)" }, duration: 0.3 }, spFixIz.start);
      masterTl.to(p2.radarRing, { attr: { stroke: "var(--v-correct)" }, duration: 0.35 }, spFixIz.start);

      const r2Spans = sentenceSpans(
        "penyelam senior itu menahan napas lebih lama setelah mengantongi izin resmi dari panitia",
        1,
        "b3_right2"
      );
      const r2Items = r2Spans.map((ws, i) => ({
        text: i === 0 ? "Penyelam" : ws.word,
        start: ws.start,
        end: ws.end,
        className: /napas|izin/i.test(ws.word) ? "pbm0103-inline-good" : "",
        vocalMark: /napas|izin/i.test(ws.word),
      }));
      writeWordSequence(masterTl, p2.rightSentEl, r2Items, { leadSec: -0.06 });

      // --- Pane 3: 3-Step Quick Check (b3_end: 309.43..316.47s) ---
      masterTl.to(p2.pane, { autoAlpha: 0, x: -20, duration: 0.28 }, bEnd3.start - 0.3);

      const trikPane = htmlEl("div", { id: "pbm0103-trik-pane", class: "pbm0103-trik-pane" });
      gsap.set(trikPane, { autoAlpha: 0 });
      shell.appendChild(trikPane);

      function makeTrikCard(num, title, desc, iconFn) {
        const card = htmlEl("div", { class: "v10-card pbm0103-trik-card" });
        const s = svgEl("svg", { viewBox: "0 0 112 112", class: "pbm0103-trik-svg", "aria-hidden": "true" });
        const ring = svgEl("circle", { cx: 56, cy: 56, r: 46, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 });
        s.appendChild(ring);
        const iconPath = iconFn(s);
        const pill = htmlEl("span", { class: "sp-v10-pill" }, num);
        const h = htmlEl("div", { class: "pbm0103-trik-title" }, title);
        const d = htmlEl("div", { class: "pbm0103-trik-desc" }, desc);
        card.append(s, pill, h, d);
        gsap.set(card, { autoAlpha: 0, scale: 0.96 });
        trikPane.appendChild(card);
        return { card, ring, iconPath, h, d };
      }

      const tc1 = makeTrikCard("LANGKAH 1", "Deteksi Kata Serapan", "Tandai kata asing atau serapan yang terasa meragukan.", (s) => {
        const p = svgEl("path", { d: "M48 34 A16 16 0 1 0 48.1 34 Z M60 60 L78 78", fill: "none", stroke: "var(--v-accent)", "stroke-width": 4.5, "stroke-linecap": "round" });
        s.appendChild(p);
        return p;
      });
      const tc2 = makeTrikCard("LANGKAH 2", "Lacak Huruf Pembeda", "Cek akhiran -sis, f/v/p, vokal i/e/a, atau konsonan z/s/ks.", (s) => {
        const p = svgEl("path", { d: "M34 56 H78 M56 34 V78", fill: "none", stroke: "var(--v-accent)", "stroke-width": 4.5, "stroke-linecap": "round" });
        s.appendChild(p);
        return p;
      });
      const tc3 = makeTrikCard("LANGKAH 3", "Kunci Kelas Polanya", "Cocokkan dengan 4 kelas EYD V sebelum memilih opsi.", (s) => {
        const p = svgEl("path", { d: "M34 58 L49 72 L78 40", fill: "none", stroke: "var(--v-correct)", "stroke-width": 5, "stroke-linecap": "round", "stroke-linejoin": "round" });
        s.appendChild(p);
        return p;
      });

      masterTl.to(trikPane, { autoAlpha: 1, duration: 0.25 }, bEnd3.start - 0.08);
      const tT1 = at("Jadi setiap bertemu", 1, -0.1, "b3_end");
      masterTl.to(tc1.card, { autoAlpha: 1, scale: 1, duration: 0.34, ease: "power3.out" }, tT1);
      drawSvgStroke(masterTl, tc1.iconPath, tT1 + 0.05, 0.45);
      writeText(masterTl, tc1.d, tT1 + 0.1, { duration: 1.0 });

      const tT2 = at("langsung lacak", 1, -0.1, "b3_end");
      masterTl.to(tc2.card, { autoAlpha: 1, scale: 1, duration: 0.34, ease: "power3.out" }, tT2);
      drawSvgStroke(masterTl, tc2.iconPath, tT2 + 0.05, 0.45);
      writeText(masterTl, tc2.d, tT2 + 0.1, { duration: 1.0 });

      const tT3 = at("kelas polanya", 1, -0.1, "b3_end");
      masterTl.to(tc3.card, { autoAlpha: 1, scale: 1, duration: 0.34, ease: "power3.out" }, tT3);
      drawSvgStroke(masterTl, tc3.iconPath, tT3 + 0.05, 0.45);
      writeText(masterTl, tc3.d, tT3 + 0.1, { duration: 1.0 });
      setCardTone(tc3.card, "correct", span("sebelum memilih jawaban", 1, "b3_end").start);
    })();

    // =========================================================================
    // STINGER 3 -> BABAK 4 (316.65s .. 319.12s)
    // =========================================================================
    makeStinger("pbm0103-stinger-3", "BABAK 4 • KUIS & JANGKAR", "Uji Ketelitian 3 Kata Baru", 316.65, 319.12);

    // =========================================================================
    // STAGE 05: KUIS INTERAKTIF (b4_premise .. b4_reveal: 319.37..369.14s)
    // =========================================================================
    const bPrem = blk("b4_premise");
    const bCue = blk("b4_cue");
    const bRev = blk("b4_reveal");
    const bAnc = blk("b4_anchor");

    const quizStage = makeStage("pbm0103-stage-05-quiz", bPrem.start - 0.2, bAnc.start - 0.35);

    // Left Custom SVG Checklist Panel (#10, x: 48..452)
    const leftPanel = htmlEl("div", { class: "v10-card sp-v10-quiz-left" });
    const qSvg = svgEl("svg", { viewBox: "0 0 384 464", "aria-hidden": "true" });
    qSvg.appendChild(
      svgEl("rect", {
        x: 16,
        y: 14,
        width: 214,
        height: 36,
        rx: 18,
        fill: "var(--v-accent-soft)",
        stroke: "var(--v-accent)",
        "stroke-width": 1.6,
      })
    );
    qSvg.appendChild(
      svgEl(
        "text",
        {
          x: 123,
          y: 38,
          "text-anchor": "middle",
          "font-size": 16,
          "font-weight": 800,
          fill: "var(--v-accent)",
        },
        "3 TITIK UJI EYD V"
      )
    );

    function makeQuizRow(y, title, sub, answerText, iconBuilder) {
      const g = svgEl("g", {});
      const lip = svgEl("rect", { x: 16, y: y + 4, width: 352, height: 112, rx: 18, fill: "var(--v-border)", opacity: "0.35" });
      const box = svgEl("rect", { x: 16, y, width: 352, height: 112, rx: 18, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2.2 });
      const iconBg = svgEl("circle", { cx: 64, cy: y + 56, r: 30, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 2.6 });
      const iconNode = iconBuilder(64, y + 56);
      const t1 = svgEl("text", { x: 110, y: y + 44, "font-size": 19, "font-weight": 800, fill: "var(--v-ink)" }, title);
      const t2 = svgEl("text", { x: 110, y: y + 72, "font-size": 16, "font-weight": 700, fill: "var(--v-muted)" }, sub);
      const tAns = svgEl("text", { x: 110, y: y + 98, "font-size": 15.5, "font-weight": 900, fill: "var(--v-correct)" }, answerText);
      gsap.set(tAns, { autoAlpha: 0 });
      g.append(lip, box, iconBg, iconNode, t1, t2, tAns);
      gsap.set(g, { autoAlpha: 0, y: 12 });
      qSvg.appendChild(g);
      return { g, box, iconBg, t1, t2, tAns };
    }

    const qRow1 = makeQuizRow(68, "1. diagnosa / diagnosis", "Kelas 1: Akhiran -sis", "✓ diagnosis (-sis utuh)", (cx, cy) => {
      const ig = svgEl("g", {});
      ig.append(
        svgEl("rect", { x: cx - 13, y: cy - 13, width: 26, height: 26, rx: 6, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.4 }),
        svgEl("path", { d: `M${cx} ${cy - 7} V${cy + 7} M${cx - 7} ${cy} H${cx + 7}`, fill: "none", stroke: "var(--v-accent)", "stroke-width": 3, "stroke-linecap": "round" })
      );
      return ig;
    });
    const qRow2 = makeQuizRow(200, "2. nasehat / nasihat", "Kelas 3: Vokal i vs e", "✓ nasihat (vokal i asli)", (cx, cy) => {
      const ig = svgEl("g", {});
      ig.append(
        svgEl("path", { d: `M${cx - 14} ${cy - 10} H${cx + 14} V${cy + 6} H${cx + 2} L${cx - 6} ${cy + 14} V${cy + 6} H${cx - 14} Z`, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.4, "stroke-linejoin": "round" })
      );
      return ig;
    });
    const qRow3 = makeQuizRow(332, "3. apotik / apotek", "Serapan: apotheek", "✓ apotek (vokal e baku)", (cx, cy) => {
      const ig = svgEl("g", {});
      ig.append(
        svgEl("rect", { x: cx - 15, y: cy - 8, width: 30, height: 16, rx: 8, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.4 }),
        svgEl("line", { x1: cx, y1: cy - 8, x2: cx, y2: cy + 8, stroke: "var(--v-accent)", "stroke-width": 2.4 })
      );
      return ig;
    });

    leftPanel.appendChild(qSvg);
    quizStage.appendChild(leftPanel);

    // Wire native #quiz-overlay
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
    const optA = document.getElementById("quiz-opt-a");
    const optB = document.getElementById("quiz-opt-b");
    const optStA = document.getElementById("quiz-opt-a-status");
    const optStB = document.getElementById("quiz-opt-b-status");

    ["c", "d", "e"].forEach((k) => {
      const el = document.getElementById(`quiz-opt-${k}`);
      if (el) el.hidden = true;
    });

    if (quizOverlay) quizOverlay.dataset.variant = "2opt";
    if (quizPremiseRow) quizPremiseRow.hidden = false;
    if (quizPhaseBadge) quizPhaseBadge.textContent = "KUIS KILAT • UJI 3 KATA BARU";
    if (quizFactEl) quizFactEl.textContent = "Cek 3 titik: diagnosa/diagnosis, nasehat/nasihat, apotik/apotek";
    if (quizConcEl) quizConcEl.textContent = "Tentukan kalimat yang 100% baku sesuai EYD V";

    if (quizQuestionBox) {
      quizQuestionBox.innerHTML =
        'Manakah kalimat yang seluruh kata bakunya <span id="quiz-keyword-mark" class="quiz-keyword-mark">tepat sesuai EYD V</span>?';
    }
    const quizKwMark = document.getElementById("quiz-keyword-mark");

    const optAText = optA?.querySelector(".quiz-opt-text");
    const optBText = optB?.querySelector(".quiz-opt-text");
    if (optAText) {
      optAText.innerHTML =
        'Dokter menulis <span id="pbm0103-qa1" class="sp-ink-word">diagnosa</span> pasien lalu memberi <span id="pbm0103-qa2" class="sp-ink-word">nasehat</span> agar membeli obat di <span id="pbm0103-qa3" class="sp-ink-word">apotik</span>.';
    }
    if (optBText) {
      optBText.innerHTML =
        'Dokter menulis <span id="pbm0103-qb1" class="sp-ink-word">diagnosis</span> pasien lalu memberi <span id="pbm0103-qb2" class="sp-ink-word">nasihat</span> agar membeli obat di <span id="pbm0103-qb3" class="sp-ink-word">apotek</span>.';
    }

    const correctOpt = "B";
    const tOverlayIn = bPrem.start;
    const tQuestionIn = at("Manakah kalimat", 1, -0.14, "b4_premise");
    const tOptAIn = at("Opsi A", 1, -0.14, "b4_premise");
    const tOptBIn = at("Opsi B", 1, -0.14, "b4_premise");
    const tWaitIn = at("Jeda sejenak", 1, -0.12, "b4_cue");
    const countdownStart = qp.start;
    const answerStart = qp.answer_start;
    const quizEnd = bAnc.start - 0.35;

    const ringCirc = 2 * Math.PI * 26;
    if (quizRingProg) gsap.set(quizRingProg, { strokeDasharray: ringCirc, strokeDashoffset: 0 });
    if (quizOverlay) gsap.set(quizOverlay, { opacity: 0 });
    if (quizPremiseRow) gsap.set(quizPremiseRow, { opacity: 0, y: 10 });
    if (quizQuestionBox) gsap.set(quizQuestionBox, { opacity: 0, y: 10 });
    if (optA) gsap.set(optA, { opacity: 0, x: -20 });
    if (optB) gsap.set(optB, { opacity: 0, x: 20 });
    if (quizWaitBar) gsap.set(quizWaitBar, { opacity: 0 });
    if (quizAnswerBanner) gsap.set(quizAnswerBanner, { opacity: 0, y: 8 });
    if (quizKwMark) gsap.set(quizKwMark, { "--mark-progress": 0 });

    if (optA) {
      optA.hidden = false;
      optA.onclick = () => {
        if (
          ctx.state.interactiveQuizEnabled &&
          !ctx.state.quizAnswered &&
          ctx.state.currentTime >= tOptAIn &&
          ctx.state.currentTime < answerStart
        ) {
          optA.classList.remove("is-shaking");
          void optA.offsetWidth;
          optA.classList.add("is-shaking");
          ctx.selectQuizOption("A");
        }
      };
    }
    if (optB) {
      optB.hidden = false;
      optB.onclick = () => {
        if (
          ctx.state.interactiveQuizEnabled &&
          !ctx.state.quizAnswered &&
          ctx.state.currentTime >= tOptAIn &&
          ctx.state.currentTime < answerStart
        ) {
          ctx.selectQuizOption("B");
        }
      };
    }
    if (quizSkipBtn) quizSkipBtn.onclick = () => ctx.skipQuiz();

    // Quiz timeline choreography
    if (quizOverlay) masterTl.to(quizOverlay, { opacity: 1, duration: 0.3 }, tOverlayIn);
    if (quizPremiseRow) masterTl.to(quizPremiseRow, { opacity: 1, y: 0, duration: 0.35 }, tOverlayIn + 0.08);
    masterTl.to([qRow1.g, qRow2.g, qRow3.g], { autoAlpha: 1, y: 0, duration: 0.35, stagger: 0.22 }, tOverlayIn + 0.15);

    if (quizQuestionBox) masterTl.to(quizQuestionBox, { opacity: 1, y: 0, duration: 0.35 }, tQuestionIn);
    if (quizKwMark) {
      const spKw = span("seluruh katanya baku", 1, "b4_premise");
      masterTl.to(quizKwMark, { "--mark-progress": 1, duration: Math.max(0.45, spKw.end - spKw.start), ease: "power2.out" }, spKw.start);
    }

    if (optA) masterTl.to(optA, { opacity: 1, x: 0, duration: 0.38, ease: "power3.out" }, tOptAIn);
    const qa1 = document.getElementById("pbm0103-qa1");
    const qa2 = document.getElementById("pbm0103-qa2");
    const qa3 = document.getElementById("pbm0103-qa3");
    if (qa1) vocalHighlight(masterTl, qa1, span("diagnosa", 1, "b4_premise").start, span("diagnosa", 1, "b4_premise").end, { tone: "danger", fadeAfter: true });
    if (qa2) vocalHighlight(masterTl, qa2, span("nasehat", 1, "b4_premise").start, span("nasehat", 1, "b4_premise").end, { tone: "danger", fadeAfter: true });
    if (qa3) vocalHighlight(masterTl, qa3, span("apotik", 1, "b4_premise").start, span("apotik", 1, "b4_premise").end, { tone: "danger", fadeAfter: true });

    if (optB) masterTl.to(optB, { opacity: 1, x: 0, duration: 0.38, ease: "power3.out" }, tOptBIn);
    const qb1 = document.getElementById("pbm0103-qb1");
    const qb2 = document.getElementById("pbm0103-qb2");
    const qb3 = document.getElementById("pbm0103-qb3");
    if (qb1) vocalHighlight(masterTl, qb1, span("diagnosis", 1, "b4_premise").start, span("diagnosis", 1, "b4_premise").end, { tone: "correct", fadeAfter: true });
    if (qb2) vocalHighlight(masterTl, qb2, span("nasihat", 1, "b4_premise").start, span("nasihat", 1, "b4_premise").end, { tone: "correct", fadeAfter: true });
    if (qb3) vocalHighlight(masterTl, qb3, span("apotek", 1, "b4_premise").start, span("apotek", 1, "b4_premise").end, { tone: "correct", fadeAfter: true });

    // Cue & Countdown
    const tCueStart = at("Perhatikan tiap huruf pembedanya", 1, -0.1, "b4_cue");
    masterTl.to([qRow1.box, qRow2.box, qRow3.box], { attr: { stroke: "var(--v-accent)" }, duration: 0.3, stagger: 0.25 }, tCueStart);
    if (quizWaitBar) masterTl.to(quizWaitBar, { opacity: 1, duration: 0.3 }, tWaitIn);
    if (quizRingProg) {
      masterTl.to(quizRingProg, { strokeDashoffset: ringCirc, duration: Math.max(0.5, qp.end - countdownStart), ease: "none" }, countdownStart);
    }

    // Reveal (b4_reveal)
    if (quizWaitBar) masterTl.to(quizWaitBar, { opacity: 0, duration: 0.22 }, answerStart - 0.05);
    if (quizAnswerBanner) masterTl.to(quizAnswerBanner, { opacity: 1, y: 0, duration: 0.35, ease: "power3.out" }, answerStart);

    const spRevDiag = span("diagnosis", 1, "b4_reveal");
    svgPartSpotlight(masterTl, qRow1.g, [qRow2.g, qRow3.g], spRevDiag.start - 0.1, span("nasihat", 1, "b4_reveal").start - 0.15, { tone: "correct" });
    masterTl.to(qRow1.tAns, { autoAlpha: 1, duration: 0.3 }, spRevDiag.start);
    masterTl.to(qRow1.box, { attr: { stroke: "var(--v-correct)" }, duration: 0.3 }, spRevDiag.start);
    if (qb1) vocalHighlight(masterTl, qb1, spRevDiag.start, span("akhiran sis bukan sa", 1, "b4_reveal").end, { tone: "correct", fadeAfter: false });

    const spRevNas = span("nasihat", 1, "b4_reveal");
    svgPartSpotlight(masterTl, qRow2.g, [qRow1.g, qRow3.g], spRevNas.start - 0.1, span("apotek", 1, "b4_reveal").start - 0.15, { tone: "correct" });
    masterTl.to(qRow2.tAns, { autoAlpha: 1, duration: 0.3 }, spRevNas.start);
    masterTl.to(qRow2.box, { attr: { stroke: "var(--v-correct)" }, duration: 0.3 }, spRevNas.start);
    if (qb2) vocalHighlight(masterTl, qb2, spRevNas.start, span("huruf i bukan e", 1, "b4_reveal").end, { tone: "correct", fadeAfter: false });

    const spRevApo = span("apotek", 1, "b4_reveal");
    svgPartSpotlight(masterTl, qRow3.g, [qRow1.g, qRow2.g], spRevApo.start - 0.1, span("bahasa Belanda apotheek", 1, "b4_reveal").end + 0.4, { tone: "correct" });
    masterTl.to(qRow3.tAns, { autoAlpha: 1, duration: 0.3 }, spRevApo.start);
    masterTl.to(qRow3.box, { attr: { stroke: "var(--v-correct)" }, duration: 0.3 }, spRevApo.start);
    if (qb3) vocalHighlight(masterTl, qb3, spRevApo.start, span("huruf e bukan i", 1, "b4_reveal").end, { tone: "correct", fadeAfter: false });

    if (quizOverlay) masterTl.to(quizOverlay, { opacity: 0, duration: 0.28 }, quizEnd);

    // =========================================================================
    // STAGE 06: JANGKAR MEMORI & REPLAY (b4_anchor .. totalEnd)
    // =========================================================================
    const ancStage = makeStage("pbm0103-stage-06-anchor", bAnc.start - 0.2, null);
    const ancHead = htmlEl("div", { class: "sp-v10-head" });
    const ancTitle = htmlEl("h2", { class: "sp-v10-title" }, "Jangkar Memori EYD V");
    const ancBadge = htmlEl("span", { class: "sp-v10-pill is-correct" }, "RUMUS KUNCI UTBK");
    ancHead.append(ancTitle, ancBadge);
    ancStage.appendChild(ancHead);

    writeText(masterTl, ancTitle, at("Ingat rumus kuncinya", 1, -0.1, "b4_anchor"), { duration: 0.9 });

    const ancWrap = htmlEl("div", { class: "sp-v10-anchor-wrap" });

    // Custom Memory Anchor Emblem SVG (#11)
    const ancArt = htmlEl("div", { class: "v10-card sp-v10-anchor-art" });
    const embSvg = svgEl("svg", { viewBox: "0 0 320 320", "aria-hidden": "true" });
    const embOuter = svgEl("circle", { cx: 160, cy: 160, r: 126, fill: "var(--v-surface-alt)", stroke: "var(--v-accent)", "stroke-width": 2.5, "stroke-dasharray": "8 6" });
    const embShield = svgEl("path", {
      d: "M160 54 L236 86 V154 C236 206 202 246 160 266 C118 246 84 206 84 154 V86 Z",
      fill: "var(--v-accent-soft)",
      stroke: "var(--v-accent)",
      "stroke-width": 3.5,
      "stroke-linejoin": "round",
    });
    const embCheck = svgEl("path", {
      d: "M126 162 L150 186 L198 132",
      fill: "none",
      stroke: "var(--v-correct)",
      "stroke-width": 8,
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
    });
    const embTag = svgEl("text", { x: 160, y: 212, "text-anchor": "middle", "font-size": 15.5, "font-weight": 900, fill: "var(--v-ink)" }, "EYD V LOCKED");
    embSvg.append(embOuter, embShield, embCheck, embTag);
    ancArt.appendChild(embSvg);

    const ancRules = htmlEl("div", { class: "sp-v10-anchor-rules" });
    function makeAncRule(num, title, desc) {
      const r = htmlEl("div", { class: "v10-card sp-v10-anchor-rule" });
      const pill = htmlEl("span", { class: "sp-v10-pill is-correct" }, num);
      const t = htmlEl("div", { style: "font-size:21px;font-weight:800;color:var(--v-ink);" }, title);
      const d = htmlEl("div", { style: "font-size:16.5px;font-weight:600;color:var(--v-muted);" }, desc);
      r.append(pill, t, d);
      gsap.set(r, { autoAlpha: 0, x: 18 });
      ancRules.appendChild(r);
      return { r, pill, t, d };
    }

    const ar1 = makeAncRule("01", "Pertahankan akhiran -sis", "analisis, hipotesis, diagnosis — bukan -sa.");
    const ar2 = makeAncRule("02", "Ubah f ke v sebelum -itas", "aktivitas, produktivitas; serapan lama tetap p (napas).");
    const ar3 = makeAncRule("03", "Kunci vokal asli kata sumber", "risiko (i), sekadar (a), karier (ie), nasihat (i), apotek (e).");

    const replayBtn = htmlEl("button", { id: "end-replay-btn", class: "sp-v10-replay-btn", type: "button" }, "↻ Putar Ulang Episode");
    replayBtn.onclick = () => ctx.replay();
    gsap.set(replayBtn, { autoAlpha: 0, y: 10 });
    ancRules.appendChild(replayBtn);

    ancWrap.append(ancArt, ancRules);
    ancStage.appendChild(ancWrap);

    drawSvgStroke(masterTl, embShield, bAnc.start, 0.7);
    drawSvgStroke(masterTl, embCheck, bAnc.start + 0.45, 0.5);
    masterTl.to(embOuter, { rotation: 18, transformOrigin: "160px 160px", duration: 2.2, repeat: 3, yoyo: true, ease: "sine.inOut" }, bAnc.start + 0.5);

    const spA1 = span("pertahankan sis", 1, "b4_anchor");
    masterTl.to(ar1.r, { autoAlpha: 1, x: 0, duration: 0.34, ease: "power3.out" }, spA1.start - 0.12);
    writeText(masterTl, ar1.t, spA1.start - 0.08, { duration: 0.7 });
    setCardTone(ar1.r, "correct", spA1.start);

    const spA2 = span("ubah ef ke vee sebelum itas", 1, "b4_anchor");
    masterTl.to(ar2.r, { autoAlpha: 1, x: 0, duration: 0.34, ease: "power3.out" }, spA2.start - 0.12);
    writeText(masterTl, ar2.t, spA2.start - 0.08, { duration: 0.85 });
    setCardTone(ar2.r, "correct", spA2.start);

    const spA3 = span("kunci vokal asli kata sumbernya", 1, "b4_anchor");
    masterTl.to(ar3.r, { autoAlpha: 1, x: 0, duration: 0.34, ease: "power3.out" }, spA3.start - 0.12);
    writeText(masterTl, ar3.t, spA3.start - 0.08, { duration: 0.9 });
    setCardTone(ar3.r, "correct", spA3.start);

    masterTl.to(replayBtn, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power3.out" }, Math.min(bAnc.end - 0.55, spA3.end + 0.1));

    // =========================================================================
    // INTERACTIVE TICK & QUIZ STATE HOOKS
    // =========================================================================
    function onTick(t) {
      const sel = ctx.state.selectedQuizOption;
      const interactive = ctx.state.interactiveQuizEnabled;
      const answered = ctx.state.quizAnswered;
      const revealed = t >= answerStart - 0.04;
      const optionsActive = t >= tOptAIn - 0.05 && t < answerStart - 0.04 && interactive && !answered;

      if (quizOverlay) {
        quizOverlay.classList.toggle("is-active", t >= tOverlayIn - 0.1 && t < quizEnd);
      }
      if (optA) optA.classList.toggle("is-interactive", optionsActive);
      if (optB) optB.classList.toggle("is-interactive", optionsActive);
      if (quizWaitBar) quizWaitBar.classList.toggle("is-interactive", optionsActive);

      if (quizRingNum && t >= tWaitIn && t <= qp.end + 0.1) {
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
        [
          { key: "A", el: optA, st: optStA },
          { key: "B", el: optB, st: optStB },
        ].forEach(({ key, el, st }) => {
          const isSel = sel === key;
          el?.classList.toggle("is-selected", isSel && !answered);
          el?.classList.toggle("is-correct", answered && isSel && key === correctOpt);
          el?.classList.toggle("is-wrong", answered && isSel && key !== correctOpt);
          el?.classList.remove("is-eliminated");
          if (st) {
            st.className =
              "quiz-opt-status" +
              (answered && isSel ? (key === correctOpt ? " is-correct" : " is-danger") : isSel ? " is-accent" : "");
            st.textContent = answered && isSel ? (key === correctOpt ? "✓ Tepat!" : "✕ Salah") : isSel ? "● Pilihanmu" : "";
          }
        });
      } else {
        [
          { key: "A", el: optA, st: optStA },
          { key: "B", el: optB, st: optStB },
        ].forEach(({ key, el, st }) => {
          const isCorr = key === correctOpt;
          const isSelWrong = sel === key && !isCorr;
          el?.classList.remove("is-selected");
          el?.classList.toggle("is-correct", isCorr);
          el?.classList.toggle("is-wrong", isSelWrong);
          el?.classList.toggle("is-eliminated", !isCorr);
          if (st) {
            if (isCorr) {
              st.className = "quiz-opt-status is-correct";
              st.textContent = sel === correctOpt ? "✓ Pilihanmu Tepat!" : "✓ Kunci";
            } else {
              st.className = "quiz-opt-status is-danger";
              st.textContent = isSelWrong ? "✕ Kurang Tepat" : "✕ Eliminasi";
            }
          }
        });

        if (quizAnswerBanner && quizAnsTitle && quizAnsSub) {
          const isWrongSel = Boolean(sel && sel !== correctOpt);
          quizAnswerBanner.classList.toggle("is-wrong-pick", isWrongSel);
          quizAnsTitle.textContent =
            sel === correctOpt
              ? "✓ Tepat Sekali! — Kunci Opsi B"
              : isWrongSel
              ? "✕ Kurang Tepat — Jawabannya Opsi B"
              : "Kunci: Opsi B";
          quizAnsSub.textContent =
            "diagnosis (-sis utuh) • nasihat (vokal i asli) • apotek (serapan apotheek → e)";
        }
      }

      replayBtn.style.pointerEvents = t >= bAnc.start ? "auto" : "none";
    }

    return {
      onTick,
      onQuizSelect() {
        onTick(ctx.state.currentTime);
      },
      onReset() {
        [optA, optB].forEach((el) => el?.classList.remove("is-shaking"));
        onTick(ctx.state.currentTime);
      },
      autoFit() {},
    };
  }

  window.SkolAceCustomLessons["pbm-01-03"] = { build };
})();
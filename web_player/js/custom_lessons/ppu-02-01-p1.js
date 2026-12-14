/**
 * SkolAce V10 Tactile Editorial Craft Choreography: ppu-02-01-p1
 * "Afiksasi (Bag. 1: Peluluhan K-P-T-S & Pembeda Akhiran -kan vs -i)"
 *
 * - Preserves 100% of writing_kit.js ink-reveal (.sp-ink-nib) & createSyncClock / atWord() sync.
 * - 100% locked to timeline.json (0.90x pacing + expanded silences) — 0 hardcoded timestamps.
 * - Zero hardcoded hex colors — all surfaces/strokes use var(--v-*) & color-mix(in srgb, ...).
 * - Symmetric 2x2 Editorial Affix Map (zero hub/tangled cables, 0px layout shift).
 * - Duotone layered SVG props, tactile 3D cards/tiles, >=16px virtual-stage typography.
 */

(function () {
  "use strict";

  window.SkolAceCustomLessons = window.SkolAceCustomLessons || {};

  function build(masterTl, timeline, ctx, sceneData) {
    const WK = window.SkolAceWritingKit;
    const MK = window.SkolAceMotionKit;
    if (!WK || !MK) {
      throw new Error("SkolAceWritingKit atau SkolAceMotionKit belum dimuat.");
    }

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

    const at = (phrase, occ = 1, lead = -0.18, blockId = null) =>
      clock.atWord(phrase, occ, lead, blockId ? { blockId } : {});
    const span = (phrase, occ = 1, blockId = null) =>
      clock.wordSpan(phrase, occ, blockId ? { blockId } : {});
    const sentenceSpans = (phrase, occ = 1, blockId = null) =>
      typeof clock.phraseWordSpans === "function"
        ? clock.phraseWordSpans(phrase, occ, blockId ? { blockId } : {})
        : phrase.split(/\s+/).map((w) => span(w, 1, blockId));
    const blk = (blockId) => clock.blockSpan(blockId);

    const qp = timeline.quiz_pause || { start: 300.0, end: 304.5, answer_start: 304.5, duration_sec: 4.5 };
    const totalEnd = ctx.totalDuration || timeline.duration_sec + 2.0;

    // Helper: create a stage layer inside #active-zone with clean enter/exit
    function makeStage(id, enterAt, exitAt) {
      const layer = htmlEl("div", { id, class: "sp-v10-stage" });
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

    // Helper: Chapter Stinger overlay inside #active-zone
    function makeStinger(id, modulLabel, titleText, startAt, endAt) {
      const wrap = htmlEl("div", { id, class: "sp-v10-stinger" });
      const card = htmlEl("div", { class: "v10-card sp-v10-stinger-card" });
      const badge = htmlEl("div", { class: "sp-v10-pill" }, modulLabel);
      const lineSvg = svgEl("svg", { viewBox: "0 0 380 14", width: "380", height: "14", "aria-hidden": "true" });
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
      const h2 = htmlEl("div", { class: "sp-v10-title", style: "text-align:center;font-size:32px;" }, titleText);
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
      writeText(masterTl, h2, startAt + 0.14, { duration: 0.72 });
      masterTl.to(fill, { scaleX: 1, duration: holdDur, ease: "none" }, startAt + 0.22);
      const dotReps = Math.max(1, Math.floor(holdDur / 0.55) - 1);
      masterTl.to(
        dots,
        { opacity: 1, scale: 1.25, duration: 0.32, stagger: 0.12, repeat: dotReps, yoyo: true, ease: "sine.inOut" },
        startAt + 0.26
      );
      masterTl.to(wrap, { autoAlpha: 0, scale: 1.03, duration: 0.26, ease: "power2.in" }, endAt);
    }

    // Reusable helper: Tactile 2-layer SVG Padlock
    function buildPadlockSvg(x, y, scale = 1) {
      const g = svgEl("g", {
        "data-part": "padlock-2layer",
        transform: `translate(${x}, ${y}) scale(${scale})`,
      });
      const shackle = svgEl("path", {
        d: "M10 18 V11 A8 8 0 0 1 26 11 V18",
        fill: "none",
        stroke: "var(--v-correct)",
        "stroke-width": 4,
        "stroke-linecap": "round",
      });
      const bodyShadow = svgEl("rect", {
        x: 4,
        y: 17,
        width: 28,
        height: 22,
        rx: 6,
        fill: "var(--v-correct)",
        opacity: "0.22",
      });
      const body = svgEl("rect", {
        x: 4,
        y: 15,
        width: 28,
        height: 21,
        rx: 6,
        fill: "var(--v-correct-bg)",
        stroke: "var(--v-correct)",
        "stroke-width": 2.8,
      });
      const sheen = svgEl("rect", {
        x: 7,
        y: 18,
        width: 22,
        height: 5,
        rx: 2.5,
        fill: "var(--v-surface)",
        opacity: "0.55",
      });
      const keyhole = svgEl("circle", { cx: 18, cy: 24.5, r: 2.7, fill: "var(--v-correct)" });
      const keyslot = svgEl("rect", { x: 16.8, y: 26, width: 2.4, height: 5.5, rx: 1.2, fill: "var(--v-correct)" });
      g.append(bodyShadow, shackle, body, sheen, keyhole, keyslot);
      return { g, shackle, body };
    }

    // Reusable helper: Duotone Faceted 2-Tone Shield
    function buildFacetedShieldSvg(x, y, w, h, labelText = "per-") {
      const g = svgEl("g", { "data-part": "faceted-shield" });
      const cx = x + w / 2;
      const midY = y + h * 0.56;
      const botY = y + h;
      const outerPath = `M${cx} ${y} L${x + w} ${y + 9} V${midY} C${x + w} ${y + h * 0.82} ${cx} ${botY} ${cx} ${botY} C${cx} ${botY} ${x} ${y + h * 0.82} ${x} ${midY} V${y + 9} Z`;
      const rightFacet = `M${cx} ${y} L${x + w} ${y + 9} V${midY} C${x + w} ${y + h * 0.82} ${cx} ${botY} ${cx} ${botY} Z`;
      const base = svgEl("path", {
        d: outerPath,
        fill: "var(--v-correct-bg)",
        stroke: "var(--v-correct)",
        "stroke-width": 3,
        "stroke-linejoin": "round",
      });
      const facet = svgEl("path", {
        d: rightFacet,
        fill: "var(--v-correct)",
        "fill-opacity": "0.16",
      });
      const gloss = svgEl("path", {
        d: `M${x + 6} ${y + 13} L${cx - 3} ${y + 7} L${cx - 3} ${midY} L${x + 6} ${y + h * 0.42} Z`,
        fill: "var(--v-surface)",
        opacity: "0.45",
      });
      g.append(base, facet, gloss);
      if (labelText) {
        g.appendChild(
          svgEl(
            "text",
            {
              x: cx,
              y: y + h * 0.58,
              "text-anchor": "middle",
              "font-size": 20,
              "font-weight": 800,
              fill: "var(--v-correct)",
            },
            labelText
          )
        );
      }
      return { g, base };
    }

    // Persistent Top-Left Stage Badge (Top Safe Zone y: 14..58)
    const topBadge = svgEl("g", { id: "top-badge" });
    topBadge.appendChild(
      svgEl("rect", {
        x: 44,
        y: 14,
        width: 266,
        height: 42,
        rx: 21,
        fill: "var(--v-surface)",
        stroke: "var(--v-border)",
        "stroke-width": 1.5,
      })
    );
    topBadge.appendChild(svgEl("circle", { cx: 66, cy: 35, r: 5.5, fill: "var(--v-accent)" }));
    topBadge.appendChild(
      svgEl(
        "text",
        {
          x: 82,
          y: 41,
          "font-size": 17.5,
          "font-weight": 800,
          fill: "var(--v-ink)",
        },
        "PPU • Afiksasi Bag. 1"
      )
    );
    gsap.set(topBadge, { autoAlpha: 0 });
    svg.appendChild(topBadge);
    masterTl.to(topBadge, { autoAlpha: 1, duration: 0.3 }, 0.04);

    // =========================================================================
    // STAGE 01: HOOK — KONTRAS 3 KATA JEBAKAN (b1_hook)
    // Proportional Tactile Cards (~368px), Particle Dissolve / 2-Layer Padlock / Faceted Shield
    // =========================================================================
    (function buildStage01Hook() {
      const bSub1 = blk("b1_sub1");
      const stg = makeStage("v10-stage-01-hook", 0, bSub1.start - 0.35);

      const head = htmlEl("div", { class: "sp-v10-head" });
      const titleEl = htmlEl("h2", { class: "sp-v10-title" }, "Mengapa P Luluh, Utuh, atau Tetap?");
      const badgeEl = htmlEl("span", { class: "sp-v10-pill" }, "BABAK 1 • TEKA-TEKI AFIKSASI");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);
      writeText(masterTl, titleEl, at("Mengapa kata pesona", 1, -0.12, "b1_hook"), { duration: 1.0 });

      const body = htmlEl("div", { class: "sp-v10-hook-body" });
      stg.appendChild(body);

      const grid = reserveGrid(
        body,
        [
          { id: "hook-ch-1", className: "v10-card sp-v10-chamber" },
          { id: "hook-ch-2", className: "v10-card sp-v10-chamber" },
          { id: "hook-ch-3", className: "v10-card sp-v10-chamber" },
        ],
        { id: "hook-grid", className: "sp-v10-hook-grid" }
      );

      // --- Chamber 1: Particle Dissolve (pesona -> memesona) — ZERO blood droplet ---
      const rib1 = htmlEl("div", { class: "sp-v10-chamber-ribbon is-danger" }, [
        htmlEl("span", {}, "01 LULUH"),
        htmlEl("span", { style: "font-size:16px;" }, "p + vokal e"),
      ]);
      const svg1 = svgEl("svg", { viewBox: "0 0 348 128", "aria-hidden": "true" });
      // meN- 3D tile
      svg1.append(
        svgEl("rect", { x: 14, y: 24, width: 78, height: 50, rx: 13, fill: "var(--v-accent)", opacity: "0.24" }),
        svgEl("rect", { x: 14, y: 20, width: 78, height: 50, rx: 13, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        svgEl("text", { x: 53, y: 52, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-accent)" }, "meN-")
      );
      // Dissolving 'p' block + glowing particles
      const box1p = svgEl("g", { "data-part": "hook-p-tile" });
      const rect1p = svgEl("rect", {
        x: 104,
        y: 20,
        width: 48,
        height: 50,
        rx: 13,
        fill: "var(--v-danger-bg)",
        stroke: "var(--v-danger)",
        "stroke-width": 2.5,
      });
      const txt1p = svgEl("text", { x: 128, y: 53, "text-anchor": "middle", "font-size": 25, "font-weight": 800, fill: "var(--v-danger)" }, "p");
      box1p.append(rect1p, txt1p);

      const ghost1p = svgEl("rect", {
        x: 104,
        y: 20,
        width: 48,
        height: 50,
        rx: 13,
        fill: "none",
        stroke: "var(--v-danger)",
        "stroke-width": 2,
        "stroke-dasharray": "5 4",
        opacity: "0",
      });
      const particleSpec = [
        { cx: 114, cy: 26, r: 4.5, dx: -10, dy: -16 },
        { cx: 128, cy: 18, r: 5.5, dx: 0, dy: -18 },
        { cx: 142, cy: 26, r: 4, dx: 10, dy: -14 },
        { cx: 116, cy: 52, r: 3.8, dx: -12, dy: -8 },
        { cx: 140, cy: 52, r: 4.2, dx: 12, dy: -10 },
        { cx: 128, cy: 40, r: 5, dx: 2, dy: -20 },
      ];
      const pDots = particleSpec.map((ps) => {
        const c = svgEl("circle", { cx: ps.cx, cy: ps.cy, r: ps.r, fill: "var(--v-danger)", opacity: "0" });
        svg1.appendChild(c);
        return { el: c, ...ps };
      });
      // e + sona block
      svg1.append(
        svgEl("rect", { x: 162, y: 24, width: 172, height: 50, rx: 13, fill: "var(--v-border)", opacity: "0.35" }),
        svgEl("rect", { x: 162, y: 20, width: 172, height: 50, rx: 13, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2.5 }),
        svgEl("rect", { x: 169, y: 26, width: 34, height: 38, rx: 9, fill: "var(--v-mark-bg)", stroke: "var(--v-accent)", "stroke-width": 1.8 }),
        svgEl("text", { x: 186, y: 52, "text-anchor": "middle", "font-size": 21, "font-weight": 800, fill: "var(--v-ink)" }, "e"),
        svgEl("text", { x: 266, y: 52, "text-anchor": "middle", "font-size": 21, "font-weight": 800, fill: "var(--v-ink)" }, "+ sona")
      );
      const arrow1 = svgEl("path", {
        d: "M174 84 V114 M162 103 L174 116 L186 103",
        fill: "none",
        stroke: "var(--v-correct)",
        "stroke-width": 4,
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
      });
      svg1.append(ghost1p, box1p, arrow1);

      const inner1 = htmlEl("div", { class: "sp-v10-chamber-inner" });
      const svgWrap1 = htmlEl("div", { class: "sp-v10-chamber-svg" }, svg1);
      const eq1Base = htmlEl("div", { style: "font-size:19px;font-weight:700;color:var(--v-muted);" }, "meN- + pesona");
      const eq1Out = htmlEl("div", { class: "sp-v10-morph-out-badge" }, "memesona");
      const rule1 = htmlEl("div", { class: "sp-v10-chamber-rule is-danger" }, "Huruf p terurai hilang (luluh)");
      gsap.set([eq1Out, rule1], { autoAlpha: 0 });
      inner1.append(svgWrap1, eq1Base, eq1Out, rule1);
      grid.slots[0].append(rib1, inner1);

      // --- Chamber 2: 2-Layer Padlock (proses -> memproses) ---
      const rib2 = htmlEl("div", { class: "sp-v10-chamber-ribbon is-accent" }, [
        htmlEl("span", {}, "02 UTUH"),
        htmlEl("span", { style: "font-size:16px;" }, "gugus pr-"),
      ]);
      const svg2 = svgEl("svg", { viewBox: "0 0 348 128", "aria-hidden": "true" });
      svg2.append(
        svgEl("rect", { x: 14, y: 30, width: 76, height: 48, rx: 13, fill: "var(--v-accent)", opacity: "0.24" }),
        svgEl("rect", { x: 14, y: 26, width: 76, height: 48, rx: 13, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        svgEl("text", { x: 52, y: 57, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-accent)" }, "meN-")
      );
      const box2pr = svgEl("rect", {
        x: 100,
        y: 26,
        width: 72,
        height: 48,
        rx: 13,
        fill: "var(--v-accent-soft)",
        stroke: "var(--v-accent)",
        "stroke-width": 3,
      });
      svg2.append(
        svgEl("rect", { x: 100, y: 30, width: 72, height: 48, rx: 13, fill: "var(--v-accent)", opacity: "0.25" }),
        box2pr,
        svgEl("text", { x: 136, y: 58, "text-anchor": "middle", "font-size": 24, "font-weight": 800, fill: "var(--v-accent)" }, "pr")
      );
      const lock2 = buildPadlockSvg(118, -2, 0.92);
      gsap.set(lock2.g, { autoAlpha: 0, y: -10 });
      svg2.append(
        svgEl("rect", { x: 182, y: 30, width: 152, height: 48, rx: 13, fill: "var(--v-border)", opacity: "0.35" }),
        svgEl("rect", { x: 182, y: 26, width: 152, height: 48, rx: 13, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2.5 }),
        svgEl("text", { x: 258, y: 57, "text-anchor": "middle", "font-size": 22, "font-weight": 800, fill: "var(--v-ink)" }, "oses")
      );
      const arrow2 = svgEl("path", {
        d: "M174 86 V114 M162 103 L174 116 L186 103",
        fill: "none",
        stroke: "var(--v-correct)",
        "stroke-width": 4,
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
      });
      svg2.append(lock2.g, arrow2);

      const inner2 = htmlEl("div", { class: "sp-v10-chamber-inner" });
      const svgWrap2 = htmlEl("div", { class: "sp-v10-chamber-svg" }, svg2);
      const eq2Base = htmlEl("div", { style: "font-size:19px;font-weight:700;color:var(--v-muted);" }, "meN- + proses");
      const eq2Out = htmlEl("div", { class: "sp-v10-morph-out-badge" }, "memproses");
      const rule2 = htmlEl("div", { class: "sp-v10-chamber-rule is-correct" }, "Gugus pr- rangkap → utuh");
      gsap.set([eq2Out, rule2], { autoAlpha: 0 });
      inner2.append(svgWrap2, eq2Base, eq2Out, rule2);
      grid.slots[1].append(rib2, inner2);

      // --- Chamber 3: 2-Tone Faceted Shield (perhati -> memperhatikan) ---
      const rib3 = htmlEl("div", { class: "sp-v10-chamber-ribbon is-correct" }, [
        htmlEl("span", {}, "03 TETAP"),
        htmlEl("span", { style: "font-size:16px;" }, "imbuhan per-"),
      ]);
      const svg3 = svgEl("svg", { viewBox: "0 0 348 128", "aria-hidden": "true" });
      svg3.append(
        svgEl("rect", { x: 10, y: 28, width: 70, height: 48, rx: 13, fill: "var(--v-accent)", opacity: "0.24" }),
        svgEl("rect", { x: 10, y: 24, width: 70, height: 48, rx: 13, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        svgEl("text", { x: 45, y: 55, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-accent)" }, "meN-")
      );
      const shield3 = buildFacetedShieldSvg(90, 12, 74, 70, "per-");
      svg3.appendChild(shield3.g);
      svg3.append(
        svgEl("rect", { x: 174, y: 28, width: 164, height: 48, rx: 13, fill: "var(--v-border)", opacity: "0.35" }),
        svgEl("rect", { x: 174, y: 24, width: 164, height: 48, rx: 13, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2.5 }),
        svgEl("text", { x: 256, y: 55, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-ink)" }, "hati + -kan")
      );
      const arrow3 = svgEl("path", {
        d: "M174 88 V115 M162 104 L174 117 L186 104",
        fill: "none",
        stroke: "var(--v-correct)",
        "stroke-width": 4,
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
      });
      svg3.appendChild(arrow3);

      const inner3 = htmlEl("div", { class: "sp-v10-chamber-inner" });
      const svgWrap3 = htmlEl("div", { class: "sp-v10-chamber-svg" }, svg3);
      const eq3Base = htmlEl("div", { style: "font-size:19px;font-weight:700;color:var(--v-muted);" }, "meN- + per- + hati");
      const eq3Out = htmlEl("div", { class: "sp-v10-morph-out-badge" }, "memperhatikan");
      const rule3 = htmlEl("div", { class: "sp-v10-chamber-rule is-correct" }, "Awalan per- tetap utuh");
      gsap.set([eq3Out, rule3], { autoAlpha: 0 });
      inner3.append(svgWrap3, eq3Base, eq3Out, rule3);
      grid.slots[2].append(rib3, inner3);

      // Bottom mission bar with 4 teaser chips
      const foot = htmlEl("div", { class: "v10-card sp-v10-hook-foot" });
      const missionTxt = htmlEl("div", { class: "sp-v10-hook-mission" }, "Kuasai Logika Afiksasi & 4 Golongan Besar:");
      const teaserRow = htmlEl("div", { class: "sp-v10-teaser-row" });
      const teasers = ["1. Prefiks", "2. Infiks", "3. Sufiks", "4. Konfiks"].map((lbl) => {
        const chip = htmlEl("span", { class: "sp-v10-mini-chip" }, lbl);
        gsap.set(chip, { autoAlpha: 0, y: 6 });
        teaserRow.appendChild(chip);
        return chip;
      });
      foot.append(missionTxt, teaserRow);
      gsap.set(foot, { autoAlpha: 0, y: 10 });
      body.appendChild(foot);

      // Synced Choreography for Stage 01
      const tCh1 = at("kata pesona", 1, -0.15, "b1_hook");
      grid.revealSlot(masterTl, 0, tCh1, 0.34);
      masterTl.call(() => grid.slots[0].classList.add("is-active-danger"), null, tCh1);
      writeText(masterTl, eq1Base, tCh1 + 0.06, { duration: 0.6 });

      const tMemesona = at("menjadi memesona", 1, -0.15, "b1_hook");
      drawSvgStroke(masterTl, arrow1, tMemesona, 0.32);
      masterTl.to(eq1Out, { autoAlpha: 1, duration: 0.22 }, tMemesona + 0.08);
      writeText(masterTl, eq1Out, tMemesona + 0.1, { duration: 0.55 });

      const tHilang = at("dengan huruf pe hilang", 1, -0.15, "b1_hook");
      masterTl.to(box1p, { opacity: 0, scale: 0.72, duration: 0.38, ease: "power2.in" }, tHilang + 0.12);
      masterTl.to(ghost1p, { opacity: 0.85, duration: 0.28 }, tHilang + 0.18);
      pDots.forEach((pd, pi) => {
        masterTl.fromTo(
          pd.el,
          { opacity: 0, x: 0, y: 0, scale: 0.6 },
          { opacity: 0.95, x: pd.dx, y: pd.dy, scale: 1.1, duration: 0.35, ease: "power2.out" },
          tHilang + 0.15 + pi * 0.03
        ).to(pd.el, { opacity: 0, y: pd.dy - 10, duration: 0.35 }, tHilang + 0.52 + pi * 0.03);
      });
      masterTl.to(rule1, { autoAlpha: 1, duration: 0.25 }, tHilang + 0.22);

      const tCh2 = at("sedangkan proses", 1, -0.15, "b1_hook");
      masterTl.call(() => {
        grid.slots[0].classList.remove("is-active-danger");
        grid.slots[1].classList.add("is-active-accent");
      }, null, tCh2);
      grid.dimSlot(masterTl, 0, tCh2, 0.48);
      grid.revealSlot(masterTl, 1, tCh2, 0.34);
      drawSvgStroke(masterTl, box2pr, tCh2 + 0.08, 0.35);
      writeText(masterTl, eq2Base, tCh2 + 0.08, { duration: 0.55 });

      const tMemproses = at("menjadi memproses", 1, -0.15, "b1_hook");
      masterTl.to(lock2.g, { autoAlpha: 1, y: 0, duration: 0.32, ease: "back.out(1.7)" }, tMemproses);
      drawSvgStroke(masterTl, lock2.shackle, tMemproses + 0.04, 0.34);
      drawSvgStroke(masterTl, arrow2, tMemproses + 0.1, 0.3);
      masterTl.to(eq2Out, { autoAlpha: 1, duration: 0.22 }, tMemproses + 0.1);
      writeText(masterTl, eq2Out, tMemproses + 0.12, { duration: 0.55 });
      masterTl.to(rule2, { autoAlpha: 1, duration: 0.25 }, tMemproses + 0.32);

      const tCh3 = at("dan perhati", 1, -0.15, "b1_hook");
      masterTl.call(() => {
        grid.slots[1].classList.remove("is-active-accent");
        grid.slots[2].classList.add("is-active-correct");
      }, null, tCh3);
      grid.dimSlot(masterTl, 1, tCh3, 0.48);
      grid.revealSlot(masterTl, 2, tCh3, 0.34);
      writeText(masterTl, eq3Base, tCh3 + 0.08, { duration: 0.55 });

      const tMemperhatikan = at("memperhatikan", 1, -0.15, "b1_hook");
      drawSvgStroke(masterTl, shield3.base, tMemperhatikan, 0.42);
      drawSvgStroke(masterTl, arrow3, tMemperhatikan + 0.12, 0.3);
      masterTl.to(eq3Out, { autoAlpha: 1, duration: 0.22 }, tMemperhatikan + 0.1);
      writeText(masterTl, eq3Out, tMemperhatikan + 0.12, { duration: 0.65 });
      masterTl.to(rule3, { autoAlpha: 1, duration: 0.25 }, tMemperhatikan + 0.32);

      const tTiga = at("Tiga kata ini", 1, -0.15, "b1_hook");
      grid.restoreAll(masterTl, tTiga);
      masterTl.call(() => {
        grid.slots.forEach((s) => s.classList.remove("is-active-danger", "is-active-accent", "is-active-correct"));
      }, null, tTiga);

      const tSalahTebak = at("salah tebak di ujian", 1, -0.15, "b1_hook");
      masterTl.call(() => {
        grid.slots.forEach((s) => s.classList.add("is-active-accent"));
      }, null, tSalahTebak);

      const tMission = at("Mari kuasai logika afiksasi", 1, -0.15, "b1_hook");
      masterTl.to(foot, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power2.out" }, tMission);
      writeText(masterTl, missionTxt, tMission + 0.05, { duration: 0.85 });

      const tEmpat = at("empat golongan", 1, -0.15, "b1_hook");
      const tSek = at("sekarang", 1, -0.15, "b1_hook");
      teasers.forEach((chip, i) => {
        const ct = i < 2 ? tEmpat + i * 0.35 : tSek - 0.35 + (i - 2) * 0.35;
        masterTl.to(chip, { autoAlpha: 1, y: 0, duration: 0.25, ease: "power2.out" }, ct);
        vocalHighlight(masterTl, chip, ct + 0.04, ct + 0.45, { fadeAfter: true });
      });
    })();

    // =========================================================================
    // STAGE 02A: PETA 4 GOLONGAN AFIKS — GRID 2×2 SIMETRIS PENUH (584×198px)
    // ZERO Hub Tengah, ZERO Bezier Cables! Mini-Diagram Anatomi Morfem di setiap kartu!
    // =========================================================================
    (function buildStage02ATaxonomy() {
      const bSub1 = blk("b1_sub1");
      const bSub2 = blk("b1_sub2");
      const stg = makeStage("v10-stage-02a-tax", bSub1.start - 0.3, bSub2.start - 0.35);

      const head = htmlEl("div", { class: "sp-v10-head" });
      const titleEl = htmlEl("h2", { class: "sp-v10-title" }, "Peta 4 Golongan Afiks Bahasa Indonesia");
      const badgeEl = htmlEl("span", { class: "sp-v10-pill" }, "4 GOLONGAN AFIKS");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);
      writeText(masterTl, titleEl, at("Dalam bahasa Indonesia", 1, -0.12, "b1_sub1"), { duration: 1.0 });

      const wrap = htmlEl("div", { class: "sp-v10-tax-wrap" });
      stg.appendChild(wrap);

      // 2x2 Reserved Grid — exact 584px x 190px cards, 0px layout shift
      const quadGrid = reserveGrid(
        wrap,
        [
          { id: "tax-slot-1", className: "v10-card sp-v10-tax-slot" },
          { id: "tax-slot-2", className: "v10-card sp-v10-tax-slot" },
          { id: "tax-slot-3", className: "v10-card sp-v10-tax-slot" },
          { id: "tax-slot-4", className: "v10-card sp-v10-tax-slot" },
        ],
        { id: "tax-2x2-grid", className: "sp-v10-tax-grid", fromY: 0 }
      );

      // Helper to build Mini-Diagram SVG (540 x 64) inside each card
      function buildPrefiksDiagram() {
        const dSvg = svgEl("svg", { viewBox: "0 0 540 64", "aria-hidden": "true" });
        const aff = svgEl("g", {});
        aff.append(
          svgEl("rect", { x: 4, y: 12, width: 88, height: 42, rx: 11, fill: "var(--v-accent)", opacity: "0.26" }),
          svgEl("rect", { x: 4, y: 9, width: 88, height: 42, rx: 11, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
          svgEl("text", { x: 48, y: 37, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-accent)" }, "meN-")
        );
        const plus = svgEl("text", { x: 108, y: 37, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-muted)" }, "+");
        const stem = svgEl("g", {});
        stem.append(
          svgEl("rect", { x: 124, y: 12, width: 116, height: 42, rx: 11, fill: "var(--v-border)", opacity: "0.3" }),
          svgEl("rect", { x: 124, y: 9, width: 116, height: 42, rx: 11, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
          svgEl("text", { x: 182, y: 37, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-ink)" }, "pesona")
        );
        const arr = svgEl("path", { d: "M256 30 H292 M283 22 L293 30 L283 38", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" });
        const out = svgEl("g", {});
        out.append(
          svgEl("rect", { x: 308, y: 12, width: 170, height: 42, rx: 11, fill: "var(--v-correct)", opacity: "0.24" }),
          svgEl("rect", { x: 308, y: 9, width: 170, height: 42, rx: 11, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
          svgEl("text", { x: 393, y: 37, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-correct)" }, "memesona")
        );
        gsap.set(out, { autoAlpha: 0, x: -8 });
        dSvg.append(aff, plus, stem, arr, out);
        return { dSvg, arr, out };
      }

      function buildInfiksDiagram() {
        const dSvg = svgEl("svg", { viewBox: "0 0 540 64", "aria-hidden": "true" });
        const left = svgEl("g", {});
        left.append(
          svgEl("rect", { x: 4, y: 16, width: 42, height: 40, rx: 10, fill: "var(--v-border)", opacity: "0.3" }),
          svgEl("rect", { x: 4, y: 13, width: 42, height: 40, rx: 10, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
          svgEl("text", { x: 25, y: 40, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-ink)" }, "g")
        );
        const mid = svgEl("g", {});
        mid.append(
          svgEl("rect", { x: 56, y: 14, width: 66, height: 42, rx: 10, fill: "var(--v-accent)", opacity: "0.28" }),
          svgEl("rect", { x: 56, y: 11, width: 66, height: 42, rx: 10, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
          svgEl("text", { x: 89, y: 39, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-accent)" }, "-el-"),
          svgEl("path", { d: "M89 2 V9", stroke: "var(--v-accent)", "stroke-width": 2.5, "stroke-linecap": "round" })
        );
        gsap.set(mid, { autoAlpha: 0, y: -16 });
        const right = svgEl("g", {});
        right.append(
          svgEl("rect", { x: 132, y: 16, width: 114, height: 40, rx: 10, fill: "var(--v-border)", opacity: "0.3" }),
          svgEl("rect", { x: 132, y: 13, width: 114, height: 40, rx: 10, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
          svgEl("text", { x: 189, y: 40, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-ink)" }, "embung")
        );
        const arr = svgEl("path", { d: "M260 33 H294 M285 25 L295 33 L285 41", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" });
        const out = svgEl("g", {});
        out.append(
          svgEl("rect", { x: 308, y: 14, width: 184, height: 42, rx: 11, fill: "var(--v-correct)", opacity: "0.24" }),
          svgEl("rect", { x: 308, y: 11, width: 184, height: 42, rx: 11, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
          svgEl("text", { x: 400, y: 39, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-correct)" }, "gelembung")
        );
        gsap.set(out, { autoAlpha: 0, x: -8 });
        dSvg.append(left, mid, right, arr, out);
        return { dSvg, mid, arr, out };
      }

      function buildSufiksDiagram() {
        const dSvg = svgEl("svg", { viewBox: "0 0 540 64", "aria-hidden": "true" });
        const stem = svgEl("g", {});
        stem.append(
          svgEl("rect", { x: 4, y: 12, width: 104, height: 42, rx: 11, fill: "var(--v-border)", opacity: "0.3" }),
          svgEl("rect", { x: 4, y: 9, width: 104, height: 42, rx: 11, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
          svgEl("text", { x: 56, y: 37, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-ink)" }, "tugas")
        );
        const plus = svgEl("text", { x: 124, y: 37, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-muted)" }, "+");
        const aff = svgEl("g", {});
        aff.append(
          svgEl("rect", { x: 140, y: 12, width: 116, height: 42, rx: 11, fill: "var(--v-accent)", opacity: "0.26" }),
          svgEl("rect", { x: 140, y: 9, width: 116, height: 42, rx: 11, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
          svgEl("text", { x: 198, y: 37, "text-anchor": "middle", "font-size": 18.5, "font-weight": 800, fill: "var(--v-accent)" }, "-i / -kan")
        );
        const arr = svgEl("path", { d: "M270 30 H302 M293 22 L303 30 L293 38", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" });
        const out = svgEl("g", {});
        out.append(
          svgEl("rect", { x: 316, y: 12, width: 174, height: 42, rx: 11, fill: "var(--v-correct)", opacity: "0.24" }),
          svgEl("rect", { x: 316, y: 9, width: 174, height: 42, rx: 11, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
          svgEl("text", { x: 403, y: 37, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-correct)" }, "menugasi")
        );
        gsap.set(out, { autoAlpha: 0, x: -8 });
        dSvg.append(stem, plus, aff, arr, out);
        return { dSvg, arr, out };
      }

      function buildKonfiksDiagram() {
        const dSvg = svgEl("svg", { viewBox: "0 0 540 64", "aria-hidden": "true" });
        const bracket = svgEl("path", {
          d: "M38 14 V6 H244 V14",
          fill: "none",
          stroke: "var(--v-accent)",
          "stroke-width": 2.8,
          "stroke-linecap": "round",
          "stroke-linejoin": "round",
        });
        const affL = svgEl("g", {});
        affL.append(
          svgEl("rect", { x: 4, y: 19, width: 70, height: 40, rx: 10, fill: "var(--v-accent)", opacity: "0.26" }),
          svgEl("rect", { x: 4, y: 16, width: 70, height: 40, rx: 10, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
          svgEl("text", { x: 39, y: 43, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-accent)" }, "ke-")
        );
        const stem = svgEl("g", {});
        stem.append(
          svgEl("rect", { x: 84, y: 19, width: 112, height: 40, rx: 10, fill: "var(--v-border)", opacity: "0.3" }),
          svgEl("rect", { x: 84, y: 16, width: 112, height: 40, rx: 10, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2 }),
          svgEl("text", { x: 140, y: 43, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-ink)" }, "adil")
        );
        const affR = svgEl("g", {});
        affR.append(
          svgEl("rect", { x: 206, y: 19, width: 74, height: 40, rx: 10, fill: "var(--v-accent)", opacity: "0.26" }),
          svgEl("rect", { x: 206, y: 16, width: 74, height: 40, rx: 10, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
          svgEl("text", { x: 243, y: 43, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-accent)" }, "-an")
        );
        const arr = svgEl("path", { d: "M290 36 H320 M311 28 L321 36 L311 44", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" });
        const out = svgEl("g", {});
        out.append(
          svgEl("rect", { x: 332, y: 19, width: 170, height: 40, rx: 11, fill: "var(--v-correct)", opacity: "0.24" }),
          svgEl("rect", { x: 332, y: 16, width: 170, height: 40, rx: 11, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
          svgEl("text", { x: 417, y: 43, "text-anchor": "middle", "font-size": 20, "font-weight": 800, fill: "var(--v-correct)" }, "keadilan")
        );
        gsap.set(out, { autoAlpha: 0, x: -8 });
        dSvg.append(bracket, affL, stem, affR, arr, out);
        return { dSvg, bracket, arr, out };
      }

      const dPref = buildPrefiksDiagram();
      const dInf = buildInfiksDiagram();
      const dSuf = buildSufiksDiagram();
      const dKon = buildKonfiksDiagram();

      const slotMeta = [
        {
          name: "1. PREFIKS (Awalan)",
          badge: "DEPAN KATA",
          badgeFocus: "★ FOKUS BAG. 1",
          diagram: dPref.dSvg,
          chips: ["me-", "ber-", "ter-", "di-", "pe-"],
        },
        {
          name: "2. INFIKS (Sisipan)",
          badge: "TENGAH KATA",
          badgeFocus: "BAG. 2–3",
          diagram: dInf.dSvg,
          chips: ["-el-", "-em-", "-er-", "-in-"],
        },
        {
          name: "3. SUFIKS (Akhiran)",
          badge: "AKHIR KATA",
          badgeFocus: "★ FOKUS BAG. 1",
          diagram: dSuf.dSvg,
          chips: ["-kan", "-i", "-an", "-nya"],
        },
        {
          name: "4. KONFIKS (Apit Serentak)",
          badge: "KIRI + KANAN",
          badgeFocus: "BAG. 2–3",
          diagram: dKon.dSvg,
          chips: ["ke-an", "peN-an", "per-an"],
        },
      ];

      const slotEls = slotMeta.map((m, idx) => {
        const s = quadGrid.slots[idx];
        const sHead = htmlEl("div", { class: "sp-v10-tax-slot-head" });
        const sName = htmlEl("span", { class: "sp-v10-tax-name" }, m.name);
        const sBadge = htmlEl("span", { class: "sp-v10-pill" }, m.badge);
        sHead.append(sName, sBadge);

        const diagWrap = htmlEl("div", { class: "sp-v10-tax-diagram" }, m.diagram);

        const chipsRow = htmlEl("div", { class: "sp-v10-tax-chips" });
        const chipNodes = m.chips.map((txt) => {
          const ch = htmlEl("span", { class: "sp-v10-affix-chip" }, txt);
          chipsRow.appendChild(ch);
          return ch;
        });

        s.append(sHead, diagWrap, chipsRow);
        return { s, sName, sBadge, chipNodes, meta: m };
      });

      const foot = htmlEl("div", { class: "sp-v10-tax-foot" });
      const footLeft = htmlEl("span", {}, "Fokus Bagian 1: Peluluhan Prefiks & Pembeda Sufiks");
      const footRight = htmlEl("span", { class: "sp-v10-pill" }, "Bag. 2–3 & Katalog Lengkap ↓ Tabel Bawah");
      foot.append(footLeft, footRight);
      gsap.set(foot, { autoAlpha: 0, y: 8 });
      wrap.appendChild(foot);

      // Reveal & spotlight each quadrant cleanly with 0px shift
      // Slot 1: Prefiks
      const tP1 = at("Pertama prefiks", 1, -0.15, "b1_sub1");
      quadGrid.revealSlot(masterTl, 0, tP1, 0.34);
      masterTl.call(() => slotEls[0].s.classList.add("is-active-accent"), null, tP1);
      writeText(masterTl, slotEls[0].sName, tP1 + 0.04, { duration: 0.6 });
      const tMe = at("seperti me", 1, -0.12, "b1_sub1");
      vocalHighlight(masterTl, slotEls[0].chipNodes[0], tMe, tMe + 0.55);
      const tBer = at("dan ber", 1, -0.12, "b1_sub1");
      vocalHighlight(masterTl, slotEls[0].chipNodes[1], tBer, tBer + 0.55);
      drawSvgStroke(masterTl, dPref.arr, tBer + 0.05, 0.32);
      masterTl.to(dPref.out, { autoAlpha: 1, x: 0, duration: 0.32, ease: "power2.out" }, tBer + 0.14);

      // Slot 2: Infiks (-el- drops into center!)
      const tP2 = at("Kedua infiks", 1, -0.15, "b1_sub1");
      masterTl.call(() => {
        slotEls[0].s.classList.remove("is-active-accent");
        slotEls[1].s.classList.add("is-active-accent");
      }, null, tP2);
      quadGrid.dimSlot(masterTl, 0, tP2, 0.48);
      quadGrid.revealSlot(masterTl, 1, tP2, 0.34);
      writeText(masterTl, slotEls[1].sName, tP2 + 0.04, { duration: 0.6 });
      const tElEm = at("seperti el dan em", 1, -0.12, "b1_sub1");
      masterTl.to(dInf.mid, { autoAlpha: 1, y: 0, duration: 0.38, ease: "back.out(1.6)" }, tElEm);
      vocalHighlight(masterTl, slotEls[1].chipNodes[0], tElEm, tElEm + 0.45);
      vocalHighlight(masterTl, slotEls[1].chipNodes[1], tElEm + 0.45, tElEm + 0.9);
      const tGelembung = at("pada gelembung", 1, -0.12, "b1_sub1");
      drawSvgStroke(masterTl, dInf.arr, tGelembung, 0.28);
      masterTl.to(dInf.out, { autoAlpha: 1, x: 0, duration: 0.32, ease: "power2.out" }, tGelembung + 0.12);

      // Slot 3: Sufiks
      const tP3 = at("Ketiga sufiks", 1, -0.15, "b1_sub1");
      masterTl.call(() => {
        slotEls[1].s.classList.remove("is-active-accent");
        slotEls[2].s.classList.add("is-active-accent");
      }, null, tP3);
      quadGrid.dimSlot(masterTl, 1, tP3, 0.48);
      quadGrid.revealSlot(masterTl, 2, tP3, 0.34);
      writeText(masterTl, slotEls[2].sName, tP3 + 0.04, { duration: 0.6 });
      const tKanI = at("seperti kan dan i", 1, -0.12, "b1_sub1");
      vocalHighlight(masterTl, slotEls[2].chipNodes[0], tKanI + 0.15, tKanI + 0.65);
      vocalHighlight(masterTl, slotEls[2].chipNodes[1], tKanI + 0.7, tKanI + 1.2);
      drawSvgStroke(masterTl, dSuf.arr, tKanI + 0.2, 0.32);
      masterTl.to(dSuf.out, { autoAlpha: 1, x: 0, duration: 0.32, ease: "power2.out" }, tKanI + 0.35);

      // Slot 4: Konfiks
      const tP4 = at("Keempat konfiks", 1, -0.15, "b1_sub1");
      masterTl.call(() => {
        slotEls[2].s.classList.remove("is-active-accent");
        slotEls[3].s.classList.add("is-active-accent");
      }, null, tP4);
      quadGrid.dimSlot(masterTl, 2, tP4, 0.48);
      quadGrid.revealSlot(masterTl, 3, tP4, 0.34);
      writeText(masterTl, slotEls[3].sName, tP4 + 0.04, { duration: 0.6 });
      drawSvgStroke(masterTl, dKon.bracket, tP4 + 0.14, 0.45);
      const tKeAn = at("seperti ke an", 1, -0.12, "b1_sub1");
      vocalHighlight(masterTl, slotEls[3].chipNodes[0], tKeAn + 0.2, tKeAn + 0.85);
      drawSvgStroke(masterTl, dKon.arr, tKeAn + 0.3, 0.28);
      masterTl.to(dKon.out, { autoAlpha: 1, x: 0, duration: 0.32, ease: "power2.out" }, tKeAn + 0.42);
      const tPerAn = at("dan per an", 1, -0.12, "b1_sub1");
      vocalHighlight(masterTl, slotEls[3].chipNodes[2], tPerAn + 0.18, tPerAn + 0.85);

      // Full map & Bag. 1 Focus
      const tBag1 = at("Bagian satu ini membedah", 1, -0.15, "b1_sub1");
      quadGrid.restoreAll(masterTl, tBag1);
      masterTl.call(() => {
        slotEls.forEach((se) => se.s.classList.remove("is-active-accent"));
      }, null, tBag1);

      const tFokus1 = at("peluluhan prefiks serta pembeda sufiks", 1, -0.12, "b1_sub1");
      masterTl.call(() => {
        slotEls[0].sBadge.textContent = slotEls[0].meta.badgeFocus;
        slotEls[0].sBadge.classList.add("is-correct");
        slotEls[0].s.classList.add("is-active-correct");
        slotEls[2].sBadge.textContent = slotEls[2].meta.badgeFocus;
        slotEls[2].sBadge.classList.add("is-correct");
        slotEls[2].s.classList.add("is-active-correct");
      }, null, tFokus1);

      const tBag23 = at("sedangkan konfiks dan jenis lainnya", 1, -0.12, "b1_sub1");
      masterTl.call(() => {
        slotEls[1].sBadge.textContent = slotEls[1].meta.badgeFocus;
        slotEls[1].sBadge.classList.add("is-neutral");
        slotEls[3].sBadge.textContent = slotEls[3].meta.badgeFocus;
        slotEls[3].sBadge.classList.add("is-neutral");
      }, null, tBag23);
      masterTl.to([quadGrid.slots[1], quadGrid.slots[3]], { opacity: 0.56, duration: 0.3 }, tBag23);
      masterTl.to(foot, { autoAlpha: 1, y: 0, duration: 0.32 }, tBag23 + 0.15);
    })();

    // =========================================================================
    // STAGE 02B: ATURAN 1 — HUKUM PELULUHAN K-P-T-S (b1_sub2)
    // Tactile 3D Keyboard Keys (K · P · T · S) + Layered Icons + >=16px Typography
    // =========================================================================
    (function buildStage02BKPTS() {
      const bSub2 = blk("b1_sub2");
      const bSub3 = blk("b1_sub3");
      const stg = makeStage("v10-stage-02b-kpts", bSub2.start - 0.3, bSub3.start - 0.35);

      const head = htmlEl("div", { class: "sp-v10-head" });
      const titleEl = htmlEl("h2", { class: "sp-v10-title" }, "Aturan 1: 3 Syarat Peluluhan K-P-T-S");
      const badgeEl = htmlEl("span", { class: "sp-v10-pill" }, "BENGKEL MORFEM K-P-T-S");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);
      writeText(masterTl, titleEl, at("Sekarang simak tiga syarat", 1, -0.12, "b1_sub2"), { duration: 0.9 });

      // Top K-P-T-S 3D Keycap Banner SVG
      const topWrap = htmlEl("div", { class: "sp-v10-kpts-top" });
      const topSvg = svgEl("svg", { viewBox: "0 0 1160 82", "aria-hidden": "true" });
      topSvg.append(
        svgEl("rect", { x: 86, y: 18, width: 146, height: 52, rx: 14, fill: "var(--v-accent)", opacity: "0.26" }),
        svgEl("rect", { x: 86, y: 14, width: 146, height: 52, rx: 14, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        svgEl("text", { x: 159, y: 48, "text-anchor": "middle", "font-size": 24, "font-weight": 800, fill: "var(--v-accent)" }, "meN- +")
      );
      const conn = svgEl("path", { d: "M240 40 H298", fill: "none", stroke: "var(--v-accent)", "stroke-width": 4, "stroke-linecap": "round" });
      topSvg.appendChild(conn);

      const kptsLetters = ["K", "P", "T", "S"];
      const kptsNodes = kptsLetters.map((ch, i) => {
        const x = 314 + i * 116;
        const g = svgEl("g", { "data-part": `kpts-${ch}` });
        const lip = svgEl("rect", { x, y: 16, width: 92, height: 56, rx: 15, fill: "var(--v-accent)", opacity: "0.28" });
        const r = svgEl("rect", { x, y: 11, width: 92, height: 56, rx: 15, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 3 });
        const sheen = svgEl("rect", { x: x + 8, y: 15, width: 76, height: 10, rx: 5, fill: "var(--v-accent-soft)", opacity: "0.65" });
        const t = svgEl("text", { x: x + 46, y: 49, "text-anchor": "middle", "font-size": 30, "font-weight": 800, fill: "var(--v-ink)" }, ch);
        g.append(lip, r, sheen, t);
        topSvg.appendChild(g);
        return { g, r, t };
      });
      const vokalTag = svgEl("g", { "data-part": "kpts-vokal-pill" });
      vokalTag.append(
        svgEl("rect", { x: 804, y: 18, width: 274, height: 50, rx: 25, fill: "var(--v-correct)", opacity: "0.24" }),
        svgEl("rect", { x: 804, y: 14, width: 274, height: 50, rx: 25, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
        svgEl("text", { x: 941, y: 46, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-correct)" }, "+ Vokal A · I · U · E · O")
      );
      gsap.set(vokalTag, { autoAlpha: 0, x: -12 });
      topSvg.appendChild(vokalTag);
      topWrap.appendChild(topSvg);
      stg.appendChild(topWrap);

      // 3 Reserved Rows
      const rowsGrid = reserveGrid(
        stg,
        [
          { id: "kpts-row-1", className: "v10-card sp-v10-kpts-row" },
          { id: "kpts-row-2", className: "v10-card sp-v10-kpts-row" },
          { id: "kpts-row-3", className: "v10-card sp-v10-kpts-row" },
        ],
        { id: "kpts-3-grid", className: "sp-v10-kpts-grid" }
      );

      // Row 1: Huruf ke-2 Vokal -> Luluh
      const r1Rule = htmlEl("div", { class: "sp-v10-kpts-rule-col" });
      const r1Title = htmlEl("div", { class: "sp-v10-kpts-rule-title" }, "1. Huruf ke-2 Vokal (A-I-U-E-O)");
      const r1Sub = htmlEl("div", { class: "sp-v10-kpts-rule-sub" }, "Fonem K/P/T/S tunggal wajib luluh");
      r1Rule.append(r1Title, r1Sub);
      const r1Demo = htmlEl("div", { class: "sp-v10-kpts-demo" });
      const r1Me = htmlEl("span", { class: "v10-tile is-affix" }, "meN-");
      const r1P = htmlEl("span", { class: "v10-tile is-danger" }, "p");
      const r1E = htmlEl("span", { class: "v10-tile is-affix" }, "e");
      const r1Sona = htmlEl("span", { class: "v10-tile" }, "sona");
      const r1Arr = htmlEl("span", { style: "font-size:24px;font-weight:800;color:var(--v-muted);padding:0 4px;" }, "➔");
      const r1Out = htmlEl("span", { class: "v10-tile is-correct" }, "memesona");
      r1Demo.append(r1Me, r1P, r1E, r1Sona, r1Arr, r1Out);
      const r1Pill = htmlEl("span", { class: "sp-v10-pill is-correct" }, "LULUH");
      rowsGrid.slots[0].append(r1Rule, r1Demo, r1Pill);
      gsap.set(r1Out, { autoAlpha: 0 });

      // Row 2: Gugus 2 Konsonan -> Utuh + 2-Layer Padlock SVG
      const r2Rule = htmlEl("div", { class: "sp-v10-kpts-rule-col" });
      const r2Title = htmlEl("div", { class: "sp-v10-kpts-rule-title" }, "2. Gugus Konsonan Rangkap");
      const r2Sub = htmlEl("div", { class: "sp-v10-kpts-rule-sub" }, "pr-, kr-, tr-, st- terkunci utuh");
      r2Rule.append(r2Title, r2Sub);
      const r2Demo = htmlEl("div", { class: "sp-v10-kpts-demo" });
      const r2Me = htmlEl("span", { class: "v10-tile is-affix" }, "meN-");
      const r2Pr = htmlEl("span", { class: "v10-tile is-affix" }, "pr");
      const r2Oses = htmlEl("span", { class: "v10-tile" }, "oses");
      const lockSvg = svgEl("svg", { viewBox: "0 0 38 40", width: "34", height: "36", "aria-hidden": "true" });
      const lock2Obj = buildPadlockSvg(1, 0, 1.0);
      lockSvg.appendChild(lock2Obj.g);
      const r2Arr = htmlEl("span", { style: "font-size:24px;font-weight:800;color:var(--v-muted);padding:0 4px;" }, "➔");
      const r2Out = htmlEl("span", { class: "v10-tile is-correct" }, "memproses");
      r2Demo.append(r2Me, r2Pr, lockSvg, r2Oses, r2Arr, r2Out);
      const r2Pill = htmlEl("span", { class: "sp-v10-pill is-correct" }, "UTUH");
      rowsGrid.slots[1].append(r2Rule, r2Demo, r2Pill);
      gsap.set(r2Out, { autoAlpha: 0 });

      // Row 3: Awalan per- vs Kata Dasar pengaruh
      const r3Rule = htmlEl("div", { class: "sp-v10-kpts-rule-col" });
      const r3Title = htmlEl("div", { class: "sp-v10-kpts-rule-title" }, "3. Awalan per- vs Kata Dasar");
      const r3Sub = htmlEl("div", { class: "sp-v10-kpts-rule-sub" }, "per- utuh; dasar pengaruh luluh");
      r3Rule.append(r3Title, r3Sub);
      const r3Demo = htmlEl("div", { class: "sp-v10-kpts-demo" });
      const r3ShieldSvg = svgEl("svg", { viewBox: "0 0 40 42", width: "34", height: "36", "aria-hidden": "true" });
      const r3ShieldObj = buildFacetedShieldSvg(2, 2, 36, 38, "");
      r3ShieldSvg.appendChild(r3ShieldObj.g);
      const r3Per = htmlEl("span", { class: "v10-tile is-affix" }, "per-");
      const r3Out1 = htmlEl("span", { class: "v10-tile is-correct" }, "memperhatikan");
      const r3Vs = htmlEl("span", { class: "sp-v10-pill is-neutral" }, "VS");
      const r3Peng = htmlEl("span", { class: "v10-tile is-danger" }, "p");
      const r3E2 = htmlEl("span", { class: "v10-tile is-affix" }, "e");
      const r3Ngaruh = htmlEl("span", { class: "v10-tile" }, "ngaruh");
      const r3Out2 = htmlEl("span", { class: "v10-tile is-correct" }, "memengaruhi");
      r3Demo.append(r3ShieldSvg, r3Per, r3Out1, r3Vs, r3Peng, r3E2, r3Ngaruh, r3Out2);
      rowsGrid.slots[2].append(r3Rule, r3Demo);
      gsap.set([r3Out1, r3Peng, r3E2, r3Ngaruh, r3Out2], { autoAlpha: 0 });

      // Synced cues for K, P, T, S
      ["ka", "pe", "te", "es"].forEach((kw, idx) => {
        const tk = at(kw, 1, -0.12, "b1_sub2");
        drawSvgStroke(masterTl, kptsNodes[idx].r, tk, 0.35);
        masterTl
          .to(kptsNodes[idx].g, { scale: 1.08, transformOrigin: "center center", duration: 0.22, ease: "power2.out" }, tk)
          .to(kptsNodes[idx].g, { scale: 1.0, duration: 0.22 }, tk + 0.3);
      });
      drawSvgStroke(masterTl, conn, at("setelah awalan me", 1, -0.1, "b1_sub2"), 0.35);

      // Syarat 1
      const tS1 = at("Syarat pertama", 1, -0.15, "b1_sub2");
      rowsGrid.revealSlot(masterTl, 0, tS1, 0.32);
      masterTl.call(() => rowsGrid.slots[0].classList.add("is-active-accent"), null, tS1);
      writeText(masterTl, r1Title, tS1 + 0.04, { duration: 0.65 });
      const tVok = at("adalah vokal", 1, -0.15, "b1_sub2");
      masterTl.to(vokalTag, { autoAlpha: 1, x: 0, duration: 0.32 }, tVok);
      vocalHighlight(masterTl, r1E, tVok, tVok + 0.7);
      const tLuluh1 = at("huruf pertamanya luluh", 1, -0.12, "b1_sub2");
      masterTl.to(r1P, { opacity: 0.2, scale: 0.72, y: 6, duration: 0.36, ease: "power2.in" }, tLuluh1 + 0.2);
      const tMem = at("memesona", 1, -0.15, "b1_sub2");
      masterTl.to(r1Out, { autoAlpha: 1, duration: 0.22 }, tMem);
      writeText(masterTl, r1Out, tMem, { duration: 0.6 });
      vocalHighlight(masterTl, r1Out, tMem + 0.1, tMem + 0.8, { tone: "correct" });

      // Syarat 2
      const tS2 = at("Syarat kedua", 1, -0.15, "b1_sub2");
      masterTl.call(() => {
        rowsGrid.slots[0].classList.remove("is-active-accent");
        rowsGrid.slots[1].classList.add("is-active-accent");
      }, null, tS2);
      rowsGrid.dimSlot(masterTl, 0, tS2, 0.45);
      rowsGrid.revealSlot(masterTl, 1, tS2, 0.32);
      writeText(masterTl, r2Title, tS2 + 0.04, { duration: 0.65 });
      const tPeEr = at("pe er pada proses", 1, -0.12, "b1_sub2");
      drawSvgStroke(masterTl, lock2Obj.shackle, tPeEr, 0.36);
      drawSvgStroke(masterTl, lock2Obj.body, tPeEr + 0.1, 0.32);
      vocalHighlight(masterTl, r2Pr, tPeEr, tPeEr + 0.75);
      const tUtuh2 = at("memproses", 1, -0.15, "b1_sub2");
      masterTl.to(r2Out, { autoAlpha: 1, duration: 0.2 }, tUtuh2);
      writeText(masterTl, r2Out, tUtuh2, { duration: 0.6 });
      vocalHighlight(masterTl, r2Out, tUtuh2 + 0.08, tUtuh2 + 0.85, { tone: "correct" });

      // Syarat 3
      const tS3 = at("Syarat ketiga", 1, -0.15, "b1_sub2");
      masterTl.call(() => {
        rowsGrid.slots[1].classList.remove("is-active-accent");
        rowsGrid.slots[2].classList.add("is-active-correct");
      }, null, tS3);
      rowsGrid.dimSlot(masterTl, 1, tS3, 0.45);
      rowsGrid.revealSlot(masterTl, 2, tS3, 0.32);
      writeText(masterTl, r3Title, tS3 + 0.04, { duration: 0.65 });
      const tMemper = at("pada memperhatikan", 1, -0.15, "b1_sub2");
      drawSvgStroke(masterTl, r3ShieldObj.base, tMemper, 0.4);
      masterTl.to(r3Out1, { autoAlpha: 1, duration: 0.2 }, tMemper + 0.15);
      writeText(masterTl, r3Out1, tMemper + 0.15, { duration: 0.65 });
      const tImbuhan = at("karena per adalah imbuhan", 1, -0.12, "b1_sub2");
      vocalHighlight(masterTl, r3Per, tImbuhan, tImbuhan + 0.8, { tone: "correct" });

      const tPeng = at("kata dasar pengaruh", 1, -0.12, "b1_sub2");
      masterTl.to([r3Peng, r3E2, r3Ngaruh], { autoAlpha: 1, duration: 0.25 }, tPeng);
      const tMemengaruhi = at("luluh menjadi memengaruhi", 1, -0.12, "b1_sub2");
      masterTl.to(r3Peng, { opacity: 0.2, scale: 0.72, y: 6, duration: 0.32 }, tMemengaruhi);
      masterTl.to(r3Out2, { autoAlpha: 1, duration: 0.2 }, tMemengaruhi + 0.25);
      writeText(masterTl, r3Out2, tMemengaruhi + 0.25, { duration: 0.65 });
      vocalHighlight(masterTl, r3Out2, tMemengaruhi + 0.32, tMemengaruhi + 1.0, { tone: "correct" });
    })();

    // =========================================================================
    // STAGE 02C: ATURAN 2 — PEMBEDA -KAN VS -I (b1_sub3 + b1_end)
    // Duotone Flat-3D Avatars, Package ABOVE High Parabolic Arc (0% collision),
    // 3 Concentric Target Rings + Anchor Pin on Relawan
    // =========================================================================
    (function buildStage02CDirection() {
      const bSub3 = blk("b1_sub3");
      const bEnd1 = blk("b1_end");
      const stg = makeStage("v10-stage-02c-dir", bSub3.start - 0.3, bEnd1.end + 0.05);

      const head = htmlEl("div", { class: "sp-v10-head" });
      const titleEl = htmlEl("h2", { class: "sp-v10-title" }, "Aturan 2: Pembeda Akhiran -kan vs -i");
      const badgeEl = htmlEl("span", { class: "sp-v10-pill" }, "TES ARAH GERAK OBJEK");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);
      writeText(masterTl, titleEl, at("Untuk membedakan akhiran kan", 1, -0.12, "b1_sub3"), { duration: 0.9 });

      const body = htmlEl("div", { class: "sp-v10-dir-body" });
      stg.appendChild(body);

      const dirGrid = reserveGrid(
        body,
        [
          { id: "dir-slot-kan", className: "v10-card sp-v10-dir-card" },
          { id: "dir-slot-i", className: "v10-card sp-v10-dir-card" },
        ],
        { id: "dir-2-grid", className: "sp-v10-dir-grid" }
      );

      // Helper: Duotone Flat-3D Avatar
      function buildAvatar(cx, cy, label, tone = "accent") {
        const g = svgEl("g", {});
        const fillSoft = tone === "correct" ? "var(--v-correct-bg)" : tone === "neutral" ? "var(--v-surface-alt)" : "var(--v-accent-soft)";
        const strokeCol = tone === "correct" ? "var(--v-correct)" : tone === "neutral" ? "var(--v-ink)" : "var(--v-accent)";
        const badgeBg = tone === "correct" ? "var(--v-correct-bg)" : "var(--v-surface-alt)";
        const badgeInk = tone === "correct" ? "var(--v-correct)" : "var(--v-ink)";

        // Shoulders + torso + collar accent
        g.append(
          svgEl("path", {
            d: `M${cx - 32} ${cy + 50} C${cx - 32} ${cy + 16} ${cx + 32} ${cy + 16} ${cx + 32} ${cy + 50} Z`,
            fill: fillSoft,
            stroke: strokeCol,
            "stroke-width": 2.8,
            "stroke-linejoin": "round",
          }),
          svgEl("path", {
            d: `M${cx - 10} ${cy + 24} L${cx} ${cy + 38} L${cx + 10} ${cy + 24}`,
            fill: "none",
            stroke: strokeCol,
            "stroke-width": 2.4,
            "stroke-linecap": "round",
            "stroke-linejoin": "round",
          }),
          // Head + subtle highlight facet
          svgEl("circle", { cx, cy, r: 21, fill: fillSoft, stroke: strokeCol, "stroke-width": 2.8 }),
          svgEl("circle", { cx: cx - 6, cy: cy - 6, r: 6, fill: "var(--v-surface)", opacity: "0.45" })
        );
        if (label) {
          g.append(
            svgEl("rect", {
              x: cx - 50,
              y: cy + 56,
              width: 100,
              height: 26,
              rx: 13,
              fill: badgeBg,
              stroke: "var(--v-border)",
              "stroke-width": 1.5,
            }),
            svgEl(
              "text",
              {
                x: cx,
                y: cy + 74,
                "text-anchor": "middle",
                "font-size": 16,
                "font-weight": 800,
                fill: badgeInk,
              },
              label
            )
          );
        }
        return g;
      }

      // --- Left Card (-kan): Moving Package ABOVE High Parabolic Dashed Arc ---
      const kanRib = htmlEl("div", { class: "sp-v10-dir-ribbon is-accent" }, [
        htmlEl("span", {}, "AKHIRAN -KAN • OBJEK BERGERAK"),
        htmlEl("span", { style: "font-size:20px;" }, "↗"),
      ]);
      const kanSvgWrap = htmlEl("div", { class: "sp-v10-dir-svg" });
      const kanSvg = svgEl("svg", { viewBox: "0 0 540 190", "aria-hidden": "true" });

      const sender = buildAvatar(72, 82, "Ketua", "accent");
      const receiver = buildAvatar(468, 82, "Pihak Lain", "neutral");

      // Trajectory arc stays at y >= 104, leaving y = 10..74 completely clear for floating Package!
      const trajArc = svgEl("path", {
        d: "M122 132 Q270 76 414 132",
        fill: "none",
        stroke: "var(--v-accent)",
        "stroke-width": 4,
        "stroke-dasharray": "9 7",
        "stroke-linecap": "round",
      });
      const trajTip = svgEl("path", {
        d: "M400 116 L418 134 L394 138",
        fill: "none",
        stroke: "var(--v-accent)",
        "stroke-width": 4,
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
      });

      // Floating Project Package / Document Folder ABOVE the arc (y: 12..68)
      const crate = svgEl("g", { "data-part": "moving-crate", transform: "translate(0, 0)" });
      crate.append(
        // Motion speed-lines trailing left
        svgEl("line", { x1: 112, y1: 30, x2: 142, y2: 30, stroke: "var(--v-accent)", "stroke-width": 3, "stroke-linecap": "round", opacity: "0.7" }),
        svgEl("line", { x1: 122, y1: 44, x2: 144, y2: 44, stroke: "var(--v-accent)", "stroke-width": 3, "stroke-linecap": "round", opacity: "0.45" }),
        // Package 3D base + folder tab + face
        svgEl("path", { d: "M154 20 H190 L200 28 H258 V66 H154 Z", fill: "var(--v-correct)", opacity: "0.24" }),
        svgEl("path", { d: "M154 16 H190 L200 24 H258 V62 H154 Z", rx: 8, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.8, "stroke-linejoin": "round" }),
        svgEl("text", { x: 206, y: 49, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-correct)" }, "PROYEK")
      );

      kanSvg.append(sender, trajArc, trajTip, crate, receiver);
      kanSvgWrap.appendChild(kanSvg);

      const kanFooter = htmlEl("div", { class: "sp-v10-dir-footer" });
      const kanEx = htmlEl("div", { class: "sp-v10-dir-ex" }, [
        htmlEl("span", { class: "v10-tile is-affix" }, "menugaskan"),
        htmlEl("span", { class: "v10-tile" }, "proyek"),
      ]);
      const kanSub = htmlEl("div", { class: "sp-v10-dir-sub" }, 'Objek ("proyek") berpindah tangan');
      kanFooter.append(kanEx, kanSub);
      dirGrid.slots[0].append(kanRib, kanSvgWrap, kanFooter);

      // --- Right Card (-i): 3 Concentric Target Rings + Stationary Avatar + Anchor Pin ---
      const iRib = htmlEl("div", { class: "sp-v10-dir-ribbon is-correct" }, [
        htmlEl("span", {}, "AKHIRAN -I • SASARAN DIAM"),
        htmlEl("span", { style: "font-size:20px;" }, "◎"),
      ]);
      const iSvgWrap = htmlEl("div", { class: "sp-v10-dir-svg" });
      const iSvg = svgEl("svg", { viewBox: "0 0 540 190", "aria-hidden": "true" });

      // Speed-lines + bold emerald aim arrow
      const speedLines = svgEl("g", {});
      speedLines.append(
        svgEl("line", { x1: 38, y1: 72, x2: 108, y2: 72, stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", opacity: "0.4" }),
        svgEl("line", { x1: 56, y1: 108, x2: 118, y2: 108, stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", opacity: "0.4" })
      );
      const aimLine = svgEl("path", { d: "M48 90 H276", fill: "none", stroke: "var(--v-correct)", "stroke-width": 5, "stroke-linecap": "round" });
      const aimTip = svgEl("path", {
        d: "M258 75 L280 90 L258 105",
        fill: "none",
        stroke: "var(--v-correct)",
        "stroke-width": 5,
        "stroke-linecap": "round",
        "stroke-linejoin": "round",
      });

      const bullseye = svgEl("g", { "data-part": "stationary-target" });
      const ringOut = svgEl("circle", { cx: 386, cy: 90, r: 72, fill: "var(--v-correct-bg)", "fill-opacity": "0.55", stroke: "var(--v-correct)", "stroke-width": 2.5, "stroke-dasharray": "8 6" });
      const ringMid = svgEl("circle", { cx: 386, cy: 90, r: 52, fill: "var(--v-surface)", stroke: "var(--v-correct)", "stroke-width": 2.8 });
      const ringIn = svgEl("circle", { cx: 386, cy: 90, r: 34, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 });
      const relawanAvatar = svgEl("g", {});
      relawanAvatar.append(
        svgEl("circle", { cx: 386, cy: 78, r: 12, fill: "var(--v-correct)" }),
        svgEl("path", { d: "M368 107 C368 91 404 91 404 107 Z", fill: "var(--v-correct)" })
      );
      // Small location/anchor pin at top-right of target
      const anchorPin = svgEl("g", {});
      anchorPin.append(
        svgEl("path", {
          d: "M446 30 C446 21 460 21 460 30 C460 38 453 45 453 45 C453 45 446 38 446 30 Z",
          fill: "var(--v-accent)",
          stroke: "var(--v-surface)",
          "stroke-width": 2,
        }),
        svgEl("circle", { cx: 453, cy: 30, r: 2.5, fill: "var(--v-surface)" })
      );
      const targetBadge = svgEl("g", {});
      targetBadge.append(
        svgEl("rect", { x: 264, y: 158, width: 244, height: 28, rx: 14, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 1.8 }),
        svgEl("text", { x: 386, y: 177, "text-anchor": "middle", "font-size": 16, "font-weight": 800, fill: "var(--v-correct)" }, "◎ Relawan = Sasaran Diam")
      );
      bullseye.append(ringOut, ringMid, ringIn, relawanAvatar, anchorPin, targetBadge);
      iSvg.append(speedLines, aimLine, aimTip, bullseye);
      iSvgWrap.appendChild(iSvg);

      const iFooter = htmlEl("div", { class: "sp-v10-dir-footer" });
      const iEx = htmlEl("div", { class: "sp-v10-dir-ex" }, [
        htmlEl("span", { class: "v10-tile is-correct" }, "menugasi"),
        htmlEl("span", { class: "v10-tile" }, "relawan"),
      ]);
      const iSub = htmlEl("div", { class: "sp-v10-dir-sub" }, 'Objek ("relawan") diam menerima aksi');
      iFooter.append(iEx, iSub);
      dirGrid.slots[1].append(iRib, iSvgWrap, iFooter);

      // Bridge Dock for b1_end
      const dock = htmlEl("div", { class: "v10-card sp-v10-bridge-dock" });
      const dockLabel = htmlEl("span", { style: "font-weight:800;font-size:17px;color:var(--v-ink);" }, "Matriks 4 Golongan:");
      const dockChips = ["Prefiks ✓", "Infiks", "Sufiks ✓", "Konfiks"].map((txt, idx) =>
        htmlEl("span", { class: `sp-v10-mini-chip ${idx === 0 || idx === 2 ? "is-correct" : ""}` }, txt)
      );
      const dockPtr = htmlEl("span", { class: "sp-v10-pill is-correct" }, "Tabel Rujukan di Bawah ↓");
      dock.append(dockLabel, ...dockChips, dockPtr);
      gsap.set(dock, { autoAlpha: 0, y: 12 });
      body.appendChild(dock);

      // Choreography
      const tKan = at("Akhiran kan dipakai", 1, -0.15, "b1_sub3");
      dirGrid.revealSlot(masterTl, 0, tKan, 0.34);
      masterTl.call(() => dirGrid.slots[0].classList.add("is-active-accent"), null, tKan);
      drawSvgStroke(masterTl, trajArc, tKan + 0.25, 0.58);
      drawSvgStroke(masterTl, trajTip, tKan + 0.7, 0.25);

      const tMove = at("bergerak pindah", 1, -0.12, "b1_sub3");
      masterTl.to(crate, { x: 144, y: -4, duration: 1.1, ease: "power2.inOut" }, tMove);

      const tMenugaskan = at("menugaskan proyek", 1, -0.15, "b1_sub3");
      vocalHighlight(masterTl, kanEx, tMenugaskan + 0.05, tMenugaskan + 1.0);

      const tI = at("Sebaliknya akhiran i", 1, -0.15, "b1_sub3");
      masterTl.call(() => {
        dirGrid.slots[0].classList.remove("is-active-accent");
        dirGrid.slots[1].classList.add("is-active-correct");
      }, null, tI);
      dirGrid.dimSlot(masterTl, 0, tI, 0.48);
      dirGrid.revealSlot(masterTl, 1, tI, 0.34);
      drawSvgStroke(masterTl, ringOut, tI + 0.18, 0.45);
      drawSvgStroke(masterTl, ringMid, tI + 0.28, 0.42);
      drawSvgStroke(masterTl, ringIn, tI + 0.38, 0.4);

      const tSasaran = at("sebagai sasaran penerima", 1, -0.12, "b1_sub3");
      drawSvgStroke(masterTl, aimLine, tSasaran, 0.42);
      drawSvgStroke(masterTl, aimTip, tSasaran + 0.3, 0.24);
      masterTl
        .to(bullseye, { scale: 1.05, transformOrigin: "386px 90px", duration: 0.28 }, tSasaran + 0.34)
        .to(bullseye, { scale: 1.0, duration: 0.32 }, tSasaran + 0.64);

      const tMenugasi = at("menugasi relawan", 1, -0.15, "b1_sub3");
      vocalHighlight(masterTl, iEx, tMenugasi + 0.05, tMenugasi + 1.0, { tone: "correct" });

      // Bridge dock in b1_end
      const tMatriks = at("Matriks lengkap", 1, -0.15, "b1_end");
      dirGrid.restoreAll(masterTl, tMatriks);
      masterTl.call(() => {
        dirGrid.slots.forEach((s) => s.classList.remove("is-active-accent", "is-active-correct"));
      }, null, tMatriks);
      masterTl.to(dock, { autoAlpha: 1, y: 0, duration: 0.36, ease: "power2.out" }, tMatriks);
      ["prefiks", "infiks", "sufiks", "konfiks"].forEach((w, idx) => {
        const tw = at(w, 1, -0.1, "b1_end");
        vocalHighlight(masterTl, dockChips[idx], tw, tw + 0.5, { tone: idx === 0 || idx === 2 ? "correct" : "accent" });
      });
      const tBawah = at("di tabel rujukan bawah layar", 1, -0.15, "b1_end");
      vocalHighlight(masterTl, dockPtr, tBawah, bEnd1.end, { tone: "correct" });
      masterTl
        .to(dockPtr, { y: 4, duration: 0.35, ease: "sine.inOut" }, tBawah + 0.2)
        .to(dockPtr, { y: 0, duration: 0.35, ease: "sine.inOut" }, tBawah + 0.55);
    })();

    // =========================================================================
    // BABAK 2 STINGER
    // =========================================================================
    makeStinger(
      "v10-stinger-b2",
      "BABAK 2 • WORKED EXAMPLE",
      "Bedah Kalimat Multi-Cacat (3 Imbuhan)",
      blk("b1_end").end + 0.12,
      blk("b2_setup").start - 0.15
    );

    // =========================================================================
    // STAGE 03: BEDAH KALIMAT / WORKED EXAMPLE (b2_setup .. b2_end)
    // Editorial Paper Card + Smooth Layered Magnifier + Zero Slot Scale Collision
    // =========================================================================
    (function buildStage03Surgery() {
      const bSetup = blk("b2_setup");
      const bEnd2 = blk("b2_end");
      const stg = makeStage("v10-stage-03-surg", bSetup.start - 0.2, bEnd2.end + 0.05);

      const head = htmlEl("div", { class: "sp-v10-head" });
      const titleEl = htmlEl("h2", { class: "sp-v10-title" }, "Bedah Kalimat Bergaya Ujian (3 Cacat)");
      const badgeEl = htmlEl("span", { class: "sp-v10-pill is-danger" }, "3 CACAT IMBUHAN");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);

      const wrap = htmlEl("div", { class: "sp-v10-surg-wrap" });
      stg.appendChild(wrap);

      // Diagnostic Magnifying Lens Rail SVG (layered duotone lens)
      const railDiv = htmlEl("div", { class: "sp-v10-surg-rail" });
      const railSvg = svgEl("svg", { viewBox: "0 0 1180 70", "aria-hidden": "true" });
      railSvg.appendChild(
        svgEl("line", { x1: 24, y1: 58, x2: 1156, y2: 58, stroke: "var(--v-border)", "stroke-width": 2.5, "stroke-dasharray": "6 5" })
      );
      const lensGrp = svgEl("g", { "data-part": "surgical-lens" });
      lensGrp.append(
        svgEl("circle", { cx: 28, cy: 26, r: 19, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 3.5 }),
        svgEl("path", { d: "M19 19 A11 11 0 0 1 32 16", fill: "none", stroke: "var(--v-surface)", "stroke-width": 2.5, "stroke-linecap": "round" }),
        svgEl("line", { x1: 42, y1: 40, x2: 58, y2: 55, stroke: "var(--v-accent)", "stroke-width": 5, "stroke-linecap": "round" }),
        svgEl("rect", { x: 68, y: 11, width: 196, height: 34, rx: 17, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 2 }),
        svgEl("text", { x: 166, y: 34, "text-anchor": "middle", "font-size": 16, "font-weight": 800, fill: "var(--v-accent)" }, "RADAR AFIKSASI")
      );
      gsap.set(lensGrp, { x: 60, autoAlpha: 0 });
      railSvg.appendChild(lensGrp);
      railDiv.appendChild(railSvg);
      wrap.appendChild(railDiv);

      const sentBox = htmlEl("div", { class: "v10-card sp-v10-surg-sentence" });
      wrap.appendChild(sentBox);

      const setupTokens = [
        { phrase: "Pemandangan", text: "Pemandangan" },
        { phrase: "alam", text: "alam" },
        { phrase: "yang", text: "yang" },
        { phrase: "mempesona", text: "mempesona", defectId: "d1", good: "memesona" },
        { phrase: "tidak", text: "tidak" },
        { phrase: "mempengaruhi", text: "mempengaruhi", defectId: "d2", good: "memengaruhi" },
        { phrase: "niat", text: "niat" },
        { phrase: "panitia", text: "panitia" },
        { phrase: "saat", text: "saat" },
        { phrase: "menugaskan", text: "menugaskan", defectId: "d3", good: "menugasi" },
        { phrase: "relawan", text: "relawan", isPartner: "d3" },
        { phrase: "menuju", text: "menuju" },
        { phrase: "posko", text: "posko." },
      ];

      const setupSpans = sentenceSpans(
        "Pemandangan alam yang mempesona tidak mempengaruhi niat panitia saat menugaskan relawan menuju posko",
        1,
        "b2_setup"
      );
      const tokenNodes = [];
      const defectRefs = {};

      setupTokens.forEach((tk, idx) => {
        const sp = setupSpans[idx] || span(tk.phrase, 1, "b2_setup");
        if (tk.defectId) {
          const slot = htmlEl("span", { class: "sp-v10-surg-slot", id: `surg-${tk.defectId}` });
          const bad = htmlEl("span", { class: "sp-v10-surg-bad" }, tk.text);
          const strike = htmlEl("span", { class: "sp-v10-surg-strike" });
          gsap.set(strike, { scaleX: 0 });
          bad.appendChild(strike);

          const good = htmlEl("span", { class: "sp-v10-surg-good" }, tk.good);
          gsap.set(good, { autoAlpha: 0, maxWidth: 0, paddingLeft: 0, paddingRight: 0, borderWidth: 0 });

          slot.append(bad, good);
          sentBox.appendChild(slot);
          gsap.set(slot, { autoAlpha: 0 });
          masterTl.to(slot, { autoAlpha: 1, duration: 0.25 }, Math.max(0, sp.start - 0.15));
          tokenNodes.push(slot);
          defectRefs[tk.defectId] = { slot, bad, strike, good };
        } else {
          const wWrap = htmlEl("span", { class: "sp-ink-word" });
          const wInner = htmlEl("span", { class: "sp-ink-glyphs" }, tk.text);
          const wNib = htmlEl("span", { class: "sp-ink-nib", "aria-hidden": "true" });
          wWrap.append(wInner, wNib);
          sentBox.appendChild(wWrap);
          const wStart = Math.max(0, sp.start - 0.14);
          const wDur = Math.max(0.18, Math.min(0.42, sp.end - sp.start + 0.1));
          gsap.set(wInner, { clipPath: "inset(0 100% 0 0)", opacity: 0 });
          gsap.set(wNib, { autoAlpha: 0, left: "0%" });
          masterTl
            .set(wInner, { opacity: 1 }, wStart)
            .fromTo(wInner, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: wDur, ease: "power1.out" }, wStart)
            .set(wNib, { autoAlpha: 1, left: "0%" }, wStart)
            .to(wNib, { left: "100%", duration: wDur, ease: "power1.out" }, wStart)
            .set(wNib, { autoAlpha: 0 }, wStart + wDur + 0.02);
          tokenNodes.push(wWrap);
          if (tk.isPartner) defectRefs[`${tk.isPartner}_partner`] = wWrap;
        }
        if (idx < setupTokens.length - 1) {
          sentBox.appendChild(document.createTextNode(" "));
        }
      });

      const insp = htmlEl("div", { class: "v10-card sp-v10-inspector" });
      wrap.appendChild(insp);

      function makeInspPane(id, leftNodes, rightText, tone = "accent") {
        const pane = htmlEl("div", { id, class: "sp-v10-insp-pane" });
        const left = htmlEl("div", { style: "display:flex;align-items:center;gap:10px;flex-wrap:wrap;" });
        leftNodes.forEach((n) => left.appendChild(n));
        const pill = htmlEl("span", {
          class: `sp-v10-pill ${tone === "correct" ? "is-correct" : ""}`,
          style: "font-size:17px;padding:7px 16px;",
        }, rightText);
        pane.append(left, pill);
        gsap.set(pane, { autoAlpha: 0, x: 18 });
        insp.appendChild(pane);
        return { pane, pill };
      }

      const d1Me = htmlEl("span", { class: "v10-tile is-affix" }, "meN-");
      const d1P = htmlEl("span", { class: "v10-tile is-danger" }, "p");
      const d1E = htmlEl("span", { class: "v10-tile is-affix" }, "e");
      const d1Sona = htmlEl("span", { class: "v10-tile" }, "sona");
      const d1Out = htmlEl("span", { class: "v10-tile is-correct" }, "memesona");
      const pane1 = makeInspPane(
        "insp-p1",
        [d1Me, d1P, d1E, d1Sona, htmlEl("span", { style: "font-weight:800;font-size:22px;" }, "➔"), d1Out],
        "p + e (vokal) → luluh"
      );

      const d2Fake = htmlEl("span", { class: "v10-tile is-danger", style: "text-decoration:line-through;" }, "per-");
      const d2Root = htmlEl("span", { class: "v10-tile is-affix" }, "pengaruh (p + e)");
      const d2Out = htmlEl("span", { class: "v10-tile is-correct" }, "memengaruhi");
      const pane2 = makeInspPane(
        "insp-p2",
        [d2Fake, d2Root, htmlEl("span", { style: "font-weight:800;font-size:22px;" }, "➔"), d2Out],
        "Kata dasar pengaruh → luluh"
      );

      const d3Kan = htmlEl("span", { class: "v10-tile is-danger" }, "menugaskan");
      const d3I = htmlEl("span", { class: "v10-tile is-correct" }, "menugasi");
      const d3Target = htmlEl("span", { class: "v10-tile is-affix" }, "◎ relawan (sasaran diam)");
      const pane3 = makeInspPane(
        "insp-p3",
        [d3Kan, htmlEl("span", { style: "font-weight:800;font-size:22px;" }, "➔"), d3I, d3Target],
        "Objek penerima diam → -i"
      );

      const pane4 = makeInspPane(
        "insp-p4",
        [
          htmlEl("span", { class: "v10-tile is-correct" }, "memesona"),
          htmlEl("span", { class: "v10-tile is-correct" }, "memengaruhi"),
          htmlEl("span", { class: "v10-tile is-correct" }, "menugasi relawan"),
        ],
        "✓ 100% BAKU AFIKSASI",
        "correct"
      );

      writeText(masterTl, titleEl, bSetup.start, { duration: 0.9 });
      masterTl.to(lensGrp, { autoAlpha: 1, duration: 0.3 }, at("tiga cacat imbuhan", 1, -0.1, "b2_setup"));
      const tKeliru = at("keliru", 1, -0.15, "b2_setup");
      masterTl.to([defectRefs.d1.bad, defectRefs.d2.bad, defectRefs.d3.bad], { y: -3, duration: 0.22, stagger: 0.12 }, tKeliru)
        .to([defectRefs.d1.bad, defectRefs.d2.bad, defectRefs.d3.bad], { y: 0, duration: 0.22, stagger: 0.12 }, tKeliru + 0.25);

      // Step 1: mempesona -> memesona (dynamic pause-fill from word spans, 0px scale collision!)
      const tS1 = at("Cacat pertama", 1, -0.15, "b2_step1");
      const nonD1 = tokenNodes.filter((n) => n !== defectRefs.d1.slot);
      masterTl.to(nonD1, { opacity: 0.26, duration: 0.28 }, tS1);
      masterTl.to(defectRefs.d1.slot, { opacity: 1, duration: 0.28 }, tS1);
      masterTl.call(() => defectRefs.d1.slot.classList.add("is-spot-danger"), null, tS1);
      masterTl.to(lensGrp, { x: 390, duration: 0.55, ease: "power2.inOut" }, tS1);
      masterTl.to(pane1.pane, { autoAlpha: 1, x: 0, duration: 0.32 }, tS1 + 0.55);

      const tAwalEnd = span("awal.", 1, "b2_step1").end;
      const tKataStart = span("Kata dasarnya", 1, "b2_step1").start;
      if (tKataStart - tAwalEnd > 1.2) {
        const gapMid = (tAwalEnd + tKataStart) * 0.5;
        vocalHighlight(masterTl, d1P, tAwalEnd + 0.15, gapMid, { tone: "danger" });
        vocalHighlight(masterTl, d1E, gapMid + 0.05, tKataStart - 0.15);
      }

      const tVokal1 = at("vokal e", 1, -0.12, "b2_step1");
      masterTl.to(d1E, { y: -3, duration: 0.24 }, tVokal1).to(d1E, { y: 0, duration: 0.24 }, tVokal1 + 0.26);
      const tLuluhS1 = at("fonem pe wajib luluh", 1, -0.12, "b2_step1");
      masterTl.to(d1P, { opacity: 0.2, scale: 0.72, duration: 0.32 }, tLuluhS1);
      const tFix1 = at("Jadi mempesona berubah", 1, -0.1, "b2_step1");
      masterTl.to(defectRefs.d1.strike, { scaleX: 1, duration: 0.28, ease: "power2.out" }, tFix1);
      const tMemesona1 = at("menjadi memesona", 1, -0.12, "b2_step1");
      masterTl.call(() => {
        defectRefs.d1.slot.classList.remove("is-spot-danger");
        defectRefs.d1.slot.classList.add("is-spot-correct");
      }, null, tMemesona1);
      masterTl.to(defectRefs.d1.bad, { opacity: 0.35, duration: 0.2 }, tMemesona1);
      masterTl.to(
        defectRefs.d1.good,
        { autoAlpha: 1, maxWidth: 260, paddingLeft: 10, paddingRight: 10, borderWidth: 1.5, duration: 0.35, ease: "power3.out" },
        tMemesona1
      );

      // Step 2: mempengaruhi -> memengaruhi
      const tS2 = at("Cacat kedua", 1, -0.15, "b2_step2");
      const nonD2 = tokenNodes.filter((n) => n !== defectRefs.d2.slot);
      masterTl.call(() => {
        defectRefs.d1.slot.classList.remove("is-spot-correct");
        defectRefs.d2.slot.classList.add("is-spot-danger");
      }, null, tS2);
      masterTl.to(pane1.pane, { autoAlpha: 0, duration: 0.22 }, tS2);
      masterTl.to(nonD2, { opacity: 0.26, duration: 0.28 }, tS2);
      masterTl.to(defectRefs.d2.slot, { opacity: 1, duration: 0.28 }, tS2);
      masterTl.to(lensGrp, { x: 740, duration: 0.55, ease: "power2.inOut" }, tS2);
      masterTl.to(pane2.pane, { autoAlpha: 1, x: 0, duration: 0.32 }, tS2 + 0.4);
      vocalHighlight(masterTl, d2Fake, at("bukanlah awalan per", 1, -0.1, "b2_step2"), at("melainkan", 1, 0, "b2_step2"), { tone: "danger" });
      vocalHighlight(masterTl, d2Root, at("kata dasar pengaruh", 1, -0.1, "b2_step2"), at("Karena huruf", 1, 0, "b2_step2"));
      const tFix2 = at("huruf pe wajib luluh", 1, -0.1, "b2_step2");
      masterTl.to(defectRefs.d2.strike, { scaleX: 1, duration: 0.28 }, tFix2);
      const tMemeng2 = at("menjadi memengaruhi", 1, -0.12, "b2_step2");
      masterTl.call(() => {
        defectRefs.d2.slot.classList.remove("is-spot-danger");
        defectRefs.d2.slot.classList.add("is-spot-correct");
      }, null, tMemeng2);
      masterTl.to(defectRefs.d2.bad, { opacity: 0.35, duration: 0.2 }, tMemeng2);
      masterTl.to(
        defectRefs.d2.good,
        { autoAlpha: 1, maxWidth: 280, paddingLeft: 10, paddingRight: 10, borderWidth: 1.5, duration: 0.35, ease: "power3.out" },
        tMemeng2
      );

      // Step 3: menugaskan relawan -> menugasi relawan
      const tS3 = at("Cacat ketiga", 1, -0.15, "b2_step3");
      const nonD3 = tokenNodes.filter((n) => n !== defectRefs.d3.slot && n !== defectRefs.d3_partner);
      masterTl.call(() => {
        defectRefs.d2.slot.classList.remove("is-spot-correct");
        defectRefs.d3.slot.classList.add("is-spot-danger");
      }, null, tS3);
      masterTl.to(pane2.pane, { autoAlpha: 0, duration: 0.22 }, tS3);
      masterTl.to(nonD3, { opacity: 0.26, duration: 0.28 }, tS3);
      masterTl.to([defectRefs.d3.slot, defectRefs.d3_partner], { opacity: 1, duration: 0.28 }, tS3);
      masterTl.to(lensGrp, { x: 250, duration: 0.55, ease: "power2.inOut" }, tS3);
      masterTl.to(pane3.pane, { autoAlpha: 1, x: 0, duration: 0.32 }, tS3 + 0.4);
      vocalHighlight(masterTl, d3Target, at("orang penerima tugas", 1, -0.1, "b2_step3"), at("Maka akhiran", 1, 0, "b2_step3"));
      const tFix3 = at("wajib diganti akhiran i", 1, -0.1, "b2_step3");
      masterTl.to(defectRefs.d3.strike, { scaleX: 1, duration: 0.28 }, tFix3);
      const tMenugasi3 = at("menjadi menugasi relawan", 1, -0.12, "b2_step3");
      masterTl.call(() => {
        defectRefs.d3.slot.classList.remove("is-spot-danger");
        defectRefs.d3.slot.classList.add("is-spot-correct");
      }, null, tMenugasi3);
      masterTl.to(defectRefs.d3.bad, { opacity: 0.35, duration: 0.2 }, tMenugasi3);
      masterTl.to(
        defectRefs.d3.good,
        { autoAlpha: 1, maxWidth: 240, paddingLeft: 10, paddingRight: 10, borderWidth: 1.5, duration: 0.35, ease: "power3.out" },
        tMenugasi3
      );

      // End clean reading sweep
      const tClean = at("Setelah disunting tuntas", 1, -0.15, "b2_end");
      masterTl.call(() => {
        [defectRefs.d1.slot, defectRefs.d2.slot, defectRefs.d3.slot].forEach((sl) =>
          sl.classList.remove("is-spot-danger", "is-spot-correct")
        );
        badgeEl.textContent = "✓ 100% BAKU";
        badgeEl.className = "sp-v10-pill is-correct";
      }, null, tClean);
      masterTl.to(pane3.pane, { autoAlpha: 0, duration: 0.2 }, tClean);
      masterTl.to(pane4.pane, { autoAlpha: 1, x: 0, duration: 0.32 }, tClean + 0.15);
      masterTl.to(tokenNodes, { opacity: 1, duration: 0.32 }, tClean);
      masterTl.to(lensGrp, { autoAlpha: 0, duration: 0.25 }, tClean);
      [
        { ph: "memesona", el: defectRefs.d1.good },
        { ph: "memengaruhi", el: defectRefs.d2.good },
        { ph: "menugasi", el: defectRefs.d3.good },
      ].forEach((item) => {
        const sp = span(item.ph, 1, "b2_end");
        vocalHighlight(masterTl, item.el, sp.start, sp.end + 0.25, { tone: "correct" });
      });
    })();

    // =========================================================================
    // BABAK 3 STINGER
    // =========================================================================
    makeStinger(
      "v10-stinger-b3",
      "BABAK 3 • RADAR JEBAKAN",
      "Bandingkan Sejajar: Salah ❌ vs Benar ✅",
      blk("b2_end").end + 0.12,
      blk("b3_wrong1").start - 0.15
    );

    // =========================================================================
    // STAGE 04: RADAR JEBAKAN (b3_wrong1 .. b3_end)
    // Sharp Duotone Fox vs Swap+Sprout, Layered Open Book vs Faceted Magnifier+Shield
    // =========================================================================
    (function buildStage04Traps() {
      const bW1 = blk("b3_wrong1");
      const bR1 = blk("b3_right1");
      const bW2 = blk("b3_wrong2");
      const bR2 = blk("b3_right2");
      const bEnd3 = blk("b3_end");
      const stg = makeStage("v10-stage-04-traps", bW1.start - 0.2, bEnd3.end + 0.05);

      const head = htmlEl("div", { class: "sp-v10-head" });
      const titleEl = htmlEl("h2", { class: "sp-v10-title" }, "Radar Jebakan: Bandingkan Sejajar");
      const badgeEl = htmlEl("span", { class: "sp-v10-pill is-danger" }, "JEBAKAN 1 / 2");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);

      const trapStage = htmlEl("div", { class: "sp-v10-trap-stage" });
      stg.appendChild(trapStage);

      // --- PAIR 1: Duotone Geometric Fox ('rubah' ❌) vs Swap Arrows + Sprout ('ubah' ✅) ---
      const p1Pane = htmlEl("div", { id: "trap-pane-1", class: "sp-v10-trap-pane" });
      const p1Art = htmlEl("div", { class: "v10-card sp-v10-trap-art" });
      const svgFox = svgEl("svg", { viewBox: "0 0 300 340", "aria-hidden": "true" });

      const foxGrp = svgEl("g", { "data-part": "fox-rubah" });
      foxGrp.append(
        // Soft backdrop circle
        svgEl("circle", { cx: 150, cy: 86, r: 72, fill: "var(--v-danger-bg)", "fill-opacity": "0.55" }),
        // Ears (outer + inner facet)
        svgEl("polygon", { points: "86,74 106,18 140,62", fill: "var(--v-danger-bg)", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linejoin": "round" }),
        svgEl("polygon", { points: "98,68 109,34 128,60", fill: "var(--v-danger)", "fill-opacity": "0.28" }),
        svgEl("polygon", { points: "214,74 194,18 160,62", fill: "var(--v-danger-bg)", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linejoin": "round" }),
        svgEl("polygon", { points: "202,68 191,34 172,60", fill: "var(--v-danger)", "fill-opacity": "0.28" }),
        // Head polygon + cheek facets
        svgEl("polygon", { points: "84,72 216,72 150,144", fill: "var(--v-surface)", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linejoin": "round" }),
        svgEl("polygon", { points: "84,72 150,72 150,144", fill: "var(--v-danger-bg)", "fill-opacity": "0.35" }),
        svgEl("polygon", { points: "120,111 180,111 150,144", fill: "var(--v-surface-alt)" }),
        svgEl("circle", { cx: 126, cy: 93, r: 5.5, fill: "var(--v-ink)" }),
        svgEl("circle", { cx: 174, cy: 93, r: 5.5, fill: "var(--v-ink)" }),
        svgEl("circle", { cx: 150, cy: 138, r: 6.5, fill: "var(--v-danger)" }),
        svgEl("text", { x: 150, y: 176, "text-anchor": "middle", "font-size": 18, "font-weight": 800, fill: "var(--v-danger)" }, "rubah (hewan) ❌")
      );
      const foxCross = svgEl("path", { d: "M76 30 L224 146 M224 30 L76 146", fill: "none", stroke: "var(--v-danger)", "stroke-width": 5.5, "stroke-linecap": "round" });

      const ubahGrp = svgEl("g", { "data-part": "ubah-arrows" });
      ubahGrp.append(
        svgEl("rect", { x: 24, y: 204, width: 252, height: 112, rx: 18, fill: "var(--v-correct)", opacity: "0.22" }),
        svgEl("rect", { x: 24, y: 199, width: 252, height: 112, rx: 18, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.8 }),
        // Swap arrows
        svgEl("path", { d: "M64 234 H158 M146 222 L160 234 L146 246", fill: "none", stroke: "var(--v-correct)", "stroke-width": 4, "stroke-linecap": "round", "stroke-linejoin": "round" }),
        svgEl("path", { d: "M158 258 H64 M76 246 L62 258 L76 270", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round", opacity: "0.65" }),
        // Duotone Sprout
        svgEl("path", { d: "M212 268 V232", stroke: "var(--v-correct)", "stroke-width": 3.5, "stroke-linecap": "round" }),
        svgEl("path", { d: "M212 246 C212 224 236 218 242 212 C240 234 226 246 212 246 Z", fill: "var(--v-correct)" }),
        svgEl("path", { d: "M212 254 C212 238 192 232 186 228 C188 246 200 254 212 254 Z", fill: "var(--v-correct)", "fill-opacity": "0.55" }),
        svgEl("text", { x: 150, y: 294, "text-anchor": "middle", "font-size": 18, "font-weight": 800, fill: "var(--v-correct)" }, "ubah → mengubah ✅")
      );
      gsap.set(ubahGrp, { autoAlpha: 0, y: 10 });
      svgFox.append(foxGrp, foxCross, ubahGrp);
      p1Art.appendChild(svgFox);

      const p1Rows = reserveGrid(
        p1Pane,
        [
          { id: "trap1-wrong", className: "v10-card sp-v10-trap-card is-wrong" },
          { id: "trap1-right", className: "v10-card sp-v10-trap-card is-right" },
        ],
        { className: "sp-v10-trap-rows" }
      );
      p1Pane.insertBefore(p1Art, p1Pane.firstChild);
      trapStage.appendChild(p1Pane);

      const p1WBadge = htmlEl("span", { class: "sp-v10-pill is-danger", style: "align-self:flex-start;" }, "SALAH ❌");
      const p1WSent = htmlEl("div", { class: "sp-v10-trap-sent" });
      const p1WPills = htmlEl("div", { style: "display:flex;gap:8px;flex-wrap:wrap;" });
      const p1Bad1 = htmlEl("span", { class: "sp-v10-pill is-danger", style: "font-size:15px;" }, "merubah (bukan rubah)");
      const p1Bad2 = htmlEl("span", { class: "sp-v10-pill is-danger", style: "font-size:15px;" }, "mensukseskan (s+u luluh)");
      p1WPills.append(p1Bad1, p1Bad2);
      p1Rows.slots[0].append(p1WBadge, p1WSent, p1WPills);
      gsap.set(p1WPills, { autoAlpha: 0 });

      const p1RBadge = htmlEl("span", { class: "sp-v10-pill is-correct", style: "align-self:flex-start;" }, "BENAR ✅");
      const p1RSent = htmlEl("div", { class: "sp-v10-trap-sent" });
      const p1RPills = htmlEl("div", { style: "display:flex;gap:8px;flex-wrap:wrap;" });
      const p1Good1 = htmlEl("span", { class: "sp-v10-pill is-correct", style: "font-size:15px;" }, "ubah → mengubah");
      const p1Good2 = htmlEl("span", { class: "sp-v10-pill is-correct", style: "font-size:15px;" }, "s + u → menyukseskan");
      p1RPills.append(p1Good1, p1Good2);
      p1Rows.slots[1].append(p1RBadge, p1RSent, p1RPills);

      // Pair 1 sync
      writeText(masterTl, titleEl, bW1.start, { duration: 0.7 });
      p1Rows.revealSlot(masterTl, 0, at("Warga desa", 1, -0.15, "b3_wrong1"), 0.3);
      const w1Raw = ["Warga", "desa", "berupaya", "merubah", "pola", "tanam", "untuk", "mensukseskan", "program", "ketahanan", "pangan", "tahun", "ini"];
      const w1Spans = sentenceSpans(w1Raw.join(" "), 1, "b3_wrong1");
      const w1Words = w1Raw.map((w, idx) => {
        const sp = w1Spans[idx] || span(w, 1, "b3_wrong1");
        return {
          text: w === "ini" ? "ini." : w,
          start: sp.start,
          end: sp.end,
          vocalMark: w === "merubah" || w === "mensukseskan",
          className: w === "merubah" || w === "mensukseskan" ? "is-tone-danger" : "",
        };
      });
      writeWordSequence(masterTl, p1WSent, w1Words);
      drawSvgStroke(masterTl, foxCross, at("kata dasarnya rubah", 1, -0.1, "b3_wrong1"), 0.45);
      masterTl.to(p1WPills, { autoAlpha: 1, duration: 0.25 }, at("kata dasarnya rubah", 1, -0.1, "b3_wrong1"));
      vocalHighlight(masterTl, p1Bad2, at("dan es pada sukses", 1, -0.1, "b3_wrong1"), at("BUKAN", 1, 0.4, "b3_wrong1"), { tone: "danger" });

      const tR1 = bR1.start;
      p1Rows.revealSlot(masterTl, 1, tR1, 0.32);
      masterTl.to(ubahGrp, { autoAlpha: 1, y: 0, duration: 0.36 }, tR1);
      vocalHighlight(masterTl, p1Good1, at("WAJIB menjadi mengubah", 1, -0.1, "b3_right1"), at("dan es diikuti", 1, 0, "b3_right1"), { tone: "correct" });
      vocalHighlight(masterTl, p1Good2, at("menyukseskan", 1, -0.1, "b3_right1"), at("Kalimat bakunya", 1, 0, "b3_right1"), { tone: "correct" });
      const r1Raw = ["Warga", "desa", "berupaya", "mengubah", "pola", "tanam", "untuk", "menyukseskan", "program", "ketahanan", "pangan", "tahun", "ini"];
      const r1Spans = sentenceSpans(r1Raw.join(" "), 1, "b3_right1");
      const r1Words = r1Raw.map((w, idx) => {
        const sp = r1Spans[idx] || span(w, w === "mengubah" || w === "menyukseskan" ? 2 : 1, "b3_right1");
        return {
          text: w === "ini" ? "ini." : w,
          start: sp.start,
          end: sp.end,
          vocalMark: w === "mengubah" || w === "menyukseskan",
          className: w === "mengubah" || w === "menyukseskan" ? "is-tone-correct" : "",
        };
      });
      writeWordSequence(masterTl, p1RSent, r1Words);

      // --- PAIR 2: Duotone Open Book ('mengaji' ❌) vs Faceted Magnifier + Shield ('mengkaji' ✅) ---
      const p2Pane = htmlEl("div", { id: "trap-pane-2", class: "sp-v10-trap-pane" });
      gsap.set(p2Pane, { autoAlpha: 0, x: 24 });
      const p2Art = htmlEl("div", { class: "v10-card sp-v10-trap-art" });
      const svgLab = svgEl("svg", { viewBox: "0 0 300 340", "aria-hidden": "true" });

      const bookGrp = svgEl("g", { "data-part": "book-mengaji" });
      bookGrp.append(
        svgEl("circle", { cx: 150, cy: 84, r: 66, fill: "var(--v-danger-bg)", "fill-opacity": "0.5" }),
        svgEl("path", { d: "M58 46 Q106 34 150 54 Q194 34 242 46 V128 Q194 116 150 134 Q106 116 58 128 Z", fill: "var(--v-surface)", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linejoin": "round" }),
        svgEl("path", { d: "M58 46 Q106 34 150 54 V134 Q106 116 58 128 Z", fill: "var(--v-danger-bg)", "fill-opacity": "0.45" }),
        svgEl("line", { x1: 150, y1: 54, x2: 150, y2: 134, stroke: "var(--v-danger)", "stroke-width": 3 }),
        // Bookmark ribbon + page lines
        svgEl("path", { d: "M172 44 V78 L180 71 L188 78 V41 Z", fill: "var(--v-danger)" }),
        svgEl("line", { x1: 76, y1: 72, x2: 132, y2: 76, stroke: "var(--v-danger)", "stroke-width": 2.5, "stroke-linecap": "round", opacity: "0.55" }),
        svgEl("line", { x1: 76, y1: 92, x2: 132, y2: 96, stroke: "var(--v-danger)", "stroke-width": 2.5, "stroke-linecap": "round", opacity: "0.55" }),
        svgEl("line", { x1: 76, y1: 112, x2: 118, y2: 115, stroke: "var(--v-danger)", "stroke-width": 2.5, "stroke-linecap": "round", opacity: "0.55" }),
        svgEl("text", { x: 150, y: 164, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-danger)" }, "mengaji = baca kitab ❌")
      );

      const labGrp = svgEl("g", { "data-part": "lab-mengkaji" });
      labGrp.append(
        svgEl("rect", { x: 20, y: 188, width: 260, height: 130, rx: 18, fill: "var(--v-correct)", opacity: "0.22" }),
        svgEl("rect", { x: 20, y: 183, width: 260, height: 130, rx: 18, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.8 }),
        // Faceted research magnifier
        svgEl("circle", { cx: 82, cy: 234, r: 24, fill: "var(--v-surface)", stroke: "var(--v-correct)", "stroke-width": 3.5 }),
        svgEl("path", { d: "M70 226 A14 14 0 0 1 88 220", fill: "none", stroke: "var(--v-correct)", "stroke-width": 2.5, "stroke-linecap": "round" }),
        svgEl("line", { x1: 100, y1: 252, x2: 120, y2: 272, stroke: "var(--v-correct)", "stroke-width": 5.5, "stroke-linecap": "round" })
      );
      const shieldPair2 = buildFacetedShieldSvg(178, 198, 66, 68, "per-");
      labGrp.appendChild(shieldPair2.g);
      labGrp.appendChild(
        svgEl("text", { x: 150, y: 298, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-correct)" }, "mengkaji + memperhatikan ✅")
      );
      gsap.set(labGrp, { autoAlpha: 0, y: 10 });
      svgLab.append(bookGrp, labGrp);
      p2Art.appendChild(svgLab);

      const p2Rows = reserveGrid(
        p2Pane,
        [
          { id: "trap2-wrong", className: "v10-card sp-v10-trap-card is-wrong" },
          { id: "trap2-right", className: "v10-card sp-v10-trap-card is-right" },
        ],
        { className: "sp-v10-trap-rows" }
      );
      p2Pane.insertBefore(p2Art, p2Pane.firstChild);
      trapStage.appendChild(p2Pane);

      const p2WBadge = htmlEl("span", { class: "sp-v10-pill is-danger", style: "align-self:flex-start;" }, "SALAH ❌");
      const p2WSent = htmlEl("div", { class: "sp-v10-trap-sent" });
      const p2WPills = htmlEl("div", { style: "display:flex;gap:8px;flex-wrap:wrap;" });
      const p2Bad1 = htmlEl("span", { class: "sp-v10-pill is-danger", style: "font-size:15px;" }, "mengaji (tertukar makna)");
      const p2Bad2 = htmlEl("span", { class: "sp-v10-pill is-danger", style: "font-size:15px;" }, "memerhatikan (per- hilang)");
      p2WPills.append(p2Bad1, p2Bad2);
      p2Rows.slots[0].append(p2WBadge, p2WSent, p2WPills);
      gsap.set(p2WPills, { autoAlpha: 0 });

      const p2RBadge = htmlEl("span", { class: "sp-v10-pill is-correct", style: "align-self:flex-start;" }, "BENAR ✅");
      const p2RSent = htmlEl("div", { class: "sp-v10-trap-sent" });
      const p2RPills = htmlEl("div", { style: "display:flex;gap:8px;flex-wrap:wrap;" });
      const p2Good1 = htmlEl("span", { class: "sp-v10-pill is-correct", style: "font-size:15px;" }, "mengkaji (menelaah)");
      const p2Good2 = htmlEl("span", { class: "sp-v10-pill is-correct", style: "font-size:15px;" }, "memperhatikan (per- utuh)");
      p2RPills.append(p2Good1, p2Good2);
      p2Rows.slots[1].append(p2RBadge, p2RSent, p2RPills);

      const tW2 = bW2.start;
      masterTl.to(p1Pane, { autoAlpha: 0, x: -24, duration: 0.28 }, tW2 - 0.15);
      masterTl.to(p2Pane, { autoAlpha: 1, x: 0, duration: 0.34, ease: "power3.out" }, tW2);
      masterTl.call(() => { badgeEl.textContent = "JEBAKAN 2 / 2"; }, null, tW2);

      p2Rows.revealSlot(masterTl, 0, at("Tim peneliti", 1, -0.15, "b3_wrong2"), 0.3);
      const w2Raw = ["Tim", "peneliti", "sedang", "mengaji", "dampak", "polusi", "udara", "sambil", "memerhatikan", "kesehatan", "warga", "sekitar", "pabrik"];
      const w2Spans = sentenceSpans(w2Raw.join(" "), 1, "b3_wrong2");
      const w2Words = w2Raw.map((w, idx) => {
        const sp = w2Spans[idx] || span(w, 1, "b3_wrong2");
        return {
          text: w === "pabrik" ? "pabrik." : w,
          start: sp.start,
          end: sp.end,
          vocalMark: w === "mengaji" || w === "memerhatikan",
          className: w === "mengaji" || w === "memerhatikan" ? "is-tone-danger" : "",
        };
      });
      writeWordSequence(masterTl, p2WSent, w2Words);
      masterTl.to(p2WPills, { autoAlpha: 1, duration: 0.25 }, at("Makna menelaah", 1, -0.1, "b3_wrong2"));
      vocalHighlight(masterTl, p2Bad1, at("Makna menelaah", 1, -0.1, "b3_wrong2"), at("awalan per", 1, 0, "b3_wrong2"), { tone: "danger" });
      vocalHighlight(masterTl, p2Bad2, at("SALAH", 1, -0.2, "b3_wrong2"), bW2.end + 0.1, { tone: "danger" });

      const tR2 = bR2.start;
      p2Rows.revealSlot(masterTl, 1, tR2, 0.32);
      masterTl.to(labGrp, { autoAlpha: 1, y: 0, duration: 0.36 }, tR2);
      vocalHighlight(masterTl, p2Good1, at("mengkaji", 1, -0.1, "b3_right2"), at("dan awalan per", 1, 0, "b3_right2"), { tone: "correct" });
      vocalHighlight(masterTl, p2Good2, at("memperhatikan", 1, -0.1, "b3_right2"), at("Kalimat tepatnya", 1, 0, "b3_right2"), { tone: "correct" });
      const r2Raw = ["Tim", "peneliti", "sedang", "mengkaji", "dampak", "polusi", "udara", "sambil", "memperhatikan", "kesehatan", "warga", "sekitar", "pabrik"];
      const r2Spans = sentenceSpans(r2Raw.join(" "), 1, "b3_right2");
      const r2Words = r2Raw.map((w, idx) => {
        const sp = r2Spans[idx] || span(w, w === "mengkaji" || w === "memperhatikan" ? 2 : 1, "b3_right2");
        return {
          text: w === "pabrik" ? "pabrik." : w,
          start: sp.start,
          end: sp.end,
          vocalMark: w === "mengkaji" || w === "memperhatikan",
          className: w === "mengkaji" || w === "memperhatikan" ? "is-tone-correct" : "",
        };
      });
      writeWordSequence(masterTl, p2RSent, r2Words);

      // --- B3_END: 3-STEP SCANNER STRIP (Proportional Tactile Cards) ---
      const trikPane = htmlEl("div", { id: "trap-pane-trik", class: "sp-v10-trik-wrap" });
      gsap.set(trikPane, { autoAlpha: 0, y: 16 });
      const trikGrid = reserveGrid(
        trikPane,
        [
          { id: "trik-1", className: "v10-card sp-v10-trik-card" },
          { id: "trik-2", className: "v10-card sp-v10-trik-card" },
          { id: "trik-3", className: "v10-card sp-v10-trik-card" },
        ],
        { className: "sp-v10-trik-grid" }
      );
      trapStage.appendChild(trikPane);

      const trikSpecs = [
        {
          tag: "LANGKAH 1",
          title: "Kupas Imbuhan → Kata Dasar Murni",
          sub: "Pisahkan meN-, per-, -kan, -i dulu",
          phrase: "Lepas imbuhan",
          buildIcon: () => {
            const s = svgEl("svg", { viewBox: "0 0 140 90", width: "140", height: "90", "aria-hidden": "true" });
            s.append(
              svgEl("rect", { x: 8, y: 12, width: 124, height: 66, rx: 16, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2 })
            );
            const p = svgEl("path", { d: "M34 45 L54 25 M34 45 L54 65 M106 45 L86 25 M106 45 L86 65", fill: "none", stroke: "var(--v-accent)", "stroke-width": 4.5, "stroke-linecap": "round", "stroke-linejoin": "round" });
            s.appendChild(p);
            return { s, p };
          },
        },
        {
          tag: "LANGKAH 2",
          title: "Cek Huruf ke-2 (Vokal / Konsonan)",
          sub: "Vokal → luluh; gugus rangkap → utuh",
          phrase: "cek huruf kedua",
          buildIcon: () => {
            const s = svgEl("svg", { viewBox: "0 0 140 90", width: "140", height: "90", "aria-hidden": "true" });
            s.append(
              svgEl("rect", { x: 8, y: 12, width: 124, height: 66, rx: 16, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2 })
            );
            const p = svgEl("path", { d: "M60 42 m-19 0 a19 19 0 1 0 38 0 a19 19 0 1 0 -38 0 M75 56 L94 74", fill: "none", stroke: "var(--v-accent)", "stroke-width": 4.5, "stroke-linecap": "round" });
            s.appendChild(p);
            return { s, p };
          },
        },
        {
          tag: "LANGKAH 3",
          title: "Tentukan Arah Gerak Objek (-kan / -i)",
          sub: "Bergerak → -kan; sasaran diam → -i",
          phrase: "tentukan arah gerak",
          buildIcon: () => {
            const s = svgEl("svg", { viewBox: "0 0 140 90", width: "140", height: "90", "aria-hidden": "true" });
            s.append(
              svgEl("rect", { x: 8, y: 12, width: 124, height: 66, rx: 16, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2 })
            );
            const p = svgEl("path", { d: "M28 45 H108 M92 31 L110 45 L92 59", fill: "none", stroke: "var(--v-correct)", "stroke-width": 4.5, "stroke-linecap": "round", "stroke-linejoin": "round" });
            s.appendChild(p);
            return { s, p };
          },
        },
      ];
      trikSpecs.forEach((ts, idx) => {
        const sTag = htmlEl("span", { class: "sp-v10-pill" }, ts.tag);
        const iconObj = ts.buildIcon();
        const sTitle = htmlEl("div", { style: "font-size:23px;font-weight:800;color:var(--v-ink);line-height:1.28;" }, ts.title);
        const sSub = htmlEl("div", { style: "font-size:17px;font-weight:600;color:var(--v-muted);line-height:1.35;" }, ts.sub);
        trikGrid.slots[idx].append(sTag, iconObj.s, sTitle, sSub);

        const tStep = at(ts.phrase, 1, -0.15, "b3_end");
        trikGrid.revealSlot(masterTl, idx, tStep, 0.3);
        masterTl.call(() => trikGrid.slots[idx].classList.add("is-active-accent"), null, tStep);
        if (idx > 0) {
          masterTl.call(() => trikGrid.slots[idx - 1].classList.remove("is-active-accent"), null, tStep);
        }
        drawSvgStroke(masterTl, iconObj.p, tStep + 0.06, 0.42);
        writeText(masterTl, sTitle, tStep + 0.08, { duration: 0.7 });
      });

      masterTl.to(p2Pane, { autoAlpha: 0, x: -24, duration: 0.28 }, bEnd3.start - 0.18);
      masterTl.to(trikPane, { autoAlpha: 1, y: 0, duration: 0.34 }, bEnd3.start);
      masterTl.call(() => {
        badgeEl.textContent = "TRIK UJI 3 DETIK";
        badgeEl.className = "sp-v10-pill is-correct";
      }, null, bEnd3.start);
    })();

    // =========================================================================
    // BABAK 4 STINGER
    // =========================================================================
    makeStinger(
      "v10-stinger-b4",
      "BABAK 4 • KUIS INTERAKTIF",
      "Uji 3 Titik Baru + Pembahasan Kunci",
      blk("b3_end").end + 0.12,
      blk("b4_premise").start - 0.15
    );

    // =========================================================================
    // STAGE 05: KUIS INTERAKTIF & JANGKAR MEMORI (b4_premise .. b4_anchor)
    // =========================================================================
    const bPrem = blk("b4_premise");
    const bCue = blk("b4_cue");
    const bRev = blk("b4_reveal");
    const bAnc = blk("b4_anchor");

    const quizStage = makeStage("v10-stage-05-quiz", bPrem.start - 0.2, bAnc.start - 0.35);

    // Left Custom SVG Checklist Panel (x: 48..452 inside virtual stage)
    const leftPanel = htmlEl("div", { class: "v10-card sp-v10-quiz-left" });
    const qSvg = svgEl("svg", { viewBox: "0 0 384 464", "aria-hidden": "true" });
    qSvg.appendChild(svgEl("rect", { x: 16, y: 14, width: 196, height: 36, rx: 18, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 1.5 }));
    qSvg.appendChild(svgEl("text", { x: 114, y: 38, "text-anchor": "middle", "font-size": 16, "font-weight": 800, fill: "var(--v-accent)" }, "3 TITIK UJI KUIS"));

    function makeCheckRow(y, title, sub, iconBuilder) {
      const g = svgEl("g", {});
      const lip = svgEl("rect", { x: 16, y: y + 4, width: 352, height: 112, rx: 18, fill: "var(--v-border)", opacity: "0.35" });
      const box = svgEl("rect", { x: 16, y, width: 352, height: 112, rx: 18, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2.2 });
      const iconBg = svgEl("circle", { cx: 64, cy: y + 56, r: 30, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 2.8 });
      const iconNode = iconBuilder(64, y + 56);
      const t1 = svgEl("text", { x: 110, y: y + 46, "font-size": 19.5, "font-weight": 800, fill: "var(--v-ink)" }, title);
      const t2 = svgEl("text", { x: 110, y: y + 76, "font-size": 16.5, "font-weight": 700, fill: "var(--v-muted)" }, sub);
      g.append(lip, box, iconBg, iconNode, t1, t2);
      gsap.set(g, { autoAlpha: 0, y: 12 });
      qSvg.appendChild(g);
      return { g, box, iconBg, t1, t2 };
    }

    const qRow1 = makeCheckRow(68, "1. survei + meN-", "s + u (vokal) → ?", (cx, cy) => {
      const ig = svgEl("g", {});
      ig.append(
        svgEl("circle", { cx: cx - 3, cy: cy - 3, r: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.8 }),
        svgEl("line", { x1: cx + 6, y1: cy + 6, x2: cx + 15, y2: cy + 15, stroke: "var(--v-accent)", "stroke-width": 4, "stroke-linecap": "round" })
      );
      return ig;
    });
    const qRow2 = makeCheckRow(200, "2. proses + meN-", "gugus pr- → ?", (cx, cy) => {
      const ig = svgEl("g", {});
      ig.append(
        svgEl("path", { d: `M${cx - 7} ${cy - 1} V${cy - 7} A7 7 0 0 1 ${cx + 7} ${cy - 7} V${cy - 1}`, fill: "none", stroke: "var(--v-accent)", "stroke-width": 2.8, "stroke-linecap": "round" }),
        svgEl("rect", { x: cx - 11, y: cy - 1, width: 22, height: 15, rx: 4, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 })
      );
      return ig;
    });
    const qRow3 = makeCheckRow(332, "3. hadiah + petani", "penerima diam → -kan / -i?", (cx, cy) => {
      const ig = svgEl("g", {});
      ig.append(
        svgEl("circle", { cx, cy, r: 18, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        svgEl("circle", { cx, cy, r: 9, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        svgEl("circle", { cx, cy, r: 3.5, fill: "var(--v-accent)" })
      );
      return ig;
    });
    leftPanel.appendChild(qSvg);
    quizStage.appendChild(leftPanel);

    // Wire native #quiz-overlay (100% V5 Auto-Pause + Interactive Option Contract)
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
    if (quizPhaseBadge) quizPhaseBadge.textContent = "KUIS KILAT • UJI 3 TITIK BARU";
    if (quizFactEl) quizFactEl.textContent = "Cek 3 titik: survei, proses, dan hadiah + petani";
    if (quizConcEl) quizConcEl.textContent = "Tentukan bentuk kata berimbuhan yang 100% baku";

    if (quizQuestionBox) {
      quizQuestionBox.innerHTML = 'Manakah kalimat yang seluruh kata berimbuhannya <span id="quiz-keyword-mark" class="quiz-keyword-mark">baku dan tepat</span>?';
    }
    const quizKwMark = document.getElementById("quiz-keyword-mark");

    const optAText = optA?.querySelector(".quiz-opt-text");
    const optBText = optB?.querySelector(".quiz-opt-text");
    if (optAText) {
      optAText.innerHTML = 'Lembaga riset <span id="qa-1" class="sp-ink-word">menyurvei</span> desa untuk <span id="qa-2" class="sp-ink-word">memproses</span> bantuan lalu <span id="qa-3" class="sp-ink-word">menghadiahi</span> petani alat panen.';
    }
    if (optBText) {
      optBText.innerHTML = 'Lembaga riset <span id="qb-1" class="sp-ink-word">mensurvei</span> desa untuk <span id="qb-2" class="sp-ink-word">memroses</span> bantuan lalu <span id="qb-3" class="sp-ink-word">menghadiahkan</span> petani alat panen.';
    }

    const correctOpt = "A";
    const tOverlayIn = bPrem.start;
    const tQuestionIn = at("Manakah kalimat", 1, -0.15, "b4_premise");
    const tOptAIn = at("Opsi A", 1, -0.15, "b4_premise");
    const tOptBIn = at("Opsi B", 1, -0.15, "b4_premise");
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
        if (ctx.state.interactiveQuizEnabled && !ctx.state.quizAnswered && ctx.state.currentTime >= tOptAIn && ctx.state.currentTime < answerStart) {
          ctx.selectQuizOption("A");
        }
      };
    }
    if (optB) {
      optB.hidden = false;
      optB.onclick = () => {
        if (ctx.state.interactiveQuizEnabled && !ctx.state.quizAnswered && ctx.state.currentTime >= tOptAIn && ctx.state.currentTime < answerStart) {
          optB.classList.remove("is-shaking");
          void optB.offsetWidth;
          optB.classList.add("is-shaking");
          ctx.selectQuizOption("B");
        }
      };
    }
    if (quizSkipBtn) quizSkipBtn.onclick = () => ctx.skipQuiz();

    masterTl.to(quizOverlay, { opacity: 1, duration: 0.3 }, tOverlayIn);
    masterTl.to(quizPremiseRow, { opacity: 1, y: 0, duration: 0.36 }, tOverlayIn + 0.15);
    masterTl.to(quizQuestionBox, { opacity: 1, y: 0, duration: 0.36 }, tQuestionIn);
    if (quizKwMark) {
      vocalHighlight(masterTl, quizKwMark, at("baku dan tepat", 1, -0.1, "b4_premise"), at("Opsi A", 1, 0, "b4_premise"));
    }

    masterTl.to(optA, { opacity: 1, x: 0, duration: 0.36, ease: "power3.out" }, tOptAIn);
    masterTl.to(qRow1.g, { autoAlpha: 1, y: 0, duration: 0.32 }, tOptAIn + 0.2);
    masterTl.to(qRow2.g, { autoAlpha: 1, y: 0, duration: 0.32 }, at("untuk memproses", 1, -0.1, "b4_premise"));
    masterTl.to(qRow3.g, { autoAlpha: 1, y: 0, duration: 0.32 }, at("lalu menghadiahi", 1, -0.1, "b4_premise"));

    vocalHighlight(masterTl, document.getElementById("qa-1"), at("menyurvei", 1, -0.1, "b4_premise"), at("untuk memproses", 1, 0, "b4_premise"));
    vocalHighlight(masterTl, document.getElementById("qa-2"), at("memproses", 1, -0.1, "b4_premise"), at("lalu menghadiahi", 1, 0, "b4_premise"));
    vocalHighlight(masterTl, document.getElementById("qa-3"), at("menghadiahi", 1, -0.1, "b4_premise"), tOptBIn);

    masterTl.to(optB, { opacity: 1, x: 0, duration: 0.36, ease: "power3.out" }, tOptBIn);
    vocalHighlight(masterTl, document.getElementById("qb-1"), at("mensurvei", 1, -0.1, "b4_premise"), at("memroses", 1, 0, "b4_premise"));
    vocalHighlight(masterTl, document.getElementById("qb-2"), at("memroses", 1, -0.1, "b4_premise"), at("menghadiahkan", 1, 0, "b4_premise"));
    vocalHighlight(masterTl, document.getElementById("qb-3"), at("menghadiahkan", 1, -0.1, "b4_premise"), bCue.start);

    masterTl.to(quizWaitBar, { opacity: 1, duration: 0.3 }, tWaitIn);
    if (quizRingProg) {
      masterTl.to(quizRingProg, { strokeDashoffset: ringCirc, duration: Math.max(0.5, answerStart - countdownStart), ease: "none" }, countdownStart);
    }
    masterTl.to(quizWaitBar, { opacity: 0, duration: 0.2 }, answerStart - 0.12);
    masterTl.to(quizAnswerBanner, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, answerStart);

    const allQRows = [qRow1.g, qRow2.g, qRow3.g];
    svgPartSpotlight(masterTl, qRow1.g, allQRows, at("Kata dasar survei", 1, -0.1, "b4_reveal"), at("kata proses", 1, -0.1, "b4_reveal"), { tone: "correct" });
    masterTl.call(() => { qRow1.t2.textContent = "s + u → menyurvei ✓"; }, null, at("luluh menjadi menyurvei", 1, -0.1, "b4_reveal"));
    svgPartSpotlight(masterTl, qRow2.g, allQRows, at("kata proses", 1, -0.1, "b4_reveal"), at("dan petani", 1, -0.1, "b4_reveal"), { tone: "correct" });
    masterTl.call(() => { qRow2.t2.textContent = "gugus pr- → memproses ✓"; }, null, at("utuh menjadi memproses", 1, -0.1, "b4_reveal"));
    svgPartSpotlight(masterTl, qRow3.g, allQRows, at("dan petani", 1, -0.1, "b4_reveal"), bRev.end, { tone: "correct" });
    masterTl.call(() => { qRow3.t2.textContent = "penerima diam → menghadiahi ✓"; }, null, at("menjadi menghadiahi", 1, -0.1, "b4_reveal"));

    masterTl.to(quizOverlay, { opacity: 0, duration: 0.28 }, quizEnd);

    // =========================================================================
    // STAGE 05B: MEMORY ANCHOR & REPLAY CARD (b4_anchor -> totalEnd)
    // =========================================================================
    const ancStage = makeStage("v10-stage-05-anchor", bAnc.start - 0.2, null);
    masterTl.to(topBadge, { autoAlpha: 0, duration: 0.25 }, bAnc.start - 0.25);

    const ancHead = htmlEl("div", { class: "sp-v10-head" });
    const ancTitle = htmlEl("h2", { class: "sp-v10-title" }, "Jangkar Memori Afiksasi");
    const ancBadge = htmlEl("span", { class: "sp-v10-pill is-correct" }, "RINGKASAN INTI");
    ancHead.append(ancTitle, ancBadge);
    ancStage.appendChild(ancHead);
    writeText(masterTl, ancTitle, bAnc.start, { duration: 0.7 });

    const ancWrap = htmlEl("div", { class: "sp-v10-anchor-wrap" });
    const ancArt = htmlEl("div", { class: "v10-card sp-v10-anchor-art" });
    const ancSvg = svgEl("svg", { viewBox: "0 0 320 360", "aria-hidden": "true" });
    const crestHalo = svgEl("circle", { cx: 160, cy: 126, r: 94, fill: "var(--v-correct-bg)", "fill-opacity": "0.45" });
    const crestRing = svgEl("circle", { cx: 160, cy: 126, r: 78, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 4.5 });
    const crestTick = svgEl("path", { d: "M124 128 L150 154 L198 100", fill: "none", stroke: "var(--v-correct)", "stroke-width": 8, "stroke-linecap": "round", "stroke-linejoin": "round" });
    const crestRibbon = svgEl("path", { d: "M124 198 L138 228 L160 214 L182 228 L196 198", fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5, "stroke-linejoin": "round" });
    const crestSpark1 = svgEl("path", { d: "M58 56 L62 46 L66 56 L76 60 L66 64 L62 74 L58 64 L48 60 Z", fill: "var(--v-accent)" });
    const crestSpark2 = svgEl("path", { d: "M260 66 L263 58 L266 66 L274 69 L266 72 L263 80 L260 72 L252 69 Z", fill: "var(--v-correct)" });
    const crestSpark3 = svgEl("path", { d: "M248 182 L251 174 L254 182 L262 185 L254 188 L251 196 L248 188 L240 185 Z", fill: "var(--v-accent)" });
    const crestBrand = svgEl("text", { x: 160, y: 274, "text-anchor": "middle", "font-size": 25, "font-weight": 800, fill: "var(--v-accent)" }, "skolace.my.id");
    const crestSub = svgEl("text", { x: 160, y: 306, "text-anchor": "middle", "font-size": 17, "font-weight": 700, fill: "var(--v-muted)" }, "PPU • Afiksasi Bag. 1 Selesai");
    ancSvg.append(crestHalo, crestRibbon, crestRing, crestTick, crestSpark1, crestSpark2, crestSpark3, crestBrand, crestSub);
    ancArt.appendChild(ancSvg);

    const ancRulesCol = htmlEl("div", { class: "sp-v10-anchor-rules" });
    const rAnchor1 = htmlEl("div", { class: "v10-card sp-v10-anchor-rule" }, [
      htmlEl("span", { class: "sp-v10-pill is-correct", style: "font-size:17px;" }, "1"),
      htmlEl("span", {}, "Huruf ke-2 Vokal → K-P-T-S LULUH (pesona → memesona)"),
    ]);
    const rAnchor2 = htmlEl("div", { class: "v10-card sp-v10-anchor-rule" }, [
      htmlEl("span", { class: "sp-v10-pill", style: "font-size:17px;" }, "2"),
      htmlEl("span", {}, "Gugus Konsonan & Awalan per- → TETAP UTUH (memproses, memperhatikan)"),
    ]);
    const rAnchor3 = htmlEl("div", { class: "v10-card sp-v10-anchor-rule" }, [
      htmlEl("span", { class: "sp-v10-pill is-correct", style: "font-size:17px;" }, "3"),
      htmlEl("span", {}, "Penerima Diam → Akhiran -i (menugasi relawan, menghadiahi petani)"),
    ]);
    const replayBtn = htmlEl("button", { type: "button", id: "end-replay-btn", class: "sp-v10-replay-btn" }, "↻ Ulangi Materi");
    replayBtn.addEventListener("click", () => ctx.replay());
    ancRulesCol.append(rAnchor1, rAnchor2, rAnchor3, replayBtn);
    ancWrap.append(ancArt, ancRulesCol);
    ancStage.appendChild(ancWrap);

    gsap.set([rAnchor1, rAnchor2, rAnchor3, replayBtn], { autoAlpha: 0, y: 10 });
    gsap.set([crestHalo, crestRing, crestTick, crestRibbon, crestSpark1, crestSpark2, crestSpark3], {
      transformBox: "fill-box",
      transformOrigin: "center center",
    });
    gsap.set([crestSpark1, crestSpark2, crestSpark3], { autoAlpha: 0, scale: 0.4 });
    drawSvgStroke(masterTl, crestRing, bAnc.start + 0.05, 0.55);
    drawSvgStroke(masterTl, crestTick, bAnc.start + 0.35, 0.42);
    const tA1 = at("Huruf kedua vokal luluh", 1, -0.12, "b4_anchor");
    masterTl.to(rAnchor1, { autoAlpha: 1, y: 0, duration: 0.3 }, tA1);
    writeText(masterTl, rAnchor1.children[1], tA1 + 0.04, { duration: 0.8 });
    const tA2 = at("gugus konsonan", 1, -0.12, "b4_anchor");
    masterTl.to(rAnchor2, { autoAlpha: 1, y: 0, duration: 0.3 }, tA2);
    writeText(masterTl, rAnchor2.children[1], tA2 + 0.04, { duration: 0.9 });
    const tA3 = at("penerima diam wajib", 1, -0.12, "b4_anchor");
    masterTl.to(rAnchor3, { autoAlpha: 1, y: 0, duration: 0.3 }, tA3);
    writeText(masterTl, rAnchor3.children[1], tA3 + 0.04, { duration: 0.85 });

    const tReplayIn = Math.min(totalEnd - 1.5, Math.max(tA3 + 0.65, bAnc.end - 0.6));
    masterTl.to(replayBtn, { autoAlpha: 1, y: 0, duration: 0.3 }, tReplayIn);

    // Bounded scrub-safe ambient life through the end hold so the closing screen never feels frozen
    const tAmbStart = bAnc.start + 0.9;
    const ambSpan = Math.max(1.8, totalEnd - tAmbStart - 0.15);
    const haloHalf = 0.9;
    const haloReps = Math.max(1, Math.floor(ambSpan / haloHalf) - 1);
    masterTl.to(
      crestHalo,
      { scale: 1.09, fillOpacity: 0.82, duration: haloHalf, repeat: haloReps, yoyo: true, ease: "sine.inOut" },
      tAmbStart
    );
    masterTl.to(
      crestRibbon,
      { y: -3.5, duration: 1.0, repeat: Math.max(1, Math.floor(ambSpan / 1.0) - 1), yoyo: true, ease: "sine.inOut" },
      tAmbStart
    );
    const sparkHalf = 0.65;
    const sparkReps = Math.max(1, Math.floor(ambSpan / sparkHalf) - 1);
    masterTl.to(
      [crestSpark1, crestSpark2, crestSpark3],
      { autoAlpha: 0.95, scale: 1.15, rotation: 18, duration: sparkHalf, stagger: 0.22, repeat: sparkReps, yoyo: true, ease: "sine.inOut" },
      tAmbStart
    );
    const btnSpan = Math.max(0.8, totalEnd - (tReplayIn + 0.35) - 0.1);
    const btnReps = Math.max(1, Math.floor(btnSpan / 0.55) - 1);
    masterTl.to(
      replayBtn,
      { scale: 1.04, duration: 0.55, repeat: btnReps, yoyo: true, ease: "sine.inOut" },
      tReplayIn + 0.35
    );

    // =========================================================================
    // RUNTIME TICK HOOK (Quiz Interaction + Auto-Pause + End Replay)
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
            st.className = "quiz-opt-status" + (answered && isSel ? (key === correctOpt ? " is-correct" : " is-danger") : isSel ? " is-accent" : "");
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
          quizAnsTitle.textContent = sel === correctOpt
            ? "✓ Tepat Sekali! — Kunci Opsi A"
            : isWrongSel
            ? "✕ Kurang Tepat — Jawabannya Opsi A"
            : "Kunci: Opsi A";
          quizAnsSub.textContent = "menyurvei (s+u luluh) • memproses (gugus pr- utuh) • menghadiahi (penerima diam -i)";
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

  window.SkolAceCustomLessons["ppu-02-01-p1"] = { build };
})();

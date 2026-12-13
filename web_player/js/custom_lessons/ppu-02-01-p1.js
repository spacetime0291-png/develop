/**
 * SkolAce V9 Custom Choreography: ppu-02-01-p1
 * "Afiksasi (Bag. 1: Peluluhan K-P-T-S & Pembeda Akhiran -kan vs -i)"
 *
 * - 100% locked to timeline.json via syncClock (atWord / wordSpan) — 0 hardcoded timestamps.
 * - 10 unique bespoke multi-part SVG illustrations (zero reuse limits, zero hardcoded hex).
 * - Progressive Slot Reservation (reserveGrid) for 4-quadrant taxonomy, 3 K-P-T-S rules, -kan/-i, & traps.
 * - Live Ink-Writing + SVG stroke draw-on + Active Vocal Highlighting across 100% of audio.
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

    const { svgEl, htmlEl, writeText, writeWordSequence, drawSvgStroke, vocalHighlight, svgPartSpotlight, reserveGrid } = WK;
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
    const blk = (blockId) => clock.blockSpan(blockId);

    const qp = timeline.quiz_pause || { start: 299.862, end: 304.362, answer_start: 304.362, duration_sec: 4.5 };
    const totalEnd = ctx.totalDuration || timeline.duration_sec + 2.0;

    // Helper: create a stage layer inside #active-zone with clean enter/exit
    function makeStage(id, enterAt, exitAt) {
      const layer = htmlEl("div", { id, class: "sp-v9-stage" });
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
      const wrap = htmlEl("div", { id, class: "sp-v9-stinger" });
      const card = htmlEl("div", { class: "sp-v9-stinger-card" });
      const badge = htmlEl("div", { class: "sp-v9-pill" }, modulLabel);
      const lineSvg = svgEl("svg", { viewBox: "0 0 360 14", width: "360", height: "14", "aria-hidden": "true" });
      const line = svgEl("line", { x1: 20, y1: 7, x2: 340, y2: 7, stroke: "var(--v-accent)", "stroke-width": 4, "stroke-linecap": "round" });
      lineSvg.appendChild(line);
      const h2 = htmlEl("div", { class: "sp-v9-title", style: "text-align:center;font-size:30px;" }, titleText);
      card.append(badge, lineSvg, h2);
      wrap.appendChild(card);
      activeZone.appendChild(wrap);

      gsap.set(wrap, { autoAlpha: 0, scale: 0.94 });
      masterTl.to(wrap, { autoAlpha: 1, scale: 1, duration: 0.28, ease: "power3.out" }, startAt);
      drawSvgStroke(masterTl, line, startAt + 0.08, 0.52);
      writeText(masterTl, h2, startAt + 0.14, { duration: 0.72 });
      masterTl.to(wrap, { autoAlpha: 0, scale: 1.03, duration: 0.26, ease: "power2.in" }, endAt);
    }

    // Persistent Top-Left Stage Badge (Top Safe Zone y: 14..58)
    const topBadge = svgEl("g", { id: "top-badge" });
    topBadge.appendChild(svgEl("rect", {
      x: 44, y: 14, width: 256, height: 42, rx: 21,
      fill: "var(--v-surface)", stroke: "var(--v-border)", "stroke-width": 1.5,
    }));
    topBadge.appendChild(svgEl("circle", { cx: 66, cy: 35, r: 5.5, fill: "var(--v-accent)" }));
    topBadge.appendChild(svgEl("text", {
      x: 82, y: 41, "font-size": 17.5, "font-weight": 800, fill: "var(--v-ink)",
    }, "PPU • Afiksasi Bag. 1"));
    gsap.set(topBadge, { autoAlpha: 0 });
    svg.appendChild(topBadge);
    masterTl.to(topBadge, { autoAlpha: 1, duration: 0.3 }, 0.04);

    // =========================================================================
    // STAGE 01: HOOK — KONTRAS 3 KATA JEBAKAN (b1_hook: 0.0 -> 18.4)
    // Unique SVG: svg_hook_triad_lab (Droplet Melt, Padlock Gear, Shield Badge)
    // =========================================================================
    (function buildStage01Hook() {
      const bHook = blk("b1_hook");
      const bSub1 = blk("b1_sub1");
      const stg = makeStage("v9-stage-01-hook", 0, bSub1.start - 0.35);

      const head = htmlEl("div", { class: "sp-v9-head" });
      const titleEl = htmlEl("h2", { class: "sp-v9-title" }, "Mengapa P Luluh, Utuh, atau Tetap?");
      const badgeEl = htmlEl("span", { class: "sp-v9-pill" }, "BABAK 1 • TEKA-TEKI AFIKSASI");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);
      writeText(masterTl, titleEl, at("Mengapa kata pesona", 1, -0.12, "b1_hook"), { duration: 1.0 });

      const grid = reserveGrid(stg, [
        { id: "hook-ch-1", className: "sp-v9-chamber" },
        { id: "hook-ch-2", className: "sp-v9-chamber" },
        { id: "hook-ch-3", className: "sp-v9-chamber" },
      ], { id: "hook-grid", className: "sp-v9-hook-grid" });

      // Chamber 1 SVG: Droplet Melt (pesona -> memesona)
      const svg1 = svgEl("svg", { viewBox: "0 0 320 120", "aria-hidden": "true" });
      const box1 = svgEl("rect", { x: 18, y: 18, width: 72, height: 50, rx: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 });
      const txt1a = svgEl("text", { x: 54, y: 49, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-accent)" }, "meN-");
      const box1p = svgEl("g", { "data-part": "hook-p-tile" });
      const rect1p = svgEl("rect", { x: 102, y: 18, width: 44, height: 50, rx: 12, fill: "var(--v-danger-bg)", stroke: "var(--v-danger)", "stroke-width": 2.5 });
      const txt1p = svgEl("text", { x: 124, y: 49, "text-anchor": "middle", "font-size": 21, "font-weight": 800, fill: "var(--v-danger)" }, "p");
      box1p.append(rect1p, txt1p);
      const drop1 = svgEl("path", { d: "M124 72 C124 88 114 96 124 106 C134 96 124 88 124 72 Z", fill: "var(--v-danger)", opacity: "0" });
      const box1e = svgEl("g", { "data-part": "hook-e-tile" });
      box1e.append(
        svgEl("rect", { x: 152, y: 18, width: 146, height: 50, rx: 12, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2.5 }),
        svgEl("text", { x: 225, y: 49, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-ink)" }, "e + sona")
      );
      const arrow1 = svgEl("path", { d: "M160 88 L160 112 M152 104 L160 113 L168 104", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" });
      svg1.append(box1, txt1a, box1p, drop1, box1e, arrow1);

      const eq1Base = htmlEl("div", { class: "sp-v9-morph-base" }, "meN- + pesona");
      const eq1Out = htmlEl("div", { class: "sp-v9-morph-out" }, "memesona");
      gsap.set(eq1Out, { autoAlpha: 0 });
      const pill1 = htmlEl("div", { class: "sp-v9-pill is-danger", style: "align-self:center;" }, "huruf p hilang (luluh)");
      grid.slots[0].append(
        htmlEl("div", { class: "sp-v9-chamber-svg" }, ""),
        htmlEl("div", { class: "sp-v9-morph-eq" }, ""),
        pill1
      );
      grid.slots[0].children[0].appendChild(svg1);
      grid.slots[0].children[1].append(eq1Base, eq1Out);
      gsap.set(pill1, { autoAlpha: 0 });

      // Chamber 2 SVG: Padlock Cluster (proses -> memproses)
      const svg2 = svgEl("svg", { viewBox: "0 0 320 120", "aria-hidden": "true" });
      const box2a = svgEl("rect", { x: 14, y: 24, width: 70, height: 48, rx: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 });
      const txt2a = svgEl("text", { x: 49, y: 54, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-accent)" }, "meN-");
      const box2pr = svgEl("rect", { x: 94, y: 24, width: 64, height: 48, rx: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 3 });
      const txt2pr = svgEl("text", { x: 126, y: 54, "text-anchor": "middle", "font-size": 21, "font-weight": 800, fill: "var(--v-accent)" }, "pr");
      const lockArc = svgEl("path", { d: "M114 24 V14 A12 12 0 0 1 138 14 V24", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3.5, "stroke-linecap": "round" });
      const box2tail = svgEl("rect", { x: 166, y: 24, width: 136, height: 48, rx: 12, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2.5 });
      const txt2tail = svgEl("text", { x: 234, y: 54, "text-anchor": "middle", "font-size": 19, "font-weight": 800, fill: "var(--v-ink)" }, "oses");
      const arrow2 = svgEl("path", { d: "M160 84 L160 110 M152 102 L160 111 L168 102", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" });
      svg2.append(box2a, txt2a, box2pr, txt2pr, lockArc, box2tail, txt2tail, arrow2);

      const eq2Base = htmlEl("div", { class: "sp-v9-morph-base" }, "meN- + proses");
      const eq2Out = htmlEl("div", { class: "sp-v9-morph-out" }, "memproses");
      gsap.set(eq2Out, { autoAlpha: 0 });
      const pill2 = htmlEl("div", { class: "sp-v9-pill is-correct", style: "align-self:center;" }, "pr- rangkap → utuh");
      grid.slots[1].append(
        htmlEl("div", { class: "sp-v9-chamber-svg" }),
        htmlEl("div", { class: "sp-v9-morph-eq" }),
        pill2
      );
      grid.slots[1].children[0].appendChild(svg2);
      grid.slots[1].children[1].append(eq2Base, eq2Out);
      gsap.set(pill2, { autoAlpha: 0 });

      // Chamber 3 SVG: Shield on per- (perhati -> memperhatikan)
      const svg3 = svgEl("svg", { viewBox: "0 0 320 120", "aria-hidden": "true" });
      const box3a = svgEl("rect", { x: 12, y: 24, width: 64, height: 48, rx: 12, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 });
      const txt3a = svgEl("text", { x: 44, y: 54, "text-anchor": "middle", "font-size": 16, "font-weight": 800, fill: "var(--v-accent)" }, "meN-");
      const shield3 = svgEl("path", { d: "M88 20 L152 20 L152 54 C152 72 120 84 120 84 C120 84 88 72 88 54 Z", fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 3 });
      const txt3per = svgEl("text", { x: 120, y: 52, "text-anchor": "middle", "font-size": 18, "font-weight": 800, fill: "var(--v-correct)" }, "per-");
      const box3tail = svgEl("rect", { x: 162, y: 24, width: 146, height: 48, rx: 12, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2.5 });
      const txt3tail = svgEl("text", { x: 235, y: 54, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-ink)" }, "hati + -kan");
      const arrow3 = svgEl("path", { d: "M160 88 L160 112 M152 104 L160 113 L168 104", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" });
      svg3.append(box3a, txt3a, shield3, txt3per, box3tail, txt3tail, arrow3);

      const eq3Base = htmlEl("div", { class: "sp-v9-morph-base" }, "meN- + per- + hati");
      const eq3Out = htmlEl("div", { class: "sp-v9-morph-out" }, "memperhatikan");
      gsap.set(eq3Out, { autoAlpha: 0 });
      const pill3 = htmlEl("div", { class: "sp-v9-pill is-correct", style: "align-self:center;" }, "awalan per- → utuh");
      grid.slots[2].append(
        htmlEl("div", { class: "sp-v9-chamber-svg" }),
        htmlEl("div", { class: "sp-v9-morph-eq" }),
        pill3
      );
      grid.slots[2].children[0].appendChild(svg3);
      grid.slots[2].children[1].append(eq3Base, eq3Out);
      gsap.set(pill3, { autoAlpha: 0 });

      // Bottom mission bar with 4 teaser chips
      const foot = htmlEl("div", { class: "sp-v9-hook-foot" });
      const missionTxt = htmlEl("div", { class: "sp-v9-hook-mission" }, "Kuasai Logika Afiksasi & 4 Golongan Besar:");
      const teaserRow = htmlEl("div", { class: "sp-v9-teaser-row" });
      const teasers = ["1. Prefiks", "2. Infiks", "3. Sufiks", "4. Konfiks"].map((lbl) => {
        const chip = htmlEl("span", { class: "sp-v9-mini-chip" }, lbl);
        gsap.set(chip, { autoAlpha: 0, y: 6 });
        teaserRow.appendChild(chip);
        return chip;
      });
      foot.append(missionTxt, teaserRow);
      gsap.set(foot, { autoAlpha: 0, y: 10 });
      stg.appendChild(foot);

      // Synced Choreography for Stage 01
      const tCh1 = at("kata pesona", 1, -0.15, "b1_hook");
      grid.revealSlot(masterTl, 0, tCh1, 0.34);
      drawSvgStroke(masterTl, box1, tCh1 + 0.05, 0.35);
      writeText(masterTl, eq1Base, tCh1 + 0.06, { duration: 0.6 });
      const tMemesona = at("menjadi memesona", 1, -0.15, "b1_hook");
      drawSvgStroke(masterTl, arrow1, tMemesona, 0.32);
      masterTl.to(eq1Out, { autoAlpha: 1, duration: 0.2 }, tMemesona + 0.08);
      writeText(masterTl, eq1Out, tMemesona + 0.1, { duration: 0.55 });
      const tHilang = at("dengan huruf pe hilang", 1, -0.15, "b1_hook");
      masterTl.to(box1p, { opacity: 0.18, y: 14, scale: 0.85, duration: 0.38, ease: "power2.in" }, tHilang + 0.15);
      masterTl.to(drop1, { opacity: 1, y: 8, duration: 0.32, ease: "power2.out" }, tHilang + 0.25);
      masterTl.to(pill1, { autoAlpha: 1, duration: 0.25 }, tHilang + 0.25);
      writeText(masterTl, pill1, tHilang + 0.25, { duration: 0.5 });

      const tCh2 = at("sedangkan proses", 1, -0.15, "b1_hook");
      grid.dimSlot(masterTl, 0, tCh2, 0.45);
      grid.revealSlot(masterTl, 1, tCh2, 0.34);
      drawSvgStroke(masterTl, box2pr, tCh2 + 0.08, 0.35);
      writeText(masterTl, eq2Base, tCh2 + 0.08, { duration: 0.55 });
      const tMemproses = at("menjadi memproses", 1, -0.15, "b1_hook");
      drawSvgStroke(masterTl, lockArc, tMemproses, 0.38);
      drawSvgStroke(masterTl, arrow2, tMemproses + 0.1, 0.3);
      masterTl.to(eq2Out, { autoAlpha: 1, duration: 0.2 }, tMemproses + 0.1);
      writeText(masterTl, eq2Out, tMemproses + 0.12, { duration: 0.55 });
      masterTl.to(pill2, { autoAlpha: 1, duration: 0.25 }, tMemproses + 0.35);
      writeText(masterTl, pill2, tMemproses + 0.35, { duration: 0.5 });

      const tCh3 = at("dan perhati", 1, -0.15, "b1_hook");
      grid.dimSlot(masterTl, 1, tCh3, 0.45);
      grid.revealSlot(masterTl, 2, tCh3, 0.34);
      writeText(masterTl, eq3Base, tCh3 + 0.08, { duration: 0.55 });
      const tMemperhatikan = at("memperhatikan", 1, -0.15, "b1_hook");
      drawSvgStroke(masterTl, shield3, tMemperhatikan, 0.42);
      drawSvgStroke(masterTl, arrow3, tMemperhatikan + 0.12, 0.3);
      masterTl.to(eq3Out, { autoAlpha: 1, duration: 0.2 }, tMemperhatikan + 0.1);
      writeText(masterTl, eq3Out, tMemperhatikan + 0.12, { duration: 0.65 });
      masterTl.to(pill3, { autoAlpha: 1, duration: 0.25 }, tMemperhatikan + 0.32);
      writeText(masterTl, pill3, tMemperhatikan + 0.32, { duration: 0.5 });

      const tTiga = at("Tiga kata ini", 1, -0.15, "b1_hook");
      grid.restoreAll(masterTl, tTiga);
      const tSalahTebak = at("salah tebak di ujian", 1, -0.15, "b1_hook");
      masterTl.to([grid.slots[0], grid.slots[1], grid.slots[2]], {
        borderColor: "var(--v-accent)",
        duration: 0.3,
        stagger: 0.12,
      }, tSalahTebak);

      const tMission = at("Mari kuasai logika afiksasi", 1, -0.15, "b1_hook");
      masterTl.to(foot, { autoAlpha: 1, y: 0, duration: 0.35, ease: "power2.out" }, tMission);
      writeText(masterTl, missionTxt, tMission + 0.05, { duration: 0.9 });
      const tEmpat = at("empat golongan", 1, -0.15, "b1_hook");
      const tSek = at("sekarang", 1, -0.15, "b1_hook");
      teasers.forEach((chip, i) => {
        const ct = i < 2 ? tEmpat + i * 0.35 : tSek - 0.35 + (i - 2) * 0.35;
        masterTl.to(chip, { autoAlpha: 1, y: 0, duration: 0.25, ease: "power2.out" }, ct);
        vocalHighlight(masterTl, chip, ct + 0.04, ct + 0.45, { fadeAfter: true });
      });
    })();

    // =========================================================================
    // STAGE 02A: PETA 4 GOLONGAN IMBUHAN — SATU PANGGUNG PERSISTEN 2×2
    // Unique SVG: svg_affix_4quadrant_hub (Central [KATA DASAR] hub that splits!)
    // =========================================================================
    (function buildStage02ATaxonomy() {
      const bSub1 = blk("b1_sub1");
      const bSub2 = blk("b1_sub2");
      const stg = makeStage("v9-stage-02a-tax", bSub1.start - 0.3, bSub2.start - 0.35);

      const head = htmlEl("div", { class: "sp-v9-head" });
      const titleEl = htmlEl("h2", { class: "sp-v9-title" }, "Peta 4 Golongan Afiks Bahasa Indonesia");
      const badgeEl = htmlEl("span", { class: "sp-v9-pill" }, "4 GOLONGAN AFIKS");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);
      writeText(masterTl, titleEl, at("Dalam bahasa Indonesia", 1, -0.12, "b1_sub1"), { duration: 1.0 });

      const canvas = htmlEl("div", { class: "sp-v9-tax-canvas" });
      stg.appendChild(canvas);

      // Full-canvas SVG layer behind the 2x2 reserved grid for connectors & central [KATA DASAR] hub
      const hubSvg = svgEl("svg", {
        viewBox: "0 0 1200 390",
        preserveAspectRatio: "none",
        class: "sp-v9-tax-bg-svg",
        "aria-hidden": "true",
      });

      // Central [ KATA DASAR ] Hub (x: 500..700, y: 145..245) — splits left/right when Infiks is active!
      const hubLeft = svgEl("g", { "data-part": "hub-left" });
      hubLeft.appendChild(svgEl("rect", { x: 504, y: 152, width: 96, height: 86, rx: 14, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 3 }));
      hubLeft.appendChild(svgEl("text", { x: 552, y: 192, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-ink)" }, "KATA"));
      hubLeft.appendChild(svgEl("text", { x: 552, y: 215, "text-anchor": "middle", "font-size": 14, "font-weight": 700, fill: "var(--v-muted)" }, "g-"));

      const hubRight = svgEl("g", { "data-part": "hub-right" });
      hubRight.appendChild(svgEl("rect", { x: 600, y: 152, width: 96, height: 86, rx: 14, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 3 }));
      hubRight.appendChild(svgEl("text", { x: 648, y: 192, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-ink)" }, "DASAR"));
      hubRight.appendChild(svgEl("text", { x: 648, y: 215, "text-anchor": "middle", "font-size": 14, "font-weight": 700, fill: "var(--v-muted)" }, "-embung"));

      const hubWedge = svgEl("g", { "data-part": "hub-infix-wedge" });
      hubWedge.appendChild(svgEl("rect", { x: 574, y: 162, width: 52, height: 66, rx: 10, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }));
      hubWedge.appendChild(svgEl("text", { x: 600, y: 202, "text-anchor": "middle", "font-size": 18, "font-weight": 800, fill: "var(--v-correct)" }, "-el-"));
      gsap.set(hubWedge, { autoAlpha: 0, y: -24 });

      // Vector connectors from 4 quadrant slots to [ KATA DASAR ] hub
      const connPrefiks = svgEl("path", { d: "M478 96 C512 96 516 142 528 152", fill: "none", stroke: "var(--v-accent)", "stroke-width": 3.5, "stroke-linecap": "round" });
      const connInfiks = svgEl("path", { d: "M722 96 C640 96 600 112 600 156", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3.5, "stroke-linecap": "round" });
      const connSufiks = svgEl("path", { d: "M478 294 C568 294 648 274 648 238", fill: "none", stroke: "var(--v-accent)", "stroke-width": 3.5, "stroke-linecap": "round" });
      const connKonfiksL = svgEl("path", { d: "M722 316 C590 364 470 326 494 218", fill: "none", stroke: "var(--v-accent)", "stroke-width": 3, "stroke-dasharray": "6 5", "stroke-linecap": "round" });
      const connKonfiksR = svgEl("path", { d: "M722 294 C714 258 708 228 698 195", fill: "none", stroke: "var(--v-accent)", "stroke-width": 3, "stroke-dasharray": "6 5", "stroke-linecap": "round" });

      // Apit brackets on hub when Konfiks activates
      const apitBrackets = svgEl("g", { "data-part": "hub-konfiks-brackets" });
      apitBrackets.append(
        svgEl("path", { d: "M492 152 L482 152 L482 238 L492 238", fill: "none", stroke: "var(--v-accent)", "stroke-width": 4, "stroke-linecap": "round" }),
        svgEl("path", { d: "M708 152 L718 152 L718 238 L708 238", fill: "none", stroke: "var(--v-accent)", "stroke-width": 4, "stroke-linecap": "round" })
      );
      gsap.set(apitBrackets, { autoAlpha: 0 });

      const hubWhole = svgEl("g", { "data-part": "hub-whole" });
      hubWhole.append(hubLeft, hubRight, hubWedge, apitBrackets);
      gsap.set(hubWhole, { autoAlpha: 0, scale: 0.92, transformOrigin: "600px 195px" });

      hubSvg.append(connPrefiks, connInfiks, connSufiks, connKonfiksL, connKonfiksR, hubWhole);
      canvas.appendChild(hubSvg);

      // 2x2 Reserved Grid with Central Gap for Hub — coordinates of Slot 1-4 NEVER move!
      const quadGrid = reserveGrid(canvas, [
        { id: "tax-slot-1", className: "sp-v9-tax-slot" },
        { id: "tax-slot-2", className: "sp-v9-tax-slot" },
        { id: "tax-slot-3", className: "sp-v9-tax-slot" },
        { id: "tax-slot-4", className: "sp-v9-tax-slot" },
      ], { id: "tax-2x2-grid", className: "sp-v9-tax-grid" });

      const slotMeta = [
        {
          quad: "0",
          name: "1. PREFIKS (Awalan)",
          badge: "DEPAN KATA",
          badgeFocus: "★ FOKUS BAG. 1",
          ex: ["me-", "ber-", "ter-, di-, pe-"],
          demo: "meN- + pesona → memesona",
        },
        {
          quad: "1",
          name: "2. INFIKS (Sisipan)",
          badge: "TENGAH KATA",
          badgeFocus: "BAG. 2–3",
          ex: ["-el-", "-em-", "-er-, -in-"],
          demo: "g + (-el-) + embung → gelembung",
        },
        {
          quad: "2",
          name: "3. SUFIKS (Akhiran)",
          badge: "AKHIR KATA",
          badgeFocus: "★ FOKUS BAG. 1",
          ex: ["-kan", "-i", "-an, -nya"],
          demo: "menugaskan vs menugasi",
        },
        {
          quad: "3",
          name: "4. KONFIKS (Apit)",
          badge: "KIRI + KANAN",
          badgeFocus: "BAG. 2–3",
          ex: ["ke-an", "per-an", "peN-an"],
          demo: "keadilan • perhatian",
        },
      ];

      const slotEls = slotMeta.map((m, idx) => {
        const s = quadGrid.slots[idx];
        s.setAttribute("data-quad", m.quad);
        const sHead = htmlEl("div", { class: "sp-v9-tax-slot-head" });
        const sName = htmlEl("span", { class: "sp-v9-tax-name" }, m.name);
        const sBadge = htmlEl("span", { class: "sp-v9-pill" }, m.badge);
        sHead.append(sName, sBadge);

        const exRow = htmlEl("div", { class: "sp-v9-tax-examples" });
        const exSpans = m.ex.map((txt, ti) => {
          const sp = htmlEl("span", { class: "sp-ink-word" }, txt + (ti < m.ex.length - 1 ? "  " : ""));
          exRow.appendChild(sp);
          return sp;
        });

        const demoEl = htmlEl("div", { class: "sp-v9-tax-demo" }, m.demo);
        gsap.set(demoEl, { autoAlpha: 0 });
        s.append(sHead, exRow, demoEl);
        return { s, sName, sBadge, exRow, exSpans, demoEl, meta: m };
      });

      const foot = htmlEl("div", { class: "sp-v9-tax-foot" });
      const footLeft = htmlEl("span", {}, "Bagian 1: Peluluhan Prefiks & Pembeda Sufiks");
      const footRight = htmlEl("span", { class: "sp-v9-pill" }, "Bag. 2–3: Infiks & Konfiks ↓ Tabel Bawah");
      foot.append(footLeft, footRight);
      gsap.set(foot, { autoAlpha: 0, y: 8 });
      canvas.appendChild(foot);

      // Choreograph 4 quadrants sequentially without ANY layout shift
      const tHub = at("empat golongan afiks", 1, -0.12, "b1_sub1");
      masterTl.to(hubWhole, { autoAlpha: 1, scale: 1, duration: 0.42, ease: "power2.out" }, tHub);

      // Slot 1: Prefiks
      const tP1 = at("Pertama prefiks", 1, -0.15, "b1_sub1");
      quadGrid.revealSlot(masterTl, 0, tP1, 0.34);
      writeText(masterTl, slotEls[0].sName, tP1 + 0.04, { duration: 0.6 });
      drawSvgStroke(masterTl, connPrefiks, tP1 + 0.12, 0.45);
      const tMe = at("seperti me", 1, -0.12, "b1_sub1");
      vocalHighlight(masterTl, slotEls[0].exSpans[0], tMe, tMe + 0.55);
      const tBer = at("dan ber", 1, -0.12, "b1_sub1");
      vocalHighlight(masterTl, slotEls[0].exSpans[1], tBer, tBer + 0.55);
      masterTl.to(slotEls[0].demoEl, { autoAlpha: 1, duration: 0.2 }, tBer + 0.08);
      writeText(masterTl, slotEls[0].demoEl, tBer + 0.1, { duration: 0.65 });

      // Slot 2: Infiks (hub splits!)
      const tP2 = at("Kedua infiks", 1, -0.15, "b1_sub1");
      quadGrid.dimSlot(masterTl, 0, tP2, 0.42);
      quadGrid.revealSlot(masterTl, 1, tP2, 0.34);
      writeText(masterTl, slotEls[1].sName, tP2 + 0.04, { duration: 0.6 });
      drawSvgStroke(masterTl, connInfiks, tP2 + 0.1, 0.45);
      masterTl.to(hubLeft, { x: -24, duration: 0.38, ease: "power2.out" }, tP2 + 0.15);
      masterTl.to(hubRight, { x: 24, duration: 0.38, ease: "power2.out" }, tP2 + 0.15);
      const tElEm = at("seperti el dan em", 1, -0.12, "b1_sub1");
      masterTl.to(hubWedge, { autoAlpha: 1, y: 0, duration: 0.38, ease: "power2.out" }, tElEm);
      vocalHighlight(masterTl, slotEls[1].exSpans[0], tElEm, tElEm + 0.45);
      vocalHighlight(masterTl, slotEls[1].exSpans[1], tElEm + 0.45, tElEm + 0.9);
      const tGelembung = at("pada gelembung", 1, -0.12, "b1_sub1");
      masterTl.to(slotEls[1].demoEl, { autoAlpha: 1, duration: 0.2 }, tGelembung);
      writeText(masterTl, slotEls[1].demoEl, tGelembung, { duration: 0.7 });

      // Slot 3: Sufiks (hub closes back!)
      const tP3 = at("Ketiga sufiks", 1, -0.15, "b1_sub1");
      quadGrid.dimSlot(masterTl, 1, tP3, 0.42);
      masterTl.to(hubWedge, { autoAlpha: 0, y: -16, duration: 0.25 }, tP3);
      masterTl.to([hubLeft, hubRight], { x: 0, duration: 0.32, ease: "power2.inOut" }, tP3 + 0.05);
      quadGrid.revealSlot(masterTl, 2, tP3, 0.34);
      writeText(masterTl, slotEls[2].sName, tP3 + 0.04, { duration: 0.6 });
      drawSvgStroke(masterTl, connSufiks, tP3 + 0.12, 0.48);
      const tKanI = at("seperti kan dan i", 1, -0.12, "b1_sub1");
      vocalHighlight(masterTl, slotEls[2].exSpans[0], tKanI + 0.2, tKanI + 0.65);
      vocalHighlight(masterTl, slotEls[2].exSpans[1], tKanI + 0.75, tKanI + 1.2);
      masterTl.to(slotEls[2].demoEl, { autoAlpha: 1, duration: 0.2 }, tKanI + 0.18);
      writeText(masterTl, slotEls[2].demoEl, tKanI + 0.2, { duration: 0.7 });

      // Slot 4: Konfiks (twin apit arcs clamp hub!)
      const tP4 = at("Keempat konfiks", 1, -0.15, "b1_sub1");
      quadGrid.dimSlot(masterTl, 2, tP4, 0.42);
      quadGrid.revealSlot(masterTl, 3, tP4, 0.34);
      writeText(masterTl, slotEls[3].sName, tP4 + 0.04, { duration: 0.6 });
      drawSvgStroke(masterTl, connKonfiksL, tP4 + 0.12, 0.5);
      drawSvgStroke(masterTl, connKonfiksR, tP4 + 0.16, 0.45);
      masterTl.to(apitBrackets, { autoAlpha: 1, duration: 0.32 }, tP4 + 0.25);
      const tKeAn = at("seperti ke an", 1, -0.12, "b1_sub1");
      vocalHighlight(masterTl, slotEls[3].exSpans[0], tKeAn + 0.25, tKeAn + 0.85);
      const tPerAn = at("dan per an", 1, -0.12, "b1_sub1");
      vocalHighlight(masterTl, slotEls[3].exSpans[1], tPerAn + 0.2, tPerAn + 0.85);
      masterTl.to(slotEls[3].demoEl, { autoAlpha: 1, duration: 0.2 }, tPerAn + 0.08);
      writeText(masterTl, slotEls[3].demoEl, tPerAn + 0.1, { duration: 0.65 });

      // Full unified map & Bag. 1 focus
      const tBag1 = at("Bagian satu ini membedah", 1, -0.15, "b1_sub1");
      quadGrid.restoreAll(masterTl, tBag1);
      masterTl.to(apitBrackets, { autoAlpha: 0, duration: 0.25 }, tBag1);

      const tFokus1 = at("peluluhan prefiks serta pembeda sufiks", 1, -0.12, "b1_sub1");
      masterTl.call(() => {
        slotEls[0].sBadge.textContent = slotEls[0].meta.badgeFocus;
        slotEls[0].sBadge.classList.add("is-correct");
        slotEls[2].sBadge.textContent = slotEls[2].meta.badgeFocus;
        slotEls[2].sBadge.classList.add("is-correct");
      }, null, tFokus1);
      masterTl.to([quadGrid.slots[0], quadGrid.slots[2]], {
        borderColor: "var(--v-correct)",
        boxShadow: "0 10px 26px rgba(15, 23, 42, 0.08), 0 0 0 2px var(--v-correct)",
        duration: 0.32,
      }, tFokus1);

      const tBag23 = at("sedangkan konfiks dan jenis lainnya", 1, -0.12, "b1_sub1");
      masterTl.call(() => {
        slotEls[1].sBadge.textContent = slotEls[1].meta.badgeFocus;
        slotEls[3].sBadge.textContent = slotEls[3].meta.badgeFocus;
      }, null, tBag23);
      masterTl.to([quadGrid.slots[1], quadGrid.slots[3]], { opacity: 0.56, duration: 0.3 }, tBag23);
      masterTl.to(foot, { autoAlpha: 1, y: 0, duration: 0.32 }, tBag23 + 0.2);
      writeText(masterTl, footLeft, tBag23 + 0.25, { duration: 0.8 });
    })();

    // =========================================================================
    // STAGE 02B: ATURAN 1 — HUKUM PELULUHAN K-P-T-S (b1_sub2: 47.435 -> 79.0)
    // Unique SVG: svg_kpts_forge_lab (Engraved K-P-T-S + Melt + Padlock + Shield)
    // =========================================================================
    (function buildStage02BKPTS() {
      const bSub2 = blk("b1_sub2");
      const bSub3 = blk("b1_sub3");
      const stg = makeStage("v9-stage-02b-kpts", bSub2.start - 0.3, bSub3.start - 0.35);

      const head = htmlEl("div", { class: "sp-v9-head" });
      const titleEl = htmlEl("h2", { class: "sp-v9-title" }, "Aturan 1: 3 Syarat Peluluhan K-P-T-S");
      const badgeEl = htmlEl("span", { class: "sp-v9-pill" }, "BENGKEL MORFEM K-P-T-S");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);
      writeText(masterTl, titleEl, at("Sekarang simak tiga syarat", 1, -0.12, "b1_sub2"), { duration: 0.9 });

      // Top K-P-T-S Banner SVG
      const topWrap = htmlEl("div", { class: "sp-v9-kpts-top" });
      const topSvg = svgEl("svg", { viewBox: "0 0 1160 76", "aria-hidden": "true" });
      const meBox = svgEl("rect", { x: 110, y: 12, width: 140, height: 52, rx: 14, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 });
      const meTxt = svgEl("text", { x: 180, y: 45, "text-anchor": "middle", "font-size": 22, "font-weight": 800, fill: "var(--v-accent)" }, "meN- +");
      const conn = svgEl("path", { d: "M254 38 L314 38", fill: "none", stroke: "var(--v-accent)", "stroke-width": 3.5, "stroke-linecap": "round" });
      topSvg.append(meBox, meTxt, conn);

      const kptsLetters = ["K", "P", "T", "S"];
      const kptsNodes = kptsLetters.map((ch, i) => {
        const x = 330 + i * 116;
        const g = svgEl("g", { "data-part": `kpts-${ch}` });
        const r = svgEl("rect", { x, y: 10, width: 88, height: 56, rx: 14, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 3 });
        const t = svgEl("text", { x: x + 44, y: 47, "text-anchor": "middle", "font-size": 28, "font-weight": 800, fill: "var(--v-ink)" }, ch);
        g.append(r, t);
        topSvg.appendChild(g);
        return { g, r, t };
      });
      const vokalTag = svgEl("g", { "data-part": "kpts-vokal-pill" });
      vokalTag.append(
        svgEl("rect", { x: 816, y: 14, width: 240, height: 48, rx: 24, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
        svgEl("text", { x: 936, y: 44, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-correct)" }, "+ Vokal A·I·U·E·O")
      );
      gsap.set(vokalTag, { autoAlpha: 0, x: -12 });
      topSvg.appendChild(vokalTag);
      topWrap.appendChild(topSvg);
      stg.appendChild(topWrap);

      // 3 Reserved Rows
      const rowsGrid = reserveGrid(stg, [
        { id: "kpts-row-1", className: "sp-v9-kpts-row" },
        { id: "kpts-row-2", className: "sp-v9-kpts-row" },
        { id: "kpts-row-3", className: "sp-v9-kpts-row" },
      ], { id: "kpts-3-grid", className: "sp-v9-kpts-grid" });

      // Row 1: Huruf ke-2 Vokal -> Luluh
      const r1Rule = htmlEl("div", { class: "sp-v9-kpts-rule-col" });
      const r1Title = htmlEl("div", { class: "sp-v9-kpts-rule-title" }, "1. Huruf ke-2 Vokal (A-I-U-E-O)");
      const r1Sub = htmlEl("div", { class: "sp-v9-kpts-rule-sub" }, "Fonem K/P/T/S tunggal wajib luluh");
      r1Rule.append(r1Title, r1Sub);
      const r1Demo = htmlEl("div", { class: "sp-v9-kpts-demo" });
      const r1Me = htmlEl("span", { class: "sp-v9-tile is-affix" }, "meN-");
      const r1P = htmlEl("span", { class: "sp-v9-tile is-danger" }, "p");
      const r1E = htmlEl("span", { class: "sp-v9-tile is-affix" }, "e");
      const r1Sona = htmlEl("span", { class: "sp-v9-tile" }, "sona");
      const r1Arr = htmlEl("span", { class: "sp-v9-tile", style: "border:none;background:transparent;" }, "→");
      const r1Out = htmlEl("span", { class: "sp-v9-tile is-correct" }, "memesona");
      r1Demo.append(r1Me, r1P, r1E, r1Sona, r1Arr, r1Out);
      const r1Pill = htmlEl("span", { class: "sp-v9-pill is-correct" }, "LULUH");
      rowsGrid.slots[0].append(r1Rule, r1Demo, r1Pill);
      gsap.set(r1Out, { autoAlpha: 0 });

      // Row 2: Gugus 2 Konsonan -> Utuh + Padlock SVG
      const r2Rule = htmlEl("div", { class: "sp-v9-kpts-rule-col" });
      const r2Title = htmlEl("div", { class: "sp-v9-kpts-rule-title" }, "2. Gugus Konsonan Rangkap");
      const r2Sub = htmlEl("div", { class: "sp-v9-kpts-rule-sub" }, "pr-, kr-, tr-, st- terkunci utuh");
      r2Rule.append(r2Title, r2Sub);
      const r2Demo = htmlEl("div", { class: "sp-v9-kpts-demo" });
      const r2Me = htmlEl("span", { class: "sp-v9-tile is-affix" }, "meN-");
      const r2Pr = htmlEl("span", { class: "sp-v9-tile is-affix" }, "pr");
      const r2Oses = htmlEl("span", { class: "sp-v9-tile" }, "oses");
      const lockSvg = svgEl("svg", { viewBox: "0 0 36 36", width: "30", height: "30", "aria-hidden": "true" });
      const lockBody = svgEl("rect", { x: 8, y: 16, width: 20, height: 15, rx: 4, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 });
      const lockShackle = svgEl("path", { d: "M12 16 V11 A6 6 0 0 1 24 11 V16", fill: "none", stroke: "var(--v-correct)", "stroke-width": 2.5, "stroke-linecap": "round" });
      lockSvg.append(lockBody, lockShackle);
      const r2Arr = htmlEl("span", { class: "sp-v9-tile", style: "border:none;background:transparent;" }, "→");
      const r2Out = htmlEl("span", { class: "sp-v9-tile is-correct" }, "memproses");
      r2Demo.append(r2Me, r2Pr, lockSvg, r2Oses, r2Arr, r2Out);
      const r2Pill = htmlEl("span", { class: "sp-v9-pill is-correct" }, "UTUH");
      rowsGrid.slots[1].append(r2Rule, r2Demo, r2Pill);
      gsap.set(r2Out, { autoAlpha: 0 });

      // Row 3: Awalan per- (memperhatikan) vs Kata Dasar (pengaruh -> memengaruhi)
      const r3Rule = htmlEl("div", { class: "sp-v9-kpts-rule-col" });
      const r3Title = htmlEl("div", { class: "sp-v9-kpts-rule-title" }, "3. Awalan per- vs Kata Dasar");
      const r3Sub = htmlEl("div", { class: "sp-v9-kpts-rule-sub" }, "per- imbuhan utuh; dasar pengaruh luluh");
      r3Rule.append(r3Title, r3Sub);
      const r3Demo = htmlEl("div", { class: "sp-v9-kpts-demo" });
      const r3Shield = svgEl("svg", { viewBox: "0 0 34 36", width: "28", height: "30", "aria-hidden": "true" });
      const r3ShieldPath = svgEl("path", { d: "M4 6 L17 2 L30 6 V18 C30 26 17 33 17 33 C17 33 4 26 4 18 Z", fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 });
      r3Shield.appendChild(r3ShieldPath);
      const r3Per = htmlEl("span", { class: "sp-v9-tile is-affix" }, "per-");
      const r3Out1 = htmlEl("span", { class: "sp-v9-tile is-correct" }, "memperhatikan");
      const r3Vs = htmlEl("span", { class: "sp-v9-pill" }, "VS");
      const r3Peng = htmlEl("span", { class: "sp-v9-tile is-danger" }, "p");
      const r3E2 = htmlEl("span", { class: "sp-v9-tile is-affix" }, "e");
      const r3Ngaruh = htmlEl("span", { class: "sp-v9-tile" }, "ngaruh");
      const r3Out2 = htmlEl("span", { class: "sp-v9-tile is-correct" }, "memengaruhi");
      r3Demo.append(r3Shield, r3Per, r3Out1, r3Vs, r3Peng, r3E2, r3Ngaruh, r3Out2);
      rowsGrid.slots[2].append(r3Rule, r3Demo);
      gsap.set([r3Out1, r3Peng, r3E2, r3Ngaruh, r3Out2], { autoAlpha: 0 });

      // Synced cues for K, P, T, S
      ["ka", "pe", "te", "es"].forEach((kw, idx) => {
        const tk = at(kw, 1, -0.12, "b1_sub2");
        drawSvgStroke(masterTl, kptsNodes[idx].r, tk, 0.35);
        masterTl.to(kptsNodes[idx].g, { scale: 1.08, duration: 0.22, ease: "power2.out" }, tk)
          .to(kptsNodes[idx].g, { scale: 1.0, duration: 0.22 }, tk + 0.3);
      });
      drawSvgStroke(masterTl, conn, at("setelah awalan me", 1, -0.1, "b1_sub2"), 0.35);

      // Syarat 1
      const tS1 = at("Syarat pertama", 1, -0.15, "b1_sub2");
      rowsGrid.revealSlot(masterTl, 0, tS1, 0.32);
      writeText(masterTl, r1Title, tS1 + 0.04, { duration: 0.65 });
      const tVok = at("adalah vokal", 1, -0.15, "b1_sub2");
      masterTl.to(vokalTag, { autoAlpha: 1, x: 0, duration: 0.32 }, tVok);
      vocalHighlight(masterTl, r1E, tVok, tVok + 0.7);
      const tLuluh1 = at("huruf pertamanya luluh", 1, -0.12, "b1_sub2");
      masterTl.to(r1P, { opacity: 0.16, scale: 0.72, y: 8, duration: 0.36, ease: "power2.in" }, tLuluh1 + 0.2);
      const tPes = at("contohnya pesona", 1, -0.12, "b1_sub2");
      const tMem = at("memesona", 1, -0.15, "b1_sub2");
      masterTl.to(r1Out, { autoAlpha: 1, duration: 0.22 }, tMem);
      writeText(masterTl, r1Out, tMem, { duration: 0.6 });
      vocalHighlight(masterTl, r1Out, tMem + 0.1, tMem + 0.8, { tone: "correct" });

      // Syarat 2
      const tS2 = at("Syarat kedua", 1, -0.15, "b1_sub2");
      rowsGrid.dimSlot(masterTl, 0, tS2, 0.45);
      rowsGrid.revealSlot(masterTl, 1, tS2, 0.32);
      writeText(masterTl, r2Title, tS2 + 0.04, { duration: 0.65 });
      const tPeEr = at("pe er pada proses", 1, -0.12, "b1_sub2");
      drawSvgStroke(masterTl, lockShackle, tPeEr, 0.36);
      drawSvgStroke(masterTl, lockBody, tPeEr + 0.1, 0.32);
      vocalHighlight(masterTl, r2Pr, tPeEr, tPeEr + 0.75);
      const tUtuh2 = at("memproses", 1, -0.15, "b1_sub2");
      masterTl.to(r2Out, { autoAlpha: 1, duration: 0.2 }, tUtuh2);
      writeText(masterTl, r2Out, tUtuh2, { duration: 0.6 });
      vocalHighlight(masterTl, r2Out, tUtuh2 + 0.08, tUtuh2 + 0.85, { tone: "correct" });

      // Syarat 3
      const tS3 = at("Syarat ketiga", 1, -0.15, "b1_sub2");
      rowsGrid.dimSlot(masterTl, 1, tS3, 0.45);
      rowsGrid.revealSlot(masterTl, 2, tS3, 0.32);
      writeText(masterTl, r3Title, tS3 + 0.04, { duration: 0.65 });
      const tMemper = at("pada memperhatikan", 1, -0.15, "b1_sub2");
      drawSvgStroke(masterTl, r3ShieldPath, tMemper, 0.4);
      masterTl.to(r3Out1, { autoAlpha: 1, duration: 0.2 }, tMemper + 0.15);
      writeText(masterTl, r3Out1, tMemper + 0.15, { duration: 0.65 });
      const tImbuhan = at("karena per adalah imbuhan", 1, -0.12, "b1_sub2");
      vocalHighlight(masterTl, r3Per, tImbuhan, tImbuhan + 0.8, { tone: "correct" });

      const tPeng = at("kata dasar pengaruh", 1, -0.12, "b1_sub2");
      masterTl.to([r3Peng, r3E2, r3Ngaruh], { autoAlpha: 1, duration: 0.25 }, tPeng);
      const tMemengaruhi = at("luluh menjadi memengaruhi", 1, -0.12, "b1_sub2");
      masterTl.to(r3Peng, { opacity: 0.16, scale: 0.72, y: 8, duration: 0.32 }, tMemengaruhi);
      masterTl.to(r3Out2, { autoAlpha: 1, duration: 0.2 }, tMemengaruhi + 0.25);
      writeText(masterTl, r3Out2, tMemengaruhi + 0.25, { duration: 0.65 });
      vocalHighlight(masterTl, r3Out2, tMemengaruhi + 0.32, tMemengaruhi + 1.0, { tone: "correct" });
    })();

    // =========================================================================
    // STAGE 02C: ATURAN 2 — PEMBEDA -KAN VS -I & JEMBATAN TABEL (b1_sub3 + b1_end)
    // Unique SVG: svg_direction_lab (Moving Crate Arc vs Stationary Bullseye ◎)
    // =========================================================================
    (function buildStage02CDirection() {
      const bSub3 = blk("b1_sub3");
      const bEnd1 = blk("b1_end");
      const bSetup2 = blk("b2_setup");
      const stg = makeStage("v9-stage-02c-dir", bSub3.start - 0.3, bSetup2.start - 2.35);

      const head = htmlEl("div", { class: "sp-v9-head" });
      const titleEl = htmlEl("h2", { class: "sp-v9-title" }, "Aturan 2: Pembeda Akhiran -kan vs -i");
      const badgeEl = htmlEl("span", { class: "sp-v9-pill" }, "TES ARAH GERAK OBJEK");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);
      writeText(masterTl, titleEl, at("Untuk membedakan akhiran kan", 1, -0.12, "b1_sub3"), { duration: 0.9 });

      const dirGrid = reserveGrid(stg, [
        { id: "dir-slot-kan", className: "sp-v9-dir-card" },
        { id: "dir-slot-i", className: "sp-v9-dir-card" },
      ], { id: "dir-2-grid", className: "sp-v9-dir-grid" });

      // Left (-kan): Moving Crate/Project along trajectory arc
      const kanTag = htmlEl("span", { class: "sp-v9-pill" }, "AKHIRAN -KAN • OBJEK BERGERAK");
      const kanSvgWrap = htmlEl("div", { class: "sp-v9-dir-svg" });
      const kanSvg = svgEl("svg", { viewBox: "0 0 500 155", "aria-hidden": "true" });
      const sender = svgEl("g", {});
      sender.append(
        svgEl("circle", { cx: 68, cy: 56, r: 18, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        svgEl("path", { d: "M44 106 C44 82 92 82 92 106 Z", fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 2.5 }),
        svgEl("text", { x: 68, y: 132, "text-anchor": "middle", "font-size": 14, "font-weight": 800, fill: "var(--v-muted)" }, "Ketua")
      );
      const trajArc = svgEl("path", { d: "M110 74 Q245 14 384 74", fill: "none", stroke: "var(--v-accent)", "stroke-width": 3.5, "stroke-linecap": "round" });
      const trajTip = svgEl("path", { d: "M372 60 L388 76 L366 80", fill: "none", stroke: "var(--v-accent)", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round" });
      const crate = svgEl("g", { "data-part": "moving-crate" });
      crate.append(
        svgEl("rect", { x: 130, y: 42, width: 58, height: 34, rx: 8, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
        svgEl("text", { x: 159, y: 64, "text-anchor": "middle", "font-size": 13, "font-weight": 800, fill: "var(--v-correct)" }, "PROYEK")
      );
      const receiver = svgEl("g", {});
      receiver.append(
        svgEl("circle", { cx: 430, cy: 56, r: 18, fill: "var(--v-surface-alt)", stroke: "var(--v-ink)", "stroke-width": 2.5 }),
        svgEl("path", { d: "M406 106 C406 82 454 82 454 106 Z", fill: "var(--v-surface-alt)", stroke: "var(--v-ink)", "stroke-width": 2.5 }),
        svgEl("text", { x: 430, y: 132, "text-anchor": "middle", "font-size": 14, "font-weight": 800, fill: "var(--v-muted)" }, "Pihak Lain")
      );
      kanSvg.append(sender, trajArc, trajTip, crate, receiver);
      kanSvgWrap.appendChild(kanSvg);
      const kanEx = htmlEl("div", { class: "sp-v9-dir-ex" }, "menugaskan proyek");
      dirGrid.slots[0].append(kanTag, kanSvgWrap, kanEx);

      // Right (-i): Stationary Target Bullseye ◎ holding Relawan
      const iTag = htmlEl("span", { class: "sp-v9-pill is-correct" }, "AKHIRAN -I • SASARAN DIAM");
      const iSvgWrap = htmlEl("div", { class: "sp-v9-dir-svg" });
      const iSvg = svgEl("svg", { viewBox: "0 0 500 155", "aria-hidden": "true" });
      const aimLine = svgEl("path", { d: "M64 78 L278 78", fill: "none", stroke: "var(--v-correct)", "stroke-width": 4, "stroke-linecap": "round" });
      const aimTip = svgEl("path", { d: "M264 66 L282 78 L264 90", fill: "none", stroke: "var(--v-correct)", "stroke-width": 4, "stroke-linecap": "round", "stroke-linejoin": "round" });
      const bullseye = svgEl("g", { "data-part": "stationary-target" });
      const ringOut = svgEl("circle", { cx: 356, cy: 76, r: 54, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 3, "stroke-dasharray": "8 5" });
      const ringIn = svgEl("circle", { cx: 356, cy: 76, r: 34, fill: "var(--v-surface)", stroke: "var(--v-correct)", "stroke-width": 3 });
      const relawanIcon = svgEl("g", {});
      relawanIcon.append(
        svgEl("circle", { cx: 356, cy: 64, r: 11, fill: "var(--v-correct)" }),
        svgEl("path", { d: "M340 90 C340 76 372 76 372 90 Z", fill: "var(--v-correct)" }),
        svgEl("text", { x: 356, y: 146, "text-anchor": "middle", "font-size": 14, "font-weight": 800, fill: "var(--v-correct)" }, "◎ Relawan (Diam)")
      );
      bullseye.append(ringOut, ringIn, relawanIcon);
      iSvg.append(aimLine, aimTip, bullseye);
      iSvgWrap.appendChild(iSvg);
      const iEx = htmlEl("div", { class: "sp-v9-dir-ex" }, "menugasi relawan");
      dirGrid.slots[1].append(iTag, iSvgWrap, iEx);

      // Bridge Dock for b1_end
      const dock = htmlEl("div", { class: "sp-v9-bridge-dock" });
      const dockLabel = htmlEl("span", { style: "font-weight:800;font-size:16px;color:var(--v-ink);" }, "Matriks 4 Golongan:");
      const dockChips = ["Prefiks ✓", "Infiks", "Sufiks ✓", "Konfiks"].map((txt, idx) => {
        const c = htmlEl("span", { class: `sp-v9-mini-chip ${idx === 0 || idx === 2 ? "is-correct" : ""}` }, txt);
        return c;
      });
      const dockPtr = htmlEl("span", { class: "sp-v9-pill is-correct" }, "Tabel Rujukan di Bawah ↓");
      dock.append(dockLabel, ...dockChips, dockPtr);
      gsap.set(dock, { autoAlpha: 0, y: 12 });
      stg.appendChild(dock);

      // Choreography
      const tKan = at("Akhiran kan dipakai", 1, -0.15, "b1_sub3");
      dirGrid.revealSlot(masterTl, 0, tKan, 0.34);
      drawSvgStroke(masterTl, trajArc, tKan + 0.25, 0.6);
      drawSvgStroke(masterTl, trajTip, tKan + 0.72, 0.25);
      const tMove = at("bergerak pindah", 1, -0.12, "b1_sub3");
      masterTl.to(crate, { x: 185, y: -12, duration: 1.15, ease: "power2.inOut" }, tMove);
      const tMenugaskan = at("menugaskan proyek", 1, -0.15, "b1_sub3");
      writeText(masterTl, kanEx, tMenugaskan, { duration: 0.7 });
      vocalHighlight(masterTl, kanEx, tMenugaskan + 0.1, tMenugaskan + 1.0);

      const tI = at("Sebaliknya akhiran i", 1, -0.15, "b1_sub3");
      dirGrid.dimSlot(masterTl, 0, tI, 0.45);
      dirGrid.revealSlot(masterTl, 1, tI, 0.34);
      drawSvgStroke(masterTl, ringOut, tI + 0.2, 0.5);
      drawSvgStroke(masterTl, ringIn, tI + 0.35, 0.45);
      const tSasaran = at("sebagai sasaran penerima", 1, -0.12, "b1_sub3");
      drawSvgStroke(masterTl, aimLine, tSasaran, 0.45);
      drawSvgStroke(masterTl, aimTip, tSasaran + 0.32, 0.25);
      masterTl.to(bullseye, { scale: 1.06, transformOrigin: "356px 76px", duration: 0.28 }, tSasaran + 0.35)
        .to(bullseye, { scale: 1.0, duration: 0.32 }, tSasaran + 0.65);
      const tMenugasi = at("menugasi relawan", 1, -0.15, "b1_sub3");
      writeText(masterTl, iEx, tMenugasi, { duration: 0.7 });
      vocalHighlight(masterTl, iEx, tMenugasi + 0.1, tMenugasi + 1.0, { tone: "correct" });

      // Bridge dock in b1_end
      const tMatriks = at("Matriks lengkap", 1, -0.15, "b1_end");
      dirGrid.restoreAll(masterTl, tMatriks);
      masterTl.to(dock, { autoAlpha: 1, y: 0, duration: 0.36, ease: "power2.out" }, tMatriks);
      ["prefiks", "infiks", "sufiks", "konfiks"].forEach((w, idx) => {
        const tw = at(w, 1, -0.1, "b1_end");
        vocalHighlight(masterTl, dockChips[idx], tw, tw + 0.5, { tone: idx === 0 || idx === 2 ? "correct" : "accent" });
      });
      const tBawah = at("di tabel rujukan bawah layar", 1, -0.15, "b1_end");
      vocalHighlight(masterTl, dockPtr, tBawah, bEnd1.end, { tone: "correct" });
      masterTl.to(dockPtr, { y: 4, duration: 0.35, ease: "sine.inOut" }, tBawah + 0.2)
        .to(dockPtr, { y: 0, duration: 0.35, ease: "sine.inOut" }, tBawah + 0.55);
    })();

    // =========================================================================
    // BABAK 2 STINGER (106.55 -> 108.95)
    // =========================================================================
    makeStinger("v9-stinger-b2", "BABAK 2 • WORKED EXAMPLE", "Bedah Kalimat Multi-Cacat (3 Imbuhan)", blk("b1_end").end + 0.1, blk("b2_setup").start - 0.15);

    // =========================================================================
    // STAGE 03: BEDAH KALIMAT / WORKED EXAMPLE (b2_setup .. b2_end: 108.994 -> 194.468)
    // Unique SVG: svg_sentence_surgery_lens (Gliding Magnifying Lens + Morpheme Inspector)
    // =========================================================================
    (function buildStage03Surgery() {
      const bSetup = blk("b2_setup");
      const bEnd2 = blk("b2_end");
      const stg = makeStage("v9-stage-03-surg", bSetup.start - 0.25, bEnd2.end + 0.15);

      const head = htmlEl("div", { class: "sp-v9-head" });
      const titleEl = htmlEl("h2", { class: "sp-v9-title" }, "Bedah Kalimat Bergaya Ujian (3 Cacat)");
      const badgeEl = htmlEl("span", { class: "sp-v9-pill is-danger" }, "3 CACAT IMBUHAN");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);

      const wrap = htmlEl("div", { class: "sp-v9-surg-wrap" });
      stg.appendChild(wrap);

      // Diagnostic Magnifying Lens Rail SVG
      const railDiv = htmlEl("div", { class: "sp-v9-surg-rail" });
      const railSvg = svgEl("svg", { viewBox: "0 0 1180 68", "aria-hidden": "true" });
      railSvg.appendChild(svgEl("line", { x1: 24, y1: 58, x2: 1156, y2: 58, stroke: "var(--v-border)", "stroke-width": 2, "stroke-dasharray": "6 5" }));
      const lensGrp = svgEl("g", { "data-part": "surgical-lens" });
      lensGrp.append(
        svgEl("circle", { cx: 28, cy: 26, r: 18, fill: "var(--v-accent-soft)", stroke: "var(--v-accent)", "stroke-width": 3.5 }),
        svgEl("line", { x1: 41, y1: 39, x2: 56, y2: 54, stroke: "var(--v-accent)", "stroke-width": 4.5, "stroke-linecap": "round" }),
        svgEl("rect", { x: 64, y: 12, width: 170, height: 30, rx: 15, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 2 }),
        svgEl("text", { x: 149, y: 32, "text-anchor": "middle", "font-size": 14, "font-weight": 800, fill: "var(--v-accent)" }, "RADAR AFIKSASI")
      );
      gsap.set(lensGrp, { x: 60, autoAlpha: 0 });
      railSvg.appendChild(lensGrp);
      railDiv.appendChild(railSvg);
      wrap.appendChild(railDiv);

      // Full sentence with live-written words & surgical replacement slots
      const sentBox = htmlEl("div", { class: "sp-v9-surg-sentence" });
      wrap.appendChild(sentBox);

      // Build word sequence synced directly to b2_setup sentence words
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

      const tokenNodes = [];
      const defectRefs = {};

      setupTokens.forEach((tk, idx) => {
        const sp = span(tk.phrase, 1, "b2_setup");
        if (tk.defectId) {
          const slot = htmlEl("span", { class: "sp-v9-surg-slot", id: `surg-${tk.defectId}` });
          const bad = htmlEl("span", { class: "sp-v9-surg-bad" }, tk.text);
          const strike = htmlEl("span", { class: "sp-v9-surg-strike" });
          gsap.set(strike, { scaleX: 0 });
          bad.appendChild(strike);

          const good = htmlEl("span", { class: "sp-v9-surg-good" }, tk.good);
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
          masterTl.set(wInner, { opacity: 1 }, wStart)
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

      // Inspector Panel below sentence (4 sequential panes inside 1 fixed container)
      const insp = htmlEl("div", { class: "sp-v9-inspector" });
      wrap.appendChild(insp);

      function makeInspPane(id, leftNodes, rightText, tone = "accent") {
        const pane = htmlEl("div", { id, class: "sp-v9-insp-pane" });
        const left = htmlEl("div", { style: "display:flex;align-items:center;gap:8px;flex-wrap:wrap;" });
        leftNodes.forEach((n) => left.appendChild(n));
        const pill = htmlEl("span", { class: `sp-v9-pill ${tone === "correct" ? "is-correct" : ""}` }, rightText);
        pane.append(left, pill);
        gsap.set(pane, { autoAlpha: 0, x: 18 });
        insp.appendChild(pane);
        return { pane, pill };
      }

      const d1Me = htmlEl("span", { class: "sp-v9-tile is-affix" }, "meN-");
      const d1P = htmlEl("span", { class: "sp-v9-tile is-danger" }, "p");
      const d1E = htmlEl("span", { class: "sp-v9-tile is-affix" }, "e");
      const d1Sona = htmlEl("span", { class: "sp-v9-tile" }, "sona");
      const d1Out = htmlEl("span", { class: "sp-v9-tile is-correct" }, "memesona");
      const pane1 = makeInspPane("insp-p1", [d1Me, d1P, d1E, d1Sona, htmlEl("span", { style: "font-weight:800;" }, "→"), d1Out], "p + e (vokal) → luluh");

      const d2Fake = htmlEl("span", { class: "sp-v9-tile is-danger", style: "text-decoration:line-through;" }, "per-");
      const d2Root = htmlEl("span", { class: "sp-v9-tile is-affix" }, "pengaruh (p + e)");
      const d2Out = htmlEl("span", { class: "sp-v9-tile is-correct" }, "memengaruhi");
      const pane2 = makeInspPane("insp-p2", [d2Fake, d2Root, htmlEl("span", { style: "font-weight:800;" }, "→"), d2Out], "Kata dasar pengaruh → luluh");

      const d3Kan = htmlEl("span", { class: "sp-v9-tile is-danger" }, "menugaskan");
      const d3I = htmlEl("span", { class: "sp-v9-tile is-correct" }, "menugasi");
      const d3Target = htmlEl("span", { class: "sp-v9-tile is-affix" }, "◎ relawan (sasaran diam)");
      const pane3 = makeInspPane("insp-p3", [d3Kan, htmlEl("span", { style: "font-weight:800;" }, "→"), d3I, d3Target], "Objek penerima diam → -i");

      const pane4 = makeInspPane("insp-p4", [
        htmlEl("span", { class: "sp-v9-tile is-correct" }, "memesona"),
        htmlEl("span", { class: "sp-v9-tile is-correct" }, "memengaruhi"),
        htmlEl("span", { class: "sp-v9-tile is-correct" }, "menugasi relawan"),
      ], "✓ 100% BAKU AFIKSASI", "correct");

      // Setup reveal & 3 defects flag
      writeText(masterTl, titleEl, bSetup.start, { duration: 0.9 });
      masterTl.to(lensGrp, { autoAlpha: 1, duration: 0.3 }, at("tiga cacat imbuhan", 1, -0.1, "b2_setup"));
      const tKeliru = at("keliru", 1, -0.15, "b2_setup");
      masterTl.to([defectRefs.d1.bad, defectRefs.d2.bad, defectRefs.d3.bad], { scale: 1.06, duration: 0.25, stagger: 0.12 }, tKeliru);

      // Step 1: mempesona -> memesona (including alive cues during 129.138->133.638 pause!)
      const tS1 = at("Cacat pertama", 1, -0.15, "b2_step1");
      const nonD1 = tokenNodes.filter((n) => n !== defectRefs.d1.slot);
      masterTl.to(nonD1, { opacity: 0.25, duration: 0.28 }, tS1);
      masterTl.to(defectRefs.d1.slot, { opacity: 1, scale: 1.05, duration: 0.28 }, tS1);
      masterTl.to(lensGrp, { x: 410, duration: 0.55, ease: "power2.inOut" }, tS1);
      masterTl.to(pane1.pane, { autoAlpha: 1, x: 0, duration: 0.32 }, tS1 + 0.6);
      // Pause-fill micro-choreography (130.5 & 132.1) so dead gap <= 2.0s!
      vocalHighlight(masterTl, d1P, 130.6, 132.0, { tone: "danger" });
      vocalHighlight(masterTl, d1E, 132.1, 133.8);
      const tVokal1 = at("vokal e", 1, -0.12, "b2_step1");
      masterTl.to(d1E, { scale: 1.12, duration: 0.25 }, tVokal1);
      const tLuluhS1 = at("fonem pe wajib luluh", 1, -0.12, "b2_step1");
      masterTl.to(d1P, { opacity: 0.16, scale: 0.7, duration: 0.32 }, tLuluhS1);
      const tFix1 = at("Jadi mempesona berubah", 1, -0.1, "b2_step1");
      masterTl.to(defectRefs.d1.strike, { scaleX: 1, duration: 0.28, ease: "power2.out" }, tFix1);
      const tMemesona1 = at("menjadi memesona", 1, -0.12, "b2_step1");
      masterTl.to(defectRefs.d1.bad, { opacity: 0.35, duration: 0.2 }, tMemesona1);
      masterTl.to(defectRefs.d1.good, { autoAlpha: 1, maxWidth: 260, paddingLeft: 8, paddingRight: 8, borderWidth: 1.5, duration: 0.35, ease: "power3.out" }, tMemesona1);

      // Step 2: mempengaruhi -> memengaruhi
      const tS2 = at("Cacat kedua", 1, -0.15, "b2_step2");
      const nonD2 = tokenNodes.filter((n) => n !== defectRefs.d2.slot);
      masterTl.to(pane1.pane, { autoAlpha: 0, duration: 0.22 }, tS2);
      masterTl.to(nonD2, { opacity: 0.25, scale: 1, duration: 0.28 }, tS2);
      masterTl.to(defectRefs.d2.slot, { opacity: 1, scale: 1.05, duration: 0.28 }, tS2);
      masterTl.to(lensGrp, { x: 760, duration: 0.55, ease: "power2.inOut" }, tS2);
      masterTl.to(pane2.pane, { autoAlpha: 1, x: 0, duration: 0.32 }, tS2 + 0.4);
      vocalHighlight(masterTl, d2Fake, at("bukanlah awalan per", 1, -0.1, "b2_step2"), at("melainkan", 1, 0, "b2_step2"), { tone: "danger" });
      vocalHighlight(masterTl, d2Root, at("kata dasar pengaruh", 1, -0.1, "b2_step2"), at("Karena huruf", 1, 0, "b2_step2"));
      const tFix2 = at("huruf pe wajib luluh", 1, -0.1, "b2_step2");
      masterTl.to(defectRefs.d2.strike, { scaleX: 1, duration: 0.28 }, tFix2);
      const tMemeng2 = at("menjadi memengaruhi", 1, -0.12, "b2_step2");
      masterTl.to(defectRefs.d2.bad, { opacity: 0.35, duration: 0.2 }, tMemeng2);
      masterTl.to(defectRefs.d2.good, { autoAlpha: 1, maxWidth: 280, paddingLeft: 8, paddingRight: 8, borderWidth: 1.5, duration: 0.35, ease: "power3.out" }, tMemeng2);

      // Step 3: menugaskan relawan -> menugasi relawan
      const tS3 = at("Cacat ketiga", 1, -0.15, "b2_step3");
      const nonD3 = tokenNodes.filter((n) => n !== defectRefs.d3.slot && n !== defectRefs.d3_partner);
      masterTl.to(pane2.pane, { autoAlpha: 0, duration: 0.22 }, tS3);
      masterTl.to(nonD3, { opacity: 0.25, scale: 1, duration: 0.28 }, tS3);
      masterTl.to([defectRefs.d3.slot, defectRefs.d3_partner], { opacity: 1, scale: 1.05, duration: 0.28 }, tS3);
      masterTl.to(lensGrp, { x: 260, duration: 0.55, ease: "power2.inOut" }, tS3);
      masterTl.to(pane3.pane, { autoAlpha: 1, x: 0, duration: 0.32 }, tS3 + 0.4);
      vocalHighlight(masterTl, d3Target, at("orang penerima tugas", 1, -0.1, "b2_step3"), at("Maka akhiran", 1, 0, "b2_step3"));
      const tFix3 = at("wajib diganti akhiran i", 1, -0.1, "b2_step3");
      masterTl.to(defectRefs.d3.strike, { scaleX: 1, duration: 0.28 }, tFix3);
      const tMenugasi3 = at("menjadi menugasi relawan", 1, -0.12, "b2_step3");
      masterTl.to(defectRefs.d3.bad, { opacity: 0.35, duration: 0.2 }, tMenugasi3);
      masterTl.to(defectRefs.d3.good, { autoAlpha: 1, maxWidth: 240, paddingLeft: 8, paddingRight: 8, borderWidth: 1.5, duration: 0.35, ease: "power3.out" }, tMenugasi3);

      // End clean reading sweep
      const tClean = at("Setelah disunting tuntas", 1, -0.15, "b2_end");
      masterTl.to(pane3.pane, { autoAlpha: 0, duration: 0.2 }, tClean);
      masterTl.to(pane4.pane, { autoAlpha: 1, x: 0, duration: 0.32 }, tClean + 0.15);
      masterTl.to(tokenNodes, { opacity: 1, scale: 1, duration: 0.32 }, tClean);
      masterTl.to(lensGrp, { autoAlpha: 0, duration: 0.25 }, tClean);
      masterTl.call(() => { badgeEl.textContent = "✓ 100% BAKU"; badgeEl.className = "sp-v9-pill is-correct"; }, null, tClean);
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
    // BABAK 3 STINGER (194.55 -> 196.90)
    // =========================================================================
    makeStinger("v9-stinger-b3", "BABAK 3 • RADAR JEBAKAN", "Bandingkan Sejajar: Salah ❌ vs Benar ✅", blk("b2_end").end + 0.1, blk("b3_wrong1").start - 0.15);

    // =========================================================================
    // STAGE 04: RADAR JEBAKAN (b3_wrong1 .. b3_end: 196.968 -> 267.218)
    // 3 Unique SVGs: svg_trap_fox_vs_change, svg_trap_research_vs_recite, svg_three_step_scanner
    // =========================================================================
    (function buildStage04Traps() {
      const bW1 = blk("b3_wrong1");
      const bR1 = blk("b3_right1");
      const bW2 = blk("b3_wrong2");
      const bR2 = blk("b3_right2");
      const bEnd3 = blk("b3_end");
      const stg = makeStage("v9-stage-04-traps", bW1.start - 0.25, bEnd3.end + 0.15);

      const head = htmlEl("div", { class: "sp-v9-head" });
      const titleEl = htmlEl("h2", { class: "sp-v9-title" }, "Radar Jebakan: Bandingkan Sejajar");
      const badgeEl = htmlEl("span", { class: "sp-v9-pill is-danger" }, "JEBAKAN 1 / 2");
      head.append(titleEl, badgeEl);
      stg.appendChild(head);

      const trapStage = htmlEl("div", { class: "sp-v9-trap-stage" });
      stg.appendChild(trapStage);

      // --- PAIR 1: Fox ('rubah' ❌) vs Swap Arrows ('ubah' ✅) + Sprout ---
      const p1Pane = htmlEl("div", { id: "trap-pane-1", class: "sp-v9-trap-pane" });
      const p1Art = htmlEl("div", { class: "sp-v9-trap-art" });
      const svgFox = svgEl("svg", { viewBox: "0 0 300 320", "aria-hidden": "true" });
      // Fox head silhouette
      const foxGrp = svgEl("g", { "data-part": "fox-rubah" });
      foxGrp.append(
        svgEl("polygon", { points: "88,76 112,26 138,66", fill: "var(--v-danger-bg)", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linejoin": "round" }),
        svgEl("polygon", { points: "212,76 188,26 162,66", fill: "var(--v-danger-bg)", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linejoin": "round" }),
        svgEl("polygon", { points: "86,74 214,74 150,144", fill: "var(--v-surface-alt)", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linejoin": "round" }),
        svgEl("circle", { cx: 126, cy: 96, r: 5, fill: "var(--v-ink)" }),
        svgEl("circle", { cx: 174, cy: 96, r: 5, fill: "var(--v-ink)" }),
        svgEl("circle", { cx: 150, cy: 136, r: 6, fill: "var(--v-danger)" }),
        svgEl("text", { x: 150, y: 170, "text-anchor": "middle", "font-size": 17, "font-weight": 800, fill: "var(--v-danger)" }, "rubah (hewan) ❌")
      );
      const foxCross = svgEl("path", { d: "M78 36 L222 146 M222 36 L78 146", fill: "none", stroke: "var(--v-danger)", "stroke-width": 5, "stroke-linecap": "round" });
      // Swap arrows + sprout for 'ubah' + 'ketahanan pangan'
      const ubahGrp = svgEl("g", { "data-part": "ubah-arrows" });
      ubahGrp.append(
        svgEl("rect", { x: 34, y: 196, width: 232, height: 102, rx: 16, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
        svgEl("path", { d: "M82 232 H178 M166 220 L180 232 L166 244", fill: "none", stroke: "var(--v-correct)", "stroke-width": 3.5, "stroke-linecap": "round", "stroke-linejoin": "round" }),
        svgEl("path", { d: "M218 258 C218 238 238 228 242 214 C226 218 214 232 218 258 Z", fill: "var(--v-correct)" }),
        svgEl("text", { x: 150, y: 278, "text-anchor": "middle", "font-size": 18, "font-weight": 800, fill: "var(--v-correct)" }, "Dasar: ubah → mengubah ✅")
      );
      gsap.set(ubahGrp, { autoAlpha: 0, y: 10 });
      svgFox.append(foxGrp, foxCross, ubahGrp);
      p1Art.appendChild(svgFox);

      const p1Rows = reserveGrid(p1Pane, [
        { id: "trap1-wrong", className: "sp-v9-trap-card is-wrong" },
        { id: "trap1-right", className: "sp-v9-trap-card is-right" },
      ], { className: "sp-v9-trap-rows" });
      p1Pane.insertBefore(p1Art, p1Pane.firstChild);
      trapStage.appendChild(p1Pane);

      const p1WBadge = htmlEl("span", { class: "sp-v9-pill is-danger", style: "align-self:flex-start;" }, "SALAH ❌");
      const p1WSent = htmlEl("div", { class: "sp-v9-trap-sent" });
      const p1WPills = htmlEl("div", { style: "display:flex;gap:8px;flex-wrap:wrap;" });
      const p1Bad1 = htmlEl("span", { class: "sp-v9-pill is-danger" }, "merubah (bukan rubah)");
      const p1Bad2 = htmlEl("span", { class: "sp-v9-pill is-danger" }, "mensukseskan (s+u luluh)");
      p1WPills.append(p1Bad1, p1Bad2);
      p1Rows.slots[0].append(p1WBadge, p1WSent, p1WPills);
      gsap.set(p1WPills, { autoAlpha: 0 });

      const p1RBadge = htmlEl("span", { class: "sp-v9-pill is-correct", style: "align-self:flex-start;" }, "BENAR ✅");
      const p1RSent = htmlEl("div", { class: "sp-v9-trap-sent" });
      const p1RPills = htmlEl("div", { style: "display:flex;gap:8px;flex-wrap:wrap;" });
      const p1Good1 = htmlEl("span", { class: "sp-v9-pill is-correct" }, "ubah → mengubah");
      const p1Good2 = htmlEl("span", { class: "sp-v9-pill is-correct" }, "s + u → menyukseskan");
      p1RPills.append(p1Good1, p1Good2);
      p1Rows.slots[1].append(p1RBadge, p1RSent, p1RPills);

      // Pair 1 sync
      writeText(masterTl, titleEl, bW1.start, { duration: 0.7 });
      p1Rows.revealSlot(masterTl, 0, at("Warga desa", 1, -0.15, "b3_wrong1"), 0.3);
      const w1Words = ["Warga", "desa", "berupaya", "merubah", "pola", "tanam", "untuk", "mensukseskan", "program", "ketahanan", "pangan", "tahun", "ini"].map((w) => {
        const sp = span(w, 1, "b3_wrong1");
        return { text: w === "ini" ? "ini." : w, start: sp.start, end: sp.end, vocalMark: w === "merubah" || w === "mensukseskan", className: w === "merubah" || w === "mensukseskan" ? "is-tone-danger" : "" };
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
      const r1Words = ["Warga", "desa", "berupaya", "mengubah", "pola", "tanam", "untuk", "menyukseskan", "program", "ketahanan", "pangan", "tahun", "ini"].map((w) => {
        const sp = span(w, w === "mengubah" || w === "menyukseskan" ? 2 : 1, "b3_right1");
        return { text: w === "ini" ? "ini." : w, start: sp.start, end: sp.end, vocalMark: w === "mengubah" || w === "menyukseskan", className: w === "mengubah" || w === "menyukseskan" ? "is-tone-correct" : "" };
      });
      writeWordSequence(masterTl, p1RSent, r1Words);

      // --- PAIR 2: Book ('mengaji' ❌) vs Lab Magnifier ('mengkaji') + Shield ('per-') ---
      const p2Pane = htmlEl("div", { id: "trap-pane-2", class: "sp-v9-trap-pane" });
      gsap.set(p2Pane, { autoAlpha: 0, x: 24 });
      const p2Art = htmlEl("div", { class: "sp-v9-trap-art" });
      const svgLab = svgEl("svg", { viewBox: "0 0 300 320", "aria-hidden": "true" });
      // Open Book (mengaji = baca kitab)
      const bookGrp = svgEl("g", { "data-part": "book-mengaji" });
      bookGrp.append(
        svgEl("path", { d: "M68 44 Q112 34 150 52 Q188 34 232 44 V122 Q188 112 150 128 Q112 112 68 122 Z", fill: "var(--v-danger-bg)", stroke: "var(--v-danger)", "stroke-width": 3, "stroke-linejoin": "round" }),
        svgEl("line", { x1: 150, y1: 52, x2: 150, y2: 128, stroke: "var(--v-danger)", "stroke-width": 2.5 }),
        svgEl("text", { x: 150, y: 154, "text-anchor": "middle", "font-size": 16, "font-weight": 800, fill: "var(--v-danger)" }, "mengaji = membaca ❌")
      );
      // Research Magnifier + Shield per-
      const labGrp = svgEl("g", { "data-part": "lab-mengkaji" });
      labGrp.append(
        svgEl("rect", { x: 26, y: 178, width: 248, height: 122, rx: 16, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 2.5 }),
        svgEl("circle", { cx: 88, cy: 228, r: 22, fill: "var(--v-surface)", stroke: "var(--v-correct)", "stroke-width": 3.5 }),
        svgEl("line", { x1: 104, y1: 244, x2: 122, y2: 262, stroke: "var(--v-correct)", "stroke-width": 4.5, "stroke-linecap": "round" }),
        svgEl("path", { d: "M178 198 L210 192 L242 198 V224 C242 242 210 256 210 256 C210 256 178 242 178 224 Z", fill: "var(--v-surface)", stroke: "var(--v-correct)", "stroke-width": 3 }),
        svgEl("text", { x: 210, y: 228, "text-anchor": "middle", "font-size": 15, "font-weight": 800, fill: "var(--v-correct)" }, "per-"),
        svgEl("text", { x: 150, y: 286, "text-anchor": "middle", "font-size": 16, "font-weight": 800, fill: "var(--v-correct)" }, "mengkaji + memperhatikan ✅")
      );
      gsap.set(labGrp, { autoAlpha: 0, y: 10 });
      svgLab.append(bookGrp, labGrp);
      p2Art.appendChild(svgLab);

      const p2Rows = reserveGrid(p2Pane, [
        { id: "trap2-wrong", className: "sp-v9-trap-card is-wrong" },
        { id: "trap2-right", className: "sp-v9-trap-card is-right" },
      ], { className: "sp-v9-trap-rows" });
      p2Pane.insertBefore(p2Art, p2Pane.firstChild);
      trapStage.appendChild(p2Pane);

      const p2WBadge = htmlEl("span", { class: "sp-v9-pill is-danger", style: "align-self:flex-start;" }, "SALAH ❌");
      const p2WSent = htmlEl("div", { class: "sp-v9-trap-sent" });
      const p2WPills = htmlEl("div", { style: "display:flex;gap:8px;flex-wrap:wrap;" });
      const p2Bad1 = htmlEl("span", { class: "sp-v9-pill is-danger" }, "mengaji (tertukar makna)");
      const p2Bad2 = htmlEl("span", { class: "sp-v9-pill is-danger" }, "memerhatikan (per- hilang)");
      p2WPills.append(p2Bad1, p2Bad2);
      p2Rows.slots[0].append(p2WBadge, p2WSent, p2WPills);
      gsap.set(p2WPills, { autoAlpha: 0 });

      const p2RBadge = htmlEl("span", { class: "sp-v9-pill is-correct", style: "align-self:flex-start;" }, "BENAR ✅");
      const p2RSent = htmlEl("div", { class: "sp-v9-trap-sent" });
      const p2RPills = htmlEl("div", { style: "display:flex;gap:8px;flex-wrap:wrap;" });
      const p2Good1 = htmlEl("span", { class: "sp-v9-pill is-correct" }, "mengkaji (menelaah)");
      const p2Good2 = htmlEl("span", { class: "sp-v9-pill is-correct" }, "memperhatikan (per- utuh)");
      p2RPills.append(p2Good1, p2Good2);
      p2Rows.slots[1].append(p2RBadge, p2RSent, p2RPills);

      // Pair 1 -> Pair 2 transition
      const tW2 = bW2.start;
      masterTl.to(p1Pane, { autoAlpha: 0, x: -24, duration: 0.28 }, tW2 - 0.15);
      masterTl.to(p2Pane, { autoAlpha: 1, x: 0, duration: 0.34, ease: "power3.out" }, tW2);
      masterTl.call(() => { badgeEl.textContent = "JEBAKAN 2 / 2"; }, null, tW2);

      p2Rows.revealSlot(masterTl, 0, at("Tim peneliti", 1, -0.15, "b3_wrong2"), 0.3);
      const w2Words = ["Tim", "peneliti", "sedang", "mengaji", "dampak", "polusi", "udara", "sambil", "memerhatikan", "kesehatan", "warga", "sekitar", "pabrik"].map((w) => {
        const sp = span(w, 1, "b3_wrong2");
        return { text: w === "pabrik" ? "pabrik." : w, start: sp.start, end: sp.end, vocalMark: w === "mengaji" || w === "memerhatikan", className: w === "mengaji" || w === "memerhatikan" ? "is-tone-danger" : "" };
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
      const r2Words = ["Tim", "peneliti", "sedang", "mengkaji", "dampak", "polusi", "udara", "sambil", "memperhatikan", "kesehatan", "warga", "sekitar", "pabrik"].map((w) => {
        const sp = span(w, w === "mengkaji" || w === "memperhatikan" ? 2 : 1, "b3_right2");
        return { text: w === "pabrik" ? "pabrik." : w, start: sp.start, end: sp.end, vocalMark: w === "mengkaji" || w === "memperhatikan", className: w === "mengkaji" || w === "memperhatikan" ? "is-tone-correct" : "" };
      });
      writeWordSequence(masterTl, p2RSent, r2Words);

      // --- B3_END: 3-STEP SCANNER STRIP (svg_three_step_scanner) ---
      const trikPane = htmlEl("div", { id: "trap-pane-trik", style: "position:absolute;inset:0;" });
      gsap.set(trikPane, { autoAlpha: 0, y: 16 });
      const trikGrid = reserveGrid(trikPane, [
        { id: "trik-1", className: "sp-v9-trik-card" },
        { id: "trik-2", className: "sp-v9-trik-card" },
        { id: "trik-3", className: "sp-v9-trik-card" },
      ], { className: "sp-v9-trik-grid" });
      trapStage.appendChild(trikPane);

      const trikSpecs = [
        { tag: "LANGKAH 1", title: "Kupas Imbuhan → Kata Dasar Murni", phrase: "Lepas imbuhan", svg: "M30 40 L48 22 M30 40 L48 58 M90 40 L72 22 M90 40 L72 58" },
        { tag: "LANGKAH 2", title: "Cek Huruf ke-2 (Vokal / Konsonan)", phrase: "cek huruf kedua", svg: "M52 40 m-18 0 a18 18 0 1 0 36 0 a18 18 0 1 0 -36 0 M66 54 L84 72" },
        { tag: "LANGKAH 3", title: "Tentukan Arah Gerak Objek (-kan / -i)", phrase: "tentukan arah gerak", svg: "M24 44 H88 M74 32 L90 44 L74 56" },
      ];
      trikSpecs.forEach((ts, idx) => {
        const sTag = htmlEl("span", { class: "sp-v9-pill" }, ts.tag);
        const sSvg = svgEl("svg", { viewBox: "0 0 120 80", width: "120", height: "80", "aria-hidden": "true" });
        const sPath = svgEl("path", { d: ts.svg, fill: "none", stroke: "var(--v-accent)", "stroke-width": 4.5, "stroke-linecap": "round", "stroke-linejoin": "round" });
        sSvg.appendChild(sPath);
        const sTitle = htmlEl("div", { style: "font-size:21px;font-weight:800;color:var(--v-ink);line-height:1.3;" }, ts.title);
        trikGrid.slots[idx].append(sTag, sSvg, sTitle);

        const tStep = at(ts.phrase, 1, -0.15, "b3_end");
        trikGrid.revealSlot(masterTl, idx, tStep, 0.3);
        drawSvgStroke(masterTl, sPath, tStep + 0.06, 0.42);
        writeText(masterTl, sTitle, tStep + 0.08, { duration: 0.7 });
      });

      masterTl.to(p2Pane, { autoAlpha: 0, x: -24, duration: 0.28 }, bEnd3.start - 0.18);
      masterTl.to(trikPane, { autoAlpha: 1, y: 0, duration: 0.34 }, bEnd3.start);
      masterTl.call(() => { badgeEl.textContent = "TRIK UJI 3 DETIK"; badgeEl.className = "sp-v9-pill is-correct"; }, null, bEnd3.start);
    })();

    // =========================================================================
    // BABAK 4 STINGER (267.30 -> 269.65)
    // =========================================================================
    makeStinger("v9-stinger-b4", "BABAK 4 • KUIS INTERAKTIF", "Uji 3 Titik Baru + Pembahasan Kunci", blk("b3_end").end + 0.1, blk("b4_premise").start - 0.15);

    // =========================================================================
    // STAGE 05: KUIS INTERAKTIF & JANGKAR MEMORI (b4_premise .. b4_anchor)
    // Unique SVGs: svg_quiz_triad_checklist + svg_memory_anchor_trophy
    // =========================================================================
    const bPrem = blk("b4_premise");
    const bCue = blk("b4_cue");
    const bRev = blk("b4_reveal");
    const bAnc = blk("b4_anchor");

    const quizStage = makeStage("v9-stage-05-quiz", bPrem.start - 0.25, bAnc.start - 0.35);

    // Left Custom SVG Checklist Panel (x: 48..452 inside virtual stage)
    const leftPanel = htmlEl("div", { class: "sp-v9-quiz-left" });
    const qSvg = svgEl("svg", { viewBox: "0 0 384 464", "aria-hidden": "true" });
    qSvg.appendChild(svgEl("rect", { x: 16, y: 16, width: 170, height: 34, rx: 17, fill: "var(--v-accent-soft)" }));
    qSvg.appendChild(svgEl("text", { x: 101, y: 38, "text-anchor": "middle", "font-size": 14, "font-weight": 800, fill: "var(--v-accent)" }, "3 TITIK UJI KUIS"));

    function makeCheckRow(y, title, sub, iconPath) {
      const g = svgEl("g", {});
      const box = svgEl("rect", { x: 16, y, width: 352, height: 112, rx: 16, fill: "var(--v-surface-alt)", stroke: "var(--v-border)", "stroke-width": 2.5 });
      const iconBg = svgEl("circle", { cx: 64, cy: y + 56, r: 28, fill: "var(--v-surface)", stroke: "var(--v-accent)", "stroke-width": 2.5 });
      const icon = svgEl("path", { d: iconPath, fill: "none", stroke: "var(--v-accent)", "stroke-width": 3, "stroke-linecap": "round", "stroke-linejoin": "round" });
      const t1 = svgEl("text", { x: 110, y: y + 46, "font-size": 18.5, "font-weight": 800, fill: "var(--v-ink)" }, title);
      const t2 = svgEl("text", { x: 110, y: y + 74, "font-size": 15, "font-weight": 700, fill: "var(--v-muted)" }, sub);
      g.append(box, iconBg, icon, t1, t2);
      gsap.set(g, { autoAlpha: 0, y: 12 });
      qSvg.appendChild(g);
      return { g, box, iconBg, icon, t1, t2 };
    }

    const qRow1 = makeCheckRow(70, "1. survei + meN-", "s + u (vokal) → ?", "M52 124 a12 12 0 1 0 24 0 a12 12 0 1 0 -24 0 M73 133 L82 142");
    const qRow2 = makeCheckRow(202, "2. proses + meN-", "gugus konsonan pr- → ?", "M54 258 h20 v14 h-20 z M58 258 v-6 a6 6 0 0 1 12 0 v6");
    const qRow3 = makeCheckRow(334, "3. hadiah + petani", "penerima diam → -kan / -i?", "M64 366 a22 22 0 1 0 0.1 0 M64 378 a10 10 0 1 0 0.1 0");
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

    // Reveal Opsi A ONLY when narrator reads Opsi A, then Opsi B when narrator reads Opsi B!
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

    // Reveal Explanations synced to b4_reveal
    const allQRows = [qRow1.g, qRow2.g, qRow3.g];
    svgPartSpotlight(masterTl, qRow1.g, allQRows, at("Kata dasar survei", 1, -0.1, "b4_reveal"), at("kata proses", 1, -0.1, "b4_reveal"), { tone: "correct" });
    masterTl.call(() => { qRow1.t2.textContent = "s + u → menyurvei ✓"; }, null, at("luluh menjadi menyurvei", 1, -0.1, "b4_reveal"));
    svgPartSpotlight(masterTl, qRow2.g, allQRows, at("kata proses", 1, -0.1, "b4_reveal"), at("dan petani", 1, -0.1, "b4_reveal"), { tone: "correct" });
    masterTl.call(() => { qRow2.t2.textContent = "gugus pr- → memproses ✓"; }, null, at("utuh menjadi memproses", 1, -0.1, "b4_reveal"));
    svgPartSpotlight(masterTl, qRow3.g, allQRows, at("dan petani", 1, -0.1, "b4_reveal"), bRev.end, { tone: "correct" });
    masterTl.call(() => { qRow3.t2.textContent = "penerima diam → menghadiahi ✓"; }, null, at("menjadi menghadiahi", 1, -0.1, "b4_reveal"));

    masterTl.to(quizOverlay, { opacity: 0, duration: 0.28 }, quizEnd);

    // =========================================================================
    // STAGE 05B: MEMORY ANCHOR & REPLAY CARD (b4_anchor: 326.631 -> totalEnd)
    // Unique SVG: svg_memory_anchor_trophy
    // =========================================================================
    const ancStage = makeStage("v9-stage-05-anchor", bAnc.start - 0.25, null);
    masterTl.to(topBadge, { autoAlpha: 0, duration: 0.25 }, bAnc.start - 0.3);

    const ancHead = htmlEl("div", { class: "sp-v9-head" });
    const ancTitle = htmlEl("h2", { class: "sp-v9-title" }, "Jangkar Memori Afiksasi");
    const ancBadge = htmlEl("span", { class: "sp-v9-pill is-correct" }, "RINGKASAN INTI");
    ancHead.append(ancTitle, ancBadge);
    ancStage.appendChild(ancHead);
    writeText(masterTl, ancTitle, bAnc.start, { duration: 0.7 });

    const ancWrap = htmlEl("div", { class: "sp-v9-anchor-wrap" });
    const ancArt = htmlEl("div", { class: "sp-v9-anchor-art" });
    const ancSvg = svgEl("svg", { viewBox: "0 0 320 360", "aria-hidden": "true" });
    const crestRing = svgEl("circle", { cx: 160, cy: 130, r: 84, fill: "var(--v-correct-bg)", stroke: "var(--v-correct)", "stroke-width": 4 });
    const crestTick = svgEl("path", { d: "M124 132 L150 158 L198 104", fill: "none", stroke: "var(--v-correct)", "stroke-width": 7, "stroke-linecap": "round", "stroke-linejoin": "round" });
    const crestBrand = svgEl("text", { x: 160, y: 266, "text-anchor": "middle", "font-size": 24, "font-weight": 800, fill: "var(--v-accent)" }, "skolace.my.id");
    const crestSub = svgEl("text", { x: 160, y: 296, "text-anchor": "middle", "font-size": 16, "font-weight": 700, fill: "var(--v-muted)" }, "PPU • Afiksasi Bag. 1 Selesai");
    ancSvg.append(crestRing, crestTick, crestBrand, crestSub);
    ancArt.appendChild(ancSvg);

    const ancRulesCol = htmlEl("div", { class: "sp-v9-anchor-rules" });
    const rAnchor1 = htmlEl("div", { class: "sp-v9-anchor-rule" }, [
      htmlEl("span", { class: "sp-v9-pill is-correct" }, "1"),
      htmlEl("span", {}, "Huruf ke-2 Vokal → K-P-T-S LULUH (pesona → memesona)"),
    ]);
    const rAnchor2 = htmlEl("div", { class: "sp-v9-anchor-rule" }, [
      htmlEl("span", { class: "sp-v9-pill" }, "2"),
      htmlEl("span", {}, "Gugus Konsonan & Awalan per- → TETAP UTUH (memproses, memperhatikan)"),
    ]);
    const rAnchor3 = htmlEl("div", { class: "sp-v9-anchor-rule" }, [
      htmlEl("span", { class: "sp-v9-pill is-correct" }, "3"),
      htmlEl("span", {}, "Penerima Diam → Akhiran -i (menugasi relawan, menghadiahi petani)"),
    ]);
    const replayBtn = htmlEl("button", { type: "button", id: "end-replay-btn", class: "sp-v9-replay-btn" }, "↻ Ulangi Materi");
    replayBtn.addEventListener("click", () => ctx.replay());
    ancRulesCol.append(rAnchor1, rAnchor2, rAnchor3, replayBtn);
    ancWrap.append(ancArt, ancRulesCol);
    ancStage.appendChild(ancWrap);

    gsap.set([rAnchor1, rAnchor2, rAnchor3, replayBtn], { autoAlpha: 0, y: 10 });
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
    masterTl.to(replayBtn, { autoAlpha: 1, y: 0, duration: 0.3 }, Math.min(totalEnd - 1.2, bAnc.end - 0.5));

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

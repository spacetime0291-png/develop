(function () {
  "use strict";

  window.SkolAceCustomLessons = window.SkolAceCustomLessons || {};

  function build(masterTl, timeline, ctx, sceneData) {
    const WK = window.SkolAceWritingKit;
    const LK = window.SkolAceLayoutKit;
    const virtualStage = document.getElementById("virtual-stage") || ctx.activeZone;
    const { svg, activeZone, syncClock: clock } = ctx;

    if (!WK || !LK) {
      throw new Error("SkolAceWritingKit atau SkolAceLayoutKit belum termuat.");
    }
    if (!clock) {
      throw new Error("syncClock tidak tersedia pada ctx.");
    }

    if (svg) svg.innerHTML = "";
    if (virtualStage) {
      virtualStage.querySelectorAll(".ly-stage").forEach((n) => n.remove());
    }

    const svgEl = WK.svgEl;
    const at = (phrase, occ = 1, lead = -0.15, blockId = null) =>
      clock.atWord(phrase, occ, lead, blockId ? { blockId } : {});
    const blk = (blockId) => clock.blockSpan(blockId);

    const b1Hook = blk("b1_hook");
    const b1Sub1 = blk("b1_sub1");
    const b1Sub2 = blk("b1_sub2");
    const b1Sub3 = blk("b1_sub3");
    const b1End = blk("b1_end");
    const b2Setup = blk("b2_setup");
    const b2Step1 = blk("b2_step1");
    const b2Step2 = blk("b2_step2");
    const b2Step3 = blk("b2_step3");
    const b2End = blk("b2_end");
    const b3W1 = blk("b3_wrong1");
    const b3R1 = blk("b3_right1");
    const b3W2 = blk("b3_wrong2");
    const b3R2 = blk("b3_right2");
    const b3End = blk("b3_end");
    const b4Prem = blk("b4_premise");
    const b4Cue = blk("b4_cue");
    const b4Rev = blk("b4_reveal");
    const b4Anc = blk("b4_anchor");

    const qp = timeline.quiz_pause || {
      start: 348.03,
      end: 352.53,
      answer_start: 352.53,
      duration_sec: 4.5,
    };

    const T_SOFT = "color-mix(in srgb, var(--v-accent) 18%, transparent)";
    const T_DANGER_SOFT = "color-mix(in srgb, var(--v-danger) 18%, transparent)";
    const T_OK_SOFT = "color-mix(in srgb, var(--v-correct) 18%, transparent)";
    const T_SURF_ALT = "var(--v-surface-alt)";
    const T_SURF = "var(--v-surface)";
    const T_ACC = "var(--v-accent)";
    const T_INK = "var(--v-ink)";
    const T_MUTED = "var(--v-muted)";
    const T_DANGER = "var(--v-danger)";
    const T_OK = "var(--v-correct)";
    const T_BORDER = "var(--v-border)";

    // =========================================================================
    // INLINE DUOTONE SVG BUILDERS (11 UNIQUE SVGS, 100% CSS TOKENS)
    // =========================================================================

    function makeHookEarLensSvg() {
      const root = svgEl("svg", {
        viewBox: "0 0 480 180",
        preserveAspectRatio: "xMidYMid meet",
        class: "ly-ambient-float",
        style: "width:100%;height:100%;display:block;",
      });

      const gEar = svgEl("g", { "data-part": "ear" });
      gEar.appendChild(svgEl("rect", {
        x: 18, y: 18, width: 176, height: 144, rx: 22,
        fill: T_DANGER_SOFT, stroke: T_DANGER, "stroke-width": 2.4,
      }));
      gEar.appendChild(svgEl("circle", {
        cx: 82, cy: 82, r: 34, fill: T_SURF, stroke: T_DANGER, "stroke-width": 2.4,
      }));
      gEar.appendChild(svgEl("path", {
        d: "M 74 66 C 90 56, 102 72, 92 86 C 86 94, 88 104, 78 104 C 70 104, 68 96, 70 90",
        fill: "none", stroke: T_INK, "stroke-width": 3.4, "stroke-linecap": "round",
      }));
      gEar.appendChild(svgEl("text", {
        x: 106, y: 144, "text-anchor": "middle",
        fill: T_DANGER, "font-size": 18, "font-weight": 800,
      }, "TELINGA"));
      root.appendChild(gEar);

      const gWave = svgEl("g", { "data-part": "wave" });
      gWave.appendChild(svgEl("path", {
        d: "M 132 64 C 144 76, 144 94, 132 106",
        fill: "none", stroke: T_DANGER, "stroke-width": 3, "stroke-linecap": "round",
      }));
      gWave.appendChild(svgEl("path", {
        d: "M 148 54 C 164 72, 164 98, 148 116",
        fill: "none", stroke: T_DANGER, "stroke-width": 2.6, "stroke-linecap": "round",
      }));
      gWave.appendChild(svgEl("path", {
        d: "M 206 90 L 274 90",
        fill: "none", stroke: T_ACC, "stroke-width": 3, "stroke-dasharray": "7 6", class: "ly-dash-flow",
      }));
      root.appendChild(gWave);

      const gLens = svgEl("g", { "data-part": "lens" });
      gLens.appendChild(svgEl("rect", {
        x: 286, y: 18, width: 176, height: 144, rx: 22,
        fill: T_OK_SOFT, stroke: T_OK, "stroke-width": 2.4,
      }));
      gLens.appendChild(svgEl("circle", {
        cx: 368, cy: 78, r: 34, fill: T_SURF, stroke: T_ACC, "stroke-width": 3,
      }));
      gLens.appendChild(svgEl("path", {
        d: "M 392 102 L 414 124",
        fill: "none", stroke: T_ACC, "stroke-width": 4.5, "stroke-linecap": "round",
      }));
      gLens.appendChild(svgEl("path", {
        d: "M 353 78 L 364 89 L 385 66",
        fill: "none", stroke: T_OK, "stroke-width": 3.8, "stroke-linecap": "round", "stroke-linejoin": "round",
      }));
      root.appendChild(gLens);

      const gBadge = svgEl("g", { "data-part": "badge" });
      gBadge.appendChild(svgEl("text", {
        x: 374, y: 144, "text-anchor": "middle",
        fill: T_OK, "font-size": 18, "font-weight": 800,
      }, "LENSA EYD V"));
      gBadge.appendChild(svgEl("circle", {
        cx: 240, cy: 90, r: 18, fill: T_SURF, stroke: T_ACC, "stroke-width": 2.2,
      }));
      gBadge.appendChild(svgEl("text", {
        x: 240, y: 96, "text-anchor": "middle",
        fill: T_ACC, "font-size": 18, "font-weight": 800,
      }, "≠"));
      root.appendChild(gBadge);

      return { root };
    }

    function makeEarTrapSvg() {
      const root = svgEl("svg", {
        viewBox: "0 0 120 120",
        preserveAspectRatio: "xMidYMid meet",
        style: "width:100%;height:100%;display:block;",
      });
      const gEar = svgEl("g", { "data-part": "ear" });
      gEar.appendChild(svgEl("circle", {
        cx: 48, cy: 42, r: 28, fill: T_DANGER_SOFT, stroke: T_DANGER, "stroke-width": 2,
      }));
      gEar.appendChild(svgEl("path", {
        d: "M 42 30 C 54 22, 62 34, 54 45 C 50 51, 52 58, 44 58 C 38 58, 36 52, 38 47",
        fill: "none", stroke: T_INK, "stroke-width": 2.6, "stroke-linecap": "round",
      }));
      root.appendChild(gEar);

      const gWave = svgEl("g", { "data-part": "wave" });
      const w1 = svgEl("path", {
        d: "M 80 28 C 88 36, 88 48, 80 56",
        fill: "none", stroke: T_DANGER, "stroke-width": 2.2, "stroke-linecap": "round",
      });
      const w2 = svgEl("path", {
        d: "M 90 22 C 101 34, 101 50, 90 62",
        fill: "none", stroke: T_DANGER, "stroke-width": 2, "stroke-linecap": "round",
      });
      gWave.appendChild(w1);
      gWave.appendChild(w2);
      root.appendChild(gWave);

      const gCross = svgEl("g", { "data-part": "cross" });
      gCross.appendChild(svgEl("circle", { cx: 26, cy: 20, r: 10, fill: T_SURF, stroke: T_DANGER, "stroke-width": 1.8 }));
      gCross.appendChild(svgEl("path", {
        d: "M 22 16 L 30 24 M 30 16 L 22 24",
        fill: "none", stroke: T_DANGER, "stroke-width": 2, "stroke-linecap": "round",
      }));
      root.appendChild(gCross);

      return { root, w1, w2 };
    }

    function makeRulePrismSvg() {
      const root = svgEl("svg", {
        viewBox: "0 0 120 120",
        preserveAspectRatio: "xMidYMid meet",
        style: "width:100%;height:100%;display:block;",
      });
      const gBook = svgEl("g", { "data-part": "book" });
      gBook.appendChild(svgEl("rect", {
        x: 20, y: 14, width: 56, height: 56, rx: 10,
        fill: T_OK_SOFT, stroke: T_OK, "stroke-width": 2,
      }));
      gBook.appendChild(svgEl("path", {
        d: "M 32 30 L 64 30 M 32 42 L 60 42 M 32 54 L 52 54",
        fill: "none", stroke: T_INK, "stroke-width": 2.2, "stroke-linecap": "round",
      }));
      root.appendChild(gBook);

      const gLens = svgEl("g", { "data-part": "lens" });
      gLens.appendChild(svgEl("circle", {
        cx: 76, cy: 48, r: 16, fill: T_SURF, stroke: T_ACC, "stroke-width": 2.4,
      }));
      gLens.appendChild(svgEl("path", {
        d: "M 88 60 L 100 72", fill: "none", stroke: T_ACC, "stroke-width": 3, "stroke-linecap": "round",
      }));
      root.appendChild(gLens);

      const gCheck = svgEl("g", { "data-part": "check" });
      const chk = svgEl("path", {
        d: "M 70 48 L 74.5 52.5 L 83 43",
        fill: "none", stroke: T_OK, "stroke-width": 2.6, "stroke-linecap": "round", "stroke-linejoin": "round",
      });
      gCheck.appendChild(chk);
      root.appendChild(gCheck);

      return { root, chk };
    }

    function makeDuelDividerSvg() {
      const root = svgEl("svg", {
        viewBox: "0 0 56 56",
        preserveAspectRatio: "xMidYMid meet",
        style: "width:100%;height:100%;display:block;",
      });
      const gRing = svgEl("g", { "data-part": "ring" });
      gRing.appendChild(svgEl("circle", {
        cx: 28, cy: 28, r: 24, fill: T_SOFT, stroke: T_ACC, "stroke-width": 2,
      }));
      root.appendChild(gRing);

      const gArrow = svgEl("g", { "data-part": "arrow" });
      gArrow.appendChild(svgEl("path", {
        d: "M 16 28 L 40 28 M 34 22 L 40 28 L 34 34",
        fill: "none", stroke: T_INK, "stroke-width": 2.4, "stroke-linecap": "round", "stroke-linejoin": "round",
      }));
      root.appendChild(gArrow);

      const gSpark = svgEl("g", { "data-part": "spark" });
      gSpark.appendChild(svgEl("circle", { cx: 28, cy: 13, r: 3, fill: T_ACC }));
      root.appendChild(gSpark);

      return { root };
    }

    function makeLoupePointerSvg() {
      const root = svgEl("svg", {
        viewBox: "0 0 52 52",
        preserveAspectRatio: "xMidYMid meet",
        style: "width:40px;height:40px;position:absolute;top:0;left:0;pointer-events:none;opacity:0;",
      });
      const gRing = svgEl("g", { "data-part": "ring" });
      gRing.appendChild(svgEl("circle", {
        cx: 24, cy: 22, r: 14, fill: T_SOFT, stroke: T_ACC, "stroke-width": 2.4,
      }));
      gRing.appendChild(svgEl("circle", {
        cx: 24, cy: 22, r: 7, fill: T_SURF, stroke: T_ACC, "stroke-width": 1.4,
      }));
      root.appendChild(gRing);

      const gHandle = svgEl("g", { "data-part": "handle" });
      gHandle.appendChild(svgEl("path", {
        d: "M 34 32 L 45 43", fill: "none", stroke: T_INK, "stroke-width": 3.4, "stroke-linecap": "round",
      }));
      root.appendChild(gHandle);

      const gNib = svgEl("g", { "data-part": "nib" });
      gNib.appendChild(svgEl("path", {
        d: "M 24 38 L 20 48 L 28 48 Z", fill: T_ACC,
      }));
      root.appendChild(gNib);

      return { root };
    }

    function makeWrongShieldSvg() {
      const root = svgEl("svg", {
        viewBox: "0 0 56 56",
        preserveAspectRatio: "xMidYMid meet",
        style: "width:44px;height:44px;display:block;",
      });
      const gShield = svgEl("g", { "data-part": "shield" });
      gShield.appendChild(svgEl("path", {
        d: "M 28 6 L 48 14 V 30 C 48 41 39 48 28 52 C 17 48 8 41 8 30 V 14 Z",
        fill: T_DANGER_SOFT, stroke: T_DANGER, "stroke-width": 2.2,
      }));
      root.appendChild(gShield);

      const gX = svgEl("g", { "data-part": "xmark" });
      const xPath = svgEl("path", {
        d: "M 20 20 L 36 36 M 36 20 L 20 36",
        fill: "none", stroke: T_DANGER, "stroke-width": 3, "stroke-linecap": "round",
      });
      gX.appendChild(xPath);
      root.appendChild(gX);

      const gPulse = svgEl("g", { "data-part": "pulse" });
      gPulse.appendChild(svgEl("circle", { cx: 28, cy: 13, r: 2.5, fill: T_DANGER }));
      root.appendChild(gPulse);

      return { root, xPath };
    }

    function makeRightSealSvg() {
      const root = svgEl("svg", {
        viewBox: "0 0 56 56",
        preserveAspectRatio: "xMidYMid meet",
        style: "width:44px;height:44px;display:block;",
      });
      const gSeal = svgEl("g", { "data-part": "seal" });
      gSeal.appendChild(svgEl("circle", {
        cx: 28, cy: 28, r: 22, fill: T_OK_SOFT, stroke: T_OK, "stroke-width": 2.2,
      }));
      root.appendChild(gSeal);

      const gCheck = svgEl("g", { "data-part": "check" });
      const chk = svgEl("path", {
        d: "M 18 28 L 25 35 L 39 20",
        fill: "none", stroke: T_OK, "stroke-width": 3.2, "stroke-linecap": "round", "stroke-linejoin": "round",
      });
      gCheck.appendChild(chk);
      root.appendChild(gCheck);

      const gRing = svgEl("g", { "data-part": "ring" });
      gRing.appendChild(svgEl("circle", {
        cx: 28, cy: 28, r: 16, fill: "none", stroke: T_OK, "stroke-width": 1.2, "stroke-dasharray": "4 4",
      }));
      root.appendChild(gRing);

      return { root, chk };
    }

    function makePipeStationSvg(kind) {
      const root = svgEl("svg", {
        viewBox: "0 0 72 56",
        preserveAspectRatio: "xMidYMid meet",
        style: "width:64px;height:48px;display:block;margin:0 auto;",
      });
      const gFrame = svgEl("g", { "data-part": "frame" });
      gFrame.appendChild(svgEl("rect", {
        x: 6, y: 6, width: 60, height: 44, rx: 10,
        fill: T_SOFT, stroke: T_ACC, "stroke-width": 1.8,
      }));
      root.appendChild(gFrame);

      const gCore = svgEl("g", { "data-part": "core" });
      const gAccent = svgEl("g", { "data-part": "accent" });

      if (kind === "scan") {
        gCore.appendChild(svgEl("circle", { cx: 32, cy: 28, r: 11, fill: T_SURF, stroke: T_INK, "stroke-width": 2 }));
        gAccent.appendChild(svgEl("path", {
          d: "M 40 36 L 50 44", fill: "none", stroke: T_ACC, "stroke-width": 3, "stroke-linecap": "round",
        }));
      } else if (kind === "letter") {
        gCore.appendChild(svgEl("text", {
          x: 26, y: 34, "text-anchor": "middle", fill: T_DANGER, "font-size": 16, "font-weight": 800,
        }, "f"));
        gAccent.appendChild(svgEl("path", {
          d: "M 34 28 L 43 28", fill: "none", stroke: T_ACC, "stroke-width": 2.2, "stroke-linecap": "round",
        }));
        gAccent.appendChild(svgEl("text", {
          x: 50, y: 34, "text-anchor": "middle", fill: T_OK, "font-size": 16, "font-weight": 800,
        }, "v"));
      } else {
        gCore.appendChild(svgEl("rect", { x: 18, y: 15, width: 15, height: 11, rx: 3, fill: T_SURF, stroke: T_OK, "stroke-width": 1.6 }));
        gCore.appendChild(svgEl("rect", { x: 39, y: 15, width: 15, height: 11, rx: 3, fill: T_SURF, stroke: T_ACC, "stroke-width": 1.6 }));
        gAccent.appendChild(svgEl("rect", { x: 18, y: 31, width: 15, height: 11, rx: 3, fill: T_SURF, stroke: T_ACC, "stroke-width": 1.6 }));
        gAccent.appendChild(svgEl("rect", { x: 39, y: 31, width: 15, height: 11, rx: 3, fill: T_OK_SOFT, stroke: T_OK, "stroke-width": 1.8 }));
      }
      root.appendChild(gCore);
      root.appendChild(gAccent);
      return { root };
    }

    function makeQuizMedSvg() {
      const root = svgEl("svg", {
        viewBox: "0 0 220 120",
        preserveAspectRatio: "xMidYMid meet",
        class: "ly-ambient-float",
        style: "width:100%;height:100%;display:block;margin:0 auto;",
      });

      const gBoard = svgEl("g", { "data-part": "board" });
      gBoard.appendChild(svgEl("rect", {
        x: 18, y: 14, width: 102, height: 92, rx: 12,
        fill: T_SURF, stroke: T_ACC, "stroke-width": 2,
      }));
      gBoard.appendChild(svgEl("rect", {
        x: 46, y: 8, width: 46, height: 14, rx: 6,
        fill: T_SOFT, stroke: T_ACC, "stroke-width": 1.6,
      }));
      root.appendChild(gBoard);

      const gRx = svgEl("g", { "data-part": "rx" });
      gRx.appendChild(svgEl("text", {
        x: 36, y: 48, fill: T_ACC, "font-size": 16, "font-weight": 800,
      }, "Rx"));
      gRx.appendChild(svgEl("path", {
        d: "M 34 62 L 102 62 M 34 76 L 92 76 M 34 90 L 78 90",
        fill: "none", stroke: T_MUTED, "stroke-width": 2.2, "stroke-linecap": "round",
      }));
      root.appendChild(gRx);

      const gBottle = svgEl("g", { "data-part": "bottle" });
      gBottle.appendChild(svgEl("rect", {
        x: 142, y: 36, width: 54, height: 68, rx: 12,
        fill: T_OK_SOFT, stroke: T_OK, "stroke-width": 2,
      }));
      gBottle.appendChild(svgEl("rect", {
        x: 152, y: 24, width: 34, height: 12, rx: 4,
        fill: T_SURF_ALT, stroke: T_OK, "stroke-width": 1.8,
      }));
      gBottle.appendChild(svgEl("path", {
        d: "M 169 56 V 82 M 156 69 H 182",
        fill: "none", stroke: T_OK, "stroke-width": 3.2, "stroke-linecap": "round",
      }));
      root.appendChild(gBottle);

      const gCheck = svgEl("g", { "data-part": "check" });
      gCheck.appendChild(svgEl("circle", {
        cx: 118, cy: 96, r: 14, fill: T_SURF, stroke: T_OK, "stroke-width": 2,
      }));
      gCheck.appendChild(svgEl("path", {
        d: "M 112 96 L 116 100 L 125 91",
        fill: "none", stroke: T_OK, "stroke-width": 2.4, "stroke-linecap": "round", "stroke-linejoin": "round",
      }));
      root.appendChild(gCheck);

      return { root };
    }

    function makeAnchorCompassSvg() {
      const root = svgEl("svg", {
        viewBox: "0 0 220 110",
        preserveAspectRatio: "xMidYMid meet",
        class: "ly-ambient-float",
        style: "width:100%;height:100%;display:block;margin:0 auto;",
      });

      const gShield = svgEl("g", { "data-part": "shield" });
      gShield.appendChild(svgEl("rect", {
        x: 24, y: 12, width: 172, height: 86, rx: 18,
        fill: T_SOFT, stroke: T_ACC, "stroke-width": 2,
      }));
      root.appendChild(gShield);

      const gKey = svgEl("g", { "data-part": "key" });
      gKey.appendChild(svgEl("circle", {
        cx: 74, cy: 55, r: 20, fill: T_SURF, stroke: T_ACC, "stroke-width": 2.4,
      }));
      gKey.appendChild(svgEl("circle", {
        cx: 74, cy: 55, r: 7, fill: T_OK_SOFT, stroke: T_OK, "stroke-width": 1.6,
      }));
      const shaft = svgEl("path", {
        d: "M 94 55 H 164 M 144 55 V 67 M 158 55 V 71",
        fill: "none", stroke: T_INK, "stroke-width": 3, "stroke-linecap": "round",
      });
      gKey.appendChild(shaft);
      root.appendChild(gKey);

      const gSpark = svgEl("g", { "data-part": "spark" });
      gSpark.appendChild(svgEl("text", {
        x: 132, y: 38, "text-anchor": "middle", fill: T_OK, "font-size": 16, "font-weight": 800,
      }, "EYD V ✓"));
      root.appendChild(gSpark);

      return { root, shaft };
    }

    // =========================================================================
    // STAGE 1: FOCAL CENTER — b1_hook (0.00 .. b1Sub1.start - 0.45)
    // =========================================================================
    const st1End = b1Sub1.start - 0.45;
    const st1 = LK.createStage(virtualStage, masterTl, {
      id: "st-hook",
      archetype: "focal-center",
      start: 0,
      end: st1End,
    });
    const hook = LK.focalCenter(st1, {
      eyebrow: "PBM • KATA SERAPAN & BAKU",
      eyebrowTone: "accent",
      title: "4 Kata Akrab yang Sering Menjebak",
      heroText: "analisa • aktifitas • resiko • karir",
      chips: [
        { label: "1. Akhiran -sis", tone: "accent" },
        { label: "2. Huruf f / v / p", tone: "accent" },
        { label: "3. Vokal Jebakan", tone: "accent" },
        { label: "4. Konsonan Serapan", tone: "accent" },
      ],
      subtext: "Akrab di telinga, namun salah telak menurut kaidah EYD V.",
    });
    const hookSvg = makeHookEarLensSvg();
    hook.svgSlot.appendChild(hookSvg.root);

    const hookTokens = LK.renderTokens(hook.heroWrite, [
      { key: "w1", text: "analisa" },
      { key: "sep1", text: "•" },
      { key: "w2", text: "aktifitas" },
      { key: "sep2", text: "•" },
      { key: "w3", text: "resiko" },
      { key: "sep3", text: "•" },
      { key: "w4", text: "karir" },
    ]);
    LK.fitAll(st1);

    WK.writeText(masterTl, hook.eyebrowWrite, 0.05, { duration: 0.45 });
    WK.writeText(masterTl, hook.titleWrite, Math.max(0.55, b1Hook.start - 0.15), { duration: 0.75 });
    LK.spotlightSvgPart(masterTl, hookSvg.root, "ear", b1Hook.start + 0.35, 1.4);

    LK.highlightToken(masterTl, hookTokens.tokens.w1, at("analisa", 1, -0.08, "b1_hook"), 1.0, "danger");
    LK.spotlightSvgPart(masterTl, hookSvg.root, "wave", at("analisa", 1, -0.08, "b1_hook"), 1.2);

    LK.highlightToken(masterTl, hookTokens.tokens.w2, at("aktifitas", 1, -0.08, "b1_hook"), 1.0, "danger");
    LK.spotlightSvgPart(masterTl, hookSvg.root, "ear", at("aktifitas", 1, -0.08, "b1_hook"), 1.05);

    LK.highlightToken(masterTl, hookTokens.tokens.w3, at("resiko", 1, -0.08, "b1_hook"), 0.85, "danger");
    LK.spotlightSvgPart(masterTl, hookSvg.root, "wave", at("resiko", 1, -0.08, "b1_hook"), 0.9);

    LK.highlightToken(masterTl, hookTokens.tokens.w4, at("karir", 1, -0.08, "b1_hook"), 0.95, "danger");
    LK.spotlightSvgPart(masterTl, hookSvg.root, "ear", at("karir", 1, -0.08, "b1_hook"), 1.0);

    WK.writeText(masterTl, hook.subWrite, at("Telingamu menganggap", 1, -0.1, "b1_hook"), { duration: 0.9 });

    const tSalah = at("keempatnya SALAH telak", 1, -0.08, "b1_hook");
    LK.spotlightSvgPart(masterTl, hookSvg.root, "lens", tSalah, 1.5);
    LK.swapWord(masterTl, hookTokens.tokens.w1, "analisis", tSalah);
    LK.swapWord(masterTl, hookTokens.tokens.w2, "aktivitas", tSalah + 0.35);
    LK.swapWord(masterTl, hookTokens.tokens.w3, "risiko", tSalah + 0.7);
    LK.swapWord(masterTl, hookTokens.tokens.w4, "karier", tSalah + 1.05);

    LK.spotlightSvgPart(masterTl, hookSvg.root, "badge", at("EYD lima", 1, -0.08, "b1_hook"), 1.2);
    if (hook.chips && hook.chips.length) {
      const tChips = at("empat kelas pola", 1, -0.1, "b1_hook");
      const chipRoots = hook.chips.map((c) => c.root).filter(Boolean);
      chipRoots.forEach((chipEl, idx) => {
        LK.focusItem(masterTl, tChips + idx * 0.35, chipEl, chipRoots);
      });
      LK.resetFocus(masterTl, b1Hook.end - 0.1, chipRoots);
    }

    // =========================================================================
    // STAGE 2: RADIAL MAP — b1_sub1 + b1_sub2 (b1Sub1.start - 0.15 .. b1Sub3.start - 0.45)
    // =========================================================================
    const st2Start = b1Sub1.start - 0.15;
    const st2End = b1Sub3.start - 0.45;
    const st2 = LK.createStage(virtualStage, masterTl, {
      id: "st-map",
      archetype: "radial-map",
      start: st2Start,
      end: st2End,
    });
    const rMap = LK.radialMap(st2, {
      title: "Peta 4 Kelas Pola Kata Baku EYD V",
      badge: "KERANGKA INTI",
      badgeTone: "accent",
      hubTitle: "4 Kelas EYD V",
      hubSub: "Kenali pola, bukan hafal kamus",
      branches: [
        {
          num: "1",
          title: "Akhiran Asing",
          rule: "Serapan Yunani & Inggris tetap -sis dan -ik.",
          example: "analisis • hipotesis",
          tone: "accent",
        },
        {
          num: "2",
          title: "Bunyi f / v / p",
          rule: "-if + -itas wajib v; serapan lama pakai p.",
          example: "aktivitas • produktivitas • napas • pikir",
          tone: "accent",
        },
        {
          num: "3",
          title: "Vokal Jebakan",
          rule: "Jaga vokal i/e, a/e, dan deret vokal ie.",
          example: "risiko • sekadar • karier",
          tone: "accent",
        },
        {
          num: "4",
          title: "Konsonan Serapan",
          rule: "Jaga akar Arab (z/s) & gugus konsonan ks.",
          example: "izin • asas • kompleks",
          tone: "accent",
        },
      ],
    });

    const b1Ex = LK.renderTokens(rMap.branches[0].exampleWrite, [
      { key: "analisis", text: "analisis" },
      { key: "hipotesis", text: "hipotesis" },
    ]);
    const b2Ex = LK.renderTokens(rMap.branches[1].exampleWrite, [
      { key: "aktivitas", text: "aktivitas" },
      { key: "produktivitas", text: "produktivitas" },
      { key: "napas", text: "napas" },
      { key: "pikir", text: "pikir" },
    ]);
    const b3Ex = LK.renderTokens(rMap.branches[2].exampleWrite, [
      { key: "risiko", text: "risiko" },
      { key: "sekadar", text: "sekadar" },
      { key: "karier", text: "karier" },
    ]);
    const b4Ex = LK.renderTokens(rMap.branches[3].exampleWrite, [
      { key: "izin", text: "izin" },
      { key: "asas", text: "asas" },
      { key: "kompleks", text: "kompleks" },
    ]);

    LK.fitAll(st2);

    const allBranches = rMap.branches.map((b) => b.root);
    WK.writeText(masterTl, rMap.titleWrite, st2Start + 0.05, { duration: 0.75 });
    WK.writeText(masterTl, rMap.hubTitleWrite, at("bukan menghafal kamus", 1, -0.1, "b1_sub1"), { duration: 0.55 });
    WK.writeText(masterTl, rMap.hubSubWrite, at("empat kelas pola", 1, -0.1, "b1_sub1"), { duration: 0.7 });

    // Branch 1
    const tK1 = at("Kelas satu", 1, -0.12, "b1_sub1");
    LK.revealItem(masterTl, rMap.branches[0].root, tK1);
    if (rMap.connectorLines[0]) {
      LK.revealItem(masterTl, rMap.connectorLines[0], tK1, { y: 0, dur: 0.25 });
      WK.drawSvgStroke(masterTl, rMap.connectorLines[0], tK1, 0.55);
    }
    LK.focusItem(masterTl, tK1, rMap.branches[0].root, allBranches);
    WK.writeText(masterTl, rMap.branches[0].titleWrite, tK1, { duration: 0.55 });
    WK.writeText(masterTl, rMap.branches[0].ruleWrite, at("bahasa Yunani", 1, -0.12, "b1_sub1"), { duration: 0.85 });
    LK.highlightToken(masterTl, b1Ex.tokens.analisis, at("analisis", 1, -0.06, "b1_sub1"), 1.0, "correct");
    LK.highlightToken(masterTl, b1Ex.tokens.hipotesis, at("hipotesis", 1, -0.06, "b1_sub1"), 1.1, "correct");

    // Branch 2
    const tK2 = at("Kelas dua", 1, -0.12, "b1_sub1");
    LK.revealItem(masterTl, rMap.branches[1].root, tK2);
    if (rMap.connectorLines[1]) {
      LK.revealItem(masterTl, rMap.connectorLines[1], tK2, { y: 0, dur: 0.25 });
      WK.drawSvgStroke(masterTl, rMap.connectorLines[1], tK2, 0.55);
    }
    LK.focusItem(masterTl, tK2, rMap.branches[1].root, allBranches);
    WK.writeText(masterTl, rMap.branches[1].titleWrite, tK2, { duration: 0.55 });
    WK.writeText(masterTl, rMap.branches[1].ruleWrite, at("berakhiran if", 1, -0.12, "b1_sub1"), { duration: 0.9 });
    LK.highlightToken(masterTl, b2Ex.tokens.aktivitas, at("aktivitas", 1, -0.06, "b1_sub1"), 0.95, "correct");
    LK.highlightToken(masterTl, b2Ex.tokens.produktivitas, at("produktivitas", 1, -0.06, "b1_sub1"), 1.2, "correct");
    LK.highlightToken(masterTl, b2Ex.tokens.napas, at("napas", 1, -0.06, "b1_sub1"), 0.95, "accent");
    LK.highlightToken(masterTl, b2Ex.tokens.pikir, at("pikir", 1, -0.06, "b1_sub1"), 1.1, "accent");

    // Branch 3
    const tK3 = at("Kelas tiga", 1, -0.12, "b1_sub2");
    LK.revealItem(masterTl, rMap.branches[2].root, tK3);
    if (rMap.connectorLines[2]) {
      LK.revealItem(masterTl, rMap.connectorLines[2], tK3, { y: 0, dur: 0.25 });
      WK.drawSvgStroke(masterTl, rMap.connectorLines[2], tK3, 0.55);
    }
    LK.focusItem(masterTl, tK3, rMap.branches[2].root, allBranches);
    WK.writeText(masterTl, rMap.branches[2].titleWrite, tK3, { duration: 0.55 });
    WK.writeText(masterTl, rMap.branches[2].ruleWrite, at("vokal jebakan", 1, -0.05, "b1_sub2"), { duration: 0.85 });
    LK.highlightToken(masterTl, b3Ex.tokens.risiko, at("risiko", 1, -0.06, "b1_sub2"), 1.4, "correct");
    LK.highlightToken(masterTl, b3Ex.tokens.sekadar, at("sekadar", 1, -0.06, "b1_sub2"), 1.5, "correct");
    LK.highlightToken(masterTl, b3Ex.tokens.karier, at("karier", 1, -0.06, "b1_sub2"), 2.1, "correct");

    // Branch 4
    const tK4 = at("Kelas empat", 1, -0.12, "b1_sub2");
    LK.revealItem(masterTl, rMap.branches[3].root, tK4);
    if (rMap.connectorLines[3]) {
      LK.revealItem(masterTl, rMap.connectorLines[3], tK4, { y: 0, dur: 0.25 });
      WK.drawSvgStroke(masterTl, rMap.connectorLines[3], tK4, 0.55);
    }
    LK.focusItem(masterTl, tK4, rMap.branches[3].root, allBranches);
    WK.writeText(masterTl, rMap.branches[3].titleWrite, tK4, { duration: 0.55 });
    WK.writeText(masterTl, rMap.branches[3].ruleWrite, at("konsonan serapan", 1, -0.05, "b1_sub2"), { duration: 0.85 });
    LK.highlightToken(masterTl, b4Ex.tokens.izin, at("izin", 1, -0.06, "b1_sub2"), 1.5, "correct");
    LK.highlightToken(masterTl, b4Ex.tokens.asas, at("asas", 1, -0.06, "b1_sub2"), 1.5, "correct");
    LK.highlightToken(masterTl, b4Ex.tokens.kompleks, at("kompleks", 1, -0.06, "b1_sub2"), 1.8, "correct");
    LK.resetFocus(masterTl, b1Sub2.end - 0.15, allBranches);

    // =========================================================================
    // STAGE 3: CONTRAST DUEL — b1_sub3 + b1_end (b1Sub3.start - 0.15 .. b2Setup.start - 0.45)
    // =========================================================================
    const st3Start = b1Sub3.start - 0.15;
    const st3End = b2Setup.start - 0.45;
    const st3 = LK.createStage(virtualStage, masterTl, {
      id: "st-logic",
      archetype: "contrast-duel",
      start: st3Start,
      end: st3End,
    });
    const duel = LK.contrastDuel(st3, {
      title: "Logika Pembeda: Telinga vs EYD V",
      badge: "PRINSIP KUNCI",
      left: {
        badge: "JEBAKAN HARIAN",
        title: "Pelafalan Santai",
        hero: "Andalkan Telinga",
        body: "Terasa akrab di lidah, namun sering menyimpang dari ejaan baku.",
        tone: "danger",
      },
      right: {
        badge: "ATURAN RESMI",
        title: "Kaidah EYD V",
        hero: "Asal & Morfologi",
        body: "Ikuti bentuk asal bahasa sumber dan perubahan huruf teratur.",
        tone: "correct",
      },
      note: "Daftar lengkap 4 kelas pola tersedia di tabel rujukan bawah layar ↓",
    });

    const earSvg = makeEarTrapSvg();
    const prismSvg = makeRulePrismSvg();
    const divSvg = makeDuelDividerSvg();
    if (duel.left.svgSlot) duel.left.svgSlot.appendChild(earSvg.root);
    if (duel.right.svgSlot) duel.right.svgSlot.appendChild(prismSvg.root);
    if (duel.dividerSvgSlot) duel.dividerSvgSlot.appendChild(divSvg.root);

    LK.fitAll(st3);

    const duelSides = [duel.left.root, duel.right.root];
    WK.writeText(masterTl, duel.titleWrite, st3Start + 0.05, { duration: 0.7 });

    const tEar = at("Telinga kita", 1, -0.1, "b1_sub3");
    LK.focusItem(masterTl, tEar, duel.left.root, duelSides);
    WK.writeText(masterTl, duel.left.heroWrite, tEar, { duration: 0.55 });
    WK.drawSvgStroke(masterTl, earSvg.w1, tEar + 0.2, 0.45);
    WK.drawSvgStroke(masterTl, earSvg.w2, tEar + 0.35, 0.45);
    LK.spotlightSvgPart(masterTl, earSvg.root, "cross", at("pelafalan santai", 1, -0.05, "b1_sub3"), 1.3);
    WK.writeText(masterTl, duel.left.bodyWrite, at("pelafalan santai", 1, -0.05, "b1_sub3"), { duration: 0.8 });

    const tBaku = at("penulisan baku", 1, -0.1, "b1_sub3");
    LK.revealItem(masterTl, duel.right.root, tBaku);
    LK.focusItem(masterTl, tBaku, duel.right.root, duelSides);
    LK.spotlightSvgPart(masterTl, divSvg.root, "arrow", tBaku - 0.15, 0.9);
    WK.writeText(masterTl, duel.right.heroWrite, tBaku, { duration: 0.6 });
    WK.drawSvgStroke(masterTl, prismSvg.chk, at("asal bahasa sumber", 1, -0.08, "b1_sub3"), 0.55);
    LK.spotlightSvgPart(masterTl, prismSvg.root, "lens", at("perubahan morfologi", 1, -0.08, "b1_sub3"), 1.3);
    WK.writeText(masterTl, duel.right.bodyWrite, at("asal bahasa sumber", 1, -0.05, "b1_sub3"), { duration: 0.85 });

    LK.resetFocus(masterTl, b1End.start - 0.1, duelSides);
    WK.writeText(masterTl, duel.noteWrite, at("Akhiran Asing", 1, -0.12, "b1_end"), { duration: 1.0 });
    LK.spotlightSvgPart(masterTl, prismSvg.root, "book", at("Bunyi ef vee pe", 1, -0.05, "b1_end"), 1.1);
    LK.spotlightSvgPart(masterTl, divSvg.root, "spark", at("Vokal Jebakan", 1, -0.05, "b1_end"), 1.0);
    LK.spotlightSvgPart(masterTl, prismSvg.root, "check", at("tabel rujukan bawah layar", 1, -0.08, "b1_end"), 1.8);

    // =========================================================================
    // STAGE 4: WORKBENCH EDITORIAL — b2_setup..b2_end (b2Setup.start - 0.15 .. b3W1.start - 0.45)
    // =========================================================================
    const st4Start = b2Setup.start - 0.15;
    const st4End = b3W1.start - 0.45;
    const st4 = LK.createStage(virtualStage, masterTl, {
      id: "st-workbench",
      archetype: "workbench-editorial",
      start: st4Start,
      end: st4End,
    });
    const wb1 = LK.workbenchEditorial(st4, {
      title: "Bedah Kalimat Multi-Cacat (3 Cacat)",
      badge: "WORKED EXAMPLE",
      cols: 3,
      tokens: [
        { key: "def1", text: "Analisa" },
        { key: "t1", text: "pakar" },
        { key: "t2", text: "ekonomi" },
        { key: "t3", text: "menunjukkan" },
        { key: "t4", text: "bahwa" },
        { key: "def2", text: "aktifitas" },
        { key: "t5", text: "pasar" },
        { key: "t6", text: "digital" },
        { key: "t7", text: "memiliki" },
        { key: "def3", text: "resiko" },
        { key: "t8", text: "fluktuasi" },
        { key: "t9", text: "tinggi." },
      ],
      notes: [
        {
          num: "1",
          title: "Cacat 1: Akhiran -sis",
          body: "Serapan Yunani wajib memakai akhiran -sis bukan -sa.",
          diffOld: "Analisa",
          diffNew: "Analisis",
          tone: "accent",
        },
        {
          num: "2",
          title: "Cacat 2: Huruf v",
          body: "Kata dasar aktif + -itas mengubah bunyi f menjadi v.",
          diffOld: "aktifitas",
          diffNew: "aktivitas",
          tone: "accent",
        },
        {
          num: "3",
          title: "Cacat 3: Vokal i",
          body: "Serapan Belanda risiko mempertahankan vokal i asli.",
          diffOld: "resiko",
          diffNew: "risiko",
          tone: "accent",
        },
      ],
    });

    const loupe1 = makeLoupePointerSvg();
    if (wb1.overlayEl) wb1.overlayEl.appendChild(loupe1.root);
    LK.fitAll(st4);

    const wb1Notes = wb1.notes.map((n) => n.root);
    WK.writeText(masterTl, wb1.titleWrite, st4Start + 0.05, { duration: 0.75 });

    // b2_setup typing + scan
    const tWbTypeStart = at("Analisa pakar ekonomi", 1, -0.12, "b2_setup");
    wb1.tokenList.forEach((tok, idx) => {
      if (tok.writeEl) {
        WK.writeText(masterTl, tok.writeEl, tWbTypeStart + idx * 0.22, { duration: 0.2 });
      }
    });
    LK.highlightToken(masterTl, wb1.tokens.def1, at("Analisa", 1, -0.06, "b2_setup"), 1.0, "danger");
    LK.highlightToken(masterTl, wb1.tokens.def2, at("aktifitas", 1, -0.06, "b2_setup"), 1.0, "danger");
    LK.highlightToken(masterTl, wb1.tokens.def3, at("resiko", 1, -0.06, "b2_setup"), 1.0, "danger");

    // b2_step1: Analisa -> Analisis
    const tS1 = at("Cacat pertama", 1, -0.1, "b2_step1");
    LK.revealItem(masterTl, wb1.notes[0].root, tS1);
    LK.focusItem(masterTl, tS1, wb1.notes[0].root, wb1Notes);
    masterTl.to(loupe1.root, { opacity: 1, duration: 0.25 }, tS1);
    masterTl.add(LK.pointAt(st4, loupe1.root, wb1.tokens.def1, { offsetY: -18, duration: 0.45 }), tS1);
    LK.highlightToken(masterTl, wb1.tokens.def1, at("analisa", 1, -0.05, "b2_step1"), 1.4, "danger");
    WK.writeText(masterTl, wb1.notes[0].titleWrite, tS1 + 0.1, { duration: 0.5 });
    WK.writeText(masterTl, wb1.notes[0].bodyWrite, at("akhiran asing", 1, -0.1, "b2_step1"), { duration: 0.85 });
    LK.spotlightSvgPart(masterTl, loupe1.root, "ring", at("akhiran sis", 1, -0.05, "b2_step1"), 1.1);
    LK.swapWord(masterTl, wb1.tokens.def1, "Analisis", at("kita ganti menjadi analisis", 1, -0.05, "b2_step1"), "-sis");
    LK.spotlightSvgPart(masterTl, loupe1.root, "nib", at("huruf i dan es", 1, -0.05, "b2_step1"), 1.0);

    // b2_step2: aktifitas -> aktivitas
    const tS2 = at("Cacat kedua", 1, -0.1, "b2_step2");
    LK.revealItem(masterTl, wb1.notes[1].root, tS2);
    LK.focusItem(masterTl, tS2, wb1.notes[1].root, wb1Notes);
    masterTl.add(LK.pointAt(st4, loupe1.root, wb1.tokens.def2, { offsetY: -18, duration: 0.45 }), tS2);
    LK.highlightToken(masterTl, wb1.tokens.def2, at("aktifitas", 1, -0.05, "b2_step2"), 1.4, "danger");
    WK.writeText(masterTl, wb1.notes[1].titleWrite, tS2 + 0.1, { duration: 0.5 });
    WK.writeText(masterTl, wb1.notes[1].bodyWrite, at("Kata dasar aktif", 1, -0.1, "b2_step2"), { duration: 0.85 });
    LK.spotlightSvgPart(masterTl, loupe1.root, "ring", at("akhiran itas", 1, -0.05, "b2_step2"), 1.1);
    LK.swapWord(masterTl, wb1.tokens.def2, "aktivitas", at("Ubah aktifitas menjadi aktivitas", 1, -0.05, "b2_step2"), "f → v");
    LK.spotlightSvgPart(masterTl, loupe1.root, "nib", at("huruf vee", 1, -0.05, "b2_step2"), 1.0);

    // b2_step3: resiko -> risiko
    const tS3 = at("Cacat ketiga", 1, -0.1, "b2_step3");
    LK.revealItem(masterTl, wb1.notes[2].root, tS3);
    LK.focusItem(masterTl, tS3, wb1.notes[2].root, wb1Notes);
    masterTl.add(LK.pointAt(st4, loupe1.root, wb1.tokens.def3, { offsetY: -18, duration: 0.45 }), tS3);
    LK.highlightToken(masterTl, wb1.tokens.def3, at("resiko", 1, -0.05, "b2_step3"), 1.4, "danger");
    WK.writeText(masterTl, wb1.notes[2].titleWrite, tS3 + 0.1, { duration: 0.5 });
    WK.writeText(masterTl, wb1.notes[2].bodyWrite, at("bahasa Belanda", 1, -0.1, "b2_step3"), { duration: 0.85 });
    LK.spotlightSvgPart(masterTl, loupe1.root, "ring", at("vokal e", 1, -0.05, "b2_step3"), 1.1);
    LK.swapWord(masterTl, wb1.tokens.def3, "risiko", at("perbaiki kata resiko menjadi risiko", 1, -0.05, "b2_step3"), "e → i");
    LK.spotlightSvgPart(masterTl, loupe1.root, "nib", at("huruf i", 1, -0.05, "b2_step3"), 1.0);

    // b2_end: read clean sentence
    masterTl.to(loupe1.root, { opacity: 0, duration: 0.25 }, at("dibedah tuntas", 1, -0.05, "b2_end"));
    LK.resetFocus(masterTl, at("kalimat bakunya", 1, -0.08, "b2_end"), wb1Notes);
    LK.highlightToken(masterTl, wb1.tokens.def1, at("analisis", 1, -0.06, "b2_end"), 1.2, "correct");
    LK.highlightToken(masterTl, wb1.tokens.def2, at("aktivitas", 1, -0.06, "b2_end"), 1.2, "correct");
    LK.highlightToken(masterTl, wb1.tokens.def3, at("risiko", 1, -0.06, "b2_end"), 1.4, "correct");

    // =========================================================================
    // STAGE 5: CONTRAST STACK — b3_wrong1 + b3_right1 (b3W1.start - 0.15 .. b3W2.start - 0.45)
    // =========================================================================
    const st5Start = b3W1.start - 0.15;
    const st5End = b3W2.start - 0.45;
    const st5 = LK.createStage(virtualStage, masterTl, {
      id: "st-contrast1",
      archetype: "contrast-stack",
      start: st5Start,
      end: st5End,
    });
    const cs1 = LK.contrastStack(st5, {
      title: "Radar Jebakan 1: sekadar & karier",
      badge: "LAB KONTRAS",
      wrongLabel: "TIDAK BAKU",
      rightLabel: "BAKU EYD V",
      wrongSentence: "Keputusan pindah divisi itu bukan sekedar ambisi pribadi melainkan strategi karir jangka panjang.",
      rightSentence: "Keputusan pindah divisi itu bukan sekadar ambisi pribadi melainkan strategi karier jangka panjang.",
      wrongNote: "Huruf e pada sekedar & bunyi karir terasa akrab, padahal salah.",
      rightNote: "Kata dasar kadar wajib pakai a (sekadar) • karier pakai i + e.",
    });

    const wrongSvg1 = makeWrongShieldSvg();
    const rightSvg1 = makeRightSealSvg();
    if (cs1.wrongIconSlot) cs1.wrongIconSlot.appendChild(wrongSvg1.root);
    if (cs1.rightIconSlot) cs1.rightIconSlot.appendChild(rightSvg1.root);

    const cs1WrongToks = LK.renderTokens(cs1.wrongWrite, [
      { key: "a1", text: "Keputusan pindah divisi itu bukan" },
      { key: "sekedar", text: "sekedar" },
      { key: "a2", text: "ambisi pribadi melainkan strategi" },
      { key: "karir", text: "karir" },
      { key: "a3", text: "jangka panjang." },
    ]);
    const cs1RightToks = LK.renderTokens(cs1.rightWrite, [
      { key: "b1", text: "Keputusan pindah divisi itu bukan" },
      { key: "sekadar", text: "sekadar" },
      { key: "b2", text: "ambisi pribadi melainkan strategi" },
      { key: "karier", text: "karier" },
      { key: "b3", text: "jangka panjang." },
    ]);

    LK.fitAll(st5);

    const cs1Rows = [cs1.wrongRow, cs1.rightRow];
    WK.writeText(masterTl, cs1.titleWrite, st5Start + 0.05, { duration: 0.7 });

    // b3_wrong1
    const tW1 = at("Keputusan pindah", 1, -0.1, "b3_wrong1");
    LK.focusItem(masterTl, tW1, cs1.wrongRow, cs1Rows);
    WK.drawSvgStroke(masterTl, wrongSvg1.xPath, tW1, 0.5);
    cs1WrongToks.tokenList.forEach((tok, idx) => {
      if (tok.writeEl) {
        WK.writeText(masterTl, tok.writeEl, tW1 + 0.1 + idx * 0.34, { duration: 0.3 });
      }
    });
    LK.highlightToken(masterTl, cs1WrongToks.tokens.sekedar, at("sekedar", 1, -0.06, "b3_wrong1"), 1.1, "danger");
    LK.highlightToken(masterTl, cs1WrongToks.tokens.karir, at("karir", 1, -0.06, "b3_wrong1"), 1.1, "danger");
    WK.writeText(masterTl, cs1.wrongNoteWrite, at("Pelajar sering terkecoh", 1, -0.1, "b3_wrong1"), { duration: 0.9 });
    LK.highlightToken(masterTl, cs1WrongToks.tokens.sekedar, at("sekedar", 2, -0.06, "b3_wrong1"), 0.9, "danger");
    LK.highlightToken(masterTl, cs1WrongToks.tokens.karir, at("karir", 2, -0.06, "b3_wrong1"), 0.9, "danger");
    LK.spotlightSvgPart(masterTl, wrongSvg1.root, "xmark", at("BUKAN bentuk baku", 1, -0.05, "b3_wrong1"), 1.2);

    // b3_right1
    const tR1 = at("Kata dasarnya kadar", 1, -0.1, "b3_right1");
    LK.revealItem(masterTl, cs1.rightRow, tR1);
    LK.focusItem(masterTl, tR1, cs1.rightRow, cs1Rows);
    WK.drawSvgStroke(masterTl, rightSvg1.chk, tR1, 0.55);
    cs1RightToks.tokenList.forEach((tok, idx) => {
      if (tok.writeEl) {
        WK.writeText(masterTl, tok.writeEl, tR1 + 0.1 + idx * 0.34, { duration: 0.3 });
      }
    });
    WK.writeText(masterTl, cs1.rightNoteWrite, tR1 + 0.2, { duration: 0.9 });
    LK.highlightToken(masterTl, cs1RightToks.tokens.sekadar, at("sekadar", 1, -0.06, "b3_right1"), 1.2, "correct");
    LK.highlightToken(masterTl, cs1RightToks.tokens.karier, at("karier", 1, -0.06, "b3_right1"), 1.4, "correct");
    LK.spotlightSvgPart(masterTl, rightSvg1.root, "check", at("ka ri er", 1, -0.05, "b3_right1"), 1.1);
    LK.resetFocus(masterTl, at("Kalimat benarnya", 1, -0.08, "b3_right1"), cs1Rows);
    LK.highlightToken(masterTl, cs1RightToks.tokens.sekadar, at("sekadar", 2, -0.06, "b3_right1"), 1.1, "correct");
    LK.highlightToken(masterTl, cs1RightToks.tokens.karier, at("karier", 2, -0.06, "b3_right1"), 1.2, "correct");

    // =========================================================================
    // STAGE 6: WORKBENCH EDITORIAL — b3_wrong2 + b3_right2 (b3W2.start - 0.15 .. b3End.start - 0.45)
    // =========================================================================
    const st6Start = b3W2.start - 0.15;
    const st6End = b3End.start - 0.45;
    const st6 = LK.createStage(virtualStage, masterTl, {
      id: "st-workbench2",
      archetype: "workbench-editorial",
      start: st6Start,
      end: st6End,
    });
    const wb2 = LK.workbenchEditorial(st6, {
      title: "Radar Jebakan 2: napas & izin",
      badge: "SUNTING KONTRAS",
      cols: 2,
      tokens: [
        { key: "p1", text: "Penyelam" },
        { key: "p2", text: "senior" },
        { key: "p3", text: "itu" },
        { key: "p4", text: "menahan" },
        { key: "nafas", text: "nafas" },
        { key: "p5", text: "lebih" },
        { key: "p6", text: "lama" },
        { key: "p7", text: "setelah" },
        { key: "p8", text: "mengantongi" },
        { key: "ijin", text: "ijin" },
        { key: "p9", text: "resmi" },
        { key: "p10", text: "dari" },
        { key: "p11", text: "panitia." },
      ],
      notes: [
        {
          num: "1",
          title: "Serapan Lama: p bukan f",
          body: "Serapan lama seperti napas & pikir baku memakai huruf p.",
          diffOld: "nafas",
          diffNew: "napas",
          tone: "accent",
        },
        {
          num: "2",
          title: "Serapan Arab: z bukan j",
          body: "Serapan Arab mempertahankan huruf z baku menjadi izin.",
          diffOld: "ijin",
          diffNew: "izin",
          tone: "accent",
        },
      ],
    });

    const loupe2 = makeLoupePointerSvg();
    if (wb2.overlayEl) wb2.overlayEl.appendChild(loupe2.root);
    LK.fitAll(st6);

    const wb2Notes = wb2.notes.map((n) => n.root);
    WK.writeText(masterTl, wb2.titleWrite, st6Start + 0.05, { duration: 0.7 });

    // b3_wrong2
    wb2.tokenList.forEach((tok, idx) => {
      if (tok.writeEl) {
        WK.writeText(masterTl, tok.writeEl, st6Start + 0.75 + idx * 0.17, { duration: 0.15 });
      }
    });
    LK.highlightToken(masterTl, wb2.tokens.nafas, at("nafas", 1, -0.06, "b3_wrong2"), 1.0, "danger");
    LK.highlightToken(masterTl, wb2.tokens.ijin, at("ijin", 1, -0.06, "b3_wrong2"), 1.0, "danger");

    const tW2Note = at("bunyi Arab", 1, -0.1, "b3_wrong2");
    masterTl.to(loupe2.root, { opacity: 1, duration: 0.25 }, tW2Note);
    masterTl.add(LK.pointAt(st6, loupe2.root, wb2.tokens.nafas, { offsetY: -18, duration: 0.45 }), at("nafas", 2, -0.15, "b3_wrong2"));
    LK.highlightToken(masterTl, wb2.tokens.nafas, at("nafas", 2, -0.05, "b3_wrong2"), 1.0, "danger");
    masterTl.add(LK.pointAt(st6, loupe2.root, wb2.tokens.ijin, { offsetY: -18, duration: 0.45 }), at("ijin", 2, -0.15, "b3_wrong2"));
    LK.highlightToken(masterTl, wb2.tokens.ijin, at("ijin", 2, -0.05, "b3_wrong2"), 1.0, "danger");
    LK.spotlightSvgPart(masterTl, loupe2.root, "ring", at("padahal SALAH", 1, -0.05, "b3_wrong2"), 0.9);

    // b3_right2
    const tR2A = at("Serapan lama", 1, -0.1, "b3_right2");
    LK.revealItem(masterTl, wb2.notes[0].root, tR2A);
    LK.focusItem(masterTl, tR2A, wb2.notes[0].root, wb2Notes);
    masterTl.add(LK.pointAt(st6, loupe2.root, wb2.tokens.nafas, { offsetY: -18, duration: 0.45 }), tR2A);
    WK.writeText(masterTl, wb2.notes[0].titleWrite, tR2A + 0.05, { duration: 0.5 });
    WK.writeText(masterTl, wb2.notes[0].bodyWrite, tR2A + 0.6, { duration: 0.8 });
    LK.swapWord(masterTl, wb2.tokens.nafas, "napas", at("napas", 1, -0.06, "b3_right2"), "f → p");

    const tR2B = at("serapan Arab", 1, -0.1, "b3_right2");
    LK.revealItem(masterTl, wb2.notes[1].root, tR2B);
    LK.focusItem(masterTl, tR2B, wb2.notes[1].root, wb2Notes);
    masterTl.add(LK.pointAt(st6, loupe2.root, wb2.tokens.ijin, { offsetY: -18, duration: 0.45 }), tR2B);
    WK.writeText(masterTl, wb2.notes[1].titleWrite, tR2B + 0.05, { duration: 0.5 });
    WK.writeText(masterTl, wb2.notes[1].bodyWrite, tR2B + 0.6, { duration: 0.8 });
    LK.swapWord(masterTl, wb2.tokens.ijin, "izin", at("izin", 1, -0.06, "b3_right2"), "j → z");

    masterTl.to(loupe2.root, { opacity: 0, duration: 0.25 }, at("Kalimat bakunya", 1, -0.05, "b3_right2"));
    LK.resetFocus(masterTl, at("Kalimat bakunya", 1, -0.05, "b3_right2"), wb2Notes);
    LK.highlightToken(masterTl, wb2.tokens.nafas, at("napas", 2, -0.06, "b3_right2"), 1.1, "correct");
    LK.highlightToken(masterTl, wb2.tokens.ijin, at("izin", 2, -0.06, "b3_right2"), 1.2, "correct");

    // =========================================================================
    // STAGE 7: PIPELINE 3 — b3_end (b3End.start - 0.15 .. b4Prem.start - 0.45)
    // =========================================================================
    const st7Start = b3End.start - 0.15;
    const st7End = b4Prem.start - 0.45;
    const st7 = LK.createStage(virtualStage, masterTl, {
      id: "st-pipeline",
      archetype: "pipeline-3",
      start: st7Start,
      end: st7End,
    });
    const pipe = LK.pipeline3(st7, {
      title: "Alur Cek Cepat Soal Kata Baku",
      badge: "PROSEDUR UJIAN",
      stations: [
        {
          num: "1",
          badge: "DETEKSI",
          title: "Temukan Kata Meragukan",
          body: "Tandai kata serapan asing atau serapan Arab di opsi soal.",
          tone: "accent",
        },
        {
          num: "2",
          badge: "LACAK",
          title: "Cek Huruf Pembeda",
          body: "Fokus pada akhiran -sis, f/v/p, vokal i/e/a, dan z/s/ks.",
          tone: "accent",
        },
        {
          num: "3",
          badge: "KUNCI",
          title: "Cocokkan Kelas Pola",
          body: "Pilih bentuk baku EYD V sebelum mengunci jawaban.",
          tone: "correct",
        },
      ],
      note: "Jangan andalkan rasa akrab di telinga — selalu verifikasi polanya!",
    });

    const pipeSvg1 = makePipeStationSvg("scan");
    const pipeSvg2 = makePipeStationSvg("letter");
    const pipeSvg3 = makePipeStationSvg("grid");
    if (pipe.stations[0].svgSlot) pipe.stations[0].svgSlot.appendChild(pipeSvg1.root);
    if (pipe.stations[1].svgSlot) pipe.stations[1].svgSlot.appendChild(pipeSvg2.root);
    if (pipe.stations[2].svgSlot) pipe.stations[2].svgSlot.appendChild(pipeSvg3.root);

    LK.fitAll(st7);

    const pipeRoots = pipe.stations.map((s) => s.root);
    WK.writeText(masterTl, pipe.titleWrite, st7Start + 0.05, { duration: 0.65 });

    const tP1 = at("kata serapan meragukan", 1, -0.1, "b3_end");
    LK.focusItem(masterTl, tP1, pipe.stations[0].root, pipeRoots);
    LK.spotlightSvgPart(masterTl, pipeSvg1.root, "core", tP1, 1.3);
    WK.writeText(masterTl, pipe.stations[0].bodyWrite, tP1, { duration: 0.75 });

    const tP2 = at("lacak huruf pembeda", 1, -0.1, "b3_end");
    LK.focusItem(masterTl, tP2, pipe.stations[1].root, pipeRoots);
    LK.spotlightSvgPart(masterTl, pipeSvg2.root, "accent", tP2, 1.2);
    WK.writeText(masterTl, pipe.stations[1].bodyWrite, tP2, { duration: 0.7 });

    const tP3 = at("kelas polanya", 1, -0.1, "b3_end");
    LK.focusItem(masterTl, tP3, pipe.stations[2].root, pipeRoots);
    LK.spotlightSvgPart(masterTl, pipeSvg3.root, "accent", tP3, 1.3);
    WK.writeText(masterTl, pipe.stations[2].bodyWrite, tP3, { duration: 0.7 });

    LK.resetFocus(masterTl, at("memilih jawaban", 1, -0.05, "b3_end"), pipeRoots);
    WK.writeText(masterTl, pipe.noteWrite, at("memilih jawaban", 1, -0.05, "b3_end"), { duration: 0.7 });

    // =========================================================================
    // STAGE 8: QUIZ ARENA + NATIVE #quiz-overlay — b4_premise..b4_reveal
    // =========================================================================
    const quizEnd = b4Anc.start - 0.40;
    const st8 = LK.createStage(virtualStage, masterTl, {
      id: "st-quiz",
      archetype: "quiz-arena",
      start: b4Prem.start,
      end: quizEnd,
    });
    const quizMedSvg = makeQuizMedSvg();
    const qa = LK.quizArena(st8, {
      svgContent: quizMedSvg.root,
      checks: [
        {
          num: "1",
          title: "Titik 1: Akhiran -sis",
          sub: "diagnosa vs diagnosis",
          tone: "accent",
        },
        {
          num: "2",
          title: "Titik 2: Vokal i/e",
          sub: "nasehat vs nasihat",
          tone: "accent",
        },
        {
          num: "3",
          title: "Titik 3: Serapan Belanda",
          sub: "apotik vs apotek",
          tone: "accent",
        },
      ],
    });
    LK.fitAll(st8);

    const qaRoots = qa.checks.map((c) => c.root);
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
    if (quizConcEl) quizConcEl.textContent = "Tentukan kalimat dengan seluruh kata baku EYD V";

    if (quizQuestionBox) {
      quizQuestionBox.innerHTML = 'Manakah kalimat yang seluruh kata bakunya <span id="quiz-keyword-mark" class="quiz-keyword-mark">tepat sesuai EYD V</span>?';
    }
    const quizKwMark = document.getElementById("quiz-keyword-mark");

    const optAText = optA?.querySelector(".quiz-opt-text");
    const optBText = optB?.querySelector(".quiz-opt-text");
    if (optAText) {
      optAText.innerHTML = 'Dokter menulis <span id="qa-1" class="sp-ink-word">diagnosa</span> pasien lalu memberi <span id="qa-2" class="sp-ink-word">nasehat</span> agar membeli obat di <span id="qa-3" class="sp-ink-word">apotik</span>.';
    }
    if (optBText) {
      optBText.innerHTML = 'Dokter menulis <span id="qb-1" class="sp-ink-word">diagnosis</span> pasien lalu memberi <span id="qb-2" class="sp-ink-word">nasihat</span> agar membeli obat di <span id="qb-3" class="sp-ink-word">apotek</span>.';
    }

    const correctOpt = "B";
    const tOverlayIn = b4Prem.start;
    const tQuestionIn = at("Manakah kalimat", 1, -0.15, "b4_premise");
    const tOptAIn = at("Opsi A", 1, -0.15, "b4_premise");
    const tOptBIn = at("Opsi B", 1, -0.15, "b4_premise");
    const tWaitIn = at("Jeda sejenak", 1, -0.12, "b4_cue");
    const countdownStart = qp.start;
    const answerStart = qp.answer_start;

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
        if (ctx.state.interactiveQuizEnabled && !ctx.state.quizAnswered && ctx.state.currentTime >= tOptAIn && ctx.state.currentTime < answerStart) {
          ctx.selectQuizOption("B");
        }
      };
    }
    if (quizSkipBtn) quizSkipBtn.onclick = () => ctx.skipQuiz();

    masterTl.to(quizOverlay, { opacity: 1, duration: 0.3 }, tOverlayIn);
    masterTl.to(quizPremiseRow, { opacity: 1, y: 0, duration: 0.36 }, tOverlayIn + 0.15);
    masterTl.to(quizQuestionBox, { opacity: 1, y: 0, duration: 0.36 }, tQuestionIn);
    if (quizKwMark) {
      WK.vocalHighlight(masterTl, quizKwMark, at("seluruh katanya baku", 1, -0.1, "b4_premise"), tOptAIn);
    }

    masterTl.to(optA, { opacity: 1, x: 0, duration: 0.36, ease: "power3.out" }, tOptAIn);
    WK.vocalHighlight(masterTl, document.getElementById("qa-1"), at("diagnosa", 1, -0.08, "b4_premise"), at("nasehat", 1, -0.1, "b4_premise"), { tone: "danger" });
    WK.vocalHighlight(masterTl, document.getElementById("qa-2"), at("nasehat", 1, -0.08, "b4_premise"), at("apotik", 1, -0.1, "b4_premise"), { tone: "danger" });
    WK.vocalHighlight(masterTl, document.getElementById("qa-3"), at("apotik", 1, -0.08, "b4_premise"), tOptBIn, { tone: "danger" });

    masterTl.to(optB, { opacity: 1, x: 0, duration: 0.36, ease: "power3.out" }, tOptBIn);
    WK.vocalHighlight(masterTl, document.getElementById("qb-1"), at("diagnosis", 1, -0.08, "b4_premise"), at("nasihat", 1, -0.1, "b4_premise"), { tone: "correct" });
    WK.vocalHighlight(masterTl, document.getElementById("qb-2"), at("nasihat", 1, -0.08, "b4_premise"), at("apotek", 1, -0.1, "b4_premise"), { tone: "correct" });
    WK.vocalHighlight(masterTl, document.getElementById("qb-3"), at("apotek", 1, -0.08, "b4_premise"), b4Cue.start, { tone: "correct" });

    LK.spotlightSvgPart(masterTl, quizMedSvg.root, "rx", at("huruf pembedanya", 1, -0.08, "b4_cue"), 1.3);
    masterTl.to(quizWaitBar, { opacity: 1, duration: 0.3 }, tWaitIn);
    if (quizRingProg) {
      masterTl.to(
        quizRingProg,
        { strokeDashoffset: ringCirc, duration: Math.max(0.5, answerStart - countdownStart), ease: "none" },
        countdownStart
      );
    }
    masterTl.to(quizWaitBar, { opacity: 0, duration: 0.2 }, answerStart - 0.12);
    masterTl.to(quizAnswerBanner, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out" }, answerStart);

    // Reveal sync on left quiz-arena checks + med SVG
    const tRev1 = at("Kata diagnosis", 1, -0.08, "b4_reveal");
    LK.focusItem(masterTl, tRev1, qa.checks[0].root, qaRoots);
    LK.spotlightSvgPart(masterTl, quizMedSvg.root, "board", tRev1, 2.5);
    WK.writeText(masterTl, qa.checks[0].subWrite, at("akhiran sis", 1, -0.08, "b4_reveal"), {
      duration: 0.65,
      text: "diagnosis (-sis utuh) ✓",
    });

    const tRev2 = at("nasihat", 1, -0.08, "b4_reveal");
    LK.focusItem(masterTl, tRev2, qa.checks[1].root, qaRoots);
    LK.spotlightSvgPart(masterTl, quizMedSvg.root, "rx", tRev2, 2.5);
    WK.writeText(masterTl, qa.checks[1].subWrite, at("huruf i", 1, -0.08, "b4_reveal"), {
      duration: 0.65,
      text: "nasihat (vokal i asli) ✓",
    });

    const tRev3 = at("apotek", 1, -0.08, "b4_reveal");
    LK.focusItem(masterTl, tRev3, qa.checks[2].root, qaRoots);
    LK.spotlightSvgPart(masterTl, quizMedSvg.root, "bottle", tRev3, 2.5);
    WK.writeText(masterTl, qa.checks[2].subWrite, at("huruf e", 1, -0.08, "b4_reveal"), {
      duration: 0.65,
      text: "apotek (Belanda apotheek) ✓",
    });

    LK.spotlightSvgPart(masterTl, quizMedSvg.root, "check", at("apotheek", 1, -0.08, "b4_reveal"), 1.2);
    LK.resetFocus(masterTl, b4Rev.end - 0.1, qaRoots);
    masterTl.to(quizOverlay, { opacity: 0, duration: 0.28 }, quizEnd);

    // =========================================================================
    // STAGE 9: FOCAL CENTER — b4_anchor (b4Anc.start - 0.10 .. null)
    // =========================================================================
    const st9Start = b4Anc.start - 0.10;
    const st9 = LK.createStage(virtualStage, masterTl, {
      id: "st-anchor",
      archetype: "focal-center",
      start: st9Start,
      end: null,
    });
    const anc = LK.focalCenter(st9, {
      eyebrow: "JANGKAR MEMORI EYD V",
      eyebrowTone: "correct",
      title: "3 Rumus Kunci Kata Baku",
      anchors: [
        { num: "1", text: "Pertahankan akhiran -sis (analisis, diagnosis)", tone: "accent" },
        { num: "2", text: "Ubah f ke v sebelum -itas (aktivitas)", tone: "accent" },
        { num: "3", text: "Kunci vokal asli kata sumber (risiko, karier, apotek)", tone: "correct" },
      ],
      replayLabel: "↻ Ulangi Materi",
    });
    const ancSvg = makeAnchorCompassSvg();
    anc.svgSlot.appendChild(ancSvg.root);
    LK.fitAll(st9);

    const ancRoots = anc.anchors.map((a) => a.root);
    WK.writeText(masterTl, anc.titleWrite, st9Start + 0.05, { duration: 0.65 });
    WK.drawSvgStroke(masterTl, ancSvg.shaft, at("rumus kuncinya", 1, -0.08, "b4_anchor"), 0.55);

    const tA1 = at("pertahankan sis", 1, -0.08, "b4_anchor");
    LK.revealItem(masterTl, anc.anchors[0].root, tA1);
    LK.focusItem(masterTl, tA1, anc.anchors[0].root, ancRoots);
    LK.spotlightSvgPart(masterTl, ancSvg.root, "shield", tA1, 1.1);
    WK.writeText(masterTl, anc.anchors[0].textWrite, tA1, { duration: 0.7 });

    const tA2 = at("ubah ef ke vee", 1, -0.08, "b4_anchor");
    LK.revealItem(masterTl, anc.anchors[1].root, tA2);
    LK.focusItem(masterTl, tA2, anc.anchors[1].root, ancRoots);
    LK.spotlightSvgPart(masterTl, ancSvg.root, "key", tA2, 1.3);
    WK.writeText(masterTl, anc.anchors[1].textWrite, tA2, { duration: 0.7 });

    const tA3 = at("kunci vokal asli", 1, -0.08, "b4_anchor");
    LK.revealItem(masterTl, anc.anchors[2].root, tA3);
    LK.focusItem(masterTl, tA3, anc.anchors[2].root, ancRoots);
    LK.spotlightSvgPart(masterTl, ancSvg.root, "spark", tA3, 1.4);
    WK.writeText(masterTl, anc.anchors[2].textWrite, tA3, { duration: 0.8 });

    LK.resetFocus(masterTl, b4Anc.end - 0.1, ancRoots);

    const replayBtn = anc.replayBtn;
    if (replayBtn) {
      LK.revealItem(masterTl, replayBtn, tA3 + 0.4);
      replayBtn.style.pointerEvents = "none";
      replayBtn.addEventListener("click", () => {
        if (typeof ctx.replay === "function") ctx.replay();
      });
    }

    // =========================================================================
    // STAGE 10: SKOLACE END-CARD — Closing Frame (b4_anchor end)
    // =========================================================================
    const tEndCard = Math.min(b4Anc.end - 0.6, Math.max(tA3 + 1.5, b4Anc.end - 1.6));
    const st10 = LK.createStage(virtualStage, masterTl, {
      id: "st-endcard",
      archetype: "focal-center",
      start: tEndCard,
      end: null,
    });
    const endCard = LK.buildEndCard(st10, {
      brand: "SkolAce",
      domain: "skolace.my.id",
      subtitle: "Belajar UTBK Terarah & Interaktif",
      replayLabel: "↻ Ulangi Materi",
    });
    LK.fitAll(st10);

    const endReplayBtn = endCard?.replayBtn;
    if (endReplayBtn) {
      endReplayBtn.style.pointerEvents = "none";
      endReplayBtn.addEventListener("click", () => {
        if (typeof ctx.replay === "function") ctx.replay();
      });
    }

    // =========================================================================
    // RUNTIME HOOKS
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
            st.textContent =
              answered && isSel ? (key === correctOpt ? "✓ Tepat!" : "✕ Salah") : isSel ? "● Pilihanmu" : "";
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
            "diagnosis (akhiran -sis) • nasihat (vokal i asli) • apotek (serapan Belanda apotheek)";
        }
      }

      if (replayBtn) {
        replayBtn.style.pointerEvents = t >= tA3 + 0.4 && t < tEndCard ? "auto" : "none";
      }
      if (endReplayBtn) {
        endReplayBtn.style.pointerEvents = t >= tEndCard ? "auto" : "none";
      }
    }

    const playerShell = document.getElementById("player-shell");
    if (playerShell) playerShell.classList.remove("ly-has-stages");

    return {
      onTick,
      onQuizSelect() {
        onTick(ctx.state.currentTime);
      },
      onReset() {
        [optA, optB].forEach((el) => el?.classList.remove("is-shaking"));
        onTick(ctx.state.currentTime);
      },
      autoFit() {
        [st1, st2, st3, st4, st5, st6, st7, st8, st9, st10].forEach((s) => LK.fitAll(s));
      },
    };
  }

  window.SkolAceCustomLessons["pbm-01-03"] = { build };
})();

(function () {
  "use strict";

  function build(masterTl, timeline, ctx, sceneData) {
    const WK = window.SkolAceWritingKit;
    const LK = window.SkolAceLayoutKit;
    const { svg, activeZone, syncClock: clock } = ctx;
    if (!clock) {
      throw new Error("syncClock tidak tersedia pada ctx.");
    }

    const virtualStage = document.getElementById("virtual-stage") || activeZone;
    if (svg) svg.innerHTML = "";
    if (virtualStage) {
      virtualStage.querySelectorAll(".ly-stage").forEach((n) => n.remove());
    }

    const at = (phrase, occ = 1, lead = -0.18, blockId = null) =>
      clock.atWord(phrase, occ, lead, blockId ? { blockId } : {});
    const blk = (blockId) => clock.blockSpan(blockId);

    const b1Hook = blk("b1_hook");
    const b2Setup = blk("b2_setup");
    const b2Step2 = blk("b2_step2");
    const b2Step3 = blk("b2_step3");
    const b3Wrong = blk("b3_wrong");
    const b3Right = blk("b3_right");
    const b4Prem = blk("b4_premise");
    const b4Anc = blk("b4_anchor");

    const qp = timeline.quiz_pause || {
      start: 219.039,
      end: 222.039,
      answer_start: 222.039,
      duration_sec: 3.0,
    };
    const totalEnd = ctx.totalDuration || timeline.duration_sec + 2.0;

    const getLines = (res, container) =>
      Array.isArray(res)
        ? res
        : res?.lines ||
          res?.lineEls ||
          Array.from((container || virtualStage).querySelectorAll(".ly-math-line"));

    const getLeftCol = (board, stage) =>
      board?.left ||
      board?.leftEl ||
      board?.body ||
      board?.contentEl ||
      stage.querySelector(".ly-mb-left, .ly-math-col-left, .ly-math-body") ||
      stage;

    const getRightCol = (board, stage) =>
      board?.right ||
      board?.rightEl ||
      stage.querySelector(".ly-mb-right, .ly-math-col-right") ||
      getLeftCol(board, stage);

    const allStages = [];

    // =========================================================================
    // BABAK 1: Asal Teorema Vieta & Pola Persamaan Baru
    // =========================================================================
    const stB1 = LK.createStage(virtualStage, masterTl, {
      id: "st-b1-vieta",
      archetype: "math-board",
      start: Math.max(0, b1Hook.start - 0.1),
      end: b2Setup.start - 0.35,
    });
    allStages.push(stB1);

    const boardB1 = LK.mathBoard(stB1, {
      title: "Asal Teorema Vieta & Pola Persamaan Baru",
      badge: "BABAK 1 • KONSEP",
      mode: "single",
    });

    const b1Left = getLeftCol(boardB1, stB1);
    const b1Lines = getLines(
      LK.mathLines(b1Left, {
        lines: [
          {
            kind: "formula",
            label: "IDENTITAS",
            latex: "ax^2 + bx + c = a(x - x_1)(x - x_2) = 0, \\quad a \\neq 0",
            note: "Bentuk baku identik bentuk faktor",
          },
          {
            kind: "work",
            latex: "ax^2 + bx + c = ax^2 - a(x_1 + x_2)x + a(x_1x_2)",
            note: "Penjabaran bentuk faktor",
          },
          {
            kind: "formula",
            label: "VIETA",
            latex: "x_1 + x_2 = -\\frac{b}{a}, \\qquad x_1x_2 = \\frac{c}{a}",
            note: "Teorema Vieta",
          },
          {
            kind: "formula",
            label: "SUSUN BARU",
            latex: "x^2 - (\\text{Jumlah Baru})x + (\\text{Kali Baru}) = 0",
            note: "Pola susun persamaan kuadrat baru",
          },
        ],
      }),
      b1Left
    );

    if (b1Lines[0]) {
      const s0 = at("a eks kuadrat", 1, -0.12, "b1_hook");
      const e0 = at("kurang eks dua", 1, 0.35, "b1_hook");
      LK.writeMathLine(masterTl, b1Lines[0], { start: s0, duration: Math.max(0.8, e0 - s0) });
      if (typeof LK.highlightToken === "function") {
        LK.highlightToken(masterTl, b1Lines[0].exprEl || b1Lines[0].root, {
          start: at("identik dengan", 1, -0.1, "b1_hook"),
          end: at("kurang eks dua", 1, 0.45, "b1_hook"),
          style: "marker",
        });
      }
    }
    if (b1Lines[1]) {
      const s1 = at("Saat bentuk faktor", 1, -0.12, "b1_concept");
      const e1 = at("Teorema Vieta", 1, 0.35, "b1_concept");
      LK.writeMathLine(masterTl, b1Lines[1], { start: s1, duration: Math.max(0.8, e1 - s1) });
    }
    if (b1Lines[2]) {
      const s2 = at("Jumlah akar", 1, -0.12, "b1_concept");
      const e2 = at("hasil kali akar", 1, 1.5, "b1_concept");
      LK.writeMathLine(masterTl, b1Lines[2], { start: s2, duration: Math.max(0.8, e2 - s2) });
      if (typeof LK.focusMathLine === "function") {
        LK.focusMathLine(masterTl, b1Lines[2], {
          start: at("minus b per", 1, -0.1, "b1_concept"),
          end: at("hasil kali akar", 1, 1.7, "b1_concept"),
        });
      }
      if (typeof LK.penMark === "function") {
        LK.penMark(masterTl, at("hasil kali akar", 1, 1.55, "b1_concept"), b1Lines[2], {
          type: "box",
          tone: "accent",
        });
      }
    }
    if (b1Lines[3]) {
      const s3 = at("menyusun persamaan kuadrat", 1, -0.12, "b1_concept");
      const e3 = at("tambah kali baru", 1, 0.85, "b1_concept");
      LK.writeMathLine(masterTl, b1Lines[3], { start: s3, duration: Math.max(0.8, e3 - s3) });
      if (typeof LK.penMark === "function") {
        LK.penMark(masterTl, at("tambah kali baru", 1, 0.9, "b1_concept"), b1Lines[3], {
          type: "underline",
          tone: "correct",
        });
      }
    }

    // =========================================================================
    // BABAK 2A: Contoh Soal — Diketahui & Ekstrak Vieta Akar Asal
    // =========================================================================
    const stB2A = LK.createStage(virtualStage, masterTl, {
      id: "st-b2a-vieta-asal",
      archetype: "math-board",
      start: b2Setup.start,
      end: b2Step2.start - 0.3,
    });
    allStages.push(stB2A);

    const boardB2A = LK.mathBoard(stB2A, {
      title: "Contoh 1: Ekstrak Vieta Akar Asal",
      badge: "BABAK 2A • DIKETAHUI",
      mode: "single",
    });

    const b2ALeft = getLeftCol(boardB2A, stB2A);
    const b2ALines = getLines(
      LK.mathLines(b2ALeft, {
        lines: [
          {
            kind: "known",
            label: "DIKETAHUI",
            latex: "x^2 - 5x + 3 = 0 \\quad (\\text{akar } x_1, x_2)",
            note: "Persamaan asal",
          },
          {
            kind: "known",
            label: "TARGET",
            latex: "\\alpha = 2x_1 - 1, \\quad \\beta = 2x_2 - 1",
            note: "Akar persamaan baru",
          },
          {
            kind: "known",
            label: "KOEFISIEN",
            latex: "a = 1, \\quad b = -5, \\quad c = 3",
            note: "Identifikasi koefisien",
          },
          {
            kind: "formula",
            label: "JUMLAH ASAL",
            latex: "x_1 + x_2 = -\\frac{b}{a} = -\\frac{-5}{1} = 5",
            note: "Jumlah akar asal",
          },
          {
            kind: "result1",
            label: "KALI ASAL",
            latex: "x_1x_2 = \\frac{c}{a} = \\frac{3}{1} = 3",
            note: "Hasil kali akar asal",
          },
        ],
      }),
      b2ALeft
    );

    if (b2ALines[0]) {
      const s = at("Persamaan kuadrat", 1, -0.12, "b2_setup");
      const e = at("eks satu dan", 1, 0.8, "b2_setup");
      LK.writeMathLine(masterTl, b2ALines[0], { start: s, duration: Math.max(0.8, e - s) });
    }
    if (b2ALines[1]) {
      const s = at("Susunlah persamaan", 1, -0.12, "b2_setup");
      const e = at("dua eks dua", 1, 0.8, "b2_setup");
      LK.writeMathLine(masterTl, b2ALines[1], { start: s, duration: Math.max(0.8, e - s) });
    }
    if (b2ALines[2]) {
      const s = at("koefisien a", 1, -0.12, "b2_step1");
      const e = at("dan c", 1, 0.55, "b2_step1");
      LK.writeMathLine(masterTl, b2ALines[2], { start: s, duration: Math.max(0.8, e - s) });
    }
    if (b2ALines[3]) {
      const s = at("Jumlah akar asal", 1, -0.12, "b2_step1");
      const e = at("menghasilkan lima", 1, 0.5, "b2_step1");
      LK.writeMathLine(masterTl, b2ALines[3], { start: s, duration: Math.max(0.8, e - s) });
      if (typeof LK.highlightToken === "function") {
        LK.highlightToken(masterTl, b2ALines[3].exprEl || b2ALines[3].root, {
          start: at("menghasilkan lima", 1, -0.05, "b2_step1"),
          end: at("menghasilkan lima", 1, 0.75, "b2_step1"),
          style: "marker",
        });
      }
    }
    if (b2ALines[4]) {
      const s = at("Hasil kali akar", 1, -0.12, "b2_step1");
      const e = at("menghasilkan tiga", 1, 0.5, "b2_step1");
      LK.writeMathLine(masterTl, b2ALines[4], { start: s, duration: Math.max(0.8, e - s) });
      if (typeof LK.penMark === "function") {
        LK.penMark(masterTl, at("menghasilkan tiga", 1, 0.45, "b2_step1"), b2ALines[4], {
          type: "underline",
          tone: "correct",
        });
      }
    }

    // =========================================================================
    // BABAK 2B: Contoh Soal — Hitung Jumlah & Hasil Kali Akar Baru (Berjangkar)
    // =========================================================================
    const stB2B = LK.createStage(virtualStage, masterTl, {
      id: "st-b2b-akar-baru",
      archetype: "math-board",
      start: b2Step2.start,
      end: b2Step3.start - 0.3,
    });
    allStages.push(stB2B);

    const anchorItems2B = [
      { label: "VIETA ASAL", tex: "x_1 + x_2 = 5,\\; x_1x_2 = 3" },
      { label: "AKAR BARU", tex: "\\alpha = 2x_1 - 1,\\; \\beta = 2x_2 - 1" },
    ];

    const boardB2B = LK.mathBoard(stB2B, {
      title: "Contoh 1: Jumlah & Kali Akar Baru",
      badge: "BABAK 2B • PENGERJAAN",
      mode: "single",
      anchorItems: anchorItems2B,
    });

    let anchorBar2B =
      boardB2B?.anchorBar || stB2B.querySelector(".ly-anchor-bar, [data-anchor-bar]");
    if (!anchorBar2B && typeof LK.mathAnchorBar === "function") {
      anchorBar2B = LK.mathAnchorBar(boardB2B?.headerSlot || stB2B, anchorItems2B);
    }

    const b2BLeft = getLeftCol(boardB2B, stB2B);
    const b2BLines = getLines(
      LK.mathLines(b2BLeft, {
        lines: [
          {
            kind: "work",
            label: "JUMLAH BARU",
            latex: "\\alpha + \\beta = (2x_1 - 1) + (2x_2 - 1) = 2(x_1 + x_2) - 2",
            note: "Kelompokkan suku x & faktorkan 2",
          },
          {
            kind: "result1",
            label: "HASIL 1",
            latex: "\\alpha + \\beta = 2(5) - 2 = 10 - 2 = 8",
            note: "Jumlah akar baru",
          },
          {
            kind: "work",
            label: "KALI BARU",
            latex: "\\alpha\\beta = (2x_1 - 1)(2x_2 - 1) = 4x_1x_2 - 2x_1 - 2x_2 + 1",
            note: "Perkalian distributif penuh",
          },
          {
            kind: "cont",
            latex: "\\alpha\\beta = 4x_1x_2 - 2(x_1 + x_2) + 1",
            note: "Faktorkan -2 pada suku tengah",
          },
          {
            kind: "result1",
            label: "HASIL 2",
            latex: "\\alpha\\beta = 4(3) - 2(5) + 1 = 12 - 10 + 1 = 3",
            note: "Hasil kali akar baru",
          },
        ],
      }),
      b2BLeft
    );

    if (b2BLines[0]) {
      const s = at("Pada penjumlahan", 1, -0.12, "b2_step2");
      const e = at("dikurangi dua", 1, 0.35, "b2_step2");
      LK.writeMathLine(masterTl, b2BLines[0], { start: s, duration: Math.max(0.8, e - s) });
    }
    if (b2BLines[1]) {
      const s = at("Substitusi nilai lima", 1, -0.12, "b2_step2");
      const e = at("menghasilkan delapan", 1, 0.45, "b2_step2");
      LK.writeMathLine(masterTl, b2BLines[1], { start: s, duration: Math.max(0.8, e - s) });
      if (anchorBar2B && typeof LK.dualLinkPulse === "function") {
        LK.dualLinkPulse(
          masterTl,
          at("Substitusi nilai lima", 1, 0.0, "b2_step2"),
          anchorBar2B.items?.[0] || anchorBar2B.root || anchorBar2B,
          b2BLines[1]
        );
      }
      if (typeof LK.penMark === "function") {
        LK.penMark(masterTl, at("menghasilkan delapan", 1, 0.4, "b2_step2"), b2BLines[1], {
          type: "underline",
          tone: "correct",
        });
      }
    }
    if (b2BLines[2]) {
      const s = at("Pada perkaliannya", 1, -0.12, "b2_step2");
      const e = at("tambah satu", 1, 0.45, "b2_step2");
      LK.writeMathLine(masterTl, b2BLines[2], { start: s, duration: Math.max(0.8, e - s) });
    }
    if (b2BLines[3]) {
      const s = at("Faktorkan dua suku", 1, -0.12, "b2_step2");
      const e = at("jumlah akar asal", 2, 0.45, "b2_step2");
      LK.writeMathLine(masterTl, b2BLines[3], { start: s, duration: Math.max(0.8, e - s) });
    }
    if (b2BLines[4]) {
      const s = at("Substitusi nilai tiga", 1, -0.12, "b2_step2");
      const e = at("sama dengan tiga", 1, 0.45, "b2_step2");
      LK.writeMathLine(masterTl, b2BLines[4], { start: s, duration: Math.max(0.8, e - s) });
      if (anchorBar2B && typeof LK.dualLinkPulse === "function") {
        LK.dualLinkPulse(
          masterTl,
          at("Substitusi nilai tiga", 1, 0.0, "b2_step2"),
          anchorBar2B.items?.[1] || anchorBar2B.root || anchorBar2B,
          b2BLines[4]
        );
      }
      if (typeof LK.penMark === "function") {
        LK.penMark(masterTl, at("sama dengan tiga", 1, 0.4, "b2_step2"), b2BLines[4], {
          type: "underline",
          tone: "correct",
        });
      }
    }

    // =========================================================================
    // BABAK 2C: Contoh Soal — Susun Persamaan Kuadrat Baru (Berjangkar)
    // =========================================================================
    const stB2C = LK.createStage(virtualStage, masterTl, {
      id: "st-b2c-susun-baru",
      archetype: "math-board",
      start: b2Step3.start,
      end: b3Wrong.start - 0.35,
    });
    allStages.push(stB2C);

    const anchorItems2C = [
      { label: "JUMLAH BARU", tex: "\\alpha + \\beta = 8" },
      { label: "KALI BARU", tex: "\\alpha\\beta = 3" },
    ];

    const boardB2C = LK.mathBoard(stB2C, {
      title: "Contoh 1: Susun Persamaan Baru",
      badge: "BABAK 2C • HASIL AKHIR",
      mode: "single",
      anchorItems: anchorItems2C,
    });

    if (
      !boardB2C?.anchorBar &&
      !stB2C.querySelector(".ly-anchor-bar, [data-anchor-bar]") &&
      typeof LK.mathAnchorBar === "function"
    ) {
      LK.mathAnchorBar(boardB2C?.headerSlot || stB2C, anchorItems2C);
    }

    const b2CLeft = getLeftCol(boardB2C, stB2C);
    const b2CLines = getLines(
      LK.mathLines(b2CLeft, {
        lines: [
          {
            kind: "formula",
            label: "POLA BARU",
            latex: "x^2 - (\\alpha + \\beta)x + \\alpha\\beta = 0",
            note: "Pola persamaan kuadrat baru",
          },
          {
            kind: "final",
            label: "HASIL AKHIR",
            latex: "x^2 - 8x + 3 = 0",
            note: "Persamaan kuadrat baru",
            tone: "correct",
          },
        ],
      }),
      b2CLeft
    );

    if (b2CLines[0]) {
      const s = at("Substitusikan jumlah delapan", 1, -0.12, "b2_step3");
      const e = at("pola persamaan kuadrat", 1, 0.8, "b2_step3");
      LK.writeMathLine(masterTl, b2CLines[0], { start: s, duration: Math.max(0.8, e - s) });
    }
    if (b2CLines[1]) {
      const s = at("Kita langsung memperoleh", 1, -0.12, "b2_step3");
      const e = at("sama dengan nol", 1, 0.5, "b2_step3");
      LK.writeMathLine(masterTl, b2CLines[1], { start: s, duration: Math.max(0.8, e - s) });
      if (typeof LK.focusMathLine === "function") {
        LK.focusMathLine(masterTl, b2CLines[1], { start: s, end: b3Wrong.start - 0.5 });
      }
      if (typeof LK.penMark === "function") {
        LK.penMark(masterTl, at("sama dengan nol", 1, 0.55, "b2_step3"), b2CLines[1], {
          type: "box",
          tone: "correct",
        });
      }
    }

    // =========================================================================
    // BABAK 3: Lab Kontras — Wajib BAGI A & MINUS JUMLAH (SPLIT BOARD)
    // =========================================================================
    const stB3 = LK.createStage(virtualStage, masterTl, {
      id: "st-b3-kontras",
      archetype: "math-board",
      start: b3Wrong.start,
      end: b4Prem.start - 0.35,
    });
    allStages.push(stB3);

    const b3RightRevealAt = b3Right.start - 0.1;
    const boardB3 = LK.mathBoard(stB3, {
      title: "Lab Kontras: Wajib BAGI A & MINUS JUMLAH",
      badge: "BABAK 3 • KONTRAS",
      mode: "split",
      leftHeading: "✕ Jebakan Umum (SALAH)",
      rightHeading: "✓ Koreksi Benar",
      rightRevealAt: b3RightRevealAt,
      masterTl,
    });

    const b3LeftCol = getLeftCol(boardB3, stB3);
    const b3RightCol = getRightCol(boardB3, stB3);

    const b3LeftLines = getLines(
      LK.mathLines(b3LeftCol, {
        lines: [
          {
            kind: "wrong",
            label: "SALAH 1",
            latex: "2x^2 + 6x - 5 = 0 \\implies x_1 + x_2 = -6 \\quad (\\text{SALAH})",
            note: "Lupa membagi dengan a = 2",
          },
          {
            kind: "wrong",
            label: "SALAH 2",
            latex: "\\text{Jumlah} = 4, \\; \\text{Kali} = 3 \\implies x^2 + 4x + 3 = 0 \\quad (\\text{SALAH})",
            note: "Tertukar tanda suku tengah",
          },
        ],
      }),
      b3LeftCol
    );

    const b3RightLines = getLines(
      LK.mathLines(b3RightCol, {
        lines: [
          {
            kind: "correct",
            label: "BAGI A",
            latex: "2x^2 + 6x - 5 = 0 \\implies x_1 + x_2 = -\\frac{6}{2} = -3 \\quad (\\text{BAGI A})",
            note: "Wajib bagi koefisien a = 2",
          },
          {
            kind: "correct",
            label: "MINUS JUMLAH",
            latex: "\\text{Jumlah} = 4, \\; \\text{Kali} = 3 \\implies x^2 - 4x + 3 = 0 \\quad (\\text{MINUS JUMLAH})",
            note: "Kunci tanda minus pada suku tengah",
          },
        ],
      }),
      b3RightCol
    );

    if (b3LeftLines[0]) {
      const s = at("Pada dua eks", 1, -0.12, "b3_wrong");
      const e = at("lupa membagi koefisien", 1, 1.0, "b3_wrong");
      LK.writeMathLine(masterTl, b3LeftLines[0], { start: s, duration: Math.max(0.8, e - s) });
      if (typeof LK.penMark === "function") {
        LK.penMark(masterTl, at("lupa membagi koefisien", 1, 0.9, "b3_wrong"), b3LeftLines[0], {
          type: "strike",
          tone: "danger",
        });
      }
    }
    if (b3LeftLines[1]) {
      const s = at("Lalu saat menyusun", 1, -0.12, "b3_wrong");
      const e = at("suku tengahnya tertukar", 1, 0.45, "b3_wrong");
      LK.writeMathLine(masterTl, b3LeftLines[1], { start: s, duration: Math.max(0.8, e - s) });
      if (typeof LK.penMark === "function") {
        LK.penMark(masterTl, at("suku tengahnya tertukar", 1, 0.35, "b3_wrong"), b3LeftLines[1], {
          type: "strike",
          tone: "danger",
        });
      }
    }

    if (b3RightCol && b3RightCol !== b3LeftCol) {
      gsap.set(b3RightCol, { opacity: 0, x: 16 });
      masterTl.to(
        b3RightCol,
        { opacity: 1, x: 0, duration: 0.4, ease: "power2.out" },
        b3RightRevealAt
      );
    }

    if (b3RightLines[0]) {
      const s = at("Pada persamaan tersebut", 1, -0.12, "b3_right");
      const e = at("yaitu minus tiga", 1, 0.45, "b3_right");
      LK.writeMathLine(masterTl, b3RightLines[0], { start: s, duration: Math.max(0.8, e - s) });
      if (typeof LK.penMark === "function") {
        LK.penMark(masterTl, at("yaitu minus tiga", 1, 0.4, "b3_right"), b3RightLines[0], {
          type: "underline",
          tone: "correct",
        });
      }
    }
    if (b3RightLines[1]) {
      const s = at("Saat menyusun persamaan", 1, -0.12, "b3_right");
      const e = at("sama dengan nol", 1, 0.45, "b3_right");
      LK.writeMathLine(masterTl, b3RightLines[1], { start: s, duration: Math.max(0.8, e - s) });
      if (typeof LK.penMark === "function") {
        LK.penMark(masterTl, at("sama dengan nol", 1, 0.4, "b3_right"), b3RightLines[1], {
          type: "box",
          tone: "correct",
        });
      }
    }

    // =========================================================================
    // BABAK 4A: KUIS INTERAKTIF (LK.mathQuizBoard + #quiz-overlay 4 OPSI PQ)
    // =========================================================================
    const quizEnd = b4Anc.start - 0.35;
    const quizStage = LK.createStage(virtualStage, masterTl, {
      id: "st-quiz",
      archetype: "math-quiz-board",
      start: b4Prem.start,
      end: quizEnd,
    });
    allStages.push(quizStage);

    const quizBoard = LK.mathQuizBoard(quizStage, {
      badge: "KUIS PK",
      problemTex:
        "Diketahui $2x^2 - 8x + 3 = 0$ berakar $x_1, x_2$. Bandingkan $P = x_1^2 + x_2^2$ dengan $Q = 12$.",
      answerLabel: "Jawab:",
      lines: [
        {
          kind: "known",
          label: "DIKETAHUI",
          latex: "2x^2 - 8x + 3 = 0 \\implies a = 2, \\; b = -8, \\; c = 3",
          note: "Identifikasi koefisien",
        },
        {
          kind: "work",
          label: "VIETA",
          latex: "x_1 + x_2 = -\\frac{-8}{2} = 4, \\qquad x_1x_2 = \\frac{3}{2}",
          note: "Ekstrak Vieta (bagi a = 2)",
        },
        {
          kind: "formula",
          label: "IDENTITAS",
          latex: "P = x_1^2 + x_2^2 = (x_1 + x_2)^2 - 2x_1x_2",
          note: "Identitas jumlah kuadrat akar",
        },
        {
          kind: "work",
          label: "SUBSTITUSI",
          latex: "P = 4^2 - 2\\left(\\frac{3}{2}\\right) = 16 - 3 = 13",
          note: "Substitusi nilai Vieta",
        },
        {
          kind: "final",
          label: "KESIMPULAN",
          latex: "P = 13 > Q = 12 \\implies \\text{Opsi A } (P > Q)",
          note: "Kesimpulan perbandingan",
          tone: "correct",
        },
      ],
    });

    const qLines = getLines(quizBoard, quizStage);
    const quizRevealAt = Math.max(
      qp.answer_start || qp.end || 0,
      at("Dari persamaan di", 1, -0.18, "b4_reveal")
    );
    if (quizBoard?.answerLabelEl) {
      gsap.set(quizBoard.answerLabelEl, { autoAlpha: 0 });
      masterTl.set(quizBoard.answerLabelEl, { autoAlpha: 0 }, 0);
      masterTl.to(quizBoard.answerLabelEl, { autoAlpha: 1, duration: 0.2, ease: "power2.out" }, quizRevealAt);
    }

    if (qLines[0]) {
      LK.writeMathLine(masterTl, qLines[0], {
        start: Math.max(quizRevealAt, at("Dari persamaan di", 1, -0.12, "b4_reveal")),
        duration: 1.1,
      });
    }
    if (qLines[1]) {
      LK.writeMathLine(masterTl, qLines[1], {
        start: Math.max(quizRevealAt, at("jumlah akar bernilai", 1, -0.12, "b4_reveal")),
        duration: 3.6,
      });
    }
    if (qLines[2]) {
      LK.writeMathLine(masterTl, qLines[2], {
        start: Math.max(quizRevealAt, at("Gunakan identitas kuadrat", 1, -0.12, "b4_reveal")),
        duration: 4.2,
      });
    }
    if (qLines[3]) {
      LK.writeMathLine(masterTl, qLines[3], {
        start: Math.max(quizRevealAt, at("Hasilnya enam belas", 1, -0.12, "b4_reveal")),
        duration: 2.3,
      });
    }
    if (qLines[4]) {
      LK.writeMathLine(masterTl, qLines[4], {
        start: Math.max(quizRevealAt, at("sehingga P lebih", 1, -0.12, "b4_reveal")),
        duration: 0.9,
      });
    }

    // Wire native #quiz-overlay (4 Opsi PQ + Auto-Pause + Interactive Option Contract)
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

    const optKeys = ["A", "B", "C", "D"];
    const optMap = {
      A: {
        el: document.getElementById("quiz-opt-a"),
        st: document.getElementById("quiz-opt-a-status"),
        tex: "Kuantitas $P$ lebih besar daripada $Q$ ($P > Q$)",
      },
      B: {
        el: document.getElementById("quiz-opt-b"),
        st: document.getElementById("quiz-opt-b-status"),
        tex: "Kuantitas $Q$ lebih besar daripada $P$ ($Q > P$)",
      },
      C: {
        el: document.getElementById("quiz-opt-c"),
        st: document.getElementById("quiz-opt-c-status"),
        tex: "Kuantitas $P$ sama dengan $Q$ ($P = Q$)",
      },
      D: {
        el: document.getElementById("quiz-opt-d"),
        st: document.getElementById("quiz-opt-d-status"),
        tex: "Informasi yang diberikan tidak cukup untuk memutuskan",
      },
    };
    const optE = document.getElementById("quiz-opt-e");
    if (optE) optE.hidden = true;

    if (quizOverlay) quizOverlay.dataset.variant = "4opt";
    if (quizPremiseRow) quizPremiseRow.hidden = false;
    if (quizPhaseBadge) quizPhaseBadge.textContent = "KUIS PK • PERBANDINGAN KUANTITAS";
    if (quizFactEl) {
      LK.renderRichMath(quizFactEl, "Persamaan $2x^2 - 8x + 3 = 0$ berakar $x_1, x_2$");
    }
    if (quizConcEl) {
      LK.renderRichMath(quizConcEl, "Bandingkan $P = x_1^2 + x_2^2$ dengan $Q = 12$");
    }
    if (quizQuestionBox) {
      LK.renderRichMath(
        quizQuestionBox,
        "Manakah hubungan yang benar antara kuantitas $P$ dan $Q$ berdasarkan informasi di atas?"
      );
    }

    optKeys.forEach((k) => {
      const item = optMap[k];
      if (!item.el) return;
      item.el.hidden = false;
      const textEl = item.el.querySelector(".quiz-opt-text");
      if (textEl) {
        LK.renderRichMath(textEl, item.tex);
      }
    });

    if (quizAnsSub) {
      LK.renderRichMath(
        quizAnsSub,
        "$x_1 + x_2 = 4$, $x_1x_2 = \\frac{3}{2} \\Rightarrow P = 4^2 - 2\\left(\\frac{3}{2}\\right) = 13 > 12$"
      );
    }

    const correctOpt = "A";
    const tOverlayIn = b4Prem.start;
    const tQuestionIn = at("Bandingkan kuantitas", 1, -0.15, "b4_premise");
    const tOptAIn = at("Opsi A", 1, -0.15, "b4_options");
    const tOptBIn = at("Opsi B", 1, -0.15, "b4_options");
    const tOptCIn = at("Opsi C", 1, -0.15, "b4_options");
    const tOptDIn = at("Opsi D", 1, -0.15, "b4_options");
    const tWaitIn = at("Jeda sejenak", 1, -0.12, "b4_cue");
    const countdownStart = qp.start;
    const answerStart = qp.answer_start;

    const ringCirc = 2 * Math.PI * 26;
    if (quizRingProg) gsap.set(quizRingProg, { strokeDasharray: ringCirc, strokeDashoffset: 0 });
    if (quizOverlay) gsap.set(quizOverlay, { opacity: 0 });
    if (quizPremiseRow) gsap.set(quizPremiseRow, { opacity: 0, y: 10 });
    if (quizQuestionBox) gsap.set(quizQuestionBox, { opacity: 0, y: 10 });
    optKeys.forEach((k) => {
      if (optMap[k].el) gsap.set(optMap[k].el, { opacity: 0, x: 18 });
    });
    if (quizWaitBar) gsap.set(quizWaitBar, { opacity: 0 });
    if (quizAnswerBanner) gsap.set(quizAnswerBanner, { opacity: 0, y: 8 });

    optKeys.forEach((k) => {
      const el = optMap[k].el;
      if (!el) return;
      el.onclick = () => {
        if (
          ctx.state.interactiveQuizEnabled &&
          !ctx.state.quizAnswered &&
          ctx.state.currentTime >= tOptAIn &&
          ctx.state.currentTime < answerStart
        ) {
          if (k !== correctOpt) {
            el.classList.remove("is-shaking");
            void el.offsetWidth;
            el.classList.add("is-shaking");
          }
          ctx.selectQuizOption(k);
        }
      };
    });
    if (quizSkipBtn) quizSkipBtn.onclick = () => ctx.skipQuiz();

    if (quizOverlay) masterTl.to(quizOverlay, { opacity: 1, duration: 0.3 }, tOverlayIn);
    if (quizPremiseRow) {
      masterTl.to(quizPremiseRow, { opacity: 1, y: 0, duration: 0.35 }, tOverlayIn + 0.15);
    }
    if (quizQuestionBox) {
      masterTl.to(quizQuestionBox, { opacity: 1, y: 0, duration: 0.35 }, tQuestionIn);
    }
    if (optMap.A.el) {
      masterTl.to(optMap.A.el, { opacity: 1, x: 0, duration: 0.32, ease: "power3.out" }, tOptAIn);
    }
    if (optMap.B.el) {
      masterTl.to(optMap.B.el, { opacity: 1, x: 0, duration: 0.32, ease: "power3.out" }, tOptBIn);
    }
    if (optMap.C.el) {
      masterTl.to(optMap.C.el, { opacity: 1, x: 0, duration: 0.32, ease: "power3.out" }, tOptCIn);
    }
    if (optMap.D.el) {
      masterTl.to(optMap.D.el, { opacity: 1, x: 0, duration: 0.32, ease: "power3.out" }, tOptDIn);
    }

    if (quizWaitBar) masterTl.to(quizWaitBar, { opacity: 1, duration: 0.28 }, tWaitIn);
    if (quizRingProg) {
      masterTl.to(
        quizRingProg,
        {
          strokeDashoffset: ringCirc,
          duration: Math.max(0.5, answerStart - countdownStart),
          ease: "none",
        },
        countdownStart
      );
    }
    if (quizWaitBar) masterTl.to(quizWaitBar, { opacity: 0, duration: 0.2 }, answerStart - 0.12);
    if (quizAnswerBanner) {
      masterTl.to(
        quizAnswerBanner,
        { opacity: 1, y: 0, duration: 0.38, ease: "power3.out" },
        answerStart
      );
    }
    if (quizOverlay) masterTl.to(quizOverlay, { opacity: 0, duration: 0.28 }, quizEnd);

    // =========================================================================
    // BABAK 4B: JANGKAR MEMORI (LK.mathAnchorBoard) & END-CARD SKOLACE
    // =========================================================================
    const endCardStart = b4Anc.end + 0.26;
    const ancStage = LK.createStage(virtualStage, masterTl, {
      id: "st-anchor",
      archetype: "math-anchor-board",
      start: b4Anc.start,
      end: b4Anc.end,
    });
    allStages.push(ancStage);

    const ancBoard = LK.mathAnchorBoard(ancStage, {
      title: "Jangkar Memori • Teorema Vieta",
      badge: "KUNCI UTBK",
      items: [
        {
          label: "JUMLAH AKAR",
          tex: "x_1 + x_2 = -\\frac{b}{a}",
          tone: "accent",
        },
        {
          label: "KALI AKAR",
          tex: "x_1x_2 = \\frac{c}{a}",
          tone: "accent",
        },
        {
          label: "JUMLAH KUADRAT",
          tex: "x_1^2 + x_2^2 = (x_1 + x_2)^2 - 2x_1x_2",
          tone: "correct",
        },
      ],
    });

    const ancLines =
      ancBoard?.rows ||
      ancBoard?.items ||
      ancBoard?.lines ||
      ancBoard?.lineEls ||
      Array.from(ancStage.querySelectorAll(".ly-math-anchor-row, .ly-anchor-item, .ly-math-line"));

    ancLines.forEach((rowRef) => {
      const node = rowRef?.root || rowRef;
      if (node) {
        gsap.set(node, { autoAlpha: 0 });
        masterTl.set(node, { autoAlpha: 0 }, 0);
      }
    });

    if (ancLines[0]) {
      LK.writeMathLine(masterTl, ancLines[0], {
        start: at("Jumlah akar", 1, -0.12, "b4_anchor"),
        duration: 1.2,
      });
    }
    if (ancLines[1]) {
      LK.writeMathLine(masterTl, ancLines[1], {
        start: at("kali akar", 1, -0.12, "b4_anchor"),
        duration: 1.1,
      });
    }
    if (ancLines[2]) {
      LK.writeMathLine(masterTl, ancLines[2], {
        start: at("kuadrat tambah kuadrat", 1, -0.12, "b4_anchor"),
        duration: 1.8,
      });
    }

    const endStage = LK.createStage(virtualStage, masterTl, {
      id: "st-end",
      archetype: "end-card",
      start: endCardStart,
      end: totalEnd + 5,
    });
    allStages.push(endStage);

    const endCard = LK.buildEndCard(endStage, {
      brand: "SkolAce",
      domain: "skolace.my.id",
      subtitle: "Belajar UTBK Terarah & Interaktif",
      replayLabel: "↻ Ulangi Materi",
    });

    const replayBtn = endCard?.replayBtn || endStage.querySelector("button");
    if (replayBtn) {
      replayBtn.onclick = () => {
        if (typeof ctx.replay === "function") ctx.replay();
      };
    }

    // =========================================================================
    // RUNTIME HOOKS (onTick, onQuizSelect, onReset, autoFit)
    // =========================================================================
    function onTick(t) {
      const sel = ctx.state.selectedQuizOption;
      const interactive = ctx.state.interactiveQuizEnabled;
      const answered = ctx.state.quizAnswered;
      const revealed = t >= answerStart - 0.04;
      const optionsActive =
        t >= tOptAIn - 0.05 && t < answerStart - 0.04 && interactive && !answered;

      if (quizOverlay) {
        quizOverlay.classList.toggle("is-active", t >= tOverlayIn - 0.1 && t < quizEnd);
      }
      optKeys.forEach((k) => {
        optMap[k].el?.classList.toggle("is-interactive", optionsActive);
      });
      if (quizWaitBar) quizWaitBar.classList.toggle("is-interactive", optionsActive);

      if (quizRingNum && t >= tWaitIn && t <= qp.end + 0.1) {
        const rem = Math.max(
          1,
          Math.ceil((qp.end - t) / (Math.max(0.3, qp.end - qp.start) / 3))
        );
        quizRingNum.textContent = String(Math.min(3, rem));
      }

      if (quizRingWrap && quizWaitHint && quizSkipBtn) {
        if (interactive) {
          quizRingWrap.style.display = "none";
          quizSkipBtn.style.display = answered ? "none" : "inline-flex";
          if (sel === correctOpt) {
            quizWaitHint.textContent = "✓ Tepat Sekali! Lanjut ke pembahasan...";
          } else if (sel && sel !== correctOpt) {
            quizWaitHint.textContent = "✕ Kurang Tepat — simak pembahasannya";
          } else {
            quizWaitHint.textContent = "Pilih jawabanmu untuk melanjutkan";
          }
        } else {
          quizRingWrap.style.display = "block";
          quizSkipBtn.style.display = "none";
          quizWaitHint.textContent = "Pikirkan jawabanmu (Mode Nonton)";
        }
      }

      if (!revealed) {
        optKeys.forEach((key) => {
          const { el, st } = optMap[key];
          const isSel = sel === key;
          el?.classList.toggle("is-selected", isSel && !answered);
          el?.classList.toggle("is-correct", answered && isSel && key === correctOpt);
          el?.classList.toggle("is-wrong", answered && isSel && key !== correctOpt);
          el?.classList.remove("is-eliminated");
          if (st) {
            st.className =
              "quiz-opt-status" +
              (answered && isSel
                ? key === correctOpt
                  ? " is-correct"
                  : " is-danger"
                : isSel
                ? " is-accent"
                : "");
            st.textContent =
              answered && isSel
                ? key === correctOpt
                  ? "✓ Tepat!"
                  : "✕ Salah"
                : isSel
                ? "● Pilihanmu"
                : "";
          }
        });
      } else {
        optKeys.forEach((key) => {
          const { el, st } = optMap[key];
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

        if (quizAnswerBanner && quizAnsTitle) {
          const isWrongSel = Boolean(sel && sel !== correctOpt);
          quizAnswerBanner.classList.toggle("is-wrong-pick", isWrongSel);
          quizAnsTitle.textContent =
            sel === correctOpt
              ? "✓ Tepat Sekali! — Kunci Opsi A"
              : isWrongSel
              ? "✕ Kurang Tepat — Jawabannya Opsi A"
              : "Kunci: Opsi A";
        }
      }

      if (replayBtn) {
        replayBtn.style.pointerEvents = t >= endCardStart - 0.1 ? "auto" : "none";
      }
    }

    function autoFit() {
      if (typeof LK.fitAll !== "function") return;
      allStages.forEach((st) => {
        if (st) LK.fitAll(st);
      });
    }

    return {
      onTick,
      onQuizSelect() {
        onTick(ctx.state.currentTime);
      },
      onReset() {
        optKeys.forEach((k) => optMap[k].el?.classList.remove("is-shaking"));
        onTick(ctx.state.currentTime);
      },
      autoFit,
    };
  }

  window.SkolAceCustomLessons = window.SkolAceCustomLessons || {};
  window.SkolAceCustomLessons["pk-01-05-p1"] = { build };
})();

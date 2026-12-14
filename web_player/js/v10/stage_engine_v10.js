/**
 * SkolAce V10 Declarative Stage Engine (stage_engine_v10.js)
 * Orchestrates SkolAceV10Layout, window.SkolAceV10Actors, and SkolAceV10Ops
 * for schema_version "10.0" scene.json payloads. Zero hardcoded hex colors.
 */
(function () {
  "use strict";

  function buildTopBadge(WK, masterTl, svg, sceneData) {
    const label = sceneData.badge_text || `${sceneData.subtes || "UTBK"} • ${sceneData.judul || sceneData.episode_id || sceneData.subbab_id || ""}`.trim();
    const estW = Math.max(220, Math.min(540, Math.round(label.length * 10.2 + 64)));
    const badge = WK.svgEl("g", { id: "top-badge" });
    const rect = WK.svgEl("rect", {
      x: 44, y: 14, width: estW, height: 42, rx: 21,
      fill: "var(--v-surface)", stroke: "var(--v-border)", "stroke-width": 1.5,
    });
    const dot = WK.svgEl("circle", { cx: 66, cy: 35, r: 5.5, fill: "var(--v-accent)" });
    const txt = WK.svgEl("text", { x: 82, y: 41, "font-size": 17.5, "font-weight": 800, fill: "var(--v-ink)" }, label);
    badge.append(rect, dot, txt);
    gsap.set(badge, { autoAlpha: 0 });
    svg.appendChild(badge);
    if (typeof txt.getComputedTextLength === "function") {
      try {
        const tl = txt.getComputedTextLength();
        if (Number.isFinite(tl) && tl > 20) rect.setAttribute("width", String(Math.min(560, Math.round(tl + 58))));
      } catch { /* ignore detached */ }
    }
    masterTl.to(badge, { autoAlpha: 1, duration: 0.3 }, 0.04);
    return badge;
  }

  function wireQuizContract(masterTl, ctx, quizSlots, quizState, quizPause) {
    const ov = document.getElementById("quiz-overlay");
    const premRow = document.getElementById("quiz-premise-row");
    const qBox = document.getElementById("quiz-question-box");
    const waitBar = document.getElementById("quiz-wait-bar");
    const ringWrap = document.getElementById("quiz-ring-wrap");
    const ringProg = document.getElementById("quiz-ring-progress");
    const ringNum = document.getElementById("quiz-ring-num");
    const waitHint = document.getElementById("quiz-wait-hint");
    const skipBtn = document.getElementById("quiz-skip-btn");
    const ansBanner = document.getElementById("quiz-answer-banner");
    const ansTitle = document.getElementById("quiz-ans-title");
    const ansSub = document.getElementById("quiz-ans-sub");

    const variant = String(quizSlots.variant || "2opt");
    const maxCount = variant === "ds_5opt" ? 5 : variant === "pq_4opt" ? 4 : 2;
    const keys = ["A", "B", "C", "D", "E"];
    const activeKeys = keys.slice(0, maxCount);
    const correctOpt = String(quizSlots.correct || "A").trim().toUpperCase();

    if (ov) ov.dataset.variant = variant;
    if (premRow) premRow.hidden = Boolean(quizSlots.hide_premise);

    if (!quizSlots.domPopulated) {
      const badge = ov?.querySelector(".quiz-phase-badge");
      const fact = ov?.querySelector(".quiz-premise-fact");
      const conc = ov?.querySelector(".quiz-premise-conc");
      if (badge && quizSlots.phase_badge) badge.textContent = quizSlots.phase_badge;
      if (fact && quizSlots.premise_fact !== undefined) fact.textContent = quizSlots.premise_fact;
      if (conc && quizSlots.premise_conc !== undefined) conc.textContent = quizSlots.premise_conc;
      if (qBox && quizSlots.question_html) qBox.innerHTML = quizSlots.question_html;
      else if (qBox && quizSlots.question_text) qBox.textContent = quizSlots.question_text;
      if (quizSlots.options && typeof quizSlots.options === "object") {
        keys.forEach((k) => {
          const el = document.getElementById(`quiz-opt-${k.toLowerCase()}`);
          const tEl = el?.querySelector(".quiz-opt-text");
          const val = quizSlots.options[k] ?? quizSlots.options[k.toLowerCase()];
          if (tEl && val !== undefined) {
            if (typeof val === "string" && val.includes("<")) tEl.innerHTML = val;
            else tEl.textContent = typeof val === "object" ? String(val.text || val.html || "") : String(val);
          }
        });
      }
    }

    const optNodes = keys.map((k) => ({
      key: k,
      el: document.getElementById(`quiz-opt-${k.toLowerCase()}`),
      st: document.getElementById(`quiz-opt-${k.toLowerCase()}-status`),
      enabled: activeKeys.includes(k),
    }));

    const ringCirc = 2 * Math.PI * 26;
    if (ringProg) gsap.set(ringProg, { strokeDasharray: ringCirc, strokeDashoffset: 0 });
    if (ov) gsap.set(ov, { opacity: 0 });
    if (premRow) gsap.set(premRow, { opacity: 0, y: 10 });
    if (qBox) gsap.set(qBox, { opacity: 0, y: 10 });
    optNodes.forEach(({ el, enabled }, idx) => {
      if (!el) return;
      el.hidden = !enabled;
      if (enabled) gsap.set(el, { opacity: 0, x: idx % 2 === 0 ? -20 : 20 });
    });
    if (waitBar) gsap.set(waitBar, { opacity: 0 });
    if (ansBanner) gsap.set(ansBanner, { opacity: 0, y: 8 });
    const kwMark = document.getElementById("quiz-keyword-mark");
    if (kwMark) gsap.set(kwMark, { "--mark-progress": 0 });

    const cdStart = Number(quizPause.start ?? quizState.waitIn ?? 0);
    const ansStart = Number(quizState.answerStart ?? quizPause.answer_start ?? quizPause.end ?? cdStart + 4.5);
    if (ringProg && ansStart > cdStart) {
      masterTl.to(ringProg, { strokeDashoffset: ringCirc, duration: Math.max(0.5, ansStart - cdStart), ease: "none" }, cdStart);
    }

    optNodes.forEach(({ key, el, enabled }) => {
      if (!el || !enabled) return;
      el.onclick = () => {
        const minOptT = Number(quizState.firstOptIn ?? quizState.overlayIn ?? 0);
        if (ctx.state.interactiveQuizEnabled && !ctx.state.quizAnswered && ctx.state.currentTime >= minOptT && ctx.state.currentTime < ansStart) {
          if (key !== correctOpt) {
            el.classList.remove("is-shaking");
            void el.offsetWidth;
            el.classList.add("is-shaking");
          }
          ctx.selectQuizOption(key);
        }
      };
    });
    if (skipBtn) skipBtn.onclick = () => ctx.skipQuiz();

    return {
      onQuizTick(t) {
        const ovIn = Number(quizState.overlayIn ?? cdStart - 8);
        const qEnd = Number(quizState.quizEnd ?? ansStart + 12);
        const firstOpt = Number(quizState.firstOptIn ?? ovIn);
        const waitIn = Number(quizState.waitIn ?? cdStart - 0.5);
        const sel = ctx.state.selectedQuizOption;
        const interactive = ctx.state.interactiveQuizEnabled;
        const answered = ctx.state.quizAnswered;
        const revealed = t >= ansStart - 0.04;
        const active = t >= ovIn - 0.1 && t < qEnd;
        const optsActive = t >= firstOpt - 0.05 && t < ansStart - 0.04 && interactive && !answered;

        if (ov) ov.classList.toggle("is-active", active);
        if (waitBar) waitBar.classList.toggle("is-interactive", optsActive);
        optNodes.forEach(({ el, enabled }) => { if (el && enabled) el.classList.toggle("is-interactive", optsActive); });

        if (ringNum && t >= waitIn && t <= Number(quizPause.end ?? ansStart) + 0.1) {
          const span = Math.max(0.3, Number(quizPause.end ?? ansStart) - cdStart);
          const rem = Math.max(1, Math.ceil((Number(quizPause.end ?? ansStart) - t) / (span / 3)));
          ringNum.textContent = String(Math.min(3, rem));
        }
        if (ringWrap && waitHint && skipBtn) {
          if (interactive) {
            ringWrap.style.display = "none";
            skipBtn.style.display = answered ? "none" : "inline-flex";
            if (sel === correctOpt) waitHint.textContent = "✓ Tepat Sekali! Lanjut ke pembahasan...";
            else if (sel && sel !== correctOpt) waitHint.textContent = "✕ Kurang Tepat — simak pembahasannya";
            else waitHint.textContent = "Pilih jawabanmu untuk melanjutkan";
          } else {
            ringWrap.style.display = "block";
            skipBtn.style.display = "none";
            waitHint.textContent = "Pikirkan jawabanmu (Mode Nonton)";
          }
        }

        optNodes.filter((o) => o.enabled).forEach(({ key, el, st }) => {
          const isSel = sel === key;
          const isCorr = key === correctOpt;
          if (!revealed) {
            el?.classList.toggle("is-selected", isSel && !answered);
            el?.classList.toggle("is-correct", answered && isSel && isCorr);
            el?.classList.toggle("is-wrong", answered && isSel && !isCorr);
            el?.classList.remove("is-eliminated");
            if (st) {
              st.className = "quiz-opt-status" + (answered && isSel ? (isCorr ? " is-correct" : " is-danger") : isSel ? " is-accent" : "");
              st.textContent = answered && isSel ? (isCorr ? "✓ Tepat!" : "✕ Salah") : isSel ? "● Pilihanmu" : "";
            }
          } else {
            el?.classList.remove("is-selected");
            el?.classList.toggle("is-correct", isCorr);
            el?.classList.toggle("is-wrong", isSel && !isCorr);
            el?.classList.toggle("is-eliminated", !isCorr);
            if (st) {
              st.className = "quiz-opt-status " + (isCorr ? "is-correct" : "is-danger");
              st.textContent = isCorr ? (sel === correctOpt ? "✓ Pilihanmu Tepat!" : "✓ Kunci") : (isSel ? "✕ Kurang Tepat" : "✕ Eliminasi");
            }
          }
        });

        if (revealed && ansBanner && ansTitle && ansSub) {
          const isWrongSel = Boolean(sel && sel !== correctOpt);
          ansBanner.classList.toggle("is-wrong-pick", isWrongSel);
          ansTitle.textContent = sel === correctOpt
            ? `✓ Tepat Sekali! — Kunci Opsi ${correctOpt}`
            : isWrongSel
            ? `✕ Kurang Tepat — Jawabannya Opsi ${correctOpt}`
            : `Kunci: Opsi ${correctOpt}`;
          if (quizSlots.answer_sub !== undefined) ansSub.textContent = quizSlots.answer_sub;
        }
      },
      resetQuizUI() {
        optNodes.forEach(({ el }) => el?.classList.remove("is-shaking"));
      },
    };
  }

  function build(masterTl, sceneData, timeline, ctx) {
    const WK = window.SkolAceWritingKit;
    const Layout = window.SkolAceV10Layout;
    const Ops = window.SkolAceV10Ops;
    const Actors = window.SkolAceV10Actors || {};
    if (!WK || !Layout || !Ops) throw new Error("SkolAce V10 modules (WK, V10Layout, V10Ops) belum dimuat.");
    const { svg, activeZone, syncClock: clock } = ctx;
    if (!clock) throw new Error("syncClock tidak tersedia pada ctx.");

    svg.innerHTML = "";
    if (activeZone) activeZone.innerHTML = "";

    const qp = timeline?.quiz_pause || sceneData?.quiz_pause || { start: 300, end: 304.5, answer_start: 304.5, duration_sec: 4.5 };
    const totalDuration = ctx.totalDuration || (Number(timeline?.duration_sec || sceneData?.duration_sec || 0) + 2.0);
    const clockMeta = { quizPause: qp, totalDuration };
    const topBadge = buildTopBadge(WK, masterTl, svg, sceneData || {});

    const refsById = { topBadge };
    const slotMap = {};
    const gridMap = {};
    const actorHandles = [];
    const reservedSlotsMeta = [];
    const stageBlockMap = {};
    const tickRanges = [];
    const revealedSlots = new WeakSet();
    const revealedPanes = new WeakMap();
    const stageEls = [];
    const diagnostics = {
      missingTargets: [],
      svgTextHighlights: [],
      writeCuesExecuted: [],
      registeredRefs: {},
      cueBreakdown: { write: 0, highlight: 0, surgery: 0, svg: 0, other: 0 },
    };
    const quizSlots = {
      ...(sceneData?.quiz || {}),
      correct: sceneData?.quiz?.correct || timeline?.visual_cues?.modul_c_correct || timeline?.visual_cues?.babak_4_quiz?.correct || "A",
    };
    const quizState = { entered: false, waitScheduled: false, overlayIn: null, firstOptIn: null, waitIn: null, answerStart: null, quizEnd: null, anchorStart: null, optTimes: {} };

    const stages = Array.isArray(sceneData?.stages) ? sceneData.stages : [];
    const stageEnters = stages.map((st) => Layout.resolveAnchor(clock, st.enter, st.block_id || null, clockMeta));
    const stageTimelineMeta = [];
    const stageMetaByEl = new WeakMap();
    const MIN_STAGE_GAP = 0.08;
    const STAGE_EXIT_DUR = 0.30;
    const STINGER_EXIT_DUR = 0.26;
    stages.forEach((stage, sIdx) => {
      const sId = stage.id || `v10-stage-${sIdx + 1}`;
      if (stage.block_id) stageBlockMap[sId] = stage.block_id;
      const enterAt = stageEnters[sIdx];
      let exitAt = stage.exit !== undefined && stage.exit !== null ? Layout.resolveAnchor(clock, stage.exit, stage.block_id || null, clockMeta) : null;
      const hasNext = sIdx < stages.length - 1;
      const nextEnter = hasNext ? stageEnters[sIdx + 1] : null;
      const isStinger = stage.type === "stinger";
      const exitDur = isStinger ? STINGER_EXIT_DUR : STAGE_EXIT_DUR;

      if (hasNext && nextEnter !== null) {
        const latestExitStart = Math.max(enterAt + 0.25, Number((nextEnter - MIN_STAGE_GAP - exitDur).toFixed(3)));
        if (exitAt === null && stage.keep_open !== true) {
          exitAt = latestExitStart;
        } else if (exitAt !== null && exitAt > latestExitStart) {
          exitAt = latestExitStart;
        }
      }

      if (isStinger) {
        const endAt = exitAt ?? enterAt + 1.5;
        masterTl.to(topBadge, { autoAlpha: 0, duration: 0.2 }, Math.max(0, enterAt - 0.1));
        masterTl.to(topBadge, { autoAlpha: 1, duration: 0.25 }, Math.max(enterAt + 0.1, endAt - 0.05));
        const stingerRes = Layout.makeStinger(activeZone, masterTl, WK, stage.stinger || stage, enterAt, endAt);
        if (stingerRes?.wrap) {
          const meta = { el: stingerRes.wrap, enterAt, exitAt: endAt, isStinger: true };
          stageTimelineMeta.push(meta);
          stageMetaByEl.set(stingerRes.wrap, meta);
        }
        return;
      }

      if (stage.hide_top_badge || stage.layout?.mode === "anchor") {
        masterTl.to(topBadge, { autoAlpha: 0, duration: 0.25 }, Math.max(0, enterAt - 0.25));
      } else if (stage.hide_top_badge === false) {
        masterTl.to(topBadge, { autoAlpha: 1, duration: 0.25 }, enterAt);
      }

      const prevRefKeys = new Set(Object.keys(refsById));
      const stageEl = Layout.makeStage(activeZone, masterTl, { ...stage, id: sId }, enterAt, exitAt);
      stageEls.push(stageEl);
      const meta = { el: stageEl, enterAt, exitAt, isStinger: false };
      stageTimelineMeta.push(meta);
      stageMetaByEl.set(stageEl, meta);
      refsById[sId] = stageEl;

      const stageActors = Array.isArray(stage.actors) ? stage.actors : [];
      const isLivingOnly = stageActors.length > 0 && stageActors.every((a) => Boolean(Actors[a?.type]?.isLivingCanvas));
      const skipOuterHead = stage.hide_head === true || (stage.hide_head !== false && isLivingOnly);

      let titleEl = null;
      let badgeEl = null;
      const pillSpec = stage.pill || (stage.badge ? { text: stage.badge, tone: stage.badge_tone || "accent" } : null);
      if (!skipOuterHead && (stage.title || pillSpec)) {
        const head = WK.htmlEl("div", { class: "sp-v10-head" });
        titleEl = WK.htmlEl("h2", { class: "sp-v10-title", ...(stage.title_id ? { id: stage.title_id } : {}) }, stage.title || "");
        const pTone = pillSpec?.tone && pillSpec.tone !== "accent" ? ` is-${pillSpec.tone}` : "";
        badgeEl = WK.htmlEl("span", { class: `sp-v10-pill${pTone}`, ...(stage.badge_id ? { id: stage.badge_id } : {}) }, pillSpec?.text || "");
        head.append(titleEl, badgeEl);
        stageEl.appendChild(head);
        refsById[`${sId}:title`] = titleEl;
        refsById[`${sId}:badge`] = badgeEl;
        if (stage.title_id) refsById[stage.title_id] = titleEl;
        if (stage.badge_id) refsById[stage.badge_id] = badgeEl;
      }

      const stageBody = WK.htmlEl("div", { class: "sp-v10-stage-body" });
      stageEl.appendChild(stageBody);
      const effectiveLayout = isLivingOnly && !stage.layout?.preset ? { ...(stage.layout || {}), preset: "living_canvas" } : (stage.layout || {});
      const layoutRes = Layout.createLayoutPreset(WK, stageBody, effectiveLayout);
      Object.assign(refsById, layoutRes.refsById);
      Object.assign(slotMap, layoutRes.slotMap);
      gridMap[sId] = layoutRes.grid;
      layoutRes.slots.forEach((slotEl, idx) => {
        reservedSlotsMeta.push({ stageId: sId, slotId: slotEl.getAttribute("data-slot-id") || `slot-${idx + 1}`, el: slotEl });
      });

      if (Array.isArray(stage.badge_changes) && badgeEl) {
        const origText = badgeEl.textContent;
        const origClass = badgeEl.className;
        stage.badge_changes.forEach((bc) => {
          const bt = Layout.resolveAnchor(clock, bc.anchor, stage.block_id || null, clockMeta);
          const nextClass = `sp-v10-pill${bc.tone && bc.tone !== "accent" ? " is-" + bc.tone : ""}`;
          tickRanges.push({ kind: "badge", el: badgeEl, nextText: bc.text, origText, nextClass, origClass, start: bt, end: null });
        });
      }

      stageActors.forEach((actor, aIdx) => {
        const fn = actor && actor.type ? Actors[actor.type] : null;
        if (typeof fn !== "function") {
          console.warn(`[V10Engine] Actor '${actor?.type}' tidak terdaftar.`);
          return;
        }
        const container = (actor.slot && (slotMap[actor.slot] || refsById[actor.slot]))
          || (actor.region && layoutRes.regions[actor.region])
          || stageBody;
        const resolvedActorId = actor.params?.id || actor.id || (stageActors.length === 1 ? sId : `${sId}-a${aIdx + 1}`);
        const actorCtx = {
          WK, Layout, masterTl, clock, timeline, sceneData, ctx, stage, stageId: sId, stageEl, stageBody,
          actor, actorId: resolvedActorId,
          layout: layoutRes, container, slots: layoutRes.slots, slotMap, grid: layoutRes.grid,
          regions: layoutRes.regions, refsById, quizSlots, revealedSlots, enterAt, exitAt,
          quizPause: qp, totalDuration, replay: ctx.replay,
          registerRef(id, node) { if (id && node) refsById[id] = node; },
        };
        const handle = fn(actorCtx, actor.params || {});
        if (handle && typeof handle === "object") {
          if (handle.refs && typeof handle.refs === "object") Object.assign(refsById, handle.refs);
          if (handle.quiz && typeof handle.quiz === "object") Object.assign(quizSlots, handle.quiz);
          if (handle.quizConfig && typeof handle.quizConfig === "object") Object.assign(quizSlots, handle.quizConfig);
          actorHandles.push(handle);
        }
        if (actor.auto_reveal_slot && container && container.classList?.contains("sp-reserved-slot") && !revealedSlots.has(container)) {
          revealedSlots.add(container);
          gsap.set(container, { autoAlpha: 1, y: 0 });
        }
      });
      if (typeof Layout.fitV10StageText === "function") Layout.fitV10StageText(stageEl);
      diagnostics.registeredRefs[sId] = Object.keys(refsById).filter((k) => !prevRefKeys.has(k));
    });

    const opCtx = {
      masterTl, WK, Layout, clock, ctx, refsById, slotMap, gridMap,
      revealedSlots, revealedPanes, tickRanges, quizState, quizPause: qp,
      totalDuration, diagnostics,
    };
    const cues = Array.isArray(sceneData?.cues) ? sceneData.cues : [];
    cues.forEach((cue) => {
      const defBlk = cue.block_id || cue.blockId || (cue.stage ? stageBlockMap[cue.stage] : null) || null;
      const tStart = Layout.resolveAnchor(clock, cue.anchor, defBlk, clockMeta);
      const tEnd = cue.end_anchor !== undefined && cue.end_anchor !== null
        ? Layout.resolveAnchor(clock, cue.end_anchor, defBlk, clockMeta)
        : typeof cue.duration === "number"
        ? tStart + cue.duration
        : null;
      Ops.executeCueOp(opCtx, { ...cue, start: tStart, end: tEnd });
    });

    // Mutually exclusive stage transition guard: ensure every prior stage is autoAlpha:0 before next enters
    stageTimelineMeta.forEach((curMeta, k) => {
      const guardAt = Math.max(0, Number((curMeta.enterAt - 0.02).toFixed(3)));
      for (let j = 0; j < k; j++) {
        const prevMeta = stageTimelineMeta[j];
        if (prevMeta?.el && curMeta.enterAt > prevMeta.enterAt + 0.05) {
          masterTl.set(prevMeta.el, { autoAlpha: 0 }, guardAt);
        }
      }
    });

    const quizCtrl = wireQuizContract(masterTl, ctx, quizSlots, quizState, qp);
    const replayBtn = refsById["end-replay-btn"] || document.getElementById("end-replay-btn");
    const classTracked = new Map();
    const textTracked = new Map();
    const focusTracked = new Set();
    tickRanges.forEach((r) => {
      if (r.el && typeof r.el.closest === "function") {
        const stEl = r.el.closest(".sp-v10-stage");
        const stMeta = stEl ? stageMetaByEl.get(stEl) : null;
        if (stMeta && stMeta.exitAt !== null && stMeta.exitAt !== undefined) {
          if (r.end === null || r.end > stMeta.exitAt) r.end = stMeta.exitAt;
        }
      }
      if (r.kind === "class") {
        if (!classTracked.has(r.el)) classTracked.set(r.el, new Set());
        classTracked.get(r.el).add(r.className);
      } else if (r.kind === "focus") {
        if (r.el) focusTracked.add(r.el);
        (r.sibs || []).forEach((s) => focusTracked.add(s));
      } else if ((r.kind === "text" || r.kind === "badge") && !textTracked.has(r.el)) {
        textTracked.set(r.el, { origText: r.origText, origClass: r.origClass || null });
      }
    });

    function onTick(t) {
      classTracked.forEach((clsSet, el) => clsSet.forEach((c) => el.classList.remove(c)));
      focusTracked.forEach((el) => {
        el.classList.remove("is-v10-focused", "is-v10-dimmed", "is-active-accent", "is-active-correct", "is-active-danger");
      });
      textTracked.forEach((orig, el) => {
        el.textContent = orig.origText;
        if (orig.origClass !== null) el.className = orig.origClass;
      });
      tickRanges.forEach((r) => {
        if (t >= r.start - 0.02 && (r.end === null || t < r.end - 0.02)) {
          if (r.kind === "class") r.el.classList.add(r.className);
          else if (r.kind === "focus") {
            r.el.classList.remove("is-v10-dimmed");
            r.el.classList.add("is-v10-focused", r.activeClass || "is-active-accent");
            (r.sibs || []).forEach((s) => {
              if (s !== r.el && s.style.visibility !== "hidden") {
                s.classList.remove("is-v10-focused");
                s.classList.add("is-v10-dimmed");
              }
            });
          } else if (r.kind === "text") r.el.textContent = r.nextText;
          else if (r.kind === "badge") {
            r.el.textContent = r.nextText;
            r.el.className = r.nextClass;
          }
        }
      });
      quizCtrl.onQuizTick(t);
      if (replayBtn && quizState.anchorStart !== null) {
        replayBtn.style.pointerEvents = t >= quizState.anchorStart ? "auto" : "none";
      }
      actorHandles.forEach((h) => { if (typeof h.onTick === "function") h.onTick(t); });
    }

    function autoFitAll() {
      if (typeof Layout.fitV10StageText === "function") {
        stageEls.forEach((st) => Layout.fitV10StageText(st));
      }
    }
    if (document.fonts && document.fonts.ready && typeof document.fonts.ready.then === "function") {
      document.fonts.ready.then(() => {
        if (activeZone && stageEls[0] && activeZone.contains(stageEls[0])) autoFitAll();
      }).catch(() => {});
    }

    window.__v10Diagnostics = diagnostics;
    if (diagnostics.missingTargets.length > 0) {
      console.warn(`[V10-DIAG] ${diagnostics.missingTargets.length} cue target gagal ditemukan:`, diagnostics.missingTargets);
    }

    window.__skolaceV10Runtime = {
      schemaVersion: "10.0",
      stageCount: stages.length,
      cueCount: cues.length,
      reservedSlots: reservedSlotsMeta.map(({ stageId, slotId }) => ({ stageId, slotId })),
      refsById,
      slotMap,
      diagnostics,
    };

    return {
      onTick,
      onQuizSelect() { onTick(ctx.state.currentTime); },
      onReset() { quizCtrl.resetQuizUI(); onTick(ctx.state.currentTime); },
      autoFit: autoFitAll,
    };
  }

  window.SkolAceV10Engine = { build };
})();

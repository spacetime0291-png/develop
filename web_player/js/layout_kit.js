/**
 * SkolAce Declarative Percentage-Locked Layout Kit (layout_kit.js)
 * Exposes window.SkolAceLayoutKit (and short alias inside custom modules).
 *
 * - Absolute virtual 1280x720 percentage-locked stages (.ly-stage)
 * - GSAP anti-ghosting lifecycle (autoAlpha 0 at t=0, clean enter/exit)
 * - 7 Wave-1 declarative builders with pure text-leaf write targets
 * - Scale-aware pointAt(), sibling dimming focusItem()/resetFocus(), fitAll()
 * - ZERO hardcoded hex colors, ZERO episode-specific literals.
 */

(function () {
  "use strict";

  const SVG_NS = "http://www.w3.org/2000/svg";

  function el(tag, attrs = {}, children = null) {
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

  function svgNode(tag, attrs = {}, text = null) {
    const node = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v !== null && v !== undefined) node.setAttribute(k, String(v));
    }
    if (text !== null && text !== undefined) node.textContent = String(text);
    return node;
  }

  function appendSlotContent(slotEl, content) {
    if (!slotEl || content === null || content === undefined) return;
    if (content instanceof Node) {
      slotEl.appendChild(content);
    } else if (typeof content === "string") {
      const trimmed = content.trim();
      if (trimmed.startsWith("<")) {
        slotEl.innerHTML = trimmed;
      } else {
        slotEl.textContent = trimmed;
      }
    }
  }

  function toneClass(tone) {
    if (tone === "correct") return "is-correct";
    if (tone === "danger") return "is-danger";
    if (tone === "accent") return "is-accent";
    if (tone === "neutral") return "is-neutral";
    return "";
  }

  function resolveTargetEl(target, fnName = "LK") {
    if (!target) {
      console.warn(`SkolAceLayoutKit.${fnName}: target null/undefined.`);
      return null;
    }
    if (typeof target === "string") {
      const found = document.querySelector(target);
      if (!found) {
        console.warn(`SkolAceLayoutKit.${fnName}: selector "${target}" tidak ditemukan.`);
        return null;
      }
      return found;
    }
    const node = target.root || target;
    if (!(node instanceof Element)) {
      console.warn(`SkolAceLayoutKit.${fnName}: target bukan Element DOM.`);
      return null;
    }
    return node;
  }

  function normTime(t, fnName = "LK") {
    let raw = t;
    if (raw && typeof raw === "object" && "start" in raw) {
      raw = raw.start;
    }
    if (raw === null || raw === undefined || raw === "") {
      console.warn(`SkolAceLayoutKit.${fnName}: waktu kosong/tidak valid, tween diabaikan.`);
      return null;
    }
    const val = Number(raw);
    if (!Number.isFinite(val)) {
      console.warn(`SkolAceLayoutKit.${fnName}: waktu NaN/Infinity (${String(raw)}), tween diabaikan.`);
      return null;
    }
    return Math.max(0, val);
  }

  function normDur(d, fallback = 0.8) {
    let raw = d;
    if (raw && typeof raw === "object" && "dur" in raw) {
      raw = raw.dur;
    }
    const val = Number(raw);
    return Number.isFinite(val) && val > 0 ? val : fallback;
  }

  function resolveStageHost(rootEl) {
    const resolved = typeof rootEl === "string" ? document.querySelector(rootEl) : rootEl;
    if (
      resolved &&
      resolved.id === "active-zone" &&
      resolved.parentElement &&
      resolved.parentElement.classList.contains("sp-virtual-stage")
    ) {
      return resolved.parentElement;
    }
    if (resolved instanceof Element) return resolved;
    return document.getElementById("virtual-stage") || document.getElementById("active-zone");
  }

  /**
   * 1. Create a percentage-locked stage with GSAP anti-ghosting lifecycle.
   */
  function createStage(rootEl, tl, opts = {}) {
    const host = resolveStageHost(rootEl);
    if (!host) {
      console.warn("SkolAceLayoutKit.createStage: container root tidak ditemukan.");
      return null;
    }

    const playerShell = host.closest ? host.closest(".skolace-player") : null;
    if (playerShell) {
      playerShell.classList.add("ly-has-stages");
    }

    const id = String(opts.id || `ly-stage-${Math.random().toString(36).slice(2, 8)}`);
    const archetype = String(opts.archetype || "focal-center").replace(/[^a-z0-9-]/gi, "");
    const parsedStart = normTime(opts.start ?? 0, "createStage");
    const start = parsedStart !== null ? parsedStart : 0;
    const end =
      opts.end !== null && opts.end !== undefined ? normTime(opts.end, "createStage") : null;

    const prevDup = host.querySelector(`.ly-stage[data-stage-id="${id}"]`);
    if (prevDup) prevDup.remove();

    const stageEl = el("div", {
      class: `ly-stage ly-${archetype}`,
      "data-stage-id": id,
    });
    if (tl) stageEl._lyTl = tl;
    host.appendChild(stageEl);

    if (tl && playerShell && !tl._lyQuizModeHooked) {
      tl._lyQuizModeHooked = true;
      const prevOnUpdate = tl.eventCallback("onUpdate");
      tl.eventCallback("onUpdate", function () {
        if (typeof prevOnUpdate === "function") prevOnUpdate.apply(this, arguments);
        const quizStages = host.querySelectorAll(".ly-stage.ly-math-quiz-board");
        let activeQuizStage = null;
        quizStages.forEach((qs) => {
          const st = qs.style;
          const vis = st.visibility !== "hidden" && parseFloat(st.opacity || "1") > 0.05;
          if (vis) activeQuizStage = qs;
        });
        playerShell.classList.toggle("ly-math-quiz-mode", Boolean(activeQuizStage));
        playerShell.classList.toggle(
          "ly-quiz-has-left-problem",
          Boolean(activeQuizStage && activeQuizStage.querySelector(".ly-math-quiz-problem"))
        );
      });
    }

    if (tl) {
      if (!Array.isArray(tl._lyStages)) tl._lyStages = [];
      const prevStage = tl._lyStages.length > 0 ? tl._lyStages[tl._lyStages.length - 1] : null;

      if (start <= 0.05) {
        gsap.set(stageEl, { autoAlpha: 1 });
        tl.set(stageEl, { autoAlpha: 1 }, 0);
      } else {
        gsap.set(stageEl, { autoAlpha: 0 });
        tl.set(stageEl, { autoAlpha: 0 }, 0);
        tl.to(stageEl, { autoAlpha: 1, duration: 0.28, ease: "power2.out", overwrite: "auto" }, start);

        // Mutually exclusive lifecycle: sync previous stage exit to this stage's enter
        // so there is never an all-blank gap or double-stacked stage.
        if (prevStage && prevStage.stageEl !== stageEl) {
          if (prevStage.exitTween) {
            tl.remove(prevStage.exitTween);
          }
          prevStage.exitTween = tl.to(
            prevStage.stageEl,
            { autoAlpha: 0, duration: 0.22, ease: "power2.in", overwrite: "auto" },
            start
          );
          prevStage.end = start;
        }
      }

      let exitTween = null;
      if (end !== null && Number.isFinite(end)) {
        exitTween = tl.to(
          stageEl,
          { autoAlpha: 0, duration: 0.22, ease: "power2.in", overwrite: "auto" },
          Math.max(start + 0.3, end)
        );
      }
      tl._lyStages.push({ stageEl, id, start, end, exitTween });
    } else {
      gsap.set(stageEl, { autoAlpha: start <= 0.05 ? 1 : 0 });
    }

    return stageEl;
  }

  function buildStageHead(stageEl, opts = {}) {
    const headEl = el("div", { class: "ly-stage-head" });
    const titleWrite = el("h2", { class: "ly-title ly-write-target ly-fit" }, opts.title || "");
    headEl.appendChild(titleWrite);

    let badgeEl = null;
    if (opts.badge) {
      badgeEl = el(
        "span",
        { class: `ly-badge ${toneClass(opts.badgeTone)}`.trim() },
        opts.badge
      );
      headEl.appendChild(badgeEl);
    }
    stageEl.appendChild(headEl);
    return { headEl, titleWrite, badgeEl };
  }

  /**
   * 2A. focalCenter Builder
   */
  function focalCenter(stageEl, opts = {}) {
    stageEl = resolveTargetEl(stageEl, "focalCenter");
    if (!stageEl) return null;
    stageEl.classList.add("ly-focal-center");
    const wrap = el("div", { class: "ly-focal-wrap" });
    const head = el("div", { class: "ly-focal-head" });

    let eyebrowWrite = null;
    if (opts.eyebrow !== undefined && opts.eyebrow !== null) {
      const eyebrowWrap = el("div", { class: `ly-eyebrow ${toneClass(opts.eyebrowTone)}`.trim() });
      eyebrowWrite = el("span", { class: "ly-write-target" }, opts.eyebrow);
      eyebrowWrap.appendChild(eyebrowWrite);
      head.appendChild(eyebrowWrap);
    }

    const titleWrite = el("h2", { class: "ly-title ly-write-target ly-fit" });
    setRichOrPlain(titleWrite, opts.title || "");
    head.appendChild(titleWrite);
    wrap.appendChild(head);

    const svgSlot = el("div", { class: "ly-svg-inline ly-svg-slot" });
    appendSlotContent(svgSlot, opts.svgContent);
    wrap.appendChild(svgSlot);

    const main = el("div", { class: "ly-focal-main" });
    let heroWrite = null;
    if (opts.heroText !== undefined) {
      heroWrite = el("div", { class: "ly-hero-text ly-write-target ly-fit" });
      setRichOrPlain(heroWrite, opts.heroText || "");
      main.appendChild(heroWrite);
    }

    const chipsRow = el("div", { class: "ly-chips-row" });
    const chips = (opts.chips || []).map((c) => {
      const chipEl = el("div", { class: `ly-chip ${toneClass(c.tone)}`.trim() });
      let prefixEl = null;
      if (c.prefix) {
        prefixEl = el("span", { class: "ly-chip-prefix" }, c.prefix);
        chipEl.appendChild(prefixEl);
      }
      const labelWrite = el("span", { class: "ly-write-target" });
      setRichOrPlain(labelWrite, c.label || c.text || "");
      chipEl.appendChild(labelWrite);
      chipsRow.appendChild(chipEl);
      return { root: chipEl, prefixEl, labelWrite };
    });
    if (chips.length > 0 || opts.showChipsRow) {
      main.appendChild(chipsRow);
    }
    wrap.appendChild(main);

    const foot = el("div", { class: "ly-focal-foot" });
    let subWrite = null;
    if (opts.subtext !== undefined) {
      subWrite = el("div", { class: "ly-body ly-write-target ly-fit" });
      setRichOrPlain(subWrite, opts.subtext || "");
      foot.appendChild(subWrite);
    }

    const anchorList = el("div", { class: "ly-anchor-list" });
    const anchors = (opts.anchors || []).map((a, idx) => {
      const row = el("div", { class: "ly-anchor-row" });
      const numEl = el(
        "span",
        { class: `ly-num-badge ${toneClass(a.tone)}`.trim() },
        a.num ?? String(idx + 1)
      );
      const textWrite = el("span", { class: "ly-body ly-write-target ly-fit" });
      setRichOrPlain(textWrite, a.text || "");
      row.append(numEl, textWrite);
      anchorList.appendChild(row);
      return { root: row, numEl, textWrite };
    });
    if (anchors.length > 0) {
      foot.appendChild(anchorList);
    }

    let replayBtn = null;
    if (opts.replayLabel) {
      replayBtn = el(
        "button",
        { type: "button", id: "end-replay-btn", class: "ly-replay-btn ly-interactive" },
        opts.replayLabel
      );
      foot.appendChild(replayBtn);
    }

    wrap.appendChild(foot);
    stageEl.appendChild(wrap);

    return {
      wrap,
      eyebrowWrite,
      titleWrite,
      svgSlot,
      heroWrite,
      chipsRow,
      chips,
      subWrite,
      anchorList,
      anchors,
      replayBtn,
    };
  }

  /**
   * 2B. radialMap Builder (Hub + 4 Quadrant Branches + Connector SVG Layer)
   */
  function radialMap(stageEl, opts = {}) {
    stageEl = resolveTargetEl(stageEl, "radialMap");
    if (!stageEl) return null;
    stageEl.classList.add("ly-radial-map");
    const { headEl, titleWrite, badgeEl } = buildStageHead(stageEl, opts);

    const radialBody = el("div", { class: "ly-radial-body" });
    const connectorSlot = el("div", { class: "ly-connector-layer ly-svg-slot" });
    const connectorLines = [];
    if (opts.autoConnectors !== false && !opts.svgContent) {
      const connSvg = svgNode("svg", {
        class: "ly-radial-connectors",
        viewBox: "0 0 1000 1000",
        preserveAspectRatio: "none",
        style: "position:absolute;inset:0;width:100%;height:100%;z-index:1;pointer-events:none;",
        "aria-hidden": "true",
      });
      const paths = [
        "M 500 500 Q 435 325 355 238",
        "M 500 500 Q 565 325 645 238",
        "M 500 500 Q 435 675 355 762",
        "M 500 500 Q 565 675 645 762",
      ];
      paths.forEach((d, idx) => {
        const p = svgNode("path", {
          d,
          class: "ly-dash-flow",
          fill: "none",
          stroke: "var(--v-accent)",
          "stroke-width": 2.8,
          "stroke-linecap": "round",
          "vector-effect": "non-scaling-stroke",
          "data-conn-idx": idx,
          "data-branch": String(idx + 1),
        });
        connSvg.appendChild(p);
        connectorLines.push(p);
      });
      connectorSlot.appendChild(connSvg);
    } else if (opts.svgContent) {
      appendSlotContent(connectorSlot, opts.svgContent);
    }
    radialBody.appendChild(connectorSlot);

    const hubEl = el("div", { class: "ly-hub" });
    const hubTitleWrite = el("div", { class: "ly-hub-title ly-write-target ly-fit" }, opts.hubTitle || "");
    const hubSubWrite = el("div", { class: "ly-hub-sub ly-write-target ly-fit" }, opts.hubSub || "");
    hubEl.append(hubTitleWrite, hubSubWrite);
    radialBody.appendChild(hubEl);

    const posClasses = ["is-tl", "is-tr", "is-bl", "is-br"];
    const branches = (opts.branches || []).slice(0, 4).map((b, idx) => {
      const card = el("div", {
        class: `ly-branch ${posClasses[idx]} ${toneClass(b.tone)}`.trim(),
      });
      const bHead = el("div", { class: "ly-branch-head" });
      const numEl = el(
        "span",
        { class: `ly-num-badge ${toneClass(b.tone)}`.trim() },
        b.num ?? String(idx + 1)
      );
      const bTitleWrite = el("span", { class: "ly-branch-title ly-write-target ly-fit" }, b.title || "");
      bHead.append(numEl, bTitleWrite);

      const ruleWrite = el("div", { class: "ly-branch-rule ly-body ly-write-target ly-fit" }, b.rule || "");
      const exampleWrite = el(
        "div",
        { class: "ly-branch-example ly-write-target ly-fit" },
        b.example || ""
      );
      card.append(bHead, ruleWrite, exampleWrite);
      radialBody.appendChild(card);

      return {
        root: card,
        numEl,
        titleWrite: bTitleWrite,
        ruleWrite,
        exampleWrite,
      };
    });

    stageEl.appendChild(radialBody);

    return {
      headEl,
      radialBody,
      titleWrite,
      badgeEl,
      connectorSlot,
      connectorLines,
      hubEl,
      hubTitleWrite,
      hubSubWrite,
      branches,
    };
  }

  /**
   * 2C. pipeline3 Builder (3 Stations + 2 Connectors + Optional Note)
   */
  function pipeline3(stageEl, opts = {}) {
    stageEl = resolveTargetEl(stageEl, "pipeline3");
    if (!stageEl) return null;
    stageEl.classList.add("ly-pipeline-3");
    const { headEl, titleWrite, badgeEl } = buildStageHead(stageEl, opts);

    const stationClasses = ["is-s1", "is-s2", "is-s3"];
    const rawStations = (opts.stations || []).slice(0, 3);
    while (rawStations.length < 3) rawStations.push({});

    const stations = rawStations.map((st, idx) => {
      const card = el("div", {
        class: `ly-station ${stationClasses[idx]} ${toneClass(st.tone)}`.trim(),
      });
      const sHead = el("div", { class: "ly-station-head" });
      const numEl = el(
        "span",
        { class: `ly-num-badge ${toneClass(st.tone)}`.trim() },
        st.num ?? String(idx + 1)
      );
      sHead.appendChild(numEl);

      let stBadgeEl = null;
      if (st.badge) {
        stBadgeEl = el(
          "span",
          { class: `ly-badge ${toneClass(st.tone)}`.trim() },
          st.badge
        );
        sHead.appendChild(stBadgeEl);
      }

      const svgSlot = el("div", { class: "ly-station-svg ly-svg-slot" });
      appendSlotContent(svgSlot, st.svgContent);

      const stTitleWrite = el("div", { class: "ly-station-title ly-write-target ly-fit" }, st.title || "");
      const bodyWrite = el("div", { class: "ly-station-body ly-body ly-write-target ly-fit" }, st.body || "");
      const exampleWrite = el(
        "div",
        { class: "ly-station-example ly-write-target ly-fit" },
        st.example || ""
      );

      card.append(sHead, svgSlot, stTitleWrite, bodyWrite);
      if (st.example !== undefined) card.appendChild(exampleWrite);
      stageEl.appendChild(card);

      return {
        root: card,
        numEl,
        badgeEl: stBadgeEl,
        svgSlot,
        titleWrite: stTitleWrite,
        bodyWrite,
        exampleWrite,
      };
    });

    const connClasses = ["is-c1", "is-c2"];
    const connectors = connClasses.map((cls, idx) => {
      const cSlot = el("div", { class: `ly-pipe-connector ${cls} ly-svg-slot` });
      const customConn = opts.connectors && opts.connectors[idx];
      if (customConn) {
        appendSlotContent(cSlot, customConn);
      } else {
        const arrSvg = svgNode("svg", { viewBox: "0 0 80 60", "aria-hidden": "true" });
        const line = svgNode("path", {
          d: "M 8 30 L 62 30 M 50 18 L 64 30 L 50 42",
          fill: "none",
          stroke: "var(--v-accent)",
          "stroke-width": 4,
          "stroke-linecap": "round",
          "stroke-linejoin": "round",
        });
        arrSvg.appendChild(line);
        cSlot.appendChild(arrSvg);
      }
      stageEl.appendChild(cSlot);
      return cSlot;
    });

    let noteEl = null;
    let noteWrite = null;
    if (opts.note !== undefined) {
      noteEl = el("div", { class: "ly-pipe-note" });
      noteWrite = el("div", { class: "ly-body ly-write-target ly-fit" }, opts.note || "");
      noteEl.appendChild(noteWrite);
      stageEl.appendChild(noteEl);
    }

    return {
      headEl,
      titleWrite,
      badgeEl,
      stations,
      connectors,
      noteEl,
      noteWrite,
    };
  }

  /**
   * 2D. workbenchEditorial Builder (Full Sentence Deck + Overlay + 2-3 Surgery Notes)
   */
  const PUNCT_NO_SPACE_BEFORE = /^[,.?!:;)\]}…”’]+/;
  const PUNCT_NO_SPACE_AFTER = /[(\[{"“‘]+$/;

  function shouldInsertSpace(prevText, nextText, prevNoSpace, nextNoSpaceBefore) {
    if (prevNoSpace || nextNoSpaceBefore) return false;
    const p = String(prevText || "");
    const n = String(nextText || "");
    if (!p || !n) return false;
    if (PUNCT_NO_SPACE_AFTER.test(p)) return false;
    if (PUNCT_NO_SPACE_BEFORE.test(n)) return false;
    return true;
  }

  /**
   * Render tokens or plain sentence string cleanly into containerEl without
   * spaces before closing punctuation (, . ? ! : ; )) or double spaces.
   */
  function renderTokens(containerEl, tokensOrText, opts = {}) {
    containerEl = resolveTargetEl(containerEl, "renderTokens");
    if (!containerEl) return { tokens: {}, tokenList: [] };
    if (opts.clear !== false) containerEl.innerHTML = "";

    const tokens = {};
    const tokenList = [];
    let items = [];

    if (typeof tokensOrText === "string") {
      const normalized = tokensOrText.replace(/\s+/g, " ").trim();
      if (!normalized) return { tokens, tokenList };
      const rawParts = normalized.split(" ");
      let wordIdx = 0;
      rawParts.forEach((raw) => {
        const m = raw.match(/^([(\[{"“‘]*)(.*?)([,.?!:;)\]}…”’]*)$/);
        const lead = m ? m[1] : "";
        const core = m ? m[2] : raw;
        const trail = m ? m[3] : "";
        if (lead) {
          items.push({ text: lead, isPunct: true, noSpace: true });
        }
        if (core) {
          items.push({
            key: `tok${wordIdx}`,
            text: core,
            noSpace: Boolean(trail),
          });
          wordIdx += 1;
        }
        if (trail) {
          items.push({ text: trail, isPunct: true, noSpaceBefore: true });
        }
      });
    } else if (Array.isArray(tokensOrText)) {
      items = tokensOrText.map((t, idx) => ({
        key: String(t.key || `tok${idx}`),
        text: String(t.text || "").replace(/\s+/g, " ").trim(),
        className: t.className || "",
        noSpace: t.noSpace === true,
        noSpaceBefore: t.noSpaceBefore === true,
        isPunct: t.isPunct === true,
      }));
    }

    let prevItem = null;
    items.forEach((tok, idx) => {
      if (!tok.text) return;
      if (
        prevItem &&
        shouldInsertSpace(prevItem.text, tok.text, prevItem.noSpace, tok.noSpaceBefore)
      ) {
        containerEl.appendChild(document.createTextNode(" "));
      }

      if (tok.isPunct) {
        containerEl.appendChild(document.createTextNode(tok.text));
      } else {
        const key = String(tok.key || `tok${idx}`);
        const spanWrap = el("span", {
          class: `ly-tok ly-token ${tok.className || ""}`.trim(),
          "data-token-key": key,
        });
        const writeEl = el("span", { class: "ly-write-target" }, tok.text);
        spanWrap.appendChild(writeEl);
        containerEl.appendChild(spanWrap);
        spanWrap.key = key;
        spanWrap.root = spanWrap;
        spanWrap.writeEl = writeEl;
        tokens[key] = spanWrap;
        tokenList.push(spanWrap);
      }
      prevItem = tok;
    });

    return { tokens, tokenList };
  }

  function buildSentence(containerEl, text, opts = {}) {
    containerEl = resolveTargetEl(containerEl, "buildSentence");
    if (!containerEl) return { tokens: {}, tokenList: [] };
    return renderTokens(containerEl, String(text || ""), opts);
  }

  function resolveTokenEl(targetEl, fnName = "resolveTokenEl") {
    const node = resolveTargetEl(targetEl, fnName);
    if (!node) return null;
    if (node.classList && (node.classList.contains("ly-tok") || node.classList.contains("ly-token"))) {
      return node;
    }
    const closest = node.closest ? node.closest(".ly-tok, .ly-token") : null;
    if (closest) return closest;
    const childToks = node.querySelectorAll ? node.querySelectorAll(".ly-tok, .ly-token") : [];
    if (childToks.length === 1) return childToks[0];
    if (childToks.length > 1) return null;
    return node;
  }

  function workbenchEditorial(stageEl, opts = {}) {
    stageEl = resolveTargetEl(stageEl, "workbenchEditorial");
    if (!stageEl) return null;
    stageEl.classList.add("ly-workbench-editorial");
    const { headEl, titleWrite, badgeEl } = buildStageHead(stageEl, opts);

    const deckEl = el("div", { class: "ly-workbench-deck" });
    const sentenceEl = el("div", { class: "ly-sentence-area ly-sentence ly-fit" });
    const overlayEl = el("div", { class: "ly-overlay" });

    let tokens = {};
    let tokenList = [];
    if (Array.isArray(opts.tokens) && opts.tokens.length > 0) {
      const rendered = renderTokens(sentenceEl, opts.tokens);
      tokens = rendered.tokens;
      tokenList = rendered.tokenList;
    } else if (opts.sentenceText) {
      if (opts.tokenizeSentence) {
        const rendered = renderTokens(sentenceEl, opts.sentenceText);
        tokens = rendered.tokens;
        tokenList = rendered.tokenList;
      } else {
        const writeEl = el("span", { class: "ly-write-target" }, opts.sentenceText);
        sentenceEl.appendChild(writeEl);
      }
    }

    deckEl.append(sentenceEl, overlayEl);
    stageEl.appendChild(deckEl);

    const cols = Math.max(2, Math.min(3, Number(opts.cols || (opts.notes ? opts.notes.length : 3) || 3)));
    const notesEl = el("div", {
      class: "ly-workbench-notes",
      style: `--ly-cols: ${cols};`,
    });

    const notes = (opts.notes || []).slice(0, 3).map((n, idx) => {
      const card = el("div", { class: `ly-note-card ${toneClass(n.tone)}`.trim() });
      const nHead = el("div", { class: "ly-note-head" });
      const numEl = el(
        "span",
        { class: `ly-num-badge ${toneClass(n.tone)}`.trim() },
        n.num ?? String(idx + 1)
      );
      const nTitleWrite = el("span", { class: "ly-note-title ly-write-target ly-fit" }, n.title || "");
      nHead.append(numEl, nTitleWrite);

      const bodyWrite = el("div", { class: "ly-note-body ly-body ly-write-target ly-fit" }, n.body || "");

      const diffRow = el("div", { class: "ly-note-diff" });
      const diffOldWrite = el("span", { class: "ly-diff-old ly-write-target" }, n.diffOld || "");
      const diffArrow = el("span", { class: "ly-diff-arrow", "aria-hidden": "true" }, "→");
      const diffNewWrite = el("span", { class: "ly-diff-new ly-write-target" }, n.diffNew || "");
      diffRow.append(diffOldWrite, diffArrow, diffNewWrite);

      card.append(nHead, bodyWrite);
      if (n.diffOld !== undefined || n.diffNew !== undefined) {
        card.appendChild(diffRow);
      }
      notesEl.appendChild(card);

      return {
        root: card,
        numEl,
        titleWrite: nTitleWrite,
        bodyWrite,
        diffRow,
        diffOldWrite,
        diffNewWrite,
      };
    });

    stageEl.appendChild(notesEl);

    return {
      headEl,
      titleWrite,
      badgeEl,
      deckEl,
      sentenceEl,
      overlayEl,
      tokens,
      tokenList,
      notesEl,
      notes,
    };
  }

  /**
   * 2E. contrastStack Builder (Top Wrong Lane vs Bottom Right Lane)
   */
  function contrastStack(stageEl, opts = {}) {
    stageEl = resolveTargetEl(stageEl, "contrastStack");
    if (!stageEl) return null;
    stageEl.classList.add("ly-contrast-stack");
    const { headEl, titleWrite, badgeEl } = buildStageHead(stageEl, opts);

    function makeLane(cls, badgeCls, labelText, sentenceText, noteText) {
      const row = el("div", { class: `ly-stack-row ${cls}` });
      const rail = el("div", { class: "ly-stack-rail" });
      const railBadge = el("span", { class: `ly-badge ${badgeCls}` }, labelText);
      const iconSlot = el("div", { class: "ly-svg-slot" });
      rail.append(railBadge, iconSlot);

      const content = el("div", { class: "ly-stack-content" });
      const sentWrite = el("div", { class: "ly-sentence ly-write-target ly-fit" }, sentenceText || "");
      content.appendChild(sentWrite);

      let noteWrite = null;
      if (noteText !== undefined) {
        noteWrite = el("div", { class: "ly-note-body ly-body ly-write-target ly-fit" }, noteText || "");
        content.appendChild(noteWrite);
      }

      row.append(rail, content);
      stageEl.appendChild(row);
      return { row, rail, railBadge, iconSlot, sentWrite, noteWrite };
    }

    const wrong = makeLane(
      "is-wrong",
      "is-danger",
      opts.wrongLabel || "SALAH ✕",
      opts.wrongSentence || "",
      opts.wrongNote
    );
    const right = makeLane(
      "is-right",
      "is-correct",
      opts.rightLabel || "BENAR ✓",
      opts.rightSentence || "",
      opts.rightNote
    );

    return {
      headEl,
      titleWrite,
      badgeEl,
      wrongRow: wrong.row,
      wrongRail: wrong.rail,
      wrongIconSlot: wrong.iconSlot,
      wrongWrite: wrong.sentWrite,
      wrongNoteWrite: wrong.noteWrite,
      rightRow: right.row,
      rightRail: right.rail,
      rightIconSlot: right.iconSlot,
      rightWrite: right.sentWrite,
      rightNoteWrite: right.noteWrite,
    };
  }

  /**
   * 2F. contrastDuel Builder (Left vs Divider vs Right + Bottom Note)
   */
  function contrastDuel(stageEl, opts = {}) {
    stageEl = resolveTargetEl(stageEl, "contrastDuel");
    if (!stageEl) return null;
    stageEl.classList.add("ly-contrast-duel");
    const { headEl, titleWrite, badgeEl } = buildStageHead(stageEl, opts);

    function makeCol(sideCls, cfg = {}) {
      const col = el("div", {
        class: `ly-duel-col ${sideCls} ${toneClass(cfg.tone)}`.trim(),
      });
      let colBadge = null;
      if (cfg.badge) {
        colBadge = el("span", { class: `ly-badge ${toneClass(cfg.tone)}`.trim() }, cfg.badge);
        col.appendChild(colBadge);
      }
      const svgSlot = el("div", { class: "ly-svg-slot ly-duel-icon" });
      appendSlotContent(svgSlot, cfg.svgContent);
      col.appendChild(svgSlot);

      const colTitleWrite = el("div", { class: "ly-duel-title ly-write-target ly-fit" }, cfg.title || "");
      const heroWrite = el("div", { class: "ly-duel-hero ly-hero-text ly-write-target ly-fit" }, cfg.hero || "");
      const bodyWrite = el("div", { class: "ly-body ly-write-target ly-fit" }, cfg.body || "");
      col.append(colTitleWrite, heroWrite, bodyWrite);
      stageEl.appendChild(col);

      return {
        root: col,
        badgeEl: colBadge,
        svgSlot,
        titleWrite: colTitleWrite,
        heroWrite,
        bodyWrite,
      };
    }

    const left = makeCol("is-left", opts.left || {});
    const right = makeCol("is-right", opts.right || {});

    const dividerEl = el("div", { class: "ly-duel-divider" });
    const dividerSymbolEl = el("div", { class: "ly-divider-symbol" }, opts.dividerSymbol || "≠");
    const dividerSvgSlot = el("div", { class: "ly-svg-slot" });
    dividerEl.append(dividerSymbolEl, dividerSvgSlot);
    stageEl.appendChild(dividerEl);

    let noteEl = null;
    let noteWrite = null;
    if (opts.note !== undefined) {
      noteEl = el("div", { class: "ly-duel-note" });
      noteWrite = el("div", { class: "ly-body ly-write-target ly-fit" }, opts.note || "");
      noteEl.appendChild(noteWrite);
      stageEl.appendChild(noteEl);
    }

    return {
      headEl,
      titleWrite,
      badgeEl,
      left,
      right,
      dividerEl,
      dividerSymbolEl,
      dividerSvgSlot,
      noteEl,
      noteWrite,
    };
  }

  /**
   * 2G. quizArena Builder (Left 32% Context Panel Synced with #quiz-overlay)
   */
  function quizArena(stageEl, opts = {}) {
    stageEl = resolveTargetEl(stageEl, "quizArena");
    if (!stageEl) return null;
    stageEl.classList.add("ly-quiz-arena");
    const panelEl = el("div", { class: "ly-quiz-panel" });

    const svgSlot = el("div", { class: "ly-quiz-art ly-svg-slot" });
    appendSlotContent(svgSlot, opts.svgContent);
    panelEl.appendChild(svgSlot);

    let questionWrite = null;
    if (opts.question !== undefined && opts.question !== null) {
      questionWrite = el("div", { class: "ly-quiz-question ly-write-target ly-fit" }, opts.question || "");
      panelEl.appendChild(questionWrite);
    }

    const checksWrap = el("div", { class: "ly-quiz-checks" });
    const checks = (opts.checks || []).slice(0, 3).map((chk, idx) => {
      const row = el("div", { class: `ly-quiz-check-row ${toneClass(chk.tone)}`.trim() });
      const numEl = el(
        "span",
        { class: `ly-num-badge ${toneClass(chk.tone)}`.trim() },
        chk.num ?? String(idx + 1)
      );
      const copy = el("div", { class: "ly-quiz-check-copy" });
      const cTitleWrite = el(
        "div",
        { class: "ly-quiz-check-title ly-write-target ly-fit" },
        chk.title || ""
      );
      const cSubWrite = el(
        "div",
        { class: "ly-quiz-check-sub ly-write-target ly-fit" },
        chk.sub || ""
      );
      copy.append(cTitleWrite, cSubWrite);
      row.append(numEl, copy);
      checksWrap.appendChild(row);

      return {
        root: row,
        numEl,
        titleWrite: cTitleWrite,
        subWrite: cSubWrite,
      };
    });

    panelEl.appendChild(checksWrap);
    stageEl.appendChild(panelEl);

    return {
      panelEl,
      svgSlot,
      questionWrite,
      checksWrap,
      checks,
    };
  }

  /**
   * 3. Scale-aware pointAt(stageEl, pointerEl, targetEl, { offsetY = -18, duration = 0.45 })
   * Moves an overlay SVG pointer/lens accurately in virtual 1280x720 coordinates
   * regardless of desktop (1280x720) or mobile (800x360) scale.
   */
  function pointAt(stageEl, pointerEl, targetEl, opts = {}) {
    stageEl = resolveTargetEl(stageEl, "pointAt");
    pointerEl = resolveTargetEl(pointerEl, "pointAt");
    targetEl = resolveTargetEl(targetEl, "pointAt");
    if (!stageEl || !pointerEl || !targetEl) return null;
    const offsetY = Number.isFinite(Number(opts.offsetY)) ? Number(opts.offsetY) : -18;
    const duration = normDur(opts.duration ?? 0.45, 0.45);
    const ease = opts.ease || "power2.out";

    const parentEl = pointerEl.offsetParent || pointerEl.parentElement || stageEl;
    const pRect = parentEl.getBoundingClientRect();
    const sRect = stageEl.getBoundingClientRect();
    const tRect = targetEl.getBoundingClientRect();
    const ptrRect = pointerEl.getBoundingClientRect();

    const scaleX =
      sRect.width > 0 && stageEl.offsetWidth > 0
        ? sRect.width / stageEl.offsetWidth
        : pRect.width > 0 && parentEl.offsetWidth > 0
        ? pRect.width / parentEl.offsetWidth
        : 1;
    const scaleY =
      sRect.height > 0 && stageEl.offsetHeight > 0
        ? sRect.height / stageEl.offsetHeight
        : scaleX;

    const pw =
      typeof pointerEl.offsetWidth === "number" && pointerEl.offsetWidth > 0
        ? pointerEl.offsetWidth
        : ptrRect.width > 0
        ? ptrRect.width / scaleX
        : parseFloat(pointerEl.getAttribute?.("width") || "40") || 40;
    const ph =
      typeof pointerEl.offsetHeight === "number" && pointerEl.offsetHeight > 0
        ? pointerEl.offsetHeight
        : ptrRect.height > 0
        ? ptrRect.height / scaleY
        : parseFloat(pointerEl.getAttribute?.("height") || "40") || 40;
    const targetCenterX = (tRect.left - pRect.left + tRect.width / 2) / scaleX;
    const targetTopY = (tRect.top - pRect.top) / scaleY;

    const x = Math.round(targetCenterX - pw / 2);
    const y = Math.round(targetTopY + offsetY - ph / 2);

    const tween = gsap.to(pointerEl, {
      x,
      y,
      autoAlpha: opts.autoAlpha ?? 1,
      duration,
      ease,
    });
    if (opts.tl && opts.at !== undefined) {
      const tAt = normTime(opts.at, "pointAt");
      if (tAt !== null) opts.tl.add(tween, tAt);
    }
    return tween;
  }

  /**
   * 4. Sibling Dimming, Focus Reset & Token Choreography (100% GSAP scrub-safe)
   */
  function normalizeHlTone(tone) {
    if (tone === "danger" || tone === "wrong") return "danger";
    if (tone === "correct" || tone === "right") return "correct";
    return "accent";
  }

  function highlightToken(tl, targetEl, atOrOpts, dur = 0.8, tone = "accent") {
    if (!tl) {
      console.warn("SkolAceLayoutKit.highlightToken: timeline null/undefined.");
      return null;
    }
    const rawNode = resolveTargetEl(targetEl, "highlightToken");
    if (!rawNode) return null;
    if (rawNode.tagName && rawNode.tagName.toLowerCase() === "text") {
      return null;
    }
    const tokEl = resolveTokenEl(rawNode, "highlightToken") || rawNode;
    if (!tokEl || (tokEl.tagName && tokEl.tagName.toLowerCase() === "text")) return null;
    if (tokEl.querySelectorAll && tokEl.querySelectorAll(".ly-tok, .ly-token").length > 1) {
      return null;
    }

    const isOptsObj = atOrOpts && typeof atOrOpts === "object" && !Array.isArray(atOrOpts);
    const tAt = isOptsObj
      ? normTime(atOrOpts.start, "highlightToken")
      : normTime(atOrOpts, "highlightToken");
    if (tAt === null) return null;

    const spanDur = isOptsObj
      ? Math.max(0.25, normDur((atOrOpts.end ?? tAt + 0.8) - tAt, 0.8))
      : Math.max(0.15, normDur(dur, 0.8));
    const tEnd = tAt + spanDur;
    const normTone = normalizeHlTone(isOptsObj ? atOrOpts.tone || "accent" : tone);
    const hlStyle = isOptsObj ? atOrOpts.style || "marker" : "";
    const wantSfx = isOptsObj ? atOrOpts.sfx !== false : false;

    if (hlStyle === "marker" || hlStyle === "tint" || hlStyle === "pulse") {
      const cls = hlStyle === "tint" ? "is-hl-tint" : hlStyle === "marker" ? "is-hl-marker" : "";
      gsap.set(tokEl, { scale: 1 });
      if (cls) tokEl.classList.remove(cls);
      tl.call(
        () => {
          if (cls) tokEl.classList.add(cls);
          if (wantSfx) playMicroSfx("pulse");
        },
        null,
        tAt
      );
      tl.to(tokEl, { scale: hlStyle === "pulse" ? 1.08 : 1.04, duration: 0.16, ease: "power2.out", overwrite: "auto" }, tAt);
      tl.call(() => { if (cls) tokEl.classList.remove(cls); }, null, tEnd);
      tl.to(tokEl, { scale: 1, duration: 0.18, ease: "power2.inOut", overwrite: "auto" }, tEnd);
      return tokEl;
    }

    gsap.set(tokEl, { attr: { "data-hl": "" }, scale: 1 });
    tl.set(tokEl, { attr: { "data-hl": normTone } }, tAt);
    tl.to(tokEl, { scale: 1.04, duration: 0.14, ease: "power2.out", overwrite: "auto" }, tAt);
    tl.set(tokEl, { attr: { "data-hl": "" } }, tEnd);
    tl.to(tokEl, { scale: 1, duration: 0.16, ease: "power2.inOut", overwrite: "auto" }, tEnd);
    return tokEl;
  }

  function swapWord(tl, tokenEl, rightText, at) {
    if (!tl) {
      console.warn("SkolAceLayoutKit.swapWord: timeline null/undefined.");
      return null;
    }
    const tokEl = resolveTokenEl(tokenEl, "swapWord");
    if (!tokEl) return null;
    const tAt = normTime(at, "swapWord");
    if (tAt === null) return null;

    const stalePill = tokEl.querySelector(":scope > .ly-swap-pill");
    if (stalePill) stalePill.remove();

    let oldEl = tokEl.querySelector(":scope > .ly-swap-old, :scope > .ly-write-target");
    if (oldEl) {
      oldEl.classList.add("ly-swap-old");
    } else {
      const orig = tokEl.textContent || "";
      tokEl.textContent = "";
      oldEl = el("span", { class: "ly-swap-old" }, orig);
      tokEl.appendChild(oldEl);
    }

    let newEl = tokEl.querySelector(":scope > .ly-swap-new");
    if (!newEl) {
      newEl = el("span", { class: "ly-swap-new" }, String(rightText ?? ""));
      tokEl.appendChild(newEl);
    } else {
      newEl.textContent = String(rightText ?? "");
    }

    const tSwap = tAt + 0.35;

    gsap.set(tokEl, { attr: { "data-hl": "", "data-struck": "" } });
    gsap.set(oldEl, { display: "inline", autoAlpha: 1 });
    gsap.set(newEl, { display: "none", autoAlpha: 0 });
    tl.set(tokEl, { attr: { "data-hl": "", "data-struck": "" } }, 0);
    tl.set(oldEl, { display: "inline", autoAlpha: 1 }, 0);
    tl.set(newEl, { display: "none", autoAlpha: 0 }, 0);

    // Phase 1: inline danger highlight + strikethrough
    tl.set(tokEl, { attr: { "data-hl": "danger", "data-struck": "1" } }, tAt);

    // Phase 2 (+0.35s): smooth inline swap to rightText (correct) at 1em size
    tl.to(oldEl, { autoAlpha: 0, duration: 0.1, ease: "power1.in" }, tSwap);
    tl.set(oldEl, { display: "none" }, tSwap + 0.1);
    tl.set(newEl, { display: "inline", autoAlpha: 0 }, tSwap + 0.1);
    tl.set(tokEl, { attr: { "data-hl": "correct", "data-struck": "" } }, tSwap + 0.1);
    tl.to(newEl, { autoAlpha: 1, duration: 0.18, ease: "power2.out" }, tSwap + 0.1);
    return tokEl;
  }

  function spotlightSvgPart(tl, svgRoot, partName, at, dur = null) {
    if (!tl) {
      console.warn("SkolAceLayoutKit.spotlightSvgPart: timeline null/undefined.");
      return;
    }
    svgRoot = resolveTargetEl(svgRoot, "spotlightSvgPart");
    if (!svgRoot || !svgRoot.querySelectorAll) return;
    const tAt = normTime(at, "spotlightSvgPart");
    if (tAt === null) return;
    const allParts = Array.from(svgRoot.querySelectorAll("[data-part]"));
    if (allParts.length === 0) return;

    const targetName = String(partName || "");
    const targets = allParts.filter((p) => p.getAttribute("data-part") === targetName);
    const others = allParts.filter((p) => p.getAttribute("data-part") !== targetName);

    if (targets.length > 0) {
      tl.to(
        targets,
        {
          opacity: 1,
          filter: "drop-shadow(0 0 8px var(--v-accent))",
          duration: 0.22,
          ease: "power2.out",
          overwrite: "auto",
        },
        tAt
      );
    }
    if (others.length > 0) {
      tl.to(
        others,
        {
          opacity: 0.3,
          filter: "none",
          duration: 0.22,
          ease: "power2.out",
          overwrite: "auto",
        },
        tAt
      );
    }

    if (dur !== null && dur !== undefined) {
      const dVal = normDur(dur, 0);
      if (dVal > 0) {
        const tEnd = tAt + dVal;
        tl.to(
          allParts,
          {
            opacity: 1,
            filter: "none",
            duration: 0.22,
            ease: "power2.inOut",
            overwrite: "auto",
          },
          tEnd
        );
      }
    }
  }

  function isRevealedAt(node, tAt) {
    if (!node || !node.dataset || node.dataset.lyRevealAt === undefined) return true;
    const rev = Number(node.dataset.lyRevealAt);
    return !Number.isFinite(rev) || rev <= tAt + 0.05;
  }

  function revealItem(tl, targetEl, at, opts = {}) {
    if (!tl) {
      console.warn("SkolAceLayoutKit.revealItem: timeline null/undefined.");
      return null;
    }
    const node = resolveTargetEl(targetEl, "revealItem");
    if (!node) return null;
    const tAt = normTime(at, "revealItem");
    if (tAt === null) return null;

    const y = Number.isFinite(Number(opts.y)) ? Number(opts.y) : 14;
    const dur = normDur(opts.dur ?? 0.28, 0.28);

    if (node.dataset) node.dataset.lyRevealAt = String(tAt);
    gsap.set(node, { autoAlpha: 0, y });
    tl.set(node, { autoAlpha: 0, y }, 0);
    tl.to(node, { autoAlpha: 1, y: 0, duration: dur, ease: "power2.out", overwrite: "auto" }, tAt);
    return node;
  }

  function buildEndCard(stageEl, opts = {}) {
    stageEl = resolveTargetEl(stageEl, "buildEndCard");
    if (!stageEl) return null;

    const brand = opts.brand || "SkolAce";
    const domain = opts.domain || "skolace.my.id";
    const subtitle = opts.subtitle || "Belajar UTBK Terarah & Interaktif";
    const replayLabel = opts.replayLabel || "↻ Ulangi Materi";

    const card = el("div", { class: "ly-end-card" });

    const emblemSlot = el("div", { class: "ly-end-emblem ly-ambient-float" });
    const crestSvg = svgNode("svg", { viewBox: "0 0 96 96", "aria-hidden": "true" });
    crestSvg.appendChild(svgNode("polygon", {
      points: "48,6 84,26 84,70 48,90 12,70 12,26",
      fill: "var(--v-accent-soft)",
      stroke: "var(--v-accent)",
      "stroke-width": 3,
      "stroke-linejoin": "round",
    }));
    crestSvg.appendChild(svgNode("circle", {
      cx: 48,
      cy: 48,
      r: 22,
      fill: "var(--v-surface)",
      stroke: "var(--v-accent)",
      "stroke-width": 2.4,
    }));
    crestSvg.appendChild(svgNode("path", {
      d: "M 36 49 L 44 57 L 61 38",
      fill: "none",
      stroke: "var(--v-correct)",
      "stroke-width": 4.2,
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
    }));
    emblemSlot.appendChild(crestSvg);

    const brandEl = el("h2", { class: "ly-end-brand ly-write-target" }, brand);
    const domainEl = el("div", { class: "ly-end-domain" }, domain);
    const subEl = el("p", { class: "ly-end-sub ly-write-target" }, subtitle);

    const replayBtn = el(
      "button",
      { type: "button", id: "end-replay-btn", class: "ly-replay-btn ly-interactive" },
      replayLabel
    );

    card.append(emblemSlot, brandEl, domainEl, subEl, replayBtn);
    stageEl.appendChild(card);

    return {
      root: card,
      emblemSlot,
      crestSvg,
      brandEl,
      domainEl,
      subEl,
      replayBtn,
    };
  }

  function focusItem(tl, time, activeEl, siblingEls, opts = {}) {
    if (!tl) {
      console.warn("SkolAceLayoutKit.focusItem: timeline null/undefined.");
      return;
    }
    const tAt = normTime(time, "focusItem");
    if (tAt === null) return;
    const activeNode = resolveTargetEl(activeEl, "focusItem");
    if (!activeNode) return;

    const dimOpacity = Number.isFinite(Number(opts.dimOpacity)) ? Number(opts.dimOpacity) : 0.28;
    const scale = Number.isFinite(Number(opts.scale)) ? Number(opts.scale) : 1.015;
    const dur = normDur(opts.duration ?? 0.25, 0.25);

    tl.set(activeNode, { attr: { "data-focus": "active" } }, tAt);
    tl.to(activeNode, { autoAlpha: 1, opacity: 1, scale, y: -2, duration: dur, ease: "power2.out", overwrite: "auto" }, tAt);
    const sibs = (Array.isArray(siblingEls) ? siblingEls : [])
      .map((s) => (typeof s === "string" ? document.querySelector(s) : s?.root || s))
      .filter((s) => s instanceof Element && s !== activeNode && isRevealedAt(s, tAt));
    if (sibs.length > 0) {
      tl.set(sibs, { attr: { "data-focus": "dim" } }, tAt);
      tl.to(sibs, { opacity: dimOpacity, scale: 1, y: 0, duration: dur, ease: "power2.out", overwrite: "auto" }, tAt);
      const staleHighlights = [];
      sibs.forEach((s) => {
        if (s.hasAttribute && (s.hasAttribute("data-hl") || s.hasAttribute("data-struck"))) {
          staleHighlights.push(s);
        }
        if (s.querySelectorAll) {
          s.querySelectorAll("[data-hl], [data-struck], .ly-tok, .ly-token").forEach((n) => staleHighlights.push(n));
        }
      });
      if (staleHighlights.length > 0) {
        tl.set(staleHighlights, { attr: { "data-hl": "", "data-struck": "" }, scale: 1 }, tAt);
      }
    }
  }

  function resetFocus(tl, time, allEls, opts = {}) {
    if (!tl) {
      console.warn("SkolAceLayoutKit.resetFocus: timeline null/undefined.");
      return;
    }
    const tAt = normTime(time, "resetFocus");
    if (tAt === null) return;
    if (!Array.isArray(allEls)) {
      console.warn("SkolAceLayoutKit.resetFocus: allEls bukan array.");
      return;
    }
    const els = allEls
      .map((s) => (typeof s === "string" ? document.querySelector(s) : s?.root || s))
      .filter((s) => s instanceof Element && isRevealedAt(s, tAt));
    if (els.length === 0) return;
    const dur = normDur(opts.duration ?? 0.25, 0.25);
    tl.set(els, { attr: { "data-focus": "" } }, tAt);
    tl.to(els, { opacity: 1, scale: 1, y: 0, duration: dur, ease: "power2.out", overwrite: "auto" }, tAt);
  }

  /**
   * 5. Auto-Shrink Safety Net: shrink by 2px (max 3 steps, floor 21px) if clipped.
   */
  function shrinkNode(node) {
    const curSize = parseFloat(window.getComputedStyle(node).fontSize || "22");
    if (!Number.isFinite(curSize) || curSize <= 21) return false;
    const nextSize = Math.max(21, curSize - 2);
    if (nextSize >= curSize) return false;
    node.style.fontSize = `${nextSize}px`;
    return true;
  }

  function fitAll(stageEl) {
    stageEl = resolveTargetEl(stageEl, "fitAll");
    if (!stageEl) return;
    const targets = stageEl.querySelectorAll(".ly-fit, .ly-write-target");
    targets.forEach((node) => {
      if (node.clientHeight <= 0 || node.clientWidth <= 0) return;
      let steps = 0;
      while (node.scrollHeight > node.clientHeight + 2 && steps < 3) {
        if (!shrinkNode(node)) break;
        steps += 1;
      }
    });

    const containers = stageEl.querySelectorAll(
      ".ly-branch, .ly-station, .ly-note-card, .ly-stack-row, .ly-duel-col, .ly-workbench-deck, .ly-quiz-check-row, .ly-focal-wrap"
    );
    containers.forEach((box) => {
      if (box.clientHeight <= 0) return;
      let steps = 0;
      while (box.scrollHeight > box.clientHeight + 2 && steps < 3) {
        let changed = false;
        box.querySelectorAll(".ly-fit, .ly-write-target").forEach((child) => {
          if (shrinkNode(child)) changed = true;
        });
        if (!changed) break;
        steps += 1;
      }
    });
  }

  /**
   * 6. Scoped Math & Quantitative Primitives (KaTeX + Deterministic SVG)
   */
  function texToFallbackText(tex) {
    return String(tex ?? "")
      .replace(/\\frac\s*\{([^{}]+)\}\s*\{([^{}]+)\}/g, "($1)/($2)")
      .replace(/\\sqrt\s*\{([^{}]+)\}/g, "√($1)")
      .replace(/\^\s*\{2\}|\^2\b/g, "²")
      .replace(/\^\s*\{3\}|\^3\b/g, "³")
      .replace(/\\times/g, "×")
      .replace(/\\cdot/g, "·")
      .replace(/\\div/g, "÷")
      .replace(/\\pm/g, "±")
      .replace(/\\leq|\\le/g, "≤")
      .replace(/\\geq|\\ge/g, "≥")
      .replace(/\\neq|\\ne/g, "≠")
      .replace(/\\approx/g, "≈")
      .replace(/\\infty/g, "∞")
      .replace(/\\pi/g, "π")
      .replace(/\\theta/g, "θ")
      .replace(/\\alpha/g, "α")
      .replace(/\\beta/g, "β")
      .replace(/\\rightarrow|\\to/g, "→")
      .replace(/\\left|\\right/g, "")
      .replace(/[{}]/g, "")
      .replace(/\s+/g, " ")
      .trim();
  }

  function renderSingleTex(targetEl, rawTex, displayMode) {
    const clean = String(rawTex ?? "")
      .trim()
      .replace(/^\$\$([\s\S]*)\$\$$/, "$1")
      .replace(/^\$([\s\S]*)\$$/, "$1")
      .trim();
    if (!clean) {
      targetEl.textContent = "";
      return;
    }
    if (window.katex && typeof window.katex.render === "function") {
      try {
        window.katex.render(clean, targetEl, {
          displayMode: Boolean(displayMode),
          throwOnError: false,
          strict: "ignore",
        });
        return;
      } catch {
        // Fall through to clean plain-text fallback
      }
    }
    const fb = el("span", { class: "ly-math-fallback" }, texToFallbackText(clean));
    targetEl.textContent = "";
    targetEl.appendChild(fb);
  }

  function hasRichOrMathSyntax(raw) {
    const s = String(raw ?? "");
    if (!s) return false;
    if (/<\/?(?:strong|b|em|i|span|code|br)\b/i.test(s)) return true;
    if (/\$[^$]+\$/.test(s)) return true;
    if (/\\(?:frac|text|quad|qquad|implies|Rightarrow|iff|cdot|sqrt|times|pm|leq|geq|neq|approx|infty|pi|theta|alpha|beta|left|right)\b|\\;|\\,/.test(s)) {
      return true;
    }
    if (/[_^]\{?[\w+-]+\}?/.test(s)) return true;
    return false;
  }

  function setRichOrPlain(targetEl, rawText) {
    if (!targetEl) return targetEl;
    const s = String(rawText ?? "");
    if (hasRichOrMathSyntax(s)) {
      return renderRichMath(targetEl, s, { display: false });
    }
    targetEl.textContent = s;
    return targetEl;
  }

  function appendFormattedProse(targetEl, textSegment) {
    const s = String(textSegment ?? "");
    if (!s) return;
    const tagRe = /<(strong|b|em)>([\s\S]*?)<\/\1>/gi;
    let lastIdx = 0;
    let m;
    while ((m = tagRe.exec(s)) !== null) {
      if (m.index > lastIdx) {
        const plain = s.slice(lastIdx, m.index).replace(/<\/?(?:strong|b|em|span|div|p)[^>]*>/gi, "");
        if (plain) targetEl.appendChild(document.createTextNode(plain));
      }
      const tagName = m[1].toLowerCase() === "em" ? "em" : "strong";
      const child = document.createElement(tagName);
      appendFormattedProse(child, m[2]);
      targetEl.appendChild(child);
      lastIdx = tagRe.lastIndex;
    }
    if (lastIdx < s.length) {
      const tail = s.slice(lastIdx).replace(/<\/?(?:strong|b|em|span|div|p)[^>]*>/gi, "");
      if (tail) targetEl.appendChild(document.createTextNode(tail));
    }
  }

  function isBareMathExpression(raw) {
    const s = String(raw ?? "").trim();
    if (!s || /\$/.test(s)) return false;
    const hasLatexCmd = /\\(?:frac|text|quad|qquad|implies|Rightarrow|iff|cdot|sqrt|times|pm|leq|geq|neq|approx|infty|pi|theta|alpha|beta|left|right)\b|\\;|\\,/.test(s);
    if (hasLatexCmd) return true;
    const hasMathOp = /[_^]|\s[=≠≤≥]\s/.test(s);
    if (!hasMathOp) return false;
    const stripped = s.replace(/\\text\{[^}]*\}/g, "");
    const proseWords = stripped.match(/\b[a-zA-Z]{4,}\b/g) || [];
    return proseWords.length <= 3;
  }

  function renderRichMath(targetEl, rawText, opts = {}) {
    const node = resolveTargetEl(targetEl, "renderRichMath");
    if (!node) return null;
    const display = Boolean(opts.display);
    const raw = String(rawText ?? "");
    node.textContent = "";
    if (!raw.trim()) return node;

    // Normalize <b> -> <strong> for consistent semantic formatting
    const normalized = raw
      .replace(/<\s*b\s*>/gi, "<strong>")
      .replace(/<\s*\/\s*b\s*>/gi, "</strong>");

    if (opts.assumeMath || isBareMathExpression(normalized)) {
      const cleanBare = normalized.replace(/<\/?(?:strong|em)>/gi, "");
      renderSingleTex(node, cleanBare, display);
      return node;
    }

    if (/\$[^$]+\$|\$\$[\s\S]+?\$\$/.test(normalized)) {
      const parts = normalized.split(/(\$\$[\s\S]*?\$\$|\$[^$]+?\$)/g);
      parts.forEach((part) => {
        if (!part) return;
        if (part.startsWith("$$") && part.endsWith("$$")) {
          const span = el("span", { class: "ly-math-inline-block" });
          renderSingleTex(span, part, true);
          node.appendChild(span);
        } else if (part.startsWith("$") && part.endsWith("$")) {
          const span = el("span", { class: "ly-math-inline" });
          renderSingleTex(span, part, false);
          node.appendChild(span);
        } else {
          appendFormattedProse(node, part);
        }
      });
      return node;
    }

    appendFormattedProse(node, normalized);
    return node;
  }

  function renderMath(targetEl, tex, opts = {}) {
    const node = resolveTargetEl(targetEl, "renderMath");
    if (!node) return null;
    const display = Boolean(opts.display);
    const raw = String(tex ?? "");
    const isPureWrapped =
      /^\s*\$\$[\s\S]*\$\$\s*$/.test(raw) || /^\s*\$[^$]+\$\s*$/.test(raw);
    if (!isPureWrapped) {
      return renderRichMath(node, raw, { display, assumeMath: opts.assumeMath });
    }
    node.textContent = "";
    renderSingleTex(node, raw, display);
    return node;
  }

  function mathStepper(containerEl, steps = [], opts = {}) {
    const host = resolveTargetEl(containerEl, "mathStepper");
    if (!host) return null;
    const maxVisible = Math.max(2, Math.min(4, Number(opts.maxVisible) || 3));
    const dimOpacity = Number.isFinite(Number(opts.dimOpacity)) ? Number(opts.dimOpacity) : 0.36;
    const displayDefault = opts.display !== false;

    const wrap = el("div", { class: "ly-math-stepper" });
    const stepItems = (Array.isArray(steps) ? steps : []).map((st, idx) => {
      const cfg = typeof st === "string" ? { tex: st } : st || {};
      const row = el("div", {
        class: `ly-math-step ${toneClass(cfg.tone)}`.trim(),
        "data-step-idx": String(idx),
      });
      let badgeEl = null;
      if (cfg.label !== false) {
        badgeEl = el(
          "span",
          { class: `ly-num-badge ${toneClass(cfg.tone)}`.trim() },
          cfg.label ?? String(idx + 1)
        );
        row.appendChild(badgeEl);
      }
      const exprEl = el("div", { class: "ly-math-step-expr ly-fit" });
      renderMath(exprEl, cfg.tex || "", { display: cfg.display ?? displayDefault });
      row.appendChild(exprEl);

      let noteEl = null;
      if (cfg.note !== undefined && cfg.note !== null && String(cfg.note).trim() !== "") {
        noteEl = el("div", { class: "ly-math-step-note ly-body ly-fit" }, String(cfg.note));
        row.appendChild(noteEl);
      }
      wrap.appendChild(row);
      return { root: row, badgeEl, exprEl, noteEl, idx };
    });

    host.appendChild(wrap);

    function applyFocus(activeIdx, tl = null, at = null) {
      if (stepItems.length === 0) return;
      const clamped = Math.max(0, Math.min(stepItems.length - 1, Number(activeIdx) || 0));
      const winEnd = Math.max(Math.min(stepItems.length - 1, maxVisible - 1), clamped);
      const winStart = Math.max(0, winEnd - maxVisible + 1);
      const tAt = tl && at !== null && at !== undefined ? normTime(at, "mathStepper.focusStep") : null;

      stepItems.forEach((item, i) => {
        const inWin = i >= winStart && i <= winEnd;
        const isAct = i === clamped;
        const targetOpacity = !inWin ? 0 : isAct ? 1 : dimOpacity;
        const targetDisp = inWin ? "flex" : "none";

        if (tl && tAt !== null) {
          tl.set(item.root, { display: targetDisp }, tAt);
          tl.to(
            item.root,
            { autoAlpha: targetOpacity, opacity: targetOpacity, duration: 0.22, ease: "power2.out", overwrite: "auto" },
            tAt
          );
          tl.call(
            () => {
              item.root.classList.toggle("is-active", isAct);
              item.root.classList.toggle("is-dimmed", inWin && !isAct);
            },
            null,
            tAt
          );
        } else {
          item.root.style.display = targetDisp;
          item.root.classList.toggle("is-active", isAct);
          item.root.classList.toggle("is-dimmed", inWin && !isAct);
          gsap.set(item.root, { autoAlpha: targetOpacity, opacity: targetOpacity });
        }
      });
    }

    if (stepItems.length > maxVisible) {
      applyFocus(0);
    }

    return {
      root: wrap,
      steps: stepItems,
      focusStep(idx, tl = null, at = null) {
        applyFocus(idx, tl, at);
      },
    };
  }

  function niceStep(span) {
    const raw = Math.max(1e-6, span) / 6;
    const mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const norm = raw / mag;
    if (norm <= 1.5) return 1 * mag;
    if (norm <= 3) return 2 * mag;
    if (norm <= 7) return 5 * mag;
    return 10 * mag;
  }

  function toneStrokeVar(tone) {
    if (tone === "correct") return "var(--v-correct)";
    if (tone === "danger") return "var(--v-danger)";
    if (tone === "muted") return "var(--v-muted)";
    if (tone === "ink") return "var(--v-ink)";
    return "var(--v-accent)";
  }

  function coordPlot(containerEl, opts = {}) {
    const host = resolveTargetEl(containerEl, "coordPlot");
    if (!host) return null;

    const W = Math.max(240, Number(opts.width) || 520);
    const H = Math.max(180, Number(opts.height) || 360);
    const pad = { top: 28, right: 32, bottom: 38, left: 46, ...(opts.padding || {}) };
    const xRange = Array.isArray(opts.xRange) && opts.xRange.length === 2 ? opts.xRange.map(Number) : [-5, 5];
    const yRange = Array.isArray(opts.yRange) && opts.yRange.length === 2 ? opts.yRange.map(Number) : [-5, 5];
    const xMin = xRange[0];
    const xMax = xRange[1] > xRange[0] ? xRange[1] : xRange[0] + 10;
    const yMin = yRange[0];
    const yMax = yRange[1] > yRange[0] ? yRange[1] : yRange[0] + 10;

    const plotW = W - pad.left - pad.right;
    const plotH = H - pad.top - pad.bottom;
    const toPxX = (x) => pad.left + ((x - xMin) / (xMax - xMin)) * plotW;
    const toPxY = (y) => pad.top + ((yMax - y) / (yMax - yMin)) * plotH;
    const toPx = (x, y) => [toPxX(x), toPxY(y)];

    const wrap = el("div", { class: "ly-coord-plot" });
    const svg = svgNode("svg", {
      class: "ly-coord-svg",
      viewBox: `0 0 ${W} ${H}`,
      preserveAspectRatio: "xMidYMid meet",
      "aria-label": opts.ariaLabel || "Grafik Koordinat Kartesius",
    });

    const xStep = Number(opts.xStep) || niceStep(xMax - xMin);
    const yStep = Number(opts.yStep) || niceStep(yMax - yMin);

    if (opts.showGrid !== false) {
      const gridG = svgNode("g", { "data-part": "grid" });
      for (let gx = Math.ceil(xMin / xStep) * xStep; gx <= xMax + 1e-9; gx += xStep) {
        const px = toPxX(gx);
        gridG.appendChild(svgNode("line", {
          x1: px.toFixed(1), y1: pad.top, x2: px.toFixed(1), y2: H - pad.bottom,
          stroke: "var(--v-border)", "stroke-width": 1, opacity: 0.65,
        }));
      }
      for (let gy = Math.ceil(yMin / yStep) * yStep; gy <= yMax + 1e-9; gy += yStep) {
        const py = toPxY(gy);
        gridG.appendChild(svgNode("line", {
          x1: pad.left, y1: py.toFixed(1), x2: W - pad.right, y2: py.toFixed(1),
          stroke: "var(--v-border)", "stroke-width": 1, opacity: 0.65,
        }));
      }
      svg.appendChild(gridG);
    }

    const axesG = svgNode("g", { "data-part": "axes" });
    const axisY = yMin <= 0 && yMax >= 0 ? toPxY(0) : H - pad.bottom;
    const axisX = xMin <= 0 && xMax >= 0 ? toPxX(0) : pad.left;

    axesG.appendChild(svgNode("line", {
      x1: pad.left, y1: axisY.toFixed(1), x2: W - pad.right + 6, y2: axisY.toFixed(1),
      stroke: "var(--v-ink)", "stroke-width": 2.2, "stroke-linecap": "round",
    }));
    axesG.appendChild(svgNode("line", {
      x1: axisX.toFixed(1), y1: H - pad.bottom, x2: axisX.toFixed(1), y2: pad.top - 6,
      stroke: "var(--v-ink)", "stroke-width": 2.2, "stroke-linecap": "round",
    }));

    axesG.appendChild(svgNode("text", {
      x: W - pad.right + 12, y: axisY + 5,
      fill: "var(--v-ink)", "font-size": 16, "font-weight": 800,
    }, opts.xLabel || "x"));
    axesG.appendChild(svgNode("text", {
      x: axisX + 8, y: pad.top - 10,
      fill: "var(--v-ink)", "font-size": 16, "font-weight": 800,
    }, opts.yLabel || "y"));

    for (let gx = Math.ceil(xMin / xStep) * xStep; gx <= xMax + 1e-9; gx += xStep) {
      if (Math.abs(gx) < 1e-6) continue;
      const px = toPxX(gx);
      const lbl = Number.isInteger(gx) ? String(gx) : gx.toFixed(1);
      axesG.appendChild(svgNode("text", {
        x: px.toFixed(1), y: Math.min(H - 8, axisY + 20).toFixed(1),
        "text-anchor": "middle", fill: "var(--v-muted)", "font-size": 16, "font-weight": 600,
      }, lbl));
    }
    for (let gy = Math.ceil(yMin / yStep) * yStep; gy <= yMax + 1e-9; gy += yStep) {
      if (Math.abs(gy) < 1e-6) continue;
      const py = toPxY(gy);
      const lbl = Number.isInteger(gy) ? String(gy) : gy.toFixed(1);
      axesG.appendChild(svgNode("text", {
        x: Math.max(18, axisX - 10).toFixed(1), y: (py + 5).toFixed(1),
        "text-anchor": "end", fill: "var(--v-muted)", "font-size": 16, "font-weight": 600,
      }, lbl));
    }
    svg.appendChild(axesG);

    const rawCurves = Array.isArray(opts.curves)
      ? opts.curves
      : opts.fn || opts.curvePoints
      ? [{ fn: opts.fn, points: opts.curvePoints, tone: opts.tone, strokeWidth: opts.strokeWidth }]
      : [];

    const yMargin = (yMax - yMin) * 0.08;
    const curveEls = rawCurves.map((c, idx) => {
      const g = svgNode("g", { "data-part": `curve-${idx}` });
      const ptsList = [];
      if (typeof c.fn === "function") {
        const samples = 120;
        let seg = [];
        for (let s = 0; s <= samples; s++) {
          const xv = xMin + (s / samples) * (xMax - xMin);
          const yv = Number(c.fn(xv));
          if (Number.isFinite(yv) && yv >= yMin - yMargin && yv <= yMax + yMargin) {
            seg.push(`${toPxX(xv).toFixed(1)},${toPxY(yv).toFixed(1)}`);
          } else if (seg.length > 1) {
            ptsList.push(seg);
            seg = [];
          } else {
            seg = [];
          }
        }
        if (seg.length > 1) ptsList.push(seg);
      } else if (Array.isArray(c.points) && c.points.length > 1) {
        const seg = c.points.map((pt) => {
          const px = Array.isArray(pt) ? pt[0] : pt.x;
          const py = Array.isArray(pt) ? pt[1] : pt.y;
          return `${toPxX(Number(px)).toFixed(1)},${toPxY(Number(py)).toFixed(1)}`;
        });
        ptsList.push(seg);
      }

      const paths = ptsList.map((seg) => {
        const d = `M ${seg.join(" L ")}`;
        const pEl = svgNode("path", {
          d,
          fill: "none",
          stroke: toneStrokeVar(c.tone),
          "stroke-width": Number(c.strokeWidth) || 3.4,
          "stroke-linecap": "round",
          "stroke-linejoin": "round",
        });
        if (c.dashed) pEl.setAttribute("stroke-dasharray", "7 5");
        g.appendChild(pEl);
        return pEl;
      });
      svg.appendChild(g);
      return { group: g, paths };
    });

    const guideG = svgNode("g", { "data-part": "guides" });
    const pointsG = svgNode("g", { "data-part": "points" });
    const placedBoxes = [];
    const pointEls = [];
    const guideEls = [];

    (Array.isArray(opts.points) ? opts.points : []).forEach((pt, idx) => {
      const px = toPxX(Number(pt.x));
      const py = toPxY(Number(pt.y));
      const color = toneStrokeVar(pt.tone);

      if (pt.guideLines !== false && (pt.guideLines || pt.dashed)) {
        const g1 = svgNode("line", {
          x1: px.toFixed(1), y1: py.toFixed(1), x2: px.toFixed(1), y2: axisY.toFixed(1),
          stroke: "var(--v-muted)", "stroke-width": 1.6, "stroke-dasharray": "5 4",
        });
        const g2 = svgNode("line", {
          x1: px.toFixed(1), y1: py.toFixed(1), x2: axisX.toFixed(1), y2: py.toFixed(1),
          stroke: "var(--v-muted)", "stroke-width": 1.6, "stroke-dasharray": "5 4",
        });
        guideG.append(g1, g2);
        guideEls.push(g1, g2);
      }

      const dot = svgNode("circle", {
        cx: px.toFixed(1), cy: py.toFixed(1), r: 6.5,
        fill: color, stroke: "var(--v-surface)", "stroke-width": 2.2,
        "data-point-idx": String(idx),
      });
      pointsG.appendChild(dot);

      let labelEl = null;
      if (pt.label) {
        const textStr = String(pt.label);
        const estW = Math.max(36, textStr.length * 9.5);
        const estH = 20;
        const candidates = [
          [12, -12, "start"],
          [12, 22, "start"],
          [-12, -12, "end"],
          [-12, 22, "end"],
          [0, -18, "middle"],
          [0, 26, "middle"],
        ];
        let chosen = candidates[0];
        for (const cand of candidates) {
          const lx = px + cand[0];
          const ly = py + cand[1];
          const bx1 = cand[2] === "start" ? lx : cand[2] === "end" ? lx - estW : lx - estW / 2;
          const bx2 = bx1 + estW;
          const by1 = ly - estH;
          const by2 = ly;
          const inBounds = bx1 >= 4 && bx2 <= W - 4 && by1 >= 4 && by2 <= H - 4;
          const overlaps = placedBoxes.some(
            (b) => !(bx2 < b.x1 || bx1 > b.x2 || by2 < b.y1 || by1 > b.y2)
          );
          if (inBounds && !overlaps) {
            chosen = cand;
            placedBoxes.push({ x1: bx1, x2: bx2, y1: by1, y2: by2 });
            break;
          }
        }
        labelEl = svgNode("text", {
          x: (px + chosen[0]).toFixed(1),
          y: (py + chosen[1]).toFixed(1),
          "text-anchor": chosen[2],
          fill: color,
          "font-size": 16,
          "font-weight": 800,
        }, textStr);
        pointsG.appendChild(labelEl);
      }
      pointEls.push({ dot, labelEl });
    });

    if (guideEls.length > 0) svg.appendChild(guideG);
    if (pointEls.length > 0) svg.appendChild(pointsG);
    wrap.appendChild(svg);
    host.appendChild(wrap);

    return { root: wrap, svg, curves: curveEls, pointEls, guideEls, toPx };
  }

  function comparePQ(containerEl, opts = {}) {
    const host = resolveTargetEl(containerEl, "comparePQ");
    if (!host) return null;

    const wrap = el("div", { class: "ly-compare-pq" });

    function makeSide(cls, title, tex, sub) {
      const card = el("div", { class: `ly-pq-card ${cls}` });
      const titleEl = el("span", { class: "ly-badge" }, title);
      const mathEl = el("div", { class: "ly-pq-math ly-fit" });
      renderMath(mathEl, tex || "", { display: true });
      card.append(titleEl, mathEl);
      let subEl = null;
      if (sub !== undefined && sub !== null && String(sub).trim() !== "") {
        subEl = el("div", { class: "ly-pq-sub ly-body ly-fit" }, String(sub));
        card.appendChild(subEl);
      }
      return { card, titleEl, mathEl, subEl };
    }

    const pSide = makeSide("is-p", opts.pTitle || "Kuantitas P", opts.pTex, opts.pSub);
    const relSlot = el("div", { class: "ly-pq-rel" });
    const relBadge = el("div", { class: "ly-pq-rel-badge" }, opts.relation || "?");
    relSlot.appendChild(relBadge);
    const qSide = makeSide("is-q", opts.qTitle || "Kuantitas Q", opts.qTex, opts.qSub);

    wrap.append(pSide.card, relSlot, qSide.card);
    host.appendChild(wrap);

    function setRelation(sym, tl = null, at = null, tone = "accent") {
      const tCls = toneClass(tone);
      const apply = () => {
        relBadge.textContent = String(sym ?? "?");
        relBadge.className = `ly-pq-rel-badge ${tCls}`.trim();
      };
      if (tl && at !== null && at !== undefined) {
        const tAt = normTime(at, "comparePQ.setRelation");
        if (tAt !== null) {
          tl.call(apply, null, tAt);
          tl.fromTo(
            relBadge,
            { scale: 0.78 },
            { scale: 1, duration: 0.25, ease: "back.out(1.7)", overwrite: "auto" },
            tAt
          );
          return;
        }
      }
      apply();
    }

    return {
      root: wrap,
      pCard: pSide.card,
      pMath: pSide.mathEl,
      pSub: pSide.subEl,
      relSlot,
      relBadge,
      qCard: qSide.card,
      qMath: qSide.mathEl,
      qSub: qSide.subEl,
      setRelation,
    };
  }

  function dsCard(containerEl, opts = {}) {
    const host = resolveTargetEl(containerEl, "dsCard");
    if (!host) return null;

    const wrap = el("div", { class: "ly-ds-card" });

    const stemEl = el("div", { class: "ly-ds-stem" });
    const stemBadge = el("span", { class: "ly-badge" }, opts.stemLabel || "PREMIS");
    const stemBody = el("div", { class: "ly-ds-stem-body ly-fit" });
    renderMath(stemBody, opts.stemTex || "", { display: false });
    stemEl.append(stemBadge, stemBody);
    wrap.appendChild(stemEl);

    const stmts = el("div", { class: "ly-ds-statements" });
    function makeStmt(cls, numLabel, tex, statusText) {
      const row = el("div", { class: `ly-ds-row ${cls}` });
      const numEl = el("span", { class: "ly-num-badge" }, numLabel);
      const bodyEl = el("div", { class: "ly-ds-tex ly-fit" });
      renderMath(bodyEl, tex || "", { display: false });
      const statusBadge = el("span", { class: "ly-badge is-neutral ly-ds-status" }, statusText || "Uji...");
      row.append(numEl, bodyEl, statusBadge);
      stmts.appendChild(row);
      return { row, numEl, bodyEl, statusBadge };
    }

    const s1 = makeStmt("is-s1", opts.s1Label || "(1)", opts.s1Tex, opts.s1Status);
    const s2 = makeStmt("is-s2", opts.s2Label || "(2)", opts.s2Tex, opts.s2Status);
    wrap.appendChild(stmts);
    host.appendChild(wrap);

    function setStatus(which, text, tone = "neutral", tl = null, at = null) {
      const target = String(which) === "2" ? s2 : s1;
      const tCls = toneClass(tone);
      const apply = () => {
        target.statusBadge.textContent = String(text ?? "");
        target.statusBadge.className = `ly-badge ly-ds-status ${tCls}`.trim();
        target.row.classList.remove("is-correct", "is-danger");
        if (tCls === "is-correct" || tCls === "is-danger") {
          target.row.classList.add(tCls);
        }
      };
      if (tl && at !== null && at !== undefined) {
        const tAt = normTime(at, "dsCard.setStatus");
        if (tAt !== null) {
          tl.call(apply, null, tAt);
          return;
        }
      }
      apply();
    }

    return {
      root: wrap,
      stemEl,
      stemBody,
      s1Row: s1.row,
      s1Body: s1.bodyEl,
      s1Badge: s1.statusBadge,
      s2Row: s2.row,
      s2Body: s2.bodyEl,
      s2Badge: s2.statusBadge,
      setStatus,
    };
  }

  /**
   * 7. Flat Math Whiteboard Primitives V2 (T03-T06)
   */
  let _lyAudioCtx = null;
  let _lyLastSfxMs = 0;

  function playMicroSfx(type) {
    try {
      const nowMs = performance.now();
      if (nowMs - _lyLastSfxMs < 48) return;
      _lyLastSfxMs = nowMs;
      const AC = window.AudioContext || window.webkitAudioContext;
      if (!AC) return;
      if (!_lyAudioCtx) _lyAudioCtx = new AC();
      if (_lyAudioCtx.state === "suspended") {
        _lyAudioCtx.resume().catch(() => {});
        return;
      }
      if (_lyAudioCtx.state !== "running") return;
      const t = _lyAudioCtx.currentTime;
      const osc = _lyAudioCtx.createOscillator();
      const gain = _lyAudioCtx.createGain();
      if (type === "swipe") {
        osc.type = "sine";
        osc.frequency.setValueAtTime(380, t);
        osc.frequency.exponentialRampToValueAtTime(620, t + 0.09);
        gain.gain.setValueAtTime(0.001, t);
        gain.gain.linearRampToValueAtTime(0.028, t + 0.015);
        gain.gain.exponentialRampToValueAtTime(0.001, t + 0.1);
        osc.connect(gain).connect(_lyAudioCtx.destination);
        osc.start(t);
        osc.stop(t + 0.11);
      } else if (type === "pulse" || type === "mark") {
        osc.type = "sine";
        osc.frequency.setValueAtTime(type === "mark" ? 560 : 660, t);
        gain.gain.setValueAtTime(0.001, t);
        gain.gain.linearRampToValueAtTime(0.025, t + 0.012);
        gain.gain.exponentialRampToValueAtTime(0.001, t + 0.075);
        osc.connect(gain).connect(_lyAudioCtx.destination);
        osc.start(t);
        osc.stop(t + 0.08);
      } else {
        osc.type = "triangle";
        osc.frequency.setValueAtTime(740, t);
        gain.gain.setValueAtTime(0.001, t);
        gain.gain.linearRampToValueAtTime(0.018, t + 0.008);
        gain.gain.exponentialRampToValueAtTime(0.001, t + 0.045);
        osc.connect(gain).connect(_lyAudioCtx.destination);
        osc.start(t);
        osc.stop(t + 0.05);
      }
    } catch {
      // Fail-safe silent when AudioContext is locked
    }
  }

  function getStageScale(stageEl) {
    if (!stageEl || !stageEl.offsetWidth) return 1;
    const rect = stageEl.getBoundingClientRect();
    const s = rect.width / stageEl.offsetWidth;
    return Number.isFinite(s) && s > 0.05 ? s : 1;
  }

  function tokenizeKatex(targetEl) {
    const node = resolveTargetEl(targetEl, "tokenizeKatex");
    if (!node) return [];
    if (Array.isArray(node._lyChunks) && node._lyChunks.length > 0) {
      return node._lyChunks;
    }

    const chunks = [];
    function walk(elNode) {
      if (!elNode) return;
      if (elNode.nodeType === Node.TEXT_NODE) {
        const text = elNode.nodeValue || "";
        if (!text.trim()) return;
        const frag = document.createDocumentFragment();
        const parts = text.split(/(\s+)/);
        parts.forEach((p) => {
          if (!p) return;
          if (/^\s+$/.test(p)) {
            frag.appendChild(document.createTextNode(p));
          } else {
            const sp = el("span", { class: "ly-math-tok" }, p);
            frag.appendChild(sp);
            chunks.push(sp);
          }
        });
        elNode.parentNode.replaceChild(frag, elNode);
        return;
      }
      if (elNode.nodeType !== Node.ELEMENT_NODE) return;

      if (elNode.classList.contains("katex")) {
        const bases = elNode.querySelectorAll(".katex-html > .base");
        if (bases.length > 0) {
          bases.forEach((base) => {
            Array.from(base.children).forEach((child) => {
              if (child.classList && child.classList.contains("mspace") && !child.textContent.trim()) {
                return;
              }
              child.classList.add("ly-math-tok");
              chunks.push(child);
            });
          });
          return;
        }
      }

      if (elNode.classList.contains("ly-math-tok")) {
        chunks.push(elNode);
        return;
      }

      const children = Array.from(elNode.childNodes);
      children.forEach((ch) => walk(ch));
    }

    walk(node);
    node._lyChunks = chunks;
    return chunks;
  }

  function writeMathLine(tl, rowOrRef, opts = {}) {
    if (!tl) return [];
    const isRef = rowOrRef && typeof rowOrRef === "object" && rowOrRef.root;
    const rowEl = isRef ? rowOrRef.root : resolveTargetEl(rowOrRef, "writeMathLine");
    if (!rowEl) return [];

    const exprEl = isRef && rowOrRef.exprEl ? rowOrRef.exprEl : rowEl.querySelector(".ly-math-line-expr") || rowEl;
    const noteEl = isRef && rowOrRef.noteEl ? rowOrRef.noteEl : rowEl.querySelector(".ly-math-line-note");
    const kind = (isRef && rowOrRef.kind) || rowEl.dataset.mathKind || "work";

    const chunks = [...tokenizeKatex(exprEl)];
    if (noteEl) {
      chunks.push(...tokenizeKatex(noteEl));
    }

    const start = normTime(opts.start ?? opts.at ?? 0, "writeMathLine") ?? 0;
    const dur = normDur(opts.duration ?? (opts.end !== undefined ? opts.end - start : null), 0.75);
    const end = opts.end !== undefined ? Math.max(start + 0.15, normTime(opts.end, "writeMathLine") ?? start + dur) : start + dur;
    const wantSfx = opts.sfx !== false;

    if (chunks.length > 0) {
      gsap.set(chunks, { opacity: 0, y: 4 });
      tl.set(chunks, { opacity: 0, y: 4 }, 0);
    }

    // Reveal row wrapper cleanly at start (layout was already preserved via visibility:hidden)
    if (kind === "result1" || kind === "final") {
      gsap.set(rowEl, { autoAlpha: 0, scaleX: 0 });
      tl.set(rowEl, { autoAlpha: 0, scaleX: 0 }, 0);
      tl.to(
        rowEl,
        {
          autoAlpha: 1,
          scaleX: 1,
          duration: 0.28,
          ease: "power2.out",
          overwrite: "auto",
          onStart: () => {
            if (wantSfx) playMicroSfx("swipe");
          },
        },
        start
      );
    } else {
      tl.to(
        rowEl,
        {
          autoAlpha: 1,
          duration: 0.12,
          ease: "power2.out",
          overwrite: "auto",
          onStart: () => {
            if (wantSfx) playMicroSfx("write");
          },
        },
        start
      );
    }

    const wordTimes = Array.isArray(opts.wordTimes) && opts.wordTimes.length > 0 ? opts.wordTimes : null;
    const span = Math.max(0.15, end - start);

    chunks.forEach((tok, idx) => {
      let tTok = start + (span * idx) / Math.max(1, chunks.length);
      if (wordTimes) {
        const wtIdx = Math.min(wordTimes.length - 1, Math.floor((idx * wordTimes.length) / chunks.length));
        const wt = Number(wordTimes[wtIdx]);
        if (Number.isFinite(wt)) tTok = Math.max(start, wt);
      }

      tl.to(
        tok,
        {
          opacity: 1,
          y: 0,
          duration: 0.14,
          ease: "power2.out",
          overwrite: "auto",
        },
        tTok
      );
    });

    return chunks;
  }

  function focusMathLine(tl, rowOrRef, opts = {}) {
    if (!tl) return null;
    const isRef = rowOrRef && typeof rowOrRef === "object" && rowOrRef.root;
    const rowEl = isRef ? rowOrRef.root : resolveTargetEl(rowOrRef, "focusMathLine");
    if (!rowEl) return null;
    const kind = (isRef && rowOrRef.kind) || rowEl.dataset.mathKind || "work";
    const start = normTime(opts.start ?? opts.at ?? 0, "focusMathLine");
    const end = normTime(opts.end ?? (start !== null ? start + 1.4 : null), "focusMathLine");
    if (start === null || end === null) return null;

    const restOpacity = kind === "known" ? 0.92 : kind === "result1" ? 0.94 : kind === "final" ? 1 : 0.62;

    tl.call(() => rowEl.classList.add("is-focused"), null, start);
    tl.to(rowEl, { opacity: 1, scale: 1.015, duration: 0.18, ease: "power2.out", overwrite: "auto" }, start);
    tl.call(() => rowEl.classList.remove("is-focused"), null, end);
    tl.to(rowEl, { opacity: restOpacity, scale: 1, duration: 0.22, ease: "power2.inOut", overwrite: "auto" }, end);
    return rowEl;
  }

  function dualLinkPulse(tl, time, sourceEl, targetEl, opts = {}) {
    if (!tl) return null;
    const src = sourceEl && sourceEl.root ? sourceEl.exprEl || sourceEl.root : resolveTargetEl(sourceEl, "dualLinkPulse.source");
    const tgt = targetEl && targetEl.root ? targetEl.exprEl || targetEl.root : resolveTargetEl(targetEl, "dualLinkPulse.target");
    const tAt = normTime(time, "dualLinkPulse");
    if (tAt === null || (!src && !tgt)) return null;
    const dur = Math.max(0.45, normDur(opts.duration, 1.0));
    const tEnd = tAt + dur;

    [src, tgt].forEach((elItem) => {
      if (!elItem) return;
      tl.call(
        () => {
          elItem.classList.add("is-hl-dual");
          playMicroSfx("pulse");
        },
        null,
        tAt
      );
      tl.to(elItem, { scale: 1.04, duration: 0.18, ease: "power2.out", overwrite: "auto" }, tAt);
      tl.call(() => elItem.classList.remove("is-hl-dual"), null, tEnd);
      tl.to(elItem, { scale: 1, duration: 0.2, ease: "power2.inOut", overwrite: "auto" }, tEnd);
    });

    return { src, tgt };
  }

  function formulaTint(parentEl, texOrHtml, opts = {}) {
    const host = resolveTargetEl(parentEl, "formulaTint");
    if (!host) return null;
    const tCls = toneClass(opts.tone);
    const box = el("div", { class: `ly-math-formula-tint ${tCls} ly-fit`.trim() });
    renderRichMath(box, String(texOrHtml ?? "").trim(), { display: false });
    host.appendChild(box);
    const tl = opts.tl || host._lyTl || (host.closest && host.closest(".ly-stage")?._lyTl);
    if (tl && opts.at !== undefined) {
      const tAt = normTime(opts.at, "formulaTint");
      if (tAt !== null) {
        gsap.set(box, { scaleX: 0, autoAlpha: 0 });
        tl.set(box, { scaleX: 0, autoAlpha: 0 }, 0);
        tl.to(
          box,
          {
            scaleX: 1,
            autoAlpha: 1,
            duration: normDur(opts.duration, 0.32),
            ease: "power2.out",
            onStart: () => playMicroSfx("swipe"),
          },
          tAt
        );
      }
    }
    return box;
  }

  function mathBoard(containerEl, opts = {}) {
    const host = resolveTargetEl(containerEl, "mathBoard");
    if (!host) return null;
    if (host.classList && host.classList.contains("ly-stage")) {
      host.classList.add("ly-math-board");
    }

    let headEl = null;
    let titleWrite = null;
    let badgeEl = null;
    if (opts.title !== undefined || opts.badge) {
      const headRefs = buildStageHead(host, {
        title: opts.title || "",
        badge: opts.badge,
        badgeTone: opts.badgeTone,
      });
      headEl = headRefs.headEl;
      titleWrite = headRefs.titleWrite;
      badgeEl = headRefs.badgeEl;
      if (titleWrite && hasRichOrMathSyntax(opts.title)) {
        renderRichMath(titleWrite, opts.title, { display: false });
      }
    }

    const mode = opts.mode || (opts.split === false ? "single" : "split");
    const useSplit = mode !== "single";
    let workspace = null;
    let leftEl = null;
    let rightEl = null;
    let bodyEl = null;
    let leftHeadingEl = null;
    let rightHeadingEl = null;

    if (useSplit) {
      workspace = el("div", { class: "ly-math-board-split" });
      leftEl = el("div", { class: "ly-math-col-left" });
      const divider = el("div", { class: "ly-math-divider", "aria-hidden": "true" });
      rightEl = el("div", { class: "ly-math-col-right" });

      if (opts.leftHeading) {
        leftHeadingEl = el("div", { class: "ly-math-col-heading ly-fit" });
        setRichOrPlain(leftHeadingEl, opts.leftHeading);
        leftEl.appendChild(leftHeadingEl);
      }
      if (opts.rightHeading) {
        rightHeadingEl = el("div", { class: "ly-math-col-heading ly-fit" });
        setRichOrPlain(rightHeadingEl, opts.rightHeading);
        rightEl.appendChild(rightHeadingEl);
      }
      workspace.append(leftEl, divider, rightEl);
      host.appendChild(workspace);

      const tl = opts.tl || host._lyTl;
      if (tl && opts.rightRevealAt !== undefined && opts.rightRevealAt !== null) {
        const tRev = normTime(opts.rightRevealAt, "mathBoard.rightRevealAt");
        if (tRev !== null) {
          gsap.set(rightEl, { autoAlpha: 0 });
          tl.set(rightEl, { autoAlpha: 0 }, 0);
          tl.to(rightEl, { autoAlpha: 1, duration: 0.28, ease: "power2.out" }, tRev);
        }
      }
    } else {
      bodyEl = el("div", { class: "ly-math-board-single" });
      workspace = bodyEl;
      leftEl = bodyEl;
      host.appendChild(bodyEl);
    }

    return {
      root: host,
      headEl,
      titleWrite,
      badgeEl,
      workspace,
      leftEl,
      rightEl,
      bodyEl,
      leftHeadingEl,
      rightHeadingEl,
    };
  }

  function mathLines(containerEl, opts = {}) {
    const host = resolveTargetEl(containerEl, "mathLines");
    if (!host) return null;

    const wrap = el("div", { class: "ly-math-lines" });

    let problemEl = null;
    let problemLabelEl = null;
    let problemBodyEl = null;
    if (opts.problemLabel || opts.problemHtml || opts.problemTex) {
      problemEl = el("div", { class: "ly-math-problem" });
      if (opts.problemLabel) {
        problemLabelEl = el("span", { class: "ly-math-problem-label" });
        setRichOrPlain(problemLabelEl, opts.problemLabel);
        problemEl.appendChild(problemLabelEl);
      }
      problemBodyEl = el("div", { class: "ly-math-problem-body ly-fit" });
      const rawProb = opts.problemTex ?? opts.problemHtml ?? "";
      renderRichMath(problemBodyEl, rawProb, { display: false });
      problemEl.appendChild(problemBodyEl);
      wrap.appendChild(problemEl);
    }

    let answerLabelEl = null;
    const ansText = opts.answerLabel !== undefined ? opts.answerLabel : "Jawab:";
    if (ansText) {
      answerLabelEl = el("div", { class: "ly-math-answer-label" });
      setRichOrPlain(answerLabelEl, ansText);
      wrap.appendChild(answerLabelEl);
    }

    const linesWrap = el("div", { class: "ly-math-lines-list" });
    wrap.appendChild(linesWrap);
    host.appendChild(wrap);

    const overflowHost = opts.overflowColumnEl
      ? resolveTargetEl(opts.overflowColumnEl, "mathLines.overflowColumnEl")
      : null;
    let overflowList = null;
    if (overflowHost) {
      overflowList = el("div", { class: "ly-math-lines-list" });
      overflowHost.appendChild(overflowList);
    }

    const items = Array.isArray(opts.lines) ? opts.lines : [];
    const seenKinds = new Set();
    const lineRefs = items.map((item, idx) => {
      const cfg = typeof item === "string" ? { tex: item } : item || {};
      const kind = cfg.kind || "work";
      const tCls = toneClass(cfg.tone);
      const contCls = kind === "cont" ? "ly-math-cont" : "";
      const row = el("div", {
        class: `ly-math-line is-kind-${kind} ${contCls} ${tCls}`.trim(),
        "data-math-kind": kind,
      });

      const showZoneTag =
        cfg.label ||
        ((kind === "known" || kind === "result1" || kind === "final") && !seenKinds.has(kind));
      if (showZoneTag) {
        seenKinds.add(kind);
        const defaultTag =
          kind === "known" ? "DIKETAHUI" : kind === "result1" ? "HASIL 1" : kind === "final" ? "HASIL AKHIR" : "";
        const tagText = cfg.label || defaultTag;
        if (tagText) {
          const tagEl = el("div", { class: "ly-math-zone-tag" }, tagText);
          row.appendChild(tagEl);
        }
      }

      const exprEl = el("div", { class: "ly-math-line-expr ly-fit" });
      const rawExpr =
        cfg.tex !== undefined && cfg.tex !== null
          ? cfg.tex
          : cfg.latex !== undefined && cfg.latex !== null
          ? cfg.latex
          : cfg.html ?? "";
      renderRichMath(exprEl, rawExpr, { display: false });
      if (exprEl.querySelector(".mfrac")) {
        row.classList.add("has-frac");
      }
      row.appendChild(exprEl);

      let noteEl = null;
      if (cfg.note !== undefined && cfg.note !== null && String(cfg.note).trim() !== "") {
        noteEl = el("span", { class: "ly-math-line-note ly-fit" });
        setRichOrPlain(noteEl, String(cfg.note));
        if (cfg.noteBelow || String(rawExpr).length > 38) {
          row.classList.add("is-note-below");
        }
        row.appendChild(noteEl);
      }

      if (overflowList && idx >= 5) {
        overflowList.appendChild(row);
      } else {
        linesWrap.appendChild(row);
      }

      if (window.gsap) {
        gsap.set(row, { autoAlpha: 0 });
      } else {
        row.style.opacity = "0";
        row.style.visibility = "hidden";
      }

      return { root: row, exprEl, noteEl, idx, kind };
    });

    function dimEarlyLines(upToIdx, tl = null, at = null, opacity = 0.62) {
      const tAt = tl && at !== null && at !== undefined ? normTime(at, "mathLines.dimEarlyLines") : null;
      lineRefs.forEach((lr, idx) => {
        if (idx > upToIdx) return;
        // Persistent visual anchor: known & result1 & final never dim below 0.90/0.92
        const safeOp =
          lr.kind === "known"
            ? Math.max(0.9, opacity)
            : lr.kind === "result1"
            ? Math.max(0.92, opacity)
            : lr.kind === "final"
            ? 1
            : Math.max(0.58, opacity);
        if (tl && tAt !== null) {
          tl.to(lr.root, { opacity: safeOp, duration: 0.25, ease: "power2.out", overwrite: "auto" }, tAt);
        } else {
          lr.root.style.opacity = String(safeOp);
        }
      });
    }

    return {
      root: wrap,
      problemEl,
      problemLabelEl,
      problemBodyEl,
      answerLabelEl,
      linesWrap,
      overflowList,
      lines: lineRefs,
      dimEarlyLines,
    };
  }

  function penMark(tl, time, targetEl, opts = {}) {
    const rawNode = targetEl && targetEl.exprEl ? targetEl.exprEl : resolveTargetEl(targetEl, "penMark");
    if (!rawNode) return null;

    const type = opts.type || "circle";
    const strokeVar = toneStrokeVar(opts.tone || "accent");
    const stageEl = rawNode.closest ? rawNode.closest(".ly-stage") : null;
    const svgHost = stageEl || rawNode;
    if (!stageEl && window.getComputedStyle(rawNode).position === "static") {
      rawNode.style.position = "relative";
    }

    const svg = svgNode("svg", {
      class: `ly-pen-mark ly-pen-${type}`,
      "aria-hidden": "true",
    });
    const path = svgNode("path", {
      d: "M 0,0",
      fill: "none",
      stroke: strokeVar,
      "stroke-width": type === "strike" ? "3" : "2.6",
      "stroke-linecap": "round",
      "stroke-linejoin": "round",
      pathLength: "100",
      "stroke-dasharray": "100",
      "stroke-dashoffset": "100",
    });
    svg.appendChild(path);
    svgHost.appendChild(svg);

    function computePath() {
      const measureEl =
        type === "underline"
          ? rawNode.querySelector(".katex") || rawNode.querySelector(".ly-math-line-expr") || rawNode
          : rawNode.querySelector(".katex") || rawNode;
      const hRect = svgHost.getBoundingClientRect();
      const tRect = measureEl.getBoundingClientRect();
      if (hRect.width <= 0 || tRect.width <= 0) return;

      const s = getStageScale(svgHost);
      const x1 = (tRect.left - hRect.left) / s;
      const y1 = (tRect.top - hRect.top) / s;
      const w = tRect.width / s;
      const h = tRect.height / s;
      const hasFrac = Boolean(measureEl.querySelector && measureEl.querySelector(".mfrac"));

      let d = "";
      if (type === "underline") {
        const y = y1 + h + (hasFrac ? 8 : 6);
        const mx = x1 + w * 0.5;
        d = `M ${(x1 - 2).toFixed(1)},${y.toFixed(1)} Q ${mx.toFixed(1)},${(y - 3).toFixed(1)} ${(x1 + w + 2).toFixed(1)},${y.toFixed(1)}`;
      } else if (type === "strike") {
        const cy = y1 + h * 0.52;
        d = `M ${(x1 - 4).toFixed(1)},${(cy + 3).toFixed(1)} L ${(x1 + w + 4).toFixed(1)},${(cy - 3).toFixed(1)}`;
      } else {
        const padX = 12;
        const padY = Math.max(10, h * 0.28);
        const lx = x1 - padX;
        const rx = x1 + w + padX;
        const ty = y1 - padY;
        const by = y1 + h + padY;
        const mx = (lx + rx) * 0.5;
        const my = (ty + by) * 0.5;
        d =
          `M ${mx.toFixed(1)},${ty.toFixed(1)} ` +
          `C ${rx.toFixed(1)},${ty.toFixed(1)} ${rx.toFixed(1)},${my.toFixed(1)} ${rx.toFixed(1)},${my.toFixed(1)} ` +
          `C ${rx.toFixed(1)},${by.toFixed(1)} ${lx.toFixed(1)},${by.toFixed(1)} ${lx.toFixed(1)},${my.toFixed(1)} ` +
          `C ${lx.toFixed(1)},${ty.toFixed(1)} ${(mx + 4).toFixed(1)},${ty.toFixed(1)} ${mx.toFixed(1)},${ty.toFixed(1)}`;
      }
      path.setAttribute("d", d);
    }

    const scheduleMeasure = () => {
      const run = () => requestAnimationFrame(() => requestAnimationFrame(computePath));
      if (document.fonts && document.fonts.ready) {
        document.fonts.ready.then(run).catch(run);
      } else {
        run();
      }
    };
    scheduleMeasure();

    const tAt = tl ? normTime(time, "penMark") : null;
    if (tl && tAt !== null) {
      gsap.set(path, { strokeDashoffset: 100, autoAlpha: 0 });
      tl.set(path, { strokeDashoffset: 100, autoAlpha: 0 }, 0);
      tl.to(
        path,
        {
          strokeDashoffset: 0,
          autoAlpha: 1,
          duration: normDur(opts.duration, 0.44),
          ease: "power2.out",
          onStart: () => {
            computePath();
            playMicroSfx("mark");
          },
        },
        tAt
      );
    } else {
      path.setAttribute("stroke-dashoffset", "0");
    }

    return svg;
  }

  function mathQuizBoard(containerEl, opts = {}) {
    const host = resolveTargetEl(containerEl, "mathQuizBoard");
    if (!host) return null;
    if (host.classList && host.classList.contains("ly-stage")) {
      host.classList.add("ly-math-quiz-board");
    }

    const leftEl = el("div", { class: "ly-math-quiz-left" });
    let badgeEl = null;
    if (opts.badge) {
      const head = el("div", { class: "ly-math-quiz-head" });
      badgeEl = el("span", { class: `ly-badge ${toneClass(opts.badgeTone)}`.trim() }, opts.badge);
      head.appendChild(badgeEl);
      leftEl.appendChild(head);
    }

    let problemEl = null;
    if (opts.problemTex || opts.problemHtml) {
      problemEl = el("div", { class: "ly-math-quiz-problem ly-fit" });
      renderRichMath(problemEl, opts.problemTex ?? opts.problemHtml ?? "", { display: false });
      leftEl.appendChild(problemEl);
    }

    const linesRef = mathLines(leftEl, {
      answerLabel: opts.answerLabel !== undefined ? opts.answerLabel : "Jawab:",
      lines: Array.isArray(opts.lines) ? opts.lines : [],
    });

    const rightEl = el("div", { class: "ly-math-quiz-right" });
    host.append(leftEl, rightEl);

    return {
      root: host,
      leftEl,
      rightEl,
      badgeEl,
      problemEl,
      answerLabelEl: linesRef ? linesRef.answerLabelEl : null,
      linesWrap: linesRef ? linesRef.linesWrap : null,
      lines: linesRef ? linesRef.lines : [],
      dimEarlyLines: linesRef ? linesRef.dimEarlyLines : () => {},
    };
  }

  function mathAnchorBoard(containerEl, opts = {}) {
    const host = resolveTargetEl(containerEl, "mathAnchorBoard");
    if (!host) return null;
    if (host.classList && host.classList.contains("ly-stage")) {
      host.classList.add("ly-math-anchor-board");
    }

    const { headEl, titleWrite, badgeEl } = buildStageHead(host, {
      title: opts.title || "Jangkar Memori",
      badge: opts.badge,
      badgeTone: opts.badgeTone,
    });
    if (titleWrite && hasRichOrMathSyntax(opts.title)) {
      renderRichMath(titleWrite, opts.title, { display: false });
    }

    const listEl = el("div", { class: "ly-math-anchor-list" });
    const rows = (Array.isArray(opts.items) ? opts.items : []).map((item, idx) => {
      const cfg = typeof item === "string" ? { tex: item } : item || {};
      const row = el("div", { class: `ly-math-anchor-row ${toneClass(cfg.tone)}`.trim() });
      let labelEl = null;
      if (cfg.label) {
        labelEl = el("div", { class: "ly-math-anchor-label" });
        setRichOrPlain(labelEl, cfg.label);
        row.appendChild(labelEl);
      }
      const exprEl = el("div", { class: "ly-math-anchor-expr ly-fit" });
      renderRichMath(exprEl, cfg.tex ?? cfg.html ?? "", { display: false });
      row.appendChild(exprEl);
      listEl.appendChild(row);
      return { root: row, labelEl, exprEl, idx };
    });

    host.appendChild(listEl);
    return {
      root: host,
      headEl,
      titleWrite,
      badgeEl,
      listEl,
      rows,
    };
  }

  function mathAnchorBar(stageEl, items = []) {
    const host = resolveTargetEl(stageEl, "mathAnchorBar");
    if (!host) return null;
    const list = Array.isArray(items) ? items : Array.isArray(items?.items) ? items.items : [];
    const bar = el("div", { class: "ly-math-anchor-bar" });
    const itemRefs = list.map((it, idx) => {
      const cfg = typeof it === "string" ? { tex: it } : it || {};
      const itemEl = el("div", { class: `ly-math-anchor-bar-item ${toneClass(cfg.tone)}`.trim() });
      if (cfg.label) {
        const lbl = el("span", { class: "ly-math-anchor-bar-label" });
        setRichOrPlain(lbl, cfg.label);
        itemEl.appendChild(lbl);
      }
      const exprEl = el("span", { class: "ly-math-anchor-bar-expr ly-fit" });
      renderRichMath(exprEl, cfg.tex ?? cfg.html ?? "", { display: false });
      itemEl.appendChild(exprEl);
      bar.appendChild(itemEl);
      return { root: itemEl, exprEl, idx };
    });

    const workspace = host.querySelector(":scope > .ly-math-board-split, :scope > .ly-math-board-single");
    if (workspace) {
      host.insertBefore(bar, workspace);
    } else {
      host.appendChild(bar);
    }

    return { root: bar, items: itemRefs };
  }

  function renderMathBoardDeck(tl, root, sync, deckConfig) {
    const hostRoot = resolveTargetEl(root, "renderMathBoardDeck");
    if (!tl || !hostRoot) return { boards: [] };

    const boardsCfg = Array.isArray(deckConfig)
      ? deckConfig
      : Array.isArray(deckConfig?.boards)
      ? deckConfig.boards
      : [];

    const resolveTs = (val, fallback = 0) => {
      if (typeof val === "number" && Number.isFinite(val)) return val;
      if (typeof val === "function") {
        const out = Number(val(sync));
        if (Number.isFinite(out)) return out;
      }
      return fallback;
    };

    const rendered = boardsCfg.map((b, bIdx) => {
      const start = resolveTs(b.start, 0);
      const end = resolveTs(b.end, start + 5);
      const stageEl = createStage(hostRoot, tl, {
        id: b.id || `st-math-${bIdx + 1}`,
        archetype: "math-board",
        start,
        end,
      });

      if (Array.isArray(b.anchorItems) && b.anchorItems.length > 0) {
        mathAnchorBar(stageEl, b.anchorItems);
      }

      const leftRows = Array.isArray(b.left) ? b.left : Array.isArray(b.lines) ? b.lines : [];
      const rightRows = Array.isArray(b.right) ? b.right : [];
      const mode = b.mode || (rightRows.length > 0 ? "split" : "single");

      let rightRevealAt = b.rightRevealAt !== undefined ? resolveTs(b.rightRevealAt, null) : null;
      if (mode === "split" && rightRevealAt === null && rightRows.length > 0) {
        const lastLeft = leftRows[leftRows.length - 1];
        const leftFinish = lastLeft
          ? resolveTs(lastLeft.end, resolveTs(lastLeft.start, start + 0.5) + 0.8)
          : start + 0.5;
        const firstRightStart = resolveTs(rightRows[0].start, leftFinish + 0.1);
        rightRevealAt = Math.max(leftFinish - 0.15, firstRightStart - 0.15);
      }

      const boardRef = mathBoard(stageEl, {
        tl,
        title: b.title,
        badge: b.badge,
        badgeTone: b.badgeTone,
        mode,
        leftHeading: b.leftHeading,
        rightHeading: b.rightHeading,
        rightRevealAt,
      });

      const leftLinesRef = mathLines(boardRef.leftEl || boardRef.bodyEl, {
        problemLabel: b.problemLabel,
        problemTex: b.problemTex,
        answerLabel: b.answerLabel !== undefined ? b.answerLabel : "Jawab:",
        lines: leftRows,
      });

      const rightLinesRef =
        mode === "split" && boardRef.rightEl && rightRows.length > 0
          ? mathLines(boardRef.rightEl, {
              answerLabel: b.rightAnswerLabel !== undefined ? b.rightAnswerLabel : "",
              lines: rightRows,
            })
          : null;

      fitAll(stageEl);

      if (boardRef.titleWrite && window.WK && typeof window.WK.writeText === "function") {
        window.WK.writeText(tl, boardRef.titleWrite, Math.max(0, start + 0.05), { duration: 0.45 });
      }

      const animateRows = (rowsCfg, linesRef, minStart) => {
        if (!linesRef || !Array.isArray(linesRef.lines)) return;
        rowsCfg.forEach((rowCfg, rIdx) => {
          const lineRef = linesRef.lines[rIdx];
          if (!lineRef) return;
          const rStart = Math.max(minStart, resolveTs(rowCfg.start, minStart + rIdx * 0.8));
          const rEnd = Math.max(rStart + 0.2, resolveTs(rowCfg.end, rStart + 0.9));

          writeMathLine(tl, lineRef, {
            start: rStart,
            end: rEnd,
            wordTimes: rowCfg.wordTimes,
            sfx: rowCfg.sfx,
          });

          if (rowCfg.focus && typeof rowCfg.focus === "object") {
            focusMathLine(tl, lineRef, {
              start: resolveTs(rowCfg.focus.start, rEnd + 0.1),
              end: resolveTs(rowCfg.focus.end, rEnd + 1.2),
            });
          }

          if (rowCfg.penMark) {
            const pm =
              typeof rowCfg.penMark === "string"
                ? { type: rowCfg.penMark }
                : rowCfg.penMark === true
                ? { type: "underline" }
                : rowCfg.penMark;
            const pmTime = resolveTs(pm.at ?? pm.time, rEnd - 0.1);
            penMark(tl, pmTime, lineRef.exprEl, {
              type: pm.type || "underline",
              tone: pm.tone || rowCfg.tone || "accent",
              duration: pm.duration,
            });
          }

          if (Array.isArray(rowCfg.highlightTokens)) {
            rowCfg.highlightTokens.forEach((hl) => {
              if (!hl || typeof hl !== "object") return;
              const target = hl.selector ? lineRef.exprEl.querySelector(hl.selector) || lineRef.exprEl : lineRef.exprEl;
              const hlStart = resolveTs(hl.start ?? hl.at, rStart);
              const hlEnd = hl.end !== undefined ? resolveTs(hl.end, hlStart + 0.9) : hlStart + (hl.duration || 0.9);
              highlightToken(tl, target, {
                start: hlStart,
                end: hlEnd,
                style: hl.style || "marker",
                tone: hl.tone || "accent",
                sfx: hl.sfx,
              });
            });
          }
        });
      };

      animateRows(leftRows, leftLinesRef, start);
      if (rightLinesRef) {
        animateRows(rightRows, rightLinesRef, rightRevealAt ?? start);
      }

      if (deckConfig && typeof deckConfig.onBoard === "function") {
        deckConfig.onBoard({ stageEl, boardRef, leftLinesRef, rightLinesRef }, b, bIdx);
      }

      return { stageEl, boardRef, leftLinesRef, rightLinesRef };
    });

    return { boards: rendered };
  }

  window.SkolAceLayoutKit = {
    createStage,
    focalCenter,
    radialMap,
    pipeline3,
    workbenchEditorial,
    contrastStack,
    contrastDuel,
    quizArena,
    buildEndCard,
    renderTokens,
    buildSentence,
    revealItem,
    highlightToken,
    swapWord,
    spotlightSvgPart,
    pointAt,
    focusItem,
    resetFocus,
    fitAll,
    renderMath,
    renderRichMath,
    tokenizeKatex,
    writeMathLine,
    focusMathLine,
    dualLinkPulse,
    mathStepper,
    coordPlot,
    comparePQ,
    dsCard,
    formulaTint,
    mathBoard,
    mathLines,
    penMark,
    mathQuizBoard,
    mathAnchorBoard,
    mathAnchorBar,
    renderMathBoardDeck,
  };
  window.LK = window.LK || window.SkolAceLayoutKit;
})();

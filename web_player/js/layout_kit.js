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
    host.appendChild(stageEl);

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

    const titleWrite = el("h2", { class: "ly-title ly-write-target ly-fit" }, opts.title || "");
    head.appendChild(titleWrite);
    wrap.appendChild(head);

    const svgSlot = el("div", { class: "ly-svg-inline ly-svg-slot" });
    appendSlotContent(svgSlot, opts.svgContent);
    wrap.appendChild(svgSlot);

    const main = el("div", { class: "ly-focal-main" });
    let heroWrite = null;
    if (opts.heroText !== undefined) {
      heroWrite = el("div", { class: "ly-hero-text ly-write-target ly-fit" }, opts.heroText || "");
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
      const labelWrite = el("span", { class: "ly-write-target" }, c.label || c.text || "");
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
      subWrite = el("div", { class: "ly-body ly-write-target ly-fit" }, opts.subtext || "");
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
      const textWrite = el("span", { class: "ly-body ly-write-target ly-fit" }, a.text || "");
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
        "M 500 500 Q 440 320 365 230",
        "M 500 500 Q 560 320 635 230",
        "M 500 500 Q 440 680 365 770",
        "M 500 500 Q 560 680 635 770",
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

  function highlightToken(tl, targetEl, at, dur = 0.8, tone = "accent") {
    if (!tl) {
      console.warn("SkolAceLayoutKit.highlightToken: timeline null/undefined.");
      return null;
    }
    const tokEl = resolveTokenEl(targetEl, "highlightToken");
    if (!tokEl) return null;
    if (tokEl.querySelectorAll && tokEl.querySelectorAll(".ly-tok, .ly-token").length > 1) {
      return null;
    }

    const tAt = normTime(at, "highlightToken");
    if (tAt === null) return null;
    const normTone = normalizeHlTone(tone);
    const spanDur = Math.max(0.15, normDur(dur, 0.8));
    const tEnd = tAt + spanDur;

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
   * 5. Auto-Shrink Safety Net: shrink by 2px (max 3 steps, floor 18px) if clipped.
   */
  function shrinkNode(node) {
    const curSize = parseFloat(window.getComputedStyle(node).fontSize || "20");
    if (!Number.isFinite(curSize) || curSize <= 18) return false;
    const nextSize = Math.max(18, curSize - 2);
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
  };
})();

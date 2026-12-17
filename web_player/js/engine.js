/**
 * SkolAce Web-Native Motion Lesson Player Engine (V4)
 * - Unified 1280x720 Virtual Stage scaled uniformly via ResizeObserver
 * - Audio-master GSAP 60 FPS lock via gsap.ticker
 * - Drill-Down Settings Menu (Speed, Custom Subtitle, 4-Theme Switcher, Interactive Quiz)
 * - Word-by-word synchronized CC subtitles with real-time customization & localStorage persistence
 * - Locked Fullscreen + iOS pseudo-fullscreen fallback + 2.8s auto-hide controls
 * - Bandwidth-friendly preload="none" + window.SKOLACE_MEDIA_BASE_URL support
 */

(function () {
  "use strict";

  window.SkolAceScenes = window.SkolAceScenes || {};
  window.SkolAceCustomLessons = window.SkolAceCustomLessons || {};

  const SVG_NS = "http://www.w3.org/2000/svg";
  const END_CARD_HOLD_SEC = 2.0;
  const VALID_THEMES = ["light", "prism", "velvet", "dark"];
  const THEME_LABELS = {
    light: "Cerah",
    prism: "Prism",
    velvet: "Velvet",
    dark: "Cosmic",
  };
  const SETTINGS_TITLES = {
    main: "Pengaturan",
    speed: "Kecepatan Putar",
    theme: "Tema Panggung",
    subtitle: "Subtitle (CC)",
  };
  const CONTROLS_HIDE_DELAY_MS = 750;
  const SUB_PREFS_KEY = "skolace_sub_prefs_v1";
  const DEFAULT_SUB_PREFS = {
    enabled: true,
    highlightActiveWord: true,
    fontSizeScale: 1,
    fontFamily: "sans",
    bgStyle: "dark",
    bgOpacity: 0.75,
    textColor: "auto",
  };
  const SUB_FONT_FAMILIES = {
    sans: '"Plus Jakarta Sans", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif',
    rounded: '"Nunito", "Quicksand", ui-rounded, "SF Pro Rounded", "Segoe UI", sans-serif',
    serif: 'Georgia, "Merriweather", "Times New Roman", serif',
    mono: '"JetBrains Mono", ui-monospace, monospace',
  };

  function svgEl(tag, attrs = {}, text = null) {
    const el = document.createElementNS(SVG_NS, tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v !== null && v !== undefined) el.setAttribute(k, String(v));
    }
    if (text !== null) el.textContent = text;
    return el;
  }

  function formatTime(sec) {
    const s = Math.max(0, Math.floor(sec || 0));
    const m = Math.floor(s / 60);
    const r = s % 60;
    return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
  }

  function roundSpeed(val) {
    return Math.min(2.0, Math.max(0.5, Math.round(val * 100) / 100));
  }

  /**
   * Split sentence words into concise 1-2 line subtitle cues (max 7-9 words).
   */
  function buildSubtitleCues(sentences) {
    const cues = [];
    (sentences || []).forEach((s) => {
      const words = Array.isArray(s.words) ? s.words : [];
      if (words.length === 0) return;

      let cur = [];
      for (let i = 0; i < words.length; i++) {
        const w = words[i];
        cur.push(w);
        const remaining = words.length - 1 - i;
        const text = String(w.word || "");
        const hasPunct = /[,;—–.?!]$/.test(text);

        if (cur.length >= 8) {
          cues.push({
            start: cur[0].start,
            end: cur[cur.length - 1].end,
            words: cur,
          });
          cur = [];
        } else if (hasPunct && cur.length >= 4 && remaining >= 3) {
          cues.push({
            start: cur[0].start,
            end: cur[cur.length - 1].end,
            words: cur,
          });
          cur = [];
        } else if (cur.length >= 5 && remaining >= 4 && remaining <= 6 && words.length >= 10) {
          cues.push({
            start: cur[0].start,
            end: cur[cur.length - 1].end,
            words: cur,
          });
          cur = [];
        }
      }
      if (cur.length > 0) {
        cues.push({
          start: cur[0].start,
          end: cur[cur.length - 1].end,
          words: cur,
        });
      }
    });
    return cues;
  }

  /* Lightweight Web Audio Tactile Micro-SFX */
  class SfxEngine {
    constructor() {
      this.ctx = null;
      this.enabled = true;
    }

    ensure() {
      if (!this.ctx) {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (AC) this.ctx = new AC();
      }
      if (this.ctx && this.ctx.state === "suspended") {
        this.ctx.resume().catch(() => {});
      }
      return this.ctx;
    }

    play(type) {
      if (!this.enabled) return;
      const ctx = this.ensure();
      if (!ctx) return;

      const now = ctx.currentTime;
      if (type === "pop") {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(520, now);
        osc.frequency.exponentialRampToValueAtTime(760, now + 0.065);
        gain.gain.setValueAtTime(0.001, now);
        gain.gain.linearRampToValueAtTime(0.085, now + 0.012);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.085);
        osc.connect(gain).connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.09);
      } else if (type === "cross") {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "triangle";
        osc.frequency.setValueAtTime(240, now);
        osc.frequency.exponentialRampToValueAtTime(125, now + 0.11);
        gain.gain.setValueAtTime(0.001, now);
        gain.gain.linearRampToValueAtTime(0.10, now + 0.015);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.125);
        osc.connect(gain).connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.13);
      } else if (type === "tick") {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(880, now);
        gain.gain.setValueAtTime(0.001, now);
        gain.gain.linearRampToValueAtTime(0.075, now + 0.008);
        gain.gain.exponentialRampToValueAtTime(0.001, now + 0.055);
        osc.connect(gain).connect(ctx.destination);
        osc.start(now);
        osc.stop(now + 0.06);
      } else if (type === "correct") {
        [523.25, 659.25, 783.99].forEach((freq, i) => {
          const osc = ctx.createOscillator();
          const gain = ctx.createGain();
          const t0 = now + i * 0.065;
          osc.type = "sine";
          osc.frequency.setValueAtTime(freq, t0);
          gain.gain.setValueAtTime(0.001, t0);
          gain.gain.linearRampToValueAtTime(0.095, t0 + 0.015);
          gain.gain.exponentialRampToValueAtTime(0.001, t0 + 0.22);
          osc.connect(gain).connect(ctx.destination);
          osc.start(t0);
          osc.stop(t0 + 0.23);
        });
      }
    }
  }

  async function initPlayer() {
    const params = new URLSearchParams(window.location.search);
    const rendererOverride = (params.get("renderer") || "").trim().toLowerCase();

    const playerShell = document.getElementById("player-shell");
    if (playerShell) playerShell.classList.remove("ly-has-stages");
    const stageViewport = document.getElementById("stage-viewport");
    const virtualStage = document.getElementById("virtual-stage");
    const controlsBar = document.getElementById("controls-bar");
    const mediaBaseUrl = (typeof window.SKOLACE_MEDIA_BASE_URL === "string" ? window.SKOLACE_MEDIA_BASE_URL : "").replace(/\/+$/, "");

    // Virtual Stage Unified 1280x720 Scaling
    function updateStageScale() {
      if (!stageViewport || !virtualStage) return;
      const rect = stageViewport.getBoundingClientRect();
      if (rect.width > 0 && rect.height > 0) {
        const scale = Math.min(rect.width / 1280, rect.height / 720);
        virtualStage.style.transform = `translate(-50%, -50%) scale(${scale})`;
      }
      if (playerShell && controlsBar) {
        const ch = controlsBar.offsetHeight || 76;
        playerShell.style.setProperty("--sp-controls-h", `${ch}px`);
      }
    }

    updateStageScale();
    if (typeof ResizeObserver === "function" && stageViewport) {
      const stageRO = new ResizeObserver(() => updateStageScale());
      stageRO.observe(stageViewport);
      if (controlsBar) stageRO.observe(controlsBar);
    }
    window.addEventListener("resize", updateStageScale);

    // Load manifest.json first (no-store + cache-buster) so default lesson always resolves from manifest
    const lessonSelector = document.getElementById("lesson-selector");
    const previewModePill = document.getElementById("preview-mode-pill");
    let manifestItems = [];
    try {
      const mResp = await fetch(`lessons/manifest.json?t=${Date.now()}`, { cache: "no-store" });
      if (mResp.ok) {
        const manifest = await mResp.json();
        manifestItems = Array.isArray(manifest.lessons) ? manifest.lessons : [];
      }
    } catch {
      // Optional manifest when ?lesson= is explicitly supplied
    }

    const firstManifestId =
      manifestItems.length > 0
        ? String(manifestItems[0].episode_id || manifestItems[0].subbab_id || "").trim()
        : "";
    let subbabId = params.get("lesson") || firstManifestId;
    let matchedManifestItem = null;
    if (subbabId && manifestItems.length > 0) {
      matchedManifestItem =
        manifestItems.find(
          (it) => it.episode_id === subbabId || it.subbab_id === subbabId
        ) || null;
      if (matchedManifestItem && matchedManifestItem.episode_id) {
        subbabId = String(matchedManifestItem.episode_id).trim();
      }
    }
    if (!subbabId) {
      throw new Error("Tidak ada pelajaran pada manifest.json dan parameter ?lesson= tidak diberikan.");
    }

    if (lessonSelector && manifestItems.length > 0) {
      lessonSelector.innerHTML = "";
      manifestItems.forEach((item) => {
        const optId = item.episode_id || item.subbab_id;
        if (!optId) return;
        const opt = document.createElement("option");
        opt.value = optId;
        const tag = item.preview_only ? " [Preview]" : "";
        opt.textContent = `${item.subtes || ""} • ${optId.toUpperCase()} — ${item.judul || optId}${tag}`;
        opt.selected = optId === subbabId;
        lessonSelector.appendChild(opt);
      });
    }
    if (lessonSelector) {
      lessonSelector.value = subbabId;
      lessonSelector.addEventListener("change", () => {
        const nextLesson = lessonSelector.value;
        if (!nextLesson || nextLesson === subbabId) return;
        const nextParams = new URLSearchParams(window.location.search);
        nextParams.set("lesson", nextLesson);
        window.location.search = nextParams.toString();
      });
    }

    // Load timeline.json and scene.json (skip scene.json for custom lessons to avoid 404 console errors)
    const cacheBust = `t=${Date.now()}`;
    const timelineUrl = `lessons/${subbabId}/timeline.json?${cacheBust}`;
    const customScriptPath =
      matchedManifestItem && typeof matchedManifestItem.custom_script === "string"
        ? matchedManifestItem.custom_script.trim()
        : "";
    const isCustomRegistered = Boolean(
      window.SkolAceCustomLessons && window.SkolAceCustomLessons[subbabId]
    );
    const hasCompanionSheet =
      matchedManifestItem &&
      typeof matchedManifestItem.companion_sheet === "string" &&
      matchedManifestItem.companion_sheet.trim() !== "" &&
      matchedManifestItem.companion_sheet.trim().toUpperCase() !== "NONE";
    const skipSceneFetch =
      rendererOverride !== "v10json" &&
      !hasCompanionSheet &&
      (Boolean(customScriptPath) || isCustomRegistered);

    const sceneUrl = `lessons/${subbabId}/scene.json?${cacheBust}`;
    const [timelineResp, sceneResp] = await Promise.all([
      fetch(timelineUrl, { cache: "no-store" }),
      skipSceneFetch ? Promise.resolve(null) : fetch(sceneUrl, { cache: "no-store" }).catch(() => null),
    ]);
    if (!timelineResp.ok) {
      throw new Error(`Gagal memuat timeline.json (${timelineResp.status})`);
    }
    const timeline = await timelineResp.json();
    let sceneData = null;
    if (sceneResp && sceneResp.ok) {
      sceneData = await sceneResp.json();
    }

    // Dynamic Custom Lesson Loader (reads manifest.json "custom_script" when not yet registered)
    if (
      rendererOverride !== "v10json" &&
      customScriptPath &&
      !isCustomRegistered
    ) {
      const sep = customScriptPath.includes("?") ? "&" : "?";
      const verTag = encodeURIComponent(
        String(
          matchedManifestItem.custom_script_version ||
            matchedManifestItem.schema_version ||
            "9.0"
        )
      );
      const scriptSrc = `${customScriptPath}${sep}v=${verTag}&t=${Date.now()}`;
      await new Promise((resolve, reject) => {
        const scriptEl = document.createElement("script");
        scriptEl.src = scriptSrc;
        scriptEl.async = false;
        scriptEl.onload = () => resolve();
        scriptEl.onerror = () => reject(new Error(`Gagal memuat custom_script '${customScriptPath}'.`));
        document.head.appendChild(scriptEl);
      });
    }

    const previewOnly = Boolean(
      (sceneData && sceneData.preview_only) || timeline.preview_only
    );
    if (previewModePill) {
      previewModePill.hidden = !previewOnly;
    }

    // Update header metadata if present
    const lessonCodeEl = document.getElementById("lesson-code");
    const lessonTitleEl = document.getElementById("lesson-title");
    const voiceLabelEl = document.querySelector(".voice-pulse-label");
    const voiceName = (sceneData && sceneData.voice) || timeline.voice || "Varo";
    const lessonTitleText = (sceneData && sceneData.judul) || timeline.judul_episode || timeline.judul_subbab || subbabId;
    if (lessonCodeEl) {
      lessonCodeEl.textContent = `${(sceneData && sceneData.subtes) || timeline.subtes || "PU"} • ${subbabId.toUpperCase()} • ${voiceName}`;
    }
    if (lessonTitleEl) {
      lessonTitleEl.textContent = lessonTitleText;
    }
    if (voiceLabelEl) {
      voiceLabelEl.textContent = String(voiceName).toUpperCase();
    }
    document.title = `SkolAce Motion Lesson Player — ${subbabId.toUpperCase()}`;

    // Layer 2: Modern Companion Cheat Sheet Table (Generasi 2.5 Dual-Layer Web Learning)
    const compSection = document.getElementById("companion-sheet-section");
    const compTitle = document.getElementById("companion-title");
    const compSubtitle = document.getElementById("companion-subtitle");
    const compThead = document.getElementById("companion-thead");
    const compTbody = document.getElementById("companion-tbody");
    const compSearchWrap = document.getElementById("companion-search-wrap");
    const compSearchInput = document.getElementById("companion-search-input");
    const compCountBadge = document.getElementById("companion-count-badge");
    const compFilterBar = document.getElementById("companion-filter-bar");
    const loadedCustomModule = window.SkolAceCustomLessons && window.SkolAceCustomLessons[subbabId];
    const compTableData =
      (sceneData && sceneData.companion_reference_table) ||
      (loadedCustomModule && loadedCustomModule.companion_reference_table);
    if (
      compSection &&
      compThead &&
      compTbody &&
      compTableData &&
      Array.isArray(compTableData.columns) &&
      Array.isArray(compTableData.rows) &&
      compTableData.rows.length > 0
    ) {
      compSection.hidden = false;
      if (compTitle) compTitle.textContent = compTableData.title || "Tabel Referensi Pendamping";
      if (compSubtitle && compTableData.subtitle) compSubtitle.textContent = compTableData.subtitle;

      const allRows = compTableData.rows;
      let activeCategory = "ALL";
      let currentQuery = "";

      const categories = [];
      const catCounts = {};
      allRows.forEach((row) => {
        if (!Array.isArray(row) || row.length === 0) return;
        const cat = String(row[0] || "").trim();
        if (cat) {
          if (!categories.includes(cat)) categories.push(cat);
          catCounts[cat] = (catCounts[cat] || 0) + 1;
        }
      });

      const isGrouped4Col = compTableData.columns.length >= 4 && categories.length >= 2 && categories.length <= 8;
      const visibleColIndices = isGrouped4Col
        ? compTableData.columns.map((_, i) => i).slice(1)
        : compTableData.columns.map((_, i) => i);

      const colWidths4 = ["16%", "28%", "32%", "24%"];

      compThead.innerHTML = "";
      const headTr = document.createElement("tr");
      visibleColIndices.forEach((origIdx, visIdx) => {
        const th = document.createElement("th");
        th.textContent = String(compTableData.columns[origIdx] || "");
        if (isGrouped4Col && visibleColIndices.length === 4) {
          th.style.width = colWidths4[visIdx];
        }
        headTr.appendChild(th);
      });
      compThead.appendChild(headTr);

      const renderTrapCell = (td, rawText) => {
        const text = String(rawText ?? "").trim();
        if (text.includes("→")) {
          const parts = text.split("→").map((p) => p.trim()).filter(Boolean);
          if (parts.length >= 2) {
            const pair = document.createElement("div");
            pair.className = "companion-trap-pair";
            const bad = document.createElement("span");
            bad.className = "companion-pill-bad";
            bad.textContent = parts[0];
            const arr = document.createElement("span");
            arr.className = "companion-trap-arrow";
            arr.setAttribute("aria-hidden", "true");
            arr.textContent = "→";
            const good = document.createElement("span");
            good.className = "companion-pill-good";
            good.textContent = parts.slice(1).join(" → ");
            pair.append(bad, arr, good);
            td.appendChild(pair);
            return;
          }
        }
        td.textContent = text;
      };

      const renderExampleCell = (td, rawText, trapText) => {
        const sentence = String(rawText ?? "");
        const trap = String(trapText ?? "");
        let targetWord = "";
        if (trap.includes("→")) {
          const rightPart = trap.split("→").slice(1).join(" ").trim();
          const cand = rightPart.replace(/[()]/g, "").split(/\s+/)[0] || "";
          if (cand.length >= 4 && sentence.toLowerCase().includes(cand.toLowerCase())) {
            targetWord = cand;
          }
        }
        if (!targetWord) {
          td.textContent = sentence;
          return;
        }
        const idx = sentence.toLowerCase().indexOf(targetWord.toLowerCase());
        if (idx === -1) {
          td.textContent = sentence;
          return;
        }
        const before = sentence.slice(0, idx);
        const match = sentence.slice(idx, idx + targetWord.length);
        const after = sentence.slice(idx + targetWord.length);
        if (before) td.appendChild(document.createTextNode(before));
        const hi = document.createElement("span");
        hi.className = "companion-example-highlight";
        hi.textContent = match;
        td.appendChild(hi);
        if (after) td.appendChild(document.createTextNode(after));
      };

      const renderCompRows = () => {
        const q = String(currentQuery || "").trim().toLowerCase();
        const filtered = allRows.filter((row) => {
          if (!Array.isArray(row)) return false;
          if (activeCategory !== "ALL" && String(row[0] || "").trim() !== activeCategory) return false;
          if (q && !row.some((cell) => String(cell || "").toLowerCase().includes(q))) return false;
          return true;
        });

        compTbody.innerHTML = "";
        if (filtered.length === 0) {
          const emptyTr = document.createElement("tr");
          const emptyTd = document.createElement("td");
          emptyTd.colSpan = Math.max(1, visibleColIndices.length);
          emptyTd.className = "companion-empty-state";
          emptyTd.textContent = "Tidak ada aturan yang cocok dengan pencarianmu.";
          emptyTr.appendChild(emptyTd);
          compTbody.appendChild(emptyTr);
        } else {
          let lastGroup = null;
          const groupCountsInFiltered = {};
          if (isGrouped4Col) {
            filtered.forEach((r) => {
              const g = String(r[0] || "").trim();
              groupCountsInFiltered[g] = (groupCountsInFiltered[g] || 0) + 1;
            });
          }

          filtered.forEach((row) => {
            if (isGrouped4Col) {
              const grpName = String(row[0] || "").trim();
              if (grpName && grpName !== lastGroup) {
                lastGroup = grpName;
                const grpTr = document.createElement("tr");
                grpTr.className = "companion-group-row";
                const grpTd = document.createElement("td");
                grpTd.colSpan = visibleColIndices.length;
                const inner = document.createElement("div");
                inner.className = "companion-group-inner";
                const lbl = document.createElement("span");
                lbl.textContent = grpName;
                const cnt = document.createElement("span");
                cnt.className = "companion-group-count";
                cnt.textContent = `${groupCountsInFiltered[grpName] || 0} aturan`;
                inner.append(lbl, cnt);
                grpTd.appendChild(inner);
                grpTr.appendChild(grpTd);
                compTbody.appendChild(grpTr);
              }
            }

            const tr = document.createElement("tr");
            visibleColIndices.forEach((origIdx) => {
              const td = document.createElement("td");
              const colLabel = String(compTableData.columns[origIdx] || "");
              td.setAttribute("data-label", colLabel);
              const val = String(row[origIdx] ?? "");
              const lowCol = colLabel.toLowerCase();

              if (origIdx === 1 && isGrouped4Col) {
                const pill = document.createElement("span");
                pill.className = "companion-affix-pill";
                pill.textContent = val;
                td.appendChild(pill);
              } else if (lowCol.includes("jebakan") || val.includes("→")) {
                renderTrapCell(td, val);
              } else if (lowCol.includes("contoh") && row[origIdx + 1]) {
                renderExampleCell(td, val, row[origIdx + 1]);
              } else {
                td.textContent = val;
              }
              tr.appendChild(td);
            });
            compTbody.appendChild(tr);
          });
        }

        if (compCountBadge) {
          compCountBadge.textContent = q || activeCategory !== "ALL"
            ? `${filtered.length} / ${allRows.length} aturan`
            : `${allRows.length} aturan`;
        }
      };

      if (compFilterBar) {
        compFilterBar.innerHTML = "";
        if (categories.length >= 2 && categories.length <= 8) {
          compFilterBar.hidden = false;
          const shortCatLabel = (c) => c.replace(/\s*\([^)]*\)\s*/g, "").trim() || c;
          const pillDefs = [
            { label: "Semua", value: "ALL", count: allRows.length },
            ...categories.map((c) => ({ label: shortCatLabel(c), value: c, count: catCounts[c] || 0 })),
          ];
          pillDefs.forEach((pDef) => {
            const btn = document.createElement("button");
            btn.type = "button";
            btn.className = `companion-filter-pill${pDef.value === "ALL" ? " active" : ""}`;
            const lblSpan = document.createElement("span");
            lblSpan.textContent = pDef.label;
            const cntSpan = document.createElement("span");
            cntSpan.className = "companion-pill-count";
            cntSpan.textContent = String(pDef.count);
            btn.append(lblSpan, cntSpan);
            btn.addEventListener("click", () => {
              activeCategory = pDef.value;
              compFilterBar.querySelectorAll(".companion-filter-pill").forEach((el) => {
                el.classList.toggle("active", el === btn);
              });
              renderCompRows();
            });
            compFilterBar.appendChild(btn);
          });
        } else {
          compFilterBar.hidden = true;
        }
      }

      renderCompRows();
      if (compSearchWrap && compSearchInput) {
        const showSearch = allRows.length >= 6;
        compSearchWrap.hidden = !showSearch;
        if (showSearch) {
          compSearchInput.value = "";
          compSearchInput.oninput = () => {
            currentQuery = compSearchInput.value;
            renderCompRows();
          };
        }
      }
    } else if (compSection) {
      compSection.hidden = true;
    }

    // DOM refs
    const svg = document.getElementById("lesson-svg");
    const activeZone = document.getElementById("active-zone");
    const audio = document.getElementById("lesson-audio");
    const playHero = document.getElementById("play-hero-overlay");
    const btnPlay = document.getElementById("btn-play");
    const iconPlay = document.getElementById("icon-play");
    const btnRewind = document.getElementById("btn-rewind");
    const btnForward = document.getElementById("btn-forward");
    const btnMute = document.getElementById("btn-mute");
    const volumeSlider = document.getElementById("volume-slider");
    const btnFullscreen = document.getElementById("btn-fullscreen");
    const timelineRow = document.getElementById("timeline-row");
    const timelineTrack = document.getElementById("timeline-track");
    const timelineFill = document.getElementById("timeline-fill");
    const timelineThumb = document.getElementById("timeline-thumb");
    const timeReadout = document.getElementById("time-readout");
    const chapterPills = document.querySelectorAll(".chapter-pill");
    const sentenceList = document.getElementById("sentence-list");
    const voiceBars = document.querySelectorAll(".voice-pulse-bars span");

    // Subtitle & Settings refs
    const tapFeedback = document.getElementById("tap-feedback");
    const tapFeedbackIcon = document.getElementById("tap-feedback-icon");
    const subtitleLayer = document.getElementById("subtitle-layer");
    const subtitlePill = document.getElementById("subtitle-pill");
    const btnCcToggle = document.getElementById("btn-cc-toggle");
    const btnSettings = document.getElementById("btn-settings");
    const settingsBackdrop = document.getElementById("settings-backdrop");
    const settingsPanel = document.getElementById("settings-panel");
    const settingsBody = settingsPanel?.querySelector(".sp-settings-body");
    const btnSettingsBack = document.getElementById("btn-settings-back");
    const settingsTitle = document.getElementById("settings-title");
    const btnSettingsClose = document.getElementById("btn-settings-close");
    const settingsViews = settingsPanel ? settingsPanel.querySelectorAll(".sp-settings-view") : [];

    // Main settings menu rows
    const setNavSpeed = document.getElementById("set-nav-speed");
    const setNavSubtitle = document.getElementById("set-nav-subtitle");
    const setNavTheme = document.getElementById("set-nav-theme");
    const setValSpeed = document.getElementById("set-val-speed");
    const setValSubtitle = document.getElementById("set-val-subtitle");
    const setValTheme = document.getElementById("set-val-theme");
    const setSwatchTheme = document.getElementById("set-swatch-theme");
    const setToggleQuiz = document.getElementById("set-toggle-quiz");
    const setQuizSwitch = document.getElementById("set-quiz-switch");

    // Speed sub-menu refs
    const btnSpeedDown = document.getElementById("btn-speed-down");
    const btnSpeedReset = document.getElementById("btn-speed-reset");
    const btnSpeedUp = document.getElementById("btn-speed-up");
    const speedSlider = document.getElementById("speed-slider");
    const speedPresets = document.querySelectorAll(".sp-speed-preset");

    // Theme sub-menu refs
    const themeCards = document.querySelectorAll(".sp-theme-card");

    // Subtitle sub-menu refs
    const subOptEnabled = document.getElementById("sub-opt-enabled");
    const subEnabledSwitch = document.getElementById("sub-enabled-switch");
    const subOptHighlight = document.getElementById("sub-opt-highlight");
    const subHighlightSwitch = document.getElementById("sub-highlight-switch");
    const subSizeBtns = document.querySelectorAll("[data-sub-size]");
    const subFontBtns = document.querySelectorAll("[data-sub-font]");
    const subBgBtns = document.querySelectorAll("[data-sub-bg]");
    const subOpacityBtns = document.querySelectorAll("[data-sub-opacity]");
    const subColorBtns = document.querySelectorAll("[data-sub-color]");
    const btnSubReset = document.getElementById("btn-sub-reset");

    const audioUrl = mediaBaseUrl
      ? `${mediaBaseUrl}/lessons/${subbabId}/audio_paced.mp3`
      : `lessons/${subbabId}/audio_paced.mp3`;

    audio.preload = "none";
    audio.preservesPitch = true;
    if ("mozPreservesPitch" in audio) audio.mozPreservesPitch = true;
    if ("webkitPreservesPitch" in audio) audio.webkitPreservesPitch = true;
    if (!previewOnly) {
      audio.src = audioUrl;
    }

    let lazyBlobPromise = null;
    let usingBlobUrl = false;
    async function ensureSeekableAudioForLocalDev() {
      if (previewOnly || usingBlobUrl || mediaBaseUrl) return;
      const canSeek =
        audio.readyState >= 1 &&
        audio.seekable &&
        audio.seekable.length > 0 &&
        audio.seekable.end(0) > 5;
      if (canSeek) return;
      if (!lazyBlobPromise) {
        lazyBlobPromise = fetch(audioUrl, { cache: "no-store" })
          .then((r) => (r.ok ? r.blob() : null))
          .then((blob) => {
            if (!blob) return;
            usingBlobUrl = true;
            const prevTime = state.currentTime;
            const wasPlaying = state.isPlaying;
            audio.src = URL.createObjectURL(blob);
            audio.playbackRate = state.playbackRate;
            audio.preservesPitch = true;
            return new Promise((resolve) => {
              audio.addEventListener(
                "loadedmetadata",
                () => {
                  if (prevTime > 0 && prevTime < audioDuration) {
                    audio.currentTime = prevTime;
                  }
                  if (wasPlaying) audio.play().catch(() => {});
                  resolve();
                },
                { once: true }
              );
            });
          })
          .catch(() => {});
      }
      return lazyBlobPromise;
    }

    const audioDuration = Number(timeline.duration_sec || (sceneData && sceneData.duration_sec));
    const totalDuration = audioDuration + END_CARD_HOLD_SEC;
    const quizPause = timeline.quiz_pause || (sceneData && sceneData.quiz_pause) || null;
    const quizScene = sceneData && Array.isArray(sceneData.scenes)
      ? sceneData.scenes.find((s) => s.template === "quiz_split")
      : null;
    const correctOption = String(
      (sceneData && sceneData.quiz && sceneData.quiz.correct) ||
      (quizScene && quizScene.data && quizScene.data.correct) ||
      (timeline.visual_cues && (timeline.visual_cues.modul_c_correct || (timeline.visual_cues.babak_4_quiz && timeline.visual_cues.babak_4_quiz.correct))) ||
      "B"
    ).trim().toUpperCase();
    const subtitleCues = buildSubtitleCues(timeline.sentences || []);

    let savedInteractive = true;
    let savedSpeed = 1.0;
    let subPrefs = { ...DEFAULT_SUB_PREFS };
    try {
      const rawQuiz = localStorage.getItem("skolace_interactive_quiz");
      if (rawQuiz === "false") savedInteractive = false;
      const rawSpeed = parseFloat(localStorage.getItem("skolace_player_speed") || "1");
      if (Number.isFinite(rawSpeed)) savedSpeed = roundSpeed(rawSpeed);

      const rawSub = localStorage.getItem(SUB_PREFS_KEY);
      if (rawSub) {
        const parsed = JSON.parse(rawSub);
        if (parsed && typeof parsed === "object") {
          subPrefs = { ...DEFAULT_SUB_PREFS, ...parsed };
        }
      } else {
        const legacyCc = localStorage.getItem("skolace_player_cc");
        if (legacyCc === "false") subPrefs.enabled = false;
      }
    } catch {
      // Ignore storage errors
    }

    const sfx = new SfxEngine();
    const state = {
      isPlaying: false,
      isSeeking: false,
      inPostAudioHold: false,
      currentTime: 0,
      lastPlaybackTime: 0,
      interactiveQuizEnabled: savedInteractive,
      ccEnabled: Boolean(subPrefs.enabled),
      playbackRate: savedSpeed,
      isWaitingQuizAnswer: false,
      quizAnswered: false,
      selectedQuizOption: null,
      quizAutoTimer: null,
      lastSfxStamp: -1,
      lastCueIdx: -1,
      isSettingsOpen: false,
      activeSettingsView: "main",
      controlsHideTimer: null,
      controlsForceHidden: false,
      isPointerOverControls: false,
      isTouchActive: false,
      suppressNextStageClick: false,
      analyser: null,
      analyserData: null,
      mediaSourceInit: false,
    };

    // Cached word spans for current subtitle cue (0 DOM churn during 60fps tick)
    let activeCueWords = [];
    let activeCueSpans = [];

    function saveSubPrefs() {
      try {
        localStorage.setItem(SUB_PREFS_KEY, JSON.stringify(subPrefs));
        localStorage.setItem("skolace_player_cc", String(state.ccEnabled));
      } catch {
        // Ignore storage errors
      }
    }

    function applySubtitlePrefs() {
      if (!subtitleLayer) return;
      const op = Math.max(0, Math.min(1, Number(subPrefs.bgOpacity)));
      const bgStyle = subPrefs.bgStyle || "dark";
      const textColor = subPrefs.textColor || "auto";
      const fontFamily = SUB_FONT_FAMILIES[subPrefs.fontFamily] || SUB_FONT_FAMILIES.sans;
      const outlineShadow =
        "-1px -1px 0 rgba(0,0,0,0.92), 1px -1px 0 rgba(0,0,0,0.92), -1px 1px 0 rgba(0,0,0,0.92), 1px 1px 0 rgba(0,0,0,0.92), 0 2px 6px rgba(0,0,0,0.85)";

      subtitleLayer.style.setProperty("--sub-font-scale", String(subPrefs.fontSizeScale || 1));
      subtitleLayer.style.setProperty("--sub-font-family", fontFamily);
      subtitleLayer.classList.toggle("no-word-highlight", !subPrefs.highlightActiveWord);

      if (bgStyle === "none") {
        subtitleLayer.style.setProperty("--sub-bg", "transparent");
        subtitleLayer.style.setProperty("--sub-border", "none");
        subtitleLayer.style.setProperty("--sub-shadow", "none");
        subtitleLayer.style.setProperty("--sub-text-shadow", outlineShadow);
      } else if (bgStyle === "high-contrast") {
        subtitleLayer.style.setProperty("--sub-bg", `rgba(0, 0, 0, ${op})`);
        subtitleLayer.style.setProperty("--sub-border", op > 0 ? "1.5px solid rgba(255, 255, 255, 0.45)" : "none");
        subtitleLayer.style.setProperty("--sub-shadow", op > 0 ? "0 6px 20px rgba(0, 0, 0, 0.48)" : "none");
        subtitleLayer.style.setProperty("--sub-text-shadow", op === 0 ? outlineShadow : "none");
      } else if (bgStyle === "theme") {
        if (op === 0) {
          subtitleLayer.style.setProperty("--sub-bg", "transparent");
          subtitleLayer.style.setProperty("--sub-border", "none");
          subtitleLayer.style.setProperty("--sub-shadow", "none");
          subtitleLayer.style.setProperty("--sub-text-shadow", outlineShadow);
        } else {
          subtitleLayer.style.setProperty(
            "--sub-bg",
            `color-mix(in srgb, var(--v-surface) ${Math.round(op * 100)}%, transparent)`
          );
          subtitleLayer.style.setProperty("--sub-border", "1px solid var(--v-border)");
          subtitleLayer.style.setProperty("--sub-shadow", "var(--v-card-shadow)");
          subtitleLayer.style.setProperty("--sub-text-shadow", "none");
        }
      } else {
        subtitleLayer.style.setProperty("--sub-bg", `rgba(12, 16, 28, ${op})`);
        subtitleLayer.style.setProperty("--sub-border", "none");
        subtitleLayer.style.setProperty("--sub-shadow", op > 0 ? "0 4px 16px rgba(0, 0, 0, 0.28)" : "none");
        subtitleLayer.style.setProperty("--sub-text-shadow", op === 0 ? outlineShadow : "none");
      }

      if (textColor === "white") {
        subtitleLayer.style.setProperty("--sub-ink", "#ffffff");
        subtitleLayer.style.setProperty("--sub-active-ink", "#fde047");
      } else if (textColor === "yellow") {
        subtitleLayer.style.setProperty("--sub-ink", "#fde047");
        subtitleLayer.style.setProperty("--sub-active-ink", "#ffffff");
      } else if (textColor === "cyan") {
        subtitleLayer.style.setProperty("--sub-ink", "#22d3ee");
        subtitleLayer.style.setProperty("--sub-active-ink", "#ffffff");
      } else {
        if (bgStyle === "theme" && op > 0.25) {
          subtitleLayer.style.setProperty("--sub-ink", "var(--v-ink)");
          subtitleLayer.style.setProperty("--sub-active-ink", "var(--v-accent)");
        } else if (bgStyle === "high-contrast" || bgStyle === "none") {
          subtitleLayer.style.setProperty("--sub-ink", "#ffffff");
          subtitleLayer.style.setProperty("--sub-active-ink", "#fde047");
        } else {
          subtitleLayer.style.setProperty("--sub-ink", "var(--v-sub-ink)");
          subtitleLayer.style.setProperty("--sub-active-ink", "var(--v-sub-active)");
        }
      }

      // Sync UI controls in Subtitle sub-menu
      if (subOptEnabled) subOptEnabled.setAttribute("aria-checked", String(state.ccEnabled));
      if (subEnabledSwitch) subEnabledSwitch.classList.toggle("is-on", state.ccEnabled);
      if (subOptHighlight) subOptHighlight.setAttribute("aria-checked", String(Boolean(subPrefs.highlightActiveWord)));
      if (subHighlightSwitch) subHighlightSwitch.classList.toggle("is-on", Boolean(subPrefs.highlightActiveWord));
      if (setValSubtitle) setValSubtitle.textContent = state.ccEnabled ? "Aktif" : "Mati";

      subSizeBtns.forEach((b) => {
        b.classList.toggle("active", Math.abs(parseFloat(b.dataset.subSize || "1") - Number(subPrefs.fontSizeScale)) < 0.01);
      });
      subFontBtns.forEach((b) => {
        b.classList.toggle("active", b.dataset.subFont === subPrefs.fontFamily);
      });
      subBgBtns.forEach((b) => {
        b.classList.toggle("active", b.dataset.subBg === bgStyle);
      });
      subOpacityBtns.forEach((b) => {
        b.classList.toggle("active", Math.abs(parseFloat(b.dataset.subOpacity || "0.75") - op) < 0.01);
      });
      subColorBtns.forEach((b) => {
        b.classList.toggle("active", b.dataset.subColor === textColor);
      });
    }

    function setSubPref(key, value) {
      if (key === "enabled") {
        setCcEnabled(Boolean(value));
        return;
      }
      subPrefs[key] = value;
      saveSubPrefs();
      applySubtitlePrefs();
      updateSubtitle(state.currentTime);
    }

    function resetSubPrefs() {
      subPrefs = { ...DEFAULT_SUB_PREFS };
      state.ccEnabled = true;
      saveSubPrefs();
      syncCcToggleUI();
      applySubtitlePrefs();
      updateSubtitle(state.currentTime);
    }

    // Theme synchronization: ?theme= -> .skolace-player[data-theme] -> html[data-theme] -> "light"
    function syncThemeUI(safeTheme) {
      document.querySelectorAll(".theme-btn").forEach((b) => {
        b.classList.toggle("active", b.dataset.setTheme === safeTheme);
      });
      themeCards.forEach((c) => {
        c.classList.toggle("active", c.dataset.themeOpt === safeTheme);
      });
      if (setValTheme) setValTheme.textContent = THEME_LABELS[safeTheme] || safeTheme;
      if (setSwatchTheme) setSwatchTheme.className = `sp-inline-swatch swatch-${safeTheme}`;
      applySubtitlePrefs();
    }

    function setTheme(theme) {
      const safeTheme = VALID_THEMES.includes(theme) ? theme : "light";
      document.documentElement.setAttribute("data-theme", safeTheme);
      if (playerShell) playerShell.setAttribute("data-theme", safeTheme);
      syncThemeUI(safeTheme);
    }

    const initialTheme =
      params.get("theme") ||
      (playerShell && playerShell.getAttribute("data-theme")) ||
      document.documentElement.getAttribute("data-theme") ||
      "light";
    setTheme(initialTheme);

    document.querySelectorAll(".theme-btn").forEach((btn) => {
      btn.addEventListener("click", () => setTheme(btn.dataset.setTheme));
    });

    // Keep .skolace-player synced if host app changes <html data-theme>
    if (typeof MutationObserver === "function" && playerShell) {
      const themeObserver = new MutationObserver(() => {
        const docTheme = document.documentElement.getAttribute("data-theme");
        if (docTheme && VALID_THEMES.includes(docTheme) && playerShell.getAttribute("data-theme") !== docTheme) {
          playerShell.setAttribute("data-theme", docTheme);
          syncThemeUI(docTheme);
        }
      });
      themeObserver.observe(document.documentElement, { attributes: true, attributeFilter: ["data-theme"] });
    }

    function syncCcToggleUI() {
      if (btnCcToggle) {
        btnCcToggle.classList.toggle("is-on", state.ccEnabled);
        btnCcToggle.setAttribute("aria-pressed", String(state.ccEnabled));
      }
      if (setValSubtitle) setValSubtitle.textContent = state.ccEnabled ? "Aktif" : "Mati";
      if (subOptEnabled) subOptEnabled.setAttribute("aria-checked", String(state.ccEnabled));
      if (subEnabledSwitch) subEnabledSwitch.classList.toggle("is-on", state.ccEnabled);
    }

    function syncQuizToggleUI() {
      if (setToggleQuiz) setToggleQuiz.setAttribute("aria-checked", String(state.interactiveQuizEnabled));
      if (setQuizSwitch) setQuizSwitch.classList.toggle("is-on", state.interactiveQuizEnabled);
    }

    function setSpeed(rate) {
      const cleanRate = roundSpeed(rate);
      state.playbackRate = cleanRate;
      audio.playbackRate = cleanRate;
      audio.preservesPitch = true;
      if ("mozPreservesPitch" in audio) audio.mozPreservesPitch = true;
      if ("webkitPreservesPitch" in audio) audio.webkitPreservesPitch = true;

      const labelText = `${cleanRate.toFixed(2)}×`;
      if (setValSpeed) setValSpeed.textContent = labelText;
      if (btnSpeedReset) btnSpeedReset.textContent = labelText;
      if (speedSlider) speedSlider.value = cleanRate.toFixed(2);
      speedPresets.forEach((btn) => {
        const pRate = roundSpeed(parseFloat(btn.dataset.speed || "1"));
        btn.classList.toggle("active", Math.abs(pRate - cleanRate) < 0.001);
      });

      try {
        localStorage.setItem("skolace_player_speed", cleanRate.toFixed(2));
      } catch {
        // Ignore storage errors
      }
    }

    function setSettingsView(viewName) {
      const validView = SETTINGS_TITLES[viewName] ? viewName : "main";
      state.activeSettingsView = validView;
      if (settingsPanel) settingsPanel.setAttribute("data-active-view", validView);
      if (settingsTitle) settingsTitle.textContent = SETTINGS_TITLES[validView];
      if (btnSettingsBack) btnSettingsBack.hidden = validView === "main";
      settingsViews.forEach((v) => {
        const match = v.getAttribute("data-view") === validView;
        v.hidden = !match;
        v.classList.toggle("is-active", match);
      });
      if (settingsBody) settingsBody.scrollTop = 0;
    }

    function setSettingsOpen(open, viewName = null) {
      const next = Boolean(open);
      state.isSettingsOpen = next;
      if (next) {
        setSettingsView(viewName || "main");
        if (settingsPanel) settingsPanel.inert = false;
        if (settingsBackdrop) settingsBackdrop.inert = false;
      } else if (settingsPanel && settingsPanel.contains(document.activeElement)) {
        btnSettings?.focus({ preventScroll: true });
      }
      if (settingsPanel) {
        settingsPanel.classList.toggle("is-open", next);
        settingsPanel.setAttribute("aria-hidden", String(!next));
        if (!next) settingsPanel.inert = true;
      }
      if (settingsBackdrop) {
        settingsBackdrop.classList.toggle("is-open", next);
        settingsBackdrop.setAttribute("aria-hidden", String(!next));
        if (!next) settingsBackdrop.inert = true;
      }
      if (btnSettings) {
        btnSettings.setAttribute("aria-expanded", String(next));
      }
      if (next) {
        state.controlsForceHidden = false;
        showControls();
      } else {
        scheduleControlsHide();
      }
    }

    function setCcEnabled(enabled) {
      state.ccEnabled = Boolean(enabled);
      subPrefs.enabled = state.ccEnabled;
      saveSubPrefs();
      syncCcToggleUI();
      updateSubtitle(state.currentTime);
    }

    function updateSubtitle(t) {
      if (!subtitleLayer || !subtitlePill) return;
      if (!state.ccEnabled || state.isWaitingQuizAnswer || t >= audioDuration - 0.1) {
        subtitleLayer.classList.remove("is-visible");
        subtitleLayer.setAttribute("aria-hidden", "true");
        return;
      }

      let foundIdx = -1;
      for (let i = 0; i < subtitleCues.length; i++) {
        const c = subtitleCues[i];
        if (t >= c.start - 0.08 && t <= c.end + 0.35) {
          foundIdx = i;
          break;
        }
      }

      if (foundIdx === -1) {
        subtitleLayer.classList.remove("is-visible");
        subtitleLayer.setAttribute("aria-hidden", "true");
        return;
      }

      if (state.lastCueIdx !== foundIdx) {
        state.lastCueIdx = foundIdx;
        const cue = subtitleCues[foundIdx];
        activeCueWords = cue.words;
        subtitlePill.innerHTML = "";
        activeCueSpans = cue.words.map((w, idx) => {
          const span = document.createElement("span");
          span.className = "sp-sub-word";
          span.textContent = idx < cue.words.length - 1 ? `${w.word} ` : w.word;
          subtitlePill.appendChild(span);
          return span;
        });
      }

      for (let i = 0; i < activeCueWords.length; i++) {
        const w = activeCueWords[i];
        const span = activeCueSpans[i];
        if (span) {
          span.classList.toggle("is-active", t >= w.start && t <= w.end);
        }
      }

      subtitleLayer.classList.add("is-visible");
      subtitleLayer.setAttribute("aria-hidden", "false");
    }

    syncCcToggleUI();
    syncQuizToggleUI();
    setSpeed(savedSpeed);
    applySubtitlePrefs();
    setSettingsView("main");

    // Build sentence chips if transcript container exists
    const sentenceChips = [];
    if (sentenceList) {
      (timeline.sentences || []).forEach((s) => {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "sentence-chip";
        btn.innerHTML = `<span class="chip-tag">${s.module}</span>${s.text}`;
        btn.addEventListener("click", () => {
          seekTo(Math.max(0, s.start - 0.05));
          if (!state.isPlaying) play();
        });
        sentenceList.appendChild(btn);
        sentenceChips.push({ btn, sent: s });
      });
    }

    // Add visual chapter markers on scrub track
    ["A", "B", "C"].forEach((modKey) => {
      const mod = timeline.modules && timeline.modules[modKey];
      if (!mod || !timelineTrack) return;
      const pct = Math.max(0, Math.min(100, (mod.start / totalDuration) * 100));
      if (mod.start > 0.5) {
        const marker = document.createElement("div");
        marker.className = "chapter-marker";
        marker.style.left = `${pct}%`;
        marker.title = modKey === "B" ? "Jebakan" : "Kuis";
        timelineTrack.appendChild(marker);
      }
    });

    // Build GSAP Master Timeline
    const masterTl = gsap.timeline({ paused: true });
    const customModule = window.SkolAceCustomLessons && window.SkolAceCustomLessons[subbabId];
    const useCustomLesson = Boolean(
      rendererOverride !== "v10json" &&
        customModule &&
        typeof customModule.build === "function"
    );
    const useV10Engine = Boolean(
      !useCustomLesson &&
        sceneData &&
        String(sceneData.schema_version || "") === "10.0" &&
        window.SkolAceV10Engine &&
        typeof window.SkolAceV10Engine.build === "function"
    );
    const useDataDriven = Boolean(
      !useCustomLesson &&
        !useV10Engine &&
        sceneData &&
        window.SkolAceSceneEngine &&
        typeof window.SkolAceSceneEngine.build === "function"
    );
    const sceneModule = window.SkolAceScenes[subbabId];
    if (!useCustomLesson && !useV10Engine && !useDataDriven && (!sceneModule || typeof sceneModule.build !== "function")) {
      throw new Error(`Scene builder untuk '${subbabId}' belum terdaftar.`);
    }

    const syncClock =
      window.SkolAceWritingKit && typeof window.SkolAceWritingKit.createSyncClock === "function"
        ? window.SkolAceWritingKit.createSyncClock(timeline)
        : null;

    const ctx = {
      svg,
      activeZone,
      svgEl,
      timeline,
      sceneData,
      syncClock,
      audioDuration,
      totalDuration,
      state,
      sfx(type) {
        if (!state.isPlaying || state.isSeeking || audio.muted) return;
        const now = state.currentTime;
        if (Math.abs(now - state.lastSfxStamp) < 0.05) return;
        state.lastSfxStamp = now;
        sfx.play(type);
      },
      selectQuizOption(opt) {
        if (!state.interactiveQuizEnabled || state.quizAnswered) return;
        if (quizPause && state.currentTime >= quizPause.answer_start - 0.05) return;
        if (state.quizAutoTimer) {
          clearTimeout(state.quizAutoTimer);
          state.quizAutoTimer = null;
        }
        state.selectedQuizOption = opt;
        state.quizAnswered = true;
        state.isWaitingQuizAnswer = false;
        sfx.ensure();
        if (!audio.muted) {
          sfx.play(opt === correctOption ? "correct" : "cross");
        }
        if (typeof sceneHooks?.onQuizSelect === "function") {
          sceneHooks.onQuizSelect(opt, state.currentTime);
        }
        if (quizPause) {
          state.quizAutoTimer = setTimeout(() => {
            state.quizAutoTimer = null;
            seekTo(Math.max(quizPause.start, quizPause.answer_start - 0.25), { preserveQuiz: true });
            play();
          }, 850);
        }
      },
      skipQuiz() {
        if (state.quizAutoTimer) {
          clearTimeout(state.quizAutoTimer);
          state.quizAutoTimer = null;
        }
        state.isWaitingQuizAnswer = false;
        state.quizAnswered = true;
        if (quizPause) {
          seekTo(Math.max(quizPause.start, quizPause.answer_start - 0.25), { preserveQuiz: true });
          play();
        }
      },
      replay() {
        if (state.quizAutoTimer) {
          clearTimeout(state.quizAutoTimer);
          state.quizAutoTimer = null;
        }
        state.isWaitingQuizAnswer = false;
        state.quizAnswered = false;
        state.selectedQuizOption = null;
        if (typeof sceneHooks?.onReset === "function") sceneHooks.onReset();
        seekTo(0);
        play();
      },
    };

    const sceneHooks = useCustomLesson
      ? customModule.build(masterTl, timeline, ctx, sceneData) || {}
      : useV10Engine
      ? window.SkolAceV10Engine.build(masterTl, sceneData, timeline, ctx) || {}
      : useDataDriven
      ? window.SkolAceSceneEngine.build(masterTl, sceneData, timeline, ctx) || {}
      : sceneModule.build(masterTl, timeline, ctx) || {};
    const isMathEpisode =
      String(timeline.subtes || matchedManifestItem?.subtes || "").toUpperCase() === "PK" ||
      Boolean(playerShell?.classList.contains("ly-math-quiz-mode"));
    if (playerShell && !isMathEpisode) playerShell.classList.remove("ly-has-stages");
    masterTl.to({}, { duration: 0.01 }, totalDuration);
    masterTl.progress(0).pause();

    function initAnalyserIfPossible() {
      if (previewOnly || state.mediaSourceInit) return;
      state.mediaSourceInit = true;
      try {
        const ac = sfx.ensure();
        if (!ac) return;
        const src = ac.createMediaElementSource(audio);
        const analyser = ac.createAnalyser();
        analyser.fftSize = 64;
        src.connect(analyser);
        analyser.connect(ac.destination);
        state.analyser = analyser;
        state.analyserData = new Uint8Array(analyser.frequencyBinCount);
      } catch {
        state.analyser = null;
      }
    }

    function updateVoicePulse(t) {
      if (!state.isPlaying || (!previewOnly && state.inPostAudioHold) || t >= audioDuration || audio.muted) {
        voiceBars.forEach((b) => (b.style.height = "4px"));
        return;
      }
      let energy = 0;
      if (state.analyser && state.analyserData) {
        state.analyser.getByteFrequencyData(state.analyserData);
        let sum = 0;
        for (let i = 1; i < 10; i++) sum += state.analyserData[i];
        energy = sum / (9 * 255);
      }
      if (energy < 0.02) {
        const speaking = (timeline.sentences || []).some((s) =>
          s.words.some((w) => t >= w.start && t <= w.end)
        );
        energy = speaking ? 0.45 + 0.35 * Math.abs(Math.sin(t * 14.0)) : 0.05;
      }
      const h1 = 4 + Math.round(energy * 10);
      const h2 = 4 + Math.round(Math.min(1, energy * 1.25) * 11);
      const h3 = 4 + Math.round(energy * 8);
      if (voiceBars[0]) voiceBars[0].style.height = `${h1}px`;
      if (voiceBars[1]) voiceBars[1].style.height = `${h2}px`;
      if (voiceBars[2]) voiceBars[2].style.height = `${h3}px`;
    }

    function updateUI(t) {
      const pct = Math.max(0, Math.min(100, (t / totalDuration) * 100));
      if (timelineFill) timelineFill.style.width = `${pct}%`;
      if (timelineThumb) timelineThumb.style.left = `${pct}%`;
      if (timeReadout) timeReadout.textContent = `${formatTime(t)} / ${formatTime(totalDuration)}`;

      const mods = timeline.modules || {};
      let activeMod = "A";
      if (mods.C && t >= mods.C.start - 0.5) activeMod = "C";
      else if (mods.B && t >= mods.B.start - 0.5) activeMod = "B";
      chapterPills.forEach((pill) => {
        pill.classList.toggle("active", pill.dataset.chapter === activeMod);
      });

      for (let i = 0; i < sentenceChips.length; i++) {
        const { btn, sent } = sentenceChips[i];
        const active = t >= sent.start - 0.08 && t <= sent.end + 0.25;
        btn.classList.toggle("active", active);
      }

      updateSubtitle(t);
      updateVoicePulse(t);
    }

    /* Fullscreen + Mobile Auto-Hide Controls (750ms delay) + Force-Hide Swipe */
    function isFullscreenActive() {
      return Boolean(
        document.fullscreenElement === playerShell ||
          (playerShell && playerShell.classList.contains("is-pseudo-fullscreen"))
      );
    }

    function isMobileViewport() {
      return Boolean(window.matchMedia?.("(max-width: 640px), (max-height: 480px)")?.matches);
    }

    function shouldAutoHideControls() {
      return isFullscreenActive() || isMobileViewport();
    }

    function applyControlsVisibility() {
      if (!playerShell) return;
      if (state.controlsForceHidden) {
        if (state.controlsHideTimer) {
          clearTimeout(state.controlsHideTimer);
          state.controlsHideTimer = null;
        }
        playerShell.classList.add("is-controls-hidden");
      } else {
        playerShell.classList.remove("is-controls-hidden");
      }
    }

    function showControls() {
      if (!playerShell || state.controlsForceHidden) return;
      playerShell.classList.remove("is-controls-hidden");
      scheduleControlsHide();
    }

    function scheduleControlsHide() {
      if (state.controlsHideTimer) {
        clearTimeout(state.controlsHideTimer);
        state.controlsHideTimer = null;
      }
      if (!playerShell) return;
      if (state.controlsForceHidden) {
        playerShell.classList.add("is-controls-hidden");
        return;
      }
      if (!shouldAutoHideControls()) {
        playerShell.classList.remove("is-controls-hidden");
        return;
      }
      if (
        !state.isPlaying ||
        state.isWaitingQuizAnswer ||
        state.isSettingsOpen ||
        state.isPointerOverControls ||
        state.isTouchActive
      ) {
        playerShell.classList.remove("is-controls-hidden");
        return;
      }
      state.controlsHideTimer = setTimeout(() => {
        if (
          !state.controlsForceHidden &&
          shouldAutoHideControls() &&
          state.isPlaying &&
          !state.isWaitingQuizAnswer &&
          !state.isSettingsOpen &&
          !state.isPointerOverControls &&
          !state.isTouchActive
        ) {
          playerShell.classList.add("is-controls-hidden");
        }
      }, CONTROLS_HIDE_DELAY_MS);
    }

    function showFullscreenControls() {
      showControls();
    }

    function scheduleFullscreenControlsHide() {
      scheduleControlsHide();
    }

    function syncFullscreenButtonUI() {
      if (!btnFullscreen) return;
      const fs = isFullscreenActive();
      btnFullscreen.textContent = fs ? "✕" : "⛶";
      btnFullscreen.setAttribute("aria-label", fs ? "Keluar Layar Penuh" : "Layar Penuh");
      if (!fs) {
        state.controlsForceHidden = false;
        playerShell?.classList.remove("is-controls-hidden");
        document.body.classList.remove("sp-no-scroll");
      } else {
        scheduleControlsHide();
      }
      requestAnimationFrame(updateStageScale);
    }

    async function toggleFullscreen() {
      if (!playerShell) return;
      if (!isFullscreenActive()) {
        let enteredNative = false;
        if (typeof playerShell.requestFullscreen === "function") {
          try {
            await playerShell.requestFullscreen();
            enteredNative = document.fullscreenElement === playerShell;
          } catch {
            enteredNative = false;
          }
        }
        if (!enteredNative) {
          playerShell.classList.add("is-pseudo-fullscreen");
          document.body.classList.add("sp-no-scroll");
        }
        const isTouch =
          window.matchMedia?.("(pointer: coarse)")?.matches ||
          "ontouchstart" in window ||
          navigator.maxTouchPoints > 0;
        if (isTouch) {
          try {
            screen.orientation?.lock?.("landscape")?.catch?.(() => {});
          } catch {
            // Ignore unsupported orientation lock
          }
        }
      } else {
        if (document.fullscreenElement) {
          try {
            await document.exitFullscreen();
          } catch {
            // Ignore
          }
        }
        playerShell.classList.remove("is-pseudo-fullscreen");
        document.body.classList.remove("sp-no-scroll");
        try {
          screen.orientation?.unlock?.();
        } catch {
          // Ignore
        }
      }
      syncFullscreenButtonUI();
    }

    document.addEventListener("fullscreenchange", () => {
      if (document.fullscreenElement !== playerShell) {
        playerShell?.classList.remove("is-pseudo-fullscreen");
        document.body.classList.remove("sp-no-scroll");
      }
      syncFullscreenButtonUI();
    });

    if (controlsBar) {
      controlsBar.addEventListener("pointerenter", () => {
        state.isPointerOverControls = true;
        if (!state.controlsForceHidden) showControls();
      });
      controlsBar.addEventListener("pointerleave", () => {
        state.isPointerOverControls = false;
        scheduleControlsHide();
      });
    }

    if (playerShell) {
      ["mousemove", "pointerdown"].forEach((evt) => {
        playerShell.addEventListener(
          evt,
          () => {
            if (!state.controlsForceHidden && shouldAutoHideControls()) showControls();
          },
          { passive: true }
        );
      });
    }

    function setPlayingUI(playing) {
      state.isPlaying = playing;
      if (iconPlay) iconPlay.textContent = playing ? "❚❚" : "▶";
      const hideHero = playing || state.currentTime > 0.1;
      if (playHero) playHero.classList.toggle("hidden", hideHero);
      if (!playing) {
        state.controlsForceHidden = false;
      }
      scheduleControlsHide();
    }

    async function play() {
      sfx.ensure();
      initAnalyserIfPossible();
      if (state.quizAutoTimer) {
        clearTimeout(state.quizAutoTimer);
        state.quizAutoTimer = null;
      }
      state.isWaitingQuizAnswer = false;
      state.controlsForceHidden = false;
      if (state.currentTime >= totalDuration - 0.05) {
        seekTo(0);
      }
      audio.playbackRate = state.playbackRate;
      state.lastPlaybackTime = state.currentTime;
      setPlayingUI(true);
      if (!previewOnly && state.currentTime < audioDuration) {
        state.inPostAudioHold = false;
        if (audio.preload === "none") audio.preload = "metadata";
        await ensureSeekableAudioForLocalDev();
        audio.currentTime = Math.min(state.currentTime, Math.max(0, audioDuration - 0.02));
        try {
          await audio.play();
        } catch (err) {
          console.warn("Audio playback blocked:", err);
        }
      } else {
        state.inPostAudioHold = true;
      }
    }

    function pause() {
      if (!previewOnly) audio.pause();
      setPlayingUI(false);
      updateVoicePulse(state.currentTime);
    }

    function togglePlay() {
      if (state.isPlaying) pause();
      else play();
    }

    function seekTo(targetSec, opts = {}) {
      const clamped = Math.max(0, Math.min(totalDuration, targetSec));
      if (state.quizAutoTimer) {
        clearTimeout(state.quizAutoTimer);
        state.quizAutoTimer = null;
      }
      state.isSeeking = true;
      state.currentTime = clamped;
      state.lastPlaybackTime = clamped;

      if (!opts.preserveQuiz && quizPause && clamped < quizPause.start - 0.05) {
        state.isWaitingQuizAnswer = false;
        state.quizAnswered = false;
        state.selectedQuizOption = null;
        if (typeof sceneHooks?.onReset === "function") sceneHooks.onReset();
      } else if (!opts.preserveQuiz && quizPause && clamped >= quizPause.answer_start) {
        state.isWaitingQuizAnswer = false;
      }

      if (!previewOnly && clamped < audioDuration - 0.02) {
        state.inPostAudioHold = false;
        if (mediaBaseUrl && clamped > 0 && audio.preload === "none") {
          audio.preload = "metadata";
        }
        if (audio.readyState >= 1) {
          audio.currentTime = clamped;
        } else if (clamped > 0 && (state.isPlaying || usingBlobUrl || mediaBaseUrl)) {
          audio.addEventListener(
            "loadedmetadata",
            () => {
              if (!state.isPlaying && Math.abs(state.currentTime - clamped) < 0.1) {
                audio.currentTime = clamped;
              }
            },
            { once: true }
          );
          ensureSeekableAudioForLocalDev();
        } else if (clamped > 0 && !mediaBaseUrl) {
          ensureSeekableAudioForLocalDev();
        }
      } else {
        state.inPostAudioHold = true;
        if (!previewOnly) audio.pause();
      }
      masterTl.time(clamped);
      if (typeof sceneHooks?.onTick === "function") sceneHooks.onTick(clamped);
      if (playHero) playHero.classList.toggle("hidden", state.isPlaying || clamped > 0.1);
      updateUI(clamped);
      requestAnimationFrame(() => {
        state.isSeeking = false;
      });
    }

    function stepSeek(deltaSec) {
      const wasWaitingQuiz = state.isWaitingQuizAnswer;
      const target = state.currentTime + deltaSec;
      seekTo(target);
      if (deltaSec > 0 && wasWaitingQuiz) {
        state.isWaitingQuizAnswer = false;
        play();
      }
    }

    // 60 FPS GSAP Master Ticker
    gsap.ticker.add((_time, deltaTime) => {
      if (!state.isPlaying) return;

      const prevT = state.lastPlaybackTime;

      if (!previewOnly && !state.inPostAudioHold) {
        if (audio.ended || audio.currentTime >= audioDuration) {
          state.inPostAudioHold = true;
          state.currentTime = audioDuration;
        } else {
          state.currentTime = audio.currentTime;
        }
      } else {
        const rate = previewOnly ? state.playbackRate : audio.playbackRate || 1;
        const dt = Math.min(0.1, (deltaTime || 16.67) / 1000) * rate;
        state.currentTime = Math.min(totalDuration, state.currentTime + dt);
        if (state.currentTime >= totalDuration) {
          masterTl.time(totalDuration);
          if (typeof sceneHooks?.onTick === "function") sceneHooks.onTick(totalDuration);
          updateUI(totalDuration);
          pause();
          return;
        }
      }

      // Interactive Quiz Auto-Pause check at quiz_pause.start
      if (
        quizPause &&
        state.interactiveQuizEnabled &&
        !state.isSeeking &&
        !state.quizAnswered &&
        !state.isWaitingQuizAnswer &&
        prevT < quizPause.start &&
        state.currentTime >= quizPause.start &&
        state.currentTime < quizPause.answer_start - 0.15
      ) {
        state.currentTime = quizPause.start;
        state.lastPlaybackTime = quizPause.start;
        if (!previewOnly) audio.currentTime = quizPause.start;
        state.isWaitingQuizAnswer = true;
        masterTl.time(quizPause.start);
        pause();
        if (typeof sceneHooks?.onTick === "function") sceneHooks.onTick(quizPause.start);
        updateUI(quizPause.start);
        return;
      }

      state.lastPlaybackTime = state.currentTime;
      masterTl.time(state.currentTime);
      if (typeof sceneHooks?.onTick === "function") sceneHooks.onTick(state.currentTime);
      updateUI(state.currentTime);
    });

    function triggerTapFeedback(playing) {
      if (!tapFeedback) return;
      if (tapFeedbackIcon) tapFeedbackIcon.textContent = playing ? "▶" : "❚❚";
      tapFeedback.classList.remove("is-animating");
      void tapFeedback.offsetWidth;
      tapFeedback.classList.add("is-animating");
    }

    // Event bindings
    playHero?.addEventListener("click", togglePlay);
    playHero?.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        togglePlay();
      }
    });

    // Tap/click stage viewport to toggle Play/Pause (ignoring interactive overlays)
    stageViewport?.addEventListener("click", (e) => {
      if (state.suppressNextStageClick) {
        state.suppressNextStageClick = false;
        return;
      }
      if (
        e.target.closest(
          "button, a, input, select, textarea, .quiz-option-card, .quiz-skip-btn, .quiz-wait-bar, #end-replay-btn, .sp-controls-bar, .sp-settings-panel, .sp-settings-backdrop, .sp-play-overlay"
        )
      ) {
        return;
      }
      const nextPlaying = !state.isPlaying;
      togglePlay();
      triggerTapFeedback(nextPlaying);
    });

    // Swipe-down / Swipe-up touch gestures on stage & controls bar
    let swipeActive = false;
    let swipeStartX = 0;
    let swipeStartY = 0;
    let swipeLastX = 0;
    let swipeLastY = 0;
    let suppressClickTimer = null;

    function onGestureTouchStart(e) {
      state.isTouchActive = true;
      if (state.controlsHideTimer) {
        clearTimeout(state.controlsHideTimer);
        state.controlsHideTimer = null;
      }
      if (
        state.isSettingsOpen ||
        e.target.closest(".timeline-row, .sp-volume-slider, .sp-speed-slider")
      ) {
        swipeActive = false;
        return;
      }
      const touch = e.touches && e.touches[0];
      if (!touch) return;
      swipeActive = true;
      swipeStartX = swipeLastX = touch.clientX;
      swipeStartY = swipeLastY = touch.clientY;
    }

    function onGestureTouchMove(e) {
      if (!swipeActive) return;
      const touch = e.touches && e.touches[0];
      if (!touch) return;
      swipeLastX = touch.clientX;
      swipeLastY = touch.clientY;
    }

    function onGestureTouchEnd() {
      state.isTouchActive = false;
      if (swipeActive) {
        swipeActive = false;
        const dx = swipeLastX - swipeStartX;
        const dy = swipeLastY - swipeStartY;
        if (Math.abs(dy) > 15) {
          state.suppressNextStageClick = true;
          clearTimeout(suppressClickTimer);
          suppressClickTimer = setTimeout(() => {
            state.suppressNextStageClick = false;
          }, 350);
        }
        if (dy >= 32 && Math.abs(dy) > Math.abs(dx) * 1.2) {
          state.controlsForceHidden = true;
          applyControlsVisibility();
          return;
        }
        if (dy <= -28 && Math.abs(dy) > Math.abs(dx) * 1.2) {
          state.controlsForceHidden = false;
          showControls();
          return;
        }
      }
      scheduleControlsHide();
    }

    [stageViewport, controlsBar].forEach((el) => {
      if (!el) return;
      el.addEventListener("touchstart", onGestureTouchStart, { passive: true });
      el.addEventListener("touchmove", onGestureTouchMove, { passive: true });
      el.addEventListener("touchend", onGestureTouchEnd, { passive: true });
      el.addEventListener("touchcancel", onGestureTouchEnd, { passive: true });
    });
    btnPlay?.addEventListener("click", togglePlay);
    btnRewind?.addEventListener("click", () => stepSeek(-5));
    btnForward?.addEventListener("click", () => stepSeek(5));

    function syncMuteUI() {
      const muted = audio.muted || audio.volume === 0;
      if (btnMute) btnMute.textContent = muted ? "🔇" : "🔊";
      sfx.enabled = !muted;
    }

    btnMute?.addEventListener("click", () => {
      audio.muted = !audio.muted;
      if (!audio.muted && audio.volume === 0) {
        audio.volume = 0.8;
        if (volumeSlider) volumeSlider.value = "0.8";
      }
      syncMuteUI();
    });

    volumeSlider?.addEventListener("input", () => {
      const v = Math.max(0, Math.min(1, parseFloat(volumeSlider.value || "1")));
      audio.volume = v;
      audio.muted = v === 0;
      syncMuteUI();
    });

    btnFullscreen?.addEventListener("click", toggleFullscreen);

    // Settings Panel Drill-Down Events
    btnSettings?.addEventListener("click", (e) => {
      e.stopPropagation();
      setSettingsOpen(!state.isSettingsOpen);
    });
    btnSettingsClose?.addEventListener("click", () => setSettingsOpen(false));
    settingsBackdrop?.addEventListener("click", () => setSettingsOpen(false));
    btnSettingsBack?.addEventListener("click", () => setSettingsView("main"));

    setNavSpeed?.addEventListener("click", () => setSettingsView("speed"));
    setNavSubtitle?.addEventListener("click", () => setSettingsView("subtitle"));
    setNavTheme?.addEventListener("click", () => setSettingsView("theme"));
    setToggleQuiz?.addEventListener("click", () => setInteractiveQuiz(!state.interactiveQuizEnabled));

    // Speed sub-menu controls
    btnSpeedDown?.addEventListener("click", () => setSpeed(state.playbackRate - 0.05));
    btnSpeedUp?.addEventListener("click", () => setSpeed(state.playbackRate + 0.05));
    btnSpeedReset?.addEventListener("click", () => setSpeed(1.0));
    speedSlider?.addEventListener("input", () => {
      setSpeed(parseFloat(speedSlider.value || "1"));
    });
    speedPresets.forEach((btn) => {
      btn.addEventListener("click", () => {
        setSpeed(parseFloat(btn.dataset.speed || "1"));
      });
    });

    // Theme sub-menu controls
    themeCards.forEach((card) => {
      card.addEventListener("click", () => {
        setTheme(card.dataset.themeOpt || "light");
      });
    });

    // Subtitle sub-menu controls
    subOptEnabled?.addEventListener("click", () => setCcEnabled(!state.ccEnabled));
    subOptHighlight?.addEventListener("click", () => setSubPref("highlightActiveWord", !subPrefs.highlightActiveWord));
    subSizeBtns.forEach((btn) => {
      btn.addEventListener("click", () => setSubPref("fontSizeScale", parseFloat(btn.dataset.subSize || "1")));
    });
    subFontBtns.forEach((btn) => {
      btn.addEventListener("click", () => setSubPref("fontFamily", btn.dataset.subFont || "sans"));
    });
    subBgBtns.forEach((btn) => {
      btn.addEventListener("click", () => setSubPref("bgStyle", btn.dataset.subBg || "dark"));
    });
    subOpacityBtns.forEach((btn) => {
      btn.addEventListener("click", () => setSubPref("bgOpacity", parseFloat(btn.dataset.subOpacity || "0.75")));
    });
    subColorBtns.forEach((btn) => {
      btn.addEventListener("click", () => setSubPref("textColor", btn.dataset.subColor || "auto"));
    });
    btnSubReset?.addEventListener("click", resetSubPrefs);

    btnCcToggle?.addEventListener("click", () => {
      setCcEnabled(!state.ccEnabled);
    });

    chapterPills.forEach((pill) => {
      pill.addEventListener("click", () => {
        const ch = pill.dataset.chapter;
        const mod = timeline.modules && timeline.modules[ch];
        if (!mod) return;
        const jump = ch === "A" ? 0 : Math.max(0, mod.start - 1.75);
        seekTo(jump);
        if (!state.isPlaying) play();
      });
    });

    // Scrubbing interaction
    let dragging = false;
    function scrubFromEvent(e) {
      if (!timelineTrack) return;
      const rect = timelineTrack.getBoundingClientRect();
      const clientX = e.touches ? e.touches[0].clientX : e.clientX;
      const ratio = Math.max(0, Math.min(1, (clientX - rect.left) / rect.width));
      seekTo(ratio * totalDuration);
    }

    timelineRow?.addEventListener("mousedown", (e) => {
      dragging = true;
      scrubFromEvent(e);
    });
    window.addEventListener("mousemove", (e) => {
      if (dragging) scrubFromEvent(e);
    });
    window.addEventListener("mouseup", () => {
      dragging = false;
    });
    timelineRow?.addEventListener(
      "touchstart",
      (e) => {
        dragging = true;
        scrubFromEvent(e);
      },
      { passive: true }
    );
    window.addEventListener(
      "touchmove",
      (e) => {
        if (dragging) scrubFromEvent(e);
      },
      { passive: true }
    );
    window.addEventListener("touchend", () => {
      dragging = false;
    });

    // Keyboard shortcuts
    window.addEventListener("keydown", (e) => {
      const target = e.target;
      if (
        target &&
        (target.tagName === "INPUT" ||
          target.tagName === "TEXTAREA" ||
          target.tagName === "SELECT" ||
          target.isContentEditable)
      ) {
        return;
      }

      const activeEl = document.activeElement;
      const focusRelevant =
        !activeEl ||
        activeEl === document.body ||
        (playerShell && playerShell.contains(activeEl));
      if (!focusRelevant) return;

      if (e.key === "Escape") {
        if (state.isSettingsOpen) {
          setSettingsOpen(false);
          return;
        }
        if (playerShell && playerShell.classList.contains("is-pseudo-fullscreen")) {
          toggleFullscreen();
          return;
        }
      }

      if (e.code === "Space" && (!target || target.tagName !== "BUTTON")) {
        e.preventDefault();
        togglePlay();
      } else if (e.key === "k" || e.key === "K") {
        e.preventDefault();
        togglePlay();
      } else if (e.code === "ArrowLeft") {
        e.preventDefault();
        stepSeek(-5);
      } else if (e.code === "ArrowRight") {
        e.preventDefault();
        stepSeek(5);
      } else if (e.key === "c" || e.key === "C") {
        e.preventDefault();
        setCcEnabled(!state.ccEnabled);
      } else if (e.key === "f" || e.key === "F") {
        e.preventDefault();
        toggleFullscreen();
      } else if (e.key === "[") {
        e.preventDefault();
        setSpeed(state.playbackRate - 0.05);
      } else if (e.key === "]") {
        e.preventDefault();
        setSpeed(state.playbackRate + 0.05);
      }

      if (isFullscreenActive()) showFullscreenControls();
    });

    function setInteractiveQuiz(enabled) {
      state.interactiveQuizEnabled = Boolean(enabled);
      try {
        localStorage.setItem("skolace_interactive_quiz", String(state.interactiveQuizEnabled));
      } catch {
        // Ignore storage errors
      }
      syncQuizToggleUI();
      if (!state.interactiveQuizEnabled && state.isWaitingQuizAnswer) {
        state.isWaitingQuizAnswer = false;
        play();
      } else if (typeof sceneHooks?.onTick === "function") {
        sceneHooks.onTick(state.currentTime);
      }
    }

    // Initial UI render at t = 0
    if (typeof sceneHooks?.onTick === "function") sceneHooks.onTick(0);
    updateUI(0);
    updateStageScale();

    // Expose debug & integration handle
    const rendererMode = useCustomLesson
      ? "custom_v10"
      : useV10Engine
      ? "v10_json"
      : useDataDriven
      ? "data_v7"
      : "legacy";
    const playerApi = {
      timeline,
      sceneData,
      syncClock,
      useCustomLesson,
      useV10Engine,
      rendererMode,
      previewOnly,
      masterTl,
      seekTo,
      stepSeek,
      play,
      pause,
      setTheme,
      setInteractiveQuiz,
      setCcEnabled,
      setSpeed,
      setSettingsOpen,
      setSettingsView,
      setSubPref,
      resetSubPrefs,
      getSubPrefs: () => ({ ...subPrefs }),
      toggleFullscreen,
      updateStageScale,
      autoFit: () => sceneHooks?.autoFit?.(),
      skipQuiz: () => ctx.skipQuiz(),
      getState: () => ({ ...state }),
    };
    window.__SKOLACE_PLAYER__ = playerApi;
    window.__skolacePlayer = playerApi;
  }

  document.addEventListener("DOMContentLoaded", () => {
    initPlayer().catch((err) => {
      console.error(err);
      const title = document.getElementById("lesson-title");
      if (title) title.textContent = `Error: ${err.message}`;
    });
  });
})();

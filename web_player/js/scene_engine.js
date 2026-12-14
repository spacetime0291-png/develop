/**
 * SkolAce Data-Driven Scene Engine
 * Reads scene.json and orchestrates Hybrid SVG + HTML Flexbox templates onto the 1280x720 Virtual Stage.
 */

(function () {
  "use strict";

  function build(masterTl, sceneData, timeline, ctx) {
    const templates = window.SkolAceTemplates;
    if (!templates) {
      throw new Error("SkolAceTemplates belum dimuat.");
    }

    const { svgEl, htmlEl, autoFitSvgBoxes, fitOverflowingContainers, renderers } = templates;
    const { svg, activeZone } = ctx;
    const quizOverlay = document.getElementById("quiz-overlay");

    svg.innerHTML = "";
    if (activeZone) activeZone.innerHTML = "";

    const cameraRig = svgEl("g", { id: "camera-rig" });
    gsap.set(cameraRig, { transformOrigin: "640px 360px", scale: 1, x: 0, y: 0 });
    svg.appendChild(cameraRig);

    // Persistent Top-Left Badge (Top Safe Zone y: 0..64)
    const badgeGrp = svgEl("g", { id: "top-badge", "data-autofit": "1", "data-pad-left": "34" });
    badgeGrp.appendChild(
      svgEl("rect", {
        x: 44,
        y: 14,
        width: 300,
        height: 44,
        rx: 22,
        "data-autofit-rect": "1",
        "data-pill": "1",
        fill: "var(--v-surface)",
        stroke: "var(--v-border)",
        "stroke-width": 1.5,
      })
    );
    badgeGrp.appendChild(svgEl("circle", { cx: 66, cy: 36, r: 5.5, fill: "var(--v-accent)" }));
    badgeGrp.appendChild(
      svgEl(
        "text",
        { x: 84, y: 42, "font-size": 19, "font-weight": 800, fill: "var(--v-ink)" },
        sceneData.badge_text || `${sceneData.subtes || "UTBK"} • ${sceneData.judul || sceneData.episode_id || sceneData.subbab_id}`
      )
    );
    gsap.set(badgeGrp, { autoAlpha: 0 });
    svg.appendChild(badgeGrp);
    masterTl.to(badgeGrp, { autoAlpha: 1, duration: 0.35, ease: "power2.out" }, 0.04);

    const tickCallbacks = [];
    const scenes = Array.isArray(sceneData.scenes) ? sceneData.scenes : [];

    scenes.forEach((scene, idx) => {
      const renderer = renderers[scene.template];
      if (typeof renderer !== "function") {
        console.warn(`Template '${scene.template}' tidak dikenal untuk scene '${scene.id}'.`);
        return;
      }

      const isRootLayer = scene.template === "chapter_stinger" || scene.template === "end_card";
      const sGroup = svgEl("g", {
        id: `svg-${scene.id || idx}`,
        class: `sp-svg-scene sp-svg-${scene.template}`,
      });
      gsap.set(sGroup, { autoAlpha: 0 });
      (isRootLayer ? svg : cameraRig).appendChild(sGroup);

      const hLayer = htmlEl("div", {
        id: `html-${scene.id || idx}`,
        class: `sp-scene-layer sp-tpl-${scene.template}`,
      });
      gsap.set(hLayer, { autoAlpha: 0 });
      if (activeZone) activeZone.appendChild(hLayer);

      const tStart = Number(scene.start || 0);
      const tEnd = Number(scene.end || tStart + 3);

      // Enter transition
      if (idx === 0 && tStart <= 0.05) {
        masterTl.set([sGroup, hLayer], { autoAlpha: 1 }, 0);
      } else {
        masterTl.to([sGroup, hLayer], { autoAlpha: 1, duration: 0.28, ease: "power2.out" }, tStart);
      }

      // Badge visibility around chapter_stinger & end_card
      if (scene.template === "chapter_stinger") {
        masterTl.to(badgeGrp, { autoAlpha: 0, duration: 0.22 }, Math.max(0, tStart - 0.1));
        masterTl.to(badgeGrp, { autoAlpha: 1, duration: 0.25 }, tEnd - 0.05);
      } else if (scene.template === "end_card") {
        masterTl.to(badgeGrp, { autoAlpha: 0, duration: 0.28 }, Math.max(0, tStart - 0.2));
      }

      // Gentle breathing camera on illustrative SVG scenes (kept tight so bounds stay within active zone)
      if (!isRootLayer && ["story_flow", "bridge_diagram", "balance_scale", "target_scope"].includes(scene.template)) {
        const mid = tStart + (tEnd - tStart) * 0.5;
        masterTl
          .to(cameraRig, { scale: 1.02, duration: Math.max(0.8, (tEnd - tStart) * 0.45), ease: "sine.inOut" }, tStart + 0.2)
          .to(cameraRig, { scale: 1.0, duration: Math.max(0.8, (tEnd - tStart) * 0.45), ease: "sine.inOut" }, mid);
      }

      const tickFn = renderer(scene, sGroup, hLayer, masterTl, ctx);
      if (typeof tickFn === "function") {
        tickCallbacks.push({ scene, fn: tickFn });
      }

      // Exit transition (keep end_card visible to end)
      if (scene.template !== "end_card") {
        const exitAt = Math.max(tStart + 0.15, tEnd - 0.28);
        masterTl.to([sGroup, hLayer], { autoAlpha: 0, duration: 0.26, ease: "power2.in" }, exitAt);
      }
    });

    function runAutoFit() {
      const virtualStage = document.getElementById("virtual-stage");
      autoFitSvgBoxes(virtualStage || svg);
      if (activeZone) fitOverflowingContainers(activeZone);
      if (quizOverlay) fitOverflowingContainers(quizOverlay);
    }

    runAutoFit();
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(() => {
        requestAnimationFrame(runAutoFit);
      });
    }

    function onTick(t) {
      for (let i = 0; i < tickCallbacks.length; i++) {
        tickCallbacks[i].fn(t);
      }
    }

    return {
      onTick,
      onQuizSelect() {
        onTick(ctx.state.currentTime);
      },
      onReset() {
        document.querySelectorAll("#quiz-overlay .quiz-option-card").forEach((el) => {
          el.classList.remove("is-shaking");
        });
        onTick(ctx.state.currentTime);
      },
      autoFit: runAutoFit,
    };
  }

  window.SkolAceSceneEngine = { build };
})();

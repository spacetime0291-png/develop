/**
 * SkolAce V10 SVG Pack: Metaphor (8 props — style: "duotone_object")
 * Zero hardcoded hex colors — 100% var(--v-*) CSS tokens.
 */
(function (root) {
  "use strict";

  const Reg = root.SkolAceV10SvgRegistry || (typeof require === "function" ? require("./svg_registry.js") : null);
  if (!Reg) throw new Error("SkolAceV10SvgRegistry must be loaded before pack_metaphor.js");
  const { wrapSvg, escapeXml } = Reg.helpers;

  const PACK = "metaphor";
  const STYLE = "duotone_object";

  const PROPS = [
    {
      id: "mt_ear_vs_eye",
      pack: PACK,
      style: STYLE,
      roles: ["hook", "contrast", "icon"],
      tags: ["kata_baku", "serapan", "lafal", "ejaan", "umum"],
      viewBox: "0 0 420 240",
      parts: ["ear_contour", "sound_waves", "divider", "eye_contour", "pupil_lens"],
      render(params = {}) {
        const vs = escapeXml(params.vs_symbol || "≠");
        return wrapSvg(this, `
          <g data-part="ear_contour">
            <rect x="24" y="34" width="152" height="172" rx="22" fill="var(--v-danger-bg)" fill-opacity="0.38" stroke="var(--v-danger)" stroke-width="2.4" />
            <path class="sp-v10-draw" d="M88 64 C56 64 48 104 66 128 C76 141 74 162 94 162 C110 162 114 146 108 134 C102 122 114 112 114 96 C114 74 102 64 88 64 Z"
              fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.8" stroke-linecap="round" />
            <path d="M88 86 C74 86 72 108 84 118" fill="none" stroke="var(--v-danger)" stroke-width="2.6" stroke-linecap="round" />
          </g>
          <g data-part="sound_waves">
            <path class="sp-v10-draw" d="M132 86 Q146 112 132 138" fill="none" stroke="var(--v-danger)" stroke-width="3" stroke-linecap="round" />
            <path class="sp-v10-draw" d="M148 72 Q166 112 148 152" fill="none" stroke="var(--v-danger)" stroke-width="2.6" stroke-linecap="round" />
          </g>
          <g data-part="divider">
            <line class="sp-v10-draw" x1="210" y1="30" x2="210" y2="210" stroke="var(--v-border)" stroke-width="2.6" stroke-dasharray="6 6" />
            <circle cx="210" cy="120" r="22" fill="var(--v-mark-bg)" stroke="var(--v-danger)" stroke-width="2.4" />
            <text x="210" y="128" text-anchor="middle" font-size="22" font-weight="800" fill="var(--v-mark-ink)">${vs}</text>
          </g>
          <g data-part="eye_contour">
            <rect x="244" y="34" width="152" height="172" rx="22" fill="var(--v-correct-bg)" fill-opacity="0.38" stroke="var(--v-correct)" stroke-width="2.4" />
            <path class="sp-v10-draw" d="M262 120 Q320 68 378 120 Q320 172 262 120 Z"
              fill="var(--v-surface)" stroke="var(--v-accent)" stroke-width="2.8" stroke-linejoin="round" />
          </g>
          <g data-part="pupil_lens">
            <circle cx="320" cy="120" r="20" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.6" />
            <circle cx="320" cy="120" r="8" fill="var(--v-correct)" />
            <circle cx="326" cy="114" r="3" fill="var(--v-surface)" />
          </g>
        `, params);
      },
    },

    {
      id: "mt_balance_scale",
      pack: PACK,
      style: STYLE,
      roles: ["contrast", "hook", "quiz", "icon"],
      tags: ["kata_baku", "kalimat", "logika", "perbandingan", "umum"],
      viewBox: "0 0 420 240",
      parts: ["pillar", "beam", "pan_left", "pan_right", "fulcrum"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="pillar">
            <rect x="148" y="196" width="124" height="20" rx="10" fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.6" />
            <line class="sp-v10-draw" x1="210" y1="48" x2="210" y2="196" stroke="var(--v-ink)" stroke-width="4" stroke-linecap="round" />
          </g>
          <g data-part="beam">
            <line class="sp-v10-draw" x1="88" y1="74" x2="332" y2="96" stroke="var(--v-accent)" stroke-width="4.2" stroke-linecap="round" />
          </g>
          <g data-part="pan_left">
            <path d="M88 74 L60 132 H116 Z" fill="none" stroke="var(--v-danger)" stroke-width="2.2" stroke-linejoin="round" />
            <path class="sp-v10-draw" d="M52 132 H124 A24 24 0 0 1 52 132 Z"
              fill="var(--v-danger-bg)" stroke="var(--v-danger)" stroke-width="2.6" stroke-linejoin="round" />
            <circle cx="88" cy="116" r="11" fill="var(--v-danger)" fill-opacity="0.22" stroke="var(--v-danger)" stroke-width="2" />
          </g>
          <g data-part="pan_right">
            <path d="M332 96 L304 154 H360 Z" fill="none" stroke="var(--v-correct)" stroke-width="2.2" stroke-linejoin="round" />
            <path class="sp-v10-draw" d="M296 154 H368 A24 24 0 0 1 296 154 Z"
              fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.6" stroke-linejoin="round" />
            <path class="sp-v10-draw" d="M324 138 L330 144 L342 131" fill="none" stroke="var(--v-correct)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" />
          </g>
          <g data-part="fulcrum">
            <polygon points="196,98 224,98 210,74" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.4" stroke-linejoin="round" />
            <circle cx="210" cy="84" r="7" fill="var(--v-accent)" />
          </g>
        `, params);
      },
    },

    {
      id: "mt_twin_islands_bridge",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "contrast", "hook", "icon"],
      tags: ["konjungsi", "koherensi", "paragraf", "kalimat", "imbuhan"],
      viewBox: "0 0 420 240",
      parts: ["water_waves", "island_left", "island_right", "bridge_deck", "keystone"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="water_waves">
            <path class="sp-v10-draw" d="M24 188 Q64 176 104 188 T184 188 T264 188 T344 188 T396 188"
              fill="none" stroke="var(--v-accent)" stroke-opacity="0.45" stroke-width="2.6" stroke-linecap="round" />
            <path class="sp-v10-draw" d="M44 206 Q84 196 124 206 T204 206 T284 206 T376 206"
              fill="none" stroke="var(--v-border)" stroke-width="2.4" stroke-linecap="round" />
          </g>
          <g data-part="island_left">
            <path class="sp-v10-draw" d="M32 178 C36 126, 134 126, 146 178 Z"
              fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.6" stroke-linejoin="round" />
            <circle cx="72" cy="116" r="16" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.2" />
            <line x1="72" y1="132" x2="72" y2="146" stroke="var(--v-ink)" stroke-width="2.4" />
          </g>
          <g data-part="island_right">
            <path class="sp-v10-draw" d="M274 178 C286 126, 384 126, 388 178 Z"
              fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.6" stroke-linejoin="round" />
            <circle cx="348" cy="116" r="16" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.2" />
            <line x1="348" y1="132" x2="348" y2="146" stroke="var(--v-ink)" stroke-width="2.4" />
          </g>
          <g data-part="bridge_deck">
            <path class="sp-v10-draw" d="M116 146 Q210 74 304 146" fill="none" stroke="var(--v-accent)" stroke-width="5.5" stroke-linecap="round" />
            <path d="M126 146 Q210 92 294 146" fill="none" stroke="var(--v-correct)" stroke-width="2.4" stroke-dasharray="6 5" />
          </g>
          <g data-part="keystone">
            <rect x="190" y="88" width="40" height="32" rx="10" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.6" />
            <path class="sp-v10-draw" d="M201 104 L208 111 L220 97" fill="none" stroke="var(--v-correct)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "mt_radar_compass",
      pack: PACK,
      style: STYLE,
      roles: ["contrast", "hook", "quiz", "icon"],
      tags: ["jebakan", "kata_baku", "logika", "umum"],
      viewBox: "0 0 420 240",
      parts: ["rings", "sweep_beam", "needle", "blip_danger", "blip_safe"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="rings">
            <circle cx="210" cy="120" r="92" fill="var(--v-surface-alt)" fill-opacity="0.55" stroke="var(--v-border)" stroke-width="2.4" />
            <circle class="sp-v10-draw" cx="210" cy="120" r="64" fill="none" stroke="var(--v-accent)" stroke-opacity="0.45" stroke-width="2.2" stroke-dasharray="6 5" />
            <circle class="sp-v10-draw" cx="210" cy="120" r="34" fill="var(--v-surface)" stroke="var(--v-accent)" stroke-width="2.2" />
            <line x1="112" y1="120" x2="308" y2="120" stroke="var(--v-border)" stroke-width="1.8" />
            <line x1="210" y1="22" x2="210" y2="218" stroke="var(--v-border)" stroke-width="1.8" />
          </g>
          <g data-part="sweep_beam">
            <path d="M210 120 L276 54 A92 92 0 0 1 302 120 Z" fill="var(--v-accent)" fill-opacity="0.18" />
          </g>
          <g data-part="needle">
            <line class="sp-v10-draw" x1="210" y1="120" x2="274" y2="58" stroke="var(--v-accent)" stroke-width="3.2" stroke-linecap="round" />
            <circle cx="210" cy="120" r="7" fill="var(--v-ink)" />
          </g>
          <g data-part="blip_danger">
            <circle cx="156" cy="86" r="14" fill="var(--v-danger)" fill-opacity="0.18" stroke="var(--v-danger)" stroke-width="2" />
            <circle cx="156" cy="86" r="6" fill="var(--v-danger)" />
          </g>
          <g data-part="blip_safe">
            <circle cx="268" cy="152" r="16" fill="var(--v-correct)" fill-opacity="0.20" stroke="var(--v-correct)" stroke-width="2.2" />
            <path class="sp-v10-draw" d="M262 152 L266 156 L275 147" fill="none" stroke="var(--v-correct)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "mt_filter_funnel",
      pack: PACK,
      style: STYLE,
      roles: ["surgery", "pillars", "contrast", "icon"],
      tags: ["kalimat", "efektif", "kata_baku", "serapan", "seleksi"],
      viewBox: "0 0 420 240",
      parts: ["funnel_body", "input_dots", "reject_dot", "filter_mesh", "output_gem"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="input_dots">
            <circle cx="154" cy="40" r="12" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.2" />
            <circle cx="210" cy="34" r="14" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.2" />
            <circle cx="264" cy="44" r="11" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.2" />
          </g>
          <g data-part="reject_dot">
            <path class="sp-v10-draw" d="M286 58 Q334 52 346 92" fill="none" stroke="var(--v-danger)" stroke-width="2.4" stroke-dasharray="5 4" stroke-linecap="round" />
            <circle cx="350" cy="108" r="14" fill="var(--v-danger-bg)" stroke="var(--v-danger)" stroke-width="2.4" />
            <path d="M344 102 L356 114 M356 102 L344 114" stroke="var(--v-danger)" stroke-width="2.4" stroke-linecap="round" />
          </g>
          <g data-part="funnel_body">
            <path class="sp-v10-draw" d="M106 66 H314 L232 146 V176 H188 V146 Z"
              fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.8" stroke-linejoin="round" />
          </g>
          <g data-part="filter_mesh">
            <rect x="150" y="96" width="120" height="22" rx="8" fill="var(--v-accent)" fill-opacity="0.14" stroke="var(--v-accent)" stroke-width="2" />
            <line class="sp-v10-draw" x1="166" y1="96" x2="178" y2="118" stroke="var(--v-accent)" stroke-width="2" />
            <line class="sp-v10-draw" x1="196" y1="96" x2="208" y2="118" stroke="var(--v-accent)" stroke-width="2" />
            <line class="sp-v10-draw" x1="226" y1="96" x2="238" y2="118" stroke="var(--v-accent)" stroke-width="2" />
          </g>
          <g data-part="output_gem">
            <polygon class="sp-v10-draw" points="210,184 234,202 210,224 186,202"
              fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.6" stroke-linejoin="round" />
            <path d="M198 202 L207 210 L222 195" fill="none" stroke="var(--v-correct)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "mt_word_magnets",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "hook", "contrast", "icon"],
      tags: ["imbuhan", "kolokasi", "frasa", "kalimat", "ejaan"],
      viewBox: "0 0 420 240",
      parts: ["magnet_left", "magnet_right", "field_arcs", "spark_center", "lock_ring"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="field_arcs">
            <path class="sp-v10-draw" d="M168 82 Q210 52 252 82" fill="none" stroke="var(--v-accent)" stroke-width="2.4" stroke-dasharray="5 5" stroke-linecap="round" />
            <path class="sp-v10-draw" d="M168 158 Q210 188 252 158" fill="none" stroke="var(--v-correct)" stroke-width="2.4" stroke-dasharray="5 5" stroke-linecap="round" />
          </g>
          <g data-part="magnet_left">
            <path class="sp-v10-draw" d="M148 76 H96 A44 44 0 0 0 96 164 H148 V138 H96 A18 18 0 0 1 96 102 H148 Z"
              fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.8" stroke-linejoin="round" />
            <rect x="134" y="76" width="18" height="26" rx="4" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2" />
            <rect x="134" y="138" width="18" height="26" rx="4" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2" />
          </g>
          <g data-part="magnet_right">
            <path class="sp-v10-draw" d="M272 76 H324 A44 44 0 0 1 324 164 H272 V138 H324 A18 18 0 0 0 324 102 H272 Z"
              fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.8" stroke-linejoin="round" />
            <rect x="268" y="76" width="18" height="26" rx="4" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2" />
            <rect x="268" y="138" width="18" height="26" rx="4" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2" />
          </g>
          <g data-part="lock_ring">
            <circle cx="210" cy="120" r="28" fill="var(--v-mark-bg)" fill-opacity="0.38" stroke="var(--v-accent)" stroke-width="2" stroke-dasharray="4 4" />
          </g>
          <g data-part="spark_center">
            <path class="sp-v10-draw" d="M210 96 L216 114 L234 120 L216 126 L210 144 L204 126 L186 120 L204 114 Z"
              fill="var(--v-mark-bg)" stroke="var(--v-ink)" stroke-width="2.2" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "mt_step_stairs",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "anchor", "hook", "icon"],
      tags: ["paragraf", "prosedur", "struktur", "umum"],
      viewBox: "0 0 420 240",
      parts: ["step_1", "step_2", "step_3", "hop_arcs", "flag_top"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="step_1">
            <rect class="sp-v10-draw" x="48" y="156" width="96" height="54" rx="12" fill="var(--v-surface-alt)" stroke="var(--v-border)" stroke-width="2.6" />
            <text x="96" y="189" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="18" font-weight="800" fill="var(--v-muted)">01</text>
          </g>
          <g data-part="step_2">
            <rect class="sp-v10-draw" x="158" y="114" width="96" height="96" rx="12" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.6" />
            <text x="206" y="168" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="18" font-weight="800" fill="var(--v-accent)">02</text>
          </g>
          <g data-part="step_3">
            <rect class="sp-v10-draw" x="268" y="72" width="104" height="138" rx="14" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.8" />
            <text x="320" y="146" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="19" font-weight="800" fill="var(--v-correct)">03</text>
          </g>
          <g data-part="hop_arcs">
            <path class="sp-v10-draw" d="M96 146 Q142 96 196 106" fill="none" stroke="var(--v-accent)" stroke-width="2.6" stroke-dasharray="5 5" stroke-linecap="round" />
            <path class="sp-v10-draw" d="M206 102 Q254 52 308 64" fill="none" stroke="var(--v-correct)" stroke-width="2.8" stroke-linecap="round" />
          </g>
          <g data-part="flag_top">
            <line class="sp-v10-draw" x1="320" y1="22" x2="320" y2="72" stroke="var(--v-ink)" stroke-width="3" stroke-linecap="round" />
            <path class="sp-v10-draw" d="M320 24 L364 36 L320 50 Z" fill="var(--v-correct)" fill-opacity="0.28" stroke="var(--v-correct)" stroke-width="2.4" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "mt_focus_prism",
      pack: PACK,
      style: STYLE,
      roles: ["hook", "pillars", "contrast", "icon"],
      tags: ["makna", "analisis", "kalimat", "paragraf", "umum"],
      viewBox: "0 0 420 240",
      parts: ["ray_in", "prism_body", "ray_top", "ray_mid", "ray_bottom"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="ray_in">
            <line class="sp-v10-draw" x1="34" y1="126" x2="154" y2="126" stroke="var(--v-ink)" stroke-width="5" stroke-linecap="round" />
            <circle cx="48" cy="126" r="8" fill="var(--v-mark-bg)" stroke="var(--v-ink)" stroke-width="2" />
          </g>
          <g data-part="ray_top">
            <line class="sp-v10-draw" x1="252" y1="104" x2="384" y2="54" stroke="var(--v-danger)" stroke-width="3.6" stroke-linecap="round" />
            <circle cx="384" cy="54" r="8" fill="var(--v-danger-bg)" stroke="var(--v-danger)" stroke-width="2.2" />
          </g>
          <g data-part="ray_mid">
            <line class="sp-v10-draw" x1="262" y1="124" x2="386" y2="124" stroke="var(--v-accent)" stroke-width="4" stroke-linecap="round" />
            <circle cx="386" cy="124" r="9" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.2" />
          </g>
          <g data-part="ray_bottom">
            <line class="sp-v10-draw" x1="252" y1="146" x2="384" y2="192" stroke="var(--v-correct)" stroke-width="4" stroke-linecap="round" />
            <circle cx="384" cy="192" r="9" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.2" />
          </g>
          <g data-part="prism_body">
            <polygon class="sp-v10-draw" points="210,38 286,186 134,186"
              fill="var(--v-accent)" fill-opacity="0.14" stroke="var(--v-accent)" stroke-width="3" stroke-linejoin="round" />
            <polygon points="210,64 256,170 164,170" fill="var(--v-surface)" fill-opacity="0.65" />
          </g>
        `, params);
      },
    },
  ];

  Reg.registerPack(PACK, PROPS);
})(typeof window !== "undefined" ? window : globalThis);

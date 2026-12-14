/**
 * SkolAce V10 SVG Pack: Context & Quiz Vignettes (7 props — style: "context_vignette")
 * Zero hardcoded hex colors — 100% var(--v-*) CSS tokens.
 */
(function (root) {
  "use strict";

  const Reg = root.SkolAceV10SvgRegistry || (typeof require === "function" ? require("./svg_registry.js") : null);
  if (!Reg) throw new Error("SkolAceV10SvgRegistry must be loaded before pack_context_quiz.js");
  const { wrapSvg, escapeXml } = Reg.helpers;

  const PACK = "context_quiz";
  const STYLE = "context_vignette";

  const PROPS = [
    {
      id: "qz_clinic_pharmacy",
      pack: PACK,
      style: STYLE,
      roles: ["quiz", "hook", "contrast", "icon"],
      tags: ["kesehatan", "medis", "diagnosis", "apotek", "nasihat", "kata_baku"],
      viewBox: "0 0 420 240",
      parts: ["stethoscope", "rx_board", "pill_bottle", "cross_badge", "pulse_line"],
      render(params = {}) {
        const label = escapeXml(params.label || "Rx");
        return wrapSvg(this, `
          <g data-part="rx_board">
            <rect x="132" y="34" width="150" height="172" rx="16" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.6" />
            <rect x="172" y="24" width="70" height="22" rx="8" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2" />
            <text x="156" y="76" font-family="Merriweather, serif" font-size="20" font-weight="700" fill="var(--v-accent)">${label}</text>
            <line x1="154" y1="98" x2="258" y2="98" stroke="var(--v-border)" stroke-width="2.6" stroke-linecap="round" />
            <line x1="154" y1="122" x2="246" y2="122" stroke="var(--v-muted)" stroke-width="2.4" stroke-linecap="round" />
          </g>
          <g data-part="pulse_line">
            <path class="sp-v10-draw" d="M150 164 H176 L186 144 L198 182 L210 156 L220 164 H262"
              fill="none" stroke="var(--v-correct)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" />
          </g>
          <g data-part="stethoscope">
            <path class="sp-v10-draw" d="M52 58 V104 A30 30 0 0 0 112 104 V58" fill="none" stroke="var(--v-ink)" stroke-width="3" stroke-linecap="round" />
            <path class="sp-v10-draw" d="M82 134 V168 A20 20 0 0 0 122 168" fill="none" stroke="var(--v-accent)" stroke-width="3" stroke-linecap="round" />
            <circle cx="122" cy="164" r="14" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.6" />
            <circle cx="122" cy="164" r="5" fill="var(--v-accent)" />
          </g>
          <g data-part="pill_bottle">
            <rect x="306" y="88" width="66" height="106" rx="12" fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.6" />
            <rect x="312" y="70" width="54" height="18" rx="6" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.2" />
            <rect x="316" y="114" width="46" height="48" rx="8" fill="var(--v-surface)" stroke="var(--v-border)" stroke-width="1.8" />
          </g>
          <g data-part="cross_badge">
            <circle cx="339" cy="138" r="16" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.2" />
            <path class="sp-v10-draw" d="M339 129 V147 M330 138 H348" stroke="var(--v-correct)" stroke-width="3.2" stroke-linecap="round" />
          </g>
        `, params);
      },
    },

    {
      id: "qz_research_desk",
      pack: PACK,
      style: STYLE,
      roles: ["quiz", "hook", "pillars", "icon"],
      tags: ["riset", "akademik", "ilmiah", "analisis", "hipotesis", "umum"],
      viewBox: "0 0 420 240",
      parts: ["desk", "lamp_glow", "lamp", "journal", "magnifier"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="lamp_glow">
            <polygon points="108,82 222,188 54,188" fill="var(--v-mark-bg)" fill-opacity="0.28" />
          </g>
          <g data-part="desk">
            <line class="sp-v10-draw" x1="34" y1="190" x2="386" y2="190" stroke="var(--v-ink)" stroke-width="3.2" stroke-linecap="round" />
            <rect x="52" y="190" width="316" height="16" rx="8" fill="var(--v-surface-alt)" stroke="var(--v-border)" stroke-width="2" />
          </g>
          <g data-part="lamp">
            <rect x="64" y="176" width="54" height="14" rx="7" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.2" />
            <path class="sp-v10-draw" d="M84 176 L70 106 L114 70" fill="none" stroke="var(--v-ink)" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" />
            <path class="sp-v10-draw" d="M98 58 L138 78 L112 96 L88 76 Z" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.4" stroke-linejoin="round" />
          </g>
          <g data-part="journal">
            <rect x="166" y="150" width="142" height="38" rx="9" fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.4" />
            <rect x="176" y="114" width="126" height="36" rx="9" fill="var(--v-surface)" stroke="var(--v-accent)" stroke-width="2.4" />
            <line x1="194" y1="132" x2="278" y2="132" stroke="var(--v-accent)" stroke-width="2.6" stroke-linecap="round" />
          </g>
          <g data-part="magnifier">
            <circle cx="326" cy="108" r="28" fill="var(--v-correct-bg)" fill-opacity="0.72" stroke="var(--v-correct)" stroke-width="3" />
            <path class="sp-v10-draw" d="M316 108 L323 115 L336 100" fill="none" stroke="var(--v-correct)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" />
            <line class="sp-v10-draw" x1="346" y1="128" x2="374" y2="156" stroke="var(--v-ink)" stroke-width="5" stroke-linecap="round" />
          </g>
        `, params);
      },
    },

    {
      id: "qz_classroom_board",
      pack: PACK,
      style: STYLE,
      roles: ["quiz", "pillars", "hook", "icon"],
      tags: ["sekolah", "pendidikan", "ejaan", "kalimat", "umum"],
      viewBox: "0 0 420 240",
      parts: ["board_frame", "chalk_lines", "pointer", "clock", "badge_star"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="board_frame">
            <rect x="44" y="34" width="268" height="168" rx="16" fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.8" />
            <rect x="58" y="48" width="240" height="140" rx="10" fill="var(--v-surface)" stroke="var(--v-border)" stroke-width="2" />
            <rect x="120" y="202" width="116" height="12" rx="6" fill="var(--v-border)" />
          </g>
          <g data-part="chalk_lines">
            <line class="sp-v10-draw" x1="80" y1="84" x2="228" y2="84" stroke="var(--v-accent)" stroke-width="3" stroke-linecap="round" />
            <line class="sp-v10-draw" x1="80" y1="116" x2="260" y2="116" stroke="var(--v-ink)" stroke-width="2.6" stroke-linecap="round" />
            <rect x="80" y="138" width="128" height="24" rx="7" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2" />
          </g>
          <g data-part="pointer">
            <line class="sp-v10-draw" x1="252" y1="194" x2="200" y2="132" stroke="var(--v-accent)" stroke-width="3.6" stroke-linecap="round" />
            <circle cx="198" cy="130" r="6" fill="var(--v-accent)" />
          </g>
          <g data-part="clock">
            <circle cx="358" cy="72" r="28" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.6" />
            <path class="sp-v10-draw" d="M358 56 V72 L370 80" fill="none" stroke="var(--v-accent)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" />
          </g>
          <g data-part="badge_star">
            <circle cx="358" cy="158" r="26" fill="var(--v-mark-bg)" fill-opacity="0.65" stroke="var(--v-correct)" stroke-width="2.4" />
            <path class="sp-v10-draw" d="M358 142 L363 152 L374 154 L366 161 L368 172 L358 167 L348 172 L350 161 L342 154 L353 152 Z"
              fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "qz_travel_compass",
      pack: PACK,
      style: STYLE,
      roles: ["quiz", "contrast", "hook", "icon"],
      tags: ["geografi", "perjalanan", "pendakian", "ekspedisi", "lokasi", "umum"],
      viewBox: "0 0 420 240",
      parts: ["map_fold", "route_path", "compass", "pin_start", "pin_goal"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="map_fold">
            <polygon points="38,52 132,36 132,192 38,206" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.4" stroke-linejoin="round" />
            <polygon points="132,36 226,52 226,206 132,192" fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.4" stroke-linejoin="round" />
            <polygon points="226,52 320,36 320,192 226,206" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.4" stroke-linejoin="round" />
          </g>
          <g data-part="route_path">
            <path class="sp-v10-draw" d="M84 154 Q138 112 180 144 T276 94"
              fill="none" stroke="var(--v-accent)" stroke-width="3.2" stroke-dasharray="7 6" stroke-linecap="round" />
          </g>
          <g data-part="pin_start">
            <circle cx="84" cy="154" r="10" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.4" />
            <circle cx="84" cy="154" r="4" fill="var(--v-accent)" />
          </g>
          <g data-part="pin_goal">
            <path class="sp-v10-draw" d="M276 62 A16 16 0 0 1 292 78 C292 90 276 106 276 106 C276 106 260 90 260 78 A16 16 0 0 1 276 62 Z"
              fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.6" stroke-linejoin="round" />
            <circle cx="276" cy="78" r="5" fill="var(--v-correct)" />
          </g>
          <g data-part="compass">
            <circle cx="348" cy="156" r="42" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.6" />
            <circle cx="348" cy="156" r="32" fill="var(--v-accent)" fill-opacity="0.12" stroke="var(--v-accent)" stroke-width="1.8" />
            <polygon class="sp-v10-draw" points="348,130 356,156 348,182 340,156" fill="var(--v-accent)" fill-opacity="0.35" stroke="var(--v-accent)" stroke-width="2" stroke-linejoin="round" />
            <circle cx="348" cy="156" r="4.5" fill="var(--v-ink)" />
          </g>
        `, params);
      },
    },

    {
      id: "qz_lab_flask",
      pack: PACK,
      style: STYLE,
      roles: ["quiz", "surgery", "hook", "icon"],
      tags: ["sains", "eksperimen", "kimia", "riset", "analisis", "serapan"],
      viewBox: "0 0 420 240",
      parts: ["flask", "liquid", "bubbles", "test_tube", "result_tag"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="liquid">
            <path d="M106 154 H222 L242 192 A14 14 0 0 1 230 208 H98 A14 14 0 0 1 86 192 Z"
              fill="var(--v-accent)" fill-opacity="0.20" />
          </g>
          <g data-part="flask">
            <path class="sp-v10-draw" d="M140 40 H188 M146 40 V88 L86 192 A14 14 0 0 0 98 208 H230 A14 14 0 0 0 242 192 L182 88 V40"
              fill="none" stroke="var(--v-ink)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" />
          </g>
          <g data-part="bubbles">
            <circle cx="148" cy="176" r="7" fill="var(--v-surface)" stroke="var(--v-accent)" stroke-width="2" />
            <circle cx="176" cy="166" r="5" fill="var(--v-surface)" stroke="var(--v-correct)" stroke-width="2" />
            <circle cx="164" cy="126" r="6" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2" />
          </g>
          <g data-part="test_tube">
            <rect x="276" y="76" width="32" height="122" rx="16" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.6" />
            <rect x="280" y="132" width="24" height="60" rx="12" fill="var(--v-correct)" fill-opacity="0.24" />
            <line x1="270" y1="76" x2="314" y2="76" stroke="var(--v-ink)" stroke-width="2.8" stroke-linecap="round" />
          </g>
          <g data-part="result_tag">
            <rect x="318" y="42" width="68" height="44" rx="12" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.4" />
            <path class="sp-v10-draw" d="M338 64 L347 72 L366 54" fill="none" stroke="var(--v-correct)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "qz_field_survey",
      pack: PACK,
      style: STYLE,
      roles: ["quiz", "pillars", "contrast", "icon"],
      tags: ["sosial", "pertanian", "ekonomi", "lingkungan", "data", "umum"],
      viewBox: "0 0 420 240",
      parts: ["sun_arc", "clipboard", "mini_bars", "sprout", "check_mark"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="sun_arc">
            <circle cx="334" cy="64" r="24" fill="var(--v-mark-bg)" fill-opacity="0.55" stroke="var(--v-accent)" stroke-width="2.2" />
            <path class="sp-v10-draw" d="M294 74 Q334 26 376 74" fill="none" stroke="var(--v-accent)" stroke-width="2.2" stroke-dasharray="5 5" />
          </g>
          <g data-part="clipboard">
            <rect x="58" y="42" width="166" height="172" rx="16" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.6" />
            <rect x="108" y="28" width="66" height="24" rx="9" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.2" />
            <line x1="84" y1="84" x2="196" y2="84" stroke="var(--v-border)" stroke-width="2.6" stroke-linecap="round" />
          </g>
          <g data-part="mini_bars">
            <rect x="86" y="150" width="24" height="40" rx="6" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2" />
            <rect x="122" y="130" width="24" height="60" rx="6" fill="var(--v-accent)" fill-opacity="0.28" stroke="var(--v-accent)" stroke-width="2" />
            <rect x="158" y="108" width="24" height="82" rx="6" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.2" />
          </g>
          <g data-part="sprout">
            <line class="sp-v10-draw" x1="306" y1="204" x2="306" y2="128" stroke="var(--v-correct)" stroke-width="3.2" stroke-linecap="round" />
            <path class="sp-v10-draw" d="M306 154 C272 154, 266 122, 298 122 C304 122, 306 138, 306 154 Z"
              fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.4" stroke-linejoin="round" />
            <path class="sp-v10-draw" d="M306 138 C340 138, 346 106, 314 106 C308 106, 306 122, 306 138 Z"
              fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.4" stroke-linejoin="round" />
          </g>
          <g data-part="check_mark">
            <circle cx="242" cy="70" r="18" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.4" />
            <path class="sp-v10-draw" d="M234 70 L240 76 L251 64" fill="none" stroke="var(--v-correct)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "qz_anchor_trophy",
      pack: PACK,
      style: STYLE,
      roles: ["anchor", "quiz", "icon"],
      tags: ["penutup", "ringkasan", "inti", "umum"],
      viewBox: "0 0 320 260",
      parts: ["outer_ring", "emblem_core", "ribbon_left", "ribbon_right", "spark_stars"],
      render(params = {}) {
        const variant = String(params.variant || params.prop_variant || "trophy").trim();
        let emblemMarkup = "";
        if (variant === "shield") {
          emblemMarkup = `
            <path class="sp-v10-draw" d="M160 66 L206 84 V126 C206 158 184 178 160 190 C136 178 114 158 114 126 V84 Z"
              fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="3.2" stroke-linejoin="round" />
            <path class="sp-v10-draw" d="M138 128 L154 144 L184 110" fill="none" stroke="var(--v-correct)" stroke-width="4.2" stroke-linecap="round" stroke-linejoin="round" />
          `;
        } else if (variant === "compass_seal") {
          emblemMarkup = `
            <circle class="sp-v10-draw" cx="160" cy="126" r="48" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="3" />
            <polygon class="sp-v10-draw" points="160,84 172,114 202,126 172,138 160,168 148,138 118,126 148,114"
              fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.6" stroke-linejoin="round" />
            <circle cx="160" cy="126" r="9" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.4" />
          `;
        } else {
          emblemMarkup = `
            <path class="sp-v10-draw" d="M126 84 H194 V118 C194 142 178 156 160 156 C142 156 126 142 126 118 Z"
              fill="var(--v-mark-bg)" fill-opacity="0.72" stroke="var(--v-accent)" stroke-width="3" stroke-linejoin="round" />
            <path d="M126 94 H108 A14 14 0 0 0 126 122 M194 94 H212 A14 14 0 0 1 194 122" fill="none" stroke="var(--v-accent)" stroke-width="2.6" stroke-linecap="round" />
            <line x1="160" y1="156" x2="160" y2="178" stroke="var(--v-ink)" stroke-width="3.2" />
            <rect x="134" y="176" width="52" height="14" rx="7" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.4" />
          `;
        }

        return wrapSvg(this, `
          <g data-part="outer_ring">
            <circle cx="160" cy="126" r="92" fill="var(--v-correct-bg)" fill-opacity="0.34" />
            <circle class="sp-v10-draw" cx="160" cy="126" r="78" fill="var(--v-surface)" stroke="var(--v-correct)" stroke-width="3.4" />
            <circle cx="160" cy="126" r="66" fill="none" stroke="var(--v-accent)" stroke-opacity="0.38" stroke-width="2" stroke-dasharray="5 5" />
          </g>
          <g data-part="ribbon_left">
            <path class="sp-v10-draw" d="M104 186 L84 226 L112 216 L124 236 L142 198"
              fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.4" stroke-linejoin="round" />
          </g>
          <g data-part="ribbon_right">
            <path class="sp-v10-draw" d="M216 186 L236 226 L208 216 L196 236 L178 198"
              fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.4" stroke-linejoin="round" />
          </g>
          <g data-part="emblem_core">
            ${emblemMarkup}
          </g>
          <g data-part="spark_stars">
            <path d="M58 56 L62 46 L66 56 L76 60 L66 64 L62 74 L58 64 L48 60 Z" fill="var(--v-accent)" />
            <path d="M262 66 L265 58 L268 66 L276 69 L268 72 L265 80 L262 72 L254 69 Z" fill="var(--v-correct)" />
            <path d="M250 184 L253 176 L256 184 L264 187 L256 190 L253 198 L250 190 L242 187 Z" fill="var(--v-accent)" />
          </g>
        `, params);
      },
    },
  ];

  Reg.registerPack(PACK, PROPS);
})(typeof window !== "undefined" ? window : globalThis);

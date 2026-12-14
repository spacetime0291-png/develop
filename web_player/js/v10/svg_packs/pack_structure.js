/**
 * SkolAce V10 SVG Pack: Structure (7 props — style: "tactile_schematic")
 * Zero hardcoded hex colors — 100% var(--v-*) CSS tokens.
 */
(function (root) {
  "use strict";

  const Reg = root.SkolAceV10SvgRegistry || (typeof require === "function" ? require("./svg_registry.js") : null);
  if (!Reg) throw new Error("SkolAceV10SvgRegistry must be loaded before pack_structure.js");
  const { wrapSvg, escapeXml } = Reg.helpers;

  const PACK = "structure";
  const STYLE = "tactile_schematic";

  const PROPS = [
    {
      id: "st_radial_hub",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "hook", "anchor", "icon"],
      tags: ["klasifikasi", "jenis", "kata_baku", "imbuhan", "umum"],
      viewBox: "0 0 420 240",
      parts: ["hub_core", "arm_1", "arm_2", "arm_3", "arm_4"],
      render(params = {}) {
        const core = escapeXml(params.core || "INTI");
        return wrapSvg(this, `
          <g data-part="arm_1">
            <path class="sp-v10-draw" d="M180 104 C144 82, 118 68, 92 64" fill="none" stroke="var(--v-accent)" stroke-width="2.8" stroke-linecap="round" />
            <rect x="34" y="40" width="66" height="44" rx="12" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.4" />
            <circle cx="67" cy="62" r="8" fill="var(--v-accent)" />
          </g>
          <g data-part="arm_2">
            <path class="sp-v10-draw" d="M240 104 C276 82, 302 68, 328 64" fill="none" stroke="var(--v-correct)" stroke-width="2.8" stroke-linecap="round" />
            <rect x="320" y="40" width="66" height="44" rx="12" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.4" />
            <path d="M344 62 L351 68 L363 55" fill="none" stroke="var(--v-correct)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />
          </g>
          <g data-part="arm_3">
            <path class="sp-v10-draw" d="M180 136 C144 158, 118 172, 92 176" fill="none" stroke="var(--v-danger)" stroke-width="2.8" stroke-linecap="round" />
            <rect x="34" y="156" width="66" height="44" rx="12" fill="var(--v-danger-bg)" stroke="var(--v-danger)" stroke-width="2.4" />
            <circle cx="67" cy="178" r="8" fill="var(--v-danger)" />
          </g>
          <g data-part="arm_4">
            <path class="sp-v10-draw" d="M240 136 C276 158, 302 172, 328 176" fill="none" stroke="var(--v-accent)" stroke-width="2.8" stroke-linecap="round" />
            <rect x="320" y="156" width="66" height="44" rx="12" fill="var(--v-surface-alt)" stroke="var(--v-accent)" stroke-width="2.4" />
            <rect x="341" y="170" width="24" height="16" rx="5" fill="var(--v-accent)" fill-opacity="0.24" stroke="var(--v-accent)" stroke-width="2" />
          </g>
          <g data-part="hub_core">
            <circle cx="210" cy="120" r="44" fill="var(--v-accent)" fill-opacity="0.14" stroke="var(--v-accent)" stroke-width="2.2" stroke-dasharray="5 4" />
            <circle class="sp-v10-draw" cx="210" cy="120" r="32" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.8" />
            <text x="210" y="125" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="14" font-weight="800" fill="var(--v-ink)">${core}</text>
          </g>
        `, params);
      },
    },

    {
      id: "st_catalog_drawers",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "quiz", "hook", "icon"],
      tags: ["arsip", "kata_baku", "kamus", "klasifikasi", "umum"],
      viewBox: "0 0 420 240",
      parts: ["cabinet", "drawer_1", "drawer_2", "drawer_3", "drawer_open"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="cabinet">
            <rect x="74" y="26" width="212" height="192" rx="18" fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.6" />
          </g>
          <g data-part="drawer_1">
            <rect x="90" y="42" width="180" height="36" rx="9" fill="var(--v-surface)" stroke="var(--v-border)" stroke-width="2.2" />
            <line x1="164" y1="60" x2="196" y2="60" stroke="var(--v-muted)" stroke-width="3.2" stroke-linecap="round" />
          </g>
          <g data-part="drawer_2">
            <rect x="90" y="86" width="180" height="36" rx="9" fill="var(--v-surface)" stroke="var(--v-border)" stroke-width="2.2" />
            <line x1="164" y1="104" x2="196" y2="104" stroke="var(--v-muted)" stroke-width="3.2" stroke-linecap="round" />
          </g>
          <g data-part="drawer_3">
            <rect x="90" y="170" width="180" height="34" rx="9" fill="var(--v-surface)" stroke="var(--v-border)" stroke-width="2.2" />
            <line x1="164" y1="187" x2="196" y2="187" stroke="var(--v-muted)" stroke-width="3.2" stroke-linecap="round" />
          </g>
          <g data-part="drawer_open">
            <rect x="114" y="130" width="240" height="44" rx="12" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.8" />
            <path class="sp-v10-draw" d="M138 130 V106 H298 V130" fill="var(--v-surface)" stroke="var(--v-correct)" stroke-width="2.4" stroke-linejoin="round" />
            <line x1="156" y1="118" x2="256" y2="118" stroke="var(--v-correct)" stroke-width="2.6" stroke-linecap="round" />
            <line x1="216" y1="152" x2="256" y2="152" stroke="var(--v-accent)" stroke-width="3.6" stroke-linecap="round" />
            <circle cx="330" cy="152" r="9" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2" />
          </g>
        `, params);
      },
    },

    {
      id: "st_branch_tree",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "hook", "anchor", "icon"],
      tags: ["sintaksis", "klausa", "kalimat", "imbuhan", "struktur"],
      viewBox: "0 0 420 240",
      parts: ["trunk", "branch_left", "branch_mid", "branch_right", "canopy_nodes"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="trunk">
            <rect x="172" y="182" width="76" height="34" rx="11" fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.6" />
            <line class="sp-v10-draw" x1="210" y1="138" x2="210" y2="182" stroke="var(--v-ink)" stroke-width="4" stroke-linecap="round" />
            <circle cx="210" cy="138" r="10" fill="var(--v-accent)" />
          </g>
          <g data-part="branch_left">
            <path class="sp-v10-draw" d="M204 138 C164 132, 114 116, 84 88" fill="none" stroke="var(--v-accent)" stroke-width="3" stroke-linecap="round" />
          </g>
          <g data-part="branch_mid">
            <path class="sp-v10-draw" d="M210 128 V68" fill="none" stroke="var(--v-correct)" stroke-width="3" stroke-linecap="round" />
          </g>
          <g data-part="branch_right">
            <path class="sp-v10-draw" d="M216 138 C256 132, 306 116, 336 88" fill="none" stroke="var(--v-accent)" stroke-width="3" stroke-linecap="round" />
          </g>
          <g data-part="canopy_nodes">
            <rect x="44" y="42" width="80" height="46" rx="14" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.4" />
            <line x1="62" y1="65" x2="106" y2="65" stroke="var(--v-accent)" stroke-width="2.8" stroke-linecap="round" />
            <rect x="166" y="24" width="88" height="46" rx="14" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.6" />
            <path class="sp-v10-draw" d="M198 47 L206 55 L222 39" fill="none" stroke="var(--v-correct)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
            <rect x="296" y="42" width="80" height="46" rx="14" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.4" />
            <line x1="314" y1="65" x2="358" y2="65" stroke="var(--v-ink)" stroke-width="2.8" stroke-linecap="round" />
          </g>
        `, params);
      },
    },

    {
      id: "st_layered_deck",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "contrast", "anchor", "icon"],
      tags: ["ringkasan", "kaidah", "paragraf", "umum"],
      viewBox: "0 0 420 240",
      parts: ["card_back", "card_mid", "card_front", "accent_tab", "lift_arrows"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="card_back">
            <rect x="94" y="88" width="246" height="118" rx="16" fill="var(--v-surface-alt)" stroke="var(--v-border)" stroke-width="2.4" />
          </g>
          <g data-part="card_mid">
            <rect x="78" y="68" width="246" height="118" rx="16" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-opacity="0.65" stroke-width="2.4" />
          </g>
          <g data-part="card_front">
            <rect class="sp-v10-draw" x="62" y="44" width="246" height="118" rx="16" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.8" />
            <line x1="86" y1="88" x2="240" y2="88" stroke="var(--v-ink)" stroke-width="3" stroke-linecap="round" />
            <line x1="86" y1="114" x2="210" y2="114" stroke="var(--v-muted)" stroke-width="2.6" stroke-linecap="round" />
            <rect x="86" y="130" width="96" height="16" rx="8" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="1.8" />
          </g>
          <g data-part="accent_tab">
            <rect x="82" y="28" width="92" height="26" rx="13" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.4" />
            <circle cx="98" cy="41" r="5" fill="var(--v-correct)" />
            <line x1="110" y1="41" x2="158" y2="41" stroke="var(--v-correct)" stroke-width="2.6" stroke-linecap="round" />
          </g>
          <g data-part="lift_arrows">
            <path class="sp-v10-draw" d="M352 150 V72 M340 84 L352 70 L364 84" fill="none"
              stroke="var(--v-accent)" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "st_station_rail",
      pack: PACK,
      style: STYLE,
      roles: ["surgery", "pillars", "quiz", "icon"],
      tags: ["alur", "kalimat", "sunting", "ejaan", "umum"],
      viewBox: "0 0 420 240",
      parts: ["rail_line", "node_1", "node_2", "node_3", "node_4"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="rail_line">
            <rect x="34" y="106" width="352" height="28" rx="14" fill="var(--v-surface-alt)" stroke="var(--v-border)" stroke-width="2.2" />
            <line class="sp-v10-draw" x1="56" y1="120" x2="364" y2="120" stroke="var(--v-accent)" stroke-width="4" stroke-linecap="round" />
          </g>
          <g data-part="node_1">
            <circle cx="68" cy="120" r="22" fill="var(--v-surface)" stroke="var(--v-accent)" stroke-width="2.6" />
            <text x="68" y="125" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="14" font-weight="800" fill="var(--v-accent)">1</text>
          </g>
          <g data-part="node_2">
            <circle cx="162" cy="120" r="22" fill="var(--v-danger-bg)" stroke="var(--v-danger)" stroke-width="2.6" />
            <path d="M155 113 L169 127 M169 113 L155 127" stroke="var(--v-danger)" stroke-width="2.6" stroke-linecap="round" />
          </g>
          <g data-part="node_3">
            <circle cx="258" cy="120" r="30" fill="var(--v-accent)" fill-opacity="0.16" />
            <circle class="sp-v10-draw" cx="258" cy="120" r="23" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="3" />
            <text x="258" y="126" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="15" font-weight="800" fill="var(--v-accent)">3</text>
          </g>
          <g data-part="node_4">
            <circle cx="352" cy="120" r="22" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.8" />
            <path class="sp-v10-draw" d="M342 120 L349 127 L362 113" fill="none" stroke="var(--v-correct)" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "st_toggle_switch_panel",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "contrast", "surgery", "icon"],
      tags: ["serapan", "imbuhan", "kata_baku", "f_v", "vokal"],
      viewBox: "0 0 420 240",
      parts: ["panel_frame", "switch_left", "switch_right", "bridge_arc", "indicator_led"],
      render(params = {}) {
        const leftLbl = escapeXml(params.left || "f");
        const rightLbl = escapeXml(params.right || "v");
        return wrapSvg(this, `
          <g data-part="panel_frame">
            <rect x="40" y="40" width="340" height="164" rx="22" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.6" />
            <rect x="54" y="54" width="312" height="136" rx="14" fill="var(--v-surface-alt)" stroke="var(--v-border)" stroke-width="1.8" />
          </g>
          <g data-part="switch_left">
            <rect x="74" y="88" width="96" height="68" rx="18" fill="var(--v-danger-bg)" stroke="var(--v-danger)" stroke-width="2.6" />
            <circle cx="102" cy="122" r="18" fill="var(--v-surface)" stroke="var(--v-danger)" stroke-width="2.4" />
            <text x="142" y="130" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="22" font-weight="800" fill="var(--v-danger)">${leftLbl}</text>
          </g>
          <g data-part="switch_right">
            <rect x="250" y="88" width="96" height="68" rx="18" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.6" />
            <circle cx="318" cy="122" r="18" fill="var(--v-correct)" />
            <text x="278" y="130" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="22" font-weight="800" fill="var(--v-correct)">${rightLbl}</text>
          </g>
          <g data-part="bridge_arc">
            <path class="sp-v10-draw" d="M174 106 Q210 74 246 106" fill="none" stroke="var(--v-accent)" stroke-width="3" stroke-linecap="round" />
            <path class="sp-v10-draw" d="M246 138 Q210 170 174 138" fill="none" stroke="var(--v-muted)" stroke-width="2.4" stroke-dasharray="5 4" stroke-linecap="round" />
          </g>
          <g data-part="indicator_led">
            <circle cx="210" cy="68" r="8" fill="var(--v-correct)" fill-opacity="0.25" />
            <circle cx="210" cy="68" r="4.5" fill="var(--v-correct)" />
          </g>
        `, params);
      },
    },

    {
      id: "st_matrix_board",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "contrast", "hook", "icon"],
      tags: ["matriks", "klasifikasi", "kata_baku", "tanda_baca", "umum"],
      viewBox: "0 0 420 240",
      parts: ["frame", "quad_1", "quad_2", "quad_3", "quad_4"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="frame">
            <rect x="66" y="28" width="288" height="184" rx="20" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.6" />
            <line class="sp-v10-draw" x1="210" y1="38" x2="210" y2="202" stroke="var(--v-border)" stroke-width="2.4" />
            <line class="sp-v10-draw" x1="78" y1="120" x2="342" y2="120" stroke="var(--v-border)" stroke-width="2.4" />
          </g>
          <g data-part="quad_1">
            <rect x="84" y="44" width="114" height="66" rx="12" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.2" />
            <circle cx="102" cy="62" r="6" fill="var(--v-accent)" />
            <line x1="98" y1="84" x2="180" y2="84" stroke="var(--v-accent)" stroke-width="2.8" stroke-linecap="round" />
          </g>
          <g data-part="quad_2">
            <rect x="222" y="44" width="114" height="66" rx="12" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.2" />
            <path class="sp-v10-draw" d="M268 77 L276 85 L292 67" fill="none" stroke="var(--v-correct)" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" />
          </g>
          <g data-part="quad_3">
            <rect x="84" y="130" width="114" height="66" rx="12" fill="var(--v-danger-bg)" stroke="var(--v-danger)" stroke-width="2.2" />
            <path d="M133 155 L149 171 M149 155 L133 171" stroke="var(--v-danger)" stroke-width="2.8" stroke-linecap="round" />
          </g>
          <g data-part="quad_4">
            <rect x="222" y="130" width="114" height="66" rx="12" fill="var(--v-surface-alt)" stroke="var(--v-accent)" stroke-width="2.2" />
            <rect x="242" y="152" width="74" height="22" rx="7" fill="var(--v-mark-bg)" stroke="var(--v-accent)" stroke-width="1.8" />
          </g>
        `, params);
      },
    },
  ];

  Reg.registerPack(PACK, PROPS);
})(typeof window !== "undefined" ? window : globalThis);

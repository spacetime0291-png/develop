/**
 * SkolAce V10 SVG Pack: Editorial (8 props — style: "editorial_line")
 * Zero hardcoded hex colors — 100% var(--v-*) CSS tokens.
 */
(function (root) {
  "use strict";

  const Reg = root.SkolAceV10SvgRegistry || (typeof require === "function" ? require("./svg_registry.js") : null);
  if (!Reg) throw new Error("SkolAceV10SvgRegistry must be loaded before pack_editorial.js");
  const { wrapSvg, escapeXml } = Reg.helpers;

  const PACK = "editorial";
  const STYLE = "editorial_line";

  const PROPS = [
    {
      id: "ed_red_pen_sheet",
      pack: PACK,
      style: STYLE,
      roles: ["hook", "surgery", "contrast", "pillars", "icon"],
      tags: ["ejaan", "kata_baku", "sunting", "kalimat", "umum"],
      viewBox: "0 0 420 240",
      parts: ["sheet", "lines", "pen", "mark_circle", "check_stamp"],
      render(params = {}) {
        const label = escapeXml(params.label || "EYD V");
        return wrapSvg(this, `
          <g data-part="sheet">
            <rect x="64" y="24" width="234" height="194" rx="18" fill="var(--v-accent)" fill-opacity="0.10" />
            <path class="sp-v10-draw" d="M56 26 H252 L288 62 V202 A14 14 0 0 1 274 216 H70 A14 14 0 0 1 56 202 Z"
              fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />
            <path d="M252 26 V54 A8 8 0 0 0 260 62 H288"
              fill="var(--v-surface-alt)" stroke="var(--v-border)" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
            <rect x="76" y="42" width="76" height="22" rx="11" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="1.8" />
            <text x="114" y="57" text-anchor="middle" font-size="11.5" font-weight="800" fill="var(--v-accent)">${label}</text>
          </g>
          <g data-part="lines">
            <line class="sp-v10-draw" x1="80" y1="86" x2="256" y2="86" stroke="var(--v-border)" stroke-width="2.6" stroke-linecap="round" />
            <line class="sp-v10-draw" x1="80" y1="114" x2="178" y2="114" stroke="var(--v-ink)" stroke-width="2.8" stroke-linecap="round" />
            <rect x="184" y="102" width="74" height="22" rx="6" fill="var(--v-mark-bg)" fill-opacity="0.72" />
            <line class="sp-v10-draw" x1="190" y1="114" x2="252" y2="114" stroke="var(--v-danger)" stroke-width="2.8" stroke-linecap="round" />
            <line class="sp-v10-draw" x1="80" y1="144" x2="246" y2="144" stroke="var(--v-muted)" stroke-width="2.4" stroke-linecap="round" />
            <line class="sp-v10-draw" x1="80" y1="172" x2="206" y2="172" stroke="var(--v-border)" stroke-width="2.4" stroke-linecap="round" />
          </g>
          <g data-part="mark_circle">
            <ellipse class="sp-v10-draw" cx="221" cy="114" rx="44" ry="18" fill="var(--v-danger)" fill-opacity="0.14"
              stroke="var(--v-danger)" stroke-width="2.6" stroke-linecap="round" />
            <path class="sp-v10-draw" d="M214 140 L221 131 L228 140" fill="none"
              stroke="var(--v-accent)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />
          </g>
          <g data-part="pen">
            <path class="sp-v10-draw" d="M294 128 L354 44 A10 10 0 0 1 370 56 L310 140 Z"
              fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" />
            <path class="sp-v10-draw" d="M294 128 L280 152 L310 140 Z"
              fill="var(--v-danger)" fill-opacity="0.22" stroke="var(--v-danger)" stroke-width="2.4" stroke-linejoin="round" />
            <line x1="342" y1="60" x2="358" y2="72" stroke="var(--v-accent)" stroke-width="2.4" stroke-linecap="round" />
            <circle cx="277" cy="155" r="3" fill="var(--v-danger)" />
          </g>
          <g data-part="check_stamp">
            <circle cx="332" cy="176" r="30" fill="var(--v-correct)" fill-opacity="0.14" stroke="var(--v-correct)" stroke-width="2.6" stroke-dasharray="5 4" />
            <circle cx="332" cy="176" r="22" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.2" />
            <path class="sp-v10-draw" d="M321 176 L329 184 L344 167" fill="none"
              stroke="var(--v-correct)" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "ed_loupe_rail",
      pack: PACK,
      style: STYLE,
      roles: ["surgery", "hook", "contrast", "icon"],
      tags: ["ejaan", "kata_baku", "huruf", "serapan", "umum"],
      viewBox: "0 0 420 240",
      parts: ["rail", "loupe_frame", "lens_glow", "target_glyph", "status_dot"],
      render(params = {}) {
        const glyph = escapeXml(params.glyph || "f / v");
        const word = escapeXml(params.word || "aktivitas");
        return wrapSvg(this, `
          <g data-part="rail">
            <rect x="30" y="96" width="360" height="58" rx="16" fill="var(--v-surface-alt)" stroke="var(--v-border)" stroke-width="2.4" />
            <line class="sp-v10-draw" x1="46" y1="184" x2="374" y2="184" stroke="var(--v-accent)" stroke-width="2.8" stroke-linecap="round" stroke-dasharray="7 6" />
            <line x1="68" y1="176" x2="68" y2="192" stroke="var(--v-muted)" stroke-width="2.2" stroke-linecap="round" />
            <line x1="140" y1="178" x2="140" y2="190" stroke="var(--v-muted)" stroke-width="2" stroke-linecap="round" />
            <line x1="210" y1="174" x2="210" y2="194" stroke="var(--v-accent)" stroke-width="2.6" stroke-linecap="round" />
            <line x1="280" y1="178" x2="280" y2="190" stroke="var(--v-muted)" stroke-width="2" stroke-linecap="round" />
            <line x1="352" y1="176" x2="352" y2="192" stroke="var(--v-muted)" stroke-width="2.2" stroke-linecap="round" />
          </g>
          <g data-part="lens_glow">
            <circle cx="210" cy="108" r="64" fill="var(--v-accent)" fill-opacity="0.14" />
            <circle cx="210" cy="108" r="50" fill="var(--v-surface)" stroke="var(--v-accent-soft)" stroke-width="6" />
          </g>
          <g data-part="target_glyph">
            <rect x="166" y="88" width="88" height="38" rx="10" fill="var(--v-mark-bg)" fill-opacity="0.85" stroke="var(--v-accent)" stroke-width="2" />
            <text x="210" y="114" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="18" font-weight="800" fill="var(--v-mark-ink)">${glyph}</text>
            <text x="210" y="146" text-anchor="middle" font-size="12" font-weight="700" fill="var(--v-muted)">${word}</text>
          </g>
          <g data-part="loupe_frame">
            <circle class="sp-v10-draw" cx="210" cy="108" r="54" fill="none" stroke="var(--v-accent)" stroke-width="3.2" stroke-linecap="round" />
            <path class="sp-v10-draw" d="M174 78 A44 44 0 0 1 214 64" fill="none" stroke="var(--v-ink)" stroke-width="2.2" stroke-linecap="round" />
            <line class="sp-v10-draw" x1="250" y1="146" x2="294" y2="190" stroke="var(--v-ink)" stroke-width="6" stroke-linecap="round" />
            <line x1="254" y1="150" x2="288" y2="184" stroke="var(--v-accent)" stroke-width="2.6" stroke-linecap="round" />
          </g>
          <g data-part="status_dot">
            <circle cx="72" cy="125" r="10" fill="var(--v-danger)" fill-opacity="0.18" stroke="var(--v-danger)" stroke-width="2.2" />
            <path d="M68 121 L76 129 M76 121 L68 129" stroke="var(--v-danger)" stroke-width="2.2" stroke-linecap="round" />
            <circle cx="348" cy="125" r="10" fill="var(--v-correct)" fill-opacity="0.20" stroke="var(--v-correct)" stroke-width="2.2" />
            <path class="sp-v10-draw" d="M343 125 L347 129 L354 121" fill="none" stroke="var(--v-correct)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "ed_kbbi_open_book",
      pack: PACK,
      style: STYLE,
      roles: ["hook", "pillars", "quiz", "anchor", "icon"],
      tags: ["kata_baku", "kamus", "serapan", "ejaan", "makna", "umum"],
      viewBox: "0 0 420 240",
      parts: ["cover", "left_page", "right_page", "highlight_beam", "bookmark"],
      render(params = {}) {
        const badge = escapeXml(params.badge || "KBBI");
        return wrapSvg(this, `
          <g data-part="cover">
            <rect x="42" y="42" width="336" height="164" rx="18" fill="var(--v-accent)" fill-opacity="0.14" stroke="var(--v-ink)" stroke-width="2.6" />
            <line x1="210" y1="42" x2="210" y2="206" stroke="var(--v-ink)" stroke-width="3" />
          </g>
          <g data-part="left_page">
            <path class="sp-v10-draw" d="M54 34 Q132 24 206 46 V192 Q132 176 54 188 Z"
              fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.4" stroke-linejoin="round" />
            <line x1="76" y1="68" x2="180" y2="68" stroke="var(--v-border)" stroke-width="2.6" stroke-linecap="round" />
            <line x1="76" y1="92" x2="164" y2="92" stroke="var(--v-muted)" stroke-width="2.4" stroke-linecap="round" />
            <line x1="76" y1="116" x2="176" y2="116" stroke="var(--v-border)" stroke-width="2.4" stroke-linecap="round" />
            <line x1="76" y1="140" x2="150" y2="140" stroke="var(--v-border)" stroke-width="2.4" stroke-linecap="round" />
            <rect x="76" y="154" width="54" height="20" rx="8" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="1.8" />
            <text x="103" y="168" text-anchor="middle" font-size="11" font-weight="800" fill="var(--v-accent)">${badge}</text>
          </g>
          <g data-part="right_page">
            <path class="sp-v10-draw" d="M366 34 Q288 24 214 46 V192 Q288 176 366 188 Z"
              fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.4" stroke-linejoin="round" />
            <line x1="236" y1="68" x2="340" y2="68" stroke="var(--v-border)" stroke-width="2.6" stroke-linecap="round" />
            <rect x="234" y="84" width="112" height="24" rx="7" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2" />
            <line class="sp-v10-draw" x1="244" y1="96" x2="334" y2="96" stroke="var(--v-correct)" stroke-width="2.8" stroke-linecap="round" />
            <line x1="236" y1="126" x2="336" y2="126" stroke="var(--v-muted)" stroke-width="2.4" stroke-linecap="round" />
            <line x1="236" y1="150" x2="312" y2="150" stroke="var(--v-border)" stroke-width="2.4" stroke-linecap="round" />
          </g>
          <g data-part="highlight_beam">
            <polygon points="222,42 356,74 342,118 222,94" fill="var(--v-mark-bg)" fill-opacity="0.32" />
            <circle cx="332" cy="96" r="14" fill="var(--v-correct)" fill-opacity="0.16" stroke="var(--v-correct)" stroke-width="2" />
          </g>
          <g data-part="bookmark">
            <path class="sp-v10-draw" d="M286 38 V216 L298 202 L310 216 V36 Z"
              fill="var(--v-accent)" fill-opacity="0.22" stroke="var(--v-accent)" stroke-width="2.4" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "ed_morpheme_ribbon",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "surgery", "hook", "icon"],
      tags: ["imbuhan", "morfologi", "kata_baku", "serapan", "kalimat"],
      viewBox: "0 0 420 240",
      parts: ["prefix_block", "root_block", "suffix_block", "join_arcs", "spark"],
      render(params = {}) {
        const pre = escapeXml(params.prefix || "me-");
        const rootW = escapeXml(params.root || "kata");
        const suf = escapeXml(params.suffix || "-kan");
        return wrapSvg(this, `
          <g data-part="join_arcs">
            <path class="sp-v10-draw" d="M84 88 C108 48, 170 48, 204 88" fill="none" stroke="var(--v-accent)" stroke-width="2.8" stroke-linecap="round" stroke-dasharray="6 5" />
            <path class="sp-v10-draw" d="M216 156 C250 196, 312 196, 338 156" fill="none" stroke="var(--v-correct)" stroke-width="2.8" stroke-linecap="round" stroke-dasharray="6 5" />
            <line x1="128" y1="122" x2="154" y2="122" stroke="var(--v-muted)" stroke-width="3" stroke-linecap="round" />
            <line x1="268" y1="122" x2="294" y2="122" stroke="var(--v-muted)" stroke-width="3" stroke-linecap="round" />
          </g>
          <g data-part="prefix_block">
            <rect x="34" y="92" width="94" height="60" rx="14" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.6" />
            <text x="81" y="129" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="20" font-weight="800" fill="var(--v-accent)">${pre}</text>
          </g>
          <g data-part="root_block">
            <rect x="154" y="86" width="114" height="72" rx="16" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.8" />
            <rect x="164" y="96" width="94" height="52" rx="10" fill="var(--v-surface-alt)" />
            <text x="211" y="129" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="21" font-weight="800" fill="var(--v-ink)">${rootW}</text>
          </g>
          <g data-part="suffix_block">
            <rect x="294" y="92" width="94" height="60" rx="14" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.6" />
            <text x="341" y="129" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="20" font-weight="800" fill="var(--v-correct)">${suf}</text>
          </g>
          <g data-part="spark">
            <path class="sp-v10-draw" d="M210 34 L214 44 L224 48 L214 52 L210 62 L206 52 L196 48 L206 44 Z"
              fill="var(--v-mark-bg)" stroke="var(--v-accent)" stroke-width="2" stroke-linejoin="round" />
            <circle cx="81" cy="184" r="5" fill="var(--v-accent)" fill-opacity="0.45" />
            <circle cx="341" cy="58" r="5" fill="var(--v-correct)" fill-opacity="0.45" />
          </g>
        `, params);
      },
    },

    {
      id: "ed_baku_stamp",
      pack: PACK,
      style: STYLE,
      roles: ["contrast", "quiz", "hook", "icon"],
      tags: ["kata_baku", "eyd", "serapan", "umum"],
      viewBox: "0 0 420 240",
      parts: ["card_base", "stamp_body", "stamp_ring", "ink_splash", "badge_icon"],
      render(params = {}) {
        const isDanger = params.tone === "danger";
        const col = isDanger ? "var(--v-danger)" : "var(--v-correct)";
        const bg = isDanger ? "var(--v-danger-bg)" : "var(--v-correct-bg)";
        const stampText = escapeXml(params.label || (isDanger ? "JEBAKAN" : "BAKU"));
        return wrapSvg(this, `
          <g data-part="card_base">
            <rect x="52" y="42" width="290" height="162" rx="18" fill="var(--v-surface)" stroke="var(--v-border)" stroke-width="2.6" />
            <rect x="52" y="42" width="290" height="36" rx="18" fill="var(--v-surface-alt)" />
            <line x1="76" y1="106" x2="220" y2="106" stroke="var(--v-ink)" stroke-width="2.8" stroke-linecap="round" />
            <line x1="76" y1="134" x2="190" y2="134" stroke="var(--v-muted)" stroke-width="2.4" stroke-linecap="round" />
            <line x1="76" y1="162" x2="168" y2="162" stroke="var(--v-border)" stroke-width="2.4" stroke-linecap="round" />
          </g>
          <g data-part="stamp_ring" transform="rotate(-12 246 136)">
            <rect class="sp-v10-draw" x="164" y="102" width="164" height="68" rx="14" fill="${bg}" fill-opacity="0.82" stroke="${col}" stroke-width="3" />
            <rect x="172" y="110" width="148" height="52" rx="9" fill="none" stroke="${col}" stroke-width="1.8" stroke-dasharray="5 4" />
            <text x="246" y="144" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="22" font-weight="800" fill="${col}">${stampText}</text>
          </g>
          <g data-part="stamp_body">
            <path class="sp-v10-draw" d="M294 34 C294 20, 326 20, 326 34 L318 68 H302 Z"
              fill="var(--v-accent-soft)" stroke="var(--v-ink)" stroke-width="2.5" stroke-linejoin="round" />
            <rect x="278" y="68" width="64" height="18" rx="7" fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.5" />
          </g>
          <g data-part="ink_splash">
            <circle cx="352" cy="116" r="6" fill="${col}" fill-opacity="0.35" />
            <circle cx="368" cy="136" r="4" fill="${col}" fill-opacity="0.28" />
            <circle cx="152" cy="184" r="5" fill="var(--v-accent)" fill-opacity="0.25" />
          </g>
          <g data-part="badge_icon">
            <circle cx="94" cy="60" r="10" fill="${bg}" stroke="${col}" stroke-width="2.2" />
            <path class="sp-v10-draw" d="${isDanger ? "M90 56 L98 64 M98 56 L90 64" : "M89 60 L93 64 L100 56"}"
              fill="none" stroke="${col}" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "ed_punctuation_gates",
      pack: PACK,
      style: STYLE,
      roles: ["pillars", "surgery", "contrast", "icon"],
      tags: ["tanda_baca", "koma", "kalimat", "konjungsi", "ejaan"],
      viewBox: "0 0 420 240",
      parts: ["track", "gate_comma", "gate_semi", "gate_dash", "flow_dots"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="track">
            <rect x="26" y="94" width="368" height="54" rx="27" fill="var(--v-surface-alt)" stroke="var(--v-border)" stroke-width="2.4" />
            <line class="sp-v10-draw" x1="46" y1="121" x2="374" y2="121" stroke="var(--v-muted)" stroke-width="2.5" stroke-dasharray="6 6" />
          </g>
          <g data-part="gate_comma">
            <rect x="92" y="54" width="54" height="132" rx="16" fill="var(--v-surface)" stroke="var(--v-accent)" stroke-width="2.6" />
            <circle cx="119" cy="112" r="18" fill="var(--v-accent-soft)" />
            <text x="119" y="122" text-anchor="middle" font-family="Merriweather, serif" font-size="34" font-weight="700" fill="var(--v-accent)">,</text>
          </g>
          <g data-part="gate_semi">
            <rect x="183" y="42" width="54" height="156" rx="16" fill="var(--v-surface)" stroke="var(--v-correct)" stroke-width="2.8" />
            <circle cx="210" cy="112" r="20" fill="var(--v-correct-bg)" />
            <text x="210" y="120" text-anchor="middle" font-family="Merriweather, serif" font-size="30" font-weight="700" fill="var(--v-correct)">;</text>
          </g>
          <g data-part="gate_dash">
            <rect x="274" y="54" width="54" height="132" rx="16" fill="var(--v-surface)" stroke="var(--v-ink)" stroke-width="2.6" />
            <circle cx="301" cy="112" r="18" fill="var(--v-mark-bg)" fill-opacity="0.7" />
            <text x="301" y="121" text-anchor="middle" font-family="JetBrains Mono, monospace" font-size="26" font-weight="800" fill="var(--v-ink)">—</text>
          </g>
          <g data-part="flow_dots">
            <circle cx="62" cy="121" r="7" fill="var(--v-accent)" />
            <circle cx="164" cy="121" r="6" fill="var(--v-correct)" />
            <circle cx="256" cy="121" r="6" fill="var(--v-accent)" />
            <circle cx="358" cy="121" r="7" fill="var(--v-correct)" />
          </g>
        `, params);
      },
    },

    {
      id: "ed_mirror_proof",
      pack: PACK,
      style: STYLE,
      roles: ["contrast", "hook", "surgery", "icon"],
      tags: ["kata_baku", "kalimat", "efektif", "ejaan", "umum"],
      viewBox: "0 0 420 240",
      parts: ["frame_left", "error_cross", "bridge_arrow", "frame_right", "check_glow"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="frame_left">
            <rect x="28" y="38" width="136" height="164" rx="22" fill="var(--v-danger-bg)" fill-opacity="0.45" stroke="var(--v-danger)" stroke-width="2.6" />
            <rect x="42" y="54" width="108" height="132" rx="14" fill="var(--v-surface)" stroke="var(--v-danger)" stroke-width="1.8" stroke-dasharray="5 4" />
            <path class="sp-v10-draw" d="M58 148 Q78 134 96 148 T134 148" fill="none" stroke="var(--v-danger)" stroke-width="2.8" stroke-linecap="round" />
          </g>
          <g data-part="error_cross">
            <circle cx="96" cy="98" r="24" fill="var(--v-danger)" fill-opacity="0.16" stroke="var(--v-danger)" stroke-width="2.4" />
            <path class="sp-v10-draw" d="M85 87 L107 109 M107 87 L85 109" fill="none" stroke="var(--v-danger)" stroke-width="3.2" stroke-linecap="round" />
          </g>
          <g data-part="bridge_arrow">
            <path class="sp-v10-draw" d="M174 120 H244 M232 108 L246 120 L232 132" fill="none"
              stroke="var(--v-accent)" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" />
            <circle cx="210" cy="96" r="13" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2" />
            <text x="210" y="101" text-anchor="middle" font-size="13" font-weight="800" fill="var(--v-accent)">⇄</text>
          </g>
          <g data-part="frame_right">
            <rect x="256" y="38" width="136" height="164" rx="22" fill="var(--v-correct-bg)" fill-opacity="0.48" stroke="var(--v-correct)" stroke-width="2.8" />
            <rect x="270" y="54" width="108" height="132" rx="14" fill="var(--v-surface)" stroke="var(--v-correct)" stroke-width="2" />
            <line class="sp-v10-draw" x1="286" y1="148" x2="362" y2="148" stroke="var(--v-correct)" stroke-width="3" stroke-linecap="round" />
          </g>
          <g data-part="check_glow">
            <circle cx="324" cy="98" r="26" fill="var(--v-correct)" fill-opacity="0.16" stroke="var(--v-correct)" stroke-width="2.6" />
            <path class="sp-v10-draw" d="M311 98 L320 107 L338 88" fill="none" stroke="var(--v-correct)" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round" />
          </g>
        `, params);
      },
    },

    {
      id: "ed_redline_clipboard",
      pack: PACK,
      style: STYLE,
      roles: ["quiz", "pillars", "surgery", "icon"],
      tags: ["sunting", "kalimat", "ejaan", "paragraf", "umum"],
      viewBox: "0 0 420 240",
      parts: ["board", "clip", "row_1", "row_2", "highlight_bar"],
      render(params = {}) {
        return wrapSvg(this, `
          <g data-part="board">
            <rect x="84" y="34" width="252" height="186" rx="20" fill="var(--v-surface-alt)" stroke="var(--v-ink)" stroke-width="2.6" />
            <rect x="100" y="54" width="220" height="150" rx="12" fill="var(--v-surface)" stroke="var(--v-border)" stroke-width="2" />
          </g>
          <g data-part="clip">
            <rect x="162" y="20" width="96" height="32" rx="10" fill="var(--v-accent-soft)" stroke="var(--v-accent)" stroke-width="2.5" />
            <circle cx="210" cy="34" r="6" fill="var(--v-surface)" stroke="var(--v-accent)" stroke-width="2.2" />
          </g>
          <g data-part="row_1">
            <circle cx="124" cy="88" r="10" fill="var(--v-danger-bg)" stroke="var(--v-danger)" stroke-width="2.2" />
            <path d="M120 84 L128 92 M128 84 L120 92" stroke="var(--v-danger)" stroke-width="2.2" stroke-linecap="round" />
            <line class="sp-v10-draw" x1="146" y1="88" x2="292" y2="88" stroke="var(--v-muted)" stroke-width="2.8" stroke-linecap="round" />
          </g>
          <g data-part="row_2">
            <circle cx="124" cy="128" r="10" fill="var(--v-correct-bg)" stroke="var(--v-correct)" stroke-width="2.2" />
            <path class="sp-v10-draw" d="M119 128 L123 132 L130 124" fill="none" stroke="var(--v-correct)" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" />
            <line class="sp-v10-draw" x1="146" y1="128" x2="298" y2="128" stroke="var(--v-ink)" stroke-width="2.8" stroke-linecap="round" />
          </g>
          <g data-part="highlight_bar">
            <rect x="114" y="154" width="192" height="30" rx="9" fill="var(--v-mark-bg)" fill-opacity="0.72" stroke="var(--v-accent)" stroke-width="2" />
            <line class="sp-v10-draw" x1="130" y1="169" x2="278" y2="169" stroke="var(--v-mark-ink)" stroke-width="3" stroke-linecap="round" />
          </g>
        `, params);
      },
    },
  ];

  Reg.registerPack(PACK, PROPS);
})(typeof window !== "undefined" ? window : globalThis);

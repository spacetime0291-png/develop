#!/usr/bin/env python3
"""Generator preview HTML mandiri (Dark Mode #0B1120, ramah HP 360px-480px) — 100% Python stdlib.

Menerapkan standar UI hasil review manual (pu-02-01..05) + 6 Pola Inti & 3 Modifier:
  (a) Tombol A- / 100% / A+ benar-benar menskalakan seluruh teks isi materi.
  (b) Tanpa badge 'Preview Layout Utama', tanpa '(2-3 soal/paket)', tanpa label ganda 'Zona 2'.
  (c) Sel 2 baris di tabel Gambaran Garis Besar + laci <details> tertutup default untuk detail_materi_lengkap (TABEL_LACI).
  (d) Navigasi variasi 1 deret progresif (kategori_variasi: 'Variasi'; tetap kompatibel dengan file lama multi-kelompok).
  (e) Pembahasan variasi tersembunyi default (buka lewat tombol 'Lihat Jawaban & Bedah Pola'), kotak bacaan scrollable untuk stimulus_utama_bersama, serta dukungan Zona 3 untuk 4 opsi (P vs Q) & [] (Isian Singkat).

Penggunaan:
  python3 scripts/build_preview.py --all
  python3 scripts/build_preview.py --file content/pu/pu-02-01.json
  python3 scripts/build_preview.py --subtes pu
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = REPO_ROOT / "content"
PREVIEW_DIR = REPO_ROOT / "preview"

SUPPORTED_EXTS = {".json", ".md"}
SVG_RE = re.compile(r"(<svg\b[^>]*>.*?</svg>)", re.IGNORECASE | re.DOTALL)
WIB = timezone(timedelta(hours=7))

BASE_CSS = """
  :root {
    --font-scale: 1;
    --bg: #0B1120;
    --surface: #111827;
    --surface-2: #0F172A;
    --border: #1E293B;
    --border-strong: #334155;
    --text: #E2E8F0;
    --text-muted: #94A3B8;
    --text-strong: #F8FAFC;
    --accent: #38BDF8;
    --accent-soft: #7DD3FC;
    --ok: #22C55E;
    --ok-text: #4ADE80;
    --warn-text: #FCD34D;
  }
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 12px 10px 48px;
    background: var(--bg);
    color: var(--text);
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 15px;
    line-height: 1.6;
  }
  .container {
    width: 100%;
    max-width: 460px;
    min-width: 300px;
    margin: 0 auto;
  }
  .topbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 10px;
    font-size: 12px;
    color: var(--text-muted);
    position: sticky;
    top: 0;
    z-index: 20;
    background: rgba(11, 17, 32, 0.94);
    backdrop-filter: blur(8px);
    padding: 8px 2px;
    border-bottom: 1px solid var(--border);
  }
  .topbar a {
    color: var(--accent);
    text-decoration: none;
    font-weight: 600;
    white-space: nowrap;
  }
  .font-ctrl {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: 999px;
    padding: 2px 4px;
  }
  .font-ctrl button {
    background: transparent;
    border: none;
    color: var(--text-strong);
    font-size: 12px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 999px;
    cursor: pointer;
  }
  .font-ctrl button:hover { background: #1E293B; }
  .font-ctrl .font-pct {
    font-size: 11px;
    color: var(--accent-soft);
    min-width: 34px;
    text-align: center;
    font-variant-numeric: tabular-nums;
  }
  /* Seluruh teks isi materi diskalakan via --font-scale */
  #content-root {
    font-size: calc(15px * var(--font-scale));
    line-height: 1.6;
  }
  #content-root h1 {
    margin: 0 0 8px;
    font-size: 1.32em;
    line-height: 1.3;
    color: var(--text-strong);
  }
  #content-root h2 {
    margin: 0 0 8px;
    font-size: 1.04em;
    color: var(--accent-soft);
  }
  #content-root h3 {
    margin: 12px 0 6px;
    font-size: 0.96em;
    color: var(--text-strong);
  }
  #content-root p { margin: 0 0 8px; font-size: 1em; }
  #content-root p:last-child { margin-bottom: 0; }
  #content-root ul, #content-root ol { margin: 6px 0 10px 18px; padding: 0; font-size: 1em; }
  #content-root li { margin-bottom: 5px; }
  .badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    background: #1E293B;
    border: 1px solid var(--border-strong);
    color: var(--accent-soft);
    font-size: 0.74em;
    font-weight: 600;
  }
  .badge-freq {
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    background: rgba(245, 158, 11, 0.14);
    border: 1px solid rgba(245, 158, 11, 0.4);
    color: var(--warn-text);
    font-size: 0.75em;
    font-weight: 600;
  }
  .meta-row {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    align-items: center;
    margin-bottom: 6px;
  }
  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 14px;
    margin-bottom: 12px;
  }
  .card-soft {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 11px 12px;
    margin-top: 10px;
  }
  code {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.88em;
    background: #1E293B;
    padding: 1px 5px;
    border-radius: 4px;
    color: #FDE68A;
  }
  pre {
    background: #020617;
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 10px 12px;
    overflow-x: auto;
    font-size: 0.82em;
    line-height: 1.5;
  }
  .svg-wrap {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 8px;
    margin: 10px 0;
    overflow-x: auto;
    text-align: center;
  }
  .svg-wrap svg {
    max-width: 100%;
    height: auto;
    display: inline-block;
  }
  .table-wrap {
    width: 100%;
    overflow-x: auto;
    margin: 8px 0;
    border-radius: 10px;
    border: 1px solid var(--border-strong);
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.85em;
    line-height: 1.42;
  }
  th, td {
    border-bottom: 1px solid var(--border);
    border-right: 1px solid var(--border);
    padding: 8px 7px;
    text-align: left;
    vertical-align: top;
  }
  th:last-child, td:last-child { border-right: none; }
  tr:last-child td { border-bottom: none; }
  th {
    background: #1E293B;
    color: var(--text-strong);
    font-weight: 700;
    font-size: 0.92em;
  }
  .cell-top {
    font-weight: 700;
    color: var(--text-strong);
    margin-bottom: 3px;
  }
  .cell-sub {
    color: var(--text-muted);
    font-size: 0.93em;
  }
  .cell-err-top {
    font-weight: 600;
    color: #FCA5A5;
    margin-bottom: 3px;
  }
  .cell-simbol {
    display: inline-block;
    margin-left: 4px;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.88em;
    color: var(--accent-soft);
    background: #1E293B;
    padding: 0 5px;
    border-radius: 4px;
    font-weight: 600;
  }
  /* Navigasi variasi 2 baris ringkas */
  .var-nav {
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin: 10px 0 12px;
  }
  .var-nav-row {
    display: flex;
    align-items: center;
    gap: 6px;
    flex-wrap: nowrap;
    overflow-x: auto;
    padding-bottom: 2px;
  }
  .var-nav-label {
    font-size: 0.74em;
    font-weight: 700;
    color: var(--text-muted);
    white-space: nowrap;
    min-width: 96px;
    flex-shrink: 0;
  }
  .var-pills {
    display: flex;
    gap: 4px;
    flex-wrap: nowrap;
  }
  .var-nav-single {
    flex-wrap: wrap;
    overflow-x: visible;
  }
  .var-nav-single .var-pills {
    flex-wrap: wrap;
    gap: 6px;
  }
  .var-pill {
    border: 1px solid var(--border-strong);
    background: var(--surface-2);
    color: var(--text);
    border-radius: 8px;
    padding: 5px 8px;
    font-size: 0.78em;
    font-weight: 700;
    cursor: pointer;
    white-space: nowrap;
    min-width: 34px;
    text-align: center;
  }
  .var-pill.active {
    background: #0284C7;
    border-color: var(--accent);
    color: #FFFFFF;
  }
  .var-panel { display: none; }
  .var-panel.active { display: block; }
  .opsi-item {
    display: flex;
    gap: 8px;
    padding: 8px 10px;
    margin-bottom: 6px;
    border-radius: 10px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    font-size: 0.94em;
  }
  .opsi-item.benar {
    border-color: var(--ok);
    background: rgba(20, 83, 45, 0.35);
  }
  .opsi-label {
    font-weight: 700;
    color: var(--accent);
    min-width: 18px;
  }
  .opsi-item.benar .opsi-label { color: var(--ok-text); }
  .btn-toggle {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    width: 100%;
    margin-top: 8px;
    padding: 9px 12px;
    border-radius: 10px;
    border: 1px solid var(--border-strong);
    background: #1E293B;
    color: var(--accent-soft);
    font-size: 0.88em;
    font-weight: 600;
    cursor: pointer;
  }
  .btn-toggle:hover { border-color: var(--accent); }
  .reveal-box {
    display: none;
    margin-top: 10px;
    padding-top: 10px;
    border-top: 1px dashed var(--border-strong);
  }
  .reveal-box.open { display: block; }
  .katex-display { overflow-x: auto; overflow-y: hidden; padding: 4px 0; }
  .index-link {
    display: block;
    text-decoration: none;
    color: inherit;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px 14px;
    margin-bottom: 8px;
  }
  .index-link:hover { border-color: var(--accent); }
  .index-title { font-weight: 600; color: var(--text-strong); margin-bottom: 2px; font-size: 0.96em; }
  .index-meta { font-size: 0.78em; color: var(--text-muted); }
  .filter-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 5px;
    margin-bottom: 12px;
  }
  .filter-chip {
    background: var(--surface);
    border: 1px solid var(--border-strong);
    color: var(--text-muted);
    border-radius: 999px;
    padding: 4px 10px;
    font-size: 0.76em;
    font-weight: 600;
    cursor: pointer;
  }
  .filter-chip.active {
    background: #0284C7;
    border-color: var(--accent);
    color: #fff;
  }
  /* Laci referensi detail_materi_lengkap (TABEL_LACI) */
  details.drawer-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 14px;
    margin-bottom: 12px;
    overflow: hidden;
  }
  details.drawer-card > summary {
    list-style: none;
    cursor: pointer;
    padding: 13px 14px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-weight: 700;
    font-size: 0.96em;
    color: var(--accent-soft);
    background: var(--surface);
  }
  details.drawer-card > summary::-webkit-details-marker { display: none; }
  details.drawer-card > summary::after {
    content: "▸";
    color: var(--accent);
    font-size: 1em;
    flex-shrink: 0;
    transition: transform 0.15s ease;
  }
  details.drawer-card[open] > summary::after { transform: rotate(90deg); }
  .drawer-body {
    padding: 0 12px 12px;
    border-top: 1px solid var(--border);
  }
  details.drawer-group {
    background: var(--surface-2);
    border: 1px solid var(--border-strong);
    border-radius: 10px;
    margin-top: 10px;
    overflow: hidden;
  }
  details.drawer-group > summary {
    list-style: none;
    cursor: pointer;
    padding: 9px 11px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-weight: 600;
    font-size: 0.89em;
    color: var(--text-strong);
  }
  details.drawer-group > summary::-webkit-details-marker { display: none; }
  details.drawer-group > summary::after {
    content: "+";
    color: var(--accent-soft);
    font-weight: 700;
    flex-shrink: 0;
  }
  details.drawer-group[open] > summary::after { content: "−"; }
  .drawer-group-body {
    padding: 0 10px 10px;
    border-top: 1px solid var(--border);
  }
  .drawer-item {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 9px 10px;
    margin-top: 8px;
    font-size: 0.88em;
    line-height: 1.48;
  }
  .drawer-item-title {
    font-weight: 700;
    color: var(--text-strong);
    margin-bottom: 4px;
  }
  .drawer-field {
    margin-top: 5px;
    color: var(--text);
  }
  .drawer-field-label {
    font-size: 0.82em;
    font-weight: 700;
    color: var(--text-muted);
    display: block;
    margin-bottom: 1px;
  }
  .drawer-field-trap .drawer-field-label { color: #FCA5A5; }
  /* Kotak bacaan stimulus_utama_bersama (ramah HP 360px) */
  .passage-box {
    background: var(--surface-2);
    border: 1px solid var(--border-strong);
    border-left: 3px solid var(--accent);
    border-radius: 10px;
    padding: 12px 13px;
    max-height: 360px;
    overflow-y: auto;
    font-size: 0.94em;
    line-height: 1.65;
    -webkit-overflow-scrolling: touch;
  }
  .passage-hint {
    font-size: 0.74em;
    color: var(--text-muted);
    margin-bottom: 6px;
  }
  /* Format Isian Singkat di Zona 3 */
  .short-answer-box {
    background: var(--surface-2);
    border: 1px dashed var(--border-strong);
    border-radius: 10px;
    padding: 10px 12px;
    margin: 8px 0 6px;
  }
  .short-answer-label {
    font-size: 0.76em;
    font-weight: 700;
    color: var(--accent-soft);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 6px;
  }
  .short-answer-input {
    width: 100%;
    background: var(--bg);
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    color: var(--text-strong);
    padding: 8px 10px;
    font-size: 0.92em;
    font-family: inherit;
  }
  .short-answer-input:focus {
    outline: none;
    border-color: var(--accent);
  }
  .soal-meta-badge {
    display: inline-block;
    margin-left: 6px;
    padding: 1px 7px;
    border-radius: 999px;
    background: #1E293B;
    border: 1px solid var(--border-strong);
    color: var(--text-muted);
    font-size: 0.72em;
    font-weight: 600;
    vertical-align: middle;
  }
  .footer {
    margin-top: 20px;
    text-align: center;
    font-size: 11px;
    color: #64748B;
  }
"""

KATEX_HEAD = """
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" />
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js"></script>
  <script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js"
    onload="renderMathInElement(document.body,{delimiters:[{left:'$$',right:'$$',display:true},{left:'$',right:'$',display:false}],throwOnError:false});"></script>
"""

INTERACTIVE_JS = """
<script>
  (function () {
    const scales = [0.85, 0.92, 1, 1.1, 1.2, 1.32];
    let idx = 2;
    const root = document.documentElement;
    const pct = document.getElementById('font-pct');
    function applyScale() {
      const s = scales[idx];
      root.style.setProperty('--font-scale', String(s));
      if (pct) pct.textContent = Math.round(s * 100) + '%';
    }
    const btnDec = document.getElementById('font-dec');
    const btnReset = document.getElementById('font-reset');
    const btnInc = document.getElementById('font-inc');
    if (btnDec) btnDec.addEventListener('click', () => { if (idx > 0) { idx--; applyScale(); } });
    if (btnReset) btnReset.addEventListener('click', () => { idx = 2; applyScale(); });
    if (btnInc) btnInc.addEventListener('click', () => { if (idx < scales.length - 1) { idx++; applyScale(); } });

    // Tab variasi
    const pills = document.querySelectorAll('.var-pill[data-target]');
    const panels = document.querySelectorAll('.var-panel');
    pills.forEach((pill) => {
      pill.addEventListener('click', () => {
        const target = pill.getAttribute('data-target');
        pills.forEach((p) => p.classList.toggle('active', p === pill));
        panels.forEach((pn) => pn.classList.toggle('active', pn.id === target));
      });
    });

    // Toggle pembahasan tersembunyi default
    document.querySelectorAll('.btn-toggle[data-reveal]').forEach((btn) => {
      const labelClosed = btn.getAttribute('data-label-closed') || 'Lihat Jawaban & Bedah Pola';
      const labelOpen = btn.getAttribute('data-label-open') || 'Sembunyikan Pembahasan';
      btn.addEventListener('click', () => {
        const box = document.getElementById(btn.getAttribute('data-reveal'));
        if (!box) return;
        const isOpen = box.classList.toggle('open');
        btn.textContent = isOpen ? labelOpen : labelClosed;
      });
    });

    // Filter index
    document.querySelectorAll('.filter-chip[data-subtes]').forEach((chip) => {
      chip.addEventListener('click', () => {
        const sub = chip.getAttribute('data-subtes');
        document.querySelectorAll('.filter-chip').forEach((c) => c.classList.toggle('active', c === chip));
        document.querySelectorAll('.index-link[data-subtes]').forEach((link) => {
          link.style.display = (sub === 'ALL' || link.getAttribute('data-subtes') === sub) ? 'block' : 'none';
        });
      });
    });
  })();
</script>
"""


def clean_freq_label(raw: str) -> str:
    """Hapus teks '(2–3 soal/paket)' atau sejenisnya, sisakan nilai frekuensi bersih."""
    cleaned = re.sub(r"\s*\([^)]*soal\s*/\s*paket[^)]*\)", "", raw, flags=re.IGNORECASE).strip()
    return cleaned or raw.strip()


def render_inline_md(text: str) -> str:
    """Render inline markdown ringan (`code`, **bold**, *italic*) dengan aman + SVG utuh."""
    parts = SVG_RE.split(text)
    out: list[str] = []
    for part in parts:
        if not part:
            continue
        if SVG_RE.fullmatch(part):
            out.append(f'<div class="svg-wrap">{part}</div>')
        else:
            escaped = html.escape(part)
            escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
            escaped = re.sub(r"\*\*((?:(?!\*\*)[^\n])+?)\*\*", r"<strong>\1</strong>", escaped)
            escaped = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", escaped)
            escaped = escaped.replace("\n", "<br />")
            out.append(escaped)
    return "".join(out)


def render_block_md(text: str) -> str:
    """Render markdown blok (paragraf, list, heading, tabel) secara ringkas."""
    lines = text.splitlines()
    out: list[str] = []
    in_table = False
    table_rows: list[str] = []
    in_list = False

    def flush_list() -> None:
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    def flush_table() -> None:
        nonlocal in_table, table_rows
        if not in_table:
            return
        rows_html = []
        for idx, row in enumerate(table_rows):
            cells = [c.strip() for c in row.strip().strip("|").split("|")]
            if idx == 1 and all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            tag = "th" if idx == 0 else "td"
            row_cells = "".join(f"<{tag}>{render_inline_md(c)}</{tag}>" for c in cells)
            rows_html.append(f"<tr>{row_cells}</tr>")
        out.append(f'<div class="table-wrap"><table>{"".join(rows_html)}</table></div>')
        in_table = False
        table_rows = []

    for line in lines:
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            flush_list()
            in_table = True
            table_rows.append(s)
            continue
        flush_table()
        if not s:
            flush_list()
            continue
        if s.startswith("### "):
            flush_list()
            out.append(f"<h3>{render_inline_md(s[4:].strip())}</h3>")
        elif s.startswith("## "):
            flush_list()
            out.append(f"<h2>{render_inline_md(s[3:].strip())}</h2>")
        elif s.startswith("# "):
            flush_list()
            out.append(f"<h1>{render_inline_md(s[2:].strip())}</h1>")
        elif re.match(r"^[-*•]\s+", s):
            if not in_list:
                out.append("<ul>")
                in_list = True
            item_text = re.sub(r"^[-*•]\s+", "", s)
            out.append(f"<li>{render_inline_md(item_text)}</li>")
        else:
            flush_list()
            out.append(f"<p>{render_inline_md(s)}</p>")
    flush_list()
    flush_table()
    return "".join(out)


def render_visual(visual: object) -> str:
    if not isinstance(visual, dict):
        return ""
    kode = str(visual.get("kode") or "")
    caption = str(visual.get("caption") or "")
    if not kode:
        return ""
    cap_html = f'<div class="cell-sub" style="margin-top:6px;">{render_inline_md(caption)}</div>' if caption else ""
    if "<svg" in kode.lower():
        return f'<div class="svg-wrap">{kode}{cap_html}</div>'
    return f'<pre>{html.escape(kode)}</pre>{cap_html}'


def render_tabel_garis_besar(tabel: dict) -> str:
    judul = str(tabel.get("judul") or "Gambaran Garis Besar")
    labels = tabel.get("label_kolom") or {}
    c1 = str(labels.get("kolom_1") or "Pola & Contoh")
    c2 = str(labels.get("kolom_2") or "Cara Baca")
    c3 = str(labels.get("kolom_3") or "Dilanggar Jika")
    rows_html = []
    for b in tabel.get("baris") or []:
        if not isinstance(b, dict):
            continue
        nama_pola = html.escape(str(b.get("nama_pola") or ""))
        simbol = str(b.get("simbol") or "").strip()
        simbol_html = f'<span class="cell-simbol">{html.escape(simbol)}</span>' if simbol else ""
        contoh = render_inline_md(str(b.get("contoh") or ""))
        cara_baca = render_inline_md(str(b.get("cara_baca") or ""))
        aturan_salah = render_inline_md(str(b.get("aturan_salah") or ""))
        contoh_salah = render_inline_md(str(b.get("contoh_salah") or ""))

        col1 = f'<div class="cell-top">{nama_pola}{simbol_html}</div>'
        if contoh:
            col1 += f'<div class="cell-sub">{contoh}</div>'
        col3 = f'<div class="cell-err-top">{aturan_salah}</div>'
        if contoh_salah:
            col3 += f'<div class="cell-sub">{contoh_salah}</div>'
        rows_html.append(f"<tr><td>{col1}</td><td>{cara_baca}</td><td>{col3}</td></tr>")

    catatan_atas = tabel.get("catatan_atas_markdown")
    catatan_bawah = tabel.get("catatan_bawah_markdown")
    parts = [f"<h2>{html.escape(judul)}</h2>"]
    if catatan_atas:
        parts.append(render_block_md(str(catatan_atas)))
    parts.append(
        '<div class="table-wrap"><table>'
        f"<thead><tr><th>{html.escape(c1)}</th><th>{html.escape(c2)}</th><th>{html.escape(c3)}</th></tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody>"
        "</table></div>"
    )
    if catatan_bawah:
        parts.append(render_block_md(str(catatan_bawah)))
    return f'<div class="card">{"".join(parts)}</div>'


def render_detail_materi_laci(dml: dict, force_closed: bool = False) -> str:
    """Render detail_materi_lengkap sebagai laci <details> ramah HP 360px (tertutup default)."""
    kelompok = dml.get("kelompok") or []
    if not isinstance(kelompok, list) or not kelompok:
        return ""
    judul_blok = str(dml.get("judul_blok") or "Laci Referensi Lengkap")
    subjudul = str(dml.get("subjudul_ringkas") or "").strip()
    labels = dml.get("label_kolom") or {}
    l1 = str(labels.get("kolom_1") or "Aturan / Poin")
    l2 = str(labels.get("kolom_2") or "Contoh Penerapan")
    l3 = str(labels.get("kolom_3") or "Jebakan / Catatan")

    groups_html: list[str] = []
    any_open = False
    for k in kelompok:
        if not isinstance(k, dict):
            continue
        nama_k = html.escape(str(k.get("nama_kelompok") or "Kelompok"))
        ringkasan_k = str(k.get("ringkasan_kelompok") or "").strip()
        is_open = False if force_closed else bool(k.get("buka_default"))
        if is_open:
            any_open = True
        open_attr = " open" if is_open else ""

        items_html: list[str] = []
        for b in k.get("butir") or []:
            if not isinstance(b, dict):
                continue
            judul_p = html.escape(str(b.get("judul_poin") or ""))
            penjelasan = str(b.get("penjelasan_singkat") or "").strip()
            contoh = str(b.get("contoh_penerapan") or "").strip()
            jebakan = str(b.get("jebakan_atau_catatan") or "").strip()

            parts = []
            if judul_p:
                parts.append(f'<div class="drawer-item-title">{judul_p}</div>')
            if penjelasan:
                parts.append(
                    f'<div class="drawer-field"><span class="drawer-field-label">{html.escape(l1)}</span>'
                    f'{render_inline_md(penjelasan)}</div>'
                )
            if contoh:
                parts.append(
                    f'<div class="drawer-field"><span class="drawer-field-label">{html.escape(l2)}</span>'
                    f'{render_inline_md(contoh)}</div>'
                )
            if jebakan:
                parts.append(
                    f'<div class="drawer-field drawer-field-trap"><span class="drawer-field-label">{html.escape(l3)}</span>'
                    f'{render_inline_md(jebakan)}</div>'
                )
            if b.get("visual"):
                parts.append(render_visual(b["visual"]))
            items_html.append(f'<div class="drawer-item">{"".join(parts)}</div>')

        ringkasan_html = f'<div class="cell-sub" style="margin-top:6px;">{render_inline_md(ringkasan_k)}</div>' if ringkasan_k else ""
        groups_html.append(
            f'<details class="drawer-group"{open_attr}>'
            f"<summary>{nama_k}</summary>"
            f'<div class="drawer-group-body">{ringkasan_html}{"".join(items_html)}</div>'
            "</details>"
        )

    if not groups_html:
        return ""
    outer_open_attr = " open" if (any_open and not force_closed) else ""
    sub_html = f'<div class="cell-sub" style="margin-top:8px;">{render_inline_md(subjudul)}</div>' if subjudul else ""
    return (
        f'<details class="drawer-card"{outer_open_attr}>'
        f"<summary>{html.escape(judul_blok)}</summary>"
        f'<div class="drawer-body">{sub_html}{"".join(groups_html)}</div>'
        "</details>"
    )


def render_stimulus_utama_bersama(stimulus: str) -> str:
    """Render stimulus_utama_bersama dalam kotak bacaan scrollable ramah HP 360px."""
    cleaned = stimulus.strip()
    if not cleaned:
        return ""
    return (
        '<div class="card"><h2>Wacana Utama</h2>'
        '<div class="passage-hint">Geser di dalam kotak untuk membaca seluruh teks.</div>'
        f'<div class="passage-box">{render_block_md(cleaned)}</div></div>'
    )


def render_three_zone_page(data: dict) -> tuple[str, str]:
    kode = str(data.get("kode_subbab") or "")
    subtes = str(data.get("subtes") or "")
    judul = str(data.get("judul_subbab") or kode)
    klas = str(data.get("klasifikasi_materi") or "")
    z1 = data.get("zona_1_peta_taktis") or {}
    frek = clean_freq_label(str(z1.get("frekuensi_utbk") or ""))

    badges = []
    if subtes:
        badges.append(f'<span class="badge">{html.escape(subtes)}</span>')
    if klas:
        badges.append(f'<span class="badge">{html.escape(klas)}</span>')
    if frek:
        badges.append(f'<span class="badge-freq">🔥 Frekuensi UTBK: {html.escape(frek)}</span>')

    # Header card (tanpa badge 'Preview Layout Utama', tanpa '(2-3 soal/paket)')
    body = [
        '<div class="card">'
        f'<div class="meta-row">{"".join(badges)}</div>'
        f"<h1>{html.escape(judul)}</h1>"
        + (f'<div class="cell-sub">{html.escape(str(data.get("bab")))}</div>' if data.get("bab") else "")
        + "</div>"
    ]

    # Pemantik Cepat (exam_hook)
    hook = z1.get("exam_hook")
    if isinstance(hook, dict) and hook.get("pertanyaan_pemantik"):
        opsi_html = []
        ans_idx = hook.get("jawaban_benar_index")
        for i, op in enumerate(hook.get("opsi_cepat") or []):
            cls = "opsi-item benar" if i == ans_idx else "opsi-item"
            opsi_html.append(f'<div class="{cls}"><div>{render_inline_md(str(op))}</div></div>')
        penjelasan = str(hook.get("penjelasan_kilat") or "")
        body.append(
            '<div class="card"><h2>Pemantik Cepat</h2>'
            f"{render_block_md(str(hook['pertanyaan_pemantik']))}"
            '<div style="margin-top:8px;">'
            f'<button type="button" class="btn-toggle" data-reveal="hook-reveal" '
            'data-label-closed="Lihat Jawaban Pemantik" data-label-open="Sembunyikan Jawaban">'
            "Lihat Jawaban Pemantik</button>"
            f'<div class="reveal-box" id="hook-reveal">{"".join(opsi_html)}{render_block_md(penjelasan)}</div>'
            "</div></div>"
        )

    # Tabel Gambaran Garis Besar (terbuka) + Laci detail_materi_lengkap (tertutup default)
    tabel = z1.get("tabel_garis_besar")
    dml = z1.get("detail_materi_lengkap")
    has_tabel = isinstance(tabel, dict) and bool(tabel.get("baris"))
    has_dml = isinstance(dml, dict) and bool(dml.get("kelompok"))

    if has_tabel:
        body.append(render_tabel_garis_besar(tabel))
    elif z1.get("konsep_inti_markdown"):
        body.append(
            f'<div class="card"><h2>Gambaran Garis Besar</h2>{render_block_md(str(z1["konsep_inti_markdown"]))}</div>'
        )

    if has_dml:
        body.append(render_detail_materi_laci(dml, force_closed=has_tabel))

    if z1.get("visual"):
        body.append(f'<div class="card">{render_visual(z1["visual"])}</div>')

    # Radar jebakan
    jebakan = z1.get("radar_jebakan_utbk") or []
    if isinstance(jebakan, list) and jebakan:
        li = "".join(f"<li>{render_inline_md(str(j))}</li>" for j in jebakan)
        body.append(f'<div class="card"><h2>Yang Sering Bikin Terkecoh</h2><ul>{li}</ul></div>')

    # Wacana Utama Bersama (stimulus_utama_bersama, mis. T4 LIP/LBE)
    stimulus_bersama = z1.get("stimulus_utama_bersama")
    if isinstance(stimulus_bersama, str) and stimulus_bersama.strip():
        body.append(render_stimulus_utama_bersama(stimulus_bersama))

    # Zona 2 — Variasi Inti (tanpa label ganda 'Zona 2', nav ringkas, pembahasan tersembunyi default)
    variasi_list = data.get("zona_2_variasi_inti") or []
    if isinstance(variasi_list, list) and variasi_list:
        groups: dict[str, list[dict]] = {}
        for v in variasi_list:
            if not isinstance(v, dict):
                continue
            cat = str(v.get("kategori_variasi") or "Umum").strip()
            # Pendekkan label supaya sejajar rapi di 360px
            cat_short = cat.replace("Sangat Sulit & Tricky", "Sulit").replace(" • ", " / ")
            groups.setdefault(cat_short, []).append(v)

        single_row = len(groups) == 1
        nav_rows = []
        panels_html = []
        first_id = None
        for g_label, items in groups.items():
            pills_html = []
            for v in items:
                no = v.get("nomor_variasi") or (len(panels_html) + 1)
                pid = f"var-{no}"
                is_first = first_id is None
                if is_first:
                    first_id = pid
                active_cls = " active" if is_first else ""
                pills_html.append(
                    f'<button type="button" class="var-pill{active_cls}" data-target="{pid}">V{html.escape(str(no))}</button>'
                )

                nama = str(v.get("nama_variasi") or f"Variasi {no}")
                stimulus = str(v.get("stimulus_mini") or "")
                tebak = v.get("tebak_cepat") or {}
                opsi_tebak = tebak.get("opsi") or []
                ans_idx = tebak.get("jawaban_benar_index")

                opsi_plain_html = []
                opsi_solved_html = []
                for oi, op in enumerate(opsi_tebak):
                    opsi_plain_html.append(f'<div class="opsi-item"><div>{render_inline_md(str(op))}</div></div>')
                    cls = "opsi-item benar" if oi == ans_idx else "opsi-item"
                    opsi_solved_html.append(f'<div class="{cls}"><div>{render_inline_md(str(op))}</div></div>')

                bedah = str(v.get("bedah_pola_markdown") or "")
                kunci = str(v.get("kunci_pembeda") or "")
                reveal_id = f"rev-{pid}"

                panel_parts = [
                    f'<div class="var-panel{active_cls}" id="{pid}">',
                    f"<h3>V{html.escape(str(no))}. {html.escape(nama)}</h3>",
                    render_block_md(stimulus),
                    render_visual(v.get("visual")),
                    "".join(opsi_plain_html),
                    f'<button type="button" class="btn-toggle" data-reveal="{reveal_id}" '
                    'data-label-closed="Lihat Jawaban &amp; Bedah Pola" data-label-open="Sembunyikan Pembahasan">'
                    "Lihat Jawaban &amp; Bedah Pola</button>",
                    f'<div class="reveal-box" id="{reveal_id}">',
                    "".join(opsi_solved_html) if opsi_solved_html else "",
                    render_block_md(bedah),
                    (f'<div class="card-soft">{render_block_md(kunci)}</div>' if kunci else ""),
                    "</div></div>",
                ]
                panels_html.append("".join(panel_parts))

            if single_row:
                nav_rows.append(
                    f'<div class="var-nav-row var-nav-single"><div class="var-pills">{"".join(pills_html)}</div></div>'
                )
            else:
                nav_rows.append(
                    f'<div class="var-nav-row"><span class="var-nav-label">{html.escape(g_label)}</span>'
                    f'<div class="var-pills">{"".join(pills_html)}</div></div>'
                )

        body.append(
            '<div class="card"><h2>Variasi Soal</h2>'
            f'<div class="var-nav">{"".join(nav_rows)}</div>'
            f'{"".join(panels_html)}'
            "</div>"
        )

    # Ringkasan Kontras Cepat
    kontras = data.get("ringkasan_kontras_cepat_markdown")
    if kontras:
        body.append(f'<div class="card"><h2>Ringkasan Kontras Cepat</h2>{render_block_md(str(kontras))}</div>')

    # Zona 3 — Uji Pemahaman (mendukung 5 opsi, 4 opsi P vs Q, dan [] Isian Singkat)
    soal_list = data.get("zona_3_uji_pemahaman") or []
    if isinstance(soal_list, list) and soal_list:
        soal_cards = []
        for s in soal_list:
            if not isinstance(s, dict):
                continue
            no = s.get("nomor_soal") or (len(soal_cards) + 1)
            pertanyaan = str(s.get("pertanyaan_markdown") or "")
            opsi = s.get("opsi_jawaban")
            if not isinstance(opsi, list):
                opsi = []
            kunci = str(s.get("kunci_jawaban") or "").strip()
            kunci_display = kunci if len(opsi) == 0 else kunci.upper()
            bedah = str(s.get("bedah_cepat_markdown") or "")
            rev_id = f"rev-soal-{no}"

            tipe_badge = ""
            if len(opsi) == 0:
                tipe_badge = '<span class="soal-meta-badge">Isian Singkat</span>'
                opsi_block = (
                    '<div class="short-answer-box">'
                    '<div class="short-answer-label">Jawaban Isian Singkat</div>'
                    f'<input type="text" class="short-answer-input" placeholder="Tulis jawaban angka/kata singkat..." aria-label="Jawaban isian singkat soal {html.escape(str(no))}" />'
                    "</div>"
                )
            else:
                if len(opsi) == 4:
                    tipe_badge = '<span class="soal-meta-badge">P vs Q (A–D)</span>'
                opsi_block = "".join(
                    f'<div class="opsi-item"><div>{render_inline_md(str(o))}</div></div>' for o in opsi
                )

            soal_cards.append(
                '<div class="card">'
                f"<h3>Soal {html.escape(str(no))}{tipe_badge}</h3>"
                f"{render_visual(s.get('visual'))}"
                f"{render_block_md(pertanyaan)}"
                f"{opsi_block}"
                f'<button type="button" class="btn-toggle" data-reveal="{rev_id}" '
                'data-label-closed="Lihat Kunci &amp; Pembahasan" data-label-open="Sembunyikan Pembahasan">'
                "Lihat Kunci &amp; Pembahasan</button>"
                f'<div class="reveal-box" id="{rev_id}">'
                f'<p><strong>Kunci Jawaban: {html.escape(kunci_display)}</strong></p>'
                f"{render_block_md(bedah)}"
                "</div></div>"
            )
        body.append(f"<h3>Uji Pemahaman ({len(soal_cards)} Soal)</h3>" + "".join(soal_cards))

    return judul, "\n".join(body)


def render_markdown_page(md_text: str, source_rel: str) -> tuple[str, str]:
    title = source_rel
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            title = s[2:].strip()
            break
    return title, f'<div class="card">{render_block_md(md_text)}</div>'


def wrap_html(title: str, body_html: str, source_rel: str, is_index: bool = False) -> str:
    now_str = datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB")
    left = (
        '<span class="badge">Daftar Preview</span>'
        if is_index
        else '<a href="index.html">&larr; Daftar</a>'
    )
    font_ctrl = (
        '<div class="font-ctrl" aria-label="Ukuran teks">'
        '<button type="button" id="font-dec">A-</button>'
        '<span class="font-pct" id="font-pct">100%</span>'
        '<button type="button" id="font-reset">100%</button>'
        '<button type="button" id="font-inc">A+</button>'
        "</div>"
    )
    return f"""<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)} — Preview UTBK</title>
  <style>{BASE_CSS}</style>{KATEX_HEAD}
</head>
<body>
  <main class="container">
    <div class="topbar">
      {left}
      {font_ctrl}
    </div>
    <div id="content-root">
      {body_html}
    </div>
    <div class="footer">{html.escape(source_rel)} &middot; {now_str}</div>
  </main>
  {INTERACTIVE_JS}
</body>
</html>
"""


def build_file(path: Path) -> tuple[str, Path, str, str]:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    try:
        source_rel = path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        source_rel = path.name

    raw = path.read_text(encoding="utf-8")
    subtes = "LAIN"
    if path.suffix.lower() == ".json":
        data = json.loads(raw)
        if isinstance(data, dict):
            title, body_html = render_three_zone_page(data)
            sub_raw = str(data.get("kode_subbab") or path.stem).split("-")[0].upper()
            subtes = sub_raw if sub_raw else "LAIN"
        else:
            title, body_html = source_rel, f'<div class="card"><pre>{html.escape(raw[:4000])}</pre></div>'
    else:
        title, body_html = render_markdown_page(raw, source_rel)

    out_path = PREVIEW_DIR / f"{path.stem}.html"
    out_path.write_text(wrap_html(title, body_html, source_rel), encoding="utf-8")
    return title, out_path, source_rel, subtes


def build_index(entries: list[tuple[str, Path, str, str]]) -> Path:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    subtes_order = sorted({e[3] for e in entries})
    chips = ['<button type="button" class="filter-chip active" data-subtes="ALL">Semua</button>']
    for sub in subtes_order:
        chips.append(f'<button type="button" class="filter-chip" data-subtes="{html.escape(sub)}">{html.escape(sub)}</button>')

    cards = []
    for title, out_path, source_rel, sub in entries:
        cards.append(
            f'<a class="index-link" data-subtes="{html.escape(sub)}" href="{html.escape(out_path.name)}">'
            f'<div class="index-title">{html.escape(title)}</div>'
            f'<div class="index-meta">{html.escape(sub)} &middot; {html.escape(source_rel)}</div>'
            "</a>"
        )
    body = (
        '<div class="card"><h1>Preview Materi UTBK</h1>'
        f'<p>Total {len(entries)} modul siap pratinjau di layar HP 360px (Dark Mode).</p></div>'
        f'<div class="filter-bar">{"".join(chips)}</div>'
        + "".join(cards)
    )
    index_path = PREVIEW_DIR / "index.html"
    index_path.write_text(
        wrap_html("Daftar Preview UTBK", body, "preview/index.html", is_index=True),
        encoding="utf-8",
    )
    return index_path


def collect_files(file_arg: str | None, subtes_arg: str | None, scan_all: bool) -> list[Path]:
    if file_arg:
        p = Path(file_arg)
        if not p.is_absolute():
            p = (REPO_ROOT / p).resolve()
        return [p]
    if subtes_arg:
        d = CONTENT_DIR / subtes_arg.lower()
        if not d.exists():
            return []
        return sorted(p for p in d.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)
    if scan_all:
        if not CONTENT_DIR.exists():
            return []
        return sorted(p for p in CONTENT_DIR.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)
    return []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build preview HTML 360px dari content/.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", help="Path file tertentu yang akan dirender.")
    group.add_argument("--subtes", help="Kode subtes di content/ (mis. pu, pk, lbe).")
    group.add_argument("--all", action="store_true", help="Render semua file .json/.md di content/.")
    args = parser.parse_args(argv)

    files = collect_files(args.file, args.subtes, args.all)
    if not files:
        print("FAIL: Tidak ada file yang ditemukan untuk dirender.")
        return 1

    entries: list[tuple[str, Path, str, str]] = []
    for path in files:
        if not path.exists():
            print(f"FAIL: File tidak ditemukan: {path}")
            return 1
        entry = build_file(path)
        entries.append(entry)
        rel_out = entry[1].relative_to(REPO_ROOT).as_posix()
        print(f"BUILT {rel_out} (dari {entry[2]})")

    # Jika build sebagian (--file), tetap perbarui index dengan seluruh html yang ada?
    # Cukup bangun index dari file yang baru dibuild agar deterministik bila --all,
    # atau gabungkan dengan seluruh file di preview/ jika --file.
    if args.all:
        index_entries = entries
    else:
        seen = {e[1].name: e for e in entries}
        for existing in sorted(PREVIEW_DIR.glob("*.html")):
            if existing.name == "index.html" or existing.name in seen:
                continue
            sub = existing.stem.split("-")[0].upper()
            seen[existing.name] = (existing.stem, existing, f"preview/{existing.name}", sub)
        index_entries = sorted(seen.values(), key=lambda e: e[1].name)

    index_path = build_index(index_entries)
    print(f"BUILT {index_path.relative_to(REPO_ROOT).as_posix()} ({len(index_entries)} file)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

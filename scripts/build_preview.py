#!/usr/bin/env python3
"""Generator preview HTML v2 (Dark Mode #0B1120, mobile-first 360px) — 100% Python stdlib.

Pembaruan v2:
  - Membaca metadata `pola` & `modifiers` dari data/tracker_revisi.json.
  - Header bersih A- | A | A+ tanpa indikator persentase dekoratif (%).
  - Navigasi Zona 2 selalu 1 deret progresif (V1..Vn), tanpa fallback 'Umum'.
  - Render penuh tebak_cepat.pertanyaan, opsi interaktif tap-to-check, & penjelasan_kilat.
  - Renderer adaptif 6 pola (T1A Rule Card, T1B Prinsip & Diff Card, T2A Visual-First &
    Formula Card, T2B Safe-Scroll Trace Table sticky col-1, T3 Peta Translasi & 4-Step
    Timeline, T4 Playbook Pengecoh, Drawer Wacana inline, X-Ray Bukti).
  - Render penuh 6 format soal Zona 3 (PG_5 hanging indent, KUANTITAS_PQ kotak P|Q A-D,
    KECUKUPAN_DATA kotak (1)&(2), PERNYATAAN_1234, ISIAN_SINGKAT, BENAR_SALAH_TABEL stacked).
  - Parser markdown aman stdlib: lindungi $...$/$$...$$, dukung '>' blockquote, '1.' ol,
    nested bold/italic aman, dedup 'Kunci: X.', dan banner error jika baris[] masih pakai kolom_1..3.

Penggunaan:
  python3 scripts/build_preview.py --all
  python3 scripts/build_preview.py --file content/ppu/ppu-02-01.json
  python3 scripts/build_preview.py --subtes pk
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
TRACKER_PATH = REPO_ROOT / "data" / "tracker_revisi.json"

SUPPORTED_EXTS = {".json", ".md"}
SVG_RE = re.compile(r"(<svg\b[^>]*>.*?</svg>)", re.IGNORECASE | re.DOTALL)
MATH_DISPLAY_RE = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)
MATH_INLINE_RE = re.compile(r"(?<!\\)(?<!\$)\$(?!\$)(.+?)(?<!\\)(?<!\$)\$(?!\$)", re.DOTALL)
OPSI_PREFIX_RE = re.compile(r"^([A-Ea-e])\.\s*(.*)$", re.DOTALL)
DUP_KUNCI_RE = re.compile(
    r"^\s*\*\*Kunci(?:\s+Jawaban)?\s*:\s*[^*\n]{1,40}\*\*\.?\s*(?:\n+)?",
    re.IGNORECASE,
)
P_VS_Q_RE = re.compile(
    r"(?:\bp\s*vs\.?\s*q\b|kuantitas\s+p|hubungan.*kuantitas|hubungan\s+antara\s+p\s+dan\s+q)",
    re.IGNORECASE,
)
KD_RE = re.compile(r"kecukupan\s+data", re.IGNORECASE)
P1234_RE = re.compile(r"pernyataan\s*\(?1\)?[\s,\-–]+(?:\(?2\)?[\s,\-–]+)?.*4|1-2-3-4", re.IGNORECASE)
ISIAN_RE = re.compile(r"(?:isian\s+singkat|short[_\s-]*answer|jawaban\s+singkat)", re.IGNORECASE)
BS_RE = re.compile(r"(?:benar[\s_\-]*salah|true[\s_\-]*false)", re.IGNORECASE)
MERMAID_FENCE_RE = re.compile(r"```mermaid\b.*?```", re.IGNORECASE | re.DOTALL)
WIB = timezone(timedelta(hours=7))

BASE_CSS = """
  :root {
    --font-scale: 1;
    --bg: #0B1120;
    --surface: #111827;
    --surface-2: #0F172A;
    --surface-3: #162033;
    --border: #1E293B;
    --border-strong: #334155;
    --text: #E2E8F0;
    --text-muted: #94A3B8;
    --text-strong: #F8FAFC;
    --accent: #38BDF8;
    --accent-soft: #7DD3FC;
    --ok: #22C55E;
    --ok-soft: rgba(20, 83, 45, 0.34);
    --ok-text: #4ADE80;
    --err: #EF4444;
    --err-soft: rgba(127, 29, 29, 0.3);
    --err-text: #FCA5A5;
    --warn-text: #FCD34D;
    --warn-soft: rgba(245, 158, 11, 0.14);
  }
  * { box-sizing: border-box; }
  html, body { max-width: 100%; overflow-x: hidden; }
  body {
    margin: 0;
    padding: 10px 8px 48px;
    background: var(--bg);
    color: var(--text);
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 15px;
    line-height: 1.58;
  }
  .container {
    width: 100%;
    max-width: 460px;
    min-width: 0;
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
    z-index: 25;
    background: rgba(11, 17, 32, 0.96);
    backdrop-filter: blur(8px);
    padding: 7px 2px;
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
    gap: 2px;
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
    padding: 4px 10px;
    border-radius: 999px;
    cursor: pointer;
    min-width: 30px;
  }
  .font-ctrl button:hover { background: #1E293B; }
  .font-ctrl button#font-reset {
    color: var(--accent-soft);
    border-left: 1px solid var(--border);
    border-right: 1px solid var(--border);
    border-radius: 0;
  }
  #content-root {
    font-size: calc(15px * var(--font-scale));
    line-height: 1.58;
    min-width: 0;
  }
  #content-root, .card, .card-soft, .rule-card, .diff-card, .tc-box,
  .xray-box, .bs-card, .drawer-card, .drawer-item, .opsi-item,
  p, li, h1, h2, h3, td, th, blockquote {
    overflow-wrap: anywhere;
    word-break: break-word;
    min-width: 0;
  }
  #content-root h1 {
    margin: 0 0 6px;
    font-size: 1.28em;
    line-height: 1.3;
    color: var(--text-strong);
  }
  #content-root h2 {
    margin: 0 0 8px;
    font-size: 1.02em;
    line-height: 1.35;
    color: var(--accent-soft);
  }
  #content-root h3 {
    margin: 10px 0 6px;
    font-size: 0.96em;
    line-height: 1.38;
    color: var(--text-strong);
  }
  #content-root p { margin: 0 0 8px; font-size: 1em; }
  #content-root p:last-child { margin-bottom: 0; }
  #content-root ul, #content-root ol { margin: 6px 0 10px 18px; padding: 0; font-size: 1em; }
  #content-root li { margin-bottom: 5px; }
  blockquote {
    margin: 8px 0;
    padding: 9px 11px;
    background: var(--surface-2);
    border-left: 3px solid var(--accent);
    border-radius: 0 10px 10px 0;
    color: var(--text-strong);
    font-size: 0.95em;
  }
  .badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    background: #1E293B;
    border: 1px solid var(--border-strong);
    color: var(--accent-soft);
    font-size: 0.72em;
    font-weight: 700;
  }
  .badge-freq {
    display: inline-block;
    padding: 2px 9px;
    border-radius: 999px;
    background: var(--warn-soft);
    border: 1px solid rgba(245, 158, 11, 0.4);
    color: var(--warn-text);
    font-size: 0.72em;
    font-weight: 600;
  }
  .badge-pola {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    background: rgba(56, 189, 248, 0.14);
    border: 1px solid rgba(56, 189, 248, 0.42);
    color: #BAE6FD;
    font-size: 0.71em;
    font-weight: 700;
  }
  .badge-en {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    background: rgba(167, 139, 250, 0.16);
    border: 1px solid rgba(167, 139, 250, 0.42);
    color: #DDD6FE;
    font-size: 0.71em;
    font-weight: 700;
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
    padding: 13px;
    margin-bottom: 12px;
  }
  .card-soft {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 11px;
    padding: 10px 12px;
    margin-top: 10px;
  }
  .card-intro {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 10px;
    padding: 10px 12px;
    margin-top: 10px;
    font-size: 0.94em;
  }
  .card-warn {
    background: rgba(127, 29, 29, 0.25);
    border: 1px solid rgba(239, 68, 68, 0.55);
    border-radius: 10px;
    padding: 10px 12px;
    color: var(--err-text);
    font-size: 0.88em;
    margin: 8px 0;
  }
  code {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.86em;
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
    font-size: 0.8em;
    line-height: 1.48;
  }
  .svg-wrap {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 8px;
    margin: 10px 0;
    overflow: hidden;
    text-align: center;
  }
  .svg-wrap svg {
    width: 100%;
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
  }
  .cell-sub {
    color: var(--text-muted);
    font-size: 0.88em;
    line-height: 1.48;
  }
  .cell-simbol {
    display: inline-block;
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.82em;
    color: var(--accent-soft);
    background: #1E293B;
    border: 1px solid var(--border-strong);
    padding: 1px 6px;
    border-radius: 6px;
    font-weight: 600;
  }
  /* Stacked Rule Card (pengganti tabel 3 kolom sempit di HP 360px) */
  .rule-list { display: flex; flex-direction: column; gap: 9px; margin-top: 8px; }
  .rule-card {
    background: var(--surface-2);
    border: 1px solid var(--border-strong);
    border-radius: 11px;
    padding: 10px 11px;
  }
  .rule-head {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
    margin-bottom: 5px;
  }
  .rule-title { font-weight: 700; color: var(--text-strong); font-size: 0.94em; }
  .rule-example {
    font-size: 0.88em;
    color: var(--text);
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 8px;
    padding: 7px 9px;
    margin-bottom: 7px;
  }
  .rule-pair { display: flex; flex-direction: column; gap: 6px; }
  .rule-ok, .rule-err {
    border-radius: 8px;
    padding: 7px 9px;
    font-size: 0.87em;
    line-height: 1.45;
  }
  .rule-ok {
    background: rgba(20, 83, 45, 0.22);
    border: 1px solid rgba(34, 197, 94, 0.35);
    border-left: 3px solid var(--ok);
  }
  .rule-err {
    background: rgba(127, 29, 29, 0.22);
    border: 1px solid rgba(239, 68, 68, 0.35);
    border-left: 3px solid var(--err);
  }
  .rule-tag {
    display: block;
    font-size: 0.78em;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    margin-bottom: 2px;
  }
  .rule-ok .rule-tag { color: var(--ok-text); }
  .rule-err .rule-tag { color: var(--err-text); }
  /* Stacked Diff Card (T1B Salah -> Benar) */
  .diff-list { display: flex; flex-direction: column; gap: 8px; margin: 10px 0; }
  .diff-card {
    background: var(--surface-2);
    border: 1px solid var(--border-strong);
    border-radius: 10px;
    padding: 9px 10px;
    font-size: 0.89em;
  }
  .diff-label { font-size: 0.76em; font-weight: 700; color: var(--accent-soft); margin-bottom: 5px; }
  .diff-bad {
    background: var(--err-soft);
    border-left: 3px solid var(--err);
    padding: 6px 8px;
    border-radius: 6px;
    margin-bottom: 5px;
    color: #FEE2E2;
  }
  .diff-good {
    background: var(--ok-soft);
    border-left: 3px solid var(--ok);
    padding: 6px 8px;
    border-radius: 6px;
    color: #DCFCE7;
  }
  .diff-note {
    margin-top: 5px;
    font-size: 0.84em;
    color: var(--text-muted);
  }
  /* Safe-Scroll Trace Table (khusus T2B / tabel data) */
  .scroll-hint {
    display: none;
    font-size: 0.74em;
    color: var(--accent-soft);
    margin: 2px 0 4px;
    text-align: right;
  }
  .scroll-hint.show { display: block; }
  .table-wrap {
    width: 100%;
    overflow-x: auto;
    margin: 8px 0;
    border-radius: 10px;
    border: 1px solid var(--border-strong);
    -webkit-overflow-scrolling: touch;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 0.84em;
    line-height: 1.42;
  }
  th, td {
    border-bottom: 1px solid var(--border);
    border-right: 1px solid var(--border);
    padding: 7px 8px;
    text-align: left;
    vertical-align: top;
  }
  th:last-child, td:last-child { border-right: none; }
  tr:last-child td { border-bottom: none; }
  th {
    background: #1E293B;
    color: var(--text-strong);
    font-weight: 700;
  }
  .cell-top {
    font-weight: 700;
    color: var(--text-strong);
    margin-bottom: 3px;
  }
  .cell-err-top {
    font-weight: 600;
    color: #FCA5A5;
    margin-bottom: 3px;
  }
  .trace-table-wrap table { min-width: 340px; width: max-content; }
  .trace-table-wrap th:first-child,
  .trace-table-wrap td:first-child {
    position: sticky;
    left: 0;
    z-index: 2;
    background: #172033;
    font-weight: 700;
    color: var(--accent-soft);
    box-shadow: 2px 0 4px rgba(0, 0, 0, 0.35);
  }
  /* Navigasi variasi 1 deret progresif */
  .var-nav { margin: 8px 0 12px; }
  .var-pills { display: flex; flex-wrap: wrap; gap: 6px; }
  .var-pill {
    border: 1px solid var(--border-strong);
    background: var(--surface-2);
    color: var(--text);
    border-radius: 8px;
    padding: 6px 10px;
    font-size: 0.8em;
    font-weight: 700;
    cursor: pointer;
    white-space: nowrap;
    min-width: 38px;
    text-align: center;
  }
  .var-pill.active {
    background: #0284C7;
    border-color: var(--accent);
    color: #FFFFFF;
  }
  .var-panel { display: none; }
  .var-panel.active { display: block; }
  .legacy-note {
    font-size: 0.75em;
    color: var(--warn-text);
    margin: 0 0 8px;
    background: var(--warn-soft);
    border: 1px solid rgba(245, 158, 11, 0.35);
    border-radius: 8px;
    padding: 5px 8px;
  }
  /* Tebak Cepat eksplisit & interaktif */
  .tc-box {
    background: var(--surface-3);
    border: 1px solid var(--border-strong);
    border-radius: 11px;
    padding: 10px;
    margin: 10px 0 6px;
  }
  .tc-tag {
    display: inline-block;
    font-size: 0.7em;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--accent-soft);
    margin-bottom: 4px;
  }
  .tc-question {
    font-weight: 600;
    color: var(--text-strong);
    font-size: 0.94em;
    margin-bottom: 8px;
  }
  .tc-explain {
    background: var(--surface-2);
    border-left: 3px solid var(--ok);
    border-radius: 0 8px 8px 0;
    padding: 8px 10px;
    margin-bottom: 10px;
    font-size: 0.89em;
  }
  .opsi-item {
    display: flex;
    align-items: flex-start;
    gap: 8px;
    width: 100%;
    text-align: left;
    padding: 8px 10px;
    margin-bottom: 6px;
    border-radius: 10px;
    background: var(--surface-2);
    border: 1px solid var(--border);
    color: var(--text);
    font-size: 0.92em;
    font-family: inherit;
    line-height: 1.46;
  }
  button.opsi-item { cursor: pointer; }
  button.opsi-item:hover { border-color: var(--accent); }
  .opsi-item:last-child { margin-bottom: 0; }
  .opsi-item.benar {
    border-color: var(--ok);
    background: var(--ok-soft);
    color: var(--text-strong);
  }
  .opsi-item.salah {
    border-color: var(--err);
    background: var(--err-soft);
    color: #FEE2E2;
  }
  .opsi-label {
    font-weight: 800;
    color: var(--accent);
    min-width: 20px;
    flex-shrink: 0;
  }
  .opsi-item.benar .opsi-label { color: var(--ok-text); }
  .opsi-item.salah .opsi-label { color: var(--err-text); }
  .opsi-text { flex: 1; min-width: 0; }
  /* X-Ray Bukti (T4) */
  .xray-box {
    background: rgba(2, 132, 199, 0.12);
    border: 1px solid rgba(56, 189, 248, 0.4);
    border-left: 3px solid var(--accent);
    border-radius: 9px;
    padding: 9px 10px;
    margin: 8px 0 10px;
    font-size: 0.89em;
  }
  .xray-tag {
    display: inline-block;
    font-size: 0.72em;
    font-weight: 800;
    color: var(--accent-soft);
    background: #0F172A;
    border: 1px solid var(--border-strong);
    border-radius: 999px;
    padding: 1px 7px;
    margin-bottom: 5px;
  }
  .xray-quote {
    color: var(--text-strong);
    font-style: italic;
    margin-bottom: 5px;
  }
  .xray-para { color: #BBF7D0; font-size: 0.94em; }
  /* Drawer Wacana inline (T4) */
  details.passage-drawer {
    background: var(--surface-2);
    border: 1px solid var(--border-strong);
    border-radius: 10px;
    margin: 6px 0 10px;
    overflow: hidden;
  }
  details.passage-drawer > summary {
    list-style: none;
    cursor: pointer;
    padding: 8px 10px;
    font-size: 0.84em;
    font-weight: 700;
    color: var(--accent-soft);
    display: flex;
    align-items: center;
    justify-content: space-between;
  }
  details.passage-drawer > summary::-webkit-details-marker { display: none; }
  details.passage-drawer > summary::after { content: "Buka ▾"; font-size: 0.85em; color: var(--text-muted); }
  details.passage-drawer[open] > summary::after { content: "Tutup ▴"; }
  .passage-box {
    background: var(--bg);
    border-top: 1px solid var(--border);
    padding: 10px 12px;
    max-height: 300px;
    overflow-y: auto;
    font-size: 0.9em;
    line-height: 1.62;
    -webkit-overflow-scrolling: touch;
  }
  .passage-hint {
    font-size: 0.74em;
    color: var(--text-muted);
    margin-bottom: 6px;
  }
  /* Format Zona 3: P vs Q, KD, Pernyataan 1-2-3-4, Benar-Salah, Isian Singkat */
  .pq-grid {
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8px;
    margin: 8px 0 10px;
  }
  .pq-col {
    background: var(--surface-2);
    border: 1px solid var(--border-strong);
    border-radius: 10px;
    padding: 8px 10px;
    text-align: center;
    min-width: 0;
  }
  .pq-head {
    font-weight: 800;
    color: var(--accent-soft);
    font-size: 0.82em;
    border-bottom: 1px solid var(--border);
    padding-bottom: 4px;
    margin-bottom: 6px;
  }
  .kd-stmt {
    background: var(--surface-2);
    border: 1px solid var(--border-strong);
    border-left: 3px solid #A78BFA;
    border-radius: 8px;
    padding: 7px 10px;
    margin: 6px 0;
    font-size: 0.92em;
  }
  .bs-list { display: flex; flex-direction: column; gap: 7px; margin: 8px 0 10px; }
  .bs-card {
    background: var(--surface-2);
    border: 1px solid var(--border-strong);
    border-radius: 10px;
    padding: 9px 10px;
    font-size: 0.9em;
  }
  .bs-no { font-size: 0.75em; font-weight: 800; color: var(--accent-soft); margin-bottom: 3px; }
  .bs-ans {
    display: none;
    margin-top: 6px;
    padding-top: 5px;
    border-top: 1px dashed var(--border-strong);
    font-size: 0.85em;
  }
  .bs-ans.open { display: block; }
  .bs-pill-true, .bs-pill-false {
    display: inline-block;
    padding: 1px 8px;
    border-radius: 999px;
    font-weight: 700;
    font-size: 0.8em;
    margin-right: 6px;
  }
  .bs-pill-true { background: var(--ok-soft); border: 1px solid var(--ok); color: var(--ok-text); }
  .bs-pill-false { background: var(--err-soft); border: 1px solid var(--err); color: var(--err-text); }
  .short-answer-box {
    background: var(--surface-2);
    border: 1px dashed var(--border-strong);
    border-radius: 10px;
    padding: 10px 12px;
    margin: 8px 0 6px;
  }
  .short-answer-label {
    font-size: 0.75em;
    font-weight: 700;
    color: var(--accent-soft);
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 5px;
  }
  .short-answer-input {
    width: 100%;
    background: var(--bg);
    border: 1px solid var(--border-strong);
    border-radius: 8px;
    color: var(--text-strong);
    padding: 9px 10px;
    font-size: 0.94em;
    font-family: inherit;
  }
  .short-answer-input:focus { outline: none; border-color: var(--accent); }
  .soal-meta-badge {
    display: inline-block;
    margin-left: 6px;
    padding: 2px 7px;
    border-radius: 999px;
    background: #1E293B;
    border: 1px solid var(--border-strong);
    color: var(--accent-soft);
    font-size: 0.7em;
    font-weight: 700;
    vertical-align: middle;
  }
  .btn-toggle {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 100%;
    margin-top: 8px;
    padding: 9px 12px;
    border-radius: 10px;
    border: 1px solid var(--border-strong);
    background: #1E293B;
    color: var(--accent-soft);
    font-size: 0.88em;
    font-weight: 700;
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
    padding: 12px 13px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    font-weight: 700;
    font-size: 0.94em;
    color: var(--accent-soft);
  }
  details.drawer-card > summary::-webkit-details-marker { display: none; }
  details.drawer-card > summary::after {
    content: "▸";
    color: var(--accent);
    flex-shrink: 0;
    transition: transform 0.15s ease;
  }
  details.drawer-card[open] > summary::after { transform: rotate(90deg); }
  .drawer-body { padding: 0 11px 11px; border-top: 1px solid var(--border); }
  details.drawer-group {
    background: var(--surface-2);
    border: 1px solid var(--border-strong);
    border-radius: 10px;
    margin-top: 8px;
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
    font-size: 0.88em;
    color: var(--text-strong);
  }
  details.drawer-group > summary::-webkit-details-marker { display: none; }
  details.drawer-group > summary::after { content: "+"; color: var(--accent-soft); font-weight: 700; }
  details.drawer-group[open] > summary::after { content: "−"; }
  .drawer-group-body { padding: 0 10px 10px; border-top: 1px solid var(--border); }
  .drawer-item {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 8px 10px;
    margin-top: 7px;
    font-size: 0.86em;
    line-height: 1.46;
  }
  .drawer-item-title { font-weight: 700; color: var(--text-strong); margin-bottom: 3px; }
  .drawer-field { margin-top: 4px; color: var(--text); }
  .drawer-field-label {
    font-size: 0.78em;
    font-weight: 700;
    color: var(--text-muted);
    display: block;
  }
  .drawer-field-trap .drawer-field-label { color: var(--err-text); }
  /* Step timeline (T3 / T2A) */
  .step-block {
    border-left: 2px solid var(--accent);
    padding-left: 10px;
    margin: 8px 0;
  }
  .katex-display { overflow-x: auto; overflow-y: hidden; padding: 4px 0; }
  .katex { font-size: 1em; }
  /* Index page (quieter, anti-slop per DESIGN.md) */
  .topbar-title {
    color: var(--text-strong);
    font-size: 14px;
    font-weight: 600;
    letter-spacing: -0.01em;
    white-space: nowrap;
  }
  .is-index .topbar {
    background: rgba(11, 17, 32, 0.92);
    border-bottom: 1px solid var(--border);
    padding: 9px 2px;
    margin-bottom: 18px;
  }
  .is-index .font-ctrl {
    background: transparent;
    border-color: var(--border);
  }
  .is-index .font-ctrl button {
    font-weight: 500;
    color: var(--text-muted);
    padding: 4px 9px;
  }
  .is-index .font-ctrl button:hover {
    color: var(--text-strong);
    background: var(--surface);
  }
  .is-index .font-ctrl button#font-reset {
    color: var(--text-strong);
    border-color: var(--border);
  }
  .index-head {
    margin: 0 2px 16px;
  }
  .index-head h1 {
    margin: 0 0 4px;
    font-size: 1.35em;
    font-weight: 600;
    letter-spacing: -0.015em;
    color: var(--text-strong);
    line-height: 1.25;
  }
  .index-head p {
    margin: 0;
    font-size: 0.9em;
    color: var(--text-muted);
    line-height: 1.5;
  }
  .filter-bar {
    display: flex;
    flex-wrap: wrap;
    gap: 6px;
    margin: 0 0 8px;
  }
  .filter-bar-sub {
    margin-bottom: 8px;
  }
  .filter-bar-klaster {
    flex-wrap: nowrap;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    scrollbar-width: thin;
    scrollbar-color: var(--border-strong) transparent;
    padding-bottom: 4px;
    margin-bottom: 14px;
  }
  .filter-bar-klaster::-webkit-scrollbar {
    height: 3px;
  }
  .filter-bar-klaster::-webkit-scrollbar-thumb {
    background: var(--border-strong);
    border-radius: 999px;
  }
  .filter-chip {
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text-muted);
    border-radius: 999px;
    padding: 4px 10px;
    font-size: 0.78em;
    font-weight: 500;
    cursor: pointer;
    transition: border-color 0.16s ease, color 0.16s ease, background-color 0.16s ease;
  }
  .filter-bar-klaster .filter-chip {
    flex-shrink: 0;
    white-space: nowrap;
    font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
    font-variant-numeric: tabular-nums;
    font-size: 0.74em;
    padding: 4px 9px;
  }
  .filter-chip-cnt {
    color: var(--text-muted);
    font-weight: 400;
    margin-left: 4px;
  }
  .filter-bar-klaster .filter-chip.has-ready:not(.active) {
    border-color: rgba(34, 197, 94, 0.35);
    color: var(--text);
  }
  .filter-bar-klaster .filter-chip.has-ready:not(.active) .filter-chip-cnt {
    color: var(--ok-text);
    opacity: 0.85;
  }
  .filter-chip:hover {
    border-color: var(--border-strong);
    color: var(--text);
  }
  .filter-chip.active {
    background: var(--surface-3);
    border-color: var(--border-strong);
    color: var(--text-strong);
  }
  .filter-chip.active .filter-chip-cnt {
    color: var(--accent-soft);
  }
  .index-empty-state {
    padding: 20px 12px;
    text-align: center;
    font-size: 0.86em;
    color: var(--text-muted);
    border: 1px dashed var(--border);
    border-radius: 12px;
  }
  .index-list {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .index-link {
    display: block;
    text-decoration: none;
    color: inherit;
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 13px 14px;
    transition: border-color 0.16s ease, background-color 0.16s ease;
  }
  .index-link:hover {
    border-color: var(--border-strong);
    background: #131c2e;
  }
  .index-link:focus-visible {
    outline: 2px solid var(--accent);
    outline-offset: 2px;
  }
  .index-link.is-todo .index-title {
    color: var(--text);
  }
  .index-link.is-empty {
    background: transparent;
    border-style: dashed;
    border-color: var(--border);
    opacity: 0.72;
    cursor: default;
  }
  .index-link.is-empty:hover {
    border-color: var(--border);
    background: transparent;
  }
  .index-link.is-empty .index-title {
    color: var(--text-muted);
    font-weight: 500;
  }
  .index-row-top {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 6px;
  }
  .index-code {
    font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
    font-variant-numeric: tabular-nums;
    font-size: 0.75em;
    font-weight: 500;
    letter-spacing: 0.02em;
    color: var(--text-muted);
  }
  .index-status {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    font-size: 0.75em;
    font-weight: 500;
    color: var(--text-muted);
    white-space: nowrap;
  }
  .index-status.ready {
    color: var(--ok-text);
  }
  .index-status-dot {
    width: 6px;
    height: 6px;
    border-radius: 999px;
    background: var(--ok);
    flex-shrink: 0;
  }
  .index-title {
    font-weight: 600;
    color: var(--text-strong);
    font-size: 1.02em;
    line-height: 1.38;
    margin: 0 0 4px;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  .index-meta {
    font-size: 0.8em;
    color: var(--text-muted);
    font-variant-numeric: tabular-nums;
    line-height: 1.4;
  }
  .footer { margin-top: 20px; text-align: center; font-size: 11px; color: #64748B; }
  @media (max-width: 390px) {
    body { padding: 8px 6px 40px; }
    .card { padding: 12px; }
  }
"""

MODULE_CSS = """
  /* Module content page (quieter, anti-slop per DESIGN.md — scoped to .is-module) */
  .is-module {
    padding: 0 4px;
  }
  .is-module .topbar {
    background: rgba(11, 17, 32, 0.94);
    border-bottom: 1px solid var(--border);
    padding: 9px 2px;
    margin-bottom: 18px;
  }
  .is-module .topbar a {
    color: var(--text-muted);
    font-weight: 500;
    font-size: 13px;
    transition: color 0.15s ease;
  }
  .is-module .topbar a:hover {
    color: var(--text-strong);
  }
  .is-module .font-ctrl {
    background: transparent;
    border-color: var(--border);
  }
  .is-module .font-ctrl button {
    font-weight: 500;
    color: var(--text-muted);
    padding: 4px 9px;
  }
  .is-module .font-ctrl button:hover {
    color: var(--text-strong);
    background: var(--surface);
  }
  .is-module .font-ctrl button#font-reset {
    color: var(--text-strong);
    border-color: var(--border);
  }
  .is-module #content-root {
    line-height: 1.64;
  }
  .is-module #content-root h1 {
    margin: 0 0 6px;
    font-size: 1.32em;
    font-weight: 600;
    line-height: 1.28;
    letter-spacing: -0.018em;
    color: var(--text-strong);
  }
  .is-module #content-root h2 {
    margin: 0 0 10px;
    font-size: 1.08em;
    font-weight: 600;
    line-height: 1.34;
    letter-spacing: -0.012em;
    color: var(--text-strong);
  }
  .is-module #content-root h3 {
    margin: 0 0 8px;
    font-size: 1em;
    font-weight: 600;
    line-height: 1.38;
    color: var(--text-strong);
  }
  .is-module #content-root p {
    margin: 0 0 10px;
    color: var(--text);
  }
  .is-module #content-root ul,
  .is-module #content-root ol {
    margin: 6px 0 10px 18px;
  }
  .is-module #content-root li {
    margin-bottom: 6px;
    color: var(--text);
  }
  .is-module blockquote {
    margin: 10px 0;
    padding: 4px 0 4px 12px;
    background: transparent;
    border-left: 2px solid var(--border-strong);
    border-radius: 0;
    color: var(--text);
    font-size: 0.95em;
  }
  .is-module code {
    background: var(--surface-3);
    color: var(--text-strong);
    padding: 1px 5px;
    border-radius: 4px;
    font-size: 0.85em;
  }
  .is-module .footer {
    margin-top: 32px;
    padding-top: 14px;
    border-top: 1px solid var(--border);
    font-size: 11px;
    color: #64748B;
  }

  /* Module Header — max 2 quiet text markers, no badge soup */
  .mod-header {
    padding: 2px 0 4px;
  }
  .mod-meta {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
    font-size: 0.78em;
    color: var(--text-muted);
    line-height: 1.3;
  }
  .mod-code {
    font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
    font-variant-numeric: tabular-nums;
    font-weight: 500;
    letter-spacing: 0.02em;
    color: var(--text-muted);
  }
  .mod-meta-sep {
    color: var(--border-strong);
  }
  .mod-sub {
    margin-top: 4px;
    font-size: 0.86em;
    color: var(--text-muted);
    line-height: 1.45;
  }

  /* Main Sections — strong top dividers & clear reading flow */
  .mod-section {
    margin-top: 26px;
    padding-top: 22px;
    border-top: 1px solid var(--border-strong);
  }
  .mod-section-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 12px;
  }
  .mod-section-head .mod-sec-title {
    margin: 0;
  }
  .mod-kicker {
    display: block;
    font-size: 0.76em;
    font-weight: 500;
    color: var(--accent-soft);
    margin-bottom: 4px;
    letter-spacing: 0.01em;
  }
  .mod-count {
    font-size: 0.78em;
    color: var(--text-muted);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }
  .mod-intro {
    margin: 0 0 14px;
    padding-left: 12px;
    border-left: 2px solid var(--border-strong);
    color: var(--text);
    font-size: 0.94em;
  }
  .mod-intro p { margin-bottom: 6px; }
  .mod-intro p:last-child { margin-bottom: 0; }

  /* Visuals & Diagrams — keep SVG clean without stacked frames */
  .is-module .svg-wrap {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 8px;
    margin: 12px 0;
    overflow: hidden;
    text-align: center;
  }
  .is-module .svg-wrap svg {
    width: 100%;
    max-width: 100%;
    height: auto;
    display: block;
    margin: 0 auto;
  }

  /* Flattened Rule List (Konsep Inti) — hairlines & border-left, zero nested cards */
  .is-module .rule-list {
    display: flex;
    flex-direction: column;
    gap: 0;
    margin-top: 6px;
  }
  .is-module .rule-card {
    background: transparent;
    border: none;
    border-top: 1px solid var(--border);
    border-radius: 0;
    padding: 15px 0;
  }
  .is-module .rule-card:first-child {
    border-top: none;
    padding-top: 6px;
  }
  .is-module .rule-card:last-child {
    padding-bottom: 2px;
  }
  .is-module .rule-head {
    display: flex;
    flex-wrap: wrap;
    align-items: baseline;
    justify-content: space-between;
    gap: 6px;
    margin-bottom: 6px;
  }
  .is-module .rule-title {
    font-weight: 600;
    color: var(--text-strong);
    font-size: 0.98em;
    line-height: 1.38;
  }
  .is-module .cell-simbol {
    font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.78em;
    color: var(--text-muted);
    background: transparent;
    border: none;
    padding: 0;
    border-radius: 0;
    font-weight: 500;
  }
  .is-module .rule-example {
    font-size: 0.91em;
    color: var(--text);
    background: transparent;
    border: none;
    border-left: 2px solid var(--border-strong);
    border-radius: 0;
    padding: 2px 0 2px 11px;
    margin: 0 0 10px;
  }
  .is-module .rule-pair {
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .is-module .rule-ok,
  .is-module .rule-err {
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 1px 0 1px 11px;
    font-size: 0.89em;
    line-height: 1.5;
    color: var(--text);
  }
  .is-module .rule-ok {
    border-left: 2px solid rgba(34, 197, 94, 0.55);
  }
  .is-module .rule-err {
    border-left: 2px solid rgba(239, 68, 68, 0.48);
  }
  .is-module .rule-tag {
    display: inline;
    font-size: 0.88em;
    font-weight: 600;
    text-transform: none;
    letter-spacing: 0;
    margin-right: 5px;
    margin-bottom: 0;
  }
  .is-module .rule-ok .rule-tag { color: var(--ok-text); }
  .is-module .rule-err .rule-tag { color: var(--err-text); }
  .is-module .rule-err .rule-tag::after,
  .is-module .rule-ok .rule-tag::after {
    content: ":";
  }

  /* Laci Referensi — single quiet outer surface, flat hairline groups & items */
  .is-module details.drawer-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    margin: 0;
    overflow: hidden;
  }
  .is-module details.drawer-card > summary {
    padding: 13px 14px;
    font-weight: 600;
    font-size: 0.94em;
    color: var(--text-strong);
    line-height: 1.38;
  }
  .is-module details.drawer-card > summary::after {
    color: var(--text-muted);
    font-size: 0.9em;
  }
  .is-module .drawer-body {
    padding: 0 14px 12px;
    border-top: 1px solid var(--border);
  }
  .drawer-meta {
    margin: 10px 0 4px;
    font-size: 0.81em;
    color: var(--text-muted);
    line-height: 1.45;
  }
  .drawer-legend {
    margin: 4px 0 10px;
    font-size: 0.76em;
    color: #64748B;
    line-height: 1.4;
  }
  .is-module details.drawer-group {
    background: transparent;
    border: none;
    border-top: 1px solid var(--border);
    border-radius: 0;
    margin-top: 0;
    overflow: visible;
  }
  .is-module details.drawer-group > summary {
    padding: 11px 0;
    font-weight: 600;
    font-size: 0.89em;
    color: var(--text-strong);
  }
  .is-module details.drawer-group > summary::after {
    color: var(--text-muted);
    font-weight: 500;
  }
  .is-module .drawer-group-body {
    padding: 0 0 12px;
    border-top: none;
  }
  .drawer-group-desc {
    margin: 0 0 6px;
    font-size: 0.82em;
    color: var(--text-muted);
    line-height: 1.45;
  }
  .is-module .drawer-item {
    background: transparent;
    border: none;
    border-top: 1px solid rgba(30, 41, 59, 0.75);
    border-radius: 0;
    padding: 10px 0;
    margin-top: 0;
    font-size: 0.87em;
    line-height: 1.5;
  }
  .is-module .drawer-item:first-of-type {
    border-top: none;
    padding-top: 4px;
  }
  .is-module .drawer-item:last-of-type {
    padding-bottom: 2px;
  }
  .is-module .drawer-item-title {
    font-weight: 600;
    color: var(--text-strong);
    margin-bottom: 3px;
  }
  .is-module .drawer-field {
    margin-top: 4px;
    color: var(--text);
  }
  .is-module .drawer-field-ex {
    padding-left: 9px;
    border-left: 2px solid var(--border-strong);
    color: var(--text);
    font-size: 0.96em;
  }
  .is-module .drawer-field-trap {
    padding-left: 9px;
    border-left: 2px solid rgba(252, 211, 77, 0.42);
    color: var(--text-muted);
    font-size: 0.94em;
  }
  .is-module .drawer-field-label {
    display: inline;
    font-size: 0.9em;
    font-weight: 600;
    color: var(--text-muted);
    margin-right: 4px;
  }
  .is-module .drawer-field-trap .drawer-field-label {
    color: var(--warn-text);
  }
  .is-module .drawer-item .svg-wrap {
    background: var(--bg);
    border: 1px solid var(--border);
    border-radius: 8px;
    margin: 8px 0 2px;
    padding: 6px;
  }

  /* Trap list (Yang Sering Bikin Terkecoh) */
  .trap-list {
    margin: 4px 0 0;
    padding: 0 0 0 12px;
    list-style: none;
    border-left: 2px solid rgba(252, 211, 77, 0.42);
  }
  .trap-list li {
    margin-bottom: 8px;
    font-size: 0.93em;
    line-height: 1.54;
    color: var(--text);
  }
  .trap-list li:last-child { margin-bottom: 0; }

  /* Wacana Drawer & Box */
  .is-module details.passage-drawer {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 10px;
    margin: 8px 0 12px;
  }
  .is-module details.passage-drawer > summary {
    padding: 9px 12px;
    font-size: 0.85em;
    font-weight: 500;
    color: var(--text-strong);
  }
  .is-module details.passage-drawer > summary::after {
    font-size: 0.85em;
    color: var(--text-muted);
  }
  .is-module .passage-box {
    background: var(--bg);
    border-top: 1px solid var(--border);
    padding: 12px;
    max-height: 300px;
    font-size: 0.91em;
    line-height: 1.65;
  }
  .passage-standalone {
    background: var(--surface-2);
    border: 1px solid var(--border);
    border-radius: 10px;
    padding: 12px;
    max-height: 320px;
    overflow-y: auto;
    font-size: 0.91em;
    line-height: 1.65;
    -webkit-overflow-scrolling: touch;
  }

  /* Variasi Navigation — quiet single progressive strip */
  .is-module .var-nav { margin: 2px 0 14px; }
  .is-module .var-pills { gap: 6px; }
  .is-module .var-pill {
    border: 1px solid var(--border);
    background: transparent;
    color: var(--text-muted);
    border-radius: 8px;
    padding: 5px 11px;
    font-size: 0.8em;
    font-weight: 500;
    min-width: 38px;
    font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
    font-variant-numeric: tabular-nums;
    transition: border-color 0.15s ease, color 0.15s ease, background-color 0.15s ease;
  }
  .is-module .var-pill:hover {
    border-color: var(--border-strong);
    color: var(--text);
  }
  .is-module .var-pill.active {
    background: var(--surface-3);
    border-color: var(--accent);
    color: var(--accent-soft);
    font-weight: 600;
  }

  /* Tebak Cepat — single calm surface directly on bg */
  .is-module .tc-box {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px;
    margin: 12px 0 8px;
  }
  .is-module .tc-tag {
    display: block;
    font-size: 0.76em;
    font-weight: 600;
    letter-spacing: 0.01em;
    text-transform: none;
    color: var(--accent-soft);
    margin-bottom: 5px;
  }
  .is-module .tc-question {
    font-weight: 500;
    color: var(--text-strong);
    font-size: 0.94em;
    margin-bottom: 10px;
    line-height: 1.5;
  }
  .is-module .tc-explain {
    background: transparent;
    border-left: 2px solid rgba(34, 197, 94, 0.6);
    border-radius: 0;
    padding: 2px 0 2px 11px;
    margin: 0 0 12px;
    font-size: 0.91em;
    color: var(--text);
  }
  .is-module .opsi-item {
    background: transparent;
    border: 1px solid var(--border);
    border-radius: 9px;
    padding: 9px 11px;
    margin-bottom: 7px;
    font-size: 0.92em;
    line-height: 1.48;
    transition: border-color 0.15s ease, background-color 0.15s ease;
  }
  .is-module .tc-box .opsi-item {
    background: var(--bg);
  }
  .is-module button.opsi-item:not(.benar):not(.salah):hover {
    border-color: var(--border-strong);
    background: var(--surface-2);
  }
  .is-module .opsi-item.benar,
  .is-module .tc-box .opsi-item.benar {
    border-color: rgba(34, 197, 94, 0.65);
    background: rgba(20, 83, 45, 0.24);
    color: var(--text-strong);
  }
  .is-module .opsi-item.salah,
  .is-module .tc-box .opsi-item.salah {
    border-color: rgba(239, 68, 68, 0.55);
    background: rgba(127, 29, 29, 0.22);
    color: #FEE2E2;
  }
  .is-module .opsi-label {
    font-weight: 600;
    color: var(--text-muted);
    font-family: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 0.9em;
    min-width: 22px;
  }
  .is-module .opsi-item.benar .opsi-label { color: var(--ok-text); }
  .is-module .opsi-item.salah .opsi-label { color: var(--err-text); }

  /* Diff Cards (Salah -> Benar) — flattened hairlines */
  .is-module .diff-list {
    display: flex;
    flex-direction: column;
    gap: 0;
    margin: 10px 0;
  }
  .is-module .diff-card {
    background: transparent;
    border: none;
    border-top: 1px solid var(--border);
    border-radius: 0;
    padding: 12px 0;
    font-size: 0.9em;
  }
  .is-module .diff-card:first-child { border-top: none; padding-top: 4px; }
  .is-module .diff-label {
    font-size: 0.8em;
    font-weight: 600;
    color: var(--text-muted);
    margin-bottom: 6px;
  }
  .is-module .diff-bad,
  .is-module .diff-good {
    background: transparent;
    border-radius: 0;
    padding: 2px 0 2px 10px;
    margin-bottom: 6px;
    font-size: 0.95em;
  }
  .is-module .diff-bad {
    border-left: 2px solid rgba(239, 68, 68, 0.55);
    color: #FECACA;
  }
  .is-module .diff-good {
    border-left: 2px solid rgba(34, 197, 94, 0.6);
    color: #DCFCE7;
  }
  .is-module .diff-note {
    margin-top: 4px;
    font-size: 0.86em;
    color: var(--text-muted);
  }

  /* X-Ray Bukti — quiet left-accent note, no bordered pill */
  .is-module .xray-box {
    background: transparent;
    border: none;
    border-left: 2px solid rgba(56, 189, 248, 0.6);
    border-radius: 0;
    padding: 2px 0 2px 12px;
    margin: 10px 0 12px;
    font-size: 0.9em;
  }
  .is-module .xray-tag {
    display: block;
    font-size: 0.82em;
    font-weight: 600;
    color: var(--accent-soft);
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 0;
    margin-bottom: 4px;
  }
  .is-module .xray-quote {
    color: var(--text-strong);
    font-style: italic;
    margin-bottom: 4px;
  }
  .is-module .xray-para {
    color: var(--ok-text);
    font-size: 0.94em;
  }

  /* Kunci Pembeda callout inside reveal box */
  .kunci-note {
    margin-top: 12px;
    padding: 2px 0 2px 11px;
    border-left: 2px solid var(--border-strong);
    color: var(--text);
    font-size: 0.91em;
  }
  .kunci-note p:last-child { margin-bottom: 0; }

  /* Uji Pemahaman — separated by clean horizontal dividers */
  .soal-list {
    display: flex;
    flex-direction: column;
  }
  .soal-item {
    padding: 20px 0;
    border-top: 1px solid var(--border);
  }
  .soal-item:first-child {
    border-top: none;
    padding-top: 6px;
  }
  .soal-head {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    gap: 8px;
    margin-bottom: 10px;
  }
  .soal-head h3 {
    margin: 0 !important;
    font-size: 0.98em;
    font-weight: 600;
    color: var(--text-strong);
  }
  .soal-meta-text {
    font-size: 0.78em;
    color: var(--text-muted);
    white-space: nowrap;
  }

  /* Format soal — flattened P vs Q, KD, BS, Isian Singkat */
  .is-module .pq-grid {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 10px;
    gap: 0;
    margin: 10px 0 12px;
    overflow: hidden;
  }
  .is-module .pq-col {
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 10px 12px;
  }
  .is-module .pq-col + .pq-col {
    border-left: 1px solid var(--border);
  }
  .is-module .pq-head {
    font-weight: 600;
    color: var(--text-muted);
    font-size: 0.8em;
    border-bottom: 1px solid var(--border);
    padding-bottom: 4px;
    margin-bottom: 6px;
  }
  .is-module .kd-stmt {
    background: transparent;
    border: none;
    border-left: 2px solid var(--border-strong);
    border-radius: 0;
    padding: 2px 0 2px 11px;
    margin: 8px 0;
    font-size: 0.93em;
  }
  .is-module .bs-list {
    gap: 0;
    margin: 10px 0 12px;
    border-top: 1px solid var(--border);
  }
  .is-module .bs-card {
    background: transparent;
    border: none;
    border-bottom: 1px solid var(--border);
    border-radius: 0;
    padding: 10px 0;
    font-size: 0.91em;
  }
  .is-module .bs-no {
    font-size: 0.78em;
    font-weight: 600;
    color: var(--text-muted);
    margin-bottom: 3px;
  }
  .is-module .bs-ans {
    margin-top: 6px;
    padding-top: 6px;
    border-top: 1px solid rgba(30, 41, 59, 0.7);
    font-size: 0.88em;
    color: var(--text-muted);
  }
  .is-module .bs-pill-true,
  .is-module .bs-pill-false {
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 0;
    margin-right: 6px;
    font-size: 0.94em;
    font-weight: 600;
  }
  .is-module .bs-pill-true { color: var(--ok-text); }
  .is-module .bs-pill-false { color: var(--err-text); }
  .is-module .short-answer-box {
    background: transparent;
    border: none;
    border-radius: 0;
    padding: 0;
    margin: 10px 0 6px;
  }
  .is-module .short-answer-label {
    font-size: 0.78em;
    font-weight: 500;
    color: var(--text-muted);
    text-transform: none;
    letter-spacing: 0;
    margin-bottom: 6px;
  }
  .is-module .short-answer-input {
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: 9px;
    padding: 10px 12px;
  }

  /* Buttons & Reveal */
  .is-module .btn-toggle {
    margin-top: 10px;
    padding: 9px 12px;
    border-radius: 9px;
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--accent-soft);
    font-size: 0.87em;
    font-weight: 500;
    transition: border-color 0.15s ease, background-color 0.15s ease;
  }
  .is-module .btn-toggle:hover {
    border-color: var(--accent);
    background: var(--surface-3);
  }
  .is-module .reveal-box {
    margin-top: 12px;
    padding-top: 12px;
    border-top: 1px solid var(--border);
  }
  .is-module .step-block {
    border-left: 2px solid var(--border-strong);
    padding-left: 12px;
    margin: 8px 0;
  }
  .is-module .table-wrap {
    border: 1px solid var(--border);
    border-radius: 10px;
  }
  .is-module th {
    background: var(--surface-3);
    font-weight: 600;
  }
  @media (max-width: 390px) {
    body { padding: 8px 10px 44px; }
    .is-module { padding: 0 2px; }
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
    const scales = [0.88, 0.94, 1, 1.1, 1.2, 1.3];
    let idx = 2;
    const root = document.documentElement;
    function applyScale() {
      root.style.setProperty('--font-scale', String(scales[idx]));
    }
    const btnDec = document.getElementById('font-dec');
    const btnReset = document.getElementById('font-reset');
    const btnInc = document.getElementById('font-inc');
    if (btnDec) btnDec.addEventListener('click', () => { if (idx > 0) { idx--; applyScale(); } });
    if (btnReset) btnReset.addEventListener('click', () => { idx = 2; applyScale(); });
    if (btnInc) btnInc.addEventListener('click', () => { if (idx < scales.length - 1) { idx++; applyScale(); } });

    function updateScrollHints() {
      document.querySelectorAll('.table-wrap').forEach((wrap) => {
        const hint = wrap.previousElementSibling;
        if (hint && hint.classList.contains('scroll-hint')) {
          hint.classList.toggle('show', wrap.scrollWidth > wrap.clientWidth + 4);
        }
      });
    }
    window.addEventListener('resize', updateScrollHints);
    setTimeout(updateScrollHints, 120);

    // Tab variasi 1 deret
    const pills = document.querySelectorAll('.var-pill[data-target]');
    const panels = document.querySelectorAll('.var-panel');
    pills.forEach((pill) => {
      pill.addEventListener('click', () => {
        const target = pill.getAttribute('data-target');
        pills.forEach((p) => p.classList.toggle('active', p === pill));
        panels.forEach((pn) => pn.classList.toggle('active', pn.id === target));
        setTimeout(updateScrollHints, 50);
      });
    });

    function highlightTcGroup(groupId, pickedIdx) {
      const box = document.getElementById(groupId);
      if (!box) return;
      const ans = parseInt(box.getAttribute('data-ans'), 10);
      box.querySelectorAll('.tc-opt').forEach((opt) => {
        const oi = parseInt(opt.getAttribute('data-oi'), 10);
        opt.classList.remove('benar', 'salah');
        if (oi === ans) opt.classList.add('benar');
        else if (pickedIdx !== null && oi === pickedIdx) opt.classList.add('salah');
      });
    }

    function setRevealState(btn, open, pickedIdx = null) {
      const revId = btn.getAttribute('data-reveal');
      const box = document.getElementById(revId);
      if (!box) return;
      box.classList.toggle('open', open);
      const labelClosed = btn.getAttribute('data-label-closed') || 'Lihat Jawaban & Bedah Pola';
      const labelOpen = btn.getAttribute('data-label-open') || 'Sembunyikan Pembahasan';
      btn.textContent = open ? labelOpen : labelClosed;
      const tcId = btn.getAttribute('data-tc');
      if (tcId && open) highlightTcGroup(tcId, pickedIdx);
      const card = btn.closest('.card, .soal-item');
      if (card) {
        card.querySelectorAll('.bs-ans').forEach((el) => el.classList.toggle('open', open));
      }
      if (open) setTimeout(updateScrollHints, 50);
    }

    document.querySelectorAll('.tc-opt[data-group]').forEach((opt) => {
      opt.addEventListener('click', () => {
        const gid = opt.getAttribute('data-group');
        const oi = parseInt(opt.getAttribute('data-oi'), 10);
        const btn = document.querySelector('.btn-toggle[data-tc="' + gid + '"]');
        if (btn) setRevealState(btn, true, oi);
        else highlightTcGroup(gid, oi);
      });
    });

    document.querySelectorAll('.btn-toggle[data-reveal]').forEach((btn) => {
      btn.addEventListener('click', () => {
        const box = document.getElementById(btn.getAttribute('data-reveal'));
        if (!box) return;
        setRevealState(btn, !box.classList.contains('open'));
      });
    });

    const indexCards = Array.from(document.querySelectorAll('.index-link[data-subtes]'));
    const focusChips = Array.from(document.querySelectorAll('.filter-chip[data-focus]'));
    const subChips = Array.from(document.querySelectorAll('.filter-chip[data-subtes]'));
    const klasterChips = Array.from(document.querySelectorAll('.filter-chip[data-klaster]'));
    const summaryEl = document.getElementById('index-summary');
    const emptyEl = document.getElementById('index-empty-state');

    let activeFocus = 'ALL';
    let activeSubtes = 'ALL';
    let activeKlaster = 'ALL';

    function setActiveChip(chips, attr, value) {
      chips.forEach((c) => c.classList.toggle('active', (c.getAttribute(attr) || '') === value));
    }

    function syncKlasterUrl() {
      try {
        const url = new URL(window.location.href);
        if (activeKlaster === 'ALL') url.searchParams.delete('klaster');
        else url.searchParams.set('klaster', activeKlaster);
        window.history.replaceState(null, '', url.pathname + url.search + url.hash);
      } catch (e) {}
    }

    function applyIndexFilters() {
      if (!indexCards.length) return;
      let poolTotal = 0;
      let poolReady = 0;
      let poolTodo = 0;
      let poolPatokan = 0;
      let poolUnik = 0;
      let shown = 0;
      const poolSubtes = new Set();

      indexCards.forEach((link) => {
        const sub = link.getAttribute('data-subtes') || '';
        const role = link.getAttribute('data-role') || '';
        const klaster = link.getAttribute('data-klaster') || '';
        const ready = link.getAttribute('data-ready') === '1';
        const isDefault = link.getAttribute('data-default') !== '0';

        const inKlaster = (activeKlaster === 'ALL') ? isDefault : (klaster === activeKlaster);
        const matchSub = (activeSubtes === 'ALL' || sub === activeSubtes);

        if (inKlaster) {
          poolSubtes.add(sub);
          if (matchSub) {
            poolTotal++;
            if (ready) poolReady++;
            else poolTodo++;
            if (role === 'patokan_klaster') poolPatokan++;
            else if (role === 'unik_manual') poolUnik++;
          }
        }

        let matchFocus = true;
        if (activeFocus === 'READY') matchFocus = ready;
        else if (activeFocus === 'TODO') matchFocus = !ready;
        else if (activeFocus === 'KLASTER') matchFocus = (role === 'patokan_klaster');
        else if (activeFocus === 'UNIK') matchFocus = (role === 'unik_manual');

        const visible = inKlaster && matchSub && matchFocus;
        link.style.display = visible ? 'block' : 'none';
        if (visible) shown++;
      });

      focusChips.forEach((chip) => {
        const mode = chip.getAttribute('data-focus') || 'ALL';
        const label = chip.getAttribute('data-label') || '';
        if (!label) return;
        let cnt = poolTotal;
        if (mode === 'READY') cnt = poolReady;
        else if (mode === 'TODO') cnt = poolTodo;
        else if (mode === 'KLASTER') cnt = poolPatokan;
        else if (mode === 'UNIK') cnt = poolUnik;
        chip.textContent = label + ' (' + cnt + ')';
      });

      if (summaryEl) {
        if (activeKlaster !== 'ALL') {
          const kLabel = activeKlaster === 'UNIK' ? 'Unik' : activeKlaster;
          summaryEl.textContent = kLabel + ' · ' + shown + ' modul · ' + poolReady + ' siap, ' + poolTodo + ' belum.';
        } else if (activeSubtes !== 'ALL') {
          summaryEl.textContent = activeSubtes + ' · ' + shown + ' modul · ' + poolReady + ' siap ditinjau.';
        } else {
          summaryEl.textContent = poolTotal + ' modul dari ' + poolSubtes.size + ' subtes · ' + poolReady + ' siap ditinjau.';
        }
      }
      if (emptyEl) emptyEl.hidden = (shown > 0);
    }

    focusChips.forEach((chip) => {
      chip.addEventListener('click', () => {
        activeFocus = chip.getAttribute('data-focus') || 'ALL';
        setActiveChip(focusChips, 'data-focus', activeFocus);
        applyIndexFilters();
      });
    });

    subChips.forEach((chip) => {
      chip.addEventListener('click', () => {
        activeSubtes = chip.getAttribute('data-subtes') || 'ALL';
        setActiveChip(subChips, 'data-subtes', activeSubtes);
        if (activeKlaster !== 'ALL' && activeSubtes !== 'ALL') {
          const hasMatch = indexCards.some((link) => {
            return (link.getAttribute('data-klaster') || '') === activeKlaster
              && (link.getAttribute('data-subtes') || '') === activeSubtes;
          });
          if (!hasMatch) {
            activeKlaster = 'ALL';
            setActiveChip(klasterChips, 'data-klaster', 'ALL');
            syncKlasterUrl();
          }
        }
        applyIndexFilters();
      });
    });

    klasterChips.forEach((chip) => {
      chip.addEventListener('click', () => {
        activeKlaster = chip.getAttribute('data-klaster') || 'ALL';
        setActiveChip(klasterChips, 'data-klaster', activeKlaster);
        if (activeKlaster !== 'ALL') {
          activeSubtes = 'ALL';
          setActiveChip(subChips, 'data-subtes', 'ALL');
          if (activeFocus === 'KLASTER' || activeFocus === 'UNIK') {
            activeFocus = 'ALL';
            setActiveChip(focusChips, 'data-focus', 'ALL');
          }
        }
        if (chip.scrollIntoView) {
          chip.scrollIntoView({ behavior: 'smooth', inline: 'center', block: 'nearest' });
        }
        syncKlasterUrl();
        applyIndexFilters();
      });
    });

    if (indexCards.length && klasterChips.length) {
      try {
        const initKlaster = (new URLSearchParams(window.location.search).get('klaster') || '').toUpperCase();
        if (initKlaster && klasterChips.some((c) => (c.getAttribute('data-klaster') || '') === initKlaster)) {
          activeKlaster = initKlaster;
          setActiveChip(klasterChips, 'data-klaster', activeKlaster);
          const initChip = klasterChips.find((c) => (c.getAttribute('data-klaster') || '') === activeKlaster);
          if (initChip && initChip.scrollIntoView) {
            initChip.scrollIntoView({ inline: 'center', block: 'nearest' });
          }
        }
      } catch (e) {}
      applyIndexFilters();
    }
  })();
</script>
"""


def load_tracker_index() -> dict[str, dict]:
    if not TRACKER_PATH.exists():
        return {}
    try:
        raw = json.loads(TRACKER_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    modules = raw.get("modules") if isinstance(raw, dict) else None
    if not isinstance(modules, list):
        return {}
    index: dict[str, dict] = {}
    for item in modules:
        if isinstance(item, dict) and item.get("kode"):
            index[str(item["kode"]).lower()] = item
    return index


def clean_freq_label(raw: str) -> str:
    cleaned = re.sub(r"\s*\([^)]*soal\s*/\s*paket[^)]*\)", "", raw, flags=re.IGNORECASE).strip()
    return cleaned or raw.strip()


def normalize_tipe_soal(raw_tipe: str, n_opsi: int, pertanyaan: str = "") -> str:
    t = raw_tipe.strip()
    up = t.upper()
    if up in {"PG_5", "KUANTITAS_PQ", "KECUKUPAN_DATA", "PERNYATAAN_1234", "ISIAN_SINGKAT", "BENAR_SALAH_TABEL"}:
        return up
    if P_VS_Q_RE.search(t) or P_VS_Q_RE.search(pertanyaan):
        return "KUANTITAS_PQ"
    if ISIAN_RE.search(t) or (n_opsi == 0):
        return "ISIAN_SINGKAT"
    if KD_RE.search(t):
        return "KECUKUPAN_DATA"
    if P1234_RE.search(t):
        return "PERNYATAAN_1234"
    if BS_RE.search(t):
        return "BENAR_SALAH_TABEL"
    return "PG_5"


def _protect_math(text: str) -> tuple[str, list[str]]:
    tokens: list[str] = []

    def repl(match: re.Match[str]) -> str:
        idx = len(tokens)
        tokens.append(html.escape(match.group(0)))
        return f"\x00MATH{idx}\x00"

    protected = MATH_DISPLAY_RE.sub(repl, text)
    protected = MATH_INLINE_RE.sub(repl, protected)
    return protected, tokens


def _restore_math(text: str, tokens: list[str]) -> str:
    for idx, val in enumerate(tokens):
        text = text.replace(f"\x00MATH{idx}\x00", val)
    return text


def _apply_inline_formatting(escaped: str) -> str:
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    # Handle ***bold-italic***
    escaped = re.sub(r"\*\*\*([^\n*]+?)\*\*\*", r"<strong><em>\1</em></strong>", escaped)
    # Handle broken ***Bold** tail* pattern cleanly into balanced tags
    escaped = re.sub(
        r"\*\*\*([^*\n]+?)\*\*([^\n*]+?)\*",
        r"<em><strong>\1</strong>\2</em>",
        escaped,
    )

    def bold_cb(m: re.Match[str]) -> str:
        inner = m.group(1)
        inner = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", inner)
        return f"<strong>{inner}</strong>"

    escaped = re.sub(r"\*\*((?:(?!\*\*)[^\n])+?)\*\*", bold_cb, escaped)
    escaped = re.sub(r"(?<!\*)\*([^*\n]+)\*(?!\*)", r"<em>\1</em>", escaped)
    escaped = re.sub(r"==([^\n=]+?)==", r'<mark class="v3-hl">\1</mark>', escaped)
    escaped = escaped.replace("\n", "<br />")
    return escaped


def render_inline_md(text: str) -> str:
    if not text:
        return ""
    parts = SVG_RE.split(text)
    out: list[str] = []
    for part in parts:
        if not part:
            continue
        if SVG_RE.fullmatch(part):
            out.append(f'<div class="svg-wrap">{part}</div>')
        else:
            protected, tokens = _protect_math(part)
            escaped = html.escape(protected)
            formatted = _apply_inline_formatting(escaped)
            out.append(_restore_math(formatted, tokens))
    return "".join(out)


def _split_md_table_row(row: str) -> list[str]:
    protected, tokens = _protect_math(row.strip().strip("|"))
    cells = [_restore_math(c.strip(), tokens) for c in protected.split("|")]
    return cells


def render_block_md(text: str, trace_mode: bool = False) -> str:
    if not text:
        return ""
    # Flag raw fenced mermaid blocks clearly instead of rendering silent text
    if MERMAID_FENCE_RE.search(text):
        text = MERMAID_FENCE_RE.sub(
            "[MERMAID_BLOCK_TIDAK_DIDUKUNG: konversi ke SVG 360px]", text
        )

    lines = text.splitlines()
    out: list[str] = []
    in_table = False
    table_rows: list[str] = []
    list_tag: str | None = None
    in_quote = False
    quote_lines: list[str] = []

    def flush_list() -> None:
        nonlocal list_tag
        if list_tag:
            out.append(f"</{list_tag}>")
            list_tag = None

    def flush_quote() -> None:
        nonlocal in_quote, quote_lines
        if in_quote:
            out.append(f"<blockquote>{render_inline_md(chr(10).join(quote_lines))}</blockquote>")
            in_quote = False
            quote_lines = []

    def flush_table() -> None:
        nonlocal in_table, table_rows
        if not in_table:
            return
        rows_html = []
        for idx, row in enumerate(table_rows):
            cells = _split_md_table_row(row)
            if idx == 1 and all(re.fullmatch(r":?-+:?", c) for c in cells):
                continue
            tag = "th" if idx == 0 else "td"
            row_cells = "".join(f"<{tag}>{render_inline_md(c)}</{tag}>" for c in cells)
            rows_html.append(f"<tr>{row_cells}</tr>")
        cls = "table-wrap trace-table-wrap" if trace_mode else "table-wrap"
        out.append(
            '<div class="scroll-hint">&larr; Geser tabel &rarr;</div>'
            f'<div class="{cls}"><table>{"".join(rows_html)}</table></div>'
        )
        in_table = False
        table_rows = []

    for line in lines:
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            flush_list()
            flush_quote()
            in_table = True
            table_rows.append(s)
            continue
        flush_table()

        if s.startswith(">"):
            flush_list()
            in_quote = True
            quote_lines.append(re.sub(r"^>\s?", "", s))
            continue
        flush_quote()

        if not s:
            flush_list()
            continue

        if "[MERMAID_BLOCK_TIDAK_DIDUKUNG:" in s:
            flush_list()
            out.append(f'<div class="card-warn">{html.escape(s)}</div>')
        elif s.startswith("### "):
            flush_list()
            out.append(f"<h3>{render_inline_md(s[4:].strip())}</h3>")
        elif s.startswith("## "):
            flush_list()
            out.append(f"<h2>{render_inline_md(s[3:].strip())}</h2>")
        elif s.startswith("# "):
            flush_list()
            out.append(f"<h1>{render_inline_md(s[2:].strip())}</h1>")
        elif re.match(r"^[-*•]\s+", s):
            if list_tag != "ul":
                flush_list()
                out.append("<ul>")
                list_tag = "ul"
            item_txt = re.sub(r"^[-*•]\s+", "", s)
            out.append(f"<li>{render_inline_md(item_txt)}</li>")
        elif re.match(r"^\d+\.\s+", s):
            if list_tag != "ol":
                flush_list()
                out.append("<ol>")
                list_tag = "ol"
            item_txt = re.sub(r"^\d+\.\s+", "", s)
            out.append(f"<li>{render_inline_md(item_txt)}</li>")
        else:
            flush_list()
            out.append(f"<p>{render_inline_md(s)}</p>")

    flush_list()
    flush_quote()
    flush_table()
    return "".join(out)


def render_visual(visual: object) -> str:
    if not isinstance(visual, dict):
        return ""
    tipe = str(visual.get("tipe") or "").strip().lower()
    kode = str(visual.get("kode") or "")
    caption = str(visual.get("caption") or "")
    if not kode:
        return ""
    cap_html = f'<div class="cell-sub" style="margin-top:6px;">{render_inline_md(caption)}</div>' if caption else ""
    if tipe == "mermaid" and "<svg" not in kode.lower():
        return (
            '<div class="card-warn"><strong>Mermaid tidak didukung di preview 360px.</strong> '
            f'Konversi diagram ini ke SVG <code>viewBox=\'0 0 360 H\'</code>.{cap_html}</div>'
        )
    if "<svg" in kode.lower():
        return f'<div class="svg-wrap">{kode}{cap_html}</div>'
    return f"<pre>{html.escape(kode)}</pre>{cap_html}"


def render_trace_table(trace: object) -> str:
    if not isinstance(trace, dict):
        return ""
    headers = trace.get("headers") or []
    rows = trace.get("rows") or []
    if not headers or not rows:
        return ""
    judul = str(trace.get("judul") or "").strip()
    catatan = str(trace.get("catatan") or "").strip()
    th_html = "".join(f"<th>{render_inline_md(str(h))}</th>" for h in headers)
    tr_html = []
    for r in rows:
        if not isinstance(r, list):
            continue
        tds = "".join(f"<td>{render_inline_md(str(c))}</td>" for c in r)
        tr_html.append(f"<tr>{tds}</tr>")
    title_html = f"<h3>{html.escape(judul)}</h3>" if judul else ""
    note_html = f'<div class="cell-sub" style="margin-top:4px;">{render_inline_md(catatan)}</div>' if catatan else ""
    return (
        f"{title_html}"
        '<div class="scroll-hint">&larr; Geser tabel &rarr;</div>'
        '<div class="table-wrap trace-table-wrap">'
        f"<table><thead><tr>{th_html}</tr></thead><tbody>{''.join(tr_html)}</tbody></table>"
        f"</div>{note_html}"
    )


def render_diff_cards(items: object) -> str:
    if not isinstance(items, list) or not items:
        return ""
    cards = []
    for item in items:
        if not isinstance(item, dict):
            continue
        label = str(item.get("label") or "").strip()
        salah = str(item.get("salah") or "").strip()
        benar = str(item.get("benar") or "").strip()
        ubah = str(item.get("ubah_apa") or "").strip()
        parts = []
        if label:
            parts.append(f'<div class="diff-label">{html.escape(label)}</div>')
        if salah:
            parts.append(f'<div class="diff-bad"><strong>&cross; Salah:</strong> {render_inline_md(salah)}</div>')
        if benar:
            parts.append(f'<div class="diff-good"><strong>&check; Benar:</strong> {render_inline_md(benar)}</div>')
        if ubah:
            parts.append(f'<div class="diff-note"><strong>Ubah 1 unsur:</strong> {render_inline_md(ubah)}</div>')
        cards.append(f'<div class="diff-card">{"".join(parts)}</div>')
    return f'<div class="diff-list">{"".join(cards)}</div>' if cards else ""


def render_xray_box(bukti: object) -> str:
    if not isinstance(bukti, dict):
        return ""
    paragraf = str(bukti.get("paragraf") or "").strip()
    kutipan = str(bukti.get("kutipan") or "").strip()
    parafrasa = str(bukti.get("parafrasa_benar") or "").strip()
    if not (paragraf or kutipan or parafrasa):
        return ""
    tag = f'<span class="xray-tag">Bukti teks &middot; {html.escape(paragraf or "Teks")}</span>'
    q_html = f'<div class="xray-quote">&ldquo;{render_inline_md(kutipan)}&rdquo;</div>' if kutipan else ""
    p_html = f'<div class="xray-para">&rarr; {render_inline_md(parafrasa)}</div>' if parafrasa else ""
    return f'<div class="xray-box">{tag}{q_html}{p_html}</div>'


def render_passage_drawer(stimulus: str, label: str = "Baca Wacana Utama") -> str:
    cleaned = stimulus.strip()
    if not cleaned:
        return ""
    return (
        f'<details class="passage-drawer"><summary>{html.escape(label)}</summary>'
        f'<div class="passage-box"><div class="passage-hint">Geser di dalam area ini untuk membaca teks lengkap.</div>'
        f"{render_block_md(cleaned)}</div></details>"
    )


def _is_intro_duplicate_of_table(intro: str, tabel: dict | None) -> bool:
    if not intro or not isinstance(tabel, dict):
        return False
    if "| --- |" in intro or "|---|" in intro or "Pola & Contoh" in intro:
        return True
    rows_text = " ".join(
        str(b.get("nama_pola") or "") + " " + str(b.get("contoh") or "")
        for b in (tabel.get("baris") or [])
        if isinstance(b, dict)
    )
    intro_words = set(re.findall(r"[a-zA-Z0-9]{4,}", intro.lower()))
    row_words = set(re.findall(r"[a-zA-Z0-9]{4,}", rows_text.lower()))
    if intro_words and row_words and len(intro_words & row_words) / len(intro_words) >= 0.55:
        return True
    return False


def render_garis_besar_by_pola(tabel: dict, pola: str, intro_md: str = "") -> str:
    """Render tabel_garis_besar sebagai daftar aturan datar (anti-nested-card) per pola."""
    default_titles = {
        "T1A": "Peta Aturan & Pola Kunci",
        "T1B": "Prinsip Uji Paling Fatal",
        "T2A": "Kartu Pemicu & Rumus Cepat",
        "T2B": "Aturan Main & Langkah Dekoding",
        "T3": "Peta Translasi Cerita ke Model",
        "T4": "Pola Pengecoh Wacana",
    }
    labels_by_pola = {
        "T1A": ("Cara baca", "Dilanggar jika"),
        "T1B": ("Uji cepat", "Kesalahan umum"),
        "T2A": ("Langkah ringkas", "Kasus tepi"),
        "T2B": ("Langkah dekoding", "Jebakan"),
        "T3": ("Arti variabel", "Jebakan satuan"),
        "T4": ("Cara eliminasi", "Jebakan pengecoh"),
    }
    judul = str(tabel.get("judul") or default_titles.get(pola, "Gambaran Garis Besar"))
    ok_lbl, err_lbl = labels_by_pola.get(pola, ("Cara baca", "Dilanggar jika"))
    baris = tabel.get("baris") or []

    cards_html: list[str] = []
    bad_schema_rows = 0
    for b in baris:
        if not isinstance(b, dict):
            continue
        if any(k in b for k in ("kolom_1", "kolom_2", "kolom_3")) and not b.get("nama_pola"):
            bad_schema_rows += 1
            continue
        nama_pola = str(b.get("nama_pola") or "").strip()
        simbol = str(b.get("simbol") or "").strip()
        contoh = str(b.get("contoh") or "").strip()
        cara_baca = str(b.get("cara_baca") or "").strip()
        aturan_salah = str(b.get("aturan_salah") or "").strip()
        contoh_salah = str(b.get("contoh_salah") or "").strip()

        simbol_html = f'<span class="cell-simbol">{render_inline_md(simbol)}</span>' if simbol else ""
        ex_html = f'<div class="rule-example">{render_inline_md(contoh)}</div>' if contoh else ""
        err_body = render_inline_md(aturan_salah)
        if contoh_salah:
            err_body += f'<div class="cell-sub" style="margin-top:3px;">Contoh salah: {render_inline_md(contoh_salah)}</div>'

        cards_html.append(
            '<div class="rule-card">'
            f'<div class="rule-head"><span class="rule-title">{render_inline_md(nama_pola)}</span>{simbol_html}</div>'
            f"{ex_html}"
            '<div class="rule-pair">'
            f'<div class="rule-ok"><span class="rule-tag">{html.escape(ok_lbl)}</span>{render_inline_md(cara_baca)}</div>'
            f'<div class="rule-err"><span class="rule-tag">{html.escape(err_lbl)}</span>{err_body}</div>'
            "</div></div>"
        )

    parts = [
        '<span class="mod-kicker">Konsep Inti</span>',
        f'<h2 class="mod-sec-title">{html.escape(judul)}</h2>',
    ]
    if intro_md:
        parts.append(f'<div class="mod-intro">{render_block_md(intro_md)}</div>')
    if tabel.get("catatan_atas_markdown"):
        parts.append(render_block_md(str(tabel["catatan_atas_markdown"])))
    if bad_schema_rows > 0:
        parts.append(
            '<div class="card-warn"><strong>Skema JSON usang terdeteksi:</strong> '
            f"{bad_schema_rows} baris memakai key <code>kolom_1/2/3</code> (seharusnya "
            "<code>nama_pola</code>, <code>contoh</code>, <code>cara_baca</code>, "
            "<code>aturan_salah</code>, <code>contoh_salah</code>).</div>"
        )
    if cards_html:
        parts.append(f'<div class="rule-list">{"".join(cards_html)}</div>')
    if tabel.get("catatan_bawah_markdown"):
        parts.append(render_block_md(str(tabel["catatan_bawah_markdown"])))
    return f'<section class="mod-section" id="konsep-inti">{"".join(parts)}</section>'


def _short_drawer_label(raw_label: str, kind: str) -> str:
    low = raw_label.lower()
    if kind == "contoh":
        if "sinyal" in low and "contoh" not in low:
            return "Sinyal"
        return "Contoh"
    if "pembeda" in low:
        return "Beda"
    if "jebakan" in low or "salah" in low:
        return "Jebakan"
    return "Catatan"


def render_detail_materi_laci(dml: dict, force_closed: bool = True) -> str:
    kelompok = dml.get("kelompok") or []
    if not isinstance(kelompok, list) or not kelompok:
        return ""
    judul_blok = str(dml.get("judul_blok") or "Laci Referensi Lengkap")
    subjudul = str(dml.get("subjudul_ringkas") or "").strip()
    labels = dml.get("label_kolom") or {}
    l1 = str(labels.get("kolom_1") or "Aturan / Poin").strip()
    l2 = str(labels.get("kolom_2") or "Contoh Penerapan").strip()
    l3 = str(labels.get("kolom_3") or "Jebakan / Catatan").strip()
    s2 = _short_drawer_label(l2, "contoh")
    s3 = _short_drawer_label(l3, "catatan")

    total_items = sum(len(k.get("butir") or []) for k in kelompok if isinstance(k, dict))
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
                parts.append(f'<div class="drawer-field">{render_inline_md(penjelasan)}</div>')
            if contoh:
                parts.append(
                    f'<div class="drawer-field drawer-field-ex">'
                    f'<span class="drawer-field-label">{html.escape(s2)}:</span>'
                    f"{render_inline_md(contoh)}</div>"
                )
            if jebakan:
                parts.append(
                    f'<div class="drawer-field drawer-field-trap">'
                    f'<span class="drawer-field-label">{html.escape(s3)}:</span>'
                    f"{render_inline_md(jebakan)}</div>"
                )
            if b.get("visual"):
                parts.append(render_visual(b["visual"]))
            items_html.append(f'<div class="drawer-item">{"".join(parts)}</div>')

        ringkasan_html = f'<div class="drawer-group-desc">{render_inline_md(ringkasan_k)}</div>' if ringkasan_k else ""
        groups_html.append(
            f'<details class="drawer-group"{open_attr}>'
            f"<summary>{nama_k}</summary>"
            f'<div class="drawer-group-body">{ringkasan_html}{"".join(items_html)}</div>'
            "</details>"
        )

    if not groups_html:
        return ""
    outer_open_attr = " open" if (any_open and not force_closed) else ""
    meta_sub = f"{len(kelompok)} kelompok &middot; {total_items} entri — buka bila perlu."
    sub_html = f'<div class="drawer-meta">{meta_sub}' + (f" {render_inline_md(subjudul)}" if subjudul else "") + "</div>"
    legend_html = (
        f'<div class="drawer-legend">Format butir: {html.escape(l1)} &middot; '
        f'{html.escape(s2)} ({html.escape(l2)}) &middot; {html.escape(s3)} ({html.escape(l3)})</div>'
    )
    return (
        '<section class="mod-section" id="laci-referensi">'
        '<span class="mod-kicker">Laci Referensi</span>'
        f'<details class="drawer-card"{outer_open_attr}>'
        f"<summary>{html.escape(judul_blok)}</summary>"
        f'<div class="drawer-body">{sub_html}{legend_html}{"".join(groups_html)}</div>'
        "</details></section>"
    )


def _format_option_html(raw_opt: str, extra_cls: str = "", as_button: bool = False, attrs: str = "") -> str:
    m = OPSI_PREFIX_RE.match(raw_opt.strip())
    if m:
        label, body = m.group(1).upper() + ".", m.group(2)
        inner = f'<span class="opsi-label">{label}</span><div class="opsi-text">{render_inline_md(body)}</div>'
    else:
        inner = f'<div class="opsi-text">{render_inline_md(raw_opt)}</div>'
    cls = f"opsi-item {extra_cls}".strip()
    if as_button:
        return f'<button type="button" class="{cls}" {attrs}>{inner}</button>'
    return f'<div class="{cls}" {attrs}>{inner}</div>'


def _render_pq_or_markdown(pertanyaan: str, tipe: str) -> str:
    """Deteksi tabel P | Q di KUANTITAS_PQ dan kotak (1)/(2) di KECUKUPAN_DATA."""
    if tipe == "KUANTITAS_PQ":
        lines = pertanyaan.splitlines()
        # Cari blok tabel markdown 2 kolom tepat
        tbl_start = tbl_end = None
        for idx, ln in enumerate(lines):
            s = ln.strip()
            if s.startswith("|") and s.endswith("|"):
                if tbl_start is None:
                    tbl_start = idx
                tbl_end = idx + 1
            elif tbl_start is not None:
                break
        if tbl_start is not None and tbl_end is not None and tbl_end - tbl_start >= 3:
            headers = _split_md_table_row(lines[tbl_start])
            data_row = _split_md_table_row(lines[tbl_end - 1])
            if len(headers) == 2 and len(data_row) == 2:
                before = "\n".join(lines[:tbl_start]).strip()
                after = "\n".join(lines[tbl_end:]).strip()
                pq_html = (
                    '<div class="pq-grid">'
                    f'<div class="pq-col"><div class="pq-head">{render_inline_md(headers[0])}</div>{render_inline_md(data_row[0])}</div>'
                    f'<div class="pq-col"><div class="pq-head">{render_inline_md(headers[1])}</div>{render_inline_md(data_row[1])}</div>'
                    "</div>"
                )
                return render_block_md(before) + pq_html + render_block_md(after)
    if tipe == "KECUKUPAN_DATA":
        out_parts = []
        for para in pertanyaan.split("\n"):
            s = para.strip()
            if re.match(r"^\([12]\)\s+", s):
                out_parts.append(f'<div class="kd-stmt">{render_inline_md(s)}</div>')
            elif s:
                out_parts.append(render_block_md(s))
        return "".join(out_parts)
    if tipe == "BENAR_SALAH_TABEL":
        # Hilangkan tabel markdown 4 kolom [ ] | [ ] bila pernyataan_bs sudah terstruktur
        cleaned = re.sub(
            r"(?:\|[^\n]+\|\s*\n){2,}",
            "",
            pertanyaan,
        ).strip()
        return render_block_md(cleaned)
    return render_block_md(pertanyaan)


def _render_pernyataan_bs(items: object) -> str:
    if not isinstance(items, list) or not items:
        return ""
    cards = []
    for item in items:
        if not isinstance(item, dict):
            continue
        no = item.get("nomor", "")
        teks = str(item.get("pernyataan") or "")
        benar = bool(item.get("benar"))
        bukti = str(item.get("bukti") or "").strip()
        pill = (
            '<span class="bs-pill-true">Benar</span>'
            if benar
            else '<span class="bs-pill-false">Salah</span>'
        )
        bukti_html = render_inline_md(bukti) if bukti else ""
        cards.append(
            '<div class="bs-card">'
            f'<div class="bs-no">Pernyataan {html.escape(str(no))}</div>'
            f"<div>{render_inline_md(teks)}</div>"
            f'<div class="bs-ans">{pill}{bukti_html}</div>'
            "</div>"
        )
    return f'<div class="bs-list">{"".join(cards)}</div>' if cards else ""


def render_garis_besar_by_pola_legacy(tabel: dict, pola: str, intro_md: str = "") -> str:
    """Render tabel_garis_besar versi lama (stacked card di dalam .card) untuk tampilan PU."""
    default_titles = {
        "T1A": "Peta Aturan & Pola Kunci",
        "T1B": "Prinsip Uji Paling Fatal",
        "T2A": "Kartu Pemicu & Rumus Cepat",
        "T2B": "Aturan Main & Langkah Dekoding",
        "T3": "Peta Translasi Cerita ke Model",
        "T4": "Pola Pengecoh Wacana",
    }
    labels_by_pola = {
        "T1A": ("Cara Baca", "Dilanggar Jika"),
        "T1B": ("Cara Uji Cepat", "Kesalahan Umum"),
        "T2A": ("Langkah Ringkas", "Syarat / Kasus Tepi"),
        "T2B": ("Langkah Dekoding", "Jebakan Backtracking"),
        "T3": ("Arti Variabel & Satuan", "Jebakan Satuan / Batas"),
        "T4": ("Cara Eliminasi", "Jebakan Pengecoh"),
    }
    judul = str(tabel.get("judul") or default_titles.get(pola, "Gambaran Garis Besar"))
    ok_lbl, err_lbl = labels_by_pola.get(pola, ("Cara Baca", "Dilanggar Jika"))
    baris = tabel.get("baris") or []

    cards_html: list[str] = []
    bad_schema_rows = 0
    for b in baris:
        if not isinstance(b, dict):
            continue
        if any(k in b for k in ("kolom_1", "kolom_2", "kolom_3")) and not b.get("nama_pola"):
            bad_schema_rows += 1
            continue
        nama_pola = str(b.get("nama_pola") or "").strip()
        simbol = str(b.get("simbol") or "").strip()
        contoh = str(b.get("contoh") or "").strip()
        cara_baca = str(b.get("cara_baca") or "").strip()
        aturan_salah = str(b.get("aturan_salah") or "").strip()
        contoh_salah = str(b.get("contoh_salah") or "").strip()

        simbol_html = f'<span class="cell-simbol">{render_inline_md(simbol)}</span>' if simbol else ""
        ex_html = f'<div class="cell-sub">{render_inline_md(contoh)}</div>' if contoh else ""
        err_html = f'<div class="cell-err-top">{render_inline_md(aturan_salah)}</div>' if aturan_salah else ""
        if contoh_salah:
            err_html += f'<div class="cell-sub">{render_inline_md(contoh_salah)}</div>'

        cards_html.append(
            "<tr>"
            f'<td><div class="cell-top">{render_inline_md(nama_pola)}{simbol_html}</div>{ex_html}</td>'
            f"<td>{render_inline_md(cara_baca)}</td>"
            f"<td>{err_html}</td>"
            "</tr>"
        )

    raw_labels = tabel.get("label_kolom")
    if isinstance(raw_labels, dict):
        label_kolom = [
            str(raw_labels.get("kolom_1") or "Pola & Contoh"),
            str(raw_labels.get("kolom_2") or ok_lbl),
            str(raw_labels.get("kolom_3") or err_lbl),
        ]
    elif isinstance(raw_labels, list) and raw_labels:
        label_kolom = [str(c) for c in raw_labels]
    else:
        label_kolom = ["Pola & Contoh", ok_lbl, err_lbl]
    th_html = "".join(f"<th>{html.escape(c)}</th>" for c in label_kolom)

    parts = [f"<h2>{html.escape(judul)}</h2>"]
    if intro_md:
        parts.append(f'<div class="card-intro">{render_block_md(intro_md)}</div>')
    if tabel.get("catatan_atas_markdown"):
        parts.append(render_block_md(str(tabel["catatan_atas_markdown"])))
    if bad_schema_rows > 0:
        parts.append(
            '<div class="card-warn"><strong>Skema JSON usang terdeteksi:</strong> '
            f"{bad_schema_rows} baris memakai key <code>kolom_1/2/3</code> (seharusnya "
            "<code>nama_pola</code>, <code>contoh</code>, <code>cara_baca</code>, "
            "<code>aturan_salah</code>, <code>contoh_salah</code>).</div>"
        )
    if cards_html:
        parts.append(
            f'<div class="table-wrap"><table><thead><tr>{th_html}</tr></thead>'
            f'<tbody>{"".join(cards_html)}</tbody></table></div>'
        )
    if tabel.get("catatan_bawah_markdown"):
        parts.append(render_block_md(str(tabel["catatan_bawah_markdown"])))
    return f'<div class="card">{"".join(parts)}</div>'


def _is_empty_module_data(data: dict) -> bool:
    z1 = data.get("zona_1_peta_taktis")
    z2 = data.get("zona_2_variasi_inti")
    z3 = data.get("zona_3_uji_pemahaman")
    has_z1 = isinstance(z1, dict) and any(
        bool(z1.get(k))
        for k in ("exam_hook", "tabel_garis_besar", "konsep_inti_markdown", "detail_materi_lengkap", "radar_jebakan_utbk", "stimulus_utama_bersama")
    )
    has_z2 = isinstance(z2, list) and len(z2) > 0
    has_z3 = isinstance(z3, list) and len(z3) > 0
    return not (has_z1 or has_z2 or has_z3)


def render_empty_module_page(data: dict, meta: dict | None = None) -> tuple[str, str]:
    kode = str(data.get("kode_subbab") or (meta or {}).get("kode") or "")
    judul = str(data.get("judul_subbab") or (meta or {}).get("judul") or kode)
    klaster = str((meta or {}).get("klaster_format") or "")
    kode_txt = f"{klaster} · {kode.upper()}" if klaster else kode.upper()
    body = (
        '<div class="card">'
        f'<div class="meta-row"><span class="badge">{html.escape(kode_txt)}</span></div>'
        f"<h1>{html.escape(judul)}</h1>"
        '<p class="cell-sub" style="margin-top:8px;">Materi sampel ini masih kosong.</p>'
        "</div>"
    )
    return judul, body


def render_three_zone_page_legacy(data: dict, meta: dict | None = None) -> tuple[str, str]:
    if _is_empty_module_data(data):
        return render_empty_module_page(data, meta)
    kode = str(data.get("kode_subbab") or (meta or {}).get("kode") or "")
    subtes = str(data.get("subtes") or (meta or {}).get("subtes") or "")
    judul = str(data.get("judul_subbab") or kode)
    klas = str(data.get("klasifikasi_materi") or "")
    pola = str(data.get("pola") or (meta or {}).get("pola") or "T1A").upper()
    modifiers = set(str(m) for m in (data.get("modifiers") or (meta or {}).get("modifiers") or []))
    z1 = data.get("zona_1_peta_taktis") or {}
    frek = clean_freq_label(str(z1.get("frekuensi_utbk") or ""))
    stimulus_bersama = str(z1.get("stimulus_utama_bersama") or "").strip()

    badges = []
    if subtes:
        badges.append(f'<span class="badge">{html.escape(subtes)}</span>')
    if klas:
        badges.append(f'<span class="badge">{html.escape(klas)}</span>')
    if "BILINGUAL_EN" in modifiers:
        badges.append('<span class="badge-en">EN/ID</span>')
    if frek:
        badges.append(f'<span class="badge-freq">🔥 Frekuensi UTBK: {html.escape(frek)}</span>')

    body = [
        '<div class="card">'
        f'<div class="meta-row">{"".join(badges)}</div>'
        f"<h1>{html.escape(judul)}</h1>"
        + (f'<div class="cell-sub">{html.escape(str(data.get("bab")))}</div>' if data.get("bab") else "")
        + "</div>"
    ]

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
            '<button type="button" class="btn-toggle" data-reveal="hook-reveal" '
            'data-label-closed="Lihat Jawaban Pemantik" data-label-open="Sembunyikan Jawaban">'
            "Lihat Jawaban Pemantik</button>"
            f'<div class="reveal-box" id="hook-reveal">{"".join(opsi_html)}{render_block_md(penjelasan)}</div>'
            "</div></div>"
        )

    z1_visual_html = f'<div class="card">{render_visual(z1["visual"])}</div>' if z1.get("visual") else ""
    if z1_visual_html and (pola in {"T2A", "T2B"} or "VISUAL_BERAT" in modifiers):
        body.append(z1_visual_html)

    tabel = z1.get("tabel_garis_besar")
    intro_raw = str(z1.get("konsep_inti_markdown") or "").strip()
    has_tabel = isinstance(tabel, dict) and bool(tabel.get("baris"))
    intro_clean = "" if _is_intro_duplicate_of_table(intro_raw, tabel if has_tabel else None) else intro_raw

    if has_tabel:
        body.append(render_garis_besar_by_pola_legacy(tabel, pola, intro_md=intro_clean))
    elif intro_raw:
        body.append(f'<div class="card"><h2>Ringkasan Konsep</h2>{render_block_md(intro_raw, trace_mode=(pola == "T2B"))}</div>')

    dml = z1.get("detail_materi_lengkap")
    if isinstance(dml, dict) and bool(dml.get("kelompok")):
        body.append(render_detail_materi_laci(dml, force_closed=True))

    if z1_visual_html and not (pola in {"T2A", "T2B"} or "VISUAL_BERAT" in modifiers):
        body.append(z1_visual_html)

    jebakan = z1.get("radar_jebakan_utbk") or []
    if isinstance(jebakan, list) and jebakan:
        li = "".join(f"<li>{render_inline_md(str(j))}</li>" for j in jebakan)
        body.append(f'<div class="card"><h2>Yang Sering Bikin Terkecoh</h2><ul>{li}</ul></div>')

    if stimulus_bersama:
        body.append(
            '<div class="card"><h2>Wacana Utama</h2>'
            '<div class="passage-hint">Geser di dalam kotak untuk membaca. Di Variasi &amp; Soal juga tersedia tombol buka wacana.</div>'
            f'<div class="passage-box">{render_block_md(stimulus_bersama)}</div></div>'
        )

    variasi_list = data.get("zona_2_variasi_inti") or []
    if isinstance(variasi_list, list) and variasi_list:
        has_legacy_cat = any(
            str(v.get("kategori_variasi") or "").strip() != "Variasi"
            for v in variasi_list
            if isinstance(v, dict)
        )
        pills_html: list[str] = []
        panels_html: list[str] = []
        for idx, v in enumerate(variasi_list, start=1):
            if not isinstance(v, dict):
                continue
            no = v.get("nomor_variasi") or idx
            pid = f"var-{no}"
            active_cls = " active" if idx == 1 else ""
            pills_html.append(
                f'<button type="button" class="var-pill{active_cls}" data-target="{pid}">V{html.escape(str(no))}</button>'
            )

            nama = str(v.get("nama_variasi") or f"Variasi {no}")
            stimulus = str(v.get("stimulus_mini") or "")
            tebak = v.get("tebak_cepat") if isinstance(v.get("tebak_cepat"), dict) else {}
            tc_q = str(tebak.get("pertanyaan") or "").strip()
            opsi_tebak = tebak.get("opsi") if isinstance(tebak.get("opsi"), list) else []
            ans_idx = tebak.get("jawaban_benar_index")
            tc_pk = str(tebak.get("penjelasan_kilat") or "").strip()
            tc_group_id = f"tc-{pid}"

            tc_html = ""
            tc_reveal_opsi = ""
            if opsi_tebak:
                opt_static = [
                    f'<div class="opsi-item"><div>{render_inline_md(str(op))}</div></div>'
                    for op in opsi_tebak
                ]
                opt_reveal = [
                    f'<div class="{"opsi-item benar" if oi == ans_idx else "opsi-item"}"><div>{render_inline_md(str(op))}</div></div>'
                    for oi, op in enumerate(opsi_tebak)
                ]
                tc_html = "".join(opt_static)
                tc_reveal_opsi = "".join(opt_reveal)

            bedah = str(v.get("bedah_pola_markdown") or "")
            kunci = str(v.get("kunci_pembeda") or "")
            reveal_id = f"rev-{pid}"
            vis_html = render_visual(v.get("visual"))
            passage_btn = render_passage_drawer(stimulus_bersama) if (pola == "T4" and stimulus_bersama) else ""
            diff_html = render_diff_cards(v.get("kontras_salah_benar"))
            trace_html = render_trace_table(v.get("trace_table"))
            xray_html = render_xray_box(v.get("bukti_teks"))
            tc_explain_html = (
                f'<div class="tc-explain"><strong>Penjelasan cepat:</strong> {render_inline_md(tc_pk)}</div>'
                if tc_pk
                else ""
            )

            if pola in {"T2A", "T2B"} or "VISUAL_BERAT" in modifiers:
                content_block = vis_html + render_block_md(stimulus, trace_mode=(pola == "T2B"))
            else:
                content_block = render_block_md(stimulus, trace_mode=(pola == "T2B")) + vis_html

            bedah_rendered = render_block_md(bedah, trace_mode=(pola == "T2B"))
            if pola == "T3":
                bedah_rendered = f'<div class="step-block">{bedah_rendered}</div>'

            panels_html.append(
                f'<div class="var-panel{active_cls}" id="{pid}">'
                f"<h3>V{html.escape(str(no))}. {html.escape(nama)}</h3>"
                f"{passage_btn}"
                f"{content_block}"
                f"{tc_html}"
                f'<button type="button" class="btn-toggle" data-reveal="{reveal_id}" '
                'data-label-closed="Lihat Jawaban &amp; Bedah Pola" data-label-open="Sembunyikan Pembahasan">'
                "Lihat Jawaban &amp; Bedah Pola</button>"
                f'<div class="reveal-box" id="{reveal_id}">'
                f"{tc_reveal_opsi}{tc_explain_html}{xray_html}{diff_html}{trace_html}{bedah_rendered}"
                + (f'<div class="card-soft">{render_block_md(kunci)}</div>' if kunci else "")
                + "</div></div>"
            )

        legacy_note = (
            '<div class="legacy-note">Draf pra-revisi: tab variasi diratakan ke 1 deret progresif.</div>'
            if has_legacy_cat
            else ""
        )
        body.append(
            '<div class="card"><h2>Variasi Soal</h2>'
            f"{legacy_note}"
            f'<div class="var-nav"><div class="var-nav-row var-nav-single"><div class="var-pills">{"".join(pills_html)}</div></div></div>'
            f'{"".join(panels_html)}'
            "</div>"
        )

    kontras = data.get("ringkasan_kontras_cepat_markdown")
    if kontras:
        body.append(f'<div class="card"><h2>Ringkasan Kontras Cepat</h2>{render_block_md(str(kontras))}</div>')

    soal_list = data.get("zona_3_uji_pemahaman") or []
    if isinstance(soal_list, list) and soal_list:
        badge_map = {
            "KUANTITAS_PQ": "P vs Q (A–D)",
            "KECUKUPAN_DATA": "Kecukupan Data",
            "PERNYATAAN_1234": "Pernyataan (1)–(4)",
            "ISIAN_SINGKAT": "Isian Singkat",
            "BENAR_SALAH_TABEL": "Benar / Salah",
            "PG_5": "PG 5 Opsi",
        }
        soal_cards = []
        for idx, s in enumerate(soal_list, start=1):
            if not isinstance(s, dict):
                continue
            no = s.get("nomor_soal") or idx
            pertanyaan = str(s.get("pertanyaan_markdown") or "")
            opsi = s.get("opsi_jawaban") if isinstance(s.get("opsi_jawaban"), list) else []
            tipe = normalize_tipe_soal(str(s.get("tipe_soal_utbk") or ""), len(opsi), pertanyaan)
            kunci = str(s.get("kunci_jawaban") or "").strip()
            kunci_display = kunci if tipe == "ISIAN_SINGKAT" else kunci.upper()
            bedah = DUP_KUNCI_RE.sub("", str(s.get("bedah_cepat_markdown") or "")).strip()
            rev_id = f"rev-soal-{no}"

            tipe_badge = f'<span class="soal-meta-badge">{html.escape(badge_map.get(tipe, tipe))}</span>'
            passage_btn = render_passage_drawer(stimulus_bersama) if (pola == "T4" and stimulus_bersama) else ""
            bs_html = _render_pernyataan_bs(s.get("pernyataan_bs")) if tipe == "BENAR_SALAH_TABEL" else ""
            has_bs_struct = bool(bs_html)
            q_html = _render_pq_or_markdown(pertanyaan, tipe if (tipe != "BENAR_SALAH_TABEL" or has_bs_struct) else "PG_5")

            if tipe == "ISIAN_SINGKAT":
                petunjuk = str(s.get("petunjuk_format_isian") or "Tulis jawaban angka/kata singkat sesuai soal.").strip()
                opsi_block = (
                    '<div class="short-answer-box">'
                    '<div class="short-answer-label">Jawaban Isian Singkat</div>'
                    f'<input type="text" class="short-answer-input" placeholder="{html.escape(petunjuk)}" '
                    f'aria-label="Jawaban isian singkat soal {html.escape(str(no))}" />'
                    "</div>"
                )
            else:
                opsi_block = "".join(
                    f'<div class="opsi-item"><div>{render_inline_md(str(o))}</div></div>'
                    for o in opsi
                )

            xray_html = render_xray_box(s.get("bukti_teks"))
            soal_cards.append(
                '<div class="card">'
                f"<h3>Soal {html.escape(str(no))}</h3>"
                f"{passage_btn}"
                f"{render_visual(s.get('visual'))}"
                f"{q_html}"
                f"{bs_html}"
                f"{opsi_block}"
                f'<button type="button" class="btn-toggle" data-reveal="{rev_id}" '
                'data-label-closed="Lihat Kunci &amp; Pembahasan" data-label-open="Sembunyikan Pembahasan">'
                "Lihat Kunci &amp; Pembahasan</button>"
                f'<div class="reveal-box" id="{rev_id}">'
                f'<p><strong>Kunci Jawaban: {html.escape(kunci_display)}</strong></p>'
                f"{xray_html}"
                f"{render_block_md(bedah)}"
                "</div></div>"
            )
        body.append(f"<h3>Uji Pemahaman ({len(soal_cards)} Soal)</h3>" + "".join(soal_cards))

    return judul, "\n".join(body)


def render_three_zone_page(data: dict, meta: dict | None = None) -> tuple[str, str]:
    if _is_empty_module_data(data):
        return render_empty_module_page(data, meta)
    kode = str(data.get("kode_subbab") or (meta or {}).get("kode") or "")
    judul = str(data.get("judul_subbab") or kode)
    pola = str(data.get("pola") or (meta or {}).get("pola") or "T1A").upper()
    modifiers = set(str(m) for m in (data.get("modifiers") or (meta or {}).get("modifiers") or []))
    z1 = data.get("zona_1_peta_taktis") or {}
    frek = clean_freq_label(str(z1.get("frekuensi_utbk") or ""))
    stimulus_bersama = str(z1.get("stimulus_utama_bersama") or "").strip()

    # Header meta: maks. 2 elemen teks polos (kode ringkas + 1 penanda opsional)
    meta_items: list[str] = []
    if kode:
        meta_items.append(f'<span class="mod-code">{html.escape(kode.upper())}</span>')
    if "BILINGUAL_EN" in modifiers:
        meta_items.append("<span>EN/ID</span>")
    elif frek:
        meta_items.append(f"<span>{html.escape(frek)}</span>")
    meta_sep = '<span class="mod-meta-sep">&middot;</span>'
    meta_html = (
        f'<div class="mod-meta">{meta_sep.join(meta_items)}</div>'
        if meta_items
        else ""
    )

    body = [
        '<header class="mod-header">'
        f"{meta_html}"
        f"<h1>{html.escape(judul)}</h1>"
        + (f'<div class="mod-sub">{html.escape(str(data.get("bab")))}</div>' if data.get("bab") else "")
        + "</header>"
    ]

    # Pemantik Cepat
    hook = z1.get("exam_hook")
    if isinstance(hook, dict) and hook.get("pertanyaan_pemantik"):
        opsi_html = []
        ans_idx = hook.get("jawaban_benar_index")
        for i, op in enumerate(hook.get("opsi_cepat") or []):
            opsi_html.append(_format_option_html(str(op), "benar" if i == ans_idx else ""))
        penjelasan = str(hook.get("penjelasan_kilat") or "")
        body.append(
            '<section class="mod-section" id="pemantik">'
            '<span class="mod-kicker">Pemantik</span>'
            '<h2 class="mod-sec-title">Pemantik Cepat</h2>'
            f"{render_block_md(str(hook['pertanyaan_pemantik']))}"
            '<button type="button" class="btn-toggle" data-reveal="hook-reveal" '
            'data-label-closed="Lihat Jawaban Pemantik" data-label-open="Sembunyikan Jawaban">'
            "Lihat Jawaban Pemantik</button>"
            f'<div class="reveal-box" id="hook-reveal">{"".join(opsi_html)}{render_block_md(penjelasan)}</div>'
            "</section>"
        )

    # Visual Zona 1 didahulukan untuk pola VISUAL_BERAT / T2A / T2B
    z1_visual_html = (
        f'<section class="mod-section">{render_visual(z1["visual"])}</section>'
        if z1.get("visual")
        else ""
    )
    if z1_visual_html and (pola in {"T2A", "T2B"} or "VISUAL_BERAT" in modifiers):
        body.append(z1_visual_html)

    # Pengantar singkat + Konsep Inti adaptif 6 pola
    tabel = z1.get("tabel_garis_besar")
    intro_raw = str(z1.get("konsep_inti_markdown") or "").strip()
    has_tabel = isinstance(tabel, dict) and bool(tabel.get("baris"))
    intro_clean = "" if _is_intro_duplicate_of_table(intro_raw, tabel if has_tabel else None) else intro_raw

    if has_tabel:
        body.append(render_garis_besar_by_pola(tabel, pola, intro_md=intro_clean))
    elif intro_raw:
        body.append(
            '<section class="mod-section" id="konsep-inti">'
            '<span class="mod-kicker">Konsep Inti</span>'
            '<h2 class="mod-sec-title">Ringkasan Konsep</h2>'
            f'{render_block_md(intro_raw, trace_mode=(pola == "T2B"))}'
            "</section>"
        )

    # Laci referensi detail_materi_lengkap (selalu tertutup default saat TABEL_LACI / has_tabel)
    dml = z1.get("detail_materi_lengkap")
    if isinstance(dml, dict) and bool(dml.get("kelompok")):
        body.append(render_detail_materi_laci(dml, force_closed=True))

    if z1_visual_html and not (pola in {"T2A", "T2B"} or "VISUAL_BERAT" in modifiers):
        body.append(z1_visual_html)

    # Radar Jebakan
    jebakan = z1.get("radar_jebakan_utbk") or []
    if isinstance(jebakan, list) and jebakan:
        li = "".join(f"<li>{render_inline_md(str(j))}</li>" for j in jebakan)
        body.append(
            '<section class="mod-section">'
            '<span class="mod-kicker">Catatan Jebakan</span>'
            '<h2 class="mod-sec-title">Yang Sering Bikin Terkecoh</h2>'
            f'<ul class="trap-list">{li}</ul></section>'
        )

    # Wacana Utama Bersama (Zona 1)
    if stimulus_bersama:
        body.append(
            '<section class="mod-section">'
            '<span class="mod-kicker">Wacana</span>'
            '<h2 class="mod-sec-title">Wacana Utama</h2>'
            '<div class="passage-hint">Geser di dalam area ini untuk membaca. Di Variasi &amp; Soal juga tersedia tombol buka wacana.</div>'
            f'<div class="passage-standalone">{render_block_md(stimulus_bersama)}</div></section>'
        )

    # Zona 2 — Selalu 1 deret progresif V1..Vn (tanpa 'Umum', tanpa split multi-row!)
    variasi_list = data.get("zona_2_variasi_inti") or []
    if isinstance(variasi_list, list) and variasi_list:
        pills_html: list[str] = []
        panels_html: list[str] = []
        for idx, v in enumerate(variasi_list, start=1):
            if not isinstance(v, dict):
                continue
            no = v.get("nomor_variasi") or idx
            pid = f"var-{no}"
            active_cls = " active" if idx == 1 else ""
            pills_html.append(
                f'<button type="button" class="var-pill{active_cls}" data-target="{pid}">V{html.escape(str(no))}</button>'
            )

            nama = str(v.get("nama_variasi") or f"Variasi {no}")
            stimulus = str(v.get("stimulus_mini") or "")
            tebak = v.get("tebak_cepat") if isinstance(v.get("tebak_cepat"), dict) else {}
            tc_q = str(tebak.get("pertanyaan") or "").strip()
            opsi_tebak = tebak.get("opsi") if isinstance(tebak.get("opsi"), list) else []
            ans_idx = tebak.get("jawaban_benar_index")
            tc_pk = str(tebak.get("penjelasan_kilat") or "").strip()
            tc_group_id = f"tc-{pid}"

            tc_html = ""
            if opsi_tebak:
                opt_btns = [
                    _format_option_html(
                        str(op),
                        "tc-opt",
                        as_button=True,
                        attrs=f'data-group="{tc_group_id}" data-oi="{oi}"',
                    )
                    for oi, op in enumerate(opsi_tebak)
                ]
                q_html = f'<div class="tc-question">{render_inline_md(tc_q)}</div>' if tc_q else ""
                ans_attr = str(ans_idx) if isinstance(ans_idx, int) else "-1"
                tc_html = (
                    f'<div class="tc-box" id="{tc_group_id}" data-ans="{ans_attr}">'
                    '<span class="tc-tag">Tebak cepat</span>'
                    f"{q_html}{''.join(opt_btns)}</div>"
                )

            bedah = str(v.get("bedah_pola_markdown") or "")
            kunci = str(v.get("kunci_pembeda") or "")
            reveal_id = f"rev-{pid}"
            vis_html = render_visual(v.get("visual"))
            passage_btn = render_passage_drawer(stimulus_bersama) if (pola == "T4" and stimulus_bersama) else ""
            diff_html = render_diff_cards(v.get("kontras_salah_benar"))
            trace_html = render_trace_table(v.get("trace_table"))
            xray_html = render_xray_box(v.get("bukti_teks"))
            tc_explain_html = (
                f'<div class="tc-explain"><strong>Penjelasan cepat:</strong> {render_inline_md(tc_pk)}</div>'
                if tc_pk
                else ""
            )

            # Visual-First untuk T2A/T2B/VISUAL_BERAT
            if pola in {"T2A", "T2B"} or "VISUAL_BERAT" in modifiers:
                content_block = vis_html + render_block_md(stimulus, trace_mode=(pola == "T2B"))
            else:
                content_block = render_block_md(stimulus, trace_mode=(pola == "T2B")) + vis_html

            bedah_rendered = render_block_md(bedah, trace_mode=(pola == "T2B"))
            if pola == "T3":
                bedah_rendered = f'<div class="step-block">{bedah_rendered}</div>'

            tc_attr = f'data-tc="{tc_group_id}"' if tc_html else ""
            panels_html.append(
                f'<div class="var-panel{active_cls}" id="{pid}">'
                f"<h3>V{html.escape(str(no))}. {html.escape(nama)}</h3>"
                f"{passage_btn}"
                f"{content_block}"
                f"{tc_html}"
                f'<button type="button" class="btn-toggle" data-reveal="{reveal_id}" {tc_attr} '
                'data-label-closed="Lihat Jawaban &amp; Bedah Pola" data-label-open="Sembunyikan Pembahasan">'
                "Lihat Jawaban &amp; Bedah Pola</button>"
                f'<div class="reveal-box" id="{reveal_id}">'
                f"{tc_explain_html}{xray_html}{diff_html}{trace_html}{bedah_rendered}"
                + (f'<div class="kunci-note">{render_block_md(kunci)}</div>' if kunci else "")
                + "</div></div>"
            )

        body.append(
            '<section class="mod-section" id="variasi">'
            '<div class="mod-section-head">'
            '<div><span class="mod-kicker">Variasi</span>'
            '<h2 class="mod-sec-title">Variasi Soal</h2></div>'
            f'<span class="mod-count">{len(panels_html)} variasi</span>'
            "</div>"
            f'<div class="var-nav"><div class="var-pills">{"".join(pills_html)}</div></div>'
            f'{"".join(panels_html)}'
            "</section>"
        )

    # Ringkasan Kontras Cepat
    kontras = data.get("ringkasan_kontras_cepat_markdown")
    if kontras:
        body.append(
            '<section class="mod-section">'
            '<span class="mod-kicker">Ringkasan</span>'
            '<h2 class="mod-sec-title">Ringkasan Kontras Cepat</h2>'
            f"{render_block_md(str(kontras))}</section>"
        )

    # Zona 3 — Uji Pemahaman (6 format soal)
    soal_list = data.get("zona_3_uji_pemahaman") or []
    if isinstance(soal_list, list) and soal_list:
        badge_map = {
            "KUANTITAS_PQ": "P vs Q (A–D)",
            "KECUKUPAN_DATA": "Kecukupan Data",
            "PERNYATAAN_1234": "Pernyataan (1)–(4)",
            "ISIAN_SINGKAT": "Isian Singkat",
            "BENAR_SALAH_TABEL": "Benar / Salah",
            "PG_5": "PG 5 Opsi",
        }
        soal_cards = []
        for idx, s in enumerate(soal_list, start=1):
            if not isinstance(s, dict):
                continue
            no = s.get("nomor_soal") or idx
            pertanyaan = str(s.get("pertanyaan_markdown") or "")
            opsi = s.get("opsi_jawaban") if isinstance(s.get("opsi_jawaban"), list) else []
            tipe = normalize_tipe_soal(str(s.get("tipe_soal_utbk") or ""), len(opsi), pertanyaan)
            kunci = str(s.get("kunci_jawaban") or "").strip()
            kunci_display = kunci if tipe == "ISIAN_SINGKAT" else kunci.upper()
            bedah = DUP_KUNCI_RE.sub("", str(s.get("bedah_cepat_markdown") or "")).strip()
            rev_id = f"rev-soal-{no}"

            tipe_text = f'<span class="soal-meta-text">{html.escape(badge_map.get(tipe, tipe))}</span>'
            passage_btn = render_passage_drawer(stimulus_bersama) if (pola == "T4" and stimulus_bersama) else ""
            bs_html = _render_pernyataan_bs(s.get("pernyataan_bs")) if tipe == "BENAR_SALAH_TABEL" else ""
            has_bs_struct = bool(bs_html)
            q_html = _render_pq_or_markdown(pertanyaan, tipe if (tipe != "BENAR_SALAH_TABEL" or has_bs_struct) else "PG_5")

            if tipe == "ISIAN_SINGKAT":
                petunjuk = str(s.get("petunjuk_format_isian") or "Tulis jawaban angka/kata singkat sesuai soal.").strip()
                opsi_block = (
                    '<div class="short-answer-box">'
                    '<div class="short-answer-label">Jawaban isian singkat</div>'
                    f'<input type="text" class="short-answer-input" placeholder="{html.escape(petunjuk)}" '
                    f'aria-label="Jawaban isian singkat soal {html.escape(str(no))}" />'
                    "</div>"
                )
            else:
                opsi_block = "".join(_format_option_html(str(o)) for o in opsi)

            xray_html = render_xray_box(s.get("bukti_teks"))
            soal_cards.append(
                '<article class="soal-item">'
                f'<div class="soal-head"><h3>Soal {html.escape(str(no))}</h3>{tipe_text}</div>'
                f"{passage_btn}"
                f"{render_visual(s.get('visual'))}"
                f"{q_html}"
                f"{bs_html}"
                f"{opsi_block}"
                f'<button type="button" class="btn-toggle" data-reveal="{rev_id}" '
                'data-label-closed="Lihat Kunci &amp; Pembahasan" data-label-open="Sembunyikan Pembahasan">'
                "Lihat Kunci &amp; Pembahasan</button>"
                f'<div class="reveal-box" id="{rev_id}">'
                f'<p><strong>Kunci Jawaban: {html.escape(kunci_display)}</strong></p>'
                f"{xray_html}"
                f"{render_block_md(bedah)}"
                "</div></article>"
            )
        body.append(
            '<section class="mod-section" id="uji-pemahaman">'
            '<div class="mod-section-head">'
            '<div><span class="mod-kicker">Latihan</span>'
            '<h2 class="mod-sec-title">Uji Pemahaman</h2></div>'
            f'<span class="mod-count">{len(soal_cards)} soal</span>'
            "</div>"
            f'<div class="soal-list">{"".join(soal_cards)}</div>'
            "</section>"
        )

    return judul, "\n".join(body)


def render_markdown_page(md_text: str, source_rel: str) -> tuple[str, str]:
    title = source_rel
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            title = s[2:].strip()
            break
    return title, f'<article class="mod-header">{render_block_md(md_text)}</article>'


LEGACY_67DD332_CSS = """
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
  .footer {
    margin-top: 20px;
    text-align: center;
    font-size: 11px;
    color: #64748B;
  }
"""

LEGACY_67DD332_JS = """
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
  })();
</script>
"""


def wrap_html(
    title: str,
    body_html: str,
    source_rel: str,
    is_index: bool = False,
    use_legacy_module: bool = False,
) -> str:
    now_str = datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB")
    left = (
        '<span class="topbar-title">Materi UTBK</span>'
        if is_index
        else '<a href="index.html">&larr; Daftar</a>'
    )
    if is_index:
        container_cls = "container is-index"
        css_text = BASE_CSS
        js_text = INTERACTIVE_JS
        font_ctrl = (
            '<div class="font-ctrl" aria-label="Ukuran teks">'
            '<button type="button" id="font-dec" aria-label="Perkecil teks">A-</button>'
            '<button type="button" id="font-reset" aria-label="Reset ukuran teks">A</button>'
            '<button type="button" id="font-inc" aria-label="Perbesar teks">A+</button>'
            "</div>"
        )
    elif use_legacy_module:
        container_cls = "container"
        css_text = LEGACY_67DD332_CSS
        js_text = LEGACY_67DD332_JS
        font_ctrl = (
            '<div class="font-ctrl" aria-label="Ukuran teks">'
            '<button type="button" id="font-dec">A-</button>'
            '<span class="font-pct" id="font-pct">100%</span>'
            '<button type="button" id="font-reset">100%</button>'
            '<button type="button" id="font-inc">A+</button>'
            "</div>"
        )
    else:
        container_cls = "container is-module"
        css_text = BASE_CSS + MODULE_CSS
        js_text = INTERACTIVE_JS
        font_ctrl = (
            '<div class="font-ctrl" aria-label="Ukuran teks">'
            '<button type="button" id="font-dec" aria-label="Perkecil teks">A-</button>'
            '<button type="button" id="font-reset" aria-label="Reset ukuran teks">A</button>'
            '<button type="button" id="font-inc" aria-label="Perbesar teks">A+</button>'
            "</div>"
        )
    return f"""<!doctype html>
<html lang="id">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="robots" content="noindex, nofollow" />
  <title>{html.escape(title)} — Preview UTBK</title>
  <style>{css_text}</style>{KATEX_HEAD}
</head>
<body>
  <main class="{container_cls}">
    <div class="topbar">
      {left}
      {font_ctrl}
    </div>
    <div id="content-root">
      {body_html}
    </div>
    <div class="footer">{html.escape(source_rel)} &middot; {now_str}</div>
  </main>
  {js_text}
</body>
</html>
"""


PREVIEW_V3_DAAE53D_CSS = """
  :root {
    --font-scale: 1;
    --bg: #F8FAFC;
    --text: #1E293B;
    --text-strong: #0F172A;
    --text-body: #334155;
    --text-muted: #64748B;
    --text-soft: #94A3B8;
    --header-bg: rgba(248, 250, 252, 0.95);
    --header-border: rgba(226, 232, 240, 0.85);
    --surface: #FFFFFF;
    --surface-subtle: rgba(248, 250, 252, 0.9);
    --surface-alt: #F1F5F9;
    --surface-ctrl: #F1F5F9;
    --border: rgba(226, 232, 240, 0.95);
    --border-strong: #CBD5E1;
    --border-l-slate: #94A3B8;
    --kode-bg: #1E293B;
    --kode-fg: #FFFFFF;
    --accent-blue: #3B82F6;
    --blue-card-bg: #EFF6FF;
    --blue-card-border: rgba(59, 130, 246, 0.4);
    --blue-card-left: #2563EB;
    --blue-title: #172554;
    --table-head-bg: #F1F5F9;
    --table-head-fg: #0F172A;
    --table-row-hover: rgba(248, 250, 252, 0.85);
    --table-border: rgba(191, 219, 254, 0.85);
    --sym-bg: #EFF6FF;
    --sym-fg: #1D4ED8;
    --sym-border: rgba(191, 219, 254, 0.9);
    --code-bg: #F1F5F9;
    --code-fg: #1D4ED8;
    --wrong-bg: rgba(255, 251, 235, 0.92);
    --wrong-border: rgba(253, 230, 138, 0.9);
    --wrong-fg: #451A03;
    --wrong-label: #BE123C;
    --amber-card-bg: #FFFBEB;
    --amber-card-border: rgba(245, 158, 11, 0.45);
    --amber-card-left: #F59E0B;
    --amber-title: #451A03;
    --amber-badge-bg: #FCD34D;
    --amber-badge-fg: #451A03;
    --divider-pill-bg: #F8FAFC;
    --divider-pill-fg: #475569;
    --divider-line: #E2E8F0;
    --nav-box-bg: rgba(241, 245, 249, 0.9);
    --nav-lbl-sky: #075985;
    --nav-lbl-rose: #BE123C;
    --pill-bg: #FFFFFF;
    --pill-fg: #334155;
    --pill-border: #E2E8F0;
    --pill-rose-border: rgba(254, 205, 211, 0.9);
    --pill-rose-fg: #9F1239;
    --badge-sky-bg: #E0F2FE;
    --badge-sky-fg: #0C4A6E;
    --badge-sky-border: rgba(125, 211, 252, 0.8);
    --badge-blue-bg: #DBEAFE;
    --badge-blue-fg: #1E3A8A;
    --badge-blue-border: #BFDBFE;
    --badge-rose-bg: #FFE4E6;
    --badge-rose-fg: #881337;
    --badge-rose-border: rgba(253, 164, 175, 0.8);
    --badge-amber-bg: #FFFBEB;
    --badge-amber-fg: #78350F;
    --badge-amber-border: #FDE68A;
    --ok-bg: #ECFDF5;
    --ok-bg-soft: rgba(236, 253, 245, 0.72);
    --ok-border: #10B981;
    --ok-border-soft: rgba(52, 211, 153, 0.8);
    --ok-fg: #064E3B;
    --ok-pill-bg: #D1FAE5;
    --ok-pill-fg: #065F46;
    --warn-bg: #FFFBEB;
    --warn-border: #F59E0B;
    --warn-fg: #451A03;
    --warn-pill-bg: #FEF3C7;
    --warn-pill-fg: #92400E;
    --err-bg: #FFF1F2;
    --err-border: #FB7185;
    --err-fg: #881337;
    --indigo-bg: rgba(238, 242, 255, 0.82);
    --indigo-border: rgba(199, 210, 254, 0.9);
    --indigo-left: #4F46E5;
    --indigo-title: #1E1B4B;
    --indigo-icon: #4F46E5;
    --opt-badge-bg: #F1F5F9;
    --opt-badge-fg: #334155;
    --next-btn-bg: #1E293B;
    --next-btn-fg: #FFFFFF;
    --card-foot-bg: rgba(248, 250, 252, 0.92);
    --hl-bg: #FEF08A;
    --hl-fg: #1E293B;
    --shadow-2xs: 0 1px 2px rgba(15, 23, 42, 0.04);
    --shadow-xs: 0 1px 3px rgba(15, 23, 42, 0.06), 0 1px 2px rgba(15, 23, 42, 0.04);
  }
  html.dark {
    --bg: #070913;
    --text: #F8FAFC;
    --text-strong: #FFFFFF;
    --text-body: #CBD5E1;
    --text-muted: #94A3B8;
    --text-soft: #64748B;
    --header-bg: rgba(12, 18, 36, 0.95);
    --header-border: rgba(30, 41, 59, 0.85);
    --surface: #0F172A;
    --surface-subtle: #141E36;
    --surface-alt: #1E293B;
    --surface-ctrl: #1E293B;
    --border: #1E293B;
    --border-strong: #334155;
    --border-l-slate: rgba(71, 85, 105, 0.75);
    --kode-bg: #334155;
    --kode-fg: #FFFFFF;
    --blue-card-bg: rgba(23, 37, 84, 0.25);
    --blue-card-border: rgba(30, 58, 138, 0.55);
    --blue-card-left: rgba(30, 64, 175, 0.8);
    --blue-title: #DBEAFE;
    --table-head-bg: #1E293B;
    --table-head-fg: #F1F5F9;
    --table-row-hover: rgba(30, 41, 59, 0.42);
    --table-border: rgba(51, 65, 85, 0.8);
    --sym-bg: rgba(23, 37, 84, 0.75);
    --sym-fg: #93C5FD;
    --sym-border: rgba(30, 64, 175, 0.75);
    --code-bg: #1E293B;
    --code-fg: #93C5FD;
    --wrong-bg: rgba(69, 26, 3, 0.36);
    --wrong-border: rgba(120, 53, 15, 0.62);
    --wrong-fg: #FEF3C7;
    --wrong-label: #FDA4AF;
    --amber-card-bg: rgba(69, 26, 3, 0.22);
    --amber-card-border: rgba(120, 53, 15, 0.48);
    --amber-card-left: rgba(180, 83, 9, 0.68);
    --amber-title: #FEF3C7;
    --amber-badge-bg: rgba(120, 53, 15, 0.82);
    --amber-badge-fg: #FEF3C7;
    --divider-pill-bg: #0D1426;
    --divider-pill-fg: #CBD5E1;
    --divider-line: #1E293B;
    --nav-box-bg: #0B1222;
    --nav-lbl-sky: #7DD3FC;
    --nav-lbl-rose: #FDA4AF;
    --pill-bg: rgba(30, 41, 59, 0.75);
    --pill-fg: #CBD5E1;
    --pill-border: #334155;
    --pill-rose-border: rgba(136, 19, 55, 0.65);
    --pill-rose-fg: #FECDD3;
    --badge-sky-bg: rgba(12, 74, 110, 0.52);
    --badge-sky-fg: #BAE6FD;
    --badge-sky-border: rgba(7, 89, 133, 0.58);
    --badge-blue-bg: #172554;
    --badge-blue-fg: #BFDBFE;
    --badge-blue-border: rgba(30, 58, 138, 0.65);
    --badge-rose-bg: rgba(76, 5, 25, 0.6);
    --badge-rose-fg: #FECDD3;
    --badge-rose-border: #9F1239;
    --badge-amber-bg: rgba(69, 26, 3, 0.55);
    --badge-amber-fg: #FDE68A;
    --badge-amber-border: #92400E;
    --ok-bg: rgba(2, 44, 34, 0.72);
    --ok-bg-soft: rgba(2, 44, 34, 0.38);
    --ok-border: #10B981;
    --ok-border-soft: rgba(16, 185, 129, 0.72);
    --ok-fg: #D1FAE5;
    --ok-pill-bg: rgba(2, 44, 34, 0.85);
    --ok-pill-fg: #A7F3D0;
    --warn-bg: rgba(69, 26, 3, 0.65);
    --warn-border: #F59E0B;
    --warn-fg: #FEF3C7;
    --warn-pill-bg: rgba(69, 26, 3, 0.85);
    --warn-pill-fg: #FDE68A;
    --err-bg: rgba(76, 5, 25, 0.68);
    --err-border: #F43F5E;
    --err-fg: #FFE4E6;
    --indigo-bg: rgba(30, 27, 75, 0.28);
    --indigo-border: rgba(49, 46, 129, 0.55);
    --indigo-left: #6366F1;
    --indigo-title: #E0E7FF;
    --indigo-icon: #818CF8;
    --opt-badge-bg: #334155;
    --opt-badge-fg: #CBD5E1;
    --next-btn-bg: #334155;
    --next-btn-fg: #FFFFFF;
    --card-foot-bg: #0B1222;
    --hl-bg: rgba(250, 204, 21, 0.28);
    --hl-fg: #FEF08A;
    --shadow-2xs: 0 1px 2px rgba(0, 0, 0, 0.22);
    --shadow-xs: 0 1px 3px rgba(0, 0, 0, 0.3);
  }
  *, *::before, *::after { box-sizing: border-box; }
  html { -webkit-text-size-adjust: 100%; }
  body {
    margin: 0;
    padding: 0 0 56px;
    background: var(--bg);
    color: var(--text);
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
    line-height: 1.6;
    transition: background-color 0.2s ease, color 0.2s ease;
    overflow-x: hidden;
  }
  /* Sticky Header matching AcaPeak daae53d PreviewV3Page.tsx */
  .v3-header {
    position: sticky;
    top: 0;
    z-index: 50;
    width: 100%;
    background: var(--header-bg);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border-bottom: 1px solid var(--header-border);
    box-shadow: var(--shadow-2xs);
  }
  .v3-header-inner {
    max-width: 760px;
    margin: 0 auto;
    padding: 10px 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }
  .v3-header-left, .v3-header-right {
    display: flex;
    align-items: center;
    gap: 6px;
    min-width: 0;
  }
  .v3-header-right { flex-shrink: 0; }
  .v3-back-btn {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 5px;
    border-radius: 8px;
    color: var(--text-body);
    text-decoration: none;
    font-size: 12px;
    font-weight: 600;
    flex-shrink: 0;
    transition: background-color 0.15s ease, color 0.15s ease;
  }
  .v3-back-btn:hover { background: var(--surface-alt); color: var(--text-strong); }
  .v3-back-label { display: none; }
  .v3-kode-pill {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 0.04em;
    padding: 4px 7px;
    border-radius: 6px;
    background: var(--kode-bg);
    color: var(--kode-fg);
    text-transform: uppercase;
    white-space: nowrap;
    flex-shrink: 0;
  }
  .v3-header-title {
    display: none;
    font-size: 13px;
    font-weight: 600;
    color: var(--text-body);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    max-width: 210px;
  }
  .v3-progress-wrap {
    display: flex;
    align-items: center;
    gap: 6px;
  }
  .v3-progress-pct {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11px;
    font-weight: 700;
    color: var(--text-body);
    min-width: 28px;
    text-align: right;
    font-variant-numeric: tabular-nums;
  }
  .v3-progress-track {
    display: none;
    width: 64px;
    height: 8px;
    border-radius: 999px;
    overflow: hidden;
    background: var(--border-strong);
  }
  .v3-progress-fill {
    height: 100%;
    background: var(--accent-blue);
    border-radius: 999px;
    transition: width 0.45s ease-out;
  }
  .v3-font-ctrl {
    display: inline-flex;
    align-items: center;
    padding: 2px;
    border-radius: 11px;
    background: var(--surface-ctrl);
    border: 1px solid var(--border-strong);
    box-shadow: var(--shadow-2xs);
  }
  .v3-font-ctrl button {
    border: none;
    background: transparent;
    color: var(--text-body);
    font-size: 11px;
    font-weight: 800;
    padding: 4px 5px;
    border-radius: 8px;
    cursor: pointer;
    line-height: 1;
    transition: background-color 0.15s ease, opacity 0.15s ease;
  }
  .v3-font-ctrl button:hover:not(:disabled) { background: rgba(148, 163, 184, 0.2); }
  .v3-font-ctrl button:disabled { opacity: 0.3; cursor: not-allowed; }
  .v3-font-ctrl #v3-font-reset {
    color: #3B82F6;
    font-weight: 700;
    font-size: 10.5px;
    font-variant-numeric: tabular-nums;
  }
  html.dark .v3-font-ctrl #v3-font-reset { color: #60A5FA; }
  .v3-theme-btn {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    padding: 6px;
    border-radius: 11px;
    background: var(--surface-ctrl);
    border: 1px solid var(--border-strong);
    color: var(--text-body);
    cursor: pointer;
    transition: background-color 0.15s ease;
  }
  .v3-theme-btn:hover { background: var(--surface-alt); }
  .v3-icon-sun { display: none; }
  .v3-icon-moon { display: block; }
  html.dark .v3-icon-sun { display: block; }
  html.dark .v3-icon-moon { display: none; }

  /* Main article container */
  .v3-main { padding: 24px 0 0; width: 100%; }
  .v3-article {
    width: 100%;
    max-width: 760px;
    margin: 0 auto;
    padding: 0 12px 56px;
    font-size: calc(15.5px * var(--font-scale));
    transition: font-size 0.15s ease;
  }
  .v3-zone { display: flex; flex-direction: column; gap: 20px; }
  .v3-title-block { display: flex; flex-direction: column; gap: 10px; padding: 0 2px; }
  .v3-breadcrumb {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 5px;
    font-size: calc(12px * var(--font-scale));
    font-weight: 500;
    color: var(--text-muted);
  }
  .v3-breadcrumb strong { color: var(--text-body); font-weight: 600; }
  .v3-h1 {
    margin: 0;
    font-size: calc(20px * var(--font-scale));
    font-weight: 800;
    line-height: 1.25;
    letter-spacing: -0.02em;
    color: var(--text-strong);
  }
  .v3-freq-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding-top: 2px; }
  .v3-freq-pill {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: calc(12px * var(--font-scale));
    font-weight: 500;
    padding: 4px 12px;
    border-radius: 999px;
    background: var(--surface);
    border: 1px solid var(--border-strong);
    color: var(--text-body);
    box-shadow: var(--shadow-2xs);
  }
  .v3-freq-pill strong { font-weight: 700; color: var(--text-strong); }

  /* Generic markdown typography */
  .v3-md p {
    margin: 0 0 12px;
    line-height: 1.78;
    color: var(--text-body);
    overflow-wrap: anywhere;
    word-break: break-word;
  }
  html.dark .v3-md p { color: #E2E8F0; }
  .v3-md p:last-child { margin-bottom: 0; }
  .v3-md strong { font-weight: 700; color: var(--text-strong); }
  .v3-md em { font-style: italic; }
  .v3-md code {
    background: var(--code-bg);
    color: var(--code-fg);
    padding: 1px 6px;
    border-radius: 5px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.89em;
    overflow-wrap: anywhere;
  }
  .v3-md ul, .v3-md ol {
    margin: 8px 0 10px;
    padding-left: 20px;
    color: var(--text-body);
    line-height: 1.75;
  }
  html.dark .v3-md ul, html.dark .v3-md ol { color: #E2E8F0; }
  .v3-md li { margin: 6px 0; overflow-wrap: anywhere; }
  .v3-md li > ul { margin: 6px 0 4px; padding-left: 18px; }
  .v3-md > ol > li { margin-bottom: 14px; }
  .v3-md > ol > li:last-child { margin-bottom: 0; }
  .v3-md blockquote {
    margin: 8px 0 12px;
    padding: 12px 14px;
    border-radius: 12px;
    border: 1px solid var(--border);
    border-left: 4px solid var(--border-l-slate);
    background: var(--surface-subtle);
    color: var(--text-strong);
    font-size: calc(15px * var(--font-scale));
    line-height: 1.72;
  }
  .v3-inline code {
    background: var(--code-bg);
    color: var(--code-fg);
    padding: 1px 5px;
    border-radius: 4px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 0.89em;
  }
  .v3-inline strong { font-weight: 700; color: inherit; }

  /* Cards */
  .v3-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 14px;
    box-shadow: var(--shadow-xs);
    max-width: 100%;
    overflow-x: clip;
  }
  .v3-card-stack { display: flex; flex-direction: column; gap: 14px; }
  .v3-hook-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .v3-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: calc(11.5px * var(--font-scale));
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--text-body);
  }
  .v3-eyebrow-muted {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: calc(11.5px * var(--font-scale));
    font-weight: 500;
    color: var(--text-soft);
  }
  .v3-dot {
    width: 8px;
    height: 8px;
    border-radius: 999px;
    background: var(--accent-blue);
    flex-shrink: 0;
  }
  .v3-dot-pulse { animation: v3pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite; }
  .v3-dot-sky { background: #0EA5E9; }
  .v3-dot-rose { background: #F43F5E; }
  @keyframes v3pulse { 0%, 100% { opacity: 1; } 50% { opacity: 0.45; } }
  .v3-stim-box {
    border-radius: 14px;
    border: 1px solid var(--border);
    border-left: 4px solid var(--border-l-slate);
    background: var(--surface-subtle);
    padding: 14px;
    font-size: calc(15px * var(--font-scale));
  }
  .v3-hook-grid {
    display: grid;
    grid-template-columns: 1fr;
    gap: 10px;
    padding-top: 2px;
  }
  .v3-opt-btn {
    width: 100%;
    padding: 11px 14px;
    border-radius: 12px;
    border: 2px solid var(--border-strong);
    background: var(--surface);
    color: var(--text);
    font-family: inherit;
    font-size: calc(14px * var(--font-scale));
    font-weight: 600;
    line-height: 1.45;
    text-align: left;
    cursor: pointer;
    transition: border-color 0.15s ease, background-color 0.15s ease, color 0.15s ease;
  }
  .v3-opt-btn:hover { border-color: var(--border-l-slate); }
  html.dark .v3-opt-btn:not(.is-correct):not(.is-correct-soft):not(.is-warn):not(.is-wrong) {
    background: #1E293B;
    color: #E2E8F0;
    border-color: #334155;
  }
  .v3-opt-btn.is-correct {
    border-color: var(--ok-border);
    background: var(--ok-bg);
    color: var(--ok-fg);
    box-shadow: var(--shadow-2xs);
  }
  .v3-opt-btn.is-correct-soft {
    border-color: var(--ok-border-soft);
    background: var(--ok-bg-soft);
    color: var(--ok-fg);
  }
  .v3-opt-btn.is-warn {
    border-color: var(--warn-border);
    background: var(--warn-bg);
    color: var(--warn-fg);
    box-shadow: var(--shadow-2xs);
  }
  .v3-opt-btn.is-wrong {
    border-color: var(--err-border);
    background: var(--err-bg);
    color: var(--err-fg);
    box-shadow: var(--shadow-2xs);
  }
  .v3-feedback-box {
    display: none;
    border-radius: 12px;
    border-left: 4px solid var(--ok-border);
    padding: 14px;
    font-size: calc(14.5px * var(--font-scale));
    line-height: 1.7;
  }
  .v3-feedback-box.open { display: block; }
  .v3-feedback-box.is-ok {
    background: var(--ok-bg);
    border-left-color: var(--ok-border);
    color: var(--ok-fg);
  }
  .v3-feedback-box.is-warn {
    background: var(--warn-bg);
    border-left-color: var(--warn-border);
    color: var(--warn-fg);
  }
  .v3-feedback-title {
    display: flex;
    align-items: center;
    gap: 6px;
    font-weight: 700;
    margin-bottom: 6px;
  }
  .v3-feedback-box .v3-md p { color: inherit; }

  /* Dividers */
  .v3-divider {
    position: relative;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 26px 0;
    user-select: none;
  }
  .v3-divider-line {
    width: 100%;
    border-top: 1px dashed var(--border-strong);
  }
  .v3-divider-line.solid { border-top: 1px solid var(--divider-line); }
  .v3-divider-pill {
    position: absolute;
    padding: 4px 14px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 800;
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--text);
    box-shadow: var(--shadow-2xs);
    white-space: nowrap;
  }
  .v3-divider-pill.zone {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    background: var(--divider-pill-bg);
    color: var(--divider-pill-fg);
    border-color: var(--divider-line);
  }

  /* Blue Gambaran Garis Besar card + daae53d table */
  .v3-blue-card {
    background: var(--blue-card-bg);
    border: 1px solid var(--blue-card-border);
    border-left: 4px solid var(--blue-card-left);
    border-radius: 16px;
    padding: 14px;
    box-shadow: var(--shadow-xs);
    display: flex;
    flex-direction: column;
    gap: 14px;
    max-width: 100%;
    overflow-x: clip;
  }
  .v3-card-head { display: flex; align-items: center; gap: 8px; }
  .v3-card-head h2 {
    margin: 0;
    font-size: calc(17px * var(--font-scale));
    font-weight: 800;
    color: var(--blue-title);
    line-height: 1.3;
  }
  .v3-table-wrap {
    width: 100%;
    overflow-x: auto;
    -webkit-overflow-scrolling: touch;
    border-radius: 12px;
    border: 1px solid var(--table-border);
    background: var(--surface);
    box-shadow: var(--shadow-2xs);
  }
  .v3-table {
    width: 100%;
    min-width: 560px;
    border-collapse: collapse;
    text-align: left;
    font-size: calc(14px * var(--font-scale));
    line-height: 1.6;
  }
  .v3-table thead {
    background: var(--table-head-bg);
    border-bottom: 1px solid var(--border-strong);
    color: var(--table-head-fg);
  }
  .v3-table th {
    padding: 10px 12px;
    font-weight: 700;
    font-size: calc(13.5px * var(--font-scale));
    vertical-align: top;
  }
  .v3-table tbody tr {
    border-bottom: 1px solid var(--border);
    transition: background-color 0.15s ease;
  }
  .v3-table tbody tr:last-child { border-bottom: none; }
  .v3-table tbody tr:hover { background: var(--table-row-hover); }
  .v3-table td {
    padding: 12px;
    vertical-align: top;
    color: var(--text-body);
  }
  .v3-cell-stack { display: flex; flex-direction: column; gap: 6px; }
  .v3-pola-inline {
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 6px;
    line-height: 1.35;
  }
  .v3-pola-name {
    font-weight: 800;
    color: var(--text-strong);
    font-size: calc(14px * var(--font-scale));
  }
  .v3-pola-sym {
    display: inline-block;
    background: var(--sym-bg);
    color: var(--sym-fg);
    border: 1px solid var(--sym-border);
    padding: 1px 6px;
    border-radius: 5px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
  }
  .v3-pola-ex {
    font-size: calc(13.5px * var(--font-scale));
    color: var(--text-body);
    line-height: 1.55;
  }
  .v3-err-rule {
    font-size: calc(13.5px * var(--font-scale));
    font-weight: 600;
    color: var(--text-strong);
    line-height: 1.55;
  }
  .v3-wrong-box {
    border-radius: 8px;
    background: var(--wrong-bg);
    border: 1px solid var(--wrong-border);
    padding: 6px 10px;
    font-size: calc(13px * var(--font-scale));
    color: var(--wrong-fg);
    line-height: 1.52;
  }
  .v3-wrong-label {
    font-weight: 700;
    color: var(--wrong-label);
    margin-right: 4px;
  }
  .v3-table.cols-2 {
    min-width: 0;
    width: 100%;
    table-layout: fixed;
  }
  .v3-table.cols-2 th,
  .v3-table.cols-2 td {
    padding: 11px 10px;
    overflow-wrap: anywhere;
  }
  .v3-table.cols-2 tbody tr {
    border-bottom: 1.5px solid var(--border-strong);
  }
  .v3-col1-3row {
    display: flex;
    flex-direction: column;
    gap: 0;
  }
  .v3-col1-r1 {
    font-weight: 800;
    font-size: calc(14.5px * var(--font-scale));
    color: var(--blue-title);
    line-height: 1.35;
    padding-bottom: 6px;
  }
  .v3-col1-r2 {
    padding: 6px 0;
    border-top: 1px dashed var(--border-strong);
    display: flex;
    flex-direction: column;
    gap: 4px;
  }
  .v3-col1-r3 {
    padding-top: 6px;
    border-top: 1px dashed var(--border-strong);
    display: flex;
    flex-direction: column;
    gap: 3px;
  }
  .v3-mini-lbl {
    font-size: 10.5px;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--text-muted);
    line-height: 1.2;
  }
  .v3-pola-sym-wrap {
    white-space: normal;
    overflow-wrap: anywhere;
    line-height: 1.5;
    padding: 3px 7px;
    font-size: calc(12.5px * var(--font-scale));
  }
  .v3-col2-func {
    font-size: calc(14px * var(--font-scale));
    line-height: 1.62;
    color: var(--text-strong);
  }
  .v3-table.cols-4 {
    min-width: 780px;
  }
  .v3-syarat-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 7px;
  }
  .v3-syarat-list li {
    display: flex;
    align-items: flex-start;
    gap: 6px;
    font-size: calc(13.5px * var(--font-scale));
    line-height: 1.52;
    color: var(--text-body);
  }
  .v3-syarat-check {
    color: var(--ok-border);
    font-weight: 800;
    flex-shrink: 0;
    margin-top: 1px;
  }
  .v3-jebakan-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .v3-jebakan-item {
    display: flex;
    flex-direction: column;
    gap: 5px;
    padding-bottom: 9px;
    border-bottom: 1px dashed var(--border);
  }
  .v3-jebakan-item:last-child {
    padding-bottom: 0;
    border-bottom: none;
  }
  .v3-jebakan-poin {
    display: flex;
    align-items: flex-start;
    gap: 6px;
    font-size: calc(13.5px * var(--font-scale));
    font-weight: 600;
    color: var(--text-strong);
    line-height: 1.5;
  }
  .v3-jebakan-num {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11px;
    font-weight: 800;
    color: var(--wrong-label);
    background: var(--wrong-bg);
    border: 1px solid var(--wrong-border);
    border-radius: 5px;
    padding: 0 5px;
    line-height: 1.55;
    flex-shrink: 0;
    margin-top: 1px;
  }
  .v3-jebakan-ex {
    border-radius: 8px;
    background: var(--wrong-bg);
    border: 1px solid var(--wrong-border);
    border-left: 3px solid var(--wrong-label);
    padding: 6px 9px;
    font-size: calc(12.8px * var(--font-scale));
    color: var(--wrong-fg);
    line-height: 1.55;
  }
  .v3-hl {
    background: var(--hl-bg);
    color: var(--hl-fg);
    padding: 1px 4px;
    border-radius: 4px;
    font-weight: 700;
    box-decoration-break: clone;
    -webkit-box-decoration-break: clone;
  }
  .v3-table-note {
    border-radius: 12px;
    border: 1px solid var(--table-border);
    background: var(--surface);
    padding: 10px 14px;
    font-size: calc(13.5px * var(--font-scale));
  }

  /* Amber Radar Jebakan UTBK card */
  .v3-amber-card {
    background: var(--amber-card-bg);
    border: 1px solid var(--amber-card-border);
    border-left: 4px solid var(--amber-card-left);
    border-radius: 16px;
    padding: 14px;
    box-shadow: var(--shadow-xs);
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .v3-amber-card h2 {
    margin: 0;
    font-size: calc(17px * var(--font-scale));
    font-weight: 800;
    color: var(--amber-title);
  }
  .v3-trap-list {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 12px;
    font-size: calc(15px * var(--font-scale));
  }
  .v3-trap-list li {
    display: flex;
    align-items: flex-start;
    gap: 10px;
  }
  .v3-trap-num {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11.5px;
    font-weight: 900;
    padding: 2px 8px;
    border-radius: 5px;
    background: var(--amber-badge-bg);
    color: var(--amber-badge-fg);
    margin-top: 3px;
    flex-shrink: 0;
    box-shadow: var(--shadow-2xs);
  }
  .v3-trap-text {
    flex: 1;
    min-width: 0;
    line-height: 1.75;
    color: var(--text-strong);
  }

  /* Zona 2 Variasi */
  .v3-z2-head {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 0 2px;
  }
  .v3-z2-head h2 {
    margin: 0;
    font-size: calc(17px * var(--font-scale));
    font-weight: 800;
    color: var(--text-strong);
  }
  .v3-count-pill {
    align-self: flex-start;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 12px;
    font-weight: 600;
    padding: 4px 12px;
    border-radius: 999px;
    background: var(--surface-alt);
    border: 1px solid var(--border-strong);
    color: var(--text-body);
  }
  .v3-var-nav {
    border-radius: 16px;
    border: 1px solid var(--border);
    background: var(--nav-box-bg);
    padding: 8px;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }
  .v3-var-nav-row {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  .v3-var-nav-row + .v3-var-nav-row {
    padding-top: 8px;
    border-top: 1px solid var(--border);
  }
  .v3-var-row-lbl {
    width: 54px;
    flex-shrink: 0;
    line-height: 1.15;
    user-select: none;
    font-size: 10.5px;
    color: var(--nav-lbl-sky);
  }
  .v3-var-row-lbl.is-rose { color: var(--nav-lbl-rose); }
  .v3-var-row-lbl strong { display: block; font-weight: 800; text-transform: uppercase; letter-spacing: -0.02em; }
  .v3-var-row-lbl span { font-weight: 600; opacity: 0.85; }
  .v3-var-grid {
    display: grid;
    grid-template-columns: repeat(5, minmax(0, 1fr));
    gap: 5px;
    flex: 1;
    min-width: 0;
  }
  .v3-var-grid.single {
    grid-template-columns: repeat(auto-fit, minmax(36px, 1fr));
    gap: 4px;
  }
  .v3-tab-btn {
    height: 34px;
    padding: 0 2px;
    border-radius: 9px;
    border: 1px solid var(--pill-border);
    background: var(--pill-bg);
    color: var(--pill-fg);
    font-family: inherit;
    font-size: 11.5px;
    font-weight: 700;
    cursor: pointer;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
    white-space: nowrap;
    transition: border-color 0.15s ease, background-color 0.15s ease, color 0.15s ease;
  }
  .v3-tab-btn:hover { border-color: #38BDF8; }
  .v3-tab-btn.active {
    background: #0284C7;
    border-color: #0284C7;
    color: #FFFFFF;
    font-weight: 800;
    box-shadow: var(--shadow-xs);
  }
  .v3-tab-btn.is-tricky {
    border-color: var(--pill-rose-border);
    color: var(--pill-rose-fg);
  }
  .v3-tab-btn.is-tricky:hover { border-color: #FB7185; }
  .v3-tab-btn.is-tricky.active {
    background: #E11D48;
    border-color: #E11D48;
    color: #FFFFFF;
  }
  .v3-tab-dot {
    display: none;
    width: 6px;
    height: 6px;
    border-radius: 999px;
    background: #10B981;
    flex-shrink: 0;
  }
  .v3-tab-btn.is-read .v3-tab-dot { display: inline-block; }
  .v3-tab-btn.active .v3-tab-dot { background: #FFFFFF; }

  .v3-var-card {
    border-radius: 16px;
    border: 1px solid var(--border);
    border-top: 2px solid rgba(14, 165, 233, 0.85);
    background: var(--surface);
    box-shadow: var(--shadow-xs);
    overflow: hidden;
  }
  .v3-var-card.is-tricky { border-top-color: #F43F5E; }
  .v3-var-panel {
    display: none;
    padding: 14px;
    flex-direction: column;
    gap: 18px;
  }
  .v3-var-panel.active { display: flex; }
  .v3-var-panel-head {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding-bottom: 14px;
    border-bottom: 1px solid var(--border);
  }
  .v3-badge-row { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }
  .v3-tag {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11.5px;
    font-weight: 800;
    padding: 3px 10px;
    border-radius: 6px;
    border: 1px solid var(--badge-sky-border);
    background: var(--badge-sky-bg);
    color: var(--badge-sky-fg);
  }
  .v3-tag.blue {
    font-size: 11px;
    font-weight: 700;
    background: var(--badge-blue-bg);
    color: var(--badge-blue-fg);
    border-color: var(--badge-blue-border);
  }
  .v3-tag.rose {
    background: var(--badge-rose-bg);
    color: var(--badge-rose-fg);
    border-color: var(--badge-rose-border);
  }
  .v3-tag.amber {
    font-size: 11px;
    font-weight: 700;
    background: var(--badge-amber-bg);
    color: var(--badge-amber-fg);
    border-color: var(--badge-amber-border);
  }
  .v3-tag.slate {
    background: var(--surface-alt);
    color: var(--text-strong);
    border-color: var(--border-strong);
  }
  .v3-var-title {
    margin: 0;
    font-size: calc(17px * var(--font-scale));
    font-weight: 800;
    color: var(--text-strong);
    line-height: 1.35;
  }
  .v3-quote {
    margin: 0;
    padding: 14px;
    border-radius: 12px;
    border: 1px solid var(--border);
    border-left: 4px solid var(--border-l-slate);
    background: var(--surface-subtle);
    font-size: calc(15px * var(--font-scale));
  }
  .v3-tc-wrap { display: flex; flex-direction: column; gap: 10px; }
  .v3-tc-head { display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap; }
  .v3-status-pill {
    display: none;
    align-items: center;
    gap: 5px;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11.5px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 999px;
  }
  .v3-status-pill.show { display: inline-flex; }
  .v3-status-pill.ok {
    background: var(--ok-pill-bg);
    color: var(--ok-pill-fg);
    border: 1px solid rgba(16, 185, 129, 0.5);
  }
  .v3-status-pill.bad {
    background: var(--warn-pill-bg);
    color: var(--warn-pill-fg);
    border: 1px solid rgba(245, 158, 11, 0.5);
  }
  .v3-tc-list { display: flex; flex-direction: column; gap: 8px; }
  .v3-reveal-link {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: transparent;
    border: none;
    padding: 4px 0;
    color: var(--text-muted);
    font-family: inherit;
    font-size: 12px;
    font-weight: 600;
    text-decoration: underline;
    text-underline-offset: 4px;
    cursor: pointer;
    align-self: center;
  }
  .v3-reveal-link:hover { color: var(--text-strong); }
  .v3-reveal-link.hidden { display: none; }
  .v3-var-explain {
    display: none;
    flex-direction: column;
    gap: 16px;
  }
  .v3-var-explain.open { display: flex; }
  .v3-bedah-block {
    padding-top: 14px;
    border-top: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .v3-bedah-h4 {
    margin: 0;
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11.5px;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--text-muted);
  }
  .v3-kunci-card {
    border-radius: 12px;
    background: var(--ok-bg-soft);
    border: 1px solid rgba(16, 185, 129, 0.45);
    border-left: 4px solid var(--ok-border);
    padding: 14px;
    color: var(--ok-fg);
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .v3-kunci-card .v3-md p { color: inherit; }
  .v3-kunci-head {
    display: flex;
    align-items: center;
    gap: 6px;
    font-weight: 700;
    color: var(--ok-fg);
  }
  .v3-var-footer {
    border-top: 1px solid var(--border);
    background: var(--card-foot-bg);
    padding: 12px 10px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 6px;
  }
  .v3-nav-btn {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 7px 10px;
    border-radius: 11px;
    font-family: inherit;
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
    cursor: pointer;
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--text-body);
    transition: opacity 0.15s ease, background-color 0.15s ease;
  }
  html.dark .v3-nav-btn:not(.primary) { background: #1E293B; color: #E2E8F0; border-color: #334155; }
  .v3-nav-btn.primary {
    background: var(--next-btn-bg);
    color: var(--next-btn-fg);
    border-color: transparent;
  }
  .v3-nav-btn:disabled { opacity: 0.38; cursor: not-allowed; }
  .v3-var-counter {
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 11.5px;
    font-weight: 700;
    color: var(--text-muted);
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
    flex-shrink: 0;
  }

  /* Indigo Ringkasan Kontras Cepat card */
  .v3-indigo-card {
    border-radius: 16px;
    border: 1px solid var(--indigo-border);
    border-left: 4px solid var(--indigo-left);
    background: var(--indigo-bg);
    padding: 14px;
    box-shadow: var(--shadow-xs);
    display: flex;
    flex-direction: column;
    gap: 12px;
    overflow-x: clip;
  }
  .v3-indigo-head { display: flex; align-items: center; gap: 8px; }
  .v3-indigo-head h3 {
    margin: 0;
    font-size: calc(16px * var(--font-scale));
    font-weight: 800;
    color: var(--indigo-title);
  }
  .v3-indigo-icon { color: var(--indigo-icon); flex-shrink: 0; }

  /* Zona 3 Uji Pemahaman */
  .v3-z3-head { padding: 0 2px; }
  .v3-z3-head h2 {
    margin: 2px 0 0;
    font-size: calc(17px * var(--font-scale));
    font-weight: 800;
    color: var(--text-strong);
  }
  .v3-soal-head {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--border);
  }
  .v3-soal-opts {
    display: flex;
    flex-direction: column;
    gap: 10px;
    padding-top: 12px;
    border-top: 1px solid var(--border);
  }
  .v3-quiz-opt {
    width: 100%;
    text-align: left;
    padding: 12px;
    border-radius: 12px;
    border: 1px solid var(--border-strong);
    background: var(--surface);
    color: var(--text);
    font-family: inherit;
    font-size: calc(14.5px * var(--font-scale));
    cursor: pointer;
    display: flex;
    align-items: flex-start;
    gap: 10px;
    line-height: 1.55;
    transition: border-color 0.15s ease, background-color 0.15s ease;
  }
  .v3-quiz-opt:hover { border-color: var(--border-l-slate); }
  html.dark .v3-quiz-opt:not(.is-correct):not(.is-correct-soft):not(.is-wrong) {
    background: rgba(30, 41, 59, 0.8);
    color: #E2E8F0;
    border-color: #334155;
  }
  .v3-quiz-badge {
    width: 28px;
    height: 28px;
    border-radius: 8px;
    background: var(--opt-badge-bg);
    color: var(--opt-badge-fg);
    font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
    font-size: 12px;
    font-weight: 700;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    margin-top: 1px;
  }
  .v3-quiz-text { flex: 1; min-width: 0; overflow-wrap: anywhere; }
  .v3-quiz-opt.is-correct {
    border: 2px solid var(--ok-border);
    background: var(--ok-bg);
    color: var(--ok-fg);
  }
  .v3-quiz-opt.is-correct .v3-quiz-badge { background: #10B981; color: #FFFFFF; }
  .v3-quiz-opt.is-correct-soft {
    border: 2px solid var(--ok-border-soft);
    background: var(--ok-bg-soft);
    color: var(--ok-fg);
  }
  .v3-quiz-opt.is-correct-soft .v3-quiz-badge { background: #10B981; color: #FFFFFF; }
  .v3-quiz-opt.is-wrong {
    border: 2px solid var(--err-border);
    background: var(--err-bg);
    color: var(--err-fg);
  }
  .v3-quiz-opt.is-wrong .v3-quiz-badge { background: #F43F5E; color: #FFFFFF; }

  .v3-acc-btn {
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 13px 14px;
    border-radius: 12px;
    border: 1px solid var(--border-strong);
    background: var(--surface-subtle);
    color: var(--text);
    font-family: inherit;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    transition: background-color 0.15s ease;
  }
  html.dark .v3-acc-btn { background: rgba(30, 41, 59, 0.65); color: #E2E8F0; border-color: #334155; }
  .v3-acc-btn:hover { background: var(--surface-alt); }
  .v3-acc-left { display: flex; align-items: center; gap: 8px; }
  .v3-acc-chev { transition: transform 0.2s ease; flex-shrink: 0; color: var(--text-muted); }
  .v3-acc-btn[aria-expanded="true"] .v3-acc-chev { transform: rotate(180deg); }
  .v3-acc-body {
    display: none;
    margin-top: 8px;
    padding: 14px;
    border-radius: 12px;
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    font-size: calc(15px * var(--font-scale));
  }
  html.dark .v3-acc-body { background: rgba(30, 41, 59, 0.42); border-color: #334155; }
  .v3-acc-body.open { display: block; }
  .v3-kunci-line { font-weight: 700; color: var(--text-strong); margin-bottom: 8px; }
  .v3-kunci-line span { font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; color: #10B981; }

  .v3-svg-wrap {
    background: var(--surface-subtle);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 10px;
    overflow-x: auto;
    text-align: center;
  }
  .v3-svg-wrap svg { max-width: 100%; height: auto; display: inline-block; }

  .v3-page-footer {
    margin-top: 28px;
    padding-top: 16px;
    border-top: 1px solid var(--border);
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .v3-back-footer {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 10px 16px;
    border-radius: 12px;
    background: var(--surface);
    border: 1px solid var(--border);
    color: var(--text-body);
    text-decoration: none;
    font-size: 13px;
    font-weight: 600;
  }
  .v3-back-footer:hover { background: var(--surface-alt); }
  .v3-meta-foot { font-size: 11px; color: var(--text-muted); }

  @media (min-width: 640px) {
    .v3-header-inner { padding: 10px 32px; gap: 16px; }
    .v3-header-left, .v3-header-right { gap: 10px; }
    .v3-back-btn { padding: 5px 8px; }
    .v3-back-label { display: inline; }
    .v3-kode-pill { font-size: 12px; padding: 4px 10px; }
    .v3-progress-track { display: block; }
    .v3-font-ctrl button { padding: 5px 7px; }
    .v3-article { padding: 0 32px 64px; }
    .v3-zone { gap: 24px; }
    .v3-h1 { font-size: calc(24px * var(--font-scale)); }
    .v3-card, .v3-blue-card, .v3-amber-card, .v3-indigo-card, .v3-var-panel { padding: 24px; }
    .v3-var-footer { padding: 16px 24px; }
    .v3-hook-grid { grid-template-columns: 1fr 1fr; }
    .v3-z2-head { flex-direction: row; align-items: flex-end; justify-content: space-between; }
    .v3-var-row-lbl { width: 66px; }
    .v3-tab-btn { height: 36px; }
    .v3-reveal-link { align-self: flex-start; }
  }
  @media (min-width: 768px) {
    .v3-header-title { display: inline; }
  }

  /* Optional v3 blocks for cross-subtest modules (TABEL_LACI, wacana, diff cards) */
  .v3-article .mod-section { margin: 0; }
  .v3-article .mod-kicker {
    display: inline-flex;
    align-items: center;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: var(--nav-lbl-sky);
    margin-bottom: 8px;
  }
  .v3-article .drawer-card,
  .v3-article .passage-drawer {
    background: var(--surface);
    border: 1px solid var(--border-strong);
    border-radius: 16px;
    overflow: hidden;
    box-shadow: var(--shadow-2xs);
  }
  .v3-article .drawer-card > summary,
  .v3-article .passage-drawer > summary {
    list-style: none;
    cursor: pointer;
    padding: 14px 16px;
    font-size: calc(14px * var(--font-scale));
    font-weight: 700;
    color: var(--text-strong);
    background: var(--surface-subtle);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
  }
  .v3-article .drawer-card > summary::-webkit-details-marker,
  .v3-article .passage-drawer > summary::-webkit-details-marker,
  .v3-article .drawer-group > summary::-webkit-details-marker { display: none; }
  .v3-article .drawer-card > summary::after,
  .v3-article .passage-drawer > summary::after,
  .v3-article .drawer-group > summary::after {
    content: "▾";
    color: var(--text-muted);
    font-size: 12px;
    flex-shrink: 0;
    transition: transform 0.18s ease;
  }
  .v3-article .drawer-card[open] > summary::after,
  .v3-article .passage-drawer[open] > summary::after,
  .v3-article .drawer-group[open] > summary::after { transform: rotate(180deg); }
  .v3-article .drawer-body {
    padding: 14px 16px;
    border-top: 1px solid var(--border);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .v3-article .drawer-meta,
  .v3-article .drawer-legend {
    font-size: calc(12px * var(--font-scale));
    color: var(--text-muted);
    line-height: 1.5;
  }
  .v3-article .drawer-group {
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
    background: var(--surface-subtle);
  }
  .v3-article .drawer-group > summary {
    list-style: none;
    cursor: pointer;
    padding: 11px 14px;
    font-size: calc(13.5px * var(--font-scale));
    font-weight: 600;
    color: var(--text-strong);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
  }
  .v3-article .drawer-group-body {
    padding: 12px 14px;
    border-top: 1px solid var(--border);
    background: var(--surface);
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .v3-article .drawer-group-desc {
    font-size: calc(12.5px * var(--font-scale));
    color: var(--text-muted);
    line-height: 1.55;
  }
  .v3-article .drawer-item {
    padding: 10px 12px;
    border-radius: 10px;
    border: 1px solid var(--border);
    background: var(--surface-subtle);
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .v3-article .drawer-item-title {
    font-size: calc(13.5px * var(--font-scale));
    font-weight: 700;
    color: var(--blue-title);
  }
  .v3-article .drawer-field {
    font-size: calc(13px * var(--font-scale));
    color: var(--text-body);
    line-height: 1.58;
  }
  .v3-article .drawer-field-ex {
    padding: 6px 10px;
    border-radius: 8px;
    background: var(--sym-bg);
    border: 1px solid var(--sym-border);
    color: var(--text-strong);
  }
  .v3-article .drawer-field-trap {
    padding: 6px 10px;
    border-radius: 8px;
    background: var(--wrong-bg);
    border: 1px solid var(--wrong-border);
    color: var(--wrong-fg);
  }
  .v3-article .drawer-field-label {
    font-weight: 700;
    margin-right: 4px;
    font-size: calc(11.5px * var(--font-scale));
    text-transform: uppercase;
    letter-spacing: 0.04em;
  }
  .v3-article .passage-box {
    padding: 14px 16px;
    border-top: 1px solid var(--border);
    max-height: 320px;
    overflow-y: auto;
    font-size: calc(14px * var(--font-scale));
    line-height: 1.72;
    color: var(--text-body);
  }
  .v3-article .passage-hint {
    font-size: 11.5px;
    color: var(--text-muted);
    margin-bottom: 10px;
  }
  .v3-article .diff-list {
    display: flex;
    flex-direction: column;
    gap: 10px;
  }
  .v3-article .diff-card {
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 12px 14px;
    background: var(--surface-subtle);
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: calc(13.5px * var(--font-scale));
    line-height: 1.58;
  }
  .v3-article .diff-label {
    font-size: 11.5px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--text-muted);
  }
  .v3-article .diff-bad {
    padding: 8px 10px;
    border-radius: 8px;
    background: var(--err-bg);
    border: 1px solid var(--err-border);
    color: var(--err-fg);
  }
  .v3-article .diff-good {
    padding: 8px 10px;
    border-radius: 8px;
    background: var(--ok-bg-soft);
    border: 1px solid var(--ok-border-soft);
    color: var(--ok-fg);
  }
  .v3-article .diff-note {
    font-size: calc(12.5px * var(--font-scale));
    color: var(--text-body);
  }

  /* List Lengkap Materi: kotak dropdown terpisah dengan kontras tegas + isi tabel */
  .v3-ref-stack {
    display: flex;
    flex-direction: column;
    gap: 14px;
  }
  .v3-ref-box {
    --ref-accent: #0284C7;
    --ref-badge-bg: rgba(14, 165, 233, 0.14);
    --ref-badge-fg: #0369A1;
    background: var(--surface);
    border: 1.5px solid var(--border-strong);
    border-left: 5px solid var(--ref-accent);
    border-radius: 14px;
    overflow: hidden;
    box-shadow: 0 2px 6px rgba(15, 23, 42, 0.08);
    transition: border-color 0.15s ease, box-shadow 0.15s ease;
  }
  html.dark .v3-ref-box {
    --ref-badge-bg: rgba(56, 189, 248, 0.16);
    --ref-badge-fg: #7DD3FC;
    background: #111C31;
    border-color: #334155;
    border-left-color: var(--ref-accent);
    box-shadow: 0 4px 12px rgba(2, 6, 23, 0.45);
  }
  .v3-ref-box[open] {
    box-shadow: 0 6px 18px rgba(15, 23, 42, 0.12);
  }
  html.dark .v3-ref-box[open] {
    box-shadow: 0 6px 20px rgba(2, 6, 23, 0.6);
  }
  .v3-ref-c1 { --ref-accent: #0EA5E9; --ref-badge-bg: rgba(14, 165, 233, 0.15); --ref-badge-fg: #0369A1; }
  .v3-ref-c2 { --ref-accent: #10B981; --ref-badge-bg: rgba(16, 185, 129, 0.15); --ref-badge-fg: #047857; }
  .v3-ref-c3 { --ref-accent: #F59E0B; --ref-badge-bg: rgba(245, 158, 11, 0.16); --ref-badge-fg: #B45309; }
  .v3-ref-c4 { --ref-accent: #8B5CF6; --ref-badge-bg: rgba(139, 92, 246, 0.15); --ref-badge-fg: #6D28D9; }
  .v3-ref-c5 { --ref-accent: #F43F5E; --ref-badge-bg: rgba(244, 63, 94, 0.15); --ref-badge-fg: #BE123C; }
  .v3-ref-c6 { --ref-accent: #14B8A6; --ref-badge-bg: rgba(20, 184, 166, 0.15); --ref-badge-fg: #0F766E; }
  html.dark .v3-ref-c1 { --ref-badge-fg: #7DD3FC; }
  html.dark .v3-ref-c2 { --ref-badge-fg: #6EE7B7; }
  html.dark .v3-ref-c3 { --ref-badge-fg: #FCD34D; }
  html.dark .v3-ref-c4 { --ref-badge-fg: #C4B5FD; }
  html.dark .v3-ref-c5 { --ref-badge-fg: #FDA4AF; }
  html.dark .v3-ref-c6 { --ref-badge-fg: #5EEAD4; }
  .v3-ref-box > summary {
    list-style: none;
    cursor: pointer;
    padding: 14px 16px;
    background: var(--surface-subtle);
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    transition: background-color 0.15s ease;
  }
  html.dark .v3-ref-box > summary {
    background: #17243D;
  }
  .v3-ref-box > summary:hover {
    background: var(--surface-alt);
  }
  html.dark .v3-ref-box > summary:hover {
    background: #1E2E4C;
  }
  .v3-ref-box > summary::-webkit-details-marker { display: none; }
  .v3-ref-head {
    display: flex;
    align-items: center;
    gap: 10px;
    min-width: 0;
  }
  .v3-ref-badge {
    flex-shrink: 0;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 28px;
    height: 26px;
    padding: 0 7px;
    border-radius: 8px;
    background: var(--ref-badge-bg);
    color: var(--ref-badge-fg);
    font-size: 12px;
    font-weight: 800;
    font-variant-numeric: tabular-nums;
  }
  .v3-ref-title {
    font-size: calc(14.5px * var(--font-scale));
    font-weight: 700;
    color: var(--text-strong);
    line-height: 1.35;
  }
  .v3-ref-right {
    flex-shrink: 0;
    display: inline-flex;
    align-items: center;
    gap: 8px;
  }
  .v3-ref-count {
    font-size: 11.5px;
    font-weight: 700;
    padding: 3px 8px;
    border-radius: 999px;
    background: var(--ref-badge-bg);
    color: var(--ref-badge-fg);
    white-space: nowrap;
  }
  .v3-ref-chev {
    color: var(--text-muted);
    transition: transform 0.2s ease;
    flex-shrink: 0;
  }
  .v3-ref-box[open] > summary .v3-ref-chev {
    transform: rotate(180deg);
  }
  .v3-ref-body {
    padding: 12px;
    border-top: 1.5px solid var(--border-strong);
    background: var(--surface-subtle);
  }
  html.dark .v3-ref-body {
    background: #0B1222;
    border-top-color: #334155;
  }
  .v3-ref-list {
    display: flex;
    flex-direction: column;
    gap: 12px;
  }
  .v3-ref-item {
    border-radius: 12px;
    border: 1.5px solid var(--border-strong);
    background: var(--surface);
    overflow: hidden;
    box-shadow: 0 1px 4px rgba(15, 23, 42, 0.06);
  }
  html.dark .v3-ref-item {
    background: #131F36;
    border-color: #334155;
  }
  .v3-ref-row {
    padding: 10px 12px;
  }
  .v3-ref-row + .v3-ref-row {
    border-top: 1px solid var(--border-strong);
  }
  html.dark .v3-ref-row + .v3-ref-row {
    border-top-color: #293852;
  }
  .v3-ref-row-head {
    background: var(--surface-subtle);
  }
  html.dark .v3-ref-row-head {
    background: #192844;
  }
  .v3-ref-row-lbl {
    font-size: 10.5px;
    font-weight: 800;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--text-muted);
    margin-bottom: 5px;
  }
  .v3-ref-poin {
    font-size: calc(15px * var(--font-scale));
    font-weight: 800;
    color: var(--blue-title);
    line-height: 1.38;
  }
  .v3-ref-desc {
    margin-top: 3px;
    font-size: calc(13px * var(--font-scale));
    font-weight: 600;
    color: var(--text-muted);
    line-height: 1.45;
  }
  .v3-ref-ex-stack {
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: calc(14px * var(--font-scale));
    line-height: 1.58;
    color: var(--text-strong);
  }
  .v3-ref-ex-sent {
    padding: 7px 10px;
    border-radius: 8px;
    background: var(--sym-bg);
    border: 1px solid var(--sym-border);
    border-left: 3px solid var(--ref-accent, #0EA5E9);
    color: var(--text-strong);
    font-size: calc(13.8px * var(--font-scale));
    line-height: 1.55;
  }
  .v3-ref-points {
    list-style: none;
    margin: 0;
    padding: 0;
    display: flex;
    flex-direction: column;
    gap: 6px;
    font-size: calc(13.8px * var(--font-scale));
    line-height: 1.56;
    color: var(--text-body);
  }
  .v3-ref-points li {
    position: relative;
    padding-left: 14px;
  }
  .v3-ref-points li::before {
    content: "•";
    position: absolute;
    left: 2px;
    top: 0;
    color: var(--ref-accent, #0EA5E9);
    font-weight: 900;
  }
  .v3-ref-points li.is-fatal {
    padding: 7px 10px;
    border-radius: 8px;
    background: var(--wrong-bg);
    border: 1px solid var(--wrong-border);
    border-left: 3px solid var(--wrong-label);
    color: var(--wrong-fg);
    font-weight: 600;
  }
  .v3-ref-points li.is-fatal::before {
    content: none;
  }
  .v3-ref-table th {
    font-size: calc(12px * var(--font-scale));
  }
  .v3-ref-table td {
    vertical-align: top;
    font-size: calc(13.5px * var(--font-scale));
    line-height: 1.55;
  }
"""

PREVIEW_V3_DAAE53D_JS = """
<script>
  (function () {
    // 1. Theme toggle (default dark, persisted in localStorage)
    const root = document.documentElement;
    try {
      const savedTheme = localStorage.getItem('skolace_preview_theme');
      if (savedTheme === 'light') root.classList.remove('dark');
      else root.classList.add('dark');
    } catch (_) {
      root.classList.add('dark');
    }
    const themeBtn = document.getElementById('v3-theme-btn');
    if (themeBtn) {
      themeBtn.addEventListener('click', () => {
        const isDark = root.classList.toggle('dark');
        try { localStorage.setItem('skolace_preview_theme', isDark ? 'dark' : 'light'); } catch (_) {}
      });
    }

    // 2. Font scale controls (A- | 100% | A+), step 0.1, range 0.85..1.3
    let fontScale = 1.0;
    const btnDec = document.getElementById('v3-font-dec');
    const btnReset = document.getElementById('v3-font-reset');
    const btnInc = document.getElementById('v3-font-inc');
    function applyFontScale(next) {
      fontScale = Math.min(1.3, Math.max(0.85, Number(next.toFixed(2))));
      root.style.setProperty('--font-scale', String(fontScale));
      if (btnReset) btnReset.textContent = Math.round(fontScale * 100) + '%';
      if (btnDec) btnDec.disabled = fontScale <= 0.85;
      if (btnInc) btnInc.disabled = fontScale >= 1.3;
    }
    applyFontScale(1.0);
    if (btnDec) btnDec.addEventListener('click', () => applyFontScale(fontScale - 0.1));
    if (btnReset) btnReset.addEventListener('click', () => applyFontScale(1.0));
    if (btnInc) btnInc.addEventListener('click', () => applyFontScale(fontScale + 0.1));

    // 3. Progress tracking (matches AcaPeak daae53d formula)
    const stateEl = document.getElementById('v3-state');
    const totalTabs = Math.max(1, Number((stateEl && stateEl.dataset.totalTabs) || 1));
    const totalSoal = Math.max(1, Number((stateEl && stateEl.dataset.totalSoal) || 1));
    const hasTabs = Number((stateEl && stateEl.dataset.totalTabs) || 0) > 0;
    const progressPct = document.getElementById('v3-progress-pct');
    const progressFill = document.getElementById('v3-progress-fill');
    const readCountEl = document.getElementById('v3-read-count');

    let hookAnswered = false;
    const readTabs = new Set();
    const answeredSoal = new Set();

    function updateProgress() {
      let score = 10;
      if (hookAnswered) score += 15;
      score += Math.round((readTabs.size / totalTabs) * 55);
      score += Math.round(Math.min(1, answeredSoal.size / totalSoal) * 20);
      const finalScore = Math.min(100, Math.max(10, score));
      if (progressPct) progressPct.textContent = finalScore + '%';
      if (progressFill) progressFill.style.width = finalScore + '%';
      if (readCountEl && hasTabs) readCountEl.textContent = readTabs.size + '/' + totalTabs + ' Selesai';
    }
    updateProgress();

    // 4. Pemantik Logika (exam_hook) interactive options
    const hookBtns = document.querySelectorAll('[data-hook-opt]');
    const hookFb = document.getElementById('v3-hook-feedback');
    const hookFbTitle = document.getElementById('v3-hook-feedback-title');
    const hookCorrectIdx = Number((hookFb && hookFb.dataset.correctIdx) ?? -1);
    hookBtns.forEach((btn) => {
      btn.addEventListener('click', () => {
        const picked = Number(btn.dataset.hookOpt);
        const isOk = picked === hookCorrectIdx;
        hookAnswered = true;
        hookBtns.forEach((b) => {
          b.classList.remove('is-correct', 'is-warn');
          if (Number(b.dataset.hookOpt) === picked) {
            b.classList.add(isOk ? 'is-correct' : 'is-warn');
          }
        });
        if (hookFb) {
          hookFb.classList.add('open');
          hookFb.classList.toggle('is-ok', isOk);
          hookFb.classList.toggle('is-warn', !isOk);
        }
        if (hookFbTitle) {
          hookFbTitle.innerHTML = isOk
            ? '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#10B981" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><path d="m9 12 2 2 4-4"/></svg><span>Tepat Sekali!</span>'
            : '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#F59E0B" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/></svg><span>Penjelasan Kilat:</span>';
        }
        updateProgress();
      });
    });

    // 5. Zona 2 Variasi tabs + Prev/Next footer
    const tabBtns = Array.from(document.querySelectorAll('.v3-tab-btn[data-var-idx]'));
    const panels = Array.from(document.querySelectorAll('.v3-var-panel[data-var-idx]'));
    const varCard = document.getElementById('v3-var-card');
    const prevBtn = document.getElementById('v3-prev-var');
    const nextBtn = document.getElementById('v3-next-var');
    const counterEl = document.getElementById('v3-var-counter');
    let activeIdx = 0;

    function selectVariasi(idx) {
      if (!panels.length) return;
      activeIdx = Math.max(0, Math.min(panels.length - 1, idx));
      tabBtns.forEach((b) => {
        const isAct = Number(b.dataset.varIdx) === activeIdx;
        b.classList.toggle('active', isAct);
        b.setAttribute('aria-selected', isAct ? 'true' : 'false');
        if (isAct && varCard) {
          varCard.classList.toggle('is-tricky', b.classList.contains('is-tricky'));
        }
      });
      panels.forEach((p) => {
        p.classList.toggle('active', Number(p.dataset.varIdx) === activeIdx);
      });
      if (prevBtn) prevBtn.disabled = activeIdx === 0;
      if (nextBtn) nextBtn.disabled = activeIdx === panels.length - 1;
      if (counterEl) counterEl.textContent = (activeIdx + 1) + ' / ' + panels.length;
    }

    tabBtns.forEach((b) => b.addEventListener('click', () => selectVariasi(Number(b.dataset.varIdx))));
    if (prevBtn) prevBtn.addEventListener('click', () => selectVariasi(activeIdx - 1));
    if (nextBtn) nextBtn.addEventListener('click', () => selectVariasi(activeIdx + 1));
    selectVariasi(0);

    function markTabRead(varIdx) {
      readTabs.add(varIdx);
      const tab = document.querySelector('.v3-tab-btn[data-var-idx="' + varIdx + '"]');
      if (tab) tab.classList.add('is-read');
      updateProgress();
    }

    // 6. Tebak Cepat inside each Variasi panel
    panels.forEach((panel) => {
      const varIdx = Number(panel.dataset.varIdx);
      const opts = panel.querySelectorAll('[data-tc-opt]');
      const status = panel.querySelector('.v3-status-pill');
      const explain = panel.querySelector('.v3-var-explain');
      const directBtn = panel.querySelector('[data-reveal-var]');
      const correctIdx = Number(panel.dataset.correctIdx ?? -1);

      opts.forEach((btn) => {
        btn.addEventListener('click', () => {
          const picked = Number(btn.dataset.tcOpt);
          const isOk = picked === correctIdx;
          opts.forEach((b) => {
            const bi = Number(b.dataset.tcOpt);
            b.classList.remove('is-correct', 'is-correct-soft', 'is-wrong');
            if (bi === picked) b.classList.add(isOk ? 'is-correct' : 'is-wrong');
            else if (bi === correctIdx) b.classList.add('is-correct-soft');
          });
          if (status) {
            status.classList.add('show');
            status.classList.toggle('ok', isOk);
            status.classList.toggle('bad', !isOk);
            status.innerHTML = isOk ? '&#10003; Benar!' : '&#10005; Kurang Tepat';
          }
          if (explain) explain.classList.add('open');
          if (directBtn) directBtn.classList.add('hidden');
          markTabRead(varIdx);
        });
      });

      if (directBtn) {
        directBtn.addEventListener('click', () => {
          opts.forEach((b) => {
            if (Number(b.dataset.tcOpt) === correctIdx && !b.classList.contains('is-correct')) {
              b.classList.add('is-correct-soft');
            }
          });
          if (explain) explain.classList.add('open');
          directBtn.classList.add('hidden');
          markTabRead(varIdx);
        });
      }
    });

    // 7. Zona 3 Uji Pemahaman interactive 5-option buttons + accordion
    document.querySelectorAll('.v3-soal-card[data-soal-no]').forEach((card) => {
      const soalNo = card.dataset.soalNo;
      const key = String(card.dataset.kunci || '').trim().toUpperCase();
      const opts = card.querySelectorAll('[data-quiz-key]');
      const status = card.querySelector('.v3-status-pill');
      const accBtn = card.querySelector('.v3-acc-btn');
      const accBody = card.querySelector('.v3-acc-body');

      function setAccordion(open) {
        if (accBtn) accBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
        if (accBody) accBody.classList.toggle('open', open);
      }

      opts.forEach((btn) => {
        btn.addEventListener('click', () => {
          const picked = String(btn.dataset.quizKey || '').trim().toUpperCase();
          const isOk = picked === key;
          opts.forEach((b) => {
            const bk = String(b.dataset.quizKey || '').trim().toUpperCase();
            b.classList.remove('is-correct', 'is-correct-soft', 'is-wrong');
            if (bk === picked) b.classList.add(isOk ? 'is-correct' : 'is-wrong');
            else if (bk === key) b.classList.add('is-correct-soft');
          });
          if (status) {
            status.classList.add('show');
            status.classList.toggle('ok', isOk);
            status.classList.toggle('bad', !isOk);
            status.innerHTML = isOk ? '&#10003; Tepat' : '&#128161; Analisis';
          }
          setAccordion(true);
          answeredSoal.add(soalNo);
          updateProgress();
        });
      });

      if (accBtn) {
        accBtn.addEventListener('click', () => {
          const isOpen = accBtn.getAttribute('aria-expanded') === 'true';
          setAccordion(!isOpen);
        });
      }

      const isianInput = card.querySelector('[data-isian-input]');
      const isianBtn = card.querySelector('[data-isian-submit]');
      const isianFb = card.querySelector('[data-isian-fb]');
      if (isianInput && isianBtn) {
        const expectedRaw = String(card.dataset.kunci || '').trim();
        const norm = (s) => String(s || '').trim().toLowerCase().replace(/\s+/g, ' ');
        const checkIsian = () => {
          const val = isianInput.value.trim();
          if (!val) {
            if (isianFb) {
              isianFb.textContent = 'Ketik jawaban terlebih dahulu.';
              isianFb.className = 'v3-isian-fb show is-warn';
            }
            isianInput.focus();
            return;
          }
          const isOk = norm(val) === norm(expectedRaw);
          isianInput.classList.remove('is-correct', 'is-wrong');
          isianInput.classList.add(isOk ? 'is-correct' : 'is-wrong');
          if (isianFb) {
            isianFb.className = 'v3-isian-fb show ' + (isOk ? 'is-ok' : 'is-bad');
            isianFb.textContent = isOk
              ? '✓ Jawaban tepat! (' + expectedRaw + ')'
              : '✕ Kurang tepat. Kunci jawaban: ' + expectedRaw;
          }
          if (status) {
            status.classList.add('show');
            status.classList.toggle('ok', isOk);
            status.classList.toggle('bad', !isOk);
            status.innerHTML = isOk ? '&#10003; Tepat' : '&#128161; Analisis';
          }
          setAccordion(true);
          answeredSoal.add(soalNo);
          updateProgress();
        };
        isianBtn.addEventListener('click', checkIsian);
        isianInput.addEventListener('keydown', (e) => {
          if (e.key === 'Enter') {
            e.preventDefault();
            checkIsian();
          }
        });
      }
    });
  })();
</script>
"""


def _render_nested_md(text: str) -> str:
    """Render ordered lists (1. / 2. / 3.) with nested indented bullet lists cleanly."""
    lines = text.splitlines()
    has_ol = any(re.match(r"^\d+\.\s+", ln.strip()) for ln in lines)
    if not has_ol:
        return render_block_md(text)
    items: list[tuple[str, list[str]]] = []
    cur_title: str | None = None
    cur_bullets: list[str] = []
    prefix_lines: list[str] = []
    for raw in lines:
        s = raw.strip()
        if not s:
            continue
        m_ol = re.match(r"^\d+\.\s+(.*)$", s)
        m_ul = re.match(r"^[-*•]\s+(.*)$", s)
        if m_ol and not raw.startswith(("  ", "\t")):
            if cur_title is not None:
                items.append((cur_title, cur_bullets))
            cur_title = m_ol.group(1)
            cur_bullets = []
        elif m_ul and cur_title is not None:
            cur_bullets.append(m_ul.group(1))
        elif cur_title is None:
            prefix_lines.append(raw)
        else:
            cur_bullets.append(s)
    if cur_title is not None:
        items.append((cur_title, cur_bullets))
    if not items:
        return render_block_md(text)
    out = []
    if prefix_lines:
        out.append(render_block_md("\n".join(prefix_lines)))
    li_html = []
    for title_md, bullets in items:
        sub = ""
        if bullets:
            sub = "<ul>" + "".join(f"<li>{render_inline_md(b)}</li>" for b in bullets) + "</ul>"
        li_html.append(f"<li>{render_inline_md(title_md)}{sub}</li>")
    out.append(f"<ol>{''.join(li_html)}</ol>")
    return "".join(out)


def _render_v3_table(tabel: dict) -> str:
    judul = str(tabel.get("judul") or "Gambaran Garis Besar")
    raw_labels = tabel.get("label_kolom")
    baris_list = [b for b in (tabel.get("baris") or []) if isinstance(b, dict)]
    has_col4 = (
        (isinstance(raw_labels, dict) and bool(raw_labels.get("kolom_4")))
        or (isinstance(raw_labels, list) and len(raw_labels) >= 4)
        or any(isinstance(b.get("syarat_jadi"), list) or isinstance(b.get("jebakan_list"), list) for b in baris_list)
    )
    is_col2 = (
        not has_col4
        and (
            (
                isinstance(raw_labels, dict)
                and bool(raw_labels.get("kolom_1"))
                and bool(raw_labels.get("kolom_2"))
                and not str(raw_labels.get("kolom_3") or "").strip()
            )
            or (isinstance(raw_labels, list) and len(raw_labels) == 2)
        )
    )

    if isinstance(raw_labels, dict):
        c1 = str(raw_labels.get("kolom_1") or "Pola & Contoh")
        c2 = str(raw_labels.get("kolom_2") or "Cara Baca")
        c3 = str(raw_labels.get("kolom_3") or ("Syarat Jadi" if has_col4 else "Dilanggar Jika"))
        c4 = str(raw_labels.get("kolom_4") or "Jebakan")
    elif isinstance(raw_labels, list) and len(raw_labels) >= 4:
        c1, c2, c3, c4 = str(raw_labels[0]), str(raw_labels[1]), str(raw_labels[2]), str(raw_labels[3])
    elif isinstance(raw_labels, list) and len(raw_labels) >= 3:
        c1, c2, c3, c4 = str(raw_labels[0]), str(raw_labels[1]), str(raw_labels[2]), "Jebakan"
    elif isinstance(raw_labels, list) and len(raw_labels) == 2:
        c1, c2, c3, c4 = str(raw_labels[0]), str(raw_labels[1]), "", ""
    else:
        c1, c2, c3, c4 = "Pola & Contoh", "Cara Baca", ("Syarat Jadi" if has_col4 else "Dilanggar Jika"), "Jebakan"

    rows_html: list[str] = []
    for b in baris_list:
        nama_pola = str(b.get("nama_pola") or "").strip()
        simbol = str(b.get("simbol") or "").strip()
        contoh = str(b.get("contoh") or "").strip()
        cara_baca = str(b.get("cara_baca") or "").strip()
        aturan_salah = str(b.get("aturan_salah") or "").strip()
        contoh_salah = str(b.get("contoh_salah") or "").strip()

        if is_col2:
            show_ex_in_col1 = bool(contoh) and (contoh != cara_baca)
            r1 = f'<div class="v3-col1-r1">{render_inline_md(nama_pola)}</div>' if nama_pola else ""
            r2 = (
                '<div class="v3-col1-r2">'
                '<span class="v3-mini-lbl">Jenis</span>'
                f'<code class="v3-pola-sym v3-pola-sym-wrap">{html.escape(simbol)}</code>'
                "</div>"
                if simbol
                else ""
            )
            r3 = (
                '<div class="v3-col1-r3">'
                '<span class="v3-mini-lbl">Contoh</span>'
                f'<div class="v3-pola-ex v3-inline">{render_inline_md(contoh)}</div>'
                "</div>"
                if show_ex_in_col1
                else ""
            )
            col1 = f'<div class="v3-col1-3row">{r1}{r2}{r3}</div>'
            col2 = f'<div class="v3-col2-func v3-inline">{render_inline_md(cara_baca)}</div>'
            rows_html.append(f"<tr><td>{col1}</td><td>{col2}</td></tr>")
            continue

        sym_html = f'<code class="v3-pola-sym">{html.escape(simbol)}</code>' if simbol else ""
        ex_html = f'<div class="v3-pola-ex v3-inline">{render_inline_md(contoh)}</div>' if contoh else ""
        col1 = (
            '<div class="v3-cell-stack">'
            f'<div class="v3-pola-inline"><span class="v3-pola-name">{render_inline_md(nama_pola)}</span>{sym_html}</div>'
            f"{ex_html}"
            "</div>"
        )
        col2 = f'<div class="v3-inline">{render_inline_md(cara_baca)}</div>'

        if has_col4:
            syarat_items = b.get("syarat_jadi")
            if isinstance(syarat_items, list) and syarat_items:
                li_syarat = "".join(
                    f'<li><span class="v3-syarat-check" aria-hidden="true">&#10003;</span>'
                    f'<span class="v3-inline">{render_inline_md(str(it))}</span></li>'
                    for it in syarat_items
                    if str(it).strip()
                )
                col3 = f'<ul class="v3-syarat-list">{li_syarat}</ul>'
            else:
                col3 = f'<div class="v3-inline">{render_inline_md(str(syarat_items or ""))}</div>'

            jebakan_items = b.get("jebakan_list")
            if isinstance(jebakan_items, list) and jebakan_items:
                j_parts: list[str] = []
                for j_idx, j_item in enumerate(jebakan_items, start=1):
                    if isinstance(j_item, dict):
                        j_poin = str(j_item.get("poin") or "").strip()
                        j_ex = str(j_item.get("contoh") or "").strip()
                    else:
                        j_poin = str(j_item).strip()
                        j_ex = ""
                    ex_block = (
                        f'<div class="v3-jebakan-ex v3-inline"><span class="v3-wrong-label">Contoh:</span>'
                        f"{render_inline_md(j_ex)}</div>"
                        if j_ex
                        else ""
                    )
                    j_parts.append(
                        '<div class="v3-jebakan-item">'
                        f'<div class="v3-jebakan-poin"><span class="v3-jebakan-num">{j_idx}</span>'
                        f'<span class="v3-inline">{render_inline_md(j_poin)}</span></div>'
                        f"{ex_block}"
                        "</div>"
                    )
                col4 = f'<div class="v3-jebakan-list">{"".join(j_parts)}</div>'
            else:
                wrong_box = (
                    f'<div class="v3-wrong-box v3-inline"><span class="v3-wrong-label">Contoh:</span>'
                    f"{render_inline_md(contoh_salah)}</div>"
                    if contoh_salah
                    else ""
                )
                col4 = (
                    '<div class="v3-cell-stack">'
                    f'<div class="v3-err-rule v3-inline">{render_inline_md(aturan_salah)}</div>'
                    f"{wrong_box}"
                    "</div>"
                )
            rows_html.append(f"<tr><td>{col1}</td><td>{col2}</td><td>{col3}</td><td>{col4}</td></tr>")
        else:
            wrong_box = (
                f'<div class="v3-wrong-box v3-inline"><span class="v3-wrong-label">Salah:</span>'
                f"{render_inline_md(contoh_salah)}</div>"
                if contoh_salah
                else ""
            )
            col3 = (
                '<div class="v3-cell-stack">'
                f'<div class="v3-err-rule v3-inline">{render_inline_md(aturan_salah)}</div>'
                f"{wrong_box}"
                "</div>"
            )
            rows_html.append(f"<tr><td>{col1}</td><td>{col2}</td><td>{col3}</td></tr>")

    parts = [f'<div class="v3-card-head"><span aria-hidden="true">&#128216;</span><h2>{html.escape(judul)}</h2></div>']
    if tabel.get("catatan_atas_markdown"):
        parts.append(f'<div class="v3-md">{render_block_md(str(tabel["catatan_atas_markdown"]))}</div>')
    if rows_html:
        if is_col2:
            is_simple_pair = all(
                not str(b.get("simbol") or "").strip()
                and (
                    not str(b.get("contoh") or "").strip()
                    or str(b.get("contoh") or "").strip() == str(b.get("cara_baca") or "").strip()
                )
                for b in baris_list
            )
            w1, w2 = ("42%", "58%") if is_simple_pair else ("54%", "46%")
            parts.append(
                '<div class="v3-table-wrap"><table class="v3-table cols-2">'
                f'<thead><tr><th style="width:{w1}">{html.escape(c1)}</th>'
                f'<th style="width:{w2}">{html.escape(c2)}</th></tr></thead>'
                f'<tbody>{"".join(rows_html)}</tbody></table></div>'
            )
        elif has_col4:
            parts.append(
                '<div class="v3-table-wrap"><table class="v3-table cols-4">'
                f'<thead><tr><th style="width:21%">{html.escape(c1)}</th>'
                f'<th style="width:17%">{html.escape(c2)}</th>'
                f'<th style="width:27%">{html.escape(c3)}</th>'
                f'<th style="width:35%">{html.escape(c4)}</th></tr></thead>'
                f'<tbody>{"".join(rows_html)}</tbody></table></div>'
            )
        else:
            parts.append(
                '<div class="v3-table-wrap"><table class="v3-table">'
                f'<thead><tr><th style="width:38%">{html.escape(c1)}</th>'
                f'<th style="width:24%">{html.escape(c2)}</th>'
                f'<th style="width:38%">{html.escape(c3)}</th></tr></thead>'
                f'<tbody>{"".join(rows_html)}</tbody></table></div>'
            )
    if tabel.get("catatan_bawah_markdown"):
        parts.append(f'<div class="v3-table-note v3-md">{render_block_md(str(tabel["catatan_bawah_markdown"]))}</div>')
    return f'<div class="v3-blue-card">{"".join(parts)}</div>'


def _render_v3_materi_lengkap(dml: dict) -> str:
    """Render detail_materi_lengkap sebagai daftar kotak dropdown kontras berisi tabel 3 kolom."""
    kelompok = [k for k in (dml.get("kelompok") or []) if isinstance(k, dict)]
    if not kelompok:
        return ""
    judul_blok = str(dml.get("judul_blok") or "List Lengkap Materi").strip()
    raw_labels = dml.get("label_kolom") if isinstance(dml.get("label_kolom"), dict) else {}
    is_col2 = (
        bool(raw_labels.get("kolom_1"))
        and bool(raw_labels.get("kolom_2"))
        and not str(raw_labels.get("kolom_3") or "").strip()
    )
    c1 = str(raw_labels.get("kolom_1") or ("Baku" if is_col2 else "Imbuhan & Makna"))
    c2 = str(raw_labels.get("kolom_2") or ("Tidak Baku" if is_col2 else "Kata Uji & Contoh Kalimat"))
    c3 = str(raw_labels.get("kolom_3") or "Catatan Pembeda & Pengecoh")
    chev_svg = (
        '<svg class="v3-ref-chev" width="16" height="16" viewBox="0 0 24 24" fill="none" '
        'stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="m6 9 6 6 6-6"/></svg>'
    )

    boxes: list[str] = []
    for idx, k in enumerate(kelompok, start=1):
        nama = str(k.get("nama_kelompok") or f"Bagian {idx}").strip()
        butir = [b for b in (k.get("butir") or []) if isinstance(b, dict)]
        if not butir:
            continue
        color_cls = f"v3-ref-c{((idx - 1) % 6) + 1}"
        rows: list[str] = []
        pairs_2col: list[tuple[str, str]] = []
        for b in butir:
            if is_col2:
                baku_txt = str(b.get("baku") or b.get("judul_poin") or "").strip()
                tidak_baku_txt = str(b.get("tidak_baku") or b.get("contoh_penerapan") or "").strip()
                if not baku_txt and not tidak_baku_txt:
                    continue
                pairs_2col.append((baku_txt, tidak_baku_txt))
                continue

            poin = str(b.get("judul_poin") or "").strip()
            ket = str(b.get("penjelasan_singkat") or "").strip()
            ex = str(b.get("contoh_penerapan") or "").strip()
            trap = str(b.get("jebakan_atau_catatan") or "").strip()

            col1_parts: list[str] = []
            if poin:
                if ":" in poin:
                    affix_txt, meaning_txt = [p.strip() for p in poin.split(":", 1)]
                    if affix_txt and meaning_txt:
                        col1_parts.append(f'<div class="v3-ref-affix">{html.escape(affix_txt)}</div>')
                        col1_parts.append(f'<div class="v3-ref-poin v3-inline">{render_inline_md(meaning_txt)}</div>')
                    else:
                        col1_parts.append(f'<div class="v3-ref-poin v3-inline">{render_inline_md(poin)}</div>')
                else:
                    col1_parts.append(f'<div class="v3-ref-poin v3-inline">{render_inline_md(poin)}</div>')
            if ket:
                col1_parts.append(f'<div class="v3-ref-desc v3-inline">{render_inline_md(ket)}</div>')
            col1 = "".join(col1_parts) or "&mdash;"

            ex_lines = [ln.strip() for ln in ex.splitlines() if ln.strip()]
            ex_parts: list[str] = []
            for ln in ex_lines:
                if ln.lower().startswith("kalimat:"):
                    ex_parts.append(f'<div class="v3-ref-ex-sent v3-inline">{render_inline_md(ln)}</div>')
                else:
                    ex_parts.append(f'<div class="v3-inline">{render_inline_md(ln)}</div>')
            col2 = f'<div class="v3-ref-ex-stack">{"".join(ex_parts)}</div>' if ex_parts else "&mdash;"

            trap_lines = [ln.strip().lstrip("-• ").strip() for ln in trap.splitlines() if ln.strip()]
            if trap_lines:
                li_items: list[str] = []
                for ln in trap_lines:
                    is_fatal = ln.lower().startswith("pengecoh fatal:") or ln.lower().startswith("**pengecoh fatal")
                    cls_attr = ' class="is-fatal"' if is_fatal else ""
                    li_items.append(f'<li{cls_attr}><span class="v3-inline">{render_inline_md(ln)}</span></li>')
                col3 = f'<ul class="v3-ref-points">{"".join(li_items)}</ul>'
            else:
                col3 = "&mdash;"

            rows.append(f"<tr><td>{col1}</td><td>{col2}</td><td>{col3}</td></tr>")

        if is_col2:
            if not pairs_2col:
                continue
            is_baku_grid = (
                "baku" in c1.strip().lower()
                or max((len(a) + len(b) for a, b in pairs_2col), default=0) <= 42
            )
            if is_baku_grid:
                max_rows = 8
                num_pairs = max(1, (len(pairs_2col) + max_rows - 1) // max_rows)
                row_count = (len(pairs_2col) + num_pairs - 1) // num_pairs
                head_cells: list[str] = []
                for p_idx in range(num_pairs):
                    start_cls = " v3-pair-start" if p_idx > 0 else ""
                    end_cls = " v3-pair-end" if p_idx < num_pairs - 1 else ""
                    head_cells.append(f'<th class="v3-baku-th-ok{start_cls}">{html.escape(c1)}</th>')
                    head_cells.append(f'<th class="v3-baku-th-err{end_cls}">{html.escape(c2)}</th>')
                grid_rows: list[str] = []
                for r_idx in range(row_count):
                    row_cells: list[str] = []
                    for p_idx in range(num_pairs):
                        item_idx = p_idx * row_count + r_idx
                        start_cls = " v3-pair-start" if p_idx > 0 else ""
                        end_cls = " v3-pair-end" if p_idx < num_pairs - 1 else ""
                        if item_idx < len(pairs_2col):
                            baku_txt, tidak_baku_txt = pairs_2col[item_idx]
                            ok_html = render_inline_md(baku_txt) if baku_txt else "&mdash;"
                            err_html = render_inline_md(tidak_baku_txt) if tidak_baku_txt else "&mdash;"
                        else:
                            ok_html = ""
                            err_html = ""
                        row_cells.append(f'<td class="v3-baku-ok v3-inline{start_cls}">{ok_html}</td>')
                        row_cells.append(f'<td class="v3-baku-err v3-inline{end_cls}">{err_html}</td>')
                    grid_rows.append(f'<tr>{"".join(row_cells)}</tr>')
                count_lbl = f"{len(pairs_2col)} kata"
                table_html = (
                    '<div class="v3-table-wrap v3-baku-wrap"><table class="v3-table v3-ref-table v3-baku-table">'
                    f'<thead><tr>{"".join(head_cells)}</tr></thead>'
                    f'<tbody>{"".join(grid_rows)}</tbody>'
                    "</table></div>"
                )
            else:
                pair_rows = [
                    f'<tr><td class="v3-pair-key v3-inline">{render_inline_md(a) if a else "&mdash;"}</td>'
                    f'<td class="v3-pair-val v3-inline">{render_inline_md(b) if b else "&mdash;"}</td></tr>'
                    for a, b in pairs_2col
                ]
                count_lbl = f"{len(pairs_2col)} poin"
                table_html = (
                    '<div class="v3-table-wrap"><table class="v3-table v3-ref-table v3-pair-list-table">'
                    f'<thead><tr><th style="width:34%">{html.escape(c1)}</th>'
                    f'<th style="width:66%">{html.escape(c2)}</th></tr></thead>'
                    f'<tbody>{"".join(pair_rows)}</tbody>'
                    "</table></div>"
                )
        else:
            count_lbl = f"{len(rows)} poin"
            table_html = (
                '<div class="v3-table-wrap"><table class="v3-table v3-ref-table">'
                f'<thead><tr><th style="width:28%">{html.escape(c1)}</th>'
                f'<th style="width:36%">{html.escape(c2)}</th>'
                f'<th style="width:36%">{html.escape(c3)}</th></tr></thead>'
                f'<tbody>{"".join(rows)}</tbody>'
                "</table></div>"
            )
        boxes.append(
            f'<details class="v3-ref-box {color_cls}">'
            "<summary>"
            '<span class="v3-ref-head">'
            f'<span class="v3-ref-badge">{idx:02d}</span>'
            f'<span class="v3-ref-title v3-inline">{render_inline_md(nama)}</span>'
            "</span>"
            f'<span class="v3-ref-right"><span class="v3-ref-count">{count_lbl}</span>{chev_svg}</span>'
            "</summary>"
            '<div class="v3-ref-body">'
            f"{table_html}"
            '<div class="v3-ref-close-wrap"><button type="button" class="v3-ref-close-btn">Tutup Tabel <span aria-hidden="true">&#9650;</span></button></div>'
            "</div>"
            "</details>"
        )

    if not boxes:
        return ""
    return (
        '<div class="v3-divider"><div class="v3-divider-line"></div>'
        f'<span class="v3-divider-pill">&#128218; {html.escape(judul_blok)}</span></div>'
        f'<div class="v3-ref-stack">{"".join(boxes)}</div>'
    )


def _render_hp_steps(steps: object) -> str:
    if not isinstance(steps, list) or not steps:
        return ""
    rows: list[str] = []
    for idx, st in enumerate(steps, start=1):
        if not isinstance(st, dict):
            continue
        op = str(st.get("operasi") or "").strip()
        alasan = str(st.get("alasan") or "").strip()
        op_html = render_inline_md(f"${op}$") if op else ""
        alasan_html = render_inline_md(alasan) if alasan else ""
        rows.append(
            '<div class="v3-hp-step">'
            f'<span class="v3-hp-step-no">{idx}</span>'
            '<div class="v3-hp-step-body">'
            f'<div class="v3-hp-step-math">{op_html}</div>'
            + (f'<div class="v3-hp-step-why v3-inline">{alasan_html}</div>' if alasan_html else "")
            + "</div></div>"
        )
    return f'<div class="v3-hp-steps">{"".join(rows)}</div>' if rows else ""


def _render_hp_example(ex: object, step_badge: str, is_utbk: bool = False) -> str:
    if not isinstance(ex, dict):
        return ""
    judul = str(ex.get("judul") or ("Variasi Ujian" if is_utbk else "Contoh Dasar")).strip()
    soal = str(ex.get("soal") or "").strip()
    hasil = str(ex.get("hasil_akhir") or "").strip()
    taktis = ex.get("jalur_taktis") if isinstance(ex.get("jalur_taktis"), dict) else None
    taktis_html = ""
    if taktis and str(taktis.get("langkah") or "").strip():
        syarat_t = str(taktis.get("syarat") or "").strip()
        syarat_html = f' <span class="v3-hp-taktis-cond">({render_inline_md(syarat_t)})</span>' if syarat_t else ""
        langkah_html = render_inline_md(str(taktis.get("langkah") or ""))
        taktis_html = (
            '<div class="v3-hp-taktis">'
            f'<div class="v3-hp-taktis-head">Jalur Cepat{syarat_html}</div>'
            f'<div class="v3-md">{langkah_html}</div>'
            "</div>"
        )
    cls = "v3-hp-block is-utbk" if is_utbk else "v3-hp-block is-base"
    soal_html = f'<div class="v3-hp-soal v3-md">{render_block_md(soal)}</div>' if soal else ""
    hasil_html = (
        f'<div class="v3-hp-result"><span class="v3-hp-res-lbl">Hasil:</span> '
        f'<span class="v3-inline">{render_inline_md(hasil)}</span></div>'
        if hasil
        else ""
    )
    return (
        f'<div class="{cls}">'
        '<div class="v3-hp-block-head">'
        f'<span class="v3-hp-step-pill">{html.escape(step_badge)}</span>'
        f'<span class="v3-hp-block-title v3-inline">{render_inline_md(judul)}</span>'
        "</div>"
        f"{soal_html}"
        f"{_render_hp_steps(ex.get('langkah_vertikal'))}"
        f"{hasil_html}"
        f"{taktis_html}"
        "</div>"
    )


def _render_hp_panel(v: dict, i: int, sparkle_svg: str) -> str:
    no = int(v.get("nomor_variasi") or (i + 1))
    nama = str(v.get("nama_variasi") or f"Sub-konsep {no}")
    ia = v.get("inti_aturan") if isinstance(v.get("inti_aturan"), dict) else {}
    rumus = str(ia.get("rumus_latex") or "").strip()
    aturan = str(ia.get("aturan_markdown") or "").strip()
    syarat = str(ia.get("syarat_wajib") or "").strip()
    mini = str(ia.get("contoh_mini") or "").strip()
    salah = str(ia.get("salah_umum") or "").strip()
    kunci = str(v.get("kunci_pembeda") or "").strip()
    cek = v.get("cek_cepat") if isinstance(v.get("cek_cepat"), dict) else {}
    ck_opsi = cek.get("opsi") if isinstance(cek.get("opsi"), list) else []
    ck_ans = cek.get("jawaban_benar_index")
    ck_q = str(cek.get("pertanyaan") or "").strip()
    ck_exp = str(cek.get("penjelasan_kilat") or "").strip()

    ia_judul = render_inline_md(str(ia.get("judul") or "Aturan Utama"))
    rumus_html = f'<div class="v3-hp-formula">{render_inline_md("$$" + rumus + "$$")}</div>' if rumus else ""
    aturan_html = f'<div class="v3-hp-rule-text v3-md">{render_block_md(aturan)}</div>' if aturan else ""
    syarat_html = (
        f'<div class="v3-hp-cond"><span class="v3-hp-tag-lbl">Syarat:</span> '
        f'<span class="v3-inline">{render_inline_md(syarat)}</span></div>'
        if syarat
        else ""
    )
    mini_html = (
        f'<div class="v3-hp-mini"><span class="v3-hp-tag-lbl is-ok">Contoh mini:</span> '
        f'<span class="v3-inline">{render_inline_md(mini)}</span></div>'
        if mini
        else ""
    )
    salah_html = (
        f'<div class="v3-hp-wrong"><span class="v3-hp-tag-lbl is-err">Salah umum:</span> '
        f'<span class="v3-inline">{render_inline_md(salah)}</span></div>'
        if salah
        else ""
    )
    inti_html = (
        '<div class="v3-hp-block is-rule">'
        '<div class="v3-hp-block-head">'
        '<span class="v3-hp-step-pill is-blue">1. Inti &amp; Syarat</span>'
        f'<span class="v3-hp-block-title v3-inline">{ia_judul}</span>'
        "</div>"
        f"{rumus_html}{aturan_html}{syarat_html}{mini_html}{salah_html}"
        "</div>"
    )

    vis_v = render_visual(v.get("visual"))
    vis_html = f'<div class="v3-svg-wrap">{vis_v}</div>' if vis_v else ""
    dasar_html = _render_hp_example(v.get("contoh_dasar"), "2. Contoh Dasar", is_utbk=False)
    utbk_html = _render_hp_example(v.get("contoh_utbk"), "3. Variasi UTBK", is_utbk=True)
    kunci_html = (
        f'<div class="v3-kunci-card"><div class="v3-kunci-head">{sparkle_svg}'
        "<span>Kunci Pembeda:</span></div>"
        f'<div class="v3-md">{render_block_md(kunci)}</div></div>'
        if kunci
        else ""
    )

    cek_html = ""
    if ck_opsi:
        ck_btns = "".join(
            f'<button type="button" class="v3-opt-btn v3-inline" data-hp-opt="{oi}">{render_inline_md(str(op))}</button>'
            for oi, op in enumerate(ck_opsi)
        )
        ck_q_html = f'<div class="v3-hp-soal v3-md">{render_block_md(ck_q)}</div>' if ck_q else ""
        cek_html = (
            f'<div class="v3-hp-cek" data-hp-cek-idx="{i}" data-correct-idx="{ck_ans if ck_ans is not None else -1}">'
            '<div class="v3-hp-cek-head">'
            '<span class="v3-hp-step-pill is-green">4. Cek Cepat</span>'
            '<span class="v3-status-pill" data-hp-status></span></div>'
            f"{ck_q_html}"
            f'<div class="v3-tc-list">{ck_btns}</div>'
            '<button type="button" class="v3-reveal-link" data-hp-reveal>Lihat jawaban &amp; penjelasan</button>'
            '<div class="v3-hp-cek-fb" data-hp-fb>'
            f'<div class="v3-md">{render_block_md(ck_exp)}</div>'
            "</div></div>"
        )

    return (
        f'<div class="v3-var-panel v3-hp-panel{" active" if i == 0 else ""}" role="tabpanel" '
        f'data-var-idx="{i}" data-correct-idx="-1">'
        '<div class="v3-var-panel-head">'
        f'<div class="v3-badge-row"><span class="v3-tag">Sub-konsep {no}</span></div>'
        f'<h3 class="v3-var-title v3-inline">{render_inline_md(nama)}</h3></div>'
        f"{vis_html}{inti_html}{dasar_html}{utbk_html}{kunci_html}{cek_html}"
        "</div>"
    )


def render_preview_v3_page(data: dict, meta: dict | None = None) -> tuple[str, str, int, int]:
    """Render halaman preview interaktif sesuai desain AcaPeak commit daae53d (25 Des 2026)."""
    kode = str(data.get("kode_subbab") or (meta or {}).get("kode") or "")
    subtes = str(data.get("subtes") or (meta or {}).get("subtes") or "PU")
    bab = str(data.get("bab") or "").strip()
    judul = str(data.get("judul_subbab") or kode)
    is_hitungan_padat = str(data.get("mode_belajar") or "").strip().lower() == "hitungan_padat"
    z1 = data.get("zona_1_peta_taktis") or {}
    frek = clean_freq_label(str(z1.get("frekuensi_utbk") or ""))

    chev_right = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="opacity:.65;flex-shrink:0"><path d="m9 18 6-6-6-6"/></svg>'
    chev_left = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"/></svg>'
    chev_right_btn = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m9 18 6-6-6-6"/></svg>'
    chev_down = '<svg class="v3-acc-chev" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"/></svg>'
    flame_svg = '<svg width="15" height="15" viewBox="0 0 24 24" fill="#F59E0B" stroke="#F59E0B" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0"><path d="M8.5 14.5A2.5 2.5 0 0 0 11 12c0-1.38-.5-2-1-3-1.072-2.143-.224-4.054 2-6 .5 2.5 2 4.9 4 6.5 2 1.6 3 3.5 3 5.5a7 7 0 1 1-14 0c0-1.153.433-2.294 1-3a2.5 2.5 0 0 0 2.5 2.5z"/></svg>'
    eye_svg = '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M2.062 12.348a1 1 0 0 1 0-.696 10.75 10.75 0 0 1 19.876 0 1 1 0 0 1 0 .696 10.75 10.75 0 0 1-19.876 0"/><circle cx="12" cy="12" r="3"/></svg>'
    sparkle_svg = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#10B981" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0"><path d="M9.937 15.5A2 2 0 0 0 8.5 14.063l-6.135-1.582a.5.5 0 0 1 0-.962L8.5 9.936A2 2 0 0 0 9.937 8.5l1.582-6.135a.5.5 0 0 1 .963 0L14.063 8.5A2 2 0 0 0 15.5 9.937l6.135 1.581a.5.5 0 0 1 0 .964L15.5 14.063a2 2 0 0 0-1.437 1.437l-1.582 6.135a.5.5 0 0 1-.963 0z"/></svg>'
    zap_svg = '<svg class="v3-indigo-icon" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 14a1 1 0 0 1-.78-1.63l9.9-10.2a.5.5 0 0 1 .86.46l-1.92 6.02A1 1 0 0 0 13 10h7a1 1 0 0 1 .78 1.63l-9.9 10.2a.5.5 0 0 1-.86-.46l1.92-6.02A1 1 0 0 0 11 14z"/></svg>'
    bulb_svg = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#F59E0B" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" style="flex-shrink:0"><path d="M15 14c.2-1 .7-1.7 1.5-2.5 1-.9 1.5-2.2 1.5-3.5A6 6 0 0 0 6 8c0 1 .2 2.2 1.5 3.5.7.7 1.3 1.5 1.5 2.5"/><path d="M9 18h6"/><path d="M10 22h4"/></svg>'

    z1_parts: list[str] = []
    bc = f'<span>{html.escape(subtes)}</span>'
    if bab:
        bc += f"{chev_right}<strong>{html.escape(bab)}</strong>"
    freq_html = (
        f'<div class="v3-freq-row"><span class="v3-freq-pill">{flame_svg}'
        f'<span>Frekuensi UTBK:</span><strong>{html.escape(frek)}</strong></span></div>'
        if frek
        else ""
    )
    z1_parts.append(
        f'<div class="v3-title-block"><nav class="v3-breadcrumb" aria-label="Breadcrumb">{bc}</nav>'
        f'<h1 class="v3-h1" id="subbab-title">{html.escape(judul)}</h1>{freq_html}</div>'
    )

    # 1. Pemantik Logika (Exam Hook)
    hook = z1.get("exam_hook")
    if isinstance(hook, dict) and hook.get("pertanyaan_pemantik"):
        ans_idx = hook.get("jawaban_benar_index")
        opsi_btns = "".join(
            f'<button type="button" class="v3-opt-btn v3-inline" data-hook-opt="{i}">{render_inline_md(str(op))}</button>'
            for i, op in enumerate(hook.get("opsi_cepat") or [])
        )
        penjelasan = str(hook.get("penjelasan_kilat") or "")
        z1_parts.append(
            '<div class="v3-card v3-card-stack">'
            '<div class="v3-hook-head">'
            '<span class="v3-eyebrow"><span class="v3-dot v3-dot-pulse"></span>Pemantik Logika</span>'
            '<span class="v3-eyebrow-muted">Tebak Dulu</span></div>'
            f'<div class="v3-stim-box v3-md">{render_block_md(str(hook["pertanyaan_pemantik"]))}</div>'
            f'<div class="v3-hook-grid">{opsi_btns}</div>'
            f'<div class="v3-feedback-box" id="v3-hook-feedback" data-correct-idx="{ans_idx if ans_idx is not None else -1}">'
            '<div class="v3-feedback-title" id="v3-hook-feedback-title"></div>'
            f'<div class="v3-md">{render_block_md(penjelasan)}</div>'
            '</div></div>'
        )

    # Divider + Gambaran Garis Besar (atau Peta Topik klik-langsung untuk hitungan_padat)
    variasi_preview = [v for v in (data.get("zona_2_variasi_inti") or []) if isinstance(v, dict)]
    tabel = z1.get("tabel_garis_besar")
    konsep_raw = str(z1.get("konsep_inti_markdown") or "").strip()
    if is_hitungan_padat:
        nav_items = []
        for idx_p, vp in enumerate(variasi_preview):
            vno = int(vp.get("nomor_variasi") or (idx_p + 1))
            lbl = str(vp.get("label_singkat") or vp.get("nama_variasi") or f"Topik {vno}").strip()
            nav_items.append(
                f'<button type="button" class="v3-hp-map-btn" data-jump-var="{idx_p}">'
                f'<span class="v3-hp-map-no">{vno}</span>'
                f'<span class="v3-hp-map-lbl">{html.escape(lbl)}</span></button>'
            )
        if konsep_raw or nav_items:
            z1_parts.append(
                '<div class="v3-blue-card v3-hp-orient">'
                '<div class="v3-card-head"><h2>Peta Sub-konsep</h2></div>'
                + (f'<div class="v3-md v3-hp-orient-txt">{render_block_md(konsep_raw)}</div>' if konsep_raw else "")
                + (f'<div class="v3-hp-map-grid">{"".join(nav_items)}</div>' if nav_items else "")
                + "</div>"
            )
    elif (isinstance(tabel, dict) and tabel.get("baris")) or konsep_raw:
        z1_parts.append(
            '<div class="v3-divider"><div class="v3-divider-line"></div>'
            '<span class="v3-divider-pill">&#128216; Gambaran Garis Besar</span></div>'
        )
        if isinstance(tabel, dict) and tabel.get("baris"):
            tabel_eff = dict(tabel)
            if (
                not tabel_eff.get("catatan_atas_markdown")
                and konsep_raw
                and not konsep_raw.lstrip().startswith("#")
                and "|" not in konsep_raw
            ):
                tabel_eff["catatan_atas_markdown"] = konsep_raw
            z1_parts.append(_render_v3_table(tabel_eff))
        else:
            z1_parts.append(
                '<div class="v3-blue-card">'
                '<div class="v3-card-head"><span aria-hidden="true">&#128216;</span><h2>Gambaran Garis Besar</h2></div>'
                f'<div class="v3-md">{render_block_md(konsep_raw)}</div></div>'
            )

    if z1.get("visual"):
        vis_html = render_visual(z1["visual"])
        if vis_html:
            z1_parts.append(f'<div class="v3-card">{vis_html}</div>')

    # List Lengkap Materi (untuk hitungan_padat dipindah ke bawah setelah latihan sebagai review H-7)
    dml = z1.get("detail_materi_lengkap")
    dml_html = ""
    if isinstance(dml, dict) and dml.get("kelompok"):
        dml_html = _render_v3_materi_lengkap(dml)
        if dml_html and not is_hitungan_padat:
            z1_parts.append(dml_html)

    # Wacana Utama Bersama (opsional)
    stim_utama = str(z1.get("stimulus_utama_bersama") or "").strip()
    if stim_utama:
        z1_parts.append(render_passage_drawer(stim_utama))

    # Radar Jebakan UTBK
    jebakan = z1.get("radar_jebakan_utbk") or []
    if isinstance(jebakan, list) and jebakan:
        traps_html = "".join(
            f'<li><span class="v3-trap-num">{idx:02d}</span>'
            f'<div class="v3-trap-text v3-inline">{render_inline_md(str(t))}</div></li>'
            for idx, t in enumerate(jebakan, start=1)
        )
        z1_parts.append(
            '<div class="v3-amber-card">'
            '<div class="v3-card-head"><span aria-hidden="true">&#9888;&#65039;</span><h2>Radar Jebakan UTBK</h2></div>'
            f'<ol class="v3-trap-list">{traps_html}</ol></div>'
        )

    sections = [f'<section class="v3-zone" aria-labelledby="subbab-title">{"".join(z1_parts)}</section>']

    # Zona 2 — Variasi Pola Soal
    variasi_list = [v for v in (data.get("zona_2_variasi_inti") or []) if isinstance(v, dict)]
    if variasi_list:
        if is_hitungan_padat:
            sections.append(
                '<div class="v3-divider"><div class="v3-divider-line solid"></div>'
                '<span class="v3-divider-pill zone">Sub-konsep Inti</span></div>'
            )
        else:
            sections.append(
                '<div class="v3-divider"><div class="v3-divider-line solid"></div>'
                '<span class="v3-divider-pill zone">Zona 2 &bull; Variasi Pola Soal</span></div>'
            )
        cats = [str(v.get("kategori_variasi") or "Variasi").strip() for v in variasi_list]
        has_split = len(set(cats)) > 1 and any(
            int(v.get("nomor_variasi") or (i + 1)) >= 6 for i, v in enumerate(variasi_list)
        )

        if has_split:
            b1 = [(v, i) for i, v in enumerate(variasi_list) if int(v.get("nomor_variasi") or (i + 1)) <= 5]
            b2 = [(v, i) for i, v in enumerate(variasi_list) if int(v.get("nomor_variasi") or (i + 1)) >= 6]
            nav_rows = []
            if b1:
                p1 = "".join(
                    f'<button type="button" class="v3-tab-btn{" active" if i == 0 else ""}" role="tab" '
                    f'aria-selected="{"true" if i == 0 else "false"}" data-var-idx="{i}">'
                    f'<span class="v3-tab-dot"></span><span>V{html.escape(str(v.get("nomor_variasi") or (i + 1)))}</span></button>'
                    for v, i in b1
                )
                nav_rows.append(
                    '<div class="v3-var-nav-row"><div class="v3-var-row-lbl"><strong>Bagian 1</strong><span>Umum</span></div>'
                    f'<div class="v3-var-grid" role="tablist" aria-label="Bagian 1 Variasi Umum">{p1}</div></div>'
                )
            if b2:
                p2 = "".join(
                    f'<button type="button" class="v3-tab-btn is-tricky{" active" if i == 0 else ""}" role="tab" '
                    f'aria-selected="{"true" if i == 0 else "false"}" data-var-idx="{i}">'
                    f'<span class="v3-tab-dot"></span><span>V{html.escape(str(v.get("nomor_variasi") or (i + 1)))}</span></button>'
                    for v, i in b2
                )
                nav_rows.append(
                    '<div class="v3-var-nav-row"><div class="v3-var-row-lbl is-rose"><strong>Bagian 2</strong><span>Sulit</span></div>'
                    f'<div class="v3-var-grid" role="tablist" aria-label="Bagian 2 Variasi Sulit">{p2}</div></div>'
                )
            nav_html = f'<div class="v3-var-nav">{"".join(nav_rows)}</div>'
        else:
            pills = "".join(
                f'<button type="button" class="v3-tab-btn{" active" if i == 0 else ""}" role="tab" '
                f'aria-selected="{"true" if i == 0 else "false"}" data-var-idx="{i}">'
                f'<span class="v3-tab-dot"></span><span>V{html.escape(str(v.get("nomor_variasi") or (i + 1)))}</span></button>'
                for i, v in enumerate(variasi_list)
            )
            nav_html = f'<div class="v3-var-nav"><div class="v3-var-grid single" role="tablist" aria-label="Daftar Variasi">{pills}</div></div>'

        panels_html: list[str] = []
        for i, v in enumerate(variasi_list):
            if is_hitungan_padat:
                panels_html.append(_render_hp_panel(v, i, sparkle_svg))
                continue
            no = int(v.get("nomor_variasi") or (i + 1))
            is_tricky = has_split and no >= 6
            nama = str(v.get("nama_variasi") or f"Variasi {no}")
            stim = str(v.get("stimulus_mini") or "")
            tebak = v.get("tebak_cepat") if isinstance(v.get("tebak_cepat"), dict) else {}
            opsi_tc = tebak.get("opsi") if isinstance(tebak.get("opsi"), list) else []
            ans_idx = tebak.get("jawaban_benar_index")
            bedah = str(v.get("bedah_pola_markdown") or "")
            kunci = str(v.get("kunci_pembeda") or "")

            tag_cls = "v3-tag rose" if is_tricky else "v3-tag"
            cat_badge = (
                f'<span class="v3-tag {"amber" if is_tricky else "blue"}">{"Bagian 2 &bull; Sulit" if is_tricky else "Bagian 1 &bull; Umum"}</span>'
                if has_split
                else ""
            )
            vis_v = render_visual(v.get("visual"))
            tc_block = ""
            if opsi_tc:
                tc_q = str(tebak.get("pertanyaan") or "").strip()
                tc_q_html = f'<div class="v3-md" style="font-weight:600">{render_block_md(tc_q)}</div>' if tc_q else ""
                tc_btns = "".join(
                    f'<button type="button" class="v3-opt-btn v3-inline" data-tc-opt="{oi}">{render_inline_md(str(op))}</button>'
                    for oi, op in enumerate(opsi_tc)
                )
                tc_block = (
                    '<div class="v3-tc-wrap">'
                    '<div class="v3-tc-head">'
                    f'<span class="v3-eyebrow"><span class="v3-dot {"v3-dot-rose" if is_tricky else "v3-dot-sky"}"></span>Tebak Cepat</span>'
                    '<span class="v3-status-pill"></span></div>'
                    f'{tc_q_html}'
                    f'<div class="v3-tc-list">{tc_btns}</div>'
                    f'<button type="button" class="v3-reveal-link" data-reveal-var="{i}">{eye_svg}<span>Lihat pembahasan langsung</span></button>'
                    '</div>'
                )
            else:
                tc_block = (
                    f'<button type="button" class="v3-nav-btn" style="align-self:flex-start" data-reveal-var="{i}">'
                    f'{eye_svg}<span>Lihat pembahasan</span></button>'
                )

            diff_html = render_diff_cards(v.get("kontras_salah_benar"))
            bedah_html = (
                '<div class="v3-bedah-block"><h4 class="v3-bedah-h4">Bedah Pola &amp; Pembahasan</h4>'
                f'<div class="v3-md">{render_block_md(bedah)}</div></div>'
                if bedah
                else ""
            )
            kunci_html = (
                f'<div class="v3-kunci-card"><div class="v3-kunci-head">{sparkle_svg}'
                '<span>Kunci Pembeda &amp; Jebakan:</span></div>'
                f'<div class="v3-md">{render_block_md(kunci)}</div></div>'
                if kunci
                else ""
            )
            panels_html.append(
                f'<div class="v3-var-panel{" active" if i == 0 else ""}" role="tabpanel" '
                f'data-var-idx="{i}" data-correct-idx="{ans_idx if ans_idx is not None else -1}">'
                '<div class="v3-var-panel-head">'
                f'<div class="v3-badge-row"><span class="{tag_cls}">Variasi {no}</span>{cat_badge}</div>'
                f'<h3 class="v3-var-title v3-inline">{render_inline_md(nama)}</h3></div>'
                + (f'<blockquote class="v3-quote v3-md">{render_block_md(stim)}</blockquote>' if stim else "")
                + (f'<div class="v3-svg-wrap">{vis_v}</div>' if vis_v else "")
                + tc_block
                + f'<div class="v3-var-explain">{diff_html}{bedah_html}{kunci_html}</div>'
                '</div>'
            )

        z2_heading = (
            f"Eksplorasi {len(variasi_list)} Sub-konsep"
            if is_hitungan_padat
            else f"Eksplorasi {len(variasi_list)} Variasi Pola Soal"
        )
        z2_parts = [
            '<div class="v3-z2-head">'
            f'<h2 id="zona2-title">{z2_heading}</h2>'
            f'<span class="v3-count-pill" id="v3-read-count">0/{len(variasi_list)} Selesai</span></div>',
            nav_html,
            f'<div class="v3-var-card" id="v3-var-card">{"".join(panels_html)}'
            '<div class="v3-var-footer">'
            f'<button type="button" class="v3-nav-btn" id="v3-prev-var">{chev_left}<span>Sebelumnya</span></button>'
            f'<span class="v3-var-counter" id="v3-var-counter">1 / {len(variasi_list)}</span>'
            f'<button type="button" class="v3-nav-btn primary" id="v3-next-var"><span>Berikutnya</span>{chev_right_btn}</button>'
            '</div></div>',
        ]
        kontras = str(data.get("ringkasan_kontras_cepat_markdown") or "").strip()
        if kontras:
            z2_parts.append(
                f'<div class="v3-indigo-card"><div class="v3-indigo-head">{zap_svg}<h3>Kesimpulan Cepat</h3></div>'
                f'<div class="v3-md">{_render_nested_md(kontras)}</div></div>'
            )
        sections.append(f'<section class="v3-zone" aria-labelledby="zona2-title">{"".join(z2_parts)}</section>')

    # Zona 3 — Uji Pemahaman
    soal_list = [s for s in (data.get("zona_3_uji_pemahaman") or []) if isinstance(s, dict)]
    if soal_list:
        if is_hitungan_padat:
            sections.append(
                '<div class="v3-divider"><div class="v3-divider-line solid"></div>'
                '<span class="v3-divider-pill zone">Uji Campuran</span></div>'
            )
        else:
            sections.append(
                '<div class="v3-divider"><div class="v3-divider-line solid"></div>'
                '<span class="v3-divider-pill zone">Zona 3 &bull; Uji Pemahaman</span></div>'
            )
        soal_cards = []
        for idx, s in enumerate(soal_list, start=1):
            no = s.get("nomor_soal") or idx
            tipe_raw = str(s.get("tipe_soal_utbk") or "PG 5 Opsi").strip()
            tipe_labels = {
                "PG_5": "PG 5 Opsi",
                "KUANTITAS_PQ": "Kuantitas P vs Q",
                "KECUKUPAN_DATA": "Kecukupan Data",
                "PERNYATAAN_1234": "Pernyataan (1)(2)(3)(4)",
                "ISIAN_SINGKAT": "Isian Singkat",
                "BENAR_SALAH_TABEL": "Benar / Salah",
            }
            tipe = tipe_labels.get(tipe_raw.upper(), tipe_raw)
            pertanyaan = str(s.get("pertanyaan_markdown") or "")
            opsi = s.get("opsi_jawaban") if isinstance(s.get("opsi_jawaban"), list) else []
            kunci_raw = str(s.get("kunci_jawaban") or "").strip()
            is_isian = tipe_raw.upper() == "ISIAN_SINGKAT" or len(opsi) == 0
            kunci = kunci_raw if is_isian else kunci_raw.upper()
            bedah = DUP_KUNCI_RE.sub("", str(s.get("bedah_cepat_markdown") or "")).strip()

            opts_html = []
            if is_isian:
                petunjuk = str(s.get("petunjuk_format_isian") or "").strip()
                if petunjuk:
                    opts_html.append(f'<div class="v3-isian-hint">{html.escape(petunjuk)}</div>')
                opts_html.append(
                    '<div class="v3-isian-row">'
                    '<input type="text" class="v3-isian-input" data-isian-input '
                    'placeholder="Ketik jawabanmu di sini..." autocomplete="off" spellcheck="false" />'
                    '<button type="button" class="v3-isian-btn" data-isian-submit>Cek</button>'
                    '</div>'
                    '<div class="v3-isian-fb" data-isian-fb></div>'
                )
            else:
                for oi, raw_op in enumerate(opsi):
                    op_str = str(raw_op)
                    m = re.match(r"^([A-Ea-e])\.\s*(.*)", op_str, re.DOTALL)
                    op_key = m.group(1).upper() if m else chr(65 + oi)
                    clean_txt = m.group(2) if m else op_str
                    opts_html.append(
                        f'<button type="button" class="v3-quiz-opt" data-quiz-key="{html.escape(op_key)}">'
                        f'<span class="v3-quiz-badge">{html.escape(op_key)}</span>'
                        f'<span class="v3-quiz-text v3-inline">{render_inline_md(clean_txt)}</span></button>'
                    )

            acc_html = ""
            if bedah:
                acc_html = (
                    '<div>'
                    f'<button type="button" class="v3-acc-btn" aria-expanded="false">'
                    f'<span class="v3-acc-left">{bulb_svg}<span>Pembahasan &amp; Analisis Pengecoh</span></span>{chev_down}</button>'
                    '<div class="v3-acc-body">'
                    f'<div class="v3-kunci-line">Kunci Jawaban: <span>{html.escape(kunci)}</span></div>'
                    f'<div class="v3-md">{render_block_md(bedah)}</div></div></div>'
                )

            vis_s = render_visual(s.get("visual"))
            soal_cards.append(
                f'<div class="v3-card v3-card-stack v3-soal-card" data-soal-no="{html.escape(str(no))}" data-kunci="{html.escape(kunci)}">'
                '<div class="v3-soal-head">'
                f'<div class="v3-badge-row"><span class="v3-tag slate">Soal {html.escape(str(no))}</span>'
                + (f'<span class="v3-tag blue">{html.escape(tipe)}</span>' if tipe else "")
                + '</div><span class="v3-status-pill"></span></div>'
                + (f'<div class="v3-svg-wrap">{vis_s}</div>' if vis_s else "")
                + f'<div class="v3-md">{render_block_md(pertanyaan)}</div>'
                + f'<div class="v3-soal-opts">{"".join(opts_html)}</div>'
                + acc_html
                + '</div>'
            )

        if is_hitungan_padat:
            z3_head_html = (
                '<div class="v3-z3-head"><span class="v3-eyebrow-muted" style="text-transform:uppercase;letter-spacing:.05em;font-weight:700;">Lintas Sub-konsep</span>'
                f'<h2 id="zona3-title">Uji Campuran ({len(soal_list)} Soal)</h2></div>'
            )
        else:
            z3_head_html = (
                '<div class="v3-z3-head"><span class="v3-eyebrow-muted" style="text-transform:uppercase;letter-spacing:.05em;font-weight:700;">Zona 3 &bull; Active Recall</span>'
                f'<h2 id="zona3-title">Uji Pemahaman ({len(soal_list)} Soal Sulit &mdash; 5 Opsi UTBK)</h2></div>'
            )
        sections.append(
            '<section class="v3-zone" aria-labelledby="zona3-title">'
            + z3_head_html
            + "".join(soal_cards)
            + '</section>'
        )

    if is_hitungan_padat and dml_html:
        sections.append(f'<section class="v3-zone" aria-label="Kartu Rumus Cepat">{dml_html}</section>')

    return judul, "\n".join(sections), len(variasi_list), len(soal_list)


def wrap_preview_v3_html(
    title: str,
    body_html: str,
    source_rel: str,
    kode_subbab: str,
    total_tabs: int,
    total_soal: int,
) -> str:
    now_str = datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB")
    kode_disp = html.escape((kode_subbab or "MODUL").upper())
    title_esc = html.escape(title)
    chev_left = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="m15 18-6-6 6-6"/></svg>'
    sun_svg = '<svg class="v3-icon-sun" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="4"/><path d="M12 2v2"/><path d="M12 20v2"/><path d="m4.93 4.93 1.41 1.41"/><path d="m17.66 17.66 1.41 1.41"/><path d="M2 12h2"/><path d="M20 12h2"/><path d="m6.34 17.66-1.41 1.41"/><path d="m19.07 4.93-1.41 1.41"/></svg>'
    moon_svg = '<svg class="v3-icon-moon" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3a6 6 0 0 0 9 9 9 9 0 1 1-9-9Z"/></svg>'
    return f"""<!doctype html>
<html lang="id" class="dark">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="robots" content="noindex, nofollow" />
  <title>{title_esc} — Preview UTBK</title>
  <style>{PREVIEW_V3_DAAE53D_CSS}</style>
  <style id="v3-ref-sync">
    .v3-ref-box {{
      border: 1.5px solid var(--ref-accent, #0EA5E9);
      border-left: 4px solid var(--ref-accent, #0EA5E9);
      background: #F8FAFC;
      box-shadow: 0 3px 12px rgba(15, 23, 42, 0.08);
      transition: border-color 0.2s ease, box-shadow 0.2s ease, background-color 0.2s ease;
    }}
    html.dark .v3-ref-box {{
      border-color: rgba(56, 189, 248, 0.55);
      border-left: 4px solid var(--ref-accent, #38BDF8);
      background: #132038;
      box-shadow: 0 4px 16px rgba(2, 6, 23, 0.5), inset 0 1px 0 rgba(148, 163, 184, 0.14);
    }}
    .v3-ref-box > summary {{
      background: linear-gradient(90deg, rgba(14, 165, 233, 0.12) 0%, rgba(248, 250, 252, 0.96) 100%);
      padding: 13px 14px;
    }}
    html.dark .v3-ref-box > summary {{
      background: linear-gradient(90deg, rgba(56, 189, 248, 0.22) 0%, rgba(23, 37, 64, 0.95) 100%);
    }}
    .v3-ref-box > summary:hover {{
      filter: brightness(1.06);
    }}
    .v3-ref-title {{
      color: #0F172A;
      font-weight: 800;
    }}
    html.dark .v3-ref-title {{
      color: #F8FAFC;
      font-weight: 800;
    }}
    .v3-ref-count {{
      background: rgba(14, 165, 233, 0.14);
      color: #0369A1;
      border: 1px solid rgba(14, 165, 233, 0.35);
      font-weight: 700;
      padding: 2px 8px;
      border-radius: 999px;
    }}
    html.dark .v3-ref-count {{
      background: rgba(56, 189, 248, 0.2);
      color: #BAE6FD;
      border: 1px solid rgba(56, 189, 248, 0.42);
    }}
    .v3-ref-chev {{
      color: var(--ref-accent, #38BDF8);
      opacity: 1;
    }}
    details.v3-ref-box[open] {{
      border: 1.5px solid var(--border-strong);
      border-left: 1.5px solid var(--border-strong);
      box-shadow: 0 8px 22px rgba(15, 23, 42, 0.14);
    }}
    html.dark details.v3-ref-box[open] {{
      border: 1.5px solid #334155;
      border-left: 1.5px solid #334155;
      box-shadow: 0 8px 24px rgba(2, 6, 23, 0.65);
    }}
    .v3-ref-body {{
      overflow: hidden;
      transition: height 0.3s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.24s ease, padding 0.3s cubic-bezier(0.22, 1, 0.36, 1);
    }}
    .v3-ref-affix {{
      display: inline-block;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: calc(12.5px * var(--font-scale));
      font-weight: 800;
      color: var(--ref-badge-fg);
      background: var(--ref-badge-bg);
      border: 1px solid var(--ref-accent);
      border-radius: 6px;
      padding: 2px 7px;
      margin-bottom: 5px;
      line-height: 1.3;
    }}
    .v3-ref-desc {{
      margin-top: 6px;
      font-size: calc(13px * var(--font-scale));
      font-weight: 700;
      color: #0F172A;
      background: rgba(250, 204, 21, 0.24);
      border-left: 3px solid #D97706;
      border-radius: 6px;
      padding: 5px 8px;
      line-height: 1.45;
    }}
    html.dark .v3-ref-desc {{
      color: #FEF3C7;
      background: rgba(245, 158, 11, 0.16);
      border-left-color: #FBBF24;
    }}
    .v3-ref-close-wrap {{
      margin-top: 12px;
      padding-top: 10px;
      border-top: 1px solid var(--border);
      display: flex;
      justify-content: center;
    }}
    .v3-ref-close-btn {{
      appearance: none;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      width: 100%;
      padding: 9px 14px;
      border-radius: 10px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text-strong);
      font-size: calc(13.5px * var(--font-scale));
      font-weight: 700;
      transition: background-color 0.15s ease, transform 0.1s ease;
    }}
    html.dark .v3-ref-close-btn {{
      background: #17243D;
      border-color: #334155;
      color: #E2E8F0;
    }}
    .v3-ref-close-btn:hover {{ background: var(--surface-alt); }}
    html.dark .v3-ref-close-btn:hover {{ background: #1E2E4C; }}
    .v3-ref-close-btn:active {{ transform: scale(0.985); }}
    .v3-baku-wrap {{
      overflow-x: auto;
      -webkit-overflow-scrolling: touch;
    }}
    .v3-table.v3-baku-table {{
      min-width: 100%;
      width: max-content;
      table-layout: auto;
      border-collapse: collapse;
    }}
    .v3-table.v3-baku-table th,
    .v3-table.v3-baku-table td {{
      padding: 5px 9px;
      font-size: calc(13px * var(--font-scale));
      line-height: 1.32;
      white-space: nowrap;
      vertical-align: middle;
    }}
    .v3-table.v3-baku-table th {{
      padding: 6px 9px;
      font-size: calc(12px * var(--font-scale));
      letter-spacing: 0.01em;
    }}
    .v3-table.v3-baku-table th.v3-baku-th-ok {{
      color: #047857;
      border-right: 1px solid rgba(148, 163, 184, 0.28);
    }}
    html.dark .v3-table.v3-baku-table th.v3-baku-th-ok {{
      color: #6EE7B7;
      border-right-color: rgba(148, 163, 184, 0.2);
    }}
    .v3-table.v3-baku-table th.v3-baku-th-err {{
      color: #B91C1C;
    }}
    html.dark .v3-table.v3-baku-table th.v3-baku-th-err {{
      color: #FCA5A5;
    }}
    .v3-baku-ok {{
      font-weight: 700;
      color: #047857;
      border-right: 1px solid rgba(148, 163, 184, 0.25);
    }}
    html.dark .v3-baku-ok {{
      color: #6EE7B7;
      border-right-color: rgba(148, 163, 184, 0.16);
    }}
    .v3-baku-err {{
      color: #B91C1C;
    }}
    html.dark .v3-baku-err {{ color: #FCA5A5; }}
    .v3-table.v3-baku-table .v3-pair-end {{
      border-right: 3px solid #64748B;
      padding-right: 12px;
    }}
    html.dark .v3-table.v3-baku-table .v3-pair-end {{
      border-right: 3px solid #475569;
      box-shadow: inset -1px 0 0 rgba(56, 189, 248, 0.35);
    }}
    .v3-table.v3-baku-table .v3-pair-start {{
      padding-left: 12px;
    }}
    .v3-table.v3-pair-list-table {{
      min-width: 0;
      width: 100%;
      max-width: 100%;
      table-layout: fixed;
    }}
    .v3-table.v3-pair-list-table th,
    .v3-table.v3-pair-list-table td {{
      padding: 8px 9px;
      font-size: calc(13px * var(--font-scale));
      line-height: 1.45;
      white-space: normal;
      overflow-wrap: break-word;
      word-break: break-word;
      vertical-align: top;
    }}
    .v3-table.v3-pair-list-table tbody tr:nth-child(even) {{
      background: rgba(148, 163, 184, 0.06);
    }}
    html.dark .v3-table.v3-pair-list-table tbody tr:nth-child(even) {{
      background: rgba(56, 189, 248, 0.05);
    }}
    .v3-table.v3-pair-list-table td.v3-pair-key {{
      font-weight: 700;
      color: var(--text-strong);
      border-right: 1px solid rgba(148, 163, 184, 0.24);
    }}
    .v3-table.v3-pair-list-table td.v3-pair-val {{
      color: var(--text-main);
    }}
    .v3-isian-hint {{
      font-size: calc(12.5px * var(--font-scale));
      color: var(--text-muted);
      margin-bottom: 8px;
      font-style: italic;
    }}
    .v3-isian-row {{
      display: flex;
      gap: 8px;
      align-items: stretch;
    }}
    .v3-isian-input {{
      flex: 1 1 auto;
      min-width: 0;
      padding: 10px 12px;
      border-radius: 10px;
      border: 1.5px solid var(--border-strong);
      background: var(--surface-alt);
      color: var(--text-strong);
      font-size: calc(14.5px * var(--font-scale));
      font-weight: 600;
      outline: none;
      transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }}
    .v3-isian-input:focus {{
      border-color: var(--accent);
      box-shadow: 0 0 0 3px rgba(56, 189, 248, 0.18);
    }}
    .v3-isian-input.is-correct {{
      border-color: #10B981;
      background: rgba(16, 185, 129, 0.1);
    }}
    .v3-isian-input.is-wrong {{
      border-color: #EF4444;
      background: rgba(239, 68, 68, 0.1);
    }}
    .v3-isian-btn {{
      flex-shrink: 0;
      padding: 10px 16px;
      border-radius: 10px;
      border: none;
      background: var(--accent);
      color: #0B1120;
      font-size: calc(13.5px * var(--font-scale));
      font-weight: 800;
      cursor: pointer;
      transition: opacity 0.15s ease, transform 0.1s ease;
    }}
    .v3-isian-btn:hover {{ opacity: 0.92; }}
    .v3-isian-btn:active {{ transform: scale(0.98); }}
    .v3-isian-fb {{
      display: none;
      margin-top: 8px;
      padding: 8px 11px;
      border-radius: 9px;
      font-size: calc(13.5px * var(--font-scale));
      font-weight: 700;
    }}
    .v3-isian-fb.show {{ display: block; }}
    .v3-isian-fb.is-ok {{
      background: rgba(16, 185, 129, 0.14);
      color: #047857;
      border: 1px solid rgba(16, 185, 129, 0.35);
    }}
    html.dark .v3-isian-fb.is-ok {{ color: #6EE7B7; }}
    .v3-isian-fb.is-bad {{
      background: rgba(239, 68, 68, 0.14);
      color: #B91C1C;
      border: 1px solid rgba(239, 68, 68, 0.35);
    }}
    html.dark .v3-isian-fb.is-bad {{ color: #FCA5A5; }}
    .v3-isian-fb.is-warn {{
      background: rgba(245, 158, 11, 0.14);
      color: #B45309;
      border: 1px solid rgba(245, 158, 11, 0.35);
    }}
    html.dark .v3-isian-fb.is-warn {{ color: #FCD34D; }}
    .v3-hp-orient-txt {{ margin-bottom: 10px; }}
    .v3-hp-map-grid {{
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 7px;
    }}
    .v3-hp-map-btn {{
      appearance: none;
      cursor: pointer;
      display: flex;
      align-items: center;
      gap: 7px;
      text-align: left;
      padding: 8px 9px;
      border-radius: 10px;
      border: 1px solid var(--border-strong);
      background: var(--surface);
      color: var(--text-strong);
      font-size: calc(12.5px * var(--font-scale));
      font-weight: 700;
      line-height: 1.28;
      min-width: 0;
      transition: border-color 0.15s ease, transform 0.1s ease;
    }}
    html.dark .v3-hp-map-btn {{
      background: #132038;
      border-color: rgba(56, 189, 248, 0.28);
      color: #E2E8F0;
    }}
    .v3-hp-map-btn:hover {{ border-color: var(--accent); }}
    .v3-hp-map-btn:active {{ transform: scale(0.985); }}
    .v3-hp-map-no {{
      flex-shrink: 0;
      width: 22px;
      height: 22px;
      border-radius: 999px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      background: rgba(56, 189, 248, 0.16);
      color: #0369A1;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 0.9em;
      font-weight: 800;
    }}
    html.dark .v3-hp-map-no {{
      background: rgba(56, 189, 248, 0.22);
      color: #7DD3FC;
    }}
    .v3-hp-map-lbl {{
      overflow-wrap: break-word;
      min-width: 0;
    }}
    .v3-hp-panel {{ display: none; flex-direction: column; gap: 11px; }}
    .v3-hp-panel.active {{ display: flex; }}
    .v3-hp-block {{
      border: 1px solid var(--border-strong);
      border-radius: 12px;
      padding: 11px;
      background: var(--surface-alt);
      display: flex;
      flex-direction: column;
      gap: 8px;
      min-width: 0;
    }}
    html.dark .v3-hp-block {{
      background: #0F172A;
      border-color: #1E293B;
    }}
    .v3-hp-block.is-rule {{
      border-color: rgba(14, 165, 233, 0.45);
      background: rgba(14, 165, 233, 0.05);
    }}
    html.dark .v3-hp-block.is-rule {{
      border-color: rgba(56, 189, 248, 0.35);
      background: rgba(14, 116, 144, 0.11);
    }}
    .v3-hp-block.is-utbk {{
      border-color: rgba(245, 158, 11, 0.42);
    }}
    html.dark .v3-hp-block.is-utbk {{
      border-color: rgba(251, 191, 36, 0.3);
    }}
    .v3-hp-block-head {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 7px;
    }}
    .v3-hp-step-pill {{
      display: inline-block;
      padding: 2px 8px;
      border-radius: 999px;
      font-size: calc(11px * var(--font-scale));
      font-weight: 800;
      letter-spacing: 0.02em;
      background: rgba(148, 163, 184, 0.2);
      color: var(--text-strong);
    }}
    .v3-hp-step-pill.is-blue {{
      background: rgba(14, 165, 233, 0.18);
      color: #0369A1;
    }}
    html.dark .v3-hp-step-pill.is-blue {{
      background: rgba(56, 189, 248, 0.2);
      color: #7DD3FC;
    }}
    .v3-hp-step-pill.is-green {{
      background: rgba(16, 185, 129, 0.18);
      color: #047857;
    }}
    html.dark .v3-hp-step-pill.is-green {{
      background: rgba(34, 197, 94, 0.2);
      color: #4ADE80;
    }}
    .v3-hp-block-title {{
      font-size: calc(13.5px * var(--font-scale));
      font-weight: 800;
      color: var(--text-strong);
    }}
    .v3-hp-formula {{
      overflow-x: auto;
      max-width: 100%;
      padding: 8px 10px;
      border-radius: 9px;
      background: var(--surface);
      border: 1px solid var(--border);
      text-align: center;
      font-size: calc(14px * var(--font-scale));
    }}
    html.dark .v3-hp-formula {{
      background: #0B1120;
      border-color: #1E293B;
    }}
    .v3-hp-rule-text {{ font-size: calc(13.5px * var(--font-scale)); line-height: 1.55; }}
    .v3-hp-cond, .v3-hp-mini, .v3-hp-wrong {{
      font-size: calc(12.8px * var(--font-scale));
      line-height: 1.48;
      padding: 6px 9px;
      border-radius: 8px;
      border-left: 3px solid var(--border-strong);
      background: var(--surface);
    }}
    html.dark .v3-hp-cond {{ background: rgba(15, 23, 42, 0.85); border-left-color: #64748B; }}
    .v3-hp-mini {{ border-left-color: #10B981; background: rgba(16, 185, 129, 0.08); }}
    html.dark .v3-hp-mini {{ background: rgba(20, 83, 45, 0.22); border-left-color: #22C55E; }}
    .v3-hp-wrong {{ border-left-color: #EF4444; background: rgba(239, 68, 68, 0.08); }}
    html.dark .v3-hp-wrong {{ background: rgba(127, 29, 29, 0.24); border-left-color: #EF4444; }}
    .v3-hp-tag-lbl {{ font-weight: 800; color: var(--text-strong); }}
    .v3-hp-tag-lbl.is-ok {{ color: #047857; }}
    html.dark .v3-hp-tag-lbl.is-ok {{ color: #4ADE80; }}
    .v3-hp-tag-lbl.is-err {{ color: #B91C1C; }}
    html.dark .v3-hp-tag-lbl.is-err {{ color: #FCA5A5; }}
    .v3-hp-soal {{
      font-size: calc(13.8px * var(--font-scale));
      line-height: 1.55;
      color: var(--text-strong);
    }}
    .v3-hp-steps {{ display: flex; flex-direction: column; gap: 6px; }}
    .v3-hp-step {{
      display: flex;
      align-items: flex-start;
      gap: 8px;
      padding: 7px 9px;
      border-radius: 9px;
      background: var(--surface);
      border: 1px solid var(--border);
      min-width: 0;
    }}
    html.dark .v3-hp-step {{ background: #0B1120; border-color: #1E293B; }}
    .v3-hp-step-no {{
      flex-shrink: 0;
      width: 20px;
      height: 20px;
      margin-top: 1px;
      border-radius: 999px;
      background: rgba(148, 163, 184, 0.2);
      color: var(--text-strong);
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 11px;
      font-weight: 800;
      display: inline-flex;
      align-items: center;
      justify-content: center;
    }}
    .v3-hp-step-body {{ flex: 1 1 auto; min-width: 0; }}
    .v3-hp-step-math {{
      overflow-x: auto;
      max-width: 100%;
      font-size: calc(13.6px * var(--font-scale));
      color: var(--text-strong);
    }}
    .v3-hp-step-why {{
      margin-top: 2px;
      font-size: calc(12px * var(--font-scale));
      color: var(--text-muted);
      line-height: 1.38;
    }}
    .v3-hp-result {{
      padding: 7px 10px;
      border-radius: 8px;
      background: rgba(16, 185, 129, 0.12);
      border: 1px solid rgba(16, 185, 129, 0.32);
      font-size: calc(13.4px * var(--font-scale));
      font-weight: 700;
      color: #065F46;
    }}
    html.dark .v3-hp-result {{ color: #6EE7B7; }}
    .v3-hp-res-lbl {{ font-weight: 800; }}
    .v3-hp-taktis {{
      padding: 8px 10px;
      border-radius: 9px;
      border-left: 3px solid #F59E0B;
      background: rgba(245, 158, 11, 0.1);
      font-size: calc(12.8px * var(--font-scale));
      line-height: 1.48;
    }}
    html.dark .v3-hp-taktis {{
      background: rgba(245, 158, 11, 0.12);
      border-left-color: #FBBF24;
    }}
    .v3-hp-taktis-head {{
      font-weight: 800;
      color: #B45309;
      margin-bottom: 3px;
    }}
    html.dark .v3-hp-taktis-head {{ color: #FCD34D; }}
    .v3-hp-taktis-cond {{ font-weight: 600; color: var(--text-muted); }}
    .v3-hp-cek {{
      border: 1.5px solid rgba(16, 185, 129, 0.38);
      border-radius: 12px;
      padding: 11px;
      background: rgba(16, 185, 129, 0.04);
      display: flex;
      flex-direction: column;
      gap: 8px;
    }}
    html.dark .v3-hp-cek {{
      background: rgba(20, 83, 45, 0.14);
      border-color: rgba(34, 197, 94, 0.36);
    }}
    .v3-hp-cek-head {{
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}
    .v3-hp-cek-fb {{
      display: none;
      padding: 9px 10px;
      border-radius: 9px;
      background: var(--surface);
      border: 1px solid var(--border-strong);
      font-size: calc(13px * var(--font-scale));
      line-height: 1.5;
    }}
    html.dark .v3-hp-cek-fb {{ background: #0B1120; }}
    .v3-hp-cek-fb.open {{ display: block; }}
  </style>{KATEX_HEAD}
</head>
<body>
  <div id="v3-state" data-total-tabs="{total_tabs}" data-total-soal="{total_soal}" hidden></div>
  <header class="v3-header">
    <div class="v3-header-inner">
      <div class="v3-header-left">
        <a href="index.html" class="v3-back-btn" aria-label="Kembali ke Daftar Preview" title="Kembali ke Daftar Preview">{chev_left}<span class="v3-back-label">Preview</span></a>
        <span class="v3-kode-pill">{kode_disp}</span>
        <span class="v3-header-title">{title_esc}</span>
      </div>
      <div class="v3-header-right">
        <div class="v3-progress-wrap">
          <span class="v3-progress-pct" id="v3-progress-pct">10%</span>
          <div class="v3-progress-track"><div class="v3-progress-fill" id="v3-progress-fill" style="width:10%"></div></div>
        </div>
        <div class="v3-font-ctrl" aria-label="Ukuran teks">
          <button type="button" id="v3-font-dec" aria-label="Perkecil Ukuran Teks">A-</button>
          <button type="button" id="v3-font-reset" aria-label="Reset Ukuran Normal">100%</button>
          <button type="button" id="v3-font-inc" aria-label="Perbesar Ukuran Teks">A+</button>
        </div>
        <button type="button" class="v3-theme-btn" id="v3-theme-btn" aria-label="Ganti tema terang/gelap">{sun_svg}{moon_svg}</button>
      </div>
    </div>
  </header>
  <main class="v3-main">
    <article class="v3-article">
      {body_html}
      <footer class="v3-page-footer">
        <a href="index.html" class="v3-back-footer">{chev_left}<span>Kembali ke Daftar Preview</span></a>
        <span class="v3-meta-foot">{html.escape(source_rel)} &middot; {now_str}</span>
      </footer>
    </article>
  </main>
  {PREVIEW_V3_DAAE53D_JS}
  <script id="v3-ref-sync-js">
    (function () {{
      document.querySelectorAll('.v3-ref-box').forEach((box) => {{
        const summary = box.querySelector(':scope > summary');
        const body = box.querySelector(':scope > .v3-ref-body');
        if (!summary || !body) return;
        const closeBtn = body.querySelector('.v3-ref-close-btn');
        let animTimer = null;
        let isAnimating = false;
        function clearAnim() {{
          if (animTimer) {{ clearTimeout(animTimer); animTimer = null; }}
        }}
        function openBox() {{
          if (isAnimating || box.open) return;
          isAnimating = true;
          clearAnim();
          box.open = true;
          body.style.height = '0px';
          body.style.opacity = '0';
          body.style.paddingTop = '0px';
          body.style.paddingBottom = '0px';
          const targetHeight = body.scrollHeight + 24;
          requestAnimationFrame(() => {{
            requestAnimationFrame(() => {{
              body.style.height = targetHeight + 'px';
              body.style.opacity = '1';
              body.style.paddingTop = '12px';
              body.style.paddingBottom = '12px';
            }});
          }});
          animTimer = setTimeout(() => {{
            body.style.height = 'auto';
            body.style.paddingTop = '';
            body.style.paddingBottom = '';
            isAnimating = false;
          }}, 320);
        }}
        function closeBox(centerAfter) {{
          if (isAnimating || !box.open) return;
          isAnimating = true;
          clearAnim();
          const startHeight = body.scrollHeight;
          body.style.height = startHeight + 'px';
          body.style.opacity = '1';
          body.style.paddingTop = '12px';
          body.style.paddingBottom = '12px';
          if (centerAfter) {{
            const rect = summary.getBoundingClientRect();
            const summaryCenterAbs = window.scrollY + rect.top + (rect.height / 2);
            window.scrollTo({{ top: Math.max(0, summaryCenterAbs - (window.innerHeight / 2)), behavior: 'smooth' }});
          }}
          requestAnimationFrame(() => {{
            requestAnimationFrame(() => {{
              body.style.height = '0px';
              body.style.opacity = '0';
              body.style.paddingTop = '0px';
              body.style.paddingBottom = '0px';
            }});
          }});
          animTimer = setTimeout(() => {{
            box.open = false;
            body.style.height = '';
            body.style.opacity = '';
            body.style.paddingTop = '';
            body.style.paddingBottom = '';
            isAnimating = false;
            if (centerAfter) {{
              const finalRect = summary.getBoundingClientRect();
              const finalDelta = (finalRect.top + finalRect.height / 2) - (window.innerHeight / 2);
              if (Math.abs(finalDelta) > 24) {{
                window.scrollTo({{ top: Math.max(0, window.scrollY + finalDelta), behavior: 'smooth' }});
              }}
            }}
          }}, 310);
        }}
        summary.addEventListener('click', (e) => {{
          e.preventDefault();
          if (box.open) closeBox(false);
          else openBox();
        }});
        if (closeBtn) closeBtn.addEventListener('click', () => closeBox(true));
      }});

      document.querySelectorAll('[data-jump-var]').forEach((btn) => {{
        btn.addEventListener('click', () => {{
          const idx = btn.getAttribute('data-jump-var');
          const tabBtn = document.querySelector('.v3-tab-btn[data-var-idx="' + idx + '"]');
          const card = document.getElementById('v3-var-card');
          if (tabBtn) tabBtn.click();
          if (card) card.scrollIntoView({{ behavior: 'smooth', block: 'start' }});
        }});
      }});

      document.querySelectorAll('[data-hp-cek-idx]').forEach((box) => {{
        const varIdx = box.getAttribute('data-hp-cek-idx');
        const correctIdx = Number(box.getAttribute('data-correct-idx') ?? -1);
        const opts = box.querySelectorAll('[data-hp-opt]');
        const fb = box.querySelector('[data-hp-fb]');
        const status = box.querySelector('[data-hp-status]');
        const revealBtn = box.querySelector('[data-hp-reveal]');
        const readPill = document.getElementById('v3-read-count');
        const markRead = () => {{
          const tab = document.querySelector('.v3-tab-btn[data-var-idx="' + varIdx + '"]');
          if (tab) tab.classList.add('is-read');
          if (readPill) {{
            const total = document.querySelectorAll('.v3-tab-btn[data-var-idx]').length;
            const done = document.querySelectorAll('.v3-tab-btn[data-var-idx].is-read').length;
            readPill.textContent = done + '/' + total + ' Selesai';
          }}
        }};
        opts.forEach((btn) => {{
          btn.addEventListener('click', () => {{
            const picked = Number(btn.getAttribute('data-hp-opt'));
            const isOk = picked === correctIdx;
            opts.forEach((b) => {{
              const bi = Number(b.getAttribute('data-hp-opt'));
              b.classList.remove('is-correct', 'is-correct-soft', 'is-wrong');
              if (bi === picked) b.classList.add(isOk ? 'is-correct' : 'is-wrong');
              else if (bi === correctIdx) b.classList.add('is-correct-soft');
            }});
            if (status) {{
              status.classList.add('show');
              status.classList.toggle('ok', isOk);
              status.classList.toggle('bad', !isOk);
              status.innerHTML = isOk ? '&#10003; Benar!' : '&#10005; Kurang Tepat';
            }}
            if (fb) fb.classList.add('open');
            if (revealBtn) revealBtn.classList.add('hidden');
            markRead();
          }});
        }});
        if (revealBtn) {{
          revealBtn.addEventListener('click', () => {{
            opts.forEach((b) => {{
              if (Number(b.getAttribute('data-hp-opt')) === correctIdx && !b.classList.contains('is-correct')) {{
                b.classList.add('is-correct-soft');
              }}
            }});
            if (fb) fb.classList.add('open');
            revealBtn.classList.add('hidden');
            markRead();
          }});
        }}
      }});
    }})();
  </script>
</body>
</html>
"""


def build_file(path: Path, tracker_index: dict[str, dict]) -> tuple[str, Path, str, str]:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    try:
        source_rel = path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        source_rel = path.name

    raw = path.read_text(encoding="utf-8")
    subtes = "LAIN"
    use_legacy_module = False
    out_path = PREVIEW_DIR / f"{path.stem}.html"
    if path.suffix.lower() == ".json":
        data = json.loads(raw)
        if isinstance(data, dict):
            kode_key = str(data.get("kode_subbab") or path.stem).lower()
            meta = tracker_index.get(kode_key)
            sub_raw = str(data.get("kode_subbab") or path.stem).split("-")[0].upper()
            subtes = sub_raw if sub_raw else "LAIN"
            if not _is_empty_module_data(data):
                title, body_html, total_tabs, total_soal = render_preview_v3_page(data, meta)
                out_path.write_text(
                    wrap_preview_v3_html(title, body_html, source_rel, kode_key, total_tabs, total_soal),
                    encoding="utf-8",
                )
                return title, out_path, source_rel, subtes
            use_legacy_module = _is_empty_module_data(data)
            title, body_html = render_three_zone_page(data, meta)
        else:
            title, body_html = source_rel, f'<div class="card"><pre>{html.escape(raw[:4000])}</pre></div>'
    else:
        title, body_html = render_markdown_page(raw, source_rel)

    out_path.write_text(
        wrap_html(title, body_html, source_rel, use_legacy_module=use_legacy_module),
        encoding="utf-8",
    )
    return title, out_path, source_rel, subtes


def _extract_html_title(html_path: Path) -> str:
    try:
        txt = html_path.read_text(encoding="utf-8")
    except OSError:
        return html_path.stem
    m = re.search(r"<title>(.*?)\s*—\s*Preview UTBK</title>", txt, re.DOTALL)
    return html.unescape(m.group(1).strip()) if m else html_path.stem


READY_STATUSES = {"revisi_gemini", "validasi_ag", "cek_hp", "final"}


def is_base_sample(kode: str, tracker_index: dict[str, dict]) -> bool:
    meta = tracker_index.get(kode.lower())
    if not isinstance(meta, dict):
        return False
    if meta.get("sampel_prioritas") is True:
        return True
    return str(meta.get("peran_sampel") or "") in {"patokan_klaster", "unik_manual"}


def is_ready_module(kode: str, tracker_index: dict[str, dict]) -> bool:
    meta = tracker_index.get(kode.lower())
    if not isinstance(meta, dict):
        return False
    if str(meta.get("peran_sampel") or "").lower() == "merged":
        return False
    return str(meta.get("status") or "").lower() in READY_STATUSES


def is_buildable_sample(kode: str, tracker_index: dict[str, dict]) -> bool:
    return is_base_sample(kode, tracker_index) or is_ready_module(kode, tracker_index)


def count_clone_children(tracker_index: dict[str, dict]) -> dict[str, int]:
    counts: dict[str, int] = {}
    for meta in tracker_index.values():
        if not isinstance(meta, dict):
            continue
        if str(meta.get("peran_sampel") or "") == "kloning_patokan":
            ref = str(meta.get("patokan_rujukan") or "").lower()
            if ref:
                counts[ref] = counts.get(ref, 0) + 1
    return counts


def build_index(
    entries: list[tuple[str, Path, str, str]],
    tracker_index: dict[str, dict],
    include_full: bool = False,
) -> Path:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

    # Kumpulkan modul aktif (non-merged): HTML yang sudah di-build + placeholder tracker untuk tiap kluster.
    combined_items: list[tuple[str, str, Path | None, str, str, bool]] = []
    seen_kodes: set[str] = set()
    for title, out_path, source_rel, sub in entries:
        kode = out_path.stem.lower()
        seen_kodes.add(kode)
        meta = tracker_index.get(kode) or {}
        if str(meta.get("peran_sampel") or "").lower() == "merged":
            continue
        combined_items.append((kode, title, out_path, source_rel, sub, True))

    for kode, meta in tracker_index.items():
        if kode in seen_kodes or not isinstance(meta, dict):
            continue
        role = str(meta.get("peran_sampel") or "").lower()
        klaster_raw = str(meta.get("klaster_format") or "").upper()
        if role == "merged" or klaster_raw == "MERGED":
            continue
        sub = str(meta.get("subtes") or kode.split("-")[0]).upper()
        title = str(meta.get("judul") or kode.upper())
        source_rel = str(meta.get("file") or "")
        combined_items.append((kode, title, None, source_rel, sub, False))

    def _klaster_key(meta: dict) -> str:
        role = str(meta.get("peran_sampel") or "")
        if role == "unik_manual":
            return "UNIK"
        k = str(meta.get("klaster_format") or "").strip().upper()
        return k if k else "LAIN"

    def _sort_key(item: tuple[str, str, Path | None, str, str, bool]) -> tuple[int, int, int, str, str]:
        kode = item[0]
        meta = tracker_index.get(kode) or {}
        role = str(meta.get("peran_sampel") or "")
        klaster = str(meta.get("klaster_format") or "ZZZ")
        group_rank = 1 if role == "unik_manual" else (0 if klaster.upper().startswith("K") else 2)
        role_rank = 0 if role == "patokan_klaster" else (1 if role == "unik_manual" else 2)
        m_num = re.search(r"(\d+)$", klaster)
        klaster_num = int(m_num.group(1)) if m_num else 999
        return (group_rank, klaster_num, role_rank, klaster, kode)

    combined_items = sorted(combined_items, key=_sort_key)

    default_total = 0
    default_ready = 0
    default_patokan = 0
    default_unik = 0
    default_todo = 0
    default_subtes: set[str] = set()
    all_subtes: set[str] = set()
    klaster_stats: dict[str, list[int]] = {}
    cards: list[str] = []

    for kode, title, out_path, source_rel, sub, is_built in combined_items:
        meta = tracker_index.get(kode) or {}
        status = str(meta.get("status") or "todo")
        role = str(meta.get("peran_sampel") or "")
        klaster = str(meta.get("klaster_format") or "")
        klaster_key = _klaster_key(meta)
        is_status_ready = status.lower() in READY_STATUSES
        is_default = include_full or (is_built and is_buildable_sample(kode, tracker_index))

        all_subtes.add(sub)
        kode_label = f"{klaster} · {kode.upper()}" if klaster else kode.upper()

        meta_parts: list[str] = []
        is_empty = True
        if is_built and out_path is not None:
            src_rel = str(meta.get("file") or source_rel)
            src_path = Path(src_rel)
            if not src_path.is_absolute():
                src_path = REPO_ROOT / src_path
            if src_path.exists() and src_path.suffix.lower() == ".json":
                try:
                    mod_data = json.loads(src_path.read_text(encoding="utf-8"))
                    if isinstance(mod_data, dict):
                        is_empty = _is_empty_module_data(mod_data)
                        z2 = mod_data.get("zona_2_variasi_inti")
                        z3 = mod_data.get("zona_3_uji_pemahaman")
                        n_var = len(z2) if isinstance(z2, list) else 0
                        n_soal = len(z3) if isinstance(z3, list) else 0
                        if role == "patokan_klaster":
                            meta_parts.append("Patokan")
                        if n_var > 0:
                            meta_parts.append(f"{n_var} variasi")
                        if n_soal > 0:
                            meta_parts.append(f"{n_soal} soal")
                except (OSError, json.JSONDecodeError):
                    pass
        elif role == "patokan_klaster":
            meta_parts.append("Patokan")

        is_card_ready = bool(is_built and is_status_ready and not is_empty)
        stats = klaster_stats.setdefault(klaster_key, [0, 0])
        stats[1] += 1
        if is_card_ready:
            stats[0] += 1

        if is_default:
            default_subtes.add(sub)
            default_total += 1
            if is_card_ready:
                default_ready += 1
            else:
                default_todo += 1
            if role == "patokan_klaster":
                default_patokan += 1
            elif role == "unik_manual":
                default_unik += 1

        if is_card_ready:
            status_html = (
                '<span class="index-status ready">'
                '<span class="index-status-dot" aria-hidden="true"></span>'
                "Siap"
                "</span>"
            )
        elif not is_built:
            status_html = '<span class="index-status">Belum</span>'
        elif is_empty:
            status_html = '<span class="index-status">Kosong</span>'
        else:
            status_html = ""

        meta_html = (
            f'<div class="index-meta">{" &middot; ".join(html.escape(p) for p in meta_parts)}</div>'
            if meta_parts
            else ""
        )

        hidden_attr = "" if is_default else ' style="display:none"'
        ready_attr = "1" if is_card_ready else "0"
        default_attr = "1" if is_default else "0"
        common_attrs = (
            f'data-subtes="{html.escape(sub)}" '
            f'data-role="{html.escape(role)}" '
            f'data-klaster="{html.escape(klaster_key)}" '
            f'data-ready="{ready_attr}" '
            f'data-default="{default_attr}"'
        )

        if is_empty or out_path is None:
            cards.append(
                f'<div class="index-link is-todo is-empty" {common_attrs}{hidden_attr} aria-disabled="true">'
                f'<div class="index-row-top"><span class="index-code">{html.escape(kode_label)}</span>{status_html}</div>'
                f'<div class="index-title">{html.escape(title)}</div>'
                f"{meta_html}"
                "</div>"
            )
        else:
            todo_cls = "" if is_card_ready else " is-todo"
            cards.append(
                f'<a class="index-link{todo_cls}" {common_attrs}{hidden_attr} '
                f'href="{html.escape(out_path.name)}">'
                f'<div class="index-row-top"><span class="index-code">{html.escape(kode_label)}</span>{status_html}</div>'
                f'<div class="index-title">{html.escape(title)}</div>'
                f"{meta_html}"
                "</a>"
            )

    focus_chips = [
        f'<button type="button" class="filter-chip active" data-focus="ALL" data-label="Semua">Semua ({default_total})</button>',
        f'<button type="button" class="filter-chip" data-focus="READY" data-label="Siap">Siap ({default_ready})</button>',
        f'<button type="button" class="filter-chip" data-focus="KLASTER" data-label="Patokan">Patokan ({default_patokan})</button>',
        f'<button type="button" class="filter-chip" data-focus="UNIK" data-label="Unik">Unik ({default_unik})</button>',
        f'<button type="button" class="filter-chip" data-focus="TODO" data-label="Belum">Belum ({default_todo})</button>',
    ]

    subtes_order = sorted(all_subtes)
    sub_chips = ['<button type="button" class="filter-chip active" data-subtes="ALL">Semua</button>']
    for sub in subtes_order:
        sub_chips.append(
            f'<button type="button" class="filter-chip" data-subtes="{html.escape(sub)}">{html.escape(sub)}</button>'
        )

    def _klaster_chip_sort(k: str) -> tuple[int, int, str]:
        if k == "UNIK":
            return (1, 999, k)
        if k.startswith("K"):
            m = re.search(r"(\d+)$", k)
            return (0, int(m.group(1)) if m else 999, k)
        return (2, 999, k)

    klaster_chips = ['<button type="button" class="filter-chip active" data-klaster="ALL">Semua</button>']
    for k in sorted(klaster_stats.keys(), key=_klaster_chip_sort):
        r_cnt, t_cnt = klaster_stats[k]
        k_label = "Unik" if k == "UNIK" else k
        ready_cls = " has-ready" if r_cnt > 0 else ""
        klaster_chips.append(
            f'<button type="button" class="filter-chip{ready_cls}" data-klaster="{html.escape(k)}">'
            f'{html.escape(k_label)}<span class="filter-chip-cnt">{r_cnt}/{t_cnt}</span>'
            f"</button>"
        )

    if include_full:
        header_title = "Materi UTBK"
        header_desc = f"{default_total} modul dari {len(default_subtes)} subtes."
    else:
        header_title = "Draft Materi"
        header_desc = f"{default_total} modul dari {len(default_subtes)} subtes · {default_ready} siap ditinjau."

    body = (
        f'<div class="index-head"><h1>{html.escape(header_title)}</h1>'
        f'<p id="index-summary">{html.escape(header_desc)}</p></div>'
        f'<div class="filter-bar" aria-label="Filter status">{"".join(focus_chips)}</div>'
        f'<div class="filter-bar filter-bar-sub" aria-label="Filter subtes">{"".join(sub_chips)}</div>'
        f'<div class="filter-bar filter-bar-klaster" aria-label="Filter kluster">{"".join(klaster_chips)}</div>'
        f'<div class="index-list">{"".join(cards)}</div>'
        f'<div class="index-empty-state" id="index-empty-state" hidden>Tidak ada modul yang cocok dengan filter ini.</div>'
    )
    index_path = PREVIEW_DIR / "index.html"
    index_path.write_text(
        wrap_html(header_title, body, "preview/index.html", is_index=True),
        encoding="utf-8",
    )
    headers_path = PREVIEW_DIR / "_headers"
    headers_path.write_text(
        "/*\n  X-Robots-Tag: noindex, nofollow\n  Cache-Control: no-cache, must-revalidate\n",
        encoding="utf-8",
    )
    return index_path


def collect_files(
    file_arg: str | None,
    subtes_arg: str | None,
    scan_all: bool,
    tracker_index: dict[str, dict],
    include_full: bool = False,
) -> list[Path]:
    if file_arg:
        p = Path(file_arg)
        if not p.is_absolute():
            p = (REPO_ROOT / p).resolve()
        return [p]
    if subtes_arg:
        d = CONTENT_DIR / subtes_arg.lower()
        if not d.exists():
            return []
        found = sorted(p for p in d.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)
        return found if include_full else [p for p in found if is_buildable_sample(p.stem, tracker_index)]
    if scan_all:
        if not CONTENT_DIR.exists():
            return []
        found = sorted(p for p in CONTENT_DIR.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)
        return found if include_full else [p for p in found if is_buildable_sample(p.stem, tracker_index)]
    return []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build preview HTML v2 360px dari content/.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", help="Path file tertentu yang akan dirender.")
    group.add_argument("--subtes", help="Kode subtes di content/ (mis. pu, pk, lbe).")
    group.add_argument("--all", action="store_true", help="Render sampel pola dasar (default) atau seluruh modul (--full).")
    parser.add_argument(
        "--full",
        action="store_true",
        help="Sertakan semua modul (termasuk kloning_patokan todo); default sampel pola dasar + modul siap.",
    )
    args = parser.parse_args(argv)

    tracker_index = load_tracker_index()
    files = collect_files(args.file, args.subtes, args.all, tracker_index, include_full=args.full)
    if not files:
        print("FAIL: Tidak ada file yang ditemukan untuk dirender.")
        return 1

    entries: list[tuple[str, Path, str, str]] = []
    for path in files:
        if not path.exists():
            print(f"FAIL: File tidak ditemukan: {path}")
            return 1
        entry = build_file(path, tracker_index)
        entries.append(entry)
        rel_out = entry[1].relative_to(REPO_ROOT).as_posix()
        print(f"BUILT {rel_out} (dari {entry[2]})")

    if args.all:
        if not args.full:
            # Bersihkan HTML non-aktif lama dari preview/ tanpa menyentuh _headers atau index.html
            for existing in sorted(PREVIEW_DIR.glob("*.html")):
                if existing.name == "index.html":
                    continue
                if not is_buildable_sample(existing.stem, tracker_index):
                    existing.unlink(missing_ok=True)
        index_entries = entries
    else:
        seen = {e[1].name: e for e in entries}
        for existing in sorted(PREVIEW_DIR.glob("*.html")):
            if existing.name == "index.html" or existing.name in seen:
                continue
            if not args.full and not is_buildable_sample(existing.stem, tracker_index):
                continue
            sub = existing.stem.split("-")[0].upper()
            seen[existing.name] = (_extract_html_title(existing), existing, f"preview/{existing.name}", sub)
        index_entries = sorted(seen.values(), key=lambda e: e[1].name)

    index_path = build_index(index_entries, tracker_index, include_full=args.full)
    mode_label = "FULL" if args.full else "POLA DASAR + SIAP"
    print(f"BUILT {index_path.relative_to(REPO_ROOT).as_posix()} ({len(index_entries)} file, mode={mode_label})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

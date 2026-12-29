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
    margin-bottom: 16px;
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
  .filter-chip:hover {
    border-color: var(--border-strong);
    color: var(--text);
  }
  .filter-chip.active {
    background: var(--surface-3);
    border-color: var(--border-strong);
    color: var(--text-strong);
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

    let activeFocus = 'ALL';
    let activeSubtes = 'ALL';
    function applyIndexFilters() {
      document.querySelectorAll('.index-link[data-subtes]').forEach((link) => {
        const sub = link.getAttribute('data-subtes') || '';
        const role = link.getAttribute('data-role') || '';
        const ready = link.getAttribute('data-ready') === '1';
        const matchSub = (activeSubtes === 'ALL' || sub === activeSubtes);
        let matchFocus = true;
        if (activeFocus === 'READY') matchFocus = ready;
        else if (activeFocus === 'TODO') matchFocus = !ready;
        else if (activeFocus === 'KLASTER') matchFocus = (role === 'patokan_klaster');
        else if (activeFocus === 'UNIK') matchFocus = (role === 'unik_manual');
        link.style.display = (matchSub && matchFocus) ? 'block' : 'none';
      });
    }

    document.querySelectorAll('.filter-chip[data-focus]').forEach((chip) => {
      chip.addEventListener('click', () => {
        activeFocus = chip.getAttribute('data-focus') || 'ALL';
        document.querySelectorAll('.filter-chip[data-focus]').forEach((c) => c.classList.toggle('active', c === chip));
        applyIndexFilters();
      });
    });

    document.querySelectorAll('.filter-chip[data-subtes]').forEach((chip) => {
      chip.addEventListener('click', () => {
        activeSubtes = chip.getAttribute('data-subtes') || 'ALL';
        document.querySelectorAll('.filter-chip[data-subtes]').forEach((c) => c.classList.toggle('active', c === chip));
        applyIndexFilters();
      });
    });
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


def build_file(path: Path, tracker_index: dict[str, dict]) -> tuple[str, Path, str, str]:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    try:
        source_rel = path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        source_rel = path.name

    raw = path.read_text(encoding="utf-8")
    subtes = "LAIN"
    use_legacy_module = False
    if path.suffix.lower() == ".json":
        data = json.loads(raw)
        if isinstance(data, dict):
            kode_key = str(data.get("kode_subbab") or path.stem).lower()
            meta = tracker_index.get(kode_key)
            sub_raw = str(data.get("kode_subbab") or path.stem).split("-")[0].upper()
            subtes = sub_raw if sub_raw else "LAIN"
            use_legacy_module = subtes == "PU" or _is_empty_module_data(data)
            if subtes == "PU":
                title, body_html = render_three_zone_page_legacy(data, meta)
            else:
                title, body_html = render_three_zone_page(data, meta)
        else:
            title, body_html = source_rel, f'<div class="card"><pre>{html.escape(raw[:4000])}</pre></div>'
    else:
        title, body_html = render_markdown_page(raw, source_rel)

    out_path = PREVIEW_DIR / f"{path.stem}.html"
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
    visible_entries = (
        entries
        if include_full
        else [e for e in entries if is_base_sample(e[1].stem, tracker_index)]
    )
    clone_counts = count_clone_children(tracker_index)

    def _sort_key(item: tuple[str, Path, str, str]) -> tuple[int, int, str, str]:
        stem = item[1].stem.lower()
        meta = tracker_index.get(stem) or {}
        role = str(meta.get("peran_sampel") or "")
        klaster = str(meta.get("klaster_format") or "ZZZ")
        role_rank = 0 if role == "patokan_klaster" else (1 if role == "unik_manual" else 2)
        m_num = re.search(r"(\d+)$", klaster)
        klaster_num = int(m_num.group(1)) if m_num else 999
        return (role_rank, klaster_num, klaster, stem)

    visible_entries = sorted(visible_entries, key=_sort_key)

    ready_count = 0
    klaster_count = 0
    unik_count = 0
    todo_count = 0
    for _, out_path, _, _ in visible_entries:
        meta = tracker_index.get(out_path.stem.lower()) or {}
        status = str(meta.get("status") or "todo").lower()
        role = str(meta.get("peran_sampel") or "")
        if status in READY_STATUSES:
            ready_count += 1
        else:
            todo_count += 1
        if role == "patokan_klaster":
            klaster_count += 1
        elif role == "unik_manual":
            unik_count += 1

    focus_chips = [
        f'<button type="button" class="filter-chip active" data-focus="ALL">Semua ({len(visible_entries)})</button>',
        f'<button type="button" class="filter-chip" data-focus="READY">Siap ({ready_count})</button>',
        f'<button type="button" class="filter-chip" data-focus="KLASTER">Klaster ({klaster_count})</button>',
        f'<button type="button" class="filter-chip" data-focus="UNIK">Unik ({unik_count})</button>',
        f'<button type="button" class="filter-chip" data-focus="TODO">Kosong ({todo_count})</button>',
    ]

    subtes_order = sorted({e[3] for e in visible_entries})
    sub_chips = ['<button type="button" class="filter-chip active" data-subtes="ALL">Semua</button>']
    for sub in subtes_order:
        sub_chips.append(
            f'<button type="button" class="filter-chip" data-subtes="{html.escape(sub)}">{html.escape(sub)}</button>'
        )

    cards = []
    for title, out_path, source_rel, sub in visible_entries:
        kode = out_path.stem.lower()
        meta = tracker_index.get(kode) or {}
        status = str(meta.get("status") or "todo")
        role = str(meta.get("peran_sampel") or "")
        klaster = str(meta.get("klaster_format") or "")
        is_ready = status.lower() in READY_STATUSES

        # Baris atas: kode pembagian sampel + kode modul + status
        kode_label = f"{klaster} · {kode.upper()}" if klaster else kode.upper()

        meta_parts: list[str] = []
        is_empty = True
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
                    if n_var > 0:
                        meta_parts.append(f"{n_var} variasi")
                    if n_soal > 0:
                        meta_parts.append(f"{n_soal} soal")
            except (OSError, json.JSONDecodeError):
                pass

        if is_ready and not is_empty:
            status_html = (
                '<span class="index-status ready">'
                '<span class="index-status-dot" aria-hidden="true"></span>'
                "Siap"
                "</span>"
            )
        elif is_empty:
            status_html = '<span class="index-status">Kosong</span>'
        else:
            status_html = ""

        meta_html = (
            f'<div class="index-meta">{" &middot; ".join(html.escape(p) for p in meta_parts)}</div>'
            if meta_parts
            else ""
        )

        if is_empty:
            cards.append(
                f'<div class="index-link is-todo is-empty" data-subtes="{html.escape(sub)}" '
                f'data-role="{html.escape(role)}" data-ready="0" aria-disabled="true">'
                f'<div class="index-row-top"><span class="index-code">{html.escape(kode_label)}</span>{status_html}</div>'
                f'<div class="index-title">{html.escape(title)}</div>'
                "</div>"
            )
        else:
            todo_cls = "" if is_ready else " is-todo"
            cards.append(
                f'<a class="index-link{todo_cls}" data-subtes="{html.escape(sub)}" '
                f'data-role="{html.escape(role)}" data-ready="{"1" if is_ready else "0"}" '
                f'href="{html.escape(out_path.name)}">'
                f'<div class="index-row-top"><span class="index-code">{html.escape(kode_label)}</span>{status_html}</div>'
                f'<div class="index-title">{html.escape(title)}</div>'
                f"{meta_html}"
                "</a>"
            )

    if include_full:
        header_title = "Materi UTBK"
        header_desc = f"{len(visible_entries)} modul dari {len(subtes_order)} subtes."
    else:
        header_title = "Draft Materi"
        header_desc = f"{len(visible_entries)} modul dari {len(subtes_order)} subtes · {ready_count} siap ditinjau."

    body = (
        f'<div class="index-head"><h1>{html.escape(header_title)}</h1>'
        f"<p>{html.escape(header_desc)}</p></div>"
        f'<div class="filter-bar" aria-label="Filter status">{"".join(focus_chips)}</div>'
        f'<div class="filter-bar filter-bar-sub" aria-label="Filter subtes">{"".join(sub_chips)}</div>'
        f'<div class="index-list">{"".join(cards)}</div>'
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
        return found if include_full else [p for p in found if is_base_sample(p.stem, tracker_index)]
    if scan_all:
        if not CONTENT_DIR.exists():
            return []
        found = sorted(p for p in CONTENT_DIR.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)
        return found if include_full else [p for p in found if is_base_sample(p.stem, tracker_index)]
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
        help="Sertakan semua modul (termasuk kloning_patokan); default hanya 27 sampel pola dasar.",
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
            # Bersihkan HTML non-pola-dasar lama dari preview/ tanpa menyentuh _headers atau index.html
            for existing in sorted(PREVIEW_DIR.glob("*.html")):
                if existing.name == "index.html":
                    continue
                if not is_base_sample(existing.stem, tracker_index):
                    existing.unlink(missing_ok=True)
        index_entries = entries
    else:
        seen = {e[1].name: e for e in entries}
        for existing in sorted(PREVIEW_DIR.glob("*.html")):
            if existing.name == "index.html" or existing.name in seen:
                continue
            if not args.full and not is_base_sample(existing.stem, tracker_index):
                continue
            sub = existing.stem.split("-")[0].upper()
            seen[existing.name] = (_extract_html_title(existing), existing, f"preview/{existing.name}", sub)
        index_entries = sorted(seen.values(), key=lambda e: e[1].name)

    index_path = build_index(index_entries, tracker_index, include_full=args.full)
    mode_label = "FULL" if args.full else "POLA DASAR ONLY"
    print(f"BUILT {index_path.relative_to(REPO_ROOT).as_posix()} ({len(index_entries)} file, mode={mode_label})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

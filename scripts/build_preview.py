#!/usr/bin/env python3
"""Generator preview HTML mandiri (Dark Mode, ramah HP 360px-480px) — 100% Python stdlib.

Penggunaan:
  python3 scripts/build_preview.py --all
  python3 scripts/build_preview.py --file content/_sample_uji_koneksi.json
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = REPO_ROOT / "content"
PREVIEW_DIR = REPO_ROOT / "preview"

SUPPORTED_EXTS = {".json", ".md"}
SVG_RE = re.compile(r"(<svg\b[^>]*>.*?</svg>)", re.IGNORECASE | re.DOTALL)
WIB = timezone(timedelta(hours=7))

BASE_CSS = """
  * { box-sizing: border-box; }
  body {
    margin: 0;
    padding: 16px 12px 48px;
    background: #0B1120;
    color: #E2E8F0;
    font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    font-size: 15px;
    line-height: 1.65;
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
    margin-bottom: 14px;
    font-size: 12px;
    color: #94A3B8;
  }
  .topbar a {
    color: #38BDF8;
    text-decoration: none;
    font-weight: 600;
  }
  .badge {
    display: inline-block;
    padding: 2px 8px;
    border-radius: 999px;
    background: #1E293B;
    border: 1px solid #334155;
    color: #7DD3FC;
    font-size: 11px;
    font-weight: 600;
  }
  .card {
    background: #111827;
    border: 1px solid #1E293B;
    border-radius: 14px;
    padding: 16px;
    margin-bottom: 12px;
  }
  h1 {
    margin: 0 0 8px;
    font-size: 20px;
    line-height: 1.3;
    color: #F8FAFC;
  }
  h2 {
    margin: 0 0 8px;
    font-size: 15px;
    color: #7DD3FC;
  }
  h3 {
    margin: 12px 0 6px;
    font-size: 14px;
    color: #E2E8F0;
  }
  p { margin: 0 0 10px; }
  p:last-child { margin-bottom: 0; }
  ul, ol { margin: 6px 0 10px 18px; padding: 0; }
  li { margin-bottom: 4px; }
  code {
    font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
    font-size: 13px;
    background: #1E293B;
    padding: 1px 5px;
    border-radius: 4px;
    color: #FDE68A;
  }
  pre {
    background: #020617;
    border: 1px solid #1E293B;
    border-radius: 10px;
    padding: 10px 12px;
    overflow-x: auto;
    font-size: 12px;
    line-height: 1.5;
  }
  .svg-wrap {
    background: #0F172A;
    border: 1px solid #1E293B;
    border-radius: 12px;
    padding: 10px;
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
    margin: 10px 0;
  }
  table {
    width: 100%;
    border-collapse: collapse;
    font-size: 13px;
  }
  th, td {
    border: 1px solid #334155;
    padding: 6px 8px;
    text-align: left;
  }
  th {
    background: #1E293B;
    color: #F8FAFC;
  }
  .kv-key {
    font-size: 11px;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    color: #94A3B8;
    margin-bottom: 2px;
  }
  .opsi-item {
    display: flex;
    gap: 8px;
    padding: 8px 10px;
    margin-bottom: 6px;
    border-radius: 10px;
    background: #0F172A;
    border: 1px solid #1E293B;
  }
  .opsi-item.benar {
    border-color: #22C55E;
    background: rgba(20, 83, 45, 0.35);
  }
  .opsi-label {
    font-weight: 700;
    color: #38BDF8;
    min-width: 18px;
  }
  .opsi-item.benar .opsi-label { color: #4ADE80; }
  .index-link {
    display: block;
    text-decoration: none;
    color: inherit;
    background: #111827;
    border: 1px solid #1E293B;
    border-radius: 12px;
    padding: 12px 14px;
    margin-bottom: 10px;
  }
  .index-link:hover { border-color: #38BDF8; }
  .index-title { font-weight: 600; color: #F8FAFC; margin-bottom: 2px; }
  .index-meta { font-size: 12px; color: #94A3B8; }
  .katex-display { overflow-x: auto; overflow-y: hidden; padding: 4px 0; }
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


def render_rich_text(text: str) -> str:
    """Escape text safely while preserving inline <svg>...</svg> blocks."""
    parts = SVG_RE.split(text)
    out: list[str] = []
    for part in parts:
        if not part:
            continue
        if SVG_RE.fullmatch(part):
            out.append(f'<div class="svg-wrap">{part}</div>')
        else:
            escaped = html.escape(part)
            # Light inline markdown code / bold
            escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
            escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
            escaped = escaped.replace("\n", "<br />")
            out.append(escaped)
    return "".join(out)


def render_json_value(value: object) -> str:
    if isinstance(value, str):
        return f"<p>{render_rich_text(value)}</p>"
    if isinstance(value, (int, float, bool)) or value is None:
        return f"<p><code>{html.escape(str(value))}</code></p>"
    if isinstance(value, list):
        items = []
        for idx, item in enumerate(value, start=1):
            if isinstance(item, dict):
                title = item.get("judul") or item.get("title") or f"Langkah {item.get('no', idx)}"
                body_parts = []
                for k, v in item.items():
                    if k in ("judul", "title", "no"):
                        continue
                    body_parts.append(
                        f'<div class="kv-key">{html.escape(str(k))}</div>{render_json_value(v)}'
                    )
                items.append(
                    f'<div class="card"><h2>{idx}. {html.escape(str(title))}</h2>{"".join(body_parts)}</div>'
                )
            else:
                items.append(f"<li>{render_rich_text(str(item))}</li>")
        if all(isinstance(i, dict) for i in value):
            return "".join(items)
        return f"<ul>{''.join(items)}</ul>"
    if isinstance(value, dict):
        # Special layout for latihan/soal with opsi & jawaban
        if "opsi" in value and isinstance(value["opsi"], dict):
            parts = []
            if "pertanyaan" in value:
                parts.append(f"<p>{render_rich_text(str(value['pertanyaan']))}</p>")
            jawaban = str(value.get("jawaban", "")).strip()
            for k, v in value["opsi"].items():
                cls = "opsi-item benar" if str(k) == jawaban else "opsi-item"
                parts.append(
                    f'<div class="{cls}"><span class="opsi-label">{html.escape(str(k))}.</span>'
                    f"<div>{render_rich_text(str(v))}</div></div>"
                )
            for k, v in value.items():
                if k in ("pertanyaan", "opsi"):
                    continue
                parts.append(
                    f'<div class="kv-key">{html.escape(str(k))}</div>{render_json_value(v)}'
                )
            return "".join(parts)

        blocks = []
        for k, v in value.items():
            blocks.append(
                f'<div class="kv-key">{html.escape(str(k))}</div>{render_json_value(v)}'
            )
        return "".join(blocks)
    return f"<p>{html.escape(str(value))}</p>"


def render_json_page(data: object, source_rel: str) -> tuple[str, str]:
    if isinstance(data, dict):
        title = str(data.get("judul") or data.get("title") or data.get("kode") or source_rel)
        subtes = str(data.get("subtes") or "")
        level = str(data.get("level") or "")
        ringkasan = str(data.get("ringkasan") or "")

        header_badges = " ".join(
            f'<span class="badge">{html.escape(b)}</span>' for b in (subtes, level) if b
        )
        body = [f'<div class="card"><h1>{html.escape(title)}</h1>']
        if header_badges:
            body.append(f"<p>{header_badges}</p>")
        if ringkasan:
            body.append(f"<p>{render_rich_text(ringkasan)}</p>")
        body.append("</div>")

        skip_keys = {"kode", "judul", "title", "subtes", "level", "ringkasan"}
        for key, val in data.items():
            if key in skip_keys:
                continue
            label = key.replace("_", " ").title()
            if isinstance(val, list) and val and all(isinstance(i, dict) for i in val):
                body.append(f"<h3>{html.escape(label)}</h3>{render_json_value(val)}")
            else:
                body.append(
                    f'<div class="card"><h2>{html.escape(label)}</h2>{render_json_value(val)}</div>'
                )
        return title, "\n".join(body)

    return source_rel, f'<div class="card">{render_json_value(data)}</div>'


def render_markdown_page(md_text: str, source_rel: str) -> tuple[str, str]:
    lines = md_text.splitlines()
    title = source_rel
    html_parts: list[str] = []
    in_table = False
    table_rows: list[str] = []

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
            row_cells = "".join(f"<{tag}>{render_rich_text(c)}</{tag}>" for c in cells)
            rows_html.append(f"<tr>{row_cells}</tr>")
        html_parts.append(f'<div class="table-wrap"><table>{"".join(rows_html)}</table></div>')
        in_table = False
        table_rows = []

    for line in lines:
        stripped = line.strip()
        if stripped.startswith("|") and stripped.endswith("|"):
            in_table = True
            table_rows.append(stripped)
            continue
        flush_table()
        if not stripped:
            continue
        if stripped.startswith("# "):
            heading = stripped[2:].strip()
            if title == source_rel:
                title = heading
            html_parts.append(f"<h1>{render_rich_text(heading)}</h1>")
        elif stripped.startswith("## "):
            html_parts.append(f"<h2>{render_rich_text(stripped[3:].strip())}</h2>")
        elif stripped.startswith("### "):
            html_parts.append(f"<h3>{render_rich_text(stripped[4:].strip())}</h3>")
        elif stripped.startswith("- ") or stripped.startswith("* "):
            html_parts.append(f"<p>&bull; {render_rich_text(stripped[2:].strip())}</p>")
        else:
            html_parts.append(f"<p>{render_rich_text(stripped)}</p>")
    flush_table()
    return title, f'<div class="card">{"".join(html_parts)}</div>'


def wrap_html(title: str, body_html: str, source_rel: str, is_index: bool = False) -> str:
    now_str = datetime.now(WIB).strftime("%Y-%m-%d %H:%M WIB")
    back_link = (
        '<span class="badge">Index Preview</span>'
        if is_index
        else '<a href="index.html">&larr; Daftar Preview</a>'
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
      {back_link}
      <span>{html.escape(source_rel)}</span>
    </div>
    {body_html}
    <div class="footer">Dibuat otomatis oleh scripts/build_preview.py &middot; {now_str}</div>
  </main>
</body>
</html>
"""


def build_file(path: Path) -> tuple[str, Path, str]:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    try:
        source_rel = path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        source_rel = path.name

    raw = path.read_text(encoding="utf-8")
    if path.suffix.lower() == ".json":
        data = json.loads(raw)
        title, body_html = render_json_page(data, source_rel)
    else:
        title, body_html = render_markdown_page(raw, source_rel)

    out_path = PREVIEW_DIR / f"{path.stem}.html"
    out_path.write_text(wrap_html(title, body_html, source_rel), encoding="utf-8")
    return title, out_path, source_rel


def build_index(entries: list[tuple[str, Path, str]]) -> Path:
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    cards = []
    for title, out_path, source_rel in entries:
        cards.append(
            f'<a class="index-link" href="{html.escape(out_path.name)}">'
            f'<div class="index-title">{html.escape(title)}</div>'
            f'<div class="index-meta">{html.escape(source_rel)} &rarr; preview/{html.escape(out_path.name)}</div>'
            f"</a>"
        )
    body = (
        '<div class="card"><h1>Preview Materi UTBK</h1>'
        '<p>Tampilan Dark Mode ramah layar HP (360px&ndash;480px) dengan KaTeX &amp; inline SVG.</p></div>'
        + "".join(cards)
    )
    index_path = PREVIEW_DIR / "index.html"
    index_path.write_text(
        wrap_html("Daftar Preview UTBK", body, "preview/index.html", is_index=True),
        encoding="utf-8",
    )
    return index_path


def collect_files(file_arg: str | None, scan_all: bool) -> list[Path]:
    if file_arg:
        p = Path(file_arg)
        if not p.is_absolute():
            p = (REPO_ROOT / p).resolve()
        return [p]
    if scan_all:
        if not CONTENT_DIR.exists():
            return []
        return sorted(
            p
            for p in CONTENT_DIR.rglob("*")
            if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS
        )
    return []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build preview HTML 360px dari content/.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", help="Path file tertentu yang akan dirender.")
    group.add_argument("--all", action="store_true", help="Render semua file .json/.md di content/.")
    args = parser.parse_args(argv)

    files = collect_files(args.file, args.all)
    if not files:
        print("FAIL: Tidak ada file yang ditemukan untuk dirender.")
        return 1

    entries: list[tuple[str, Path, str]] = []
    for path in files:
        if not path.exists():
            print(f"FAIL: File tidak ditemukan: {path}")
            return 1
        entry = build_file(path)
        entries.append(entry)
        rel_out = entry[1].relative_to(REPO_ROOT).as_posix()
        print(f"BUILT {rel_out} (dari {entry[2]})")

    index_path = build_index(entries)
    print(f"BUILT {index_path.relative_to(REPO_ROOT).as_posix()} ({len(entries)} file)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

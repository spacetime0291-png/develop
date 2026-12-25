#!/usr/bin/env python3
"""Validator 0-token untuk materi UTBK (100% Python stdlib).

Penggunaan:
  python3 scripts/validate_content.py --all
  python3 scripts/validate_content.py --file content/_sample_uji_koneksi.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent
CONTENT_DIR = REPO_ROOT / "content"

SUPPORTED_EXTS = {".json", ".md", ".txt"}

PLACEHOLDER_PATTERNS = (
    "[SVG_STRIPPED:",
    "[SVG_TERLAMPIR:",
)

AI_PHRASE_BLACKLIST = (
    "aturan emas",
    "kunci emas",
    "mari kita bedah",
    "data simulasi",
    "secara signifikan",
    "dalam konteks ini",
)

# Inline math $...$ (non-greedy, excludes escaped \$ and $$...$$ handled separately)
MATH_DISPLAY_RE = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)
MATH_INLINE_RE = re.compile(r"(?<!\\)(?<!\$)\$(?!\$)(.+?)(?<!\\)(?<!\$)\$(?!\$)", re.DOTALL)
# Raw decimal comma inside math like 2,5 without {,}: 2{,}5
RAW_DECIMAL_COMMA_RE = re.compile(r"(?<!\{)\b\d+,\d+\b(?!\})")
# Broken \n followed by eq|ot|u|abla inside math (result of single-backslash \neq, \not, \nu, \nabla in JSON)
BROKEN_NEWLINE_LATEX_RE = re.compile(r"\n(?:eq|ot|u|abla)\b")
SVG_BLOCK_RE = re.compile(r"<svg\b[^>]*>.*?</svg>", re.IGNORECASE | re.DOTALL)


def extract_math_segments(text: str) -> list[str]:
    segments = [m.group(1) for m in MATH_DISPLAY_RE.finditer(text)]
    stripped = MATH_DISPLAY_RE.sub("", text)
    segments.extend(m.group(1) for m in MATH_INLINE_RE.finditer(stripped))
    return segments


def iter_strings(obj: object, prefix: str = "$") -> Iterable[tuple[str, str]]:
    if isinstance(obj, str):
        yield prefix, obj
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            yield from iter_strings(item, f"{prefix}[{idx}]")
    elif isinstance(obj, dict):
        for key, val in obj.items():
            yield from iter_strings(val, f"{prefix}.{key}")


def check_text_rules(text: str, location: str, errors: list[str], warnings: list[str]) -> None:
    # 1. Placeholders
    for placeholder in PLACEHOLDER_PATTERNS:
        if placeholder in text:
            errors.append(f"[{location}] Placeholder tertinggal terdeteksi: {placeholder}")

    # 2. Broken LaTeX control chars & decimal commas inside math segments
    for seg in extract_math_segments(text):
        for ch, label in (
            ("\t", "\\t"),
            ("\r", "\\r"),
            ("\f", "\\f"),
            ("\b", "\\b"),
        ):
            if ch in seg:
                errors.append(
                    f"[{location}] Karakter kontrol LaTeX rusak ({label}) di dalam rumus: ${seg[:40]}$"
                )
        if BROKEN_NEWLINE_LATEX_RE.search(seg):
            errors.append(
                f"[{location}] Karakter kontrol LaTeX rusak (\\n + eq/ot/u/abla) di dalam rumus: ${seg[:40]}$"
            )
        for m in RAW_DECIMAL_COMMA_RE.finditer(seg):
            warnings.append(
                f"[{location}] Koma desimal tanpa '{{,}}' di dalam rumus: '{m.group(0)}' (sarankan '{m.group(0).replace(',', '{,}')}')"
            )

    # 3. Inline SVG XML + viewBox
    for idx, svg_match in enumerate(SVG_BLOCK_RE.finditer(text), start=1):
        svg_raw = svg_match.group(0)
        try:
            root = ET.fromstring(svg_raw)
        except ET.ParseError as exc:
            errors.append(f"[{location}] SVG #{idx} XML tidak valid: {exc}")
            continue
        attrs_lower = {k.lower(): v for k, v in root.attrib.items()}
        if "viewbox" not in attrs_lower or not attrs_lower["viewbox"].strip():
            errors.append(f"[{location}] SVG #{idx} tidak memiliki atribut 'viewBox'.")

    # 4. Blacklist frasa AI kaku
    lowered = text.lower()
    for phrase in AI_PHRASE_BLACKLIST:
        if phrase in lowered:
            warnings.append(f"[{location}] Frasa AI kaku terdeteksi: '{phrase}'")


def validate_file(path: Path) -> tuple[bool, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        raw = path.read_bytes()
    except OSError as exc:
        return False, [f"Gagal membaca file: {exc}"], []

    try:
        content = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return False, [f"Encoding bukan UTF-8 bersih: {exc}"], []

    if path.suffix.lower() == ".json":
        try:
            parsed = json.loads(content)
        except json.JSONDecodeError as exc:
            errors.append(f"Sintaks JSON tidak valid: baris {exc.lineno} kolom {exc.colno} ({exc.msg})")
            return False, errors, warnings

        for loc, value in iter_strings(parsed):
            check_text_rules(value, loc, errors, warnings)
    else:
        check_text_rules(content, "text", errors, warnings)

    return len(errors) == 0, errors, warnings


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
    parser = argparse.ArgumentParser(description="Validasi file materi UTBK di content/.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", help="Path file tertentu yang akan divalidasi.")
    group.add_argument("--all", action="store_true", help="Validasi semua file di content/.")
    args = parser.parse_args(argv)

    files = collect_files(args.file, args.all)
    if not files:
        print("FAIL: Tidak ada file yang ditemukan untuk divalidasi.")
        return 1

    failed = 0
    for path in files:
        try:
            rel = path.relative_to(REPO_ROOT).as_posix()
        except ValueError:
            rel = str(path)

        if not path.exists():
            print(f"FAIL {rel} — File tidak ditemukan.")
            failed += 1
            continue

        ok, errors, warnings = validate_file(path)
        status = "PASS" if ok else "FAIL"
        warn_suffix = f" ({len(warnings)} warning)" if warnings else ""
        print(f"{status} {rel}{warn_suffix}")
        for err in errors:
            print(f"  [ERROR] {err}")
        for warn in warnings:
            print(f"  [WARN]  {warn}")
        if not ok:
            failed += 1

    total = len(files)
    passed = total - failed
    print(f"\nRingkasan: {passed}/{total} PASS, {failed} FAIL.")
    return 1 if failed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())

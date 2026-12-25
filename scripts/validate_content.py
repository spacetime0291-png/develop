#!/usr/bin/env python3
"""Validator 0-token untuk materi UTBK (100% Python stdlib).

Penggunaan:
  python3 scripts/validate_content.py --all
  python3 scripts/validate_content.py --subtes pu
  python3 scripts/validate_content.py --file content/pu/pu-02-01.json
  python3 scripts/validate_content.py --changed
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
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
    "cara berpikir tutor",
    "data simulasi",
    "prasyarat:",
)

# Inline math $...$ & display math $$...$$
MATH_DISPLAY_RE = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)
MATH_INLINE_RE = re.compile(r"(?<!\\)(?<!\$)\$(?!\$)(.+?)(?<!\\)(?<!\$)\$(?!\$)", re.DOTALL)
# Raw decimal comma inside math like 2,5 without {,}: 2{,}5
RAW_DECIMAL_COMMA_RE = re.compile(r"(?<!\{)\b\d+,\d+\b(?!\})")
# Broken \n followed by eq|eg|ot|abla|u inside math (single-backslash JSON escape)
BROKEN_NEWLINE_LATEX_RE = re.compile(r"\n(?:eq|eg|ot|abla|u)\b")
SVG_BLOCK_RE = re.compile(r"<svg\b[^>]*>.*?</svg>", re.IGNORECASE | re.DOTALL)
# Rumus/simbol ganda pada judul variasi (mis. dua pasang $...$ atau simbol logika berulang)
DOUBLE_FORMULA_RE = re.compile(r"\$[^$]+\$.*\$[^$]+\$")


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
    # 1. Placeholders SVG
    for placeholder in PLACEHOLDER_PATTERNS:
        if placeholder in text:
            errors.append(f"[{location}] Placeholder tertinggal: {placeholder}")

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
                    f"[{location}] Karakter kontrol LaTeX rusak ({label}) di rumus: ${seg[:40]}$"
                )
        if BROKEN_NEWLINE_LATEX_RE.search(seg):
            errors.append(
                f"[{location}] Karakter kontrol LaTeX rusak (\\n + eq/eg/ot/abla/u) di rumus: ${seg[:40]}$"
            )
        for m in RAW_DECIMAL_COMMA_RE.finditer(seg):
            warnings.append(
                f"[{location}] Koma desimal tanpa '{{,}}' di rumus: '{m.group(0)}'"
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

    # 4. Daftar hitam frasa AI & kebocoran internal
    lowered = text.lower()
    for phrase in AI_PHRASE_BLACKLIST:
        if phrase in lowered:
            warnings.append(f"[{location}] Frasa terlarang/internal: '{phrase}'")


def check_editorial_rules(parsed: object, warnings: list[str]) -> None:
    if not isinstance(parsed, dict):
        return
    # Zona 3 jumlah soal ideal = 3 (non-fatal warning)
    z3 = parsed.get("zona_3_uji_pemahaman")
    if isinstance(z3, list) and len(z3) != 3:
        warnings.append(f"[zona_3] Jumlah soal {len(z3)} (standar revisi: tepat 3 soal sulit).")

    # Cek judul variasi tanpa rumus/simbol ganda
    z2 = parsed.get("zona_2_variasi_inti")
    if isinstance(z2, list):
        for idx, var in enumerate(z2, start=1):
            if not isinstance(var, dict):
                continue
            nama = str(var.get("nama_variasi") or "")
            if DOUBLE_FORMULA_RE.search(nama):
                warnings.append(f"[zona_2[{idx}]] Judul variasi memuat rumus ganda: '{nama}'")
            if "prasyarat:" in nama.lower():
                warnings.append(f"[zona_2[{idx}]] Tag internal di judul variasi: '{nama}'")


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
            errors.append(f"JSON tidak valid: baris {exc.lineno} kolom {exc.colno} ({exc.msg})")
            return False, errors, warnings

        for loc, value in iter_strings(parsed):
            check_text_rules(value, loc, errors, warnings)
        check_editorial_rules(parsed, warnings)
    else:
        check_text_rules(content, "text", errors, warnings)

    return len(errors) == 0, errors, warnings


def collect_changed_files() -> list[Path]:
    try:
        res = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
        )
    except (OSError, subprocess.CalledProcessError):
        return []

    found: list[Path] = []
    for line in res.stdout.splitlines():
        if len(line) < 4:
            continue
        rel = line[3:].strip().strip('"')
        if " -> " in rel:
            rel = rel.split(" -> ", 1)[1].strip()
        p = (REPO_ROOT / rel).resolve()
        if (
            p.exists()
            and p.is_file()
            and p.suffix.lower() in SUPPORTED_EXTS
            and CONTENT_DIR in p.parents
        ):
            found.append(p)
    return sorted(set(found))


def collect_files(
    file_arg: str | None,
    subtes_arg: str | None,
    scan_all: bool,
    changed: bool,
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
        return sorted(p for p in d.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)
    if changed:
        return collect_changed_files()
    if scan_all:
        if not CONTENT_DIR.exists():
            return []
        return sorted(p for p in CONTENT_DIR.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED_EXTS)
    return []


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validasi file materi UTBK di content/.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--file", help="Path file tertentu yang akan divalidasi.")
    group.add_argument("--subtes", help="Kode subtes di content/ (mis. pu, pk, lbe).")
    group.add_argument("--all", action="store_true", help="Validasi semua file di content/.")
    group.add_argument("--changed", action="store_true", help="Validasi file di content/ yang berubah menurut git.")
    parser.add_argument("--quiet", action="store_true", help="Hanya tampilkan file FAIL dan ringkasan.")
    args = parser.parse_args(argv)

    files = collect_files(args.file, args.subtes, args.all, args.changed)
    if not files:
        print("INFO: Tidak ada file yang cocok untuk divalidasi.")
        return 0 if args.changed else 1

    failed = 0
    warn_files = 0
    total_warnings = 0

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
        if warnings:
            warn_files += 1
            total_warnings += len(warnings)
        if not ok:
            failed += 1
            print(f"FAIL {rel} ({len(errors)} error, {len(warnings)} warning)")
            for err in errors[:10]:
                print(f"  [ERROR] {err}")
        elif not args.quiet:
            warn_suffix = f" ({len(warnings)} warn)" if warnings else ""
            print(f"PASS {rel}{warn_suffix}")

    total = len(files)
    passed = total - failed
    print(
        f"\nRingkasan: {passed}/{total} PASS, {failed} FAIL, "
        f"{warn_files} file dengan warning ({total_warnings} total warning)."
    )
    return 1 if failed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())

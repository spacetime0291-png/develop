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


TRACKER_PATH = REPO_ROOT / "data" / "tracker_revisi.json"
STRICT_STATUSES = {"revisi_gemini", "validasi_ag", "cek_hp", "final"}
P_VS_Q_RE = re.compile(r"(?:\bp\s*vs\.?\s*q\b|kuantitas\s+p|hubungan.*kuantitas|hubungan\s+antara\s+p\s+dan\s+q)", re.IGNORECASE)
ISIAN_SINGKAT_RE = re.compile(r"(?:isian\s+singkat|short[_\s-]*answer|jawaban\s+singkat)", re.IGNORECASE)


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


def count_valid_svgs(parsed: object) -> int:
    count = 0
    for _, value in iter_strings(parsed):
        for svg_match in SVG_BLOCK_RE.finditer(value):
            try:
                root = ET.fromstring(svg_match.group(0))
            except ET.ParseError:
                continue
            attrs_lower = {k.lower(): v for k, v in root.attrib.items()}
            if "viewbox" in attrs_lower and attrs_lower["viewbox"].strip():
                count += 1
    return count


def check_pattern_rules(
    parsed: object,
    meta: dict | None,
    errors: list[str],
    warnings: list[str],
) -> None:
    if not isinstance(parsed, dict) or not meta:
        return
    status = str(meta.get("status") or "todo").lower()
    is_strict = status in STRICT_STATUSES
    target = errors if is_strict else warnings
    modifiers = set(str(m) for m in (meta.get("modifiers") or []))
    pola = str(meta.get("pola") or "")

    if pola == "MERGED":
        return

    # 1. TABEL_LACI: wajib detail_materi_lengkap ada & seluruh kelompok buka_default: false
    if "TABEL_LACI" in modifiers:
        z1 = parsed.get("zona_1_peta_taktis")
        dml = z1.get("detail_materi_lengkap") if isinstance(z1, dict) else None
        if not isinstance(dml, dict):
            target.append(f"[TABEL_LACI/{status}] Modifier TABEL_LACI wajib memiliki zona_1_peta_taktis.detail_materi_lengkap.")
        else:
            kelompok = dml.get("kelompok")
            if not isinstance(kelompok, list) or len(kelompok) == 0:
                target.append(f"[TABEL_LACI/{status}] detail_materi_lengkap.kelompok kosong atau tidak valid.")
            else:
                open_groups = [
                    str(k.get("nama_kelompok") or f"#{idx}")
                    for idx, k in enumerate(kelompok, start=1)
                    if not isinstance(k, dict) or k.get("buka_default") is not False
                ]
                if open_groups:
                    sample = ", ".join(open_groups[:3])
                    target.append(
                        f"[TABEL_LACI/{status}] Seluruh kelompok detail_materi_lengkap wajib buka_default: false (masih terbuka/tidak false: {sample})."
                    )

    # 2. VISUAL_BERAT: minimal ada 1 <svg> valid (XML valid + viewBox)
    if "VISUAL_BERAT" in modifiers:
        if count_valid_svgs(parsed) < 1:
            target.append(f"[VISUAL_BERAT/{status}] Modifier VISUAL_BERAT wajib memiliki minimal 1 <svg> valid dengan viewBox.")

    # 3. Standar struktur 3 Zona terbaru (ketat untuk status revisi_gemini/validasi_ag/cek_hp/final)
    z1 = parsed.get("zona_1_peta_taktis")
    if isinstance(z1, dict):
        tgb = z1.get("tabel_garis_besar")
        if not isinstance(tgb, dict) or not isinstance(tgb.get("baris"), list) or len(tgb.get("baris") or []) < 1:
            target.append(f"[{pola or 'POLA'}/{status}] zona_1_peta_taktis.tabel_garis_besar wajib ada dan memiliki minimal 1 baris.")

        # T4 untuk LBI/LBE wajib punya stimulus_utama_bersama
        subtes = str(meta.get("subtes") or parsed.get("subtes") or "").upper()
        if pola == "T4" and subtes in {"LBI", "LBE"}:
            stim = z1.get("stimulus_utama_bersama")
            if not isinstance(stim, str) or not stim.strip():
                target.append(f"[T4/{status}] Modul T4 subtes {subtes} wajib memiliki zona_1_peta_taktis.stimulus_utama_bersama.")

    z2 = parsed.get("zona_2_variasi_inti")
    if isinstance(z2, list) and len(z2) > 0:
        non_std_kat = [
            f"V{idx}='{v.get('kategori_variasi')}'"
            for idx, v in enumerate(z2, start=1)
            if isinstance(v, dict) and str(v.get("kategori_variasi") or "") != "Variasi"
        ]
        if non_std_kat:
            target.append(f"[{pola or 'POLA'}/{status}] Seluruh item zona_2_variasi_inti wajib kategori_variasi='Variasi' (ditemukan: {', '.join(non_std_kat[:3])}).")

    rkc = parsed.get("ringkasan_kontras_cepat_markdown")
    if not isinstance(rkc, str) or not rkc.strip():
        target.append(f"[{pola or 'POLA'}/{status}] ringkasan_kontras_cepat_markdown wajib diisi.")

    # T3 wajib minimal 1 soal Isian Singkat di Zona 3
    if pola == "T3":
        z3 = parsed.get("zona_3_uji_pemahaman")
        has_isian = False
        if isinstance(z3, list):
            for soal in z3:
                if not isinstance(soal, dict):
                    continue
                opsi = soal.get("opsi_jawaban")
                tipe = str(soal.get("tipe_soal_utbk") or "")
                pertanyaan = str(soal.get("pertanyaan_markdown") or "")
                if (isinstance(opsi, list) and len(opsi) == 0) or ISIAN_SINGKAT_RE.search(tipe) or ISIAN_SINGKAT_RE.search(pertanyaan):
                    has_isian = True
                    break
        if not has_isian:
            target.append(f"[T3/{status}] Modul pola T3 wajib menyertakan minimal 1 soal Isian Singkat di zona_3_uji_pemahaman.")


def check_editorial_rules(
    parsed: object,
    meta: dict | None,
    errors: list[str],
    warnings: list[str],
) -> None:
    if not isinstance(parsed, dict):
        return
    status = str((meta or {}).get("status") or "todo").lower()
    is_strict = status in STRICT_STATUSES

    # Zona 3 jumlah soal ideal = 3 (non-fatal warning) & validasi opsi adaptif
    z3 = parsed.get("zona_3_uji_pemahaman")
    if isinstance(z3, list):
        if len(z3) != 3:
            warnings.append(f"[zona_3] Jumlah soal {len(z3)} (standar revisi: tepat 3 soal sulit).")
        for idx, soal in enumerate(z3, start=1):
            if not isinstance(soal, dict):
                continue
            opsi = soal.get("opsi_jawaban")
            if not isinstance(opsi, list):
                continue
            n_opsi = len(opsi)
            tipe = str(soal.get("tipe_soal_utbk") or "")
            pertanyaan = str(soal.get("pertanyaan_markdown") or "")
            is_pvq = bool(P_VS_Q_RE.search(tipe) or P_VS_Q_RE.search(pertanyaan))
            is_isian = bool(ISIAN_SINGKAT_RE.search(tipe) or ISIAN_SINGKAT_RE.search(pertanyaan))

            if n_opsi == 5:
                continue
            if n_opsi == 4:
                if is_pvq:
                    continue
                warnings.append(
                    f"[zona_3[{idx}]] Jumlah opsi 4 (diizinkan tanpa warning jika tipe Kuantitas P vs Q; tipe='{tipe}')."
                )
            elif n_opsi == 0:
                if is_isian:
                    continue
                warnings.append(
                    f"[zona_3[{idx}]] opsi_jawaban kosong [] (diizinkan tanpa warning jika tipe Isian Singkat; tipe='{tipe}')."
                )
            else:
                msg = f"[zona_3[{idx}]] Jumlah opsi tidak standar: {n_opsi} (harapkan 5, 4 untuk P vs Q, atau 0 untuk Isian Singkat)."
                if is_strict:
                    errors.append(msg)
                else:
                    warnings.append(msg)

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


def validate_file(
    path: Path,
    tracker_index: dict[str, dict] | None = None,
) -> tuple[bool, list[str], list[str]]:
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

        meta = None
        if tracker_index:
            kode_key = ""
            if isinstance(parsed, dict) and parsed.get("kode_subbab"):
                kode_key = str(parsed["kode_subbab"]).lower()
            else:
                kode_key = path.stem.lower()
            meta = tracker_index.get(kode_key)

        check_editorial_rules(parsed, meta, errors, warnings)
        check_pattern_rules(parsed, meta, errors, warnings)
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

    tracker_index = load_tracker_index()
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

        ok, errors, warnings = validate_file(path, tracker_index)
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

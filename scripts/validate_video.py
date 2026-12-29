#!/usr/bin/env python3
"""Validator 0-token v4.1 untuk CSV & naskah video SkolAce (100% Python stdlib).

Penggunaan:
  python3 scripts/validate_video.py --all
  python3 scripts/validate_video.py --csv-only
  python3 scripts/validate_video.py --episode pu-02-02-p2
  python3 scripts/validate_video.py --file video/scripts/pu-02-02-p2.v4.json
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Iterable

REPO_ROOT = Path(__file__).resolve().parent.parent
VIDEO_DIR = REPO_ROOT / "video"
CSV_PATH = VIDEO_DIR / "master_produksi_v4.csv"
SCRIPTS_DIR = VIDEO_DIR / "scripts"

VALID_SUB_FORMATS = {"V1A", "V1B", "V2A", "V2B", "V3", "V4A", "V4B"}
VALID_MODIFIERS = {"VISUAL_FIRST", "BILINGUAL_EN", "MINI_MATRIKS"}
VALID_COMPONENTS = {
    "DirectOpener",
    "ChapterHeader",
    "RuleContrastDiff",
    "LogicArrowVenn",
    "StepMathBoard",
    "GeoGraphCanvas",
    "LiveTraceTable",
    "DataFilterCard",
    "ThreeStageModel",
    "XRaySnippetBox",
    "QuickCheckBar",
    "EndCard",
}
VALID_SFX = {
    "sfx_chime",
    "sfx_cross",
    "sfx_pop",
    "sfx_swipe",
    "sfx_tick",
    "sfx_whoosh",
}

BANNED_GIMMICK_PHRASES = (
    "pernahkah kamu",
    "mari kita kuasai",
    "mari kuasai",
    "mari kita bedah",
    "aturan emas",
    "kunci emas",
    "data simulasi",
    "halo teman-teman",
    "halo semuanya",
    "di video kali ini",
    "selamat datang di",
)

BANNED_CTA_PHRASES = (
    "subscribe",
    "like dan share",
    "klik link",
    "kunjungi website",
    "skoles",
    "tulis di kolom komentar",
)

BANNED_FILLER_PROPS = (
    "amati bentuk",
    "baca visual dulu",
    "selalu jaga konsistensi",
    "cocokkan titik potong",
)

MATH_DISPLAY_RE = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)
MATH_INLINE_RE = re.compile(r"(?<!\\)(?<!\$)\$(?!\$)(.+?)(?<!\\)(?<!\$)\$(?!\$)", re.DOTALL)
BROKEN_NEWLINE_LATEX_RE = re.compile(r"\n(?:eq|eg|ot|abla|u)\b")
WORD_RE = re.compile(r"[0-9A-Za-zÀ-ÿ]+(?:[-'][0-9A-Za-zÀ-ÿ]+)*")


def count_words(text: str) -> int:
    return len(WORD_RE.findall(text or ""))


def iter_strings(obj: object, prefix: str = "$") -> Iterable[tuple[str, str]]:
    if isinstance(obj, str):
        yield prefix, obj
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            yield from iter_strings(item, f"{prefix}[{idx}]")
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from iter_strings(v, f"{prefix}.{k}")


def load_csv_rows() -> tuple[list[dict[str, str]], list[str]]:
    errors: list[str] = []
    if not CSV_PATH.exists():
        return [], [f"CSV tidak ditemukan: {CSV_PATH}"]
    with CSV_PATH.open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        errors.append("master_produksi_v4.csv kosong.")
    return rows, errors


def validate_csv(rows: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    ep_ids = {r.get("episode_id", "").strip() for r in rows}
    seen: set[str] = set()
    prioritas_count = 0

    for idx, row in enumerate(rows, start=2):
        ep = row.get("episode_id", "").strip()
        if not ep:
            errors.append(f"[CSV:{idx}] episode_id kosong.")
            continue
        if ep in seen:
            errors.append(f"[CSV:{idx}] Duplikat episode_id '{ep}'.")
        seen.add(ep)

        sf = row.get("sub_format", "").strip()
        if sf not in VALID_SUB_FORMATS:
            errors.append(f"[CSV:{idx} {ep}] sub_format tidak valid: '{sf}'.")

        raw_mods = row.get("modifiers", "").strip()
        if raw_mods and raw_mods.upper() != "NONE":
            for m in raw_mods.split("|"):
                if m.strip() not in VALID_MODIFIERS:
                    errors.append(f"[CSV:{idx} {ep}] modifier tidak valid: '{m}'.")

        try:
            w_min = int(row.get("word_min") or 0)
            w_max = int(row.get("word_max") or 0)
            n_sub = int(row.get("jumlah_subpola") or 0)
        except ValueError:
            errors.append(f"[CSV:{idx} {ep}] word_min/word_max/jumlah_subpola harus integer.")
            continue

        if w_max > 1050:
            errors.append(f"[CSV:{idx} {ep}] word_max={w_max} melampaui batas keras 1050 kata.")
        if w_min >= w_max or n_sub < 1:
            errors.append(f"[CSV:{idx} {ep}] rentang kata/jumlah_subpola tidak valid ({w_min}..{w_max}, n={n_sub}).")
        else:
            bobot = row.get("bobot_subpola", "").strip().upper()
            mid_core = max(0.0, ((w_min + w_max) / 2.0) - 220.0) / n_sub
            if bobot == "B2":
                if mid_core < 140:
                    warnings.append(f"[CSV:{idx} {ep}] Potensi OVERLOAD B2 ({mid_core:.0f} kata/subpola < 140).")
                elif mid_core > 280:
                    warnings.append(f"[CSV:{idx} {ep}] Potensi BLOAT B2 ({mid_core:.0f} kata/subpola > 280).")
            elif bobot == "B1":
                if mid_core < 95:
                    warnings.append(f"[CSV:{idx} {ep}] Potensi OVERLOAD B1 ({mid_core:.0f} kata/subpola < 95).")
                elif mid_core > 190:
                    warnings.append(f"[CSV:{idx} {ep}] Potensi BLOAT B1 ({mid_core:.0f} kata/subpola > 190).")

        role = row.get("peran_sampel_video", "").strip()
        ref = row.get("patokan_video_rujukan", "").strip()
        prio = row.get("sampel_video_prioritas", "").strip().lower()
        if prio == "true":
            prioritas_count += 1
        if role == "kloning_patokan":
            if not ref or ref not in ep_ids:
                errors.append(f"[CSV:{idx} {ep}] kloning_patokan merujuk patokan tidak valid: '{ref}'.")
            if prio == "true":
                errors.append(f"[CSV:{idx} {ep}] kloning_patokan tidak boleh sampel_video_prioritas=true.")
        elif role in {"patokan_klaster", "unik_manual"}:
            if prio != "true":
                errors.append(f"[CSV:{idx} {ep}] {role} wajib sampel_video_prioritas=true.")
        else:
            errors.append(f"[CSV:{idx} {ep}] peran_sampel_video tidak valid: '{role}'.")

    if prioritas_count == 0:
        errors.append("[CSV] Tidak ada episode sampel_video_prioritas=true.")
    return errors, warnings


def _check_latex_and_svg(props: dict, loc: str, errors: list[str]) -> None:
    for p_loc, val in iter_strings(props, loc):
        for seg in [m.group(1) for m in MATH_DISPLAY_RE.finditer(val)] + [
            m.group(1) for m in MATH_INLINE_RE.finditer(MATH_DISPLAY_RE.sub("", val))
        ]:
            for ch, lbl in (("\t", "\\t"), ("\r", "\\r"), ("\f", "\\f"), ("\b", "\\b")):
                if ch in seg:
                    errors.append(f"[{p_loc}] Karakter kontrol LaTeX rusak ({lbl}): ${seg[:40]}$")
            if BROKEN_NEWLINE_LATEX_RE.search(seg):
                errors.append(f"[{p_loc}] Karakter kontrol LaTeX rusak (\\n) di rumus: ${seg[:40]}$")
    raw_svg = props.get("raw_svg")
    if isinstance(raw_svg, str) and raw_svg.strip():
        low_svg = raw_svg.lower()
        if "<script" in low_svg or re.search(r"\bon[a-z]+\s*=", low_svg):
            errors.append(f"[{loc}.raw_svg] Dilarang memuat <script> atau event handler on*=.")
        try:
            root = ET.fromstring(raw_svg)
            attrs = {k.lower(): v for k, v in root.attrib.items()}
            if not attrs.get("viewbox", "").strip():
                errors.append(f"[{loc}.raw_svg] SVG wajib memiliki atribut viewBox.")
        except ET.ParseError as exc:
            errors.append(f"[{loc}.raw_svg] XML SVG tidak valid: {exc}")


def validate_script_file(
    path: Path,
    csv_index: dict[str, dict[str, str]],
) -> tuple[bool, list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        return False, [f"Gagal parse JSON: {exc}"], []

    if not isinstance(data, dict):
        return False, ["Root JSON wajib berupa objek."], []

    ep_id = str(data.get("episode_id") or "").strip()
    if not ep_id:
        errors.append("episode_id wajib diisi.")
    judul = str(data.get("judul") or "").strip()
    if not judul or len(judul) > 80:
        errors.append(f"judul wajib 1..80 karakter (ditemukan {len(judul)}).")

    sf = str(data.get("sub_format") or "").strip()
    if sf not in VALID_SUB_FORMATS:
        errors.append(f"sub_format tidak valid: '{sf}'.")

    csv_row = csv_index.get(ep_id)
    if csv_row:
        if csv_row.get("sub_format", "").strip() != sf:
            errors.append(f"sub_format '{sf}' tidak cocok CSV ('{csv_row.get('sub_format')}').")
        if str(data.get("voice") or "").strip() != csv_row.get("voice", "").strip():
            errors.append(f"voice '{data.get('voice')}' tidak cocok CSV ('{csv_row.get('voice')}').")
        if str(data.get("style_key") or "").strip() != csv_row.get("style_key", "").strip():
            errors.append(f"style_key '{data.get('style_key')}' tidak cocok CSV ('{csv_row.get('style_key')}').")
    else:
        warnings.append(f"episode_id '{ep_id}' tidak ditemukan di master_produksi_v4.csv.")

    segments = data.get("segments")
    if not isinstance(segments, list) or len(segments) < 3:
        errors.append("segments wajib array minimal 3 segmen.")
        return False, errors, warnings

    total_words = 0
    core_words = 0
    has_opener = False
    has_quiz = False
    seen_seg_ids: set[str] = set()
    prev_comp = ""
    same_comp_streak = 0
    three_stage_count = 0

    for idx, seg in enumerate(segments, start=1):
        if not isinstance(seg, dict):
            errors.append(f"[segments[{idx}]] Harus objek.")
            continue
        seg_id = str(seg.get("seg_id") or f"#{idx}").strip()
        if seg_id in seen_seg_ids:
            errors.append(f"[{seg_id}] Duplikat seg_id.")
        seen_seg_ids.add(seg_id)

        comp = str(seg.get("component") or "").strip()
        if comp not in VALID_COMPONENTS:
            errors.append(f"[{seg_id}] component tidak valid: '{comp}'.")
        if comp == prev_comp and comp:
            same_comp_streak += 1
            if same_comp_streak > 3:
                warnings.append(f"[{seg_id}] Monoton visual: '{comp}' muncul {same_comp_streak}x berturut-turut (maks 3x).")
        else:
            prev_comp = comp
            same_comp_streak = 1
        if comp == "ThreeStageModel":
            three_stage_count += 1

        sfx = seg.get("sfx")
        if isinstance(sfx, str) and sfx.strip():
            clean_sfx = sfx.strip().lower().replace("sfx/", "").replace(".wav", "")
            if clean_sfx not in VALID_SFX:
                errors.append(f"[{seg_id}] sfx tidak dikenal: '{sfx}'.")

        tts = str(seg.get("narration_tts") or "").strip()
        if not tts:
            errors.append(f"[{seg_id}] narration_tts kosong.")
        w_cnt = count_words(tts)
        total_words += w_cnt
        role = str(seg.get("role") or "").strip().lower()
        if role == "core":
            core_words += w_cnt

        low_tts = tts.lower()
        for ph in BANNED_GIMMICK_PHRASES:
            if ph in low_tts:
                errors.append(f"[{seg_id}] Frasa gimmick terlarang di TTS: '{ph}'.")
        for ph in BANNED_CTA_PHRASES:
            if ph in low_tts:
                errors.append(f"[{seg_id}] CTA lisan / ejaan terlarang di TTS: '{ph}'.")
        if "$" in tts or "\\frac" in tts:
            warnings.append(f"[{seg_id}] Simbol LaTeX/dolar ditemukan di narration_tts (sebaiknya ucapan natural).")
        for sent in re.split(r"[.!?]+", tts):
            sw = count_words(sent)
            if sw > 26:
                warnings.append(f"[{seg_id}] Kalimat TTS terlalu panjang ({sw} kata > 26; target lisan 12-16 kata).")

        anchors = seg.get("reveal_anchors")
        if not isinstance(anchors, list) or len(anchors) == 0:
            errors.append(f"[{seg_id}] reveal_anchors wajib array non-kosong.")
        else:
            for a in anchors:
                a_str = str(a or "").strip()
                if not a_str or a_str.lower() not in low_tts:
                    warnings.append(f"[{seg_id}] reveal_anchor '{a_str}' tidak ditemukan persis di narration_tts.")

        props = seg.get("props")
        if not isinstance(props, dict):
            errors.append(f"[{seg_id}] props wajib objek.")
            props = {}
        else:
            _check_latex_and_svg(props, f"{seg_id}.props", errors)
            for p_loc, p_val in iter_strings(props, f"{seg_id}.props"):
                low_p = p_val.lower()
                for fl in BANNED_FILLER_PROPS:
                    if fl in low_p:
                        warnings.append(f"[{p_loc}] Teks filler generik terlarang: '{fl}'.")

        if comp == "DirectOpener" or role == "opener":
            has_opener = True
            if w_cnt < 28 or w_cnt > 50:
                warnings.append(f"[{seg_id}] Panjang DirectOpener {w_cnt} kata (target ketat 30-45 kata).")

        if comp == "QuickCheckBar" or role == "quiz":
            has_quiz = True
            q_kind = str(props.get("kind") or "").strip().lower()
            cd = props.get("countdown_sec")
            if q_kind not in {"verbal", "calc"}:
                errors.append(f"[{seg_id}] QuickCheckBar.kind wajib 'verbal' atau 'calc' (ditemukan: '{q_kind}').")
            if cd not in (5, 5.0, 7, 7.0):
                errors.append(f"[{seg_id}] QuickCheckBar.countdown_sec wajib 5.0 (verbal) atau 7.0 (calc), ditemukan: {cd}.")
            elif (q_kind == "verbal" and cd not in (5, 5.0)) or (q_kind == "calc" and cd not in (7, 7.0)):
                errors.append(f"[{seg_id}] Ketidakcocokan kind='{q_kind}' dengan countdown_sec={cd}.")
            if "[pause_5s]" not in low_tts and "[pause_7s]" not in low_tts:
                warnings.append(f"[{seg_id}] QuickCheckBar TTS wajib memuat penanda potong [PAUSE_5S] atau [PAUSE_7S] sebelum kunci jawaban.")
            if "pause" not in low_tts and "jeda" not in low_tts:
                warnings.append(f"[{seg_id}] QuickCheckBar TTS disarankan menyebut aba-aba pause/jeda.")

    if sf == "V3" and three_stage_count > 2:
        warnings.append(f"Redundansi V3: ThreeStageModel dipakai {three_stage_count}x (maks 2x di anchor/recap, dilarang per sub-pola).")

    if not has_opener:
        errors.append("Belum ada segmen DirectOpener.")
    if not has_quiz:
        errors.append("Belum ada segmen QuickCheckBar.")

    if total_words > 1050:
        errors.append(f"Total kata {total_words} melampaui batas keras 1050 kata (~7:00 mnt).")

    if csv_row:
        w_min = int(csv_row.get("word_min") or 0)
        w_max = int(csv_row.get("word_max") or 1050)
        n_sub = int(csv_row.get("jumlah_subpola") or 1)
        bobot = csv_row.get("bobot_subpola", "").strip().upper()
        if total_words < w_min - 40 or total_words > w_max + 40:
            warnings.append(f"Total kata {total_words} di luar rentang CSV ({w_min}..{w_max}).")
        avg_core = core_words / max(1, n_sub)
        if bobot == "B2" and avg_core < 140:
            warnings.append(f"Flag OVERLOAD B2: blok core {avg_core:.0f} kata/subpola (< 140).")
        elif bobot == "B2" and avg_core > 280:
            warnings.append(f"Flag BLOAT B2: blok core {avg_core:.0f} kata/subpola (> 280).")
        elif bobot == "B1" and avg_core < 95:
            warnings.append(f"Flag OVERLOAD B1: blok core {avg_core:.0f} kata/subpola (< 95).")
        elif bobot == "B1" and avg_core > 190:
            warnings.append(f"Flag BLOAT B1: blok core {avg_core:.0f} kata/subpola (> 190).")

    return len(errors) == 0, errors, warnings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validasi CSV & naskah video v4.1 (0-token stdlib).")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--all", action="store_true", help="Validasi master_produksi_v4.csv + seluruh *.v4.json.")
    group.add_argument("--csv-only", action="store_true", help="Validasi master_produksi_v4.csv saja.")
    group.add_argument("--episode", help="Validasi 1 episode ID (mis. pu-02-02-p2).")
    group.add_argument("--file", help="Validasi 1 file *.v4.json tertentu.")
    args = parser.parse_args(argv)

    rows, load_errs = load_csv_rows()
    if load_errs:
        for e in load_errs:
            print(f"FAIL CSV: {e}")
        return 1

    csv_errs, csv_warns = validate_csv(rows)
    if csv_errs:
        print(f"FAIL video/master_produksi_v4.csv ({len(csv_errs)} error, {len(csv_warns)} warn)")
        for e in csv_errs[:15]:
            print(f"  [ERROR] {e}")
    else:
        print(f"PASS video/master_produksi_v4.csv ({len(rows)} ep, {len(csv_warns)} warn)")

    if args.csv_only:
        return 1 if csv_errs else 0

    csv_index = {r["episode_id"].strip(): r for r in rows if r.get("episode_id")}
    if args.file:
        p = Path(args.file)
        files = [p if p.is_absolute() else (REPO_ROOT / p).resolve()]
    elif args.episode:
        files = [SCRIPTS_DIR / f"{args.episode.strip()}.v4.json"]
    else:
        files = sorted(SCRIPTS_DIR.glob("*.v4.json")) if SCRIPTS_DIR.is_dir() else []

    failed = 1 if csv_errs else 0
    for fpath in files:
        rel = fpath.relative_to(REPO_ROOT).as_posix() if REPO_ROOT in fpath.parents else str(fpath)
        if not fpath.exists():
            print(f"FAIL {rel} — File tidak ditemukan.")
            failed += 1
            continue
        ok, errs, warns = validate_script_file(fpath, csv_index)
        if not ok:
            failed += 1
            print(f"FAIL {rel} ({len(errs)} error, {len(warns)} warn)")
            for e in errs[:12]:
                print(f"  [ERROR] {e}")
        else:
            ws = f" ({len(warns)} warn)" if warns else ""
            print(f"PASS {rel}{ws}")
            for w in warns[:5]:
                print(f"  [WARN] {w}")

    print(f"\nRingkasan: {len(files)} file naskah dicek, failed={failed}.")
    return 1 if failed > 0 else 0


if __name__ == "__main__":
    sys.exit(main())

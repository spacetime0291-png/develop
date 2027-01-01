#!/usr/bin/env python3
"""Validator 0-token v2 untuk materi UTBK (100% Python stdlib).

Aturan v2 (V1-V9) otomatis menjadi ERROR untuk status STRICT_STATUSES
(`revisi_gemini`, `validasi_ag`, `cek_hp`, `final`) dan WARNING untuk `todo`.

Penggunaan:
  python3 scripts/validate_content.py --all
  python3 scripts/validate_content.py --subtes pu
  python3 scripts/validate_content.py --file content/ppu/ppu-02-01.json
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
TRACKER_PATH = REPO_ROOT / "data" / "tracker_revisi.json"

SUPPORTED_EXTS = {".json", ".md", ".txt"}
STRICT_STATUSES = {"revisi_gemini", "validasi_ag", "cek_hp", "final"}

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

INTERNAL_LEAK_RE = re.compile(
    r"(?:\bmerge\s+[a-z]{2,3}-\d{2}-\d{2}\b|\bgabungan\s+`?[a-z]{2,3}-\d{2}-\d{2}`?|\bcakupan\s+gabungan\b|\bzona\s+[123]\b|\bpola\s+t[1-4][ab]?\b)",
    re.IGNORECASE,
)

PPU_PBM_JARGON_BLACKLIST = (
    "alomorf",
    "ekasuku",
    "afiks leksikal",
    "verba transitif",
    "verba intransitif",
    "verba kausatif",
    "benefaktif",
    "diatesis",
    "kopula",
    "hiperkorek",
    "endosentris",
    "eksosentris",
    "dwipurwa",
    "dwilingga",
    "salin suara",
    "pasif adversatif",
    "sinestesia",
)

MATH_DISPLAY_RE = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)
MATH_INLINE_RE = re.compile(r"(?<!\\)(?<!\$)\$(?!\$)(.+?)(?<!\\)(?<!\$)\$(?!\$)", re.DOTALL)
RAW_DECIMAL_COMMA_RE = re.compile(r"(?<!\{)(?<!\()\b\d+,\d+(?=[a-zA-Z\\]|\b)(?!\})")
BROKEN_NEWLINE_LATEX_RE = re.compile(r"\n(?:eq|eg|ot|abla|u)\b")
SVG_BLOCK_RE = re.compile(r"<svg\b[^>]*>.*?</svg>", re.IGNORECASE | re.DOTALL)
MERMAID_FENCE_RE = re.compile(r"```mermaid\b", re.IGNORECASE)
DOUBLE_FORMULA_RE = re.compile(r"\$[^$]+\$.*\$[^$]+\$")
BOLD_SPAN_RE = re.compile(r"\*\*((?:(?!\*\*)[^\n])+?)\*\*")
INLINE_ITALIC_RE = re.compile(r"(?<!\*)\*([^*\n]+)\*(?!\*)")
BROKEN_TRIPLE_BOLD_RE = re.compile(r"\*\*\*[^*\n]+\*\*[^*\n]+\*")
DUP_KUNCI_RE = re.compile(r"^\s*\*\*Kunci(?:\s+Jawaban)?\s*:\s*[^*\n]{1,40}\*\*", re.IGNORECASE)
EMBEDDED_PERTANYAAN_RE = re.compile(r"\*\*Pertanyaan\s*:?\*\*", re.IGNORECASE)
FONT_SIZE_RE = re.compile(r"font-size\s*=\s*['\"]?([0-9.]+)", re.IGNORECASE)
VIEWBOX_WH_RE = re.compile(r"^\s*[0-9.\-]+\s+[0-9.\-]+\s+([0-9.]+)\s+([0-9.]+)\s*$")
SVG_TEXT_RE = re.compile(r"<text[^>]*>(.*?)</text>", re.IGNORECASE | re.DOTALL)
DIST_OPSI_RE = re.compile(r"(?:\bopsi\s+[a-e]\b|\bpilihan\s+[a-e]\b|^[a-e]\.\s+salah)", re.IGNORECASE | re.MULTILINE)


def has_nested_bold_italic(text: str) -> bool:
    # Abaikan isi rumus LaTeX ($...$ / $$...$$) dan blok SVG agar * tidak salah hitung.
    cleaned = MATH_DISPLAY_RE.sub("", text)
    cleaned = MATH_INLINE_RE.sub("", cleaned)
    cleaned = SVG_BLOCK_RE.sub("", cleaned)
    if BROKEN_TRIPLE_BOLD_RE.search(cleaned):
        return True
    # Pindai setiap pasangan **...** berurutan; hindari lintas dua span bold terpisah.
    for m in BOLD_SPAN_RE.finditer(cleaned):
        inner = m.group(1)
        if INLINE_ITALIC_RE.search(inner):
            return True
    return False
STOPWORDS = {
    "yang", "dan", "atau", "untuk", "dengan", "pada", "dari", "dalam", "akan",
    "tidak", "bukan", "juga", "sebagai", "karena", "maka", "jika", "bila",
    "adalah", "yaitu", "oleh", "agar", "serta", "saat", "lebih", "kurang",
    "dapat", "harus", "wajib", "sebuah", "satu", "kata", "kalimat",
}

P_VS_Q_RE = re.compile(
    r"(?:\bp\s*vs\.?\s*q\b|kuantitas\s+p|hubungan.*kuantitas|hubungan\s+antara\s+p\s+dan\s+q)",
    re.IGNORECASE,
)
KD_RE = re.compile(r"kecukupan\s+data", re.IGNORECASE)
P1234_RE = re.compile(r"pernyataan\s*\(?1\)?[\s,\-–]+(?:\(?2\)?[\s,\-–]+)?.*4|1-2-3-4", re.IGNORECASE)
ISIAN_SINGKAT_RE = re.compile(r"(?:isian\s+singkat|short[_\s-]*answer|jawaban\s+singkat)", re.IGNORECASE)
BS_RE = re.compile(r"(?:benar[\s_\-]*salah|true[\s_\-]*false)", re.IGNORECASE)
CANONICAL_TGB_KEYS = ("nama_pola", "contoh", "cara_baca", "aturan_salah")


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


def _content_tokens(text: str) -> set[str]:
    words = re.findall(r"[a-zA-Z]{4,}", text.lower())
    return {w for w in words if w not in STOPWORDS}


def normalize_tipe_soal(raw_tipe: str, n_opsi: int, pertanyaan: str = "") -> str:
    t = raw_tipe.strip()
    up = t.upper()
    if up in {"PG_5", "KUANTITAS_PQ", "KECUKUPAN_DATA", "PERNYATAAN_1234", "ISIAN_SINGKAT", "BENAR_SALAH_TABEL"}:
        return up
    if P_VS_Q_RE.search(t) or P_VS_Q_RE.search(pertanyaan):
        return "KUANTITAS_PQ"
    if ISIAN_SINGKAT_RE.search(t) or n_opsi == 0:
        return "ISIAN_SINGKAT"
    if KD_RE.search(t):
        return "KECUKUPAN_DATA"
    if P1234_RE.search(t):
        return "PERNYATAAN_1234"
    if BS_RE.search(t):
        return "BENAR_SALAH_TABEL"
    return "PG_5"


def check_text_rules(
    text: str,
    location: str,
    is_strict: bool,
    errors: list[str],
    warnings: list[str],
) -> None:
    target = errors if is_strict else warnings

    # 1. Placeholders SVG
    for placeholder in PLACEHOLDER_PATTERNS:
        if placeholder in text:
            errors.append(f"[{location}] Placeholder tertinggal: {placeholder}")

    # 2. Broken LaTeX control chars & decimal commas inside math segments
    for seg in extract_math_segments(text):
        for ch, label in (("\t", "\\t"), ("\r", "\\r"), ("\f", "\\f"), ("\b", "\\b")):
            if ch in seg:
                errors.append(f"[{location}] Karakter kontrol LaTeX rusak ({label}) di rumus: ${seg[:40]}$")
        if BROKEN_NEWLINE_LATEX_RE.search(seg):
            errors.append(f"[{location}] Karakter kontrol LaTeX rusak (\\n + eq/eg/ot/abla/u) di rumus: ${seg[:40]}$")
        for m in RAW_DECIMAL_COMMA_RE.finditer(seg):
            target.append(f"[{location}] Koma desimal tanpa '{{,}}' di rumus: '{m.group(0)}'")

    # 3. Markdown hazards (V6): nested **...*...*...** / ***...**...* & fenced mermaid
    if has_nested_bold_italic(text):
        target.append(f"[{location}] [V6] Format markdown bold+italic bersarang/rusak (**...*...*...** atau ***...**...*).")
    if MERMAID_FENCE_RE.search(text):
        target.append(f"[{location}] [V6] Blok Mermaid ditemukan (dilarang; wajib SVG 360px).")

    # 4. Inline SVG XML + viewBox + font-size (V7)
    is_z3 = "zona_3_uji_pemahaman" in location
    for idx, svg_match in enumerate(SVG_BLOCK_RE.finditer(text), start=1):
        svg_raw = svg_match.group(0)
        try:
            root = ET.fromstring(svg_raw)
        except ET.ParseError as exc:
            errors.append(f"[{location}] SVG #{idx} XML tidak valid: {exc}")
            continue
        attrs_lower = {k.lower(): v for k, v in root.attrib.items()}
        vb = attrs_lower.get("viewbox", "").strip()
        if not vb:
            errors.append(f"[{location}] SVG #{idx} tidak memiliki atribut 'viewBox'.")
        else:
            m_vb = VIEWBOX_WH_RE.match(vb)
            if m_vb:
                vb_w = float(m_vb.group(1))
                vb_h = float(m_vb.group(2))
                if vb_w > 360:
                    target.append(f"[{location}] [V7] SVG #{idx} viewBox width={vb_w:g} > 360px.")
                if vb_h > 300:
                    warnings.append(f"[{location}] [V7] SVG #{idx} viewBox height={vb_h:g} > 300px (pertimbangkan dipadatkan).")
        for fs_m in FONT_SIZE_RE.finditer(svg_raw):
            fs_val = float(fs_m.group(1))
            if fs_val < 9.5:
                target.append(f"[{location}] [V7] SVG #{idx} font-size={fs_val:g}px terlalu kecil (< 9.5px di 360px).")
            elif fs_val < 11.0:
                warnings.append(f"[{location}] [V7] SVG #{idx} font-size={fs_val:g}px < 11px (disarankan >= 11px).")
        if is_z3:
            texts_lower = " ".join(SVG_TEXT_RE.findall(svg_raw)).lower()
            if any(tok in texts_lower for tok in ("jawaban", "hasil akhir", "luas arsir =", "data-spoiler")):
                warnings.append(f"[{location}] [V7] Potensi spoiler pada teks SVG Zona 3.")

    # 5. Daftar hitam frasa AI & kebocoran internal (V9)
    lowered = text.lower()
    for phrase in AI_PHRASE_BLACKLIST:
        if phrase in lowered:
            target.append(f"[{location}] [V9] Frasa terlarang/internal: '{phrase}'")
    m_leak = INTERNAL_LEAK_RE.search(text)
    if m_leak:
        target.append(f"[{location}] [V9] Kebocoran label/metadata internal ke teks siswa: '{m_leak.group(0)}'")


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
            if attrs_lower.get("viewbox", "").strip():
                count += 1
    return count


def _check_mermaid_objects(parsed: dict, target: list[str]) -> None:
    def scan_visual(vis: object, loc: str) -> None:
        if isinstance(vis, dict) and str(vis.get("tipe") or "").strip().lower() == "mermaid":
            target.append(f"[{loc}] [V6] visual.tipe='mermaid' dilarang; konversi ke SVG viewBox='0 0 360 H'.")

    z1 = parsed.get("zona_1_peta_taktis")
    if isinstance(z1, dict):
        scan_visual(z1.get("visual"), "zona_1.visual")
    for idx, v in enumerate(parsed.get("zona_2_variasi_inti") or [], start=1):
        if isinstance(v, dict):
            scan_visual(v.get("visual"), f"zona_2[{idx}].visual")
    for idx, s in enumerate(parsed.get("zona_3_uji_pemahaman") or [], start=1):
        if isinstance(s, dict):
            scan_visual(s.get("visual"), f"zona_3[{idx}].visual")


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
    subtes = str(meta.get("subtes") or parsed.get("subtes") or "").upper()

    if pola == "MERGED":
        return

    _check_mermaid_objects(parsed, target)

    z1 = parsed.get("zona_1_peta_taktis")
    z2 = parsed.get("zona_2_variasi_inti")
    z3 = parsed.get("zona_3_uji_pemahaman")
    is_hitungan_padat = str(parsed.get("mode_belajar") or "").strip().lower() == "hitungan_padat"

    # V1: tabel_garis_besar.baris[] wajib key kanonik & larang kolom_1..3 di baris[]
    # (Dikecualikan untuk mode_belajar='hitungan_padat' agar rumus tidak ditumpuk di atas.)
    tgb = z1.get("tabel_garis_besar") if isinstance(z1, dict) else None
    tgb_text = ""
    if is_hitungan_padat:
        if isinstance(tgb, dict) and isinstance(tgb.get("baris"), list) and len(tgb.get("baris") or []) >= 1:
            warnings.append("[hitungan_padat] tabel_garis_besar sebaiknya null; pindahkan rumus ke inti_aturan tiap tab atau laci H-7.")
    elif not isinstance(tgb, dict) or not isinstance(tgb.get("baris"), list) or len(tgb.get("baris") or []) < 1:
        target.append(f"[{pola or 'POLA'}/{status}] [V1] zona_1_peta_taktis.tabel_garis_besar wajib ada minimal 1 baris.")
    else:
        baris = tgb.get("baris") or []
        for idx, b in enumerate(baris, start=1):
            if not isinstance(b, dict):
                target.append(f"[V1] tabel_garis_besar.baris[{idx}] harus berupa objek.")
                continue
            bad_keys = [k for k in ("kolom_1", "kolom_2", "kolom_3") if k in b]
            if bad_keys:
                target.append(
                    f"[V1] tabel_garis_besar.baris[{idx}] memakai key terlarang {', '.join(bad_keys)} (wajib nama_pola, contoh, cara_baca, aturan_salah, contoh_salah)."
                )
            else:
                missing = [k for k in CANONICAL_TGB_KEYS if not str(b.get(k) or "").strip()]
                if missing:
                    target.append(f"[V1] tabel_garis_besar.baris[{idx}] belum mengisi key kanonik: {', '.join(missing)}.")
            for k in ("nama_pola", "contoh", "cara_baca", "aturan_salah", "contoh_salah"):
                val = str(b.get(k) or "").strip()
                tgb_text += " " + val
                if len(val) > 220:
                    warnings.append(f"[V5] tabel_garis_besar.baris[{idx}].{k} terlalu panjang ({len(val)} char > 220).")

    # V5a: konsep_inti_markdown vs tabel_garis_besar (anti-duplikasi)
    if isinstance(z1, dict):
        intro = str(z1.get("konsep_inti_markdown") or "").strip()
        if intro:
            if "| --- |" in intro or "|---|" in intro:
                target.append("[V5] konsep_inti_markdown tidak boleh berisi tabel markdown (duplikasi tabel_garis_besar).")
            elif tgb_text.strip():
                itok = _content_tokens(intro)
                ttok = _content_tokens(tgb_text)
                if itok and ttok and (len(itok & ttok) / len(itok)) >= 0.55:
                    target.append("[V5] konsep_inti_markdown terlalu tumpang tindih dengan tabel_garis_besar (>= 55% token sama).")
            if len(intro) > 480:
                warnings.append(f"[V5] konsep_inti_markdown panjang ({len(intro)} char; target <= 320 char / 2-3 kalimat).")

    # V5b: TABEL_LACI wajib & anti-overlap & batas kepadatan (<= 4 grup x 5 butir)
    if "TABEL_LACI" in modifiers:
        dml = z1.get("detail_materi_lengkap") if isinstance(z1, dict) else None
        if not isinstance(dml, dict):
            target.append(f"[TABEL_LACI/{status}] Wajib memiliki zona_1_peta_taktis.detail_materi_lengkap.")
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
                    target.append(
                        f"[TABEL_LACI/{status}] Seluruh kelompok wajib buka_default: false (masih terbuka: {', '.join(open_groups[:3])})."
                    )
                is_glossary = "glosarium" in str(dml.get("judul_blok") or "").lower()
                raw_dml_labels = dml.get("label_kolom") if isinstance(dml.get("label_kolom"), dict) else {}
                is_pair_list = (
                    bool(raw_dml_labels.get("kolom_1"))
                    and bool(raw_dml_labels.get("kolom_2"))
                    and not str(raw_dml_labels.get("kolom_3") or "").strip()
                )
                if len(kelompok) > 6:
                    target.append(f"[V5] detail_materi_lengkap memiliki {len(kelompok)} kelompok (batas maksimal: 6).")
                total_butir = 0
                dup_hits = 0
                ref_corpus = (tgb_text + " " + json.dumps(z2 or [], ensure_ascii=False)).lower()
                for k in kelompok:
                    if not isinstance(k, dict):
                        continue
                    butir = k.get("butir") or []
                    total_butir += len(butir)
                    cap = 30 if is_pair_list else (12 if (is_glossary and len(kelompok) <= 2) else 10)
                    if len(butir) > cap:
                        target.append(
                            f"[V5] Kelompok '{k.get('nama_kelompok')}' memiliki {len(butir)} butir (maks {cap})."
                        )
                    for b in butir:
                        if not isinstance(b, dict):
                            continue
                        ex = re.sub(r"[*_`]", "", str(b.get("contoh_penerapan") or "")).strip().lower()
                        if len(ex) >= 35 and ex in ref_corpus:
                            dup_hits += 1
                if dup_hits >= 2:
                    warnings.append(f"[V5] Ditemukan {dup_hits} contoh_penerapan laci yang terduplikasi persis di Zona 1/2.")

    # VISUAL_BERAT: minimal 1 SVG valid
    if "VISUAL_BERAT" in modifiers and count_valid_svgs(parsed) < 1:
        target.append(f"[VISUAL_BERAT/{status}] Wajib memiliki minimal 1 <svg> valid dengan viewBox.")

    # V2: zona_2 kategori 'Variasi' & tebak_cepat lengkap
    valid_var_nums: set[int] = set()
    if isinstance(z2, list) and len(z2) > 0:
        non_std_kat = [
            f"V{idx}='{v.get('kategori_variasi')}'"
            for idx, v in enumerate(z2, start=1)
            if isinstance(v, dict) and str(v.get("kategori_variasi") or "") != "Variasi"
        ]
        if non_std_kat:
            target.append(
                f"[{pola or 'POLA'}/{status}] Seluruh zona_2 wajib kategori_variasi='Variasi' (ditemukan: {', '.join(non_std_kat[:3])})."
            )
        for idx, v in enumerate(z2, start=1):
            if not isinstance(v, dict):
                continue
            no = v.get("nomor_variasi")
            if isinstance(no, int) and not isinstance(no, bool):
                valid_var_nums.add(no)
            if is_hitungan_padat:
                ia = v.get("inti_aturan")
                if not isinstance(ia, dict):
                    target.append(f"[zona_2[{idx}]] [HP] inti_aturan wajib ada pada mode hitungan_padat.")
                else:
                    for req_k in ("rumus_latex", "aturan_markdown", "salah_umum"):
                        if not str(ia.get(req_k) or "").strip():
                            target.append(f"[zona_2[{idx}].inti_aturan] [HP] Field '{req_k}' wajib diisi.")
                for ex_key in ("contoh_dasar", "contoh_utbk"):
                    ex = v.get(ex_key)
                    if not isinstance(ex, dict):
                        target.append(f"[zona_2[{idx}]] [HP] {ex_key} wajib ada pada mode hitungan_padat.")
                        continue
                    if not str(ex.get("soal") or "").strip():
                        target.append(f"[zona_2[{idx}].{ex_key}] [HP] Field 'soal' wajib diisi.")
                    steps = ex.get("langkah_vertikal")
                    if not isinstance(steps, list) or len(steps) < 2:
                        target.append(f"[zona_2[{idx}].{ex_key}] [HP] langkah_vertikal wajib list minimal 2 langkah.")
                    else:
                        for si, st in enumerate(steps, start=1):
                            if not isinstance(st, dict) or not str(st.get("operasi") or "").strip() or not str(st.get("alasan") or "").strip():
                                target.append(f"[zona_2[{idx}].{ex_key}.langkah_vertikal[{si}]] [HP] Wajib memuat 'operasi' dan 'alasan'.")
                    if not str(ex.get("hasil_akhir") or "").strip():
                        target.append(f"[zona_2[{idx}].{ex_key}] [HP] Field 'hasil_akhir' wajib diisi.")
                ck = v.get("cek_cepat")
                if not isinstance(ck, dict):
                    target.append(f"[zona_2[{idx}]] [HP] cek_cepat wajib ada di akhir tab.")
                else:
                    q = str(ck.get("pertanyaan") or "").strip()
                    if len(q) < 10:
                        target.append(f"[zona_2[{idx}].cek_cepat] [HP] pertanyaan wajib diisi (>= 10 karakter).")
                    opsi = ck.get("opsi")
                    if not isinstance(opsi, list) or len(opsi) != 3 or any(not str(x or "").strip() for x in opsi):
                        target.append(f"[zona_2[{idx}].cek_cepat] [HP] opsi wajib tepat 3 opsi non-kosong.")
                    ans_idx = ck.get("jawaban_benar_index")
                    if not isinstance(ans_idx, int) or isinstance(ans_idx, bool) or ans_idx not in {0, 1, 2}:
                        target.append(f"[zona_2[{idx}].cek_cepat] [HP] jawaban_benar_index wajib 0, 1, atau 2.")
                    pk = str(ck.get("penjelasan_kilat") or "").strip()
                    if len(pk) < 10:
                        target.append(f"[zona_2[{idx}].cek_cepat] [HP] penjelasan_kilat wajib diisi (>= 10 karakter).")
                continue
            tc = v.get("tebak_cepat")
            if not isinstance(tc, dict):
                target.append(f"[zona_2[{idx}]] [V2] tebak_cepat wajib ada.")
                continue
            q = str(tc.get("pertanyaan") or "").strip()
            if len(q) < 10:
                target.append(f"[zona_2[{idx}]] [V2] tebak_cepat.pertanyaan wajib diisi (>= 10 karakter).")
            opsi = tc.get("opsi")
            if not isinstance(opsi, list) or len(opsi) != 3 or any(not str(x or "").strip() for x in opsi):
                target.append(f"[zona_2[{idx}]] [V2] tebak_cepat.opsi wajib berisi tepat 3 opsi non-kosong.")
            ans_idx = tc.get("jawaban_benar_index")
            if not isinstance(ans_idx, int) or isinstance(ans_idx, bool) or ans_idx not in {0, 1, 2}:
                target.append(f"[zona_2[{idx}]] [V2] tebak_cepat.jawaban_benar_index wajib 0, 1, atau 2.")
            pk = str(tc.get("penjelasan_kilat") or "").strip()
            if len(pk) < 10:
                target.append(f"[zona_2[{idx}]] [V2] tebak_cepat.penjelasan_kilat wajib diisi (>= 10 karakter).")
            stim = str(v.get("stimulus_mini") or "")
            if EMBEDDED_PERTANYAAN_RE.search(stim) and len(q) < 10:
                target.append(f"[zona_2[{idx}]] [V2] '**Pertanyaan:**' masih tertanam di stimulus_mini; pindahkan ke tebak_cepat.pertanyaan.")

    rkc = parsed.get("ringkasan_kontras_cepat_markdown")
    if not isinstance(rkc, str) or not rkc.strip():
        target.append(f"[{pola or 'POLA'}/{status}] ringkasan_kontras_cepat_markdown wajib diisi.")

    # V8: Pemeriksaan khusus per pola
    if pola == "T1B" and isinstance(z2, list):
        has_diff = any(
            isinstance(v, dict) and (isinstance(v.get("kontras_salah_benar"), list) and len(v["kontras_salah_benar"]) > 0 or "salah → benar" in str(v.get("bedah_pola_markdown") or "").lower())
            for v in z2
        )
        if not has_diff:
            target.append("[T1B] [V8] Zona 2 wajib memuat kontras_salah_benar[] atau pasangan 'Salah → Benar'.")

    if pola == "T2A":
        if isinstance(z3, list) and len(z3) >= 2:
            distinct_types = {
                normalize_tipe_soal(
                    str(s.get("tipe_soal_utbk") or ""),
                    len(s.get("opsi_jawaban") or []) if isinstance(s.get("opsi_jawaban"), list) else 0,
                    str(s.get("pertanyaan_markdown") or ""),
                )
                for s in z3
                if isinstance(s, dict)
            }
            if subtes == "PU":
                forbidden_pu = distinct_types & {"KUANTITAS_PQ", "KECUKUPAN_DATA"}
                if forbidden_pu:
                    target.append(
                        f"[T2A/PU] [V8] Subtes PU dilarang memakai format khusus PK: {sorted(forbidden_pu)} (gunakan PG_5 + ISIAN_SINGKAT/BENAR_SALAH_TABEL)."
                    )
                if len(distinct_types) < 2:
                    target.append(
                        f"[T2A/PU] [V8] Zona 3 PU Kuantitatif wajib merotasi >= 2 format sah PU (mis. PG_5 + ISIAN_SINGKAT/BENAR_SALAH_TABEL; ditemukan: {sorted(distinct_types)})."
                    )
            elif len(distinct_types) < 2:
                target.append(f"[T2A] [V8] Zona 3 wajib merotasi >= 2 format soal PK berbeda (ditemukan: {sorted(distinct_types)}).")
        if isinstance(z2, list) and not is_hitungan_padat:
            for idx, v in enumerate(z2, start=1):
                if not isinstance(v, dict):
                    continue
                eq_lines = sum(
                    1
                    for ln in str(v.get("bedah_pola_markdown") or "").splitlines()
                    if "=" in ln and ("$" in ln or re.search(r"\d", ln))
                )
                if eq_lines < 2:
                    warnings.append(f"[T2A] [V8] zona_2[{idx}].bedah_pola_markdown sebaiknya memuat >= 2 baris hitung vertikal.")

    if pola == "T2B" and isinstance(z2, list):
        has_trace = any(
            isinstance(v, dict) and (
                (isinstance(v.get("trace_table"), dict) and bool(v["trace_table"].get("rows")))
                or ("| --- |" in str(v.get("bedah_pola_markdown") or ""))
                or ("langkah" in str(v.get("bedah_pola_markdown") or "").lower())
            )
            for v in z2
        )
        if not has_trace:
            target.append("[T2B] [V8] Zona 2 wajib memuat trace_table / tabel slot / langkah dekoding.")

    if pola == "T3":
        if subtes == "LBI":
            # Khusus lbi-02-04 (Infografik & Teks Multimodal): verifikasi data grafik tanpa paksaan hitungan/pembulatan PM.
            if isinstance(z3, list) and len(z3) >= 2:
                lbi_t3_types = {
                    normalize_tipe_soal(
                        str(s.get("tipe_soal_utbk") or ""),
                        len(s.get("opsi_jawaban") or []) if isinstance(s.get("opsi_jawaban"), list) else 0,
                        str(s.get("pertanyaan_markdown") or ""),
                    )
                    for s in z3
                    if isinstance(s, dict)
                }
                if not (lbi_t3_types & {"PG_5", "BENAR_SALAH_TABEL"}):
                    target.append("[T3/LBI] [V8] Modul infografik LBI wajib menyertakan soal PG_5/BENAR_SALAH_TABEL berbasis data visual.")
        else:
            has_isian = False
            if isinstance(z3, list):
                for soal in z3:
                    if not isinstance(soal, dict):
                        continue
                    opsi = soal.get("opsi_jawaban")
                    n_op = len(opsi) if isinstance(opsi, list) else 0
                    if normalize_tipe_soal(str(soal.get("tipe_soal_utbk") or ""), n_op, str(soal.get("pertanyaan_markdown") or "")) == "ISIAN_SINGKAT":
                        has_isian = True
                        break
            if not has_isian:
                target.append("[T3] [V8] Modul T3 wajib menyertakan minimal 1 soal ISIAN_SINGKAT di zona_3_uji_pemahaman.")
            if isinstance(z2, list) and z2:
                v0_text = str(z2[0].get("bedah_pola_markdown") or "").lower() if isinstance(z2[0], dict) else ""
                markers = sum(
                    1 for kw in ("data", "model", "hitung", ("kewajaran", "pembulatan"))
                    if (any(x in v0_text for x in kw) if isinstance(kw, tuple) else kw in v0_text)
                )
                if markers < 3:
                    warnings.append("[T3] [V8] Variasi T3 disarankan memuat 4 langkah (Data Kunci → Model → Hitung → Cek Kewajaran/Pembulatan).")

    if pola == "T4":
        if subtes in {"LBI", "LBE"}:
            stim = z1.get("stimulus_utama_bersama") if isinstance(z1, dict) else None
            if not isinstance(stim, str) or not stim.strip():
                target.append(f"[T4/{status}] [V8] Modul T4 subtes {subtes} wajib memiliki stimulus_utama_bersama.")
        if isinstance(z3, list):
            for idx, s in enumerate(z3, start=1):
                if not isinstance(s, dict):
                    continue
                bedah = str(s.get("bedah_cepat_markdown") or "")
                n_opsi = len(s.get("opsi_jawaban") or []) if isinstance(s.get("opsi_jawaban"), list) else 0
                if n_opsi >= 4 and len(DIST_OPSI_RE.findall(bedah)) < 3:
                    warnings.append(f"[T4] [V8] zona_3[{idx}] disarankan mengulas seluruh 4 pengecoh secara eksplisit.")

    # V9b: Jargon linguistik kampus terlarang di PPU/PBM
    if subtes in {"PPU", "PBM"}:
        for loc, val in iter_strings(parsed):
            low = val.lower()
            for jrg in PPU_PBM_JARGON_BLACKLIST:
                if jrg in low:
                    target.append(f"[{loc}] [V9] Jargon linguistik kampus terlarang di {subtes}: '{jrg}'")

    # V10: Anti-Kloning Zona 2 -> Zona 3 (angka/skenario kembar menghancurkan uji transfer)
    if isinstance(z2, list) and isinstance(z3, list):
        z2_profiles: list[tuple[int, set[str], set[str]]] = []
        for idx_v, v in enumerate(z2, start=1):
            if not isinstance(v, dict):
                continue
            v_blob = " ".join(
                str(v.get(k) or "") for k in ("stimulus_mini", "bedah_pola_markdown")
            ) + " " + json.dumps(v.get("tebak_cepat") or {}, ensure_ascii=False)
            if is_hitungan_padat:
                v_blob += " " + json.dumps(
                    {k: v.get(k) for k in ("inti_aturan", "contoh_dasar", "contoh_utbk", "cek_cepat")},
                    ensure_ascii=False,
                )
            nums = {n for n in re.findall(r"\b\d+(?:[.,]\d+)?\b", v_blob) if len(n) >= 2 or n in {"3", "4", "5", "6", "7", "8", "9"}}
            toks = _content_tokens(v_blob)
            z2_profiles.append((idx_v, nums, toks))
        for idx_s, s in enumerate(z3, start=1):
            if not isinstance(s, dict):
                continue
            s_q = str(s.get("pertanyaan_markdown") or "")
            s_nums = {n for n in re.findall(r"\b\d+(?:[.,]\d+)?\b", s_q) if len(n) >= 2 or n in {"3", "4", "5", "6", "7", "8", "9"}}
            s_toks = _content_tokens(s_q)
            for idx_v, v_nums, v_toks in z2_profiles:
                if len(s_nums) >= 4 and len(s_nums & v_nums) / len(s_nums) >= 0.70:
                    target.append(
                        f"[zona_3[{idx_s}]] [V10] Dugaan kloning angka Zona 2 V{idx_v} ke Zona 3 ({len(s_nums & v_nums)}/{len(s_nums)} angka sama)."
                    )
                    break
                if len(s_toks) >= 8 and len(s_toks & v_toks) / len(s_toks) >= 0.72:
                    warnings.append(
                        f"[zona_3[{idx_s}]] [V10] Pertanyaan Zona 3 sangat mirip Zona 2 V{idx_v} ({len(s_toks & v_toks)}/{len(s_toks)} token sama); cek risiko kloning."
                    )
                    break

    # Simpan valid_var_nums di check_editorial_rules lewat pemanggilan eksplisit di validate_file
    _ = valid_var_nums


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
    target = errors if is_strict else warnings

    z2 = parsed.get("zona_2_variasi_inti")
    valid_var_nums: set[int] = set()
    if isinstance(z2, list):
        for idx, var in enumerate(z2, start=1):
            if not isinstance(var, dict):
                continue
            no = var.get("nomor_variasi")
            if isinstance(no, int) and not isinstance(no, bool):
                valid_var_nums.add(no)
            nama = str(var.get("nama_variasi") or "")
            if DOUBLE_FORMULA_RE.search(nama):
                warnings.append(f"[zona_2[{idx}]] Judul variasi memuat rumus ganda: '{nama}'")
            if "prasyarat:" in nama.lower():
                target.append(f"[zona_2[{idx}]] Tag internal di judul variasi: '{nama}'")

    # Zona 3 jumlah soal ideal = 3, validasi V3 (tipe vs opsi & kunci), V4 (menguji_variasi_ke), V6 (dup Kunci)
    z3 = parsed.get("zona_3_uji_pemahaman")
    if isinstance(z3, list):
        if len(z3) != 3:
            warnings.append(f"[zona_3] Jumlah soal {len(z3)} (standar revisi: tepat 3 soal sulit).")
        for idx, soal in enumerate(z3, start=1):
            if not isinstance(soal, dict):
                continue
            # V4: menguji_variasi_ke wajib list[int] non-kosong & valid
            mv = soal.get("menguji_variasi_ke")
            if not isinstance(mv, list) or len(mv) == 0:
                target.append(
                    f"[zona_3[{idx}]] [V4] menguji_variasi_ke wajib array integer non-kosong (ditemukan {type(mv).__name__})."
                )
            else:
                bad_refs = [
                    x for x in mv
                    if not isinstance(x, int) or isinstance(x, bool) or (valid_var_nums and x not in valid_var_nums)
                ]
                if bad_refs:
                    target.append(f"[zona_3[{idx}]] [V4] menguji_variasi_ke memuat referensi tidak valid: {bad_refs}.")

            opsi = soal.get("opsi_jawaban")
            if not isinstance(opsi, list):
                target.append(f"[zona_3[{idx}]] [V3] opsi_jawaban wajib list.")
                continue
            n_opsi = len(opsi)
            raw_tipe = str(soal.get("tipe_soal_utbk") or "")
            pertanyaan = str(soal.get("pertanyaan_markdown") or "")
            tipe = normalize_tipe_soal(raw_tipe, n_opsi, pertanyaan)
            kunci = str(soal.get("kunci_jawaban") or "").strip()

            if tipe == "KUANTITAS_PQ":
                if n_opsi != 4:
                    target.append(f"[zona_3[{idx}]] [V3] KUANTITAS_PQ wajib tepat 4 opsi A–D (ditemukan {n_opsi} opsi; tipe='{raw_tipe}').")
                if kunci.upper() not in {"A", "B", "C", "D"}:
                    target.append(f"[zona_3[{idx}]] [V3] Kunci KUANTITAS_PQ wajib A–D (ditemukan '{kunci}').")
            elif tipe == "ISIAN_SINGKAT":
                if n_opsi != 0:
                    target.append(f"[zona_3[{idx}]] [V3] ISIAN_SINGKAT wajib opsi_jawaban=[] (ditemukan {n_opsi} opsi).")
                if not kunci:
                    target.append(f"[zona_3[{idx}]] [V3] Kunci ISIAN_SINGKAT wajib diisi.")
            elif tipe in {"PG_5", "KECUKUPAN_DATA", "PERNYATAAN_1234", "BENAR_SALAH_TABEL"}:
                if n_opsi != 5:
                    target.append(f"[zona_3[{idx}]] [V3] {tipe} wajib tepat 5 opsi A–E (ditemukan {n_opsi} opsi; tipe='{raw_tipe}').")
                if kunci.upper() not in {"A", "B", "C", "D", "E"}:
                    target.append(f"[zona_3[{idx}]] [V3] Kunci {tipe} wajib A–E (ditemukan '{kunci}').")
                if tipe == "BENAR_SALAH_TABEL":
                    pbs = soal.get("pernyataan_bs")
                    if not isinstance(pbs, list) or len(pbs) == 0:
                        target.append(f"[zona_3[{idx}]] [V3] BENAR_SALAH_TABEL wajib menyertakan pernyataan_bs[] terstruktur.")
                    else:
                        for j, item in enumerate(pbs, start=1):
                            if not isinstance(item, dict) or not str(item.get("pernyataan") or "").strip() or not isinstance(item.get("benar"), bool):
                                target.append(f"[zona_3[{idx}].pernyataan_bs[{j}]] [V3] Item wajib memuat pernyataan string & benar boolean.")

            # V6: duplikasi '**Kunci: X.**' di awal bedah_cepat_markdown
            bedah = str(soal.get("bedah_cepat_markdown") or "")
            if DUP_KUNCI_RE.search(bedah):
                target.append(f"[zona_3[{idx}]] [V6] bedah_cepat_markdown tidak boleh diawali '**Kunci: X.**' (sudah dicetak oleh preview).")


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

        meta = None
        if tracker_index:
            kode_key = str(parsed["kode_subbab"]).lower() if isinstance(parsed, dict) and parsed.get("kode_subbab") else path.stem.lower()
            meta = tracker_index.get(kode_key)
        is_strict = bool(meta and str(meta.get("status") or "todo").lower() in STRICT_STATUSES)

        for loc, value in iter_strings(parsed):
            check_text_rules(value, loc, is_strict, errors, warnings)

        check_editorial_rules(parsed, meta, errors, warnings)
        check_pattern_rules(parsed, meta, errors, warnings)
    else:
        check_text_rules(content, "text", False, errors, warnings)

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
        if p.exists() and p.is_file() and p.suffix.lower() in SUPPORTED_EXTS and CONTENT_DIR in p.parents:
            found.append(p)
    return sorted(set(found))


def collect_files(file_arg: str | None, subtes_arg: str | None, scan_all: bool, changed: bool) -> list[Path]:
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
    parser = argparse.ArgumentParser(description="Validasi file materi UTBK v2 di content/.")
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
            for err in errors[:12]:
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

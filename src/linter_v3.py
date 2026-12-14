"""Strict V3 Semantic Blocks JSON validator (Adaptive Depth), regex linter, and batch TXT compiler."""

from __future__ import annotations

import json
import os
import re
from pathlib import Path
from typing import Any

from src.csv_manager import PROJECT_ROOT, get_batch_rows, load_config
from src.prompt_builder_v3 import get_expected_quiz_spec

SCRIPTS_JSON_DIR = PROJECT_ROOT / "output" / "scripts_json"
BATCHES_TXT_DIR = PROJECT_ROOT / "output" / "batches_txt"

SENTENCE_SPLIT_RE = re.compile(r"[.!?]+")
ALL_CAPS_EMPHASIS_RE = re.compile(r"\b[A-Z]{4,}\b")
QUANT_TYPES_MIN_TWO_STEPS = frozenset({"T02", "T03", "T04", "T05", "T06"})
DANGLING_LINK_CTA_RE = re.compile(
    r"(?i)\b(klik\s+(?:link|tautan)|cek\s+(?:link|tautan)\s+di\s+bawah|buka\s+halaman\s+lain|kunjungi\s+website|lihat\s+deskripsi\s+di\s+bawah)\b"
)


def extract_json_from_response(raw_text: str) -> tuple[dict[str, Any] | None, str | None]:
    """Extract and parse JSON strictly between <<<JSON_START>>> and <<<JSON_END>>>."""
    start_marker = "<<<JSON_START>>>"
    end_marker = "<<<JSON_END>>>"

    start_idx = raw_text.find(start_marker)
    if start_idx == -1:
        return None, f"Delimiter pembuka '{start_marker}' tidak ditemukan pada respons."

    end_idx = raw_text.find(end_marker, start_idx + len(start_marker))
    if end_idx == -1:
        return None, f"Delimiter penutup '{end_marker}' tidak ditemukan setelah '{start_marker}'."

    payload = raw_text[start_idx + len(start_marker) : end_idx].strip()

    if payload.startswith("```"):
        payload = re.sub(r"^```(?:json)?\s*", "", payload, flags=re.IGNORECASE)
        payload = re.sub(r"\s*```$", "", payload).strip()
    elif not payload.startswith("{"):
        payload = re.sub(r"^json\s*(?=\{)", "", payload, flags=re.IGNORECASE).strip()

    try:
        parsed = json.loads(payload)
    except json.JSONDecodeError as exc:
        return None, f"JSON tidak valid di antara delimiter: {exc}"

    if not isinstance(parsed, dict):
        return None, "Root JSON harus berupa object/dictionary."

    return parsed, None


def count_tts_words(text: str) -> int:
    """Count spoken words in TTS text."""
    return len(str(text or "").split())


def _check_t10_english_quotes(text: str) -> list[str]:
    """Validate balanced English quotation marks and basic quote punctuation in T10 blocks."""
    errors: list[str] = []
    double_quotes = text.count('"')
    if double_quotes % 2 != 0:
        errors.append("Tanda kutip ganda (`\"`) pada kutipan Bahasa Inggris tidak berpasangan (ganjil).")

    left_curly = text.count("“")
    right_curly = text.count("”")
    if left_curly != right_curly:
        errors.append("Tanda kutip lengkung (“ ”) pada kutipan Bahasa Inggris tidak seimbang.")

    if re.search(r'"[^"]*\s+[.,?!]"', text):
        errors.append("Tanda baca sebelum penutup kutip Bahasa Inggris tidak boleh didahului spasi.")

    if re.search(r'"\s+"', text):
        errors.append("Terdapat kutipan kosong `\" \"` di teks T10.")

    return errors


def _validate_schema(
    data: dict[str, Any],
    row: dict[str, str],
    cfg: dict[str, Any],
) -> tuple[list[str], list[str]]:
    """Validate V3 Semantic Blocks JSON schema and visual_cues (no per-chapter word rejection)."""
    errors: list[str] = []
    warnings: list[str] = []

    expected_episode_id = row["episode_id"].strip()
    expected_subbab_id = row["subbab_id"].strip()
    expected_tipe = row["tipe_materi"].strip()
    expected_profile = row["pacing_profile"].strip()
    quiz_spec = get_expected_quiz_spec(row, cfg)

    if data.get("episode_id") != expected_episode_id:
        errors.append(
            f"Field 'episode_id' bernilai '{data.get('episode_id')}', seharusnya '{expected_episode_id}'."
        )
    if data.get("subbab_id") != expected_subbab_id:
        errors.append(
            f"Field 'subbab_id' bernilai '{data.get('subbab_id')}', seharusnya '{expected_subbab_id}'."
        )
    if str(data.get("tipe_materi", "")).strip() != expected_tipe:
        errors.append(
            f"Field 'tipe_materi' bernilai '{data.get('tipe_materi')}', seharusnya '{expected_tipe}'."
        )
    if str(data.get("pacing_profile", "")).strip() != expected_profile:
        errors.append(
            f"Field 'pacing_profile' bernilai '{data.get('pacing_profile')}', seharusnya '{expected_profile}'."
        )

    expected_mode = str(row.get("teaching_mode", "")).strip().upper()
    if expected_mode and "teaching_mode" in data:
        got_mode = str(data.get("teaching_mode", "")).strip().upper()
        if got_mode != expected_mode:
            errors.append(
                f"Field 'teaching_mode' bernilai '{data.get('teaching_mode')}', seharusnya '{expected_mode}'."
            )

    expected_comp = str(row.get("companion_sheet", "")).strip().upper()
    if expected_comp and "companion_sheet" in data:
        got_comp = str(data.get("companion_sheet", "")).strip().upper()
        if got_comp != expected_comp:
            errors.append(
                f"Field 'companion_sheet' bernilai '{data.get('companion_sheet')}', seharusnya '{expected_comp}'."
            )

    valid_roles = set(cfg.get("block_roles", []))
    valid_components = set(cfg.get("visual_catalog", {}).get("content_components", []))

    blocks = data.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        errors.append("Field 'blocks' wajib berupa array non-kosong.")
    else:
        seen_babaks: set[int] = set()
        prev_babak = 0
        babak2_step_count = 0
        babak3_roles: set[str] = set()
        babak4_roles: set[str] = set()

        for idx, blk in enumerate(blocks):
            if not isinstance(blk, dict):
                errors.append(f"blocks[{idx}] wajib berupa object.")
                continue
            bid = blk.get("id")
            if not isinstance(bid, str) or not bid.strip():
                errors.append(f"blocks[{idx}].id wajib berupa string non-kosong.")

            babak = blk.get("babak")
            if not isinstance(babak, int) or babak not in (1, 2, 3, 4):
                errors.append(f"blocks[{idx}].babak bernilai '{babak}', wajib integer 1, 2, 3, atau 4.")
            else:
                if babak < prev_babak:
                    errors.append(f"blocks[{idx}].babak ({babak}) mundur dari babak sebelumnya ({prev_babak}).")
                prev_babak = babak
                seen_babaks.add(babak)

            role = blk.get("role")
            if not isinstance(role, str) or role not in valid_roles:
                errors.append(f"blocks[{idx}].role '{role}' tidak valid. Harus salah satu dari {sorted(valid_roles)}.")
            else:
                if babak == 2 and role == "step":
                    babak2_step_count += 1
                elif babak == 3:
                    babak3_roles.add(role)
                elif babak == 4:
                    babak4_roles.add(role)

            txt = blk.get("text")
            if not isinstance(txt, str) or not txt.strip():
                errors.append(f"blocks[{idx}].text wajib berupa string non-kosong.")

            vh = blk.get("visual_hint")
            if vh is not None:
                if not isinstance(vh, dict):
                    errors.append(f"blocks[{idx}].visual_hint harus berupa object jika disertakan.")
                elif vh.get("component") and vh.get("component") not in valid_components:
                    errors.append(
                        f"blocks[{idx}].visual_hint.component '{vh.get('component')}' bukan 15 komponen visual valid."
                    )

        missing_babaks = {1, 2, 3, 4} - seen_babaks
        if missing_babaks:
            errors.append(f"Babak mengajar belum lengkap; babak yang hilang: {sorted(missing_babaks)}.")

        min_steps = 2 if expected_tipe in QUANT_TYPES_MIN_TWO_STEPS else 1
        if babak2_step_count < min_steps:
            errors.append(
                f"Babak 2 ({expected_tipe}) WAJIB memiliki minimal {min_steps} blok dengan role 'step' (ditemukan: {babak2_step_count})."
            )

        if "wrong_example" not in babak3_roles or "right_example" not in babak3_roles:
            errors.append("Babak 3 WAJIB memiliki pasangan blok 'wrong_example' dan 'right_example'.")

        for req_b4 in ("quiz_premise", "quiz_option", "quiz_pause_cue", "quiz_reveal", "memory_anchor"):
            if req_b4 not in babak4_roles:
                errors.append(f"Babak 4 WAJIB memiliki blok dengan role '{req_b4}'.")

    visual_cues = data.get("visual_cues")
    if not isinstance(visual_cues, dict):
        errors.append("Field 'visual_cues' wajib berupa object.")
    else:
        for req_key in ("babak_1_title", "babak_1_component", "babak_2_title", "babak_2_component", "babak_3_title", "babak_3_component"):
            val = visual_cues.get(req_key)
            if not isinstance(val, str) or not val.strip():
                errors.append(f"'visual_cues.{req_key}' wajib berupa string non-kosong.")
        for comp_key in ("babak_1_component", "babak_2_component", "babak_3_component"):
            cval = visual_cues.get(comp_key)
            if isinstance(cval, str) and cval.strip() not in valid_components:
                errors.append(f"'visual_cues.{comp_key}' = '{cval}' tidak ada dalam 15 komponen valid.")

        quiz = visual_cues.get("babak_4_quiz")
        if not isinstance(quiz, dict):
            errors.append("'visual_cues.babak_4_quiz' wajib berupa object.")
        else:
            qfmt = str(quiz.get("format", "")).strip()
            if qfmt != quiz_spec["quiz_format"]:
                errors.append(
                    f"'visual_cues.babak_4_quiz.format' bernilai '{qfmt}', seharusnya '{quiz_spec['quiz_format']}'."
                )
            for qk in ("question", "anchor_text"):
                if not isinstance(quiz.get(qk), str) or not quiz[qk].strip():
                    errors.append(f"'visual_cues.babak_4_quiz.{qk}' wajib berupa string non-kosong.")

            opts = quiz.get("options")
            expected_opts = quiz_spec["options"]
            if not isinstance(opts, dict):
                errors.append("'visual_cues.babak_4_quiz.options' wajib berupa object opsi.")
            else:
                for opt_k in expected_opts:
                    if not isinstance(opts.get(opt_k), str) or not opts[opt_k].strip():
                        errors.append(f"'visual_cues.babak_4_quiz.options.{opt_k}' wajib non-kosong.")

            corr = str(quiz.get("correct", "")).strip().upper()
            if corr != quiz_spec["target_correct"]:
                errors.append(
                    f"'visual_cues.babak_4_quiz.correct' bernilai '{corr}', seharusnya kunci acak deterministik '{quiz_spec['target_correct']}'."
                )

    return errors, warnings


def lint_script_data(
    data: dict[str, Any],
    row: dict[str, str],
    config: dict[str, Any] | None = None,
) -> tuple[bool, list[str], list[str]]:
    """Run hard checks on CSV word range, 4-babak completeness, Babak 2/3/4 rules, TTS bans, and T10 quotes."""
    cfg = config if config is not None else load_config()
    linter_cfg = cfg.get("linter_rules", {})

    word_min = int(row["word_min"])
    word_max = int(row["word_max"])
    tipe_materi = row["tipe_materi"].strip()
    quiz_spec = get_expected_quiz_spec(row, cfg)

    errors, warnings = _validate_schema(data, row, cfg)
    blocks = data.get("blocks")
    if not isinstance(blocks, list) or not blocks:
        return False, errors, warnings

    forbidden_rules = linter_cfg.get("forbidden_regex", [])
    max_sentence_words = int(linter_cfg.get("max_words_per_sentence_warning", 24))
    trigger_phrase = linter_cfg.get("quiz_trigger_phrase", "di layar sekarang.")
    answer_prefix = linter_cfg.get("quiz_answer_prefix", "Jawabannya adalah")

    total_words = 0
    babak3_texts: list[str] = []
    quiz_cue_texts: list[str] = []
    quiz_reveal_texts: list[str] = []
    all_texts: list[str] = []

    for idx, blk in enumerate(blocks):
        if not isinstance(blk, dict):
            continue
        txt = blk.get("text")
        if not isinstance(txt, str) or not txt.strip():
            continue

        bid = blk.get("id", f"blocks[{idx}]")
        babak = blk.get("babak")
        role = blk.get("role")
        total_words += count_tts_words(txt)
        all_texts.append(txt)

        if babak == 3:
            babak3_texts.append(txt)
        if role == "quiz_pause_cue":
            quiz_cue_texts.append(txt)
        if role == "quiz_reveal":
            quiz_reveal_texts.append(txt)

        for rule in forbidden_rules:
            matches = list(re.finditer(rule["pattern"], txt))
            if matches:
                samples = ", ".join(repr(m.group(0)) for m in matches[:3])
                errors.append(
                    f"[{bid}] Pelanggaran '{rule['name']}': {rule['message']} (temuan: {samples})"
                )

        for sent in SENTENCE_SPLIT_RE.split(txt):
            wc = len(sent.split())
            if wc > max_sentence_words:
                preview = " ".join(sent.split()[:8]) + "..."
                warnings.append(
                    f"[{bid}] Kalimat panjang ({wc} kata > {max_sentence_words}): '{preview}'"
                )
            if row.get("teaching_mode", "").strip().upper() == "POLA_B_RULE_MATRIX":
                comma_count = sent.count(",")
                if comma_count >= 6:
                    warnings.append(
                        f"[{bid}] POLA_B_RULE_MATRIX mengandung daftar panjang ({comma_count + 1} item dipisah koma); ringkas dan serahkan daftar hafalan ke companion table."
                    )

        if DANGLING_LINK_CTA_RE.search(txt):
            errors.append(
                f"[{bid}] Terdeteksi rujukan tautan/CTA menggantung yang dilarang pada audio TTS."
            )

        if tipe_materi == "T10":
            for q_err in _check_t10_english_quotes(txt):
                errors.append(f"[{bid}] {q_err}")

    babak3_joined = " ".join(babak3_texts)
    if babak3_texts and not ALL_CAPS_EMPHASIS_RE.search(babak3_joined):
        errors.append(
            "[Babak 3] Wajib memiliki minimal satu kata penekanan HURUF KAPITAL (mis. PASTI, SEMUA, BUKAN, TIDAK, HANYA)."
        )

    if quiz_cue_texts:
        if any("dalam tiga detik" in t.lower() for t in quiz_cue_texts):
            errors.append(
                "[quiz_pause_cue] Dilarang memakai frasa 'dalam tiga detik' (tidak cocok dengan mode Auto-Pause Web); wajib diakhiri 'di layar sekarang.'."
            )
        if not any(t.strip().endswith(trigger_phrase) or trigger_phrase in t for t in quiz_cue_texts):
            errors.append(f"[quiz_pause_cue] Wajib diakhiri/mengandung frasa persis '{trigger_phrase}'.")
    if quiz_reveal_texts:
        if not any(answer_prefix in t for t in quiz_reveal_texts):
            errors.append(f"[quiz_reveal] Wajib mengandung frasa '{answer_prefix}'.")
        expected_opt_phrase = f"opsi {quiz_spec['target_correct'].lower()}"
        if not any(expected_opt_phrase in t.lower() for t in quiz_reveal_texts):
            errors.append(
                f"[quiz_reveal] Narasi jawaban wajib menyebut 'opsi {quiz_spec['target_correct']}' sesuai kunci deterministik."
            )

    if tipe_materi == "T10":
        joined_all = " ".join(all_texts)
        if '"' not in joined_all and "“" not in joined_all:
            errors.append("[T10] Episode LBE wajib memuat minimal satu kutipan Bahasa Inggris dalam tanda kutip.")

    if total_words < word_min or total_words > word_max:
        diff_hint = (
            f"tambahkan sekitar {word_min - total_words} kata"
            if total_words < word_min
            else f"kurangi sekitar {total_words - word_max} kata"
        )
        errors.append(
            f"Total kata blocks[] = {total_words} kata, di luar rentang wajib [{word_min}, {word_max}]; silakan {diff_hint}."
        )

    return len(errors) == 0, errors, warnings


def build_repair_prompt(errors: list[str]) -> str:
    """Build a targeted auto-repair prompt listing all validation/lint errors."""
    bullet_list = "\n".join(f"{idx}. {err}" for idx, err in enumerate(errors, start=1))
    return (
        "Naskah JSON V3 sebelumnya GAGAL validasi otomatis. Perbaiki SEMUA kesalahan berikut:\n"
        f"{bullet_list}\n\n"
        "Aturan pengingat V3:\n"
        "- Pertahankan `episode_id`, `subbab_id`, `depth_tier`, `tipe_materi`, `pacing_profile`, `quiz_format`, `teaching_mode`, `companion_sheet`, serta struktur `blocks[]` (Babak 1–4) dan `visual_cues`.\n"
        "- Pastikan nol angka digit (0-9), nol simbol mentah/markdown/tag `<short pause>`, nol nama brand, nol tautan/CTA menggantung, dan nol rujukan menggantung.\n"
        "- Pastikan Babak 2 memuat minimal 2 blok `step` untuk tipe T02–T06.\n"
        "- Pastikan Babak 3 memiliki pasangan `wrong_example` + `right_example` serta minimal satu kata penekanan HURUF KAPITAL.\n"
        "- Pastikan `quiz_pause_cue` diakhiri `di layar sekarang.` (DILARANG memakai `dalam tiga detik`) dan `quiz_reveal` memuat `Jawabannya adalah opsi ...` sesuai kunci jawaban.\n"
        "- Keluarkan HANYA blok kode JSON (` ```json ... ``` `) hasil perbaikan diapit persis oleh `<<<JSON_START>>>` dan `<<<JSON_END>>>`."
    )


def compile_batch_txt(
    batch_id: str,
    csv_path: Path | str | None = None,
    scripts_dir: Path | str | None = None,
    batches_dir: Path | str | None = None,
    max_batch_words: int | None = None,
) -> Path | None:
    """Compile {batch_id}.txt when all episodes (1 or 2) in the homogeneous batch are SCRIPT_OK/DONE and <= 1380 words."""
    batch_rows = get_batch_rows(batch_id, csv_path=csv_path)
    if not batch_rows:
        raise KeyError(f"Batch '{batch_id}' tidak ditemukan di CSV.")

    if not (1 <= len(batch_rows) <= 2):
        raise ValueError(f"Batch '{batch_id}' berisi {len(batch_rows)} episode (diperbolehkan 1 atau 2 episode).")

    voices_styles = {(r.get("voice", "").strip(), r.get("style_key", "").strip()) for r in batch_rows}
    if len(voices_styles) != 1:
        raise ValueError(f"Batch '{batch_id}' tidak homogen (voice/style_key): {voices_styles}")

    s_dir = Path(scripts_dir) if scripts_dir else SCRIPTS_JSON_DIR
    b_dir = Path(batches_dir) if batches_dir else BATCHES_TXT_DIR

    if not all(r.get("status_script", "").strip() in ("SCRIPT_OK", "DONE") for r in batch_rows):
        return None

    limit_words = max_batch_words
    if limit_words is None:
        cfg = load_config()
        limit_words = int(cfg.get("max_batch_word_max", 1380))

    episode_texts: list[str] = []
    total_batch_words = 0
    for row in batch_rows:
        episode_id = row["episode_id"].strip()
        json_path = s_dir / f"{episode_id}.json"
        if not json_path.exists():
            return None
        with json_path.open("r", encoding="utf-8") as f:
            payload = json.load(f)
        blocks = payload.get("blocks", [])
        ep_paragraphs = [str(b.get("text", "")).strip() for b in blocks if str(b.get("text", "")).strip()]
        ep_joined = "\n\n".join(ep_paragraphs)
        total_batch_words += count_tts_words(ep_joined)
        episode_texts.append(ep_joined)

    if total_batch_words > limit_words:
        raise ValueError(
            f"Total kata batch '{batch_id}' = {total_batch_words} kata, melebihi batas aman {limit_words} kata."
        )

    b_dir.mkdir(parents=True, exist_ok=True)
    out_path = b_dir / f"{batch_id}.txt"
    tmp_path = out_path.with_name(f"{out_path.name}.tmp")
    compiled_text = "\n\n\n".join(episode_texts) + "\n"

    try:
        with tmp_path.open("w", encoding="utf-8") as f:
            f.write(compiled_text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, out_path)
    except Exception:
        if tmp_path.exists():
            tmp_path.unlink(missing_ok=True)
        raise

    return out_path

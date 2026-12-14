"""Dynamic V3 Semantic Blocks + Visual Cues prompt builder with Curriculum Spec Lock (Bimbel Top Standard)."""

from __future__ import annotations

import hashlib
import json
import random
from pathlib import Path
from typing import Any

from src.csv_manager import PROJECT_ROOT, load_config

CURRICULUM_SPECS_DIR = PROJECT_ROOT / "curriculum_specs"


def load_episode_spec(
    row: dict[str, str],
    specs_dir: Path | str | None = None,
) -> dict[str, Any] | None:
    """Load episode curriculum spec from curriculum_specs/{SUBTES}.json if present."""
    base_dir = Path(specs_dir) if specs_dir else CURRICULUM_SPECS_DIR
    subtes = row["subtes"].strip().upper()
    episode_id = row["episode_id"].strip()
    spec_path = base_dir / f"{subtes}.json"
    if not spec_path.exists():
        return None
    try:
        data = json.loads(spec_path.read_text(encoding="utf-8"))
    except Exception:
        return None
    episodes = data.get("episodes", {})
    if isinstance(episodes, dict):
        spec = episodes.get(episode_id)
        return spec if isinstance(spec, dict) else None
    return None


def _format_curriculum_spec_block(spec: dict[str, Any]) -> str:
    """Format an episode's locked RPP Mikro into mandatory prompt constraints."""
    b1 = spec.get("babak_1_intuition", {})
    b2 = spec.get("babak_2_worked_example", {})
    b3 = spec.get("babak_3_contrast_lab", {})
    b4 = spec.get("babak_4_quiz_plan", {})
    concepts = spec.get("core_concepts_must_cover", [])
    cov_map = spec.get("concept_coverage_map", {})
    vis_plan = spec.get("visual_components_plan", [])

    vis_items: list[str] = []
    for item in vis_plan:
        if isinstance(item, dict):
            comp = item.get("component", "")
            var = item.get("variant")
            babak = item.get("babak", "?")
            vis_items.append(f"Babak {babak}: {comp}" + (f" ({var})" if var else ""))
        else:
            vis_items.append(str(item))

    bridge_line = ""
    if b1.get("bridge_from_prev"):
        bridge_line = f"\n  * Jembatan Konteks Part >= 2 : {b1.get('bridge_from_prev')}"

    cov_str = json.dumps(cov_map, ensure_ascii=False) if cov_map else "-"
    opts_str = json.dumps(b4.get("exact_options", []), ensure_ascii=False)
    flaws_str = json.dumps(b4.get("distractor_flaws", {}), ensure_ascii=False)
    tmode = spec.get("teaching_mode", "")
    csheet = spec.get("companion_sheet", "NONE")
    dtool = spec.get("diagnostic_tool_name")
    crt = spec.get("companion_reference_table")

    extra_mode_lines = ""
    if tmode:
        extra_mode_lines += f"\n- Pola Mengajar Terkunci   : {tmode}"
    if dtool:
        extra_mode_lines += f"\n- Diagnostic Tool Terkunci : {dtool}"
    if csheet and csheet != "NONE":
        row_cnt = len(crt.get("rows", [])) if isinstance(crt, dict) else 0
        title_crt = crt.get("title", "") if isinstance(crt, dict) else ""
        extra_mode_lines += f"\n- Companion Table Web      : {csheet} ({title_crt or 'tabel referensi'}, {row_cnt} baris — JANGAN dibacakan mentah di audio!)"

    return (
        "\n\n=== KERANGKA MATERI TERKUNCI (WAJIB DIIKUTI 100% — DILARANG MENGUBAH SOAL/ANGKA/KUNCI!) ===\n"
        f"- Status Spec              : {spec.get('spec_status', 'DRAFT')}{extra_mode_lines}\n"
        f"- Learning Goal            : {spec.get('learning_goal', '')}\n"
        f"- Core Concepts Wajib (All): {' | '.join(str(c) for c in concepts)}\n"
        f"- Concept Coverage Map     : {cov_str}\n"
        f"- Babak 1 (Intuisi & Akar) :\n"
        f"  * First Principle Why    : {b1.get('first_principle_why', '')}\n"
        f"  * Analogi & Mental Model : {b1.get('analogy', '')} | {b1.get('mental_model', '')}{bridge_line}\n"
        f"- Babak 2 (Worked Example) : [{b2.get('case_type', '')}]\n"
        f"  * Exact Problem (KUNCI)  : {b2.get('exact_problem', '')}\n"
        f"  * Angka/Kutipan          : {b2.get('clean_numbers_or_excerpt', '')}\n"
        f"  * Key Steps              : {' -> '.join(str(s) for s in b2.get('key_steps', []))}\n"
        f"  * Verified Final Answer  : {b2.get('verified_final_answer', '')}\n"
        f"- Babak 3 (Lab Kontras)    :\n"
        f"  * Wrong Case (Konkret)   : {b3.get('wrong_case', '')}\n"
        f"  * Why Tricky             : {b3.get('why_tricky', '')}\n"
        f"  * Right Case (Konkret)   : {b3.get('right_case', '')}\n"
        f"  * Quick Check Rule (3s)  : {b3.get('quick_check_rule', '')}\n"
        f"  * All-Caps Keywords      : {', '.join(str(k) for k in b3.get('all_caps_keywords', []))}\n"
        f"- Babak 4 (Kuis Terkunci)  : Format {b4.get('quiz_format', '')} | Uji: {b4.get('tested_concept', '')}\n"
        f"  * Exact Question (KUNCI) : {b4.get('exact_question', '')}\n"
        f"  * Exact Options (KUNCI)  : {opts_str}\n"
        f"  * Correct Key (KUNCI)    : {b4.get('correct_key', '')}\n"
        f"  * Solution Reason        : {b4.get('verified_solution_reason', '')}\n"
        f"  * Distractor Flaws       : {flaws_str}\n"
        f"  * Memory Anchor Exact    : {b4.get('memory_anchor_exact', '')}\n"
        f"- Rencana Visual Terkunci  : {'; '.join(vis_items)}\n"
        "PERINGATAN KERAS: Penulis naskah DILARANG mengubah soal, angka, kutipan, opsi jawaban, atau kunci jawaban yang sudah dikunci di atas!"
    )


def get_expected_quiz_spec(
    row: dict[str, str],
    config: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Derive quiz_format (preferring explicit CSV quiz_format) and deterministic target_correct seeded by episode_id."""
    cfg = config if config is not None else load_config()
    episode_id = row["episode_id"].strip()
    tipe_materi = row["tipe_materi"].strip()

    explicit_fmt = str(row.get("quiz_format", "")).strip()
    if explicit_fmt in ("VERBAL_2OPT", "PQ_4OPT", "DS_5OPT"):
        quiz_format = explicit_fmt
    else:
        blueprints = cfg.get("type_blueprints", {})
        bp = blueprints.get(tipe_materi, {})
        quiz_format = str(bp.get("default_quiz_format", "VERBAL_2OPT")).strip()

    digest = hashlib.sha256(episode_id.encode("utf-8")).hexdigest()
    rng = random.Random(int(digest[:16], 16))

    if quiz_format == "VERBAL_2OPT":
        options = ["A", "B"]
    elif quiz_format == "PQ_4OPT":
        options = ["A", "B", "C", "D"]
    elif quiz_format == "DS_5OPT":
        options = ["A", "B", "C", "D", "E"]
    else:
        options = ["A", "B"]
        quiz_format = "VERBAL_2OPT"

    target_correct = rng.choice(options)
    return {
        "quiz_format": quiz_format,
        "options": options,
        "target_correct": target_correct,
    }


def _quiz_format_guide(quiz_format: str, target_correct: str, trigger_phrase: str, answer_prefix: str) -> str:
    if quiz_format == "PQ_4OPT":
        return (
            f"Format Kuis: `PQ_4OPT` (4 opsi: A = P lebih besar dari Q, B = Q lebih besar dari P, "
            f"C = P sama dengan Q, D = Informasi tidak cukup). "
            f"KUNCI JAWABAN WAJIB = Opsi `{target_correct}` (terkunci, JANGAN diubah!). "
            f"Di blok `quiz_option`, bacakan opsi singkat dengan jelas; akhiri `quiz_pause_cue` dengan "
            f"frasa persis `{trigger_phrase}` dan awali `quiz_reveal` dengan `{answer_prefix} opsi {target_correct} ...`."
        )
    if quiz_format == "DS_5OPT":
        return (
            f"Format Kuis: `DS_5OPT` (Kecukupan Data 5 opsi UTBK asli: "
            f"A = Pernyataan (1) SAJA cukup, (2) saja tidak cukup; "
            f"B = Pernyataan (2) SAJA cukup, (1) saja tidak cukup; "
            f"C = DUA pernyataan BERSAMA-SAMA cukup, satu saja tidak cukup; "
            f"D = Pernyataan (1) SAJA cukup ATAU pernyataan (2) SAJA cukup; "
            f"E = Pernyataan (1) dan (2) TIDAK CUKUP). "
            f"KUNCI JAWABAN WAJIB = Opsi `{target_correct}` (terkunci, JANGAN diubah!). "
            f"Di blok `quiz_option`, bacakan persis ejaan lisan baku: "
            f"\"Opsi A: pernyataan satu saja cukup. Opsi B: pernyataan dua saja cukup. Opsi C: keduanya bersama-sama cukup. "
            f"Opsi D: pernyataan satu saja cukup atau pernyataan dua saja cukup. Opsi E: keduanya tidak cukup.\" "
            f"Akhiri `quiz_pause_cue` dengan frasa persis `{trigger_phrase}` (contoh: \"Jeda sejenak, lalu tentukan jawabanmu {trigger_phrase}\") "
            f"dan awali `quiz_reveal` dengan `{answer_prefix} opsi {target_correct} ...`."
        )
    return (
        f"Format Kuis: `VERBAL_2OPT` (2 opsi kontras: A dan B). "
        f"KUNCI JAWABAN WAJIB = Opsi `{target_correct}` (terkunci, JANGAN diubah!). "
        f"Di blok `quiz_option`, bacakan Opsi A dan Opsi B singkat; akhiri `quiz_pause_cue` dengan "
        f"frasa persis `{trigger_phrase}` dan awali `quiz_reveal` dengan `{answer_prefix} opsi {target_correct} ...`."
    )


def build_prompt(
    row: dict[str, str],
    config: dict[str, Any] | None = None,
    require_approved_spec: bool = False,
    specs_dir: Path | str | None = None,
) -> str:
    """Build a complete V3 Semantic Blocks + Visual Cues JSON prompt with Adaptive Depth & Curriculum Spec Lock."""
    cfg = config if config is not None else load_config()

    episode_id = row["episode_id"].strip()
    subbab_id = row["subbab_id"].strip()
    part_number = int(row.get("part_number", 1) or 1)
    total_parts = int(row.get("total_parts", 1) or 1)
    depth_tier = row.get("depth_tier", "STANDAR").strip().upper()
    prioritas = row.get("prioritas", "[INTI]").strip()
    subtes = row["subtes"].strip()
    tipe_materi = row["tipe_materi"].strip()
    pacing_profile = row["pacing_profile"].strip()
    voice = row["voice"].strip()
    style_key = row["style_key"].strip()
    judul_episode = row["judul_episode"].strip()
    cakupan_konsep = row["cakupan_konsep"].strip()
    teaching_mode = row.get("teaching_mode", "POLA_A_DEEP_DIVE").strip().upper() or "POLA_A_DEEP_DIVE"
    companion_sheet = row.get("companion_sheet", "NONE").strip().upper() or "NONE"
    word_min = int(row["word_min"])
    word_max = int(row["word_max"])

    spec = load_episode_spec(row, specs_dir=specs_dir)
    if require_approved_spec:
        if spec is None:
            raise ValueError(
                f"Curriculum spec untuk '{episode_id}' belum ada di curriculum_specs/{subtes}.json. "
                "Jalankan `00b_build_curriculum_spec.py --init-skeleton` atau gunakan `--allow-draft-spec`."
            )
        spec_status = str(spec.get("spec_status", "DRAFT")).strip().upper()
        if spec_status != "APPROVED":
            raise ValueError(
                f"Curriculum spec '{episode_id}' berstatus '{spec_status}' (belum APPROVED). "
                f"Review & ACC di curriculum_specs/{subtes}.md/.json atau gunakan `--allow-draft-spec` saat uji coba."
            )

    locked_spec_section = _format_curriculum_spec_block(spec) if spec is not None else ""

    blueprints = cfg.get("type_blueprints", {})
    if tipe_materi not in blueprints:
        raise KeyError(f"tipe_materi '{tipe_materi}' tidak ditemukan pada prompts_config_v3.json")
    bp = blueprints[tipe_materi]

    profiles = cfg.get("pacing_profiles", {})
    prof_cfg = profiles.get(pacing_profile, {})
    pct_guide = prof_cfg.get("chapter_word_guidance_pct", {"1": [18, 22], "2": [32, 38], "3": [24, 28], "4": [18, 22]})

    linter_cfg = cfg.get("linter_rules", {})
    trigger_phrase = linter_cfg.get("quiz_trigger_phrase", "di layar sekarang.")
    answer_prefix = linter_cfg.get("quiz_answer_prefix", "Jawabannya adalah")

    quiz_spec = get_expected_quiz_spec(row, cfg)
    quiz_format = quiz_spec["quiz_format"]
    target_correct = quiz_spec["target_correct"]
    if spec is not None and isinstance(spec.get("babak_4_quiz_plan"), dict):
        spec_ck = str(spec["babak_4_quiz_plan"].get("correct_key", "")).strip().upper()
        if spec_ck in quiz_spec["options"]:
            target_correct = spec_ck

    quiz_options_map = {opt: f"Isi ringkas opsi {opt}" for opt in quiz_spec["options"]}

    preferred_visuals = ", ".join(bp.get("preferred_visuals", ["story_flow"]))
    allowed_roles = ", ".join(cfg.get("block_roles", []))
    allowed_components = ", ".join(cfg.get("visual_catalog", {}).get("content_components", []))

    part_bridge_rule = ""
    if part_number >= 2:
        part_bridge_rule = (
            f"\n- ATURAN KHUSUS BAGIAN {part_number} (part_number >= 2, WAJIB): Awali Babak 1 (`role: hook`) "
            "dengan tepat SATU kalimat jembatan konteks dari bagian sebelumnya yang menjelaskan transisi fokus "
            "episode ini secara berdiri sendiri (DILARANG rujukan menggantung seperti 'seperti di video kemarin' atau 'sub-bab tadi')."
        )

    worked_example_rule = (
        "\n- ATURAN BABAK 2 (ADAPTIVE DEPTH): Bebas memperdalam Babak 2 (Worked Example) dan Babak 3 (Lab Kontras) "
        "sesuai keluasan konsep episode—baik 1 contoh inti yang dikupas tuntas sampai akar, maupun 2 contoh kontras "
        "bila topiknya membandingkan dua kasus—selama seluruh 4 babak utuh dan total kata berada di rentang "
        f"[{word_min}, {word_max}]. Khusus T02–T06, WAJIB menyertakan minimal 2 blok `step` di Babak 2."
    )

    lbe_rule = ""
    if tipe_materi == "T10" or style_key == "LBE_BILINGUAL":
        lbe_rule = (
            "\n- ATURAN KHUSUS T10 (LBE_BILINGUAL): Narasi penjelasan WAJIB Bahasa Indonesia, sementara istilah "
            "kunci dan kutipan soal tetap Bahasa Inggris asli (jangan dieja fonetik). Perhatikan tanda baca "
            "kutipan Bahasa Inggris yang rapi dan seimbang (`\"...\"`)."
        )

    spelling_phonetic_rule = ""
    if episode_id == "pbm-01-03" or (tipe_materi == "T08" and companion_sheet != "NONE"):
        spelling_phonetic_rule = (
            "\n- ATURAN KHUSUS EJAAN HURUF PEMBEDA LISAN (WAJIB untuk ejaan T08/pbm-01-03): Saat membandingkan pasangan "
            "nyaris homofon seperti *aktivitas* vs *aktifitas*, *karier* vs *karir*, atau *risiko* vs *resiko*, narator "
            "WAJIB menyebutkan huruf pembedanya secara lisan (mis. \"pakai huruf vee, bukan ef\" atau \"pakai huruf i, bukan e\") "
            "sambil merujuk sorotan warna di layar (karena telinga saja tidak mendengar perbedaan hurufnya)."
        )

    visual_deictic_rule = ""
    if tipe_materi in ("T03", "T04", "T05"):
        visual_deictic_rule = (
            "\n- ATURAN GAYA VISUAL-DEIKTIK (WAJIB untuk T03/T04/T05): Ucapkan persamaan atau rumus lengkap cukup SEKALI "
            "saat diperkenalkan. Pada langkah berikutnya, rujuk makna suku/koefisiennya secara visual-deiktik (mis. "
            "\"perhatikan koefisien suku tengah yang disorot\" atau \"kalikan kedua angka pada baris kedua layar\") agar "
            "memori kerja siswa tidak terbebani pembacaan simbol aljabar panjang berulang sementara `katex_stepper` sudah menampilkannya."
        )

    tm_cfg = cfg.get("teaching_modes", {}).get(teaching_mode, {})
    tm_label = tm_cfg.get("label", teaching_mode)
    tm_focus = tm_cfg.get("pedagogical_focus", "")
    tm_audio = tm_cfg.get("audio_rule", "")
    comp_desc = cfg.get("companion_sheet_catalog", {}).get(companion_sheet, "")

    companion_note = ""
    if companion_sheet != "NONE":
        companion_note = (
            f"\n- DUAL-LAYER COMPANION TABLE ({companion_sheet}): {comp_desc}. "
            "Daftar hafalan lengkap sudah disediakan di tabel pendamping halaman web di bawah video, sehingga narator "
            "TIDAK PERLU membacakan tabel/daftar panjang di audio. Fokus penuh pada daging penalaran, tes uji cepat, "
            "dan bedah kasus inti! Tetap DILARANG menyebut nama brand, CTA lisan, atau tautan menggantung ('cek link di bawah', 'klik tautan')."
        )
    else:
        companion_note = "\n- DUAL-LAYER COMPANION TABLE: NONE (episode berdiri penuh tanpa tabel pendamping)."

    mode_section = (
        f"\n\n=== PANDUAN POLA MENGAJAR ({teaching_mode} — {tm_label}) ===\n"
        f"- Fokus Pedagogis : {tm_focus}\n"
        f"- Aturan Audio    : {tm_audio}{companion_note}"
    )

    schema_example = {
        "episode_id": episode_id,
        "subbab_id": subbab_id,
        "part_number": part_number,
        "total_parts": total_parts,
        "depth_tier": depth_tier,
        "tipe_materi": tipe_materi,
        "pacing_profile": pacing_profile,
        "quiz_format": quiz_format,
        "teaching_mode": teaching_mode,
        "companion_sheet": companion_sheet,
        "blocks": [
            {
                "id": "b1_hook",
                "babak": 1,
                "role": "hook",
                "text": "Kalimat pembuka langsung pada kasus nyata...",
                "visual_hint": {"component": bp.get("preferred_visuals", ["story_flow"])[0], "caption": "Intuisi awal"},
            },
            {"id": "b1_concept", "babak": 1, "role": "subconcept", "text": "Penjelasan kerangka dan alasan dasar..."},
            {"id": "b1_end", "babak": 1, "role": "chapter_end", "text": "Penutup babak satu sebelum masuk contoh."},
            {"id": "b2_setup", "babak": 2, "role": "setup", "text": "Pengantar soal contoh terkunci..."},
            {"id": "b2_step1", "babak": 2, "role": "step", "text": "Langkah analisis pertama..."},
            {"id": "b2_step2", "babak": 2, "role": "step", "text": "Langkah lanjutan hingga hasil akhir..."},
            {"id": "b2_end", "babak": 2, "role": "chapter_end", "text": "Kesimpulan bersih dari contoh kasus tadi."},
            {"id": "b3_wrong", "babak": 3, "role": "wrong_example", "text": "Contoh salah konkret yang sering dianggap PASTI benar..."},
            {"id": "b3_right", "babak": 3, "role": "right_example", "text": "Sebaliknya, bentuk yang BENAR adalah..."},
            {"id": "b3_end", "babak": 3, "role": "chapter_end", "text": "Aturan cek cepat tiga detik..."},
            {"id": "b4_premise", "babak": 4, "role": "quiz_premise", "text": "Soal kuis terkunci..."},
            {"id": "b4_options", "babak": 4, "role": "quiz_option", "text": "Opsi A ..., sedangkan Opsi B ..."},
            {"id": "b4_cue", "babak": 4, "role": "quiz_pause_cue", "text": f"Jeda sejenak, lalu tentukan jawabanmu {trigger_phrase}"},
            {"id": "b4_reveal", "babak": 4, "role": "quiz_reveal", "text": f"{answer_prefix} opsi {target_correct} karena ..."},
            {"id": "b4_anchor", "babak": 4, "role": "memory_anchor", "text": "Kalimat jangkar memori terkunci."},
        ],
        "visual_cues": {
            "babak_1_title": "Judul visual babak satu (maks 52 karakter)",
            "babak_1_component": bp.get("preferred_visuals", ["story_flow"])[0],
            "babak_1_points": ["Poin visual 1", "Poin visual 2"],
            "babak_2_title": "Judul visual worked example (maks 52 karakter)",
            "babak_2_component": bp.get("preferred_visuals", ["story_flow"])[0],
            "babak_2_steps": ["Langkah 1", "Langkah 2"],
            "babak_3_title": "Judul lab kontras salah vs benar",
            "babak_3_component": bp.get("preferred_visuals", ["sentence_compare"])[-1],
            "babak_3_wrong": "Bentuk salah ringkas",
            "babak_3_right": "Bentuk benar ringkas",
            "babak_4_quiz": {
                "format": quiz_format,
                "question": "Pertanyaan kuis ringkas untuk layar",
                "options": quiz_options_map,
                "correct": target_correct,
                "anchor_text": "Kalimat jangkar ringkas di end card",
            },
        },
    }

    prompt = f"""Kamu adalah Lead Curriculum Scriptwriter & Pedagogical Audio Director UTBK-SNBT Generasi 2.5 (Web-First Deep Micro-Learning).
Buat SATU naskah episode lengkap berformat Semantic Blocks JSON (`blocks[]` + `visual_cues`) yang berdiri sendiri (stand-alone).

=== METADATA EPISODE ===
- episode_id      : {episode_id} (subbab_id: {subbab_id}, bagian {part_number} dari {total_parts})
- depth_tier      : {depth_tier} (anggaran kata total: [{word_min}, {word_max}] kata)
- prioritas       : {prioritas}
- subtes          : {subtes}
- tipe_materi     : {tipe_materi} ({bp["label"]})
- pacing_profile  : Profil {pacing_profile}
- quiz_format     : {quiz_format}
- teaching_mode   : {teaching_mode}
- companion_sheet : {companion_sheet}
- voice / style   : {voice} / {style_key}
- judul_episode   : {judul_episode}
- cakupan_konsep  : {cakupan_konsep}{mode_section}{locked_spec_section}

=== ARSITEKTUR 4 BABAK MENGAJAR (PROPORSI ANTAR-BABAK FLEKSIBEL / SOFT GUIDANCE) ===
Catatan: Persentase di bawah hanya panduan lunak (BUKAN batas kaku). Fokus pada kejelasan pedagogis agar total seluruh kata di `blocks[].text` berada dalam rentang [{word_min}, {word_max}] kata.
1. Babak 1 — Intuisi & Kerangka (panduan lunak ~{pct_guide['1'][0]}–{pct_guide['1'][1]}%):
   {bp["babak_1"]}{part_bridge_rule}
2. Babak 2 — Worked Example (panduan lunak ~{pct_guide['2'][0]}–{pct_guide['2'][1]}%):
   {bp["babak_2"]}{worked_example_rule}
3. Babak 3 — Lab Kontras Salah vs Benar (panduan lunak ~{pct_guide['3'][0]}–{pct_guide['3'][1]}%):
   {bp["babak_3"]}
   WAJIB memuat minimal satu blok `wrong_example` dan satu blok `right_example`, serta memuat 1–2 kata penekanan HURUF KAPITAL.
4. Babak 4 — Kuis Interaktif & Jangkar (panduan lunak ~{pct_guide['4'][0]}–{pct_guide['4'][1]}%):
   {bp["babak_4"]}
   {_quiz_format_guide(quiz_format, target_correct, trigger_phrase, answer_prefix)}

=== ATURAN SKEMA `blocks[]` & VISUAL ===
- Role valid untuk `blocks[].role` (HANYA boleh memakai daftar ini): {allowed_roles}
- Komponen visual konten yang tersedia (15 komponen): {allowed_components}
- Komponen yang direkomendasikan untuk {tipe_materi}: {preferred_visuals}
- Pastikan `blocks[]` terurut dari `babak: 1` -> `2` -> `3` -> `4`, dan setiap blok memiliki `id`, `babak`, `role`, `text` non-kosong.

=== ATURAN KETAT NASKAH TTS (BERLAKU PADA SETIAP `blocks[].text`) ===
1. DILARANG KERAS angka digit (`0-9`). Eja SEMUA bilangan dengan kata ("tiga", "dua puluh lima", "keempat").
2. DILARANG simbol mentah, tag `<short pause>`, atau format markdown: `%`, `=`, `+`, `/`, `*`, `^`, `#`, `[`, `]`, `&`, `—`, `_`, `~`, `` ` ``, `<`, `>`. (Tanda baca normal koma, titik, tanya, seru, tanda kutip, dan tanda hubung kata ulang seperti "tiba-tiba" BOLEH).
3. NOL penyebutan nama brand (`SkolAce`, `Skoles`, `Skol-eis`, `Skol Ace`, `skolace.my.id`) dan NOL CTA lisan di akhir episode.
4. DILARANG rujukan menggantung ke episode/sub-bab lain ("sub-bab sebelumnya/berikutnya", "materi tadi", "kembali ke kasus awal", "dari konsep itu/tadi").
5. DILARANG frasa klise AI/robot seperti "Pernahkah kamu bertanya-tanya", "Di era modern", "Mari kita selami", "peserta didik", "terjebak makna permukaan", "membuka tabir".
6. DILARANG singkatan/notasi mentah seperti `sin`, `cos`, `tan`, `kWh`, `SPLDV`, `SPLTV`, `PB1`, `f(x)`, `g(x)`, `S-P-O-K`. Eja secara fonetik lisan ("sinus", "kosinus", "es pe el de ve", "ef eks", "es pe o ka").
7. Pada `visual_cues`, angka dan simbol ringkas BOLEH digunakan karena tampil di layar Web Player, bukan dibacakan TTS.{lbe_rule}{spelling_phonetic_rule}{visual_deictic_rule}

=== FORMAT OUTPUT WAJIB ===
Keluarkan HANYA blok kode JSON valid (` ```json ... ``` `) yang diapit persis oleh `<<<JSON_START>>>` dan `<<<JSON_END>>>`, tanpa teks lain di luar delimiter.

<<<JSON_START>>>
```json
{json.dumps(schema_example, ensure_ascii=False, indent=2)}
```
<<<JSON_END>>>"""

    return prompt

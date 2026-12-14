# PROJECT_CONTEXT.md — SkolAce UTBK-SNBT Generasi 2.5 (Dual-Layer Web Learning)

> **Single Source of Truth (SSOT)** untuk seluruh arsitektur kurikulum, pipeline produksi naskah & audio, Web Motion Lesson Player, dan *Companion Cheat Sheet Tables* pada platform **`skolace.my.id`**.  
> Seluruh angka, nama file, enum, skema JSON, dan status skrip pada dokumen ini **100% sinkron dengan kondisi aktual workspace `d:\audio final`** per `2026-12-12`.

---

## 1. Ringkasan Eksekutif & Filosofi Produk

- **Produk:** Platform micro-learning UTBK-SNBT berbasis web interaktif (**`skolace.my.id`**), bukan video MP4 pasif 9:16/16:9.
- **Paradigma Generasi 2.5 — *Dual-Layer Web Learning (Video Daging + Companion Cheat Sheet Tables)*:**
  1. **Layer 1 — Video Interaktif Berdaging (`1280×720` Virtual Stage, 60 FPS GSAP + Audio):** Fokus 100% pada intuisi *first-principle*, penelusuran langkah (*live trace*), tes uji cepat 3 detik, *Multi-Defect Surgery*, dan jebakan psikologis UTBK. **Dilarang** membacakan daftar hafalan mentah (seperti puluhan kata baku, daftar imbuhan, atau daftar kaidah ejaan) di narasi audio.
  2. **Layer 2 — *Companion Cheat Sheet Tables* (Di Bawah Video pada Halaman Web):** Menyimpan tabel referensi padat (`6–20` baris terstruktur per episode berkatalog, dengan pengecualian **`60–100` baris** khusus `TABLE_KATA_BAKU` pada `pbm-01-03`) dari field `companion_reference_table` sehingga siswa dapat mengakses ringkasan hafalan/rumus secara visual tanpa membuat audio membengkak atau membosankan.
- **Standar Kualitas Bimbel Top:**
  - *Curriculum Spec Lock* (`curriculum_specs/`): Setiap episode wajib memiliki RPP Mikro terverifikasi (angka ramah otak, kutipan asli, soal final terkunci, alasan pengecoh, dan tabel pendamping) yang berstatus `APPROVED` sebelum produksi naskah massal.
  - **Stand-Alone Episode:** Setiap episode (`152` episode) berdiri utuh, tanpa CTA lisan, tanpa penyebutan nama brand di isi naskah/audio, dan tanpa rujukan menggantung ke episode lain.

---

## 2. Arsitektur Kurikulum Lengkap (106 Sub-Bab → 152 Episode)

### 2.1 Ringkasan 7 Subtes, Suara, Style Key & Distribusi

| Subtes | Nama Subtes | Total Sub-Bab | Total Episode | Suara (`voice`) | `style_key` | Tipe Materi Terlibat |
|---|---|---:|---:|---|---|---|
| **PU** | Penalaran Umum | 14 | **22** | `Varo` | `ID_STD` | `T01`, `T02`, `T03`, `T06` |
| **PPU** | Pengetahuan & Pemahaman Umum | 15 | **20** | `Sulafat` | `ID_STD` | `T02`, `T07`, `T09` |
| **PBM** | Pemahaman Bacaan & Menulis | 13 | **18** | `Sulafat` | `ID_STD` | `T08`, `T09` |
| **PK** | Pengetahuan Kuantitatif | 28 | **42** | `Varo` | `ID_STD` | `T02`, `T03`, `T04`, `T06` |
| **LBI** | Literasi Bahasa Indonesia | 12 | **12** | `Sulafat` | `ID_STD` | `T06` (`lbi-02-04`), `T09` |
| **LBE** | Literasi Bahasa Inggris | 12 | **13** | `Sulafat` | `LBE_BILINGUAL` | `T10` |
| **PM** | Penalaran Matematika | 12 | **25** | `Varo` | `ID_STD` | `T04`, `T05`, `T06` |
| **TOTAL** | **7 Subtes (27 Bab)** | **106** | **152** | `Varo` (89) / `Sulafat` (63) | `ID_STD` (139) / `LBE_BILINGUAL` (13) | `T01`–`T10` |

> **Prioritas Produksi:** `[INTI]` = **132** episode, `[PENGAYAAN]` = **20** episode. Total batch produksi = **82 batch** (`5` batch Pilot `P01-V`..`P05-S` + `77` batch reguler `B01-V`..`B77-SLBE`).

### 2.2 Peta 10 Tipe Materi (`T01`–`T10`)

| Kode | Label Tipe Materi | Jumlah Episode | Suara | `style_key` | Profil Jeda | Format Kuis Default | Visual Unggulan (`preferred_visuals`) |
|---|---|---:|---|---|---|---|---|
| `T01` | Logika Formal & Argumen | 14 | `Varo` | `ID_STD` | **A** | `VERBAL_2OPT` | `story_flow`, `bridge_diagram`, `venn_logic`, `scale_line` |
| `T02` | Algoritmik & Puzzle | 5 | `Varo` (`pu-02-05*`, `pk-02-05`, `pu-03-02`) / `Sulafat` (`ppu-04-04`) | `ID_STD` | **B** | `VERBAL_2OPT` | `slot_simulator`, `flowchart_tracer`, `syntax_blocks` |
| `T03` | Aljabar, Bilangan & Kombinatorika | 29 | `Varo` | `ID_STD` | **B** | `PQ_4OPT` (atau `DS_5OPT` di CSV) | `katex_stepper`, `cartesian_plot`, `slot_simulator`, `balance_scale`, `venn_logic` |
| `T04` | Geometri & Pengukuran | 17 | `Varo` | `ID_STD` | **B** | `PQ_4OPT` / `DS_5OPT` | `geometry_canvas`, `cartesian_plot`, `katex_stepper` |
| `T05` | Pemodelan Matematika Nyata | 17 | `Varo` | `ID_STD` | **B** | `DS_5OPT` / `PQ_4OPT` | `split_story_math`, `balance_scale`, `katex_stepper`, `cartesian_plot` |
| `T06` | Data, Grafik & Statistika | 9 | `Varo` (8) / `Sulafat` (`lbi-02-04`) | `ID_STD` | **B** | `PQ_4OPT` / `DS_5OPT` / `VERBAL_2OPT` | `data_chart`, `scale_line`, `katex_stepper` |
| `T07` | Pola Kata & Sintaksis | 16 | `Sulafat` | `ID_STD` | **A** | `VERBAL_2OPT` | `syntax_blocks`, `sentence_compare`, `text_highlight` |
| `T08` | EYD V & Penyuntingan | 16 | `Sulafat` | `ID_STD` | **A** | `VERBAL_2OPT` | `sentence_compare`, `text_highlight`, `syntax_blocks` |
| `T09` | Bedah Wacana & LBI | 16 | `Sulafat` | `ID_STD` | **A** | `VERBAL_2OPT` | `text_highlight`, `story_flow`, `sentence_compare` |
| `T10` | Literasi Bahasa Inggris | 13 | `Sulafat` | `LBE_BILINGUAL` | **A** | `VERBAL_2OPT` | `text_highlight`, `sentence_compare`, `story_flow` |

### 2.3 Empat Pola Mengajar (`teaching_mode`)

| Kode Pola | Jumlah Episode | Cakupan Materi | Fokus Pedagogis & Aturan Keras Audio |
|---|---:|---|---|
| **`POLA_A_DEEP_DIVE`** | **77** | Mayoritas `T01`, `T03`, `T04`, `T06`, serta `T07`/`T08` non-katalog (`ppu-01-01`, `ppu-01-03`, `ppu-02-03`, `ppu-02-04`, `ppu-03-01..04`, `pbm-01-04`, `pbm-04-02`) | Mengupas 1 *first principle* hingga akar + membedah 1 contoh inti secara tuntas sampai verifikasi akhir (angka ramah otak). |
| **`POLA_B_RULE_MATRIX`** | **24** | Materi berkatalog aturan/ejaan/imbuhan/logika tabel: `ppu-02-01*` (3), `pbm-01-01*` (2), `pbm-01-02*` (2), `pbm-01-03` (1), `pbm-02-*` (4), `pbm-03-*` (3), `pbm-04-01*` (2), `ppu-01-02*` (2), `ppu-01-04` (1), `ppu-02-02*` (2), `pu-02-02*` (2) | **Wajib** mengajarkan sistem pola, tes uji cepat 3 detik (tes kelas kata/parafrasa/substitusi), & *Multi-Defect Surgery*. **DILARANG** membacakan daftar hafalan mentah di audio; referensi lengkap masuk ke `companion_reference_table`. |
| **`POLA_C_LIVE_TRACE`** | **22** | Seluruh `T02` (5 ep) & `T05` (17 ep) | `T02` melacak perubahan state/slot/variabel langkah demi langkah; `T05` memakai alur **Formulate → Employ → Interpret**. |
| **`POLA_D_DIAGNOSTIC_TOOL`** | **29** | Seluruh `T09` (16 ep) & `T10` (13 ep) | Setiap episode **wajib** mengunci satu `diagnostic_tool_name` unik (mis. *Teleskop Ide Pokok*, *Detektor Pronomina*, *Radar Tone & Hedging*, *Filter Extreme Wording*) agar bedah wacana tidak monoton. |

### 2.4 Daftar Sub-Bab Dipecah Multi-Bagian (38 Sub-Bab: 30 × 2 Bagian, 8 × 3 Bagian)

- **7 Sub-Bab yang Baru Dipecah pada Upgrade Gen 2.5 (semua `STANDAR`, 520–660 kata):**
  1. `ppu-02-01` (**3 bagian**): `-p1` Peluluhan K-P-T-S & Akhiran `-kan` vs `-i`; `-p2` Peta Makna `ke-an`, `ber-`, `ter-`; `-p3` Pembeda `peN-`/`pe-`, `peN-an` vs `per-an` & Makna Identik.
  2. `pbm-04-01` (**2 bagian**): `-p1` Cacat Struktur (Tanpa S/P, Preposisi/Konjungsi Awal & Kesejajaran); `-p2` Cacat Makna (Pleonasme, Ketidaklogisan & Ambiguitas Frasa).
  3. `pbm-01-01` (**2 bagian**): `-p1` Kapital Jebakan (Geografi, Gelar/Jabatan, Bangsa/Bahasa); `-p2` Kapital Judul/Lembaga & Seluruh Kaidah Huruf Miring.
  4. `ppu-01-02` (**2 bagian**): `-p1` Sinonim Kontekstual, Antonim & Kolokasi; `-p2` Homonim (Homofon/Homograf) vs Polisemi.
  5. `ppu-02-02` (**2 bagian**): `-p1` Jenis & Makna Kata Ulang (Reduplikasi); `-p2` Kata Majemuk Idiomatis vs Non-Idiomatis.
  6. `pu-02-02` (**2 bagian**): `-p1` Ekuivalensi Implikasi (Kontraposisi & Disjungsi); `-p2` Negasi Majemuk (Hukum De Morgan, Negasi Implikasi & Kuantor).
  7. `lbe-02-04` (**2 bagian**): `-p1` Pronoun/Demonstrative Reference & Pragmatic Modals; `-p2` Contextual Polysemy & Forum Idioms/Phrasal Verbs.
- **31 Sub-Bab Multi-Part Lainnya (dari V3 Dasar):**
  - **3 Bagian (7 sub-bab):** `pk-01-05`, `pk-03-02`, `pk-03-03`, `pk-05-02`, `pk-05-03`, `pm-01-01`, `pm-02-03`.
  - **2 Bagian (24 sub-bab):** `pu-01-03`, `pu-01-04`, `pu-01-05`, `pu-02-03`, `pu-02-05`, `pu-03-05`, `pk-01-01`, `pk-01-02`, `pk-01-03`, `pk-01-04`, `pk-02-01`, `pk-02-02`, `pk-02-04`, `pk-03-01`, `pk-05-04`, `pk-06-01`, `pbm-01-02`, `pbm-02-01`, `pm-01-02`, `pm-02-02`, `pm-02-04`, `pm-03-01`, `pm-03-02`, `pm-04-02`.

### 2.5 Daftar Lengkap Companion Cheat Sheet Tables (`companion_sheet`) — 103 Episode Aktif, 49 `NONE`

| Kode `companion_sheet` | Jumlah Episode | Sub-Bab Pemilik |
|---|---:|---|
| `TABLE_IMBUHAN` | **5** | `ppu-02-01` (`-p1`, `-p2`, `-p3`) **[WAJIB]**, `ppu-02-02` (`-p1`, `-p2`) |
| `TABLE_KATA_BAKU` | **1** | `pbm-01-03` **[WAJIB — Pengecualian 60–100 baris: `Tidak Baku \| Baku \| Pola / Alasan`]** |
| `TABLE_EYD_EJAAN` | **5** | `pbm-01-01` (`-p1`, `-p2`), `pbm-01-02` (`-p1`, `-p2`), `pbm-01-04` |
| `TABLE_TANDA_BACA` | **4** | `pbm-02-01` (`-p1`, `-p2`), `pbm-02-02`, `pbm-02-03` |
| `TABLE_KONJUNGSI_PREPOSISI` | **3** | `pbm-03-01`, `pbm-03-02`, `pbm-03-03` |
| `TABLE_POLA_KALIMAT_MAKNA` | **8** | `pbm-04-01` (`-p1`, `-p2`), `ppu-01-02` (`-p1`, `-p2`), `ppu-01-04`, `ppu-02-03`, `ppu-03-01`, `ppu-03-04` |
| `TABLE_LOGIKA_SKALA` | **10** | `pu-01-03` (`-p1`, `-p2`), `pu-01-05` (`-p1`, `-p2`), `pu-02-01`, `pu-02-02` (`-p1`, `-p2`), `pu-02-03` (`-p1`, `-p2`), `pu-02-04` |
| `TABLE_RUMUS_PK_GEO` | **31** | `pk-01-02`..`03` (`-p1/p2`), `pk-01-05` (`-p1..p3`), `pk-02-02` (`-p1/p2`), `pk-02-04` (`-p1/p2`), `pk-03-01` (`-p1/p2`), `pk-03-02` (`-p1..p3`), `pk-03-03` (`-p1..p3`), `pk-05-01`, `pk-05-02` (`-p1..p3`), `pk-05-03` (`-p1..p3`), `pk-05-04` (`-p1/p2`), `pk-06-01` (`-p1/p2`), `pk-06-02` |
| `TABLE_RUMUS_PM_DATA` | **18** | `pm-01-01` (`-p1..p3`), `pm-01-02` (`-p1/p2`), `pm-01-03`, `pm-02-03` (`-p1..p3`), `pm-02-04` (`-p1/p2`), `pm-03-04`, `pk-04-01..03`, `pm-04-01`, `pu-03-05` (`-p1/p2`) |
| `TABLE_LBI_RELASI` | **11** | `lbi-01-02`, `lbi-02-02`, `lbi-02-03`, `lbi-02-04`, `lbi-03-01`, `lbi-03-02`, `ppu-04-01..03`, `pbm-04-03`, `pbm-04-04` |
| `TABLE_LBE_TONE_VOCAB` | **7** | `lbe-01-02`, `lbe-01-03`, `lbe-02-01`, `lbe-02-04` (`-p1/p2`), `lbe-03-02`, `lbe-03-04` |
| `NONE` | **49** | Episode konseptual tunggal/algoritmik yang berdiri penuh tanpa tabel referensi tambahan |

### 2.6 Arsitektur 4 Babak Mengajar & Adaptive Depth (3 Tier)

- **4 Babak Mengajar Wajib (Proporsi Antar-Babak Fleksibel / *Soft Guidance*):**
  1. **Babak 1 — Intuisi & Kerangka:** Profil A ~18–22% | Profil B ~16–22% (`hook`, `subconcept`, `chapter_end`). Untuk `part_number >= 2`, kalimat pembuka wajib memuat 1 kalimat jembatan konteks mandiri (tanpa rujukan menggantung).
  2. **Babak 2 — *Worked Example*:** Profil A ~32–38% | Profil B ~34–42% (`setup`, `step` [min. 2 blok untuk `T02`–`T06`], `chapter_end`).
  3. **Babak 3 — Lab Kontras Salah vs Benar:** Profil A ~24–28% | Profil B ~22–28% (wajib `wrong_example` + `right_example`, `chapter_end`, plus min. 1 kata penekanan HURUF KAPITAL seperti `PASTI`, `SEMUA`, `BUKAN`, `TIDAK`, `HANYA`, `WAJIB`, `DILARANG`, `SALAH`, `BENAR`).
  4. **Babak 4 — Kuis Interaktif & Jangkar:** Profil A ~18–22% | Profil B ~16–20% (wajib berurutan: `quiz_premise` → `quiz_option` → `quiz_pause_cue` [diakhiri `"di layar sekarang."`, **dilarang** memakai `"dalam tiga detik"`] → `quiz_reveal` [diawali `"Jawabannya adalah opsi <X> ..."`] → `memory_anchor`).

- **Adaptive Depth (3 Tier):**
  - `RINGKAS` (**9** episode): **`420–540`** kata.
  - `STANDAR` (**126** episode): **`520–660`** kata.
  - `MENDALAM` (**17** episode): **`620–750`** kata.

---

## 3. Standar Kualitas Materi & Sistem *Curriculum Spec Lock* (`curriculum_specs/`)

- **Lokasi & Output:**
  - `curriculum_specs/{SUBTES}.json`: Sumber kebenaran RPP Mikro per subtes (`PU`, `PPU`, `PBM`, `PK`, `LBI`, `LBE`, `PM`).
  - `curriculum_specs/{SUBTES}.md`: Tampilan rincian penuh per Bab & Episode.
  - `curriculum_specs/{SUBTES}_ringkas.md`: **Tabel Audit 1 Layar (3 Menit)** dengan format kolom:  
    `Episode ID | Pola | Depth | Tes/Rumus Inti | Salah ❌ -> Benar ✅ | Kunci Kuis | Companion Table | Status`.
  - `curriculum_specs/prompts/*.txt`: Prompt anti-fatigue (maksimal **4 episode per file**).
- **Skema RPP Mikro per Episode (`REQUIRED_EPISODE_SPEC_KEYS`):**
  - Metadata: `episode_id`, `subbab_id`, `bab_code`, `part_number`, `total_parts`, `judul_episode`, `tipe_materi`, `depth_tier`, `teaching_mode`, `companion_sheet`, `diagnostic_tool_name` (wajib string non-kosong bila `POLA_D_DIAGNOSTIC_TOOL`), `spec_status` (`DRAFT` | `APPROVED`), `learning_goal`.
  - Isi: `babak_1_intuition` (`first_principle_why`, `analogy`, `mental_model`, `bridge_from_prev`), `core_concepts_must_cover` (100% seluruh poin `cakupan_konsep`, 2–6 poin, dilarang dipotong), `concept_coverage_map`, `babak_2_worked_example` (`case_type`, `exact_problem`, `key_steps` min. 2, `verified_final_answer`, `clean_numbers_or_excerpt`), `babak_3_contrast_lab` (`wrong_case`, `why_tricky`, `right_case`, `quick_check_rule`, `all_caps_keywords` 1–2 kata KAPITAL), `babak_4_quiz_plan` (`quiz_format`, `tested_concept`, `exact_question`, `exact_options`, `correct_key`, `verified_solution_reason`, `distractor_flaws`, `memory_anchor_exact`), `visual_components_plan`, dan `companion_reference_table` (`null` jika `companion_sheet == "NONE"`, **`6–20` baris padat** untuk tabel standar, atau pengecualian wajib **`60–100` baris** dengan kolom `["Tidak Baku", "Baku", "Pola / Alasan"]` dikelompokkan per pola khusus `TABLE_KATA_BAKU` pada `pbm-01-03`).
- **Mekanisme Approval (`DRAFT -> APPROVED`):**
  - `01_gen_script.py` mengaktifkan `--require-approved-spec` secara default: seluruh episode target akan diblokir jika `spec_status != "APPROVED"` (kecuali flag `--allow-draft-spec` dipakai khusus uji coba `--dry-run`).
  - Approval dilakukan via `python scripts/00b_build_curriculum_spec.py --approve --subtes <SUBTES>` (atau `--bab` / `--episode`) setelah validasi ketat `validate_episode_spec(..., strict_content=True)` lolos 100%.
- **Format Kuis & Opsi Baku (`standard_quiz_options`):**
  - `VERBAL_2OPT` (**81** episode): 2 opsi kontras (`A`, `B`).
  - `PQ_4OPT` (**39** episode): 4 opsi baku UTBK (`A: P > Q`, `B: Q > P`, `C: P = Q`, `D: Informasi tidak cukup`).
  - `DS_5OPT` (**32** episode): 5 opsi baku UTBK Asli Kecukupan Data:
    - Layar: `A: Pernyataan (1) SAJA cukup, (2) saja tidak cukup`; `B: Pernyataan (2) SAJA cukup, (1) saja tidak cukup`; `C: DUA pernyataan BERSAMA-SAMA cukup, satu saja tidak cukup`; `D: Pernyataan (1) SAJA cukup ATAU pernyataan (2) SAJA cukup`; `E: Pernyataan (1) dan (2) TIDAK CUKUP`.
    - Ejaan lisan TTS: `"Opsi A: pernyataan satu saja cukup. Opsi B: pernyataan dua saja cukup. Opsi C: keduanya bersama-sama cukup. Opsi D: pernyataan satu saja cukup atau pernyataan dua saja cukup. Opsi E: keduanya tidak cukup."`
  - Kunci jawaban acak deterministik dikunci lewat `SHA-256(episode_id)` pada `get_expected_quiz_spec()` (`["A", "B", "C", "D", "E"]` untuk `DS_5OPT`).
- **Aturan Anti-Klise, Ejaan Fonetik, Gaya Visual-Deiktik & Linter TTS (`linter_rules`):**
  - **0 digit (`0-9`)**, **0 simbol mentah/Markdown/tag `<short pause>`** (`[%=+/*^#\[\]&—_~`<>]`, `*teks*`, `**teks**`).
  - **0 nama brand** (`SkolAce`, `Skoles`, `Skol-eis`, `Skol Ace`, `skolace.my.id`) dan **0 CTA lisan** atau tautan menggantung (`klik link`, `cek tautan di bawah`, dll.).
  - **0 rujukan menggantung** (`sub-bab sebelumnya/berikutnya`, `materi tadi`, `kembali ke kasus awal`, `dari konsep itu/tadi`).
  - **0 singkatan mentah** (`sin`, `cos`, `tan`, `kWh`, `SPLDV`, `SPLTV`, `PB1`, `S-P-O-K`, `f(x)`, `g(x)`) — wajib eja fonetik lisan.
  - **Cue Auto-Pause Netral:** `quiz_pause_cue` wajib diakhiri `"di layar sekarang."` (**dilarang** frasa `"dalam tiga detik"`).
  - **Ejaan Huruf Pembeda Lisan (`pbm-01-03` & `T08` berkatalog):** Saat membandingkan pasangan nyaris homofon (*aktivitas* vs *aktifitas*, *karier* vs *karir*, *risiko* vs *resiko*), narator wajib menyebut huruf pembeda secara lisan (*"pakai huruf vee, bukan ef"*) sambil merujuk sorotan warna di layar.
  - **Gaya Visual-Deiktik (`T03`, `T04`, `T05`):** Persamaan lengkap diucapkan cukup sekali saat diperkenalkan; pada langkah berikutnya narator merujuk makna suku/koefisiennya secara visual-deiktik ke `katex_stepper` di layar.
  - **0 frasa klise AI** (`Pernahkah kamu bertanya-tanya`, `Di era modern`, `Mari kita selami`, `peserta didik`, `terjebak makna permukaan`, `bukan rahasia lagi`, `tak dapat dipungkiri`, `membuka tabir`, plus anti-placeholder di RPP Mikro).
  - Untuk `T10` (`LBE_BILINGUAL`): kutipan Inggris harus berpasangan (`"..."` / `“...”`) dan minimal ada 1 kutipan.

---

## 4. Standar Audio, TTS & Pacing Matrix

- **Pengaturan AI Studio Terkunci (`tts_locked_settings`):**
  - URL: `https://aistudio.google.com/generate-speech`
  - Model Produksi: **`gemini-3.8-flash-tts`** (uji fonetik saja: `gemini-3.8-flash-lite-tts`)
  - Temperature: **`0.85`** | CTA lisan: **0** (dihilangkan total pada Gen 2.5)
  - Kuota & Batching: Plafon batch **`<= 1380` kata** (batas RPD AI Studio `10`, target aman **`8` batch/hari**, reset **`15:00 WIB`**).
  - Setiap batch **100% homogen `(voice, style_key)`** dan berisi `1–2` episode.
  - `ID_STD` vs `LBE_BILINGUAL` di-inject lewat `style_instructions` pada `prompts_config_v3.json`.
  - QC Audio Raw (`02_tts_launcher.py`): durasi max `635s` (menghindari batas ~10m55s), pace aman `95–160` WPM.
- **12 Role `blocks[]`:**  
  `hook`, `subconcept`, `setup`, `step`, `wrong_example`, `right_example`, `chapter_end`, `quiz_premise`, `quiz_option`, `quiz_pause_cue`, `quiz_reveal`, `memory_anchor`.
- **Matriks Jeda *Fill-to-Target* (`pacing_matrix`, nilai dalam detik pasca-tempo):**

| Transisi (`from_role -> to_role`) | Profil A (Verbal/Logika/Literasi) | Profil B (Kuantitatif/Math/Data) |
|---|---:|---:|
| `default` | `0.55s` | `0.65s` |
| `hook -> subconcept` | `0.90s` | `1.00s` |
| `subconcept -> setup` | `0.85s` | `0.95s` |
| `setup -> step` | `0.85s` | `1.10s` |
| `step -> step` | `0.95s` | `1.45s` |
| `wrong_example -> right_example` | `1.20s` | `1.35s` |
| `chapter_end -> *` | `2.50s` | `2.80s` |
| `quiz_premise -> quiz_option` | `0.75s` | `0.85s` |
| `quiz_option -> quiz_option` | `0.65s` | `0.75s` |
| `quiz_reveal -> memory_anchor` | `1.05s` | `1.15s` |
| **`quiz_pause` fisik (`quiz_pause_cue -> quiz_reveal`)** | **`4.50s`** | **`5.00s`** |

- **Post-Processing Audio Target (V3):**
  - `atempo`: **`0.96`** (berlaku untuk Profil A dan B; *catatan: `03b_pace_audio.py` saat ini masih ber-default `0.97` dan menunggu upgrade*).
  - BGM (`bgm_lofi.wav`): base **`-26.0 dB`**, swell **`-23.0 dB`** saat jeda babak/kuis (`bgm_fade_sec = 0.6s`), loudness `-14.0 LUFS` (`TP=-1.5`).
  - **Quiz Pause Fisik vs Auto-Pause Web:** Audio MP3 tetap memiliki jeda fisik `4.5s` (Profil A) / `5.0s` (Profil B) antara `quiz_pause.start` dan `quiz_pause.answer_start` untuk mode pasif; sementara di Web Player (`engine.js`), jika toggle *Kuis Interaktif* aktif, player melakukan **Auto-Pause** tepat di `quiz_pause.start` sampai siswa memilih jawaban atau menekan *Lewati →*.

---

## 5. Arsitektur Visual & Guardrail Web Player V5

- **15 Komponen Konten + 3 Komponen Struktural (Exact Enum `prompts_config_v3.json` & `src/scene_linter.py`):**
  - **15 Konten:** `story_flow`, `bridge_diagram`, `venn_logic`, `scale_line`, `balance_scale`, `flowchart_tracer`, `slot_simulator`, `katex_stepper`, `cartesian_plot`, `geometry_canvas`, `split_story_math`, `data_chart`, `syntax_blocks`, `sentence_compare`, `text_highlight`.
  - **3 Struktural:** `chapter_stinger`, `quiz_split`, `end_card`.
  - **Variant Valid:**
    - `data_chart`: `bar`, `line`, `table`
    - `sentence_compare`: `contrast`, `proofread_lens`
    - `text_highlight`: `excerpt`, `paired`, `forum_thread`, `tone_meter`
    - `quiz_split`: `2opt`, `pq_4opt`, `ds_5opt`
  - **6 Preset `geometry_canvas`:** `right_triangle`, `circle_tangent`, `cube_3d`, `prism_3d`, `pyramid_3d`, `similar_triangles`.
  - **Budget Layar (`scene_linter.py`):** `MAX_TITLE_CHARS = 52`, `MAX_ITEM_CHARS = 72`, `MAX_CARDS_PER_SCENE = 4`, `MAX_SVG_LABEL_CHARS = 30`, `MAX_PASSAGE_CHARS = 190`, `MAX_KATEX_ROWS = 3`, `MAX_QUIZ_OPTION_CHARS = 120`.
- **Koordinat Virtual Stage & Hybrid Stack:**
  - **Virtual Stage:** `1280×720` (`.sp-virtual-stage`) di-scale proporsional via `ResizeObserver` + GPU `transform: scale(...)`.
  - **Active Content Zone:** `.sp-active-zone` terkunci pada `left: 40px; top: 72px; width: 1200px; height: 513px;` (`y = 72..585`), menyisakan Top Safe Zone (`y = 0..64`) untuk `#top-badge` & `.voice-pulse-pill` dan Bottom Safe Zone (`y > 585`) untuk subtitle/kontrol.
  - **Quiz Overlay:** `left: 480px; top: 82px; width: 752px; height: 484px;` (`.quiz-overlay`, kanan) berpasangan dengan panel stimulus kiri (`0%` overlap).
  - **Render Stack:** 100% Vanilla HTML Flexbox + Inline SVG + GSAP `3.12.5` + KaTeX `0.16.11` (**NOL `lucide-react` / React runtime**). Library `web_player/js/svg_props.js` menyediakan **28 multi-part acting SVG props** yang mengonsumsi 100% token CSS `var(--v-*)`.
- **Kalibrasi 4 Tema (`web_player/css/tokens.css`, Tangga Kecerahan 4 Langkah):**
  1. `light` (*Cerah*, ~98%): `--v-bg: #fdfbf7`, `--v-surface: #ffffff`, `--v-accent: #4f46e5`.
  2. `prism` (*Prism*, ~76%): `--v-bg: linear-gradient(155deg, #ADC6D7 0%, #B1D0CB 52%, #AEC0DA 100%)`, `--v-surface: #C2D6E4`, `--v-accent: #1E40AF`.
  3. `velvet` (*Velvet*, ~31%): `--v-bg: radial-gradient(circle at 50% 35%, #6E4165 0%, #5A3352 78%)`, `--v-surface: #643B5A`, `--v-accent: #FBD06A`.
  4. `dark` (*Cosmic*, ~9%): `--v-bg: radial-gradient(circle at 50% 35%, #121c38 0%, #0b1120 75%)`, `--v-surface: #121c35`, `--v-accent: #38bdf8`.
- **Guardrail Integrasi ke `d:\web` (`skolace.my.id`):**
  - Seluruh CSS player diisolasi ketat di bawah `.skolace-player` (`0` global `*`, `html`, `body`, `button`, `svg` override).
  - Audio memakai `preload="none"` + mendukung `window.SKOLACE_MEDIA_BASE_URL` untuk pemisahan CDN/R2 media dari bundle statis web.
  - Halaman lesson di `d:\web` akan merender **Video Player** (dari `timeline.json` + `scene.json` + `audio_paced.mp3`) dan di bawahnya merender **Companion Cheat Sheet Table** (dari `companion_reference_table` bila `companion_sheet != "NONE"`).

---

## 6. Peta Workspace & Status Aktual Setiap Skrip

### 6.1 Pohon Direktori Aktual (`d:\audio final`)

```text
d:\audio final\
├── .env / .env.example              # Konfigurasi CDP_URL, DOWNLOADS_DIR, WHISPER_MODEL
├── master_produksi_v3.csv           # Master state V3 (152 episode, 25 kolom, 82 batch)
├── prompts_config_v3.json           # Config TTS terkunci, 4 teaching_modes, 10 blueprints, pacing_matrix, visual_catalog
├── PROJECT_CONTEXT.md               # Dokumen Single Source of Truth ini
├── README.md                        # Dokumentasi legacy V1 (referensi historis)
├── requirements.txt                 # Dependensi Python (playwright, rich, stable-ts, faster-whisper, sympy, dll.)
├── dashboard_batre.html             # File HTML HMI eksternal (di luar pipeline SkolAce)
├── assets_audio\
│   ├── README.txt                   # Status aset SFX & catatan bgm_lofi.wav
│   ├── sfx_chime.wav                # [TERSEDIA] 39.734 bytes
│   ├── sfx_cross.wav                # [TERSEDIA] 15.920 bytes
│   ├── sfx_pop.wav                  # [TERSEDIA] 8.864 bytes
│   ├── sfx_swipe.wav                # [TERSEDIA] 19.448 bytes
│   ├── sfx_tick.wav                 # [TERSEDIA] 5.776 bytes
│   ├── sfx_whoosh.wav               # [TERSEDIA] 24.740 bytes
│   └── bgm_lofi.wav                 # [BELUM TERSEDIA - PERLU DISIAPKAN MANUAL]
├── curriculum_specs\
│   ├── {PU,PPU,PBM,PK,LBI,LBE,PM}.json         # RPP Mikro terstruktur per subtes (total 152 episode)
│   ├── {PU,PPU,PBM,PK,LBI,LBE,PM}.md           # Checklist rincian per Bab & Episode
│   ├── {PU,PPU,PBM,PK,LBI,LBE,PM}_ringkas.md   # Tabel audit 1 layar 3 menit per subtes
│   └── prompts\                                # Prompt RPP Mikro per chunk (<= 4 episode/file)
├── src\
│   ├── __init__.py
│   ├── csv_manager.py               # Atomic CSV manager (25 kolom V3)
│   ├── prompt_builder_v3.py         # Prompt builder V3 + Spec Lock + 4 Pola Mengajar + Companion awareness
│   ├── linter_v3.py                 # Validator Semantic Blocks JSON + Regex Linter + Batch TXT compiler
│   └── scene_linter.py              # Validator scene.json V3 (15 konten + 3 struktural) & text-budget compactor
├── scripts\
│   ├── build_csv_v3.py              # Generator master_produksi_v3.csv (106 sub-bab -> 152 episode)
│   ├── 00_gen_sfx.py                # Generator 6 aset SFX di assets_audio/
│   ├── 00b_build_curriculum_spec.py # CLI Curriculum Spec Lock (--init-skeleton, --export-prompts, --import-and-render, --render-summary, --run-cdp, --approve)
│   ├── 01_gen_script.py             # Generator naskah via Playwright CDP (:9222) + Dry-Run self-test
│   ├── 01b_verify_math.py           # Gate QC Matematis & Logika (T01-T06) berbasis SymPy & Spec Lock
│   ├── 02_tts_launcher.py           # Semi-auto Clipboard + Downloads Watcher untuk AI Studio TTS
│   ├── 03b_pace_audio.py            # Unified V3 Batch Split + stable-ts Alignment + Pacing Matrix + BGM Mix (-14 LUFS)
│   ├── 04_build_web_scene.py        # Builder V3 scene.json Web Player + Companion Reference Table export
│   ├── 04_gen_storyboard_cdp.py     # [LEGACY V1/V2] Generator storyboard Remotion via CDP
│   ├── 04a_extract_sentences.py     # [LEGACY V1/V2] Ekstraktor kalimat dari remotion_props/
│   └── 05_qa_web_player.py          # Playwright QA Gate V3 (1280x720 & 800x360, 4 tema, DS_5OPT/PQ_4OPT, Companion Table)
├── web_player\
│   ├── index.html                   # Standalone preview shell + Scoped .skolace-player + Layer 2 Companion Table
│   ├── css\tokens.css               # 4-theme design tokens (light, prism, velvet, dark)
│   ├── css\player.css               # Layout & scoping .skolace-player + .sp-active-zone + Multi-Opt Quiz + Companion Table CSS
│   ├── js\engine.js                 # Gen 2.5 Engine: 1280x720 scaling, quiz auto-pause (answer_start-0.25s), Layer 2 Companion Table + filter
│   ├── js\scene_engine.js           # Orchestrator scene.json -> GSAP timeline
│   ├── js\motion_kit.js             # V5+ GSAP choreography primitives
│   ├── js\svg_props.js              # 28 multi-part acting SVG props
│   ├── js\templates\index.js        # [READY V3] 15 konten + 3 struktural V3 + 5 alias V5 + quiz 2opt/pq_4opt/ds_5opt
│   └── lessons\                     # Sampel demo lama: lbi-01-01, pbm-01-01, pk-01-05, pu-01-04 + manifest.json
└── output\
    ├── scripts_json\                # Target JSON naskah V3 per episode_id
    ├── batches_txt\                 # Target kompilasi TXT batch siap paste ke AI Studio
    ├── audio_raw\                   # Target WAV mentah hasil unduhan AI Studio
    ├── web_deploy\                  # Direktori output deploy web (saat ini kosong)
    └── logs\                        # Log 01_gen_script.log, csv_backups/, qa_screenshots/, web_qa_report.json
```

### 6.2 Matriks Status Aktual Setiap Modul & Skrip

| File | Status Aktual | Catatan Teknis Kritis |
|---|---|---|
| `master_produksi_v3.csv` | **READY V3** | 152 episode (106 sub-bab), 25 kolom, 82 batch homogen (`<= 1380` kata/batch). |
| `prompts_config_v3.json` | **READY V3** | Lengkap: `tts_locked_settings`, `depth_tiers`, `pacing_profiles`, `teaching_modes`, `companion_sheet_catalog`, `standard_quiz_options`, `pacing_matrix`, `visual_catalog`, `type_blueprints`, `linter_rules`. |
| `scripts/build_csv_v3.py` | **READY V3** | Deterministik membangun 152 episode + `P05-S` + `teaching_mode` + `companion_sheet`. |
| `src/csv_manager.py` | **READY V3** | Mendukung penuh 25 kolom (`REQUIRED_COLUMNS_V3`), atomic write + max 50 backups. |
| `src/prompt_builder_v3.py` | **READY V3** | Menyuntikkan `curriculum_specs`, 4 `teaching_modes`, catatan `companion_sheet`, & aturan TTS ketat. |
| `src/linter_v3.py` | **READY V3** | Validasi `blocks[]` 4 Babak, `visual_cues`, T10 quotes, anti-dangling CTA/link, `teaching_mode`, & compiler batch TXT. |
| `scripts/00b_build_curriculum_spec.py` | **READY V3** | Mendukung 152 episode, `POLA_A–D`, `companion_reference_table`, `--render-summary` (`{SUBTES}_ringkas.md`), `--pilot-only` (5 pilot batches), dan `--run-cdp` (auto-fill Playwright CDP + max 2x auto-repair). |
| `scripts/01_gen_script.py` | **READY V3** | CDP `:9222` (`Neon Medium`), 5 lapis anti-bot, auto-cooldown, `--require-approved-spec` gate, & `--dry-run` PASS. |
| `scripts/02_tts_launcher.py` | **READY V3** | Membaca `master_produksi_v3.csv` via `get_ready_batches_for_tts()`, cek durasi `<= 635s` & `95–160` WPM. |
| `src/scene_linter.py` | **READY V3** | Sudah mengunci 15 konten + 3 struktural (`variant` & 6 preset `geometry_canvas`). |
| `scripts/00_gen_sfx.py` | **READY** | Sudah menghasilkan 6 file `sfx_*.wav` di `assets_audio/`. |
| `scripts/01b_verify_math.py` | **READY V3** | Gate QC matematis & logika (`T01`–`T06`) berbasis SymPy + konsistensi `curriculum_specs/` & kunci kuis (`output/logs/math_audit.json`, `--dry-run` PASS). |
| `scripts/03b_pace_audio.py` | **READY V3** | Unified Batch Split + `stable-ts` Alignment (`load_faster_whisper` int8 CPU + fuzzy fallback) + Fill-to-Target `pacing_matrix` Profil A/B + `atempo=0.96` + BGM `-26/-23 dB` swell (opsional bila `bgm_lofi.wav` ada) + `-14.0 LUFS` (`--dry-run` PASS; menggantikan `03a`). |
| `scripts/04_build_web_scene.py` | **READY V3** | Membaca `master_produksi_v3.csv`, `blocks[]`, `curriculum_specs`, & `timeline.json` (plus `--allow-mock-timeline`), menyusun 15+3 template V3 + `companion_reference_table`, validasi via `scene_linter.py`, & update `status_scene`. |
| `scripts/05_qa_web_player.py` | **READY V3** | Playwright QA `1280×720` & `800×360` pada 4 tema: cek `0` error/overlap/clip, opsi `2opt`/`pq_4opt`/`ds_5opt`, Companion Table, & update `status_qa = PASS`. |
| `web_player/js/templates/index.js` | **READY V3** | Lengkap 15 konten V3 (`katex_stepper` max 3 baris + dim `0.35`, `cartesian_plot`, `geometry_canvas` 6 preset, `flowchart_tracer`, `slot_simulator`, `split_story_math`, `data_chart`, `syntax_blocks`, `sentence_compare` `proofread_lens`, `text_highlight` 4 varian) + 3 struktural (`2opt`/`pq_4opt`/`ds_5opt`) + Layer 2 Companion Cheat Sheet Table & search filter. |
| `scripts/04_gen_storyboard_cdp.py` & `04a_extract_sentences.py` | **LEGACY V1/V2** | Sisa arsitektur Remotion (`remotion_props/`, `remotion_storyboards/`, `src.linter`), tidak dipakai di pipeline Web Player V3. |

---

## 7. Skema Data & Kontrak JSON

### 7.1 `master_produksi_v3.csv` (25 Kolom)

`episode_id`, `subbab_id`, `part_number`, `total_parts`, `depth_tier`, `prioritas`, `batch_id`, `subtes`, `tipe_materi`, `pacing_profile`, `quiz_format`, `voice`, `style_key`, `judul_episode`, `cakupan_konsep`, `word_min`, `word_max`, `teaching_mode`, `companion_sheet`, `status_script`, `status_math_qc`, `status_audio`, `status_post`, `status_scene`, `status_qa`.

- Status `status_math_qc`: default `TODO` untuk `T01`–`T06` dan `NA` untuk `T07`–`T10`.

### 7.2 Kontrak `output/scripts_json/{episode_id}.json`

```json
{
  "episode_id": "ppu-02-01-p1",
  "subbab_id": "ppu-02-01",
  "part_number": 1,
  "total_parts": 3,
  "depth_tier": "STANDAR",
  "tipe_materi": "T07",
  "pacing_profile": "A",
  "quiz_format": "VERBAL_2OPT",
  "teaching_mode": "POLA_B_RULE_MATRIX",
  "companion_sheet": "TABLE_IMBUHAN",
  "blocks": [
    {
      "id": "b1_hook",
      "babak": 1,
      "role": "hook",
      "text": "Narasi bersih tanpa digit atau simbol...",
      "visual_hint": { "component": "syntax_blocks", "caption": "..." }
    }
  ],
  "visual_cues": {
    "babak_1_title": "Maks 52 karakter",
    "babak_1_component": "syntax_blocks",
    "babak_1_points": ["...", "..."],
    "babak_2_title": "Maks 52 karakter",
    "babak_2_component": "sentence_compare",
    "babak_2_steps": ["...", "..."],
    "babak_3_title": "Lab Kontras Salah vs Benar",
    "babak_3_component": "sentence_compare",
    "babak_3_wrong": "Bentuk salah ringkas",
    "babak_3_right": "Bentuk benar ringkas",
    "babak_4_quiz": {
      "format": "VERBAL_2OPT",
      "question": "Pertanyaan layar...",
      "options": { "A": "...", "B": "..." },
      "correct": "B",
      "anchor_text": "Kalimat jangkar end card"
    }
  }
}
```

### 7.3 Kontrak `curriculum_specs/{SUBTES}.json`

```json
{
  "subtes": "PPU",
  "updated_at": "YYYY-MM-DD HH:MM:SS",
  "episodes": {
    "ppu-02-01-p1": {
      "episode_id": "ppu-02-01-p1",
      "subbab_id": "ppu-02-01",
      "bab_code": "ppu-02",
      "part_number": 1,
      "total_parts": 3,
      "judul_episode": "...",
      "tipe_materi": "T07",
      "depth_tier": "STANDAR",
      "teaching_mode": "POLA_B_RULE_MATRIX",
      "companion_sheet": "TABLE_IMBUHAN",
      "diagnostic_tool_name": null,
      "spec_status": "DRAFT | APPROVED",
      "learning_goal": "...",
      "babak_1_intuition": { "first_principle_why": "...", "analogy": "...", "mental_model": "...", "bridge_from_prev": "" },
      "core_concepts_must_cover": ["..."],
      "concept_coverage_map": { "<poin>": "Babak 1 & Babak 2" },
      "babak_2_worked_example": { "case_type": "...", "exact_problem": "...", "key_steps": ["...", "..."], "verified_final_answer": "...", "clean_numbers_or_excerpt": "..." },
      "babak_3_contrast_lab": { "wrong_case": "...", "why_tricky": "...", "right_case": "...", "quick_check_rule": "...", "all_caps_keywords": ["..."] },
      "babak_4_quiz_plan": { "quiz_format": "VERBAL_2OPT", "tested_concept": "...", "exact_question": "...", "exact_options": ["...", "..."], "correct_key": "B", "verified_solution_reason": "...", "distractor_flaws": { "A": "..." }, "memory_anchor_exact": "..." },
      "visual_components_plan": [{ "babak": 1, "component": "syntax_blocks", "variant": null, "note": "..." }],
      "companion_reference_table": {
        "title": "...",
        "columns": ["...", "...", "..."],
        "rows": [["...", "...", "..."]]
      }
    }
  }
}
```

---

## 8. Workflow Eksekusi (Tahap 0 – Tahap 6), 5 Batch Pilot Test & *Definition of Done*

### 8.1 Alur Eksekusi End-to-End

1. **Tahap 0 — Pondasi & *Curriculum Spec Lock*:**
   - Regenerasi CSV bila perlu: `.\.venv\Scripts\python.exe scripts\build_csv_v3.py`
   - Inisialisasi spec: `.\.venv\Scripts\python.exe scripts\00b_build_curriculum_spec.py --init-skeleton`
   - Ekspor prompt per Bab (maks 4 ep/file): `--export-prompts --pilot-only` (atau `--subtes <SUBTES>`)
   - Isi RPP Mikro via `--run-cdp --batch P05-S,P02-V` (atau `--export-prompts` + `--import-and-render --subtes <SUBTES> --input <file.txt>`)
   - Audit 3 menit lewat `curriculum_specs/{SUBTES}_ringkas.md` → kunci dengan `--approve --subtes <SUBTES>`.
2. **Tahap 1 — Generasi Naskah (`01_gen_script.py`) + Math QC (`01b_verify_math.py`):**
   - Uji lokal: `.\.venv\Scripts\python.exe scripts\01_gen_script.py --dry-run` & `.\.venv\Scripts\python.exe scripts\01b_verify_math.py --dry-run`
   - Jalankan CDP (`chrome.exe --remote-debugging-port=9222`) untuk batch pilot/produksi: menghasilkan `output/scripts_json/{episode_id}.json`, `output/batches_txt/{batch_id}.txt`, lalu verifikasi via `01b_verify_math.py --batch <batch_id>`.
3. **Tahap 2 — Produksi Audio TTS Manual (`02_tts_launcher.py`):**
   - Jalankan per batch (maks `8` batch/hari, reset `15:00 WIB`), generate di AI Studio (`gemini-3.8-flash-tts`, Temp `0.85`), simpan WAV ke `output/audio_raw/{batch_id}_{voice}.wav` → status `RAW_DONE`.
4. **Tahap 3 — Unified Split, Alignment & Pedagogical Audio Pacing (`03b_pace_audio.py`):**
   - Pecah WAV batch per episode, alignment `stable-ts`, injeksi jeda Matriks Profil A/B, `atempo=0.96`, mixing `bgm_lofi.wav` (`-26 dB -> -23 dB`, opsional bila tersedia), normalisasi `-14 LUFS` → `audio_paced.mp3` + `timeline.json`.
5. **Tahap 4 — Build Web Scene & Companion Layer (`04_build_web_scene.py` + `web_player/js/templates/index.js`):**
   - Bangun `scene.json` (15 konten + 3 struktural) & validasi via `src/scene_linter.py`, serta ekspor `companion_reference_table` untuk halaman web (`status_scene = DONE`).
6. **Tahap 5 — Playwright Visual & Runtime QA (`05_qa_web_player.py`):**
   - Audit otomatis Desktop `1280×720` & Mobile Landscape `800×360` pada seluruh 4 tema (`light`, `prism`, `velvet`, `dark`): `0` console error/warning, `0%` overflow/clip/overlap, opsi `2opt`/`pq_4opt`/`ds_5opt` muat rapi, Companion Table ter-render → `status_qa = PASS`.
7. **Tahap 6 — Integrasi ke `d:\web` (`skolace.my.id`):**
   - Sinkronisasi aset audio ke R2/CDN (`SKOLACE_MEDIA_BASE_URL`), embed `.skolace-player`, dan render tabel pendamping dari `companion_reference_table`.

### 8.2 Daftar 5 Batch Pilot Test (`P01-V` – `P05-S`)

| Batch ID | Episode Anggota | Voice / Style | Tipe & Pola Mengajar | Companion Table | Tujuan Pengujian Pilot |
|---|---|---|---|---|---|
| **`P01-V`** | `pu-01-04-p1`, `pu-01-04-p2` | `Varo` / `ID_STD` | `T01` (`POLA_A_DEEP_DIVE`) | `NONE` | Menguji koherensi part 1→2, penalaran verbal `VERBAL_2OPT`, & Profil A |
| **`P02-V`** | `pk-01-05-p1`, `pk-01-05-p2` | `Varo` / `ID_STD` | `T03` (`POLA_A_DEEP_DIVE`) | `TABLE_RUMUS_PK_GEO` | Menguji `PQ_4OPT`, `DS_5OPT`, `katex_stepper`, `cartesian_plot`, & Profil B |
| **`P03-S`** | `pbm-02-01-p1`, `pbm-02-01-p2` | `Sulafat` / `ID_STD` | `T08` (`POLA_B_RULE_MATRIX`) | `TABLE_TANDA_BACA` | Menguji `sentence_compare`, kaidah ejaan visual, & pembatasan daftar hafalan |
| **`P04-SLBE`** | `lbe-02-03`, `lbe-01-01` | `Sulafat` / `LBE_BILINGUAL` | `T10` (`POLA_D_DIAGNOSTIC_TOOL`) | `NONE` | Menguji pengantar Indonesia + kutipan Inggris, `diagnostic_tool_name`, & `LBE_BILINGUAL` |
| **`P05-S`** | `ppu-02-01-p1`, `pbm-01-03` | `Sulafat` / `ID_STD` | `T07`/`T08` (`POLA_B_RULE_MATRIX`) | `TABLE_IMBUHAN`, `TABLE_KATA_BAKU` | **Pilot khusus Dual-Layer Katalog:** uji cepat + *Multi-Defect Surgery* di video & `companion_reference_table` di web |

### 8.3 Checklist *Definition of Done* (Per Episode & Global)

- [ ] `master_produksi_v3.csv` memuat 152 episode (106/106 sub-bab), 25 kolom, 0 batch campuran `(voice, style_key)`, semua batch `word_max <= 1380`.
- [ ] Seluruh RPP Mikro di `curriculum_specs/{SUBTES}.json` terisi nyata (0 placeholder), diaudit via `{SUBTES}_ringkas.md`, dan berstatus `APPROVED` (termasuk `companion_reference_table` `6–20` baris untuk tabel standar & `60–100` baris khusus `TABLE_KATA_BAKU` pada `pbm-01-03`).
- [ ] Naskah `output/scripts_json/{episode_id}.json` lolos `linter_v3.py` (`0` digit, `0` simbol, `0` brand, `0` klise AI, word count dalam `[word_min, word_max]`) & QC matematis (`T01`–`T06`).
- [ ] Audio `audio_paced.mp3` & `timeline.json` lolos QC (`95–160` WPM mentah, `atempo=0.96`, jeda Profil A/B presisi, `quiz_pause` `4.5s`/`5.0s`, `-14 LUFS`, `bgm_lofi.wav` ter-mix).
- [ ] Visual `scene.json` lolos `scene_linter.py` + `05_qa_web_player.py` di `1280×720` dan `800×360` pada 4 tema (`0` overflow, `0` overlap, `0` console error/warning).
- [ ] Seluruh kolom status `master_produksi_v3.csv` (`status_script`, `status_math_qc` [`NA`/`MATH_OK`], `status_audio`, `status_post`, `status_scene`, `status_qa`) berstatus tuntas sebelum deploy ke `d:\web`.

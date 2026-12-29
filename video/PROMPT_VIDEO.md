# PROMPT VIDEO v4.3 — Kartu Eksekusi Naskah Video (`@Utbk-Mcp`)

Acuan eksekusi ringkas agar setiap utas `@Utbk-Mcp` cukup membaca file ini + baris target di `video/master_produksi_v4.csv` + materi teks sumber `content/{subtes}/{subbab_id}.json`, lalu menulis `video/scripts/{episode_id}.v4.json` & memperbarui CSV dalam 1× commit atomik.

## 1. Alur Cepat & Gate Wajib
1. **Gate Fase Aktif (Reset Bersih 0/28):** Cek baris `episode_id` di `video/master_produksi_v4.csv`. Selama fase review pola dasar aktif, **HANYA kerjakan 28 episode `sampel_video_prioritas == true`** (`21 patokan_klaster VK01–VK21` + `7 unik_manual VU01–VU07` di `video/PETA_SAMPEL_VIDEO_IDENTIK.md`). **DILARANG** menggarap 118 episode `kloning_patokan` sebelum fase produksi massal dibuka.
2. **Text-First Rule:** Cek status `subbab_id` di `data/tracker_revisi.json`. Naskah video hanya ditulis jika materi teksnya minimal `revisi_gemini` / `cek_hp` / `final` (baca `content/{subtes}/{subbab_id}.json` agar 100% sinkron cakupan, sub-pola, dan batas soal).
3. **Kloning 100% Identik (Fase Massal Nanti):** Untuk `kloning_patokan`, baca `video/scripts/{patokan_video_rujukan}.v4.json` dan tiru persis struktur segmen, komponen Remotion, gaya opener, dan ritme `QuickCheckBar`-nya (substansi 100% baru mengikuti teks sub-bab target). Jika CSV memuat modifier `MINI_MATRIKS`, sisipkan 1 blok `RuleContrastDiff(mode: "mini_matrix")`.
4. **Audio-First Binding (NOL Angka Detik):** Jangan pernah menulis `start_sec`, `end_sec`, atau `EndCard` di `*.v4.json` — timestamp & `EndCard` `2,0 dtk` dihitung otomatis oleh `04_compile_scene_v4.py`.
5. **Simpan Atomik:** Tulis `video/scripts/{episode_id}.v4.json` + ubah `status_script` → `DRAFT_OK` di `video/master_produksi_v4.csv` dalam 1× commit lewat `repo_write`.

---

## 2. 5 Standar Sains Penyampaian & Isi (Wajib v4.3 — Anti-Revisi)

Seluruh naskah `*.v4.json` wajib mematuhi 5 prinsip riset video pembelajaran (*Mayer, Sweller, Brame, Guo dkk., TypeRighting*):

1. **Coherence & Anti-Redundansi (Maks. 2–3 Segmen per Sub-Pola):**
   - Khusus **`V3` (PM / Cerita):** **maks. 2 segmen per sub-pola** — (a) `DataFilterCard` atau `GeoGraphCanvas` (saring data + peta model), langsung masuk (b) `StepMathBoard` (hitung vertikal + cek realita satuan). **`ThreeStageModel` hanya boleh dipakai 1×** di segmen `anchor` atau `recap` (dilarang mengulang angka/hitungan yang sama di 3 segmen berturut-turut).
   - Semua sub-format lain: maks. **2–3 segmen per sub-pola**. Jangan memanjangkan 1 sub-pola jadi 4 segmen.
2. **Personalization & Gaya Tutur Lisan Alami:**
   - Target panjang kalimat `narration_tts`: **12–16 kata/kalimat** (hindari kalimat >24 kata atau anak kalimat bertingkat ala brosur/artikel).
   - Gunakan bahasa tutur tutor yang jernih dan langsung: ganti istilah tulis kaku (*"ejaan yang disempurnakan edisi lima"* → *"EYD lima"*, *"klausa negatif"* → *"bagian yang ada kata tidak-nya"*, *"kontribusi sejati tiap mitra"* → *"bobot tiap orang"*).
3. **Active Retrieval Aman Bocor (`QuickCheckBar`):**
   - `props.kind` wajib **`"verbal"`** (`countdown_sec: 5.0`) untuk `V1A/V1B/V4A/V4B`, atau **`"calc"`** (`countdown_sec: 7.0`) untuk `V2A/V2B/V3` (**dilarang** memakai `"math"`).
   - Di `narration_tts` segmen kuis, wajib sisipkan penanda potong eksplisit **`[PAUSE_5S]`** atau **`[PAUSE_7S]`** tepat sebelum kunci jawaban (mis. `"...Silakan pause dulu jika butuh waktu. [PAUSE_5S] Jawabannya: ..."`), agar `03b_pace_audio.py` menyisipkan hening pasti tanpa membocorkan kunci.
4. **Visual Variety & Zero Filler (Light Aero Prism 720p Pixel-Lock):**
   - Dilarang memakai komponen yang sama (terutama `RuleContrastDiff`) lebih dari **3 segmen berturut-turut** — selingi dengan `LogicArrowVenn`, `StepMathBoard`, `GeoGraphCanvas`, atau `XRaySnippetBox` sesuai sub-format.
   - **0 Teks Filler di `props`:** dilarang menaruh kalimat kosong generik seperti *"Amati bentuk..."*, *"Baca visual dulu"*, *"Selalu jaga konsistensi EYD V"*, *"Cocokkan titik potong..."*, atau mengulang teks yang sudah ada di panggung utama.
5. **Presisi Substansi Mikro (Anti-Halusinasi):**
   - Dilarang menambah fakta/atribut fiktif di luar premis/soal (mis. menambahkan *"tanpa penjagaan"* pada negasi yang tidak disebut di premis).
   - Di `DataFilterCard`, `noise` wajib berupa pengganggu realistis dari soal cerita (mis. tahun berdiri, jumlah cabang lain, pajak yang sudah termasuk), bukan karangan artifisial (*"tangki biru, suhu 27°C"*).

---

## 3. Skema Kanonik `video/scripts/{episode_id}.v4.json`

```json
{
  "episode_id": "pk-01-02-p1",
  "subbab_id": "pk-01-02",
  "subtes": "PK",
  "sub_format": "V2A",
  "modifiers": [],
  "tier": "TUNTAS",
  "bobot_subpola": "B2",
  "jumlah_subpola": 3,
  "opening_pattern": "TRAP_SYARAT_TANDA",
  "voice": "Varo",
  "style_key": "ID_STD",
  "judul": "Maksimal 80 karakter, jelas & ringkas",
  "companion_sheet": "TABLE_RUMUS_PK_GEO",
  "segments": [
    {
      "seg_id": "s01_opener",
      "role": "opener",
      "chapter_label": "Opener • Jebakan",
      "component": "DirectOpener",
      "sfx": "sfx_whoosh",
      "reveal_anchors": ["frasa kunci 1", "frasa kunci 2", "frasa kunci 3"],
      "narration_tts": "Teks bicara TTS 30-45 kata...",
      "props": { "...": "..." }
    }
  ]
}
```

- **`role` resmi:** `"opener"` (segmen 1), `"anchor"` (peta/aturan 1 layar), `"core"` (bedah sub-pola), `"recap"` (rekap 1 layar), `"quiz"` (segmen terakhir `QuickCheckBar`).
- **`sfx` resmi (`ALLOWED_SFX`):** `"sfx_chime"`, `"sfx_cross"`, `"sfx_pop"`, `"sfx_swipe"`, `"sfx_tick"`, `"sfx_whoosh"` (opsional pada `QuickCheckBar` bila `auto_sfx: true`).
- **`reveal_anchors`:** array 2–4 frasa singkat yang **WAJIB muncul persis (case-insensitive) di dalam `narration_tts`** segmen tersebut agar compiler `04_compile_scene_v4.py` dapat memetakan timestamp `reveal_steps[]` secara akurat.

---

## 4. Kontrak Props 11 Komponen Aktif (`EndCard` Otomatis — Light Aero Prism v4.4 Full-Canvas & Concrete)

**Aturan Visual & Pedagogi Anti-Polos (Wajib v4.5):**
- **Intuisi Dulu, Bukan Diktat Rumus:** Mulai setiap pola dari rasa/logika konkret (*"Kapan janji dianggap bohong?"*, *"Cukup 1 syarat bolong sudah gagal"*), baru tampilkan simbol formal. Dilarang mencampur konsep yang belum diajarkan ke pola sebelumnya (mis. jangan menyelipkan batas angka `≤ 25°C` di Pola 2 sebelum batas angka dibahas di Pola 4).
- **Opener Tanpa Spoiler:** `DirectOpener` hanya membuka premis + jebakan yang diucapkan audio; **dilarang membocorkan kunci jawaban Pola 1** di layar opener.
- **Sinkronisasi Audio ↔ Aksi Visual:** Setiap poin penting yang dijelaskan di `narration_tts` wajib terwakili di layar (`premise`/`context_sentence`, `strike_words`, `result_sentence`, `note`, `points[]`) dengan **3–4 `reveal_anchors`** yang memicu aksi visual bertahap—tidak ada penjelasan penting yang cuma ada di audio sementara layar diam.
- **Label Dinamis (0 Hardcoded) & Opsi Kuis Simetris:** `LogicArrowVenn` wajib menyertakan `step_tag`; `QuickCheckBar` wajib menyertakan `context`, `question`, `options` (panjang seragam), `correct_option`, `answer`, dan `explanation_steps: [{before, after, note}]`.

| Komponen | `mode` / `preset` | Props Wajib (Sesuai `remotion_web/`) |
| :--- | :--- | :--- |
| **`DirectOpener`** | `trap_statement` \| `broken_sentence` \| `question_first` \| `rule_corpus` | `mode`, `badge`, `premise`, `trap_text?`, `strike_word?`, `headline`, `subline`, `hint` |
| **`ChapterHeader`** | — | `pill`, `title`, `subtitle`, `items?: [{num, label, formula}]` |
| **`RuleContrastDiff`** | `wrong_vs_right` \| `before_after` | `mode`, `title`, `context_sentence?`, `left_label`, `right_label`, `left_text`, `right_text`, `highlight_wrong?`, `highlight_right?`, `diff_note` |
| **`RuleContrastDiff`** | `mini_matrix` *(maks 5 baris)* | `mode: "mini_matrix"`, `title`, `columns: [c1, c2, c3]`, `rows: [{label, left, right, highlight?}]` |
| **`LogicArrowVenn`** | `relation` \| `venn` | `relation`: `title`, `context_sentence?`, `nodes: [{step_tag, label, sub, tone}]`, `note?`. `venn`: `title`, `sets: [s1, s2]`, `center_label`, `note?` |
| **`StepMathBoard`** | — | `title`, `boundary_badge?`, `steps: [{latex, reason, highlight?}]` *(reason 3–8 kata, tanpa kotak pill berat)* |
| **`GeoGraphCanvas`** | `cartesian_parabola` \| `number_line` \| `triangle_geo` \| `circle_tangent` \| `solid_3d_2d` \| `bar_line_chart` \| `pie_chart` atau `raw_svg` | `title`, `caption`, `points?: [{badge, text}]`, plus prop preset (mis. `number_line`) atau `raw_svg` *(XML 1 baris, kutip `'`, `viewBox`, tanpa `<script>`/`on*=`, kontras aman mode terang)* |
| **`LiveTraceTable`** | `trace_grid` \| `constraint_slots` \| `morfem_align` | `morfem_align`: `title`, `pairs: [{source, gloss, highlight?}]`, `note?`. `trace_grid`/`constraint_slots`: `title`, `headers[]`, `rows[][]`, `note?` |
| **`DataFilterCard`** | — | `title`, `noise: [...]`, `key_data: [{label, value, unit}]` |
| **`ThreeStageModel`** | — | `title`, `stages: [{label, content}]` *(hanya 1× di `anchor`/`recap`)* |
| **`XRaySnippetBox`** | `lang: "ID" \| "EN"` | `lang`, `title`, `snippet`, `highlight`, `gloss?`, `distractors: [{label, text, reason}]` |
| **`QuickCheckBar`** | `kind: "verbal" \| "calc"` | `kind`, `countdown_sec` (`5.0` verbal / `7.0` calc), `pause_text`, `context?`, `question`, `options?: [{id, text}]`, `correct_option?`, `answer`, `explanation?`, `auto_sfx: true` |

---

## 5. Anggaran Kata & Checklist Anti-Error (`scripts/validate_video.py`)

- [ ] **Opener `0:00–0:15`:** tepat **30–45 kata** sesuai `opening_pattern` CSV; 0 gimmick (*"pernahkah kamu"*, *"mari kuasai"*, *"mari kita bedah"*, *"halo teman-teman"*, *"di video kali ini"*, *"aturan emas"*, *"kunci emas"*).
- [ ] **Total Kata:** masuk rentang `word_min..word_max` CSV dan **≤ 1.050 kata** (~7:00 mnt).
- [ ] **Bobot Sub-Pola:** rata-rata blok inti tidak `OVERLOAD` (`< 140` kata/`B2` atau `< 95` kata/`B1`) dan tidak `BLOAT` (`> 280` kata/`B2` atau `> 190` kata/`B1`).
- [ ] **Kalimat TTS Lisan:** mayoritas kalimat 12–16 kata (hindari >24 kata), 0 simbol LaTeX mentah (`$`, `\frac`) di `narration_tts`.
- [ ] **Anti-Redundansi & Visual Variety:** maks. 2 segmen/sub-pola `V3`; `ThreeStageModel` maks. 1–2×/episode; komponen sama maks. 3× berturut-turut; teks layar aktif ≤ 25 kata; 0 teks *filler*.
- [ ] **0 CTA Lisan:** dilarang menyebut *subscribe, like, share, komentar, kunjungi website, klik link,* atau *"Skoles"*.
- [ ] **LaTeX & `reveal_anchors` Valid:** di `props` pakai LaTeX JSON **double backslash** (`\\frac`, `\\neq`, `\\ge`, `\\to`) dan koma desimal `{,}`; setiap item `reveal_anchors[]` wajib ada persis di `narration_tts`.
- [ ] **`QuickCheckBar`:** `kind: "verbal"` + `5.0` dtk + `[PAUSE_5S]` (`V1A/V1B/V4A/V4B`), atau `kind: "calc"` + `7.0` dtk + `[PAUSE_7S]` (`V2A/V2B/V3`).

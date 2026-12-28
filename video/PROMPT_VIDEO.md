# PROMPT VIDEO v4.1 — Kartu Eksekusi Naskah Video (`@Utbk-Mcp`)

Acuan eksekusi ringkas agar setiap utas `@Utbk-Mcp` cukup membaca file ini + baris target di `video/master_produksi_v4.csv` + materi teks sumber `content/{subtes}/{subbab_id}.json`, lalu menulis `video/scripts/{episode_id}.v4.json` & memperbarui CSV dalam 1× commit atomik.

## 1. Alur Cepat & Gate Wajib
1. **Gate Fase Aktif:** Cek baris `episode_id` di `video/master_produksi_v4.csv`. Selama fase review pola dasar aktif, **HANYA kerjakan 26 episode `sampel_video_prioritas == true`** di `video/PETA_SAMPEL_VIDEO_IDENTIK.md` (jangan garap 115 episode `kloning_patokan` sebelum fase produksi massal dibuka).
2. **Text-First Rule:** Cek status `subbab_id` di `data/tracker_revisi.json`. Naskah video hanya ditulis jika materi teksnya minimal `revisi_gemini` / `cek_hp` / `final` (baca `content/{subtes}/{subbab_id}.json` agar 100% sinkron cakupan, sub-pola, dan batas soal).
3. **Kloning 100% Identik (Fase Massal Nanti):** Untuk `kloning_patokan`, baca `video/scripts/{patokan_video_rujukan}.v4.json` dan tiru persis struktur segmen, komponen Remotion, gaya opener, dan ritme `QuickCheckBar`-nya (substansi 100% baru mengikuti teks sub-bab target). Jika CSV memuat modifier `MINI_MATRIKS`, sisipkan 1 blok `RuleContrastDiff(mode: "mini_matrix")`.
4. **Audio-First Binding (NOL Angka Detik):** Jangan pernah menulis `start_sec`, `end_sec`, atau `EndCard` di `*.v4.json` — timestamp & `EndCard` `2,0 dtk` dihitung otomatis oleh `04_compile_scene_v4.py`.
5. **Simpan Atomik:** Tulis `video/scripts/{episode_id}.v4.json` + ubah `status_script` → `DRAFT_OK` di `video/master_produksi_v4.csv` dalam 1× commit.

---

## 2. Skema Kanonik `video/scripts/{episode_id}.v4.json`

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

## 3. Kontrak Props 11 Komponen Aktif (`EndCard` Otomatis)

| Komponen | `mode` / `preset` | Props Wajib (Sesuai `remotion_web/`) |
| :--- | :--- | :--- |
| **`DirectOpener`** | `trap_statement` \| `broken_sentence` \| `question_first` \| `rule_corpus` | `mode`, `badge`, `headline`, `subline`, `hint` |
| **`ChapterHeader`** | — | `pill`, `title`, `subtitle` |
| **`RuleContrastDiff`** | `wrong_vs_right` \| `before_after` | `mode`, `title`, `left_label`, `right_label`, `left_text`, `right_text`, `diff_note` |
| **`RuleContrastDiff`** | `mini_matrix` *(maks 5 baris)* | `mode: "mini_matrix"`, `title`, `columns: [c1, c2, c3]`, `rows: [{label, left, right, highlight?}]` |
| **`LogicArrowVenn`** | `relation` \| `venn` | `relation`: `title`, `nodes: [{label, sub, tone}]`, `note?`. `venn`: `title`, `sets: [s1, s2]`, `center_label`, `note?` |
| **`StepMathBoard`** | — | `title`, `boundary_badge?`, `steps: [{latex, reason, highlight?}]` *(reason 4–10 kata)* |
| **`GeoGraphCanvas`** | `cartesian_parabola` \| `triangle_geo` \| `circle_tangent` \| `solid_3d_2d` \| `bar_line_chart` \| `pie_chart` \| `number_line` atau `raw_svg` | `title`, `caption`, plus prop preset atau `raw_svg` *(XML 1 baris, kutip `'`, `viewBox`, tanpa `<script>`/`on*=`, bisa adaptasi dari teks web)* |
| **`LiveTraceTable`** | `trace_grid` \| `constraint_slots` \| `morfem_align` | `morfem_align`: `title`, `pairs: [{source, gloss, highlight?}]`, `note?`. `trace_grid`/`constraint_slots`: `title`, `headers[]`, `rows[][]`, `note?` |
| **`DataFilterCard`** | — | `title`, `noise: [...]`, `key_data: [{label, value, unit}]` |
| **`ThreeStageModel`** | — | `title`, `stages: [{label, content}]` *(4 tahap: Data Kunci → Model → Hitung → Cek Satuan)* |
| **`XRaySnippetBox`** | `lang: "ID" \| "EN"` | `lang`, `title`, `snippet`, `highlight`, `gloss?`, `distractors: [{label, text, reason}]` |
| **`QuickCheckBar`** | `kind: "verbal" \| "calc"` | `kind`, `countdown_sec` (`5.0` verbal / `7.0` hitung), `pause_text`, `question`, `answer`, `auto_sfx: true` |

---

## 4. Anggaran Kata & Checklist Anti-Error (`scripts/validate_video.py`)

- [ ] **Opener `0:00–0:15`:** tepat **30–45 kata** sesuai `opening_pattern` CSV; 0 gimmick (*"pernahkah kamu"*, *"mari kuasai"*, *"mari kita bedah"*, *"halo teman-teman"*, *"di video kali ini"*, *"aturan emas"*, *"kunci emas"*).
- [ ] **Total Kata:** masuk rentang `word_min..word_max` CSV dan **≤ 1.050 kata** (~7:00 mnt).
- [ ] **Bobot Sub-Pola:** setelah dikurangi blok tetap (~180–260 kata), rata-rata blok inti tidak `OVERLOAD` (`< 140` kata/`B2` atau `< 95` kata/`B1`) dan tidak `BLOAT` (`> 280` kata/`B2` atau `> 190` kata/`B1`).
- [ ] **Anti-Redundansi Layar:** teks layar aktif per blok ringkas (**≤ 25 kata** untuk blok non-matriks); `narration_tts` menjelaskan alur/alasan, bukan menyalin mentah layar.
- [ ] **0 CTA Lisan:** dilarang menyebut *subscribe, like, share, komentar, kunjungi website, klik link,* atau *"Skoles"*.
- [ ] **LaTeX & TTS Bersih:** di `narration_tts` tulis ucapan alami Bahasa Indonesia (*"dua puluh lima"*, *"kurang dari sama dengan"* — jangan taruh simbol LaTeX mentah di TTS); di `props` pakai LaTeX JSON **double backslash** (`\\frac`, `\\neq`, `\\ge`, `\\to`) dan koma desimal `{,}`.
- [ ] **`reveal_anchors` Valid:** setiap anchor di `reveal_anchors[]` wajib ada sebagai substring di `narration_tts` segmennya.
- [ ] **`QuickCheckBar`:** `5.0` dtk untuk `V1A/V1B/V4A/V4B`, `7.0` dtk untuk `V2A/V2B/V3`; narasi menyertakan aba-aba *pause* singkat sebelum jeda & jawaban 1–2 kalimat.

# Context Packet untuk Gemini Neon: Analisis Mengapa Video `ppu-02-01-p1` (Revisi Terakhir V10) Mencapai Hasil Maksimal

> Dokumen ini disiapkan sebagai konteks terstruktur untuk di-paste atau di-upload ke **Gemini Neon (Web Chat)** guna menganalisis arsitektur, faktor teknis keberhasilan `ppu-02-01-p1`, serta kesenjangan (*gap*) antara `ppu-02-01-p1` (jalur V10 bespoke) dan pipeline generik (`scene_engine.js` / `pbm-01-03`) untuk skala 152 episode.

---

## 1. Ringkasan Eksekutif & Kondisi Aktual Workspace

- **Platform:** SkolAce UTBK-SNBT Gen 2.5 — *Dual-Layer Web Learning*:
  - **Layer 1:** Web-Native Motion Lesson Player (`1280×720` Virtual Stage, 60 FPS, GSAP `3.12.5` + KaTeX `0.16.11`, *auto-pause* kuis interaktif, subtitle per kata).
  - **Layer 2:** Companion Cheat Sheet Table (`#companion-sheet-section`) dengan filter kategori & pencarian.
- **Skala Target Kurikulum:** 7 subtes → 106 sub-bab → **152 episode** (82 batch di `master_produksi_v3.csv`).
- **Realitas di Disk (`web_player/lessons/`):** Saat ini hanya ada **2 episode** yang memiliki artefak lengkap:
  1. `ppu-02-01-p1` (*Afiksasi Bag. 1: Peluluhan K-P-T-S & Pembeda Akhiran -kan vs -i*, voice `Sulafat`, pacing profile `A`) → **Hasil video sangat maksimal (V10)**.
  2. `pbm-01-03` → Menggunakan renderer generik data-driven (`scene_engine.js` + `scene.json`), belum memakai arsitektur V9/V10.

---

## 2. Arsitektur Routing Player (`web_player/js/engine.js`)

Di `web_player/js/engine.js` (baris `1104-1194`), player memilih renderer dengan prioritas 3-jalur:

1. **Path 1 — Custom V10 (`window.SkolAceCustomLessons[subbabId].build`)**:
   - **Hanya aktif untuk `ppu-02-01-p1`** melalui `web_player/js/custom_lessons/ppu-02-01-p1.js` (2.317 baris).
   - Menggantikan renderer `scene.json` pada stage, sambil tetap membaca `timeline.json`, `scene.json` (untuk `companion_reference_table` & metadata kuis), dan `SkolAceWritingKit`.
2. **Path 2 — Data-Driven (`window.SkolAceSceneEngine.build`)**:
   - Aktif untuk `pbm-01-03` dan episode standar hasil `scripts/04_build_web_scene.py` + `web_player/js/templates/index.js` (19 template konten + 3 struktural + 46 SVG props di `svg_props.js`).
3. **Path 3 — Legacy (`window.SkolAceScenes[subbabId].build`)**:
   - Fallback lama.

---

## 3. Faktor Teknis yang Membuat `ppu-02-01-p1` (Revisi Terakhir) Maksimal

### A. Audio Pacing & Alignment (`scripts/03b_pace_audio.py` & `timeline.json`)
- **Tempo `0.90`:** `DEFAULT_PACING_MATRIX["A"]` memakai `"atempo": 0.90` (`timeline.json` mencatat `"tempo": 0.9`, `"tempo_filter": "atempo+soxr"`). Durasi akhir `ppu-02-01-p1` adalah **`369.228` detik** (`6` menit `9` detik).
- **Word Alignment Sempurna:** `"align_match_ratio": 1.0` (100% kata di naskah berhasil di-align ke timestamp audio).
- **Jeda Pedagogis Diperlebar (Profile A):**
  - `default` / `sentence`: `0.95s`
  - `hook_to_subconcept` / `subconcept_to_subconcept` / `subconcept_to_setup`: `1.85s`
  - `setup_to_step` / `step_to_step`: `1.45s`
  - `wrong_to_right`: `1.50s` | `right_to_wrong`: `1.45s`
  - `chapter_end`: `2.90s`
  - `quiz_pause_sec`: `4.5s` (`331.614s` – `336.114s`)
- **Catatan SSOT Drift:** `web_player/lessons/manifest.json` masih mencatat `duration_sec: 335.014` (nilai sebelum tempo `0.90`), sedangkan `timeline.json` aktual adalah `369.228s`. Selain itu `bgm_mixed: false` karena `assets_audio/bgm_lofi.wav` belum ada di disk.

### B. Sync Engine Deterministik 100% (`web_player/js/writing_kit.js`)
`SkolAceWritingKit` (V9, 560 baris) menyediakan `createSyncClock(timeline)` yang memetakan setiap animasi langsung ke `timeline.json` (`blocks[].words[]`):
- API: `atWord(phrase, occ, lead, {blockId})`, `wordSpan()`, `phraseWordSpans()`, `blockSpan()`.
- **0 timestamp hardcoded** di `ppu-02-01-p1.js`.
- Jika tempo atau jeda di `03b_pace_audio.py` berubah, seluruh koreografi otomatis ikut bergeser presisi tanpa edit manual timestamp.
- **Bukti QA (`output/logs/qa_v10_report.json`):**
  - `sync_clock.totalQueries`: `139`
  - `exactHits`: **`139` (100%)**
  - `fuzzyFallbacks`: `0`
  - `misses`: `0`

### C. Primitif Live-Writing & Zero Layout Shift (`writing_kit.js`)
- `writeText` & `writeWordSequence`: Efek menulis tinta live (*left-to-right clip reveal* + kursor pena `.sp-ink-nib`).
- `drawSvgStroke`: Gambar garis SVG berbasis `stroke-dashoffset` yang **100% scrub-safe** (aman di-seek maju/mundur).
- `vocalHighlight` & `svgPartSpotlight`: Sorotan elemen sinkron saat narator menyebut kata kunci tertentu.
- `reserveGrid`: Reservasi slot grid sebelum elemen muncul sehingga menghasilkan **0px layout shift** saat kartu muncul bertahap.

### D. Koreografi Editorial V10 (`web_player/js/custom_lessons/ppu-02-01-p1.js`)
- **Stage Lifecycle Bersih:** Helper `makeStage(id, enterAt, exitAt)` & `makeStinger(...)` di dalam `.sp-active-zone` (`x=40..1240, y=72..585`).
- **Tactile Editorial Craft:** Peta afiks simetris 2×2 (`tax-slot-1..4`, ukuran masing-masing `584×190` px) tanpa kabel kusut, SVG duotone berlapis (mis. `buildPadlockSvg`), kartu/tile 3D taktil, dan tipografi stage `>=16px`.
- **Theme-Agnostic 100%:** **0 hardcoded hex colors** — seluruh fill, stroke, dan background memakai CSS variables `var(--v-*)` dan `color-mix(in srgb, ...)` dari `web_player/css/tokens.css` sehingga tampil konsisten di 4 tema (`light`, `dark`, `velvet`, `prism`).
- **Beat Audit (`scripts/gen_beat_audit.py`):** Menyinkronkan `beat_audit.json` (210 beat untuk `ppu-02-01-p1`) terhadap `timeline.json`.

### E. Verifikasi QA Playwright Multi-State (`scripts/qa_v10_pilot.py` → `output/logs/qa_v10_report.json`)
Hasil eksekusi terakhir (`2026-12-13T19:36:30`):
- `pass`: **`true`**
- `hardcoded_hex_issues`: `[]`
- **Desktop `1280×720`:** `pass: true`, **35 checkpoint dinamis** (`01_hook_start` s/d `35_anchor_end`) semua `violations: []`, `maxY2 <= 583.7` (batas aman `<= 585`), `tax_shift_issues: []`, `console_errors: []`, `page_errors: []`.
- **Mobile Landscape `800×360`:** `pass: true`, `max_controls_height: 52`, `page_errors: []`, `violations: []`.
- **Companion Table:** 20 aturan (`1. Prefiks`: 8, `2. Infiks`: 4, `3. Sufiks`: 4, `4. Konfiks`: 4), pencarian `"memesona"` → 1 baris, `mobile_390_horizontal_overflow: false`.

---

## 4. Perbandingan: Jalur V10 (`ppu-02-01-p1`) vs Jalur Generik (`scene_engine.js`)

| Aspek | `ppu-02-01-p1` (V10 Custom) | Episode Lain / `pbm-01-03` (Data-Driven) |
|---|---|---|
| **File Renderer** | `custom_lessons/ppu-02-01-p1.js` (2.317 baris) | `scene_engine.js` + `templates/index.js` + `scene.json` |
| **Sinkronisasi Audio** | `createSyncClock` (`atWord` per frasa, 139/139 exact hit) | Level blok/beat kasar dari `scene.json` |
| **Animasi Teks & SVG** | `writing_kit.js` (`writeText`, `.sp-ink-nib`, `drawSvgStroke`, `reserveGrid`) | `motion_kit.js` + template generik (`word_spell_morph`, dll.) |
| **Layout Shift** | 0px (terjamin `reserveGrid` + QA 35 checkpoint) | Bergantung pada template & `autoFitSvgBoxes` |
| **Skalabilitas** | Sangat tinggi kualitasnya, tapi *bespoke* (1 file JS per episode) | Skalabel untuk 152 episode, tapi kualitas visual/mikro-sync kalah jauh dari V10 |

---

## 5. Pertanyaan / Prompt Analisis untuk Gemini Neon

*(Copy-paste bagian ini bersama konteks di atas ke Gemini Neon)*:

> Berdasarkan konteks arsitektur dan hasil QA `ppu-02-01-p1` (V10) di atas:
> 1. **Bedah Faktor Kunci:** Dari kombinasi pacing `0.90x` + silences `03b_pace_audio.py`, `createSyncClock` (`atWord` 100% exact hit), primitif `writing_kit.js` (`writeText`, `drawSvgStroke`, `reserveGrid`), dan desain `ppu-02-01-p1.js`, elemen mana yang paling berkontribusi terhadap lompatan kualitas visual & pedagogis?
> 2. **Strategi Generalisasi (Scaling ke 152 Episode):** Bagaimana cara membawa kualitas V9/V10 (`writing_kit.js` + `atWord` micro-sync + `reserveGrid` + 0px shift + 0 hex hardcoded) ke dalam `scene_engine.js` / `templates/index.js` + `04_build_web_scene.py` agar tidak perlu menulis 2.300 baris JS *bespoke* per episode?
> 3. **Desain Skema `scene.json` V10 / Beat Compiler:** Usulkan rancangan skema JSON deklaratif (menggabungkan `stage_payload` + `atWord` cues + `reserveGrid` slots + `writeText`/`drawSvgStroke` actions) yang bisa di-generate oleh LLM dan dieksekusi oleh `scene_engine.js` dengan kualitas setara `ppu-02-01-p1.js`.
> 4. **Prioritas Perbaikan Pipeline:** Apa langkah paling berdampak untuk menutup SSOT drift (`manifest.json` duration, `bgm_lofi.wav`, `qa_v10_pilot.py` menjadi general `05_qa_web_player.py`) sebelum produksi massal?

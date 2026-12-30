# Peta Sampel Dasar Video 100% Identik — Rencana Produksi Video SkolAce v4.3

> **FASE AKTIF: RESET BERSIH 0/28 SAMPEL DASAR VIDEO (MULAI DARI NOL & TERKONTROL)**
> Seluruh sampel lama dibersihkan agar penulisan dimulai dari nol mengikuti standar sains v4.3 (`video/PROMPT_VIDEO.md` + Light Aero Prism 720p Pixel-Lock). Pekerjaan produksi video ke depan **dikunci HANYA pada 28 sampel dasar di dokumen ini** (`sampel_video_prioritas: true`: **21 `patokan_klaster` `VK01`–`VK21`** + **7 `unik_manual` `VU01`–`VU07`**). Seluruh **119 episode `kloning_patokan`** dibekukan sampai review sampel dasar tuntas agar sisanya bisa langsung produksi massal 100% identik tanpa bongkar ulang komponen Remotion atau pola naskah.

Dokumen ini mengunci pembagian sampel audit manual untuk seluruh **147 episode** di `video/master_produksi_v4.csv` (selaras 100% dengan **102 Sub-bab Materi Murni Decoupled**: memisahkan `pbm-01-05` K-T-S-P, `pbm-02-05` Titik/Titik Koma, `pk-01-06` Logaritma Dasar, `pk-01-07` Nilai Mutlak, dan `pk-05-05` Segi Empat/Lingkaran/Arsiran, serta melebur `ppu-02-04` dan `lbi-01-02`) agar setiap episode sisa memiliki tepat **1 file naskah `*.v4.json` & `*.scene.json` patokan yang 100% identik** `sub_format`, kombinasi komponen Remotion (`12 blok modular`), preset visual `GeoGraphCanvas`/`LiveTraceTable`/`RuleContrastDiff`, gaya `DirectOpener`, `voice`/`style_key`, dan ritme `QuickCheckBar`-nya.

---

## Ringkasan Komposisi 147 Episode Video

| Kategori `peran_sampel_video` | Jumlah Ep | Status Saat Ini | Fungsi di Pipeline Produksi |
| :--- | :---: | :--- | :--- |
| **`patokan_klaster`** (`VK01`–`VK21`) | **21** | **0/21 (`TODO` semua)** | Sampel emas wajib audit manual (naskah + audio TTS asli + render MP4 + cek HP 720p). Menjadi cetakan 100% identik bagi seluruh kembarannya. |
| **`unik_manual`** (`VU01`–`VU07`) | **7** | **0/7 (`TODO` semua)** | Episode 1-of-1 bermekanika/mode komponen unik (nol kembaran). Digarap & diaudit manual mandiri tanpa menahan produksi klaster. |
| **`kloning_patokan`** | **119** | **DIBEKUKAN sementara** | Episode kembar identik. Langsung diproduksi massal meniru 100% struktur `patokan_video_rujukan` setelah sampel dasar lulus review. |
| **Total** | **147** | **0/28 sampel selesai** | **28 sampel dasar (21 patokan + 7 unik)** membuka produksi cepat **119 episode kembar**. |

---

## A. 21 Patokan Klaster Kembar Video (21 Patokan + 119 Kembar Identik = 140 Episode)

| Klaster | Cakupan Format Identik (Komponen & Visual) | Sub-Format & Modifier | Patokan (`sampel_video_prioritas`) | Status | Episode Kembar Identik (`patokan_video_rujukan` = Patokan) | Total |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| **`VK01`** | Logika Verbal & Panah Implikasi/Kausal (`LogicArrowVenn` panah, `Varo`) | `V1A` | `pu-02-02-p2` | `TODO` 🔴 | `pu-02-01`, `pu-02-02-p1`, `pu-02-03-p1`, `pu-02-03-p2`, `pu-01-03-p1` *(+`MINI_MATRIKS`)*, `pu-01-03-p2` | **7** |
| **`VK02`** | Sintaksis `[S]-[P]-[O]-[K]` & Semantik ID (`RuleContrastDiff(before_after)`, `Sulafat`) | `V1A` | `ppu-03-01` | `TODO` 🔴 | `ppu-01-01`, `ppu-02-03`, `ppu-03-02`, `ppu-03-03`, `ppu-03-04`, `pbm-04-01-p1`, `pbm-04-01-p2`, `pbm-04-02` | **9** |
| **`VK03`** | Mekanika Kalimat Bilingual EN (`RuleContrastDiff(before_after)`, `LBE_BILINGUAL`) | `V1A` + `BILINGUAL_EN` | `lbe-02-03` | `TODO` 🔴 | `lbe-02-04-p1` *(+`MINI_MATRIKS`)* | **2** |
| **`VK04`** | Filter Katalog Kata, Ejaan, K-T-S-P & Imbuhan (`RuleContrastDiff(wrong_vs_right)` kata) | `V1B` | `pbm-01-03` | `TODO` 🔴 | `pbm-01-01`, `pbm-01-02`, `pbm-01-05`, `pbm-01-04`, `ppu-01-02`, `ppu-01-03`, `ppu-02-01-p1`, `ppu-02-01-p2`, `ppu-02-02` | **10** |
| **`VK05`** | Filter Tanda Baca & Konjungsi Kalimat Utuh (`RuleContrastDiff(wrong_vs_right)` kalimat) | `V1B` | `pbm-02-01` | `TODO` 🔴 | `pbm-02-05`, `pbm-02-02`, `pbm-02-03`, `pbm-03-01`, `pbm-03-02`, `pbm-03-03` | **7** |
| **`VK06`** | Aljabar, Logaritma & Hitung KaTeX Non-Visual (`StepMathBoard` Papan Split 42:58) | `V2A` *(Non-Visual)* | `pk-01-02-p1` | `TODO` 🔴 | `pu-03-01`, `pu-03-03`, `pu-03-04`, `pk-01-01-p1`, `pk-01-01-p2`, `pk-01-02-p2`, `pk-01-06`, `pk-01-03-p1`, `pk-01-03-p2`, `pk-01-05-p1`, `pk-02-02-p1`, `pk-02-02-p2`, `pk-02-03`, `pk-02-04-p1`, `pk-02-04-p2`, `pk-03-02-p1`, `pk-03-02-p2`, `pk-03-03-p1`, `pk-03-03-p2`, `pk-03-03-p3` *(+`MINI_MATRIKS`)*, `pk-04-01-p1`, `pk-04-02`, `pk-04-03` | **24** |
| **`VK07`** | Grafik Kartesius, Kurva & Histogram PK (`GeoGraphCanvas(cartesian_parabola)` + `StepMathBoard`) | `V2A` + `VISUAL_FIRST` | `pk-01-05-p3` | `TODO` 🔴 | `pk-01-05-p2`, `pk-02-01-p1`, `pk-02-01-p2`, `pk-04-01-p2` *(histogram rujuk preset `VK14`)*, `pk-05-04-p1`, `pk-05-04-p2`, `pk-06-01-p1`, `pk-06-01-p2` | **9** |
| **`VK08`** | Geometri 2D Bidang, Sudut, Lingkaran & Trigonometri (`triangle_geo`/`circle_tangent`) | `V2A` + `VISUAL_FIRST` | `pk-05-02-p1` | `TODO` 🔴 | `pk-05-01-p1`, `pk-05-01-p2`, `pk-05-02-p2`, `pk-05-05`, `pk-06-02`, `pk-03-02-p3` | **7** |
| **`VK09`** | Geometri 3D Isometrik & Proyeksi 2D (`GeoGraphCanvas(solid_3d_2d)`) | `V2A` + `VISUAL_FIRST` | `pk-05-03-p3` | `TODO` 🔴 | `pk-05-03-p1`, `pk-05-03-p2` | **3** |
| **`VK10`** | Himpunan & Diagram Venn Numerik (`LogicArrowVenn` + `StepMathBoard`) | `V2A` + `VISUAL_FIRST` | `pk-03-01-p1` | `TODO` 🔴 | `pk-03-01-p2` | **2** |
| **`VK11`** | Simulasi Slot & Matriks Kendala Analitik (`LiveTraceTable(constraint_slots)`) | `V2B` | `pu-02-05-p1` | `TODO` 🔴 | `pu-02-05-p2` | **2** |
| **`VK12`** | Pemodelan Cerita Non-Visual (`DataFilterCard` → `StepMathBoard` 2-segmen/subpola) | `V3` *(Non-Visual)* | `pm-01-04-p1` | `TODO` 🔴 | `pm-01-01-p1`, `pm-01-01-p2`, `pm-01-02-p1`, `pm-01-02-p2`, `pm-01-04-p2`, `pm-02-01-p1`, `pm-02-01-p2`, `pm-02-03-p2`, `pm-02-04-p1`, `pm-02-04-p2`, `pm-03-04-p2`, `pm-04-01-p1`, `pm-04-02` *(+`MINI_MATRIKS`)*, `pm-04-03-p1`, `pm-04-03-p2` | **16** |
| **`VK13`** | Pemodelan Rasio, Skala & Fungsi Terapan (`V3` + `GeoGraphCanvas` 2D/grafik) | `V3` + `VISUAL_FIRST` | `pm-01-03-p1` | `TODO` 🔴 | `pm-01-03-p2`, `pm-02-02-p1`, `pm-02-02-p2`, `pm-02-03-p1` | **5** |
| **`VK14`** | Interpretasi Grafik, Chart & Data Statistik (`bar_line_chart`/`pie_chart` + `StepMathBoard`) | `V3` + `VISUAL_FIRST` | `pm-04-01-p2` | `TODO` 🔴 | `pm-02-03-p3`, `pu-03-05-p1`, `pu-03-05-p2` | **4** |
| **`VK15`** | Argumen Pendek 1 Paragraf PU Induktif (`XRaySnippetBox` + `LogicArrowVenn`, `Varo`) | `V4A` *(PU)* | `pu-01-04-p1` | `TODO` 🔴 | `pu-01-01`, `pu-01-02`, `pu-01-04-p2` | **4** |
| **`VK16`** | X-Ray Wacana Panjang & Paragraf Indonesia (`XRaySnippetBox` + `DistractorStrikeList`, `Sulafat`) | `V4A` *(LIP/PPU/PBM)* | `lbi-03-03` | `TODO` 🔴 | `ppu-04-01-p1`, `ppu-04-01-p2`, `ppu-04-03`, `pbm-04-03`, `pbm-04-04`, `lbi-01-01` *(+`MINI_MATRIKS`)*, `lbi-01-03`, `lbi-02-01`, `lbi-02-03`, `lbi-03-04`, `lbi-03-05` | **12** |
| **`VK17`** | X-Ray Wacana Bilingual EN Single & Forum Thread (`LBE_BILINGUAL`) | `V4A` + `BILINGUAL_EN` | `lbe-01-01` | `TODO` 🔴 | `lbe-01-02-p1`, `lbe-01-02-p2`, `lbe-01-03`, `lbe-02-01` *(+`MINI_MATRIKS`)*, `lbe-02-04-p2` | **6** |
| **`VK18`** | Perbandingan 2 Teks Paralel (*Paired Passages* / Antarteks) | `V4A` + `BILINGUAL_EN` | `lbe-03-04` | `TODO` 🔴 | `lbi-02-02` *(versi Bahasa Indonesia)* | **2** |
| **`VK19`** | Infografik & Teks Multimodal (`GeoGraphCanvas` + `XRaySnippetBox` sinkronisasi) | `V4A` + `VISUAL_FIRST` | `lbi-02-04` | `TODO` 🔴 | `lbe-03-01` *(versi `BILINGUAL_EN`)* | **2** |
| **`VK20`** | Garis Bilangan, Pertidaksamaan & Nilai Mutlak (`GeoGraphCanvas(number_line)` + `StepMathBoard`) | `V2A` + `VISUAL_FIRST` | `pk-01-04-p1` | `TODO` 🔴 | `pk-01-07` | **2** |
| **`VK21`** | Pemodelan Geometri Fisik 2D/3D Terapan (`V3` + `GeoGraphCanvas` fisik/elevasi/kontainer) | `V3` + `VISUAL_FIRST` | `pm-03-02-p1` | `TODO` 🔴 | `pm-03-01-p1`, `pm-03-01-p2`, `pm-03-02-p2`, `pm-03-03` | **5** |

> **Aturan Modifier Tambahan saat Kloning:** Jika episode kembar membawa modifier `MINI_MATRIKS` (`pu-01-03-p1`, `lbe-02-04-p1`, `pk-03-03-p3`, `pm-04-02`, `lbi-01-01`, `lbe-02-01`), sisipkan tepat 1 blok `RuleContrastDiff(mode: "mini_matrix")` (maks 5 baris) mengikuti contoh `pu-01-05`. Khusus `pk-04-01-p2`, gunakan preset `bar_line_chart`/`raw_svg` histogram dari `VK14` (`pm-04-01-p2`).

---

## B. 7 Episode Unik 1-of-1 (`unik_manual` — Audit Manual Mandiri)

| ID | Episode | Sub-Format & Modifier | Status | Alasan Audit Mandiri |
| :--- | :--- | :--- | :---: | :--- |
| **`VU01`** | `pu-02-04` | `V1A` + `VISUAL_FIRST` | `TODO` 🔴 | Satu-satunya `V1A` dengan `LogicArrowVenn` mode **Diagram Venn 2–3 himpunan verbal** (kuantor). |
| **`VU02`** | `pk-02-05` | `V2B` + `VISUAL_FIRST` | `TODO` 🔴 | Satu-satunya episode **Flowchart SVG** + `LiveTraceTable(trace_grid)`. |
| **`VU03`** | `ppu-04-04` | `V2B` | `TODO` 🔴 | Satu-satunya episode **Bahasa Panda** (`LiveTraceTable(morfem_align)` + `Sulafat`). |
| **`VU04`** | `pu-03-02` | `V2B` + `VISUAL_FIRST` | `TODO` 🔴 | Satu-satunya episode **Pola Gambar & Spasial Numerik** (matriks/bangun angka SVG). |
| **`VU05`** | `pu-01-05` | `V4B` + `VISUAL_FIRST` | `TODO` 🔴 | Satu-satunya episode **5 Skala Kepastian** (`RuleContrastDiff(mini_matrix)` 5 status pada 1 premis). |
| **`VU06`** | `lbi-03-01` | `V4A` | `TODO` 🔴 | Satu-satunya episode **Sastra Prosa & Puisi** (uji jeda baris bait puisi & kutipan watak di `XRaySnippetBox`). |
| **`VU07`** | `pm-03-04-p1` | `V3` + `MINI_MATRIKS` | `TODO` 🔴 | Satu-satunya episode `V3` hibrida yang memadukan **`LiveTraceTable(constraint_slots)`** (lini masa transit/zona waktu) + `RuleContrastDiff(mini_matrix)`. |

---

## C. Urutan Eksekusi Terkontrol dari Nol (Sinergi Text-First + Uji TTS Asli Dulu)

1. **Tahap 0 — Uji End-to-End 2 Sampel Emas Pertama dengan TTS Asli (Buktikan Pipeline 100% Klik):**
   - Tulis & uji hanya **2 sampel kontras** dulu yang teks webnya sudah siap (`pu-02-02-p2` verbal `VK01` + `pk-05-02-p1` atau `pk-01-05-p3` visual hitung `VK08`/`VK07`).
   - Wajib lewat **TTS asli** → `03b_pace_audio.py` (verifikasi jeda `[PAUSE_5S]`/`[PAUSE_7S]`) → `04_compile_scene_v4.py` → `05_render_mp4.py` (Light Aero Prism 720p Pixel-Lock) → **tonton di HP** sebelum lanjut menulis 26 sampel berikutnya.
2. **Tahap 1 — Gelombang A: 8 Patokan Tergemuk (Buka 85 Episode Kembar!):**
   - **`pk-01-02-p1`** (`VK06`, +22 ep), **`pm-01-04-p1`** (`VK12`, +15 ep), **`lbi-03-03`** (`VK16`, +12 ep), **`ppu-03-01`** (`VK02`, +9 ep), **`pbm-01-03`** (`VK04`, +8 ep), **`pk-01-05-p3`** (`VK07`, +8 ep), **`pk-05-02-p1`** (`VK08`, +6 ep), **`pbm-02-01`** (`VK05`, +5 ep).
   - *Milestone:* Selesai Tahap 0 + Gelombang A (**10 sampel**), format untuk **100+ episode (~70%)** sudah 100% terkunci!
3. **Tahap 2 — Gelombang B: 11 Patokan Sedang/Kecil + 7 Unik Baru (Tutup 100% Komponen & Preset):**
   - Patokan: `pu-02-02-p2` (`VK01`), `lbe-01-01` (`VK17`), `pm-01-03-p1` (`VK13`), `pm-03-02-p1` (`VK21`), `pm-04-01-p2` (`VK14`), `pu-01-04-p1` (`VK15`), `pk-05-03-p3` (`VK09`), `pk-01-04-p1` (`VK20`), `pu-02-05-p1` (`VK11`), `lbe-02-03` (`VK03`), `lbe-03-04` (`VK18`), `lbi-02-04` (`VK19`), `pk-03-01-p1` (`VK10`).
   - Unik: `pu-02-04` (`VU01`), `pk-02-05` (`VU02`), `ppu-04-04` (`VU03`), `pu-03-02` (`VU04`), `pu-01-05` (`VU05`), `lbi-03-01` (`VU06`), `pm-03-04-p1` (`VU07`).
4. **Tahap 3 — Produksi Massal 118 Episode `kloning_patokan` (Baru Dibuka Setelah 28 Sampel Dasar Lulus Review):**
   - Setiap episode `kloning_patokan` diproduksi dengan membaca `video/scripts/{patokan_video_rujukan}.v4.json` & meniru 100% susunan segmen, komponen Remotion, gaya `DirectOpener`, dan `QuickCheckBar`-nya (dengan substansi 100% mengikuti file teks sub-bab target).

# RANCANGAN VIDEO SKOLACE v4.1 — Fondasi Klasifikasi, Beban Kognitif & Spesifikasi Remotion

Dokumen ini merupakan **fondasi operasional final** untuk klasifikasi tipe materi, pembagian jumlah episode, anggaran kata per sub-pola, skema visual modular `remotion_web/`, dan uji canary video SkolAce. Seluruh spesifikasi wadah teknis tetap mengacu ke `docs/KONTEKS_VIDEO_FINAL.md` (MP4 `1280x720` 30 fps, H.264 `+faststart`, AAC 96 kbps, Cloudflare R2, 0 CTA lisan, EndCard `skolace.my.id` `2,0 detik`, Dual-Layer HTML di bawah `<video>`) dan kurikulum **99 sub-bab aktif** pada `docs/KONTEKS_FINAL.md`.

Peta deterministik 99 sub-bab → **141 episode** tersimpan lengkap di `video/master_produksi_v4.csv`.

---

## 1. Koreksi 3 Cacat Struktural v4.0 (Berbasis Sains Video Pembelajaran)

Berdasarkan *Cognitive Theory of Multimedia Learning* (Mayer), *Cognitive Load Theory* (Sweller), *Variation Theory*, dan studi retensi video edukasi (Guo dkk.), revisi v4.1 mengunci 3 perbaikan mendasar:

1. **Direct Opening Spesifik per Sub-Format (Bukan 1 Pola Umum)**
   - Dihapus permanen: hook gimmick AI (*"Pernahkah kamu bingung..."*, *"Mari kuasai..."*, definisi buku paket, atau cerita dibuat-buat).
   - Pembukaan `0:00–0:15` (**keras 30–45 kata**) wajib mengikuti **jenis kognitif sub-formatnya** — kasus salah intuisi (`V1A`), kalimat rusak langsung dibedah (`V1B`), jebakan syarat/tanda/sketsa (`V2A`), korpus/aturan main langsung (`V2B`), jebakan angka/satuan nyata (`V3`), *question-first* (`V4A`), atau 1 premis + 2 pernyataan beda status tipis (`V4B`).

2. **Anggaran Kata Objektif Berbasis Bobot Sub-Pola (Anti-Singkat & Anti-Muter)**
   - Penyampaian tumpul terjadi saat 5 pola berat dipress ke 5 menit (tiap pola hanya dapat ~45 detik → loncat alasan) atau saat 2 pola ringan ditarik jadi 6 menit (AI otomatis mengulang parafrasa).
   - Setiap episode wajib dihitung dari jumlah dan bobot **Sub-Pola Ajar** (`B1` Ringan vs `B2` Padat), sehingga tiap sub-pola punya ruang napas tepat: **1 mekanisme + 1 contoh *clean numbers*/kalimat + 1 jebakan batas**, tanpa mengulang aturan yang sama di pembuka, isi, dan penutup.

3. **Pembagian Jumlah Episode Berbasis Rumpun Model Mental (Hapus Larangan Kaku `total_parts = 3`)**
   - Melarang `total_parts = 3` secara membabi-buta merusak sub-bab raksasa PK/PM yang secara objektif memiliki **3 rumpun rumus/visual terpisah** (mis. `pk-01-05`, `pk-05-02`, `pk-05-03`).
   - Sebaliknya, memecah materi **katalog datar EYD/KBBI** menjadi 2–3 part (pola v3) juga boros karena daftar lengkapnya sudah tersedia di **Companion Table HTML bawah `<video>`**.
   - Aturan final v4.1: **ringkaskan katalog `V1B` ke 1 episode fokus**, tetapi **berikan 2 atau 3 part** untuk sub-bab mekanika padat agar **0 episode sesak (*overload*)** dan **0 episode melar (*bloat*)**.

---

## 2. Klasifikasi Final: 7 Sub-Format Video + 3 Composable Modifiers

Seluruh **99 sub-bab aktif (141 episode)** dipetakan ke **7 Sub-Format Inti** (berhenti di 7 agar navigasi kognitif siswa tetap konsisten dan komponen Remotion tidak membengkak) ditambah **3 Modifier** lintas format.

| Sub-Format | Cakupan Ep (Total 141) | Direct Opening Wajib (`0:00–0:15`, 30–45 kata) | Alur Mengajar & Struktur Babak | Komponen Remotion Inti |
| :--- | :---: | :--- | :--- | :--- |
| **V1A — Mekanika Logika & Sintaksis** | **20 ep** *(PU Deduktif & Kausalitas, PPU Makna/Frasa/SPOK/Kalimat, PBM Kalimat Efektif, `lbe-02-03`, `lbe-02-04-p1`)* | **Trap Intuisi:** Tampilkan 1 kalimat/premis jebakan → tunjuk salah kaprahnya dalam 1–2 kalimat dingin. | 1. Direct Opening (15 dtk) → 2. Model Mental / Arah Struktur (35 dtk) → 3. Bedah Sub-Pola: mekanisme kausal + pasangan minimal 1 titik ubah + batas gagal → 4. Rekap 1 Layar + Micro-Check (45 dtk). | `DirectOpener`, `LogicArrowVenn`, `RuleContrastDiff`, `ChapterHeader`, `QuickCheckBar` |
| **V1B — Filter Katalog Kaidah** | **15 ep** *(PBM Ejaan, Tanda Baca, Konjungsi; PPU Relasi Makna, Afiksasi, Reduplikasi)* | **Kalimat Rusak:** Tampilkan 1 kalimat pendek dengan 1–2 salah ejaan/kaidah → sorot langsung, nol definisi teori. | 1. Direct Opening (15 dtk) → 2. Uji Cepat 1 Layar (maks. 3 kriteria, 25 dtk) → 3. Bedah 3–4 Jebakan Tersering (*Salah → Benar* 1 titik ubah) + lempar daftar utuh ke Tabel Web → 4. Micro-Check (45 dtk). | `DirectOpener`, `RuleContrastDiff`, `ChapterHeader`, `QuickCheckBar` |
| **V2A — Algoritma Simbolik & Geometri Visual** | **45 ep** *(21 sub-bab PK non-Flowchart; PU Pola Bilangan, Aritmetika, Perbandingan)* | **Trap Syarat/Tanda/Sketsa:** Tunjukkan 1 kesalahan fatal (bagi 0, lupa $k^2$, lupa $a<0$, salah baca irisan 3D). | 1. Direct Opening (15 dtk) → 2. Sketsa/Syarat Domain Dulu (35 dtk) → 3. Bedah Sub-Pola: *Clean Numbers* Vertikal (1 baris = 1 langkah + alasan kausal 4–10 kata) + 1 kasus batas → 4. Micro-Check (50 dtk). | `DirectOpener`, `StepMathBoard`, `GeoGraphCanvas`, `ChapterHeader`, `QuickCheckBar` |
| **V2B — Simulasi Alur, Grid & Dekoding** | **5 ep** *(`pk-02-05` Flowchart, `pu-02-05` Analitik, `ppu-04-04` Bahasa Panda, `pu-03-02` Pola Gambar)* | **Langsung Aturan Main / Korpus:** Tampilkan 1 blok diagram/kendala/2 kalimat sandi + targetnya (0 intro teori). | 1. Direct Opening (15 dtk) → 2. Strategi Jangkar (kolom trace / syarat terketat / sejajar morfem, 25 dtk) → 3. Simulasi *Live-Trace* langkah per langkah + 1 putaran jebakan (*backtracking*/negasi) → 4. Micro-Check (50 dtk). | `DirectOpener`, `LiveTraceTable`, `GeoGraphCanvas`, `ChapterHeader`, `QuickCheckBar` |
| **V3 — Pemodelan Cerita & Penalaran Data** | **27 ep** *(Seluruh 15 sub-bab PM; `pu-03-05` Interpretasi Data)* | **Trap Dunia Nyata:** Tampilkan jebakan angka/satuan/grafik (diskon 50%+20% ≠ 70%, 3,2 bus → 4 bus, dua sumbu Y). | 1. Direct Opening (15 dtk) → 2. Peta Translasi Frasa→Model (30 dtk) → 3. Bedah Sub-Pola 4 Tahap: **Saring Data (coret *noise*) → Model → Hitung Vertikal → Cek Realita Satuan** → 4. Micro-Check (50 dtk). | `DirectOpener`, `DataFilterCard`, `ThreeStageModel`, `StepMathBoard`, `GeoGraphCanvas`, `QuickCheckBar` |
| **V4A — X-Ray Wacana & Autopsi Pengecoh** | **28 ep** *(Seluruh 11 LIP; 7 ep LBE wacana; PU Induktif; PPU/PBM Wacana)* | **Question-First:** Tampilkan 1 soal khas + 1 jebakan bacaan dulu (dilarang membaca paragraf dari awal). | 1. Direct Opening (15 dtk) → 2. Aturan Keputusan 1 Layar (maks. 3 kriteria, 30 dtk) → 3. Zoom X-Ray 1–2 Kalimat Bukti (≤25 kata layar) + Peta Relasi Mikro + Autopsi 2–3 Pengecoh → 4. Micro-Check (45 dtk). | `DirectOpener`, `XRaySnippetBox`, `DistractorStrikeList`, `ChapterHeader`, `QuickCheckBar` |
| **V4B — Matriks Batas Keputusan** | **1 ep** *(`pu-01-05` 5 Skala Kepastian)* | **Beda Tipis 1 Premis:** 1 premis pendek + 2 pernyataan mirip yang statusnya beda tipis (*Pasti Salah* vs *Tak Cukup*). | 1. Direct Opening (15 dtk) → 2. Matriks Batas 5 Baris Tegas (40 dtk) → 3. Stress-Test 4 Kasus Batas (verbal + tabel mini) pada premis sama → 4. Micro-Check (45 dtk). | `DirectOpener`, `RuleContrastDiff` *(mode Matrix)*, `XRaySnippetBox`, `GeoGraphCanvas`, `QuickCheckBar` |

### 3 Composable Modifiers (Berlaku Lintas Sub-Format)
1. **`VISUAL_FIRST`**: Wajib menampilkan sketsa/grafik/diagram 2D-3D/Venn/histogram/garis bilangan berlabel **sebelum** rumus atau narasi langkah (26 sub-bab: geometri, koordinat, fungsi grafik, Venn, histogram, data grafik, infografik, pola gambar). Teks audio **dilarang menyalin mentah** angka yang sudah tampak di gambar; audio hanya menjelaskan hubungan dan langkah berikutnya (*Redundancy Principle*).
2. **`BILINGUAL_EN`**: Khusus seluruh **8 sub-bab LBE (10 episode)**. Layar menampilkan kutipan 1–2 kalimat Bahasa Inggris autentik + *gloss* mikro 1–3 kata kunci bila perlu; audio tetap Bahasa Indonesia natural dengan pelafalan istilah Inggris bersih (`style_key: LBE_BILINGUAL`).
3. **`MINI_MATRIKS`**: Menyisipkan 1 kartu matriks batas ≤5 baris di dalam sub-format non-V4B untuk sub-bab hibrida (`pu-01-03` format 5 opsi A–B, `lbi-01-02` & `lbe-02-01` matriks Benar-Salah/TFNG, `lbe-02-04-p1` skala *modal verbs*, `pk-03-03-p3` & `pm-04-02` tabel kontingensi, `pm-03-04` tabel lini masa transit).

---

## 3. Rumus Anggaran Kata, Bobot Sub-Pola & Aturan Pecah Episode

Untuk memastikan penyampaian **tajam** (tidak terlalu singkat/gantung dan tidak berputar-putar), seluruh naskah episode dikendalikan dengan sistem anggaran kata deterministik (tempo bicara alami TTS: **~145–155 kata/menit**).

### A. Klasifikasi Bobot Sub-Pola Ajar
| Kelas Bobot | Definisi | Jatah Ideal per Sub-Pola | Isi Wajib per Sub-Pola |
| :---: | :--- | :---: | :--- |
| **`B1` (Ringan / Katalog)** | Kontras kaidah ejaan, tanda baca, konjungsi, pasangan kata baku, atau kategori makna tanpa derivasi bertingkat. | **110–150 kata** *(~45–60 dtk)* | 1 kriteria pembeda + 1 pasangan *Salah → Benar* (tepat 1 titik ubah) + 1 catatan pengecualian (jika ada). |
| **`B2` (Mekanika Padat)** | Logika formal/negasi, sintaksis, aljabar vertikal, geometri visual, simulasi trace, pemodelan cerita, atau X-Ray autopsi pengecoh. | **170–240 kata** *(~70–95 dtk)* | 1 mekanisme/syarat + 1 contoh *clean numbers*/kalimat bukti + alasan kausal langkah + 1 jebakan batas/pengecoh. |

### B. Formula Total Kata per Episode
* **Blok Tetap per Episode:** `Direct Opening` (30–45 kata) + `Jangkar Model Mental / Aturan 1 Layar` (45–85 kata) + `Rekap 1 Layar + Micro-Check` (95–130 kata) = **±180–260 kata (~1:15–1:45 menit)**.
* **Blok Inti (Bedah Sub-Pola):** `jumlah_subpola × jatah bobot (B1 atau B2)`.
* **2 Tier Durasi Adaptif:**
  * **`RINGKAS` (`480–720 kata` | `3:15–4:45 mnt`):** Untuk `V1B` katalog (3–4 `B1`) atau part mekanika fokus berisi 2 `B2`.
  * **`TUNTAS` (`640–1.040 kata` | `4:15–6:55 mnt`):** Untuk 3–4 `B2` dalam **1 rumpun model mental utuh** (batas keras atas: **1.050 kata / ~7:00 menit** agar retensi tidak anjlok).

### C. Guardrail Otomatis Anti-Sesak & Anti-Muter (Untuk Validator Naskah)
* **Flag `OVERLOAD` (Terlalu Singkat/Sesak):** Jika rata-rata blok inti `< 140 kata/sub-pola` (untuk `B2`) atau `< 95 kata/sub-pola` (untuk `B1`), atau >4 sub-pola `B2` dipaksa ke 1 video → **WAJIB PECAH PART**.
* **Flag `BLOAT` (Muter-Muter):** Jika rata-rata blok inti `> 280 kata/sub-pola` (untuk `B2`) atau `> 190 kata/sub-pola` (untuk `B1`), atau total episode `> 1.050 kata`, atau aturan yang sama diulang di >1 segmen → **WAJIB PANGKAS**.
* **Aturan `total_parts` (1, 2, atau 3):**
  1. **`1 Part` (63 sub-bab):** Seluruh sub-pola berada dalam 1 rumpun model mental (≤4 `B2` atau ≤4 `B1` katalog `V1B` + Tabel HTML).
  2. **`2 Parts` (30 sub-bab):** Terdapat **2 rumpun model mental berbeda** atau 5–6 sub-pola `B2` padat (masing-masing part memuat 2–3 `B2`, durasi 4:00–6:15 mnt).
  3. **`3 Parts` (Hanya 6 sub-bab raksasa):** Secara objektif memuat **3 rumpun rumus/visual terpisah** yang mustahil digabung tanpa merusak pemahaman:
     - `pk-01-05` (*p1* Vieta & Susun PK Baru | *p2* Diskriminan, Definit & Letak Akar | *p3* Grafik Parabola & Garis Singgung)
     - `pk-03-02` (*p1* Aturan Perkalian / Filling Slots | *p2* Permutasi Bersyarat, Unsur Sama & Siklis | *p3* Kombinasi Kuota & Geometri)
     - `pk-03-03` (*p1* Peluang Klasik Kombinasi & Frekuensi Harapan | *p2* Majemuk Saling Lepas/Bebas/Komplemen | *p3* Peluang Bersyarat & Tabel Kontingensi)
     - `pk-05-02` (*p1* Luas Arsiran Gabungan & Lingkaran | *p2* Perbandingan Luas Segitiga & Pythagoras | *p3* Kesebangunan, Kekongruenan & Skala $k^2$)
     - `pk-05-03` (*p1* Sisi Datar | *p2* Sisi Lengkung & Cairan | *p3* Bangun Sebangun/Bersarang $k^3$, Diagonal & Proyeksi 2D Jarak Titik-Garis)
     - `pm-02-03` (*p1* Gerak Berpapasan, Susul-Menyusul & Arus | *p2* Debit Tangki Bocor & Kerja Bersama | *p3* Grafik Laju $s\text{-}t$ & $v\text{-}t$)

---

## 4. Ringkasan Peta Produksi Final (99 Sub-Bab Aktif → 141 Episode)

Seluruh rincian per episode (ID, sub-format, modifier, jumlah & daftar sub-pola, rentang kata, voice, dan companion sheet) dikunci di **`video/master_produksi_v4.csv`**.

| Subtes | Sub-Bab Aktif | 1 Part | 2 Parts | 3 Parts | Total Episode | Voice / Style | Catatan Sinkronisasi `KONTEKS_FINAL.md` |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- | :--- |
| **PU** | 15 | 9 | 6 | 0 | **21** | `Varo / ID_STD` | `pu-02-02` dipecah 2 (Ekuivalensi vs Negasi Tricky); `pu-01-05` utuh 1 ep `V4B`. |
| **PPU** | 14 | 12 | 2 | 0 | **16** | `Sulafat / ID_STD` | Gabung `01-03+04` & `04-01+02`; K-T-S-P pindah ke `pbm-01-03`; `ppu-02-01` diringkas 2 part + HTML. |
| **PBM** | 14 | 13 | 1 | 0 | **15** | `Sulafat / ID_STD` | Katalog Ejaan/Tanda Baca/Konjungsi jadi 1 ep `V1B` + HTML; sisip K-T-S-P (`01-03`) & Singkatan/Elipsis (`02-01/02`). |
| **PK** | 22 | 6 | 11 | 5 | **43** | `Varo / ID_STD` | Sisip Logaritma (`01-02-p2`) & Data Berkelompok (`04-01-p2`); 5 bab raksasa tetap 3 part. |
| **LIP (LBI)** | 11 | 11 | 0 | 0 | **11** | `Sulafat / ID_STD` | Gabung `lbi-03-01+02` + puisi; 100% `V4A` fokus X-Ray bukti + autopsi pengecoh. |
| **LBE** | 8 | 6 | 2 | 0 | **10** | `Sulafat / LBE_BILINGUAL` | 4 penggabungan aktif; `02-03` & `02-04-p1` masuk `V1A` (bukan `V4A`); sisip Hedging/Inversion & Hybrid. |
| **PM** | 15 | 6 | 8 | 1 | **25** | `Varo / ID_STD` | Sisip Roda Berputar (`01-03-p2`) & Piecewise (`02-04-p1`); `01-01` dirapikan 2 part; `02-03` 3 part. |
| **TOTAL** | **99** | **63** | **30** | **6** | **141** | — | **0 drift kurikulum, 0 overload, 0 katalog dibacakan datar.** |

**Aturan Urutan Penulisan (*Text-First Rule*):** Naskah video suatu sub-bab hanya ditulis *setelah* file teks revisi `content/{subtes}/{kode}.json` minimal berstatus `revisi_gemini` / `cek_hp` / `final`, agar daftar sub-pola dan batasan cakupan 100% identik dengan halaman webnya.

---

## 5. Kontrak Teknis `remotion_web/` (Handoff Khusus Build Antigravity)

Antigravity hanya dipakai **1 kali** untuk membangun mesin render `d:\audio final\remotion_web/` yang deterministik dan bebas komponen kustom per episode.

### A. Spesifikasi Output & Desain
* **Canvas & Codec:** `1280×720` `30 fps`, H.264 `+faststart` (`CRF 25–26`), AAC `96 kbps` (`~-14 LUFS`), 1 poster `.webp` per episode.
* **Tema Tunggal Kontras Tinggi & Aman Buta Warna:** Latar gelap lembut `#0B1120` / kartu `#111827`, teks utama `#F8FAFC`, aksen informatif `#38BDF8` (biru fokus), peringatan/jebakan `#F59E0B` (amber), benar `#10B981` (hijau + wajib ikon `✓`), salah `#F43F5E` (merah + wajib ikon `✕` — jangan pernah bergantung pada warna saja).
* **Tipografi Aman Layar HP Portrait (~360px):** Font *sans-serif* (`Plus Jakarta Sans`) + *mono* (`JetBrains Mono`) + KaTeX. Judul ≥`44px`, isi/rumus ≥`30–34px`, maks. **20–25 kata aktif bersamaan**, ruang kosong ≥`30%`.
* **Ritme Visual:** Pergantian sorotan/langkah tiap `8–16 detik` (*step-by-step reveal*, nol layar mati lama), penanda `ChapterHeader` di sudut atas muncul otomatis tiap ganti sub-pola (`60–90 detik`), SFX mikro (6 file `.wav` eksisting di `assets_audio/`) + opsional `bgm_lofi.wav` di `-24 dB`.

### B. 10 Komponen Visual Modular + 2 Elemen Tetap (Menutup 100% 7 Sub-Format & 3 Modifiers)
Seluruh 141 episode dirender dari **tepat 12 blok React reusable** berikut — **0 custom React component per episode**:

| No | Nama Komponen | Dipakai Oleh | Fungsi & Prop Inti |
| :---: | :--- | :--- | :--- |
| 1 | `DirectOpener` | Semua (`V1A–V4B`) | 4 mode tampilan: `trap_statement`, `broken_sentence`, `question_first`, `rule_corpus`. Durasi 10–15 dtk. |
| 2 | `ChapterHeader` | Semua | Pill sudut atas (`Sub-Pola 1/3 • Kontraposisi`) + progress bar tipis bagian bawah. |
| 3 | `RuleContrastDiff` | `V1A`, `V1B`, `V4B`, `MINI_MATRIKS` | 3 mode: `wrong_vs_right` (sorot tepat 1 titik ubah), `before_after` (sintaksis/paraphrase), `mini_matrix` (tabel batas ≤5 baris). |
| 4 | `LogicArrowVenn` | `V1A`, `V4A` | Diagram panah kausal/implikasi ($P \to Q$), Venn 2–3 himpunan bertahap, atau peta relasi mikro (`Klaim → Bukti → Batas`). |
| 5 | `StepMathBoard` | `V2A`, `V3` | Papan KaTeX vertikal (`1 baris = 1 langkah`) + chip alasan kausal kanan (4–10 kata) + lencana kasus batas. |
| 6 | `GeoGraphCanvas` | `V2A`, `V2B`, `V3`, `V4A`, `VISUAL_FIRST` | Renderer SVG deterministik tervalidasi (2D geometri, 3D isometrik + proyeksi 2D, grafik fungsi/$s\text{-}t$, histogram, pie/bar, garis bilangan). |
| 7 | `LiveTraceTable` | `V2B`, `V3` (`pm-03-04`) | 3 mode: `trace_grid` (iterasi flowchart ≤5 kolom), `constraint_slots` (urutan/matriks analitik & lini masa transit), `morfem_align` (kamus + perataan Bahasa Panda). |
| 8 | `DataFilterCard` | `V3` | Kartu saring soal cerita: mencoret *noise* secara bertahap dan mengangkat 3–4 angka + satuan kunci. |
| 9 | `ThreeStageModel` | `V3` | Alur 3–4 kartu horizontal/vertikal aktif bertahap: `Data Kunci` → `Model` → `Hitung` → `Cek Realita Satuan`. |
| 10 | `XRaySnippetBox` | `V4A`, `V4B` | Menampilkan maks. 1–2 kalimat bukti besar (ID/EN + *gloss* mikro opsional) + sorotan kata kunci + sub-blok `DistractorStrikeList` (coret 2–3 pengecoh berlabel: *too broad / extreme / out of scope*). |
| 11 | `QuickCheckBar` | Semua | 1 Micro-Check ringan akhir episode + aba-aba visual & lisan pause + countdown bar **5 detik** (verbal) atau **7 detik** (hitung ringan) + reveal kunci 1 kalimat. |
| 12 | `EndCard` | Semua | Penutup statis bersih `skolace.my.id` tepat **2,0 detik**, **0 CTA lisan**. |

### C. Kontrak `scene.json` Anti-Bloat & Dual-Layer Kuis
* **Ukuran `scene.json`:** **±120–220 baris per episode** (pangkas dari 2.398 baris v3). Sinkronisasi cukup di **level blok/langkah** berdasarkan *timestamp* segmen audio TTS (`start_sec`, `end_sec`, `component`, `props`, `reveal_steps[]`), tanpa `anticipation_ms` per kata.
* **Kuis MP4 vs Dual-Layer HTML:** Di dalam MP4 hanya **1 Micro-Check ringan** (`QuickCheckBar`); soal formal `PQ_4OPT`, `DS_5OPT`, `PG_5`, dan `ISIAN_SINGKAT` yang butuh coretan 60–90 detik ditempatkan **100% di Dual-Layer HTML bawah `<video>`** bersama `Companion Table`.

---

## 6. Peta Sampel Dasar Video (26 Sampel: 19 Patokan Klaster + 7 Unik 1-of-1)

> **Pembaruan Fase Fokus:** Pengujian 7 Episode Canary awal diperluas menjadi **26 Sampel Dasar Video 100% Identik** agar setiap satu dari **115 episode sisanya (`kloning_patokan`)** memiliki tepat **1 file naskah & `scene.json` patokan** dengan kombinasi komponen Remotion, preset visual, dan `style_key` yang identik. Daftar lengkap 19 Klaster (`VK01`–`VK19`), 7 Unik (`VU01`–`VU07`), dan urutan Gelombang A/B dikunci di **`video/PETA_SAMPEL_VIDEO_IDENTIK.md`** serta kolom `klaster_video`, `peran_sampel_video`, `patokan_video_rujukan`, `sampel_video_prioritas` di **`video/master_produksi_v4.csv`**.

**Gate Fase Aktif:** Fokus pekerjaan video ke depan **HANYA pada 26 sampel dasar** (7 sudah `DRAFT_OK` + 19 baru; **13 sampel pertama** = 7 eksisting + 6 Gelombang A sudah mengunci 83% / 117 dari 141 episode). Seluruh 115 episode `kloning_patokan` baru diproduksi massal setelah sampel dasarnya lulus review HP 720p.

### 7 Sampel Canary Eksisting (Sudah `DRAFT_OK` + `MOCK_OK` — Membuka 40 Episode Kembar)

| No | Episode Canary | Klaster | Sub-Format & Modifier | Tier | Hal Spesifik yang Sudah Diuji |
| :---: | :--- | :---: | :--- | :---: | :--- |
| **1** | `pu-02-02-p2` *(Negasi Tricky)* | `VK01` *(+6 ep)* | `V1A` | `TUNTAS` | Logika verbal & panah implikasi (`LogicArrowVenn`, `Varo`). |
| **2** | `pbm-01-03` *(Kata Baku & K-T-S-P)* | `VK04` *(+8 ep)* | `V1B` | `TUNTAS` | Filter katalog kata/ejaan (`RuleContrastDiff(wrong_vs_right)` + `TABLE_KATA_BAKU`). |
| **3** | `pk-01-05-p3` *(Grafik Parabola)* | `VK07` *(+10 ep)* | `V2A` + `VISUAL_FIRST` | `TUNTAS` | `GeoGraphCanvas` (`cartesian_parabola`) + `StepMathBoard` vertikal KaTeX. |
| **4** | `pk-02-05` *(Flowchart)* | `VU02` *(Unik)* | `V2B` + `VISUAL_FIRST` | `TUNTAS` | `LiveTraceTable(trace_grid)` + `GeoGraphCanvas` tanpa intro teori. |
| **5** | `pm-01-03-p1` *(Larutan, Skala $k^2$, Bagi Hasil)* | `VK13` *(+9 ep)* | `V3` + `VISUAL_FIRST` | `TUNTAS` | `DataFilterCard` → `ThreeStageModel` → `GeoGraphCanvas` → cek satuan. |
| **6** | `lbe-01-01` *(Main Idea & Summary)* | `VK17` *(+5 ep)* | `V4A` + `BILINGUAL_EN` | `TUNTAS` | X-Ray 1–2 kalimat Inggris + `DistractorStrikeList` + audio `LBE_BILINGUAL`. |
| **7** | `pu-01-05` *(5 Skala Kepastian)* | `VU05` *(Unik)* | `V4B` + `VISUAL_FIRST` | `TUNTAS` | `RuleContrastDiff(mini_matrix)` 5 status pada 1 premis + tabel mini. |

### 19 Sampel Dasar Baru (Menutup 100% Celah Komponen & Membuka 75 Ep Kembar Sisanya)
- **Gelombang A (6 Patokan Tergemuk — membuka 64 ep kembar):** `pk-01-02-p1` (`VK06`, +22 ep `V2A` KaTeX non-visual), `pm-01-04` (`VK12`, +11 ep `V3` non-visual), `lbi-03-03` (`VK16`, +12 ep `V4A` Wacana ID), `ppu-03-01` (`VK02`, +9 ep `V1A` Sintaksis `Sulafat`), `pbm-02-01` (`VK05`, +5 ep `V1B` Tanda Baca/Konjungsi kalimat utuh), `pk-05-02-p1` (`VK08`, +5 ep `V2A` Geometri 2D).
- **Gelombang B (8 Patokan Kecil — membuka 11 ep kembar):** `pu-01-04-p1` (`VK15`), `pm-04-01-p2` (`VK14`), `pk-05-03-p3` (`VK09`), `pu-02-05-p1` (`VK11`), `lbe-02-03` (`VK03`), `lbe-03-04` (`VK18`), `lbi-02-04` (`VK19`), `pk-03-01-p1` (`VK10`).
- **5 Unik 1-of-1 Baru:** `pu-02-04` (`VU01`), `ppu-04-04` (`VU03`), `pu-03-02` (`VU04`), `lbi-03-01` (`VU06`), `pm-03-04` (`VU07`).

### Workflow 3 Fase Eksekusi (Fokus Sampel Dasar Dulu)
1. **Fase 1 — Build `remotion_web/` Modular & 7 Canary Awal:** *(SELESAI — 12 komponen aktif & 7 Canary `DRAFT_OK`/`MOCK_OK`)*.
2. **Fase 2 — Kunci & Review 26 Sampel Dasar Video (7 Eksisting + 19 Baru via `@Utbk-Mcp` + Render Lokal):**
   - Patuhi *Text-First Rule* (selaras dengan 28 sampel dasar materi teks di `docs/PETA_SAMPEL_IDENTIK.md`), tulis `video/scripts/{id}.v4.json` mengacu `video/PROMPT_VIDEO.md`, validasi lewat `scripts/validate_video.py`, render MP4 720p lokal, dan review langsung di HP.
3. **Fase 3 — Produksi Massal 115 Episode `kloning_patokan`:**
   - Dibuka setelah sampel dasar lulus 8 Gerbang Go/No-Go; setiap episode kloning meniru 100% struktur `video/scripts/{patokan_video_rujukan}.v4.json`.

### 8 Gerbang Lulus Go/No-Go (Sebelum Skala 141 Episode)
1. **Opening Tepat Sub-Format:** Pembukaan ≤15 detik (30–45 kata), 0 frasa gimmick/definisi buku paket.
2. **Kepadatan Terukur (`0 OVERLOAD / 0 BLOAT`):** Setiap sub-pola memenuhi rentang kata `B1` (110–150) atau `B2` (170–240); total durasi ≤7:00 menit.
3. **Anti-Redundansi Layar:** Maks. 25 kata tampil bersamaan; teks layar ≠ salinan mentah audio.
4. **Keterbacaan HP 360px:** Font, KaTeX, SVG, dan X-Ray terbaca jelas tanpa *pinch-zoom*; kontras aman buta warna (`✓`/`✕`).
5. **Akurasi 100%:** 0 salah hitung/logika/EYD V/KBBI VI, 0 bocor sub-bab sebelah, sinkron 100% dengan `content/{subtes}/{kode}.json`.
6. **Zero Custom Code per Episode:** Seluruh 7 Canary ter-render otomatis dari 1 template `remotion_web/` + `scene.json` ≤220 baris.
7. **Audio & Outro Bersih:** 0 CTA lisan, audio ~-14 LUFS, aba-aba pause micro-check sinkron 5–7 dtk, EndCard `skolace.my.id` tepat `2,0 detik`.
8. **Efisiensi R2:** Ukuran file rata-rata `≤15–22 MB` per episode (`+faststart`, lancar di jaringan HP).

# RANCANGAN VIDEO SKOLACE v4.1 — Arsitektur Isi, Klasifikasi 7 Sub-Format & Kontrak Remotion

Dokumen ini menjadi **fondasi final** untuk klasifikasi materi, anggaran kepadatan (*beat sheet*), pembagian episode 99 sub-bab aktif, dan kontrak komponen `remotion_web/` video SkolAce. Spesifikasi wadah teknis tetap mengacu ke `docs/KONTEKS_VIDEO_FINAL.md` (MP4 `1280×720` `30 fps`, H.264 `+faststart`, AAC `96 kbps`, Cloudflare R2, 0 CTA lisan, EndCard `skolace.my.id` `2,0 detik`, Dual-Layer HTML di bawah `<video>`).

> **Ringkasan Eksekutif Revisi v4.0 → v4.1:**
> 1. **Klasifikasi Dipertajam (4 → 7 Sub-Format + 3 Modifier):** Memisahkan topik yang cara kerja otaknya berlawanan (Logika vs Katalog EYD; Aljabar vs Simulasi/Dekoding; Bacaan X-Ray vs Matriks Batas Keputusan) agar *opening*, alur babak, dan komponen visualnya selalu presisi.
> 2. **Ketajaman Terukur (Rumus Anggaran Kata per Sub-Pola):** Mengunci kuota kata objektif per sub-pola sehingga naskah tidak pernah terpotong menggantung (*under-explained*) ataupun berputar-putar (*fluff*).
> 3. **Pembagian Episode Berbasis Beban Kognitif (99 Sub-bab → 142 Episode):** Mencabut larangan kaku `total_parts = 3`; mengizinkan pecah-3 khusus untuk **5 sub-bab raksasa PK** ber-3 rumpun mekanika berbeda, sekaligus memangkas pemborosan episode pada katalog hafalan `V1B`.

---

## 1. Landasan Prinsip Instruksional (Anti-Cacat Fatal)

1. **Zero-Gimmick Direct Opening (`0:00–0:15` | 30–45 kata):**
   - Siswa di `skolace.my.id` sudah memiliki niat belajar. Dilarang membuka video dengan definisi buku paket, cerita dibuat-buat, pertanyaan retoris klise (*"Pernahkah kamu bingung..."*), atau seruan semangat palsu (*"Mari kuasai sekarang!"*).
   - Setiap Sub-Format memiliki **pola pembuka spesifik** (bagian 2) yang langsung menampilkan masalah/jebakan/pertanyaan nyata dalam 15 detik pertama.

2. **Filter *Video-Worthiness* (Video vs Dual-Layer HTML):**
   - **Tuntas di Video (*High Element Interactivity*):** Logika formal, sintaksis, langkah aljabar/geometri, simulasi alur, pemodelan cerita, dan autopsi pengecoh bacaan wajib dibahas **tuntas beserta alasan kausalnya** (bukan sekadar baca kunci).
   - **Serahkan ke Tabel Web (*Flat Reference Catalogs*):** Daftar hafalan datar (40+ kata baku, 18+ makna imbuhan, 13 aturan mekanis tanda baca, daftar rumus datar) **dilarang dibacakan satu per satu di video**. Video cukup membedah 3–4 jebakan tersering lalu menunjuk **Companion Table** di bawah `<video>`.

3. **Rumus Anggaran Kepadatan (*Beat-Sheet Formula* — Anti Singkat & Anti Muter):**
   Dengan tempo audio TTS alami **145–155 kata/menit** (Varo & Sulafat), setiap episode wajib memenuhi rumus deterministik:
   - **Kerangka Tetap Non-Inti (~180–255 kata | `1:15–1:40` mnt):**
     - *Direct Opening* (`0:00–0:15`): `30–45 kata`.
     - *Peta Mekanika / Model Mental / Aturan Keputusan* (`0:15–0:50`): `60–90 kata` *(khusus `V1B` cukup `20–40 kata`, langsung masuk kontras)*.
     - *Rekap 1 Layar + Micro-Check* (`45 dtk` akhir): `90–120 kata` + jeda fisik `5 dtk` (verbal) atau `7 dtk` (hitung ringan).
   - **Kuota Wajib per Sub-Pola Inti:**
     - **`V1B` (Katalog Kaidah):** `100–145 kata` (~40–55 dtk) per jebakan *(1 kalimat salah → 1 titik ubah → 1 alasan singkat)*.
     - **`V1A`, `V4A`, `V4B` (Logika, Sintaksis, Wacana, Matriks):** `160–230 kata` (~65–90 dtk) per sub-pola *(aturan/kriteria + 1 contoh/kutipan X-Ray + 1 kontras/autopsi pengecoh)*.
     - **`V2A`, `V2B`, `V3` (Aljabar, Geometri, Simulasi, Cerita/Data):** `180–260 kata` (~75–105 dtk) per sub-pola *(sketsa/saring data + langkah vertikal + alasan kausal 4–10 kata + 1 kasus batas)*.
   - **Batas Linter Keras (Auto-FAIL bila dilanggar):**
     - `OVERLOAD` *(terlalu singkat/sesak)*: `< 140 kata/sub-pola` (non-`V1B`), `< 90 kata/sub-pola` (`V1B`), atau memaksa `> 4 sub-pola berat` dalam 1 video.
     - `UNDERLOAD` *(muter-muter/padding)*: `> 290 kata/sub-pola` (`V2A/V2B/V3`), `> 260 kata/sub-pola` (`V1A/V4A/V4B`), atau `> 170 kata/sub-pola` (`V1B`).

4. **Aturan Pemecahan Episode Berbasis Beban Kognitif (*Segmenting Principle*):**
   - **1 Episode `RINGKAS` (`3:00–4:30` mnt | `450–680 kata`):** Untuk materi katalog `V1B` (3–4 jebakan inti) atau topik pendek 2–3 sub-pola ringan.
   - **1 Episode `TUNTAS` (`5:00–7:30` mnt | `720–1.080 kata`):** Untuk sub-bab ber-**1 rumpun model mental** dengan 3–4 sub-pola padat. Wajib ganti *chapter pill* tiap 60–90 detik agar tidak terasa datar.
   - **Pecah 2 Bagian (`p1` & `p2`, masing-masing `4:30–6:45` mnt | `650–980 kata`):** Untuk sub-bab ber-**2 rumpun model mental berbeda** atau 5–6 sub-pola berat (total **33 sub-bab**).
   - **Pecah 3 Bagian (`p1`, `p2`, `p3`, masing-masing `4:00–6:00` mnt | `600–880 kata`):** Diizinkan khusus untuk **5 sub-bab raksasa PK** yang secara objektif memiliki **3 rumpun mekanika/visual besar terpisah** (`pk-01-05`, `pk-03-02`, `pk-03-03`, `pk-05-02`, `pk-05-03`).

5. **Sinkronisasi Kurikulum & *Text-First Rule*:**
   - 100% sinkron ke **99 sub-bab aktif** di `docs/KONTEKS_FINAL.md` (106 sub-bab − 7 pasang penggabungan + 6 tambalan terarah).
   - Naskah video suatu sub-bab hanya ditulis **setelah** file teks `content/{subtes}/{kode}.json` minimal berstatus `cek_hp` / `final`, agar cakupan sub-pola 100% identik dan bebas kerja dua kali.

---

## 2. Klasifikasi Final: 7 Sub-Format Video + 3 Modifier

Alih-alih menambah format tanpa batas, arsitektur dikunci pada **tepat 7 Sub-Format** (tata letak alur mengajar) ditambah **3 *Composable Modifiers*** yang dapat dipasang pada sub-format mana pun:
- **`+VISUAL_FIRST`**: Diagram/grafik/sketsa berlabel **wajib tampil lebih dulu** sebelum baris hitung/penjelasan pertama (geometri 2D/3D, Venn, grafik fungsi/data, flowchart).
- **`+BILINGUAL`**: Layar menampilkan 1–2 kalimat Inggris autentik + *chip* arti mikro 1–3 kata kunci bila perlu; audio berbahasa Indonesia natural dengan pelafalan istilah Inggris bersih (`style_key: LBE_BILINGUAL`).
- **`+TABEL_WEB`**: Wajib menampilkan 1 kartu penunjuk singkat (*"Daftar lengkap tersedia di Tabel bawah video"*) pada akhir segmen isi tanpa membacakan katalog panjang.

| Sub-Format | Jumlah (Sub-bab / Ep) | Karakter Kognitif | Pola Opening Wajib (`0:00–0:15`) | Struktur Alur Babak | Komponen Remotion Inti |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **V1A — Mekanika Logika & Sintaksis** | 18 / 23 | Aturan berarah/struktural (*high element interactivity*) | **A1 — Kasus Salah Intuisi:** 1 kalimat jebakan → tunjuk salah kaprah intuisinya. | 1. Direct Trap (15 dtk) → 2. Peta Arah/Struktur 1 Layar (35 dtk) → 3. Bedah 2–4 Sub-Pola: aturan + *Pasangan Minimal* (1 titik ubah) + *batas gagal* → 4. Rekap + Micro-Check (5 dtk). | `DirectOpener`, `ChapterPill`, `LogicArrowVenn`, `RuleContrastDiff`, `QuickCheckBar` |
| **V1B — Filter Katalog Kaidah** | 12 / 13 | Daftar kaidah datar EYD V/KBBI VI/morfologi | **A2 — Bedah 1 Kalimat Rusak:** Sorot 1–2 kesalahan fatal di kalimat pendek, 0 definisi teori. | 1. Kalimat Rusak (15 dtk) → 2. Langsung Bedah 3–4 Jebakan Pembeda Tersering (*Salah ✕ → Benar ✓*, 1 titik ubah) → 3. Jembatan ke Tabel Web + Micro-Check (5 dtk). | `DirectOpener`, `ChapterPill`, `RuleContrastDiff`, `QuickCheckBar` |
| **V2A — Langkah Visual, Aljabar & Geometri** | 25 / 46 | Pemecahan masalah prosedural & spasial | **A3 — Jebakan Syarat/Tanda:** Tampilkan 1 langkah salah fatal (bagi nol, lupa syarat $a>0$, salah tinggi) → bongkar alasannya. | 1. Trap Syarat (15 dtk) → 2. Sketsa/Peta Rumus Inti (`+VISUAL_FIRST` dulu) (35 dtk) → 3. Bedah 2–4 Sub-Pola Vertikal (*1 baris = 1 langkah* + alasan kausal 4–10 kata + 1 kasus batas) → 4. Micro-Check (7 dtk). | `DirectOpener`, `ChapterPill`, `GeoGraphCanvas`, `StepMathBoard`, `QuickCheckBar` |
| **V2B — Simulasi Alur & Dekoding Sandi** | 3 / 4 | Penelusuran iterasi, syarat posisi, dekoding korpus | **B1 — Aturan/Korpus Langsung:** Tampilkan diagram alir / syarat / korpus + target output, 0 intro teori. | 1. Aturan/Korpus (15 dtk) → 2. Eksekusi Bertahap sel-per-sel / penjajaran morfem (`LiveTraceTable`) → 3. 1 Putaran Jebakan (*looping / backtracking / negasi terbalik*) → 4. Micro-Check (7 dtk). | `DirectOpener`, `ChapterPill`, `GeoGraphCanvas`, `LiveTraceTable`, `QuickCheckBar` |
| **V3 — Pemodelan Cerita & Data** | 17 / 27 | Transfer dunia nyata (*Formulate → Employ → Interpret*) | **A4 — Jebakan Realita/Satuan:** Tampilkan jebakan angka nyata (skala luas $k^2$, hasil `3,2 bus`, sumbu Y ganda). | 1. Real-World Trap (15 dtk) → 2. Saring 3–4 Data Kunci (`DataFilterCard`, coret *noise*) → 3. Alur 3 Tahap (`ThreeStageModel`: Data → Model → Hitung Vertikal & Cek Realita Satuan) untuk 2–3 sub-pola → 4. Micro-Check (7 dtk). | `DirectOpener`, `ChapterPill`, `DataFilterCard`, `ThreeStageModel`, `GeoGraphCanvas`, `StepMathBoard`, `QuickCheckBar` |
| **V4A — X-Ray Bacaan & Autopsi Pengecoh** | 23 / 28 | Pemahaman wacana & eliminasi opsi | **B2 — Question-First:** Tampilkan 1 pertanyaan UTBK + kriteria penentunya duluan (jangan baca teks dari awal). | 1. Question-First (15 dtk) → 2. Aturan Keputusan 1 Layar + Peta Relasi Mikro (30 dtk) → 3. Zoom X-Ray 1–2 Kalimat Bukti (≤25 kata) + Autopsi 2–3 Pengecoh (`DistractorStrikeList`) → 4. Micro-Check (5 dtk). | `DirectOpener`, `ChapterPill`, `XRaySnippetBox`, `DistractorStrikeList`, `QuickCheckBar` |
| **V4B — Matriks Batas Keputusan** | 1 / 1 | Klasifikasi batas status pada 1 premis sama | **A5 — 1 Premis, 2 Pernyataan Mirip:** Tunjukkan kenapa 2 kalimat yang terasa sama-sama salah punya status berbeda. | 1. 1 Premis 2 Jebakan (15 dtk) → 2. Matriks Batas Keputusan 1 Layar (`DecisionMatrixBoard`) → 3. Uji 4–5 Kasus Batas berdampingan pada premis/grafik sama → 4. Micro-Check (5 dtk). | `DirectOpener`, `ChapterPill`, `DecisionMatrixBoard`, `GeoGraphCanvas`, `QuickCheckBar` |

*(Catatan Ekstensi: Jika kelak ditambahkan episode khusus format PK `DS / P vs Q / 1-2-3-4`, episode tersebut langsung masuk ke **V4B** memakai `DecisionMatrixBoard` tanpa perlu membuat format baru.)*

---

## 3. Kontrak Teknis `remotion_web/` (Untuk Eksekusi Antigravity)

Seluruh **142 episode** dirender 100% dari **1 proyek `remotion_web/` modular** (`1280×720`, `30 fps`, 1 tema netral kontras tinggi) tanpa kode React kustom per episode.

### A. Daftar Tertutup 13 Komponen Modular
1. `DirectOpener` — menerima `variant` (`A1`–`A5`, `B1`–`B2`), teks stimulus ≤22 kata, dan teks koreksi/target ≤18 kata.
2. `ChapterPill` — bilah progres bab aktif di sudut atas (berganti setiap 60–90 detik) + lencana opsional `BILINGUAL` / `TABEL WEB`.
3. `RuleContrastDiff` — komparasi *Salah* vs *Benar* dengan sorotan maksimal 1–2 kata kunci berubah.
4. `LogicArrowVenn` — kanvas SVG terparameter untuk panah implikasi/kausalitas ($P \to Q$, kontraposisi, rantai) dan diagram Venn 2–3 himpunan berarsir bertahap.
5. `StepMathBoard` — papan KaTeX vertikal (`1 baris = 1 langkah` + tag alasan kausal 4–10 kata di sisi kanan, muncul bertahap per segmen, sorotan kasus batas).
6. `GeoGraphCanvas` — wadah SVG/grafik presisi tinggi (mendukung garis putus-putus rusuk 3D tersembunyi, label angka menempel langsung pada sisi/titik, titik batas `○`/`●`, grafik batang/garis/lingkaran/parabola).
7. `LiveTraceTable` — tabel simulasi/iterasi/slot syarat/penjajaran morfem maksimal 4–5 kolom dengan sorotan sel aktif bertahap.
8. `DataFilterCard` — kartu ringkasan cerita/tabel dengan animasi coret pada *noise* dan ekstraksi 3–4 data angka kunci.
9. `ThreeStageModel` — 3 kotak berurutan (`1. Data Kunci` → `2. Model` → `3. Hitung & Cek Satuan`) dengan fokus aktif 1 kotak per ketukan.
10. `XRaySnippetBox` — tampilan zoom 1–2 kalimat bukti (maks. 25 kata aktif, font ≥30px), maksimal 1 warna sorotan bukti + garis bawah kata transisi + *chip* arti mikro opsional (`+BILINGUAL`).
11. `DistractorStrikeList` — daftar 2–4 opsi ringkas dengan animasi coret dan tag jebakan (`Too Broad`, `Extreme`, `Out of Scope`, `Distorsi`, `Terbalik`).
12. `DecisionMatrixBoard` — 1 kotak premis tetap di atas + 4–5 baris uji batas keputusan bertanda status tegas.
13. `QuickCheckBar` & `EndCard` — 1 soal micro-check ringan (opsi biner/singkat) + bar hitung mundur visual (`5,0 dtk` verbal / `7,0 dtk` hitung ringan) + `EndCard` `skolace.my.id` tepat `2,0 detik` (0 CTA lisan).

### B. Standar Ergonomi HP 720p, Aksesibilitas & Anti-Bloat `scene.json`
- **Tipografi Aman HP (Portrait ~360px):** Judul `≥44px`, teks isi/rumus KaTeX `≥30–34px`, maksimal **20–25 kata aktif bersamaan** di layar, ruang kosong minimal `30%`.
- ***Redundant Coding* (Aman Buta Warna Merah-Hijau):** Dilarang membedakan benar/salah hanya lewat warna! Status **Benar** wajib memakai `✓` + garis bawah penuh/lencana teks `BENAR`; status **Salah/Jebakan** wajib memakai `✕` + garis putus-putus/coretan/lencana teks `SALAH`.
- **Sinkronisasi Level Blok (`scene.json` ≤220 baris/episode):** Transisi slide/langkah dipicu oleh *timestamp* segmen audio TTS (`start_sec`, `end_sec`), **bukan** `anticipation_ms` per kata seperti v3 (yang membengkak hingga 2.400 baris).
- **Kuis MP4 vs Dual-Layer HTML:** Di dalam MP4 hanya 1 *Micro-Check* ringan + aba-aba lisan wajib *"Pause dulu kalau butuh waktu"*. Soal formal `PQ_4OPT`, `DS_5OPT`, `PERNYATAAN_1234`, `ISIAN_SINGKAT`, dan `PG_5` 100% berada di Dual-Layer HTML bawah `<video>`.

---

## 4. Matriks Lengkap 99 Sub-Bab Aktif → 142 Episode

**Rekap Global:** 99 Sub-bab Aktif (`docs/KONTEKS_FINAL.md`) = **61 Tunggal + 33 Pecah-2 + 5 Pecah-3 = 142 Episode**.
- **Voice & Style:** `Varo / ID_STD` (PU, PK, PM) · `Sulafat / ID_STD` (PPU, PBM, LIP) · `Sulafat / LBE_BILINGUAL` (LBE).

### A. Penalaran Umum (PU) — 15 Sub-bab → 21 Episode
| Kode | Judul Sub-bab | Format & Modifier | Parts | Tier | Rincian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `pu-01-01` | Generalisasi | `V4A` | 1 | TUNTAS | 4 sub-pola: Sampel→populasi, tren kualitatif, *hasty generalization*, batas kuantor sebagian vs semua |
| `pu-01-02` | Analogi | `V4A` | 1 | TUNTAS | 4 sub-pola: Mekanisme fungsional, proporsi sebab-akibat, *false analogy*, prediksi solusi |
| `pu-01-03` | Hubungan Kausalitas | `V1A` | 2 | TUNTAS | `p1` (3): Format 5 opsi, berantai, terbalik · `p2` (3): Korelasi vs kausalitas, *common cause*, sebab utama vs tambahan |
| `pu-01-04` | Evaluasi Argumen | `V4A` | 2 | TUNTAS | `p1` (3): *Strengthen*, *weaken*, asumsi implisit · `p2` (3): Relevansi fakta-opini, resolusi paradoks, kualitas bukti A/B |
| `pu-01-05` | 5 Skala Kepastian | `V4B` | 1 | TUNTAS | 4 sub-pola (1 matriks utuh): Pasti B/S, Mungkin B/S, Tak Relevan, berbasis tabel/grafik |
| `pu-02-01` | Logika Proposisi | `V1A` | 1 | TUNTAS | 4 sub-pola: Nilai majemuk, syarat cukup vs perlu, disjungsi & biimplikasi, syarat majemuk verbal |
| `pu-02-02` | Ekuivalensi & Negasi | `V1A` | 2 | TUNTAS | `p1` (3): Kontraposisi, implikasi→disjungsi, jebakan invers/konvers · `p2` (3): Negasi implikasi, De Morgan dan/atau, negasi kuantor/batas |
| `pu-02-03` | Penarikan Kesimpulan | `V1A` | 2 | TUNTAS | `p1` (3): Ponens & Tollens, silogisme 3 premis, silogisme disjungtif · `p2` (3): *Affirming consequent*, *denying antecedent*, implikasi+kuantor |
| `pu-02-04` | Kuantor & Diagram Venn | `V1A +VISUAL_FIRST` | 1 | TUNTAS | 4 sub-pola: Semua+sebagian, eksklusi himpunan, 3 himpunan tanpa "semua", kuantor numerik |
| `pu-02-05` | Penalaran Analitik | `V2B` | 2 | TUNTAS | `p1` (2): Urutan linear, penjadwalan jeda/blokir · `p2` (3): Syarat inklusi-eksklusi, matriks atribut, pengayaan melingkar |
| `pu-03-01` | Pola Bilangan & Deret | `V2A` | 1 | TUNTAS | 4 sub-pola: Bertingkat, larik ganda, campuran/Fibonacci, pecahan/kontekstual |
| `pu-03-02` | Pola Gambar & Spasial | `V2A +VISUAL_FIRST` | 1 | TUNTAS | 4 sub-pola: Bangun tunggal, matriks 3×3/4×4, kode simbol, spasial arsiran |
| `pu-03-03` | Operasi Hitung & Aritmetika | `V2A` | 1 | TUNTAS | 4 sub-pola: Estimasi pecahan/persen, banding pecahan besar, $a^2-b^2$ & prioritas, persen bertingkat |
| `pu-03-04` | Perbandingan Senilai/Berbalik | `V2A` | 1 | TUNTAS | 4 sub-pola: Senilai multi-tahap, berbalik nilai & interupsi, gabungan 3 variabel, laju kerja bersama |
| `pu-03-05` | Interpretasi Data | `V3 +VISUAL_FIRST` | 2 | TUNTAS | `p1` (3): Pertumbuhan grafik, *pie chart*, jebakan dua sumbu Y · `p2` (3): Tabel silang, ekstrapolasi linear, keputusan berlapis |

### B. Pengetahuan & Pemahaman Umum (PPU) — 14 Sub-bab → 15 Episode
| Kode | Judul Sub-bab | Format & Modifier | Parts | Tier | Rincian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `ppu-01-01` | Makna Leksikal–Kontekstual | `V1A` | 1 | TUNTAS | 4 sub-pola: Makna konteks serapan, pergeseran imbuhan, denotatif vs konotatif, idiom/kolokasi |
| `ppu-01-02` | Sinonim, Antonim, Polisemi | `V1A` | 1 | TUNTAS | 4 sub-pola: Sinonim/antonim nuansa, polisemi uji kalimat, homonim/homofon/homograf, medan makna |
| `ppu-01-03` | Relasi Umum–Khusus & Pergeseran *(+01-04)* | `V1A +TABEL_WEB` | 1 | TUNTAS | 4 sub-pola: Hipernim-hiponim & pemborosan, meluas/menyempit, nilai rasa halus-kasar, kias/kesetaraan |
| `ppu-02-01` | Afiksasi & Maknanya | `V1B +TABEL_WEB` | 1 | RINGKAS | 4 jebakan inti: Kesamaan makna `peN-an`/`ke-an`, `-kan` vs `-i`, perubahan kelas kata, serapan *(K-T-S-P di `pbm-01-03`; tabel 18+ imbuhan di Web)* |
| `ppu-02-02` | Kata Ulang & Majemuk | `V1B +TABEL_WEB` | 1 | RINGKAS | 4 jebakan: Makna resiprokal/jamak/intensitas, pola bentuk, majemuk idiomatis vs lugas, mubazir jamak |
| `ppu-02-03` | Pola Frasa DM/MD | `V1A` | 1 | TUNTAS | 4 sub-pola: Inti-penjelas DM/MD, relasi makna frasa, batas pemenggalan, frasa ambigu |
| `ppu-02-04` | Kelompok Kata Sebidang | `V1A` | 1 | RINGKAS | 3 sub-pola: Analogi frasa, kata menyimpang, kesejajaran bentuk & frasa pragmatis |
| `ppu-03-01` | Pola Dasar S-P-O-K-Pel | `V1A` | 1 | TUNTAS | 4 sub-pola: Uji O vs Pelengkap, inversi P-S, anak kalimat pengganti fungsi, reduksi kalimat panjang |
| `ppu-03-02` | Kalimat Inti & Transformasi | `V1A` | 1 | TUNTAS | 3 sub-pola: Ekstraksi S-P inti, perluasan & aposisi, gabung-pecah kalimat |
| `ppu-03-03` | Kelogisan Kalimat | `V1A` | 1 | TUNTAS | 4 sub-pola: Subjek tak logis, relasi klausa, maksud tersirat, perbaikan kalimat rancu |
| `ppu-03-04` | Kalimat Pasif & Aktif | `V1A` | 1 | TUNTAS | 3 sub-pola: Pasif `di-` vs pasif persona, makna pasif `ter-`/`ke-an`, konsistensi pelaku |
| `ppu-04-01` | Ide Pokok & Kepaduan *(+04-02)* | `V4A` | 2 | RINGKAS/TUNTAS | `p1` (3): Deduktif/induktif/campuran, kalimat utama vs penjelas, topik 2 paragraf & prediksi · `p2` (4): Kalimat sumbang, rujukan pronomina, urut acak & pecah paragraf |
| `ppu-04-03` | Sikap, Nada & Tujuan | `V4A` | 1 | RINGKAS | 3 sub-pola: Keberpihakan penulis, tujuan komunikatif, diksi evaluatif & audiens |
| `ppu-04-04` | Bahasa Panda | `V2B` | 1 | TUNTAS | 4 sub-pola: Urutan sintaksis, afiks/kala/negasi, translasi balik, kalimat majemuk buatan |

### C. Pemahaman Bacaan & Menulis (PBM) — 14 Sub-bab → 16 Episode
| Kode | Judul Sub-bab | Format & Modifier | Parts | Tier | Rincian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `pbm-01-01` | Huruf Kapital & Miring | `V1B +TABEL_WEB` | 1 | RINGKAS | 4 jebakan: Geografi diri vs jenis, gelar/jabatan, bangsa/bahasa, miring istilah vs lembaga & judul |
| `pbm-01-02` | Kata Depan, Partikel, Gabungan | `V1B +TABEL_WEB` | 1 | RINGKAS | 4 jebakan: `di/ke` pisah vs rangkai, 12 `pun` baku vs "juga", gabungan imbuhan, bentuk terikat+kapital |
| `pbm-01-03` | Kata Baku, Serapan & **K-T-S-P** | `V1B +TABEL_WEB` | 1 | RINGKAS | 4 jebakan: Peluluhan K-T-S-P + kluster konsonan, jebakan fonologis, penyerapan akhiran EYD V, serapan sains *(tabel 74+ kata di Web)* |
| `pbm-01-04` | Angka & Bilangan | `V1B +TABEL_WEB` | 1 | RINGKAS | 3 jebakan: 1–2 kata vs angka, awal kalimat & sebagian huruf, bilangan tingkat/`-an`/satuan |
| `pbm-02-01` | Titik, Koma & Titik Koma | `V1B +TABEL_WEB` | 2 | RINGKAS | `p1` (3): Koma anak-induk, `tetapi/sedangkan` vs larangan `bahwa/karena`, koma antarkalimat · `p2` (3): Aposisi/Oxford, titik koma kompleks, titik singkatan/tahun |
| `pbm-02-02` | Titik Dua, Hubung & Pisah | `V1B +TABEL_WEB` | 1 | RINGKAS | 3 jebakan: Titik dua pernyataan lengkap vs verba/preposisi, tanda hubung `-` vs pisah `—`, sisipan |
| `pbm-02-03` | Petik, Kurung & **Singkatan/Elipsis** | `V1B +TABEL_WEB` | 1 | RINGKAS | 4 jebakan: Petik dua vs tunggal, kurung, elipsis `...`, singkatan/garis miring |
| `pbm-03-01` | Konjungsi Intrakalimat | `V1B +TABEL_WEB` | 1 | RINGKAS | 3 jebakan: Relasi subordinatif, larangan koordinatif awal kalimat, konjungsi ganda (*meskipun... tetapi*) |
| `pbm-03-02` | Konjungsi Antarkalimat | `V1B +TABEL_WEB` | 1 | RINGKAS | 3 jebakan: Pertentangan, kausalitas, penguatan + uji arah 2 kalimat berurutan |
| `pbm-03-03` | Korelatif & Preposisi Tepat | `V1B +TABEL_WEB` | 1 | RINGKAS | 3 jebakan: Pasangan korelatif baku, idiom preposisi verba (*berdasarkan* vs *bergantung pada*), preposisi perusak subjek |
| `pbm-04-01` | Perbaikan Kalimat Efektif | `V1A` | 2 | TUNTAS | `p1` (3): Hilang S/P, pleonasme, interferensi *di mana/yang mana* · `p2` (2): Ambiguitas urutan, audit kombo ejaan+tanda baca+efektif |
| `pbm-04-02` | Gabung & Pisah Kalimat | `V1A` | 1 | RINGKAS | 3 sub-pola: Gabung + pelesapan subjek, variasi relasi kausal/kronologis, pecah *run-on* |
| `pbm-04-03` | Melengkapi Rumpang | `V4A` | 1 | TUNTAS | 4 sub-pola: Rumpang awal/tengah/akhir, frasa/klausa, imbuhan berantai, celah logika |
| `pbm-04-04` | Judul, Urut & Sisip Kalimat | `V4A` | 1 | TUNTAS | 4 sub-pola: Judul + kapitalisasi EYD V, urut acak, posisi sisipan, kalimat penutup |

### D. Pengetahuan Kuantitatif (PK) — 22 Sub-bab → 43 Episode
| Kode | Judul Sub-bab | Format & Modifier | Parts | Tier | Rincian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `pk-01-01` | Sifat Bilangan | `V2A` | 2 | TUNTAS | `p1` (3): Paritas/tanda, modulo & digit satuan, bilangan berurutan · `p2` (3): Prima & banyak faktor, KPK×FPB, desimal & representasi $10a+b$ |
| `pk-01-02` | Eksponen, Akar & **Logaritma** | `V2A +TABEL_WEB` | 2 | TUNTAS | `p1` (3): Banding pangkat besar, manipulasi basis sama, eksponen bentuk kuadrat · `p2` (3): Rasionalisasi & akar bersusun, akar tak hingga, sifat **logaritma dasar** |
| `pk-01-03` | Operasi Aljabar & Pemfaktoran | `V2A +TABEL_WEB` | 2 | TUNTAS | `p1` (2): Identitas kuadrat/kubik, simetris resiprokal · `p2` (3): Pecahan rasional, sistem non-linear langsung, maks-min kuadrat sempurna |
| `pk-01-04` | Linear & Nilai Mutlak | `V2A` | 2 | TUNTAS | `p1` (3): SPL parameter syarat solusi, pertidaksamaan rasional, rentang gabungan · `p2` (2, `[PENGAYAAN]`): Persamaan & pertidaksamaan nilai mutlak (jarak) |
| `pk-01-05` | Persamaan & Fungsi Kuadrat | `V2A` (`p3` `+VISUAL_FIRST`) `+TABEL_WEB` | **3** | TUNTAS | `p1` (2): Vieta & susun PK baru · `p2` (2): Diskriminan/definit & pertidaksamaan/letak akar · `p3` (2): Grafik parabola, puncak, tanda $a,b,c$ & garis singgung |
| `pk-02-01` | Relasi, Domain & Range | `V2A` | 2 | TUNTAS | `p1` (2): Domain alami akar/pecahan, range kuadrat/rasional domain terbatas · `p2` (2): *Piecewise* & implisit, sifat injektif/genap-ganjil |
| `pk-02-02` | Fungsi Komposisi & Invers | `V2A +TABEL_WEB` | 2 | TUNTAS | `p1` (2): Evaluasi rumus/tabel/grafik, cari fungsi pembentuk · `p2` (3): Invers rasional/kuadrat, sifat $(f\circ g)^{-1}$, komposisi siklik |
| `pk-02-03` | Operasi Fungsi Simbol Khusus | `V2A` | 1 | TUNTAS | 4 sub-pola: Biner bersarang, aturan bersyarat, cari variabel $x$, uji komutatif/asosiatif/identitas |
| `pk-02-04` | Barisan & Deret | `V2A +TABEL_WEB` | 2 | TUNTAS | `p1` (3): Aritmetika $U_n/S_n$, suku tengah/sisipan, konversi aritmetika↔geometri · `p2` (3): Rasio/hasil kali geometri, deret tak hingga, rekurensi siklik |
| `pk-02-05` | Flowchart Bilangan | `V2B +VISUAL_FIRST` | 1 | TUNTAS | 4 sub-pola: *Single-pass*, percabangan *if-else*, *looping* 3–5 iterasi, *backtracking* mundur |
| `pk-03-01` | Himpunan & Diagram Venn | `V2A +VISUAL_FIRST` | 2 | TUNTAS | `p1` (3): Inklusi-eksklusi 2–3 himpunan, komplemen/selisih, notasi arsiran 3 himpunan · `p2` (2): Maks-min irisan, *power set* $2^n$ bersyarat |
| `pk-03-02` | Pencacahan, Permutasi, Kombinasi | `V2A +TABEL_WEB` | **3** | TUNTAS | `p1` (2): *Filling slots* kode/angka ganjil-genap & batas $>K$ · `p2` (2): Permutasi syarat berdampingan/terpisah, unsur sama & siklis · `p3` (2): Kombinasi kuota tim & kombinatorika geometri |
| `pk-03-03` | Peluang Majemuk & Bersyarat | `V2A +TABEL_WEB` | **3** | TUNTAS | `p1` (2): Peluang klasik kombinasi & frekuensi harapan · `p2` (2): Saling lepas vs tidak, saling bebas & komplemen "minimal 1" · `p3` (2): Peluang bersyarat $P(A|B)$ & tabel kontingensi |
| `pk-04-01` | Ukuran Pemusatan + **Data Berkelompok** | `V2A +TABEL_WEB` | 2 | TUNTAS | `p1` (3): Variabel hilang, batas maks-min mean/median, ketahanan *outlier* · `p2` (3): Tabel frekuensi/batang, aljabar subset, **data berkelompok** |
| `pk-04-02` | Ukuran Penyebaran | `V2A +TABEL_WEB` | 1 | TUNTAS | 4 sub-pola: Kombinasi jangkauan-mean-median, kuartil/IQR, variansi/SD data kecil, banding SD tanpa hitung penuh |
| `pk-04-03` | Perubahan Data & Gabungan | `V2A +TABEL_WEB` | 1 | TUNTAS | 4 sub-pola: *Weighted mean* & rasio anggota, tambah/ganti data, transformasi $ax+b$, koreksi salah catat |
| `pk-05-01` | Sudut & Garis Sejajar | `V2A +VISUAL_FIRST` | 1 | TUNTAS | 4 sub-pola: Transversal zig-zag, sudut dalam/luar segitiga, poligon & lingkaran, aljabar sudut |
| `pk-05-02` | Bangun Datar | `V2A +VISUAL_FIRST +TABEL_WEB` | **3** | TUNTAS | `p1` (2): Luas arsiran gabungan & efek skala $k^2$ · `p2` (3): Rasio segitiga tinggi sama, Pythagoras, sifat segi empat/singgung · `p3` (2): Kesebangunan & kekongruenan segitiga |
| `pk-05-03` | Bangun Ruang | `V2A +VISUAL_FIRST +TABEL_WEB` | **3** | TUNTAS | `p1` (2): Sisi datar (kubus-balok-prisma-limas) & diagonal · `p2` (2): Sisi lengkung (tabung-kerucut-bola) & perpindahan cairan · `p3` (2): Bangun bersarang/sebangun & jarak titik-garis 3D |
| `pk-05-04` | Koordinat & Garis Lurus | `V2A +VISUAL_FIRST +TABEL_WEB` | 2 | TUNTAS | `p1` (3): Gradien sejajar/tegak lurus, titik potong/jarak, luas daerah garis · `p2` (2): SPTLDV daerah optimum & jarak titik-garis/pencerminan |
| `pk-06-01` | Transformasi Geometri | `V2A +VISUAL_FIRST +TABEL_WEB` | 2 | TUNTAS | `p1` (2): Translasi & refleksi titik/garis/parabola · `p2` (2): Rotasi $90^\circ/180^\circ$ & dilatasi luas $k^2$ |
| `pk-06-02` | Trigonometri Siku-Siku | `V2A +VISUAL_FIRST +TABEL_WEB` | 1 | TUNTAS | 3 sub-pola: $\sin/\cos/\tan$ dua sisi, sudut istimewa, segitiga siku-siku bersusun |

### E. Literasi dalam Bahasa Indonesia / LIP (LBI) — 11 Sub-bab → 12 Episode
| Kode | Judul Sub-bab | Format & Modifier | Parts | Tier | Rincian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `lbi-01-01` | Fakta & Data Langsung | `V4A` | 1 | RINGKAS | 4 sub-pola: *Scanning* mekanisme, definisi/kriteria, kronologi proses, data kuantitatif |
| `lbi-01-02` | Verifikasi Pernyataan B/S | `V4A` | 1 | TUNTAS | 4 sub-pola: Parafrasa benar, *exception* salah, matriks B/S, jebakan kuantor & asumsi luar |
| `lbi-01-03` | Pokok Bahasan Paragraf | `V4A` | 1 | RINGKAS | 4 sub-pola: Ide paragraf spesifik, peta alur topik, lokasi subtopik, payung judul |
| `lbi-02-01` | Simpulan Implisit & Prediksi | `V4A` | 1 | TUNTAS | 4 sub-pola: Inferensi wajib benar, prediksi dampak, rekomendasi, gabung 2 paragraf |
| `lbi-02-02` | Hubungan Paragraf & Antarteks | `V4A` | 2 | TUNTAS | `p1` (2): Fungsi retoris antarparagraf teks tunggal · `p2` (3): Banding sudut pandang, sintesis & evaluasi klaim Teks 1 vs Teks 2 |
| `lbi-02-03` | Kredibilitas, Opini & Fakta | `V4A` | 1 | TUNTAS | 4 sub-pola: Fakta vs opini, evaluasi metodologi riset, bias/kredibilitas sumber, kecukupan bukti |
| `lbi-02-04` | Infografik & Multimodal | `V3 +VISUAL_FIRST` | 1 | TUNTAS | 4 sub-pola: Sinkronisasi teks-grafik, deteksi anomali angka, simpulan integratif, prediksi aturan tabel |
| `lbi-03-01` | Sastra & Puisi *(+03-02, `[PENGAYAAN]`)* | `V4A` | 1 | TUNTAS | 4 sub-pola: Tema/konflik/amanat, makna kias/puisi, watak dramatik & bukti teks, alur/prediksi tokoh |
| `lbi-03-03` | Teks Saintek & Kesehatan | `V4A +TABEL_WEB` | 1 | TUNTAS | 4 sub-pola: Alur mekanisme sains, variabel kontrol/perlakuan, batas riset, verifikasi klaim *(glosarium mikro di Web)* |
| `lbi-03-04` | Teks Soshum, Ekonomi & Kebijakan | `V4A +TABEL_WEB` | 1 | TUNTAS | 4 sub-pola: Kausalitas sosial, dinamika ekonomi, dampak kebijakan, sintesis pro-kontra *(glosarium mikro di Web)* |
| `lbi-03-05` | Teks Ulasan (*Review*) | `V4A` | 1 | RINGKAS | 4 sub-pola: Kelengkapan paparan, bukti plus-minus, argumen evaluatif, banding 2 pengulas |

### F. Literasi dalam Bahasa Inggris (LBE) — 8 Sub-bab → 11 Episode
| Kode | Judul Sub-bab | Format & Modifier | Parts | Tier | Rincian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `lbe-01-01` | Main Idea, Title & Summary *(+03-05)* | `V4A +BILINGUAL` | 1 | TUNTAS | 4 sub-pola: *Primary topic* & paragraf, *best title scope*, *central question*, *overall summary / thread takeaway* |
| `lbe-01-02` | Purpose, Tone & Bias *(+03-02)* | `V4A +BILINGUAL +TABEL_WEB` | 2 | TUNTAS | `p1` (3): *Overall purpose*, *why mention X*, *forum commenter purpose* · `p2` (3): *Author tone*, *thread attitude*, *diction bias & perspective* *(tabel kosakata tone di Web)* |
| `lbe-01-03` | Text Org, Audience & Insertion *(+03-03)* | `V4A +BILINGUAL` | 1 | TUNTAS | 4 sub-pola: *Org structure & paragraph relation*, *audience/source*, *preceding/following*, *sentence insertion* |
| `lbe-02-01` | Stated & Unstated Details *(+02-02)* | `V4A +BILINGUAL` | 2 | TUNTAS | `p1` (3): *TRUE paraphrase*, *causal detail*, *thread matching & T/F matrix* · `p2` (3): *EXCEPT negative factual*, *NOT discussed*, *divergent commenter* |
| `lbe-02-03` | Restating, Paraphrasing & **Hedging/Inversion** | `V1A +BILINGUAL` | 1 | TUNTAS | 4 sub-pola: *Core clause & logic*, *conditional/causal equivalent*, *hedging & inversion*, *commenter summary* |
| `lbe-02-04` | Vocab, Reference & Modals | `V1A +BILINGUAL +TABEL_WEB` | 2 | TUNTAS | `p1` (3): *Contextual synonym*, *idioms/phrasal verbs*, *pragmatic nuance* · `p2` (2): *Pronoun/demonstrative reference* & *pragmatic modal verbs* |
| `lbe-03-01` | Logical Inferences & Predictions | `V4A +BILINGUAL` | 1 | TUNTAS | 4 sub-pola: *Strict inference*, *unstated assumption*, *outcome prediction*, *implied cause/chart* |
| `lbe-03-04` | Paired Passages & **Passage-Thread Hybrid** | `V4A +BILINGUAL` | 1 | TUNTAS | 4 sub-pola: *T1–T2 relationship*, *agree/disagree*, *how T2 responds*, *synthesis & passage-thread hybrid* |

### G. Penalaran Matematika (PM) — 15 Sub-bab → 24 Episode
| Kode | Judul Sub-bab | Format & Modifier | Parts | Tier | Rincian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :---: | :--- |
| `pm-01-01` | Untung, Rugi, Diskon & Pajak | `V3` | 2 | TUNTAS | `p1` (3): Diskon bertingkat, *cashback cap* & beli M gratis N, banding vendor · `p2` (3): Margin & BEP penyusutan, PPN/PB1/service, bruto-neto-tara |
| `pm-01-02` | Bunga & Cicilan | `V3` | 2 | TUNTAS | `p1` (2): Bunga tunggal vs majemuk (+pajak), depresiasi aset · `p2` (2): Kredit DP + bunga flat/penalti, banding opsi terbaik |
| `pm-01-03` | Rasio, Proporsi & Skala | `V3` | 2 | TUNTAS | `p1` (3): Campuran larutan, skala peta/luas $k^2$, *gear ratio* · `p2` (3): Kurs jual-beli, satuan majemuk, bagi hasil proporsi×waktu |
| `pm-01-04` | Optimasi Biaya & Anggaran | `V3` | 1 | TUNTAS | 4 sub-pola: Kombinasi paket minimum, tarif progresif berjenjang, kendala kuota, *fixed vs variable cost* |
| `pm-02-01` | SPLDV & SPLTV Kontekstual | `V3` | 1 | TUNTAS | 4 sub-pola: Bundling/nutrisi, timbangan/poin, kombinasi langsung $x+y+z$, kendala bulat *Diophantine* |
| `pm-02-02` | Fungsi Linear & Kuadrat | `V3 +VISUAL_FIRST` | 2 | TUNTAS | `p1` (2): Lintasan parabolik, optimasi luas pagar dinding · `p2` (3): Optimasi pendapatan harga-pembeli, pertumbuhan linear, ekuilibrium pasar |
| `pm-02-03` | Laju, Kecepatan, Debit & Kerja | `V3 +VISUAL_FIRST` | 2 | TUNTAS | `p1` (3): Berpapasan/susul-menyusul, kecepatan rata-rata/arus, grafik $s\text{-}t/v\text{-}t$ · `p2` (2): Debit tangki masuk-keluar, kerja bersama/shift |
| `pm-02-04` | Barisan, Eksponensial & **Piecewise** | `V3` | 2 | TUNTAS | `p1` (3): Aritmetika kontekstual, geometri pantulan, **piecewise sequence** · `p2` (2): Pertumbuhan & peluruhan eksponensial (waktu paruh) |
| `pm-03-01` | Pythagoras, Trigo & **Roda Berputar** | `V3 +VISUAL_FIRST` | 2 | TUNTAS | `p1` (2): Sudut elevasi/depresi, Pythagoras 2D/3D · `p2` (3): Navigasi mata angin, *ramp*/katrol, **roda berputar** |
| `pm-03-02` | Bangun Gabungan Fisik | `V3 +VISUAL_FIRST` | 2 | TUNTAS | `p1` (3): Material bangun gabungan, luas taman/jalur, pengemasan kontainer · `p2` (2): Pipa berongga + massa jenis $\rho$, perpindahan cairan |
| `pm-03-03` | Kesebangunan Bayangan & Peta | `V3 +VISUAL_FIRST` | 1 | TUNTAS | 4 sub-pola: Bayangan/cermin, lampu jalan dinamis, lebar sungai patok, lensa/proyektor |
| `pm-03-04` | Waktu, Zona Waktu & Rute | `V3` | 1 | TUNTAS | 4 sub-pola: Konversi WIB/WITA/WIT/UTC, transit multi-zona, jadwal siklik KPK/modulo, optimasi rute |
| `pm-04-01` | Grafik & Statistik Kontekstual | `V3 +VISUAL_FIRST` | 2 | TUNTAS | `p1` (3): Statistik survei, indeks tertimbang, perubahan anggota · `p2` (2): Grafik *scatter/boxplot/histogram*, verifikasi klaim berita |
| `pm-04-02` | Peluang & Keputusan Data | `V3` | 1 | TUNTAS | 4 sub-pola: Mekanisme permainan, peluang bersyarat kontingensi, pilihan risiko terkecil, pengayaan sistem gugur |
| `pm-04-03` | Nilai Harapan & Kombinatorika | `V3` | 1 | TUNTAS | 4 sub-pola: *Expected value*, keputusan rasional, sandi/PIN/kursi, *round-robin* $\binom{n}{2}$ |

---

## 5. Rencana Uji Coba Canary (7 Episode = 100% Cakupan Sub-Format & Modifier)

Sebelum produksi massal 142 episode, uji dulu **7 Episode Canary** (tepat 1 wakil untuk setiap Sub-Format `V1A–V4B`, sekaligus menguji seluruh 3 Tier dan 3 Modifier):

| No | Episode Canary | Sub-Format & Modifier | Tier | Hal Kritis yang Diuji |
| :---: | :--- | :--- | :---: | :--- |
| **1** | `pu-02-02-p2` *(Negasi Tricky)* | **V1A** | TUNTAS | Uji pembuka A1 (salah intuisi), panah `LogicArrowVenn`, pembahasan tuntas 3 pola negasi tricky tanpa muter. |
| **2** | `pbm-01-03` *(Kata Baku & K-T-S-P)* | **V1B +TABEL_WEB** | RINGKAS | Uji pembuka A2 (kalimat rusak), disiplin tidak membacakan daftar hafalan, `RuleContrastDiff` + jembatan ke Tabel Web. |
| **3** | `pk-01-05-p3` *(Grafik Parabola)* | **V2A +VISUAL_FIRST +TABEL_WEB** | TUNTAS | Uji pembuka A3, grafik `GeoGraphCanvas` tampil duluan sebelum KaTeX `StepMathBoard`, pecahan 3-part yang lega. |
| **4** | `pk-02-05` *(Flowchart Bilangan)* | **V2B +VISUAL_FIRST** | TUNTAS | Uji pembuka B1 (aturan langsung), penelusuran iterasi & *backtracking* lewat `LiveTraceTable`. |
| **5** | `pm-01-03-p1` *(Campuran & Skala $k^2$)* | **V3** | TUNTAS | Uji pembuka A4 (jebakan $k^2$), coret *noise* `DataFilterCard`, alur `ThreeStageModel` + cek satuan. |
| **6** | `lbe-01-02-p2` *(Tone, Attitude & Bias)* | **V4A +BILINGUAL +TABEL_WEB** | TUNTAS | Uji pembuka B2 (*question-first*), `XRaySnippetBox` 1–2 kalimat Inggris di HP 720p, `DistractorStrikeList`, audio bilingual. |
| **7** | `pu-01-05` *(5 Skala Kepastian)* | **V4B** | TUNTAS | Uji pembuka A5 (1 premis 2 jebakan), ketajaman batas 5 status pada `DecisionMatrixBoard` dalam 1 video utuh. |

### Workflow Eksekusi (Hemat Limit Antigravity)
1. **Tahap 1 — Bangun `remotion_web/` Modular (Tugas Utama Sisa Limit Antigravity):**
   - Bangun 13 komponen modular di atas + skema `scene.v4.schema.json` + skrip validator `scripts/validate_video_v4.py` (cek otomatis rumus anggaran kata/sub-pola, larangan hook klise, batas ≤25 kata/layar, dan `scene.json` ≤220 baris) + render uji minimal 1–2 dummy MP4 720p untuk memastikan pipeline lokal 100% jalan.
2. **Tahap 2 — Uji Naskah 7 Canary (Lewat `@Utbk-Mcp`, 0 Limit AGY):**
   - Tulis 7 naskah Canary (`video/scripts/{id}.v4.json`) sesuai kontrak sub-format & rumus kata, audit rasa bahasa & ketajaman di chat, lalu perbarui `video/master_produksi_v4.csv` (142 baris).
3. **Tahap 3 — Generate Audio TTS & Render 7 MP4 Canary (Offline Lokal `d:\audio final`):**
   - Render 7 MP4 720p dan tonton langsung di layar HP (portrait & landscape) terhadap **8 Gerbang Lulus**:
     1. **Nol Hook Garing:** `0:00–0:15` persis mengikuti pola pembuka sub-formatnya (`A1`–`A5`, `B1`–`B2`).
     2. **Lulus Rumus Kepadatan:** 0 pelanggaran `OVERLOAD` (terlalu singkat) maupun `UNDERLOAD` (muter-muter).
     3. **Anti-Redundansi Layar:** Maks. 25 kata aktif bersamaan; teks layar ≠ salinan audio.
     4. **Keterbacaan HP & Aksesibilitas:** Tajam tanpa *pinch-zoom* + lolos *redundant coding* (`✓`/`✕`, bukan warna saja).
     5. **Akurasi 100%:** 0 salah hitung/logika/EYD V/KBBI VI, 0 bocor sub-bab sebelah.
     6. **Zero Custom Code per Episode:** Seluruh 7 Canary dirender dari 1 template 13 komponen + `scene.json` ≤220 baris.
     7. **Audio & Outro Bersih:** 0 CTA lisan, aba-aba pause kuis jelas (`5/7 dtk`), EndCard `skolace.my.id` tepat `2,0 dtk`.
     8. **Efisiensi File R2:** Rata-rata ≤15–22 MB/episode 720p (`+faststart`, lancar di jaringan HP).

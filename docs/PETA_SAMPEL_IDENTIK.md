# Peta Sampel Identik 100% — Rencana Produksi Materi Teks UTBK v2

> **FASE AKTIF: FOKUS REVIEW POLA MATERI DASAR (28 SAMPEL ONLY)**
> Pekerjaan materi teks ke depan **dikunci HANYA pada 28 sampel di dokumen ini** (`sampel_prioritas: true`: 18 `patokan_klaster` `K01`–`K18` + 10 `unik_manual` `U01`–`U10`). Seluruh **74 modul `kloning_patokan` dan 9 `merged` dibekukan & disembunyikan dari link preview deploy** (`scripts/build_preview.py --all`) sampai review pola materi dasar tuntas.

Dokumen ini menjadi acuan pembagian sampel audit manual di `spacetime0291-png/develop` untuk **102 Sub-bab Materi Aktif** (terpisah/decoupled dari 106 ID bank soal lama melalui `data/curriculum_map.json`) agar setiap modul sisa memiliki tepat **1 file JSON patokan yang 100% identik** struktur key, komponen UI 360px, jenis visual/tabel, gaya pembahasan, dan rotasi format soalnya.

Seluruh pemetaan (`klaster_format`, `peran_sampel`, `patokan_rujukan`, `sampel_prioritas`) tersimpan di `data/tracker_revisi.json`.

---

## Ringkasan Komposisi 102 Modul Aktif (+ 9 Legacy Merged)

| Kategori `peran_sampel` | Jumlah | Fungsi di Pipeline Produksi |
| :--- | :---: | :--- |
| **`patokan_klaster`** (`K01`–`K18`) | **18** | Sampel emas wajib audit manual & lolos cek HP 360px. Menjadi cetakan 100% identik bagi seluruh kembarannya. |
| **`unik_manual`** (`U01`–`U10`) | **10** | Modul 1-of-1 bermekanika unik (nol kembaran). Langsung digarap & diaudit manual tanpa memblokir *generate* massal. |
| **`kloning_patokan`** | **74** | Modul kembar identik (3 sudah `cek_hp`, **71 `todo`**). Langsung di-*generate* meniru 100% struktur file `patokan_rujukan`. |
| **`merged`** *(arsip legacy)* | **9** | Diserap ke modul target (tidak dibuat halaman terpisah; dipetakan di `data/curriculum_map.json`). |
| **Total Aktif** | **102** | **28 modul audit manual (18 patokan + 10 unik)** membuka produksi cepat **74 modul kembar** *(total entri tracker: 111)*. |

---

## A. 18 Patokan Klaster Kembar (18 Patokan + 74 Kembar Identik = 92 Modul)

| Klaster | Cakupan Format Identik | Pola & Modifier | Patokan (`sampel_prioritas`) | Modul Kembar Identik (`patokan_rujukan` = Patokan) | Total |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **`K01`** | Logika Proposisi, Silogisme & Venn | `T1A` *(+Visual opsional)* | `pu-02-01` | `pu-02-02`, `pu-02-03`, `pu-02-04` *(+`VISUAL_BERAT`)* | **4** |
| **`K02`** | Sintaksis `[S]-[P]-[O]-[K]`, Frasa & Kalimat Efektif | `T1A` | `ppu-03-01` | `ppu-02-03`, `ppu-03-02`, `ppu-03-03`, `ppu-03-04`, `pbm-04-01`, `pbm-04-02` | **7** |
| **`K03`** | Morfologi & Relasi Makna Kata (PPU) | `T1B` + `TABEL_LACI` | `ppu-02-01` | `ppu-01-01`, `ppu-01-02`, `ppu-01-03`, `ppu-02-02` | **5** |
| **`K04`** | Ejaan Kata, Huruf, K-T-S-P & Bilangan (EYD V) | `T1B` + `TABEL_LACI` | `pbm-01-03` | `pbm-01-01`, `pbm-01-02`, `pbm-01-05`, `pbm-01-04` | **5** |
| **`K05`** | Tanda Baca & Konjungsi Kalimat Utuh | `T1B` + `TABEL_LACI` | `pbm-02-01` | `pbm-02-05`, `pbm-02-02`, `pbm-02-03`, `pbm-03-01`, `pbm-03-02`, `pbm-03-03` | **7** |
| **`K06`** | Bilangan, Fungsi, Peluang & Statistika (PK Non-Visual) | `T2A` | `pk-01-01` | `pk-02-01`, `pk-02-02`, `pk-02-03`, `pk-03-02`, `pk-03-03`, `pk-04-01`, `pk-04-02`, `pk-04-03` | **9** |
| **`K07`** | Rumus & Sifat Eksponen, Logaritma, Aljabar & Deret (Laci LaTeX) | `T2A` + `TABEL_LACI` | `pk-01-02` | `pk-01-06`, `pk-01-03`, `pk-02-04` | **4** |
| **`K08`** | Grafik Kartesius, Garis Bilangan, Mutlak & Venn Numerik (PK) | `T2A` + `VISUAL_BERAT` | `pk-01-05` | `pk-01-04`, `pk-01-07`, `pk-03-01` *(SVG Venn rujuk `pu-02-04`)*, `pk-05-04`, `pk-06-01` *(+`TABEL_LACI`)* | **6** |
| **`K09`** | Geometri Bidang, Ruang, & Trigonometri (PK) | `T2A` + `VISUAL_BERAT` | `pk-05-02` | `pk-05-01`, `pk-05-05`, `pk-05-03`, `pk-06-02` *(+`TABEL_LACI`)* | **5** |
| **`K10`** | Kuantitatif PU *(tanpa P vs Q & Kecukupan Data)* | `T2A` *(PU)* | `pu-03-01` | `pu-03-03`, `pu-03-04` | **3** |
| **`K11`** | Soal Cerita Keuangan, Optimasi & Peluang (PM Non-Visual) | `T3` | `pm-01-04` | `pm-01-01`, `pm-01-02`, `pm-01-03`, `pm-02-01`, `pm-02-02`, `pm-02-04`, `pm-03-04`, `pm-04-02`, `pm-04-03` | **10** |
| **`K12`** | Soal Cerita Fisik & Geometri 2D/3D Terapan (PM) | `T3` + `VISUAL_BERAT` | `pm-03-02` | `pm-02-03`, `pm-03-01`, `pm-03-03` | **4** |
| **`K13`** | Interpretasi Grafik, Chart & Data Kuantitatif (PM/PU) | `T3` + `VISUAL_BERAT` | `pm-04-01` | `pu-03-05` | **2** |
| **`K14`** | Argumen Pendek 1 Paragraf (PU Induktif) | `T4` *(non-wacana panjang)* | `pu-01-04` | `pu-01-01`, `pu-01-02` | **3** |
| **`K15`** | Paragraf Bernomor `(1)..(5)` & Kepaduan (PPU/PBM) | `T4` *(PPU/PBM)* | `ppu-04-01` | `ppu-04-03` *(+`TABEL_LACI`)*, `pbm-04-03`, `pbm-04-04` | **4** |
| **`K16`** | Literasi Teks Panjang Indonesia (LIP Tunggal) | `T4` *(+`TABEL_LACI` opsional)* | `lbi-03-03` | `lbi-03-04` *(+`TABEL_LACI`)*, `lbi-01-01`, `lbi-01-03`, `lbi-02-01`, `lbi-02-03`, `lbi-03-05` | **7** |
| **`K17`** | Literasi Bahasa Inggris (Single / Forum Thread) | `T4` + `BILINGUAL_EN` | `lbe-02-01` | `lbe-01-01`, `lbe-01-02` *(+`TABEL_LACI`)*, `lbe-01-03`, `lbe-03-01` | **5** |
| **`K18`** | Perbandingan 2 Teks Paralel (*Paired Passages* / Antarteks) | `T4` + `BILINGUAL_EN` | `lbe-03-04` | `lbi-02-02` *(versi Bahasa Indonesia)* | **2** |

> **Aturan Modifier Tambahan saat Kloning:** Jika modul kembar membawa modifier `+TABEL_LACI` yang belum ada di patokannya (`pk-06-01`, `pk-06-02`, `ppu-04-03`, `lbe-01-02`), ikuti 100% struktur patokan lalu tambahkan blok `detail_materi_lengkap` (`buka_default: false`) meniru `K07`/`K16`.

---

## B. 10 Modul Unik 1-of-1 (`unik_manual` — Audit Manual Mandiri)

| ID | Kode | Pola & Modifier | Alasan Audit Mandiri |
| :--- | :--- | :--- | :--- |
| **`U01`** | `pu-02-05` | `T2B` | Penalaran Analitik urutan posisi (`trace_table` terstruktur + `konsep_inti` ≤ 320 char). |
| **`U02`** | `pk-02-05` | `T2B` + `VISUAL_BERAT` | Satu-satunya modul **Flowchart SVG 360px** + `trace_table` iterasi + format soal PK. |
| **`U03`** | `ppu-04-04` | `T2B` | Satu-satunya modul **Bahasa Panda** (dekoding morfem/sandi buatan + `trace_table`). |
| **`U04`** | `pu-01-03` | `T4` | Satu-satunya modul **Kausalitas** dengan 5 opsi relasi sebab-akibat baku `(A)` vs `(B)`. |
| **`U05`** | `pu-01-05` | `T4` | Satu-satunya modul **5 Skala Kepastian** (*Pasti/Mungkin Benar-Salah / Tidak Relevan*). |
| **`U06`** | `pu-03-02` | `T2A` + `VISUAL_BERAT` | Satu-satunya modul **Pola Gambar & Spasial Numerik** (SVG angka dalam bangun/matriks 3×3). |
| **`U07`** | `lbi-03-01` | `T4` | Satu-satunya modul **Sastra & Puisi** (jeda bait `\n`, penokohan, konflik, alur). |
| **`U08`** | `lbe-02-03` | `T1A` + `BILINGUAL_EN` + `TABEL_LACI` | Satu-satunya modul **Paraphrasing Sentences EN** (`T1A` bilingual). |
| **`U09`** | `lbe-02-04` | `T1B` + `BILINGUAL_EN` + `TABEL_LACI` | Satu-satunya modul **Pronoun Reference, Contextual Vocab & Modals EN** (`T1B` bilingual). |
| **`U10`** | `lbi-02-04` | `T3` + `VISUAL_BERAT` | Satu-satunya modul **Infografik & Teks Multimodal LBI** (verifikasi bacaan visual dengan `PG_5`/`BENAR_SALAH_TABEL`, tanpa kewajiban `ISIAN_SINGKAT`/pembulatan PM). |

---

## C. Urutan Eksekusi Tercepat

1. **Sampel Sudah Dikerjakan (4/28):**
   - `K01` `pu-02-01` (`cek_hp`), `K02` `ppu-03-01` (`revisi_gemini`), `K03` `ppu-02-01` (`revisi_gemini`), `K04` `pbm-01-03` (`revisi_gemini` — Kata Baku & Serapan murni).
2. **Lanjutan Patokan Klaster (`K05`–`K18` — 14 Sampel):**
   - `pbm-02-01` (`K05` Tanda Koma), `pk-01-01` (`K06`), `pk-01-02` (`K07`), `pk-01-05` (`K08`), `pk-05-02` (`K09`), `pu-03-01` (`K10`), `pm-01-04` (`K11`), `pm-03-02` (`K12`), `pm-04-01` (`K13`), `pu-01-04` (`K14`), `ppu-04-01` (`K15`), `lbi-03-03` (`K16`), `lbe-02-01` (`K17`), `lbe-03-04` (`K18`).
3. **10 Modul Unik (`U01`–`U10`) & Produksi Massal 74 Modul Kembar:**
   - Selesai 28 sampel dasar lulus cek HP 360px, baru buka fase produksi massal **74 modul `kloning_patokan`** (meniru 100% struktur file `patokan_rujukan` dengan 100% substansi, contoh, dan angka baru).

# Peta Sampel Identik 100% — Rencana Produksi Materi Teks UTBK v2

> **FASE AKTIF: FOKUS REVIEW POLA MATERI DASAR (28 SAMPEL ONLY)**
> Pekerjaan materi teks ke depan **dikunci HANYA pada 28 sampel di dokumen ini** (`sampel_prioritas: true`: 18 `patokan_klaster` `K01`–`K18` + 10 `unik_manual` `U01`–`U10`). Seluruh **71 modul `kloning_patokan` dan 7 `merged` dibekukan & disembunyikan dari link preview deploy** (`scripts/build_preview.py --all`) sampai review pola materi dasar tuntas.

Dokumen ini menjadi acuan pembagian sampel audit manual di `spacetime0291-png/develop` agar setiap modul sisa memiliki tepat **1 file JSON patokan yang 100% identik** struktur key, komponen UI 360px, jenis visual/tabel, gaya pembahasan, dan rotasi format soalnya.

Seluruh pemetaan (`klaster_format`, `peran_sampel`, `patokan_rujukan`, `sampel_prioritas`) tersimpan di `data/tracker_revisi.json`.

---

## Ringkasan Komposisi 106 Sub-bab

| Kategori `peran_sampel` | Jumlah | Fungsi di Pipeline Produksi |
| :--- | :---: | :--- |
| **`patokan_klaster`** (`K01`–`K18`) | **18** | Sampel emas wajib audit manual & lolos cek HP 360px. Menjadi cetakan 100% identik bagi seluruh kembarannya. |
| **`unik_manual`** (`U01`–`U10`) | **10** | Modul 1-of-1 bermekanika unik (nol kembaran). Langsung digarap & diaudit manual tanpa memblokir *generate* massal. |
| **`kloning_patokan`** | **71** | Modul kembar identik (3 sudah `cek_hp`, **68 `todo`**). Langsung di-*generate* meniru 100% struktur file `patokan_rujukan`. |
| **`merged`** | **7** | Diserap ke modul target (tidak dibuat halaman terpisah). |
| **Total** | **106** | **28 modul audit manual (18 patokan + 10 unik)** membuka produksi cepat **71 modul kembar**. |

---

## A. 18 Patokan Klaster Kembar (18 Patokan + 71 Kembar Identik = 89 Modul)

| Klaster | Cakupan Format Identik | Pola & Modifier | Patokan (`sampel_prioritas`) | Modul Kembar Identik (`patokan_rujukan` = Patokan) | Total |
| :--- | :--- | :--- | :--- | :--- | :---: |
| **`K01`** | Logika Proposisi, Silogisme & Venn | `T1A` *(+Visual opsional)* | `pu-02-01` | `pu-02-02`, `pu-02-03`, `pu-02-04` *(+`VISUAL_BERAT`)* | **4** |
| **`K02`** | Sintaksis `[S]-[P]-[O]-[K]` & Kalimat Efektif | `T1A` | `ppu-03-01` | `ppu-02-03`, `ppu-03-02`, `ppu-03-03`, `ppu-03-04`, `pbm-04-01`, `pbm-04-02` | **7** |
| **`K03`** | Morfologi & Relasi Makna Kata (PPU) | `T1B` + `TABEL_LACI` | `ppu-02-01` | `ppu-01-01`, `ppu-01-02`, `ppu-01-03` *(+01-04)*, `ppu-02-02`, `ppu-02-04` *(tanpa laci)* | **6** |
| **`K04`** | Ejaan Kata, Huruf, & Bilangan (EYD V) | `T1B` + `TABEL_LACI` | `pbm-01-03` | `pbm-01-01`, `pbm-01-02`, `pbm-01-04` | **4** |
| **`K05`** | Tanda Baca & Konjungsi Kalimat Utuh | `T1B` + `TABEL_LACI` | `pbm-02-01` | `pbm-02-02`, `pbm-02-03`, `pbm-03-01`, `pbm-03-02`, `pbm-03-03` | **6** |
| **`K06`** | Aljabar, Fungsi, Peluang & Statistika (PK Non-Visual) | `T2A` | `pk-01-04` | `pk-01-01`, `pk-02-01`, `pk-02-02`, `pk-02-03`, `pk-03-02`, `pk-03-03`, `pk-04-01`, `pk-04-02`, `pk-04-03` | **10** |
| **`K07`** | Rumus & Sifat Aljabar/Deret dengan Laci LaTeX | `T2A` + `TABEL_LACI` | `pk-01-02` | `pk-01-03`, `pk-02-04` | **3** |
| **`K08`** | Grafik Kartesius, Kurva, & Venn Numerik (PK) | `T2A` + `VISUAL_BERAT` | `pk-01-05` | `pk-03-01` *(SVG Venn rujuk `pu-02-04`)*, `pk-05-04`, `pk-06-01` *(+`TABEL_LACI`)* | **4** |
| **`K09`** | Geometri Bidang, Ruang, & Trigonometri (PK) | `T2A` + `VISUAL_BERAT` | `pk-05-02` | `pk-05-01`, `pk-05-03`, `pk-06-02` *(+`TABEL_LACI`)* | **4** |
| **`K10`** | Kuantitatif PU *(tanpa P vs Q & Kecukupan Data)* | `T2A` *(PU)* | `pu-03-01` | `pu-03-03`, `pu-03-04` | **3** |
| **`K11`** | Soal Cerita Keuangan, Optimasi & Peluang (PM Non-Visual) | `T3` | `pm-01-04` | `pm-01-01`, `pm-01-02`, `pm-01-03`, `pm-02-01`, `pm-02-02`, `pm-02-04`, `pm-03-04`, `pm-04-02`, `pm-04-03` | **10** |
| **`K12`** | Soal Cerita Fisik & Geometri 3D Terapan (PM) | `T3` + `VISUAL_BERAT` | `pm-03-02` | `pm-02-03`, `pm-03-01`, `pm-03-03` | **4** |
| **`K13`** | Interpretasi Grafik, Chart & Data Kuantitatif (PM/PU) | `T3` + `VISUAL_BERAT` | `pm-04-01` | `pu-03-05` | **2** |
| **`K14`** | Argumen Pendek 1 Paragraf (PU Induktif) | `T4` *(non-wacana panjang)* | `pu-01-04` | `pu-01-01`, `pu-01-02` | **3** |
| **`K15`** | Paragraf Bernomor `(1)..(5)` & Kepaduan (PPU/PBM) | `T4` *(PPU/PBM)* | `ppu-04-01` | `ppu-04-03` *(+`TABEL_LACI`)*, `pbm-04-03`, `pbm-04-04` | **4** |
| **`K16`** | Literasi Teks Panjang Indonesia (LIP Tunggal) | `T4` *(+`TABEL_LACI` opsional)* | `lbi-03-03` | `lbi-03-04` *(+`TABEL_LACI`)*, `lbi-01-01`, `lbi-01-02`, `lbi-01-03`, `lbi-02-01`, `lbi-02-03`, `lbi-03-05` | **8** |
| **`K17`** | Literasi Bahasa Inggris (Single / Forum Thread) | `T4` + `BILINGUAL_EN` | `lbe-02-01` | `lbe-01-01` *(+03-05)*, `lbe-01-02` *(+03-02 +`TABEL_LACI`)*, `lbe-01-03` *(+03-03)*, `lbe-03-01` | **5** |
| **`K18`** | Perbandingan 2 Teks Paralel (*Paired Passages*) | `T4` + `BILINGUAL_EN` | `lbe-03-04` | `lbi-02-02` *(versi Bahasa Indonesia)* | **2** |

> **Aturan Modifier Tambahan saat Kloning:** Jika modul kembar membawa modifier `+TABEL_LACI` yang belum ada di patokannya (`pk-06-01`, `pk-06-02`, `ppu-04-03`, `lbe-01-02`), ikuti 100% struktur patokan lalu tambahkan blok `detail_materi_lengkap` (`buka_default: false`) meniru `K07`/`K16`.

---

## B. 10 Modul Unik 1-of-1 (`unik_manual` — Audit Manual Mandiri)

| ID | Kode | Pola & Modifier | Alasan Audit Mandiri |
| :--- | :--- | :--- | :--- |
| **`U01`** | `pu-02-05` | `T2B` | Penalaran Analitik urutan posisi — perlu *upgrade* ke v2 (`trace_table` terstruktur + `konsep_inti` ≤ 320 char). |
| **`U02`** | `pk-02-05` | `T2B` + `VISUAL_BERAT` | Satu-satunya modul **Flowchart SVG 360px** + `trace_table` iterasi + format soal PK. |
| **`U03`** | `ppu-04-04` | `T2B` | Satu-satunya modul **Bahasa Panda** (dekoding morfem/sandi buatan + `trace_table`). |
| **`U04`** | `pu-01-03` | `T4` | Satu-satunya modul **Kausalitas** dengan 5 opsi relasi sebab-akibat baku `(A)` vs `(B)`. |
| **`U05`** | `pu-01-05` | `T4` | Satu-satunya modul **5 Skala Kepastian** (*Pasti/Mungkin Benar-Salah / Tidak Relevan*). |
| **`U06`** | `pu-03-02` | `T2A` + `VISUAL_BERAT` | Satu-satunya modul **Pola Gambar & Spasial Numerik** (SVG angka dalam bangun/matriks 3×3). |
| **`U07`** | `lbi-03-01` | `T4` *(+`lbi-03-02`)* | Satu-satunya modul **Sastra & Puisi** (jeda bait `\n`, penokohan, konflik, alur). |
| **`U08`** | `lbe-02-03` | `T1A` + `BILINGUAL_EN` + `TABEL_LACI` | Satu-satunya modul **Paraphrasing Sentences EN** (`T1A` bilingual). |
| **`U09`** | `lbe-02-04` | `T1B` + `BILINGUAL_EN` + `TABEL_LACI` | Satu-satunya modul **Pronoun Reference & Contextual Vocab EN** (`T1B` bilingual). |
| **`U10`** | `lbi-02-04` | `T3` + `VISUAL_BERAT` | Satu-satunya modul **Infografik & Teks Multimodal LBI** (verifikasi bacaan visual dengan `PG_5`/`BENAR_SALAH_TABEL`, tanpa kewajiban `ISIAN_SINGKAT`/pembulatan PM). |

---

## C. Urutan Eksekusi Tercepat

1. **Tahap 1 — Kunci 6 Sampel Eksisting (Buka 18 Modul Kembar):**
   - Cek HP 360px 4 modul `revisi_gemini`: `ppu-02-01` (`K03`), `pk-05-02` (`K09`), `pm-03-02` (`K12`), `lbe-02-01` (`K17`).
   - *Upgrade* ringan 2 modul `cek_hp` agar 100% identik v2: `pbm-01-03` (`K04` — tambah `kontras_salah_benar[]` & ringkas `subtes`) dan `pu-02-05` (`U01` — tambah `trace_table` & pangkas `konsep_inti` ≤ 320 char).
2. **Tahap 2 — Garap & Audit Manual 12 Patokan Klaster Baru (Buka 50 Modul Kembar):**
   - Gelombang A (dampak terbesar, membuka 36 modul): `pk-01-04` (`K06`), `pm-01-04` (`K11`), `lbi-03-03` (`K16`), `ppu-03-01` (`K02`), `pbm-02-01` (`K05`).
   - Gelombang B (membuka 14 modul): `pk-01-05` (`K08`), `ppu-04-01` (`K15`), `pk-01-02` (`K07`), `pu-03-01` (`K10`), `pm-04-01` (`K13`), `pu-01-04` (`K14`), `lbe-03-04` (`K18`).
3. **Tahap 3 — Generate Massal 68 Modul Kembar + Garap 9 Modul Unik Paralel:**
   - Setiap modul `kloning_patokan` dikerjakan dengan membaca file JSON `patokan_rujukan` dan meniru 100% struktur key, komponen khas, jenis visual, dan rotasi soalnya (sambil menggunakan 100% substansi, contoh, angka, dan konteks baru).
   - 9 modul unik `todo` (`pk-02-05`, `ppu-04-04`, `pu-01-05`, `pu-01-03`, `pu-03-02`, `lbi-03-01`, `lbe-02-03`, `lbe-02-04`, `lbi-02-04`) digarap & diaudit manual secara paralel tanpa menahan produksi klaster.

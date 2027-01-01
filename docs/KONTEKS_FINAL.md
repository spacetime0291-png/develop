# KONTEKS FINAL — Single Source of Truth

Dokumen ini mengunci seluruh keputusan final kurikulum, standar konten v2 (mobile-first 360px), dan alur kerja di repo `spacetime0291-png/develop` (branch `main`). Seluruh pengerjaan materi UTBK dari HP lewat Gemini App (`@Utbk-Mcp`) maupun Antigravity Cloud wajib mengacu ke dokumen ini.

## 1. Arsitektur Sederhana & Aturan Keamanan

- **1 repo kerja tunggal**: `spacetime0291-png/develop` (`main`), tanpa branch tambahan.
- **Abaikan sistem lama**: tidak ada otomasi Chrome CDP port 9222, tidak ada sistem v3.3 (`bridge-*`, DAG ketat, 3-Tier, kontrak DB/CI-CD).
- **Repo produksi web utama** bersifat **read-only**. Pemindahan file ke produksi hanya dilakukan manual/terkontrol untuk modul berstatus `final`.
- **Dilarang mencetak/menyimpan secret/token/PIN** di file repo maupun log.
- **Dilarang commit file biner media** (`*.mp4`, `*.mov`, `*.wav`, `*.mp3`, `*.webp`, `*.png`) ke repo `develop`.
- **SSOT Video Final**: seluruh keputusan arsitektur & produksi video mengacu ke [KONTEKS_VIDEO_FINAL.md](KONTEKS_VIDEO_FINAL.md). Folder `web_player/` adalah **LEGACY** dan dilarang dihidupkan kembali.
- **Rangkuman & drilling**: rangkuman dibuat ulang belakangan; bank soal drilling tetap memakai data lama yang disesuaikan seperlunya.

## 2. Kurikulum Acuan (102 Sub-bab Materi Murni — Decoupled dari Bank Soal)

Sumber dasar: [final_silabus_106.md](final_silabus_106.md) (**7 subtes, 102 sub-bab materi aktif**, tanpa *tambalan numpang* dan bebas duplikasi lintas subtes). Pemetaan fleksibel terhadap 106 ID bank soal drilling lama dikunci di `data/curriculum_map.json` (tanpa mendaur ulang ID bank soal):

1. **Pemecahan Sub-bab Gemuk (1 Sub-bab = 1 Mekanisme Kerja):**
   - **PBM:** `pbm-01-03` murni *Kata Baku & Serapan*, sedangkan **Peluluhan K-T-S-P** mandiri di `pbm-01-05`; `pbm-02-01` murni *Tanda Koma (EYD V)*, sedangkan **Tanda Titik & Titik Koma** mandiri di `pbm-02-05`; Singkatan/Akronim/Gelar resmi di `pbm-01-04` dan Elipsis/Garis Miring di `pbm-02-03`.
   - **PK:** `pk-01-02` murni *Eksponen & Bentuk Akar*, sedangkan **Logaritma Dasar** mandiri di `pk-01-06`; `pk-01-04` murni *Linear & Rasional*, sedangkan **Nilai Mutlak** mandiri di `pk-01-07`; **Bangun Datar** dipecah menjadi `pk-05-02` (*Segitiga, Pythagoras & Kesebangunan*) dan `pk-05-05` (*Segi Empat, Lingkaran & Luas Arsiran*); **Data Berkelompok** resmi di `pk-04-01`; `pk-06-02` (*Trigonometri Segitiga Siku-Siku*) dinaikkan ke `[INTI]`.
2. **Konsolidasi Modul Tumpang Tindih (9 Legacy `MERGED` di `data/curriculum_map.json`):**
   - **PPU (13 aktif):** `ppu-01-04` → `ppu-01-03`, `ppu-02-04` → `ppu-02-03`, `ppu-04-02` → `ppu-04-01`.
   - **LIP/LBI (10 aktif):** `lbi-01-02` → `lbi-01-01` (Fakta & Verifikasi B/S), `lbi-03-02` → `lbi-03-01` (Prosa & Puisi `[PENGAYAAN]`). Bab 1 fokus teknik bedah wacana; Bab 2 fokus anatomi genre (Saintek, Soshum, Ulasan, Sastra) + glosarium mikro 8–10 istilah tanpa mengulang teori Bab 1.
   - **LBE (8 aktif):** `lbe-03-05` → `lbe-01-01`, `lbe-03-02` → `lbe-01-02`, `lbe-03-03` → `lbe-01-03`, `lbe-02-02` → `lbe-02-01` (+ *Hedging/Inversion* & *Passage-Thread Hybrid*).
3. **Pemilik Tunggal (*Single Owner Rule*):**
   - Penggabungan/pemisahan kalimat dipusatkan di `pbm-04-02` (dicabut dari `ppu-03-02`); pengurutan kalimat acak di `pbm-04-04` (dicabut dari `ppu-04-01`); pencerminan di `pk-06-01` (dicabut dari `pk-05-04`); sabuk katrol & roda berputar di `pm-03-02` (dicabut dari `pm-03-01`); *Piecewise Sequence* di `pm-02-04`; peluang satu langkah PU di `pu-03-03`.

## 3. Standar Konten v2 (Mobile-First 360px & 6 Pola Terdiferensiasi)

Referensi struktur JSON aktif: [schema_materi_reference.txt](schema_materi_reference.txt). Referensi UI anti-slop (token warna `#0B1120`, larangan kebocoran teks internal/badge soup di indeks & preview 360px): [DESIGN.md](../DESIGN.md). SSOT penugasan `pola`, `modifiers`, `catatan_tambalan`, `klaster_format`, `peran_sampel`, `patokan_rujukan`, dan `sampel_prioritas` untuk seluruh 106 modul dikunci di `data/tracker_revisi.json` (dibaca oleh `scripts/build_preview.py` **dan** `scripts/validate_content.py`). Rincian pembagian **18 Patokan Klaster + 10 Modul Unik 1-of-1 + 71 Modul Kloning Identik** dikunci di [PETA_SAMPEL_IDENTIK.md](PETA_SAMPEL_IDENTIK.md).

**Prinsip Utama:** Dilarang memaksa 1 cetakan tabel 3 kolom untuk semua pola. Lebar baca efektif layar HP `360px` adalah `~312px`; seluruh pola wajib tampil tanpa teks terpotong dan tanpa tumpang tindih antar-zona.

### Struktur 3 Zona (Kontrak Bersama)
1. **Zona 1 — Pemantik & Peta Cepat Pola**
   - *Pemantik Cepat* (`exam_hook`): 1 skenario singkat, opsi cepat, jawaban, dan penjelasan kilat.
   - *Pengantar Singkat* (`konsep_inti_markdown`): maks **2–3 kalimat (≤ 320 karakter)**, selalu dirender di atas kartu garis besar, **dilarang** menyalin isi `tabel_garis_besar` atau memuat tabel markdown.
   - *Gambaran Garis Besar* (`tabel_garis_besar`): data kanonik `baris[]` memakai key **`nama_pola`**, `simbol?`, **`contoh`**, **`cara_baca`**, **`aturan_salah`**, `contoh_salah` (maks `180` karakter/sel). **Dilarang keras** memakai `kolom_1`/`kolom_2`/`kolom_3` di dalam `baris[]` (hanya untuk `label_kolom`). Dirender sebagai **kartu bertumpuk adaptif sesuai pola** (bukan `<table>` 3 kolom sempit!).
   - *Radar Jebakan UTBK* (`radar_jebakan_utbk`): 2–3 poin tajam non-repetitif.
   - *Laci Referensi Opsional* (`detail_materi_lengkap` dengan `buka_default: false` di seluruh kelompok): **khusus** modul bermodifier `TABEL_LACI`.
2. **Zona 2 — Variasi Inti (1 Deret Progresif)**
   - Seluruh item `zona_2_variasi_inti` wajib memakai `"kategori_variasi": "Variasi"` dalam **1 deret progresif** (`V1` fondasi rawan salah → `Vn` paling tricky). Nol `"Umum"`, nol `"Inti"/"Pengayaan"`, nol padding, anti-repetisi.
   - Setiap variasi wajib memuat **`tebak_cepat`** lengkap: `pertanyaan` (1 kalimat instruksi tegas sebelum opsi), `opsi` (tepat 3 opsi, kunci acak), `jawaban_benar_index` (`0`/`1`/`2`), dan `penjelasan_kilat` (1–2 kalimat alasan cepat). Jangan menempel pertanyaan hanya di akhir `stimulus_mini`.
   - Pembahasan variasi disembunyikan default di preview (buka lewat tombol *"Lihat Jawaban & Bedah Pola"* atau ketuk opsi).
   - Tutup dengan **Ringkasan Kontras Cepat**: 3 pasang kontras minimal berlabel jelas (`ringkasan_kontras_cepat_markdown`).
3. **Zona 3 — Uji Pemahaman (Tepat 3 Soal Sulit)**
   - Kunci acak, panjang opsi seimbang, qualifier seimbang, nama tokoh unik per soal, **`menguji_variasi_ke` wajib array integer** (`number[]`, bukan `int`).
   - Enum `tipe_soal_utbk` kanonik & aturan `opsi_jawaban`:
     - **`PG_5`**, **`KECUKUPAN_DATA`**, **`PERNYATAAN_1234`**, **`BENAR_SALAH_TABEL`**: tepat **5 opsi A–E** (`kunci_jawaban`: `A`–`E`). Untuk `BENAR_SALAH_TABEL`, sertakan `pernyataan_bs[]` agar di HP 360px dirender sebagai *stacked statement cards* (bukan tabel `[ ] | [ ]`).
     - **`KUANTITAS_PQ`**: tepat **4 opsi A–D tanpa Opsi E** (`kunci_jawaban`: `A`–`D`).
     - **`ISIAN_SINGKAT`**: **`[]` kosong** (`kunci_jawaban` angka/kata singkat non-kosong; opsional `petunjuk_format_isian`).
   - Pembahasan (`bedah_cepat_markdown`) wajib mengulas seluruh **4 pengecoh** satu per satu (atau alasan jawaban unik + jebakan hitung untuk `ISIAN_SINGKAT`). **Jangan** mengawali `bedah_cepat_markdown` dengan `**Kunci: X.**` karena preview sudah mencetak header kunci jawaban.

### Spesifikasi 6 Pola Inti (Struktur + Tampilan 360px)
- **T1A (Logika & Sintaksis Mekanis):** *Stacked Rule Card* (header `nama_pola` + chip `simbol`, kotak `contoh`, blok *Cara Baca* vs *Dilanggar Jika*), `tebak_cepat` lengkap, 3 pasang kontras.
- **T1B (Kaidah & Katalog Padat):** Zona 1 berisi 4–5 *Prinsip Uji Fatal* (ringkas, bukan katalog). Zona 2 memakai **`kontras_salah_benar[]`** (*Stacked Diff Card*: kotak merah `✗ Salah` → kotak hijau `✓ Benar` + tag 1 unsur berubah). Katalog lengkap masuk laci `TABEL_LACI` tanpa mengulang contoh Zona 1/Zona 2.
- **T2A (Algoritmik & Kuantitatif / PK & PU-03):** Gunakan **`mode_belajar: "hitungan_padat"`** (patokan `pk-01-01`, jangan pakai template bahasa `tabel_garis_besar` + `tebak_cepat` di awal tab!):
  - Atas halaman hanya **Orientasi Ringkas** (`exam_hook`, pengantar 2 kalimat, **Peta Topik** klik-langsung ke `V1..Vn`, dan guardrail umum; `tabel_garis_besar: null`). Laci *Kartu Rumus Cepat H-7* (`detail_materi_lengkap`, `buka_default: false`) ditaruh di paling bawah setelah latihan.
  - Setiap tab `V1..Vn` memuat 4 langkah berurutan: **(1) `inti_aturan`** (rumus bersih + syarat wajib + contoh mini + *salah umum* tepat di bawah rumus) → **(2) `contoh_dasar`** (*worked example* vertikal, 1 baris = 1 langkah + alasan mikro) → **(3) `contoh_utbk`** (variasi ujian + `jalur_taktis` bersyarat) → **(4) `cek_cepat`** (latihan mikro 3 opsi di akhir tab, kunci tersembunyi). Modul bermodifier `VISUAL_BERAT` menyertakan SVG `360px` sebelum langkah.
  - Uji Campuran (Zona 3) tetap merotasi **≥ 2 format soal**: khusus **PK** merotasi `PG_5`, `KUANTITAS_PQ`, `KECUKUPAN_DATA`, `PERNYATAAN_1234`, `ISIAN_SINGKAT`; khusus **PU (`pu-03-*`)** **dilarang** memakai `KUANTITAS_PQ`/`KECUKUPAN_DATA` (rotasi cukup `PG_5` + `ISIAN_SINGKAT`/`BENAR_SALAH_TABEL`).
- **T2B (Simulasi, Grid, & Dekoding):** Tanpa teori panjang (`konsep_inti` ≤ 2 baris aturan main). Gunakan **`trace_table`** (*Safe-Scroll Trace Table / Slot Grid* dengan kolom 1 *sticky* + indikator geser otomatis) + algoritma dekoding 3 langkah + 1 jebakan *backtracking*. Diagram alir wajib **SVG `360px`** (dilarang Mermaid).
- **T3 (Pemodelan Cerita & Data / PM, `pu-03-05`, `lbi-02-04`):** `tabel_garis_besar` sebagai **Peta Translasi** (*Frasa → Model → Jebakan Satuan*). Zona 2: **1 variasi = 1 kasus nyata mandiri** dengan *4-Step Case Timeline* (*1. Data Kunci → 2. Model → 3. Hitung Vertikal → 4. Cek Kewajaran & Pembulatan Praktis*). Zona 3 wajib minimal **1 soal `ISIAN_SINGKAT`** (pengecualian khusus **`lbi-02-04` (`U10`)**: fokus verifikasi bacaan infografik dengan `BENAR_SALAH_TABEL`/`PG_5` berbasis grafik, tanpa dipaksa pembulatan hitungan PM).
- **T4 (Playbook Wacana & Pengecoh):** Teori maks 1 kotak 3–4 baris + `tabel_garis_besar` 3–4 pola pengecoh. **~80% isi** berupa bedah bukti teks langsung (`stimulus_utama_bersama` berlabel `[P1]`, `[P2]`, ... wajib untuk LBI/LBE), **Drawer Wacana** dapat dibuka dari setiap V1–Vn & Soal Z3, **`bukti_teks`** (*X-Ray Bukti*: paragraf + kutipan → parafrasa benar), dan autopsi 4 pengecoh.

### 3 Modifier Lintas Pola
- **`TABEL_LACI`:** Wajib mengisi `detail_materi_lengkap` dengan `"buka_default": false` di semua kelompok. Batas kepadatan: **maks 4 kelompok × 5 butir** (khusus Glosarium Mikro LBI/LBE: **8–10 istilah** dalam 1–2 kelompok), ≤ 180 karakter/field, **dilarang menduplikasi contoh** Zona 1 atau Zona 2.
- **`VISUAL_BERAT`:** Wajib `<svg>` valid (XML 1 baris, kutip tunggal `'`, **`viewBox='0 0 360 H'`** dengan `H <= 260`, **`font-size >= 11px`** / min `9.5px` khusus tick sumbu, palet dark mode `#0B1120`). **Dilarang Mermaid.** **Aturan Anti-Spoiler Zona 3:** SVG di Zona 3 HANYA menampilkan data yang diketahui soal (dilarang garis bantu solusi, arsiran jawaban, atau angka hasil hitung).
- **`BILINGUAL_EN`:** Stimulus, `stimulus_utama_bersama`, pertanyaan, opsi, dan kutipan X-Ray berbahasa Inggris autentik UTBK; `tabel_garis_besar`, `bedah_pola_markdown`, `penjelasan_kilat`, dan autopsi 4 pengecoh berbahasa Indonesia ringkas.

### Standar Bahasa & Teknis
- Bahasa alami seperti tutor SMA, bebas basa-basi, label AI, & jargon linguistik kampus (*alomorf, ekasuku, afiks leksikal, verba transitif/intransitif, kausatif, benefaktif, diatesis, kopula, endosentris/eksosentris, dwipurwa, sinestesia*).
- **Daftar hitam frasa/label & kebocoran internal** (menjadi `ERROR` pada status `revisi_gemini+`): *aturan emas*, *kunci emas*, *mari kita bedah*, *cara berpikir tutor*, *data simulasi*, `prasyarat:`, `(Merge <kode>)`, `(gabungan <kode>)`, `Zona 1/2/3`, dan `Pola T1..T4` (termasuk di UI preview).
- **Anti-Kloning Z2 → Z3 & Anti-Redundansi:** Zona 3 wajib menguji transfer dengan angka/skenario/kosakata baru (tidak menyalin Zona 2); `radar_jebakan_utbk`, `detail_materi_lengkap`, dan `ringkasan_kontras_cepat_markdown` tidak boleh menduplikasi contoh blok lain. Rincian lengkap dicatat di [DAFTAR_ERROR_MATERI.md](DAFTAR_ERROR_MATERI.md).
- Judul variasi singkat, jelas, tanpa rumus ganda atau tag internal.
- Nama tokoh unik per nomor soal; isolasi cakupan ketat.
- LaTeX di JSON wajib **double backslash** (`\\frac`, `\\sqrt`, `\\neq`, `\\times`) dan koma desimal di dalam `$...$` memakai `{,}` (contoh: `$2{,}5$`).
- Dilarang menaruh format miring (`*...*`) di dalam cetak tebal (`**...**`) atau pola `***...**...*`.
- Header preview HP memakai kontrol ukuran teks **`A- | A | A+`** tanpa persentase dekoratif `%`.

## 4. Protokol Kerja Baku `@Utbk-Mcp` & Alur HP

> **Kunci Fase Aktif (Fokus Pola Materi Dasar):** Pekerjaan ke depan **HANYA** menggarap **28 sampel pola dasar** (`sampel_prioritas: true`: 18 `patokan_klaster` + 10 `unik_manual` di [PETA_SAMPEL_IDENTIK.md](PETA_SAMPEL_IDENTIK.md)). Seluruh 74 modul `kloning_patokan` dan 9 `merged` **ditahan & disembunyikan** dari preview deploy (`scripts/build_preview.py --all` default mode Pola Dasar; `--full` baru dibuka setelah fase review pola dasar selesai).

### Protokol Kerja Baku `@Utbk-Mcp`
1. **Cek Gate Fase Aktif & baca acuan hemat token:** baca [PROMPT_POLA.md](PROMPT_POLA.md) + panggil `repo_read(action: "context", kode: ...)`. Pastikan `sampel_prioritas: true` selama fase review pola dasar aktif (jangan garap modul `kloning_patokan` kecuali user secara eksplisit membuka fase produksi massal).
2. **Kloning format 100% identik (hanya setelah fase produksi massal dibuka):** untuk `peran_sampel: "kloning_patokan"`, baca `content/{subtes}/{patokan_rujukan}.json` yang sudah `cek_hp`/`final` dan tiru 100% struktur key, komponen UI, jenis visual/tabel, serta rotasi tipe soalnya dengan substansi/angka/konteks baru.
3. **Rancang singkat / eksekusi langsung:** tampilkan ringkasan rancangan singkat jika user meminta konfirmasi, atau langsung tulis bila user meminta eksekusi langsung.
4. **Tulis & perbarui status dalam 1 commit atomik:** gunakan `repo_write` untuk sekaligus menulis `content/{subtes}/{kode}.json` dan memperbarui status di `data/tracker_revisi.json` menjadi `revisi_gemini` (`last_editor: "gemini-mcp"`).

### Alur Lanjutan di Antigravity Cloud HP & Auto-Deploy Preview
1. `git pull --rebase`
2. Validasi: `python3 scripts/validate_content.py --all` (atau `--changed` / `--file <path>`).
3. Build preview 360px: `python3 scripts/build_preview.py --all` (otomatis dijalankan juga oleh Cloudflare Pages; default hanya merender & menampilkan **28 sampel pola dasar**, menyembunyikan 78 modul kloning/merged, serta menulis `preview/_headers` `noindex, nofollow` & `no-cache`).
4. Cek tampilan di layar HP `360px` → ubah status ke `validasi_ag` → `cek_hp` → `final`.
5. **Rilis ke web utama**: hanya manual/terkontrol untuk file berstatus `final`.

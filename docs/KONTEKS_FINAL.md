# KONTEKS FINAL — Single Source of Truth

Dokumen ini mengunci seluruh keputusan final kurikulum, standar konten, dan alur kerja di repo `spacetime0291-png/develop` (branch `main`). Seluruh pengerjaan materi UTBK dari HP lewat Gemini App (`@Utbk-Mcp`) maupun Antigravity Cloud wajib mengacu ke dokumen ini.

## 1. Arsitektur Sederhana & Aturan Keamanan

- **1 repo kerja tunggal**: `spacetime0291-png/develop` (`main`), tanpa branch tambahan.
- **Abaikan sistem lama**: tidak ada otomasi Chrome CDP port 9222, tidak ada sistem v3.3 (`bridge-*`, DAG ketat, 3-Tier, kontrak DB/CI-CD).
- **Repo produksi web utama** bersifat **read-only**. Pemindahan file ke produksi hanya dilakukan manual/terkontrol untuk modul berstatus `final`.
- **Dilarang mencetak/menyimpan secret/token/PIN** di file repo maupun log.
- **Dilarang commit file biner media** (`*.mp4`, `*.mov`, `*.wav`, `*.mp3`, `*.webp`, `*.png`) ke repo `develop`.
- **SSOT Video Final**: seluruh keputusan arsitektur & produksi video mengacu ke [KONTEKS_VIDEO_FINAL.md](KONTEKS_VIDEO_FINAL.md). Folder `web_player/` adalah **LEGACY** dan dilarang dihidupkan kembali.
- **Rangkuman & drilling**: rangkuman dibuat ulang belakangan; bank soal drilling tetap memakai data lama yang disesuaikan seperlunya.

## 2. Kurikulum Acuan (106 Sub-bab + 3 Tambalan Terarah)

Sumber dasar: [final_silabus_106.md](final_silabus_106.md) (7 subtes, 106 sub-bab, 469 variasi), ditambah **3 Tambalan Terarah**:

1. **LBI → LIP (SNPMB 2027, 2 fokus Saintek/Soshum)**
   - Gabung `lbi-03-01` + `lbi-03-02` menjadi 1 modul `[PENGAYAAN]` + puisi.
   - Modul Saintek/Soshum fokus pada glosarium mikro 8–10 istilah + bedah wacana.
2. **LBE 12 → 8 sub-bab**
   - Gabung pasangan berikut:
     - `lbe-01-01` + `lbe-03-05`
     - `lbe-01-02` + `lbe-03-02`
     - `lbe-01-03` + `lbe-03-03`
     - `lbe-02-01` + `lbe-02-02`
3. **PPU & celah variasi kecil**
   - Gabung `ppu-01-03` + `ppu-01-04` dan `ppu-04-01` + `ppu-04-02`.
   - Tambahkan **K-T-S-P** di `pbm-01-03`.
   - Sisipkan **Logaritma Dasar** di `pk-01-02`.
   - Sisipkan **Data Berkelompok** di `pk-04-01`.
   - Tambahkan **Singkatan/Elipsis** di PBM.
   - Tambahkan **Hedging/Inversion** & **Passage-Thread Hybrid** di LBE.
   - Tambahkan **Piecewise Sequence** & **Roda Berputar** di PM.

## 3. Standar Konten (Patokan Revisi `pu-02-01..05`)

Referensi struktur JSON aktif: [schema_materi_reference.txt](schema_materi_reference.txt) dan contoh aktual `content/pu/pu-02-01.json` s.d. `content/pu/pu-02-05.json`.

### Struktur 3 Zona
1. **Zona 1 — Pemantik & Gambaran Garis Besar**
   - *Pemantik Cepat* (`exam_hook`): 1 skenario singkat, opsi cepat, jawaban, dan penjelasan kilat.
   - Tabel *Gambaran Garis Besar* 3 kolom (`tabel_garis_besar`):
     - Kolom 1: sel 2 baris (baris 1: nama pola + simbol; baris 2: contoh kalimat utuh).
     - Kolom 2: cara baca singkat.
     - Kolom 3 (`Dilanggar Jika`): sel 2 baris (baris 1: aturan salah; baris 2: contoh salah singkat).
   - *Radar Jebakan UTBK*: poin ringkas jebakan paling sering muncul.
   - Laci referensi opsional (`detail_materi_lengkap` dengan `buka_default: false` pada semua kelompok) khusus bila modul memakai modifier `TABEL_LACI`.
2. **Zona 2 — Variasi Inti**
   - Seluruh item `zona_2_variasi_inti` wajib memakai `"kategori_variasi": "Variasi"` dalam **1 deret progresif** (V1 fondasi rawan salah → V terakhir paling tricky).
   - Jumlah variasi objektif sesuai kebutuhan UTBK (**nol padding**, **anti-repetisi**, jangan dipaksa harus 10).
   - Pembahasan variasi **disembunyikan secara default** di tampilan preview (tampilkan stimulus + pertanyaan dulu, lalu buka lewat tombol *"Lihat Jawaban & Bedah Pola"*).
   - Tutup dengan **Ringkasan Kontras Cepat**: 3 pasang kontras minimal berlabel jelas (`ringkasan_kontras_cepat_markdown`).
3. **Zona 3 — Uji Pemahaman**
   - Tepat **3 Soal Sulit** (kunci acak, panjang opsi seimbang, qualifier seimbang).
   - Format `opsi_jawaban` mengikuti tipe soal: **5 opsi A–E** (`PG_5`, `Kecukupan Data`, `Pernyataan 1-2-3-4`), **4 opsi A–D** tanpa Opsi E (`Kuantitas P vs Q`), atau **`[]` kosong** (`Isian Singkat`).
   - Pembahasan wajib mengulas seluruh **4 pengecoh** satu per satu (atau alasan jawaban unik untuk `Isian Singkat` beserta jebakan hitung paling umum).

### Standar Bahasa & Penyajian
- Bahasa alami seperti tutor SMA, bebas basa-basi & label AI.
- **Daftar hitam frasa/label**: *aturan emas*, *kunci emas*, *mari kita bedah*, *cara berpikir tutor*, *data simulasi*, dan kebocoran tag internal (`prasyarat:`).
- Judul variasi singkat, jelas, tanpa rumus ganda atau tag internal.
- Nama tokoh unik per nomor soal.
- Isolasi cakupan ketat (tidak mencampur materi di luar sub-bab).
- Langkah hitungan vertikal: **1 baris = 1 langkah**.
- LaTeX di JSON wajib **double backslash** (`\\frac`, `\\sqrt`, `\\neq`) dan koma desimal di dalam `$...$` memakai `{,}` (contoh: `$2{,}5$`).
- Blok `<svg>...</svg>` wajib XML valid dan memiliki `viewBox`. Jangan pernah meninggalkan placeholder `[SVG_STRIPPED:` atau `[SVG_TERLAMPIR:`.
- Hindari menempatkan format miring (`*...*`) di dalam cetak tebal (`**...**`) pada markdown agar parser HTML tidak menampilkan tanda `**` mentah.

### Sistem 6 Pola Inti + 3 Modifier Lintas Subtes

Pemetaan eksak `pola`, `modifiers`, dan `sampel_prioritas` untuk seluruh 106 modul dikunci di `data/tracker_revisi.json`.

#### 6 Pola Inti
- **T1A (Logika & Sintaksis Mekanis):** Patokan `pu-02-01..04`. `tabel_garis_besar` 3 kolom (sel 2 baris), `tebak_cepat` (3 opsi, kunci acak), `ringkasan_kontras_cepat_markdown` (3 pasang kontras).
- **T1B (Kaidah & Katalog Padat):** `tabel_garis_besar` ringkas 4–5 prinsip uji fatal + pasangan kontras *Salah → Benar* (ubah 1 unsur) di Zona 2 + katalog aturan lengkap masuk ke laci `detail_materi_lengkap` (`buka_default: false`).
- **T2A (Algoritmik & Kuantitatif):** Hitungan vertikal **1 baris = 1 langkah** dengan alasan singkat, Jalur Taktis hanya jika sah untuk semua kasus tepi, dan Zona 3 wajib merotasi format soal PK (PG 5 opsi, `Kuantitas P vs Q` tepat 4 opsi A–D tanpa Opsi E, `Kecukupan Data` 5 opsi baku, `Pernyataan 1-2-3-4`, atau `Isian Singkat`).
- **T2B (Simulasi, Grid, & Dekoding):** Patokan `pu-02-05`. Tanpa teori panjang; langsung aturan main + *Trace Table / Slot Grid / Algoritma Dekoding 3 Langkah* + 1 jebakan *backtracking*.
- **T3 (Pemodelan Cerita & Data):** `tabel_garis_besar` sebagai Peta Translasi (Frasa → Model → Jebakan Satuan). Zona 2: **1 variasi = 1 kasus nyata mandiri** dengan alur 4 langkah (*Data Kunci → Model → Hitung Vertikal → Cek Kewajaran & Pembulatan Praktis*). Zona 3 wajib menyertakan minimal 1 soal `Isian Singkat`.
- **T4 (Playbook Wacana & Pengecoh):** Teori maks 1 kotak 3–4 baris + `tabel_garis_besar` 3–4 pola pengecoh; **~80% isi** berupa bedah bukti teks langsung (`stimulus_utama_bersama`) dan autopsi 4 pengecoh.

#### 3 Modifier Lintas Pola
- **`TABEL_LACI`:** Wajib mengisi `detail_materi_lengkap` dengan `"buka_default": false` di semua kelompok (katalog imbuhan/EYD V/K-T-S-P/rumus/Glosarium Mikro 8–10 istilah).
- **`VISUAL_BERAT`:** Wajib `<svg>` valid (XML 1 baris, kutip tunggal `'`, `viewBox` 360px, palet dark mode `#0B1120`) di Zona 1 dan variasi visual Zona 2. **Aturan Anti-Spoiler Zona 3:** SVG di Zona 3 HANYA menampilkan data yang diketahui soal (dilarang menampilkan garis bantu, arsiran jawaban, atau angka hasil hitung).
- **`BILINGUAL_EN`:** Stimulus, pertanyaan, dan opsi berbahasa Inggris autentik UTBK; `tabel_garis_besar`, `bedah_pola_markdown`, dan autopsi pengecoh berbahasa Indonesia ringkas.

## 4. Protokol Kerja Baku `@Utbk-Mcp` & Alur HP

### Protokol Kerja Baku `@Utbk-Mcp` (Produksi / Revisi Materi)
1. **Baca acuan hemat token:** baca `docs/PROMPT_POLA.md` (kartu eksekusi ringkas 6 pola + 3 modifier) + panggil `get_module_context(kode)` untuk mengambil entri `tracker_revisi.json`, cuplikan silabus, dan draf lama dalam **1 panggilan**. (Rujuk `docs/KONTEKS_FINAL.md` atau 1 file patokan terdekat di `content/` hanya bila perlu cek detail tambahan.)
2. **Rancang singkat / eksekusi langsung:** tampilkan ringkasan rancangan singkat (struktur Zona 1, daftar V1–Vn, rencana laci/SVG, 3 format soal Zona 3) jika user meminta konfirmasi, atau langsung tulis bila user meminta eksekusi langsung.
3. **Tulis & perbarui status dalam 1 commit atomik:** gunakan `multi_patch` untuk sekaligus menulis `content/{subtes}/{kode}.json` (atau patch parsial) dan memperbarui status di `data/tracker_revisi.json` menjadi `revisi_gemini` (`last_editor: "gemini-mcp"`).

### Alur Lanjutan di Antigravity Cloud HP
1. **Validasi & Preview 360px:**
   - `git pull --rebase`
   - Validasi: `python3 scripts/validate_content.py --all` (atau `--changed` / `--file`).
   - Build preview 360px: `python3 scripts/build_preview.py --file <path>` (atau `--all`).
   - Cek tampilan di layar HP -> ubah status ke `cek_hp` lalu `final`.
2. **Rilis ke web utama**: hanya manual/terkontrol untuk file berstatus `final`.

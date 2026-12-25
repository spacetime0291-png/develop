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

## 3. Standar Konten (Patokan Revisi `pu-02-01` & `pu-02-02`)

Referensi struktur JSON aktif: [schema_materi_reference.txt](schema_materi_reference.txt) dan contoh aktual `content/pu/pu-02-01.json` serta `content/pu/pu-02-02.json`.

### Struktur 3 Zona
1. **Zona 1 — Pemantik & Gambaran Garis Besar**
   - *Pemantik Cepat* (`exam_hook`): 1 skenario singkat, opsi cepat, jawaban, dan penjelasan kilat.
   - Tabel *Gambaran Garis Besar* 3 kolom (`tabel_garis_besar`):
     - Kolom 1: sel 2 baris (baris 1: nama pola + simbol; baris 2: contoh kalimat utuh).
     - Kolom 2: cara baca singkat.
     - Kolom 3 (`Dilanggar Jika`): sel 2 baris (baris 1: aturan salah; baris 2: contoh salah singkat).
   - *Radar Jebakan UTBK*: poin ringkas jebakan paling sering muncul.
2. **Zona 2 — Variasi Inti**
   - Navigasi tab variasi ringkas **2 baris**:
     - `Bagian 1 • Umum` (mis. `V1–V5`)
     - `Bagian 2 • Sulit` (hanya jika relevan, mis. `V6–V10`).
   - Jumlah variasi fleksibel mengikuti silabus (jangan dipaksa harus 10).
   - Pembahasan variasi **disembunyikan secara default** di tampilan preview (tampilkan stimulus + pertanyaan dulu, lalu buka lewat tombol *"Lihat Jawaban & Bedah Pola"*).
   - Tutup dengan **Ringkasan Kontras Cepat**: 3 pasang kontras minimal berlabel jelas (`ringkasan_kontras_cepat_markdown`).
3. **Zona 3 — Uji Pemahaman**
   - Tepat **3 Soal Sulit** (5 opsi A–E, kunci acak, panjang opsi seimbang, qualifier seimbang).
   - Pembahasan wajib mengulas seluruh **4 pengecoh** satu per satu.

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

### Adaptasi Lintas Subtes
- **PU & PPU (non-wacana)**: pakai format `pu-02-01` / `pu-02-02` secara langsung.
- **PBM / PK**: sesuaikan tabel, langkah hitungan vertikal, dan format soal.
- **PK Visual / PM**: gunakan alur *Cerita → Model → Hitung → Cek Kewajaran*.
- **LIP / LBE**: wajib **~80% bedah wacana & pengecoh**; teori maksimal 1 kotak 3–4 baris (kecuali modul mekanika bahasa).

## 4. Alur Kerja HP (Gemini App + Antigravity Cloud)

1. **Gemini App HP (`@Utbk-Mcp`)**:
   - Baca `docs/KONTEKS_FINAL.md` + file materi target di `content/{subtes}/{kode}.json`.
   - Poles kalimat/alur secara parsial.
   - Terapkan `patch_json` / `patch_text` dengan `dry_run: true` dulu untuk memeriksa diff.
   - Jika aman, commit perubahan dan ubah status di `data/tracker_revisi.json` ke `revisi_gemini`.
2. **Antigravity Cloud HP**:
   - `git pull --rebase`
   - Validasi: `python3 scripts/validate_content.py --all` (atau `--changed` / `--file`).
   - Build preview 360px: `python3 scripts/build_preview.py --file <path>` (atau `--all`).
   - Cek tampilan di layar HP -> ubah status ke `cek_hp` lalu `final`.
3. **Rilis ke web utama**: hanya manual/terkontrol untuk file berstatus `final`.

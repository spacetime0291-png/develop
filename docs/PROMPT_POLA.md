# PROMPT POLA — Kartu Eksekusi Materi UTBK (`@Utbk-Mcp`)

Dokumen ringkas ini adalah **acuan eksekusi langsung** agar setiap utas baru `@Utbk-Mcp` cukup membaca file ini + memanggil `get_module_context(kode)`, lalu menyimpan materi + memperbarui tracker sekaligus lewat `multi_patch` (maks. 2–3 tool call per modul).

## 1. Protokol Produksi Hemat Token & Hemat Izin
1. Panggil **`get_module_context(kode)`** → ambil `pola`, `modifiers`, `catatan_tambalan`, cuplikan silabus, dan draf lama dalam 1 panggilan.
2. Ikuti spesifikasi **Pola Inti + Modifier** di bawah ini secara ketat.
3. Jika user meminta pratinjau rancangan, tampilkan ringkasan singkat (Zona 1, daftar V1–Vn, rencana laci/SVG, 3 tipe soal Zona 3) dulu. Jika user meminta eksekusi langsung, langsung simpan.
4. Panggil **`multi_patch`** 1 kali untuk sekaligus:
   - `write_file` (`overwrite: true`) ke `content/{subtes}/{kode}.json`
   - `patch_json` pada `data/tracker_revisi.json` mengubah `status` → `"revisi_gemini"`, `last_editor` → `"gemini-mcp"`, dan isi `notes` ringkas.

---

## 2. Struktur Wajib 3 Zona (Berlaku untuk Semua Pola)
- **Root JSON:** `kode_subbab`, `subtes` (`PU`/`PPU`/`PBM`/`PK`/`LBI`/`LBE`/`PM`), `bab`, `judul_subbab`, `klasifikasi_materi` (`INTI`/`PENGAYAAN`), `zona_1_peta_taktis`, `zona_2_variasi_inti`, `ringkasan_kontras_cepat_markdown`, `zona_3_uji_pemahaman`.
- **Zona 1 (`zona_1_peta_taktis`):**
  - `estimasi_menit_baca`, `frekuensi_utbk`, `exam_hook` (1 skenario singkat, `opsi_cepat` 2–3 opsi, `jawaban_benar_index`, `penjelasan_kilat`).
  - `tabel_garis_besar` 3 kolom (`kolom_1`: pola + simbol + contoh utuh; `kolom_2`: cara baca/pakai singkat; `kolom_3`: aturan salah + contoh salah).
  - `konsep_inti_markdown` (singkat, 2–4 baris; jangan mengulang isi tabel).
  - `radar_jebakan_utbk` (2–3 poin tajam, non-repetitif).
- **Zona 2 (`zona_2_variasi_inti`):**
  - **1 deret progresif:** semua item WAJIB `"kategori_variasi": "Variasi"` (V1 fondasi rawan salah → V terakhir paling tricky). Nol padding, anti-repetisi, jaga isolasi sub-bab.
  - Setiap variasi memuat: `nomor_variasi`, `nama_variasi` (singkat, tanpa rumus ganda/tag internal), `kategori_variasi`, `stimulus_mini`, `tebak_cepat` (3 opsi, kunci acak), `bedah_pola_markdown`, `kunci_pembeda`.
  - Tutup dengan `ringkasan_kontras_cepat_markdown` (3 pasang kontras minimal berlabel jelas).
- **Zona 3 (`zona_3_uji_pemahaman`):**
  - Tepat **3 Soal Sulit**, nama tokoh unik per soal, kunci acak, panjang & qualifier opsi seimbang, `menguji_variasi_ke` sinkron ke nomor variasi baru.
  - Format `opsi_jawaban`: **5 opsi A–E** (`PG_5`, `Kecukupan Data`, `Pernyataan 1-2-3-4`), **4 opsi A–D** tanpa E (`Kuantitas P vs Q`), atau **`[]`** (`Isian Singkat`).
  - `bedah_cepat_markdown` wajib mengulas semua **4 pengecoh** satu per satu (atau alasan jawaban unik + jebakan hitung untuk `Isian Singkat`).

---

## 3. Spesifikasi 6 Pola Inti

| Pola | Fokus | Aturan Khusus Wajib |
| :--- | :--- | :--- |
| **`T1A`** | Logika & Sintaksis Mekanis | Patokan `pu-02-01..04`. Tabel 3 kolom (sel 2 baris), `tebak_cepat` 3 opsi, fokus kontras struktur kalimat/logika, tutup 3 pasang kontras. |
| **`T1B`** | Kaidah & Katalog Padat | `tabel_garis_besar` ringkas (4–5 prinsip uji paling fatal). Zona 2 memakai pasangan kontras *Salah → Benar* (ubah 1 unsur). Katalog aturan lengkap masuk laci `detail_materi_lengkap` (`buka_default: false`). |
| **`T2A`** | Algoritmik & Kuantitatif | Hitungan vertikal **1 baris = 1 langkah** + alasan singkat. Jalur Taktis hanya jika sah untuk semua kasus tepi. Zona 3 wajib merotasi format PK (`PG_5`, `Kuantitas P vs Q` 4 opsi A–D, `Kecukupan Data` 5 opsi baku, `Pernyataan 1-2-3-4`, `Isian Singkat`). |
| **`T2B`** | Simulasi, Grid, & Dekoding | Patokan `pu-02-05`. Tanpa teori panjang; langsung aturan main + *Trace Table / Slot Grid / Algoritma Dekoding 3 Langkah* + minimal 1 jebakan *backtracking*. |
| **`T3`** | Pemodelan Cerita & Data | `tabel_garis_besar` sebagai Peta Translasi (Frasa → Model → Jebakan Satuan). Zona 2: **1 variasi = 1 kasus nyata mandiri** dengan alur 4 langkah (*Data Kunci → Model → Hitung Vertikal → Cek Kewajaran & Pembulatan*). Zona 3 wajib minimal **1 soal `Isian Singkat`**. |
| **`T4`** | Playbook Wacana & Pengecoh | Teori maks 1 kotak 3–4 baris + `tabel_garis_besar` 3–4 pola pengecoh. **~80% isi** berupa bedah bukti teks langsung (`stimulus_utama_bersama` untuk LBI/LBE) dan autopsi 4 pengecoh. |

---

## 4. Spesifikasi 3 Modifier Lintas Pola
- **`TABEL_LACI`**: Wajib mengisi `zona_1_peta_taktis.detail_materi_lengkap` dengan `"buka_default": false` pada **semua** kelompok (katalog imbuhan/EYD V/K-T-S-P/rumus/Glosarium Mikro 8–10 istilah). `tabel_garis_besar` tetap diisi versi ringkasnya di atas laci.
- **`VISUAL_BERAT`**: Wajib `<svg>` XML 1 baris, kutip tunggal `'`, `viewBox='0 0 360 ...'`, palet dark mode `#0B1120`, teks terbaca di 360px. JANGAN pakai Mermaid (belum dirender oleh `build_preview.py`). **Anti-Spoiler Zona 3:** SVG di Zona 3 HANYA menampilkan data yang diketahui soal (tanpa garis bantu, arsiran jawaban, atau angka hasil hitung).
- **`BILINGUAL_EN`**: Stimulus, pertanyaan, dan opsi berbahasa Inggris autentik UTBK; `tabel_garis_besar`, `bedah_pola_markdown`, dan autopsi pengecoh berbahasa Indonesia ringkas.

---

## 5. Checklist Anti-Error Teknis (Wajib Cek Sebelum `multi_patch`)
- **Bahasa tutor SMA alami:** dilarang frasa *aturan emas*, *kunci emas*, *mari kita bedah*, *cara berpikir tutor*, *data simulasi*, atau tag `prasyarat:`.
- **LaTeX JSON:** wajib double backslash (`\\frac`, `\\sqrt`, `\\neq`, `\\times`) dan koma desimal `{,}` di dalam `$...$` (contoh: `$2{,}5$`).
- **Markdown aman:** dilarang menaruh miring `*...*` di dalam tebal `**...**`.
- **SVG bersih:** pastikan XML valid, punya `viewBox`, dan tidak pernah meninggalkan placeholder strip SVG.

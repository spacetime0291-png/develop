# Pedoman Manual-First Penulisan & Poles Materi UTBK (v2)

> Seluruh aturan final dan standar konten dikunci di [KONTEKS_FINAL.md](KONTEKS_FINAL.md) dan [PROMPT_POLA.md](PROMPT_POLA.md). Dokumen ini merangkum panduan praktis saat memoles materi lewat `@Utbk-Mcp` atau Antigravity Cloud.

## 3 Fokus Utama Poles Materi

1. **Bahasa Alami seperti Tutor**
   - Kalimat langsung, jelas, dan mudah diikuti siswa SMA.
   - Hindari frasa/label AI (otomatis `ERROR` di validator): *aturan emas*, *kunci emas*, *mari kita bedah*, *cara berpikir tutor*, *data simulasi*, `prasyarat:`.
   - Gunakan nama tokoh unik per nomor soal dan jaga isolasi cakupan sub-bab.

2. **Alur Langkah Tidak Loncat & Terdiferensiasi per Pola**
   - Langkah hitungan ditulis vertikal (**1 baris = 1 langkah**) beserta alasan singkat.
   - Ikuti **6 Pola Inti (`T1A`, `T1B`, `T2A`, `T2B`, `T3`, `T4`) + 3 Modifier (`TABEL_LACI`, `VISUAL_BERAT`, `BILINGUAL_EN`)** sesuai `data/tracker_revisi.json`.
   - **`T1B`:** Zona 1 = 4–5 prinsip uji fatal; Zona 2 = diff *Salah → Benar* (ubah 1 unsur); laci `TABEL_LACI` = katalog referensi tanpa mengulang contoh.
   - **`T2A`:** *Visual-First* SVG `360px` + langkah hitung vertikal + rotasi ≥ 2 format soal PK di Zona 3.
   - **`T2B`:** Langsung aturan main + `trace_table` / slot grid + 1 jebakan *backtracking* (tanpa Mermaid).
   - **`T3`:** Alur 4 langkah tegas (*Data Kunci → Model → Hitung Vertikal → Cek Kewajaran & Pembulatan Praktis*) + ≥ 1 `ISIAN_SINGKAT`.
   - **`T4`:** **~80% isi** bedah bukti teks (`stimulus_utama_bersama` berlabel `[P1]`, `[P2]`, ...) + `bukti_teks` (*X-Ray Bukti*) + autopsi 4 pengecoh.

3. **Padat & Nyaman di Layar HP 360px**
   - `konsep_inti_markdown` maks 2–3 kalimat (≤ 320 karakter) dan **dilarang** menyalin isi `tabel_garis_besar`.
   - `tabel_garis_besar.baris[]` wajib memakai key kanonik **`nama_pola`, `contoh`, `cara_baca`, `aturan_salah`, `contoh_salah`** (≤ 180 karakter/sel; **dilarang** `kolom_1..3` di `baris[]`).
   - Seluruh item Zona 2 memakai `"kategori_variasi": "Variasi"` dalam **1 deret progresif** (`V1` → `Vn`) dan wajib punya **`tebak_cepat`** lengkap (`pertanyaan`, 3 `opsi`, `jawaban_benar_index`, `penjelasan_kilat`).
   - `TABEL_LACI`: maks **4 kelompok × 5 butir** (Glosarium Mikro: 8–10 istilah), seluruhnya `"buka_default": false`.
   - Zona 3 berisi tepat **3 Soal Sulit**: `menguji_variasi_ke` sebagai array `[int]`, `opsi_jawaban` ketat (`PG_5`/`KECUKUPAN_DATA`/`PERNYATAAN_1234`/`BENAR_SALAH_TABEL` = 5 opsi; `KUANTITAS_PQ` = 4 opsi A–D; `ISIAN_SINGKAT` = `[]`), dan jangan awali `bedah_cepat_markdown` dengan `**Kunci: X.**`.

## Aturan Teknis LaTeX, Markdown, & SVG di File JSON

- **Double backslash wajib**: `\\frac{a}{b}`, `\\sqrt{x}`, `\\theta`, `\\neq`, `\\times`.
- **Koma desimal**: di dalam `$...$` gunakan `{,}` (`"$2{,}5$"`, bukan `"$2,5$"`).
- **Markdown aman**: dilarang menaruh `*...*` di dalam `**...**` atau pola `***...**...*`.
- **SVG utuh & Anti-Spoiler**: XML 1 baris, kutip tunggal `'`, **`viewBox='0 0 360 H'`** (`H <= 260`), **`font-size >= 11px`** (min `9.5px` khusus tick sumbu), palet `#0B1120`. Dilarang Mermaid dan placeholder `[SVG_STRIPPED:`. Di Zona 3, SVG hanya memuat data yang diketahui soal.

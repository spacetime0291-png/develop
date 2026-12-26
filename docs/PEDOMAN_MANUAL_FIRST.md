# Pedoman Manual-First Penulisan & Poles Materi UTBK

> Seluruh aturan final dan standar konten dikunci di [KONTEKS_FINAL.md](KONTEKS_FINAL.md). Dokumen ini merangkum panduan praktis saat memoles materi lewat `@Utbk-Mcp` atau Antigravity Cloud.

## 3 Fokus Utama Poles Materi

1. **Bahasa Alami seperti Tutor**
   - Kalimat langsung, jelas, dan mudah diikuti siswa SMA.
   - Hindari frasa/label AI: *aturan emas*, *kunci emas*, *mari kita bedah*, *cara berpikir tutor*, *data simulasi*, *prasyarat:*.
   - Gunakan nama tokoh unik per nomor soal dan jaga isolasi cakupan sub-bab.

2. **Alur Langkah Tidak Loncat**
   - Setiap transisi dari soal → konsep → hitungan → kesimpulan harus punya alasan singkat yang nyambung.
   - Langkah hitungan ditulis vertikal (**1 baris = 1 langkah**).
   - Ikuti **Sistem 6 Pola Inti (`T1A`, `T1B`, `T2A`, `T2B`, `T3`, `T4`) + 3 Modifier (`TABEL_LACI`, `VISUAL_BERAT`, `BILINGUAL_EN`)** sesuai kolom `pola` dan `modifiers` di `data/tracker_revisi.json` (detail lengkap di [KONTEKS_FINAL.md](KONTEKS_FINAL.md)).
   - Untuk `T3` (PM/pemodelan cerita), gunakan alur 4 langkah: *Data Kunci → Model → Hitung Vertikal → Cek Kewajaran & Pembulatan Praktis*.
   - Untuk `T4` (LIP/LBE wacana), utamakan **~80% bedah bukti teks & autopsi pengecoh** (teori maks 1 kotak 3–4 baris).

3. **Padat & Nyaman di Layar HP 360px**
   - Paragraf pendek (2–3 kalimat).
   - Judul variasi singkat tanpa rumus ganda atau tag internal.
   - Seluruh item Zona 2 memakai `"kategori_variasi": "Variasi"` dalam **1 deret progresif** (V1 fondasi rawan salah → V terakhir paling tricky), nol padding, anti-repetisi.
   - Tabel *Gambaran Garis Besar* memakai sel 2 baris (pola + contoh; aturan salah + contoh salah); katalog lengkap masuk laci `detail_materi_lengkap` (`buka_default: false`) bila memakai modifier `TABEL_LACI`.
   - Zona 3 berisi tepat **3 Soal Sulit**: 5 opsi A–E (`PG_5`/`Kecukupan Data`/`1-2-3-4`), 4 opsi A–D (`Kuantitas P vs Q`), atau `[]` (`Isian Singkat`). Bahas seluruh 4 pengecoh pada soal beropsi.

## Aturan Teknis LaTeX & SVG di File JSON

- **Double backslash wajib**: tulis `\\frac{a}{b}`, `\\sqrt{x}`, `\\theta`, `\\neq`, `\\times`.
- **Koma desimal**: di dalam `$...$` gunakan `{,}` (contoh benar: `"$2{,}5$"`, salah: `"$2,5$"`).
- **SVG utuh & Anti-Spoiler**: selalu pertahankan `<svg>...</svg>` XML 1 baris, kutip tunggal `'`, `viewBox` 360px, palet dark mode `#0B1120`. Jangan menyimpan placeholder `[SVG_STRIPPED:` atau `[SVG_TERLAMPIR:`. Di Zona 3, SVG hanya boleh menampilkan data yang diketahui soal (tanpa garis bantu/arsiran jawaban/angka hasil hitung).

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
   - Untuk PK Visual / PM, gunakan alur *Cerita → Model → Hitung → Cek Kewajaran*.
   - Untuk LIP / LBE, utamakan **~80% bedah wacana & pengecoh** (teori maks 1 kotak 3–4 baris).

3. **Padat & Nyaman di Layar HP 360px**
   - Paragraf pendek (2–3 kalimat).
   - Judul variasi singkat tanpa rumus ganda atau tag internal.
   - Tabel *Gambaran Garis Besar* memakai sel 2 baris (pola + contoh; aturan salah + contoh salah).
   - Zona 3 berisi tepat **3 Soal Sulit** (5 opsi A–E seimbang, bahas seluruh 4 pengecoh).

## Aturan Teknis LaTeX & SVG di File JSON

- **Double backslash wajib**: tulis `\\frac{a}{b}`, `\\sqrt{x}`, `\\theta`, `\\neq`, `\\times`.
- **Koma desimal**: di dalam `$...$` gunakan `{,}` (contoh benar: `"$2{,}5$"`, salah: `"$2,5$"`).
- **SVG utuh**: selalu pertahankan `<svg>...</svg>` dengan atribut `viewBox` valid. Jangan menyimpan placeholder `[SVG_STRIPPED:` atau `[SVG_TERLAMPIR:`.

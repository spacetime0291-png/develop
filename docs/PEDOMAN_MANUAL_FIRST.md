# Pedoman Manual-First Penulisan & Poles Materi UTBK

## 3 Fokus Utama Poles Materi

1. **Bahasa Alami seperti Tutor**
   - Gunakan kalimat langsung, jelas, dan mudah diikuti siswa SMA.
   - Hindari jargon/meta-label AI atau frasa kaku seperti: *aturan emas*, *kunci emas*, *mari kita bedah*, *data simulasi*, *secara signifikan*, *dalam konteks ini*.

2. **Alur Langkah Tidak Loncat**
   - Setiap transisi dari soal -> konsep -> hitungan -> kesimpulan harus punya alasan singkat yang nyambung.
   - Jika ada substitusi atau penyederhanaan rumus, tulis langkah antaranya secara eksplisit.

3. **Padat & Nyaman di Layar HP 360px**
   - Pecah paragraf panjang menjadi blok pendek (2–3 kalimat atau poin ringkas).
   - Hindari baris rumus/tabel terlalu lebar; gunakan pecahan vertikal atau baris terpisah agar nyaman dibaca di layar `360px`–`480px`.

## Aturan LaTeX di File JSON

- **Double backslash wajib**: tulis `\\frac{a}{b}`, `\\sqrt{x}`, `\\theta`, `\\neq`, `\\times` di dalam file `.json` (bukan satu backslash).
  - Contoh benar: `"$x = \\frac{3}{4}$"`
  - Contoh salah: `"$x = \frac{3}{4}$"` (terbaca sebagai form-feed `\f` rusak)
- **Koma desimal**: selalu bungkus koma desimal di dalam rumus `$...$` dengan kurung kurawal `{,}` agar tidak dianggap pemisah daftar oleh KaTeX/LaTeX.
  - Contoh benar: `"$2{,}5$"`
  - Contoh salah: `"$2,5$"`
- **SVG utuh**: jika file punya blok `<svg ...>...</svg>`, pastikan selalu ada atribut `viewBox` dan jangan kirim placeholder `[SVG_STRIPPED:` atau `[SVG_TERLAMPIR:` saat melakukan patch.

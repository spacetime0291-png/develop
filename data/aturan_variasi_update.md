# Addendum Aturan Zona 2 — Variasi Progresif & Fokus Pola Tricky UTBK

> File ini menyimpan pembaruan aturan terbaru dari sesi revisi `@Utbk-Mcp` (karena folder `docs/` bersifat `read_only` bagi MCP). Saat menjalankan sesi Antigravity Cloud, gabungkan isi dokumen ini ke bagian **Zona 2 — Variasi Inti** di `docs/KONTEKS_FINAL.md` dan sesuaikan `scripts/build_preview.py`.

## 1. Prinsip Pemilihan Variasi (Objektif, Tajam, & Informatif untuk UTBK)

- **Jangan dipatok ke daftar/jumlah materi dasar di silabus saja**, dan **jangan dipaksakan seragam** (misalnya harus 10 variasi per sub-bab).
- **Fokus pada pola soal yang sangat informatif dan tricky di UTBK**: prioritaskan variasi yang paling sering membuat peserta keliru (contoh: jebakan negasi yang sering salah, klausa sudah negatif / ingkaran ganda, arah panah terbalik, titik batas angka tepat, pengecualian pada larangan, syarat majemuk).
- **Wajib nol padding & anti-repetisi**:
  - Setiap tab variasi harus membawa **mekanika atau jebakan baru** yang berbeda.
  - Sekadar menumpuk dua variasi yang sudah ada tanpa mekanika baru dipindahkan ke **Zona 3 (Uji Pemahaman)**, bukan dijadikan tab terpisah di Zona 2.
  - Tetap jaga **isolasi cakupan** agar tidak membocorkan kaidah milik sub-bab berikutnya.
  - Hindari konstruksi simbolik buatan yang tidak natural untuk kalimat UTBK (misalnya tanda kurung matematis di tengah kalimat berita verbal).

## 2. Format Navigasi & Urutan Kesulitan (Gabung — Tanpa Pisah Umum/Sulit)

- **Hapus pembagian dua kelompok `Bagian 1 • Umum` dan `Bagian 2 • Sulit`.**
- Gabungkan seluruh variasi dalam **1 deret tunggal** (`V1`, `V2`, `V3`, ...) dengan nilai seragam:
  - `"kategori_variasi": "Variasi"`
- **Urutkan secara progresif**: makin ke belakang nomor variasinya, makin kompleks dan tricky soalnya (V1 = fondasi paling sering menjebak → variasi terakhir = paling berlapis di sub-bab tersebut).

## 3. Catatan Teknis Renderer Preview

- Hindari menempatkan format miring (`*...*`) di dalam cetak tebal (`**...**`) pada markdown (misalnya judul pembahasan Zona 3), agar parser HTML di `scripts/build_preview.py` tidak menampilkan tanda `**` mentah.
- **Tindak lanjut di Antigravity Cloud:**
  1. Salin poin di atas ke `docs/KONTEKS_FINAL.md` (menggantikan aturan navigasi 2 baris `Bagian 1 • Umum` / `Bagian 2 • Sulit`).
  2. Sesuaikan `scripts/build_preview.py` agar tombol tab variasi tampil **1 baris ringkas** (atau wrap rapi tanpa label 2 kelompok) saat seluruh variasi memakai `kategori_variasi: "Variasi"`.
  3. Jalankan ulang validasi & build preview untuk modul patokan:
     - `python3 scripts/validate_content.py --file content/pu/pu-02-01.json`
     - `python3 scripts/validate_content.py --file content/pu/pu-02-02.json`
     - `python3 scripts/build_preview.py --file content/pu/pu-02-01.json`
     - `python3 scripts/build_preview.py --file content/pu/pu-02-02.json`

# AGENTS.md — Aturan Kerja Repo `spacetime0291-png/develop`

Repo ini adalah **Single Source of Truth** untuk penyusunan dan revisi materi UTBK dengan pendekatan **Manual-First**.

## Aturan Wajib

1. **Isolasi Repo Produksi**
   - Seluruh pengerjaan materi berlangsung di repo `spacetime0291-png/develop` (branch `main`).
   - Dilarang menyentuh, mengubah, commit, atau deploy repo produksi web.

2. **Revisi Parsial & Perlindungan SVG**
   - Dilarang melakukan *rewrite* penuh pada file `.json` atau `.md` di `content/` ketika diminta revisi parsial.
   - Terapkan patch terarah hanya pada bagian yang diminta.
   - Pertahankan blok `<svg>...</svg>` yang tidak diminta untuk diubah. Jangan pernah menyimpan placeholder `[SVG_STRIPPED:` atau `[SVG_TERLAMPIR:`.

3. **Validasi & Pelacak Status Wajib**
   - Setiap perubahan pada `content/` atau `data/` wajib diikuti validasi:
     ```bash
     python3 scripts/validate_content.py --all
     ```
   - Perbarui status modul terkait di `data/tracker_revisi.json` sesuai siklus:
     `todo` -> `revisi_gemini` -> `validasi_ag` -> `cek_hp` -> `final`.

4. **Hindari Bentrok dengan `@Utbk-Mcp`**
   - Selalu jalankan `git pull --rebase` sebelum mulai mengedit file.
   - Gunakan format pesan commit singkat:
     `[AG] <kode>: <ringkasan>`
     (Contoh: `[AG] pu-02-01: rapikan langkah penalaran dan validasi latex`)

5. **Skrip Ringan (0-token, Stdlib Only)**
   - Semua skrip di `scripts/` wajib menggunakan **Python 3 standard library saja** tanpa dependensi eksternal.
   - Jangan pernah mencetak atau menyimpan nilai secret/token ke log, file, atau commit.

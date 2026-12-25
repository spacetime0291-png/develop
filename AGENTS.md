# AGENTS.md — Aturan Kerja Repo `spacetime0291-png/develop`

Acuan utama tunggal: [docs/KONTEKS_FINAL.md](docs/KONTEKS_FINAL.md). Wajib dibaca sebelum menyusun atau merevisi materi.

## Aturan Wajib

1. **1 Repo Tunggal & Isolasi Produksi**
   - Seluruh pengerjaan berlangsung di `spacetime0291-png/develop` (branch `main`).
   - Tanpa branch tambahan, tanpa otomasi CDP port 9222, tanpa sistem lama v3.3.
   - Repo produksi web utama adalah **100% read-only**. Rilis hanya manual/terkontrol untuk file berstatus `final`.

2. **Revisi Parsial & Perlindungan SVG**
   - Gunakan patch terarah pada `content/{subtes}/{kode}.json`; dilarang *rewrite* penuh untuk revisi parsial.
   - Pertahankan `<svg>...</svg>` utuh dengan atribut `viewBox`. Jangan pernah meninggalkan `[SVG_STRIPPED:` atau `[SVG_TERLAMPIR:`.

3. **Validasi, Preview 360px, & Tracker Wajib**
   - Selalu `git pull --rebase` sebelum mengedit.
   - Validasi setiap perubahan:
     ```bash
     python3 scripts/validate_content.py --changed
     ```
     (atau `--file <path>` / `--subtes <kode>` / `--all`).
   - Build preview HTML HP 360px:
     ```bash
     python3 scripts/build_preview.py --file content/{subtes}/{kode}.json
     ```
   - Perbarui status di `data/tracker_revisi.json`:
     `todo` -> `revisi_gemini` -> `validasi_ag` -> `cek_hp` -> `final`.
   - Format commit: `[AG] <kode>: <ringkasan>`.

4. **Skrip Ringan & Keamanan**
   - Semua skrip di `scripts/` wajib **Python 3 stdlib only**.
   - Jangan pernah mencetak atau menyimpan nilai secret/token/PIN di log atau repo.

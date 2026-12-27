# AGENTS.md — Aturan Kerja Repo `spacetime0291-png/develop`

Acuan utama tunggal materi: [docs/KONTEKS_FINAL.md](docs/KONTEKS_FINAL.md) + peta fokus aktif [docs/PETA_SAMPEL_IDENTIK.md](docs/PETA_SAMPEL_IDENTIK.md) (**27 sampel dasar teks**).
Acuan utama tunggal video: [docs/KONTEKS_VIDEO_FINAL.md](docs/KONTEKS_VIDEO_FINAL.md) + peta fokus aktif [video/PETA_SAMPEL_VIDEO_IDENTIK.md](video/PETA_SAMPEL_VIDEO_IDENTIK.md) (**25 sampel dasar video**).
Wajib dibaca sebelum menyusun atau merevisi materi/naskah video. **Selama fase review pola dasar aktif, DILARANG menggarap modul/episode `kloning_patokan` sebelum fase produksi massal dibuka.**

## Aturan Wajib

1. **1 Repo Tunggal & Isolasi Produksi**
   - Seluruh pengerjaan berlangsung di `spacetime0291-png/develop` (branch `main`).
   - Tanpa branch tambahan, tanpa otomasi CDP port 9222, tanpa sistem lama v3.3.
   - Folder `web_player/` berstatus **LEGACY** dan dilarang dihidupkan kembali.
   - **Dilarang keras commit file biner media** (`*.mp4`, `*.mov`, `*.wav`, `*.mp3`, `*.webp`, `*.png`) ke repo `develop`. File biner video/audio/Remotion hanya hidup di pabrik lokal `d:\audio final`.
   - Repo produksi web utama adalah **100% read-only**. Rilis hanya manual/terkontrol untuk file berstatus `final`.

2. **Revisi Parsial & Perlindungan SVG**
   - Gunakan patch terarah pada `content/{subtes}/{kode}.json`; dilarang *rewrite* penuh untuk revisi parsial.
   - Pertahankan `<svg>...</svg>` utuh dengan atribut `viewBox`. Jangan pernah meninggalkan `[SVG_STRIPPED:` atau `[SVG_TERLAMPIR:`.

3. **Validasi, Preview 360px (Mode Pola Dasar), & Tracker Wajib**
   - **FASE AKTIF — FOKUS 27 SAMPEL POLA DASAR:** Seluruh pengerjaan materi teks saat ini **HANYA** untuk 27 modul `sampel_prioritas: true` (`18 patokan_klaster` `K01`–`K18` + `9 unik_manual` `U01`–`U09` sesuai [docs/PETA_SAMPEL_IDENTIK.md](docs/PETA_SAMPEL_IDENTIK.md)). **Dilarang** menggarap 72 modul `kloning_patokan` sebelum fase review pola dasar selesai.
   - Selalu `git pull --rebase` sebelum mengedit.
   - Validasi setiap perubahan:
     ```bash
     python3 scripts/validate_content.py --changed
     ```
     (atau `--file <path>` / `--subtes <kode>` / `--all`).
   - Build preview HTML HP 360px (auto-deploy Cloudflare Pages memakai `python3 scripts/build_preview.py --all`, output `preview/`; mode default **menyembunyikan** 79 modul non-pola-dasar & otomatis menulis `preview/_headers`; tambahkan `--full` hanya setelah review pola dasar tuntas):
     ```bash
     python3 scripts/build_preview.py --all
     ```
   - Perbarui status di `data/tracker_revisi.json`:
     `todo` -> `revisi_gemini` -> `validasi_ag` -> `cek_hp` -> `final`.
   - Format commit: `[AG] <kode>: <ringkasan>`.

4. **Skrip Ringan & Keamanan**
   - Semua skrip di `scripts/` wajib **Python 3 stdlib only**.
   - Jangan pernah mencetak atau menyimpan nilai secret/token/PIN di log atau repo.

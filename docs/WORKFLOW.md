# Alur Kerja Terpusat (Manual-First)

> Mengacu penuh pada [KONTEKS_FINAL.md](KONTEKS_FINAL.md) & [KONTEKS_VIDEO_FINAL.md](KONTEKS_VIDEO_FINAL.md). Repo `spacetime0291-png/develop` (branch `main`) adalah satu-satunya repo kerja materi & naskah video UTBK.

## Peran Tiap Folder

| Folder | Status Akses `@Utbk-Mcp` | Fungsi |
| --- | --- | --- |
| `docs/` | `writable` | `KONTEKS_FINAL.md`, `PROMPT_POLA.md`, `PETA_SAMPEL_IDENTIK.md`, silabus 106 sub-bab, referensi skema JSON. |
| `content/` | `writable` | File materi teks `content/{subtes}/{kode}.json` (106 sub-bab). |
| `video/` | `writable` | `RANCANGAN_VIDEO_V4.md`, `PROMPT_VIDEO.md`, `PETA_SAMPEL_VIDEO_IDENTIK.md`, `master_produksi_v4.csv`, `scripts/*.v4.json`, `scenes/*.scene.json`. |
| `data/` | `writable` | Pelacak status `tracker_revisi.json`. |
| `preview/` | `writable` | HTML Dark Mode 360px hasil `scripts/build_preview.py`. |
| `scripts/` | `writable` | Skrip Python stdlib (`validate_content.py`, `validate_video.py`, `build_preview.py`). |

## Workflow Simpel (Tanpa Laptop)

> **Fase Aktif:** Fokus penuh hanya pada **28 sampel pola materi dasar teks** (`sampel_prioritas: true`) dan **26 sampel dasar video** (`sampel_video_prioritas: true`). Modul `kloning_patokan` dan `merged` disembunyikan dari preview deploy sampai seluruh pola dasar selesai direview.

1. **Gemini App HP (`@Utbk-Mcp`)**
   - **Teks:** Baca `docs/PROMPT_POLA.md` + `get_module_context(kode)` (pastikan `sampel_prioritas: true`), lalu simpan `content/{subtes}/{kode}.json` + update `data/tracker_revisi.json` dalam 1× commit atomik (`multi_patch` / `repo_write`).
   - **Video:** Baca `video/PROMPT_VIDEO.md` + `video/master_produksi_v4.csv` (pastikan `sampel_video_prioritas: true` & lolos *Text-First Rule*), lalu simpan `video/scripts/{episode_id}.v4.json` + update status CSV dalam 1× commit atomik.

2. **Auto-Deploy Preview Cloudflare Pages & Antigravity Cloud HP**
   - Setiap push ke `main` langsung di-build oleh Cloudflare Pages dengan `python3 scripts/build_preview.py --all` (output: `preview/`, otomatis menulis `preview/_headers` `noindex, nofollow` & `no-cache`).
   - Mode default `--all` **hanya menampilkan 28 sampel pola dasar** dan menyembunyikan 78 modul kloning/merged. (Gunakan `--full` hanya setelah fase review pola dasar selesai.)
   - Di Antigravity Cloud HP: `git pull --rebase` → `python3 scripts/validate_content.py --all` + `python3 scripts/validate_video.py --all` → cek tampilan HP `360px` → ubah status ke `cek_hp` lalu `final`.

3. **Rilis ke Web Utama**
   - Hanya dilakukan secara manual/terkontrol untuk file berstatus `final`.

## Siklus Status `data/tracker_revisi.json`

```
todo -> revisi_gemini -> validasi_ag -> cek_hp -> final
```

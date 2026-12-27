# Alur Kerja Terpusat (Manual-First)

> Mengacu penuh pada [KONTEKS_FINAL.md](KONTEKS_FINAL.md). Repo `spacetime0291-png/develop` (branch `main`) adalah satu-satunya repo kerja materi UTBK.

## Peran Tiap Folder

| Folder | Status Akses `@Utbk-Mcp` | Fungsi |
| --- | --- | --- |
| `docs/` | `writable` | `KONTEKS_FINAL.md`, `PROMPT_POLA.md`, silabus 106 sub-bab, referensi skema JSON. |
| `content/` | `writable` | File materi `content/{subtes}/{kode}.json` (106 sub-bab). |
| `data/` | `writable` | Pelacak status `tracker_revisi.json`. |
| `preview/` | `writable` | HTML Dark Mode 360px hasil `scripts/build_preview.py`. |
| `scripts/` | `writable` | Skrip Python stdlib (`validate_content.py`, `build_preview.py`). |

## Workflow Simpel (Tanpa Laptop)

> **Fase Aktif:** Fokus penuh hanya pada **27 sampel pola materi dasar** (`sampel_prioritas: true` di [PETA_SAMPEL_IDENTIK.md](PETA_SAMPEL_IDENTIK.md)). Modul `kloning_patokan` dan `merged` disembunyikan dari preview deploy sampai seluruh pola dasar selesai direview.

1. **Gemini App HP (`@Utbk-Mcp`)**
   - Baca `docs/PROMPT_POLA.md` + panggil `get_module_context(kode)` (pastikan `sampel_prioritas: true`).
   - Tampilkan ringkasan rancangan singkat jika diminta konfirmasi, atau langsung tulis bila diminta eksekusi langsung.
   - Gunakan `multi_patch` (1× commit atomik & 1× konfirmasi) untuk sekaligus menyimpan `content/{subtes}/{kode}.json` dan memperbarui status di `data/tracker_revisi.json` ke `revisi_gemini` (`last_editor: "gemini-mcp"`).

2. **Auto-Deploy Preview Cloudflare Pages & Antigravity Cloud HP**
   - Setiap push ke `main` langsung di-build oleh Cloudflare Pages dengan `python3 scripts/build_preview.py --all` (output: `preview/`, otomatis menulis `preview/_headers` `noindex, nofollow` & `no-cache`).
   - Mode default `--all` **hanya menampilkan 27 sampel pola dasar** dan menyembunyikan 79 modul kloning/merged. (Gunakan `--full` hanya setelah fase review pola dasar selesai.)
   - Di Antigravity Cloud HP: `git pull --rebase` → `python3 scripts/validate_content.py --all` → cek tampilan HP `360px` → ubah status ke `cek_hp` lalu `final`.

3. **Rilis ke Web Utama**
   - Hanya dilakukan secara manual/terkontrol untuk file berstatus `final`.

## Siklus Status `data/tracker_revisi.json`

```
todo -> revisi_gemini -> validasi_ag -> cek_hp -> final
```

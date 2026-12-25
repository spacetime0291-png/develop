# Alur Kerja Terpusat (Manual-First)

> Mengacu penuh pada [KONTEKS_FINAL.md](KONTEKS_FINAL.md). Repo `spacetime0291-png/develop` (branch `main`) adalah satu-satunya repo kerja materi UTBK.

## Peran Tiap Folder

| Folder | Status Akses `@Utbk-Mcp` | Fungsi |
| --- | --- | --- |
| `docs/` | `read_only` | `KONTEKS_FINAL.md`, silabus 106 sub-bab, referensi skema JSON. |
| `content/` | `writable` | File materi `content/{subtes}/{kode}.json` (106 sub-bab). |
| `data/` | `writable` | Pelacak status `tracker_revisi.json`. |
| `preview/` | `read_only` | HTML Dark Mode 360px hasil `scripts/build_preview.py`. |
| `scripts/` | — | Skrip Python stdlib (`validate_content.py`, `build_preview.py`). |

## Workflow Simpel (Tanpa Laptop)

1. **Gemini App HP (`@Utbk-Mcp`)**
   - Baca `docs/KONTEKS_FINAL.md` + materi target di `content/{subtes}/{kode}.json`.
   - Poles kalimat/alur secara parsial sesuai standar `pu-02-01` & `pu-02-02`.
   - Panggil `patch_json` / `patch_text` dengan `dry_run: true` dulu.
   - Setelah sesuai, commit dan ubah status di `data/tracker_revisi.json` ke `revisi_gemini`.

2. **Antigravity Cloud HP**
   - Jalankan `git pull --rebase`.
   - Jalankan `python3 scripts/validate_content.py --all` (atau `--changed` / `--file <path>`).
   - Jalankan `python3 scripts/build_preview.py --file <path>` (atau `--all`).
   - Cek tampilan di layar HP (`360px`) → ubah status ke `cek_hp` lalu `final`.

3. **Rilis ke Web Utama**
   - Hanya dilakukan secara manual/terkontrol untuk file berstatus `final`.

## Siklus Status `data/tracker_revisi.json`

```
todo -> revisi_gemini -> validasi_ag -> cek_hp -> final
```

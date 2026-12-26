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

1. **Gemini App HP (`@Utbk-Mcp`)**
   - Baca `docs/PROMPT_POLA.md` + panggil `get_module_context(kode)` (1 panggilan untuk tracker + silabus + draf modul).
   - Tampilkan ringkasan rancangan singkat jika diminta konfirmasi, atau langsung tulis bila diminta eksekusi langsung.
   - Gunakan `multi_patch` (1× commit atomik & 1× konfirmasi) untuk sekaligus menyimpan `content/{subtes}/{kode}.json` dan memperbarui status di `data/tracker_revisi.json` ke `revisi_gemini` (`last_editor: "gemini-mcp"`).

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

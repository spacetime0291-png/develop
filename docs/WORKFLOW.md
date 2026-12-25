# Alur Kerja Terpusat (Manual-First)

Repo `spacetime0291-png/develop` (branch `main`) menjadi pusat tunggal untuk revisi materi UTBK dari HP maupun desktop.

## Peran Tiap Folder

| Folder | Status Akses `@Utbk-Mcp` | Fungsi |
| --- | --- | --- |
| `docs/` | `read_only` | Panduan kerja, pedoman penulisan, dan referensi silabus. |
| `content/` | `writable` | File materi & modul UTBK (`.json` / `.md`). |
| `data/` | `writable` | Data pelacak status (`tracker_revisi.json`) & metadata bank soal. |
| `preview/` | `read_only` | Hasil render HTML Dark Mode ramah HP (`360px`–`480px`) yang dibuat otomatis. |
| `scripts/` | — | Skrip Python stdlib untuk validasi konten dan build preview. |

## Pembagian Tugas

1. **Gemini App HP (`@Utbk-Mcp`)**
   - Poles bahasa agar alami seperti tutor.
   - Memperbaiki alur langkah penyelesaian agar tidak loncat.
   - Menerapkan patch parsial (`patch_json` / `patch_text`) langsung ke `content/` dan `data/tracker_revisi.json`.
   - Meninjau hasil di `preview/` tanpa menimpanya (`read_only`).

2. **Antigravity Cloud**
   - Menjalankan `python3 scripts/validate_content.py --all`.
   - Menjalankan `python3 scripts/build_preview.py --all` untuk membuat pratinjau HTML `360px`.
   - Sinkronisasi `git pull --rebase` -> commit `[AG] <kode>: <ringkasan>` -> `git push`.

3. **GitHub HP**
   - Edit typo cepat langsung di file jika darurat.
   - Melihat diff & melakukan rollback commit bila diperlukan.

## Siklus Status `data/tracker_revisi.json`

```
todo -> revisi_gemini -> validasi_ag -> cek_hp -> final
```

- `todo`: Modul terdaftar, belum dipoles.
- `revisi_gemini`: Sedang/selesai dipoles lewat Gemini App HP (`@Utbk-Mcp`).
- `validasi_ag`: Sudah divalidasi oleh `validate_content.py` dan preview HTML dibuat oleh Antigravity Cloud.
- `cek_hp`: Menunggu cek tampilan akhir di layar HP `360px`.
- `final`: Siap dipindahkan secara manual/terjadwal ke tahap produksi.

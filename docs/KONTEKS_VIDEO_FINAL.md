# KONTEKS VIDEO FINAL — Single Source of Truth (SkolAce)

Dokumen ini mengunci keputusan final arsitektur, format, hosting, dan pembagian kerja ekosistem **Video Pembelajaran SkolAce**. Seluruh produksi offline lokal di `d:\audio final` maupun review/edit teks melalui Gemini App HP (`@Utbk-Mcp`) wajib mengacu ke dokumen ini.

## 1. Format & Spesifikasi Video Final
- **Format FINAL**: MP4 `1280x720` `30 fps` (H.264 `+faststart`, AAC `96 kbps`) + poster `.webp`.
- **Visual**: 1 template **Remotion modular** (`remotion_web/`, 1 tema netral kontras tinggi) di `d:\audio final`; produksi massal ~135–152 episode berjalan offline lokal.
- **Audio**: **0 CTA lisan** (tanpa `assets_cta/`, tanpa ejaan `"Skoles"`). Tutup episode dengan **EndCard visual** `skolace.my.id` selama `2,0 detik`.

## 2. Hosting & Distribusi
- **Hosting utama**: **Cloudflare R2 Free Tier + Custom Domain** (`Cache-Control: immutable`, `run_worker_first: false`).
- **YouTube (`@skolace_my_id`)**: hanya jalur paralel SEO (bukan sumber streaming utama web).

## 3. Interaktivitas (Dual-Layer UI)
- Lapisan interaktif HTML/React berada di bawah `<video>` dengan dukungan:
  - Format kuis: `VERBAL_2OPT`, `PQ_4OPT`, `DS_5OPT`.
  - Navigasi: **Tab Episode Mini**.
  - Pendukung: **Companion Table**.

## 4. Arsip LEGACY (Dilarang Dilanjutkan / Dihidupkan Kembali)
Seluruh komponen berikut berstatus **LEGACY** dan diarsipkan ke `d:\audio final\_archive_legacy\`:
- `web_player/` (Vanilla JS / SVG / GSAP V5–V10).
- Render `1080p CRF 23` dan paket rasio `9:16`.
- Skrip lama: `03_post_audio.py`, `04_build_web_scene.py`, `05_qa_web_player.py`, `gen_v9_scene_cdp.py`.
- `assets_cta/` (dihapus/diarsipkan sesuai keputusan 0 CTA lisan).

## 5. Pembagian Kerja Repo `develop` vs `d:\audio final`
- **`d:\develop\video\`** (repo teks & kendali, dapat diedit via `@Utbk-Mcp`):
  - `video/master_produksi_v3.csv`
  - `video/curriculum_specs/`
  - `video/scripts/` (naskah episode `.json` / `.txt` / `.md`)
  - `video/scenes/` (`scene.json` per episode)
- **`d:\audio final\`** (pabrik video offline lokal):
  - Menyimpan seluruh file biner media (`.mp3`, `.wav`, `.mp4`, `.webp`, `.png`) dan proyek `remotion_web/`.
- **Larangan keras**: jangan pernah commit file biner media ke repo `spacetime0291-png/develop`.
- Sinkronisasi dua arah khusus file teks ringan dilakukan menggunakan `d:\audio final\scripts\sync_develop_video.py`.

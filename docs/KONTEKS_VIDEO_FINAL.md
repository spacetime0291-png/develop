# KONTEKS VIDEO FINAL — Single Source of Truth (SkolAce)

Dokumen ini mengunci keputusan final arsitektur, format, hosting, dan pembagian kerja ekosistem **Video Pembelajaran SkolAce**. Seluruh produksi offline lokal di `d:\audio final` maupun review/edit teks melalui Gemini App HP (`@Utbk-Mcp`) wajib mengacu ke dokumen ini.

## 1. Format & Spesifikasi Video Final
- **Format FINAL**: MP4 `1280x720` `30 fps` (H.264 `+faststart`, AAC `96 kbps`) + poster `.webp`.
- **Visual**: 1 template **Remotion modular** (`remotion_web/`, tema **Light Aero Prism** + kunci piksel baku YouTube `1280x720` v4.3) di `d:\audio final`; produksi massal 146 episode berjalan offline lokal.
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

## 5. Pembagian Kerja Repo `develop` vs `d:\audio final` & Gate Fase Aktif

> **FASE AKTIF VIDEO — FOKUS 28 SAMPEL DASAR ONLY (RESET BERSIH 0/28):** Pekerjaan naskah & review video ke depan **dikunci HANYA pada 28 sampel dasar** (`sampel_video_prioritas: true`: 21 `patokan_klaster` `VK01`–`VK21` + 7 `unik_manual` `VU01`–`VU07` di [video/PETA_SAMPEL_VIDEO_IDENTIK.md](../video/PETA_SAMPEL_VIDEO_IDENTIK.md)). Seluruh **118 episode `kloning_patokan`** dibekukan sampai 28 sampel dasar lulus review, agar produksi massal sisanya tinggal meniru 100% struktur file `patokan_video_rujukan`.

- **`d:\develop\video\`** (repo teks & kendali, dapat diedit via `@Utbk-Mcp`):
  - `video/RANCANGAN_VIDEO_V4.md` (spesifikasi pedagogi & sains v4.3, 7 sub-format, 3 modifiers, Light Aero Prism 720p Pixel-Lock, 12 komponen Remotion)
  - `video/PROMPT_VIDEO.md` (kartu eksekusi ringkas v4.3 penulisan `*.v4.json` untuk `@Utbk-Mcp`)
  - `video/PETA_SAMPEL_VIDEO_IDENTIK.md` (peta resmi 28 sampel dasar + 118 kloning identik)
  - `video/master_produksi_v4.csv` (SSOT 146 episode termasuk kolom `klaster_video`, `peran_sampel_video`, `patokan_video_rujukan`, `sampel_video_prioritas`; seluruh status di-reset ke `TODO`)
  - `video/remotion_contract/` (`schema.ts` & `showcase_v41.scene.json`)
  - `video/scripts/` (naskah episode `*.v4.json`, divalidasi oleh `scripts/validate_video.py`)
  - `video/scenes/` (`*.scene.json` per episode)
  - `video/curriculum_specs/`
- **`d:\audio final\`** (pabrik video offline lokal):
  - Menyimpan seluruh file biner media (`.mp3`, `.wav`, `.mp4`, `.webp`, `.png`) dan proyek `remotion_web/`.
- **Larangan keras**: jangan pernah commit file biner media ke repo `spacetime0291-png/develop`.
- Sinkronisasi dua arah khusus file teks ringan dilakukan menggunakan `video/sync_develop_video.py`.

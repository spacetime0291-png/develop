Status Ketersediaan Aset Audio Generasi 2.5 (Web-First Deep Micro-Learning)
===========================================================================
Catatan migrasi: Folder `assets_cta/` lama telah diarsipkan ke `_archive_v1_remotion/assets_cta/`.
Pipeline Generasi 2.5 tidak menggunakan CTA lisan.

1. Aset BGM Utama (untuk Step 03 Audio Pacing & Mixing):
   - bgm_lofi.wav     : [BELUM TERSEDIA - PERLU DISIAPKAN MANUAL]
                        Lofi BGM ambient loop (-26 dB -> -23 dB fade 0.6s).
                        Tidak ditemukan di web_player/, _archive_v1_remotion/, maupun
                        output/ (lesson pu-01-04 V5 tercatat bgm_mixed=false).

2. Aset SFX Baku (untuk Step 03 & Web Player — sudah tersedia di assets_audio/):
   - sfx_chime.wav    : [TERSEDIA] Disalin dari `_archive_v1_remotion/remotion_web/public/sfx/chime_correct.wav`
                        (44.1 kHz PCM_16, 39.734 bytes) — chime reveal jawaban pada -18 dB.
   - sfx_tick.wav     : [TERSEDIA] Digenerate via `scripts/00_gen_sfx.py`
                        (44.1 kHz PCM_16, ~65 ms soft tactile tick) — countdown jeda kuis 4.5s/5.0s.
   - sfx_whoosh.wav   : [TERSEDIA] Disalin dari `_archive_v1_remotion/remotion_web/public/sfx/whoosh_soft.wav`
                        (44.1 kHz PCM_16, 24.740 bytes) — transisi kamera/babak.
   - sfx_pop.wav      : [TERSEDIA] Disalin dari `_archive_v1_remotion/remotion_web/public/sfx/pop_soft.wav`
                        (44.1 kHz PCM_16, 8.864 bytes) — reveal node/opsi/ikon.
   - sfx_swipe.wav    : [TERSEDIA] Disalin dari `_archive_v1_remotion/remotion_web/public/sfx/marker_swipe.wav`
                        (44.1 kHz PCM_16, 19.448 bytes) — highlight/penandaan teks.
   - sfx_cross.wav    : [TERSEDIA - OPSIONAL] Digenerate via `scripts/00_gen_sfx.py`
                        — muted thud untuk `wrong_example` / coretan salah.

Catatan:
Letakkan `bgm_lofi.wav` (44.1 kHz, stereo) di folder `assets_audio/` ini sebelum menjalankan
Step 03 jika ingin mixing BGM otomatis pada produksi final.

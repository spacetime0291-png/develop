# SkolAce UTBK-SNBT Script & Audio Pipeline

Pipeline produksi otomatis & *resumable* untuk **106 sub-bab UTBK-SNBT** (45 batch aktif `B01-PU` s.d. `B45-LBE` + 1 batch tambal CTA `B00-PU`) berbasis `master_produksi.csv` dan `prompts_config.json`.

## Struktur Workspace

- `master_produksi.csv` — Master state produksi (di-update secara *atomic* dengan backup otomatis di `output/logs/csv_backups/`).
- `prompts_config.json` — Konfigurasi TTS terkunci, instruksi 7 arketipe, dan aturan regex linter.
- `assets_cta/` — Taruh `CTA_Varo_01..02.wav`, `CTA_Sulafat_01..02.wav` (wajib), serta `sfx_tick.wav`, `sfx_chime.wav`, `bgm_lofi.wav` (opsional).
- `src/` — Modul inti (`csv_manager.py`, `prompt_builder.py`, `linter.py`).
- `scripts/` — Runner langkah 1–3 (`01_gen_script.py`, `02_tts_launcher.py`, `03_post_audio.py`).
- `output/` — Hasil JSON naskah, batch TXT, audio mentah, audio final (`web_16_9` & `social_9_16`), `remotion_props`, dan log QC.

---

## Langkah 0: Persiapan Lingkungan

1. Pastikan **Python 3.10+** dan **FFmpeg** sudah terpasang di PATH:
   ```powershell
   python --version
   ffmpeg -version
   ```
2. Buat virtual environment & install dependensi:
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```
3. Salin `.env.example` menjadi `.env` lalu sesuaikan nilainya:
   ```powershell
   Copy-Item .env.example .env
   ```
   - `CDP_URL=http://localhost:9222`
   - `LLM_CHAT_URL=` *(opsional, URL web chat LLM pilihan Anda)*
   - `DOWNLOADS_DIR=C:\Users\<USER>\Downloads`
   - `WHISPER_MODEL=small` *(atau `medium` untuk akurasi alignment lebih tinggi)*
4. Pastikan aset di `assets_cta/` sudah lengkap (`CTA_Varo_01.wav`, `CTA_Varo_02.wav`, `CTA_Sulafat_01.wav`, `CTA_Sulafat_02.wav`).
5. Uji *dry-run* linter & prompt builder sebelum menyentuh browser:
   ```powershell
   python scripts/01_gen_script.py --dry-run
   ```

---

## Langkah 1: Generate Naskah Dual-Track JSON (`01_gen_script.py`)

1. Buka Chrome dengan remote debugging port `9222` dan login ke web chat LLM pilihan Anda:
   ```powershell
   chrome.exe --remote-debugging-port=9222 --user-data-dir="C:\chrome-cdp-profile"
   ```
2. Jika perlu, sesuaikan dictionary `SELECTORS` di bagian atas `scripts/01_gen_script.py` agar cocok dengan DOM web chat yang digunakan.
3. Jalankan generator (otomatis *New Chat* tiap 3 sub-bab, *auto-repair* maks 2x retry, dan kompilasi `output/batches_txt/{batch_id}.txt` begitu seluruh anggota batch berstatus `SCRIPT_OK`):
   ```powershell
   python scripts/01_gen_script.py --day 1
   # atau per batch / uji 5 sub-bab pertama:
   python scripts/01_gen_script.py --batch B01-PU
   python scripts/01_gen_script.py --limit 5
   ```

---

## Langkah 2: Generate Audio Manual via Google AI Studio (`02_tts_launcher.py`)

1. Jalankan CLI helper (otomatis menyalin naskah batch ke clipboard & memantau `DOWNLOADS_DIR`):
   ```powershell
   python scripts/02_tts_launcher.py --day 1
   # atau per batch:
   python scripts/02_tts_launcher.py --batch B01-PU
   ```
2. Di [Google AI Studio Speech](https://aistudio.google.com/generate-speech), kunci pengaturan sesuai panel terminal (`gemini-3.8-flash-tts`, Voice `Varo` / `Sulafat`, Temperature `0.85`).
3. Tekan `[s]` di terminal untuk menyalin `Style Instructions` (`ID_STD` atau `LBE_BILINGUAL`), lalu tempel naskah batch dari clipboard dan klik *Run / Download WAV*.
4. Begitu `.wav` selesai diunduh, skrip otomatis memindahkan ke `output/audio_raw/{batch_id}_{voice}.wav`, mengecek durasi (<= 635s) & pace (`95-160` WPM), lalu meng-update CSV ke `RAW_DONE`.

---

## Langkah 3: Offline Audio Mastering & Remotion Manifest (`03_post_audio.py`)

1. Proses seluruh batch berstatus `RAW_DONE` (forced alignment `stable-ts`, pemotongan zero-crossing, injeksi jeda kuis 2.8s + `sfx_tick.wav`, tempel `sfx_chime.wav` + `CTA_{voice}_01/02.wav`, mastering FFmpeg `-14 LUFS`, dan ekspor `remotion_props`):
   ```powershell
   python scripts/03_post_audio.py
   # atau per batch / per hari:
   python scripts/03_post_audio.py --batch B01-PU
   python scripts/03_post_audio.py --day 1
   ```
2. Untuk menambal CTA batch awal (`B00-PU` berstatus `RAW_DONE_FIX_CTA`):
   ```powershell
   python scripts/03_post_audio.py --fix-cta-only B00-PU
   ```

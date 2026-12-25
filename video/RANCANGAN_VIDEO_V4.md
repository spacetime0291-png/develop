# RANCANGAN VIDEO SKOLACE v4 — Format Isi, Klasifikasi & Workflow

Dokumen ini menjadi acuan operasional untuk **format isi, pembagian materi, skema visual modular, dan uji canary** video SkolAce. Seluruh spesifikasi wadah teknis tetap mengacu ke `docs/KONTEKS_VIDEO_FINAL.md` (MP4 `1280x720` 30 fps, H.264 `+faststart`, AAC 96 kbps, Remotion modular `remotion_web/`, Cloudflare R2, 0 CTA lisan, EndCard `skolace.my.id` 2,0 detik, Dual-Layer HTML di bawah `<video>`).

---

## 1. Prinsip Inti (Koreksi Cacat Fatal v3)

1. **Zero-Gimmick Opening (Hapus Hook Garing AI)**
   - Dilarang membuka video dengan definisi buku paket, cerita dibuat-buat, pertanyaan retoris klise (*"Pernahkah kamu bingung..."*), atau seruan semangat palsu (*"Mari kuasai sekarang!"*).
   - Pembukaan `0:00–0:15` hanya boleh memakai 1 dari 2 pola lugas:
     - **Pola A — Langsung Kasus Jebakan:** Tampilkan 1 kalimat/soal singkat di layar, langsung tunjuk salah kaprahnya dalam 1–2 kalimat dingin.
     - **Pola B — Langsung Peta Inti:** Sebutkan tepat 2–4 poin mekanika yang akan dibedah di episode ini, lalu langsung masuk poin ke-1.

2. **Filter "Video-Worthiness" (Video vs Tabel Web)**
   - **Tuntas di Video (*Process & Tricky Mechanics*):** Materi yang butuh alur berpikir, transformasi langkah demi langkah, visualisasi, atau pembedahan jebakan berlapis (mis. macam-macam negasi tricky `pu-02-02`, silogisme, aljabar/geometri, pemodelan cerita, bedah pengecoh bacaan). Wajib dibahas **lengkap sampai paham** (tidak boleh dipotong menggantung demi mengejar durasi pendek).
   - **Serahkan ke Tabel Web (*Flat Reference Catalogs*):** Daftar hafalan panjang tanpa alur penalaran bertingkat (mis. 15 fungsi imbuhan, 40 pasangan kata baku, 13 aturan mekanis tanda baca, daftar rumus turunan datar). Di video **dilarang dibacakan satu per satu**—cukup bedah 3–5 jebakan pembeda tersering lalu arahkan ke **Tabel Lengkap di bawah `<video>`**.

3. **Durasi Adaptif Berbasis Kepadatan (Bukan Dipaksa Pendek, Bukan Diputar-Putar)**
   - **Tier RINGKAS (`3:00–4:30` mnt | ~450–650 kata):** Untuk materi simpel atau katalog hafalan datar. Fokus tajam ke pembeda & jebakan; dilarang memperpanjang dengan pengulangan.
   - **Tier TUNTAS (`5:00–7:30` mnt | ~750–1.100 kata):** Untuk materi mekanika padat & tricky yang wajib tuntas dalam 1 video utuh tanpa menggantung.
   - **Tier PECAH 2 BAGIAN (`p1` & `p2`, masing-masing `4:30–7:00` mnt):** Hanya untuk ~10–14 sub-bab yang benar-benar memuat 2 rumpun mekanika besar berbeda (mis. `pk-01-05` Vieta/Diskriminan vs Grafik Parabola; `pk-05-03` Sisi Datar vs Sisi Lengkung). **Nol sub-bab pecah 3 bagian (`total_parts = 3` dihapus).**

4. **Anti-Muter & Anti-Redundansi**
   - **1 konsep = 1 penjelasan tajam + 1 contoh kontras.** Dilarang mengulang aturan yang sama di pembuka, isi, dan penutup.
   - Audio menjelaskan alur berpikir; layar hanya menampilkan kata kunci, simbol, langkah vertikal, atau 1–2 kalimat fokus (**maks. ~25 kata tampil bersamaan**).
   - Penanda bab aktif (*chapter pill*) di sudut atas layar wajib muncul setiap ganti sub-pola (tiap 60–90 detik) agar video 5–7 menit tetap terasa terstruktur dan tidak melelahkan.

5. **Sinkronisasi Kurikulum & Text-First Rule**
   - Daftar produksi video disinkronkan 100% ke **99 sub-bab aktif** pada `docs/KONTEKS_FINAL.md` (106 sub-bab dikurangi 7 pasang penggabungan LBI/LBE/PPU + 6 tambalan terarah; buang topik *over-scope* di luar UTBK). Estimasi total produksi: **±110–115 episode** (turun dari 152 episode v3).
   - **Aturan Urutan:** Naskah video suatu sub-bab hanya ditulis *setelah* file teks revisi `content/{subtes}/{kode}.json` minimal berstatus `cek_hp` / `final`, agar tidak kerja dua kali dan cakupan 100% sinkron.

---

## 2. Klasifikasi 4 Format Video (Selaras 4 Arketipe Teks)

| Format | Cakupan Sub-bab (±99 Aktif) | Struktur Alur Video | Komponen Remotion Inti |
| :--- | :--- | :--- | :--- |
| **V1 — Kaidah & Mekanika Kontras** | **~27 sub-bab:** PU Deduktif (`pu-02-01..04`), PPU non-wacana, PBM non-wacana. | **1. Direct Opening (10–15 dtk)** → **2. Model Mental 1 Kalimat (30 dtk)** → **3. Bedah Tuntas Sub-Pola & Kontras Salah vs Benar** *(Ringkas untuk katalog hafalan; Tuntas untuk mekanika tricky seperti negasi berlapis)* → **4. Rekap 1 Layar + Micro-Check (45 dtk)**. | `DirectOpener`, `RuleContrastDiff`, `LogicArrowVenn`, `ChapterHeader`, `QuickCheckBar` |
| **V2 — Langkah Visual & Algoritma** | **~28 sub-bab:** Seluruh PK, PU Kuantitatif/Analitik (`pu-02-05`, `pu-03-01..04`), PPU Bahasa Panda (`ppu-04-04`). | **1. Direct Trap Opening (10–15 dtk)** → **2. Visual/Sketsa Dulu (40 dtk)** → **3. Bedah Tuntas Pola & Contoh *Clean Numbers* Vertikal** *(1 baris = 1 langkah + alasan singkat, lanjut kasus batas)* → **4. Micro-Check (45 dtk)**. | `DirectOpener`, `StepMathBoard`, `GeoGraphCanvas`, `LiveTraceTable`, `QuickCheckBar` |
| **V3 — Bedah Cerita & Data** | **~16 sub-bab:** Seluruh PM (`pm-01..04`), PU Interpretasi Data (`pu-03-05`). | **1. Direct Trap Opening (10–15 dtk)** → **2. Saring Data Kunci** *(coret noise cerita)* → **3. Alur 3 Tahap: Data → Model → Hitung & Cek Realita Satuan** *(untuk 2–3 variasi utama)* → **4. Micro-Check (45 dtk)**. | `DirectOpener`, `DataFilterCard`, `ThreeStageModel`, `GeoGraphCanvas`, `QuickCheckBar` |
| **V4 — X-Ray Teks & Eliminasi** | **~28 sub-bab:** Seluruh LIP (incl. `lbi-02-04`), LBE (8 sub-bab gabungan), PU Induktif (`pu-01-01..05`), PPU/PBM Wacana. | **1. Question-First Opening (15 dtk)** → **2. Aturan Keputusan 1 Layar (30 dtk)** → **3. Zoom X-Ray 1–2 Kalimat Bukti + Autopsi Pengecoh** *(coret too broad / extreme / out of scope)* → **4. Micro-Check (45 dtk)**. | `DirectOpener`, `XRaySnippetBox`, `DistractorStrikeList`, `QuickCheckBar` |

*Catatan Khusus LBE (`V4` Bilingual):* Tampilkan 1–2 kalimat Inggris autentik di layar + arti mikro 1–3 kata kunci jika perlu; audio tetap bahasa Indonesia natural dengan pelafalan istilah Inggris bersih (`style_key: LBE_BILINGUAL`).

---

## 3. Kontrak Teknis Anti-Bloat (`remotion_web/` & `scene.json`)

- **Maksimal 10 Komponen Visual Modular:** `DirectOpener`, `ChapterHeader`, `RuleContrastDiff`, `LogicArrowVenn`, `StepMathBoard`, `GeoGraphCanvas`, `LiveTraceTable`, `DataFilterCard`, `ThreeStageModel`, `XRaySnippetBox` (+ `DistractorStrikeList`), `QuickCheckBar`, `EndCard` (`2,0 detik` `skolace.my.id`, 0 CTA lisan).
- **Sinkronisasi Level Blok/Langkah (Bukan Per Kata):** Pangkas `scene.json` dari 2.400 baris (v3) menjadi **±120–220 baris per episode**. Setiap perubahan slide/sorotan dipicu *timestamp* segmen audio TTS, tanpa `anticipation_ms` mikro dan tanpa komponen kustom per episode.
- **Tipografi Aman Layar HP 720p (Portrait ~360px):** Judul ≥44px, isi/rumus ≥30–34px, maks. 20–25 kata aktif bersamaan di layar, ruang kosong ≥30%. Bacaan penuh LBE/LIP & tabel hafalan lengkap 100% di HTML bawah `<video>`.
- **Aturan Kuis MP4 vs Dual-Layer HTML:**
  - Di dalam MP4: hanya **1 Micro-Check ringan** di akhir, wajib diberi aba-aba lisan *"Pause dulu kalau butuh waktu"* + bar hitung mundur **5 detik** (verbal) atau **7 detik** (hitung ringan).
  - Soal formal `PQ_4OPT`, `DS_5OPT`, dan `PG_5` yang butuh coretan 60–90 detik ditempatkan **100% di Dual-Layer HTML bawah `<video>`**.

---

## 4. Rencana Uji Coba Canary (5 Episode Sebelum Skala Massal)

Sebelum membangun `remotion_web/` penuh dan memperbarui `master_produksi_v4.csv`, uji dulu **5 Episode Canary** mewakili seluruh format, tier durasi, dan titik paling rawan:

| No | Episode Canary | Format | Tier Durasi | Hal Spesifik yang Diuji |
| :---: | :--- | :---: | :---: | :--- |
| **1** | `pu-02-02` *(Ekuivalensi & Negasi)* | **V1** | **TUNTAS** (5:30–7:00) | Materi teks sudah revisi terbaru; uji pembahasan tuntas seluruh pola negasi *tricky* (kontraposisi, negasi implikasi, De Morgan "dan/atau", batas angka) tanpa hook garing & tanpa terasa gantung. |
| **2** | `ppu-02-01` atau `pbm-01-03` *(Imbuhan / Kata Baku & K-T-S-P)* | **V1** | **RINGKAS** (3:30–4:30) | Uji disiplin **tidak membacakan katalog hafalan panjang** — fokus pembeda jebakan tersering lalu lempar daftar lengkap ke Tabel Web. |
| **3** | `pk-01-05-p1` *(Persamaan Kuadrat: Vieta & Diskriminan)* | **V2** | **TUNTAS** (5:00–6:30) | Uji langkah aljabar vertikal KaTeX + kasus batas tanpa pembuka gaya buku paket. |
| **4** | `pm-01-03` *(Rasio, Proporsi & Skala)* | **V3** | **TUNTAS** (5:00–6:30) | Uji saring data cerita + 3 tahap pemodelan + cek realita satuan & visual proporsional. |
| **5** | `lbe-01-01` *(Main Idea & Summary gabungan)* | **V4** | **RINGKAS/TUNTAS** (4:00–5:30) | Uji penggabungan LBE terbaru + keterbacaan *X-Ray* 1–2 kalimat Inggris + coret pengecoh + audio bilingual di layar HP. |

### Workflow 3 Fase Eksekusi
1. **Fase 1 — Uji Naskah & Storyboard Ringkas (0 Ngoding, via `@Utbk-Mcp`):**
   - Tulis naskah JSON v4 untuk 5 Canary (`video/scripts/{id}.v4.json`), audit bersama di chat (rasa bahasa, nol hook garing, kedalaman tuntas tanpa muter-muter, teks layar ≤25 kata).
   - Kunci skema JSON naskah + buat `video/master_produksi_v4.csv` (99 sub-bab → ±110–115 ep) setelah 5 Canary disetujui.
2. **Fase 2 — Uji Audio TTS & Verifikasi Akurasi (Lokal `d:\audio final`):**
   - Generate audio `.mp3` 5 Canary + cek pelafalan simbol/Inggris + jeda micro-check 5–7 detik + verifikasi hitung/EYD V/KBBI VI.
3. **Fase 3 — Bangun `remotion_web/` Modular & Render 5 MP4 Canary:**
   - Gunakan 1 sesi Antigravity membangun 10 komponen modular `remotion_web/` + `bgm_lofi.wav` (opsional, -24 dB).
   - Render 5 MP4 720p dan **tonton langsung di layar HP** (portrait & landscape).

### 8 Gerbang Lulus (Go/No-Go Skala Massal)
Produksi massal ±110–115 episode hanya dimulai jika **5/5 Canary lulus seluruh gerbang**:
1. **Nol Hook Garing:** Pembukaan ≤15 detik langsung ke kasus jebakan atau peta inti.
2. **Kedalaman Tepat Sasaran:** Materi *tricky* tuntas tanpa gantung; materi katalog hafalan ringkas tanpa muter-muter.
3. **Anti-Redundansi Layar:** Maks. ~25 kata tampil bersamaan; teks layar ≠ salinan mentah audio.
4. **Keterbacaan HP:** Semua teks, rumus KaTeX, dan X-Ray terbaca jelas di HP tanpa *pinch-zoom*.
5. **Akurasi 100%:** 0 salah logika/hitung/EYD V/KBBI VI, 0 bocor sub-bab sebelah.
6. **Zero Custom Code per Episode:** Seluruh 5 Canary dirender dari 1 template modular + `scene.json` ≤220 baris.
7. **Audio & Outro Bersih:** 0 CTA lisan, pelafalan wajar, aba-aba pause kuis jelas, EndCard `skolace.my.id` tepat 2,0 detik.
8. **Ukuran File R2 Efisien:** Rata-rata ≤15–22 MB per episode 720p (`+faststart`, lancar di jaringan HP).

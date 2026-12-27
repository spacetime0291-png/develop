# Daftar Data Error Materi UTBK (Log Audit & Guardrail Produksi)

Dokumen ini mencatat seluruh temuan error fatal dan berulang selama audit sampel `v2`, agar setiap pengerjaan modul baru (`content/{subtes}/{kode}.json`) lewat `@Utbk-Mcp` maupun Antigravity Cloud tidak mengulang cacat yang sama.

---

## A. Error Fatal (Wajib Nol Sebelum `validasi_ag` / `cek_hp`)

| Kode | Kategori Error | Kasus Nyata yang Ditemukan | Dampak Belajar / UI | Pencegahan & Penjaga Otomatis |
| :--- | :--- | :--- | :--- | :--- |
| **`E01`** | **Kloning Zona 2 → Zona 3 (Gagal Uji Transfer)** | `pm-03-02` menyalin 100% angka silo, kontainer, pipa, dan setengah bola dari V1–V4 ke Soal 1–3; `ppu-02-01` menyalin `kehujanan/kebesaran/kedutaan/kemerahan` & `menugaskan/memroses/mengkonsumsi`; `lbe-02-01` mengulang pertanyaan `wheat/corn` V2 ke Soal 1. | Siswa lolos hanya dengan mengingat angka/jawaban dari atas, bukan menguji pemahaman konsep. | Wajib pakai konteks, angka, dan kosakata 100% baru di Zona 3. Dicek otomatis oleh `validate_content.py` **`[V10]`**. |
| **`E02`** | **Kebocoran Metadata Internal ke Teks Siswa & UI** | `lbe-02-01` menulis `(Merge lbe-02-02)`, `(cakupan gabungan lbe-02-02)` di judul/wacana/pembahasan; `ppu-02-01` menulis `(tidak mengulang latihan Zona 2)`; `build_preview.py` merender badge `Pola T1B/T2A/T3/T4`. | Halaman baca terasa seperti draf internal/mentah dan membingungkan siswa. | Dilarang menulis kode merge, `Zona 1/2/3`, atau `Pola T*` di konten siswa. Badge pola dihapus dari `build_preview.py`; dicek otomatis **`[V9] INTERNAL_LEAK_RE`**. |
| **`E03`** | **Jargon Linguistik Kampus di PPU/PBM** | `ppu-02-01` memuat *alomorf, ekasuku, afiks leksikal, verba transitif/intransitif, kausatif, benefaktif, repetitif, resiprokal, superlatif, potensial*. | Memperlambat tempo 45 detik/soal dan mengintimidasi siswa skor awal 400–450. | Gunakan bahasa tutor SMA lugas (*kata 1 suku kata, tindakan berulang, makna saling*). Dicek otomatis **`[V9] PPU_PBM_JARGON_BLACKLIST`**. |
| **`E04`** | **Redundansi Lintas Blok (Zona 1 ↔ Laci ↔ Ringkasan)** | `ppu-02-01`: `radar_jebakan_utbk` mengulang persis Laci Kelompok 1 & V1; `ringkasan_kontras_cepat_markdown` mengulang 3 dari 5 baris `tabel_garis_besar`. `pk-05-02`: `radar_jebakan_utbk` mengulang `exam_hook`. | Halaman terasa bertele-tele dan banyak tulisan tidak penting di HP 360px. | Terapkan *Single Source of Truth*: setiap contoh/aturan hanya muncul di 1 tempat utama. |
| **`E05`** | **Koma Desimal LaTeX Menempel Huruf/Perintah** | Pola seperti `$0,8x$` atau `$42,5\text{ m}^3$` lolos regex `\b\d+,\d+\b` lama karena `x` atau `\` bukan batas kata. | Koma desimal muncul renggang aneh di KaTeX (`0, 8x`). | Wajib tulis `{,}` (`$0{,}8x$`). Regex `RAW_DECIMAL_COMMA_RE` diperluas di `validate_content.py`. |
| **`E06`** | **Referensi `menguji_variasi_ke` Meleset** | `pk-05-02` Soal 1 mencantumkan `[1, 5]` padahal tidak menguji V5 (perubahan persen); Soal 2 mencantumkan `[2, 3]` padahal hanya menguji kesebangunan. | Analitik kelemahan siswa per variasi menjadi salah sasaran. | Pastikan setiap nomor pada `menguji_variasi_ke[]` benar-benar teruji di pertanyaan/langkah solusi soal tersebut. |
| **`E07`** | **Desync Renderer / Preview Web Live** | Link preview web produksi (`skolace.my.id/preview`) masih merender JSON/komponen tabel 2 kolom versi lama sehingga teks kanan terpotong (`berit...`, `ikan c...`). | Pengguna melihat layout berantakan meski repo `develop` sudah beralih ke kartu vertikal `v2`. | Pastikan deploy/sinkronisasi preview produksi menarik HTML/JSON terbaru dari `spacetime0291-png/develop` dan tidak memakai tabel 2–3 kolom sempit di 360px. |

---

## B. Error Teknis & Skema yang Sudah Terkunci di Validator (`V1`–`V10`)

| Kode | Aturan Terkunci | Validator |
| :--- | :--- | :--- |
| **`V1`** | `tabel_garis_besar.baris[]` wajib key kanonik (`nama_pola`, `contoh`, `cara_baca`, `aturan_salah`, `contoh_salah`), dilarang `kolom_1..3`. | `validate_content.py` |
| **`V2`** | Seluruh Zona 2 wajib `kategori_variasi: "Variasi"` (1 deret progresif) & `tebak_cepat` lengkap (pertanyaan, 3 opsi, indeks benar, penjelasan kilat). | `validate_content.py` |
| **`V3`** | Enum `tipe_soal_utbk` & jumlah opsi ketat (`PG_5`/`KECUKUPAN_DATA`/`PERNYATAAN_1234`/`BENAR_SALAH_TABEL` = 5 opsi; `KUANTITAS_PQ` = 4 opsi A–D; `ISIAN_SINGKAT` = `[]`). | `validate_content.py` |
| **`V4`** | `menguji_variasi_ke` wajib array integer valid ke `nomor_variasi`. | `validate_content.py` |
| **`V5`** | Anti-overlap `konsep_inti_markdown` vs `tabel_garis_besar` & batas kepadatan `TABEL_LACI` (maks 4×5 butir, semua `buka_default: false`). | `validate_content.py` |
| **`V6`** | Bebas `**...*...*...**` bersarang, bebas `**Kunci: X.**` ganda di awal pembahasan, bebas Mermaid. | `validate_content.py` |
| **`V7`** | SVG XML valid, `viewBox='0 0 360 H'`, `font-size >= 11px` (min `9.5px`), anti-spoiler Zona 3, tanpa placeholder SVG terpotong. | `validate_content.py` |
| **`V8`** | Kepatuhan komponen khas per pola (`T1B` diff card, `T2A` rotasi ≥2 format PK, `T2B` trace table, `T3` ≥1 `ISIAN_SINGKAT`, `T4` `stimulus_utama_bersama` LBI/LBE). | `validate_content.py` |
| **`V9`** | Bebas frasa klise AI, bebas kebocoran metadata internal (`Merge`, `Zona 1/2/3`, `Pola T*`), bebas jargon kampus di PPU/PBM. | `validate_content.py` |
| **`V10`** | Anti-kloning angka & pertanyaan dari Zona 2 ke Zona 3. | `validate_content.py` |

---

## C. Kebiasaan Wajib Sebelum Commit Modul Baru
1. Uji silang 3 soal Zona 3 terhadap seluruh Variasi Zona 2: **0 angka kembar, 0 kata kunci contoh kembar, kunci tersebar**.
2. Pindai seluruh file dari kata internal (`Merge`, `gabungan <kode>`, `Zona 1/2/3`, `Pola T1..T4`).
3. Pindai PPU/PBM dari jargon linguistik kuliah; pastikan siswa SMA langsung paham dalam 1 kali baca.
4. Pastikan `radar_jebakan_utbk`, `detail_materi_lengkap`, dan `ringkasan_kontras_cepat_markdown` masing-masing membawa poin baru tanpa menyalin blok lain.

# PROMPT POLA v2 — Kartu Eksekusi Materi UTBK (`@Utbk-Mcp`)

Acuan eksekusi ringkas agar setiap utas `@Utbk-Mcp` cukup membaca file ini + memanggil `repo_read(action: "context", kode: ...)`, lalu menyimpan materi + tracker dalam 1× `repo_write`.

## 1. Alur Cepat
1. **Gate Fase Aktif (Wajib Cek):** Panggil **`repo_read(action: "context", kode: ...)`** → cek `sampel_prioritas`, `pola`, `modifiers`, `peran_sampel`, `patokan_rujukan`, `catatan_tambalan` (bila ada modul `MERGED`, wajib serap materinya!), silabus, dan draf lama. **Selama fase review pola dasar aktif, HANYA kerjakan 28 modul `sampel_prioritas: true` di [PETA_SAMPEL_IDENTIK.md](PETA_SAMPEL_IDENTIK.md)** — ingatkan user terlebih dulu bila diminta mengedit modul `kloning_patokan`.
2. **Kunci Format 100% Identik (Fase Produksi Massal Nanti):** setelah fase pola dasar selesai, untuk `peran_sampel == "kloning_patokan"` panggil `repo_read(action: "read", path: ...)` pada file `patokan_rujukan` (`cek_hp`/`final`) lalu tiru **100% struktur key, komponen khas, gaya visual, dan rotasi format soalnya** (substansi & angka 100% baru; modifier mengikuti tracker modul aktif).
3. Ikuti **Kontrak JSON Kanonik**, **Pola Inti**, dan **Modifier** di bawah ini secara ketat.
4. Panggil **`repo_write`** 1 kali untuk sekaligus menulis `content/{subtes}/{kode}.json` dan memperbarui `data/tracker_revisi.json` (`status` → `"revisi_gemini"`, `last_editor` → `"gemini-mcp"`).

---

## 2. Snippet JSON Kanonik (Wajib Persis Nama Key-nya)

### A. `zona_1_peta_taktis.tabel_garis_besar`
**PENTING:** `kolom_1/2/3` HANYA boleh di `label_kolom`. Di dalam `baris[]`, WAJIB pakai `nama_pola`, `contoh`, `cara_baca`, `aturan_salah`, `contoh_salah` (`<= 180` char/sel).

```json
"konsep_inti_markdown": "Pengantar 2-3 kalimat saja (<= 320 char). Jangan ulang isi tabel.",
"tabel_garis_besar": {
  "judul": "Judul Ringkas",
  "label_kolom": { "kolom_1": "Pola", "kolom_2": "Cara Uji", "kolom_3": "Salah Jika" },
  "baris": [
    {
      "nama_pola": "Nama singkat",
      "simbol": "opsional",
      "contoh": "1 contoh utuh singkat",
      "cara_baca": "aturan/langkah uji singkat",
      "aturan_salah": "kondisi pelanggaran",
      "contoh_salah": "contoh salah singkat"
    }
  ]
}
```

### B. `zona_2_variasi_inti[]` (1 Deret Progresif)
- Semua item WAJIB `"kategori_variasi": "Variasi"` (`V1` fondasi → `Vn` tricky). Nol `"Umum"`, nol `"Inti"/"Pengayaan"`.
- **`tebak_cepat` WAJIB lengkap** (jangan taruh `**Pertanyaan:**` di akhir `stimulus_mini`!).

```json
"tebak_cepat": {
  "pertanyaan": "1 kalimat instruksi tegas sebelum 3 opsi muncul?",
  "opsi": ["Opsi 1", "Opsi 2", "Opsi 3"],
  "jawaban_benar_index": 0,
  "penjelasan_kilat": "1-2 kalimat alasan cepat saat jawaban dibuka."
}
```

### C. `zona_3_uji_pemahaman[]` (Tepat 3 Soal Sulit)
- `menguji_variasi_ke`: **WAJIB array integer** (contoh: `[2, 4]`, bukan `4`).
- Enum `tipe_soal_utbk` & `opsi_jawaban`:
  - `"PG_5"`, `"KECUKUPAN_DATA"`, `"PERNYATAAN_1234"` → **tepat 5 opsi A–E** (`kunci_jawaban`: `"A"`..`"E"`).
  - `"KUANTITAS_PQ"` → **tepat 4 opsi A–D, TANPA Opsi E** (`kunci_jawaban`: `"A"`..`"D"`).
  - `"ISIAN_SINGKAT"` → **`[]` kosong** (`kunci_jawaban` angka/kata non-kosong; tambah `petunjuk_format_isian`).
  - `"BENAR_SALAH_TABEL"` → **tepat 5 opsi A–E** + isi `pernyataan_bs: [{"nomor":1,"pernyataan":"...","benar":true,"bukti":"..."}]` (jangan pakai tabel `[ ] | [ ]`).
- **Jangan** awali `bedah_cepat_markdown` dengan `**Kunci: X.**` (preview sudah mencetak kunci). Bahas seluruh **4 pengecoh** satu per satu.

---

## 3. Spesifikasi 6 Pola Inti (Mobile-First 360px)

| Pola | Fungsi `tabel_garis_besar` | Isi Khas Zona 2 & Zona 3 |
| :--- | :--- | :--- |
| **`T1A`** | Logika/Sintaksis (maks 6 kartu aturan) | *Stacked Rule Card*. Fokus kontras struktur; tutup `ringkasan_kontras_cepat_markdown` (3 pasang). |
| **`T1B`** | 4–5 **Prinsip Uji Fatal** (ringkas, bukan katalog) | Wajib `kontras_salah_benar: [{"salah":"...","benar":"...","ubah_apa":"..."}]` (ubah 1 unsur). Katalog lengkap masuk laci `TABEL_LACI` tanpa duplikasi contoh. |
| **`T2A`** | **Mode `hitungan_padat`** (patokan `pk-01-01`; `tabel_garis_besar: null`, atas = Orientasi + Peta Topik klik-langsung) | Tiap tab = 4 langkah: `inti_aturan` (rumus + syarat + salah umum) → `contoh_dasar` (vertikal `{operasi, alasan}`) → `contoh_utbk` (+ `jalur_taktis` bersyarat) → `cek_cepat` (3 opsi di bawah tab). Laci H-7 opsional di bawah Z3. SVG `360px` jika `VISUAL_BERAT`. Z3 **rotasi ≥ 2 format**: PK (`PG_5`, `KUANTITAS_PQ`, `KECUKUPAN_DATA`, `PERNYATAAN_1234`, `ISIAN_SINGKAT`); **PU (`pu-03-*`) DILARANG `KUANTITAS_PQ`/`KECUKUPAN_DATA`**. |
| **`T2B`** | **Aturan Main & Dekoding** | Tanpa teori panjang (`konsep_inti` ≤ 2 baris). Pakai `trace_table: {"headers":[...],"rows":[[...]]}` + algoritma 3 langkah + 1 jebakan *backtracking*. Flowchart wajib SVG (bukan Mermaid). |
| **`T3`** | **Peta Translasi** (Frasa → Model → Satuan) | 1 variasi = 1 kasus nyata dengan **4 langkah tegas**: `1. Data Kunci` → `2. Model` → `3. Hitung Vertikal` → `4. Cek Kewajaran & Pembulatan`. Z3 wajib ≥ 1 `ISIAN_SINGKAT` *(khusus `lbi-02-04`: fokus verifikasi data grafik/infografik dengan `PG_5`/`BENAR_SALAH_TABEL`, tanpa dipaksa pembulatan PM)*. |
| **`T4`** | **3–4 Pola Pengecoh Wacana** | `konsep_inti` ≤ 3–4 baris. **~80% isi** = bukti teks langsung (`stimulus_utama_bersama` berlabel `[P1]`, `[P2]`, ... wajib untuk LBI/LBE). Isi `bukti_teks: {"paragraf":"P1","kutipan":"...","parafrasa_benar":"..."}` + autopsi 4 pengecoh. |

---

## 4. Spesifikasi 3 Modifier Lintas Pola

- **`TABEL_LACI`**: Wajib `zona_1_peta_taktis.detail_materi_lengkap` dengan **`"buka_default": false`** di semua kelompok. Batas **maks 4 kelompok × 5 butir** (Glosarium Mikro LBI/LBE: 8–10 istilah dalam 1–2 kelompok). Dilarang mengulang contoh `tabel_garis_besar`/Zona 2.
- **`VISUAL_BERAT`**: Wajib `<svg>` XML 1 baris, kutip tunggal `'`, **`viewBox='0 0 360 H'`** (`H <= 260`), **`font-size >= 11px`** (min `9.5px` khusus tick sumbu), palet `#0B1120`. **Dilarang Mermaid.** **Anti-Spoiler Zona 3:** SVG Z3 HANYA memuat data diketahui (tanpa garis bantu/arsiran/angka hasil).
- **`BILINGUAL_EN`**: Stimulus, `stimulus_utama_bersama`, pertanyaan, opsi, dan `bukti_teks.kutipan` berbahasa Inggris autentik UTBK; panduan pola, `bedah_pola_markdown`, `penjelasan_kilat`, dan autopsi pengecoh berbahasa Indonesia ringkas.

---

## 5. Checklist Anti-Error (Wajib Cek Sebelum `repo_write`)
> Log lengkap temuan error historis & pencegahannya: [DAFTAR_ERROR_MATERI.md](DAFTAR_ERROR_MATERI.md).

- [ ] Tidak ada `kolom_1/2/3` di dalam `tabel_garis_besar.baris[]`.
- [ ] `tebak_cepat` lengkap (`pertanyaan`, 3 `opsi`, `jawaban_benar_index`, `penjelasan_kilat`).
- [ ] `menguji_variasi_ke` berupa array `[int]` yang benar-benar sesuai materi yang diuji soal tersebut.
- [ ] **Anti-Kloning Z2 → Z3:** Soal Zona 3 memakai 100% angka, skenario, dan kosakata contoh baru (dilarang menyalin kasus Zona 2); distribusi kunci tersebar.
- [ ] **Anti-Redundansi Lintas Blok:** `radar_jebakan_utbk`, `detail_materi_lengkap`, dan `ringkasan_kontras_cepat_markdown` tidak mengulang contoh `exam_hook` atau `tabel_garis_besar`.
- [ ] **Nol Kebocoran Metadata Internal:** dilarang menulis `(Merge ...)`, `(gabungan <kode>)`, `Zona 1/2/3`, atau `Pola T1..T4` pada teks siswa.
- [ ] **Bebas Jargon Kampus (PPU/PBM):** hindari *alomorf, ekasuku, afiks leksikal, verba transitif/intransitif, kausatif, benefaktif, diatesis, kopula, endosentris/eksosentris, dwipurwa, sinestesia*.
- [ ] `KUANTITAS_PQ` tepat 4 opsi A–D; `ISIAN_SINGKAT` `[]`; tidak ada `**Kunci: X.**` di awal `bedah_cepat_markdown`.
- [ ] Bebas frasa terlarang (*aturan emas*, *kunci emas*, *mari kita bedah*, *cara berpikir tutor*, *data simulasi*, `prasyarat:`).
- [ ] LaTeX JSON **double backslash** (`\\frac`, `\\sqrt`, `\\neq`, `\\times`) dan koma desimal `{,}` di dalam `$...$` (`$2{,}5$`, `$0{,}8x$`).
- [ ] Tidak ada miring `*...*` di dalam tebal `**...**` atau `***...**...*`.
- [ ] SVG `viewBox='0 0 360 H'`, `font-size >= 11`, tanpa Mermaid, tanpa placeholder SVG terpotong.

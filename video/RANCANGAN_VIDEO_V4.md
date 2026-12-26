# RANCANGAN VIDEO SKOLACE v4.2 — Klasifikasi Kognitif, Peta 135 Episode & Kontrak Remotion

Dokumen ini adalah **Single Source of Truth (SSOT) Isi, Klasifikasi, dan Kontrak Komponen Remotion** untuk seluruh video pembelajaran SkolAce. Spesifikasi wadah teknis tetap mengacu ke `docs/KONTEKS_VIDEO_FINAL.md` (MP4 `1280x720` 30 fps, H.264 `+faststart`, AAC 96 kbps, `remotion_web/` offline lokal, Cloudflare R2, 0 CTA lisan, EndCard `skolace.my.id` 2,0 detik, Dual-Layer HTML di bawah `<video>`).

---

## 1. Landasan Ilmiah & Koreksi Cacat v3 / v4.0

Rancangan v4.2 menutup 3 kelemahan kritis rancangan sebelumnya (v3 terlalu boros & kaku; v4.0 terlalu dangkal klasifikasinya & memaksakan `total_parts <= 2` pada bab raksasa):

1. **Zero-Gimmick Opening Berbasis Sub-Format (`0:00–0:15`):**
   - Dilarang membuka video dengan definisi buku paket, cerita dibuat-buat, pertanyaan retoris klise (*"Pernahkah kamu bingung..."*), atau seruan semangat palsu (*"Mari kuasai sekarang!"*).
   - Setiap dari **7 Sub-Format** memiliki **1 pola pembuka spesifik** yang cocok dengan mekanika ilmunya (lihat Bagian 2).
2. **Filter *Video-Worthiness* (Proses vs Katalog Datar):**
   - **Tuntas di Video (*Process & Tricky Mechanics* — `V1A, V2A, V2B, V3, V4A, V4B`):** Materi yang butuh alur berpikir, transformasi langkah, visualisasi, atau pembedahan pengecoh wajib dibahas **tuntas tanpa menggantung**.
   - **Serahkan ke Tabel Web (*Flat Reference Catalogs* — `V1B`):** Daftar hafalan datar (imbuhan, kata baku, ejaan, tanda baca, konjungsi) **dilarang dibacakan satu per satu**. Video `V1B` cukup membedah **3–4 kontras jebakan tersering** dalam 1 episode ringkas, lalu mengarahkan ke **Companion Table HTML** di bawah `<video>`.
3. **Rumus Kepadatan & Anggaran Kata per Sub-Pola (*Beat-Sheet Anti-Loncat & Anti-Muter*):**
   - Tempo TTS acuan: **145–155 kata/menit** (~2,5 kata/detik).
   - **Overhead Tetap per Episode:** `DirectOpener` (30–45 kata) + Peta/Syarat Dasar (60–90 kata) + Rekap & Micro-Check (90–120 kata) = **~220 kata (~1:30 menit)** + jeda kuis 5–7 detik + EndCard 2,0 detik.
   - **Kuota Wajib per Sub-Pola:**
     - **Sub-Pola Katalog Kontras (`V1B`):** **100–150 kata (~40–60 detik)** per kontras → wajib 3 ketukan: *(1) Tampil contoh salah → (2) Ubah tepat 1 titik + alasan kausal 1 kalimat → (3) 1 pengecualian/jebakan*.
     - **Sub-Pola Mekanika Padat (`V1A, V2A, V2B, V3, V4A, V4B`):** **170–250 kata (~70–100 detik)** per sub-pola → wajib 4 ketukan: *(1) Aturan/mekanisme singkat → (2) 1 contoh clean numbers/kalimat langkah vertikal → (3) Alasan "kenapa" di titik rawan → (4) 1 kasus batas / kontras salah*.
   - **Rumus Target Kata:** `Target = 220 + (N_subpola × Kuota_subpola)`.
   - **Batas Keras Anti-Cacat:**
     - **FAIL (Terlalu Singkat/Loncat):** <150 kata per sub-pola mekanika padat → **wajib pecah episode**.
     - **FAIL (Muter-Muter):** >270 kata per sub-pola tanpa kasus batas kedua, atau mengulang aturan yang sama di pembuka–isi–penutup.
4. **Aturan Pemecahan Jumlah Episode Berbasis Beban Kognitif (*Segmenting Principle*):**
   - **1 Episode = Maksimal 3–4 sub-pola yang masih berbagi 1 model mental**, dengan durasi alami tetap pada zona retensi optimal (**≤ 7:30 menit / ≤ 1.100 kata**).
   - **Tier RINGKAS (`3:00–4:30 mnt` | `450–650 kata`):** Seluruh `V1B` katalog kaidah & sub-bab ringan 2–3 sub-pola (selalu **1 episode**, nol pecah part).
   - **Tier TUNTAS (`5:00–7:30 mnt` | `750–1.100 kata`):** Sub-bab 3–4 sub-pola dalam 1 model mental utuh.
   - **Pecah 2 Bagian (`p1–p2`, masing-masing `4:00–6:30 mnt`):** Sub-bab dengan 4–6 variasi yang terbelah jelas menjadi **2 model mental berbeda** (26 sub-bab).
   - **Pecah 3 Bagian (`p1–p3`, masing-masing `4:00–6:00 mnt`):** Diizinkan secara selektif **HANYA untuk 5 sub-bab raksasa PK** yang secara objektif memiliki **3 rumpun mekanika independen** (`pk-01-05`, `pk-03-02`, `pk-03-03`, `pk-05-02`, `pk-05-03`).
   - **Total Produksi Sinkron `docs/KONTEKS_FINAL.md`:** **99 sub-bab aktif → 135 episode** (68 tunggal + 26 pecah-2 + 5 pecah-3).
5. **Aturan Urutan (*Text-First*) & Anti-Redundansi Layar:**
   - Naskah video suatu sub-bab hanya ditulis setelah file teks revisi `content/{subtes}/{kode}.json` minimal berstatus `cek_hp` / `final`.
   - Audio menjelaskan alur berpikir; layar hanya menampilkan kata kunci, simbol, panah, langkah vertikal, atau 1–2 kalimat fokus (**maks. 25 kata tampil bersamaan**).

---

## 2. Klasifikasi 7 Sub-Format Kognitif + 2 Modifier

Seluruh 99 sub-bab aktif dipetakan ke **7 Sub-Format** (menggantikan 4 wadah kasar v4.0) + **2 Modifier** (`+VISUAL_FIRST` untuk wajib tampilkan grafik/geometri/diagram dulu sebelum rumus/teks; `+BILINGUAL_EN` untuk kutipan Inggris autentik + arti mikro 1–3 kata dengan audio Indonesia `LBE_BILINGUAL`).

| Kode | Nama Sub-Format | Jumlah Sub-bab / Ep | Opening Wajib (`0:00–0:15`) | Alur Inti & Beat-Sheet | Komponen Remotion Inti |
| :---: | :--- | :---: | :--- | :--- | :--- |
| **`V1A`** | **Mekanika Logika & Sintaksis** | 18 sub-bab / 22 ep | **`trap_sentence`**: Tampilkan 1 kalimat menjebak → langsung tunjuk salah kaprah intuisinya (0 definisi). | Arah/alasan mekanika (panah/Venn/batas `[S]-[P]-[O]`) → Bedah per sub-pola pakai **Pasangan Minimal** (ubah 1 kata kunci) + 1 syarat runtuh → Rekap + Micro-Check. | `DirectOpener`, `LogicArrowVenn`, `RuleContrastDiff`, `ChapterHeader`, `QuickCheckBar` |
| **`V1B`** | **Filter Katalog Kaidah** | 12 sub-bab / 12 ep | **`broken_sentence`**: Tampilkan 1 kalimat rusak EYD V/KBBI VI → langsung sorot 1–2 salah fatalnya. | **Dilarang baca daftar hafalan.** Langsung bedah 3–4 kontras jebakan tersering (`Salah ❌ → Benar ✅`, sorot tepat 1 huruf/tanda berubah) → Arahkan daftar utuh ke Tabel Web → Micro-Check. | `DirectOpener`, `RuleContrastDiff`, `CatalogPointerBanner`, `ChapterHeader`, `QuickCheckBar` |
| **`V2A`** | **Aljabar, Hitungan & Geometri Visual** | 25 sub-bab / 45 ep | **`math_trap`**: Tampilkan 1 langkah/asumsi salah klasik (tanda, bagi nol, salah proyeksikan) → tunjuk kenapa fatal. | *(Jika `+VISUAL_FIRST`: sketsa/grafik dulu)* → Rumus + **syarat berlaku** → Langkah vertikal *Clean Numbers* (1 baris = 1 langkah + alasan mikro) → Kasus batas (0, negatif, pecahan) → Micro-Check. | `DirectOpener`, `GeoGraphCanvas`, `StepMathBoard`, `ChapterHeader`, `QuickCheckBar` |
| **`V2B`** | **Simulasi, Alur & Dekoding** | 3 sub-bab / 4 ep | **`rules_direct`**: Langsung tampilkan flowchart / aturan posisi / 2 kalimat sandi (0 kalimat intro teori). | Pindahkan beban ingatan ke tabel (`LiveTraceTable`) → Jalankan simulasi langkah demi langkah (1 baris/ketukan) → 1 putaran jebakan (*backtracking*/pengecualian) → Micro-Check. | `DirectOpener`, `LiveTraceTable`, `GeoGraphCanvas`, `ChapterHeader`, `QuickCheckBar` |
| **`V3`** | **Pemodelan Cerita & Data** | 16 sub-bab / 24 ep | **`math_trap` (Realita/Satuan)**: Tampilkan 1 jebakan dunia nyata (diskon bertingkat, `3,2 bus → 4`, 2 sumbu Y). | Alur 4 tahap (`ThreeStageModel`): **(1) Saring Data Kunci** (coret *noise*) → **(2) Model/Sketsa** → **(3) Hitung Vertikal** → **(4) Cek Realita Satuan & Pembulatan** → Micro-Check. | `DirectOpener`, `DataFilterCard`, `ThreeStageModel`, `GeoGraphCanvas`, `StepMathBoard`, `ChapterHeader`, `QuickCheckBar` |
| **`V4A`** | **X-Ray Bacaan & Autopsi Pengecoh** | 24 sub-bab / 27 ep | **`question_first`**: Tampilkan pertanyaan UTBK dulu + sorot 1 kata kunci buruan (jangan baca teks dari awal). | 1 kriteria keputusan (≤30 dtk) → **Zoom X-Ray 1–2 kalimat bukti** (maks. 25 kata; bacaan penuh di HTML) + **Autopsi 2–3 pengecoh mirip** (coret *too broad / extreme / out of scope*) → Micro-Check. | `DirectOpener`, `XRaySnippetBox`, `DistractorStrikeList`, `GeoGraphCanvas` *(opsional)*, `ChapterHeader`, `QuickCheckBar` |
| **`V4B`** | **Matriks Batas Keputusan** | 1 sub-bab / 1 ep | **`dual_claim`**: Tampilkan 1 premis pendek + 2 pernyataan mirip yang statusnya beda tipis. | Tampilkan **Matriks Batas Biner** (maks. 5 baris non-melingkar) → Uji **3–4 kasus batas berurutan pada 1 premis tunggal** agar titik geser status terlihat tegas → Micro-Check. | `DirectOpener`, `DecisionMatrixCard`, `RuleContrastDiff`, `ChapterHeader`, `QuickCheckBar` |

*Verifikasi Jumlah:* `18 + 12 + 25 + 3 + 16 + 24 + 1 = 99 sub-bab` | `22 + 12 + 45 + 4 + 24 + 27 + 1 = 135 episode`.

---

## 3. Peta Klasifikasi Lengkap: 99 Sub-Bab Aktif → 135 Episode

Sinkron 100% dengan `docs/KONTEKS_FINAL.md` (106 sub-bab dikurangi 7 pasang penggabungan + 6 tambalan terarah).

### A. Penalaran Umum (`PU`) — 15 Sub-bab → 21 Episode *(Voice: `Varo / ID_STD`)*

| Sub-bab | Judul & Prioritas | Sub-Format & Modifier | Parts | Tier / Target | Pembagian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `pu-01-01` | Generalisasi `[INTI]` | `V4A` | 1 | TUNTAS (3 pola) | Proporsi sampel & tren kualitatif; Pembatasan kuantor *sebagian* vs *semua*; Cacat *hasty generalization* & prediksi. |
| `pu-01-02` | Analogi `[INTI]` | `V4A` | 1 | TUNTAS (3 pola) | Analogi mekanisme fungsional & proporsional; Evaluasi *false analogy*; Prediksi solusi kasus analog. |
| `pu-01-03` | Hubungan Kausalitas `[INTI]` | `V1A` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1`:** Format 5 opsi hubungan, kausalitas berantai, kausalitas terbalik.<br>**`p2`:** Korelasi vs kausalitas, *common cause* (perancu), sebab utama vs tambahan. |
| `pu-01-04` | Evaluasi Argumen `[INTI]` | `V4A` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1`:** Memperkuat (*strengthen*), memperlemah (*weaken* asumsi jembatan), asumsi implisit.<br>**`p2`:** Relevansi fakta vs opini, resolusi paradoks, kualitas bukti pernyataan A & B. |
| `pu-01-05` | 5 Skala Kepastian `[INTI]` | `V4B` | 1 | TUNTAS (3 pola) | Matriks batas *Pasti Benar/Salah* vs *Mungkin Benar/Salah* vs *Tidak Relevan*; Uji 1 premis berlapis; Kasus tabel/grafik. |
| `pu-02-01` | Logika Proposisi `[INTI]` | `V1A` | 1 | TUNTAS (4 pola) | Arah panah *Jika* vs *Hanya jika*; Pola *Kecuali/Tanpa*; Biimplikasi 2 arah; Kalimat syarat majemuk *dan/atau*. |
| `pu-02-02` | Ekuivalensi & Negasi `[INTI]` | `V1A` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1` (Ekuivalensi):** Kontraposisi, ubah implikasi ke disjungsi ($\neg p \lor q$), jebakan konvers/invers.<br>**`p2` (Negasi):** Negasi implikasi ($p \land \neg q$), De Morgan *dan↔atau*, negasi kuantor & batas angka. |
| `pu-02-03` | Penarikan Kesimpulan `[INTI]` | `V1A` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1` (Sah):** Modus ponens & tollens, silogisme hipotetis 3 premis, silogisme disjungtif.<br>**`p2` (Jebakan):** *Affirming consequent*, *denying antecedent*, gabungan implikasi + kuantor. |
| `pu-02-04` | Kuantor & Diagram Venn `[INTI]` | `V1A` `+VISUAL_FIRST` | 1 | TUNTAS (4 pola) | Irisan *semua* + *sebagian*; Eksklusi *tidak ada*; 3 himpunan tanpa 2 kata *semua*; Kuantor numerik (*mayoritas*). |
| `pu-02-05` | Penalaran Analitik `[PENGAYAAN]` | `V2B` | 2 | `p1`: 2 pola<br>`p2`: 3 pola | **`p1`:** Pengurutan linear & penjadwalan blokir hari.<br>**`p2`:** Kombinasi inklusi-eksklusi, matriks atribut, susunan melingkar dasar. |
| `pu-03-01` | Pola Bilangan & Deret `[INTI]` | `V2A` | 1 | TUNTAS (4 pola) | Barisan bertingkat; Larik ganda selang-seling; Operasi campuran & Fibonacci; Pecahan/kontekstual. |
| `pu-03-02` | Pola Gambar & Spasial `[PENGAYAAN]` | `V2A` `+VISUAL_FIRST` | 1 | TUNTAS (3 pola) | Aritmetika bangun geometri angka; Matriks $3\times3$ / $4\times4$; Kode simbol & luas arsir spasial. |
| `pu-03-03` | Operasi Hitung Cepat `[INTI]` | `V2A` | 1 | TUNTAS (4 pola) | Estimasi pecahan/desimal/persen; Kali silang pecahan besar; Manipulasi $a^2-b^2$; Perubahan persen bertingkat. |
| `pu-03-04` | Perbandingan Senilai & Berbalik `[INTI]` | `V2A` | 1 | TUNTAS (4 pola) | Proporsi senilai multi-tahap; Berbalik nilai & proyek terhenti/interupsi; Gabungan 3 variabel; Laju kerja bersama. |
| `pu-03-05` | Interpretasi Data `[INTI]` | `V3` `+VISUAL_FIRST` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1`:** Persen pertumbuhan grafik, konversi *pie chart*, tabel silang multi-variabel.<br>**`p2`:** Ekstrapolasi linear, jebakan 2 sumbu Y & kumulatif vs harian, keputusan kriteria berlapis. |

### B. Pengetahuan & Pemahaman Umum (`PPU`) — 14 Sub-bab → 16 Episode *(Voice: `Sulafat / ID_STD`)*

| Sub-bab | Judul & Prioritas | Sub-Format & Modifier | Parts | Tier / Target | Pembagian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `ppu-01-01` | Makna Leksikal, Gramatikal & Kontekstual `[INTI]` | `V1A` | 1 | TUNTAS (3 pola) | Makna istilah serapan kontekstual; Pergeseran akibat imbuhan; Denotatif vs konotatif & idiom/kolokasi. |
| `ppu-01-02` | Sinonim, Antonim, Homonim & Polisemi `[INTI]` | `V1A` | 1 | TUNTAS (4 pola) | Sinonim/antonim jaga nuansa; Polisemi antar-kalimat; Homonim/homofon/homograf; Medan makna. |
| `ppu-01-03` | *(Gab. `01-03+04`)* Umum-Khusus & Pergeseran Makna `[PENGAYAAN]` | `V1A` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1`:** Hipernim perangkum, hiponim penjelas, pleonasme umum+khusus.<br>**`p2`:** Perluasan/penyempitan makna, nilai rasa kata, ungkapan kias & pergeseran setara. |
| `ppu-02-01` | Afiksasi & Makna Imbuhan `[INTI]` *(K-T-S-P di PBM)* | `V1B` | 1 | RINGKAS (3 kontras) | Kesamaan makna imbuhan (`peN-an`, `ke-an`, `ber-`); Pembeda `-kan` vs `-i` & aktif-pasif; Perubahan kelas kata *(katalog ke Tabel Web)*. |
| `ppu-02-02` | Kata Ulang & Majemuk `[INTI]` | `V1B` | 1 | RINGKAS (3 kontras) | Kesamaan makna reduplikasi; Majemuk kias vs lugas; Kemubaziran jamak ganda *(katalog ke Tabel Web)*. |
| `ppu-02-03` | Pola Frasa Inti-Penjelas DM/MD `[INTI]` | `V1A` | 1 | TUNTAS (3 pola) | Pola DM vs MD identik; Pola hubungan makna setara; Pemenggalan batas frasa & perbaikan ambigu. |
| `ppu-02-04` | Kelompok Kata & Makna Sebidang `[INTI]` | `V1A` | 1 | RINGKAS (3 pola) | Analogi frasa antar-paragraf; Kelompok kata tak sebidang; Kesejajaran bentuk & frasa pragmatis. |
| `ppu-03-01` | Pola Dasar Kalimat S-P-O-K-Pel `[INTI]` | `V1A` | 1 | TUNTAS (4 pola) | Pola dasar identik; Objek vs Pelengkap; Kalimat inversi P-S; Anak kalimat pengganti fungsi & penyederhanaan. |
| `ppu-03-02` | Kalimat Inti & Transformasi `[INTI]` | `V1A` | 1 | TUNTAS (3 pola) | Mencari inti S-P/S-P-O murni; Perluasan aposisi; Penggabungan & pemecahan kalimat majemuk. |
| `ppu-03-03` | Kelogisan & Kepaduan Kalimat `[INTI]` | `V1A` | 1 | TUNTAS (3 pola) | Subjek tak logis; Kesesuaian sebab-akibat/pertentangan; Maksud tersirat & perbaikan kalimat rancu. |
| `ppu-03-04` | Kalimat Pasif & Aktif `[PENGAYAAN]` | `V1A` | 1 | RINGKAS (3 pola) | Pasif kanonik (`di-`) vs pasif persona; Makna `ter-` & `ke-an`; Konsistensi pelaku aktif-pasif. |
| `ppu-04-01` | *(Gab. `04-01+02`)* Ide Pokok & Kepaduan Paragraf `[INTI]` | `V4A` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1`:** Deduktif/induktif/campuran, kalimat utama vs penjelas, topik 2 paragraf & prediksi transisi.<br>**`p2`:** Deteksi kalimat sumbang, rujukan pronomina, urutan kalimat acak & pemecahan paragraf. |
| `ppu-04-03` | Sikap, Nada & Tujuan Penulis `[INTI]` | `V4A` | 1 | TUNTAS (3 pola) | Sikap/keberpihakan penulis; Tujuan komunikatif; Kata evaluatif pembentuk nada & sasaran pembaca. |
| `ppu-04-04` | Bahasa Panda `[INTI]` | `V2B` | 1 | TUNTAS (4 pola) | Urutan sintaksis/DM terbalik; Morfem kala/jamak/negasi; Penerjemahan kalimat baru; Dekonstruksi majemuk. |

### C. Pemahaman Bacaan & Menulis (`PBM`) — 14 Sub-bab → 14 Episode *(Voice: `Sulafat / ID_STD`)*

| Sub-bab | Judul & Prioritas | Sub-Format & Modifier | Parts | Tier / Target | Pembagian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `pbm-01-01` | Huruf Kapital & Miring `[INTI]` | `V1B` | 1 | RINGKAS (4 kontras) | Geografi diri vs jenis; Gelar/jabatan dengan/tanpa nama; Bangsa/bahasa/sejarah; Miring istilah vs lembaga + judul *(katalog ke Web)*. |
| `pbm-01-02` | Kata Depan, Partikel & Gabungan `[INTI]` | `V1B` | 1 | RINGKAS (4 kontras) | `di/ke` pisah vs sambung; 12 `pun` baku vs pisah; Gabungan berimbuhan awal vs awal-akhir; Bentuk terikat `non-ASEAN` *(katalog ke Web)*. |
| `pbm-01-03` | Kata Serapan, Baku & **K-T-S-P** `[INTI]` | `V1B` | 1 | TUNTAS (4 kontras) | **Peluluhan K-T-S-P & pengecualian konsonan rangkap**; Jebakan fonologis (*hakikat/risiko*); Akhiran serapan EYD V; Pasangan *mengubah/memengaruhi* *(katalog ke Web)*. |
| `pbm-01-04` | Angka & Bilangan `[PENGAYAAN]` | `V1B` | 1 | RINGKAS (3 kontras) | 1 kata vs >1 kata; Awal kalimat & `250 juta`; Bilangan tingkat, `-an` & satuan/mata uang *(katalog ke Web)*. |
| `pbm-02-01` | Titik, Koma, Titik Koma & **Singkatan** `[INTI]` | `V1B` | 1 | TUNTAS (4 kontras) | Anak mendahului induk; Koma `tetapi/melainkan/sedangkan` vs larangan `bahwa/karena`; Antarkalimat/aposisi/Oxford; Titik koma & **titik singkatan/gelar/tahun** *(katalog ke Web)*. |
| `pbm-02-02` | Titik Dua, Hubung, Pisah & **Elipsis** `[PENGAYAAN]` | `V1B` | 1 | RINGKAS (4 kontras) | Titik dua akhir lengkap vs larangan; Hubung (`-`) vs Pisah (`—`); **Tanda elipsis (`...`)** *(katalog ke Web)*. |
| `pbm-02-03` | Tanda Petik & Kurung `[PENGAYAAN]` | `V1B` | 1 | RINGKAS (3 kontras) | Petik dua kutipan/judul/istilah; Petik tunggal makna/petikan dalam petikan; Tanda kurung *(katalog ke Web)*. |
| `pbm-03-01` | Konjungsi Intrakalimat `[INTI]` | `V1B` | 1 | RINGKAS (3 kontras) | Relasi logis subordinatif; Larangan koordinatif awal kalimat; Eliminasi konjungsi ganda (*Meskipun...tetapi*) *(katalog ke Web)*. |
| `pbm-03-02` | Konjungsi Antarkalimat `[INTI]` | `V1B` | 1 | RINGKAS (3 kontras) | Pertentangan (*Namun,*); Konsekuensi (*Oleh sebab itu,*); Penguatan (*Selain itu,*) & uji arah gagasan *(katalog ke Web)*. |
| `pbm-03-03` | Konjungsi Korelatif & Preposisi `[INTI]` | `V1B` | 1 | RINGKAS (3 kontras) | Pasangan korelatif baku; Idiom preposisional (*berdasarkan*, *terdiri atas*); Preposisi rusak fungsi S/O *(katalog ke Web)*. |
| `pbm-04-01` | Perbaikan Kalimat Efektif & Ambigu `[INTI]` | `V1A` | 1 | TUNTAS (4 pola) | Hilang S/P akibat preposisi; Kehematan/pleonasme; Interferensi *di mana/yang mana*; Ambiguitas urutan + cek gabungan. |
| `pbm-04-02` | Penggabungan & Pemisahan Kalimat `[INTI]` | `V1A` | 1 | RINGKAS (3 pola) | Gabung dengan pelesapan subjek; Jaga relasi kausal/kronologis; Pecah kalimat *run-on*. |
| `pbm-04-03` | Melengkapi Rumpang Paragraf `[INTI]` | `V4A` | 1 | TUNTAS (3 pola) | Kalimat rumpang awal/tengah/akhir; Frasa/kata berimbuhan rumpang; Pengisi celah logika antar-kalimat. |
| `pbm-04-04` | Judul, Pengurutan & Penyisipan `[INTI]` | `V4A` | 1 | TUNTAS (3 pola) | Judul tepat cakupan + kapital EYD V; Urutan kalimat acak; Posisi penyisipan & kalimat penutup. |

### D. Pengetahuan Kuantitatif (`PK`) — 22 Sub-bab → 42 Episode *(Voice: `Varo / ID_STD`)*

| Sub-bab | Judul & Prioritas | Sub-Format & Modifier | Parts | Tier / Target | Pembagian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `pk-01-01` | Sifat Bilangan `[INTI]` | `V2A` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1`:** Paritas & tanda, keterbagian/modulo/digit satuan, bilangan berurutan & digit $10a+b$.<br>**`p2`:** Prima & banyak faktor, hubungan KPK-FPB ($a\cdot b$), pecahan/desimal berulang. |
| `pk-01-02` | Eksponen, Akar & **Logaritma Dasar** `[INTI]` | `V2A` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1`:** Banding pangkat besar, manipulasi basis sama, **logaritma dasar & konversi sifat**.<br>**`p2`:** Rasionalisasi & akar bersusun, eksponen bentuk kuadrat, akar bersarang tak hingga. |
| `pk-01-03` | Operasi Aljabar & Pemfaktoran `[INTI]` | `V2A` | 2 | `p1`: 2 pola<br>`p2`: 3 pola | **`p1`:** Identitas kuadrat/kubik, aljabar simetris resiprokal ($x+1/x$).<br>**`p2`:** Pecahan rasional, sistem non-linear tanpa cari individu, maks/min kuadrat sempurna. |
| `pk-01-04` | Persamaan & Pertidaksamaan Linear + Mutlak `[INTI]` | `V2A` | 2 | `p1`: 3 pola<br>`p2`: 2 pola | **`p1`:** SPL parameter syarat solusi, pertidaksamaan rasional (penyebut $\neq 0$), rentang pertidaksamaan gabungan.<br>**`p2` *(Pengayaan)*:** Persamaan & pertidaksamaan nilai mutlak (interpretasi jarak). |
| `pk-01-05` | Persamaan & Fungsi Kuadrat `[INTI]` | `V2A` `+VISUAL_FIRST (p3)` | **3** | `p1`: 2 pola<br>`p2`: 2 pola<br>`p3`: 2 pola | **`p1`:** Teorema Vieta & ekspresi simetris akar, menyusun PK baru.<br>**`p2`:** Diskriminan & definit positif/negatif, pertidaksamaan kuadrat & letak akar.<br>**`p3` (`+VISUAL_FIRST`):** Grafik parabola/puncak/tanda $a,b,c$, kedudukan garis vs parabola. |
| `pk-02-01` | Relasi, Domain & Range `[INTI]` | `V2A` | 1 | TUNTAS (4 pola) | Domain alami akar/pecahan; Range domain terbatas; *Piecewise* & implisit; Satu-satu, genap & ganjil. |
| `pk-02-02` | Fungsi Komposisi & Invers `[INTI]` | `V2A` | 2 | `p1`: 2 pola<br>`p2`: 3 pola | **`p1`:** Evaluasi komposisi/invers (rumus/tabel/grafik), cari fungsi pembentuk $f$ atau $g$.<br>**`p2`:** Invers rasional & kuadrat, sifat $(f\circ g)^{-1}$, komposisi berulang pola siklik. |
| `pk-02-03` | Operasi Fungsi Simbol Baru `[INTI]` | `V2A` | 1 | TUNTAS (4 pola) | Simbol biner bersarang; Operasi bersyarat; Cari variabel $x$; Uji sifat komutatif/asosiatif/identitas. |
| `pk-02-04` | Barisan & Deret `[INTI]` | `V2A` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1`:** Aritmetika ($U_n=S_n-S_{n-1}$), suku tengah & sisipan, transisi aritmetika↔geometri.<br>**`p2`:** Rasio & hasil kali geometri, deret tak hingga ($|r|<1$), rekurensi & pola siklik. |
| `pk-02-05` | Algoritma Diagram Alir / Flowchart `[INTI]` | `V2B` `+VISUAL_FIRST` | 1 | TUNTAS (4 pola) | *Single-pass*; Percabangan *If-Else*; *Looping* 3–5 iterasi; *Backtracking* cari input. |
| `pk-03-01` | Himpunan & Diagram Venn `[INTI]` | `V2A` `+VISUAL_FIRST` | 2 | `p1`: 3 pola<br>`p2`: 2 pola | **`p1`:** Inklusi-eksklusi 2 & 3 himpunan, komplemen & selisih, baca arsiran 3 himpunan.<br>**`p2`:** Maks/min irisan, kardinalitas *power set* ($2^n$) bersyarat. |
| `pk-03-02` | Pencacahan, Permutasi & Kombinasi `[INTI]` | `V2A` | **3** | `p1`: 2 pola<br>`p2`: 2 pola<br>`p3`: 2 pola | **`p1`:** Aturan perkalian & *filling slots* (syarat angka, ganjil/genap, batas $K$, tanpa ulang).<br>**`p2`:** Permutasi berdampingan vs terpisah, permutasi unsur sama & siklis.<br>**`p3`:** Kombinasi pemilihan tim/kuota/konflik, kombinatorika geometri. |
| `pk-03-03` | Peluang Majemuk & Bersyarat `[INTI]` | `V2A` | **3** | `p1`: 2 pola<br>`p2`: 2 pola<br>`p3`: 2 pola | **`p1`:** Peluang klasik kombinasi tanpa pengembalian, empiris & frekuensi harapan.<br>**`p2`:** Saling lepas vs tidak saling lepas, saling bebas & komplemen ("minimal satu").<br>**`p3`:** Peluang bersyarat $P(A|B)$ berurutan & tabel kontingensi dua arah. |
| `pk-04-01` | Ukuran Pemusatan + **Data Berkelompok** `[INTI]` | `V2A` `+VISUAL_FIRST` | 2 | `p1`: 3 pola<br>`p2`: 2 pola | **`p1`:** Variabel hilang mean/median/modus, maks/min data bulat, *outlier* & aljabar subset.<br>**`p2`:** Distribusi frekuensi tunggal/batang, **mean/median/modus data berkelompok**. |
| `pk-04-02` | Ukuran Penyebaran `[PENGAYAAN]` | `V2A` | 1 | TUNTAS (4 pola) | Kombinasi jangkauan-mean-median; Kuartil & IQR; Variansi/simpangan baku; Banding simpangan tanpa hitung. |
| `pk-04-03` | Perubahan Data & Rata-rata Gabungan `[INTI]` | `V2A` | 1 | TUNTAS (4 pola) | Rata-rata gabungan & rasio anggota; Tambah/ganti data; Transformasi linear $ax+b$; Koreksi salah catat. |
| `pk-05-01` | Sudut & Garis Sejajar `[INTI]` | `V2A` `+VISUAL_FIRST` | 1 | TUNTAS (4 pola) | Transversal & garis bantu zig-zag; Sudut dalam/luar segitiga; Poligon & lingkaran; Aljabar sudut. |
| `pk-05-02` | Bangun Datar `[INTI]` | `V2A` `+VISUAL_FIRST` | **3** | `p1`: 2 pola<br>`p2`: 2 pola<br>`p3`: 3 pola | **`p1`:** Luas arsiran gabungan persegi/segitiga/lingkaran, juring & tembereng.<br>**`p2`:** Pythagoras/tripel/garis tinggi, sifat segi empat & garis singgung lingkaran.<br>**`p3`:** Rasio luas segitiga tinggi sama, kesebangunan/kekongruenan, efek skala pada keliling/luas. |
| `pk-05-03` | Bangun Ruang `[INTI]` | `V2A` `+VISUAL_FIRST` | **3** | `p1`: 2 pola<br>`p2`: 2 pola<br>`p3`: 2 pola | **`p1`:** Volume & luas sisi datar (kubus, balok, prisma, limas), diagonal bidang & ruang.<br>**`p2`:** Volume & luas sisi lengkung (tabung, kerucut, bola), perubahan tinggi cairan.<br>**`p3`:** Bangun sebangun/bersarang (*inscribed*), jarak titik-titik & titik-garis 3D. |
| `pk-05-04` | Koordinat Kartesius & Garis Lurus `[INTI]` | `V2A` `+VISUAL_FIRST` | 2 | `p1`: 3 pola<br>`p2`: 2 pola | **`p1`:** Gradien sejajar/tegak lurus, titik potong/jarak/pembagi ruas, luas poligon garis.<br>**`p2`:** Sistem pertidaksamaan linear (DHP & optimum), jarak titik-garis & pencerminan dasar. |
| `pk-06-01` | Transformasi Geometri `[PENGAYAAN]` | `V2A` `+VISUAL_FIRST` | 2 | `p1`: 2 pola<br>`p2`: 2 pola | **`p1`:** Translasi (titik/garis/parabola) & refleksi ($x, y, y=x, y=-x$).<br>**`p2`:** Rotasi ($90^\circ, -90^\circ, 180^\circ$) & dilatasi (koordinat + dampak luas $k^2$). |
| `pk-06-02` | Trigonometri Segitiga Siku-Siku `[PENGAYAAN]` | `V2A` `+VISUAL_FIRST` | 1 | TUNTAS (3 pola) | Rasio $\sin,\cos,\tan$ dari 2 sisi; Sudut istimewa; Segitiga siku-siku bersusun. |

### E. Literasi dalam Bahasa Indonesia / LIP (`LBI`) — 11 Sub-bab → 11 Episode *(Voice: `Sulafat / ID_STD`)*

| Sub-bab | Judul & Prioritas | Sub-Format & Modifier | Parts | Tier / Target | Pembagian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `lbi-01-01` | Pencarian Fakta & Data Langsung `[INTI]` | `V4A` | 1 | TUNTAS (3 pola) | Sebab/pelaku/mekanisme tersurat; Definisi & klasifikasi; Kronologi/tahapan & ekstraksi data. |
| `lbi-01-02` | Verifikasi Pernyataan & Matriks B-S `[INTI]` | `V4A` | 1 | TUNTAS (4 pola) | Parafrasa BENAR; *Exception* TIDAK SESUAI; Matriks Benar-Salah; Asumsi luar & distorsi kuantor. |
| `lbi-01-03` | Pokok Bahasan Tiap Paragraf `[INTI]` | `V4A` | 1 | RINGKAS (3 pola) | Inti 1 paragraf; Peta alur topik lintas paragraf; Pencarian lokasi subtopik & payung judul. |
| `lbi-02-01` | Simpulan Implisit & Prediksi `[INTI]` | `V4A` | 1 | TUNTAS (4 pola) | Inferensi pasti benar; Prediksi dampak; Solusi kebijakan; Gabung 2 paragraf & maksud pakar. |
| `lbi-02-02` | Hubungan Antarparagraf & Antarteks `[INTI]` | `V4A` | 1 | TUNTAS (4 pola) | Fungsi retoris paragraf; Banding Teks 1 vs 2; Sintesis 2 teks; Kuatkan/lemahkan klaim Teks 1. |
| `lbi-02-03` | Kredibilitas, Opini & Fakta `[INTI]` | `V4A` | 1 | TUNTAS (4 pola) | Fakta terukur vs opini; Evaluasi metodologi riset; Bias & kredibilitas; Kecukupan bukti & asumsi. |
| `lbi-02-04` | Infografik & Teks Multimodal `[INTI]` | `V4A` `+VISUAL_FIRST` | 1 | TUNTAS (4 pola) | Sinkron teks vs grafik; Temukan anomali angka; Simpulan integratif; Prediksi berbasis aturan tabel. |
| `lbi-03-01` | *(Gab. `03-01+02` + Puisi)* Teks Sastra & Puisi `[PENGAYAAN]` | `V4A` | 1 | TUNTAS (4 pola) | Tema/konflik/amanat; Makna kias & citraan puisi; Watak dramatik + kutipan bukti; Alur & prediksi tokoh. |
| `lbi-03-03` | Literasi Teks Saintek & Kesehatan `[INTI]` | `V4A` | 1 | TUNTAS (4 pola) | Mekanisme proses alam/medis; Variabel & kelompok kontrol; Keterbatasan riset; Verifikasi klaim *(glosarium mikro di Web)*. |
| `lbi-03-04` | Literasi Teks Soshum, Ekonomi & Kebijakan `[INTI]` | `V4A` | 1 | TUNTAS (4 pola) | Kausalitas sosial/demografi; Dinamika ekonomi; Dampak kebijakan per kelompok; Sintesis pro-kontra *(glosarium mikro di Web)*. |
| `lbi-03-05` | Literasi Teks Ulasan (*Review Text*) `[INTI]` | `V4A` | 1 | RINGKAS (3 pola) | Kekhasan paparan objek; Akurasi kelebihan/kekurangan; Argumen evaluatif & banding 2 pengulas. |

### F. Literasi dalam Bahasa Inggris (`LBE`) — 8 Sub-bab → 9 Episode *(Voice: `Sulafat / LBE_BILINGUAL`)*

| Sub-bab | Judul & Prioritas | Sub-Format & Modifier | Parts | Tier / Target | Pembagian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `lbe-01-01` | *(Gab. `01-01+03-05`)* Main Idea, Topic, Summary & Conclusion `[INTI]` | `V4A` `+BILINGUAL_EN` | 1 | TUNTAS (4 pola) | Primary topic vs detail trap; Specific paragraph main idea; Best title scope balance; Overall summary & thread consensus. |
| `lbe-01-02` | *(Gab. `01-02+03-02`)* Purpose, Tone, Attitude & Bias `[INTI]` | `V4A` `+BILINGUAL_EN` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1` (Purpose):** Overall communicative purpose, rhetorical purpose of detail/sentence function, commenter purpose in thread.<br>**`p2` (Tone & Bias):** Author's tone spectrum, commenter attitude, detecting bias via diction *(daftar nada di Web)*. |
| `lbe-01-03` | *(Gab. `01-03+03-03`)* Organization, Audience & Prediction `[PENGAYAAN]` | `V4A` `+BILINGUAL_EN` | 1 | TUNTAS (4 pola) | Intended audience/source; Overall structure; Paragraph relation; Preceding/following prediction & sentence insertion. |
| `lbe-02-01` | *(Gab. `02-01+02-02`)* Stated, Unstated Details & Exceptions `[INTI]` | `V4A` `+BILINGUAL_EN` | 1 | TUNTAS (4 pola) | TRUE paraphrase & causal detail; Matching commenters; True/False/Not Given matrix; Negative factual (*EXCEPT*). |
| `lbe-02-03` | Restating/Paraphrasing + **Hedging & Inversion** `[INTI]` | `V1A` `+BILINGUAL_EN` | 1 | TUNTAS (4 pola) | Core clause restatement; Conditional/causal equivalence; **Hedging & Inversion grammar traps**; Commenter core summary. |
| `lbe-02-04` | Pronoun Reference, Contextual Vocab & Modals `[INTI]` | `V1A` `+BILINGUAL_EN` | 1 | TUNTAS (4 pola) | Polysemous academic words; Idioms & phrasal verbs; Pronoun/demonstrative reference; Pragmatic modals (*must/might/should*). |
| `lbe-03-01` | Logical Inferences & Predictions `[INTI]` | `V4A` `+BILINGUAL_EN` | 1 | TUNTAS (4 pola) | Strict logical inference; Unstated assumptions; Outcome prediction; Data & chart integration inference. |
| `lbe-03-04` | Paired Passages & **Passage-Thread Hybrid** `[INTI]` | `V4A` `+BILINGUAL_EN` | 1 | TUNTAS (4 pola) | Text 1 vs Text 2 relation; Agreement/disagreement & author response; Shared conclusions; **Passage-Thread Hybrid synthesis**. |

### G. Penalaran Matematika (`PM`) — 15 Sub-bab → 22 Episode *(Voice: `Varo / ID_STD`)*

| Sub-bab | Judul & Prioritas | Sub-Format & Modifier | Parts | Tier / Target | Pembagian Sub-Pola per Episode |
| :--- | :--- | :--- | :---: | :--- | :--- |
| `pm-01-01` | Untung, Rugi, Diskon & Pajak `[INTI]` | `V3` | 2 | `p1`: 3 pola<br>`p2`: 3 pola | **`p1`:** Diskon bertingkat/cashback/Beli M Gratis N, banding vendor, PPN/PB1/service charge.<br>**`p2`:** Margin bersih, BEP dengan barang rusak, bruto-neto-tara. |
| `pm-01-02` | Bunga Tunggal, Majemuk & Cicilan `[INTI]` | `V3` | 1 | TUNTAS (4 pola) | Tunggal vs majemuk (+ pajak bunga); Kredit flat/DP/penalti; Banding dua penawaran; Depresiasi aset. |
| `pm-01-03` | Rasio, Proporsi, Skala & Gear `[INTI]` | `V3` | 1 | TUNTAS (4 pola) | Campuran larutan/komposisi; Skala peta & luas ($k^2$); Kurs jual/beli & dosis; Bagi hasil & *gear ratio*. |
| `pm-01-04` | Optimasi Biaya & Anggaran `[INTI]` | `V3` | 1 | TUNTAS (4 pola) | Kombinasi paket biaya minimum; Tarif progresif/berjenjang; Kuota min-maks pos; *Fixed* vs *variable cost*. |
| `pm-02-01` | SPLDV & SPLTV Kontekstual `[INTI]` | `V3` | 1 | TUNTAS (4 pola) | Bundling/tiket/nutrisi; Keseimbangan timbangan; Kombinasi langsung $x+y+z$; Kendala bulat (*Diophantine*). |
| `pm-02-02` | Pemodelan Fungsi Linear & Kuadrat `[INTI]` | `V3` `+VISUAL_FIRST` | 2 | `p1`: 3 pola<br>`p2`: 2 pola | **`p1` (Kuadrat):** Lintasan parabolik, optimasi harga vs pembeli, luas pagar menempel dinding.<br>**`p2` (Linear):** Penawaran-permintaan & ekuilibrium, titik potong dua fungsi biaya. |
| `pm-02-03` | Laju, Kecepatan, Debit & Kerja `[INTI]` | `V3` `+VISUAL_FIRST` | 2 | `p1`: 3 pola<br>`p2`: 2 pola | **`p1` (Gerak):** Berpapasan & susul-menyusul, kecepatan rata-rata & arus sungai, grafik $s\text{-}t$ / $v\text{-}t$.<br>**`p2` (Debit & Kerja):** Tangki masuk vs bocor, produktivitas kerja bersama & shift. |
| `pm-02-04` | Barisan, Eksponensial & **Piecewise** `[INTI]` | `V3` | 2 | `p1`: 3 pola<br>`p2`: 2 pola | **`p1` (Barisan):** Aritmetika kontekstual, bola memantul (deret tak hingga), **piecewise sequence**.<br>**`p2` (Eksponensial):** Pertumbuhan (bakteri/info) & peluruhan (waktu paruh/obat). |
| `pm-03-01` | Pythagoras, Trigonometri & **Roda Berputar** `[INTI]` | `V3` `+VISUAL_FIRST` | 2 | `p1`: 3 pola<br>`p2`: 2 pola | **`p1`:** Sudut elevasi/depresi, Pythagoras 2D/3D (tangga/kabel), navigasi arah mata angin.<br>**`p2`:** Kemiringan *ramp*/sabuk katrol, **roda berputar & lintasan keliling**. |
| `pm-03-02` | Luas & Volume Bangun Gabungan `[INTI]` | `V3` `+VISUAL_FIRST` | 2 | `p1`: 3 pola<br>`p2`: 2 pola | **`p1`:** Kebutuhan material (cat/keramik/tenda), luas lahan + jalur, pengemasan kotak dalam kontainer.<br>**`p2`:** Pipa berongga & massa jenis ($\rho=m/V$), perpindahan volume cairan antar-wadah. |
| `pm-03-03` | Kesebangunan Bayangan & Peta `[PENGAYAAN]` | `V3` `+VISUAL_FIRST` | 1 | TUNTAS (4 pola) | Bayangan/cermin; Dinamika bayangan berjalan; Lebar sungai (patok); Fotografi lensa/proyektor. |
| `pm-03-04` | Zona Waktu, Jadwal Siklik & Rute `[INTI]` | `V3` | 1 | TUNTAS (4 pola) | Konversi WIB/WITA/WIT/UTC; Durasi multi-transit; Jadwal siklik KPK/modulo; Optimasi rute. |
| `pm-04-01` | Grafik, Tabel & Statistik `[INTI]` | `V3` `+VISUAL_FIRST` | 2 | `p1`: 3 pola<br>`p2`: 2 pola | **`p1`:** Statistik deskriptif survei, indeks tertimbang (IPK/seleksi), perubahan akibat anggota baru.<br>**`p2`:** Baca *scatter/boxplot/histogram*/2 sumbu, evaluasi klaim berita vs tabel. |
| `pm-04-02` | Peluang & Keputusan Data `[INTI]` | `V3` | 1 | TUNTAS (4 pola) | Roda putar/dadu kustom; Peluang bersyarat tabel kontingensi; Sistem gugur/*best-of-three*; Banding risiko. |
| `pm-04-03` | Nilai Harapan & Kombinatorika `[PENGAYAAN]` | `V3` | 1 | TUNTAS (4 pola) | *Expected value* $E(X)$; Keputusan rasional; Sandi/PIN/pelat/kursi; *Round-robin* $\binom{n}{2}$ & paket rute. |

---

## 4. Kontrak Teknis `remotion_web/` (Siap Dibangun Antigravity)

Seluruh **135 episode** wajib dapat dirender dari **1 proyek Remotion modular (`remotion_web/`)** tanpa 1 baris kode React kustom per episode.

### A. Daftar 14 Komponen Visual Modular (Kunci Props)
**Komponen Kerangka Universal (semua episode):**
1. `DirectOpener` — props: `{ mode: 'trap_sentence'|'broken_sentence'|'math_trap'|'rules_direct'|'question_first'|'dual_claim', headline, stimulusText, highlightSpan, verdictBadge }`.
2. `ChapterHeader` — props: `{ subtes, episodeTitle, activeIndex, totalChapters, activeLabel }` (pill atas permanen agar video 5–7 mnt terstruktur).
3. `QuickCheckBar` — props: `{ prompt, options[], countdownSec: 5|7, answerIndex, briefReason }` (wajib aba-aba lisan *"Pause dulu kalau butuh waktu"* sebelum bar hitung mundur).
4. `EndCard` — statis tepat `2,0 detik` menampilkan `skolace.my.id`, **0 CTA lisan**.

**Komponen Panggung Isi (dipanggil sesuai Sub-Format):**
5. `RuleContrastDiff` (`V1A, V1B, V4B`) — props: `{ label, wrongText, wrongHighlight, rightText, rightHighlight, reasonTag }`.
6. `LogicArrowVenn` (`V1A`) — props: `{ kind: 'arrow_chain'|'syntax_slots'|'venn_2'|'venn_3', nodes[], edges[], activeStep }`.
7. `CatalogPointerBanner` (`V1B`) — props: `{ tableName, totalRulesCount, noteText }` (strip penunjuk Companion Table bawah `<video>`).
8. `StepMathBoard` (`V2A, V3`) — props: `{ formulaHeader, domainCondition?, steps: [{ latex, reasonMicro, isBoundaryCase? }], activeStep }`.
9. `GeoGraphCanvas` (`+VISUAL_FIRST` di `V2A, V3, V4A, V2B`) — props: `{ svgMarkup | plotSpec, callouts[], activeHighlightId }` (mendukung SVG valid `viewBox` & grafik parametrik).
10. `LiveTraceTable` (`V2B`) — props: `{ columns[], rows[][], activeRow, activeCell?, noteMicro }`.
11. `DataFilterCard` (`V3`) — props: `{ rawSnippet, struckNoise[], extractedFacts: [{ label, value, unit }] }`.
12. `ThreeStageModel` (`V3`) — props: `{ activeStage: 1|2|3|4, dataSummary, modelLatex, resultLatex, realityCheckNote }`.
13. `XRaySnippetBox` (`V4A`, + sub-komponen `DistractorStrikeList`) — props: `{ questionTarget, snippetText, evidenceHighlight, microGlossary?: [{ en, id }], distractors: [{ label, text, trapType, struck: boolean }] }`.
14. `DecisionMatrixCard` (`V4B`) — props: `{ premiseText, rows: [{ status, condition, active }], testClaim, verdictNote }`.

### B. Kontrak `scene.json` Anti-Bloat (Level Blok/Segmen TTS)
- **Target ukuran:** **±120–220 baris per episode** (pangkas drastis dari 2.400 baris v3).
- **Sinkronisasi level segmen:** Pergantian visual dipicu oleh `startSec` & `endSec` hasil *timestamp* segmen audio TTS (0 `anticipation_ms` per kata).
- **Skema JSON Inti:**
```json
{
  "episode_id": "pu-02-02-p2",
  "sub_format": "V1A",
  "modifiers": [],
  "voice": "Varo",
  "style_key": "ID_STD",
  "audio_file": "pu-02-02-p2.mp3",
  "fps": 30,
  "width": 1280,
  "height": 720,
  "chapters": [
    { "index": 1, "label": "Negasi Implikasi", "startSec": 14.2 }
  ],
  "blocks": [
    {
      "id": "b1_open",
      "startSec": 0.0,
      "endSec": 14.2,
      "component": "DirectOpener",
      "props": {
        "mode": "trap_sentence",
        "headline": "Membantah Kalimat 'Jika... Maka...'",
        "stimulusText": "Jika hujan, jalan licin.",
        "highlightSpan": "Bukan: Jika hujan, jalan tidak licin.",
        "verdictBadge": "Salah Kaprah Umum"
      }
    }
  ]
}
```
- **Tipografi Aman Layar HP 720p (Portrait ~360px):** 1 tema netral kontras tinggi, font judul ≥44px, font isi/rumus KaTeX ≥30–34px, **maks. 20–25 kata aktif bersamaan**, ruang kosong ≥30%, dan penanda status tidak hanya mengandalkan warna (wajib ikon `✓` / `✕` atau label tegas).

---

## 5. Rencana Uji Coba Canary (7 Episode = 1 per Sub-Format) & Gerbang Lulus

Sebelum menulis naskah massal, uji **7 Episode Canary** yang masing-masing menembak 1 Sub-Format:

| No | Episode Canary | Sub-Format | Hal Spesifik yang Diuji |
| :---: | :--- | :---: | :--- |
| **1** | `pu-02-02-p2` *(Negasi Implikasi, De Morgan & Kuantor)* | **`V1A`** | Opening `trap_sentence`, `LogicArrowVenn` + `RuleContrastDiff`, ketajaman 3 sub-pola (~200 kata/pola). |
| **2** | `pbm-01-03` *(Kata Baku & K-T-S-P)* | **`V1B`** | Disiplin **tidak membaca katalog**, 4 kontras 1-titik-ubah, `CatalogPointerBanner` ke Tabel Web, durasi ≤4:30. |
| **3** | `pk-01-05-p3` *(Grafik Parabola & Garis Singgung)* | **`V2A +VISUAL_FIRST`** | Visual grafik dulu (`GeoGraphCanvas`), langkah KaTeX vertikal (`StepMathBoard`) + kasus batas. |
| **4** | `pk-02-05` *(Flowchart Bilangan)* | **`V2B +VISUAL_FIRST`** | Opening `rules_direct` (0 intro), sinkronisasi diagram alir + `LiveTraceTable` iterasi & *backtracking*. |
| **5** | `pm-01-03` *(Rasio, Proporsi & Skala)* | **`V3`** | `DataFilterCard` (coret *noise*) → `ThreeStageModel` → cek satuan & pembulatan realita. |
| **6** | `lbe-01-01` *(Main Idea & Summary gabungan)* | **`V4A +BILINGUAL_EN`** | `question_first`, keterbacaan `XRaySnippetBox` 1–2 kalimat Inggris di HP, `DistractorStrikeList`, audio bilingual. |
| **7** | `pu-01-05` *(5 Skala Kepastian)* | **`V4B`** | `dual_claim`, `DecisionMatrixCard` 5 baris non-melingkar, uji 3–4 kasus batas pada 1 premis tunggal. |

### Pembagian Kerja Efisien (Antigravity vs `@Utbk-Mcp`)
1. **Antigravity (Gunakan sisa limit 1 hari untuk kode):** Bangun proyek `remotion_web/` di `d:\audio final` lengkap dengan **14 komponen modular** sesuai kontrak Bagian 4 + 7 *mock* `scene.json` dummy (1 per Sub-Format) + tes `npx remotion render` 720p sampai lulus visual di layar HP.
2. **`@Utbk-Mcp` (Setelah limit AGY habis):** Tulis & audit 7 naskah Canary berbasis file `content/{subtes}/{kode}.json` yang sudah direvisi (`cek_hp`/`final`), kunci `video/master_produksi_v4.csv` (135 baris), lalu lanjut produksi batch per subtes.

### 9 Gerbang Lulus Biner (Go/No-Go Skala 135 Episode)
1. **Opening Tepat Sub-Format:** ≤15 detik, 0 hook klise AI, sesuai `mode` sub-formatnya.
2. **Kepadatan Lolos Rumus Beat-Sheet:** 100–150 kata/kontras (`V1B`) atau 170–250 kata/sub-pola (`V1A/V2/V3/V4`); nol sub-pola loncat, nol pengulangan muter-muter.
3. **Batas Durasi Sehat:** `V1B` 3:00–4:30 mnt; non-`V1B` 4:00–7:30 mnt (0 video lewat 8 menit).
4. **Anti-Redundansi Layar:** Maks. 25 kata aktif bersamaan; layar ≠ salinan mentah audio.
5. **Keterbacaan HP 720p:** Semua teks, rumus KaTeX, SVG, tabel iterasi, dan X-Ray terbaca jelas di mode portrait ~360px tanpa *pinch-zoom*.
6. **Akurasi 100%:** 0 salah logika/hitung/EYD V/KBBI VI, 0 bocor sub-bab sebelah.
7. **Zero Custom Code per Episode:** Seluruh 7 Canary dirender dari 1 template `remotion_web/` + `scene.json` ≤220 baris.
8. **Audio, Kuis & Outro Bersih:** 0 CTA lisan, pelafalan wajar, jeda kuis 5/7 detik + aba-aba *pause*, EndCard `skolace.my.id` tepat 2,0 detik.
9. **Ukuran File R2 Efisien:** Rata-rata ≤15–22 MB per episode 720p (`+faststart`, lancar di jaringan HP).

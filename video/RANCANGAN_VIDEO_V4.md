# RANCANGAN VIDEO SKOLACE v4.1 — Klasifikasi Final, Budget Sub-Pola & Kontrak Remotion

Dokumen ini merupakan **Single Source of Truth (SSOT) isi, klasifikasi, pembagian episode, dan spesifikasi komponen visual** untuk seluruh **99 sub-bab aktif (139 episode)** video pembelajaran SkolAce. Spesifikasi wadah teknis tetap mengacu ke `docs/KONTEKS_VIDEO_FINAL.md` (MP4 `1280x720` 30 fps, H.264 `+faststart`, AAC 96 kbps, 1 template Remotion modular `remotion_web/`, Cloudflare R2, 0 CTA lisan, EndCard `skolace.my.id` 2,0 detik, Dual-Layer HTML di bawah `<video>`).

---

## 1. Diagnosis & Koreksi 3 Cacat Kritis v4.0

1. **Klasifikasi 4 Format terlalu kasar → Dipecah menjadi 7 Sub-Format + 3 Visual Modifier.**
   - `V1` lama mencampur *Logika Formal/Sintaksis* dengan *Katalog Hafalan EYD/KBBI* → dipecah ke **`V1A`** dan **`V1B`**.
   - `V2` lama mencampur *Aljabar/Geometri* dengan *Simulasi Flowchart/Analitik/Bahasa Panda* → dipecah ke **`V2A`** dan **`V2B`**.
   - `V4` lama mencampur *X-Ray Bacaan* dengan *Matriks Batas Keputusan* (Skala Kepastian, T/F/NG, Fakta-Opini) → dipecah ke **`V4A`** dan **`V4B`**.
   - `lbi-02-04` (Infografik) dipindahkan ke **`V3`**; `lbe-02-03` (Paraphrasing) & `lbe-02-04` (Reference/Modals/Vocab) dipindahkan ke **`V1A`**.
2. **Penjelasan rawan terlalu singkat atau muter-muter → Dikunci dengan Beat Sheet & Anggaran Kata per Sub-Pola.**
   - Durasi video tidak lagi ditentukan secara arbitrer, melainkan **dihitung otomatis dari jumlah sub-pola inti** (`160–240 kata/sub-pola` untuk materi *process/tricky*; `110–150 kata/kontras` untuk filter katalog `V1B`).
3. **Larangan `total_parts = 3` memaksa bab raksasa jadi sesak → Dihapus & diganti aturan Beban Kognitif.**
   - **Hard Ceiling 1 Episode:** maks. **3 sub-pola berat** (atau 4 kontras ringan `V1B`) dan maks. **7:00 menit (~1.080 kata)**.
   - Pemecahan **3 Part (`p1–p3`)** diizinkan khusus untuk **6 sub-bab raksasa** yang secara objektif memiliki **3 model mental independen** (`pk-01-05`, `pk-03-02`, `pk-03-03`, `pk-05-02`, `pk-05-03`, `pm-02-03`), sedangkan katalog datar (`pbm-01-01`, `pbm-01-02`, `ppu-02-02`) justru dipadatkan menjadi **1 Part (80/20)** karena daftar utuhnya sudah berada di Companion Table HTML.

---

## 2. Klasifikasi 7 Sub-Format Video + 3 Visual Modifier

### A. Matriks 7 Sub-Format Inti (Total: 99 Sub-bab | 139 Episode)

| Kode | Nama Sub-Format | Jumlah | Pola Opening Wajib (`0:00–0:15`, 35–45 kata) | Struktur Alur Inti | Komponen Remotion Utama |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **V1A** | **Mekanika Logika & Sintaksis** | 18 sb / 23 ep | `TRAP_INTUITION`: 1 kalimat salah intuisi sehari-hari → langsung tunjuk salah kaprahnya. | 1. Opening → 2. Model Mental/Arah Logika (30 dtk) → 3. Bedah 2–3 Sub-Pola + Syarat Runtuh (`160–240 kata/pola`) → 4. Micro-Check. | `DirectOpener`, `ChapterPill`, `LogicArrowVenn`, `RuleContrastDiff`, `QuickCheckBar` |
| **V1B** | **Filter Katalog Kaidah (80/20)** | 12 sb / 14 ep | `BROKEN_SENTENCE`: 1 kalimat rusak → langsung lingkari 1–2 salah fatal (**0 definisi teori**). | 1. Opening → 2. Langsung Bedah 3–4 Kontras Fatal *Salah vs Benar* 1 titik ubah (`110–150 kata/kontras`) → 3. Lempar Katalog Utuh ke Tabel Web + Micro-Check. | `DirectOpener`, `ChapterPill`, `RuleContrastDiff`, `QuickCheckBar` *(+ `MOD_COMPANION_BRIDGE`)* |
| **V2A** | **Aljabar & Geometri Visual** | 24 sb / 43 ep | `BOUNDARY_TRAP`: 1 kesalahan fatal tanda/syarat/sketsa (mis. bagi nol, lupa negatif, salah skala $k^2$). | 1. Opening → 2. Sketsa/Pola Inti Dulu (35 dtk) → 3. Bedah 2–3 Sub-Pola Vertikal (*1 baris = 1 langkah + alasan kausal* + kasus batas) → 4. Micro-Check. | `DirectOpener`, `ChapterPill`, `StepMathBoard`, `GeoGraphCanvas`, `QuickCheckBar` |
| **V2B** | **Simulasi, Pelacakan & Dekoding** | 4 sb / 5 ep | `RULES_DIRECT`: Langsung tampilkan aturan/sandi/flowchart (**0 intro teori**). | 1. Opening → 2. Eksekusi Simulasi Langkah demi Langkah (*Live Trace / Sejajar Morfem*) → 3. Putaran Jebakan (iterasi/blokir/majemuk) → 4. Micro-Check. | `DirectOpener`, `ChapterPill`, `LiveTraceTable`, `GeoGraphCanvas`, `QuickCheckBar` |
| **V3** | **Pemodelan Cerita & Data Real-World** | 17 sb / 27 ep | `REALITY_TRAP`: 1 angka/satuan/grafik dunia nyata yang menipu (mis. `3,2 bus`, diskon `50%+20%`, 2 sumbu Y). | 1. Opening → 2. Saring 3–4 Data Kunci (coret *noise*) → 3. Alur 3 Tahap (`Data → Model → Hitung & Cek Realita Satuan`) untuk 2–3 variasi → 4. Micro-Check. | `DirectOpener`, `ChapterPill`, `DataFilterCard`, `ThreeStageModel`, `StepMathBoard`, `GeoGraphCanvas`, `QuickCheckBar` |
| **V4A** | **X-Ray Wacana & Autopsi Pengecoh** | 20 sb / 22 ep | `QUESTION_FIRST`: Tampilkan **pertanyaan soal dulu** (jangan baca teks dari awal). | 1. Opening → 2. 1 Kriteria Keputusan (30 dtk) → 3. Zoom X-Ray 1–2 Kalimat Bukti + Autopsi 2–3 Pengecoh (*too broad / extreme / out of scope / distorsi*) → 4. Micro-Check. | `DirectOpener`, `ChapterPill`, `XRaySnippetBox`, `DistractorStrikeList`, `QuickCheckBar` |
| **V4B** | **Matriks Batas Keputusan** | 4 sb / 5 ep | `EDGE_PAIR`: 1 premis singkat + 2 pernyataan mirip yang status kebenarannya beda tipis. | 1. Opening → 2. Tampilkan Matriks Batas Tegas (mis. 5 Skala Kepastian / T-F-NG / Fakta-Opini) → 3. Uji 3 Kasus Batas pada Premis Sama → 4. Micro-Check. | `DirectOpener`, `ChapterPill`, `DecisionBoundaryMatrix`, `XRaySnippetBox`, `QuickCheckBar` |

### B. 3 Visual Modifier (Flag Boolean di `scene.json` — Tanpa Menambah Format)
1. **`MOD_VISUAL_GRAPH`**: Mengaktifkan `GeoGraphCanvas` (Geometri 2D/3D, Grafik Parabola/Garis, Grafik $s\text{-}t / v\text{-}t$, Pie/Scatter/Infografik, Venn 3 himpunan).
2. **`MOD_BILINGUAL_EN`**: Mengaktifkan mode kutipan Inggris autentik (1–2 kalimat) + *gloss* mikro 1–3 kata kunci di layar; audio tetap bahasa Indonesia natural dengan pelafalan istilah Inggris bersih (`style_key: LBE_BILINGUAL`). Wajib untuk seluruh 8 sub-bab LBE.
3. **`MOD_COMPANION_BRIDGE`**: Menampilkan *badge* visual `"Tabel / Daftar Lengkap di Bawah Video"` sebelum `EndCard` agar video tidak berubah menjadi pembacaan hafalan datar (wajib untuk seluruh `V1B` & sub-bab berkatalog rumus).

---

## 3. Aturan Ketajaman Penyampaian (Beat Sheet & Anti-Muter)

Seluruh naskah audio menggunakan tempo natural **145–155 kata/menit** (~2,5 kata/detik) dengan aturan pembagian kata deterministik:

| Blok Episode | Jatah Kata | Durasi | Aturan Ketat |
| :--- | :---: | :---: | :--- |
| **1. Direct Opening** | 35–45 kata | 0:12–0:18 | Wajib ikuti `opening_pattern` sub-formatnya. Dilarang definisi buku paket, pertanyaan retoris (*"Pernahkah kamu..."*), atau seruan klise (*"Mari kuasai!"*). |
| **2. Model Mental / Aturan Inti** | 60–90 kata *(V1B/V2B: 0–30 kata)* | 0:25–0:35 | Maks. 1 kalimat/kerangka inti. Pada `V1B` dan `V2B`, lewati teori umum dan langsung masuk sub-pola 1. |
| **3. Inti per Sub-Pola (`N` pola)** | **160–240 kata/pola** *(V1B: 110–150)* | 1:05–1:35/pola | Wajib tepat **3 ketukan mikro**: (a) mekanisme 1–2 kalimat, (b) 1 contoh *clean numbers*/kalimat, (c) 1 titik jebakan/kasus batas. **Dilarang mengulang aturan di pembuka–isi–penutup.** |
| **4. Micro-Check + EndCard** | 90–110 kata + jeda | 0:45–0:55 | Tepat 1 soal biner/1-langkah + aba-aba *"Pause dulu kalau butuh waktu"* + bar hitung mundur **5 dtk** (verbal) atau **7 dtk** (hitung ringan) + `EndCard` `skolace.my.id` **2,0 dtk** (0 CTA lisan). |

### Tier Durasi Otomatis (Berdasarkan Jumlah Sub-Pola)
* **RINGKAS (`3:30–4:30` mnt | ~520–680 kata):** 2 sub-pola *process*, atau 3 kontras katalog `V1B`.
* **TUNTAS (`4:45–6:00` mnt | ~700–920 kata):** 3 sub-pola *process*, atau 4 kontras katalog `V1B`.
* **TUNTAS-PADAT (`6:00–7:00` mnt | ~900–1.080 kata):** 4 sub-pola ringan yang masih 1 model mental tunggal.
* **Aturan Pecah Episode (`total_parts`):**
  * **`1 Part` (65 sub-bab):** 1 model mental dengan ≤3 sub-pola berat (atau katalog `V1B` 80/20).
  * **`2 Part` (28 sub-bab):** 2 model mental berbeda atau 4–6 sub-pola berat yang melampaui batas ~1.080 kata / 7:00 menit.
  * **`3 Part` (6 sub-bab):** Khusus bab raksasa yang memuat **3 rumpun mekanika independen** (`pk-01-05`, `pk-03-02`, `pk-03-03`, `pk-05-02`, `pk-05-03`, `pm-02-03`).

---

## 4. Peta Produksi Lengkap — 99 Sub-Bab Aktif → 139 Episode

### Ringkasan Distribusi Lintas Subtes

| Subtes | Sub-Bab Aktif | 1 Part | 2 Part | 3 Part | Total Episode | Voice / Style |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **PU** | 15 | 8 | 7 | 0 | **22** | Varo / `ID_STD` |
| **PPU** | 14 *(2 gabung)* | 12 | 2 | 0 | **16** | Sulafat / `ID_STD` |
| **PBM** | 14 | 12 | 2 | 0 | **16** | Sulafat / `ID_STD` |
| **PK** | 22 | 8 | 9 | 5 | **41** | Varo / `ID_STD` |
| **LIP (LBI)** | 11 *(1 gabung)* | 11 | 0 | 0 | **11** | Sulafat / `ID_STD` |
| **LBE** | 8 *(4 gabung)* | 7 | 1 | 0 | **9** | Sulafat / `LBE_BILINGUAL` |
| **PM** | 15 | 7 | 7 | 1 | **24** | Varo / `ID_STD` |
| **TOTAL** | **99** | **65** | **28** | **6** | **139** | — |

### 4.1 Penalaran Umum (PU — 15 Sub-bab → 22 Episode)

| Kode | Topik & Pemecahan Part | Format | Modifier | Jml Sub-Pola | Rincian Sub-Pola Inti | Tier / Durasi |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `pu-01-01` | Generalisasi | `V4A` | — | 3 | Sampel→populasi; tren kualitatif & kuantor sebagian/semua; *hasty generalization* | TUNTAS (~5:00) |
| `pu-01-02` | Analogi | `V4A` | — | 3 | Analogi mekanisme fungsional; proporsional sebab-akibat; *false analogy* | TUNTAS (~5:00) |
| `pu-01-03` | Kausalitas (`p1`: Arah & 5 Opsi \| `p2`: Korelasi & Faktor) | `V1A` | `COMP` | 2 + 3 | `p1`: Format 5 opsi baku, kausalitas berantai vs terbalik \| `p2`: Korelasi vs kausalitas, *common cause*, sebab utama vs tambahan | `p1` RINGKAS \| `p2` TUNTAS |
| `pu-01-04` | Evaluasi Argumen (`p1`: Kuat/Lemah/Asumsi \| `p2`: Paradoks & Bukti) | `V4A` | — | 3 + 3 | `p1`: *Strengthen*, *weaken* jembatan, asumsi implisit \| `p2`: Resolusi paradoks, fakta vs opini, kualitas bukti A/B | `p1` TUNTAS \| `p2` TUNTAS |
| `pu-01-05` | Skala Kepastian (`p1`: Pasti & Tak Cukup \| `p2`: Mungkin & Tabel) | `V4B` | `COMP` | 3 + 2 | `p1`: Pasti Benar, Pasti Salah, Tak Cukup/Tidak Relevan \| `p2`: Batas tipis Mungkin Benar vs Mungkin Salah, skala berbasis tabel | `p1` TUNTAS \| `p2` RINGKAS |
| `pu-02-01` | Logika Proposisi & Kalimat Syarat | `V1A` | `COMP` | 4 | Konjungsi/disjungsi; arah panah $P\to Q$ (*hanya jika/tanpa/kecuali*); biimplikasi; syarat majemuk verbal | TUNTAS-PADAT (~6:30) |
| `pu-02-02` | Ekuivalensi & Negasi (`p1`: Ekuivalensi \| `p2`: Negasi Tricky) | `V1A` | `COMP` | 3 + 3 | `p1`: Kontraposisi, ubah ke disjungsi, jebakan invers/konvers \| `p2`: De Morgan dan/atau, negasi implikasi $P\land\neg Q$, negasi kuantor & batas angka | `p1` TUNTAS \| `p2` TUNTAS |
| `pu-02-03` | Penarikan Kesimpulan (`p1`: Pola Valid \| `p2`: Sesat Pikir & Kuantor) | `V1A` | `COMP` | 3 + 3 | `p1`: Ponens/Tollens, silogisme 3 premis, silogisme disjungtif \| `p2`: *Affirming consequent*, *denying antecedent*, gabung implikasi-kuantor | `p1` TUNTAS \| `p2` TUNTAS |
| `pu-02-04` | Logika Kuantor & Diagram Venn | `V1A` | `GRAPH`, `COMP` | 4 | Irisan universal-eksistensial; eksklusi himpunan; 3 himpunan tanpa kata *semua*; kuantor numerik mayoritas | TUNTAS-PADAT (~6:30) |
| `pu-02-05` | Penalaran Analitik (`p1`: Linear & Jadwal \| `p2`: Matriks & Inklusi) | `V2B` | — | 2 + 2 | `p1`: Urutan linear, penjadwalan blokir hari \| `p2`: Matriks atribut, syarat inklusi-eksklusi *(melingkar berat dipangkas)* | `p1` TUNTAS \| `p2` TUNTAS |
| `pu-03-01` | Pola Bilangan & Deret | `V2A` | — | 4 | Bertingkat; larik ganda selang-seling; campuran/Fibonacci modifikasi; pecahan & prediksi periode | TUNTAS (~6:00) |
| `pu-03-02` | Pola Gambar & Spasial Numerik `[PENGAYAAN]` | `V2B` | `GRAPH` | 3 | Aritmetika bangun tunggal; matriks baris-kolom; pengkodean simbol & luas diarsir | TUNTAS (~5:00) |
| `pu-03-03` | Operasi Hitung & Aritmetika Dasar | `V2A` | — | 4 | Estimasi cepat pecahan/persen; kali silang; prioritas & selisih kuadrat; persentase bertingkat | TUNTAS (~5:30) |
| `pu-03-04` | Perbandingan Senilai & Berbalik Nilai | `V2A` | — | 4 | Senilai multi-tahap; berbalik nilai & interupsi proyek; gabungan 3 variabel; laju kerja bersama | TUNTAS-PADAT (~6:30) |
| `pu-03-05` | Interpretasi Data (`p1`: Grafik/Pie/Tabel \| `p2`: Tren & 2 Sumbu) | `V3` | `GRAPH`, `COMP` | 3 + 3 | `p1`: % pertumbuhan tertinggi, sudut/persen pie chart, tabel silang \| `p2`: Ekstrapolasi tren, jebakan 2 sumbu Y/kumulatif, keputusan optimal tabel | `p1` TUNTAS \| `p2` TUNTAS |

### 4.2 Pengetahuan & Pemahaman Umum (PPU — 14 Sub-bab Aktif → 16 Episode)

| Kode | Topik & Pemecahan Part | Format | Modifier | Jml Sub-Pola | Rincian Sub-Pola Inti | Tier / Durasi |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `ppu-01-01` | Makna Leksikal, Gramatikal, Kontekstual & Idiom | `V1A` | — | 3 | Makna kontekstual serapan; denotatif vs konotatif; idiom & kolokasi tetap | TUNTAS (~5:00) |
| `ppu-01-02` | Relasi Makna (Sinonim, Antonim, Polisemi vs Homonim) | `V1A` | `COMP` | 4 | Sinonim/antonim kontekstual; kolokasi medan makna; uji polisemi vs homonim/homofon/homograf | TUNTAS-PADAT (~6:00) |
| `ppu-01-03` | Hipernim-Hiponim, Pergeseran Makna & Nilai Rasa *(+ `ppu-01-04`)* | `V1A` | `COMP` | 4 | Hipernim-hiponim & pleonasme umum-khusus; perluasan/penyempitan makna; nilai rasa halus vs kasar; kias kontekstual | TUNTAS-PADAT (~6:00) |
| `ppu-02-01` | Afiksasi (`p1`: `-kan/-i` & Kelas Kata \| `p2`: Peta Makna Imbuhan) *(K-T-S-P pindah ke PBM)* | `V1B` | `COMP` | 3 + 3 | `p1`: `-kan` vs `-i`, aktif-pasif bentukan kata, tes kelas kata \| `p2`: Makna `ke-an/ber-/ter-`, `peN-` vs `pe-` (`peN-an` vs `per-an`), trik kesamaan makna | `p1` RINGKAS \| `p2` TUNTAS |
| `ppu-02-02` | Kata Ulang & Kata Majemuk *(pangkas istilah dwilingga/dwipurwa)* | `V1B` | `COMP` | 3 | Makna gramatikal kata ulang & pleonasme jamak; majemuk idiomatis vs lugas; kesamaan pola kata majemuk | RINGKAS (~4:30) |
| `ppu-02-03` | Pola Frasa Inti-Penjelas (DM/MD) *(pangkas endosentris/eksosentris)* | `V1A` | `COMP` | 3 | Pola inti-pewatas DM vs MD identik; pemenggalan batas frasa kalimat panjang; frasa ambigu & hubungan makna | TUNTAS (~5:15) |
| `ppu-02-04` | Kelompok Kata & Pasangan Makna Sebidang `[PENGAYAAN]` | `V1A` | — | 3 | Analogi frasa; deteksi kata menyimpang tak sebidang; kesejajaran bentuk kelompok kata | RINGKAS (~4:15) |
| `ppu-03-01` | Pola Dasar Kalimat (S-P-O-K-Pel) | `V1A` | `COMP` | 4 | Uji Objek vs Pelengkap (tes pasif); pola inversi P-S; anak kalimat pengisi fungsi; reduksi kalimat panjang | TUNTAS-PADAT (~6:30) |
| `ppu-03-02` | Kalimat Inti & Transformasi Kalimat | `V1A` | — | 3 | Ekstraksi inti S-P/S-P-O murni; perluasan aposisi; penggabungan/pemecahan kalimat majemuk | TUNTAS (~5:15) |
| `ppu-03-03` | Kelogisan Kalimat & Kepaduan Makna | `V1A` | — | 3 | Ketidaklogisan subjek-predikat; relasi sebab-akibat/pertentangan antarklausa; perbaikan kalimat rancu | TUNTAS (~5:00) |
| `ppu-03-04` | Kalimat Pasif & Aktif | `V1A` | `COMP` | 3 | Pasif kanonik `di-` vs persona `ku-/saya`; pasif `ter-` & `ke-an`; konsistensi pelaku kalimat majemuk | TUNTAS (~5:00) |
| `ppu-04-01` | Ide Pokok & Kepaduan Paragraf *(+ `ppu-04-02`)* (`p1`: Ide Pokok \| `p2`: Kohesi/Sumbang) | `V4A` | `COMP` | 3 + 3 | `p1`: Gagasan utama deduktif/induktif, kalimat utama vs penjelas, topik 2 paragraf \| `p2`: Kalimat sumbang, rujukan pronomina, urut kalimat/pecah paragraf | `p1` TUNTAS \| `p2` TUNTAS |
| `ppu-04-03` | Sikap, Nada & Tujuan Penulis | `V4A` | `COMP` | 3 | Diksi evaluatif penanda sikap/nada; tujuan komunikatif; identifikasi sasaran pembaca | TUNTAS (~4:45) |
| `ppu-04-04` | Bahasa Panda (Morfologi & Sintaksis Buatan) `[PENGAYAAN]` | `V2B` | — | 4 | Pemetaan urutan sintaksis; analisis afiks/partikel kala-jamak-negasi; terjemahan kalimat baru; dekonstruksi kalimat majemuk | TUNTAS-PADAT (~6:30) |

### 4.3 Pemahaman Bacaan & Menulis (PBM — 14 Sub-bab Aktif → 16 Episode)

| Kode | Topik & Pemecahan Part | Format | Modifier | Jml Sub-Pola | Rincian Sub-Pola Inti | Tier / Durasi |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `pbm-01-01` | Huruf Kapital & Huruf Miring *(80/20 katalog di web)* | `V1B` | `COMP` | 4 | Geografi nama diri vs jenis; gelar/sapaan dengan vs tanpa nama; judul/lembaga; miring istilah asing vs lembaga asing | TUNTAS (~5:15) |
| `pbm-01-02` | Kata Depan, Partikel `-pun` & Gabungan Kata | `V1B` | `COMP` | 4 | `di/ke` preposisi vs prefiks; 12 konjungsi `-pun` vs bermakna *juga*; gabungan kata 1 vs 2 imbuhan; bentuk terikat `non-/pasca-` | TUNTAS (~5:30) |
| `pbm-01-03` | Kata Baku, Serapan & Peluluhan K-T-S-P *(+ K-T-S-P)* | `V1B` | `COMP` | 4 | Peluluhan K-T-S-P & pengecualian konsonan rangkap; uji akar kata (`ubah→mengubah`); jebakan fonologis; akhiran serapan EYD V | TUNTAS (~5:30) |
| `pbm-01-04` | Penulisan Angka & Bilangan `[PENGAYAAN]` | `V1B` | `COMP` | 3 | 1–2 kata vs rincian; bilangan awal kalimat & besar sebagian huruf; bilangan tingkat `XX/ke-20/-an` & satuan | RINGKAS (~4:00) |
| `pbm-02-01` | Tanda Koma, Titik Koma & Titik *(+ Singkatan)* (`p1`: Koma Struktural \| `p2`: Antarkalimat, `;` & `.`) | `V1B` | `COMP` | 3 + 3 | `p1`: Anak-induk kalimat, `tetapi/melainkan` vs larangan `bahwa/karena`, aposisi \| `p2`: Koma antarkalimat-perincian, titik koma kompleks, titik singkatan/gelar | `p1` RINGKAS \| `p2` RINGKAS |
| `pbm-02-02` | Titik Dua, Hubung, Pisah & Elipsis/Garis Miring `[PENGAYAAN]` | `V1B` | `COMP` | 4 | Titik dua kalimat tuntas vs larangan setelah verba; hubung vs pisah; elipsis & garis miring | RINGKAS (~4:30) |
| `pbm-02-03` | Tanda Petik & Tanda Kurung `[PENGAYAAN]` | `V1B` | `COMP` | 3 | Petik dua kutipan/judul artikel vs miring buku; petik tunggal; kurung singkatan | RINGKAS (~3:45) |
| `pbm-03-01` | Konjungsi Intrakalimat | `V1B` | `COMP` | 3 | Subordinatif kausal/konsesif/syarat; larangan `dan/tetapi/sedangkan` awal kalimat formal; konjungsi ganda `meskipun...tetapi` | RINGKAS (~4:15) |
| `pbm-03-02` | Konjungsi Antarkalimat | `V1B` | `COMP` | 3 | Pertentangan (`namun/akan tetapi`); konsekuensi (`oleh sebab itu`); penguatan (`selain itu/bahkan`) + wajib koma | RINGKAS (~4:00) |
| `pbm-03-03` | Konjungsi Korelatif & Preposisi Tepat | `V1B` | `COMP` | 3 | Pasangan baku (`bukan...melainkan`, `tidak hanya...tetapi juga`); idiom preposisi (`terdiri atas/bergantung pada`); preposisi pengabur subjek | RINGKAS (~4:15) |
| `pbm-04-01` | Kalimat Efektif (`p1`: Cacat Struktur \| `p2`: Cacat Makna) | `V1A` | `COMP` | 3 + 3 | `p1`: Tanpa S/P akibat preposisi/konjungsi, kesejajaran (*paralelisme*), `di mana/yang mana` \| `p2`: Pleonasme, ketidaklogisan S-P, ambiguitas frasa | `p1` TUNTAS \| `p2` TUNTAS |
| `pbm-04-02` | Penggabungan & Pemisahan Kalimat | `V1A` | — | 3 | Gabung + pelesapan subjek; jaga arah kausalitas; pecah *run-on sentence* | TUNTAS (~4:45) |
| `pbm-04-03` | Melengkapi Rumpang dalam Paragraf | `V4A` | `COMP` | 3 | Kalimat rumpang awal/tengah/akhir; frasa/klausa rumpang; deretan kata berimbuhan sesuai konteks | TUNTAS (~5:00) |
| `pbm-04-04` | Judul, Pengurutan & Penyisipan Kalimat | `V4A` | `COMP` | 3 | Cakupan judul + kapital EYD V; pengurutan via rujukan; posisi penyisipan & penutup | TUNTAS (~5:00) |

### 4.4 Pengetahuan Kuantitatif (PK — 22 Sub-bab Aktif → 41 Episode)

| Kode | Topik & Pemecahan Part | Format | Modifier | Jml Sub-Pola | Rincian Sub-Pola Inti | Tier / Durasi |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `pk-01-01` | Sifat Bilangan (`p1`: Paritas & Modulo \| `p2`: Prima & Faktor) | `V2A` | — | 3 + 3 | `p1`: Paritas/tanda, modulo & digit satuan, bilangan berurutan \| `p2`: Prima & banyak faktor, KPK-FPB hasil kali, pecahan desimal berulang | `p1` TUNTAS \| `p2` TUNTAS |
| `pk-01-02` | Eksponen, Akar & Logaritma Dasar (`p1`: Eksponen \| `p2`: Akar & Log) | `V2A` | `COMP` | 3 + 3 | `p1`: Pangkat besar, manipulasi basis sama, persamaan eksponen \| `p2`: Rasionalisasi & akar bersusun, sifat dasar logaritma & syarat numerus | `p1` TUNTAS \| `p2` TUNTAS |
| `pk-01-03` | Operasi Aljabar & Pemfaktoran (`p1`: Identitas \| `p2`: Rasional/Kuadrat) | `V2A` | `COMP` | 2 + 3 | `p1`: Identitas kuadrat/kubik, simetris resiprokal \| `p2`: Pecahan rasional, sistem non-linear langsung, melengkapkan kuadrat | `p1` TUNTAS \| `p2` TUNTAS |
| `pk-01-04` | Persamaan & Pertidaksamaan Linear *(mutlak berat dipangkas)* | `V2A` | — | 3 | SPL parameter syarat solusi; pertidaksamaan rasional penyebut $\neq 0$; rentang pertidaksamaan gabungan | TUNTAS-PADAT (~6:15) |
| `pk-01-05` | Persamaan & Fungsi Kuadrat (**3 Part**: `p1` Vieta \| `p2` Diskriminan \| `p3` Parabola) | `V2A` | `GRAPH`, `COMP` | 2 + 3 + 2 | `p1`: Vieta & susun PK baru \| `p2`: Diskriminan, definit & pertidaksamaan/letak akar \| `p3`: Grafik parabola, titik puncak & garis singgung | `p1` TUNTAS \| `p2` TUNTAS \| `p3` TUNTAS |
| `pk-02-01` | Relasi, Domain & Range (`p1`: Domain/Range \| `p2`: Piecewise/Sifat) | `V2A` | `GRAPH` | 2 + 2 | `p1`: Domain alami akar/pecahan, range domain terbatas \| `p2`: *Piecewise*/implisit, uji injektif/genap-ganjil | `p1` TUNTAS \| `p2` RINGKAS |
| `pk-02-02` | Fungsi Komposisi & Invers (`p1`: Evaluasi \| `p2`: Invers & Siklik) | `V2A` | `COMP` | 2 + 3 | `p1`: Evaluasi rumus/tabel/grafik, cari fungsi pembentuk \| `p2`: Invers rasional/kuadrat, sifat $(f\circ g)^{-1}$, pola siklik | `p1` TUNTAS \| `p2` TUNTAS |
| `pk-02-03` | Operasi Fungsi Baru / Simbol Khusus `[PENGAYAAN]` | `V2A` | — | 3 | Simbol bersarang; simbol bersyarat; cari variabel & uji komutatif/identitas | TUNTAS (~5:00) |
| `pk-02-04` | Barisan & Deret (`p1`: Aritmetika \| `p2`: Geometri & Siklik) | `V2A` | `COMP` | 3 + 3 | `p1`: $U_n$–$S_n$, suku tengah/sisipan, transformasi ke geometri \| `p2`: Rasio/hasil kali suku, tak hingga konvergen, rekurensi siklik | `p1` TUNTAS \| `p2` TUNTAS |
| `pk-02-05` | Algoritma Diagram Alir (Flowchart) `[PENGAYAAN]` | `V2B` | — | 4 | Alur tunggal; percabangan `if-else`; *looping* 3–5 iterasi; *backtracking* cari input | TUNTAS-PADAT (~6:15) |
| `pk-03-01` | Himpunan & Diagram Venn (`p1`: Inklusi \| `p2`: Maks-Min & Daerah) | `V2A` | `GRAPH`, `COMP` | 2 + 3 | `p1`: Inklusi-eksklusi 2–3 himpunan, komplemen/selisih \| `p2`: Maks-min irisan, notasi daerah arsir 3 himpunan, kardinalitas $2^n$ | `p1` TUNTAS \| `p2` TUNTAS |
| `pk-03-02` | Kaidah Pencacahan (**3 Part**: `p1` Filling Slots \| `p2` Permutasi \| `p3` Kombinasi) | `V2A` | `COMP` | 2 + 3 + 2 | `p1`: Aturan perkalian & digit syarat angka 0/ganjil-genap \| `p2`: Berdampingan vs terpisah, unsur sama, siklis \| `p3`: Tim syarat kuota min/maks, kombinatorika geometri | `p1` TUNTAS \| `p2` TUNTAS \| `p3` TUNTAS |
| `pk-03-03` | Peluang (**3 Part**: `p1` Klasik \| `p2` Majemuk \| `p3` Bersyarat) | `V2A` | `COMP` | 2 + 3 + 2 | `p1`: Kombinasi tanpa pengembalian & frekuensi harapan \| `p2`: Saling lepas vs bebas & komplemen min. 1 \| `p3`: $P(A\|B)$ & tabel kontingensi | `p1` RINGKAS \| `p2` TUNTAS \| `p3` TUNTAS |
| `pk-04-01` | Ukuran Pemusatan *(+ Data Berkelompok)* | `V2A` | `COMP` | 4 | Variabel hilang mean/median/modus; maks-min data bulat; tabel frekuensi & data berkelompok; ketahanan median thd pencilan | TUNTAS-PADAT (~6:30) |
| `pk-04-02` | Ukuran Penyebaran | `V2A` | `COMP` | 4 | Syarat jangkauan-mean-median; kuartil & IQR; ragam/simpangan data kecil; estimasi simpangan terbesar tanpa hitung penuh | TUNTAS (~5:45) |
| `pk-04-03` | Perubahan Data & Gabungan Rata-Rata | `V2A` | `COMP` | 4 | Rata-rata gabungan; tambah/ganti data; efek $ax+b$ ke pemusatan vs penyebaran; koreksi salah catat | TUNTAS (~5:45) |
| `pk-05-01` | Sudut & Garis Sejajar | `V2A` | `GRAPH`, `COMP` | 4 | Transversal zig-zag; sudut luar segitiga/sama kaki; poligon & sudut lingkaran; aljabar sudut | TUNTAS-PADAT (~6:15) |
| `pk-05-02` | Bangun Datar (**3 Part**: `p1` Arsiran \| `p2` Segitiga \| `p3` Sebangun) | `V2A` | `GRAPH`, `COMP` | 2 + 2 + 2 | `p1`: Luas arsiran gabungan & garis singgung \| `p2`: Perbandingan luas segitiga tinggi sama & Pythagoras/garis tinggi \| `p3`: Kesebangunan/kongruen & skala luas $k^2$ | `p1` TUNTAS \| `p2` TUNTAS \| `p3` TUNTAS |
| `pk-05-03` | Bangun Ruang (**3 Part**: `p1` Sisi Datar \| `p2` Lengkung \| `p3` 3D) | `V2A` | `GRAPH`, `COMP` | 2 + 2 + 2 | `p1`: Kubus, balok, prisma, limas \| `p2`: Tabung, kerucut, bola & kenaikan cairan \| `p3`: Skala volume $k^3$/bersarang & diagonal bidang/ruang | `p1` TUNTAS \| `p2` TUNTAS \| `p3` TUNTAS |
| `pk-05-04` | Koordinat & Garis Lurus (`p1`: Gradien/Jarak \| `p2`: Luas & Optimum) *(jarak titik-garis berat dipangkas)* | `V2A` | `GRAPH`, `COMP` | 3 + 2 | `p1`: Gradien sejajar/tegak lurus, titik potong, jarak 2 titik \| `p2`: Luas bangun dibatasi garis, nilai optimum pertidaksamaan linear 2 variabel | `p1` TUNTAS \| `p2` TUNTAS |
| `pk-06-01` | Transformasi Geometri `[PENGAYAAN]` (`p1`: Translasi/Refleksi \| `p2`: Rotasi/Dilatasi) | `V2A` | `GRAPH`, `COMP` | 2 + 2 | `p1`: Translasi & refleksi titik/garis/parabola \| `p2`: Rotasi $90^\circ/180^\circ$ & dilatasi skala luas $k^2$ | `p1` TUNTAS \| `p2` RINGKAS |
| `pk-06-02` | Trigonometri Segitiga Siku-Siku `[PENGAYAAN]` | `V2A` | `GRAPH`, `COMP` | 3 | Sin/cos/tan dari 2 sisi; sudut istimewa $0^\circ–90^\circ$; segitiga siku-siku bersusun | TUNTAS (~5:15) |

### 4.5 Literasi Ilmu Pengetahuan / LBI (LIP — 11 Sub-bab Aktif → 11 Episode)

| Kode | Topik | Format | Modifier | Jml Sub-Pola | Rincian Sub-Pola Inti | Tier / Durasi |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `lbi-01-01` | Fakta & Data Langsung (*Scanning & Skimming*) | `V4A` | — | 3 | Pelaku/penyebab tersurat; kronologi proses; ekstraksi data angka teks panjang | RINGKAS (~4:30) |
| `lbi-01-02` | Verifikasi Pernyataan Sesuai/Tidak Sesuai | `V4B` | `COMP` | 3 | Parafrasa akurat vs distorsi kuantor/kausalitas; format EXCEPT; matriks Benar-Salah | TUNTAS (~5:15) |
| `lbi-01-03` | Pokok Bahasan Tiap Paragraf | `V4A` | — | 3 | Gagasan pokok 1 paragraf; alur lintas paragraf; judul payung besar vs *too narrow/broad* | RINGKAS (~4:30) |
| `lbi-02-01` | Simpulan Implisit & Prediksi Isi Teks | `V4A` | — | 3 | Inferensi pasti benar vs lompatan asumsi; sintesis fakta 2 paragraf; prediksi dampak/solusi | TUNTAS (~5:30) |
| `lbi-02-02` | Hubungan Antarparagraf & Antarteks | `V4A` | `COMP` | 3 | Fungsi retoris paragraf; titik temu/beda 2 teks; Teks 2 memperkuat/melemahkan Teks 1 | TUNTAS (~5:45) |
| `lbi-02-03` | Evaluasi Kredibilitas, Opini & Fakta | `V4B` | `COMP` | 3 | Fakta empiris vs opini; bias kepentingan/metodologi riset; kecukupan bukti & cacat logika | TUNTAS (~5:30) |
| `lbi-02-04` | Analisis Infografik & Teks Multimodal | `V3` | `GRAPH`, `COMP` | 3 | Sinkronisasi teks-grafik; deteksi anomali teks vs angka; prediksi kategori tabel berdasar aturan teks | TUNTAS (~5:30) |
| `lbi-03-01` | Teks Sastra & Puisi `[PENGAYAAN]` *(+ `lbi-03-02` + Puisi)* | `V4A` | `COMP` | 4 | Tema/konflik/amanat; watak dramatik & prediksi tokoh; alur/sudut pandang; makna simbolik puisi | TUNTAS-PADAT (~6:15) |
| `lbi-03-03` | Literasi Teks Saintek & Kesehatan | `V4A` | — | 3 | Mekanisme proses/eksperimen; variabel kontrol-perlakuan; keterbatasan riset & klaim medis | TUNTAS (~5:15) |
| `lbi-03-04` | Literasi Teks Soshum, Ekonomi & Kebijakan | `V4A` | — | 3 | Rantai sebab-akibat sosial/ekonomi; dampak kebijakan per kelompok; sintesis pro-kontra | TUNTAS (~5:15) |
| `lbi-03-05` | Literasi Teks Ulasan (*Review Text*) | `V4A` | — | 3 | Kelebihan/kekurangan berbasis bukti; opini evaluatif vs fakta objek; banding 2 pengulas | RINGKAS (~4:30) |

### 4.6 Literasi Bahasa Inggris (LBE — 8 Sub-bab Aktif → 9 Episode)

| Kode | Topik & Pemecahan Part | Format | Modifier | Jml Sub-Pola | Rincian Sub-Pola Inti | Tier / Durasi |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `lbe-01-01` | Main Idea, Topic & Summary *(+ `lbe-03-05`)* | `V4A` | `EN` | 3 | Primary topic vs detail trap; paragraph main idea/best title; best summary & thread consensus | TUNTAS (~5:15) |
| `lbe-01-02` | Author's Purpose, Tone, Attitude & Bias *(+ `lbe-03-02`)* | `V4A` | `EN`, `COMP` | 4 | Overall purpose; rhetorical function of detail/quote; tone (*skeptical/cautious/critical*); commenter attitude & bias | TUNTAS-PADAT (~6:15) |
| `lbe-01-03` | Audience, Text Organization & Prev/Next Para *(+ `lbe-03-03`)* | `V4A` | `EN`, `COMP` | 3 | Intended audience/source; text organization & flow; preceding/following paragraph via transition clues | TUNTAS (~5:30) |
| `lbe-02-01` | Stated Details (T/F/NG) & EXCEPT *(+ `lbe-02-02`)* | `V4B` | `EN`, `COMP` | 3 | Accurate paraphrase vs distortion; True/False/Not Given matrix; EXCEPT & thread contradiction | TUNTAS (~5:30) |
| `lbe-02-03` | Restating/Paraphrasing *(+ Hedging/Inversion)* | `V1A` | `EN` | 3 | Core clause & conditional/causal equivalence; *hedging* & *negative inversion*; commenter core argument | TUNTAS (~5:30) |
| `lbe-02-04` | Reference, Modals & Contextual Vocab (`p1`: Ref/Modals \| `p2`: Vocab/Idioms) | `V1A` | `EN`, `COMP` | 2 + 2 | `p1`: Pronoun/demonstrative tracing, pragmatic modals (*stance/hedging*) \| `p2`: Polysemous academic words, forum phrasal verbs/idioms | `p1` RINGKAS \| `p2` RINGKAS |
| `lbe-03-01` | Logical Inferences, Predictions & *Passage-Thread Hybrid* | `V4A` | `EN` | 4 | Strict inference vs assumption; unstated assumption; conditional prediction; *Passage-Thread Hybrid* & chart-text | TUNTAS-PADAT (~6:15) |
| `lbe-03-04` | Comparing Two Related Texts (*Paired Passages*) | `V4A` | `EN`, `COMP` | 3 | Relationship Text 1–2; points of agreement/disagreement; Text 2 response to Text 1 | TUNTAS (~5:30) |

### 4.7 Penalaran Matematika (PM — 15 Sub-bab Aktif → 24 Episode)

| Kode | Topik & Pemecahan Part | Format | Modifier | Jml Sub-Pola | Rincian Sub-Pola Inti | Tier / Durasi |
| :--- | :--- | :---: | :---: | :---: | :--- | :---: |
| `pm-01-01` | Aritmetika Sosial (`p1`: Pembeli—Promo & Pajak \| `p2`: Penjual—Margin/BEP/Neto) | `V3` | `COMP` | 3 + 3 | `p1`: Diskon bertingkat, cashback/beli M gratis N, PPN/PB1/service charge \| `p2`: Harga jual/margin, BEP barang rusak, bruto-neto-tara | `p1` TUNTAS \| `p2` TUNTAS |
| `pm-01-02` | Bunga, Cicilan & Depresiasi (`p1`: Tabungan \| `p2`: Kredit & Depresiasi) | `V3` | `COMP` | 2 + 3 | `p1`: Bunga tunggal vs majemuk, pajak bunga \| `p2`: Kredit flat/uang muka, bandingkan penawaran, depresiasi linear & % | `p1` RINGKAS \| `p2` TUNTAS |
| `pm-01-03` | Rasio, Proporsi, Skala & Roda Berputar (`p1`: Campuran/Kurs \| `p2`: Skala/Roda) | `V3` | `GRAPH`, `COMP` | 3 + 2 | `p1`: Pencampuran larutan, bagi hasil waktu, kurs jual-beli/satuan majemuk \| `p2`: Skala peta & luas $k^2$, rasio roda gigi/berputar | `p1` TUNTAS \| `p2` TUNTAS |
| `pm-01-04` | Optimasi Biaya & Perencanaan Anggaran | `V3` | — | 4 | Paket biaya min + pembulatan praktis; tarif progresif; kendala kuota min-maks; biaya tetap vs variabel | TUNTAS-PADAT (~6:30) |
| `pm-02-01` | SPLDV & SPLTV Kontekstual | `V3` | — | 3 | Pemodelan *bundling*/tiket; kombinasi langsung tanpa cari variabel individu; kendala bulat non-negatif | TUNTAS (~5:30) |
| `pm-02-02` | Pemodelan Fungsi (`p1`: Linear & Ekuilibrium \| `p2`: Parabola & Optimasi) | `V3` | `GRAPH` | 2 + 3 | `p1`: Fungsi biaya linear, ekuilibrium pasar \| `p2`: Lintasan parabolik, optimasi pendapatan kuadrat, luas pagar maksimum | `p1` RINGKAS \| `p2` TUNTAS |
| `pm-02-03` | Laju, Debit & Grafik (**3 Part**: `p1` Gerak \| `p2` Debit/Kerja \| `p3` Grafik Laju) | `V3` | `GRAPH`, `COMP` | 3 + 2 + 2 | `p1`: Berpapasan, susul-menyusul, kecepatan rata-rata/arus sungai \| `p2`: Debit keran vs bocor, kerja bersama beda shift \| `p3`: Kemiringan $s\text{-}t$ & luas $v\text{-}t$ | `p1` TUNTAS \| `p2` TUNTAS \| `p3` RINGKAS |
| `pm-02-04` | Barisan, Eksponensial & *Piecewise* `[PENGAYAAN]` (`p1`: Arit/Pantul/Piecewise \| `p2`: Eksponensial) | `V3` | `COMP` | 3 + 2 | `p1`: Susunan kursi/pipa, bola memantul, *piecewise sequence* \| `p2`: Pertumbuhan bakteri/info, peluruhan waktu paruh | `p1` TUNTAS \| `p2` RINGKAS |
| `pm-03-01` | Pythagoras & Trigonometri Terapan (`p1`: Elevasi/Navigasi \| `p2`: 3D & Ramp) | `V3` | `GRAPH` | 2 + 2 | `p1`: Sudut elevasi/depresi, navigasi mata angin \| `p2`: Tangga/kabel 2D–3D jarak terpendek, kemiringan ramp/sabuk katrol | `p1` TUNTAS \| `p2` TUNTAS |
| `pm-03-02` | Bangun Gabungan Fisik (`p1`: Material/Kemasan \| `p2`: Pipa & Cairan) | `V3` | `GRAPH` | 3 + 2 | `p1`: Cat/keramik bangun gabungan, pengemasan kontainer, luas jalur \| `p2`: Pipa berongga/massa jenis, perpindahan volume cairan | `p1` TUNTAS \| `p2` TUNTAS |
| `pm-03-03` | Kesebangunan pada Bayangan & Peta `[PENGAYAAN]` | `V3` | `GRAPH` | 3 | Bayangan/cermin datar; dinamika bayangan berjalan dari lampu; lebar sungai & proyektor | TUNTAS (~5:00) |
| `pm-03-04` | Waktu, Zona Waktu, Jadwal Siklik & Rute | `V3` | `GRAPH`, `COMP` | 4 | Konversi WIB/WITA/WIT/UTC; durasi multi-transit beda zona; jadwal siklik KPK/modulo; optimasi rute jam buka | TUNTAS-PADAT (~6:30) |
| `pm-04-01` | Grafik, Tabel & Statistik Kontekstual | `V3` | `GRAPH`, `COMP` | 4 | *Scatter/boxplot/histogram* 2 sumbu; indeks tertimbang IPK; evaluasi klaim demografi; perubahan statistik anggota | TUNTAS-PADAT (~6:30) |
| `pm-04-02` | Peluang & Keputusan Berbasis Data *(best-of-three dipangkas)* | `V3` | — | 3 | Mekanisme permainan (roda/dadu/kupon); peluang bersyarat kontingensi 2 arah; strategi risiko terkecil | TUNTAS (~5:30) |
| `pm-04-03` | Nilai Harapan & Kombinatorika Terapan `[PENGAYAAN]` | `V3` | — | 3 | Ekspektasi asuransi/investasi & keputusan rasional; kombinatorika PIN/kursi; *round-robin* & rute | TUNTAS (~5:30) |

---

## 5. Kontrak Teknis `remotion_web/` (Siap Dibangun Antigravity)

Seluruh **139 episode** wajib dirender hanya dari **1 template modular (`remotion_web/`, 1280×720, 30 fps, 1 tema netral kontras tinggi)** tanpa 1 baris pun kode React kustom per episode.

### Inventaris 12 Komponen Visual Modular (Pemetaan 1-ke-1 dari 7 Sub-Format)
1. **`DirectOpener`** — Menerima prop `opening_pattern` (`TRAP_INTUITION`, `BROKEN_SENTENCE`, `BOUNDARY_TRAP`, `RULES_DIRECT`, `REALITY_TRAP`, `QUESTION_FIRST`, `EDGE_PAIR`). Durasi 10–15 dtk.
2. **`ChapterPill`** — *Overlay* permanen sudut atas penanda sub-pola aktif (mis. `Pola 2/3 • Negasi Implikasi`) + progress bar halus di tepi bawah.
3. **`RuleContrastDiff`** (`V1A`, `V1B`) — Kartu *Salah ❌ vs Benar ✅* berdampingan/vertikal dengan *highlight* tepat 1 titik ubah.
4. **`LogicArrowVenn`** (`V1A`) — Diagram panah implikasi ($P \to Q$), kotak kontraposisi, diagram Venn 2–3 himpunan, & label fungsi `[S]-[P]-[O]-[K]`.
5. **`StepMathBoard`** (`V2A`, `V3`) — Papan KaTeX vertikal: **1 baris = 1 langkah** + *badge* alasan kausal mikro di kanan + penanda kasus batas.
6. **`GeoGraphCanvas`** (`MOD_VISUAL_GRAPH`) — Kanvas SVG tervalidasi (*viewBox* terkunci) untuk geometri 2D/3D, parabola/garis, grafik $s\text{-}t / v\text{-}t$, pie/bar/scatter/infografik.
7. **`LiveTraceTable`** (`V2B`) — Tabel eksekusi langkah demi langkah: pelacakan variabel *flowchart*, grid urutan/matriks analitik, & tabel sejajar morfem Bahasa Panda.
8. **`DataFilterCard`** (`V3`) — Kartu penyaring soal cerita: mencoret frasa *noise* lalu memindahkan 3–4 angka & satuan kunci ke panel samping.
9. **`ThreeStageModel`** (`V3`) — 3 kotak alur horizontal/berjenjang: `1. Data Kunci` → `2. Model` → `3. Cek Realita Satuan`.
10. **`XRaySnippetBox` + `DistractorStrikeList`** (`V4A`, `V4B`) — Zoom 1–2 kalimat bukti (maks. 25 kata aktif, dukung `MOD_BILINGUAL_EN` + *gloss* mikro 1–3 kata) + daftar pengecoh dicoret bertahap berlabel cacat (`Too Broad`, `Extreme`, `Out of Scope`, `Distortion`).
11. **`DecisionBoundaryMatrix`** (`V4B`) — Matriks 2–5 status tegas (5 Skala Kepastian / T-F-NG / Fakta-Opini-Bias) dengan sorotan batas tipis antar-kategori.
12. **`QuickCheckBar` + `EndCard`** (Semua) — 1 micro-check biner/1-langkah + bar hitung mundur **5 dtk** (verbal) / **7 dtk** (hitung) + opsional lencana `MOD_COMPANION_BRIDGE` (*"Tabel Lengkap di Bawah Video"*) + `EndCard` `skolace.my.id` tepat **2,0 dtk** (0 CTA lisan).

### Standar Anti-Bloat & Keterbacaan HP 720p
* **Ukuran `scene.json`:** **±120–220 baris/episode** (sinkronisasi level blok/ketukan berbasis *timestamp* TTS; **nol** `anticipation_ms` mikro per kata).
* **Tipografi HP Portrait (~360px):** Judul ≥44px, isi/rumus KaTeX ≥30–34px, maks. **20–25 kata tampil bersamaan**, ruang kosong ≥30%, rasio kontras ≥4,5:1.
* **Aturan Kuis MP4 vs Dual-Layer HTML:** Di MP4 hanya 1 Micro-Check ringan; soal formal `PQ_4OPT`, `DS_5OPT`, dan `PG_5` 100% di Dual-Layer HTML bawah `<video>`.
* **Text-First Rule:** Naskah video suatu sub-bab baru ditulis setelah `content/{subtes}/{kode}.json` berstatus minimal `cek_hp` / `final`.

---

## 6. Rencana Canary (7 Episode — 1 per Sub-Format) & 8 Gerbang Go/No-Go

Sebelum produksi massal 139 episode, uji **7 Episode Canary** (mewakili 100% dari 7 sub-format, 3 modifier, dan seluruh tier durasi):

| No | Episode Canary | Format | Modifier | Tier | Fokus Audit |
| :---: | :--- | :---: | :---: | :---: | :--- |
| **1** | `pu-02-02-p2` *(Negasi Tricky)* | **V1A** | `COMP` | TUNTAS | Uji 3 pola negasi tricky (De Morgan, negasi implikasi, kuantor) tuntas 160–240 kata/pola. |
| **2** | `pbm-01-03` *(Kata Baku & K-T-S-P)* | **V1B** | `COMP` | TUNTAS | Uji disiplin 80/20: 4 kontras fatal tanpa membacakan katalog + jembatan ke Tabel Web. |
| **3** | `pk-01-05-p1` *(Vieta & PK Baru)* | **V2A** | `COMP` | TUNTAS | Uji `BOUNDARY_TRAP` + `StepMathBoard` KaTeX vertikal + kasus batas. |
| **4** | `pk-02-05` *(Flowchart)* | **V2B** | — | TUNTAS-PADAT | Uji `RULES_DIRECT` + `LiveTraceTable` iterasi variabel & *backtracking*. |
| **5** | `pm-01-03-p2` *(Skala $k^2$ & Roda)* | **V3** | `GRAPH`, `COMP` | TUNTAS | Uji `DataFilterCard` → `ThreeStageModel` → `GeoGraphCanvas` + cek satuan. |
| **6** | `lbe-01-01` *(Main Idea & Summary)* | **V4A** | `EN` | TUNTAS | Uji `QUESTION_FIRST` + `XRaySnippetBox` bilingual + `DistractorStrikeList` di HP 720p. |
| **7** | `pu-01-05-p1` *(Skala Kepastian)* | **V4B** | `COMP` | TUNTAS | Uji `EDGE_PAIR` + `DecisionBoundaryMatrix` batas tegas Pasti Salah vs Tak Cukup. |

### 8 Gerbang Lulus (Go/No-Go Skala Massal)
1. **Opening Presisi:** ≤15 dtk, 100% cocok dengan `opening_pattern` sub-formatnya, 0 kalimat klise AI.
2. **Kepadatan Terukur:** Setiap sub-pola memenuhi anggaran kata (tidak loncat/gantung & tidak muter-muter); durasi ≤7:00 menit.
3. **Anti-Redundansi Layar:** Maks. 25 kata aktif bersamaan; layar ≠ salinan mentah audio.
4. **Keterbacaan HP:** Semua teks, KaTeX, X-Ray, dan SVG terbaca tajam di HP portrait tanpa *pinch-zoom*.
5. **Akurasi 100%:** 0 salah logika/hitung/EYD V/KBBI VI, 0 bocor sub-bab sebelah.
6. **Zero Custom Code:** Seluruh 7 Canary dirender 100% dari 12 komponen modular + `scene.json` ≤220 baris.
7. **Audio & Outro Bersih:** 0 CTA lisan, pelafalan wajar, aba-aba pause 5/7 dtk jelas, EndCard `skolace.my.id` tepat 2,0 dtk.
8. **Ukuran File R2:** Rata-rata ≤15–22 MB per episode 720p (`+faststart`, lancar di jaringan HP).

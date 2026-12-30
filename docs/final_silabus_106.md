# Silabus Materi Final UTBK-SNBT v2 — 102 Sub-bab Murni (Decoupled)

> **Prinsip Arsitektur Silabus v2 (Terpisah dari Bank Soal):**
> - **1 Sub-bab = 1 Mekanisme Kerja:** Bebas modul *bloat* dan nol *tambalan numpang*. Topik padat seperti **Peluluhan K-T-S-P**, **Tanda Koma**, **Logaritma Dasar**, **Nilai Mutlak**, dan pecahan **Bangun Datar** memiliki sub-bab mandiri.
> - **Pemilik Tunggal (*Single Owner Rule*):** Tidak ada duplikasi materi lintas subtes (penggabungan/pemisahan & pengurutan kalimat dipusatkan di PBM; K-T-S-P di PBM `pbm-01-05`; pencerminan di Transformasi Geometri `pk-06-01`; sabuk katrol & roda berputar di Geometri Fisik `pm-03-02`).
> - **Filter *Over-Scope* Ketat:** Materi yang masih mungkin keluar / penguat fundamental tetap dipertahankan (Jarak Titik-Garis, Akar Bersarang sederhana, Deret Tak Hingga, Nilai Mutlak, Susunan Melingkar, Best-of-Three, Sabuk Katrol/Roda Berputar). Hanya materi mustahil (~0–5%) dan jargon linguistik kampus yang dibuang permanen.
> - **Decoupled dari Bank Soal:** Kode bank soal lama (106 ID) tidak pernah didaur ulang/digeser. Pemetaan fleksibel antara **102 Sub-bab Materi** dan **Bank Soal Drilling** dikunci di `data/curriculum_map.json`.
>
> **Keterangan Klasifikasi Materi:**
> - **`[INTI]`**: Materi wajib berfrekuensi tinggi–sangat tinggi di paket soal asli UTBK-SNBT (2024–2026) serta prasyarat wajib lintas subtes.
> - **`[PENGAYAAN]`**: Materi pendukung, variasi HOTS/pendalaman, atau topik berfrekuensi menengah–rendah (*edge cases*) untuk memperkuat fundamental dan mengejar skor 700+.

---

### Subtes 1: Penalaran Umum (PU) — 15 Sub-bab

#### Bab 1: Penalaran Induktif

- **Sub-bab 1.1: Generalisasi** (`pu-01-01`) — _5 Variasi Inti_ **[INTI]**
    1. Simpulan Proporsi Sampel ke Populasi (Generalisasi Statistik) — `[Inti]`
    2. Generalisasi Tren Data Kualitatif Lintas Waktu/Kelompok — `[Inti]`
    3. Identifikasi Cacat Generalisasi Terburu-buru (_Hasty Generalization_) — `[Pengayaan]`
    4. Prediksi Kemungkinan (_Paling Mungkin Benar_) dari Pola Kasus Spesifik — `[Inti]`
    5. Pembatasan Kuantor Simpulan (_Sebagian_ vs _Semua_) Berdasarkan Bukti Empiris — `[Inti]`
- **Sub-bab 1.2: Analogi** (`pu-01-02`) — _4 Variasi Inti_ **[INTI]**
    1. Analogi Mekanisme Fungsional (Sistem Biologis/Sosial ke Sistem Teknis) — `[Inti]`
    2. Analogi Proporsional Sebab-Akibat Setara — `[Inti]`
    3. Evaluasi Kelemahan Argumen Analogi (_False Analogy_ / Perbedaan Parameter Kunci) — `[Pengayaan]`
    4. Prediksi Solusi Masalah Baru Berdasarkan Keberhasilan Kasus Analog — `[Pengayaan]`
- **Sub-bab 1.3: Hubungan Kausalitas (Sebab-Akibat)** (`pu-01-03`) — _6 Variasi Inti_ **[INTI]**
    1. Format Baku 5 Opsi Hubungan Pernyataan (A dan B Saling Berhubungan/Tidak) — `[Inti]`
    2. Kausalitas Berantai (_Chain Causation_: $A \rightarrow B \rightarrow C$) — `[Inti]`
    3. Jebakan Korelasi vs Kausalitas (_Cum Hoc Ergo Propter Hoc_ & _Post Hoc_) — `[Inti]`
    4. Identifikasi Faktor Penyebab Bersama (_Common Cause_ / Variabel Perancu) — `[Inti]`
    5. Kausalitas Terbalik (_Reverse Causation_: Akibat Diklaim Sebagai Sebab) — `[Pengayaan]`
    6. Analisis Penyebab Utama vs Penyebab Tambahan dalam Wacana Eksperimen — `[Pengayaan]`
- **Sub-bab 1.4: Evaluasi Argumen (Memperkuat dan Memperlemah Pernyataan)** (`pu-01-04`) — _6 Variasi Inti_ **[INTI]**
    1. Memperkuat Argumen (_Strengthen_) melalui Data Bukti Baru / Eliminasi Alternatif — `[Inti]`
    2. Memperlemah Argumen (_Weaken_) dengan Menyerang Asumsi Jembatan — `[Inti]`
    3. Identifikasi Asumsi Implisit (_Uncovered Assumption_) yang Mendasari Klaim Penulis — `[Inti]`
    4. Evaluasi Relevansi Argumen (Membedakan Fakta Pendukung vs Opini Tidak Relevan) — `[Inti]`
    5. Resolusi Paradoks (Menjelaskan Dua Fakta yang Tampak Bertolak Belakang) — `[Pengayaan]`
    6. Kualitas Bukti berdasarkan Pernyataan A dan B (Memperkuat, Memperlemah, Tidak Relevan) — `[Inti]`
- **Sub-bab 1.5: Evaluasi Kesesuaian Pernyataan (Format 5 Skala Kepastian)** (`pu-01-05`) — _4 Variasi Inti_ **[INTI]**
    1. Identifikasi Pernyataan _Pasti Benar_ dan _Pasti Salah_ Berdasarkan Fakta Eksplisit Teks/Data — `[Inti]`
    2. Membedakan Pernyataan _Mungkin Benar_ vs _Mungkin Salah_ Berdasarkan Celah Informasi Premis — `[Inti]`
    3. Identifikasi Pernyataan _Tidak Relevan / Informasi Tidak Cukup_ di Luar Ruang Lingkup Wacana — `[Inti]`
    4. Evaluasi Tingkat Kepastian Pernyataan Berbasis Tabel/Grafik Eksperimen Sederhana — `[Inti]`

#### Bab 2: Penalaran Deduktif

- **Sub-bab 2.1: Logika Proposisi (Konjungsi, Disjungsi, Implikasi, Biimplikasi)** (`pu-02-01`) — _5 Variasi Inti_ **[INTI]**
    1. Evaluasi Nilai Kebenaran Majemuk dari Fakta Tunggal — `[Inti]`
    2. Syarat Cukup (_Sufficient_) vs Syarat Perlu (_Necessary_) dalam Teks Hukum/Aturan — `[Inti]`
    3. Evaluasi Kalimat Pilihan ("Atau") dalam Skenario Pengambilan Keputusan — `[Pengayaan]`
    4. Syarat Dua Arah Verbal ("Jika dan Hanya Jika") pada Kriteria Kelulusan/Klasifikasi — `[Pengayaan]`
    5. Kalimat Syarat Majemuk Verbal ("Jika A dan B, maka C" / "Jika A, maka B atau C") — `[Inti]`
- **Sub-bab 2.2: Ekuivalensi dan Negasi Pernyataan** (`pu-02-02`) — _4 Variasi Inti_ **[INTI]**
    1. Ekuivalensi Kontraposisi ($\sim q \rightarrow \sim p$) dalam Paragraf Argumentatif — `[Inti]`
    2. Transformasi Implikasi ke Disjungsi ($\sim p \lor q$) — `[Pengayaan]`
    3. Negasi Implikasi ($p \land \sim q$) untuk Membuktikan Pernyataan Salah/Hoaks — `[Inti]`
    4. Negasi Pernyataan Majemuk Verbal ("dan" $\leftrightarrow$ "atau") dalam Konteks Aturan — `[Inti]`
- **Sub-bab 2.3: Penarikan Kesimpulan (Modus Ponens, Modus Tollens, Silogisme)** (`pu-02-03`) — _6 Variasi Inti_ **[INTI]**
    1. Modus Ponens & Modus Tollens Eksplisit dalam Wacana Kebijakan/Sains — `[Inti]`
    2. Silogisme Hipotetis Tiga Premis Berantai ($p \rightarrow q, q \rightarrow r, r \rightarrow s$) — `[Inti]`
    3. Silogisme Disjungtif ($p \lor q, \sim p \therefore q$) — `[Pengayaan]`
    4. Jebakan Sesat Pikir Formal: _Affirming the Consequent_ ($p \rightarrow q, q \therefore p$) — `[Inti]`
    5. Jebakan Sesat Pikir Formal: _Denying the Antecedent_ ($p \rightarrow q, \sim p \therefore \sim q$) — `[Inti]`
    6. Penarikan Kesimpulan Gabungan Implikasi dan Kuantor — `[Inti]`
- **Sub-bab 2.4: Logika Kuantor dan Diagram Venn** (`pu-02-04`) — _5 Variasi Inti_ **[INTI]**
    1. Irisan Kuantor Universal dan Eksistensial (_Semua A adalah B, Sebagian B adalah C_) — `[Inti]`
    2. Negasi Pernyataan Berkuantor (_Ingkaran Semua_ $\leftrightarrow$ _Ada/Sebagian Tidak_) — `[Inti]`
    3. Eksklusi Himpunan (_Tidak ada A yang merupakan B_) — `[Inti]`
    4. Penarikan Kesimpulan 3 Himpunan Bersusun tanpa Kata "Semua" di Kedua Premis — `[Pengayaan]`
    5. Kuantor Numerik/Proporsional (_Mayoritas_, _Hampir seluruh_, _Tidak satupun_) — `[Inti]`
- **Sub-bab 2.5: Penalaran Analitik (Urutan dan Kombinasi Posisi)** (`pu-02-05`) — _5 Variasi Inti_ **[PENGAYAAN]**
    1. Pengurutan Linear Berdimensi Tunggal (Skor, Waktu Kedatangan, Antrean) — `[Inti]`
    2. Penjadwalan Sekuensial dengan Syarat Jeda/Blokir Hari — `[Inti]`
    3. Susunan Melingkar Sederhana (4–6 Orang) dengan Syarat Berhadapan/Berdampingan — `[Pengayaan]`
    4. Kombinasi Pemilihan Tim/Menu dengan Syarat Inklusi ($A \rightarrow B$) & Eksklusi ($C \rightarrow \sim D$) — `[Pengayaan]`
    5. Pemetaan Matriks Atribut (Pencocokan $N$ orang dengan profesi, kota, dan hobi) — `[Pengayaan]`

#### Bab 3: Penalaran Kuantitatif

- **Sub-bab 3.1: Pola Bilangan dan Deret** (`pu-03-01`) — _5 Variasi Inti_ **[INTI]**
    1. Barisan Bertingkat (Selisih Tingkat 1 dan Tingkat 2) — `[Inti]`
    2. Barisan Larik Ganda/Selang-Seling (_Alternating Interleaved Series_) — `[Inti]`
    3. Pola Operasi Campuran Berulang ($\times a, +b, \div c$) dan Fibonacci Modifikasi — `[Inti]`
    4. Pola Bilangan Pecahan, Desimal, dan Eksponen Sederhana — `[Pengayaan]`
    5. Penerapan Barisan Kontekstual (Prediksi Produksi/Populasi Periode ke-$n$) — `[Inti]`
- **Sub-bab 3.2: Pola Gambar dan Spasial Numerik** (`pu-03-02`) — _4 Variasi Inti_ **[PENGAYAAN]**
    1. Aritmetika Bangun Geometri Tunggal (Segitiga/Lingkaran/Kotak Berisi Angka Terkait) — `[Inti]`
    2. Matriks Angka $3 \times 3$ atau $4 \times 4$ (Operasi Baris vs Kolom) — `[Inti]`
    3. Pengkodean Simbol ke Nilai Numerik atau Operasi Fungsi Gambar — `[Pengayaan]`
    4. Pola Spasial Pecahan/Luas Daerah yang Diarsir — `[Pengayaan]`
- **Sub-bab 3.3: Operasi Hitung, Aritmetika Dasar, dan Peluang Satu Langkah** (`pu-03-03`) — _6 Variasi Inti_ **[INTI]**
    1. Estimasi dan Aproksimasi Cepat Pecahan, Desimal, dan Persentase Kompleks — `[Inti]`
    2. Perbandingan Nilai Pecahan Besar (Metode Kali Silang & Selisih Penyebut) — `[Inti]`
    3. Aritmetika Kata Cerita Cepat (Selisih Umur, Bagi Hasil, Konversi Satuan) — `[Inti]`
    4. Operasi Bilangan dengan Aturan Prioritas & Manipulasi Aljabar Dasar ($a^2 - b^2$) — `[Inti]`
    5. Analisis Perubahan Persentase Bertingkat (Kenaikan Diikuti Penurunan) — `[Inti]`
    6. Peluang dan Pencacahan Dasar Satu Langkah (Aturan Perkalian Sederhana & Peluang Kejadian Tunggal) — `[Inti]`
- **Sub-bab 3.4: Perbandingan Senilai dan Berbalik Nilai** (`pu-03-04`) — _5 Variasi Inti_ **[INTI]**
    1. Proporsi Senilai Multi-Tahap (Campuran Bahan, Konsumsi Bahan Bakar, Skala) — `[Inti]`
    2. Perbandingan Berbalik Nilai Klasik (Jumlah Pekerja vs Waktu, Kecepatan vs Waktu) — `[Inti]`
    3. Perbandingan Berbalik Nilai dengan Interupsi (Proyek Berhenti/Tambahan Pekerja di Tengah) — `[Inti]`
    4. Perbandingan Gabungan 3 Variabel ($O_1 \cdot t_1 / W_1 = O_2 \cdot t_2 / W_2$) — `[Pengayaan]`
    5. Laju Kerja Bersama Dasar 2 Pelaku ($\frac{1}{t_{\text{total}}} = \frac{1}{t_A} + \frac{1}{t_B}$; skenario debit/shift kompleks dibahas di PM) — `[Pengayaan]`
- **Sub-bab 3.5: Interpretasi Data (Tabel, Grafik, Diagram)** (`pu-03-05`) — _6 Variasi Inti_ **[INTI]**
    1. Kalkulasi Persentase Pertumbuhan/Penurunan Tertinggi dari Grafik Garis/Batang — `[Inti]`
    2. Konversi Proporsi Sudut/Persen ke Nilai Absolut pada Diagram Lingkaran (_Pie Chart_) — `[Inti]`
    3. Analisis Tabel Silang Multi-Variabel (Mencari Rasio, Rata-rata, atau Selisih Ekstrem) — `[Inti]`
    4. Prediksi Tren Masa Depan (Ekstrapolasi Linear Berdasarkan Laju Data Historis) — `[Inti]`
    5. Jebakan Visual Grafik (Membaca Dua Sumbu Y Berbeda atau Data Kumulatif vs Harian) — `[Inti]`
    6. Penentuan Keputusan Optimal Berdasarkan Kriteria Berlapis dari Tabel Data — `[Pengayaan]`

---

### Subtes 2: Pengetahuan dan Pemahaman Umum (PPU) — 13 Sub-bab

_(Batasan PPU: Tempo 45 detik/soal. Fokus pada penerapan pola makna, bentukan kata, frasa, dan kalimat dalam wacana; bebas jargon linguistik kampus. Ejaan K-T-S-P, penggabungan kalimat, dan pengurutan kalimat acak dipusatkan di PBM.)_

#### Bab 1: Makna dan Relasi Kata

- **Sub-bab 1.1: Makna Leksikal, Gramatikal, dan Kontekstual** (`ppu-01-01`) — _4 Variasi Inti_ **[INTI]**
    1. Penentuan Makna Kata Spesifik/Istilah Serapan Berdasarkan Konteks Kalimat — `[Inti]`
    2. Pergeseran Makna Kamus Menjadi Makna Kontekstual akibat Proses Pengimbuhan/Kalimat — `[Inti]`
    3. Identifikasi Makna Lugas (Denotatif) vs Makna Kias (Konotatif) dalam Wacana — `[Inti]`
    4. Pemasangan Kata Berpasangan Tetap (Idiom/Kolokasi) dalam Konteks Bacaan — `[Inti]`
- **Sub-bab 1.2: Sinonim, Antonim, Homonim, dan Polisemi** (`ppu-01-02`) — _4 Variasi Inti_ **[INTI]**
    1. Sinonim Kontekstual (Mengganti Kata dalam Kalimat Tanpa Mengubah Nuansa Makna) — `[Inti]`
    2. Antonim/Lawan Kata Kontekstual dalam Paragraf Argumentatif — `[Inti]`
    3. Polisemi (Menentukan Kalimat Lain yang Menggunakan Kata X dengan Makna yang Sama) — `[Inti]`
    4. Homonim, Homofon, dan Homograf dalam Perbandingan Dua Kalimat — `[Pengayaan]`
- **Sub-bab 1.3: Relasi Kata Umum–Khusus, Pergeseran Makna, dan Nilai Rasa** (`ppu-01-03`) — _4 Variasi Inti_ **[PENGAYAAN]**
    1. Identifikasi Kata Umum (Hipernim) dan Kata Khusus (Hiponim) serta Deteksi Pemborosan Umum–Khusus — `[Inti]`
    2. Identifikasi Perluasan atau Penyempitan Cakupan Makna Kata dalam Kalimat Modern — `[Inti]`
    3. Evaluasi Nilai Rasa Kata (Nuansa Halus/Positif vs Kasar/Negatif) dalam Wacana Publik — `[Inti]`
    4. Pencarian Kalimat dengan Pergeseran Makna atau Asosiasi Kata yang Setara — `[Pengayaan]`

#### Bab 2: Morfologi dan Frasa

- **Sub-bab 2.1: Afiksasi (Imbuhan) dan Maknanya** (`ppu-02-01`) — _4 Variasi Inti_ **[INTI]**
    1. Kesamaan Makna Imbuhan (`peN-...-an`, `ke-...-an`, `ber-`, `-an`, `meN-`) Antar-Kalimat — `[Inti]`
    2. Perubahan Jenis Kata Akibat Pengimbuhan (Kata Kerja $\leftrightarrow$ Kata Benda/Sifat) — `[Inti]`
    3. Ketepatan Pasangan Bentukan Aktif–Pasif (`-kan` vs `-i` & `peN-...-an` vs `per-...-an`) — `[Inti]`
    4. Identifikasi Imbuhan Serapan (`-wan`, `-isme`, `pra-`, `non-`, `nir-`, `-isasi`) yang Semakna *(aturan ejaan K-T-S-P dibahas tuntas di PBM `pbm-01-05`)* — `[Pengayaan]`
- **Sub-bab 2.2: Kata Ulang (Reduplikasi) dan Kata Majemuk** (`ppu-02-02`) — _4 Variasi Inti_ **[INTI]**
    1. Kesamaan Makna Kata Ulang (Saling, Jamak, Intensitas, Menyerupai) Antar-Kalimat — `[Inti]`
    2. Kesamaan Pola Bentuk Kata Ulang (Utuh, Berimbuhan, Berubah Bunyi, Sebagian) — `[Pengayaan]`
    3. Kata Majemuk Bermakna Kias (Idiomatis) vs Bermakna Lugas dalam Konteks Kalimat — `[Inti]`
    4. Perbaikan Kemubaziran akibat Kata Ulang Jamak (_para hadirin-hadirin_, _banyak buku-buku_) — `[Pengayaan]`
- **Sub-bab 2.3: Pola Frasa (DM/MD), Relasi Makna, dan Kesejajaran** (`ppu-02-03`) — _5 Variasi Inti_ **[INTI]**
    1. Identifikasi Frasa dengan Pola Inti–Penjelas Identik (Diterangkan-Menerangkan / DM vs MD & Kelas Kata) — `[Inti]`
    2. Pasangan Frasa dengan Relasi Makna Setara (Analogi Frasa: _Alat–Fungsi_, _Bahan–Produk_, _Sifat–Benda_) — `[Inti]`
    3. Identifikasi Kelompok Kata Menyimpang/Tidak Sebidang dalam Satu Deretan — `[Inti]`
    4. Kesejajaran Bentuk Kelompok Kata dalam Rincian Kalimat — `[Inti]`
    5. Pemenggalan Batas Frasa dan Perbaikan Frasa Ambigu agar Tunggal Makna — `[Pengayaan]`

#### Bab 3: Sintaksis dan Kalimat

- **Sub-bab 3.1: Pola Dasar Kalimat (S-P-O-K-Pel)** (`ppu-03-01`) — _5 Variasi Inti_ **[INTI]**
    1. Mencari Kalimat di Opsi yang Memiliki Pola Dasar (`K-S-P-O`, `S-P-Pel`, dll.) Identik dengan Kalimat Acuan — `[Inti]`
    2. Membedakan Objek (O) dan Pelengkap (Pel) setelah Predikat Berimbuhan `ber-`, `meN-`, atau `ter-` — `[Inti]`
    3. Identifikasi Subjek dan Predikat pada Kalimat Berpola Terbalik/Inversi (`P-S`) — `[Inti]`
    4. Analisis Fungsi Anak Kalimat (Sebagai Pengganti Subjek, Objek, atau Keterangan) — `[Pengayaan]`
    5. Penyederhanaan Kalimat Panjang Beranak-pinak ke dalam Pola Fungsi Utamanya — `[Inti]`
- **Sub-bab 3.2: Kalimat Inti dan Perluasan Kalimat** (`ppu-03-02`) — _3 Variasi Inti_ **[INTI]**
    1. Menentukan Inti Kalimat (`S-P` atau `S-P-O` murni) dari Kalimat Majemuk Kompleks — `[Inti]`
    2. Membedakan Inti Kalimat dari Unsur Perluasan (Keterangan, Anak Kalimat, dan Keterangan Tambahan/Aposisi) — `[Inti]`
    3. Evaluasi Perubahan Makna Inti saat Unsur Perluasan Dihilangkan atau Dipindahkan *(penggabungan & pemisahan kalimat dipusatkan di PBM `pbm-04-02`)* — `[Pengayaan]`
- **Sub-bab 3.3: Kelogisan Kalimat dan Kepaduan Makna** (`ppu-03-03`) — _4 Variasi Inti_ **[INTI]**
    1. Identifikasi Kalimat Tidak Logis (Subjek Tidak Dapat Melakukan Tindakan Predikat) — `[Inti]`
    2. Evaluasi Kesesuaian Hubungan Sebab-Akibat dan Pertentangan Antar-Klausa dalam Bacaan — `[Inti]`
    3. Penafsiran Maksud Tersirat dari Kalimat Kompleks dalam Wacana Akademik — `[Inti]`
    4. Perbaikan Kalimat Rancu (Pencampuran Dua Struktur Kalimat yang Berbeda) — `[Pengayaan]`
- **Sub-bab 3.4: Kalimat Pasif dan Aktif** (`ppu-03-04`) — _4 Variasi Inti_ **[PENGAYAAN]**
    1. Transformasi Aktif ke Pasif Kanonik (`di-`) dan Pasif Persona (`S + Kau-/Ku-/Pronomina + Kata Kerja Tanpa Awalan`) — `[Inti]`
    2. Identifikasi Makna Bentuk Pasif `ter-` dan `ke-...-an` (Ketidaksengajaan, Kemampuan, Terkena Dampak) — `[Inti]`
    3. Menjaga Konsistensi Sudut Pandang Pelaku (Aktif–Pasif) dalam Satu Paragraf — `[Pengayaan]`
    4. Kesetaraan Makna Kalimat Pasif dari Kalimat Aktif Majemuk Kompleks — `[Pengayaan]`

#### Bab 4: Wacana Kilat dan Bahasa Panda

- **Sub-bab 4.1: Ide Pokok, Kalimat Sumbang, dan Rujukan Kata** (`ppu-04-01`) — _5 Variasi Inti_ **[INTI]**
    1. Penentuan Gagasan Utama Paragraf Deduktif, Induktif, dan Campuran vs Kalimat Penjelas — `[Inti]`
    2. Deteksi Kalimat Sumbang (_Out-of-Place Sentence_) yang Merusak Kepaduan Paragraf — `[Inti]`
    3. Penentuan Rujukan Kata Ganti (_Pronomina_: "hal tersebut", "mereka", "-nya") — `[Inti]`
    4. Pemecahan Paragraf Panjang Berdasarkan Pergeseran Subtopik & Topik Rangkuman Dua Paragraf — `[Pengayaan]`
    5. Evaluasi Kepaduan Leksikal (Pengulangan Kata Kunci dan Hubungan Makna Antar-Kalimat; pengurutan kalimat acak dipusatkan di PBM `pbm-04-04`) — `[Inti]`
- **Sub-bab 4.2: Sikap, Nada, Tujuan Penulis, dan Hubungan Antarkalimat** (`ppu-04-03`) — _4 Variasi Inti_ **[INTI]**
    1. Identifikasi Sikap/Keberpihakan Penulis (_Mendukung, Menentang, Netral, Kritis, Khawatir_) & Kata Evaluatif Nada — `[Inti]`
    2. Penentuan Tujuan Komunikatif Penulis (Persuasif, Ekspositoris, Argumentatif, Deskriptif) — `[Inti]`
    3. Fungsi Hubungan Antarkalimat (Kalimat Y sebagai Perincian, Penegasan, Pertentangan, atau Akibat dari Kalimat X) — `[Inti]`
    4. Identifikasi Sasaran Pembaca (_Target Audience_) Berdasarkan Laras Bahasa Teks — `[Pengayaan]`
- **Sub-bab 4.3: Bahasa Panda (Analisis Morfologi & Sintaksis Buatan)** (`ppu-04-04`) — _4 Variasi Inti_ **[INTI]**
    1. Pemetaan Urutan Sintaksis Bahasa Buatan (Pola S-O-P, P-S-O, atau Hukum D-M Terbalik) dari Korpus Kalimat — `[Inti]`
    2. Analisis Imbuhan/Partikel Penanda Kala (Lampau/Akan Datang), Jamak, dan Negasi dalam Bahasa Buatan — `[Inti]`
    3. Penerjemahan Kalimat Baru ke Bahasa Buatan dengan Menggabungkan Kaidah Kata Dasar dan Afiksasi — `[Inti]`
    4. Dekonstruksi Kalimat Majemuk Bahasa Buatan & Sandi Geser Sederhana (*Caesar Cipher*) — `[Pengayaan]`

---

### Subtes 3: Pemahaman Bacaan dan Menulis (PBM) — 16 Sub-bab

_(Acuan Resmi SNPMB: Pemilihan gagasan, Penataan gagasan, dan Perbaikan gagasan berbasis EYD V & KBBI VI. Sertakan latihan format **Isian Singkat**—input kata baku/bentukan atau nomor kalimat tanpa opsi A–E)._

#### Bab 1: Ejaan (EYD V & KBBI VI)

- **Sub-bab 1.1: Pemakaian Huruf Kapital dan Huruf Miring** (`pbm-01-01`) — _5 Variasi Inti_ **[INTI]**
    1. Kapitalisasi Geografi: Nama Diri Geografi vs Nama Jenis (_jeruk bali_ vs _Selat Bali_, _batik pekalongan_) — `[Inti]`
    2. Kapitalisasi Gelar, Jabatan, Pangkat, dan Sapaan (Diikuti Nama vs Tanpa Nama) — `[Inti]`
    3. Kapitalisasi Nama Bangsa, Suku, Bahasa, dan Peristiwa Sejarah (_bahasa Indonesia_ vs _keindonesiaan_) — `[Inti]`
    4. Penggunaan Huruf Miring untuk Istilah Asing/Daerah vs Nama Lembaga/Organisasi Asing (Tidak Miring) — `[Inti]`
    5. Kapitalisasi & Huruf Miring pada Judul Buku, Artikel, Media Massa, dan Dokumen Resmi — `[Inti]`
- **Sub-bab 1.2: Penulisan Spasi: Kata Depan, Partikel, Gabungan Kata, dan Unsur Terikat** (`pbm-01-02`) — _4 Variasi Inti_ **[INTI]**
    1. Kata Depan `di`, `ke`, `dari` (Dipisah) vs Awalan `di-`, `ke-` (Dirangkai, termasuk `kemari`, `keluar` vs `ke luar`) — `[Inti]`
    2. Partikel `-lah`, `-kah`, `-tah`, dan `pun` (12 Konjungsi Baku Dirangkai vs `pun` Bermakna "Juga" Dipisah) — `[Inti]`
    3. Gabungan Kata Berimbuhan (Hanya Awalan/Akhiran Dipisah vs Awalan+Akhiran Dirangkai: _bertanggung jawab_ vs _pertanggungjawaban_) — `[Inti]`
    4. Unsur Terikat (`non-`, `pasca-`, `pra-`, `sub-`, `antar-`, `maha-`, `catur-`, `dwi-`) termasuk Aturan Tanda Hubung sebelum Huruf Kapital (`non-ASEAN`) — `[Inti]`
- **Sub-bab 1.3: Penulisan Kata Baku dan Kata Serapan** (`pbm-01-03`) — _4 Variasi Inti_ **[INTI]**
    1. Identifikasi Kata Tidak Baku Akibat Jebakan Lafal Sehari-hari (_hakikat/hakekat_, _risiko/resiko_, _praktik/praktek_, _hierarki/hirarki_, _jadwal/jadual_) — `[Inti]`
    2. Kaidah Penyerapan Akhiran Asing (`-itas`/`-vitas`, `-ik`, `-is`/`-esis`, `-isasi`, `-if`) sesuai EYD V — `[Inti]`
    3. Penyesuaian Huruf & Gugus Asing (`qu-` $\rightarrow$ `ku-`, `ch-` $\rightarrow$ `k`, `j/y`, hilangnya `h` semu) — `[Inti]`
    4. Audit Ejaan Kata Baku & Serapan Bidang Sains, Ekonomi, dan Teknologi dalam Wacana — `[Inti]`
- **Sub-bab 1.4: Peluluhan K-T-S-P dan Bentukan Kata Baku** (`pbm-01-05`) — _4 Variasi Inti_ **[INTI]**
    1. Peluluhan Huruf Awal `K`, `T`, `S`, `P` Diikuti Vokal pada Awalan `meN-` & `peN-` (_mengonsumsi_, _menerjemahkan_, _menyukseskan_, _memengaruhi_) — `[Inti]`
    2. Gugus Konsonan Awal (`pr-`, `tr-`, `kr-`, `kl-`, `st-`, `sp-`) yang Tidak Luluh (_memproduksi_, _mentransfer_, _mengkritik_, _menstabilkan_) — `[Inti]`
    3. Kata Dasar Satu Suku Kata Wajib `menge-`/`penge-` (_mengecat_, _mengepel_, _mengecek_, _mengebom_) dan Awalan Rangkap `memper-` — `[Inti]`
    4. Pengecualian Tetap dan Pasangan Kata Mirip (_mengkaji_ vs _mengaji_, _mempunyai_, _mengubah_ vs _merubah_, _memercayai_ vs _mempercayai_) — `[Inti]`
- **Sub-bab 1.5: Penulisan Angka, Bilangan, Singkatan, dan Gelar** (`pbm-01-04`) — _5 Variasi Inti_ **[PENGAYAAN]**
    1. Aturan Bilangan Satu Kata vs Lebih dari Satu Kata dalam Teks Naratif/Ekspositoris — `[Inti]`
    2. Penulisan Bilangan di Awal Kalimat dan Bilangan Besar Sebagian Huruf (_250 juta jiwa_) — `[Inti]`
    3. Penulisan Bilangan Tingkat (`abad XX`, `abad ke-20`, `abad kedua puluh`) dan Akhiran `-an` (`tahun 1990-an`) — `[Pengayaan]`
    4. Penulisan Lambang Bilangan dengan Satuan, Mata Uang, Persentase, dan Nomor Rincian — `[Pengayaan]`
    5. Penulisan Singkatan Umum (`dll.`, `dkk.`, `a.n.`, `s.d.`), Akronim, dan Gelar Akademik sesuai EYD V — `[Inti]`

#### Bab 2: Tanda Baca (EYD V)

- **Sub-bab 2.1: Tanda Koma (EYD V)** (`pbm-02-01`) — _5 Variasi Inti_ **[INTI]**
    1. Tanda Koma pada Kalimat Majemuk Bertingkat (Anak Kalimat mendahului Induk Kalimat vs Induk mendahului Anak) — `[Inti]`
    2. Tanda Koma Sebelum Konjungsi Pertentangan Intrakalimat (`..., tetapi`, `..., melainkan`, `..., sedangkan`) vs Larangan Koma Sebelum `bahwa`/`karena`/`sehingga` — `[Inti]`
    3. Tanda Koma Wajib Setelah Konjungsi Antarkalimat (`Oleh karena itu,`, `Namun,`, `Akan tetapi,`) — `[Inti]`
    4. Tanda Koma Pengapit Keterangan Tambahan (Aposisi) dan Pemerincian Tiga Unsur atau Lebih (Koma Oxford) — `[Inti]`
    5. Tanda Koma pada Keterangan Awal Kalimat, Kutipan Langsung, dan Penanda Nama–Gelar/Alamat — `[Inti]`
- **Sub-bab 2.2: Tanda Titik dan Titik Koma** (`pbm-02-05`) — _3 Variasi Inti_ **[INTI]**
    1. Tanda Titik Koma (`;`) untuk Memisahkan Bagian Kalimat Setara Tanpa Konjungsi — `[Inti]`
    2. Tanda Titik Koma (`;`) pada Rincian Frasa Kompleks yang Di Dalamnya Sudah Memuat Koma — `[Inti]`
    3. Tanda Titik pada Angka Ribuan vs Larangan Titik pada Tahun, Nomor Halaman, dan Judul/Kepala Tabel — `[Inti]`
- **Sub-bab 2.3: Tanda Titik Dua, Hubung, dan Pisah** (`pbm-02-02`) — _4 Variasi Inti_ **[INTI]**
    1. Tanda Titik Dua (`:`) di Akhir Pernyataan Lengkap yang Diikuti Pemerincian vs Larangan Titik Dua Setelah Kata Depan/Kata Kerja — `[Inti]`
    2. Tanda Hubung (`-`) pada Kata Ulang, Unsur Kecil + Kapital/Angka (`se-Indonesia`, `ke-5`), dan Tanggal — `[Inti]`
    3. Tanda Pisah (`—`) untuk Membatasi Penyisipan Keterangan di Luar Bangun Kalimat dan Bermakna "Sampai Dengan" (`2020—2026`) — `[Inti]`
    4. Kontras Pemakaian Tanda Hubung (`-`) vs Tanda Pisah (`—`) dalam Satu Kalimat — `[Pengayaan]`
- **Sub-bab 2.4: Tanda Petik, Kurung, Elipsis, dan Garis Miring** (`pbm-02-03`) — _4 Variasi Inti_ **[PENGAYAAN]**
    1. Tanda Petik Dua (`"..."`) untuk Kutipan Langsung, Judul Artikel/Puisi/Bab, dan Istilah Bermakna Khusus — `[Inti]`
    2. Tanda Petik Tunggal (`'...'`) untuk Makna/Terjemahan Kata dan Petikan di Dalam Petikan — `[Pengayaan]`
    3. Tanda Kurung (`(...)`) untuk Kepanjangan/Singkatan, Keterangan Tambahan Penjelas, dan Angka Rincian — `[Pengayaan]`
    4. Tanda Elipsis (`...`) pada Kutipan Terpenggal & Tanda Garis Miring (`/`) Pengganti `dan`/`atau`/`per` sesuai EYD V — `[Pengayaan]`

#### Bab 3: Konjungsi dan Preposisi

- **Sub-bab 3.1: Konjungsi Intrakalimat (Koordinatif dan Subordinatif)** (`pbm-03-01`) — _4 Variasi Inti_ **[INTI]**
    1. Pemilihan Konjungsi Subordinatif Tepat Sesuai Relasi Logis Klausa (Kausal, Konsesif, Syarat, Tujuan, Akibat) — `[Inti]`
    2. Perbaikan Konjungsi yang Tidak Tepat/Ambigu di Dalam Kalimat — `[Inti]`
    3. Larangan Konjungsi Koordinatif (`dan`, `atau`, `tetapi`) di Awal Kalimat Formal — `[Inti]`
    4. Eliminasi Konjungsi Ganda dalam Satu Kalimat Majemuk (_Meskipun ..., tetapi ..._ $\rightarrow$ _Meskipun ..., ..._) — `[Inti]`
- **Sub-bab 3.2: Konjungsi Antarkalimat** (`pbm-03-02`) — _4 Variasi Inti_ **[INTI]**
    1. Pemilihan Konjungsi Antarkalimat Pertentangan (`Namun,`, `Akan tetapi,`, `Biarpun demikian,`) — `[Inti]`
    2. Pemilihan Konjungsi Antarkalimat Konsekuensi/Kausalitas (`Oleh sebab itu,`, `Dengan demikian,`, `Akibatnya,`) — `[Inti]`
    3. Pemilihan Konjungsi Antarkalimat Penguatan/Penambahan (`Selain itu,`, `Lebih lanjut,`, `Bahkan,`) — `[Inti]`
    4. Evaluasi Ketepatan Konjungsi Antarkalimat Berdasarkan Arah Gagasan Dua Kalimat Berurutan — `[Inti]`
- **Sub-bab 3.3: Konjungsi Korelatif dan Preposisi Tepat** (`pbm-03-03`) — _4 Variasi Inti_ **[INTI]**
    1. Pasangan Konjungsi Korelatif Baku (`tidak hanya ... tetapi juga ...`, `bukan ... melainkan ...`, `baik ... maupun ...`) — `[Inti]`
    2. Ketepatan Preposisi Penanda Hubungan (`pada`, `kepada`, `terhadap`, `bagi`, `untuk`, `dalam`, `atas`) — `[Inti]`
    3. Idiom Preposisional (`terdiri atas/dari`, `bergantung pada`, `berdasarkan pada` [salah] $\rightarrow$ `berdasarkan`) — `[Inti]`
    4. Koreksi Penghilangan atau Penambahan Preposisi yang Mengaburkan Fungsi Subjek/Objek — `[Pengayaan]`

#### Bab 4: Penyuntingan Kalimat dan Wacana

- **Sub-bab 4.1: Perbaikan Kalimat Tidak Efektif dan Ambigu** (`pbm-04-01`) — _5 Variasi Inti_ **[INTI]**
    1. Menyunting Kalimat Tidak Efektif Tanpa Mengubah Makna Asli (Format Opsi Perbaikan Utuh) — `[Inti]`
    2. Menentukan Kata/Frasa yang Harus Dihilangkan Agar Kalimat Menjadi Efektif (Pleonasme & Kehematan) — `[Inti]`
    3. Perbaikan Struktur Kalimat Terjemahan Harfiah/Interferensi Bahasa Asing (_di mana_, _yang mana_ sebagai penghubung klausa) — `[Inti]`
    4. Perbaikan Ambiguitas Makna Akibat Urutan Kata atau Peletakan Keterangan yang Salah — `[Inti]`
    5. Evaluasi Kalimat Bebas Kesalahan (Ejaan + Tanda Baca + Keefektifan Sekaligus) — `[Inti]`
- **Sub-bab 4.2: Penggabungan dan Pemisahan Kalimat** (`pbm-04-02`) — _4 Variasi Inti_ **[INTI]**
    1. Menggabungkan Dua Kalimat Tunggal dengan Konjungsi dan Pelesapan Subjek yang Tepat — `[Inti]`
    2. Variasi Struktur Penggabungan Kalimat Tanpa Mengubah Hubungan Kausalitas/Kronologis — `[Inti]`
    3. Memecah Kalimat Majemuk Kompleks yang Terlalu Panjang (_Run-on Sentence_) Menjadi Dua Kalimat Efektif — `[Inti]`
    4. Parafrasa dan Mengungkapkan Kembali Gagasan Kalimat Tanpa Mengubah Makna Inti — `[Inti]`
- **Sub-bab 4.3: Melengkapi Rumpang dalam Paragraf** (`pbm-04-03`) — _4 Variasi Inti_ **[INTI]**
    1. Melengkapi Kalimat Rumpang di Awal, Tengah, atau Akhir Paragraf agar Koheren — `[Inti]`
    2. Melengkapi Frasa/Klausa Rumpang di Dalam Kalimat Berdasarkan Konteks Kalimat Sebelahnya — `[Inti]`
    3. Melengkapi Deretan Kata Berimbuhan yang Rumpang dalam Satu Paragraf — `[Inti]`
    4. Menentukan Kalimat Penjelas yang Tepat untuk Mengisi Celah Logika Antar-Kalimat — `[Inti]`
- **Sub-bab 4.4: Penentuan Judul, Pengurutan, dan Penyisipan Kalimat** (`pbm-04-04`) — _4 Variasi Inti_ **[INTI]**
    1. Penentuan Judul Bacaan Paling Tepat Berdasarkan Cakupan Gagasan dan Kaidah Kapitalisasi Judul EYD V — `[Inti]`
    2. Pengurutan Kalimat Acak Menjadi Paragraf Ekspositoris/Argumentatif yang Padu dan Logis — `[Inti]`
    3. Penentuan Posisi Penyisipan Kalimat Baru (Setelah Kalimat Ke-berapa) agar Alur Paragraf Menyatu — `[Inti]`
    4. Penentuan Kalimat Penutup Paragraf yang Menegaskan Gagasan Utama Tanpa Menambah Topik Baru — `[Pengayaan]`

---

### Subtes 4: Pengetahuan Kuantitatif (PK) — 25 Sub-bab

_(Catatan PK: Setiap modul wajib merotasi format resmi PK: `PG_5`, `PERNYATAAN_1234`, `KUANTITAS_PQ` tepat 4 opsi A–D, `KECUKUPAN_DATA`, dan `ISIAN_SINGKAT` bilangan eksak tanpa kalkulator.)_

#### Bab 1: Bilangan dan Operasi Aljabar

- **Sub-bab 1.1: Sifat Bilangan (Bulat, Prima, KPK, FPB)** (`pk-01-01`) — _6 Variasi Inti_ **[INTI]**
    1. Sifat Paritas (Ganjil-Genap) dan Tanda Positif-Negatif pada Operasi Aljabar — `[Inti]`
    2. Keterbagian (_Divisibility Rules_), Sisa Pembagian (Modulo Dasar), dan Digit Satuan Berpola — `[Inti]`
    3. Sifat Bilangan Prima, Faktorisasi Prima, dan Banyaknya Faktor Positif Suatu Bilangan — `[Inti]`
    4. Hubungan KPK, FPB, dan Hasil Kali Dua Bilangan ($\text{KPK}(a,b) \times \text{FPB}(a,b) = a \cdot b$) — `[Inti]`
    5. Operasi Pecahan, Bilangan Desimal Berulang, dan Urutan Garis Bilangan Real — `[Inti]`
    6. Bilangan Berurutan (_Consecutive Integers_) dan Representasi Digit Bilangan ($10a + b$) — `[Pengayaan]`
- **Sub-bab 1.2: Eksponen dan Bentuk Akar** (`pk-01-02`) — _5 Variasi Inti_ **[INTI]**
    1. Penyederhanaan dan Perbandingan Nilai Bilangan Berpangkat Besar ($2^{300}$ vs $3^{200}$) — `[Inti]`
    2. Manipulasi Penjumlahan/Pengurangan Eksponen Berbasis Sama ($a^{x+2} - a^x = k$) — `[Inti]`
    3. Merasionalkan Penyebut Bentuk Akar dan Bentuk Akar Bersusun ($\sqrt{(a+b) \pm 2\sqrt{ab}}$) — `[Inti]`
    4. Persamaan Eksponen yang Dapat Diubah ke Bentuk Kuadrat ($a^{2x} + p \cdot a^x + q = 0$) — `[Pengayaan]`
    5. Evaluasi Bentuk Akar Bersarang Tak Hingga Sederhana ($\sqrt{a + \sqrt{a + \dots}}$) — `[Pengayaan]`
- **Sub-bab 1.3: Logaritma Dasar** (`pk-01-06`) — _4 Variasi Inti_ **[INTI]**
    1. Konversi Bentuk Eksponen $\leftrightarrow$ Logaritma ($a^c = b \iff {}^a\log b = c$) dan Syarat Numerus/Basis — `[Inti]`
    2. Sifat Dasar Operasi Logaritma (Penjumlahan, Pengurangan, Pangkat Numerus & Basis) — `[Inti]`
    3. Sifat Perubahan Basis dan Rantai Perkalian (${}^a\log b \cdot {}^b\log c = {}^a\log c$) — `[Inti]`
    4. Persamaan Logaritma Sederhana dan Substitusi Bentuk Kuadrat — `[Pengayaan]`
- **Sub-bab 1.4: Operasi Aljabar dan Pemfaktoran** (`pk-01-03`) — _5 Variasi Inti_ **[INTI]**
    1. Identitas Aljabar Kuadrat & Kubik ($x^2+y^2, (x+y)^2, x^2-y^2, x^3 \pm y^3$) — `[Inti]`
    2. Bentuk Aljabar Simetris Resiprokal ($x + \frac{1}{x} = k \implies x^2 + \frac{1}{x^2}, x^3 + \frac{1}{x^3}$) — `[Pengayaan]`
    3. Penyederhanaan Pecahan Aljabar Rasional dan Pembagian Polinomial Derajat Dua — `[Inti]`
    4. Manipulasi Sistem Persamaan Non-Linear Tanpa Mencari Nilai Individu Variabel — `[Inti]`
    5. Penentuan Nilai Maksimum/Minimum Ekspresi Aljabar dengan Melengkapkan Kuadrat Sempurna — `[Pengayaan]`
- **Sub-bab 1.5: Persamaan dan Pertidaksamaan Linear & Rasional** (`pk-01-04`) — _4 Variasi Inti_ **[INTI]**
    1. Sistem Persamaan Linear dengan Parameter (Syarat Solusi Tunggal, Tak Hingga, atau Tidak Ada) — `[Inti]`
    2. Pertidaksamaan Linear Satu Variabel dan Jebakan Perkalian Bilangan Negatif — `[Inti]`
    3. Pertidaksamaan Rasional (Pecahan Aljabar) pada Garis Bilangan dengan Syarat Penyebut $\neq 0$ — `[Inti]`
    4. Manipulasi Rentang Pertidaksamaan Gabungan (Jika $a < x < b$ dan $c < y < d$, cari rentang $x-y, xy, x/y$) — `[Inti]`
- **Sub-bab 1.6: Persamaan dan Pertidaksamaan Nilai Mutlak** (`pk-01-07`) — _3 Variasi Inti_ **[PENGAYAAN]**
    1. Persamaan Nilai Mutlak Dasar ($|ax + b| = c$ dan $|f(x)| = |g(x)|$) — `[Inti]`
    2. Pertidaksamaan Nilai Mutlak Bentuk $<, \le, >, \ge$ pada Garis Bilangan — `[Inti]`
    3. Interpretasi Jarak pada Garis Bilangan dan Kombinasi Dua Nilai Mutlak Sederhana — `[Pengayaan]`
- **Sub-bab 1.7: Persamaan dan Fungsi Kuadrat** (`pk-01-05`) — _6 Variasi Inti_ **[INTI]**
    1. Teorema Vieta: Jumlah, Hasil Kali, dan Ekspresi Simetris Akar-akar ($x_1 + x_2, x_1 x_2, x_1^2 + x_2^2, |x_1 - x_2|$) — `[Inti]`
    2. Analisis Diskriminan ($D > 0, D = 0, D < 0$) dan Syarat Definit Positif/Negatif — `[Inti]`
    3. Menyusun Persamaan Kuadrat Baru yang Akar-akarnya Berelasi dengan Persamaan Awal — `[Inti]`
    4. Karakteristik Grafik Parabola (Titik Puncak, Sumbu Simetri, Titik Potong Sumbu, dan Tanda Koefisien $a, b, c$) — `[Inti]`
    5. Kedudukan Garis terhadap Parabola (Memotong di 2 Titik, Menyinggung, Tidak Memotong) — `[Inti]`
    6. Pertidaksamaan Kuadrat dan Syarat Tanda Akar (Kedua Akar Positif, Berlainan Tanda) — `[Inti]`

#### Bab 2: Fungsi dan Barisan

- **Sub-bab 2.1: Relasi, Domain, dan Range Fungsi** (`pk-02-01`) — _4 Variasi Inti_ **[INTI]**
    1. Syarat Domain Alami Fungsi Akar ($\sqrt{f(x)} \implies f(x) \ge 0$) dan Fungsi Pecahan ($g(x) \neq 0$) — `[Inti]`
    2. Penentuan Daerah Hasil (_Range_) Fungsi Kuadrat dan Fungsi Rasional pada Domain Terbatas — `[Inti]`
    3. Evaluasi Nilai Fungsi Sepotong-Sepotong (_Piecewise Function_) dan Fungsi Implisit ($f(x+a) = \dots$) — `[Inti]`
    4. Sifat Fungsi Satu-Satu (Syarat Punya Invers), Fungsi Genap, dan Fungsi Ganjil dari Grafik/Rumus — `[Pengayaan]`
- **Sub-bab 2.2: Fungsi Komposisi dan Invers** (`pk-02-02`) — _5 Variasi Inti_ **[INTI]**
    1. Evaluasi Nilai $(f \circ g)(a)$ dan $(g \circ f)^{-1}(a)$ dari Rumus, Tabel, atau Grafik — `[Inti]`
    2. Menentukan Fungsi $f(x)$ jika Diketahui $(f \circ g)(x)$ dan $g(x)$ (atau Sebaliknya) — `[Inti]`
    3. Invers Fungsi Rasional Linear $f(x) = \frac{ax+b}{cx+d}$ dan Fungsi Kuadrat — `[Inti]`
    4. Sifat Komposisi Invers $(f \circ g)^{-1}(x) = (g^{-1} \circ f^{-1})(x)$ dan $f(a) = b \iff f^{-1}(b) = a$ — `[Inti]`
    5. Komposisi Fungsi Berulang $f^{(n)}(x) = (f \circ f \circ \dots \circ f)(x)$ yang Membentuk Pola Siklik — `[Pengayaan]`
- **Sub-bab 2.3: Operasi Fungsi Baru (Simbol Khusus)** (`pk-02-03`) — _4 Variasi Inti_ **[INTI]**
    1. Operasi Biner Simbol Tunggal ($a \otimes b = 2a - b^2 + ab$) dengan Evaluasi Berurutan/Bersarang — `[Inti]`
    2. Operasi Simbol Bersyarat (Aturan Berbeda Jika $a > b$ vs $a \le b$ atau Ganjil vs Genap) — `[Inti]`
    3. Mencari Nilai Variabel $x$ dari Persamaan yang Melibatkan Simbol Operasi Khusus ($x \star 3 = 15$) — `[Inti]`
    4. Pengujian Sifat Komutatif, Asosiatif, dan Elemen Identitas pada Operasi Simbol Baru — `[Pengayaan]`
- **Sub-bab 2.4: Barisan dan Deret Aritmetika & Geometri** (`pk-02-04`) — _6 Variasi Inti_ **[INTI]**
    1. Hubungan Suku ke-$n$ ($U_n$) dan Jumlah $n$ Suku Pertama ($S_n$) pada Barisan Aritmetika ($U_n = S_n - S_{n-1}$) — `[Inti]`
    2. Sifat Suku Tengah dan Sisipan pada Barisan Aritmetika maupun Geometri — `[Inti]`
    3. Tiga Bilangan Membentuk Barisan Aritmetika, Jika Diubah Sukunya Membentuk Barisan Geometri (dan Sebaliknya) — `[Inti]`
    4. Rasio, Suku ke-$n$, dan Hasil Kali Suku-suku pada Barisan Geometri — `[Inti]`
    5. Deret Geometri Tak Hingga Konvergen ($|r| < 1$, Jumlah Suku Ganjil vs Suku Genap) — `[Inti]`
    6. Barisan Rekurensi Sederhana (Mencari Suku Awal $a_4, a_5$ atau Pola Siklik Berulang) — `[Pengayaan]`
- **Sub-bab 2.5: Algoritma Diagram Alir (Flowchart) Bilangan** (`pk-02-05`) — _4 Variasi Inti_ **[INTI]**
    1. Penelusuran Alur Tunggal (_Single-Pass_) untuk Menentukan Output dari Input $x$ — `[Inti]`
    2. Penelusuran Alur dengan Percabangan Bersyarat (_If–Else_ Ganjil/Genap atau Perbandingan Nilai) — `[Inti]`
    3. Penelusuran Alur Berulang (_Looping_ Terbatas 3–5 Iterasi) untuk Mencari Nilai Akhir — `[Inti]`
    4. Penelusuran Mundur (_Backtracking_) untuk Menentukan Nilai Input dari Output yang Diketahui — `[Pengayaan]`

#### Bab 3: Himpunan dan Kombinatorika

- **Sub-bab 3.1: Operasi Himpunan dan Diagram Venn** (`pk-03-01`) — _5 Variasi Inti_ **[INTI]**
    1. Prinsip Inklusi-Eksklusi 2 dan 3 Himpunan ($n(A \cup B \cup C)$) — `[Inti]`
    2. Operasi Komplemen, Selisih ($A - B$), dan Gabungan Selisih Dua Himpunan pada Diagram Venn — `[Inti]`
    3. Penentuan Nilai Maksimum dan Minimum Irisan Dua Himpunan ($n(A \cap B)_{\min/\max}$) — `[Pengayaan]`
    4. Analisis Daerah yang Diarsir pada Diagram Venn 3 Himpunan ke dalam Notasi Himpunan — `[Inti]`
    5. Kardinalitas Himpunan Bagian (_Power Set_: $2^n$) dengan Syarat Memuat/Tidak Memuat Elemen Tertentu — `[Pengayaan]`
- **Sub-bab 3.2: Kaidah Pencacahan, Permutasi, dan Kombinasi** (`pk-03-02`) — _5 Variasi Inti_ **[INTI]**
    1. Aturan Perkalian (_Filling Slots_): Penyusunan Angka/Kode dengan Syarat Ganjil/Genap, Lebih Besar dari $K$, Tanpa Pengulangan — `[Inti]`
    2. Permutasi dengan Pembatasan Posisi (Objek Tertentu Harus Berdampingan vs Tidak Boleh Berdampingan) — `[Inti]`
    3. Permutasi Unsur Sama dan Permutasi Siklis — `[Inti]`
    4. Kombinasi Pemilihan Tim/Panitia dengan Syarat Kuota Gender/Jabatan atau Konflik Anggota — `[Inti]`
    5. Kombinatorika Geometri (Banyaknya Segitiga, Garis, atau Jajar Genjang dari Titik-titik pada Bidang) — `[Pengayaan]`
- **Sub-bab 3.3: Peluang Kejadian Majemuk dan Bersyarat** (`pk-03-03`) — _5 Variasi Inti_ **[INTI]**
    1. Peluang Klasik menggunakan Kombinasi (Pengambilan Bola/Kartu Sekaligus Tanpa Pengembalian) — `[Inti]`
    2. Peluang Gabungan Dua Kejadian Saling Lepas vs Tidak Saling Lepas ($P(A \cup B)$) — `[Inti]`
    3. Peluang Dua Kejadian Saling Bebas ($P(A \cap B) = P(A) \cdot P(B)$) dan Peluang Komplemen ("Minimal Satu") — `[Inti]`
    4. Peluang Bersyarat ($P(A|B)$) pada Pengambilan Berurutan atau Tabel Kontingensi Dua Arah — `[Inti]`
    5. Peluang Empiris dan Frekuensi Harapan — `[Pengayaan]`

#### Bab 4: Statistika Dasar

- **Sub-bab 4.1: Ukuran Pemusatan (Data Tunggal & Data Berkelompok)** (`pk-04-01`) — _6 Variasi Inti_ **[INTI]**
    1. Menentukan Nilai Variabel yang Hilang dari Kumpulan Data jika Diketahui Mean, Median, dan Modus — `[Inti]`
    2. Analisis Urutan Data Bulat Positif: Mencari Nilai Maksimum/Minimum Suatu Data dengan Batasan Mean & Median — `[Inti]`
    3. Ukuran Pemusatan dari Tabel Distribusi Frekuensi Tunggal dan Diagram Batang — `[Inti]`
    4. Data Berkelompok (Tepi Kelas $a - 0{,}5$, Titik Tengah, Kelas Median & Kelas Modus pada Histogram/Tabel) — `[Inti]`
    5. Sifat Ketahanan (_Robustness_) Median dibanding Mean terhadap Pencilan (_Outlier_) — `[Pengayaan]`
    6. Hubungan Aljabar antar Rata-rata Subset Data — `[Inti]`
- **Sub-bab 4.2: Ukuran Penyebaran (Jangkauan, Kuartil, Simpangan)** (`pk-04-02`) — _4 Variasi Inti_ **[PENGAYAAN]**
    1. Kombinasi Syarat Jangkauan ($R = x_{\max} - x_{\min}$), Mean, dan Median untuk Menentukan Data Lengkap — `[Inti]`
    2. Penentuan Kuartil Bawah ($Q_1$), Kuartil Tengah ($Q_2$), Kuartil Atas ($Q_3$), dan Jangkauan Antarkuartil ($H = Q_3 - Q_1$) — `[Inti]`
    3. Simpangan Rata-rata, Ragam (Variansi), dan Simpangan Baku untuk Data Kecil — `[Pengayaan]`
    4. Identifikasi Himpunan Data yang Memiliki Simpangan Baku Terbesar/Terkecil Tanpa Menghitung Penuh — `[Pengayaan]`
- **Sub-bab 4.3: Perubahan Data dan Gabungan Rata-Rata** (`pk-04-03`) — _4 Variasi Inti_ **[INTI]**
    1. Rata-rata Gabungan (_Weighted Mean_) Dua atau Tiga Kelompok dan Mencari Rasio Jumlah Anggota Kelompok — `[Inti]`
    2. Perubahan Rata-rata Akibat Penambahan, Pengurangan, atau Penggantian Satu/Dua Nilai Data — `[Inti]`
    3. Efek Transformasi Linear Data ($y_i = a x_i + b$) terhadap Ukuran Pemusatan (Ikut dikali & ditambah) vs Ukuran Penyebaran (Hanya dikali $|a|$) — `[Inti]`
    4. Koreksi Rata-rata Akibat Kesalahan Pencatatan Nilai Data — `[Inti]`

#### Bab 5: Geometri dan Pengukuran

- **Sub-bab 5.1: Sudut dan Garis Sejajar** (`pk-05-01`) — _4 Variasi Inti_ **[INTI]**
    1. Hubungan Sudut pada Dua Garis Sejajar yang Dipotong Garis Transversal (Garis Bantu Patah/Zig-zag) — `[Inti]`
    2. Sudut Dalam dan Sudut Luar Segitiga (Teorema Sudut Luar & Segitiga Sama Kaki) — `[Inti]`
    3. Sudut pada Poligon Beraturan Segi-$n$ dan Sudut Pusat/Sudut Keliling Lingkaran — `[Inti]`
    4. Sistem Persamaan Aljabar pada Hubungan Sudut Berpelurus, Berpenyiku, dan Bertolak Belakang — `[Inti]`
- **Sub-bab 5.2: Bangun Datar: Segitiga, Pythagoras, dan Kesebangunan** (`pk-05-02`) — _4 Variasi Inti_ **[INTI]**
    1. Teorema Pythagoras, Tripel Pythagoras, dan Garis Tinggi/Garis Berat Segitiga — `[Inti]`
    2. Perbandingan Luas Segitiga yang Memiliki Tinggi Sama (Sebanding dengan Rasio Alas) — `[Inti]`
    3. Kesebangunan dan Kekongruenan Segitiga (Garis Sejajar dalam Segitiga & Segitiga Siku-siku Berbagi Sudut) — `[Inti]`
    4. Efek Perubahan Skala Dimensi Panjang ($k$) terhadap Keliling ($k$) dan Luas ($k^2$) Bangun Datar — `[Inti]`
- **Sub-bab 5.3: Bangun Datar: Segi Empat, Lingkaran, dan Luas Daerah Diarsir** (`pk-05-05`) — _4 Variasi Inti_ **[INTI]**
    1. Sifat dan Luas Segi Empat (Jajar Genjang, Belah Ketupat, Trapesium, Layang-layang) — `[Inti]`
    2. Unsur Lingkaran (Panjang Busur, Luas Juring, dan Luas Tembereng) — `[Inti]`
    3. Garis Singgung Lingkaran (Garis Singgung Persekutuan Dalam/Luar & Segitiga Siku-Siku Jari-Jari) — `[Inti]`
    4. Luas Daerah yang Diarsir pada Gabungan/Irisan Persegi, Segitiga, dan Lingkaran — `[Inti]`
- **Sub-bab 5.4: Bangun Ruang (Volume, Luas Permukaan, Jarak Titik-Garis)** (`pk-05-03`) — _5 Variasi Inti_ **[INTI]**
    1. Volume dan Luas Permukaan Kubus, Balok, Prisma, Limas, Tabung, Kerucut, dan Bola — `[Inti]`
    2. Perbandingan Volume Bangun Ruang yang Sebangun atau Bangun Ruang di Dalam Bangun Ruang (_Inscribed Solids_) — `[Inti]`
    3. Panjang Diagonal Bidang dan Diagonal Ruang pada Kubus dan Balok — `[Inti]`
    4. Jarak Titik ke Titik dan Titik ke Garis pada Kubus/Balok/Limas (Proyeksi Segitiga 2D) — `[Pengayaan]`
    5. Perubahan Tinggi Permukaan Zat Cair saat Benda Padat Dicelupkan ke Dalam Wadah — `[Pengayaan]`
- **Sub-bab 5.5: Sistem Koordinat Kartesius, Garis Lurus, dan SPtLDV** (`pk-05-04`) — _5 Variasi Inti_ **[INTI]**
    1. Gradien dan Persamaan Garis Lurus yang Sejajar ($m_1 = m_2$) atau Tegak Lurus ($m_1 \cdot m_2 = -1$) — `[Inti]`
    2. Titik Potong Dua Garis, Jarak Dua Titik, dan Koordinat Titik Pembagi Ruas Garis — `[Inti]`
    3. Luas Bangun Datar yang Dibatasi oleh Beberapa Garis Lurus dan Sumbu Koordinat — `[Inti]`
    4. Jarak Titik ke Garis Lurus ($d = \frac{|Ax_1 + By_1 + C|}{\sqrt{A^2 + B^2}}$; pencerminan dipusatkan di `pk-06-01`) — `[Pengayaan]`
    5. Sistem Pertidaksamaan Linear Dua Variabel (Menentukan Daerah Himpunan Penyelesaian / Nilai Optimum) — `[Inti]`

#### Bab 6: Geometri Transformasi Dasar dan Trigonometri Segitiga Siku-Siku

- **Sub-bab 6.1: Transformasi Geometri Dasar pada Bidang Kartesius** (`pk-06-01`) — _4 Variasi Inti_ **[PENGAYAAN]**
    1. Translasi (Pergeseran) Titik, Ruas Garis, dan Persamaan Garis/Parabola Sederhana — `[Inti]`
    2. Refleksi (Pencerminan) terhadap Sumbu $X$, Sumbu $Y$, Titik Asal $(0,0)$, serta Garis $y = x$ dan $y = -x$ — `[Inti]`
    3. Rotasi (Perputaran) $90^\circ, -90^\circ,$ dan $180^\circ$ Berpusat di $(0,0)$ atau Titik $(a,b)$ — `[Pengayaan]`
    4. Dilatasi (Perkalian Skala) Pusat $(0,0)$ dan Dampaknya terhadap Koordinat Titik serta Luas Bangun Datar — `[Pengayaan]`
- **Sub-bab 6.2: Trigonometri Segitiga Siku-Siku dalam Pengukuran Geometri** (`pk-06-02`) — _3 Variasi Inti_ **[INTI]**
    1. Penentuan Perbandingan $\sin, \cos, \tan$ pada Segitiga Siku-Siku dari Dua Panjang Sisi — `[Inti]`
    2. Penggunaan Nilai Sudut Istimewa ($0^\circ, 30^\circ, 45^\circ, 60^\circ, 90^\circ$) untuk Menghitung Panjang Sisi atau Luas Bangun Datar — `[Inti]`
    3. Pengaitan Segitiga Siku-Siku Bersusun untuk Menentukan Panjang Ruas Garis Tak Langsung — `[Pengayaan]`

---

### Subtes 5: Literasi dalam Bahasa Indonesia / LIP (LBI) — 10 Sub-bab

_(Acuan Resmi SNPMB & Permendiktisaintek 3/2026: Bab 1 fokus 100% pada teknik bedah wacana & pola pengecoh; Bab 2 fokus 100% pada anatomi genre khusus & glosarium mikro bidang tanpa mengulang teori dasar Bab 1.)_

#### Bab 1: Teknik Bedah Wacana & Multimodal

- **Sub-bab 1.1: Pencarian Fakta Eksplisit dan Verifikasi Benar–Salah** (`lbi-01-01`) — _5 Variasi Inti_ **[INTI]**
    1. Identifikasi Fakta, Penyebab, Definisi, Kronologi, dan Data Spesifik Tersurat (_Scanning & Skimming_) — `[Inti]`
    2. Menentukan Pernyataan yang **BENAR/SESUAI** dengan Isi Bacaan (Parafrasa Fakta Eksplisit) — `[Inti]`
    3. Menentukan Pernyataan yang **TIDAK SESUAI/BERTENTANGAN** dengan Isi Bacaan (_Exception Question_) — `[Inti]`
    4. Format Tabel Matriks **Benar – Salah** (4–5 Pernyataan Sekaligus untuk Diverifikasi terhadap Wacana) — `[Inti]`
    5. Membedakan Informasi Tersurat vs Asumsi Luar serta Verifikasi Akurasi Kuantor & Kausalitas — `[Inti]`
- **Sub-bab 1.2: Pokok Bahasan dan Fungsi Antarparagraf** (`lbi-01-03`) — _4 Variasi Inti_ **[INTI]**
    1. Menentukan Gagasan Pokok/Inti Pembahasan dari Satu Paragraf Tertentu dalam Teks Multi-Paragraf — `[Inti]`
    2. Memetakan Rangkuman Alur Topik dari Paragraf 1 hingga Paragraf Terakhir — `[Inti]`
    3. Menentukan Fungsi Retoris Paragraf X terhadap Paragraf Y (Penjelas, Contoh Kasus, Kontradiksi, Solusi, Akibat) — `[Inti]`
    4. Merumuskan Judul atau Subjudul yang Mencerminkan Payung Besar Seluruh Bacaan — `[Pengayaan]`
- **Sub-bab 1.3: Simpulan Implisit dan Prediksi Isi Teks** (`lbi-02-01`) — _5 Variasi Inti_ **[INTI]**
    1. Menarik Simpulan Logis (_Inferensi_) yang Tidak Tertulis Langsung tetapi Pasti Benar Berdasarkan Fakta Teks — `[Inti]`
    2. Memprediksi Dampak/Konsekuensi Jangka Panjang jika Fenomena dalam Teks Terus Berlangsung — `[Inti]`
    3. Merumuskan Solusi atau Rekomendasi Kebijakan yang Paling Relevan dengan Akar Masalah di Teks — `[Inti]`
    4. Menentukan Maksud Tersembunyi dari Pernyataan Tokoh/Pakar yang Dikutip dalam Bacaan — `[Pengayaan]`
    5. Menjelaskan Mengapa Suatu Fenomena Terjadi Berdasarkan Penggabungan Informasi dari Dua Paragraf Berbeda — `[Inti]`
- **Sub-bab 1.4: Perbandingan dan Sintesis Antarteks (Dua Teks)** (`lbi-02-02`) — _4 Variasi Inti_ **[INTI]**
    1. Membandingkan Persamaan dan Perbedaan Sudut Pandang antara **Teks 1 dan Teks 2** — `[Inti]`
    2. Evaluasi Bagaimana Data di Teks 2 Memperkuat, Memperlemah, atau Merinci Klaim di Teks 1 — `[Inti]`
    3. Sintesis Informasi: Menggabungkan Temuan Teks 1 dan Teks 2 untuk Menarik Kesimpulan Baru — `[Inti]`
    4. Membandingkan Ruang Lingkup, Fokus Pembahasan, atau Nada Sikap antara Dua Penulis — `[Pengayaan]`
- **Sub-bab 1.5: Evaluasi Kredibilitas, Fakta–Opini, dan Metodologi Bacaan** (`lbi-02-03`) — _5 Variasi Inti_ **[INTI]**
    1. Membedakan Kalimat Fakta Empiris/Data Terukur vs Kalimat Opini/Penilaian Subjektif Penulis — `[Inti]`
    2. Mengevaluasi Kekuatan dan Kelemahan Argumen atau Metodologi Penelitian yang Dijelaskan dalam Teks — `[Inti]`
    3. Mengidentifikasi Keberpihakan (_Bias_), Kepentingan, dan Kredibilitas Sumber/Narasumber dalam Teks — `[Pengayaan]`
    4. Menilai Kecukupan Bukti yang Disajikan Penulis untuk Mendukung Klaim Utamanya — `[Inti]`
    5. Mengidentifikasi Asumsi Dasar Penulis dan Potensi Cacat Logika dalam Opini Tajuk Rencana — `[Pengayaan]`
- **Sub-bab 1.6: Analisis Infografik dan Teks Multimodal** (`lbi-02-04`) — _4 Variasi Inti_ **[INTI]**
    1. Sinkronisasi Informasi antara Teks Narasi dengan Tabel/Grafik Pendamping — `[Inti]`
    2. Menemukan Anomali atau Ketidaksesuaian antara Klaim di Teks dengan Angka di Tabel/Infografik — `[Inti]`
    3. Menarik Simpulan Komprehensif dengan Mengintegrasikan Data Visual dan Penjelasan Kualitatif Teks — `[Inti]`
    4. Memprediksi Nilai atau Kategori Data pada Tabel Berdasarkan Aturan yang Dijelaskan dalam Bacaan — `[Inti]`

#### Bab 2: Anatomi Genre Khusus & Literasi Ilmu Pengetahuan

- **Sub-bab 2.1: Literasi Teks Saintek dan Kesehatan (Eksplanasi & Riset)** (`lbi-03-03`) — _4 Variasi Inti_ **[INTI]**
    1. Pemahaman Mekanisme Proses Alam, Teknologi, Lingkungan, atau Fisiologi Kesehatan dalam Teks Ilmiah Populer — `[Inti]`
    2. Penafsiran Variabel Penelitian, Kelompok Kontrol/Perlakuan, dan Simpulan Hasil Eksperimen — `[Inti]`
    3. Evaluasi Keterbatasan Riset dan Aplikasi Praktis Temuan Sains bagi Masyarakat — `[Inti]`
    4. Verifikasi Klaim Medis/Teknologi Berdasarkan Bukti Ilmiah yang Dipaparkan dalam Wacana (+ Glosarium Mikro 8–10 Istilah) — `[Inti]`
- **Sub-bab 2.2: Literasi Teks Sosial-Humaniora, Ekonomi, dan Kebijakan** (`lbi-03-04`) — _4 Variasi Inti_ **[INTI]**
    1. Analisis Hubungan Sebab-Akibat Fenomena Sosial, Demografi, Budaya, atau Kebijakan Publik — `[Inti]`
    2. Penafsiran Dinamika Ekonomi (Inflasi, Pasar Kerja, UMKM, Transisi Energi) Berdasarkan Wacana Analitis — `[Inti]`
    3. Identifikasi Dampak Kebijakan terhadap Kelompok Masyarakat yang Berbeda — `[Inti]`
    4. Sintesis Argumen Pro dan Kontra dalam Wacana Kebijakan Publik atau Sosiologi (+ Glosarium Mikro 8–10 Istilah) — `[Inti]`
- **Sub-bab 2.3: Literasi Teks Ulasan (Review Text)** (`lbi-03-05`) — _4 Variasi Inti_ **[INTI]**
    1. Identifikasi Kekhasan dan Kelengkapan Paparan Objek Bahasan (Buku, Film, Produk, atau Karya) — `[Inti]`
    2. Evaluasi Keakuratan Paparan Kelebihan dan Kekurangan Objek Berdasarkan Bukti Teks — `[Inti]`
    3. Penilaian Ketepatan Opini, Argumen Evaluatif, dan Rekomendasi Penulis Ulasan — `[Inti]`
    4. Perbandingan Penilaian Dua Pengulas Berbeda terhadap Satu Objek yang Sama — `[Pengayaan]`
- **Sub-bab 2.4: Literasi Teks Sastra (Prosa dan Puisi Modern)** (`lbi-03-01`) — _5 Variasi Inti_ **[PENGAYAAN]**
    1. Tema Sentral, Konflik Batin/Sosial Tokoh, dan Amanat Tersirat dari Kutipan Prosa — `[Inti]`
    2. Watak Tokoh melalui Teknik Dramatik (Dialog, Tindakan, Pikiran, Reaksi) dan Kutipan Bukti Teks — `[Inti]`
    3. Tahapan Alur, Sudut Pandang, Latar Suasana Psikologis, dan Prediksi Tindakan Tokoh — `[Pengayaan]`
    4. Penafsiran Makna Kias, Simbolik, dan Citraan pada Larik/Bait Puisi Modern — `[Inti]`
    5. Evaluasi Nilai Moral, Sosial, dan Budaya yang Terefleksi pada Karya Sastra — `[Pengayaan]`

---

### Subtes 6: Literasi dalam Bahasa Inggris (LBE) — 8 Sub-bab

_(Format wacana: Single Passage Akademik/Saintek/Soshum, Paired Passages [Text 1 & Text 2], Online Discussion Forum Thread, dan Passage–Thread Hybrid.)_

#### Bab 1: Main Idea, Purpose, Tone, & Organization

- **Sub-bab 1.1: Main Idea, Topic, Best Title, and Summary** (`lbe-01-01`) — _5 Variasi Inti_ **[INTI]**
    1. _Primary Topic / Main Idea of the Entire Passage_ (Merangkum tesis utama tanpa terjebak detail 1 paragraf) — `[Inti]`
    2. _Main Idea of a Specific Paragraph_ (Menentukan gagasan inti paragraf tertentu) — `[Inti]`
    3. _Best Title for the Passage_ & _Central Question Answered by the Text_ — `[Inti]`
    4. _Best Overall Summary / Conclusion_ yang Menyaring Detail Minor dan Spekulasi — `[Inti]`
    5. _Concluding Consensus / Takeaway from a Multi-User Discussion Thread_ — `[Inti]`
- **Sub-bab 1.2: Author's Purpose, Tone, Attitude, and Bias** (`lbe-01-02`) — _5 Variasi Inti_ **[INTI]**
    1. _Overall Communicative Purpose_ (_To argue, to inform, to refute, to compare, to warn_) — `[Inti]`
    2. _Rhetorical Purpose of a Specific Detail, Quote, or Sentence_ ("Why does the author mention X?") — `[Inti]`
    3. _Author's Tone & Perspective_ (_Objective, Skeptical, Cautious, Critical, Concerned, Ambivalent_ + Laci Glosarium Nada) — `[Inti]`
    4. _Commenter's Purpose & Attitude in a Forum Thread_ (_Supportive, Dismissive, Sarcastic, Nuanced_) — `[Inti]`
    5. _Detecting Authorial Bias, Hedging, and One-Sided Argumentation Through Diction_ — `[Pengayaan]`
- **Sub-bab 1.3: Audience, Text Organization, Paragraph Prediction, and Sentence Insertion** (`lbe-01-03`) — _4 Variasi Inti_ **[PENGAYAAN]**
    1. _Intended Audience / Source of Publication & Overall Organizational Structure_ (_Chronological, Problem-Solution, Compare-Contrast_) — `[Inti]`
    2. _Relationship Between Two Consecutive Paragraphs_ ("How does paragraph 3 relate to paragraph 2?") — `[Inti]`
    3. _Predicting the Topic of the Preceding or Following Paragraph_ — `[Pengayaan]`
    4. _Inserting a Sentence into the Most Logical Position within a Paragraph_ — `[Inti]`

#### Bab 2: Detailed Information, Paraphrasing, & Language Mechanics

- **Sub-bab 2.1: Stated & Unstated Details, Exceptions, and TFNG Matrix** (`lbe-02-01`) — _5 Variasi Inti_ **[INTI]**
    1. _According to the Passage, Which Statement is TRUE?_ (Parafrasa akurat fakta tersurat) — `[Inti]`
    2. _Comprehending Specific Causal/Procedural Details_ ("What triggers X?") — `[Inti]`
    3. _Matching Commenters/Experts to Stated Opinions in a Thread or Passage–Thread Hybrid_ — `[Inti]`
    4. _Evaluating True/False/Not Given Matrix Statements_ terhadap Fakta Eksplisit Bacaan — `[Inti]`
    5. _Negative Factual Information (EXCEPT) & Identifying Divergent/Contradicting Commenters_ — `[Inti]`
- **Sub-bab 2.2: Restating and Paraphrasing Complex Sentences** (`lbe-02-03`) — _4 Variasi Inti_ **[INTI]**
    1. _Best Restatement of a Highlighted Complex Sentence_ (Mempertahankan klausa inti dan hubungan logis) — `[Inti]`
    2. _Equivalent Conditional or Causal Meaning in Different Grammatical Structures_ — `[Pengayaan]`
    3. _Decoding Academic Hedging & Negative Inversion_ (*Not only did..., Rarely does...*) dalam Parafrasa — `[Inti]`
    4. _Summarizing a Commenter's Core Argument in One Paraphrased Sentence_ — `[Inti]`
- **Sub-bab 2.3: Pronoun Reference, Contextual Vocabulary, and Modal Verbs** (`lbe-02-04`) — _5 Variasi Inti_ **[INTI]**
    1. _Contextual Synonym of Academic/Polysemous Words_ ("The word 'arrest' in paragraph 2 is closest in meaning to...") — `[Inti]`
    2. _Interpreting Idiomatic Expressions and Phrasal Verbs in Context_ (Khususnya pada _Forum Thread_) — `[Inti]`
    3. _Pronoun & Demonstrative Reference_ ("The word 'they' / 'this phenomenon' refers to...") — `[Inti]`
    4. _Word Replacement Without Altering the Pragmatic Nuance of the Sentence_ — `[Inti]`
    5. _Pragmatic Function of Modal Verbs in Context_ (_can, may, might, must, should_ sebagai kemungkinan, keharusan, saran, atau simpulan logis) — `[Inti]`

#### Bab 3: Inference & Multi-Text Synthesis

- **Sub-bab 3.1: Drawing Logical Inferences and Predictions** (`lbe-03-01`) — _5 Variasi Inti_ **[INTI]**
    1. _Strict Logical Inference_ ("What can be reasonably inferred about X from paragraph 3?") — `[Inti]`
    2. _Inferring Unstated Assumptions Underlying the Author's or Commenter's Claim_ — `[Inti]`
    3. _Predicting Outcomes Based on Textual Evidence_ ("What would most likely happen if condition Y were removed?") — `[Inti]`
    4. _Inferring Implied Cause-and-Effect Relationships_ — `[Inti]`
    5. _Data & Chart Integration Inference_ (Menggabungkan grafik/tabel bahasa Inggris dengan klaim teks) — `[Pengayaan]`
- **Sub-bab 3.2: Comparing Two Related Texts (Paired Passages)** (`lbe-03-04`) — _5 Variasi Inti_ **[INTI]**
    1. _Relationship Between Text 1 and Text 2_ (Contoh kasus, bantahan, perluasan, atau solusi) — `[Inti]`
    2. _Points of Agreement and Disagreement Between Both Authors_ — `[Inti]`
    3. _How the Author of Text 2 Would Most Likely Respond to a Specific Claim in Text 1_ — `[Inti]`
    4. _Synthesizing Shared Conclusions from Both Texts_ — `[Inti]`
    5. _Comparing Methodologies, Tone, or Scope Between Text 1 and Text 2_ — `[Pengayaan]`

---

### Subtes 7: Penalaran Matematika (PM) — 15 Sub-bab

_(Catatan PM: Stimulus kontekstual dunia nyata dengan 3 proses kognitif SNPMB: Formulating, Employing, Interpreting & Evaluating. Setiap tarif pajak/regulasi wajib eksplisit di stimulus. Wajib menyertakan format **Isian Singkat** & cek pembulatan praktis.)_

#### Bab 1: Aritmetika Sosial dan Keuangan

- **Sub-bab 1.1: Untung, Rugi, Diskon, dan Pajak** (`pm-01-01`) — _5 Variasi Inti_ **[INTI]**
    1. Diskon Bertingkat ($a\% + b\%$), Cashback dengan Batas Maksimum, dan Promo "Beli $M$ Gratis $N$" — `[Inti]`
    2. Kalkulasi Harga Jual, Margin Keuntungan Bersih, dan Titik Impas (_Break-Even Point_) Usaha UMKM/Produksi dengan Barang Rusak (Penyusutan) — `[Inti]`
    3. Perhitungan Harga Akhir Melibatkan PPN, Pajak Restoran (_PB1_), dan Biaya Layanan (_Service Charge_) dengan Besaran Tarif Eksplisit — `[Inti]`
    4. Perbandingan Strategi Pembelian Paling Hemat antar Beberapa Toko/Vendor dengan Struktur Promo Berbeda — `[Inti]`
    5. Analisis Bruto, Neto, dan Tara dalam Pengemasan dan Distribusi Logistik Komoditas — `[Pengayaan]`
- **Sub-bab 1.2: Bunga Tunggal, Bunga Majemuk, dan Cicilan** (`pm-01-02`) — _4 Variasi Inti_ **[INTI]**
    1. Pertumbuhan Tabungan/Deposito dengan Bunga Tunggal vs Bunga Majemuk (Potongan Pajak Bunga Eksplisit) — `[Inti]`
    2. Skema Kredit Barang / Pinjaman dengan Bunga Flat Bulanan, Uang Muka (_Down Payment_), dan Penalti Keterlambatan — `[Inti]`
    3. Perbandingan Dua Penawaran Kredit/Investasi untuk Menentukan Opsi dengan Total Nilai Kini/Akhir Terbaik — `[Inti]`
    4. Depresiasi (Penyusutan Nilai Aset Kendaraan/Mesin) secara Linear maupun Persentase Tahunan — `[Pengayaan]`
- **Sub-bab 1.3: Rasio, Proporsi, dan Skala dalam Konteks Nyata** (`pm-01-03`) — _5 Variasi Inti_ **[INTI]**
    1. Pencampuran Larutan/Bahan Baku dengan Konsentrasi atau Rasio Komposisi Tertentu (Menambah Zat Murni untuk Mengubah Rasio) — `[Inti]`
    2. Skala Peta, Denah Arsitektur, dan Konversi Luas Lahan Sebenarnya ($\text{Luas Sebenarnya} = \text{Luas Peta} \times k^2$) — `[Inti]`
    3. Konversi Mata Uang Asing (Kurs Jual vs Kurs Beli) dan Konversi Satuan Majemuk (Dosis Obat, Konsumsi Kalori) — `[Inti]`
    4. Pembagian Keuntungan/Dividen atau Biaya Patungan Berdasarkan Proporsi Kontribusi dan Durasi Waktu — `[Inti]`
    5. Rasio Putaran Mekanis dan Roda Gigi (_Gear Ratio_ Dasar dalam Konteks Perbandingan Berbalik Nilai) — `[Pengayaan]`
- **Sub-bab 1.4: Optimasi Biaya dan Perencanaan Anggaran** (`pm-01-04`) — _4 Variasi Inti_ **[INTI]**
    1. Pemilihan Kombinasi Paket Layanan (Katering, Kuota Internet, Sewa Kendaraan) dengan Biaya Minimum untuk Kapasitas Tertentu — `[Inti]`
    2. Tarif Progresif / Berjenjang (Tagihan Listrik kWh, Air PDAM, Tarif Parkir Jam-jaman, Pajak Penghasilan Simulasi) — `[Inti]`
    3. Alokasi Anggaran Proyek dengan Kendala Kuota Minimum dan Maksimum Tiap Pos Pengeluaran — `[Inti]`
    4. Analisis Biaya Tetap (_Fixed Cost_) vs Biaya Variabel (_Variable Cost_) untuk Keputusan Sewa vs Beli Alat — `[Inti]`

#### Bab 2: Pemodelan Aljabar dan Fungsi

- **Sub-bab 2.1: Sistem Persamaan Linear Kontekstual (SPLDV & SPLTV)** (`pm-02-01`) — _4 Variasi Inti_ **[INTI]**
    1. Pemodelan Transaksi Tiket, Paket Bundling Produk, atau Komposisi Nutrisi ke dalam SPLDV/SPLTV — `[Inti]`
    2. Masalah Keseimbangan Timbangan, Campuran Logam, atau Konversi Poin Permainan — `[Inti]`
    3. SPLTV Kontekstual yang Tidak Membutuhkan Solusi Tiap Variabel, Melainkan Kombinasi Langsung ($x + y + z$) — `[Inti]`
    4. Sistem Persamaan Linear dengan Kendala Bilangan Bulat Non-Negatif (_Diophantine Kontekstual_) — `[Pengayaan]`
- **Sub-bab 2.2: Pemodelan Fungsi Linear dan Kuadrat** (`pm-02-02`) — _5 Variasi Inti_ **[INTI]**
    1. Pemodelan Lintasan Parabolik (Gerak Proyektil Bola, Jembatan Gantung, Pancuran Air) dan Penentuan Tinggi/Jarak Maksimum — `[Inti]`
    2. Optimasi Pendapatan/Keuntungan Saat Harga Dinaikkan Rp$X$ Mengakibatkan Jumlah Pembeli Turun $Y$ Orang (Fungsi Kuadrat) — `[Inti]`
    3. Optimasi Luas Kandang/Lahan Maksimum dengan Panjang Pagar Terbatas yang Menempel pada Dinding — `[Inti]`
    4. Fungsi Penawaran, Permintaan, dan Titik Ekuilibrium Pasar — `[Pengayaan]`
    5. Pemodelan Penyusutan/Pertumbuhan Linear dan Penentuan Titik Potong Dua Fungsi Biaya — `[Inti]`
- **Sub-bab 2.3: Laju Perubahan, Kecepatan, Debit, dan Waktu Kerja Bersama** (`pm-02-03`) — _5 Variasi Inti_ **[INTI]**
    1. Gerak Berpapasan (Berangkat Bersama vs Berbeda Waktu) dan Gerak Susul-Menyusul pada Lintasan Lurus/Melingkar — `[Inti]`
    2. Kecepatan Rata-rata Perjalanan Multi-Segmen dan Gerak Perahu Melawan/Searah Arus Sungai — `[Inti]`
    3. Pengisian dan Pengurasan Tangki Air Secara Bersamaan (Debit Keran Masuk vs Kebocoran Keluar pada Wadah Berbentuk Prisma/Tabung) — `[Inti]`
    4. Produktivitas Kerja Bersama Mesin/Pekerja dengan Efisiensi Berbeda dan Penjadwalan Shift — `[Inti]`
    5. Pembacaan Grafik Jarak-Waktu ($s\text{-}t$) dan Kecepatan-Waktu ($v\text{-}t$) untuk Menghitung Jarak Tempuh Total — `[Pengayaan]`
- **Sub-bab 2.4: Barisan, Piecewise Sequence, dan Pertumbuhan/Peluruhan Eksponensial** (`pm-02-04`) — _5 Variasi Inti_ **[INTI]**
    1. Barisan Aritmetika Kontekstual (Susunan Kursi Gedung Pertunjukan, Tumpukan Pipa, Skema Produksi Bertambah Konstan) — `[Inti]`
    2. Barisan Geometri & Deret Tak Hingga Kontekstual (Panjang Lintasan Bola Memantul, Ayunan Bandul) — `[Inti]`
    3. Barisan Bercabang/Bertahap (_Piecewise Sequence_: Aturan Perubahan Nilai Berbeda antar Periode/Fase) — `[Inti]`
    4. Pertumbuhan Eksponensial (Pembelahan Bakteri, Penyebaran Informasi) dengan Periode Waktu Tertentu — `[Inti]`
    5. Peluruhan Eksponensial (Waktu Paruh Zat Radioaktif, Penurunan Konsentrasi Obat dalam Darah) — `[Pengayaan]`

#### Bab 3: Geometri Terapan dan Pengukuran

- **Sub-bab 3.1: Aplikasi Teorema Pythagoras dan Trigonometri** (`pm-03-01`) — _4 Variasi Inti_ **[INTI]**
    1. Sudut Elevasi dan Sudut Depresi pada Pengukuran Tinggi Gedung, Menara, atau Jarak Kapal dari Mercusuar — `[Inti]`
    2. Aplikasi Pythagoras 2D & 3D (Tangga Bersandar yang Bergeser, Kabel Penyangga Tiang, Jarak Terpendek Lintas Medan) — `[Inti]`
    3. Navigasi Arah Mata Angin / Jurusan Tiga Angka menggunakan Segitiga Siku-Siku dan Vektor Komponen Sederhana — `[Pengayaan]`
    4. Kemiringan Atap Bangunan dan Jalan Tanjakan (_Ramp_) dalam Pengukuran Konstruksi — `[Pengayaan]`
- **Sub-bab 3.2: Luas, Volume Bangun Gabungan, dan Lingkaran Fisik** (`pm-03-02`) — _6 Variasi Inti_ **[INTI]**
    1. Perhitungan Kebutuhan Material (Cat, Keramik, Kaca, Terpal) pada Bangun Ruang Gabungan (Tenda Tabung-Kerucut, Kolam Renang Dasar Miring) — `[Inti]`
    2. Kapasitas Wadah dan Pengemasan Optimum (Kotak Kecil di Dalam Kontainer dengan Orientasi Berbeda) — `[Inti]`
    3. Volume Benda Putar / Pipa Berongga (Cincin Silinder) dan Berat Total Berdasarkan Massa Jenis ($\rho = m/V$) — `[Pengayaan]`
    4. Luas Lahan Pertanian/Taman Berbentuk Gabungan Lingkaran dan Poligon dengan Jalur Pejalan Kaki di Sekelilingnya — `[Inti]`
    5. Perpindahan Volume Cairan dari Wadah Berbentuk Kerucut/Bola ke Wadah Tabung/Balok — `[Inti]`
    6. Lintasan Roda Berputar (Keliling & Banyak Putaran) serta Panjang Sabuk Lilitan Katrol (_Pulley Belt_) — `[Pengayaan]`
- **Sub-bab 3.3: Kesebangunan pada Bayangan dan Peta** (`pm-03-03`) — _4 Variasi Inti_ **[PENGAYAAN]**
    1. Pengukuran Tinggi Pohon/Gedung Menggunakan Panjang Bayangan atau Cermin Datar di Tanah — `[Inti]`
    2. Dinamika Panjang Bayangan Orang yang Berjalan Menjauhi/Mendekati Tiang Lampu Jalan — `[Pengayaan]`
    3. Penentuan Lebar Sungai atau Jarak Tak Terjangkau Menggunakan Segitiga Sebangun (Patok Pengukur) — `[Inti]`
    4. Perbandingan Dimensi pada Fotografi (Jarak Lensa, Ukuran Sensor, dan Tinggi Objek) atau Proyektor Layar — `[Pengayaan]`
- **Sub-bab 3.4: Pengukuran Waktu, Zona Waktu, Jadwal Siklik, dan Rute** (`pm-03-04`) — _4 Variasi Inti_ **[INTI]**
    1. Konversi Zona Waktu Nasional (WIB, WITA, WIT) dan Internasional (UTC/GMT) untuk Jadwal Penerbangan & Rapat Daring — `[Inti]`
    2. Perhitungan Durasi Perjalanan Multi-Transit dengan Perubahan Zona Waktu dan Jeda Keberangkatan — `[Inti]`
    3. Penentuan Pertemuan Jadwal Siklik (Shift Kerja, Lampu Lalu Lintas, Keberangkatan Armada) Menggunakan KPK dan Modulo Hari/Jam — `[Inti]`
    4. Optimasi Rute Kunjungan Multi-Titik dengan Kendala Jam Operasional dan Batas Waktu Tempuh — `[Pengayaan]`

#### Bab 4: Analisis Data dan Probabilitas Terapan

- **Sub-bab 4.1: Interpretasi Grafik, Tabel, dan Statistik Kontekstual** (`pm-04-01`) — _5 Variasi Inti_ **[INTI]**
    1. Analisis Statistik Deskriptif (Mean, Median, Kuartil) dari Data Survei, Skor Ujian, atau Laporan Keuangan Perusahaan — `[Inti]`
    2. Membaca Grafik Kompleks (Diagram Pencar/_Scatter Plot_, _Boxplot_, Histogram, atau Grafik Dua Sumbu) untuk Pengambilan Keputusan — `[Pengayaan]`
    3. Perhitungan Indeks Tertimbang (IPK Mahasiswa, Skor Penilaian Seleksi Karyawan dengan Bobot Kriteria Berbeda) — `[Inti]`
    4. Evaluasi Kebenaran Klaim Berita Berdasarkan Data Tabel Demografi/Ekonomi Simulasi — `[Inti]`
    5. Perubahan Statistik Kelompok Akibat Masuk/Keluarnya Anggota Baru dalam Skenario Nyata — `[Inti]`
- **Sub-bab 4.2: Peluang Kejadian dan Pengambilan Keputusan Berbasis Data** (`pm-04-02`) — _4 Variasi Inti_ **[INTI]**
    1. Peluang pada Mekanisme Permainan (Roda Putar Undian, Pelemparan Dadu Kustom, Pengambilan Kupon Berhadiah) — `[Inti]`
    2. Peluang Bersyarat Sederhana dari Tabel Kontingensi Dua Arah (Data Survei Konsumen, Kelulusan, atau Kualitas Produksi) — `[Inti]`
    3. Peluang Pertandingan Olahraga Sistem Gugur atau _Best-of-Three Series_ — `[Pengayaan]`
    4. Perbandingan Peluang Keberhasilan Antar-Strategi atau Pemilihan Opsi dengan Risiko Terkecil — `[Inti]`
- **Sub-bab 4.3: Nilai Harapan (Ekspektasi) dan Kombinatorika Terapan** (`pm-04-03`) — _4 Variasi Inti_ **[PENGAYAAN]**
    1. Nilai Harapan (_Expected Value_: $E(X) = \sum x_i P(x_i)$) Keuntungan/Kerugian Finansial dalam Asuransi, Investasi, atau Permainan Berbayar — `[Pengayaan]`
    2. Penentuan Keputusan Rasional Berdasarkan Nilai Harapan Tertinggi di Antara Beberapa Pilihan Strategi di Bawah Ketidakpastian — `[Pengayaan]`
    3. Kombinatorika Terapan pada Keamanan Sandi/PIN, Penomoran Pelat Kendaraan, dan Konfigurasi Kursi Penumpang Pesawat/Kereta — `[Inti]`
    4. Penjadwalan Pertandingan _Round-Robin_ (Kombinasi $\binom{n}{2}$) dan Kombinasi Paket Menu/Rute Perjalanan — `[Inti]`

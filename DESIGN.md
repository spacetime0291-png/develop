# DESIGN.md — Standar UI Anti-Slop (SkolAce & Preview 360px)

Aturan desain minimum untuk seluruh halaman materi dan indeks pratinjau (`skolace.my.id/preview` serta `preview/*.html`). Wajib dibaca oleh `agy` sebelum mengubah layout, CSS, atau komponen UI.

## 1. Larangan Keras (Anti-Slop Copy & Layout)

1. **Nol kebocoran istilah internal di layar pengguna:** dilarang menampilkan pill/label `Layout 3 Zona Utama`, `noindex, nofollow`, `File JSON siap: X / Y sampel`, `PREVIEW V3`, `Zona 1/2/3`, `Pola T1..T4`, `prasyarat:`, `(Merge <kode>)`, `(gabungan <kode>)`, atau nama model/skrip internal.
2. **Tag teknis tetap di HTML `<head>`, bukan di copy UI:** wajib pertahankan `<meta name="robots" content="noindex, nofollow" />`, routing, dan fungsi interaktif saat merapikan halaman pratinjau.
3. **Tanpa paragraf intro meta:** judul halaman indeks cukup 1 baris (`Materi UTBK` / `Draft Materi`), opsional 1 kalimat pendek (maks. 12 kata) bila perlu konteks. Hapus paragraf penjelasan cara kerja halaman pratinjau.
4. **Dilarang header sesak & elipsis:** maksimal 1 judul singkat di kiri + 1 kontrol (`Terang/Gelap` atau `A- | A | A+`) di kanan. Tanpa label panjang yang terpotong `...` di layar `360px`.
5. **Dilarang badge soup:** maksimal **2 elemen metadata** per kartu modul (1 label subtes/kode + 1 status atau jumlah variasi). Jangan gabungkan `PU-02-01` + `PU` + `Penalaran Deduktif` + `Siap` sekaligus dengan baris ikon ganda di bawahnya.
6. **Tanpa elemen dekoratif mengambang:** hindari panah `→` yang menggantung terpisah di kolom kanan kartu, gradien/glow mencolok, dan emoji sebagai pengganti ikon fungsional.

## 2. Token Warna & Tipografi (Dark-Mode Native)

- **Latar bertingkat:** `--bg: #0B1120` (halaman) · `--surface: #111827` (kartu) · `--surface-2: #0F172A` (wadah kelompok) · `--surface-3: #162033` (kepala/chip).
- **Border:** `--border: #1E293B` · `--border-strong: #334155` (garis tipis `1px`, hindari *nested card* lebih dari 2 lapis).
- **Teks (tanpa `#000000` murni):** `--text-strong: #F8FAFC` · `--text: #E2E8F0` · `--text-muted: #94A3B8`.
- **Aksen semantik (maks. 3 fungsi):**
  - Biru `#38BDF8` (`--accent-soft: #7DD3FC`): konsep inti, link, tab aktif.
  - Hijau `#22C55E` (`--ok-text: #4ADE80`): contoh benar, jawaban benar, status selesai.
  - Kuning/Amber `#FCD34D`: jebakan/peringatan (Merah `#FCA5A5` hanya untuk contoh salah).
- **Tipografi & ritme baca:**
  - Teks utama: `Plus Jakarta Sans`, `Inter`, atau `system-ui` (`15–16px` mobile, `17px` desktop, `line-height: 1.58–1.7`).
  - Angka/kode/rumus: `JetBrains Mono`, `tabular-nums`.
  - Lebar area baca: `max-w: 460px` pada preview mobile (`360px` efektif `~312px`), `max-w: 680–720px` pada reader desktop.
  - Kontrol ukuran teks header memakai `A- | A | A+` tanpa `%`.

## 3. Struktur Kartu Indeks Modul (Contoh Acuan `PU-02-01` dst.)

Susunan wajib kartu pada halaman indeks (seluruh kartu bisa diklik utuh tanpa panah mengambang):

1. **Baris atas (1 baris, `justify-between`, `gap-2`):** kiri cukup kode ringkas `PU-02-01` (monospace muted, bukan pill tebal) · kanan status tipis bila perlu (teks kecil `Siap` atau titik hijau, tanpa pill berlapis).
2. **Judul utama:** 1–2 baris tegas (`16–17px`, `font-semibold`, `#F8FAFC`), mis. `Logika Proposisi & Struktur Kalimat Syarat`.
3. **Deskripsi singkat:** maks. **1–2 baris** (potong `line-clamp-2`, tanpa menyebut jumlah opsi/meta internal), mis. `Kalimat syarat (dan, atau, jika–maka, kecuali, biimplikasi).`
4. **Baris bawah opsional:** teks polos kecil `7 variasi · 3 soal sulit` (muted, tanpa ikon bertumpuk).

## 4. Checklist Sebelum Mengirim Perubahan UI

- [ ] Tidak ada teks internal/SEO (`noindex`, `JSON`, `PREVIEW V3`, `Zona`, `Pola T1..T4`) terlihat di layar.
- [ ] Header rapi 1 baris di lebar `360px` (tidak ada teks terpotong `...` atau bertabrakan).
- [ ] Setiap kartu hanya memuat ≤ 2 penanda meta dan 1 aksi klik utuh.
- [ ] Kontras teks terbaca nyaman di mode gelap & terang; nol overflow horizontal di `360px`.
- [ ] `<meta name="robots" content="noindex, nofollow" />`, routing, KaTeX, SVG `viewBox`, dan handler interaktif tidak ada yang terhapus.
- [ ] Target revisi `agy` selalu dibatasi ke **1 komponen/bagian** per perintah (hindari merombak 1 halaman utuh sekaligus).

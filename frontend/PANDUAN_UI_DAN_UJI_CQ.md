# Panduan UI dan Uji 20 Competency Questions (CQ), PajakKu

Versi 2.1 · diperbarui 22 Desember 2026 (menggantikan panduan 6 tahap versi 13 Desember).

## 1. Menjalankan

Terminal 1 (backend, dari root repo):

```bash
python3 -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

Terminal 2 (frontend, dari `frontend/`):

```bash
npm install   # sekali saja
npm run dev   # http://localhost:5173
```

Indikator **Terhubung** di header berarti hasil dihitung oleh mesin aturan (HermiT). Bila **Mode Sederhana**, hanya hitungan lokal yang berjalan dan pemeriksaan CQ otomatis tidak tersedia.

## 2. Alur pengguna (5 langkah)

1. **Profil dan Risiko.** Pilih situasi (Karyawan, Profesional mandiri, Pemilik usaha kecil, Perusahaan, Perusahaan dengan rencana investasi). Isi domisili dan nominal utama, lalu tambahkan **topik** yang berlaku (properti, kendaraan, spa, sewa, deposito, konstruksi/tanah, dividen/bunga, PPN, investasi). Jawab **Cek kepatuhan**. Hasil baru tampil setelah domisili dan nominal utama terisi; status risiko menunjukkan **Belum dinilai** sampai Cek kepatuhan dijawab.
2. **Skema Hemat.** Perbandingan PPh Final 0,5%, Skema Normal, dan Norma (NPPN).
3. **Kewajiban dan Jadwal.** Kewajiban dari ontologi dan tenggat resmi.
4. **Contoh Putusan.** Pencarian 284 putusan Pengadilan Pajak (CBR).
5. **Cara Bayar dan Lapor.** KAP-KJS dan langkah Coretax.

### Syarat lanjut ("gerbang tipis")

Hanya empat hal yang wajib sebelum hasil muncul dan tombol **Lanjut** aktif: **situasi**, **wilayah domisili**, **nominal utama** (gaji atau omzet), dan **status PTKP** (orang pribadi). Topik tambahan dan Cek kepatuhan bersifat opsional. Daftar isian yang kurang tampil di bawah tombol Lanjut dan bisa diklik untuk melompat ke isiannya.

- **Langkah 2 dan 3** terkunci di stepper sampai syarat di atas terpenuhi (hasilnya memang dihitung dari profil).
- **Langkah 4** (contoh putusan) dan pencarian KAP-KJS di **Langkah 5** bisa dipakai tanpa profil.
- Setelah syarat terpenuhi, Langkah 2 sampai 5 saling bebas dan bisa dikunjungi dalam urutan apa pun.
- Topik yang sudah dibuka tetapi isian kuncinya kosong diberi tanda "Belum lengkap" (tidak memblokir).
- Margin laba dan tahun pemakaian PPh Final diberi label **asumsi** dan bisa diubah.

## 3. Penjelasan istilah dan dokumen asli

Ikon **i** di samping istilah, pilihan, dan item hasil membuka kotak penjelasan: **Pengertian**, **Dasar hukum**, dan istilah terkait. Di tiap dasar hukum:

- **Lihat kutipan pasal** menampilkan teks pasal dari basis pengetahuan. Teks itu hasil ekstraksi otomatis dari PDF dan bisa mengandung salah baca (contoh nyata: Pasal 10 UU HKPD tertulis "60% (enam persen)", padahal 6%). Kotak penjelasan selalu memberi peringatan ini.
- **Buka dokumen asli** dan **Unduh PDF** membuka dokumen di situs resmi `peraturan.bpk.go.id`. Aplikasi ini tidak menyimpan salinan PDF-nya (arsip lokal 7,5 GB); tautan diambil dari metadata korpus. Putusan MK belum punya tautan di metadata.
- **Unduh kutipan (.txt)** menyimpan teks kutipan beserta lokasi, tautan resmi, dan catatan salah baca.

Definisi ditulis sebagai parafrasa dari kutipan sumbernya dan **belum divalidasi pakar pajak**. Hal yang tidak ada di korpus dinyatakan terus terang (misalnya kriteria rinci "urutan kendaraan").

### Memelihara glosarium

Isi glosarium ada di `src/lib/glossary.ts`. Setiap sumber memuat lokasi di korpus (`DOKUMEN#BT/pasal`) dan token `expect` yang harus ada di teks pasal.

```bash
npm run check:sources   # periksa semua rujukan terhadap ../knowledge_json (gagal bila ada yang rusak)
npm run gen:sources     # periksa + tulis ulang src/lib/docSources.json dan glossaryQuotes.json
```

Jalankan `gen:sources` setiap kali glosarium atau korpus berubah, lalu commit kedua berkas JSON. Skrip butuh Node 22.18 atau lebih baru.

## 4. Mode audit

Sakelar **Mode audit** di header menampilkan kode teknis yang disembunyikan dari pengguna umum: ID ontologi (`Tarif_…`), kode aturan (`KUP-07-SPT`), lokasi sumber pasal (`UU-1983-7#BT/14`), dan penanda CQ pada topik. Pilihan disimpan di browser.

## 5. Panel Uji 20 CQ (`#/uji-cq`)

Buka lewat tautan "Uji 20 CQ" di header (muncul saat Mode audit menyala), footer, atau layar awal Langkah 1.

- **Periksa** menjalankan satu varian ke backend dan mencentang hasilnya terhadap keputusan pakar, tanpa mengubah isian Anda.
- **Periksa semua** menjalankan seluruh varian berurutan. Varian baru bisa butuh sekitar 10 detik; hasilnya disimpan sehingga pengulangan instan.
- **Buka di aplikasi** memuat profil skenario di Langkah 1 dan menampilkan banner dengan hasil centang. Isian Anda dicadangkan; tombol **Kembalikan profil saya** memulihkannya.

Status terakhir diuji (22 Des 2026, backend `be-fe-integration`): **40 dari 41 varian lulus penuh**.

| CQ | Cara uji |
|---|---|
| CQ-01 sampai CQ-18 | Varian di panel (tiap varian punya centang otomatis) |
| CQ-19 | Bukan lewat form. Jalankan `pytest tests/test_ontology.py -k "disjointness"` dari root repo |
| CQ-20 | Varian di panel (Mode audit menyala otomatis) dan kotak "Telusuri sumber aturan (SPARQL)" |

### Celah yang diketahui

- **CQ-07, varian "K/2 dengan dua pemberi kerja":** gagal lewat API. Ontologi menurunkan `Kewajiban_Rekonsiliasi_MultiPemberiKerja` dari properti `hasJumlahPemberiKerja ≥ 2` (lulus di `tests/test_ontology.py:481`), tetapi `backend/contract_v2.py` belum punya field yang meneruskan jumlah pemberi kerja. Perlu perubahan di backend, bukan di frontend.
- **Tax Allowance dan Padat Karya (CQ-02)** dinilai dari **KBLI + provinsi lokasi + penanaman modal baru** (`backend/engine.py`). Kotak centang manual "bidang usaha Tax Allowance" dan "lokasi memenuhi syarat" sudah dihapus dari form karena menyesatkan.

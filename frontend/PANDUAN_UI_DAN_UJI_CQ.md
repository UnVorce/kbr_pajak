# Panduan Lengkap Penggunaan UI & Pengujian 20 Competency Questions (CQ) — PajakKu

**Versi: 1.0.0 | Update: 13 Desember 2026**

Dokumen ini berisi panduan langkah demi langkah untuk menjalankan aplikasi **PajakKu**, memahami alur penggunaan antarmuka (Tahap 1 s.d. Tahap 6), serta skenario klik/input untuk membuktikan **20 Competency Questions (CQ-01 s.d. CQ-20)** langsung dari antarmuka.

---

## Bagian 1: Cara Menjalankan Aplikasi

Untuk mendapatkan hasil penalaran penuh dari ontologi OWL 2 + HermiT + SPARQL, jalankan **Backend** dan **Frontend** secara bersamaan di **2 terminal terpisah**:

### Terminal 1 — Backend (FastAPI + HermiT)
```bash
cd "kbr_pajak"
uvicorn backend.main:app --reload --port 8000
```
*(Pastikan `http://localhost:8000/health` merespons `{"status": "ok"}`.)*

### Terminal 2 — Frontend (React + Vite)
```bash
cd "kbr_pajak/frontend"
npm run dev
```
Buka alamat yang muncul di terminal (biasanya **`http://localhost:5173`**) di browser.  
Pastikan indikator di pojok kanan atas menunjukkan status **Backend Online**.

---

## Bagian 2: Panduan Penggunaan UI (Tahap 1 – Tahap 6)

Aplikasi terdiri dari **6 Tahap (Stepper)** yang saling terhubung secara otomatis:

1. **Tahap 1 — Asesmen Profil, Perda, & Risiko Pemeriksaan**
   - **Kolom Kiri (Form Input):**
     - Pilih **Bentuk Subjek Pajak** melalui kartu pilihan (**Orang Pribadi** atau **Badan Usaha**).
     - Pilih **Wilayah Domisili / Tempat Tinggal** (DKI Jakarta dan Kab/Kota yang berwenang memungut PBB-P2 dan memiliki Zona NPPN).
     - Isi **Pekerjaan Utama** (untuk OP) atau **Bentuk & Bidang Usaha** (untuk Badan), beserta gaji/omzetnya.
     - *(Opsional)* Untuk OP, aktifkan **Penghasilan Tambahan** jika memiliki lebih dari 1 pekerjaan/usaha (bisa klik `+ Tambah Pekerjaan / Usaha Lain`, masing-masing dengan KBLI dari 1.453 KLU dan omzet sendiri).
     - *(Opsional)* Centang **Memiliki Objek Properti** untuk menghitung PBB-P2 daerah (bisa memilih **Lokasi Wilayah Objek Pajak** berbeda dari domisili, atau mencentang *Saya belum mengetahui nilai NJOP*).
     - *(Opsional)* Buka accordion **Kondisi Perpajakan Tambahan** untuk menguji skenario khusus (Investasi Tax Holiday/Allowance, PPh 23, PPh Final 4(2), PPN, PKB, dan Spa MK).
     - Centang **Indikator Kepatuhan & Risiko Fiskal** jika sedang mengalami keterlambatan/sengketa pajak.
   - **Kolom Kanan (Output Penalaran):**
     - Menampilkan **Status Kepatuhan & Risiko Fiskal** (`Tertib & Patuh`, `Risiko Ringan`, `Risiko Sedang`, `Risiko Tinggi`), **Denda Administratif Tetap KUP**, **Ringkasan Penetapan Tarif/Fasilitas/Kewajiban/Sanksi** dari HermiT, **Pola Risiko Terdeteksi**, **Rincian Analisis Kepatuhan**, dan **Rencana Mitigasi Risiko Terpandu**.

2. **Tahap 2 — Strategi Skema Pajak**
   - Membandingkan hingga 3 skema legal (**PPh Final 0,5%**, **Skema Normal**, dan **Norma NPPN** untuk OP) dan menandai skema paling hemat dengan badge **`REKOMENDASI PALING HEMAT`**.

3. **Tahap 3 — Kewajiban & Kalender Kepatuhan**
   - Menampilkan status yuridis (**WAJIB PKP / Non-PKP**, **Pembukuan / Pencatatan**, **Wajib Potput**, **Formulir SPT 1770 / 1770 S / 1771**) serta **Kalender Tenggat Waktu Resmi** (tanggal 15 bulanan, tanggal 20 bulanan, dan 31 Maret / 30 April).

4. **Tahap 4 — Yurisprudensi CBR (Case-Based Reasoning)**
   - Pilih **Fokus Isu Sengketa Pajak**, lalu sistem mencocokkan profil dan risiko Anda terhadap putusan riil Pengadilan Pajak menggunakan `Similarity = 0.3×Tipe + 0.3×Isu + 0.4×Jaccard(Risiko)`.

5. **Tahap 5 — Playbook Coretax**
   - Menampilkan **Kode Akun Pajak (KAP)**, **Kode Jenis Setor (KJS)**, estimasi kurang bayar tahunan/angsuran bulanan, serta 5 langkah operasional pembayaran & pelaporan di Coretax.

6. **Tahap 6 — Rantai Dasar Hukum (Provenance)**
   - Menampilkan **Jejak Keputusan Sistem (Reasoning Trace)** dari fakta pengguna &rarr; kelas ontologi HermiT &rarr; aturan yang diperiksa, serta tabel dokumen regulasi kanonik + Perda domisili aktif. Klik **`Lihat Pasal`** untuk melihat kutipan verbatim resmi.

---

## Bagian 3: Skenario Uji 20 Competency Questions (CQ-01 s.d. CQ-20)

> **Tips:** Sebelum memulai skenario baru, Anda dapat menekan tombol **Reset** atau me-refresh halaman agar kondisi bersih.

### **CQ-01: Tax Holiday Industri Pionir (PT vs CV)**
- **Langkah di Tahap 1:**
  1. Pilih **Bentuk Subjek Pajak:** `Badan Usaha`.
  2. Pilih **Bentuk Badan Usaha:** `PT (Perseroan Terbatas Tertutup)`.
  3. Buka **Opsi Lanjutan** &rarr; isi **Nilai Rencana Investasi Baru:** `500000000000` (Rp500 M) atau `1500000000000` (Rp1,5 T).
  4. Centang: `Industri Pionir`, `Penanaman Modal Baru`, `Memiliki Surat Keterangan Fiskal (SKF)`, dan `Belum Pernah Putus Tax Holiday`.
- **Bukti Terjawab:** Di panel **Ringkasan Penetapan Tarif, Fasilitas, & Kewajiban Pajak**, muncul `Fasilitas_TaxHoliday_100Pct_5Thn` (Rp500M) atau `7Thn` (Rp1,5T) + masa transisi `50% 2Thn`. Jika Bentuk Badan diubah ke **`CV`**, fasilitas Tax Holiday otomatis hilang/ditolak.

### **CQ-02: Tax Allowance 30% & Industri Padat Karya 60%**
- **Langkah di Tahap 1:**
  1. Pilih `Badan Usaha` &rarr; `PT`.
  2. Buka **Opsi Lanjutan** &rarr; centang `Bidang Usaha Tax Allowance (PP 78/2019)` + `Lokasi Provinsi Memenuhi Syarat Tax Allowance` (atau centang `Industri Padat Karya (PMK 81/2024)`).
- **Bukti Terjawab:** Panel **Fasilitas Perpajakan** menampilkan `Fasilitas_TaxAllowance_PP78_30Pct` / `Fasilitas_PadatKarya_PMK81_60Pct`.

### **CQ-03: PT Tbk (19%) vs PT Non-Tbk (22%)**
- **Langkah di Tahap 1:**
  1. Pilih `Badan Usaha` &rarr; Omzet Bruto Setahun `60000000000` (Rp60 M).
  2. Uji A: Pilih **Bentuk Badan Usaha:** `PT Terbuka (Tbk) - Saham Publik ≥ 40%`.
  3. Uji B: Ubah ke `PT (Perseroan Terbatas Tertutup)`.
- **Bukti Terjawab:** Panel **Ketentuan Tarif Pajak** menampilkan **19%** pada Uji A dan **22%** pada Uji B.

### **CQ-04: Badan Eks-UMKM Tepat Rp4,8M vs > Rp4,8M + Pasal 31E**
- **Langkah di Tahap 1:**
  1. Pilih `Badan Usaha` &rarr; `CV` &rarr; Tahun Pemakaian: `Tahun ke-1 (Aktif)`.
  2. Uji A: Isi Omzet `4800000000` (Rp4,8 M) &rarr; Tahap 2 & 3 menunjukkan **Non-PKP** & layak **PPh Final 0,5%**.
  3. Uji B: Ubah Omzet menjadi `10000000000` (Rp10 M), Margin `10%` &rarr; Tahap 1–3 memicu **`WAJIB PKP`**, transisi ke **Skema Normal**, dan **Diskon Pasal 31E** (PPh Badan = **Rp167.200.000**).

### **CQ-05: Bentuk Usaha Tetap (BUT) & Branch Profit Tax 20%**
- **Langkah di Tahap 1:**
  1. Pilih `Badan Usaha` &rarr; **Bentuk Badan Usaha:** **`BUT (Bentuk Usaha Tetap)`**.
  2. Isi Omzet `3000000000` (Rp3 M) &rarr; tidak mendapat fasilitas UMKM/31E.
- **Bukti Terjawab:** Panel **Ketentuan Tarif Pajak** menampilkan `Tarif_PPhBadan_22Pct` dan `Tarif_PPh26_4_BUT_BranchProfit_20Pct` (**20%**).

### **CQ-06: OP UMKM Rp400 Juta (Bebas) vs Rp1,2 Miliar**
- **Langkah di Tahap 1:**
  1. Pilih `Orang Pribadi` &rarr; Pekerjaan Utama: `Usaha Kuliner / Warung / Kafe` &rarr; Penghasilan Tambahan: `Tidak`.
  2. Uji A: Isi Omzet `400000000` (Rp400 jt) &rarr; pindah ke **Tahap 2**, **PPh Final 0,5% = Rp 0**.
  3. Uji B: Ubah Omzet menjadi `1200000000` (Rp1,2 M) &rarr; di **Tahap 2**, **PPh Final 0,5% = Rp 3.500.000**.

### **CQ-07: Kategori TER PPh 21 (A/B/C) & Multi-Pemberi Kerja**
- **Langkah di Tahap 1:**
  1. Pilih `Orang Pribadi` &rarr; Pekerjaan Utama: `Pegawai Tetap Swasta / BUMN`, Gaji Bulanan `10000000` (Rp10 jt).
  2. Ubah Status PTKP: `TK/0` (**TER A — 2% / Rp200.000**), `K/2` (**TER B**), `K/3` (**TER C**).
  3. Aktifkan Penghasilan Tambahan = `Ya` &rarr; pilih `Pegawai Tetap Swasta / BUMN` &rarr; backend memicu `Kewajiban_Rekonsiliasi_MultiPemberiKerja`.

### **CQ-08: OP Multi-Peran (Pegawai + Dokter + E-Commerce)**
- **Langkah di Tahap 1:**
  1. Pilih `Orang Pribadi` &rarr; Pekerjaan Utama: `Pegawai Tetap Swasta / BUMN` (Gaji `8000000`, PTKP `K/2`).
  2. Penghasilan Tambahan = `Ya`:
     - Tambahan #1: `Tenaga Ahli - Dokter`, Omzet `200000000`.
     - Klik `+ Tambah Pekerjaan / Usaha Lain` &rarr; Tambahan #2: `Pedagang Niaga Elektronik (E-Commerce)`, Omzet `150000000`.
- **Bukti Terjawab:** Kartu **TERDETEKSI PENGHASILAN GANDA** muncul, Dokter dikenai **NPPN 50%** (dilarang PP 55), Pegawai masuk **TER B**.

### **CQ-09: NPPN KBLI + Zona Wilayah + Telat NPPN & Tanpa Pembukuan**
- **Langkah di Tahap 1:**
  1. Pilih `Orang Pribadi` &rarr; Pekerjaan Utama: `Tenaga Ahli - Pengacara / Advokat`, Omzet `1000000000` (Rp1 M).
  2. Ganti **Wilayah Domisili:** `Kota Surabaya` (NPPN **51%**, Neto **Rp510 jt**) vs `Kabupaten Bogor` (NPPN **50%**, Neto **Rp500 jt**).
  3. Centang `PPH-14-NPPN` dan `PPH-14-BUKU` di checklist &rarr; memicu **Risiko Tinggi** dan sanksi Norma Pemeriksaan Ps. 14(5).

### **CQ-10: Orang Pribadi Subjek Pajak Luar Negeri (SPLN)**
- **Langkah di Tahap 1:**
  1. Pilih `Orang Pribadi`.
  2. Centang **`Subjek Pajak Luar Negeri (SPLN ≤ 183 hari)`**.
- **Bukti Terjawab:** Panel **Ketentuan Tarif Pajak** menampilkan `Tarif_PPh26_OP_LuarNegeri_20Pct` (**20%**).

### **CQ-11: PPh 23 Tanpa NPWP (+100%) vs Pengecualian Bank**
- **Langkah di Tahap 1:**
  1. Buka **Opsi Lanjutan** &rarr; centang `Penerima Penghasilan Modal` + centang `PPH-23-NONNPWP` di checklist &rarr; muncul sanksi kenaikan **100%**.
  2. Centang `Entitas adalah Bank (Pengecualian PPh 23)` &rarr; muncul `Fasilitas_Pengecualian_PPh23_Bank`.

### **CQ-12: PPh Final Pasal 4(2) Sewa & Deposito + Pengecualian**
- **Langkah di Tahap 1:**
  1. Buka **Opsi Lanjutan** &rarr; isi `Sewa Tanah/Bangunan Setahun` (`120000000`), `Bunga Deposito` (`50000000`), `Pokok Deposito` (`1000000000`).
  2. Uji pengecualian: centang `Jasa Pelayanan Penginapan/Akomodasi` atau `Total Penghasilan OP di Bawah PTKP`.
- **Bukti Terjawab:** Panel backend memisahkan tarif final **10%** (sewa) dan **20%** (deposito), atau memicu fasilitas pengecualian saat dicentang.

### **CQ-13: PPh Final Jasa Konstruksi & Pengalihan Tanah/Bangunan**
- **Langkah di Tahap 1:**
  1. Buka **Opsi Lanjutan** &rarr; isi `Nilai Bruto Jasa Konstruksi` (`1000000000`) dan/atau `Nilai Pengalihan Tanah/Bangunan` (`500000000`).
- **Bukti Terjawab:** Panel backend menampilkan tarif final Jasa Konstruksi **2,65%** + kewajiban pencatatan terpisah, serta Pengalihan **2,5%** + kewajiban validasi SSP.

### **CQ-14: PPN 12% BKP Mewah vs 11% Non-Mewah vs BKP Strategis**
- **Langkah di Tahap 1:**
  1. Pilih `Badan Usaha` dengan Omzet > Rp4,8 M (agar menjadi PKP).
  2. Buka **Opsi Lanjutan** &rarr; isi `DPP PPN` (`2000000000`), lalu ganti dropdown **Jenis Penyerahan BKP/JKP**:
     - `Barang/Jasa Non-Mewah` &rarr; **PPN Efektif 11%** (Rp220 jt).
     - `BKP Tergolong Mewah` &rarr; **PPN 12%**.
     - `BKP Strategis` &rarr; **PPN Dibebaskan**.

### **CQ-15: Perbandingan PBB-P2 Daerah (DKI vs Surabaya vs Daerah Lain)**
- **Langkah di Tahap 1:**
  1. Centang `Memiliki Objek Properti / Tanah Bangunan` &rarr; atur NJOP `1500000000` (Rp1,5 M).
  2. Ganti **Wilayah Domisili:** `Provinsi DKI Jakarta` (**0,5%**), `Kota Surabaya` (**0,15%** = Rp2.227.500), atau `Kabupaten Bogor` / `Kabupaten Kulon Progo`.

### **CQ-16: PKB Progresif & Opsen PKB 66%**
- **Langkah di Tahap 1:**
  1. Pilih **Wilayah Domisili:** `Provinsi DKI Jakarta` vs `Kota Bandung` / `Kota Surabaya`.
  2. Buka **Opsi Lanjutan** &rarr; ubah **Jumlah Kepemilikan Kendaraan** menjadi `Kendaraan ke-2`.
- **Bukti Terjawab:** DKI Jakarta menampilkan **PKB 3%** tanpa Opsen; daerah luar DKI menampilkan kewajiban **Opsen PKB 66%**.

### **CQ-17: PBJT Spa Kesehatan Tradisional (Putusan MK) vs Hiburan Umum**
- **Langkah di Tahap 1:**
  1. Pilih **Wilayah Domisili:** `Provinsi DKI Jakarta` atau `Kota Surabaya`.
  2. Buka **Opsi Lanjutan** &rarr; ubah **Klasifikasi Usaha Spa**:
     - `Spa Pelayanan Kesehatan Tradisional` &rarr; muncul fasilitas pengecualian Putusan MK (`MK-2024-19-PUU-XXII`).
     - `Spa Hiburan Umum` &rarr; dikenai **PBJT 40%** (DKI) / **50%** (Surabaya).

### **CQ-18: Denda SPT & Sanksi KUP (SKPKB, Tidak Setor 75%, Keberatan 30%, Banding 60%)**
- **Langkah di Tahap 1:**
  1. Di checklist **Indikator Kepatuhan & Risiko Fiskal**, centang `KUP-07-SPT`, `KUP-13-BUNGA`, `KUP-13-KENAIKAN`, `KUP-25-KEBERATAN`, dan `KUP-27-BANDING`.
- **Bukti Terjawab:** Status menjadi **RISIKO TINGGI**, Denda Tetap KUP tampil (**Rp100rb** OP / **Rp1jt** Badan) + keterangan sanksi persentase **30% / 60% / 75%**.

### **CQ-19: Uji Disjointness OWL & PropertyChain *(Uji Teknis Backend)***
- **Catatan:** CQ-19 adalah uji konsistensi TBox OWL 2 (`AllDisjointClasses`, `TransitiveProperty`, `PropertyChain`) yang tidak diinput lewat form UI, melainkan dibuktikan dengan menjalankan test suite backend:
  ```bash
  cd kbr_pajak
  pytest tests/test_ontology.py -k "disjointness"
  ```

### **CQ-20: Audit Provenance & Reasoning Trace**
- **Langkah di Tahap 6:**
  1. Klik tab/langkah **6. Dasar Hukum**.
  2. Periksa kartu **Jejak Keputusan Sistem (Reasoning Trace)** untuk melihat alur dari fakta pengguna &rarr; kelas ontologi HermiT &rarr; aturan yang diperiksa.
  3. Klik **`Lihat Pasal`** pada tabel regulasi nasional atau **Perda Domisili Aktif** &rarr; modal menampilkan `source_locator` dan kutipan verbatim resmi.

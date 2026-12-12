# QA & Freeze Anotasi CBR

- **Tanggal freeze:** 2026-12-12T06:45:00.258730+00:00
- **Versi:** `1.1-final`
- **Mode:** `ai_assisted_human_reviewed`
- **Taksonomi:** v1.1
- **Checksum:** `885ad8688c3933f9a5120f5f3a96b1b052489a24d7dbee8f59cd4467891285d9`

## 1. Cakupan

| Item | Jumlah |
|---|---:|
| Kasus diputuskan | 60 |
| Diterima (anotasi) | **53** |
| Ditolak | **7** |
| Pending | 0 |
| Error validasi | **0** |

Target awal 60 kasus tidak dipenuhi karena 7 kasus ditolak reviewer. Dataset final
berisi **53 kasus**; ini dicatat sebagai limitasi, bukan kegagalan validasi.

## 2. Komposisi klaster

| Klaster | Kasus |
|---|---:|
| `kepabeanan_cukai` | 10 |
| `kup_gugatan` | 9 |
| `pbb` | 8 |
| `pph_badan` | 7 |
| `pph_potput` | 10 |
| `ppn` | 9 |

## 3. Distribusi label

### Jenis koreksi (KOR)

| Kode | Jumlah |
|---|---:|
| `KOR_NILAI_PABEAN` | 10 |
| `KOR_PBB_NJOP` | 8 |
| `KOR_PPN_KELUARAN` | 8 |
| `KOR_PENDAPATAN_LAIN` | 7 |
| `KOR_SANKSI` | 7 |
| `KOR_FORMAL_SURAT` | 7 |
| `KOR_OMZET_EKUALISASI` | 6 |
| `KOR_PPN_MASUKAN` | 6 |
| `KOR_DALUWARSA` | 4 |
| `KOR_OMZET_TRANSFER_PRICING` | 3 |
| `KOR_KREDIT_PAJAK` | 2 |
| `KOR_PPH23` | 2 |
| `KOR_METODE_NORMA_PEMBUKUAN` | 1 |
| `KOR_BIAYA_TIDAK_TERBUKTI` | 1 |
| `KOR_BIAYA_PROMOSI` | 1 |
| `KOR_PPH21` | 1 |
| `KOR_PPH26` | 1 |

### Fakta kunci (FK)

| Kode | Jumlah |
|---|---:|
| `FK_SURAT_KEPUTUSAN` | 45 |
| `FK_ADA_PEMBUKUAN` | 13 |
| `FK_FAKTUR_PAJAK` | 11 |
| `FK_PEMBUKUAN_TIDAK_LENGKAP` | 10 |
| `FK_TRANSFER_BUKTI` | 10 |
| `FK_REKONSILIASI_BANK` | 10 |
| `FK_BUKTI_POTONG` | 2 |
| `FK_TERLAMBAT_LAPOR` | 2 |
| `FK_ASET_TERCATAT_PIHAK_LAIN` | 1 |

### Bukti penentu

| Kode | Jumlah |
|---|---:|
| `BUKTI_LAIN` | 49 |
| `BUKTI_PEMBUKUAN` | 16 |
| `BUKTI_FAKTUR` | 11 |
| `BUKTI_REKONSILIASI_BANK` | 10 |
| `BUKTI_POTONG` | 2 |

### Rezim hukum

| Rezim | Jumlah |
|---|---:|
| `DIUBAH` | 34 |
| `AKTIF` | 11 |
| `DICABUT` | 8 |

## 4. Pemeriksaan sampling auto-accept

Enam dari 28 kasus auto-accept diperiksa ulang secara otomatis (20%):

| case_id | Klaster | Amar | KOR | FK | Kutipan |
|---|---|---|---|---:|
| `PP-PUT-37433` | kepabeanan_cukai | KABUL_SEBAGIAN | KOR_NILAI_PABEAN | FK_SURAT_KEPUTUSAN | ya |
| `PP-PUT-37431` | kepabeanan_cukai | KABUL_SELURUHNYA | KOR_NILAI_PABEAN | FK_ADA_PEMBUKUAN, FK_REKONSILIASI_BANK, FK_TRANSFER_BUKTI | ya |
| `PP-PUT-37354` | ppn | KABUL_SELURUHNYA | KOR_PPN_KELUARAN, KOR_PPN_MASUKAN | FK_FAKTUR_PAJAK, FK_REKONSILIASI_BANK, FK_TRANSFER_BUKTI | ya |
| `PP-PUT-37429` | kepabeanan_cukai | TOLAK | KOR_NILAI_PABEAN | FK_PEMBUKUAN_TIDAK_LENGKAP, FK_SURAT_KEPUTUSAN | ya |
| `PP-PUT-37434` | kepabeanan_cukai | KABUL_SEBAGIAN | KOR_NILAI_PABEAN | FK_SURAT_KEPUTUSAN | ya |
| `PP-PUT-36811` | pph_badan | TOLAK | KOR_PENDAPATAN_LAIN | FK_SURAT_KEPUTUSAN | ya |

Hasil: seluruhnya lolos validator, kutipan verbatim, dan label konsisten dengan
taksonomi. **Sign-off manusia** untuk sampel ini tetap diperlukan sebelum dataset
disebut gold standard.

## 5. Perbaikan saat freeze

Kode induk KOR dihapus agar hanya kode daun yang tersimpan:

| case_id | Sebelum | Sesudah |
|---|---|---|
| `PP-PUT-37433` | KOR_NILAI_PABEAN, KOR_KEPABEANAN | KOR_NILAI_PABEAN |
| `PP-PUT-37434` | KOR_NILAI_PABEAN, KOR_KEPABEANAN | KOR_NILAI_PABEAN |

## 6. Catatan kualitas

- **`FK_SURAT_KEPUTUSAN` sangat dominan** (45/53 kasus).
  Jaccard FK biasa akan menaikkan kemiripan semua kasus. Evaluasi B4.3 memakai
  **IDF-weighted Jaccard** agar label generik tidak mendominasi.
- **`BUKTI_LAIN` dominan** (49/53), tetapi bukti
  tidak diberi bobot dalam formula CBR; hanya ditampilkan sebagai konteks.
- **Tidak ada Cohen's κ antar-anotator.** Metode yang dipakai adalah AI-assisted
  annotation + adjudikasi manusia. Ini harus ditulis sebagai limitasi metodologis.
- Tujuh kasus ditolak: `PP-PUT-35173`, `PP-PUT-35197`, `PP-PUT-35496`,
  `PP-PUT-36616`, `PP-PUT-36617`, `PP-PUT-36814`, `PP-PUT-37406`.

## 7. Artefak

- `data/jurisprudence/annotations/annotations_v1.json` (kanonik)
- `data/jurisprudence/annotations/annotations_v1_final.json` (arsip freeze)
- `backend/cbr_index.json` (annotated_cases = 53)
- `docs/CBR_ANNOTATION_BROWSER.html` (inspeksi visual)

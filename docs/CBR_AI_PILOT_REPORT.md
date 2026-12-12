# Laporan Pilot Anotasi CBR Berbantuan AI (batch 01–06)

Tanggal: 2026-12-04 · Provider: **Gemini 4 Hydrogen (XHigh)** vs **DeepSeek V4.1 Flash (#max)**

## 1. Validasi

| Provider | Rekaman | Error | Missing | Extra | Status |
|---|---:|---:|---:|---:|---|
| Gemini | 60/60 | 0 | 0 | 0 | PASS |
| Deepseek | 60/60 | 0 | 0 | 0 | PASS |

## 2. Perbandingan

| Metrik | Hasil |
|---|---|
| Kasus dibandingkan | **60** |
| KOR utama sama | **100.0%** |
| Rata-rata Jaccard KOR (daun) | **0.889** |
| Rata-rata Jaccard fakta kunci | **0.942** |
| Auto-accept | **28** |
| Perlu review | **32** |
| Cohen's κ | `null` (tidak ada variasi KOR utama) |

Kebijakan review: **`label`** (perbedaan kutipan saja tidak memicu review).

## 3. Sebaran review

| Klaster | Jumlah review |
|---|---:|
| `kepabeanan_cukai` | 2 |
| `kup_gugatan` | 9 |
| `pbb` | 4 |
| `pph_badan` | 6 |
| `pph_potput` | 5 |
| `ppn` | 6 |

| Alasan | Jumlah |
|---|---:|
| confidence rendah | 17 |
| jenis koreksi beda | 13 |
| fakta kunci beda | 7 |

## 4. Daftar 32 kasus review

| case_id | Klaster | JK | JF | Alasan |
|---|---|---:|---:|---|
| `PP-PUT-10487` | pph_potput | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-13147` | pph_potput | 1.0 | 0.3333 | fakta kunci beda |
| `PP-PUT-20158` | pph_potput | 1.0 | 0.5 | fakta kunci beda |
| `PP-PUT-26018` | pph_potput | 0.6667 | 0.3333 | jenis koreksi beda | fakta kunci beda |
| `PP-PUT-26019` | pph_potput | 1.0 | 0.3333 | fakta kunci beda |
| `PP-PUT-28784` | kup_gugatan | 0.5 | 1.0 | jenis koreksi beda |
| `PP-PUT-28785` | kup_gugatan | 0.5 | 1.0 | jenis koreksi beda |
| `PP-PUT-34479` | pbb | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-35173` | pbb | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-35197` | kup_gugatan | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-35251` | pbb | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-35496` | pbb | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-36518` | pph_badan | 0.5 | 1.0 | jenis koreksi beda |
| `PP-PUT-36616` | pph_badan | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-36617` | pph_badan | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-36783` | pph_badan | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-36792` | pph_badan | 0.5 | 1.0 | jenis koreksi beda |
| `PP-PUT-36814` | pph_badan | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-37254` | kup_gugatan | 0.5 | 1.0 | jenis koreksi beda |
| `PP-PUT-37255` | kup_gugatan | 0.5 | 1.0 | jenis koreksi beda |
| `PP-PUT-37256` | kup_gugatan | 0.5 | 0.6667 | jenis koreksi beda | fakta kunci beda |
| `PP-PUT-37257` | kup_gugatan | 0.5 | 0.6667 | jenis koreksi beda | fakta kunci beda |
| `PP-PUT-37258` | kup_gugatan | 0.3333 | 1.0 | jenis koreksi beda |
| `PP-PUT-37259` | kup_gugatan | 0.3333 | 1.0 | jenis koreksi beda |
| `PP-PUT-37374` | ppn | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-37375` | ppn | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-37376` | ppn | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-37378` | ppn | 0.5 | 1.0 | jenis koreksi beda | confidence rendah |
| `PP-PUT-37406` | ppn | 1.0 | 1.0 | confidence rendah |
| `PP-PUT-37432` | kepabeanan_cukai | 1.0 | 0.6667 | fakta kunci beda |
| `PP-PUT-37441` | ppn | 0.5 | 1.0 | jenis koreksi beda | confidence rendah |
| `PP-PUT-37510` | kepabeanan_cukai | 1.0 | 1.0 | confidence rendah |

## 5. Catatan data

- 17 kasus ditandai **confidence rendah** karena `pertimbangan_majelis` di korpus hanya berisi
  boilerplate, potongan tabel, atau kalimat penutup (mis. `PP-PUT-10487`, `PP-PUT-37374..37376`,
  `PP-PUT-37378`, `PP-PUT-37441`, `PP-PUT-34479`). Reviewer **wajib membuka naskah putusan asli**
  (`source_url` pada `knowledge_json/jurisprudence/<case_id>.json`) sebelum memutuskan.
- 13 kasus beda **jenis koreksi** umumnya karena Gemini menambah label kedua
  (`KOR_FORMAL_SURAT`, `KOR_SANKSI`, `KOR_PPH23`) yang dianggap relevan; reviewer memilih
  apakah label tambahan dipertahankan.
- 7 kasus beda **fakta kunci**; fokus pada bukti yang benar-benar dipertimbangkan majelis.

## 6. Langkah review

1. Buka `data/jurisprudence/annotations/ai_review_queue.csv`.
2. Isi kolom `keputusan_kor`, `keputusan_fk`, `keputusan_rasio`, `keputusan_argumen`,
   `rezim_hukum`, `reviewer`, `catatan`, lalu `status_review=APPROVED` (atau `REJECT`).
3. Jalankan:
   ```bash
   python3 scripts/merge_ai_review.py --strict
   ```
4. Hasil: `annotations_v1.json` + `backend/cbr_index.json` (hanya AUTO_ACCEPT & APPROVED).

> Sebelum dipakai sebagai gold standard, sampling 20% dari 28 auto-accept juga wajib dicek manusia.

## 7. Status tindak lanjut (2026-12-12)

- **53 anotasi** sudah masuk `annotations_v1.json` (28 auto-accept + 25 keputusan manusia).
- **0 kasus pending**; seluruh 60 kasus sudah diputuskan.
- Sembilan kasus diingest ulang dari PDF asli: `PP-PUT-10487`, `PP-PUT-13147`,
  `PP-PUT-34479`, `PP-PUT-37374`, `PP-PUT-37375`, `PP-PUT-37376`, `PP-PUT-37378`,
  `PP-PUT-37441`, `PP-PUT-37510`.
- Keputusan manusia memakai draf provider pilihan reviewer:
  `PP-PUT-20158` (DeepSeek), `PP-PUT-26018` (Gemini), `PP-PUT-26019` (DeepSeek),
  `PP-PUT-28784` (Gemini), `PP-PUT-28785` (Gemini), `PP-PUT-35251` (DeepSeek),
  `PP-PUT-36518` (Gemini), `PP-PUT-36783` (Gemini), `PP-PUT-36792` (Gemini),
  `PP-PUT-37254` (Gemini), `PP-PUT-37255`–`PP-PUT-37259` (Gemini),
  `PP-PUT-37432` (DeepSeek).
- **7 kasus ditolak** reviewer dan tidak masuk indeks: `PP-PUT-35173`, `PP-PUT-35197`,
  `PP-PUT-35496`, `PP-PUT-36616`, `PP-PUT-36617`, `PP-PUT-36814`, `PP-PUT-37406`.
- Taksonomi ditambah:
  - `KOR_METODE_NORMA_PEMBUKUAN` (induk `KOR_METODE`)
  - `KOR_BIAYA_TIDAK_TERBUKTI`
  - `FK_ASET_TERCATAT_PIHAK_LAIN`
- Dossier review kosong; browser label final: `docs/CBR_ANNOTATION_BROWSER.html`.
- Keputusan `PP-PUT-13147`: `FK_ADA_PEMBUKUAN` **tidak** dipakai karena pembukuan
  milik PT Sintong Abadi, bukan WP orang pribadi.

## 8. Freeze & evaluasi CBR penuh (B4.3)

- Dataset dibekukan sebagai `annotations_v1_final.json` versi **1.1-final**
  (53 kasus, 7 ditolak). Checksum dan rincian QA ada di `docs/CBR_ANNOTATION_QA.md`.
- Evaluasi offline memakai formula penuh:
  `0,20 klaster + 0,30 WuPalmer + 0,25 IDF-Jaccard FK + 0,10 regulasi + 0,15 BM25`,
  dikali penalti `0,85` untuk rezim `DICABUT`/`DIUBAH`.
- Hasil **20 kueri praktisi**: Precision@3 **0,8000** (tahap 1: 0,5833),
  nDCG@3 **0,8917**. Gate Precision@3 ≥ 0,60 **tercapai**.
- Leave-one-out 53 kasus: Precision@3 **0,9811**.
- Backend/UI **tidak diubah** pada tahap ini; hasil lengkap di
  `docs/CBR_FULL_EVALUATION.md`.

# Evaluasi CBR Penuh (B4.3)

- **Tanggal:** 2026-12-12T06:46:20.717602+00:00
- **Data:** `annotations_v1_final.json`, **53 kasus** beranotasi
- **Formula penuh:** `0,20 klaster + 0,30 WuPalmer(KOR) + 0,25 IDF-Jaccard(FK) + 0,10 Jaccard(regulasi) + 0,15 BM25`, dikali penalti `0,85` untuk rezim `DICABUT`/`DIUBAH`
- **Baseline:** CBR tahap 1 `0,70 BM25 + 0,20 klaster + 0,10 Jaccard(regulasi)`
- **Perubahan backend/UI:** tidak dilakukan (sesuai permintaan); evaluasi ini offline.

## 1. Ringkasan

| Metrik | Tahap 1 | Penuh | Selisih |
|---|---:|---:|---:|
| Precision@3 (LOO, 53 kueri) | 0.9182 | 0.9811 | 0.0629 |
| nDCG@3 (LOO) | 0.8152 | 0.9172 | 0.1020 |
| MRR@3 (LOO) | 0.9686 | 1.0000 | 0.0314 |
| Precision@3 (20 kueri) | 0.5833 | 0.8000 | 0.2167 |
| nDCG@3 (20 kueri) | 0.6337 | 0.8917 | 0.2580 |
| MRR@3 (20 kueri) | 0.7500 | 1.0000 | 0.2500 |

**Gate Precision@3 ≥ 0,60 (20 kueri): LOLOS** — nilai penuh 0.8000.

## 2. Metode

### 2.1 Leave-one-out (LOO)

Untuk setiap kasus, `pokok_sengketa` dipakai sebagai kueri; kasus itu sendiri
dikeluarkan dari kandidat. Label kueri (KOR/FK/klaster/regulasi) diambil dari
anotasi kasus tersebut. Relevansi:

- **2** — KOR utama sama dan ada irisan FK;
- **1** — KOR utama sama, atau klaster sama dan ada irisan FK;
- **0** — lainnya.

### 2.2 20 kueri praktisi

Kueri bertema sengketa nyata (PPN, PPh badan, PPh OP, PBB, kepabeanan, KUP)
dengan label terstruktur dan relevance judgment manual. Daftar ada di
`data/jurisprudence/annotations/cbr_eval_queries.json`.

### 2.3 WuPalmer

Kemiripan KOR memakai hirarki `induk` pada `config/cbr_taxonomy.json`.
Untuk dua set KOR, diambil **kemiripan pasangan tertinggi**. Kode berbeda
cabang tanpa induk bersama bernilai 0.

### 2.4 IDF-weighted Jaccard FK

`FK_SURAT_KEPUTUSAN` muncul di 45 dari 53 kasus. Jaccard biasa membuat hampir
semua kasus mirip. Karena itu setiap FK diberi bobot IDF:

`idf(fk) = ln((N+1)/(df(fk)+1)) + 1`

Weighted Jaccard = jumlah IDF irisan / jumlah IDF gabungan.

## 3. Hasil leave-one-out

| Metrik | Tahap 1 | Penuh |
|---|---:|---:|
| Precision@3 | 0.9182 | 0.9811 |
| nDCG@3 | 0.8152 | 0.9172 |
| MRR@3 | 0.9686 | 1.0000 |

## 4. Hasil 20 kueri praktisi

| Metrik | Tahap 1 | Penuh |
|---|---:|---:|
| Precision@3 | 0.5833 | 0.8000 |
| nDCG@3 | 0.6337 | 0.8917 |
| MRR@3 | 0.7500 | 1.0000 |

### Detail per kueri

| Kueri | Relevan | P@3 tahap 1 | P@3 penuh | nDCG tahap 1 | nDCG penuh | Top-3 penuh |
|---|---:|---:|---:|---:|---:|---|
| `Q01` | 3 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | PP-PUT-37374, PP-PUT-37375, PP-PUT-37376 |
| `Q02` | 4 | 0.3333 | 1.0000 | 0.5317 | 1.0000 | PP-PUT-37441, PP-PUT-37378, PP-PUT-37258 |
| `Q03` | 4 | 0.6667 | 0.6667 | 0.8671 | 0.8671 | PP-PUT-37352, PP-PUT-37353, PP-PUT-37374 |
| `Q04` | 4 | 0.0000 | 0.6667 | 0.0000 | 0.8671 | PP-PUT-37256, PP-PUT-37257, PP-PUT-28784 |
| `Q05` | 3 | 0.6667 | 1.0000 | 0.7039 | 1.0000 | PP-PUT-30891, PP-PUT-36792, PP-PUT-36783 |
| `Q06` | 3 | 0.3333 | 0.6667 | 0.2658 | 0.6994 | PP-PUT-29207, PP-PUT-36792, PP-PUT-30891 |
| `Q07` | 2 | 0.3333 | 0.6667 | 0.7602 | 0.9502 | PP-PUT-2518, PP-PUT-36811, PP-PUT-10487 |
| `Q08` | 2 | 0.3333 | 0.6667 | 0.7602 | 1.0000 | PP-PUT-36518, PP-PUT-26018, PP-PUT-31291 |
| `Q09` | 3 | 0.3333 | 0.6667 | 0.6388 | 0.8403 | PP-PUT-36811, PP-PUT-26018, PP-PUT-28750 |
| `Q10` | 4 | 0.6667 | 1.0000 | 0.7985 | 1.0000 | PP-PUT-10487, PP-PUT-20158, PP-PUT-28750 |
| `Q11` | 3 | 0.3333 | 0.6667 | 0.2658 | 0.7975 | PP-PUT-13147, PP-PUT-26018, PP-PUT-26019 |
| `Q12` | 4 | 0.3333 | 1.0000 | 0.2346 | 1.0000 | PP-PUT-20158, PP-PUT-28750, PP-PUT-28751 |
| `Q13` | 4 | 0.0000 | 0.3333 | 0.0000 | 0.5317 | PP-PUT-26018, PP-PUT-36811, PP-PUT-26019 |
| `Q14` | 8 | 1.0000 | 1.0000 | 0.8827 | 1.0000 | PP-PUT-35251, PP-PUT-35245, PP-PUT-34479 |
| `Q15` | 4 | 0.6667 | 1.0000 | 0.5307 | 1.0000 | PP-PUT-34474, PP-PUT-34475, PP-PUT-34476 |
| `Q16` | 5 | 1.0000 | 0.6667 | 0.9652 | 0.8671 | PP-PUT-37426, PP-PUT-37425, PP-PUT-37431 |
| `Q17` | 4 | 0.6667 | 0.3333 | 0.4683 | 0.5317 | PP-PUT-37432, PP-PUT-37426, PP-PUT-37425 |
| `Q18` | 3 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | PP-PUT-37510, PP-PUT-37434, PP-PUT-37433 |
| `Q19` | 7 | 1.0000 | 1.0000 | 1.0000 | 0.8827 | PP-PUT-37258, PP-PUT-37259, PP-PUT-28784 |
| `Q20` | 4 | 1.0000 | 1.0000 | 1.0000 | 1.0000 | PP-PUT-37254, PP-PUT-37255, PP-PUT-28784 |

## 5. Diskusi

1. **Formula penuh lolos gate Precision@3.** Nilai penuh 0.8000.
2. **Label generik** `FK_SURAT_KEPUTUSAN` tetap menjadi tantangan. IDF-weighted
   Jaccard menekan pengaruhnya, tetapi 45/53 kasus tetap memiliki label ini.
3. **Ukuran data kecil** (53 kasus) dan **7 kasus ditolak**; hasil tidak boleh
   digeneralisasi ke seluruh 284 putusan.
4. **Relevance judgment 20 kueri masih draft AI** dan perlu divalidasi praktisi.
   LOO lebih objektif, tetapi relevansinya juga diturunkan dari label emas.
5. **Tidak ada Cohen's κ** antar-anotator; lihat limitasi di `CBR_ANNOTATION_QA.md`.
6. **Backend/UI tidak diubah** pada tahap ini. Bila formula penuh akan diaktifkan,
   komponen skor perlu diekspos di API dan label UI diubah menjadi “CBR penuh”.

## 6. Rekomendasi

- Jika target akademik hanya menunjukkan prototipe CBR, hasil ini cukup sebagai
  evaluasi offline; tulis nilai P@3 apa adanya.
- Jika Precision@3 penuh < 0,60, jangan klaim gate tercapai. Opsi perbaikan:
  turunkan bobot FK generik, tambah kasus, atau perbaiki relevance judgment.
- Sebelum produksi, validasi 20 kueri dengan praktisi dan jalankan uji A/B
  tahap 1 vs penuh pada UI.

## 7. Artefak

- `scripts/eval_cbr_full.py`
- `data/jurisprudence/annotations/cbr_eval_queries.json`
- `data/jurisprudence/annotations/cbr_eval_results.json`
- `docs/CBR_FULL_EVALUATION.md`

# Checklist Anotasi CBR — 3 Anotator (B4.2)

Anotator: **Darrel**, **Fatih**, **Yoeke**. Reviewer: **kolektif bertiga**.
Panduan aturan pengisian: `docs/CBR_ANNOTATION_GUIDE.md` · Taksonomi: `config/cbr_taxonomy.json`.

---

## 1. Pembagian

| Anotator | Klaster unik (20) | Kalibrasi | Total |
|---|---|---|---|
| **Darrel** | `pph_badan` (10) + `pph_potput` (10) | 4 | **24** |
| **Fatih** | `kup_gugatan` (10) + `ppn` (10) | 4 | **24** |
| **Yoeke** | `kepabeanan_cukai` (10) + `pbb` (10) | 4 | **24** |

**6 kasus kalibrasi** (dianotasi ketiganya):

| Klaster | `case_id` |
|---|---|
| `pph_badan` | `PP-PUT-30891` |
| `pph_potput` | `PP-PUT-20158` |
| `kup_gugatan` | `PP-PUT-35197` |
| `ppn` | `PP-PUT-37354` |
| `kepabeanan_cukai` | `PP-PUT-37427` |
| `pbb` | `PP-PUT-34476` |

Berkas:

```text
data/jurisprudence/annotations/
├── worksheet_darrel.xlsx   ← diisi Darrel (24 baris, dropdown)
├── worksheet_fatih.xlsx    ← diisi Fatih
├── worksheet_yoeke.xlsx    ← diisi Yoeke
├── worksheet_{A,B,C}.csv   ← versi CSV (untuk validator/impor)
└── assignment_summary.json
```

---

## 2. Cara mengisi XLSX

1. Buka `worksheet_<nama>.xlsx` (LibreOffice Calc / Excel).
2. Sheet **Anotasi**: kolom **A–J abu-abu & terkunci** (konteks, jangan diubah).
3. Isi kolom **K–Y**:
   - `jenis_koreksi_1` (wajib), `_2`, `_3` — **dropdown** kode daun KOR.
   - `fakta_kunci_1` (wajib), `_2`, `_3` — dropdown FK.
   - `bukti_penentu_1`, `_2` — dropdown (opsional).
   - `rasio_decidendi` — salin **persis** 1–2 kalimat dari `pertimbangan_majelis`.
   - `argumen_menang` — wajib bila amar `KABUL_*`, salin persis.
   - `rezim_hukum` — dropdown.
   - `catatan` — bila ragu/OCR rusak.
   - `status` — `BELUM` → `SELESAI` (atau `PERLU_VERIFIKASI`).
   - `reviewer` — diisi peninjau, bukan anotator.
4. Sheet **Taksonomi** memuat semua kode; sheet **Ringkasan** menghitung progres otomatis.
5. Simpan. Jangan mengubah nama kolom atau menambah baris.

> Baris `is_overlap = YA` berwarna kuning. 6 kasus kalibrasi harus dikerjakan ketiga orang,
> **tanpa berdiskusi** sampai semua file selesai.

---

## 3. Jadwal 3 minggu

| Minggu | Darrel | Fatih | Yoeke | Gate |
|---|---|---|---|---|
| 1 | 10 `pph_badan` | 10 `kup_gugatan` | 10 `kepabeanan_cukai` | validator 0 error |
| 2 | 10 `pph_potput` | 10 `ppn` | 10 `pbb` | 60 kasus unik selesai |
| 3 | 4 kalibrasi | 4 kalibrasi | 4 kalibrasi | κ ≥ 0,60 → adjudikasi → sign-off |

Estimasi 8–16 jam/orang (24 kasus × 20–40 menit).

---

## 4. Validasi & kappa

```bash
# per orang
python3 scripts/validate_cbr_annotations.py --csv worksheet_darrel.xlsx
python3 scripts/validate_cbr_annotations.py --csv worksheet_fatih.xlsx
python3 scripts/validate_cbr_annotations.py --csv worksheet_yoeke.xlsx

# setelah ketiganya selesai: kappa pairwise + Fleiss
python3 scripts/validate_cbr_annotations.py \
  --csv worksheet_darrel.xlsx \
  --others worksheet_fatih.xlsx worksheet_yoeke.xlsx
```

Target: **κ ≥ 0,60** (Fleiss untuk KOR utama; pairwise Cohen + Jaccard juga dilaporkan).
`--strict` menolak bila masih ada baris `BELUM`.

---

## 5. Reviewer kolektif

- Setiap kasus ditinjau **minimal satu orang lain** (bukan anotatornya).
- 6 kasus kalibrasi dibahas **bertiga**.
- `reviewer` diisi nama peninjau; status `SELESAI` tanpa reviewer memunculkan **warning**.
- Adjudikasi dicatat di tabel berikut.

| case_id | Darrel | Fatih | Yoeke | Keputusan | Alasan |
|---|---|---|---|---|---|
| | | | | | |

---

## 6. Sign-off

| Item | Kriteria | Status |
|---|---|---|
| Kelengkapan | 60 kasus unik, 72 baris, `pending = 0` | ☐ |
| Validator | 0 error, 0 warning | ☐ |
| Kutipan verbatim | 100% substring persis | ☐ |
| κ | ≥ 0,60 (6 kasus kalibrasi, 3 penilai) | ☐ |
| Reviewer | 100% baris | ☐ |
| Impor | `import_cbr_annotations.py --strict` sukses | ☐ |
| Indeks | `annotated_cases = 60` | ☐ |

| Nama | Peran | Tanda tangan | Tanggal |
|---|---|---|---|
| Darrel | Anotator | | |
| Fatih | Anotator | | |
| Yoeke | Anotator | | |

---

## 7. Setelah sign-off

```bash
python3 scripts/import_cbr_annotations.py \
  --csv worksheet_darrel.xlsx worksheet_fatih.xlsx worksheet_yoeke.xlsx --strict
```

Lanjut **B4.3**: aktifkan formula CBR penuh PRD §8, evaluasi Precision@3 ≥ 0,60, ubah label UI menjadi "CBR penuh".

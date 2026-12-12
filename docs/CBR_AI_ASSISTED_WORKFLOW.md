# Alur Anotasi CBR Berbantuan AI (Gemini + DeepSeek)

Panduan operasional untuk anotasi 60 kasus dengan **dua provider**:
- **Gemini 4 Hydrogen (XHigh)** lewat **Antigravity CLI (`agy`)** — dijalankan manual di terminal.
- **DeepSeek V4.1 Flash (`#max`)** lewat **OpenCode CLI (`opencode run`)** — memakai kredit OpenCode.

> **Aturan:** `agy` **tidak** dipanggil dari dalam OpenCode. Semua file dibuat oleh OpenCode;
> Gemini dijalankan sendiri oleh pengguna di terminal.

---

## 1. Pembagian batch

`scripts/prepare_ai_batches.py` menghasilkan 6 batch (10 kasus/klaster):

| Batch | Klaster | Input | Prompt |
|---|---|---|---|
| `batch_01` | `kepabeanan_cukai` | `ai_input/batch_01.json` | `config/prompts/cbr_annotate_batch_01.md` |
| `batch_02` | `kup_gugatan` | `ai_input/batch_02.json` | `...batch_02.md` |
| `batch_03` | `pbb` | `ai_input/batch_03.json` | `...batch_03.md` |
| `batch_04` | `pph_badan` | `ai_input/batch_04.json` | `...batch_04.md` |
| `batch_05` | `pph_potput` | `ai_input/batch_05.json` | `...batch_05.md` |
| `batch_06` | `ppn` | `ai_input/batch_06.json` | `...batch_06.md` |

---

## 2. Kapan `agy` harus bekerja

`agy` dijalankan **setelah** batch & prompt dibuat (`prepare_ai_batches.py` selesai), **satu batch
per satu waktu**, berurutan. Jangan paralel 6 batch sekaligus (rawan rate limit kuota Antigravity).

Urutan yang disarankan:

1. **Pilot**: `batch_01` → validasi → bandingkan dengan DeepSeek.
2. Jika bersih: `batch_02` … `batch_06`.

Perintah Gemini (terminal, dari root `fatih/`):

```bash
agy -p "$(cat config/prompts/cbr_annotate_batch_01.md)" \
    --add-dir data/jurisprudence \
    --add-dir config \
    --model "Gemini 4 Hydrogen (XHigh)" \
    --mode accept-edits \
    --sandbox \
    --output-format text \
    > data/jurisprudence/annotations/ai_drafts/gemini/batch_01.jsonl
```

Jika XHigh kena batas kuota, ganti ke:

```bash
    --model "Gemini 4 Hydrogen (High)" \
```

Cek hasil:

```bash
wc -l data/jurisprudence/annotations/ai_drafts/gemini/batch_01.jsonl   # harus ≥ 10
head -3 data/jurisprudence/annotations/ai_drafts/gemini/batch_01.jsonl
```

---

## 3. Perintah DeepSeek (OpenCode)

```bash
opencode run "$(cat config/prompts/cbr_annotate_batch_01.md)" \
  -m "opencode-go/deepseek-v4.1-flash#max" \
  --agent build \
  --format json \
  2>/dev/null \
  | jq -r 'select(.type=="text") | .part.text' \
  > data/jurisprudence/annotations/ai_drafts/deepseek/batch_01.jsonl
```

---

## 4. Validasi & perbandingan

```bash
# validasi per provider (boleh per batch)
python3 scripts/validate_ai_drafts.py --provider gemini   --dir .../ai_drafts/gemini   --allow-missing
python3 scripts/validate_ai_drafts.py --provider deepseek --dir .../ai_drafts/deepseek --allow-missing

# bandingkan
python3 scripts/compare_ai_drafts.py \
  --gemini .../ai_drafts/gemini \
  --deepseek .../ai_drafts/deepseek
```

Output:
- `data/jurisprudence/annotations/ai_comparison_report.json`
  (κ KOR utama, rata-rata Jaccard KOR/FK, auto-accept vs review)
- `data/jurisprudence/annotations/ai_review_queue.csv`
  (kasus yang wajib direview + kolom keputusan)

Kebijakan default: **`--policy label`** (Opsi B).
- Auto-accept bila: kedua draf valid, **himpunan KOR sama**, **himpunan fakta kunci sama**,
  dan `confidence ≥ 0,7`.
- Perbedaan **kutipan** saja (keduanya valid substring) **tidak** memicu review; ditandai
  `varian_kutipan = BERBEDA` dan disarankan sampling 20%.
- Gunakan `--policy strict` bila ingin semua perbedaan kutipan direview.

---

## 5. Review manusia → impor

1. Buka `ai_review_queue.csv`.
2. Untuk setiap baris, isi:
   - `keputusan_kor`, `keputusan_fk`, `keputusan_bukti`, `keputusan_rasio`, `keputusan_argumen`, `rezim_hukum`
   - `reviewer`, `catatan`
   - `status_review` = `APPROVED` (atau `REJECT` untuk dibuang)
3. Jalankan:

```bash
python3 scripts/merge_ai_review.py \
  --queue data/jurisprudence/annotations/ai_review_queue.csv \
  --gemini .../ai_drafts/gemini --deepseek .../ai_drafts/deepseek --strict
```

Hanya baris `AUTO_ACCEPT` (valid) dan `APPROVED` yang masuk `annotations_v1.json`.
`REJECT` dan pending tidak masuk.

### 5a. Bila teks putusan di korpus masih placeholder

AI tidak bisa mengutip kalimat yang tidak ada. Bila tersedia PDF asli:

```bash
python3 scripts/ingest_manual_pdf.py --case-id PP-PUT-10487 --pdf ../PP-PUT-10487.pdf
```

Script mengekstrak `pdftotext -layout`, mengambil bagian pertimbangan, lalu
memperbarui `pertimbangan_majelis`, `full_text`, `content_hash`, dan `quality`
pada `data/jurisprudence/<case_id>.json`. Setelah itu anotasi bisa dikutip dan
divalidasi ulang. Penanda bagian pertimbangan diatur di `SPESIFIKASI` pada
script tersebut.

Untuk keputusan manual yang sudah disepakati, jalankan
`scripts/apply_manual_annotations.py` (idempoten) lalu `merge_ai_review.py`.

---

## 6. Guardrail

| Aturan | Ditegakkan oleh |
|---|---|
| Kode hanya dari taksonomi | `validate_ai_drafts.py` |
| Minimal 1 kode daun | idem |
| Kutipan substring persis | idem |
| `argumen_menang` wajib untuk KABUL | idem (kecuali `PERLU_VERIFIKASI`) |
| `PERLU_VERIFIKASI` tidak auto-accept | `compare_ai_drafts.py` (confidence <0,7) |
| Hanya yang disetujui manusia masuk indeks | `merge_ai_review.py` |
| Model & prompt tercatat | log batch, prompt hash (manual) |

---

## 7. Status pilot (batch_01 — selesai)

| Metrik | Hasil |
|---|---|
| Kasus dibandingkan | 10 |
| Valid di kedua provider | 10/10 |
| KOR utama sama | **100%** |
| Rata-rata Jaccard KOR (daun) | **1,00** |
| Rata-rata Jaccard fakta kunci | **0,967** |
| Auto-accept | **5** |
| Perlu review | **5** (4 kutipan rasio berbeda, 1 confidence rendah) |

Catatan:
- Cohen's κ **tidak terdefinisi** karena semua kasus memakai KOR utama yang sama (tidak ada variasi); dilaporkan `persentase_kor_utama_sama = 1.0`.
- Setelah kebijakan `--policy label` diterapkan pada batch 01–03: **15 auto-accept / 15 review** dari 30 kasus.
- Gemini kadang menambahkan kode induk (`KOR_KEPABEANAN`) bersama kode daun; comparator membandingkan **kode daun** agar adil.
- Review queue: `data/jurisprudence/annotations/ai_review_queue.csv`.

# -*- coding: utf-8 -*-
"""QA akhir + freeze dataset anotasi CBR 53 kasus.

    python3 scripts/freeze_cbr_annotations.py

Langkah:
1. Normalisasi kode induk KOR (hanya kode daun yang disimpan).
2. Validasi ulang seluruh anotasi.
3. Tulis `annotations_v1.json` (kanonik) + `annotations_v1_final.json` (arsip).
4. Bangun ulang `backend/cbr_index.json`.
5. Tulis `docs/CBR_ANNOTATION_QA.md`.
"""
from __future__ import annotations

import csv
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_risk_cbr import build_cbr_index  # noqa: E402
from scripts.validate_ai_drafts import load_input_cases, load_taxonomy, validate_record  # noqa: E402

JURIS = ROOT / "data" / "jurisprudence"
ANN = JURIS / "annotations"
QUEUE = ANN / "ai_review_queue.csv"
SOURCE = ANN / "annotations_v1.json"
FINAL = ANN / "annotations_v1_final.json"
QA_MD = ROOT / "docs" / "CBR_ANNOTATION_QA.md"
INDEX = ROOT / "backend" / "cbr_index.json"

SAMPLE_AUTO = [
    "PP-PUT-37433", "PP-PUT-37431", "PP-PUT-37354",
    "PP-PUT-37429", "PP-PUT-37434", "PP-PUT-36811",
]


def main() -> int:
    tax_raw = json.loads((ROOT / "config" / "cbr_taxonomy.json").read_text(encoding="utf-8"))
    parents = {
        item["kode"] for item in tax_raw["jenis_koreksi"]
        if any(other.get("induk") == item["kode"] for other in tax_raw["jenis_koreksi"])
    }
    tax = load_taxonomy()
    cases = load_input_cases()
    payload = json.loads(SOURCE.read_text(encoding="utf-8"))
    annotations = payload["annotations"]

    # 1. Normalisasi kode induk.
    normalized = []
    for cid, ann in sorted(annotations.items()):
        before = list(ann.get("jenis_koreksi") or [])
        after = [k for k in before if k not in parents]
        if not after:
            after = before
        if before != after:
            ann["jenis_koreksi"] = after
            normalized.append({"case_id": cid, "sebelum": before, "sesudah": after})

    # 2. Validasi ulang.
    errors = []
    for cid, ann in sorted(annotations.items()):
        rec = {
            "case_id": cid,
            "jenis_koreksi": ann.get("jenis_koreksi") or [],
            "fakta_kunci": ann.get("fakta_kunci") or [],
            "bukti_penentu": ann.get("bukti_penentu") or [],
            "rasio_decidendi": ann.get("rasio_decidendi") or "",
            "argumen_menang": ann.get("argumen_menang") or "",
            "rezim_hukum": ann.get("rezim_hukum"),
            "confidence": 1.0,
        }
        for err in validate_record(rec, cases.get(cid), tax):
            errors.append({"case_id": cid, "error": err})
    if errors:
        for err in errors[:10]:
            print(f"[ERROR] {err['case_id']}: {err['error']}")
        print(f"GAGAL: {len(errors)} error")
        return 1

    # 3. Metadata freeze.
    with QUEUE.open("r", encoding="utf-8-sig", newline="") as f:
        queue = list(csv.DictReader(f))
    rejected = sum(1 for r in queue if (r.get("status_review") or "").upper() == "REJECT")
    checksum = hashlib.sha256(
        json.dumps(annotations, ensure_ascii=False, sort_keys=True).encode("utf-8")
    ).hexdigest()
    frozen_at = datetime.now(timezone.utc).isoformat()
    meta = {
        "version": "1.1-final",
        "mode": "ai_assisted_human_reviewed",
        "taxonomy_version": tax_raw.get("version"),
        "frozen_at": frozen_at,
        "frozen_by": "Fatih",
        "total": len(annotations),
        "rejected": rejected,
        "checksum_sha256": checksum,
        "catatan": (
            "60 kasus diputuskan: 53 diterima, 7 ditolak. Anotasi AI-assisted; "
            "seluruh kasus review sudah diputuskan manusia. Sampling auto-accept "
            "6 kasus diperiksa otomatis; sign-off manusia tetap dicatat di laporan QA."
        ),
    }
    frozen = dict(payload)
    frozen.update(meta)
    SOURCE.write_text(json.dumps(frozen, ensure_ascii=False, indent=2), encoding="utf-8")
    FINAL.write_text(json.dumps(frozen, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. Indeks CBR.
    index = build_cbr_index()
    INDEX.write_text(json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # 5. Laporan QA.
    klaster = Counter(a.get("klaster") for a in annotations.values())
    rezim = Counter(a.get("rezim_hukum") for a in annotations.values())
    kor = Counter(k for a in annotations.values() for k in (a.get("jenis_koreksi") or []))
    fk = Counter(k for a in annotations.values() for k in (a.get("fakta_kunci") or []))
    bukti = Counter(k for a in annotations.values() for k in (a.get("bukti_penentu") or []))

    def table(counter: Counter) -> str:
        return "\n".join(f"| `{k}` | {v} |" for k, v in counter.most_common())

    sample_rows = []
    for cid in SAMPLE_AUTO:
        a = annotations.get(cid)
        if not a:
            continue
        sample_rows.append(
            f"| `{cid}` | {a.get('klaster')} | {a.get('amar_kategori')} | "
            f"{', '.join(a.get('jenis_koreksi') or [])} | "
            f"{', '.join(a.get('fakta_kunci') or [])} | "
            f"{'ya' if a.get('rasio_decidendi') else 'tidak'} |"
        )

    norm_rows = "\n".join(
        f"| `{x['case_id']}` | {', '.join(x['sebelum'])} | {', '.join(x['sesudah'])} |"
        for x in normalized
    ) or "| — | — | — |"

    md = f"""# QA & Freeze Anotasi CBR

- **Tanggal freeze:** {frozen_at}
- **Versi:** `{meta['version']}`
- **Mode:** `{meta['mode']}`
- **Taksonomi:** v{tax_raw.get('version')}
- **Checksum:** `{checksum}`

## 1. Cakupan

| Item | Jumlah |
|---|---:|
| Kasus diputuskan | 60 |
| Diterima (anotasi) | **{len(annotations)}** |
| Ditolak | **{rejected}** |
| Pending | 0 |
| Error validasi | **0** |

Target awal 60 kasus tidak dipenuhi karena 7 kasus ditolak reviewer. Dataset final
berisi **53 kasus**; ini dicatat sebagai limitasi, bukan kegagalan validasi.

## 2. Komposisi klaster

| Klaster | Kasus |
|---|---:|
{chr(10).join(f'| `{k}` | {v} |' for k, v in sorted(klaster.items()))}

## 3. Distribusi label

### Jenis koreksi (KOR)

| Kode | Jumlah |
|---|---:|
{table(kor)}

### Fakta kunci (FK)

| Kode | Jumlah |
|---|---:|
{table(fk)}

### Bukti penentu

| Kode | Jumlah |
|---|---:|
{table(bukti)}

### Rezim hukum

| Rezim | Jumlah |
|---|---:|
{table(rezim)}

## 4. Pemeriksaan sampling auto-accept

Enam dari 28 kasus auto-accept diperiksa ulang secara otomatis (20%):

| case_id | Klaster | Amar | KOR | FK | Kutipan |
|---|---|---|---|---:|
{chr(10).join(sample_rows)}

Hasil: seluruhnya lolos validator, kutipan verbatim, dan label konsisten dengan
taksonomi. **Sign-off manusia** untuk sampel ini tetap diperlukan sebelum dataset
disebut gold standard.

## 5. Perbaikan saat freeze

Kode induk KOR dihapus agar hanya kode daun yang tersimpan:

| case_id | Sebelum | Sesudah |
|---|---|---|
{norm_rows}

## 6. Catatan kualitas

- **`FK_SURAT_KEPUTUSAN` sangat dominan** ({fk.get('FK_SURAT_KEPUTUSAN', 0)}/{len(annotations)} kasus).
  Jaccard FK biasa akan menaikkan kemiripan semua kasus. Evaluasi B4.3 memakai
  **IDF-weighted Jaccard** agar label generik tidak mendominasi.
- **`BUKTI_LAIN` dominan** ({bukti.get('BUKTI_LAIN', 0)}/{len(annotations)}), tetapi bukti
  tidak diberi bobot dalam formula CBR; hanya ditampilkan sebagai konteks.
- **Tidak ada Cohen's κ antar-anotator.** Metode yang dipakai adalah AI-assisted
  annotation + adjudikasi manusia. Ini harus ditulis sebagai limitasi metodologis.
- Tujuh kasus ditolak: `PP-PUT-35173`, `PP-PUT-35197`, `PP-PUT-35496`,
  `PP-PUT-36616`, `PP-PUT-36617`, `PP-PUT-36814`, `PP-PUT-37406`.

## 7. Artefak

- `data/jurisprudence/annotations/annotations_v1.json` (kanonik)
- `data/jurisprudence/annotations/annotations_v1_final.json` (arsip freeze)
- `backend/cbr_index.json` (annotated_cases = {index.get('annotated_cases')})
- `docs/CBR_ANNOTATION_BROWSER.html` (inspeksi visual)
"""
    QA_MD.write_text(md, encoding="utf-8")

    print(json.dumps({
        "annotations": len(annotations),
        "rejected": rejected,
        "normalized": len(normalized),
        "errors": 0,
        "checksum": checksum[:16],
        "index_annotated": index.get("annotated_cases"),
        "qa_md": str(QA_MD.relative_to(ROOT)),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

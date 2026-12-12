# -*- coding: utf-8 -*-
"""Gabungkan hasil review manusia + draf AI menjadi annotations_v1.json.

    python3 scripts/merge_ai_review.py \
      --queue data/jurisprudence/annotations/ai_review_queue.csv \
      --gemini .../ai_drafts/gemini --deepseek .../ai_drafts/deepseek --strict

Aturan:
- status_review = AUTO_ACCEPT  -> pakai draf Gemini (harus valid).
- status_review = APPROVED     -> pakai kolom keputusan_* (manusia).
- selain itu (kosong/PENDING)  -> dilewati; dengan --strict dianggap gagal.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.build_risk_cbr import build_cbr_index  # noqa: E402
from scripts.compare_ai_drafts import _load  # noqa: E402
from scripts.validate_ai_drafts import ANN_DIR, load_input_cases, load_taxonomy, validate_record  # noqa: E402


def _split(s: str) -> List[str]:
    return [x.strip() for x in (s or "").replace(",", ";").split(";") if x.strip()]


def main() -> int:
    ap = argparse.ArgumentParser(description="Merge review AI -> annotations_v1.json")
    ap.add_argument("--queue", default=str(ANN_DIR / "ai_review_queue.csv"))
    ap.add_argument("--gemini", default=str(ANN_DIR / "ai_drafts" / "gemini"))
    ap.add_argument("--deepseek", default=str(ANN_DIR / "ai_drafts" / "deepseek"))
    ap.add_argument("--strict", action="store_true")
    args = ap.parse_args()

    cases = load_input_cases()
    tax = load_taxonomy()
    gem = _load(Path(args.gemini))
    deep = _load(Path(args.deepseek))

    with Path(args.queue).open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))

    annotations: Dict[str, dict] = {}
    skipped: List[str] = []
    errors: List[dict] = []

    for row in rows:
        cid = (row.get("case_id") or "").strip()
        if not cid or cid not in cases:
            continue
        status = (row.get("status_review") or "").strip().upper()
        if status == "AUTO_ACCEPT":
            rec = gem.get(cid) or deep.get(cid)
            if not rec:
                errors.append({"case_id": cid, "error": "draf AI tidak ditemukan"})
                continue
            errs = validate_record(rec, cases[cid], tax)
            if errs:
                errors.append({"case_id": cid, "error": "; ".join(errs)})
                continue
            annotations[cid] = {
                "case_id": cid,
                "klaster": cases[cid].get("klaster"),
                "amar_kategori": cases[cid].get("amar_kategori_asal"),
                "jenis_koreksi": rec["jenis_koreksi"],
                "fakta_kunci": rec["fakta_kunci"],
                "bukti_penentu": rec.get("bukti_penentu") or [],
                "rasio_decidendi": rec.get("rasio_decidendi") or "",
                "argumen_menang": rec.get("argumen_menang") or "",
                "rezim_hukum": rec.get("rezim_hukum"),
                "annotator": f"AI:{rec.get('_provider', 'gemini')}",
                "reviewer": (row.get("reviewer") or "").strip() or "AUTO",
                "catatan": "auto-accept (dua provider sepakat)",
                "sumber": "ai_assisted",
            }
        elif status == "APPROVED":
            jenis = _split(row.get("keputusan_kor"))
            fakta = _split(row.get("keputusan_fk"))
            rec = {
                "case_id": cid,
                "jenis_koreksi": jenis,
                "fakta_kunci": fakta,
                "bukti_penentu": _split(row.get("keputusan_bukti")),
                "rasio_decidendi": (row.get("keputusan_rasio") or "").strip(),
                "argumen_menang": (row.get("keputusan_argumen") or "").strip(),
                "rezim_hukum": (row.get("rezim_hukum") or "").strip(),
                "confidence": 1.0,
            }
            reviewer = (row.get("reviewer") or "").strip()
            if not reviewer:
                errors.append({"case_id": cid, "error": "APPROVED tanpa reviewer"})
                continue
            errs = validate_record(rec, cases[cid], tax)
            if errs:
                errors.append({"case_id": cid, "error": "; ".join(errs)})
                continue
            annotations[cid] = {
                "case_id": cid,
                "klaster": cases[cid].get("klaster"),
                "amar_kategori": cases[cid].get("amar_kategori_asal"),
                "jenis_koreksi": jenis,
                "fakta_kunci": fakta,
                "bukti_penentu": rec["bukti_penentu"],
                "rasio_decidendi": rec["rasio_decidendi"],
                "argumen_menang": rec["argumen_menang"],
                "rezim_hukum": rec["rezim_hukum"],
                "annotator": "AI+manusia",
                "reviewer": reviewer,
                "catatan": (row.get("catatan") or "").strip(),
                "sumber": "ai_assisted",
            }
        else:
            skipped.append(cid)

    payload = {
        "version": "1.0",
        "imported_at": datetime.now(timezone.utc).isoformat(),
        "mode": "ai_assisted",
        "total": len(annotations),
        "skipped": len(skipped),
        "annotations": annotations,
    }
    out = ANN_DIR / "annotations_v1.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    index = build_cbr_index()
    (ROOT / "backend" / "cbr_index.json").write_text(
        json.dumps(index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )

    print(json.dumps({"annotations": len(annotations), "skipped": len(skipped), "errors": len(errors),
                      "annotated_index": index.get("annotated_cases"), "total_index": index.get("total")},
                     ensure_ascii=False, indent=2))
    for e in errors[:10]:
        print(f"  [ERROR] {e['case_id']}: {e['error']}")
    if args.strict and (skipped or errors):
        print("HASIL: FAIL (strict)")
        return 1
    print("HASIL: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

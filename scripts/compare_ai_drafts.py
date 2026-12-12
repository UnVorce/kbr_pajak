# -*- coding: utf-8 -*-
"""Bandingkan draf anotasi Gemini vs DeepSeek, hasilkan κ, Jaccard, review queue.

    python3 scripts/compare_ai_drafts.py \
      --gemini data/jurisprudence/annotations/ai_drafts/gemini \
      --deepseek data/jurisprudence/annotations/ai_drafts/deepseek

Output:
- data/jurisprudence/annotations/ai_comparison_report.json
- data/jurisprudence/annotations/ai_review_queue.csv
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.validate_ai_drafts import (
    ANN_DIR,
    _norm,
    load_input_cases,
    load_taxonomy,
    parse_drafts,
    validate_record,
)

QUEUE_COLUMNS = [
    "case_id", "klaster", "amar_kategori_asal",
    "kor_gemini", "kor_deepseek", "fk_gemini", "fk_deepseek",
    "jaccard_kor", "jaccard_fk", "varian_kutipan", "alasan_review",
    "keputusan_kor", "keputusan_fk", "keputusan_bukti",
    "keputusan_rasio", "keputusan_argumen",
    "rezim_hukum", "catatan", "reviewer", "status_review",
]

# Kolom keputusan manusia yang dipertahankan saat queue diregenerasi.
REVIEW_COLUMNS = [
    "keputusan_kor", "keputusan_fk", "keputusan_bukti",
    "keputusan_rasio", "keputusan_argumen",
    "rezim_hukum", "catatan", "reviewer", "status_review",
]


def _jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if (a or b) else 1.0


def _leaf_labels(rec: dict, field: str, tax: dict) -> List[str]:
    leaves = tax["codes"][f"{field}__leaf"]
    labels = rec.get(field) or []
    return [x for x in labels if x in leaves]


def _primary(rec: dict, tax: dict) -> str:
    leaves = _leaf_labels(rec, "jenis_koreksi", tax)
    if leaves:
        return leaves[0]
    labels = rec.get("jenis_koreksi") or []
    return labels[0] if labels else ""


def _load(dir_path: Path) -> Dict[str, dict]:
    out = {}
    for p in sorted(dir_path.glob("*.jsonl")):
        for rec in parse_drafts(p):
            out[rec["case_id"]] = rec
    return out


def cohen_kappa(a: List[str], b: List[str]) -> Optional[float]:
    if not a or len(a) != len(b):
        return None
    n = len(a)
    po = sum(1 for x, y in zip(a, b) if x == y) / n
    pa1 = sum(1 for x in a if x) / n
    pb1 = sum(1 for y in b if y) / n
    pe = pa1 * pb1 + (1 - pa1) * (1 - pb1)
    if pe >= 1.0:
        return None
    return round((po - pe) / (1 - pe), 4)


def compare(gemini: Dict[str, dict], deepseek: Dict[str, dict], cases: Dict[str, dict], tax: dict,
            policy: str = "label") -> dict:
    common = sorted(set(gemini) & set(deepseek) & set(cases))
    rows = []
    primary_g, primary_d = [], []
    jac_kor, jac_fk = [], []
    n_valid = 0
    n_auto = 0

    for cid in common:
        case = cases[cid]
        g, d = gemini[cid], deepseek[cid]
        g_err = validate_record(g, case, tax)
        d_err = validate_record(d, case, tax)

        kg = set(_leaf_labels(g, "jenis_koreksi", tax))
        kd = set(_leaf_labels(d, "jenis_koreksi", tax))
        fg = set(_leaf_labels(g, "fakta_kunci", tax))
        fd = set(_leaf_labels(d, "fakta_kunci", tax))
        jk, jf = _jaccard(kg, kd), _jaccard(fg, fd)
        jac_kor.append(jk)
        jac_fk.append(jf)
        pg, pd = _primary(g, tax), _primary(d, tax)
        primary_g.append(pg)
        primary_d.append(pd)

        reasons = []
        if g_err or d_err:
            reasons.append("validasi gagal")
            n_valid += 0
        else:
            n_valid += 1
        if pg != pd or kg != kd:
            reasons.append("jenis koreksi beda")
        if fg != fd:
            reasons.append("fakta kunci beda")
        quote_diff = _norm(g.get("rasio_decidendi")) != _norm(d.get("rasio_decidendi"))
        if quote_diff and policy == "strict":
            reasons.append("kutipan rasio beda")
        min_conf = min(float(g.get("confidence") or 0), float(d.get("confidence") or 0))
        if min_conf < 0.7:
            reasons.append("confidence rendah")

        auto = not reasons
        if auto:
            n_auto += 1
        rows.append({
            "case_id": cid,
            "klaster": case.get("klaster"),
            "amar_kategori_asal": case.get("amar_kategori_asal"),
            "kor_gemini": ";".join(sorted(kg)),
            "kor_deepseek": ";".join(sorted(kd)),
            "fk_gemini": ";".join(sorted(fg)),
            "fk_deepseek": ";".join(sorted(fd)),
            "jaccard_kor": round(jk, 4),
            "jaccard_fk": round(jf, 4),
            "varian_kutipan": "BERBEDA" if quote_diff else "SAMA",
            "alasan_review": " | ".join(reasons) if reasons else "SEPAKAT",
            "status_review": "" if reasons else "AUTO_ACCEPT",
        })

    report = {
        "kebijakan_review": policy,
        "kasus_dibandingkan": len(common),
        "valid_kedua_provider": n_valid,
        "auto_accept": n_auto,
        "perlu_review": len(common) - n_auto,
        "persentase_kor_utama_sama": round(
            sum(1 for a, b in zip(primary_g, primary_d) if a == b) / len(primary_g), 4
        ) if primary_g else None,
        "cohen_kappa_kor_utama": cohen_kappa(primary_g, primary_d),
        "rata_jaccard_kor": round(sum(jac_kor) / len(jac_kor), 4) if jac_kor else None,
        "rata_jaccard_fk": round(sum(jac_fk) / len(jac_fk), 4) if jac_fk else None,
        "missing_gemini": sorted(set(cases) - set(gemini)),
        "missing_deepseek": sorted(set(cases) - set(deepseek)),
        "rows": rows,
    }
    return report


def main() -> int:
    ap = argparse.ArgumentParser(description="Bandingkan draf anotasi AI")
    ap.add_argument("--gemini", required=True)
    ap.add_argument("--deepseek", required=True)
    ap.add_argument("--out-dir", default=str(ANN_DIR))
    ap.add_argument("--policy", choices=["label", "strict"], default="label",
                    help="label: kutipan berbeda tetap auto bila label sama; strict: kutipan beda -> review")
    args = ap.parse_args()

    tax = load_taxonomy()
    cases = load_input_cases()
    report = compare(_load(Path(args.gemini)), _load(Path(args.deepseek)), cases, tax, policy=args.policy)

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "ai_comparison_report.json").write_text(
        json.dumps({k: v for k, v in report.items() if k != "rows"}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Jangan hapus keputusan manusia saat queue dibangun ulang.
    qpath = out_dir / "ai_review_queue.csv"
    approved = {}
    if qpath.exists():
        with qpath.open("r", encoding="utf-8-sig", newline="") as f:
            for r in csv.DictReader(f):
                if (r.get("status_review") or "").strip().upper() == "APPROVED":
                    approved[r["case_id"]] = {k: r.get(k, "") for k in REVIEW_COLUMNS}
    for row in report["rows"]:
        if row["case_id"] in approved:
            row.update(approved[row["case_id"]])

    with qpath.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=QUEUE_COLUMNS)
        w.writeheader()
        for row in report["rows"]:
            w.writerow({k: row.get(k, "") for k in QUEUE_COLUMNS})

    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, ensure_ascii=False, indent=2))
    print(f"review queue: {out_dir / 'ai_review_queue.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

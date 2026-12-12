# -*- coding: utf-8 -*-
"""B4.1/B4.2 — Validator anotasi CBR (CSV/XLSX), taksonomi, kutipan verbatim, kappa.

Contoh:
    python3 scripts/validate_cbr_annotations.py
    python3 scripts/validate_cbr_annotations.py --csv worksheet_darrel.xlsx worksheet_fatih.xlsx
    python3 scripts/validate_cbr_annotations.py --csv A.xlsx --others B.xlsx C.xlsx
    python3 scripts/validate_cbr_annotations.py --csv A.xlsx --second B.xlsx
"""
from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]
TAXONOMY = ROOT / "config" / "cbr_taxonomy.json"


def _pick(*rels: str) -> Path:
    for r in rels:
        p = ROOT / r
        if p.exists():
            return p
    return ROOT / rels[0]


ANN_DIR = _pick("data/jurisprudence", "knowledge_json/jurisprudence") / "annotations"
DEFAULT_CSV = ANN_DIR / "worksheet_60.csv"

REQUIRED = ("jenis_koreksi", "fakta_kunci", "rasio_decidendi", "rezim_hukum", "annotator")
SPLIT_FIELDS = {
    "jenis_koreksi": ("jenis_koreksi_1", "jenis_koreksi_2", "jenis_koreksi_3"),
    "fakta_kunci": ("fakta_kunci_1", "fakta_kunci_2", "fakta_kunci_3"),
    "bukti_penentu": ("bukti_penentu_1", "bukti_penentu_2"),
}


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()


def load_taxonomy(path: Path = TAXONOMY) -> dict:
    tax = json.loads(path.read_text(encoding="utf-8"))
    codes: Dict[str, set] = {}
    for key in ("jenis_koreksi", "fakta_kunci", "bukti_penentu"):
        items = tax.get(key) or []
        codes[key] = {i["kode"] for i in items}
        parents = {i["induk"] for i in items if i.get("induk")}
        codes[f"{key}__leaf"] = {i["kode"] for i in items if i["kode"] not in parents}
    return {
        "raw": tax,
        "codes": codes,
        "rezim": set(tax.get("rezim_hukum") or []),
        "amar": set(tax.get("amar") or []),
    }


def _split(val: str) -> List[str]:
    return [x.strip() for x in re.split(r"[;,]", val or "") if x.strip()]


def _dedup(seq: List[str]) -> List[str]:
    out, seen = [], set()
    for x in seq:
        if x and x not in seen:
            seen.add(x)
            out.append(x)
    return out


def _join_split(row: dict, field: str) -> str:
    cols = SPLIT_FIELDS[field]
    if any((row.get(c) or "").strip() for c in cols):
        vals = []
        for c in cols:
            vals.extend(_split(row.get(c) or ""))
        return ";".join(_dedup(vals))
    return (row.get(field) or "").strip()


def read_annotation_file(path: Path) -> List[dict]:
    """Baca CSV atau XLSX dan normalkan kolom multi-pilih menjadi `field` bergabung."""
    if path.suffix.lower() in (".xlsx", ".xlsm"):
        from openpyxl import load_workbook

        wb = load_workbook(path, data_only=True, read_only=True)
        ws = wb["Anotasi"] if "Anotasi" in wb.sheetnames else wb.active
        rows_iter = ws.iter_rows(values_only=True)
        header = [str(h) if h is not None else "" for h in next(rows_iter)]
        rows = []
        for values in rows_iter:
            if not any(v not in (None, "") for v in values):
                continue
            rows.append({header[i]: ("" if v is None else str(v)) for i, v in enumerate(values) if i < len(header)})
    else:
        with path.open("r", encoding="utf-8-sig", newline="") as f:
            rows = list(csv.DictReader(f))

    normalized = []
    for row in rows:
        out = dict(row)
        for field in SPLIT_FIELDS:
            out[field] = _join_split(row, field)
        out["status"] = (row.get("status") or "").strip().upper()
        normalized.append(out)
    return normalized


# alias lama
def _read(path: Path) -> List[dict]:
    return read_annotation_file(path)


def _row_blank(row: dict) -> bool:
    status = (row.get("status") or "").strip().upper()
    if status in ("BELUM",):
        return True
    return not any((row.get(k) or "").strip() for k in REQUIRED + ("argumen_menang", "bukti_penentu", "quotes_json"))


def validate_rows(rows: List[dict], tax: dict) -> Tuple[List[dict], dict]:
    errors: List[dict] = []
    warnings: List[dict] = []
    seen = set()
    by_klaster: Counter = Counter()
    by_amar: Counter = Counter()
    by_status: Counter = Counter()
    label_use: Dict[str, Counter] = defaultdict(Counter)
    annotated = pending = 0

    for i, row in enumerate(rows, 2):
        cid = (row.get("case_id") or "").strip()
        if not cid:
            errors.append({"baris": i, "case_id": None, "error": "case_id kosong"})
            continue
        if cid in seen:
            errors.append({"baris": i, "case_id": cid, "error": "case_id duplikat"})
        seen.add(cid)
        by_klaster[row.get("klaster") or "lain"] += 1
        by_amar[row.get("amar_kategori_asal") or "LAINNYA"] += 1
        status = (row.get("status") or "").strip().upper()
        by_status[status or "(kosong)"] += 1

        if _row_blank(row):
            pending += 1
            continue
        annotated += 1

        def err(msg: str) -> None:
            errors.append({"baris": i, "case_id": cid, "error": msg})

        def warn(msg: str) -> None:
            warnings.append({"baris": i, "case_id": cid, "warning": msg})

        for field in REQUIRED:
            if not (row.get(field) or "").strip():
                err(f"field wajib kosong: {field}")

        amar = (row.get("amar_kategori_asal") or "").strip()
        if amar and amar not in tax["amar"]:
            err(f"amar tidak dikenal: {amar}")
        if amar.startswith("KABUL") and not (row.get("argumen_menang") or "").strip():
            err("argumen_menang wajib untuk amar KABUL")

        for field in ("jenis_koreksi", "fakta_kunci", "bukti_penentu"):
            labels = _split(row.get(field) or "")
            for lab in labels:
                if lab not in tax["codes"][field]:
                    err(f"{field}: kode tidak dikenal '{lab}'")
                else:
                    label_use[field][lab] += 1
            if field in ("jenis_koreksi", "fakta_kunci") and labels:
                if not any(lab in tax["codes"][f"{field}__leaf"] for lab in labels):
                    err(f"{field}: wajib memuat minimal satu kode daun (bukan hanya induk)")

        rezim = (row.get("rezim_hukum") or "").strip()
        if rezim and rezim not in tax["rezim"]:
            err(f"rezim_hukum tidak dikenal: {rezim}")

        pert = _norm(row.get("pertimbangan_majelis"))
        rasio = _norm(row.get("rasio_decidendi"))
        if rasio and pert and rasio not in pert:
            err("rasio_decidendi bukan substring persis pertimbangan_majelis")
        arg = _norm(row.get("argumen_menang"))
        if arg and pert and arg not in pert:
            err("argumen_menang bukan substring persis pertimbangan_majelis")

        raw_quotes = (row.get("quotes_json") or "").strip()
        if raw_quotes:
            try:
                quotes = json.loads(raw_quotes)
                if not isinstance(quotes, list):
                    raise ValueError("quotes_json harus list")
                for q in quotes:
                    if not isinstance(q, dict) or not q.get("quote"):
                        err("quotes_json: setiap entri wajib punya 'quote'")
                        continue
                    if _norm(q["quote"]) not in pert:
                        err("quotes_json: kutipan tidak ditemukan di pertimbangan_majelis")
                    if q.get("field") not in ("rasio_decidendi", "argumen_menang"):
                        err("quotes_json: 'field' harus rasio_decidendi/argumen_menang")
            except Exception as exc:  # noqa: BLE001
                err(f"quotes_json tidak valid: {exc}")

        if status == "SELESAI" and not (row.get("reviewer") or "").strip():
            warn("status SELESAI tetapi reviewer belum diisi")
        if status == "BELUM" and (row.get("jenis_koreksi") or "").strip():
            warn("status BELUM padahal kolom anotasi sudah terisi")

    summary = {
        "total": len(rows),
        "annotated": annotated,
        "pending": pending,
        "errors": len(errors),
        "warnings": len(warnings),
        "by_klaster": dict(sorted(by_klaster.items())),
        "by_amar": dict(sorted(by_amar.items())),
        "by_status": dict(sorted(by_status.items())),
        "label_usage": {k: dict(v.most_common()) for k, v in label_use.items()},
    }
    return errors, summary | {"warning_list": warnings}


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


def fleiss_kappa(ratings: List[List[str]]) -> Optional[float]:
    """ratings: satu baris per subjek, berisi m kategori dari m penilai."""
    if not ratings:
        return None
    m = len(ratings[0])
    if m < 2 or any(len(r) != m for r in ratings):
        return None
    categories = sorted({x for r in ratings for x in r})
    if len(categories) < 2:
        return None
    cat_idx = {c: i for i, c in enumerate(categories)}
    p_i = []
    for r in ratings:
        counts = Counter(r)
        s = sum(counts[c] ** 2 for c in categories)
        p_i.append((s - m) / (m * (m - 1)))
    p_bar = sum(p_i) / len(p_i)
    total = sum(len(r) for r in ratings)
    p_j = [sum(1 for r in ratings for x in r if x == c) / total for c in categories]
    pe = sum(p * p for p in p_j)
    if pe >= 1.0:
        return None
    return round((p_bar - pe) / (1 - pe), 4)


def _primary(rec: dict) -> str:
    labels = _split(rec.get("jenis_koreksi") or "")
    return labels[0] if labels else ""


def _jaccard(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if (a or b) else 1.0


def kappa_between(files: List[Path]) -> dict:
    datasets = [(p.name, {r["case_id"]: r for r in read_annotation_file(p) if (r.get("case_id") or "").strip()}) for p in files]
    common = sorted(set.intersection(*[set(d.keys()) for _, d in datasets])) if datasets else []
    out = {"files": [n for n, _ in datasets], "kesepakatan_kasus": len(common)}
    if len(datasets) < 2:
        return out

    # pairwise Cohen (kategori utama KOR) + Jaccard rata-rata
    pairwise = {}
    for i in range(len(datasets)):
        for j in range(i + 1, len(datasets)):
            n1, d1 = datasets[i]
            n2, d2 = datasets[j]
            a = [_primary(d1[c]) for c in common]
            b = [_primary(d2[c]) for c in common]
            jac = [_jaccard(set(_split(d1[c].get("jenis_koreksi") or "")), set(_split(d2[c].get("jenis_koreksi") or ""))) for c in common]
            pairwise[f"{n1} vs {n2}"] = {
                "kasus": len(common),
                "cohen_kappa_kor_utama": cohen_kappa(a, b),
                "rata_jaccard_kor": round(sum(jac) / len(jac), 4) if jac else None,
            }
    out["pairwise"] = pairwise

    if len(datasets) >= 3:
        ratings = [[_primary(d[c]) for _, d in datasets] for c in common]
        out["fleiss_kappa_kor_utama"] = fleiss_kappa(ratings)
        ratings_fk = [[(_split(d[c].get("fakta_kunci") or "") or [""])[0] for _, d in datasets] for c in common]
        out["fleiss_kappa_fk_utama"] = fleiss_kappa(ratings_fk)
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Validator anotasi CBR (CSV/XLSX)")
    ap.add_argument("--csv", nargs="+", default=[str(DEFAULT_CSV)], help="satu/lebih CSV atau XLSX")
    ap.add_argument("--second", default=None, help="file kedua untuk Cohen's kappa")
    ap.add_argument("--others", nargs="+", default=None, help="file lain untuk pairwise + Fleiss kappa")
    ap.add_argument("--strict", action="store_true", help="gagal bila masih ada baris pending")
    ap.add_argument("--json", default=None, help="simpan laporan ke path JSON")
    args = ap.parse_args()

    tax = load_taxonomy()
    report = {"files": {}, "errors": [], "warnings": []}
    total_pending = 0
    failed = False

    for path_str in args.csv:
        p = Path(path_str)
        rows = read_annotation_file(p)
        errors, summary = validate_rows(rows, tax)
        warnings = summary.pop("warning_list", [])
        report["files"][p.name] = summary
        report["errors"].extend([{"file": p.name, **e} for e in errors])
        report["warnings"].extend([{"file": p.name, **w} for w in warnings])
        total_pending += summary["pending"]
        if errors:
            failed = True
        if args.strict and summary["pending"] > 0:
            failed = True
        print(f"\n[{p.name}] total={summary['total']} annotated={summary['annotated']} pending={summary['pending']} errors={summary['errors']} warnings={summary['warnings']}")
        print(json.dumps({k: summary[k] for k in ("by_status", "by_klaster")}, ensure_ascii=False))

    if args.second:
        report["kappa"] = kappa_between([Path(args.csv[0]), Path(args.second)])
    elif args.others:
        report["kappa"] = kappa_between([Path(args.csv[0])] + [Path(x) for x in args.others])

    if "kappa" in report:
        print("\nKAPPA:", json.dumps(report["kappa"], ensure_ascii=False, indent=2))

    for e in report["errors"][:30]:
        print(f"  [ERROR] {e.get('file')} baris {e.get('baris')} {e.get('case_id')}: {e.get('error')}")
    if len(report["errors"]) > 30:
        print(f"  ... {len(report['errors']) - 30} error lain")

    if args.json:
        Path(args.json).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\nRINGKAS:", json.dumps({"files": len(args.csv), "pending": total_pending, "errors": len(report["errors"]), "warnings": len(report["warnings"])}, ensure_ascii=False))
    print("HASIL:", "FAIL" if failed else "PASS")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())

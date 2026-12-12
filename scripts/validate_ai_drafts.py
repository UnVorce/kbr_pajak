# -*- coding: utf-8 -*-
"""Validasi draf anotasi AI (Gemini/DeepSeek) — deterministik, tanpa memanggil API.

    python3 scripts/validate_ai_drafts.py --provider gemini --dir data/jurisprudence/annotations/ai_drafts/gemini
    python3 scripts/validate_ai_drafts.py --provider deepseek --dir ... --allow-missing

Output: <dir>/validation_report.json
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

ROOT = Path(__file__).resolve().parents[1]


def _pick(*rels: str) -> Path:
    for r in rels:
        p = ROOT / r
        if p.exists():
            return p
    return ROOT / rels[0]


JURIS = _pick("data/jurisprudence", "knowledge_json/jurisprudence")
ANN_DIR = JURIS / "annotations"
INPUT_DIR = ANN_DIR / "ai_input"
TAXONOMY = ROOT / "config" / "cbr_taxonomy.json"


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "")).strip()


def load_taxonomy() -> dict:
    tax = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    codes = {}
    for key in ("jenis_koreksi", "fakta_kunci", "bukti_penentu"):
        items = tax[key]
        parents = {i["induk"] for i in items if i.get("induk")}
        codes[key] = {i["kode"] for i in items}
        codes[f"{key}__leaf"] = {i["kode"] for i in items if i["kode"] not in parents}
    return {"codes": codes, "rezim": set(tax["rezim_hukum"])}


def load_input_cases() -> Dict[str, dict]:
    cases = {}
    for p in sorted(INPUT_DIR.glob("batch_*.json")):
        if p.name == "batch_manifest.json":
            continue
        for c in json.loads(p.read_text(encoding="utf-8")):
            c["_batch"] = p.stem
            cases[c["case_id"]] = c

    # Teks korpus bisa diperbarui setelah batch AI dibuat (mis. ingest PDF manual).
    # Untuk validasi anotasi, selalu pakai pertimbangan terbaru dari korpus.
    for cid, c in cases.items():
        jp = JURIS / f"{cid}.json"
        if not jp.exists():
            continue
        rec = json.loads(jp.read_text(encoding="utf-8"))
        if (rec.get("pertimbangan_majelis") or "").strip():
            c["pertimbangan_majelis"] = rec["pertimbangan_majelis"]
            c["pertimbangan_kosong"] = False
    return cases


def parse_drafts(path: Path) -> List[dict]:
    """Baca JSONL; toleran terhadap markdown fence / teks pembuka."""
    text = path.read_text(encoding="utf-8", errors="ignore")
    out = []
    for line in text.splitlines():
        line = line.strip().strip("`").strip()
        if not line or line.startswith("```"):
            continue
        start = line.find("{")
        if start < 0:
            continue
        chunk = line[start:]
        try:
            obj = json.loads(chunk)
        except json.JSONDecodeError:
            # coba potong sampai } terakhir
            end = chunk.rfind("}")
            if end < 0:
                continue
            try:
                obj = json.loads(chunk[: end + 1])
            except json.JSONDecodeError:
                continue
        if isinstance(obj, dict) and obj.get("case_id"):
            out.append(obj)
    return out


def validate_record(rec: dict, case: Optional[dict], tax: dict) -> List[str]:
    errs: List[str] = []
    if not case:
        return [f"case_id tidak ada di batch input: {rec.get('case_id')}"]
    for arr in ("jenis_koreksi", "fakta_kunci", "bukti_penentu"):
        if not isinstance(rec.get(arr), list):
            errs.append(f"{arr} harus list")
    if errs:
        return errs

    for field in ("jenis_koreksi", "fakta_kunci"):
        labels = rec[field]
        if not labels:
            errs.append(f"{field} kosong")
        for lab in labels:
            if lab not in tax["codes"][field]:
                errs.append(f"{field}: kode tidak dikenal '{lab}'")
        if labels and not any(lab in tax["codes"][f"{field}__leaf"] for lab in labels):
            errs.append(f"{field}: wajib minimal satu kode daun")
    for lab in rec.get("bukti_penentu") or []:
        if lab not in tax["codes"]["bukti_penentu"]:
            errs.append(f"bukti_penentu: kode tidak dikenal '{lab}'")

    rezim = rec.get("rezim_hukum")
    if rezim not in tax["rezim"]:
        errs.append(f"rezim_hukum tidak valid: {rezim}")
    conf = rec.get("confidence")
    if not isinstance(conf, (int, float)) or not (0 <= float(conf) <= 1):
        errs.append("confidence harus 0..1")

    pert = _norm(case.get("pertimbangan_majelis"))
    rasio = _norm(rec.get("rasio_decidendi"))
    arg = _norm(rec.get("argumen_menang"))
    verify = rec.get("rezim_hukum") == "PERLU_VERIFIKASI"
    if case.get("pertimbangan_kosong"):
        if rasio:
            errs.append("pertimbangan kosong tetapi rasio_decidendi diisi")
    else:
        if not rasio:
            if not verify:
                errs.append("rasio_decidendi kosong")
        elif rasio not in pert:
            errs.append("rasio_decidendi bukan substring persis pertimbangan_majelis")

    amar = (case.get("amar_kategori_asal") or "").upper()
    if amar.startswith("KABUL") and not case.get("pertimbangan_kosong"):
        if not arg:
            if not verify:
                errs.append("argumen_menang wajib untuk amar KABUL")
        elif arg not in pert:
            errs.append("argumen_menang bukan substring persis pertimbangan_majelis")
    return errs


def validate_dir(drafts_dir: Path, provider: str, allow_missing: bool = False) -> Tuple[dict, bool]:
    tax = load_taxonomy()
    cases = load_input_cases()
    files = sorted(drafts_dir.glob("*.jsonl"))
    if not files:
        return {"provider": provider, "error": f"tidak ada .jsonl di {drafts_dir}"}, False

    records: Dict[str, dict] = {}
    errors: List[dict] = []
    for p in files:
        for rec in parse_drafts(p):
            cid = rec.get("case_id")
            if cid in records:
                errors.append({"case_id": cid, "error": "duplikat case_id"})
                continue
            records[cid] = rec
            for e in validate_record(rec, cases.get(cid), tax):
                errors.append({"case_id": cid, "error": e})

    missing = sorted(set(cases) - set(records))
    extra = sorted(set(records) - set(cases))
    ok = not errors and not extra and (allow_missing or not missing)

    report = {
        "provider": provider,
        "perlu_verifikasi": sum(1 for r in records.values() if r.get("rezim_hukum") == "PERLU_VERIFIKASI"),
        "files": [p.name for p in files],
        "records": len(records),
        "expected": len(cases),
        "missing": missing,
        "extra": extra,
        "errors": errors,
        "ok": ok,
    }
    (drafts_dir / "validation_report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report, ok


def main() -> int:
    ap = argparse.ArgumentParser(description="Validasi draf anotasi AI")
    ap.add_argument("--provider", required=True, choices=["gemini", "deepseek"])
    ap.add_argument("--dir", required=True)
    ap.add_argument("--allow-missing", action="store_true")
    args = ap.parse_args()

    report, ok = validate_dir(Path(args.dir), args.provider, args.allow_missing)
    print(json.dumps({k: report.get(k) for k in ("provider", "records", "expected", "missing", "extra")}, ensure_ascii=False, indent=2))
    for e in report.get("errors", [])[:20]:
        print(f"  [ERROR] {e['case_id']}: {e['error']}")
    if len(report.get("errors", [])) > 20:
        print(f"  ... {len(report['errors']) - 20} error lain")
    print("\nHASIL:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

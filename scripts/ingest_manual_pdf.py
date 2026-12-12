# -*- coding: utf-8 -*-
"""Perbarui korpus putusan dari PDF yang disediakan manual.

    python3 scripts/ingest_manual_pdf.py --case-id PP-PUT-10487 --pdf PP-PUT-10487.pdf

PDF diekstrak dengan `pdftotext -layout`, lalu bagian pertimbangan diambil
berdasarkan penanda (lihat SPESIFIKASI). Field lain tidak diubah.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
JURIS_DIR = ROOT / "data" / "jurisprudence"

# case_id -> (mulai, akhir)
SPESIFIKASI = {
    "PP-PUT-10487": ("Pendapat Majelis", "Memutuskan"),
    "PP-PUT-13147": ("Menurut Majelis", "Menimbang"),
    "PP-PUT-34479": ("Menurut Majelis", "Menimbang"),
    "PP-PUT-37374": ("Menurut Majelis", "Memutuskan"),
    "PP-PUT-37375": ("Menurut Majelis", "Memutuskan"),
    "PP-PUT-37376": ("Menurut Majelis", "Memutuskan"),
    "PP-PUT-37378": ("Menurut Majelis", "Memutuskan"),
    "PP-PUT-37441": ("Manurut Majelis", "Memutuskan"),
    "PP-PUT-37510": ("Menurut Majelis", "Memutuskan"),
}

# Baris yang hanya berisi token watermark hasil scan PDF.
_COMMON_WATERMARKS = {
    "IA", "AR", "ET", "KR", "SE", "PA", "N", "ILA", "D", "GA",
    "EN", "TP", "K", "JA", "LA", "DI", "PE", "T", "TA", "RE",
}
WATERMARK_TOKENS = {
    "PP-PUT-34479": _COMMON_WATERMARKS,
    **{cid: _COMMON_WATERMARKS for cid in (
        "PP-PUT-37374", "PP-PUT-37375", "PP-PUT-37376",
        "PP-PUT-37378", "PP-PUT-37441", "PP-PUT-37510",
    )},
}


def strip_watermarks(text: str, tokens: set[str]) -> str:
    if not tokens:
        return text
    token_re = re.compile(
        r"^\s*(?:" + "|".join(sorted(tokens, key=len, reverse=True)) + r")\s+(?=[A-Za-z])"
    )
    out = []
    for line in text.splitlines():
        if line.strip() in tokens:
            continue
        out.append(token_re.sub("", line, count=1))
    text = "\n".join(out)
    inline_re = re.compile(
        r"(?<![A-Za-z])(?:" + "|".join(sorted(tokens, key=len, reverse=True)) + r")(?![A-Za-z])\s*"
    )
    return inline_re.sub(" ", text)


def _norm(s: str) -> str:
    s = s.replace("\u00a0", " ").replace("\u2019", "'")
    return re.sub(r"\s+", " ", s).strip()


def extract_text(pdf: Path) -> str:
    out = subprocess.run(
        ["pdftotext", "-layout", str(pdf), "-"],
        check=True, capture_output=True, text=True,
    ).stdout
    return out


def slice_pertimbangan(text: str, start_marker: str, end_marker: str) -> str:
    start = text.find(start_marker)
    if start < 0:
        raise SystemExit(f"penanda awal tidak ditemukan: {start_marker!r}")
    end = text.find(end_marker, start + len(start_marker))
    if end < 0:
        raise SystemExit(f"penanda akhir tidak ditemukan: {end_marker!r}")
    return _norm(text[start:end])


def main() -> int:
    ap = argparse.ArgumentParser(description="Ingest PDF putusan manual ke korpus")
    ap.add_argument("--case-id", required=True, choices=sorted(SPESIFIKASI))
    ap.add_argument("--pdf", required=True)
    args = ap.parse_args()

    pdf = Path(args.pdf)
    if not pdf.is_absolute():
        pdf = (ROOT / pdf).resolve()
    if not pdf.exists():
        raise SystemExit(f"PDF tidak ada: {pdf}")

    raw = extract_text(pdf)
    raw = strip_watermarks(raw, WATERMARK_TOKENS.get(args.case_id, set()))
    start_marker, end_marker = SPESIFIKASI[args.case_id]
    pertimbangan = slice_pertimbangan(raw, start_marker, end_marker)
    if len(pertimbangan) < 500:
        raise SystemExit(f"pertimbangan terlalu pendek ({len(pertimbangan)} karakter), periksa penanda")

    juris_path = JURIS_DIR / f"{args.case_id}.json"
    rec = json.loads(juris_path.read_text(encoding="utf-8"))
    full_text = _norm(raw)

    rec["pertimbangan_majelis"] = pertimbangan
    rec["full_text"] = full_text
    rec["content_hash"] = hashlib.sha256(full_text.encode("utf-8")).hexdigest()
    quality = rec.setdefault("quality", {})
    quality.update({
        "ocr_suspect": False,
        "has_pertimbangan": True,
        "manual_pdf_ingest": True,
        "pertimbangan_chars": len(pertimbangan),
    })
    source = rec.setdefault("source", {})
    source["pdf_file"] = pdf.name
    source.pop("manual_pdf_path", None)
    rec["manual_ingest"] = {
        "at": datetime.now(timezone.utc).isoformat(),
        "method": "pdftotext -layout",
        "pdf": pdf.name,
        "start_marker": start_marker,
        "end_marker": end_marker,
    }

    juris_path.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({
        "case_id": args.case_id,
        "pdf": str(pdf),
        "pertimbangan_chars": len(pertimbangan),
        "full_text_chars": len(full_text),
        "content_hash": rec["content_hash"][:12],
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

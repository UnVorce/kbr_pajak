# -*- coding: utf-8 -*-
"""Siapkan batch input + prompt anotasi AI (Gemini & DeepSeek).

Output:
- data/jurisprudence/annotations/ai_input/batch_01.json .. batch_06.json (10 kasus/klaster)
- data/jurisprudence/annotations/ai_input/batch_manifest.json
- config/prompts/cbr_annotate_batch01.md .. batch06.md

Jalankan:
    python3 scripts/prepare_ai_batches.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]


def _pick(*rels: str) -> Path:
    for r in rels:
        p = ROOT / r
        if p.exists():
            return p
    return ROOT / rels[0]


JURIS = _pick("data/jurisprudence", "knowledge_json/jurisprudence")
ANN_DIR = JURIS / "annotations"
WORKSHEET = ANN_DIR / "worksheet_60.csv"
INPUT_DIR = ANN_DIR / "ai_input"
PROMPT_DIR = ROOT / "config" / "prompts"
TEMPLATE = PROMPT_DIR / "cbr_annotate_template.md"

FIELDS = ["case_id", "klaster", "jenis_pajak", "tahun_pajak", "amar_kategori_asal",
          "pokok_sengketa", "pertimbangan_majelis"]


def main() -> int:
    rows = list(csv.DictReader(WORKSHEET.open("r", encoding="utf-8-sig", newline="")))
    by_klaster: Dict[str, List[dict]] = {}
    for r in rows:
        by_klaster.setdefault(r["klaster"], []).append(r)

    if not TEMPLATE.exists():
        raise FileNotFoundError(f"Template prompt tidak ada: {TEMPLATE}")

    template = TEMPLATE.read_text(encoding="utf-8")
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    PROMPT_DIR.mkdir(parents=True, exist_ok=True)

    manifest = []
    for i, klaster in enumerate(sorted(by_klaster), start=1):
        kasus = sorted(by_klaster[klaster], key=lambda x: x["case_id"])
        items = []
        for r in kasus:
            items.append({
                "case_id": r["case_id"],
                "klaster": r["klaster"],
                "jenis_pajak": r["jenis_pajak"],
                "tahun_pajak": r["tahun_pajak"],
                "amar_kategori_asal": r["amar_kategori_asal"],
                "pokok_sengketa": " ".join((r.get("pokok_sengketa") or "").split()),
                "pertimbangan_majelis": " ".join((r.get("pertimbangan_majelis") or "").split()),
                "pertimbangan_kosong": not bool((r.get("pertimbangan_majelis") or "").strip()),
            })
        batch_name = f"batch_{i:02d}"
        batch_path = INPUT_DIR / f"{batch_name}.json"
        batch_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")

        rel_path = f"{JURIS.relative_to(ROOT).as_posix()}/annotations/ai_input/{batch_name}.json"
        prompt = template.replace("{{BATCH_FILE}}", rel_path).replace("{{BATCH_NAME}}", batch_name)
        prompt_path = PROMPT_DIR / f"cbr_annotate_{batch_name}.md"
        prompt_path.write_text(prompt, encoding="utf-8")

        manifest.append({
            "batch": batch_name,
            "klaster": klaster,
            "jumlah": len(items),
            "input": rel_path,
            "prompt": f"config/prompts/cbr_annotate_{batch_name}.md",
        })

    (INPUT_DIR / "batch_manifest.json").write_text(
        json.dumps({"total_batch": len(manifest), "batches": manifest}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(json.dumps({"total_batch": len(manifest), "batches": manifest}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

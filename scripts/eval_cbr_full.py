# -*- coding: utf-8 -*-
"""Evaluasi offline CBR tahap 1 vs formula penuh PRD §8 (B4.3).

    python3 scripts/eval_cbr_full.py

Tidak mengubah backend/UI. Output:
- data/jurisprudence/annotations/cbr_eval_results.json
- docs/CBR_FULL_EVALUATION.md

Mode evaluasi:
1. Leave-one-out (53 kasus): query = pokok_sengketa kasus, label query = label kasus,
   kasus itu sendiri dikeluarkan dari kandidat.
2. 20 kueri praktisi dari `cbr_eval_queries.json` dengan relevance judgment manual.
"""
from __future__ import annotations

import json
import math
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

ROOT = Path(__file__).resolve().parents[1]
JURIS = ROOT / "data" / "jurisprudence"
ANN = JURIS / "annotations"
ANNOTATIONS = ANN / "annotations_v1_final.json"
TAXONOMY = ROOT / "config" / "cbr_taxonomy.json"
QUERIES = ANN / "cbr_eval_queries.json"
OUT_JSON = ANN / "cbr_eval_results.json"
OUT_MD = ROOT / "docs" / "CBR_FULL_EVALUATION.md"

STOP = {
    "dan", "atau", "yang", "untuk", "dengan", "dari", "pada", "dalam", "tidak", "telah",
    "adalah", "oleh", "sebagai", "juga", "atas", "kepada", "karena", "agar", "dapat", "ini",
    "itu", "para", "suatu", "sebuah", "sesuai", "berdasarkan", "terhadap", "mengenai",
    "bahwa", "merupakan", "sebesar", "tahun", "pajak", "masa", "nomor", "tanggal",
}


def tokens(text: str) -> List[str]:
    return [t for t in re.split(r"[^a-z0-9]+", (text or "").lower()) if len(t) > 2 and t not in STOP]


def primary_kor(case: dict) -> Optional[str]:
    kor = case.get("jenis_koreksi") or []
    return kor[0] if kor else None


class Taxonomy:
    def __init__(self, path: Path):
        data = json.loads(path.read_text(encoding="utf-8"))
        self.parent = {i["kode"]: i.get("induk") for i in data["jenis_koreksi"]}
        self._depth: Dict[str, int] = {}

    def depth(self, code: str) -> int:
        if code in self._depth:
            return self._depth[code]
        parent = self.parent.get(code)
        value = 1 if parent is None else 1 + self.depth(parent)
        self._depth[code] = value
        return value

    def ancestors(self, code: str) -> Set[str]:
        out = set()
        cur: Optional[str] = code
        while cur is not None:
            out.add(cur)
            cur = self.parent.get(cur)
        return out

    def lcs(self, a: str, b: str) -> Optional[str]:
        common = self.ancestors(a) & self.ancestors(b)
        if not common:
            return None
        return max(common, key=lambda x: (self.depth(x), x))

    def wup(self, a: str, b: str) -> float:
        if a == b:
            return 1.0
        lcs = self.lcs(a, b)
        if lcs is None:
            return 0.0
        denom = self.depth(a) + self.depth(b)
        return (2 * self.depth(lcs) / denom) if denom else 0.0

    def set_sim(self, a: Iterable[str], b: Iterable[str]) -> float:
        aa, bb = list(a or []), list(b or [])
        if not aa or not bb:
            return 0.0
        return max(self.wup(x, y) for x in aa for y in bb)


def load_cases() -> List[dict]:
    payload = json.loads(ANNOTATIONS.read_text(encoding="utf-8"))
    cases = []
    for cid, ann in sorted(payload["annotations"].items()):
        meta = json.loads((JURIS / f"{cid}.json").read_text(encoding="utf-8"))
        cases.append({
            "case_id": cid,
            "klaster": ann.get("klaster"),
            "amar": ann.get("amar_kategori"),
            "rezim": ann.get("rezim_hukum"),
            "jenis_koreksi": ann.get("jenis_koreksi") or [],
            "fakta_kunci": ann.get("fakta_kunci") or [],
            "bukti_penentu": ann.get("bukti_penentu") or [],
            "rasio": ann.get("rasio_decidendi") or "",
            "pokok": meta.get("pokok_sengketa") or "",
            "regulasi": meta.get("cited_regulations") or [],
        })
    return cases


class Scorer:
    def __init__(self, cases: List[dict], tax: Taxonomy):
        self.cases = cases
        self.tax = tax
        self.docs = []
        df: Counter = Counter()
        for c in cases:
            tf = Counter(tokens(c["pokok"]))
            for t in tf:
                df[t] += 1
            self.docs.append({"case": c, "tf": tf, "len": sum(tf.values())})
        self.df = df
        self.n = len(cases)
        self.avgdl = (sum(d["len"] for d in self.docs) / self.n) if self.n else 0.0
        self.fk_df = Counter(fk for c in cases for fk in set(c["fakta_kunci"]))
        self.fk_idf = {
            fk: math.log((self.n + 1) / (df + 1)) + 1
            for fk, df in self.fk_df.items()
        }

    def bm25(self, q: Sequence[str], doc: dict) -> float:
        k1, b = 1.5, 0.75
        score = 0.0
        for t in q:
            f = doc["tf"].get(t, 0)
            if not f:
                continue
            idf = math.log(1 + (self.n - self.df[t] + 0.5) / (self.df[t] + 0.5))
            score += idf * (f * (k1 + 1)) / (
                f + k1 * (1 - b + b * doc["len"] / max(self.avgdl, 1))
            )
        return score

    def wjacc(self, a: Iterable[str], b: Iterable[str]) -> float:
        aa, bb = set(a or []), set(b or [])
        if not aa or not bb:
            return 0.0
        inter = sum(self.fk_idf.get(x, 1.0) for x in aa & bb)
        union = sum(self.fk_idf.get(x, 1.0) for x in aa | bb)
        return inter / union if union else 0.0

    def jacc(self, a: Iterable[str], b: Iterable[str]) -> float:
        aa, bb = set(a or []), set(b or [])
        if not aa or not bb:
            return 0.0
        return len(aa & bb) / len(aa | bb)

    def rank(
        self,
        query: str,
        klaster: Optional[str],
        kor: Sequence[str],
        fk: Sequence[str],
        regulasi: Sequence[str],
        exclude: Optional[str] = None,
    ) -> List[dict]:
        q = tokens(query)
        regs = {r.upper() for r in (regulasi or [])}
        raw = []
        for doc in self.docs:
            c = doc["case"]
            if exclude and c["case_id"] == exclude:
                continue
            bm = self.bm25(q, doc)
            raw.append({
                "case": c,
                "bm25": bm,
                "klaster": 1.0 if klaster and c["klaster"] == klaster else 0.0,
                "reg": (len(regs & {r.upper() for r in c["regulasi"]}) /
                        len(regs | {r.upper() for r in c["regulasi"]}))
                if regs and c["regulasi"] else 0.0,
                "wup": self.tax.set_sim(kor, c["jenis_koreksi"]),
                "wjacc": self.wjacc(fk, c["fakta_kunci"]),
                "jacc": self.jacc(fk, c["fakta_kunci"]),
                "penalty": 0.85 if c["rezim"] in ("DICABUT", "DIUBAH") else 1.0,
            })
        max_bm = max((x["bm25"] for x in raw), default=1.0) or 1.0
        for x in raw:
            bm = x["bm25"] / max_bm
            x["stage1"] = 0.70 * bm + 0.20 * x["klaster"] + 0.10 * x["reg"]
            x["full"] = (
                0.20 * x["klaster"]
                + 0.30 * x["wup"]
                + 0.25 * x["wjacc"]
                + 0.10 * x["reg"]
                + 0.15 * bm
            ) * x["penalty"]
            x["bm25_norm"] = bm
        return raw


def precision_at(ranked: Sequence[str], gains: Dict[str, float], k: int = 3) -> float:
    hits = sum(1 for cid in ranked[:k] if gains.get(cid, 0) > 0)
    return hits / k


def ndcg_at(ranked: Sequence[str], gains: Dict[str, float], k: int = 3) -> float:
    dcg = sum(
        gains.get(cid, 0) / math.log2(i + 2)
        for i, cid in enumerate(ranked[:k])
    )
    ideal = sorted((g for g in gains.values() if g > 0), reverse=True)[:k]
    idcg = sum(g / math.log2(i + 2) for i, g in enumerate(ideal))
    return dcg / idcg if idcg else 0.0


def mrr_at(ranked: Sequence[str], gains: Dict[str, float], k: int = 3) -> float:
    for i, cid in enumerate(ranked[:k]):
        if gains.get(cid, 0) > 0:
            return 1.0 / (i + 1)
    return 0.0


def mean(xs: Sequence[float]) -> Optional[float]:
    return round(sum(xs) / len(xs), 4) if xs else None


def evaluate_loo(cases: List[dict], scorer: Scorer) -> dict:
    rows = []
    for qcase in cases:
        gains: Dict[str, float] = {}
        qk = set(qcase["jenis_koreksi"])
        qf = set(qcase["fakta_kunci"])
        pk = primary_kor(qcase)
        for c in cases:
            if c["case_id"] == qcase["case_id"]:
                continue
            fk_overlap = bool(qf & set(c["fakta_kunci"]))
            same_primary = bool(pk and pk in set(c["jenis_koreksi"]))
            same_cluster = c["klaster"] == qcase["klaster"]
            if same_primary and fk_overlap:
                gains[c["case_id"]] = 2
            elif same_primary or (same_cluster and fk_overlap):
                gains[c["case_id"]] = 1
        if not gains:
            continue
        raw = scorer.rank(
            qcase["pokok"], qcase["klaster"], qcase["jenis_koreksi"],
            qcase["fakta_kunci"], qcase["regulasi"], exclude=qcase["case_id"],
        )
        s1 = [x["case"]["case_id"] for x in sorted(raw, key=lambda x: (-x["stage1"], x["case"]["case_id"]))]
        fu = [x["case"]["case_id"] for x in sorted(raw, key=lambda x: (-x["full"], x["case"]["case_id"]))]
        rows.append({
            "query": qcase["case_id"],
            "relevant": sum(1 for g in gains.values() if g > 0),
            "stage1_top3": s1[:3],
            "full_top3": fu[:3],
            "stage1_p3": precision_at(s1, gains),
            "full_p3": precision_at(fu, gains),
            "stage1_ndcg3": ndcg_at(s1, gains),
            "full_ndcg3": ndcg_at(fu, gains),
            "stage1_mrr": mrr_at(s1, gains),
            "full_mrr": mrr_at(fu, gains),
        })
    return {
        "queries": len(rows),
        "stage1_p3": mean([r["stage1_p3"] for r in rows]),
        "full_p3": mean([r["full_p3"] for r in rows]),
        "stage1_ndcg3": mean([r["stage1_ndcg3"] for r in rows]),
        "full_ndcg3": mean([r["full_ndcg3"] for r in rows]),
        "stage1_mrr": mean([r["stage1_mrr"] for r in rows]),
        "full_mrr": mean([r["full_mrr"] for r in rows]),
        "rows": rows,
    }


def evaluate_queries(cases: List[dict], scorer: Scorer) -> dict:
    specs = json.loads(QUERIES.read_text(encoding="utf-8"))
    ids = {c["case_id"] for c in cases}
    rows = []
    for spec in specs:
        gains = {k: float(v) for k, v in spec.get("relevant", {}).items() if k in ids}
        raw = scorer.rank(
            spec["query"], spec.get("klaster"), spec.get("kor") or [],
            spec.get("fk") or [], spec.get("regulasi") or [],
        )
        s1 = [x["case"]["case_id"] for x in sorted(raw, key=lambda x: (-x["stage1"], x["case"]["case_id"]))]
        fu = [x["case"]["case_id"] for x in sorted(raw, key=lambda x: (-x["full"], x["case"]["case_id"]))]
        rows.append({
            "id": spec["id"],
            "query": spec["query"],
            "relevant": len(gains),
            "stage1_top3": s1[:3],
            "full_top3": fu[:3],
            "stage1_p3": precision_at(s1, gains),
            "full_p3": precision_at(fu, gains),
            "stage1_ndcg3": ndcg_at(s1, gains),
            "full_ndcg3": ndcg_at(fu, gains),
            "stage1_mrr": mrr_at(s1, gains),
            "full_mrr": mrr_at(fu, gains),
        })
    return {
        "queries": len(rows),
        "stage1_p3": mean([r["stage1_p3"] for r in rows]),
        "full_p3": mean([r["full_p3"] for r in rows]),
        "stage1_ndcg3": mean([r["stage1_ndcg3"] for r in rows]),
        "full_ndcg3": mean([r["full_ndcg3"] for r in rows]),
        "stage1_mrr": mean([r["stage1_mrr"] for r in rows]),
        "full_mrr": mean([r["full_mrr"] for r in rows]),
        "rows": rows,
    }


def build_md(loo: dict, q20: dict, n_cases: int) -> str:
    gate = "LOLOS" if (q20["full_p3"] or 0) >= 0.60 else "BELUM LOLOS"

    def fmt(v):
        return "—" if v is None else f"{v:.4f}"

    def rows_table(rows: List[dict], key_id: str) -> str:
        return "\n".join(
            f"| `{r[key_id]}` | {r['relevant']} | {fmt(r['stage1_p3'])} | {fmt(r['full_p3'])} | "
            f"{fmt(r['stage1_ndcg3'])} | {fmt(r['full_ndcg3'])} | "
            f"{', '.join(r['full_top3'])} |"
            for r in rows
        )

    return f"""# Evaluasi CBR Penuh (B4.3)

- **Tanggal:** {datetime.now(timezone.utc).isoformat()}
- **Data:** `annotations_v1_final.json`, **{n_cases} kasus** beranotasi
- **Formula penuh:** `0,20 klaster + 0,30 WuPalmer(KOR) + 0,25 IDF-Jaccard(FK) + 0,10 Jaccard(regulasi) + 0,15 BM25`, dikali penalti `0,85` untuk rezim `DICABUT`/`DIUBAH`
- **Baseline:** CBR tahap 1 `0,70 BM25 + 0,20 klaster + 0,10 Jaccard(regulasi)`
- **Perubahan backend/UI:** tidak dilakukan (sesuai permintaan); evaluasi ini offline.

## 1. Ringkasan

| Metrik | Tahap 1 | Penuh | Selisih |
|---|---:|---:|---:|
| Precision@3 (LOO, {loo['queries']} kueri) | {fmt(loo['stage1_p3'])} | {fmt(loo['full_p3'])} | {fmt((loo['full_p3'] or 0) - (loo['stage1_p3'] or 0))} |
| nDCG@3 (LOO) | {fmt(loo['stage1_ndcg3'])} | {fmt(loo['full_ndcg3'])} | {fmt((loo['full_ndcg3'] or 0) - (loo['stage1_ndcg3'] or 0))} |
| MRR@3 (LOO) | {fmt(loo['stage1_mrr'])} | {fmt(loo['full_mrr'])} | {fmt((loo['full_mrr'] or 0) - (loo['stage1_mrr'] or 0))} |
| Precision@3 (20 kueri) | {fmt(q20['stage1_p3'])} | {fmt(q20['full_p3'])} | {fmt((q20['full_p3'] or 0) - (q20['stage1_p3'] or 0))} |
| nDCG@3 (20 kueri) | {fmt(q20['stage1_ndcg3'])} | {fmt(q20['full_ndcg3'])} | {fmt((q20['full_ndcg3'] or 0) - (q20['stage1_ndcg3'] or 0))} |
| MRR@3 (20 kueri) | {fmt(q20['stage1_mrr'])} | {fmt(q20['full_mrr'])} | {fmt((q20['full_mrr'] or 0) - (q20['stage1_mrr'] or 0))} |

**Gate Precision@3 ≥ 0,60 (20 kueri): {gate}** — nilai penuh {fmt(q20['full_p3'])}.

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
| Precision@3 | {fmt(loo['stage1_p3'])} | {fmt(loo['full_p3'])} |
| nDCG@3 | {fmt(loo['stage1_ndcg3'])} | {fmt(loo['full_ndcg3'])} |
| MRR@3 | {fmt(loo['stage1_mrr'])} | {fmt(loo['full_mrr'])} |

## 4. Hasil 20 kueri praktisi

| Metrik | Tahap 1 | Penuh |
|---|---:|---:|
| Precision@3 | {fmt(q20['stage1_p3'])} | {fmt(q20['full_p3'])} |
| nDCG@3 | {fmt(q20['stage1_ndcg3'])} | {fmt(q20['full_ndcg3'])} |
| MRR@3 | {fmt(q20['stage1_mrr'])} | {fmt(q20['full_mrr'])} |

### Detail per kueri

| Kueri | Relevan | P@3 tahap 1 | P@3 penuh | nDCG tahap 1 | nDCG penuh | Top-3 penuh |
|---|---:|---:|---:|---:|---:|---|
{rows_table(q20['rows'], 'id')}

## 5. Diskusi

1. **Formula penuh {gate.lower()} gate Precision@3.** Nilai penuh {fmt(q20['full_p3'])}.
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
"""


def main() -> int:
    cases = load_cases()
    tax = Taxonomy(TAXONOMY)
    scorer = Scorer(cases, tax)
    loo = evaluate_loo(cases, scorer)
    q20 = evaluate_queries(cases, scorer)

    result = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "cases": len(cases),
        "formula": {
            "stage1": "0.70 bm25 + 0.20 klaster + 0.10 regulasi",
            "full": "0.20 klaster + 0.30 wupalmer + 0.25 idf_jaccard_fk + 0.10 regulasi + 0.15 bm25; x0.85 rezim DICABUT/DIUBAH",
        },
        "loo": {k: v for k, v in loo.items() if k != "rows"},
        "queries20": {k: v for k, v in q20.items() if k != "rows"},
        "loo_rows": loo["rows"],
        "query_rows": q20["rows"],
    }
    OUT_JSON.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    OUT_MD.write_text(build_md(loo, q20, len(cases)), encoding="utf-8")
    print(json.dumps({
        "cases": len(cases),
        "loo_queries": loo["queries"],
        "loo_stage1_p3": loo["stage1_p3"],
        "loo_full_p3": loo["full_p3"],
        "q20_stage1_p3": q20["stage1_p3"],
        "q20_full_p3": q20["full_p3"],
        "q20_full_ndcg3": q20["full_ndcg3"],
        "json": str(OUT_JSON.relative_to(ROOT)),
        "md": str(OUT_MD.relative_to(ROOT)),
    }, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

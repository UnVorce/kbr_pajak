# -*- coding: utf-8 -*-
"""Bangun dossier review kasus pending (HTML + Markdown) dari queue & draf AI.

Output:
- docs/CBR_AI_REVIEW_DOSSIER.html
- docs/CBR_AI_REVIEW_DOSSIER.md

Jalankan:
    python3 scripts/build_review_dossier.py
"""
from __future__ import annotations

import csv
import html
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
ANN = JURIS / "annotations"
QUEUE = ANN / "ai_review_queue.csv"
TAXONOMY = ROOT / "config" / "cbr_taxonomy.json"


def _load_drafts(provider: str) -> Dict[str, dict]:
    out = {}
    for p in sorted((ANN / "ai_drafts" / provider).glob("*.jsonl")):
        for line in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            i = line.find("{")
            if i < 0:
                continue
            try:
                obj = json.loads(line[i:])
            except Exception:
                continue
            if isinstance(obj, dict) and obj.get("case_id"):
                out[obj["case_id"]] = obj
    return out


def _labels(tax: dict) -> Dict[str, str]:
    m = {}
    for key in ("jenis_koreksi", "fakta_kunci", "bukti_penentu"):
        for item in tax[key]:
            m[item["kode"]] = item["label"]
    return m


def _badge(text: str, tone: str) -> str:
    return f'<span class="badge {tone}">{html.escape(text)}</span>'


def _codes(labels: List[str], labelmap: Dict[str, str]) -> str:
    if not labels:
        return '<span class="muted">—</span>'
    return "".join(
        f'<span class="code" title="{html.escape(labelmap.get(c, ""))}">{html.escape(c)}</span>'
        for c in labels
    )


def build() -> dict:
    tax = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    labelmap = _labels(tax)
    rows = list(csv.DictReader(QUEUE.open(encoding="utf-8-sig")))
    review = [r for r in rows if r["status_review"] not in ("AUTO_ACCEPT", "APPROVED", "REJECT")]
    approved = [r for r in rows if r["status_review"] == "APPROVED"]
    rejected = [r for r in rows if r["status_review"] == "REJECT"]
    gem = _load_drafts("gemini")
    deep = _load_drafts("deepseek")

    cards = []
    status_line = (
        "**Tidak ada kasus pending.** Semua kasus sudah diputuskan; lihat browser label final."
        if not review else
        "Isi keputusan lalu kirim ke OpenCode (lihat format di bawah)."
    )
    md = [
        f"# Dossier Review CBR — {len(review)} Kasus Prioritas",
        "",
        f"Total review: **{len(review)}** dari 60 kasus. "
        f"Sudah disetujui manusia: **{len(approved)}**. "
        f"Ditolak: **{len(rejected)}**. {status_line}",
        "",
        "| case_id | Klaster | JK | JF | Alasan |",
        "|---|---|---:|---:|---|",
    ]
    for r in review:
        cid = r["case_id"]
        case = json.loads((JURIS / f"{cid}.json").read_text(encoding="utf-8"))
        src = (case.get("source") or {}).get("url") or ""
        g, d = gem.get(cid, {}), deep.get(cid, {})
        reasons = [x for x in r["alasan_review"].split(" | ") if x]
        reason_html = "".join(
            _badge(x, "tone-warn" if "confidence" in x else "tone-danger") for x in reasons
        )
        rq_g = html.escape((g.get("rasio_decidendi") or "")[:900])
        rq_d = html.escape((d.get("rasio_decidendi") or "")[:900])
        cards.append(f"""
<article class="card" data-klaster="{html.escape(r['klaster'])}" data-reasons="{html.escape('|'.join(reasons))}">
  <header>
    <div>
      <h3>{html.escape(cid)}</h3>
      <div class="meta">{html.escape(r['klaster'])} · amar <b>{html.escape(r['amar_kategori_asal'])}</b></div>
    </div>
    <div class="badges">{reason_html}</div>
  </header>
  <div class="grid">
    <section>
      <h4>Gemini <span class="conf">conf {g.get('confidence', 0)}</span></h4>
      <div class="field"><span>KOR</span>{_codes(g.get('jenis_koreksi') or [], labelmap)}</div>
      <div class="field"><span>FK</span>{_codes(g.get('fakta_kunci') or [], labelmap)}</div>
      <div class="field"><span>BUKTI</span>{_codes(g.get('bukti_penentu') or [], labelmap)}</div>
      <div class="field"><span>Rezim</span> {html.escape(g.get('rezim_hukum') or '—')}</div>
      <details><summary>Kutipan rasio</summary><blockquote>{rq_g or '<em>kosong</em>'}</blockquote></details>
      <details><summary>Argumen menang</summary><blockquote>{html.escape((g.get('argumen_menang') or '')[:700]) or '<em>kosong</em>'}</blockquote></details>
    </section>
    <section>
      <h4>DeepSeek <span class="conf">conf {d.get('confidence', 0)}</span></h4>
      <div class="field"><span>KOR</span>{_codes(d.get('jenis_koreksi') or [], labelmap)}</div>
      <div class="field"><span>FK</span>{_codes(d.get('fakta_kunci') or [], labelmap)}</div>
      <div class="field"><span>BUKTI</span>{_codes(d.get('bukti_penentu') or [], labelmap)}</div>
      <div class="field"><span>Rezim</span> {html.escape(d.get('rezim_hukum') or '—')}</div>
      <details><summary>Kutipan rasio</summary><blockquote>{rq_d or '<em>kosong</em>'}</blockquote></details>
      <details><summary>Argumen menang</summary><blockquote>{html.escape((d.get('argumen_menang') or '')[:700]) or '<em>kosong</em>'}</blockquote></details>
    </section>
  </div>
  <footer>
    <div class="jaccard">Jaccard KOR <b>{r['jaccard_kor']}</b> · FK <b>{r['jaccard_fk']}</b> · kutipan <b>{r['varian_kutipan']}</b></div>
    {f'<a href="{html.escape(src)}" target="_blank" rel="noopener">Buka naskah asli ↗</a>' if src else ''}
    <div class="decision">Keputusan: <span class="blank">……</span></div>
  </footer>
</article>""")
        md.append(f"| `{cid}` | {r['klaster']} | {r['jaccard_kor']} | {r['jaccard_fk']} | {r['alasan_review']} |")

    md += ["", "## Format komentar", "", "```text",
           "28784: APPROVE, KOR_SANKSI saja, kutipan Gemini",
           "34479: REJECT (teks boilerplate, perlu putusan asli)",
           "36616: APPROVE, pakai DeepSeek, kutipan DeepSeek",
           "```", ""]

    page = f"""<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dossier Review CBR — {len(review)} Kasus</title>
<style>
  :root {{
    --ink:#130303; --burgundy:#3C051E; --wine:#5A0334; --mist:#DBDBDB;
    --bg:#faf8f9; --card:#ffffff; --muted:#6b6b6b;
    --green:#E2EFDA; --yellow:#FFF2CC; --orange:#FCE4D6; --red:#F8D7DA;
  }}
  * {{ box-sizing:border-box; }}
  body {{ margin:0; background:var(--bg); color:var(--ink);
    font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }}
  .wrap {{ max-width:1100px; margin:0 auto; padding:28px 20px 60px; }}
  h1 {{ font-size:24px; margin:0 0 6px; color:var(--burgundy); }}
  .sub {{ color:var(--muted); margin-bottom:18px; font-size:14px; }}
  .stats {{ display:flex; gap:10px; flex-wrap:wrap; margin-bottom:18px; }}
  .stat {{ background:var(--card); border:1px solid var(--mist); border-radius:10px;
    padding:10px 14px; font-size:13px; }}
  .stat b {{ font-size:18px; display:block; color:var(--wine); }}
  .filters {{ display:flex; gap:8px; flex-wrap:wrap; margin-bottom:18px; }}
  .filters button {{ border:1px solid var(--mist); background:var(--card); color:var(--ink);
    padding:7px 12px; border-radius:999px; font-size:12px; cursor:pointer; }}
  .filters button.active {{ background:var(--burgundy); color:#fff; border-color:var(--burgundy); }}
  .card {{ background:var(--card); border:1px solid var(--mist); border-left:4px solid var(--wine);
    border-radius:12px; padding:16px; margin-bottom:14px; }}
  .card[data-reasons*="confidence"] {{ border-left-color:#d99a2b; }}
  .card[data-reasons*="jenis koreksi"] {{ border-left-color:#b02a37; }}
  .card header {{ display:flex; justify-content:space-between; gap:12px; align-items:flex-start; }}
  .card h3 {{ margin:0; font-size:16px; color:var(--burgundy); }}
  .meta {{ font-size:12px; color:var(--muted); margin-top:3px; }}
  .badges {{ display:flex; gap:6px; flex-wrap:wrap; justify-content:flex-end; }}
  .badge {{ font-size:11px; padding:3px 8px; border-radius:999px; white-space:nowrap; }}
  .tone-warn {{ background:var(--orange); }}
  .tone-danger {{ background:var(--red); }}
  .grid {{ display:grid; grid-template-columns:1fr 1fr; gap:14px; margin-top:14px; }}
  @media (max-width:800px) {{ .grid {{ grid-template-columns:1fr; }} }}
  section {{ background:#fcfbfc; border:1px solid #eee; border-radius:10px; padding:12px; }}
  section h4 {{ margin:0 0 8px; font-size:13px; color:var(--wine); }}
  .conf {{ font-weight:400; color:var(--muted); font-size:11px; }}
  .field {{ font-size:12px; margin:4px 0; display:flex; gap:6px; flex-wrap:wrap; }}
  .field > span:first-child {{ color:var(--muted); min-width:44px; }}
  .code {{ background:#f1eef0; border:1px solid #e2dde0; border-radius:6px; padding:1px 6px;
    font-family: ui-monospace, monospace; font-size:11px; }}
  .muted {{ color:var(--muted); }}
  details {{ margin-top:8px; }}
  summary {{ cursor:pointer; font-size:12px; color:var(--wine); }}
  blockquote {{ margin:8px 0 0; padding:8px 10px; background:#fff; border-left:3px solid var(--mist);
    font-size:12px; line-height:1.55; max-height:260px; overflow:auto; }}
  footer {{ margin-top:12px; display:flex; justify-content:space-between; gap:10px; flex-wrap:wrap;
    align-items:center; font-size:12px; }}
  footer a {{ color:var(--wine); }}
  .decision {{ color:var(--muted); }}
  .blank {{ color:#bbb; letter-spacing:2px; }}
  .hint {{ background:var(--yellow); border:1px solid #ecd9a3; border-radius:10px; padding:10px 14px;
    font-size:13px; margin-bottom:18px; }}
  @media print {{ .filters,.hint {{ display:none; }} .card {{ break-inside:avoid; }} body {{ background:#fff; }} }}
</style></head>
<body><div class="wrap">
  <h1>Dossier Review CBR — {len(review)} Kasus Prioritas</h1>
  <div class="sub">Gemini 4 Hydrogen (XHigh) vs DeepSeek V4.1 Flash (#max) · kebijakan review <b>label</b> · 60 kasus</div>
  <div class="hint">{"<b>Tidak ada kasus pending.</b> Semua kasus sudah diputuskan." if not review else "Cara komen: kirim ke OpenCode dengan format <code>case_id: APPROVE/REJECT, label yang dipakai, kutipan Gemini/DeepSeek</code>. Untuk kasus <b>confidence rendah</b>, buka dulu naskah asli (tautan di kartu)."}
  Lihat semua label final di <a href="CBR_ANNOTATION_BROWSER.html">Browser Anotasi CBR</a>.</div>
  <div class="stats">
    <div class="stat"><b>{len(review)}</b>review</div>
    <div class="stat"><b>{sum(1 for r in review if 'confidence' in r['alasan_review'])}</b>confidence rendah</div>
    <div class="stat"><b>{sum(1 for r in review if 'jenis koreksi' in r['alasan_review'])}</b>label KOR beda</div>
    <div class="stat"><b>{sum(1 for r in review if 'fakta kunci' in r['alasan_review'])}</b>fakta kunci beda</div>
  </div>
  <div class="filters">
    <button class="active" data-f="all">Semua</button>
    <button data-f="jenis koreksi">Label KOR beda</button>
    <button data-f="fakta kunci">Fakta kunci beda</button>
    <button data-f="confidence">Confidence rendah</button>
  </div>
  {''.join(cards)}
</div>
<script>
  const btns = document.querySelectorAll('.filters button');
  const cards = document.querySelectorAll('.card');
  btns.forEach(b => b.addEventListener('click', () => {{
    btns.forEach(x => x.classList.remove('active')); b.classList.add('active');
    const f = b.dataset.f;
    cards.forEach(c => {{
      c.style.display = (f === 'all' || (c.dataset.reasons || '').includes(f)) ? '' : 'none';
    }});
  }}));
</script>
</body></html>"""

    (ROOT / "docs" / "CBR_AI_REVIEW_DOSSIER.html").write_text(page, encoding="utf-8")
    (ROOT / "docs" / "CBR_AI_REVIEW_DOSSIER.md").write_text("\n".join(md), encoding="utf-8")
    return {"review": len(review), "approved": len(approved), "rejected": len(rejected),
            "html": "docs/CBR_AI_REVIEW_DOSSIER.html", "md": "docs/CBR_AI_REVIEW_DOSSIER.md"}


if __name__ == "__main__":
    print(json.dumps(build(), ensure_ascii=False, indent=2))

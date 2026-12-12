# -*- coding: utf-8 -*-
"""Bangun browser anotasi CBR (HTML statis) untuk memeriksa label terbaru.

    python3 scripts/build_annotation_browser.py

Output: docs/CBR_ANNOTATION_BROWSER.html
"""
from __future__ import annotations

import csv
import html
import json
import sys
from collections import Counter
from datetime import datetime
from pathlib import Path
from string import Template
from typing import Dict, List

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.compare_ai_drafts import _load  # noqa: E402
JURIS = ROOT / "data" / "jurisprudence"
ANN = JURIS / "annotations"
QUEUE = ANN / "ai_review_queue.csv"
TAXONOMY = ROOT / "config" / "cbr_taxonomy.json"

NEW_CODES = {
    "KOR_METODE",
    "KOR_METODE_NORMA_PEMBUKUAN",
    "KOR_BIAYA_TIDAK_TERBUKTI",
    "FK_ASET_TERCATAT_PIHAK_LAIN",
}

STATUS = {
    "APPROVED": ("Disetujui manusia", "approved"),
    "AUTO_ACCEPT": ("Auto-accept", "auto"),
    "REJECT": ("Ditolak", "reject"),
    "": ("Perlu review", "pending"),
}


def esc(value) -> str:
    return html.escape(str(value or ""))


def label_map(tax: dict) -> Dict[str, str]:
    out = {}
    for key in ("jenis_koreksi", "fakta_kunci", "bukti_penentu"):
        for item in tax[key]:
            out[item["kode"]] = item["label"]
    return out


def chips(codes: List[str], labels: Dict[str, str]) -> str:
    if not codes:
        return '<span class="muted">—</span>'
    parts = []
    for code in codes:
        is_new = code in NEW_CODES
        parts.append(
            f'<span class="chip{" new" if is_new else ""}" title="{esc(labels.get(code, ""))}">'
            f'<code>{esc(code)}</code>'
            f'<span class="lbl">{esc(labels.get(code, ""))}</span>'
            f'{"<span class=\'tag\'>baru</span>" if is_new else ""}'
            f"</span>"
        )
    return "".join(parts)


def label_rows(rec: dict, labels: Dict[str, str]) -> str:
    return (
        '<div class="label-row"><span class="lk">KOR</span>'
        f'<div class="lv">{chips(rec.get("jenis_koreksi") or [], labels)}</div></div>'
        '<div class="label-row"><span class="lk">FK</span>'
        f'<div class="lv">{chips(rec.get("fakta_kunci") or [], labels)}</div></div>'
        '<div class="label-row"><span class="lk">BUKTI</span>'
        f'<div class="lv">{chips(rec.get("bukti_penentu") or [], labels)}</div></div>'
    )


def quotes(rec: dict) -> str:
    rasio = esc(rec.get("rasio_decidendi"))
    arg = esc(rec.get("argumen_menang"))
    return (
        "<details><summary>Kutipan rasio &amp; argumen</summary>"
        f"<div class=\"qtitle\">Rasio decidendi</div><blockquote>{rasio or '<em>kosong</em>'}</blockquote>"
        f"<div class=\"qtitle\">Argumen menang</div><blockquote>{arg or '<em>kosong</em>'}</blockquote>"
        "</details>"
    )


def reasons_html(raw: str) -> str:
    parts = [x.strip() for x in (raw or "").split("|") if x.strip()]
    if not parts:
        return ""
    out = []
    for p in parts:
        tone = "warn" if "confidence" in p else "danger"
        out.append(f'<span class="badge {tone}">{esc(p)}</span>')
    return "".join(out)


def taxonomy_panel(tax: dict, labels: Dict[str, str]) -> str:
    kor = []
    for item in tax["jenis_koreksi"]:
        leaf = bool(item.get("induk"))
        is_new = item["kode"] in NEW_CODES
        kor.append(
            f'<li class="{"leaf" if leaf else "parent"}{" new" if is_new else ""}">'
            f'<code>{esc(item["kode"])}</code> <span>{esc(item["label"])}</span>'
            f'{"<span class=\'tag\'>baru</span>" if is_new else ""}</li>'
        )

    def flat(key: str) -> str:
        out = []
        for item in tax[key]:
            is_new = item["kode"] in NEW_CODES
            out.append(
                f'<li class="{"new" if is_new else ""}"><code>{esc(item["kode"])}</code> '
                f'<span>{esc(item["label"])}</span>'
                f'{"<span class=\'tag\'>baru</span>" if is_new else ""}</li>'
            )
        return "".join(out)

    kor_parents = {i["induk"] for i in tax["jenis_koreksi"] if i.get("induk")}
    kor_leaves = sum(1 for i in tax["jenis_koreksi"] if i["kode"] not in kor_parents)
    return f"""
<details class="taxonomy">
  <summary>Taksonomi v{esc(tax.get("version"))} — {len(tax["jenis_koreksi"])} KOR
    ({kor_leaves} daun), {len(tax["fakta_kunci"])} FK, {len(tax["bukti_penentu"])} bukti</summary>
  <div class="tax-grid">
    <section><h4>Jenis koreksi (KOR)</h4><ul>{''.join(kor)}</ul></section>
    <section><h4>Fakta kunci (FK)</h4><ul>{flat("fakta_kunci")}</ul></section>
    <section><h4>Bukti penentu</h4><ul>{flat("bukti_penentu")}</ul></section>
  </div>
</details>"""


def main() -> int:
    tax = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    labels = label_map(tax)
    annotations = json.loads((ANN / "annotations_v1.json").read_text(encoding="utf-8"))["annotations"]
    with QUEUE.open("r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    gem = _load(ANN / "ai_drafts" / "gemini")
    deep = _load(ANN / "ai_drafts" / "deepseek")

    counts = Counter()
    cards = []
    for row in rows:
        cid = row["case_id"]
        meta = json.loads((JURIS / f"{cid}.json").read_text(encoding="utf-8"))
        status_raw = (row.get("status_review") or "").strip().upper()
        status_text, status_key = STATUS.get(status_raw, ("Perlu review", "pending"))
        counts[status_key] += 1

        putusan = meta.get("putusan_nomor") or cid
        klaster = row.get("klaster") or meta.get("klaster") or ""
        amar = row.get("amar_kategori_asal") or meta.get("amar_kategori") or ""
        tahun = meta.get("tahun_pajak") or ""
        src = (meta.get("source") or {}).get("url") or ""

        if status_key in ("approved", "auto"):
            rec = annotations.get(cid, {})
            search_codes = (
                (rec.get("jenis_koreksi") or [])
                + (rec.get("fakta_kunci") or [])
                + (rec.get("bukti_penentu") or [])
            )
            body = (
                f'<div class="label-grid">{label_rows(rec, labels)}</div>'
                f'<div class="rezk">Rezim hukum: <b>{esc(rec.get("rezim_hukum"))}</b></div>'
                f'{quotes(rec)}'
                f'<div class="note">{esc(rec.get("catatan"))}</div>'
                f'<div class="reviewer">Reviewer: <b>{esc(rec.get("reviewer"))}</b> '
                f'· annotator: {esc(rec.get("annotator"))}</div>'
            )
        else:
            g, d = gem.get(cid, {}), deep.get(cid, {})
            search_codes = (
                (g.get("jenis_koreksi") or []) + (g.get("fakta_kunci") or [])
                + (g.get("bukti_penentu") or []) + (d.get("jenis_koreksi") or [])
                + (d.get("fakta_kunci") or []) + (d.get("bukti_penentu") or [])
            )
            draft_html = f"""
<div class="ai-grid">
  <section class="ai"><h4>Gemini <span class="conf">conf {esc(g.get("confidence", "—"))}</span></h4>
    {label_rows(g, labels)}{quotes(g)}
  </section>
  <section class="ai"><h4>DeepSeek <span class="conf">conf {esc(d.get("confidence", "—"))}</span></h4>
    {label_rows(d, labels)}{quotes(d)}
  </section>
</div>"""
            if status_key == "reject":
                body = (
                    '<div class="reject-note">Ditolak reviewer — tidak masuk '
                    '<code>annotations_v1.json</code>.</div>'
                    f'<details><summary>Lihat draf AI yang ditolak</summary>{draft_html}</details>'
                    f'<div class="reviewer">Reviewer: <b>{esc(row.get("reviewer"))}</b></div>'
                )
            else:
                body = (
                    f"{draft_html}"
                    f'<div class="reasons"><span class="rl">Alasan review:</span>'
                    f'{reasons_html(row.get("alasan_review"))}</div>'
                    '<p class="muted small">Putusan ini belum masuk '
                    '<code>annotations_v1.json</code>. Buka dossier review untuk memutuskan.</p>'
                )

        search_text = " ".join([
            cid, putusan, klaster, amar,
            row.get("kor_gemini", ""), row.get("kor_deepseek", ""),
            row.get("fk_gemini", ""), row.get("fk_deepseek", ""),
            row.get("catatan", ""),
            *search_codes,
            *(labels.get(code, "") for code in search_codes),
        ]).lower()

        cards.append(f"""
<article class="card {status_key}" id="case-{esc(cid)}"
         data-status="{status_key}" data-klaster="{esc(klaster)}" data-search="{esc(search_text)}">
  <header>
    <div>
      <h3>{esc(cid)}</h3>
      <div class="meta">{esc(putusan)} · {esc(klaster)} · amar <b>{esc(amar)}</b>
        {f" · TP {esc(tahun)}" if tahun else ""}</div>
    </div>
    <span class="pill {status_key}">{esc(status_text)}</span>
  </header>
  {body}
  <footer>
    {f'<a href="{esc(src)}" target="_blank" rel="noopener">Buka naskah asli ↗</a>' if src else '<span></span>'}
    <a class="anchor" href="#case-{esc(cid)}">#</a>
  </footer>
</article>""")

    order = {"approved": 0, "auto": 1, "pending": 2, "reject": 3}
    cards.sort(key=lambda c: c)  # sudah urut queue; biarkan
    # urutkan kartu: manual dulu, lalu auto, lalu pending
    rows_by_status = {k: [] for k in order}
    for card in cards:
        for key in order:
            if f'data-status="{key}"' in card:
                rows_by_status[key].append(card)
                break
    cards = [c for key in ("approved", "auto", "pending", "reject") for c in rows_by_status[key]]

    total = len(rows)
    final_count = counts["approved"] + counts["auto"]
    klaster_list = sorted({r.get("klaster") or "" for r in rows if r.get("klaster")})
    tax_html = taxonomy_panel(tax, labels)

    page = Template(PAGE).safe_substitute(
        total=total,
        final_count=final_count,
        approved=counts["approved"],
        auto=counts["auto"],
        pending=counts["pending"],
        rejected=counts["reject"],
        pending_note=(
            "Kasus <b>pending</b> masih menampilkan draf Gemini vs DeepSeek, belum final; "
            "keputusannya ada di <a href=\"CBR_AI_REVIEW_DOSSIER.html\">dossier review</a>."
            if counts["pending"] else
            "Semua kasus sudah diputuskan; tidak ada yang pending."
        ),
        cards="\n".join(cards),
        taxonomy=tax_html,
        klaster_options="".join(
            f'<option value="{esc(k)}">{esc(k)}</option>' for k in klaster_list
        ),
        generated=datetime.now().strftime("%d %b %Y %H:%M"),
        new_count=len(NEW_CODES),
    )
    out = ROOT / "docs" / "CBR_ANNOTATION_BROWSER.html"
    out.write_text(page, encoding="utf-8")
    print(json.dumps({
        "html": str(out.relative_to(ROOT)),
        "total": total,
        "approved": counts["approved"],
        "auto": counts["auto"],
        "pending": counts["pending"],
        "rejected": counts["reject"],
    }, ensure_ascii=False, indent=2))
    return 0


PAGE = """<!doctype html>
<html lang="id"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Browser Anotasi CBR — label terbaru</title>
<style>
  :root {
    --ink:#130303; --burgundy:#3C051E; --wine:#5A0334; --mist:#DBDBDB;
    --bg:#faf8f9; --card:#ffffff; --muted:#6b6b6b;
    --green:#E2EFDA; --yellow:#FFF2CC; --orange:#FCE4D6; --red:#F8D7DA;
  }
  * { box-sizing:border-box; }
  body { margin:0; background:var(--bg); color:var(--ink);
    font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif; }
  .wrap { max-width:1120px; margin:0 auto; padding:28px 20px 70px; }
  h1 { font-size:25px; margin:0 0 6px; color:var(--burgundy); }
  .sub { color:var(--muted); margin-bottom:18px; font-size:14px; }
  .stats { display:flex; gap:10px; flex-wrap:wrap; margin-bottom:14px; }
  .stat { background:var(--card); border:1px solid var(--mist); border-radius:10px;
    padding:9px 13px; font-size:12px; min-width:102px; }
  .stat b { font-size:19px; display:block; color:var(--wine); }
  .callout { background:var(--yellow); border:1px solid #ecd9a3; border-radius:10px;
    padding:11px 14px; font-size:13px; line-height:1.55; margin-bottom:16px; }
  .callout a { color:var(--wine); font-weight:600; }
  .tools { display:flex; gap:8px; flex-wrap:wrap; align-items:center; margin-bottom:16px; }
  .filters { display:flex; gap:7px; flex-wrap:wrap; }
  .filters button { border:1px solid var(--mist); background:var(--card); color:var(--ink);
    padding:7px 12px; border-radius:999px; font-size:12px; cursor:pointer; }
  .filters button.active { background:var(--burgundy); color:#fff; border-color:var(--burgundy); }
  .filters button b { font-weight:600; opacity:.8; margin-left:3px; }
  select, input[type=search] { border:1px solid var(--mist); background:var(--card);
    border-radius:8px; padding:8px 10px; font-size:13px; color:var(--ink); }
  input[type=search] { min-width:230px; flex:1 1 230px; }
  .shown { font-size:12px; color:var(--muted); margin-left:auto; }
  .card { background:var(--card); border:1px solid var(--mist); border-left:4px solid var(--wine);
    border-radius:12px; padding:15px 16px; margin-bottom:13px; }
  .card.approved { border-left-color:#2f7d32; }
  .card.auto { border-left-color:#5a7fb0; }
  .card.pending { border-left-color:#d99a2b; }
  .card.reject { border-left-color:#b02a37; }
  .reject-note { background:var(--red); border:1px solid #efc2c6; border-radius:8px;
    padding:9px 11px; font-size:13px; margin-top:10px; color:#7a1c24; }
  .card header { display:flex; justify-content:space-between; gap:12px; align-items:flex-start; }
  .card h3 { margin:0; font-size:16px; color:var(--burgundy); }
  .meta { font-size:12px; color:var(--muted); margin-top:3px; }
  .pill { font-size:11px; padding:4px 9px; border-radius:999px; white-space:nowrap; font-weight:600; }
  .pill.approved { background:var(--green); color:#1f5c22; }
  .pill.auto { background:#E3ECF8; color:#27496d; }
  .pill.pending { background:var(--yellow); color:#7a5a00; }
  .pill.reject { background:var(--red); color:#8a1c24; }
  .label-grid { display:grid; grid-template-columns:1fr; gap:5px; margin-top:12px; }
  .label-row { display:grid; grid-template-columns:52px 1fr; gap:8px; align-items:start;
    background:#fcfbfc; border:1px solid #eee; border-radius:8px; padding:7px 9px; }
  .lk { font-size:10px; letter-spacing:.06em; color:var(--muted); padding-top:4px; }
  .lv { display:flex; gap:5px; flex-wrap:wrap; }
  .chip { display:inline-flex; align-items:center; gap:5px; background:#f1eef0;
    border:1px solid #e2dde0; border-radius:7px; padding:2px 6px; font-size:11px; }
  .chip code { font-family: ui-monospace, monospace; font-size:10.5px; }
  .chip .lbl { color:#444; }
  .chip.new { background:#EAF5E8; border-color:#b9dcb2; }
  .tag { background:var(--green); color:#1f5c22; border-radius:999px; padding:0 5px;
    font-size:9px; font-weight:700; letter-spacing:.03em; }
  .rezk { font-size:12px; margin-top:9px; color:var(--muted); }
  .rezk b { color:var(--ink); }
  details { margin-top:9px; }
  summary { cursor:pointer; font-size:12px; color:var(--wine); }
  .qtitle { font-size:10px; letter-spacing:.05em; color:var(--muted); margin-top:8px; }
  blockquote { margin:4px 0 0; padding:8px 10px; background:#fff; border-left:3px solid var(--mist);
    font-size:12px; line-height:1.55; max-height:230px; overflow:auto; }
  .note { font-size:12px; color:#444; background:#fcfbfc; border:1px solid #eee;
    border-radius:8px; padding:8px 10px; margin-top:9px; line-height:1.5; }
  .note:empty { display:none; }
  .reviewer { font-size:11px; color:var(--muted); margin-top:8px; }
  .ai-grid { display:grid; grid-template-columns:1fr 1fr; gap:12px; margin-top:12px; }
  .ai { background:#fcfbfc; border:1px solid #eee; border-radius:9px; padding:10px; }
  .ai h4 { margin:0 0 7px; font-size:12px; color:var(--wine); }
  .conf { font-weight:400; color:var(--muted); font-size:10px; }
  .reasons { margin-top:10px; display:flex; gap:6px; flex-wrap:wrap; align-items:center; }
  .rl { font-size:11px; color:var(--muted); }
  .badge { font-size:10px; padding:3px 7px; border-radius:999px; white-space:nowrap; }
  .badge.warn { background:var(--orange); }
  .badge.danger { background:var(--red); }
  .muted { color:var(--muted); }
  .small { font-size:11px; }
  footer { margin-top:11px; display:flex; justify-content:space-between; gap:10px;
    flex-wrap:wrap; align-items:center; font-size:12px; }
  footer a { color:var(--wine); }
  .anchor { color:#bbb !important; text-decoration:none; }
  .taxonomy { background:var(--card); border:1px solid var(--mist); border-radius:10px;
    padding:12px 15px; margin-bottom:16px; }
  .taxonomy summary { font-size:13px; font-weight:600; }
  .tax-grid { display:grid; grid-template-columns:1.6fr 1fr 1fr; gap:16px; margin-top:12px; }
  .tax-grid h4 { margin:0 0 6px; font-size:12px; color:var(--wine); }
  .tax-grid ul { list-style:none; margin:0; padding:0; }
  .tax-grid li { font-size:11px; padding:2px 0; display:flex; gap:5px; flex-wrap:wrap; align-items:center; }
  .tax-grid li.leaf { padding-left:13px; color:#555; }
  .tax-grid li.parent > span { font-weight:600; }
  .tax-grid code { font-family: ui-monospace, monospace; font-size:10.5px; }
  .tax-grid li.new code { color:#1f5c22; font-weight:700; }
  .empty { display:none; }
  @media (max-width:820px) {
    .ai-grid, .tax-grid { grid-template-columns:1fr; }
    .tools { align-items:stretch; }
    .shown { margin-left:0; }
  }
  @media print {
    .tools, .callout, .taxonomy { display:none; }
    .card { break-inside:avoid; }
    body { background:#fff; }
  }
</style></head>
<body><div class="wrap">
  <h1>Browser Anotasi CBR</h1>
  <div class="sub">Label terbaru dari <code>annotations_v1.json</code> · taksonomi v1.1 ·
    dibuat $generated</div>

  <div class="stats">
    <div class="stat"><b>$total</b>total kasus</div>
    <div class="stat"><b>$final_count</b>sudah final</div>
    <div class="stat"><b>$approved</b>manual</div>
    <div class="stat"><b>$auto</b>auto-accept</div>
    <div class="stat"><b>$pending</b>pending review</div>
    <div class="stat"><b>$rejected</b>ditolak</div>
    <div class="stat"><b>$new_count</b>kode baru</div>
  </div>

  <div class="callout">
    <b>Update terbaru:</b> <b>$approved</b> kasus sudah diputuskan manusia dan
    <b>$rejected</b> kasus ditolak (tidak masuk indeks). Contoh label final:
    <a href="#case-PP-PUT-10487">PP-PUT-10487</a> dan
    <a href="#case-PP-PUT-13147">PP-PUT-13147</a>.
    Kode baru v1.1: <code>KOR_METODE</code> (induk),
    <code>KOR_METODE_NORMA_PEMBUKUAN</code>,
    <code>KOR_BIAYA_TIDAK_TERBUKTI</code>, <code>FK_ASET_TERCATAT_PIHAK_LAIN</code>.
    Label bertanda <span class="tag">baru</span> adalah kode taksonomi v1.1.
    $pending_note
  </div>

  $taxonomy

  <div class="tools">
    <div class="filters">
      <button data-status="all" class="active">Semua <b>$total</b></button>
      <button data-status="approved">Manual <b>$approved</b></button>
      <button data-status="auto">Auto <b>$auto</b></button>
      <button data-status="pending">Pending <b>$pending</b></button>
      <button data-status="reject">Ditolak <b>$rejected</b></button>
    </div>
    <select id="klaster">
      <option value="all">Semua klaster</option>
      $klaster_options
    </select>
    <input id="search" type="search" placeholder="Cari case_id, putusan, kode, label…">
    <span id="shown" class="shown"></span>
  </div>

  $cards
</div>
<script>
  const cards = Array.from(document.querySelectorAll('.card'));
  const buttons = Array.from(document.querySelectorAll('.filters button'));
  const klaster = document.getElementById('klaster');
  const search = document.getElementById('search');
  const shown = document.getElementById('shown');
  let status = 'all';

  function apply() {
    const q = (search.value || '').trim().toLowerCase();
    const k = klaster.value;
    let n = 0;
    cards.forEach(c => {
      const ok = (status === 'all' || c.dataset.status === status)
        && (k === 'all' || c.dataset.klaster === k)
        && (!q || (c.dataset.search || '').includes(q));
      c.style.display = ok ? '' : 'none';
      if (ok) n++;
    });
    shown.textContent = n + ' dari ' + cards.length + ' kasus';
  }

  buttons.forEach(b => b.addEventListener('click', () => {
    buttons.forEach(x => x.classList.remove('active'));
    b.classList.add('active');
    status = b.dataset.status;
    apply();
  }));
  klaster.addEventListener('change', apply);
  search.addEventListener('input', apply);
  apply();
</script>
</body></html>"""


if __name__ == "__main__":
    raise SystemExit(main())

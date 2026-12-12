# -*- coding: utf-8 -*-
"""Unit test pipeline anotasi AI CBR (tanpa memanggil API)."""
from __future__ import annotations

import json

from scripts.compare_ai_drafts import compare
from scripts.validate_ai_drafts import _norm, load_taxonomy, parse_drafts, validate_record


def _case(**kw) -> dict:
    base = {
        "case_id": "C-1",
        "klaster": "pph_badan",
        "amar_kategori_asal": "KABUL_SEBAGIAN",
        "pertimbangan_majelis": (
            "bahwa koreksi peredaran bruto tidak dapat dibuktikan oleh Terbanding "
            "karena rekonsiliasi bank menunjukkan jumlah yang sama dengan SPT."
        ),
        "pertimbangan_kosong": False,
    }
    base.update(kw)
    return base


def _rec(**kw) -> dict:
    base = {
        "case_id": "C-1",
        "jenis_koreksi": ["KOR_OMZET_EKUALISASI"],
        "fakta_kunci": ["FK_REKONSILIASI_BANK"],
        "bukti_penentu": ["BUKTI_REKONSILIASI_BANK"],
        "rasio_decidendi": "koreksi peredaran bruto tidak dapat dibuktikan oleh Terbanding",
        "argumen_menang": "koreksi peredaran bruto tidak dapat dibuktikan",
        "rezim_hukum": "AKTIF",
        "confidence": 0.9,
    }
    base.update(kw)
    return base


def test_parse_drafts_tolerates_preamble_and_fences(tmp_path):
    p = tmp_path / "batch.jsonl"
    p.write_text(
        "I'll read the files first.\n```json\n" + json.dumps(_rec()) + "\n```\n" + json.dumps(_rec(case_id="C-2")) + "\n",
        encoding="utf-8",
    )
    recs = parse_drafts(p)
    assert [r["case_id"] for r in recs] == ["C-1", "C-2"]


def test_validate_record_rules():
    tax = load_taxonomy()
    assert validate_record(_rec(), _case(), tax) == []

    assert any("tidak dikenal" in e for e in validate_record(_rec(jenis_koreksi=["KOR_X"]), _case(), tax))
    assert any("kode daun" in e for e in validate_record(_rec(jenis_koreksi=["KOR_OMZET"]), _case(), tax))
    assert any("bukan substring" in e for e in validate_record(_rec(rasio_decidendi="kalimat lain"), _case(), tax))
    assert any("argumen_menang wajib" in e for e in validate_record(_rec(argumen_menang=""), _case(), tax))

    # PERLU_VERIFIKASI boleh tanpa kutipan
    low = _rec(rasio_decidendi="", argumen_menang="", rezim_hukum="PERLU_VERIFIKASI", confidence=0.0)
    assert validate_record(low, _case(), tax) == []


def test_compare_agreement_and_disagreement():
    tax = load_taxonomy()
    cases = {"C-1": _case()}
    g = {"C-1": _rec()}
    d = {"C-1": _rec()}
    rep = compare(g, d, cases, tax)
    assert rep["kasus_dibandingkan"] == 1
    assert rep["auto_accept"] == 1
    assert rep["cohen_kappa_kor_utama"] in (None, 1.0)

    d2 = {"C-1": _rec(jenis_koreksi=["KOR_BIAYA_PROMOSI"], fakta_kunci=["FK_DAFTAR_NOMINATIF"])}
    rep2 = compare(g, d2, cases, tax)
    assert rep2["auto_accept"] == 0
    assert rep2["perlu_review"] == 1
    assert "jenis koreksi beda" in rep2["rows"][0]["alasan_review"]

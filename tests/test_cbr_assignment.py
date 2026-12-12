# -*- coding: utf-8 -*-
"""Unit test pembagian tugas + worksheet XLSX anotasi CBR (B4.2)."""
from __future__ import annotations

import json

from openpyxl import load_workbook

from scripts.build_cbr_assignment import (
    ANNOTATORS,
    COLUMNS,
    _taxonomy_lists,
    build_assignment,
    write_xlsx,
)
from scripts.validate_cbr_annotations import fleiss_kappa, read_annotation_file

ROOT_TAX = "config/cbr_taxonomy.json"


def _rows() -> list[dict]:
    klas = ["pph_badan", "pph_potput", "kup_gugatan", "ppn", "kepabeanan_cukai", "pbb"]
    out = []
    for k in klas:
        for i in range(10):
            out.append({
                "case_id": f"C-{k}-{i:02d}",
                "klaster": k,
                "amar_kategori_asal": ["TOLAK", "KABUL_SEBAGIAN", "KABUL_SELURUHNYA"][i % 3],
                "putusan_nomor": f"PUT/{k}/{i}",
                "jenis_pajak": "PPh",
                "tahun_pajak": 2020,
                "pokok_sengketa": "Koreksi peredaran bruto",
                "pertimbangan_majelis": "bahwa koreksi peredaran bruto tidak dapat dibuktikan.",
            })
    return out


def test_assignment_three_annotators_balanced():
    res = build_assignment(_rows())
    summary = res["summary"]
    assert summary["total_kasus_unik"] == 60
    assert len(summary["core_cases"]) == 6
    for person, nama in ANNOTATORS.items():
        assert summary["per_annotator"][nama] == 24
        assert summary["peran"][nama] == {"utama": 20, "kalibrasi": 4}
        assert len(res["rows"][person]) == 24

    # setiap kasus kalibrasi muncul di ketiga orang
    core_ids = set(summary["core_cases"].values())
    for cid in core_ids:
        holders = {p for p in ANNOTATORS if any(r["case_id"] == cid for r in res["rows"][p])}
        assert holders == set(ANNOTATORS)

    # gabungan unik = 60
    all_ids = {r["case_id"] for p in ANNOTATORS for r in res["rows"][p]}
    assert len(all_ids) == 60


def test_assignment_deterministic_and_roles():
    r1 = build_assignment(_rows())
    r2 = build_assignment(_rows())
    for p in ANNOTATORS:
        assert [r["case_id"] for r in r1["rows"][p]] == [r["case_id"] for r in r2["rows"][p]]
        for row in r1["rows"][p]:
            assert row["is_overlap"] == ("YA" if row["core"] else "TIDAK")
            assert row["peran"] in ("UTAMA", "KALIBRASI")


def test_xlsx_worksheet_has_dropdowns_and_is_readable(tmp_path):
    tax = json.loads(open(ROOT_TAX, encoding="utf-8").read())
    lists = _taxonomy_lists(tax)
    res = build_assignment(_rows())
    summary = res["summary"]
    rows = []
    by_id = {r["case_id"]: r for r in _rows()}
    for a in res["rows"]["A"]:
        src = by_id[a["case_id"]]
        row = {c: src.get(c, "") for c in COLUMNS[:8]}
        row.update({"peran": a["peran"], "is_overlap": a["is_overlap"], "status": "BELUM", "annotator": "Darrel"})
        rows.append(row)

    path = tmp_path / "worksheet_test.xlsx"
    write_xlsx(path, rows, "Darrel", lists, tax, summary)

    wb = load_workbook(path)
    assert wb.sheetnames == ["Anotasi", "Petunjuk", "Taksonomi", "Ringkasan"]
    ws = wb["Anotasi"]
    assert ws.freeze_panes == "K2"
    assert ws.protection.sheet is True
    assert len(ws.data_validations.dataValidation) >= 6
    assert [c.value for c in ws[1]][10] == "jenis_koreksi_1"

    # isi satu baris -> baca kembali, kolom split harus bergabung
    ws["K2"] = "KOR_OMZET_EKUALISASI"
    ws["L2"] = "KOR_BIAYA_PROMOSI"
    ws["N2"] = "FK_ADA_PEMBUKUAN"
    ws["S2"] = "koreksi peredaran bruto tidak dapat dibuktikan"
    ws["U2"] = "AKTIF"
    ws["W2"] = "SELESAI"
    wb.save(path)

    read = read_annotation_file(path)
    assert len(read) == len(rows)
    assert read[0]["jenis_koreksi"] == "KOR_OMZET_EKUALISASI;KOR_BIAYA_PROMOSI"
    assert read[0]["fakta_kunci"] == "FK_ADA_PEMBUKUAN"
    assert read[0]["status"] == "SELESAI"


def test_fleiss_kappa():
    perfect = [["A", "A", "A"], ["B", "B", "B"]]
    assert fleiss_kappa(perfect) == 1.0
    mixed = [["A", "A", "B"], ["B", "A", "A"], ["A", "B", "B"]]
    k = fleiss_kappa(mixed)
    assert k is not None and k < 1.0
    assert fleiss_kappa([]) is None

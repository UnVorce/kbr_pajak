# -*- coding: utf-8 -*-
"""B4.2 — Pembagian tugas anotasi CBR ke 3 orang + worksheet XLSX interaktif.

Anotator: Darrel (A), Fatih (B), Yoeke (C).
- 20 kasus unik per orang (2 klaster).
- 6 kasus kalibrasi (1 per klaster) dianotasi ketiganya -> 24 kasus/orang.

Output:
- assignment_{A,B,C}.csv          daftar tugas
- worksheet_{A,B,C}.csv           versi CSV (untuk validator/impor)
- worksheet_{nama}.xlsx           versi interaktif (dropdown, warna, proteksi)
- assignment_summary.json

Jalankan:
    python3 scripts/build_cbr_assignment.py [--force]
"""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path
from typing import Dict, List

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Protection, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.properties import PageSetupProperties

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
TAXONOMY = ROOT / "config" / "cbr_taxonomy.json"

ANNOTATORS = {"A": "Darrel", "B": "Fatih", "C": "Yoeke"}
KLASTER_TO_ANNOTATOR = {
    "pph_badan": "A", "pph_potput": "A",
    "kup_gugatan": "B", "ppn": "B",
    "kepabeanan_cukai": "C", "pbb": "C",
}
CORE_INDEX_PER_KLASTER = 2  # kasus ke-3 (0-based)

COLUMNS = [
    "case_id", "putusan_nomor", "klaster", "jenis_pajak", "tahun_pajak", "amar_kategori_asal",
    "pokok_sengketa", "pertimbangan_majelis", "peran", "is_overlap",
    "jenis_koreksi_1", "jenis_koreksi_2", "jenis_koreksi_3",
    "fakta_kunci_1", "fakta_kunci_2", "fakta_kunci_3",
    "bukti_penentu_1", "bukti_penentu_2",
    "rasio_decidendi", "argumen_menang", "rezim_hukum", "catatan", "status", "annotator", "reviewer",
]
ANNOTATION_COLS = COLUMNS[10:]  # K..Y
CONTEXT_COLS = COLUMNS[:8]
LONG_COLS = {"pokok_sengketa", "pertimbangan_majelis", "rasio_decidendi", "argumen_menang", "catatan"}

WIDTHS = {
    "case_id": 16, "putusan_nomor": 26, "klaster": 17, "jenis_pajak": 16, "tahun_pajak": 10,
    "amar_kategori_asal": 20, "pokok_sengketa": 55, "pertimbangan_majelis": 65,
    "peran": 12, "is_overlap": 10,
    "jenis_koreksi_1": 24, "jenis_koreksi_2": 24, "jenis_koreksi_3": 24,
    "fakta_kunci_1": 26, "fakta_kunci_2": 26, "fakta_kunci_3": 26,
    "bukti_penentu_1": 24, "bukti_penentu_2": 24,
    "rasio_decidendi": 60, "argumen_menang": 50, "rezim_hukum": 18,
    "catatan": 35, "status": 18, "annotator": 14, "reviewer": 14,
}

HEADER_NOTES = {
    "jenis_koreksi_1": "Pilih kode daun KOR (wajib). Kolom 2 & 3 opsional.",
    "jenis_koreksi_2": "Opsional. Gunakan bila ada 2–3 jenis koreksi.",
    "jenis_koreksi_3": "Opsional.",
    "fakta_kunci_1": "Pilih fakta kunci (wajib minimal 1).",
    "fakta_kunci_2": "Opsional.",
    "fakta_kunci_3": "Opsional.",
    "bukti_penentu_1": "Opsional. Alat bukti yang dipertimbangkan majelis.",
    "bukti_penentu_2": "Opsional.",
    "rasio_decidendi": "SALIN PERSIS 1–2 kalimat dari kolom pertimbangan_majelis (tanpa parafrase).",
    "argumen_menang": "Wajib bila amar KABUL_*: salin persis dari pertimbangan_majelis.",
    "rezim_hukum": "Pilih salah satu. PERLU_VERIFIKASI bila dasar hukum tidak pasti.",
    "status": "BELUM → SELESAI setelah terisi; PERLU_VERIFIKASI bila ragu.",
    "reviewer": "Diisi oleh peninjau (bukan anotator kasus ini).",
}

HEADER_FILL = PatternFill("solid", fgColor="3C051E")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=10)
CONTEXT_FILL = PatternFill("solid", fgColor="F2F2F2")
THIN = Side(style="thin", color="D0D0D0")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)


def build_assignment(rows: List[dict]) -> dict:
    by_klaster: Dict[str, List[dict]] = {}
    for r in rows:
        by_klaster.setdefault(r["klaster"], []).append(r)

    core: Dict[str, str] = {}
    per_person: Dict[str, List[dict]] = {k: [] for k in ANNOTATORS}
    core_ids = set()

    for klaster in sorted(by_klaster):
        kasus = sorted(by_klaster[klaster], key=lambda x: x["case_id"])
        if len(kasus) > CORE_INDEX_PER_KLASTER:
            core[klaster] = kasus[CORE_INDEX_PER_KLASTER]["case_id"]
            core_ids.add(core[klaster])

    for klaster in sorted(by_klaster):
        primary = KLASTER_TO_ANNOTATOR[klaster]
        kasus = sorted(by_klaster[klaster], key=lambda x: x["case_id"])
        for c in kasus:
            is_core = c["case_id"] in core_ids
            per_person[primary].append({
                "case_id": c["case_id"], "putusan_nomor": c.get("putusan_nomor"),
                "klaster": klaster, "amar_kategori_asal": c.get("amar_kategori_asal"),
                "annotator": primary, "nama": ANNOTATORS[primary],
                "peran": "UTAMA", "is_overlap": "YA" if is_core else "TIDAK",
                "core": is_core,
            })

    # Kasus kalibrasi milik orang lain
    for klaster, cid in core.items():
        owner = KLASTER_TO_ANNOTATOR[klaster]
        src = next(c for c in by_klaster[klaster] if c["case_id"] == cid)
        for person in ANNOTATORS:
            if person == owner:
                continue
            per_person[person].append({
                "case_id": cid, "putusan_nomor": src.get("putusan_nomor"),
                "klaster": klaster, "amar_kategori_asal": src.get("amar_kategori_asal"),
                "annotator": person, "nama": ANNOTATORS[person],
                "peran": "KALIBRASI", "is_overlap": "YA", "core": True,
            })

    for person in per_person:
        per_person[person].sort(key=lambda r: (r["klaster"], r["case_id"]))

    summary = {
        "annotators": ANNOTATORS,
        "total_kasus_unik": len(rows),
        "core_cases": core,
        "per_annotator": {ANNOTATORS[p]: len(per_person[p]) for p in ANNOTATORS},
        "peran": {ANNOTATORS[p]: {
            "utama": sum(1 for r in per_person[p] if r["peran"] == "UTAMA"),
            "kalibrasi": sum(1 for r in per_person[p] if r["peran"] == "KALIBRASI"),
        } for p in ANNOTATORS},
        "overlap_kasus": len(core_ids),
        "estimasi_jam": {ANNOTATORS[p]: [round(len(per_person[p]) * 0.33, 1), round(len(per_person[p]) * 0.67, 1)] for p in ANNOTATORS},
        "reviewer": "kolektif (Darrel, Fatih, Yoeke)",
    }
    return {"rows": per_person, "summary": summary}


def _worksheet_rows(master: List[dict], assigned: List[dict]) -> List[dict]:
    by_id = {r["case_id"]: r for r in master}
    out = []
    for a in assigned:
        src = by_id.get(a["case_id"], {})
        row = {c: src.get(c, "") for c in CONTEXT_COLS}
        row["peran"] = a["peran"]
        row["is_overlap"] = a["is_overlap"]
        for c in ANNOTATION_COLS:
            row[c] = ""
        row["status"] = "BELUM"
        row["annotator"] = a["nama"]
        out.append(row)
    return out


def _taxonomy_lists(tax: dict) -> dict:
    kor_items = tax["jenis_koreksi"]
    parents = {i["induk"] for i in kor_items if i.get("induk")}
    kor_leaf = [i["kode"] for i in kor_items if i["kode"] not in parents]
    return {
        "kor": kor_leaf,
        "kor_all": [i["kode"] for i in kor_items],
        "fk": [i["kode"] for i in tax["fakta_kunci"]],
        "bukti": [i["kode"] for i in tax["bukti_penentu"]],
        "rezim": tax["rezim_hukum"],
        "status": ["BELUM", "SELESAI", "PERLU_VERIFIKASI"],
        "nama": list(ANNOTATORS.values()),
    }


def _style_header(ws, ncols: int) -> None:
    for c in range(1, ncols + 1):
        cell = ws.cell(row=1, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(wrap_text=True, vertical="center", horizontal="center")
    ws.row_dimensions[1].height = 44


def _write_taxonomy_sheet(wb: Workbook, tax: dict, lists: dict) -> None:
    ws = wb.create_sheet("Taksonomi")
    ws.append(["kategori", "kode", "label", "induk"])
    for key, label in (("jenis_koreksi", "KOR"), ("fakta_kunci", "FK"), ("bukti_penentu", "BUKTI")):
        for item in tax[key]:
            ws.append([label, item["kode"], item["label"], item.get("induk") or ""])
    for r in ws.iter_rows(min_row=1, max_row=ws.max_row, max_col=4):
        for cell in r:
            cell.alignment = Alignment(vertical="top", wrap_text=True)
    for c, w in zip("ABCD", (14, 30, 70, 18)):
        ws.column_dimensions[c].width = w
    for c in range(1, 5):
        cell = ws.cell(row=1, column=c)
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
    ws.freeze_panes = "A2"

    # Kolom bantu (F..K) untuk data validation
    cols = [
        ("F", "KOR_LEAF", lists["kor"]),
        ("G", "FK", lists["fk"]),
        ("H", "BUKTI", lists["bukti"]),
        ("I", "REZIM", lists["rezim"]),
        ("J", "STATUS", lists["status"]),
        ("K", "NAMA", lists["nama"]),
    ]
    for col, title, values in cols:
        ws[f"{col}1"] = title
        ws[f"{col}1"].fill = HEADER_FILL
        ws[f"{col}1"].font = HEADER_FONT
        for i, v in enumerate(values, start=2):
            ws[f"{col}{i}"] = v
        ws.column_dimensions[col].width = 28 if title == "KOR_LEAF" else 22


def _add_validations(ws, lists: dict, max_row: int) -> None:
    def dv(formula: str, title: str, prompt: str) -> DataValidation:
        d = DataValidation(type="list", formula1=formula, allow_blank=True, showDropDown=False)
        d.errorTitle = "Nilai tidak valid"
        d.error = "Pilih nilai dari daftar."
        d.promptTitle = title
        d.prompt = prompt
        d.showErrorMessage = True
        d.showInputMessage = True
        ws.add_data_validation(d)
        return d

    kor_range = f"=Taksonomi!$F$2:$F${1 + len(lists['kor'])}"
    fk_range = f"=Taksonomi!$G$2:$G${1 + len(lists['fk'])}"
    bukti_range = f"=Taksonomi!$H$2:$H${1 + len(lists['bukti'])}"
    rezim_range = f"=Taksonomi!$I$2:$I${1 + len(lists['rezim'])}"
    status_range = f"=Taksonomi!$J$2:$J${1 + len(lists['status'])}"
    nama_range = f"=Taksonomi!$K$2:$K${1 + len(lists['nama'])}"

    d_kor = dv(kor_range, "Jenis koreksi", "Pilih kode daun KOR.")
    d_fk = dv(fk_range, "Fakta kunci", "Pilih fakta kunci.")
    d_bukti = dv(bukti_range, "Bukti penentu", "Pilih alat bukti.")
    d_rezim = dv(rezim_range, "Rezim hukum", "Pilih status keberlakuan.")
    d_status = dv(status_range, "Status", "BELUM / SELESAI / PERLU_VERIFIKASI.")
    d_nama = dv(nama_range, "Nama", "Pilih nama.")

    for row in range(2, max_row + 1):
        for col in ("K", "L", "M"):
            d_kor.add(ws[f"{col}{row}"])
        for col in ("N", "O", "P"):
            d_fk.add(ws[f"{col}{row}"])
        for col in ("Q", "R"):
            d_bukti.add(ws[f"{col}{row}"])
        d_rezim.add(ws[f"U{row}"])
        d_status.add(ws[f"W{row}"])
        d_nama.add(ws[f"X{row}"])


def _write_annotation_sheet(wb: Workbook, rows: List[dict], nama: str, lists: dict, tax: dict) -> None:
    ws = wb.active
    ws.title = "Anotasi"
    ws.append(COLUMNS)
    for row in rows:
        ws.append([row.get(c, "") for c in COLUMNS])

    ncols = len(COLUMNS)
    nrows = len(rows) + 1
    _style_header(ws, ncols)

    for c, col in enumerate(COLUMNS, start=1):
        letter = get_column_letter(c)
        ws.column_dimensions[letter].width = WIDTHS.get(col, 16)
        if col in HEADER_NOTES:
            ws.cell(row=1, column=c).comment = Comment(HEADER_NOTES[col], "KBR")

    for r in range(2, nrows + 1):
        ws.row_dimensions[r].height = 78
        for c, col in enumerate(COLUMNS, start=1):
            cell = ws.cell(row=r, column=c)
            cell.border = BORDER
            cell.alignment = Alignment(
                vertical="top", wrap_text=col in LONG_COLS or col in ("pokok_sengketa", "pertimbangan_majelis")
            )
            if col in CONTEXT_COLS:
                cell.fill = CONTEXT_FILL
                cell.protection = Protection(locked=True)
            else:
                cell.protection = Protection(locked=False)
        ws.row_dimensions[r].height = 110 if r <= 6 else 90

    ws.freeze_panes = "K2"
    ws.auto_filter.ref = f"A1:{get_column_letter(ncols)}{nrows}"
    ws.sheet_view.zoomScale = 80
    ws.print_title_rows = "1:1"
    ws.page_setup.orientation = "landscape"
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)

    _add_validations(ws, lists, max_row=200)

    yellow = PatternFill("solid", fgColor="FFF2CC")
    green = PatternFill("solid", fgColor="E2EFDA")
    orange = PatternFill("solid", fgColor="FCE4D6")
    full = f"A2:{get_column_letter(ncols)}200"
    ws.conditional_formatting.add(full, FormulaRule(formula=['$W2="SELESAI"'], fill=green, stopIfTrue=True))
    ws.conditional_formatting.add(full, FormulaRule(formula=['$W2="PERLU_VERIFIKASI"'], fill=orange, stopIfTrue=True))
    ws.conditional_formatting.add(full, FormulaRule(formula=['$J2="YA"'], fill=yellow))

    ws.protection.sheet = True
    ws.protection.selectLockedCells = False
    ws.protection.selectUnlockedCells = False
    ws.protection.formatCells = False
    ws.protection.sort = False
    ws.protection.autoFilter = False


def _write_help_sheet(wb: Workbook, nama: str, summary: dict) -> None:
    ws = wb.create_sheet("Petunjuk")
    ws.sheet_view.showGridLines = False
    ws.column_dimensions["A"].width = 4
    ws.column_dimensions["B"].width = 110

    lines = [
        ("h1", f"PETUNJUK ANOTASI CBR — {nama}"),
        ("p", f"Total kasus Anda: {summary['per_annotator'][nama]} "
              f"({summary['peran'][nama]['utama']} utama + {summary['peran'][nama]['kalibrasi']} kalibrasi)."),
        ("p", "Isi HANYA kolom K–Y pada sheet 'Anotasi'. Kolom A–J berwarna abu-abu dan terkunci."),
        ("p", "1. Baca 'pokok_sengketa' lalu 'pertimbangan_majelis'."),
        ("p", "2. Pilih jenis_koreksi_1 (wajib) dari dropdown; _2 dan _3 bila perlu."),
        ("p", "3. Pilih fakta_kunci_1 (wajib); _2/_3 opsional."),
        ("p", "4. Salin PERSIS 1–2 kalimat ke 'rasio_decidendi' (bukan parafrase)."),
        ("p", "5. Bila amar KABUL_*: isi 'argumen_menang' dengan kutipan persis."),
        ("p", "6. Pilih bukti_penentu (opsional) dan rezim_hukum."),
        ("p", "7. Isi catatan bila ragu/teks OCR rusak."),
        ("p", "8. Ubah status menjadi SELESAI (atau PERLU_VERIFIKASI)."),
        ("p", "9. reviewer diisi oleh peninjau, bukan oleh Anda."),
        ("p", ""),
        ("h2", "Aturan penting"),
        ("p", "• Jangan menambah/mengubah kolom, jangan mengubah teks konteks."),
        ("p", "• Jangan memakai kode di luar dropdown."),
        ("p", "• Jangan memparafrase rasio/argumen — validator menolak."),
        ("p", "• Baris is_overlap = YA juga dikerjakan rekan lain (untuk κ)."),
        ("p", ""),
        ("h2", "Setelah selesai"),
        ("p", "Simpan file ini, lalu jalankan validator:"),
        ("p", "  python3 scripts/validate_cbr_annotations.py --csv <file>.xlsx"),
        ("p", ""),
        ("h2", "Enam kasus kalibrasi (dikerjakan bertiga)"),
    ]
    for klaster, cid in summary["core_cases"].items():
        lines.append(("p", f"  • {klaster}: {cid}"))

    r = 1
    for kind, text in lines:
        cell = ws.cell(row=r, column=2, value=text)
        if kind == "h1":
            cell.font = Font(bold=True, size=16, color="3C051E")
            ws.row_dimensions[r].height = 26
        elif kind == "h2":
            cell.font = Font(bold=True, size=12, color="5A0334")
            ws.row_dimensions[r].height = 22
        else:
            cell.font = Font(size=10)
            cell.alignment = Alignment(wrap_text=True, vertical="top")
        r += 1


def _write_summary_sheet(wb: Workbook) -> None:
    ws = wb.create_sheet("Ringkasan")
    ws.sheet_view.showGridLines = False
    ws["A1"] = "Progres Anotasi"
    ws["A1"].font = Font(bold=True, size=14, color="3C051E")
    rows = [
        ("Total baris", '=COUNTA(Anotasi!A2:A500)'),
        ("Selesai", '=COUNTIF(Anotasi!W2:W500,"SELESAI")'),
        ("Belum", '=COUNTIF(Anotasi!W2:W500,"BELUM")'),
        ("Perlu verifikasi", '=COUNTIF(Anotasi!W2:W500,"PERLU_VERIFIKASI")'),
        ("Kasus kalibrasi (YA)", '=COUNTIF(Anotasi!J2:J500,"YA")'),
    ]
    r = 3
    for label, formula in rows:
        ws[f"A{r}"] = label
        ws[f"B{r}"] = formula
        r += 1
    ws["A9"] = "Persentase selesai"
    ws["B9"] = '=IFERROR(COUNTIF(Anotasi!W2:W500,"SELESAI")/COUNTA(Anotasi!A2:A500),0)'
    ws["B9"].number_format = "0.0%"
    for c in ("A", "B"):
        for rr in range(3, 10):
            ws[f"{c}{rr}"].font = Font(size=10)
            ws[f"{c}{rr}"].border = BORDER
    ws.column_dimensions["A"].width = 26
    ws.column_dimensions["B"].width = 14


def write_xlsx(path: Path, rows: List[dict], nama: str, lists: dict, tax: dict, summary: dict) -> None:
    wb = Workbook()
    _write_annotation_sheet(wb, rows, nama, lists, tax)
    _write_help_sheet(wb, nama, summary)
    _write_taxonomy_sheet(wb, tax, lists)
    _write_summary_sheet(wb)
    wb.save(path)


def _already_filled(path: Path) -> bool:
    if not path.exists():
        return False
    if path.suffix == ".xlsx":
        try:
            from openpyxl import load_workbook
            wb = load_workbook(path, read_only=True, data_only=True)
            ws = wb["Anotasi"] if "Anotasi" in wb.sheetnames else wb.active
            header = [c.value for c in next(ws.iter_rows(min_row=1, max_row=1))]
            idx = {h: i for i, h in enumerate(header) if h}
            for row in ws.iter_rows(min_row=2, values_only=True):
                if (row[idx.get("jenis_koreksi_1", 10)] or "") or (row[idx.get("rasio_decidendi", 18)] or ""):
                    return True
            return False
        except Exception:
            return False
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            if (row.get("jenis_koreksi_1") or "").strip() or (row.get("rasio_decidendi") or "").strip():
                return True
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description="Pembagian tugas anotasi CBR (3 orang) + XLSX interaktif")
    ap.add_argument("--force", action="store_true", help="timpa worksheet walau sudah terisi")
    args = ap.parse_args()

    with WORKSHEET.open("r", encoding="utf-8-sig", newline="") as f:
        master = list(csv.DictReader(f))
    tax = json.loads(TAXONOMY.read_text(encoding="utf-8"))
    lists = _taxonomy_lists(tax)

    result = build_assignment(master)
    summary = result["summary"]

    ANN_DIR.mkdir(parents=True, exist_ok=True)
    assign_fields = ["case_id", "putusan_nomor", "klaster", "amar_kategori_asal",
                     "annotator", "nama", "peran", "is_overlap"]
    for person, nama in ANNOTATORS.items():
        rows = _worksheet_rows(master, result["rows"][person])

        ws_csv = ANN_DIR / f"worksheet_{person}.csv"
        if not (_already_filled(ws_csv) and not args.force):
            with ws_csv.open("w", encoding="utf-8-sig", newline="") as f:
                w = csv.DictWriter(f, fieldnames=COLUMNS)
                w.writeheader()
                w.writerows([{c: r.get(c, "") for c in COLUMNS} for r in rows])
            print(f"[OK] {ws_csv.name}: {len(rows)} baris")

        assign_csv = ANN_DIR / f"assignment_{person}.csv"
        with assign_csv.open("w", encoding="utf-8-sig", newline="") as f:
            w = csv.DictWriter(f, fieldnames=assign_fields)
            w.writeheader()
            w.writerows([{k: r.get(k) for k in assign_fields} for r in result["rows"][person]])

        xlsx = ANN_DIR / f"worksheet_{nama.lower()}.xlsx"
        if _already_filled(xlsx) and not args.force:
            print(f"[SKIP] {xlsx.name} sudah berisi anotasi; gunakan --force untuk menimpa.")
        else:
            write_xlsx(xlsx, rows, nama, lists, tax, summary)
            print(f"[OK] {xlsx.name}: {len(rows)} baris + dropdown")

    summary = summary | {"files": {
        ANNOTATORS[p]: {"csv": f"worksheet_{p}.csv", "xlsx": f"worksheet_{ANNOTATORS[p].lower()}.xlsx"} for p in ANNOTATORS
    }}
    (ANN_DIR / "assignment_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

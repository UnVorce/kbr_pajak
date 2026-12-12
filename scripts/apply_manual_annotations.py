# -*- coding: utf-8 -*-
"""Terapkan keputusan review manual ke ai_review_queue.csv.

    python3 scripts/apply_manual_annotations.py

Kutipan diambil langsung dari `pertimbangan_majelis` korpus (setelah ingest PDF)
agar dijamin substring persis. Script idempoten.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.compare_ai_drafts import _load  # noqa: E402

JURIS = ROOT / "data" / "jurisprudence"
QUEUE = JURIS / "annotations" / "ai_review_queue.csv"
DRAFTS = JURIS / "annotations" / "ai_drafts"

# Kasus yang diputuskan memakai draf provider tertentu.
PROVIDER_CHOICES = {
    "PP-PUT-20158": "deepseek",
    "PP-PUT-26018": "gemini",
    "PP-PUT-26019": "deepseek",
    "PP-PUT-28784": "gemini",
    "PP-PUT-28785": "gemini",
    "PP-PUT-35251": "deepseek",
    "PP-PUT-36518": "gemini",
    "PP-PUT-36783": "gemini",
    "PP-PUT-36792": "gemini",
    "PP-PUT-37254": "gemini",
    "PP-PUT-37255": "gemini",
    "PP-PUT-37256": "gemini",
    "PP-PUT-37257": "gemini",
    "PP-PUT-37258": "gemini",
    "PP-PUT-37259": "gemini",
    "PP-PUT-37432": "deepseek",
}

# Kasus yang ditolak reviewer: tidak masuk annotations_v1.json.
REJECTED = {
    "PP-PUT-35173",
    "PP-PUT-35197",
    "PP-PUT-35496",
    "PP-PUT-36616",
    "PP-PUT-36617",
    "PP-PUT-36814",
    "PP-PUT-37406",
}

KEPUTUSAN = {
    "PP-PUT-10487": {
        "keputusan_kor": "KOR_METODE_NORMA_PEMBUKUAN;KOR_BIAYA_TIDAK_TERBUKTI",
        "keputusan_fk": "FK_PEMBUKUAN_TIDAK_LENGKAP",
        "keputusan_bukti": "BUKTI_PEMBUKUAN",
        "quotes": {
            "keputusan_rasio": (
                "Pemohon Banding hanya menyampaikan data berupa Buku besar/catatan",
                "dapat dikurangkan dari penghasilan bruto",
            ),
            "keputusan_argumen": (
                "dari koreksi Terbanding sebesar Rp.2.445.459.098,00, koreksi sebesar",
                "tidak dapat dipertahankan.",
            ),
        },
        "rezim_hukum": "DIUBAH",
        "catatan": (
            "PDF asli diingest. Isu utama: WP OP wajib pembukuan karena peredaran "
            "bruto > Rp600 juta; biaya tidak terbukti sehingga penghasilan bruto "
            "dianggap penghasilan neto. Norma tidak berlaku."
        ),
        "reviewer": "Fatih",
    },
    "PP-PUT-13147": {
        "keputusan_kor": "KOR_PENDAPATAN_LAIN",
        "keputusan_fk": "FK_TRANSFER_BUKTI;FK_ASET_TERCATAT_PIHAK_LAIN",
        "keputusan_bukti": "BUKTI_LAIN",
        "quotes": {
            "keputusan_rasio": (
                "bahwa dalam transaksi pembelian tanah sesuai AJB No 172/2009",
                "PT. Sintong abadi",
            ),
            "keputusan_argumen": (
                "Yang melakukan pembayaran atas transaksi tanah sesuai AJB No. 172/2009",
                "tanggal 13 April 2009",
            ),
        },
        "rezim_hukum": "DIUBAH",
        "catatan": (
            "PDF asli diingest. Tanah dibeli/dibiayai PT Sintong Abadi; WP OP hanya "
            "dipinjam nama. Pembukuan yang ada milik PT, bukan WP, sehingga "
            "FK_ADA_PEMBUKUAN tidak dipakai."
        ),
        "reviewer": "Fatih",
    },
    "PP-PUT-34479": {
        "keputusan_kor": "KOR_PBB_NJOP",
        "keputusan_fk": "FK_SURAT_KEPUTUSAN",
        "keputusan_bukti": "BUKTI_LAIN",
        "quotes": {
            "keputusan_rasio": (
                "dengan tidak sebandingnya data pembanding sebagai bahan analisa",
                "tidak sesuai dengan ketentuan",
            ),
            "keputusan_argumen": (
                "Majelis berkesimpulan Nilai Jual Obyek Pajak untuk Bumi",
                "sebesar Rp3.100.000,00 per m2",
            ),
        },
        "rezim_hukum": "AKTIF",
        "catatan": (
            "PDF asli diingest. Data pembanding Terbanding dinilai tidak sejenis/"
            "sebanding dan kenaikan NJOP setiap tahun tanpa dasar; bumi diturunkan "
            "ke Rp4.100/m2, bangunan tetap Rp3.100.000/m2."
        ),
        "reviewer": "Fatih",
    },
    "PP-PUT-37374": {
        "keputusan_kor": "KOR_PPN_KELUARAN",
        "keputusan_fk": "FK_SURAT_KEPUTUSAN",
        "keputusan_bukti": "BUKTI_LAIN",
        "quotes": {
            "keputusan_rasio": (
                "Oleh karenanya koreksi Terbanding atas Reklas DPP Penyerahan yang PPN-nya tidak dipungut",
                "tetap dipertahankan",
            ),
        },
        "keputusan_argumen": "",
        "rezim_hukum": "DIUBAH",
        "catatan": (
            "PDF asli diingest. Selisih BKP yang dikirim vs diterima (BC 4.0) membuat "
            "reklas DPP menjadi PPN yang harus dipungut sendiri tetap dipertahankan; "
            "banding ditolak."
        ),
        "reviewer": "Fatih",
    },
    "PP-PUT-37375": {
        "keputusan_kor": "KOR_PPN_KELUARAN",
        "keputusan_fk": "FK_SURAT_KEPUTUSAN",
        "keputusan_bukti": "BUKTI_LAIN",
        "quotes": {
            "keputusan_rasio": (
                "Oleh karenanya koreksi Terbanding atas Reklas DPP Penyerahan yang PPN-nya tidak dipungut",
                "tetap dipertahankan",
            ),
        },
        "keputusan_argumen": "",
        "rezim_hukum": "DIUBAH",
        "catatan": (
            "PDF asli diingest. Selisih BKP yang dikirim vs diterima (BC 4.0) membuat "
            "reklas DPP menjadi PPN yang harus dipungut sendiri tetap dipertahankan; "
            "banding ditolak."
        ),
        "reviewer": "Fatih",
    },
    "PP-PUT-37376": {
        "keputusan_kor": "KOR_PPN_KELUARAN",
        "keputusan_fk": "FK_SURAT_KEPUTUSAN",
        "keputusan_bukti": "BUKTI_LAIN",
        "quotes": {
            "keputusan_rasio": (
                "Oleh karenanya koreksi Terbanding atas Reklas DPP Penyerahan yang PPN-nya tidak dipungut",
                "tetap dipertahankan",
            ),
        },
        "keputusan_argumen": "",
        "rezim_hukum": "DIUBAH",
        "catatan": (
            "PDF asli diingest. Selisih BKP yang dikirim vs diterima (BC 4.0) membuat "
            "reklas DPP menjadi PPN yang harus dipungut sendiri tetap dipertahankan; "
            "banding ditolak."
        ),
        "reviewer": "Fatih",
    },
    "PP-PUT-37378": {
        "keputusan_kor": "KOR_PPN_KELUARAN;KOR_PPN_MASUKAN",
        "keputusan_fk": "FK_FAKTUR_PAJAK;FK_SURAT_KEPUTUSAN",
        "keputusan_bukti": "BUKTI_FAKTUR;BUKTI_LAIN",
        "quotes": {
            "keputusan_rasio": (
                "bahwa berdasarkan perjanjian Pemohon Banding dengan Suez Environment",
                "besarnya fee baru dapat dihitung setelah tahun buku 2008 berakhir",
            ),
            "keputusan_argumen": (
                "Koreksi yang tidak dapat dipertahankan",
                "Rp 343.501.559,00",
            ),
        },
        "rezim_hukum": "DIUBAH",
        "catatan": (
            "PDF asli diingest. PPN Keluaran: fee baru dapat dihitung setelah tahun buku, "
            "tagihan September 2008 diterima; DPP turun. PPN Masukan sewa mobil tetap "
            "dikoreksi karena tidak terbukti terkait 3M."
        ),
        "reviewer": "Fatih",
    },
    "PP-PUT-37441": {
        "keputusan_kor": "KOR_PPN_MASUKAN",
        "keputusan_fk": "FK_FAKTUR_PAJAK;FK_SURAT_KEPUTUSAN",
        "keputusan_bukti": "BUKTI_FAKTUR;BUKTI_LAIN",
        "quotes": {
            "keputusan_rasio": (
                "bahwa mengingat atas koreksi Pajak Masukan dapat ditelusuri arus uang",
                "tidak dapat dipertahankan",
            ),
            "keputusan_argumen": (
                "bahwa berdasarkan pemeriksaan dalam persidangan, Majelis berkesimpulan untuk mengabulkan sebagian",
                "Pemohon Banding",
            ),
        },
        "rezim_hukum": "DIUBAH",
        "catatan": (
            "PDF asli diingest. Koreksi PPN Masukan Rp8.345.470 tidak dapat dipertahankan "
            "karena arus uang/barang terbukti; koreksi kompensasi Rp195.309.013 tetap."
        ),
        "reviewer": "Fatih",
    },
    "PP-PUT-37510": {
        "keputusan_kor": "KOR_NILAI_PABEAN",
        "keputusan_fk": "FK_SURAT_KEPUTUSAN",
        "keputusan_bukti": "BUKTI_LAIN",
        "quotes": {
            "keputusan_rasio": (
                "bahwa menurut Majelis karena barang impor telah dilengkapi",
                "mempunyai hak untuk mendapat preferensi tarif bea masuk",
            ),
            "keputusan_argumen": (
                "pos tarif 6402.99.90 (pos 1-4",
                "pembebanan bea masuk 15% (ACFTA)",
            ),
        },
        "rezim_hukum": "DIUBAH",
        "catatan": (
            "PDF asli diingest. Form E sah sehingga preferensi ACFTA diberikan; pos 5 "
            "diklasifikasikan ke 6401.99.90 dengan BM 5%. Tagihan turun dari Rp50.660.000 "
            "menjadi Rp1.040.000."
        ),
        "reviewer": "Fatih",
    },
}


def _slice(text: str, start: str, end: str) -> str:
    i = text.find(start)
    if i < 0:
        raise SystemExit(f"awal kutipan tidak ditemukan: {start!r}")
    j = text.find(end, i + len(start))
    if j < 0:
        raise SystemExit(f"akhir kutipan tidak ditemukan: {end!r}")
    return text[i : j + len(end)]


def main() -> int:
    with QUEUE.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fields = list(reader.fieldnames or [])
    if "keputusan_bukti" not in fields:
        fields.insert(fields.index("keputusan_fk") + 1, "keputusan_bukti")

    gemini = _load(DRAFTS / "gemini")
    deepseek = _load(DRAFTS / "deepseek")

    updated = []
    rejected = []
    for row in rows:
        cid = (row.get("case_id") or "").strip()
        if cid in REJECTED:
            for col in ("keputusan_kor", "keputusan_fk", "keputusan_bukti",
                        "keputusan_rasio", "keputusan_argumen", "rezim_hukum"):
                row[col] = ""
            row["catatan"] = "Ditolak reviewer — tidak masuk annotations_v1.json."
            row["reviewer"] = "Fatih"
            row["status_review"] = "REJECT"
            rejected.append(cid)
            for col in fields:
                row.setdefault(col, "")
            continue

        spec = KEPUTUSAN.get(cid)
        if cid in PROVIDER_CHOICES:
            provider = PROVIDER_CHOICES[cid]
            rec = (gemini if provider == "gemini" else deepseek).get(cid)
            if not rec:
                raise SystemExit(f"draf {provider} tidak ditemukan untuk {cid}")
            spec = {
                "keputusan_kor": ";".join(rec.get("jenis_koreksi") or []),
                "keputusan_fk": ";".join(rec.get("fakta_kunci") or []),
                "keputusan_bukti": ";".join(rec.get("bukti_penentu") or []),
                "keputusan_rasio": rec.get("rasio_decidendi") or "",
                "keputusan_argumen": rec.get("argumen_menang") or "",
                "rezim_hukum": rec.get("rezim_hukum") or "",
                "catatan": f"Dipakai draf {provider.capitalize()} pilihan reviewer.",
                "reviewer": "Fatih",
            }
        if spec:
            if "quotes" in spec:
                pert = json.loads((JURIS / f"{cid}.json").read_text(encoding="utf-8"))[
                    "pertimbangan_majelis"
                ]
                for col, (start, end) in spec["quotes"].items():
                    row[col] = _slice(pert, start, end)
                for col in ("keputusan_rasio", "keputusan_argumen"):
                    if col in spec and col not in spec["quotes"]:
                        row[col] = spec[col]
            else:
                row["keputusan_rasio"] = spec.get("keputusan_rasio", "")
                row["keputusan_argumen"] = spec.get("keputusan_argumen", "")
            for col in ("keputusan_kor", "keputusan_fk", "keputusan_bukti",
                        "rezim_hukum", "catatan", "reviewer"):
                row[col] = spec[col]
            row["status_review"] = "APPROVED"
            updated.append(cid)
        for col in fields:
            row.setdefault(col, "")

    with QUEUE.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    print(json.dumps({"queue": str(QUEUE), "approved": updated, "rejected": rejected},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

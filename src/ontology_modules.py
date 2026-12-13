# -*- coding: utf-8 -*-
"""Arsitektur Ontologi Modular (Core + 6 Domain Modules) & Entity-Centric TBox.

Modul:
1. kbr_core.owl: Taxonomi inti WP, Entitas/Transaksi Pajak, Regulasi/MK/SEMA, ParameterFiskal, Properti & Aksioma SROIQ(D)
2. mod_pph_op_21.owl: PPh OP, PPh 21/TER/DTP, NPPN, Biaya Jabatan, Komparasi, Rekonsiliasi, Pesangon/Pensiun
3. mod_pph_badan_fiskal.owl: PPh Badan, 31E, BUT, Koreksi Fiskal, Penyusutan, DER, Rugi 5 Thn, Kredit 22/23/24/25, TP Doc, Pillar Two, PP 55/PP 20
4. mod_pph_potput_khusus.owl: PPh 22, 23, 26/P3B, 15, PPh Final 4(2) & Sektor Khusus (DHE, Konstruksi, Kripto, P2P, Saham, Obligasi, Migas)
5. mod_ppn_ppnbm.owl: PPN Lengkap (12% Mewah, Nilai Lain 11/12, Ekspor 0%, KMS, Besaran Tertentu, KBL DTP, PK-PM, Faktur Pajak) & PPnBM
6. mod_pbb_pusat_daerah.owl: PBB Pusat (PBB-P3L) & Pajak Daerah HKPD Lengkap (UU 1/2022 & 390 Pemda)
7. mod_kup_risiko.owl: KUP Denda Tetap, Sanksi Bunga Dinamis, Kenaikan, & Pola Risiko RP-01..RP-10
"""
from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

from owlready2 import (
    AllDifferent,
    AllDisjoint,
    AsymmetricProperty,
    ConstrainedDatatype,
    DataProperty,
    FunctionalProperty,
    IrreflexiveProperty,
    Not,
    ObjectProperty,
    OneOf,
    Or,
    PropertyChain,
    Thing,
    TransitiveProperty,
    World,
    owl,
)

try:
    from .ontology_catalog import (
        CORE_RULE_SPECS,
        DOMAIN_MODULES,
        FISCAL_PARAM_SPECS,
        RISK_PATTERN_SPECS,
    )
    from .ontology_swrl_rules import MODULE_RULE_BUILDERS
except ImportError:
    from ontology_catalog import (
        CORE_RULE_SPECS,
        DOMAIN_MODULES,
        FISCAL_PARAM_SPECS,
        RISK_PATTERN_SPECS,
    )
    from ontology_swrl_rules import MODULE_RULE_BUILDERS


BASE_IRI = "http://www.semanticweb.org/ontology/kbr_pajak#"
CORE_IRI = "http://www.semanticweb.org/ontology/kbr_pajak/modules/kbr_core.owl"
MODULE_IRI_TEMPLATE = "http://www.semanticweb.org/ontology/kbr_pajak/modules/{mod_name}.owl"

ROOT_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = ROOT_DIR / "knowledge_json"
LEGAL_RULES_PATH = KNOWLEDGE_DIR / "rules" / "legal_rules.jsonl"
PUTUSAN_MK_DIR = KNOWLEDGE_DIR / "putusan_mk"
SEMA_TUN_DIR = KNOWLEDGE_DIR / "sema_tun"

SEMA_IDS_MAPPED = [
    "SEMA-2012-7-TUN-6-8",
    "SEMA-2014-4-TUN-7-1",
    "SEMA-2014-4-TUN-8-2",
    "SEMA-2019-2-TUN-5",
    "SEMA-2020-10-TUN-4",
    "SEMA-2022-1-TUN-3",
    "SEMA-2022-1-TUN-4",
    "SEMA-2023-3-TUN-4",
    "SEMA-2024-2-TUN-1",
    "SEMA-2024-2-TUN-3",
    "SEMA-2024-2-TUN-4",
    "SEMA-2024-2-TUN-5",
    "SEMA-2025-1-TUN-4",
    "SEMA-2025-1-TUN-5",
]

REGULASI_META: Dict[str, Tuple[str, str]] = {
    "UU-1983-6": ("UndangUndang", "UU Nomor 6 Tahun 1983 s.t.d.t.d. UU HPP (Ketentuan Umum dan Tata Cara Perpajakan)"),
    "UU-1983-7": ("UndangUndang", "UU Nomor 7 Tahun 1983 s.t.d.t.d. UU HPP (Pajak Penghasilan)"),
    "UU-1983-8": ("UndangUndang", "UU Nomor 8 Tahun 1983 s.t.d.t.d. UU HPP (PPN dan PPnBM)"),
    "UU-1985-12": ("UndangUndang", "UU Nomor 12 Tahun 1985 jo. UU 12/1994 (Pajak Bumi dan Bangunan P3L)"),
    "UU-2021-7": ("UndangUndang", "UU Nomor 7 Tahun 2021 (Harmonisasi Peraturan Perpajakan)"),
    "UU-2022-1": ("UndangUndang", "UU Nomor 1 Tahun 2022 (Hubungan Keuangan antara Pemerintah Pusat dan Pemerintahan Daerah)"),
    "PP-1994-41": ("PeraturanPemerintah", "PP Nomor 41 Tahun 1994 jo. PP 14/1997 (PPh Transaksi Penjualan Saham di Bursa Efek)"),
    "PP-2000-131": ("PeraturanPemerintah", "PP Nomor 131 Tahun 2000 jo. PP 123/2015 (PPh Bunga Deposito dan Tabungan)"),
    "PP-2000-132": ("PeraturanPemerintah", "PP Nomor 132 Tahun 2000 (PPh Hadiah Undian)"),
    "PP-2002-25": ("PeraturanPemerintah", "PP Nomor 25 Tahun 2002 (Besaran NJKP PBB)"),
    "PP-2008-51": ("PeraturanPemerintah", "PP Nomor 51 Tahun 2008 jo. PP 9/2022 (PPh Usaha Jasa Konstruksi)"),
    "PP-2009-15": ("PeraturanPemerintah", "PP Nomor 15 Tahun 2009 (PPh Bunga Simpanan Anggota Koperasi)"),
    "PP-2009-68": ("PeraturanPemerintah", "PP Nomor 68 Tahun 2009 (PPh 21 Uang Pesangon & Manfaat Pensiun Sekaligus)"),
    "PP-2016-34": ("PeraturanPemerintah", "PP Nomor 34 Tahun 2016 (PPh Pengalihan Hak atas Tanah dan/atau Bangunan)"),
    "PP-2017-34": ("PeraturanPemerintah", "PP Nomor 34 Tahun 2017 (PPh Persewaan Tanah dan/atau Bangunan)"),
    "PP-2019-73": ("PeraturanPemerintah", "PP Nomor 73 Tahun 2019 jo. PP 74/2021 (PPnBM Kendaraan Bermotor)"),
    "PP-2019-78": ("PeraturanPemerintah", "PP Nomor 78 Tahun 2019 (Fasilitas Tax Allowance)"),
    "PP-2020-61": ("PeraturanPemerintah", "PP Nomor 61 Tahun 2020 (Kelompok Barang Mewah Non-Kendaraan Kena PPnBM)"),
    "PP-2021-91": ("PeraturanPemerintah", "PP Nomor 91 Tahun 2021 (PPh Bunga Obligasi WP DN & BUT)"),
    "PP-2021-93": ("PeraturanPemerintah", "PP Nomor 93 Tahun 2021 (PPh Pengalihan Participating Interest Hulu Migas)"),
    "PP-2022-9": ("PeraturanPemerintah", "PP Nomor 9 Tahun 2022 (Perubahan Kedua PP 51/2008 Tarif Jasa Konstruksi)"),
    "PP-2022-49": ("PeraturanPemerintah", "PP Nomor 49 Tahun 2022 (PPN Dibebaskan dan Tidak Dipungut)"),
    "PP-2022-55": ("PeraturanPemerintah", "PP Nomor 55 Tahun 2022 (Penyesuaian Pengaturan di Bidang PPh)"),
    "PP-2023-35": ("PeraturanPemerintah", "PP Nomor 35 Tahun 2023 (Ketentuan Umum Pajak Daerah dan Retribusi Daerah)"),
    "PP-2023-58": ("PeraturanPemerintah", "PP Nomor 58 Tahun 2023 (Tarif Pemotongan PPh 21 TER)"),
    "PP-2024-22": ("PeraturanPemerintah", "PP Nomor 22 Tahun 2024 (PPh Bunga DHE Sumber Daya Alam)"),
    "PP-2026-20": ("PeraturanPemerintah", "PP Nomor 20 Tahun 2026 (Perubahan PP 55/2022: PT Perorangan, Suap, Masa Peralihan)"),
    "PMK-2009-105": ("PeraturanMenteriKeuangan", "PMK 105/PMK.03/2009 s.t.d.t.d. PMK 207/PMK.010/2015 (Piutang Tak Tertagih)"),
    "PMK-2010-2": ("PeraturanMenteriKeuangan", "PMK 02/PMK.03/2010 (Biaya Promosi & Daftar Nominatif)"),
    "PMK-2010-68": ("PeraturanMenteriKeuangan", "PMK 68/PMK.03/2010 jo. PMK 197/PMK.03/2013 (Batasan Pengusaha Kecil PPN)"),
    "PMK-2013-197": ("PeraturanMenteriKeuangan", "PMK 197/PMK.03/2013 (Batasan Omzet PKP Rp4,8 Miliar)"),
    "PMK-2015-169": ("PeraturanMenteriKeuangan", "PMK 169/PMK.010/2015 (Perbandingan Utang dan Modal DER 4:1)"),
    "PMK-2018-192": ("PeraturanMenteriKeuangan", "PMK 192/PMK.03/2018 (Pengkreditan Pajak Luar Negeri PPh 24)"),
    "PMK-2018-212": ("PeraturanMenteriKeuangan", "PMK 212/PMK.03/2018 (PPh Bunga Deposito Devisa Hasil Ekspor)"),
    "PMK-2019-128": ("PeraturanMenteriKeuangan", "PMK 128/PMK.010/2019 (Super Tax Deduction Vokasi 200%)"),
    "PMK-2019-186": ("PeraturanMenteriKeuangan", "PMK 186/PMK.03/2019 jo. PMK 234/PMK.03/2022 (Klasifikasi & NJOP PBB-P3L)"),
    "PMK-2019-92": ("PeraturanMenteriKeuangan", "PMK 92/PMK.03/2019 (PPh 22 Barang Tergolong Sangat Mewah)"),
    "PMK-2020-130": ("PeraturanMenteriKeuangan", "PMK 130/PMK.010/2020 jo. PMK 69/2024 (Tax Holiday Industri Pionir)"),
    "PMK-2021-96": ("PeraturanMenteriKeuangan", "PMK 96/PMK.03/2021 (PPnBM Barang Mewah Non-Kendaraan)"),
    "PMK-2022-41": ("PeraturanMenteriKeuangan", "PMK 41/PMK.010/2022 (Tarif Pemungutan PPh Pasal 22)"),
    "PMK-2022-71": ("PeraturanMenteriKeuangan", "PMK 71/PMK.03/2022 jo. PMK 11/2025 (PPN Besaran Tertentu)"),
    "PMK-2022-112": ("PeraturanMenteriKeuangan", "PMK 112/PMK.03/2022 jo. PMK 136/2023 (NPWP NIK 16 Digit)"),
    "PMK-2023-48": ("PeraturanMenteriKeuangan", "PMK 48 Tahun 2023 (PPh 22 & PPN Emas Perhiasan/Batangan)"),
    "PMK-2023-66": ("PeraturanMenteriKeuangan", "PMK 66 Tahun 2023 (Perlakuan PPh atas Penggantian/Imbalan Natura)"),
    "PMK-2023-72": ("PeraturanMenteriKeuangan", "PMK 72 Tahun 2023 (Penyusutan & Amortisasi Fiskal)"),
    "PMK-2023-164": ("PeraturanMenteriKeuangan", "PMK 164 Tahun 2023 (Tata Cara Pengenaan PPh Final UMKM)"),
    "PMK-2023-168": ("PeraturanMenteriKeuangan", "PMK 168 Tahun 2023 (Petunjuk Pelaksanaan Pemotongan PPh 21/26)"),
    "PMK-2023-172": ("PeraturanMenteriKeuangan", "PMK 172 Tahun 2023 (Prinsip Kewajaran dan Kelaziman Usaha / TP Doc)"),
    "PMK-2024-8": ("PeraturanMenteriKeuangan", "PMK 8 Tahun 2024 jo. PMK 12 Tahun 2025 (PPN DTP Kendaraan Bermotor Listrik)"),
    "PMK-2024-81": ("PeraturanMenteriKeuangan", "PMK 81 Tahun 2024 (Ketentuan Perpajakan CoreTax System)"),
    "PMK-2024-131": ("PeraturanMenteriKeuangan", "PMK 131 Tahun 2024 (Tarif PPN 12% & DPP Nilai Lain 11/12)"),
    "PMK-2024-136": ("PeraturanMenteriKeuangan", "PMK 136 Tahun 2024 (Pajak Minimum Global / Pillar Two 15%)"),
    "PMK-2025-11": ("PeraturanMenteriKeuangan", "PMK 11 Tahun 2025 (Penyesuaian Besaran Tertentu Nilai Lain PPN)"),
    "PMK-2025-37": ("PeraturanMenteriKeuangan", "PMK 37 Tahun 2025 (Pemungut Pajak Transaksi PMSE / Marketplace Pihak Lain)"),
    "PMK-2025-50": ("PeraturanMenteriKeuangan", "PMK 50 Tahun 2025 (PPh Final & PPN Transaksi Perdagangan Aset Kripto)"),
    "PMK-2025-105": ("PeraturanMenteriKeuangan", "PMK 105 Tahun 2025 (PPh Pasal 21 Ditanggung Pemerintah Sektor Padat Karya)"),
    "PMK-2025-112": ("PeraturanMenteriKeuangan", "PMK 112 Tahun 2025 (Tata Cara Penerapan P3B & Anti-Treaty Shopping)"),
    "PMK-2025-114": ("PeraturanMenteriKeuangan", "PMK 114 Tahun 2025 (Batas Pengurangan Sumbangan Bencana/Litbang 5%)"),
    "PMK-2026-6": ("PeraturanMenteriKeuangan", "PMK 6 Tahun 2026 (PPh Pasal 21 DTP Tahun Pajak 2026)"),
    "PMK-2022-69": ("PeraturanMenteriKeuangan", "PMK 69/PMK.03/2022 (Perlakuan Pajak Transaksi Fintech P2P Lending)"),
    "PERDA-PROV-DKI-JAKARTA-2024-1": ("PeraturanDaerah", "Perda Prov DKI Jakarta Nomor 1 Tahun 2024 (PDRD HKPD)"),
    "PERDA-PROV-JAWA-BARAT-2023-9": ("PeraturanDaerah", "Perda Prov Jawa Barat Nomor 9 Tahun 2023 (PDRD HKPD)"),
    "PERDA-KOTA-SURABAYA-2023-7": ("PeraturanDaerah", "Perda Kota Surabaya Nomor 7 Tahun 2023 (PDRD HKPD)"),
    "PERDA-KOTA-SEMARANG-2023-10": ("PeraturanDaerah", "Perda Kota Semarang Nomor 10 Tahun 2023 (PDRD HKPD)"),
    "PERDA-PROV-BALI-2024-1": ("PeraturanDaerah", "Perda Prov Bali Nomor 1 Tahun 2024 (PDRD HKPD)"),
}


def safe_id(raw: str) -> str:
    return re.sub(r"[^A-Za-z0-9_]", "_", raw)


def load_legal_rules_map(path: Path = LEGAL_RULES_PATH) -> Dict[str, dict]:
    out: Dict[str, dict] = {}
    if not path.exists():
        return out
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            rid = r.get("rule_id")
            if rid:
                out[rid] = r
    return out


def link_entity_chain(
    entities: Sequence[Any],
    first_prop_name: str,
    next_prop_name: str,
    last_prop_name: str,
) -> None:
    """Tautkan rantai linked-list entitas di OWL agar SWRL dapat mengakumulasi total tanpa agregator non-monotonik."""
    n = len(entities)
    if n == 0:
        return
    for idx, ent in enumerate(entities):
        setattr(ent, first_prop_name, idx == 0)
        setattr(ent, last_prop_name, idx == (n - 1))
        if idx + 1 < n:
            setattr(ent, next_prop_name, [entities[idx + 1]])


def _reg_class(ns, doc_id: str):
    kind = REGULASI_META.get(doc_id, ("", ""))[0]
    if not kind:
        if doc_id.startswith(("UU-", "PERPU-")):
            kind = "UndangUndang"
        elif doc_id.startswith("PP-"):
            kind = "PeraturanPemerintah"
        elif doc_id.startswith("PMK-"):
            kind = "PeraturanMenteriKeuangan"
        elif doc_id.startswith("PERDA-"):
            kind = "PeraturanDaerah"
        elif doc_id.startswith("PER-DJP"):
            kind = "PeraturanDirjenPajak"
        else:
            kind = "Regulasi"
    return getattr(ns, kind)


def _get_or_create_regulasi(ns, doc_id: str):
    reg_id = f"Reg_{safe_id(doc_id)}"
    cls = _reg_class(ns, doc_id)
    ind = ns.world[f"{BASE_IRI}{reg_id}"]
    if ind is None:
        ind = cls(reg_id)
        ind.hasDocumentId = doc_id
        ind.hasJudul = REGULASI_META.get(doc_id, ("", doc_id))[1]
    return ind


def _get_or_create_pasal(ns, doc_id: str, locator: str):
    pasal_id = f"Pasal_{safe_id(locator)}"
    ind = ns.world[f"{BASE_IRI}{pasal_id}"]
    if ind is None:
        reg_ind = _get_or_create_regulasi(ns, doc_id)
        ind = ns.Pasal(pasal_id)
        ind.bagianDariRegulasi = [reg_ind]
        ind.hasSourceLocator = locator
        ind.hasJudul = locator
    return ind


def _ensure_putusan_mk_and_sema(ns) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    mk_map: Dict[str, Any] = {}
    if PUTUSAN_MK_DIR.exists():
        for p in sorted(PUTUSAN_MK_DIR.glob("*.json")):
            data = json.loads(p.read_text(encoding="utf-8"))
            cid = data.get("case_id") or p.stem
            mk_ind = ns.world[f"{BASE_IRI}{safe_id(cid)}"]
            if mk_ind is None:
                mk_ind = ns.PutusanMK(safe_id(cid))
                mk_ind.hasDocumentId = cid
                mk_ind.hasJudul = str(data.get("nomor_perkara") or cid)[:180]
                mk_ind.hasAmarKategori = str(data.get("amar_kategori") or "")
                quote = (data.get("amar_lengkap") or data.get("pokok_perkara") or "")[:600]
                if quote:
                    mk_ind.hasSourceQuote = quote
            mk_map[cid] = mk_ind

    sema_map: Dict[str, Any] = {}
    if SEMA_TUN_DIR.exists():
        for sid in SEMA_IDS_MAPPED:
            fp = SEMA_TUN_DIR / f"{sid}.json"
            if not fp.exists():
                continue
            data = json.loads(fp.read_text(encoding="utf-8"))
            s_ind = ns.world[f"{BASE_IRI}{safe_id(sid)}"]
            if s_ind is None:
                s_ind = ns.SEMA_TUN(safe_id(sid))
                s_ind.hasDocumentId = sid
                s_ind.hasJudul = str(data.get("judul_rumusan") or sid)[:160]
                s_ind.hasKaidahStatus = str(data.get("status_kaidah") or "AKTIF")
                quote = (data.get("teks") or "")[:600]
                if quote:
                    s_ind.hasSourceQuote = quote
            sema_map[sid] = s_ind
    return mk_map, sema_map


def populate_core(target_onto, ns, legal_rules_map: Dict[str, dict]) -> None:
    """Bangun TBox Lengkap (Legacy + Entity/Transaction-Centric) serta individu inti."""
    with target_onto, ns:
        # ---- 1. Hierarki Regulasi & Yurisprudensi ----
        class Regulasi(Thing): pass
        class UndangUndang(Regulasi): pass
        class PeraturanPemerintah(Regulasi): pass
        class PeraturanMenteriKeuangan(Regulasi): pass
        class PeraturanDirjenPajak(Regulasi): pass
        class PeraturanDaerah(Regulasi): pass
        class PutusanMK(Thing): pass
        class SEMA_TUN(Thing): pass
        class DokumenHukum(Thing): pass
        class Pasal(DokumenHukum): pass

        class DomainPajak(Thing): pass
        class AturanHukum(Thing): pass
        class Kewajiban(AturanHukum): pass
        class Hak(AturanHukum): pass
        class Larangan(AturanHukum): pass
        class Prosedur(AturanHukum): pass
        class Sanksi(AturanHukum): pass
        class Pengecualian(AturanHukum): pass
        class Definisi(AturanHukum): pass
        class Kelayakan(AturanHukum): pass
        class BatasWaktu(AturanHukum): pass
        class AturanTarif(AturanHukum): pass

        # ---- 2. Katalog Pajak & Referensi ----
        class TarifPajak(Thing): pass
        class TarifProgresif(TarifPajak): pass
        class TarifFinal(TarifPajak): pass
        class TarifPPnBM(TarifPajak): pass
        class FasilitasPerpajakan(Thing): pass
        class PP55UMKM(FasilitasPerpajakan): pass
        class KewajibanPajak(Thing): pass
        class SanksiAdministratif(Thing): pass
        class SanksiBungaKUP(SanksiAdministratif): pass
        class SanksiKenaikanKUP(SanksiAdministratif): pass
        class SanksiDendaKUP(SanksiAdministratif): pass

        class WilayahDaerah(Thing): pass
        class PTKP(Thing): pass
        class KategoriPTKP(PTKP): pass
        class KategoriTER(Thing): pass
        class SektorKBLI(Thing): pass
        class StatusPKP(Thing): pass
        class MetodePencatatan(Thing): pass

        class PolaRisiko(Thing): pass
        class TemuanRisikoWP(Thing): pass
        class ParameterFiskal(Thing): pass

        class JenisPekerjaan(Thing): pass
        class PekerjaanPegawai(JenisPekerjaan): pass
        class PekerjaanPegawaiTetap(PekerjaanPegawai): pass
        class PekerjaanPegawaiTidakTetap(PekerjaanPegawai): pass
        class PekerjaanPesertaKegiatan(PekerjaanPegawai): pass
        class PekerjaanBebas(JenisPekerjaan): pass
        class UsahaDagangJasa(JenisPekerjaan): pass

        class ObjekPajak(Thing): pass
        class ObjekPenghasilanFinal(ObjekPajak): pass
        class SewaTanahDanBangunan(ObjekPenghasilanFinal): pass
        class BungaDepositoDanTabungan(ObjekPenghasilanFinal): pass
        class ObjekBungaDepositoTabunganUmum(BungaDepositoDanTabungan): pass
        class ObjekDepositoDHE_USD(BungaDepositoDanTabungan): pass
        class ObjekDepositoDHE_SDA(BungaDepositoDanTabungan): pass
        class JasaKonstruksi(ObjekPenghasilanFinal): pass
        class JasaKonstruksiPekerjaanKecilSBU(JasaKonstruksi): pass
        class JasaKonstruksiPekerjaanNonKecilSBU(JasaKonstruksi): pass
        class JasaKonstruksiTerintegrasiSBU(JasaKonstruksi): pass
        class JasaKonstruksiPekerjaanTanpaSBU(JasaKonstruksi): pass
        class JasaKonstruksiTerintegrasiTanpaSBU(JasaKonstruksi): pass
        class JasaKonstruksiKonsultansiSBU(JasaKonstruksi): pass
        class JasaKonstruksiKonsultansiTanpaSBU(JasaKonstruksi): pass
        class PengalihanHakAtasTanahBangunan(ObjekPenghasilanFinal): pass
        class PengalihanTanahBangunanUmum(PengalihanHakAtasTanahBangunan): pass
        class PengalihanRumahSederhanaDeveloper(PengalihanHakAtasTanahBangunan): pass
        class PengalihanKepadaPemerintahPenugasan(PengalihanHakAtasTanahBangunan): pass

        # ---- 3. Entitas & Transaksi Pajak (Entity-Centric Model) ----
        class SumberPenghasilan(Thing): pass
        class SumberGajiPensiun(SumberPenghasilan): pass
        class SumberPekerjaanBebas(SumberPenghasilan): pass
        class SumberUsahaUMKM(SumberPenghasilan): pass
        class SumberUsahaPembukuan(SumberPenghasilan): pass
        class SumberDividenModal(SumberPenghasilan): pass
        class SumberPasifFinal(SumberPenghasilan): pass
        class SumberLuarNegeri(SumberPenghasilan): pass

        class ObjekPBB(Thing): pass
        class ObjekPBB_P2(ObjekPBB): pass
        class ObjekPBB_P3L(ObjekPBB): pass
        class PBB_Perkebunan(ObjekPBB_P3L): pass
        class PBB_Perhutanan(ObjekPBB_P3L): pass
        class PBB_PertambanganMigas(ObjekPBB_P3L): pass
        class PBB_PertambanganPanasBumi(ObjekPBB_P3L): pass
        class PBB_PertambanganMinerba(ObjekPBB_P3L): pass
        class PBB_SektorLainnya(ObjekPBB_P3L): pass

        class KendaraanBermotor(Thing): pass

        class TransaksiPajak(Thing): pass
        class TransaksiPPN(TransaksiPajak): pass
        class PenyerahanLokal(TransaksiPPN): pass
        class PenyerahanMewah(TransaksiPPN): pass
        class EksporBKPJKP(TransaksiPPN): pass
        class KegiatanMembangunSendiri(TransaksiPPN): pass
        class TransaksiBesaranTertentu(TransaksiPPN): pass
        class TransaksiKBLDTP(TransaksiPPN): pass
        class PerolehanBKPJKP(TransaksiPPN): pass
        class TransaksiPMSEDigital(TransaksiPPN): pass

        class TransaksiPerolehanProperti(TransaksiPajak): pass

        class TransaksiPajakDaerahLain(TransaksiPajak): pass
        class TransaksiBBNKB(TransaksiPajakDaerahLain): pass
        class TransaksiPBJT_Umum(TransaksiPajakDaerahLain): pass
        class TransaksiPBJT_ListrikIndustri(TransaksiPajakDaerahLain): pass
        class TransaksiPBJT_HiburanKhusus(TransaksiPajakDaerahLain): pass
        class TransaksiReklame(TransaksiPajakDaerahLain): pass
        class TransaksiPAT(TransaksiPajakDaerahLain): pass
        class TransaksiMBLB(TransaksiPajakDaerahLain): pass
        class TransaksiWalet(TransaksiPajakDaerahLain): pass
        class TransaksiRokok(TransaksiPajakDaerahLain): pass

        class TransaksiPemotonganPPh(TransaksiPajak): pass
        class TransaksiPPh21_Pesangon(TransaksiPemotonganPPh): pass
        class TransaksiPPh21_Pensiun(TransaksiPemotonganPPh): pass
        class TransaksiPPh22(TransaksiPemotonganPPh): pass
        class TransaksiPPh23(TransaksiPemotonganPPh): pass
        class TransaksiPPh26(TransaksiPemotonganPPh): pass
        class TransaksiPPh15(TransaksiPemotonganPPh): pass
        class TransaksiPPhFinal4_2(TransaksiPemotonganPPh): pass

        class PosLaporanFiskal(Thing): pass
        class AsetFiskal(PosLaporanFiskal): pass
        class AsetFiskalBerwujud(AsetFiskal): pass
        class Kelompok1_Berwujud(AsetFiskalBerwujud): pass
        class Kelompok2_Berwujud(AsetFiskalBerwujud): pass
        class Kelompok3_Berwujud(AsetFiskalBerwujud): pass
        class Kelompok4_Berwujud(AsetFiskalBerwujud): pass
        class BangunanPermanen(AsetFiskalBerwujud): pass
        class BangunanNonPermanen(AsetFiskalBerwujud): pass
        class AsetFiskalTakBerwujud(AsetFiskal): pass
        class Kelompok1_TakBerwujud(AsetFiskalTakBerwujud): pass
        class Kelompok2_TakBerwujud(AsetFiskalTakBerwujud): pass
        class Kelompok3_TakBerwujud(AsetFiskalTakBerwujud): pass
        class Kelompok4_TakBerwujud(AsetFiskalTakBerwujud): pass

        class PosKoreksiFiskal(PosLaporanFiskal): pass
        class KoreksiPositifPasal9(PosKoreksiFiskal): pass
        class KoreksiNegatifFiskal(PosKoreksiFiskal): pass
        class PosSuapGratifikasi(PosKoreksiFiskal): pass
        class PosNatura(PosKoreksiFiskal): pass
        class PosBiayaPromosi(PosKoreksiFiskal): pass
        class PosPiutangTakTertagih(PosKoreksiFiskal): pass
        class PosSumbangan(PosKoreksiFiskal): pass
        class PosBungaPinjamanDER(PosKoreksiFiskal): pass
        class PosVokasi200(PosKoreksiFiskal): pass

        class PosKompensasiKerugian(PosLaporanFiskal): pass
        class KreditPajakTahunan(PosLaporanFiskal): pass

        class EvaluasiKepatuhanKUP(Thing): pass
        class EvaluasiSanksiBungaKUP(EvaluasiKepatuhanKUP): pass
        class SanksiPasal8_5a(EvaluasiSanksiBungaKUP): pass
        class SanksiPasal9_2b(EvaluasiSanksiBungaKUP): pass
        class SanksiPasal13_2b(EvaluasiSanksiBungaKUP): pass
        class SanksiPasal13_3c(EvaluasiSanksiBungaKUP): pass
        class SanksiPasal14_5a(EvaluasiSanksiBungaKUP): pass
        class SanksiPasal19(EvaluasiSanksiBungaKUP): pass
        class EvaluasiPP55(EvaluasiKepatuhanKUP): pass
        class EvaluasiTransferPricing(EvaluasiKepatuhanKUP): pass
        class EvaluasiPillarTwo(EvaluasiKepatuhanKUP): pass
        class EvaluasiRekonsiliasi(EvaluasiKepatuhanKUP): pass

        class SkemaKomparasi(Thing): pass
        class SkemaPP55(SkemaKomparasi): pass
        class SkemaNPPN(SkemaKomparasi): pass
        class SkemaPembukuan(SkemaKomparasi): pass

        # ---- 4. WajibPajak & Kelas Terinferensi (Legacy + Extended) ----
        class WajibPajak(Thing): pass
        class SubjekPajakAktif(WajibPajak): pass
        class OrangPribadi(WajibPajak): pass
        class Badan(WajibPajak): pass
        class UMKM(WajibPajak): pass

        class BadanDalamNegeri(Badan): pass
        class BadanHukumIndonesia(BadanDalamNegeri): pass
        class PT(BadanHukumIndonesia): pass
        class CV(BadanDalamNegeri): pass
        class Koperasi(BadanHukumIndonesia): pass
        class Yayasan(BadanDalamNegeri): pass
        class BadanUsahaTetap(Badan): pass
        class BUT(BadanUsahaTetap): pass

        class BadanTerbukaTbk(Badan): pass
        class BadanNonTbk(Badan): pass
        class BadanUMKM(Badan): pass
        class BadanLayakPasal31E(BadanDalamNegeri): pass
        class BadanLayakTaxAllowance(BadanDalamNegeri): pass
        class BadanLayakPadatKarya(BadanDalamNegeri): pass
        class LayakTaxHoliday(BadanHukumIndonesia): pass
        class LayakTaxHoliday_50Pct_5Thn(LayakTaxHoliday): pass
        class LayakTaxHoliday_100Pct_5Thn(LayakTaxHoliday): pass
        class LayakTaxHoliday_100Pct_7Thn(LayakTaxHoliday): pass
        class LayakTaxHoliday_100Pct_10Thn(LayakTaxHoliday): pass
        class LayakTaxHoliday_100Pct_15Thn(LayakTaxHoliday): pass
        class LayakTaxHoliday_100Pct_20Thn(LayakTaxHoliday): pass

        class PengusahaKenaPajak(WajibPajak): pass
        class WajibPajakUMKM(WajibPajak): pass
        class WajibPajakNonUMKM(WajibPajak): pass
        class WP_TidakSelenggarakanPembukuan(WajibPajak): pass

        class WP_Wilayah_DKI(WajibPajak): pass
        class WP_Wilayah_Jabar(WajibPajak): pass
        class WP_Wilayah_Surabaya(WajibPajak): pass
        class WP_Wilayah_Semarang(WajibPajak): pass
        class WP_Wilayah_Bali(WajibPajak): pass
        class WP_Wilayah_Nasional_NonDKI(WajibPajak): pass
        class WP_Wilayah_NonDKI_Kendaraan(WajibPajak): pass

        class Badan_PemilikKendaraanDKI(Badan): pass
        class Badan_PemilikKendaraanJabar(Badan): pass
        class OP_SubjekDalamNegeri(OrangPribadi): pass
        class OP_SubjekLuarNegeri(OrangPribadi): pass
        class OP_PekerjaBebas(OrangPribadi): pass
        class OP_PekerjaBebas_LayakNPPN(OP_PekerjaBebas): pass
        class OP_NPPN_Gugur_TelatLapor(OP_PekerjaBebas_LayakNPPN): pass
        class OP_PelakuUsahaNonProfesi(OrangPribadi): pass
        class OP_UMKM_Bebas_500Jt(OP_PelakuUsahaNonProfesi): pass
        class OP_UMKM_Final_PP55(OP_PelakuUsahaNonProfesi): pass
        class OP_WajibPembukuan(OrangPribadi): pass
        class OP_PenerimaPPh21_PegawaiTetap(OrangPribadi): pass
        class OP_PenerimaPPh21_TidakTetap(OrangPribadi): pass
        class OP_PesertaKegiatan(OrangPribadi): pass
        class OP_MultiPemberiKerja(OP_PenerimaPPh21_PegawaiTetap): pass
        class OP_TER_Kategori_A(OP_PenerimaPPh21_PegawaiTetap): pass
        class OP_TER_Kategori_B(OP_PenerimaPPh21_PegawaiTetap): pass
        class OP_TER_Kategori_C(OP_PenerimaPPh21_PegawaiTetap): pass
        class OP_PPh17_Layer1_5Pct(OrangPribadi): pass
        class OP_PPh17_Layer2_15Pct(OrangPribadi): pass
        class OP_PPh17_Layer3_25Pct(OrangPribadi): pass
        class OP_PPh17_Layer4_30Pct(OrangPribadi): pass
        class OP_PPh17_Layer5_35Pct(OrangPribadi): pass

        class OP_PemilikKendaraanDKI(OrangPribadi): pass
        class OP_KendaraanKe1_DKI(OP_PemilikKendaraanDKI): pass
        class OP_KendaraanKe2_DKI(OP_PemilikKendaraanDKI): pass
        class OP_KendaraanKe3_DKI(OP_PemilikKendaraanDKI): pass
        class OP_KendaraanKe4_DKI(OP_PemilikKendaraanDKI): pass
        class OP_KendaraanKe5Plus_DKI(OP_PemilikKendaraanDKI): pass
        class OP_KendaraanKe1_Jabar(OrangPribadi): pass
        class OP_KendaraanKe2_Jabar(OrangPribadi): pass
        class OP_KendaraanKe3_Jabar(OrangPribadi): pass
        class OP_KendaraanKe4_Jabar(OrangPribadi): pass
        class OP_KendaraanKe5Plus_Jabar(OrangPribadi): pass
        class OP_Kendaraan_Bali_Max200cc(OrangPribadi): pass
        class OP_Kendaraan_Bali_Over200cc(OrangPribadi): pass

        class WP_PBB_Surabaya_L1(WajibPajak): pass
        class WP_PBB_Surabaya_L2(WajibPajak): pass
        class WP_PBB_Surabaya_L3(WajibPajak): pass
        class WP_PBB_Surabaya_L4(WajibPajak): pass
        class WP_PBB_Surabaya_L5(WajibPajak): pass
        class WP_PBB_Surabaya_L6(WajibPajak): pass

        class PenerimaPPh23_NonBank_JasaSewa(WajibPajak): pass
        class PenerimaPPh23_NonBank_Modal(WajibPajak): pass
        class WP_PPh23_TanpaNPWP(WajibPajak): pass
        class WP_PenerimaSewaTanahBangunan(WajibPajak): pass
        class WP_Pengecualian_SewaPenginapan(WajibPajak): pass
        class WP_PenerimaBungaDeposito(WajibPajak): pass
        class WP_PenerimaBungaDepositoDHE_USD(WajibPajak): pass
        class WP_Pengecualian_Deposito_Max7_5Jt(WajibPajak): pass
        class WP_Pengecualian_Deposito_DibawahPTKP(OrangPribadi): pass
        class WP_PenyediaJasaKonstruksi(WajibPajak): pass
        class WP_JasaKonstruksi_Kecil_SBU(WP_PenyediaJasaKonstruksi): pass
        class WP_JasaKonstruksi_NonKecil_SBU(WP_PenyediaJasaKonstruksi): pass
        class WP_JasaKonstruksi_Terintegrasi_SBU(WP_PenyediaJasaKonstruksi): pass
        class WP_JasaKonstruksi_TanpaSBU(WP_PenyediaJasaKonstruksi): pass
        class WP_JasaKonstruksi_Terintegrasi_TanpaSBU(WP_PenyediaJasaKonstruksi): pass
        class WP_JasaKonstruksi_Konsultansi_SBU(WP_PenyediaJasaKonstruksi): pass
        class WP_JasaKonstruksi_Konsultansi_TanpaSBU(WP_PenyediaJasaKonstruksi): pass
        class WP_PengalihanTanahBangunan(WajibPajak): pass
        class WP_Pengalihan_Umum_2_5Pct(WP_PengalihanTanahBangunan): pass
        class WP_Pengalihan_RumahSederhana_1Pct(WP_PengalihanTanahBangunan): pass
        class WP_Pengalihan_Pemerintah_0Pct(WP_PengalihanTanahBangunan): pass
        class WP_Pengecualian_Pengalihan_OP_Dibawah60Jt(WP_PengalihanTanahBangunan): pass

        # Kelas terinferensi tambahan untuk 6 domain baru
        class WP_Terkena_PPh21_DTP(OrangPribadi): pass
        class WP_Wajib_TPDoc(Badan): pass
        class WP_Wajib_CbCR(Badan): pass
        class WP_Kena_PillarTwo_15Pct(Badan): pass
        class WP_Kena_PPnBM(WajibPajak): pass
        class WP_Kena_PBB_P3L(WajibPajak): pass
        class WP_Terkena_Diskualifikasi_PP55(WajibPajak): pass
        class WP_Berhak_Transisi_PP55_2026(WajibPajak): pass
        class WP_Berstatus_KurangBayar_PPh29(Badan): pass
        class WP_Berstatus_LebihBayar_PPh28A(Badan): pass
        class WP_Berstatus_KurangBayar_PPN(WajibPajak): pass
        class WP_Berstatus_LebihBayar_PPN(WajibPajak): pass

        # ---- 5. ObjectProperties ----
        class bagianDariRegulasi(ObjectProperty):
            domain = [Pasal]
            range = [Regulasi]
        class memilikiPasal(ObjectProperty):
            domain = [Regulasi]
            range = [Pasal]
            inverse_property = bagianDariRegulasi
        class diaturDalamPasal(ObjectProperty):
            domain = [AturanHukum]
            range = [Pasal]
        class memuatAturan(ObjectProperty):
            domain = [Pasal]
            range = [AturanHukum]
            inverse_property = diaturDalamPasal
        class diaturDalam(ObjectProperty):
            domain = [AturanHukum]
            range = [Regulasi]
            property_chain = [PropertyChain([diaturDalamPasal, bagianDariRegulasi])]
        class mengatur(ObjectProperty):
            domain = [Regulasi]
            range = [AturanHukum]
            inverse_property = diaturDalam
        class mencabutRegulasi(ObjectProperty, AsymmetricProperty, IrreflexiveProperty):
            domain = [Regulasi]
            range = [Regulasi]
        class merujukDokumen(ObjectProperty, TransitiveProperty):
            domain = [DokumenHukum]
            range = [DokumenHukum]
        class merujukSEMA(ObjectProperty):
            domain = [AturanHukum]
            range = [SEMA_TUN]
        class terdampakPutusanMK(ObjectProperty):
            domain = [AturanHukum]
            range = [PutusanMK]
        class didasarkanPadaAturan(ObjectProperty):
            domain = [Thing]
            range = [AturanHukum]
        class termasukDomain(ObjectProperty):
            domain = [Thing]
            range = [DomainPajak]

        class berdomisiliDi(ObjectProperty):
            domain = [WajibPajak]
            range = [WilayahDaerah]
        class dikenaiTarif(ObjectProperty):
            domain = [WajibPajak]
            range = [TarifPajak]
        class memilikiFasilitas(ObjectProperty):
            domain = [WajibPajak]
            range = [FasilitasPerpajakan]
        class memilikiKewajiban(ObjectProperty):
            domain = [WajibPajak]
            range = [KewajibanPajak]
        class berisikoSanksi(ObjectProperty):
            domain = [WajibPajak]
            range = [SanksiAdministratif]
        class memilikiPekerjaan(ObjectProperty):
            domain = [OrangPribadi]
            range = [JenisPekerjaan]
        class memilikiPenghasilanFinal(ObjectProperty):
            domain = [WajibPajak]
            range = [ObjekPenghasilanFinal]
        class memilikiStatusPTKP(ObjectProperty):
            domain = [OrangPribadi]
            range = [PTKP]

        # Entity-centric links & linked-lists
        class hasSumberPenghasilan(ObjectProperty):
            domain = [WajibPajak]
            range = [SumberPenghasilan]
        class urutanSumberBerikutnya(ObjectProperty):
            domain = [SumberPenghasilan]
            range = [SumberPenghasilan]
        class hasObjekPBB(ObjectProperty):
            domain = [WajibPajak]
            range = [ObjekPBB]
        class urutanP3LBerikutnya(ObjectProperty):
            domain = [ObjekPBB_P3L]
            range = [ObjekPBB_P3L]
        class urutanP2Berikutnya(ObjectProperty):
            domain = [ObjekPBB_P2]
            range = [ObjekPBB_P2]
        class hasKendaraan(ObjectProperty):
            domain = [WajibPajak]
            range = [KendaraanBermotor]
        class urutanKendaraanBerikutnya(ObjectProperty):
            domain = [KendaraanBermotor]
            range = [KendaraanBermotor]
        class hasTransaksiPPN(ObjectProperty):
            domain = [WajibPajak]
            range = [TransaksiPPN]
        class urutanTransaksiPPNBerikutnya(ObjectProperty):
            domain = [TransaksiPPN]
            range = [TransaksiPPN]
        class hasTransaksiProperti(ObjectProperty):
            domain = [WajibPajak]
            range = [TransaksiPerolehanProperti]
        class urutanPropertiBerikutnya(ObjectProperty):
            domain = [TransaksiPerolehanProperti]
            range = [TransaksiPerolehanProperti]
        class hasTransaksiDaerahLain(ObjectProperty):
            domain = [WajibPajak]
            range = [TransaksiPajakDaerahLain]
        class urutanDaerahBerikutnya(ObjectProperty):
            domain = [TransaksiPajakDaerahLain]
            range = [TransaksiPajakDaerahLain]
        class hasTransaksiPotput(ObjectProperty):
            domain = [WajibPajak]
            range = [TransaksiPemotonganPPh]
        class urutanPotputBerikutnya(ObjectProperty):
            domain = [TransaksiPemotonganPPh]
            range = [TransaksiPemotonganPPh]
        class hasAsetFiskal(ObjectProperty):
            domain = [Badan]
            range = [AsetFiskal]
        class urutanAsetBerikutnya(ObjectProperty):
            domain = [AsetFiskal]
            range = [AsetFiskal]
        class hasPosKoreksiFiskal(ObjectProperty):
            domain = [Badan]
            range = [PosKoreksiFiskal]
        class urutanPosFiskalBerikutnya(ObjectProperty):
            domain = [PosKoreksiFiskal]
            range = [PosKoreksiFiskal]
        class hasPosKompensasiKerugian(ObjectProperty):
            domain = [Badan]
            range = [PosKompensasiKerugian]
        class urutanRugiBerikutnya(ObjectProperty):
            domain = [PosKompensasiKerugian]
            range = [PosKompensasiKerugian]
        class hasKreditPajakTahunan(ObjectProperty):
            domain = [Badan]
            range = [KreditPajakTahunan]
        class hasEvaluasiSanksiKUP(ObjectProperty):
            domain = [WajibPajak]
            range = [EvaluasiSanksiBungaKUP]
        class urutanSanksiBerikutnya(ObjectProperty):
            domain = [EvaluasiSanksiBungaKUP]
            range = [EvaluasiSanksiBungaKUP]
        class hasEvaluasiPP55(ObjectProperty):
            domain = [WajibPajak]
            range = [EvaluasiPP55]
        class hasEvaluasiTP(ObjectProperty):
            domain = [Badan]
            range = [EvaluasiTransferPricing]
        class hasEvaluasiPillarTwo(ObjectProperty):
            domain = [Badan]
            range = [EvaluasiPillarTwo]
        class hasEvaluasiRekonsiliasi(ObjectProperty):
            domain = [WajibPajak]
            range = [EvaluasiRekonsiliasi]
        class hasSkemaKomparasi(ObjectProperty):
            domain = [WajibPajak]
            range = [SkemaKomparasi]
        class memilikiIndikasiRisiko(ObjectProperty):
            domain = [WajibPajak]
            range = [PolaRisiko]
        class hasTemuanRisiko(ObjectProperty):
            domain = [WajibPajak]
            range = [TemuanRisikoWP]

        # ---- 6. DataProperties Legacy (Exact Backward Compatibility) ----
        def _nonneg():
            return ConstrainedDatatype(float, min_inclusive=0.0)

        def _pct():
            return ConstrainedDatatype(float, min_inclusive=0.0, max_inclusive=100.0)

        def _dp(name, dom, rng_spec, func=True):
            bases = (DataProperty, FunctionalProperty) if func else (DataProperty,)
            rng = [x() if (callable(x) and x in (_nonneg, _pct)) else x for x in rng_spec]
            return type(name, bases, {"domain": dom, "range": rng})

        NonNegFloat = _nonneg
        PctFloat = _pct

        hasOmzetTahunan = _dp("hasOmzetTahunan", [WajibPajak], [NonNegFloat])
        hasNilaiInvestasi = _dp("hasNilaiInvestasi", [WajibPajak], [NonNegFloat])
        hasPersentaseSahamPublik = _dp("hasPersentaseSahamPublik", [Badan], [PctFloat])
        hasJumlahKendaraan = _dp("hasJumlahKendaraan", [WajibPajak], [int])
        isPerseroanTerbuka = _dp("isPerseroanTerbuka", [Badan], [bool])
        isIndustriPionir = _dp("isIndustriPionir", [Badan], [bool])
        isPenanamanModalBaru = _dp("isPenanamanModalBaru", [Badan], [bool])
        isUMKM_PP55 = _dp("isUMKM_PP55", [WajibPajak], [bool])
        hasNPWP = _dp("hasNPWP", [WajibPajak], [bool])
        isDomisiliDKI = _dp("isDomisiliDKI", [WajibPajak], [bool])
        isMilikPribadi = _dp("isMilikPribadi", [WajibPajak], [bool])
        isMemilikiObjekPBB = _dp("isMemilikiObjekPBB", [WajibPajak], [bool])
        isTerlambatLaporSPT = _dp("isTerlambatLaporSPT", [WajibPajak], [bool])
        isKeberatanDitolak = _dp("isKeberatanDitolak", [WajibPajak], [bool])
        isBandingDitolak = _dp("isBandingDitolak", [WajibPajak], [bool])
        isUsahaSpaKesehatanTradisional = _dp("isUsahaSpaKesehatanTradisional", [WajibPajak], [bool])
        isUsahaHiburanSpaUmum = _dp("isUsahaHiburanSpaUmum", [WajibPajak], [bool])
        isPenyerahanNonMewahPPN = _dp("isPenyerahanNonMewahPPN", [WajibPajak], [bool])
        isPenyerahanBKP_Mewah = _dp("isPenyerahanBKP_Mewah", [WajibPajak], [bool])
        isPenyerahanBKPStrategis = _dp("isPenyerahanBKPStrategis", [WajibPajak], [bool])
        isPerseroanPerorangan = _dp("isPerseroanPerorangan", [PT], [bool])
        hasJumlahPemegangSahamPublik = _dp("hasJumlahPemegangSahamPublik", [Badan], [int])
        hasHariTerpenuhiTbk = _dp("hasHariTerpenuhiTbk", [Badan], [int])
        hasSuratKeteranganFiskal = _dp("hasSuratKeteranganFiskal", [Badan], [bool])
        isBelumPernahPutusTaxHoliday = _dp("isBelumPernahPutusTaxHoliday", [Badan], [bool])
        hasNilaiNJOP = _dp("hasNilaiNJOP", [WajibPajak], [NonNegFloat])
        hasKapasitasMesinCC = _dp("hasKapasitasMesinCC", [WajibPajak], [int])
        isPenerimaPenghasilanPPh23_JasaSewa = _dp("isPenerimaPenghasilanPPh23_JasaSewa", [WajibPajak], [bool])
        isPenerimaPenghasilanPPh23_Modal = _dp("isPenerimaPenghasilanPPh23_Modal", [WajibPajak], [bool])
        isBankPenerimaPenghasilan = _dp("isBankPenerimaPenghasilan", [WajibPajak], [bool])
        isTerlambatLaporSPTMasaPPN = _dp("isTerlambatLaporSPTMasaPPN", [WajibPajak], [bool])
        isDikecualikanDendaSPT = _dp("isDikecualikanDendaSPT", [WajibPajak], [bool])
        isKurangBayarSKPKB = _dp("isKurangBayarSKPKB", [WajibPajak], [bool])
        isTidakSetorPajakDipungut = _dp("isTidakSetorPajakDipungut", [WajibPajak], [bool])
        isPendudukIndonesia = _dp("isPendudukIndonesia", [OrangPribadi], [bool])
        isSubjekLuarNegeri = _dp("isSubjekLuarNegeri", [OrangPribadi], [bool])
        isKawin = _dp("isKawin", [OrangPribadi], [bool])
        hasJumlahTanggungan = _dp("hasJumlahTanggungan", [OrangPribadi], [int])
        isPenghasilanIstriDigabung = _dp("isPenghasilanIstriDigabung", [OrangPribadi], [bool])
        hasPenghasilanKenaPajakTahunan = _dp("hasPenghasilanKenaPajakTahunan", [WajibPajak], [NonNegFloat])
        hasPenghasilanBrutoBulanan = _dp("hasPenghasilanBrutoBulanan", [OrangPribadi], [NonNegFloat])
        hasDPP_PPN = _dp("hasDPP_PPN", [WajibPajak], [NonNegFloat])
        hasPersentaseNJOP_PBB = _dp("hasPersentaseNJOP_PBB", [WajibPajak], [PctFloat])
        hasNJOPTKP_PBB = _dp("hasNJOPTKP_PBB", [WajibPajak], [NonNegFloat])
        hasJumlahPemberiKerja = _dp("hasJumlahPemberiKerja", [OrangPribadi], [int])
        isPemberitahuanNPPNTepatWaktu = _dp("isPemberitahuanNPPNTepatWaktu", [OrangPribadi], [bool])
        isTidakMenyelenggarakanPembukuanPencatatan = _dp("isTidakMenyelenggarakanPembukuanPencatatan", [WajibPajak], [bool])
        kelompokWilayahNPPN = _dp("kelompokWilayahNPPN", [OrangPribadi], [str])
        isBidangUsahaTaxAllowance = _dp("isBidangUsahaTaxAllowance", [BadanDalamNegeri], [bool])
        isLokasiProvinsiMemenuhiTaxAllowance = _dp("isLokasiProvinsiMemenuhiTaxAllowance", [BadanDalamNegeri], [bool])
        isIndustriPadatKarya = _dp("isIndustriPadatKarya", [BadanDalamNegeri], [bool])
        hasNilaiSewaTanahBangunanTahunan = _dp("hasNilaiSewaTanahBangunanTahunan", [WajibPajak], [NonNegFloat])
        hasBungaDepositoTabunganTahunan = _dp("hasBungaDepositoTabunganTahunan", [WajibPajak], [NonNegFloat])
        hasPokokDepositoTabungan = _dp("hasPokokDepositoTabungan", [WajibPajak], [NonNegFloat])
        hasNilaiBrutoJasaKonstruksi = _dp("hasNilaiBrutoJasaKonstruksi", [WajibPajak], [NonNegFloat])
        hasNilaiPengalihanTanahBangunan = _dp("hasNilaiPengalihanTanahBangunan", [WajibPajak], [NonNegFloat])
        isJasaAkomodasiPenginapan = _dp("isJasaAkomodasiPenginapan", [WajibPajak], [bool])
        isPenghasilanDibawahPTKP = _dp("isPenghasilanDibawahPTKP", [OrangPribadi], [bool])

        hasTarifPersen = _dp("hasTarifPersen", [TarifPajak], [float])
        hasNominalSanksi = _dp("hasNominalSanksi", [SanksiAdministratif], [float])
        hasNominalRupiah = _dp("hasNominalRupiah", [Thing], [float])
        hasRuleId = _dp("hasRuleId", [AturanHukum], [str])
        hasSourceLocator = _dp("hasSourceLocator", [Thing], [str])
        hasSourceQuote = _dp("hasSourceQuote", [Thing], [str])
        hasStatusValidasi = _dp("hasStatusValidasi", [AturanHukum], [str])
        hasCatatanMKSEMA = _dp("hasCatatanMKSEMA", [AturanHukum], [str])
        hasDocumentId = _dp("hasDocumentId", [Thing], [str])
        hasJudul = _dp("hasJudul", [Thing], [str])
        hasAmarKategori = _dp("hasAmarKategori", [PutusanMK], [str])
        hasKaidahStatus = _dp("hasKaidahStatus", [SEMA_TUN], [str])

        # ---- 7. DataProperties Baru untuk Entitas & SWRL Kalkulasi ----
        nilaiPTKP = _dp("nilaiPTKP", [PTKP], [NonNegFloat])
        nilaiParameterFiskal = _dp("nilaiParameterFiskal", [ParameterFiskal], [float])
        hasKodeRisiko = _dp("hasKodeRisiko", [PolaRisiko], [str])
        hasSeverityRisiko = _dp("hasSeverityRisiko", [PolaRisiko], [str])

        # OP & SumberPenghasilan
        hasBrutoSumberTahunan = _dp("hasBrutoSumberTahunan", [SumberPenghasilan], [NonNegFloat])
        hasIuranPensiunTahunan = _dp("hasIuranPensiunTahunan", [SumberGajiPensiun], [NonNegFloat])
        hasBiayaFiskalSumber = _dp("hasBiayaFiskalSumber", [SumberUsahaPembukuan], [NonNegFloat])
        hasTarifNPPNPersen = _dp("hasTarifNPPNPersen", [SumberPekerjaanBebas], [PctFloat])
        hasTarifTERPersen = _dp("hasTarifTERPersen", [Thing], [PctFloat])
        hasNetoInputSumber = _dp("hasNetoInputSumber", [SumberPenghasilan], [float])
        isBebasPPhDividenInvestasi = _dp("isBebasPPhDividenInvestasi", [SumberDividenModal], [bool])
        isUMKMFinalSumber = _dp("isUMKMFinalSumber", [SumberUsahaUMKM], [bool])
        isSektorPPh21DTP = _dp("isSektorPPh21DTP", [OrangPribadi], [bool])
        isPPh21DTPTerpenuhi = _dp("isPPh21DTPTerpenuhi", [OrangPribadi], [bool])
        isPakaiPKPLangsung = _dp("isPakaiPKPLangsung", [OrangPribadi], [bool])
        isSumberPertama = _dp("isSumberPertama", [SumberPenghasilan], [bool])
        isSumberTerakhir = _dp("isSumberTerakhir", [SumberPenghasilan], [bool])
        hasilBiayaJabatanSumber = _dp("hasilBiayaJabatanSumber", [SumberGajiPensiun], [NonNegFloat])
        hasilNetoSumber = _dp("hasilNetoSumber", [SumberPenghasilan], [NonNegFloat])
        akumNetoSumber = _dp("akumNetoSumber", [SumberPenghasilan], [NonNegFloat])
        hasilTotalNetoNonFinalOP = _dp("hasilTotalNetoNonFinalOP", [OrangPribadi], [NonNegFloat])
        hasilPPh21TERBulanan = _dp("hasilPPh21TERBulanan", [OrangPribadi], [NonNegFloat])
        hasilPPh21TER11Bln = _dp("hasilPPh21TER11Bln", [OrangPribadi], [NonNegFloat])
        hasilPPh21DTPDitanggungPemerintah = _dp("hasilPPh21DTPDitanggungPemerintah", [OrangPribadi], [NonNegFloat])
        hasilPKPTerhitung = _dp("hasilPKPTerhitung", [OrangPribadi], [NonNegFloat])
        hasilPPh17Terutang = _dp("hasilPPh17Terutang", [OrangPribadi], [NonNegFloat])
        hasilPPhFinalUMKM = _dp("hasilPPhFinalUMKM", [WajibPajak], [NonNegFloat])
        hasilPorsiBebas500JtOP = _dp("hasilPorsiBebas500JtOP", [WajibPajak], [NonNegFloat])
        isPakaiRekonPKP = _dp("isPakaiRekonPKP", [WajibPajak], [bool])

        # Komparasi & Rekonsiliasi
        isSkemaBadan = _dp("isSkemaBadan", [SkemaKomparasi], [bool])
        isBebas500JtKomparasi = _dp("isBebas500JtKomparasi", [SkemaKomparasi], [bool])
        isSkemaTersediaKomparasi = _dp("isSkemaTersediaKomparasi", [SkemaKomparasi], [bool])
        hasOmzetKomparasi = _dp("hasOmzetKomparasi", [SkemaKomparasi], [NonNegFloat])
        hasTarifNPPNKomparasi = _dp("hasTarifNPPNKomparasi", [SkemaKomparasi], [PctFloat])
        hasBiayaUsahaKomparasi = _dp("hasBiayaUsahaKomparasi", [SkemaKomparasi], [NonNegFloat])
        hasNetoLainKomparasi = _dp("hasNetoLainKomparasi", [SkemaKomparasi], [NonNegFloat])
        hasPTKPKomparasi = _dp("hasPTKPKomparasi", [SkemaKomparasi], [NonNegFloat])
        hasilNetoSkemaIDR = _dp("hasilNetoSkemaIDR", [SkemaKomparasi], [NonNegFloat])
        hasilPKPSkemaIDR = _dp("hasilPKPSkemaIDR", [SkemaKomparasi], [NonNegFloat])
        hasilPPhSkemaIDR = _dp("hasilPPhSkemaIDR", [SkemaKomparasi], [NonNegFloat])
        hasilSkemaTerpilihKomparasi = _dp("hasilSkemaTerpilihKomparasi", [WajibPajak], [str])
        hasilPPhTerpilihKomparasi = _dp("hasilPPhTerpilihKomparasi", [WajibPajak], [NonNegFloat])
        hasilNetoTerpilihKomparasi = _dp("hasilNetoTerpilihKomparasi", [WajibPajak], [NonNegFloat])
        hasilPenghematanPPhKomparasi = _dp("hasilPenghematanPPhKomparasi", [WajibPajak], [NonNegFloat])
        hasilPenghematanDPPKomparasi = _dp("hasilPenghematanDPPKomparasi", [WajibPajak], [NonNegFloat])
        hasilNetoSekunderTerpilihOP = _dp("hasilNetoSekunderTerpilihOP", [WajibPajak], [NonNegFloat])
        hasilPPhFinalTerpisahOP = _dp("hasilPPhFinalTerpisahOP", [WajibPajak], [NonNegFloat])

        isPakaiPPhTerutangInput = _dp("isPakaiPPhTerutangInput", [EvaluasiRekonsiliasi], [bool])
        isRekonDariInputNeto = _dp("isRekonDariInputNeto", [EvaluasiRekonsiliasi], [bool])
        isPakaiNetoUtamaInput = _dp("isPakaiNetoUtamaInput", [EvaluasiRekonsiliasi], [bool])
        isUtamaPegawaiRekon = _dp("isUtamaPegawaiRekon", [EvaluasiRekonsiliasi], [bool])
        isTanpaBiayaJabatanRekon = _dp("isTanpaBiayaJabatanRekon", [EvaluasiRekonsiliasi], [bool])
        isAmbilNetoSekunderDariWP = _dp("isAmbilNetoSekunderDariWP", [EvaluasiRekonsiliasi], [bool])
        hasModeRekonsiliasi = _dp("hasModeRekonsiliasi", [EvaluasiRekonsiliasi], [str])
        hasBrutoUtamaRekon = _dp("hasBrutoUtamaRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasBiayaUtamaRekon = _dp("hasBiayaUtamaRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasNetoUtamaRekon = _dp("hasNetoUtamaRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasNetoSekunderRekon = _dp("hasNetoSekunderRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasPTKPRekon = _dp("hasPTKPRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilBiayaJabatanRekon = _dp("hasilBiayaJabatanRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilNetoUtamaRekon = _dp("hasilNetoUtamaRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilTotalNetoRekon = _dp("hasilTotalNetoRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilPKPRekon = _dp("hasilPKPRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilPPh17Rekon = _dp("hasilPPh17Rekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilMaxLapisanPPh17Rekon = _dp("hasilMaxLapisanPPh17Rekon", [EvaluasiRekonsiliasi], [int])
        hasilTopLapisanDasarRekon = _dp("hasilTopLapisanDasarRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilTopLapisanPPhRekon = _dp("hasilTopLapisanPPhRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilLapisanPPh17Rekon = _dp("hasilLapisanPPh17Rekon", [EvaluasiRekonsiliasi], [str])
        hasPPhTerutangRekon = _dp("hasPPhTerutangRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasKreditPPh21Rekon = _dp("hasKreditPPh21Rekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasKreditPPh25Rekon = _dp("hasKreditPPh25Rekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasKreditPPhLainRekon = _dp("hasKreditPPhLainRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilTotalKreditRekon = _dp("hasilTotalKreditRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilPPh29KurangBayarRekon = _dp("hasilPPh29KurangBayarRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilPPh28ALebihBayarRekon = _dp("hasilPPh28ALebihBayarRekon", [EvaluasiRekonsiliasi], [NonNegFloat])
        hasilStatusRekonsiliasiKode = _dp("hasilStatusRekonsiliasiKode", [EvaluasiRekonsiliasi], [str])
        hasilSelisihRekonsiliasiIDR = _dp("hasilSelisihRekonsiliasiIDR", [EvaluasiRekonsiliasi], [NonNegFloat])

        # Koreksi Fiskal, Penyusutan, Kompensasi Rugi, PPh Badan & Kredit Pajak
        hasNilaiKomersialPos = _dp("hasNilaiKomersialPos", [PosKoreksiFiskal], [NonNegFloat])
        memilikiDaftarNominatif = _dp("memilikiDaftarNominatif", [PosBiayaPromosi], [bool])
        memenuhiSyaratPMK105 = _dp("memenuhiSyaratPMK105", [PosPiutangTakTertagih], [bool])
        hasNilaiNaturaDeductible = _dp("hasNilaiNaturaDeductible", [PosNatura], [NonNegFloat])
        hasLabaFiskalTahunLalu = _dp("hasLabaFiskalTahunLalu", [PosSumbangan], [float])
        hasUtangRataRata = _dp("hasUtangRataRata", [PosBungaPinjamanDER], [NonNegFloat])
        hasModalRataRata = _dp("hasModalRataRata", [PosBungaPinjamanDER], [float])
        hasBiayaBungaPinjaman = _dp("hasBiayaBungaPinjaman", [PosBungaPinjamanDER], [NonNegFloat])
        isVokasiDisetujui = _dp("isVokasiDisetujui", [PosVokasi200], [bool])
        hasilKoreksiFiskalPos = _dp("hasilKoreksiFiskalPos", [PosKoreksiFiskal], [float])
        isPosFiskalPertama = _dp("isPosFiskalPertama", [PosKoreksiFiskal], [bool])
        urutanPosFiskalBerikutnya_flag = None  # already ObjectProperty
        isPosFiskalTerakhir = _dp("isPosFiskalTerakhir", [PosKoreksiFiskal], [bool])
        akumKoreksiFiskal = _dp("akumKoreksiFiskal", [PosKoreksiFiskal], [float])
        hasilTotalKoreksiFiskal = _dp("hasilTotalKoreksiFiskal", [Badan], [float])

        hasMetodePenyusutan = _dp("hasMetodePenyusutan", [AsetFiskal], [str])
        hasTarifPenyusutanPersen = _dp("hasTarifPenyusutanPersen", [AsetFiskal], [float])
        hasHargaPerolehan = _dp("hasHargaPerolehan", [AsetFiskal], [NonNegFloat])
        hasNilaiSisaBukuFiskal = _dp("hasNilaiSisaBukuFiskal", [AsetFiskal], [NonNegFloat])
        hasBulanPakaiTahunIni = _dp("hasBulanPakaiTahunIni", [AsetFiskal], [int])
        isTahunAkhirManfaat = _dp("isTahunAkhirManfaat", [AsetFiskal], [bool])
        hasPenyusutanKomersialAset = _dp("hasPenyusutanKomersialAset", [AsetFiskal], [NonNegFloat])
        hasilPenyusutanFiskalAset = _dp("hasilPenyusutanFiskalAset", [AsetFiskal], [NonNegFloat])
        hasilKoreksiPenyusutanAset = _dp("hasilKoreksiPenyusutanAset", [AsetFiskal], [float])
        isAsetPertama = _dp("isAsetPertama", [AsetFiskal], [bool])
        isAsetTerakhir = _dp("isAsetTerakhir", [AsetFiskal], [bool])
        akumPenyusutanFiskal = _dp("akumPenyusutanFiskal", [AsetFiskal], [NonNegFloat])
        akumKoreksiPenyusutan = _dp("akumKoreksiPenyusutan", [AsetFiskal], [float])
        hasilTotalPenyusutanFiskal = _dp("hasilTotalPenyusutanFiskal", [Badan], [NonNegFloat])
        hasilTotalKoreksiPenyusutan = _dp("hasilTotalKoreksiPenyusutan", [Badan], [float])

        hasUsiaKerugianTahun = _dp("hasUsiaKerugianTahun", [PosKompensasiKerugian], [int])
        hasNilaiKerugianTahun = _dp("hasNilaiKerugianTahun", [PosKompensasiKerugian], [NonNegFloat])
        hasilKerugianLayak = _dp("hasilKerugianLayak", [PosKompensasiKerugian], [NonNegFloat])
        isRugiPertama = _dp("isRugiPertama", [PosKompensasiKerugian], [bool])
        isRugiTerakhir = _dp("isRugiTerakhir", [PosKompensasiKerugian], [bool])
        akumKompensasiRugi = _dp("akumKompensasiRugi", [PosKompensasiKerugian], [NonNegFloat])
        hasilTotalKompensasiKerugian = _dp("hasilTotalKompensasiKerugian", [Badan], [NonNegFloat])

        isPakaiKoreksiFiskal = _dp("isPakaiKoreksiFiskal", [Badan], [bool])
        isAdaEntitasKoreksi = _dp("isAdaEntitasKoreksi", [Badan], [bool])
        isAdaEntitasAset = _dp("isAdaEntitasAset", [Badan], [bool])
        isAdaEntitasRugi = _dp("isAdaEntitasRugi", [Badan], [bool])
        hasLabaKomersial = _dp("hasLabaKomersial", [Badan], [float])
        hasTotalKoreksiFiskalInput = _dp("hasTotalKoreksiFiskalInput", [Badan], [float])
        hasTotalKoreksiPenyusutanInput = _dp("hasTotalKoreksiPenyusutanInput", [Badan], [float])
        hasTotalKompensasiRugiInput = _dp("hasTotalKompensasiRugiInput", [Badan], [NonNegFloat])
        hasilLabaNetoFiskal = _dp("hasilLabaNetoFiskal", [Badan], [float])
        hasilPKPBadan = _dp("hasilPKPBadan", [Badan], [NonNegFloat])
        hasilPPhBadanBruto = _dp("hasilPPhBadanBruto", [Badan], [NonNegFloat])
        hasilPenghematanPasal31E = _dp("hasilPenghematanPasal31E", [Badan], [NonNegFloat])
        isLayakTaxHolidayFlag = _dp("isLayakTaxHolidayFlag", [Badan], [bool])
        hasilPPhBadanSetelahFasilitas = _dp("hasilPPhBadanSetelahFasilitas", [Badan], [NonNegFloat])
        isBPTReinvested = _dp("isBPTReinvested", [Badan], [bool])
        hasTarifBPTPersen = _dp("hasTarifBPTPersen", [Badan], [PctFloat])
        hasilBranchProfitTax = _dp("hasilBranchProfitTax", [Badan], [NonNegFloat])

        hasPenghasilanLNKredit = _dp("hasPenghasilanLNKredit", [KreditPajakTahunan], [NonNegFloat])
        hasPajakDibayarLN = _dp("hasPajakDibayarLN", [KreditPajakTahunan], [NonNegFloat])
        hasKreditPPh22 = _dp("hasKreditPPh22", [KreditPajakTahunan], [NonNegFloat])
        hasKreditPPh23 = _dp("hasKreditPPh23", [KreditPajakTahunan], [NonNegFloat])
        hasKreditPPh25 = _dp("hasKreditPPh25", [KreditPajakTahunan], [NonNegFloat])
        hasPPhTerutangKredit = _dp("hasPPhTerutangKredit", [KreditPajakTahunan], [NonNegFloat])
        hasPKPGlobalKredit = _dp("hasPKPGlobalKredit", [KreditPajakTahunan], [NonNegFloat])
        hasBatasKreditPPh24 = _dp("hasBatasKreditPPh24", [KreditPajakTahunan], [NonNegFloat])
        hasilKreditPPh24Diakui = _dp("hasilKreditPPh24Diakui", [KreditPajakTahunan], [NonNegFloat])
        hasilKreditPotput22_23_24 = _dp("hasilKreditPotput22_23_24", [KreditPajakTahunan], [NonNegFloat])
        hasilTotalKreditBadan = _dp("hasilTotalKreditBadan", [KreditPajakTahunan], [NonNegFloat])
        hasilPPh29KurangBayar = _dp("hasilPPh29KurangBayar", [Badan], [NonNegFloat])
        hasilPPh28ALebihBayar = _dp("hasilPPh28ALebihBayar", [Badan], [NonNegFloat])
        hasilAngsuranPPh25Bulanan = _dp("hasilAngsuranPPh25Bulanan", [Badan], [NonNegFloat])

        # TP Doc & Pillar Two & PP 55
        hasOmzetTP = _dp("hasOmzetTP", [EvaluasiTransferPricing], [NonNegFloat])
        hasTransaksiAfiliasiBarang = _dp("hasTransaksiAfiliasiBarang", [EvaluasiTransferPricing], [NonNegFloat])
        hasTransaksiAfiliasiJasa = _dp("hasTransaksiAfiliasiJasa", [EvaluasiTransferPricing], [NonNegFloat])
        isAdaTransaksiAfiliasi = _dp("isAdaTransaksiAfiliasi", [EvaluasiTransferPricing], [bool])
        isAfiliasiTarifRendah = _dp("isAfiliasiTarifRendah", [EvaluasiTransferPricing], [bool])
        hasOmzetKonsolidasiGrupIDR = _dp("hasOmzetKonsolidasiGrupIDR", [EvaluasiTransferPricing], [NonNegFloat])
        hasilWajibTPDoc = _dp("hasilWajibTPDoc", [EvaluasiTransferPricing], [bool])
        hasilWajibCbCR = _dp("hasilWajibCbCR", [EvaluasiTransferPricing], [bool])

        hasOmzetGrupEUR = _dp("hasOmzetGrupEUR", [EvaluasiPillarTwo], [NonNegFloat])
        hasGloBEIncomeIDR = _dp("hasGloBEIncomeIDR", [EvaluasiPillarTwo], [NonNegFloat])
        hasCoveredTaxesIDR = _dp("hasCoveredTaxesIDR", [EvaluasiPillarTwo], [NonNegFloat])
        hasSBIEIDR = _dp("hasSBIEIDR", [EvaluasiPillarTwo], [NonNegFloat])
        hasilGloBEETRPct = _dp("hasilGloBEETRPct", [EvaluasiPillarTwo], [float])
        hasilTopUpTaxPillarTwoIDR = _dp("hasilTopUpTaxPillarTwoIDR", [EvaluasiPillarTwo], [NonNegFloat])

        hasJenisWPPP55 = _dp("hasJenisWPPP55", [EvaluasiPP55], [str])
        hasStatusKawinPP55 = _dp("hasStatusKawinPP55", [EvaluasiPP55], [str])
        hasOmzetWPPP55 = _dp("hasOmzetWPPP55", [EvaluasiPP55], [NonNegFloat])
        hasOmzetPasanganPP55 = _dp("hasOmzetPasanganPP55", [EvaluasiPP55], [NonNegFloat])
        hasOmzetPTPeroranganPP55 = _dp("hasOmzetPTPeroranganPP55", [EvaluasiPP55], [NonNegFloat])
        hasOmzetOPPemilikPP55 = _dp("hasOmzetOPPemilikPP55", [EvaluasiPP55], [NonNegFloat])
        hasTahunPajakPP55 = _dp("hasTahunPajakPP55", [EvaluasiPP55], [int])
        hasTahunMulaiPP55 = _dp("hasTahunMulaiPP55", [EvaluasiPP55], [int])
        hasTahunTerdaftarKoperasiPP55 = _dp("hasTahunTerdaftarKoperasiPP55", [EvaluasiPP55], [int])
        hasMasaBerlakuSelesaiTahun = _dp("hasMasaBerlakuSelesaiTahun", [EvaluasiPP55], [int])
        hasOmzetGabunganExplicitPP55 = _dp("hasOmzetGabunganExplicitPP55", [EvaluasiPP55], [float])
        isPekerjaanBebasSekunderPP55 = _dp("isPekerjaanBebasSekunderPP55", [EvaluasiPP55], [bool])
        isBukanUsahaPP55 = _dp("isBukanUsahaPP55", [EvaluasiPP55], [bool])
        isMemilihTarifUmumPP55 = _dp("isMemilihTarifUmumPP55", [EvaluasiPP55], [bool])
        isKenaPasal57_2b = _dp("isKenaPasal57_2b", [EvaluasiPP55], [bool])
        isMendapatFasilitas31A_KEK = _dp("isMendapatFasilitas31A_KEK", [EvaluasiPP55], [bool])
        isSubjekPP55Sah = _dp("isSubjekPP55Sah", [EvaluasiPP55], [bool])
        isBadanNonKoperasiPP55 = _dp("isBadanNonKoperasiPP55", [EvaluasiPP55], [bool])
        hasilPraLolosPP55 = _dp("hasilPraLolosPP55", [EvaluasiPP55], [bool])
        hasilMasaPeralihanPP55Selesai = _dp("hasilMasaPeralihanPP55Selesai", [EvaluasiPP55], [int])
        hasilTahunSelesaiPP55 = _dp("hasilTahunSelesaiPP55", [EvaluasiPP55], [int])
        hasilPP55OmzetAgregat = _dp("hasilPP55OmzetAgregat", [EvaluasiPP55], [NonNegFloat])
        hasilPP55Eligible = _dp("hasilPP55Eligible", [EvaluasiPP55], [bool])
        hasilPP55StatusKode = _dp("hasilPP55StatusKode", [EvaluasiPP55], [str])
        hasilPP55AlasanKode = _dp("hasilPP55AlasanKode", [EvaluasiPP55], [str])
        isDiskualifikasiBentukMasaPP55 = _dp("isDiskualifikasiBentukMasaPP55", [EvaluasiPP55], [bool])

        # PPh Potput & Sektor Khusus
        hasJenisObjekPotput = _dp("hasJenisObjekPotput", [TransaksiPemotonganPPh], [str])
        hasBrutoPotput = _dp("hasBrutoPotput", [TransaksiPemotonganPPh], [NonNegFloat])
        isPenerimaTanpaNPWP = _dp("isPenerimaTanpaNPWP", [TransaksiPemotonganPPh], [bool])
        isMemilikiSKD_DGT = _dp("isMemilikiSKD_DGT", [TransaksiPPh26], [bool])
        hasTarifP3BInput = _dp("hasTarifP3BInput", [TransaksiPPh26], [PctFloat])
        hasPokokDepositoTrans = _dp("hasPokokDepositoTrans", [TransaksiPPhFinal4_2], [NonNegFloat])
        hasPengaliNonNPWP = _dp("hasPengaliNonNPWP", [TransaksiPemotonganPPh], [float])
        hasTarifPotputPersen = _dp("hasTarifPotputPersen", [TransaksiPemotonganPPh], [float])
        hasilPPhPotput = _dp("hasilPPhPotput", [TransaksiPemotonganPPh], [NonNegFloat])
        isPotputPertama = _dp("isPotputPertama", [TransaksiPemotonganPPh], [bool])
        isPotputTerakhir = _dp("isPotputTerakhir", [TransaksiPemotonganPPh], [bool])
        akumPPhPotput = _dp("akumPPhPotput", [TransaksiPemotonganPPh], [NonNegFloat])
        hasilTotalPPhPotput = _dp("hasilTotalPPhPotput", [WajibPajak], [NonNegFloat])

        # PPN & PPnBM
        hasHargaJualPPN = _dp("hasHargaJualPPN", [TransaksiPPN], [NonNegFloat])
        hasTarifPPnBMPersen = _dp("hasTarifPPnBMPersen", [TransaksiPPN], [float])
        hasTarifBesaranTertentuPersen = _dp("hasTarifBesaranTertentuPersen", [TransaksiBesaranTertentu], [PctFloat])
        hasTarifPPNDTPPersen = _dp("hasTarifPPNDTPPersen", [TransaksiKBLDTP], [PctFloat])
        hasNilaiPPNMasukanInput = _dp("hasNilaiPPNMasukanInput", [PerolehanBKPJKP], [NonNegFloat])
        isFakturPajakLengkap = _dp("isFakturPajakLengkap", [PerolehanBKPJKP], [bool])
        isBerhubungan3M = _dp("isBerhubungan3M", [PerolehanBKPJKP], [bool])
        isBukanKendaraanDibatasi = _dp("isBukanKendaraanDibatasi", [PerolehanBKPJKP], [bool])
        hasUsiaFakturBulan = _dp("hasUsiaFakturBulan", [PerolehanBKPJKP], [int])
        isBukanSkemaBesaranTertentu = _dp("isBukanSkemaBesaranTertentu", [PerolehanBKPJKP], [bool])
        hasilDPP_PPN = _dp("hasilDPP_PPN", [TransaksiPPN], [NonNegFloat])
        hasilPPNKeluaranTrans = _dp("hasilPPNKeluaranTrans", [TransaksiPPN], [NonNegFloat])
        hasilPMKreditableTrans = _dp("hasilPMKreditableTrans", [TransaksiPPN], [NonNegFloat])
        hasilPMNonKreditableTrans = _dp("hasilPMNonKreditableTrans", [PerolehanBKPJKP], [NonNegFloat])
        hasilPPnBMTrans = _dp("hasilPPnBMTrans", [TransaksiPPN], [NonNegFloat])
        hasilPPNDTPTrans = _dp("hasilPPNDTPTrans", [TransaksiPPN], [NonNegFloat])
        isTransaksiPPNPertama = _dp("isTransaksiPPNPertama", [TransaksiPPN], [bool])
        isTransaksiPPNTerakhir = _dp("isTransaksiPPNTerakhir", [TransaksiPPN], [bool])
        akumPK_PPN = _dp("akumPK_PPN", [TransaksiPPN], [NonNegFloat])
        akumPM_PPN = _dp("akumPM_PPN", [TransaksiPPN], [NonNegFloat])
        akumPPnBM = _dp("akumPPnBM", [TransaksiPPN], [NonNegFloat])
        hasilTotalPPNKeluaran = _dp("hasilTotalPPNKeluaran", [WajibPajak], [NonNegFloat])
        hasilTotalPPNMasukanKreditable = _dp("hasilTotalPPNMasukanKreditable", [WajibPajak], [NonNegFloat])
        hasilTotalPPnBM = _dp("hasilTotalPPnBM", [WajibPajak], [NonNegFloat])
        hasilPPNKurangBayar = _dp("hasilPPNKurangBayar", [WajibPajak], [NonNegFloat])
        hasilPPNLebihBayar = _dp("hasilPPNLebihBayar", [WajibPajak], [NonNegFloat])

        # PBB P3L & Daerah HKPD
        isPakaiNJOPTKPDefault = _dp("isPakaiNJOPTKPDefault", [ObjekPBB_P3L], [bool])
        hasNJOPTKPObjekInput = _dp("hasNJOPTKPObjekInput", [ObjekPBB], [NonNegFloat])
        hasNJOPTKPPBBEfektif = _dp("hasNJOPTKPPBBEfektif", [ObjekPBB_P3L], [NonNegFloat])
        hasNJOPBumiP3L = _dp("hasNJOPBumiP3L", [ObjekPBB_P3L], [NonNegFloat])
        hasNJOPBangunanP3L = _dp("hasNJOPBangunanP3L", [ObjekPBB_P3L], [NonNegFloat])
        hasNJOPTotalP2 = _dp("hasNJOPTotalP2", [ObjekPBB_P2], [NonNegFloat])
        hasKodeTarifKhususPBB = _dp("hasKodeTarifKhususPBB", [ObjekPBB_P2], [str])
        hasTarifPBBP2Persen = _dp("hasTarifPBBP2Persen", [ObjekPBB_P2], [PctFloat])
        hasNJKPPBBPersen = _dp("hasNJKPPBBPersen", [ObjekPBB], [PctFloat])
        hasilNJOPBersihPBB = _dp("hasilNJOPBersihPBB", [ObjekPBB], [NonNegFloat])
        hasilPBBTerutang = _dp("hasilPBBTerutang", [ObjekPBB], [NonNegFloat])
        isObjekP3LPertama = _dp("isObjekP3LPertama", [ObjekPBB_P3L], [bool])
        isObjekP3LTerakhir = _dp("isObjekP3LTerakhir", [ObjekPBB_P3L], [bool])
        akumPBBP3L = _dp("akumPBBP3L", [ObjekPBB_P3L], [NonNegFloat])
        hasilTotalPBBP3L = _dp("hasilTotalPBBP3L", [WajibPajak], [NonNegFloat])
        isObjekP2Pertama = _dp("isObjekP2Pertama", [ObjekPBB_P2], [bool])
        isObjekP2Terakhir = _dp("isObjekP2Terakhir", [ObjekPBB_P2], [bool])
        akumPBBP2 = _dp("akumPBBP2", [ObjekPBB_P2], [NonNegFloat])
        hasilTotalPBBP2 = _dp("hasilTotalPBBP2", [WajibPajak], [NonNegFloat])

        hasNJKB = _dp("hasNJKB", [KendaraanBermotor], [NonNegFloat])
        hasBobotKendaraan = _dp("hasBobotKendaraan", [KendaraanBermotor], [float])
        hasTarifPKBPersen = _dp("hasTarifPKBPersen", [KendaraanBermotor], [PctFloat])
        hasTarifOpsenPKBPersen = _dp("hasTarifOpsenPKBPersen", [KendaraanBermotor], [PctFloat])
        kepemilikanKendaraanKe = _dp("kepemilikanKendaraanKe", [KendaraanBermotor], [int])
        hasilPKBPokok = _dp("hasilPKBPokok", [KendaraanBermotor], [NonNegFloat])
        hasilOpsenPKB = _dp("hasilOpsenPKB", [KendaraanBermotor], [NonNegFloat])
        hasilTotalKendaraan = _dp("hasilTotalKendaraan", [KendaraanBermotor], [NonNegFloat])
        isKendaraanPertama = _dp("isKendaraanPertama", [KendaraanBermotor], [bool])
        isKendaraanTerakhir = _dp("isKendaraanTerakhir", [KendaraanBermotor], [bool])
        akumPKBPokok = _dp("akumPKBPokok", [KendaraanBermotor], [NonNegFloat])
        akumOpsenPKB = _dp("akumOpsenPKB", [KendaraanBermotor], [NonNegFloat])
        akumTotalKendaraan = _dp("akumTotalKendaraan", [KendaraanBermotor], [NonNegFloat])
        hasilTotalPKBPokok = _dp("hasilTotalPKBPokok", [WajibPajak], [NonNegFloat])
        hasilTotalOpsenPKB = _dp("hasilTotalOpsenPKB", [WajibPajak], [NonNegFloat])
        hasilTotalPKBDanOpsen = _dp("hasilTotalPKBDanOpsen", [WajibPajak], [NonNegFloat])

        hasNPOP = _dp("hasNPOP", [TransaksiPerolehanProperti], [NonNegFloat])
        hasNPOPTKP = _dp("hasNPOPTKP", [TransaksiPerolehanProperti], [NonNegFloat])
        hasTarifBPHTBPersen = _dp("hasTarifBPHTBPersen", [TransaksiPerolehanProperti], [PctFloat])
        hasilBPHTBTerutang = _dp("hasilBPHTBTerutang", [TransaksiPerolehanProperti], [NonNegFloat])
        isPropertiPertama = _dp("isPropertiPertama", [TransaksiPerolehanProperti], [bool])
        isPropertiTerakhir = _dp("isPropertiTerakhir", [TransaksiPerolehanProperti], [bool])
        akumBPHTB = _dp("akumBPHTB", [TransaksiPerolehanProperti], [NonNegFloat])
        hasilTotalBPHTB = _dp("hasilTotalBPHTB", [WajibPajak], [NonNegFloat])

        hasNilaiObjekDaerah = _dp("hasNilaiObjekDaerah", [TransaksiPajakDaerahLain], [NonNegFloat])
        hasTarifDaerahPersen = _dp("hasTarifDaerahPersen", [TransaksiPajakDaerahLain], [PctFloat])
        hasTarifOpsenDaerahPersen = _dp("hasTarifOpsenDaerahPersen", [TransaksiPajakDaerahLain], [PctFloat])
        isListrikDihasilkanSendiri = _dp("isListrikDihasilkanSendiri", [TransaksiPBJT_ListrikIndustri], [bool])
        isSpaKesehatanTradisionalTrans = _dp("isSpaKesehatanTradisionalTrans", [TransaksiPBJT_HiburanKhusus], [bool])
        hasilPajakDaerahPokok = _dp("hasilPajakDaerahPokok", [TransaksiPajakDaerahLain], [NonNegFloat])
        hasilOpsenPajakDaerah = _dp("hasilOpsenPajakDaerah", [TransaksiPajakDaerahLain], [NonNegFloat])
        hasilTotalPajakDaerahTrans = _dp("hasilTotalPajakDaerahTrans", [TransaksiPajakDaerahLain], [NonNegFloat])
        isDaerahPertama = _dp("isDaerahPertama", [TransaksiPajakDaerahLain], [bool])
        isDaerahTerakhir = _dp("isDaerahTerakhir", [TransaksiPajakDaerahLain], [bool])
        akumPajakDaerah = _dp("akumPajakDaerah", [TransaksiPajakDaerahLain], [NonNegFloat])
        hasilTotalPajakDaerahLain = _dp("hasilTotalPajakDaerahLain", [WajibPajak], [NonNegFloat])

        # KUP Denda Tetap, Sanksi Bunga Dinamis & Risk RP-01..RP-10
        hasilDendaSPTTahunan = _dp("hasilDendaSPTTahunan", [WajibPajak], [NonNegFloat])
        hasilDendaSPTMasaPPN = _dp("hasilDendaSPTMasaPPN", [WajibPajak], [NonNegFloat])
        hasilDendaAdminSPT = _dp("hasilDendaAdminSPT", [WajibPajak], [NonNegFloat])
        hasPokokKenaikan75 = _dp("hasPokokKenaikan75", [WajibPajak], [NonNegFloat])
        hasPokokSengketa = _dp("hasPokokSengketa", [WajibPajak], [NonNegFloat])
        hasilSanksiKenaikan75 = _dp("hasilSanksiKenaikan75", [WajibPajak], [NonNegFloat])
        hasilSanksiKeberatan30 = _dp("hasilSanksiKeberatan30", [WajibPajak], [NonNegFloat])
        hasilSanksiBanding60 = _dp("hasilSanksiBanding60", [WajibPajak], [NonNegFloat])

        isPakaiSukuBungaDefault = _dp("isPakaiSukuBungaDefault", [EvaluasiSanksiBungaKUP], [bool])
        hasSukuBungaInput = _dp("hasSukuBungaInput", [EvaluasiSanksiBungaKUP], [float])
        hasSukuBungaEfektif = _dp("hasSukuBungaEfektif", [EvaluasiSanksiBungaKUP], [float])
        hasPokokKurangBayar = _dp("hasPokokKurangBayar", [EvaluasiSanksiBungaKUP], [NonNegFloat])
        hasBulanTerlambat = _dp("hasBulanTerlambat", [EvaluasiSanksiBungaKUP], [float])
        hasBulanEfektif = _dp("hasBulanEfektif", [EvaluasiSanksiBungaKUP], [float])
        hasUpliftPersen = _dp("hasUpliftPersen", [EvaluasiSanksiBungaKUP], [float])
        hasTarifBungaBulananPersen = _dp("hasTarifBungaBulananPersen", [EvaluasiSanksiBungaKUP], [float])
        hasilSanksiBungaKUP = _dp("hasilSanksiBungaKUP", [EvaluasiSanksiBungaKUP], [NonNegFloat])
        isSanksiPertama = _dp("isSanksiPertama", [EvaluasiSanksiBungaKUP], [bool])
        isSanksiTerakhir = _dp("isSanksiTerakhir", [EvaluasiSanksiBungaKUP], [bool])
        akumSanksiBungaKUP = _dp("akumSanksiBungaKUP", [EvaluasiSanksiBungaKUP], [NonNegFloat])
        hasilTotalSanksiBungaKUP = _dp("hasilTotalSanksiBungaKUP", [WajibPajak], [NonNegFloat])
        isAdaEvaluasiSanksiKUP = _dp("isAdaEvaluasiSanksiKUP", [WajibPajak], [bool])

        isPKPStatusInput = _dp("isPKPStatusInput", [WajibPajak], [bool])
        isEksporJasaMurni = _dp("isEksporJasaMurni", [WajibPajak], [bool])
        isPekerjaanBebasFlag = _dp("isPekerjaanBebasFlag", [WajibPajak], [bool])
        isMemanfaatkanPP55Flag = _dp("isMemanfaatkanPP55Flag", [WajibPajak], [bool])
        isMemilihNPPNFlag = _dp("isMemilihNPPNFlag", [WajibPajak], [bool])
        isMasaPP55HabisFlag = _dp("isMasaPP55HabisFlag", [WajibPajak], [bool])
        isBadanPP55DiskualifikasiWP = _dp("isBadanPP55DiskualifikasiWP", [WajibPajak], [bool])
        isNPPNRiskAbsent = _dp("isNPPNRiskAbsent", [WajibPajak], [bool])
        isRP04RiskAbsent = _dp("isRP04RiskAbsent", [WajibPajak], [bool])
        isRP05RiskAbsent = _dp("isRP05RiskAbsent", [WajibPajak], [bool])
        isRP06RiskAbsent = _dp("isRP06RiskAbsent", [WajibPajak], [bool])
        isAdaOmzetGrupEksplisit = _dp("isAdaOmzetGrupEksplisit", [WajibPajak], [bool])
        hasOmzetGrupOPPTP = _dp("hasOmzetGrupOPPTP", [WajibPajak], [NonNegFloat])
        hasJumlahPTPeroranganDimiliki = _dp("hasJumlahPTPeroranganDimiliki", [WajibPajak], [int])
        isStatusPHMTFlag = _dp("isStatusPHMTFlag", [WajibPajak], [bool])
        hasOmzetPasanganIDR = _dp("hasOmzetPasanganIDR", [WajibPajak], [NonNegFloat])
        isMembebankanSuapFlag = _dp("isMembebankanSuapFlag", [WajibPajak], [bool])
        hasBiayaSuapGratifikasiIDR = _dp("hasBiayaSuapGratifikasiIDR", [WajibPajak], [NonNegFloat])
        hasBulanTerlambatSPTWP = _dp("hasBulanTerlambatSPTWP", [WajibPajak], [float])
        isSelisihEkualisasiFlag = _dp("isSelisihEkualisasiFlag", [WajibPajak], [bool])
        hasSelisihEkualisasiIDR = _dp("hasSelisihEkualisasiIDR", [WajibPajak], [NonNegFloat])
        isTidakMemotongPotputFlag = _dp("isTidakMemotongPotputFlag", [WajibPajak], [bool])
        hasObjekPotputBelumPotongIDR = _dp("hasObjekPotputBelumPotongIDR", [WajibPajak], [NonNegFloat])
        hasTarifNormaPemeriksaanPersen = _dp("hasTarifNormaPemeriksaanPersen", [WajibPajak], [PctFloat])
        hasilNetoNormaPemeriksaanIDR = _dp("hasilNetoNormaPemeriksaanIDR", [WajibPajak], [NonNegFloat])

        hasilDampakRP01IDR = _dp("hasilDampakRP01IDR", [WajibPajak], [NonNegFloat])
        hasilDampakRP02IDR = _dp("hasilDampakRP02IDR", [WajibPajak], [NonNegFloat])
        hasilDampakRP03IDR = _dp("hasilDampakRP03IDR", [WajibPajak], [NonNegFloat])
        hasilDampakRP04IDR = _dp("hasilDampakRP04IDR", [WajibPajak], [NonNegFloat])
        hasilDampakRP05IDR = _dp("hasilDampakRP05IDR", [WajibPajak], [NonNegFloat])
        hasilDampakRP06IDR = _dp("hasilDampakRP06IDR", [WajibPajak], [NonNegFloat])
        hasilDampakRP07IDR = _dp("hasilDampakRP07IDR", [WajibPajak], [NonNegFloat])
        hasilDampakRP08IDR = _dp("hasilDampakRP08IDR", [WajibPajak], [NonNegFloat])
        hasilDampakRP09IDR = _dp("hasilDampakRP09IDR", [WajibPajak], [NonNegFloat])
        hasilDampakRP10IDR = _dp("hasilDampakRP10IDR", [WajibPajak], [NonNegFloat])
        hasilTotalDampakRisikoIDR = _dp("hasilTotalDampakRisikoIDR", [WajibPajak], [NonNegFloat])

        # ---- 8. Individu Referensi Inti (9 Domain Kanonik selaras kbr-data.ttl) ----
        Domain_A2_PPH_BADAN = DomainPajak("Domain_A2_PPH_BADAN", hasJudul="Domain PPh Badan & Fasilitas")
        Domain_B_PPN = DomainPajak("Domain_B_PPN", hasJudul="Domain PPN & PPnBM")
        Domain_C_PBB_HKPD = DomainPajak("Domain_C_PBB_HKPD", hasJudul="Domain PBB & HKPD")
        Domain_D_ADMIN_SANKSI = DomainPajak("Domain_D_ADMIN_SANKSI", hasJudul="Domain Administrasi KUP & Sanksi")
        Domain_PERDA_PDRD = DomainPajak("Domain_PERDA_PDRD", hasJudul="Domain Perda PDRD")
        Domain_FASILITAS_SEKTOR = DomainPajak("Domain_FASILITAS_SEKTOR", hasJudul="Domain Fasilitas Sektor")
        Domain_KEPABEANAN_CUKAI = DomainPajak("Domain_KEPABEANAN_CUKAI", hasJudul="Domain Kepabeanan & Cukai")
        Domain_PPH_OP_POTPUT = DomainPajak("Domain_PPH_OP_POTPUT", hasJudul="Domain PPh OP & Potput")
        Domain_PPH_FINAL_SEKTOR = DomainPajak("Domain_PPH_FINAL_SEKTOR", hasJudul="Domain PPh Final Sektor")

        Wilayah_DKI_Jakarta = WilayahDaerah("Wilayah_DKI_Jakarta")
        Wilayah_Jawa_Barat = WilayahDaerah("Wilayah_Jawa_Barat")
        Wilayah_Kota_Surabaya = WilayahDaerah("Wilayah_Kota_Surabaya")
        Wilayah_Kota_Semarang = WilayahDaerah("Wilayah_Kota_Semarang")
        Wilayah_Prov_Bali = WilayahDaerah("Wilayah_Prov_Bali")
        Wilayah_Nasional_NonDKI = WilayahDaerah("Wilayah_Nasional_NonDKI")

        PTKP_SPECS = [
            ("PTKP_TK_0", 54_000_000.0, "TK/0"),
            ("PTKP_TK_1", 58_500_000.0, "TK/1"),
            ("PTKP_TK_2", 63_000_000.0, "TK/2"),
            ("PTKP_TK_3", 67_500_000.0, "TK/3"),
            ("PTKP_K_0", 58_500_000.0, "K/0"),
            ("PTKP_K_1", 63_000_000.0, "K/1"),
            ("PTKP_K_2", 67_500_000.0, "K/2"),
            ("PTKP_K_3", 72_000_000.0, "K/3"),
        ]
        ptkp_inds = []
        for pname, pval, plbl in PTKP_SPECS:
            p = KategoriPTKP(pname)
            p.nilaiPTKP = pval
            p.hasNominalRupiah = pval
            p.hasJudul = plbl
            p.label = [f"PTKP {plbl}"]
            ptkp_inds.append(p)
        def _all_diff(xs):
            with target_onto:
                return AllDifferent(xs, ontology=target_onto)

        _all_diff(ptkp_inds)

        ter_a = KategoriTER("TER_A", hasJudul="TER Kategori A")
        ter_b = KategoriTER("TER_B", hasJudul="TER Kategori B")
        ter_c = KategoriTER("TER_C", hasJudul="TER Kategori C")
        _all_diff([ter_a, ter_b, ter_c])

        Status_PKP = StatusPKP("Status_PKP")
        Status_NonPKP = StatusPKP("Status_NonPKP")
        Metode_Pembukuan = MetodePencatatan("Metode_Pembukuan")
        Metode_Pencatatan = MetodePencatatan("Metode_Pencatatan")

        for jp in ["PegawaiTetap_Swasta", "PNS_TNI_Polri_Pejabat", "Pensiunan", "Dewan_Komisaris_Pengawas", "Mantan_Pegawai"]:
            PekerjaanPegawaiTetap(jp)
        PekerjaanPegawaiTidakTetap("Pegawai_Tidak_Tetap_Harian")
        PekerjaanPesertaKegiatan("Peserta_Kegiatan_Lomba_Seminar_Magang")
        for jb in [
            "Dokter", "Pengacara", "Akuntan", "Arsitek", "Konsultan", "Notaris_PPAT", "Penilai_Aktuaris",
            "Influencer_KontenKreator", "Seniman_Musisi_Aktor", "Olahragawan", "Pengajar_Pelatih_Pembicara",
            "Penulis_Peneliti_Penerjemah", "Agen_Iklan", "Pengelola_Proyek", "Perantara_Broker",
            "Sales_Penjaja_Barang", "Agen_Asuransi", "Distributor_MLM", "PekerjaBebas_Umum",
        ]:
            PekerjaanBebas(jb)
        for ju in [
            "Pedagang_ECommerce", "Pedagang_Ritel_Grosir", "Usaha_Kuliner_Warung",
            "Bengkel_Konveksi_Kerajinan", "Penyedia_Jasa_Umum", "PelakuUsaha_Umum",
        ]:
            UsahaDagangJasa(ju)

        # Individu ObjekPenghasilanFinal (backward compat Jenis_*)
        SewaTanahDanBangunan("Jenis_SewaTanahBangunan", hasJudul="Sewa Tanah dan/atau Bangunan")
        ObjekBungaDepositoTabunganUmum("Jenis_BungaDepositoTabungan", hasJudul="Bunga Deposito/Tabungan/SBI Umum")
        ObjekDepositoDHE_USD("Jenis_DepositoDHE_USD", hasJudul="Bunga Deposito Devisa Hasil Ekspor (DHE) USD")
        JasaKonstruksiPekerjaanKecilSBU("Jenis_JasaKonstruksi_Kecil_SBU", hasJudul="Jasa Konstruksi Kecil Bersertifikat SBU")
        JasaKonstruksiPekerjaanNonKecilSBU("Jenis_JasaKonstruksi_NonKecil_SBU", hasJudul="Jasa Konstruksi Menengah/Besar Bersertifikat SBU")
        JasaKonstruksiTerintegrasiSBU("Jenis_JasaKonstruksi_Terintegrasi_SBU", hasJudul="Jasa Konstruksi Terintegrasi Bersertifikat SBU")
        JasaKonstruksiPekerjaanTanpaSBU("Jenis_JasaKonstruksi_TanpaSBU", hasJudul="Jasa Konstruksi Pekerjaan Tanpa SBU")
        JasaKonstruksiTerintegrasiTanpaSBU("Jenis_JasaKonstruksi_Terintegrasi_TanpaSBU", hasJudul="Jasa Konstruksi Terintegrasi Tanpa SBU")
        JasaKonstruksiKonsultansiSBU("Jenis_JasaKonstruksi_Konsultansi_SBU", hasJudul="Jasa Konsultansi Konstruksi Bersertifikat SBU")
        JasaKonstruksiKonsultansiTanpaSBU("Jenis_JasaKonstruksi_Konsultansi_TanpaSBU", hasJudul="Jasa Konsultansi Konstruksi Tanpa SBU")
        PengalihanTanahBangunanUmum("Jenis_PengalihanTanahBangunan_Umum", hasJudul="Pengalihan Hak atas Tanah dan/atau Bangunan Umum")
        PengalihanRumahSederhanaDeveloper("Jenis_PengalihanRumahSederhana", hasJudul="Pengalihan Rumah Sederhana/Rusun oleh Developer")
        PengalihanKepadaPemerintahPenugasan("Jenis_PengalihanKepadaPemerintah", hasJudul="Pengalihan Tanah/Bangunan kepada Pemerintah")

        # ---- 9. Parameter Konstanta Fiskal & Regulasi/MK/SEMA Inti ----
        _ensure_putusan_mk_and_sema(ns)
        for pid, pval, pjudul, rid in FISCAL_PARAM_SPECS:
            row = legal_rules_map.get(rid, {})
            doc_id = row.get("doc_id") or rid.rsplit("-", 1)[0].replace("R-", "")
            loc = row.get("source_locator") or doc_id
            _get_or_create_pasal(ns, doc_id, loc)
            par = ParameterFiskal(pid)
            par.nilaiParameterFiskal = float(pval)
            par.hasJudul = pjudul
            par.hasSourceLocator = loc
            if row.get("source_quote"):
                par.hasSourceQuote = str(row["source_quote"])[:600]

        # ---- 10. Aksioma SROIQ(D) Lengkap ----
        AturanHukum.is_a.append(diaturDalamPasal.min(1, Pasal))
        Pasal.is_a.append(bagianDariRegulasi.exactly(1, Regulasi))
        TarifPajak.is_a.append(didasarkanPadaAturan.min(1, AturanHukum))

        DomainPajak.equivalent_to = [
            OneOf([
                Domain_A2_PPH_BADAN, Domain_B_PPN, Domain_C_PBB_HKPD,
                Domain_D_ADMIN_SANKSI, Domain_PERDA_PDRD, Domain_FASILITAS_SEKTOR,
                Domain_KEPABEANAN_CUKAI, Domain_PPH_OP_POTPUT, Domain_PPH_FINAL_SEKTOR,
            ])
        ]
        WilayahDaerah.equivalent_to = [
            OneOf([
                Wilayah_DKI_Jakarta, Wilayah_Jawa_Barat, Wilayah_Kota_Surabaya,
                Wilayah_Kota_Semarang, Wilayah_Prov_Bali, Wilayah_Nasional_NonDKI,
            ])
        ]

        SubjekPajakAktif.equivalent_to = [OrangPribadi | Badan]
        BadanDalamNegeri.equivalent_to = [Badan & Not(BadanUsahaTetap)]
        BadanTerbukaTbk.equivalent_to = [
            PT & isPerseroanTerbuka.value(True)
            & hasPersentaseSahamPublik.some(ConstrainedDatatype(float, min_inclusive=40.0))
            & hasJumlahPemegangSahamPublik.some(ConstrainedDatatype(int, min_inclusive=300))
            & hasHariTerpenuhiTbk.some(ConstrainedDatatype(int, min_inclusive=183))
        ]
        BadanNonTbk.equivalent_to = [Badan & Not(BadanTerbukaTbk)]
        BadanUMKM.equivalent_to = [
            (CV | Koperasi | (PT & isPerseroanPerorangan.value(True)))
            & isUMKM_PP55.value(True)
            & hasOmzetTahunan.some(ConstrainedDatatype(float, max_inclusive=4_800_000_000.0))
        ]
        OP_PelakuUsahaNonProfesi.equivalent_to = [OrangPribadi & memilikiPekerjaan.some(UsahaDagangJasa)]
        OP_UMKM_Bebas_500Jt.equivalent_to = [
            OP_PelakuUsahaNonProfesi & isUMKM_PP55.value(True)
            & hasOmzetTahunan.some(ConstrainedDatatype(float, max_inclusive=500_000_000.0))
        ]
        OP_UMKM_Final_PP55.equivalent_to = [
            OP_PelakuUsahaNonProfesi & isUMKM_PP55.value(True)
            & hasOmzetTahunan.some(ConstrainedDatatype(float, min_exclusive=500_000_000.0, max_inclusive=4_800_000_000.0))
        ]
        WajibPajakUMKM.equivalent_to = [BadanUMKM | OP_UMKM_Final_PP55]
        WajibPajakNonUMKM.equivalent_to = [WajibPajak & Not(WajibPajakUMKM)]
        BadanLayakPasal31E.equivalent_to = [
            BadanDalamNegeri & Not(BadanUMKM)
            & hasOmzetTahunan.some(ConstrainedDatatype(float, max_inclusive=50_000_000_000.0))
        ]
        BadanLayakTaxAllowance.equivalent_to = [
            BadanDalamNegeri & isBidangUsahaTaxAllowance.value(True)
            & isLokasiProvinsiMemenuhiTaxAllowance.value(True)
            & isPenanamanModalBaru.value(True)
        ]
        BadanLayakPadatKarya.equivalent_to = [
            BadanDalamNegeri & isIndustriPadatKarya.value(True) & isPenanamanModalBaru.value(True)
        ]

        def _th_base():
            return (
                BadanHukumIndonesia & isIndustriPionir.value(True)
                & isPenanamanModalBaru.value(True)
                & hasSuratKeteranganFiskal.value(True)
                & isBelumPernahPutusTaxHoliday.value(True)
            )

        LayakTaxHoliday_50Pct_5Thn.equivalent_to = [_th_base() & hasNilaiInvestasi.some(ConstrainedDatatype(float, min_inclusive=100e9, max_exclusive=500e9))]
        LayakTaxHoliday_100Pct_5Thn.equivalent_to = [_th_base() & hasNilaiInvestasi.some(ConstrainedDatatype(float, min_inclusive=500e9, max_exclusive=1e12))]
        LayakTaxHoliday_100Pct_7Thn.equivalent_to = [_th_base() & hasNilaiInvestasi.some(ConstrainedDatatype(float, min_inclusive=1e12, max_exclusive=5e12))]
        LayakTaxHoliday_100Pct_10Thn.equivalent_to = [_th_base() & hasNilaiInvestasi.some(ConstrainedDatatype(float, min_inclusive=5e12, max_exclusive=15e12))]
        LayakTaxHoliday_100Pct_15Thn.equivalent_to = [_th_base() & hasNilaiInvestasi.some(ConstrainedDatatype(float, min_inclusive=15e12, max_exclusive=30e12))]
        LayakTaxHoliday_100Pct_20Thn.equivalent_to = [_th_base() & hasNilaiInvestasi.some(ConstrainedDatatype(float, min_inclusive=30e12))]

        PengusahaKenaPajak.equivalent_to = [
            WajibPajak & hasOmzetTahunan.some(ConstrainedDatatype(float, min_exclusive=4_800_000_000.0))
        ]
        WP_TidakSelenggarakanPembukuan.equivalent_to = [
            WajibPajak & isTidakMenyelenggarakanPembukuanPencatatan.value(True)
        ]

        WP_Wilayah_DKI.equivalent_to = [WajibPajak & (berdomisiliDi.value(Wilayah_DKI_Jakarta) | isDomisiliDKI.value(True))]
        WP_Wilayah_Jabar.equivalent_to = [WajibPajak & berdomisiliDi.value(Wilayah_Jawa_Barat)]
        WP_Wilayah_Surabaya.equivalent_to = [WajibPajak & berdomisiliDi.value(Wilayah_Kota_Surabaya)]
        WP_Wilayah_Semarang.equivalent_to = [WajibPajak & berdomisiliDi.value(Wilayah_Kota_Semarang)]
        WP_Wilayah_Bali.equivalent_to = [WajibPajak & berdomisiliDi.value(Wilayah_Prov_Bali)]
        WP_Wilayah_Nasional_NonDKI.equivalent_to = [WajibPajak & berdomisiliDi.value(Wilayah_Nasional_NonDKI)]
        WP_Wilayah_NonDKI_Kendaraan.equivalent_to = [
            (WP_Wilayah_Jabar | WP_Wilayah_Surabaya | WP_Wilayah_Semarang | WP_Wilayah_Bali | WP_Wilayah_Nasional_NonDKI)
            & hasJumlahKendaraan.some(ConstrainedDatatype(int, min_inclusive=1))
        ]

        Badan_PemilikKendaraanDKI.equivalent_to = [WP_Wilayah_DKI & Badan & hasJumlahKendaraan.some(ConstrainedDatatype(int, min_inclusive=1))]
        Badan_PemilikKendaraanJabar.equivalent_to = [WP_Wilayah_Jabar & Badan & hasJumlahKendaraan.some(ConstrainedDatatype(int, min_inclusive=1))]

        OP_SubjekDalamNegeri.equivalent_to = [OrangPribadi & isSubjekLuarNegeri.value(False)]
        OP_SubjekLuarNegeri.equivalent_to = [OrangPribadi & isSubjekLuarNegeri.value(True)]
        OP_PekerjaBebas.equivalent_to = [OrangPribadi & memilikiPekerjaan.some(PekerjaanBebas)]
        OP_PekerjaBebas_LayakNPPN.equivalent_to = [OP_PekerjaBebas & hasOmzetTahunan.some(ConstrainedDatatype(float, max_exclusive=4_800_000_000.0))]
        OP_NPPN_Gugur_TelatLapor.equivalent_to = [OP_PekerjaBebas_LayakNPPN & isPemberitahuanNPPNTepatWaktu.value(False)]
        OP_WajibPembukuan.equivalent_to = [(OP_PekerjaBebas | OP_PelakuUsahaNonProfesi) & hasOmzetTahunan.some(ConstrainedDatatype(float, min_inclusive=4_800_000_000.0))]
        OP_PenerimaPPh21_PegawaiTetap.equivalent_to = [OrangPribadi & memilikiPekerjaan.some(PekerjaanPegawaiTetap)]
        OP_PenerimaPPh21_TidakTetap.equivalent_to = [OrangPribadi & memilikiPekerjaan.some(PekerjaanPegawaiTidakTetap)]
        OP_PesertaKegiatan.equivalent_to = [OrangPribadi & memilikiPekerjaan.some(PekerjaanPesertaKegiatan)]
        OP_MultiPemberiKerja.equivalent_to = [OP_PenerimaPPh21_PegawaiTetap & hasJumlahPemberiKerja.some(ConstrainedDatatype(int, min_inclusive=2))]
        OP_TER_Kategori_A.equivalent_to = [
            OP_PenerimaPPh21_PegawaiTetap
            & ((isKawin.value(False) & hasJumlahTanggungan.some(ConstrainedDatatype(int, min_inclusive=0, max_inclusive=1)))
               | (isKawin.value(True) & hasJumlahTanggungan.value(0)))
        ]
        OP_TER_Kategori_B.equivalent_to = [
            OP_PenerimaPPh21_PegawaiTetap
            & ((isKawin.value(False) & hasJumlahTanggungan.some(ConstrainedDatatype(int, min_inclusive=2, max_inclusive=3)))
               | (isKawin.value(True) & hasJumlahTanggungan.some(ConstrainedDatatype(int, min_inclusive=1, max_inclusive=2))))
        ]
        OP_TER_Kategori_C.equivalent_to = [OP_PenerimaPPh21_PegawaiTetap & isKawin.value(True) & hasJumlahTanggungan.value(3)]

        OP_PPh17_Layer1_5Pct.equivalent_to = [OrangPribadi & hasPenghasilanKenaPajakTahunan.some(ConstrainedDatatype(float, min_exclusive=0.0))]
        OP_PPh17_Layer2_15Pct.equivalent_to = [OrangPribadi & hasPenghasilanKenaPajakTahunan.some(ConstrainedDatatype(float, min_exclusive=60_000_000.0))]
        OP_PPh17_Layer3_25Pct.equivalent_to = [OrangPribadi & hasPenghasilanKenaPajakTahunan.some(ConstrainedDatatype(float, min_exclusive=250_000_000.0))]
        OP_PPh17_Layer4_30Pct.equivalent_to = [OrangPribadi & hasPenghasilanKenaPajakTahunan.some(ConstrainedDatatype(float, min_exclusive=500_000_000.0))]
        OP_PPh17_Layer5_35Pct.equivalent_to = [OrangPribadi & hasPenghasilanKenaPajakTahunan.some(ConstrainedDatatype(float, min_exclusive=5_000_000_000.0))]

        for k, cls in [(1, OP_KendaraanKe1_DKI), (2, OP_KendaraanKe2_DKI), (3, OP_KendaraanKe3_DKI), (4, OP_KendaraanKe4_DKI)]:
            cls.equivalent_to = [WP_Wilayah_DKI & OrangPribadi & isMilikPribadi.value(True) & hasJumlahKendaraan.value(k)]
        OP_KendaraanKe5Plus_DKI.equivalent_to = [WP_Wilayah_DKI & OrangPribadi & isMilikPribadi.value(True) & hasJumlahKendaraan.some(ConstrainedDatatype(int, min_inclusive=5))]
        for k, cls in [(1, OP_KendaraanKe1_Jabar), (2, OP_KendaraanKe2_Jabar), (3, OP_KendaraanKe3_Jabar), (4, OP_KendaraanKe4_Jabar)]:
            cls.equivalent_to = [WP_Wilayah_Jabar & OrangPribadi & isMilikPribadi.value(True) & hasJumlahKendaraan.value(k)]
        OP_KendaraanKe5Plus_Jabar.equivalent_to = [WP_Wilayah_Jabar & OrangPribadi & isMilikPribadi.value(True) & hasJumlahKendaraan.some(ConstrainedDatatype(int, min_inclusive=5))]
        OP_Kendaraan_Bali_Max200cc.equivalent_to = [WP_Wilayah_Bali & OrangPribadi & hasJumlahKendaraan.some(ConstrainedDatatype(int, min_inclusive=1)) & hasKapasitasMesinCC.some(ConstrainedDatatype(int, min_inclusive=1, max_inclusive=200))]
        OP_Kendaraan_Bali_Over200cc.equivalent_to = [WP_Wilayah_Bali & OrangPribadi & hasJumlahKendaraan.some(ConstrainedDatatype(int, min_inclusive=1)) & hasKapasitasMesinCC.some(ConstrainedDatatype(int, min_exclusive=200))]

        WP_PBB_Surabaya_L1.equivalent_to = [WP_Wilayah_Surabaya & isMemilikiObjekPBB.value(True) & hasNilaiNJOP.some(ConstrainedDatatype(float, min_inclusive=100e6, max_inclusive=200e6))]
        WP_PBB_Surabaya_L2.equivalent_to = [WP_Wilayah_Surabaya & isMemilikiObjekPBB.value(True) & hasNilaiNJOP.some(ConstrainedDatatype(float, min_exclusive=200e6, max_inclusive=1e9))]
        WP_PBB_Surabaya_L3.equivalent_to = [WP_Wilayah_Surabaya & isMemilikiObjekPBB.value(True) & hasNilaiNJOP.some(ConstrainedDatatype(float, min_exclusive=1e9, max_inclusive=2e9))]
        WP_PBB_Surabaya_L4.equivalent_to = [WP_Wilayah_Surabaya & isMemilikiObjekPBB.value(True) & hasNilaiNJOP.some(ConstrainedDatatype(float, min_exclusive=2e9, max_inclusive=10e9))]
        WP_PBB_Surabaya_L5.equivalent_to = [WP_Wilayah_Surabaya & isMemilikiObjekPBB.value(True) & hasNilaiNJOP.some(ConstrainedDatatype(float, min_exclusive=10e9, max_inclusive=50e9))]
        WP_PBB_Surabaya_L6.equivalent_to = [WP_Wilayah_Surabaya & isMemilikiObjekPBB.value(True) & hasNilaiNJOP.some(ConstrainedDatatype(float, min_exclusive=50e9))]

        PenerimaPPh23_NonBank_JasaSewa.equivalent_to = [WajibPajak & isPenerimaPenghasilanPPh23_JasaSewa.value(True) & isBankPenerimaPenghasilan.value(False)]
        PenerimaPPh23_NonBank_Modal.equivalent_to = [WajibPajak & isPenerimaPenghasilanPPh23_Modal.value(True) & isBankPenerimaPenghasilan.value(False)]
        WP_PPh23_TanpaNPWP.equivalent_to = [(PenerimaPPh23_NonBank_JasaSewa | PenerimaPPh23_NonBank_Modal) & hasNPWP.value(False)]
        WP_PenerimaSewaTanahBangunan.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(SewaTanahDanBangunan)]
        WP_Pengecualian_SewaPenginapan.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(SewaTanahDanBangunan) & isJasaAkomodasiPenginapan.value(True)]
        WP_PenerimaBungaDeposito.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(ObjekBungaDepositoTabunganUmum)]
        WP_PenerimaBungaDepositoDHE_USD.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(ObjekDepositoDHE_USD)]
        WP_Pengecualian_Deposito_Max7_5Jt.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(BungaDepositoDanTabungan) & hasPokokDepositoTabungan.some(ConstrainedDatatype(float, max_inclusive=7_500_000.0))]
        WP_Pengecualian_Deposito_DibawahPTKP.equivalent_to = [OrangPribadi & memilikiPenghasilanFinal.some(BungaDepositoDanTabungan) & isPenghasilanDibawahPTKP.value(True)]
        WP_PenyediaJasaKonstruksi.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(JasaKonstruksi)]
        for cls, obj in [
            (WP_JasaKonstruksi_Kecil_SBU, JasaKonstruksiPekerjaanKecilSBU),
            (WP_JasaKonstruksi_NonKecil_SBU, JasaKonstruksiPekerjaanNonKecilSBU),
            (WP_JasaKonstruksi_Terintegrasi_SBU, JasaKonstruksiTerintegrasiSBU),
            (WP_JasaKonstruksi_TanpaSBU, JasaKonstruksiPekerjaanTanpaSBU),
            (WP_JasaKonstruksi_Terintegrasi_TanpaSBU, JasaKonstruksiTerintegrasiTanpaSBU),
            (WP_JasaKonstruksi_Konsultansi_SBU, JasaKonstruksiKonsultansiSBU),
            (WP_JasaKonstruksi_Konsultansi_TanpaSBU, JasaKonstruksiKonsultansiTanpaSBU),
        ]:
            cls.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(obj)]
        WP_PengalihanTanahBangunan.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(PengalihanHakAtasTanahBangunan)]
        WP_Pengalihan_Umum_2_5Pct.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(PengalihanTanahBangunanUmum)]
        WP_Pengalihan_RumahSederhana_1Pct.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(PengalihanRumahSederhanaDeveloper)]
        WP_Pengalihan_Pemerintah_0Pct.equivalent_to = [WajibPajak & memilikiPenghasilanFinal.some(PengalihanKepadaPemerintahPenugasan)]
        WP_Pengecualian_Pengalihan_OP_Dibawah60Jt.equivalent_to = [
            OrangPribadi & memilikiPenghasilanFinal.some(PengalihanHakAtasTanahBangunan)
            & isPenghasilanDibawahPTKP.value(True)
            & hasNilaiPengalihanTanahBangunan.some(ConstrainedDatatype(float, max_exclusive=60_000_000.0))
        ]

        # AllDisjoint (semua kelas selevel yang saling eksklusif)
        def _disj(xs):
            with target_onto:
                return AllDisjoint(xs, ontology=target_onto)

        _disj([OrangPribadi, Badan])
        _disj([OP_SubjekDalamNegeri, OP_SubjekLuarNegeri])
        _disj([PT, CV, Koperasi, Yayasan, BadanUsahaTetap])
        _disj([Kewajiban, Hak, Larangan])
        _disj([UndangUndang, PeraturanPemerintah, PeraturanMenteriKeuangan, PeraturanDirjenPajak, PeraturanDaerah])
        _disj([TarifProgresif, TarifFinal, TarifPPnBM])
        _disj([PekerjaanPegawai, PekerjaanBebas, UsahaDagangJasa])
        _disj([PekerjaanPegawaiTetap, PekerjaanPegawaiTidakTetap, PekerjaanPesertaKegiatan])
        _disj([OP_TER_Kategori_A, OP_TER_Kategori_B, OP_TER_Kategori_C])
        _disj([SewaTanahDanBangunan, BungaDepositoDanTabungan, JasaKonstruksi, PengalihanHakAtasTanahBangunan])
        _disj([ObjekBungaDepositoTabunganUmum, ObjekDepositoDHE_USD, ObjekDepositoDHE_SDA])
        _disj([
            JasaKonstruksiPekerjaanKecilSBU, JasaKonstruksiPekerjaanNonKecilSBU,
            JasaKonstruksiTerintegrasiSBU, JasaKonstruksiPekerjaanTanpaSBU,
            JasaKonstruksiTerintegrasiTanpaSBU, JasaKonstruksiKonsultansiSBU,
            JasaKonstruksiKonsultansiTanpaSBU,
        ])
        _disj([PengalihanTanahBangunanUmum, PengalihanRumahSederhanaDeveloper, PengalihanKepadaPemerintahPenugasan])

        # Disjointness untuk Entitas & Transaksi baru
        _disj([
            SumberGajiPensiun, SumberPekerjaanBebas, SumberUsahaUMKM,
            SumberUsahaPembukuan, SumberDividenModal, SumberPasifFinal, SumberLuarNegeri,
        ])
        _disj([ObjekPBB_P2, ObjekPBB_P3L])
        _disj([
            PBB_Perkebunan, PBB_Perhutanan, PBB_PertambanganMigas,
            PBB_PertambanganPanasBumi, PBB_PertambanganMinerba, PBB_SektorLainnya,
        ])
        _disj([TransaksiPPN, TransaksiPerolehanProperti, TransaksiPajakDaerahLain, TransaksiPemotonganPPh])
        _disj([
            PenyerahanLokal, PenyerahanMewah, EksporBKPJKP, KegiatanMembangunSendiri,
            TransaksiBesaranTertentu, TransaksiKBLDTP, PerolehanBKPJKP, TransaksiPMSEDigital,
        ])
        _disj([
            TransaksiBBNKB, TransaksiPBJT_Umum, TransaksiPBJT_ListrikIndustri,
            TransaksiPBJT_HiburanKhusus, TransaksiReklame, TransaksiPAT,
            TransaksiMBLB, TransaksiWalet, TransaksiRokok,
        ])
        _disj([
            TransaksiPPh21_Pesangon, TransaksiPPh21_Pensiun, TransaksiPPh22,
            TransaksiPPh23, TransaksiPPh26, TransaksiPPh15, TransaksiPPhFinal4_2,
        ])
        _disj([AsetFiskal, PosKoreksiFiskal, PosKompensasiKerugian, KreditPajakTahunan])
        _disj([
            Kelompok1_Berwujud, Kelompok2_Berwujud, Kelompok3_Berwujud, Kelompok4_Berwujud,
            BangunanPermanen, BangunanNonPermanen,
        ])
        _disj([
            KoreksiPositifPasal9, KoreksiNegatifFiskal, PosSuapGratifikasi, PosNatura,
            PosBiayaPromosi, PosPiutangTakTertagih, PosSumbangan, PosBungaPinjamanDER, PosVokasi200,
        ])
        _disj([
            SanksiPasal8_5a, SanksiPasal9_2b, SanksiPasal13_2b,
            SanksiPasal13_3c, SanksiPasal14_5a, SanksiPasal19,
        ])
        _disj([
            EvaluasiSanksiBungaKUP, EvaluasiPP55, EvaluasiTransferPricing,
            EvaluasiPillarTwo, EvaluasiRekonsiliasi,
        ])
        _disj([SkemaPP55, SkemaNPPN, SkemaPembukuan])
        _disj([
            WajibPajak, JenisPekerjaan, ObjekPajak, WilayahDaerah, Regulasi, Pasal,
            AturanHukum, TarifPajak, FasilitasPerpajakan, KewajibanPajak, SanksiAdministratif,
            DomainPajak, SumberPenghasilan, ObjekPBB, KendaraanBermotor, TransaksiPajak,
            PosLaporanFiskal, EvaluasiKepatuhanKUP, SkemaKomparasi, PolaRisiko,
            TemuanRisikoWP, ParameterFiskal,
        ])


def populate_domain_module(
    target_onto,
    ns,
    mod_name: str,
    legal_rules_map: Dict[str, dict],
    *,
    include_rules: bool = True,
) -> Dict[str, dict]:
    """Isi individu katalog terverifikasi dan aturan SWRL untuk satu modul domain."""
    rule_map: Dict[str, dict] = {}
    specs = [s for s in CORE_RULE_SPECS if s[8] == mod_name]
    mk_map, sema_map = _ensure_putusan_mk_and_sema(ns)

    with target_onto, ns:
        for cat_cls_name, cat_id, label, tarif_pct, nominal_idr, rid, fallback_doc, fallback_loc, _m in specs:
            row = legal_rules_map.get(rid, {})
            canon_label = next((s[2] for s in CORE_RULE_SPECS if s[5] == rid), label)
            doc_id = row.get("document_id") or row.get("doc_id") or fallback_doc
            locator = row.get("source_locator") or fallback_loc
            quote = str(row.get("source_quote") or canon_label)[:600]
            reg_ind = _get_or_create_regulasi(ns, doc_id)
            pasal_ind = _get_or_create_pasal(ns, doc_id, locator)

            aturan_id = f"Aturan_{safe_id(rid)}"
            aturan = ns.world[f"{BASE_IRI}{aturan_id}"]
            if aturan is None:
                is_tarif_rule = any(s[5] == rid and s[0].startswith("Tarif") for s in CORE_RULE_SPECS)
                aturan_cls = ns.AturanTarif if is_tarif_rule else ns.AturanHukum
                aturan = aturan_cls(aturan_id)
                aturan.hasRuleId = rid
                aturan.diaturDalamPasal = [pasal_ind]
                aturan.hasSourceLocator = locator
                aturan.hasSourceQuote = quote
                aturan.hasJudul = str(row.get("title") or canon_label)[:300]
                aturan.hasStatusValidasi = "VERIFIED"
                if "MK-2024-19-PUU-XXII" in doc_id or "SpaKesehatan" in cat_id or "Hiburan" in cat_id:
                    mk = mk_map.get("MK-2024-19-PUU-XXII")
                    if mk:
                        aturan.terdampakPutusanMK = [mk]
                if cat_id in ("Sanksi_Keberatan_30Pct", "Sanksi_Banding_60Pct"):
                    sm = sema_map.get("SEMA-2024-2-TUN-4")
                    if sm:
                        aturan.merujukSEMA = [sm]

            cat_cls = getattr(ns, cat_cls_name)
            ind = ns.world[f"{BASE_IRI}{cat_id}"]
            if ind is None:
                ind = cat_cls(cat_id)
                ind.hasJudul = label
                ind.didasarkanPadaAturan = [aturan]
                ind.hasSourceLocator = locator
                ind.hasSourceQuote = quote
                if tarif_pct is not None and cat_cls_name.startswith("Tarif"):
                    ind.hasTarifPersen = float(tarif_pct)
                if nominal_idr is not None:
                    if cat_cls_name == "SanksiAdministratif":
                        ind.hasNominalSanksi = float(nominal_idr)
                    ind.hasNominalRupiah = float(nominal_idr)
                dom_str = row.get("domain") or ""
                if dom_str:
                    dom_ind = ns.world[f"{BASE_IRI}Domain_{safe_id(dom_str)}"]
                    if dom_ind is not None:
                        ind.termasukDomain = [dom_ind]

            rule_map[cat_id] = {
                "catalog_class": cat_cls_name,
                "catalog_id": cat_id,
                "label": label,
                "tarif_pct": tarif_pct,
                "nominal_idr": nominal_idr,
                "rule_id": rid,
                "doc_id": doc_id,
                "source_locator": locator,
                "source_quote": quote,
                "module": mod_name,
            }

        # Risk Patterns RP-01..RP-10 di mod_kup_risiko
        if mod_name == "mod_kup_risiko":
            for rp_id, rp_kode, rp_judul, rp_sev, rids in RISK_PATTERN_SPECS:
                rp_ind = ns.world[f"{BASE_IRI}{rp_id}"]
                if rp_ind is None:
                    rp_ind = ns.PolaRisiko(rp_id)
                    rp_ind.hasKodeRisiko = rp_kode
                    rp_ind.hasJudul = rp_judul
                    rp_ind.hasSeverityRisiko = rp_sev
                    aturan_list = []
                    for r_id in rids:
                        row = legal_rules_map.get(r_id, {})
                        doc_id = row.get("document_id") or row.get("doc_id") or r_id.rsplit("-", 1)[0].replace("R-", "")
                        loc = row.get("source_locator") or doc_id
                        pasal_ind = _get_or_create_pasal(ns, doc_id, loc)
                        at_id = f"Aturan_{safe_id(r_id)}"
                        at = ns.world[f"{BASE_IRI}{at_id}"]
                        if at is None:
                            at = ns.AturanHukum(at_id)
                            at.hasRuleId = r_id
                            at.diaturDalamPasal = [pasal_ind]
                            at.hasSourceLocator = loc
                            at.hasSourceQuote = str(row.get("source_quote") or rp_judul)[:600]
                        aturan_list.append(at)
                    rp_ind.didasarkanPadaAturan = aturan_list

    if include_rules and mod_name in MODULE_RULE_BUILDERS:
        MODULE_RULE_BUILDERS[mod_name](target_onto, ns)

    return rule_map


def build_modular_ontologies(modules_dir: Path, legal_rules_map: Dict[str, dict]) -> Dict[str, dict]:
    """Bangun kbr_core.owl dan seluruh 6 mod_*.owl terpisah di modules_dir."""
    modules_dir.mkdir(parents=True, exist_ok=True)
    w_core = World()
    core_onto = w_core.get_ontology(CORE_IRI)
    ns_core = core_onto.get_namespace(BASE_IRI)
    populate_core(core_onto, ns_core, legal_rules_map)
    core_path = modules_dir / "kbr_core.owl"
    core_onto.save(file=str(core_path), format="rdfxml")

    full_catalog_map: Dict[str, dict] = {}
    for mod_name in DOMAIN_MODULES:
        wm = World()
        c_loaded = wm.get_ontology(str(core_path)).load()
        mod_onto = wm.get_ontology(MODULE_IRI_TEMPLATE.format(mod_name=mod_name))
        mod_onto.imported_ontologies.append(c_loaded)
        ns_m = mod_onto.get_namespace(BASE_IRI)
        sub_map = populate_domain_module(mod_onto, ns_m, mod_name, legal_rules_map, include_rules=True)
        full_catalog_map.update(sub_map)
        mod_onto.save(file=str(modules_dir / f"{mod_name}.owl"), format="rdfxml")
    return full_catalog_map


def select_modules_for_profile(
    wp_type: str,
    props: Dict[str, Any],
    entities: Optional[Dict[str, Any]] = None,
) -> Tuple[str, ...]:
    """Pilih subset modul OWL secara selektif sesuai profil wajib pajak & entitas."""
    entities = entities or {}
    mods: List[str] = []

    is_op = wp_type in ("OrangPribadi", "OP") or any(
        k in props for k in (
            "hasPenghasilanBrutoBulanan", "hasPenghasilanKenaPajakTahunan",
            "isKawin", "hasJumlahTanggungan", "memilikiPekerjaan", "memilikiStatusPTKP",
            "isPemberitahuanNPPNTepatWaktu", "hasTarifTERPersen",
            "isSubjekLuarNegeri", "isPendudukIndonesia", "isSektorPPh21DTP",
            "hasJumlahPemberiKerja", "isTidakMenyelenggarakanPembukuanPencatatan", "isMemilihNPPN",
        )
    ) or bool(
        entities.get("sumber_penghasilan")
        or entities.get("komparasi")
        or entities.get("rekonsiliasi")
        or any(
            str(tp.get("pasal", "")).upper() in ("PESANGON", "PPH_21_PESANGON", "PENSIUN", "PPH_21_PENSIUN")
            for tp in (entities.get("transaksi_potput") or [])
        )
    )

    is_badan = wp_type in ("Badan", "PT", "CV", "Koperasi", "Yayasan", "BadanUsahaTetap", "BUT") or any(
        k in props for k in (
            "isPerseroanTerbuka", "isIndustriPionir", "hasNilaiInvestasi",
            "isPerseroanPerorangan", "hasLabaKomersial", "isPakaiKoreksiFiskal",
            "isBidangUsahaTaxAllowance", "isIndustriPadatKarya", "isUMKM_PP55",
            "isBPTReinvested", "hasTarifBPTPersen",
        )
    ) or bool(
        entities.get("koreksi_fiskal") or entities.get("aset_fiskal")
        or entities.get("kompensasi_kerugian") or entities.get("kredit_pajak")
        or entities.get("pp55") or entities.get("transfer_pricing") or entities.get("pillar_two")
    )

    has_potput = any(
        k in props for k in (
            "hasNilaiSewaTanahBangunanTahunan", "hasBungaDepositoTabunganTahunan",
            "hasNilaiBrutoJasaKonstruksi", "hasNilaiPengalihanTanahBangunan",
            "isPenerimaPenghasilanPPh23_JasaSewa", "isPenerimaPenghasilanPPh23_Modal",
            "isBankPenerimaPenghasilan", "isJasaAkomodasiPenginapan",
            "hasPokokDepositoTabungan", "isPenghasilanDibawahPTKP", "hasKodeDHE_USD",
            "memilikiPenghasilanFinal",
        )
    ) or bool(entities.get("transaksi_potput"))

    has_ppn = any(
        k in props for k in (
            "hasDPP_PPN", "isPenyerahanBKP_Mewah", "isPenyerahanNonMewahPPN",
            "isPenyerahanBKPStrategis", "isEksporBKP_PPN", "hasTarifPPnBMPersen",
            "isEksporJasaMurni", "isPKP", "hasOmzetTahunan",
        )
    ) or bool(entities.get("transaksi_ppn"))

    has_pbb_daerah = any(
        k in props for k in (
            "berdomisiliDi", "isDomisiliDKI", "isMemilikiObjekPBB", "hasNilaiNJOP",
            "hasJumlahKendaraan", "hasKapasitasMesinCC", "isMilikPribadi",
            "isUsahaSpaKesehatanTradisional", "isUsahaHiburanSpaUmum",
            "hasTarifPBBP2Input", "isPBBTarifTidakTerekstrak",
            "hasNJOPTKP_PBB", "hasPersentaseNJOP_PBB",
        )
    ) or bool(
        entities.get("objek_pbb") or entities.get("kendaraan")
        or entities.get("properti_bphtb") or entities.get("pajak_daerah_lain")
    )

    if is_op:
        mods.append("mod_pph_op_21")
    if is_badan or "isUMKM_PP55" in props or "hasOmzetTahunan" in props or bool(entities.get("komparasi")) or bool(entities.get("pp55")):
        mods.append("mod_pph_badan_fiskal")
    if has_potput:
        mods.append("mod_pph_potput_khusus")
    if has_ppn:
        mods.append("mod_ppn_ppnbm")
    if has_pbb_daerah:
        mods.append("mod_pbb_pusat_daerah")

    # KUP & Pola Risiko selalu aktif sebagai modul pengawasan & sanksi
    mods.append("mod_kup_risiko")
    return tuple(dict.fromkeys(mods))


def init_wp_risk_defaults(wp: Any, props: Dict[str, Any], entities: Optional[Dict[str, Any]] = None) -> None:
    """Inisialisasi flag boolean/nol default murni tanpa kalkulasi agar SWRL risk/bridge selalu evaluatif (OWA-safe)."""
    entities = entities or {}
    is_op = "OrangPribadi" in {c.name for c in wp.is_a} or any(
        getattr(c, "name", "") == "OrangPribadi" or any(getattr(a, "name", "") == "OrangPribadi" for a in getattr(c, "ancestors", lambda: [])())
        for c in wp.is_a
    )
    is_badan = not is_op

    # Default booleans untuk kalkulasi & guard
    if is_op:
        if getattr(wp, "isSektorPPh21DTP", None) is None:
            wp.isSektorPPh21DTP = bool(props.get("isSektorPPh21DTP", False))
        if getattr(wp, "isPPh21DTPTerpenuhi", None) is None:
            wp.isPPh21DTPTerpenuhi = bool(
                props.get("isSektorPPh21DTP", False)
                and float(props.get("hasPenghasilanBrutoBulanan", 0.0) or 0.0) <= 10_000_000.0
            )
        if getattr(wp, "isPakaiPKPLangsung", None) is None:
            has_sumber = bool(entities.get("sumber_penghasilan"))
            has_pkp_in = "hasPenghasilanKenaPajakTahunan" in props
            wp.isPakaiPKPLangsung = bool(has_pkp_in and not has_sumber)
        if getattr(wp, "isPakaiRekonPKP", None) is None:
            rek_in = entities.get("rekonsiliasi")
            rek_list = rek_in if isinstance(rek_in, list) else ([rek_in] if isinstance(rek_in, dict) else [])
            wp.isPakaiRekonPKP = bool(
                any(r.get("mode") == "benar" and (r.get("dari_input_neto") or r.get("neto_utama") is not None or r.get("bruto_utama") is not None) for r in rek_list)
                and not ("hasPenghasilanKenaPajakTahunan" in props)
                and not bool(entities.get("sumber_penghasilan"))
            )

    if is_badan:
        if getattr(wp, "isPerseroanTerbuka", None) is None:
            wp.isPerseroanTerbuka = bool(props.get("isPerseroanTerbuka", False))
        if getattr(wp, "isUMKM_PP55", None) is None:
            wp.isUMKM_PP55 = bool(props.get("isUMKM_PP55", False))
        if getattr(wp, "isPerseroanPerorangan", None) is None:
            if any(getattr(c, "name", "") == "PT" or any(getattr(a, "name", "") == "PT" for a in getattr(c, "ancestors", lambda: [])()) for c in wp.is_a):
                wp.isPerseroanPerorangan = bool(props.get("isPerseroanPerorangan", False))
        if getattr(wp, "isLayakTaxHolidayFlag", None) is None:
            th_flag = bool(
                props.get("isIndustriPionir", False)
                and props.get("isPenanamanModalBaru", False)
                and props.get("hasSuratKeteranganFiskal", False)
                and props.get("isBelumPernahPutusTaxHoliday", False)
                and float(props.get("hasNilaiInvestasi", 0.0) or 0.0) >= 100_000_000_000.0
            )
            wp.isLayakTaxHolidayFlag = th_flag
        if getattr(wp, "isPakaiKoreksiFiskal", None) is None:
            has_fis = bool(
                "hasLabaKomersial" in props
                or entities.get("koreksi_fiskal")
                or entities.get("aset_fiskal")
                or entities.get("kompensasi_kerugian")
            )
            wp.isPakaiKoreksiFiskal = has_fis
        if getattr(wp, "isAdaEntitasKoreksi", None) is None:
            wp.isAdaEntitasKoreksi = bool(entities.get("koreksi_fiskal"))
        if getattr(wp, "isAdaEntitasAset", None) is None:
            wp.isAdaEntitasAset = bool(entities.get("aset_fiskal"))
        if getattr(wp, "isAdaEntitasRugi", None) is None:
            wp.isAdaEntitasRugi = bool(entities.get("kompensasi_kerugian"))
        if "isBPTReinvested" not in props:
            wp.isBPTReinvested = False
        if "hasTarifBPTPersen" not in props:
            wp.hasTarifBPTPersen = 20.0

    # KUP & RP-01..RP-10 OWA defaults
    omzet = float(props.get("hasOmzetTahunan", 0.0) or 0.0)
    if getattr(wp, "hasOmzetTahunan", None) is None:
        wp.hasOmzetTahunan = omzet
    wp.isPKPStatusInput = bool(props.get("isPKP", omzet > 4_800_000_000.0 and not props.get("isUMKM_PP55", False)))
    wp.isEksporJasaMurni = bool(props.get("isEksporJasaMurni", False))
    pekerjaan = props.get("memilikiPekerjaan")
    pek_set = set(pekerjaan) if isinstance(pekerjaan, (list, tuple, set)) else ({pekerjaan} if pekerjaan else set())
    bebas_jobs = {
        "Dokter", "Pengacara", "Akuntan", "Arsitek", "Konsultan", "Notaris_PPAT", "Penilai_Aktuaris",
        "Influencer_KontenKreator", "Seniman_Musisi_Aktor", "Olahragawan", "Pengajar_Pelatih_Pembicara",
        "Penulis_Peneliti_Penerjemah", "Agen_Iklan", "Pengelola_Proyek", "Perantara_Broker",
        "Sales_Penjaja_Barang", "Agen_Asuransi", "Distributor_MLM", "PekerjaBebas_Umum",
    }
    wp.isPekerjaanBebasFlag = bool(props.get("isPekerjaanBebasFlag", bool(pek_set & bebas_jobs) or props.get("ptPeroranganJasaKhusus", False)))
    wp.isMemanfaatkanPP55Flag = bool(props.get("isUMKM_PP55", False))
    wp.isMemilihNPPNFlag = bool(props.get("isMemilihNPPN", False))
    if is_op and "isPemberitahuanNPPNTepatWaktu" not in props:
        wp.isPemberitahuanNPPNTepatWaktu = True
    nppn_tepat = bool(getattr(wp, "isPemberitahuanNPPNTepatWaktu", True))
    wp.isNPPNRiskAbsent = not (
        is_op and not nppn_tepat and (wp.isMemilihNPPNFlag or wp.isPekerjaanBebasFlag)
    )

    masa_habis = bool(props.get("isMasaPP55Habis", False))
    wp.isMasaPP55HabisFlag = masa_habis
    if not entities.get("pp55"):
        wp.isBadanPP55DiskualifikasiWP = bool(is_badan and masa_habis and wp.isMemanfaatkanPP55Flag)
    wp.isRP04RiskAbsent = not (is_badan and masa_habis and wp.isMemanfaatkanPP55Flag)

    n_ptp = int(props.get("hasJumlahPTPeroranganDimiliki", 0) or 0)
    has_expl_grup = "hasOmzetGrupOPPTP" in props and props["hasOmzetGrupOPPTP"] is not None
    omzet_grup = float(props.get("hasOmzetGrupOPPTP", omzet) or 0.0)
    wp.isAdaOmzetGrupEksplisit = has_expl_grup
    wp.hasJumlahPTPeroranganDimiliki = n_ptp
    wp.hasOmzetGrupOPPTP = omzet_grup
    wp.isRP05RiskAbsent = not (
        (has_expl_grup and omzet_grup > 4_800_000_000.0)
        or (wp.isMemanfaatkanPP55Flag and n_ptp > 0 and omzet_grup > 4_800_000_000.0)
    )

    is_phmt = bool(props.get("isStatusPHMT", False))
    omzet_pas = float(props.get("hasOmzetPasanganIDR", 0.0) or 0.0)
    wp.isStatusPHMTFlag = is_phmt
    wp.hasOmzetPasanganIDR = omzet_pas
    wp.isRP06RiskAbsent = not (is_op and is_phmt and (omzet + omzet_pas) > 4_800_000_000.0)

    wp.isMembebankanSuapFlag = bool(props.get("isMembebankanSuapFlag", False))
    wp.hasBiayaSuapGratifikasiIDR = float(props.get("hasBiayaSuapGratifikasiIDR", 0.0) or 0.0)
    wp.hasBulanTerlambatSPTWP = float(props.get("hasBulanTerlambatSPTWP", 0.0) or 0.0)
    if getattr(wp, "isTerlambatLaporSPT", None) is None:
        wp.isTerlambatLaporSPT = bool(props.get("isTerlambatLaporSPT", False))
    if getattr(wp, "isTerlambatLaporSPTMasaPPN", None) is None:
        wp.isTerlambatLaporSPTMasaPPN = bool(props.get("isTerlambatLaporSPTMasaPPN", False))
    if getattr(wp, "isDikecualikanDendaSPT", None) is None:
        wp.isDikecualikanDendaSPT = bool(props.get("isDikecualikanDendaSPT", False))
    wp.isAdaEvaluasiSanksiKUP = bool(entities.get("sanksi_kup"))
    wp.isSelisihEkualisasiFlag = bool(props.get("isSelisihEkualisasiFlag", False))
    wp.hasSelisihEkualisasiIDR = float(props.get("hasSelisihEkualisasiIDR", 0.0) or 0.0)
    wp.isTidakMemotongPotputFlag = bool(props.get("isTidakMemotongPotputFlag", False))
    wp.hasObjekPotputBelumPotongIDR = float(props.get("hasObjekPotputBelumPotongIDR", 0.0) or 0.0)


def materialize_legacy_entities(
    wp: Any,
    props: Dict[str, Any],
    ns: Any,
    entities: Optional[Dict[str, Any]] = None,
) -> None:
    """Materialisasikan entitas/transaksi OWL dari properti flat legacy (tanpa menghitung rumus pajak di Python)."""
    entities = entities or {}
    wid = wp.name

    # 1. Transaksi PPN legacy (hasDPP_PPN tanpa daftar transaksi_ppn eksplisit)
    if "hasDPP_PPN" in props and not entities.get("transaksi_ppn") and float(props["hasDPP_PPN"] or 0.0) > 0:
        dpp = float(props["hasDPP_PPN"])
        if props.get("isPenyerahanBKP_Mewah"):
            tr = ns.PenyerahanMewah(f"{wid}_PPN_Legacy")
            tr.hasTarifPPnBMPersen = float(props.get("hasTarifPPnBMPersen", 0.0) or 0.0)
        elif props.get("isEksporBKP_PPN"):
            tr = ns.EksporBKPJKP(f"{wid}_PPN_Legacy")
        else:
            tr = ns.PenyerahanLokal(f"{wid}_PPN_Legacy")
        tr.hasHargaJualPPN = dpp
        wp.hasTransaksiPPN = [tr]
        link_entity_chain([tr], "isTransaksiPPNPertama", "urutanTransaksiPPNBerikutnya", "isTransaksiPPNTerakhir")

    # 2. Objek PBB-P2 legacy (hasNilaiNJOP tanpa daftar objek_pbb eksplisit)
    if (
        "hasNilaiNJOP" in props
        and props.get("isMemilikiObjekPBB")
        and not entities.get("objek_pbb")
        and not (props.get("isPBBTarifTidakTerekstrak") and "hasTarifPBBP2Input" not in props)
    ):
        p2 = ns.ObjekPBB_P2(f"{wid}_PBB_Legacy")
        p2.hasNJOPTotalP2 = float(props["hasNilaiNJOP"])
        p2.hasNJOPTKPObjekInput = float(props.get("hasNJOPTKP_PBB", 10_000_000.0) or 0.0)
        p2.hasNJKPPBBPersen = float(props.get("hasPersentaseNJOP_PBB", 100.0) or 100.0)
        dom_str = str(props.get("berdomisiliDi") or "")
        if "Surabaya" in dom_str and "hasTarifPBBP2Input" not in props:
            p2.hasKodeTarifKhususPBB = "SURABAYA_TIERED"
        else:
            default_rate = 0.5 if ("DKI" in dom_str or props.get("isDomisiliDKI")) else (0.3 if "Semarang" in dom_str else 0.5)
            p2.hasTarifPBBP2Persen = float(props.get("hasTarifPBBP2Input", default_rate))
        wp.hasObjekPBB = [p2]
        link_entity_chain([p2], "isObjekP2Pertama", "urutanP2Berikutnya", "isObjekP2Terakhir")

    # 3. Transaksi Potput / PPh Final 4(2) legacy tanpa daftar transaksi_potput eksplisit
    if not entities.get("transaksi_potput"):
        pot_list = []
        if "hasNilaiSewaTanahBangunanTahunan" in props and float(props["hasNilaiSewaTanahBangunanTahunan"] or 0.0) > 0:
            t = ns.TransaksiPPhFinal4_2(f"{wid}_Sewa_Legacy")
            t.hasJenisObjekPotput = "SEWA_PENGINAPAN_DIKECUALIKAN" if props.get("isJasaAkomodasiPenginapan") else "SEWA_TANAH_BANGUNAN"
            t.hasBrutoPotput = float(props["hasNilaiSewaTanahBangunanTahunan"])
            t.isPenerimaTanpaNPWP = False
            pot_list.append(t)
        fin_raw = props.get("memilikiPenghasilanFinal")
        fin_vals = [str(x) for x in fin_raw] if isinstance(fin_raw, (list, tuple, set)) else ([str(fin_raw)] if fin_raw else [])
        if "hasBungaDepositoTabunganTahunan" in props and float(props["hasBungaDepositoTabunganTahunan"] or 0.0) > 0:
            t = ns.TransaksiPPhFinal4_2(f"{wid}_Dep_Legacy")
            if any(x in fin_vals for x in ("ObjekDepositoDHE_USD", "Jenis_DepositoDHE_USD")):
                t.hasJenisObjekPotput = str(props.get("hasKodeDHE_USD", "DHE_USD_1BLN"))
            elif props.get("isPenghasilanDibawahPTKP"):
                t.hasJenisObjekPotput = "DEPOSITO_DIBAWAH_PTKP"
            else:
                t.hasJenisObjekPotput = "DEPOSITO_UMUM"
                t.hasPokokDepositoTrans = float(props.get("hasPokokDepositoTabungan", 100_000_000.0) or 0.0)
            t.hasBrutoPotput = float(props["hasBungaDepositoTabunganTahunan"])
            t.isPenerimaTanpaNPWP = False
            pot_list.append(t)
        if "hasNilaiBrutoJasaKonstruksi" in props and float(props["hasNilaiBrutoJasaKonstruksi"] or 0.0) > 0:
            k_map = {
                "JasaKonstruksiPekerjaanKecilSBU": "KONSTRUKSI_KECIL_SBU",
                "Jenis_JasaKonstruksi_Kecil_SBU": "KONSTRUKSI_KECIL_SBU",
                "JasaKonstruksiPekerjaanNonKecilSBU": "KONSTRUKSI_NONKECIL_SBU",
                "Jenis_JasaKonstruksi_NonKecil_SBU": "KONSTRUKSI_NONKECIL_SBU",
                "JasaKonstruksiPekerjaanTanpaSBU": "KONSTRUKSI_TANPA_SBU",
                "Jenis_JasaKonstruksi_TanpaSBU": "KONSTRUKSI_TANPA_SBU",
                "JasaKonstruksiTerintegrasiSBU": "KONSTRUKSI_TERINTEGRASI_SBU",
                "Jenis_JasaKonstruksi_Terintegrasi_SBU": "KONSTRUKSI_TERINTEGRASI_SBU",
                "JasaKonstruksiTerintegrasiTanpaSBU": "KONSTRUKSI_TERINTEGRASI_TANPA_SBU",
                "Jenis_JasaKonstruksi_Terintegrasi_TanpaSBU": "KONSTRUKSI_TERINTEGRASI_TANPA_SBU",
                "JasaKonstruksiKonsultansiSBU": "KONSTRUKSI_KONSULTANSI_SBU",
                "Jenis_JasaKonstruksi_Konsultansi_SBU": "KONSTRUKSI_KONSULTANSI_SBU",
                "JasaKonstruksiKonsultansiTanpaSBU": "KONSTRUKSI_KONSULTANSI_TANPA_SBU",
                "Jenis_JasaKonstruksi_Konsultansi_TanpaSBU": "KONSTRUKSI_KONSULTANSI_TANPA_SBU",
            }
            matched_k = next((k_map[v] for v in fin_vals if v in k_map), None)
            if matched_k:
                t = ns.TransaksiPPhFinal4_2(f"{wid}_Konst_Legacy")
                t.hasJenisObjekPotput = matched_k
                t.hasBrutoPotput = float(props["hasNilaiBrutoJasaKonstruksi"])
                t.isPenerimaTanpaNPWP = False
                pot_list.append(t)
        if "hasNilaiPengalihanTanahBangunan" in props and float(props["hasNilaiPengalihanTanahBangunan"] or 0.0) > 0:
            alih_val = float(props["hasNilaiPengalihanTanahBangunan"])
            p_map = {
                "PengalihanTanahBangunanUmum": "PENGALIHAN_UMUM",
                "Jenis_PengalihanTanahBangunan_Umum": "PENGALIHAN_UMUM",
                "PengalihanRumahSederhanaDeveloper": "PENGALIHAN_RSS",
                "Jenis_PengalihanRumahSederhana": "PENGALIHAN_RSS",
                "PengalihanKepadaPemerintahPenugasan": "PENGALIHAN_PEMERINTAH_HIBAH",
                "Jenis_PengalihanKepadaPemerintah": "PENGALIHAN_PEMERINTAH_HIBAH",
            }
            if props.get("isPenghasilanDibawahPTKP") and alih_val < 60_000_000.0:
                matched_p = "PENGALIHAN_DIBAWAH60JT_PTKP"
            else:
                matched_p = next((p_map[v] for v in fin_vals if v in p_map), "PENGALIHAN_UMUM")
            t = ns.TransaksiPPhFinal4_2(f"{wid}_Pengalihan_Legacy")
            t.hasJenisObjekPotput = matched_p
            t.hasBrutoPotput = alih_val
            t.isPenerimaTanpaNPWP = False
            pot_list.append(t)
        if pot_list:
            wp.hasTransaksiPotput = pot_list
            link_entity_chain(pot_list, "isPotputPertama", "urutanPotputBerikutnya", "isPotputTerakhir")

# -*- coding: utf-8 -*-
"""Orkestrator Ontologi Perpajakan Indonesia KBR (Hybrid OWL 2 SROIQ(D) + W3C SWRL).

Menyediakan:
- TBox inti & 6 modul domain OWL terpisah (`ontology/modules/*.owl`) + artifak terpadu (`kbr_pajak_tbox.*`, `kbr_pajak_reasoning.owl`, `kbr-core.ttl`, `kbr-data.ttl`, `rule_map.json`)
- Eksekusi komputasi pajak penuh di dalam SWRL via `run_hybrid_reasoner` (HermiT + W3C SWRL Built-ins)
- Mendukung input flat legacy maupun struktur entity/transaction-centric multi-objek
- Kueri SPARQL provenance berbasis `legal_rules.jsonl` (Prinsip P3/P4)
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from owlready2 import Thing, World, onto_path, sync_reasoner_hermit
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD

try:
    from .ontology_catalog import CORE_RULE_SPECS, DOMAIN_MODULES
    from .ontology_modules import (
        BASE_IRI,
        build_modular_ontologies,
        init_wp_risk_defaults,
        link_entity_chain,
        load_legal_rules_map,
        materialize_legacy_entities,
        populate_core,
        populate_domain_module,
        safe_id,
        select_modules_for_profile,
    )
    from .swrl_engine import SWRLRunStats, run_hybrid_reasoner
except ImportError:
    from ontology_catalog import CORE_RULE_SPECS, DOMAIN_MODULES
    from ontology_modules import (
        BASE_IRI,
        build_modular_ontologies,
        init_wp_risk_defaults,
        link_entity_chain,
        load_legal_rules_map,
        materialize_legacy_entities,
        populate_core,
        populate_domain_module,
        safe_id,
        select_modules_for_profile,
    )
    from swrl_engine import SWRLRunStats, run_hybrid_reasoner

ONTO_IRI = BASE_IRI.rstrip("#")
KBR_NS = Namespace(BASE_IRI)

_DEFAULT_ROOT = Path(__file__).resolve().parent.parent


def _safe_id(s: str) -> str:
    return safe_id(s)


def _doc_subclass_name(doc_id: str) -> str:
    if doc_id.startswith(("UU-", "PERPU-")):
        return "UndangUndang"
    if doc_id.startswith("PP-"):
        return "PeraturanPemerintah"
    if doc_id.startswith("PMK-"):
        return "PeraturanMenteriKeuangan"
    if doc_id.startswith("PER-DJP"):
        return "PeraturanDirjenPajak"
    if doc_id.startswith("PERDA-"):
        return "PeraturanDaerah"
    return "Regulasi"


def _rule_subclass_name(rtype: str) -> str:
    mapping = {
        "obligation": "Kewajiban",
        "prohibition": "Larangan",
        "right": "Hak",
        "definition": "Definisi",
        "exception": "Pengecualian",
        "sanction": "Sanksi",
        "rate": "AturanTarif",
        "procedure": "Prosedur",
        "eligibility": "Kelayakan",
        "deadline": "BatasWaktu",
    }
    return mapping.get((rtype or "").lower(), "AturanHukum")


def build_tbox(world: Optional[World] = None, *, rules_jsonl: Optional[Path] = None) -> tuple:
    """Bangun TBox inti pada World Owlready2 dan kembalikan `(world, onto)`."""
    w = world or World()
    onto = w.get_ontology(ONTO_IRI)
    lmap = load_legal_rules_map(rules_jsonl) if rules_jsonl else load_legal_rules_map()
    populate_core(onto, onto, lmap)
    return w, onto


def _create_catalog_and_swrl(
    onto,
    rules_by_id: Dict[str, dict],
    mk_docs: Optional[Dict[str, dict]] = None,
    sema_docs: Optional[Dict[str, dict]] = None,
) -> dict:
    """Lengkapi seluruh 6 modul katalog terverifikasi dan aturan SWRL pada ontologi terpadu."""
    _ = (mk_docs, sema_docs)
    full_map: Dict[str, dict] = {}
    for mod_name in DOMAIN_MODULES:
        sub = populate_domain_module(onto, onto, mod_name, rules_by_id, include_rules=True)
        full_map.update(sub)
    return full_map


def materialize_entities(
    wp: Any,
    props: Dict[str, Any],
    ns: Any,
    entities: Optional[Dict[str, Any]] = None,
) -> Dict[str, List[Any]]:
    """Materialisasikan entitas terstruktur & legacy ke OWL World tanpa melakukan kalkulasi pajak di Python."""
    entities = entities or {}
    wid = wp.name
    created: Dict[str, List[Any]] = {}

    # 1. SumberPenghasilan OP
    sumber_specs = entities.get("sumber_penghasilan") or []
    sumber_objs = []
    for idx, sp in enumerate(sumber_specs, 1):
        kind = str(sp.get("jenis", "")).upper()
        cls_map = {
            "GAJI": ns.SumberGajiPensiun,
            "GAJI_PENSIUN": ns.SumberGajiPensiun,
            "PEKERJAAN_BEBAS": ns.SumberPekerjaanBebas,
            "NPPN": ns.SumberPekerjaanBebas,
            "USAHA_UMKM": ns.SumberUsahaUMKM,
            "UMKM": ns.SumberUsahaUMKM,
            "USAHA_PEMBUKUAN": ns.SumberUsahaPembukuan,
            "PEMBUKUAN": ns.SumberUsahaPembukuan,
            "DIVIDEN": ns.SumberDividenModal,
            "DIVIDEN_MODAL": ns.SumberDividenModal,
            "PASIF_FINAL": ns.SumberPasifFinal,
            "LUAR_NEGERI": ns.SumberLuarNegeri,
        }
        cls = cls_map.get(kind, ns.SumberUsahaPembukuan)
        ind = cls(f"{wid}_Sumber_{idx}")
        if "bruto_tahunan" in sp and sp["bruto_tahunan"] is not None:
            ind.hasBrutoSumberTahunan = float(sp["bruto_tahunan"])
        if cls is ns.SumberGajiPensiun:
            ind.hasIuranPensiunTahunan = float(sp.get("iuran_pensiun_tahunan", 0.0) or 0.0)
        elif cls is ns.SumberPekerjaanBebas:
            ind.hasTarifNPPNPersen = float(sp.get("tarif_nppn_persen", 50.0) or 50.0)
        elif cls is ns.SumberUsahaPembukuan:
            ind.hasBiayaFiskalSumber = float(sp.get("biaya_fiskal_tahunan", 0.0) or 0.0)
        elif cls is ns.SumberDividenModal:
            ind.isBebasPPhDividenInvestasi = bool(sp.get("bebas_investasi", False))
        elif cls is ns.SumberUsahaUMKM:
            fin_flag = bool(sp.get("is_umkm_final", True))
            ind.isUMKMFinalSumber = fin_flag
            if not fin_flag:
                ind.hasNetoInputSumber = float(sp.get("neto_tahunan", 0.0) or 0.0)
        elif cls is ns.SumberLuarNegeri:
            ind.hasNetoInputSumber = float(sp.get("neto_tahunan", sp.get("bruto_tahunan", 0.0)) or 0.0)
        sumber_objs.append(ind)
    if sumber_objs:
        wp.hasSumberPenghasilan = sumber_objs
        link_entity_chain(sumber_objs, "isSumberPertama", "urutanSumberBerikutnya", "isSumberTerakhir")
        created["sumber_penghasilan"] = sumber_objs

    # 2. SkemaKomparasi (PP55, NPPN, Pembukuan)
    komp_specs = entities.get("komparasi") or []
    komp_objs = []
    has_pp55_eval = isinstance(entities.get("pp55"), dict)
    for idx, ks in enumerate(komp_specs, 1):
        skema = str(ks.get("skema", "")).upper()
        cls_map = {"PP55": ns.SkemaPP55, "NPPN": ns.SkemaNPPN, "PEMBUKUAN": ns.SkemaPembukuan}
        cls = cls_map.get(skema, ns.SkemaPembukuan)
        ind = cls(f"{wid}_Skema_{skema}_{idx}")
        ind.isSkemaBadan = bool(ks.get("is_badan", False))
        ind.isBebas500JtKomparasi = bool(ks.get("bebas_500jt", True))
        if cls is ns.SkemaPP55:
            if not has_pp55_eval:
                ind.isSkemaTersediaKomparasi = bool(ks.get("tersedia", True))
        else:
            ind.isSkemaTersediaKomparasi = bool(ks.get("tersedia", True))
        ind.hasOmzetKomparasi = float(ks.get("omzet", 0.0) or 0.0)
        ind.hasTarifNPPNKomparasi = float(ks.get("tarif_nppn_persen", 50.0) or 50.0)
        ind.hasBiayaUsahaKomparasi = float(ks.get("biaya_usaha", 0.0) or 0.0)
        ind.hasNetoLainKomparasi = float(ks.get("neto_lain", 0.0) or 0.0)
        ind.hasPTKPKomparasi = float(ks.get("ptkp", 54_000_000.0) or 0.0)
        komp_objs.append(ind)
    if komp_objs:
        wp.hasSkemaKomparasi = komp_objs
        created["komparasi"] = komp_objs

    # 3. EvaluasiRekonsiliasi (mendukung dict tunggal maupun list [benar, prd])
    rek_raw = entities.get("rekonsiliasi")
    rek_specs = rek_raw if isinstance(rek_raw, list) else ([rek_raw] if isinstance(rek_raw, dict) else [])
    rek_objs = []
    for idx, rek_spec in enumerate(rek_specs, 1):
        mode = str(rek_spec.get("mode", "benar" if idx == 1 else f"mode_{idx}"))
        rek = ns.EvaluasiRekonsiliasi(f"{wid}_Rekonsiliasi_{idx}")
        rek.hasModeRekonsiliasi = mode
        dari_neto = bool(
            rek_spec.get("dari_input_neto")
            or rek_spec.get("neto_utama") is not None
            or rek_spec.get("bruto_utama") is not None
        )
        rek.isRekonDariInputNeto = dari_neto
        use_in = rek_spec.get("pph_terutang") is not None
        rek.isPakaiPPhTerutangInput = bool(use_in)
        if use_in:
            rek.hasPPhTerutangRekon = float(rek_spec["pph_terutang"])
        if dari_neto:
            use_nu_in = rek_spec.get("neto_utama") is not None
            rek.isPakaiNetoUtamaInput = bool(use_nu_in)
            if use_nu_in:
                rek.hasNetoUtamaRekon = float(rek_spec["neto_utama"] or 0.0)
            else:
                rek.isUtamaPegawaiRekon = bool(rek_spec.get("utama_pegawai", False))
                rek.isTanpaBiayaJabatanRekon = bool(rek_spec.get("tanpa_biaya_jabatan", False))
                rek.hasBrutoUtamaRekon = float(rek_spec.get("bruto_utama", 0.0) or 0.0)
                rek.hasBiayaUtamaRekon = float(rek_spec.get("biaya_utama", 0.0) or 0.0)
            ambil_wp = bool(rek_spec.get("ambil_neto_sekunder_dari_wp", False))
            rek.isAmbilNetoSekunderDariWP = ambil_wp
            if not ambil_wp:
                rek.hasNetoSekunderRekon = float(rek_spec.get("neto_sekunder", 0.0) or 0.0)
            rek.hasPTKPRekon = float(rek_spec.get("ptkp", 0.0) or 0.0)
        rek.hasKreditPPh21Rekon = float(rek_spec.get("kredit_pph21", 0.0) or 0.0)
        rek.hasKreditPPh25Rekon = float(rek_spec.get("kredit_pph25", 0.0) or 0.0)
        rek.hasKreditPPhLainRekon = float(rek_spec.get("kredit_lain", 0.0) or 0.0)
        rek_objs.append(rek)
    if rek_objs:
        wp.hasEvaluasiRekonsiliasi = rek_objs
        created["rekonsiliasi"] = rek_objs

    # 4. PosKoreksiFiskal Badan
    kf_specs = entities.get("koreksi_fiskal") or []
    kf_objs = []
    for idx, kf in enumerate(kf_specs, 1):
        kind = str(kf.get("jenis", "")).upper()
        cls_map = {
            "SUAP": ns.PosSuapGratifikasi,
            "SUAP_GRATIFIKASI": ns.PosSuapGratifikasi,
            "PASAL_9": ns.KoreksiPositifPasal9,
            "POSITIF": ns.KoreksiPositifPasal9,
            "NEGATIF": ns.KoreksiNegatifFiskal,
            "PROMOSI": ns.PosBiayaPromosi,
            "PIUTANG": ns.PosPiutangTakTertagih,
            "NATURA": ns.PosNatura,
            "SUMBANGAN": ns.PosSumbangan,
            "DER": ns.PosBungaPinjamanDER,
            "VOKASI": ns.PosVokasi200,
        }
        cls = cls_map.get(kind, ns.KoreksiPositifPasal9)
        ind = cls(f"{wid}_KF_{idx}")
        if cls is ns.PosBungaPinjamanDER:
            ind.hasUtangRataRata = float(kf.get("utang_rata_rata", 0.0) or 0.0)
            ind.hasModalRataRata = float(kf.get("modal_rata_rata", 0.0) or 0.0)
            ind.hasBiayaBungaPinjaman = float(kf.get("biaya_bunga", kf.get("nilai", 0.0)) or 0.0)
        else:
            ind.hasNilaiKomersialPos = float(kf.get("nilai", 0.0) or 0.0)
        if cls is ns.PosBiayaPromosi:
            ind.memilikiDaftarNominatif = bool(kf.get("ada_daftar_nominatif", False))
        elif cls is ns.PosPiutangTakTertagih:
            ind.memenuhiSyaratPMK105 = bool(kf.get("memenuhi_syarat_pmk105", False))
        elif cls is ns.PosNatura:
            ind.hasNilaiNaturaDeductible = float(kf.get("nilai_deductible", 0.0) or 0.0)
        elif cls is ns.PosSumbangan:
            ind.hasLabaFiskalTahunLalu = float(kf.get("laba_fiskal_tahun_lalu", 0.0) or 0.0)
        elif cls is ns.PosVokasi200:
            ind.isVokasiDisetujui = bool(kf.get("disetujui", True))
        kf_objs.append(ind)
    if kf_objs:
        wp.hasPosKoreksiFiskal = kf_objs
        link_entity_chain(kf_objs, "isPosFiskalPertama", "urutanPosFiskalBerikutnya", "isPosFiskalTerakhir")
        created["koreksi_fiskal"] = kf_objs

    # 5. AsetFiskal (Penyusutan & Amortisasi)
    aset_specs = entities.get("aset_fiskal") or []
    aset_objs = []
    for idx, af in enumerate(aset_specs, 1):
        cls_map = {
            "K1": ns.Kelompok1_Berwujud,
            "KELOMPOK_1": ns.Kelompok1_Berwujud,
            "K2": ns.Kelompok2_Berwujud,
            "KELOMPOK_2": ns.Kelompok2_Berwujud,
            "K3": ns.Kelompok3_Berwujud,
            "KELOMPOK_3": ns.Kelompok3_Berwujud,
            "K4": ns.Kelompok4_Berwujud,
            "KELOMPOK_4": ns.Kelompok4_Berwujud,
            "BANGUNAN_PERMANEN": ns.BangunanPermanen,
            "BANGUNAN_NON_PERMANEN": ns.BangunanNonPermanen,
            "TB_K1": ns.Kelompok1_TakBerwujud,
            "TB_K2": ns.Kelompok2_TakBerwujud,
            "TB_K3": ns.Kelompok3_TakBerwujud,
            "TB_K4": ns.Kelompok4_TakBerwujud,
        }
        cls = cls_map.get(str(af.get("kelompok", "K1")).upper(), ns.Kelompok1_Berwujud)
        ind = cls(f"{wid}_Aset_{idx}")
        metode = str(af.get("metode", "GL")).upper()
        if cls in (ns.BangunanPermanen, ns.BangunanNonPermanen):
            metode = "GL"
        ind.hasMetodePenyusutan = metode
        ind.hasHargaPerolehan = float(af.get("harga_perolehan", 0.0) or 0.0)
        ind.hasNilaiSisaBukuFiskal = float(af.get("nilai_sisa_buku", af.get("harga_perolehan", 0.0)) or 0.0)
        ind.hasBulanPakaiTahunIni = int(af.get("bulan_pakai", 12) or 12)
        ind.isTahunAkhirManfaat = bool(af.get("tahun_akhir", False))
        ind.hasPenyusutanKomersialAset = float(af.get("penyusutan_komersial", 0.0) or 0.0)
        aset_objs.append(ind)
    if aset_objs:
        wp.hasAsetFiskal = aset_objs
        link_entity_chain(aset_objs, "isAsetPertama", "urutanAsetBerikutnya", "isAsetTerakhir")
        created["aset_fiskal"] = aset_objs

    # 6. PosKompensasiKerugian 5 Tahun
    rugi_specs = entities.get("kompensasi_kerugian") or []
    rugi_objs = []
    for idx, rg in enumerate(rugi_specs, 1):
        ind = ns.PosKompensasiKerugian(f"{wid}_Rugi_{idx}")
        ind.hasUsiaKerugianTahun = int(rg.get("usia_tahun", 1))
        ind.hasNilaiKerugianTahun = float(rg.get("nilai_rugi", 0.0) or 0.0)
        rugi_objs.append(ind)
    if rugi_objs:
        wp.hasPosKompensasiKerugian = rugi_objs
        link_entity_chain(rugi_objs, "isRugiPertama", "urutanRugiBerikutnya", "isRugiTerakhir")
        created["kompensasi_kerugian"] = rugi_objs

    # 7. KreditPajakTahunan Badan (22/23/24/25)
    kr_spec = entities.get("kredit_pajak")
    if isinstance(kr_spec, dict):
        kr = ns.KreditPajakTahunan(f"{wid}_KreditTahunan")
        kr.hasKreditPPh22 = float(kr_spec.get("pph22", 0.0) or 0.0)
        kr.hasKreditPPh23 = float(kr_spec.get("pph23", 0.0) or 0.0)
        kr.hasPenghasilanLNKredit = float(kr_spec.get("penghasilan_ln", 0.0) or 0.0)
        kr.hasPajakDibayarLN = float(kr_spec.get("pajak_dibayar_ln", 0.0) or 0.0)
        kr.hasKreditPPh25 = float(kr_spec.get("pph25", 0.0) or 0.0)
        wp.hasKreditPajakTahunan = [kr]
        created["kredit_pajak"] = [kr]

    # 8. EvaluasiPP55, TP Doc, Pillar Two
    pp55_spec = entities.get("pp55")
    if isinstance(pp55_spec, dict):
        ev = ns.EvaluasiPP55(f"{wid}_EvalPP55")
        ev.hasJenisWPPP55 = str(pp55_spec.get("jenis_wp", "OP"))
        ev.hasStatusKawinPP55 = str(pp55_spec.get("status_kawin", "KK"))
        ev.hasOmzetWPPP55 = float(pp55_spec.get("omzet_wp", 0.0) or 0.0)
        ev.hasOmzetPasanganPP55 = float(pp55_spec.get("omzet_pasangan", 0.0) or 0.0)
        ev.hasOmzetPTPeroranganPP55 = float(pp55_spec.get("omzet_pt_perorangan", 0.0) or 0.0)
        ev.hasOmzetOPPemilikPP55 = float(pp55_spec.get("omzet_op_pemilik", 0.0) or 0.0)
        ev.hasOmzetGabunganExplicitPP55 = (
            float(pp55_spec["omzet_gabungan_explicit"])
            if pp55_spec.get("omzet_gabungan_explicit") is not None
            else -1.0
        )
        ev.hasTahunPajakPP55 = int(pp55_spec.get("tahun_pajak", 2026))
        ev.hasTahunMulaiPP55 = int(pp55_spec.get("tahun_mulai_pp55") or 0)
        ev.hasTahunTerdaftarKoperasiPP55 = int(pp55_spec.get("tahun_terdaftar") or 0)
        if "masa_berlaku_selesai" in pp55_spec and pp55_spec["masa_berlaku_selesai"] is not None:
            ev.hasMasaBerlakuSelesaiTahun = int(pp55_spec["masa_berlaku_selesai"])
        elif pp55_spec.get("tahun_mulai_pp55") is not None or pp55_spec.get("use_no_default_end"):
            ev.hasMasaBerlakuSelesaiTahun = 0
        else:
            ev.hasMasaBerlakuSelesaiTahun = 2029
        ev.isBukanUsahaPP55 = bool(pp55_spec.get("is_bukan_usaha", False))
        ev.isPekerjaanBebasSekunderPP55 = bool(pp55_spec.get("is_pekerjaan_bebas_sekunder", False))
        ev.isMemilihTarifUmumPP55 = bool(pp55_spec.get("memilih_tarif_umum", False))
        ev.isKenaPasal57_2b = bool(pp55_spec.get("is_pekerjaan_bebas", False) or pp55_spec.get("pt_perorangan_jasa_khusus", False))
        ev.isMendapatFasilitas31A_KEK = bool(pp55_spec.get("fasilitas_lain", False))
        wp.hasEvaluasiPP55 = [ev]
        created["pp55"] = [ev]

    tp_spec = entities.get("transfer_pricing")
    if isinstance(tp_spec, dict):
        tp = ns.EvaluasiTransferPricing(f"{wid}_EvalTP")
        tp.hasOmzetTP = float(tp_spec.get("omzet", props.get("hasOmzetTahunan", 0.0)) or 0.0)
        tp.hasTransaksiAfiliasiBarang = float(tp_spec.get("afiliasi_barang", 0.0) or 0.0)
        tp.hasTransaksiAfiliasiJasa = float(tp_spec.get("afiliasi_jasa", 0.0) or 0.0)
        tp.isAdaTransaksiAfiliasi = bool(
            tp_spec.get("ada_transaksi_afiliasi", (tp.hasTransaksiAfiliasiBarang + tp.hasTransaksiAfiliasiJasa) > 0)
        )
        tp.isAfiliasiTarifRendah = bool(tp_spec.get("afiliasi_tarif_rendah", False))
        tp.hasOmzetKonsolidasiGrupIDR = float(tp_spec.get("omzet_grup_konsolidasi", 0.0) or 0.0)
        wp.hasEvaluasiTP = [tp]
        created["transfer_pricing"] = [tp]

    p2_spec = entities.get("pillar_two")
    if isinstance(p2_spec, dict):
        p2 = ns.EvaluasiPillarTwo(f"{wid}_EvalPillarTwo")
        p2.hasOmzetGrupEUR = float(p2_spec.get("omzet_grup_eur", 0.0) or 0.0)
        p2.hasGloBEIncomeIDR = float(p2_spec.get("globe_income_idr", 0.0) or 0.0)
        p2.hasCoveredTaxesIDR = float(p2_spec.get("covered_taxes_idr", 0.0) or 0.0)
        p2.hasSBIEIDR = float(p2_spec.get("sbie_idr", 0.0) or 0.0)
        wp.hasEvaluasiPillarTwo = [p2]
        created["pillar_two"] = [p2]

    # 9. TransaksiPPN & PPnBM
    ppn_specs = entities.get("transaksi_ppn") or []
    ppn_objs = []
    for idx, tp in enumerate(ppn_specs, 1):
        kind = str(tp.get("jenis", "LOKAL")).upper()
        cls_map = {
            "LOKAL": ns.PenyerahanLokal,
            "NILAI_LAIN": ns.PenyerahanLokal,
            "MEWAH": ns.PenyerahanMewah,
            "EKSPOR": ns.EksporBKPJKP,
            "KMS": ns.KegiatanMembangunSendiri,
            "BESARAN_TERTENTU": ns.TransaksiBesaranTertentu,
            "KBL_DTP": ns.TransaksiKBLDTP,
            "PMSE": ns.TransaksiPMSEDigital,
            "MASUKAN": ns.PerolehanBKPJKP,
            "PEROLEHAN": ns.PerolehanBKPJKP,
        }
        cls = cls_map.get(kind, ns.PenyerahanLokal)
        ind = cls(f"{wid}_PPN_{idx}")
        if cls is ns.PerolehanBKPJKP:
            ind.hasNilaiPPNMasukanInput = float(tp.get("nilai_ppn_masukan", tp.get("nilai", 0.0)) or 0.0)
            ind.isFakturPajakLengkap = bool(tp.get("faktur_lengkap", True))
            ind.isBerhubungan3M = bool(tp.get("berhubungan_3m", True))
            ind.isBukanKendaraanDibatasi = bool(tp.get("bukan_sedan_station_wagon", True))
            ind.hasUsiaFakturBulan = int(tp.get("usia_faktur_bulan", 1))
            ind.isBukanSkemaBesaranTertentu = bool(tp.get("bukan_besaran_tertentu", True))
        else:
            ind.hasHargaJualPPN = float(tp.get("nilai", tp.get("harga_jual", 0.0)) or 0.0)
            if cls is ns.PenyerahanMewah:
                ind.hasTarifPPnBMPersen = float(tp.get("tarif_ppnbm_persen", 0.0) or 0.0)
            elif cls is ns.TransaksiBesaranTertentu:
                ind.hasTarifBesaranTertentuPersen = float(tp.get("tarif_persen", 1.1) or 1.1)
            elif cls is ns.TransaksiKBLDTP:
                ind.hasTarifPPNDTPPersen = float(tp.get("tarif_dtp_persen", 10.0) or 10.0)
        ppn_objs.append(ind)
    if ppn_objs:
        wp.hasTransaksiPPN = ppn_objs
        link_entity_chain(ppn_objs, "isTransaksiPPNPertama", "urutanTransaksiPPNBerikutnya", "isTransaksiPPNTerakhir")
        created["transaksi_ppn"] = ppn_objs

    # 10. TransaksiPemotonganPPh (PPh 21 Pesangon/Pensiun, PPh 22, 23, 26, 15, Final 4(2))
    pot_specs = entities.get("transaksi_potput") or []
    pot_objs = []
    for idx, pt in enumerate(pot_specs, 1):
        pasal = str(pt.get("pasal", "FINAL_4_2")).upper()
        cls_map = {
            "PPH_21_PESANGON": ns.TransaksiPPh21_Pesangon,
            "PESANGON": ns.TransaksiPPh21_Pesangon,
            "PPH_21_PENSIUN": ns.TransaksiPPh21_Pensiun,
            "PENSIUN": ns.TransaksiPPh21_Pensiun,
            "22": ns.TransaksiPPh22,
            "PPH22": ns.TransaksiPPh22,
            "PPH_22": ns.TransaksiPPh22,
            "23": ns.TransaksiPPh23,
            "PPH23": ns.TransaksiPPh23,
            "PPH_23": ns.TransaksiPPh23,
            "26": ns.TransaksiPPh26,
            "PPH26": ns.TransaksiPPh26,
            "PPH_26": ns.TransaksiPPh26,
            "15": ns.TransaksiPPh15,
            "PPH15": ns.TransaksiPPh15,
            "PPH_15": ns.TransaksiPPh15,
            "FINAL_4_2": ns.TransaksiPPhFinal4_2,
            "4_2": ns.TransaksiPPhFinal4_2,
        }
        cls = cls_map.get(pasal, ns.TransaksiPPhFinal4_2)
        ind = cls(f"{wid}_Potput_{idx}")
        ind.hasBrutoPotput = float(pt.get("bruto", 0.0) or 0.0)
        ind.hasJenisObjekPotput = str(pt.get("jenis_objek", "SEWA_TANAH_BANGUNAN")).upper()
        ind.isPenerimaTanpaNPWP = bool(pt.get("tanpa_npwp", False))
        if cls is ns.TransaksiPPh26:
            ind.isMemilikiSKD_DGT = bool(pt.get("ada_skd_dgt", pt.get("memiliki_skd_dgt", False)))
            if pt.get("tarif_p3b_persen") is not None:
                ind.hasTarifP3BInput = float(pt["tarif_p3b_persen"])
        elif cls is ns.TransaksiPPhFinal4_2 and "pokok_deposito" in pt:
            ind.hasPokokDepositoTrans = float(pt["pokok_deposito"] or 0.0)
        pot_objs.append(ind)
    if pot_objs:
        wp.hasTransaksiPotput = pot_objs
        link_entity_chain(pot_objs, "isPotputPertama", "urutanPotputBerikutnya", "isPotputTerakhir")
        created["transaksi_potput"] = pot_objs

    # 11. ObjekPBB (PBB-P3L Pusat & PBB-P2 Daerah)
    pbb_specs = entities.get("objek_pbb") or []
    p3l_objs, p2_objs = [], []
    for idx, po in enumerate(pbb_specs, 1):
        jenis_po = str(po.get("jenis", "")).upper()
        if "kategori" in po:
            kat = str(po.get("kategori", "PBB_P2")).upper()
        elif jenis_po == "P3L":
            kat = str(po.get("sektor", "MINERBA")).upper()
        else:
            kat = "PBB_P2"
        if kat == "PBB_P2":
            ind = ns.ObjekPBB_P2(f"{wid}_PBB_P2_{idx}")
            ind.hasNJOPTotalP2 = float(po.get("njop", 0.0) or 0.0)
            ind.hasNJOPTKPObjekInput = float(po.get("njoptkp", 10_000_000.0) or 0.0)
            ind.hasNJKPPBBPersen = float(po.get("njkp_persen", 100.0) or 100.0)
            kode_tarif = po.get("kode_tarif", po.get("tarif_khusus"))
            if kode_tarif:
                ind.hasKodeTarifKhususPBB = str(kode_tarif)
            else:
                ind.hasTarifPBBP2Persen = float(po.get("tarif_persen", 0.5) or 0.5)
            p2_objs.append(ind)
        else:
            sektor_map = {
                "PERKEBUNAN": ns.PBB_Perkebunan,
                "PERHUTANAN": ns.PBB_Perhutanan,
                "MIGAS": ns.PBB_PertambanganMigas,
                "PANAS_BUMI": ns.PBB_PertambanganPanasBumi,
                "MINERBA": ns.PBB_PertambanganMinerba,
                "LAINNYA": ns.PBB_SektorLainnya,
            }
            cls = sektor_map.get(kat, ns.PBB_PertambanganMinerba)
            ind = cls(f"{wid}_PBB_P3L_{idx}")
            use_def = po.get("njoptkp") is None
            ind.isPakaiNJOPTKPDefault = use_def
            if not use_def:
                ind.hasNJOPTKPObjekInput = float(po["njoptkp"])
            if "njop_bumi" in po or "njop_bangunan" in po:
                ind.hasNJOPBumiP3L = float(po.get("njop_bumi", 0.0) or 0.0)
                ind.hasNJOPBangunanP3L = float(po.get("njop_bangunan", 0.0) or 0.0)
            else:
                ind.hasNJOPBumiP3L = float(po.get("njop", 0.0) or 0.0)
                ind.hasNJOPBangunanP3L = 0.0
            p3l_objs.append(ind)
    all_pbb = p3l_objs + p2_objs
    if all_pbb:
        wp.hasObjekPBB = all_pbb
    if p3l_objs:
        link_entity_chain(p3l_objs, "isObjekP3LPertama", "urutanP3LBerikutnya", "isObjekP3LTerakhir")
    if p2_objs:
        link_entity_chain(p2_objs, "isObjekP2Pertama", "urutanP2Berikutnya", "isObjekP2Terakhir")
    if all_pbb:
        created["objek_pbb"] = all_pbb

    # 12. KendaraanBermotor (Multi Kendaraan PKB + Opsen 66%)
    kend_specs = entities.get("kendaraan") or []
    kend_objs = []
    for idx, kd in enumerate(kend_specs, 1):
        ind = ns.KendaraanBermotor(f"{wid}_Kend_{idx}")
        ind.hasNJKB = float(kd.get("njkb", 0.0) or 0.0)
        ind.hasBobotKendaraan = float(kd.get("bobot", 1.0) or 1.0)
        ind.hasTarifPKBPersen = float(kd.get("tarif_pkb_persen", 1.2) or 1.2)
        ind.hasTarifOpsenPKBPersen = float(kd.get("tarif_opsen_persen", 66.0) or 0.0)
        ind.kepemilikanKendaraanKe = int(kd.get("urutan_kepemilikan", idx))
        kend_objs.append(ind)
    if kend_objs:
        wp.hasKendaraan = kend_objs
        link_entity_chain(kend_objs, "isKendaraanPertama", "urutanKendaraanBerikutnya", "isKendaraanTerakhir")
        created["kendaraan"] = kend_objs

    # 13. TransaksiPerolehanProperti (BPHTB)
    bphtb_specs = entities.get("properti_bphtb") or []
    bphtb_objs = []
    for idx, bp in enumerate(bphtb_specs, 1):
        ind = ns.TransaksiPerolehanProperti(f"{wid}_Prop_{idx}")
        ind.hasNPOP = float(bp.get("npop", 0.0) or 0.0)
        ind.hasNPOPTKP = float(bp.get("npoptkp", 80_000_000.0) or 0.0)
        ind.hasTarifBPHTBPersen = float(bp.get("tarif_persen", 5.0) or 5.0)
        bphtb_objs.append(ind)
    if bphtb_objs:
        wp.hasTransaksiProperti = bphtb_objs
        link_entity_chain(bphtb_objs, "isPropertiPertama", "urutanPropertiBerikutnya", "isPropertiTerakhir")
        created["properti_bphtb"] = bphtb_objs

    # 14. TransaksiPajakDaerahLain (BBNKB, PBJT, Listrik Industri, Hiburan, Reklame, PAT, MBLB, Walet, Rokok)
    daerah_specs = entities.get("pajak_daerah_lain") or []
    daerah_objs = []
    for idx, pd in enumerate(daerah_specs, 1):
        kind = str(pd.get("jenis", "PBJT_UMUM")).upper()
        cls_map = {
            "BBNKB": ns.TransaksiBBNKB,
            "PBJT": ns.TransaksiPBJT_Umum,
            "PBJT_UMUM": ns.TransaksiPBJT_Umum,
            "PBJT_LISTRIK": ns.TransaksiPBJT_ListrikIndustri,
            "LISTRIK_INDUSTRI": ns.TransaksiPBJT_ListrikIndustri,
            "PBJT_LISTRIK_INDUSTRI": ns.TransaksiPBJT_ListrikIndustri,
            "PBJT_HIBURAN": ns.TransaksiPBJT_HiburanKhusus,
            "HIBURAN_KHUSUS": ns.TransaksiPBJT_HiburanKhusus,
            "PBJT_HIBURAN_KHUSUS": ns.TransaksiPBJT_HiburanKhusus,
            "REKLAME": ns.TransaksiReklame,
            "PAT": ns.TransaksiPAT,
            "MBLB": ns.TransaksiMBLB,
            "WALET": ns.TransaksiWalet,
            "ROKOK": ns.TransaksiRokok,
        }
        cls = cls_map.get(kind, ns.TransaksiPBJT_Umum)
        ind = cls(f"{wid}_Daerah_{idx}")
        ind.hasNilaiObjekDaerah = float(pd.get("nilai", pd.get("dasar_nilai", 0.0)) or 0.0)
        default_rate = {
            "BBNKB": 12.0, "PBJT": 10.0, "PBJT_UMUM": 10.0,
            "PBJT_HIBURAN": 40.0, "HIBURAN_KHUSUS": 40.0, "PBJT_HIBURAN_KHUSUS": 40.0,
            "REKLAME": 25.0, "PAT": 20.0, "MBLB": 20.0, "WALET": 10.0, "ROKOK": 10.0,
        }.get(kind, 10.0)
        if cls not in (ns.TransaksiPBJT_ListrikIndustri, ns.TransaksiRokok):
            ind.hasTarifDaerahPersen = float(pd.get("tarif_persen", default_rate))
        if cls is ns.TransaksiBBNKB:
            ind.hasTarifOpsenDaerahPersen = float(pd.get("tarif_opsen_persen", 66.0))
        elif cls is ns.TransaksiMBLB:
            ind.hasTarifOpsenDaerahPersen = float(pd.get("tarif_opsen_persen", 25.0))
        elif cls is ns.TransaksiPBJT_ListrikIndustri:
            ind.isListrikDihasilkanSendiri = bool(pd.get("dihasilkan_sendiri", False))
        elif cls is ns.TransaksiPBJT_HiburanKhusus:
            ind.isSpaKesehatanTradisionalTrans = bool(pd.get("spa_kesehatan_tradisional", False))
        daerah_objs.append(ind)
    if daerah_objs:
        wp.hasTransaksiDaerahLain = daerah_objs
        link_entity_chain(daerah_objs, "isDaerahPertama", "urutanDaerahBerikutnya", "isDaerahTerakhir")
        created["pajak_daerah_lain"] = daerah_objs

    # 15. EvaluasiSanksiBungaKUP
    sanksi_specs = entities.get("sanksi_kup") or []
    sanksi_objs = []
    for idx, sk in enumerate(sanksi_specs, 1):
        pasal = str(sk.get("pasal", "13_2B")).upper()
        cls_map = {
            "8_5A": ns.SanksiPasal8_5a,
            "9_2B": ns.SanksiPasal9_2b,
            "13_2B": ns.SanksiPasal13_2b,
            "13_3C": ns.SanksiPasal13_3c,
            "14_5A": ns.SanksiPasal14_5a,
            "19": ns.SanksiPasal19,
        }
        cls = cls_map.get(pasal, ns.SanksiPasal13_2b)
        ind = cls(f"{wid}_SanksiKUP_{idx}")
        use_def = sk.get("suku_bunga_acuan") is None
        ind.isPakaiSukuBungaDefault = use_def
        if not use_def:
            ind.hasSukuBungaInput = float(sk["suku_bunga_acuan"])
        ind.hasPokokKurangBayar = float(sk.get("pokok_kurang_bayar", 0.0) or 0.0)
        ind.hasBulanTerlambat = float(sk.get("bulan_terlambat", 0.0) or 0.0)
        sanksi_objs.append(ind)
    if sanksi_objs:
        wp.hasEvaluasiSanksiKUP = sanksi_objs
        link_entity_chain(sanksi_objs, "isSanksiPertama", "urutanSanksiBerikutnya", "isSanksiTerakhir")
        created["sanksi_kup"] = sanksi_objs

    # Bridge legacy flat props -> entities bila entitas eksplisit belum diberikan
    materialize_legacy_entities(wp, props, ns, entities)
    return created


def _create_demo_scenarios(onto) -> None:
    """Bangun 15 skenario demo legacy + 7 skenario entity-centric untuk seluruh domain."""
    scenarios = [
        ("PT_Pionir_Investasi_1_5T", "PT", {"hasOmzetTahunan": 50_000_000_000.0, "hasNilaiInvestasi": 1_500_000_000_000.0, "isPerseroanTerbuka": False, "isIndustriPionir": True, "isPenanamanModalBaru": True, "isUMKM_PP55": False, "hasNPWP": True, "isPenyerahanNonMewahPPN": True, "hasSuratKeteranganFiskal": True, "isBelumPernahPutusTaxHoliday": True}, {}),
        ("PT_TechStartup_001", "PT", {"hasOmzetTahunan": 60_000_000_000.0, "isPerseroanTerbuka": False, "isUMKM_PP55": False, "hasNPWP": True, "isPenyerahanNonMewahPPN": True}, {}),
        ("PT_Terbuka_001", "PT", {"hasOmzetTahunan": 200_000_000_000.0, "hasPersentaseSahamPublik": 45.0, "isPerseroanTerbuka": True, "isUMKM_PP55": False, "hasNPWP": True, "isPenyerahanBKP_Mewah": True, "hasJumlahPemegangSahamPublik": 350, "hasHariTerpenuhiTbk": 200}, {}),
        ("CV_UMKM_Aktif_001", "CV", {"hasOmzetTahunan": 2_400_000_000.0, "isPerseroanTerbuka": False, "isUMKM_PP55": True, "hasNPWP": True}, {}),
        ("CV_UMKM_Lewat_4_8M", "CV", {"hasOmzetTahunan": 5_500_000_000.0, "isPerseroanTerbuka": False, "isUMKM_PP55": True, "hasNPWP": True, "isPenyerahanNonMewahPPN": True}, {}),
        ("BUT_TechGlobal_001", "BUT", {"hasOmzetTahunan": 3_000_000_000.0, "isUMKM_PP55": True, "hasNPWP": True}, {}),
        ("OP_Dokter_MultiPeran_001", "OrangPribadi", {"hasOmzetTahunan": 300_000_000.0, "isUMKM_PP55": True, "hasNPWP": True, "isPendudukIndonesia": True, "isSubjekLuarNegeri": False, "isKawin": False, "hasJumlahTanggungan": 0, "hasPenghasilanKenaPajakTahunan": 300_000_000.0, "memilikiPekerjaan": ["PegawaiTetap_Swasta", "Pedagang_ECommerce", "Dokter"]}, {}),
        ("OP_Influencer_NPPN_001", "OrangPribadi", {"hasOmzetTahunan": 1_200_000_000.0, "isUMKM_PP55": True, "hasNPWP": True, "isPendudukIndonesia": True, "isSubjekLuarNegeri": False, "hasPenghasilanKenaPajakTahunan": 400_000_000.0, "memilikiPekerjaan": ["Influencer_KontenKreator"]}, {}),
        ("OP_UMKM_Kuliner_1_2M", "OrangPribadi", {"hasOmzetTahunan": 1_200_000_000.0, "isUMKM_PP55": True, "hasNPWP": True, "isPendudukIndonesia": True, "isSubjekLuarNegeri": False, "memilikiPekerjaan": ["Usaha_Kuliner_Warung"]}, {}),
        ("OP_Pegawai_K2_001", "OrangPribadi", {"hasNPWP": True, "isPendudukIndonesia": True, "isSubjekLuarNegeri": False, "isKawin": True, "hasJumlahTanggungan": 2, "hasPenghasilanKenaPajakTahunan": 120_000_000.0, "hasJumlahPemberiKerja": 2, "memilikiPekerjaan": ["PegawaiTetap_Swasta"]}, {}),
        ("OP_KendaraanKedua_DKI", "OrangPribadi", {"hasJumlahKendaraan": 2, "hasNPWP": True, "isDomisiliDKI": True, "isMilikPribadi": True, "isPendudukIndonesia": True}, {}),
        ("OP_Jabar_PKB2_001", "OrangPribadi", {"hasJumlahKendaraan": 2, "hasNPWP": True, "isMilikPribadi": True, "isPendudukIndonesia": True, "berdomisiliDi": "Wilayah_Jawa_Barat"}, {}),
        ("PT_Spa_Kesehatan_DKI", "PT", {"hasOmzetTahunan": 3_000_000_000.0, "isPerseroanTerbuka": False, "isUMKM_PP55": False, "hasNPWP": True, "isDomisiliDKI": True, "isMemilikiObjekPBB": True, "isUsahaSpaKesehatanTradisional": True}, {}),
        ("PT_Surabaya_Properti_001", "PT", {"hasOmzetTahunan": 4_000_000_000.0, "isPerseroanTerbuka": False, "isUMKM_PP55": False, "hasNPWP": True, "isMemilikiObjekPBB": True, "isUsahaHiburanSpaUmum": True, "hasNilaiNJOP": 1_500_000_000.0, "berdomisiliDi": "Wilayah_Kota_Surabaya"}, {}),
        ("PT_Risiko_Sanksi_001", "PT", {"hasOmzetTahunan": 10_000_000_000.0, "isPerseroanTerbuka": False, "isUMKM_PP55": False, "hasNPWP": True, "isTerlambatLaporSPT": True, "isBandingDitolak": True, "isPenyerahanNonMewahPPN": True}, {}),
        # 7 Skenario Baru Entity-Centric (6 Domain Baru + OP Multi-Sumber)
        ("OP_MultiSumber_K2_001", "OrangPribadi", {"hasNPWP": True, "isPendudukIndonesia": True, "isKawin": True, "hasJumlahTanggungan": 2, "memilikiStatusPTKP": "PTKP_K_2"}, {
            "sumber_penghasilan": [
                {"jenis": "GAJI", "bruto_tahunan": 200_000_000.0, "iuran_pensiun_tahunan": 4_000_000.0},
                {"jenis": "PEKERJAAN_BEBAS", "bruto_tahunan": 400_000_000.0, "tarif_nppn_persen": 50.0},
            ],
        }),
        ("PT_PPnBM_KreditPM_001", "PT", {"hasOmzetTahunan": 15_000_000_000.0, "hasNPWP": True, "isUMKM_PP55": False, "isPerseroanTerbuka": False}, {
            "transaksi_ppn": [
                {"jenis": "MEWAH", "nilai": 1_000_000_000.0, "tarif_ppnbm_persen": 20.0},
                {"jenis": "LOKAL", "nilai": 500_000_000.0},
                {"jenis": "MASUKAN", "nilai": 40_000_000.0, "faktur_lengkap": True, "berhubungan_3m": True},
            ],
        }),
        ("PT_KoreksiFiskal_PillarTwo_001", "PT", {"hasOmzetTahunan": 40_000_000_000.0, "hasLabaKomersial": 2_000_000_000.0, "hasNPWP": True, "isUMKM_PP55": False, "isPerseroanTerbuka": False, "hasBiayaSuapGratifikasiIDR": 100_000_000.0}, {
            "koreksi_fiskal": [
                {"jenis": "SUAP", "nilai": 100_000_000.0},
                {"jenis": "DER", "utang_rata_rata": 8_000_000_000.0, "modal_rata_rata": 1_000_000_000.0, "biaya_bunga": 400_000_000.0},
            ],
            "aset_fiskal": [{"kelompok": "K1", "metode": "GL", "harga_perolehan": 120_000_000.0, "bulan_pakai": 12, "penyusutan_komersial": 40_000_000.0}],
            "kompensasi_kerugian": [{"usia_tahun": 2, "nilai_rugi": 310_000_000.0}],
            "kredit_pajak": {"pph22": 20_000_000.0, "pph23": 30_000_000.0, "penghasilan_ln": 500_000_000.0, "pajak_dibayar_ln": 150_000_000.0, "pph25": 120_000_000.0},
            "pillar_two": {"omzet_grup_eur": 800_000_000.0, "globe_income_idr": 10_000_000_000.0, "covered_taxes_idr": 1_000_000_000.0, "sbie_idr": 2_000_000_000.0},
        }),
        ("PT_Potput_SektorKhusus_001", "PT", {"hasOmzetTahunan": 12_000_000_000.0, "hasNPWP": True}, {
            "transaksi_potput": [
                {"pasal": "22", "jenis_objek": "IMPOR_API", "bruto": 200_000_000.0, "tanpa_npwp": True},
                {"pasal": "26", "jenis_objek": "P3B", "bruto": 100_000_000.0, "ada_skd_dgt": True, "tarif_p3b_persen": 10.0},
                {"pasal": "FINAL_4_2", "jenis_objek": "KRIPTO_PMK50_DN", "bruto": 1_000_000_000.0},
            ],
        }),
        ("PT_Tambang_PBBP3L_001", "PT", {"hasOmzetTahunan": 90_000_000_000.0, "hasNPWP": True}, {
            "objek_pbb": [{"kategori": "MINERBA", "njop_bumi": 10_000_000_000.0, "njop_bangunan": 8_000_000.0}],
        }),
        ("PT_HKPD_Daerah_Lengkap_001", "PT", {"hasOmzetTahunan": 25_000_000_000.0, "hasNPWP": True}, {
            "kendaraan": [{"njkb": 300_000_000.0, "tarif_pkb_persen": 1.2, "tarif_opsen_persen": 66.0}],
            "pajak_daerah_lain": [
                {"jenis": "PBJT_LISTRIK_INDUSTRI", "nilai": 500_000_000.0, "dihasilkan_sendiri": False},
                {"jenis": "MBLB", "nilai": 200_000_000.0, "tarif_persen": 20.0, "tarif_opsen_persen": 25.0},
            ],
        }),
        ("PT_KUP_Bunga_Risiko_001", "PT", {"hasOmzetTahunan": 6_000_000_000.0, "isPKP": False, "isTerlambatLaporSPT": True, "hasBulanTerlambatSPTWP": 10.0, "hasBiayaSuapGratifikasiIDR": 100_000_000.0}, {
            "sanksi_kup": [{"pasal": "13_2B", "pokok_kurang_bayar": 100_000_000.0, "bulan_terlambat": 10.0, "suku_bunga_acuan": 5.4}],
        }),
    ]

    with onto:
        for wid, wp_kind, props, ents in scenarios:
            cls = getattr(onto, wp_kind)
            wp = cls(wid)
            for k, v in props.items():
                if k == "memilikiPekerjaan":
                    wp.memilikiPekerjaan = [onto[j] for j in v if onto[j] is not None]
                elif k == "berdomisiliDi":
                    if onto[v] is not None:
                        wp.berdomisiliDi = [onto[v]]
                elif k == "memilikiStatusPTKP":
                    if onto[v] is not None:
                        wp.memilikiStatusPTKP = [onto[v]]
                elif hasattr(onto, k):
                    setattr(wp, k, v)
            init_wp_risk_defaults(wp, props, ents)
            materialize_entities(wp, props, onto, ents)


def export_full_rules_ttl(rules_list: List[dict], out_ttl: Path) -> int:
    """Ekspor seluruh 12.921 aturan hukum dari JSONL ke Turtle RDF terhubung dengan TBox KBR."""
    g = Graph()
    g.bind("kbr", KBR_NS)
    g.bind("rdf", RDF)
    g.bind("xsd", XSD)

    seen_docs = set()
    count = 0
    for r in rules_list:
        rid = r.get("rule_id")
        if not rid:
            continue
        uri = KBR_NS[f"Aturan_{_safe_id(rid)}"]
        rcls = KBR_NS[_rule_subclass_name(r.get("rule_type", ""))]
        g.add((uri, RDF.type, rcls))
        g.add((uri, KBR_NS.hasRuleId, Literal(rid, datatype=XSD.string)))

        doc_id = r.get("document_id") or r.get("doc_id") or ""
        if doc_id:
            reg_uri = KBR_NS[f"Reg_{_safe_id(doc_id)}"]
            g.add((uri, KBR_NS.diaturDalam, reg_uri))
            if doc_id not in seen_docs:
                seen_docs.add(doc_id)
                g.add((reg_uri, RDF.type, KBR_NS[_doc_subclass_name(doc_id)]))
                g.add((reg_uri, KBR_NS.hasDocumentId, Literal(doc_id, datatype=XSD.string)))
        loc = r.get("source_locator") or ""
        if loc:
            g.add((uri, KBR_NS.hasSourceLocator, Literal(loc, datatype=XSD.string)))
            g.add((uri, KBR_NS.diaturDalamPasal, KBR_NS[f"Pasal_{_safe_id(loc)}"]))
        quote = r.get("source_quote") or ""
        if quote:
            g.add((uri, KBR_NS.hasSourceQuote, Literal(quote, datatype=XSD.string)))
        status = r.get("validation_status") or "REVIEW_REQUIRED"
        g.add((uri, KBR_NS.hasStatusValidasi, Literal(status, datatype=XSD.string)))
        dom = r.get("domain") or ""
        if dom:
            dom_norm = dom if dom.startswith("Domain_") else f"Domain_{dom}"
            g.add((uri, KBR_NS.termasukDomain, KBR_NS[_safe_id(dom_norm)]))
        for mk_ref in r.get("mk_review_refs") or []:
            mk_safe = _safe_id(str(mk_ref))
            if not mk_safe.startswith("MK_"):
                mk_safe = f"MK_{mk_safe}"
            g.add((uri, KBR_NS.terdampakPutusanMK, KBR_NS[mk_safe]))
        for sm_ref in r.get("sema_tun_refs") or []:
            sm_safe = _safe_id(str(sm_ref))
            if not sm_safe.startswith("SEMA_"):
                sm_safe = f"SEMA_{sm_safe}"
            g.add((uri, KBR_NS.merujukSEMA, KBR_NS[sm_safe]))
        count += 1

    out_ttl.parent.mkdir(parents=True, exist_ok=True)
    g.serialize(destination=str(out_ttl), format="turtle")
    return count


def build_all_ontologies(
    *,
    rules_jsonl: Path,
    mk_dir: Path,
    sema_dir: Path,
    out_dir: Path,
    full_ttl_path: Path,
) -> dict:
    """Bangun seluruh artifak ontologi (modular OWL + unified TBox + reasoning OWL + kbr-data.ttl + rule_map.json)."""
    t0 = time.perf_counter()
    out_dir.mkdir(parents=True, exist_ok=True)

    rules_list: List[dict] = []
    with open(rules_jsonl, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                rules_list.append(json.loads(line))
    rules_by_id = {r["rule_id"]: r for r in rules_list if r.get("rule_id")}

    # 1. Modul OWL Terpisah (kbr_core.owl + 6 mod_*.owl)
    mod_dir = out_dir / "modules"
    modular_catalog = build_modular_ontologies(mod_dir, rules_by_id)

    # 2. Unified TBox & Katalog (tanpa demo scenarios) -> tbox.owl / tbox.ttl / kbr-core.ttl
    w = World()
    _, tbox_onto = build_tbox(w, rules_jsonl=rules_jsonl)
    catalog_map = _create_catalog_and_swrl(tbox_onto, rules_by_id)

    tbox_owl = out_dir / "kbr_pajak_tbox.owl"
    tbox_ttl = out_dir / "kbr_pajak_tbox.ttl"
    core_ttl = out_dir / "kbr-core.ttl"
    tbox_onto.save(file=str(tbox_owl), format="rdfxml")
    g_tbox = w.as_rdflib_graph()
    g_tbox.serialize(destination=str(tbox_ttl), format="turtle")
    g_tbox.serialize(destination=str(core_ttl), format="turtle")

    stats_tbox = {
        "classes": len(list(tbox_onto.classes())),
        "object_properties": len(list(tbox_onto.object_properties())),
        "data_properties": len(list(tbox_onto.data_properties())),
        "individuals": len(list(tbox_onto.individuals())),
        "swrl_rules": len(list(tbox_onto.rules())),
        "catalog_entries": len(catalog_map),
        "modular_catalog_entries": len(modular_catalog),
        "modules": list(DOMAIN_MODULES),
    }

    # 3. Unified Reasoning OWL (+ Demo Scenarios + Hybrid HermiT+SWRL Verification)
    _create_demo_scenarios(tbox_onto)
    swrl_stats = run_hybrid_reasoner(w, tbox_onto)
    reasoning_owl = out_dir / "kbr_pajak_reasoning.owl"
    tbox_onto.save(file=str(reasoning_owl), format="rdfxml")

    inferred_scenarios: Dict[str, dict] = {}
    for wp_ind in sorted(tbox_onto.WajibPajak.instances(), key=lambda x: x.name):
        inferred_scenarios[wp_ind.name] = {
            "wp_id": wp_ind.name,
            "inferred_classes": sorted(
                c.name for c in getattr(wp_ind, "INDIRECT_is_a", wp_ind.is_a)
                if hasattr(c, "name") and c.name != "Thing"
            ),
            "tarif": [t.name for t in getattr(wp_ind, "dikenaiTarif", []) or []],
            "fasilitas": [f.name for f in getattr(wp_ind, "memilikiFasilitas", []) or []],
            "kewajiban": [k.name for k in getattr(wp_ind, "memilikiKewajiban", []) or []],
            "sanksi": [s.name for s in getattr(wp_ind, "berisikoSanksi", []) or []],
            "indikasi_risiko": [r.name for r in getattr(wp_ind, "memilikiIndikasiRisiko", []) or []],
        }

    # 4. rule_map.json + kbr-data.ttl
    rule_map_path = out_dir / "rule_map.json"
    rule_map_path.write_text(json.dumps(catalog_map, ensure_ascii=False, indent=2), encoding="utf-8")
    exported_ttl_count = export_full_rules_ttl(rules_list, full_ttl_path)

    elapsed = round(time.perf_counter() - t0, 3)
    report = {
        "schema_version": "2.0.0",
        "elapsed_s": elapsed,
        "reasoning_classes": len(list(tbox_onto.classes())),
        "reasoning_individuals": len(list(tbox_onto.individuals())),
        "swrl_rules": stats_tbox["swrl_rules"],
        "full_rules_exported": exported_ttl_count,
        "tbox": stats_tbox,
        "tbox_stats": stats_tbox,
        "inferred_scenarios": inferred_scenarios,
        "swrl_demo_stats": {
            "rules_evaluated": swrl_stats.rules_evaluated,
            "firings": swrl_stats.firings,
            "triples_added": swrl_stats.triples_added,
            "hermit_passes": swrl_stats.hermit_passes,
        },
        "exported_ttl_rules": exported_ttl_count,
        "artifacts": {
            "modules_dir": str(mod_dir),
            "tbox_owl": str(tbox_owl),
            "tbox_ttl": str(tbox_ttl),
            "core_ttl": str(core_ttl),
            "reasoning_owl": str(reasoning_owl),
            "rule_map_json": str(rule_map_path),
            "full_rules_ttl": str(full_ttl_path),
        },
    }
    report_path = out_dir / "ontology_build_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def _extract_catalog_items_with_justifikasi(ind_list: Sequence[Any]) -> List[dict]:
    items = []
    for ind in sorted(ind_list, key=lambda x: x.name):
        justifikasi = []
        for at in getattr(ind, "didasarkanPadaAturan", []) or []:
            regs = []
            for rg in getattr(at, "diaturDalam", []) or []:
                did = getattr(rg, "hasDocumentId", None)
                if did and did not in regs:
                    regs.append(did)
            for p in getattr(at, "diaturDalamPasal", []) or []:
                for rg in getattr(p, "bagianDariRegulasi", []) or []:
                    did = getattr(rg, "hasDocumentId", None)
                    if did and did not in regs:
                        regs.append(did)
            justifikasi.append({
                "rule_id": getattr(at, "hasRuleId", None),
                "source_locator": getattr(at, "hasSourceLocator", None),
                "source_quote": getattr(at, "hasSourceQuote", None),
                "validation_status": getattr(at, "hasStatusValidasi", "VERIFIED"),
                "regulasi": regs,
                "mk_refs": [getattr(m, "hasDocumentId", m.name) for m in (getattr(at, "terdampakPutusanMK", []) or [])],
                "sema_refs": [s.name if not getattr(s, "hasDocumentId", None) else getattr(s, "hasDocumentId", None) for s in (getattr(at, "merujukSEMA", []) or [])],
            })
        items.append({
            "id": ind.name,
            "label": getattr(ind, "hasJudul", None) or (ind.label[0] if getattr(ind, "label", None) else ind.name),
            "tarif_persen": getattr(ind, "hasTarifPersen", None),
            "nominal_idr": getattr(ind, "hasNominalSanksi", None) or getattr(ind, "hasNominalRupiah", None),
            "justifikasi": justifikasi,
        })
    return items


def _collect_computed_outputs(wp: Any, created_entities: Dict[str, List[Any]], ns: Any) -> Tuple[dict, dict]:
    """Baca seluruh properti hasil kalkulasi SWRL dari individu WP & entitas OWL."""
    computed: Dict[str, Any] = {}
    for prop in ns.world.data_properties():
        if prop.name.startswith("hasil"):
            val = getattr(wp, prop.python_name, None)
            if val is not None and val != []:
                computed[prop.name] = val

    ent_out: Dict[str, Any] = {}
    if "sumber_penghasilan" in created_entities:
        ent_out["sumber_penghasilan"] = [
            {
                "id": s.name,
                "jenis": type(s).__name__,
                "biaya_jabatan": getattr(s, "hasilBiayaJabatanSumber", None),
                "neto": getattr(s, "hasilNetoSumber", None),
            }
            for s in created_entities["sumber_penghasilan"]
        ]
    if "koreksi_fiskal" in created_entities:
        ent_out["koreksi_fiskal"] = [
            {"id": k.name, "jenis": type(k).__name__, "koreksi": getattr(k, "hasilKoreksiFiskalPos", None)}
            for k in created_entities["koreksi_fiskal"]
        ]
    if "aset_fiskal" in created_entities:
        ent_out["aset_fiskal"] = [
            {
                "id": a.name,
                "jenis": type(a).__name__,
                "tarif_pct": getattr(a, "hasTarifPenyusutanPersen", None),
                "penyusutan_fiskal": getattr(a, "hasilPenyusutanFiskalAset", None),
                "koreksi_penyusutan": getattr(a, "hasilKoreksiPenyusutanAset", None),
            }
            for a in created_entities["aset_fiskal"]
        ]
    if "kompensasi_kerugian" in created_entities:
        ent_out["kompensasi_kerugian"] = [
            {"id": r.name, "usia": getattr(r, "hasUsiaKerugianTahun", None), "nilai_layak": getattr(r, "hasilKerugianLayak", None)}
            for r in created_entities["kompensasi_kerugian"]
        ]
    if "kredit_pajak" in created_entities:
        kr = created_entities["kredit_pajak"][0]
        ent_out["kredit_pajak"] = {
            "batas_24": getattr(kr, "hasBatasKreditPPh24", None),
            "kredit_24_diakui": getattr(kr, "hasilKreditPPh24Diakui", None),
            "total_kredit": getattr(kr, "hasilTotalKreditBadan", None),
        }
    if "pp55" in created_entities:
        ev = created_entities["pp55"][0]
        ent_out["pp55"] = {
            "eligible": getattr(ev, "hasilPP55Eligible", None),
            "status_kode": getattr(ev, "hasilPP55StatusKode", None),
            "alasan_kode": getattr(ev, "hasilPP55AlasanKode", None),
            "omzet_agregat": getattr(ev, "hasilPP55OmzetAgregat", None),
            "tahun_selesai": getattr(ev, "hasilTahunSelesaiPP55", None),
        }
    if "transfer_pricing" in created_entities:
        tp = created_entities["transfer_pricing"][0]
        ent_out["transfer_pricing"] = {
            "wajib_tp_doc": bool(getattr(tp, "hasilWajibTPDoc", False)),
            "wajib_cbcr": bool(getattr(tp, "hasilWajibCbCR", False)),
        }
    if "pillar_two" in created_entities:
        p2 = created_entities["pillar_two"][0]
        ent_out["pillar_two"] = {
            "globe_etr_pct": getattr(p2, "hasilGloBEETRPct", None),
            "top_up_tax_idr": getattr(p2, "hasilTopUpTaxPillarTwoIDR", None),
        }
    if "komparasi" in created_entities:
        ent_out["komparasi"] = [
            {
                "id": sk.name,
                "skema": type(sk).__name__,
                "tersedia": getattr(sk, "isSkemaTersediaKomparasi", None),
                "neto": getattr(sk, "hasilNetoSkemaIDR", None),
                "pkp": getattr(sk, "hasilPKPSkemaIDR", None),
                "pph": getattr(sk, "hasilPPhSkemaIDR", None),
            }
            for sk in created_entities["komparasi"]
        ]
    if "rekonsiliasi" in created_entities:
        rek_items = [
            {
                "id": rk.name,
                "mode": getattr(rk, "hasModeRekonsiliasi", None),
                "biaya_jabatan": getattr(rk, "hasilBiayaJabatanRekon", None),
                "neto_utama": getattr(rk, "hasilNetoUtamaRekon", None),
                "neto_sekunder": getattr(rk, "hasNetoSekunderRekon", None),
                "total_neto": getattr(rk, "hasilTotalNetoRekon", None),
                "ptkp": getattr(rk, "hasPTKPRekon", None),
                "pkp": getattr(rk, "hasilPKPRekon", None),
                "pph17": getattr(rk, "hasilPPh17Rekon", None),
                "max_lapisan": getattr(rk, "hasilMaxLapisanPPh17Rekon", None),
                "top_lapisan_dasar": getattr(rk, "hasilTopLapisanDasarRekon", None),
                "top_lapisan_pph": getattr(rk, "hasilTopLapisanPPhRekon", None),
                "pph_terutang": getattr(rk, "hasPPhTerutangRekon", None),
                "total_kredit": getattr(rk, "hasilTotalKreditRekon", None),
                "pph29_kurang_bayar": getattr(rk, "hasilPPh29KurangBayarRekon", None),
                "pph28a_lebih_bayar": getattr(rk, "hasilPPh28ALebihBayarRekon", None),
                "status": getattr(rk, "hasilStatusRekonsiliasiKode", None),
                "selisih_idr": getattr(rk, "hasilSelisihRekonsiliasiIDR", None),
            }
            for rk in created_entities["rekonsiliasi"]
        ]
        ent_out["rekonsiliasi"] = rek_items[0]
        ent_out["rekonsiliasi_list"] = rek_items

    # PPN (eksplisit atau legacy)
    ppn_list = created_entities.get("transaksi_ppn") or list(getattr(wp, "hasTransaksiPPN", []) or [])
    if ppn_list:
        ent_out["transaksi_ppn"] = [
            {
                "id": t.name,
                "jenis": type(t).__name__,
                "dpp": getattr(t, "hasilDPP_PPN", None),
                "ppn_keluaran": getattr(t, "hasilPPNKeluaranTrans", None),
                "ppn_masukan_kreditable": getattr(t, "hasilPMKreditableTrans", None),
                "pm_non_kreditable": getattr(t, "hasilPMNonKreditableTrans", None),
                "ppnbm": getattr(t, "hasilPPnBMTrans", None),
                "ppn_dtp": getattr(t, "hasilPPNDTPTrans", None),
            }
            for t in ppn_list
        ]

    pot_list = created_entities.get("transaksi_potput") or list(getattr(wp, "hasTransaksiPotput", []) or [])
    if pot_list:
        ent_out["transaksi_potput"] = [
            {
                "id": t.name,
                "pasal": type(t).__name__,
                "jenis": getattr(t, "hasJenisObjekPotput", None),
                "tarif_pct": getattr(t, "hasTarifPotputPersen", None),
                "pengali_non_npwp": getattr(t, "hasPengaliNonNPWP", None),
                "pph": getattr(t, "hasilPPhPotput", None),
            }
            for t in pot_list
        ]

    pbb_list = created_entities.get("objek_pbb") or list(getattr(wp, "hasObjekPBB", []) or [])
    if pbb_list:
        ent_out["objek_pbb"] = [
            {
                "id": o.name,
                "jenis": type(o).__name__,
                "njop_bersih": getattr(o, "hasilNJOPBersihPBB", None),
                "njkp_pct": getattr(o, "hasNJKPPBBPersen", None),
                "pbb_terutang": getattr(o, "hasilPBBTerutang", None),
            }
            for o in pbb_list
        ]

    if "kendaraan" in created_entities:
        ent_out["kendaraan"] = [
            {
                "id": k.name,
                "pkb_pokok": getattr(k, "hasilPKBPokok", None),
                "opsen_pkb": getattr(k, "hasilOpsenPKB", None),
                "total": getattr(k, "hasilTotalKendaraan", None),
            }
            for k in created_entities["kendaraan"]
        ]

    if "properti_bphtb" in created_entities:
        ent_out["properti_bphtb"] = [
            {"id": pr.name, "bphtb_terutang": getattr(pr, "hasilBPHTBTerutang", None)}
            for pr in created_entities["properti_bphtb"]
        ]

    if "pajak_daerah_lain" in created_entities:
        ent_out["pajak_daerah_lain"] = [
            {
                "id": d.name,
                "jenis": type(d).__name__,
                "pokok": getattr(d, "hasilPajakDaerahPokok", None),
                "opsen": getattr(d, "hasilOpsenPajakDaerah", None),
                "total": getattr(d, "hasilTotalPajakDaerahTrans", None),
            }
            for d in created_entities["pajak_daerah_lain"]
        ]

    if "sanksi_kup" in created_entities:
        ent_out["sanksi_kup"] = [
            {
                "id": s.name,
                "pasal": type(s).__name__,
                "tarif_bulanan_pct": getattr(s, "hasTarifBungaBulananPersen", None),
                "bulan_efektif": getattr(s, "hasBulanEfektif", None),
                "sanksi_bunga": getattr(s, "hasilSanksiBungaKUP", None),
            }
            for s in created_entities["sanksi_kup"]
        ]

    return computed, ent_out


def reason_wajib_pajak(
    reasoning_owl: Path,
    wp_id: str,
    wp_kind: str,
    props: dict,
    *,
    entities: Optional[Dict[str, Any]] = None,
    modules: Optional[Sequence[str]] = None,
    return_rdf_graph: bool = False,
) -> dict:
    """Evaluasi profil Wajib Pajak di atas OWL Modular + Hybrid HermiT + W3C SWRL."""
    t0 = time.perf_counter()
    w = World()
    modules_dir = reasoning_owl.parent / "modules"
    chosen_mods: Tuple[str, ...] = ()

    if modules_dir.exists() and (modules_dir / "kbr_core.owl").exists():
        if str(modules_dir) not in onto_path:
            onto_path.insert(0, str(modules_dir))
        chosen_mods = tuple(modules) if modules else select_modules_for_profile(wp_kind, props, entities)
        loaded_mods = [w.get_ontology(str(modules_dir / f"{m}.owl")).load() for m in chosen_mods]
        active_onto = loaded_mods[-1] if loaded_mods else w.get_ontology(str(modules_dir / "kbr_core.owl")).load()
        ns = active_onto.get_namespace(BASE_IRI)
    else:
        active_onto = w.get_ontology(str(reasoning_owl)).load()
        ns = active_onto.get_namespace(BASE_IRI)

    kind_map = {"OP": "OrangPribadi", "OrangPribadi": "OrangPribadi"}
    resolved_kind = kind_map.get(wp_kind, wp_kind)
    wp_cls = getattr(ns, resolved_kind, None)
    if wp_cls is None:
        raise ValueError(f"Kelas WP '{wp_kind}' tidak ditemukan dalam ontologi.")

    with active_onto, ns:
        wp = wp_cls(wp_id)
        for k, v in props.items():
            if k in ("isPKP", "isEksporJasaMurni", "isMemilihNPPN", "isMasaPP55Habis", "hasJumlahPTPeroranganDimiliki",
                     "hasOmzetGrupOPPTP", "isStatusPHMT", "hasOmzetPasanganIDR", "hasBiayaSuapGratifikasiIDR",
                     "hasBulanTerlambatSPTWP", "hasSelisihEkualisasiIDR", "hasObjekPotputBelumPotongIDR",
                     "ptPeroranganJasaKhusus", "isPekerjaanBebasFlag", "hasTarifPBBP2Input", "isPBBTarifTidakTerekstrak",
                     "isEksporBKP_PPN", "hasTarifPPnBMPersen", "hasKodeDHE_USD",
                     "isMembebankanSuapFlag", "isSelisihEkualisasiFlag", "isTidakMemotongPotputFlag",
                     "hasOmzetGabunganSuamiIstriIDR", "isBadanPP55DiskualifikasiWP"):
                continue
            if k == "memilikiPekerjaan":
                vals = v if isinstance(v, (list, tuple)) else [v]
                wp.memilikiPekerjaan = [ns.world[f"{BASE_IRI}{x}"] for x in vals if ns.world[f"{BASE_IRI}{x}"] is not None]
            elif k == "memilikiPenghasilanFinal":
                vals = v if isinstance(v, (list, tuple)) else [v]
                fin_objs = []
                for idx, cname in enumerate(vals, 1):
                    existing = ns.world[f"{BASE_IRI}{cname}"]
                    if isinstance(existing, Thing):
                        fin_objs.append(existing)
                    else:
                        fcls = getattr(ns, cname, None)
                        if fcls is not None:
                            fin_objs.append(fcls(f"{wp_id}_FinObj_{idx}"))
                if fin_objs:
                    wp.memilikiPenghasilanFinal = fin_objs
            elif k == "berdomisiliDi":
                vals = v if isinstance(v, (list, tuple, set)) else [v]
                w_inds = [ns.world[f"{BASE_IRI}{x}"] for x in vals if ns.world[f"{BASE_IRI}{x}"] is not None]
                if w_inds:
                    wp.berdomisiliDi = w_inds
            elif k == "memilikiStatusPTKP":
                vals = v if isinstance(v, (list, tuple, set)) else [v]
                p_inds = [ns.world[f"{BASE_IRI}{x}"] for x in vals if ns.world[f"{BASE_IRI}{x}"] is not None]
                if p_inds:
                    wp.memilikiStatusPTKP = p_inds[:1]
            elif hasattr(ns, k):
                setattr(wp, k, v)

        # Auto-link Status PTKP dari isKawin + hasJumlahTanggungan jika belum diberikan eksplisit
        if resolved_kind == "OrangPribadi" and not getattr(wp, "memilikiStatusPTKP", []):
            kawin_prefix = "K" if props.get("isKawin") else "TK"
            tangg = min(3, max(0, int(props.get("hasJumlahTanggungan", 0) or 0)))
            ptkp_ind = ns.world[f"{BASE_IRI}PTKP_{kawin_prefix}_{tangg}"]
            if ptkp_ind is not None:
                wp.memilikiStatusPTKP = [ptkp_ind]

        init_wp_risk_defaults(wp, props, entities)
        created_entities = materialize_entities(wp, props, ns, entities)

    swrl_stats: SWRLRunStats = run_hybrid_reasoner(w, active_onto)

    direct_classes = sorted(
        {
            c.name
            for c in getattr(wp, "is_a", [])
            if hasattr(c, "name") and c.name != "Thing"
        }
    )
    inferred_classes = sorted(
        {
            c.name
            for c in getattr(wp, "INDIRECT_is_a", getattr(wp, "is_a", []))
            if hasattr(c, "name") and c.name not in ("Thing", resolved_kind)
        }
    )

    computed, ent_out = _collect_computed_outputs(wp, created_entities, ns)

    indikasi_risiko = []
    for rp in getattr(wp, "memilikiIndikasiRisiko", []) or []:
        kode = getattr(rp, "hasKodeRisiko", rp.name)
        num_suffix = kode.replace("RP-", "")
        dampak_key = f"hasilDampakRP{num_suffix}IDR"
        indikasi_risiko.append({
            "kode": kode,
            "judul": getattr(rp, "hasJudul", rp.name),
            "severity": getattr(rp, "hasSeverityRisiko", "SEDANG"),
            "dampak_idr": float(computed.get(dampak_key, 0.0) or 0.0),
            "rule_ids": [getattr(a, "hasRuleId", None) for a in (getattr(rp, "didasarkanPadaAturan", []) or []) if getattr(a, "hasRuleId", None)],
        })
    indikasi_risiko.sort(key=lambda r: r["kode"])

    out = {
        "wp_id": wp_id,
        "direct_classes": direct_classes,
        "inferred_classes": inferred_classes,
        "tarif": _extract_catalog_items_with_justifikasi(getattr(wp, "dikenaiTarif", []) or []),
        "fasilitas": _extract_catalog_items_with_justifikasi(getattr(wp, "memilikiFasilitas", []) or []),
        "kewajiban": _extract_catalog_items_with_justifikasi(getattr(wp, "memilikiKewajiban", []) or []),
        "sanksi": _extract_catalog_items_with_justifikasi(getattr(wp, "berisikoSanksi", []) or []),
        "indikasi_risiko": indikasi_risiko,
        "computed": computed,
        "entities_computed": ent_out,
        "modules_loaded": list(chosen_mods),
        "swrl_stats": {
            "rules_evaluated": swrl_stats.rules_evaluated,
            "firings": swrl_stats.firings,
            "triples_added": swrl_stats.triples_added,
            "hermit_passes": swrl_stats.hermit_passes,
            "rule_trace": swrl_stats.rule_trace,
        },
        "elapsed_s": round(time.perf_counter() - t0, 3),
    }
    if return_rdf_graph:
        out["_rdf_graph"] = w.as_rdflib_graph()
    return out


def query_rule_provenance_sparql(
    rdf_path: Path,
    *,
    rule_id: Optional[str] = None,
    document_id: Optional[str] = None,
    limit: int = 20,
    graph: Optional[Graph] = None,
) -> List[dict]:
    """Kueri provenance aturan hukum (rule_id, source_locator, source_quote, MK/SEMA) via SPARQL."""
    g = graph
    if g is None:
        g = Graph()
        fmt = "turtle" if rdf_path.suffix.lower() == ".ttl" else "xml"
        g.parse(str(rdf_path), format=fmt)

    filters = []
    if rule_id:
        safe_rid = str(rule_id).replace('"', '\\"')
        filters.append(f'FILTER (?rid = "{safe_rid}"^^xsd:string || STR(?rid) = "{safe_rid}")')
    if document_id:
        safe_doc = _safe_id(str(document_id))
        filters.append(f'FILTER (CONTAINS(STR(?reg), "Reg_{safe_doc}") || CONTAINS(STR(?reg2), "Reg_{safe_doc}") || CONTAINS(STR(?loc), "{document_id}"))')
    flt = "\n  ".join(filters)

    q = f"""
    PREFIX kbr: <{BASE_IRI}>
    PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
    SELECT DISTINCT ?aturan ?rid ?reg ?reg2 ?loc ?quote ?status ?mk ?sema
    WHERE {{
      ?aturan kbr:hasRuleId ?rid .
      OPTIONAL {{ ?aturan kbr:diaturDalam ?reg . }}
      OPTIONAL {{ ?aturan kbr:diaturDalamPasal ?p . ?p kbr:bagianDariRegulasi ?reg2 . }}
      OPTIONAL {{ ?aturan kbr:hasSourceLocator ?loc . }}
      OPTIONAL {{ ?aturan kbr:hasSourceQuote ?quote . }}
      OPTIONAL {{ ?aturan kbr:hasStatusValidasi ?status . }}
      OPTIONAL {{ ?aturan kbr:terdampakPutusanMK ?mk . }}
      OPTIONAL {{ ?aturan kbr:merujukSEMA ?sema . }}
      {flt}
    }}
    LIMIT {int(limit)}
    """

    rows = []
    for r in g.query(q):
        doc = None
        reg_val = r.reg if r.reg is not None else r.reg2
        if reg_val is not None:
            doc = str(reg_val).split("#Reg_")[-1].replace("_", "-")
        elif r.loc is not None and "#" in str(r.loc):
            doc = str(r.loc).split("#")[0]
        rows.append({
            "aturan_uri": str(r.aturan),
            "rule_id": str(r.rid) if r.rid else None,
            "document_id": doc,
            "source_locator": str(r.loc) if r.loc else None,
            "source_quote": str(r.quote) if r.quote else None,
            "validation_status": str(r.status) if r.status else None,
            "mk_ref": str(r.mk).split("#")[-1] if r.mk else None,
            "sema_ref": str(r.sema).split("#")[-1] if r.sema else None,
        })
    return rows

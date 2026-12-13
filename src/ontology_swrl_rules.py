# -*- coding: utf-8 -*-
"""Aturan SWRL W3C Modular (dengan swrlb:*) untuk seluruh domain perpajakan Indonesia.

Seluruh kalkulasi tarif, lapisan progresif, kompensasi kerugian, koreksi fiskal,
penyusutan, DER 4:1, Pasal 31E, PPh Potput & Sektor Khusus, PPN PK-PM & PPnBM,
PBB-P3L, HKPD Daerah lengkap, Sanksi Bunga KUP, dan Pola Risiko RP-01..RP-10
diekspresikan secara deklaratif sebagai aksioma `swrl:Imp` di dalam ontologi OWL.
"""
from __future__ import annotations

from owlready2 import Imp


def add_swrl_rule(
    target_onto,
    ns,
    label: str,
    rule_text: str,
    *,
    comment: str = "",
) -> Imp:
    """Daftarkan satu aturan SWRL (dengan dukungan swrlb:*) ke target_onto."""
    cleaned = rule_text.replace("swrlb:", "")
    with target_onto:
        imp = Imp(namespace=target_onto)
        imp.set_as_rule(cleaned, namespaces=[ns, target_onto])
        imp.label = [label]
        if comment:
            imp.comment = [comment]
    return imp


# =====================================================================
# MODUL 1: PPh Orang Pribadi, PPh 21, TER, NPPN, Komparasi & Pesangon
# =====================================================================

def add_rules_mod_pph_op_21(target_onto, ns) -> None:
    add = lambda lbl, txt, c="": add_swrl_rule(target_onto, ns, lbl, txt, comment=c)

    # --- A. Klasifikasi & Kewajiban/Tarif/Fasilitas DL-safe ---
    add("R_OP_TER_A", "OP_TER_Kategori_A(?wp) -> dikenaiTarif(?wp, Tarif_PPh21_TER_Bulanan_Kategori_A), memilikiFasilitas(?wp, Fasilitas_PTKP_Dasar_Keluarga), memilikiKewajiban(?wp, Kewajiban_LaporSPT_OP_LaporSeluruhPenghasilan)", "PP-2023-58#BT/2")
    add("R_OP_TER_B", "OP_TER_Kategori_B(?wp) -> dikenaiTarif(?wp, Tarif_PPh21_TER_Bulanan_Kategori_B), memilikiFasilitas(?wp, Fasilitas_PTKP_Dasar_Keluarga), memilikiKewajiban(?wp, Kewajiban_LaporSPT_OP_LaporSeluruhPenghasilan)", "PP-2023-58#BT/2")
    add("R_OP_TER_C", "OP_TER_Kategori_C(?wp) -> dikenaiTarif(?wp, Tarif_PPh21_TER_Bulanan_Kategori_C), memilikiFasilitas(?wp, Fasilitas_PTKP_Dasar_Keluarga), memilikiKewajiban(?wp, Kewajiban_LaporSPT_OP_LaporSeluruhPenghasilan)", "PP-2023-58#BT/2")
    add("R_OP_TidakTetap", "OP_PenerimaPPh21_TidakTetap(?wp) -> dikenaiTarif(?wp, Tarif_PPh21_PegawaiTidakTetap_Harian), memilikiKewajiban(?wp, Kewajiban_LaporSPT_OP_LaporSeluruhPenghasilan)", "PMK-2023-168#BT/12")
    add("R_OP_LN", "OP_SubjekLuarNegeri(?wp) -> dikenaiTarif(?wp, Tarif_PPh26_OP_LuarNegeri_20Pct)", "PMK-2023-168#BT/22")
    add("R_OP_PekerjaBebas", "OP_PekerjaBebas(?wp) -> dikenaiTarif(?wp, Tarif_PPh21_BukanPegawai_DPP50Pct), memilikiKewajiban(?wp, Kewajiban_PekerjaBebas_TarifUmum_NonPP55), memilikiKewajiban(?wp, Kewajiban_LaporSPT_OP_LaporSeluruhPenghasilan)", "PMK-2023-168#BT/14")
    add("R_OP_LayakNPPN", "OP_PekerjaBebas_LayakNPPN(?wp) -> memilikiFasilitas(?wp, Fasilitas_NPPN_OP_Dibawah_4_8M)", "UU-1983-7#BT/14")
    add("R_OP_NPPN_Gugur", "OP_NPPN_Gugur_TelatLapor(?wp) -> memilikiKewajiban(?wp, Kewajiban_Pembukuan_OP_NPPN_Terlambat)", "PMK-2024-81")
    add("R_OP_WajibPembukuan", "OP_WajibPembukuan(?wp) -> memilikiKewajiban(?wp, Kewajiban_Pembukuan_OP_4_8M_KeAtas)", "UU-1983-7#BT/14")
    add("R_OP_MultiPK", "OP_MultiPemberiKerja(?wp) -> memilikiKewajiban(?wp, Kewajiban_Rekonsiliasi_MultiPemberiKerja)", "PMK-2023-168")
    add("R_OP_UMKM_500Jt", "OP_UMKM_Bebas_500Jt(?wp) -> memilikiFasilitas(?wp, Fasilitas_OP_UMKM_BebasPPh_500Jt)", "UU-1983-7#BT/7/2a")
    add("R_OP_UMKM_PP55", "OP_UMKM_Final_PP55(?wp) -> memilikiFasilitas(?wp, Fasilitas_OP_UMKM_BebasPPh_500Jt)", "UU-1983-7#BT/7/2a")
    add("R_OP_PPh17_L1", "OP_PPh17_Layer1_5Pct(?wp) -> dikenaiTarif(?wp, Tarif_PPhOP_Layer1_5Pct)", "UU-1983-7#BT/17/1/a")
    add("R_OP_PPh17_L2", "OP_PPh17_Layer2_15Pct(?wp) -> dikenaiTarif(?wp, Tarif_PPhOP_Layer2_15Pct)", "UU-1983-7#BT/17/1/a")
    add("R_OP_PPh17_L3", "OP_PPh17_Layer3_25Pct(?wp) -> dikenaiTarif(?wp, Tarif_PPhOP_Layer3_25Pct)", "UU-1983-7#BT/17/1/a")
    add("R_OP_PPh17_L4", "OP_PPh17_Layer4_30Pct(?wp) -> dikenaiTarif(?wp, Tarif_PPhOP_Layer4_30Pct)", "UU-1983-7#BT/17/1/a")
    add("R_OP_PPh17_L5", "OP_PPh17_Layer5_35Pct(?wp) -> dikenaiTarif(?wp, Tarif_PPhOP_Layer5_35Pct)", "UU-1983-7#BT/17/1/a")

    # PPh 21 DTP (PMK 105/2025 & PMK 6/2026)
    add("R_OP_PPh21_DTP_Layak", "OrangPribadi(?wp) ^ isSektorPPh21DTP(?wp, true) ^ hasPenghasilanBrutoBulanan(?wp, ?g) ^ swrlb:lessThanOrEqual(?g, 10000000.0) -> WP_Terkena_PPh21_DTP(?wp), memilikiFasilitas(?wp, Fasilitas_PPh21_DTP_PadatKarya_PMK105), memilikiFasilitas(?wp, Fasilitas_PPh21_DTP_2026_PMK6)", "PMK-2025-105 & PMK-2026-6")

    # --- B. SumberGajiPensiun: Biaya Jabatan 5% cap Rp6jt + Iuran Pensiun ---
    add("R_Gaji_BiayaJabatan_Normal", "SumberGajiPensiun(?s) ^ hasBrutoSumberTahunan(?s, ?b) ^ swrlb:multiply(?raw, ?b, 0.05) ^ swrlb:lessThanOrEqual(?raw, 6000000.0) -> hasilBiayaJabatanSumber(?s, ?raw)", "Pasal 21(3) UU PPh (5%)")
    add("R_Gaji_BiayaJabatan_Cap", "SumberGajiPensiun(?s) ^ hasBrutoSumberTahunan(?s, ?b) ^ swrlb:multiply(?raw, ?b, 0.05) ^ swrlb:greaterThan(?raw, 6000000.0) -> hasilBiayaJabatanSumber(?s, 6000000.0)", "PMK 250/2008 cap 6jt")
    add("R_Gaji_Neto_Pos", "SumberGajiPensiun(?s) ^ hasBrutoSumberTahunan(?s, ?b) ^ hasilBiayaJabatanSumber(?s, ?bj) ^ hasIuranPensiunTahunan(?s, ?ip) ^ swrlb:add(?ded, ?bj, ?ip) ^ swrlb:subtract(?neto, ?b, ?ded) ^ swrlb:greaterThan(?neto, 0.0) -> hasilNetoSumber(?s, ?neto)", "Neto pegawai")
    add("R_Gaji_Neto_Zero", "SumberGajiPensiun(?s) ^ hasBrutoSumberTahunan(?s, ?b) ^ hasilBiayaJabatanSumber(?s, ?bj) ^ hasIuranPensiunTahunan(?s, ?ip) ^ swrlb:add(?ded, ?bj, ?ip) ^ swrlb:subtract(?neto, ?b, ?ded) ^ swrlb:lessThanOrEqual(?neto, 0.0) -> hasilNetoSumber(?s, 0.0)", "Neto pegawai floor 0")

    # TER Bulanan & PPh 21 DTP pada OP
    add("R_TER_Bulanan_Normal", "OrangPribadi(?wp) ^ hasPenghasilanBrutoBulanan(?wp, ?g) ^ hasTarifTERPersen(?wp, ?r) ^ isPPh21DTPTerpenuhi(?wp, false) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?pphm, ?g, ?rf) -> hasilPPh21TERBulanan(?wp, ?pphm)", "PP-2023-58 TER bulanan")
    add("R_TER_11Bln_Normal", "OrangPribadi(?wp) ^ hasilPPh21TERBulanan(?wp, ?pphm) ^ isPPh21DTPTerpenuhi(?wp, false) ^ swrlb:multiply(?pph11, ?pphm, 11.0) -> hasilPPh21TER11Bln(?wp, ?pph11)", "Total dipotong Jan-Nov")
    add("R_TER_DTP_DitanggungPem", "OrangPribadi(?wp) ^ hasPenghasilanBrutoBulanan(?wp, ?g) ^ hasTarifTERPersen(?wp, ?r) ^ isPPh21DTPTerpenuhi(?wp, true) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?pphm, ?g, ?rf) ^ swrlb:multiply(?pph12, ?pphm, 12.0) -> hasilPPh21DTPDitanggungPemerintah(?wp, ?pph12), hasilPPh21TERBulanan(?wp, 0.0), hasilPPh21TER11Bln(?wp, 0.0)", "PMK-2025-105 / PMK-2026-6 PPh 21 DTP")

    # --- C. SumberPekerjaanBebas (NPPN), SumberUsahaPembukuan, SumberDividenModal, SumberLuarNegeri, SumberUsahaUMKM ---
    add("R_Bebas_NPPN_Neto", "SumberPekerjaanBebas(?s) ^ hasBrutoSumberTahunan(?s, ?b) ^ hasTarifNPPNPersen(?s, ?n) ^ swrlb:divide(?nf, ?n, 100.0) ^ swrlb:multiply(?neto, ?b, ?nf) -> hasilNetoSumber(?s, ?neto)", "Neto NPPN")
    add("R_UsahaPembukuan_Neto_Pos", "SumberUsahaPembukuan(?s) ^ hasBrutoSumberTahunan(?s, ?b) ^ hasBiayaFiskalSumber(?s, ?biaya) ^ swrlb:subtract(?neto, ?b, ?biaya) ^ swrlb:greaterThan(?neto, 0.0) -> hasilNetoSumber(?s, ?neto)", "Neto pembukuan OP")
    add("R_UsahaPembukuan_Neto_Zero", "SumberUsahaPembukuan(?s) ^ hasBrutoSumberTahunan(?s, ?b) ^ hasBiayaFiskalSumber(?s, ?biaya) ^ swrlb:subtract(?neto, ?b, ?biaya) ^ swrlb:lessThanOrEqual(?neto, 0.0) -> hasilNetoSumber(?s, 0.0)", "Neto pembukuan OP floor 0")
    add("R_Dividen_NonBebas_Neto", "SumberDividenModal(?s) ^ hasBrutoSumberTahunan(?s, ?b) ^ isBebasPPhDividenInvestasi(?s, false) -> hasilNetoSumber(?s, ?b)", "Dividen objek PPh")
    add("R_Dividen_Bebas_Neto", "SumberDividenModal(?s) ^ isBebasPPhDividenInvestasi(?s, true) -> hasilNetoSumber(?s, 0.0)", "Pasal 4(3)f UU HPP")
    add("R_SumberLN_Neto", "SumberLuarNegeri(?s) ^ hasNetoInputSumber(?s, ?n) -> hasilNetoSumber(?s, ?n)", "Penghasilan neto LN")
    add("R_SumberUMKM_NonFinalNeto", "SumberUsahaUMKM(?s) ^ isUMKMFinalSumber(?s, true) -> hasilNetoSumber(?s, 0.0)", "UMKM final tidak masuk PPh 17")
    add("R_SumberUMKM_TidakLayakFinal", "SumberUsahaUMKM(?s) ^ isUMKMFinalSumber(?s, false) ^ hasNetoInputSumber(?s, ?n) -> hasilNetoSumber(?s, ?n)", "UMKM tarif umum masuk neto")
    add("R_SumberPasif_ZeroNonFinal", "SumberPasifFinal(?s) -> hasilNetoSumber(?s, 0.0)", "Penghasilan final 0 di PPh 17")

    # --- D. Linked-List Rollup Semua SumberPenghasilan Non-Final OP ---
    add("R_Sumber_Akum_Pertama", "SumberPenghasilan(?s) ^ isSumberPertama(?s, true) ^ hasilNetoSumber(?s, ?n) -> akumNetoSumber(?s, ?n)", "Linked-list head")
    add("R_Sumber_Akum_Berikutnya", "SumberPenghasilan(?s1) ^ SumberPenghasilan(?s2) ^ urutanSumberBerikutnya(?s1, ?s2) ^ akumNetoSumber(?s1, ?a1) ^ hasilNetoSumber(?s2, ?n2) ^ swrlb:add(?sum, ?a1, ?n2) -> akumNetoSumber(?s2, ?sum)", "Linked-list step")
    add("R_Sumber_Akum_Terakhir", "OrangPribadi(?wp) ^ hasSumberPenghasilan(?wp, ?s) ^ isSumberTerakhir(?s, true) ^ akumNetoSumber(?s, ?tot) -> hasilTotalNetoNonFinalOP(?wp, ?tot)", "Linked-list total neto OP")

    # --- E. PPh Final UMKM OP (Bebas <= Rp500jt, 0,5% selebihnya) ---
    add("R_OP_PP55_Bebas500Jt_Calc", "OP_UMKM_Bebas_500Jt(?wp) -> hasilPPhFinalUMKM(?wp, 0.0)", "UU HPP Pasal 7(2a)")
    add("R_OP_PP55_KenaPajak_Calc", "OP_UMKM_Final_PP55(?wp) ^ hasOmzetTahunan(?wp, ?o) ^ swrlb:subtract(?pkp, ?o, 500000000.0) ^ swrlb:multiply(?tax, ?pkp, 0.005) -> hasilPPhFinalUMKM(?wp, ?tax)", "PP 55 0.5% > 500jt")
    add("R_OP_PorsiBebas500_Le", "OrangPribadi(?wp) ^ isUMKM_PP55(?wp, true) ^ hasOmzetTahunan(?wp, ?o) ^ swrlb:lessThanOrEqual(?o, 500000000.0) -> hasilPorsiBebas500JtOP(?wp, ?o)", "Porsi omzet bebas <=500jt")
    add("R_OP_PorsiBebas500_Gt", "OrangPribadi(?wp) ^ isUMKM_PP55(?wp, true) ^ hasOmzetTahunan(?wp, ?o) ^ swrlb:greaterThan(?o, 500000000.0) -> hasilPorsiBebas500JtOP(?wp, 500000000.0)", "Porsi omzet bebas maksimal 500jt")
    add("R_OP_PorsiBebas500_Zero", "OrangPribadi(?wp) ^ isUMKM_PP55(?wp, false) -> hasilPorsiBebas500JtOP(?wp, 0.0)", "Bukan PP 55 porsi bebas 0")

    # --- F. Penghitungan PKP OP (Neto - PTKP) & Bridge PKP Langsung ---
    add("R_OP_PKP_Pos", "OrangPribadi(?wp) ^ isPakaiPKPLangsung(?wp, false) ^ isPakaiRekonPKP(?wp, false) ^ hasilTotalNetoNonFinalOP(?wp, ?neto) ^ memilikiStatusPTKP(?wp, ?ptkp) ^ nilaiPTKP(?ptkp, ?nv) ^ swrlb:subtract(?pkp, ?neto, ?nv) ^ swrlb:greaterThan(?pkp, 0.0) -> hasilPKPTerhitung(?wp, ?pkp), hasPenghasilanKenaPajakTahunan(?wp, ?pkp)", "PKP OP = Neto - PTKP")
    add("R_OP_PKP_Zero", "OrangPribadi(?wp) ^ isPakaiPKPLangsung(?wp, false) ^ isPakaiRekonPKP(?wp, false) ^ hasilTotalNetoNonFinalOP(?wp, ?neto) ^ memilikiStatusPTKP(?wp, ?ptkp) ^ nilaiPTKP(?ptkp, ?nv) ^ swrlb:subtract(?pkp, ?neto, ?nv) ^ swrlb:lessThanOrEqual(?pkp, 0.0) -> hasilPKPTerhitung(?wp, 0.0), hasPenghasilanKenaPajakTahunan(?wp, 0.0)", "PKP OP floor 0")
    add("R_OP_PKP_Direct", "OrangPribadi(?wp) ^ isPakaiPKPLangsung(?wp, true) ^ hasPenghasilanKenaPajakTahunan(?wp, ?pkp) -> hasilPKPTerhitung(?wp, ?pkp)", "Bridge input PKP langsung")

    # --- G. 5-Layer Tarif Progresif Pasal 17(1)a UU PPh (UU HPP) pada WP OP ---
    add("R_PPh17_L0", "OrangPribadi(?wp) ^ hasilPKPTerhitung(?wp, ?pkp) ^ swrlb:lessThanOrEqual(?pkp, 0.0) -> hasilPPh17Terutang(?wp, 0.0)", "Pasal 17 PKP<=0")
    add("R_PPh17_L1", "OrangPribadi(?wp) ^ hasilPKPTerhitung(?wp, ?pkp) ^ swrlb:greaterThan(?pkp, 0.0) ^ swrlb:lessThanOrEqual(?pkp, 60000000.0) ^ swrlb:multiply(?t, ?pkp, 0.05) -> hasilPPh17Terutang(?wp, ?t)", "Pasal 17 L1 5%")
    add("R_PPh17_L2", "OrangPribadi(?wp) ^ hasilPKPTerhitung(?wp, ?pkp) ^ swrlb:greaterThan(?pkp, 60000000.0) ^ swrlb:lessThanOrEqual(?pkp, 250000000.0) ^ swrlb:subtract(?ex, ?pkp, 60000000.0) ^ swrlb:multiply(?t2, ?ex, 0.15) ^ swrlb:add(?t, 3000000.0, ?t2) -> hasilPPh17Terutang(?wp, ?t)", "Pasal 17 L2 15%")
    add("R_PPh17_L3", "OrangPribadi(?wp) ^ hasilPKPTerhitung(?wp, ?pkp) ^ swrlb:greaterThan(?pkp, 250000000.0) ^ swrlb:lessThanOrEqual(?pkp, 500000000.0) ^ swrlb:subtract(?ex, ?pkp, 250000000.0) ^ swrlb:multiply(?t3, ?ex, 0.25) ^ swrlb:add(?t, 31500000.0, ?t3) -> hasilPPh17Terutang(?wp, ?t)", "Pasal 17 L3 25%")
    add("R_PPh17_L4", "OrangPribadi(?wp) ^ hasilPKPTerhitung(?wp, ?pkp) ^ swrlb:greaterThan(?pkp, 500000000.0) ^ swrlb:lessThanOrEqual(?pkp, 5000000000.0) ^ swrlb:subtract(?ex, ?pkp, 500000000.0) ^ swrlb:multiply(?t4, ?ex, 0.30) ^ swrlb:add(?t, 94000000.0, ?t4) -> hasilPPh17Terutang(?wp, ?t)", "Pasal 17 L4 30%")
    add("R_PPh17_L5", "OrangPribadi(?wp) ^ hasilPKPTerhitung(?wp, ?pkp) ^ swrlb:greaterThan(?pkp, 5000000000.0) ^ swrlb:subtract(?ex, ?pkp, 5000000000.0) ^ swrlb:multiply(?t5, ?ex, 0.35) ^ swrlb:add(?t, 1444000000.0, ?t5) -> hasilPPh17Terutang(?wp, ?t)", "Pasal 17 L5 35%")

    # --- H. SkemaKomparasi (PP 55 vs NPPN vs Pembukuan) ---
    add("R_Komp_PP55_LinkEval", "WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPP55Eligible(?ev, ?el) ^ hasSkemaKomparasi(?wp, ?sk) ^ SkemaPP55(?sk) -> isSkemaTersediaKomparasi(?sk, ?el)", "Sinkronkan kelayakan PP55 ke skema komparasi")
    add("R_Komp_PP55_Neto", "SkemaPP55(?sk) ^ hasOmzetKomparasi(?sk, ?o) -> hasilNetoSkemaIDR(?sk, ?o)", "Neto skema PP 55")
    add("R_Komp_PP55_OP_0", "SkemaPP55(?sk) ^ isSkemaBadan(?sk, false) ^ isBebas500JtKomparasi(?sk, true) ^ hasOmzetKomparasi(?sk, ?o) ^ swrlb:lessThanOrEqual(?o, 500000000.0) -> hasilPPhSkemaIDR(?sk, 0.0)", "Komparasi PP55 OP <=500jt")
    add("R_Komp_PP55_OP_Tax", "SkemaPP55(?sk) ^ isSkemaBadan(?sk, false) ^ isBebas500JtKomparasi(?sk, true) ^ hasOmzetKomparasi(?sk, ?o) ^ swrlb:greaterThan(?o, 500000000.0) ^ swrlb:subtract(?pkp, ?o, 500000000.0) ^ swrlb:multiply(?t, ?pkp, 0.005) -> hasilPPhSkemaIDR(?sk, ?t)", "Komparasi PP55 OP >500jt")
    add("R_Komp_PP55_OP_NoExempt", "SkemaPP55(?sk) ^ isSkemaBadan(?sk, false) ^ isBebas500JtKomparasi(?sk, false) ^ hasOmzetKomparasi(?sk, ?o) ^ swrlb:multiply(?t, ?o, 0.005) -> hasilPPhSkemaIDR(?sk, ?t)", "Komparasi PP55 0.5% penuh")
    add("R_Komp_PP55_Badan", "SkemaPP55(?sk) ^ isSkemaBadan(?sk, true) ^ hasOmzetKomparasi(?sk, ?o) ^ swrlb:multiply(?t, ?o, 0.005) -> hasilPPhSkemaIDR(?sk, ?t)", "Komparasi PP55 Badan 0.5%")

    # Skema NPPN (Neto = omzet*nppn/100 + neto_lain, PKP = max(0, neto - ptkp))
    add("R_Komp_NPPN_Neto", "SkemaNPPN(?sk) ^ hasOmzetKomparasi(?sk, ?o) ^ hasTarifNPPNKomparasi(?sk, ?nr) ^ hasNetoLainKomparasi(?sk, ?nl) ^ swrlb:divide(?nf, ?nr, 100.0) ^ swrlb:multiply(?nu, ?o, ?nf) ^ swrlb:add(?ntot, ?nu, ?nl) -> hasilNetoSkemaIDR(?sk, ?ntot)", "Komparasi Neto NPPN")
    add("R_Komp_NPPN_PKP_Pos", "SkemaNPPN(?sk) ^ hasilNetoSkemaIDR(?sk, ?ntot) ^ hasPTKPKomparasi(?sk, ?ptkp) ^ swrlb:subtract(?pkp, ?ntot, ?ptkp) ^ swrlb:greaterThan(?pkp, 0.0) -> hasilPKPSkemaIDR(?sk, ?pkp)", "Komparasi PKP NPPN")
    add("R_Komp_NPPN_PKP_Zero", "SkemaNPPN(?sk) ^ hasilNetoSkemaIDR(?sk, ?ntot) ^ hasPTKPKomparasi(?sk, ?ptkp) ^ swrlb:subtract(?pkp, ?ntot, ?ptkp) ^ swrlb:lessThanOrEqual(?pkp, 0.0) -> hasilPKPSkemaIDR(?sk, 0.0)", "Komparasi PKP NPPN floor 0")

    # Skema Pembukuan OP (Neto = max(0, omzet - biaya) + neto_lain, PKP = max(0, neto - ptkp))
    add("R_Komp_PembOP_Neto_Pos", "SkemaPembukuan(?sk) ^ isSkemaBadan(?sk, false) ^ hasOmzetKomparasi(?sk, ?o) ^ hasBiayaUsahaKomparasi(?sk, ?bi) ^ hasNetoLainKomparasi(?sk, ?nl) ^ swrlb:greaterThanOrEqual(?o, ?bi) ^ swrlb:subtract(?nu, ?o, ?bi) ^ swrlb:add(?ntot, ?nu, ?nl) -> hasilNetoSkemaIDR(?sk, ?ntot)", "Komparasi Neto Pembukuan OP")
    add("R_Komp_PembOP_Neto_Floor", "SkemaPembukuan(?sk) ^ isSkemaBadan(?sk, false) ^ hasOmzetKomparasi(?sk, ?o) ^ hasBiayaUsahaKomparasi(?sk, ?bi) ^ hasNetoLainKomparasi(?sk, ?nl) ^ swrlb:lessThan(?o, ?bi) -> hasilNetoSkemaIDR(?sk, ?nl)", "Komparasi Neto Pembukuan OP floor usaha 0")
    add("R_Komp_PembOP_PKP_Pos", "SkemaPembukuan(?sk) ^ isSkemaBadan(?sk, false) ^ hasilNetoSkemaIDR(?sk, ?ntot) ^ hasPTKPKomparasi(?sk, ?ptkp) ^ swrlb:subtract(?pkp, ?ntot, ?ptkp) ^ swrlb:greaterThan(?pkp, 0.0) -> hasilPKPSkemaIDR(?sk, ?pkp)", "Komparasi PKP Pembukuan OP")
    add("R_Komp_PembOP_PKP_Zero", "SkemaPembukuan(?sk) ^ isSkemaBadan(?sk, false) ^ hasilNetoSkemaIDR(?sk, ?ntot) ^ hasPTKPKomparasi(?sk, ?ptkp) ^ swrlb:subtract(?pkp, ?ntot, ?ptkp) ^ swrlb:lessThanOrEqual(?pkp, 0.0) -> hasilPKPSkemaIDR(?sk, 0.0)", "Komparasi PKP Pembukuan OP floor 0")

    # 5-Layer PPh 17 pada Skema OP (NPPN & Pembukuan OP berbagi hasilPKPSkemaIDR)
    add("R_Komp_OP_PPh17_L0", "SkemaKomparasi(?sk) ^ isSkemaBadan(?sk, false) ^ hasilPKPSkemaIDR(?sk, ?pkp) ^ swrlb:lessThanOrEqual(?pkp, 0.0) -> hasilPPhSkemaIDR(?sk, 0.0)", "Skema OP L0")
    add("R_Komp_OP_PPh17_L1", "SkemaKomparasi(?sk) ^ isSkemaBadan(?sk, false) ^ hasilPKPSkemaIDR(?sk, ?pkp) ^ swrlb:greaterThan(?pkp, 0.0) ^ swrlb:lessThanOrEqual(?pkp, 60000000.0) ^ swrlb:multiply(?t, ?pkp, 0.05) -> hasilPPhSkemaIDR(?sk, ?t)", "Skema OP L1")
    add("R_Komp_OP_PPh17_L2", "SkemaKomparasi(?sk) ^ isSkemaBadan(?sk, false) ^ hasilPKPSkemaIDR(?sk, ?pkp) ^ swrlb:greaterThan(?pkp, 60000000.0) ^ swrlb:lessThanOrEqual(?pkp, 250000000.0) ^ swrlb:subtract(?ex, ?pkp, 60000000.0) ^ swrlb:multiply(?t2, ?ex, 0.15) ^ swrlb:add(?t, 3000000.0, ?t2) -> hasilPPhSkemaIDR(?sk, ?t)", "Skema OP L2")
    add("R_Komp_OP_PPh17_L3", "SkemaKomparasi(?sk) ^ isSkemaBadan(?sk, false) ^ hasilPKPSkemaIDR(?sk, ?pkp) ^ swrlb:greaterThan(?pkp, 250000000.0) ^ swrlb:lessThanOrEqual(?pkp, 500000000.0) ^ swrlb:subtract(?ex, ?pkp, 250000000.0) ^ swrlb:multiply(?t3, ?ex, 0.25) ^ swrlb:add(?t, 31500000.0, ?t3) -> hasilPPhSkemaIDR(?sk, ?t)", "Skema OP L3")
    add("R_Komp_OP_PPh17_L4", "SkemaKomparasi(?sk) ^ isSkemaBadan(?sk, false) ^ hasilPKPSkemaIDR(?sk, ?pkp) ^ swrlb:greaterThan(?pkp, 500000000.0) ^ swrlb:lessThanOrEqual(?pkp, 5000000000.0) ^ swrlb:subtract(?ex, ?pkp, 500000000.0) ^ swrlb:multiply(?t4, ?ex, 0.30) ^ swrlb:add(?t, 94000000.0, ?t4) -> hasilPPhSkemaIDR(?sk, ?t)", "Skema OP L4")
    add("R_Komp_OP_PPh17_L5", "SkemaKomparasi(?sk) ^ isSkemaBadan(?sk, false) ^ hasilPKPSkemaIDR(?sk, ?pkp) ^ swrlb:greaterThan(?pkp, 5000000000.0) ^ swrlb:subtract(?ex, ?pkp, 5000000000.0) ^ swrlb:multiply(?t5, ?ex, 0.35) ^ swrlb:add(?t, 1444000000.0, ?t5) -> hasilPPhSkemaIDR(?sk, ?t)", "Skema OP L5")

    # Skema Pembukuan Badan (Pasal 31E / 22%)
    add("R_Komp_PembBadan_Laba_Pos", "SkemaPembukuan(?sk) ^ isSkemaBadan(?sk, true) ^ hasOmzetKomparasi(?sk, ?o) ^ hasBiayaUsahaKomparasi(?sk, ?bi) ^ swrlb:subtract(?laba, ?o, ?bi) ^ swrlb:greaterThan(?laba, 0.0) -> hasilNetoSkemaIDR(?sk, ?laba), hasilPKPSkemaIDR(?sk, ?laba)", "Laba badan komparasi")
    add("R_Komp_PembBadan_Laba_Zero", "SkemaPembukuan(?sk) ^ isSkemaBadan(?sk, true) ^ hasOmzetKomparasi(?sk, ?o) ^ hasBiayaUsahaKomparasi(?sk, ?bi) ^ swrlb:subtract(?laba, ?o, ?bi) ^ swrlb:lessThanOrEqual(?laba, 0.0) -> hasilNetoSkemaIDR(?sk, 0.0), hasilPKPSkemaIDR(?sk, 0.0)", "Laba badan komparasi floor 0")
    add("R_Komp_PembBadan_31E_Full", "SkemaPembukuan(?sk) ^ isSkemaBadan(?sk, true) ^ hasOmzetKomparasi(?sk, ?o) ^ hasilPKPSkemaIDR(?sk, ?pkp) ^ swrlb:lessThanOrEqual(?o, 4800000000.0) ^ swrlb:multiply(?t, ?pkp, 0.11) -> hasilPPhSkemaIDR(?sk, ?t)", "Badan komparasi 31E penuh 11%")
    add("R_Komp_PembBadan_31E_Prop", "SkemaPembukuan(?sk) ^ isSkemaBadan(?sk, true) ^ hasOmzetKomparasi(?sk, ?o) ^ hasilPKPSkemaIDR(?sk, ?pkp) ^ swrlb:greaterThan(?o, 4800000000.0) ^ swrlb:lessThanOrEqual(?o, 50000000000.0) ^ swrlb:divide(?ratio, 4800000000.0, ?o) ^ swrlb:multiply(?pFas, ?pkp, ?ratio) ^ swrlb:subtract(?pUmum, ?pkp, ?pFas) ^ swrlb:multiply(?tFas, ?pFas, 0.11) ^ swrlb:multiply(?tUmum, ?pUmum, 0.22) ^ swrlb:add(?t, ?tFas, ?tUmum) -> hasilPPhSkemaIDR(?sk, ?t)", "Badan komparasi 31E proporsional")
    add("R_Komp_PembBadan_Umum22", "SkemaPembukuan(?sk) ^ isSkemaBadan(?sk, true) ^ hasOmzetKomparasi(?sk, ?o) ^ hasilPKPSkemaIDR(?sk, ?pkp) ^ swrlb:greaterThan(?o, 50000000000.0) ^ swrlb:multiply(?t, ?pkp, 0.22) -> hasilPPhSkemaIDR(?sk, ?t)", "Badan komparasi 22%")

    # Pemilihan skema optimal (tie-break: PP 55 -> NPPN -> Pembukuan) sepenuhnya di SWRL
    add("R_Komp_Pick_PembOnly", 'WajibPajak(?wp) ^ hasSkemaKomparasi(?wp, ?pp) ^ SkemaPP55(?pp) ^ isSkemaTersediaKomparasi(?pp, false) ^ hasSkemaKomparasi(?wp, ?np) ^ SkemaNPPN(?np) ^ isSkemaTersediaKomparasi(?np, false) ^ hasSkemaKomparasi(?wp, ?pb) ^ SkemaPembukuan(?pb) ^ hasilPPhSkemaIDR(?pb, ?tpb) ^ hasilNetoSkemaIDR(?pb, ?npb) -> hasilSkemaTerpilihKomparasi(?wp, "skema_pembukuan"), hasilPPhTerpilihKomparasi(?wp, ?tpb), hasilNetoTerpilihKomparasi(?wp, ?npb), hasilPenghematanPPhKomparasi(?wp, 0.0), hasilNetoSekunderTerpilihOP(?wp, ?npb), hasilPPhFinalTerpisahOP(?wp, 0.0)', "Pilih Pembukuan saat PP55 & NPPN tidak tersedia")
    add("R_Komp_Pick_PP55_Vs_Pemb_Win", 'WajibPajak(?wp) ^ hasSkemaKomparasi(?wp, ?pp) ^ SkemaPP55(?pp) ^ isSkemaTersediaKomparasi(?pp, true) ^ hasilPPhSkemaIDR(?pp, ?tpp) ^ hasilNetoSkemaIDR(?pp, ?npp) ^ hasSkemaKomparasi(?wp, ?np) ^ SkemaNPPN(?np) ^ isSkemaTersediaKomparasi(?np, false) ^ hasSkemaKomparasi(?wp, ?pb) ^ SkemaPembukuan(?pb) ^ hasilPPhSkemaIDR(?pb, ?tpb) ^ swrlb:lessThanOrEqual(?tpp, ?tpb) ^ swrlb:subtract(?sav, ?tpb, ?tpp) -> hasilSkemaTerpilihKomparasi(?wp, "skema_pp55_final"), hasilPPhTerpilihKomparasi(?wp, ?tpp), hasilNetoTerpilihKomparasi(?wp, ?npp), hasilPenghematanPPhKomparasi(?wp, ?sav), hasilNetoSekunderTerpilihOP(?wp, 0.0), hasilPPhFinalTerpisahOP(?wp, ?tpp)', "Pilih PP 55 vs Pembukuan")
    add("R_Komp_Pick_PP55_Vs_Pemb_Lose", 'WajibPajak(?wp) ^ hasSkemaKomparasi(?wp, ?pp) ^ SkemaPP55(?pp) ^ isSkemaTersediaKomparasi(?pp, true) ^ hasilPPhSkemaIDR(?pp, ?tpp) ^ hasSkemaKomparasi(?wp, ?np) ^ SkemaNPPN(?np) ^ isSkemaTersediaKomparasi(?np, false) ^ hasSkemaKomparasi(?wp, ?pb) ^ SkemaPembukuan(?pb) ^ hasilPPhSkemaIDR(?pb, ?tpb) ^ hasilNetoSkemaIDR(?pb, ?npb) ^ swrlb:greaterThan(?tpp, ?tpb) -> hasilSkemaTerpilihKomparasi(?wp, "skema_pembukuan"), hasilPPhTerpilihKomparasi(?wp, ?tpb), hasilNetoTerpilihKomparasi(?wp, ?npb), hasilPenghematanPPhKomparasi(?wp, 0.0), hasilNetoSekunderTerpilihOP(?wp, ?npb), hasilPPhFinalTerpisahOP(?wp, 0.0)', "Pilih Pembukuan lebih hemat dr PP55")
    add("R_Komp_Pick_NPPN_Vs_Pemb_Win", 'WajibPajak(?wp) ^ hasSkemaKomparasi(?wp, ?pp) ^ SkemaPP55(?pp) ^ isSkemaTersediaKomparasi(?pp, false) ^ hasSkemaKomparasi(?wp, ?np) ^ SkemaNPPN(?np) ^ isSkemaTersediaKomparasi(?np, true) ^ hasilPPhSkemaIDR(?np, ?tnp) ^ hasilNetoSkemaIDR(?np, ?nnp) ^ hasSkemaKomparasi(?wp, ?pb) ^ SkemaPembukuan(?pb) ^ hasilPPhSkemaIDR(?pb, ?tpb) ^ swrlb:lessThanOrEqual(?tnp, ?tpb) ^ swrlb:subtract(?sav, ?tpb, ?tnp) -> hasilSkemaTerpilihKomparasi(?wp, "skema_norma_nppn"), hasilPPhTerpilihKomparasi(?wp, ?tnp), hasilNetoTerpilihKomparasi(?wp, ?nnp), hasilPenghematanPPhKomparasi(?wp, ?sav), hasilNetoSekunderTerpilihOP(?wp, ?nnp), hasilPPhFinalTerpisahOP(?wp, 0.0)', "Pilih NPPN vs Pembukuan")
    add("R_Komp_Pick_NPPN_Vs_Pemb_Lose", 'WajibPajak(?wp) ^ hasSkemaKomparasi(?wp, ?pp) ^ SkemaPP55(?pp) ^ isSkemaTersediaKomparasi(?pp, false) ^ hasSkemaKomparasi(?wp, ?np) ^ SkemaNPPN(?np) ^ isSkemaTersediaKomparasi(?np, true) ^ hasilPPhSkemaIDR(?np, ?tnp) ^ hasSkemaKomparasi(?wp, ?pb) ^ SkemaPembukuan(?pb) ^ hasilPPhSkemaIDR(?pb, ?tpb) ^ hasilNetoSkemaIDR(?pb, ?npb) ^ swrlb:greaterThan(?tnp, ?tpb) -> hasilSkemaTerpilihKomparasi(?wp, "skema_pembukuan"), hasilPPhTerpilihKomparasi(?wp, ?tpb), hasilNetoTerpilihKomparasi(?wp, ?npb), hasilPenghematanPPhKomparasi(?wp, 0.0), hasilNetoSekunderTerpilihOP(?wp, ?npb), hasilPPhFinalTerpisahOP(?wp, 0.0)', "Pilih Pembukuan lebih hemat dr NPPN")
    add("R_Komp_Pick_All3_PP55", 'WajibPajak(?wp) ^ hasSkemaKomparasi(?wp, ?pp) ^ SkemaPP55(?pp) ^ isSkemaTersediaKomparasi(?pp, true) ^ hasilPPhSkemaIDR(?pp, ?tpp) ^ hasilNetoSkemaIDR(?pp, ?npp) ^ hasSkemaKomparasi(?wp, ?np) ^ SkemaNPPN(?np) ^ isSkemaTersediaKomparasi(?np, true) ^ hasilPPhSkemaIDR(?np, ?tnp) ^ hasSkemaKomparasi(?wp, ?pb) ^ SkemaPembukuan(?pb) ^ hasilPPhSkemaIDR(?pb, ?tpb) ^ swrlb:lessThanOrEqual(?tpp, ?tnp) ^ swrlb:lessThanOrEqual(?tpp, ?tpb) ^ swrlb:subtract(?sav, ?tpb, ?tpp) -> hasilSkemaTerpilihKomparasi(?wp, "skema_pp55_final"), hasilPPhTerpilihKomparasi(?wp, ?tpp), hasilNetoTerpilihKomparasi(?wp, ?npp), hasilPenghematanPPhKomparasi(?wp, ?sav), hasilNetoSekunderTerpilihOP(?wp, 0.0), hasilPPhFinalTerpisahOP(?wp, ?tpp)', "Pilih PP 55 dari 3 skema")
    add("R_Komp_Pick_All3_NPPN", 'WajibPajak(?wp) ^ hasSkemaKomparasi(?wp, ?pp) ^ SkemaPP55(?pp) ^ isSkemaTersediaKomparasi(?pp, true) ^ hasilPPhSkemaIDR(?pp, ?tpp) ^ hasSkemaKomparasi(?wp, ?np) ^ SkemaNPPN(?np) ^ isSkemaTersediaKomparasi(?np, true) ^ hasilPPhSkemaIDR(?np, ?tnp) ^ hasilNetoSkemaIDR(?np, ?nnp) ^ hasSkemaKomparasi(?wp, ?pb) ^ SkemaPembukuan(?pb) ^ hasilPPhSkemaIDR(?pb, ?tpb) ^ swrlb:greaterThan(?tpp, ?tnp) ^ swrlb:lessThanOrEqual(?tnp, ?tpb) ^ swrlb:subtract(?sav, ?tpb, ?tnp) -> hasilSkemaTerpilihKomparasi(?wp, "skema_norma_nppn"), hasilPPhTerpilihKomparasi(?wp, ?tnp), hasilNetoTerpilihKomparasi(?wp, ?nnp), hasilPenghematanPPhKomparasi(?wp, ?sav), hasilNetoSekunderTerpilihOP(?wp, ?nnp), hasilPPhFinalTerpisahOP(?wp, 0.0)', "Pilih NPPN dari 3 skema")
    add("R_Komp_Pick_All3_Pemb", 'WajibPajak(?wp) ^ hasSkemaKomparasi(?wp, ?pp) ^ SkemaPP55(?pp) ^ isSkemaTersediaKomparasi(?pp, true) ^ hasilPPhSkemaIDR(?pp, ?tpp) ^ hasSkemaKomparasi(?wp, ?np) ^ SkemaNPPN(?np) ^ isSkemaTersediaKomparasi(?np, true) ^ hasilPPhSkemaIDR(?np, ?tnp) ^ hasSkemaKomparasi(?wp, ?pb) ^ SkemaPembukuan(?pb) ^ hasilPPhSkemaIDR(?pb, ?tpb) ^ hasilNetoSkemaIDR(?pb, ?npb) ^ swrlb:greaterThan(?tpp, ?tpb) ^ swrlb:greaterThan(?tnp, ?tpb) -> hasilSkemaTerpilihKomparasi(?wp, "skema_pembukuan"), hasilPPhTerpilihKomparasi(?wp, ?tpb), hasilNetoTerpilihKomparasi(?wp, ?npb), hasilPenghematanPPhKomparasi(?wp, 0.0), hasilNetoSekunderTerpilihOP(?wp, ?npb), hasilPPhFinalTerpisahOP(?wp, 0.0)', "Pilih Pembukuan dari 3 skema")
    add("R_Komp_DPP_Savings_Pos", "WajibPajak(?wp) ^ hasSkemaKomparasi(?wp, ?pb) ^ SkemaPembukuan(?pb) ^ hasilNetoSkemaIDR(?pb, ?npb) ^ hasilNetoTerpilihKomparasi(?wp, ?nb) ^ swrlb:subtract(?d, ?npb, ?nb) ^ swrlb:greaterThan(?d, 0.0) -> hasilPenghematanDPPKomparasi(?wp, ?d)", "Selisih penghematan DPP positif")
    add("R_Komp_DPP_Savings_Zero", "WajibPajak(?wp) ^ hasSkemaKomparasi(?wp, ?pb) ^ SkemaPembukuan(?pb) ^ hasilNetoSkemaIDR(?pb, ?npb) ^ hasilNetoTerpilihKomparasi(?wp, ?nb) ^ swrlb:subtract(?d, ?npb, ?nb) ^ swrlb:lessThanOrEqual(?d, 0.0) -> hasilPenghematanDPPKomparasi(?wp, 0.0)", "Selisih penghematan DPP floor 0")

    # --- I. EvaluasiRekonsiliasi SPT Tahunan OP (PPh 29 / PPh 28A + Penuh Biaya Jabatan, PKP, PPh 17) ---
    add("R_Rekon_NetoUtama_Input", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ isPakaiNetoUtamaInput(?rek, true) ^ hasNetoUtamaRekon(?rek, ?n) -> hasilBiayaJabatanRekon(?rek, 0.0), hasilNetoUtamaRekon(?rek, ?n)", "Gunakan input neto utama")
    add("R_Rekon_BJ_Norm", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ isPakaiNetoUtamaInput(?rek, false) ^ isUtamaPegawaiRekon(?rek, true) ^ isTanpaBiayaJabatanRekon(?rek, false) ^ hasBrutoUtamaRekon(?rek, ?b) ^ swrlb:multiply(?bj, ?b, 0.05) ^ swrlb:lessThanOrEqual(?bj, 6000000.0) -> hasilBiayaJabatanRekon(?rek, ?bj)", "Biaya Jabatan rekon <=6jt")
    add("R_Rekon_BJ_Cap", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ isPakaiNetoUtamaInput(?rek, false) ^ isUtamaPegawaiRekon(?rek, true) ^ isTanpaBiayaJabatanRekon(?rek, false) ^ hasBrutoUtamaRekon(?rek, ?b) ^ swrlb:multiply(?bj, ?b, 0.05) ^ swrlb:greaterThan(?bj, 6000000.0) -> hasilBiayaJabatanRekon(?rek, 6000000.0)", "Biaya Jabatan rekon cap 6jt")
    add("R_Rekon_BJ_Tanpa", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ isPakaiNetoUtamaInput(?rek, false) ^ isUtamaPegawaiRekon(?rek, true) ^ isTanpaBiayaJabatanRekon(?rek, true) -> hasilBiayaJabatanRekon(?rek, 0.0)", "Mode PRD tanpa biaya jabatan")
    add("R_Rekon_BJ_Usaha", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ isPakaiNetoUtamaInput(?rek, false) ^ isUtamaPegawaiRekon(?rek, false) -> hasilBiayaJabatanRekon(?rek, 0.0)", "Usaha tanpa biaya jabatan")
    add("R_Rekon_NetoUtama_CalcPos", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ isPakaiNetoUtamaInput(?rek, false) ^ hasBrutoUtamaRekon(?rek, ?b) ^ hasBiayaUtamaRekon(?rek, ?bi) ^ hasilBiayaJabatanRekon(?rek, ?bj) ^ swrlb:add(?totbi, ?bi, ?bj) ^ swrlb:subtract(?nu, ?b, ?totbi) ^ swrlb:greaterThan(?nu, 0.0) -> hasilNetoUtamaRekon(?rek, ?nu)", "Neto utama rekon >0")
    add("R_Rekon_NetoUtama_CalcZero", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ isPakaiNetoUtamaInput(?rek, false) ^ hasBrutoUtamaRekon(?rek, ?b) ^ hasBiayaUtamaRekon(?rek, ?bi) ^ hasilBiayaJabatanRekon(?rek, ?bj) ^ swrlb:add(?totbi, ?bi, ?bj) ^ swrlb:subtract(?nu, ?b, ?totbi) ^ swrlb:lessThanOrEqual(?nu, 0.0) -> hasilNetoUtamaRekon(?rek, 0.0)", "Neto utama rekon floor 0")
    add("R_Rekon_LinkNetoSek", "WajibPajak(?wp) ^ hasEvaluasiRekonsiliasi(?wp, ?rek) ^ isAmbilNetoSekunderDariWP(?rek, true) ^ hasilNetoSekunderTerpilihOP(?wp, ?ns) -> hasNetoSekunderRekon(?rek, ?ns)", "Ambil neto sekunder dari skema terpilih SWRL")
    add("R_Rekon_TotalNeto", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ hasilNetoUtamaRekon(?rek, ?nu) ^ hasNetoSekunderRekon(?rek, ?ns) ^ swrlb:add(?tot, ?nu, ?ns) -> hasilTotalNetoRekon(?rek, ?tot)", "Total neto gabungan rekon")
    add("R_Rekon_PKP_Pos", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ hasilTotalNetoRekon(?rek, ?tot) ^ hasPTKPRekon(?rek, ?ptkp) ^ swrlb:subtract(?pkp, ?tot, ?ptkp) ^ swrlb:greaterThan(?pkp, 0.0) -> hasilPKPRekon(?rek, ?pkp)", "PKP rekon >0")
    add("R_Rekon_PKP_Zero", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ hasilTotalNetoRekon(?rek, ?tot) ^ hasPTKPRekon(?rek, ?ptkp) ^ swrlb:subtract(?pkp, ?tot, ?ptkp) ^ swrlb:lessThanOrEqual(?pkp, 0.0) -> hasilPKPRekon(?rek, 0.0)", "PKP rekon floor 0")
    add("R_Rekon_PPh17_L0", "EvaluasiRekonsiliasi(?rek) ^ hasilPKPRekon(?rek, ?pkp) ^ swrlb:lessThanOrEqual(?pkp, 0.0) -> hasilPPh17Rekon(?rek, 0.0), hasilMaxLapisanPPh17Rekon(?rek, 0), hasilTopLapisanDasarRekon(?rek, 0.0), hasilTopLapisanPPhRekon(?rek, 0.0)", "Rekon PPh 17 L0")
    add("R_Rekon_PPh17_L1", "EvaluasiRekonsiliasi(?rek) ^ hasilPKPRekon(?rek, ?pkp) ^ swrlb:greaterThan(?pkp, 0.0) ^ swrlb:lessThanOrEqual(?pkp, 60000000.0) ^ swrlb:multiply(?t, ?pkp, 0.05) -> hasilPPh17Rekon(?rek, ?t), hasilMaxLapisanPPh17Rekon(?rek, 1), hasilTopLapisanDasarRekon(?rek, ?pkp), hasilTopLapisanPPhRekon(?rek, ?t)", "Rekon PPh 17 L1 5%")
    add("R_Rekon_PPh17_L2", "EvaluasiRekonsiliasi(?rek) ^ hasilPKPRekon(?rek, ?pkp) ^ swrlb:greaterThan(?pkp, 60000000.0) ^ swrlb:lessThanOrEqual(?pkp, 250000000.0) ^ swrlb:subtract(?ex, ?pkp, 60000000.0) ^ swrlb:multiply(?t2, ?ex, 0.15) ^ swrlb:add(?t, 3000000.0, ?t2) -> hasilPPh17Rekon(?rek, ?t), hasilMaxLapisanPPh17Rekon(?rek, 2), hasilTopLapisanDasarRekon(?rek, ?ex), hasilTopLapisanPPhRekon(?rek, ?t2)", "Rekon PPh 17 L2 15%")
    add("R_Rekon_PPh17_L3", "EvaluasiRekonsiliasi(?rek) ^ hasilPKPRekon(?rek, ?pkp) ^ swrlb:greaterThan(?pkp, 250000000.0) ^ swrlb:lessThanOrEqual(?pkp, 500000000.0) ^ swrlb:subtract(?ex, ?pkp, 250000000.0) ^ swrlb:multiply(?t3, ?ex, 0.25) ^ swrlb:add(?t, 31500000.0, ?t3) -> hasilPPh17Rekon(?rek, ?t), hasilMaxLapisanPPh17Rekon(?rek, 3), hasilTopLapisanDasarRekon(?rek, ?ex), hasilTopLapisanPPhRekon(?rek, ?t3)", "Rekon PPh 17 L3 25%")
    add("R_Rekon_PPh17_L4", "EvaluasiRekonsiliasi(?rek) ^ hasilPKPRekon(?rek, ?pkp) ^ swrlb:greaterThan(?pkp, 500000000.0) ^ swrlb:lessThanOrEqual(?pkp, 5000000000.0) ^ swrlb:subtract(?ex, ?pkp, 500000000.0) ^ swrlb:multiply(?t4, ?ex, 0.30) ^ swrlb:add(?t, 94000000.0, ?t4) -> hasilPPh17Rekon(?rek, ?t), hasilMaxLapisanPPh17Rekon(?rek, 4), hasilTopLapisanDasarRekon(?rek, ?ex), hasilTopLapisanPPhRekon(?rek, ?t4)", "Rekon PPh 17 L4 30%")
    add("R_Rekon_PPh17_L5", "EvaluasiRekonsiliasi(?rek) ^ hasilPKPRekon(?rek, ?pkp) ^ swrlb:greaterThan(?pkp, 5000000000.0) ^ swrlb:subtract(?ex, ?pkp, 5000000000.0) ^ swrlb:multiply(?t5, ?ex, 0.35) ^ swrlb:add(?t, 1444000000.0, ?t5) -> hasilPPh17Rekon(?rek, ?t), hasilMaxLapisanPPh17Rekon(?rek, 5), hasilTopLapisanDasarRekon(?rek, ?ex), hasilTopLapisanPPhRekon(?rek, ?t5)", "Rekon PPh 17 L5 35%")
    add("R_Rekon_CopyPPh17", "EvaluasiRekonsiliasi(?rek) ^ isRekonDariInputNeto(?rek, true) ^ isPakaiPPhTerutangInput(?rek, false) ^ hasilPPh17Rekon(?rek, ?pph) -> hasPPhTerutangRekon(?rek, ?pph)", "Salin hasil PPh17 rekon ke PPh terutang")
    add("R_Rekon_PushWP_Benar", 'WajibPajak(?wp) ^ isPakaiRekonPKP(?wp, true) ^ isPakaiPKPLangsung(?wp, false) ^ hasEvaluasiRekonsiliasi(?wp, ?rek) ^ hasModeRekonsiliasi(?rek, "benar") ^ hasilPKPRekon(?rek, ?pkp) ^ hasilPPh17Rekon(?rek, ?pph) -> hasilPKPTerhitung(?wp, ?pkp), hasPenghasilanKenaPajakTahunan(?wp, ?pkp), hasilPPh17Terutang(?wp, ?pph)', "Sinkronkan PKP & PPh17 mode benar ke individu WP untuk klasifikasi lapisan")
    add("R_Rekon_LinkTerutangWP", "WajibPajak(?wp) ^ hasEvaluasiRekonsiliasi(?wp, ?rek) ^ isRekonDariInputNeto(?rek, false) ^ isPakaiPPhTerutangInput(?rek, false) ^ hasilPPh17Terutang(?wp, ?pph) -> hasPPhTerutangRekon(?rek, ?pph)", "Ambil PPh 17 dari WP")
    add("R_Rekon_TotalKredit", "EvaluasiRekonsiliasi(?rek) ^ hasKreditPPh21Rekon(?rek, ?k21) ^ hasKreditPPh25Rekon(?rek, ?k25) ^ hasKreditPPhLainRekon(?rek, ?kl) ^ swrlb:add(?k12, ?k21, ?k25) ^ swrlb:add(?ktot, ?k12, ?kl) -> hasilTotalKreditRekon(?rek, ?ktot)", "Total kredit PPh SPT")
    add("R_Rekon_KurangBayar", "EvaluasiRekonsiliasi(?rek) ^ hasPPhTerutangRekon(?rek, ?terutang) ^ hasilTotalKreditRekon(?rek, ?kredit) ^ swrlb:greaterThan(?terutang, ?kredit) ^ swrlb:subtract(?diff, ?terutang, ?kredit) -> hasilStatusRekonsiliasiKode(?rek, \"PPh29_KURANG_BAYAR\"), hasilSelisihRekonsiliasiIDR(?rek, ?diff), hasilPPh29KurangBayarRekon(?rek, ?diff), hasilPPh28ALebihBayarRekon(?rek, 0.0)", "Pasal 29 Kurang Bayar")
    add("R_Rekon_LebihBayar", "EvaluasiRekonsiliasi(?rek) ^ hasPPhTerutangRekon(?rek, ?terutang) ^ hasilTotalKreditRekon(?rek, ?kredit) ^ swrlb:lessThan(?terutang, ?kredit) ^ swrlb:subtract(?diff, ?kredit, ?terutang) -> hasilStatusRekonsiliasiKode(?rek, \"PPh28A_LEBIH_BAYAR\"), hasilSelisihRekonsiliasiIDR(?rek, ?diff), hasilPPh29KurangBayarRekon(?rek, 0.0), hasilPPh28ALebihBayarRekon(?rek, ?diff)", "Pasal 28A Lebih Bayar")
    add("R_Rekon_Nihil", "EvaluasiRekonsiliasi(?rek) ^ hasPPhTerutangRekon(?rek, ?terutang) ^ hasilTotalKreditRekon(?rek, ?kredit) ^ swrlb:equal(?terutang, ?kredit) -> hasilStatusRekonsiliasiKode(?rek, \"NIHIL\"), hasilSelisihRekonsiliasiIDR(?rek, 0.0), hasilPPh29KurangBayarRekon(?rek, 0.0), hasilPPh28ALebihBayarRekon(?rek, 0.0)", "SPT Nihil")

    # --- J. Uang Pesangon & Manfaat Pensiun Sekaligus (PP 68/2009) ---
    add("R_Pesangon_L1", "TransaksiPPh21_Pesangon(?t) ^ hasBrutoPotput(?t, ?b) ^ swrlb:lessThanOrEqual(?b, 50000000.0) -> hasilPPhPotput(?t, 0.0)", "PP-2009-68#BT/4 0% <=50jt")
    add("R_Pesangon_L2", "TransaksiPPh21_Pesangon(?t) ^ hasBrutoPotput(?t, ?b) ^ swrlb:greaterThan(?b, 50000000.0) ^ swrlb:lessThanOrEqual(?b, 100000000.0) ^ swrlb:subtract(?ex, ?b, 50000000.0) ^ swrlb:multiply(?pph, ?ex, 0.05) -> hasilPPhPotput(?t, ?pph)", "PP-2009-68#BT/4 5% 50-100jt")
    add("R_Pesangon_L3", "TransaksiPPh21_Pesangon(?t) ^ hasBrutoPotput(?t, ?b) ^ swrlb:greaterThan(?b, 100000000.0) ^ swrlb:lessThanOrEqual(?b, 500000000.0) ^ swrlb:subtract(?ex, ?b, 100000000.0) ^ swrlb:multiply(?taxex, ?ex, 0.15) ^ swrlb:add(?pph, 2500000.0, ?taxex) -> hasilPPhPotput(?t, ?pph)", "PP-2009-68#BT/4 15% 100-500jt")
    add("R_Pesangon_L4", "TransaksiPPh21_Pesangon(?t) ^ hasBrutoPotput(?t, ?b) ^ swrlb:greaterThan(?b, 500000000.0) ^ swrlb:subtract(?ex, ?b, 500000000.0) ^ swrlb:multiply(?taxex, ?ex, 0.25) ^ swrlb:add(?pph, 62500000.0, ?taxex) -> hasilPPhPotput(?t, ?pph)", "PP-2009-68#BT/4 25% >500jt")

    add("R_PensiunSekaligus_L1", "TransaksiPPh21_Pensiun(?t) ^ hasBrutoPotput(?t, ?b) ^ swrlb:lessThanOrEqual(?b, 50000000.0) -> hasilPPhPotput(?t, 0.0)", "PP-2009-68#BT/5 0% <=50jt")
    add("R_PensiunSekaligus_L2", "TransaksiPPh21_Pensiun(?t) ^ hasBrutoPotput(?t, ?b) ^ swrlb:greaterThan(?b, 50000000.0) ^ swrlb:subtract(?ex, ?b, 50000000.0) ^ swrlb:multiply(?pph, ?ex, 0.05) -> hasilPPhPotput(?t, ?pph)", "PP-2009-68#BT/5 5% >50jt")


# =====================================================================
# MODUL 2: PPh Badan, 31E, Koreksi Fiskal, Penyusutan, Kredit Pajak, TP, Pillar Two & PP 55
# =====================================================================

def add_rules_mod_pph_badan_fiskal(target_onto, ns) -> None:
    add = lambda lbl, txt, c="": add_swrl_rule(target_onto, ns, lbl, txt, comment=c)

    # --- A. DL-safe Tarif & Fasilitas Badan ---
    add("R_Badan_Tbk_19", "BadanTerbukaTbk(?wp) -> dikenaiTarif(?wp, Tarif_PPhBadan_Tbk_19Pct)", "UU-1983-7#BT/17/2b")
    add("R_Badan_NonTbk_22", "BadanNonTbk(?wp) ^ WajibPajakNonUMKM(?wp) -> dikenaiTarif(?wp, Tarif_PPhBadan_22Pct)", "UU-1983-7#BT/17/1/b")
    add("R_Badan_31E_Fas", "BadanLayakPasal31E(?wp) -> memilikiFasilitas(?wp, Fasilitas_Pasal31E_Diskon50Pct_11Pct)", "UU-1983-7#BT/31E")
    add("R_Badan_TaxAllow", "BadanLayakTaxAllowance(?wp) -> memilikiFasilitas(?wp, Fasilitas_TaxAllowance_PP78_30Pct)", "PP-2019-78#BT/3/1/a")
    add("R_Badan_PadatKarya", "BadanLayakPadatKarya(?wp) -> memilikiFasilitas(?wp, Fasilitas_PadatKarya_PMK81_60Pct)", "PMK-2024-81#BT/423")
    add("R_Badan_BUT_20", "BadanUsahaTetap(?wp) -> dikenaiTarif(?wp, Tarif_PPh26_4_BUT_BranchProfit_20Pct)", "UU-1983-7#BT/26/4")
    add("R_WP_UMKM_Fas", "WajibPajakUMKM(?wp) -> memilikiFasilitas(?wp, Fasilitas_PP55_Final_0_5Pct)", "PP-2022-55#BT/56")
    add("R_PKP_UMKM_Transisi", "PengusahaKenaPajak(?wp) ^ isUMKM_PP55(?wp, true) -> memilikiKewajiban(?wp, Kewajiban_Peralihan_UMKM_Ke_KetentuanUmum)", "PMK-2023-164#BT/5")

    add("R_TH_50_5", "LayakTaxHoliday_50Pct_5Thn(?wp) -> memilikiFasilitas(?wp, Fasilitas_TaxHoliday_50Pct_5Thn), memilikiFasilitas(?wp, Fasilitas_TaxHoliday_Transisi_25Pct_2Thn)", "PMK-2020-130#BT/2")
    add("R_TH_100_5", "LayakTaxHoliday_100Pct_5Thn(?wp) -> memilikiFasilitas(?wp, Fasilitas_TaxHoliday_100Pct_5Thn), memilikiFasilitas(?wp, Fasilitas_TaxHoliday_Transisi_50Pct_2Thn)", "PMK-2020-130#BT/2")
    add("R_TH_100_7", "LayakTaxHoliday_100Pct_7Thn(?wp) -> memilikiFasilitas(?wp, Fasilitas_TaxHoliday_100Pct_7Thn), memilikiFasilitas(?wp, Fasilitas_TaxHoliday_Transisi_50Pct_2Thn)", "PMK-2020-130#BT/2")
    add("R_TH_100_10", "LayakTaxHoliday_100Pct_10Thn(?wp) -> memilikiFasilitas(?wp, Fasilitas_TaxHoliday_100Pct_10Thn), memilikiFasilitas(?wp, Fasilitas_TaxHoliday_Transisi_50Pct_2Thn)", "PMK-2020-130#BT/2")
    add("R_TH_100_15", "LayakTaxHoliday_100Pct_15Thn(?wp) -> memilikiFasilitas(?wp, Fasilitas_TaxHoliday_100Pct_15Thn), memilikiFasilitas(?wp, Fasilitas_TaxHoliday_Transisi_50Pct_2Thn)", "PMK-2020-130#BT/2")
    add("R_TH_100_20", "LayakTaxHoliday_100Pct_20Thn(?wp) -> memilikiFasilitas(?wp, Fasilitas_TaxHoliday_100Pct_20Thn), memilikiFasilitas(?wp, Fasilitas_TaxHoliday_Transisi_50Pct_2Thn)", "PMK-2020-130#BT/2")

    # --- B. Pos Koreksi Fiskal (Pasal 6/9 UU PPh & PP 20/2026 & PMK Terkait) ---
    add("R_Kor_Suap_PP20", "PosSuapGratifikasi(?p) ^ hasNilaiKomersialPos(?p, ?v) -> hasilKoreksiFiskalPos(?p, ?v)", "PP-2026-20 Pasal 20A koreksi positif 100%")
    add("R_Kor_Pasal9_Pos", "KoreksiPositifPasal9(?p) ^ hasNilaiKomersialPos(?p, ?v) -> hasilKoreksiFiskalPos(?p, ?v)", "UU-1983-7#BT/9/1 koreksi positif")
    add("R_Kor_Negatif", "KoreksiNegatifFiskal(?p) ^ hasNilaiKomersialPos(?p, ?v) ^ swrlb:unaryMinus(?neg, ?v) -> hasilKoreksiFiskalPos(?p, ?neg)", "Koreksi negatif fiskal")
    add("R_Kor_Promosi_Valid", "PosBiayaPromosi(?p) ^ memilikiDaftarNominatif(?p, true) -> hasilKoreksiFiskalPos(?p, 0.0)", "PMK-2010-2#BT/6 deductible")
    add("R_Kor_Promosi_NonNom", "PosBiayaPromosi(?p) ^ memilikiDaftarNominatif(?p, false) ^ hasNilaiKomersialPos(?p, ?v) -> hasilKoreksiFiskalPos(?p, ?v)", "PMK-2010-2#BT/6 koreksi positif")
    add("R_Kor_Piutang_Valid", "PosPiutangTakTertagih(?p) ^ memenuhiSyaratPMK105(?p, true) -> hasilKoreksiFiskalPos(?p, 0.0)", "PMK-2009-105#BT/2 deductible")
    add("R_Kor_Piutang_NonSyarat", "PosPiutangTakTertagih(?p) ^ memenuhiSyaratPMK105(?p, false) ^ hasNilaiKomersialPos(?p, ?v) -> hasilKoreksiFiskalPos(?p, ?v)", "PMK-2009-105#BT/2 koreksi positif")
    add("R_Kor_Natura_FullDed", "PosNatura(?p) ^ hasNilaiKomersialPos(?p, ?v) ^ hasNilaiNaturaDeductible(?p, ?d) ^ swrlb:lessThanOrEqual(?v, ?d) -> hasilKoreksiFiskalPos(?p, 0.0)", "PMK-2023-66#BT/4 natura deductible")
    add("R_Kor_Natura_Excess", "PosNatura(?p) ^ hasNilaiKomersialPos(?p, ?v) ^ hasNilaiNaturaDeductible(?p, ?d) ^ swrlb:greaterThan(?v, ?d) ^ swrlb:subtract(?kor, ?v, ?d) -> hasilKoreksiFiskalPos(?p, ?kor)", "PMK-2023-66#BT/4 selisih melebihi batasan")
    # Sumbangan cap 5% * max(0, laba tahun lalu) (PMK 114/2025)
    add("R_Kor_Sumb_WithinCap", "PosSumbangan(?p) ^ hasNilaiKomersialPos(?p, ?v) ^ hasLabaFiskalTahunLalu(?p, ?lprev) ^ swrlb:greaterThan(?lprev, 0.0) ^ swrlb:multiply(?cap, ?lprev, 0.05) ^ swrlb:lessThanOrEqual(?v, ?cap) -> hasilKoreksiFiskalPos(?p, 0.0)", "PMK-2025-114#BT/4 <=5%")
    add("R_Kor_Sumb_OverCap", "PosSumbangan(?p) ^ hasNilaiKomersialPos(?p, ?v) ^ hasLabaFiskalTahunLalu(?p, ?lprev) ^ swrlb:greaterThan(?lprev, 0.0) ^ swrlb:multiply(?cap, ?lprev, 0.05) ^ swrlb:greaterThan(?v, ?cap) ^ swrlb:subtract(?kor, ?v, ?cap) -> hasilKoreksiFiskalPos(?p, ?kor)", "PMK-2025-114#BT/4 >5%")
    add("R_Kor_Sumb_LossPrev", "PosSumbangan(?p) ^ hasNilaiKomersialPos(?p, ?v) ^ hasLabaFiskalTahunLalu(?p, ?lprev) ^ swrlb:lessThanOrEqual(?lprev, 0.0) -> hasilKoreksiFiskalPos(?p, ?v)", "PMK-2025-114#BT/4 rugi tahun lalu")
    # DER 4:1 (PMK 169/2015 Pasal 2)
    add("R_Kor_DER_ZeroEq", "PosBungaPinjamanDER(?p) ^ hasModalRataRata(?p, ?m) ^ hasBiayaBungaPinjaman(?p, ?b) ^ swrlb:lessThanOrEqual(?m, 0.0) -> hasilKoreksiFiskalPos(?p, ?b)", "PMK-2015-169#BT/2 modal<=0")
    add("R_Kor_DER_Safe", "PosBungaPinjamanDER(?p) ^ hasUtangRataRata(?p, ?u) ^ hasModalRataRata(?p, ?m) ^ swrlb:greaterThan(?m, 0.0) ^ swrlb:divide(?der, ?u, ?m) ^ swrlb:lessThanOrEqual(?der, 4.0) -> hasilKoreksiFiskalPos(?p, 0.0)", "PMK-2015-169#BT/2 DER<=4:1")
    add("R_Kor_DER_Excess", "PosBungaPinjamanDER(?p) ^ hasUtangRataRata(?p, ?u) ^ hasModalRataRata(?p, ?m) ^ hasBiayaBungaPinjaman(?p, ?b) ^ swrlb:greaterThan(?m, 0.0) ^ swrlb:divide(?der, ?u, ?m) ^ swrlb:greaterThan(?der, 4.0) ^ swrlb:multiply(?maxu, ?m, 4.0) ^ swrlb:divide(?frac, ?maxu, ?u) ^ swrlb:multiply(?bAllow, ?b, ?frac) ^ swrlb:subtract(?kor, ?b, ?bAllow) -> hasilKoreksiFiskalPos(?p, ?kor)", "PMK-2015-169#BT/2 DER>4:1 disallowed")
    # Super Tax Deduction Vokasi 200% (PMK 128/2019 Pasal 2) -> tambahan pengurangan 100% (koreksi negatif)
    add("R_Kor_Vokasi_Valid", "PosVokasi200(?p) ^ isVokasiDisetujui(?p, true) ^ hasNilaiKomersialPos(?p, ?v) ^ swrlb:unaryMinus(?neg, ?v) -> hasilKoreksiFiskalPos(?p, ?neg)", "PMK-2019-128#BT/2 tambahan 100%")
    add("R_Kor_Vokasi_No", "PosVokasi200(?p) ^ isVokasiDisetujui(?p, false) -> hasilKoreksiFiskalPos(?p, 0.0)", "PMK-2019-128#BT/2 belum memenuhi")

    # Linked-List Rollup Pos Koreksi Fiskal -> WajibPajak
    add("R_Kor_Akum_Pertama", "PosKoreksiFiskal(?p) ^ isPosFiskalPertama(?p, true) ^ hasilKoreksiFiskalPos(?p, ?v) -> akumKoreksiFiskal(?p, ?v)", "Linked-list koreksi head")
    add("R_Kor_Akum_Berikutnya", "PosKoreksiFiskal(?p1) ^ PosKoreksiFiskal(?p2) ^ urutanPosFiskalBerikutnya(?p1, ?p2) ^ akumKoreksiFiskal(?p1, ?a1) ^ hasilKoreksiFiskalPos(?p2, ?v2) ^ swrlb:add(?sum, ?a1, ?v2) -> akumKoreksiFiskal(?p2, ?sum)", "Linked-list koreksi step")
    add("R_Kor_Akum_Terakhir", "Badan(?wp) ^ hasPosKoreksiFiskal(?wp, ?p) ^ isPosFiskalTerakhir(?p, true) ^ akumKoreksiFiskal(?p, ?tot) -> hasilTotalKoreksiFiskal(?wp, ?tot)", "Total koreksi fiskal WP Badan")

    # --- C. Penyusutan & Amortisasi Fiskal (PMK 72/2023 & Pasal 11/11A) ---
    # Penetapan Tarif Fiskal per Kelompok & Metode ("GL" vs "SM")
    add("R_Aset_K1_GL", "Kelompok1_Berwujud(?a) ^ hasMetodePenyusutan(?a, \"GL\") -> hasTarifPenyusutanPersen(?a, 25.0)", "PMK-2023-72#BT/9")
    add("R_Aset_K1_SM", "Kelompok1_Berwujud(?a) ^ hasMetodePenyusutan(?a, \"SM\") -> hasTarifPenyusutanPersen(?a, 50.0)", "PMK-2023-72#BT/9")
    add("R_Aset_K2_GL", "Kelompok2_Berwujud(?a) ^ hasMetodePenyusutan(?a, \"GL\") -> hasTarifPenyusutanPersen(?a, 12.5)", "PMK-2023-72#BT/9")
    add("R_Aset_K2_SM", "Kelompok2_Berwujud(?a) ^ hasMetodePenyusutan(?a, \"SM\") -> hasTarifPenyusutanPersen(?a, 25.0)", "PMK-2023-72#BT/9")
    add("R_Aset_K3_GL", "Kelompok3_Berwujud(?a) ^ hasMetodePenyusutan(?a, \"GL\") -> hasTarifPenyusutanPersen(?a, 6.25)", "PMK-2023-72#BT/9")
    add("R_Aset_K3_SM", "Kelompok3_Berwujud(?a) ^ hasMetodePenyusutan(?a, \"SM\") -> hasTarifPenyusutanPersen(?a, 12.5)", "PMK-2023-72#BT/9")
    add("R_Aset_K4_GL", "Kelompok4_Berwujud(?a) ^ hasMetodePenyusutan(?a, \"GL\") -> hasTarifPenyusutanPersen(?a, 5.0)", "PMK-2023-72#BT/9")
    add("R_Aset_K4_SM", "Kelompok4_Berwujud(?a) ^ hasMetodePenyusutan(?a, \"SM\") -> hasTarifPenyusutanPersen(?a, 10.0)", "PMK-2023-72#BT/9")
    add("R_Aset_BangPerm", "BangunanPermanen(?a) -> hasTarifPenyusutanPersen(?a, 5.0)", "UU-1983-7#BT/11/6")
    add("R_Aset_BangNonPerm", "BangunanNonPermanen(?a) -> hasTarifPenyusutanPersen(?a, 10.0)", "UU-1983-7#BT/11/6")
    # Tak Berwujud (Amortisasi)
    add("R_Amort_K1_GL", "Kelompok1_TakBerwujud(?a) ^ hasMetodePenyusutan(?a, \"GL\") -> hasTarifPenyusutanPersen(?a, 25.0)", "Pasal 11A UU PPh")
    add("R_Amort_K1_SM", "Kelompok1_TakBerwujud(?a) ^ hasMetodePenyusutan(?a, \"SM\") -> hasTarifPenyusutanPersen(?a, 50.0)", "Pasal 11A UU PPh")
    add("R_Amort_K2_GL", "Kelompok2_TakBerwujud(?a) ^ hasMetodePenyusutan(?a, \"GL\") -> hasTarifPenyusutanPersen(?a, 12.5)", "Pasal 11A UU PPh")
    add("R_Amort_K2_SM", "Kelompok2_TakBerwujud(?a) ^ hasMetodePenyusutan(?a, \"SM\") -> hasTarifPenyusutanPersen(?a, 25.0)", "Pasal 11A UU PPh")
    add("R_Amort_K3_GL", "Kelompok3_TakBerwujud(?a) ^ hasMetodePenyusutan(?a, \"GL\") -> hasTarifPenyusutanPersen(?a, 6.25)", "Pasal 11A UU PPh")
    add("R_Amort_K3_SM", "Kelompok3_TakBerwujud(?a) ^ hasMetodePenyusutan(?a, \"SM\") -> hasTarifPenyusutanPersen(?a, 12.5)", "Pasal 11A UU PPh")
    add("R_Amort_K4_GL", "Kelompok4_TakBerwujud(?a) ^ hasMetodePenyusutan(?a, \"GL\") -> hasTarifPenyusutanPersen(?a, 5.0)", "Pasal 11A UU PPh")
    add("R_Amort_K4_SM", "Kelompok4_TakBerwujud(?a) ^ hasMetodePenyusutan(?a, \"SM\") -> hasTarifPenyusutanPersen(?a, 10.0)", "Pasal 11A UU PPh")

    # Nilai penyusutan fiskal tahunan & selisih vs komersial
    add("R_Aset_Calc_GL", "AsetFiskal(?a) ^ hasMetodePenyusutan(?a, \"GL\") ^ hasHargaPerolehan(?a, ?hp) ^ hasTarifPenyusutanPersen(?a, ?r) ^ hasBulanPakaiTahunIni(?a, ?bln) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:divide(?bf, ?bln, 12.0) ^ swrlb:multiply(?ann, ?hp, ?rf) ^ swrlb:multiply(?dep, ?ann, ?bf) -> hasilPenyusutanFiskalAset(?a, ?dep)", "Penyusutan GL")
    add("R_Aset_Calc_SM_Normal", "AsetFiskal(?a) ^ hasMetodePenyusutan(?a, \"SM\") ^ isTahunAkhirManfaat(?a, false) ^ hasNilaiSisaBukuFiskal(?a, ?nb) ^ hasTarifPenyusutanPersen(?a, ?r) ^ hasBulanPakaiTahunIni(?a, ?bln) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:divide(?bf, ?bln, 12.0) ^ swrlb:multiply(?ann, ?nb, ?rf) ^ swrlb:multiply(?dep, ?ann, ?bf) -> hasilPenyusutanFiskalAset(?a, ?dep)", "Penyusutan SM normal")
    add("R_Aset_Calc_SM_Akhir", "AsetFiskal(?a) ^ hasMetodePenyusutan(?a, \"SM\") ^ isTahunAkhirManfaat(?a, true) ^ hasNilaiSisaBukuFiskal(?a, ?nb) -> hasilPenyusutanFiskalAset(?a, ?nb)", "Penyusutan SM akhir masa manfaat")
    add("R_Aset_Selisih", "AsetFiskal(?a) ^ hasPenyusutanKomersialAset(?a, ?kom) ^ hasilPenyusutanFiskalAset(?a, ?fis) ^ swrlb:subtract(?diff, ?kom, ?fis) -> hasilKoreksiPenyusutanAset(?a, ?diff)", "Selisih penyusutan komersial vs fiskal")

    add("R_Aset_Akum_Pertama", "AsetFiskal(?a) ^ isAsetPertama(?a, true) ^ hasilPenyusutanFiskalAset(?a, ?f) ^ hasilKoreksiPenyusutanAset(?a, ?k) -> akumPenyusutanFiskal(?a, ?f), akumKoreksiPenyusutan(?a, ?k)", "Linked-list aset head")
    add("R_Aset_Akum_Berikutnya", "AsetFiskal(?a1) ^ AsetFiskal(?a2) ^ urutanAsetBerikutnya(?a1, ?a2) ^ akumPenyusutanFiskal(?a1, ?af1) ^ akumKoreksiPenyusutan(?a1, ?ak1) ^ hasilPenyusutanFiskalAset(?a2, ?f2) ^ hasilKoreksiPenyusutanAset(?a2, ?k2) ^ swrlb:add(?sf, ?af1, ?f2) ^ swrlb:add(?sk, ?ak1, ?k2) -> akumPenyusutanFiskal(?a2, ?sf), akumKoreksiPenyusutan(?a2, ?sk)", "Linked-list aset step")
    add("R_Aset_Akum_Terakhir", "Badan(?wp) ^ hasAsetFiskal(?wp, ?a) ^ isAsetTerakhir(?a, true) ^ akumPenyusutanFiskal(?a, ?tf) ^ akumKoreksiPenyusutan(?a, ?tk) -> hasilTotalPenyusutanFiskal(?wp, ?tf), hasilTotalKoreksiPenyusutan(?wp, ?tk)", "Total penyusutan fiskal WP")

    # --- D. Kompensasi Kerugian 5 Tahun (Pasal 6(2)) ---
    add("R_Rugi_Layak", "PosKompensasiKerugian(?k) ^ hasUsiaKerugianTahun(?k, ?u) ^ swrlb:lessThanOrEqual(?u, 5) ^ hasNilaiKerugianTahun(?k, ?v) -> hasilKerugianLayak(?k, ?v)", "Pasal 6(2) <=5 tahun")
    add("R_Rugi_Kadaluarsa", "PosKompensasiKerugian(?k) ^ hasUsiaKerugianTahun(?k, ?u) ^ swrlb:greaterThan(?u, 5) -> hasilKerugianLayak(?k, 0.0)", "Pasal 6(2) >5 tahun kadaluarsa")
    add("R_Rugi_Akum_Pertama", "PosKompensasiKerugian(?k) ^ isRugiPertama(?k, true) ^ hasilKerugianLayak(?k, ?v) -> akumKompensasiRugi(?k, ?v)", "Linked-list rugi head")
    add("R_Rugi_Akum_Berikutnya", "PosKompensasiKerugian(?k1) ^ PosKompensasiKerugian(?k2) ^ urutanRugiBerikutnya(?k1, ?k2) ^ akumKompensasiRugi(?k1, ?a1) ^ hasilKerugianLayak(?k2, ?v2) ^ swrlb:add(?sum, ?a1, ?v2) -> akumKompensasiRugi(?k2, ?sum)", "Linked-list rugi step")
    add("R_Rugi_Akum_Terakhir", "Badan(?wp) ^ hasPosKompensasiKerugian(?wp, ?k) ^ isRugiTerakhir(?k, true) ^ akumKompensasiRugi(?k, ?tot) -> hasilTotalKompensasiKerugian(?wp, ?tot)", "Total kerugian layak")

    # --- E. Laba Neto Fiskal & PKP Badan ---
    add("R_Badan_LabaNetoFiskal", "Badan(?wp) ^ isPakaiKoreksiFiskal(?wp, true) ^ hasLabaKomersial(?wp, ?lk) ^ hasTotalKoreksiFiskalInput(?wp, ?tkf) ^ hasTotalKoreksiPenyusutanInput(?wp, ?tkp) ^ swrlb:add(?s1, ?lk, ?tkf) ^ swrlb:add(?neto, ?s1, ?tkp) -> hasilLabaNetoFiskal(?wp, ?neto)", "Neto fiskal dari komersial + koreksi")
    # Catatan: Saat ada entitas PosKoreksiFiskal / AsetFiskal, salin hasilTotalKoreksiFiskal -> hasTotalKoreksiFiskalInput via SWRL? Tidak perlu duplikasi bila langsung pakai dua flag:
    # Lebih bersih: isAdaPosKoreksiEntity vs tidak! Mari pakai hasilKoreksiFiskalGabungan agar murni otomatis:
    add("R_Badan_NoKoreksi_Entity", "Badan(?wp) ^ isPakaiKoreksiFiskal(?wp, true) ^ isAdaEntitasKoreksi(?wp, false) -> hasTotalKoreksiFiskalInput(?wp, 0.0)", "Default koreksi fiskal 0")
    add("R_Badan_NoPenyusutan_Entity", "Badan(?wp) ^ isPakaiKoreksiFiskal(?wp, true) ^ isAdaEntitasAset(?wp, false) -> hasTotalKoreksiPenyusutanInput(?wp, 0.0)", "Default penyusutan selisih 0")
    add("R_Badan_NoRugi_Entity", "Badan(?wp) ^ isPakaiKoreksiFiskal(?wp, true) ^ isAdaEntitasRugi(?wp, false) -> hasTotalKompensasiRugiInput(?wp, 0.0)", "Default kompensasi rugi 0")
    add("R_Badan_MergeKoreksi_Entity", "Badan(?wp) ^ isPakaiKoreksiFiskal(?wp, true) ^ isAdaEntitasKoreksi(?wp, true) ^ hasilTotalKoreksiFiskal(?wp, ?tkf) -> hasTotalKoreksiFiskalInput(?wp, ?tkf)", "Pakai rollup koreksi entitas")
    add("R_Badan_MergePenyusutan_Entity", "Badan(?wp) ^ isPakaiKoreksiFiskal(?wp, true) ^ isAdaEntitasAset(?wp, true) ^ hasilTotalKoreksiPenyusutan(?wp, ?tkp) -> hasTotalKoreksiPenyusutanInput(?wp, ?tkp)", "Pakai rollup penyusutan entitas")
    add("R_Badan_MergeRugi_Entity", "Badan(?wp) ^ isPakaiKoreksiFiskal(?wp, true) ^ isAdaEntitasRugi(?wp, true) ^ hasilTotalKompensasiKerugian(?wp, ?tr) -> hasTotalKompensasiRugiInput(?wp, ?tr)", "Pakai rollup kompensasi rugi")

    add("R_Badan_PKP_Pos", "Badan(?wp) ^ isPakaiKoreksiFiskal(?wp, true) ^ hasilLabaNetoFiskal(?wp, ?neto) ^ hasTotalKompensasiRugiInput(?wp, ?rugi) ^ swrlb:subtract(?pkp, ?neto, ?rugi) ^ swrlb:greaterThan(?pkp, 0.0) -> hasilPKPBadan(?wp, ?pkp), hasPenghasilanKenaPajakTahunan(?wp, ?pkp)", "PKP Badan = Neto Fiskal - Kompensasi Rugi")
    add("R_Badan_PKP_Zero", "Badan(?wp) ^ isPakaiKoreksiFiskal(?wp, true) ^ hasilLabaNetoFiskal(?wp, ?neto) ^ hasTotalKompensasiRugiInput(?wp, ?rugi) ^ swrlb:subtract(?pkp, ?neto, ?rugi) ^ swrlb:lessThanOrEqual(?pkp, 0.0) -> hasilPKPBadan(?wp, 0.0), hasPenghasilanKenaPajakTahunan(?wp, 0.0)", "PKP Badan floor 0")
    add("R_Badan_PKP_Direct", "Badan(?wp) ^ isPakaiKoreksiFiskal(?wp, false) ^ hasPenghasilanKenaPajakTahunan(?wp, ?pkp) -> hasilPKPBadan(?wp, ?pkp)", "Bridge input PKP Badan langsung")

    # --- F. Kalkulasi PPh Badan Terutang (UMKM 0.5%, Tbk 19%, Pasal 31E, 22%, Tax Holiday, BUT BPT) ---
    add("R_Badan_Calc_UMKM", "BadanUMKM(?wp) ^ hasOmzetTahunan(?wp, ?o) ^ swrlb:multiply(?t, ?o, 0.005) -> hasilPPhBadanBruto(?wp, ?t), hasilPenghematanPasal31E(?wp, 0.0), hasilPPhFinalUMKM(?wp, ?t)", "PP 55 Badan 0.5%")
    add("R_Badan_Calc_Tbk_19", "BadanTerbukaTbk(?wp) ^ hasilPKPBadan(?wp, ?pkp) ^ swrlb:multiply(?t, ?pkp, 0.19) -> hasilPPhBadanBruto(?wp, ?t), hasilPenghematanPasal31E(?wp, 0.0)", "PPh Badan Tbk 19%")
    add("R_Badan_Calc_31E_Full11", "BadanLayakPasal31E(?wp) ^ BadanNonTbk(?wp) ^ hasOmzetTahunan(?wp, ?o) ^ hasilPKPBadan(?wp, ?pkp) ^ swrlb:lessThanOrEqual(?o, 4800000000.0) ^ swrlb:multiply(?t, ?pkp, 0.11) -> hasilPPhBadanBruto(?wp, ?t), hasilPenghematanPasal31E(?wp, ?t)", "Pasal 31E <=4.8M tarif 11%")
    add("R_Badan_Calc_31E_Prop", "BadanLayakPasal31E(?wp) ^ BadanNonTbk(?wp) ^ hasOmzetTahunan(?wp, ?o) ^ hasilPKPBadan(?wp, ?pkp) ^ swrlb:greaterThan(?o, 4800000000.0) ^ swrlb:lessThanOrEqual(?o, 50000000000.0) ^ swrlb:divide(?ratio, 4800000000.0, ?o) ^ swrlb:multiply(?pFas, ?pkp, ?ratio) ^ swrlb:subtract(?pUmum, ?pkp, ?pFas) ^ swrlb:multiply(?tFas, ?pFas, 0.11) ^ swrlb:multiply(?tUmum, ?pUmum, 0.22) ^ swrlb:add(?t, ?tFas, ?tUmum) -> hasilPPhBadanBruto(?wp, ?t), hasilPenghematanPasal31E(?wp, ?tFas)", "Pasal 31E proporsional")
    add("R_Badan_Calc_Umum_22", "BadanNonTbk(?wp) ^ WajibPajakNonUMKM(?wp) ^ BadanDalamNegeri(?wp) ^ hasOmzetTahunan(?wp, ?o) ^ hasilPKPBadan(?wp, ?pkp) ^ swrlb:greaterThan(?o, 50000000000.0) ^ swrlb:multiply(?t, ?pkp, 0.22) -> hasilPPhBadanBruto(?wp, ?t), hasilPenghematanPasal31E(?wp, 0.0)", "PPh Badan DN 22% (>50M)")
    add("R_Badan_Calc_BUT_22", "BadanUsahaTetap(?wp) ^ hasilPKPBadan(?wp, ?pkp) ^ swrlb:multiply(?t, ?pkp, 0.22) -> hasilPPhBadanBruto(?wp, ?t), hasilPenghematanPasal31E(?wp, 0.0)", "PPh Badan BUT 22%")

    # Tax Holiday Reduction
    add("R_Badan_TaxHoliday_50", "LayakTaxHoliday_50Pct_5Thn(?wp) ^ hasilPPhBadanBruto(?wp, ?t) ^ swrlb:multiply(?net, ?t, 0.5) -> hasilPPhBadanSetelahFasilitas(?wp, ?net)", "Tax Holiday 50%")
    add("R_Badan_TaxHoliday_100_5", "LayakTaxHoliday_100Pct_5Thn(?wp) -> hasilPPhBadanSetelahFasilitas(?wp, 0.0)", "Tax Holiday 100%")
    add("R_Badan_TaxHoliday_100_7", "LayakTaxHoliday_100Pct_7Thn(?wp) -> hasilPPhBadanSetelahFasilitas(?wp, 0.0)", "Tax Holiday 100%")
    add("R_Badan_TaxHoliday_100_10", "LayakTaxHoliday_100Pct_10Thn(?wp) -> hasilPPhBadanSetelahFasilitas(?wp, 0.0)", "Tax Holiday 100%")
    add("R_Badan_TaxHoliday_100_15", "LayakTaxHoliday_100Pct_15Thn(?wp) -> hasilPPhBadanSetelahFasilitas(?wp, 0.0)", "Tax Holiday 100%")
    add("R_Badan_TaxHoliday_100_20", "LayakTaxHoliday_100Pct_20Thn(?wp) -> hasilPPhBadanSetelahFasilitas(?wp, 0.0)", "Tax Holiday 100%")
    add("R_Badan_NoTaxHoliday", "Badan(?wp) ^ isLayakTaxHolidayFlag(?wp, false) ^ hasilPPhBadanBruto(?wp, ?t) -> hasilPPhBadanSetelahFasilitas(?wp, ?t)", "Tanpa Tax Holiday")

    # BUT Branch Profit Tax (Pasal 26(4), 20% atau tarif P3B jika ada, 0 jika reinvestasi penuh)
    add("R_BUT_BPT_Reinvested", "BadanUsahaTetap(?wp) ^ isBPTReinvested(?wp, true) -> hasilBranchProfitTax(?wp, 0.0)", "PMK-2009-14 reinvestasi BPT 0%")
    add("R_BUT_BPT_Tax", "BadanUsahaTetap(?wp) ^ isBPTReinvested(?wp, false) ^ hasilPKPBadan(?wp, ?pkp) ^ hasilPPhBadanSetelahFasilitas(?wp, ?pph) ^ hasTarifBPTPersen(?wp, ?rbpt) ^ swrlb:subtract(?eat, ?pkp, ?pph) ^ swrlb:greaterThan(?eat, 0.0) ^ swrlb:divide(?rf, ?rbpt, 100.0) ^ swrlb:multiply(?bpt, ?eat, ?rf) -> hasilBranchProfitTax(?wp, ?bpt)", "Pasal 26(4) BPT")
    add("R_BUT_BPT_ZeroEat", "BadanUsahaTetap(?wp) ^ isBPTReinvested(?wp, false) ^ hasilPKPBadan(?wp, ?pkp) ^ hasilPPhBadanSetelahFasilitas(?wp, ?pph) ^ swrlb:subtract(?eat, ?pkp, ?pph) ^ swrlb:lessThanOrEqual(?eat, 0.0) -> hasilBranchProfitTax(?wp, 0.0)", "Pasal 26(4) EAT<=0")

    # --- G. Kredit Pajak Tahunan Badan (PPh 22, 23, 24 Ordinary Limit, 25 -> PPh 29 / 28A & Angsuran 25) ---
    add("R_Kredit_LinkTax", "Badan(?wp) ^ hasKreditPajakTahunan(?wp, ?kr) ^ hasilPPhBadanSetelahFasilitas(?wp, ?pph) ^ hasilPKPBadan(?wp, ?pkp) -> hasPPhTerutangKredit(?kr, ?pph), hasPKPGlobalKredit(?kr, ?pkp)", "Salin PPh terutang ke KreditPajakTahunan")
    # PPh 24 Ordinary Credit Limit: min(paidLN, (incomeLN/pkpGlobal)*pphTerutang, pphTerutang)
    add("R_Kredit_24_Zero", "KreditPajakTahunan(?kr) ^ hasPenghasilanLNKredit(?kr, ?inc) ^ swrlb:lessThanOrEqual(?inc, 0.0) -> hasBatasKreditPPh24(?kr, 0.0), hasilKreditPPh24Diakui(?kr, 0.0)", "Tidak ada penghasilan LN")
    add("R_Kredit_24_PKPZero", "KreditPajakTahunan(?kr) ^ hasPenghasilanLNKredit(?kr, ?inc) ^ swrlb:greaterThan(?inc, 0.0) ^ hasPKPGlobalKredit(?kr, ?pkp) ^ swrlb:lessThanOrEqual(?pkp, 0.0) -> hasBatasKreditPPh24(?kr, 0.0), hasilKreditPPh24Diakui(?kr, 0.0)", "PKP Global <= 0")
    add("R_Kredit_24_Limit", "KreditPajakTahunan(?kr) ^ hasPenghasilanLNKredit(?kr, ?inc) ^ swrlb:greaterThan(?inc, 0.0) ^ hasPKPGlobalKredit(?kr, ?pkp) ^ swrlb:greaterThan(?pkp, 0.0) ^ hasPPhTerutangKredit(?kr, ?pph) ^ swrlb:divide(?ratio, ?inc, ?pkp) ^ swrlb:multiply(?lim, ?ratio, ?pph) ^ swrlb:lessThanOrEqual(?lim, ?pph) -> hasBatasKreditPPh24(?kr, ?lim)", "PMK-2018-192#BT/6 batas max PPh 24")
    add("R_Kredit_24_LimitCap", "KreditPajakTahunan(?kr) ^ hasPenghasilanLNKredit(?kr, ?inc) ^ swrlb:greaterThan(?inc, 0.0) ^ hasPKPGlobalKredit(?kr, ?pkp) ^ swrlb:greaterThan(?pkp, 0.0) ^ hasPPhTerutangKredit(?kr, ?pph) ^ swrlb:divide(?ratio, ?inc, ?pkp) ^ swrlb:multiply(?lim, ?ratio, ?pph) ^ swrlb:greaterThan(?lim, ?pph) -> hasBatasKreditPPh24(?kr, ?pph)", "PMK-2018-192#BT/6 cap ke PPh terutang")
    add("R_Kredit_24_PickPaid", "KreditPajakTahunan(?kr) ^ hasBatasKreditPPh24(?kr, ?lim) ^ hasPajakDibayarLN(?kr, ?paid) ^ swrlb:lessThanOrEqual(?paid, ?lim) -> hasilKreditPPh24Diakui(?kr, ?paid)", "Kredit 24 = pajak dibayar LN")
    add("R_Kredit_24_PickLim", "KreditPajakTahunan(?kr) ^ hasBatasKreditPPh24(?kr, ?lim) ^ hasPajakDibayarLN(?kr, ?paid) ^ swrlb:greaterThan(?paid, ?lim) -> hasilKreditPPh24Diakui(?kr, ?lim)", "Kredit 24 = batas ordinary credit")

    # Total kredit potong/pungut (22+23+24), angsuran 25, PPh 29 / 28A
    add("R_Kredit_TotalPotput22_23_24", "KreditPajakTahunan(?kr) ^ hasKreditPPh22(?kr, ?k22) ^ hasKreditPPh23(?kr, ?k23) ^ hasilKreditPPh24Diakui(?kr, ?k24) ^ swrlb:add(?s1, ?k22, ?k23) ^ swrlb:add(?tot, ?s1, ?k24) -> hasilKreditPotput22_23_24(?kr, ?tot)", "Total kredit 22+23+24")
    add("R_Kredit_TotalSemua", "KreditPajakTahunan(?kr) ^ hasilKreditPotput22_23_24(?kr, ?kp) ^ hasKreditPPh25(?kr, ?k25) ^ swrlb:add(?tot, ?kp, ?k25) -> hasilTotalKreditBadan(?kr, ?tot)", "Total kredit 22+23+24+25")
    add("R_Kredit_PPh29", "Badan(?wp) ^ hasKreditPajakTahunan(?wp, ?kr) ^ hasPPhTerutangKredit(?kr, ?pph) ^ hasilTotalKreditBadan(?kr, ?ktot) ^ swrlb:greaterThan(?pph, ?ktot) ^ swrlb:subtract(?kb, ?pph, ?ktot) -> hasilPPh29KurangBayar(?wp, ?kb), hasilPPh28ALebihBayar(?wp, 0.0), WP_Berstatus_KurangBayar_PPh29(?wp), memilikiKewajiban(?wp, Kewajiban_Bayar_PPh29_KurangBayar)", "Pasal 29 Kurang Bayar")
    add("R_Kredit_PPh28A", "Badan(?wp) ^ hasKreditPajakTahunan(?wp, ?kr) ^ hasPPhTerutangKredit(?kr, ?pph) ^ hasilTotalKreditBadan(?kr, ?ktot) ^ swrlb:lessThan(?pph, ?ktot) ^ swrlb:subtract(?lb, ?ktot, ?pph) -> hasilPPh29KurangBayar(?wp, 0.0), hasilPPh28ALebihBayar(?wp, ?lb), WP_Berstatus_LebihBayar_PPh28A(?wp), memilikiFasilitas(?wp, Fasilitas_Restitusi_PPh28A_LebihBayar)", "Pasal 28A Lebih Bayar")
    add("R_Kredit_Nihil", "Badan(?wp) ^ hasKreditPajakTahunan(?wp, ?kr) ^ hasPPhTerutangKredit(?kr, ?pph) ^ hasilTotalKreditBadan(?kr, ?ktot) ^ swrlb:equal(?pph, ?ktot) -> hasilPPh29KurangBayar(?wp, 0.0), hasilPPh28ALebihBayar(?wp, 0.0)", "SPT Badan Nihil")
    # Angsuran PPh 25 = max(0, (PPh terutang - (Kredit 22 + 23 + 24))) / 12
    add("R_Kredit_PPh25_Pos", "Badan(?wp) ^ hasKreditPajakTahunan(?wp, ?kr) ^ hasPPhTerutangKredit(?kr, ?pph) ^ hasilKreditPotput22_23_24(?kr, ?kp) ^ swrlb:subtract(?dasar, ?pph, ?kp) ^ swrlb:greaterThan(?dasar, 0.0) ^ swrlb:divide(?ang, ?dasar, 12.0) -> hasilAngsuranPPh25Bulanan(?wp, ?ang), memilikiKewajiban(?wp, Kewajiban_Angsuran_PPh25_Bulanan)", "PMK-2024-81#BT/226 PPh 25")
    add("R_Kredit_PPh25_Zero", "Badan(?wp) ^ hasKreditPajakTahunan(?wp, ?kr) ^ hasPPhTerutangKredit(?kr, ?pph) ^ hasilKreditPotput22_23_24(?kr, ?kp) ^ swrlb:subtract(?dasar, ?pph, ?kp) ^ swrlb:lessThanOrEqual(?dasar, 0.0) -> hasilAngsuranPPh25Bulanan(?wp, 0.0)", "Angsuran PPh 25 nihil")

    # --- H. Transfer Pricing Doc (PMK 172/2023) & Pillar Two 15% (PMK 136/2024) ---
    add("R_TP_Wajib_Omzet", "Badan(?wp) ^ hasEvaluasiTP(?wp, ?tp) ^ hasOmzetTP(?tp, ?o) ^ swrlb:greaterThan(?o, 50000000000.0) ^ isAdaTransaksiAfiliasi(?tp, true) -> hasilWajibTPDoc(?tp, true), WP_Wajib_TPDoc(?wp), memilikiKewajiban(?wp, Kewajiban_TPDoc_MasterLocalFile_PMK172)", "PMK-2023-172#BT/16 omzet >50M")
    add("R_TP_Wajib_Barang", "Badan(?wp) ^ hasEvaluasiTP(?wp, ?tp) ^ hasTransaksiAfiliasiBarang(?tp, ?b) ^ swrlb:greaterThan(?b, 20000000000.0) -> hasilWajibTPDoc(?tp, true), WP_Wajib_TPDoc(?wp), memilikiKewajiban(?wp, Kewajiban_TPDoc_MasterLocalFile_PMK172)", "PMK-2023-172#BT/16 barang >20M")
    add("R_TP_Wajib_Jasa", "Badan(?wp) ^ hasEvaluasiTP(?wp, ?tp) ^ hasTransaksiAfiliasiJasa(?tp, ?j) ^ swrlb:greaterThan(?j, 5000000000.0) -> hasilWajibTPDoc(?tp, true), WP_Wajib_TPDoc(?wp), memilikiKewajiban(?wp, Kewajiban_TPDoc_MasterLocalFile_PMK172)", "PMK-2023-172#BT/16 jasa >5M")
    add("R_TP_Wajib_LowTax", "Badan(?wp) ^ hasEvaluasiTP(?wp, ?tp) ^ isAfiliasiTarifRendah(?tp, true) ^ isAdaTransaksiAfiliasi(?tp, true) -> hasilWajibTPDoc(?tp, true), WP_Wajib_TPDoc(?wp), memilikiKewajiban(?wp, Kewajiban_TPDoc_MasterLocalFile_PMK172)", "PMK-2023-172#BT/16 low-tax jurisdiction")
    add("R_TP_TidakWajib", "Badan(?wp) ^ hasEvaluasiTP(?wp, ?tp) ^ hasOmzetTP(?tp, ?o) ^ swrlb:lessThanOrEqual(?o, 50000000000.0) ^ hasTransaksiAfiliasiBarang(?tp, ?b) ^ swrlb:lessThanOrEqual(?b, 20000000000.0) ^ hasTransaksiAfiliasiJasa(?tp, ?j) ^ swrlb:lessThanOrEqual(?j, 5000000000.0) ^ isAfiliasiTarifRendah(?tp, false) -> hasilWajibTPDoc(?tp, false)", "PMK-2023-172 tidak wajib TP Doc")
    add("R_TP_CbCR", "Badan(?wp) ^ hasEvaluasiTP(?wp, ?tp) ^ hasOmzetKonsolidasiGrupIDR(?tp, ?g) ^ swrlb:greaterThanOrEqual(?g, 11000000000000.0) -> hasilWajibCbCR(?tp, true), WP_Wajib_CbCR(?wp)", "PMK-2023-172#BT/16 CbCR >=11T")

    # Pillar Two GloBE ETR & Top-Up Tax 15% (PMK 136/2024)
    add("R_P2_InScope_ETR", "Badan(?wp) ^ hasEvaluasiPillarTwo(?wp, ?p2) ^ hasOmzetGrupEUR(?p2, ?eur) ^ swrlb:greaterThanOrEqual(?eur, 750000000.0) ^ hasGloBEIncomeIDR(?p2, ?gi) ^ swrlb:greaterThan(?gi, 0.0) ^ hasCoveredTaxesIDR(?p2, ?ct) ^ swrlb:divide(?r, ?ct, ?gi) ^ swrlb:multiply(?etr, ?r, 100.0) -> hasilGloBEETRPct(?p2, ?etr)", "PMK-2024-136 ETR GloBE")
    add("R_P2_TopUp_Pos", "Badan(?wp) ^ hasEvaluasiPillarTwo(?wp, ?p2) ^ hasilGloBEETRPct(?p2, ?etr) ^ swrlb:lessThan(?etr, 15.0) ^ hasGloBEIncomeIDR(?p2, ?gi) ^ hasSBIEIDR(?p2, ?sb) ^ swrlb:subtract(?excess, ?gi, ?sb) ^ swrlb:greaterThan(?excess, 0.0) ^ swrlb:subtract(?topPct, 15.0, ?etr) ^ swrlb:divide(?tf, ?topPct, 100.0) ^ swrlb:multiply(?topup, ?excess, ?tf) -> hasilTopUpTaxPillarTwoIDR(?p2, ?topup), WP_Kena_PillarTwo_15Pct(?wp), dikenaiTarif(?wp, Tarif_PillarTwo_MinimumGlobal_15Pct)", "PMK-2024-136 Top-up Tax 15%")
    add("R_P2_TopUp_Safe", "Badan(?wp) ^ hasEvaluasiPillarTwo(?wp, ?p2) ^ hasilGloBEETRPct(?p2, ?etr) ^ swrlb:greaterThanOrEqual(?etr, 15.0) -> hasilTopUpTaxPillarTwoIDR(?p2, 0.0)", "ETR >= 15% bebas Top-up")
    add("R_P2_OutOfScope", "Badan(?wp) ^ hasEvaluasiPillarTwo(?wp, ?p2) ^ hasOmzetGrupEUR(?p2, ?eur) ^ swrlb:lessThan(?eur, 750000000.0) -> hasilTopUpTaxPillarTwoIDR(?p2, 0.0)", "Omzet grup < EUR 750M")

    # --- I. PP 55/2022 jo. PP 20/2026 Kelayakan & Transisi Lengkap (EvaluasiPP55) ---
    # 1) Agregasi Omzet Grup PP 55 (eksplisit > OP PH/MT > OP KK > PT Perorangan > tunggal)
    add("R_PP55_Ag_Explicit", 'EvaluasiPP55(?ev) ^ hasOmzetGabunganExplicitPP55(?ev, ?ge) ^ swrlb:greaterThanOrEqual(?ge, 0.0) -> hasilPP55OmzetAgregat(?ev, ?ge)', "PP-2026-20 omzet gabungan eksplisit")
    add("R_PP55_Ag_OP_PHMT", 'EvaluasiPP55(?ev) ^ hasOmzetGabunganExplicitPP55(?ev, ?ge) ^ swrlb:lessThan(?ge, 0.0) ^ hasJenisWPPP55(?ev, "OP") ^ hasStatusKawinPP55(?ev, "PH_MT") ^ hasOmzetWPPP55(?ev, ?ow) ^ hasOmzetPasanganPP55(?ev, ?op) ^ hasOmzetPTPeroranganPP55(?ev, ?opt) ^ swrlb:add(?s1, ?ow, ?op) ^ swrlb:add(?tot, ?s1, ?opt) -> hasilPP55OmzetAgregat(?ev, ?tot)', "PP-2026-20 Pasal 58(2)-(3)")
    add("R_PP55_Ag_OP_KK", 'EvaluasiPP55(?ev) ^ hasOmzetGabunganExplicitPP55(?ev, ?ge) ^ swrlb:lessThan(?ge, 0.0) ^ hasJenisWPPP55(?ev, "OP") ^ hasStatusKawinPP55(?ev, "KK") ^ hasOmzetWPPP55(?ev, ?ow) ^ hasOmzetPTPeroranganPP55(?ev, ?opt) ^ swrlb:add(?tot, ?ow, ?opt) -> hasilPP55OmzetAgregat(?ev, ?tot)', "PP-2026-20 Pasal 57(2)e gabung OP + PTP")
    add("R_PP55_Ag_PTP", 'EvaluasiPP55(?ev) ^ hasOmzetGabunganExplicitPP55(?ev, ?ge) ^ swrlb:lessThan(?ge, 0.0) ^ hasJenisWPPP55(?ev, "PT_Perorangan") ^ hasOmzetWPPP55(?ev, ?ow) ^ hasOmzetOPPemilikPP55(?ev, ?oop) ^ swrlb:add(?tot, ?ow, ?oop) -> hasilPP55OmzetAgregat(?ev, ?tot)', "PP-2026-20 Pasal 57(2)e gabung PTP + OP")
    add("R_PP55_Ag_Lain", 'EvaluasiPP55(?ev) ^ hasOmzetGabunganExplicitPP55(?ev, ?ge) ^ swrlb:lessThan(?ge, 0.0) ^ hasJenisWPPP55(?ev, ?j) ^ swrlb:notEqual(?j, "OP") ^ swrlb:notEqual(?j, "PT_Perorangan") ^ hasOmzetWPPP55(?ev, ?ow) -> hasilPP55OmzetAgregat(?ev, ?ow)', "Omzet tunggal")

    # 2) Resolusi Akhir Masa Berlaku / Peralihan (9999 = tidak dibatasi Pasal 59; 0 = badan lama tanpa tahun_mulai)
    add("R_PP55_End_Explicit", "EvaluasiPP55(?ev) ^ hasMasaBerlakuSelesaiTahun(?ev, ?e) ^ swrlb:greaterThan(?e, 0) -> hasilMasaPeralihanPP55Selesai(?ev, ?e)", "Pakai tahun selesai eksplisit")
    for jw, dur in [("OP", 7), ("PT_Perorangan", 7), ("CV", 4), ("Firma", 4), ("Koperasi", 4), ("PT_Biasa", 3), ("Yayasan", 3)]:
        add(f"R_PP55_End_Mulai_{jw}", f'EvaluasiPP55(?ev) ^ hasMasaBerlakuSelesaiTahun(?ev, 0) ^ hasJenisWPPP55(?ev, "{jw}") ^ hasTahunMulaiPP55(?ev, ?m) ^ swrlb:greaterThan(?m, 0) ^ swrlb:add(?e, ?m, {dur}) -> hasilMasaPeralihanPP55Selesai(?ev, ?e)', f"Hitung selesai transisi {jw} (+{dur} thn)")
    for jw in ["OP", "PT_Perorangan", "Koperasi"]:
        add(f"R_PP55_End_None_{jw}", f'EvaluasiPP55(?ev) ^ hasMasaBerlakuSelesaiTahun(?ev, 0) ^ hasTahunMulaiPP55(?ev, 0) ^ hasJenisWPPP55(?ev, "{jw}") -> hasilMasaPeralihanPP55Selesai(?ev, 9999)', f"PP 20/2026 tanpa batas Pasal 59 {jw}")
    for jw in ["CV", "Firma", "PT_Biasa", "Yayasan", "BUT"]:
        add(f"R_PP55_End_None_{jw}", f'EvaluasiPP55(?ev) ^ hasMasaBerlakuSelesaiTahun(?ev, 0) ^ hasTahunMulaiPP55(?ev, 0) ^ hasJenisWPPP55(?ev, "{jw}") -> hasilMasaPeralihanPP55Selesai(?ev, 0)', f"Tanpa tahun_mulai {jw}")

    # 3) Diskualifikasi Awal & Guard Pra-Syarat (100% mutually exclusive!)
    add("R_PP55_Skip_NotUsaha", 'EvaluasiPP55(?ev) ^ isBukanUsahaPP55(?ev, true) -> hasilPraLolosPP55(?ev, false), hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "TIDAK_RELEVAN"), hasilPP55AlasanKode(?ev, "TIDAK_RELEVAN"), isDiskualifikasiBentukMasaPP55(?ev, false)', "Bukan usaha/bebas")
    add("R_PP55_Out_56_3a_Bebas", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ isBukanUsahaPP55(?ev, false) ^ isPekerjaanBebasSekunderPP55(?ev, true) -> hasilPraLolosPP55(?ev, false), hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_56_3A_PEKERJAAN_BEBAS"), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Terkena_Diskualifikasi_PP55(?wp)', "PP-2022-55 Pasal 56(3)a pekerjaan bebas")
    add("R_PP55_Out_57_2d_BUT", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ isBukanUsahaPP55(?ev, false) ^ isPekerjaanBebasSekunderPP55(?ev, false) ^ hasJenisWPPP55(?ev, "BUT") -> hasilPraLolosPP55(?ev, false), hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_57_2D_BUT"), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Terkena_Diskualifikasi_PP55(?wp), memilikiKewajiban(?wp, Kewajiban_PP55_Diskualifikasi_PP20_2026)', "PP-2026-20 Pasal 57(2)d BUT")
    add("R_PP55_Out_57_2a_Umum", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ isBukanUsahaPP55(?ev, false) ^ isPekerjaanBebasSekunderPP55(?ev, false) ^ hasJenisWPPP55(?ev, ?j) ^ swrlb:notEqual(?j, "BUT") ^ isMemilihTarifUmumPP55(?ev, true) -> hasilPraLolosPP55(?ev, false), hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_57_2A_MEMILIH_UMUM"), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Terkena_Diskualifikasi_PP55(?wp)', "PP-2026-20 Pasal 57(2)a memilih tarif umum")
    add("R_PP55_Out_57_2c_KEK", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ isBukanUsahaPP55(?ev, false) ^ isPekerjaanBebasSekunderPP55(?ev, false) ^ hasJenisWPPP55(?ev, ?j) ^ swrlb:notEqual(?j, "BUT") ^ isMemilihTarifUmumPP55(?ev, false) ^ isMendapatFasilitas31A_KEK(?ev, true) -> hasilPraLolosPP55(?ev, false), hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_57_2C_FASILITAS_LAIN"), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Terkena_Diskualifikasi_PP55(?wp)', "PP-2026-20 Pasal 57(2)c fasilitas lain")
    add("R_PP55_Out_57_2b_JasaKeahlian", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ isBukanUsahaPP55(?ev, false) ^ isPekerjaanBebasSekunderPP55(?ev, false) ^ hasJenisWPPP55(?ev, ?j) ^ swrlb:notEqual(?j, "BUT") ^ isMemilihTarifUmumPP55(?ev, false) ^ isMendapatFasilitas31A_KEK(?ev, false) ^ isKenaPasal57_2b(?ev, true) -> hasilPraLolosPP55(?ev, false), hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_57_2B_PEKERJAAN_BEBAS"), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Terkena_Diskualifikasi_PP55(?wp), memilikiKewajiban(?wp, Kewajiban_PP55_Diskualifikasi_PP20_2026)', "PP-2026-20 Pasal 57(2)b jasa keahlian khusus")
    add("R_PP55_Out_57_1_OmzetWP", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ isBukanUsahaPP55(?ev, false) ^ isPekerjaanBebasSekunderPP55(?ev, false) ^ hasJenisWPPP55(?ev, ?j) ^ swrlb:notEqual(?j, "BUT") ^ isMemilihTarifUmumPP55(?ev, false) ^ isMendapatFasilitas31A_KEK(?ev, false) ^ isKenaPasal57_2b(?ev, false) ^ hasOmzetWPPP55(?ev, ?ow) ^ swrlb:greaterThan(?ow, 4800000000.0) -> hasilPraLolosPP55(?ev, false), hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_57_1_OMZET_MELEBIHI_4_8M"), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Terkena_Diskualifikasi_PP55(?wp)', "PP-2026-20 Pasal 57(1) omzet >4.8M")
    add("R_PP55_Out_57_2e_Ambang", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ isBukanUsahaPP55(?ev, false) ^ isPekerjaanBebasSekunderPP55(?ev, false) ^ hasJenisWPPP55(?ev, ?j) ^ swrlb:notEqual(?j, "BUT") ^ isMemilihTarifUmumPP55(?ev, false) ^ isMendapatFasilitas31A_KEK(?ev, false) ^ isKenaPasal57_2b(?ev, false) ^ hasOmzetWPPP55(?ev, ?ow) ^ swrlb:lessThanOrEqual(?ow, 4800000000.0) ^ hasilPP55OmzetAgregat(?ev, ?ag) ^ swrlb:greaterThan(?ag, 4800000000.0) -> hasilPraLolosPP55(?ev, false), hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_57_2E_AMBANG_4_8M"), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Terkena_Diskualifikasi_PP55(?wp), memilikiKewajiban(?wp, Kewajiban_PP55_Diskualifikasi_PP20_2026)', "PP-2026-20 Pasal 57(2)e omzet gabungan >4.8M")
    add("R_PP55_PraLolos", 'EvaluasiPP55(?ev) ^ isBukanUsahaPP55(?ev, false) ^ isPekerjaanBebasSekunderPP55(?ev, false) ^ hasJenisWPPP55(?ev, ?j) ^ swrlb:notEqual(?j, "BUT") ^ isMemilihTarifUmumPP55(?ev, false) ^ isMendapatFasilitas31A_KEK(?ev, false) ^ isKenaPasal57_2b(?ev, false) ^ hasOmzetWPPP55(?ev, ?ow) ^ swrlb:lessThanOrEqual(?ow, 4800000000.0) ^ hasilPP55OmzetAgregat(?ev, ?ag) ^ swrlb:lessThanOrEqual(?ag, 4800000000.0) -> hasilPraLolosPP55(?ev, true)', "Lolos prasyarat subjek awal & omzet <=4.8M")

    # 4) Koperasi (Pasal 57(2)f: maks 4 tahun sejak terdaftar; transisi 2029)
    add("R_PP55_Kop_57_2f_Habis", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "Koperasi") ^ hasTahunTerdaftarKoperasiPP55(?ev, ?reg) ^ swrlb:greaterThan(?reg, 0) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:subtract(?umur, ?th, ?reg) ^ swrlb:greaterThanOrEqual(?umur, 4) -> hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_57_2F_MASA_KOPERASI_HABIS"), isDiskualifikasiBentukMasaPP55(?ev, true), WP_Terkena_Diskualifikasi_PP55(?wp)', "PP-2026-20 Pasal 57(2)f Koperasi >=4 tahun terdaftar")
    add("R_PP55_Kop_Layak", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "Koperasi") ^ hasTahunTerdaftarKoperasiPP55(?ev, ?reg) ^ swrlb:lessThanOrEqual(?reg, 0) ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:lessThanOrEqual(?th, ?end) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "MEMENUHI_PP55_PP20"), isDiskualifikasiBentukMasaPP55(?ev, false), memilikiFasilitas(?wp, Fasilitas_PP55_Final_0_5Pct)', "Koperasi layak PP55")
    add("R_PP55_Kop_UmurOk_Layak", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "Koperasi") ^ hasTahunTerdaftarKoperasiPP55(?ev, ?reg) ^ swrlb:greaterThan(?reg, 0) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:subtract(?umur, ?th, ?reg) ^ swrlb:lessThan(?umur, 4) ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ swrlb:lessThanOrEqual(?th, ?end) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "MEMENUHI_PP55_PP20"), isDiskualifikasiBentukMasaPP55(?ev, false), memilikiFasilitas(?wp, Fasilitas_PP55_Final_0_5Pct)', "Koperasi <4 tahun layak PP55")
    add("R_PP55_Kop_Transisi_2029", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "Koperasi") ^ hasTahunTerdaftarKoperasiPP55(?ev, ?reg) ^ swrlb:lessThanOrEqual(?reg, 0) ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThan(?th, ?end) ^ swrlb:lessThanOrEqual(?th, 2029) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "PASAL_II_PERALIHAN_KOPERASI_2029"), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Berhak_Transisi_PP55_2026(?wp)', "Pasal II Koperasi transisi s.d. 2029")
    add("R_PP55_Kop_Habis_2030Plus", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "Koperasi") ^ hasTahunTerdaftarKoperasiPP55(?ev, ?reg) ^ swrlb:lessThanOrEqual(?reg, 0) ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThan(?th, ?end) ^ swrlb:greaterThan(?th, 2029) -> hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_57_2F_MASA_KOPERASI_HABIS"), isDiskualifikasiBentukMasaPP55(?ev, true), WP_Terkena_Diskualifikasi_PP55(?wp)', "Koperasi >2029 habis")

    # 5) Bentuk Badan Lama (CV, Firma, PT_Biasa, Yayasan)
    for b_lama in ["CV", "Firma", "PT_Biasa", "Yayasan"]:
        add(f"R_PP55_{b_lama}_NoStart_2026Plus", f'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "{b_lama}") ^ hasilMasaPeralihanPP55Selesai(?ev, 0) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThanOrEqual(?th, 2026) -> hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_57_1_NON_SUBJEK_BUTUH_PERALIHAN"), isDiskualifikasiBentukMasaPP55(?ev, true), WP_Terkena_Diskualifikasi_PP55(?wp), memilikiKewajiban(?wp, Kewajiban_PP55_Diskualifikasi_PP20_2026)', f"Pasal 57(1) {b_lama} butuh tahun_mulai peralihan")
        add(f"R_PP55_{b_lama}_Pre2026", f'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "{b_lama}") ^ hasilMasaPeralihanPP55Selesai(?ev, 0) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:lessThan(?th, 2026) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "MEMENUHI_PP55_PP20"), isDiskualifikasiBentukMasaPP55(?ev, false), memilikiFasilitas(?wp, Fasilitas_PP55_Final_0_5Pct)', f"Pra-2026 {b_lama} PP 55")
        add(f"R_PP55_{b_lama}_PeralihanAktif", f'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "{b_lama}") ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ swrlb:greaterThan(?end, 0) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:lessThanOrEqual(?th, ?end) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "MASIH_MASA_PERALIHAN_PP55"), hasilTahunSelesaiPP55(?ev, ?end), isDiskualifikasiBentukMasaPP55(?ev, false), memilikiFasilitas(?wp, Fasilitas_PP55_Final_0_5Pct)', f"Masa peralihan aktif {b_lama}")
        add(f"R_PP55_{b_lama}_PeralihanHabis", f'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "{b_lama}") ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ swrlb:greaterThan(?end, 0) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThan(?th, ?end) -> hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "MASA_PERALIHAN_BERAKHIR"), hasilTahunSelesaiPP55(?ev, ?end), isDiskualifikasiBentukMasaPP55(?ev, true), WP_Terkena_Diskualifikasi_PP55(?wp)', f"Masa peralihan berakhir {b_lama}")

    # 6) OP & PT Perorangan (Pasal II 2025-2026 & Pasal 59 dihapus PP 20/2026)
    add("R_PP55_OP_NoLimit", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "OP") ^ hasilMasaPeralihanPP55Selesai(?ev, 9999) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "MEMENUHI_PP55_TANPA_BATAS_PASAL_59"), isDiskualifikasiBentukMasaPP55(?ev, false), memilikiFasilitas(?wp, Fasilitas_PP55_Final_0_5Pct)', "OP PP 20/2026 Pasal 59 dihapus")
    add("R_PP55_OP_WithinEnd", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "OP") ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ swrlb:lessThan(?end, 9999) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:lessThanOrEqual(?th, ?end) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "MEMENUHI_PP55_PP20"), hasilTahunSelesaiPP55(?ev, ?end), isDiskualifikasiBentukMasaPP55(?ev, false), memilikiFasilitas(?wp, Fasilitas_PP55_Final_0_5Pct)', "OP dalam jangka waktu")
    add("R_PP55_OP_PasalII", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "OP") ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ swrlb:greaterThanOrEqual(?end, 2024) ^ swrlb:lessThanOrEqual(?end, 2025) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThanOrEqual(?th, 2025) ^ swrlb:lessThanOrEqual(?th, 2026) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "PASAL_II_PERALIHAN_2025_2026"), hasilTahunSelesaiPP55(?ev, ?end), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Berhak_Transisi_PP55_2026(?wp), memilikiFasilitas(?wp, Fasilitas_PP55_Peralihan_OP_PP20_2026)', "PP-2026-20 Pasal II OP 2025-2026")
    add("R_PP55_OP_Pasal59_Verif", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "OP") ^ hasTahunMulaiPP55(?ev, ?m) ^ swrlb:greaterThan(?m, 0) ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThan(?th, ?end) ^ swrlb:greaterThan(?th, 2026) -> hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "PERLU_VERIFIKASI"), hasilPP55AlasanKode(?ev, "PASAL_59_DIHAPUS_PERLU_VERIFIKASI"), hasilTahunSelesaiPP55(?ev, ?end), isDiskualifikasiBentukMasaPP55(?ev, false)', "OP lewat batas lama >2026 perlu verifikasi")
    add("R_PP55_OP_OldUnder2027_Layak", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "OP") ^ hasTahunMulaiPP55(?ev, ?m) ^ swrlb:greaterThan(?m, 0) ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ swrlb:lessThan(?end, 2024) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThan(?th, ?end) ^ swrlb:lessThanOrEqual(?th, 2026) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "MEMENUHI_PP55_PP20"), hasilTahunSelesaiPP55(?ev, ?end), isDiskualifikasiBentukMasaPP55(?ev, false), memilikiFasilitas(?wp, Fasilitas_PP55_Final_0_5Pct)', "OP mulai lama <=2026 sesuai Pasal II/59")
    add("R_PP55_OP_ExplicitEndHabis", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "OP") ^ hasTahunMulaiPP55(?ev, 0) ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ swrlb:lessThan(?end, 2024) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThan(?th, ?end) -> hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "MASA_BERLAKU_HABIS"), hasilTahunSelesaiPP55(?ev, ?end), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Terkena_Diskualifikasi_PP55(?wp)', "Masa PP 55 OP eksplisit berakhir <2024")
    add("R_PP55_OP_ExplicitEndHabis27", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "OP") ^ hasTahunMulaiPP55(?ev, 0) ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ swrlb:lessThan(?end, 9999) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThan(?th, ?end) ^ swrlb:greaterThan(?th, 2026) -> hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "MASA_BERLAKU_HABIS"), hasilTahunSelesaiPP55(?ev, ?end), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Terkena_Diskualifikasi_PP55(?wp)', "Masa PP 55 OP eksplisit habis >=2027")

    add("R_PP55_PTP_NoLimit", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "PT_Perorangan") ^ hasilMasaPeralihanPP55Selesai(?ev, 9999) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "MEMENUHI_PP55_TANPA_BATAS_PASAL_59"), isDiskualifikasiBentukMasaPP55(?ev, false), memilikiFasilitas(?wp, Fasilitas_PP55_Final_0_5Pct)', "PT Perorangan PP 20/2026")
    add("R_PP55_PTP_WithinEnd", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "PT_Perorangan") ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ swrlb:lessThan(?end, 9999) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:lessThanOrEqual(?th, ?end) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "MEMENUHI_PP55_PP20"), hasilTahunSelesaiPP55(?ev, ?end), isDiskualifikasiBentukMasaPP55(?ev, false), memilikiFasilitas(?wp, Fasilitas_PP55_Final_0_5Pct)', "PT Perorangan dalam jangka waktu")
    add("R_PP55_PTP_PasalII", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "PT_Perorangan") ^ hasilMasaPeralihanPP55Selesai(?ev, 2025) ^ hasTahunPajakPP55(?ev, 2026) -> hasilPP55Eligible(?ev, true), hasilPP55StatusKode(?ev, "LAYAK"), hasilPP55AlasanKode(?ev, "PASAL_II_PERALIHAN_2025_2026"), hasilTahunSelesaiPP55(?ev, 2025), isDiskualifikasiBentukMasaPP55(?ev, false), WP_Berhak_Transisi_PP55_2026(?wp)', "Pasal II PT Perorangan 2026")
    add("R_PP55_PTP_Habis", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "PT_Perorangan") ^ hasilMasaPeralihanPP55Selesai(?ev, ?end) ^ swrlb:lessThan(?end, 9999) ^ swrlb:notEqual(?end, 2025) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThan(?th, ?end) -> hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "MASA_BERLAKU_HABIS"), hasilTahunSelesaiPP55(?ev, ?end), isDiskualifikasiBentukMasaPP55(?ev, true), WP_Terkena_Diskualifikasi_PP55(?wp)', "PT Perorangan habis")
    add("R_PP55_PTP_Habis27", 'WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ hasilPraLolosPP55(?ev, true) ^ hasJenisWPPP55(?ev, "PT_Perorangan") ^ hasilMasaPeralihanPP55Selesai(?ev, 2025) ^ hasTahunPajakPP55(?ev, ?th) ^ swrlb:greaterThan(?th, 2026) -> hasilPP55Eligible(?ev, false), hasilPP55StatusKode(?ev, "DISKUALIFIKASI"), hasilPP55AlasanKode(?ev, "MASA_BERLAKU_HABIS"), hasilTahunSelesaiPP55(?ev, 2025), isDiskualifikasiBentukMasaPP55(?ev, true), WP_Terkena_Diskualifikasi_PP55(?wp)', "PT Perorangan >2026 habis")

    # 7) Sinkronkan status diskualifikasi bentuk/masa PP 55 ke WP untuk RP-04
    add("R_PP55_SyncRP04", "WajibPajak(?wp) ^ hasEvaluasiPP55(?wp, ?ev) ^ isDiskualifikasiBentukMasaPP55(?ev, ?d) -> isBadanPP55DiskualifikasiWP(?wp, ?d)", "Sinkronisasi RP-04 dari EvaluasiPP55")


# =====================================================================
# MODUL 3: PPh Pemotongan/Pemungutan (22, 23, 26, 15, 4(2)) & Sektor Khusus
# =====================================================================

def add_rules_mod_pph_potput_khusus(target_onto, ns) -> None:
    add = lambda lbl, txt, c="": add_swrl_rule(target_onto, ns, lbl, txt, comment=c)

    # --- A. DL-safe Rules Lama PPh 23 & PPh Final 4(2) ---
    add("R_PPh23_Jasa", "PenerimaPPh23_NonBank_JasaSewa(?wp) -> dikenaiTarif(?wp, Tarif_PPh23_JasaSewa_2Pct)", "UU-1983-7#BT/23/1/c")
    add("R_PPh23_Modal", "PenerimaPPh23_NonBank_Modal(?wp) -> dikenaiTarif(?wp, Tarif_PPh23_Modal_15Pct)", "UU-1983-7#BT/23/1/a")
    add("R_PPh23_Bank", "WajibPajak(?wp) ^ isBankPenerimaPenghasilan(?wp, true) -> memilikiFasilitas(?wp, Fasilitas_Pengecualian_PPh23_Bank)", "UU-1983-7#BT/23/4")
    add("R_PPh23_NonNPWP", "WP_PPh23_TanpaNPWP(?wp) -> berisikoSanksi(?wp, Sanksi_PPh23_Kenaikan100Pct_NonNPWP)", "UU-1983-7#BT/23/1a")

    add("R_PPh4_2_Sewa", "WP_PenerimaSewaTanahBangunan(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_SewaTanahBangunan_10Pct), memilikiKewajiban(?wp, Kewajiban_PotongSetor_SewaTanahBangunan)", "PP-2017-34")
    add("R_PPh4_2_SewaPenginapan", "WP_Pengecualian_SewaPenginapan(?wp) -> memilikiFasilitas(?wp, Fasilitas_Pengecualian_SewaPenginapan_PP34)", "PP-2017-34#BT/2")
    add("R_PPh4_2_Deposito", "WP_PenerimaBungaDeposito(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_BungaDepositoTabungan_20Pct)", "PP-2000-131")
    add("R_PPh4_2_DHE_USD", "WP_PenerimaBungaDepositoDHE_USD(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_DepositoDHE_USD_Bertingkat)", "PMK-2018-212")
    add("R_PPh4_2_Dep_7_5Jt", "WP_Pengecualian_Deposito_Max7_5Jt(?wp) -> memilikiFasilitas(?wp, Fasilitas_Pengecualian_Deposito_Dibawah_7_5Jt)", "PMK-2018-212")
    add("R_PPh4_2_Dep_PTKP", "WP_Pengecualian_Deposito_DibawahPTKP(?wp) -> memilikiFasilitas(?wp, Fasilitas_Restitusi_BungaDeposito_DibawahPTKP)", "PMK-2018-212")

    add("R_Konst_Kecil", "WP_JasaKonstruksi_Kecil_SBU(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_Konstruksi_KecilSBU_1_75Pct)", "PP-2022-9")
    add("R_Konst_NonKecil", "WP_JasaKonstruksi_NonKecil_SBU(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_Konstruksi_NonKecilSBU_2_65Pct)", "PP-2022-9")
    add("R_Konst_TerintSBU", "WP_JasaKonstruksi_Terintegrasi_SBU(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_Konstruksi_TerintegrasiSBU_2_65Pct)", "PP-2022-9")
    add("R_Konst_TanpaSBU", "WP_JasaKonstruksi_TanpaSBU(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_Konstruksi_TanpaSBU_4Pct)", "PP-2022-9")
    add("R_Konst_TerintNoSBU", "WP_JasaKonstruksi_Terintegrasi_TanpaSBU(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_Konstruksi_TerintegrasiTanpaSBU_4Pct)", "PP-2022-9")
    add("R_Konst_KonsulSBU", "WP_JasaKonstruksi_Konsultansi_SBU(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_Konstruksi_KonsultansiSBU_3_5Pct)", "PP-2022-9")
    add("R_Konst_KonsulNoSBU", "WP_JasaKonstruksi_Konsultansi_TanpaSBU(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_Konstruksi_KonsultansiTanpaSBU_6Pct)", "PP-2022-9")
    add("R_Konst_Catat", "WP_PenyediaJasaKonstruksi(?wp) -> memilikiKewajiban(?wp, Kewajiban_PencatatanTerpisah_JasaKonstruksi)", "PP-2008-51#BT/8")

    add("R_Pengalihan_Umum", "WP_Pengalihan_Umum_2_5Pct(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_PengalihanTanahBangunan_2_5Pct), memilikiKewajiban(?wp, Kewajiban_SetorSSP_ValidasiKPP_SebelumAkta)", "PP-2016-34#BT/2/1")
    add("R_Pengalihan_RSS", "WP_Pengalihan_RumahSederhana_1Pct(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_PengalihanRumahSederhana_1Pct), memilikiKewajiban(?wp, Kewajiban_SetorSSP_ValidasiKPP_SebelumAkta)", "PP-2016-34#BT/2/1")
    add("R_Pengalihan_Pem", "WP_Pengalihan_Pemerintah_0Pct(?wp) -> dikenaiTarif(?wp, Tarif_PPhFinal_PengalihanKepadaPemerintah_0Pct)", "PP-2016-34#BT/2/1")
    add("R_Pengalihan_60Jt", "WP_Pengecualian_Pengalihan_OP_Dibawah60Jt(?wp) -> memilikiFasilitas(?wp, Fasilitas_Pengecualian_Pengalihan_OP_Dibawah60Jt_PTKP)", "PP-2016-34#BT/6")

    # --- B. Multiplier Non-NPWP (untuk PPh 22 & PPh 23) vs Default 1.0 ---
    add("R_Potput_HasNPWP", "TransaksiPemotonganPPh(?t) ^ isPenerimaTanpaNPWP(?t, false) -> hasPengaliNonNPWP(?t, 1.0)", "Pemegang NPWP")
    add("R_Potput_NoNPWP_2x", "TransaksiPPh22(?t) ^ isPenerimaTanpaNPWP(?t, true) -> hasPengaliNonNPWP(?t, 2.0)", "Pasal 22(3) non-NPWP +100%")
    add("R_Potput23_NoNPWP_2x", "TransaksiPPh23(?t) ^ isPenerimaTanpaNPWP(?t, true) -> hasPengaliNonNPWP(?t, 2.0)", "Pasal 23(1a) non-NPWP +100%")
    add("R_PotputOther_1x", "TransaksiPPh26(?t) -> hasPengaliNonNPWP(?t, 1.0)", "PPh 26 tanpa pengali NPWP")
    add("R_Potput15_1x", "TransaksiPPh15(?t) -> hasPengaliNonNPWP(?t, 1.0)", "PPh 15 tanpa pengali NPWP")
    add("R_Potput42_1x", "TransaksiPPhFinal4_2(?t) -> hasPengaliNonNPWP(?t, 1.0)", "PPh Final 4(2) tanpa pengali NPWP")

    # --- C. Tarif PPh Pasal 22 ---
    for code, rate, doc in [
        ("IMPOR_API", 2.5, "PMK 41/2022 Impor API"),
        ("IMPOR_NON_API", 7.5, "PMK 41/2022 Impor Non-API"),
        ("IMPOR_TERTENTU_10", 10.0, "PMK 41/2022 Impor Tertentu"),
        ("BENDAHARA", 1.5, "PMK 59/2022 Bendahara/Instansi Pemerintah"),
        ("INDUSTRI_SEMEN", 0.25, "PMK 34/2017 Semen"),
        ("INDUSTRI_BAJA", 0.30, "PMK 34/2017 Baja"),
        ("INDUSTRI_OTOMOTIF", 0.45, "PMK 34/2017 Otomotif"),
        ("BBM_SPBU_PERTAMINA", 0.25, "PMK 34/2017 BBM SPBU Pertamina"),
        ("BBM_NON_SPBU", 0.30, "PMK 34/2017 BBM Non-SPBU"),
        ("EMAS_BATANGAN_PRODUSEN", 0.25, "PMK 48/2023 Emas Batangan"),
        ("BATUBARA_MINERAL_EKSPOR", 1.5, "PMK 81/2024 Ekspor Mineral/Batubara"),
        ("BARANG_SANGAT_MEWAH", 5.0, "PMK 92/2019 Barang Sangat Mewah"),
    ]:
        add(f"R_PPh22_Rate_{code}", f'TransaksiPPh22(?t) ^ hasJenisObjekPotput(?t, "{code}") -> hasTarifPotputPersen(?t, {rate})', doc)

    # --- D. Tarif PPh Pasal 23 ---
    for code, rate, doc in [
        ("JASA_TEKNIK_MANAJEMEN_LAIN", 2.0, "Pasal 23(1)c jasa 2%"),
        ("SEWA_HARTA_NON_TANAH", 2.0, "Pasal 23(1)c sewa harta 2%"),
        ("DIVIDEN_WP_NON_BEBAS", 15.0, "Pasal 23(1)a dividen 15%"),
        ("BUNGA_NON_BANK", 15.0, "Pasal 23(1)a bunga 15%"),
        ("ROYALTI", 15.0, "Pasal 23(1)a royalti 15%"),
        ("HADIAH_PENGHARGAAN", 15.0, "Pasal 23(1)a hadiah 15%"),
        ("DIVIDEN_DN_BEBAS_PASAL_4_3_F", 0.0, "Pasal 4(3)f UU HPP dividen DN bebas"),
        ("BUNGA_BANK_PENGECUALIAN", 0.0, "Pasal 23(4) dikecualikan untuk bank"),
    ]:
        add(f"R_PPh23_Rate_{code}", f'TransaksiPPh23(?t) ^ hasJenisObjekPotput(?t, "{code}") -> hasTarifPotputPersen(?t, {rate})', doc)

    # --- E. Tarif PPh Pasal 26 (20% Umum / P3B Treaty DGT / Perkiraan Neto) ---
    add("R_PPh26_Statutori20", "TransaksiPPh26(?t) ^ isMemilikiSKD_DGT(?t, false) ^ hasJenisObjekPotput(?t, \"UMUM_20\") -> hasTarifPotputPersen(?t, 20.0)", "Pasal 26(1) tarif umum 20%")
    add("R_PPh26_PremiAsuransi10", "TransaksiPPh26(?t) ^ isMemilikiSKD_DGT(?t, false) ^ hasJenisObjekPotput(?t, \"PREMI_ASURANSI_LN\") -> hasTarifPotputPersen(?t, 10.0)", "Pasal 26(2) 20% x 50% neto")
    add("R_PPh26_Reasuransi2", "TransaksiPPh26(?t) ^ isMemilikiSKD_DGT(?t, false) ^ hasJenisObjekPotput(?t, \"PREMI_REASURANSI_LN\") -> hasTarifPotputPersen(?t, 2.0)", "Pasal 26(2) 20% x 10% neto")
    add("R_PPh26_SahamHarta5", "TransaksiPPh26(?t) ^ isMemilikiSKD_DGT(?t, false) ^ hasJenisObjekPotput(?t, \"PENJUALAN_SAHAM_HARTA_LN\") -> hasTarifPotputPersen(?t, 5.0)", "Pasal 26(2) 20% x 25% neto")
    add("R_PPh26_P3B_Treaty", "TransaksiPPh26(?t) ^ isMemilikiSKD_DGT(?t, true) ^ hasTarifP3BInput(?t, ?r) -> hasTarifPotputPersen(?t, ?r)", "PMK-2025-112 / P3B dengan DGT valid")

    # --- F. Tarif PPh Pasal 15 (Norma Penghitungan Khusus) ---
    for code, rate, doc in [
        ("PELAYARAN_DN", 1.2, "KMK 416/1996 Pelayaran DN 1.2%"),
        ("PENERBANGAN_DN", 1.8, "KMK 475/1996 Penerbangan DN 1.8%"),
        ("PELAYARAN_PENERBANGAN_LN", 2.64, "KMK 417/1996 Pelayaran/Penerbangan LN 2.64%"),
        ("KANTOR_PERWAKILAN_DAGANG", 0.44, "KMK 634/1994 KPDLN 0.44%"),
        ("MAKLON_INTERNASIONAL_MAINAN", 2.1, "KMK 543/2002 Maklon Mainan 2.1%"),
    ]:
        add(f"R_PPh15_Rate_{code}", f'TransaksiPPh15(?t) ^ hasJenisObjekPotput(?t, "{code}") -> hasTarifPotputPersen(?t, {rate})', doc)

    # --- G. Tarif PPh Final Pasal 4(2) & Sektor Khusus Lengkap ---
    for code, rate, doc in [
        ("SEWA_TANAH_BANGUNAN", 10.0, "PP-2017-34 sewa 10%"),
        ("SEWA_PENGINAPAN_DIKECUALIKAN", 0.0, "PP-2017-34 penginapan bukan 4(2)"),
        ("PENGALIHAN_UMUM", 2.5, "PP-2016-34 umum 2.5%"),
        ("PENGALIHAN_RSS", 1.0, "PP-2016-34 RSS/Rusun 1%"),
        ("PENGALIHAN_PEMERINTAH_HIBAH", 0.0, "PP-2016-34 0%"),
        ("PENGALIHAN_DIBAWAH60JT_PTKP", 0.0, "PP-2016-34 Pasal 6 OP <60jt di bawah PTKP 0%"),
        ("DEPOSITO_DIBAWAH_PTKP", 0.0, "PMK-2018-212 OP di bawah PTKP restitusi/0%"),
        ("KONSTRUKSI_KECIL_SBU", 1.75, "PP-2022-9 kecil SBU 1.75%"),
        ("KONSTRUKSI_NONKECIL_SBU", 2.65, "PP-2022-9 menengah/besar SBU 2.65%"),
        ("KONSTRUKSI_TANPA_SBU", 4.0, "PP-2022-9 tanpa SBU 4%"),
        ("KONSTRUKSI_TERINTEGRASI_SBU", 2.65, "PP-2022-9 terintegrasi SBU 2.65%"),
        ("KONSTRUKSI_TERINTEGRASI_TANPA_SBU", 4.0, "PP-2022-9 terintegrasi tanpa SBU 4%"),
        ("KONSTRUKSI_KONSULTANSI_SBU", 3.5, "PP-2022-9 konsultansi SBU 3.5%"),
        ("KONSTRUKSI_KONSULTANSI_TANPA_SBU", 6.0, "PP-2022-9 konsultansi tanpa SBU 6%"),
        ("DHE_USD_1BLN", 10.0, "PMK-2018-212 DHE USD 1 bln 10%"),
        ("DHE_USD_3BLN", 7.5, "PMK-2018-212 DHE USD 3 bln 7.5%"),
        ("DHE_USD_6BLN", 2.5, "PMK-2018-212 DHE USD 6 bln 2.5%"),
        ("DHE_USD_GT6BLN", 0.0, "PMK-2018-212 DHE USD >6 bln 0%"),
        ("DHE_IDR_1BLN", 7.5, "PMK-2018-212 DHE IDR 1 bln 7.5%"),
        ("DHE_IDR_3BLN", 5.0, "PMK-2018-212 DHE IDR 3 bln 5%"),
        ("DHE_IDR_GE6BLN", 0.0, "PMK-2018-212 DHE IDR >=6 bln 0%"),
        ("DHE_SDA_PP22_1BLN", 10.0, "PP-2024-22 DHE SDA 1 bln"),
        ("DHE_SDA_PP22_3BLN", 7.5, "PP-2024-22 DHE SDA 3 bln"),
        ("DHE_SDA_PP22_6BLN", 2.5, "PP-2024-22 DHE SDA 6 bln"),
        ("DHE_SDA_PP22_GT6BLN", 0.0, "PP-2024-22 DHE SDA >6 bln 0%"),
        ("OBLIGASI_BUNGA_PP91", 10.0, "PP-2021-91 bunga obligasi 10%"),
        ("SAHAM_BURSA_BIASA", 0.1, "PP-1994-41 & PMK-2024-81 saham bursa 0.1%"),
        ("SAHAM_BURSA_PENDIRI_IPO", 0.6, "PP-1994-41 saham pendiri 0.1% + 0.5%"),
        ("SAHAM_PENDIRI_TAMBAHAN", 0.5, "PP-1994-41 tambahan saham pendiri 0.5%"),
        ("HADIAH_UNDIAN", 25.0, "PP-2000-132 hadiah undian 25%"),
        ("KRIPTO_PMK50_DN", 0.21, "PMK-2025-50 aset kripto dalam negeri 0.21%"),
        ("KRIPTO_PMK50_LN", 1.0, "PMK-2025-50 aset kripto luar negeri 1%"),
        ("FINTECH_P2P_DN", 15.0, "PMK-2022-69 P2P bunga WPDN 15%"),
        ("FINTECH_P2P_LN", 20.0, "PMK-2022-69 P2P bunga WPLN 20%"),
        ("MIGAS_PI_EKSPLORASI", 5.0, "PP-2021-93 PI eksplorasi 5%"),
        ("MIGAS_PI_EKSPLOITASI", 7.0, "PP-2021-93 PI eksploitasi 7%"),
    ]:
        add(f"R_PPh4_2_Rate_{code}", f'TransaksiPPhFinal4_2(?t) ^ hasJenisObjekPotput(?t, "{code}") -> hasTarifPotputPersen(?t, {rate})', doc)

    # Aturan khusus berambang untuk Deposito Umum (>7.5jt) & Simpanan Koperasi (>240rb/bln)
    add("R_Dep_Umum_Bebas", 'TransaksiPPhFinal4_2(?t) ^ hasJenisObjekPotput(?t, "DEPOSITO_UMUM") ^ hasPokokDepositoTrans(?t, ?pk) ^ swrlb:lessThanOrEqual(?pk, 7500000.0) -> hasTarifPotputPersen(?t, 0.0)', "PP-2000-131 deposito <=7.5jt 0%")
    add("R_Dep_Umum_20", 'TransaksiPPhFinal4_2(?t) ^ hasJenisObjekPotput(?t, "DEPOSITO_UMUM") ^ hasPokokDepositoTrans(?t, ?pk) ^ swrlb:greaterThan(?pk, 7500000.0) -> hasTarifPotputPersen(?t, 20.0)', "PP-2000-131 deposito >7.5jt 20%")
    add("R_Kop_Simp_Bebas", 'TransaksiPPhFinal4_2(?t) ^ hasJenisObjekPotput(?t, "SIMPANAN_KOPERASI_OP") ^ hasBrutoPotput(?t, ?b) ^ swrlb:lessThanOrEqual(?b, 240000.0) -> hasTarifPotputPersen(?t, 0.0)', "PP-2009-15 <=240rb 0%")
    add("R_Kop_Simp_10", 'TransaksiPPhFinal4_2(?t) ^ hasJenisObjekPotput(?t, "SIMPANAN_KOPERASI_OP") ^ hasBrutoPotput(?t, ?b) ^ swrlb:greaterThan(?b, 240000.0) -> hasTarifPotputPersen(?t, 10.0)', "PP-2009-15 >240rb 10%")

    # --- H. Formula Nominal PPh Potput per Transaksi + Linked-List Rollup ---
    add("R_Potput_CalcTax", "TransaksiPemotonganPPh(?t) ^ hasBrutoPotput(?t, ?b) ^ hasTarifPotputPersen(?t, ?r) ^ hasPengaliNonNPWP(?t, ?mult) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?base, ?b, ?rf) ^ swrlb:multiply(?tax, ?base, ?mult) -> hasilPPhPotput(?t, ?tax)", "PPh Potput = bruto * (tarif/100) * pengali_NPWP")
    add("R_Potput_Akum_Pertama", "TransaksiPemotonganPPh(?t) ^ isPotputPertama(?t, true) ^ hasilPPhPotput(?t, ?v) -> akumPPhPotput(?t, ?v)", "Linked-list potput head")
    add("R_Potput_Akum_Berikutnya", "TransaksiPemotonganPPh(?t1) ^ TransaksiPemotonganPPh(?t2) ^ urutanPotputBerikutnya(?t1, ?t2) ^ akumPPhPotput(?t1, ?a1) ^ hasilPPhPotput(?t2, ?v2) ^ swrlb:add(?sum, ?a1, ?v2) -> akumPPhPotput(?t2, ?sum)", "Linked-list potput step")
    add("R_Potput_Akum_Terakhir", "WajibPajak(?wp) ^ hasTransaksiPotput(?wp, ?t) ^ isPotputTerakhir(?t, true) ^ akumPPhPotput(?t, ?tot) -> hasilTotalPPhPotput(?wp, ?tot)", "Total PPh Potput WP")


# =====================================================================
# MODUL 4: PPN Lengkap (12% Mewah, Nilai Lain 11/12, Ekspor, KMS, Besaran Tertentu, KBL DTP, PK-PM) & PPnBM
# =====================================================================

def add_rules_mod_ppn_ppnbm(target_onto, ns) -> None:
    add = lambda lbl, txt, c="": add_swrl_rule(target_onto, ns, lbl, txt, comment=c)

    # DL-safe aturan lama
    add("R_PKP_Wajib", "PengusahaKenaPajak(?wp) -> memilikiKewajiban(?wp, Kewajiban_DaftarPKP_PungutPPN)", "PMK-2013-197")
    add("R_PPN_12_WP", "PengusahaKenaPajak(?wp) ^ isPenyerahanBKP_Mewah(?wp, true) -> dikenaiTarif(?wp, Tarif_PPN_12Pct)", "PMK-2024-131#BT/2")
    add("R_PPN_11_WP", "PengusahaKenaPajak(?wp) ^ isPenyerahanNonMewahPPN(?wp, true) -> dikenaiTarif(?wp, Tarif_PPN_Efektif_11Pct)", "PMK-2024-131#BT/3")
    add("R_PPN_Strategis_WP", "PengusahaKenaPajak(?wp) ^ isPenyerahanBKPStrategis(?wp, true) -> memilikiFasilitas(?wp, Fasilitas_PPN_Dibebaskan_Strategis)", "PP-2022-49#BT/6")

    # 1. Penyerahan Mewah: PPN = 12% * Harga Jual; + PPnBM (15%-75% atau tarif input)
    add("R_PPN_Mewah_PK", "PenyerahanMewah(?t) ^ hasHargaJualPPN(?t, ?hj) ^ swrlb:multiply(?pk, ?hj, 0.12) -> hasilDPP_PPN(?t, ?hj), hasilPPNKeluaranTrans(?t, ?pk), hasilPMKreditableTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "PMK-2024-131 PPN Mewah 12%")
    add("R_PPnBM_Calc", "WajibPajak(?wp) ^ hasTransaksiPPN(?wp, ?t) ^ PenyerahanMewah(?t) ^ hasHargaJualPPN(?t, ?hj) ^ hasTarifPPnBMPersen(?t, ?r) ^ swrlb:greaterThan(?r, 0.0) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?bm, ?hj, ?rf) -> hasilPPnBMTrans(?t, ?bm), WP_Kena_PPnBM(?wp)", "UU PPN Pasal 8 & PP 73/2019 PPnBM")
    add("R_PPnBM_Zero_Mewah", "PenyerahanMewah(?t) ^ hasTarifPPnBMPersen(?t, 0.0) -> hasilPPnBMTrans(?t, 0.0)", "Tanpa tarif PPnBM tambahan")

    # 2. Penyerahan Non-Mewah & PMSE Digital: DPP = (11/12)*Harga Jual, PPN = 12%*DPP (= 11%)
    add("R_PPN_Lokal_PK", "PenyerahanLokal(?t) ^ hasHargaJualPPN(?t, ?hj) ^ swrlb:divide(?ratio, 11.0, 12.0) ^ swrlb:multiply(?dpp, ?hj, ?ratio) ^ swrlb:multiply(?pk, ?dpp, 0.12) -> hasilDPP_PPN(?t, ?dpp), hasilPPNKeluaranTrans(?t, ?pk), hasilPMKreditableTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "PMK-2024-131#BT/3 DPP Nilai Lain 11/12")
    add("R_PPN_PMSE_PK", "TransaksiPMSEDigital(?t) ^ hasHargaJualPPN(?t, ?hj) ^ swrlb:divide(?ratio, 11.0, 12.0) ^ swrlb:multiply(?dpp, ?hj, ?ratio) ^ swrlb:multiply(?pk, ?dpp, 0.12) -> hasilDPP_PPN(?t, ?dpp), hasilPPNKeluaranTrans(?t, ?pk), hasilPMKreditableTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "PMK-2025-37 / PMSE Pihak Lain")

    # 3. Ekspor 0%
    add("R_PPN_Ekspor_PK", "EksporBKPJKP(?t) ^ hasHargaJualPPN(?t, ?hj) -> hasilDPP_PPN(?t, ?hj), hasilPPNKeluaranTrans(?t, 0.0), hasilPMKreditableTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "UU-1983-8#BT/8 ekspor 0%")

    # 4. KMS: DPP = 20% * (11/12) * Biaya, PPN = 12% * DPP (= 2.2%)
    add("R_PPN_KMS_PK", "KegiatanMembangunSendiri(?t) ^ hasHargaJualPPN(?t, ?biaya) ^ swrlb:multiply(?k20, ?biaya, 0.20) ^ swrlb:divide(?ratio, 11.0, 12.0) ^ swrlb:multiply(?dpp, ?k20, ?ratio) ^ swrlb:multiply(?pk, ?dpp, 0.12) -> hasilDPP_PPN(?t, ?dpp), hasilPPNKeluaranTrans(?t, ?pk), hasilPMKreditableTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "PMK-2024-81#BT/324 KMS 20% x 11%")

    # 5. Besaran Tertentu (misal 1.1% pengiriman/agen asuransi; PM non-kreditable)
    add("R_PPN_BesaranTertentu_PK", "TransaksiBesaranTertentu(?t) ^ hasHargaJualPPN(?t, ?hj) ^ hasTarifBesaranTertentuPersen(?t, ?r) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?pk, ?hj, ?rf) -> hasilDPP_PPN(?t, ?hj), hasilPPNKeluaranTrans(?t, ?pk), hasilPMKreditableTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "PMK-2022-71 / PMK-2025-11 Besaran Tertentu")

    # 6. KBL DTP (Kendaraan Bermotor Listrik DTP: total PPN 11%, DTP 10% [atau 5% bus TKDN 20-40%], dibayar pembeli = 11% - DTP)
    add("R_PPN_KBL_DTP", "TransaksiKBLDTP(?t) ^ hasHargaJualPPN(?t, ?hj) ^ hasTarifPPNDTPPersen(?t, ?dtp) ^ swrlb:divide(?dtpf, ?dtp, 100.0) ^ swrlb:multiply(?nilDTP, ?hj, ?dtpf) ^ swrlb:subtract(?sisaPct, 11.0, ?dtp) ^ swrlb:divide(?sf, ?sisaPct, 100.0) ^ swrlb:multiply(?pk, ?hj, ?sf) -> hasilDPP_PPN(?t, ?hj), hasilPPNDTPTrans(?t, ?nilDTP), hasilPPNKeluaranTrans(?t, ?pk), hasilPMKreditableTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0)", "PMK-2024-8 PPN DTP KBL")

    # 7. Perolehan BKP/JKP -> Pajak Masukan (PM) Dapat Dikreditkan vs Tidak
    add("R_PPN_PM_Kreditable", "PerolehanBKPJKP(?t) ^ hasNilaiPPNMasukanInput(?t, ?pm) ^ isFakturPajakLengkap(?t, true) ^ isBerhubungan3M(?t, true) ^ isBukanKendaraanDibatasi(?t, true) ^ hasUsiaFakturBulan(?t, ?ub) ^ swrlb:lessThanOrEqual(?ub, 3) ^ isBukanSkemaBesaranTertentu(?t, true) -> hasilPMKreditableTrans(?t, ?pm), hasilPMNonKreditableTrans(?t, 0.0), hasilPPNKeluaranTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "Pasal 9(2)&(9) UU PPN PM kreditable")
    add("R_PPN_PM_NonKred_Faktur", "PerolehanBKPJKP(?t) ^ hasNilaiPPNMasukanInput(?t, ?pm) ^ isFakturPajakLengkap(?t, false) -> hasilPMKreditableTrans(?t, 0.0), hasilPMNonKreditableTrans(?t, ?pm), hasilPPNKeluaranTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "Faktur pajak tidak lengkap / cacat")
    add("R_PPN_PM_NonKred_3M", "PerolehanBKPJKP(?t) ^ hasNilaiPPNMasukanInput(?t, ?pm) ^ isFakturPajakLengkap(?t, true) ^ isBerhubungan3M(?t, false) -> hasilPMKreditableTrans(?t, 0.0), hasilPMNonKreditableTrans(?t, ?pm), hasilPPNKeluaranTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "Pasal 9(8)b tidak terkait usaha")
    add("R_PPN_PM_NonKred_Sedan", "PerolehanBKPJKP(?t) ^ hasNilaiPPNMasukanInput(?t, ?pm) ^ isFakturPajakLengkap(?t, true) ^ isBerhubungan3M(?t, true) ^ isBukanKendaraanDibatasi(?t, false) -> hasilPMKreditableTrans(?t, 0.0), hasilPMNonKreditableTrans(?t, ?pm), hasilPPNKeluaranTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "Pasal 9(8)c sedan/station wagon")
    add("R_PPN_PM_NonKred_Expired", "PerolehanBKPJKP(?t) ^ hasNilaiPPNMasukanInput(?t, ?pm) ^ isFakturPajakLengkap(?t, true) ^ isBerhubungan3M(?t, true) ^ isBukanKendaraanDibatasi(?t, true) ^ hasUsiaFakturBulan(?t, ?ub) ^ swrlb:greaterThan(?ub, 3) -> hasilPMKreditableTrans(?t, 0.0), hasilPMNonKreditableTrans(?t, ?pm), hasilPPNKeluaranTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "Pasal 9(9) lewat 3 masa pajak")
    add("R_PPN_PM_NonKred_Besaran", "PerolehanBKPJKP(?t) ^ hasNilaiPPNMasukanInput(?t, ?pm) ^ isFakturPajakLengkap(?t, true) ^ isBerhubungan3M(?t, true) ^ isBukanKendaraanDibatasi(?t, true) ^ hasUsiaFakturBulan(?t, ?ub) ^ swrlb:lessThanOrEqual(?ub, 3) ^ isBukanSkemaBesaranTertentu(?t, false) -> hasilPMKreditableTrans(?t, 0.0), hasilPMNonKreditableTrans(?t, ?pm), hasilPPNKeluaranTrans(?t, 0.0), hasilPPnBMTrans(?t, 0.0), hasilPPNDTPTrans(?t, 0.0)", "PMK 71/2022 PM tidak dapat dikreditkan")

    # 8. Linked-List Rollup PK, PM, PPnBM & Netting (PK - PM)
    add("R_PPN_Akum_Pertama", "TransaksiPPN(?t) ^ isTransaksiPPNPertama(?t, true) ^ hasilPPNKeluaranTrans(?t, ?pk) ^ hasilPMKreditableTrans(?t, ?pm) ^ hasilPPnBMTrans(?t, ?bm) -> akumPK_PPN(?t, ?pk), akumPM_PPN(?t, ?pm), akumPPnBM(?t, ?bm)", "Linked-list PPN head")
    add("R_PPN_Akum_Berikutnya", "TransaksiPPN(?t1) ^ TransaksiPPN(?t2) ^ urutanTransaksiPPNBerikutnya(?t1, ?t2) ^ akumPK_PPN(?t1, ?apk1) ^ akumPM_PPN(?t1, ?apm1) ^ akumPPnBM(?t1, ?abm1) ^ hasilPPNKeluaranTrans(?t2, ?pk2) ^ hasilPMKreditableTrans(?t2, ?pm2) ^ hasilPPnBMTrans(?t2, ?bm2) ^ swrlb:add(?spk, ?apk1, ?pk2) ^ swrlb:add(?spm, ?apm1, ?pm2) ^ swrlb:add(?sbm, ?abm1, ?bm2) -> akumPK_PPN(?t2, ?spk), akumPM_PPN(?t2, ?spm), akumPPnBM(?t2, ?sbm)", "Linked-list PPN step")
    add("R_PPN_Akum_Terakhir", "WajibPajak(?wp) ^ hasTransaksiPPN(?wp, ?t) ^ isTransaksiPPNTerakhir(?t, true) ^ akumPK_PPN(?t, ?totpk) ^ akumPM_PPN(?t, ?totpm) ^ akumPPnBM(?t, ?totbm) -> hasilTotalPPNKeluaran(?wp, ?totpk), hasilTotalPPNMasukanKreditable(?wp, ?totpm), hasilTotalPPnBM(?wp, ?totbm)", "Total PK, PM, PPnBM WP")

    add("R_PPN_Net_KurangBayar", "WajibPajak(?wp) ^ hasilTotalPPNKeluaran(?wp, ?pk) ^ hasilTotalPPNMasukanKreditable(?wp, ?pm) ^ swrlb:greaterThanOrEqual(?pk, ?pm) ^ swrlb:subtract(?kb, ?pk, ?pm) -> hasilPPNKurangBayar(?wp, ?kb), hasilPPNLebihBayar(?wp, 0.0), WP_Berstatus_KurangBayar_PPN(?wp)", "PK >= PM kurang bayar PPN")
    add("R_PPN_Net_LebihBayar", "WajibPajak(?wp) ^ hasilTotalPPNKeluaran(?wp, ?pk) ^ hasilTotalPPNMasukanKreditable(?wp, ?pm) ^ swrlb:lessThan(?pk, ?pm) ^ swrlb:subtract(?lb, ?pm, ?pk) -> hasilPPNKurangBayar(?wp, 0.0), hasilPPNLebihBayar(?wp, ?lb), WP_Berstatus_LebihBayar_PPN(?wp)", "PK < PM lebih bayar PPN")


# =====================================================================
# MODUL 5: PBB Pusat (PBB-P3L) & Pajak Daerah HKPD Lengkap (390 Pemda)
# =====================================================================

def add_rules_mod_pbb_pusat_daerah(target_onto, ns) -> None:
    add = lambda lbl, txt, c="": add_swrl_rule(target_onto, ns, lbl, txt, comment=c)

    # --- A. DL-safe Rules Lama Wilayah, PBB, PKB, PBJT ---
    add("R_PBB_DKI", "WP_Wilayah_DKI(?wp) ^ isMemilikiObjekPBB(?wp, true) -> memilikiKewajiban(?wp, Kewajiban_LaporPBB), dikenaiTarif(?wp, Tarif_PBB_DKI_0_5Pct)", "PERDA-DKI")
    add("R_PBB_Semarang", "WP_Wilayah_Semarang(?wp) ^ isMemilikiObjekPBB(?wp, true) -> memilikiKewajiban(?wp, Kewajiban_LaporPBB), dikenaiTarif(?wp, Tarif_PBB_Semarang_0_3Pct)", "PERDA-Semarang")
    add("R_PBB_NonDKI", "WP_Wilayah_Nasional_NonDKI(?wp) ^ isMemilikiObjekPBB(?wp, true) -> memilikiKewajiban(?wp, Kewajiban_LaporPBB)", "UU-2022-1")
    for lvl, pct in [(1, "0_05Pct"), (2, "0_10Pct"), (3, "0_15Pct"), (4, "0_20Pct"), (5, "0_25Pct"), (6, "0_30Pct")]:
        add(f"R_PBB_Sby_L{lvl}", f"WP_PBB_Surabaya_L{lvl}(?wp) -> memilikiKewajiban(?wp, Kewajiban_LaporPBB), dikenaiTarif(?wp, Tarif_PBB_Surabaya_L{lvl}_{pct})", f"PERDA Surabaya L{lvl}")

    add("R_PKB_Badan_DKI", "Badan_PemilikKendaraanDKI(?wp) -> dikenaiTarif(?wp, Tarif_PKB_DKI_Badan_2Pct)", "PERDA DKI PKB Badan")
    for ke, suffix in [("Ke1", "Ke1_2Pct"), ("Ke2", "Ke2_3Pct"), ("Ke3", "Ke3_4Pct"), ("Ke4", "Ke4_5Pct"), ("Ke5Plus", "Ke5Plus_6Pct")]:
        add(f"R_PKB_DKI_{ke}", f"OP_Kendaraan{ke}_DKI(?wp) -> dikenaiTarif(?wp, Tarif_PKB_DKI_{suffix})", "PERDA DKI PKB progresif")
    add("R_PKB_Badan_Jabar", "Badan_PemilikKendaraanJabar(?wp) -> dikenaiTarif(?wp, Tarif_PKB_Jabar_Badan_NonProgresif), memilikiKewajiban(?wp, Kewajiban_Opsen_PKB_66Pct)", "PERDA Jabar")
    for ke, suffix in [("Ke1", "Ke1_1_12Pct"), ("Ke2", "Ke2_1_62Pct"), ("Ke3", "Ke3_2_12Pct"), ("Ke4", "Ke4_2_62Pct"), ("Ke5Plus", "Ke5Plus_3_12Pct")]:
        add(f"R_PKB_Jabar_{ke}", f"OP_Kendaraan{ke}_Jabar(?wp) -> dikenaiTarif(?wp, Tarif_PKB_Jabar_{suffix}), memilikiKewajiban(?wp, Kewajiban_Opsen_PKB_66Pct)", "PERDA Jabar progresif + Opsen")
    add("R_PKB_Bali_200", "OP_Kendaraan_Bali_Max200cc(?wp) -> dikenaiTarif(?wp, Tarif_PKB_Bali_Max200cc_1_055Pct), memilikiKewajiban(?wp, Kewajiban_Opsen_PKB_66Pct)", "PERDA Bali <=200cc")
    add("R_PKB_Bali_Over", "OP_Kendaraan_Bali_Over200cc(?wp) -> dikenaiTarif(?wp, Tarif_PKB_Bali_Over200cc_1_2Pct), memilikiKewajiban(?wp, Kewajiban_Opsen_PKB_66Pct)", "PERDA Bali >200cc")
    add("R_PKB_NonDKI_Opsen", "WP_Wilayah_NonDKI_Kendaraan(?wp) -> memilikiKewajiban(?wp, Kewajiban_Opsen_PKB_66Pct)", "UU-2022-1 Opsen PKB")

    add("R_Spa_MK_Bebas", "WajibPajak(?wp) ^ isUsahaSpaKesehatanTradisional(?wp, true) -> memilikiFasilitas(?wp, Fasilitas_Pengecualian_SpaKesehatanTradisional_MK)", "MK 19/PUU-XXII/2025")
    add("R_PBJT_DKI_40", "WP_Wilayah_DKI(?wp) ^ isUsahaHiburanSpaUmum(?wp, true) -> dikenaiTarif(?wp, Tarif_PBJT_Hiburan_DKI_40Pct)", "PERDA DKI Hiburan 40%")
    add("R_PBJT_Sby_50", "WP_Wilayah_Surabaya(?wp) ^ isUsahaHiburanSpaUmum(?wp, true) -> dikenaiTarif(?wp, Tarif_PBJT_Hiburan_Surabaya_50Pct)", "PERDA Surabaya Hiburan 50%")

    # --- B. PBB Pusat (PBB-P3L: Perkebunan, Perhutanan, Pertambangan, Sektor Lainnya) ---
    add("R_PBBP3L_NJOPTKP_Def", "ObjekPBB_P3L(?o) ^ isPakaiNJOPTKPDefault(?o, true) -> hasNJOPTKPPBBEfektif(?o, 8000000.0)", "PMK-2019-186 NJOPTKP P3L Rp8jt")
    add("R_PBBP3L_NJOPTKP_In", "ObjekPBB_P3L(?o) ^ isPakaiNJOPTKPDefault(?o, false) ^ hasNJOPTKPObjekInput(?o, ?n) -> hasNJOPTKPPBBEfektif(?o, ?n)", "NJOPTKP P3L khusus")
    add("R_PBBP3L_Bersih_Pos", "ObjekPBB_P3L(?o) ^ hasNJOPBumiP3L(?o, ?bu) ^ hasNJOPBangunanP3L(?o, ?bg) ^ hasNJOPTKPPBBEfektif(?o, ?tkp) ^ swrlb:add(?tot, ?bu, ?bg) ^ swrlb:subtract(?bersih, ?tot, ?tkp) ^ swrlb:greaterThan(?bersih, 0.0) -> hasilNJOPBersihPBB(?o, ?bersih)", "NJOP Kena Pajak P3L")
    add("R_PBBP3L_Bersih_Zero", "ObjekPBB_P3L(?o) ^ hasNJOPBumiP3L(?o, ?bu) ^ hasNJOPBangunanP3L(?o, ?bg) ^ hasNJOPTKPPBBEfektif(?o, ?tkp) ^ swrlb:add(?tot, ?bu, ?bg) ^ swrlb:subtract(?bersih, ?tot, ?tkp) ^ swrlb:lessThanOrEqual(?bersih, 0.0) -> hasilNJOPBersihPBB(?o, 0.0)", "NJOP Kena Pajak P3L floor 0")

    for cls_name in ["PBB_Perkebunan", "PBB_Perhutanan", "PBB_PertambanganMigas", "PBB_PertambanganPanasBumi", "PBB_PertambanganMinerba"]:
        add(f"R_P3L_NJKP40_{cls_name}", f"{cls_name}(?o) -> hasNJKPPBBPersen(?o, 40.0)", "PP-2002-25#BT/1 NJKP P3 40%")
    add("R_P3L_SektorLain_40", "PBB_SektorLainnya(?o) ^ hasilNJOPBersihPBB(?o, ?b) ^ swrlb:greaterThanOrEqual(?b, 1000000000.0) -> hasNJKPPBBPersen(?o, 40.0)", "NJKP Sektor Lainnya >=1M 40%")
    add("R_P3L_SektorLain_20", "PBB_SektorLainnya(?o) ^ hasilNJOPBersihPBB(?o, ?b) ^ swrlb:lessThan(?b, 1000000000.0) -> hasNJKPPBBPersen(?o, 20.0)", "NJKP Sektor Lainnya <1M 20%")

    add("R_P3L_CalcTax", "WajibPajak(?wp) ^ hasObjekPBB(?wp, ?o) ^ ObjekPBB_P3L(?o) ^ hasilNJOPBersihPBB(?o, ?bersih) ^ hasNJKPPBBPersen(?o, ?njkp) ^ swrlb:divide(?rf, ?njkp, 100.0) ^ swrlb:multiply(?dasar, ?bersih, ?rf) ^ swrlb:multiply(?pbb, ?dasar, 0.005) -> hasilPBBTerutang(?o, ?pbb), WP_Kena_PBB_P3L(?wp), memilikiKewajiban(?wp, Kewajiban_PBB_P3L_SPOP_NJKP), dikenaiTarif(?wp, Tarif_PBB_P3L_Nasional_0_5Pct)", "UU-1985-12#BT/5 tarif PBB 0.5%")

    add("R_P3L_Akum_Pertama", "ObjekPBB_P3L(?o) ^ isObjekP3LPertama(?o, true) ^ hasilPBBTerutang(?o, ?v) -> akumPBBP3L(?o, ?v)", "Linked-list P3L head")
    add("R_P3L_Akum_Berikutnya", "ObjekPBB_P3L(?o1) ^ ObjekPBB_P3L(?o2) ^ urutanP3LBerikutnya(?o1, ?o2) ^ akumPBBP3L(?o1, ?a1) ^ hasilPBBTerutang(?o2, ?v2) ^ swrlb:add(?sum, ?a1, ?v2) -> akumPBBP3L(?o2, ?sum)", "Linked-list P3L step")
    add("R_P3L_Akum_Terakhir", "WajibPajak(?wp) ^ hasObjekPBB(?wp, ?o) ^ ObjekPBB_P3L(?o) ^ isObjekP3LTerakhir(?o, true) ^ akumPBBP3L(?o, ?tot) -> hasilTotalPBBP3L(?wp, ?tot)", "Total PBB-P3L WP")

    # --- C. PBB-P2 Daerah (Semua Pemda + Bracket Surabaya) ---
    add("R_P2_Sby_L1", 'ObjekPBB_P2(?o) ^ hasKodeTarifKhususPBB(?o, "SURABAYA_TIERED") ^ hasNJOPTotalP2(?o, ?njop) ^ swrlb:lessThanOrEqual(?njop, 200000000.0) -> hasTarifPBBP2Persen(?o, 0.05)', "Surabaya L1 0.05%")
    add("R_P2_Sby_L2", 'ObjekPBB_P2(?o) ^ hasKodeTarifKhususPBB(?o, "SURABAYA_TIERED") ^ hasNJOPTotalP2(?o, ?njop) ^ swrlb:greaterThan(?njop, 200000000.0) ^ swrlb:lessThanOrEqual(?njop, 1000000000.0) -> hasTarifPBBP2Persen(?o, 0.10)', "Surabaya L2 0.10%")
    add("R_P2_Sby_L3", 'ObjekPBB_P2(?o) ^ hasKodeTarifKhususPBB(?o, "SURABAYA_TIERED") ^ hasNJOPTotalP2(?o, ?njop) ^ swrlb:greaterThan(?njop, 1000000000.0) ^ swrlb:lessThanOrEqual(?njop, 2000000000.0) -> hasTarifPBBP2Persen(?o, 0.15)', "Surabaya L3 0.15%")
    add("R_P2_Sby_L4", 'ObjekPBB_P2(?o) ^ hasKodeTarifKhususPBB(?o, "SURABAYA_TIERED") ^ hasNJOPTotalP2(?o, ?njop) ^ swrlb:greaterThan(?njop, 2000000000.0) ^ swrlb:lessThanOrEqual(?njop, 10000000000.0) -> hasTarifPBBP2Persen(?o, 0.20)', "Surabaya L4 0.20%")
    add("R_P2_Sby_L5", 'ObjekPBB_P2(?o) ^ hasKodeTarifKhususPBB(?o, "SURABAYA_TIERED") ^ hasNJOPTotalP2(?o, ?njop) ^ swrlb:greaterThan(?njop, 10000000000.0) ^ swrlb:lessThanOrEqual(?njop, 50000000000.0) -> hasTarifPBBP2Persen(?o, 0.25)', "Surabaya L5 0.25%")
    add("R_P2_Sby_L6", 'ObjekPBB_P2(?o) ^ hasKodeTarifKhususPBB(?o, "SURABAYA_TIERED") ^ hasNJOPTotalP2(?o, ?njop) ^ swrlb:greaterThan(?njop, 50000000000.0) -> hasTarifPBBP2Persen(?o, 0.30)', "Surabaya L6 0.30%")

    add("R_P2_Bersih_Pos", "ObjekPBB_P2(?o) ^ hasNJOPTotalP2(?o, ?njop) ^ hasNJOPTKPObjekInput(?o, ?tkp) ^ swrlb:subtract(?b, ?njop, ?tkp) ^ swrlb:greaterThan(?b, 0.0) -> hasilNJOPBersihPBB(?o, ?b)", "NJOP bersih PBB-P2")
    add("R_P2_Bersih_Zero", "ObjekPBB_P2(?o) ^ hasNJOPTotalP2(?o, ?njop) ^ hasNJOPTKPObjekInput(?o, ?tkp) ^ swrlb:subtract(?b, ?njop, ?tkp) ^ swrlb:lessThanOrEqual(?b, 0.0) -> hasilNJOPBersihPBB(?o, 0.0)", "NJOP bersih PBB-P2 floor 0")
    add("R_P2_CalcTax", "ObjekPBB_P2(?o) ^ hasilNJOPBersihPBB(?o, ?b) ^ hasNJKPPBBPersen(?o, ?njkp) ^ hasTarifPBBP2Persen(?o, ?tr) ^ swrlb:divide(?nf, ?njkp, 100.0) ^ swrlb:divide(?tf, ?tr, 100.0) ^ swrlb:multiply(?dasar, ?b, ?nf) ^ swrlb:multiply(?pbb, ?dasar, ?tf) -> hasilPBBTerutang(?o, ?pbb)", "HKPD Pasal 40-41 PBB-P2")

    add("R_P2_Akum_Pertama", "ObjekPBB_P2(?o) ^ isObjekP2Pertama(?o, true) ^ hasilPBBTerutang(?o, ?v) -> akumPBBP2(?o, ?v)", "Linked-list PBB-P2 head")
    add("R_P2_Akum_Berikutnya", "ObjekPBB_P2(?o1) ^ ObjekPBB_P2(?o2) ^ urutanP2Berikutnya(?o1, ?o2) ^ akumPBBP2(?o1, ?a1) ^ hasilPBBTerutang(?o2, ?v2) ^ swrlb:add(?sum, ?a1, ?v2) -> akumPBBP2(?o2, ?sum)", "Linked-list PBB-P2 step")
    add("R_P2_Akum_Terakhir", "WajibPajak(?wp) ^ hasObjekPBB(?wp, ?o) ^ ObjekPBB_P2(?o) ^ isObjekP2Terakhir(?o, true) ^ akumPBBP2(?o, ?tot) -> hasilTotalPBBP2(?wp, ?tot)", "Total PBB-P2 WP")

    # --- D. Kendaraan Bermotor (PKB Pokok + Opsen PKB 66% di luar DKI) ---
    add("R_Kend_Calc", "KendaraanBermotor(?k) ^ hasNJKB(?k, ?njkb) ^ hasBobotKendaraan(?k, ?bobot) ^ hasTarifPKBPersen(?k, ?tpkb) ^ hasTarifOpsenPKBPersen(?k, ?topsen) ^ swrlb:multiply(?dpp, ?njkb, ?bobot) ^ swrlb:divide(?pkbf, ?tpkb, 100.0) ^ swrlb:multiply(?pokok, ?dpp, ?pkbf) ^ swrlb:divide(?opsf, ?topsen, 100.0) ^ swrlb:multiply(?opsen, ?pokok, ?opsf) ^ swrlb:add(?tot, ?pokok, ?opsen) -> hasilPKBPokok(?k, ?pokok), hasilOpsenPKB(?k, ?opsen), hasilTotalKendaraan(?k, ?tot)", "HKPD PKB + Opsen PKB per kendaraan")

    add("R_Kend_Akum_Pertama", "KendaraanBermotor(?k) ^ isKendaraanPertama(?k, true) ^ hasilPKBPokok(?k, ?p) ^ hasilOpsenPKB(?k, ?op) ^ hasilTotalKendaraan(?k, ?tot) -> akumPKBPokok(?k, ?p), akumOpsenPKB(?k, ?op), akumTotalKendaraan(?k, ?tot)", "Linked-list kendaraan head")
    add("R_Kend_Akum_Berikutnya", "KendaraanBermotor(?k1) ^ KendaraanBermotor(?k2) ^ urutanKendaraanBerikutnya(?k1, ?k2) ^ akumPKBPokok(?k1, ?ap1) ^ akumOpsenPKB(?k1, ?ao1) ^ akumTotalKendaraan(?k1, ?at1) ^ hasilPKBPokok(?k2, ?p2) ^ hasilOpsenPKB(?k2, ?op2) ^ hasilTotalKendaraan(?k2, ?t2) ^ swrlb:add(?sp, ?ap1, ?p2) ^ swrlb:add(?so, ?ao1, ?op2) ^ swrlb:add(?st, ?at1, ?t2) -> akumPKBPokok(?k2, ?sp), akumOpsenPKB(?k2, ?so), akumTotalKendaraan(?k2, ?st)", "Linked-list kendaraan step")
    add("R_Kend_Akum_Terakhir", "WajibPajak(?wp) ^ hasKendaraan(?wp, ?k) ^ isKendaraanTerakhir(?k, true) ^ akumPKBPokok(?k, ?tp) ^ akumOpsenPKB(?k, ?to) ^ akumTotalKendaraan(?k, ?tt) -> hasilTotalPKBPokok(?wp, ?tp), hasilTotalOpsenPKB(?wp, ?to), hasilTotalPKBDanOpsen(?wp, ?tt)", "Total PKB & Opsen seluruh kendaraan")

    # --- E. BPHTB (TransaksiPerolehanProperti) ---
    add("R_BPHTB_Kena_Pos", "TransaksiPerolehanProperti(?pr) ^ hasNPOP(?pr, ?npop) ^ hasNPOPTKP(?pr, ?tkp) ^ swrlb:subtract(?kena, ?npop, ?tkp) ^ swrlb:greaterThan(?kena, 0.0) ^ hasTarifBPHTBPersen(?pr, ?r) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?tax, ?kena, ?rf) -> hasilBPHTBTerutang(?pr, ?tax)", "HKPD Pasal 44-49 BPHTB")
    add("R_BPHTB_Kena_Zero", "TransaksiPerolehanProperti(?pr) ^ hasNPOP(?pr, ?npop) ^ hasNPOPTKP(?pr, ?tkp) ^ swrlb:subtract(?kena, ?npop, ?tkp) ^ swrlb:lessThanOrEqual(?kena, 0.0) -> hasilBPHTBTerutang(?pr, 0.0)", "BPHTB <= NPOPTKP 0")
    add("R_BPHTB_Akum_Pertama", "TransaksiPerolehanProperti(?pr) ^ isPropertiPertama(?pr, true) ^ hasilBPHTBTerutang(?pr, ?v) -> akumBPHTB(?pr, ?v)", "Linked-list BPHTB head")
    add("R_BPHTB_Akum_Berikutnya", "TransaksiPerolehanProperti(?p1) ^ TransaksiPerolehanProperti(?p2) ^ urutanPropertiBerikutnya(?p1, ?p2) ^ akumBPHTB(?p1, ?a1) ^ hasilBPHTBTerutang(?p2, ?v2) ^ swrlb:add(?sum, ?a1, ?v2) -> akumBPHTB(?p2, ?sum)", "Linked-list BPHTB step")
    add("R_BPHTB_Akum_Terakhir", "WajibPajak(?wp) ^ hasTransaksiProperti(?wp, ?pr) ^ isPropertiTerakhir(?pr, true) ^ akumBPHTB(?pr, ?tot) -> hasilTotalBPHTB(?wp, ?tot)", "Total BPHTB WP")

    # --- F. Pajak Daerah Lainnya Lengkap (UU 1/2022 HKPD) ---
    add("R_Daerah_BBNKB", "TransaksiBBNKB(?d) ^ hasNilaiObjekDaerah(?d, ?dpp) ^ hasTarifDaerahPersen(?d, ?r) ^ hasTarifOpsenDaerahPersen(?d, ?ro) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?pokok, ?dpp, ?rf) ^ swrlb:divide(?of, ?ro, 100.0) ^ swrlb:multiply(?opsen, ?pokok, ?of) ^ swrlb:add(?tot, ?pokok, ?opsen) -> hasilPajakDaerahPokok(?d, ?pokok), hasilOpsenPajakDaerah(?d, ?opsen), hasilTotalPajakDaerahTrans(?d, ?tot)", "HKPD BBNKB + Opsen 66%")
    add("R_Daerah_PBJT_Umum", "TransaksiPBJT_Umum(?d) ^ hasNilaiObjekDaerah(?d, ?v) ^ hasTarifDaerahPersen(?d, ?r) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?tot, ?v, ?rf) -> hasilPajakDaerahPokok(?d, ?tot), hasilOpsenPajakDaerah(?d, 0.0), hasilTotalPajakDaerahTrans(?d, ?tot)", "HKPD PBJT Umum <=10%")
    add("R_Daerah_PBJT_Listrik_Lain", "TransaksiPBJT_ListrikIndustri(?d) ^ isListrikDihasilkanSendiri(?d, false) ^ hasNilaiObjekDaerah(?d, ?v) ^ swrlb:multiply(?tot, ?v, 0.03) -> hasilPajakDaerahPokok(?d, ?tot), hasilOpsenPajakDaerah(?d, 0.0), hasilTotalPajakDaerahTrans(?d, ?tot)", "HKPD Pasal 58(3) Listrik Industri 3%")
    add("R_Daerah_PBJT_Listrik_Sendiri", "TransaksiPBJT_ListrikIndustri(?d) ^ isListrikDihasilkanSendiri(?d, true) ^ hasNilaiObjekDaerah(?d, ?v) ^ swrlb:multiply(?tot, ?v, 0.015) -> hasilPajakDaerahPokok(?d, ?tot), hasilOpsenPajakDaerah(?d, 0.0), hasilTotalPajakDaerahTrans(?d, ?tot)", "HKPD Pasal 58(4) Listrik Dihasilkan Sendiri 1.5%")
    add("R_Daerah_PBJT_Hiburan_SpaMK", "TransaksiPBJT_HiburanKhusus(?d) ^ isSpaKesehatanTradisionalTrans(?d, true) -> hasilPajakDaerahPokok(?d, 0.0), hasilOpsenPajakDaerah(?d, 0.0), hasilTotalPajakDaerahTrans(?d, 0.0)", "Putusan MK 19/PUU-XXII/2025 Spa Kesehatan")
    add("R_Daerah_PBJT_Hiburan_Umum", "TransaksiPBJT_HiburanKhusus(?d) ^ isSpaKesehatanTradisionalTrans(?d, false) ^ hasNilaiObjekDaerah(?d, ?v) ^ hasTarifDaerahPersen(?d, ?r) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?tot, ?v, ?rf) -> hasilPajakDaerahPokok(?d, ?tot), hasilOpsenPajakDaerah(?d, 0.0), hasilTotalPajakDaerahTrans(?d, ?tot)", "HKPD Hiburan Tertentu 40%-75%")
    add("R_Daerah_Reklame", "TransaksiReklame(?d) ^ hasNilaiObjekDaerah(?d, ?v) ^ hasTarifDaerahPersen(?d, ?r) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?tot, ?v, ?rf) -> hasilPajakDaerahPokok(?d, ?tot), hasilOpsenPajakDaerah(?d, 0.0), hasilTotalPajakDaerahTrans(?d, ?tot)", "HKPD Pajak Reklame <=25%")
    add("R_Daerah_PAT", "TransaksiPAT(?d) ^ hasNilaiObjekDaerah(?d, ?v) ^ hasTarifDaerahPersen(?d, ?r) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?tot, ?v, ?rf) -> hasilPajakDaerahPokok(?d, ?tot), hasilOpsenPajakDaerah(?d, 0.0), hasilTotalPajakDaerahTrans(?d, ?tot)", "HKPD Pajak Air Tanah <=20%")
    add("R_Daerah_MBLB", "TransaksiMBLB(?d) ^ hasNilaiObjekDaerah(?d, ?v) ^ hasTarifDaerahPersen(?d, ?r) ^ hasTarifOpsenDaerahPersen(?d, ?ro) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?pokok, ?v, ?rf) ^ swrlb:divide(?of, ?ro, 100.0) ^ swrlb:multiply(?opsen, ?pokok, ?of) ^ swrlb:add(?tot, ?pokok, ?opsen) -> hasilPajakDaerahPokok(?d, ?pokok), hasilOpsenPajakDaerah(?d, ?opsen), hasilTotalPajakDaerahTrans(?d, ?tot)", "HKPD MBLB <=20% + Opsen 25%")
    add("R_Daerah_Walet", "TransaksiWalet(?d) ^ hasNilaiObjekDaerah(?d, ?v) ^ hasTarifDaerahPersen(?d, ?r) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?tot, ?v, ?rf) -> hasilPajakDaerahPokok(?d, ?tot), hasilOpsenPajakDaerah(?d, 0.0), hasilTotalPajakDaerahTrans(?d, ?tot)", "HKPD Sarang Burung Walet <=10%")
    add("R_Daerah_Rokok", "TransaksiRokok(?d) ^ hasNilaiObjekDaerah(?d, ?cukai) ^ swrlb:multiply(?tot, ?cukai, 0.10) -> hasilPajakDaerahPokok(?d, ?tot), hasilOpsenPajakDaerah(?d, 0.0), hasilTotalPajakDaerahTrans(?d, ?tot)", "HKPD Pasal 29 Pajak Rokok 10% Cukai")

    add("R_Daerah_Akum_Pertama", "TransaksiPajakDaerahLain(?d) ^ isDaerahPertama(?d, true) ^ hasilTotalPajakDaerahTrans(?d, ?v) -> akumPajakDaerah(?d, ?v)", "Linked-list pajak daerah head")
    add("R_Daerah_Akum_Berikutnya", "TransaksiPajakDaerahLain(?d1) ^ TransaksiPajakDaerahLain(?d2) ^ urutanDaerahBerikutnya(?d1, ?d2) ^ akumPajakDaerah(?d1, ?a1) ^ hasilTotalPajakDaerahTrans(?d2, ?v2) ^ swrlb:add(?sum, ?a1, ?v2) -> akumPajakDaerah(?d2, ?sum)", "Linked-list pajak daerah step")
    add("R_Daerah_Akum_Terakhir", "WajibPajak(?wp) ^ hasTransaksiDaerahLain(?wp, ?d) ^ isDaerahTerakhir(?d, true) ^ akumPajakDaerah(?d, ?tot) -> hasilTotalPajakDaerahLain(?wp, ?tot)", "Total pajak daerah lain WP")


# =====================================================================
# MODUL 6: KUP, Denda Tetap, Sanksi Bunga Dinamis & Pola Risiko RP-01..RP-10
# =====================================================================

def add_rules_mod_kup_risiko(target_onto, ns) -> None:
    add = lambda lbl, txt, c="": add_swrl_rule(target_onto, ns, lbl, txt, comment=c)

    # --- A. DL-safe Rules Lama KUP & Sanksi ---
    add("R_KUP_NPPN_Gugur_Sanksi", "WP_TidakSelenggarakanPembukuan(?wp) -> berisikoSanksi(?wp, Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5)", "UU-1983-7#BT/14")
    add("R_NormaPemeriksaan_Calc", "WP_TidakSelenggarakanPembukuan(?wp) ^ hasOmzetTahunan(?wp, ?o) ^ hasTarifNormaPemeriksaanPersen(?wp, ?r) ^ swrlb:divide(?rf, ?r, 100.0) ^ swrlb:multiply(?net, ?o, ?rf) -> hasilNetoNormaPemeriksaanIDR(?wp, ?net)", "Pasal 14(5) UU PPh norma pemeriksaan")
    add("R_KUP_NIK_NPWP", "OrangPribadi(?wp) ^ isPendudukIndonesia(?wp, true) -> memilikiKewajiban(?wp, Kewajiban_NPWP_NIK_OP)", "PMK-2022-112")
    add("R_KUP_LaporSPT", "WajibPajak(?wp) ^ hasNPWP(?wp, true) -> memilikiKewajiban(?wp, Kewajiban_LaporSPT)", "UU-1983-6#BT/3")
    add("R_KUP_Tenggat_OP", "OrangPribadi(?wp) ^ hasNPWP(?wp, true) -> memilikiKewajiban(?wp, Kewajiban_Tenggat_SPT_Tahunan_OP_3Bln)", "UU-1983-6#BT/3/3b")
    add("R_KUP_Tenggat_Badan", "Badan(?wp) ^ hasNPWP(?wp, true) -> memilikiKewajiban(?wp, Kewajiban_Tenggat_SPT_Tahunan_Badan_4Bln)", "UU-1983-6#BT/3/3c")
    add("R_KUP_Denda_OP", "OrangPribadi(?wp) ^ isTerlambatLaporSPT(?wp, true) -> berisikoSanksi(?wp, Sanksi_Denda_KUP_SPT_OP_100Rb)", "UU-1983-6#BT/7/1")
    add("R_KUP_Denda_Badan", "Badan(?wp) ^ isTerlambatLaporSPT(?wp, true) -> berisikoSanksi(?wp, Sanksi_Denda_KUP_SPT_Badan_1Jt)", "UU-1983-6#BT/7/1")
    add("R_KUP_Denda_PPN", "PengusahaKenaPajak(?wp) ^ isTerlambatLaporSPTMasaPPN(?wp, true) -> berisikoSanksi(?wp, Sanksi_Denda_KUP_SPT_MasaPPN_500Rb)", "UU-1983-6#BT/7/1")
    add("R_KUP_BebasDenda", "WajibPajak(?wp) ^ isDikecualikanDendaSPT(?wp, true) -> memilikiFasilitas(?wp, Fasilitas_Pengecualian_DendaSPT_Pasal7_2)", "UU-1983-6#BT/7/2")
    add("R_KUP_SKPKB_13_2", "WajibPajak(?wp) ^ isKurangBayarSKPKB(?wp, true) -> berisikoSanksi(?wp, Sanksi_Bunga_SKPKB_Pasal13_2)", "UU-1983-6#BT/13/2")
    add("R_KUP_Kenaikan75", "WajibPajak(?wp) ^ isTidakSetorPajakDipungut(?wp, true) -> berisikoSanksi(?wp, Sanksi_Kenaikan_75Pct_TidakSetor_Pasal13_3)", "UU-1983-6#BT/13/3")
    add("R_KUP_Keberatan30", "WajibPajak(?wp) ^ isKeberatanDitolak(?wp, true) -> berisikoSanksi(?wp, Sanksi_Keberatan_30Pct)", "UU-1983-6#BT/25/9")
    add("R_KUP_Banding60", "WajibPajak(?wp) ^ isBandingDitolak(?wp, true) -> berisikoSanksi(?wp, Sanksi_Banding_60Pct)", "UU-1983-6#BT/27/5d")

    # --- B. Perhitungan Denda Tetap Pasal 7 KUP di SWRL ---
    add("R_Denda_OP_100Rb", "OrangPribadi(?wp) ^ isTerlambatLaporSPT(?wp, true) ^ isDikecualikanDendaSPT(?wp, false) -> hasilDendaSPTTahunan(?wp, 100000.0)", "Pasal 7(1) 100rb")
    add("R_Denda_OP_Zero", "OrangPribadi(?wp) ^ isTerlambatLaporSPT(?wp, false) -> hasilDendaSPTTahunan(?wp, 0.0)", "Tepat waktu OP")
    add("R_Denda_Badan_1Jt", "Badan(?wp) ^ isTerlambatLaporSPT(?wp, true) ^ isDikecualikanDendaSPT(?wp, false) -> hasilDendaSPTTahunan(?wp, 1000000.0)", "Pasal 7(1) 1jt")
    add("R_Denda_Badan_Zero", "Badan(?wp) ^ isTerlambatLaporSPT(?wp, false) -> hasilDendaSPTTahunan(?wp, 0.0)", "Tepat waktu Badan")
    add("R_Denda_BebasP7_2", "WajibPajak(?wp) ^ isDikecualikanDendaSPT(?wp, true) -> hasilDendaSPTTahunan(?wp, 0.0), hasilDendaSPTMasaPPN(?wp, 0.0)", "Pasal 7(2) bebas denda")
    add("R_Denda_PPN_500Rb", "WajibPajak(?wp) ^ isTerlambatLaporSPTMasaPPN(?wp, true) ^ isDikecualikanDendaSPT(?wp, false) -> hasilDendaSPTMasaPPN(?wp, 500000.0)", "Pasal 7(1) Masa PPN 500rb")
    add("R_Denda_PPN_Zero", "WajibPajak(?wp) ^ isTerlambatLaporSPTMasaPPN(?wp, false) -> hasilDendaSPTMasaPPN(?wp, 0.0)", "Tepat waktu Masa PPN")
    add("R_Denda_Total", "WajibPajak(?wp) ^ hasilDendaSPTTahunan(?wp, ?dt) ^ hasilDendaSPTMasaPPN(?wp, ?dp) ^ swrlb:add(?tot, ?dt, ?dp) -> hasilDendaAdminSPT(?wp, ?tot)", "Total denda administratif SPT")

    # --- C. Sanksi Bunga Dinamis KUP (EvaluasiSanksiBungaKUP) ---
    add("R_Sanksi_BungaAcuan_Def", "EvaluasiSanksiBungaKUP(?s) ^ isPakaiSukuBungaDefault(?s, true) ^ nilaiParameterFiskal(Param_SukuBungaKMK_Default, ?b) -> hasSukuBungaEfektif(?s, ?b)", "Acuan KMK default dari ParameterFiskal")
    add("R_Sanksi_BungaAcuan_In", "EvaluasiSanksiBungaKUP(?s) ^ isPakaiSukuBungaDefault(?s, false) ^ hasSukuBungaInput(?s, ?b) -> hasSukuBungaEfektif(?s, ?b)", "Acuan KMK dari KMK bulanan")
    add("R_Sanksi_Bulan_Le24", "EvaluasiSanksiBungaKUP(?s) ^ hasBulanTerlambat(?s, ?b) ^ swrlb:lessThanOrEqual(?b, 24.0) -> hasBulanEfektif(?s, ?b)", "Bulan <=24")
    add("R_Sanksi_Bulan_Cap24", "EvaluasiSanksiBungaKUP(?s) ^ hasBulanTerlambat(?s, ?b) ^ swrlb:greaterThan(?b, 24.0) -> hasBulanEfektif(?s, 24.0)", "Cap maksimal 24 bulan")

    add("R_Sanksi_Up0_P19", "SanksiPasal19(?s) -> hasUpliftPersen(?s, 0.0)", "Pasal 19 tanpa uplift")
    add("R_Sanksi_Up5_P9", "SanksiPasal9_2b(?s) -> hasUpliftPersen(?s, 5.0)", "Pasal 9(2b)/(2c) uplift 5%")
    add("R_Sanksi_Up5_P14", "SanksiPasal14_5a(?s) -> hasUpliftPersen(?s, 5.0)", "Pasal 14(5a) uplift 5%")
    add("R_Sanksi_Up10_P8", "SanksiPasal8_5a(?s) -> hasUpliftPersen(?s, 10.0)", "Pasal 8(5a) uplift 10%")
    add("R_Sanksi_Up15_P13_2", "SanksiPasal13_2b(?s) -> hasUpliftPersen(?s, 15.0)", "Pasal 13(2)/(2b) uplift 15%")
    add("R_Sanksi_Up20_P13_3c", "SanksiPasal13_3c(?s) -> hasUpliftPersen(?s, 20.0)", "Pasal 13(3c) uplift 20%")

    add("R_Sanksi_CalcBunga", "EvaluasiSanksiBungaKUP(?s) ^ hasPokokKurangBayar(?s, ?pk) ^ hasSukuBungaEfektif(?s, ?acuan) ^ hasUpliftPersen(?s, ?up) ^ hasBulanEfektif(?s, ?bln) ^ swrlb:add(?rateYr, ?acuan, ?up) ^ swrlb:divide(?rateMoPct, ?rateYr, 12.0) ^ swrlb:divide(?rf, ?rateMoPct, 100.0) ^ swrlb:multiply(?perMo, ?pk, ?rf) ^ swrlb:multiply(?tot, ?perMo, ?bln) -> hasTarifBungaBulananPersen(?s, ?rateMoPct), hasilSanksiBungaKUP(?s, ?tot)", "Sanksi Bunga = Pokok * ((acuan+uplift)/12/100) * min(bulan,24)")

    add("R_Sanksi_Akum_Pertama", "EvaluasiSanksiBungaKUP(?s) ^ isSanksiPertama(?s, true) ^ hasilSanksiBungaKUP(?s, ?v) -> akumSanksiBungaKUP(?s, ?v)", "Linked-list sanksi head")
    add("R_Sanksi_Akum_Berikutnya", "EvaluasiSanksiBungaKUP(?s1) ^ EvaluasiSanksiBungaKUP(?s2) ^ urutanSanksiBerikutnya(?s1, ?s2) ^ akumSanksiBungaKUP(?s1, ?a1) ^ hasilSanksiBungaKUP(?s2, ?v2) ^ swrlb:add(?sum, ?a1, ?v2) -> akumSanksiBungaKUP(?s2, ?sum)", "Linked-list sanksi step")
    add("R_Sanksi_Akum_Terakhir", "WajibPajak(?wp) ^ hasEvaluasiSanksiKUP(?wp, ?s) ^ isSanksiTerakhir(?s, true) ^ akumSanksiBungaKUP(?s, ?tot) -> hasilTotalSanksiBungaKUP(?wp, ?tot)", "Total sanksi bunga KUP WP")

    # Sanksi Kenaikan 75% / 30% / 60%
    add("R_Sanksi_Kenaikan_75", "WajibPajak(?wp) ^ isTidakSetorPajakDipungut(?wp, true) ^ hasPokokKenaikan75(?wp, ?p) ^ swrlb:multiply(?d, ?p, 0.75) -> hasilSanksiKenaikan75(?wp, ?d)", "Pasal 13(3) 75%")
    add("R_Sanksi_Keberatan_30", "WajibPajak(?wp) ^ isKeberatanDitolak(?wp, true) ^ hasPokokSengketa(?wp, ?p) ^ swrlb:multiply(?d, ?p, 0.30) -> hasilSanksiKeberatan30(?wp, ?d)", "Pasal 25(9) 30%")
    add("R_Sanksi_Banding_60", "WajibPajak(?wp) ^ isBandingDitolak(?wp, true) ^ hasPokokSengketa(?wp, ?p) ^ swrlb:multiply(?d, ?p, 0.60) -> hasilSanksiBanding60(?wp, ?d)", "Pasal 27(5d) 60%")

    # --- D. Evaluasi Pola Risiko RP-01 s.d. RP-10 Sepenuhnya di SWRL ---
    # RP-01: Omzet > 4.8M tanpa PKP (bukan ekspor jasa murni)
    add("R_RP01_Hit", "WajibPajak(?wp) ^ hasOmzetTahunan(?wp, ?o) ^ isPKPStatusInput(?wp, false) ^ isEksporJasaMurni(?wp, false) ^ swrlb:greaterThan(?o, 4800000000.0) ^ swrlb:subtract(?ex, ?o, 4800000000.0) ^ swrlb:multiply(?imp, ?ex, 0.11) -> memilikiIndikasiRisiko(?wp, RP_01), hasilDampakRP01IDR(?wp, ?imp)", "RP-01 Omzet >4.8M Non-PKP")
    add("R_RP01_Safe_Low", "WajibPajak(?wp) ^ hasOmzetTahunan(?wp, ?o) ^ swrlb:lessThanOrEqual(?o, 4800000000.0) -> hasilDampakRP01IDR(?wp, 0.0)", "RP-01 safe omzet")
    add("R_RP01_Safe_PKP", "WajibPajak(?wp) ^ isPKPStatusInput(?wp, true) -> hasilDampakRP01IDR(?wp, 0.0)", "RP-01 sudah PKP")
    add("R_RP01_Safe_Ekspor", "WajibPajak(?wp) ^ isEksporJasaMurni(?wp, true) -> hasilDampakRP01IDR(?wp, 0.0)", "RP-01 ekspor jasa")

    # RP-02: Pekerjaan bebas atau PT Perorangan jasa keahlian khusus memakai PP 55
    add("R_RP02_Hit", "WajibPajak(?wp) ^ isPekerjaanBebasFlag(?wp, true) ^ isMemanfaatkanPP55Flag(?wp, true) ^ hasOmzetTahunan(?wp, ?o) ^ swrlb:multiply(?imp, ?o, 0.05) -> memilikiIndikasiRisiko(?wp, RP_02), hasilDampakRP02IDR(?wp, ?imp)", "RP-02 Pekerjaan bebas pakai PP55")
    add("R_RP02_Safe_NoBebas", "WajibPajak(?wp) ^ isPekerjaanBebasFlag(?wp, false) -> hasilDampakRP02IDR(?wp, 0.0)", "RP-02 bukan pekerjaan bebas")
    add("R_RP02_Safe_NoPP55", "WajibPajak(?wp) ^ isPekerjaanBebasFlag(?wp, true) ^ isMemanfaatkanPP55Flag(?wp, false) -> hasilDampakRP02IDR(?wp, 0.0)", "RP-02 pekerjaan bebas pakai umum/NPPN")

    # RP-03: Menggunakan NPPN tanpa pemberitahuan resmi DJP (Januari-Maret)
    add("R_RP03_Hit_Flag", "OrangPribadi(?wp) ^ isMemilihNPPNFlag(?wp, true) ^ isPemberitahuanNPPNTepatWaktu(?wp, false) ^ hasOmzetTahunan(?wp, ?o) ^ swrlb:multiply(?imp, ?o, 0.04) -> memilikiIndikasiRisiko(?wp, RP_03), hasilDampakRP03IDR(?wp, ?imp)", "RP-03 NPPN tanpa pemberitahuan")
    add("R_RP03_Hit_Bebas", "OrangPribadi(?wp) ^ isMemilihNPPNFlag(?wp, false) ^ isPekerjaanBebasFlag(?wp, true) ^ isPemberitahuanNPPNTepatWaktu(?wp, false) ^ hasOmzetTahunan(?wp, ?o) ^ swrlb:multiply(?imp, ?o, 0.04) -> memilikiIndikasiRisiko(?wp, RP_03), hasilDampakRP03IDR(?wp, ?imp)", "RP-03 Pekerjaan bebas tanpa pemberitahuan NPPN")
    add("R_RP03_Safe_NoNPPN", "WajibPajak(?wp) ^ isNPPNRiskAbsent(?wp, true) -> hasilDampakRP03IDR(?wp, 0.0)", "RP-03 tidak ada risiko NPPN")

    # RP-04: Badan melewati masa berlaku PPh Final (atau PT Biasa/CV di era PP 20/2026) masih memakai PP 55
    add("R_RP04_Hit", "Badan(?wp) ^ isBadanPP55DiskualifikasiWP(?wp, true) ^ isMemanfaatkanPP55Flag(?wp, true) ^ hasOmzetTahunan(?wp, ?o) ^ swrlb:multiply(?imp, ?o, 0.025) -> memilikiIndikasiRisiko(?wp, RP_04), hasilDampakRP04IDR(?wp, ?imp)", "RP-04 Badan lewat masa/terdiskualifikasi PP 55")
    add("R_RP04_Safe_OP", "OrangPribadi(?wp) -> hasilDampakRP04IDR(?wp, 0.0)", "RP-04 khusus Badan")
    add("R_RP04_Safe_NoPP55", "Badan(?wp) ^ isMemanfaatkanPP55Flag(?wp, false) -> hasilDampakRP04IDR(?wp, 0.0)", "RP-04 tidak memanfaatkan PP 55")
    add("R_RP04_Safe_Aktif", "Badan(?wp) ^ isMemanfaatkanPP55Flag(?wp, true) ^ isBadanPP55DiskualifikasiWP(?wp, false) -> hasilDampakRP04IDR(?wp, 0.0)", "RP-04 masih layak")

    # RP-05: Pelanggaran ambang omzet grup OP + PT Perorangan > Rp4.8M (Pasal 57(2)e PP 20/2026)
    add("R_RP05_Hit_Explicit", "WajibPajak(?wp) ^ isAdaOmzetGrupEksplisit(?wp, true) ^ hasOmzetGrupOPPTP(?wp, ?og) ^ swrlb:greaterThan(?og, 4800000000.0) ^ swrlb:subtract(?ex, ?og, 4800000000.0) ^ swrlb:multiply(?imp, ?ex, 0.11) -> memilikiIndikasiRisiko(?wp, RP_05), hasilDampakRP05IDR(?wp, ?imp)", "RP-05 Pelanggaran ambang grup eksplisit")
    add("R_RP05_Hit_PTP", "WajibPajak(?wp) ^ isAdaOmzetGrupEksplisit(?wp, false) ^ hasOmzetGrupOPPTP(?wp, ?og) ^ isMemanfaatkanPP55Flag(?wp, true) ^ hasJumlahPTPeroranganDimiliki(?wp, ?n) ^ swrlb:greaterThan(?n, 0) ^ swrlb:greaterThan(?og, 4800000000.0) ^ swrlb:subtract(?ex, ?og, 4800000000.0) ^ swrlb:multiply(?imp, ?ex, 0.11) -> memilikiIndikasiRisiko(?wp, RP_05), hasilDampakRP05IDR(?wp, ?imp)", "RP-05 Pelanggaran ambang grup OP + PT Perorangan")
    add("R_RP05_Safe", "WajibPajak(?wp) ^ isRP05RiskAbsent(?wp, true) -> hasilDampakRP05IDR(?wp, 0.0)", "RP-05 tidak berisiko")

    # RP-06: Pemisahan omzet suami-istri PH/MT dengan gabungan > Rp4,8M
    add("R_RP06_Hit", "OrangPribadi(?wp) ^ isStatusPHMTFlag(?wp, true) ^ hasOmzetTahunan(?wp, ?ow) ^ hasOmzetPasanganIDR(?wp, ?opas) ^ swrlb:add(?tot, ?ow, ?opas) ^ swrlb:greaterThan(?tot, 4800000000.0) ^ swrlb:multiply(?imp, ?opas, 0.005) -> memilikiIndikasiRisiko(?wp, RP_06), hasilDampakRP06IDR(?wp, ?imp)", "RP-06 Gabungan omzet suami-istri PH/MT > 4.8M")
    add("R_RP06_Safe", "WajibPajak(?wp) ^ isRP06RiskAbsent(?wp, true) -> hasilDampakRP06IDR(?wp, 0.0)", "RP-06 tidak berisiko")

    # RP-07: Pembebanan biaya suap / gratifikasi (PP 20/2026 Pasal 20A)
    add("R_RP07_Hit_Val", "WajibPajak(?wp) ^ hasBiayaSuapGratifikasiIDR(?wp, ?s) ^ swrlb:greaterThan(?s, 0.0) ^ swrlb:multiply(?imp, ?s, 0.22) -> memilikiIndikasiRisiko(?wp, RP_07), hasilDampakRP07IDR(?wp, ?imp)", "RP-07 Biaya suap non-deductible PP 20/2026")
    add("R_RP07_Hit_Flag", "WajibPajak(?wp) ^ hasBiayaSuapGratifikasiIDR(?wp, ?s) ^ swrlb:lessThanOrEqual(?s, 0.0) ^ isMembebankanSuapFlag(?wp, true) -> memilikiIndikasiRisiko(?wp, RP_07), hasilDampakRP07IDR(?wp, 0.0)", "RP-07 Flag suap terindikasi")
    add("R_RP07_Safe", "WajibPajak(?wp) ^ hasBiayaSuapGratifikasiIDR(?wp, ?s) ^ swrlb:lessThanOrEqual(?s, 0.0) ^ isMembebankanSuapFlag(?wp, false) -> hasilDampakRP07IDR(?wp, 0.0)", "RP-07 aman")

    # RP-08: Keterlambatan setor / lapor SPT -> sanksi bunga KUP + denda SPT
    add("R_RP08_NoSanksiEnt", "WajibPajak(?wp) ^ isAdaEvaluasiSanksiKUP(?wp, false) -> hasilTotalSanksiBungaKUP(?wp, 0.0)", "Default sanksi bunga KUP 0")
    add("R_RP08_Hit_Bulan", "WajibPajak(?wp) ^ hasBulanTerlambatSPTWP(?wp, ?b) ^ swrlb:greaterThan(?b, 0.0) ^ hasilDendaAdminSPT(?wp, ?d) ^ hasilTotalSanksiBungaKUP(?wp, ?sb) ^ swrlb:add(?imp, ?d, ?sb) -> memilikiIndikasiRisiko(?wp, RP_08), hasilDampakRP08IDR(?wp, ?imp)", "RP-08 Telat setor/lapor")
    add("R_RP08_Hit_Denda", "WajibPajak(?wp) ^ hasBulanTerlambatSPTWP(?wp, 0.0) ^ isTerlambatLaporSPT(?wp, true) ^ hasilDendaAdminSPT(?wp, ?d) -> memilikiIndikasiRisiko(?wp, RP_08), hasilDampakRP08IDR(?wp, ?d)", "RP-08 Telat lapor SPT")
    add("R_RP08_Hit_PPN", "WajibPajak(?wp) ^ hasBulanTerlambatSPTWP(?wp, 0.0) ^ isTerlambatLaporSPT(?wp, false) ^ isTerlambatLaporSPTMasaPPN(?wp, true) ^ hasilDendaAdminSPT(?wp, ?d) -> memilikiIndikasiRisiko(?wp, RP_08), hasilDampakRP08IDR(?wp, ?d)", "RP-08 Telat lapor SPT Masa PPN")
    add("R_RP08_Safe", "WajibPajak(?wp) ^ hasBulanTerlambatSPTWP(?wp, 0.0) ^ isTerlambatLaporSPT(?wp, false) ^ isTerlambatLaporSPTMasaPPN(?wp, false) -> hasilDampakRP08IDR(?wp, 0.0)", "RP-08 tepat waktu")

    # RP-09: Sengketa ekualisasi omzet SPT vs arus kas bank
    add("R_RP09_Hit_Val", "WajibPajak(?wp) ^ hasSelisihEkualisasiIDR(?wp, ?gap) ^ swrlb:greaterThan(?gap, 0.0) ^ swrlb:multiply(?imp, ?gap, 0.11) -> memilikiIndikasiRisiko(?wp, RP_09), hasilDampakRP09IDR(?wp, ?imp)", "RP-09 Selisih ekualisasi omzet vs rekening")
    add("R_RP09_Hit_Flag", "WajibPajak(?wp) ^ hasSelisihEkualisasiIDR(?wp, ?gap) ^ swrlb:lessThanOrEqual(?gap, 0.0) ^ isSelisihEkualisasiFlag(?wp, true) -> memilikiIndikasiRisiko(?wp, RP_09), hasilDampakRP09IDR(?wp, 0.0)", "RP-09 Flag selisih ekualisasi")
    add("R_RP09_Safe", "WajibPajak(?wp) ^ hasSelisihEkualisasiIDR(?wp, ?gap) ^ swrlb:lessThanOrEqual(?gap, 0.0) ^ isSelisihEkualisasiFlag(?wp, false) -> hasilDampakRP09IDR(?wp, 0.0)", "RP-09 ekualisasi selaras")

    # RP-10: Kelalaian pemotongan PPh pihak ketiga (PPh 21/23/4(2))
    add("R_RP10_Hit_Val", "WajibPajak(?wp) ^ hasObjekPotputBelumPotongIDR(?wp, ?ob) ^ swrlb:greaterThan(?ob, 0.0) ^ swrlb:multiply(?imp, ?ob, 0.02) -> memilikiIndikasiRisiko(?wp, RP_10), hasilDampakRP10IDR(?wp, ?imp)", "RP-10 Kelalaian potput pihak ketiga")
    add("R_RP10_Hit_Flag", "WajibPajak(?wp) ^ hasObjekPotputBelumPotongIDR(?wp, ?ob) ^ swrlb:lessThanOrEqual(?ob, 0.0) ^ isTidakMemotongPotputFlag(?wp, true) -> memilikiIndikasiRisiko(?wp, RP_10), hasilDampakRP10IDR(?wp, 0.0)", "RP-10 Flag kelalaian potput")
    add("R_RP10_Safe", "WajibPajak(?wp) ^ hasObjekPotputBelumPotongIDR(?wp, ?ob) ^ swrlb:lessThanOrEqual(?ob, 0.0) ^ isTidakMemotongPotputFlag(?wp, false) -> hasilDampakRP10IDR(?wp, 0.0)", "RP-10 potput patuh")

    # Total Dampak Risiko SWRL Agregat
    add(
        "R_RP_TotalDampak",
        "WajibPajak(?wp) ^ hasilDampakRP01IDR(?wp, ?d1) ^ hasilDampakRP02IDR(?wp, ?d2) ^ "
        "hasilDampakRP03IDR(?wp, ?d3) ^ hasilDampakRP04IDR(?wp, ?d4) ^ hasilDampakRP05IDR(?wp, ?d5) ^ "
        "hasilDampakRP06IDR(?wp, ?d6) ^ hasilDampakRP07IDR(?wp, ?d7) ^ hasilDampakRP08IDR(?wp, ?d8) ^ "
        "hasilDampakRP09IDR(?wp, ?d9) ^ hasilDampakRP10IDR(?wp, ?d10) ^ "
        "swrlb:add(?s12, ?d1, ?d2) ^ swrlb:add(?s34, ?d3, ?d4) ^ swrlb:add(?s56, ?d5, ?d6) ^ "
        "swrlb:add(?s78, ?d7, ?d8) ^ swrlb:add(?s910, ?d9, ?d10) ^ "
        "swrlb:add(?a1, ?s12, ?s34) ^ swrlb:add(?a2, ?s56, ?s78) ^ "
        "swrlb:add(?b1, ?a1, ?a2) ^ swrlb:add(?tot, ?b1, ?s910) -> hasilTotalDampakRisikoIDR(?wp, ?tot)",
        "Akumulasi total eksposur risiko RP-01..RP-10",
    )


MODULE_RULE_BUILDERS = {
    "mod_pph_op_21": add_rules_mod_pph_op_21,
    "mod_pph_badan_fiskal": add_rules_mod_pph_badan_fiskal,
    "mod_pph_potput_khusus": add_rules_mod_pph_potput_khusus,
    "mod_ppn_ppnbm": add_rules_mod_ppn_ppnbm,
    "mod_pbb_pusat_daerah": add_rules_mod_pbb_pusat_daerah,
    "mod_kup_risiko": add_rules_mod_kup_risiko,
}

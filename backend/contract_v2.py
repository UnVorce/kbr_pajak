# -*- coding: utf-8 -*-
"""Kontrak API v2.0.0 — adaptor schema PRD §9.3 <-> engine internal.

PRD memakai payload snake_case bersarang (`pekerjaan_utama`, `pekerjaan_sekunder`,
`penghasilan_final`). Engine internal memakai properti OWL camelCase. Modul ini
menerjemahkan keduanya dan membentuk respons sesuai PRD §9.3.4 — tanpa menaruh
logika tarif di Python: seluruh tarif dibaca dari ontologi (`hasTarifPersen`).
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict, List, Literal, Optional, Tuple

from pydantic import BaseModel, ConfigDict, Field

from .advisory import cbr_search, evaluate_risks
from .coretax import playbook_for

_NPPN_KELOMPOK_PATH = Path(__file__).with_name("nppn_kelompok.json")


def _load_nppn_kelompok() -> Dict[str, dict]:
    if not _NPPN_KELOMPOK_PATH.exists():
        return {}
    data = json.loads(_NPPN_KELOMPOK_PATH.read_text(encoding="utf-8"))
    return {k: v for k, v in data.items() if not k.startswith("_")}


_NPPN_KELOMPOK = _load_nppn_kelompok()

WP_KIND = Literal["OrangPribadi", "PT", "CV", "Koperasi", "Yayasan", "Firma", "BadanUsahaTetap", "BUT", "Badan"]
JENIS_PEKERJAAN = Literal[
    "PEGAWAI_TETAP", "PEGAWAI_TIDAK_TETAP", "PESERTA_KEGIATAN", "PEKERJA_BEBAS", "USAHA_UMKM",
]
STATUS_PTKP = Literal["TK/0", "TK/1", "TK/2", "TK/3", "K/0", "K/1", "K/2", "K/3"]
ZONA_NPPN = Literal["10_IBU_KOTA_PROVINSI", "IBU_KOTA_PROVINSI_LAINNYA", "DAERAH_LAINNYA"]

_ZONA_TO_INTERNAL = {
    "10_IBU_KOTA_PROVINSI": "10_IbuKota_Provinsi",
    "IBU_KOTA_PROVINSI_LAINNYA": "IbuKota_Provinsi_Lain",
    "DAERAH_LAINNYA": "Daerah_Lain",
}
_JENIS_TO_JOB = {
    "PEGAWAI_TETAP": "PegawaiTetap_Swasta",
    "PEGAWAI_TIDAK_TETAP": "Pegawai_Tidak_Tetap_Harian",
    "PESERTA_KEGIATAN": "Peserta_Kegiatan_Lomba_Seminar_Magang",
    "PEKERJA_BEBAS": "PekerjaBebas_Umum",
    "USAHA_UMKM": "PelakuUsaha_Umum",
}
_KONSTRUKSI_TO_JENIS = {
    "KECIL_SBU": "Jenis_JasaKonstruksi_Kecil_SBU",
    "NON_KECIL_SBU": "Jenis_JasaKonstruksi_NonKecil_SBU",
    "TERINTEGRASI_SBU": "Jenis_JasaKonstruksi_Terintegrasi_SBU",
    "TANPA_SBU": "Jenis_JasaKonstruksi_TanpaSBU",
    "TERINTEGRASI_TANPA_SBU": "Jenis_JasaKonstruksi_Terintegrasi_TanpaSBU",
    "KONSULTANSI_SBU": "Jenis_JasaKonstruksi_Konsultansi_SBU",
    "KONSULTANSI_TANPA_SBU": "Jenis_JasaKonstruksi_Konsultansi_TanpaSBU",
}
_PENGALIHAN_TO_JENIS = {
    "UMUM": "Jenis_PengalihanTanahBangunan_Umum",
    "RUMAH_SEDERHANA": "Jenis_PengalihanRumahSederhana",
    "PEMERINTAH": "Jenis_PengalihanKepadaPemerintah",
}


class PekerjaanInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    nama: str = Field(min_length=1, max_length=160)
    jenis: JENIS_PEKERJAAN
    kbli: Optional[str] = Field(default=None, max_length=10)
    gaji_bulanan: Optional[float] = Field(default=None, ge=0)
    omzet_tahunan: Optional[float] = Field(default=None, ge=0)
    hpp_tahunan: Optional[float] = Field(default=None, ge=0)
    biaya_operasional_tahunan: Optional[float] = Field(default=None, ge=0)


class JasaKonstruksiInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    jenis: Literal[
        "KECIL_SBU", "NON_KECIL_SBU", "TERINTEGRASI_SBU", "TANPA_SBU",
        "TERINTEGRASI_TANPA_SBU", "KONSULTANSI_SBU", "KONSULTANSI_TANPA_SBU",
    ]
    nilai_bruto: float = Field(ge=0)


class PengalihanInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    jenis: Literal["UMUM", "RUMAH_SEDERHANA", "PEMERINTAH"]
    nilai: float = Field(ge=0)


class PenghasilanFinalInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    sewa_tanah_bangunan: float = Field(default=0, ge=0)
    bunga_deposito: float = Field(default=0, ge=0)
    pokok_deposito: float = Field(default=0, ge=0)
    jasa_konstruksi: Optional[JasaKonstruksiInput] = None
    pengalihan_tanah_bangunan: Optional[PengalihanInput] = None
    is_jasa_akomodasi_penginapan: bool = False
    is_penghasilan_dibawah_ptkp: bool = False


class SumberPenghasilanInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    jenis: Literal[
        "GAJI", "GAJI_PENSIUN", "PEKERJAAN_BEBAS", "NPPN",
        "USAHA_UMKM", "UMKM", "USAHA_PEMBUKUAN", "PEMBUKUAN",
        "DIVIDEN", "DIVIDEN_MODAL", "PASIF_FINAL", "LUAR_NEGERI",
    ]
    bruto_tahunan: float = Field(default=0, ge=0)
    iuran_pensiun_tahunan: float = Field(default=0, ge=0)
    tarif_nppn_persen: float = Field(default=50.0, ge=0, le=100)
    biaya_fiskal_tahunan: float = Field(default=0, ge=0)
    bebas_investasi: bool = False
    is_umkm_final: bool = True
    neto_tahunan: float = Field(default=0, ge=0)


class TransaksiPPNInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    jenis: Literal[
        "LOKAL", "NILAI_LAIN", "MEWAH", "EKSPOR", "KMS",
        "BESARAN_TERTENTU", "KBL_DTP", "PMSE", "MASUKAN", "PEROLEHAN",
    ] = "LOKAL"
    nilai: Optional[float] = Field(default=None, ge=0)
    harga_jual: Optional[float] = Field(default=None, ge=0)
    tarif_ppnbm_persen: float = Field(default=0, ge=0, le=200)
    tarif_persen: float = Field(default=1.1, ge=0, le=100)
    tarif_dtp_persen: float = Field(default=10.0, ge=0, le=100)
    nilai_ppn_masukan: Optional[float] = Field(default=None, ge=0)
    faktur_lengkap: bool = True
    berhubungan_3m: bool = True
    bukan_sedan_station_wagon: bool = True
    usia_faktur_bulan: int = Field(default=1, ge=0, le=120)
    bukan_besaran_tertentu: bool = True


class TransaksiPotputInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pasal: Literal[
        "PPH_21_PESANGON", "PESANGON", "PPH_21_PENSIUN", "PENSIUN",
        "PPH_22", "PPH_23", "PPH_26", "PPH_15", "FINAL_4_2",
    ] = "FINAL_4_2"
    jenis_objek: str = Field(default="UMUM_20", min_length=1, max_length=80)
    bruto: float = Field(default=0, ge=0)
    tanpa_npwp: bool = False
    memiliki_skd_dgt: bool = False
    tarif_p3b_persen: float = Field(default=10.0, ge=0, le=100)
    pokok_deposito: float = Field(default=100_000_000.0, ge=0)


class KoreksiFiskalInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    jenis: Literal[
        "SUAP", "SUAP_GRATIFIKASI", "PASAL_9", "POSITIF", "NEGATIF",
        "PROMOSI", "PIUTANG", "NATURA", "SUMBANGAN", "DER", "VOKASI",
    ]
    nilai: float = Field(default=0, ge=0)
    ada_daftar_nominatif: bool = False
    memenuhi_syarat_pmk105: bool = False
    nilai_deductible: float = Field(default=0, ge=0)
    laba_fiskal_tahun_lalu: float = 0.0
    utang_rata_rata: float = Field(default=0, ge=0)
    modal_rata_rata: float = 0.0
    biaya_bunga: Optional[float] = Field(default=None, ge=0)
    disetujui: bool = True


class AsetFiskalInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    kelompok: Literal[
        "K1", "KELOMPOK_1", "K2", "KELOMPOK_2", "K3", "KELOMPOK_3", "K4", "KELOMPOK_4",
        "BANGUNAN_PERMANEN", "BANGUNAN_NON_PERMANEN",
        "TB_K1", "TB_K2", "TB_K3", "TB_K4",
    ] = "K1"
    metode: Literal["GL", "SM"] = "GL"
    harga_perolehan: float = Field(default=0, ge=0)
    nilai_sisa_buku: Optional[float] = Field(default=None, ge=0)
    bulan_pakai: int = Field(default=12, ge=1, le=12)
    tahun_akhir: bool = False
    penyusutan_komersial: float = Field(default=0, ge=0)


class KompensasiKerugianInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    usia_tahun: int = Field(default=1, ge=1, le=20)
    nilai_rugi: float = Field(default=0, ge=0)


class KreditPajakInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pph22: float = Field(default=0, ge=0)
    pph23: float = Field(default=0, ge=0)
    penghasilan_ln: float = Field(default=0, ge=0)
    pajak_dibayar_ln: float = Field(default=0, ge=0)
    pph25: float = Field(default=0, ge=0)


class TransferPricingInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    omzet: Optional[float] = Field(default=None, ge=0)
    afiliasi_barang: float = Field(default=0, ge=0)
    afiliasi_jasa: float = Field(default=0, ge=0)
    ada_transaksi_afiliasi: Optional[bool] = None
    afiliasi_tarif_rendah: bool = False
    omzet_grup_konsolidasi: float = Field(default=0, ge=0)


class PillarTwoInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    omzet_grup_eur: float = Field(default=0, ge=0)
    globe_income_idr: float = Field(default=0, ge=0)
    covered_taxes_idr: float = Field(default=0, ge=0)
    sbie_idr: float = Field(default=0, ge=0)


class ObjekPBBInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    jenis: Literal["P2", "P3L"] = "P2"
    sektor: Literal["PERKEBUNAN", "PERHUTANAN", "MIGAS", "PANAS_BUMI", "MINERBA", "LAINNYA"] = "PERKEBUNAN"
    njop: float = Field(default=0, ge=0)
    njoptkp: Optional[float] = Field(default=None, ge=0)
    njkp_persen: Optional[float] = Field(default=None, ge=0, le=100)
    tarif_persen: Optional[float] = Field(default=None, ge=0, le=100)
    wilayah: Optional[str] = Field(default=None, max_length=60)
    tarif_khusus: Optional[str] = Field(default=None, max_length=60)


class KendaraanInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    wilayah: Optional[str] = Field(default=None, max_length=60)
    njkb: float = Field(default=0, ge=0)
    bobot: float = Field(default=1.0, gt=0)
    urutan_kepemilikan: int = Field(default=1, ge=1, le=20)
    cc: int = Field(default=1500, ge=0)
    kepemilikan_badan: bool = False
    tarif_pkb_persen: Optional[float] = Field(default=None, ge=0, le=100)
    tarif_opsen_persen: Optional[float] = Field(default=None, ge=0, le=100)


class PropertiBPHTBInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    npop: float = Field(default=0, ge=0)
    npoptkp: Optional[float] = Field(default=None, ge=0)
    tarif_persen: Optional[float] = Field(default=None, ge=0, le=100)
    perolehan_waris_hibah: bool = False


class PajakDaerahLainInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    jenis: Literal[
        "BBNKB", "PBJT", "PBJT_UMUM", "PBJT_LISTRIK", "LISTRIK_INDUSTRI",
        "PBJT_HIBURAN", "HIBURAN_KHUSUS", "REKLAME", "PAT", "MBLB", "WALET", "ROKOK",
    ] = "PBJT"
    dasar_nilai: float = Field(default=0, ge=0)
    tarif_persen: Optional[float] = Field(default=None, ge=0, le=100)
    tarif_opsen_persen: Optional[float] = Field(default=None, ge=0, le=100)
    dihasilkan_sendiri: bool = False
    spa_kesehatan_tradisional: bool = False


class SanksiKUPInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    pasal: Literal["8_5A", "9_2B", "13_2B", "13_3C", "14_5A", "19"] = "13_2B"
    pokok_kurang_bayar: float = Field(default=0, ge=0)
    bulan_terlambat: float = Field(default=0, ge=0)
    suku_bunga_acuan: Optional[float] = Field(default=None, ge=0)


class ReasonRequest(BaseModel):
    """Payload PRD §9.3.3 (field di root, bukan di dalam `properties`)."""

    model_config = ConfigDict(extra="forbid")

    wp_id: str = Field(default="WP_SESSI_001", min_length=1, max_length=100, pattern=r"^[A-Za-z0-9_.-]+$")
    wp_kind: WP_KIND = "OrangPribadi"
    tahun_pajak: int = Field(default=2026, ge=2000, le=2100)

    # Domisili & zona NPPN
    pemda_id: Optional[str] = Field(default=None, max_length=80)
    kelompok_wilayah_nppn: Optional[ZONA_NPPN] = None
    kode_kbli: Optional[str] = Field(default=None, max_length=10, description="KBLI utama (wajib untuk Badan)")
    lokasi_provinsi_tax_allowance: Optional[str] = Field(default=None, max_length=80)

    # Multi-stream income
    pekerjaan_utama: Optional[PekerjaanInput] = None
    pekerjaan_sekunder: Optional[PekerjaanInput] = None

    # Orang pribadi
    is_kawin: bool = False
    has_jumlah_tanggungan: int = Field(default=0, ge=0, le=10)
    status_ptkp: Optional[STATUS_PTKP] = None
    is_pemberitahuan_nppn_tepat_waktu: bool = True
    is_penduduk_indonesia: bool = True
    is_subjek_luar_negeri: bool = False

    # Objek PBB-P2
    is_memiliki_objek_pbb: bool = False
    has_nilai_njop: float = Field(default=0, ge=0)
    has_njoptkp_pbb: Optional[float] = Field(default=None, ge=0)
    has_persentase_njop_pbb: Optional[float] = Field(default=None, ge=0, le=100)

    # Badan
    is_perseroan_terbuka: bool = False
    is_perseroan_perorangan: bool = False
    memiliki_keahlian_khusus: bool = Field(default=False, description="PT Perorangan yang didirikan OP dengan keahlian khusus (Pasal 57(2)b)")
    is_memilih_tarif_umum: bool = Field(default=False, description="Memilih tarif umum Pasal 17 (Pasal 57(2)a)")
    menerima_fasilitas_lain: bool = Field(default=False, description="Menerima fasilitas Pasal 31A / PP 94/2010 / KEK (Pasal 57(2)c)")
    omzet_gabungan_grup: Optional[float] = Field(default=None, ge=0, description="Omzet gabungan OP + seluruh PT Perorangan miliknya (Pasal 57(2)e)")
    tahun_terdaftar: Optional[int] = Field(default=None, ge=1900, le=2100, description="Tahun Pajak terdaftar (koperasi/badan)")
    has_persentase_saham_publik: float = Field(default=0, ge=0, le=100)
    has_jumlah_pemegang_saham_publik: Optional[int] = Field(default=None, ge=0)
    has_hari_terpenuhi_tbk: Optional[int] = Field(default=None, ge=0, le=366)
    is_industri_pionir: bool = False
    is_penanaman_modal_baru: bool = False
    has_surat_keterangan_fiskal: bool = False
    is_belum_pernah_putus_tax_holiday: bool = False
    has_nilai_investasi: float = Field(default=0, ge=0)
    is_bidang_usaha_tax_allowance: bool = False
    is_lokasi_provinsi_memenuhi_tax_allowance: bool = False
    is_industri_padat_karya: bool = False

    # Umum
    has_omzet_tahunan: Optional[float] = Field(default=None, ge=0)
    has_penghasilan_kena_pajak_tahunan: Optional[float] = Field(default=None, ge=0)
    has_penghasilan_bruto_bulanan: Optional[float] = Field(default=None, ge=0)
    is_umkm_pp55: bool = False
    tahun_mulai_pp55: Optional[int] = Field(default=None, ge=2000, le=2100)
    is_milik_pribadi: bool = False
    has_jumlah_kendaraan: int = Field(default=0, ge=0)
    has_kapasitas_mesin_cc: Optional[int] = Field(default=None, ge=0)
    is_domisili_dki: bool = False
    is_usaha_spa_kesehatan_tradisional: bool = False
    is_usaha_hiburan_spa_umum: bool = False
    is_penerima_penghasilan_pph23_jasa_sewa: bool = False
    is_penerima_penghasilan_pph23_modal: bool = False
    is_bank_penerima_penghasilan: bool = False

    # PPN
    has_dpp_ppn: Optional[float] = Field(default=None, ge=0)
    is_penyerahan_bkp_mewah: bool = False
    is_penyerahan_non_mewah_ppn: bool = False
    is_penyerahan_bkp_strategis: bool = False

    # Kredit pajak
    kredit_pajak_1721a1: float = Field(default=0, ge=0)
    jumlah_bukti_potong: Optional[int] = Field(default=None, ge=0)

    # Kepatuhan / sanksi
    is_terlambat_lapor_spt: bool = False
    is_terlambat_lapor_spt_masa_ppn: bool = False
    is_kurang_bayar_skpkb: bool = False
    is_tidak_setor_pajak_dipungut: bool = False
    is_keberatan_ditolak: bool = False
    is_banding_ditolak: bool = False
    is_dikecualikan_denda_spt: bool = False

    # Deteksi risiko (RP-01..RP-10) & CBR
    is_terdaftar_pkp: bool = True
    is_pisah_harta: bool = False
    omzet_pasangan: float = Field(default=0, ge=0)
    is_membebankan_suap_gratifikasi: bool = False
    has_selisih_ekualisasi: bool = False
    is_tidak_memotong_pph_pihak_ketiga: bool = False
    cbr_kueri: Optional[str] = Field(default=None, max_length=500)
    cbr_klaster: Optional[Literal["pph_badan", "pph_potput", "kup_gugatan", "ppn", "kepabeanan_cukai", "pbb"]] = None

    # PPh Final Pasal 4(2)
    penghasilan_final: Optional[PenghasilanFinalInput] = None

    # Override NPPN (dipakai bila KBLI tidak punya tarif norma)
    persentase_nppn: Optional[float] = Field(default=None, ge=0, le=100)

    # Entitas & properti tambahan untuk 6 domain lengkap SWRL
    laba_komersial: Optional[float] = None
    is_sektor_pph21_dtp: bool = False
    is_ekspor_jasa_murni: bool = False
    is_memilih_nppn: bool = False
    is_masa_pp55_habis: bool = False
    is_ekspor_bkp_ppn: bool = False
    tarif_ppnbm_persen: float = Field(default=0, ge=0, le=200)
    is_bpt_reinvested: bool = False
    tarif_bpt_persen: Optional[float] = Field(default=None, ge=0, le=100)
    tarif_pbb_persen_input: Optional[float] = Field(default=None, ge=0, le=100)
    biaya_suap_gratifikasi_idr: float = Field(default=0, ge=0)
    selisih_ekualisasi_idr: float = Field(default=0, ge=0)
    objek_potput_belum_potong_idr: float = Field(default=0, ge=0)
    bulan_terlambat_spt: float = Field(default=0, ge=0)
    has_jumlah_pt_perorangan_dimiliki: int = Field(default=0, ge=0)
    has_omzet_op_pemilik_ptp: float = Field(default=0, ge=0)
    has_omzet_pt_perorangan_dimiliki: float = Field(default=0, ge=0)

    sumber_penghasilan: Optional[List[SumberPenghasilanInput]] = None
    transaksi_ppn: Optional[List[TransaksiPPNInput]] = None
    transaksi_potput: Optional[List[TransaksiPotputInput]] = None
    koreksi_fiskal: Optional[List[KoreksiFiskalInput]] = None
    aset_fiskal: Optional[List[AsetFiskalInput]] = None
    kompensasi_kerugian: Optional[List[KompensasiKerugianInput]] = None
    kredit_pajak: Optional[KreditPajakInput] = None
    transfer_pricing: Optional[TransferPricingInput] = None
    pillar_two: Optional[PillarTwoInput] = None
    objek_pbb: Optional[List[ObjekPBBInput]] = None
    kendaraan: Optional[List[KendaraanInput]] = None
    properti_bphtb: Optional[List[PropertiBPHTBInput]] = None
    pajak_daerah_lain: Optional[List[PajakDaerahLainInput]] = None
    sanksi_kup: Optional[List[SanksiKUPInput]] = None


# --------------------------------------------------------------------------------------
# Request -> internal properties (camelCase untuk engine/ontology)
# --------------------------------------------------------------------------------------
def _job_for(engine, pekerjaan: Optional[PekerjaanInput]) -> Optional[str]:
    if pekerjaan is None:
        return None
    if pekerjaan.kbli:
        info = engine.lookup_kbli(pekerjaan.kbli)
        if info and info.get("terkait_jenis_pekerjaan"):
            return info["terkait_jenis_pekerjaan"]
    return _JENIS_TO_JOB[pekerjaan.jenis]


def _is_employee(p: Optional[PekerjaanInput]) -> bool:
    return p is not None and p.jenis in ("PEGAWAI_TETAP", "PEGAWAI_TIDAK_TETAP", "PESERTA_KEGIATAN")


def _annual_gross(p: Optional[PekerjaanInput]) -> float:
    if p is None:
        return 0.0
    if p.gaji_bulanan:
        return float(p.gaji_bulanan) * 12.0
    return float(p.omzet_tahunan or 0.0)


def _biaya_jabatan(gross_annual: float) -> float:
    """Biaya jabatan 5% dari bruto, maksimum Rp6.000.000/tahun (UU PPh Pasal 21)."""
    return min(gross_annual * 0.05, 6_000_000.0)


def _nppn_for(
    engine,
    pekerjaan: Optional[PekerjaanInput],
    zona: Optional[str],
    override: Optional[float],
) -> dict:
    """Lookup tarif persentase NPPN dari graf KBLI SKOS + pemetaan kelompok PER-17/PJ/2015."""
    if pekerjaan is None or not pekerjaan.omzet_tahunan:
        return {"status": "TIDAK_RELEVAN"}
    if override is not None:
        return {
            "status": "TERSEDIA",
            "persentase_norma": float(override),
            "sumber_norma": "input_pengguna",
        }
    if not pekerjaan.kbli:
        return {"status": "TIDAK_TERSEDIA", "alasan": "KBLI pekerjaan belum diisi."}
    info = engine.lookup_kbli(pekerjaan.kbli)
    if not info:
        return {"status": "TIDAK_TERSEDIA", "alasan": f"KBLI {pekerjaan.kbli} tidak ditemukan di katalog SKOS."}
    pct = (info.get("nppn_op") or {}).get(zona or "Daerah_Lain")
    if pct is None:
        mapping = _NPPN_KELOMPOK.get(str(pekerjaan.kbli).strip())
        if mapping:
            grup = engine.lookup_kbli(mapping["kelompok"])
            pct_grup = ((grup or {}).get("nppn_op") or {}).get(zona or "Daerah_Lain")
            if pct_grup is not None:
                return {
                    "status": "TERSEDIA",
                    "persentase_norma": float(pct_grup),
                    "sumber_norma": f"kelompok {mapping['kelompok']} (dipetakan dari KBLI {pekerjaan.kbli})",
                    "catatan": mapping.get("catatan"),
                }
        return {
            "status": "TIDAK_TERSEDIA",
            "alasan": (
                f"Lampiran NPPN tidak memuat persentase untuk KBLI {pekerjaan.kbli} "
                f"pada zona {zona or 'Daerah_Lain'}. Isi `persentase_nppn` secara manual."
            ),
        }
    return {"status": "TERSEDIA", "persentase_norma": float(pct), "sumber_norma": f"KBLI {pekerjaan.kbli} ({zona})"}


def resolve_ptkp_status(req: ReasonRequest) -> str:
    if req.status_ptkp:
        return req.status_ptkp
    tanggungan = min(max(req.has_jumlah_tanggungan, 0), 3)
    return f"{'K' if req.is_kawin else 'TK'}/{tanggungan}"


def to_internal(engine, req: ReasonRequest) -> Tuple[str, Dict[str, Any], Dict[str, Any]]:
    """Kembalikan (wp_kind, props_internal, ctx) — ctx dipakai untuk menyusun respons v2."""
    props: Dict[str, Any] = {}

    zona_internal: Optional[str] = None
    if req.kelompok_wilayah_nppn:
        zona_internal = _ZONA_TO_INTERNAL[req.kelompok_wilayah_nppn]
    elif req.pemda_id:
        try:
            info = engine.lookup_pemda(req.pemda_id)
            if info:
                zona_internal = info.get("nppn_wilayah_kelompok")
        except FileNotFoundError:
            zona_internal = None

    if req.pemda_id:
        props["pemdaId"] = req.pemda_id
    if zona_internal and req.wp_kind == "OrangPribadi":
        props["kelompokWilayahNPPN"] = zona_internal

    # Pekerjaan: kumpulkan seluruh jenis pekerjaan (multi-peran aman di OWL)
    jobs: List[str] = []
    for p in (req.pekerjaan_utama, req.pekerjaan_sekunder):
        job = _job_for(engine, p)
        if job and job not in jobs:
            jobs.append(job)
    if jobs and req.wp_kind == "OrangPribadi":
        props["memilikiPekerjaan"] = jobs

    kbli_utama = req.kode_kbli or (req.pekerjaan_utama.kbli if req.pekerjaan_utama else None)
    if kbli_utama:
        props["kodeKBLI"] = kbli_utama
    if req.lokasi_provinsi_tax_allowance:
        props["lokasiProvinsiTaxAllowance"] = req.lokasi_provinsi_tax_allowance

    utama, sekunder = req.pekerjaan_utama, req.pekerjaan_sekunder
    omzet_bisnis = 0.0
    if utama is not None and (not _is_employee(utama) or req.wp_kind != "OrangPribadi"):
        omzet_bisnis += float(utama.omzet_tahunan or 0.0)
    if sekunder is not None:
        omzet_bisnis += float(sekunder.omzet_tahunan or 0.0)
    omzet_total = float(req.has_omzet_tahunan) if req.has_omzet_tahunan is not None else omzet_bisnis
    if omzet_total > 0:
        props["hasOmzetTahunan"] = omzet_total

    bruto_bulanan = req.has_penghasilan_bruto_bulanan
    if bruto_bulanan is None and utama is not None and utama.gaji_bulanan:
        bruto_bulanan = float(utama.gaji_bulanan)
    if bruto_bulanan:
        if req.wp_kind == "OrangPribadi":
            props["hasPenghasilanBrutoBulanan"] = bruto_bulanan

    # PTKP & lookup NPPN (dipakai untuk materialisasi entitas ke SWRL; 0 kalkulasi di Python)
    ptkp_status = resolve_ptkp_status(req) if req.wp_kind == "OrangPribadi" else None
    ptkp_table = engine.get_ptkp_table() if req.wp_kind == "OrangPribadi" else {}
    ptkp_nominal = float((ptkp_table.get(ptkp_status or "") or {}).get("nominal") or 0.0)

    if req.has_penghasilan_kena_pajak_tahunan is not None:
        props["hasPenghasilanKenaPajakTahunan"] = float(req.has_penghasilan_kena_pajak_tahunan)

    # Flag boolean & angka untuk entitas/risiko SWRL (disiapkan sebagai input faktual, tanpa kalkulasi rumus)
    props.update({
        "isPKP": bool(req.is_terdaftar_pkp),
        "isEksporJasaMurni": bool(req.is_ekspor_jasa_murni),
        "isMemilihNPPN": bool(req.is_memilih_nppn),
        "isMasaPP55Habis": bool(req.is_masa_pp55_habis),
        "isStatusPHMT": bool(req.is_pisah_harta),
        "hasOmzetPasanganIDR": float(req.omzet_pasangan or 0.0),
        "isMembebankanSuapFlag": bool(req.is_membebankan_suap_gratifikasi),
        "hasBiayaSuapGratifikasiIDR": float(req.biaya_suap_gratifikasi_idr or 0.0),
        "hasBulanTerlambatSPTWP": float(req.bulan_terlambat_spt or 0.0),
        "isSelisihEkualisasiFlag": bool(req.has_selisih_ekualisasi),
        "hasSelisihEkualisasiIDR": float(req.selisih_ekualisasi_idr or 0.0),
        "isTidakMemotongPotputFlag": bool(req.is_tidak_memotong_pph_pihak_ketiga),
        "hasObjekPotputBelumPotongIDR": float(req.objek_potput_belum_potong_idr or 0.0),
        "hasJumlahPTPeroranganDimiliki": int(req.has_jumlah_pt_perorangan_dimiliki or 0),
        "isPekerjaanBebasFlag": any(
            p.jenis == "PEKERJA_BEBAS" for p in (utama, sekunder) if p is not None
        ) or bool(req.wp_kind == "PT" and req.memiliki_keahlian_khusus),
    })
    if req.omzet_gabungan_grup is not None:
        props["hasOmzetGrupOPPTP"] = float(req.omzet_gabungan_grup)
    if req.wp_kind == "OrangPribadi":
        props["isSektorPPh21DTP"] = bool(req.is_sektor_pph21_dtp)
    else:
        if req.laba_komersial is not None:
            props["hasLabaKomersial"] = float(req.laba_komersial)
        elif req.koreksi_fiskal or req.aset_fiskal or req.kompensasi_kerugian:
            props["hasLabaKomersial"] = 0.0
        if req.wp_kind in ("BUT", "BadanUsahaTetap"):
            props["isBPTReinvested"] = bool(req.is_bpt_reinvested)
            if req.tarif_bpt_persen is not None:
                props["hasTarifBPTPersen"] = float(req.tarif_bpt_persen)
    if req.is_ekspor_bkp_ppn:
        props["isEksporBKP_PPN"] = True
    if req.tarif_ppnbm_persen:
        props["hasTarifPPnBMPersen"] = float(req.tarif_ppnbm_persen)
    if req.tarif_pbb_persen_input is not None:
        props["hasTarifPBBP2Input"] = float(req.tarif_pbb_persen_input)

    # Bendera & angka umum (dipisah per domain properti agar tidak melanggar disjointness OWL)
    props.update({
        "isUMKM_PP55": bool(req.is_umkm_pp55),
        "hasNPWP": True,
        "isMilikPribadi": bool(req.is_milik_pribadi),
        "hasJumlahKendaraan": int(req.has_jumlah_kendaraan),
        "isPenyerahanBKP_Mewah": bool(req.is_penyerahan_bkp_mewah),
        "isPenyerahanNonMewahPPN": bool(req.is_penyerahan_non_mewah_ppn),
        "isPenyerahanBKPStrategis": bool(req.is_penyerahan_bkp_strategis),
        "isTerlambatLaporSPT": bool(req.is_terlambat_lapor_spt),
        "isTerlambatLaporSPTMasaPPN": bool(req.is_terlambat_lapor_spt_masa_ppn),
        "isKurangBayarSKPKB": bool(req.is_kurang_bayar_skpkb),
        "isTidakSetorPajakDipungut": bool(req.is_tidak_setor_pajak_dipungut),
        "isKeberatanDitolak": bool(req.is_keberatan_ditolak),
        "isBandingDitolak": bool(req.is_banding_ditolak),
        "isDikecualikanDendaSPT": bool(req.is_dikecualikan_denda_spt),
        "isMemilikiObjekPBB": bool(req.is_memiliki_objek_pbb),
        "hasNilaiNJOP": float(req.has_nilai_njop),
        "isDomisiliDKI": bool(req.is_domisili_dki),
        "isUsahaSpaKesehatanTradisional": bool(req.is_usaha_spa_kesehatan_tradisional),
        "isUsahaHiburanSpaUmum": bool(req.is_usaha_hiburan_spa_umum),
        "isPenerimaPenghasilanPPh23_JasaSewa": bool(req.is_penerima_penghasilan_pph23_jasa_sewa),
        "isPenerimaPenghasilanPPh23_Modal": bool(req.is_penerima_penghasilan_pph23_modal),
        "isBankPenerimaPenghasilan": bool(req.is_bank_penerima_penghasilan),
    })
    if req.wp_kind == "OrangPribadi":
        props.update({
            "isSubjekLuarNegeri": bool(req.is_subjek_luar_negeri),
            "isPendudukIndonesia": bool(req.is_penduduk_indonesia),
            "isKawin": bool(req.is_kawin),
            "hasJumlahTanggungan": int(req.has_jumlah_tanggungan),
            "isPemberitahuanNPPNTepatWaktu": bool(req.is_pemberitahuan_nppn_tepat_waktu),
        })
    else:
        props.update({
            "isPerseroanTerbuka": bool(req.is_perseroan_terbuka),
            "hasPersentaseSahamPublik": float(req.has_persentase_saham_publik),
        })
        if req.wp_kind == "PT":
            props["isPerseroanPerorangan"] = bool(req.is_perseroan_perorangan)
        # Flag yang punya deteksi otomatis dari KBLI hanya dikirim bila True,
        # agar engine dapat menyimpulkannya dari kodeKBLI (bukan terkunci False).
        for key, val in (
            ("isIndustriPionir", req.is_industri_pionir),
            ("isPenanamanModalBaru", req.is_penanaman_modal_baru),
            ("hasSuratKeteranganFiskal", req.has_surat_keterangan_fiskal),
            ("isBelumPernahPutusTaxHoliday", req.is_belum_pernah_putus_tax_holiday),
            ("isBidangUsahaTaxAllowance", req.is_bidang_usaha_tax_allowance),
            ("isLokasiProvinsiMemenuhiTaxAllowance", req.is_lokasi_provinsi_memenuhi_tax_allowance),
            ("isIndustriPadatKarya", req.is_industri_padat_karya),
        ):
            if not val:
                continue
            if req.wp_kind in ("BUT", "BadanUsahaTetap") and key in (
                "isBidangUsahaTaxAllowance",
                "isLokasiProvinsiMemenuhiTaxAllowance",
                "isIndustriPadatKarya",
            ):
                continue  # domain BadanDalamNegeri -> BUT disjoint (cegah kontradiksi)
            props[key] = True
        if req.has_nilai_investasi:
            props["hasNilaiInvestasi"] = float(req.has_nilai_investasi)
    if req.has_njoptkp_pbb is not None:
        props["hasNJOPTKP_PBB"] = float(req.has_njoptkp_pbb)
    if req.has_persentase_njop_pbb is not None:
        props["hasPersentaseNJOP_PBB"] = float(req.has_persentase_njop_pbb)
    if req.has_kapasitas_mesin_cc is not None:
        props["hasKapasitasMesinCC"] = int(req.has_kapasitas_mesin_cc)
    if req.wp_kind != "OrangPribadi" and req.has_jumlah_pemegang_saham_publik is not None:
        props["hasJumlahPemegangSahamPublik"] = int(req.has_jumlah_pemegang_saham_publik)
    if req.wp_kind != "OrangPribadi" and req.has_hari_terpenuhi_tbk is not None:
        props["hasHariTerpenuhiTbk"] = int(req.has_hari_terpenuhi_tbk)
    if req.has_dpp_ppn is not None:
        props["hasDPP_PPN"] = float(req.has_dpp_ppn)

    if req.penghasilan_final:
        pf = req.penghasilan_final
        finals: List[str] = []
        if pf.sewa_tanah_bangunan > 0:
            finals.append("Jenis_SewaTanahBangunan")
            props["hasNilaiSewaTanahBangunanTahunan"] = pf.sewa_tanah_bangunan
        if pf.bunga_deposito > 0:
            finals.append("Jenis_BungaDepositoTabungan")
            props["hasBungaDepositoTabunganTahunan"] = pf.bunga_deposito
        if pf.pokok_deposito > 0:
            props["hasPokokDepositoTabungan"] = pf.pokok_deposito
        if pf.jasa_konstruksi:
            finals.append(_KONSTRUKSI_TO_JENIS[pf.jasa_konstruksi.jenis])
            props["hasNilaiBrutoJasaKonstruksi"] = pf.jasa_konstruksi.nilai_bruto
        if pf.pengalihan_tanah_bangunan:
            finals.append(_PENGALIHAN_TO_JENIS[pf.pengalihan_tanah_bangunan.jenis])
            props["hasNilaiPengalihanTanahBangunan"] = pf.pengalihan_tanah_bangunan.nilai
        props["isJasaAkomodasiPenginapan"] = bool(pf.is_jasa_akomodasi_penginapan)
        if req.wp_kind == "OrangPribadi":
            props["isPenghasilanDibawahPTKP"] = bool(pf.is_penghasilan_dibawah_ptkp)
        if finals:
            props["memilikiPenghasilanFinal"] = finals

    nppn_lookup = _nppn_for(engine, sekunder, zona_internal, req.persentase_nppn)
    entities: Dict[str, Any] = {}

    if req.sumber_penghasilan:
        entities["sumber_penghasilan"] = [s.model_dump() for s in req.sumber_penghasilan]
    elif (
        req.wp_kind == "OrangPribadi"
        and utama is not None
        and utama.jenis == "PEKERJA_BEBAS"
        and sekunder is None
        and not req.is_umkm_pp55
        and req.is_pemberitahuan_nppn_tepat_waktu
    ):
        u_nppn = _nppn_for(engine, utama, zona_internal, req.persentase_nppn)
        if u_nppn.get("status") == "TERSEDIA" and float(utama.omzet_tahunan or 0.0) > 0:
            entities["sumber_penghasilan"] = [{
                "jenis": "PEKERJAAN_BEBAS",
                "bruto_tahunan": float(utama.omzet_tahunan or 0.0),
                "tarif_nppn_persen": float(u_nppn["persentase_norma"]),
            }]

    if sekunder is not None:
        if req.wp_kind == "OrangPribadi":
            jenis_pp55 = "OP"
        elif req.wp_kind == "PT":
            jenis_pp55 = "PT_Perorangan" if req.is_perseroan_perorangan else "PT_Biasa"
        elif req.wp_kind in ("BUT", "BadanUsahaTetap"):
            jenis_pp55 = "BUT"
        elif req.wp_kind == "Badan":
            jenis_pp55 = "PT_Biasa"
        else:
            jenis_pp55 = req.wp_kind

        omz_sek = float(sekunder.omzet_tahunan or 0.0)
        entities["pp55"] = {
            "jenis_wp": jenis_pp55,
            "status_kawin": "PH_MT" if req.is_pisah_harta else "KK",
            "omzet_wp": omz_sek,
            "omzet_pasangan": float(req.omzet_pasangan or 0.0),
            "omzet_pt_perorangan": float(req.has_omzet_pt_perorangan_dimiliki or 0.0),
            "omzet_op_pemilik": float(req.has_omzet_op_pemilik_ptp or 0.0),
            "omzet_gabungan_explicit": float(req.omzet_gabungan_grup) if req.omzet_gabungan_grup is not None else None,
            "tahun_pajak": int(req.tahun_pajak),
            "tahun_mulai_pp55": req.tahun_mulai_pp55,
            "tahun_terdaftar": req.tahun_terdaftar,
            "use_no_default_end": True,
            "is_bukan_usaha": sekunder.jenis not in ("USAHA_UMKM", "PEKERJA_BEBAS"),
            "is_pekerjaan_bebas_sekunder": sekunder.jenis == "PEKERJA_BEBAS",
            "memilih_tarif_umum": bool(req.is_memilih_tarif_umum),
            "pt_perorangan_jasa_khusus": bool(req.wp_kind == "PT" and req.is_perseroan_perorangan and req.memiliki_keahlian_khusus),
            "fasilitas_lain": bool(req.menerima_fasilitas_lain),
        }

        if sekunder.jenis in ("USAHA_UMKM", "PEKERJA_BEBAS"):
            biaya_sek = float(sekunder.hpp_tahunan or 0.0) + float(sekunder.biaya_operasional_tahunan or 0.0)
            entities["komparasi"] = [
                {
                    "skema": "PP55",
                    "is_badan": False,
                    "bebas_500jt": False,
                    "omzet": omz_sek,
                    "ptkp": 0.0,
                },
                {
                    "skema": "NPPN",
                    "is_badan": False,
                    "tersedia": nppn_lookup.get("status") == "TERSEDIA",
                    "omzet": omz_sek,
                    "tarif_nppn_persen": float(nppn_lookup.get("persentase_norma") or 0.0),
                    "neto_lain": 0.0,
                    "ptkp": 0.0,
                },
                {
                    "skema": "PEMBUKUAN",
                    "is_badan": False,
                    "tersedia": True,
                    "omzet": omz_sek,
                    "biaya_usaha": biaya_sek,
                    "neto_lain": 0.0,
                    "ptkp": 0.0,
                },
            ]

    if req.wp_kind == "OrangPribadi":
        is_emp = _is_employee(utama)
        bruto_u = _annual_gross(utama) if is_emp else float((utama.omzet_tahunan or 0.0) if utama else 0.0)
        biaya_u = 0.0 if (is_emp or utama is None) else float((utama.hpp_tahunan or 0.0) + (utama.biaya_operasional_tahunan or 0.0))
        ambil_sek_wp = bool(sekunder is not None and "komparasi" in entities)
        entities["rekonsiliasi"] = [
            {
                "mode": "benar",
                "dari_input_neto": True,
                "utama_pegawai": is_emp,
                "tanpa_biaya_jabatan": False,
                "bruto_utama": bruto_u,
                "biaya_utama": biaya_u,
                "ambil_neto_sekunder_dari_wp": ambil_sek_wp,
                "neto_sekunder": 0.0,
                "ptkp": ptkp_nominal,
                "kredit_pph21": float(req.kredit_pajak_1721a1 or 0.0),
            },
            {
                "mode": "prd",
                "dari_input_neto": True,
                "utama_pegawai": is_emp,
                "tanpa_biaya_jabatan": True,
                "bruto_utama": bruto_u,
                "biaya_utama": biaya_u,
                "ambil_neto_sekunder_dari_wp": ambil_sek_wp,
                "neto_sekunder": 0.0,
                "ptkp": ptkp_nominal,
                "kredit_pph21": float(req.kredit_pajak_1721a1 or 0.0),
            },
        ]

    # Teruskan entitas 6 domain baru bila diberikan oleh payload
    for key, val in (
        ("transaksi_ppn", req.transaksi_ppn),
        ("transaksi_potput", req.transaksi_potput),
        ("koreksi_fiskal", req.koreksi_fiskal),
        ("aset_fiskal", req.aset_fiskal),
        ("kompensasi_kerugian", req.kompensasi_kerugian),
        ("objek_pbb", req.objek_pbb),
        ("kendaraan", req.kendaraan),
        ("properti_bphtb", req.properti_bphtb),
        ("pajak_daerah_lain", req.pajak_daerah_lain),
        ("sanksi_kup", req.sanksi_kup),
    ):
        if val:
            dumped = []
            for item in val:
                d = item.model_dump(exclude_none=True)
                if key == "transaksi_ppn" and d.get("nilai") is None and d.get("harga_jual") is None:
                    d["nilai"] = 0.0
                dumped.append(d)
            entities[key] = dumped

    for key, val in (
        ("kredit_pajak", req.kredit_pajak),
        ("transfer_pricing", req.transfer_pricing),
        ("pillar_two", req.pillar_two),
    ):
        if val is not None:
            entities[key] = val.model_dump(exclude_none=True)

    ctx = {
        "ptkp_status": ptkp_status,
        "ptkp_nominal": ptkp_nominal,
        "omzet_bisnis": omzet_bisnis,
        "utama": utama,
        "sekunder": sekunder,
        "zona_nppn": zona_internal,
        "nppn_lookup": nppn_lookup,
        "gaji_bruto_bulanan": float(bruto_bulanan) if bruto_bulanan else None,
        "entities": entities,
    }

    return req.wp_kind, props, ctx


# --------------------------------------------------------------------------------------
# Penyajian hasil PP 55, Komparasi 3 Skema & Rekonsiliasi dari output SWRL (0 math Python)
# --------------------------------------------------------------------------------------
_PP55_REFS_PATH = Path(__file__).with_name("pp55_rules.json")
_PP55_REFS: Dict[str, Any] = (
    json.loads(_PP55_REFS_PATH.read_text(encoding="utf-8")) if _PP55_REFS_PATH.exists() else {}
)


def _format_pp55_from_swrl(req: ReasonRequest, sekunder: Optional[PekerjaanInput], swrl_pp55: Optional[dict]) -> dict:
    """Bangun struktur `pp55` & dasar hukum dari kode putusan SWRL (`EvaluasiPP55`)."""
    refs = _PP55_REFS
    dasar_umum = [refs["pasal_57_1"]] if refs.get("pasal_57_1") else []
    if sekunder is None:
        return {"status": "TIDAK_RELEVAN", "alasan": "Tidak ada penghasilan sekunder dari usaha.", "dasar_hukum": []}
    if not swrl_pp55:
        return {"status": "TIDAK_RELEVAN", "alasan": "Evaluasi PP 55 tidak dijalankan.", "dasar_hukum": []}

    kode = str(swrl_pp55.get("alasan_kode") or "")
    status = str(swrl_pp55.get("status_kode") or ("LAYAK" if swrl_pp55.get("eligible") else "DISKUALIFIKASI"))
    end_yr = swrl_pp55.get("tahun_selesai")
    agg = float(swrl_pp55.get("omzet_agregat") or 0.0)
    omz = float(sekunder.omzet_tahunan or 0.0)

    alasan_map = {
        "TIDAK_RELEVAN": ("Bukan penghasilan usaha.", []),
        "PASAL_56_3A_PEKERJAAN_BEBAS": (
            "Pasal 56(3)a PP 55/2022: penghasilan pekerjaan bebas dikecualikan dari PPh Final 0,5%.",
            [refs["pasal_57_2b"]] if refs.get("pasal_57_2b") else [],
        ),
        "PASAL_57_2D_BUT": (
            "Pasal 57(2)d PP 55/2022 jo. PP 20/2026: bentuk usaha tetap dikecualikan.",
            [refs["pasal_57_2d"]] if refs.get("pasal_57_2d") else [],
        ),
        "PASAL_57_2A_MEMILIH_UMUM": (
            "Pasal 57(2)a: Wajib Pajak memilih dikenai tarif umum Pasal 17.",
            [refs["pasal_57_2a"]] if refs.get("pasal_57_2a") else [],
        ),
        "PASAL_57_2C_FASILITAS_LAIN": (
            "Pasal 57(2)c: menerima fasilitas PPh lain (Pasal 31A / PP 94/2010 / KEK).",
            [refs["pasal_57_2c"]] if refs.get("pasal_57_2c") else [],
        ),
        "PASAL_57_2B_PEKERJAAN_BEBAS": (
            "Pasal 57(2)b: perseroan perorangan milik OP dengan keahlian khusus (jasa sejenis pekerjaan bebas).",
            [refs["pasal_57_2b"]] if refs.get("pasal_57_2b") else [],
        ),
        "PASAL_57_1_OMZET_MELEBIHI_4_8M": (
            f"Peredaran bruto Rp{omz:,.0f} melebihi batas Rp4,800,000,000 (Pasal 57(1)).",
            dasar_umum,
        ),
        "PASAL_57_2E_AMBANG_4_8M": (
            f"Pasal 57(2)e: omzet gabungan Wajib Pajak orang pribadi beserta seluruh perseroan perorangan miliknya Rp{agg:,.0f} melebihi Rp4.800.000.000.",
            [refs["pasal_57_2e"]] if refs.get("pasal_57_2e") else [],
        ),
        "PASAL_57_2F_MASA_KOPERASI_HABIS": (
            f"Pasal 57(2)f: koperasi telah melewati {int(refs.get('koperasi_batas_tahun') or 4)} Tahun Pajak sejak Tahun Pajak terdaftar ({req.tahun_terdaftar}).",
            [refs["pasal_57_2f"]] if refs.get("pasal_57_2f") else [],
        ),
        "PASAL_57_1_NON_SUBJEK_BUTUH_PERALIHAN": (
            "Pasal 57(1) hanya mencakup OP, perseroan perorangan, dan koperasi. Bentuk badan ini hanya dapat melanjutkan masa peralihan bila jangka waktu lama belum berakhir — isi `tahun_mulai_pp55`.",
            dasar_umum,
        ),
        "MASA_PERALIHAN_BERAKHIR": (
            f"Masa peralihan berakhir pada Tahun Pajak {end_yr}; Tahun Pajak {req.tahun_pajak} dikenai tarif umum.",
            [refs["pasal_57_4"]] if refs.get("pasal_57_4") else dasar_umum,
        ),
        "MASIH_MASA_PERALIHAN_PP55": (
            f"Masih dalam masa peralihan PP 55/2022 (berakhir Tahun Pajak {end_yr}).",
            dasar_umum,
        ),
        "PASAL_II_PERALIHAN_2025_2026": (
            f"Pasal II PP 20/2026: masa final lama berakhir {end_yr}, diperpanjang untuk Tahun Pajak 2025–2026.",
            [refs["peralihan_a1"]] if refs.get("peralihan_a1") else dasar_umum,
        ),
        "PASAL_II_PERALIHAN_KOPERASI_2029": (
            "Pasal II PP 20/2026: masa peralihan koperasi berlaku hingga Tahun Pajak 2029.",
            [refs["peralihan_a1"]] if refs.get("peralihan_a1") else dasar_umum,
        ),
        "PASAL_59_DIHAPUS_PERLU_VERIFIKASI": (
            f"Masa final lama berakhir {end_yr}. Pasal 59 PP 55/2022 dihapus oleh PP 20/2026; batas waktu baru tidak lagi diatur eksplisit — verifikasi dengan KPP.",
            dasar_umum,
        ),
        "MEMENUHI_PP55_TANPA_BATAS_PASAL_59": (
            "Memenuhi syarat omzet; masa berlaku tidak lagi dibatasi eksplisit (Pasal 59 dihapus oleh PP 20/2026).",
            dasar_umum,
        ),
        "MEMENUHI_PP55_PP20": (
            "Memenuhi syarat omzet dan tidak termasuk pengecualian Pasal 57(2).",
            dasar_umum,
        ),
        "MASA_BERLAKU_HABIS": (
            f"Masa berlaku PP 55 berakhir pada Tahun Pajak {end_yr}; Tahun Pajak {req.tahun_pajak} dikenai tarif umum.",
            [refs["pasal_57_4"]] if refs.get("pasal_57_4") else dasar_umum,
        ),
    }
    alasan_txt, dasar = alasan_map.get(kode, (kode or "Evaluasi PP 55 selesai.", dasar_umum))
    out: Dict[str, Any] = {"status": status, "alasan": alasan_txt, "dasar_hukum": dasar}
    if kode == "MEMENUHI_PP55_TANPA_BATAS_PASAL_59":
        out["catatan"] = "Isi tahun_mulai_pp55 bila ingin menguji masa peralihan 2024/2025."
    return out


_TARIF_CACHE: Dict[str, float] = {}


def _tarif_persen(engine, katalog_id: str) -> float:
    """Ambil tarif dari katalog ontologi (`rule_map.json` / graf OWL), 0% hardcode."""
    if katalog_id in _TARIF_CACHE:
        return _TARIF_CACHE[katalog_id]
    g = engine.get_ontology_graph()
    q = f"""
    PREFIX kbr: <http://www.semanticweb.org/ontology/kbr_pajak#>
    SELECT ?pct WHERE {{ kbr:{katalog_id} kbr:hasTarifPersen ?pct . }}
    """
    for row in g.query(q):
        _TARIF_CACHE[katalog_id] = float(row.pct)
        return _TARIF_CACHE[katalog_id]
    cat_entry = engine.get_catalog().get(katalog_id) or {}
    pct = float(cat_entry.get("tarif_pct") or 0.0)
    _TARIF_CACHE[katalog_id] = pct
    return pct


def _format_komparasi_from_swrl(
    engine,
    sekunder: Optional[PekerjaanInput],
    nppn: dict,
    pp55: dict,
    swrl_komp: Optional[List[dict]],
    computed: Dict[str, Any],
) -> dict:
    """Bangun respons `komparasi_skema` langsung dari triple SWRL (`SkemaKomparasi` + pilihan SWRL)."""
    if sekunder is None or not swrl_komp:
        return {"objek_komparasi": "penghasilan_sekunder", "status": "TIDAK_RELEVAN"}

    by_skema = {row["skema"]: row for row in swrl_komp}
    pb = by_skema.get("SkemaPembukuan") or {}
    np = by_skema.get("SkemaNPPN") or {}
    pp = by_skema.get("SkemaPP55") or {}

    omzet = float(sekunder.omzet_tahunan or 0.0)
    hpp = float(sekunder.hpp_tahunan or 0.0)
    biaya = float(sekunder.biaya_operasional_tahunan or 0.0)

    neto_pembukuan = round(float(pb.get("neto") or 0.0), 2)
    pph_pembukuan = round(float(pb.get("pph") or 0.0), 2)

    nppn_avail = nppn.get("status") == "TERSEDIA"
    neto_nppn = round(float(np["neto"]), 2) if (nppn_avail and np.get("neto") is not None) else None
    pph_nppn = round(float(np["pph"]), 2) if (nppn_avail and np.get("pph") is not None) else None

    tarif_pp55 = _tarif_persen(engine, "Fasilitas_PP55_Final_0_5Pct")
    pp55_layak = pp55.get("status") == "LAYAK"
    pph_pp55 = round(float(pp["pph"]), 2) if (pp55_layak and pp.get("pph") is not None) else None

    kode_terpilih = str(computed.get("hasilSkemaTerpilihKomparasi") or "skema_pembukuan")
    pph_terpilih = round(float(computed.get("hasilPPhTerpilihKomparasi") or pph_pembukuan), 2)
    sav_pph = round(float(computed.get("hasilPenghematanPPhKomparasi") or 0.0), 2)
    sav_dpp = round(float(computed.get("hasilPenghematanDPPKomparasi") or 0.0), 2)

    label_map = {
        "skema_pp55_final": "PPh Final UMKM 0,5%",
        "skema_norma_nppn": "Norma Penghitungan Penghasilan Neto (NPPN)",
        "skema_pembukuan": "Pembukuan tarif umum Pasal 17",
    }

    return {
        "objek_komparasi": "penghasilan_sekunder",
        "omzet_sekunder": omzet,
        "skema_pp55_final": {
            "status": pp55["status"],
            "alasan": pp55.get("alasan"),
            "dasar_hukum": pp55.get("dasar_hukum") or [],
            "omzet": omzet,
            "tarif_persen": tarif_pp55 if pp55_layak else None,
            "pph_idr": pph_pp55,
        },
        "skema_pembukuan": {
            "status": "TERSEDIA",
            "omzet": omzet,
            "hpp_tahunan": hpp,
            "biaya_operasional_tahunan": biaya,
            "penghasilan_neto": neto_pembukuan,
            "estimasi_pph_idr": pph_pembukuan,
            "catatan": "Estimasi PPh atas penghasilan sekunder saja (sebelum PTKP).",
        },
        "skema_norma_nppn": {
            "status": nppn["status"],
            "alasan": nppn.get("alasan"),
            "omzet": omzet,
            "persentase_norma": nppn.get("persentase_norma"),
            "sumber_norma": nppn.get("sumber_norma"),
            "penghasilan_neto": neto_nppn,
            "estimasi_pph_idr": pph_nppn,
            "catatan": "Estimasi PPh atas penghasilan sekunder saja (sebelum PTKP).",
        },
        "rekomendasi_skema": {
            "skema_terpilih": kode_terpilih,
            "label": label_map.get(kode_terpilih, kode_terpilih),
            "estimasi_pph_idr": pph_terpilih,
            "penghematan_pph_idr": sav_pph,
            "penghematan_dasar_kena_pajak": sav_dpp,
            "alasan": _alasan_rekomendasi(kode_terpilih, neto_pembukuan, neto_nppn, omzet),
        },
    }


def _alasan_rekomendasi(kode: str, neto_pembukuan: float, neto_nppn: Optional[float], omzet: float) -> str:
    if kode == "skema_pp55_final":
        return f"PPh Final 0,5% atas omzet Rp{omzet:,.0f} paling kecil dibanding skema lain."
    if kode == "skema_norma_nppn" and neto_nppn is not None:
        return (
            f"NPPN menghasilkan neto Rp{neto_nppn:,.0f} vs pembukuan Rp{neto_pembukuan:,.0f}, "
            "sehingga PPh Pasal 17 lebih kecil."
        )
    return "Pembukuan menghasilkan beban pajak terkecil di antara skema yang tersedia."


_FULL_BRACKET_ROWS = [
    (5.0, 60_000_000.0, 3_000_000.0),
    (15.0, 190_000_000.0, 28_500_000.0),
    (25.0, 250_000_000.0, 62_500_000.0),
    (30.0, 4_500_000_000.0, 1_350_000_000.0),
    (35.0, 0.0, 0.0),
]


def _format_lapisan_from_swrl(rk: dict) -> List[dict]:
    max_tier = int(rk.get("max_lapisan") or 0)
    if max_tier <= 0:
        return []
    rows: List[dict] = []
    for idx in range(1, max_tier):
        pct, width, tax = _FULL_BRACKET_ROWS[idx - 1]
        rows.append({"lapisan_persen": pct, "dasar_idr": width, "pph_idr": tax})
    top_pct = _FULL_BRACKET_ROWS[max_tier - 1][0]
    rows.append({
        "lapisan_persen": top_pct,
        "dasar_idr": round(float(rk.get("top_lapisan_dasar") or 0.0), 2),
        "pph_idr": round(float(rk.get("top_lapisan_pph") or 0.0), 2),
    })
    return rows


def _format_rekonsiliasi_from_swrl(
    req: ReasonRequest,
    ctx: dict,
    rk: Optional[dict],
    computed: Dict[str, Any],
    mode: str,
) -> Optional[dict]:
    if req.wp_kind != "OrangPribadi" or rk is None:
        return None
    return {
        "mode": "perhitungan_benar" if mode == "benar" else "mode_prd",
        "penghasilan_neto_utama": round(float(rk.get("neto_utama") or 0.0), 2),
        "penghasilan_neto_sekunder": round(float(rk.get("neto_sekunder") or 0.0), 2),
        "total_penghasilan_neto_gabungan": round(float(rk.get("total_neto") or 0.0), 2),
        "ptkp_status": ctx["ptkp_status"],
        "ptkp_idr": round(float(rk.get("ptkp") if rk.get("ptkp") is not None else ctx["ptkp_nominal"]), 2),
        "penghasilan_kena_pajak_pkp": round(float(rk.get("pkp") or 0.0), 2),
        "pph_terutang_pasal_17_idr": round(float(rk.get("pph17") or 0.0), 2),
        "lapisan_pasal_17": _format_lapisan_from_swrl(rk),
        "pph_final_terpisah_idr": round(float(computed.get("hasilPPhFinalTerpisahOP") or 0.0), 2),
        "kredit_pajak_1721a1_idr": round(float(req.kredit_pajak_1721a1 or 0.0), 2),
        "jumlah_bukti_potong": req.jumlah_bukti_potong,
        "pph_pasal_29_kurang_bayar_idr": round(float(rk.get("pph29_kurang_bayar") or 0.0), 2),
        "pph_lebih_bayar_idr": round(float(rk.get("pph28a_lebih_bayar") or 0.0), 2),
    }


# --------------------------------------------------------------------------------------
# Respons PRD §9.3.4
# --------------------------------------------------------------------------------------
_KLASTER = {
    "WPOP_MULTI_STREAM": "WPOP Multi-Stream Income (Pegawai Tetap + Pekerjaan Bebas/Usaha)",
    "WPOP_UMKM": "WPOP UMKM (PPh Final PP 55/2022)",
    "WPOP_PEGAWAI": "WPOP Pegawai Tetap",
    "WPOP_PEKERJA_BEBAS": "WPOP Pekerja Bebas / Tenaga Ahli",
    "WPOP_USAHA": "WPOP Pelaku Usaha",
    "BADAN_UMKM": "Badan Usaha UMKM",
    "BADAN_UMUM": "Badan Usaha Non-UMKM",
    "BUT": "Bentuk Usaha Tetap (BUT)",
}


def _klaster_subjek(req: ReasonRequest, inferred: List[str], ctx: dict) -> dict:
    if req.wp_kind in ("BadanUsahaTetap", "BUT"):
        kode = "BUT"
    elif req.wp_kind != "OrangPribadi":
        kode = "BADAN_UMKM" if "BadanUMKM" in inferred else "BADAN_UMUM"
    else:
        multi = req.pekerjaan_sekunder is not None or len(set(inferred) & {
            "OP_PekerjaBebas", "OP_PelakuUsahaNonProfesi", "OP_PenerimaPPh21_PegawaiTetap",
        }) >= 2
        if multi:
            kode = "WPOP_MULTI_STREAM"
        elif "OP_UMKM_Final_PP55" in inferred or "OP_UMKM_Bebas_500Jt" in inferred:
            kode = "WPOP_UMKM"
        elif "OP_PekerjaBebas" in inferred:
            kode = "WPOP_PEKERJA_BEBAS"
        elif "OP_PelakuUsahaNonProfesi" in inferred:
            kode = "WPOP_USAHA"
        else:
            kode = "WPOP_PEGAWAI"
    return {"kode": kode, "label": _KLASTER[kode]}


_DEADLINE_MAP = {
    "Kewajiban_Tenggat_SPT_Tahunan_OP_3Bln": ("31 Maret {tahun}", "3 bulan setelah akhir Tahun Pajak"),
    "Kewajiban_Tenggat_SPT_Tahunan_Badan_4Bln": ("30 April {tahun}", "4 bulan setelah akhir Tahun Pajak"),
}
_RISIKO_MAP = {
    "Sanksi_Denda_KUP_SPT_OP_100Rb": "SEDANG",
    "Sanksi_Denda_KUP_SPT_Badan_1Jt": "SEDANG",
    "Sanksi_Denda_KUP_SPT_MasaPPN_500Rb": "SEDANG",
    "Sanksi_Bunga_SKPKB_Pasal13_2": "TINGGI",
    "Sanksi_Kenaikan_75Pct_TidakSetor_Pasal13_3": "TINGGI",
    "Sanksi_PPh23_Kenaikan100Pct_NonNPWP": "SEDANG",
    "Sanksi_Keberatan_30Pct": "SEDANG",
    "Sanksi_Banding_60Pct": "SEDANG",
    "Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5": "SEDANG",
}
_MITIGASI_MAP = {
    "Sanksi_Denda_KUP_SPT_OP_100Rb": "Sampaikan SPT Tahunan OP sebelum 31 Maret; simpan bukti penerimaan elektronik.",
    "Sanksi_Denda_KUP_SPT_Badan_1Jt": "Sampaikan SPT Tahunan Badan sebelum 30 April; kunci e-FIN/portal Coretax.",
    "Sanksi_Denda_KUP_SPT_MasaPPN_500Rb": "Laporkan SPT Masa PPN paling lambat akhir bulan berikutnya.",
    "Sanksi_Bunga_SKPKB_Pasal13_2": "Bayar kurang bayar sebelum diperiksa; ajukan angsuran bila arus kas terbatas.",
    "Sanksi_Kenaikan_75Pct_TidakSetor_Pasal13_3": "Setorkan PPN/PPh potput yang telah dipungut tepat waktu.",
    "Sanksi_PPh23_Kenaikan100Pct_NonNPWP": "Lengkapi NPWP/NIK penerima penghasilan sebelum pemotongan.",
    "Sanksi_Keberatan_30Pct": "Siapkan bukti dan kertas kerja sebelum mengajukan keberatan.",
    "Sanksi_Banding_60Pct": "Evaluasi kekuatan bukti sebelum banding; pertimbangkan CBR preseden.",
    "Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5": "Selenggarakan pembukuan/pencatatan dan sampaikan pemberitahuan NPPN tepat waktu.",
}


def _tipe_tarif(catalog: Dict[str, dict], cat_id: str) -> str:
    cls = (catalog.get(cat_id) or {}).get("catalog_class", "")
    if cls == "TarifFinal" or cat_id.startswith("Tarif_PPhFinal") or cat_id.startswith("Tarif_PPh26"):
        return "FINAL"
    if cls == "TarifProgresif":
        return "PROGRESIF"
    return "UMUM"


def _formulir_spt(req: ReasonRequest, ctx: dict) -> Tuple[Optional[str], str, Optional[str]]:
    """(formulir, status, catatan). 1770 S/1770 SS belum punya dasar hukum di korpus."""
    if req.wp_kind != "OrangPribadi":
        return "1771", "TERVERIFIKASI", None
    punya_usaha = bool(
        (req.pekerjaan_utama and not _is_employee(req.pekerjaan_utama))
        or req.pekerjaan_sekunder
        or req.penghasilan_final
    )
    if punya_usaha:
        return "1770", "TERVERIFIKASI", None
    return (
        None,
        "PERLU_VERIFIKASI",
        "Formulir 1770 S / 1770 SS memerlukan dasar hukum bentuk SPT Tahunan yang belum tersedia di korpus.",
    )


def build_response(engine, req: ReasonRequest, v1: dict, ctx: dict) -> dict:
    catalog = engine.get_catalog()
    tahun = req.tahun_pajak + 1
    inferred = v1.get("inferred_classes") or []

    tipe_map = {t["id"]: _tipe_tarif(catalog, t["id"]) for t in v1.get("tarif") or []}
    tarif = [
        {
            "id": t["id"],
            "label_resmi": t["label"],
            "tarif_persen": t.get("tarif_persen"),
            "tipe": tipe_map.get(t["id"], "UMUM"),
            "dasar_hukum": t["justifikasi"][0] if t["justifikasi"] else None,
            "justifikasi": t["justifikasi"],
        }
        for t in v1.get("tarif") or []
    ]

    formulir, status_formulir, catatan_formulir = _formulir_spt(req, ctx)
    kewajiban = []
    for k in v1.get("kewajiban") or []:
        tgl, dasar_tenggat = _DEADLINE_MAP.get(k["id"], (None, None))
        kewajiban.append({
            "id": k["id"],
            "nama_kewajiban": k["label"],
            "tenggat_waktu": tgl.format(tahun=tahun) if tgl else None,
            "dasar_tenggat": dasar_tenggat,
            "formulir_spt": formulir if k["id"].startswith("Kewajiban_Tenggat_SPT_Tahunan") else None,
            "status_formulir": status_formulir if k["id"].startswith("Kewajiban_Tenggat_SPT_Tahunan") else None,
            "catatan_formulir": catatan_formulir if k["id"].startswith("Kewajiban_Tenggat_SPT_Tahunan") else None,
            "dasar_hukum": k["justifikasi"][0] if k["justifikasi"] else None,
            "justifikasi": k["justifikasi"],
        })

    sanksi = [
        {
            "id": s["id"],
            "nama_sanksi": s["label"],
            "tingkat_risiko": _RISIKO_MAP.get(s["id"], "SEDANG"),
            "nominal_estimasi_idr": s.get("nominal_idr"),
            "langkah_mitigasi": _MITIGASI_MAP.get(s["id"]),
            "dasar_hukum": s["justifikasi"][0] if s["justifikasi"] else None,
            "justifikasi": s["justifikasi"],
        }
        for s in v1.get("sanksi") or []
    ]

    perda = v1.get("perda_info") or {}
    region = None
    if req.pemda_id:
        try:
            region = next((r for r in engine.list_regions() if r["pemda_id"] == req.pemda_id.upper()), None)
        except FileNotFoundError:
            region = None
    perda_info = None
    if perda or region:
        perda_info = {
            "pemda_id": (perda or {}).get("pemda_id") or (region or {}).get("pemda_id"),
            "nama_daerah": (perda or {}).get("nama_resmi") or (region or {}).get("nama_daerah"),
            "zona_nppn": (region or {}).get("zona_nppn") or (perda or {}).get("nppn_wilayah_kelompok"),
            "tarif_pbb_persen": (region or {}).get("tarif_pbb_persen"),
            "njoptkp": (region or {}).get("njoptkp"),
            "jumlah_perda": (region or {}).get("jumlah_perda"),
            "catatan_pbb": (region or {}).get("catatan_pbb"),
        }

    ent_computed = v1.get("entities_computed") or {}
    comp = v1.get("computed") or {}

    pp55 = _format_pp55_from_swrl(req, ctx["sekunder"], ent_computed.get("pp55"))
    komparasi = _format_komparasi_from_swrl(
        engine, ctx["sekunder"], ctx["nppn_lookup"], pp55, ent_computed.get("komparasi"), comp
    )

    rek_list = ent_computed.get("rekonsiliasi_list") or []
    rk_benar = next((r for r in rek_list if r.get("mode") == "benar"), None)
    rk_prd = next((r for r in rek_list if r.get("mode") == "prd"), None)
    rekonsiliasi = _format_rekonsiliasi_from_swrl(req, ctx, rk_benar, comp, mode="benar")
    rekonsiliasi_prd = _format_rekonsiliasi_from_swrl(req, ctx, rk_prd, comp, mode="prd")

    rincian = (v1.get("estimasi_pajak") or {}).get("rincian") or {}
    ter_bulanan = None
    if rincian.get("pph21_ter_kategori"):
        per_bulan = rincian.get("pph21_ter_bulanan_idr")
        ter_bulanan = {
            "kategori": str(rincian["pph21_ter_kategori"]).replace("TER_", ""),
            "gaji_bruto": ctx.get("gaji_bruto_bulanan"),
            "tarif_ter_persen": rincian.get("pph21_ter_persen"),
            "potongan_per_bulan": per_bulan,
            "total_potongan_setahun": round(per_bulan * 12, 2) if per_bulan is not None else None,
            "bracket_order": rincian.get("pph21_ter_bracket_order"),
        }

    neto_utama_benar = round(float((rk_benar or {}).get("neto_utama") or 0.0), 2)
    neto_utama_prd = round(float((rk_prd or {}).get("neto_utama") or 0.0), 2)
    pekerjaan_info = {
        "multi_stream": req.pekerjaan_sekunder is not None,
        "utama": req.pekerjaan_utama.model_dump() if req.pekerjaan_utama else None,
        "sekunder": req.pekerjaan_sekunder.model_dump() if req.pekerjaan_sekunder else None,
        "neto_utama_idr": neto_utama_benar,
        "neto_utama_mode_prd_idr": neto_utama_prd,
        "catatan": (
            "Multi-stream income terdeteksi; perhitungan benar memakai biaya jabatan 5% (maks Rp6 jt/tahun)."
            if req.pekerjaan_sekunder else None
        ),
    }

    provenance: List[dict] = []
    seen = set()
    for kategori, items in (
        ("tarif", tarif), ("fasilitas", v1.get("fasilitas") or []),
        ("kewajiban", kewajiban), ("sanksi", sanksi),
    ):
        for item in items:
            for j in item.get("justifikasi") or []:
                rid = j.get("rule_id")
                if not rid or rid in seen:
                    continue
                seen.add(rid)
                provenance.append({"kategori": kategori, "katalog_id": item.get("id"), **j})

    risiko = evaluate_risks(req, v1, ctx, pp55)
    cbr_matches = cbr_search(req.cbr_kueri, req.cbr_klaster, limit=3) if req.cbr_kueri else []

    return {
        "wp_id": req.wp_id,
        "wp_kind": req.wp_kind,
        "tahun_pajak": req.tahun_pajak,
        "klaster_subjek": _klaster_subjek(req, inferred, ctx),
        "inferred_classes": inferred,
        "direct_classes": v1.get("direct_classes") or [],
        "tarif": tarif,
        "fasilitas": v1.get("fasilitas") or [],
        "kewajiban": kewajiban,
        "sanksi": sanksi,
        "perda_info": perda_info,
        "pekerjaan_info": pekerjaan_info,
        "estimasi_pajak": {
            "ter_bulanan": ter_bulanan,
            "komparasi_skema": komparasi,
            "rekonsiliasi_spt_tahunan": rekonsiliasi,
            "rekonsiliasi_mode_prd": rekonsiliasi_prd,
            "pbb_p2_terutang_idr": rincian.get("pbb_terutang_idr"),
            "pbb_status": rincian.get("pbb_status"),
            "pph_final_pasal4_2": {
                k: rincian.get(k) for k in (
                    "pph_final_sewa_tanah_bangunan_idr",
                    "pph_final_bunga_deposito_idr",
                    "pph_final_jasa_konstruksi_idr",
                    "pph_final_pengalihan_tanah_bangunan_idr",
                    "total_pph_final_pasal4_2_idr",
                ) if k in rincian
            },
            "rincian": rincian,
            "catatan": "Estimasi indikatif berbasis W3C SWRL + HermiT OWL 2, bukan pengganti perhitungan SPT resmi.",
        },
        "detail_domain_lengkap": {
            "computed_swrl": comp,
            "entities": ent_computed,
            "modules_loaded": v1.get("modules_loaded") or [],
            "swrl_stats": v1.get("swrl_stats") or {},
        },
        "risiko_fiskal": risiko,
        "cbr_matches": cbr_matches,
        "playbook_coretax": playbook_for([k["id"] for k in kewajiban]),
        "provenance": provenance,
        "reasoner": v1.get("reasoner"),
        "elapsed_ms": v1.get("elapsed_ms"),
        "cache_hit": v1.get("cache_hit", False),
    }

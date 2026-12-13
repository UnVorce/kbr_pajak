import type {
  JenisPekerjaanV2, NppnZoneV2, PekerjaanInputV2, ReasonRequest, StatusPtkpV2, WpKind,
} from '../api/types'
import { JOB_BY_ID, type JobCategory, type PemdaInfo } from './data'
import { ALL_PEMDA } from './pemdaData'
import { LIMIT_PKP, getActiveExtraJobs, isFinalExpired, normalizeJobId, type Profile, type Schemes } from './tax'

/**
 * SATU-SATUNYA tempat form frontend diterjemahkan menjadi kontrak backend API v2.0.0 (ReasonRequest).
 */

const ZONA_TO_V2: Record<string, NppnZoneV2> = {
  '10_IbuKota_Provinsi': '10_IBU_KOTA_PROVINSI',
  IbuKota_Provinsi_Lain: 'IBU_KOTA_PROVINSI_LAINNYA',
  Daerah_Lain: 'DAERAH_LAINNYA',
}

const JOB_CAT_TO_V2: Record<JobCategory, JenisPekerjaanV2> = {
  PekerjaanPegawaiTetap: 'PEGAWAI_TETAP',
  PekerjaanPegawaiTidakTetap: 'PEGAWAI_TIDAK_TETAP',
  PekerjaanPesertaKegiatan: 'PESERTA_KEGIATAN',
  PekerjaanBebas: 'PEKERJA_BEBAS',
  UsahaDagangJasa: 'USAHA_UMKM',
}

export function wpKindOf(p: Profile): WpKind {
  if (p.tipe === 'OP') return 'OrangPribadi'
  switch (p.bentuk) {
    case 'CV': return 'CV'
    case 'Koperasi': return 'Koperasi'
    case 'PT': case 'PT_TBK': case 'PT_PERORANGAN': return 'PT'
    case 'BUT': return 'BadanUsahaTetap'
    default: return 'Badan'
  }
}

export function resolveEffectiveKbli(p: Profile): string {
  if (/^\d{5}$/.test(p.kodeKBLI)) return p.kodeKBLI
  const j2 = p.pekSekunder !== 'none' ? JOB_BY_ID[normalizeJobId(p.pekSekunder, true)] : undefined
  const j1 = JOB_BY_ID[normalizeJobId(p.pekUtama)]
  return j2?.defaultKbli || j1?.defaultKbli || ''
}

function toStatusPtkpV2(ptkp: string): StatusPtkpV2 | undefined {
  const parts = ptkp.split('/')
  const prefix = parts[0] === 'K' ? 'K' : 'TK'
  const dep = Math.min(3, Math.max(0, Number(parts[parts.length - 1] || 0)))
  return `${prefix}/${dep}` as StatusPtkpV2
}

function toPekerjaanInput(jobId: string, kbliOverride: string, gajiBulanan: number, omzetTahunan: number): PekerjaanInputV2 | undefined {
  const job = JOB_BY_ID[normalizeJobId(jobId)]
  if (!job) return undefined
  const jenis = JOB_CAT_TO_V2[job.kategori]
  const isEmp = jenis === 'PEGAWAI_TETAP' || jenis === 'PEGAWAI_TIDAK_TETAP' || jenis === 'PESERTA_KEGIATAN'
  const kbli = /^\d{5}$/.test(kbliOverride) ? kbliOverride : (/^\d{5}$/.test(job.defaultKbli) ? job.defaultKbli : undefined)
  return {
    nama: job.label,
    jenis,
    ...(kbli ? { kbli } : {}),
    ...(isEmp ? { gaji_bulanan: Math.max(0, gajiBulanan) } : { omzet_tahunan: Math.max(0, omzetTahunan) }),
  }
}

export function buildReasonRequest(
  sessionId: string,
  p: Profile,
  pemda: PemdaInfo,
  s: Schemes,
): ReasonRequest {
  const effectiveKbli = resolveEffectiveKbli(p)
  const req: ReasonRequest = {
    wp_id: `WP_${sessionId.replace(/[^A-Za-z0-9_.-]/g, '_') || 'Simulasi_001'}`,
    wp_kind: wpKindOf(p),
    tahun_pajak: 2026,
    pemda_id: p.pemdaId,
    has_npwp: !p.risks['isTransaksiTanpaNPWP'],
    ...(p.risks['isTransaksiTanpaNPWP'] ? {
      is_penerima_penghasilan_pph23_jasa_sewa: true,
      is_bank_penerima_penghasilan: false,
    } : {}),
    is_penduduk_indonesia: !p.isSPLN,
    is_subjek_luar_negeri: !!p.isSPLN,
    ...(p.isPPh23Modal ? { is_penerima_penghasilan_pph23_modal: true, is_bank_penerima_penghasilan: !!p.isBankPenerima } : {}),
    ...(p.isBankPenerima ? { is_bank_penerima_penghasilan: true } : {}),
    ...(p.dppPPN ? { has_dpp_ppn: p.dppPPN } : {}),
    ...(p.jenisPPN === 'non_mewah' ? { is_penyerahan_non_mewah_ppn: true } : {}),
    ...(p.jenisPPN === 'mewah' ? { is_penyerahan_bkp_mewah: true } : {}),
    ...(p.jenisPPN === 'strategis' ? { is_penyerahan_bkp_strategis: true } : {}),
    ...(p.jumlahKendaraan ? { has_jumlah_kendaraan: p.jumlahKendaraan, is_milik_pribadi: p.isMilikPribadi ?? true, ...(p.kapasitasCC ? { has_kapasitas_mesin_cc: p.kapasitasCC } : {}) } : {}),
    ...(p.jenisSpa === 'kesehatan' ? { is_usaha_spa_kesehatan_tradisional: true } : {}),
    ...(p.jenisSpa === 'hiburan' ? { is_usaha_hiburan_spa_umum: true } : {}),
    ...(p.sewaTanahBangunan || p.bungaDeposito || p.jasaKonstruksi || p.pengalihanTanahBangunan || p.isDibawahPTKP ? {
      penghasilan_final: {
        ...(p.sewaTanahBangunan ? { sewa_tanah_bangunan: p.sewaTanahBangunan, is_jasa_akomodasi_penginapan: !!p.isJasaPenginapan } : {}),
        ...(p.bungaDeposito ? { bunga_deposito: p.bungaDeposito, pokok_deposito: p.pokokDeposito ?? 0 } : {}),
        ...(p.jasaKonstruksi ? { jasa_konstruksi: { jenis: 'NON_KECIL_SBU', nilai_bruto: p.jasaKonstruksi } } : {}),
        ...(p.pengalihanTanahBangunan ? { pengalihan_tanah_bangunan: { jenis: 'UMUM', nilai: p.pengalihanTanahBangunan } } : {}),
        ...(p.isDibawahPTKP ? { is_penghasilan_dibawah_ptkp: true } : {}),
      },
    } : {}),
    is_memiliki_objek_pbb: p.hasPBB,
    ...(p.hasPBB ? {
      has_nilai_njop: p.belumTahuNJOP ? 0 : p.njop,
      has_njoptkp_pbb: (p.lokasiObjekPemdaId
        ? (ALL_PEMDA.find((x) => x.id === p.lokasiObjekPemdaId)?.njoptkp ?? pemda.njoptkp)
        : pemda.njoptkp),
    } : {}),
    ...(pemda.id === 'PROV_DKI_JAKARTA' ? { is_domisili_dki: true } : {}),
    ...(effectiveKbli ? { kode_kbli: effectiveKbli } : {}),
    ...(p.risks['isTerlambatLaporSPT'] || p.facts?.isTerlambatLaporSPT ? { is_terlambat_lapor_spt: true } : {}),
    ...(p.risks['isTerlambatLaporSPTMasaPPN'] ? { is_terlambat_lapor_spt_masa_ppn: true } : {}),
    ...(p.risks['isTidakMenyelenggarakanPembukuanPencatatan'] ? { is_tidak_menyelenggarakan_pembukuan_pencatatan: true } : {}),
    ...(p.risks['isKurangBayarSKPKB'] || p.facts?.isKurangBayarSKPKB ? { is_kurang_bayar_skpkb: true } : {}),
    ...(p.risks['isTidakSetorPajakDipungut'] || p.facts?.isTidakSetorPajakDipungut ? { is_tidak_setor_pajak_dipungut: true } : {}),
    ...(p.risks['isKeberatanDitolak'] || p.facts?.isKeberatanDitolak ? { is_keberatan_ditolak: true } : {}),
    ...(p.risks['isBandingDitolak'] || p.facts?.isBandingDitolak ? { is_banding_ditolak: true } : {}),
  }

  if (p.tipe === 'OP') {
    const parts = p.ptkp.split('/')
    const extras = getActiveExtraJobs(p)
    const utama = toPekerjaanInput(p.pekUtama, p.kodeKBLI, p.gajiBln, s.omzetSampingan || p.omzetOP)
    const firstExtra = extras[0]
    const sekunder = firstExtra
      ? toPekerjaanInput(firstExtra.jobId, firstExtra.kodeKBLI || p.kodeKBLI, p.gajiBln, firstExtra.omzet || s.omzetSampingan)
      : undefined

    if (utama) req.pekerjaan_utama = utama
    if (sekunder) req.pekerjaan_sekunder = sekunder

    req.is_kawin = parts[0] === 'K'
    req.has_jumlah_tanggungan = Number(parts[parts.length - 1] || 0)
    req.status_ptkp = toStatusPtkpV2(p.ptkp)
    req.is_pisah_harta = parts[1] === 'I'
    req.is_pemberitahuan_nppn_tepat_waktu = !p.risks['isPemberitahuanNPPNTelat']
    if (ZONA_TO_V2[pemda.zona]) req.kelompok_wilayah_nppn = ZONA_TO_V2[pemda.zona]
    if (s.isPegawai) req.has_penghasilan_bruto_bulanan = p.gajiBln
    if (s.hasBusinessOrFreelance) {
      req.has_omzet_tahunan = s.omzetSampingan
      req.is_umkm_pp55 = s.omzetSampingan <= LIMIT_PKP && !s.isFreelance
    }
    const pkp = s.best === 'normal' ? s.pkpNormal : s.pkpNppn
    if (pkp > 0) req.has_penghasilan_kena_pajak_tahunan = Math.round(pkp)
    if (p.kreditPajak1721A1 && p.kreditPajak1721A1 > 0) req.kredit_pajak_1721a1 = p.kreditPajak1721A1
  } else {
    req.has_omzet_tahunan = p.omzetBadan
    req.has_penghasilan_kena_pajak_tahunan = Math.round(p.omzetBadan * (p.margin / 100))
    req.is_umkm_pp55 = p.omzetBadan <= LIMIT_PKP && !isFinalExpired(p)
    if (p.bentuk === 'PT_TBK') {
      req.is_perseroan_terbuka = true
      req.has_persentase_saham_publik = 45
      req.has_jumlah_pemegang_saham_publik = 350
      req.has_hari_terpenuhi_tbk = 365
    }
    if (p.bentuk === 'PT_PERORANGAN') req.is_perseroan_perorangan = true
    if (p.nilaiInvestasi) req.has_nilai_investasi = p.nilaiInvestasi
    if (p.isIndustriPionir) req.is_industri_pionir = true
    if (p.isPenanamanModalBaru) req.is_penanaman_modal_baru = true
    if (p.hasSKF) req.has_surat_keterangan_fiskal = true
    if (p.isBelumPutusTaxHoliday) req.is_belum_pernah_putus_tax_holiday = true
    if (p.isTaxAllowance) req.is_bidang_usaha_tax_allowance = true
    if (p.isLokasiTaxAllowance) req.is_lokasi_provinsi_memenuhi_tax_allowance = true
    if (p.lokasiProvinsiTA) req.lokasi_provinsi_tax_allowance = p.lokasiProvinsiTA
    if (p.isPadatKarya) req.is_industri_padat_karya = true
  }

  return req
}

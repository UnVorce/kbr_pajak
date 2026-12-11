import type { NppnZone, ReasonRequest, TaxpayerProperties, WpKind } from '../api/types'
import { JOB_BY_ID, type PemdaInfo } from './data'
import { LIMIT_PKP, getActiveExtraJobs, isFinalExpired, normalizeJobId, type Profile, type Schemes } from './tax'

/**
 * SATU-SATUNYA tempat form frontend diterjemahkan menjadi kontrak backend (ReasonRequest).
 * Pekerjaan utama & sekunder memakai ID individu ontologi asli (30 JenisPekerjaan).
 */

const VALID_ZONES: NppnZone[] = ['10_IbuKota_Provinsi', 'IbuKota_Provinsi_Lain', 'Daerah_Lain']

export function wpKindOf(p: Profile): WpKind {
  if (p.tipe === 'OP') return 'OrangPribadi'
  switch (p.bentuk) {
    case 'CV': return 'CV'
    case 'Koperasi': return 'Koperasi'
    case 'PT': case 'PT_TBK': case 'PT_PERORANGAN': return 'PT'
    default: return 'Badan'
  }
}

export function resolveEffectiveKbli(p: Profile): string {
  if (/^\d{5}$/.test(p.kodeKBLI)) return p.kodeKBLI
  const j2 = p.pekSekunder !== 'none' ? JOB_BY_ID[normalizeJobId(p.pekSekunder, true)] : undefined
  const j1 = JOB_BY_ID[normalizeJobId(p.pekUtama)]
  return j2?.defaultKbli || j1?.defaultKbli || ''
}

export function buildReasonRequest(
  sessionId: string,
  p: Profile,
  pemda: PemdaInfo,
  s: Schemes,
): ReasonRequest {
  const effectiveKbli = resolveEffectiveKbli(p)
  const props: TaxpayerProperties = {
    pemdaId: p.pemdaId,
    hasNPWP: !p.risks['isTransaksiTanpaNPWP'],
    ...(p.risks['isTransaksiTanpaNPWP'] ? {
      isPenerimaPenghasilanPPh23_JasaSewa: true,
      isBankPenerimaPenghasilan: false,
    } : {}),
    isPendudukIndonesia: true,
    isSubjekLuarNegeri: false,
    isMemilikiObjekPBB: p.hasPBB,
    ...(p.hasPBB ? { hasNilaiNJOP: p.njop, hasNJOPTKP_PBB: pemda.njoptkp } : {}),
    ...(pemda.id === 'PROV_DKI_JAKARTA' ? { isDomisiliDKI: true } : {}),
    ...(effectiveKbli ? { kodeKBLI: effectiveKbli } : {}),
    ...(p.risks['isTerlambatLaporSPT'] || p.facts?.isTerlambatLaporSPT ? { isTerlambatLaporSPT: true } : {}),
    ...(p.risks['isTerlambatLaporSPTMasaPPN'] ? { isTerlambatLaporSPTMasaPPN: true } : {}),
    ...(p.risks['isTidakMenyelenggarakanPembukuanPencatatan'] ? { isTidakMenyelenggarakanPembukuanPencatatan: true } : {}),
    ...(p.risks['isKurangBayarSKPKB'] || p.facts?.isKurangBayarSKPKB ? { isKurangBayarSKPKB: true } : {}),
    ...(p.risks['isTidakSetorPajakDipungut'] || p.facts?.isTidakSetorPajakDipungut ? { isTidakSetorPajakDipungut: true } : {}),
    ...(p.risks['isKeberatanDitolak'] || p.facts?.isKeberatanDitolak ? { isKeberatanDitolak: true } : {}),
    ...(p.risks['isBandingDitolak'] || p.facts?.isBandingDitolak ? { isBandingDitolak: true } : {}),
  }

  if (p.tipe === 'OP') {
    const parts = p.ptkp.split('/')
    const j1 = JOB_BY_ID[normalizeJobId(p.pekUtama)]
    const extras = getActiveExtraJobs(p).map((e) => JOB_BY_ID[normalizeJobId(e.jobId)]).filter((x): x is NonNullable<typeof x> => !!x)
    const jobs = [j1?.id, ...extras.map((x) => x.id)].filter((x): x is string => !!x)
    const extraPegawaiCount = extras.filter(
      (j) => j.kategori === 'PekerjaanPegawaiTetap' || j.kategori === 'PekerjaanPegawaiTidakTetap',
    ).length

    props.memilikiPekerjaan = Array.from(new Set(jobs))
    props.isKawin = parts[0] === 'K'
    props.isPenghasilanIstriDigabung = parts[1] === 'I'
    props.hasJumlahTanggungan = Number(parts[parts.length - 1] || 0)
    props.isPemberitahuanNPPNTepatWaktu = !p.risks['isPemberitahuanNPPNTelat']
    if (VALID_ZONES.includes(pemda.zona as NppnZone)) props.kelompokWilayahNPPN = pemda.zona as NppnZone
    if (s.isPegawai) {
      props.hasPenghasilanBrutoBulanan = p.gajiBln
      props.hasJumlahPemberiKerja = 1 + extraPegawaiCount
    }
    if (s.hasBusinessOrFreelance) {
      props.hasOmzetTahunan = s.omzetSampingan
      props.isUMKM_PP55 = s.omzetSampingan <= LIMIT_PKP && !s.isFreelance
    }
    const pkp = s.best === 'normal' ? s.pkpNormal : s.pkpNppn
    if (pkp > 0) props.hasPenghasilanKenaPajakTahunan = Math.round(pkp)
  } else {
    props.hasOmzetTahunan = p.omzetBadan
    props.hasPenghasilanKenaPajakTahunan = Math.round(p.omzetBadan * (p.margin / 100))
    props.isUMKM_PP55 = p.omzetBadan <= LIMIT_PKP && !isFinalExpired(p)
    if (p.bentuk === 'PT_TBK') {
      props.isPerseroanTerbuka = true
      props.hasPersentaseSahamPublik = 45
      props.hasJumlahPemegangSahamPublik = 350
      props.hasHariTerpenuhiTbk = 365
    }
    if (p.bentuk === 'PT_PERORANGAN') props.isPerseroanPerorangan = true
  }

  return {
    wp_id: `WP_${sessionId.replace(/[^A-Za-z0-9_.-]/g, '_') || 'Simulasi_001'}`,
    wp_kind: wpKindOf(p),
    properties: props,
  }
}

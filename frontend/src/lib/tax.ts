import {
  AUTO_RULES, JOB_BY_ID, ONTOLOGY_JOBS, RISKS, type PemdaInfo, type RiskPattern, type Tipe,
} from './data'

export const LIMIT_PKP = 4.8e9
export const OP_EXEMPTION = 500e6

/** ID dari salah satu 30 individu JenisPekerjaan di ontologi */
export type PekUtama = string
/** 'none' atau ID dari salah satu 30 individu JenisPekerjaan di ontologi */
export type PekSekunder = 'none' | string
export type SkemaPilihan = 'final' | 'normal' | 'nppn' | 'tidak'
export type Bentuk = 'CV' | 'Firma' | 'Koperasi' | 'PT' | 'PT_TBK' | 'PT_PERORANGAN'

export interface ComplianceFacts {
  isTerlambatLaporSPT: boolean
  isTidakSetorPajakDipungut: boolean
  isKurangBayarSKPKB: boolean
  isKeberatanDitolak: boolean
  isBandingDitolak: boolean
}

export interface Profile {
  tipe: Tipe
  pemdaId: string
  pekUtama: PekUtama
  pekSekunder: PekSekunder
  gajiBln: number
  omzetOP: number
  omzetBadan: number
  margin: number
  ptkp: string
  bentuk: Bentuk
  masaTahun: number
  hasPBB: boolean
  njop: number
  skema: SkemaPilihan
  risks: Record<string, boolean>
  plan: Record<string, boolean>
  isu: import('./data').Isu
  kodeKBLI: string
  facts: ComplianceFacts
}

export function defaultProfile(role: Tipe = 'OP'): Profile {
  return {
    tipe: role,
    pemdaId: 'KOTA_SURABAYA',
    pekUtama: 'PegawaiTetap_Swasta',
    pekSekunder: 'Konsultan',
    gajiBln: 8_000_000,
    omzetOP: 100_000_000,
    omzetBadan: 1_200_000_000,
    margin: 15,
    ptkp: 'TK/0',
    bentuk: 'CV',
    masaTahun: 2,
    hasPBB: true,
    njop: 500_000_000,
    skema: 'normal',
    risks: {},
    plan: {},
    isu: 'omzet',
    kodeKBLI: '',
    facts: {
      isTerlambatLaporSPT: false, isTidakSetorPajakDipungut: false,
      isKurangBayarSKPKB: false, isKeberatanDitolak: false, isBandingDitolak: false,
    },
  }
}

/** Migrasi ID lama (dari prototipe awal) ke ID individu ontologi resmi */
const LEGACY_JOB_MAP: Record<string, string> = {
  pegawai_tetap: 'PegawaiTetap_Swasta',
  usaha_umkm: 'Pedagang_ECommerce',
  pekerjaan_bebas: 'Konsultan',
  freelance: 'Konsultan',
  usaha_sampingan: 'Pedagang_ECommerce',
  pegawai_part_time: 'Pegawai_Tidak_Tetap_Harian',
}

export function normalizeJobId(id: string, allowNone = false): string {
  if (allowNone && id === 'none') return 'none'
  if (JOB_BY_ID[id]) return id
  if (LEGACY_JOB_MAP[id]) return LEGACY_JOB_MAP[id]
  return ONTOLOGY_JOBS[0].id
}

export const rp = (n: number) => 'Rp ' + Math.round(n).toLocaleString('id-ID')

export function ptkpNominal(code: string) {
  const [status, dep] = code.split('/')
  return 54e6 + (status === 'K' ? 4.5e6 : 0) + 4.5e6 * Number(dep)
}

export function calcProgressiveTax(pkp: number) {
  const tiers = [60e6, 250e6, 500e6, 5e9, Infinity]
  const rates = [0.05, 0.15, 0.25, 0.3, 0.35]
  let prev = 0
  let tax = 0
  for (let i = 0; i < tiers.length; i++) {
    if (pkp > prev) {
      tax += (Math.min(pkp, tiers[i]) - prev) * rates[i]
      prev = tiers[i]
    } else break
  }
  return tax
}

export const getTerCategory = (ptkp: string) =>
  ['TK/0', 'TK/1', 'K/0'].includes(ptkp) ? 'TER_A' : ['TK/2', 'TK/3', 'K/1', 'K/2'].includes(ptkp) ? 'TER_B' : 'TER_C'

type Band = [number, number][]
const TER_A: Band = [[5.4e6, 0], [5.65e6, 0.25], [5.95e6, 0.5], [6.3e6, 0.75], [6.75e6, 1], [7.5e6, 1.25], [8.55e6, 1.5], [9.65e6, 1.75], [10.05e6, 2], [10.35e6, 2.25], [10.7e6, 2.5], [11.05e6, 3], [11.6e6, 3.5], [12.5e6, 4], [13.75e6, 5], [15.1e6, 6], [16.95e6, 7], [19.75e6, 8], [24.15e6, 9], [26.45e6, 10]]
const TER_B: Band = [[6.2e6, 0], [6.5e6, 0.25], [6.85e6, 0.5], [7.3e6, 0.75], [9.2e6, 1], [10.75e6, 1.5], [12.5e6, 2], [14e6, 3], [15.7e6, 4], [17.9e6, 5], [20.15e6, 6], [22.7e6, 7], [25.6e6, 8]]
const TER_C: Band = [[6.6e6, 0], [6.95e6, 0.25], [7.35e6, 0.5], [7.8e6, 0.75], [8.85e6, 1], [9.8e6, 1.25], [10.95e6, 1.5], [12.2e6, 2], [13.6e6, 3], [15.15e6, 4], [16.95e6, 5], [18.75e6, 6], [21.25e6, 7]]

export function getTerRatePercent(cat: string, bruto: number) {
  const [bands, top] = cat === 'TER_A' ? [TER_A, 15] : cat === 'TER_B' ? [TER_B, 12] : [TER_C, 12]
  for (const [max, pct] of bands) if (bruto <= max) return pct
  return top
}

export function classifyJobs(pekUtama: string, pekSekunder: string) {
  const j1 = JOB_BY_ID[normalizeJobId(pekUtama)]
  const j2 = pekSekunder !== 'none' ? JOB_BY_ID[normalizeJobId(pekSekunder, true)] : undefined
  const active = [j1, j2].filter((x): x is NonNullable<typeof x> => !!x)

  const isPegawai = active.some((j) =>
    j.kategori === 'PekerjaanPegawaiTetap' ||
    j.kategori === 'PekerjaanPegawaiTidakTetap' ||
    j.kategori === 'PekerjaanPesertaKegiatan',
  )
  const isFreelance = active.some((j) => j.kategori === 'PekerjaanBebas')
  const isUsahawan = active.some((j) => j.kategori === 'UsahaDagangJasa')
  const hasMultipleEmployers =
    j1?.kategori === 'PekerjaanPegawaiTetap' &&
    (j2?.kategori === 'PekerjaanPegawaiTetap' || j2?.kategori === 'PekerjaanPegawaiTidakTetap')

  return {
    j1,
    j2,
    isPegawai,
    isFreelance,
    isUsahawan,
    hasBusinessOrFreelance: isFreelance || isUsahawan,
    isMultiStream: (isPegawai && (isFreelance || isUsahawan)) || (isFreelance && isUsahawan) || hasMultipleEmployers,
    hasMultipleEmployers,
  }
}

export interface Schemes {
  tipe: Tipe
  isMultiStream: boolean
  isPegawai: boolean
  isFreelance: boolean
  isUsahawan: boolean
  hasBusinessOrFreelance: boolean
  utamaLabel: string
  sekunderLabel: string | null
  terCat: string
  terRate: number
  terBulanan: number
  terTahunan: number
  gajiNetoSetahun: number
  omzetSampingan: number
  normaPct: number
  netoNorma: number
  finalEligible: boolean
  finalReason: string
  finalTax: number
  normalTax: number
  kurangBayarNormal: number
  normalDetail: string
  nppnEligible: boolean
  nppnTax: number
  kurangBayarNppn: number
  nppnDetail: string
  pkpNppn: number
  pkpNormal: number
  best: 'final' | 'normal' | 'nppn'
  diff: number
  laba?: number
}

export function computeSchemes(S: Profile, pemda: PemdaInfo, normaOverride?: number | null): Schemes {
  if (S.tipe === 'OP') {
    const { j1, j2, isPegawai, isFreelance, isUsahawan, hasBusinessOrFreelance, isMultiStream } = classifyJobs(S.pekUtama, S.pekSekunder)

    const terCat = getTerCategory(S.ptkp)
    const terRate = isPegawai ? getTerRatePercent(terCat, S.gajiBln) : 0
    const terBulanan = Math.round(S.gajiBln * (terRate / 100))
    const terTahunan = terBulanan * 12

    const gajiKotor = isPegawai ? S.gajiBln * 12 : 0
    const gajiNeto = Math.max(0, gajiKotor - Math.min(6_000_000, gajiKotor * 0.05))

    const omzet = hasBusinessOrFreelance ? S.omzetOP : 0
    const normaPct = normaOverride ?? (isFreelance ? pemda.normaBebas : pemda.normaUsaha)
    const netoNorma = omzet * (normaPct / 100)

    const finalEligible = !isFreelance && isUsahawan
    const finalReason = isFreelance
      ? 'Dilarang untuk Pekerjaan Bebas (PP 55/2022 Ps. 56(4)).'
      : isUsahawan
        ? 'Layak untuk kegiatan usaha dagang/industri/jasa non-pekerjaan bebas.'
        : 'Khusus penghasilan usaha dagang/jasa non-profesi.'
    const finalTax = finalEligible ? Math.max(0, omzet - OP_EXEMPTION) * 0.005 : 0

    const nppnEligible = omzet <= LIMIT_PKP
    const pkpNppn = Math.max(0, gajiNeto + (nppnEligible ? netoNorma : 0) - ptkpNominal(S.ptkp))
    const nppnTax = calcProgressiveTax(pkpNppn)

    const pkpNormal = Math.max(0, gajiNeto + omzet * (S.margin / 100) - ptkpNominal(S.ptkp))
    const normalTax = calcProgressiveTax(pkpNormal)

    let best: Schemes['best']
    if (!finalEligible) best = nppnTax <= normalTax ? 'nppn' : 'normal'
    else best = finalTax < nppnTax && finalTax < normalTax ? 'final' : nppnTax <= normalTax ? 'nppn' : 'normal'

    return {
      tipe: 'OP',
      isMultiStream,
      isPegawai,
      isFreelance,
      isUsahawan,
      hasBusinessOrFreelance,
      utamaLabel: j1?.label ?? S.pekUtama,
      sekunderLabel: j2?.label ?? null,
      terCat, terRate, terBulanan, terTahunan, gajiNetoSetahun: gajiNeto, omzetSampingan: omzet, normaPct, netoNorma,
      finalEligible, finalReason, finalTax,
      normalTax, kurangBayarNormal: Math.max(0, normalTax - terTahunan),
      normalDetail: `Laba bersih (${S.margin}%) + penghasilan pegawai neto, dikurangi PTKP ${S.ptkp}.`,
      nppnEligible, nppnTax, kurangBayarNppn: Math.max(0, nppnTax - terTahunan),
      nppnDetail: `Norma ${pemda.nama} (${normaPct}%), Penghasilan Neto Norma: ${rp(netoNorma)}.`,
      pkpNppn, pkpNormal, best, diff: Math.abs(normalTax - nppnTax),
    }
  }

  const laba = S.omzetBadan * (S.margin / 100)
  const isOver = S.omzetBadan > LIMIT_PKP
  const isExpired = isFinalExpired(S)
  let finalEligible = true
  let finalReason = 'Memenuhi kriteria omzet & bentuk usaha.'
  if (isOver) { finalEligible = false; finalReason = 'Omzet melebihi batas Rp4,8 Miliar (PMK 197/2013).' }
  else if (isExpired) { finalEligible = false; finalReason = 'Jangka waktu fasilitas PPh Final badan telah habis (PP 55/2022 Ps. 59).' }
  const finalTax = finalEligible ? S.omzetBadan * 0.005 : 0

  const pkp = Math.max(0, laba)
  let normalTax: number
  let normalDetail: string
  if (S.bentuk === 'PT_TBK') {
    normalTax = pkp * 0.19
    normalDetail = 'Tarif preferensi PT Terbuka 19% (Pasal 17 ayat (1b) UU PPh).'
  } else if (S.omzetBadan <= LIMIT_PKP) {
    normalTax = pkp * 0.11
    normalDetail = 'Fasilitas Pasal 31E UU PPh: Diskon 50% penuh (Tarif efektif 11%).'
  } else if (S.omzetBadan <= 50e9) {
    const diskon = pkp * (LIMIT_PKP / S.omzetBadan)
    normalTax = diskon * 0.11 + (pkp - diskon) * 0.22
    normalDetail = 'Fasilitas Pasal 31E proporsional: 11% porsi omzet s.d. 4,8M dan 22% sisanya.'
  } else {
    normalTax = pkp * 0.22
    normalDetail = 'Tarif umum PPh Badan 22% (omzet melampaui Rp50 Miliar).'
  }

  return {
    tipe: 'BADAN', isMultiStream: false, isPegawai: false, isFreelance: false, isUsahawan: false,
    hasBusinessOrFreelance: true, utamaLabel: S.bentuk, sekunderLabel: null,
    terCat: '', terRate: 0, terBulanan: 0, terTahunan: 0, gajiNetoSetahun: 0, omzetSampingan: 0, normaPct: 0, netoNorma: 0,
    laba, finalEligible, finalReason, finalTax, normalTax, kurangBayarNormal: normalTax, normalDetail,
    nppnEligible: false, nppnTax: 0, kurangBayarNppn: 0,
    nppnDetail: 'Badan Usaha wajib menyelenggarakan pembukuan lengkap (tidak berhak NPPN).',
    pkpNppn: 0, pkpNormal: pkp,
    best: finalEligible && finalTax < normalTax ? 'final' : 'normal',
    diff: Math.abs(finalTax - normalTax),
  }
}

export const isFinalExpired = (S: Profile) =>
  S.tipe === 'BADAN' &&
  ((S.bentuk === 'PT' && S.masaTahun > 3) ||
    ((S.bentuk === 'CV' || S.bentuk === 'Firma' || S.bentuk === 'Koperasi') && S.masaTahun > 4))

export type RiskLevel = 'Patuh' | 'Rendah' | 'Sedang' | 'Tinggi'

export interface FiredRisk extends Omit<RiskPattern, 'for'> {}

export interface Assessment {
  fired: (RiskPattern | FiredRisk)[]
  level: RiskLevel
  sanksiEst: number
  criticalCount: number
  moderateCount: number
  minorCount: number
}

/** Menentukan apakah suatu indikator risiko relevan bagi profil & bentuk subjek pajak saat ini. */
export function isRiskApplicable(r: RiskPattern, S: Profile, s: Schemes): boolean {
  if (r.for !== '*' && r.for !== S.tipe) return false
  if (r.targetScope === 'op_business_freelance') {
    return S.tipe === 'OP' && s.hasBusinessOrFreelance
  }
  if (r.targetScope === 'business_freelance_badan') {
    return S.tipe === 'BADAN' || s.hasBusinessOrFreelance
  }
  return true
}

export function assessRisks(S: Profile, s: Schemes): Assessment {
  const omzetActive = S.tipe === 'OP' ? S.omzetOP : S.omzetBadan
  const isOver = omzetActive > LIMIT_PKP

  let fired: (RiskPattern | FiredRisk)[] = RISKS.filter(
    (r) => isRiskApplicable(r, S, s) && (S.risks[r.id] || (S.facts as any)?.[r.id]),
  )
  if (isOver) fired.push(AUTO_RULES.pkp_miss)
  if (S.tipe === 'OP' && s.isFreelance && S.skema === 'final') fired.push(AUTO_RULES.bebas_final)
  if (isFinalExpired(S) && S.skema === 'final') fired.push(AUTO_RULES.expired_final)

  const seen = new Set<string>()
  fired = fired.filter((r) => (seen.has(r.code) ? false : (seen.add(r.code), true)))

  const criticalCount = fired.filter((r) => r.severity === 'Tinggi').length
  const moderateCount = fired.filter((r) => r.severity === 'Sedang').length
  const minorCount = fired.filter((r) => r.severity === 'Rendah').length

  let level: RiskLevel = 'Patuh'
  if (criticalCount > 0 || moderateCount >= 2) {
    level = 'Tinggi'
  } else if (moderateCount > 0 || minorCount >= 2) {
    level = 'Sedang'
  } else if (minorCount > 0) {
    level = 'Rendah'
  }

  let sanksiEst = 0
  const isOP = S.tipe === 'OP'

  // Perhitungan estimasi sanksi berdasar aturan hukum ontologi (UU KUP & UU PPh)
  // Hanya menghitung pelanggaran yang benar-benar relevan dan aktif pada profil saat ini
  if (fired.some((f) => f.id === 'isTerlambatLaporSPT')) {
    sanksiEst += isOP ? 100_000 : 1_000_000 // Pasal 7 ayat (1) UU KUP
  }
  if (fired.some((f) => f.id === 'isTerlambatLaporSPTMasaPPN')) {
    sanksiEst += 500_000 // Pasal 7 ayat (1) UU KUP
  }
  if (fired.some((f) => f.id === 'isTidakMenyelenggarakanPembukuanPencatatan')) {
    // Sanksi Kenaikan 50% Pasal 13 ayat (3) huruf a UU KUP jo. Pasal 14(5) UU PPh (Pemeriksaan Jabatan)
    // Dasar: Estimasi PPh kurang bayar dari penetapan sepihak norma pemeriksaan
    const estimasiPphKurangBayar = Math.max(2_000_000, Math.round(omzetActive * 0.30 * 0.15))
    sanksiEst += Math.round(estimasiPphKurangBayar * 0.50)
  }
  if (fired.some((f) => f.id === 'isPemberitahuanNPPNTelat')) {
    // Gugur hak norma: potensi koreksi tarif pembukuan penuh (Pasal 14 ayat 4 UU PPh)
    sanksiEst += Math.max(500_000, Math.round(omzetActive * 0.05 * 0.15))
  }
  if (fired.some((f) => f.id === 'isTidakSetorPajakDipungut')) {
    // Sanksi kenaikan 75% Pasal 13(3)b UU KUP (dari estimasi pajak dipungut 2% omzet)
    sanksiEst += Math.round(omzetActive * 0.02 * 0.75)
  }
  if (fired.some((f) => f.id === 'isKurangBayarSKPKB')) {
    // Sanksi bunga Pasal 13(2) UU KUP (bunga acuan Kemenkeu 1.8% x 12 bulan dari estimasi kurang bayar 5% omzet)
    sanksiEst += Math.round(omzetActive * 0.05 * 0.018 * 12)
  }
  if (fired.some((f) => f.id === 'isKeberatanDitolak')) {
    // Sanksi denda 30% Pasal 25(9) UU KUP
    sanksiEst += Math.round(omzetActive * 0.05 * 0.30)
  }
  if (fired.some((f) => f.id === 'isBandingDitolak')) {
    // Sanksi denda 60% Pasal 27(5d) UU KUP
    sanksiEst += Math.round(omzetActive * 0.05 * 0.60)
  }
  if (fired.some((f) => f.id === 'isTransaksiTanpaNPWP')) {
    // Kenaikan pemotongan 100% Pasal 23(1a) UU PPh
    sanksiEst += Math.round(omzetActive * 0.02 * 1.0)
  }
  if (fired.some((f) => f.id === 'auto_pkp')) {
    // Potensi penagihan PPN 11% terutang bila belum PKP
    sanksiEst += Math.round((omzetActive - LIMIT_PKP) * 0.11)
  }
  return { fired, level, sanksiEst, criticalCount, moderateCount, minorCount }
}

export function coretaxCodes(S: Profile, best: Schemes['best']) {
  if (best === 'final') return { kap: '411128', kjs: '420', label: 'PPh Final UMKM PP 55/2022 / PP 20/2026' }
  if (best === 'nppn') return { kap: '411125', kjs: '100', label: 'PPh Orang Pribadi Skema Norma (NPPN)' }
  return S.tipe === 'BADAN'
    ? { kap: '411126', kjs: '100', label: 'PPh Pasal 25/29 Badan (Fasilitas 31E / Normal)' }
    : { kap: '411125', kjs: '100', label: 'PPh Pasal 25/29 Orang Pribadi' }
}

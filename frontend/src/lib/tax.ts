import {
  AUTO_RULES, JOB_BY_ID, ONTOLOGY_JOBS, RISKS, type PemdaInfo, type RiskPattern, type Tipe,
} from './data'
import { ALL_KBLI } from './kbliData'

export const LIMIT_PKP = 4.8e9
export const OP_EXEMPTION = 500e6

/** ID dari salah satu 30 individu JenisPekerjaan di ontologi */
export type PekUtama = string
/** 'none' atau ID dari salah satu 30 individu JenisPekerjaan di ontologi */
export type PekSekunder = 'none' | string
export type SkemaPilihan = 'final' | 'normal' | 'nppn' | 'tidak'
export type Bentuk = 'CV' | 'Firma' | 'Koperasi' | 'PT' | 'PT_TBK' | 'PT_PERORANGAN' | 'BUT'

export interface ComplianceFacts {
  isTerlambatLaporSPT: boolean
  isTidakSetorPajakDipungut: boolean
  isKurangBayarSKPKB: boolean
  isKeberatanDitolak: boolean
  isBandingDitolak: boolean
}

export interface ExtraJobItem {
  id: string
  jobId: string
  kodeKBLI: string
  omzet: number
}

export interface Profile {
  tipe: Tipe
  pemdaId: string
  pekUtama: PekUtama
  pekSekunder: PekSekunder
  extraJobs?: ExtraJobItem[]
  gajiBln: number
  kreditPajak1721A1?: number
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
  // Opsi Lanjutan (opsional, untuk menguji seluruh CQ)
  isSPLN?: boolean
  nilaiInvestasi?: number
  isIndustriPionir?: boolean
  isPenanamanModalBaru?: boolean
  hasSKF?: boolean
  isBelumPutusTaxHoliday?: boolean
  isTaxAllowance?: boolean
  isLokasiTaxAllowance?: boolean
  lokasiProvinsiTA?: string
  isPadatKarya?: boolean
  isPPh23Modal?: boolean
  isBankPenerima?: boolean
  sewaTanahBangunan?: number
  isJasaPenginapan?: boolean
  bungaDeposito?: number
  pokokDeposito?: number
  jasaKonstruksi?: number
  pengalihanTanahBangunan?: number
  isDibawahPTKP?: boolean
  dppPPN?: number
  jenisPPN?: 'none' | 'non_mewah' | 'mewah' | 'strategis'
  jumlahKendaraan?: number
  kapasitasCC?: number
  isMilikPribadi?: boolean
  jenisSpa?: 'none' | 'kesehatan' | 'hiburan'
  lokasiObjekPemdaId?: string
  belumTahuNJOP?: boolean
  /** Pengguna sudah memilih situasi (atau memuat skenario uji). Sebelum itu tidak ada hasil yang ditampilkan. */
  started?: boolean
  /** Topik pajak opsional yang sedang dibuka pengguna (lihat lib/topics.ts). */
  topics?: Record<string, boolean>
  /** Pengguna sudah menjawab / menandai selesai bagian "Cek Kepatuhan". */
  riskReviewed?: boolean
}

/**
 * Profil awal KOSONG: tidak ada persona contoh. Angka dan hasil baru muncul setelah pengguna
 * memilih situasi dan mengisi data minimal (lihat profileReady).
 */
export function defaultProfile(role: Tipe = 'OP'): Profile {
  return {
    tipe: role,
    pemdaId: '',
    pekUtama: 'PegawaiTetap_Swasta',
    pekSekunder: 'none',
    extraJobs: [],
    gajiBln: 0,
    omzetOP: 0,
    omzetBadan: 0,
    margin: 15,
    ptkp: '',
    bentuk: 'PT',
    masaTahun: 1,
    hasPBB: false,
    njop: 0,
    skema: 'tidak',
    risks: {},
    plan: {},
    isu: 'omzet',
    kodeKBLI: '',
    facts: {
      isTerlambatLaporSPT: false, isTidakSetorPajakDipungut: false,
      isKurangBayarSKPKB: false, isKeberatanDitolak: false, isBandingDitolak: false,
    },
    started: false,
    topics: {},
    riskReviewed: false,
  }
}

/** Isian wajib yang belum terisi. `anchor` = id elemen di Langkah 1 untuk melompat ke isiannya. */
export interface MissingItem { label: string; anchor: string }

/**
 * Kebutuhan minimum agar hasil boleh ditampilkan: situasi dipilih, domisili dipilih, nominal utama > 0,
 * dan (orang pribadi) status PTKP dipilih eksplisit karena menentukan kategori TER dan PKP.
 * Topik opsional dan Cek Kepatuhan tidak diwajibkan.
 */
export function missingForResult(S: Profile): MissingItem[] {
  const miss: MissingItem[] = []
  if (!S.pemdaId) miss.push({ label: 'Wilayah domisili', anchor: 'fld-pemda' })
  if (S.tipe === 'BADAN') {
    if (!(S.omzetBadan > 0)) miss.push({ label: 'Omzet bruto setahun', anchor: 'omzetBadan' })
  } else {
    const j1 = JOB_BY_ID[normalizeJobId(S.pekUtama)]
    const pegawai = j1 && (
      j1.kategori === 'PekerjaanPegawaiTetap' ||
      j1.kategori === 'PekerjaanPegawaiTidakTetap' ||
      j1.kategori === 'PekerjaanPesertaKegiatan'
    )
    if (pegawai) { if (!(S.gajiBln > 0)) miss.push({ label: 'Gaji bulanan', anchor: 'gajiBln' }) }
    else if (!(S.omzetOP > 0)) miss.push({ label: 'Omzet setahun', anchor: 'omzetOP' })
    if (!S.ptkp) miss.push({ label: 'Status PTKP', anchor: 'selPtkp' })
  }
  return miss
}

export const profileReady = (S: Profile) => !!S.started && missingForResult(S).length === 0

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

/** Spasi tak-terputus (U+00A0) agar "Rp" tidak terpisah dari angkanya saat baris dibungkus. */
export const rp = (n: number) => 'Rp\u00A0' + Math.round(n).toLocaleString('id-ID')

/** Format ringkas untuk label rentang: Rp5 jt, Rp4,8 M, Rp1,5 T. */
export function rpShort(n: number): string {
  const f = (v: number) => v.toLocaleString('id-ID', { maximumFractionDigits: 1 })
  if (n >= 1e12) return `Rp\u00A0${f(n / 1e12)}\u00A0T`
  if (n >= 1e9) return `Rp\u00A0${f(n / 1e9)}\u00A0M`
  if (n >= 1e6) return `Rp\u00A0${f(n / 1e6)}\u00A0jt`
  return `Rp\u00A0${f(n)}`
}

export function ptkpNominal(code: string) {
  const parts = code.split('/')
  const isKawin = parts[0] === 'K'
  const isIstriDigabung = parts[1] === 'I'
  const dep = Number(parts[parts.length - 1] || 0)
  return 54e6 + (isKawin ? 4.5e6 : 0) + (isIstriDigabung ? 54e6 : 0) + 4.5e6 * dep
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
  ['TK/0', 'TK/1', 'K/0', 'K/I/0'].includes(ptkp)
    ? 'TER_A'
    : ['TK/2', 'TK/3', 'K/1', 'K/2', 'K/I/1', 'K/I/2'].includes(ptkp)
      ? 'TER_B'
      : 'TER_C'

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

export interface NppnItemDetail {
  jobId: string
  label: string
  kbliKode: string
  normaPct: number
  omzet: number
  neto: number
}

export interface UmkmSummary {
  totalOmzet: number
  bebas500Jt: number
  kenaPajak: number
  eligiblePP55: boolean
  alasan: string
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
  nppnItems: NppnItemDetail[]
  umkmSummary: UmkmSummary | null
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

export function getActiveExtraJobs(S: Profile): ExtraJobItem[] {
  if (Array.isArray(S.extraJobs)) return S.extraJobs
  if (S.pekSekunder && S.pekSekunder !== 'none') {
    return [{ id: 'extra_legacy', jobId: normalizeJobId(S.pekSekunder, true), kodeKBLI: '', omzet: S.omzetOP }]
  }
  return []
}

function kbliNormaPct(kode: string, zona: string, fallback: number): number {
  if (!kode) return fallback
  const k = ALL_KBLI.find((x) => x.kode === kode)
  if (!k) return fallback
  return zona === '10_IbuKota_Provinsi' ? k.p1 : zona === 'IbuKota_Provinsi_Lain' ? k.p2 : k.p3
}

export function computeSchemes(S: Profile, pemda: PemdaInfo, normaOverride?: number | null): Schemes {
  if (S.tipe === 'OP') {
    const j1 = JOB_BY_ID[normalizeJobId(S.pekUtama)]
    const extras = getActiveExtraJobs(S)
    const extraJobsResolved = extras.map((ex) => ({
      ...ex,
      job: JOB_BY_ID[normalizeJobId(ex.jobId)],
    })).filter((x) => !!x.job)

    const allJobs = [j1, ...extraJobsResolved.map((x) => x.job)].filter((x): x is NonNullable<typeof x> => !!x)

    const isPegawai = allJobs.some((j) =>
      j.kategori === 'PekerjaanPegawaiTetap' ||
      j.kategori === 'PekerjaanPegawaiTidakTetap' ||
      j.kategori === 'PekerjaanPesertaKegiatan',
    )
    const isFreelance = allJobs.some((j) => j.kategori === 'PekerjaanBebas')
    const isUsahawan = allJobs.some((j) => j.kategori === 'UsahaDagangJasa')
    const hasBusinessOrFreelance = isFreelance || isUsahawan
    const hasMultipleEmployers =
      (j1?.kategori === 'PekerjaanPegawaiTetap' || j1?.kategori === 'PekerjaanPegawaiTidakTetap') &&
      extraJobsResolved.some((x) => x.job.kategori === 'PekerjaanPegawaiTetap' || x.job.kategori === 'PekerjaanPegawaiTidakTetap')
    const isMultiStream = (isPegawai && hasBusinessOrFreelance) || (isFreelance && isUsahawan) || hasMultipleEmployers || extraJobsResolved.length > 0

    const terCat = getTerCategory(S.ptkp)
    const terRate = isPegawai ? getTerRatePercent(terCat, S.gajiBln) : 0
    const terBulanan = Math.round(S.gajiBln * (terRate / 100))
    const terTahunan = terBulanan * 12

    const gajiKotor = isPegawai ? S.gajiBln * 12 : 0
    const gajiNeto = Math.max(0, gajiKotor - Math.min(6_000_000, gajiKotor * 0.05))

    const j1IsBizOrFree = j1?.kategori === 'PekerjaanBebas' || j1?.kategori === 'UsahaDagangJasa'
    const extrasBizOrFree = extraJobsResolved.filter((x) => x.job.kategori === 'PekerjaanBebas' || x.job.kategori === 'UsahaDagangJasa')

    const omzet = (j1IsBizOrFree ? S.omzetOP : 0) + extrasBizOrFree.reduce((acc, x) => acc + (x.omzet || 0), 0)
    const normaPct = normaOverride ?? (isFreelance ? pemda.normaBebas : pemda.normaUsaha)

    // Hitung NPPN per item pekerjaan bebas (berdasarkan KLU spesifik + Zona NPPN wilayah domisili)
    const nppnItems: NppnItemDetail[] = []
    if (j1?.kategori === 'PekerjaanBebas') {
      const kbli = S.kodeKBLI || j1.defaultKbli || ''
      const pct = normaOverride ?? kbliNormaPct(kbli, pemda.zona, pemda.normaBebas)
      nppnItems.push({
        jobId: j1.id,
        label: j1.label,
        kbliKode: kbli || '-',
        normaPct: pct,
        omzet: S.omzetOP,
        neto: S.omzetOP * (pct / 100),
      })
    }
    for (const ex of extraJobsResolved) {
      if (ex.job.kategori === 'PekerjaanBebas') {
        const kbli = ex.kodeKBLI || ex.job.defaultKbli || ''
        const pct = kbliNormaPct(kbli, pemda.zona, pemda.normaBebas)
        nppnItems.push({
          jobId: ex.job.id,
          label: ex.job.label,
          kbliKode: kbli || '-',
          normaPct: pct,
          omzet: ex.omzet || 0,
          neto: (ex.omzet || 0) * (pct / 100),
        })
      }
    }

    const netoNorma = nppnItems.length > 0
      ? nppnItems.reduce((acc, it) => acc + it.neto, 0)
      : omzet * (normaPct / 100)

    const umkmOmzet =
      (j1?.kategori === 'UsahaDagangJasa' ? S.omzetOP : 0) +
      extraJobsResolved.filter((x) => x.job.kategori === 'UsahaDagangJasa').reduce((acc, x) => acc + (x.omzet || 0), 0)

    const umkmSummary: UmkmSummary | null = isUsahawan
      ? {
        totalOmzet: umkmOmzet,
        bebas500Jt: Math.min(OP_EXEMPTION, umkmOmzet),
        kenaPajak: Math.max(0, umkmOmzet - OP_EXEMPTION),
        eligiblePP55: umkmOmzet <= LIMIT_PKP && !isFreelance,
        alasan: isFreelance
          ? 'Pekerjaan bebas tidak dapat menggunakan PPh Final 0,5% (PP 55/2022 Ps. 56(4)).'
          : umkmOmzet > LIMIT_PKP
            ? 'Akumulasi omzet melebihi batas Rp4,8 Miliar/tahun (wajib tarif umum).'
            : umkmOmzet <= OP_EXEMPTION
              ? 'Omzet s.d. Rp500 Juta/tahun bebas PPh Final (PP 55/2022).'
              : 'Memenuhi syarat PPh Final 0,5% atas omzet di atas Rp500 Juta s.d. Rp4,8 Miliar.',
      }
      : null

    const finalEligible = !isFreelance && isUsahawan && umkmOmzet <= LIMIT_PKP
    const finalReason = isFreelance
      ? 'Dilarang untuk Pekerjaan Bebas (PP 55/2022 Ps. 56(4)).'
      : umkmOmzet > LIMIT_PKP
        ? 'Akumulasi omzet melebihi batas Rp4,8 Miliar/tahun.'
        : isUsahawan
          ? 'Layak untuk kegiatan usaha dagang/industri/jasa non-pekerjaan bebas.'
          : 'Khusus penghasilan usaha dagang/jasa non-profesi.'
    const finalTax = finalEligible ? Math.max(0, umkmOmzet - OP_EXEMPTION) * 0.005 : 0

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
      sekunderLabel: extraJobsResolved.length > 0 ? extraJobsResolved.map((x) => x.job.label).join(' + ') : null,
      terCat, terRate, terBulanan, terTahunan, gajiNetoSetahun: gajiNeto, omzetSampingan: omzet, normaPct, netoNorma,
      nppnItems, umkmSummary,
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
  if (S.bentuk === 'BUT') { finalEligible = false; finalReason = 'Bentuk Usaha Tetap (BUT) dikecualikan dari PPh Final 0,5% (PP 55/2022 Ps. 57(2)d).' }
  else if (isOver) { finalEligible = false; finalReason = 'Omzet melebihi batas Rp4,8 Miliar (PMK 197/2013).' }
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
    nppnItems: [], umkmSummary: null,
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
  (((S.bentuk === 'PT' || S.bentuk === 'PT_TBK' || S.bentuk === 'PT_PERORANGAN') && S.masaTahun > 3) ||
    ((S.bentuk === 'CV' || S.bentuk === 'Firma' || S.bentuk === 'Koperasi') && S.masaTahun > 4))

export type RiskLevel = 'Patuh' | 'Rendah' | 'Sedang' | 'Tinggi'

export interface FiredRisk extends Omit<RiskPattern, 'for'> { }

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

  // Hanya menjumlahkan denda nominal tetap yang pasti dari ontologi (hasNominalSanksi)
  if (fired.some((f) => f.id === 'isTerlambatLaporSPT')) {
    sanksiEst += isOP ? 100_000 : 1_000_000 // Pasal 7 ayat (1) UU KUP
  }
  if (fired.some((f) => f.id === 'isTerlambatLaporSPTMasaPPN')) {
    sanksiEst += 500_000 // Pasal 7 ayat (1) UU KUP
  }
  return { fired, level, sanksiEst, criticalCount, moderateCount, minorCount }
}

export function coretaxCodes(S: Profile, best: Schemes['best']) {
  if (best === 'final') return { kap: '411128', kjs: '420', label: 'PPh Final UMKM PP 55/2022 / PP 20/2026' }
  if (best === 'nppn') return { kap: '411125', kjs: '100', label: 'PPh Orang Pribadi Skema Norma (NPPN)' }
  return S.tipe === 'BADAN'
    ? { kap: '411102', kjs: '200', label: 'PPh Pasal 29 Badan Tahunan (Fasilitas 31E / Normal; KJS 100 untuk angsuran masa Ps. 25)' }
    : { kap: '411125', kjs: '200', label: 'PPh Pasal 29 Orang Pribadi Tahunan (KJS 100 untuk angsuran masa Ps. 25)' }
}

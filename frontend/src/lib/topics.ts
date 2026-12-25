import type { Tipe } from './data'
import type { Profile } from './tax'

/**
 * Topik pajak opsional. Setiap topik membuka satu modul pertanyaan di Langkah 1
 * hanya bila pengguna memilihnya (menggantikan accordion tunggal "Kondisi Perpajakan Tambahan").
 */
export type TopicId =
  | 'pbb' | 'kendaraan' | 'spa'
  | 'sewa' | 'deposito' | 'konstruksi' | 'modal'
  | 'ppn' | 'investasi'

export type TopicGroup = 'daerah' | 'khusus' | 'usaha'

export interface TopicDef {
  id: TopicId
  group: TopicGroup
  title: string
  desc: string
  /** Hanya tampil untuk jenis subjek ini. */
  only?: Tipe
  /** Competency Question yang dicakup (hanya ditampilkan di mode audit). */
  cq: string[]
  /** ID istilah glosarium untuk tombol info di kartu topik. */
  info: string
}

export const TOPIC_GROUP_LABEL: Record<TopicGroup, { title: string; desc: string }> = {
  daerah: { title: 'Pajak daerah', desc: 'Dibayar ke pemerintah daerah.' },
  khusus: { title: 'Penghasilan khusus', desc: 'Dipotong atau dikenai tarif final tersendiri.' },
  usaha: { title: 'Usaha dan investasi', desc: 'Untuk pengusaha dan perusahaan.' },
}

export const TOPICS: TopicDef[] = [
  { id: 'pbb', group: 'daerah', title: 'Punya tanah atau bangunan', desc: 'Hitung PBB-P2 sesuai Perda daerah lokasi properti.', cq: ['CQ-15'], info: 'pbb_p2' },
  { id: 'kendaraan', group: 'daerah', title: 'Punya kendaraan bermotor', desc: 'Cek PKB progresif dan opsen sesuai daerah.', cq: ['CQ-16'], info: 'pkb' },
  { id: 'spa', group: 'daerah', title: 'Menjalankan usaha spa', desc: 'Pajak hiburan (PBJT) dan pengecualian putusan MK.', cq: ['CQ-17'], info: 'pbjt' },
  { id: 'sewa', group: 'khusus', title: 'Menerima uang sewa tanah atau bangunan', desc: 'PPh final 10%, kecuali penginapan.', cq: ['CQ-12'], info: 'final_sewa' },
  { id: 'deposito', group: 'khusus', title: 'Punya deposito atau tabungan berbunga', desc: 'PPh final 20% yang dipotong bank.', cq: ['CQ-12'], info: 'final_deposito' },
  { id: 'konstruksi', group: 'khusus', title: 'Jasa konstruksi atau jual tanah/bangunan', desc: 'PPh final jasa konstruksi dan pengalihan hak.', cq: ['CQ-13'], info: 'final_konstruksi' },
  { id: 'modal', group: 'khusus', title: 'Menerima dividen, bunga pinjaman, atau royalti', desc: 'Pemotongan PPh Pasal 23 dan pengecualian bank.', cq: ['CQ-11'], info: 'pph23' },
  { id: 'ppn', group: 'usaha', title: 'Sudah PKP dan menjual barang/jasa kena pajak', desc: 'PPN 12% (efektif 11%) atau dibebaskan.', cq: ['CQ-14'], info: 'ppn' },
  { id: 'investasi', group: 'usaha', only: 'BADAN', title: 'Rencana investasi baru', desc: 'Tax Holiday, Tax Allowance, atau Padat Karya.', cq: ['CQ-01', 'CQ-02'], info: 'tax_holiday' },
]

export const TOPIC_BY_ID: Record<TopicId, TopicDef> = Object.fromEntries(TOPICS.map((t) => [t.id, t])) as Record<TopicId, TopicDef>

export const topicsFor = (tipe: Tipe) => TOPICS.filter((t) => !t.only || t.only === tipe)

/** Topik "pbb" memakai flag lama `hasPBB`; sisanya disimpan di `topics`. */
export function isTopicOn(S: Profile, id: TopicId): boolean {
  if (id === 'pbb') return !!S.hasPBB
  return !!S.topics?.[id]
}

/** Nilai yang harus dikosongkan saat sebuah topik dimatikan, agar tidak ada angka "gaib" yang ikut dihitung. */
const CLEAR: Record<TopicId, Partial<Profile>> = {
  pbb: { hasPBB: false, belumTahuNJOP: false, lokasiObjekPemdaId: '', njop: 0 },
  kendaraan: { jumlahKendaraan: 0 },
  spa: { jenisSpa: 'none' },
  sewa: { sewaTanahBangunan: 0, isJasaPenginapan: false },
  deposito: { bungaDeposito: 0, pokokDeposito: 0, isDibawahPTKP: false },
  konstruksi: { jasaKonstruksi: 0, pengalihanTanahBangunan: 0 },
  modal: { isPPh23Modal: false, isBankPenerima: false },
  ppn: { dppPPN: 0, jenisPPN: 'none' },
  investasi: {
    nilaiInvestasi: 0, isIndustriPionir: false, isPenanamanModalBaru: false, hasSKF: false,
    isBelumPutusTaxHoliday: false, isTaxAllowance: false, isLokasiTaxAllowance: false, isPadatKarya: false, lokasiProvinsiTA: '',
  },
}

export function topicPatch(S: Profile, id: TopicId, on: boolean): Partial<Profile> {
  const topics = { ...(S.topics ?? {}), [id]: on }
  if (id === 'pbb') return on ? { hasPBB: true, topics } : { ...CLEAR.pbb, topics }
  if (id === 'modal' && on) return { isPPh23Modal: true, topics }
  return on ? { topics } : { ...CLEAR[id], topics }
}

/** Situasi awal yang dipilih pengguna di langkah pertama. */
export interface Situation {
  id: string
  title: string
  desc: string
  examples: string
  tipe: Tipe
  patch: Partial<Profile>
  topics?: TopicId[]
}

export const SITUATIONS: Situation[] = [
  {
    id: 'karyawan', title: 'Karyawan', tipe: 'OP',
    desc: 'Gaji dipotong PPh 21 oleh kantor setiap bulan.',
    examples: 'Pegawai swasta, BUMN, PNS, pensiunan',
    patch: { pekUtama: 'PegawaiTetap_Swasta' },
  },
  {
    id: 'profesional', title: 'Profesional mandiri', tipe: 'OP',
    desc: 'Penghasilan dari keahlian sendiri, tanpa gaji tetap.',
    examples: 'Dokter, pengacara, konsultan, kreator konten',
    patch: { pekUtama: 'Konsultan' },
  },
  {
    id: 'umkm', title: 'Pemilik usaha kecil', tipe: 'OP',
    desc: 'Berjualan barang atau jasa atas nama pribadi.',
    examples: 'Warung, toko, online shop, bengkel',
    patch: { pekUtama: 'Pedagang_Ritel_Grosir' },
  },
  {
    id: 'perusahaan', title: 'Perusahaan', tipe: 'BADAN',
    desc: 'Usaha berbadan hukum atau persekutuan.',
    examples: 'CV, PT, Firma, Koperasi',
    patch: { bentuk: 'PT' },
  },
  {
    id: 'investor', title: 'Perusahaan dengan rencana investasi', tipe: 'BADAN',
    desc: 'Mengincar fasilitas pajak atau berstatus khusus.',
    examples: 'PT Tbk, BUT, Tax Holiday, Tax Allowance',
    patch: { bentuk: 'PT' },
    topics: ['investasi'],
  },
]

/** Pesan bila topik sudah dibuka tetapi isian kuncinya belum ada (tidak memblokir, hanya memperingatkan). */
export function topicIncomplete(S: Profile, id: TopicId): string | undefined {
  switch (id) {
    case 'pbb': return !S.belumTahuNJOP && !(S.njop > 0) ? 'Isi NJOP, atau centang "belum tahu", agar PBB-P2 dihitung.' : undefined
    case 'kendaraan': return !(S.jumlahKendaraan && S.jumlahKendaraan > 0) ? (S.tipe === 'OP' ? 'Pilih urutan kendaraan agar tarif PKB-nya bisa dinilai.' : 'Centang bila badan memiliki kendaraan bermotor.') : undefined
    case 'spa': return !S.jenisSpa || S.jenisSpa === 'none' ? 'Pilih jenis spa agar PBJT-nya bisa dinilai.' : undefined
    case 'sewa': return !(S.sewaTanahBangunan && S.sewaTanahBangunan > 0) ? 'Isi uang sewa setahun.' : undefined
    case 'deposito': return !(S.bungaDeposito && S.bungaDeposito > 0) ? 'Isi bunga deposito setahun.' : undefined
    case 'konstruksi': return !(S.jasaKonstruksi && S.jasaKonstruksi > 0) && !(S.pengalihanTanahBangunan && S.pengalihanTanahBangunan > 0) ? 'Isi nilai jasa konstruksi atau nilai pengalihan.' : undefined
    case 'ppn': return !(S.dppPPN && S.dppPPN > 0) || !S.jenisPPN || S.jenisPPN === 'none' ? 'Isi DPP dan pilih jenis penyerahan agar PPN dihitung.' : undefined
    case 'investasi': return !(S.nilaiInvestasi && S.nilaiInvestasi > 0) ? 'Isi nilai rencana investasi.' : undefined
    default: return undefined
  }
}

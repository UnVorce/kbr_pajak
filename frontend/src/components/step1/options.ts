import { JOB_BY_ID, ONTOLOGY_JOBS, ZONE_LABEL, type JobCategory } from '../../lib/data'
import { ALL_PEMDA } from '../../lib/pemdaData'
import { rp } from '../../lib/tax'
import type { SearchOption } from '../ui'

export const PTKP_CODES = ['TK/0', 'TK/1', 'TK/2', 'TK/3', 'K/0', 'K/1', 'K/2', 'K/3', 'K/I/0', 'K/I/1', 'K/I/2', 'K/I/3']

export function ptkpLabel(code: string): string {
  const parts = code.split('/')
  const dep = Number(parts[parts.length - 1] || 0)
  const depText = dep === 0 ? 'tanpa tanggungan' : `${dep} tanggungan`
  if (parts[0] === 'TK') return `${code} – Tidak Kawin, ${depText}`
  if (parts[1] === 'I') return `${code} – Kawin, penghasilan istri digabung, ${depText}`
  return `${code} – Kawin, ${depText}`
}

const TINGKAT_GROUP: Record<string, string> = {
  PROV: 'Pemerintah Provinsi',
  KOTA: 'Pemerintah Kota',
  KAB: 'Pemerintah Kabupaten',
}

/** Pemda yang berwenang memungut PBB-P2 dan punya Zona NPPN tunggal (DKI Jakarta + semua Kota/Kabupaten). */
export const PEMDA_OPTIONS: SearchOption[] = ALL_PEMDA
  .filter((p) => p.id === 'PROV_DKI_JAKARTA' || p.tingkat !== 'PROV')
  .map((p) => ({
    value: p.id,
    label: p.nama,
    sub: `${ZONE_LABEL[p.zona] ?? p.zona} · PBB-P2 ${p.pbbTarif}% · NJOPTKP ${rp(p.njoptkp)}`,
    group: TINGKAT_GROUP[p.tingkat] ?? 'Pemerintah Daerah',
    badge: p.tingkat,
  }))

const JOB_SUB_DESC: Record<JobCategory, string> = {
  PekerjaanPegawaiTetap: 'Dipotong PPh 21 TER bulanan oleh pemberi kerja (Bukti Potong 1721-A1)',
  PekerjaanPegawaiTidakTetap: 'Pemotongan PPh 21 pegawai tidak tetap / upah harian',
  PekerjaanPesertaKegiatan: 'Pemotongan PPh 21 atas honorarium atau hadiah kegiatan',
  PekerjaanBebas: 'Menggunakan Norma Penghitungan (NPPN PER-17/2015) atau Pembukuan',
  UsahaDagangJasa: 'Dapat menggunakan PPh Final UMKM 0,5% (PP 55/2022) atau Norma NPPN',
}

const JOB_BADGE: Record<JobCategory, string> = {
  PekerjaanPegawaiTetap: 'Pegawai Tetap',
  PekerjaanPegawaiTidakTetap: 'Pegawai Lepas',
  PekerjaanPesertaKegiatan: 'Peserta Kegiatan',
  PekerjaanBebas: 'Pekerjaan Bebas',
  UsahaDagangJasa: 'Usaha / UMKM',
}

export const PRIMARY_JOB_OPTIONS: SearchOption[] = ONTOLOGY_JOBS.map((j) => ({
  value: j.id,
  label: j.label,
  sub: j.id === 'PNS_TNI_Polri_Pejabat'
    ? 'Pemotongan PPh 21 mengikuti ketentuan bendahara / instansi pemerintah'
    : JOB_SUB_DESC[j.kategori],
  group: j.groupLabel,
  badge: j.id === 'PNS_TNI_Polri_Pejabat' ? 'Aparatur / Pejabat' : JOB_BADGE[j.kategori],
}))

export const nppnByZone = (k: { p1: number; p2: number; p3: number }, zona: string) =>
  zona === '10_IbuKota_Provinsi' ? k.p1 : zona === 'IbuKota_Provinsi_Lain' ? k.p2 : k.p3

export const isPegawaiJob = (id: string) => {
  const j = JOB_BY_ID[id]
  return !!j && (j.kategori === 'PekerjaanPegawaiTetap' || j.kategori === 'PekerjaanPegawaiTidakTetap' || j.kategori === 'PekerjaanPesertaKegiatan')
}

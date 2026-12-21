/** Pembersih teks hasil ekstraksi PDF Buku Manual Coretax (panduan DJP) agar terbaca manusia. */
export function cleanPanduan(raw: string): string {
  const truncated = (raw || '').length >= 190 && !/[.!?]\s*$/.test((raw || '').trim())
  let t = (raw || '')
    .replace(/\uFFFD\s*([^\uFFFD]{1,80}?)\s*\uFFFD/g, '“$1”') // �kutip� -> “kutip”
    .replace(/[\uFFFD•●▪]/g, ' ')
    .replace(/\s*-->\s*/g, ' › ')
    .replace(/\s*\[\d+\]/g, '')
  // Buang keterangan gambar / footer halaman yang ikut terekstrak
  t = t.replace(/\s+(GAMBAR\s+\d+|Buku Manual\s*\||Pemilihan Menu).*$/i, '')
  // Buang deretan angka penanda gambar (mis. "3 4 5") di tengah/ujung kalimat
  t = t.replace(/(\s\d{1,2}){2,}(?=\s|$)/g, ' ').replace(/(\s+\d{1,2})\s*$/, '')
  t = t.replace(/\s{2,}/g, ' ').trim()
  // Teks sumber terpotong: buang kata terakhir yang tidak utuh
  if (truncated && !/[.!?”)]$/.test(t)) t = t.replace(/\s+\S*$/, '')
  if (t) t = t.charAt(0).toUpperCase() + t.slice(1)
  if (t && !/[.!?:”)]$/.test(t)) t += '…'
  return t
}

const AMAR: Record<string, string> = {
  KABUL_SELURUHNYA: 'Dikabulkan seluruhnya',
  KABUL_SEBAGIAN: 'Dikabulkan sebagian',
  TOLAK: 'Ditolak',
  TOLAK_SELURUHNYA: 'Ditolak',
  GUGUR: 'Gugur',
  TIDAK_DAPAT_DITERIMA: 'Tidak dapat diterima',
}
export const amarLabel = (v?: string | null) => (v ? AMAR[v] ?? v.replace(/_/g, ' ').toLowerCase().replace(/^\w/, (c) => c.toUpperCase()) : '-')

export const tingkatTone = (v?: string | null): 'bad' | 'warn' | 'neutral' =>
  /TINGGI|BERAT/i.test(v ?? '') ? 'bad' : /SEDANG/i.test(v ?? '') ? 'warn' : 'neutral'

export const tingkatLabel = (v?: string | null) =>
  /TINGGI/i.test(v ?? '') ? 'Berat' : /SEDANG/i.test(v ?? '') ? 'Sedang' : /RENDAH/i.test(v ?? '') ? 'Ringan' : (v ?? '-')

export const KATEGORI_LABEL: Record<string, string> = {
  tarif: 'Tarif', fasilitas: 'Fasilitas', kewajiban: 'Kewajiban', sanksi: 'Sanksi',
}

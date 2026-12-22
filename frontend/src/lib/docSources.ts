/**
 * Tautan dokumen resmi dan kutipan pasal. Datanya dibangkitkan dari korpus oleh `npm run gen:sources`
 * dan dimuat malas (dipecah jadi chunk sendiri) supaya tidak membebani muatan awal.
 */
export interface DocInfo { t: string; u?: string; p?: string }
export interface QuoteInfo { d: string; k: 'pasal' | 'putusan'; x: string }

let docsP: Promise<Record<string, DocInfo>> | null = null
let quotesP: Promise<Record<string, QuoteInfo>> | null = null

export const loadDocs = () => (docsP ??= import('./docSources.json').then((m) => m.default as Record<string, DocInfo>))
export const loadQuotes = () => (quotesP ??= import('./glossaryQuotes.json').then((m) => m.default as Record<string, QuoteInfo>))

export const docIdOf = (loc: string) => loc.split('#')[0]

/** Salinan teks kutipan untuk diunduh (.txt). Sengaja menyertakan peringatan bahwa teks hasil ekstraksi. */
export function buildQuoteFile(p: { title: string; loc: string; text: string; docTitle?: string; pageUrl?: string; pdfUrl?: string }): string {
  const lines = [
    p.docTitle || p.title,
    `Lokasi di basis pengetahuan: ${p.loc}`,
    p.pageUrl ? `Halaman dokumen resmi: ${p.pageUrl}` : 'Halaman dokumen resmi: tidak tersedia di basis data',
    ...(p.pdfUrl ? [`PDF dokumen resmi: ${p.pdfUrl}`] : []),
    '',
    'CATATAN: teks di bawah adalah hasil ekstraksi otomatis dari dokumen asli (PDF) dan dapat mengandung salah baca',
    '(mis. angka atau tanda persen keliru). Selalu rujuk dokumen asli untuk kepastian hukum. Bukan nasihat pajak.',
    '',
    '----------------------------------------------------------------------',
    p.text,
    '',
  ]
  return lines.join('\n')
}

export function downloadTextFile(filename: string, content: string) {
  const blob = new Blob([content], { type: 'text/plain;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = filename
  document.body.appendChild(a)
  a.click()
  a.remove()
  setTimeout(() => URL.revokeObjectURL(url), 1000)
}

export const quoteFileName = (loc: string) => `kutipan_${loc.replace(/[^A-Za-z0-9._-]+/g, '_')}.txt`

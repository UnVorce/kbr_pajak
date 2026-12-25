#!/usr/bin/env node
/**
 * Membangkitkan data sumber hukum untuk antarmuka dari korpus (`../knowledge_json`) dan
 * memeriksa glosarium terhadapnya.
 *
 *   npm run gen:sources           tulis src/lib/docSources.json + src/lib/glossaryQuotes.json
 *   npm run gen:sources -- --check   hanya periksa (tanpa menulis); keluar dengan kode 1 bila ada masalah
 *
 * Pemeriksaan: tiap `loc` di glosarium harus ada di korpus, dan tiap token `expect` harus muncul
 * di teks pasalnya. Dengan begitu rujukan tidak bisa diam-diam rusak.
 *
 * Butuh Node 22.18+ (mengimpor glossary.ts langsung lewat "type stripping").
 */
import fs from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'
import { GLOSSARY } from '../src/lib/glossary.ts'

const here = path.dirname(fileURLToPath(import.meta.url))
const root = path.resolve(here, '../..')
const KJ = path.join(root, 'knowledge_json')
const OUT = path.join(here, '../src/lib')
const CHECK_ONLY = process.argv.includes('--check')

const readJson = (p) => JSON.parse(fs.readFileSync(p, 'utf8'))
const norm = (s) => String(s ?? '').replace(/\s+/g, ' ').trim()
const listDocs = (sub) => {
  const dir = path.join(KJ, sub)
  return fs.existsSync(dir) ? fs.readdirSync(dir).filter((f) => f.endsWith('.json')).map((f) => [f.replace(/\.json$/, ''), path.join(dir, f)]) : []
}

// ---------- 1. metadata dokumen + tautan resmi ----------
const docSources = {}
for (const sub of ['documents', 'perda', 'putusan_mk']) {
  for (const [id, file] of listDocs(sub)) {
    let d
    try { d = readJson(file) } catch { continue }
    const urls = Array.isArray(d.source_urls) ? d.source_urls : []
    const pdf = urls.find((u) => u && u.type === 'pdf')?.url
    const page = urls.find((u) => u && u.type !== 'pdf' && u.url)?.url
    const title = norm(d.judul || (d.nomor_perkara ? `Putusan MK ${d.nomor_perkara}` : id)).slice(0, 150)
    docSources[id] = { t: title, ...(page ? { u: page } : {}), ...(pdf ? { p: pdf } : {}) }
  }
}

// Metadata korpus tidak memuat tautan untuk beberapa PP inti. Tautan di bawah ditambahkan manual (22 Des 2026)
// dari situs resmi peraturan.bpk.go.id, setelah judul halamannya dicocokkan dengan dokumennya. Dipakai HANYA bila
// metadata korpus kosong, sehingga tautan dari korpus selalu diutamakan.
const LINK_FALLBACK = {
  'PP-2023-58': { u: 'https://peraturan.bpk.go.id/Details/274247/pp-no-58-tahun-2023', p: 'https://peraturan.bpk.go.id/Download/332609/PP%20Nomor%2058%20Tahun%202023.pdf' },
  'PP-2017-34': { u: 'https://peraturan.bpk.go.id/Details/64693/pp-no-34-tahun-2017', p: 'https://peraturan.bpk.go.id/Download/54909/PP%20Nomor%2034%20Tahun%202017.pdf' },
  'PP-2000-131': { u: 'https://peraturan.bpk.go.id/Details/53960/pp-no-131-tahun-2000' },
  'PP-2016-34': { u: 'https://peraturan.bpk.go.id/Details/5755/pp-no-34-tahun-2016' },
}
for (const [id, links] of Object.entries(LINK_FALLBACK)) {
  const cur = docSources[id]
  if (cur && !cur.u && !cur.p) docSources[id] = { ...cur, ...links }
}

// ---------- 2. teks pasal untuk lokasi di glosarium ----------
const provCache = new Map()
/** locator -> daftar versi teks, urut prioritas: konsolidasi (terkini) > dokumen asli > perda. */
function provisionsOf(doc) {
  if (provCache.has(doc)) return provCache.get(doc)
  const map = new Map()
  for (const sub of ['consolidated', 'documents', 'perda']) {
    const p = path.join(KJ, sub, `${doc}.json`)
    if (!fs.existsSync(p)) continue
    const d = readJson(p)
    for (const key of ['provisions', 'sub_provisions']) {
      for (const x of d[key] ?? []) {
        if (!x || !x.locator || typeof x.text !== 'string') continue
        const arr = map.get(x.locator) ?? []
        arr.push(norm(x.text))
        map.set(x.locator, arr)
      }
    }
  }
  provCache.set(doc, map)
  return map
}

const hasAll = (text, expect) => (expect ?? []).every((t) => text.toLowerCase().includes(t.toLowerCase()))

function resolveText(loc, expect) {
  const [doc, rest] = loc.split('#')
  const mk = path.join(KJ, 'putusan_mk', `${doc}.json`)
  if (!rest && fs.existsSync(mk)) {
    const d = readJson(mk)
    return { doc, text: norm(`Putusan MK ${d.nomor_perkara} (${d.tanggal_putusan}). AMAR: ${d.amar_lengkap}`), kind: 'putusan' }
  }
  if (!rest) return { doc, text: '', kind: 'dokumen' }
  const m = provisionsOf(doc)
  const parent = loc.split('/').slice(0, 2).join('/')
  const versions = m.get(loc) ?? m.get(parent)
  if (!versions) return null
  return { doc, text: versions.find((t) => hasAll(t, expect)) ?? versions[0], kind: 'pasal' }
}

const quotes = {}
const problems = []
let checked = 0
for (const term of Object.values(GLOSSARY)) {
  for (const src of term.sources) {
    checked++
    const r = resolveText(src.loc, src.expect)
    if (!r) { problems.push(`[${term.id}] lokasi tidak ditemukan di korpus: ${src.loc}`); continue }
    if (r.kind !== 'dokumen') {
      const hay = r.text.toLowerCase()
      for (const tok of src.expect ?? []) {
        if (!hay.includes(tok.toLowerCase())) problems.push(`[${term.id}] ${src.loc}: token "${tok}" tidak ada di teks pasal`)
      }
      quotes[src.loc] = { d: r.doc, k: r.kind, x: r.text.slice(0, 4500) }
    }
    if (!docSources[r.doc]) problems.push(`[${term.id}] dokumen ${r.doc} tidak punya metadata (judul/tautan)`)
  }
}

// ---------- 3. laporan ----------
const total = Object.keys(docSources).length
const withUrl = Object.values(docSources).filter((v) => v.u || v.p).length
const withPdf = Object.values(docSources).filter((v) => v.p).length
console.log(`Dokumen: ${total} (tautan resmi: ${withUrl}, PDF langsung: ${withPdf})`)
console.log(`Istilah glosarium: ${Object.keys(GLOSSARY).length}, sumber diperiksa: ${checked}, kutipan terkumpul: ${Object.keys(quotes).length}`)

const noLink = new Set()
for (const term of Object.values(GLOSSARY)) for (const s of term.sources) {
  const id = s.loc.split('#')[0]
  const d = docSources[id]
  if (d && !d.u && !d.p) noLink.add(id)
}
if (noLink.size) console.log(`Dokumen rujukan glosarium TANPA tautan resmi di metadata: ${[...noLink].join(', ')}`)

if (problems.length) {
  console.error('\nMASALAH:')
  for (const p of problems) console.error('  - ' + p)
}
if (!CHECK_ONLY) {
  fs.writeFileSync(path.join(OUT, 'docSources.json'), JSON.stringify(docSources))
  fs.writeFileSync(path.join(OUT, 'glossaryQuotes.json'), JSON.stringify(quotes))
  console.log(`Ditulis: src/lib/docSources.json (${(JSON.stringify(docSources).length / 1024).toFixed(0)} KB), src/lib/glossaryQuotes.json (${(JSON.stringify(quotes).length / 1024).toFixed(0)} KB)`)
}
process.exit(problems.length ? 1 : 0)

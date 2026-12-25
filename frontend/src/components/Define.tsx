import { useEffect, useState } from 'react'
import { GLOSSARY, type GlossarySource } from '../lib/glossary'
import {
  buildQuoteFile, docIdOf, downloadTextFile, loadDocs, loadQuotes, quoteFileName,
  type DocInfo, type QuoteInfo,
} from '../lib/docSources'
import { cn } from '../lib/cn'
import { useApp, type CiteData } from '../state'
import { Tech } from './audit'
import { Callout, Code, Modal } from './ui'

const hostOf = (u?: string) => { try { return u ? new URL(u).hostname : '' } catch { return '' } }

const actionCls = 'inline-flex min-h-8 cursor-pointer items-center gap-1 rounded-lg border border-line bg-white px-3 text-[13px] font-semibold text-wine no-underline transition-colors hover:border-wine/50 hover:bg-soft'

/**
 * Tindakan atas sebuah rujukan: buka dokumen resmi, unduh PDF-nya, atau unduh kutipan sebagai teks.
 * Dokumen asli ada di situs resmi (peraturan.bpk.go.id); aplikasi ini tidak menyimpan salinannya.
 */
export function SourceActions({ loc, title, quote }: { loc: string; title: string; quote: string }) {
  const [doc, setDoc] = useState<DocInfo | null | undefined>(undefined)
  const id = docIdOf(loc)
  useEffect(() => {
    let alive = true
    loadDocs().then((d) => { if (alive) setDoc(d[id] ?? null) }).catch(() => { if (alive) setDoc(null) })
    return () => { alive = false }
  }, [id])

  const hasLink = !!(doc && (doc.u || doc.p))
  return (
    <div className="mt-2">
      {doc?.t && <p className="m-0 mb-1.5 text-[13px] text-muted">Dokumen: {doc.t}</p>}
      <div className="flex flex-wrap items-center gap-2">
        {doc?.u && (
          <a className={actionCls} href={doc.u} target="_blank" rel="noopener noreferrer">
            Buka dokumen asli<span aria-hidden="true"> ↗</span><span className="sr-only"> ({hostOf(doc.u)}, tab baru)</span>
          </a>
        )}
        {doc?.p && (
          <a className={actionCls} href={doc.p} target="_blank" rel="noopener noreferrer">
            Unduh PDF<span aria-hidden="true"> ↗</span><span className="sr-only"> ({hostOf(doc.p)}, tab baru)</span>
          </a>
        )}
        {quote && (
          <button
            type="button"
            className={actionCls}
            onClick={() => downloadTextFile(quoteFileName(loc), buildQuoteFile({ title, loc, text: quote, docTitle: doc?.t, pageUrl: doc?.u, pdfUrl: doc?.p }))}
          >Unduh kutipan (.txt)</button>
        )}
      </div>
      {doc !== undefined && !hasLink && (
        <p className="m-0 mt-1.5 text-[13px] text-muted">
          Tautan dokumen resmi untuk peraturan ini belum ada di basis data. Cari berdasarkan judulnya di peraturan.bpk.go.id.
        </p>
      )}
      {hasLink && <p className="m-0 mt-1.5 text-xs text-muted">Dokumen asli dibuka dari situs resmi ({hostOf(doc?.p || doc?.u)}), bukan dari server aplikasi ini.</p>}
    </div>
  )
}

/** Isi modal "Lihat dasar hukum" di hasil: kutipan dari mesin aturan + tindakan atas dokumen aslinya. */
export function CiteBody({ cite }: { cite: CiteData }) {
  return (
    <div>
      <p className="m-0 whitespace-pre-wrap">{cite.text}</p>
      <Callout tone="warn" className="mt-3 text-xs">
        Teks ini hasil ekstraksi otomatis dari dokumen asli dan dapat mengandung salah baca (angka atau tanda persen yang keliru). Bandingkan dengan dokumen asli.
      </Callout>
      <SourceActions loc={cite.loc} title={cite.title} quote={cite.text} />
    </div>
  )
}

function SourceItem({ src }: { src: GlossarySource }) {
  const [open, setOpen] = useState(false)
  const [q, setQ] = useState<QuoteInfo | null | undefined>(undefined)
  useEffect(() => {
    let alive = true
    loadQuotes().then((all) => { if (alive) setQ(all[src.loc] ?? null) }).catch(() => { if (alive) setQ(null) })
    return () => { alive = false }
  }, [src.loc])

  return (
    <li className="rounded-xl border border-line bg-white p-3">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <b className="text-sm">{src.label}</b>
        <Tech><Code>{src.loc}</Code></Tech>
      </div>
      {q && (
        <button
          type="button"
          aria-expanded={open}
          onClick={() => setOpen((v) => !v)}
          className="mt-1.5 min-h-8 cursor-pointer border-0 bg-transparent p-0 text-[13px] font-semibold text-wine underline underline-offset-2"
        >{open ? 'Sembunyikan kutipan' : 'Lihat kutipan pasal'}</button>
      )}
      {q === null && <p className="m-0 mt-1.5 text-[13px] text-muted">Rujukan setingkat dokumen; tidak ada kutipan pasal tertentu.</p>}
      {open && q && (
        <div className="mt-2">
          <p className="m-0 mb-1 text-xs font-semibold text-muted">{q.k === 'putusan' ? 'Putusan (hasil ekstraksi)' : 'Teks pasal (hasil ekstraksi)'}</p>
          <blockquote className="m-0 max-h-60 overflow-y-auto overscroll-contain whitespace-pre-wrap rounded-lg border border-line bg-[#faf8f8] p-3 text-[13px] leading-relaxed text-ink">{q.x}</blockquote>
          <Callout tone="warn" className="mt-2 text-xs">
            Teks ini hasil ekstraksi otomatis dan dapat mengandung salah baca. {src.note ?? 'Bandingkan dengan dokumen asli.'}
          </Callout>
        </div>
      )}
      <SourceActions loc={src.loc} title={src.label} quote={q?.x ?? ''} />
    </li>
  )
}

/** Dialog penjelasan istilah dari glosarium. */
export function DefinitionDialog() {
  const { defineId, define, closeDefine } = useApp()
  const t = defineId ? GLOSSARY[defineId] : undefined
  if (!t) return null
  return (
    <Modal title={t.term} onClose={closeDefine}>
      <div className="flex flex-col gap-4">
        <p className="m-0 font-semibold text-wine">{t.short}</p>
        {t.assumption && (
          <Callout tone="warn" className="text-xs">Ini asumsi atau konvensi aplikasi, bukan ketentuan hukum.</Callout>
        )}
        <section>
          <h3 className="mb-1.5 text-sm font-bold">Pengertian</h3>
          <div className="flex flex-col gap-2">
            {t.body.map((p, i) => <p key={i} className="m-0">{p}</p>)}
          </div>
        </section>
        <section>
          <h3 className="mb-1.5 text-sm font-bold">Dasar hukum</h3>
          {t.sources.length === 0 ? (
            <p className="m-0 text-muted">Tidak ada rujukan peraturan langsung; ini penjelasan operasional aplikasi.</p>
          ) : (
            <ul className="m-0 flex list-none flex-col gap-2.5 p-0">
              {t.sources.map((s) => <SourceItem key={s.loc + s.label} src={s} />)}
            </ul>
          )}
        </section>
        {t.see && t.see.length > 0 && (
          <section>
            <h3 className="mb-1.5 text-sm font-bold">Lihat juga</h3>
            <div className="flex flex-wrap gap-2">
              {t.see.filter((id) => GLOSSARY[id]).map((id) => (
                <button
                  key={id}
                  type="button"
                  onClick={() => define(id)}
                  className={cn('min-h-8 cursor-pointer rounded-full border border-line bg-white px-3 text-[13px] font-semibold text-wine transition-colors hover:border-wine/50 hover:bg-soft')}
                >{GLOSSARY[id].term}</button>
              ))}
            </div>
          </section>
        )}
        <p className="m-0 border-t border-line pt-3 text-xs leading-relaxed text-muted">
          Ringkasan ini disusun dari kutipan di atas untuk tujuan edukasi. Belum divalidasi pakar pajak dan bukan nasihat pajak; untuk keputusan penting, rujuk dokumen asli atau konfirmasi ke KPP, Bapenda, atau konsultan berizin.
        </p>
      </div>
    </Modal>
  )
}

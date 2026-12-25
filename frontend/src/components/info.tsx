import { GLOSSARY } from '../lib/glossary'
import { cn } from '../lib/cn'
import { useApp } from '../state'

/** Tombol kecil "apa ini?" yang membuka penjelasan istilah beserta dasar hukumnya. */
export function InfoBtn({ term, className }: { term: string; className?: string }) {
  const { define } = useApp()
  const t = GLOSSARY[term]
  if (!t) return null
  return (
    <button
      type="button"
      onClick={(e) => { e.preventDefault(); e.stopPropagation(); define(term) }}
      aria-label={`Apa itu ${t.term}? Buka penjelasan dan dasar hukum`}
      title="Apa ini? Klik untuk penjelasan dan dasar hukum"
      className={cn(
        'inline-flex h-7 w-7 shrink-0 cursor-pointer items-center justify-center rounded-full border border-line bg-white text-wine transition-colors hover:border-wine/50 hover:bg-soft',
        className,
      )}
    >
      <svg viewBox="0 0 24 24" width="16" height="16" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" aria-hidden="true">
        <circle cx="12" cy="12" r="9" />
        <path d="M12 11v5M12 8h.01" />
      </svg>
    </button>
  )
}

/** Baris "Apa bedanya?" berisi istilah yang bisa diklik, untuk pilihan yang tidak bisa memuat tombol sendiri. */
export function TermChips({ label = 'Apa bedanya?', terms }: { label?: string; terms: { id: string; text?: string }[] }) {
  const { define } = useApp()
  const list = terms.filter((t) => GLOSSARY[t.id])
  if (list.length === 0) return null
  return (
    <div className="mt-2 flex flex-wrap items-center gap-x-2 gap-y-1.5 text-[13px]">
      <span className="text-muted">{label}</span>
      {list.map((t) => (
        <button
          key={t.id}
          type="button"
          onClick={() => define(t.id)}
          className="min-h-8 cursor-pointer rounded-full border border-line bg-white px-3 font-semibold text-wine transition-colors hover:border-wine/50 hover:bg-soft"
        >
          {t.text ?? GLOSSARY[t.id].term}
        </button>
      ))}
    </div>
  )
}

import {
  useEffect, useMemo, useRef, useState,
  type ButtonHTMLAttributes, type InputHTMLAttributes, type ReactNode, type SelectHTMLAttributes,
} from 'react'

export const cn = (...a: (string | false | null | undefined)[]) => a.filter(Boolean).join(' ')

export function useDebounced<T>(value: T, ms = 350) {
  const [v, setV] = useState(value)
  useEffect(() => { const t = setTimeout(() => setV(value), ms); return () => clearTimeout(t) }, [value, ms])
  return v
}

export const Card = ({ children, className }: { children: ReactNode; className?: string }) => (
  <div className={cn('rounded-2xl border border-line bg-card p-5 shadow-sm', className)}>{children}</div>
)

type Tone = 'neutral' | 'ok' | 'bad' | 'warn' | 'info'
const TONE: Record<Tone, string> = {
  neutral: 'bg-soft border-[#9c969a] text-ink',
  ok: 'bg-ok-bg border-ok-border text-ok-text',
  bad: 'bg-[#f1d9dc] border-[#d9a9af] text-err',
  warn: 'bg-gold-bg border-gold-border text-gold',
  info: 'bg-blue-bg border-blue-border text-blue-text',
}
export const Pill = ({ tone = 'neutral', children, className }: { tone?: Tone; children: ReactNode; className?: string }) => (
  <span className={cn('inline-block whitespace-nowrap rounded-full border px-3 py-1 text-xs font-semibold', TONE[tone], className)}>{children}</span>
)

export const Code = ({ children, className }: { children: ReactNode; className?: string }) => (
  <code className={cn('rounded bg-soft px-1.5 py-0.5 font-mono text-xs text-wine', className)}>{children}</code>
)

type BtnProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'wine' | 'light' | 'line' | 'outline'; size?: 'md' | 'sm' }
export function Btn({ variant = 'wine', size = 'md', className, ...p }: BtnProps) {
  return (
    <button
      type="button"
      {...p}
      className={cn(
        'inline-flex cursor-pointer items-center justify-center rounded-[10px] font-bold transition disabled:cursor-not-allowed disabled:opacity-50',
        size === 'md' ? 'min-h-11 px-5 py-3 text-sm' : 'min-h-9 rounded-lg px-3.5 py-1.5 text-[13px]',
        variant === 'wine' && 'bg-wine text-white shadow-sm hover:bg-bur',
        variant === 'light' && 'bg-mist text-ink hover:bg-white',
        variant === 'outline' && 'border-[1.5px] border-wine bg-white text-wine hover:bg-[#faf4f7]',
        variant === 'line' && 'border-[1.5px] border-mist bg-transparent text-mist hover:bg-white/10',
        className,
      )}
    />
  )
}

export function Field({ label, hint, htmlFor, right, children }: { label: string; hint?: ReactNode; htmlFor?: string; right?: ReactNode; children: ReactNode }) {
  return (
    <div className="mb-4">
      <div className="mb-1.5 flex items-baseline justify-between gap-3">
        <label htmlFor={htmlFor} className="text-sm font-semibold text-ink">{label}</label>
        {right}
      </div>
      {children}
      {hint && <small className="mt-1.5 block text-[13px] leading-snug text-muted">{hint}</small>}
    </div>
  )
}

const inputCls = 'w-full min-h-11 rounded-[10px] border-[1.5px] border-line bg-white px-3 text-sm'
export const Input = (p: InputHTMLAttributes<HTMLInputElement>) => <input {...p} className={cn(inputCls, p.className)} />
export const Select = (p: SelectHTMLAttributes<HTMLSelectElement>) => <select {...p} className={cn(inputCls, 'cursor-pointer', p.className)} />

export function Seg<T extends string>({ value, options, onChange }: { value: T; options: { value: T; label: string }[]; onChange: (v: T) => void }) {
  return (
    <div className="flex flex-wrap gap-2" role="group">
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          aria-pressed={value === o.value}
          onClick={() => onChange(o.value)}
          className={cn(
            'min-h-10 cursor-pointer rounded-[10px] border-[1.5px] px-4 text-[13px] font-semibold transition',
            value === o.value ? 'border-wine bg-wine text-mist' : 'border-line bg-white hover:bg-soft',
          )}
        >{o.label}</button>
      ))}
    </div>
  )
}

/**
 * Searchable Dropdown (Combobox):
 * Tampil sebagai satu tombol dropdown rapi. Saat dibuka, muncul kotak pencarian
 * DI DALAM popup dropdown, mendukung ratusan/ribuan item (390 Pemda, 30 Profesi, 1.453 KBLI).
 */
export interface SearchOption {
  value: string
  label: string
  sub?: string
  group?: string
  badge?: string
}

export function SearchSelect({
  value,
  options,
  onChange,
  placeholder = 'Pilih...',
  searchPlaceholder = 'Ketik untuk mencari...',
  maxVisible = 120,
}: {
  value: string
  options: SearchOption[]
  onChange: (val: string) => void
  placeholder?: string
  searchPlaceholder?: string
  maxVisible?: number
}) {
  const [open, setOpen] = useState(false)
  const [q, setQ] = useState('')
  const boxRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)

  const selected = useMemo(() => options.find((o) => o.value === value), [options, value])

  const filtered = useMemo(() => {
    const term = q.trim().toLowerCase()
    if (!term) return options.slice(0, maxVisible)
    const tokens = term.split(/\s+/)
    const matches: SearchOption[] = []
    for (const o of options) {
      const hay = `${o.label} ${o.sub ?? ''} ${o.group ?? ''} ${o.badge ?? ''} ${o.value}`.toLowerCase()
      if (tokens.every((t) => hay.includes(t))) {
        matches.push(o)
        if (matches.length >= maxVisible) break
      }
    }
    return matches
  }, [options, q, maxVisible])

  // Kelompokkan berdasarkan `group` bila tersedia
  const grouped = useMemo(() => {
    const map = new Map<string, SearchOption[]>()
    for (const item of filtered) {
      const g = item.group ?? ''
      const arr = map.get(g)
      if (arr) arr.push(item)
      else map.set(g, [item])
    }
    return Array.from(map.entries())
  }, [filtered])

  useEffect(() => {
    if (!open) return
    const t = setTimeout(() => inputRef.current?.focus(), 10)
    const onDocClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) setOpen(false)
    }
    const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape') setOpen(false) }
    document.addEventListener('mousedown', onDocClick)
    window.addEventListener('keydown', onKey)
    return () => {
      clearTimeout(t)
      document.removeEventListener('mousedown', onDocClick)
      window.removeEventListener('keydown', onKey)
    }
  }, [open])

  return (
    <div ref={boxRef} className="relative">
      <button
        type="button"
        aria-haspopup="listbox"
        aria-expanded={open}
        onClick={() => { setOpen((v) => !v); setQ('') }}
        className={cn(
          'flex min-h-11 w-full cursor-pointer items-center justify-between gap-2 rounded-[10px] border-[1.5px] bg-white px-3 py-2 text-left text-sm transition',
          open ? 'border-wine ring-2 ring-wine/20' : 'border-line hover:border-wine/60',
        )}
      >
        <span className="min-w-0 flex-1 whitespace-normal break-words leading-snug">
          {selected ? (
            <span className="font-semibold text-ink">{selected.label}</span>
          ) : (
            <span className="text-muted">{placeholder}</span>
          )}
        </span>
        {selected?.badge && (
          <span className="shrink-0 rounded bg-soft px-2 py-0.5 font-mono text-xs font-semibold text-wine">
            {selected.badge}
          </span>
        )}
        <span className="ml-1 shrink-0 text-xs text-muted">{open ? '▲' : '▼'}</span>
      </button>

      {open && (
        <div className="absolute left-0 right-0 z-50 mt-1.5 overflow-hidden rounded-xl border-2 border-wine bg-white shadow-xl">
          <div className="border-b border-line bg-card p-2">
            <input
              ref={inputRef}
              type="text"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              placeholder={searchPlaceholder}
              className="w-full rounded-lg border border-line bg-white px-3 py-2 text-xs focus:border-wine focus:outline-none"
            />
            <div className="mt-1 flex items-center justify-between px-1 text-xs text-muted">
              <span>Menampilkan {filtered.length} dari {options.length} pilihan</span>
              {q && (
                <button type="button" onClick={() => setQ('')} className="cursor-pointer border-0 bg-transparent font-semibold text-wine">
                  Reset
                </button>
              )}
            </div>
          </div>

          <div role="listbox" className="max-h-68 overflow-y-auto p-1">
            {filtered.length === 0 ? (
              <div className="px-3 py-4 text-center text-xs text-muted">
                Tidak ditemukan hasil untuk &ldquo;{q}&rdquo;.
              </div>
            ) : (
              grouped.map(([groupName, items]) => (
                <div key={groupName || '_default'} className="mb-1 last:mb-0">
                  {groupName && (
                    <div className="sticky top-0 bg-soft/95 px-2.5 py-1 font-mono text-xs font-bold uppercase tracking-wider text-wine">
                      {groupName}
                    </div>
                  )}
                  {items.map((o) => {
                    const active = o.value === value
                    return (
                      <button
                        key={o.value}
                        type="button"
                        role="option"
                        aria-selected={active}
                        onClick={() => { onChange(o.value); setOpen(false) }}
                        className={cn(
                          'flex w-full cursor-pointer items-center justify-between gap-2 rounded-lg px-2.5 py-2 text-left text-xs transition',
                          active ? 'bg-wine text-mist font-bold' : 'text-ink hover:bg-soft',
                        )}
                      >
                        <div className="min-w-0 flex-1">
                          <div className="whitespace-normal break-words leading-snug">{o.label}</div>
                          {o.sub && (
                            <div className={cn('whitespace-normal break-words leading-snug text-xs', active ? 'text-mist/80' : 'text-muted')}>
                              {o.sub}
                            </div>
                          )}
                        </div>
                        {o.badge && (
                          <span className={cn(
                            'shrink-0 rounded px-1.5 py-0.5 font-mono text-xs font-semibold',
                            active ? 'bg-white/20 text-white' : 'bg-soft text-wine',
                          )}>
                            {o.badge}
                          </span>
                        )}
                      </button>
                    )
                  })}
                </div>
              ))
            )}
          </div>
        </div>
      )}
    </div>
  )
}

/**
 * MoneyField:
 * Mendukung ketik angka bebas tidak bulat (mis. Rp 8.375.450 atau Rp 142.750.000)
 * sekaligus slider bantu untuk geser cepat.
 */
export function MoneyField({
  id,
  label,
  value,
  onChange,
  min = 0,
  max = 5_000_000_000,
  step = 500_000,
  hints,
  hint,
}: {
  id: string
  label: string
  value: number
  onChange: (n: number) => void
  min?: number
  max?: number
  step?: number
  hints?: string[]
  hint?: ReactNode
}) {
  const formatted = Math.round(value).toLocaleString('id-ID')

  function handleTextChange(raw: string) {
    const digits = raw.replace(/[^0-9]/g, '')
    const num = digits === '' ? 0 : Number(digits)
    if (!Number.isNaN(num)) onChange(num)
  }

  return (
    <Field label={label} htmlFor={id} hint={hint}>
      <div className="mb-2 flex items-center rounded-[10px] border-[1.5px] border-line bg-white px-3 focus-within:border-wine">
        <span className="mr-2 select-none font-mono text-sm font-bold text-wine">Rp</span>
        <input
          id={id}
          type="text"
          inputMode="numeric"
          value={formatted}
          onChange={(e) => handleTextChange(e.target.value)}
          className="min-h-11 w-full border-0 bg-transparent text-lg font-extrabold tracking-tight text-wine focus:outline-none"
          aria-label={label}
        />
        <span className="ml-2 shrink-0 font-mono text-xs text-muted">ketik bebas</span>
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={Math.min(max, Math.max(min, value))}
        onChange={(e) => onChange(Number(e.target.value))}
        aria-label={`${label} (slider)`}
      />
      {hints && (
        <div className="mt-1 flex justify-between text-xs text-muted">
          {hints.map((h) => <span key={h}>{h}</span>)}
        </div>
      )}
    </Field>
  )
}

export function PercentField({
  id,
  label,
  value,
  onChange,
  amountPreview,
  min = 1,
  max = 60,
}: {
  id: string
  label: string
  value: number
  onChange: (n: number) => void
  amountPreview?: string
  min?: number
  max?: number
}) {
  return (
    <Field label={label} htmlFor={id}>
      <div className="mb-2 flex items-center justify-between gap-3">
        <div className="flex w-36 items-center rounded-[10px] border-[1.5px] border-line bg-white px-3 focus-within:border-wine">
          <input
            id={id}
            type="number"
            step="0.5"
            min={0}
            max={100}
            value={value}
            onChange={(e) => {
              const v = parseFloat(e.target.value)
              onChange(Number.isNaN(v) ? 0 : Math.min(100, Math.max(0, v)))
            }}
            className="min-h-10 w-full border-0 bg-transparent text-base font-extrabold text-wine focus:outline-none"
          />
          <span className="font-mono text-sm font-bold text-wine">%</span>
        </div>
        {amountPreview && <span className="text-xs font-semibold text-muted">Laba bersih: <b className="text-wine">{amountPreview}</b></span>}
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={0.5}
        value={Math.min(max, Math.max(min, value))}
        onChange={(e) => onChange(Number(e.target.value))}
      />
    </Field>
  )
}

export function Check({ checked, onChange, title, sub }: { checked: boolean; onChange: (v: boolean) => void; title: ReactNode; sub?: ReactNode }) {
  return (
    <label className={cn('mb-2 flex cursor-pointer items-start gap-3 rounded-[10px] border p-3 transition', checked ? 'border-wine bg-[#faf4f7]' : 'border-line bg-white hover:bg-soft')}>
      <input type="checkbox" className="mt-1 h-[18px] w-[18px] shrink-0 accent-wine" checked={checked} onChange={(e) => onChange(e.target.checked)} />
      <span className="text-sm"><b className="block font-semibold">{title}</b>{sub && <small className="mt-0.5 block text-xs leading-snug text-muted">{sub}</small>}</span>
    </label>
  )
}

export function Modal({ title, meta, onClose, children }: { title: string; meta?: string; onClose: () => void; children: ReactNode }) {
  useEffect(() => {
    const h = (e: KeyboardEvent) => e.key === 'Escape' && onClose()
    window.addEventListener('keydown', h)
    return () => window.removeEventListener('keydown', h)
  }, [onClose])
  return (
    <div className="fixed inset-0 z-[999] flex items-center justify-center bg-ink/75 p-5 backdrop-blur-[3px]" onClick={onClose} role="dialog" aria-modal="true">
      <div className="relative w-full max-w-[680px] rounded-2xl border border-line bg-card p-6 shadow-2xl sm:p-7" onClick={(e) => e.stopPropagation()}>
        <button onClick={onClose} aria-label="Tutup" className="absolute right-[18px] top-4 cursor-pointer border-0 bg-transparent text-2xl font-bold text-muted hover:text-wine">×</button>
        <h3 className="m-0 pr-8 text-lg font-bold">{title}</h3>
        {meta && <div className="my-3 inline-block rounded-md bg-soft px-2.5 py-1 font-mono text-xs text-wine">{meta}</div>}
        <div className="max-h-[60vh] overflow-y-auto rounded-[10px] border border-line bg-[#faf8f8] p-4 text-sm leading-relaxed">{children}</div>
      </div>
    </div>
  )
}

export const Eyebrow = ({ children }: { children: ReactNode }) => (
  <p className="mb-2 font-mono text-xs font-semibold uppercase tracking-[.08em] text-wine">{children}</p>
)
export const StepTitle = ({ eyebrow, title, lead }: { eyebrow: string; title: string; lead: string }) => (
  <header className="mb-6">
    <Eyebrow>{eyebrow}</Eyebrow>
    <h2 className="mb-2 text-[clamp(20px,2vw,26px)] font-extrabold leading-tight tracking-tight">{title}</h2>
    <p className="max-w-[760px] text-sm leading-relaxed text-muted">{lead}</p>
  </header>
)

/** Judul bagian bernomor di dalam kartu form. */
export const SectionHeading = ({ n, title, desc, right }: { n: number | string; title: string; desc?: ReactNode; right?: ReactNode }) => (
  <div className="mb-5 flex items-start justify-between gap-3 border-b border-line pb-4">
    <div className="flex items-start gap-3">
      <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-wine text-sm font-extrabold text-white">{n}</span>
      <div>
        <h3 className="text-base font-bold leading-snug">{title}</h3>
        {desc && <p className="mt-0.5 text-[13px] leading-snug text-muted">{desc}</p>}
      </div>
    </div>
    {right}
  </div>
)

/** Kotak informasi singkat (petunjuk / peringatan / catatan). */
export function Callout({ tone = 'info', title, children, className }: { tone?: 'info' | 'warn' | 'ok' | 'bad'; title?: ReactNode; children: ReactNode; className?: string }) {
  const cls = {
    info: 'border-blue-border bg-blue-bg text-blue-text',
    warn: 'border-gold-border bg-gold-bg text-ink',
    ok: 'border-ok-border bg-ok-bg text-ok-text',
    bad: 'border-bad-border bg-bad-bg text-bad-text',
  }[tone]
  return (
    <div className={cn('rounded-xl border p-3.5 text-[13px] leading-relaxed', cls, className)} role={tone === 'bad' ? 'alert' : undefined}>
      {title && <b className="mb-0.5 block">{title}</b>}
      {children}
    </div>
  )
}

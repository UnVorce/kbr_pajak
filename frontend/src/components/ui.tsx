import {
  useCallback, useEffect, useId, useMemo, useRef, useState,
  type ButtonHTMLAttributes, type InputHTMLAttributes, type KeyboardEvent as ReactKeyboardEvent,
  type ReactNode, type SelectHTMLAttributes,
} from 'react'
import { cn } from '../lib/cn'
import { rpShort } from '../lib/tax'
import { InfoBtn } from './info'

export { cn }
export { useDebounced } from '../lib/useDebounced'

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

/** Kode teknis (ID ontologi, KAP-KJS, rujukan pasal). `translate="no"` agar tidak diubah oleh terjemahan otomatis browser. */
export const Code = ({ children, className }: { children: ReactNode; className?: string }) => (
  <code translate="no" className={cn('rounded bg-soft px-1.5 py-0.5 font-mono text-xs text-wine', className)}>{children}</code>
)

type BtnProps = ButtonHTMLAttributes<HTMLButtonElement> & { variant?: 'wine' | 'light' | 'line' | 'outline'; size?: 'md' | 'sm' }
export function Btn({ variant = 'wine', size = 'md', className, ...p }: BtnProps) {
  return (
    <button
      type="button"
      {...p}
      className={cn(
        'inline-flex cursor-pointer items-center justify-center rounded-[10px] font-bold transition-colors disabled:cursor-not-allowed disabled:opacity-50',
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

export function Field({ label, hint, htmlFor, right, info, children }: { label: string; hint?: ReactNode; htmlFor?: string; right?: ReactNode; info?: string; children: ReactNode }) {
  return (
    <div className="mb-4">
      <div className="mb-1.5 flex items-center justify-between gap-3">
        <span className="flex items-center gap-1.5">
          <label htmlFor={htmlFor} className="text-sm font-semibold text-ink">{label}</label>
          {info && <InfoBtn term={info} />}
        </span>
        {right}
      </div>
      {children}
      {hint && <small className="mt-1.5 block text-[13px] leading-snug text-muted">{hint}</small>}
    </div>
  )
}

const inputCls = 'w-full min-h-11 rounded-[10px] border-[1.5px] border-line bg-white px-3 text-sm'
export const Input = (p: InputHTMLAttributes<HTMLInputElement>) => <input autoComplete="off" {...p} className={cn(inputCls, p.className)} />
export const Select = (p: SelectHTMLAttributes<HTMLSelectElement>) => <select {...p} className={cn(inputCls, 'cursor-pointer', p.className)} />

export function Seg<T extends string>({ value, options, onChange, label }: { value: T; options: { value: T; label: string }[]; onChange: (v: T) => void; label?: string }) {
  return (
    <div className="flex flex-wrap gap-2" role="group" aria-label={label}>
      {options.map((o) => (
        <button
          key={o.value}
          type="button"
          aria-pressed={value === o.value}
          onClick={() => onChange(o.value)}
          className={cn(
            'min-h-10 cursor-pointer rounded-[10px] border-[1.5px] px-4 text-[13px] font-semibold transition-colors',
            value === o.value ? 'border-wine bg-wine text-mist' : 'border-line bg-white hover:bg-soft',
          )}
        >{o.label}</button>
      ))}
    </div>
  )
}

/**
 * Searchable Dropdown (Combobox ARIA):
 * satu tombol rapi; saat dibuka muncul kotak cari di dalam popup. Mendukung ratusan/ribuan item
 * (390 Pemda, 30 Profesi, 1.453 KBLI) dan bisa dioperasikan penuh dengan keyboard
 * (↑ ↓ Home End Enter Esc Tab). Daftar dipotong sampai `maxVisible` supaya DOM tetap ringan.
 */
export interface SearchOption {
  value: string
  label: string
  sub?: string
  group?: string
  badge?: string
}

const fmtN = (n: number) => n.toLocaleString('id-ID')

export function SearchSelect({
  value,
  options,
  onChange,
  label,
  id,
  placeholder = 'Pilih…',
  searchPlaceholder = 'Ketik untuk mencari…',
  maxVisible = 100,
}: {
  value: string
  options: SearchOption[]
  onChange: (val: string) => void
  /** Nama field untuk pembaca layar. */
  label: string
  /** id tombol pemicu, agar bisa dituju dari daftar "isian yang kurang". */
  id?: string
  placeholder?: string
  searchPlaceholder?: string
  maxVisible?: number
}) {
  const uid = useId()
  const listId = `${uid}-list`
  const optId = (i: number) => `${uid}-opt-${i}`
  const [open, setOpen] = useState(false)
  const [q, setQ] = useState('')
  const [active, setActive] = useState(0)
  const boxRef = useRef<HTMLDivElement>(null)
  const inputRef = useRef<HTMLInputElement>(null)
  const triggerRef = useRef<HTMLButtonElement>(null)

  const selected = useMemo(() => options.find((o) => o.value === value), [options, value])

  const { shown, total } = useMemo(() => {
    const term = q.trim().toLowerCase()
    if (!term) return { shown: options.slice(0, maxVisible), total: options.length }
    const tokens = term.split(/\s+/)
    const matches: SearchOption[] = []
    for (const o of options) {
      const hay = `${o.label} ${o.sub ?? ''} ${o.group ?? ''} ${o.badge ?? ''} ${o.value}`.toLowerCase()
      if (tokens.every((t) => hay.includes(t))) matches.push(o)
    }
    return { shown: matches.slice(0, maxVisible), total: matches.length }
  }, [options, q, maxVisible])

  // Kelompokkan berdasarkan `group`; `flat` mengikuti urutan tampil agar indeks keyboard sinkron.
  const grouped = useMemo(() => {
    const map = new Map<string, SearchOption[]>()
    for (const item of shown) {
      const g = item.group ?? ''
      const arr = map.get(g)
      if (arr) arr.push(item)
      else map.set(g, [item])
    }
    return Array.from(map.entries())
  }, [shown])
  const flat = useMemo(() => grouped.flatMap(([, items]) => items), [grouped])
  const indexOf = useMemo(() => new Map(flat.map((o, i) => [o.value, i])), [flat])

  const close = useCallback((refocus: boolean) => {
    setOpen(false)
    if (refocus) triggerRef.current?.focus()
  }, [])

  const choose = useCallback((val: string) => {
    onChange(val)
    close(true)
  }, [onChange, close])

  useEffect(() => {
    if (!open) return
    const t = setTimeout(() => inputRef.current?.focus(), 10)
    const onDocClick = (e: MouseEvent) => {
      if (boxRef.current && !boxRef.current.contains(e.target as Node)) setOpen(false)
    }
    document.addEventListener('mousedown', onDocClick)
    return () => {
      clearTimeout(t)
      document.removeEventListener('mousedown', onDocClick)
    }
  }, [open])

  useEffect(() => {
    if (!open) return
    document.getElementById(optId(active))?.scrollIntoView({ block: 'nearest' })
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [active, open])

  function openPopup() {
    setQ('')
    const idx = options.slice(0, maxVisible).findIndex((o) => o.value === value)
    setActive(idx >= 0 ? idx : 0)
    setOpen(true)
  }

  function onKeyDown(e: ReactKeyboardEvent<HTMLInputElement>) {
    const last = flat.length - 1
    if (e.key === 'ArrowDown') { e.preventDefault(); setActive((i) => Math.min(last, i + 1)) }
    else if (e.key === 'ArrowUp') { e.preventDefault(); setActive((i) => Math.max(0, i - 1)) }
    else if (e.key === 'Home') { e.preventDefault(); setActive(0) }
    else if (e.key === 'End') { e.preventDefault(); setActive(Math.max(0, last)) }
    else if (e.key === 'Enter') { e.preventDefault(); const o = flat[active]; if (o) choose(o.value) }
    else if (e.key === 'Escape') { e.preventDefault(); e.stopPropagation(); close(true) }
    else if (e.key === 'Tab') close(false)
  }

  return (
    <div ref={boxRef} className="relative">
      <button
        ref={triggerRef}
        id={id}
        type="button"
        aria-haspopup="listbox"
        aria-expanded={open}
        aria-controls={open ? listId : undefined}
        aria-label={`${label}: ${selected ? selected.label : 'belum dipilih'}`}
        onClick={() => (open ? close(false) : openPopup())}
        className={cn(
          'flex min-h-11 w-full cursor-pointer items-center justify-between gap-2 rounded-[10px] border-[1.5px] bg-white px-3 py-2 text-left text-sm transition-colors',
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
          <span translate="no" className="shrink-0 rounded bg-soft px-2 py-0.5 font-mono text-xs font-semibold text-wine">
            {selected.badge}
          </span>
        )}
        <span aria-hidden="true" className="ml-1 shrink-0 text-xs text-muted">{open ? '▲' : '▼'}</span>
      </button>

      {open && (
        <div className="absolute left-0 right-0 z-50 mt-1.5 overflow-hidden rounded-xl border-2 border-wine bg-white shadow-xl">
          <div className="border-b border-line bg-card p-2">
            <input
              ref={inputRef}
              type="text"
              role="combobox"
              aria-expanded="true"
              aria-controls={listId}
              aria-autocomplete="list"
              aria-activedescendant={flat.length ? optId(active) : undefined}
              aria-label={`Cari ${label}`}
              autoComplete="off"
              spellCheck={false}
              value={q}
              onChange={(e) => { setQ(e.target.value); setActive(0) }}
              onKeyDown={onKeyDown}
              placeholder={searchPlaceholder}
              className="w-full rounded-lg border border-line bg-white px-3 py-2 text-sm focus:border-wine focus:outline-none focus-visible:ring-2 focus-visible:ring-wine/30"
            />
            <div className="mt-1 flex items-center justify-between gap-2 px-1 text-xs text-muted">
              <span aria-live="polite">
                {total > shown.length
                  ? `Menampilkan ${fmtN(shown.length)} dari ${fmtN(total)}. Ketik untuk mempersempit.`
                  : `${fmtN(total)} pilihan`}
              </span>
              {q && (
                <button type="button" onClick={() => { setQ(''); setActive(0); inputRef.current?.focus() }} className="cursor-pointer border-0 bg-transparent font-semibold text-wine">
                  Hapus
                </button>
              )}
            </div>
          </div>

          <div role="listbox" id={listId} aria-label={label} className="max-h-72 overflow-y-auto overscroll-contain p-1">
            {flat.length === 0 ? (
              <div className="px-3 py-4 text-center text-sm text-muted">
                Tidak ditemukan hasil untuk &ldquo;{q}&rdquo;.
              </div>
            ) : (
              grouped.map(([groupName, items]) => (
                <div key={groupName || '_default'} role="presentation" className="mb-1 last:mb-0">
                  {groupName && (
                    <div role="presentation" className="sticky top-0 bg-soft/95 px-2.5 py-1 text-xs font-bold text-wine">
                      {groupName}
                    </div>
                  )}
                  {items.map((o) => {
                    const i = indexOf.get(o.value) ?? 0
                    const isSel = o.value === value
                    const isAct = i === active
                    return (
                      <div
                        key={o.value}
                        id={optId(i)}
                        role="option"
                        aria-selected={isSel}
                        onMouseDown={(e) => e.preventDefault()}
                        onClick={() => choose(o.value)}
                        onMouseMove={() => { if (!isAct) setActive(i) }}
                        className={cn(
                          'flex w-full cursor-pointer items-center justify-between gap-2 rounded-lg px-2.5 py-2 text-left text-sm transition-colors',
                          isSel ? 'bg-wine text-mist font-bold' : isAct ? 'bg-soft text-ink' : 'text-ink',
                          isAct && 'outline outline-2 -outline-offset-2 outline-wine/50',
                        )}
                      >
                        <div className="min-w-0 flex-1">
                          <div className="whitespace-normal break-words leading-snug">{o.label}</div>
                          {o.sub && (
                            <div className={cn('whitespace-normal break-words text-xs leading-snug', isSel ? 'text-mist/80' : 'text-muted')}>
                              {o.sub}
                            </div>
                          )}
                        </div>
                        {o.badge && (
                          <span translate="no" className={cn(
                            'shrink-0 rounded px-1.5 py-0.5 font-mono text-xs font-semibold',
                            isSel ? 'bg-white/20 text-white' : 'bg-soft text-wine',
                          )}>
                            {o.badge}
                          </span>
                        )}
                      </div>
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
 * MoneyField: ketik angka bebas (mis. Rp 8.375.450) + slider bantu + chip nilai cepat yang bisa diklik.
 * Label ujung slider (min dan maks) selalu akurat; chip menggantikan label tengah yang dulu tidak sejajar slider.
 */
export interface MoneyPreset { label: string; value: number }

export function MoneyField({
  id,
  label,
  value,
  onChange,
  min = 0,
  max = 5_000_000_000,
  step = 500_000,
  presets,
  hint,
  info,
}: {
  id: string
  label: string
  value: number
  onChange: (n: number) => void
  min?: number
  max?: number
  step?: number
  presets?: MoneyPreset[]
  hint?: ReactNode
  info?: string
}) {
  const formatted = value ? Math.round(value).toLocaleString('id-ID') : ''

  function handleTextChange(raw: string) {
    const digits = raw.replace(/[^0-9]/g, '')
    const num = digits === '' ? 0 : Number(digits)
    if (!Number.isNaN(num)) onChange(num)
  }

  return (
    <Field label={label} htmlFor={id} hint={hint} info={info}>
      <div className="mb-2 flex items-center rounded-[10px] border-[1.5px] border-line bg-white px-3 focus-within:border-wine focus-within:ring-2 focus-within:ring-wine/20">
        <span aria-hidden="true" className="mr-2 select-none font-mono text-sm font-bold text-wine">Rp</span>
        <input
          id={id}
          type="text"
          inputMode="numeric"
          autoComplete="off"
          spellCheck={false}
          value={formatted}
          placeholder="0"
          onChange={(e) => handleTextChange(e.target.value)}
          className="min-h-11 w-full border-0 bg-transparent text-lg font-extrabold tracking-tight text-wine tabular-nums placeholder:font-semibold placeholder:text-muted/60 focus:outline-none"
        />
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={step}
        value={Math.min(max, Math.max(min, value))}
        onChange={(e) => onChange(Number(e.target.value))}
        aria-label={`${label} (slider)`}
        aria-valuetext={`Rp ${Math.round(value).toLocaleString('id-ID')}`}
      />
      <div className="mt-0.5 flex justify-between text-xs text-muted tabular-nums" aria-hidden="true">
        <span>{rpShort(min)}</span>
        <span>{rpShort(max)}</span>
      </div>
      {presets && presets.length > 0 && (
        <div className="mt-2 flex flex-wrap items-center gap-1.5" role="group" aria-label={`Nilai cepat untuk ${label}`}>
          <span className="text-xs text-muted">Isi cepat:</span>
          {presets.map((p) => (
            <button
              key={p.label}
              type="button"
              aria-pressed={value === p.value}
              onClick={() => onChange(p.value)}
              className={cn(
                'min-h-8 cursor-pointer rounded-full border px-3 text-xs font-semibold transition-colors',
                value === p.value ? 'border-wine bg-[#faf4f7] text-wine' : 'border-line bg-white text-ink hover:border-wine/50',
              )}
            >{p.label}</button>
          ))}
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
  info,
  badge,
}: {
  id: string
  label: string
  value: number
  onChange: (n: number) => void
  amountPreview?: string
  min?: number
  max?: number
  info?: string
  /** Label kecil di samping nama, mis. "Asumsi". */
  badge?: string
}) {
  return (
    <Field label={badge ? `${label} (${badge})` : label} htmlFor={id} info={info}>
      <div className="mb-2 flex items-center justify-between gap-3">
        <div className="flex w-36 items-center rounded-[10px] border-[1.5px] border-line bg-white px-3 focus-within:border-wine focus-within:ring-2 focus-within:ring-wine/20">
          <input
            id={id}
            type="number"
            inputMode="decimal"
            autoComplete="off"
            step="0.5"
            min={0}
            max={100}
            value={value}
            onChange={(e) => {
              const v = parseFloat(e.target.value)
              onChange(Number.isNaN(v) ? 0 : Math.min(100, Math.max(0, v)))
            }}
            className="min-h-10 w-full border-0 bg-transparent text-base font-extrabold text-wine tabular-nums focus:outline-none"
          />
          <span aria-hidden="true" className="font-mono text-sm font-bold text-wine">%</span>
        </div>
        {amountPreview && <span className="text-xs font-semibold text-muted">Laba bersih: <b className="text-wine tabular-nums">{amountPreview}</b></span>}
      </div>
      <input
        type="range"
        min={min}
        max={max}
        step={0.5}
        value={Math.min(max, Math.max(min, value))}
        onChange={(e) => onChange(Number(e.target.value))}
        aria-label={`${label} (slider)`}
        aria-valuetext={`${value} persen`}
      />
    </Field>
  )
}

export function Check({ checked, onChange, title, sub, info }: { checked: boolean; onChange: (v: boolean) => void; title: ReactNode; sub?: ReactNode; info?: string }) {
  return (
    <div className="mb-2 flex items-start gap-1.5">
      <label className={cn('flex min-w-0 flex-1 cursor-pointer items-start gap-3 rounded-[10px] border p-3 transition-colors', checked ? 'border-wine bg-[#faf4f7]' : 'border-line bg-white hover:bg-soft')}>
        <input type="checkbox" className="mt-1 h-[18px] w-[18px] shrink-0 accent-wine" checked={checked} onChange={(e) => onChange(e.target.checked)} />
        <span className="text-sm"><b className="block font-semibold">{title}</b>{sub && <small className="mt-0.5 block text-xs leading-snug text-muted">{sub}</small>}</span>
      </label>
      {info && <InfoBtn term={info} className="mt-2.5" />}
    </div>
  )
}

export interface RadioCardOption<T extends string | number> {
  value: T
  title: string
  desc?: ReactNode
  /** Label kecil di kanan atas, mis. tarif. */
  badge?: string
  /** ID istilah glosarium untuk tombol info. */
  info?: string
  disabled?: boolean
}

/** Pilihan tunggal berbentuk kartu. Memakai radio asli (panah keyboard bekerja), tombol info berada di luar label. */
export function RadioCards<T extends string | number>({
  name, label, value, options, onChange, cols = 1,
}: {
  name: string
  label: string
  value: T
  options: RadioCardOption<T>[]
  onChange: (v: T) => void
  cols?: 1 | 2 | 3
}) {
  return (
    <div role="radiogroup" aria-label={label} className={cn('grid gap-2', cols === 2 && 'sm:grid-cols-2', cols === 3 && 'sm:grid-cols-3')}>
      {options.map((o) => {
        const on = o.value === value
        return (
          <div key={String(o.value)} className="flex items-start gap-1.5">
            <label
              className={cn(
                'flex min-w-0 flex-1 cursor-pointer items-start gap-3 rounded-[10px] border-[1.5px] p-3 transition-colors has-[:focus-visible]:ring-2 has-[:focus-visible]:ring-wine/40',
                on ? 'border-wine bg-[#faf4f7]' : 'border-line bg-white hover:bg-soft',
                o.disabled && 'cursor-not-allowed opacity-60',
              )}
            >
              <input
                type="radio"
                name={name}
                checked={on}
                disabled={o.disabled}
                onChange={() => onChange(o.value)}
                className="mt-1 h-[18px] w-[18px] shrink-0 accent-wine"
              />
              <span className="min-w-0 flex-1 text-sm">
                <span className="flex flex-wrap items-center justify-between gap-2">
                  <b className="font-semibold">{o.title}</b>
                  {o.badge && <span translate="no" className="rounded bg-soft px-2 py-0.5 font-mono text-xs font-semibold text-wine tabular-nums">{o.badge}</span>}
                </span>
                {o.desc && <small className="mt-0.5 block text-xs leading-snug text-muted">{o.desc}</small>}
              </span>
            </label>
            {o.info && <InfoBtn term={o.info} className="mt-2.5" />}
          </div>
        )
      })}
    </div>
  )
}

const FOCUSABLE = 'a[href], button:not([disabled]), input:not([disabled]), select:not([disabled]), textarea:not([disabled]), [tabindex]:not([tabindex="-1"])'

/** Dialog aksesibel: fokus masuk ke dialog, Tab tidak keluar, Esc menutup, fokus kembali ke pemicu, scroll latar dikunci. */
export function Modal({ title, meta, onClose, children }: { title: string; meta?: string; onClose: () => void; children: ReactNode }) {
  const titleId = useId()
  const dialogRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    const prevFocus = document.activeElement as HTMLElement | null
    const prevOverflow = document.body.style.overflow
    document.body.style.overflow = 'hidden'
    dialogRef.current?.focus()
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') { onClose(); return }
      if (e.key !== 'Tab' || !dialogRef.current) return
      const items = Array.from(dialogRef.current.querySelectorAll<HTMLElement>(FOCUSABLE))
      if (items.length === 0) { e.preventDefault(); return }
      const first = items[0], last = items[items.length - 1]
      if (e.shiftKey && (document.activeElement === first || document.activeElement === dialogRef.current)) { e.preventDefault(); last.focus() }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus() }
    }
    window.addEventListener('keydown', onKey)
    return () => {
      window.removeEventListener('keydown', onKey)
      document.body.style.overflow = prevOverflow
      prevFocus?.focus?.()
    }
  }, [onClose])

  return (
    <div className="fixed inset-0 z-[999] flex items-center justify-center overscroll-contain bg-ink/75 p-5 backdrop-blur-[3px]" onClick={onClose}>
      <div
        ref={dialogRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby={titleId}
        tabIndex={-1}
        className="relative w-full max-w-[680px] rounded-2xl border border-line bg-card p-6 shadow-2xl focus:outline-none sm:p-7"
        onClick={(e) => e.stopPropagation()}
      >
        <button type="button" onClick={onClose} aria-label="Tutup" className="absolute right-[18px] top-4 min-h-9 min-w-9 cursor-pointer rounded-lg border-0 bg-transparent text-2xl font-bold text-muted hover:text-wine">×</button>
        <h2 id={titleId} className="m-0 pr-8 text-lg font-bold">{title}</h2>
        {meta && <div translate="no" className="my-3 inline-block rounded-md bg-soft px-2.5 py-1 font-mono text-xs text-wine">{meta}</div>}
        <div className="max-h-[60vh] overflow-y-auto overscroll-contain rounded-[10px] border border-line bg-[#faf8f8] p-4 text-sm leading-relaxed">{children}</div>
      </div>
    </div>
  )
}

export const Eyebrow = ({ children }: { children: ReactNode }) => (
  <p className="mb-1.5 text-sm font-semibold text-wine">{children}</p>
)

/** Judul halaman (satu `h1` per halaman aplikasi). */
export const StepTitle = ({ eyebrow, title, lead }: { eyebrow?: string; title: string; lead: string }) => (
  <header className="mb-6">
    {eyebrow && <Eyebrow>{eyebrow}</Eyebrow>}
    <h1 className="mb-2 text-balance text-[clamp(22px,2.2vw,28px)] font-extrabold leading-tight tracking-tight">{title}</h1>
    <p className="max-w-[760px] text-pretty text-[15px] leading-relaxed text-muted">{lead}</p>
  </header>
)

/** Judul bagian bernomor di dalam kartu form. */
export const SectionHeading = ({ n, title, desc, right }: { n: number | string; title: string; desc?: ReactNode; right?: ReactNode }) => (
  <div className="mb-5 flex items-start justify-between gap-3 border-b border-line pb-4">
    <div className="flex items-start gap-3">
      <span aria-hidden="true" className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-wine text-sm font-extrabold text-white">{n}</span>
      <div>
        <h2 className="text-base font-bold leading-snug">{title}</h2>
        {desc && <p className="mt-0.5 text-[13px] leading-snug text-muted">{desc}</p>}
      </div>
    </div>
    {right}
  </div>
)

/** Kotak informasi singkat. `live` = diumumkan pembaca layar saat muncul (untuk status asinkron). */
export function Callout({ tone = 'info', title, children, className, live }: { tone?: 'info' | 'warn' | 'ok' | 'bad'; title?: ReactNode; children: ReactNode; className?: string; live?: boolean }) {
  const cls = {
    info: 'border-blue-border bg-blue-bg text-blue-text',
    warn: 'border-gold-border bg-gold-bg text-ink',
    ok: 'border-ok-border bg-ok-bg text-ok-text',
    bad: 'border-bad-border bg-bad-bg text-bad-text',
  }[tone]
  const role = tone === 'bad' ? 'alert' : live ? 'status' : undefined
  return (
    <div className={cn('rounded-xl border p-3.5 text-[13px] leading-relaxed', cls, className)} role={role} aria-live={live ? 'polite' : undefined}>
      {title && <b className="mb-0.5 block">{title}</b>}
      {children}
    </div>
  )
}

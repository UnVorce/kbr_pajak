import type { ReactNode } from 'react'
import { useApp } from '../state'
import { cn } from './ui'

/**
 * Mode audit: menyembunyikan jejak teknis (ID ontologi, kode aturan, penanda CQ) dari pengguna umum,
 * dan menampilkannya untuk penguji / pakar.
 */
export function Tech({ children }: { children: ReactNode }) {
  const { auditMode } = useApp()
  return auditMode ? <>{children}</> : null
}

/** Penanda Competency Question (CQ-xx), hanya tampil di mode audit. */
export function CqTag({ ids, className }: { ids: string[]; className?: string }) {
  const { auditMode } = useApp()
  if (!auditMode || ids.length === 0) return null
  return (
    <span translate="no" className={cn('inline-flex flex-wrap gap-1', className)}>
      {ids.map((id) => (
        <span key={id} className="rounded border border-wine/30 bg-[#faf4f7] px-1.5 py-0.5 font-mono text-xs font-bold text-wine">{id}</span>
      ))}
    </span>
  )
}

/**
 * Tombol rujukan hukum. Pengguna umum melihat teks yang jelas ("Lihat dasar hukum"),
 * mode audit menampilkan kode lokasi sumber (source_locator) apa adanya.
 */
export function LocButton({ loc, onClick, className }: { loc: string; onClick: () => void; className?: string }) {
  const { auditMode } = useApp()
  return (
    <button
      type="button"
      onClick={onClick}
      aria-label={auditMode ? `Lihat kutipan pasal ${loc}` : 'Lihat dasar hukum'}
      className={cn(
        'cursor-pointer rounded border border-line bg-[#faf8f9] px-2 py-0.5 text-xs font-medium text-wine transition-colors hover:bg-soft',
        auditMode && 'font-mono',
        className,
      )}
    >
      {auditMode ? <span translate="no">{loc}</span> : 'Lihat dasar hukum'}
    </button>
  )
}

/** Sakelar mode audit untuk header. */
export function AuditSwitch() {
  const { auditMode, setAuditMode } = useApp()
  return (
    <button
      type="button"
      role="switch"
      aria-checked={auditMode}
      onClick={() => setAuditMode(!auditMode)}
      title="Tampilkan kode aturan, ID ontologi, dan rujukan teknis. Untuk penguji dan pakar."
      className={cn(
        'inline-flex min-h-9 cursor-pointer items-center gap-2 rounded-full border px-3 text-xs font-semibold transition-colors',
        auditMode
          ? 'border-[#ffb8d6]/60 bg-[#ffb8d6]/15 text-[#ffd6e8]'
          : 'border-white/20 bg-transparent text-mist hover:bg-white/10',
      )}
    >
      <span aria-hidden="true" className={cn('relative h-4 w-7 shrink-0 rounded-full transition-colors', auditMode ? 'bg-[#ffb8d6]' : 'bg-white/30')}>
        <span className={cn('absolute top-0.5 h-3 w-3 rounded-full bg-ink transition-[left]', auditMode ? 'left-3.5' : 'left-0.5')} />
      </span>
      Mode audit
    </button>
  )
}

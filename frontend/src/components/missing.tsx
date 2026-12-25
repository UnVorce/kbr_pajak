import type { MissingItem } from '../lib/tax'
import { useApp } from '../state'

/** Gulir ke isian dan beri fokus. Bila belum di Langkah 1, pindah dulu lalu lompat. */
export function useJumpToField() {
  const { step, showLanding, showCq, setStep } = useApp()
  return (anchor: string) => {
    const go = () => {
      const el = anchor ? document.getElementById(anchor) : null
      if (!el) return
      el.scrollIntoView({ behavior: 'smooth', block: 'center' })
      window.setTimeout(() => (el as HTMLElement).focus?.({ preventScroll: true }), 350)
    }
    if (step !== 1 || showLanding || showCq) { setStep(1); window.setTimeout(go, 600) } else go()
  }
}

/** Daftar isian wajib yang belum terisi; tiap butir bisa diklik untuk menuju isiannya. */
export function MissingList({ items, className }: { items: MissingItem[]; className?: string }) {
  const jump = useJumpToField()
  return (
    <ul className={className ?? 'm-0 list-none space-y-1.5 p-0 text-sm'}>
      {items.map((m) => (
        <li key={m.label}>
          <button
            type="button"
            onClick={() => jump(m.anchor)}
            className="flex min-h-9 w-full cursor-pointer items-center gap-2 rounded-lg border-0 bg-transparent p-0 text-left text-sm transition-colors hover:text-wine"
          >
            <span aria-hidden="true" className="inline-block h-4 w-4 shrink-0 rounded-full border-2 border-wine/50" />
            <span className="underline decoration-line underline-offset-4">{m.label}</span>
          </button>
        </li>
      ))}
    </ul>
  )
}

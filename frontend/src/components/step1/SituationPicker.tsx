import { SITUATIONS } from '../../lib/topics'
import { useApp } from '../../state'
import { StepTitle } from '../ui'

/** Langkah pertama: pengguna memilih situasi. Tidak ada data contoh; semua pertanyaan menyesuaikan pilihan ini. */
export function SituationPicker() {
  const { startSituation, goCq } = useApp()
  return (
    <section className="pt-2">
      <StepTitle
        title="Mana yang paling menggambarkan Anda?"
        lead="Pilih satu untuk memulai. Pertanyaan berikutnya menyesuaikan pilihan ini, dan Anda bisa menambah topik lain (properti, kendaraan, sewa, investasi, dan lainnya) sesudahnya."
      />
      <ul className="m-0 grid list-none grid-cols-1 gap-3 p-0 sm:grid-cols-2 lg:grid-cols-3">
        {SITUATIONS.map((s) => (
          <li key={s.id}>
            <button
              type="button"
              onClick={() => startSituation(s.id)}
              className="group flex h-full min-h-[148px] w-full cursor-pointer flex-col rounded-2xl border border-line bg-white p-5 text-left shadow-sm transition-colors hover:border-wine hover:bg-[#fdf9fb]"
            >
              <span className="mb-1 text-[17px] font-extrabold leading-snug text-ink">{s.title}</span>
              <span className="mb-2 text-sm leading-snug text-muted">{s.desc}</span>
              <span className="mb-3 text-[13px] leading-snug text-ink/80">Contoh: {s.examples}</span>
              <span className="mt-auto text-sm font-bold text-wine group-hover:underline">Pilih &rarr;</span>
            </button>
          </li>
        ))}
      </ul>
      <p className="mt-5 text-sm text-muted">
        Hanya ingin menguji skenario Competency Question?{' '}
        <button type="button" onClick={goCq} className="cursor-pointer border-0 bg-transparent p-0 font-semibold text-wine underline underline-offset-2">Buka panel uji 20 CQ</button>
      </p>
    </section>
  )
}

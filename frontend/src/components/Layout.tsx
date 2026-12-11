import { useState, type ReactNode } from 'react'
import { useApp } from '../state'
import { Btn, Modal, Pill, cn } from './ui'

const STEPS = [
  { n: 1, short: 'Asesmen & Risiko', title: 'Tahap 1: Profil & Deteksi Risiko', desc: 'Klasifikasi profesi, tarif daerah (Perda), TER PPh 21, & risiko audit.' },
  { n: 2, short: 'Strategi Skema', title: 'Tahap 2: Komparasi Skema Pajak', desc: 'Memilih skema terhemat secara legal (Final vs Norma vs Umum).' },
  { n: 3, short: 'Kewajiban & Kalender', title: 'Tahap 3: Kewajiban & Kalender', desc: 'Status SPT 1770/1771, pembukuan, & tanggal jatuh tempo.' },
  { n: 4, short: 'Yurisprudensi CBR', title: 'Tahap 4: CBR Yurisprudensi', desc: 'Pencocokan putusan Pengadilan Pajak & bukti menang.' },
  { n: 5, short: 'Playbook Coretax', title: 'Tahap 5: Playbook Coretax', desc: 'Panduan modul bayar, Kode Billing KAP & KJS.' },
  { n: 6, short: 'Dasar Hukum', title: 'Tahap 6: Rantai Dasar Hukum', desc: 'Validasi teks naskah pasal konsolidasi resmi.' },
]

export function AppShell({ children }: { children: ReactNode }) {
  const { profile, step, setStep, citeData, closeCite, backendOnline, reasoning } = useApp()
  const [mobileOpen, setMobileOpen] = useState(false)

  return (
    <div className="min-h-screen">
      {/* TOP BAR */}
      <header className="sticky top-0 z-50 border-b border-wine bg-ink text-mist">
        <div className="mx-auto flex max-w-[1240px] items-center justify-between gap-3 px-6 py-3">
          <a href="#top" onClick={(e) => { e.preventDefault(); setStep(1) }} className="flex items-center gap-2.5 text-mist no-underline">
            <svg width="36" height="36" viewBox="0 0 40 40" aria-hidden="true">
              <rect width="40" height="40" rx="10" fill="#5A0334" />
              <path d="M20 8l10 4v8c0 6-4.2 10.4-10 12-5.8-1.6-10-6-10-12v-8z" fill="none" stroke="#DBDBDB" strokeWidth="2" />
              <path d="M15 19h10M15 23h10M17 15v12" stroke="#DBDBDB" strokeWidth="2" strokeLinecap="round" fill="none" />
            </svg>
            <span className="leading-tight">
              <b className="block text-[17px]">PajakKu</b>
              <span className="block text-[11px] text-lt">Mitigasi Risiko &amp; Yurisprudensi</span>
            </span>
          </a>

          <nav className="hidden items-center gap-1 lg:flex" aria-label="Navigasi utama">
            {STEPS.map((s) => (
              <button
                key={s.n}
                type="button"
                onClick={() => setStep(s.n)}
                className={cn(
                  'cursor-pointer rounded-lg border-0 px-3 py-1.5 text-[13px] font-semibold transition',
                  step === s.n ? 'bg-wine text-white' : 'bg-transparent text-mist hover:bg-white/10',
                )}
              >{s.short}</button>
            ))}
          </nav>

          <div className="flex items-center gap-2.5">
            <span
              title={backendOnline ? 'Terhubung ke API Reasoning HermiT (v2.0.0)' : 'Mode offline / fallback lokal'}
              className={cn(
                'hidden sm:inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 font-mono text-[11px] font-semibold',
                backendOnline
                  ? 'border-emerald-400/40 bg-emerald-500/15 text-emerald-200'
                  : 'border-amber-400/40 bg-amber-500/15 text-amber-200',
              )}
            >
              <span className={cn('h-1.5 w-1.5 rounded-full', backendOnline ? 'bg-emerald-400' : 'bg-amber-400')} />
              {backendOnline ? (reasoning.isFetching ? 'HermiT…' : 'BE Online') : 'Offline'}
            </span>
            <span className="rounded-full border border-white/20 bg-white/10 px-3 py-1 font-mono text-[11px] font-semibold text-mist">
              {profile.tipe === 'OP' ? 'Subjek: Orang Pribadi' : `Subjek: Badan (${profile.bentuk})`}
            </span>
            <button
              type="button"
              onClick={() => setMobileOpen((v) => !v)}
              aria-label="Buka menu"
              aria-expanded={mobileOpen}
              className="flex h-9 w-9 cursor-pointer items-center justify-center rounded-lg border border-white/25 bg-transparent text-lg text-mist lg:hidden"
            >☰</button>
          </div>
        </div>

        {mobileOpen && (
          <div className="flex flex-col gap-1 border-t border-wine bg-bur px-6 py-3 lg:hidden">
            {STEPS.map((s) => (
              <button
                key={s.n}
                type="button"
                onClick={() => { setStep(s.n); setMobileOpen(false) }}
                className="cursor-pointer border-0 bg-transparent py-2 text-left text-sm font-semibold text-mist"
              >Tahap {s.n}: {s.short}</button>
            ))}
          </div>
        )}
      </header>

      <main id="top">
        {/* HERO */}
        <section className="border-b-2 border-wine bg-gradient-to-br from-ink via-bur to-wine px-6 py-11 text-mist">
          <div className="mx-auto flex max-w-[1240px] flex-wrap items-center justify-between gap-8">
            <div className="min-w-0 flex-1 basis-[540px]">
              <p className="mb-2.5 font-mono text-xs uppercase tracking-[.08em] text-lt">
                Sistem Pakar Perpajakan Terpadu · {profile.tipe === 'OP' ? 'Wajib Pajak Orang Pribadi' : 'Wajib Pajak Badan Usaha'}
              </p>
              <h1 className="mb-3 text-[clamp(26px,3.4vw,40px)] font-extrabold leading-[1.15] tracking-tight">
                Mitigasi Risiko Pajak, Tarif Daerah, &amp; Yurisprudensi Hukum
              </h1>
              <p className="mb-5 max-w-[660px] text-[15px] text-lt">
                Platform pendampingan kepatuhan perpajakan cerdas untuk Wajib Pajak Orang Pribadi dan Badan Usaha. Memandu Anda dari identifikasi risiko fiskal, kalkulasi TER PPh 21, penetapan Perda lokal, hingga preseden putusan Pengadilan Pajak:
              </p>

              <div className="mb-5 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
                {[
                  ['01', 'DIAGNOSTIK & PROFESI', 'Profil & Risiko Fiskal', 'Mendiagnosis pekerjaan utama & sampingan, PPh 21 TER, tarif Perda daerah, dan 10 pola risiko audit.'],
                  ['02', 'STRATEGI HEMAT', 'Optimasi Skema Pajak', 'Komparasi matematis PPh Final 0,5% PP 55/2022 vs Norma NPPN PER-17/2015 vs Skema Pembukuan.'],
                  ['03', 'KEPATUHAN & KASUS', 'Kalender & Preseden CBR', 'Jadwal tenggat resmi & pembelajaran ratio decidendi 284 putusan riil Pengadilan Pajak.'],
                  ['04', 'EKSEKUSI PEMBAYARAN', 'Playbook Coretax DJP', 'Panduan langkah pembayaran KAP/KJS akurat & rujukan pasal hukum kanonik.'],
                ].map(([num, tag, b, p]) => (
                  <div key={num} className="rounded-xl border border-white/18 bg-white/8 p-3.5">
                    <div className="mb-1.5 inline-flex items-center gap-1.5 font-mono text-[11px] font-bold text-lt">
                      <span className="inline-flex h-5 w-5 items-center justify-center rounded-full bg-wine-light text-[11px] text-white">{num}</span> {tag}
                    </div>
                    <b className="mb-1 block text-[13.5px] text-white">{b}</b>
                    <p className="m-0 text-xs leading-snug text-lt">{p}</p>
                  </div>
                ))}
              </div>

              <div className="flex flex-wrap items-center gap-3">
                <Btn variant="light" onClick={() => setStep(1)}>Mulai Asesmen Bertahap</Btn>
                <Btn variant="line" onClick={() => setStep(5)}>Buka Playbook Coretax</Btn>
              </div>
            </div>

            <div className="min-w-[260px] flex-1 basis-[320px] rounded-2xl border border-wine-light bg-black/25 p-5">
              <div className="font-mono text-xs uppercase tracking-[.08em] text-lt">Alur Tahapan Kepatuhan Terpadu</div>
              <ol className="mt-3.5 list-none space-y-2.5 p-0">
                {STEPS.map((s) => (
                  <li key={s.n} onClick={() => setStep(s.n)} className="flex cursor-pointer items-start gap-2.5 text-[13px] hover:opacity-90">
                    <i className={cn('inline-flex h-[22px] w-[22px] shrink-0 items-center justify-center rounded-full font-mono text-xs font-bold not-italic', step === s.n ? 'bg-white text-wine' : 'bg-wine text-mist')}>{s.n}</i>
                    <div><b className="block">{s.title}</b><span className="text-xs text-lt">{s.desc}</span></div>
                  </li>
                ))}
              </ol>
            </div>
          </div>
        </section>

        <div className="mx-auto max-w-[1240px] px-6">
          {/* STEPPER BAR */}
          <nav id="stepper" aria-label="Tahapan Navigasi Task" className="my-6 flex gap-2 overflow-x-auto rounded-[14px] border border-line bg-card p-2.5">
            {STEPS.map((s) => {
              const active = step === s.n
              return (
                <button
                  key={s.n}
                  type="button"
                  onClick={() => setStep(s.n)}
                  className={cn(
                    'flex min-w-[155px] flex-1 cursor-pointer items-center gap-2.5 rounded-[10px] border-[1.5px] px-3.5 py-2.5 text-left text-[13px] font-bold transition',
                    active ? 'border-wine bg-wine text-mist shadow-md' : 'border-transparent bg-soft text-ink hover:border-line',
                  )}
                >
                  <span className={cn('inline-flex h-6 w-6 shrink-0 items-center justify-center rounded-full font-mono text-xs font-extrabold', active ? 'bg-mist text-wine' : 'bg-wine text-mist')}>
                    {s.n}
                  </span>
                  <span>{s.short}</span>
                </button>
              )
            })}
          </nav>

          {children}
        </div>
      </main>

      {/* FOOTER */}
      <footer className="mt-16 bg-ink px-6 pb-8 pt-12 text-mist">
        <div className="mx-auto flex max-w-[1240px] flex-wrap justify-between gap-8 border-b border-[#3a3236] pb-8">
          <div>
            <b className="text-xl tracking-tight text-white">PajakKu · Knowledge-Based System</b>
            <p className="my-2 max-w-[520px] text-[13px] leading-relaxed text-lt">
              Sistem Informasi Prosedur dan Mitigasi Risiko Perpajakan Indonesia Menggunakan Reasoning Berbasis Ontologi dan Case-Based Reasoning Yurisprudensi.
            </p>
            <p className="mt-1.5 text-[13px] font-semibold text-mist">
              Program Studi Sains Data · Fakultas Teknologi Informasi dan Sains Data (FATISDA) · Universitas Sebelas Maret (UNS)
            </p>
          </div>
          <div>
            <b className="text-white">Tujuan Pembangunan Berkelanjutan (SDGs)</b>
            <div className="mt-2.5 flex flex-wrap gap-2">
              {['SDG 16: Keadilan & Kelembagaan Tangguh', 'SDG 8: Pekerjaan Layak & Pertumbuhan Ekonomi', 'SDG 17: Kemitraan untuk Mencapai Tujuan', 'SDG 9: Industri, Inovasi, & Infrastruktur'].map((x) => (
                <span key={x} className="rounded-md border border-white/12 bg-white/8 px-2.5 py-1 text-[11px] text-mist">{x}</span>
              ))}
            </div>
          </div>
        </div>
        <div className="mx-auto mt-6 max-w-[1240px] text-xs leading-relaxed text-[#8e888b]">
          Dikembangkan untuk mata kuliah Knowledge-Based Reasoning (KBR), Program Studi Sains Data, Fakultas Teknologi Informasi dan Sains Data (FATISDA), Universitas Sebelas Maret (UNS). Seluruh formula matematis, batasan ambang omzet, tabel TER PP 58/2023, tarif Perda daerah, dan preseden yurisprudensi bersumber dari basis data hukum perpajakan nasional.
        </div>
      </footer>

      {citeData && (
        <Modal title={citeData.title} meta={`Locator Resmi: ${citeData.loc}`} onClose={closeCite}>
          {citeData.text}
        </Modal>
      )}
    </div>
  )
}

export function StepFooter({ prev, next, label }: { prev?: { step: number; text: string }; next: { step: number; text: string }; label: string }) {
  const { setStep } = useApp()
  return (
    <div className="mt-7 flex flex-wrap items-center justify-between gap-3 rounded-[14px] border border-line bg-card px-5 py-4">
      {prev ? <Btn variant="light" onClick={() => setStep(prev.step)}>&larr; {prev.text}</Btn> : <span />}
      <span className="font-mono text-xs font-semibold text-muted">{label}</span>
      <Btn variant="wine" onClick={() => setStep(next.step)}>{next.text} &rarr;</Btn>
    </div>
  )
}

export { Pill }

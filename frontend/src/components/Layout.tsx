import { useState, type ReactNode } from 'react'
import { CQ_BY_ID, evaluateChecks } from '../lib/cqScenarios'
import type { MissingItem } from '../lib/tax'
import { useApp } from '../state'
import { AuditSwitch } from './audit'
import { CqPage } from './CqPage'
import { CiteBody, DefinitionDialog } from './Define'
import { MissingList } from './missing'
import { Btn, Card, Modal, Pill, StepTitle, cn } from './ui'

export const STEPS = [
  { n: 1, short: 'Profil & Risiko', title: 'Profil & Deteksi Risiko', desc: 'Isi profil singkat, lihat estimasi pajak dan risiko sanksi.' },
  { n: 2, short: 'Skema Hemat', title: 'Pilih Skema Pajak Terhemat', desc: 'Bandingkan PPh Final, Normal, dan Norma (NPPN).' },
  { n: 3, short: 'Kewajiban & Jadwal', title: 'Kewajiban & Jadwal Lapor', desc: 'Apa saja yang wajib dilakukan dan kapan tenggatnya.' },
  { n: 4, short: 'Contoh Putusan', title: 'Contoh Putusan Sengketa', desc: 'Pelajari kasus serupa di Pengadilan Pajak.' },
  { n: 5, short: 'Cara Bayar & Lapor', title: 'Panduan Bayar & Lapor (Coretax)', desc: 'Langkah membuat kode billing dan melapor SPT.' },
]

/**
 * Langkah yang hasilnya bergantung penuh pada profil Langkah 1. Langkah 4 (pencarian putusan) dan pencarian
 * KAP-KJS di Langkah 5 tidak butuh profil, jadi tetap terbuka.
 */
export const GATED_STEPS = [2, 3]

function Logo() {
  return (
    <svg width="34" height="34" viewBox="0 0 40 40" aria-hidden="true">
      <rect width="40" height="40" rx="10" fill="#7d0a4b" />
      <path d="M20 8l10 4v8c0 6-4.2 10.4-10 12-5.8-1.6-10-6-10-12v-8z" fill="none" stroke="#fff" strokeWidth="2" />
      <path d="M15 19h10M15 23h10M17 15v12" stroke="#fff" strokeWidth="2" strokeLinecap="round" fill="none" />
    </svg>
  )
}

function Stepper() {
  const { step, setStep, ready } = useApp()
  const current = STEPS[step - 1]
  return (
    <nav aria-label="Langkah penggunaan" className="no-print border-b border-line bg-white shadow-sm">
      <div className="mx-auto max-w-[1180px] px-4 py-2.5 sm:px-6">
        {/* Teks langkah aktif (layar kecil) */}
        <p className="mb-2 text-[13px] font-semibold text-muted lg:hidden">
          Langkah {step} dari {STEPS.length} · <span className="text-wine">{current.short}</span>
        </p>
        <ol className="m-0 flex list-none items-center gap-1 p-0">
          {STEPS.map((s, idx) => {
            const done = ready && s.n < step
            const active = s.n === step
            const locked = !ready && GATED_STEPS.includes(s.n)
            return (
              <li key={s.n} className={cn('flex items-center', idx < STEPS.length - 1 && 'flex-1 min-w-0')}>
                <button
                  type="button"
                  onClick={() => setStep(locked ? 1 : s.n)}
                  aria-current={active ? 'step' : undefined}
                  aria-disabled={locked || undefined}
                  title={locked ? `Terkunci: lengkapi Langkah 1 dulu (${s.title})` : `${s.n}. ${s.title}`}
                  className={cn('group flex min-h-11 cursor-pointer items-center gap-2 rounded-xl border-0 bg-transparent px-1.5 py-1 text-left transition-colors hover:bg-soft', locked && 'opacity-60')}
                >
                  <span
                    className={cn(
                      'flex h-8 w-8 shrink-0 items-center justify-center rounded-full border-2 text-[13px] font-extrabold transition-colors',
                      active && 'border-wine bg-wine text-white',
                      done && 'border-ok-text bg-ok-text text-white',
                      !active && !done && 'border-line bg-white text-muted group-hover:border-wine/50',
                    )}
                  >
                    {locked ? (
                      <svg viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><rect x="5" y="11" width="14" height="9" rx="2" /><path d="M8 11V8a4 4 0 018 0v3" /></svg>
                    ) : done ? '✓' : s.n}
                    {locked && <span className="sr-only">Terkunci</span>}
                  </span>
                  <span className={cn('hidden whitespace-nowrap text-[13px] font-semibold lg:block', active ? 'text-wine' : done ? 'text-ink' : 'text-muted')}>
                    {s.short}
                  </span>
                </button>
                {idx < STEPS.length - 1 && (
                  <span aria-hidden="true" className={cn('mx-1 h-0.5 min-w-3 flex-1 rounded', done ? 'bg-ok-text' : 'bg-line')} />
                )}
              </li>
            )
          })}
        </ol>
      </div>
    </nav>
  )
}

function ScenarioBanner() {
  const { scenario, exitScenario, goCq, freshData, profile, backendOnline } = useApp()
  if (!scenario) return null
  const sc = CQ_BY_ID[scenario.id]
  const variant = sc?.variants[scenario.variant]
  const d = freshData
  const results = variant && d ? evaluateChecks(variant, d, profile) : null
  const okCount = results?.filter((r) => r.ok).length ?? 0
  return (
    <div role="region" aria-label="Skenario uji aktif" className="no-print border-b border-wine-light/40 bg-[#2b0b1c] text-mist">
      <div className="mx-auto flex max-w-[1180px] flex-wrap items-center justify-between gap-x-4 gap-y-2 px-4 py-2 text-[13px] sm:px-6">
        <div className="min-w-0">
          <b className="text-white">Skenario uji {scenario.id}</b>
          <span className="text-lt"> · {scenario.label}</span>
          {' '}
          {!backendOnline ? (
            <span className="text-amber-200">Server tidak terhubung, hasil tidak bisa diperiksa.</span>
          ) : results ? (
            <span className={cn('font-semibold', okCount === results.length ? 'text-emerald-300' : 'text-amber-200')} aria-live="polite">
              {okCount} dari {results.length} centang cocok
            </span>
          ) : (
            <span className="text-lt" aria-live="polite">memeriksa…</span>
          )}
        </div>
        <div className="flex flex-wrap items-center gap-2">
          <Btn size="sm" variant="line" onClick={goCq}>Daftar uji</Btn>
          <Btn size="sm" variant="light" onClick={() => { exitScenario(); }}>Kembalikan profil saya</Btn>
        </div>
      </div>
      {variant && (
        <details className="mx-auto max-w-[1180px] px-4 pb-2 text-[13px] sm:px-6">
          <summary className="cursor-pointer font-semibold text-[#ffb8d6]">Hasil yang diharapkan dan centang otomatis</summary>
          <p className="mb-1.5 mt-1.5 text-lt">{variant.expect}</p>
          {results ? (
            <ul className="m-0 list-none space-y-0.5 p-0">
              {results.map((r) => (
                <li key={r.label} className={r.ok ? 'text-emerald-300' : 'text-red-300'}>
                  <span aria-hidden="true">{r.ok ? '✓' : '✗'}</span> <span className="sr-only">{r.ok ? 'Cocok:' : 'Tidak cocok:'}</span>{r.label}
                </li>
              ))}
            </ul>
          ) : <p className="m-0 text-lt">Menunggu hasil dari server…</p>}
        </details>
      )}
    </div>
  )
}

export function AppShell({ children }: { children: ReactNode }) {
  const { profile, showLanding, showCq, goHome, goCq, setStep, citeData, closeCite, backendOnline, reasoning, resetProfile, auditMode } = useApp()
  const [confirmReset, setConfirmReset] = useState(false)

  return (
    <div className="min-h-screen">
      <a href="#main" className="sr-only focus:not-sr-only focus:fixed focus:left-3 focus:top-3 focus:z-[1000] focus:rounded-lg focus:bg-white focus:px-4 focus:py-2 focus:font-bold focus:text-wine">
        Lewati ke konten utama
      </a>

      {/* HEADER + STEPPER (menempel di atas) */}
      <div className="sticky top-0 z-50">
        <header className="bg-ink text-mist">
          <div className="mx-auto flex max-w-[1180px] items-center justify-between gap-3 px-4 py-2.5 sm:px-6">
            <a
              href="#/"
              onClick={(e) => { e.preventDefault(); goHome() }}
              className="flex shrink-0 items-center gap-2.5 text-mist no-underline"
              aria-label="PajakKu — kembali ke Beranda"
            >
              <Logo />
              <span className="whitespace-nowrap leading-tight">
                <b className="block text-base text-white">PajakKu</b>
                <span className="hidden text-xs text-lt sm:block">Asisten Pajak &amp; Risiko</span>
              </span>
            </a>

            <div className="flex flex-wrap items-center justify-end gap-2">
              {!showLanding && !showCq && profile.started && (
                <span className="hidden rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-semibold text-mist md:inline-block">
                  {profile.tipe === 'OP' ? 'Orang Pribadi' : `Badan (${profile.bentuk})`}
                </span>
              )}
              <span
                role="status"
                title={backendOnline ? 'Terhubung ke mesin aturan pajak (hitungan penuh).' : 'Tidak terhubung ke server. Hitungan memakai data lokal yang lebih sederhana.'}
                className={cn(
                  'inline-flex items-center gap-1.5 whitespace-nowrap rounded-full border px-2.5 py-1 text-xs font-semibold',
                  backendOnline
                    ? 'border-emerald-400/40 bg-emerald-500/15 text-emerald-200'
                    : 'border-amber-400/40 bg-amber-500/15 text-amber-200',
                )}
              >
                <span aria-hidden="true" className={cn('h-2 w-2 shrink-0 rounded-full', backendOnline ? 'bg-emerald-400' : 'bg-amber-400')} />
                {backendOnline ? (reasoning.isFetching ? 'Menghitung…' : 'Terhubung') : 'Mode Sederhana'}
              </span>
              <AuditSwitch />
              {auditMode && !showCq && (
                <button
                  type="button"
                  onClick={goCq}
                  className="min-h-9 cursor-pointer rounded-lg border border-[#ffb8d6]/50 bg-transparent px-3 text-[13px] font-semibold text-[#ffd6e8] transition-colors hover:bg-white/10"
                >Uji 20 CQ</button>
              )}
              {showLanding ? (
                <Btn variant="light" size="sm" onClick={() => setStep(1)}>Mulai</Btn>
              ) : (
                <button
                  type="button"
                  onClick={goHome}
                  className="hidden min-h-9 cursor-pointer rounded-lg border border-white/25 bg-transparent px-3 text-[13px] font-semibold text-mist transition-colors hover:bg-white/10 sm:block"
                >Beranda</button>
              )}
            </div>
          </div>
        </header>
        {!showLanding && !showCq && <Stepper />}
        {!showLanding && <ScenarioBanner />}
      </div>

      <main id="main">
        {showLanding ? <Landing /> : showCq ? (
          <div className="mx-auto min-h-[calc(100vh-260px)] max-w-[1180px] px-4 pb-10 pt-6 sm:px-6"><CqPage /></div>
        ) : (
          <div className="mx-auto min-h-[calc(100vh-260px)] max-w-[1180px] px-4 pb-8 pt-6 sm:px-6">
            {children}
            <div className="no-print mt-6 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-dashed border-line px-4 py-3 text-[13px] text-muted">
              <span>
                Hasil di halaman ini berupa <b>estimasi</b> untuk edukasi, bukan ketetapan resmi DJP atau pemerintah daerah.
              </span>
              {confirmReset ? (
                <span className="flex items-center gap-2">
                  <span className="font-semibold text-ink">Hapus semua isian?</span>
                  <Btn size="sm" variant="wine" onClick={() => { resetProfile(); setConfirmReset(false); setStep(1) }}>Ya, hapus</Btn>
                  <Btn size="sm" variant="outline" onClick={() => setConfirmReset(false)}>Batal</Btn>
                </span>
              ) : (
                <button type="button" onClick={() => setConfirmReset(true)} className="cursor-pointer border-0 bg-transparent p-0 text-[13px] font-semibold text-wine underline">
                  Atur ulang semua isian
                </button>
              )}
            </div>
          </div>
        )}
      </main>

      {/* FOOTER */}
      <footer className="no-print bg-ink px-4 pb-8 pt-10 text-mist sm:px-6">
        <div className="mx-auto flex max-w-[1180px] flex-wrap justify-between gap-8 border-b border-white/15 pb-8">
          <div className="max-w-[560px]">
            <b className="text-base tracking-tight text-white">PajakKu · Sistem Berbasis Pengetahuan</b>
            <p className="my-2 text-sm leading-relaxed text-lt">
              Sistem informasi prosedur dan mitigasi risiko perpajakan Indonesia yang memakai penalaran berbasis ontologi dan <i>case-based reasoning</i> dari putusan Pengadilan Pajak.
            </p>
            <p className="mt-1.5 text-[13px] font-semibold text-mist">
              Program Studi Sains Data · FATISDA · Universitas Sebelas Maret (UNS)
            </p>
          </div>
          <div>
            <b className="text-white">Selaras dengan SDGs</b>
            <div className="mt-2.5 flex max-w-[460px] flex-wrap gap-2">
              {['SDG 16: Keadilan & Kelembagaan Tangguh', 'SDG 8: Pertumbuhan Ekonomi', 'SDG 17: Kemitraan', 'SDG 9: Inovasi & Infrastruktur'].map((x) => (
                <span key={x} className="rounded-md border border-white/15 bg-white/5 px-2.5 py-1 text-xs text-mist">{x}</span>
              ))}
            </div>
          </div>
        </div>
        <p className="mx-auto mt-5 max-w-[1180px] text-[13px] text-lt">
          Penguji atau pakar?{' '}
          <button type="button" onClick={goCq} className="cursor-pointer border-0 bg-transparent p-0 font-semibold text-[#ffb8d6] underline underline-offset-2">Buka panel uji 20 Competency Questions</button>
        </p>
        <p className="mx-auto mt-3 max-w-[1180px] text-xs leading-relaxed text-[#a39da0]">
          Dikembangkan untuk mata kuliah Knowledge-Based Reasoning (KBR). Aplikasi ini bukan nasihat pajak resmi. Untuk keputusan penting, konfirmasikan ke KPP, Bapenda, atau konsultan pajak berizin.
        </p>
      </footer>

      {citeData && (
        <Modal title={citeData.title} meta={auditMode ? `Rujukan: ${citeData.loc}` : undefined} onClose={closeCite}>
          <CiteBody cite={citeData} />
        </Modal>
      )}
      <DefinitionDialog />
    </div>
  )
}

const Icon = ({ d, className }: { d: string; className?: string }) => (
  <svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true" className={className}>
    <path d={d} />
  </svg>
)

const FEATURES = [
  { icon: 'M4 19V5M4 19h16M8 15l3-4 3 2 4-6', t: 'Estimasi pajak pusat & daerah', d: 'PPh, PPN, dan pajak daerah seperti PBB-P2 dihitung terpisah sesuai domisili dan profil Anda.' },
  { icon: 'M12 3l8 3v6c0 5-3.4 8-8 9-4.6-1-8-4-8-9V6l8-3zM12 8v5M12 16h.01', t: 'Deteksi risiko sanksi', d: 'Jawab beberapa pertanyaan kepatuhan, lalu lihat tingkat risiko, perkiraan denda, dan langkah perbaikannya.' },
  { icon: 'M6 3h12v18l-6-3-6 3V3zM9 8h6M9 12h6', t: 'Skema pajak paling hemat', d: 'PPh Final 0,5%, pembukuan, dan norma (NPPN) dibandingkan sekaligus, lengkap dengan alasannya.' },
  { icon: 'M7 3v3M17 3v3M4 9h16M5 5h14a1 1 0 011 1v13a1 1 0 01-1 1H5a1 1 0 01-1-1V6a1 1 0 011-1z', t: 'Kewajiban & jadwal lapor', d: 'Daftar kewajiban, formulir SPT, dan tenggat resmi supaya tidak terkena denda keterlambatan.' },
  { icon: 'M12 3v18M5 7h14M7 7l-3 7a3 3 0 006 0L7 7zM17 7l-3 7a3 3 0 006 0l-3-7z', t: 'Contoh putusan sengketa', d: 'Cari kasus serupa di Pengadilan Pajak: apa alasan hakim dan bukti apa yang menentukan.' },
  { icon: 'M5 12h14M13 6l6 6-6 6', t: 'Panduan bayar & lapor Coretax', d: 'Kode billing (KAP-KJS) yang tepat dan langkah membayar, diringkas dari buku manual DJP.' },
]

const FAQ = [
  ['Apakah hasilnya resmi?', 'Tidak. PajakKu memberi estimasi untuk edukasi dan persiapan. Ketetapan resmi tetap dari DJP atau pemerintah daerah. Untuk keputusan besar, konfirmasikan ke KPP atau konsultan pajak berizin.'],
  ['Bagaimana data saya diperlakukan?', 'Tidak perlu membuat akun. Isian Anda disimpan di browser perangkat ini. Saat terhubung ke server, isian profil dikirim untuk dihitung oleh mesin aturan pajak, lalu tidak dipakai untuk keperluan lain di aplikasi ini.'],
  ['Dari mana aturan dan angkanya?', 'Dari undang-undang, peraturan pemerintah, PMK, peraturan DJP, dan Perda pajak daerah yang tersimpan di basis pengetahuan. Hasil di tiap langkah menyertakan pasal rujukannya.'],
  ['Siapa yang membuat?', 'Proyek mata kuliah Knowledge-Based Reasoning, Program Studi Sains Data, FATISDA, Universitas Sebelas Maret.'],
]

function Landing() {
  const { setStep, ready } = useApp()
  const go = () => setStep(1)
  return (
    <>
      {/* HERO */}
      <section className="relative overflow-hidden bg-gradient-to-br from-ink via-bur to-wine text-mist">
        <div aria-hidden="true" className="pointer-events-none absolute inset-0 opacity-[.07]" style={{ backgroundImage: 'linear-gradient(#fff 1px, transparent 1px), linear-gradient(90deg, #fff 1px, transparent 1px)', backgroundSize: '44px 44px' }} />
        <div aria-hidden="true" className="pointer-events-none absolute -right-32 -top-32 h-[420px] w-[420px] rounded-full bg-wine-light/40 blur-3xl" />
        <div className="relative mx-auto grid max-w-[1180px] items-center gap-10 px-4 pb-24 pt-12 sm:px-6 sm:pt-16 lg:grid-cols-[1.1fr_.9fr] lg:pb-28">
          <div>
            <span className="mb-4 inline-flex items-center gap-2 rounded-full border border-white/20 bg-white/10 px-3 py-1 text-xs font-semibold text-mist">
              <span aria-hidden="true" className="h-1.5 w-1.5 rounded-full bg-emerald-400" /> Untuk orang pribadi, usaha kecil, dan perusahaan di Indonesia
            </span>
            <h1 className="mb-4 text-[clamp(28px,4vw,46px)] font-extrabold leading-[1.12] tracking-tight text-white">
              Pahami pajak Anda <span className="text-[#ffb8d6]">sebelum</span> jadi masalah.
            </h1>
            <p className="mb-7 max-w-[540px] text-[15px] leading-relaxed text-lt">
              Hitung estimasi pajak pusat dan daerah, bandingkan skema yang paling hemat secara legal, dan cek risiko sanksi, semuanya dengan rujukan pasal. Cocok untuk Anda yang belum punya konsultan pajak.
            </p>
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
              <Btn variant="light" onClick={go} className="px-7 py-3 text-sm shadow-lg">Mulai Cek Pajak Saya &rarr;</Btn>
              <a href="#fitur" className="inline-flex min-h-11 items-center px-2 text-sm font-semibold text-mist underline decoration-white/40 underline-offset-4 hover:text-white">Lihat apa saja yang bisa dilakukan</a>
            </div>
            <ul className="mt-6 flex flex-wrap gap-x-5 gap-y-1.5 p-0 text-[13px] text-lt">
              {['Tanpa akun atau login', 'Sekitar 3 menit', 'Hasil langsung terlihat'].map((x) => (
                <li key={x} className="flex list-none items-center gap-1.5"><span className="text-emerald-400">✓</span>{x}</li>
              ))}
            </ul>
          </div>

          {/* Contoh tampilan hasil */}
          <div className="relative mx-auto w-full max-w-[440px]" aria-hidden="true">
            <div className="absolute -inset-3 rounded-3xl bg-white/5 blur-md" />
            <div className="relative rotate-1 rounded-2xl border border-white/15 bg-white p-4 text-ink shadow-2xl">
              <div className="mb-3 flex items-center justify-between">
                <span className="text-xs font-bold uppercase tracking-wider text-muted">Contoh tampilan hasil</span>
                <span className="rounded-full bg-amber-100 px-2.5 py-0.5 text-xs font-bold text-amber-800">Risiko Sedang</span>
              </div>
              <div className="rounded-xl bg-gradient-to-br from-ink to-bur p-3.5 text-mist">
                <div className="text-xs text-lt">Pajak penghasilan setahun (estimasi)</div>
                <div className="text-2xl font-extrabold text-white">Rp 12.555.000</div>
                <div className="mt-2 h-1.5 overflow-hidden rounded bg-white/15"><div className="h-full w-2/3 bg-[#ffb8d6]" /></div>
              </div>
              <div className="mt-3 space-y-2 text-[13px]">
                {[['PPh 21 dipotong kantor', 'Rp 960.000'], ['PBB-P2 daerah', 'Rp 3.450.000'], ['Skema terhemat', 'Norma (NPPN)']].map(([k, v]) => (
                  <div key={k} className="flex items-center justify-between rounded-lg border border-line px-3 py-2">
                    <span className="text-muted">{k}</span><b>{v}</b>
                  </div>
                ))}
              </div>
              <div className="mt-3 rounded-lg border border-gold-border bg-gold-bg px-3 py-2 text-xs">
                <b>Saran:</b> setor kekurangan sebelum 31 Maret agar terhindar dari denda.
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* ANGKA */}
      <section className="relative z-10 mx-auto -mt-12 max-w-[1000px] px-4 sm:px-6">
        <div className="grid grid-cols-2 gap-px overflow-hidden rounded-2xl border border-line bg-line shadow-lg md:grid-cols-4">
          {[['12.921', 'aturan pajak tercatat'], ['390', 'pemerintah daerah'], ['1.453', 'bidang usaha (KBLI)'], ['284', 'putusan Pengadilan Pajak']].map(([n, l]) => (
            <div key={l} className="bg-white px-4 py-5 text-center">
              <div className="text-2xl font-extrabold tracking-tight text-wine">{n}</div>
              <div className="text-[13px] text-muted">{l}</div>
            </div>
          ))}
        </div>
      </section>

      {/* FITUR */}
      <section id="fitur" className="mx-auto max-w-[1180px] px-4 pb-6 pt-16 sm:px-6">
        <div className="mx-auto mb-9 max-w-[620px] text-center">
          <p className="mb-2 text-xs font-bold uppercase tracking-[.12em] text-wine">Yang bisa Anda lakukan</p>
          <h2 className="mb-2 text-[clamp(22px,2.6vw,30px)] font-extrabold tracking-tight">Dari isi data sampai tahu langkah selanjutnya</h2>
          <p className="text-sm leading-relaxed text-muted">Enam hal yang biasanya membingungkan, dikumpulkan di satu tempat.</p>
        </div>
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {FEATURES.map((f) => (
            <div key={f.t} className="group rounded-2xl border border-line bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:border-wine/40 hover:shadow-md">
              <span className="mb-3 flex h-11 w-11 items-center justify-center rounded-xl bg-[#f6e9ef] text-wine"><Icon d={f.icon} /></span>
              <b className="mb-1 block text-[15px]">{f.t}</b>
              <p className="m-0 text-[13px] leading-relaxed text-muted">{f.d}</p>
            </div>
          ))}
        </div>
      </section>

      {/* ALUR 5 LANGKAH */}
      <section className="mx-auto max-w-[1180px] px-4 py-14 sm:px-6">
        <div className="rounded-3xl bg-gradient-to-br from-ink to-bur px-5 py-10 text-mist sm:px-10">
          <div className="mb-8 max-w-[560px]">
            <p className="mb-2 text-xs font-bold uppercase tracking-[.12em] text-[#ffb8d6]">Alur penggunaan</p>
            <h2 className="mb-2 text-[clamp(22px,2.6vw,30px)] font-extrabold tracking-tight text-white">Lima langkah, satu per satu</h2>
            <p className="m-0 text-sm leading-relaxed text-lt">Mulai dari Langkah 1 untuk memilih situasi dan mengisi data singkat. Setelah profil terisi, Anda bebas melompat ke langkah mana pun lewat penanda di bagian atas halaman.</p>
          </div>
          <ol className="m-0 grid list-none grid-cols-1 gap-3 p-0 sm:grid-cols-2 lg:grid-cols-5">
            {STEPS.map((st) => (
              <li key={st.n}>
                <button type="button" onClick={() => setStep(ready ? st.n : 1)} className="h-full w-full cursor-pointer rounded-2xl border border-white/15 bg-white/5 p-4 text-left text-mist transition-colors hover:border-white/40 hover:bg-white/10">
                  <span className="mb-3 flex h-8 w-8 items-center justify-center rounded-full bg-[#ffb8d6] text-sm font-extrabold text-bur">{st.n}</span>
                  <b className="mb-1 block text-sm text-white">{st.short}</b>
                  <span className="block text-[13px] leading-snug text-lt">{st.desc}</span>
                </button>
              </li>
            ))}
          </ol>
        </div>
      </section>

      {/* UNTUK SIAPA */}
      <section className="mx-auto max-w-[1180px] px-4 pb-14 sm:px-6">
        <div className="grid items-start gap-8 lg:grid-cols-[.8fr_1.2fr]">
          <div>
            <p className="mb-2 text-xs font-bold uppercase tracking-[.12em] text-wine">Untuk siapa</p>
            <h2 className="mb-2 text-[clamp(22px,2.6vw,30px)] font-extrabold tracking-tight">Wajib pajak yang belum punya konsultan</h2>
            <p className="m-0 text-sm leading-relaxed text-muted">Tanpa pendampingan ahli, risiko sering baru terlihat saat ada pemeriksaan. PajakKu membantu Anda melihatnya lebih awal.</p>
          </div>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            {[
              ['Karyawan & freelancer', 'Cek potongan PPh 21, penghasilan tambahan, dan kewajiban lapor SPT Tahunan.'],
              ['Profesional mandiri', 'Dokter, konsultan, pengacara, dan lainnya: hitung dengan norma atau pembukuan.'],
              ['Pemilik usaha kecil', 'Pastikan syarat PPh Final 0,5% dan batas omzet Rp4,8 miliar terpenuhi.'],
              ['Perusahaan dan investor', 'CV, PT, PT Tbk, atau BUT: bandingkan PPh Final dan tarif umum, Pasal 31E, hingga Tax Holiday dan Tax Allowance.'],
            ].map(([t, d]) => (
              <div key={t} className="rounded-2xl border border-line bg-white p-4 shadow-sm">
                <b className="mb-1 block text-sm text-wine">{t}</b>
                <p className="m-0 text-[13px] leading-relaxed text-muted">{d}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* FAQ */}
      <section className="mx-auto max-w-[820px] px-4 pb-14 sm:px-6">
        <h2 className="mb-5 text-center text-[clamp(22px,2.6vw,28px)] font-extrabold tracking-tight">Pertanyaan yang sering muncul</h2>
        <div className="space-y-2.5">
          {FAQ.map(([q, a]) => (
            <details key={q} className="group rounded-xl border border-line bg-white px-4 py-3 shadow-sm open:border-wine/40">
              <summary className="flex cursor-pointer list-none items-center justify-between gap-3 text-sm font-bold">
                {q}<span className="text-wine transition group-open:rotate-45">+</span>
              </summary>
              <p className="m-0 mt-2 text-[13px] leading-relaxed text-muted">{a}</p>
            </details>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section className="mx-auto max-w-[1180px] px-4 pb-14 sm:px-6">
        <div className="rounded-3xl bg-gradient-to-r from-wine to-bur px-6 py-10 text-center text-mist">
          <h2 className="mb-2 text-[clamp(22px,2.6vw,30px)] font-extrabold tracking-tight text-white">Siap melihat posisi pajak Anda?</h2>
          <p className="mx-auto mb-5 max-w-[480px] text-sm text-lt">Isi profil singkat dan lihat hasilnya langsung. Tidak perlu daftar.</p>
          <Btn variant="light" onClick={go} className="px-7 py-3 text-sm shadow-lg">Mulai Cek Pajak Saya &rarr;</Btn>
          <p className="mx-auto mt-5 max-w-[620px] text-xs leading-relaxed text-lt">Hasil berupa estimasi untuk edukasi, bukan ketetapan resmi DJP/Pemda dan bukan nasihat pajak.</p>
        </div>
      </section>
    </>
  )
}

export function StepFooter({ prev, next, nextDisabled }: {
  prev?: { step: number; text: string }
  next: { step: number; text: string }
  /** Isian wajib yang belum terisi. Bila ada, tombol lanjut nonaktif dan alasannya ditampilkan. */
  nextDisabled?: MissingItem[]
}) {
  const { setStep } = useApp()
  const blocked = !!nextDisabled && nextDisabled.length > 0
  return (
    <div className="no-print mt-8 rounded-2xl border border-line bg-card px-4 py-4 shadow-sm">
      <div className="flex flex-col-reverse items-stretch gap-3 sm:flex-row sm:items-center sm:justify-between">
        {prev ? <Btn variant="outline" onClick={() => setStep(prev.step)}>&larr; {prev.text}</Btn> : <span className="hidden sm:block sm:min-w-[1px]" />}
        <Btn variant="wine" disabled={blocked} aria-describedby={blocked ? 'next-reason' : undefined} onClick={() => setStep(next.step)}>{next.text} &rarr;</Btn>
      </div>
      {blocked && (
        <div id="next-reason" className="mt-3 border-t border-line pt-3 text-[13px]">
          <p className="m-0 mb-1.5 font-semibold">Lengkapi dulu agar bisa lanjut:</p>
          <MissingList items={nextDisabled} className="m-0 flex list-none flex-wrap gap-x-5 gap-y-1 p-0 text-[13px]" />
        </div>
      )}
    </div>
  )
}

/** Ditampilkan di Langkah 2–3 bila profil belum cukup untuk menghasilkan angka (tidak ada angka "contoh" untuk pengguna). */
export function NeedProfile() {
  const { profile, missing } = useApp()
  const todo: MissingItem[] = profile.started ? missing : [{ label: 'Pilih situasi Anda', anchor: '' }, ...missing]
  return (
    <section className="pt-2">
      <StepTitle
        title="Isi profil Anda dulu"
        lead="Halaman ini menampilkan hasil yang dihitung dari data Anda. Supaya angkanya benar-benar milik Anda, lengkapi dulu bagian berikut di Langkah 1."
      />
      <Card className="max-w-[560px]">
        <h2 className="mb-2 text-base font-bold">Yang masih perlu diisi</h2>
        <div className="mb-4"><MissingList items={todo} /></div>
        <p className="m-0 text-[13px] text-muted">Langkah 4 (contoh putusan) dan pencarian kode KAP-KJS di Langkah 5 bisa dipakai tanpa mengisi profil.</p>
      </Card>
    </section>
  )
}

export { Pill }

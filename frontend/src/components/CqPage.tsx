import { useRef, useState } from 'react'
import { api } from '../api/client'
import { queryClient, useProvenance } from '../api/hooks'
import { CQ_DOMAIN, CQ_SCENARIOS, evaluateChecks, scenarioProfile, type CheckResult, type CqDomain, type CqScenario } from '../lib/cqScenarios'
import { deriveRequest } from '../lib/derive'
import { useApp } from '../state'
import { Btn, Callout, Card, Code, Input, Pill, StepTitle, cn, useDebounced } from './ui'

type VState =
  | { state: 'running' }
  | { state: 'done'; checks: CheckResult[]; ms: number }
  | { state: 'error'; error: string }

const keyOf = (id: string, i: number) => `${id}#${i}`
const TOTAL_VARIANTS = CQ_SCENARIOS.reduce((n, s) => n + s.variants.length, 0)

/** Memeriksa satu varian: profil → request → /api/reason (cache bersama aplikasi) → centang. */
async function checkVariant(sc: CqScenario, vi: number): Promise<VState> {
  const v = sc.variants[vi]
  const prof = scenarioProfile(v.patch)
  const req = deriveRequest(prof)
  const t0 = performance.now()
  try {
    const d = await queryClient.fetchQuery({ queryKey: ['reason', req], queryFn: () => api.reason(req), staleTime: Infinity })
    return { state: 'done', checks: evaluateChecks(v, d, prof), ms: Math.round(performance.now() - t0) }
  } catch (e) {
    return { state: 'error', error: e instanceof Error ? e.message : 'gagal' }
  }
}

function VariantRow({
  sc, vi, res, onCheck, onOpen, canCheck,
}: {
  sc: CqScenario
  vi: number
  res?: VState
  onCheck: () => void
  onOpen: () => void
  canCheck: boolean
}) {
  const v = sc.variants[vi]
  const done = res?.state === 'done' ? res : null
  const okCount = done?.checks.filter((c) => c.ok).length ?? 0
  const allOk = !!done && okCount === done.checks.length
  return (
    <li className="rounded-xl border border-line bg-white p-3.5">
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0 flex-1">
          <p className="m-0 text-sm font-bold">{v.label}</p>
          <p className="m-0 mt-0.5 text-[13px] text-muted">Diharapkan: {v.expect}</p>
        </div>
        <div className="flex flex-wrap items-center gap-2">
          {res?.state === 'running' && <Pill tone="info">Memeriksa…</Pill>}
          {done && <Pill tone={allOk ? 'ok' : 'warn'}>{okCount} dari {done.checks.length} cocok</Pill>}
          {res?.state === 'error' && <Pill tone="bad">Gagal diperiksa</Pill>}
          <Btn size="sm" variant="outline" onClick={onCheck} disabled={!canCheck || res?.state === 'running'}>Periksa</Btn>
          <Btn size="sm" variant="wine" onClick={onOpen}>Buka di aplikasi</Btn>
        </div>
      </div>
      {done && (
        <ul className="m-0 mt-2.5 list-none space-y-1 border-t border-line p-0 pt-2.5 text-[13px]">
          {done.checks.map((c) => (
            <li key={c.label} className={c.ok ? 'text-ok-text' : 'font-semibold text-err'}>
              <span aria-hidden="true">{c.ok ? '✓' : '✗'}</span>
              <span className="sr-only">{c.ok ? 'Cocok:' : 'Tidak cocok:'}</span> {c.label}
            </li>
          ))}
          {!allOk && v.knownGap && (
            <li className="rounded-lg border border-gold-border bg-gold-bg p-2 text-xs text-ink"><b>Celah yang diketahui di luar frontend:</b> {v.knownGap}</li>
          )}
          <li className="text-xs text-muted">Waktu respons {done.ms} ms{done.ms < 50 ? ' (dari cache)' : ''}</li>
        </ul>
      )}
      {res?.state === 'error' && <p className="m-0 mt-2 text-[13px] text-err">{res.error}</p>}
    </li>
  )
}

function ProvenanceSearch() {
  const { backendOnline } = useApp()
  const [q, setQ] = useState('PPh')
  const deb = useDebounced(q, 400)
  const prov = useProvenance(deb, backendOnline)
  const rows = prov.data?.results ?? []
  return (
    <div className="mt-3 rounded-xl border border-wine/30 bg-[#faf8f9] p-3.5">
      <h3 className="mb-1 text-sm font-bold text-wine">Telusuri sumber aturan (SPARQL)</h3>
      <p className="mb-2 text-[13px] text-muted">Mengambil langsung dari graf aturan di server: rule_id, lokasi pasal, dan kutipan asli.</p>
      <Input value={q} onChange={(e) => setQ(e.target.value)} placeholder="Kata kunci aturan (minimal 3 huruf), mis. PPh, tarif, UMKM…" aria-label="Kata kunci penelusuran sumber aturan" />
      <div aria-live="polite" className="mt-2 text-[13px] text-muted">
        {!backendOnline ? 'Server tidak terhubung.' : prov.isFetching ? 'Mencari…' : deb.trim().length < 3 ? 'Ketik minimal 3 huruf.' : `${rows.length} hasil`}
      </div>
      {rows.length > 0 && (
        <ul className="m-0 mt-2 max-h-80 list-none space-y-2 overflow-y-auto overscroll-contain p-0">
          {rows.map((r, i) => (
            <li key={`${r.rule_id ?? r.aturan ?? i}`} className="rounded-lg border border-line bg-white p-2.5 text-[13px]">
              <div className="mb-1 flex flex-wrap items-center gap-1.5">
                {r.rule_id && <Code>{r.rule_id}</Code>}
                {r.source_locator && <Code>{r.source_locator}</Code>}
                {r.validation_status && <Pill tone="neutral">{r.validation_status}</Pill>}
              </div>
              {r.source_quote && <p className="m-0 line-clamp-4 text-muted">&ldquo;{r.source_quote}&rdquo;</p>}
            </li>
          ))}
        </ul>
      )}
    </div>
  )
}

function ManualCard({ sc }: { sc: CqScenario }) {
  const [copied, setCopied] = useState(false)
  if (!sc.manual) return null
  return (
    <div className="mt-2 rounded-xl border border-line bg-white p-3.5 text-[13px]">
      <p className="m-0 mb-2 text-muted">{sc.manual.note}</p>
      <div className="flex flex-wrap items-center gap-2">
        <code translate="no" className="rounded bg-ink px-3 py-2 font-mono text-xs text-[#ffe0ed]">{sc.manual.command}</code>
        <Btn
          size="sm"
          variant="outline"
          onClick={async () => {
            try { await navigator.clipboard.writeText(sc.manual!.command); setCopied(true); setTimeout(() => setCopied(false), 1800) } catch { /* abaikan */ }
          }}
        >{copied ? 'Tersalin' : 'Salin perintah'}</Btn>
      </div>
    </div>
  )
}

export function CqPage() {
  const { backendOnline, runScenario, setStep } = useApp()
  const [results, setResults] = useState<Record<string, VState>>({})
  const [progress, setProgress] = useState<{ done: number; total: number } | null>(null)
  const [domain, setDomain] = useState<CqDomain | 'all'>('all')
  const cancel = useRef(false)

  const setRes = (k: string, v: VState) => setResults((prev) => ({ ...prev, [k]: v }))

  async function runOne(sc: CqScenario, vi: number) {
    const k = keyOf(sc.id, vi)
    setRes(k, { state: 'running' })
    setRes(k, await checkVariant(sc, vi))
  }

  async function runAll() {
    cancel.current = false
    let done = 0
    setProgress({ done, total: TOTAL_VARIANTS })
    for (const sc of CQ_SCENARIOS) {
      for (let vi = 0; vi < sc.variants.length; vi++) {
        if (cancel.current) { setProgress(null); return }
        await runOne(sc, vi)
        done += 1
        setProgress({ done, total: TOTAL_VARIANTS })
      }
    }
    setProgress(null)
  }

  const finished = Object.values(results).filter((r): r is Extract<VState, { state: 'done' }> => r.state === 'done')
  const totalChecks = finished.reduce((n, r) => n + r.checks.length, 0)
  const okChecks = finished.reduce((n, r) => n + r.checks.filter((c) => c.ok).length, 0)
  const variantsOk = finished.filter((r) => r.checks.every((c) => c.ok)).length

  const shown = CQ_SCENARIOS.filter((s) => domain === 'all' || s.domain === domain)
  const domains = (Object.keys(CQ_DOMAIN) as CqDomain[]).filter((d) => shown.some((s) => s.domain === d))

  return (
    <section>
      <StepTitle
        title="Uji 20 Competency Questions"
        lead="Tiap skenario mengisi profil, lalu memeriksa hasil mesin aturan terhadap keputusan pakar. Anda bisa memeriksa tanpa mengubah isian Anda, atau membuka skenarionya di aplikasi (isian Anda dicadangkan dan bisa dikembalikan)."
      />

      <Card className="mb-5">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div aria-live="polite">
            <h2 className="text-base font-bold">Ringkasan pemeriksaan</h2>
            {progress ? (
              <p className="m-0 text-sm text-muted">Memeriksa {progress.done} dari {progress.total} varian…</p>
            ) : finished.length === 0 ? (
              <p className="m-0 text-sm text-muted">Belum ada yang diperiksa. {TOTAL_VARIANTS} varian dari 19 CQ siap dijalankan (CQ-19 diuji lewat test backend).</p>
            ) : (
              <p className="m-0 text-sm">
                <b className={variantsOk === finished.length ? 'text-ok-text' : 'text-gold'}>{variantsOk} dari {finished.length} varian lulus penuh</b>
                <span className="text-muted"> · {okChecks} dari {totalChecks} centang cocok</span>
              </p>
            )}
          </div>
          <div className="flex flex-wrap items-center gap-2">
            {progress ? (
              <Btn variant="outline" onClick={() => { cancel.current = true }}>Berhenti</Btn>
            ) : (
              <Btn onClick={runAll} disabled={!backendOnline}>Periksa semua ({TOTAL_VARIANTS} varian)</Btn>
            )}
            <Btn variant="outline" onClick={() => setStep(1)}>Kembali ke aplikasi</Btn>
          </div>
        </div>
        {!backendOnline && <Callout tone="warn" className="mt-3">Server aturan tidak terhubung. Pemeriksaan otomatis butuh backend; skenario tetap bisa dibuka di aplikasi.</Callout>}
        {progress && <div className="mt-3 h-2 overflow-hidden rounded-full bg-soft"><i className="block h-full bg-wine transition-[width]" style={{ width: `${(progress.done / progress.total) * 100}%` }} /></div>}
        <p className="mb-0 mt-3 text-xs text-muted">Skenario baru yang belum pernah dihitung bisa butuh sekitar 10 detik per varian. Hasil disimpan sehingga pemeriksaan ulang berlangsung instan.</p>
      </Card>

      <div className="mb-5 flex flex-wrap gap-2" role="group" aria-label="Saring menurut domain">
        {(['all', ...Object.keys(CQ_DOMAIN)] as (CqDomain | 'all')[]).map((d) => (
          <button
            key={d}
            type="button"
            aria-pressed={domain === d}
            onClick={() => setDomain(d)}
            className={cn(
              'min-h-9 cursor-pointer rounded-full border px-3.5 text-[13px] font-semibold transition-colors',
              domain === d ? 'border-wine bg-wine text-white' : 'border-line bg-white hover:border-wine/50',
            )}
          >{d === 'all' ? 'Semua domain' : `${d}. ${CQ_DOMAIN[d].title}`}</button>
        ))}
      </div>

      <div className="space-y-8">
        {domains.map((d) => (
          <div key={d}>
            <h2 className="mb-0.5 text-lg font-extrabold">{d}. {CQ_DOMAIN[d].title}</h2>
            <p className="mb-3 text-[13px] text-muted">{CQ_DOMAIN[d].desc}</p>
            <div className="space-y-4">
              {shown.filter((s) => s.domain === d).map((sc) => (
                <Card key={sc.id}>
                  <div className="mb-1 flex flex-wrap items-center gap-2">
                    <span translate="no" className="rounded border border-wine/30 bg-[#faf4f7] px-1.5 py-0.5 font-mono text-xs font-bold text-wine">{sc.id}</span>
                    <h3 className="text-base font-bold">{sc.title}</h3>
                  </div>
                  <p className="m-0 mb-2 text-sm text-muted">{sc.question}</p>
                  <details className="mb-3 rounded-lg border border-line bg-[#faf8f9] p-2.5 text-[13px]">
                    <summary className="cursor-pointer font-semibold text-wine">Keputusan pakar dan dasar hukum</summary>
                    <dl className="m-0 mt-2 space-y-1.5">
                      <div><dt className="inline font-semibold">Keputusan: </dt><dd className="inline">{sc.expert}</dd></div>
                      <div><dt className="inline font-semibold">Dasar hukum: </dt><dd className="inline">{sc.basis}</dd></div>
                      <div><dt className="inline font-semibold">Bukti uji backend: </dt><dd className="inline" translate="no">{sc.evidence}</dd></div>
                    </dl>
                  </details>
                  {sc.variants.length > 0 ? (
                    <ul className="m-0 list-none space-y-2.5 p-0">
                      {sc.variants.map((v, vi) => (
                        <VariantRow
                          key={v.label}
                          sc={sc}
                          vi={vi}
                          res={results[keyOf(sc.id, vi)]}
                          canCheck={backendOnline}
                          onCheck={() => runOne(sc, vi)}
                          onOpen={() => runScenario({ id: sc.id, variant: vi, label: v.label, audit: sc.audit }, v.patch)}
                        />
                      ))}
                    </ul>
                  ) : <ManualCard sc={sc} />}
                  {sc.id === 'CQ-20' && <ProvenanceSearch />}
                </Card>
              ))}
            </div>
          </div>
        ))}
      </div>
    </section>
  )
}

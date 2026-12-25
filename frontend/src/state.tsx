import { createContext, useCallback, useContext, useEffect, useMemo, useRef, useState, type ReactNode } from 'react'
import type { PemdaDetail, ReasonRequest } from './api/types'
import { useHealth, usePemdaDetail, useReasoning } from './api/hooks'
import { useDebounced } from './lib/useDebounced'
import { scenarioProfile } from './lib/cqScenarios'
import { PROVENANCE_DOCS, ZONE_NORMA, type PemdaInfo } from './lib/data'
import { ALL_KBLI, type KbliOption } from './lib/kbliData'
import { buildReasonRequest, resolveEffectiveKbli } from './lib/mapping'
import { ALL_PEMDA } from './lib/pemdaData'
import {
  assessRisks, computeSchemes, defaultProfile, missingForResult, normalizeJobId,
  type Assessment, type MissingItem, type Profile, type Schemes,
} from './lib/tax'
import { SITUATIONS } from './lib/topics'

export interface CiteData { title: string; loc: string; text: string }

const LS = {
  get<T>(k: string, d: T): T {
    try { const v = localStorage.getItem(k); return v === null ? d : (JSON.parse(v) as T) } catch { return d }
  },
  set(k: string, v: unknown) { try { localStorage.setItem(k, JSON.stringify(v)) } catch { /* abaikan */ } },
}
export const storage = LS

const PEMDA_BY_ID: Record<string, PemdaInfo> = Object.fromEntries(ALL_PEMDA.map((p) => [p.id, p]))
const KBLI_BY_CODE: Record<string, KbliOption> = Object.fromEntries(ALL_KBLI.map((k) => [k.kode, k]))

function toPemdaInfo(d: PemdaDetail, fallback?: PemdaInfo): PemdaInfo {
  const pbb = d.tarif_daerah?.PBB_P2
  const njoptkp = d.tarif_daerah?.NJOPTKP
  const zona = String(d.nppn_wilayah_kelompok)
  const norma = ZONE_NORMA[zona] ?? ZONE_NORMA.Daerah_Lain
  return {
    id: d.pemda_id,
    nama: d.nama_resmi,
    tingkat: d.tingkat,
    zona,
    pbbTarif: pbb?.tarif_persen ?? fallback?.pbbTarif ?? 0.15,
    njoptkp: njoptkp?.nominal_idr ?? fallback?.njoptkp ?? 10_000_000,
    normaBebas: norma.bebas,
    normaUsaha: norma.usaha,
    perda: pbb?.document_id ?? njoptkp?.document_id ?? fallback?.perda ?? 'UU-1-2022-HKPD',
  }
}

/** Skenario Uji CQ yang sedang aktif. `backup` = profil milik pengguna sebelum skenario dijalankan. */
export interface ActiveScenario { id: string; variant: number; label: string; backup: Profile }

export interface ScenarioMeta { id: string; variant: number; label: string; audit?: boolean }

interface Ctx {
  profile: Profile
  patch: (p: Partial<Profile>) => void
  resetProfile: () => void
  step: number
  setStep: (n: number) => void
  showLanding: boolean
  showCq: boolean
  goHome: () => void
  goCq: () => void
  cite: (arg: string | CiteData) => void
  citeData: CiteData | null
  closeCite: () => void

  pemda: PemdaInfo
  /** Detail Perda mentah dari backend (tarif per jenis pajak + kutipan pasal), bila tersedia. */
  pemdaDetail: PemdaDetail | undefined
  pemdaChosen: boolean
  activeKbli: KbliOption | null
  normaFromKbli: number | null
  schemes: Schemes
  assessment: Assessment

  /** Situasi sudah dipilih dan data minimal terisi, sehingga hasil boleh ditampilkan. */
  ready: boolean
  /** Daftar isian wajib yang belum terisi. */
  missing: MissingItem[]
  startSituation: (id: string) => void
  changeSituation: () => void

  auditMode: boolean
  setAuditMode: (v: boolean) => void

  /** Dialog penjelasan istilah (glosarium). */
  defineId: string | null
  define: (id: string) => void
  closeDefine: () => void

  scenario: ActiveScenario | null
  runScenario: (meta: ScenarioMeta, patch: Partial<Profile>) => void
  exitScenario: () => void

  backendOnline: boolean
  reasoning: ReturnType<typeof useReasoning>
  /** Hasil penalaran yang SESUAI isian saat ini (kosong selama hasil lama masih jadi placeholder). Pakai untuk angka inline. */
  freshData: ReturnType<typeof useReasoning>['data']
  /** Hasil di layar belum sesuai isian terbaru (menunggu jeda ketik atau sedang dihitung). */
  stale: boolean
}

const AppCtx = createContext<Ctx | null>(null)
export const useApp = () => {
  const c = useContext(AppCtx)
  if (!c) throw new Error('useApp di luar AppProvider')
  return c
}

// v3: profil awal kini kosong. Data v2 lama berisi persona contoh, jadi sengaja tidak dibaca.
const STATE_KEY = 'pajakku_profile_v3'
const AUDIT_KEY = 'pajakku_audit_v1'
const SCENARIO_KEY = 'pajakku_scenario_v1'

type View = 'home' | 'step' | 'cq'
interface Route { view: View; step: number }
function parseHash(): Route {
  const h = window.location.hash
  const m = /^#\/?tahap-([1-5])$/.exec(h)
  if (m) return { view: 'step', step: Number(m[1]) }
  if (/^#\/?uji-cq$/.test(h)) return { view: 'cq', step: 1 }
  return { view: 'home', step: 1 }
}

export function AppProvider({ children }: { children: ReactNode }) {
  const [profile, setProfile] = useState<Profile>(() => {
    const base = defaultProfile('OP')
    const saved = LS.get<Partial<Profile>>(STATE_KEY, {})
    return {
      ...base,
      ...saved,
      pekUtama: normalizeJobId(saved.pekUtama ?? base.pekUtama),
      pekSekunder: normalizeJobId(saved.pekSekunder ?? base.pekSekunder, true),
      risks: saved.risks ?? {},
      plan: saved.plan ?? {},
      topics: saved.topics ?? {},
      facts: { ...base.facts, ...(saved.facts ?? {}) },
    }
  })
  const profileRef = useRef(profile)
  profileRef.current = profile

  const [route, setRoute] = useState<Route>(() => parseHash())
  const [citeData, setCiteData] = useState<CiteData | null>(null)
  const [defineId, setDefineId] = useState<string | null>(null)
  const [auditMode, setAuditModeState] = useState<boolean>(() => LS.get(AUDIT_KEY, false))
  const [scenario, setScenario] = useState<ActiveScenario | null>(() => LS.get<ActiveScenario | null>(SCENARIO_KEY, null))

  useEffect(() => { LS.set(STATE_KEY, profile) }, [profile])
  const setAuditMode = useCallback((v: boolean) => { setAuditModeState(v); LS.set(AUDIT_KEY, v) }, [])

  const patch = useCallback((p: Partial<Profile>) => setProfile((prev) => ({ ...prev, ...p })), [])
  const resetProfile = useCallback(() => {
    setProfile(defaultProfile(profileRef.current.tipe))
    setScenario(null)
    LS.set(SCENARIO_KEY, null)
  }, [])

  // Navigasi berbasis hash (#/tahap-2, #/uji-cq) agar tombol Kembali & refresh browser berfungsi.
  useEffect(() => {
    const onHash = () => {
      setRoute(parseHash())
      window.scrollTo({ top: 0 })
    }
    window.addEventListener('hashchange', onHash)
    return () => window.removeEventListener('hashchange', onHash)
  }, [])
  const go = useCallback((hash: string) => {
    const cur = window.location.hash || '#/'
    if (cur === hash || (hash === '#/' && (cur === '' || cur === '#'))) window.scrollTo({ top: 0 })
    else window.location.hash = hash
  }, [])
  const setStep = useCallback((n: number) => go(`#/tahap-${Math.min(5, Math.max(1, n))}`), [go])
  const goHome = useCallback(() => go('#/'), [go])
  const goCq = useCallback(() => go('#/uji-cq'), [go])
  const step = route.step
  const showLanding = route.view === 'home'
  const showCq = route.view === 'cq'

  // ---- Situasi awal & kesiapan hasil ----
  const startSituation = useCallback((id: string) => {
    const sit = SITUATIONS.find((s) => s.id === id)
    if (!sit) return
    const keepPemda = profileRef.current.pemdaId
    const topics: Record<string, boolean> = {}
    for (const t of sit.topics ?? []) topics[t] = true
    setProfile({ ...defaultProfile(sit.tipe), ...sit.patch, pemdaId: keepPemda, topics, started: true })
  }, [])
  const changeSituation = useCallback(() => setProfile((prev) => ({ ...prev, started: false })), [])
  const missing = useMemo(() => missingForResult(profile), [profile])
  const ready = !!profile.started && missing.length === 0

  // ---- Skenario Uji CQ (profil pengguna dicadangkan, bisa dikembalikan) ----
  const runScenario = useCallback((meta: ScenarioMeta, p: Partial<Profile>) => {
    const backup = (LS.get<ActiveScenario | null>(SCENARIO_KEY, null))?.backup ?? profileRef.current
    const sc: ActiveScenario = { id: meta.id, variant: meta.variant, label: meta.label, backup }
    LS.set(SCENARIO_KEY, sc)
    setScenario(sc)
    setProfile(scenarioProfile(p))
    if (meta.audit) setAuditMode(true)
    go('#/tahap-1')
  }, [go, setAuditMode])
  const exitScenario = useCallback(() => {
    const sc = LS.get<ActiveScenario | null>(SCENARIO_KEY, null)
    setProfile(sc?.backup ?? defaultProfile('OP'))
    setScenario(null)
    LS.set(SCENARIO_KEY, null)
  }, [])

  // ---- Perda: 390 Pemda lokal (dari kbr-perda-rates.ttl) + detail API bila ID cocok ----
  const health = useHealth()
  const backendOnline = health.isSuccess
  const pemdaQ = usePemdaDetail(profile.pemdaId, backendOnline)
  const pemdaChosen = !!profile.pemdaId && !!PEMDA_BY_ID[profile.pemdaId]
  const pemda = useMemo<PemdaInfo>(() => {
    // Fallback hanya untuk kalkulasi internal; UI tidak menampilkan wilayah sebelum dipilih (lihat pemdaChosen).
    const local = PEMDA_BY_ID[profile.pemdaId] ?? PEMDA_BY_ID['KOTA_SURABAYA'] ?? ALL_PEMDA[0]
    if (pemdaQ.data && pemdaQ.data.pemda_id === profile.pemdaId) {
      return toPemdaInfo(pemdaQ.data, local)
    }
    return local
  }, [pemdaQ.data, profile.pemdaId])

  // ---- Profesi / KBLI -> persen NPPN resmi sesuai zona Pemda ----
  const effectiveKbliCode = useMemo(() => resolveEffectiveKbli(profile), [profile])
  const activeKbli = useMemo(() => (effectiveKbliCode ? KBLI_BY_CODE[effectiveKbliCode] ?? null : null), [effectiveKbliCode])
  const normaFromKbli = useMemo(() => {
    if (!activeKbli) return null
    if (pemda.zona === '10_IbuKota_Provinsi') return activeKbli.p1
    if (pemda.zona === 'IbuKota_Provinsi_Lain') return activeKbli.p2
    return activeKbli.p3
  }, [activeKbli, pemda.zona])

  const schemes = useMemo(() => computeSchemes(profile, pemda, normaFromKbli), [profile, pemda, normaFromKbli])
  const assessment = useMemo(() => assessRisks(profile, schemes), [profile, schemes])

  // ---- Penalaran backend otomatis (debounced), hanya setelah data minimal terisi ----
  const reasonRequest = useMemo<ReasonRequest>(
    () => buildReasonRequest('Simulasi_001', profile, pemda, schemes),
    [profile, pemda, schemes],
  )
  const debouncedReq = useDebounced(reasonRequest, 1500)
  const reasoning = useReasoning(backendOnline && ready ? debouncedReq : null)
  // Selama jeda debounce, hasil yang ada masih milik isian SEBELUMNYA. Bandingkan isi request, bukan identitas objek.
  const reqKey = useMemo(() => JSON.stringify(reasonRequest), [reasonRequest])
  const debouncedKey = useMemo(() => JSON.stringify(debouncedReq), [debouncedReq])
  const inSync = reqKey === debouncedKey
  const stale = ready && backendOnline && (!inSync || reasoning.isFetching)

  const cite = useCallback((arg: string | CiteData) => {
    if (typeof arg === 'string') {
      const f = PROVENANCE_DOCS.find((d) => d.loc === arg)
      setCiteData(f
        ? { title: f.doc, loc: f.loc, text: f.text }
        : { title: 'Dokumen Regulasi Perpajakan', loc: arg, text: 'Teks naskah pasal konsolidasi resmi perpajakan.' })
    } else setCiteData(arg)
  }, [])

  const value: Ctx = {
    profile, patch, resetProfile, step, setStep, showLanding, showCq, goHome, goCq,
    cite, citeData, closeCite: () => setCiteData(null),
    pemda, pemdaDetail: pemdaQ.data, pemdaChosen, activeKbli, normaFromKbli, schemes, assessment,
    ready, missing, startSituation, changeSituation,
    auditMode, setAuditMode,
    defineId, define: setDefineId, closeDefine: () => setDefineId(null),
    scenario, runScenario, exitScenario,
    backendOnline, reasoning,
    freshData: inSync && !reasoning.isPlaceholderData ? reasoning.data : undefined,
    stale,
  }
  return <AppCtx.Provider value={value}>{children}</AppCtx.Provider>
}

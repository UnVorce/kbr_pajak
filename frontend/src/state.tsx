import { createContext, useCallback, useContext, useEffect, useMemo, useState, type ReactNode } from 'react'
import type { PemdaDetail, ReasonRequest } from './api/types'
import { useHealth, usePemdaDetail, useReasoning } from './api/hooks'
import { useDebounced } from './components/ui'
import { PROVENANCE_DOCS, ZONE_NORMA, type PemdaInfo } from './lib/data'
import { ALL_KBLI, type KbliOption } from './lib/kbliData'
import { buildReasonRequest, resolveEffectiveKbli } from './lib/mapping'
import { ALL_PEMDA } from './lib/pemdaData'
import {
  assessRisks, computeSchemes, defaultProfile, normalizeJobId,
  type Assessment, type Profile, type Schemes,
} from './lib/tax'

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

interface Ctx {
  profile: Profile
  patch: (p: Partial<Profile>) => void
  resetProfile: () => void
  step: number
  setStep: (n: number) => void
  showLanding: boolean
  goHome: () => void
  cite: (arg: string | CiteData) => void
  citeData: CiteData | null
  closeCite: () => void

  pemda: PemdaInfo
  activeKbli: KbliOption | null
  normaFromKbli: number | null
  schemes: Schemes
  assessment: Assessment

  backendOnline: boolean
  reasoning: ReturnType<typeof useReasoning>
}

const AppCtx = createContext<Ctx | null>(null)
export const useApp = () => {
  const c = useContext(AppCtx)
  if (!c) throw new Error('useApp di luar AppProvider')
  return c
}

const STATE_KEY = 'pajakku_profile_v2'

interface Route { home: boolean; step: number }
function parseHash(): Route {
  const m = /^#\/?tahap-([1-5])$/.exec(window.location.hash)
  return m ? { home: false, step: Number(m[1]) } : { home: true, step: 1 }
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
      facts: { ...base.facts, ...(saved.facts ?? {}) },
    }
  })
  const [route, setRoute] = useState<Route>(() => parseHash())
  const [citeData, setCiteData] = useState<CiteData | null>(null)

  useEffect(() => { LS.set(STATE_KEY, profile) }, [profile])

  const patch = useCallback((p: Partial<Profile>) => setProfile((prev) => ({ ...prev, ...p })), [])
  const resetProfile = useCallback(() => setProfile(defaultProfile(profile.tipe)), [profile.tipe])
  // Navigasi berbasis hash (#/tahap-2) agar tombol Kembali & refresh browser berfungsi.
  useEffect(() => {
    const onHash = () => {
      setRoute(parseHash())
      window.scrollTo({ top: 0 })
    }
    window.addEventListener('hashchange', onHash)
    return () => window.removeEventListener('hashchange', onHash)
  }, [])
  const setStep = useCallback((n: number) => {
    const next = Math.min(5, Math.max(1, n))
    const hash = `#/tahap-${next}`
    if (window.location.hash === hash) window.scrollTo({ top: 0 })
    else window.location.hash = hash
  }, [])
  const goHome = useCallback(() => {
    if (window.location.hash === '' || window.location.hash === '#/') window.scrollTo({ top: 0 })
    else window.location.hash = '#/'
  }, [])
  const step = route.step
  const showLanding = route.home

  // ---- Perda: 390 Pemda lokal (dari kbr-perda-rates.ttl) + detail API bila ID cocok ----
  const health = useHealth()
  const backendOnline = health.isSuccess
  const pemdaQ = usePemdaDetail(profile.pemdaId, backendOnline)
  const pemda = useMemo<PemdaInfo>(() => {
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

  // ---- Penalaran backend otomatis (debounced, tanpa tombol manual) ----
  const reasonRequest = useMemo<ReasonRequest>(
    () => buildReasonRequest('Simulasi_001', profile, pemda, schemes),
    [profile, pemda, schemes],
  )
  const debouncedReq = useDebounced(reasonRequest, 1500)
  const reasoning = useReasoning(backendOnline ? debouncedReq : null)

  const cite = useCallback((arg: string | CiteData) => {
    if (typeof arg === 'string') {
      const f = PROVENANCE_DOCS.find((d) => d.loc === arg)
      setCiteData(f
        ? { title: f.doc, loc: f.loc, text: f.text }
        : { title: 'Dokumen Regulasi Perpajakan', loc: arg, text: 'Teks naskah pasal konsolidasi resmi perpajakan.' })
    } else setCiteData(arg)
  }, [])

  const value: Ctx = {
    profile, patch, resetProfile, step, setStep, showLanding, goHome,
    cite, citeData, closeCite: () => setCiteData(null),
    pemda, activeKbli, normaFromKbli, schemes, assessment,
    backendOnline, reasoning,
  }
  return <AppCtx.Provider value={value}>{children}</AppCtx.Provider>
}

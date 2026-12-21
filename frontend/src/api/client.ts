import type {
  CbrKlaster, CbrMatch, HealthResponse, KbliDetail, KbliSummary, PemdaDetail, PemdaSummary,
  CoretaxKode, ProvenanceRow, ReasonRequest, ReasonResponse,
} from './types'

const BASE = (import.meta.env.VITE_API_URL ?? '/api').replace(/\/$/, '')

export class ApiError extends Error {
  status: number
  constructor(message: string, status: number) {
    super(message)
    this.name = 'ApiError'
    this.status = status
  }
}

async function request<T>(path: string, init?: RequestInit, timeoutMs = 180_000): Promise<T> {
  const ctrl = new AbortController()
  const timer = setTimeout(() => ctrl.abort(), timeoutMs)
  try {
    const res = await fetch(`${BASE}${path}`, {
      ...init,
      signal: ctrl.signal,
      headers: { Accept: 'application/json', ...(init?.body ? { 'Content-Type': 'application/json' } : {}), ...init?.headers },
    })
    if (!res.ok) {
      let detail = res.statusText
      try {
        const body = await res.json()
        // FastAPI: {detail: string} atau {detail: [{loc,msg}]} untuk 422
        detail = typeof body.detail === 'string'
          ? body.detail
          : Array.isArray(body.detail)
            ? body.detail.map((d: { loc?: unknown[]; msg?: string }) => `${(d.loc ?? []).join('.')}: ${d.msg}`).join('; ')
            : JSON.stringify(body)
      } catch { /* body bukan JSON */ }
      throw new ApiError(detail || `HTTP ${res.status}`, res.status)
    }
    return (await res.json()) as T
  } catch (e) {
    if (e instanceof ApiError) throw e
    if (e instanceof DOMException && e.name === 'AbortError') throw new ApiError('Permintaan melebihi batas waktu.', 0)
    throw new ApiError('Backend tidak dapat dihubungi.', 0)
  } finally {
    clearTimeout(timer)
  }
}

const qs = (o: Record<string, string | number | undefined>) => {
  const p = new URLSearchParams()
  Object.entries(o).forEach(([k, v]) => { if (v !== undefined && v !== '') p.set(k, String(v)) })
  const s = p.toString()
  return s ? `?${s}` : ''
}

function normalizeConceptItems(items: Record<string, unknown>[] = []): ReasonResponse['tarif'] {
  return items.map((it) => ({
    id: String(it.id ?? ''),
    label: String(it.label ?? it.label_resmi ?? it.nama_kewajiban ?? it.nama_sanksi ?? it.id ?? ''),
    tarif_persen: typeof it.tarif_persen === 'number' ? it.tarif_persen : null,
    justifikasi: Array.isArray(it.justifikasi) ? (it.justifikasi as ReasonResponse['tarif'][number]['justifikasi']) : [],
    tenggat_waktu: (it.tenggat_waktu as string | null | undefined) ?? null,
    dasar_tenggat: (it.dasar_tenggat as string | null | undefined) ?? null,
    formulir_spt: (it.formulir_spt as string | null | undefined) ?? null,
    status_formulir: (it.status_formulir as string | null | undefined) ?? null,
    catatan_formulir: (it.catatan_formulir as string | null | undefined) ?? null,
    tingkat_risiko: (it.tingkat_risiko as string | null | undefined) ?? null,
    nominal_estimasi_idr: typeof it.nominal_estimasi_idr === 'number' ? it.nominal_estimasi_idr : null,
    langkah_mitigasi: (it.langkah_mitigasi as string | null | undefined) ?? null,
  }))
}

export const api = {
  health: () => request<HealthResponse>('/health', undefined, 8_000),
  options: () => request<{ jobs: { id: string; label: string; kategori: string }[]; regions: { id: string; label: string }[]; final_income_objects: { id: string; label: string; kategori: string }[] }>('/options'),
  perdaList: (q = '', tingkat?: string, limit = 30) =>
    request<{ count: number; results: PemdaSummary[] }>(`/perda${qs({ q, tingkat, limit })}`),
  perdaDetail: (id: string) => request<PemdaDetail>(`/perda/${encodeURIComponent(id)}`),
  kbliSearch: (q: string, limit = 15) =>
    request<{ count: number; results: KbliSummary[] }>(`/kbli${qs({ q, limit })}`),
  kbliDetail: (kode: string) => request<KbliDetail>(`/kbli/${encodeURIComponent(kode)}`),
  reason: async (body: ReasonRequest): Promise<ReasonResponse> => {
    const raw = await request<Record<string, unknown>>('/reason', { method: 'POST', body: JSON.stringify(body) })
    return {
      ...(raw as unknown as ReasonResponse),
      tarif: normalizeConceptItems(raw.tarif as Record<string, unknown>[]),
      fasilitas: normalizeConceptItems(raw.fasilitas as Record<string, unknown>[]),
      kewajiban: normalizeConceptItems(raw.kewajiban as Record<string, unknown>[]),
      sanksi: normalizeConceptItems(raw.sanksi as Record<string, unknown>[]),
    }
  },
  provenance: (p: { q?: string; document_id?: string; rule_type?: string; limit?: number }) =>
    request<{ count: number; results: ProvenanceRow[] }>(`/sparql/provenance${qs({ ...p, limit: p.limit ?? 20 })}`),
  coretaxKode: (q: string, limit = 12) =>
    request<{ count: number; results: CoretaxKode[] }>(`/coretax/kode${qs({ q, limit })}`),
  cbrSearch: (p: { q: string; klaster?: CbrKlaster | ''; limit?: number }) =>
    request<{ count: number; metode?: string; results: CbrMatch[] }>(
      `/cbr/search${qs({ q: p.q, klaster: p.klaster || undefined, limit: p.limit ?? 6 })}`,
    ),
}

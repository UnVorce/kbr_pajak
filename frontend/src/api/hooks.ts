import { keepPreviousData, QueryClient, useQuery } from '@tanstack/react-query'
import { api } from './client'
import type { CbrKlaster, ReasonRequest } from './types'

/**
 * Strategi cache (sesuai arsitektur):
 * - Data referensi (perda, kbli, options): hampir statis -> staleTime panjang.
 * - /reason: HermiT berat (beberapa detik) tapi DETERMINISTIK untuk payload yang sama ->
 *   cache tanpa batas selama sesi (key = isi payload). Ubah slider lalu kembali = instan.
 */
export const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: false, refetchOnWindowFocus: false } },
})

export const useHealth = () =>
  useQuery({ queryKey: ['health'], queryFn: api.health, refetchInterval: 30_000, staleTime: 15_000 })

export const useOptions = (enabled = true) =>
  useQuery({ queryKey: ['options'], queryFn: api.options, staleTime: Infinity, enabled })

export const usePemdaList = (q: string, enabled = true) =>
  useQuery({
    queryKey: ['perda', 'list', q],
    queryFn: () => api.perdaList(q, undefined, 30),
    staleTime: 10 * 60_000,
    placeholderData: keepPreviousData,
    enabled,
  })

export const usePemdaDetail = (id: string | undefined, enabled = true) =>
  useQuery({
    queryKey: ['perda', 'detail', id],
    queryFn: () => api.perdaDetail(id as string),
    staleTime: 60 * 60_000,
    enabled: !!id && enabled,
  })

export const useKbliSearch = (q: string, enabled = true) =>
  useQuery({
    queryKey: ['kbli', 'search', q],
    queryFn: () => api.kbliSearch(q, 12),
    staleTime: 10 * 60_000,
    enabled: enabled && q.trim().length >= 2,
    placeholderData: keepPreviousData,
  })

export const useKbliDetail = (kode: string | undefined, enabled = true) =>
  useQuery({
    queryKey: ['kbli', 'detail', kode],
    queryFn: () => api.kbliDetail(kode as string),
    staleTime: 60 * 60_000,
    enabled: !!kode && enabled,
  })

/** Jalankan /reason hanya saat `request` tidak null (dipicu tombol). Payload sama => hasil cache. */
export const useReasoning = (request: ReasonRequest | null) =>
  useQuery({
    queryKey: ['reason', request],
    queryFn: () => api.reason(request as ReasonRequest),
    enabled: request !== null,
    staleTime: Infinity,
    gcTime: 30 * 60_000,
    // Saat isian berubah, hasil lama tetap tampil (diredupkan) sampai hasil baru datang, tidak mengosongkan layar.
    placeholderData: keepPreviousData,
  })

export const useProvenance = (q: string, enabled: boolean) =>
  useQuery({
    queryKey: ['provenance', q],
    queryFn: () => api.provenance({ q, limit: 15 }),
    staleTime: 10 * 60_000,
    enabled: enabled && q.trim().length >= 3,
  })

export const useCbrSearch = (q: string, klaster: CbrKlaster | '', enabled: boolean) =>
  useQuery({
    queryKey: ['cbr', q, klaster],
    queryFn: () => api.cbrSearch({ q: q.trim(), klaster, limit: 6 }),
    staleTime: 10 * 60_000,
    enabled: enabled && q.trim().length >= 3,
  })

export const useCoretaxKode = (q: string, enabled: boolean) =>
  useQuery({
    queryKey: ['coretax', 'kode', q],
    queryFn: () => api.coretaxKode(q.trim(), 12),
    staleTime: 60 * 60_000,
    enabled: enabled && q.trim().length >= 2,
  })

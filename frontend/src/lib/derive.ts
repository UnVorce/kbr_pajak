import type { ReasonRequest } from '../api/types'
import { KBLI_BY_CODE } from './kbliLookup'
import { buildReasonRequest, resolveEffectiveKbli } from './mapping'
import { ALL_PEMDA } from './pemdaData'
import { computeSchemes, type Profile } from './tax'

const PEMDA_BY_ID = Object.fromEntries(ALL_PEMDA.map((p) => [p.id, p]))

/**
 * Menurunkan ReasonRequest dari sebuah profil, dengan langkah yang sama seperti AppProvider
 * (pemda lokal, norma KBLI per zona, skema, lalu buildReasonRequest). Dipakai panel Uji CQ
 * untuk memeriksa banyak skenario tanpa mengubah profil pengguna.
 */
export function deriveRequest(p: Profile): ReasonRequest {
  const pemda = PEMDA_BY_ID[p.pemdaId] ?? PEMDA_BY_ID['KOTA_SURABAYA'] ?? ALL_PEMDA[0]
  const kode = resolveEffectiveKbli(p)
  const k = kode ? KBLI_BY_CODE[kode] : undefined
  const norma = k ? (pemda.zona === '10_IbuKota_Provinsi' ? k.p1 : pemda.zona === 'IbuKota_Provinsi_Lain' ? k.p2 : k.p3) : null
  const schemes = computeSchemes(p, pemda, norma)
  return buildReasonRequest('Simulasi_001', p, pemda, schemes)
}

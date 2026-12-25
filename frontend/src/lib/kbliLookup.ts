import { ALL_KBLI, type KbliOption } from './kbliData'

export const KBLI_BY_CODE: Record<string, KbliOption> = Object.fromEntries(ALL_KBLI.map((k) => [k.kode, k]))

// Tipe ini mencerminkan model pydantic di kbr_pajak/backend/main.py (TaxpayerProperties,
// ReasonRequest, ReasonResponse). Jika backend berubah, ubah HANYA berkas ini + mapping.ts.

export type WpKind =
  | 'PT' | 'CV' | 'Koperasi' | 'Yayasan' | 'BadanUsahaTetap' | 'BUT' | 'Badan' | 'OrangPribadi'

export type NppnZone = '10_IbuKota_Provinsi' | 'IbuKota_Provinsi_Lain' | 'Daerah_Lain'

export interface TaxpayerProperties {
  memilikiPekerjaan?: string[]
  memilikiPenghasilanFinal?: string[]
  berdomisiliDi?: string[]
  kodeKBLI?: string
  lokasiProvinsiTaxAllowance?: string
  pemdaId?: string

  hasOmzetTahunan?: number
  hasNilaiInvestasi?: number
  hasPersentaseSahamPublik?: number
  hasJumlahPemegangSahamPublik?: number
  hasHariTerpenuhiTbk?: number
  hasJumlahKendaraan?: number
  hasKapasitasMesinCC?: number
  hasNilaiNJOP?: number
  hasPersentaseNJOP_PBB?: number
  hasNJOPTKP_PBB?: number
  hasDPP_PPN?: number

  isPerseroanTerbuka?: boolean
  isPerseroanPerorangan?: boolean
  isIndustriPionir?: boolean
  isPenanamanModalBaru?: boolean
  isBidangUsahaTaxAllowance?: boolean
  isLokasiProvinsiMemenuhiTaxAllowance?: boolean
  isIndustriPadatKarya?: boolean
  hasSuratKeteranganFiskal?: boolean
  isBelumPernahPutusTaxHoliday?: boolean
  isUMKM_PP55?: boolean
  hasNPWP?: boolean

  isPendudukIndonesia?: boolean
  isSubjekLuarNegeri?: boolean
  isKawin?: boolean
  hasJumlahTanggungan?: number
  isPenghasilanIstriDigabung?: boolean
  hasPenghasilanKenaPajakTahunan?: number
  hasPenghasilanBrutoBulanan?: number
  hasJumlahPemberiKerja?: number
  isPemberitahuanNPPNTepatWaktu?: boolean
  isTidakMenyelenggarakanPembukuanPencatatan?: boolean
  kelompokWilayahNPPN?: NppnZone

  isDomisiliDKI?: boolean
  isMilikPribadi?: boolean
  isMemilikiObjekPBB?: boolean
  isUsahaSpaKesehatanTradisional?: boolean
  isUsahaHiburanSpaUmum?: boolean
  isTerlambatLaporSPT?: boolean
  isTerlambatLaporSPTMasaPPN?: boolean
  isDikecualikanDendaSPT?: boolean
  isKurangBayarSKPKB?: boolean
  isTidakSetorPajakDipungut?: boolean
  isKeberatanDitolak?: boolean
  isBandingDitolak?: boolean
}

export interface ReasonRequest {
  wp_id: string
  wp_kind: WpKind
  properties: TaxpayerProperties
}

export interface JustificationItem {
  rule_id?: string | null
  source_locator?: string | null
  source_quote?: string | null
  validation_status?: string | null
  regulasi: string[]
  mk_refs: string[]
  sema_refs: string[]
}

export interface InferredConceptItem {
  id: string
  label: string
  tarif_persen?: number | null
  justifikasi: JustificationItem[]
}

export interface PemdaTarifEntry {
  tarif_persen: number | null
  nominal_idr: number | null
  document_id: string
  source_locator: string
  source_quote: string
  is_perda_perubahan: boolean
}

export interface PemdaSummary {
  pemda_id: string
  nama_resmi: string
  tingkat: 'PROV' | 'KOTA' | 'KAB' | string
  is_dki_jakarta: boolean
  nppn_wilayah_kelompok: NppnZone | string
}

export interface PemdaDetail extends PemdaSummary {
  tarif_daerah: Record<string, PemdaTarifEntry>
}

export interface NppnPercents {
  '10_IbuKota_Provinsi': number | null
  IbuKota_Provinsi_Lain: number | null
  Daerah_Lain: number | null
}

export interface KbliSummary {
  kode_kbli: string
  uraian: string
  nppn_10ibukota: number | null
  is_tax_allowance: boolean
  is_industri_pionir: boolean
  is_industri_padat_karya: boolean
  is_jasa_konstruksi: boolean
}

export interface KbliDetail {
  kode_kbli: string
  uri: string
  uraian: string
  nppn_op: NppnPercents
  nppn_pemeriksaan_op: NppnPercents
  nppn_pemeriksaan_badan: NppnPercents
  tax_allowance: { eligible_kbli: boolean; lampiran: string | null; provinsi_syarat: string | null; kecuali_dki: boolean }
  industri_pionir: { eligible_kbli: boolean; sektor: string | null; subkode: string | null }
  industri_padat_karya: { eligible_kbli: boolean; provinsi_syarat: string | null; kecuali_dki: boolean }
  terkait_jenis_pekerjaan: string | null
  is_jasa_konstruksi: boolean
}

/** Kunci `rincian` yang diketahui dari engine.py. Tetap diberi index signature agar tahan perubahan. */
export interface EstimasiRincian {
  pph21_ter_kategori?: string
  pph21_ter_persen?: number
  pph21_ter_bulanan_idr?: number
  pph21_ter_bracket_order?: number
  nppn_wilayah_kelompok?: string
  nppn_persen?: number
  penghasilan_neto_nppn_idr?: number
  norma_pemeriksaan_wilayah?: string
  norma_pemeriksaan_persen?: number
  penghasilan_neto_norma_pemeriksaan_idr?: number
  pph_badan_idr?: number
  pph_final_umkm_badan_idr?: number
  penghematan_pasal_31e_idr?: number
  branch_profit_tax_but_idr?: number
  porsi_omzet_bebas_500jt_idr?: number
  pph_final_umkm_op_idr?: number
  pph_op_pasal17_idr?: number
  ppn_terutang_idr?: number
  pbb_terutang_idr?: number
  pbb_pemda_tarif_persen?: number
  pbb_pemda_njoptkp_idr?: number
  denda_administratif_tetap_idr?: number
  pph_final_sewa_tanah_bangunan_idr?: number
  pph_final_bunga_deposito_idr?: number
  pph_final_jasa_konstruksi_idr?: number
  pph_final_pengalihan_tanah_bangunan_idr?: number
  total_pph_final_pasal4_2_idr?: number
  [k: string]: number | string | undefined
}

export interface ReasonResponse {
  wp_id: string
  wp_kind: string
  applied_properties: Record<string, unknown>
  direct_classes: string[]
  inferred_classes: string[]
  tarif: InferredConceptItem[]
  fasilitas: InferredConceptItem[]
  kewajiban: InferredConceptItem[]
  sanksi: InferredConceptItem[]
  kbli_info?: KbliDetail | null
  perda_info?: PemdaDetail | null
  estimasi_pajak: { metode?: string; rincian: EstimasiRincian }
  reasoner: string
  elapsed_ms: number
}

export interface HealthResponse {
  status: 'ok' | 'degraded' | string
  reasoning_owl_exists: boolean
  perda_ttl_exists: boolean
  kbli_ttl_exists: boolean
  ter_ttl_exists: boolean
  swrl_rules?: number | null
  reasoning_classes?: number | null
  reasoning_individuals?: number | null
  full_rules_exported?: number | null
  [k: string]: unknown
}

export interface ProvenanceRow {
  aturan?: string
  rule_id?: string
  rule_type?: string
  document_id?: string
  source_locator?: string
  source_quote?: string
  validation_status?: string
  domain?: string
  [k: string]: unknown
}

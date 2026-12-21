// Tipe ini mencerminkan model pydantic API v2.0.0 di kbr_pajak/backend/contract_v2.py & main.py.
// Jika backend berubah, ubah HANYA berkas ini + client.ts + mapping.ts.

export type WpKind =
  | 'PT' | 'CV' | 'Koperasi' | 'Yayasan' | 'BadanUsahaTetap' | 'BUT' | 'Badan' | 'OrangPribadi'

export type NppnZone = '10_IbuKota_Provinsi' | 'IbuKota_Provinsi_Lain' | 'Daerah_Lain'
export type NppnZoneV2 = '10_IBU_KOTA_PROVINSI' | 'IBU_KOTA_PROVINSI_LAINNYA' | 'DAERAH_LAINNYA'
export type JenisPekerjaanV2 =
  | 'PEGAWAI_TETAP'
  | 'PEGAWAI_TIDAK_TETAP'
  | 'PESERTA_KEGIATAN'
  | 'PEKERJA_BEBAS'
  | 'USAHA_UMKM'
export type StatusPtkpV2 = 'TK/0' | 'TK/1' | 'TK/2' | 'TK/3' | 'K/0' | 'K/1' | 'K/2' | 'K/3'

export interface PekerjaanInputV2 {
  nama: string
  jenis: JenisPekerjaanV2
  kbli?: string
  gaji_bulanan?: number
  omzet_tahunan?: number
  hpp_tahunan?: number
  biaya_operasional_tahunan?: number
}

export interface ReasonRequest {
  wp_id: string
  wp_kind: WpKind
  tahun_pajak?: number

  pemda_id?: string
  kelompok_wilayah_nppn?: NppnZoneV2
  kode_kbli?: string
  lokasi_provinsi_tax_allowance?: string

  pekerjaan_utama?: PekerjaanInputV2
  pekerjaan_sekunder?: PekerjaanInputV2

  is_kawin?: boolean
  has_jumlah_tanggungan?: number
  status_ptkp?: StatusPtkpV2
  is_pemberitahuan_nppn_tepat_waktu?: boolean
  is_penduduk_indonesia?: boolean
  is_subjek_luar_negeri?: boolean

  is_memiliki_objek_pbb?: boolean
  has_nilai_njop?: number
  has_njoptkp_pbb?: number
  has_persentase_njop_pbb?: number

  is_perseroan_terbuka?: boolean
  is_perseroan_perorangan?: boolean
  memiliki_keahlian_khusus?: boolean
  is_memilih_tarif_umum?: boolean
  menerima_fasilitas_lain?: boolean
  omzet_gabungan_grup?: number
  tahun_terdaftar?: number
  has_persentase_saham_publik?: number
  has_jumlah_pemegang_saham_publik?: number
  has_hari_terpenuhi_tbk?: number
  is_industri_pionir?: boolean
  is_penanaman_modal_baru?: boolean
  has_surat_keterangan_fiskal?: boolean
  is_belum_pernah_putus_tax_holiday?: boolean
  has_nilai_investasi?: number
  is_bidang_usaha_tax_allowance?: boolean
  is_lokasi_provinsi_memenuhi_tax_allowance?: boolean
  is_industri_padat_karya?: boolean

  has_npwp?: boolean
  has_omzet_tahunan?: number
  has_penghasilan_kena_pajak_tahunan?: number
  has_penghasilan_bruto_bulanan?: number
  is_umkm_pp55?: boolean
  tahun_mulai_pp55?: number
  is_milik_pribadi?: boolean
  has_jumlah_kendaraan?: number
  has_kapasitas_mesin_cc?: number
  is_domisili_dki?: boolean
  is_usaha_spa_kesehatan_tradisional?: boolean
  is_usaha_hiburan_spa_umum?: boolean
  is_penerima_penghasilan_pph23_jasa_sewa?: boolean
  is_penerima_penghasilan_pph23_modal?: boolean
  is_bank_penerima_penghasilan?: boolean

  has_dpp_ppn?: number
  is_penyerahan_bkp_mewah?: boolean
  is_penyerahan_non_mewah_ppn?: boolean
  is_penyerahan_bkp_strategis?: boolean

  kredit_pajak_1721a1?: number
  jumlah_bukti_potong?: number

  is_tidak_menyelenggarakan_pembukuan_pencatatan?: boolean
  is_terlambat_lapor_spt?: boolean
  is_terlambat_lapor_spt_masa_ppn?: boolean
  is_kurang_bayar_skpkb?: boolean
  is_tidak_setor_pajak_dipungut?: boolean
  is_keberatan_ditolak?: boolean
  is_banding_ditolak?: boolean
  is_dikecualikan_denda_spt?: boolean

  is_terdaftar_pkp?: boolean
  is_pisah_harta?: boolean
  omzet_pasangan?: number
  is_membebankan_suap_gratifikasi?: boolean
  has_selisih_ekualisasi?: boolean
  is_tidak_memotong_pph_pihak_ketiga?: boolean
  cbr_kueri?: string
  cbr_klaster?: 'pph_badan' | 'pph_potput' | 'kup_gugatan' | 'ppn' | 'kepabeanan_cukai' | 'pbb'
  persentase_nppn?: number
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
  /** Khusus kewajiban (dari ontologi): */
  tenggat_waktu?: string | null
  dasar_tenggat?: string | null
  formulir_spt?: string | null
  status_formulir?: string | null
  catatan_formulir?: string | null
  /** Khusus sanksi: */
  tingkat_risiko?: string | null
  nominal_estimasi_idr?: number | null
  langkah_mitigasi?: string | null
}

export interface PlaybookLangkah { halaman: number; teks: string; kutipan?: string }
export interface PlaybookItem {
  kode: string
  kewajiban_id?: string | null
  judul: string
  kap_kjs: string | null
  keterangan_kap_kjs: string | null
  halaman_kap_kjs: number | null
  langkah: PlaybookLangkah[]
  dokumen?: string[]
  catatan?: string | null
  sumber?: { document_id: string; nama: string; jenis_sumber: string; catatan?: string }
}

export interface CoretaxKode { kap_kjs: string; kap: string; kjs: string; keterangan: string; halaman: number }

export interface RisikoFiskalItem {
  pola_id: string
  nama: string
  status: string
  tingkat_risiko: string
  indikator_terdeteksi?: string
  estimasi_dampak_idr?: number | null
  rekomendasi?: string
  grounding_status?: string
  dasar_hukum?: { rule_id?: string; document_id?: string; source_locator?: string; source_quote?: string; validation_status?: string }[]
}

export interface ProvenanceTrace {
  kategori: string
  katalog_id: string
  rule_id?: string
  source_locator?: string
  source_quote?: string
  validation_status?: string
  regulasi?: string[]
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

export interface KomparasiOpsi {
  status: string
  alasan?: string | null
  omzet?: number
  persentase_norma?: number | null
  sumber_norma?: string | null
  penghasilan_neto?: number | null
  estimasi_pph_idr?: number | null
  pph_idr?: number | null
  catatan?: string | null
}
export interface KomparasiSkema {
  objek_komparasi?: string
  status?: string
  omzet_sekunder?: number
  skema_pp55_final?: KomparasiOpsi
  skema_pembukuan?: KomparasiOpsi
  skema_norma_nppn?: KomparasiOpsi
  rekomendasi_skema?: { skema_terpilih: string; label: string; estimasi_pph_idr?: number; penghematan_pph_idr?: number; alasan?: string }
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
  estimasi_pajak: { metode?: string; rincian: EstimasiRincian; komparasi_skema?: KomparasiSkema | null }
  klaster_subjek?: { kode: string; label: string } | null
  playbook_coretax?: PlaybookItem[]
  risiko_fiskal?: RisikoFiskalItem[]
  provenance?: ProvenanceTrace[]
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

export type CbrKlaster = 'pph_badan' | 'pph_potput' | 'kup_gugatan' | 'ppn' | 'kepabeanan_cukai' | 'pbb'

export interface CbrMatch {
  case_id: string
  putusan_nomor: string
  klaster: string
  jenis_pajak: string
  tahun_pajak?: string | number | null
  amar_kategori: string
  similarity_score: number
  komponen?: { bm25: number; klaster: number; regulasi: number }
  pokok_sengketa: string
  pertimbangan_majelis: string
  cited_regulations: string[]
  source_url?: string | null
}

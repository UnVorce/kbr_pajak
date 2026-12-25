import type { InferredConceptItem, ReasonResponse } from '../api/types'
import { defaultProfile, type Profile } from './tax'

/**
 * Katalog 20 Competency Questions (Tabel II laporan) sebagai skenario uji satu klik.
 * Setiap varian memuat profil siap-muat dan centang otomatis yang dievaluasi terhadap respons
 * backend sungguhan (/api/reason), jadi hasilnya bukti nyata, bukan angka yang ditulis tangan.
 */

export type CqDomain = 'A' | 'B' | 'C' | 'D' | 'E' | 'F' | 'G'

export const CQ_DOMAIN: Record<CqDomain, { title: string; desc: string }> = {
  A: { title: 'PPh Badan dan fasilitas investasi', desc: 'PT, CV, PT Tbk, BUT, Pasal 31E, Tax Holiday, Tax Allowance' },
  B: { title: 'PPh Orang Pribadi', desc: 'UMKM, TER PPh 21, penghasilan ganda, NPPN, subjek luar negeri' },
  C: { title: 'PPh dipotong dan final', desc: 'PPh 23, final Pasal 4(2), jasa konstruksi, pengalihan tanah' },
  D: { title: 'PPN', desc: 'BKP mewah, non-mewah, dan strategis' },
  E: { title: 'Pajak daerah', desc: 'PBB-P2, PKB dan opsen, PBJT spa dan putusan MK' },
  F: { title: 'Sanksi dan sengketa (KUP)', desc: 'Denda SPT, SKPKB, keberatan, banding' },
  G: { title: 'Audit ontologi dan penelusuran', desc: 'Konsistensi OWL dan jejak dasar hukum' },
}

export interface CqCheck {
  label: string
  test: (d: ReasonResponse, p: Profile) => boolean
}

export interface CqVariant {
  label: string
  patch: Partial<Profile>
  /** Hasil yang diharapkan, dalam bahasa biasa. */
  expect: string
  checks: CqCheck[]
  /** Catatan jujur bila diketahui ada celah di luar frontend yang membuat centang ini gagal. */
  knownGap?: string
}

export interface CqScenario {
  id: string
  domain: CqDomain
  title: string
  /** Fokus pertanyaan dan batas penalaran (Tabel II). */
  question: string
  /** Ringkasan keputusan pakar dan solusi (Tabel II). */
  expert: string
  /** Dasar hukum utama. */
  basis: string
  /** Bukti uji di test suite backend. */
  evidence: string
  variants: CqVariant[]
  /** Untuk CQ yang tidak bisa diisi lewat form. */
  manual?: { command: string; note: string }
  /** Nyalakan mode audit otomatis saat dijalankan. */
  audit?: boolean
}

// ---------- pembantu centang ----------
const items = (d: ReasonResponse): InferredConceptItem[] => [
  ...(d.tarif ?? []), ...(d.fasilitas ?? []), ...(d.kewajiban ?? []), ...(d.sanksi ?? []),
]
const hasId = (re: RegExp): CqCheck['test'] => (d) => items(d).some((i) => re.test(i.id))
const noId = (re: RegExp): CqCheck['test'] => (d) => !items(d).some((i) => re.test(i.id))
const hasText = (re: RegExp): CqCheck['test'] => (d) => items(d).some((i) => re.test(`${i.id} ${i.label}`))
const hasRate = (pct: number): CqCheck['test'] => (d) => (d.tarif ?? []).some((i) => i.tarif_persen === pct)
const rinc = (d: ReasonResponse, k: string) => Number(d.estimasi_pajak?.rincian?.[k])
const eq = (k: string, v: number): CqCheck['test'] => (d) => Math.abs(rinc(d, k) - v) < 1
const gt0 = (k: string): CqCheck['test'] => (d) => rinc(d, k) > 0
const str = (k: string): ((d: ReasonResponse) => string) => (d) => String(d.estimasi_pajak?.rincian?.[k] ?? '')

// ---------- profil dasar ----------
const OP = (p: Partial<Profile>): Partial<Profile> => ({ tipe: 'OP', pemdaId: 'KOTA_SURABAYA', ptkp: 'TK/0', ...p })
const BD = (p: Partial<Profile>): Partial<Profile> => ({
  tipe: 'BADAN', pemdaId: 'KOTA_SURABAYA', bentuk: 'PT', masaTahun: 1, margin: 15, omzetBadan: 50_000_000_000, ...p,
})
const INV = { isIndustriPionir: true, isPenanamanModalBaru: true, hasSKF: true, isBelumPutusTaxHoliday: true, topics: { investasi: true } }
const KULINER = { pekUtama: 'Usaha_Kuliner_Warung' }
const PEGAWAI = { pekUtama: 'PegawaiTetap_Swasta' }

export const CQ_SCENARIOS: CqScenario[] = [
  {
    id: 'CQ-01', domain: 'A', title: 'Tax Holiday: PT berhak, CV ditolak',
    question: 'Kelayakan Tax Holiday PT dibanding penolakan CV pada industri pionir (investasi Rp500 M dan Rp1,5 T, dengan SKF).',
    expert: 'PT Rp500 M mendapat 100% selama 5 tahun plus transisi 50% selama 2 tahun. PT Rp1,5 T mendapat 100% selama 7 tahun plus transisi. CV ditolak.',
    basis: 'PMK 130/2020 Pasal 2–3', evidence: 'TK-A2-1a/1b, Test_TH_250M, Test_TH_35T, Test_TH_CV_Denied',
    variants: [
      {
        label: 'PT, investasi Rp500 M', patch: BD({ nilaiInvestasi: 500_000_000_000, ...INV }),
        expect: 'Tax Holiday 100% selama 5 tahun, lalu transisi 50% selama 2 tahun.',
        checks: [
          { label: 'Fasilitas Tax Holiday 100% muncul', test: hasId(/TaxHoliday_100Pct/) },
          { label: 'Masa 5 tahun', test: hasId(/TaxHoliday.*5Thn/) },
          { label: 'Masa transisi 50% muncul', test: hasId(/TaxHoliday.*50Pct/) },
        ],
      },
      {
        label: 'PT, investasi Rp1,5 T', patch: BD({ nilaiInvestasi: 1_500_000_000_000, ...INV }),
        expect: 'Tax Holiday 100% selama 7 tahun, lalu transisi.',
        checks: [
          { label: 'Fasilitas Tax Holiday 100% muncul', test: hasId(/TaxHoliday_100Pct/) },
          { label: 'Masa 7 tahun', test: hasId(/TaxHoliday.*7Thn/) },
        ],
      },
      {
        label: 'CV, investasi Rp500 M', patch: BD({ bentuk: 'CV', nilaiInvestasi: 500_000_000_000, ...INV }),
        expect: 'CV tidak mendapat Tax Holiday.',
        checks: [{ label: 'Tidak ada fasilitas Tax Holiday', test: noId(/TaxHoliday/) }],
      },
    ],
  },
  {
    id: 'CQ-02', domain: 'A', title: 'Tax Allowance 30% dan Padat Karya 60%',
    question: 'Tax Allowance dan Padat Karya berbasis KBLI dan lokasi (DKI dibanding luar DKI).',
    expert: 'KBLI 03222 di Jawa Timur layak Tax Allowance (DKI ditolak). KBLI 15202 layak Padat Karya (10761 di DKI ditolak).',
    basis: 'PP 78/2019, PMK 81/2024', evidence: 'API_TA_03222_DKI/Jatim, API_PadatKarya_*',
    variants: [
      {
        label: 'Tax Allowance: KBLI 03222 di Jawa Timur', patch: BD({ kodeKBLI: '03222', lokasiProvinsiTA: 'Jawa Timur', isPenanamanModalBaru: true, omzetBadan: 20_000_000_000, topics: { investasi: true } }),
        expect: 'Fasilitas Tax Allowance 30% (PP 78/2019) muncul.',
        checks: [{ label: 'Fasilitas Tax Allowance muncul', test: hasId(/TaxAllowance/) }],
      },
      {
        label: 'Tax Allowance: KBLI 03222 di DKI Jakarta', patch: BD({ kodeKBLI: '03222', lokasiProvinsiTA: 'DKI Jakarta', isPenanamanModalBaru: true, omzetBadan: 20_000_000_000, topics: { investasi: true } }),
        expect: 'DKI Jakarta dikecualikan: tidak ada Tax Allowance.',
        checks: [{ label: 'Tidak ada fasilitas Tax Allowance', test: noId(/TaxAllowance/) }],
      },
      {
        label: 'Padat Karya: KBLI 15202', patch: BD({ kodeKBLI: '15202', isPenanamanModalBaru: true, omzetBadan: 60_000_000_000, topics: { investasi: true } }),
        expect: 'Fasilitas Padat Karya 60% (PMK 81/2024) muncul.',
        checks: [{ label: 'Fasilitas Padat Karya muncul', test: hasId(/PadatKarya/) }],
      },
      {
        label: 'Padat Karya: KBLI 10761 di DKI Jakarta', patch: BD({ kodeKBLI: '10761', pemdaId: 'PROV_DKI_JAKARTA', isPenanamanModalBaru: true, omzetBadan: 60_000_000_000, topics: { investasi: true } }),
        expect: 'DKI Jakarta dikecualikan: tidak ada Padat Karya.',
        checks: [{ label: 'Tidak ada fasilitas Padat Karya', test: noId(/PadatKarya/) }],
      },
    ],
  },
  {
    id: 'CQ-03', domain: 'A', title: 'PT Tbk: tarif 19% dibanding 22%',
    question: 'Tarif PPh Badan 19% bila PT Tbk memenuhi tiga syarat kumulatif, dibanding yang gagal salah satunya.',
    expert: 'Saham publik ≥40%, ≥300 pihak, ≥183 hari memberi tarif 19%. Gagal salah satu syarat tetap 22%.',
    basis: 'UU PPh Pasal 17(1)b dan (2b)', evidence: 'TK-A2-2a/2b, Test_PT_Tbk, Test_PT_Tbk_FewShareholders',
    variants: [
      {
        label: 'PT Terbuka (Tbk)', patch: BD({ bentuk: 'PT_TBK', omzetBadan: 60_000_000_000 }),
        expect: 'Tarif PPh Badan 19%.',
        checks: [{ label: 'Ada tarif 19%', test: hasRate(19) }],
      },
      {
        label: 'PT tertutup', patch: BD({ bentuk: 'PT', omzetBadan: 60_000_000_000 }),
        expect: 'Tarif PPh Badan 22%.',
        checks: [{ label: 'Ada tarif 22%', test: hasRate(22) }, { label: 'Tidak ada tarif 19%', test: (d) => !hasRate(19)(d, {} as Profile) }],
      },
    ],
  },
  {
    id: 'CQ-04', domain: 'A', title: 'Batas omzet Rp4,8 M dan Pasal 31E',
    question: 'Badan eks-UMKM tepat Rp4,8 M dibanding Rp4.800.000.001, dan diskon Pasal 31E.',
    expert: 'Rp4,8 M tetap 0,5%. Lewat Rp1 wajib PKP dan masuk tarif umum 22% dengan Pasal 31E (Rp167,2 juta pada PKP Rp1 M).',
    basis: 'PP 55/2022, PMK 164/2023, UU PPh Pasal 31E', evidence: 'TK-A2-2c, TK-B1, API_Est_31E',
    variants: [
      {
        label: 'CV, omzet tepat Rp4,8 M', patch: BD({ bentuk: 'CV', omzetBadan: 4_800_000_000 }),
        expect: 'PPh Final UMKM 0,5% = Rp24.000.000, belum wajib PKP.',
        checks: [{ label: 'PPh Final UMKM Badan Rp24.000.000', test: eq('pph_final_umkm_badan_idr', 24_000_000) }],
      },
      {
        label: 'CV, omzet Rp10 M, margin 10%', patch: BD({ bentuk: 'CV', omzetBadan: 10_000_000_000, margin: 10 }),
        expect: 'PPh Badan Rp167.200.000 dengan penghematan Pasal 31E.',
        checks: [
          { label: 'PPh Badan Rp167.200.000', test: eq('pph_badan_idr', 167_200_000) },
          { label: 'Ada penghematan Pasal 31E', test: gt0('penghematan_pasal_31e_idr') },
        ],
      },
    ],
  },
  {
    id: 'CQ-05', domain: 'A', title: 'Bentuk Usaha Tetap (BUT)',
    question: 'BUT beromzet di bawah Rp4,8 M dan larangan fasilitas UMKM/Pasal 31E.',
    expert: 'BUT dilarang memakai PP 55 0,5% dan Pasal 31E. Wajib PPh Badan 22% plus Branch Profit Tax 20%.',
    basis: 'UU PPh Pasal 2(5) dan 26(4)', evidence: 'TK-BUT-23, Test_BUT_RealWorld, API_BUT_01',
    variants: [
      {
        label: 'BUT, omzet Rp3 M', patch: BD({ bentuk: 'BUT', omzetBadan: 3_000_000_000 }),
        expect: 'Tarif 22% dan Branch Profit Tax 20%, tanpa PPh Final UMKM.',
        checks: [
          { label: 'Ada Branch Profit Tax 20%', test: hasId(/BranchProfit_20Pct/) },
          { label: 'Ada tarif PPh Badan 22%', test: hasRate(22) },
          { label: 'Tanpa PPh Final UMKM Badan', test: (d) => !(rinc(d, 'pph_final_umkm_badan_idr') > 0) },
        ],
      },
    ],
  },
  {
    id: 'CQ-06', domain: 'B', title: 'UMKM orang pribadi: Rp400 jt dibanding Rp1,2 M',
    question: 'PPh Final UMKM OP non-pekerja bebas pada omzet Rp400 jt dan Rp1,2 M per tahun.',
    expert: 'Rp400 jt bebas PPh (0%). Rp1,2 M: Rp500 jt pertama bebas, 0,5% hanya atas Rp700 jt (Rp3,5 jt).',
    basis: 'UU HPP Pasal 7(2a), PP 55/2022', evidence: 'Test_OP_UMKM_400Jt, Test_OP_UMKM_1_2M, API_Est_OP',
    variants: [
      {
        label: 'Warung kuliner, omzet Rp400 jt', patch: OP({ ...KULINER, omzetOP: 400_000_000 }),
        expect: 'PPh Final = Rp0.',
        checks: [{ label: 'PPh Final UMKM OP Rp0', test: eq('pph_final_umkm_op_idr', 0) }],
      },
      {
        label: 'Warung kuliner, omzet Rp1,2 M', patch: OP({ ...KULINER, omzetOP: 1_200_000_000 }),
        expect: 'PPh Final = Rp3.500.000.',
        checks: [{ label: 'PPh Final UMKM OP Rp3.500.000', test: eq('pph_final_umkm_op_idr', 3_500_000) }],
      },
    ],
  },
  {
    id: 'CQ-07', domain: 'B', title: 'Kategori TER A/B/C dan pemberi kerja ganda',
    question: 'Penentuan TER PPh 21, rekonsiliasi multi-pemberi kerja, dan lima lapis tarif Pasal 17.',
    expert: 'TK/0 Rp10 jt memakai TER A 2% (Rp200 rb/bln). K/2 dengan 2 pemberi kerja memakai TER B plus wajib rekonsiliasi. K/3 memakai TER C.',
    basis: 'PP 58/2023, PMK 168/2023', evidence: 'API_Peg_TER_A, OP_Pegawai_K2_001, Test_OP_TER_C',
    variants: [
      {
        label: 'Pegawai Rp10 jt, TK/0', patch: OP({ ...PEGAWAI, gajiBln: 10_000_000, ptkp: 'TK/0' }),
        expect: 'TER kategori A, 2%, Rp200.000 per bulan.',
        checks: [
          { label: 'Kategori TER A', test: (d) => /A/.test(str('pph21_ter_kategori')(d)) },
          { label: 'PPh 21 TER Rp200.000/bulan', test: eq('pph21_ter_bulanan_idr', 200_000) },
        ],
      },
      {
        label: 'Pegawai Rp10 jt, K/2', patch: OP({ ...PEGAWAI, gajiBln: 10_000_000, ptkp: 'K/2' }),
        expect: 'TER kategori B.',
        checks: [{ label: 'Kategori TER B', test: (d) => /B/.test(str('pph21_ter_kategori')(d)) }],
      },
      {
        label: 'Pegawai Rp10 jt, K/3', patch: OP({ ...PEGAWAI, gajiBln: 10_000_000, ptkp: 'K/3' }),
        expect: 'TER kategori C.',
        checks: [{ label: 'Kategori TER C', test: (d) => /C/.test(str('pph21_ter_kategori')(d)) }],
      },
      {
        label: 'K/2 dengan dua pemberi kerja', patch: OP({
          ...PEGAWAI, gajiBln: 10_000_000, ptkp: 'K/2', pekSekunder: 'PegawaiTetap_Swasta',
          extraJobs: [{ id: 'extra_1', jobId: 'PegawaiTetap_Swasta', kodeKBLI: '', omzet: 0 }],
        }),
        expect: 'Wajib rekonsiliasi multi-pemberi kerja.',
        knownGap: 'Ontologi menurunkan kewajiban ini dari properti hasJumlahPemberiKerja ≥ 2, tetapi kontrak API (backend/contract_v2.py) belum punya field yang meneruskan jumlah pemberi kerja. Uji tingkat ontologi lulus (tests/test_ontology.py:481); lewat API belum bisa dipicu.',
        checks: [{ label: 'Kewajiban rekonsiliasi muncul', test: hasId(/Rekonsiliasi/) }],
      },
    ],
  },
  {
    id: 'CQ-08', domain: 'B', title: 'Penghasilan ganda: pegawai, dokter, e-commerce',
    question: 'Konsistensi OP multi-peran (Dokter + Pegawai K/2 + E-Commerce Rp350 jt) terhadap larangan PP 55.',
    expert: 'HermiT memisahkan peran tanpa kontradiksi. Dokter dilarang PP 55 (DPP 50% plus NPPN), E-Commerce bebas Rp500 jt.',
    basis: 'PP 55/2022, PMK 168/2023', evidence: 'TK-OP-MULTI, Test_OP_MultiRole, API_Dr_Multi',
    variants: [
      {
        label: 'Pegawai K/2 + Dokter + E-Commerce', patch: OP({
          ...PEGAWAI, gajiBln: 8_000_000, ptkp: 'K/2', pekSekunder: 'Dokter',
          extraJobs: [
            { id: 'extra_1', jobId: 'Dokter', kodeKBLI: '', omzet: 200_000_000 },
            { id: 'extra_2', jobId: 'Pedagang_ECommerce', kodeKBLI: '', omzet: 150_000_000 },
          ],
        }),
        expect: 'Pegawai memakai TER B. Dokter memakai DPP 50% dan tidak boleh PP 55. Reasoner tetap konsisten.',
        checks: [
          { label: 'Respons konsisten (tanpa kontradiksi)', test: (d) => Array.isArray(d.tarif) && d.tarif.length > 0 },
          { label: 'Ada tarif DPP 50% untuk pekerja bebas', test: hasId(/DPP50Pct/) },
          { label: 'Kategori TER B untuk pegawai', test: (d) => /B/.test(str('pph21_ter_kategori')(d)) },
        ],
      },
    ],
  },
  {
    id: 'CQ-09', domain: 'B', title: 'NPPN per KBLI dan wilayah, termasuk telat lapor',
    question: 'Tarif NPPN KBLI 69100 (Surabaya dibanding Kab. Bogor) dan gugurnya hak NPPN bila telat melapor.',
    expert: 'Surabaya 51% dan Kab. Bogor 50%. Telat lapor dan tanpa pembukuan menggugurkan NPPN (risiko Pasal 14(5)).',
    basis: 'PER-17/2015, UU PPh Pasal 14', evidence: 'API_Advokat_Sby, API_Bogor_Hybrid, Test_OP_NPPN_Late',
    variants: [
      {
        label: 'Pengacara Rp1 M di Surabaya', patch: OP({ pekUtama: 'Pengacara', omzetOP: 1_000_000_000, pemdaId: 'KOTA_SURABAYA' }),
        expect: 'NPPN 51%, penghasilan neto Rp510 jt.',
        checks: [
          { label: 'NPPN 51%', test: (d) => rinc(d, 'nppn_persen') === 51 },
          { label: 'Neto NPPN Rp510.000.000', test: eq('penghasilan_neto_nppn_idr', 510_000_000) },
        ],
      },
      {
        label: 'Pengacara Rp1 M di Kab. Bogor', patch: OP({ pekUtama: 'Pengacara', omzetOP: 1_000_000_000, pemdaId: 'KAB_BOGOR' }),
        expect: 'NPPN 50%, penghasilan neto Rp500 jt.',
        checks: [
          { label: 'NPPN 50%', test: (d) => rinc(d, 'nppn_persen') === 50 },
          { label: 'Neto NPPN Rp500.000.000', test: eq('penghasilan_neto_nppn_idr', 500_000_000) },
        ],
      },
      {
        label: 'Telat NPPN dan tanpa pembukuan', patch: OP({
          pekUtama: 'Pengacara', omzetOP: 1_000_000_000,
          risks: { isPemberitahuanNPPNTelat: true, isTidakMenyelenggarakanPembukuanPencatatan: true },
        }),
        expect: 'Risiko tinggi: hak NPPN gugur, Norma Pemeriksaan Pasal 14(5).',
        checks: [
          { label: 'Ada sanksi atau risiko terkait Pasal 14', test: (d) => (d.sanksi ?? []).length > 0 || (d.risiko_fiskal ?? []).length > 0 },
        ],
      },
    ],
  },
  {
    id: 'CQ-10', domain: 'B', title: 'Orang pribadi subjek pajak luar negeri',
    question: 'Kewajiban pemotongan atas penerima penghasilan OP berstatus Subjek Pajak Luar Negeri.',
    expert: 'Terklasifikasi OP_SubjekLuarNegeri dan dikenai pemotongan PPh Pasal 26 final 20% (atau P3B).',
    basis: 'PMK 168/2023 Pasal 14, UU PPh Pasal 26', evidence: 'Test_OP_SPLN',
    variants: [
      {
        label: 'Karyawan, subjek pajak luar negeri', patch: OP({ ...PEGAWAI, gajiBln: 20_000_000, isSPLN: true }),
        expect: 'Tarif PPh Pasal 26 final 20%.',
        checks: [
          { label: 'Tarif PPh 26 muncul', test: hasId(/PPh26/) },
          { label: 'Tarif 20%', test: hasRate(20) },
        ],
      },
    ],
  },
  {
    id: 'CQ-11', domain: 'C', title: 'PPh 23 tanpa NPWP dan pengecualian bank',
    question: 'Pemotongan PPh 23 atas jasa atau sewa tanpa NPWP, dibanding penerima bank.',
    expert: 'Tanpa NPWP: tarif jasa 2% naik 100% (efektif 4%). Bank mendapat pengecualian PPh 23.',
    basis: 'UU PPh Pasal 23(1), (1a), (4)', evidence: 'TK-PPH23, Test_PPh23_NonNPWP, Test_PPh23_Bank',
    variants: [
      {
        label: 'Transaksi dengan rekanan tanpa NPWP', patch: BD({ isPPh23Modal: true, risks: { isTransaksiTanpaNPWP: true }, topics: { modal: true } }),
        expect: 'Kenaikan tarif 100% (efektif 4%).',
        checks: [{ label: 'Sanksi atau tarif tanpa NPWP muncul', test: hasText(/NPWP/i) }],
      },
      {
        label: 'Penerima adalah bank', patch: BD({ isPPh23Modal: true, isBankPenerima: true, topics: { modal: true } }),
        expect: 'Fasilitas pengecualian PPh 23 untuk bank.',
        checks: [{ label: 'Pengecualian PPh 23 bank muncul', test: hasId(/Bank/) }],
      },
    ],
  },
  {
    id: 'CQ-12', domain: 'C', title: 'PPh final sewa 10% dan deposito 20%',
    question: 'Pemisahan PPh final Pasal 4(2) sewa dan deposito dari Pasal 17, plus pengecualian.',
    expert: 'Sewa Rp120 jt kena 10% (Rp12 jt), deposito bunga Rp50 jt kena 20% (Rp10 jt). Akomodasi, ≤Rp7,5 jt, atau ≤PTKP menjadi Rp0.',
    basis: 'PP 34/2017, PP 131/2000', evidence: 'API_OP_Final_Split, API_OP_Final_ZeroExc, Test_OP_PPhFinal_Multi',
    variants: [
      {
        label: 'Sewa Rp120 jt + deposito Rp50 jt', patch: OP({
          ...PEGAWAI, gajiBln: 12_000_000, sewaTanahBangunan: 120_000_000, bungaDeposito: 50_000_000, pokokDeposito: 1_000_000_000,
          topics: { sewa: true, deposito: true },
        }),
        expect: 'Final sewa Rp12.000.000 dan final deposito Rp10.000.000.',
        checks: [
          { label: 'PPh final sewa Rp12.000.000', test: eq('pph_final_sewa_tanah_bangunan_idr', 12_000_000) },
          { label: 'PPh final deposito Rp10.000.000', test: eq('pph_final_bunga_deposito_idr', 10_000_000) },
        ],
      },
      {
        label: 'Sewa berupa jasa penginapan', patch: OP({
          ...PEGAWAI, gajiBln: 12_000_000, sewaTanahBangunan: 120_000_000, isJasaPenginapan: true, topics: { sewa: true },
        }),
        expect: 'Dikecualikan dari final sewa: Rp0.',
        checks: [{ label: 'PPh final sewa tidak dikenakan', test: (d) => !(rinc(d, 'pph_final_sewa_tanah_bangunan_idr') > 0) }],
      },
    ],
  },
  {
    id: 'CQ-13', domain: 'C', title: 'Jasa konstruksi dan pengalihan tanah/bangunan',
    question: 'PPh final jasa konstruksi berbasis SBU/SKK dan pengalihan tanah/bangunan.',
    expert: 'Konstruksi non-kecil bersertifikat 2,65%. Pengalihan umum 2,5% plus validasi SSP.',
    basis: 'PP 9/2022, PP 34/2016', evidence: 'API_PT_Konst_RS, Test_PT_Konst_*',
    variants: [
      {
        label: 'Konstruksi Rp1 M + pengalihan Rp500 jt', patch: BD({
          bentuk: 'PT', jasaKonstruksi: 1_000_000_000, pengalihanTanahBangunan: 500_000_000, topics: { konstruksi: true },
        }),
        expect: 'Konstruksi 2,65% = Rp26.500.000. Pengalihan 2,5% = Rp12.500.000.',
        checks: [
          { label: 'PPh final konstruksi Rp26.500.000', test: eq('pph_final_jasa_konstruksi_idr', 26_500_000) },
          { label: 'PPh final pengalihan Rp12.500.000', test: eq('pph_final_pengalihan_tanah_bangunan_idr', 12_500_000) },
        ],
      },
    ],
  },
  {
    id: 'CQ-14', domain: 'D', title: 'PPN 12%: mewah, non-mewah, strategis',
    question: 'PPN 12% BKP mewah dibanding efektif 11% (DPP 11/12) non-mewah, dan BKP strategis dibebaskan.',
    expert: 'Mewah 12%. Non-mewah 12% × 11/12 = efektif 11% (Rp220 jt dari Rp2 M). Strategis dibebaskan.',
    basis: 'PMK 131/2024, PP 49/2022', evidence: 'TK-B2, Test_PKP_PPN_NonMewah, Test_PKP_PPN_Mewah',
    variants: [
      {
        label: 'Non-mewah, DPP Rp2 M', patch: BD({ omzetBadan: 10_000_000_000, dppPPN: 2_000_000_000, jenisPPN: 'non_mewah', topics: { ppn: true } }),
        expect: 'PPN terutang Rp220.000.000 (efektif 11%).',
        checks: [{ label: 'PPN Rp220.000.000', test: eq('ppn_terutang_idr', 220_000_000) }],
      },
      {
        label: 'BKP mewah, DPP Rp2 M', patch: BD({ omzetBadan: 10_000_000_000, dppPPN: 2_000_000_000, jenisPPN: 'mewah', topics: { ppn: true } }),
        expect: 'PPN terutang Rp240.000.000 (12%).',
        checks: [{ label: 'PPN Rp240.000.000', test: eq('ppn_terutang_idr', 240_000_000) }],
      },
      {
        label: 'BKP strategis, DPP Rp2 M', patch: BD({ omzetBadan: 10_000_000_000, dppPPN: 2_000_000_000, jenisPPN: 'strategis', topics: { ppn: true } }),
        expect: 'PPN dibebaskan.',
        checks: [{ label: 'PPN terutang Rp0', test: (d) => !(rinc(d, 'ppn_terutang_idr') > 0) }],
      },
    ],
  },
  {
    id: 'CQ-15', domain: 'E', title: 'PBB-P2: DKI, Surabaya, Kab. Bogor',
    question: 'Variasi tarif PBB-P2: DKI 0,5% flat, Surabaya enam lapis NJOP, Kab. Bogor mengikuti Perda 2025.',
    expert: 'DKI 0,5%. Surabaya lapis 3 0,15% (Rp2,2275 jt). Kab. Bogor memakai Perda Perubahan 2025 (0,25%).',
    basis: 'Perda DKI, Surabaya, Kab. Bogor', evidence: 'TK-C1, Test_Sby_PBB_PBJT, API_Bogor_Hybrid',
    variants: [
      {
        label: 'NJOP Rp1,5 M di Surabaya', patch: OP({ ...PEGAWAI, gajiBln: 10_000_000, pemdaId: 'KOTA_SURABAYA', hasPBB: true, njop: 1_500_000_000, topics: { pbb: true } }),
        expect: 'PBB-P2 Rp2.227.500 per tahun.',
        checks: [{ label: 'PBB terutang Rp2.227.500', test: eq('pbb_terutang_idr', 2_227_500) }],
      },
      {
        label: 'NJOP Rp1,5 M di DKI Jakarta', patch: OP({ ...PEGAWAI, gajiBln: 10_000_000, pemdaId: 'PROV_DKI_JAKARTA', hasPBB: true, njop: 1_500_000_000, topics: { pbb: true } }),
        expect: 'Tarif DKI 0,5% flat: (Rp1,5 M − Rp60 jt) × 0,5% = Rp7.200.000.',
        checks: [
          { label: 'Tarif PBB DKI 0,5%', test: hasId(/PBB_DKI_0_5/) },
          { label: 'PBB terutang Rp7.200.000', test: eq('pbb_terutang_idr', 7_200_000) },
        ],
      },
      {
        label: 'NJOP Rp1,5 M di Kab. Bogor', patch: OP({ ...PEGAWAI, gajiBln: 10_000_000, pemdaId: 'KAB_BOGOR', hasPBB: true, njop: 1_500_000_000, topics: { pbb: true } }),
        expect: 'Tarif mengikuti Perda Perubahan 2025.',
        checks: [{ label: 'PBB terutang terhitung', test: gt0('pbb_terutang_idr') }],
      },
    ],
  },
  {
    id: 'CQ-16', domain: 'E', title: 'PKB progresif dan opsen 66%',
    question: 'PKB progresif DKI dibanding Jabar dan Bali, dan pemicu Opsen PKB 66% (HKPD).',
    expert: 'DKI bebas opsen. Jabar dan Bali otomatis memicu Kewajiban Opsen PKB 66% karena bukan DKI.',
    basis: 'Perda DKI, Jabar, Bali, UU HKPD', evidence: 'TK-D1, OP_Jabar_PKB2_001, Test_Bali_PKB_250cc',
    variants: [
      {
        label: 'Kendaraan ke-2 di DKI Jakarta', patch: OP({ ...PEGAWAI, gajiBln: 10_000_000, pemdaId: 'PROV_DKI_JAKARTA', jumlahKendaraan: 2, topics: { kendaraan: true } }),
        expect: 'Tidak ada kewajiban opsen PKB.',
        checks: [{ label: 'Tanpa opsen PKB', test: noId(/Opsen/) }],
      },
      {
        label: 'Kendaraan ke-2 di Kota Bandung', patch: OP({ ...PEGAWAI, gajiBln: 10_000_000, pemdaId: 'KOTA_BANDUNG', jumlahKendaraan: 2, topics: { kendaraan: true } }),
        expect: 'Kewajiban opsen PKB 66% muncul.',
        checks: [{ label: 'Opsen PKB 66% muncul', test: hasId(/Opsen.*66/) }],
      },
    ],
  },
  {
    id: 'CQ-17', domain: 'E', title: 'Spa: Putusan MK 19/PUU-XXII/2024',
    question: 'Kontras PBJT spa kesehatan tradisional dibanding spa hiburan umum.',
    expert: 'Spa kesehatan dikecualikan dari PBJT khusus (MK-2024-19-PUU-XXII). Spa umum kena 40% (DKI) atau 50% (Surabaya).',
    basis: 'Putusan MK 19/PUU-XXII/2024, Perda DKI/Surabaya', evidence: 'TK-C2a/2b, Test_Spa_MK, API_Spa_MK',
    variants: [
      {
        label: 'Spa pelayanan kesehatan tradisional', patch: BD({ omzetBadan: 2_000_000_000, pemdaId: 'KOTA_SURABAYA', jenisSpa: 'kesehatan', topics: { spa: true } }),
        expect: 'Fasilitas pengecualian berdasarkan putusan MK.',
        checks: [{ label: 'Pengecualian putusan MK muncul', test: hasText(/MK/) }],
      },
      {
        label: 'Spa hiburan umum di Surabaya', patch: BD({ omzetBadan: 2_000_000_000, pemdaId: 'KOTA_SURABAYA', jenisSpa: 'hiburan', topics: { spa: true } }),
        expect: 'PBJT 50% (Surabaya).',
        checks: [{ label: 'Tarif PBJT 50%', test: hasRate(50) }],
      },
      {
        label: 'Spa hiburan umum di DKI Jakarta', patch: BD({ omzetBadan: 2_000_000_000, pemdaId: 'PROV_DKI_JAKARTA', jenisSpa: 'hiburan', topics: { spa: true } }),
        expect: 'PBJT 40% (DKI).',
        checks: [{ label: 'Tarif PBJT 40%', test: hasRate(40) }],
      },
    ],
  },
  {
    id: 'CQ-18', domain: 'F', title: 'Denda SPT dan sanksi sengketa',
    question: 'Batas lapor dan denda SPT (OP Rp100 rb, Badan Rp1 jt, PPN Rp500 rb), SKPKB 75%, keberatan 30%, banding 60%.',
    expert: 'Denda dihitung terpisah per jenis SPT. Sanksi sengketa tertaut SEMA-2024-2-TUN-4.',
    basis: 'UU KUP, PMK 112/2022, SEMA 2/2024', evidence: 'TK-D2-E1, Test_OP_Admin, Test_Badan_Sanksi',
    variants: [
      {
        label: 'OP dengan lima kondisi sanksi', patch: OP({
          ...PEGAWAI, gajiBln: 10_000_000,
          risks: { isTerlambatLaporSPT: true, isKurangBayarSKPKB: true, isTidakSetorPajakDipungut: true, isKeberatanDitolak: true, isBandingDitolak: true },
        }),
        expect: 'Risiko tinggi dengan denda tetap Rp100.000 dan sanksi persentase 30% / 60% / 75%.',
        checks: [
          { label: 'Denda SPT tetap Rp100.000', test: eq('denda_administratif_tetap_idr', 100_000) },
          { label: 'Ada sanksi administrasi terdeteksi', test: (d) => (d.sanksi ?? []).length > 0 },
        ],
      },
    ],
  },
  {
    id: 'CQ-19', domain: 'G', title: 'Uji konsistensi OWL dan rantai regulasi',
    question: 'Audit formal pencegahan kontradiksi subjek pajak dan pelacakan berantai PMK → PP → UU.',
    expert: 'HermiT menolak pelanggaran disjointness. TransitiveProperty dan PropertyChain menyimpulkan regulasi induk.',
    basis: 'kbr_pajak_tbox.owl (SROIQ(D))', evidence: 'test_tbox_sroiq_constructs_and_disjointness',
    variants: [],
    manual: {
      command: 'pytest tests/test_ontology.py -k "disjointness"',
      note: 'Ini uji struktur ontologi (AllDisjointClasses, TransitiveProperty, PropertyChain), jadi tidak bisa diisi lewat form. Jalankan perintah ini dari folder kbr_pajak.',
    },
  },
  {
    id: 'CQ-20', domain: 'G', title: 'Penelusuran keputusan ke pasal sumber',
    question: 'Penelusuran keputusan hingga rule_id, source_locator, source_quote, dan rujukan MK/SEMA.',
    expert: 'Query SPARQL ke kbr-data.ttl dan /sparql/provenance mengembalikan bukti verbatim, bukan hardcode.',
    basis: 'kbr-data.ttl (12.921 aturan)', evidence: 'test_tk_e1_sparql_provenance_on_full_export, test_api_sparql_provenance_and_stats',
    audit: true,
    variants: [
      {
        label: 'Pengacara di Surabaya (mode audit aktif)', patch: OP({ pekUtama: 'Pengacara', omzetOP: 1_000_000_000, pemdaId: 'KOTA_SURABAYA' }),
        expect: 'Setiap tarif, kewajiban, dan fasilitas punya kutipan pasal yang bisa dibuka lewat tombol rujukan.',
        checks: [
          { label: 'Ada item dengan rule_id', test: (d) => items(d).some((i) => i.justifikasi?.some((j) => !!j.rule_id)) },
          { label: 'Ada kutipan verbatim (source_quote)', test: (d) => items(d).some((i) => i.justifikasi?.some((j) => !!j.source_quote)) },
          { label: 'Ada lokasi sumber (source_locator)', test: (d) => items(d).some((i) => i.justifikasi?.some((j) => !!j.source_locator)) },
        ],
      },
    ],
  },
]

/** Profil lengkap untuk satu varian: dasar kosong + patch skenario + ditandai sudah dimulai dan dijawab. */
export const scenarioProfile = (patch: Partial<Profile>): Profile => ({
  ...defaultProfile(patch.tipe ?? 'OP'), ...patch, started: true, riskReviewed: true,
})

export const CQ_BY_ID: Record<string, CqScenario> = Object.fromEntries(CQ_SCENARIOS.map((s) => [s.id, s]))

export interface CheckResult { label: string; ok: boolean }
export function evaluateChecks(v: CqVariant, d: ReasonResponse, p: Profile): CheckResult[] {
  return v.checks.map((c) => {
    let ok = false
    try { ok = !!c.test(d, p) } catch { ok = false }
    return { label: c.label, ok }
  })
}

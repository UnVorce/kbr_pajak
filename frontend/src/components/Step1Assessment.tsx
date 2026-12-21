import { useMemo, useState } from 'react'
import type { InferredConceptItem } from '../api/types'
import { JOB_BY_ID, ONTOLOGY_JOBS, RISKS, ZONE_LABEL, type JobCategory } from '../lib/data'
import { ALL_KBLI } from '../lib/kbliData'
import { ALL_PEMDA } from '../lib/pemdaData'
import { getActiveExtraJobs, isRiskApplicable, normalizeJobId, ptkpNominal, rp, type Bentuk, type ExtraJobItem, type Profile, type SkemaPilihan } from '../lib/tax'
import { useApp } from '../state'
import { tingkatLabel, tingkatTone } from '../lib/format'
import { StepFooter } from './Layout'
import {
  Btn, Callout, Card, Check, Code, Field, MoneyField, PercentField, Pill,
  SearchSelect, Seg, SectionHeading, Select, StepTitle, cn, type SearchOption,
} from './ui'

const PTKP_CODES = ['TK/0', 'TK/1', 'TK/2', 'TK/3', 'K/0', 'K/1', 'K/2', 'K/3', 'K/I/0', 'K/I/1', 'K/I/2', 'K/I/3']

function ptkpLabel(code: string): string {
  const parts = code.split('/')
  const dep = Number(parts[parts.length - 1] || 0)
  const depText = dep === 0 ? 'tanpa tanggungan' : `${dep} tanggungan`
  if (parts[0] === 'TK') return `${code} – Tidak Kawin, ${depText}`
  if (parts[1] === 'I') return `${code} – Kawin, penghasilan istri digabung, ${depText}`
  return `${code} – Kawin, ${depText}`
}


const TINGKAT_GROUP: Record<string, string> = {
  PROV: 'Pemerintah Provinsi',
  KOTA: 'Pemerintah Kota',
  KAB: 'Pemerintah Kabupaten',
}

const JOB_SUB_DESC: Record<JobCategory, string> = {
  PekerjaanPegawaiTetap: 'Dipotong PPh 21 TER bulanan oleh pemberi kerja (Bukti Potong 1721-A1)',
  PekerjaanPegawaiTidakTetap: 'Pemotongan PPh 21 pegawai tidak tetap / upah harian',
  PekerjaanPesertaKegiatan: 'Pemotongan PPh 21 atas honorarium atau hadiah kegiatan',
  PekerjaanBebas: 'Menggunakan Norma Penghitungan (NPPN PER-17/2015) atau Pembukuan',
  UsahaDagangJasa: 'Dapat menggunakan PPh Final UMKM 0,5% (PP 55/2022) atau Norma NPPN',
}

const JOB_BADGE: Record<JobCategory, string> = {
  PekerjaanPegawaiTetap: 'Pegawai Tetap',
  PekerjaanPegawaiTidakTetap: 'Pegawai Lepas',
  PekerjaanPesertaKegiatan: 'Peserta Kegiatan',
  PekerjaanBebas: 'Pekerjaan Bebas',
  UsahaDagangJasa: 'Usaha / UMKM',
}

export function Step1Assessment() {
  const {
    profile: S, patch, pemda, activeKbli, normaFromKbli, schemes: s, assessment: a,
    reasoning, cite, setStep,
  } = useApp()

  const [showPPh23, setShowPPh23] = useState(!!(S.isPPh23Modal || S.isBankPenerima))
  const [showSewa, setShowSewa] = useState(!!S.sewaTanahBangunan)
  const [showDeposito, setShowDeposito] = useState(!!S.bungaDeposito)
  const [showKonst, setShowKonst] = useState(!!(S.jasaKonstruksi || S.pengalihanTanahBangunan))
  const [showPPN, setShowPPN] = useState(!!(S.dppPPN || (S.jenisPPN && S.jenisPPN !== 'none')))
  const [showPKB, setShowPKB] = useState(!!S.jumlahKendaraan)
  const [showSpa, setShowSpa] = useState(!!(S.jenisSpa && S.jenisSpa !== 'none'))

  // 1. Opsi Pemda yang berwenang memungut PBB-P2 & memiliki Zona NPPN tunggal (DKI Jakarta + Kab/Kota)
  const pemdaOptions = useMemo<SearchOption[]>(
    () => ALL_PEMDA
      .filter((p) => p.id === 'PROV_DKI_JAKARTA' || p.tingkat !== 'PROV')
      .map((p) => ({
        value: p.id,
        label: p.nama,
        sub: `${ZONE_LABEL[p.zona] ?? p.zona} · PBB-P2 ${p.pbbTarif}% · NJOPTKP ${rp(p.njoptkp)}`,
        group: TINGKAT_GROUP[p.tingkat] ?? 'Pemerintah Daerah',
        badge: p.tingkat,
      })),
    [],
  )

  // 2. Opsi Pekerjaan Utama (memisahkan badge Aparatur / Pejabat dari Pegawai Tetap)
  const primaryJobOptions = useMemo<SearchOption[]>(
    () => ONTOLOGY_JOBS.map((j) => ({
      value: j.id,
      label: j.label,
      sub: j.id === 'PNS_TNI_Polri_Pejabat'
        ? 'Pemotongan PPh 21 mengikuti ketentuan bendahara / instansi pemerintah'
        : JOB_SUB_DESC[j.kategori],
      group: j.groupLabel,
      badge: j.id === 'PNS_TNI_Polri_Pejabat' ? 'Aparatur / Pejabat' : JOB_BADGE[j.kategori],
    })),
    [],
  )

  const secondaryJobOptions = useMemo<SearchOption[]>(
    () => [
      {
        value: 'none',
        label: 'Tidak Ada (Hanya Pekerjaan Utama)',
        sub: 'Hanya memiliki satu sumber penghasilan dari pekerjaan utama',
        group: 'Status Pekerjaan Sekunder',
      },
      ...primaryJobOptions,
    ],
    [primaryJobOptions],
  )

  // 3. Opsi Spesifikasi Profesi / Bidang Usaha:
  //    - Untuk Orang Pribadi: HANYA menampilkan sub-spesifikasi yang berada di bawah profesi yang dipilih!
  //    - Untuk Badan Usaha: menampilkan seluruh bidang usaha KBLI.
  const kbliOptions = useMemo<SearchOption[]>(() => {
    const nppnOf = (k: { p1: number; p2: number; p3: number }) =>
      pemda.zona === '10_IbuKota_Provinsi' ? k.p1 : pemda.zona === 'IbuKota_Provinsi_Lain' ? k.p2 : k.p3

    if (S.tipe === 'OP') {
      // Ambil pekerjaan non-pegawai yang sedang aktif (prioritaskan sekunder bila utama pegawai)
      const j1 = JOB_BY_ID[S.pekUtama]
      const j2 = S.pekSekunder !== 'none' ? JOB_BY_ID[S.pekSekunder] : undefined
      const activeProfJobs = [j1, j2].filter(
        (j): j is NonNullable<typeof j> =>
          !!j && (j.kategori === 'PekerjaanBebas' || j.kategori === 'UsahaDagangJasa'),
      )
      const activeIds = new Set(activeProfJobs.map((j) => j.id))
      const mainProf = activeProfJobs[activeProfJobs.length - 1] ?? j1

      const subset = ALL_KBLI.filter((k) => k.jobs?.some((jid) => activeIds.has(jid)))
      const autoOption: SearchOption = {
        value: '',
        label: mainProf ? `Standar ${mainProf.label}` : 'Otomatis Sesuai Pekerjaan',
        sub: activeKbli
          ? `${activeKbli.nama} (Norma ${normaFromKbli}%)`
          : 'Menggunakan persentase norma standar sesuai zona wilayah',
        group: mainProf ? `Spesifikasi ${mainProf.label}` : 'Spesifikasi Profesi',
        badge: normaFromKbli !== null ? `NPPN ${normaFromKbli}%` : `NPPN ${s.normaPct}%`,
      }

      const items: SearchOption[] = subset.map((k) => {
        const matchedJob = activeProfJobs.find((j) => k.jobs?.includes(j.id)) ?? mainProf
        const pct = nppnOf(k)
        return {
          value: k.kode,
          label: `${k.kode} – ${k.nama}`,
          sub: `Norma Penghasilan Neto ${pct}%`,
          group: matchedJob ? `Spesifikasi ${matchedJob.label}` : 'Spesifikasi Profesi',
          badge: `NPPN ${pct}%`,
        }
      })

      return [autoOption, ...items]
    }

    // Untuk Badan Usaha
    const autoBadan: SearchOption = {
      value: '',
      label: 'Umum (Semua Bidang Usaha Badan)',
      sub: 'Perhitungan standar PPh Badan (Pasal 31E / Tarif Umum 22% / PP 55)',
      group: 'Standar Badan Usaha',
      badge: 'Standar',
    }
    const itemsBadan: SearchOption[] = ALL_KBLI.map((k) => ({
      value: k.kode,
      label: k.nama,
      sub: `Kode Klasifikasi ${k.kode}`,
      group: 'Klasifikasi Bidang Usaha',
      badge: k.kode,
    }))
    return [autoBadan, ...itemsBadan]
  }, [S.tipe, S.pekUtama, S.pekSekunder, pemda.zona, activeKbli, normaFromKbli, s.normaPct])

  const objekPemda = useMemo(
    () => (S.lokasiObjekPemdaId ? ALL_PEMDA.find((x) => x.id === S.lokasiObjekPemdaId) ?? pemda : pemda),
    [S.lokasiObjekPemdaId, pemda],
  )
  const r = reasoning.data?.estimasi_pajak?.rincian
  const terRateDisplay = r?.pph21_ter_persen ?? s.terRate
  const terMonthlyDisplay = r?.pph21_ter_bulanan_idr ?? s.terBulanan
  const pbbNeto = S.belumTahuNJOP ? 0 : Math.max(0, S.njop - objekPemda.njoptkp)
  const useBackendPbb = !S.lokasiObjekPemdaId || S.lokasiObjekPemdaId === S.pemdaId
  const pbbTerutang = (useBackendPbb ? r?.pbb_terutang_idr : undefined) ?? Math.round(pbbNeto * (objekPemda.pbbTarif / 100))

  const visibleRisks = RISKS.filter((x) => isRiskApplicable(x, S, s))
  const planItems = [
    ...a.fired.map((x) => ({ id: x.id, text: x.fix, urgent: true })),
    {
      id: 'arsip10',
      urgent: false,
      text: S.tipe === 'BADAN'
        ? 'Arsipkan seluruh bukti transaksi, mutasi bank, faktur pajak, bukti potong PPh 22/23/4(2), dan dokumen pembukuan minimal 10 tahun (UU KUP Ps. 28).'
        : S.pekUtama === 'PNS_TNI_Polri_Pejabat'
          ? 'Arsipkan seluruh bukti transaksi, mutasi bank, dan bukti potong 1721-A2 minimal 10 tahun (UU KUP Ps. 28).'
          : 'Arsipkan seluruh bukti transaksi, mutasi bank, dan bukti potong 1721-A1 minimal 10 tahun (UU KUP Ps. 28).',
    },
    { id: 'rekon_muka', urgent: false, text: 'Jadwalkan rekonsiliasi bulanan catatan omzet dengan mutasi rekening bank dan sistem Coretax.' },
  ]
  const completedPlan = planItems.filter((i) => S.plan[i.id]).length

  const entitasLabel = S.tipe === 'OP'
    ? `Orang Pribadi (${s.utamaLabel}${s.sekunderLabel ? ' + ' + s.sekunderLabel : ''})`
    : `Badan Usaha (${S.bentuk})`

  return (
    <section className="pb-16 pt-2 xl:pb-0">
      <StepTitle
        eyebrow="Langkah 1 dari 5 · Profil & Risiko"
        title="Kenali pajak dan risiko Anda"
        lead="Isi data di sebelah kiri. Hasilnya (estimasi pajak, tingkat risiko, dan tindakan yang disarankan) langsung diperbarui di sebelah kanan. Isian bertanda opsional boleh dilewati."
      />

      <div className="grid grid-cols-1 items-start gap-6 xl:grid-cols-[minmax(0,1.05fr)_minmax(0,1fr)]">
        {/* KOLOM KIRI: FORM */}
        <div className="space-y-5">
          <Card>
            <SectionHeading n={1} title="Profil Anda" desc="Siapa yang membayar pajak, dan di daerah mana." />

            <Field label="Bentuk Subjek Pajak">
              <Seg
                value={S.tipe}
                onChange={(tipe) => patch({ tipe, kodeKBLI: '' })}
                options={[
                  { value: 'OP', label: 'Orang Pribadi (OP)' },
                  { value: 'BADAN', label: 'Badan Usaha / PT / CV' },
                ]}
              />
            </Field>

            {/* WILAYAH PEMDA (390 PEMDA / 524 PERDA) */}
            <Field
              label="Wilayah Domisili / Tempat Tinggal Wajib Pajak"
              hint="Digunakan untuk menentukan Zona NPPN dan aturan pajak daerah domisili. Jika lokasi properti berbeda, Anda dapat memilihnya terpisah di bagian Properti (PBB-P2)."
              right={<span className="font-mono text-xs text-wine">390 Pemda · 524 Perda</span>}
            >
              <SearchSelect
                value={S.pemdaId}
                options={pemdaOptions}
                onChange={(pemdaId) => patch({ pemdaId })}
                placeholder="Pilih Provinsi / Kota / Kabupaten..."
                searchPlaceholder="Cari nama kota, kabupaten, atau provinsi (mis. Surabaya, Bandung, Sleman)..."
                maxVisible={150}
              />
              <div className="mt-2.5 rounded-[10px] border border-gold-border bg-gold-bg p-3 text-xs leading-relaxed text-ink">
                <b>{pemda.nama}</b> ({pemda.tingkat}) · <Pill tone="info">{ZONE_LABEL[pemda.zona] ?? pemda.zona}</Pill>
                <br />
                Tarif PBB-P2 Perda: <b>{pemda.pbbTarif}%</b> · NJOPTKP: <b>{rp(pemda.njoptkp)}</b> · Dasar: <Code>{pemda.perda}</Code>
              </div>
            </Field>

          </Card>

          <Card>
            <SectionHeading
              n={2}
              title={S.tipe === 'OP' ? 'Pekerjaan & Penghasilan' : 'Usaha & Omzet'}
              desc={S.tipe === 'OP' ? 'Sumber penghasilan Anda dalam setahun.' : 'Data usaha untuk menghitung pajak badan.'}
            />
            {/* KHUSUS ORANG PRIBADI */}
            {S.tipe === 'OP' ? (() => {
              const j1 = JOB_BY_ID[normalizeJobId(S.pekUtama)]
              const j1IsPegawai = j1 && (
                j1.kategori === 'PekerjaanPegawaiTetap' ||
                j1.kategori === 'PekerjaanPegawaiTidakTetap' ||
                j1.kategori === 'PekerjaanPesertaKegiatan'
              )
              const j1IsBizOrFree = j1 && (j1.kategori === 'PekerjaanBebas' || j1.kategori === 'UsahaDagangJasa')
              const extras = getActiveExtraJobs(S)
              const hasExtras = extras.length > 0

              const updateExtras = (next: ExtraJobItem[]) => {
                patch({
                  extraJobs: next,
                  pekSekunder: next[0]?.jobId ?? 'none',
                })
              }

              return (
                <div>
                  {/* 1. PEKERJAAN UTAMA + INPUT NOMINALNYA */}
                  <Field
                    label="Pekerjaan Utama"
                    hint={
                      j1?.id === 'PNS_TNI_Polri_Pejabat'
                        ? 'Mekanisme pemotongan PPh 21 mengikuti ketentuan bendahara / instansi pemerintah.'
                        : j1?.kategori === 'PekerjaanBebas'
                          ? 'Pekerjaan bebas tidak diperkenankan menggunakan tarif PPh Final 0,5% (PP 55/2022 Pasal 56 ayat (4)).'
                          : 'Pilih pekerjaan atau sumber penghasilan utama Anda.'
                    }
                  >
                    <SearchSelect
                      value={S.pekUtama}
                      options={primaryJobOptions}
                      onChange={(pekUtama) => patch({ pekUtama, kodeKBLI: '' })}
                      searchPlaceholder="Cari pekerjaan utama (mis. Pegawai, PNS, Dokter, Pengacara, Kuliner)..."
                    />
                  </Field>

                  {j1IsPegawai && (
                    <div className="mb-4 rounded-xl border border-line bg-[#faf8f9] p-3.5">
                      <MoneyField
                        id="gajiBln"
                        label="Penghasilan Bruto Gaji Bulanan (Rp)"
                        value={S.gajiBln}
                        onChange={(gajiBln) => patch({ gajiBln })}
                        min={0}
                        max={100_000_000}
                        step={250_000}
                        hints={['Rp3 jt', 'Rp8 jt', 'Rp25 jt', 'Rp100 jt']}
                        hint="Contoh: Rp 5.000.000 per bulan (Penghasilan Bruto sebelum potongan)."
                      />
                      <div className="rounded-[10px] border border-blue-border bg-blue-bg p-3 text-xs text-blue-text">
                        <div className="mb-1 flex items-center justify-between">
                          <b>Pemotongan PPh 21 TER (PP 58/2023): {s.terCat.replace('_', ' ')}</b>
                          <Pill tone="ok">{terRateDisplay}%</Pill>
                        </div>
                        <div>
                          Potongan Gaji Bulanan: <b>{rp(terMonthlyDisplay)} / bulan</b> (Total Setahun: <b>{rp(terMonthlyDisplay * 12)}</b>)
                        </div>
                        <small className="mt-1 block">
                          Sesuai status PTKP {S.ptkp}, {j1?.id === 'PNS_TNI_Polri_Pejabat'
                            ? 'bendahara instansi pemerintah memotong PPh 21 melalui bukti potong 1721-A2.'
                            : 'pemberi kerja memotong PPh 21 setiap bulan melalui bukti potong 1721-A1.'}
                        </small>
                      </div>
                      <div className="mt-3">
                        <MoneyField
                          id="kreditPajak1721A1"
                          label="Kredit Pajak PPh 21 Sudah Dipotong Setahun (Opsional)"
                          value={S.kreditPajak1721A1 ?? 0}
                          onChange={(kreditPajak1721A1) => patch({ kreditPajak1721A1 })}
                          min={0}
                          max={500_000_000}
                          step={500_000}
                          hints={['Rp0', 'Rp5 jt', 'Rp12 jt', 'Rp30 jt']}
                          hint="Isi total PPh 21 dari bukti potong 1721-A1/A2 untuk menghitung Kurang/Lebih Bayar SPT Tahunan (PPh 29)."
                        />
                      </div>
                    </div>
                  )}

                  {j1IsBizOrFree && (
                    <div className="mb-4 rounded-xl border border-line bg-[#faf8f9] p-3.5">
                      <Field
                        label="Spesifikasi Bidang Profesi / Usaha Utama (KLU)"
                        hint={
                          activeKbli
                            ? `Dipilih: ${activeKbli.kode} – ${activeKbli.nama} (Norma wilayah ${pemda.nama}: ${normaFromKbli}%).`
                            : 'Belum mengetahui kode KBLI/KLU? Cari berdasarkan nama kegiatan usaha Anda (mis. jualan makanan, toko pakaian, jasa desain, konsultan).'
                        }
                      >
                        <SearchSelect
                          value={S.kodeKBLI}
                          options={kbliOptions}
                          onChange={(kodeKBLI) => patch({ kodeKBLI })}
                          searchPlaceholder="Cari spesifikasi bidang..."
                          maxVisible={2000}
                        />
                      </Field>
                      <MoneyField
                        id="omzetOP"
                        label="Peredaran Bruto / Omzet Pekerjaan Utama Setahun (Rp)"
                        value={S.omzetOP}
                        onChange={(omzetOP) => patch({ omzetOP })}
                        min={0}
                        max={6_000_000_000}
                        step={5_000_000}
                        hints={['Rp10 jt', 'Rp100 jt', 'Rp4,8 M (Batas PKP)', 'Rp6 M']}
                        hint="Omzet adalah total pendapatan penjualan barang/jasa sebelum dikurangi biaya operasional (per tahun)."
                      />
                    </div>
                  )}

                  {/* 2. PENGHASILAN TAMBAHAN (REPEATABLE CARDS) */}
                  <div className="mb-4 rounded-xl border border-line bg-white p-3.5">
                    <Field
                      label="Apakah Anda memiliki penghasilan tambahan dari pekerjaan lain atau usaha?"
                    >
                      <Seg
                        value={hasExtras ? 'ya' : 'tidak'}
                        onChange={(val) => {
                          if (val === 'tidak') updateExtras([])
                          else if (!hasExtras) {
                            updateExtras([{ id: `extra_${Date.now()}`, jobId: 'Pedagang_Ritel_Grosir', kodeKBLI: '', omzet: 100_000_000 }])
                          }
                        }}
                        options={[
                          { value: 'tidak', label: 'Tidak' },
                          { value: 'ya', label: 'Ya, Ada Tambahan' },
                        ]}
                      />
                    </Field>

                    {hasExtras && (
                      <div className="mt-3 space-y-3">
                        {extras.map((item, idx) => {
                          const exJob = JOB_BY_ID[normalizeJobId(item.jobId)]
                          const exIsFree = exJob?.kategori === 'PekerjaanBebas'
                          const exIsBizOrFree = exJob && (exJob.kategori === 'PekerjaanBebas' || exJob.kategori === 'UsahaDagangJasa')
                          const exKbliMatched = ALL_KBLI.filter((k) => k.jobs?.includes(item.jobId))
                          const exKbliMatchedSet = new Set(exKbliMatched.map((k) => k.kode))
                          const exKbliOthers = ALL_KBLI.filter((k) => !exKbliMatchedSet.has(k.kode))
                          const toKbliOpt = (k: (typeof ALL_KBLI)[number], group: string): SearchOption => {
                            const pct = pemda.zona === '10_IbuKota_Provinsi' ? k.p1 : pemda.zona === 'IbuKota_Provinsi_Lain' ? k.p2 : k.p3
                            return {
                              value: k.kode,
                              label: `${k.kode} – ${k.nama}`,
                              sub: `Norma Penghasilan Neto ${pct}%`,
                              group,
                              badge: `NPPN ${pct}%`,
                            }
                          }
                          const exKbliOpts: SearchOption[] = [
                            {
                              value: '',
                              label: `Standar ${exJob?.label ?? 'Profesi'}`,
                              sub: 'Menggunakan tarif norma standar wilayah domisili',
                              group: 'Standar',
                              badge: 'Default',
                            },
                            ...exKbliMatched.map((k) => toKbliOpt(k, `Rekomendasi ${exJob?.label ?? 'Profesi'}`)),
                            ...exKbliOthers.map((k) => toKbliOpt(k, 'Semua KBLI / KLU (1.453 Bidang)')),
                          ]

                          return (
                            <div key={item.id} className="rounded-xl border border-line bg-[#faf8f9] p-3">
                              <div className="mb-2 flex items-center justify-between">
                                <span className="text-xs font-bold text-wine">Pekerjaan / Usaha Tambahan #{idx + 1}</span>
                                <button
                                  type="button"
                                  onClick={() => updateExtras(extras.filter((x) => x.id !== item.id))}
                                  className="cursor-pointer rounded border border-red-200 bg-red-50 px-2 py-0.5 text-xs font-semibold text-red-700 hover:bg-red-100"
                                >
                                  Hapus
                                </button>
                              </div>

                              <Field
                                label="Kategori & Jenis Pekerjaan"
                                hint={exIsFree ? 'Pekerjaan bebas tidak diperkenankan menggunakan PPh Final 0,5% (PP 55/2022 Ps. 56(4)).' : undefined}
                              >
                                <SearchSelect
                                  value={item.jobId}
                                  options={primaryJobOptions}
                                  onChange={(jobId) => updateExtras(extras.map((x) => (x.id === item.id ? { ...x, jobId, kodeKBLI: '' } : x)))}
                                  searchPlaceholder="Cari pekerjaan/usaha tambahan..."
                                />
                              </Field>

                              {exIsBizOrFree && (
                                <>
                                  <Field label="Spesifikasi Bidang / KLU">
                                    <SearchSelect
                                      value={item.kodeKBLI}
                                      options={exKbliOpts}
                                      onChange={(kodeKBLI) => updateExtras(extras.map((x) => (x.id === item.id ? { ...x, kodeKBLI } : x)))}
                                      searchPlaceholder="Cari KLU (mis. Warung Makan, Restoran, Kayu, Konsultan)..."
                                      maxVisible={2000}
                                    />
                                  </Field>
                                  <MoneyField
                                    id={`omzet_${item.id}`}
                                    label="Peredaran Bruto / Omzet Setahun (Rp)"
                                    value={item.omzet}
                                    onChange={(omzet) => updateExtras(extras.map((x) => (x.id === item.id ? { ...x, omzet } : x)))}
                                    min={0}
                                    max={6_000_000_000}
                                    step={5_000_000}
                                    hints={['Rp50 jt', 'Rp200 jt', 'Rp500 jt']}
                                  />
                                </>
                              )}
                            </div>
                          )
                        })}

                        <button
                          type="button"
                          onClick={() => updateExtras([...extras, { id: `extra_${Date.now()}`, jobId: 'Konsultan', kodeKBLI: '', omzet: 100_000_000 }])}
                          className="w-full cursor-pointer rounded-xl border border-dashed border-wine bg-[#faf4f7] py-2 text-xs font-bold text-wine hover:bg-[#f3e6ec]"
                        >
                          + Tambah Pekerjaan / Usaha Lain
                        </button>
                      </div>
                    )}
                  </div>

                  <Field
                    label="Status PTKP (Penghasilan Tidak Kena Pajak)"
                    htmlFor="selPtkp"
                    hint="PTKP adalah batas penghasilan tahunan yang tidak dikenai PPh sesuai kondisi keluarga Anda."
                  >
                    <Select id="selPtkp" value={S.ptkp} onChange={(e) => patch({ ptkp: e.target.value })}>
                      {PTKP_CODES.map((c) => <option key={c} value={c}>{ptkpLabel(c)} ({rp(ptkpNominal(c))})</option>)}
                    </Select>
                  </Field>

                  <Check
                    checked={!!S.isSPLN}
                    onChange={(isSPLN) => patch({ isSPLN })}
                    title="Subjek Pajak Luar Negeri (SPLN ≤ 183 hari)"
                    sub="Dikenai pemotongan PPh Pasal 26 Final 20% (CQ-10)."
                  />
                </div>
              )
            })() : (
              /* KHUSUS BADAN USAHA */
              <div>
                <Field label="Bentuk Badan Usaha" htmlFor="selBentuk">
                  <Select id="selBentuk" value={S.bentuk} onChange={(e) => patch({ bentuk: e.target.value as Bentuk })}>
                    <option value="CV">CV (Persekutuan Komanditer)</option>
                    <option value="Firma">Firma</option>
                    <option value="Koperasi">Koperasi</option>
                    <option value="PT">PT (Perseroan Terbatas Tertutup)</option>
                    <option value="PT_TBK">PT Terbuka (Tbk) - Saham Publik &ge; 40%</option>
                    <option value="PT_PERORANGAN">Perseroan Perorangan (Usaha Mikro Kecil)</option>
                    <option value="BUT">BUT (Bentuk Usaha Tetap)</option>
                  </Select>
                </Field>

                <Field
                  label="Bidang Usaha Badan"
                  hint="Pilih bidang usaha untuk evaluasi fasilitas Tax Allowance / Industri Pionir / Padat Karya."
                >
                  <SearchSelect
                    value={S.kodeKBLI}
                    options={kbliOptions}
                    onChange={(kodeKBLI) => patch({ kodeKBLI })}
                    searchPlaceholder="Cari bidang usaha badan (mis. Perdagangan, Konstruksi, Kuliner, Perangkat Lunak)..."
                    maxVisible={2000}
                  />
                </Field>

                <MoneyField
                  id="omzetBadan"
                  label="Omzet Bruto Setahun (Rp)"
                  value={S.omzetBadan}
                  onChange={(omzetBadan) => patch({ omzetBadan })}
                  min={0}
                  max={15_000_000_000}
                  step={25_000_000}
                  hints={['Rp50 jt', 'Rp1,2 M', 'Rp4,8 M (Batas PKP)', 'Rp15 M']}
                  hint="Ketik angka peredaran bruto tahunan secara bebas atau geser slider."
                />

                <PercentField
                  id="margin"
                  label="Perkiraan Margin Laba Bersih Komersial"
                  value={S.margin}
                  onChange={(margin) => patch({ margin })}
                  amountPreview={rp((S.omzetBadan * S.margin) / 100)}
                />

                <Field
                  label="Tahun Pemakaian PPh Final UMKM"
                  htmlFor="selMasa"
                  hint="Batas waktu: PT maks 3 tahun, CV/Firma/Koperasi maks 4 tahun (PP 55/2022 Ps. 59)."
                >
                  <Select id="selMasa" value={S.masaTahun} onChange={(e) => patch({ masaTahun: Number(e.target.value) })}>
                    <option value={1}>Tahun ke-1 (Aktif)</option>
                    <option value={2}>Tahun ke-2 (Aktif)</option>
                    <option value={3}>Tahun ke-3 (Batas akhir PT)</option>
                    <option value={4}>Tahun ke-4 (Batas akhir CV / Firma / Koperasi)</option>
                    <option value={5}>Tahun ke-5 (Kadaluwarsa untuk Badan)</option>
                  </Select>
                </Field>
              </div>
            )}

            {/* SKEMA SAAT INI (HANYA JIKA BADAN ATAU OP MEMILIKI USAHA / PEKERJAAN BEBAS) */}
            {(S.tipe === 'BADAN' || s.hasBusinessOrFreelance) && (
              <div className="mt-2">
                <Field
                  label="Skema yang Sedang Diterapkan Saat Ini"
                  hint={
                    S.tipe === 'BADAN'
                      ? (S.skema === 'final' && !s.finalEligible
                        ? '⚠️ Fasilitas PPh Final 0,5% tidak lagi berlaku (kedaluwarsa / omzet > Rp4,8 M). Wajib beralih ke Skema Normal.'
                        : 'Untuk Badan Usaha, perbandingan hanya antara PPh Final 0,5% (PP 55/2022) dan Skema Normal (NPPN khusus Orang Pribadi).')
                      : 'Berlaku untuk penghasilan dari kegiatan usaha / pekerjaan bebas (jika ada).'
                  }
                >
                  <Seg
                    value={S.tipe === 'BADAN' && S.skema === 'nppn' ? 'normal' : S.skema}
                    onChange={(skema: SkemaPilihan) => patch({ skema })}
                    options={[
                      { value: 'final', label: S.tipe === 'BADAN' && !s.finalEligible ? 'PPh Final 0,5% (Kedaluwarsa)' : 'PPh Final 0,5%' },
                      { value: 'normal', label: 'Skema Normal' },
                      ...(S.tipe === 'OP' ? [{ value: 'nppn' as SkemaPilihan, label: 'NPPN (Norma)' }] : []),
                      { value: 'tidak', label: 'Belum Tahu' },
                    ]}
                  />
                </Field>
              </div>
            )}
          </Card>

          <Card>
            <SectionHeading n={3} title="Properti & Kondisi Lain" desc="Opsional. Isi hanya jika berlaku untuk Anda." />
            {/* SIMULASI OBJEK PBB-P2 */}
            <div>
              <Check
                checked={S.hasPBB}
                onChange={(hasPBB) => patch({ hasPBB })}
                title="Memiliki Objek Properti / Tanah Bangunan di Wilayah Ini"
                sub="Simulasikan besaran Pajak Daerah (PBB-P2) berdasarkan Perda setempat."
              />
              {S.hasPBB && (
                <div className="mt-2.5 space-y-2.5">
                  <Field
                    label="Lokasi Wilayah Objek Pajak (Jika Berbeda dengan Domisili)"
                    hint="Kosongkan atau biarkan sama jika properti berada di wilayah domisili Anda."
                  >
                    <SearchSelect
                      value={S.lokasiObjekPemdaId || S.pemdaId}
                      options={pemdaOptions}
                      onChange={(lokasiObjekPemdaId) => patch({ lokasiObjekPemdaId })}
                      placeholder="Sama dengan wilayah domisili..."
                      searchPlaceholder="Cari kota/kabupaten lokasi properti..."
                      maxVisible={100}
                    />
                  </Field>
                  <Check
                    checked={!!S.belumTahuNJOP}
                    onChange={(belumTahuNJOP) => patch({ belumTahuNJOP })}
                    title="Saya belum mengetahui nilai NJOP properti"
                    sub="Anda dapat melihat nilai NJOP pada SPPT PBB-P2 yang diterbitkan pemerintah daerah."
                  />
                  {!S.belumTahuNJOP && (
                    <>
                      <MoneyField
                        id="njopVal"
                        label="Nilai Jual Objek Pajak (NJOP) Bumi & Bangunan"
                        value={S.njop}
                        onChange={(njop) => patch({ njop })}
                        min={0}
                        max={5_000_000_000}
                        step={25_000_000}
                        hint="NJOP adalah nilai dasar pengenaan PBB-P2 yang tercantum pada SPPT PBB daerah."
                      />
                      <div className="rounded-[10px] border border-gold-border bg-gold-bg p-3 text-xs">
                        Estimasi Pajak Daerah PBB-P2 Terutang: <b className="text-[15px] text-wine">{rp(pbbTerutang)} / tahun</b>
                        <br />
                        <small className="text-muted">
                          NJOP Kena Pajak: NJOP ({rp(S.njop)}) &minus; NJOPTKP ({rp(objekPemda.njoptkp)}) &times; Tarif Perda {objekPemda.pbbTarif}%. Dibayar ke Kas Daerah (Bapenda {objekPemda.nama}).
                        </small>
                      </div>
                    </>
                  )}
                </div>
              )}
            </div>

            {/* KONDISI PERPAJAKAN TAMBAHAN (COLLAPSIBLE UNTUK SEMUA CQ) */}
            <details className="mt-4 rounded-xl border border-line bg-[#faf8f9] p-3.5">
              <summary className="cursor-pointer text-xs font-bold text-wine select-none">
                Kondisi Perpajakan Tambahan (Opsional — Tidak Wajib Diisi Semua Pengguna)
              </summary>
              <p className="mt-1.5 text-xs text-muted">
                Isi bagian ini hanya apabila Anda memiliki kondisi perpajakan tambahan yang sesuai (fasilitas investasi, PPh 23, PPh Final 4(2), PPN, kendaraan, atau usaha spa).
              </p>
              <div className="mt-3 space-y-4 border-t border-line pt-3 text-xs">
                {S.tipe === 'BADAN' && (
                  <div className="space-y-2">
                    <b className="block text-ink">Fasilitas Investasi Badan (Tax Holiday / Tax Allowance / Padat Karya)</b>
                    <MoneyField
                      id="nilaiInvestasi"
                      label="Nilai Rencana Investasi Baru (Rp)"
                      value={S.nilaiInvestasi ?? 0}
                      onChange={(nilaiInvestasi) => patch({ nilaiInvestasi })}
                      min={0}
                      max={2_000_000_000_000}
                      step={50_000_000_000}
                      hints={['Rp500 M', 'Rp1,5 T']}
                    />
                    <Check checked={!!S.isIndustriPionir} onChange={(isIndustriPionir) => patch({ isIndustriPionir })} title="Industri Pionir" />
                    <Check checked={!!S.isPenanamanModalBaru} onChange={(isPenanamanModalBaru) => patch({ isPenanamanModalBaru })} title="Penanaman Modal Baru" />
                    <Check checked={!!S.hasSKF} onChange={(hasSKF) => patch({ hasSKF })} title="Memiliki Surat Keterangan Fiskal (SKF)" />
                    <Check checked={!!S.isBelumPutusTaxHoliday} onChange={(isBelumPutusTaxHoliday) => patch({ isBelumPutusTaxHoliday })} title="Belum Pernah Putus Tax Holiday" />
                    <Check checked={!!S.isTaxAllowance} onChange={(isTaxAllowance) => patch({ isTaxAllowance })} title="Bidang Usaha Tax Allowance (PP 78/2019)" />
                    <Check checked={!!S.isLokasiTaxAllowance} onChange={(isLokasiTaxAllowance) => patch({ isLokasiTaxAllowance })} title="Lokasi Provinsi Memenuhi Syarat Tax Allowance" />
                    <Check checked={!!S.isPadatKarya} onChange={(isPadatKarya) => patch({ isPadatKarya })} title="Industri Padat Karya (PMK 81/2024)" />
                  </div>
                )}

                <div className="space-y-3 border-t border-line pt-3">
                  <Field label="Apakah Anda menerima penghasilan dari dividen, bunga pinjaman, atau royalti (PPh 23)?">
                    <Seg
                      value={showPPh23 ? 'ya' : 'tidak'}
                      onChange={(v) => {
                        const on = v === 'ya'
                        setShowPPh23(on)
                        if (on) patch({ isPPh23Modal: true })
                        else patch({ isPPh23Modal: false, isBankPenerima: false })
                      }}
                      options={[{ value: 'tidak', label: 'Tidak' }, { value: 'ya', label: 'Ya' }]}
                    />
                  </Field>
                  {showPPh23 && (
                    <div className="space-y-2 rounded-lg border border-line bg-white p-2.5">
                      <Check checked={!!S.isPPh23Modal} onChange={(isPPh23Modal) => patch({ isPPh23Modal })} title="Penerima Penghasilan Modal (Dividen/Bunga/Royalti)" />
                      <Check checked={!!S.isBankPenerima} onChange={(isBankPenerima) => patch({ isBankPenerima })} title="Entitas adalah Bank (Pengecualian PPh 23 atas bunga)" />
                    </div>
                  )}

                  <Field label="Apakah Anda memiliki penghasilan dari sewa tanah atau bangunan?">
                    <Seg
                      value={showSewa ? 'ya' : 'tidak'}
                      onChange={(v) => {
                        const on = v === 'ya'
                        setShowSewa(on)
                        if (!on) patch({ sewaTanahBangunan: 0, isJasaPenginapan: false })
                      }}
                      options={[{ value: 'tidak', label: 'Tidak' }, { value: 'ya', label: 'Ya' }]}
                    />
                  </Field>
                  {showSewa && (
                    <div className="space-y-2 rounded-lg border border-line bg-white p-2.5">
                      <MoneyField id="sewaTB" label="Sewa Tanah/Bangunan Setahun (Rp)" value={S.sewaTanahBangunan ?? 0} onChange={(sewaTanahBangunan) => patch({ sewaTanahBangunan })} min={0} max={2_000_000_000} step={10_000_000} />
                      <Check checked={!!S.isJasaPenginapan} onChange={(isJasaPenginapan) => patch({ isJasaPenginapan })} title="Jasa Pelayanan Penginapan/Akomodasi (Dikecualikan dari PP 34/2017)" />
                    </div>
                  )}

                  <Field label="Apakah Anda memiliki penghasilan bunga deposito atau tabungan?">
                    <Seg
                      value={showDeposito ? 'ya' : 'tidak'}
                      onChange={(v) => {
                        const on = v === 'ya'
                        setShowDeposito(on)
                        if (!on) patch({ bungaDeposito: 0, pokokDeposito: 0 })
                      }}
                      options={[{ value: 'tidak', label: 'Tidak' }, { value: 'ya', label: 'Ya' }]}
                    />
                  </Field>
                  {showDeposito && (
                    <div className="space-y-2 rounded-lg border border-line bg-white p-2.5">
                      <MoneyField id="bungaDep" label="Bunga Deposito/Tabungan Setahun (Rp)" value={S.bungaDeposito ?? 0} onChange={(bungaDeposito) => patch({ bungaDeposito })} min={0} max={500_000_000} step={5_000_000} />
                      <MoneyField id="pokokDep" label="Pokok Deposito/Tabungan (Rp)" value={S.pokokDeposito ?? 0} onChange={(pokokDeposito) => patch({ pokokDeposito })} min={0} max={5_000_000_000} step={50_000_000} />
                    </div>
                  )}

                  <Field label="Apakah Anda menerima penghasilan jasa konstruksi atau pengalihan tanah/bangunan?">
                    <Seg
                      value={showKonst ? 'ya' : 'tidak'}
                      onChange={(v) => {
                        const on = v === 'ya'
                        setShowKonst(on)
                        if (!on) patch({ jasaKonstruksi: 0, pengalihanTanahBangunan: 0 })
                      }}
                      options={[{ value: 'tidak', label: 'Tidak' }, { value: 'ya', label: 'Ya' }]}
                    />
                  </Field>
                  {showKonst && (
                    <div className="space-y-2 rounded-lg border border-line bg-white p-2.5">
                      <MoneyField id="jasaKonst" label="Nilai Bruto Jasa Konstruksi (Rp)" value={S.jasaKonstruksi ?? 0} onChange={(jasaKonstruksi) => patch({ jasaKonstruksi })} min={0} max={5_000_000_000} step={50_000_000} />
                      <MoneyField id="pengalihanTB" label="Nilai Pengalihan Tanah/Bangunan (Rp)" value={S.pengalihanTanahBangunan ?? 0} onChange={(pengalihanTanahBangunan) => patch({ pengalihanTanahBangunan })} min={0} max={5_000_000_000} step={50_000_000} />
                    </div>
                  )}

                  <Field label="Apakah Anda sudah PKP dan melakukan penyerahan BKP atau JKP (PPN)?">
                    <Seg
                      value={showPPN ? 'ya' : 'tidak'}
                      onChange={(v) => {
                        const on = v === 'ya'
                        setShowPPN(on)
                        if (!on) patch({ dppPPN: 0, jenisPPN: 'none' })
                      }}
                      options={[{ value: 'tidak', label: 'Tidak' }, { value: 'ya', label: 'Ya' }]}
                    />
                  </Field>
                  {showPPN && (
                    <div className="space-y-2 rounded-lg border border-line bg-white p-2.5">
                      <MoneyField id="dppPPN" label="DPP PPN Setahun / Transaksi (Rp)" value={S.dppPPN ?? 0} onChange={(dppPPN) => patch({ dppPPN })} min={0} max={10_000_000_000} step={50_000_000} />
                      <Field label="Jenis Penyerahan BKP/JKP" htmlFor="selPPN">
                        <Select id="selPPN" value={S.jenisPPN ?? 'none'} onChange={(e) => patch({ jenisPPN: e.target.value as Profile['jenisPPN'] })}>
                          <option value="none">Tidak Dipilih</option>
                          <option value="non_mewah">Barang/Jasa Non-Mewah (PPN Efektif 11%)</option>
                          <option value="mewah">BKP Tergolong Mewah (PPN 12%)</option>
                          <option value="strategis">BKP Strategis (PPN Dibebaskan)</option>
                        </Select>
                      </Field>
                    </div>
                  )}

                  <Field label="Apakah Anda memiliki kendaraan bermotor yang perlu diperiksa PKB-nya?">
                    <Seg
                      value={showPKB ? 'ya' : 'tidak'}
                      onChange={(v) => {
                        const on = v === 'ya'
                        setShowPKB(on)
                        if (!on) patch({ jumlahKendaraan: 0 })
                      }}
                      options={[{ value: 'tidak', label: 'Tidak' }, { value: 'ya', label: 'Ya' }]}
                    />
                  </Field>
                  {showPKB && (
                    <div className="rounded-lg border border-line bg-white p-2.5">
                      <Field label="Jumlah Kepemilikan Kendaraan (Urutan ke-)" htmlFor="selKendaraan">
                        <Select id="selKendaraan" value={S.jumlahKendaraan ?? 0} onChange={(e) => patch({ jumlahKendaraan: Number(e.target.value) })}>
                          <option value={0}>Pilih urutan kendaraan...</option>
                          <option value={1}>Kendaraan ke-1</option>
                          <option value={2}>Kendaraan ke-2</option>
                          <option value={3}>Kendaraan ke-3</option>
                          <option value={4}>Kendaraan ke-4</option>
                          <option value={5}>Kendaraan ke-5+</option>
                        </Select>
                      </Field>
                    </div>
                  )}

                  <Field label="Apakah Anda menjalankan usaha spa atau layanan sejenis (PBJT)?">
                    <Seg
                      value={showSpa ? 'ya' : 'tidak'}
                      onChange={(v) => {
                        const on = v === 'ya'
                        setShowSpa(on)
                        if (!on) patch({ jenisSpa: 'none' })
                      }}
                      options={[{ value: 'tidak', label: 'Tidak' }, { value: 'ya', label: 'Ya' }]}
                    />
                  </Field>
                  {showSpa && (
                    <div className="rounded-lg border border-line bg-white p-2.5">
                      <Field label="Klasifikasi Usaha Spa (MK 19/PUU-XXII/2024)" htmlFor="selSpa">
                        <Select id="selSpa" value={S.jenisSpa ?? 'none'} onChange={(e) => patch({ jenisSpa: e.target.value as Profile['jenisSpa'] })}>
                          <option value="none">Pilih klasifikasi spa...</option>
                          <option value="kesehatan">Spa Pelayanan Kesehatan Tradisional (Dikecualikan)</option>
                          <option value="hiburan">Spa Hiburan Umum (PBJT 40%/50%)</option>
                        </Select>
                      </Field>
                    </div>
                  )}
                </div>
              </div>
            </details>

          </Card>

          {/* CHECKLIST INDIKATOR KEPATUHAN & RISIKO FISKAL */}
          <Card>
            <div className="mb-3.5">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <h3 className="flex items-center gap-3 text-base font-bold">
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-wine text-sm font-extrabold text-white">4</span>
                  Cek Kepatuhan Anda
                </h3>
                <span className="rounded-full bg-soft px-2.5 py-0.5 text-xs font-semibold text-wine">
                  {visibleRisks.length} pertanyaan relevan
                </span>
              </div>
              <p className="mt-1 text-[13px] text-muted">
                Pertanyaan sudah disesuaikan untuk <b>{entitasLabel}</b>. Centang hanya jika kondisi berikut <b>sedang terjadi</b> pada Anda. Kalau tidak ada, biarkan kosong.
              </p>
            </div>
            <div className="space-y-1">
              {visibleRisks.map((rItem) => (
                <Check
                  key={rItem.id}
                  checked={!!S.risks[rItem.id]}
                  onChange={(v) => patch({ risks: { ...S.risks, [rItem.id]: v } })}
                  title={rItem.t}
                  sub={(
                    <>
                      <Code>{rItem.code}</Code> · Rujukan: {rItem.ref} · Sanksi: {rItem.sanksiRingkas}
                      <span className="ml-1.5 inline-block rounded bg-[#faf0f4] px-1.5 py-0.5 font-mono text-xs font-medium text-wine">
                        {rItem.targetLabel}
                      </span>
                    </>
                  )}
                />
              ))}
            </div>
          </Card>
        </div>

        {/* KOLOM KANAN: HASIL LANGSUNG */}
        <div id="hasil" className="results-scroll space-y-5 xl:sticky xl:top-[132px] xl:max-h-[calc(100vh-150px)] xl:overflow-y-auto xl:pr-1">
          <h3 className="text-xs font-bold uppercase tracking-[.1em] text-wine xl:hidden">Hasil Anda</h3>
          {/* STATUS RISIKO FISKAL */}
          <div className="rounded-2xl bg-gradient-to-br from-ink to-bur p-6 text-mist shadow-md">
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <small className="text-xs font-semibold tracking-wider text-lt uppercase">Tingkat Risiko Anda</small>
                <div className="mt-2 flex items-center gap-3">
                  <span className={cn(
                    'inline-flex items-center gap-2 rounded-full px-4 py-1.5 text-sm font-extrabold tracking-wide shadow-sm',
                    a.level === 'Tinggi'
                      ? 'bg-err text-white'
                      : a.level === 'Sedang'
                        ? 'bg-amber-500 text-ink'
                        : a.level === 'Rendah'
                          ? 'bg-blue-600 text-white'
                          : 'bg-emerald-600 text-white',
                  )}>
                    <span className="h-2 w-2 rounded-full bg-white animate-pulse" />
                    {a.level === 'Patuh'
                      ? 'TERTIB & PATUH'
                      : a.level === 'Rendah'
                        ? 'RISIKO RINGAN'
                        : `RISIKO ${a.level.toUpperCase()}`}
                  </span>
                </div>
                <p className="mt-2 text-xs text-lt">
                  {a.fired.length === 0
                    ? 'Tidak ada indikator sanksi yang terdeteksi dari jawaban Anda.'
                    : `${a.fired.length} risiko terdeteksi (${a.criticalCount} berat, ${a.moderateCount} sedang, ${a.minorCount} ringan).`}
                </p>
              </div>
            </div>

            <div className="my-4 grid grid-cols-3 gap-2">
              <div className={cn(
                'rounded-xl border p-2.5 text-center text-xs font-bold transition-all',
                a.level === 'Patuh' || a.level === 'Rendah'
                  ? 'border-emerald-400 bg-emerald-500/25 text-emerald-200'
                  : 'border-white/10 bg-white/5 text-lt',
              )}>
                Risiko Ringan / Patuh
              </div>
              <div className={cn(
                'rounded-xl border p-2.5 text-center text-xs font-bold transition-all',
                a.level === 'Sedang'
                  ? 'border-amber-400 bg-amber-500/30 text-amber-200'
                  : 'border-white/10 bg-white/5 text-lt',
              )}>
                Risiko Sedang
              </div>
              <div className={cn(
                'rounded-xl border p-2.5 text-center text-xs font-bold transition-all',
                a.level === 'Tinggi'
                  ? 'border-red-400 bg-red-500/30 text-red-200'
                  : 'border-white/10 bg-white/5 text-lt',
              )}>
                Risiko Tinggi
              </div>
            </div>

            <div className="mt-4 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-white/15 bg-black/25 px-4 py-3">
              <div>
                <b className="block text-sm">Perkiraan Denda Administratif</b>
                <small className="block text-xs text-lt">Denda tetap keterlambatan lapor SPT (Pasal 7 UU KUP)</small>
                {a.fired.some((f) => f.id !== 'isTerlambatLaporSPT' && f.id !== 'isTerlambatLaporSPTMasaPPN') && (
                  <small className="mt-0.5 block text-xs text-amber-200/90">
                    + potensi sanksi persentase / jabatan ({a.fired.filter((f) => f.id !== 'isTerlambatLaporSPT' && f.id !== 'isTerlambatLaporSPTMasaPPN').map((f) => f.sanksiRingkas).join(', ')}) bergantung pada pokok pajak terutang.
                  </small>
                )}
              </div>
              <div className="text-2xl font-extrabold text-amber-200">
                {rp(r?.denda_administratif_tetap_idr ?? a.sanksiEst)}
              </div>
            </div>
          </div>

          {/* STATUS ERROR DARI BACKEND */}
          {/* HASIL KLASIFIKASI HUKUM PAJAK (OTOMATIS DARI BACKEND BILA TERHUBUNG) */}
          {reasoning.isFetching && !reasoning.data && (
            <Card className="border-wine/40 bg-[#faf8f9]">
              <p className="text-sm font-semibold text-wine">
                Menghitung kewajiban dan estimasi pajak Anda&hellip;
              </p>
            </Card>
          )}
          {reasoning.isError && (
            <Callout tone="bad" title="Rincian pajak lengkap belum bisa dimuat">
              Hitungan ringkas di atas tetap berjalan. Server aturan pajak tidak merespons
              ({reasoning.error instanceof Error ? reasoning.error.message : 'timeout'}). Coba ubah isian atau muat ulang halaman.
            </Callout>
          )}
          {reasoning.data && (
            <Card className="bg-white">
              <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b border-line pb-3">
                <div>
                  <h3 className="text-base font-bold text-ink">Ringkasan Pajak &amp; Kewajiban Anda</h3>
                  <p className="text-[13px] text-muted">Tarif, fasilitas, dan estimasi nominal berdasarkan profil Anda.</p>
                </div>
                {reasoning.isFetching && <span className="text-xs font-medium text-muted">Memperbarui&hellip;</span>}
              </div>
              {reasoning.data.kbli_info && (
                <div className="mb-4 flex flex-wrap items-center gap-2 text-xs text-muted">
                  <span className="font-semibold text-ink">Bidang Usaha (KBLI):</span>
                  <Code>{String((reasoning.data.kbli_info as any).kode ?? (reasoning.data.kbli_info as any).kbli_code ?? S.kodeKBLI)}</Code>
                  <span>{String((reasoning.data.kbli_info as any).uraian ?? '')}</span>
                </div>
              )}
              <div className="mb-5 grid grid-cols-1 gap-5 text-[13px]">
                <ConceptGroup title="Ketentuan Tarif Pajak" tone="neutral" items={reasoning.data.tarif} onCite={cite} />
                <ConceptGroup title="Fasilitas Perpajakan" tone="ok" items={reasoning.data.fasilitas} onCite={cite} />
                <ConceptGroup title="Kewajiban Kepatuhan" tone="info" items={reasoning.data.kewajiban} onCite={cite} />
                <ConceptGroup title="Risiko Sanksi Administrasi" tone="bad" items={reasoning.data.sanksi} onCite={cite} />
              </div>

              {r && (
                <div className="border-t border-line pt-4 text-xs">
                  <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
                    <b className="text-sm text-ink">Estimasi Hitungan Pajak &amp; SPT Anda</b>
                    <Pill tone="info">
                      {S.tipe === 'BADAN'
                        ? 'Formulir SPT 1771'
                        : (s.isFreelance || s.isUsahawan || s.isMultiStream)
                          ? 'Formulir SPT 1770'
                          : 'Formulir SPT 1770 S'}
                    </Pill>
                  </div>
                  <div className="space-y-3">
                    {/* A. PAJAK PUSAT — PPh UTAMA & SPT TAHUNAN */}
                    {(typeof r.pph_badan_idr === 'number' ||
                      typeof r.pph_final_umkm_badan_idr === 'number' ||
                      typeof r.penghematan_pasal_31e_idr === 'number' ||
                      typeof r.branch_profit_tax_but_idr === 'number' ||
                      typeof r.pph_op_pasal17_idr === 'number' ||
                      typeof r.pph_final_umkm_op_idr === 'number' ||
                      typeof r.pph21_ter_bulanan_idr === 'number') && (
                      <div>
                        <div className="mb-1.5 text-xs font-bold uppercase tracking-wider text-wine">
                          A. Pajak Pusat &mdash; PPh Utama &amp; SPT Tahunan
                        </div>
                        <div className="grid grid-cols-1 gap-1.5">
                          {typeof r.pph_badan_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">PPh Badan Tahunan</span>
                                <small className="text-xs text-muted">Tahunan · Batas SPT 30 Apr · UU PPh Ps. 17(1)b</small>
                              </div>
                              <b>{rp(r.pph_badan_idr)}</b>
                            </div>
                          )}
                          {typeof r.pph_final_umkm_badan_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">PPh Final UMKM Badan (0,5%)</span>
                                <small className="text-xs text-muted">Bulanan · Tgl 15 bln berikut · PP 55/2022</small>
                              </div>
                              <b>{rp(r.pph_final_umkm_badan_idr)}</b>
                            </div>
                          )}
                          {typeof r.penghematan_pasal_31e_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-ok-bg px-2.5 py-1.5 text-ok-text">
                              <div>
                                <span className="block font-medium">Hemat Pasal 31E</span>
                                <small className="text-xs opacity-80">Pengurang PPh Badan · UU PPh Ps. 31E</small>
                              </div>
                              <b>{rp(r.penghematan_pasal_31e_idr)}</b>
                            </div>
                          )}
                          {typeof r.branch_profit_tax_but_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">Branch Profit Tax BUT (20%)</span>
                                <small className="text-xs text-muted">Tahunan · Laba setelah pajak · UU PPh Ps. 26(4)</small>
                              </div>
                              <b>{rp(r.branch_profit_tax_but_idr)}</b>
                            </div>
                          )}
                          {typeof r.pph_op_pasal17_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">PPh OP Pasal 17 (Tahunan)</span>
                                <small className="text-xs text-muted">Tahunan · Batas SPT 31 Mar · UU HPP Ps. 17(1)a</small>
                              </div>
                              <b>{rp(r.pph_op_pasal17_idr)}</b>
                            </div>
                          )}
                          {typeof r.pph_final_umkm_op_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">PPh Final UMKM OP (0,5%)</span>
                                <small className="text-xs text-muted">Bulanan · Bebas Rp500 jt pertama · PP 55/2022</small>
                              </div>
                              <b>{rp(r.pph_final_umkm_op_idr)}</b>
                            </div>
                          )}
                          {typeof r.pph21_ter_bulanan_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">PPh 21 TER / bulan</span>
                                <small className="text-xs text-muted">Bulanan · Dipotong kantor · PP 58/2023</small>
                              </div>
                              <b>{rp(r.pph21_ter_bulanan_idr)}</b>
                            </div>
                          )}
                          {typeof (S.kreditPajak1721A1 ?? 0) === 'number' && (S.kreditPajak1721A1 ?? 0) > 0 && typeof r.pph_op_pasal17_idr === 'number' && (
                            <div className="flex items-center justify-between rounded border border-wine/20 bg-wine/5 px-2.5 py-1.5">
                              <div>
                                <span className="block font-semibold text-wine">
                                  {r.pph_op_pasal17_idr - (S.kreditPajak1721A1 ?? 0) >= 0
                                    ? 'Estimasi Kurang Bayar SPT Tahunan (PPh 29)'
                                    : 'Estimasi Lebih Bayar SPT Tahunan'}
                                </span>
                                <small className="text-xs text-muted">
                                  PPh Ps. 17 ({rp(r.pph_op_pasal17_idr)}) &minus; Kredit 1721-A1 ({rp(S.kreditPajak1721A1 ?? 0)}) · Lunasi sblm 31 Mar · UU PPh Ps. 29
                                </small>
                              </div>
                              <b className="text-wine">
                                {rp(Math.abs(r.pph_op_pasal17_idr - (S.kreditPajak1721A1 ?? 0)))}
                              </b>
                            </div>
                          )}
                        </div>
                      </div>
                    )}

                    {/* B. PAJAK PUSAT — PPh FINAL PASAL 4(2) & PPN */}
                    {(typeof r.ppn_terutang_idr === 'number' ||
                      typeof r.pph_final_sewa_tanah_bangunan_idr === 'number' ||
                      typeof r.pph_final_bunga_deposito_idr === 'number' ||
                      typeof r.pph_final_jasa_konstruksi_idr === 'number' ||
                      typeof r.pph_final_pengalihan_tanah_bangunan_idr === 'number') && (
                      <div>
                        <div className="mb-1.5 text-xs font-bold uppercase tracking-wider text-wine">
                          B. Pajak Pusat &mdash; PPh Final Pasal 4(2) &amp; PPN
                        </div>
                        <div className="grid grid-cols-1 gap-1.5">
                          {typeof r.pph_final_sewa_tanah_bangunan_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">PPh Final Sewa (10%)</span>
                                <small className="text-xs text-muted">Per transaksi · Tgl 10/15 bln berikut · PP 34/2017</small>
                              </div>
                              <b>{rp(r.pph_final_sewa_tanah_bangunan_idr)}</b>
                            </div>
                          )}
                          {typeof r.pph_final_bunga_deposito_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">PPh Final Deposito (20%)</span>
                                <small className="text-xs text-muted">Otomatis · Dipotong bank · PP 131/2000</small>
                              </div>
                              <b>{rp(r.pph_final_bunga_deposito_idr)}</b>
                            </div>
                          )}
                          {typeof r.pph_final_jasa_konstruksi_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">PPh Final Jasa Konstruksi</span>
                                <small className="text-xs text-muted">Per transaksi · PP 51/2008 jo. PP 9/2022</small>
                              </div>
                              <b>{rp(r.pph_final_jasa_konstruksi_idr)}</b>
                            </div>
                          )}
                          {typeof r.pph_final_pengalihan_tanah_bangunan_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">PPh Final Pengalihan Tanah/Bangunan</span>
                                <small className="text-xs text-muted">Sebelum akta ditandatangani · PP 34/2016</small>
                              </div>
                              <b>{rp(r.pph_final_pengalihan_tanah_bangunan_idr)}</b>
                            </div>
                          )}
                          {typeof r.ppn_terutang_idr === 'number' && (
                            <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                              <div>
                                <span className="block font-medium text-ink">PPN Terutang</span>
                                <small className="text-xs text-muted">Masa · Akhir bln berikut · PMK 131/2024</small>
                              </div>
                              <b>{rp(r.ppn_terutang_idr)}</b>
                            </div>
                          )}
                        </div>
                      </div>
                    )}

                    {/* C. PAJAK DAERAH (PEMDA) */}
                    {typeof r.pbb_terutang_idr === 'number' && (
                      <div>
                        <div className="mb-1.5 text-xs font-bold uppercase tracking-wider text-wine">
                          C. Pajak Daerah (Pemda)
                        </div>
                        <div className="grid grid-cols-1 gap-1.5">
                          <div className="flex items-center justify-between rounded bg-[#faf8f9] px-2.5 py-1.5">
                            <div>
                              <span className="block font-medium text-ink">PBB-P2 Daerah</span>
                              <small className="text-xs text-muted">Tahunan · SPPT Pemda · UU 1/2022 HKPD &amp; {objekPemda.perda}</small>
                            </div>
                            <b>{rp(r.pbb_terutang_idr)}</b>
                          </div>
                        </div>
                      </div>
                    )}
                  </div>
                  <p className="mt-2 text-xs text-muted">
                    *Estimasi untuk edukasi, dihitung otomatis dari aturan perpajakan. Bukan ketetapan resmi DJP.
                  </p>
                </div>
              )}
            </Card>
          )}

          {/* MULTI-STREAM CARD */}
          {S.tipe === 'OP' && s.isMultiStream && (
            <div className="rounded-2xl border-2 border-wine bg-[#faf4f7] p-5">
              <div className="mb-2 flex flex-wrap items-center gap-2.5">
                <Pill tone="ok">TERDETEKSI PENGHASILAN GANDA</Pill>
                <b className="text-[15px] text-wine">
                  {s.utamaLabel}{s.sekunderLabel ? ` + ${s.sekunderLabel}` : ''}
                </b>
              </div>
              <p className="mb-3 text-[13px] leading-relaxed">
                Sebagai Wajib Pajak Orang Pribadi dengan <b>dua sumber penghasilan</b>, perlakuan perpajakan Anda adalah sebagai berikut:
              </p>
              <div className="grid grid-cols-1 gap-2.5 text-[13px]">
                <div className="rounded-[10px] border border-[#d9a9af] bg-white p-3">
                  <b>1. Penghasilan Utama:</b>
                  <div className="font-bold text-wine">
                    {s.isPegawai ? `${rp(terMonthlyDisplay)} / bln (TER ${terRateDisplay}%)` : s.utamaLabel}
                  </div>
                  <small className="text-muted">
                    {s.isPegawai
                      ? 'Dipotong otomatis oleh pemberi kerja. Di akhir tahun menerima Bukti Potong 1721-A1.'
                      : 'Diperhitungkan dalam penggabungan penghasilan neto tahunan.'}
                  </small>
                </div>
                <div className="rounded-[10px] border border-ok-border bg-white p-3">
                  <b>2. Penghasilan Sekunder:</b>
                  <div className="font-bold text-ok-text">
                    {s.isFreelance ? `Norma ${s.normaPct}% (PER-17/PJ/2015)` : 'PPh Final 0,5% / Norma NPPN'}
                  </div>
                  <small className="text-muted">
                    {s.isFreelance
                      ? 'Pekerjaan bebas tidak menggunakan PPh Final 0,5% (PP 55 Ps. 56(4)). Menggunakan pencatatan NPPN.'
                      : 'Usaha dagang/jasa dapat menggunakan PPh Final UMKM 0,5% (bebas s.d. Rp500 Juta).'}
                  </small>
                </div>
                <div className="rounded-[10px] border border-blue-border bg-white p-3">
                  <b>3. SPT Tahunan 1770:</b>
                  <div className="font-bold text-blue-text">Kurang Bayar Ps. 29: {rp(s.kurangBayarNppn)}</div>
                  <small className="text-muted">Total pajak terutang tahunan dikurangi kredit pajak bukti potong 1721-A1.</small>
                </div>
              </div>
            </div>
          )}

          {/* RISIKO TERDETEKSI & TRACE */}
          <div className="space-y-5">
            <Card>
              <h3 className="mb-3 text-base font-bold">Risiko yang Terdeteksi ({a.fired.length})</h3>
              {a.fired.length === 0 ? (
                <p className="text-sm text-muted">Tidak ada risiko yang terdeteksi dari jawaban Anda. Tetap jaga kepatuhan lapor dan bayar tepat waktu.</p>
              ) : (
                <div className="space-y-3">
                  {a.fired.map((rItem) => {
                    const tone: 'bad' | 'warn' | 'neutral' =
                      rItem.severity === 'Tinggi' ? 'bad' : rItem.severity === 'Sedang' ? 'warn' : 'neutral'
                    return (
                      <div key={rItem.code} className="rounded-xl border border-line bg-white p-3.5 text-xs overflow-hidden">
                        <div className="mb-1.5 flex flex-wrap items-center justify-between gap-1.5">
                          <Code>{rItem.code}</Code>
                          <Pill tone={tone} className="max-w-full !whitespace-normal break-words text-left leading-snug">
                            {rItem.severity === 'Tinggi' ? 'Berat' : rItem.severity === 'Rendah' ? 'Ringan' : 'Sedang'} · {rItem.sanksiRingkas}
                          </Pill>
                        </div>
                        <strong className="block text-[13px]">{rItem.t}</strong>
                        <p className="my-1.5 text-muted"><b>Konsekuensi Hukum:</b> {rItem.aud}</p>
                        <button
                          type="button"
                          onClick={() => { cite(rItem.loc) }}
                          className="cursor-pointer border-0 bg-transparent p-0 text-left font-semibold text-wine underline"
                        >
                          Lihat dasar hukum: {rItem.ref}
                        </button>
                      </div>
                    )
                  })}
                </div>
              )}
            </Card>

            <Card>
              <details>
              <summary className="cursor-pointer text-base font-bold select-none">Lihat rincian cara sistem menghitung</summary>
              <ol className="mt-3 list-none space-y-2.5 p-0 text-[13px]">
                <li className="flex items-start gap-2.5">
                  <Code className="w-[132px] shrink-0 whitespace-nowrap text-center">01</Code>
                  <span><b>Profil &amp; Wilayah:</b> Subjek = {entitasLabel}, Domisili = {pemda.nama} ({ZONE_LABEL[pemda.zona] ?? pemda.zona}).</span>
                </li>
                {S.tipe === 'OP' && s.isPegawai && (
                  <li className="flex items-start gap-2.5">
                    <Code className="w-[132px] shrink-0 whitespace-nowrap text-center">02</Code>
                    <span>
                      <b>PPh Pasal 21 &amp; Bukti Potong:</b> Gaji {rp(S.gajiBln)}/bln &rarr; Kategori {s.terCat.replace('_', ' ')} ({terRateDisplay}%), Neto Setahun {rp(s.gajiNetoSetahun)} (bruto setahun &minus; biaya jabatan maks Rp6 jt) digabung dari Bukti Potong {S.pekUtama === 'PNS_TNI_Polri_Pejabat' ? '1721-A2' : '1721-A1'}.
                    </span>
                  </li>
                )}
                {S.tipe === 'OP' && s.nppnItems.length > 0 && (
                  <li className="flex items-start gap-2.5">
                    <Code className="w-[132px] shrink-0 whitespace-nowrap text-center">03</Code>
                    <span>
                      <b>NPPN Pekerjaan Bebas ({ZONE_LABEL[pemda.zona] ?? pemda.zona}):</b>{' '}
                      {s.nppnItems.map((it) => `${it.label} [KLU ${it.kbliKode}: ${it.normaPct}% = ${rp(it.neto)}]`).join(' + ')}
                      {' '}&rarr; <b>Total Neto: {rp(s.netoNorma)}</b>.
                    </span>
                  </li>
                )}
                {S.tipe === 'OP' && s.umkmSummary && (
                  <li className="flex items-start gap-2.5">
                    <Code className="w-[132px] shrink-0 whitespace-nowrap text-center">04</Code>
                    <span>
                      <b>Usaha Dagang/Jasa (PP 55/2022):</b> Akumulasi Omzet {rp(s.umkmSummary.totalOmzet)} (Bebas s.d. Rp500 jt: {rp(s.umkmSummary.bebas500Jt)}, Kena 0,5%: {rp(s.umkmSummary.kenaPajak)}).{' '}
                      <b>{s.umkmSummary.eligiblePP55 ? 'Memenuhi syarat' : 'Tidak memenuhi syarat'}:</b> {s.umkmSummary.alasan}
                    </span>
                  </li>
                )}
                {a.fired.map((rItem) => (
                  <li key={rItem.code} className="flex items-start gap-2.5">
                    <Code className="w-[132px] shrink-0 whitespace-nowrap text-center">{rItem.code}</Code>
                    <span>{rItem.t} &rarr; <b>{rItem.sanksiRingkas}</b> ({rItem.severity === 'Tinggi' ? 'Berat' : rItem.severity === 'Rendah' ? 'Ringan' : 'Sedang'}).</span>
                  </li>
                ))}
                <li className="flex items-start gap-2.5">
                  <Code className="w-[132px] shrink-0 whitespace-nowrap text-center">&Sigma;</Code>
                  <span>Kesimpulan Kepatuhan &rarr; Kategori Paparan: <b>{a.level === 'Patuh' ? 'Tertib / Patuh' : `Risiko ${a.level}`}</b> ({a.fired.length} temuan).</span>
                </li>
              </ol>
              </details>
            </Card>
          </div>

          {/* REKOMENDASI DARI MESIN ATURAN (ONTOLOGI) */}
          {(() => {
            const pola = reasoning.data?.risiko_fiskal ?? []
            const sanksi = (reasoning.data?.sanksi ?? []).filter((x) => x.langkah_mitigasi)
            if (pola.length === 0 && sanksi.length === 0) return null
            return (
              <Card>
                <h3 className="mb-1 text-base font-bold">Peringatan &amp; Saran dari Mesin Aturan</h3>
                <p className="mb-3 text-[13px] text-muted">Dihasilkan dari aturan pajak yang tersimpan di ontologi, lengkap dengan pasal rujukannya.</p>
                <div className="space-y-2.5">
                  {pola.map((p) => (
                    <div key={p.pola_id} className="rounded-xl border border-line bg-white p-3 text-[13px]">
                      <div className="mb-1 flex flex-wrap items-center justify-between gap-2">
                        <b>{p.nama}</b>
                        <Pill tone={tingkatTone(p.tingkat_risiko)}>Risiko {tingkatLabel(p.tingkat_risiko)}</Pill>
                      </div>
                      {p.indikator_terdeteksi && <p className="m-0 text-muted">{p.indikator_terdeteksi}</p>}
                      {typeof p.estimasi_dampak_idr === 'number' && p.estimasi_dampak_idr > 0 && (
                        <p className="m-0 mt-1">Perkiraan dampak: <b>{rp(p.estimasi_dampak_idr)}</b></p>
                      )}
                      {p.rekomendasi && <p className="m-0 mt-1.5"><b>Yang disarankan:</b> {p.rekomendasi}</p>}
                      <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
                        <Code>{p.pola_id}</Code>
                        {(p.dasar_hukum ?? []).filter((d) => d.source_locator).slice(0, 2).map((d) => (
                          <button
                            key={d.rule_id ?? d.source_locator}
                            type="button"
                            onClick={() => cite({ title: d.document_id ?? 'Dasar hukum', loc: d.source_locator ?? '', text: d.source_quote ?? 'Kutipan pasal resmi.' })}
                            className="cursor-pointer rounded border border-line bg-[#faf8f9] px-2 py-0.5 font-mono text-xs font-medium text-wine hover:bg-soft"
                          >{d.source_locator}</button>
                        ))}
                      </div>
                    </div>
                  ))}
                  {sanksi.map((x) => (
                    <div key={x.id} className="rounded-xl border border-line bg-white p-3 text-[13px]">
                      <div className="mb-1 flex flex-wrap items-center justify-between gap-2">
                        <b className="min-w-0 flex-1">{x.label}</b>
                        {x.tingkat_risiko && <Pill tone={tingkatTone(x.tingkat_risiko)}>Risiko {tingkatLabel(x.tingkat_risiko)}</Pill>}
                      </div>
                      <p className="m-0"><b>Yang disarankan:</b> {x.langkah_mitigasi}</p>
                      <div className="mt-1.5"><Code>{x.id}</Code></div>
                    </div>
                  ))}
                </div>
              </Card>
            )
          })()}

          {/* RENCANA MITIGASI */}
          <Card>
            <h3 className="mb-1 text-base font-bold">Daftar Tindakan yang Disarankan</h3>
            <p className="text-sm text-muted">{completedPlan} dari {planItems.length} tindakan selesai. Centang jika sudah Anda lakukan.</p>
            <div className="my-3 h-2 overflow-hidden rounded-full bg-soft">
              <i className="block h-full bg-wine transition-all" style={{ width: `${Math.round((completedPlan / planItems.length) * 100)}%` }} />
            </div>
            <div className="space-y-2">
              {planItems.map((item) => (
                <label
                  key={item.id}
                  className={cn(
                    'flex cursor-pointer items-start gap-2.5 rounded-[10px] border p-3 text-[13px]',
                    S.plan[item.id] ? 'border-ok-border bg-ok-bg line-through opacity-80' : 'border-line bg-white',
                  )}
                >
                  <input
                    type="checkbox"
                    className="mt-0.5 h-4 w-4 shrink-0 accent-wine"
                    checked={!!S.plan[item.id]}
                    onChange={(e) => patch({ plan: { ...S.plan, [item.id]: e.target.checked } })}
                  />
                  <span className="flex-1">
                    {item.urgent && (
                      <span className="mr-1.5 inline-block rounded bg-red-100 px-1.5 py-0.5 text-xs font-bold uppercase text-red-700">
                        Prioritas
                      </span>
                    )}
                    {item.text}
                  </span>
                </label>
              ))}
            </div>
          </Card>
        </div>
      </div>

      {/* BAR HASIL RINGKAS (HP / TABLET) */}
      <div className="no-print fixed inset-x-0 bottom-0 z-40 flex items-center justify-between gap-3 border-t border-line bg-white/95 px-4 py-2.5 shadow-[0_-4px_12px_rgba(0,0,0,.08)] backdrop-blur xl:hidden">
        <div className="min-w-0 text-[13px] leading-tight">
          <span className="block text-muted">Tingkat risiko</span>
          <b className={cn(a.level === 'Tinggi' ? 'text-err' : a.level === 'Sedang' ? 'text-gold' : 'text-ok-text')}>
            {a.level === 'Patuh' ? 'Tertib / Patuh' : `Risiko ${a.level}`}
          </b>
        </div>
        <Btn size="sm" variant="wine" onClick={() => document.getElementById('hasil')?.scrollIntoView({ behavior: 'smooth', block: 'start' })}>
          Lihat Hasil &darr;
        </Btn>
      </div>

      <StepFooter
        label="Langkah 1 dari 5 · Profil & Risiko"
        next={{ step: 2, text: 'Lanjut ke Langkah 2: Skema Hemat' }}
      />
    </section>
  )
}

function ConceptGroup({
  title, tone, items, onCite,
}: {
  title: string
  tone: 'neutral' | 'ok' | 'bad' | 'info'
  items: InferredConceptItem[]
  onCite: (c: { title: string; loc: string; text: string }) => void
}) {
  if (!items || items.length === 0) return null
  return (
    <div>
      <div className="mb-1.5 text-xs font-bold uppercase tracking-wider text-muted">
        {title} ({items.length})
      </div>
      <div className="divide-y divide-line border-t border-line">
        {items.map((it) => {
          const j = it.justifikasi?.[0]
          return (
            <div key={it.id} className="flex flex-wrap items-center justify-between gap-2 py-2">
              <div className="min-w-0">
                <span className="font-medium text-ink">{it.label}</span>
                {typeof it.tarif_persen === 'number' && <Pill tone={tone} className="ml-2">{it.tarif_persen}%</Pill>}
                <div className="mt-0.5"><Code>{it.id}</Code></div>
              </div>
              {j?.source_locator && (
                <button
                  type="button"
                  onClick={() => onCite({
                    title: `${it.label} (${(j.regulasi ?? []).join(', ') || 'Regulasi'})`,
                    loc: j.source_locator || '',
                    text: j.source_quote || 'Kutipan pasal resmi.',
                  })}
                  className="cursor-pointer rounded border border-line bg-[#faf8f9] px-2 py-0.5 font-mono text-xs font-medium text-wine hover:bg-soft"
                >
                  {j.source_locator}
                </button>
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

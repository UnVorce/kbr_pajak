import { useMemo, useState } from 'react'
import { JOB_BY_ID, RISKS, ZONE_LABEL } from '../lib/data'
import { ALL_KBLI } from '../lib/kbliData'
import { getActiveExtraJobs, isRiskApplicable, normalizeJobId, ptkpNominal, rp, type Bentuk, type SkemaPilihan } from '../lib/tax'
import { useApp } from '../state'
import { CqTag, Tech } from './audit'
import { InfoBtn, TermChips } from './info'
import { StepFooter } from './Layout'
import { ExtraJobsEditor } from './step1/ExtraJobs'
import { nppnByZone, PEMDA_OPTIONS, PRIMARY_JOB_OPTIONS, PTKP_CODES, ptkpLabel } from './step1/options'
import { ResultPanel } from './step1/ResultPanel'
import { SituationPicker } from './step1/SituationPicker'
import { TopicsCard } from './step1/TopicsCard'
import {
  Btn, Card, Check, Code, Field, MoneyField, PercentField, Pill,
  SearchSelect, Seg, SectionHeading, Select, StepTitle, cn, type SearchOption,
} from './ui'

const GAJI_PRESETS = [
  { label: 'Rp3 jt', value: 3_000_000 }, { label: 'Rp8 jt', value: 8_000_000 },
  { label: 'Rp25 jt', value: 25_000_000 }, { label: 'Rp100 jt', value: 100_000_000 },
]
const OMZET_OP_PRESETS = [
  { label: 'Rp10 jt', value: 10_000_000 }, { label: 'Rp100 jt', value: 100_000_000 },
  { label: 'Rp4,8 M (batas PKP)', value: 4_800_000_000 }, { label: 'Rp6 M', value: 6_000_000_000 },
]
const OMZET_BADAN_PRESETS = [
  { label: 'Rp50 jt', value: 50_000_000 }, { label: 'Rp1,2 M', value: 1_200_000_000 },
  { label: 'Rp4,8 M (batas PKP)', value: 4_800_000_000 }, { label: 'Rp15 M', value: 15_000_000_000 },
]

/** Pertanyaan kepatuhan -> istilah glosarium untuk tombol info. */
const RISK_TERM: Record<string, string> = {
  isTerlambatLaporSPT: 'denda_spt',
  isTerlambatLaporSPTMasaPPN: 'denda_spt',
  isTidakMenyelenggarakanPembukuanPencatatan: 'pembukuan',
  isPemberitahuanNPPNTelat: 'nppn',
  isKurangBayarSKPKB: 'skpkb',
  isTidakSetorPajakDipungut: 'sanksi_75',
  isKeberatanDitolak: 'keberatan',
  isBandingDitolak: 'banding',
  isTransaksiTanpaNPWP: 'pph23',
}

export function Step1Assessment() {
  const { profile } = useApp()
  if (!profile.started) return <SituationPicker />
  return <Step1Form />
}

function Step1Form() {
  const {
    profile: S, patch, pemda, pemdaChosen, activeKbli, normaFromKbli, schemes: s, assessment: a,
    freshData, ready, missing, changeSituation,
  } = useApp()
  const [confirmChange, setConfirmChange] = useState(false)

  // Opsi Spesifikasi Profesi / Bidang Usaha: OP hanya sub-spesifikasi profesi terpilih; Badan seluruh KBLI.
  const kbliOptions = useMemo<SearchOption[]>(() => {
    if (S.tipe === 'OP') {
      const j1 = JOB_BY_ID[S.pekUtama]
      const j2 = S.pekSekunder !== 'none' ? JOB_BY_ID[S.pekSekunder] : undefined
      const activeProfJobs = [j1, j2].filter(
        (j): j is NonNullable<typeof j> => !!j && (j.kategori === 'PekerjaanBebas' || j.kategori === 'UsahaDagangJasa'),
      )
      const activeIds = new Set(activeProfJobs.map((j) => j.id))
      const mainProf = activeProfJobs[activeProfJobs.length - 1] ?? j1

      const subset = ALL_KBLI.filter((k) => k.jobs?.some((jid) => activeIds.has(jid)))
      const autoOption: SearchOption = {
        value: '',
        label: mainProf ? `Standar ${mainProf.label}` : 'Otomatis sesuai pekerjaan',
        sub: activeKbli ? `${activeKbli.nama} (Norma ${normaFromKbli}%)` : 'Menggunakan persentase norma standar sesuai zona wilayah',
        group: mainProf ? `Spesifikasi ${mainProf.label}` : 'Spesifikasi profesi',
        badge: normaFromKbli !== null ? `NPPN ${normaFromKbli}%` : `NPPN ${s.normaPct}%`,
      }
      const items: SearchOption[] = subset.map((k) => {
        const matchedJob = activeProfJobs.find((j) => k.jobs?.includes(j.id)) ?? mainProf
        const pct = nppnByZone(k, pemda.zona)
        return {
          value: k.kode,
          label: `${k.kode} – ${k.nama}`,
          sub: `Norma Penghasilan Neto ${pct}%`,
          group: matchedJob ? `Spesifikasi ${matchedJob.label}` : 'Spesifikasi profesi',
          badge: `NPPN ${pct}%`,
        }
      })
      return [autoOption, ...items]
    }
    const autoBadan: SearchOption = {
      value: '',
      label: 'Umum (semua bidang usaha badan)',
      sub: 'Perhitungan standar PPh Badan (Pasal 31E / tarif umum 22% / PP 55)',
      group: 'Standar badan usaha',
      badge: 'Standar',
    }
    return [autoBadan, ...ALL_KBLI.map((k) => ({
      value: k.kode, label: k.nama, sub: `Kode klasifikasi ${k.kode}`, group: 'Klasifikasi bidang usaha', badge: k.kode,
    }))]
  }, [S.tipe, S.pekUtama, S.pekSekunder, pemda.zona, activeKbli, normaFromKbli, s.normaPct])

  const r = freshData?.estimasi_pajak?.rincian
  const terRateDisplay = r?.pph21_ter_persen ?? s.terRate
  const terMonthlyDisplay = r?.pph21_ter_bulanan_idr ?? s.terBulanan
  const visibleRisks = RISKS.filter((x) => isRiskApplicable(x, S, s))
  const noneChecked = !!S.riskReviewed && visibleRisks.every((x) => !S.risks[x.id])
  const entitasLabel = S.tipe === 'OP'
    ? `Orang Pribadi (${s.utamaLabel}${s.sekunderLabel ? ' + ' + s.sekunderLabel : ''})`
    : `Badan Usaha (${S.bentuk})`

  const j1 = JOB_BY_ID[normalizeJobId(S.pekUtama)]
  const j1IsPegawai = !!j1 && (
    j1.kategori === 'PekerjaanPegawaiTetap' || j1.kategori === 'PekerjaanPegawaiTidakTetap' || j1.kategori === 'PekerjaanPesertaKegiatan'
  )
  const j1IsBizOrFree = !!j1 && (j1.kategori === 'PekerjaanBebas' || j1.kategori === 'UsahaDagangJasa')
  const extras = getActiveExtraJobs(S)
  const hasExtras = extras.length > 0
  const updateExtras = (next: typeof extras) => patch({ extraJobs: next, pekSekunder: next[0]?.jobId ?? 'none' })

  const levelText = !(S.riskReviewed || a.fired.length > 0)
    ? 'Belum dinilai'
    : a.level === 'Patuh' ? 'Tertib / Patuh' : `Risiko ${a.level}`

  return (
    <section className="pb-16 pt-2 xl:pb-0">
      <StepTitle
        title="Kenali pajak dan risiko Anda"
        lead="Isi data di sebelah kiri. Hasil (estimasi pajak, tingkat risiko, dan tindakan yang disarankan) langsung diperbarui di sebelah kanan. Bagian bertanda opsional boleh dilewati."
      />

      <div className="mb-5 flex flex-wrap items-center justify-between gap-2 rounded-xl border border-line bg-white px-4 py-2.5 text-sm">
        <span>
          <span className="text-muted">Situasi Anda: </span>
          <b>{S.tipe === 'OP' ? `Orang pribadi · ${s.utamaLabel}` : `Perusahaan · ${S.bentuk.replace('_', ' ')}`}</b>
        </span>
        {confirmChange ? (
          <span className="flex flex-wrap items-center gap-2">
            <span className="font-semibold">Isian akan dikosongkan. Lanjut?</span>
            <Btn size="sm" variant="wine" onClick={() => { setConfirmChange(false); changeSituation() }}>Ya, ganti situasi</Btn>
            <Btn size="sm" variant="outline" onClick={() => setConfirmChange(false)}>Batal</Btn>
          </span>
        ) : (
          <button type="button" onClick={() => setConfirmChange(true)} className="min-h-9 cursor-pointer border-0 bg-transparent px-1 text-[13px] font-semibold text-wine underline underline-offset-2">
            Ganti situasi
          </button>
        )}
      </div>

      <div className="grid grid-cols-1 items-start gap-6 xl:grid-cols-[minmax(0,1.05fr)_minmax(0,1fr)]">
        {/* KOLOM KIRI: FORM */}
        <div className="space-y-5">
          {/* 1. DOMISILI */}
          <Card>
            <SectionHeading n={1} title="Wilayah domisili" desc="Menentukan zona NPPN dan aturan pajak daerah yang berlaku." />
            <Field
              label="Wilayah tempat tinggal (atau kedudukan usaha) Wajib Pajak"
              right={<span className="text-xs text-muted">Cari dari {PEMDA_OPTIONS.length} wilayah</span>}
            >
              <SearchSelect
                id="fld-pemda"
                label="Wilayah domisili"
                value={S.pemdaId}
                options={PEMDA_OPTIONS}
                onChange={(pemdaId) => patch({ pemdaId })}
                placeholder="Pilih kota, kabupaten, atau provinsi…"
                searchPlaceholder="Cari nama kota, kabupaten, atau provinsi (mis. Surabaya, Bandung, Sleman)…"
              />
              {pemdaChosen && (
                <div className="mt-2.5 rounded-[10px] border border-gold-border bg-gold-bg p-3 text-[13px] leading-relaxed text-ink">
                  <b>{pemda.nama}</b> · <Pill tone="info">{ZONE_LABEL[pemda.zona] ?? pemda.zona}</Pill>
                  <br />
                  Tarif PBB-P2 Perda: <b>{pemda.pbbTarif}%</b> · NJOPTKP: <b className="tabular-nums">{rp(pemda.njoptkp)}</b>
                  <Tech> · Dasar: <Code>{pemda.perda}</Code></Tech>
                </div>
              )}
            </Field>
          </Card>

          {/* 2. PEKERJAAN / USAHA */}
          <Card>
            <SectionHeading
              n={2}
              title={S.tipe === 'OP' ? 'Pekerjaan dan penghasilan' : 'Usaha dan omzet'}
              desc={S.tipe === 'OP' ? 'Sumber penghasilan Anda dalam setahun.' : 'Data usaha untuk menghitung pajak badan.'}
            />
            {S.tipe === 'OP' ? (
              <div>
                <Field
                  label="Pekerjaan utama"
                  hint={
                    j1?.id === 'PNS_TNI_Polri_Pejabat'
                      ? 'Pemotongan PPh 21 mengikuti ketentuan bendahara atau instansi pemerintah.'
                      : j1?.kategori === 'PekerjaanBebas'
                        ? 'Pekerjaan bebas tidak boleh memakai tarif PPh Final 0,5% (PP 55/2022 Pasal 56 ayat (4)).'
                        : 'Pilih pekerjaan atau sumber penghasilan utama Anda.'
                  }
                >
                  <SearchSelect
                    label="Pekerjaan utama"
                    value={S.pekUtama}
                    options={PRIMARY_JOB_OPTIONS}
                    onChange={(pekUtama) => patch({ pekUtama, kodeKBLI: '' })}
                    searchPlaceholder="Cari pekerjaan utama (mis. pegawai, PNS, dokter, pengacara, kuliner)…"
                  />
                </Field>

                {j1IsPegawai && (
                  <div className="mb-4 rounded-xl border border-line bg-[#faf8f9] p-3.5">
                    <MoneyField
                      id="gajiBln"
                      label="Penghasilan bruto gaji bulanan"
                      value={S.gajiBln}
                      onChange={(gajiBln) => patch({ gajiBln })}
                      min={0}
                      max={100_000_000}
                      step={250_000}
                      presets={GAJI_PRESETS}
                      hint="Penghasilan bruto sebelum potongan, per bulan."
                    />
                    {S.gajiBln > 0 && !S.ptkp && (
                      <p className="m-0 mb-3 rounded-[10px] border border-gold-border bg-gold-bg p-3 text-[13px]">Pilih status PTKP di bawah untuk melihat kategori dan potongan PPh 21 TER.</p>
                    )}
                    {S.gajiBln > 0 && !!S.ptkp && (
                      <div className="rounded-[10px] border border-blue-border bg-blue-bg p-3 text-[13px] text-blue-text" aria-live="polite">
                        <div className="mb-1 flex flex-wrap items-center justify-between gap-2">
                          <b className="flex items-center gap-1.5">Pemotongan PPh 21 TER (PP 58/2023): {s.terCat.replace('_', ' ')}<InfoBtn term="ter" /></b>
                          <Pill tone="ok">{terRateDisplay}%</Pill>
                        </div>
                        <div>
                          Potongan gaji bulanan: <b className="tabular-nums">{rp(terMonthlyDisplay)} / bulan</b> (setahun: <b className="tabular-nums">{rp(terMonthlyDisplay * 12)}</b>)
                        </div>
                        <small className="mt-1 block">
                          Sesuai status PTKP {S.ptkp},{' '}
                          {j1?.id === 'PNS_TNI_Polri_Pejabat'
                            ? 'bendahara instansi pemerintah memotong PPh 21 melalui bukti potong 1721-A2.'
                            : 'pemberi kerja memotong PPh 21 setiap bulan melalui bukti potong 1721-A1.'}
                        </small>
                      </div>
                    )}
                    <div className="mt-3">
                      <MoneyField
                        id="kreditPajak1721A1"
                        label="PPh 21 yang sudah dipotong setahun (opsional)"
                        info="bukti_potong"
                        value={S.kreditPajak1721A1 ?? 0}
                        onChange={(kreditPajak1721A1) => patch({ kreditPajak1721A1 })}
                        min={0}
                        max={500_000_000}
                        step={500_000}
                        presets={[{ label: 'Rp5 jt', value: 5_000_000 }, { label: 'Rp12 jt', value: 12_000_000 }, { label: 'Rp30 jt', value: 30_000_000 }]}
                        hint="Isi total PPh 21 dari bukti potong 1721-A1/A2 untuk menghitung kurang/lebih bayar SPT Tahunan (PPh 29)."
                      />
                    </div>
                  </div>
                )}

                {j1IsBizOrFree && (
                  <div className="mb-4 rounded-xl border border-line bg-[#faf8f9] p-3.5">
                    <Field
                      label="Spesifikasi bidang profesi atau usaha utama (KLU)"
                      info="kbli"
                      hint={
                        activeKbli
                          ? `Dipilih: ${activeKbli.kode} – ${activeKbli.nama} (norma wilayah ${pemda.nama}: ${normaFromKbli}%).`
                          : 'Belum tahu kode KBLI/KLU? Cari dari nama kegiatan usaha Anda (mis. jualan makanan, toko pakaian, jasa desain, konsultan).'
                      }
                    >
                      <SearchSelect
                        label="Bidang profesi atau usaha utama"
                        value={S.kodeKBLI}
                        options={kbliOptions}
                        onChange={(kodeKBLI) => patch({ kodeKBLI })}
                        searchPlaceholder="Cari spesifikasi bidang…"
                        maxVisible={80}
                      />
                    </Field>
                    <MoneyField
                      id="omzetOP"
                      label="Peredaran bruto / omzet pekerjaan utama setahun"
                      value={S.omzetOP}
                      onChange={(omzetOP) => patch({ omzetOP })}
                      min={0}
                      max={6_000_000_000}
                      step={5_000_000}
                      presets={OMZET_OP_PRESETS}
                      hint="Omzet adalah total pendapatan penjualan barang/jasa sebelum dikurangi biaya operasional (per tahun)."
                    />
                  </div>
                )}

                <div className="mb-4 rounded-xl border border-line bg-white p-3.5">
                  <Field label="Apakah Anda punya penghasilan tambahan dari pekerjaan lain atau usaha?">
                    <Seg
                      label="Penghasilan tambahan"
                      value={hasExtras ? 'ya' : 'tidak'}
                      onChange={(val) => {
                        if (val === 'tidak') updateExtras([])
                        else if (!hasExtras) updateExtras([{ id: `extra_${Date.now()}`, jobId: 'Pedagang_Ritel_Grosir', kodeKBLI: '', omzet: 0 }])
                      }}
                      options={[{ value: 'tidak', label: 'Tidak' }, { value: 'ya', label: 'Ya, ada tambahan' }]}
                    />
                  </Field>
                  {hasExtras && <ExtraJobsEditor extras={extras} zona={pemda.zona} onChange={updateExtras} />}
                </div>

                <Field
                  label="Status PTKP (Penghasilan Tidak Kena Pajak)"
                  htmlFor="selPtkp"
                  info="ptkp"
                  hint="Wajib dipilih. Status ini menentukan kategori TER dan penghasilan yang tidak dikenai pajak."
                >
                  <Select id="selPtkp" value={S.ptkp} onChange={(e) => patch({ ptkp: e.target.value })}>
                    <option value="">Pilih status PTKP…</option>
                    {PTKP_CODES.map((c) => <option key={c} value={c}>{ptkpLabel(c)} ({rp(ptkpNominal(c))})</option>)}
                  </Select>
                </Field>

                <Check
                  checked={!!S.isSPLN}
                  onChange={(isSPLN) => patch({ isSPLN })}
                  title={<>Subjek Pajak Luar Negeri (tinggal di Indonesia ≤ 183 hari) <CqTag ids={['CQ-10']} className="ml-1" /></>}
                  sub="Dikenai pemotongan PPh Pasal 26 final 20%."
                  info="spln"
                />
              </div>
            ) : (
              <div>
                <Field label="Bentuk badan usaha" htmlFor="selBentuk">
                  <Select id="selBentuk" value={S.bentuk} onChange={(e) => patch({ bentuk: e.target.value as Bentuk })}>
                    <option value="CV">CV (Persekutuan Komanditer)</option>
                    <option value="Firma">Firma</option>
                    <option value="Koperasi">Koperasi</option>
                    <option value="PT">PT (Perseroan Terbatas tertutup)</option>
                    <option value="PT_TBK">PT Terbuka (Tbk), saham publik ≥ 40%</option>
                    <option value="PT_PERORANGAN">Perseroan Perorangan (usaha mikro kecil)</option>
                    <option value="BUT">BUT (Bentuk Usaha Tetap)</option>
                  </Select>
                  <TermChips terms={[{ id: 'pt_tbk', text: 'PT Tbk' }, { id: 'perseroan_perorangan', text: 'Perseroan perorangan' }, { id: 'but', text: 'BUT' }, { id: 'tarif_badan', text: 'Tarif PPh Badan' }]} />
                </Field>

                <Field label="Bidang usaha badan" hint="Dipakai untuk menilai fasilitas Tax Allowance, Industri Pionir, dan Padat Karya.">
                  <SearchSelect
                    label="Bidang usaha badan"
                    value={S.kodeKBLI}
                    options={kbliOptions}
                    onChange={(kodeKBLI) => patch({ kodeKBLI })}
                    searchPlaceholder="Cari bidang usaha (mis. perdagangan, konstruksi, kuliner, perangkat lunak)…"
                    maxVisible={80}
                  />
                </Field>

                <MoneyField
                  id="omzetBadan"
                  label="Omzet bruto setahun"
                  value={S.omzetBadan}
                  onChange={(omzetBadan) => patch({ omzetBadan })}
                  min={0}
                  max={15_000_000_000}
                  step={25_000_000}
                  presets={OMZET_BADAN_PRESETS}
                  hint="Ketik angka peredaran bruto tahunan atau geser slider."
                />

                <PercentField
                  id="margin"
                  label="Perkiraan margin laba bersih komersial"
                  badge="asumsi"
                  info="margin_laba"
                  value={S.margin}
                  onChange={(margin) => patch({ margin })}
                  amountPreview={rp((S.omzetBadan * S.margin) / 100)}
                />

                <Field
                  label="Tahun pemakaian PPh Final UMKM"
                  htmlFor="selMasa"
                  info="final_umkm"
                  hint="Awalnya diisi tahun ke-1 sebagai asumsi; ubah bila berbeda. Batas waktu: PT maksimal 3 tahun, CV/Firma/Koperasi maksimal 4 tahun (PP 55/2022 Ps. 59)."
                >
                  <Select id="selMasa" value={S.masaTahun} onChange={(e) => patch({ masaTahun: Number(e.target.value) })}>
                    <option value={1}>Tahun ke-1 (aktif)</option>
                    <option value={2}>Tahun ke-2 (aktif)</option>
                    <option value={3}>Tahun ke-3 (batas akhir PT)</option>
                    <option value={4}>Tahun ke-4 (batas akhir CV / Firma / Koperasi)</option>
                    <option value={5}>Tahun ke-5 (kedaluwarsa untuk badan)</option>
                  </Select>
                </Field>
              </div>
            )}

            {S.tipe === 'OP' && s.hasBusinessOrFreelance && (
              <div className="mt-2">
                <PercentField
                  id="margin"
                  label="Perkiraan margin laba bersih usaha"
                  badge="asumsi"
                  info="margin_laba"
                  value={S.margin}
                  onChange={(margin) => patch({ margin })}
                  amountPreview={rp((s.omzetSampingan * S.margin) / 100)}
                />
                <p className="-mt-2 mb-4 text-[13px] text-muted">Dipakai hanya untuk memperkirakan pajak pada Skema Normal. Ganti dengan margin usaha Anda yang sebenarnya.</p>
              </div>
            )}

            {(S.tipe === 'BADAN' || s.hasBusinessOrFreelance) && (
              <div className="mt-2">
                <Field
                  label="Skema yang sedang Anda terapkan saat ini"
                  hint={
                    S.tipe === 'BADAN'
                      ? (S.skema === 'final' && !s.finalEligible
                        ? 'Fasilitas PPh Final 0,5% tidak lagi berlaku (kedaluwarsa atau omzet > Rp4,8 M). Wajib beralih ke Skema Normal.'
                        : 'Untuk badan usaha, perbandingan hanya antara PPh Final 0,5% (PP 55/2022) dan Skema Normal (NPPN khusus orang pribadi).')
                      : 'Berlaku untuk penghasilan dari kegiatan usaha atau pekerjaan bebas (jika ada).'
                  }
                >
                  <Seg
                    label="Skema yang sedang diterapkan"
                    value={S.tipe === 'BADAN' && S.skema === 'nppn' ? 'normal' : S.skema}
                    onChange={(skema: SkemaPilihan) => patch({ skema })}
                    options={[
                      { value: 'final', label: S.tipe === 'BADAN' && !s.finalEligible ? 'PPh Final 0,5% (kedaluwarsa)' : 'PPh Final 0,5%' },
                      { value: 'normal', label: 'Skema Normal' },
                      ...(S.tipe === 'OP' ? [{ value: 'nppn' as SkemaPilihan, label: 'NPPN (Norma)' }] : []),
                      { value: 'tidak', label: 'Belum tahu' },
                    ]}
                  />
                  <TermChips terms={[{ id: 'final_umkm', text: 'PPh Final 0,5%' }, { id: 'skema_normal', text: 'Skema Normal' }, ...(S.tipe === 'OP' ? [{ id: 'nppn', text: 'NPPN (Norma)' }] : [])]} />
                </Field>
              </div>
            )}
          </Card>

          {/* 3. TOPIK LAIN */}
          <TopicsCard n={3} />

          {/* 4. CEK KEPATUHAN */}
          <Card>
            <SectionHeading
              n={4}
              title="Cek kepatuhan Anda"
              desc={<>Pertanyaan disesuaikan untuk <b>{entitasLabel}</b>. Centang hanya jika kondisinya <b>sedang terjadi</b> pada Anda.</>}
              right={<span className="rounded-full bg-soft px-2.5 py-0.5 text-xs font-semibold text-wine">{visibleRisks.length} pertanyaan</span>}
            />
            <div className="space-y-1">
              {visibleRisks.map((rItem) => (
                <Check
                  key={rItem.id}
                  info={RISK_TERM[rItem.id]}
                  checked={!!S.risks[rItem.id]}
                  onChange={(v) => patch({ risks: { ...S.risks, [rItem.id]: v }, riskReviewed: true })}
                  title={rItem.t}
                  sub={(
                    <>
                      Rujukan: {rItem.ref} · Sanksi: {rItem.sanksiRingkas}
                      <Tech>
                        {' '}<Code>{rItem.code}</Code>{' '}
                        <span translate="no" className="inline-block rounded bg-[#faf0f4] px-1.5 py-0.5 font-mono text-xs font-medium text-wine">{rItem.targetLabel}</span>
                      </Tech>
                    </>
                  )}
                />
              ))}
              <Check
                checked={noneChecked}
                onChange={(v) => patch(v ? { risks: {}, riskReviewed: true } : { riskReviewed: false })}
                title="Tidak ada yang sedang terjadi pada saya"
                sub="Tandai ini bila Anda sudah membaca semua pertanyaan di atas dan tidak ada yang berlaku."
              />
            </div>
          </Card>
        </div>

        {/* KOLOM KANAN: HASIL */}
        <ResultPanel />
      </div>

      {/* BAR HASIL RINGKAS (HP / TABLET) */}
      <div className="no-print fixed inset-x-0 bottom-0 z-40 flex items-center justify-between gap-3 border-t border-line bg-white/95 px-4 py-2.5 shadow-[0_-4px_12px_rgba(0,0,0,.08)] backdrop-blur xl:hidden">
        <div className="min-w-0 text-[13px] leading-tight">
          <span className="block text-muted">Tingkat risiko</span>
          <b className={cn(!ready ? 'text-muted' : a.level === 'Tinggi' ? 'text-err' : a.level === 'Sedang' ? 'text-gold' : 'text-ok-text')}>
            {ready ? levelText : 'Isi data dulu'}
          </b>
        </div>
        <Btn size="sm" variant="wine" onClick={() => document.getElementById('hasil')?.scrollIntoView({ behavior: 'smooth', block: 'start' })}>
          Lihat hasil &darr;
        </Btn>
      </div>

      <StepFooter next={{ step: 2, text: 'Lanjut ke Langkah 2: Skema Hemat' }} nextDisabled={missing} />
    </section>
  )
}

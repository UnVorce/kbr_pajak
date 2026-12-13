import { useState } from 'react'
import { useCbrSearch, useProvenance } from '../api/hooks'
import type { CbrKlaster } from '../api/types'
import { CASES, ISU_OPTIONS, PROVENANCE_DOCS, ZONE_LABEL, type Isu } from '../lib/data'
import { LIMIT_PKP, coretaxCodes, rp } from '../lib/tax'
import { useApp } from '../state'
import { StepFooter } from './Layout'
import { Card, Code, Field, Input, Pill, Select, StepTitle, cn, useDebounced } from './ui'

/* ================= STEP 2: STRATEGI SKEMA ================= */
export function Step2Schemes() {
  const { profile: S, pemda, schemes: s, reasoning } = useApp()
  const r = reasoning.data?.estimasi_pajak?.rincian
  const bestName = s.best === 'final' ? 'PPh Final 0,5% (PP 55/2022)' : s.best === 'normal' ? 'Skema Normal Pembukuan' : 'Norma Penghitungan (NPPN)'

  return (
    <section className="pt-2">
      <StepTitle
        eyebrow="Tahap 2 dari 6 · Optimasi Fasilitas & Skema Hemat Legal"
        title="Komparasi Skema Pajak Paling Menguntungkan"
        lead="Berdasarkan profil penghasilan, zona Perda daerah, dan bentuk subjek pajak, sistem menghitung kewajiban pajak terutang per tahun secara komparatif untuk menemukan efisiensi pajak legal."
      />

      {/* CONTEXT BAR */}
      <div className="mb-5 flex flex-wrap items-center justify-between gap-3 rounded-xl border-[1.5px] border-line bg-[#faf8f8] px-4 py-3 text-[13px]">
        <div>
          <span className="font-mono text-[11px] uppercase tracking-wider text-muted">Profil Dianalisis:</span>
          <b className="ml-1.5">
            {S.tipe === 'OP'
              ? `WPOP (${s.utamaLabel}${s.sekunderLabel ? ' + ' + s.sekunderLabel : ''}, ${S.ptkp})`
              : `Badan Usaha (${S.bentuk}, Tahun ke-${S.masaTahun})`}
          </b>
        </div>
        <div>
          <span className="font-mono text-[11px] uppercase tracking-wider text-muted">Zona Perda NPPN:</span>
          <b className="ml-1.5 text-wine">{pemda.nama} ({ZONE_LABEL[pemda.zona] ?? pemda.zona})</b>
        </div>
        <div>
          <span className="font-mono text-[11px] uppercase tracking-wider text-muted">Total Omzet / Neto:</span>
          <b className="ml-1.5">{rp(S.tipe === 'OP' ? S.omzetOP : S.omzetBadan)}</b>
        </div>
        <Pill tone="ok">Terhemat: {s.best === 'final' ? 'PPh Final 0,5%' : s.best === 'normal' ? 'Skema Normal' : 'Norma NPPN'}</Pill>
      </div>

      {/* 3 SCHEME CARDS */}
      <div className="grid grid-cols-1 gap-5 md:grid-cols-3">
        <SchemeCard
          recommended={s.best === 'final'}
          title="PPh Final 0,5% (PP 55/2022 jo. PP 20/2026)"
          desc={s.finalReason}
          amount={s.finalEligible ? rp(s.finalTax) : '–'}
          extra={<p className="text-[13px] text-muted"><b>Status:</b> {s.finalEligible ? 'Layak Digunakan' : 'Didiskualifikasi'}.</p>}
          pill={<Pill tone={s.finalEligible ? 'ok' : 'bad'}>{s.finalEligible ? 'Praktis Cukup Pencatatan' : 'Tidak Boleh Dipakai'}</Pill>}
          foot={S.tipe === 'OP'
            ? 'Pekerjaan bebas didiskualifikasi berdasar Pasal 56(4) PP 55/2022.'
            : 'Berlaku batas waktu PP 55/2022 (PT: 3 tahun, CV/Firma/Koperasi: 4 tahun).'}
        />

        <SchemeCard
          recommended={s.best === 'normal'}
          title="Skema Normal (Pembukuan)"
          desc={s.normalDetail}
          amount={rp(s.normalTax)}
          extra={
            <>
              {S.tipe === 'OP' && s.isPegawai && (
                <p className="text-[13px] font-semibold text-wine">
                  Kurang Bayar Akhir (Ps. 29): {rp(s.kurangBayarNormal)} (setelah kredit 1721-A1 {rp(s.terTahunan)})
                </p>
              )}
              {typeof r?.penghematan_pasal_31e_idr === 'number' && (
                <p className="text-xs font-semibold text-ok-text">Penghematan Pasal 31E (SPARQL): {rp(r.penghematan_pasal_31e_idr)}</p>
              )}
            </>
          }
          pill={<Pill tone="ok">Wajib Pembukuan Lengkap</Pill>}
          foot="Pajak berbanding lurus dengan laba bersih riil. Kerugian usaha dapat dikompensasikan hingga 5 tahun."
        />

        <SchemeCard
          recommended={s.best === 'nppn'}
          title="Skema Norma (NPPN PER-17/2015)"
          desc={s.nppnDetail}
          amount={s.nppnEligible ? rp(s.nppnTax) : '–'}
          extra={S.tipe === 'OP' && s.isPegawai && (
            <p className="text-[13px] font-bold text-ok-text">
              PPh Kurang Bayar (Ps. 29): {rp(s.kurangBayarNppn)} (setelah kredit 1721-A1 {rp(s.terTahunan)})
            </p>
          )}
          pill={<Pill tone={s.nppnEligible ? 'ok' : 'bad'}>{s.nppnEligible ? 'Cukup Pencatatan Omzet' : 'Tidak Berhak (Khusus OP)'}</Pill>}
          foot="Wajib lapor pemberitahuan NPPN sebelum 31 Maret ke KPP."
        />
      </div>

      {/* RECO BANNER */}
      <div className="mt-6 rounded-2xl bg-bur p-6 text-mist">
        <h3 className="mb-2 text-lg font-bold">Keputusan Optimal: Memilih {bestName}</h3>
        <p className="mb-2.5 text-sm">
          Secara kalkulasi yuridis, zona wilayah <b>{pemda.nama}</b>, dan efisiensi arus kas, skema <b>{bestName}</b> menghasilkan beban pajak paling menguntungkan secara legal.
        </p>
        <ul className="list-disc space-y-1 pl-5 text-[13px] text-lt">
          <li>Estimasi selisih efisiensi penghematan pajak: <b className="text-white">{rp(s.diff)}</b> per tahun dibandingkan skema alternatif.</li>
          {S.tipe === 'OP' && s.isPegawai && (
            <li>Gaji pegawai telah dipotong PPh 21 oleh kantor sebesar <b className="text-white">{rp(s.terTahunan)}/tahun</b> (Bukti Potong 1721-A1) yang otomatis menjadi pengurang pajak terutang tahunan.</li>
          )}
          <li>Pastikan kepatuhan administrasi pendukung (pembukuan/pencatatan) sesuai dengan skema yang dipilih agar terhindar dari sanksi penetapan jabatan di kemudian hari.</li>
        </ul>
      </div>

      {/* COMPARISON MATRIX */}
      <Card className="mt-6 overflow-x-auto">
        <h3 className="mb-2 text-base font-bold">Matriks Perbandingan Skema Komprehensif</h3>
        <p className="mb-4 text-[13px] text-muted">
          Evaluasi silang karakteristik yuridis, kepatuhan administrasi, dan konsekuensi arus kas antara ketiga skema perpajakan:
        </p>
        <table className="w-full border-collapse text-[13px]">
          <thead>
            <tr className="bg-bur text-left text-mist">
              <th className="p-3">Dimensi Evaluasi</th>
              <th className="p-3">PPh Final 0,5% (PP 55/2022 jo. PP 20/2026)</th>
              <th className="p-3">Skema Normal (Pembukuan / Ps. 31E)</th>
              <th className="p-3">Norma Penghitungan (NPPN PER-17/2015)</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            <tr>
              <td className="p-3 font-bold">Dasar Pengenaan Pajak (DPP)</td>
              <td className="p-3">Peredaran bruto bulanan (dikurangi Rp500 Juta untuk OP)</td>
              <td className="p-3">Penghasilan Kena Pajak (Laba neto komersial &plusmn; koreksi fiskal)</td>
              <td className="p-3">Peredaran bruto &times; persentase norma Perda (20%–50%) &minus; PTKP</td>
            </tr>
            <tr>
              <td className="p-3 font-bold">Kewajiban Administrasi</td>
              <td className="p-3">Cukup pencatatan peredaran bruto sederhana</td>
              <td className="p-3">Wajib pembukuan penuh (Neraca &amp; Laba Rugi sesuai SAK)</td>
              <td className="p-3">Wajib pencatatan peredaran dan lapor pemberitahuan NPPN sebelum 31 Maret</td>
            </tr>
            <tr>
              <td className="p-3 font-bold">Perlakuan Kerugian Usaha</td>
              <td className="p-3">Pajak tetap terutang walau usaha rugi (tidak ada kompensasi)</td>
              <td className="p-3">Kerugian fiskal dapat dikompensasikan hingga 5 tahun</td>
              <td className="p-3">Tidak dapat mengompensasikan kerugian fiskal</td>
            </tr>
            <tr>
              <td className="p-3 font-bold">Potensi Sanksi Pemeriksaan</td>
              <td className="p-3">Rendah (selama seluruh omzet dilaporkan)</td>
              <td className="p-3">Sedang–Tinggi (risiko koreksi biaya fiskal dan faktur)</td>
              <td className="p-3">Sedang (uji kepatuhan klasifikasi KBLI dan batas waktu izin NPPN)</td>
            </tr>
            <tr>
              <td className="p-3 font-bold">Rujukan Regulasi Resmi</td>
              <td className="p-3"><Code>PP-2022-55#BT/56</Code> jo. <Code>PP-2026-20#BT/12</Code></td>
              <td className="p-3"><Code>UU-1983-7#BT/31E</Code> jo. <Code>UU-1983-7#BT/17</Code></td>
              <td className="p-3"><Code>PER-2015-17#BT/3</Code> jo. <Code>UU-1983-7#BT/14</Code></td>
            </tr>
          </tbody>
        </table>
      </Card>

      <StepFooter
        prev={{ step: 1, text: 'Kembali ke Tahap 1: Asesmen Profil' }}
        label="Langkah 2 dari 6 · Optimasi Skema"
        next={{ step: 3, text: 'Lanjut ke Tahap 3: Kewajiban & Kalender' }}
      />
    </section>
  )
}

function SchemeCard({
  recommended, statusLabel, statusTone = 'info', title, desc, amount, extra, pill, foot, analysis,
}: {
  recommended: boolean
  statusLabel?: string
  statusTone?: 'ok' | 'bad' | 'info'
  title: string
  desc: string
  amount: string
  extra?: React.ReactNode
  pill: React.ReactNode
  foot: string
  analysis?: {
    syarat: string
    fakta: string
    hasil: string
    konsekuensi: string
    risiko: string
  }
}) {
  return (
    <div className={cn(
      'relative flex flex-col rounded-2xl border p-6',
      recommended ? 'border-2 border-wine bg-[#faf5f8] shadow-md' : 'border-line bg-card',
    )}>
      <div className="mb-2 flex flex-wrap items-center gap-1.5">
        {recommended && (
          <span className="inline-block rounded-full bg-wine px-3 py-1 font-mono text-[10px] font-bold uppercase tracking-wider text-mist">
            REKOMENDASI PALING HEMAT
          </span>
        )}
        {statusLabel && <Pill tone={statusTone}>{statusLabel}</Pill>}
      </div>
      <h3 className="mb-2 text-lg font-bold">{title}</h3>
      <p className="mb-2 text-[13px] text-muted">{desc}</p>
      <div className="my-2.5 text-[28px] font-extrabold tracking-tight text-wine">
        {amount} <span className="text-[13px] font-normal text-muted">/ tahun</span>
      </div>
      {extra}
      {analysis && (
        <details className="my-2 rounded-lg border border-line bg-white p-2.5 text-xs">
          <summary className="cursor-pointer font-bold text-wine select-none">Lihat Hasil Analisis</summary>
          <div className="mt-2 space-y-1.5 border-t border-line pt-2 text-[11.5px] leading-snug text-muted">
            <div><b className="text-ink">Persyaratan:</b> {analysis.syarat}</div>
            <div><b className="text-ink">Fakta Pengguna:</b> {analysis.fakta}</div>
            <div><b className="text-ink">Hasil Evaluasi:</b> {analysis.hasil}</div>
            <div><b className="text-ink">Konsekuensi:</b> {analysis.konsekuensi}</div>
            <div><b className="text-ink">Risiko:</b> {analysis.risiko}</div>
          </div>
        </details>
      )}
      <div className="mt-auto border-t border-[#e0dbde] pt-3 text-xs">
        {pill}
        <p className="mt-1.5 text-[11px] text-muted">{foot}</p>
      </div>
    </div>
  )
}

/* ================= STEP 3: KEWAJIBAN & KALENDER ================= */
export function Step3Compliance() {
  const { profile: S, schemes: s } = useApp()
  const omzet = S.tipe === 'OP' ? S.omzetOP : S.omzetBadan
  const isOver = omzet > LIMIT_PKP
  const needBook = S.tipe === 'BADAN' || isOver || s.best === 'normal'
  const sptForm = S.tipe === 'BADAN'
    ? 'Formulir SPT 1771'
    : (s.isFreelance || s.isUsahawan || s.isMultiStream) ? 'Formulir SPT 1770' : 'Formulir SPT 1770 S'

  return (
    <section className="pt-2">
      <StepTitle
        eyebrow="Tahap 3 dari 6 · Inferensi Kewajiban Hukum & Kalender Tenggat"
        title="Kewajiban Pokok & Kalender Kepatuhan Pajak"
        lead="Sistem menurunkan secara otomatis kewajiban hukum yang mengikat Wajib Pajak sesuai omzet, status multi-pekerjaan, dan bentuk badan, lengkap dengan tenggat waktu resmi untuk mencegah sanksi keterlambatan."
      />

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        <Card className="lg:col-span-5">
          <h3 className="mb-3.5 text-lg font-bold">Status Kewajiban Yuridis</h3>
          <StatRow
            title="Kewajiban Pengukuhan PKP"
            sub={
              isOver
                ? 'Omzet melampaui Rp4,8 Miliar: wajib mendaftarkan diri sebagai PKP serta memungut/menyetor PPN (SPT Masa PPN dilaporkan akhir bulan berikutnya).'
                : 'Omzet masih di bawah Rp4,8 Miliar. Tidak diwajibkan memungut PPN 11%.'
            }
            pill={<Pill tone={isOver ? 'bad' : 'ok'}>{isOver ? 'WAJIB PKP' : 'Non-PKP (Fasilitas Bebas)'}</Pill>}
          />
          <StatRow
            title="Kewajiban Pembukuan vs Pencatatan"
            sub={
              S.tipe === 'BADAN'
                ? 'Seluruh Wajib Pajak Badan wajib menyelenggarakan pembukuan penuh (Pasal 28 UU KUP).'
                : needBook
                  ? 'Omzet OP > Rp4,8 Miliar atau memilih Skema Normal wajib pembukuan lengkap.'
                  : 'OP omzet ≤ Rp4,8 Miliar diperbolehkan cukup menyelenggarakan pencatatan sederhana.'
            }
            pill={<Pill tone={S.tipe === 'OP' && needBook ? 'bad' : 'ok'}>{needBook ? 'Wajib Pembukuan' : 'Boleh Pencatatan'}</Pill>}
          />
          <StatRow
            title="Kewajiban Pemotong / Pemungut Pajak"
            sub="Apabila membayarkan objek yang dipotong/dipungut (PPh 21, PPh 23, PPh 4(2))"
            pill={<Pill>Wajib Potput</Pill>}
          />
          <StatRow
            title="Formulir SPT Tahunan"
            sub={
              S.tipe === 'BADAN'
                ? 'Wajib Pajak Badan Usaha Dalam Negeri.'
                : sptForm === 'Formulir SPT 1770'
                  ? 'Wajib Pajak OP yang memiliki penghasilan dari usaha atau pekerjaan bebas.'
                  : 'Wajib Pajak OP pegawai tetap dari satu atau lebih pemberi kerja.'
            }
            pill={<Pill tone="ok">{sptForm}</Pill>}
          />
        </Card>

        <Card className="lg:col-span-7">
          <h3 className="mb-3.5 text-lg font-bold">Kalender Kepatuhan &amp; Tenggat Waktu Resmi</h3>
          <div className="space-y-3">
            <DeadlineCard
              day="15"
              mo="Bulanan"
              title={
                s.finalEligible && (s.best === 'final' || S.skema === 'final')
                  ? 'Penyetoran Pajak Bulanan (PPh Final UMKM 0,5% / PPh 21 TER)'
                  : 'Penyetoran Pajak Bulanan (PPh Pasal 25 / PPh 21 TER)'
              }
              desc="Paling lambat tanggal 15 bulan berikutnya setelah masa pajak berakhir via Kode Billing Coretax (PMK 81/2024)."
            />
            <DeadlineCard
              day="20"
              mo="Bulanan"
              title="Pelaporan SPT Masa Unifikasi & PPh Pasal 21"
              desc="Paling lambat tanggal 20 bulan berikutnya (PPN dilaporkan akhir bulan berikutnya jika PKP) (UU KUP Ps. 3)."
            />
            <DeadlineCard
              day={S.tipe === 'OP' ? '31' : '30'}
              mo={S.tipe === 'OP' ? 'Mar' : 'Apr'}
              dark
              title={S.tipe === 'OP' ? `Pelaporan SPT Tahunan Orang Pribadi (${sptForm})` : 'Pelaporan SPT Tahunan PPh Badan (Formulir 1771)'}
              desc={
                S.tipe === 'OP'
                  ? 'Paling lambat 3 bulan setelah akhir tahun pajak (31 Maret). Denda keterlambatan: Rp100.000 (UU KUP Ps. 7 ayat (1)).'
                  : 'Paling lambat 4 bulan setelah akhir tahun pajak (30 April). Denda keterlambatan: Rp1.000.000 (UU KUP Ps. 7 ayat (1)).'
              }
            />
          </div>
        </Card>
      </div>

      <StepFooter
        prev={{ step: 2, text: 'Kembali ke Tahap 2: Skema Pajak' }}
        label="Langkah 3 dari 6 · Kewajiban & Kalender"
        next={{ step: 4, text: 'Lanjut ke Tahap 4: Yurisprudensi CBR' }}
      />
    </section>
  )
}

const StatRow = ({ title, sub, pill }: { title: string; sub: string; pill: React.ReactNode }) => (
  <div className="mb-2.5 flex items-center justify-between gap-3 rounded-[10px] border border-line bg-white px-4 py-3">
    <div><b className="text-sm">{title}</b><p className="m-0 text-xs text-muted">{sub}</p></div>
    {pill}
  </div>
)

const DeadlineCard = ({ day, mo, title, desc, dark }: { day: string; mo: string; title: string; desc: string; dark?: boolean }) => (
  <div className="flex items-center gap-4 rounded-xl border border-line bg-white px-4 py-3.5">
    <div className={cn('flex h-[60px] w-[60px] shrink-0 flex-col items-center justify-center rounded-[10px] font-extrabold text-mist', dark ? 'bg-bur' : 'bg-wine')}>
      <span className="text-xl leading-none">{day}</span>
      <span className="text-[10px] uppercase tracking-wider">{mo}</span>
    </div>
    <div>
      <b className="mb-0.5 block text-sm">{title}</b>
      <p className="m-0 text-xs text-muted">{desc}</p>
    </div>
  </div>
)

/* ================= STEP 4: YURISPRUDENSI CBR ================= */
const CBR_KLASTER_OPTIONS: Array<{ value: CbrKlaster | ''; label: string }> = [
  { value: '', label: 'Semua Klaster (284 Putusan)' },
  { value: 'pph_badan', label: 'PPh Badan' },
  { value: 'pph_potput', label: 'PPh PotPut (21/23/26/4(2))' },
  { value: 'ppn', label: 'PPN & Faktur Pajak' },
  { value: 'kup_gugatan', label: 'KUP & Gugatan' },
  { value: 'pbb', label: 'PBB / Pajak Daerah' },
  { value: 'kepabeanan_cukai', label: 'Kepabeanan & Cukai' },
]

const CBR_QUICK_QUERIES = [
  'koreksi biaya promosi',
  'pph final umkm',
  'faktur pajak ppn',
  'sanksi administrasi',
]

export function Step4CBR() {
  const { profile: S, patch, assessment: a, backendOnline } = useApp()
  const myRisks = a.fired.map((r) => r.id)
  const [cbrQ, setCbrQ] = useState('')
  const [cbrKlaster, setCbrKlaster] = useState<CbrKlaster | ''>('')
  const debCbrQ = useDebounced(cbrQ, 350)
  const cbrSearch = useCbrSearch(debCbrQ, cbrKlaster, backendOnline)

  const scored = CASES.map((c) => {
    const typeSim = c.tipe === S.tipe ? 1 : 0
    const issueSim = c.isu === S.isu ? 1 : 0
    const intersect = c.f.filter((x) => myRisks.includes(x)).length
    const union = new Set([...c.f, ...myRisks]).size || 1
    const totalSim = 0.5 * typeSim + 0.25 * issueSim + 0.25 * (intersect / union)
    return { c, totalSim, sameType: c.tipe === S.tipe }
  }).sort((x, y) => Number(y.sameType) - Number(x.sameType) || y.totalSim - x.totalSim)

  const queryReady = debCbrQ.trim().length >= 3
  const cbrResults = cbrSearch.data?.results ?? []

  return (
    <section className="pt-2">
      <StepTitle
        eyebrow="Tahap 4 dari 6 · Case-Based Reasoning Yurisprudensi"
        title="Belajar dari Putusan Riil Pengadilan Pajak & SEMA"
        lead="Untuk situasi sengketa yang ambigu, mesin CBR mencocokkan profil entitasmu terhadap 284 putusan riil Pengadilan Pajak dan SEMA Mahkamah Agung, menampilkan ratio decidendi dan bukti kunci penentu kemenangan."
      />

      {backendOnline && (
        <Card className="mb-5">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-[0.06em] text-wine">
                Pencarian 284 Putusan Pengadilan Pajak (Live Backend CBR)
              </p>
              <p className="text-[12px] text-muted">
                Cari langsung dari korpus lengkap 284 putusan di backend menggunakan gabungan BM25, klaster, dan kemiripan regulasi.
              </p>
            </div>
            <Pill tone="info">
              {cbrSearch.isFetching
                ? 'Mencari...'
                : queryReady && cbrSearch.data
                  ? `${cbrSearch.data.count} putusan ditemukan`
                  : '284 putusan siap dicari'}
            </Pill>
          </div>

          <div className="grid grid-cols-1 gap-3 md:grid-cols-[1.5fr_1fr]">
            <Field label="Kata Kunci Sengketa (minimal 3 karakter)" htmlFor="cbr-q">
              <Input
                id="cbr-q"
                value={cbrQ}
                onChange={(e) => setCbrQ(e.target.value)}
                placeholder="Contoh: koreksi biaya promosi, faktur pajak, PPh 23..."
              />
            </Field>
            <Field label="Filter Klaster Sengketa" htmlFor="cbr-klaster">
              <Select
                id="cbr-klaster"
                value={cbrKlaster}
                onChange={(e) => setCbrKlaster(e.target.value as CbrKlaster | '')}
              >
                {CBR_KLASTER_OPTIONS.map((opt) => (
                  <option key={opt.value || 'all'} value={opt.value}>{opt.label}</option>
                ))}
              </Select>
            </Field>
          </div>

          <div className="mt-3 flex flex-wrap items-center gap-1.5">
            <span className="text-[11px] font-semibold text-muted">Contoh kueri cepat:</span>
            {CBR_QUICK_QUERIES.map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => setCbrQ(q)}
                className={cn(
                  'rounded-full border px-2.5 py-1 text-[11px] font-semibold transition',
                  cbrQ === q
                    ? 'border-wine bg-wine text-white'
                    : 'border-line bg-soft text-ink hover:border-wine/40',
                )}
              >
                {q}
              </button>
            ))}
          </div>

          {cbrSearch.isError && (
            <p className="mt-3 rounded-lg border border-gold-border bg-gold-bg px-3 py-2 text-[12px] text-gold">
              Gagal mengambil hasil pencarian dari backend CBR. Anda tetap dapat melihat 6 putusan perwakilan di bawah.
            </p>
          )}

          {queryReady && !cbrSearch.isFetching && !cbrSearch.isError && cbrResults.length === 0 && (
            <p className="mt-3 rounded-lg border border-line bg-soft px-3 py-2 text-[12px] text-muted">
              Tidak ada putusan yang cocok untuk kueri "{debCbrQ}". Coba kata kunci lain atau ubah filter klaster.
            </p>
          )}

          {cbrResults.length > 0 && (
            <div className="mt-4 flex flex-col gap-3">
              {cbrResults.map((m) => (
                <div key={m.case_id} className="rounded-xl border border-line bg-soft p-3.5">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div className="min-w-0 flex-1">
                      <p className="text-[11px] font-bold uppercase tracking-[0.05em] text-wine">
                        {m.case_id} · {m.putusan_nomor}
                      </p>
                      <p className="mt-0.5 text-[14px] font-bold text-ink">
                        {m.jenis_pajak} {m.tahun_pajak ? `(${m.tahun_pajak})` : ''} · {m.klaster}
                      </p>
                    </div>
                    <div className="flex shrink-0 flex-wrap items-center gap-1.5">
                      <Pill tone={m.amar_kategori?.toLowerCase().includes('tolak') ? 'bad' : 'ok'}>{m.amar_kategori}</Pill>
                      <Pill tone="info">Skor {(m.similarity_score * 100).toFixed(0)}%</Pill>
                    </div>
                  </div>
                  <div className="mt-1.5 text-[11.5px] text-muted">
                    Subjek Evaluasi: <b>{S.tipe}</b> · Sumber: <span className="font-mono text-ink">{m.putusan_nomor}</span>
                  </div>
                  <p className="mt-2 text-[12.5px] leading-relaxed text-ink">
                    <strong className="font-semibold">Pokok Sengketa:</strong> {m.pokok_sengketa}
                  </p>
                  <div className="mt-2 rounded-lg bg-white p-2.5 text-[12px] leading-relaxed text-muted">
                    <b className="mb-0.5 block text-bur">Ratio Decidendi / Pertimbangan Majelis Hakim:</b>
                    {(() => {
                      const raw = (m.pertimbangan_majelis || '').trim().replace(/^[:;\-–—.\s]+/, '')
                      if (raw.length < 25) {
                        return `Majelis Hakim memutus ${m.amar_kategori || 'putusan'} atas sengketa ${m.jenis_pajak} (${m.putusan_nomor}). Ringkasan pertimbangan lengkap tersedia pada dokumen putusan resmi di bawah.`
                      }
                      const txt = raw.charAt(0).toUpperCase() + raw.slice(1)
                      if (/[.;]$/.test(txt) && !/\d\.$/.test(txt)) return txt
                      let lastBreak = -1
                      for (const match of txt.matchAll(/(?<!\d)[.;](?=\s|$)/g)) {
                        if (match.index !== undefined) lastBreak = match.index
                      }
                      return lastBreak > 80 ? txt.slice(0, lastBreak + 1) : `${txt}...`
                    })()}
                  </div>
                  <details className="mt-2 rounded-lg border border-line bg-white p-2 text-[11.5px]">
                    <summary className="cursor-pointer font-bold text-wine select-none">Mengapa Kasus Ini Relevan?</summary>
                    <ul className="mt-1.5 list-disc space-y-1 pl-4 text-muted">
                      <li><b>Kecocokan Klaster &amp; Isu:</b> Cocok dengan kueri dan klaster <Code>{m.klaster}</Code> (Skor {(m.similarity_score * 100).toFixed(0)}%).</li>
                      <li><b>Catatan:</b> Putusan terdahulu merupakan bahan pembanding dan pembelajaran, bukan jaminan hasil perkara yang sama.</li>
                    </ul>
                  </details>
                  {m.source_url && (
                    <p className="mt-2 text-[11px]">
                      <a
                        href={m.source_url}
                        target="_blank"
                        rel="noreferrer"
                        className="font-semibold text-wine underline"
                      >
                        Lihat sumber putusan →
                      </a>
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </Card>
      )}

      {!backendOnline && (
        <>
          <Card className="mb-5 max-w-[640px]">
            <Field label="Fokus Isu Sengketa Pajak (Mode Offline — 6 Putusan Perwakilan)" htmlFor="isu">
          <Select id="isu" value={S.isu} onChange={(e) => patch({ isu: e.target.value as Isu })}>
            {ISU_OPTIONS.map((o) => <option key={o.value} value={o.value}>{o.label}</option>)}
          </Select>
        </Field>
      </Card>

      <div className="grid grid-cols-1 gap-5 md:grid-cols-3">
        {scored.slice(0, 3).map(({ c, totalSim }, idx) => {
          const pct = Math.round(totalSim * 100)
          const tone = c.hasil === 'Dikabulkan Seluruhnya' ? 'ok' : c.hasil === 'Ditolak' ? 'bad' : 'warn'
          return (
            <Card key={c.id} className="flex flex-col">
              <div className="flex items-center justify-between gap-2">
                <Code>{c.id}{idx === 0 ? ' · Kemiripan Tertinggi' : ''}</Code>
                <b className="text-[22px] text-wine">{pct}%</b>
              </div>
              <div className="my-2 h-1.5 overflow-hidden rounded bg-soft">
                <i className="block h-full bg-wine" style={{ width: `${pct}%` }} />
              </div>
              <h4 className="my-2 text-[15px] font-bold leading-snug">{c.judul}</h4>
              <div className="mb-2 space-y-1 text-xs text-muted">
                <div className="flex flex-wrap items-center gap-1.5">
                  <Pill tone={tone}>{c.hasil}</Pill>
                  <span>· Subjek: <b>{c.tipe}</b></span>
                </div>
                <div className="text-[11px] leading-snug text-muted">
                  Sumber: <span className="font-mono font-medium text-ink break-words">{c.ref}</span>
                </div>
              </div>
              <div className="my-2 rounded-lg bg-soft p-3 text-xs leading-relaxed">
                <b className="mb-0.5 block text-bur">Ratio Decidendi Majelis Hakim:</b>
                {c.rasio}
              </div>
              <p className="my-1.5 text-xs"><b>Pola Argumen Kunci:</b> {c.arg}</p>
              <p className="mt-auto pt-1 text-xs font-medium text-wine"><b>Alat Bukti Penentu:</b> {c.bukti}</p>
              <details className="mt-2 rounded-lg border border-line bg-[#faf8f9] p-2 text-[11.5px]">
                <summary className="cursor-pointer font-bold text-wine select-none">Mengapa Kasus Ini Relevan?</summary>
                <ul className="mt-1.5 list-disc space-y-1 pl-4 text-muted">
                  <li><b>Kesamaan Subjek:</b> {c.tipe === S.tipe ? `Sama-sama berstatus ${S.tipe}` : `Pembanding lintas subjek (${c.tipe} vs ${S.tipe})`}.</li>
                  <li><b>Kesamaan Isu:</b> {c.isu === S.isu ? 'Sesuai dengan fokus isu sengketa yang Anda pilih.' : 'Memiliki irisan pola risiko kepatuhan yang serupa.'}</li>
                  <li><b>Catatan:</b> Putusan terdahulu merupakan bahan pembanding dan pembelajaran, bukan jaminan hasil perkara yang sama.</li>
                </ul>
              </details>
            </Card>
          )
        })}
          </div>
        </>
      )}

      <StepFooter
        prev={{ step: 3, text: 'Kembali ke Tahap 3: Kewajiban & Kalender' }}
        label="Langkah 4 dari 6 · Yurisprudensi CBR"
        next={{ step: 5, text: 'Lanjut ke Tahap 5: Playbook Coretax' }}
      />
    </section>
  )
}

/* ================= STEP 5: PLAYBOOK CORETAX ================= */
export function Step5Coretax() {
  const { profile: S, schemes: s } = useApp()
  const { kap, kjs, label } = coretaxCodes(S, s.best)
  const bayar = s.best === 'final' ? s.finalTax : s.best === 'normal' ? (s.kurangBayarNormal || s.normalTax) : (s.kurangBayarNppn || s.nppnTax)

  return (
    <section className="pt-2">
      <StepTitle
        eyebrow="Tahap 5 dari 6 · Preskripsi Operasional Coretax"
        title="Playbook Prosedur Pembayaran & Pelaporan Coretax"
        lead="Panduan langkah demi langkah penggunaan sistem Coretax DJP. Modul ini menyajikan Kode Akun Pajak (KAP) dan Kode Jenis Setor (KJS) yang tepat secara otomatis sesuai skema pilihanmu."
      />

      <Card className="mb-5 border-wine bg-[#faf8f8]">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <b className="text-base text-wine">Konfigurasi Pembayaran Coretax Aktif</b>
            <p className="m-0 text-[13px] text-muted">Berdasarkan rekomendasi sistem ({label}), parameter pembayaran billing Coretax Anda adalah:</p>
          </div>
          <div className="inline-flex items-center gap-3 rounded-lg bg-ink px-3.5 py-1.5 font-mono text-xs text-mist">
            <span className="text-lt">KAP:</span><b className="text-[#ffe0ed]">{kap}</b>
            <span className="ml-2 text-lt">KJS:</span><b className="text-[#ffe0ed]">{kjs}</b>
          </div>
        </div>
      </Card>

      <div className="space-y-3.5">
        <CoretaxStep n={1} active title="Akses Portal Wajib Pajak Coretax DJP & Autentikasi"
          desc="Login ke portal Coretax menggunakan NIK / NPWP 16 digit dan kata sandi akun pajak terpadu. Pastikan Sertifikat Elektronik / Digital ID aktif untuk penandatanganan SPT.">
          <Pill tone="ok">Menu: Portal DJP &gt; Akun Wajib Pajak</Pill>
        </CoretaxStep>

        <CoretaxStep n={2} active title="Pembuatan Kode Billing di Modul Pembayaran Coretax"
          desc="Buka modul Payment / e-Billing. Pilih jenis pajak sesuai rekomendasi skema:">
          <div className="mt-2 rounded-[10px] bg-soft px-3.5 py-3 text-[13px]">
            <div className="mb-1 flex flex-wrap justify-between gap-2">
              <b>Kode Akun Pajak (KAP): <Code>{kap}</Code></b>
              <b>Kode Jenis Setor (KJS): <Code>{kjs}</Code></b>
            </div>
            <p className="m-0 text-xs text-muted">
              Keterangan: {label}. Estimasi kurang bayar tahunan terhitung: <b className="text-ink">{rp(bayar)} / tahun</b>
              {s.best === 'normal' && bayar > 0 ? ` (atau estimasi angsuran bulanan Ps. 25: ${rp(Math.round(bayar / 12))} / bln)` : ''}.
            </p>
          </div>
        </CoretaxStep>

        <CoretaxStep n={3} title="Penyetoran Pajak Terutang via Bank Persepsi / Pos"
          desc="Lakukan pembayaran menggunakan Kode Billing 15 digit via ATM, Mobile Banking, Internet Banking, atau Teller Bank/Kantor Pos sebelum tanggal 15 bulan berikutnya.">
          <Pill>Simpan Bukti Penerimaan Negara (BPN) yang memuat NTPN</Pill>
        </CoretaxStep>

        <CoretaxStep n={4} title="Validasi NTPN di Taxpayer Account Ledger (Buku Besar Pajak)"
          desc="Masuk ke menu My Account > Taxpayer Ledger. Pastikan Nomor Transaksi Penerimaan Negara (NTPN) telah tersinkronisasi otomatis di buku besar perpajakan Coretax." />

        <CoretaxStep n={5} title="Pelaporan SPT Masa Unifikasi / SPT Tahunan"
          desc={
            S.tipe === 'OP'
              ? 'Lapor SPT Masa Unifikasi paling lambat tanggal 20 bulan berikutnya (jika ada pemotongan/pemungutan), dan lapor SPT Tahunan Orang Pribadi (Formulir 1770) paling lambat 31 Maret melalui menu Filing Coretax.'
              : 'Lapor SPT Masa Unifikasi paling lambat tanggal 20 bulan berikutnya, serta lapor SPT Tahunan PPh Badan (Formulir 1771) paling lambat 30 April dengan melampirkan Laporan Keuangan Neraca & Laba Rugi.'
          } />
      </div>

      <StepFooter
        prev={{ step: 4, text: 'Kembali ke Tahap 4: Yurisprudensi CBR' }}
        label="Langkah 5 dari 6 · Playbook Coretax"
        next={{ step: 6, text: 'Lanjut ke Tahap 6: Rantai Dasar Hukum' }}
      />
    </section>
  )
}

function CoretaxStep({ n, active, title, desc, children }: { n: number; active?: boolean; title: string; desc: string; children?: React.ReactNode }) {
  return (
    <div className={cn('flex items-start gap-4 rounded-[14px] border-[1.5px] p-4', active ? 'border-wine bg-[#faf8f8]' : 'border-line bg-card')}>
      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-wine text-[15px] font-extrabold text-mist">{n}</div>
      <div className="min-w-0 flex-1">
        <h4 className="mb-1 text-base font-bold">{title}</h4>
        <p className="mb-1.5 text-[13px] text-muted">{desc}</p>
        {children}
      </div>
    </div>
  )
}

/* ================= STEP 6: DASAR HUKUM & SPARQL PROVENANCE ================= */
export function Step6Provenance() {
  const { cite, backendOnline, pemda, profile: S, reasoning } = useApp()
  const [q, setQ] = useState('')
  const debQ = useDebounced(q, 350)
  const provQ = useProvenance(debQ, backendOnline)

  return (
    <section className="pt-2">
      <StepTitle
        eyebrow="Tahap 6 dari 6 · Transparansi Hukum & Explainable Provenance"
        title="Rantai Dasar Hukum & Locator Regulasi Resmi"
        lead="Setiap formula, batas angka, dan aturan inferensi dalam sistem ini tertaut langsung ke naskah regulasi konsolidasi resmi perpajakan nasional dan Perda setempat. Klik tombol pasal untuk membaca teks aslinya."
      />

      {/* BANNER */}
      <div className="mb-5 rounded-[14px] border-[1.5px] border-line bg-[#faf8f8] p-5">
        <div className="mb-2.5 flex items-center gap-3">
          <span className="rounded-md bg-wine px-2.5 py-1 text-xs font-bold text-white">BEBAS HALUSINASI</span>
          <b className="text-[15px]">Arsitektur Provenance Hukum Kanonik</b>
        </div>
        <p className="mb-3 text-[13px] leading-relaxed text-muted">
          Sistem reasoning tidak menggunakan model probabilitas generatif bebas tanpa rujukan, melainkan mengikat setiap aturan penentuan pajak pada klausul pasal, ayat, dan lampiran regulasi perpajakan yang diverifikasi validitas yuridisnya.
        </p>
        <div className="grid grid-cols-1 gap-3 text-xs sm:grid-cols-3">
          <div className="rounded-lg border border-[#e0dbde] bg-white px-3.5 py-2.5">
            <span className="block text-muted">Hierarki Regulasi</span>
            <b>UU &gt; PP &gt; PMK &gt; PER DJP &gt; PERDA</b>
          </div>
          <div className="rounded-lg border border-[#e0dbde] bg-white px-3.5 py-2.5">
            <span className="block text-muted">Status Judicial Review</span>
            <b className="text-ok-text">100% Inkracht / Berlaku Aktif</b>
          </div>
          <div className="rounded-lg border border-[#e0dbde] bg-white px-3.5 py-2.5">
            <span className="block text-muted">Preseden Peradilan</span>
            <b className="text-wine">284 Putusan Pengadilan Pajak</b>
          </div>
        </div>
      </div>

      {/* JEJAK KEPUTUSAN SISTEM (REASONING TRACE) */}
      <Card className="mb-5 border-wine bg-[#faf8f9]">
        <h3 className="mb-2 text-base font-bold text-wine">Jejak Keputusan Sistem (Reasoning Trace)</h3>
        <ol className="list-decimal space-y-1.5 pl-5 text-xs text-ink">
          <li>
            <b>Fakta Pengguna:</b> Subjek <Code>{S.tipe}</Code> · Domisili <b>{pemda.nama}</b> · Omzet/Bruto aktif yang dievaluasi.
          </li>
          <li>
            <b>Konsep Ontologi Terklasifikasi:</b>{' '}
            {reasoning.data?.inferred_classes?.length
              ? reasoning.data.inferred_classes.map((c) => <span key={c} className="mr-1 inline-block"><Code>{c}</Code></span>)
              : <span className="text-muted">(Hubungkan backend HermiT untuk melihat daftar kelas ontologi hasil inferensi)</span>}
          </li>
          <li>
            <b>Aturan &amp; Kewajiban yang Diperiksa:</b>{' '}
            {reasoning.data
              ? `${reasoning.data.tarif.length} Tarif, ${reasoning.data.fasilitas.length} Fasilitas, ${reasoning.data.kewajiban.length} Kewajiban, ${reasoning.data.sanksi.length} Risiko Sanksi.`
              : 'Evaluasi lokal aktif.'}
          </li>
          <li>
            <b>Dasar Hukum:</b> Klik tombol <b>&ldquo;Lihat Pasal&rdquo;</b> pada tabel di bawah atau gunakan pencarian SPARQL untuk membuka kutipan verbatim resmi.
          </li>
        </ol>
      </Card>

      {backendOnline && (
        <Card className="mb-5">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-[0.06em] text-wine">
                Pencarian Provenance Aturan (SPARQL Live · 12.921 Aturan)
              </p>
              <p className="text-[12px] text-muted">
                Telusuri kutipan naskah pasal resmi di graf RDF ontologi berdasarkan kata kunci (mis. Pasal 31E, PP 55, PMK 131, PBB-P2, sanksi).
              </p>
            </div>
            <Pill tone="info">
              {provQ.isFetching
                ? 'Menjalankan SPARQL...'
                : debQ.trim().length >= 2 && provQ.data
                  ? `${provQ.data.count} aturan cocok`
                  : 'Ketik min. 2 karakter'}
            </Pill>
          </div>
          <div className="flex flex-wrap gap-2">
            <div className="min-w-[240px] flex-1">
              <Input
                id="sparql-q"
                value={q}
                onChange={(e) => setQ(e.target.value)}
                placeholder="Cari teks aturan/pasal di SPARQL (mis. 31E, UMKM, PKP, PBB)..."
              />
            </div>
            {['31E', 'UMKM', 'PMK 131', 'PBB'].map((kw) => (
              <button
                key={kw}
                type="button"
                onClick={() => setQ(kw)}
                className={cn(
                  'rounded-full border px-3 py-1 text-[11px] font-semibold transition',
                  q === kw ? 'border-wine bg-wine text-white' : 'border-line bg-soft text-ink hover:border-wine/40',
                )}
              >
                {kw}
              </button>
            ))}
          </div>
          {provQ.isError && (
            <p className="mt-2.5 text-xs text-err">Gagal menjalankan kueri SPARQL ke backend.</p>
          )}
          {debQ.trim().length >= 2 && !provQ.isFetching && !provQ.isError && (provQ.data?.results.length ?? 0) === 0 && (
            <p className="mt-2.5 text-xs text-muted">Tidak ditemukan aturan yang memuat &ldquo;{debQ}&rdquo;.</p>
          )}
          {(provQ.data?.results.length ?? 0) > 0 && (
            <div className="mt-3 max-h-[320px] space-y-2 overflow-y-auto pr-1">
              {provQ.data!.results.map((row, idx) => (
                <div key={`${row.rule_id ?? row.aturan ?? idx}-${idx}`} className="rounded-lg border border-line bg-soft p-3 text-xs">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-1.5">
                      <Code>{row.rule_id ?? row.aturan ?? 'RULE'}</Code>
                      {row.document_id && <Pill tone="info">{row.document_id}</Pill>}
                      {row.source_locator && <span className="font-mono text-[11px] text-muted">{row.source_locator}</span>}
                    </div>
                    <button
                      type="button"
                      onClick={() => cite({
                        title: row.document_id || 'Dokumen Regulasi',
                        loc: row.source_locator || row.rule_id || '-',
                        text: row.source_quote || 'Kutipan pasal dari graf RDF ontologi.',
                      })}
                      className="cursor-pointer rounded bg-wine px-2 py-0.5 font-mono text-[10.5px] font-semibold text-mist hover:opacity-85"
                    >
                      Lihat Pasal
                    </button>
                  </div>
                  {row.source_quote && (
                    <p className="mt-1.5 leading-relaxed text-ink">
                      &ldquo;{row.source_quote}&rdquo;
                    </p>
                  )}
                </div>
              ))}
            </div>
          )}
        </Card>
      )}

      {/* CANONICAL DOCS TABLE */}
      <Card className="overflow-x-auto">
        <h3 className="mb-2 text-base font-bold">Daftar Dokumen Regulasi Kanonik Terintegrasi</h3>
        <p className="mb-4 text-[13px] text-muted">
          Klik tombol <b>&ldquo;Lihat Pasal&rdquo;</b> untuk menampilkan kutipan naskah hukum resmi beserta ayat penjelasannya:
        </p>
        <table className="w-full border-collapse text-[13px]">
          <thead>
            <tr className="bg-bur text-left text-mist">
              <th className="p-3">Fitur / Aspek</th>
              <th className="p-3">Dokumen Regulasi Kanonik</th>
              <th className="p-3">Locator Regulasi Resmi</th>
              <th className="p-3">Substansi Hukum</th>
              <th className="p-3">Aksi</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-line">
            <tr className="bg-[#faf4f7] hover:bg-[#ece7e9]">
              <td className="p-3"><Pill tone="ok">Perda Domisili Aktif</Pill></td>
              <td className="p-3 font-bold">Perda Pajak Daerah ({pemda.nama})</td>
              <td className="p-3"><Code>{pemda.perda}</Code></td>
              <td className="p-3">Tarif PBB-P2 daerah: {pemda.pbbTarif}% · NJOPTKP: {rp(pemda.njoptkp)}.</td>
              <td className="p-3">
                <button
                  type="button"
                  onClick={() => cite({
                    title: `Perda Pajak Daerah — ${pemda.nama}`,
                    loc: pemda.perda,
                    text: `Ketentuan Pajak Daerah dan Retribusi Daerah (PDRD) untuk ${pemda.nama}: Tarif PBB-P2 ditetapkan sebesar ${pemda.pbbTarif}% dengan NJOPTKP sebesar ${rp(pemda.njoptkp)} sesuai Perda ${pemda.perda} jo. UU No. 1 Tahun 2022 (HKPD).`,
                  })}
                  className="cursor-pointer rounded bg-wine px-2.5 py-1 font-mono text-[11px] font-semibold text-mist hover:opacity-85"
                >Lihat Pasal</button>
              </td>
            </tr>
            {PROVENANCE_DOCS.map((d) => (
              <tr key={d.loc} className="hover:bg-[#ece7e9]">
                <td className="p-3"><Pill>{d.task}</Pill></td>
                <td className="p-3 font-bold">{d.doc}</td>
                <td className="p-3"><Code>{d.loc}</Code></td>
                <td className="p-3">{d.subst}</td>
                <td className="p-3">
                  <button
                    type="button"
                    onClick={() => cite({ title: d.doc, loc: d.loc, text: d.text })}
                    className="cursor-pointer rounded bg-wine px-2.5 py-1 font-mono text-[11px] font-semibold text-mist hover:opacity-85"
                  >Lihat Pasal</button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </Card>

      <StepFooter
        prev={{ step: 5, text: 'Kembali ke Tahap 5: Playbook Coretax' }}
        label="Langkah 6 dari 6 · Selesai Seluruh Tahapan"
        next={{ step: 1, text: 'Kembali ke Tahap 1: Asesmen ↻' }}
      />
    </section>
  )
}

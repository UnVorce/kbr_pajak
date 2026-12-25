import { useMemo, useState } from 'react'
import { useCbrSearch, useCoretaxKode } from '../api/hooks'
import type { CbrKlaster } from '../api/types'
import { CASES, ISU_OPTIONS, PROVENANCE_DOCS, ZONE_LABEL, type Isu } from '../lib/data'
import { amarLabel, cleanPanduan } from '../lib/format'
import { LIMIT_PKP, coretaxCodes, rp } from '../lib/tax'
import { useApp } from '../state'
import { termForItem } from '../lib/glossary'
import { LocButton, Tech } from './audit'
import { MissingList } from './missing'
import { StepFooter } from './Layout'
import { InfoBtn } from './info'
import { Callout, Card, Code, Field, Input, Pill, Select, StepTitle, cn, useDebounced } from './ui'

/* ================= STEP 2: STRATEGI SKEMA ================= */
export function Step2Schemes() {
  const { profile: S, pemda, schemes: s, reasoning } = useApp()
  const r = reasoning.data?.estimasi_pajak?.rincian
  const bestName = s.best === 'final' ? 'PPh Final 0,5% (PP 55/2022)' : s.best === 'normal' ? 'Skema Normal Pembukuan' : 'Norma Penghitungan (NPPN)'

  return (
    <section className="pt-2">
      <StepTitle
        title="Skema pajak mana yang paling hemat?"
        lead="Ada tiga cara menghitung pajak penghasilan usaha. Sistem menghitung ketiganya dengan data Anda dan menandai yang paling ringan. Angka di bawah adalah perkiraan pajak per tahun."
      />

      {/* RECO BANNER */}
      <div className="mb-5 rounded-2xl bg-gradient-to-br from-ink to-bur p-6 text-mist shadow-md">
        <p className="mb-1 text-xs font-semibold uppercase tracking-wider text-lt">Rekomendasi untuk Anda</p>
        <h2 className="mb-2 text-xl font-bold">Skema terhemat: {bestName}</h2>
        <p className="mb-2.5 text-sm">
          Berdasarkan profil Anda dan aturan di <b>{pemda.nama}</b>, skema <b>{bestName}</b> menghasilkan beban pajak paling ringan secara legal.
        </p>
        <ul className="list-disc space-y-1 pl-5 text-[13px] text-lt">
          <li>Perkiraan hemat: <b className="text-white">{rp(s.diff)}</b> per tahun dibanding skema lain.</li>
          {S.tipe === 'OP' && s.isPegawai && (
            <li>Gaji pegawai telah dipotong PPh 21 oleh kantor sebesar <b className="text-white">{rp(s.terTahunan)}/tahun</b> (Bukti Potong 1721-A1) yang otomatis menjadi pengurang pajak terutang tahunan.</li>
          )}
          <li>Pastikan kepatuhan administrasi pendukung (pembukuan/pencatatan) sesuai dengan skema yang dipilih agar terhindar dari sanksi penetapan jabatan di kemudian hari.</li>
        </ul>
      </div>

      {/* CONTEXT BAR */}
      <div className="mb-4 flex flex-wrap items-center justify-between gap-2.5 rounded-xl border border-line bg-white px-4 py-2.5 text-[13px]">
        <div className="flex flex-wrap items-center gap-x-4 gap-y-1">
          <span>
            <span className="text-muted">Profil:</span>{' '}
            <b className="text-ink">
              {S.tipe === 'OP'
                ? `WPOP (${s.utamaLabel}${s.sekunderLabel ? ' + ' + s.sekunderLabel : ''}, ${S.ptkp})`
                : `Badan Usaha (${S.bentuk}, Tahun ke-${S.masaTahun})`}
            </b>
          </span>
          <span>
            <span className="text-muted">Wilayah:</span>{' '}
            <b className="text-wine">{pemda.nama}</b>
          </span>
          <span>
            <span className="text-muted">Omzet:</span>{' '}
            <b className="text-ink">{rp(S.tipe === 'OP' ? S.omzetOP : S.omzetBadan)}</b>
          </span>
        </div>
        <Pill tone="ok">Terhemat: {s.best === 'final' ? 'PPh Final 0,5%' : s.best === 'normal' ? 'Skema Normal' : 'Norma NPPN'}</Pill>
      </div>

      {/* 3 SCHEME CARDS */}
      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        <SchemeCard
          info="final_umkm"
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
          info="skema_normal"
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
                <p className="text-xs font-semibold text-ok-text">Penghematan Pasal 31E: {rp(r.penghematan_pasal_31e_idr)}</p>
              )}
            </>
          }
          pill={<Pill tone="ok">Wajib Pembukuan Lengkap</Pill>}
          foot="Pajak berbanding lurus dengan laba bersih riil. Kerugian usaha dapat dikompensasikan hingga 5 tahun."
        />

        <SchemeCard
          info="nppn"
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

      {/* HASIL MESIN ATURAN UNTUK PENGHASILAN SEKUNDER (ONTOLOGI) */}
      {(() => {
        const k = reasoning.data?.estimasi_pajak?.komparasi_skema
        if (!k || k.status === 'TIDAK_RELEVAN' || !k.rekomendasi_skema) return null
        const rows: { nama: string; o?: typeof k.skema_pp55_final }[] = [
          { nama: 'PPh Final 0,5%', o: k.skema_pp55_final },
          { nama: 'Pembukuan', o: k.skema_pembukuan },
          { nama: 'Norma (NPPN)', o: k.skema_norma_nppn },
        ]
        return (
          <Card className="mt-6">
            <h2 className="mb-1 text-base font-bold">Perbandingan untuk Penghasilan Tambahan Anda</h2>
            <p className="mb-3 text-[13px] text-muted">
              Dihitung mesin aturan khusus untuk usaha/pekerjaan bebas sebesar {rp(k.omzet_sekunder ?? 0)} per tahun (belum dikurangi PTKP).
            </p>
            <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
              {rows.map(({ nama, o }) => {
                const ok = o?.status === 'TERSEDIA'
                const val = o?.estimasi_pph_idr ?? o?.pph_idr
                return (
                  <div key={nama} className="rounded-xl border border-line bg-white p-3.5 text-[13px]">
                    <div className="mb-1 flex items-center justify-between gap-2">
                      <b>{nama}</b>
                      <Pill tone={ok ? 'ok' : 'bad'}>{ok ? 'Bisa dipakai' : 'Tidak bisa'}</Pill>
                    </div>
                    {ok && typeof val === 'number' && <div className="text-lg font-extrabold text-wine">{rp(val)}<span className="text-xs font-normal text-muted"> / tahun</span></div>}
                    {o?.sumber_norma && <p className="m-0 text-xs text-muted">Norma {o.persentase_norma}% · {o.sumber_norma}</p>}
                    {o?.alasan && <p className="m-0 mt-1 text-xs text-muted">{o.alasan}</p>}
                  </div>
                )
              })}
            </div>
            <div className="mt-3 rounded-xl border border-ok-border bg-ok-bg p-3 text-[13px] text-ok-text">
              <b>Pilihan mesin aturan: {k.rekomendasi_skema.label}.</b>{' '}
              {typeof k.rekomendasi_skema.penghematan_pph_idr === 'number' && <>Hemat sekitar <b>{rp(k.rekomendasi_skema.penghematan_pph_idr)}</b>. </>}
              {k.rekomendasi_skema.alasan}
            </div>
          </Card>
        )
      })()}

      {/* COMPARISON MATRIX */}
      <Card className="mt-6 overflow-x-auto">
        <h2 className="mb-2 text-base font-bold">Perbandingan Lengkap Ketiga Skema</h2>
        <p className="mb-4 text-[13px] text-muted">
          Evaluasi silang karakteristik yuridis, kepatuhan administrasi, dan konsekuensi arus kas antara ketiga skema perpajakan:
        </p>
        <table className="w-full min-w-[720px] border-collapse text-[13px]">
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
              <td className="p-3">PP 55/2022 Ps. 56 jo. PP 20/2026 Ps. 12<Tech><br /><Code>PP-2022-55#BT/56</Code> jo. <Code>PP-2026-20#BT/12</Code></Tech></td>
              <td className="p-3">UU PPh Ps. 31E jo. Ps. 17<Tech><br /><Code>UU-1983-7#BT/31E</Code> jo. <Code>UU-1983-7#BT/17</Code></Tech></td>
              <td className="p-3">PER-17/PJ/2015 Ps. 3 jo. UU PPh Ps. 14<Tech><br /><Code>PER-2015-17#BT/3</Code> jo. <Code>UU-1983-7#BT/14</Code></Tech></td>
            </tr>
          </tbody>
        </table>
      </Card>

      <StepFooter
        prev={{ step: 1, text: 'Kembali ke Langkah 1' }}
        next={{ step: 3, text: 'Lanjut ke Langkah 3: Kewajiban & Jadwal' }}
      />
    </section>
  )
}

function SchemeCard({
  recommended, statusLabel, statusTone = 'info', title, desc, amount, extra, pill, foot, analysis, info,
}: {
  info?: string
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
      'relative flex flex-col rounded-xl border p-4',
      recommended ? 'border-2 border-wine bg-[#faf5f8] shadow-sm' : 'border-line bg-white',
    )}>
      <div className="mb-2 flex min-h-[24px] flex-wrap items-center gap-1.5">
        {recommended && (
          <span className="inline-block rounded-full bg-wine px-2.5 py-0.5 font-mono text-xs font-bold uppercase tracking-wider text-mist">
            Rekomendasi Paling Hemat
          </span>
        )}
        {statusLabel && <Pill tone={statusTone}>{statusLabel}</Pill>}
      </div>
      <h3 className="mb-1.5 flex min-h-[40px] items-start justify-between gap-2 text-[15px] font-bold leading-snug text-ink"><span>{title}</span>{info && <InfoBtn term={info} />}</h3>
      <p className="mb-2 min-h-[34px] text-[13px] leading-snug text-muted">{desc}</p>
      <div className="my-2 text-xl font-extrabold tracking-tight text-wine tabular-nums">
        {amount} <span className="text-[13px] font-normal text-muted">/ tahun</span>
      </div>
      <div className="mb-2 text-[13px] leading-snug">{extra}</div>
      {analysis && (
        <details className="my-2 rounded-lg border border-line bg-white p-2 text-xs">
          <summary className="cursor-pointer font-bold text-wine select-none">Lihat Hasil Analisis</summary>
          <div className="mt-2 space-y-1 border-t border-line pt-2 text-xs leading-snug text-muted">
            <div><b className="text-ink">Persyaratan:</b> {analysis.syarat}</div>
            <div><b className="text-ink">Fakta Pengguna:</b> {analysis.fakta}</div>
            <div><b className="text-ink">Hasil Evaluasi:</b> {analysis.hasil}</div>
            <div><b className="text-ink">Konsekuensi:</b> {analysis.konsekuensi}</div>
            <div><b className="text-ink">Risiko:</b> {analysis.risiko}</div>
          </div>
        </details>
      )}
      <div className="mt-auto border-t border-line pt-2.5 text-xs leading-snug">
        {pill}
        <p className="mt-1.5 text-xs text-muted">{foot}</p>
      </div>
    </div>
  )
}

/* ================= STEP 3: KEWAJIBAN & KALENDER ================= */
export function Step3Compliance() {
  const { profile: S, schemes: s, reasoning, cite } = useApp()
  const kewajiban = reasoning.data?.kewajiban ?? []
  const omzet = S.tipe === 'OP' ? S.omzetOP : S.omzetBadan
  const isOver = omzet > LIMIT_PKP
  const needBook = S.tipe === 'BADAN' || isOver || s.best === 'normal'
  const sptForm = S.tipe === 'BADAN'
    ? 'Formulir SPT 1771'
    : (s.isFreelance || s.isUsahawan || s.isMultiStream) ? 'Formulir SPT 1770' : 'Formulir SPT 1770 S'

  return (
    <section className="pt-2">
      <StepTitle
        title="Apa yang wajib Anda lakukan, dan kapan?"
        lead="Daftar kewajiban pajak sesuai omzet dan bentuk usaha Anda, lengkap dengan tenggat resmi agar terhindar dari denda keterlambatan."
      />

      {kewajiban.length > 0 && (
        <Card className="mb-5">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <h2 className="text-base font-bold">Kewajiban pajak untuk profil Anda ({kewajiban.length})</h2>
            <Pill tone="info">Berdasarkan aturan di sistem</Pill>
          </div>
          <div className="divide-y divide-line">
            {kewajiban.map((k) => {
              const j = k.justifikasi?.[0]
              return (
                <div key={k.id} className="py-3 first:pt-0 last:pb-0">
                  <p className="m-0 flex items-start justify-between gap-2 text-sm font-semibold leading-snug"><span>{k.label}</span>{termForItem(k.id) && <InfoBtn term={termForItem(k.id)!} />}</p>
                  <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
                    {k.tenggat_waktu && <Pill tone="warn">Tenggat: {k.tenggat_waktu}</Pill>}
                    {k.formulir_spt && <Pill tone="ok">SPT {k.formulir_spt}</Pill>}
                    <Tech><Code>{k.id}</Code></Tech>
                    {j?.source_locator && (
                      <LocButton loc={j.source_locator} onClick={() => cite({ title: k.label, loc: j.source_locator ?? '', text: j.source_quote || 'Kutipan pasal resmi.' })} />
                    )}
                  </div>
                  {k.dasar_tenggat && <p className="m-0 mt-1 text-xs text-muted">Dasar tenggat: {k.dasar_tenggat}.</p>}
                  {k.catatan_formulir && <p className="m-0 mt-1 text-xs text-muted">{k.catatan_formulir}</p>}
                </div>
              )
            })}
          </div>
        </Card>
      )}

      <div className="grid grid-cols-1 gap-5 lg:grid-cols-12">
        <Card className="lg:col-span-5">
          <h2 className="mb-3.5 text-base font-bold">Kewajiban Anda</h2>
          <StatRow
            info="pkp"
            title="Kewajiban Pengukuhan PKP"
            sub={
              isOver
                ? 'Omzet melampaui Rp4,8 Miliar: wajib mendaftarkan diri sebagai PKP serta memungut/menyetor PPN (SPT Masa PPN dilaporkan akhir bulan berikutnya).'
                : 'Omzet masih di bawah Rp4,8 Miliar. Tidak diwajibkan memungut PPN 11%.'
            }
            pill={<Pill tone={isOver ? 'bad' : 'ok'}>{isOver ? 'WAJIB PKP' : 'Non-PKP (Fasilitas Bebas)'}</Pill>}
          />
          <StatRow
            info="pembukuan"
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
            pill={<Pill>Wajib Potong/Pungut</Pill>}
          />
          <StatRow
            info="spt"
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
          <h2 className="mb-3.5 text-base font-bold">Jadwal rutin umum</h2>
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
        prev={{ step: 2, text: 'Kembali ke Langkah 2' }}
        next={{ step: 4, text: 'Lanjut ke Langkah 4: Contoh Putusan' }}
      />
    </section>
  )
}

const StatRow = ({ title, sub, pill, info }: { title: string; sub: string; pill: React.ReactNode; info?: string }) => (
  <div className="mb-2.5 flex flex-wrap items-center justify-between gap-x-3 gap-y-2 rounded-xl border border-line bg-white px-4 py-3">
    <div className="min-w-0 flex-1 basis-60"><b className="flex items-center gap-1.5 text-sm">{title}{info && <InfoBtn term={info} />}</b><p className="m-0 mt-0.5 text-[13px] leading-snug text-muted">{sub}</p></div>
    {pill}
  </div>
)

const DeadlineCard = ({ day, mo, title, desc, dark }: { day: string; mo: string; title: string; desc: string; dark?: boolean }) => (
  <div className="flex items-center gap-4 rounded-xl border border-line bg-white px-4 py-3.5">
    <div className={cn('flex h-[60px] w-[60px] shrink-0 flex-col items-center justify-center rounded-[10px] font-extrabold text-mist', dark ? 'bg-bur' : 'bg-wine')}>
      <span className="text-xl leading-none">{day}</span>
      <span className="text-xs uppercase tracking-wider">{mo}</span>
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
        title="Belajar dari sengketa pajak yang sudah diputus"
        lead="Kalau situasi Anda tidak jelas aturannya, lihat bagaimana Pengadilan Pajak memutus kasus serupa: alasan hakim dan bukti yang menentukan. Putusan lama adalah bahan belajar, bukan jaminan hasil."
      />

      {backendOnline && (
        <Card className="mb-5">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <div>
              <p className="text-xs font-bold uppercase tracking-[0.06em] text-wine">
                Cari di 284 Putusan Pengadilan Pajak
              </p>
              <p className="text-[13px] text-muted">
                Ketik masalah pajak yang Anda hadapi, lalu pilih topik bila perlu. Hasil diurutkan dari yang paling mirip.
              </p>
            </div>
            <Pill tone="info">
              {cbrSearch.isFetching
                ? 'Mencari…'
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
                placeholder="Contoh: koreksi biaya promosi, faktur pajak, PPh 23…"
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
            <span className="text-xs font-semibold text-muted">Contoh kueri cepat:</span>
            {CBR_QUICK_QUERIES.map((q) => (
              <button
                key={q}
                type="button"
                onClick={() => setCbrQ(q)}
                className={cn(
                  'rounded-full border px-2.5 py-1 text-xs font-semibold transition',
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
            <p className="mt-3 rounded-lg border border-gold-border bg-gold-bg px-3 py-2 text-[13px] text-gold">
              Pencarian putusan sedang tidak bisa dimuat. Coba lagi beberapa saat lagi.
            </p>
          )}

          {queryReady && !cbrSearch.isFetching && !cbrSearch.isError && cbrResults.length === 0 && (
            <p className="mt-3 rounded-lg border border-line bg-soft px-3 py-2 text-[13px] text-muted">
              Tidak ada putusan yang cocok untuk kueri &ldquo;{debCbrQ}&rdquo;. Coba kata kunci lain atau ubah filter klaster.
            </p>
          )}

          {cbrResults.length > 0 && (
            <div className="mt-4 flex flex-col gap-3">
              {cbrResults.map((m) => (
                <div key={m.case_id} className="rounded-xl border border-line bg-soft p-3.5">
                  <div className="flex flex-wrap items-start justify-between gap-2">
                    <div className="min-w-0 flex-1">
                      <p className="text-xs font-bold uppercase tracking-[0.05em] text-wine">
                        {m.case_id} · {m.putusan_nomor}
                      </p>
                      <p className="mt-0.5 text-[14px] font-bold text-ink">
                        {m.jenis_pajak} {m.tahun_pajak ? `(${m.tahun_pajak})` : ''} · {m.klaster}
                      </p>
                    </div>
                    <div className="flex shrink-0 flex-wrap items-center gap-1.5">
                      <Pill tone={/tolak|gugur|tidak/i.test(m.amar_kategori ?? '') ? 'bad' : /sebagian/i.test(m.amar_kategori ?? '') ? 'warn' : 'ok'}>{amarLabel(m.amar_kategori)}</Pill>
                      <Pill tone="info">Skor {(m.similarity_score * 100).toFixed(0)}%</Pill>
                    </div>
                  </div>
                  <div className="mt-1.5 text-xs text-muted">
                    Subjek Evaluasi: <b>{S.tipe}</b> · Sumber: <span className="font-mono text-ink">{m.putusan_nomor}</span>
                  </div>
                  <p className="mt-2 text-[13px] leading-relaxed text-ink">
                    <strong className="font-semibold">Pokok Sengketa:</strong> {m.pokok_sengketa}
                  </p>
                  <div className="mt-2 rounded-lg bg-white p-2.5 text-[13px] leading-relaxed text-muted">
                    <b className="mb-0.5 block text-bur">Alasan / pertimbangan majelis hakim:</b>
                    {(() => {
                      const raw = (m.pertimbangan_majelis || '').trim().replace(/^[:;\-–—.\s]+/, '')
                      if (raw.length < 25) {
                        return `Majelis Hakim memutus ${amarLabel(m.amar_kategori).toLowerCase()} atas sengketa ${m.jenis_pajak} (${m.putusan_nomor}). Ringkasan pertimbangan lengkap tersedia pada dokumen putusan resmi di bawah.`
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
                  <details className="mt-2 rounded-lg border border-line bg-white p-2 text-xs">
                    <summary className="cursor-pointer font-bold text-wine select-none">Mengapa Kasus Ini Relevan?</summary>
                    <ul className="mt-1.5 list-disc space-y-1 pl-4 text-muted">
                      <li><b>Kecocokan klaster dan isu:</b> cocok dengan kueri dan klaster {m.klaster.replace(/_/g, ' ')} (skor {(m.similarity_score * 100).toFixed(0)}%).</li>
                      <li><b>Catatan:</b> Putusan terdahulu merupakan bahan pembanding dan pembelajaran, bukan jaminan hasil perkara yang sama.</li>
                    </ul>
                  </details>
                  {m.cited_regulations?.length > 0 && (
                    <div className="mt-2 flex flex-wrap items-center gap-1.5 text-xs">
                      <span className="text-muted">Aturan yang dirujuk:</span>
                      {m.cited_regulations.slice(0, 8).map((c) => <Code key={c}>{c}</Code>)}
                    </div>
                  )}
                  {m.source_url && (
                    <p className="mt-2 text-xs">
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
          <Callout tone="warn" className="mb-4">
            Server pencarian putusan sedang tidak terhubung, jadi yang tampil hanya contoh putusan perwakilan.
          </Callout>
          <Card className="mb-5 max-w-[640px]">
            <Field label="Topik sengketa yang ingin dipelajari" htmlFor="isu">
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
              <h3 className="my-2 text-[15px] font-bold leading-snug">{c.judul}</h3>
              <div className="mb-2 space-y-1 text-xs text-muted">
                <div className="flex flex-wrap items-center gap-1.5">
                  <Pill tone={tone}>{c.hasil}</Pill>
                  <span>· Subjek: <b>{c.tipe}</b></span>
                </div>
                <div className="text-xs leading-snug text-muted">
                  Sumber: <span className="font-mono font-medium text-ink break-words">{c.ref}</span>
                </div>
              </div>
              <div className="my-2 rounded-lg bg-soft p-3 text-xs leading-relaxed">
                <b className="mb-0.5 block text-bur">Alasan / pertimbangan majelis hakim:</b>
                {c.rasio}
              </div>
              <p className="my-1.5 text-xs"><b>Pola Argumen Kunci:</b> {c.arg}</p>
              <p className="mt-auto pt-1 text-xs font-medium text-wine"><b>Alat Bukti Penentu:</b> {c.bukti}</p>
              <details className="mt-2 rounded-lg border border-line bg-[#faf8f9] p-2 text-xs">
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
        prev={{ step: 3, text: 'Kembali ke Langkah 3' }}
        next={{ step: 5, text: 'Lanjut ke Langkah 5: Cara Bayar & Lapor' }}
      />
    </section>
  )
}

/* ================= STEP 5: PLAYBOOK CORETAX ================= */
export function Step5Coretax() {
  const { backendOnline, ready } = useApp()
  if (!ready) return <Step5TanpaProfil />
  if (!backendOnline) return <Step5Offline />
  return <Step5Online />
}

/** Langkah 5 sebelum profil terisi: kode yang dicocokkan dengan kewajiban butuh profil, tetapi pencarian bebas tidak. */
function Step5TanpaProfil() {
  const { backendOnline, missing, profile } = useApp()
  const todo = profile.started ? missing : [{ label: 'Pilih situasi Anda', anchor: '' }, ...missing]
  return (
    <section className="pt-2">
      <StepTitle
        title="Cara membayar dan melapor lewat Coretax"
        lead="Kode Akun Pajak (KAP) dan Kode Jenis Setor (KJS) yang cocok dengan kewajiban Anda muncul setelah profil di Langkah 1 terisi. Sementara itu Anda tetap bisa mencari kode sendiri."
      />
      <Callout tone="info" className="mb-5">
        <b className="mb-1.5 block">Untuk melihat kode dan langkah yang sesuai profil Anda, lengkapi dulu:</b>
        <MissingList items={todo} />
      </Callout>
      {backendOnline ? <KodeSearchCard /> : <Callout tone="warn" className="mb-5">Pencarian kode butuh server aturan pajak, yang saat ini tidak terhubung.</Callout>}
    </section>
  )
}



/** Pencarian KAP-KJS: tidak bergantung pada profil, jadi selalu tersedia selama server terhubung. */
function KodeSearchCard() {
  const [kq, setKq] = useState('')
  const debKq = useDebounced(kq, 350)
  const kodeQ = useCoretaxKode(debKq, true)
  return (
      <Card className="mb-5">
        <h2 className="mb-1 text-base font-bold">Cari kode KAP-KJS sendiri</h2>
        <p className="mb-3 text-[13px] text-muted">Ketik jenis pajaknya (mis. sewa, PPN, 411128, Pasal 25). Data dari Buku Manual Coretax 2024.</p>
        <Input value={kq} onChange={(e) => setKq(e.target.value)} placeholder="Contoh: sewa, PPN, 411126, final UMKM…" aria-label="Cari kode KAP-KJS" />
        {kodeQ.isFetching && <p className="mt-2 text-xs text-muted">Mencari&hellip;</p>}
        {kodeQ.isError && <p className="mt-2 text-xs text-err">Pencarian kode sedang tidak bisa dimuat.</p>}
        {debKq.trim().length >= 2 && kodeQ.data && kodeQ.data.results.length === 0 && <p className="mt-2 text-xs text-muted">Tidak ada kode yang cocok.</p>}
        {(kodeQ.data?.results.length ?? 0) > 0 && (
          <div className="mt-3 max-h-72 divide-y divide-line overflow-y-auto rounded-xl border border-line bg-white">
            {kodeQ.data!.results.map((c) => (
              <div key={c.kap_kjs} className="flex items-center gap-3 px-3 py-2 text-[13px]">
                <span className="shrink-0 rounded bg-ink px-2 py-1 font-mono text-xs font-bold text-[#ffe0ed]">{c.kap_kjs}</span>
                <span className="min-w-0 flex-1">{c.keterangan}</span>
                <span className="shrink-0 text-xs text-muted">hal. {c.halaman}</span>
              </div>
            ))}
          </div>
        )}
      </Card>
  )
}

function Step5Online() {
  const { reasoning } = useApp()

  const items = reasoning.data?.playbook_coretax ?? []
  const kewajiban = reasoning.data?.kewajiban ?? []
  const labelOf = (id?: string | null) => kewajiban.find((k) => k.id === id)?.label
  const lapor = kewajiban.filter((k) => k.tenggat_waktu || k.formulir_spt)

  // Langkah membuat kode billing identik untuk hampir semua kewajiban: tampilkan sekali.
  const sig = (it: (typeof items)[number]) => it.langkah.map((l) => l.halaman + l.teks.slice(0, 20)).join('|')
  const common = items.find((it) => it.kode !== 'PLAYBOOK_TAGIHAN') ?? items[0]
  const commonSig = common ? sig(common) : ''
  const different = items.filter((it) => sig(it) !== commonSig)
  const sumber = items[0]?.sumber
  // Beberapa kewajiban memakai KAP-KJS yang sama: gabungkan jadi satu baris agar tabel tidak berulang.
  const groups = useMemo(() => {
    const map = new Map<string, { key: string; items: typeof items }>()
    for (const it of items) {
      const key = it.kap_kjs ?? `tanpa-kode:${it.kode}`
      const g = map.get(key)
      if (g) g.items.push(it)
      else map.set(key, { key, items: [it] })
    }
    return Array.from(map.values())
  }, [items])

  return (
    <section className="pt-2">
      <StepTitle
        title="Cara membayar dan melapor lewat Coretax"
        lead="Kode Akun Pajak (KAP) dan Kode Jenis Setor (KJS) di bawah dicocokkan dengan kewajiban Anda berdasarkan aturan pajak di sistem, lalu langkah-langkahnya diringkas dari buku manual resmi Coretax DJP."
      />

      {reasoning.isFetching && !reasoning.data && (
        <Callout tone="info" live className="mb-5">Menyiapkan panduan sesuai profil Anda&hellip;</Callout>
      )}

      {reasoning.data && items.length === 0 && (
        <Callout tone="warn" className="mb-5">
          Untuk profil ini belum ada kewajiban setor yang dipetakan ke panduan Coretax. Ubah isian di Langkah 1, atau cari kode secara manual di bagian bawah halaman ini.
        </Callout>
      )}

      {items.length > 0 && (
        <>
          <Card className="mb-5">
            <h2 className="mb-1 text-base font-bold">1. Kode yang perlu Anda isi saat membuat kode billing</h2>
            <p className="mb-3 text-[13px] text-muted">Satu baris per pembayaran. Pilih KAP-KJS yang sama di menu Pembayaran Coretax.</p>
            <div className="overflow-x-auto">
              <table className="w-full min-w-[560px] border-collapse text-[13px]">
                <thead>
                  <tr className="bg-bur text-left text-mist">
                    <th className="p-2.5">Pembayaran</th>
                    <th className="p-2.5">KAP-KJS</th>
                    <th className="p-2.5">Nama kode di Coretax</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {groups.map((g) => {
                    const it = g.items[0]
                    return (
                      <tr key={g.key}>
                        <td className="p-2.5 align-top">
                          {g.items.map((x) => (
                            <div key={x.kode} className="mb-1.5 last:mb-0">
                              <b>{x.judul}</b>
                              <div className="mt-0.5 text-xs text-muted">{labelOf(x.kewajiban_id ?? x.kode) ?? ''}</div>
                            </div>
                          ))}
                        </td>
                        <td className="p-2.5 align-top">
                          {it.kap_kjs
                            ? <span translate="no" className="rounded bg-ink px-2 py-1 font-mono text-[13px] font-bold text-[#ffe0ed]">{it.kap_kjs}</span>
                            : <span className="text-xs text-muted">Tidak tercantum di buku manual</span>}
                        </td>
                        <td className="p-2.5 align-top text-[13px]">
                          {it.keterangan_kap_kjs ?? 'Tanyakan ke KPP / instansi terkait untuk kode yang tepat.'}
                          {it.halaman_kap_kjs && <span className="text-muted"> (hal. {it.halaman_kap_kjs})</span>}
                          {it.catatan && <div className="mt-1 text-muted">{it.catatan}</div>}
                        </td>
                      </tr>
                    )
                  })}
                </tbody>
              </table>
            </div>
          </Card>

          {common && (
            <Card className="mb-5">
              <h2 className="mb-3 text-base font-bold">2. Langkah membuat kode billing &amp; membayar</h2>
              <ol className="m-0 list-none space-y-3 p-0">
                {common.langkah.map((l, i) => (
                  <li key={i} className="flex items-start gap-3">
                    <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-wine text-[13px] font-extrabold text-white">{i + 1}</span>
                    <div className="min-w-0 flex-1 text-sm leading-snug">
                      {cleanPanduan(l.teks)}
                      <span className="ml-1.5 text-xs text-muted">(hal. {l.halaman})</span>
                    </div>
                  </li>
                ))}
              </ol>
              {common.dokumen && common.dokumen.length > 0 && (
                <div className="mt-4 rounded-xl border border-blue-border bg-blue-bg p-3 text-[13px] text-blue-text">
                  <b>Simpan setelah membayar:</b> {common.dokumen.join(' dan ')}.
                </div>
              )}
              {different.map((it) => (
                <details key={it.kode} className="mt-3 rounded-xl border border-line bg-[#faf8f9] p-3 text-[13px]">
                  <summary className="cursor-pointer font-bold text-wine select-none">Langkah khusus: {it.judul}</summary>
                  <ol className="mt-2 list-decimal space-y-1.5 pl-5">
                    {it.langkah.map((l, i) => <li key={i}>{cleanPanduan(l.teks)} <span className="text-xs text-muted">(hal. {l.halaman})</span></li>)}
                  </ol>
                </details>
              ))}
            </Card>
          )}
        </>
      )}

      {lapor.length > 0 && (
        <Card className="mb-5">
          <h2 className="mb-1 text-base font-bold">3. Pelaporan SPT</h2>
          <p className="mb-3 text-[13px] text-muted">Tenggat dan formulir berikut berasal dari aturan yang berlaku untuk profil Anda. Lapor lewat menu Pelaporan (Filing) di Coretax.</p>
          <div className="space-y-2">
            {lapor.map((k) => (
              <div key={k.id} className="flex flex-wrap items-center justify-between gap-2 rounded-xl border border-line bg-white p-3 text-[13px]">
                <span className="min-w-0 flex-1 basis-64">{k.label}</span>
                <span className="flex flex-wrap gap-1.5">
                  {k.formulir_spt && <Pill tone="ok">SPT {k.formulir_spt}</Pill>}
                  {k.tenggat_waktu && <Pill tone="warn">{k.tenggat_waktu}</Pill>}
                </span>
              </div>
            ))}
          </div>
        </Card>
      )}

      <KodeSearchCard />

      <Callout tone="warn" className="mb-2">
        <b>Perlu diingat:</b> panduan ini {sumber ? <>diringkas dari <i>{sumber.nama}</i>, yaitu </> : 'berasal dari '}
        buku panduan DJP, <b>bukan peraturan</b>. Tampilan Coretax bisa berubah. Jika berbeda, ikuti petunjuk di layar atau tanyakan ke KPP.
              </Callout>

      <StepFooter
        prev={{ step: 4, text: 'Kembali ke Langkah 4' }}
        next={{ step: 1, text: 'Selesai, mulai lagi dari Langkah 1 ↻' }}
      />
    </section>
  )
}

/* ================= STEP 5: PLAYBOOK CORETAX ================= */
function Step5Offline() {
  const { profile: S, schemes: s } = useApp()
  const { kap, kjs, label } = coretaxCodes(S, s.best)
  const bayar = s.best === 'final' ? s.finalTax : s.best === 'normal' ? (s.kurangBayarNormal || s.normalTax) : (s.kurangBayarNppn || s.nppnTax)

  return (
    <section className="pt-2">
      <Callout tone="warn" className="mb-5">
        Server aturan pajak tidak terhubung, jadi panduan di bawah berupa ringkasan umum. Sambungkan server untuk melihat kode dan langkah yang dicocokkan dengan kewajiban Anda.
      </Callout>
      <StepTitle
        title="Cara membayar dan melapor lewat Coretax"
        lead="Panduan langkah demi langkah memakai Coretax DJP. Kode Akun Pajak (KAP) dan Kode Jenis Setor (KJS) yang Anda butuhkan sudah diisikan sesuai skema pilihan."
      />

      <Card className="mb-5 border-wine bg-[#faf8f8]">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <b className="text-base text-wine">Kode yang Perlu Anda Isi di Kode Billing</b>
            <p className="m-0 text-[13px] text-muted">Untuk {label}, gunakan kode berikut saat membuat kode billing:</p>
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
        prev={{ step: 4, text: 'Kembali ke Langkah 4' }}
        next={{ step: 1, text: 'Selesai, mulai lagi dari Langkah 1 ↻' }}
      />
    </section>
  )
}

function CoretaxStep({ n, active, title, desc, children }: { n: number; active?: boolean; title: string; desc: string; children?: React.ReactNode }) {
  return (
    <div className={cn('flex items-start gap-4 rounded-[14px] border-[1.5px] p-4', active ? 'border-wine bg-[#faf8f8]' : 'border-line bg-card')}>
      <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-full bg-wine text-[15px] font-extrabold text-mist">{n}</div>
      <div className="min-w-0 flex-1">
        <h3 className="mb-1 text-base font-bold">{title}</h3>
        <p className="mb-1.5 text-[13px] text-muted">{desc}</p>
        {children}
      </div>
    </div>
  )
}

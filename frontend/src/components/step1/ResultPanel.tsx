import type { InferredConceptItem } from '../../api/types'
import { ZONE_LABEL } from '../../lib/data'
import { tingkatLabel, tingkatTone } from '../../lib/format'
import { ALL_PEMDA } from '../../lib/pemdaData'
import { rp } from '../../lib/tax'
import { useApp } from '../../state'
import { termForItem } from '../../lib/glossary'
import { LocButton, Tech } from '../audit'
import { InfoBtn } from '../info'
import { MissingList } from '../missing'
import { Callout, Card, Code, Pill, cn } from '../ui'

type Rincian = NonNullable<ReturnType<typeof useApp>['reasoning']['data']>['estimasi_pajak']['rincian']

/* ---------------- Status risiko ---------------- */
function RiskHero() {
  const { profile: S, assessment: a, freshData } = useApp()
  const r = freshData?.estimasi_pajak?.rincian
  // Status hanya ditampilkan bila pengguna sudah menjawab Cek Kepatuhan, atau ada temuan otomatis dari isiannya.
  const judged = !!S.riskReviewed || a.fired.length > 0
  const extraSanksi = a.fired.filter((f) => f.id !== 'isTerlambatLaporSPT' && f.id !== 'isTerlambatLaporSPTMasaPPN')

  const badge = !judged
    ? { cls: 'bg-white/15 text-white', text: 'BELUM DINILAI' }
    : a.level === 'Tinggi' ? { cls: 'bg-err text-white', text: 'RISIKO TINGGI' }
      : a.level === 'Sedang' ? { cls: 'bg-amber-500 text-ink', text: 'RISIKO SEDANG' }
        : a.level === 'Rendah' ? { cls: 'bg-blue-600 text-white', text: 'RISIKO RINGAN' }
          : { cls: 'bg-emerald-700 text-white', text: 'TERTIB & PATUH' }

  const cell = (on: boolean, tone: string) => cn(
    'rounded-xl border p-2.5 text-center text-[13px] font-bold transition-colors',
    on ? tone : 'border-white/10 bg-white/5 text-lt',
  )

  return (
    <div className="rounded-2xl bg-gradient-to-br from-ink to-bur p-6 text-mist shadow-md">
      <small className="text-[13px] font-semibold text-lt">Tingkat risiko Anda</small>
      <div className="mt-2 flex items-center gap-3">
        <span className={cn('inline-flex items-center gap-2 rounded-full px-4 py-1.5 text-sm font-extrabold tracking-wide shadow-sm', badge.cls)}>
          {judged && <span aria-hidden="true" className="h-2 w-2 rounded-full bg-white" />}
          {badge.text}
        </span>
      </div>
      <p className="mt-2 text-[13px] text-lt" aria-live="polite">
        {!judged
          ? 'Jawab bagian "Cek Kepatuhan" di sebelah kiri agar tingkat risiko bisa dinilai.'
          : a.fired.length === 0
            ? 'Tidak ada indikator sanksi yang terdeteksi dari jawaban Anda.'
            : `${a.fired.length} risiko terdeteksi (${a.criticalCount} berat, ${a.moderateCount} sedang, ${a.minorCount} ringan).`}
      </p>

      <div className="my-4 grid grid-cols-3 gap-2" aria-hidden="true">
        <div className={cell(judged && (a.level === 'Patuh' || a.level === 'Rendah'), 'border-emerald-400 bg-emerald-500/25 text-emerald-200')}>Ringan / patuh</div>
        <div className={cell(judged && a.level === 'Sedang', 'border-amber-400 bg-amber-500/30 text-amber-200')}>Sedang</div>
        <div className={cell(judged && a.level === 'Tinggi', 'border-red-400 bg-red-500/30 text-red-200')}>Tinggi</div>
      </div>

      <div className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-white/15 bg-black/25 px-4 py-3">
        <div>
          <b className="block text-sm">Perkiraan denda administratif</b>
          <small className="block text-[13px] text-lt">Denda tetap keterlambatan lapor SPT (Pasal 7 UU KUP)</small>
          {judged && extraSanksi.length > 0 && (
            <small className="mt-0.5 block text-[13px] text-amber-200/90">
              + potensi sanksi persentase atau jabatan ({extraSanksi.map((f) => f.sanksiRingkas).join(', ')}) bergantung pada pokok pajak terutang.
            </small>
          )}
        </div>
        <div className="text-2xl font-extrabold tabular-nums text-amber-200">
          {judged ? rp(r?.denda_administratif_tetap_idr ?? a.sanksiEst) : '–'}
        </div>
      </div>
    </div>
  )
}

/* ---------------- Keadaan kosong ---------------- */
function EmptyResult() {
  const { missing } = useApp()
  return (
    <Card className="border-dashed bg-[#faf8f9]">
      <h2 className="mb-1 text-base font-bold">Hasil akan muncul di sini</h2>
      <p className="mb-3 text-sm text-muted">Estimasi pajak dan kewajiban dihitung dari data Anda, jadi belum ada angka yang ditampilkan.</p>
      {missing.length > 0 && (
        <>
          <p className="mb-1.5 text-sm font-semibold">Lengkapi dulu (klik untuk menuju isiannya):</p>
          <MissingList items={missing} />
        </>
      )}
    </Card>
  )
}

/* ---------------- Ringkasan dari mesin aturan ---------------- */
function ConceptGroup({
  title, items, onCite,
}: {
  title: string
  items: InferredConceptItem[]
  onCite: (c: { title: string; loc: string; text: string }) => void
}) {
  if (!items || items.length === 0) return null
  return (
    <div>
      <h3 className="mb-1.5 text-[13px] font-bold text-muted">{title} ({items.length})</h3>
      <div className="divide-y divide-line border-t border-line">
        {items.map((it) => {
          const j = it.justifikasi?.[0]
          return (
            <div key={it.id} className="flex flex-wrap items-center justify-between gap-2 py-2">
              <div className="min-w-0 flex-1">
                <span className="font-medium text-ink">{it.label}</span>
                {typeof it.tarif_persen === 'number' && <Pill tone="neutral" className="ml-2">{it.tarif_persen}%</Pill>}
                <Tech><div className="mt-0.5"><Code>{it.id}</Code></div></Tech>
              </div>
              {termForItem(it.id) && <InfoBtn term={termForItem(it.id)!} />}
              {j?.source_locator && (
                <LocButton
                  loc={j.source_locator}
                  onClick={() => onCite({
                    title: it.label,
                    loc: j.source_locator || '',
                    text: j.source_quote || 'Kutipan pasal resmi.',
                  })}
                />
              )}
            </div>
          )
        })}
      </div>
    </div>
  )
}

interface Row { key: string; title: string; sub: string; ok?: boolean }
const ROWS_A: Row[] = [
  { key: 'pph_badan_idr', title: 'PPh Badan tahunan', sub: 'Tahunan · batas SPT 30 April · UU PPh Ps. 17(1)b' },
  { key: 'pph_final_umkm_badan_idr', title: 'PPh Final UMKM Badan (0,5%)', sub: 'Bulanan · tanggal 15 bulan berikut · PP 55/2022' },
  { key: 'penghematan_pasal_31e_idr', title: 'Hemat Pasal 31E', sub: 'Pengurang PPh Badan · UU PPh Ps. 31E', ok: true },
  { key: 'branch_profit_tax_but_idr', title: 'Branch Profit Tax BUT (20%)', sub: 'Tahunan · laba setelah pajak · UU PPh Ps. 26(4)' },
  { key: 'pph_op_pasal17_idr', title: 'PPh orang pribadi Pasal 17 (tahunan)', sub: 'Tahunan · batas SPT 31 Maret · UU HPP Ps. 17(1)a' },
  { key: 'pph_final_umkm_op_idr', title: 'PPh Final UMKM orang pribadi (0,5%)', sub: 'Bulanan · bebas Rp500 jt pertama · PP 55/2022' },
  { key: 'pph21_ter_bulanan_idr', title: 'PPh 21 TER per bulan', sub: 'Bulanan · dipotong kantor · PP 58/2023' },
]
const ROWS_B: Row[] = [
  { key: 'pph_final_sewa_tanah_bangunan_idr', title: 'PPh Final sewa (10%)', sub: 'Per transaksi · tanggal 10/15 bulan berikut · PP 34/2017' },
  { key: 'pph_final_bunga_deposito_idr', title: 'PPh Final deposito (20%)', sub: 'Otomatis · dipotong bank · PP 131/2000' },
  { key: 'pph_final_jasa_konstruksi_idr', title: 'PPh Final jasa konstruksi', sub: 'Per transaksi · PP 51/2008 jo. PP 9/2022' },
  { key: 'pph_final_pengalihan_tanah_bangunan_idr', title: 'PPh Final pengalihan tanah/bangunan', sub: 'Sebelum akta ditandatangani · PP 34/2016' },
  { key: 'ppn_terutang_idr', title: 'PPN terutang', sub: 'Masa · akhir bulan berikut · PMK 131/2024' },
]

function RowList({ heading, rows, r }: { heading: string; rows: Row[]; r: Rincian }) {
  const present = rows.filter((x) => typeof r[x.key] === 'number')
  if (present.length === 0) return null
  return (
    <div>
      <h4 className="mb-1.5 text-[13px] font-bold text-wine">{heading}</h4>
      <div className="grid grid-cols-1 gap-1.5">
        {present.map((x) => (
          <div key={x.key} className={cn('flex items-center justify-between gap-3 rounded px-2.5 py-1.5', x.ok ? 'bg-ok-bg text-ok-text' : 'bg-[#faf8f9]')}>
            <div>
              <span className={cn('block font-medium', !x.ok && 'text-ink')}>{x.title}</span>
              <small className={cn('text-xs', x.ok ? 'opacity-80' : 'text-muted')}>{x.sub}</small>
            </div>
            <b className="tabular-nums">{rp(r[x.key] as number)}</b>
          </div>
        ))}
      </div>
    </div>
  )
}

function ReasoningSummary() {
  const { profile: S, schemes: s, reasoning, cite, pemda, stale } = useApp()
  const d = reasoning.data
  const r = d?.estimasi_pajak?.rincian

  if (reasoning.isFetching && !d) {
    return (
      <Callout tone="info" live className="border-wine/30 bg-[#faf8f9] text-wine">
        <b>Menghitung kewajiban dan estimasi pajak Anda…</b> Profil baru bisa butuh sekitar 10 detik.
      </Callout>
    )
  }
  if (reasoning.isError) {
    return (
      <Callout tone="bad" title="Rincian pajak lengkap belum bisa dimuat">
        Hitungan ringkas tetap berjalan. Server aturan pajak tidak merespons
        ({reasoning.error instanceof Error ? reasoning.error.message : 'timeout'}). Coba ubah isian atau muat ulang halaman.
      </Callout>
    )
  }
  if (!d || !r) return null

  const kredit = S.kreditPajak1721A1 ?? 0
  const objekPemda = S.lokasiObjekPemdaId ? ALL_PEMDA.find((x) => x.id === S.lokasiObjekPemdaId) ?? pemda : pemda
  const sptForm = S.tipe === 'BADAN' ? 'Formulir SPT 1771' : (s.isFreelance || s.isUsahawan || s.isMultiStream) ? 'Formulir SPT 1770' : 'Formulir SPT 1770 S'

  return (
    <Card className="relative overflow-hidden bg-white">
      {stale && <span aria-hidden="true" className="absolute inset-x-0 top-0 h-1 animate-pulse bg-wine" />}
      <div aria-busy={stale}>
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2 border-b border-line pb-3">
          <div>
            <h2 className="text-base font-bold text-ink">Ringkasan pajak dan kewajiban Anda</h2>
            <p className="text-[13px] text-muted">Tarif, fasilitas, dan estimasi nominal berdasarkan profil Anda.</p>
          </div>
          {stale && <span className="text-[13px] font-medium text-muted" aria-live="polite">Memperbarui…</span>}
        </div>

        {d.kbli_info && (
          <div className="mb-4 flex flex-wrap items-center gap-2 text-[13px] text-muted">
            <span className="font-semibold text-ink">Bidang usaha:</span>
            <span>{String((d.kbli_info as { uraian?: string }).uraian ?? '')}</span>
            <Tech><Code>{String((d.kbli_info as { kode_kbli?: string }).kode_kbli ?? S.kodeKBLI)}</Code></Tech>
          </div>
        )}

        <div className="mb-5 grid grid-cols-1 gap-5 text-[13px]">
          <ConceptGroup title="Ketentuan tarif pajak" items={d.tarif} onCite={cite} />
          <ConceptGroup title="Fasilitas perpajakan" items={d.fasilitas} onCite={cite} />
          <ConceptGroup title="Kewajiban kepatuhan" items={d.kewajiban} onCite={cite} />
          <ConceptGroup title="Risiko sanksi administrasi" items={d.sanksi} onCite={cite} />
        </div>

        <div className="border-t border-line pt-4 text-[13px]">
          <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
            <h3 className="text-sm font-bold text-ink">Estimasi hitungan pajak dan SPT Anda</h3>
            <Pill tone="info">{sptForm}</Pill>
          </div>
          <div className="space-y-3">
            <RowList heading="A. Pajak pusat: PPh utama dan SPT tahunan" rows={ROWS_A} r={r} />
            {kredit > 0 && typeof r.pph_op_pasal17_idr === 'number' && (
              <div className="flex items-center justify-between gap-3 rounded border border-wine/20 bg-wine/5 px-2.5 py-1.5">
                <div>
                  <span className="block font-semibold text-wine">
                    {r.pph_op_pasal17_idr - kredit >= 0 ? 'Estimasi kurang bayar SPT Tahunan (PPh 29)' : 'Estimasi lebih bayar SPT Tahunan'}
                  </span>
                  <small className="text-xs text-muted">
                    PPh Ps. 17 ({rp(r.pph_op_pasal17_idr)}) &minus; kredit 1721-A1 ({rp(kredit)}) · lunasi sebelum 31 Maret · UU PPh Ps. 29
                  </small>
                </div>
                <b className="tabular-nums text-wine">{rp(Math.abs(r.pph_op_pasal17_idr - kredit))}</b>
              </div>
            )}
            <RowList heading="B. Pajak pusat: PPh final Pasal 4(2) dan PPN" rows={ROWS_B} r={r} />
            {typeof r.pbb_terutang_idr === 'number' && (
              <RowList
                heading="C. Pajak daerah"
                rows={[{ key: 'pbb_terutang_idr', title: 'PBB-P2 daerah', sub: `Tahunan · SPPT Pemda · UU 1/2022 HKPD${objekPemda.perda ? ` & ${objekPemda.perda}` : ''}` }]}
                r={r}
              />
            )}
          </div>
          <p className="mt-2 text-xs text-muted">*Estimasi untuk edukasi, dihitung otomatis dari aturan perpajakan. Bukan ketetapan resmi DJP.</p>
        </div>
      </div>
    </Card>
  )
}

/* ---------------- Penghasilan ganda ---------------- */
function MultiStreamCard() {
  const { profile: S, schemes: s, freshData } = useApp()
  if (!(S.tipe === 'OP' && s.isMultiStream)) return null
  const r = freshData?.estimasi_pajak?.rincian
  const terRate = r?.pph21_ter_persen ?? s.terRate
  const terMonthly = r?.pph21_ter_bulanan_idr ?? s.terBulanan
  return (
    <div className="rounded-2xl border-2 border-wine bg-[#faf4f7] p-5">
      <div className="mb-2 flex flex-wrap items-center gap-2.5">
        <Pill tone="ok">Terdeteksi penghasilan ganda</Pill>
        <b className="text-[15px] text-wine">{s.utamaLabel}{s.sekunderLabel ? ` + ${s.sekunderLabel}` : ''}</b>
      </div>
      <p className="mb-3 text-[13px] leading-relaxed">
        Sebagai Wajib Pajak Orang Pribadi dengan <b>lebih dari satu sumber penghasilan</b>, perlakuan perpajakan Anda adalah sebagai berikut:
      </p>
      <div className="grid grid-cols-1 gap-2.5 text-[13px]">
        <div className="rounded-[10px] border border-[#d9a9af] bg-white p-3">
          <b>1. Penghasilan utama:</b>
          <div className="font-bold tabular-nums text-wine">{s.isPegawai ? `${rp(terMonthly)} / bulan (TER ${terRate}%)` : s.utamaLabel}</div>
          <small className="text-muted">
            {s.isPegawai ? 'Dipotong otomatis oleh pemberi kerja. Di akhir tahun menerima Bukti Potong 1721-A1.' : 'Diperhitungkan dalam penggabungan penghasilan neto tahunan.'}
          </small>
        </div>
        <div className="rounded-[10px] border border-ok-border bg-white p-3">
          <b>2. Penghasilan sekunder:</b>
          <div className="font-bold text-ok-text">{s.isFreelance ? `Norma ${s.normaPct}% (PER-17/PJ/2015)` : 'PPh Final 0,5% atau Norma NPPN'}</div>
          <small className="text-muted">
            {s.isFreelance
              ? 'Pekerjaan bebas tidak menggunakan PPh Final 0,5% (PP 55 Ps. 56(4)). Menggunakan pencatatan NPPN.'
              : 'Usaha dagang/jasa dapat menggunakan PPh Final UMKM 0,5% (bebas s.d. Rp500 juta).'}
          </small>
        </div>
        <div className="rounded-[10px] border border-blue-border bg-white p-3">
          <b>3. SPT Tahunan 1770:</b>
          <div className="font-bold tabular-nums text-blue-text">Kurang bayar Ps. 29: {rp(s.kurangBayarNppn)}</div>
          <small className="text-muted">Total pajak terutang tahunan dikurangi kredit pajak bukti potong 1721-A1.</small>
        </div>
      </div>
    </div>
  )
}

/* ---------------- Risiko terdeteksi + cara hitung ---------------- */
function RisksCard() {
  const { assessment: a, cite } = useApp()
  return (
    <Card>
      <h2 className="mb-3 text-base font-bold">Risiko yang terdeteksi ({a.fired.length})</h2>
      {a.fired.length === 0 ? (
        <p className="text-sm text-muted">Tidak ada risiko yang terdeteksi dari jawaban Anda. Tetap jaga kepatuhan lapor dan bayar tepat waktu.</p>
      ) : (
        <div className="space-y-3">
          {a.fired.map((rItem) => {
            const tone: 'bad' | 'warn' | 'neutral' = rItem.severity === 'Tinggi' ? 'bad' : rItem.severity === 'Sedang' ? 'warn' : 'neutral'
            return (
              <div key={rItem.code} className="overflow-hidden rounded-xl border border-line bg-white p-3.5 text-[13px]">
                <div className="mb-1.5 flex flex-wrap items-center justify-between gap-1.5">
                  <Tech><Code>{rItem.code}</Code></Tech>
                  <Pill tone={tone} className="max-w-full !whitespace-normal break-words text-left leading-snug">
                    {rItem.severity === 'Tinggi' ? 'Berat' : rItem.severity === 'Rendah' ? 'Ringan' : 'Sedang'} · {rItem.sanksiRingkas}
                  </Pill>
                </div>
                <strong className="block text-sm">{rItem.t}</strong>
                <p className="my-1.5 text-muted"><b>Konsekuensi hukum:</b> {rItem.aud}</p>
                <button
                  type="button"
                  onClick={() => cite(rItem.loc)}
                  className="cursor-pointer border-0 bg-transparent p-0 text-left font-semibold text-wine underline underline-offset-2"
                >
                  Lihat dasar hukum: {rItem.ref}
                </button>
              </div>
            )
          })}
        </div>
      )}
    </Card>
  )
}

function CalcTrace() {
  const { profile: S, schemes: s, assessment: a, pemda, freshData } = useApp()
  const r = freshData?.estimasi_pajak?.rincian
  const terRate = r?.pph21_ter_persen ?? s.terRate
  const entitas = S.tipe === 'OP'
    ? `Orang Pribadi (${s.utamaLabel}${s.sekunderLabel ? ' + ' + s.sekunderLabel : ''})`
    : `Badan Usaha (${S.bentuk})`
  const ref = (n: string) => <Tech><Code className="mr-2 inline-block min-w-8 text-center">{n}</Code></Tech>
  return (
    <Card>
      <details>
        <summary className="cursor-pointer text-base font-bold select-none">Lihat rincian cara sistem menghitung</summary>
        <ol className="mt-3 list-none space-y-2.5 p-0 text-[13px]">
          <li>{ref('01')}<b>Profil dan wilayah:</b> subjek = {entitas}, domisili = {pemda.nama} ({ZONE_LABEL[pemda.zona] ?? pemda.zona}).</li>
          {S.tipe === 'OP' && s.isPegawai && (
            <li>{ref('02')}<b>PPh Pasal 21 dan bukti potong:</b> gaji {rp(S.gajiBln)}/bulan &rarr; kategori {s.terCat.replace('_', ' ')} ({terRate}%), neto setahun {rp(s.gajiNetoSetahun)} (bruto setahun &minus; biaya jabatan maks Rp6 jt) digabung dari bukti potong {S.pekUtama === 'PNS_TNI_Polri_Pejabat' ? '1721-A2' : '1721-A1'}.</li>
          )}
          {S.tipe === 'OP' && s.nppnItems.length > 0 && (
            <li>{ref('03')}<b>NPPN pekerjaan bebas ({ZONE_LABEL[pemda.zona] ?? pemda.zona}):</b> {s.nppnItems.map((it) => `${it.label} [KLU ${it.kbliKode}: ${it.normaPct}% = ${rp(it.neto)}]`).join(' + ')} &rarr; <b>total neto {rp(s.netoNorma)}</b>.</li>
          )}
          {S.tipe === 'OP' && s.umkmSummary && (
            <li>{ref('04')}<b>Usaha dagang/jasa (PP 55/2022):</b> akumulasi omzet {rp(s.umkmSummary.totalOmzet)} (bebas s.d. Rp500 jt: {rp(s.umkmSummary.bebas500Jt)}, kena 0,5%: {rp(s.umkmSummary.kenaPajak)}). <b>{s.umkmSummary.eligiblePP55 ? 'Memenuhi syarat' : 'Tidak memenuhi syarat'}:</b> {s.umkmSummary.alasan}</li>
          )}
          {a.fired.map((rItem) => (
            <li key={rItem.code}>{ref(rItem.code)}{rItem.t} &rarr; <b>{rItem.sanksiRingkas}</b> ({rItem.severity === 'Tinggi' ? 'berat' : rItem.severity === 'Rendah' ? 'ringan' : 'sedang'}).</li>
          ))}
          <li>{ref('Σ')}<b>Kesimpulan kepatuhan:</b> {S.riskReviewed || a.fired.length > 0 ? (a.level === 'Patuh' ? 'tertib / patuh' : `risiko ${a.level.toLowerCase()}`) : 'belum dinilai'} ({a.fired.length} temuan).</li>
        </ol>
      </details>
    </Card>
  )
}

/* ---------------- Peringatan & saran dari mesin aturan ---------------- */
function EngineAdvice() {
  const { reasoning, cite } = useApp()
  const pola = reasoning.data?.risiko_fiskal ?? []
  const sanksi = (reasoning.data?.sanksi ?? []).filter((x) => x.langkah_mitigasi)
  if (pola.length === 0 && sanksi.length === 0) return null
  return (
    <Card>
      <h2 className="mb-1 text-base font-bold">Peringatan dan saran dari mesin aturan</h2>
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
              <p className="m-0 mt-1">Perkiraan dampak: <b className="tabular-nums">{rp(p.estimasi_dampak_idr)}</b></p>
            )}
            {p.rekomendasi && <p className="m-0 mt-1.5"><b>Yang disarankan:</b> {p.rekomendasi}</p>}
            <div className="mt-1.5 flex flex-wrap items-center gap-1.5">
              <Tech><Code>{p.pola_id}</Code></Tech>
              {(p.dasar_hukum ?? []).filter((d) => d.source_locator).slice(0, 2).map((d) => (
                <LocButton
                  key={d.rule_id ?? d.source_locator}
                  loc={d.source_locator ?? ''}
                  onClick={() => cite({ title: d.document_id ?? 'Dasar hukum', loc: d.source_locator ?? '', text: d.source_quote ?? 'Kutipan pasal resmi.' })}
                />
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
            <Tech><div className="mt-1.5"><Code>{x.id}</Code></div></Tech>
          </div>
        ))}
      </div>
    </Card>
  )
}

/* ---------------- Daftar tindakan ---------------- */
function PlanCard() {
  const { profile: S, patch, assessment: a } = useApp()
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
  const done = planItems.filter((i) => S.plan[i.id]).length
  return (
    <Card>
      <h2 className="mb-1 text-base font-bold">Daftar tindakan yang disarankan</h2>
      <p className="text-sm text-muted">{done} dari {planItems.length} tindakan selesai. Centang jika sudah Anda lakukan.</p>
      <div className="my-3 h-2 overflow-hidden rounded-full bg-soft" role="progressbar" aria-valuemin={0} aria-valuemax={planItems.length} aria-valuenow={done} aria-label="Tindakan selesai">
        <i className="block h-full bg-wine transition-[width]" style={{ width: `${Math.round((done / planItems.length) * 100)}%` }} />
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
              {item.urgent && <span className="mr-1.5 inline-block rounded bg-red-100 px-1.5 py-0.5 text-xs font-bold text-red-700">Prioritas</span>}
              {item.text}
            </span>
          </label>
        ))}
      </div>
    </Card>
  )
}

export function ResultPanel() {
  const { ready } = useApp()
  return (
    <div id="hasil" className="results-scroll space-y-5 xl:sticky xl:top-[132px] xl:max-h-[calc(100vh-150px)] xl:overflow-y-auto xl:overscroll-contain xl:pr-1">
      <h2 className="text-sm font-bold text-wine xl:hidden">Hasil Anda</h2>
      <RiskHero />
      {!ready ? <EmptyResult /> : (
        <>
          <ReasoningSummary />
          <MultiStreamCard />
          <RisksCard />
          <CalcTrace />
          <EngineAdvice />
          <PlanCard />
        </>
      )}
    </div>
  )
}

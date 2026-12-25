import type { ReactNode } from 'react'
import { useKbliDetail } from '../../api/hooks'
import { ALL_PEMDA } from '../../lib/pemdaData'
import { rp, type Profile } from '../../lib/tax'
import {
  isTopicOn, topicIncomplete, topicPatch, topicsFor, TOPIC_BY_ID, TOPIC_GROUP_LABEL, type TopicGroup, type TopicId,
} from '../../lib/topics'
import { useApp } from '../../state'
import { CqTag } from '../audit'
import { InfoBtn } from '../info'
import { Callout, Card, Check, Field, MoneyField, RadioCards, SearchSelect, SectionHeading, Select, cn } from '../ui'
import { PEMDA_OPTIONS } from './options'

const PROVINSI = ALL_PEMDA.filter((p) => p.tingkat === 'PROV').map((p) => p.nama.replace(/^Provinsi\s+/i, '')).sort((a, b) => a.localeCompare(b, 'id'))
const pct = (n: number) => `${n.toLocaleString('id-ID')}%`

function TopicTile({ id, on, onToggle }: { id: TopicId; on: boolean; onToggle: () => void }) {
  const { profile: S } = useApp()
  const t = TOPIC_BY_ID[id]
  const incomplete = on ? topicIncomplete(S, id) : undefined
  return (
    <div className="relative">
      <button
        type="button"
        aria-pressed={on}
        onClick={onToggle}
        className={cn(
          'flex min-h-[96px] w-full cursor-pointer flex-col items-start rounded-xl border-[1.5px] p-3 pr-11 text-left transition-colors',
          on ? 'border-wine bg-[#faf4f7]' : 'border-line bg-white hover:border-wine/50 hover:bg-soft',
        )}
      >
        <span className="flex items-start gap-2">
          <span
            aria-hidden="true"
            className={cn('mt-0.5 flex h-5 w-5 shrink-0 items-center justify-center rounded-full border-2 text-xs font-extrabold', on ? 'border-wine bg-wine text-white' : 'border-line text-transparent')}
          >✓</span>
          <span className="text-sm font-bold leading-snug text-ink">{t.title}</span>
        </span>
        <span className="mt-1 pl-7 text-[13px] leading-snug text-muted">{t.desc}</span>
        {incomplete && <span className="mt-1.5 ml-7 rounded-full border border-gold-border bg-gold-bg px-2 py-0.5 text-xs font-semibold text-gold">Belum lengkap</span>}
        <CqTag ids={t.cq} className="mt-1.5 pl-7" />
      </button>
      <InfoBtn term={t.info} className="absolute right-2.5 top-2.5" />
    </div>
  )
}

function Module({ id, children }: { id: TopicId; children: ReactNode }) {
  const { profile: S } = useApp()
  const t = TOPIC_BY_ID[id]
  const incomplete = topicIncomplete(S, id)
  return (
    <section aria-label={t.title} className="rounded-xl border border-wine/30 bg-[#faf8f9] p-3.5">
      <h3 className="mb-3 flex flex-wrap items-center gap-2 text-sm font-bold text-wine">{t.title}<CqTag ids={t.cq} /></h3>
      {incomplete && <Callout tone="warn" className="mb-3 text-xs">{incomplete}</Callout>}
      {children}
    </section>
  )
}

function PbbModule() {
  const { profile: S, patch, pemda, freshData } = useApp()
  const objekPemda = S.lokasiObjekPemdaId ? ALL_PEMDA.find((x) => x.id === S.lokasiObjekPemdaId) ?? pemda : pemda
  const r = freshData?.estimasi_pajak?.rincian
  const pbbNeto = S.belumTahuNJOP ? 0 : Math.max(0, S.njop - objekPemda.njoptkp)
  const useBackendPbb = !S.lokasiObjekPemdaId || S.lokasiObjekPemdaId === S.pemdaId
  const pbbTerutang = (useBackendPbb ? r?.pbb_terutang_idr : undefined) ?? Math.round(pbbNeto * (objekPemda.pbbTarif / 100))
  return (
    <Module id="pbb">
      <Field
        label="Lokasi properti (jika berbeda dengan domisili)"
        hint="Biarkan sama bila properti berada di wilayah domisili Anda."
      >
        <SearchSelect
          label="Lokasi properti"
          value={S.lokasiObjekPemdaId || S.pemdaId}
          options={PEMDA_OPTIONS}
          onChange={(lokasiObjekPemdaId) => patch({ lokasiObjekPemdaId })}
          placeholder="Sama dengan wilayah domisili…"
          searchPlaceholder="Cari kota atau kabupaten lokasi properti…"
        />
      </Field>
      <Check
        checked={!!S.belumTahuNJOP}
        onChange={(belumTahuNJOP) => patch({ belumTahuNJOP })}
        title="Saya belum tahu nilai NJOP properti"
        sub="NJOP tercantum pada SPPT PBB-P2 dari pemerintah daerah."
      />
      {!S.belumTahuNJOP && (
        <>
          <MoneyField
            id="njopVal"
            label="Nilai Jual Objek Pajak (NJOP) bumi dan bangunan"
            info="njop"
            value={S.njop}
            onChange={(njop) => patch({ njop })}
            min={0}
            max={5_000_000_000}
            step={25_000_000}
            presets={[{ label: 'Rp500 jt', value: 500_000_000 }, { label: 'Rp1,5 M', value: 1_500_000_000 }, { label: 'Rp3 M', value: 3_000_000_000 }]}
            hint="NJOP adalah dasar pengenaan PBB-P2 pada SPPT PBB daerah."
          />
          {S.njop > 0 && (
            <div aria-live="polite" className="rounded-[10px] border border-gold-border bg-gold-bg p-3 text-[13px]">
              Estimasi PBB-P2 terutang: <b className="text-[15px] text-wine tabular-nums">{rp(pbbTerutang)} / tahun</b>
              <small className="mt-1 block text-xs text-muted">
                (NJOP {rp(S.njop)} &minus; NJOPTKP {rp(objekPemda.njoptkp)}) &times; tarif Perda {objekPemda.pbbTarif}%. Dibayar ke kas daerah (Bapenda {objekPemda.nama}).
              </small>
            </div>
          )}
        </>
      )}
    </Module>
  )
}

const URUTAN_DESC: Record<number, string> = {
  1: 'Kendaraan bermotor pertama yang Anda miliki atau kuasai.',
  2: 'Kendaraan kedua. Daerah dapat mengenakan tarif progresif mulai urutan ini.',
  3: 'Kendaraan ketiga.',
  4: 'Kendaraan keempat.',
  5: 'Kendaraan kelima dan seterusnya.',
}

function KendaraanModule() {
  const { profile: S, patch, pemda, pemdaDetail } = useApp()
  const tarif = pemdaDetail?.tarif_daerah
  const isProv = pemda.tingkat === 'PROV'
  const opsen = tarif?.Opsen_PKB?.tarif_persen

  if (S.tipe === 'BADAN') {
    return (
      <Module id="kendaraan">
        <Check
          checked={(S.jumlahKendaraan ?? 0) > 0}
          onChange={(v) => patch({ jumlahKendaraan: v ? 1 : 0, isMilikPribadi: false })}
          title="Badan memiliki kendaraan bermotor"
          sub="Kendaraan atas nama badan dikenai tarif tetap, tidak progresif, sehingga urutan kendaraan tidak ditanyakan."
          info="pkb_badan"
        />
        <PkbNote isProv={isProv} nama={pemda.nama} opsen={opsen} />
      </Module>
    )
  }

  const options = [1, 2, 3, 4, 5].map((n) => {
    const t = tarif?.[`PKB_Ke${n}`]?.tarif_persen
    return {
      value: n,
      title: n < 5 ? `Kendaraan ke-${n}` : 'Kendaraan ke-5 atau lebih',
      desc: URUTAN_DESC[n],
      badge: typeof t === 'number' ? pct(t) : undefined,
      info: 'urutan_kendaraan',
    }
  })
  return (
    <Module id="kendaraan">
      <Field
        label="Kendaraan yang Anda periksa urutan ke berapa?"
        hint={isProv && tarif?.PKB_Ke1 ? `Angka di kanan adalah tarif PKB di ${pemda.nama} menurut Perda.` : undefined}
      >
        <RadioCards
          name="urutanKendaraan"
          label="Urutan kendaraan"
          value={S.jumlahKendaraan ?? 0}
          options={options}
          onChange={(jumlahKendaraan) => patch({ jumlahKendaraan })}
        />
      </Field>
      <PkbNote isProv={isProv} nama={pemda.nama} opsen={opsen} />
    </Module>
  )
}

/** PKB adalah pajak provinsi; untuk domisili kota/kabupaten tarif per urutan tidak tersedia, jadi dijelaskan terus terang. */
function PkbNote({ isProv, nama, opsen }: { isProv: boolean; nama: string; opsen?: number | null }) {
  return (
    <Callout tone="info" className="mt-2 text-[13px]">
      <span className="flex items-start justify-between gap-2">
        <span>
          <b>PKB dibayar ke pemerintah provinsi.</b>{' '}
          {isProv
            ? `Tarif per urutan ditetapkan Perda ${nama}.`
            : `Domisili Anda berupa ${nama}, jadi tarif per urutan (yang ditetapkan Perda provinsi) tidak ditampilkan di sini.`}
          {!isProv && typeof opsen === 'number' && <> Kota/kabupaten memungut opsen PKB sebesar <b>{pct(opsen)}</b> dari PKB terutang.</>}
        </span>
        <InfoBtn term="pkb" />
      </span>
    </Callout>
  )
}

function SpaModule() {
  const { profile: S, patch } = useApp()
  return (
    <Module id="spa">
      <Field label="Jenis usaha spa" hint="Putusan MK 19/PUU-XXII/2024 membedakan spa kesehatan tradisional dari spa hiburan.">
        <RadioCards
          name="jenisSpa"
          label="Jenis usaha spa"
          value={S.jenisSpa ?? 'none'}
          onChange={(jenisSpa) => patch({ jenisSpa })}
          options={[
            { value: 'kesehatan', title: 'Spa pelayanan kesehatan tradisional', desc: 'Dikecualikan dari PBJT hiburan khusus.', info: 'spa_kesehatan' },
            { value: 'hiburan', title: 'Spa hiburan umum', desc: 'Dikenai PBJT hiburan khusus; tarifnya ditetapkan Perda daerah.', info: 'spa_hiburan' },
          ]}
        />
      </Field>
    </Module>
  )
}

function PpnModule() {
  const { profile: S, patch } = useApp()
  return (
    <Module id="ppn">
      <MoneyField id="dppPPN" label="DPP PPN (nilai penyerahan)" info="dpp" value={S.dppPPN ?? 0} onChange={(dppPPN) => patch({ dppPPN })} min={0} max={10_000_000_000} step={50_000_000} presets={[{ label: 'Rp2 M', value: 2_000_000_000 }]} />
      <Field label="Jenis penyerahan">
        <RadioCards
          name="jenisPPN"
          label="Jenis penyerahan BKP atau JKP"
          value={S.jenisPPN ?? 'none'}
          onChange={(jenisPPN) => patch({ jenisPPN })}
          options={[
            { value: 'non_mewah', title: 'Barang atau jasa non-mewah', desc: 'PPN efektif 11% (12% × DPP 11/12).', info: 'ppn' },
            { value: 'mewah', title: 'BKP tergolong mewah', desc: 'PPN 12% dari harga jual.', info: 'bkp_mewah' },
            { value: 'strategis', title: 'BKP atau JKP strategis', desc: 'PPN dibebaskan.', info: 'bkp_strategis' },
          ]}
        />
      </Field>
    </Module>
  )
}

function InvestasiModule() {
  const { profile: S, patch, backendOnline } = useApp()
  const kode = /^\d{5}$/.test(S.kodeKBLI) ? S.kodeKBLI : undefined
  const kbli = useKbliDetail(kode, backendOnline)
  const d = kbli.data
  const eligible = d ? [
    d.tax_allowance?.eligible_kbli && 'Tax Allowance (PP 78/2019)',
    d.industri_pionir?.eligible_kbli && 'Industri Pionir (Tax Holiday)',
    d.industri_padat_karya?.eligible_kbli && 'Padat Karya (PMK 81/2024)',
  ].filter(Boolean) as string[] : []
  return (
    <Module id="investasi">
      <MoneyField
        id="nilaiInvestasi"
        label="Nilai rencana investasi baru"
        value={S.nilaiInvestasi ?? 0}
        onChange={(nilaiInvestasi) => patch({ nilaiInvestasi })}
        min={0}
        max={2_000_000_000_000}
        step={50_000_000_000}
        presets={[{ label: 'Rp500 M', value: 500_000_000_000 }, { label: 'Rp1,5 T', value: 1_500_000_000_000 }]}
      />
      <Field label="Provinsi lokasi investasi" htmlFor="selProvTA" hint="Tax Allowance tidak berlaku untuk investasi di DKI Jakarta pada bidang usaha tertentu." info="tax_allowance">
        <Select id="selProvTA" value={S.lokasiProvinsiTA ?? ''} onChange={(e) => patch({ lokasiProvinsiTA: e.target.value })}>
          <option value="">Pilih provinsi…</option>
          {PROVINSI.map((n) => <option key={n} value={n}>{n}</option>)}
        </Select>
      </Field>
      <div className="mb-3 rounded-[10px] border border-blue-border bg-blue-bg p-3 text-[13px] text-blue-text" aria-live="polite">
        {!kode
          ? 'Pilih bidang usaha di bagian 2 untuk melihat fasilitas yang mungkin berlaku. Kelayakan Tax Allowance dan Padat Karya dinilai otomatis dari bidang usaha, provinsi, dan status penanaman modal baru.'
          : kbli.isFetching ? 'Memeriksa bidang usaha…'
            : d ? (eligible.length > 0 ? <>Bidang usaha <b>{kode}</b> memenuhi syarat bidang untuk: <b>{eligible.join(', ')}</b>. Syarat lokasi dan lainnya dinilai di hasil.</> : <>Bidang usaha <b>{kode}</b> tidak termasuk daftar bidang usaha Tax Allowance, Pionir, maupun Padat Karya.</>)
              : 'Informasi bidang usaha belum tersedia.'}
      </div>
      <Check checked={!!S.isIndustriPionir} onChange={(isIndustriPionir) => patch({ isIndustriPionir })} title="Industri pionir" info="industri_pionir" />
      <Check checked={!!S.isPenanamanModalBaru} onChange={(isPenanamanModalBaru) => patch({ isPenanamanModalBaru })} title="Penanaman modal baru" />
      <Check checked={!!S.hasSKF} onChange={(hasSKF) => patch({ hasSKF })} title="Memiliki Surat Keterangan Fiskal (SKF)" info="skf" />
      <Check checked={!!S.isBelumPutusTaxHoliday} onChange={(isBelumPutusTaxHoliday) => patch({ isBelumPutusTaxHoliday })} title="Belum pernah putus Tax Holiday" />
    </Module>
  )
}

function ModuleBody({ id }: { id: TopicId }) {
  const { profile: S, patch } = useApp()
  switch (id) {
    case 'pbb': return <PbbModule />
    case 'investasi': return <InvestasiModule />
    case 'kendaraan': return <KendaraanModule />
    case 'spa': return <SpaModule />
    case 'ppn': return <PpnModule />
    case 'sewa':
      return (
        <Module id="sewa">
          <MoneyField id="sewaTB" label="Uang sewa tanah atau bangunan setahun" value={S.sewaTanahBangunan ?? 0} onChange={(sewaTanahBangunan) => patch({ sewaTanahBangunan })} min={0} max={2_000_000_000} step={10_000_000} presets={[{ label: 'Rp120 jt', value: 120_000_000 }, { label: 'Rp500 jt', value: 500_000_000 }]} />
          <Check checked={!!S.isJasaPenginapan} onChange={(isJasaPenginapan) => patch({ isJasaPenginapan })} title="Berupa jasa penginapan atau akomodasi" sub="Dikecualikan dari PP 34/2017." info="final_sewa" />
        </Module>
      )
    case 'deposito':
      return (
        <Module id="deposito">
          <MoneyField id="bungaDep" label="Bunga deposito atau tabungan setahun" value={S.bungaDeposito ?? 0} onChange={(bungaDeposito) => patch({ bungaDeposito })} min={0} max={500_000_000} step={5_000_000} presets={[{ label: 'Rp10 jt', value: 10_000_000 }, { label: 'Rp50 jt', value: 50_000_000 }]} />
          <MoneyField id="pokokDep" label="Pokok deposito atau tabungan" value={S.pokokDeposito ?? 0} onChange={(pokokDeposito) => patch({ pokokDeposito })} min={0} max={5_000_000_000} step={50_000_000} presets={[{ label: 'Rp1 M', value: 1_000_000_000 }]} />
          <Check checked={!!S.isDibawahPTKP} onChange={(isDibawahPTKP) => patch({ isDibawahPTKP })} title="Total penghasilan saya setahun masih di bawah PTKP" sub="Dapat membuat pajak final menjadi Rp0." info="ptkp" />
        </Module>
      )
    case 'konstruksi':
      return (
        <Module id="konstruksi">
          <MoneyField id="jasaKonst" label="Nilai bruto jasa konstruksi" value={S.jasaKonstruksi ?? 0} onChange={(jasaKonstruksi) => patch({ jasaKonstruksi })} min={0} max={5_000_000_000} step={50_000_000} presets={[{ label: 'Rp1 M', value: 1_000_000_000 }]} />
          <MoneyField id="pengalihanTB" label="Nilai pengalihan tanah atau bangunan" value={S.pengalihanTanahBangunan ?? 0} onChange={(pengalihanTanahBangunan) => patch({ pengalihanTanahBangunan })} min={0} max={5_000_000_000} step={50_000_000} presets={[{ label: 'Rp500 jt', value: 500_000_000 }]} />
          <Callout tone="info" className="text-xs">
            <span className="flex items-start justify-between gap-2">
              <span><b>Asumsi perhitungan:</b> jasa konstruksi dihitung dengan tarif 2,65% (pekerjaan menengah/besar bersertifikat) dan pengalihan dengan tarif 2,5% (pengalihan umum). Jenis lain belum bisa dipilih di formulir ini.</span>
              <span className="flex shrink-0 gap-1"><InfoBtn term="final_konstruksi" /><InfoBtn term="pengalihan_tb" /></span>
            </span>
          </Callout>
        </Module>
      )
    case 'modal':
      return (
        <Module id="modal">
          <Check checked={!!S.isPPh23Modal} onChange={(isPPh23Modal) => patch({ isPPh23Modal })} title="Saya penerima penghasilan modal (dividen, bunga, royalti)" info="pph23" />
          <Check checked={!!S.isBankPenerima} onChange={(isBankPenerima) => patch({ isBankPenerima })} title="Penerimanya adalah bank" sub="Bank dikecualikan dari PPh 23 atas bunga." />
        </Module>
      )
  }
}

export function TopicsCard({ n }: { n: number }) {
  const { profile: S, patch } = useApp()
  const available = topicsFor(S.tipe)
  const groups = (['daerah', 'khusus', 'usaha'] as TopicGroup[])
    .map((g) => ({ g, items: available.filter((t) => t.group === g) }))
    .filter((x) => x.items.length > 0)
  const active = available.filter((t) => isTopicOn(S, t.id))

  return (
    <Card>
      <SectionHeading
        n={n}
        title="Topik pajak lain yang berlaku untuk Anda"
        desc="Opsional. Pilih hanya yang sesuai; pertanyaan untuk topik terpilih muncul di bawahnya. Ikon info menjelaskan tiap topik beserta dasar hukumnya."
      />
      <div className="space-y-5">
        {groups.map(({ g, items }) => (
          <div key={g}>
            <h3 className="mb-0.5 text-sm font-bold">{TOPIC_GROUP_LABEL[g].title}</h3>
            <p className="mb-2 text-[13px] text-muted">{TOPIC_GROUP_LABEL[g].desc}</p>
            <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
              {items.map((t) => (
                <TopicTile key={t.id} id={t.id} on={isTopicOn(S, t.id)} onToggle={() => patch(topicPatch(S, t.id, !isTopicOn(S, t.id)))} />
              ))}
            </div>
          </div>
        ))}
      </div>
      {active.length > 0 && (
        <div className="mt-5 space-y-3 border-t border-line pt-5">
          {active.map((t) => <ModuleBody key={t.id} id={t.id} />)}
        </div>
      )}
    </Card>
  )
}

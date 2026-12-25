import { memo, useMemo } from 'react'
import { JOB_BY_ID } from '../../lib/data'
import { ALL_KBLI } from '../../lib/kbliData'
import { normalizeJobId, type ExtraJobItem } from '../../lib/tax'
import { Field, MoneyField, SearchSelect, type SearchOption } from '../ui'
import { nppnByZone, PRIMARY_JOB_OPTIONS } from './options'

const OMZET_PRESETS = [
  { label: 'Rp50 jt', value: 50_000_000 },
  { label: 'Rp200 jt', value: 200_000_000 },
  { label: 'Rp500 jt', value: 500_000_000 },
]

const ExtraJobCard = memo(function ExtraJobCard({
  item, idx, zona, onChange, onRemove,
}: {
  item: ExtraJobItem
  idx: number
  zona: string
  onChange: (next: ExtraJobItem) => void
  onRemove: () => void
}) {
  const exJob = JOB_BY_ID[normalizeJobId(item.jobId)]
  const exIsFree = exJob?.kategori === 'PekerjaanBebas'
  const exIsBizOrFree = exJob && (exJob.kategori === 'PekerjaanBebas' || exJob.kategori === 'UsahaDagangJasa')

  // Dibangun sekali per (jenis pekerjaan, zona); tidak lagi dihitung ulang setiap ketikan omzet.
  const kbliOpts = useMemo<SearchOption[]>(() => {
    if (!exIsBizOrFree) return []
    const toOpt = (k: (typeof ALL_KBLI)[number], group: string): SearchOption => {
      const pct = nppnByZone(k, zona)
      return { value: k.kode, label: `${k.kode} – ${k.nama}`, sub: `Norma Penghasilan Neto ${pct}%`, group, badge: `NPPN ${pct}%` }
    }
    const matched = ALL_KBLI.filter((k) => k.jobs?.includes(item.jobId))
    const matchedSet = new Set(matched.map((k) => k.kode))
    return [
      { value: '', label: `Standar ${exJob?.label ?? 'Profesi'}`, sub: 'Menggunakan tarif norma standar wilayah domisili', group: 'Standar', badge: 'Default' },
      ...matched.map((k) => toOpt(k, `Rekomendasi ${exJob?.label ?? 'Profesi'}`)),
      ...ALL_KBLI.filter((k) => !matchedSet.has(k.kode)).map((k) => toOpt(k, 'Semua KBLI / KLU')),
    ]
  }, [item.jobId, zona, exIsBizOrFree, exJob?.label])

  return (
    <div className="rounded-xl border border-line bg-[#faf8f9] p-3">
      <div className="mb-2 flex items-center justify-between">
        <h3 className="text-sm font-bold text-wine">Pekerjaan atau usaha tambahan #{idx + 1}</h3>
        <button
          type="button"
          onClick={onRemove}
          aria-label={`Hapus pekerjaan atau usaha tambahan #${idx + 1}`}
          className="min-h-8 cursor-pointer rounded border border-red-200 bg-red-50 px-2.5 text-xs font-semibold text-red-700 transition-colors hover:bg-red-100"
        >
          Hapus
        </button>
      </div>

      <Field
        label="Kategori dan jenis pekerjaan"
        hint={exIsFree ? 'Pekerjaan bebas tidak diperkenankan menggunakan PPh Final 0,5% (PP 55/2022 Ps. 56(4)).' : undefined}
      >
        <SearchSelect
          label={`Jenis pekerjaan tambahan #${idx + 1}`}
          value={item.jobId}
          options={PRIMARY_JOB_OPTIONS}
          onChange={(jobId) => onChange({ ...item, jobId, kodeKBLI: '' })}
          searchPlaceholder="Cari pekerjaan atau usaha tambahan…"
        />
      </Field>

      {exIsBizOrFree && (
        <>
          <Field label="Spesifikasi bidang / KLU">
            <SearchSelect
              label={`Bidang usaha tambahan #${idx + 1}`}
              value={item.kodeKBLI}
              options={kbliOpts}
              onChange={(kodeKBLI) => onChange({ ...item, kodeKBLI })}
              searchPlaceholder="Cari KLU (mis. warung makan, restoran, kayu, konsultan)…"
              maxVisible={80}
            />
          </Field>
          <MoneyField
            id={`omzet_${item.id}`}
            label="Peredaran bruto / omzet setahun"
            value={item.omzet}
            onChange={(omzet) => onChange({ ...item, omzet })}
            min={0}
            max={6_000_000_000}
            step={5_000_000}
            presets={OMZET_PRESETS}
          />
        </>
      )}
    </div>
  )
})

export function ExtraJobsEditor({
  extras, zona, onChange,
}: {
  extras: ExtraJobItem[]
  zona: string
  onChange: (next: ExtraJobItem[]) => void
}) {
  return (
    <div className="mt-3 space-y-3">
      {extras.map((item, idx) => (
        <ExtraJobCard
          key={item.id}
          item={item}
          idx={idx}
          zona={zona}
          onChange={(next) => onChange(extras.map((x) => (x.id === item.id ? next : x)))}
          onRemove={() => onChange(extras.filter((x) => x.id !== item.id))}
        />
      ))}
      <button
        type="button"
        onClick={() => onChange([...extras, { id: `extra_${Date.now()}`, jobId: 'Konsultan', kodeKBLI: '', omzet: 0 }])}
        className="min-h-11 w-full cursor-pointer rounded-xl border border-dashed border-wine bg-[#faf4f7] py-2 text-sm font-bold text-wine transition-colors hover:bg-[#f3e6ec]"
      >
        + Tambah pekerjaan atau usaha lain
      </button>
    </div>
  )
}

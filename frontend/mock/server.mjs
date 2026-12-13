// Mock server ringan (zero dependency) di port 8000 yang meniru kontrak
// kbr_pajak/backend/main.py saat developer frontend bekerja tanpa Python/Java HermiT.
import http from 'node:http'
import { URL } from 'node:url'

const PORT = Number(process.env.PORT || 8000)

const PEMDA = [
  { pemda_id: 'PROV_DKI_JAKARTA', nama_resmi: 'Provinsi DKI Jakarta', tingkat: 'PROV', is_dki_jakarta: true, nppn_wilayah_kelompok: '10_IbuKota_Provinsi', pbb: 0.5, njoptkp: 60000000, doc: 'PERDA-PROV-DKI-JAKARTA-2024-1' },
  { pemda_id: 'KOTA_SURABAYA', nama_resmi: 'Kota Surabaya', tingkat: 'KOTA', is_dki_jakarta: false, nppn_wilayah_kelompok: '10_IbuKota_Provinsi', pbb: 0.15, njoptkp: 15000000, doc: 'PERDA-KOTA-SURABAYA-2023-7' },
  { pemda_id: 'KOTA_SEMARANG', nama_resmi: 'Kota Semarang', tingkat: 'KOTA', is_dki_jakarta: false, nppn_wilayah_kelompok: '10_IbuKota_Provinsi', pbb: 0.3, njoptkp: 10000000, doc: 'PERDA-KOTA-SEMARANG-2023-10' },
  { pemda_id: 'KOTA_BANDUNG', nama_resmi: 'Kota Bandung', tingkat: 'KOTA', is_dki_jakarta: false, nppn_wilayah_kelompok: '10_IbuKota_Provinsi', pbb: 0.15, njoptkp: 10000000, doc: 'PERDA-KOTA-BANDUNG-2023-8' },
  { pemda_id: 'KOTA_SURAKARTA', nama_resmi: 'Kota Surakarta', tingkat: 'KOTA', is_dki_jakarta: false, nppn_wilayah_kelompok: 'IbuKota_Provinsi_Lain', pbb: 0.15, njoptkp: 10000000, doc: 'PERDA-KOTA-SURAKARTA-2023-14' },
  { pemda_id: 'KOTA_YOGYAKARTA', nama_resmi: 'Kota Yogyakarta', tingkat: 'KOTA', is_dki_jakarta: false, nppn_wilayah_kelompok: 'IbuKota_Provinsi_Lain', pbb: 0.15, njoptkp: 10000000, doc: 'PERDA-KOTA-YOGYAKARTA-2023-10' },
  { pemda_id: 'KAB_SLEMAN', nama_resmi: 'Kabupaten Sleman', tingkat: 'KAB', is_dki_jakarta: false, nppn_wilayah_kelompok: 'Daerah_Lain', pbb: 0.15, njoptkp: 10000000, doc: 'PERDA-KAB-SLEMAN-2023-13' },
  { pemda_id: 'KAB_SUKOHARJO', nama_resmi: 'Kabupaten Sukoharjo', tingkat: 'KAB', is_dki_jakarta: false, nppn_wilayah_kelompok: 'Daerah_Lain', pbb: 0.15, njoptkp: 10000000, doc: 'PERDA-KAB-SUKOHARJO-2023-11' },
  { pemda_id: 'KAB_BOGOR', nama_resmi: 'Kabupaten Bogor', tingkat: 'KAB', is_dki_jakarta: false, nppn_wilayah_kelompok: 'Daerah_Lain', pbb: 0.15, njoptkp: 10000000, doc: 'PERDA-KAB-BOGOR-2023-2' },
]

const KBLI = [
  { kode_kbli: '86201', uraian: 'Praktik Dokter Umum', p1: 50, p2: 50, p3: 50, job: 'Dokter' },
  { kode_kbli: '69100', uraian: 'Aktivitas Hukum (Pengacara & Notaris)', p1: 50, p2: 50, p3: 50, job: 'Pengacara' },
  { kode_kbli: '62019', uraian: 'Aktivitas Pemrograman Komputer Lainnya', p1: 50, p2: 47.5, p3: 45, job: 'Konsultan' },
  { kode_kbli: '47919', uraian: 'Perdagangan Eceran Melalui Media (E-Commerce)', p1: 30, p2: 25, p3: 20, job: 'Pedagang_ECommerce' },
  { kode_kbli: '56102', uraian: 'Rumah/Warung Makan Kuliner', p1: 25, p2: 20, p3: 20, job: 'Usaha_Kuliner_Warung' },
]

function json(res, status, data) {
  res.writeHead(status, { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' })
  res.end(JSON.stringify(data))
}

http.createServer((req, res) => {
  const u = new URL(req.url || '/', `http://127.0.0.1:${PORT}`)
  const p = u.pathname.replace(/^\/api/, '')

  if (req.method === 'OPTIONS') {
    res.writeHead(204, { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Methods': '*', 'Access-Control-Allow-Headers': '*' })
    return res.end()
  }

  if (p === '/health') {
    return json(res, 200, { status: 'ok', reasoning_owl_exists: true, perda_ttl_exists: true, kbli_ttl_exists: true, ter_ttl_exists: true, swrl_rules: 97, reasoning_classes: 156, reasoning_individuals: 436, full_rules_exported: 12907 })
  }

  if (p === '/perda') {
    const q = (u.searchParams.get('q') || '').toLowerCase()
    const results = PEMDA.filter((x) => !q || x.nama_resmi.toLowerCase().includes(q) || x.pemda_id.toLowerCase().includes(q))
    return json(res, 200, { count: results.length, results })
  }

  if (p.startsWith('/perda/')) {
    const id = decodeURIComponent(p.slice('/perda/'.length))
    const found = PEMDA.find((x) => x.pemda_id === id)
    if (!found) return json(res, 404, { detail: `Pemda '${id}' tidak ada di mock` })
    return json(res, 200, {
      ...found,
      tarif_daerah: {
        PBB_P2: { tarif_persen: found.pbb, nominal_idr: null, document_id: found.doc, source_locator: `${found.doc}#BT/8`, source_quote: `Tarif PBB-P2 ditetapkan sebesar ${found.pbb}%.`, is_perda_perubahan: false },
        NJOPTKP: { tarif_persen: null, nominal_idr: found.njoptkp, document_id: found.doc, source_locator: `${found.doc}#BT/7`, source_quote: `NJOPTKP ditetapkan sebesar Rp${found.njoptkp.toLocaleString('id-ID')}.`, is_perda_perubahan: false },
      },
    })
  }

  if (p === '/kbli') {
    const q = (u.searchParams.get('q') || '').toLowerCase()
    const results = KBLI.filter((x) => !q || x.uraian.toLowerCase().includes(q) || x.kode_kbli.includes(q))
      .map((x) => ({ kode_kbli: x.kode_kbli, uraian: x.uraian, nppn_10ibukota: x.p1, is_tax_allowance: false, is_industri_pionir: false, is_industri_padat_karya: false, is_jasa_konstruksi: false }))
    return json(res, 200, { count: results.length, results })
  }

  if (p.startsWith('/kbli/')) {
    const code = decodeURIComponent(p.slice('/kbli/'.length))
    const x = KBLI.find((k) => k.kode_kbli === code) || KBLI[2]
    return json(res, 200, {
      kode_kbli: x.kode_kbli, uri: `http://pajak.go.id/kbr#KBLI_${x.kode_kbli}`, uraian: x.uraian,
      nppn_op: { '10_IbuKota_Provinsi': x.p1, IbuKota_Provinsi_Lain: x.p2, Daerah_Lain: x.p3 },
      nppn_pemeriksaan_op: { '10_IbuKota_Provinsi': x.p1, IbuKota_Provinsi_Lain: x.p2, Daerah_Lain: x.p3 },
      nppn_pemeriksaan_badan: { '10_IbuKota_Provinsi': 25, IbuKota_Provinsi_Lain: 20, Daerah_Lain: 20 },
      tax_allowance: { eligible_kbli: false, lampiran: null, provinsi_syarat: null, kecuali_dki: false },
      industri_pionir: { eligible_kbli: false, sektor: null, subkode: null },
      industri_padat_karya: { eligible_kbli: false, provinsi_syarat: null, kecuali_dki: false },
      terkait_jenis_pekerjaan: x.job, is_jasa_konstruksi: false,
    })
  }

  if (p === '/reason' && req.method === 'POST') {
    let body = ''
    req.on('data', (c) => { body += c })
    req.on('end', () => {
      const payload = JSON.parse(body || '{}')
      const pr = payload.properties || {}
      const isOP = payload.wp_kind === 'OrangPribadi'
      return json(res, 200, {
        wp_id: payload.wp_id || 'WP_Mock_001',
        wp_kind: payload.wp_kind || 'OrangPribadi',
        applied_properties: pr,
        direct_classes: [payload.wp_kind || 'OrangPribadi'],
        inferred_classes: isOP
          ? ['OrangPribadi', 'SubjekPajakAktif', 'WajibPajak', 'OP_SubjekDalamNegeri', 'OP_TER_Kategori_A', 'OP_PekerjaBebas_LayakNPPN']
          : ['Badan', 'BadanDalamNegeri', 'SubjekPajakAktif', 'WajibPajak', 'BadanLayakPasal31E'],
        tarif: isOP
          ? [{ id: 'Tarif_PPh21_TER_Bulanan_Kategori_A', label: 'Tarif Efektif Bulanan (TER) Kategori A PP 58/2023', tarif_persen: 1.5, justifikasi: [{ rule_id: 'R-PP-2023-58', source_locator: 'PP-2023-58#BT/2', source_quote: 'Tarif efektif bulanan Kategori A diterapkan atas penghasilan bruto bulanan.', regulasi: ['PP-2023-58'], mk_refs: [], sema_refs: [] }] }]
          : [{ id: 'Tarif_PPhBadan_22Pct', label: 'Tarif PPh Badan Umum 22% (Pasal 17 ayat (1) huruf b UU PPh)', tarif_persen: 22, justifikasi: [{ rule_id: 'R-UU-1983-7', source_locator: 'UU-1983-7#BT/17', source_quote: 'Tarif PPh Badan sebesar 22%.', regulasi: ['UU-1983-7'], mk_refs: [], sema_refs: [] }] }],
        fasilitas: isOP
          ? [{ id: 'Fasilitas_NPPN_OP_Dibawah_4_8M', label: 'Fasilitas Penggunaan Norma Penghitungan Penghasilan Neto (NPPN)', tarif_persen: null, justifikasi: [{ rule_id: 'R-PER-2015-17', source_locator: 'PER-2015-17#BT/3', source_quote: 'WP OP omzet < Rp4,8 M dapat menghitung neto dengan NPPN.', regulasi: ['PER-2015-17'], mk_refs: [], sema_refs: [] }] }]
          : [{ id: 'Fasilitas_Pasal31E_Diskon50Pct_11Pct', label: 'Fasilitas Pengurangan Tarif 50% Pasal 31E UU PPh', tarif_persen: 11, justifikasi: [{ rule_id: 'R-UU-1983-7-31E', source_locator: 'UU-1983-7#BT/31E', source_quote: 'Pengurangan tarif sebesar 50% atas PKP bagian omzet s.d. Rp4,8 M.', regulasi: ['UU-1983-7'], mk_refs: [], sema_refs: [] }] }],
        kewajiban: [
          { id: 'Kewajiban_LaporSPT', label: 'Kewajiban Penyampaian SPT Tahunan', tarif_persen: null, justifikasi: [{ rule_id: 'R-UU-1983-6-3', source_locator: 'UU-1983-6#BT/3', source_quote: 'Setiap Wajib Pajak wajib mengisi dan menyampaikan SPT.', regulasi: ['UU-1983-6'], mk_refs: [], sema_refs: [] }] },
        ],
        sanksi: [
          ...(pr.isTerlambatLaporSPT
            ? [{ id: isOP ? 'Sanksi_Denda_KUP_SPT_OP_100Rb' : 'Sanksi_Denda_KUP_SPT_Badan_1Jt', label: `Sanksi Administrasi Denda Keterlambatan SPT Tahunan (${isOP ? 'Rp100.000' : 'Rp1.000.000'})`, tarif_persen: null, justifikasi: [{ rule_id: 'R-UU-1983-6-7', source_locator: 'UU-1983-6#BT/7', source_quote: 'Apabila SPT tidak disampaikan dalam jangka waktu dikenai sanksi administrasi denda.', regulasi: ['UU-1983-6'], mk_refs: [], sema_refs: [] }] }]
            : []),
          ...(pr.isTerlambatLaporSPTMasaPPN
            ? [{ id: 'Sanksi_Denda_KUP_SPT_MasaPPN_500Rb', label: 'Sanksi Administrasi Denda Keterlambatan SPT Masa PPN (Rp500.000)', tarif_persen: null, justifikasi: [{ rule_id: 'R-UU-1983-6-7-PPN', source_locator: 'UU-1983-6#BT/7', source_quote: 'Surat Pemberitahuan Masa Pajak Pertambahan Nilai dikenai sanksi administrasi denda sebesar Rp500.000,00.', regulasi: ['UU-1983-6'], mk_refs: [], sema_refs: [] }] }]
            : []),
          ...(pr.isTidakMenyelenggarakanPembukuanPencatatan
            ? [{ id: 'Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5', label: 'Penetapan Penghasilan Neto dengan Norma Pemeriksaan (Pasal 14 ayat 5 UU PPh)', tarif_persen: null, justifikasi: [{ rule_id: 'R-UU-1983-7-14', source_locator: 'UU-1983-7#BT/14', source_quote: 'Wajib Pajak yang tidak atau tidak sepenuhnya menyelenggarakan pembukuan atau tidak memperlihatkan pencatatan dihitung dengan norma penghitungan.', regulasi: ['UU-1983-7'], mk_refs: [], sema_refs: [] }] }]
            : []),
          ...(pr.isKurangBayarSKPKB
            ? [{ id: 'Sanksi_Bunga_SKPKB_Pasal13_2', label: 'Sanksi Administrasi Bunga SKPKB Berdasarkan Tarif Suku Bunga Acuan Kemenkeu', tarif_persen: 1.8, justifikasi: [{ rule_id: 'R-UU-1983-6-13-2', source_locator: 'UU-1983-6#BT/13', source_quote: 'Jumlah kekurangan pajak terutang dalam SKPKB ditambah dengan sanksi administrasi berupa bunga.', regulasi: ['UU-1983-6'], mk_refs: [], sema_refs: [] }] }]
            : []),
          ...(pr.isTidakSetorPajakDipungut
            ? [{ id: 'Sanksi_Kenaikan_75Pct_TidakSetor_Pasal13_3', label: 'Sanksi Kenaikan 75% Pajak Dipotong/Dipungut Tidak Disetor (Pasal 13 ayat 3b KUP)', tarif_persen: 75, justifikasi: [{ rule_id: 'R-UU-1983-6-13-3', source_locator: 'UU-1983-6#BT/13', source_quote: 'Kenaikan sebesar 75% dari Pajak Penghasilan yang dipotong atau dipungut tetapi tidak atau kurang disetor.', regulasi: ['UU-1983-6'], mk_refs: [], sema_refs: [] }] }]
            : []),
          ...(pr.isKeberatanDitolak
            ? [{ id: 'Sanksi_Keberatan_30Pct', label: 'Sanksi Administrasi Denda 30% Keputusan Keberatan Ditolak (Pasal 25 ayat 9 KUP)', tarif_persen: 30, justifikasi: [{ rule_id: 'R-UU-1983-6-25-9', source_locator: 'UU-1983-6#BT/25', source_quote: 'Dalam hal keberatan Wajib Pajak ditolak atau dikabulkan sebagian, Wajib Pajak dikenai sanksi administrasi berupa denda sebesar 30%.', regulasi: ['UU-1983-6'], mk_refs: [], sema_refs: [] }] }]
            : []),
          ...(pr.isBandingDitolak
            ? [{ id: 'Sanksi_Banding_60Pct', label: 'Sanksi Administrasi Denda 60% Putusan Banding Ditolak (Pasal 27 ayat 5d KUP)', tarif_persen: 60, justifikasi: [{ rule_id: 'R-UU-1983-6-27-5d', source_locator: 'UU-1983-6#BT/27', source_quote: 'Dalam hal permohonan banding ditolak atau dikabulkan sebagian, Wajib Pajak dikenai sanksi administrasi berupa denda sebesar 60%.', regulasi: ['UU-1983-6'], mk_refs: [], sema_refs: [] }] }]
            : []),
          ...(pr.hasNPWP === false
            ? [{ id: 'Sanksi_PPh23_Kenaikan100Pct_NonNPWP', label: 'Sanksi Kenaikan Tarif Pemotongan PPh 100% Lebih Tinggi bagi Transaksi Non-NPWP', tarif_persen: 100, justifikasi: [{ rule_id: 'R-UU-1983-7-23-1a', source_locator: 'UU-1983-7#BT/23', source_quote: 'Dalam hal Wajib Pajak yang tidak memiliki NPWP, besarnya tarif pemotongan lebih tinggi 100%.', regulasi: ['UU-1983-7'], mk_refs: [], sema_refs: [] }] }]
            : []),
        ],
        estimasi_pajak: { metode: 'Mock SPARQL BIND', rincian: {} },
        reasoner: 'Mock HermiT Server',
        elapsed_ms: 42.7,
      })
    })
    return
  }

  if (p === '/sparql/provenance') {
    const q = u.searchParams.get('q') || ''
    return json(res, 200, {
      count: 1,
      results: [{ rule_id: 'R-PP-2022-55-56', document_id: 'PP-2022-55', source_locator: 'PP-2022-55#BT/56', source_quote: `Hasil pencarian SPARQL untuk "${q}": Tidak termasuk penghasilan usaha yang dikenai PPh final meliputi jasa sehubungan dengan pekerjaan bebas.` }],
    })
  }

  return json(res, 404, { detail: `Not found: ${p}` })
}).listen(PORT, () => console.log(`Mock KBR Pajak API listening on http://127.0.0.1:${PORT}`))

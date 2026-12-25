/**
 * Glosarium istilah pajak: pengertian singkat + dasar hukum yang bisa dibuka.
 *
 * Catatan penting tentang isi:
 *  - Definisi ditulis sebagai parafrasa dari kutipan yang tercantum di `sources`, dan belum divalidasi pakar.
 *    Hal yang tidak ada di korpus sengaja dinyatakan tidak tersedia (mis. kriteria rinci "urutan kendaraan").
 *  - Setiap `loc` dicek terhadap korpus oleh `npm run gen:sources` (gagal bila lokasi tidak ada atau
 *    token `expect` tidak ditemukan di teks pasal), jadi rujukan tidak bisa diam-diam rusak.
 *  - Berkas ini hanya memakai sintaks TypeScript yang bisa "dihapus" (tanpa enum/namespace) supaya
 *    bisa diimpor langsung oleh Node di skrip pembangkit.
 */

export interface GlossarySource {
  /** Nama pendek yang dibaca manusia, mis. "UU PPh Pasal 7". */
  label: string
  /** Lokasi di korpus: "DOKUMEN#BT/pasal[/ayat]" atau hanya "DOKUMEN" (tanpa kutipan pasal). */
  loc: string
  /** Token yang harus muncul di teks pasal (diperiksa otomatis, tidak peka huruf besar/kecil). */
  expect?: string[]
  /** Catatan untuk pembaca, mis. peringatan salah baca OCR. */
  note?: string
}

export interface GlossaryTerm {
  id: string
  term: string
  short: string
  body: string[]
  sources: GlossarySource[]
  /** ID istilah terkait. */
  see?: string[]
  /** Bukan ketentuan hukum: asumsi atau konvensi aplikasi ini. */
  assumption?: boolean
}

const OCR_PKB = 'Teks sumber tertulis "60% (enam persen)". Angka dan huruf berbeda karena salah baca dokumen; besarnya mengikuti huruf, yaitu 6%. Periksa dokumen asli.'

export const GLOSSARY: Record<string, GlossaryTerm> = {
  ptkp: {
    id: 'ptkp',
    term: 'PTKP (Penghasilan Tidak Kena Pajak)',
    short: 'Batas penghasilan setahun yang tidak dikenai PPh orang pribadi.',
    body: [
      'PTKP adalah bagian penghasilan setahun yang tidak dikenai PPh. Besarnya mengikuti kondisi keluarga: nilai dasar untuk Wajib Pajak sendiri, tambahan bila kawin, tambahan bila penghasilan istri digabung, dan tambahan untuk tanggungan (paling banyak tiga orang).',
      'Di formulir ini kode statusnya: TK = tidak kawin, K = kawin, K/I = kawin dengan penghasilan istri digabung. Angka terakhir menunjukkan jumlah tanggungan.',
      'Nominal PTKP dapat disesuaikan melalui Peraturan Menteri Keuangan.',
    ],
    sources: [{ label: 'UU PPh Pasal 7', loc: 'UU-1983-7#BT/7', expect: ['kawin', 'tanggungan'] }],
    see: ['ter', 'pasal17'],
  },
  ter: {
    id: 'ter',
    term: 'TER (Tarif Efektif Rata-rata) PPh 21',
    short: 'Cara pemotong menghitung PPh 21 bulanan dengan persentase dari tabel.',
    body: [
      'Pemotong (biasanya kantor) menghitung PPh 21 bulanan dengan mengalikan penghasilan bruto bulan itu dengan tarif efektif dari tabel, tanpa menghitung lapisan tarif Pasal 17 setiap bulan.',
      'Tabel dibagi tiga kategori menurut status PTKP: A (TK/0, TK/1, K/0), B (TK/2, TK/3, K/1, K/2), dan C (K/3).',
      'Potongan Januari sampai November memakai TER. Pada masa pajak terakhir, PPh 21 setahun dihitung ulang dengan tarif Pasal 17 dan selisihnya diperhitungkan.',
    ],
    sources: [
      { label: 'PP 58/2023 Pasal 2', loc: 'PP-2023-58#BT/2', expect: ['tarif efektif'] },
      { label: 'PMK 168/2023 (contoh penghitungan)', loc: 'PMK-2023-168#BT/25', expect: ['kategori A'] },
    ],
    see: ['ptkp', 'pasal17', 'rekonsiliasi'],
  },
  pph21_bukan_pegawai: {
    id: 'pph21_bukan_pegawai',
    term: 'PPh 21 untuk bukan pegawai (pekerja bebas)',
    short: 'Dasar pemotongan 50% dari penghasilan bruto, lalu dikenai tarif Pasal 17.',
    body: [
      'Penerima penghasilan yang bukan pegawai, misalnya tenaga ahli dan pekerja bebas, dipotong PPh 21 dengan dasar pengenaan sebesar 50% dari jumlah penghasilan bruto. Atas dasar itu diterapkan tarif Pasal 17.',
      'Berbeda dari pegawai tetap, mereka tidak memakai tabel TER bulanan.',
    ],
    sources: [{ label: 'PMK 168/2023 Pasal 12', loc: 'PMK-2023-168#BT/12', expect: ['Bukan Pegawai', '50%'] }],
    see: ['pasal17', 'nppn', 'ter'],
  },
  pasal17: {
    id: 'pasal17',
    term: 'Tarif progresif PPh orang pribadi (Pasal 17)',
    short: 'Lima lapisan tarif atas Penghasilan Kena Pajak setahun.',
    body: [
      'PPh orang pribadi setahun dihitung dari Penghasilan Kena Pajak (PKP) dengan lima lapisan: 5% sampai Rp60 juta, 15% di atas Rp60 juta sampai Rp250 juta, 25% sampai Rp500 juta, 30% sampai Rp5 miliar, dan 35% di atas Rp5 miliar.',
      'Di aplikasi ini PKP dihitung dari penghasilan neto dikurangi PTKP.',
    ],
    sources: [{ label: 'UU PPh Pasal 17', loc: 'UU-1983-7#BT/17', expect: ['35%', '60.000.000'] }],
    see: ['ptkp', 'ter'],
  },
  nppn: {
    id: 'nppn',
    term: 'NPPN (Norma Penghitungan Penghasilan Neto)',
    short: 'Cara menghitung laba usaha dengan persentase tetap dari omzet.',
    body: [
      'Orang pribadi yang punya usaha atau pekerjaan bebas dengan peredaran bruto setahun kurang dari Rp4,8 miliar boleh menghitung penghasilan neto memakai norma (persentase dari peredaran bruto), tanpa pembukuan lengkap.',
      'Syaratnya memberitahukan pemakaian norma kepada Direktur Jenderal Pajak dalam tiga bulan pertama tahun pajak, dan menyelenggarakan pencatatan.',
      'Persentase norma berbeda menurut bidang usaha (KLU) dan zona wilayah. Pemakaian yang terlambat atau tanpa pencatatan dapat membuat penghasilan neto ditetapkan dengan norma pemeriksaan (Pasal 14 ayat (5)).',
    ],
    sources: [{ label: 'UU PPh Pasal 14', loc: 'UU-1983-7#BT/14', expect: ['Norma Penghitungan', '3 (tiga) bulan'] }],
    see: ['pembukuan', 'kbli'],
  },
  pembukuan: {
    id: 'pembukuan',
    term: 'Pembukuan dan pencatatan',
    short: 'Dua tingkat kewajiban administrasi: pembukuan lengkap atau pencatatan sederhana.',
    body: [
      'Orang pribadi yang menjalankan usaha atau pekerjaan bebas, dan semua Wajib Pajak badan, wajib menyelenggarakan pembukuan.',
      'Dikecualikan dari pembukuan, tetapi tetap wajib melakukan pencatatan, orang pribadi yang boleh memakai norma (NPPN).',
      'Pembukuan adalah proses pencatatan teratur atas data keuangan: harta, kewajiban, modal, penghasilan dan biaya.',
    ],
    sources: [
      { label: 'UU KUP Pasal 28', loc: 'UU-1983-6#BT/28', expect: ['pembukuan', 'pencatatan'] },
      { label: 'UU KUP Pasal 1 (pengertian)', loc: 'UU-1983-6#BT/1', expect: ['Pembukuan adalah'] },
    ],
    see: ['nppn', 'skema_normal'],
  },
  skema_normal: {
    id: 'skema_normal',
    term: 'Skema Normal (pembukuan)',
    short: 'Pajak dihitung dari laba bersih menurut pembukuan, bukan dari norma atau persen omzet.',
    body: [
      'Pada skema normal, pajak dihitung dari laba bersih yang tercatat dalam pembukuan, dikurangi PTKP (orang pribadi), lalu dikenai tarif Pasal 17.',
      'Kerugian usaha dapat dikompensasikan, tetapi Wajib Pajak wajib menyelenggarakan pembukuan lengkap.',
      'Aplikasi ini memperkirakan laba bersih dengan margin yang bisa Anda ubah. Angka itu asumsi, bukan angka dari pembukuan Anda.',
    ],
    sources: [
      { label: 'UU PPh Pasal 17', loc: 'UU-1983-7#BT/17', expect: ['35%'] },
      { label: 'UU KUP Pasal 28', loc: 'UU-1983-6#BT/28', expect: ['pembukuan'] },
    ],
    see: ['margin_laba', 'pembukuan', 'nppn'],
  },
  margin_laba: {
    id: 'margin_laba',
    term: 'Margin laba bersih (asumsi)',
    short: 'Perkiraan laba bersih sebagai persen dari omzet. Bukan ketentuan hukum.',
    body: [
      'Margin laba bersih adalah perkiraan berapa persen omzet yang menjadi laba setelah biaya. Aplikasi memakainya hanya untuk memperkirakan pajak pada Skema Normal.',
      'Nilai awalnya 15% sebagai titik awal. Ganti dengan margin usaha Anda yang sebenarnya, karena hasil estimasi berubah mengikuti angka ini.',
    ],
    sources: [],
    assumption: true,
    see: ['skema_normal'],
  },
  kbli: {
    id: 'kbli',
    term: 'KBLI / KLU (bidang usaha)',
    short: 'Kode 5 digit jenis kegiatan usaha.',
    body: [
      'KBLI (Klasifikasi Baku Lapangan Usaha Indonesia), di pajak disebut KLU, adalah kode 5 digit untuk jenis kegiatan usaha atau pekerjaan.',
      'Aplikasi memakainya untuk dua hal: menentukan persentase norma (NPPN) menurut zona wilayah, dan menilai apakah bidang usaha termasuk penerima fasilitas (Tax Allowance, Industri Pionir, Padat Karya).',
    ],
    sources: [],
    assumption: true,
    see: ['nppn', 'tax_allowance'],
  },
  final_umkm: {
    id: 'final_umkm',
    term: 'PPh Final UMKM 0,5%',
    short: '0,5% dari omzet bagi usaha dengan peredaran bruto tertentu.',
    body: [
      'Wajib Pajak dalam negeri dengan peredaran bruto tertentu dikenai PPh bersifat final sebesar 0,5% dari peredaran bruto (batas yang dipakai aplikasi: Rp4,8 miliar setahun).',
      'Untuk orang pribadi, bagian peredaran bruto sampai Rp500 juta setahun tidak dikenai PPh.',
      'Penghasilan dari jasa sehubungan dengan pekerjaan bebas tidak termasuk, sehingga dokter, pengacara, konsultan, dan sejenisnya tidak bisa memakainya.',
      'Ada batas waktu pemakaian: paling lama 7 tahun pajak bagi orang pribadi; 4 tahun bagi koperasi, CV, firma, dan perseroan perorangan; dan 3 tahun bagi perseroan terbatas.',
    ],
    sources: [
      { label: 'PP 55/2022 Pasal 56', loc: 'PP-2022-55#BT/56', expect: ['pekerjaan bebas'] },
      { label: 'PP 55/2022 Pasal 59', loc: 'PP-2022-55#BT/59', expect: ['7 (tujuh)', '4 (empat)', '3 (tiga)'] },
      { label: 'UU PPh Pasal 7 ayat (2a)', loc: 'UU-1983-7#BT/7', expect: ['500.000.000'] },
    ],
    see: ['nppn', 'skema_normal', 'pasal31e'],
  },
  pasal31e: {
    id: 'pasal31e',
    term: 'Fasilitas Pasal 31E (diskon tarif badan)',
    short: 'Pengurangan tarif 50% atas laba dari omzet sampai Rp4,8 miliar.',
    body: [
      'Wajib Pajak badan dalam negeri dengan peredaran bruto sampai Rp50 miliar mendapat pengurangan tarif 50% dari tarif Pasal 17, atas Penghasilan Kena Pajak dari bagian peredaran bruto sampai Rp4,8 miliar.',
      'Bagian laba di luar itu memakai tarif biasa. Karena itu tarif efektifnya antara 11% dan 22%, tergantung omzet.',
    ],
    sources: [{ label: 'UU PPh Pasal 31E', loc: 'UU-1983-7#BT/31E', expect: ['50%', '50.000.000.000'] }],
    see: ['tarif_badan', 'final_umkm'],
  },
  tarif_badan: {
    id: 'tarif_badan',
    term: 'Tarif PPh Badan (22% dan PT Tbk 19%)',
    short: 'Tarif umum badan 22%; perseroan terbuka yang memenuhi syarat 19%.',
    body: [
      'Tarif PPh Wajib Pajak badan dalam negeri dan bentuk usaha tetap adalah 22%.',
      'Perseroan terbuka yang memenuhi syarat mendapat tarif 3 poin lebih rendah, yaitu 19%. Syarat yang dipakai aplikasi: saham publik paling sedikit 40%, dimiliki paling sedikit 300 pihak, dan syarat itu terpenuhi paling sedikit 183 hari.',
    ],
    sources: [{ label: 'UU PPh Pasal 17', loc: 'UU-1983-7#BT/17', expect: ['22%'] }],
    see: ['pasal31e', 'pt_tbk'],
  },
  pt_tbk: {
    id: 'pt_tbk',
    term: 'PT Terbuka (Tbk)',
    short: 'Perseroan yang sahamnya dimiliki publik dalam jumlah tertentu.',
    body: [
      'Di aplikasi ini PT Tbk berarti perseroan terbuka yang memenuhi syarat tarif preferensi: saham publik paling sedikit 40%, dimiliki paling sedikit 300 pihak, selama paling sedikit 183 hari. Bila syarat tidak terpenuhi, tarifnya 22%.',
      'Aplikasi mengisi angka-angka syarat itu secara otomatis ketika Anda memilih PT Tbk.',
    ],
    sources: [{ label: 'UU PPh Pasal 17', loc: 'UU-1983-7#BT/17', expect: ['22%'] }],
    see: ['tarif_badan'],
  },
  perseroan_perorangan: {
    id: 'perseroan_perorangan',
    term: 'Perseroan perorangan',
    short: 'Perseroan yang didirikan oleh satu orang.',
    body: [
      'Perseroan perorangan adalah badan berbentuk perseroan yang didirikan oleh satu orang. PP 55/2022 memasukkannya, bersama koperasi, sebagai badan yang dapat memakai PPh Final UMKM.',
    ],
    sources: [{ label: 'PP 55/2022 Pasal 57', loc: 'PP-2022-55#BT/57', expect: ['perseroan perorangan'] }],
    see: ['final_umkm'],
  },
  but: {
    id: 'but',
    term: 'BUT (Bentuk Usaha Tetap)',
    short: 'Usaha di Indonesia milik subjek pajak luar negeri.',
    body: [
      'Bentuk usaha tetap diperlakukan seperti badan dalam hal perpajakan, sehingga dikenai tarif PPh Badan 22%.',
      'Laba setelah pajak yang dibawa keluar dikenai PPh Pasal 26 ayat (4) sebesar 20% (branch profit tax).',
      'BUT tidak boleh memakai PPh Final UMKM maupun fasilitas Pasal 31E.',
    ],
    sources: [
      { label: 'UU PPh Pasal 2', loc: 'UU-1983-7#BT/2', expect: ['bentuk usaha tetap'] },
      { label: 'UU PPh Pasal 26', loc: 'UU-1983-7#BT/26', expect: ['20%'] },
    ],
    see: ['spln', 'tarif_badan'],
  },
  spln: {
    id: 'spln',
    term: 'Subjek Pajak Luar Negeri (orang pribadi)',
    short: 'Orang pribadi yang tidak memenuhi kriteria subjek pajak dalam negeri.',
    body: [
      'Orang pribadi menjadi subjek pajak dalam negeri bila bertempat tinggal di Indonesia, berada di Indonesia lebih dari 183 hari dalam 12 bulan, atau dalam satu tahun pajak berada di Indonesia dan berniat bertempat tinggal di sini.',
      'Yang tidak memenuhi kriteria itu adalah subjek pajak luar negeri. Penghasilan dari Indonesia yang dibayarkan kepadanya dikenai pemotongan PPh Pasal 26, dengan tarif 20% yang bersifat final.',
    ],
    sources: [
      { label: 'UU PPh Pasal 2', loc: 'UU-1983-7#BT/2', expect: ['183'] },
      { label: 'PMK 168/2023 Pasal 14', loc: 'PMK-2023-168#BT/14', expect: ['20%', 'final'] },
    ],
    see: ['but'],
  },
  pph23: {
    id: 'pph23',
    term: 'PPh Pasal 23',
    short: 'Pajak yang dipotong pembayar atas dividen, bunga, royalti, sewa harta, dan jasa.',
    body: [
      'Pembayar (badan pemerintah, badan usaha, dan sejenisnya) memotong PPh 23 dari jumlah bruto: 15% atas dividen, bunga, dan royalti; 2% atas sewa harta selain tanah/bangunan dan atas jasa tertentu.',
      'Penerima yang tidak punya NPWP dipotong dengan tarif 100% lebih tinggi (dua kali lipat).',
      'Bunga yang diterima bank dikecualikan dari pemotongan PPh 23.',
    ],
    sources: [{ label: 'UU PPh Pasal 23', loc: 'UU-1983-7#BT/23', expect: ['15%', 'dividen'] }],
    see: ['pph_final'],
  },
  pph_final: {
    id: 'pph_final',
    term: 'PPh Final (Pasal 4 ayat (2))',
    short: 'Penghasilan tertentu yang pajaknya dihitung terpisah dengan tarif tersendiri.',
    body: [
      'Penghasilan tertentu dapat dikenai pajak yang bersifat final: tarifnya tersendiri dan dihitung terpisah dari tarif progresif Pasal 17. Contohnya bunga deposito dan tabungan, sewa tanah/bangunan, jasa konstruksi, pengalihan tanah/bangunan, dan usaha UMKM.',
      'Dalam aplikasi ini setiap jenis PPh final punya penjelasan sendiri; buka dari topik yang bersangkutan.',
    ],
    sources: [{ label: 'UU PPh Pasal 4', loc: 'UU-1983-7#BT/4', expect: ['final', 'bunga deposito'] }],
    see: ['final_sewa', 'final_deposito', 'final_konstruksi', 'pengalihan_tb', 'final_umkm'],
  },
  final_sewa: {
    id: 'final_sewa',
    term: 'PPh Final sewa tanah dan bangunan',
    short: '10% dari nilai sewa bruto.',
    body: [
      'Penghasilan dari persewaan tanah dan/atau bangunan dikenai PPh final sebesar 10% dari jumlah bruto nilai persewaan.',
      'Jasa pelayanan penginapan atau akomodasi dikecualikan dari ketentuan ini.',
    ],
    sources: [
      { label: 'PP 34/2017 Pasal 4', loc: 'PP-2017-34#BT/4', expect: ['sepuluh persen', 'jumlah bruto nilai persewaan'] },
      { label: 'PP 34/2017 Pasal 2', loc: 'PP-2017-34#BT/2', expect: ['penginapan'] },
    ],
    see: ['pph_final'],
  },
  final_deposito: {
    id: 'final_deposito',
    term: 'PPh Final bunga deposito dan tabungan',
    short: '20% dari bunga bruto, dipotong bank.',
    body: [
      'Bunga deposito, tabungan, dan diskonto Sertifikat Bank Indonesia dikenai PPh final 20% dari jumlah bruto, dipotong oleh bank. Aplikasi ini hanya menghitung deposito dan tabungan rupiah biasa; ketentuan khusus deposito devisa hasil ekspor tidak dihitung.',
      'Pemotongan tidak dilakukan bila jumlah deposito dan tabungan tidak melebihi Rp7,5 juta dan bukan hasil dipecah-pecah.',
    ],
    sources: [
      { label: 'PP 131/2000 Pasal 2', loc: 'PP-2000-131#BT/2', expect: ['jumlah bruto'] },
      { label: 'PP 131/2000 Pasal 3', loc: 'PP-2000-131#BT/3', expect: ['7.500.000', 'dipecah-pecah'] },
    ],
    see: ['pph_final'],
  },
  final_konstruksi: {
    id: 'final_konstruksi',
    term: 'PPh Final jasa konstruksi',
    short: 'Tarif 1,75% sampai 6% tergantung jenis pekerjaan dan sertifikat usaha.',
    body: [
      'Penghasilan dari jasa konstruksi dikenai PPh final. Tarifnya menurut jenis pekerjaan dan kualifikasi: pekerjaan konstruksi kecil bersertifikat 1,75%, menengah/besar bersertifikat 2,65%, tanpa sertifikat 4%; jasa konsultansi konstruksi bersertifikat 3,5% dan tanpa sertifikat 6%.',
      'Aplikasi ini saat ini menghitung dengan tarif 2,65% (pekerjaan menengah/besar bersertifikat). Jenis lain belum bisa dipilih di formulir.',
    ],
    sources: [{ label: 'PP 51/2008 Pasal 3', loc: 'PP-2008-51#BT/3', expect: ['satu koma tujuh puluh lima persen', 'dua koma enam puluh lima persen'] }],
    see: ['pph_final'],
  },
  pengalihan_tb: {
    id: 'pengalihan_tb',
    term: 'PPh Final pengalihan tanah dan bangunan',
    short: '2,5% dari nilai pengalihan; ada tarif dan pengecualian khusus.',
    body: [
      'Penghasilan dari pengalihan hak atas tanah dan/atau bangunan dikenai PPh final 2,5% dari jumlah bruto nilai pengalihan. Pengalihan rumah sederhana atau rusun sederhana oleh pengembang dikenai 1%, dan pengalihan kepada pemerintah 0%.',
      'Pajaknya harus dibayar dan bukti setornya divalidasi kantor pajak sebelum akta ditandatangani.',
      'Aplikasi ini menghitung dengan tarif 2,5% (pengalihan umum).',
    ],
    sources: [
      { label: 'PP 34/2016 Pasal 2', loc: 'PP-2016-34#BT/2', expect: ['2,5'] },
      { label: 'PP 34/2016 Pasal 3', loc: 'PP-2016-34#BT/3' },
    ],
    see: ['pph_final'],
  },
  pkp: {
    id: 'pkp',
    term: 'PKP (Pengusaha Kena Pajak)',
    short: 'Pengusaha yang wajib memungut PPN.',
    body: [
      'Pengusaha Kena Pajak adalah pengusaha yang dikenai pajak berdasarkan UU PPN. Pengusaha kecil tidak termasuk.',
      'Pengusaha wajib melaporkan usahanya untuk dikukuhkan sebagai PKP bila peredaran bruto atau penerimaan bruto dalam suatu tahun buku melewati batas pengusaha kecil (aplikasi memakai Rp4,8 miliar setahun).',
    ],
    sources: [
      { label: 'UU PPN Pasal 1', loc: 'UU-1983-8#BT/1', expect: ['Pengusaha Kena Pajak adalah'] },
      { label: 'PMK 164/2023 Pasal 17', loc: 'PMK-2023-164#BT/17', expect: ['dikukuhkan sebagai Pengusaha Kena Pajak'] },
    ],
    see: ['ppn', 'dpp'],
  },
  dpp: {
    id: 'dpp',
    term: 'DPP (Dasar Pengenaan Pajak)',
    short: 'Nilai yang dikalikan tarif untuk menghitung PPN.',
    body: [
      'Dasar Pengenaan Pajak adalah jumlah harga jual, penggantian, nilai impor, nilai ekspor, atau nilai lain yang dipakai sebagai dasar menghitung pajak yang terutang.',
    ],
    sources: [{ label: 'UU PPN Pasal 1', loc: 'UU-1983-8#BT/1', expect: ['Dasar Pengenaan Pajak adalah'] }],
    see: ['ppn'],
  },
  ppn: {
    id: 'ppn',
    term: 'PPN 12% dan DPP nilai lain 11/12',
    short: 'Tarif 12%; untuk barang/jasa non-mewah beban efektifnya 11%.',
    body: [
      'Tarif PPN 12%. Untuk penyerahan barang/jasa kena pajak selain yang tergolong mewah, DPP berupa nilai lain sebesar 11/12 dari harga jual atau penggantian. Hasilnya beban efektif 11% (12% x 11/12).',
      'Barang Kena Pajak yang tergolong mewah tidak memakai nilai lain: DPP-nya harga jual penuh, sehingga PPN-nya 12%.',
      'Contoh: DPP Rp2 miliar menghasilkan PPN Rp220 juta (non-mewah) atau Rp240 juta (mewah).',
    ],
    sources: [
      { label: 'PMK 131/2024 Pasal 2', loc: 'PMK-2024-131#BT/2', expect: ['mewah'] },
      { label: 'PMK 131/2024 Pasal 3', loc: 'PMK-2024-131#BT/3', expect: ['11/12', '12%'] },
    ],
    see: ['dpp', 'bkp_mewah', 'bkp_strategis', 'pkp'],
  },
  bkp_mewah: {
    id: 'bkp_mewah',
    term: 'BKP tergolong mewah',
    short: 'Barang Kena Pajak yang juga dikenai Pajak Penjualan atas Barang Mewah.',
    body: [
      'BKP yang tergolong mewah adalah barang kena pajak, berupa kendaraan bermotor maupun selain kendaraan bermotor, yang dikenai pajak penjualan atas barang mewah sesuai peraturan perpajakan.',
      'Atas penyerahannya PPN 12% dikenakan pada harga jual penuh (tanpa DPP nilai lain 11/12).',
    ],
    sources: [{ label: 'PMK 131/2024 Pasal 2', loc: 'PMK-2024-131#BT/2', expect: ['mewah'] }],
    see: ['ppn'],
  },
  bkp_strategis: {
    id: 'bkp_strategis',
    term: 'BKP/JKP strategis (dibebaskan PPN)',
    short: 'Barang dan jasa tertentu yang oleh peraturan dibebaskan dari PPN.',
    body: [
      'Barang Kena Pajak dan Jasa Kena Pajak tertentu yang bersifat strategis dibebaskan dari pengenaan PPN. Daftar barang dan jasanya ditetapkan dalam PP 49/2022.',
      'Jika penyerahan Anda termasuk dalam daftar itu, PPN terutangnya Rp0.',
    ],
    sources: [
      { label: 'PP 49/2022 Pasal 2', loc: 'PP-2022-49#BT/2', expect: ['strategis'] },
      { label: 'PP 49/2022 Pasal 6', loc: 'PP-2022-49#BT/6', expect: ['strategis'] },
    ],
    see: ['ppn'],
  },
  pbb_p2: {
    id: 'pbb_p2',
    term: 'PBB-P2 (PBB Perdesaan dan Perkotaan)',
    short: 'Pajak daerah atas tanah dan bangunan.',
    body: [
      'PBB-P2 adalah pajak atas bumi dan/atau bangunan yang dimiliki, dikuasai, dan/atau dimanfaatkan oleh orang pribadi atau badan. Pajak ini dipungut pemerintah kabupaten/kota (dan DKI Jakarta).',
      'Perhitungannya: (NJOP dikurangi NJOPTKP) dikali tarif Perda daerah lokasi properti. Tarif dan NJOPTKP berbeda tiap daerah; nilai daerah Anda ada di kotak wilayah di Langkah 1.',
    ],
    sources: [
      { label: 'UU HKPD Pasal 1 (pengertian)', loc: 'UU-2022-1#BT/1', expect: ['PBB-P2'] },
      { label: 'Perda DKI 1/2024 Pasal 32 (subjek pajak)', loc: 'PERDA-PROV-DKI-JAKARTA-2024-1#BT/32', expect: ['Subjek PBB-P2'] },
    ],
    see: ['njop', 'njoptkp'],
  },
  njop: {
    id: 'njop',
    term: 'NJOP (Nilai Jual Objek Pajak)',
    short: 'Harga rata-rata tanah dan bangunan menurut transaksi wajar.',
    body: [
      'NJOP adalah harga rata-rata yang diperoleh dari transaksi jual beli yang terjadi secara wajar. Bila tidak ada transaksi, NJOP ditentukan melalui perbandingan harga dengan objek lain yang sejenis.',
      'Nilai NJOP properti Anda tercantum pada SPPT PBB-P2 dari pemerintah daerah.',
    ],
    sources: [{ label: 'UU HKPD Pasal 1', loc: 'UU-2022-1#BT/1', expect: ['Nilai Jual Objek Pajak'] }],
    see: ['njoptkp', 'pbb_p2'],
  },
  njoptkp: {
    id: 'njoptkp',
    term: 'NJOPTKP',
    short: 'Batas NJOP yang tidak dikenai pajak, ditetapkan Perda tiap daerah.',
    body: [
      'NJOPTKP (NJOP Tidak Kena Pajak) adalah batas NJOP yang tidak kena pajak. Hanya NJOP di atas batas ini yang dikalikan tarif.',
      'Besarnya ditetapkan Perda masing-masing daerah. Contoh: DKI Jakarta Rp60 juta untuk setiap Wajib Pajak.',
    ],
    sources: [
      { label: 'Perda DKI 1/2024 Pasal 1 (pengertian)', loc: 'PERDA-PROV-DKI-JAKARTA-2024-1#BT/1', expect: ['NJOPTKP adalah'] },
      { label: 'Perda DKI 1/2024 Pasal 33', loc: 'PERDA-PROV-DKI-JAKARTA-2024-1#BT/33', expect: ['60.000.000'] },
    ],
    see: ['njop', 'pbb_p2'],
  },
  pkb: {
    id: 'pkb',
    term: 'PKB (Pajak Kendaraan Bermotor)',
    short: 'Pajak provinsi atas kepemilikan dan/atau penguasaan kendaraan bermotor.',
    body: [
      'PKB dibayar ke pemerintah provinsi, bukan ke kota atau kabupaten. Kota/kabupaten hanya memungut opsen, yaitu tambahan persentase dari pokok PKB.',
      'UU HKPD menetapkan batas atas tarif: kendaraan pertama paling tinggi 1,2% (untuk daerah setingkat provinsi yang tidak terbagi dalam kabupaten/kota, seperti DKI Jakarta, 2%). Kendaraan kedua dan seterusnya dapat dikenai tarif progresif paling tinggi 6%.',
      'Tarif sebenarnya ditetapkan Perda tiap provinsi, dan berbeda menurut urutan kendaraan.',
    ],
    sources: [
      { label: 'UU HKPD Pasal 10', loc: 'UU-2022-1#BT/10', expect: ['kedua dan seterusnya', 'progresif'], note: OCR_PKB },
    ],
    see: ['urutan_kendaraan', 'opsen_pkb', 'pkb_badan'],
  },
  urutan_kendaraan: {
    id: 'urutan_kendaraan',
    term: 'Kendaraan ke-1, ke-2, dan seterusnya',
    short: 'Urutan kepemilikan atau penguasaan kendaraan bermotor yang menentukan tarif PKB.',
    body: [
      'Perda memakai istilah kepemilikan dan/atau penguasaan kendaraan bermotor pertama, kedua, ketiga, dan seterusnya. Kendaraan pertama dikenai tarif dasar; kendaraan kedua dan seterusnya dapat dikenai tarif progresif yang lebih tinggi.',
      'Contoh tarif per urutan: DKI Jakarta 2%, 3%, 4%, 5%, dan 6% untuk kendaraan kelima dan seterusnya. Jawa Barat 1,12%, 1,62%, 2,12%, 2,62%, dan 3,12%.',
      'Kriteria rinci untuk menentukan urutan (misalnya berdasarkan nama atau alamat pemilik) tidak tersedia di basis pengetahuan aplikasi ini. Tanyakan ke Bapenda atau Samsat provinsi Anda.',
    ],
    sources: [
      { label: 'Perda DKI 1/2024 Pasal 7', loc: 'PERDA-PROV-DKI-JAKARTA-2024-1#BT/7', expect: ['kedua', 'ketiga', 'keempat'] },
      { label: 'Perda Jawa Barat 9/2023 Pasal 7', loc: 'PERDA-PROV-JAWA-BARAT-2023-9#BT/7', expect: ['1,62%', 'kedua'] },
      { label: 'UU HKPD Pasal 10', loc: 'UU-2022-1#BT/10', expect: ['kedua dan seterusnya'], note: OCR_PKB },
    ],
    see: ['pkb', 'pkb_badan'],
  },
  pkb_badan: {
    id: 'pkb_badan',
    term: 'PKB kendaraan atas nama badan',
    short: 'Tarif tetap, tidak progresif.',
    body: [
      'Untuk kendaraan yang dimiliki badan, tarif PKB tidak progresif. Contoh: DKI Jakarta menetapkan 2% dan tidak dikenakan pajak progresif; Jawa Barat menyatakan tarif progresif tidak berlaku bagi kendaraan bukan umum yang dimiliki badan.',
      'Karena itu formulir tidak menanyakan urutan kendaraan untuk badan.',
    ],
    sources: [
      { label: 'Perda DKI 1/2024 Pasal 7', loc: 'PERDA-PROV-DKI-JAKARTA-2024-1#BT/7', expect: ['Badan', 'progresif'] },
      { label: 'Perda Jawa Barat 9/2023 Pasal 7', loc: 'PERDA-PROV-JAWA-BARAT-2023-9#BT/7', expect: ['Badan'] },
    ],
    see: ['pkb', 'urutan_kendaraan'],
  },
  opsen_pkb: {
    id: 'opsen_pkb',
    term: 'Opsen PKB',
    short: 'Pungutan tambahan kabupaten/kota sebesar 66% dari pokok PKB.',
    body: [
      'Opsen adalah pungutan tambahan pajak menurut persentase tertentu. Opsen PKB dikenakan oleh kabupaten/kota atas pokok PKB.',
      'Tarifnya 66% dari besarnya PKB terutang.',
    ],
    sources: [
      { label: 'UU HKPD Pasal 1 (pengertian)', loc: 'UU-2022-1#BT/1', expect: ['Opsen adalah', 'Opsen PKB'] },
      { label: 'UU HKPD Pasal 83', loc: 'UU-2022-1#BT/83', expect: ['Opsen PKB'], note: 'Angka di teks sumber tertulis "66Vo" karena salah baca dokumen; huruf menyebut enam puluh enam persen.' },
      { label: 'Perda Surabaya 7/2023 Pasal 44', loc: 'PERDA-KOTA-SURABAYA-2023-7#BT/44', expect: ['Opsen PKB'] },
    ],
    see: ['pkb'],
  },
  pbjt: {
    id: 'pbjt',
    term: 'PBJT (Pajak Barang dan Jasa Tertentu)',
    short: 'Pajak daerah atas konsumsi barang atau jasa tertentu.',
    body: [
      'PBJT adalah pajak yang dibayarkan konsumen akhir atas konsumsi barang dan/atau jasa tertentu. Wajib Pajaknya adalah orang pribadi atau badan yang menjual atau menyerahkannya.',
      'Salah satu objeknya adalah jasa kesenian dan hiburan, yaitu penyediaan atau penyelenggaraan tontonan, pertunjukan, permainan, ketangkasan, rekreasi, dan/atau keramaian untuk dinikmati.',
    ],
    sources: [
      { label: 'UU HKPD Pasal 1 (pengertian)', loc: 'UU-2022-1#BT/1', expect: ['PBJT adalah', 'Jasa Kesenian dan Hiburan adalah'] },
      { label: 'UU HKPD Pasal 50', loc: 'UU-2022-1#BT/50', expect: ['Jasa Kesenian dan Hiburan'] },
    ],
    see: ['spa_hiburan', 'spa_kesehatan'],
  },
  spa_hiburan: {
    id: 'spa_hiburan',
    term: 'Spa hiburan (PBJT hiburan khusus)',
    short: 'Mandi uap/spa sebagai hiburan dikenai PBJT dengan tarif khusus.',
    body: [
      'Perda daerah memasukkan diskotek, karaoke, kelab malam, bar, dan mandi uap/spa dalam jasa kesenian dan hiburan. Tarif PBJT-nya ditetapkan tiap daerah, misalnya DKI Jakarta 40% dan Surabaya 50%.',
      'Spa yang merupakan bagian dari jasa pelayanan kesehatan tradisional dikecualikan; lihat penjelasan spa kesehatan tradisional.',
    ],
    sources: [
      { label: 'Perda DKI 1/2024 Pasal 49', loc: 'PERDA-PROV-DKI-JAKARTA-2024-1#BT/49', expect: ['mandi uap/spa'] },
      { label: 'Perda DKI 1/2024 Pasal 53', loc: 'PERDA-PROV-DKI-JAKARTA-2024-1#BT/53', expect: ['40%'] },
      { label: 'Perda Surabaya 7/2023 Pasal 27', loc: 'PERDA-KOTA-SURABAYA-2023-7#BT/27', expect: ['50%'] },
    ],
    see: ['spa_kesehatan', 'pbjt'],
  },
  spa_kesehatan: {
    id: 'spa_kesehatan',
    term: 'Spa pelayanan kesehatan tradisional',
    short: 'Dikecualikan dari tarif PBJT hiburan khusus berdasarkan Putusan MK.',
    body: [
      'Putusan Mahkamah Konstitusi Nomor 19/PUU-XXII/2024 (3 Januari 2025) menyatakan frasa "dan mandi uap/spa" dalam Pasal 55 ayat (1) huruf l UU HKPD bertentangan dengan UUD 1945 dan tidak mengikat secara bersyarat, sepanjang tidak dimaknai sebagai "bagian dari jasa pelayanan kesehatan tradisional".',
      'Aplikasi ini membacanya sebagai pengecualian: spa yang merupakan jasa pelayanan kesehatan tradisional tidak dikenai tarif PBJT hiburan khusus. Spa hiburan umum tetap dikenai.',
    ],
    sources: [
      { label: 'Putusan MK 19/PUU-XXII/2024', loc: 'MK-2024-19-PUU-XXII', expect: ['pelayanan kesehatan tradisional'] },
      { label: 'UU HKPD Pasal 55', loc: 'UU-2022-1#BT/55', expect: ['mandi uap'] },
    ],
    see: ['spa_hiburan', 'pbjt'],
  },
  tax_holiday: {
    id: 'tax_holiday',
    term: 'Tax Holiday',
    short: 'Pengurangan PPh badan untuk penanaman modal baru di industri pionir.',
    body: [
      'Wajib Pajak badan yang melakukan penanaman modal baru pada industri pionir dapat memperoleh pengurangan PPh badan atas penghasilan dari kegiatan usaha utama. Nilai penanaman modal paling sedikit Rp100 miliar.',
      'Besar dan lama pengurangan naik menurut nilai investasi: Rp100 miliar sampai di bawah Rp500 miliar mendapat 50% selama 5 tahun; Rp500 miliar sampai di bawah Rp1 triliun 100% selama 5 tahun; Rp1 sampai di bawah Rp5 triliun 100% selama 7 tahun; Rp5 sampai di bawah Rp15 triliun 10 tahun; Rp15 sampai di bawah Rp30 triliun 15 tahun; mulai Rp30 triliun 20 tahun. Sesudahnya ada masa transisi pengurangan 50% atau 25% selama 2 tahun.',
      'Syarat lain antara lain badan hukum Indonesia, penanaman modal baru yang belum pernah mendapat keputusan fasilitas serupa, dan memiliki surat keterangan fiskal.',
      'CV tidak memenuhi syarat karena bukan badan hukum.',
    ],
    sources: [
      { label: 'PMK 130/2020 Pasal 2', loc: 'PMK-2020-130#BT/2', expect: ['Industri Pionir', 'penanaman modal baru'] },
      { label: 'PMK 130/2020 Pasal 3', loc: 'PMK-2020-130#BT/3', expect: ['badan hukum Indonesia', 'surat keterangan fiskal'] },
    ],
    see: ['industri_pionir', 'skf', 'tax_allowance'],
  },
  industri_pionir: {
    id: 'industri_pionir',
    term: 'Industri Pionir',
    short: 'Industri yang bernilai strategis dan menjadi syarat Tax Holiday.',
    body: [
      'Industri pionir adalah industri yang memiliki keterkaitan luas, memberi nilai tambah dan eksternalitas tinggi, memperkenalkan teknologi baru, serta memiliki nilai strategis bagi perekonomian nasional.',
      'Bidang usaha yang termasuk ditetapkan dalam peraturan; aplikasi menilainya dari kode KBLI yang Anda pilih.',
    ],
    sources: [{ label: 'PMK 130/2020 Pasal 1', loc: 'PMK-2020-130#BT/1', expect: ['Industri Pionir adalah'] }],
    see: ['tax_holiday', 'kbli'],
  },
  skf: {
    id: 'skf',
    term: 'SKF (Surat Keterangan Fiskal)',
    short: 'Surat yang harus dimiliki Wajib Pajak penerima Tax Holiday.',
    body: [
      'Untuk memperoleh pengurangan PPh badan (Tax Holiday), Wajib Pajak harus memiliki surat keterangan fiskal. Tata cara memperolehnya diatur dalam ketentuan tersendiri.',
    ],
    sources: [{ label: 'PMK 130/2020 Pasal 3', loc: 'PMK-2020-130#BT/3', expect: ['surat keterangan fiskal'] }],
    see: ['tax_holiday'],
  },
  tax_allowance: {
    id: 'tax_allowance',
    term: 'Tax Allowance',
    short: 'Pengurangan penghasilan neto 30% dari nilai investasi di bidang dan daerah tertentu.',
    body: [
      'Penanaman modal di bidang usaha dan/atau daerah tertentu mendapat pengurangan penghasilan neto sebesar 30% dari nilai penanaman modal berupa aktiva tetap berwujud (termasuk tanah) yang dipakai untuk kegiatan usaha utama, dibebankan selama 6 tahun, 5% per tahun.',
      'Kelayakannya dinilai dari bidang usaha (KBLI), provinsi lokasi, dan penanaman modal baru. Untuk sebagian bidang usaha, DKI Jakarta dikecualikan.',
    ],
    sources: [{ label: 'PP 78/2019 Pasal 3', loc: 'PP-2019-78#BT/3', expect: ['pengurangan penghasilan neto', 'aktiva tetap berwujud'] }],
    see: ['tax_holiday', 'padat_karya', 'kbli'],
  },
  padat_karya: {
    id: 'padat_karya',
    term: 'Industri Padat Karya',
    short: 'Pengurangan penghasilan neto atas penanaman modal di industri padat karya.',
    body: [
      'Wajib Pajak yang melakukan penanaman modal pada industri padat karya dapat diberi fasilitas PPh berupa pengurangan penghasilan neto sampai tingkat tertentu terhadap jumlah penanaman modal. Aplikasi memakai pengurangan 60% atas aktiva tetap berwujud baru.',
      'Kelayakannya dinilai dari bidang usaha (KBLI) dan provinsi lokasi. Untuk sebagian bidang usaha, DKI Jakarta dikecualikan.',
    ],
    sources: [{ label: 'PMK 81/2024 Pasal 423', loc: 'PMK-2024-81#BT/423', expect: ['industri padat karya'] }],
    see: ['tax_allowance', 'tax_holiday'],
  },
  spt: {
    id: 'spt',
    term: 'SPT (Surat Pemberitahuan)',
    short: 'Laporan pajak yang wajib diisi benar, lengkap, dan jelas.',
    body: [
      'Setiap Wajib Pajak wajib mengisi SPT dengan benar, lengkap, dan jelas, lalu menyampaikannya ke kantor pajak. SPT Tahunan PPh orang pribadi disampaikan paling lama 3 bulan, dan badan paling lama 4 bulan, setelah akhir tahun pajak.',
      'Keterlambatan dikenai denda administrasi.',
    ],
    sources: [{ label: 'UU KUP Pasal 3', loc: 'UU-1983-6#BT/3', expect: ['benar, lengkap, dan jelas'] }],
    see: ['denda_spt'],
  },
  denda_spt: {
    id: 'denda_spt',
    term: 'Denda keterlambatan SPT',
    short: 'Rp100 ribu (OP), Rp1 juta (badan), Rp500 ribu (SPT Masa PPN).',
    body: [
      'Keterlambatan menyampaikan SPT dikenai sanksi administrasi berupa denda: Rp500.000 untuk SPT Masa PPN, Rp100.000 untuk SPT Masa lainnya, Rp1.000.000 untuk SPT Tahunan PPh badan, dan Rp100.000 untuk SPT Tahunan PPh orang pribadi.',
    ],
    sources: [{ label: 'UU KUP Pasal 7', loc: 'UU-1983-6#BT/7', expect: ['500.000', '100.000', '1.000.000'] }],
    see: ['spt'],
  },
  skpkb: {
    id: 'skpkb',
    term: 'SKPKB (Surat Ketetapan Pajak Kurang Bayar)',
    short: 'Surat ketetapan yang menentukan pokok pajak yang masih harus dibayar.',
    body: [
      'SKPKB adalah surat ketetapan pajak yang menentukan jumlah pokok pajak, sanksi administrasi, dan jumlah pajak yang masih harus dibayar. Atas kekurangan bayar ini dikenai bunga per bulan.',
    ],
    sources: [
      { label: 'UU KUP Pasal 1 (pengertian)', loc: 'UU-1983-6#BT/1', expect: ['Surat Ketetapan Pajak Kurang Bayar adalah'] },
      { label: 'UU KUP Pasal 13', loc: 'UU-1983-6#BT/13', expect: ['bunga'] },
    ],
    see: ['sanksi_75', 'keberatan'],
  },
  sanksi_75: {
    id: 'sanksi_75',
    term: 'Pajak dipotong/dipungut tetapi tidak disetor',
    short: 'Kenaikan sanksi 75% atas pajak yang tidak atau kurang disetor.',
    body: [
      'Pajak yang sudah dipotong atau dipungut (PPh 21, PPh 23, PPN) tetapi tidak atau kurang disetor ke kas negara dikenai sanksi kenaikan sebesar 75% dari pajak yang tidak atau kurang dibayar.',
    ],
    sources: [{ label: 'UU KUP Pasal 13', loc: 'UU-1983-6#BT/13', expect: ['75%'] }],
    see: ['skpkb'],
  },
  keberatan: {
    id: 'keberatan',
    term: 'Keberatan',
    short: 'Upaya hukum atas surat ketetapan pajak; bila ditolak dikenai denda 30%.',
    body: [
      'Keberatan adalah upaya Wajib Pajak atas surat ketetapan pajak. Bila keberatan ditolak atau dikabulkan sebagian, Wajib Pajak dikenai sanksi denda 30% dari jumlah pajak berdasarkan keputusan keberatan dikurangi pajak yang telah dibayar sebelum keberatan diajukan.',
    ],
    sources: [{ label: 'UU KUP Pasal 25', loc: 'UU-1983-6#BT/25', expect: ['30%'] }],
    see: ['banding'],
  },
  banding: {
    id: 'banding',
    term: 'Banding',
    short: 'Upaya hukum ke Pengadilan Pajak; bila ditolak dikenai denda 60%.',
    body: [
      'Banding diajukan ke Pengadilan Pajak atas keputusan keberatan. Bila banding ditolak atau dikabulkan sebagian, dikenai sanksi denda sebesar 60% dari jumlah pajak berdasarkan putusan banding dikurangi pajak yang telah dibayar sebelum keberatan.',
    ],
    sources: [{ label: 'UU KUP Pasal 27', loc: 'UU-1983-6#BT/27', expect: ['60%'] }],
    see: ['keberatan'],
  },
  npwp_nik: {
    id: 'npwp_nik',
    term: 'NIK sebagai NPWP',
    short: 'Orang pribadi penduduk memakai NIK sebagai NPWP.',
    body: [
      'Bagi Wajib Pajak orang pribadi yang merupakan penduduk, Nomor Induk Kependudukan (NIK) digunakan sebagai Nomor Pokok Wajib Pajak. Data identitasnya dipadankan dengan data kependudukan.',
    ],
    sources: [{ label: 'PMK 112/2022 Pasal 2 dan 3', loc: 'PMK-2022-112#BT/3', expect: ['Nomor Induk Kependudukan'] }],
  },
  bukti_potong: {
    id: 'bukti_potong',
    term: 'Bukti potong dan kredit pajak PPh 21',
    short: 'PPh 21 yang sudah dipotong menjadi pengurang pajak di SPT Tahunan.',
    body: [
      'Penerima penghasilan berhak menerima bukti pemotongan dari pemotong pajak. Jumlah PPh 21 yang dipotong (selain yang final) menjadi kredit pajak bagi penerima penghasilan.',
      'Di SPT Tahunan, seluruh penghasilan dilaporkan dan kredit pajak dari bukti potong dikurangkan dari pajak terutang. Selisihnya adalah kurang bayar (PPh Pasal 29) atau lebih bayar.',
    ],
    sources: [{ label: 'PMK 168/2023 Pasal 22', loc: 'PMK-2023-168#BT/22', expect: ['kredit pajak', 'bukti pemotongan'] }],
    see: ['rekonsiliasi', 'ter'],
  },
  rekonsiliasi: {
    id: 'rekonsiliasi',
    term: 'Rekonsiliasi pemberi kerja ganda',
    short: 'Hitung ulang SPT Tahunan bagi pegawai yang punya lebih dari satu pemberi kerja.',
    body: [
      'Pegawai yang menerima penghasilan dari lebih dari satu pemberi kerja dipotong terpisah oleh tiap pemberi kerja. Di SPT Tahunan seluruh penghasilan itu digabung dan pajaknya dihitung ulang, dengan memperhitungkan semua bukti potong sebagai kredit.',
    ],
    sources: [{ label: 'PMK 168/2023 Pasal 22', loc: 'PMK-2023-168#BT/22', expect: ['seluruh penghasilan'] }],
    see: ['bukti_potong', 'ter'],
  },
}

export const TERM_IDS = Object.keys(GLOSSARY)

/**
 * Memetakan item hasil mesin aturan (id ontologi) ke istilah glosarium, agar tiap tarif/fasilitas/kewajiban
 * di hasil bisa dibuka penjelasannya. Urutan penting: aturan lebih spesifik di atas.
 */
const RESULT_RULES: [RegExp, string][] = [
  [/Rekonsiliasi_MultiPemberiKerja/i, 'rekonsiliasi'],
  [/BukanPegawai/i, 'pph21_bukan_pegawai'],
  [/TER_Bulanan/i, 'ter'],
  [/PTKP/i, 'ptkp'],
  [/PPhOP_Layer/i, 'pasal17'],
  [/LaporSPT_OP_LaporSeluruhPenghasilan/i, 'bukti_potong'],
  [/PPh26_4_BUT|BranchProfit/i, 'but'],
  [/PPh26_OP_LuarNegeri/i, 'spln'],
  [/Sanksi_PPh23|PPh23/i, 'pph23'],
  [/Pasal31E/i, 'pasal31e'],
  [/PPhBadan_Tbk/i, 'pt_tbk'],
  [/PPhBadan_22/i, 'tarif_badan'],
  [/PP55|OP_UMKM|Peralihan_UMKM/i, 'final_umkm'],
  [/NPPN|Norma_Pemeriksaan/i, 'nppn'],
  [/Pembukuan/i, 'pembukuan'],
  [/PekerjaBebas_TarifUmum/i, 'final_umkm'],
  [/SewaTanahBangunan|SewaPenginapan/i, 'final_sewa'],
  [/Deposito/i, 'final_deposito'],
  [/Konstruksi/i, 'final_konstruksi'],
  [/Pengalihan|SetorSSP/i, 'pengalihan_tb'],
  [/DaftarPKP/i, 'pkp'],
  [/PPN_Dibebaskan_Strategis/i, 'bkp_strategis'],
  [/PPN_12|PPN_Efektif/i, 'ppn'],
  [/PKB_.*Badan/i, 'pkb_badan'],
  [/PKB_(DKI|Jabar|Bali)_Ke|PKB_.*Ke\d/i, 'urutan_kendaraan'],
  [/Bali_.*cc/i, 'pkb'],
  [/Opsen/i, 'opsen_pkb'],
  [/PBB|LaporPBB/i, 'pbb_p2'],
  [/SpaKesehatan/i, 'spa_kesehatan'],
  [/PBJT/i, 'spa_hiburan'],
  [/TaxHoliday/i, 'tax_holiday'],
  [/TaxAllowance/i, 'tax_allowance'],
  [/PadatKarya/i, 'padat_karya'],
  [/Denda_KUP|Pengecualian_DendaSPT/i, 'denda_spt'],
  [/Kenaikan_75/i, 'sanksi_75'],
  [/Bunga_SKPKB/i, 'skpkb'],
  [/Keberatan/i, 'keberatan'],
  [/Banding/i, 'banding'],
  [/NPWP_NIK/i, 'npwp_nik'],
  [/LaporSPT|Tenggat_SPT/i, 'spt'],
]

export function termForItem(id: string): string | undefined {
  for (const [re, term] of RESULT_RULES) if (re.test(id)) return term
  return undefined
}

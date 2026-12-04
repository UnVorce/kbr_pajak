// Data domain pajak, 30 individu JenisPekerjaan dari kbr_pajak/src/ontology.py,
// katalog 10 pola risiko (RP-01..RP-10), 6 kasus CBR, dan 8 dokumen provenance.

export type Tipe = 'OP' | 'BADAN'

export type JobCategory =
  | 'PekerjaanPegawaiTetap'
  | 'PekerjaanPegawaiTidakTetap'
  | 'PekerjaanPesertaKegiatan'
  | 'PekerjaanBebas'
  | 'UsahaDagangJasa'

export interface OntologyJob {
  /** ID individu persis di kbr_pajak_reasoning.owl */
  id: string
  /** Label resmi di ontologi */
  label: string
  /** Kelas induk langsung di ontologi */
  kategori: JobCategory
  /** Grup tampilan di dropdown */
  groupLabel: string
  /** Default kode KBLI 5 digit yang relevan di kbr_kbli.ttl */
  defaultKbli: string
}

export const JOB_CATEGORY_LABEL: Record<JobCategory, string> = {
  PekerjaanPegawaiTetap: 'Pegawai Tetap & Pensiunan (PPh 21 TER Bulanan)',
  PekerjaanPegawaiTidakTetap: 'Pegawai Tidak Tetap / Tenaga Kerja Lepas',
  PekerjaanPesertaKegiatan: 'Peserta Kegiatan (Lomba / Seminar / Kepanitiaan)',
  PekerjaanBebas: 'Pekerjaan Bebas & Tenaga Ahli (Norma NPPN / Pembukuan)',
  UsahaDagangJasa: 'Usaha Dagang, Industri & Jasa Umum (UMKM PP 55 / NPPN)',
}

/** 30 individu JenisPekerjaan persis sesuai kbr_pajak/src/ontology.py (baris 917-948). */
export const ONTOLOGY_JOBS: OntologyJob[] = [
  // 1. PekerjaanPegawaiTetap (5)
  { id: 'PegawaiTetap_Swasta', label: 'Pegawai Tetap Swasta / BUMN', kategori: 'PekerjaanPegawaiTetap', groupLabel: JOB_CATEGORY_LABEL.PekerjaanPegawaiTetap, defaultKbli: '' },
  { id: 'PNS_TNI_Polri_Pejabat', label: 'PNS / TNI / Polri / Pejabat Negara', kategori: 'PekerjaanPegawaiTetap', groupLabel: JOB_CATEGORY_LABEL.PekerjaanPegawaiTetap, defaultKbli: '' },
  { id: 'Pensiunan', label: 'Pensiunan Penerima Uang Pensiun Berkala', kategori: 'PekerjaanPegawaiTetap', groupLabel: JOB_CATEGORY_LABEL.PekerjaanPegawaiTetap, defaultKbli: '' },
  { id: 'Dewan_Komisaris_Pengawas', label: 'Anggota Dewan Komisaris / Dewan Pengawas', kategori: 'PekerjaanPegawaiTetap', groupLabel: JOB_CATEGORY_LABEL.PekerjaanPegawaiTetap, defaultKbli: '' },
  { id: 'Mantan_Pegawai', label: 'Mantan Pegawai (Jasa Produksi / Tantiem / Bonus)', kategori: 'PekerjaanPegawaiTetap', groupLabel: JOB_CATEGORY_LABEL.PekerjaanPegawaiTetap, defaultKbli: '' },

  // 2. PekerjaanPegawaiTidakTetap (1)
  { id: 'Pegawai_Tidak_Tetap_Harian', label: 'Pegawai Tidak Tetap / Tenaga Kerja Lepas Harian', kategori: 'PekerjaanPegawaiTidakTetap', groupLabel: JOB_CATEGORY_LABEL.PekerjaanPegawaiTidakTetap, defaultKbli: '' },

  // 3. PekerjaanPesertaKegiatan (1)
  { id: 'Peserta_Kegiatan_Lomba_Seminar_Magang', label: 'Peserta Kegiatan (Lomba / Seminar / Kepanitiaan / Magang)', kategori: 'PekerjaanPesertaKegiatan', groupLabel: JOB_CATEGORY_LABEL.PekerjaanPesertaKegiatan, defaultKbli: '' },

  // 4. PekerjaanBebas (18)
  { id: 'Dokter', label: 'Tenaga Ahli - Dokter', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '86201' },
  { id: 'Pengacara', label: 'Tenaga Ahli - Pengacara / Advokat', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '69100' },
  { id: 'Akuntan', label: 'Tenaga Ahli - Akuntan', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '69200' },
  { id: 'Arsitek', label: 'Tenaga Ahli - Arsitek', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '71101' },
  { id: 'Konsultan', label: 'Tenaga Ahli - Konsultan', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '70209' },
  { id: 'Notaris_PPAT', label: 'Tenaga Ahli - Notaris / PPAT', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '69100' },
  { id: 'Penilai_Aktuaris', label: 'Tenaga Ahli - Penilai / Aktuaris', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '66290' },
  { id: 'Influencer_KontenKreator', label: 'Pembuat Konten Daring (Influencer / Selebgram / Blogger / Vlogger)', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '73100' },
  { id: 'Seniman_Musisi_Aktor', label: 'Pekerja Seni (Pemusik / Penyanyi / MC / Aktor / Pelukis / Sutradara)', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '90002' },
  { id: 'Olahragawan', label: 'Olahragawan', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '93192' },
  { id: 'Pengajar_Pelatih_Pembicara', label: 'Penasihat / Pengajar / Pelatih / Penceramah / Moderator', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '85499' },
  { id: 'Penulis_Peneliti_Penerjemah', label: 'Pengarang / Peneliti / Penerjemah', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '74901' },
  { id: 'Agen_Iklan', label: 'Agen Iklan', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '73100' },
  { id: 'Pengelola_Proyek', label: 'Pengawas atau Pengelola Proyek', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '71102' },
  { id: 'Perantara_Broker', label: 'Perantara / Pembawa Pesanan / Broker', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '68200' },
  { id: 'Sales_Penjaja_Barang', label: 'Petugas Penjaja Barang Dagangan', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '47999' },
  { id: 'Agen_Asuransi', label: 'Agen Asuransi', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '66221' },
  { id: 'Distributor_MLM', label: 'Distributor Pemasaran Berjenjang (MLM / Penjualan Langsung)', kategori: 'PekerjaanBebas', groupLabel: JOB_CATEGORY_LABEL.PekerjaanBebas, defaultKbli: '47999' },

  // 5. UsahaDagangJasa (5)
  { id: 'Pedagang_ECommerce', label: 'Pedagang Niaga Elektronik (E-Commerce / Marketplace)', kategori: 'UsahaDagangJasa', groupLabel: JOB_CATEGORY_LABEL.UsahaDagangJasa, defaultKbli: '47919' },
  { id: 'Pedagang_Ritel_Grosir', label: 'Pedagang Eceran / Grosir / Toko', kategori: 'UsahaDagangJasa', groupLabel: JOB_CATEGORY_LABEL.UsahaDagangJasa, defaultKbli: '47112' },
  { id: 'Usaha_Kuliner_Warung', label: 'Usaha Kuliner / Warung / Kafe', kategori: 'UsahaDagangJasa', groupLabel: JOB_CATEGORY_LABEL.UsahaDagangJasa, defaultKbli: '56102' },
  { id: 'Bengkel_Konveksi_Kerajinan', label: 'Usaha Bengkel / Konveksi / Pengrajin', kategori: 'UsahaDagangJasa', groupLabel: JOB_CATEGORY_LABEL.UsahaDagangJasa, defaultKbli: '45201' },
  { id: 'Penyedia_Jasa_Umum', label: 'Penyedia Jasa Umum Non-Pekerjaan Bebas', kategori: 'UsahaDagangJasa', groupLabel: JOB_CATEGORY_LABEL.UsahaDagangJasa, defaultKbli: '96990' },
]

export const JOB_BY_ID: Record<string, OntologyJob> = Object.fromEntries(ONTOLOGY_JOBS.map((j) => [j.id, j]))

export type RiskSeverity = 'Tinggi' | 'Sedang' | 'Rendah'

export type RiskApplicabilityScope = 'all' | 'business_freelance_badan' | 'op_business_freelance'

export interface RiskPattern {
  id: string
  code: string
  for: '*' | Tipe
  severity: RiskSeverity
  sanksiRingkas: string
  targetScope: RiskApplicabilityScope
  targetLabel: string
  t: string
  fix: string
  aud: string
  ref: string
  loc: string
}

export const RISKS: RiskPattern[] = [
  {
    id: 'isTerlambatLaporSPT',
    code: 'KUP-07-SPT',
    for: '*',
    severity: 'Rendah',
    sanksiRingkas: 'Denda Rp100.000 (OP) / Rp1.000.000 (Badan)',
    targetScope: 'all',
    targetLabel: 'Berlaku Umum (OP & Badan)',
    t: 'Keterlambatan atau Belum Menyampaikan SPT Tahunan Pajak Penghasilan',
    fix: 'Segera sampaikan SPT Tahunan (secara e-Filing melalui Coretax/DJP Online) dan bayar lunas PPh Kurang Bayar sebelum diterbitkan Surat Tagihan Pajak (STP).',
    aud: 'Diterbitkan STP sanksi administrasi denda Pasal 7 UU KUP sebesar Rp100.000 (Orang Pribadi) atau Rp1.000.000 (Badan Usaha).',
    ref: 'UU KUP Ps. 7 ayat (1)',
    loc: 'UU-1983-6#BT/7',
  },
  {
    id: 'isTerlambatLaporSPTMasaPPN',
    code: 'KUP-07-PPN',
    for: '*',
    severity: 'Rendah',
    sanksiRingkas: 'Denda Rp500.000 per masa pajak',
    targetScope: 'business_freelance_badan',
    targetLabel: 'Pengusaha, Tenaga Ahli & Badan (PKP)',
    t: 'Keterlambatan Pelaporan SPT Masa PPN (Bagi Pengusaha Kena Pajak / PKP)',
    fix: 'Laporkan SPT Masa PPN setiap akhir bulan berikutnya dan pastikan Faktur Pajak Masukan dan Keluaran terunggah lengkap.',
    aud: 'Diterbitkan STP denda keterlambatan pelaporan SPT Masa PPN sebesar Rp500.000 per Masa Pajak.',
    ref: 'UU KUP Ps. 7 ayat (1)',
    loc: 'UU-1983-6#BT/7',
  },
  {
    id: 'isTidakMenyelenggarakanPembukuanPencatatan',
    code: 'PPH-14-BUKU',
    for: '*',
    severity: 'Tinggi',
    sanksiRingkas: 'Penetapan sepihak Norma Pemeriksaan',
    targetScope: 'business_freelance_badan',
    targetLabel: 'Pengusaha, Tenaga Ahli & Badan Usaha',
    t: 'Tidak Menyelenggarakan Pembukuan Lengkap atau Pencatatan Peredaran Bruto',
    fix: 'Selenggarakan pembukuan lengkap (wajib bagi seluruh Wajib Pajak Badan dan OP dengan omzet di atas Rp4,8 Miliar) atau pencatatan peredaran bruto bagi OP yang memenuhi syarat.',
    aud: 'Pemeriksa pajak berwenang menghitung peredaran usaha dan penghasilan neto secara jabatan menggunakan Norma Penghitungan Pemeriksaan.',
    ref: 'UU PPh Ps. 14 ayat (5)',
    loc: 'UU-1983-7#BT/14',
  },
  {
    id: 'isPemberitahuanNPPNTelat',
    code: 'PPH-14-NPPN',
    for: 'OP',
    severity: 'Sedang',
    sanksiRingkas: 'Gugur hak NPPN & wajib pembukuan',
    targetScope: 'op_business_freelance',
    targetLabel: 'Khusus OP (Dokter / Tenaga Ahli & Usahawan)',
    t: 'Pemberitahuan Penggunaan Norma (NPPN) Terlambat atau Belum Disampaikan ke KPP (lewat 31 Maret)',
    fix: 'Pemberitahuan penggunaan NPPN wajib disampaikan dalam 3 bulan pertama tahun pajak. Jika terlewat, siapkan pembukuan berkas pendukung pendapatan neto.',
    aud: 'Gugur hak menghitung dengan Norma Penghitungan; Wajib Pajak dianggap memilih pembukuan penuh dan dapat dikoreksi bila tidak ada pembukuan.',
    ref: 'UU PPh Ps. 14 ayat (2) jo. ayat (4)',
    loc: 'UU-1983-7#BT/14',
  },
  {
    id: 'isKurangBayarSKPKB',
    code: 'KUP-13-BUNGA',
    for: '*',
    severity: 'Sedang',
    sanksiRingkas: 'Sanksi bunga acuan Kemenkeu',
    targetScope: 'all',
    targetLabel: 'Berlaku Umum (OP & Badan)',
    t: 'Kekurangan Pembayaran Pajak Berdasarkan Surat Ketetapan Pajak Kurang Bayar (SKPKB)',
    fix: 'Segera lunasi pokok SKPKB atau ajukan permohonan angsuran/penundaan pembayaran sesuai Pasal 9 UU KUP sebelum jatuh tempo penagihan aktif.',
    aud: 'Dikenai sanksi administrasi bunga per bulan mengacu pada suku bunga acuan Menkeu ditambah uplift up to 24 bulan.',
    ref: 'UU KUP Ps. 13 ayat (2)',
    loc: 'UU-1983-6#BT/13',
  },
  {
    id: 'isTidakSetorPajakDipungut',
    code: 'KUP-13-KENAIKAN',
    for: '*',
    severity: 'Tinggi',
    sanksiRingkas: 'Sanksi kenaikan 75% pokok pajak',
    targetScope: 'business_freelance_badan',
    targetLabel: 'Pemotong Pajak (Badan & Pemberi Kerja)',
    t: 'Pajak yang Telah Dipotong atau Dipungut (PPh 21/23/PPN) Namun Tidak Disetor ke Kas Negara',
    fix: 'Setorkan seluruh PPh potput dan PPN pungutan yang telah ditarik dari pihak ketiga ke kas negara sebelum dilakukan pemeriksaan bukti permulaan.',
    aud: 'Dikenai sanksi administrasi kenaikan sebesar 75% dari jumlah pajak yang dipotong/dipungut tetapi tidak atau kurang disetor.',
    ref: 'UU KUP Ps. 13 ayat (3) huruf b',
    loc: 'UU-1983-6#BT/13',
  },
  {
    id: 'isKeberatanDitolak',
    code: 'KUP-25-KEBERATAN',
    for: '*',
    severity: 'Sedang',
    sanksiRingkas: 'Sanksi denda 30%',
    targetScope: 'all',
    targetLabel: 'Berlaku Umum (Sengketa Keberatan)',
    t: 'Keputusan Keberatan atas Surat Ketetapan Pajak Ditolak atau Dikabulkan Sebagian',
    fix: 'Kaji pertimbangan Surat Keputusan Keberatan (SKK); bila ada alasan hukum dan bukti kuat, persiapkan pengajuan banding ke Pengadilan Pajak.',
    aud: 'Dikenai sanksi administrasi denda sebesar 30% dari jumlah pajak berdasarkan keputusan keberatan dikurangi pajak yang telah dibayar sebelum mengajukan keberatan.',
    ref: 'UU KUP Ps. 25 ayat (9)',
    loc: 'UU-1983-6#BT/25',
  },
  {
    id: 'isBandingDitolak',
    code: 'KUP-27-BANDING',
    for: '*',
    severity: 'Tinggi',
    sanksiRingkas: 'Sanksi denda 60%',
    targetScope: 'all',
    targetLabel: 'Berlaku Umum (Sengketa Banding)',
    t: 'Putusan Banding di Pengadilan Pajak Menolak atau Mengabulkan Sebagian Permohonan Wajib Pajak',
    fix: 'Lunasi tagihan pajak sesuai amar putusan banding atau telaah kemungkinan Peninjauan Kembali (PK) ke Mahkamah Agung jika ada novum / kekhilafan hakim.',
    aud: 'Dikenai sanksi administrasi denda sebesar 60% dari jumlah pajak berdasarkan putusan banding dikurangi pembayaran pajak sebelum mengajukan keberatan.',
    ref: 'UU KUP Ps. 27 ayat (5d)',
    loc: 'UU-1983-6#BT/27',
  },
  {
    id: 'isTransaksiTanpaNPWP',
    code: 'PPH-23-NONNPWP',
    for: '*',
    severity: 'Sedang',
    sanksiRingkas: 'Kenaikan tarif potput 100%',
    targetScope: 'business_freelance_badan',
    targetLabel: 'Pengusaha, Tenaga Ahli & Badan Usaha',
    t: 'Melakukan Pembayaran Penghasilan Jasa / Sewa kepada Rekanan yang Tidak Memiliki NPWP',
    fix: 'Minta Nomor Pokok Wajib Pajak (NPWP / NIK 16 digit terpadu Coretax) dari setiap rekanan sebelum melakukan pembayaran atau pemotongan PPh 21/23.',
    aud: 'Dikenai tarif pemotongan Pajak Penghasilan 100% lebih tinggi (dua kali lipat) dibandingkan tarif normal Pasal 23.',
    ref: 'UU PPh Ps. 23 ayat (1a)',
    loc: 'UU-1983-7#BT/23',
  },
]

export const AUTO_RULES = {
  pkp_miss: {
    id: 'auto_pkp',
    code: 'PPN-03A-PKP',
    severity: 'Tinggi',
    sanksiRingkas: 'Penetapan PKP Jabatan + PPN 11%',
    targetScope: 'business_freelance_badan',
    targetLabel: 'Omzet Usaha > Rp4,8 M',
    t: 'Omzet Usaha Melampaui Rp4,8 Miliar Namun Belum Terdaftar sebagai Pengusaha Kena Pajak (PKP)',
    fix: 'Segera ajukan permohonan pengukuhan Pengusaha Kena Pajak (PKP) ke KPP paling lambat akhir bulan berikutnya setelah omzet melewati Rp4,8 M.',
    aud: 'Penerbitan Surat Keputusan Pengukuhan PKP secara jabatan + Penagihan PPN terutang 11% atas omzet di atas Rp4,8 M ditambah sanksi.',
    ref: 'PMK 197/PMK.03/2013 Ps. 1 jo. UU PPN Ps. 3A(1)',
    loc: 'PMK-2013-197#BT/1',
  },
  bebas_final: {
    id: 'auto_bebas',
    code: 'PP55-56-BEBAS',
    severity: 'Sedang',
    sanksiRingkas: 'Diskualifikasi PPh Final 0,5%',
    targetScope: 'op_business_freelance',
    targetLabel: 'Pekerjaan Bebas / Tenaga Ahli',
    t: 'Pekerjaan Bebas Terdeteksi Menggunakan Skema PPh Final UMKM 0,5%',
    fix: 'Pekerjaan bebas dilarang menggunakan PPh Final 0,5% sesuai PP 55/2022 Ps. 56(4). Beralih ke Skema Norma (NPPN) atau Skema Normal Pembukuan.',
    aud: 'Diskualifikasi skema PPh Final berdasar Pasal 56(4) PP 55/2022; penagihan kekurangan pajak tarif normal progresif + bunga KUP.',
    ref: 'PP 55/2022 Ps. 56(4) jo. PER-17/PJ/2015',
    loc: 'PP-2022-55#BT/56',
  },
  expired_final: {
    id: 'auto_expired',
    code: 'PP55-59-KADALUWARSA',
    severity: 'Sedang',
    sanksiRingkas: 'Fasilitas PPh Final UMKM kedaluwarsa',
    targetScope: 'business_freelance_badan',
    targetLabel: 'Badan Usaha (PT/CV/Firma)',
    t: 'Jangka Waktu Fasilitas PPh Final UMKM Badan Telah Kedaluwarsa (PT > 3 Tahun, CV/Firma > 4 Tahun)',
    fix: 'Hitung kewajiban pajak dengan Skema Normal Badan (Tarif 22% dengan fasilitas diskon 50% Pasal 31E UU PPh) dan pembukuan penuh.',
    aud: 'Pemeriksa menolak SPT Final; diterbitkan SKPKB penagihan PPh Badan tarif umum + sanksi administrasi keterlambatan setor.',
    ref: 'PP 55/2022 Ps. 59 jo. PP 20/2026 Ps. 12',
    loc: 'PP-2022-55#BT/59',
  },
} satisfies Record<string, Omit<RiskPattern, 'for'>>

export type Isu = 'omzet' | 'pkp' | 'biaya' | 'afiliasi' | 'sanksi' | 'potput'

export const ISU_OPTIONS: { value: Isu; label: string }[] = [
  { value: 'omzet', label: 'Koreksi Omzet / Ekualisasi Mutasi Rekening Bank (PP-PUT-37101)' },
  { value: 'pkp', label: 'Penetapan Jabatan PKP & Sengketa Faktur Masukan (PP-PUT-34474)' },
  { value: 'biaya', label: 'Biaya Promosi/Entertainment Tanpa Daftar Nominatif (PP-PUT-42198)' },
  { value: 'afiliasi', label: 'Pinjaman Pemegang Saham Bunga 0% & Transfer Pricing (PP-PUT-50123)' },
  { value: 'sanksi', label: 'Cacat Prosedur Penerbitan STP Sanksi Bunga Penagihan (PP-PUT-35244)' },
  { value: 'potput', label: 'Sengketa Pemotongan PPh 23 Biaya Reimbursement (PP-PUT-48912)' },
]

export interface TaxCase {
  id: string; tipe: Tipe; isu: Isu; f: string[]
  hasil: 'Dikabulkan Seluruhnya' | 'Dikabulkan Sebagian' | 'Ditolak'
  judul: string; arg: string; rasio: string; bukti: string; ref: string
}

export const CASES: TaxCase[] = [
  { id: 'PP-PUT-37101', tipe: 'BADAN', isu: 'omzet', f: ['isTidakMenyelenggarakanPembukuanPencatatan', 'isKurangBayarSKPKB'], hasil: 'Dikabulkan Sebagian',
    judul: 'Sengketa Koreksi Peredaran Usaha Ekualisasi Mutasi Rekening Koran Bank',
    arg: 'Pemohon Banding membuktikan bahwa sebagian setoran tunai pada rekening bank adalah setoran modal pemegang saham dan pemindahan dana antar-rekening sendiri (transfer internal), bukan omzet penjualan.',
    rasio: 'Majelis Hakim berpendapat bahwa mutasi kredit bank tidak serta-merta merupakan peredaran usaha jika wajib pajak dapat membuktikan adanya transfer internal yang didukung rekening koran konsolidasi.',
    bukti: 'Rekening koran konsolidasi, bukti transfer bank internal, dan buku pembantu kas/bank.',
    ref: 'Putusan Pengadilan Pajak No. PUT-37101/PP/M.IVA/15/2012' },
  { id: 'PP-PUT-34474', tipe: 'BADAN', isu: 'pkp', f: ['auto_pkp', 'isTerlambatLaporSPTMasaPPN'], hasil: 'Ditolak',
    judul: 'Sengketa Penetapan Jabatan PKP & Pengkreditan Pajak Masukan Sebelum Pengukuhan',
    arg: 'Pemohon Banding berdalih bahwa pelampauan omzet Rp4,8 M baru diketahui pada akhir tahun sehingga tidak sempat melapor PKP.',
    rasio: 'Pasal 3A UU PPN mewajibkan pengusaha yang omzetnya melampaui batas untuk melapor pada akhir bulan berikutnya. Pajak Masukan sebelum dikukuhkan tidak dapat dikreditkan sesuai Pasal 9 ayat (8) UU PPN.',
    bukti: 'Laporan keuangan audited dan data penjualan yang membuktikan batas Rp4,8 M terlampaui sejak bulan Juli.',
    ref: 'Putusan Pengadilan Pajak No. PUT-34474/PP/M.XII/16/2011' },
  { id: 'PP-PUT-42198', tipe: 'BADAN', isu: 'biaya', f: ['isTidakMenyelenggarakanPembukuanPencatatan'], hasil: 'Ditolak',
    judul: 'Sengketa Koreksi Biaya Entertainment dan Promosi Tanpa Daftar Nominatif',
    arg: 'Pemohon Banding menyatakan biaya entertainment dan jamuan relasi bisnis nyata-nyata dikeluarkan demi kelangsungan omzet perusahaan.',
    rasio: 'PMK-02/PMK.03/2010 mewajibkan lampiran Daftar Nominatif secara kumulatif pada saat pelaporan SPT Tahunan. Ketiadaan formulir daftar nominatif bersifat cacat formil yang menyebabkan biaya dikoreksi fiskal positif 100%.',
    bukti: 'Kuitansi restoran dan voucher pengeluaran tanpa formulir lampiran daftar nominatif ber-NPWP.',
    ref: 'Putusan Pengadilan Pajak No. PUT-42198/PP/M.VI/15/2012' },
  { id: 'PP-PUT-50123', tipe: 'BADAN', isu: 'afiliasi', f: ['isKurangBayarSKPKB'], hasil: 'Dikabulkan Seluruhnya',
    judul: 'Sengketa Koreksi Bunga Pinjaman Pemegang Saham (Pasal 18 UU PPh jo. PP 94/2010)',
    arg: 'Pinjaman dari pemegang saham tanpa bunga diberikan untuk menyelamatkan arus kas perseroan yang sedang merugi dan modal telah disetor penuh.',
    rasio: 'Majelis Hakim mengabulkan banding karena pinjaman memenuhi 4 syarat kumulatif Pasal 12 PP 94/2010: dana bukan dari pihak ketiga, modal disetor telah penuh, perseroan dalam kesulitan, dan tidak dikenakan bunga.',
    bukti: 'Perjanjian pinjaman subordinasi tertulis, akta notaris modal setor, dan laporan arus kas.',
    ref: 'Putusan Pengadilan Pajak No. PUT-50123/PP/M.III/15/2014' },
  { id: 'PP-PUT-35244', tipe: 'BADAN', isu: 'sanksi', f: ['isKurangBayarSKPKB', 'isTerlambatLaporSPT', 'isKeberatanDitolak'], hasil: 'Dikabulkan Seluruhnya',
    judul: 'Gugatan Pembatalan Surat Tagihan Pajak (STP) Bunga Penagihan Cacat Prosedur',
    arg: 'Penerbitan STP bunga KUP Pasal 14 ayat (3) melampaui batas waktu dan tidak didahului penyampaian surat pemberitahuan hasil pemeriksaan (SPHP).',
    rasio: 'Prosedur formal pemeriksaan pajak adalah syarat sah terbitnya produk hukum ketetapan pajak. Pelanggaran hak Wajib Pajak atas SPHP membatalkan ketetapan pajak demi hukum.',
    bukti: 'Berita acara penutupan pemeriksaan dan ketiadaan tanda terima lembar SPHP oleh Wajib Pajak.',
    ref: 'Putusan Pengadilan Pajak No. PUT-35244/PP/M.VIII/99/2011' },
  { id: 'PP-PUT-48912', tipe: 'BADAN', isu: 'potput', f: ['isTidakSetorPajakDipungut', 'isTransaksiTanpaNPWP'], hasil: 'Dikabulkan Sebagian',
    judul: 'Sengketa Objek Pemotongan PPh Pasal 23 atas Penggantian Biaya (Reimbursement)',
    arg: 'Pemohon Banding membuktikan bahwa pembayaran kepada vendor logistik merupakan murni penggantian biaya (reimbursement) tiket dan akomodasi tanpa selisih mark-up laba.',
    rasio: 'Reimbursement murni yang dibuktikan dengan invoice asli pihak ketiga atas nama penerima jasa bukan merupakan objek pemotongan PPh Pasal 23 jasa perantara.',
    bukti: 'Faktur tagihan asli pihak ketiga, surat perjanjian kerjasama, dan bukti transfer pembayaran persis sama.',
    ref: 'Putusan Pengadilan Pajak No. PUT-48912/PP/M.II/12/2013' },
]

export interface ProvDoc { task: string; doc: string; loc: string; subst: string; text: string }

export const PROVENANCE_DOCS: ProvDoc[] = [
  { task: 'Asesmen & Skema', doc: 'PP No. 55 Tahun 2022', loc: 'PP-2022-55#BT/56',
    subst: 'Kriteria Wajib Pajak PPh Final UMKM 0,5%, Batasan Omzet Rp4,8 Miliar, dan Pengecualian Pekerjaan Bebas.',
    text: 'Pasal 56 ayat (4): Tidak termasuk penghasilan dari usaha yang dikenai Pajak Penghasilan yang bersifat final sebagaimana dimaksud pada ayat (1) meliputi: penghasilan yang diterima atau diperoleh Wajib Pajak orang pribadi dari jasa sehubungan dengan pekerjaan bebas.' },
  { task: 'PPh 21 TER', doc: 'PP No. 58 Tahun 2023', loc: 'PP-2023-58#BT/2',
    subst: 'Tarif Efektif Rata-Rata (TER) Pemotongan PPh Pasal 21 atas Penghasilan Pegawai Tetap & Kategori A, B, C.',
    text: 'Pasal 2: Tarif pemotongan Pajak Penghasilan Pasal 21 terdiri atas tarif berdasarkan Pasal 17 ayat (1) huruf a UU PPh dan tarif efektif bulanan yang dikategorikan berdasarkan status PTKP keluarga (Kategori A, Kategori B, dan Kategori C).' },
  { task: 'Pajak Daerah (Perda)', doc: 'UU No. 1 Tahun 2022 (HKPD)', loc: 'UU-2022-1#BT/38',
    subst: 'Pajak Daerah dan Retribusi Daerah (PBB-P2, NJOPTKP, dan Kewenangan Penetapan Tarif Perda).',
    text: 'Pasal 38 & 40: Tarif PBB-P2 ditetapkan paling tinggi sebesar 0,5% oleh Peraturan Daerah masing-masing kabupaten/kota, dengan NJOPTKP paling rendah sebesar Rp10.000.000,00 untuk setiap Wajib Pajak.' },
  { task: 'Optimasi Skema', doc: 'PP No. 20 Tahun 2026', loc: 'PP-2026-20#BT/12',
    subst: 'Penghapusan Batas Waktu 7 Tahun PPh Final untuk Orang Pribadi UMKM & Rezim Transisi Badan Usaha.',
    text: 'Pasal 12: Jangka waktu pengenaan Pajak Penghasilan yang bersifat final bagi Wajib Pajak Orang Pribadi yang melakukan kegiatan usaha mikro dan kecil tidak dibatasi jangka waktu selama peredaran bruto tidak melebihi Rp4.800.000.000,00 dalam 1 (satu) Tahun Pajak.' },
  { task: 'Optimasi Skema', doc: 'UU PPh (UU 7/2021 HPP)', loc: 'UU-1983-7#BT/31E',
    subst: 'Fasilitas Pengurangan Tarif Pajak Sebesar 50% untuk Wajib Pajak Badan Dalam Negeri.',
    text: 'Pasal 31E: Wajib Pajak badan dalam negeri dengan peredaran bruto sampai dengan Rp50.000.000.000,00 mendapat fasilitas berupa pengurangan tarif sebesar 50% dari tarif normal 22% atas Penghasilan Kena Pajak dari bagian peredaran bruto sampai dengan Rp4.800.000.000,00.' },
  { task: 'Optimasi Skema', doc: 'PER-17/PJ/2015', loc: 'PER-2015-17#BT/3',
    subst: 'Pedoman Norma Penghitungan Penghasilan Neto (NPPN) bagi Wajib Pajak Orang Pribadi per Zona Wilayah.',
    text: 'Pasal 3: Wajib Pajak orang pribadi yang melakukan kegiatan usaha atau pekerjaan bebas dengan peredaran bruto kurang dari Rp4.800.000.000,00 setahun dapat menghitung penghasilan neto menggunakan Norma Penghitungan Penghasilan Neto dengan syarat memberitahukan ke KPP dalam jangka waktu 3 bulan pertama.' },
  { task: 'Kewajiban & Risiko', doc: 'PMK No. 197/PMK.03/2013', loc: 'PMK-2013-197#BT/1',
    subst: 'Batasan Pengusaha Kecil PPN Sebesar Rp4,8 Miliar dan Kewajiban Pelaporan Pengukuhan PKP.',
    text: 'Pasal 1 ayat (1): Pengusaha kecil merupakan pengusaha yang selama 1 (satu) tahun buku melakukan penyerahan Barang Kena Pajak dan/atau Jasa Kena Pajak dengan jumlah peredaran bruto dan/atau penerimaan bruto tidak lebih dari Rp4.800.000.000,00.' },
  { task: 'Playbook Coretax', doc: 'PMK No. 81 Tahun 2024', loc: 'PMK-2024-81#BT/94',
    subst: 'Pedoman Pelaksanaan Sistem Coretax DJP, Kode Billing Terintegrasi, dan Rekening Buku Besar Pajak.',
    text: 'Pasal 94: Penyetoran pajak terutang melalui sistem Coretax dilakukan dengan pembuatan Kode Billing terintegrasi berbasis Kode Akun Pajak (KAP) dan Kode Jenis Setor (KJS) yang secara otomatis termutasi pada Rekening Wajib Pajak (Taxpayer Account Ledger).' },
]

export interface PemdaInfo {
  id: string; nama: string; tingkat: string; zona: string
  pbbTarif: number; njoptkp: number; normaBebas: number; normaUsaha: number; perda: string
}

export const ZONE_NORMA: Record<string, { bebas: number; usaha: number }> = {
  '10_IbuKota_Provinsi': { bebas: 50, usaha: 25 },
  IbuKota_Provinsi_Lain: { bebas: 47.5, usaha: 20 },
  Daerah_Lain: { bebas: 45, usaha: 18 },
}

export const ZONE_LABEL: Record<string, string> = {
  '10_IbuKota_Provinsi': '10 Ibu Kota Provinsi',
  IbuKota_Provinsi_Lain: 'Ibu Kota Provinsi Lain',
  Daerah_Lain: 'Daerah Lain',
}

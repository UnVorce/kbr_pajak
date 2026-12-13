# Data Dictionary — Sistem KBR Perpajakan Indonesia

> **Cakupan:** Kamus data lengkap untuk seluruh artefak korpus JSON, aturan hukum atomik (`legal_rules.jsonl`), ontologi OWL 2 `SROIQ(D)` (`kbr-core.ttl`, `kbr_pajak_reasoning.owl`, `kbr-data.ttl`), dan kontrak JSON API (`backend/`).

---

## 1. Konvensi Penamaan & ID Kanonik (`src/ids.py`)

| Entitas | Pola ID | Contoh |
|---|---|---|
| Regulasi Pusat | `{JENIS}-{TAHUN}-{NOMOR}` | `UU-1983-7`, `UU-2023-6`, `PP-2022-55`, `PMK-2024-131`, `PMK-2023-168`, `PP-2023-58` |
| Peraturan Daerah | `PERDA-{TINGKAT}-{DAERAH}-{TAHUN}-{NOMOR}` | `PERDA-PROV-DKI-JAKARTA-2024-1`, `PERDA-KOTA-SURABAYA-2023-7`, `PERDA-PROV-JAWA-BARAT-2023-9` |
| Putusan Pengadilan Pajak | `PP-PUT-{NOMOR_PUTUSAN}` | `PP-PUT-000123-16-2023` |
| Putusan Mahkamah Konstitusi | `MK-{TAHUN}-{NOMOR}-PUU-{MASA}` | `MK-2024-19-PUU-XXII` |
| Butir SEMA Kamar TUN | `SEMA-{TAHUN}-{NOMOR}-TUN-{SUB}` | `SEMA-2024-2-TUN-4` |
| Source Locator Pasal | `{DOC_ID}#{BAGIAN}/{PASAL}[/{AYAT}[/{HURUF}]]` | `UU-1983-6#BT/27/1..5d`, `PERDA-KOTA-SURABAYA-2023-7#BT/8` |
| Rule ID Atomik | `R-{DOC_ID}-{HASH10}` | `R-UU-1983-7-fcd99f0036` |

Kode bagian (`BAGIAN`) pada `source_locator`:
- `BT`: Batang Tubuh
- `PJ`: Penjelasan
- `LM`: Lampiran

---

## 2. Skema Korpus JSON (`knowledge_json/`)

### 2.1 Regulasi Terstruktur (`documents/*.json`, `consolidated/*.json`, `perda/*.json`)

| Field | Tipe | Keterangan |
|---|---|---|
| `document_id` | `string` | ID kanonik dokumen |
| `jenis` | `string` | `UU`, `PERPU`, `PP`, `PMK`, `PER-DJP`, `PERDA`, dll. |
| `nomor`, `tahun` | `string / int` | Nomor dan tahun penetapan |
| `judul` | `string` | Judul resmi peraturan |
| `status_sumber` | `string` | Status mentah dari situs BPK/JDIH (bukan verifikasi hukum final, Prinsip P8) |
| `source_urls` | `list[string]` | Daftar URL sumber resmi |
| `content_hash` | `string` | SHA-256 teks dokumen |
| `articles` / `provisions` | `list[object]` | Daftar pasal ter-parse (`locator`, `nomor`, `text`, `sub_provisions`) |
| `amendment_history` | `list[object]` | *(khusus `consolidated/`)* Rantai perubahan yang diterapkan per pasal |

### 2.2 Yurisprudensi & Tafsir Yudisial (`jurisprudence/`, `putusan_mk/`, `sema_tun/`)

| Folder | Field Kunci |
|---|---|
| `jurisprudence/*.json` (`284` file) | `case_id`, `nomor_putusan`, `klaster_pajak`, `amar_kategori`, `pokok_sengketa`, `pertimbangan_majelis`, `cited_regulations` |
| `putusan_mk/*.json` (`15` file) | `case_id`, `nomor_perkara`, `amar_kategori` (`KABUL` / `KABUL_SEBAGIAN` / `BERSYARAT`), `amar_lengkap`, `uu_diuji`, `pasal_diuji`, `impacted_corpus_docs` |
| `sema_tun/*.json` (`78` file, `14` pajak) | `sema_id`, `tahun`, `is_pajak_terkait`, `klaster_pajak`, `status_kaidah` (`AKTIF` / `DIUBAH_SEMA_LAIN`), `judul_rumusan`, `teks`, `cited_regulations` |

### 2.3 Indeks Manifest (`metadata/manifest.json`)

| Field | Tipe | Keterangan |
|---|---|---|
| `document_id` | `string` | ID kanonik |
| `active_for_rules` | `bool` | `true` untuk `97` regulasi aktif bersih (mengecualikan dokumen dicabut, pengubah murni, dan lampiran) |
| `recommended_source` | `string` | Mengarah ke `consolidated/<id>.json` bila tersedia, atau `documents/<id>.json` |

---

## 3. Skema Aturan Hukum Atomik (`legal_rules.jsonl` — `12.921` baris)

| Field | Tipe | Nilai / Contoh |
|---|---|---|
| `rule_id` | `string` | ID unik deterministik (`R-UU-1983-7-fcd99f0036`) |
| `chunk_id` | `string` | ID potongan teks sumber |
| `document_id` | `string` | ID regulasi sumber (`100` dokumen unik) |
| `source_locator` | `string` | Lokasi pasal/ayat (`UU-1983-6#BT/27/1..5d`) |
| `domain` | `enum` | `D_ADMIN_SANKSI` (`3.417`), `B_PPN` (`2.122`), `PERDA_PDRD` (`1.694`), `A2_PPH_BADAN` (`1.618`), `C_PBB_HKPD` (`1.204`), `FASILITAS_SEKTOR` (`1.128`), `KEPABEANAN_CUKAI` (`969`), `PPH_OP_POTPUT` (`600`), `PPH_FINAL_SEKTOR` (`155`) |
| `rule_type` | `enum` | `definition` (`4.193`), `obligation` (`3.103`), `procedure` (`2.733`), `prohibition` (`808`), `rate` (`653`), `deadline` (`436`), `exception` (`331`), `sanction` (`314`), `right` (`276`), `eligibility` (`37`), `other` (`23`) |
| `subject` | `string` | Subjek hukum yang dikenai ketentuan |
| `condition` | `string / null` | Syarat berlakunya aturan |
| `action_or_effect` | `string` | Kewajiban, hak, tarif, atau akibat hukum |
| `rate_or_value` | `list[object]` | Nilai numerik terverifikasi (`{"value": "22%", "unit": "%", "raw": "22% (dua puluh dua persen)"}`) |
| `source_quote` | `string` | Substring persis dari teks sumber (Prinsip P4) |
| `validation_status` | `enum` | `VALIDATED` (`8.717`), `REVIEW_REQUIRED` (`3.599`), `HUMAN_FIXED` (`474`), `HUMAN_APPROVED` (`117`) |
| `mk_review_refs` | `list[string]` | Daftar ID Putusan MK terkait (`45` aturan tertaut) |
| `sema_tun_refs` | `list[string]` | Daftar ID SEMA TUN terkait (`33` aturan tertaut) |
| `human_notes` | `string / null` | Catatan audit manusia (`P1`–`P6`) |

---

## 4. Kamus Ontologi OWL 2 `SROIQ(D)` Modular (`http://www.semanticweb.org/ontology/kbr_pajak#`)

### 4.1 Hirarki Kelas (`271` Kelas TBox & Entitas/Transaksi di `kbr_pajak_tbox.owl` & `ontology/modules/*.owl`)

| Kelompok | Kelas & Subkelas |
|---|---|
| **Wajib Pajak Badan (`Badan`)** | `BadanDalamNegeri`, `BadanHukumIndonesia` (`PT`, `Koperasi`), `CV`, `Yayasan`, `BadanUsahaTetap` (`BUT`), `BadanTerbukaTbk`, `BadanNonTbk`, `BadanUMKM`, `BadanLayakPasal31E`, `BadanLayakTaxAllowance`, `BadanLayakPadatKarya`, `LayakTaxHoliday` (`50Pct_5Thn`, `100Pct_5Thn`, `7Thn`, `10Thn`, `15Thn`, `20Thn`), `WP_Wajib_TPDoc`, `WP_Wajib_CbCR`, `WP_Kena_PillarTwo_15Pct`, `WP_Berstatus_KurangBayar_PPh29`, `WP_Berstatus_LebihBayar_PPh28A` |
| **Wajib Pajak Orang Pribadi (`OrangPribadi`)** | `OP_SubjekDalamNegeri`, `OP_SubjekLuarNegeri`, `OP_PenerimaPPh21_PegawaiTetap` (`OP_TER_Kategori_A`, `OP_TER_Kategori_B`, `OP_TER_Kategori_C`, `OP_MultiPemberiKerja`, `WP_Terkena_PPh21_DTP`), `OP_PenerimaPPh21_TidakTetap`, `OP_PesertaKegiatan`, `OP_PekerjaBebas` (`OP_PekerjaBebas_LayakNPPN`, `OP_NPPN_Gugur_TelatLapor`), `OP_PelakuUsahaNonProfesi` (`OP_UMKM_Bebas_500Jt`, `OP_UMKM_Final_PP55`), `OP_WajibPembukuan`, `OP_PPh17_Layer1_5Pct`..`Layer5_35Pct` |
| **Entitas Transaksi & Fiskal (6 Domain)** | `SumberPenghasilan` (`7` subkelas), `PosLaporanFiskal` (`AsetFiskal` + `6` kelompok umur/`Kelompok*`, `PosKoreksiFiskal` + `9` jenis koreksi incl. `PosSuapGratifikasi`, `PosBiayaPromosi`, `PosBungaPinjamanDER`, `PosVokasi200`, `PosKompensasiKerugian`, `KreditPajakTahunan`), `TransaksiPajak` (`TransaksiPPN` `8` subkelas incl. `PenyerahanMewah` & `PerolehanBKPJKP`; `TransaksiPemotonganPPh` `7` subkelas PPh 21 Pesangon/Pensiun/22/23/26/15/4(2); `TransaksiPerolehanProperti` BPHTB; `TransaksiPajakDaerahLain` `9` subkelas BBNKB/PBJT/Listrik/Hiburan/Reklame/PAT/MBLB/Walet/Rokok), `ObjekPBB` (`ObjekPBB_P2`, `ObjekPBB_P3L` + `6` sektor), `KendaraanBermotor`, `EvaluasiKepatuhanKUP` (`EvaluasiSanksiBungaKUP` `6` pasal, `EvaluasiPP55`, `EvaluasiTransferPricing`, `EvaluasiPillarTwo`, `EvaluasiRekonsiliasi`), `SkemaKomparasi` (`SkemaPP55`, `SkemaNPPN`, `SkemaPembukuan`), `PolaRisiko`, `TemuanRisikoWP`, `ParameterFiskal` |
| **Pekerjaan & Wilayah** | `JenisPekerjaan` (`32` individu profesi) · `WilayahDaerah` (`6` nominal: `5` daerah pilot + `Wilayah_Nasional_NonDKI`) |
| **Katalog Output (`201` item)** | `TarifPajak` (`TarifProgresif`, `TarifFinal`, `TarifPPnBM`), `FasilitasPerpajakan` (`PP55UMKM`), `KewajibanPajak`, `SanksiAdministratif`, `DomainPajak` (`9` nominal kanonik), `ObjekPajak` (`ObjekPenghasilanFinal` `13` objek) |
| **Dokumen & Aturan Reifikasi** | `DokumenHukum` (`Regulasi`, `Pasal`, `PutusanMK`, `SEMA_TUN`), `AturanHukum` (`Kewajiban`, `Hak`, `Larangan`, `Pengecualian`, `Sanksi`, `BatasWaktu`, `AturanTarif`, `Definisi`, `Prosedur`, `Kelayakan`) |

### 4.2 Object Properties (`51` Properti) & Data Properties (`406` Properti)

- **`51` Object Properties `SROIQ`:** mempertahankan relasi inti (`diaturDalam` via **PropertyChain** `[diaturDalamPasal, bagianDariRegulasi]`, inverse `mengatur`/`memuatAturan`/`memilikiPasal`, `merujukDokumen` `TransitiveProperty`, `mencabutRegulasi` `Asymmetric`/`Irreflexive`, `memilikiPekerjaan`, `berdomisiliDi`, `terdampakPutusanMK`, `merujukSEMA`) serta menambahkan tautan entitas/linked-list ke WP (`hasSumberPenghasilan`, `hasTransaksiPPN`, `hasTransaksiPotput`, `hasPosKoreksiFiskal`, `hasAsetFiskal`, `hasPosKompensasiKerugian`, `hasKreditPajakTahunan`, `hasEvaluasiPP55`, `hasEvaluasiTP`, `hasEvaluasiPillarTwo`, `hasSkemaKomparasi`, `hasEvaluasiRekonsiliasi`, `hasObjekPBB`, `hasKendaraan`, `hasTransaksiProperti`, `hasTransaksiDaerahLain`, `hasEvaluasiSanksiKUP`, `memilikiIndikasiRisiko`, plus pointer `urutan*Berikutnya`).
- **`406` Data Properties:** mencakup input profil WP, input parameter tiap entitas/transaksi di keenam domain, bendera *guard* OWA, properti akumulasi *linked-list* (`akum*`), dan properti hasil komputasi SWRL (`hasil*`) yang dibaca langsung via SPARQL 1.1 `SELECT`.

### 4.3 `569` Aturan SWRL di `6` Modul Domain (`src/ontology_swrl_rules.py` & `src/swrl_engine.py`)

| Modul OWL | Cakupan SWRL Utama |
|---|---|
| `mod_pph_op_21` | `TER A/B/C`, `PPh 21 DTP` (`PMK 105/2025` & `PMK 6/2026`), `PPh 21 Pesangon & Pensiun` (`PP 68/2009`), `NPPN`, multi-sumber, best-scheme picker komparasi (`PP55`/`NPPN`/`Pembukuan`), rekonsiliasi 2 mode (`benar`/`prd`), `5` lapis Pasal 17 (`5%–35%`), bebas `≤ Rp500jt` |
| `mod_pph_badan_fiskal` | `19% Tbk`, `22%`, `Pasal 31E`, `Tax Holiday` 6 tier, `Tax Allowance`, `Padat Karya`, `BUT 20%`, koreksi fiskal lengkap (Suap PP 20/2026, Promosi nominatif, Piutang, Natura, Sumbangan 5%, `DER 4:1`, `Vokasi 200%`), penyusutan `GL`/`SM`, kompensasi rugi 5 thn, kredit PPh 22/23/24/25 -> PPh 29/28A/PPh 25, TP Doc `PMK 172/2023`, `Pillar Two 15%` (`PMK 136/2024`), dan seluruh transisi `PP 55` jo. `PP 20/2026` |
| `mod_pph_potput_khusus` | `PPh 22` (`12` tarif + non-NPWP `+100%`), `PPh 23` (`8` objek + non-NPWP `+100%` + Bank), `PPh 26` (`20%` vs `P3B SKD DGT`), `PPh 15` (`5` norma pelayaran/penerbangan/KPDLN), `PPh Final 4(2)` lengkap (Sewa, Deposito, DHE USD/IDR/SDA PP 22/2024, Konstruksi 7 tarif PP 9/2022, Pengalihan TB, Kripto `PMK 50/2025`, Fintech P2P `PMK 69/2022`, Migas PI) |
| `mod_ppn_ppnbm` | `PPN 12%` Mewah, `Nilai Lain 11/12` (`11%`), `Ekspor 0%`, `KMS` (`2,2%`), `Besaran Tertentu`, `KBL DTP`, `PMSE PMK 37/2025`, `PPnBM` (`15%–75%`), `PM Kreditable` vs 5 penolak faktur/3M/sedan/3 bulan, serta netting `PK - PM` |
| `mod_pbb_pusat_daerah` | `PBB-P3L` (`6` sektor Perkebunan/Perhutanan/Migas/Panas Bumi/Minerba/Lainnya NJKP `40%/20%`, NJOPTKP Rp8jt, tarif `0,5%`), `PBB-P2` daerah + bracket Surabaya, multi-kendaraan `PKB + Opsen 66%`, `BPHTB`, `BBNKB + Opsen`, `PBJT Umum/Listrik Industri 3%/Mandiri 1,5%/Hiburan` + `Putusan MK 19/PUU-XXII/2025`, `Reklame`, `PAT`, `MBLB + Opsen 25%`, `Walet`, `Pajak Rokok` |
| `mod_kup_risiko` | Denda SPT tetap (`OP 100rb`, `Badan 1jt`, `Masa PPN 500rb`, pengecualian Pasal 7(2)), norma pemeriksaan `Pasal 14(5)`, sanksi bunga dinamis KUP (`8(5a)`, `9(2b)`, `13(2b)` cap 24 bln, `13(3c)`, `14(5a)`, `19`) berbasis `Param_SukuBungaKMK_Default`, Keberatan 30%/Banding 60% (`SEMA`), serta seluruh pemicu & dampak rupiah **`RP-01..RP-10`** |

---

## 5. Kontrak API FastAPI (`backend/main.py`) & Modul Step B–C

- **`ontology/kbr_ter_pph21.ttl` (`127` bracket TER PPh 21 dari `PP-2023-58`):** `TER_A` (`44` bracket), `TER_B` (`40` bracket), `TER_C` (`41` bracket), dan `TER_Harian` (`2` bracket).
- **`ontology/kbr_kbli.ttl` (`1.453` konsep W3C SKOS `skos:Concept`):** memuat `PER-17/PJ/2015` Lampiran I–III (`1.431`/`1.433`/`1.429`), `PP-2019-78` Tax Allowance (`168`), `PerBKPM 7/2020` Industri Pionir (`63`), dan `PMK 16/2020` / `PMK 81/2024 Pasal 423` Industri Padat Karya (`45`).
- **`ontology/kbr-perda-rates.ttl` (`390` Pemda dari `524` Perda PDRD, `2.107` item tarif):** menyimpan PKB, Opsen PKB, BBNKB, PBB-P2, NJOPTKP, BPHTB, NPOPTKP, PBJT, PAT, MBLB, dan Opsen (`360/390` Pemda memiliki tarif pajak terekstrak).
- **Endpoint API (`/api/*` & `/api/v1/*`):**
  - `GET /api/health` → status `.owl` (termasuk `ontology/modules/*.owl`), `.ttl`, jumlah kelas/individu/SWRL (`271`/`758`/`569`).
  - `GET /api/options` → `32` `JenisPekerjaan`, `8` PTKP, `6` `WilayahDaerah`, `13` objek PPh Final dari ontologi OWL.
  - `GET /api/kbli?q=&limit=20` & `GET /api/kbli/{kode}` → pencarian dan detail `1.453` kode KBLI SKOS.
  - `GET /api/perda?q=&tingkat=&limit=30` & `GET /api/perda/{pemda_id}` → tarif `390` Pemda (`524` Perda).
  - `GET /api/catalog` → `201` item katalog `rule_map.json`.
  - `GET /api/scenarios` → `15` skenario demonstrasi bawaan.
  - `GET /api/sparql/provenance` & `GET /api/sparql/stats` → query `kbr-data.ttl` (`12.921` aturan).
  - `POST /api/reason` → menerima `ReasonRequest` (termasuk daftar entitas terstruktur 6 domain: `transaksi_ppn`, `transaksi_potput`, `koreksi_fiskal`, `aset_fiskal`, `kompensasi_kerugian`, `kredit_pajak`, `transfer_pricing`, `pillar_two`, `objek_pbb`, `kendaraan`, `properti_bphtb`, `pajak_daerah_lain`, `sanksi_kup`), menjalankan **Hybrid HermiT + W3C SWRL Built-ins**, membaca output via **`SPARQL 1.1 SELECT` murni (tanpa `BIND`/kalkulasi Python)**, lalu mengembalikan `estimasi_pajak` (`rincian`, `ter_bulanan`, `komparasi_skema`, `rekonsiliasi_spt_tahunan`, `rekonsiliasi_mode_prd`, `pph_final_pasal4_2`), `detail_domain_lengkap`, `risiko_fiskal` (`RP-01..RP-10` dari SWRL), dan `provenance`.

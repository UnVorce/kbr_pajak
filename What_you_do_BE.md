# What_you_do_BE.md — Feynman Zero to Hero: Apa yang Saya Ubah di BE `kbr_pajak`

> Tujuan tulisan ini: **jelaskan dari nol**, tanpa asumsi kamu sudah hafal ontologi/perpajakan, apa yang saya lakukan di **backend (BE)**.  
> Gaya: *Feynman*—analogi sederhana dulu, lalu detail teknis, lalu bukti.  
> **CMIIW.** Saya **tidak** mengarang pasal/tarif; klaim hukum di bawah **terverifikasi read-only** dari korpus & ontologi. Saya **tidak** menyentuh FE. Saya **tidak** mengubah tarif/sumber/`rule_id`. Saya **tidak** menjalankan ulang ekstraksi pasal.

---

## Glossarium istilah (baca ini dulu, sebelum penjelasan)

| Istilah | Arti sederhana | Konteks di pekerjaan BE ini |
|---|---|---|
| **KBR** | *Knowledge-Based Reasoning*: sistem menarik kesimpulan dari **pengetahuan**, bukan `if-else` hafalan atau tebakan LLM. | `kbr_pajak` = sistem KBR perpajakan Indonesia. |
| **BE (backend)** | Bagian server/API yang memproses data & reasoning. | `kbr_pajak/backend/`. Saya hanya mengubah BE. |
| **FE (frontend)** | Bagian antarmuka pengguna. | `kbr_pajak/frontend/` atau `yoeke-front`; **tidak diubah**. |
| **FastAPI** | Framework API Python. | `backend/main.py`. |
| **API** | Jalan komunikasi antar program. | Base `/api` (alias `/api/v1`); root lama dihapus. |
| **`POST /api/reason`** | Endpoint utama: kirim profil Wajib Pajak, dapatkan kesimpulan. | `backend/main.py` + `backend/contract_v2.py`. |
| **`ReasonRequest`** | Skema request `/api/reason`. | Pydantic v2; **`extra="forbid"`**. |
| **`extra="forbid"`** | Field yang tidak dikenal **ditolak**, tidak diabaikan. | `field_asing`/`hasNPWP`/`properties` dari FE lama → **422**. |
| **`422`** | HTTP error: bentuk data/enum/angka/rujukan tidak valid. | field asing, `wp_id` ilegal, rentang salah, **KBLI/Pemda tidak ditemukan**. |
| **`400`** | HTTP error: JSON rusak. | malformed JSON. |
| **`500`** | HTTP error server; di sini termasuk **ontologi inkonsisten**. | HermiT `Inconsistent`. |
| **`503`** | Artefak `.owl`/`.ttl` tidak ada. | ontology/knowledge_json hilang. |
| **Kontrak API v2.0.0** | “kartu perjanjian” request/response yang dibekukan. | `docs/API_CONTRACT_v2.md`, `docs/PRD_CORRECTIONS.md`. |
| **v2.x additive** | Dalam v2, boleh **menambah** field; rename/hapus field → v3. | `has_npwp` & `is_tidak_menyelenggarakan_pembukuan_pencatatan` **ditambah**, default aman. |
| **PRD §9.3** | Spesifikasi payload `/api/reason`. | snake_case root; `pekerjaan_utama`/`pekerjaan_sekunder`; `penghasilan_final`. |
| **`wp_id`** | ID Wajib Pajak untuk sesi request. | regex `^[A-Za-z0-9_.-]+$`. |
| **`wp_kind`** | Jenis Wajib Pajak. | `OrangPribadi`, `PT`, `CV`, `Koperasi`, `Yayasan`, `BadanUsahaTetap`, `BUT`, `Badan`. |
| **Wajib Pajak** | Pihak yang wajib bayar/lapor pajak. | ontologi kelas `WajibPajak`. |
| **Orang Pribadi (OP)** | Wajib pajak perorangan. | `OrangPribadi`. |
| **Badan** | Wajib pajak badan. | `PT`, `CV`, `Koperasi`, `Yayasan`, dll. |
| **BUT** | Bentuk Usaha Tetap. | `BadanUsahaTetap`/`BUT`, `PPh26`, disjoint. |
| **NPWP** | Nomor Pokok Wajib Pajak. | sebelumnya **hardcode `hasNPWP=true`**; sekarang **`has_npwp`** input. |
| **`has_npwp`** | Field request baru. | `bool`, **default `true`**; `false` **hanya bila user menyatakan**; map `hasNPWP`. |
| **`hasNPWP`** | Properti ontologi. | boolean `WajibPajak`. `false` memicu `WP_PPh23_TanpaNPWP`. |
| **PPh** | Pajak Penghasilan. | `PPh23`, `PPh21`, `PPhBadan`, `PPhFinal`, `PPh26`, dll. |
| **PPh 23** | Pajak pemotongan pada penghasilan tertentu (e.g. sewa/modal/jasa). | `PenerimaPPh23_*`; **tarif tidak diubah**. |
| **Pasal 23(1)(a)/(1a) UU PPh** | Tanpa NPWP, tarif pemotongan PPh23 lebih tinggi. | **+100% (2x lipat)**. |
| **`Sanksi_PPh23_Kenaikan100Pct_NonNPWP`** | Sanksi: kenaikan tarif pemotongan 100% karena tidak punya NPWP. | kelas `SanksiAdministratif`; `_RISIKO_MAP`. |
| **`WP_PPh23_TanpaNPWP`** | Kelas WP PPh23 non-bank + `hasNPWP=false`. | `(PenerimaPPh23_NonBank_JasaSewa ∪ PenerimaPPh23_NonBank_Modal) ∩ hasNPWP=false`. |
| **`is_penerima_penghasilan_pph23_jasa_sewa`** | WP penerima PPh23 jasa sewa. | harus benar untuk kondisi `WP_PPh23_TanpaNPWP`. |
| **`is_penerima_penghasilan_pph23_modal`** | WP penerima PPh23 penghasilan modal. | harus benar untuk kondisi `WP_PPh23_TanpaNPWP`. |
| **`is_bank_penerima_penghasilan`** | Penerima penghasilan adalah bank. | `PenerimaPPh23_NonBank_*` **memerlukan bukan bank**. |
| **Pembukuan/pencatatan** | Catatan pendapatan/biaya/bukti yang harus diselenggarakan. | Pasal 14(5) UU PPh. |
| **Pasal 14(5) UU PPh** | WP yang wajib menyelenggarakan pembukuan tapi tidak/tidak sepenuhnya atau tidak memperlihatkan bukti → neto **NPPN**. | + sanksi administratif. |
| **`is_tidak_menyelenggarakan_pembukuan_pencatatan`** | Field request baru. | `bool`, **default `false`**; `true` **hanya bila user menyatakan**; map `isTidakMenyelenggarakanPembukuanPencatatan`. |
| **`isTidakMenyelenggarakanPembukuanPencatatan`** | Properti ontologi. | boolean `WajibPajak`. `true` memicu `WP_TidakSelenggarakanPembukuan`. |
| **`WP_TidakSelenggarakanPembukuan`** | Kelas WP yang tidak menyelenggarakan pembukuan. | `WajibPajak ∩ isTidakMenyelenggarakanPembukuanPencatatan=true`. |
| **`Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5`** | Sanksi/konsekuensi Pasal 14(5): neto via norma pemeriksaan. | kelas `SanksiAdministratif`; `_RISIKO_MAP`. |
| **NPPN** | *Norma Penghitungan Penghasilan Neto*. | norma DJP, bukan tarif pajak; provenance `PER-17/PJ/2015`, `kbr_kbli`. |
| **Norma pemeriksaan** | Norma khusus bila pembukuan tidak ada/tidak lengkap. | `nppn_pemeriksaan_op`, `nppn_pemeriksaan_badan`. |
| **`norma_pemeriksaan_*`** | Kunci `rincian` hasil. | `norma_pemeriksaan_wilayah`, `norma_pemeriksaan_persen`, `penghasilan_neto_norma_pemeriksaan_idr`. |
| **Jangan menebak** | Kalau tidak tertulis/terverifikasi, `null`/`PERLU_VERIFIKASI`/`REVIEW_REQUIRED`. | `P3`, `P11`, `NEEDS_REVIEW`. |
| **Provenance** | Jejak sumber hukum. | `rule_id`, `document_id`, `source_locator`, `source_quote`, `mk_refs`, `sema_refs`, `validation_status`. |
| **`rule_id`** | ID aturan atomik. | `R-{DOC_ID}-{HASH10}`. Contoh `R-UU-1983-7-22a9a1a1fa`. |
| **`document_id`** | ID kanonik dokumen. | `UU-1983-7`, `PP-2026-20`, `PERDA-...`. |
| **`source_locator`** | Lokasi pasal. | `UU-1983-7#BT/23/1..4`, `UU-1983-7#BT/14`. |
| **`source_quote`** | Kutipan teks sumber persis. | bukan kutipan dari ingatan. |
| **`VALIDATED`** | Aturan tervalidasi. | salah satu `validation_status`. |
| **`HUMAN_FIXED`** | Diperbaiki manusia. | salah satu `validation_status`. |
| **`REVIEW_REQUIRED`** | Butuh review; **tidak otomatis hukum final**. | `NEEDS_REVIEW`. |
| **`PERLU_VERIFIKASI`** | Belum ada dasar di korpus; jangan menebak. | e.g. 1770 S/SS, `pbb null`. |
| **UU PPh** | UU No. 7 Tahun 1983 tentang Pajak Penghasilan (sebagaimana diubah). | dasar `UU-1983-7`. |
| **Ontologi** | Peta konsep + hubungan + aksioma. | `ontology/kbr_pajak_reasoning.owl`. |
| **OWL 2 `SROIQ(D)`** | Logika deskripsi ontologi. | TBox + RBox + ABox. |
| **SWRL** | Aturan `IF ... THEN ...` di ontologi. | **97** aturan `swrl:Imp`. |
| **HermiT** | Reasoner OWL 2. | `owlready2` + Java JRE/JDK; `World()` isolated; inconsistent→500. |
| **`berisikoSanksi`** | Properti menghubungkan WP ke sanksi. | `wp berisikoSanksi sanksi`. |
| **`World()` terisolasi** | Tempat kerja sementara per request. | mencegah data WP bocor antar request. |
| **`legal_rules.jsonl`** | **12.921** aturan atomik. | `knowledge_json/rules/`. |
| **`kbr-data.ttl`** | Ekspor RDF Turtle. | provenance SPARQL `rdflib`. |
| **`kbr_pajak_reasoning.owl`** | Ontologi utama. | **157 kelas / 18 OP / 70 DP / 97 SWRL / 446 individu**. |
| **`PER-17/PJ/2015`** | Peraturan NPPN. | catatan **`ISSUES.md A7`**: bukan `PER-DJP-2015-17`. |
| **`PER-DJP-2015-17`** | ID karantina. | PDF sumber salah; **quarantine**; 0 aturan masuk; sebenarnya `PER-17/PJ/2015`. |
| **`PERLU...`/`REVIEW`** | Tanda ketidakpastian. | tidak menutupi. |
| **Pytest** | Penjalankan tes. | `python -m pytest`. |
| **`tests/test_api.py`** | Tes integrasi FastAPI. | `TestClient`. |
| **Smoke test** | Cek cepat kontrak API. | `python scripts/smoke_test.py --in-process`. |
| **`TestClient`** | Klien uji in-process. | tidak butuh server hidup. |
| **Commit/push** | Simpan perubahan git & kirim ke remote. | `be-fe-integration` → `origin be-fe-integration`. |

---

## 1. “Feynman zero to hero”: dari analogi sederhana ke detail

### 1.1 Analogi paling sederhana

Bayangkan `kbr_pajak` = **perpustakaan hukum + mesin penalar**.

- **Perpustakaan** = korpus peraturan resmi, pasal, putusan, tarif, kutipan, provenance.
- **Mesin penalar** = ontologi + **SWRL** + **HermiT**. Kita tidak menulis `if punya_npwp else...` sebagai pengetahuan pajak di Python.
- **BE/API** = **jendela permintaan/jawaban**. Kamu kirim profil WP, sistem balas kewajiban/tarif/fasilitas/sanksi + **kenapa** + **dari pasal mana**.
- **Kontrak** = kartu perjanjian. Kalau kamu kirim kunci tidak dikenal, sistem tidak menebak; ia bilang **422**. Kalau minta kode KBLI/Pemda yang tidak ada, **422**. Kalau JSON rusak, **400**. Kalau ontologi kontradiktif, **500**.
- **Provenance** = catatan kaki otomatis. Tanpa `rule_id` + `source_quote` + `source_locator`, jawaban tidak layak dipercaya.
- **FIX BE kali ini** = memperbaiki **dua “saklar” yang belum bisa dimatikan/dinyalakan pengguna**, bukan mengubah peta hukumnya.

### 1.2 Masalah yang ditemukan

Dari pembacaan `backend/contract_v2.py`, `backend/engine.py`, ontologi, korpus, `docs/API_CONTRACT_v2.md`, `docs/PRD_CORRECTIONS.md`, `docs/ISSUES.md`, `backend/risk_patterns.json`, `tests/test_api.py`, dan `scripts/smoke_test.py`, saya menemukan **dua celah BE yang jujur dan berbasis hukum**:

#### Celah BE-1: NPWP selalu diasumsikan ada

`to_internal()` selalu men-set `"hasNPWP": True`. Padahal ontologi sudah punya:

- `hasNPWP` boolean `WajibPajak`.
- `WP_PPh23_TanpaNPWP` ≡ `(PenerimaPPh23_NonBank_JasaSewa ∪ PenerimaPPh23_NonBank_Modal) ∩ hasNPWP=false`.
- SWRL `body WP_PPh23_TanpaNPWP(?wp) → head berisikoSanksi(?wp, Sanksi_PPh23_Kenaikan100Pct_NonNPWP)`.
- `Sanksi_PPh23_Kenaikan100Pct_NonNPWP` `_RISIKO_MAP`.
- `_MITIGASI_MAP`/provenance sanksi.

Akibatnya, WP yang memang tidak punya NPWP **tidak bisa menyatakannya**, dan sanksi **tidak bisa terpicu**, meski dasar hukum & ontologi sudah ada. Selain itu **menghardcode `hasNPWP=true`** bisa jadi **mengarang fakta**, bertentangan dengan **P3/P11**.

**Dasar hukum verified:** `rule_id **R-UU-1983-7-22a9a1a1fa**`, `document_id **UU-1983-7**`, `source_locator **UU-1983-7#BT/23/1..4**`, `rule_type rate`, `validation_status **HUMAN_FIXED**`, kutipan: *"Dalam hal Wajib Pajak yang menerima atau memperoleh penghasilan sebagaimana dimaksud pada ayat (1) **tidak memiliki Nomor Pokok Wajib Pajak, besarnya tarif pemotongan adalah lebih tinggi 100% (seratus persen)** daripada tarif sebagaimana dimaksud pada ayat (1)."* = **Pasal 23(1)(a)/(1a)**. Sanksi `didasarkanPadaAturan Aturan_R_UU_1983_7_22a9a1a1fa`. 

#### Celah BE-2: pembukuan diasumsikan selengkapnya

`contract_v2.py` tidak men-set `isTidakMenyelenggarakanPembukuanPencatatan`. Padahal ontologi sudah punya:

- `isTidakMenyelenggarakanPembukuanPencatatan` boolean `WajibPajak`.
- `WP_TidakSelenggarakanPembukuan` ≡ `WajibPajak ∩ isTidakMenyelenggarakanPembukuanPencatatan=true`.
- SWRL `body WP_TidakSelenggarakanPembukuan(?wp) → head berisikoSanksi(?wp, Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5)`.
- `Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5` `_RISIKO_MAP`.
- `engine.py` membaca `san_ids` `Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5` untuk `norma_pemeriksaan_*` dari `kbli_info.nppn_pemeriksaan_op/badan`, dan tidak memilih `Fasilitas_NPPN_OP_Dibawah_4_8M` lebih dulu di cabang `elif`.

Akibatnya, kondisi **Pasal 14(5)** tidak bisa dinyatakan, sanksi tidak inferred, `norma_pemeriksaan_*` tidak tercapai. 

**Dasar hukum verified:** `rule_id **R-UU-1983-7-d33a781efe**`, `document_id **UU-1983-7**`, `source_locator **UU-1983-7#BT/14**`, `rule_type prohibition`, `validation_status **VALIDATED**`, kutipan **Pasal 14 ayat (5)**: *"Wajib Pajak yang wajib menyelenggarakan pembukuan atau pencatatan ... yang ternyata tidak atau tidak sepenuhnya menyelenggarakan pencatatan atau pembukuan atau tidak memperlihatkan pencatatan atau bukti-bukti pendukungnya maka penghasilan netonya dihitung berdasarkan Norma Penghitungan Penghasilan Neto dan peredaran brutonya dihitung dengan cara lain yang diatur dengan atau berdasarkan Peraturan Menteri Keuangan."* Sanksi `didasarkanPadaAturan Aturan_R_UU_1983_7_d33a781efe`. NPPN `Pasal 14(1)` `R-UU-1983-7-5b23ee3d08` `UU-1983-7#BT/14`. 

---

## 2. Apa yang saya lakukan di BE (konkret)

### 2.1 `backend/contract_v2.py`

**FIX BE-1 `has_npwp`:**
- Tambah field `ReasonRequest.has_npwp: bool = True`.
- **Default `true` = perilaku sebelumnya**; **tidak menebak** `hasNPWP=false`.
- Ganti `"hasNPWP": True` menjadi `"hasNPWP": bool(req.has_npwp)`.
- Map ke ontologi `hasNPWP`.
- **Tidak mengubah tarif PPh23**; hanya memberi input yang sudah ada di ontologi agar SWRL `WP_PPh23_TanpaNPWP` + `Sanksi_PPh23_Kenaikan100Pct_NonNPWP` bisa inferred bila kondisi terpenuhi.

**FIX BE-2 `is_tidak_menyelenggarakan_pembukuan_pencatatan`:**
- Tambah field `ReasonRequest.is_tidak_menyelenggarakan_pembukuan_pencatatan: bool = False`.
- **Default `false` = perilaku sebelumnya**; **tidak menebak** pembukuan kosong.
- Set `"isTidakMenyelenggarakanPembukuanPencatatan": bool(...)`.
- Map ke ontologi `isTidakMenyelenggarakanPembukuanPencatatan`.
- **Tidak menambah rumus norma pemeriksaan baru.** `engine.py` sudah membaca `Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5` dan `kbli_info.nppn_pemeriksaan_*`. 
- **Catatan jujur:** perubahan ini menyediakan input & inference; **tidak menulis ulang `_rekonsiliasi` PPh29**, **tidak menambah norma %**, **tidak mengarang kalau KBLI tidak punya `nppn_pemeriksaan_*`.**

### 2.2 `tests/test_api.py`

Tambah 2 tes integrasi FastAPI `TestClient`:

1. **`test_api_fix_be_has_npwp_pph23_tanpa_npwp`**
   - `has_npwp=false` + `is_penerima_penghasilan_pph23_jasa_sewa=true` + `is_bank_penerima_penghasilan=false`
   - `Sanksi_PPh23_Kenaikan100Pct_NonNPWP` ada di `sanksi`
   - `WP_PPh23_TanpaNPWP` ada di `inferred_classes`
   - `R-UU-1983-7-22a9a1a1fa` ada di `provenance`
   - default & `has_npwp=true` **tidak** menimbulkan sanksi itu.
2. **`test_api_fix_be_tidak_menyelenggarakan_pembukuan_pasal14_5`**
   - `is_tidak_menyelenggarakan_pembukuan_pencatatan=true` + `kode_kbli=62019`
   - `WP_TidakSelenggarakanPembukuan` ada
   - `Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5` ada
   - `R-UU-1983-7-d33a781efe` ada di `provenance`
   - default `false` **tidak** menimbulkan sanksi itu.

### 2.3 `scripts/smoke_test.py`

Tambah **4 cek** smoke (`fix_be.*`):
- `fix_be.npwp_sanksi`
- `fix_be.npwp_provenance`
- `fix_be.pembukuan_sanksi`
- `fix_be.pembukuan_provenance`

Hasil smoke kini **`84/84 cek lulus`**.

### 2.4 Dokumentasi BE

- `docs/API_CONTRACT_v2.md`: tambah field `has_npwp` + `is_tidak_menyelenggarakan_pembukuan_pencatatan`, **v2.x additive**, pasal, `rule_id`, **tidak menebak**.
- `docs/PRD_CORRECTIONS.md`: tambah koreksi **#32** (NPWP hardcode→`has_npwp`) + **#33** (`is_tidak...` Pasal14(5)).
- `backend/README.md`: catat **FIX BE additive** + default aman + dasar.
- File ini: `What_you_do_BE.md`, **Feynman zero-to-hero**, **glossarium dulu**.

---

## 3. Sebelum vs sesudah (contoh)

### 3.1 BE-1 `has_npwp`

**Sebelum:** tidak ada field; internal selalu `hasNPWP=true`.  
**Sesudah:**

```json
{
  "wp_id": "WP-OP-TANPA-NPWP",
  "wp_kind": "OrangPribadi",
  "has_npwp": false,
  "is_penerima_penghasilan_pph23_jasa_sewa": true,
  "is_bank_penerima_penghasilan": false
}
```

Konsep hasil (ringkas):

```text
inferred_classes += WP_PPh23_TanpaNPWP
sanksi += Sanksi_PPh23_Kenaikan100Pct_NonNPWP   # +100% PPh23 Pasal 23(1)(a), jangan klaim nominal final
provenance += rule_id R-UU-1983-7-22a9a1a1fa, document_id UU-1983-7, source_locator UU-1983-7#BT/23/1..4
```

**Default** `has_npwp` **tidak dikirim → `true`.** **Tarif PPh23 tidak diubah.** Sanksi tetap **hanya** bila kondisi ontologi terpenuhi.

### 3.2 BE-2 `is_tidak_menyelenggarakan_pembukuan_pencatatan`

**Sebelum:** tidak ada field; `isTidak...` tidak diset.  
**Sesudah:**

```json
{
  "wp_id": "WP-OP-TANPA-PEMBUKUAN",
  "wp_kind": "OrangPribadi",
  "kode_kbli": "62019",
  "has_omzet_tahunan": 100000000,
  "is_tidak_menyelenggarakan_pembukuan_pencatatan": true
}
```

Konsep hasil (ringkas):

```text
inferred_classes += WP_TidakSelenggarakanPembukuan
sanksi += Sanksi_NPPN_Norma_Pemeriksaan_Pasal14_5
provenance += rule_id R-UU-1983-7-d33a781efe, document_id UU-1983-7, source_locator UU-1983-7#BT/14
rincian += norma_pemeriksaan_wilayah / norma_pemeriksaan_persen / penghasilan_neto_norma_pemeriksaan_idr  # hanya bila KBLI punya data & cabang engine terpilih
```

**Default** tidak dikirim → **`false`.** **Jangan menebak** norma %; `PER-17/PJ/2015` **bukan** `PER-DJP-2015-17`; `PER-DJP-2015-17` **quarantine**. 

---

## 4. Dasar hukum & kejujuran (P1–P11 ringkas)

- **P1** deterministik dulu, LLM belakangan. **P2** output LLM hanya kandidat. **P3** jangan mengarang; `null`/`[]`. **P4** provenance. **P5** identitas/versi/status. **P6** jangan timpa teks lama. **P7** resumable. **P8** `status_sumber`≠`legal_status`. **P9** metrik. **P10** hormati sumber. **P11** dunia terbuka.
- **0% logika pajak di-hardcode Python.** Tarif dari ontologi `hasTarifPersen`; aritmetika `SPARQL BIND`/helper; **fix ini memetakan input ke ontologi yang sudah ada**, tidak menambah tarif baru.
- **`hasNPWP` sebelumnya `true`**; kini **`has_npwp` default `true`**; **`false` hanya user menyatakan**; tidak menebak. 
- **`is_tidak...` default `false`**; tidak menebak pembukuan. 
- **`Pasal 23(1)(a)` +100%** dan **`Pasal 14(5)` NPPN norma pemeriksaan** harus bisa dilacak ke `rule_id` + `source_quote`. 
- **`REVIEW_REQUIRED`** tidak otomatis hukum final; **`PERLU_VERIFIKASI`** untuk yang belum ada; **`NEEDS_REVIEW`** + `docs/ISSUES.md`. 
- **`PER-DJP-2015-17` quarantine**; **`PER-17/PJ/2015`**; **`PMK-2008-253`**; `sources/` tidak commit; `.env` tidak track. 
- **`docs/KBR_Extraction_Spec_v2.md`** sumber kebenaran; **`docs/API_CONTRACT_v2.md`** kontrak FE; **konflik→tanya dulu**; **satu fase + gate**. 

---

## 5. Tes yang dijalankan (jujur)

**Yang saya jalankan:**

1. `python -m compileall -q backend/contract_v2.py tests/test_api.py scripts/smoke_test.py` — **OK**.
2. `python scripts/smoke_test.py --in-process` — **`84/84 cek lulus`**. Ada `StarletteDeprecationWarning` `httpx` vs `httpx2`, **bukan kegagalan**.
3. `python -m pytest tests/test_api.py -q` — **`19 passed`**, 1 warning `StarletteDeprecationWarning`. (`pytest` tidak ada di environment, saya **install `pytest`**; itu tidak mengubah repo. Makefile menulis `test-api` **17 tes**, tapi setelah 2 tes baru `tests/test_api.py` = **19**.)
4. `git diff --check` — **OK**.
5. `git diff --stat` — 6 file +68/-1 sebelum file ini.

**Yang saya *tidak* klaim:** saya **tidak** menjalankan **full `pytest -q` 174/176**, **tidak** `scripts/fase7_eval.py`, **tidak** `scripts/fase5_ontology.py build` + `fase_step_b/c`, **tidak** `make test`, **tidak** menjalankan server `uvicorn`, **tidak** browser/FE. 

**Bukti smoke spesifik `fix_be.*`:** `fix_be.npwp_sanksi`, `fix_be.npwp_provenance`, `fix_be.pembukuan_sanksi`, `fix_be.pembukuan_provenance` **PASS**. **`extra="forbid"`**, `contract.*`, **`health.swrl_rules=97`, `reasoning_classes=157`, `reasoning_individuals=446`, `full_rules_exported=12921`** tetap **PASS**. 

---

## 6. Yang **tidak** saya ubah

- **Tidak menyentuh FE.** 
- **Tidak mengubah tarif, pasal, dasar hukum, `rule_id`, `source_quote`, `source_locator`, `document_id`, `regulasi`, `tanggal`, `valid_from/to`, `legal_status`.** 
- **Tidak mengubah `extra="forbid"`, `wp_id`, rentang, enum, `kode_kbli`/`pemda_id`/`kbli`→422, no-hardcode, provenance, `PERLU_VERIFIKASI`, `REVIEW_REQUIRED`, `NEEDS_REVIEW`, `P1–P11`, `KBR_Extraction_Spec_v2`, `API_CONTRACT_v2`, `PRD_CORRECTIONS`, `HermiT`, `SROIQ(D)`, `SWRL`, `kbr-data`, `legal_rules`, `kbr_kbli`, `kbr-perda-rates`, `PER-DJP-2015-17`, `PER-17/PJ/2015`, `PMK-2008-253`, `sources/`, `.env`, `docs/AGENTS`.** 
- **Tidak** melakukan ekstraksi massal, tidak pakai LLM ekstraksi, tidak menebak, tidak menutupi. 
- **Tidak** mengubah `_rekonsiliasi` PPh29, `_komparasi`, `_pp55_eligibility`, `_formulir_spt`, `_RISIKO_MAP`, `_MITIGASI_MAP`, `_DEADLINE_MAP`, `_tipe_tarif`, `advisory.py`, `coretax.py`, `engine.py`, `main.py`. 
- **Tidak** mengubah `wp_kind` `BUT` options, `memilikiPekerjaan`, `jenis` 5→30, `has_jumlah_pemberi_kerja`, `kodeKBLI`, `pemdaId`, `properties`, FE contract; itu **fase terpisah**. 

---

## 7. Ringkasan satu paragraf (gaya Feynman)

Saya tidak membuat perpajakan baru. Saya hanya membuka **dua pintu kecil** yang sudah ada di “otak hukum”: **`has_npwp`** agar sistem tahu WP **tidak memiliki NPWP** (jangan menebak `true`), sehingga HermiT bisa menyimpulkan **PPh23 tanpa NPWP +100%** sesuai **Pasal 23(1)(a)** `R-UU-1983-7-22a9a1a1fa`; dan **`is_tidak_menyelenggarakan_pembukuan_pencatatan`** agar sistem tahu WP **tidak menyelenggarakan pembukuan/pencatatan**, sehingga HermiT bisa menyimpulkan **norma pemeriksaan Pasal 14(5)** `R-UU-1983-7-d33a781efe`. Keduanya **kontrak v2.x additive**, **default aman**, **kontrak ketat tetap**, **tanpa mengarang**, **provenance tetap**. 

**Perubahan `hasNPWP` yang tadinya hardcode `true` diubah jadi `hasNPWP: bool(req.has_npwp)`.**

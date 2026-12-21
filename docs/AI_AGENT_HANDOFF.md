# AI Agent Handoff & Panduan Lengkap Proyek KBR Pajak (`kbr_pajak`)

> **Tujuan Dokumen:** Sumber rujukan tunggal (*single source of truth*) agar setiap AI agent maupun anggota tim yang baru masuk ke repositori ini memahami **apa yang sudah dikerjakan, mengapa desainnya berbentuk seperti sekarang, kesepakatan & keputusan yang sudah terkunci, status branch/folder, apa yang sengaja belum diubah, serta batas/anomali yang diketahui** — tanpa miskomunikasi.
>
> **Status per:** 22 Desember 2026 (`HEAD` branch `fatih-onto`: commit `3b4bd4c`, setelah merge `271f8a7` dan PR #26 ke `main` `76c7d61`).
> **Aturan kerja ekstraksi inti (`P1`–`P11`):** tetap mengacu pada `docs/AGENTS.md` dan `docs/KBR_Extraction_Spec_v2.md`.

---

## 1. Identitas Proyek, Tim & Peta Branch Git

### 1.1 Identitas Proyek & Tim (Kelompok 2)
Proyek ini adalah sistem **Knowledge-Based Reasoning (KBR) Perpajakan Indonesia** untuk klasifikasi wajib pajak, penentuan kewajiban/tarif/fasilitas/sanksi, simulasi nominal, deteksi pola risiko (`RP-01..RP-10`), pencarian preseden kasus (*Case-Based Reasoning* / CBR), serta *provenance* pasal hukum yang dapat ditelusuri hingga kutipan verbatim.

- **Anggota Kelompok 2:**
  - `L0224027` — **Yoeke Sekti Pertiwi** (Frontend `yoeke-front` & integrasi UI)
  - `L0224042` — **Fatih Dzaki Nabhani** (Akuisisi korpus, ekstraksi aturan, ontologi `OWL 2 SROIQ(D)` + `SWRL` + `HermiT`, backend `FastAPI` + `SPARQL`, pipeline & evaluasi CBR)
  - `L0224045` — **Muhammad Darell Hylmi** (Korpus `pph_op/`, dukungan backend `darell-backend`)
- **Validasi Eksternal / Diseminasi:**
  - Direncanakan validasi & diseminasi bersama **Tax Center UNS** (menggunakan matriks penilaian *Competency Question* / CQ serta template *Surat Pernyataan Diseminasi*; surat permohonan validasi dibuat di luar repo pada sesi laporan).

### 1.2 Peta Branch Git (`UnVorce/kbr_pajak`) — **WAJIB DIPAHAMI**
Jangan mengasumsikan semua branch berada pada arsitektur yang sama:

| Branch | Commit Kunci | Kondisi & Isi |
|---|---|---|
| **`fatih-onto`** *(aktif di workspace ini)* | `3b4bd4c` | **Arsitektur terbaru (v2.0.0 Pure SWRL Modular):** `271` kelas, `569` W3C SWRL di `7` OWL modular (`kbr_core` + `6` modul domain), `0%` kalkulasi Python/`SPARQL BIND`, `187` tes pytest, `89` cek smoke test, CBR `53` kasus freeze (`annotations_v1_final.json`), + folder `frontend/` awal. |
| **`main`** | `76c7d61` | Sudah menerima PR #26 dari `fatih-onto` (selaras dengan perubahan ontologi modular + SWRL + backend + frontend). |
| **`be-fe-integration`** | `b3c87ba` | Branch integrasi FE/BE (`yoeke-front` + `darell-backend`): berisi perbaikan UX frontend terbaru (pisah landing page, hapus stepper ganda, kredit pajak 1721-A1, jadwal bayar/lapor, hapus pemotongan 600 karakter di `advisory.py`, thread lock `rdflib.parseQuery` `49f4c37`). **PERHATIAN:** branch ini masih berasal dari arsitektur backend pra-migrasi SWRL penuh (`c23ff41` masih memakai `SPARQL BIND`), sehingga perlu sinkronisasi hati-hati bila di-merge dengan `fatih-onto`/`main`. |
| **`deploy_kbr`** | `6a28894` | Turunan `be-fe-integration` untuk deployment gratis (**Render 512 MB** + **GitHub Pages**, fix `default-jre-headless` di Dockerfile, fallback Railway API URL). |
| **`yoeke-front`**, **`daRAG`**, **`darell`**, **`darell-backend`** | beragam | Branch kerja masing-masing anggota (`daRAG`: modul RAG atas `legal_rules.jsonl` & `consolidated/`; `darell`: korpus `knowledge_json/pph_op/`). |

---

## 2. Peringatan Kritis: Hubungan `kbr_pajak/`, `../fatih/` & `../`

Di mesin lokal terdapat 3 folder di bawah `/media/fatih/Data1/KULIAH/KULIAH/sains-data/smt5/kbr/projek_kbr/`:

1. **`kbr_pajak/` (WORKSPACE UTAMA & SOURCE OF TRUTH SEJAK 13 DES 2026):**
   - Hingga 12 Des 2026 (`516f27a`), pengembangan dilakukan di `../fatih/` lalu disalin ke `kbr_pajak/` menggunakan `scripts/sync_kbr_pajak.py`.
   - **PERUBAHAN PENTING (13 Des 2026, commit `271f8a7` / `3b4bd4c`):** Migrasi 100% komputasi ke **Pure SWRL modular (`src/swrl_engine.py`, `src/ontology_modules.py`, `src/ontology_swrl_rules.py`, `src/ontology_catalog.py`, `ontology/modules/*.owl`)** dan penggabungan `frontend/` dilakukan **langsung di `kbr_pajak/`** (tidak disinkronkan balik ke `../fatih/`).
   - **LARANGAN KERAS:** **JANGAN** menjalankan `python3 scripts/sync_kbr_pajak.py` dari dalam `../fatih/`, karena file kode di `../fatih/` masih versi 12 Des dan akan menimpa kode modular 13 Des yang lebih baru di `kbr_pajak/`!
2. **`../fatih/` (Arsip Pipeline Awal & Artefak Mentah):**
   - Menyimpan artefak berat/mentah yang **tidak boleh** masuk Git: `data/kbr.sqlite`, `download-pdf/`, `download-manual/`, `data/llm_results/` (`sanity_36_v4/v5.jsonl`, `t2_results_v2.jsonl`), `data/chunks/pending/` (`all_t2_chunks.jsonl`), `data/text/`, `KBR_Tracker.xlsx`, dan salinan awal `KBR_Extraction_Spec.md`.
3. **`../` (Folder Induk) & `../forNow/`:**
   - Menyimpan 11 PDF mentah `PP-PUT-*.pdf` (termasuk 9 kasus yang di-ingest manual ke CBR), `PRD Sistem Informasi Prosedur dan Mitigasi Risiko Perpajakan v2.0 (Final).docx`, `priority_review_llm_draft.xlsx` (masukan cetak tebal teman saat audit atomik), `rencana-ekstraksi-regulasi-kbr-2026-11-15.md`, dan arsip awal `forNow/` (sumber `Lampiran 1..3_PER - 17.PJ_.2015.txt` yang sudah masuk ke `knowledge_json/text_lampiran/`).

---

## 3. Kronologi Keputusan & Kesepakatan Desain yang Sudah Terkunci

Setiap AI agent **wajib** menghormati keputusan berikut agar tidak mengulang debat yang sudah selesai atau membatalkan arsitektur yang disepakati:

1. **Riwayat Temporal / Versioning Pasal Dibuang (15 Nov 2026):**
   - Rancangan awal *event sourcing* S9 ("bunyi pasal pada tanggal historis T") dibatalkan agar ruang lingkup terkendali dan tidak memicu ledakan kompleksitas rantai perubahan.
   - Sistem memakai **teks terbaru pasca-amandemen (*konsolidasi-lite*)** di `knowledge_json/consolidated/` (`32` rantai, termasuk `UU-2021-7` HPP & `UU-2023-6` Cipta Kerja).
   - Putusan MK (`15`) dan SEMA Kamar TUN (`78` butir, `14` pajak) disimpan sebagai **lapisan anotasi interpretatif** (`terdampakPutusanMK`, `merujukSEMA`) tanpa menimpa teks UU konsolidasi.
2. **Transisi dari Korpus JSON → Ontologi + Backend + Pure SWRL (15 Nov – 13 Des 2026):**
   - Sempat disepakati berhenti di korpus JSON Fase 3 pada 15 Nov, lalu diputuskan lanjut penuh hingga Fase 4–8 (Gerbang G8) dengan FastAPI + React/Vite.
   - **Evolusi Mesin Komputasi (PENTING — jangan tertukar antara dokumen lama vs baru):**
     - *Versi 1 (12 Des, `516f27a`):* `157` kelas, `18` object props, `70` data props, `446` individu, `97` SWRL DL-safe; nominal dihitung lewat `HermiT + SPARQL BIND`.
     - *Versi 2 (13 Des, `271f8a7` / `3b4bd4c` — **YANG BERLAKU SEKARANG**):* Seluruh kalkulasi pajak & pemicu risiko dipindahkan **100% ke W3C SWRL (`569` aturan di `7` OWL modular)** + `src/swrl_engine.py`, dengan **`0%` logika pajak di Python dan `0%` aritmetika `SPARQL BIND`**. Backend hanya melakukan lookup referensi non-kalkulatif (TER/KBLI/Perda) lalu membaca hasil komputasi SWRL (`hasil*`) lewat `SPARQL 1.1 SELECT` murni.
3. **Reasoner Resmi adalah HermiT (bukan Pellet):**
   - Pellet 2.3.1 bawaan `owlready2` gagal di OpenJDK 21 (`UnsupportedClassVersionError` / class file version 69.0) dan gagal pada `ConstrainedDatatype`.
   - Karena HermiT asli menolak atom built-in `swrlb:*` (`IllegalArgumentException`), `src/swrl_engine.py` menjalankan **arsitektur fixpoint dua-fase**:
     1. Menyembunyikan aturan yang memakai `swrlb:*` / data-property head dari HermiT Pass 1 → HermiT memvalidasi konsistensi `OWL 2 SROIQ(D)` penuh & menjalankan aturan DL-safe.
     2. Mengeksekusi seluruh `569` aturan `swrl:Imp` + `swrlb:*` (membaca langsung dari graf OWL, bukan hardcoded di Python) secara *forward-chaining* hingga *fixpoint*.
     3. Mematerialisasikan triple hasil (`hasil*`) ke `World`, lalu menjalankan HermiT Pass 2 jika ada fakta baru yang memicu klasifikasi kelas OWL.
4. **Pemisahan Graf Berat agar Reasoning Tetap Jalan:**
   - **Jangan** menggabungkan `12.921` aturan, `1.453` KBLI, atau `524` Perda ke `kbr_pajak_reasoning.owl`.
   - `kbr-data.ttl` (`12.921` aturan) dimuat ke `rdflib` untuk kueri SPARQL provenance & `daRAG`.
   - `kbr_ter_pph21.ttl` (`127` bracket), `kbr_kbli.ttl` (`1.453` SKOS), dan `kbr-perda-rates.ttl` (`390` Pemda / `2.107` tarif) di-query secara deterministik sebagai lapisan referensi non-kalkulatif.
5. **Gotcha Protégé GUI & File `ontology/kbr_pajak_reasoning_PROTEGE.owl`:**
   - **JANGAN tekan "Start reasoner" pada `ontology/kbr_pajak_reasoning.owl` atau `kbr_pajak_tbox.owl` di Protégé GUI**, karena `472` dari `569` aturan SWRL memakai `swrlb:*` sehingga HermiT di Protégé akan langsung melempar `IllegalArgumentException`. Instruksi di `docs/fase_8.md §5.3` berlaku untuk versi lama `97` SWRL.
   - Untuk demo/inspeksi HermiT di Protégé GUI:
     - Lihat skema murni: buka `ontology/modules/kbr_core.owl` (jangan buka `mod_*.owl` sendirian karena mengimpor `kbr_core` lewat IRI).
     - Lihat seluruh `569` SWRL (tanpa Start reasoner): buka `ontology/kbr_pajak_reasoning.owl`.
     - **Jalankan HermiT di Protégé GUI (22 skenario):** buka `ontology/kbr_pajak_reasoning_PROTEGE.owl` (file untracked buatan sesi 14 Des yang menyisakan `97` aturan DL-safe murni, identik dengan filter `_rule_hidden_from_hermit` di `src/swrl_engine.py`).
6. **Jebakan `AllDisjoint([OrangPribadi, Badan])` & Open World Assumption (OWA):**
   - OWL memakai **OWA**: properti yang tidak diisi berarti "tidak diketahui", bukan `false` — input boolean wajib diisi eksplisit (`true`/`false`).
   - Properti berdomain `OrangPribadi` (mis. `kelompokWilayahNPPN`, data pekerjaan OP) **harus dijaga agar tidak dikirim** untuk `Badan`/`PT`/`CV`/`BUT`, jika tidak HermiT menyimpulkan individu itu sekaligus `OrangPribadi` & `Badan` dan melempar `OwlReadyInconsistentOntologyError` (`HTTP 500`).
7. **Kontrak API v2.0.0 & Kedudukan PRD v2.0:**
   - PRD §9.3 adalah **panduan bentuk request/response & alur UX FE**, **bukan** sumber kebenaran angka hukum. Semua koreksi fakta terhadap PRD tercatat di `docs/PRD_CORRECTIONS.md` (31 butir).
   - Semua route backend wajib memakai prefix **`/api`** (alias `/api/v1`); root lama (`/health`, `/reason`) dihapus (`404`).
   - `POST /api/reason` memakai `snake_case` langsung di root (`extra="forbid"` → field asing `422`).
8. **Ekstraksi LLM & Anotasi CBR:**
   - Ekstraksi massal `T2_RULE` (`5.509` chunk) dilakukan di Google Colab Pro (`notebooks/colab_extract_t2.ipynb`, `Qwen/Qwen2.5-32B-Instruct-AWQ` via `vLLM`), lalu diaudit `P1`–`P6` (`532` → dipecah atomik menjadi `621` baris berdasarkan masukan teman di `priority_review_llm_draft.xlsx`) dan di-apply via `fase4_review.py apply`.
   - Tidak memakai Ollama, Hermes Agent, Google Sheets sebagai registry, atau PostgreSQL.

---

## 4. Arsitektur Teknis & Inventaris Artefak Saat Ini

### 4.1 Korpus & Aturan Hukum (`knowledge_json/`)
- **`knowledge_json/documents/`:** `165` JSON regulasi pusat kanonik (`manifest.json`: `97` `active_for_rules = true`; `gaps.json`: `0` `UNRESOLVED` dari `389` regulasi dikutip).
- **`knowledge_json/consolidated/`:** `32` JSON teks terbaru pasca-amandemen (incl. UU CK `UU-2023-6` & UU HPP `UU-2021-7`).
- **`knowledge_json/perda/`:** `524` JSON Perda PDRD (2023–2026: `493` digital + `31` hasil OCR Tesseract `ind+eng`).
- **`knowledge_json/jurisprudence/`:** `284` JSON Putusan Pengadilan Pajak (SetPP) di 6 klaster (`pph_badan=57`, `kup_gugatan=55`, `pph_potput=54`, `ppn=50`, `kepabeanan_cukai=40`, `pbb=28`).
- **`knowledge_json/putusan_mk/`:** `15` JSON Putusan MK pajak yang amarnya dikabulkan/bersyarat.
- **`knowledge_json/sema_tun/`:** `78` JSON butir rumusan Kamar TUN (`2012–2025`), `14` terkait pajak.
- **`knowledge_json/pph_op/`:** `59` file di `full/` milik rekan (`darell` / tim), terbelah 2 skema lama (*tree* `21` + *article-based* `38`), plus kompilasi & panduan Coretax 2024; **belum di-merge** ke `documents/` kecuali panduan Coretax yang dipakai menyusun `coretax_playbook.json`.
- **`knowledge_json/rules/legal_rules.jsonl` & `kbr-data.ttl`:** **`12.921` aturan atomik** dari `100` dokumen unik & `9` domain (`8.717 VALIDATED`, `474 HUMAN_FIXED`, `117 HUMAN_APPROVED`, `3.599 REVIEW_REQUIRED`), termasuk `14` aturan `PP-2026-20` (`curate_pp2026_20.py`) & normalisasi PPh Final 4(2) (`audit_pph_final_rules.py`).
- **`knowledge_json/review/`:** `621` baris audit `priority_review_audited.csv`, `llm_audit_log.jsonl`, `pph_final_audit_*`, `pp2026_20_audit_*`, `review_queue.jsonl`, `gold_standard_*`.
- **`knowledge_json/text_lampiran/`:** teks sumber `PP-2023-58.txt`, `PP-2019-78.txt`, `PERBKPM-2020-7-LAMP.txt`, `PMK-2020-16.txt`, `PMK-2020-16-LAMP-OCR.txt`, dan `Lampiran 1..3_PER - 17.PJ_.2015.txt`.

### 4.2 Ontologi Modular OWL 2 `SROIQ(D)` & Graf RDF (`ontology/`)
- **Statistik TBox & Reasoning (`ontology/ontology_build_report.json` schema `2.0.0`):**
  - **`271` kelas** (`OWL 2 SROIQ(D)` penuh: `24` blok `AllDisjointClasses`, `3` `disjointWith`, `9` `unionOf`, `4` `complementOf`, `TransitiveProperty` `merujukDokumen`, `PropertyChain` `diaturDalamPasal ○ bagianDariRegulasi ⊑ diaturDalam`, `Asymmetric`/`Irreflexive`, `OneOf`, `Inverse`, `QualifiedCardinality`, `ConstrainedDatatype`).
  - **`51` Object Properties** & **`406` Data Properties**.
  - **`569` aturan W3C SWRL** di `ontology/modules/*.owl` (`kbr_core.owl` + 6 modul domain):
    1. `mod_pph_op_21.owl` — TER A/B/C, PPh 21 DTP (`PMK 105/2025`, `PMK 6/2026`), Pesangon/Pensiun (`PP 68/2009`), NPPN, multi-sumber, best-scheme picker (`PP55`/`NPPN`/`Pembukuan`), rekonsiliasi 2 mode (`benar`/`prd`), 5 lapis Pasal 17 (`5%–35%`), bebas `<= Rp500jt`.
    2. `mod_pph_badan_fiskal.owl` — `19%` Tbk, `22%`, `Pasal 31E`, Tax Holiday `6` tier, Tax Allowance, Padat Karya, `BUT 20%`, koreksi fiskal (Suap `PP 20/2026`, Promosi nominatif, Piutang, Natura, Sumbangan 5%, `DER 4:1`, `Vokasi 200%`), penyusutan `GL`/`SM`, kompensasi rugi `<= 5` thn, kredit `22/23/24/25 -> 29/28A/25`, TP Doc `PMK 172/2023`, Pillar Two `15%` (`PMK 136/2024`), transisi `PP 55` jo. `PP 20/2026`.
    3. `mod_pph_potput_khusus.owl` — PPh 22 (`12` tarif + non-NPWP `+100%`), PPh 23 (`8` objek + Bank + `+100%`), PPh 26 (`20%` vs `P3B SKD DGT`), PPh 15 (`5` norma), PPh Final 4(2) (Sewa 10%, Deposito 20% & DHE `PP 22/2024`, Jasa Konstruksi `7` tarif `PP 9/2022`, Pengalihan TB, Kripto `PMK 50/2025`, Fintech P2P `PMK 69/2022`, Migas PI).
    4. `mod_ppn_ppnbm.owl` — PPN `12%` Mewah, Nilai Lain `11/12` (`11%`), Ekspor `0%`, KMS (`2,2%`), Besaran Tertentu, KBL DTP, PMSE `PMK 37/2025`, PPnBM (`15%–75%`), PM Kreditable vs 5 penolak, netting `PK - PM`.
    5. `mod_pbb_pusat_daerah.owl` — `PBB-P3L` (`6` sektor, NJKP `40%/20%`), `PBB-P2` + Surabaya 6 lapis, multi-kendaraan `PKB + Opsen 66%`, `BPHTB`, `BBNKB + Opsen`, `PBJT` (Umum, Listrik Industri 3%/Mandiri 1,5%, Hiburan Khusus + `MK-2024-19-PUU-XXII`), Reklame, PAT, `MBLB + Opsen 25%`, Walet, Pajak Rokok.
    6. `mod_kup_risiko.owl` — Denda SPT tetap (`OP 100rb`, `Badan 1jt`, `Masa PPN 500rb`), norma pemeriksaan `Pasal 14(5)`, sanksi bunga dinamis KUP (`8(5a)`, `9(2b)`, `13(2b)` cap 24 bln, `13(3c)`, `14(5a)`, `19`), Keberatan 30%/Banding 60% (`SEMA`), serta pemicu & dampak rupiah **`RP-01..RP-10`**.
  - **`716` individu TBox / `758` individu reasoning:** `201` katalog ber-provenance (`ontology/rule_map.json`), `10` `PolaRisiko`, `18` `ParameterFiskal`, `32` `JenisPekerjaan`, `6` `WilayahDaerah`, `15` `PutusanMK`, `14` `SEMA_TUN`, plus **`22` skenario uji** bawaan.
- **Graf Referensi RDF (`ontology/`):**
  - `kbr_ter_pph21.ttl` (`step_b_build_report.json`): **`127` bracket** (`TER_A`: 44, `TER_B`: 40, `TER_C`: 41, `TER_Harian`: 2).
  - `kbr_kbli.ttl`: **`1.453` konsep SKOS** (`1.431` Lamp1 NPPN, `1.433` Lamp2, `1.429` Lamp3, `168` Tax Allowance, `63` Pionir `PerBKPM 7/2020`, `45` Padat Karya `PMK 16/2020`).
  - `kbr-perda-rates.ttl` (`step_c_build_report.json`): **`524` Perda**, **`390` Pemda unik** (`360` punya tarif terekstrak), **`2.107` item tarif** (NJOPTKP 298, BPHTB 276, NPOPTKP 261, Opsen_BBNKB 239, Opsen_PKB 234, PBJT_Umum 227, PBB_P2_Khusus 217, PBJT_Hiburan_Khusus 200, PBB_P2 82, dll.).

### 4.3 Paket Pipeline (`src/` — 20 modul) & Skrip (`scripts/` — 46 skrip)
- **`src/`:**
  - Akuisisi & korpus: `ids.py`, `db.py`, `scope.py`, `crawl.py`, `textutil.py`, `parse_structure.py`, `consolidate.py`, `gaps.py`, `report.py`.
  - Aturan & validasi: `chunking.py`, `validate.py`, `review.py`.
  - Ontologi modular, SWRL & RDF: `ontology.py`, `ontology_modules.py`, `ontology_swrl_rules.py`, `ontology_catalog.py`, `swrl_engine.py`, `ter_kbli.py`, `perda_rates.py`.
- **`scripts/`:**
  - Korpus & rules: `fase1_korpus.py`, `fase2.py`, `fase3.py`, `fase3b_crawl_regulasi.py`, `repair_metadata.py`, `ingest_{manual,extra_regulasi,putusan,perda,putusan_mk,sema_tun}.py`, `download_{perda,putusan}_pdf.py`, `crawl_putusan_mk.py`, `ocr_perda.py`, `build_directory_xlsx.py`, `fase4_{prepare,chunk,validate,review}.py`, `audit_pph_final_rules.py`, `curate_pp2026_20.py`.
  - Ontologi, API & eval: `fase5_ontology.py`, `fase_step_b.py`, `fase_step_c.py`, `fase7_eval.py`, `build_{coretax_playbook,risk_cbr}.py`, `smoke_test.py` (`89` cek), `benchmark_api.py`, `sync_kbr_pajak.py`.
  - CBR anotasi & evaluasi: `build_cbr_{assignment,worksheet}.py`, `validate_cbr_annotations.py`, `import_cbr_annotations.py`, `prepare_ai_batches.py`, `validate_ai_drafts.py`, `compare_ai_drafts.py`, `build_review_dossier.py`, `merge_ai_review.py`, `ingest_manual_pdf.py`, `apply_manual_annotations.py`, `build_annotation_browser.py`, `freeze_cbr_annotations.py`, `eval_cbr_full.py`.

### 4.4 Backend Service (`backend/`) & Deployment
- `backend/main.py` — FastAPI v2.0.0 (`/api/*` & `/api/v1/*`, Swagger `/api/docs`, OpenAPI `/api/openapi.json`, CORS via `KBR_CORS_ORIGINS`, warmup via `KBR_WARMUP=1`).
- `backend/engine.py` — Auto-detect path + env overrides (`KBR_PROJECT_ROOT`, `KBR_REASONING_OWL`, `KBR_RULE_MAP_JSON`, `KBR_TER_TTL`, `KBR_KBLI_TTL`, `KBR_PERDA_TTL`, `KBR_FULL_TTL`, `KBR_CACHE_FILE`); memanggil `src.ontology.reason_wajib_pajak(..., return_rdf_graph=True)` dan membaca hasil via `SPARQL 1.1 SELECT`.
- `backend/contract_v2.py` — Adaptor payload PRD §9.3 ↔ engine, 2 mode rekonsiliasi (`rekonsiliasi_spt_tahunan` benar vs `rekonsiliasi_mode_prd` tanpa biaya jabatan), komparasi 3 skema, validasi KBLI/Pemda (`422` bila tidak ditemukan).
- `backend/advisory.py` — `RP-01..RP-10` (`risk_patterns.json`) + **CBR Tahap 1** (`cbr_index.json`).
- `backend/coretax.py` — Playbook Coretax (`coretax_playbook.json`: `54` KAP/KJS dari Buku Manual Coretax 2024).
- `backend/pp55_rules.json` & `backend/nppn_kelompok.json` — Referensi `rule_id` PP 55 jo. PP 20/2026 & pemetaan KBLI tanpa baris NPPN (mis. `62019` → kelompok `62010`).
- **Deployment:** `backend/Dockerfile`, `docker-compose.yml` (`api` + opsional `nginx` `--profile reverse-proxy`), `deploy/nginx.conf` (`proxy_read_timeout 120s`), `.env.example` (`KBR_WORKERS=2`, `KBR_MEMORY_LIMIT=4g`, `KBR_WARMUP=1`). *(Catatan: branch `deploy_kbr` menyiapkan konfigurasi khusus Render 512MB + GitHub Pages.)*

### 4.5 Frontend SPA (`frontend/`)
- Stack: **Vite + React 19 + TypeScript + Tailwind CSS v4 + TanStack Query**.
- Fitur utama: `AuthView.tsx` (demo OP/Badan), `Layout.tsx` (indikator koneksi HermiT, stepper 6 tahap), `Step1Assessment.tsx` (profil OP/Badan, `524` Perda/`390` Pemda, KBLI, TER, PBB-P2, risiko), `Steps2To6.tsx` (komparasi 3 skema, kalender, CBR, Playbook Coretax, Provenance).
- Mendukung `npm run dev` terhadap FastAPI (`vite.config.ts` mem-proxy `/api/*` ke `127.0.0.1:8000`) maupun `npm run mock` (`frontend/mock/server.mjs`, tanpa Python/Java).
- **Catatan integrasi:** Cek branch `be-fe-integration` untuk pembaruan UX FE terbaru (landing page, kredit pajak 1721-A1, jadwal bayar/lapor, perbaikan tampilan CBR) bila akan menyinkronkan `frontend/` di `fatih-onto`/`main`.

---

## 5. Status Case-Based Reasoning (CBR B4.1–B4.3) — Jangan Salah Klaim!

Ada **dua lapis CBR** yang **sengaja berbeda** statusnya saat ini:

1. **CBR di Backend API & UI (`GET /api/cbr/search`) — MASIH TAHAP 1:**
   - `backend/advisory.py` menjalankan formula Tahap 1:
     `0,70 BM25(pokok_sengketa) + 0,20 klaster + 0,10 Jaccard(regulasi)` atas `284` putusan (`backend/cbr_index.json`, `annotated_cases = 53`).
   - **Keputusan user (12 Des 2026):** **JANGAN ubah `backend/advisory.py` dan UI ke formula CBR penuh tanpa perintah baru.**
   - *(Catatan: di branch `be-fe-integration`, commit `a40e389` menghapus pemotongan 600 karakter di `advisory.py`, belum ada di `fatih-onto`.)*
2. **Dataset Gold & Evaluasi CBR Penuh B4.3 (OFFLINE — SELESAI):**
   - Taksonomi `config/cbr_taxonomy.json` v1.1: `28` `jenis_koreksi` (berhirarki), `13` `fakta_kunci`, `7` `bukti_penentu`, `4` `rezim_hukum`, `6` `amar`.
   - Proses kurasi AI-assisted (`batch_01..06`): `Gemini 4 Hydrogen (XHigh)` (via Antigravity) vs `DeepSeek V4.1 Flash (#max)` (via OpenCode) → `100%` KOR utama sama (`28` auto-accept, `32` review), lalu review manusia + ingest PDF asli `9` kasus (`PP-PUT-10487`, `13147`, `34479`, `37374`–`37376`, `37378`, `37441`, `37510`).
   - Freeze `knowledge_json/jurisprudence/annotations/annotations_v1_final.json` (versi `1.1-final`, checksum `885ad8688c39...`): **`53` diterima** (`kepabeanan_cukai` 10, `pph_potput` 10, `kup_gugatan` 9, `ppn` 9, `pbb` 8, `pph_badan` 7), **`7` ditolak**, `0` pending, `0` error (`docs/CBR_ANNOTATION_QA.md`).
   - Evaluasi offline (`scripts/eval_cbr_full.py`, `cbr_eval_queries.json`, `docs/CBR_FULL_EVALUATION.md`):
     - Formula penuh: `0,20 klaster + 0,30 WuPalmer(KOR) + 0,25 IDF-Jaccard(FK) + 0,10 Jaccard(regulasi) + 0,15 BM25`, dikali penalti `0,85` untuk rezim `DICABUT`/`DIUBAH`.
     - **20 kueri praktisi:** Tahap 1 P@3 `0,5833` → Penuh **`0,8000`** (gate `>= 0,60` **LOLOS**), nDCG@3 **`0,8917`**, MRR@3 **`1,0000`**.
     - **LOO 53 kasus:** Penuh P@3 **`0,9811`**, nDCG@3 **`0,9172`**, MRR@3 **`1,0000`**.
- **Limitasi CBR yang wajib ditulis jujur di laporan/presentasi:**
  1. Target 60 berakhir **53 kasus** karena `7` ditolak (`PP-PUT-35173`, `35197`, `35496`, `36616`, `36617`, `36814`, `37406`).
  2. **Tidak ada Cohen's κ antar-anotator manusia** (*AI-assisted Gemini + DeepSeek + single reviewer adjudication*).
  3. Relevance judgment **20 kueri praktisi** (`cbr_eval_queries.json`) masih draf AI → perlu validasi praktisi.
  4. `FK_SURAT_KEPUTUSAN` muncul di **45/53** kasus → wajib **IDF-weighted Jaccard**.

---

## 6. Anomali Sumber, Deviasi PRD & Keterbatasan yang Diketahui

1. **`PER-DJP-2015-17` dikarantina (`docs/ISSUES.md #A7`):** PDF dari BPK berisi Perda Kab. Pangandaran tentang Lingkungan Hidup; diblokir di `src/validate.py` (`0` aturan masuk ke `legal_rules.jsonl`).
2. **`PMK-2008-253`:** PDF induk belum ada di BPK; perubahannya (`PMK-2015-90`, `PMK-2019-92`) masuk.
3. **Formulir SPT `1770 S` / `1770 SS`:** belum ada dasar hukum di korpus → karyawan murni mengembalikan `formulir_spt: null`, `status_formulir: "PERLU_VERIFIKASI"` (tidak boleh menebak).
4. **PBB Kota Bandung:** Perda Kota Bandung 2024-1 hanya terekstrak tarif khusus lahan pangan `0,05%`, bukan tarif umum `0,15%` di contoh PRD → API mengembalikan `tarif_pbb_persen: null` + catatan; bila memakai default NJOPTKP `10jt`, status `INDIKATIF`.
5. **Playbook Coretax:** Buku Manual Coretax 2024 (Seri Pembayaran) hanya memuat **54 KAP/KJS**; PPh 21/23 tidak tercantum → ditandai `null` + catatan `panduan_djp`.
6. **Kinerja / Latensi:**
   - Pada arsitektur lama (97 SWRL + SPARQL BIND) terukur cache-miss `p95 = 7,144 s` / `p50 = 6,487 s` (`benchmark_api.py`).
   - Pada arsitektur Pure SWRL penuh (`569` SWRL di `6` modul), `docs/fase7_eval_results.json` mencatat rata-rata evaluasi `20,8 s` (maks `37,2 s` pada skenario multi-peran kompleks); `cache-hit` tetap `< 50 ms` (`22,6 ms` p95). Target PRD `p95 < 3 s` pada cache-miss belum tercapai dan disepakati sebagai gate `cache-hit < 1 s`, `cache-miss` terukur apa adanya.
7. **`knowledge_json/pph_op/`:** `59` file rekan belum di-merge ke `documents/` dan masih memakai 2 format lama.
8. **File untracked lokal di `kbr_pajak/`:** `/AGENTS.md` (di-ignore di `.gitignore:28`), dan `ontology/kbr_pajak_reasoning_PROTEGE.owl` (untuk demo Protégé).

---

## 7. Aturan Kerja, Konvensi & Perintah Harian

### 7.1 Prinsip Inti (`docs/AGENTS.md` P1–P11 + Prinsip Arsitektur)
- **P1–P4:** Deterministik dulu sebelum LLM; output LLM wajib tervalidasi + provenance persis (`document_id`, `source_locator`, `source_quote` verbatim); **dilarang mengarang pasal, tarif, atau dasar hukum**.
- **0% Hardcode:** Jangan menulis rumus tarif/pajak/risiko di Python atau `SPARQL BIND`. Perubahan logika pajak dilakukan di `src/ontology_modules.py` / `src/ontology_swrl_rules.py` / `src/ontology_catalog.py`, lalu rebuild OWL.
- **Bahasa:** Narasi/laporan/penjelasan dalam **Bahasa Indonesia**; nama field, tabel, status, dan kode baku tetap **English/kode spec** (`VALIDATED`, `REVIEW_REQUIRED`, `snake_case` API).
- **Kebersihan Git:** **JANGAN** jalankan `git add .` sembarangan — pastikan `sources/`, `download-pdf/`, PDF `PP-PUT-*.pdf`, `.env`, `*.sqlite`, `*.db`, dan `/AGENTS.md` tidak ter-commit.

### 7.2 Perintah Harian (dari root `kbr_pajak/`)
```bash
# 1. Jalankan Backend API (FastAPI + HermiT + SWRL)
make api                                          # uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload

# 2. Jalankan Frontend (Vite + React)
cd frontend && npm run dev                        # konek ke API port 8000 (atau `npm run mock` untuk mock)

# 3. Pengujian & Verifikasi Kontrak
make test-api                                     # tes FastAPI (tests/test_api.py)
make test                                         # seluruh test suite (187 tes terkumpul, pytest -q)
make smoke                                        # smoke test kontrak API v2.0.0 (89 cek)
make bench                                        # benchmark latensi & cache

# 4. Rebuild Ontologi Modular + Graf Referensi
python3 scripts/fase5_ontology.py build           # rebuild 7 OWL modular, TBox, reasoning.owl, rule_map.json, kbr-data.ttl
python3 scripts/fase7_eval.py                     # uji 15 skenario & boundary cases
python3 scripts/fase_step_b.py                    # rebuild kbr_ter_pph21.ttl & kbr_kbli.ttl
python3 scripts/fase_step_c.py                    # rebuild kbr-perda-rates.ttl

# 5. Reproduksi QA & Evaluasi CBR B4.3
python3 scripts/freeze_cbr_annotations.py
python3 scripts/eval_cbr_full.py
```

---

## 8. Peta Dokumen Rujukan Cepat

| Dokumen | Isi |
|---|---|
| `README.md` | Ringkasan sistem, struktur direktori, quickstart API & tim |
| `docs/fase_8.md` & `docs/DATA_DICTIONARY.md` | Arsitektur end-to-end (v2.0.0 modular) & kamus data lengkap |
| `docs/fase_1.md` .. `docs/fase_7.md` | Laporan fase, gerbang `G1–G7`, dan hasil evaluasi `fase7_eval_results.json` |
| `docs/API_CONTRACT_v2.md` & `docs/PRD_CORRECTIONS.md` | Kontrak API beku v2.0.0 (payload, 7 kasus emas, deviasi PRD) + 31 koreksi PRD |
| `docs/DEPLOYMENT.md` & `.env.example` | Panduan Docker/nginx, env vars, kapasitas & runbook |
| `docs/CBR_ANNOTATION_QA.md` & `docs/CBR_FULL_EVALUATION.md` | Hasil freeze 53 kasus (`1.1-final`) & evaluasi offline CBR B4.3 |
| `docs/CBR_AI_ASSISTED_WORKFLOW.md`, `CBR_AI_PILOT_REPORT.md`, `CBR_ANNOTATION_BROWSER.html` | Alur anotasi AI-assisted, laporan pilot, & browser inspeksi kasus |
| `docs/AGENTS.md`, `docs/KBR_Extraction_Spec_v2.md`, `docs/ISSUES.md` | Prinsip P1–P11, spesifikasi ekstraksi v2, & catatan anomali sumber |
| `frontend/README.md` | Struktur SPA & cara menjalankan UI (`npm run dev` / `npm run mock`) |

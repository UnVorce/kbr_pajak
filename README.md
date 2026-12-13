# kbr_pajak — Korpus Hukum, Ontologi `SROIQ(D)`, Reasoning HermiT & Backend API KBR Perpajakan Indonesia

Sistem berbasis pengetahuan (*Knowledge-Based Reasoning*) untuk kewajiban, tarif, fasilitas, dan mitigasi risiko perpajakan Indonesia (**Fase 0–8 selesai — Gerbang G8 tercapai**).

> **Dokumentasi Lengkap:** baca [`docs/fase_8.md`](docs/fase_8.md) (arsitektur menyeluruh & alur kerja) dan [`docs/DATA_DICTIONARY.md`](docs/DATA_DICTIONARY.md) (kamus data korpus, `legal_rules.jsonl`, `271` kelas/`51` object props/`406` data props/`569` SWRL/`758` individu reasoning di `6` modul domain, & kontrak API).

---

## Ringkasan Sistem

```text
[Korpus Resmi BPK/JDIH/MK/MA/SetPP]
   ├── 165 regulasi pusat (97 active_for_rules) + 32 consolidated (UU CK & HPP)
   ├── 524 Perda PDRD (2023–2026, 390 Pemda unik) + 284 SetPP + 15 MK + 78 SEMA TUN
   └── 12.921 aturan atomik tervalidasi (legal_rules.jsonl, 9 domain pajak)
         │
         ├──► ontology/modules/*.owl & ontology/kbr_pajak_reasoning.owl (271 kelas SROIQ(D) · 569 SWRL · 758 individu)
         │       └─► Hybrid Reasoner HermiT + W3C SWRL Built-ins + SPARQL SELECT (0% kalkulasi Python/BIND)
         │
         ├──► ontology/kbr_ter_pph21.ttl (127 bracket TER) + kbr_kbli.ttl (1.453 KBLI SKOS: NPPN/TA/Pionir/Padat Karya)
         ├──► ontology/kbr-perda-rates.ttl (390 Pemda · 2.107 tarif lokal dari 524 Perda)
         └──► knowledge_json/rules/kbr-data.ttl (ekspor RDF penuh 12.921 aturan)
                 └─► Engine SPARQL lokal (rdflib)
                         │
                         ▼
               [backend/main.py — FastAPI + Uvicorn]
  GET /api/options · GET /api/kbli · GET /api/perda · POST /api/reason · GET /api/sparql/provenance
```

**Prinsip utama:** **0% logika pajak & risiko di-hardcode di Python maupun SPARQL `BIND`.** Seluruh komputasi dan inferensi berjalan di **OWL 2 `SROIQ(D)` + `569` aturan W3C SWRL** (dipecah menjadi `kbr_core.owl` + `6` modul domain: `mod_pph_op_21`, `mod_pph_badan_fiskal`, `mod_pph_potput_khusus`, `mod_ppn_ppnbm`, `mod_pbb_pusat_daerah`, `mod_kup_risiko`) mencakup:
- **PPh Badan Lengkap:** `19%` Tbk, `22%`, `Pasal 31E 11%`, `BUT 20%` (Branch Profit Tax), `PP 55` jo. `PP 20/2026`, Tax Holiday `6` tier, Tax Allowance, Padat Karya, **koreksi fiskal** (`Suap PP 20/2026`, Promosi nominatif, Piutang, Natura, Sumbangan `5%`, `DER 4:1`, `Vokasi 200%`), **penyusutan/amortisasi (`GL`/`SM`)**, kompensasi kerugian `≤5` tahun, **kredit PPh 22/23/24/25 -> PPh 29/28A/PPh 25**, **TP Doc `PMK 172/2023`**, dan **Pillar Two `15%` (`PMK 136/2024`)**;
- **PPh OP & Pemotongan/Pemungutan:** `32` profesi `JenisPekerjaan`, `TER A/B/C`, `PPh 21 DTP`, `PPh 21 Pesangon/Pensiun`, bebas `≤ Rp500jt`, larangan PP 55 & `NPPN` Pekerja Bebas, `5` lapis Pasal 17 (`5%–35%`), komparasi 3 skema & rekonsiliasi 2 mode, serta **PPh 22, 23, 26 (`SKD/DGT`), PPh 15, dan PPh Final Pasal 4(2)** (Sewa, Deposito, DHE USD/IDR/SDA, `7` tarif Jasa Konstruksi, Pengalihan TB, Kripto `PMK 50/2025`, Fintech P2P, Migas PI);
- **PPN & PPnBM Lengkap:** PPN `12%` Mewah, Nilai Lain `11/12` (`11%`), Ekspor `0%`, KMS (`2,2%`), Besaran Tertentu, KBL DTP, PMSE `PMK 37/2025`, **PPnBM (`15%–75%`)**, PM Kreditable, dan *netting* `PK - PM`;
- **PBB-P3L Pusat & HKPD Daerah Lengkap:** `PBB-P3L` `6` sektor (NJKP `40%/20%`), `PBB-P2`, multi-kendaraan `PKB + Opsen 66%`, `BPHTB`, `BBNKB + Opsen`, `PBJT` (Umum, Listrik Industri `3%`/Mandiri `1,5%`, Hiburan Khusus + `MK-2024-19-PUU-XXII`), Reklame, PAT, `MBLB + Opsen 25%`, Walet, Pajak Rokok;
- **KUP & Pola Risiko (`RP-01..RP-10`):** Denda SPT tetap, norma pemeriksaan `Pasal 14(5)`, sanksi bunga dinamis KUP (`8(5a)`, `9(2b)`, `13(2b)` cap 24 bln, `13(3c)`, `14(5a)`, `19`), dan deteksi + dampak rupiah `RP-01..RP-10` langsung di SWRL dengan rantai *provenance* `rule_id`, `Pasal`, `source_quote`, `PutusanMK`, serta `SEMA_TUN`.

---

## Quickstart Backend API (`backend/`)

Prasyarat: Python 3.10+, Java JRE/JDK (untuk HermiT), dan dependensi di `backend/requirements.txt`.

```bash
pip install -r backend/requirements.txt
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```

- **Swagger UI interaktif:** `http://localhost:8000/docs`
- **Panduan & contoh `curl`:** lihat [`backend/README.md`](backend/README.md)

Base path: **`/api`** (alias `/api/v1`) · Swagger: `/api/docs` · OpenAPI: `/api/openapi.json`

| Endpoint | Fungsi |
|---|---|
| `GET /api/health` | Status `.owl`/`.ttl`, `ptkp_tiers`, `regions`, cache |
| `GET /api/options` | `wp_kinds`, `ptkp` (8), `zona_nppn`, `pekerjaan_jenis`, `jobs` (32), `final_income_objects` (13) |
| `GET /api/regions` | **390 Pemda** + zona NPPN + PBB-P2 + NJOPTKP + `jumlah_perda` (total 524 Perda) |
| `GET /api/kbli` & `/api/kbli/{kode}` | `1.453` KBLI SKOS (NPPN, Tax Allowance, Pionir, Padat Karya, `is_jasa_konstruksi`) |
| `GET /api/perda` & `/api/perda/{pemda_id}` | `390` Pemda · `2.107` item tarif dari `524` Perda |
| `POST /api/reason` | Payload PRD §9.3 + entitas 6 domain baru → Hybrid HermiT + SWRL + komparasi 3 skema + rekonsiliasi + `RP-01..10` + provenance |
| `GET /api/catalog` | Peta `201` katalog → `rule_id` |
| `GET /api/scenarios` | `15` skenario bawaan |
| `GET /api/sparql/provenance` & `/api/sparql/stats` | `12.921` aturan |

**Dokumentasi backend:**
- **Kontrak beku untuk frontend** → [`docs/API_CONTRACT_v2.md`](docs/API_CONTRACT_v2.md) (payload PRD, enum, respons, 7 kasus emas, deviasi PRD)
- **Deployment (Docker/nginx/env/kapasitas/runbook)** → [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md)
- **Verifikasi kontrak** → `python3 scripts/smoke_test.py --base-url http://localhost:8000` (atau `--in-process` untuk CI), **89 cek**

---

## Struktur Direktori

```text
kbr_pajak/
├── ontology_pajak.owl                     # Seed ontology awal tim (referensi)
├── backend/                               # Service FastAPI (Fase 7)
│   ├── __init__.py
│   ├── engine.py                          # HermiT isolated World() + cache RDF SPARQL
│   ├── main.py                            # Router /api + handler error + CORS (env)
│   ├── contract_v2.py                     # Adaptor payload PRD §9.3 + respons v2
│   ├── advisory.py                        # Evaluasi RP-01..RP-10 + CBR tahap 1
│   ├── coretax.py                         # Playbook Coretax + pencarian KAP/KJS
│   ├── coretax_playbook.json              # 54 KAP/KJS + langkah (panduan DJP)
│   ├── risk_patterns.json                 # Katalog 10 pola risiko + dasar hukum
│   ├── cbr_index.json                     # Indeks 284 putusan (BM25)
│   ├── pp55_rules.json                    # rule_id PP 55 jo. PP 20/2026
│   ├── nppn_kelompok.json                 # Pemetaan eksplisit KBLI tanpa baris NPPN
│   ├── requirements.txt
│   ├── requirements-dev.txt               # pytest/ruff untuk CI
│   ├── Dockerfile                         # Python 3.12 + OpenJDK 17, non-root, HEALTHCHECK
│   └── README.md
├── docker-compose.yml                     # api (+ nginx opsional via profile reverse-proxy)
├── Makefile                               # make api / smoke / test / docker-up / contract
├── .env.example                           # KBR_CORS_ORIGINS, KBR_WORKERS, port, memory limit
├── deploy/nginx.conf                      # Reverse proxy, timeout /reason 120s
├── ontology/                              # Artefak Ontologi SROIQ(D) Modular (Fase 5–6)
│   ├── modules/                           # 7 OWL modular (kbr_core + 6 modul domain pajak)
│   ├── kbr-core.ttl                       # TBox murni (Turtle)
│   ├── kbr_pajak_tbox.owl                 # TBox murni (271 kelas, 51 obj props, 406 data props, 716 individu)
│   ├── kbr_pajak_reasoning.owl            # TBox + 569 SWRL + 758 individu + skenario uji
│   ├── kbr_ter_pph21.ttl                  # 127 bracket TER PPh 21 (PP 58/2023) tervalidasi
│   ├── kbr_kbli.ttl                       # 1.453 konsep W3C SKOS KBLI/KLU (PER-17, PP 78/2019, PerBKPM 7/2020, PMK 16/2020)
│   ├── kbr-perda-rates.ttl                # 390 Pemda · 2.107 item tarif dari 524 Perda PDRD
│   ├── rule_map.json                      # Peta 201 konsep katalog -> rule_id & source_quote
│   ├── ontology_build_report.json         # Ringkasan build & hasil inferensi Hybrid HermiT+SWRL
│   ├── step_b_build_report.json           # Ringkasan build TER PPh 21 & KBLI SKOS
│   └── step_c_build_report.json           # Ringkasan build tarif 524 Perda / 390 Pemda
├── src/                                   # 20 modul pipeline & builder ontologi modular/SWRL/SKOS/Perda
├── scripts/                               # 46 skrip CLI (akuisisi, validasi, audit, CBR, fase5_ontology, step_b/c, eval)
├── tests/                                 # 187 automated tests + fixtures HTML BPK (+ conftest.py)
├── config/                                # Konfigurasi crawl, konsolidasi, & scope_cards
├── docs/                                  # Dokumentasi, spesifikasi & Laporan Fase 0–8
│   ├── fase_8.md                          # Dokumentasi sistem menyeluruh & serah terima (G8)
│   ├── DATA_DICTIONARY.md                 # Kamus data korpus, rules, ontologi & API
│   ├── KBR_Extraction_Spec_v2.md          # Spesifikasi teknis pipeline ekstraksi
│   ├── AGENTS.md                          # Aturan kerja & prinsip anti-halusinasi P1-P13
│   ├── fase_1.md .. fase_7.md             # Laporan tiap fase & gerbang G1–G7
│   ├── API_CONTRACT_v2.md                 # Kontrak API beku v2.0.0 (payload PRD, 7 kasus emas, deviasi)
│   ├── PRD_CORRECTIONS.md                 # 30 koreksi angka/klaim PRD v2.0 agar selaras artefak riil
│   ├── CBR_ANNOTATION_GUIDE.md            # Panduan anotasi 60 kasus + taksonomi + validator
│   ├── CBR_ANNOTATION_CHECKLIST.md        # Pembagian 3 anotator, jadwal, sign-off & adjudikasi
│   ├── CBR_AI_ASSISTED_WORKFLOW.md        # Alur Gemini (Antigravity) + DeepSeek (OpenCode) & guardrail
│   ├── DEPLOYMENT.md                      # Deployment Docker/nginx, env var, kapasitas, runbook
│   ├── fase7_eval_results.json            # Hasil evaluasi 15/15 skenario & boundary tests
│   ├── corpus_directory.xlsx              # Direktori korpus 7 tab
│   └── ISSUES.md                          # Catatan anomali sumber (#A7 PER-DJP-2015-17)
├── notebooks/
│   ├── README.md
│   └── colab_extract_t2.ipynb             # Notebook ekstraksi T2_RULE vLLM (Qwen2.5-32B-AWQ)
└── knowledge_json/
    ├── rules/
    │   ├── legal_rules.jsonl              # 12.921 aturan atomik (8.717 VALIDATED, 474 HUMAN_FIXED, 117 HUMAN_APPROVED, 3.599 REVIEW_REQUIRED)
    │   └── kbr-data.ttl                   # Ekspor RDF Turtle penuh seluruh 12.921 aturan
    ├── text_lampiran/                     # Teks sumber untuk rebuild TER (PP 58/2023) & KBLI (PER-17, PP 78, PerBKPM 7, PMK 16)
    ├── review/                            # 621 baris audit P1-P6, log audit, review queue, gold standard
    ├── documents/                         # 165 JSON regulasi pusat kanonik
    ├── consolidated/                      # 32 JSON teks TERBARU pasca-amandemen (incl. UU 6/2023 CK & UU 7/2021 HPP)
    ├── perda/                             # 524 JSON Perda PDRD 2023–2026 (493 digital + 31 OCR)
    ├── jurisprudence/                     # 284 JSON Putusan Pengadilan Pajak
    ├── putusan_mk/                        # 15 JSON Putusan MK (amar dikabulkan/bersyarat)
    ├── sema_tun/                          # 78 JSON butir SEMA Kamar TUN (14 pajak)
    ├── pph_op/                            # Korpus domain PPh OP milik rekan
    └── metadata/                          # manifest.json (97 active_for_rules), scope_manifest, gaps (0 unresolved), dll.
```

---

## Panduan Singkat Konsumsi oleh Tim

1. **Frontend (`yoeke-front`):** baca **[`docs/API_CONTRACT_v1.md`](docs/API_CONTRACT_v1.md)** lalu jalankan `uvicorn backend.main:app --port 8000`. Panggil `GET /options` (pekerjaan, wilayah, **`final_income_objects`**), `GET /kbli`, `GET /perda`, dan `POST /reason`; tampilkan `tarif`/`fasilitas`/`kewajiban`/`sanksi` beserta `justifikasi` (`source_locator`, `source_quote`, `mk_refs`, `sema_refs`) dan pisahkan `estimasi_pajak.rincian` **tarif umum** (`pph_op_pasal17_idr`/`pph_badan_idr`) dari **PPh Final Pasal 4(2)** (`total_pph_final_pasal4_2_idr`).
2. **RAG (`daRAG`):** gunakan `knowledge_json/rules/legal_rules.jsonl` atau `GET /sparql/provenance` serta `knowledge_json/consolidated/<id>.json` (cek `recommended_source` dan `active_for_rules == true` di `metadata/manifest.json`).
3. **Inspeksi Ontologi di Protégé:** buka `ontology/kbr_pajak_reasoning.owl`, pilih **Reasoner → HermiT → Start reasoner**.
4. **Rebuild Ontologi & Jalankan Tes dari Repo Ini:**
   ```bash
   python3 scripts/fase5_ontology.py build
   python3 scripts/fase_step_b.py
   python3 scripts/fase_step_c.py
   pytest -q
   ```
5. **Deploy & Verifikasi Kontrak:** lihat **[`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md)**, lalu:
   ```bash
   cp .env.example .env && docker compose up -d --build
   python3 scripts/smoke_test.py --base-url http://localhost:8000   # 41 cek
   ```

---

## Batasan Penting

- **Anomali `PER-DJP-2015-17` (dikarantina — `docs/ISSUES.md #A7`):** file PDF BPK ternyata berisi Perda Kab. Pangandaran tentang Lingkungan Hidup; diblokir di validator sehingga **0 aturan** darinya masuk ke `legal_rules.jsonl`.
- **`PMK-2008-253`:** PDF awal belum tersedia di BPK; perubahan berlakunya (`PMK-2015-90`, `PMK-2019-92`) sudah masuk.
- **Putusan MK & SEMA TUN:** disimpan sebagai lapisan anotasi interpretatif (`terdampakPutusanMK`, `merujukSEMA`) dalam justifikasi tanpa menimpa naskah UU konsolidasi.
- **`sources/` lokal (PDF mentah):** tidak di-track di Git dan **jangan** pernah di-commit.

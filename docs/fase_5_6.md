# Laporan Fase 5 & 6 — TBox Ontologi `SROIQ(D)`, ABox, SWRL Modular, Hybrid Reasoner & SPARQL

> **Status:** **SELESAI — Gerbang G5 & G6 Tercapai** (TBox `SROIQ(D)` entity/transaction-centric modular: `271` kelas, `51` object properties, `406` data properties, `569` aturan SWRL terdistribusi di `6` modul domain + `kbr_core`, `716` individu TBox / `758` individu reasoning (`201` item katalog + `10` pola risiko + `18` parameter fiskal), ekspor penuh `12.921` aturan RDF Turtle + **0% kalkulasi pajak di Python/SPARQL `BIND`**).

---

## 1. Desain TBox `SROIQ(D)` & Integrasi Starter Tim (`ontology/kbr-core.ttl`, `ontology/kbr_pajak_tbox.owl`)

Dibangun melalui `src/ontology.py` (`build_tbox()`) dan dijalankan lewat `scripts/fase5_ontology.py build`:

- **Integrasi Starter UC1 & UC2 + Ekspansi Lintas Domain:**
  - Mewarisi kelas `WajibPajak`, `OrangPribadi`, `UMKM`, `TarifPajak`, `TarifProgresif`, `TarifFinal`, `FasilitasPerpajakan`, `PP55UMKM` (`ontology_pajak.owl`) serta `Badan`, `PT`, `CV`, `Koperasi`, `Yayasan`, `BadanUsahaTetap` (`ontology_PPh_BadanUsaha.owl`).
  - Memisahkan `BadanDalamNegeri` (`BadanHukumIndonesia` -> `PT`, `Koperasi`; serta `CV`, `Yayasan`) dari `BadanUsahaTetap` (`BUT`) untuk menangani **Pasal 31E**, **syarat `PP 55/2022`**, **syarat badan hukum Tax Holiday `PMK-2020-130`**, dan **Branch Profit Tax `20%` (`Pasal 26(4)`)**.
  - Memodelkan **`OrangPribadi` dunia nyata** lewat relasi `memilikiPekerjaan -> JenisPekerjaan` (`30` individu profesi di bawah `PekerjaanPegawai`, `PekerjaanBebas`, `UsahaDagangJasa`) sehingga mendukung kasus **multi-peran**, **TER A/B/C (`PP 58/2023`)**, **bebas PPh `≤ Rp500jt`**, **larangan PP 55 & opsi NPPN bagi Pekerja Bebas**, serta **5 lapis tarif Pasal 17 (`5%`–`35%`)**.
  - Memodelkan **5 Perda PDRD pilot** (`WilayahDaerah`: DKI Jakarta, Jawa Barat, Kota Surabaya, Kota Semarang, Provinsi Bali) + **PPh Pasal 23** (`2%`, `15%`, pengecualian Bank, penalti `+100%` non-NPWP) + **sanksi KUP terdiferensiasi** (`OP Rp100rb`, `Badan Rp1jt`, `Masa PPN Rp500rb`, `SKPKB bunga & 75%`).

- **Pembuktian Konstruk `SROIQ(D)` Penuh:**
  - **$\mathcal{S}$ (*Transitive*):** `merujukDokumen` (`DokumenHukum >> DokumenHukum, TransitiveProperty`) diuji HermiT (`PMK-2023-164 → PP-2022-55 → UU-2021-7 → UU-1983-7`).
  - **$\mathcal{R}$ (*Role Axioms & Property Chain*):** *property chain* `diaturDalamPasal ○ bagianDariRegulasi ⊑ diaturDalam` (`propertyChainAxiom`), serta `AsymmetricProperty` & `IrreflexiveProperty` pada `diaturDalamPasal` dan `bagianDariRegulasi`.
  - **$\mathcal{O}$ (*Nominals*):** `DomainPajak` (`9` domain) dan `WilayahDaerah` (`5` wilayah Perda pilot) via `OneOf`.
  - **$\mathcal{I}$ (*Inverse*):** `mengatur <-> diaturDalam`, `memuatAturan <-> diaturDalamPasal`, `memilikiPasal <-> bagianDariRegulasi`.
  - **$\mathcal{Q}$ (*Qualified Cardinality*):** `Pasal ⊑ = 1 bagianDariRegulasi.Regulasi`, `AturanHukum ⊑ ≥ 1 diaturDalamPasal.Pasal`, dan `TarifPajak ⊑ ≥ 1 didasarkanPadaAturan.AturanHukum`.
  - **$\mathcal{ALC}$ & Disjointness:** `AllDisjoint([OrangPribadi, Badan])`, `AllDisjoint([PT, CV, Koperasi, Yayasan, BadanUsahaTetap])`, `AllDisjoint([PekerjaanPegawai, PekerjaanBebas, UsahaDagangJasa])`, `SubjekPajakAktif ≡ OrangPribadi ⊔ Badan`, `BadanNonTbk ≡ Badan ⊓ ¬BadanTerbukaTbk`, `WajibPajakNonUMKM ≡ WajibPajak ⊓ ¬WajibPajakUMKM` (uji negatif memicu `OwlReadyInconsistentOntologyError`).
  - **$(D)$ (*Datatype Restrictions*):** `ConstrainedDatatype` untuk ambang PKP (`> 4.8e9`), UMKM OP (`≤ 500jt` & `500jt–4.8M`), Pasal 31E (`≤ 50M`), Tbk (`≥ 40%` publik, `≥ 300` pihak, `≥ 183` hari), 6 tier Tax Holiday, 5 lapis Pasal 17 (`> 0` s.d. `> 5M`), PBB Surabaya 6 lapis NJOP, dan PKB Progresif/CC.

---

## 2. Arsitektur Modular & Eksekusi Hybrid (`HermiT` + `W3C SWRL Built-ins` + `rdflib`)

1. **Modular & Reasoning Layer (`ontology/modules/*.owl` + `ontology/kbr_pajak_reasoning.owl`, RDF/XML):** `271` kelas, `51` object properties, `406` data properties, `569` aturan SWRL (menggunakan W3C `swrlb:*` built-in dan *linked-list entity accumulation*), `716` individu TBox / `758` individu reasoning (`201` item katalog ber-provenance `AturanHukum -> Pasal -> Regulasi` + `10` `PolaRisiko` `RP-01..RP-10` + `18` `ParameterFiskal` + `32` `JenisPekerjaan` + `6` `WilayahDaerah` + `15` `PutusanMK` + `14` `SEMA_TUN` pajak + skenario uji). Dipecah menjadi `ontology/modules/kbr_core.owl` dan `6` modul domain (`mod_pph_op_21`, `mod_pph_badan_fiskal`, `mod_pph_potput_khusus`, `mod_ppn_ppnbm`, `mod_pbb_pusat_daerah`, `mod_kup_risiko`). Engine eksekusi (`src/swrl_engine.py`) menyembunyikan aturan *built-in* dari HermiT Pass 1, menjalankan evaluasi *fixpoint* SWRL `569` aturan, lalu melakukan Pass 2 sinkronisasi DL jika properti pemicu kelas OWL berubah. Seluruh rumus pajak dan pemicu risiko berjalan 100% di SWRL tanpa *hardcode* Python maupun `SPARQL BIND`.
2. **Full Knowledge Graph (`knowledge_json/rules/kbr-data.ttl`, Turtle):** mengekspor seluruh **`12.921` aturan atomik** `legal_rules.jsonl` lengkap dengan *provenance* untuk query **SPARQL lokal (`rdflib`)**.

---

## 3. Artefak Dihasilkan

- `ontology/kbr-core.ttl`, `ontology/kbr_pajak_tbox.owl`, `ontology/kbr_pajak_tbox.ttl` — TBox `SROIQ(D)`
- `ontology/modules/{kbr_core,mod_pph_op_21,mod_pph_badan_fiskal,mod_pph_potput_khusus,mod_ppn_ppnbm,mod_pbb_pusat_daerah,mod_kup_risiko}.owl` — arsitektur ontologi modular
- `ontology/kbr_pajak_reasoning.owl` — TBox gabungan + `569` SWRL + `758` individu
- `ontology/rule_map.json` — peta `201` konsep katalog → `rule_id`, `source_locator`, `source_quote`, MK/SEMA
- `ontology/ontology_build_report.json` — ringkasan build & hasil inferensi skenario
- `knowledge_json/rules/kbr-data.ttl` — ekspor RDF penuh `12.921` aturan
- `src/ontology_modules.py`, `src/ontology_swrl_rules.py`, `src/ontology_catalog.py`, `src/swrl_engine.py`, `src/ontology.py`, `scripts/fase5_ontology.py`, `tests/test_ontology.py`

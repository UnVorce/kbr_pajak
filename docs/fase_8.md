# Laporan Akhir Fase 8 — Dokumentasi Menyeluruh Sistem KBR Perpajakan Indonesia (Fase 0–8)

> **Status:** **SELESAI — Gerbang G8 (Serah Terima Final)**
> **Seluruh Fase (0–8) & Ekspansi 6 Domain + Pure SWRL Engine selesai:** Akuisisi korpus resmi, konsolidasi-lite 32 rantai amandemen, ekstraksi 12.921 aturan atomik, ontologi modular OWL 2 `SROIQ(D)` (`271` kelas, `51` object properties, `406` data properties, `569` aturan SWRL di `6` modul domain, `758` individu reasoning / `716` TBox), Hybrid `HermiT + W3C SWRL Built-ins`, ekspor RDF/SPARQL penuh (`12.921`), service API FastAPI `/api` (`89/89` smoke check, `15/15` evaluasi Fase 7, `187` tes koleksi `pytest`).

---

## 1. Tujuan & Masalah yang Diselesaikan

Sistem ini dibangun untuk menjawab masalah nyata pada konsultasi/informasi perpajakan di Indonesia:

1. **Aturan pajak tersebar & sering diamendemen:** Ketentuan PPh, PPN, KUP, dan PDRD berubah berlapis (mis. `UU 6/1983` → `UU 7/2021 HPP` → `UU 6/2023 Cipta Kerja`), sehingga membaca pasal lama secara terpisah sering menyesatkan.
2. **Dampak putusan yudisial sering terlewat:** Amar konstitusional bersyarat dari **Mahkamah Konstitusi (MK)** dan rumusan pleno **SEMA Kamar TUN** mengubah penerapan pasal tanpa selalu mengubah naskah cetak UU.
3. **Kewajiban transparansi KBR (bukan kotak hitam):** Setiap kesimpulan tarif, fasilitas, kewajiban, dan risiko sanksi tidak boleh berasal dari logika *hardcode* Python atau ingatan LLM, melainkan harus keluar dari **inferensi ontologi formal (`SROIQ(D)` + SWRL)** dan **dapat ditelusuri persis** sampai ke `rule_id`, `Pasal`, `Ayat`, kutipan teks asli (`source_quote`), serta rujukan `PutusanMK`/`SEMA_TUN`.

---

## 2. Arsitektur Sistem End-to-End

```text
[SUMBER HUKUM RESMI]
  BPK RI (peraturan.bpk.go.id) · JDIH Kemenkeu · DJP · SetPP · MKRI · MA (SEMA TUN)
        │
        ▼ (Fase 1–3B: Crawl, Scope Gate, PyMuPDF + Tesseract OCR, Gap Closure = 0)
[KORPUS JSON KANONIK & KONSOLIDASI-LITE]
  165 regulasi pusat · 32 consolidated (incl. UU CK & HPP) · 524 Perda PDRD
  284 Putusan SetPP · 15 Putusan MK Pajak · 78 butir SEMA Kamar TUN (14 pajak)
        │
        ▼ (Fase 4: 5.509 Chunk -> Colab Qwen2.5-32B-AWQ -> Validator S8 -> Audit Atomik P1-P6)
[12.921 ATURAN ATOMIK TERVALIDASI: legal_rules.jsonl]
  8.717 VALIDATED · 474 HUMAN_FIXED · 117 HUMAN_APPROVED · 3.599 REVIEW_REQUIRED
  (9 domain pajak, 100 dokumen unik, 0 aturan dari dokumen karantina PER-DJP-2015-17)
        │
        ├──────────────────────────────────────────────┐
        ▼ (Fase 5–6: Lapisan Reasoning Modular)         ▼ (Fase 6: Lapisan Graf Penuh)
[ontology/modules/*.owl + kbr_pajak_reasoning.owl] [kbr-data.ttl]
  271 Kelas OWL 2 SROIQ(D) · 569 Aturan SWRL      Ekspor RDF penuh 12.921 aturan
  758 Individu Reasoning (201 Katalog + 32 Prof + beserta quote & rujukan MK/SEMA
  6 Daerah + 10 Pola Risiko + 18 Param + Skenario)     │
        │                                              │
        ▼ (Hybrid HermiT + W3C SWRL Built-ins)         ▼ (rdflib SPARQL SELECT engine)
[FASTAPI BACKEND: backend/main.py] ◄───────────────────┘
  GET /api/options · GET /api/kbli · GET /api/perda · POST /api/reason · GET /api/sparql/provenance
        │
        ▼
[KONSUMEN TIM]
  Frontend Next.js/React (yoeke-front) · Modul RAG (daRAG) · Protégé GUI
```

---

## 3. Penjelasan Mendalam Cara Kerja Komponen Inti

### 3.1 Mengapa Korpus Dibangun dengan Konsolidasi-Lite & Karantina Sumber?
- **Konsolidasi-lite (`src/consolidate.py`):** 32 peraturan induk yang mengalami amandemen (seperti `UU-1983-6` KUP, `UU-1983-7` PPh, `UU-1983-8` PPN, `UU-1985-12` PBB, serta lapisan `UU-2021-7` HPP dan `UU-2023-6` Cipta Kerja) diputar ulang instruksi `UBAH`/`SISIP`/`HAPUS`-nya untuk menghasilkan teks pasal **terbaru** yang bersih tanpa tumpang-tindih versi usang.
- **Integritas sumber (`ISSUES.md #A7`):** Validator S8 mendeteksi bahwa file PDF `PER-DJP-2015-17` dari BPK ternyata berisi Perda Kab. Pangandaran tentang Lingkungan Hidup; `QUARANTINED_DOC_IDS` membuang 153 chunk dokumen tersebut sehingga **0 aturan salah** masuk ke `legal_rules.jsonl`.
- **Audit atomik `P1`–`P6` (`621` baris):** Aturan yang awalnya tergabung dalam satu kalimat/daftar (misalnya 5 tier PKB progresif DKI, 6 tier Tax Holiday `PMK-2020-130`, 6 pengecualian PPh 23 ayat 4, denda keberatan 30% & banding 60%) dipecah menjadi aturan atomik satu-per-satu dan diaudit terhadap teks sumber.

### 3.2 Mengapa Ontologi Memakai Arsitektur Modular Hybrid (`HermiT` + `W3C SWRL Built-ins` + `SPARQL SELECT`)?
Memasukkan seluruh `12.921` individu + string `source_quote` ke dalam satu file `.owl` untuk reasoner Description Logic (`HermiT`/`Pellet`) akan memperlambat klasifikasi secara drastis, `owlready2 0.51` dengan Pellet bawaan gagal di OpenJDK 21 (`class file version 69.0`), dan `Imp.set_as_rule()` maupun HermiT langsung tidak mengeksekusi built-in `swrlb:*` untuk komputasi numerik.

Solusi arsitektural yang diterapkan pada sistem saat ini:
1. **Arsitektur Modular + Entity/Transaction-Centric (`ontology/modules/*.owl` + `ontology/kbr_pajak_reasoning.owl`):**
   - TBox lengkap **`271` kelas `SROIQ(D)` penuh**, **`51` Object Properties**, **`406` Data Properties**, **`569` aturan SWRL** di `6` modul domain (`mod_pph_op_21`, `mod_pph_badan_fiskal`, `mod_pph_potput_khusus`, `mod_ppn_ppnbm`, `mod_pbb_pusat_daerah`, `mod_kup_risiko`) plus `kbr_core.owl`, dan **`758` individu reasoning (`716` TBox)** (`201` item katalog ber-provenance + `10` `PolaRisiko` + `18` `ParameterFiskal` + `32` profesi + `6` wilayah + `15` `PutusanMK` + `14` `SEMA_TUN` + skenario uji).
   - **Hybrid Execution Engine (`src/swrl_engine.py`):** Pass 1 menyembunyikan aturan *built-in* dari HermiT untuk klasifikasi DL; kemudian mengeksekusi fixpoint SWRL seluruh `569` aturan (`swrlb:*`, linked-list rollup, best-scheme picker komparasi, koreksi fiskal/DER/penyusutan/kredit, PPN/PPnBM, Potput, PBB-P3L, HKPD, sanksi bunga KUP dinamis, dan deteksi + dampak rupiah `RP-01..RP-10`); lalu Pass 2 sinkronisasi HermiT dijalankan jika properti pemicu kelas OWL berubah.
   - **Pembacaan Hasil via `SPARQL 1.1 SELECT` Murni (`backend/engine.py`):** Tidak ada lagi aritmetika `SPARQL BIND` maupun rumus pajak di Python — seluruh angka nominal sudah dihasilkan oleh SWRL di atas graf OWL (`hasil*`) dan cukup dibaca lewat `SELECT`.
2. **Lapisan Graf Penuh & Modul SKOS/TER/Perda (`kbr-data.ttl`, `kbr_ter_pph21.ttl`, `kbr_kbli.ttl`, `kbr-perda-rates.ttl`):**
   - `kbr-data.ttl` (`9,9 MB`): seluruh **`12.921` aturan atomik** dalam Turtle RDF untuk query **SPARQL lokal (`rdflib`)**.
   - `kbr_ter_pph21.ttl`: **`127` bracket TER PPh 21** (`TER_A: 44`, `TER_B: 40`, `TER_C: 41`, `TER_Harian: 2`) dari `PP-2023-58` yang tervalidasi kontinuitas batas bawah/atas.
   - `kbr_kbli.ttl`: **`1.453` konsep W3C SKOS `skos:Concept`** (`PER-17/PJ/2015` Lampiran I–III untuk NPPN 3 wilayah, `PP-2019-78` Lampiran I–II untuk `168` Tax Allowance, `PerBKPM 7/2020` Lampiran I untuk `63` KBLI Industri Pionir, dan `PMK 16/2020` / `PMK 81/2024 Pasal 423` untuk `45` KBLI Industri Padat Karya).
   - `kbr-perda-rates.ttl` (`1,2 MB`): **`390` Pemda (`524` Perda PDRD, `360` Pemda terekstrak `2.029` tarif)** dengan normalisasi 13 ID non-standar dan prioritas kronologis Induk → Perubahan untuk arsitektur Hybrid (`HermiT` rezim HKPD + `SPARQL` tarif lokal).

### 3.3 Pemodelan Dunia Nyata (`Badan`, `OrangPribadi`, `BUT`, `PPh 23`, `5` Perda Pilot)
- **`OrangPribadi` Multi-Peran (`memilikiPekerjaan`):** User dapat memilih 1 atau lebih dari `30` profesi resmi (`PegawaiTetap_Swasta`, `Dokter`, `Influencer_KontenKreator`, `Pedagang_ECommerce`, dll.). HermiT dapat mengklasifikasikan seorang dokter yang juga karyawan rumah sakit dan pemilik toko online ke rezimnya masing-masing tanpa konflik `AllDisjoint`.
- **`BadanDalamNegeri` vs `BUT`:** `PT`/`Koperasi`/`CV` mendapat fasilitas Pasal 31E bila omzet `≤ Rp50M`; `BUT` dilarang masuk `BadanUMKM` dan dikenai Branch Profit Tax `20%`.
- **PPN `12%` Mewah vs `11%` Efektif (`PMK-2024-131`):** Dipisahkan tegas agar tidak dobel.
- **Sanksi KUP Terdiferensiasi:** Denda telat SPT `OP Rp100rb`, `Badan Rp1jt`, `Masa PPN Rp500rb`, serta SKPKB bunga & kenaikan `75%`.

---

## 4. Ringkasan Capaian Kuantitatif (Fase 1–8)

| Dimensi | Metrik Terverifikasi | Sumber Bukti |
|---|---|---|
| **Korpus Regulasi & Yurisprudensi** | `165` pusat (`97` aktif), `32` konsolidasi, `524` Perda, `284` SetPP, `15` MK, `78` SEMA (`14` pajak) | `knowledge_json/`, `manifest.json` |
| **Penutupan Gap (`G3`)** | `389` regulasi dikutip selesai (`0` `UNRESOLVED`) | `metadata/gaps.json`, `unresolved_citations.json` |
| **Aturan Atomik (`G4`)** | **`12.921` aturan** (`100` dokumen, `9` domain), `621` baris audit `P1`–`P6` ter-apply | `legal_rules.jsonl`, `review_apply_report.json` |
| **Ontologi `SROIQ(D)` (`G5–G6`)** | **`271` kelas**, `51` object props, `406` data props, **`569` SWRL (`6` modul)**, `758` individu reasoning (`201` katalog), `12.921` aturan RDF | `ontology/ontology_build_report.json`, `kbr-data.ttl` |
| **Evaluasi Skenario (`G7`)** | **`15 / 15` PASS** (rata-rata **`20.816,16 ms`**, maks `37.214,08 ms`) | `docs/fase7_eval_results.json` |
| **Smoke Test & Automated Suite** | **`89 / 89` smoke check PASS** + **`187` tes `pytest`** (`19` ontologi SWRL/HermiT/SPARQL, `19` integrasi FastAPI `TestClient`, `149` pipeline/konsolidasi/validator/TER/KBLI/Perda) | `tests/`, `scripts/smoke_test.py` |

---

## 5. Panduan Penggunaan untuk Tim & Penguji

### 5.1 Menjalankan Backend API (`kbr_pajak/` atau `fatih/`)
```bash
cd /media/fatih/Data1/KULIAH/KULIAH/sains-data/smt5/kbr/projek_kbr/kbr_pajak
uvicorn backend.main:app --host 0.0.0.0 --port 8000
```
- Swagger UI interaktif: `http://localhost:8000/docs`
- Konsumsi untuk **`yoeke-front`**: panggil `GET /options` untuk mengisi dropdown `30` pekerjaan & `5` daerah secara dinamis, panggil `POST /reason` untuk evaluasi profil WP, dan gunakan `GET /sparql/provenance` untuk membuka detail ayat/kutipan.
- Konsumsi untuk **`daRAG`**: gunakan `knowledge_json/rules/legal_rules.jsonl` (atau `GET /sparql/provenance?q=...`) sebagai sumber grounded dengan `rule_id` & `source_quote` resmi.

### 5.2 Membangun Ulang Ontologi & Menguji Sistem (`fatih/`)
```bash
cd /media/fatih/Data1/KULIAH/KULIAH/sains-data/smt5/kbr/projek_kbr/fatih
python3 scripts/fase5_ontology.py build       # rebuild TBox, 7 modul OWL, Reasoning OWL, rule_map.json, & kbr-data.ttl
python3 scripts/fase7_eval.py                 # uji 15 skenario & boundary case via HermiT+SWRL
pytest -q                                     # jalankan seluruh 187 automated tests
python3 scripts/smoke_test.py --in-process    # verifikasi 89 cek kontrak API v2.0.0
python3 scripts/sync_kbr_pajak.py             # sinkronkan artefak bersih ke repo tim kbr_pajak/
```

### 5.3 Inspeksi Visual di Protégé
- Buka `ontology/kbr_pajak_reasoning.owl` (atau `ontology/kbr_pajak_tbox.owl`) di **Protégé**.
- Pilih menu **Reasoner → HermiT** → **Start reasoner** untuk melihat hasil klasifikasi kelas dan `15` individu skenario bawaan secara visual.

---

## 6. Batasan & Catatan Penting

1. **Java JRE/JDK wajib terpasang** di mesin yang menjalankan `backend/` karena `owlready2` memanggil HermiT via JVM.
2. **`PER-DJP-2015-17` dikarantina (`ISSUES.md #A7`):** file PDF sumber BPK tidak valid (berisi Perda Kab. Pangandaran) dan sudah diblokir di `src/validate.py`.
3. **`PMK-2008-253` (PPh 22 barang sangat mewah):** naskah awal tidak tersedia di BPK; perubahan berlakunya (`PMK-2015-90` & `PMK-2019-92`) sudah masuk korpus.
4. **Status Putusan MK & SEMA TUN:** disimpan sebagai lapisan anotasi/interpretasi (`terdampakPutusanMK`, `merujukSEMA`) dalam justifikasi tanpa menimpa teks UU konsolidasi.
5. **Keamanan Git `kbr_pajak/`:** folder `sources/` berisi PDF mentah lokal (~24,6 MB) dan **tidak pernah** disinkronkan atau di-commit ke GitHub.

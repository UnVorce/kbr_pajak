# Laporan Fase 7 — Backend Reasoning API (`FastAPI` + `HermiT` + `SPARQL`) & Evaluasi Skenario

> **Status:** **SELESAI — Gerbang G7 Tercapai** (`backend/` siap pakai dengan arsitektur **Hybrid HermiT OWL 2 + W3C SWRL Built-ins (`569` aturan di `6` modul domain)** dan `SPARQL 1.1 SELECT` murni tanpa kalkulasi Python/`BIND`; **`15/15` skenario evaluasi & boundary case lulus**, **`187` automated tests** di `tests/` + `89` cek kontrak smoke test).

---

## 1. Arsitektur Backend (`backend/`)

Dibuat terpisah di **`backend/`** agar bersih untuk integrasi frontend tim (`yoeke-front`) dan modul RAG (`daRAG`) tanpa bergantung pada skrip akuisisi:

- **0% logika pajak di Python / SPARQL `BIND`:** `backend/engine.py` melakukan *lookup* referensi non-kalkulatif (TER, KBLI SKOS, Perda PDRD), meneruskan profil + entitas transaksi terstruktur ke `src.ontology.reason_wajib_pajak(..., return_rdf_graph=True)` untuk dieksekusi oleh **Hybrid HermiT + W3C SWRL Built-ins** (`src/swrl_engine.py`), lalu membaca seluruh hasil perhitungan (`hasil*`), kelas terinferensi, dan *provenance* menggunakan query `SPARQL 1.1 SELECT` murni.
- **Auto-detect path:** `resolve_paths()` otomatis mengenali struktur direktori maupun variabel lingkungan (`KBR_*`) di `checking-ontology/` / `kbr_pajak/`.
- **Cache graf RDF lokal:** `kbr-data.ttl` (`12.921` aturan) di-cache di memori menggunakan `threading.Lock()` sehingga endpoint SPARQL cepat setelah pemuatan awal.

### Endpoint FastAPI (`backend/main.py` — prefix `/api` & `/api/v1`)
| Method | Endpoint | Fungsi |
|---|---|---|
| `GET` | `/api/health` | Status `.owl` (incl. `ontology/modules/*.owl`), `.ttl`, cache, dan metrik ontologi (`271`/`758`/`569`) |
| `GET` | `/api/options` | Daftar `32` `JenisPekerjaan`, `8` PTKP, `6` `WilayahDaerah`, `13` objek PPh Final dari OWL |
| `GET` | `/api/kbli` & `/api/kbli/{kode}` | Pencarian & detail `1.453` kode KBLI/KLU pada graf SKOS `kbr_kbli.ttl` |
| `GET` | `/api/perda` & `/api/perda/{pemda_id}` | Daftar/detail tarif `390` Pemda dari `524` Perda PDRD (`kbr-perda-rates.ttl`, `2.107` item) |
| `POST` | `/api/reason` | Evaluasi profil + entitas `6` domain baru via Hybrid HermiT + W3C SWRL (`569` aturan) + `SPARQL SELECT` + `RP-01..RP-10` + justifikasi pasal/MK/SEMA |
| `GET` | `/api/catalog` | Peta `201` item katalog tarif/fasilitas/kewajiban/sanksi (`rule_map.json`) |
| `GET` | `/api/scenarios` | Ringkasan `15` skenario demonstrasi di `kbr_pajak_reasoning.owl` |
| `GET` | `/api/sparql/provenance` & `/api/sparql/stats` | Query & agregasi SPARQL atas `12.921` aturan |

---

## 2. Evaluasi 15 Skenario (`scripts/fase7_eval.py`)

Hasil pengujian terbaru melalui `KBRReasoningEngine.reason()` dengan arsitektur Hybrid OWL 2 + SWRL Built-ins (**`15/15` PASS**, rata-rata **`20.816,16 ms`**, maks **`37.214,08 ms`**):

| Kode | Skenario & Boundary Test | Hasil | Latensi (ms) |
|---|---|---|---|
| `TK-A2-1a` | Investasi pionir PT tepat Rp500M + SKF → Tax Holiday 100% 5 thn + Transisi 50% + Pasal 31E + PPN 11% | PASS | 15.972,77 |
| `TK-A2-1b` | Investasi pionir PT Rp1,5T + SKF → Tax Holiday 100% 7 thn + Transisi 50% | PASS | 16.140,27 |
| `TK-A2-2a` | PT Tbk saham publik 45%, ≥300 pihak, ≥183 hari + BKP Mewah → Tarif 19% + PPN 12% | PASS | 16.872,84 |
| `TK-A2-2b` | *Edge case* PT Tbk saham publik 30% (<40%) → tetap Tarif Umum 22% | PASS | 16.130,38 |
| `TK-A2-2c` | *Boundary* CV omzet tepat Rp4,8M → tetap `WajibPajakUMKM` (`PP55 0,5%`), belum PKP | PASS | 15.603,44 |
| `TK-B1` | *Boundary* CV omzet `Rp4.800.000.001` → PKP + transisi tarif umum + Pasal 31E + PPN 11% | PASS | 16.000,64 |
| `TK-B2` | PKP barang non-mewah (PPN Efektif 11%, tanpa 12% mewah) + BKP Strategis dibebaskan (`PP 49/2022`) | PASS | 16.013,89 |
| `TK-C1` | Domisili DKI + objek PBB-P2 → Tarif PBB 0,5% + kewajiban PBB | PASS | 27.284,62 |
| `TK-C2a` | Kontras MK: Spa Kesehatan Tradisional → Pengecualian PBJT (`MK-2024-19-PUU-XXII`) | PASS | 27.086,34 |
| `TK-C2b` | Kontras MK: Spa Hiburan Umum di DKI → Tarif PBJT Hiburan Khusus 40% | PASS | 27.530,16 |
| `TK-D1` | OP Penduduk DKI kendaraan ke-5 → PKB 6%, NIK-NPWP, tenggat SPT 3 bln | PASS | 19.531,60 |
| `TK-D2-E1` | Telat SPT Badan (denda Rp1jt) + Keberatan 30% & Banding 60% (`SEMA-2024-2-TUN-4`) | PASS | 16.359,77 |
| `TK-OP-MULTI` | OP Multi-Peran (`Dokter` + `Pegawai K/2` + `E-Commerce 350jt`) + PBB Surabaya `0,15%` | PASS | 37.214,08 |
| `TK-BUT-23` | `BUT` kena PPh 22% + Branch Profit Tax 20% (dilarang PP 55 & Pasal 31E) | PASS | 15.885,91 |
| `TK-PPH23` | Penerima jasa PPh 23 tanpa NPWP → Tarif 2% + Sanksi kenaikan 100% | PASS | 28.615,71 |

Seluruh hasil di atas memverifikasi keberadaan minimal 1 rantai *provenance* (`rule_id`, `source_locator`, `source_quote`, `regulasi`, `mk_refs`, `sema_refs`) pada setiap kesimpulan.

---

## 3. Artefak & Cara Menjalankan

- `backend/__init__.py`, `backend/engine.py`, `backend/main.py`, `backend/requirements.txt`, `backend/README.md`
- `scripts/fase7_eval.py`, `reports/fase7_eval_results.json`, `tests/test_api.py`
- Menjalankan server:
  ```bash
  uvicorn backend.main:app --host 0.0.0.0 --port 8000
  ```

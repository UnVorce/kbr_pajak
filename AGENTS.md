# AGENTS.md — Konteks Proyek, Arsitektur & Peta Workspace KBR Pajak

> **Ringkasan otomatis untuk setiap AI agent (`HEAD` branch `fatih-onto`: `3b4bd4c`, per `2026-12-22`).**
> **WAJIB BACA [`docs/AI_AGENT_HANDOFF.md`](docs/AI_AGENT_HANDOFF.md)** untuk detail lengkap seluruh histori, kesepakatan, skema 6 domain, CBR, dan deviasi PRD agar tidak ada miskomunikasi. Aturan ekstraksi inti `P1–P11` tetap mengacu pada `docs/AGENTS.md`.

---

## 1. Identitas Repo, Tim & Peta Branch Git

- **Repo:** `UnVorce/kbr_pajak` · **Branch aktif:** `fatih-onto` (`3b4bd4c` — sudah merge ke `main` `76c7d61` via PR #26).
- **Tim (Kelompok 2):** `L0224027` Yoeke Sekti Pertiwi (`yoeke-front`), `L0224042` Fatih Dzaki Nabhani (`fatih-onto`), `L0224045` Muhammad Darell Hylmi (`darell` / `darell-backend`). Validasi diseminasi eksternal ke **Tax Center UNS**.
- **Branch lain yang perlu diwaspadai:**
  - `origin/be-fe-integration` (`b3c87ba`) & `origin/deploy_kbr` (`6a28894`): berisi pembaruan UX FE terbaru (landing page, kredit pajak 1721-A1, jadwal bayar/lapor, hapus pemotongan 600 char CBR di `advisory.py`, `parseQuery` lock `49f4c37`, config Render 512MB + GitHub Pages), **tetapi** bercabang sebelum migrasi Pure SWRL modular `271f8a7`. Jangan asal overwrite/merge tanpa cek.
- **PERINGATAN KRITIS FOLDER (`kbr_pajak/` vs `../fatih/`):**
  - Sejak 13 Des 2026 (`271f8a7`), **`kbr_pajak/` adalah source of truth** (memuat migrasi Pure SWRL modular + `frontend/`).
  - `../fatih/` masih memakai kode 12 Des (`157` kelas / `97` SWRL / `SPARQL BIND`) — **DILARANG** menjalankan `../fatih/scripts/sync_kbr_pajak.py` ke `kbr_pajak/` karena akan menimpa kode baru!
  - `../fatih/` hanya dipakai sebagai arsip artefak berat/mentah (`kbr.sqlite`, `download-pdf/`, `download-manual/`, `llm_results/`, `chunks/pending/`, `KBR_Tracker.xlsx`), dan `../` menyimpan `PP-PUT-*.pdf`, `PRD v2.0.docx`, `priority_review_llm_draft.xlsx`, serta `forNow/`.

---

## 2. Keputusan Arsitektur yang Sudah Terkunci

1. **Konsolidasi-Lite Tanpa Riwayat Temporal:** *Event sourcing* S9 dibatalkan; sistem memakai teks terbaru (`knowledge_json/consolidated/`, 32 rantai incl. UU HPP & UU CK) + lapisan tafsir `PutusanMK` (`15`) & `SEMA_TUN` (`78`, `14` pajak).
2. **100% Komputasi di Pure W3C SWRL Modular (`0%` Python & `0%` `SPARQL BIND`):**
   - Diperbarui pada 13 Des (`271f8a7`): seluruh perhitungan tarif, koreksi fiskal, penyusutan, PPN/PPnBM, Potput, PBB-P3L, HKPD, sanksi KUP dinamis, dan deteksi+dampak `RP-01..RP-10` dipindah ke **`569` aturan W3C SWRL** di **`7` file OWL modular** (`ontology/modules/{kbr_core,mod_pph_op_21,mod_pph_badan_fiskal,mod_pph_potput_khusus,mod_ppn_ppnbm,mod_pbb_pusat_daerah,mod_kup_risiko}.owl`).
   - `src/swrl_engine.py` menjalankan **Hybrid HermiT 2-Pass Fixpoint**: Pass 1 sembunyikan `swrlb:*` dari HermiT untuk validasi `OWL 2 SROIQ(D)`, eksekusi fixpoint seluruh `569` aturan langsung dari OWL, materialisasi triple `hasil*`, lalu Pass 2 HermiT bila perlu. `backend/engine.py` cukup membaca hasil lewat **`SPARQL 1.1 SELECT` murni**.
3. **Reasoner Resmi = HermiT (bukan Pellet):** Pellet gagal di OpenJDK 21 (`UnsupportedClassVersionError`).
4. **Gotcha Protégé GUI (`kbr_pajak_reasoning_PROTEGE.owl`):**
   - **JANGAN** jalankan "Start reasoner" pada `ontology/kbr_pajak_reasoning.owl` atau `kbr_pajak_tbox.owl` asli di Protégé GUI (472 dari 569 SWRL memakai `swrlb:*` sehingga HermiT melempar `IllegalArgumentException`).
   - Untuk demo HermiT di Protégé GUI (22 skenario), buka **`ontology/kbr_pajak_reasoning_PROTEGE.owl`** (untracked, berisi `97` aturan DL-safe tanpa `swrlb:*`). Untuk lihat skema murni, buka `ontology/modules/kbr_core.owl`.
5. **Pemisahan Graf Berat & Jebakan `AllDisjoint` / OWA:**
   - `12.921` aturan di `kbr-data.ttl` (`rdflib`), `127` TER di `kbr_ter_pph21.ttl`, `1.453` KBLI SKOS di `kbr_kbli.ttl`, `524` Perda / `390` Pemda (`2.107` tarif) di `kbr-perda-rates.ttl`.
   - Boolean input wajib eksplisit (OWA), dan properti berdomain `OrangPribadi` (`kelompokWilayahNPPN`, data pekerjaan OP) **tidak boleh** dikirim untuk `Badan`/`PT`/`BUT` (`AllDisjoint([OrangPribadi, Badan])`).
6. **Kontrak API v2.0.0 (`docs/API_CONTRACT_v2.md`):**
   - Prefix wajib **`/api`** (alias `/api/v1`), payload root `snake_case` (`extra="forbid"` → `422`), 2 mode rekonsiliasi (`rekonsiliasi_spt_tahunan` benar vs `rekonsiliasi_mode_prd`). Angka hukum wajib ikut artefak repo (`docs/PRD_CORRECTIONS.md`), bukan angka contoh PRD.

---

## 3. Angka Acuan Terverifikasi (`HEAD 3b4bd4c`)

- **Korpus & Rules:** `165` regulasi pusat (`97` `active_for_rules`), `32` consolidated, `524` Perda (`390` Pemda, `2.107` tarif), `284` SetPP, `15` MK, `78` SEMA (`14` pajak), `59` file `pph_op/` (belum di-merge), **`12.921` aturan atomik** (`PER-DJP-2015-17` dikarantina).
- **Ontologi (`ontology/ontology_build_report.json` v2.0.0):** **`271` kelas**, **`51` object props**, **`406` data props**, **`569` SWRL**, **`716` TBox / `758` reasoning individu** (`201` katalog `rule_map.json`, `22` skenario uji).
- **CBR (B4.1–B4.3):**
  - **API & UI (`backend/advisory.py`) MASIH TAHAP 1** (`0,70 BM25 + 0,20 klaster + 0,10 regulasi` atas `284` putusan) — sesuai keputusan user 12 Des, **jangan ubah BE/UI ke formula penuh** tanpa instruksi baru.
  - **Dataset Freeze & Evaluasi Offline:** `annotations_v1_final.json` versi `1.1-final` (**53 diterima, 7 ditolak**, taksonomi v1.1 `28` KOR / `13` FK / `7` BUKTI, AI-assisted `Gemini 4 Hydrogen XHigh` vs `DeepSeek V4.1 Flash #max` + review manusia + 9 PDF manual). Evaluasi `eval_cbr_full.py`: **P@3 = 0,8000** (20 kueri, gate `>= 0,60` LOLOS) & **0,9811** (LOO 53 kasus), memakai IDF-weighted Jaccard karena `FK_SURAT_KEPUTUSAN` muncul di 45/53 kasus.
- **Kode & Tes:** `src/` (`20` file), `scripts/` (`46` file), `backend/`, `frontend/` (Vite + React 19 + TS + Tailwind v4), `tests/` (`22` file, **`187` tes terkumpul**), `smoke_test.py` (`89` cek), `fase7_eval.py` (`15/15` PASS).

---

## 4. Batasan & Kebersihan Git

- **Anomali tetap:** `PER-DJP-2015-17` dikarantina (`#A7`), `PMK-2008-253` PDF awal tidak ada di BPK, `1770 S/SS` → `PERLU_VERIFIKASI`, PBB Kota Bandung tarif umum `null`, Coretax hanya `54` KAP/KJS, limitasi CBR (53/60, tanpa Cohen's κ manusia, 20 kueri masih draf AI).
- **Git:** **JANGAN** `git add .` sembarangan; `/AGENTS.md` (file ini) di-ignore di `.gitignore:28`, `docs/AGENTS.md` tetap ter-track, dan `ontology/kbr_pajak_reasoning_PROTEGE.owl` saat ini untracked lokal.

---

## 5. Perintah Harian (`Makefile` dari root `kbr_pajak/`)

- `make api` · `cd frontend && npm run dev` (atau `npm run mock`)
- `make test` (`187` tes) · `make test-api` · `make smoke` (`89` cek) · `make bench`
- Rebuild ontologi: `python3 scripts/fase5_ontology.py build && python3 scripts/fase7_eval.py`
- Rebuild TER/KBLI/Perda: `python3 scripts/fase_step_b.py && python3 scripts/fase_step_c.py`
- Reproduksi CBR: `python3 scripts/freeze_cbr_annotations.py && python3 scripts/eval_cbr_full.py`

# PajakKu Frontend (Vite + React + TypeScript + Tailwind CSS + TanStack Query)

Aplikasi Single-Page Application (SPA) sistem pakar prosedur dan mitigasi risiko perpajakan Indonesia. Dirancang agar **100% selaras dengan prototipe `frontend/ui.html`** sekaligus **terhubung langsung ke backend FastAPI + HermiT Reasoner (`kbr_pajak/backend/main.py`)**.

## Struktur Direktori

```text
kbr_pajak/frontend/
├── index.html                 # Entry HTML + font Plus Jakarta Sans & IBM Plex Mono
├── vite.config.ts             # Proxy /api/* -> http://127.0.0.1:8000
├── mock/server.mjs            # Mock server ringan (zero-dep) di port 8000
├── scripts/gen-sources.mjs    # Periksa glosarium terhadap korpus + bangkitkan data sumber (npm run gen:sources)
└── src/
    ├── main.tsx               # Bootstrap React 19
    ├── App.tsx                # QueryClientProvider + router 5 langkah (+ gerbang NeedProfile)
    ├── state.tsx              # Konteks profil, rute hash, mode audit, skenario CQ, integrasi Perda/KBLI/HermiT
    ├── index.css              # Tema Tailwind v4 (palet Burgundy/Wine/Mist), teks minimal 13px
    ├── api/                   # types.ts (kontrak), client.ts (fetch), hooks.ts (TanStack Query)
    ├── lib/
    │   ├── data.ts            # Katalog RP-01..RP-10, 6 kasus CBR (mode offline), dokumen provenance
    │   ├── tax.ts             # Kalkulator lokal, profil kosong, kesiapan hasil (profileReady)
    │   ├── topics.ts          # Situasi awal + 9 topik pajak opsional (modul adaptif Langkah 1)
    │   ├── glossary.ts        # 51 istilah: pengertian + dasar hukum (dicek terhadap korpus)
    │   ├── docSources.ts      # Pemuat malas tautan dokumen resmi + unduh kutipan
    │   ├── docSources.json    # (dibangkitkan) tautan peraturan.bpk.go.id per dokumen
    │   ├── glossaryQuotes.json# (dibangkitkan) teks pasal untuk rujukan glosarium
    │   ├── cqScenarios.ts     # 20 CQ sebagai skenario uji + centang otomatis
    │   ├── derive.ts          # Profil -> ReasonRequest tanpa menyentuh state (dipakai panel Uji CQ)
    │   └── mapping.ts         # Satu pintu pemetaan state UI -> ReasonRequest backend
    └── components/
        ├── ui.tsx             # Komponen dasar (Card, Btn, SearchSelect/combobox, MoneyField, Modal aksesibel)
        ├── audit.tsx          # Mode audit: Tech, CqTag, LocButton, AuditSwitch
        ├── info.tsx           # InfoBtn (ikon i) dan TermChips
        ├── Define.tsx         # Dialog penjelasan istilah, SourceActions, isi modal dasar hukum
        ├── missing.tsx        # Daftar isian wajib yang bisa diklik (gerbang tipis)
        ├── Layout.tsx         # Header, stepper, banner skenario, landing, footer, NeedProfile
        ├── Step1Assessment.tsx# Langkah 1: domisili, pekerjaan/usaha, topik, cek kepatuhan
        ├── step1/             # SituationPicker, TopicsCard, ExtraJobs, ResultPanel, options
        ├── Steps2To6.tsx      # Langkah 2-5: skema, kewajiban, putusan (CBR), Coretax
        └── CqPage.tsx         # Panel "Uji 20 CQ" (#/uji-cq)
```

## Cara Menjalankan

### 1. Menjalankan bersama Backend Asli (FastAPI + HermiT)
Terminal 1 (Backend):
```bash
cd kbr_pajak
uvicorn backend.main:app --host 127.0.0.1 --port 8000 --reload
```
Terminal 2 (Frontend):
```bash
cd kbr_pajak/frontend
npm run dev
```
Buka `http://localhost:5173`. Badge di kanan atas akan menampilkan **`API HermiT Aktif`**.

### 2. Menjalankan dengan Mock Server (Tanpa Python / Java)
Jika sedang mengerjakan UI tanpa menyalakan FastAPI/HermiT:
```bash
cd kbr_pajak/frontend
npm run mock   # terminal 1 (jalan di http://127.0.0.1:8000)
npm run dev    # terminal 2 (jalan di http://localhost:5173)
```

### 3. Build Produksi
```bash
cd kbr_pajak/frontend
npm run build
```

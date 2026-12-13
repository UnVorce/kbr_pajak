# PajakKu Frontend (Vite + React + TypeScript + Tailwind CSS + TanStack Query)

Aplikasi Single-Page Application (SPA) sistem pakar prosedur dan mitigasi risiko perpajakan Indonesia. Dirancang agar **100% selaras dengan prototipe `frontend/ui.html`** sekaligus **terhubung langsung ke backend FastAPI + HermiT Reasoner (`kbr_pajak/backend/main.py`)**.

## Struktur Direktori

```text
kbr_pajak/frontend/
├── index.html                 # Entry HTML + font Plus Jakarta Sans & IBM Plex Mono
├── vite.config.ts             # Proxy /api/* -> http://127.0.0.1:8000 (strip prefix /api)
├── mock/server.mjs            # Mock server ringan (zero-dep) di port 8000
└── src/
    ├── main.tsx               # Bootstrap React 19
    ├── App.tsx                # QueryClientProvider + router 6 tahap + sesi auth
    ├── state.tsx              # Context profil, integrasi Perda/KBLI/HermiT, localStorage
    ├── index.css              # Tema Tailwind v4 (palet Burgundy/Wine/Mist)
    ├── api/
    │   ├── types.ts           # Kontrak TypeScript (TaxpayerProperties, ReasonRequest, ReasonResponse)
    │   ├── client.ts          # Fetch wrapper untuk seluruh endpoint FastAPI
    │   └── hooks.ts           # TanStack Query hooks + in-memory caching
    ├── lib/
    │   ├── data.ts            # Katalog RP-01..RP-10, 6 kasus CBR, 8 dokumen provenance, 16 Pemda fallback
    │   ├── tax.ts             # Kalkulator TER PP 58/2023, Pasal 17, Pasal 31E, PP 55, & penilaian risiko
    │   └── mapping.ts         # Satu pintu pemetaan state UI -> ReasonRequest backend
    └── components/
        ├── ui.tsx             # Komponen dasar (Card, Btn, Pill, Seg, Range, Check, Modal)
        ├── AuthView.tsx       # Masuk, Daftar, Demo Orang Pribadi, & Demo Badan Usaha
        ├── Layout.tsx         # Header, indikator koneksi API HermiT, Hero 4 pilar, Stepper 6 tahap, Footer
        ├── Step1Assessment.tsx# Tahap 1: Profil OP/Badan, 524 Perda, KBLI, TER, PBB-P2, HermiT & Risiko
        └── Steps2To6.tsx      # Tahap 2-6: Komparasi 3 Skema, Kalender, CBR, Playbook Coretax, Provenance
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

# Cara Menjalankan Aplikasi KBR Pajak (BE-FE Integration)

Panduan lengkap untuk menjalankan sistem pakar perpajakan dengan integrasi Backend (FastAPI + HermiT Reasoner) dan Frontend (React + Vite).

---

## Prerequisites

Pastikan sudah terinstall:

| Software | Versi Minimum | Cara Cek |
|----------|---------------|----------|
| **Python** | 3.10+ | `python --version` |
| **Java JRE/JDK** | 11+ | `java -version` |
| **Node.js** | 16+ | `node --version` |
| **npm** | 7+ | `npm --version` |
| **Git** | Any | `git --version` |

> **Catatan:** Java diperlukan untuk HermiT Reasoner (OWL inference engine).

---

## 1. Clone & Checkout Branch

```bash
git clone https://github.com/UnVorce/kbr_pajak.git
cd kbr_pajak
git checkout be-fe-integration
```

---

## 2. Setup Backend

### Install Dependencies

```bash
cd backend
pip install -r requirements.txt
cd ..
```

### Setup Environment (Opsional)

Backend sudah memiliki konfigurasi default yang bisa langsung dipakai. Jika ingin custom:

```bash
# Copy template .env
cp .env.example .env

# Edit .env sesuai kebutuhan:
# - KBR_CORS_ORIGINS: origin frontend yang diizinkan
# - KBR_WORKERS: jumlah worker uvicorn
# - dll.
```

**Default values** (jika `.env` tidak ada):
- Port: `8000`
- CORS: `*` (allow all origins untuk development)
- Workers: `1`

---

## 3. Setup Frontend

### Install Dependencies

```bash
cd frontend
npm install
```

### Setup Environment (Opsional)

Frontend juga sudah memiliki konfigurasi default:

```bash
# Copy template .env (opsional)
cp .env.example .env
```

**Default values**:
- API URL: `/api` (di-proxy ke backend via Vite)
- Proxy Target: `http://127.0.0.1:8000`

---

## 4. Run Aplikasi

### Metode 1: Dua Terminal (Recommended)

**Terminal 1 - Backend:**
```bash
# Di root folder kbr_pajak
uvicorn backend.main:app --host 127.0.0.1 --port 8000
```

Output yang diharapkan:
```
INFO:     Started server process [xxxx]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
```

**Terminal 2 - Frontend:**
```bash
# Di folder kbr_pajak/frontend
cd frontend
npm run dev
```

Output yang diharapkan:
```
VITE v8.3.8  ready in xxxx ms
➜  Local:   http://localhost:5173/
➜  Network: use --host to expose
```

### Metode 2: Background Processes (Linux/Mac)

```bash
# Backend
uvicorn backend.main:app --host 127.0.0.1 --port 8000 &

# Frontend
cd frontend && npm run dev &
```

### Metode 3: Docker Compose (Coming Soon)

```bash
docker-compose up
```

---

## 5. Akses Aplikasi

### Frontend (UI)
Buka browser: **http://localhost:5173**

Fitur yang tersedia:
- ✅ Dashboard asesmen pajak
- ✅ Form input Wajib Pajak (OP/Badan)
- ✅ Reasoning HermiT (komparasi 3 skema)
- ✅ Rekomendasi mitigasi risiko
- ✅ Kalender tenggat pajak
- ✅ Case-Based Reasoning (CBR)
- ✅ Playbook Coretax
- ✅ Provenance legal basis

**Badge Status:** Di kanan atas akan muncul badge **"API HermiT Aktif"** (hijau) jika backend terhubung.

### Backend (API)
- **Swagger UI:** http://127.0.0.1:8000/api/docs
- **Health Check:** http://127.0.0.1:8000/api/health
- **OpenAPI JSON:** http://127.0.0.1:8000/api/openapi.json

---

## 6. Test Endpoints

### Via Browser
Buka Swagger UI: http://127.0.0.1:8000/api/docs

### Via cURL

**Health Check:**
```bash
curl http://127.0.0.1:8000/api/health
```

**Options (Dropdown Data):**
```bash
curl http://127.0.0.1:8000/api/options
```

**Reasoning (Full Inference):**
```bash
curl -X POST http://127.0.0.1:8000/api/reason \
  -H "Content-Type: application/json" \
  -d '{
    "wp_id": "TEST-001",
    "wp_kind": "OrangPribadi",
    "tahun_pajak": 2026,
    "pemda_id": "KOTA_BANDUNG",
    "pekerjaan_utama": {
      "nama": "Software Developer",
      "jenis": "PEGAWAI_TETAP",
      "gaji_bulanan": 10000000,
      "omzet_tahunan": 120000000
    },
    "is_kawin": true,
    "has_jumlah_tanggungan": 2,
    "is_penduduk_indonesia": true,
    "is_subjek_luar_negeri": false,
    "has_omzet_tahunan": 120000000
  }'
```

> **Catatan:** Endpoint `/api/reason` membutuhkan waktu 6-7 detik (HermiT inference).

---

## 7. Troubleshooting

### Backend tidak bisa start

**Error: `ModuleNotFoundError: No module named 'owlready2'`**
```bash
pip install -r backend/requirements.txt
```

**Error: `java.lang.NoClassDefFoundError` atau Java tidak ditemukan**
- Install Java JRE/JDK: https://www.oracle.com/java/technologies/downloads/
- Atau via package manager:
  - Ubuntu/Debian: `sudo apt install default-jre`
  - Mac: `brew install openjdk`
  - Windows: Download dari Oracle

**Error: Port 8000 sudah dipakai**
```bash
# Cari process yang pakai port 8000
lsof -i :8000  # Linux/Mac
netstat -ano | findstr :8000  # Windows

# Kill process atau ganti port
uvicorn backend.main:app --port 8001
```

### Frontend tidak bisa start

**Error: `npm ERR! ENOENT: no such file or directory`**
```bash
cd frontend
npm install
```

**Error: Port 5173 sudah dipakai**
- Vite akan otomatis pakai port lain (5174, 5175, dst.)
- Atau manual set: `npm run dev -- --port 3000`

### HermiT Reasoner lambat

Ini **behavior normal**:
- First reasoning: ~6-7 detik (load ontology + inference)
- Subsequent requests: ~20-50ms (cached)

Untuk mempercepat:
- Pastikan `KBR_WARMUP=1` di `.env` (backend load ontology saat startup)
- Gunakan lebih banyak RAM (min 4GB untuk backend)

### CORS Error di Browser

**Error: `Access to fetch at 'http://127.0.0.1:8000/api/...' from origin 'http://localhost:5173' has been blocked`**

Solusi:
1. Pastikan backend `.env` punya:
   ```
   KBR_CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173
   ```
2. Atau pakai `*` untuk dev:
   ```
   KBR_CORS_ORIGINS=*
   ```
3. Restart backend

---

## 8. Stop Aplikasi

### Keyboard Interrupt
Di masing-masing terminal, tekan:
```
Ctrl + C
```

### Kill Process (jika background)
```bash
# Cari PID
ps aux | grep uvicorn
ps aux | grep vite

# Kill
kill <PID>
```

---

## 9. Development Mode

### Hot Reload Enabled

**Backend:**
```bash
uvicorn backend.main:app --reload
```
Backend akan restart otomatis saat ada perubahan di file `.py`.

**Frontend:**
Sudah otomatis via Vite dev server.

### Mock Server (Frontend Only)

Jika ingin develop UI tanpa backend:
```bash
cd frontend
npm run mock    # Terminal 1 (mock server di port 8000)
npm run dev     # Terminal 2 (Vite dev)
```

---

## 10. Build Production

### Frontend
```bash
cd frontend
npm run build
```

Output: `frontend/dist/` (static files ready untuk deploy)

### Docker
```bash
docker-compose -f docker-compose.yml up --build
```

---

## 11. Info Penting

### File yang Tidak Di-commit
- `.env` (backend & frontend) - ignored via `.gitignore`
- `frontend/node_modules/` - ignored
- `backend/__pycache__/` - ignored

Jika clone fresh, buat `.env` dari `.env.example` atau gunakan default.

### Ontology Files
Sudah include di repo:
- `ontology/kbr_pajak_reasoning.owl` (156 kelas + 97 SWRL rules)
- `ontology/kbr_ter_pph21.ttl` (127 bracket TER)
- `ontology/kbr_kbli.ttl` (1.453 KBLI)
- `ontology/kbr-perda-rates.ttl` (390 Pemda, 524 Perda)

### Documentation
- **API Contract:** `docs/API_CONTRACT_v2.md`
- **Backend README:** `backend/README.md`
- **Frontend README:** `frontend/README.md`
- **Deployment Guide:** `docs/DEPLOYMENT.md`

---

## 12. Contact & Support

Jika ada masalah:
1. Check **Backend logs** di terminal backend
2. Check **Browser console** (F12) untuk error frontend
3. Check **Network tab** (F12) untuk API request errors
4. Buka issue di GitHub atau hubungi tim

---

**Happy Coding! 🚀**

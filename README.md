# Mandi Gate Pass Generator

A Progressive Web App (PWA) for generating Mandi Gate Passes with React + Vite frontend and Python FastAPI backend. Supports PDF/DOCX generation, alignment-verified printing, and silent direct-to-printer output for Windows-connected printers (including host-based printers like HP LaserJet M1005).

## Features

- **Gate pass generation** — PDF and DOCX output with 21-cell grid (3 columns × 7 rows)
- **Precision alignment** — Matches reference PDF (`GurminderSingh.pdf`) within ±0.25 pt
- **Calibri 9pt font** — Registered via TTF for exact text rendering
- **Silent printing** — Renders PDF to bitmap at printer DPI and sends via Windows GDI; works on host-based printers where raw PDF bytes fail
- **Printer discovery** — Lists available Windows printers via the API
- **Test alignment** — Generate numbered test blocks (1–21) at exact cell positions for verifying against pre-printed sheets
- **PWA** — Installable on iPhone (Safari) and Android (Chrome), works offline after first load

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React + Vite (PWA-ready) |
| Backend | Python FastAPI |
| PDF Generation | ReportLab + Calibri TTF |
| PDF Rendering | PyMuPDF |
| Windows Printing | pywin32 (GDI via `CreateDC`/`StretchBlt`) |

## Quick Start

### Prerequisites
- Windows 10/11
- Python 3.10+
- Node.js + npm
- Physical printer connected to the Windows host (for silent printing)

### 1. Clone
```powershell
git clone <repo-url>
cd "BMR App"
```

### 2. Backend
```powershell
cd backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -m pip install pywin32
cd venv\Scripts
python pywin32_postinstall.py -install
cd ..\..
python main.py
# Runs on http://0.0.0.0:8000
```

### 3. Frontend
```powershell
cd frontend
npm install
npm run dev
# Runs on http://0.0.0.0:3000
```

### 4. Access
Open `http://YOUR_PC_IP:3000` from your phone on the same WiFi, or `http://localhost:3000` locally.

## Project Structure

```
BMR App/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   ├── document.py    # Doc/PDF generation endpoints
│   │   │   └── print.py       # Print endpoints (PDF, silent print, printers, test-align)
│   │   ├── models/schemas.py  # Pydantic request/response models
│   │   ├── services/
│   │   │   ├── document_generator.py
│   │   │   ├── pdf_generator.py     # Calibri-based PDF grid generation
│   │   │   └── direct_print.py      # GDI bitmap printing for host-based printers
│   │   └── __init__.py
│   ├── main.py                # FastAPI entry point
│   └── requirements.txt
├── frontend/
│   ├── public/
│   │   ├── config.json        # Dropdown configuration (mandis, varieties, firms, colors)
│   │   └── manifest.webmanifest
│   ├── src/
│   │   ├── App.jsx            # Main React component
│   │   ├── main.jsx
│   │   └── index.css
│   ├── package.json
│   └── vite.config.js
├── RELEASE_NOTES.md           # Changelog for each release
├── SETUP_GUIDE.md             # Detailed deployment guide (phone access, firewall, troubleshooting)
├── GurminderSingh.pdf         # Reference PDF (21-cell grid, alignment target)
├── Sampl.pdf                  # Reference PDF sample
├── Sample.doc                 # Reference DOC sample
├── start_app.bat              # Windows startup script
└── serve_production.py        # Production server script
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/document/config` | Get dropdown config |
| POST | `/api/document/generate-pdf` | Generate PDF gate pass |
| POST | `/api/document/generate-docx` | Generate Word document |
| POST | `/api/print/pdf` | Get PDF for browser print |
| POST | `/api/print/silent-print` | Direct to Windows printer (GDI bitmap) |
| POST | `/api/print/silent-print-pdf` | Alias for silent-print |
| POST | `/api/print/silent-print-raw` | Alias for silent-print |
| GET | `/api/print/printers` | List available Windows printers |
| POST | `/api/print/test-align` | Generate numbered test blocks (1–21) |

## Silent Print Requirements

Silent printing requires the backend to run on the **same Windows machine** as the physical printer. It does not work with "Microsoft Print to PDF" — a real physical printer (e.g. HP LaserJet M1005) is required.

## Documentation

- **[SETUP_GUIDE.md](./SETUP_GUIDE.md)** — Full deployment guide: installation, firewall config, phone access (PWA), config, troubleshooting
- **[RELEASE_NOTES.md](./RELEASE_NOTES.md)** — Release history and changes

## License

MIT

# Release Notes — Mandi Gate Pass Generator

## v1.1.0 — PDF Alignment & Silent Printing

### What changed

#### Fixed page size to match reference PDF (Letter vs A4)
- Changed page size from A4 (595×842 pt) to US Letter (612×792 pt) in both `backend/app/services/pdf_generator.py` and `backend/app/api/print.py` to match `GurminderSingh.pdf` exactly.
- All 21 cell positions (3 columns × 7 rows) remain correctly aligned at ±0.25 pt against the reference span-level specs.
- Baseline calibration (`y_base = PAGE_HEIGHT - ASCENDER - target_top`) is unchanged — text positioning is unaffected by the page size change since `PAGE_HEIGHT` cancels out of the formula.

#### Fixed GDI printing crash on host-based printers
- Fixed `win32gui.CreateDC` call in `backend/app/services/direct_print.py` — was passing 4 arguments; the function accepts exactly 3. This caused `TypeError: function takes exactly 3 arguments (4 given)` on every silent print attempt.
- Silent printing now renders each PDF page to a bitmap at printer resolution and draws it through the printer GDI device context (`StartDoc`/`StartPage`/`StretchBlt`), which works on host-based printers (e.g. HP LaserJet M1005) where raw PDF bytes fail.

#### Verified endpoints
All print API endpoints under `/api/print` are functional:
- `POST /pdf` — generate and download PDF
- `POST /pdf-base64` — generate PDF as base64
- `GET /printers` — list available Windows printers (detects HP LaserJet M1005)
- `POST /silent-print` — render + send to physical printer via GDI
- `POST /silent-print-pdf` — alias for silent-print
- `POST /silent-print-raw` — alias for silent-print
- `POST /test-align` — generate numbered test blocks (1–21) at exact cell positions for alignment verification against pre-printed sheets

#### Frontend
- `frontend/src/App.jsx` is already wired to the new print endpoints (`/api/print/printers`, `/api/print/silent-print`, `/api/print/pdf`) — no changes required.

### Files modified
- `backend/app/services/pdf_generator.py` — page size A4 → LETTER
- `backend/app/api/print.py` — page size A4 → LETTER in `/test-align` endpoint
- `backend/app/services/direct_print.py` — fixed `CreateDC` argument count

### Prerequisites
- Backend must run on the same Windows machine as the physical printer for silent printing
- Required Python packages: `reportlab`, `pymupdf`, `pywin32`

# Plan: Match GurminderSingh.pdf Formatting + Fix Silent Print

## Goal
1. Calibrate `pdf_generator.py` to match `GurminderSingh.pdf` exactly (margins, cell positions, font, line height) so block-wise printing alignment is correct.
2. Fix `/silent-print` so it actually prints to a physical HP LaserJet M1005 (USB001), not just returns HTTP 200.

## Reference files
- `D:\Github\BMR App\GurminderSingh.pdf` — target block-wise format (114KB)
- `D:\Github\BMR App\Sampl.pdf` — current calibration reference (113KB)
- `D:\Github\BMR App\backend\app\services\pdf_generator.py` — generator to update
- `D:\Github\BMR App\backend\app\api\print.py` — silent-print endpoints to fix
- `D:\Github\BMR App\backend\app\services\direct_print.py` — partial GDI print service (unfinished)

## Known current state (pdf_generator.py)
- A4 page, left=34pt, top=43pt
- cell_width=195pt, cell_height=107pt
- 3 columns, 7 rows = 21 cells
- Helvetica 9pt, line_height=11pt
- Cell text: MANDI NAME, VARIETY, FRTC-{num}, VILLAGE, NO. of BAGES, firm_name, {tag} tag
- Calibrated to `Sampl.pdf`, NOT `GurminderSingh.pdf`

## Known silent print failures (tested)
| Method | Result |
|--------|--------|
| `print /d:"printer" file.txt` (cmd) | ✅ Prints |
| `print /d:"printer" file.pdf` | ❌ "Unable to initialize device" |
| GDI `TextOut()` via win32ui | ✅ API success, ❌ nothing physically prints |
| Raw PCL via WritePrinter | ✅ API success, ❌ nothing physically prints |
| ShellExecute "print"/"printto" on PDF | ❌ Error 31 |
| PowerShell Start-Process -Verb PrintTo | ❌ No app associated |

## Tasks (in order)

### 1. Extract GurminderSingh.pdf exact coordinate specs
**Owner:** Implementation agent
**Tool:** PyMuPDF (`fitz`) or pdfplumber on `D:\Github\BMR App\GurminderSingh.pdf`
**Output needed:**
- Page size
- Left margin (points)
- Top margin (points)
- Cell width (points) / column X positions
- Cell height (points) / row Y positions
- Font name and size
- Line height between text lines
- Number of rows/columns (confirm 7×3=21)
- Text content per cell line

Save extracted specs to `D:\Github\BMR App\.kilo/plans/gurminder_specs.json` (or inline comment in pdf_generator.py).

### 2. Update pdf_generator.py to match GurminderSingh.pdf exactly
**File:** `backend/app/services/pdf_generator.py`
**Changes:**
- Replace hardcoded margins/cell dims with values extracted from GurminderSingh.pdf
- Match font name/size, line height
- Keep 7×3 grid (21 cells)
- Keep cell text content mapping (FRTC prefix, firm_name, tag_color)
- Preserve `save_pdf()` function
- Do NOT change API contract (input: `MandiDocumentRequest`, output: `bytes`)

**Risk:** Wrong coordinates → labels print in wrong block/outside block on pre-printed sheets.

### 3. Fix silent printing for physical printers
**File:** `backend/app/api/print.py`
**Approach:** Use subprocess `print` command (proven working for text). For PDFs with exact formatting, convert PDF to image or use a PDF viewer CLI.
**Options (pick one):**
- **Option A (recommended):** Generate PDF → convert to image (pdf2image/Pillow) → print image via `print` command with a registered image handler, OR use SumatraPDF CLI if installed.
- **Option B:** Fix GDI `win32ui` drawing by using the correct printer DC mapping mode and ensuring `StartDocPrinter`/`StartPagePrinter` are paired correctly with GDI calls (current GDI code sends to printer DC but spooler may not render).
- **Option C:** Use `print` command on a text-only file (loses exact formatting — NOT acceptable for block-wise sheets).

**Requirement:** The printed output must match GurminderSingh.pdf layout exactly (same margins/positions), so the PDF/image must be rendered before printing.

**Add new endpoint:** `/silent-print-pdf` — renders PDF and sends to physical printer via a working method.

### 4. Add alignment verification endpoint
**Endpoint:** `/print/test-align` — generates a test PDF with numbered blocks (1-21) at exact GurminderSingh positions so user can verify alignment against pre-printed sheets.

### 5. Validation
- Generate PDF and visually compare against GurminderSingh.pdf (overlay/diff)
- Print test page to HP LaserJet M1005 and verify blocks land on pre-printed sheet correctly
- Verify silent print endpoint returns success AND physical paper comes out

## Success criteria
- `generate_pdf()` output visually identical to GurminderSingh.pdf layout (margins ±1pt, cell positions exact)
- Silent print to HP LaserJet M1005 produces physical printout matching block-wise sheet alignment
- No HTTP 500 on `/silent-print` or `/silent-print-pdf` when printer is connected

## Out of scope
- Web deployment (nginx, HTTPS, authentication)
- Mobile app (PWA already handled)
- DOCX generation changes (unless formatting also needs GurminderSingh match)

## Next step
Implementation agent: start with Task 1 (extract specs from GurminderSingh.pdf).
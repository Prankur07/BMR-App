from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from app.models.schemas import MandiDocumentRequest
from app.services.pdf_generator import generate_pdf
from app.services.direct_print import print_pdf_to_printer
from pydantic import BaseModel, Field
from typing import Optional
import base64
import tempfile
import os

router = APIRouter()


class PrintRequest(BaseModel):
    data: MandiDocumentRequest
    copies: int = Field(default=1, ge=1, le=100)
    printer_name: Optional[str] = None


class AlignBlock(BaseModel):
    number: int
    x: float
    y: float


@router.post("/pdf")
async def get_print_pdf(request: PrintRequest):
    try:
        pdf_bytes = generate_pdf(request.data)
        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"inline; filename=Mandi_Gate_Pass_{request.data.mandi_name.replace(' ', '_')}.pdf",
                "X-Copies": str(request.copies)
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/pdf-base64")
async def get_print_pdf_base64(request: PrintRequest):
    try:
        pdf_bytes = generate_pdf(request.data)
        return {
            "pdf_base64": base64.b64encode(pdf_bytes).decode('utf-8'),
            "copies": request.copies,
            "filename": f"Mandi_Gate_Pass_{request.data.mandi_name.replace(' ', '_')}.pdf"
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/printers")
async def get_printers():
    printers = [
        {"name": "Default Printer", "is_default": True},
        {"name": "PDF Printer", "is_default": False},
    ]

    # Try to get actual printers on Windows
    try:
        import win32print
        printer_list = win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL | win32print.PRINTER_ENUM_CONNECTIONS)
        printers = []
        default_printer = win32print.GetDefaultPrinter()
        for printer_info in printer_list:
            name = printer_info[2]
            printers.append({
                "name": name,
                "is_default": name == default_printer
            })
    except ImportError:
        pass
    except Exception:
        pass

    return {
        "printers": printers,
        "note": "Printer detection requires backend running on the same machine as the printer. For web deployment, use browser print dialog."
    }


def _silent_print_pdf(pdf_bytes, request):
    """Render the PDF to a bitmap and send it to a physical printer via GDI."""
    import win32print

    printer_name = request.printer_name
    if not printer_name:
        printer_name = win32print.GetDefaultPrinter()

    print_pdf_to_printer(pdf_bytes, printer_name, request.copies)

    return {
        "success": True,
        "message": f"Sent {request.copies} copy(ies) to printer '{printer_name}'",
        "printer": printer_name,
        "copies": request.copies,
    }


@router.post("/silent-print")
async def silent_print(request: PrintRequest):
    """
    Silent print directly to a local physical printer (Windows only).
    Renders the PDF to a bitmap at printer resolution and draws it through
    the printer GDI device context, which works on host-based printers
    (e.g. HP LaserJet M1005) where raw PDF bytes fail.
    """
    try:
        pdf_bytes = generate_pdf(request.data)
        return _silent_print_pdf(pdf_bytes, request)
    except ImportError:
        raise HTTPException(status_code=500, detail="pywin32/PyMuPDF not available. Install pywin32 and pymupdf.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Silent print failed: {str(e)}")


@router.post("/silent-print-pdf")
async def silent_print_pdf(request: PrintRequest):
    """
    Silent print that renders the PDF to an image before sending it to the
    physical printer via GDI. Guarantees the printed output matches the PDF
    layout exactly on non-PostScript (host-based) printers.
    """
    try:
        pdf_bytes = generate_pdf(request.data)
        return _silent_print_pdf(pdf_bytes, request)
    except ImportError:
        raise HTTPException(status_code=500, detail="pywin32/PyMuPDF not available. Install pywin32 and pymupdf.")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Silent print failed: {str(e)}")


@router.post("/silent-print-raw")
async def silent_print_raw(request: PrintRequest):
    """
    Alias for silent-print (kept for backwards compatibility).
    """
    return await silent_print(request)


@router.post("/test-align")
async def test_align(request: PrintRequest):
    """
    Generate a test PDF with numbered blocks (1-21) at the exact GurminderSingh
    cell positions, for verifying alignment against pre-printed sheets.
    Returns the PDF as a downloadable file.
    """
    try:
        from reportlab.lib.pagesizes import LETTER
        from reportlab.lib.colors import HexColor
        from reportlab.pdfgen import canvas
        from io import BytesIO

        PAGE_WIDTH, PAGE_HEIGHT = LETTER
        LEFT_MARGIN = 34
        TOP_MARGIN = 43
        CELL_WIDTH = 195
        CELL_HEIGHT = 108.8
        LINE_HEIGHT = 11
        ASCENDER = 6.75
        COLUMNS = 3
        ROWS = 7

        COL_X = [LEFT_MARGIN + i * CELL_WIDTH for i in range(COLUMNS)]
        ROW_Y = [TOP_MARGIN + i * CELL_HEIGHT for i in range(ROWS)]

        buffer = BytesIO()
        c = canvas.Canvas(buffer, pagesize=LETTER)
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(HexColor('#000000'))

        block_no = 1
        for row_idx in range(ROWS):
            for col_idx in range(COLUMNS):
                x = COL_X[col_idx]
                target_top = ROW_Y[row_idx]
                y_base = PAGE_HEIGHT - ASCENDER - target_top
                # Center the block number in the cell
                cx = x + CELL_WIDTH / 2
                cy_top = target_top + CELL_HEIGHT / 2
                cy = PAGE_HEIGHT - ASCENDER - cy_top
                c.drawCentredString(cx, cy, str(block_no))
                block_no += 1

        c.save()
        buffer.seek(0)
        pdf_bytes = buffer.read()

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "inline; filename=Test_Align_Blocks_1_21.pdf"
            }
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

import ctypes
from ctypes import wintypes
import fitz
import win32gui
import win32ui
import win32print
import win32con

user32 = ctypes.windll.user32
gdi32 = ctypes.windll.gdi32


class BITMAPINFOHEADER(ctypes.Structure):
    _fields_ = [
        ("biSize", wintypes.DWORD),
        ("biWidth", wintypes.LONG),
        ("biHeight", wintypes.LONG),
        ("biPlanes", wintypes.WORD),
        ("biBitCount", wintypes.WORD),
        ("biCompression", wintypes.DWORD),
        ("biSizeImage", wintypes.DWORD),
        ("biXPelsPerMeter", wintypes.LONG),
        ("biYPelsPerMeter", wintypes.LONG),
        ("biClrUsed", wintypes.DWORD),
        ("biClrImportant", wintypes.DWORD),
    ]


class BITMAPINFO(ctypes.Structure):
    _fields_ = [("bmiHeader", BITMAPINFOHEADER), ("bmiColors", ctypes.c_byte * 0)]


def _pixmap_to_dib(hdc, pix):
    """Copy a PyMuPDF pixmap (RGB, top-down) into a GDI DIB section."""
    w, h = pix.width, pix.height
    samples = pix.samples
    pix_stride = pix.stride
    row_bytes = w * 3  # 24-bit RGB row width
    dib_stride = ((row_bytes + 3) // 4) * 4  # DIB rows are 4-byte aligned

    bmi = BITMAPINFO()
    bmi.bmiHeader.biSize = ctypes.sizeof(BITMAPINFOHEADER)
    bmi.bmiHeader.biWidth = w
    bmi.bmiHeader.biHeight = -h  # top-down DIB
    bmi.bmiHeader.biPlanes = 1
    bmi.bmiHeader.biBitCount = 24
    bmi.bmiHeader.biCompression = 0  # BI_RGB

    bits_ptr = ctypes.c_void_p()
    hbmp = gdi32.CreateDIBSection(
        hdc, ctypes.byref(bmi), 0, ctypes.byref(bits_ptr), None, 0
    )
    if not hbmp or not bits_ptr:
        raise RuntimeError("CreateDIBSection failed")

    base = bits_ptr.value
    for y in range(h):
        src = samples[y * pix_stride : y * pix_stride + row_bytes]
        dst = ctypes.c_void_p(base + y * dib_stride)
        ctypes.memmove(dst, src, row_bytes)

    return hbmp


def print_pdf_to_printer(pdf_bytes, printer_name, copies=1):
    """Print a PDF to a physical Windows printer using GDI.

    Renders the PDF page to a bitmap at the printer resolution and draws it to
    the printer device context via StartDoc/StartPage/StretchBlt. This produces
    physical output on GDI/host-based printers (e.g. HP LaserJet M1005) where
    raw PDF bytes fail.
    """
    if copies < 1:
        copies = 1

    hprinter = win32print.OpenPrinter(printer_name)
    try:
        hdc = win32gui.CreateDC("WINSPOOL", printer_name, None)
        if not hdc:
            raise RuntimeError(f"CreateDC failed for printer '{printer_name}'")
        dc = win32ui.CreateDCFromHandle(hdc)
        try:
            dpi_x = dc.GetDeviceCaps(win32con.LOGPIXELSX)
            dpi_y = dc.GetDeviceCaps(win32con.LOGPIXELSY)

            doc = fitz.open(stream=pdf_bytes, filetype="pdf")
            try:
                page = doc[0]
                mat = fitz.Matrix(dpi_x / 72.0, dpi_y / 72.0)
                pix = page.get_pixmap(matrix=mat, alpha=False)
            finally:
                doc.close()

            hbmp = _pixmap_to_dib(hdc, pix)
            try:
                bmp = win32ui.CreateBitmapFromHandle(hbmp)
                src_hdc = win32gui.CreateCompatibleDC(hdc)
                try:
                    memdc = win32ui.CreateDCFromHandle(src_hdc)
                    memdc.SelectObject(bmp)

                    off_x = dc.GetDeviceCaps(win32con.PHYSICALOFFSETX)
                    off_y = dc.GetDeviceCaps(win32con.PHYSICALOFFSETY)

                    dc.StartDoc("Mandi Gate Pass")
                    try:
                        for _ in range(copies):
                            dc.StartPage()
                            dc.StretchBlt(
                                (off_x, off_y),
                                (pix.width, pix.height),
                                memdc,
                                (0, 0),
                                (pix.width, pix.height),
                                win32con.SRCCOPY,
                            )
                            dc.EndPage()
                    finally:
                        dc.EndDoc()
                finally:
                    win32gui.DeleteDC(src_hdc)
            finally:
                gdi32.DeleteObject(hbmp)
        finally:
            dc.DeleteDC()
    finally:
        win32print.ClosePrinter(hprinter)

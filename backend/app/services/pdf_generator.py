from reportlab.lib.pagesizes import LETTER
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from app.models.schemas import MandiDocumentRequest
from io import BytesIO

# Register Calibri to match GurminderSingh.pdf exactly (Calibri 9pt)
pdfmetrics.registerFont(TTFont('Calibri', 'C:/Windows/Fonts/calibri.ttf'))

# Page dimensions (Letter = 612 x 792 points, matches GurminderSingh.pdf)
PAGE_WIDTH, PAGE_HEIGHT = LETTER

# Specs extracted from GurminderSingh.pdf via PyMuPDF (span-level)
LEFT_MARGIN = 34      # points (measured 34.08)
TOP_MARGIN = 43       # points (measured 42.81, top-origin y of first text line)
CELL_WIDTH = 195      # points (measured column pitch 194.90-195.05)
CELL_HEIGHT = 108.8   # points (measured row pitch ~108.8)
LINE_HEIGHT = 11      # points (measured line spacing)
COLUMNS = 3
ROWS = 7
FONT_NAME = 'Calibri'
FONT_SIZE = 9

# Coordinate calibration:
# reportlab drawString(y) uses the baseline (bottom-origin). PyMuPDF reports the
# text top in top-origin. The mapping follows the normal baseline model:
#   text_top_top_origin = PAGE_HEIGHT - ASCENDER - drawString_y
# so to place the text top at top-origin T, use drawString_y = PAGE_HEIGHT - ASCENDER - T.
# ASCENDER for Calibri 9pt ~ 6.75pt (calibrated against GurminderSingh.pdf).
ASCENDER = 6.75

COL_X = [LEFT_MARGIN + i * CELL_WIDTH for i in range(COLUMNS)]
ROW_Y = [TOP_MARGIN + i * CELL_HEIGHT for i in range(ROWS)]  # top-origin y of first line per row

# Text content for each cell (7 lines)
CELL_LINES_TEMPLATE = [
    'MANDI NAME - {mandi_name}',
    'VARIETY - {variety}',
    '{field_type}-{field_number}',
    'VILLAGE - {village}',
    'NO. of BAGES - {no_of_bages}bag',
    '{firm_name}',
    '{tag_color} tag',
]


def generate_pdf(data: MandiDocumentRequest) -> bytes:
    buffer = BytesIO()

    # Create canvas directly for precise control
    c = canvas.Canvas(buffer, pagesize=LETTER)
    c.setFont(FONT_NAME, FONT_SIZE)
    c.setFillColor(HexColor('#000000'))

    cell_lines = [
        line.format(
            mandi_name=data.mandi_name,
            variety=data.variety,
            field_type=data.field_type.value,
            field_number=data.field_number,
            village=data.village,
            no_of_bages=data.no_of_bages,
            firm_name=data.firm_name,
            tag_color=data.tag_color.value,
        )
        for line in CELL_LINES_TEMPLATE
    ]

    # Draw grid of 21 cells (7 rows x 3 columns)
    for row_idx in range(ROWS):
        for col_idx in range(COLUMNS):
            x = COL_X[col_idx]
            # top-origin y of the first text line in this cell
            target_top = ROW_Y[row_idx]
            # Convert target top-origin y to reportlab bottom-origin baseline y
            y_base = PAGE_HEIGHT - ASCENDER - target_top

            for line_idx, line_text in enumerate(cell_lines):
                y = y_base - line_idx * LINE_HEIGHT
                c.drawString(x, y, line_text)

    c.save()
    buffer.seek(0)
    return buffer.read()


def save_pdf(data: MandiDocumentRequest, filepath: str) -> None:
    pdf_bytes = generate_pdf(data)
    with open(filepath, 'wb') as f:
        f.write(pdf_bytes)

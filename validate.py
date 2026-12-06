import sys
sys.path.insert(0, 'D:/Github/BMR App/backend')
from app.services.pdf_generator import generate_pdf
from app.models.schemas import MandiDocumentRequest, TagColor
import fitz

data = MandiDocumentRequest(
    mandi_name='RAISEN MANDI',
    variety='PUSA',
    frtc_number='22094(Gurminder Singh)',
    village='Simroda',
    no_of_bages=500,
    firm_name='Babu lal manoj kumar',
    tag_color=TagColor.RED,
)
pdf_bytes = generate_pdf(data)
with open('D:/Github/BMR App/test_generated.pdf', 'wb') as f:
    f.write(pdf_bytes)

gen = fitz.open('D:/Github/BMR App/test_generated.pdf')
ref = fitz.open('D:/Github/BMR App/GurminderSingh.pdf')
gp = gen[0]
rp = ref[0]

def spans(page):
    out = []
    d = page.get_text('dict')
    for block in d['blocks']:
        if block['type'] != 0:
            continue
        for line in block['lines']:
            for span in line['spans']:
                if span['text'].strip():
                    out.append((round(span['bbox'][0], 2), round(span['bbox'][1], 2),
                                round(span['bbox'][2], 2), round(span['bbox'][3], 2),
                                span['font'], round(span['size'], 2), span['text']))
    return out

gs = spans(gp)
rs = spans(rp)
print('Generated spans:', len(gs), 'Reference spans:', len(rs))
max_err = 0.0
# Compare span by span (same order)
for i, (g, r) in enumerate(zip(gs, rs)):
    gx0, gy0, gx1, gy1, gf, gs_, gt = g
    rx0, ry0, rx1, ry1, rf, rs_, rt = r
    errs = [abs(gx0 - rx0), abs(gy0 - ry0), abs(gx1 - rx1), abs(gy1 - ry1)]
    m = max(errs)
    max_err = max(max_err, m)
    if m > 1.0:
        print(f'  MISMATCH span {i}: gen={g[:4]} font={gf} size={gs_} text={gt!r}')
        print(f'           ref={r[:4]} font={rf} size={rs_} text={rt!r}  errs={errs}')
print(f'Max position error: {max_err}pt')
print('Font/size match:', all(g[4] == r[4] and g[5] == r[5] for g, r in zip(gs, rs)))
gen.close(); ref.close()

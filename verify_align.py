import fitz
doc = fitz.open('D:/Github/BMR App/test_align.pdf')
page = doc[0]
print('Page:', page.rect)
d = page.get_text('dict')
blocks = []
for block in d['blocks']:
    if block['type'] != 0:
        continue
    for line in block['lines']:
        for span in line['spans']:
            t = span['text'].strip()
            if t:
                b = span['bbox']
                blocks.append((int(t), round(b[0],2), round(b[1],2), round(b[2],2), round(b[3],2)))
blocks.sort()
print('Block -> (x0,y0,x1,y1):')
for n, x0, y0, x1, y1 in blocks:
    print(f'  {n}: x0={x0} y0={y0} x1={x1} y1={y1} center=({(x0+x1)/2:.2f}, {(y0+y1)/2:.2f})')

# Expected cell centers (top-origin)
LEFT_MARGIN=34; TOP_MARGIN=43; CELL_WIDTH=195; CELL_HEIGHT=108.8
COL_X=[LEFT_MARGIN+i*CELL_WIDTH for i in range(3)]
ROW_Y=[TOP_MARGIN+i*CELL_HEIGHT for i in range(7)]
print('\nExpected cell centers:')
block_no=1
for ri in range(7):
    for ci in range(3):
        cx=COL_X[ci]+CELL_WIDTH/2
        cy=ROW_Y[ri]+CELL_HEIGHT/2
        print(f'  block {block_no}: center=({cx:.2f},{cy:.2f}) col_x={COL_X[ci]:.2f} row_y={ROW_Y[ri]:.2f}')
        block_no+=1
doc.close()

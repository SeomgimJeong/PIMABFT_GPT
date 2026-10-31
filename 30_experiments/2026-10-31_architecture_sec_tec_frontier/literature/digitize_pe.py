"""Approximate PuDGhost BER geometric means from vector PDF circle positions.

Usage: python digitize_pe.py paper.pdf [output.json]
Requires PyMuPDF. No pixels/OCR/raw-data inference is involved. The axis labels
and marker semantics were visually checked in PDF page 12, Figures 20(c)/21.
These values are graph-derived approximations, not author-provided raw values.
"""
import hashlib,json,math,sys
from pathlib import Path
import fitz

src=Path(sys.argv[1]);page=fitz.open(src)[11]
drawings=page.get_drawings()
def white_circle(d):
    r=d['rect']
    return d.get('fill')==(1.,1.,1.) and len(d['items'])==8 and 1.<r.width<2. and abs(r.width-r.height)<.01
def circles(xmin,ymin,ymax):
    out=[]
    for idx,d in enumerate(drawings):
        r=d['rect']
        if white_circle(d) and r.x0>xmin and ymin<r.y0<ymax:
            out.append(dict(drawing_index=idx,x=(r.x0+r.x1)/2,y=(r.y0+r.y1)/2,rect=list(r)))
    return sorted(out,key=lambda x:x['x'])
def ticks(xmin,xmax,ymin,ymax):
    return sorted({d['rect'].y0 for d in drawings
        if xmin<d['rect'].x0<xmax and ymin<d['rect'].y0<ymax
        and .68<d['rect'].width<.73 and d['rect'].height==0})
def panel(name,markers,ys,logs,names):
    assert len(ys)==len(logs)
    assert len(markers)==len(names)
    # The log axis is affine in PDF y points. Use extreme labelled major ticks.
    slope=(logs[-1]-logs[0])/(ys[-1]-ys[0]);intercept=logs[0]-slope*ys[0]
    assert all(abs(slope*y+intercept-v)<1e-4 for y,v in zip(ys,logs))
    for n,m in zip(names,markers):m.update(configuration=n,BER_approx=10**(slope*m['y']+intercept))
    return dict(panel=name,major_tick_y=ys,major_tick_log10_BER=logs,markers=markers)

f20=panel('Figure 20(c): random MAJ3 screening/execution benchmark',
    circles(500,65,95),ticks(499.2,499.6,70,91),[-4,-5,-6],
    ['Base','CS-1-01','CS-1-sweep','CS-2-0','CS-2-1','CS-2-check'])
f21=panel('Figure 21, sixth subplot: GEMV MAJ3 BER',
    circles(535,520,549),ticks(533.4,533.8,520,549),[-2,-3,-4,-5,-6],
    ['Base-rand','Base-worst','CS-1','CS-2'])
result=dict(source_url='https://arxiv.org/pdf/2606.19119',
    source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),pdf_page_1based=12,
    marker_semantics='Circles are geometric means across evaluated modules; bars are medians; whiskers IQR (paper footnote 9).',
    uncertainty='Read and report at approximately two significant figures only. Coordinates encode plotted data, not new measurements. Raw distributions, conditional probabilities and MIMDRAM Pe are not inferred.',
    panels=[f20,f21])
text=json.dumps(result,indent=2)+'\n'
if len(sys.argv)>2:Path(sys.argv[2]).write_text(text)
print(text)

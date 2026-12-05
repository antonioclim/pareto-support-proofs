"""Deterministic vector illustration of two finite objective images.
The coordinates are declared mathematical examples.
Run from any directory. Requires cairosvg only for PDF/PNG conversion.
"""
from pathlib import Path
import json
import cairosvg

ROOT=Path(__file__).resolve().parent
parts=['''<svg xmlns="http://www.w3.org/2000/svg" width="160mm" height="78mm" viewBox="0 0 640 312">
<rect width="640" height="312" fill="white"/>
<g font-family="DejaVu Sans, sans-serif" font-size="12" fill="black" stroke="none">''']
def line(x1,y1,x2,y2,dash=False,width=1.3):
    parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="black" stroke-width="{width}"'+(' stroke-dasharray="5 4"' if dash else '')+'/>')
def text(x,y,s,size=12,anchor='start'):
    parts.append(f'<text x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{s}</text>')
for panel,ox,cy in [('a',43,4),('b',365,6)]:
    def P(x,y): return ox+21*x,266-21*y
    line(ox,30,ox,266);line(ox,266,ox+236,266)
    for t in range(0,11,2):
        x,y=P(t,0);line(x,y,x,y+4);text(x,y+19,str(t),11,'middle')
        x,y=P(0,t);line(x-4,y,x,y);text(x-9,y+4,str(t),11,'end')
    text(ox+110,307,'F₁',13,'middle');text(ox-20,26,'F₂',13,'middle')
    text(ox+3,26,f'({panel})',13)
    ax,ay=P(0,10);bx,by=P(10,0)
    line(ax,ay,bx,by,True)
    for j,x,y in [(1,0,10),(2,10,0)]:
        xx,yy=P(x,y);parts.append(f'<circle cx="{xx}" cy="{yy}" r="3.5" fill="black"/>')
        text(xx+(8 if j==1 else 7),yy-8,f'y{chr(0x00B9) if j==1 else chr(0x00B2)}',13)
    xx,yy=P(cy,cy);parts.append(f'<rect x="{xx-4}" y="{yy-4}" width="8" height="8" fill="black"/>')
    text(xx+9,yy-6,'y⁰',13)
    if panel=='a':
        line(*P(0,8),*P(8,0),False,1.8)
        text(ox+65,61,'λ = (1/2, 1/2)',12)
        text(ox+25,230,'supportable',12)
    else:
        dx,dy=P(5,5)
        parts.append(f'<polygon points="{dx},{dy-5} {dx+5},{dy} {dx},{dy+5} {dx-5},{dy}" fill="white" stroke="black" stroke-width="1.4"/>')
        line(dx,dy,xx,yy,False,1.6)
        text(dx-8,dy+18,'ȳ = (5,5)',12,'end')
        text(ox+58,59,'nondominated,',12)
        text(ox+58,76,'unsupported',12)
        text(ox+20,222,'a = (1,1);  η = 1',12)
        text(ox+20,240,'q = (1/2, 1/2)',12)
parts.append('</g></svg>')
svg='\n'.join(parts)
(ROOT/'Fig1.svg').write_text(svg)
cairosvg.svg2pdf(bytestring=svg.encode(),write_to=str(ROOT/'Fig1.pdf'))
cairosvg.svg2png(bytestring=svg.encode(),write_to=str(ROOT/'Fig1.png'),output_width=3200,output_height=1560)
(ROOT/'figure_coordinates.json').write_text(json.dumps({'common_scale_from_S0':10,'alternative_outcomes':[[0,10],[10,0]],'candidate_panel_a':[4,4],'candidate_panel_b':[6,6],'infeasible_average':[5,5],'negative_integer_coefficients':[1,1],'negative_coordinate_sum':[-2,-2],'normalised_margin':1},indent=2))

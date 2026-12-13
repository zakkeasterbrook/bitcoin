"""Generate the static diagram used by GitHub from the archived membership data."""
from contextlib import redirect_stdout
from io import StringIO
with redirect_stdout(StringIO()):
    from audit import v,hits,march_heights,signed,late_heights,P
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="425" viewBox="0 0 1000 425" role="img" aria-labelledby="title description"><title id="title">Eight historical rewards near the first difficulty increase</title><desc id="description">Offsets 30,311 and 31,350 across fourteen blocks. A five-reward sequence in the later archives advances three heights at a time.</desc><rect width="1000" height="425" rx="14" fill="#102e32"/>']
def label(x,y,t,size=19,color='#f7f4e9',align='start'):
    svg.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" fill="{color}" font-family="DejaVu Sans, sans-serif">{t}</text>')
def line(x,y,X,Y,color='#426064'):
    svg.append(f'<path d="M{x} {y}L{X} {Y}" stroke="{color}" stroke-width="2"/>')
def xx(h):return 180+(h-32247)*59
gold='#ffd08a'
mint='#8be4c6'
label(28,38,'30 DEC 2009    /    HEIGHT MINUS EXTRANONCE',17,mint)
label(972,38,'32,256   ↑  18.29%',19,gold,'end')
for y,z,c in [(124,'30,311',gold),(205,'31,350',mint)]:
    line(150,y,974,y)
    label(26,y+8,z,26,c)
line(xx(32256),95,xx(32256),285,gold)
for h in range(32247,32261):
    x=xx(h)
    label(x,82,str(h)[2:],17,gold if h==32256 else '#def0e9','middle')
    if h not in hits:continue
    y,c=(124,gold) if h-v[h]==30311 else (205,mint)
    svg.append(f'<circle cx="{x}" cy="{y}" r="11" fill="{c}"/>')
    label(x,y+36,str(v[h]),17,c,'middle')
    label(x,277,'+'.join(t for t,g in [('M',march_heights),('S',signed),('D',late_heights)] if h in g),17,'white','middle')
label(28,82,'Block 32xxx',17)
label(28,277,'Evidence',17)
line(25,301,975,301)
label(28,336,'M · March 2010 payment　 S · 2020 signature　 D · December 2026 spend',20)
label(28,388,'Five rewards in S or D  ·  32,248   →   32,251   →   32,254   →   32,257   →   32,260',21,mint)
(P/'eight.svg').write_text('\n'.join(svg+['</svg>'])+'\n')

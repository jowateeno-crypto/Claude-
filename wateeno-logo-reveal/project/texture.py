"""Bucket wrap texture (4096x1024 around the full circumference)."""
import skia, sys
from common import *
TW,TH=4096,1280
def poly(b,pts,s,cx,cy):
    b.moveTo(cx+pts[0][0]*s,cy+pts[0][1]*s)
    for q in pts[1:]: b.lineTo(cx+q[0]*s,cy+q[1]*s)
    b.close()
def make(gray,fn):
    s=skia.Surface(TW,TH); c=s.getCanvas(); c.clear(0xFF17171A)
    n=48
    for i in range(0,n,2): c.drawRect(skia.Rect.MakeXYWH(i*TW/n,0,TW/n,TH),skia.Paint(Color=0xFF232327))
    for cx in (TW*.5,):
        b=skia.PathBuilder() if hasattr(skia,'PathBuilder') else skia.Path()
        for v in LOGO['W'].values(): poly(b,v,520,cx,500)
        path=b.detach() if hasattr(b,'detach') else b
        c.drawPath(path,skia.Paint(AntiAlias=True,Color=0xFF6C6C70 if gray else 0xFFFAFAFA))
    for cx in (TW*.5,TW*.5+TW/3,TW*.5-TW/3):
        b=skia.PathBuilder() if hasattr(skia,'PathBuilder') else skia.Path()
        for l in LOGO['word']:
            for r in l: poly(b,r,620,cx,980)
        path=b.detach() if hasattr(b,'detach') else b; path.setFillType(skia.PathFillType.kEvenOdd)
        c.drawPath(path,skia.Paint(AntiAlias=True,Color=0xFFFAFAFA))
    s.makeImageSnapshot().save(fn,skia.kPNG)
make(0,'frames/tex.png'); make(1,'frames/tex_gray.png')

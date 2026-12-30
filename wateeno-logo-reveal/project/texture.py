"""Phone screen textures: a Wateeno post (W in normal and 'selected/greyed' state)."""
import skia, math
from common import *
TW,TH=900,1900
def rings(rs,s,cx,cy):
    q=skia.Path()
    for r in rs: q.addPoly([skia.Point(cx+a[0]*s,cy+a[1]*s) for a in r],True)
    q.setFillType(skia.PathFillType.kEvenOdd); return q
def heart(s): return [(s*16*math.sin(a)**3/17,-s*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/17) for a in [i*math.pi/40 for i in range(80)]]
def make(gray,fn):
    s=skia.Surface(TW,TH); c=s.getCanvas(); P=lambda col,**k: skia.Paint(AntiAlias=True,Color=col,**k)
    g=P(0xFF000000); g.setShader(skia.GradientShader.MakeLinear([(0,0),(0,TH)],[0xFF1D1D21,0xFF0B0B0D,0xFF2A0308],[0,.55,1])); c.drawPaint(g)
    w=0xFFFFFFFF; f=lambda z,b=700: skia.Font(skia.Typeface('Inter',skia.FontStyle(b,5,skia.FontStyle.kUpright_Slant)),z)
    c.drawString('9:41',80,92,f(40),P(w)); c.drawRoundRect(skia.Rect.MakeXYWH(330,44,240,66),33,33,P(0xFF000000)); c.drawRoundRect(skia.Rect.MakeXYWH(750,62,70,34),10,10,P(w))
    c.drawPath(rings(LOGO['W'].values(),440,450,760),P(0xFF6C6C70 if gray else w))
    c.drawPath(rings([r for l in LOGO['word'] for r in l],430,450,1090),P(w))
    # action column
    c.drawPath(rings([heart(44)],1,800,1262),P(0xFFFF1F35))
    c.drawRoundRect(skia.Rect.MakeXYWH(757,1375,86,68),30,30,P(w)); q=skia.Path(); q.addPoly([skia.Point(772,1430),skia.Point(772,1466),skia.Point(806,1438)],True); c.drawPath(q,P(w))
    for i in range(3): c.drawCircle(778+i*22,1409,7,P(0xFF111113))
    for i,h in enumerate((24,52,78,44,20)): c.drawRoundRect(skia.Rect.MakeXYWH(760+i*18,1555-h/2,10,h),5,5,P(w))
    # author + caption
    c.drawCircle(110,1450,50,P(0xFFDB0012)); c.drawPath(rings(LOGO['W'].values(),44,110,1450),P(w))
    c.drawString('wateeno',185,1465,f(44),P(w)); c.drawRoundRect(skia.Rect.MakeXYWH(62,1530,470,22),11,11,P(0x99FFFFFF)); c.drawRoundRect(skia.Rect.MakeXYWH(62,1572,310,22),11,11,P(0x66FFFFFF))
    c.drawRoundRect(skia.Rect.MakeXYWH(56,1690,788,104),52,52,P(0x2EFFFFFF)); c.drawRoundRect(skia.Rect.MakeXYWH(110,1732,300,20),10,10,P(0x66FFFFFF)); c.drawCircle(792,1742,38,P(0xFFDB0012))
    c.drawRoundRect(skia.Rect.MakeXYWH(784,1722,16,28),8,8,P(w)); c.drawRoundRect(skia.Rect.MakeXYWH(320,1850,260,10),5,5,P(w))
    s.makeImageSnapshot().save(fn,skia.kPNG)
make(0,'frames/tex.png'); make(1,'frames/tex_gray.png')

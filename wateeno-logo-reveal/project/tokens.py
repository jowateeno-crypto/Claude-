"""Inflated 3D icons: 2D mask -> distance field -> rounded solid (marching cubes)."""
import skia, numpy as np, math
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as gf
from skimage.measure import marching_cubes
from common import *
N=300; U=1.35                                         # canvas covers -U..U
def mask(draw):
    s=skia.Surface(N,N); c=s.getCanvas(); c.clear(0xFF000000); c.translate(N/2,N/2); c.scale(N/2/U,N/2/U); draw(c,skia.Paint(AntiAlias=True,Color=0xFFFFFFFF)); return s.toarray()[...,0]/255
def inflate(draw,R,H,flat=0.,soft=1.2):
    """R edge radius, H half thickness of the domed part, flat = extra straight half thickness"""
    m=mask(draw)>.5; px=2*U/N; d=gf((edt(m)-edt(~m))*px,soft); R=min(R,d.max()*1.02); k=H/R; dz=px*1.3; nz=int((H+flat+.05)/dz)+2; z=np.arange(-nz,nz+1)*dz
    f=R-np.sqrt(np.maximum(R-d[...,None],0)**2+(np.maximum(abs(z)-flat,0)/k)**2)
    ys,xs=np.where(d>-.06); y0,y1,x0,x1=max(ys.min()-2,0),ys.max()+3,max(xs.min()-2,0),xs.max()+3; f=f[y0:y1,x0:x1]
    v,t,_,_=marching_cubes(f,0.,step_size=1); return np.c_[(v[:,1]+x0)*px-U,(v[:,2]-nz)*dz,-((v[:,0]+y0)*px-U)],t
F=lambda z,w=800: skia.Font(skia.Typeface('Inter',skia.FontStyle(w,5,skia.FontStyle.kUpright_Slant)),z)
def st(p,w): p.setStyle(skia.Paint.kStroke_Style); p.setStrokeWidth(w); p.setStrokeCap(skia.Paint.kRound_Cap); p.setStrokeJoin(skia.Paint.kRound_Join); return p
def heart(s=1,cx=0,cy=0):
    def f(c,p):
        q=skia.Path(); q.addPoly([skia.Point(cx+s*16*math.sin(a)**3/17,cy-s*(13*math.cos(a)-5*math.cos(2*a)-2*math.cos(3*a)-math.cos(4*a))/16-.08*s) for a in [i*math.pi/60 for i in range(120)]],True); c.drawPath(q,p); st(p,.10*s); p.setStyle(skia.Paint.kStrokeAndFill_Style); c.drawPath(q,p)
    return f
def bubble(c,p):
    c.drawRoundRect(skia.Rect.MakeLTRB(-1.08,-.86,1.08,.62),.62,.62,p); q=skia.Path(); q.moveTo(-.80,.25); q.quadTo(-.72,.82,-1.0,1.08); q.quadTo(-.35,1.02,.0,.5); q.close(); c.drawPath(q,p)
def dots(c,p):
    for i in(-1,0,1): c.drawCircle(i*.46,-.12,.155,p)
def bars(hs,dx,w,cx=0,cy=0):
    def f(c,p):
        for i,h in enumerate(hs): c.drawRoundRect(skia.Rect.MakeXYWH(cx+(i-(len(hs)-1)/2)*dx-w/2,cy-h/2,w,h),w/2,w/2,p)
    return f
def repost(c,p):
    st(p,.27)
    for s in(1,-1):
        c.save(); c.scale(s,s); q=skia.Path(); q.moveTo(-.78,.10); q.lineTo(-.78,-.28); q.quadTo(-.78,-.56,-.50,-.56); q.lineTo(.66,-.56); c.drawPath(q,p); q=skia.Path(); q.moveTo(.42,-.94); q.lineTo(.82,-.56); q.lineTo(.42,-.18); c.drawPath(q,p); c.restore()
def plane(c,p):
    c.rotate(-34); c.translate(.05,0)
    for pts in([(-1.0,-.80),(1.0,-.09),(-.60,-.13)],[(-1.0,.80),(1.0,.09),(-.60,.13)]):
        q=skia.Path(); q.addPoly([skia.Point(*v) for v in pts],True); c.drawPath(q,p); p2=skia.Paint(p); st(p2,.10); c.drawPath(q,p2)
def mic(k,cy=0):
    def f(c,p):
        c.translate(0,cy); c.scale(k,k); c.drawRoundRect(skia.Rect.MakeLTRB(-.27,-.86,.27,.22),.27,.27,p); st(p,.15); c.drawArc(skia.Rect.MakeLTRB(-.52,-.56,.52,.48),8,164,False,p); c.drawLine(0,.5,0,.82,p); c.drawLine(-.26,.84,.26,.84,p)
    return f
def disc(r,cx=0,cy=0): return lambda c,p:c.drawCircle(cx,cy,r,p)
def ring(r,w): return lambda c,p:c.drawCircle(0,0,r,st(p,w))
def pill(w,h,cx=0,cy=0): return lambda c,p:c.drawRoundRect(skia.Rect.MakeLTRB(cx-w/2,cy-h/2,cx+w/2,cy+h/2),h/2,h/2,p)
def text(s,z,cx=0,cy=0):
    def f(c,p):
        ft=F(z*100); c.scale(.01,.01); c.drawString(s,cx*100-ft.measureText(s)/2,cy*100+z*36,ft,p)
    return f
def scallop(c,p):
    q=skia.Path(); q.addPoly([skia.Point((.93+.085*math.cos(10*a))*math.cos(a),(.93+.085*math.cos(10*a))*math.sin(a)) for a in [i*math.pi/180 for i in range(360)]],True); c.drawPath(q,p)
def check(c,p): q=skia.Path(); q.moveTo(-.40,.04); q.lineTo(-.10,.34); q.lineTo(.44,-.30); c.drawPath(q,st(p,.21))
def logo(s):
    def f(c,p):
        q=skia.Path()
        for r in LOGO['W'].values(): q.addPoly([skia.Point(a[0]*s,a[1]*s) for a in r],True)
        c.drawPath(q,p)
    return f
def plus(k,cx,cy): return lambda c,p:(st(p,.13*k/.3),c.drawLine(cx-k/2,cy,cx+k/2,cy,p),c.drawLine(cx,cy-k/2,cx,cy+k/2,p))
# kind -> [(shape, R, H, flat, material, y offset towards the camera)]
T=dict(
 heart=[(heart(),.62,.42,0,'red',0)],
 chat=[(bubble,.42,.34,0,'white',0),(dots,.15,.10,0,'ink',.30)],
 repost=[(repost,.14,.15,.02,'gold',0)],
 send=[(plane,.22,.17,.02,'blue',0)],
 live=[(disc(.94),.20,.14,.05,'ink',0),(ring(.98,.17),.09,.13,.08,'goldm',0),(mic(.72,-.02),.16,.10,0,'white',.18),(pill(.98,.44,.55,-.92),.2,.12,.03,'pink',.20),(text('LIVE',.30,.55,-.92),.05,.035,.02,'white',.35)],
 verified=[(scallop,.30,.20,.04,'blue',0),(check,.11,.09,.01,'white',.22)],
 voice=[(pill(2.5,.98),.45,.30,0,'gold',0),(bars((.26,.5,.72,.42,.62,.3),.21,.10,0,0),.05,.05,.02,'ink',.29)],
 logo=[(disc(1.),.22,.15,.05,'white',0),(logo(1.02),.05,.04,.03,'ink',.19),(disc(.30,.72,.72),.14,.12,.03,'gold',.20),(plus(.28,.72,.72),.06,.05,.02,'white',.33)],
 count=[(pill(2.35,1.0,0,-.12),.42,.28,0,'red',0),(lambda c,p:c.drawPath(skia.Path().moveTo(-.2,.25).lineTo(0,.72).lineTo(.2,.25).close(),p),.12,.12,.02,'red',0),(heart(.27,-.66,-.10),.2,.10,0,'white',.26),(text('347',.62,.30,-.12),.07,.05,.02,'white',.27)],
)
def build(kind): return [(*inflate(d,R,H,fl),m,y) for d,R,H,fl,m,y in T[kind]]

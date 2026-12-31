"""2D scenes + compositing of the Blender passes.  python3 comp.py first last [step] -> frames/out"""
import skia, sys, os, numpy as np
from common import *
END=17.6
RED=0xFFC70015; BLACK=0xFF000000; WHITE=0xFFFFFFFF; YEL=0xFFFDB913; GREY=0xFFD6D4D7; LIGHT=0xFFE4E4E4
F=lambda s,w=700: skia.Font(skia.Typeface('Inter',skia.FontStyle(w,5,skia.FontStyle.kUpright_Slant)),s)
def A(col,a): return (col&0xFFFFFF)|(int(255*clamp(a))<<24)
def mixc(a,b,k):
    r=0
    for s in(0,8,16,24): r|=int(round(lerp((a>>s)&255,(b>>s)&255,clamp(k))))<<s
    return r
def P(col,stroke=0,blur=0,**k):
    q=skia.Paint(AntiAlias=True,Color=col,**k)
    if stroke: q.setStyle(skia.Paint.kStroke_Style); q.setStrokeWidth(stroke); q.setStrokeJoin(skia.Paint.kRound_Join)
    if blur: q.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,blur))
    return q
def path(rings,s=1,cx=0,cy=0):
    q=skia.Path()
    for r in rings: q.addPoly([skia.Point(cx+a[0]*s,cy+a[1]*s) for a in r],True)
    q.setFillType(skia.PathFillType.kEvenOdd); return q
def key(t,ks,e=io):
    if t<=ks[0][0]: return ks[0][1:]
    for a,b in zip(ks,ks[1:]):
        if t<b[0]:
            k=e(p(t,a[0],b[0])); return tuple(lerp(x,y,k) for x,y in zip(a[1:],b[1:]))
    return ks[-1][1:]
PT={k:np.array(v) for k,v in LOGO['W'].items()}; ORDER=['left','mid','right','play']
WALL=path(PT.values()); LET=[path(l) for l in LOGO['word']]
# ---------- outline <-> quad correspondence, for morphs
def resample(q,n):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]; u=np.linspace(0,d[-1],n,endpoint=False); return np.c_[np.interp(u,d,q[:,0]),np.interp(u,d,q[:,1])]
def corr(o,quad,n=60):
    """o outline, quad 4 corners TL,TR,BR,BL -> (outline pts, matching quad pts)"""
    i=[int(np.argmin(np.linalg.norm(o-np.array(c),axis=1))) for c in quad]; A_=[];B_=[]
    for j in range(4):
        a,b=i[j],i[(j+1)%4]; seg=o[a:b+1] if b>a else np.r_[o[a:],o[:b+1]]
        A_.append(resample(seg,n)); q0,q1=np.array(quad[j]),np.array(quad[(j+1)%4]); B_.append(q0+(q1-q0)*np.linspace(0,1,n,endpoint=False)[:,None])
    return np.concatenate(A_),np.concatenate(B_)
def bb(k): return *PT[k].min(0),*PT[k].max(0)
lx0,ly0,lx1,ly1=bb('left'); rx0,ry0,rx1,ry1=bb('right'); mx0,my0,mx1,my1=bb('mid'); px0,py0,px1,py1=bb('play')
LO,LQ=corr(PT['left'],[(lx0+.03,ly0),(lx1-.21,ly0),(lx1-.09,ly1),(lx0+.36,ly1)])
RO,RQ=corr(PT['right'],[(rx0+.21,ry0),(rx1-.03,ry0),(rx1-.36,ry1),(rx0+.09,ry1)])
MO,MQ=corr(PT['mid'],[(mx0,my0),(mx1,my0),(mx1-.04,my1),(mx0+.1,my1)])
def lrect(x,w): 
    c=[(x,-.5),(x+w,-.5),(x+w,.5),(x,.5)]; return np.concatenate([np.array(c[j])+(np.array(c[(j+1)%4])-np.array(c[j]))*np.linspace(0,1,60,endpoint=False)[:,None] for j in range(4)])
# ---------- cursor / menu
def cursor(c,x,y,a=1,tag=1,click=0,s=1.):
    if a<=0: return
    c.save(); c.translate(x,y); c.scale(s*(1-.14*click),s*(1-.14*click))
    q=skia.Path(); q.addPoly([skia.Point(0,0),skia.Point(33,17),skia.Point(2,36)],True)
    pn=P(A(YEL,a)); c.drawPath(q,pn); pn.setStyle(skia.Paint.kStrokeAndFill_Style); pn.setStrokeWidth(4); pn.setStrokeJoin(skia.Paint.kRound_Join); c.drawPath(q,pn)
    if tag>0:
        c.drawRoundRect(skia.Rect.MakeXYWH(24,40,150,45),20,20,P(A(YEL,a*tag))); f=F(25,700); c.drawString('wateeno',99-f.measureText('wateeno')/2,71,f,P(A(BLACK,a*tag)))
    c.restore()
def menu(c,x,y,k,sel=-1,hl=0,dim=()):
    """k 0..1 reveal"""
    if k<=0: return
    c.save(); c.translate(x,y); w,h=264,238; hh=h*lerp(.35,1,out(k)); c.clipRect(skia.Rect.MakeWH(w,hh),True)
    pn=P(A(0xFF000000,k)); pn.setShader(skia.GradientShader.MakeLinear([(0,0),(0,h)],[A(0xFF1B1A1D,k),A(0xFF060607,k)])); c.drawRoundRect(skia.Rect.MakeWH(w,hh),18,18,pn)
    for i,s in enumerate(('PLAY','SHARE','EDIT','DELETE')):
        kk=p(k,.25+i*.15,.55+i*.15); yy=8+i*56
        if i==sel and hl>0: c.drawRoundRect(skia.Rect.MakeXYWH(8,yy,w-16,54),12,12,P(A(0xFFE30A17,hl)))
        c.drawString(s,28,yy+35,F(22,700),P(A(WHITE,kk*(lerp(.55,1,hl) if i==sel else (.35 if sel>=0 else .85)))))
    c.restore()
DOT=skia.DashPathEffect.Make([3,7],0)
def guide(c,x0,y0,x1,y1,a,col=WHITE):
    if a>0: c.drawLine(x0,y0,x1,y1,P(A(col,a),2,PathEffect=DOT))
S=560; CX,CY=540,960
def px(q,s=S,cx=CX,cy=CY): return path([q],s,cx,cy)
def shaded(c,s,cx,cy,mode='silver',a=1,shadow=0):
    """flat W with soft folded shading per piece"""
    pal=dict(silver=((WHITE,0xFFC9C9D0),(WHITE,0xFFDADAE0),(0xFFF4F4F7,0xFFB9B9C2),(WHITE,WHITE)),red=((0xFFDF0716,0xFFB3000F),(0xFFB40010,0xFF6E0008),(0xFFA6000E,0xFFD00513),(0xFFF2091A,0xFFDB0012)))[mode]
    for n,(u,v) in zip(ORDER,pal):
        x0,y0,x1,y1=bb(n); pn=P(WHITE); pn.setShader(skia.GradientShader.MakeLinear([(cx+x0*s,cy+y0*s),(cx+x1*s,cy+y1*s)],[A(u,a),A(v,a)]))
        q=px(PT[n],s,cx,cy); c.drawPath(q,pn)
        if mode=='red' and n!='play':      # soft fold shadows: under the serif and where the legs meet
            c.save(); c.clipPath(q,True)
            for (a0,b0),(a1,b1),al in (((0,-.40),(0,-.18),.42),((0,.52),(0,.18),.34)):
                g=P(WHITE); g.setShader(skia.GradientShader.MakeLinear([(cx+a0*s,cy+b0*s),(cx+a1*s,cy+b1*s)],[A(0xFF3A0004,al*a),A(0xFF3A0004,0)])); 
                c.drawRect(skia.Rect.MakeLTRB(cx-s,cy+min(b0,b1)*s,cx+s,cy+max(b0,b1)*s),g)
            c.restore()

# ---------- scenes
def s_draw(c,t):                      # 0 - 2.0
    c.clear(RED); wR=.30
    g=1-math.exp(-t*19); sk=io(p(t,.72,1.05)); ser=back(p(t,1.05,1.32),1.3); dup=io(p(t,.40,.62))
    a=1
    # left piece: rect grows -> skews -> gets its serifs
    xL=lerp(lx0+.2,LQ[0][0],sk); base=lrect(lx0+.17,wR); base=(base-[lx0+.17,0])*[lerp(.6,1,g),lerp(.58,1,g)]+[lx0+.17,0]
    left=lerp(lerp(base,LQ,sk),LO,ser)
    r0=lrect(lx0+.17,wR); r1=lrect(rx1-.17-wR,wR); right=lerp(lerp(lerp(r0,r1,dup),RQ,sk),RO,ser)
    ys,xs=CY,CX
    # guides
    ga=.38*a
    for pts,on in((left,1),(right,1 if dup>0 else 0)):
        if not on: continue
        q=[pts[0],pts[60],pts[120],pts[180]]
        for u,v in((q[0],q[3]),(q[1],q[2])):
            u,v=u*S+[CX,CY],v*S+[CX,CY]; d=(v-u)/np.linalg.norm(v-u); guide(c,*(u-d*2200),*(v+d*2200),ga)
    for y in (left[0][1],left[150][1]): guide(c,0,CY+y*S,W,CY+y*S,ga)
    fill=P(A(0xFFFF94E0,.21*a)); act=lambda k:P(A(WHITE,a*lerp(.45,1,k)),lerp(2,4,k))
    if dup>0: c.drawPath(px(right),fill); c.drawPath(px(right),act(1-p(t,.6,.75) if t<.9 else p(t,1.0,1.1)*(1-p(t,1.35,1.5))))
    c.drawPath(px(left),fill); c.drawPath(px(left),act(1-p(t,.25,.4) if t<.6 else p(t,.68,.76)*(1-p(t,1.35,1.5))))
    mk=back(p(t,1.12,1.36),1.3)
    if t>1.12:
        m=lerp(np.c_[MQ[:,0],-.5+(MQ[:,1]+.5)*.05],MO,mk); c.drawPath(px(m),fill); c.drawPath(px(m),act(1-p(t,1.4,1.55)))
    # construction circle around the play button + triangle trim
    ck=io(p(t,1.2,1.5)); cc=((px0+px1)/2-.02,(py0+py1)/2); rr=.262
    if ck>0: 
        q=skia.Path(); q.addArc(skia.Rect.MakeLTRB(CX+(cc[0]-rr)*S,CY+(cc[1]-rr)*S,CX+(cc[0]+rr)*S,CY+(cc[1]+rr)*S),-90,359.9*ck); c.drawPath(q,P(A(WHITE,.55*a),2,PathEffect=DOT))
    tk=io(p(t,1.38,1.62))
    if tk>0:
        q=px(PT['play']); n=P(A(WHITE,a),4,PathEffect=skia.TrimPathEffect.Make(0,max(tk,.001),skia.TrimPathEffect.Mode.kNormal)) if tk<1 else P(A(WHITE,a*lerp(1,.6,p(t,1.65,1.8))),lerp(4,2,p(t,1.65,1.8)))
        c.drawPath(q,n); c.drawPath(q,P(A(WHITE,.3*a*p(t,1.55,1.68))))
    slider(c,t)
    L=lambda v:(CX+v[0]*S,CY+v[1]*S)
    ks=[(0,*L(base[60])),(.40,*L(LQ[0]*0+r0[60])),(.62,*L(r1[60])),(.68,*L(r1[60])),(.74,*L(r0[120]+[0,.01])),(1.05,*L(LQ[120]+[0,.01])),(1.12,*L(RO[180])),(1.3,*L((mx1,my1))),(1.38,*L((px0,py0))),(1.6,*L((px1,cc[1]))),(1.72,*SL(0)),(1.8,*SL(0)),(1.8,*SL(0))]
    if t<.40: pos=L(base[60])
    elif t<1.8: pos=key(t,ks)
    else: pos=SL(slk(t))
    cursor(c,*pos,click=p(t,1.72,1.78))
SY=1318
def slk(t): return io(p(t,1.87,2.07),2)
def SL(k): return (lerp(330,750,k),SY)
def slider(c,t,dark=0):
    a=p(t,1.55,1.68)*(1-p(t,2.12,2.42))
    if a<=0: return
    x,_=SL(slk(t)); c.drawLine(330,SY,750,SY,P(A(WHITE if dark else BLACK,.35*a),5)); c.drawLine(330,SY,x,SY,P(A(WHITE,a),5)); c.drawCircle(x,SY,13,P(A(WHITE,a)))
DIR=np.array([.318,.948]); OFF=DIR*.80            # guide direction = slope of the W's own stems
TC=np.array([(px0+px1)/2-.02,(py0+py1)/2]); MX,MY=238,1282; DOCK=(MX+222,MY+35)
def smoothfill(c,q,z,k):
    """diagonal black->white fill controlled by the slider"""
    pn=P(WHITE); n=13; pos=[i/(n-1) for i in range(n)]
    col=[]
    for u in pos: v=clamp(lerp(-.55,2.0,k)-u*1.05+.0); v=v*v*(3-2*v); col.append(mixc(BLACK,WHITE,v))
    pn.setShader(skia.GradientShader.MakeLinear([(CX+.42*z,CY-.55*z),(CX-.22*z,CY+.62*z)],col,pos)); c.drawPath(q,pn)
def tri(z,x,y): return px(PT['play'],z,x-TC[0]*z,y-TC[1]*z)
def s_black(c,t):                     # 2.0 - 4.47
    c.clear(BLACK)
    z=key(t,[(1.95,560),(2.2,380),(2.97,372),(3.2,546),(4.45,560)],lambda k:out(k,3))[0]
    fk=lerp(.36,1,out(p(t,2.0,2.85),1.5)); hk=p(t,2.97,3.03); rk=p(t,3.1,3.35); dk=out(p(t,3.445,3.70),3)
    tx,ty=CX+TC[0]*z,CY+TC[1]*z; gx,gy=tx+OFF[0]*dk*z,ty+OFF[1]*dk*z
    dock=io(p(t,3.84,4.04),3)
    if dk>0:
        g=.30*dk*(1-.6*dock); nrm=np.array([DIR[1],-DIR[0]])
        for w in (-.118,.118):
            x,y=tx+nrm[0]*w*z,ty+nrm[1]*w*z; guide(c,x-DIR[0]*2200,y-DIR[1]*2200,x+DIR[0]*2200,y+DIR[1]*2200,g)
        # light left in the channel (sits behind the white W, visible through its gaps)
        q=skia.Path(); w=.118*z; e=(gx,gy); s0=(tx,ty)
        q.addPoly([skia.Point(s0[0]-nrm[0]*w,s0[1]-nrm[1]*w),skia.Point(s0[0]+nrm[0]*w,s0[1]+nrm[1]*w),skia.Point(e[0]+nrm[0]*w,e[1]+nrm[1]*w),skia.Point(e[0]-nrm[0]*w,e[1]-nrm[1]*w)],True)
        pn=P(WHITE); pn.setShader(skia.GradientShader.MakeLinear([s0,(e[0]+.1,e[1]+.1)],[A(0xFF5A000C,.05),A(0xFF6E000E,.9*(1-dock))])); c.drawPath(q,pn)
    for n in ORDER:
        q=px(PT[n],z)
        if n!='play' or hk==0: 
            smoothfill(c,q,z,fk) if fk<1 else c.drawPath(q,P(WHITE)); c.drawPath(q,P(A(WHITE,.30*(1-fk)),2))
    slider(c,t,1)
    menu(c,MX,MY,p(t,3.70,3.92),0 if t>3.95 else -1,p(t,3.97,4.04))
    if hk>0:
        fill=mixc(mixc(WHITE,0xFF85858B,hk),0xFF7A000E,rk); line=mixc(WHITE,0xFFE01030,rk); zz=z*lerp(1.0,.115,dock); x,y=lerp(gx,DOCK[0],dock),lerp(gy,DOCK[1],dock)-60*math.sin(math.pi*dock)
        press=p(t,4.30,4.35)-p(t,4.42,4.46); q=tri(zz*(1-.12*press),x,y); c.drawPath(q,P(mixc(fill,WHITE,p(dock,.6,1)))); c.drawPath(q,P(A(mixc(line,WHITE,p(dock,.6,1)),hk),lerp(3.5,1.5,dock)))
    if t<2.3: cursor(c,*SL(slk(t)),a=1-p(t,2.1,2.28),click=1)
    elif t<3.42: x,y=key(t,[(2.5,800,1270),(2.8,tx-4,ty)],out); cursor(c,x,y,a=p(t,2.5,2.62),click=p(t,2.88,2.94)-p(t,3.0,3.06)+p(t,3.38,3.42))
    elif t<3.84: cursor(c,gx-4,gy,click=1-p(t,3.68,3.72))
    else: x,y=key(t,[(3.84,gx-4,gy),(4.04,DOCK[0]+4,DOCK[1]+6),(4.5,DOCK[0]+4,DOCK[1]+6)]); cursor(c,x,y,click=p(t,4.30,4.35))
def s_launch(c,t):                    # 4.47 - 4.97 : PLAY pressed -> the triangle shoots back out as a beam of light
    c.clear(BLACK); k=out(p(t,4.455,4.80),4); z=560
    head=np.array([lerp(DOCK[0],395,k)-10*p(t,4.7,5),lerp(DOCK[1],640,k)-26*p(t,4.65,5)]); s=lerp(.30,1.06,out(p(t,4.455,4.62),3))
    hot=head+DIR*62*s; L=lerp(1200,820,p(t,4.47,4.8))*lerp(.5,1,p(t,4.455,4.54))
    # everything left behind falls away with the camera move
    f=out(p(t,4.455,4.72),2); 
    if f<1:
        for n in('left','mid','right'): c.drawPath(px(PT[n],z,CX+230*f,CY+1050*f),P(A(0xFFD8C4C8,.75*(1-f)),blur=6+26*f))
        c.save(); c.translate(230*f,1050*f); menu(c,MX,MY,max(0,1-f*2.2),0,1); c.restore()
    c.drawCircle(hot[0]+40,hot[1]+60,620,P(A(0xFF5A0014,.40),blur=190)); c.drawCircle(*hot,250,P(A(0xFFD00026,.62),blur=95))
    base=PT['play']-TC; u=base*z*s; nrm=np.array([DIR[1],-DIR[0]]); pr=u@nrm; i0,i1=u[np.argmin(pr)],u[np.argmax(pr)]
    # swept body
    q=skia.Path(); q.addPoly([skia.Point(*(head+i0)),skia.Point(*(head+i1)),skia.Point(*(head+i1+DIR*L)),skia.Point(*(head+i0+DIR*L))],True); q.addPath(path([u+head])); q.setFillType(skia.PathFillType.kWinding)
    q=skia.Simplify(q) if hasattr(skia,'Simplify') else q
    pn=P(WHITE); s0=hot; e=hot+DIR*L
    pn.setShader(skia.GradientShader.MakeLinear([tuple(map(float,s0)),tuple(map(float,e))],[0xFFFF8CA4,0xFFE8486A,0xFFA81C3E,0xFF7A1030,0xFF3E0614,A(0xFF1C0208,0)],[0,.05,.12,.22,.55,1.])); 
    c.drawPath(q,pn); 
    c.drawCircle(*hot,92*s,P(A(0xFFFFB4C2,.60),blur=44)); 
    c.save(); c.clipPath(q,True); c.drawCircle(*(hot+DIR*6),70*s,P(A(0xFFFFC0CC,.8),blur=30)); c.restore()
    tp=path([u+head]); c.drawPath(tp,P(A(0xFFFF5070,.75),blur=20)); c.drawPath(tp,P(WHITE))
    if t<4.56: cursor(c,DOCK[0]+230*f,DOCK[1]+1050*f,a=1-p(t,4.47,4.54))
_c={}
def img(d,f):
    k=(d,f)
    if k not in _c:
        if len(_c)>4: _c.clear()
        _c[k]=skia.Image.open(f'{HERE}/frames/{d}/{f:04d}.png')
    return _c[k]
def _graded(f,g):
    """contrast curve: glass body falls into the dark while the thin edges stay lit"""
    k=('neon_g',f)
    if k not in _c:
        a=img('neon',f).toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32)/255; l=a[...,:3].max(2,keepdims=True); a[...,:3]*=np.maximum(l,1e-4)**(g-1)
        a[...,1:3]*=lerp(1.,.68,p(f/FPS,5.8,5.92)*(1-p(f/FPS,6.2,6.5))); a[...,:3]=np.minimum(1,a[...,:3]*lerp(1.,1.2,p(f/FPS,6.2,6.5)))
        _c[k]=skia.Image.fromarray((a*255+.5).astype(np.uint8),colorType=skia.kRGBA_8888_ColorType)
    return _c[k]
def s_neon(c,t,f):                    # 4.97 - 6.95
    c.clear(BLACK); T=f/FPS; im=_graded(f,lerp(1.,1.75,p(T,5.5,5.75))+.2*p(T,6.08,6.4)) ; hot=1-p(T,5.35,5.8); k=out(p(T,4.95,5.28),3); hx,hy=lerp(386,560,k),lerp(758,985,k)
    if hot>0:
        q=[(0,.62),(.12,.46),(.28,.27),(.5,.12),(.75,.035),(1,0)]
        c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeRadial((hx,hy),620,[A(WHITE,a*hot) for _,a in q],[u for u,_ in q])))
    c.drawImage(im,0,0,skia.SamplingOptions(),skia.Paint(BlendMode=skia.BlendMode.kPlus if hot<=0 else skia.BlendMode.kLighten))
    fl=p(T,5.9,5.99)*(1-p(T,6.08,6.5)); g=(1-hot)
    for b,a in((4,.22),(18,.14+.22*fl),(70,.20+.45*fl),(190,.30+.6*fl)):
        c.drawImage(im,0,0,skia.SamplingOptions(),skia.Paint(ImageFilter=skia.ImageFilters.Blur(b,b),BlendMode=skia.BlendMode.kPlus,Alphaf=min(1,a*g*(1-.4*p(T,6.5,6.95)))))
def s_small(c,t):                     # 6.95 - 7.47
    c.clear(BLACK); z=lerp(300,232,out(p(t,6.93,7.25))); 
    c.save(); c.scale(1,1); shaded(c,z,540,960,'red'); c.restore()
    x=lerp(-1.2,1.2,p(t,7.0,7.42)); c.save(); c.clipPath(path(PT.values(),z,540,960),True)
    pn=P(WHITE); pn.setShader(skia.GradientShader.MakeLinear([(540+x*z-60,900),(540+x*z+60,960)],[A(0xFFFF6070,0),A(0xFFFF6070,.45),A(0xFFFF6070,0)])); c.drawPaint(pn); c.restore()
WY=960
def word(c,s,cx,cy,col,off=None):
    for i,l in enumerate(LET):
        dy,a,sc,*dx=off(i) if off else (0,1,1)
        if a<=0: continue
        c.save(); c.translate(cx+(dx[0] if dx else 0),cy+dy); c.scale(s,s)
        if sc!=1: b=l.getBounds(); c.translate(b.centerX(),b.bottom()); c.scale(sc,sc); c.translate(-b.centerX(),-b.bottom())
        c.drawPath(l,P(A(col,a))); c.restore()
def grid(c,col,a):
    pn=P(A(col,a),1.5)
    for i in range(0,W+1,36): c.drawLine(i,0,i,H,pn)
    for j in range(12,H+1,36): c.drawLine(0,j,W,j,pn)
def s_word(c,t):                      # 7.47 - 9.47
    top,bot=WY-.0890*940,WY+.0890*940
    if t<7.97:
        c.clear(0xFFE7E6EA); grid(c,BLACK,.11); s=940; h=.089*s
        ga=p(t,7.47,7.6)
        c.drawRect(skia.Rect.MakeLTRB(0,WY-h-26,W,WY-h),P(A(RED,.2*ga))); c.drawRect(skia.Rect.MakeLTRB(0,WY+h,W,WY+h+26),P(A(RED,.2*ga)))
        q=skia.Path(); q.addOval(skia.Rect.MakeLTRB(-260,WY-h*2.2,W+260,WY+h*2.2)); c.drawPath(q,P(A(RED,.4*ga),2,PathEffect=DOT))
        def off(i): 
            j=max(0,i-1) if i>0 else 0; k=out(p(t,7.41+j*.022,7.64+j*.022),4); return ((1-k)*(-190 if j%2 else 190),min(1,k*1.6),1,(20+i*30)*(1-out(p(t,7.45,7.95),2.6)))
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0,WY-h-26,W,WY+h+26)); word(c,s,540,WY,RED,off); c.restore()
    elif t<8.47:
        c.clear(RED); a=1-p(t,8.3,8.47); grid(c,BLACK,.09*a); s=lerp(910,820,out(p(t,7.97,8.4)))*lerp(1,.8,inn(p(t,8.33,8.47))); h=.089*s
        c.drawRect(skia.Rect.MakeLTRB(0,WY-h-26,W*lerp(1,.0,inn(p(t,8.3,8.47))),WY-h),P(A(BLACK,.2))); word(c,s,540,WY,BLACK)
    else:
        s=lerp(600,470,out(p(t,8.47,8.75))); wave=lambda t0:(lambda i:(0,1,1-.45*math.sin(math.pi*p(t,t0+i*.028,t0+.16+i*.028))))
        if t<8.97: c.clear(BLACK); word(c,s,540,WY,0xFFE3001A,wave(8.76))
        else:
            c.clear(RED); z=inn(p(t,9.25,9.5),4); word(c,lerp(470,1500,z),lerp(540,1100,z),WY,WHITE,wave(8.90) if t<9.3 else None)
def _reword(f):
    """shift the red baked into the Blender pass to RED"""
    k=('word_r',f)
    if k not in _c:
        a=img('word',f).toarray(colorType=skia.kRGBA_8888_ColorType).astype(np.float32); w=np.clip((a[...,0]-np.maximum(a[...,1],a[...,2]))/201,0,1); a[...,0]-=20*w; a[...,2]+=3*w
        _c[k]=skia.Image.fromarray((a+.5).clip(0,255).astype(np.uint8),colorType=skia.kRGBA_8888_ColorType)
    return _c[k]
def s_glassword(c,t,f): c.clear(RED); c.drawImage(_reword(f),0,0)
def s_pal(c,t):                       # 10.5 - 11.97
    c.clear(GREY); x0,w=235,152.5; hh=690; cols=[0xFF9E000D,RED,WHITE,BLACK]; m=io(p(t,11.36,11.60),3)
    tgt=[('left',0xFFC80312),('mid',0xFF900009),('play',0xFFE60616),('right',0xFFBB0211)]; z=lerp(470,322,io(p(t,11.42,11.66),2))
    if t<11.62:
        O={'left':(LO,),'mid':(MO,),'right':(RO,)}
        for i,(n,tc) in enumerate(tgt):
            d=(.05,0,.02,.045)[i]; k=lerp(.2,1,back(p(t,10.44+d,10.70+d),1.2)); w0=io(p(t,11.30,11.47),2); ex=inn(p(t,11.25,11.36))*0; h=hh*k*(1-ex)*(1-.66*w0 if i==2 else 1)
            r=lrect(0,1)*[w,h]+[x0+i*w,960]
            if n=='play':
                o=PT['play']; br=int(np.argmax(o[:,0])); up=sorted((o[br-5],o[(br+5)%len(o)]),key=lambda v:v[1]); o,_=corr(o,[o[np.argmin(o@[1,1.8])],up[0],up[1],o[np.argmin(o@[1,-1.8])]])
            else: o=O[n][0]
            pts=lerp(r,o*z+[540,960],m) if m>0 else r
            c.drawPath(path([pts]),P(mixc(cols[i],tc,p(t,11.45,11.52) if i==2 else out(p(t,11.30,11.60),1.3))))
            a=p(t,10.52,10.63)*(1-p(t,11.35,11.45))
            if a>0:
                c.save(); c.translate(x0+(i+.5)*w,960); c.rotate(-90)
                if i==2: c.clipRect(skia.Rect.MakeLTRB(-h/2,-w/2,h/2,w/2)); word(c,430*min(1,h/520),0,0,BLACK,lambda _:(0,a,1))
                else: s=['#9E000D','#C70015','','#000000'][i]; ft=F(22,600); c.drawString(s,-ft.measureText(s)/2,8,ft,P(A(WHITE,a)))
                c.restore()
    if t>11.54: shaded(c,z,540,960,'red',p(t,11.54,11.62))
IRI=skia.RuntimeEffect.MakeForShader('''
uniform float t; uniform float3 g; uniform float3 f;
half3 ramp(float x){ x=fract(x); 
 half3 c[13]; float s[13];
 c[0]=half3(.40,0,.05);s[0]=0.; c[1]=half3(.70,0,.12);s[1]=.13; c[2]=half3(.86,.10,.10);s[2]=.20; c[3]=half3(1,.78,.28);s[3]=.27; c[4]=half3(1,.96,.66);s[4]=.33; c[5]=half3(.42,.90,1);s[5]=.40; c[6]=half3(.36,.30,1);s[6]=.47; c[7]=half3(.86,.14,.80);s[7]=.535; c[8]=half3(1,.72,.86);s[8]=.59; c[9]=half3(1,.97,.98);s[9]=.65; c[10]=half3(1,.95,.96);s[10]=.80; c[11]=half3(.80,.18,.30);s[11]=.88; c[12]=half3(.40,0,.05);s[12]=1.;
 half3 r=c[0]; for(int i=0;i<12;i++){ r=mix(r,c[i+1],half(smoothstep(s[i],s[i+1],x))); } return r; }
half4 main(float2 p){ float2 q=(p-g.xy)/g.z; float ca=cos(f.x),sa=sin(f.x); float2 r=float2(q.x*ca-q.y*sa,q.x*sa+q.y*ca);
 float d=length(r-float2(.55*f.z,-.38)); float v=.62*r.y+.55*d*d*.7+.13*sin(r.x*2.6+t*1.2+f.y*4.)-t*.40+f.y;
 half3 c=ramp(v); float sh=1.0+.07*sin(r.x*3.2+t*1.6+f.y*6.); c=c*half(sh)+half3(.05)*half(smoothstep(1.02,1.08,sh)); return half4(clamp(c,half3(0),half3(1)),1); }''')
IRI=IRI[0] if isinstance(IRI,tuple) else IRI
def fl(*v): return skia.Data.MakeWithCopy(np.array(v,np.float32).tobytes())
def s_iri(c,t):                       # 11.97 - 12.97
    c.clear(RED); sk=(1-out(p(t,11.95,12.2)))*.05; c.translate(540,940); c.concat(skia.Matrix([1-abs(sk),0,0,sk,1,0,0,0,1])); c.translate(-540,-940); z=560*lerp(.74,1,out(p(t,11.95,12.2)))*lerp(1,.80,inn(p(t,12.84,13.0))); cx,cy=540,940
    w=path(PT.values(),z,cx,cy)
    c.save(); c.translate(0,34); c.drawPath(w,P(A(0xFF50000A,.9),blur=85)); c.translate(20,50+50*p(t,12,13)); c.drawPath(w,P(A(0xFF50000A,.75),blur=130)); c.restore()
    for n in ORDER:
        pn=P(WHITE); pn.setShader(IRI.makeShader(fl(t-12,cx,cy,z,*{'left':(-.32,.02,1),'mid':(.1,.30,-1),'right':(.32,.55,-1),'play':(0,.80,1)}[n]))); c.drawPath(px(PT[n],z,cx,cy),pn)
    c.save(); c.clipPath(w,True); c.drawPath(w,P(A(WHITE,.35),12,blur=3)); c.drawPath(w,P(A(WHITE,.95),5)); c.restore()
_ball=skia.Surface(1024,1024); _b=_ball.getCanvas(); _b.clear(BLACK)
shaded(_b,355,512,512,'red'); BALL=_ball.makeImageSnapshot()
SPH=skia.RuntimeEffect.MakeForShader('''
uniform shader tex; uniform float3 g; uniform float yaw; uniform float lit;
half4 main(float2 p){ float2 q=(p-g.xy)/g.z; float d=dot(q,q); if(d>1.) return half4(0);
 float3 n=float3(q.x,q.y,sqrt(1.-d)); float s=sin(yaw),c=cos(yaw); float3 m=float3(n.x*c+n.z*s,n.y,-n.x*s+n.z*c);
 half3 col=half3(.0); if(m.z>0.){ float2 uv=float2(atan(m.x,m.z),asin(m.y))*(1024./2.7)+512.; col=tex.eval(uv).rgb; }
 float3 L=normalize(float3(.25,-.75,.75)); float df=max(dot(n,L),0.); float sp=pow(max(dot(normalize(L+float3(0,0,1)),n),0.),14.);
 float sh=mix(1.,.55+.62*df,lit); half3 r=col*half(sh)+half3((.018+.16*df*df+.17*sp)*lit); float a=1.-smoothstep(1.-2.5/g.z,1.,sqrt(d)); return half4(r*half(a),half(a)); }''')
SPH=SPH[0] if isinstance(SPH,tuple) else SPH
def s_ball(c,t):                      # 12.97 - 13.98
    bg=mixc(0xFF2D2D2D,0xFF3F3F3F,p(t,13.3,13.65)); bg=mixc(bg,LIGHT,inn(p(t,13.62,14.0),2.7)); c.clear(bg)
    lin=lambda k:k
    r=key(t,[(12.98,1900),(13.0,1500),(13.034,560),(13.1,214),(13.267,124)],lin)[0]; r=lerp(r,178,spring(t-13.267,2.4,9)); bl=key(t,[(13.0,90),(13.034,55),(13.1,12),(13.2,3),(13.267,.8)],lin)[0]
    yaw=1.35*inn(p(t,13.4,13.98),2.4); lit=p(t,13.4,13.62); y=960-10*math.sin(math.pi*p(t,13.5,13.9)); r*=1+.25*inn(p(t,13.86,13.99))
    if t<13.38: c.drawCircle(540,y,r,P(BLACK,blur=bl)); c.save(); c.translate(540,y); z=key(t,[(12.98,285),(13.0,250),(13.034,172),(13.1,140),(13.38,154)],lin)[0]; shaded(c,z,0,0,'red'); c.restore()
    else:
        ch=skia.RuntimeEffectChildPtr(BALL.makeShader(skia.TileMode.kClamp,skia.TileMode.kClamp,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)))
        pn=P(WHITE); pn.setShader(SPH.makeShader(fl(540,y,r,yaw,lit),skia.SpanRuntimeEffectChildPtr(ch,1))); c.drawCircle(540,y,r+2,pn)
_box=None
def s_phone(c,t,f):                  # 13.98 - 15.95
    global _box
    red=t>=14.97; c.clear(RED if red else LIGHT)
    if _box is None:
        try:_box=json.load(open(HERE+'/frames/box.json'))
        except Exception:_box={}
    PC=np.mean(_box.get('455',[(540,1100)]),0); PL=np.mean(_box.get('440',[(540,1080)]),0)
    b=_box.get(str(f)); k=io(p(t,15.72,16.13),3); PZ=np.mean(_box.get('470',[(540,1130)]),0)
    c.save(); c.translate(*PZ); c.scale(1+.55*k,1+.55*k); c.translate(*-PZ); c.drawImage(img('phone',min(f,485)),0,0,skia.SamplingOptions(skia.FilterMode.kLinear)); c.restore()
    a=p(t,14.97,15.05)*(1-p(t,15.32,15.38))
    mx,my=lerp(720,792,out(p(t,14.97,15.12))),PC[1]-70
    if b and a>0:
        b=(np.mean(b,0)+(np.array(b)-np.mean(b,0))*[1.055,1.17]).tolist()      # just outside the white post, so the frame reads on the dark UI
        q=skia.Path(); q.addPoly([skia.Point(*v) for v in b],True); c.drawPath(q,P(A(WHITE,a),3))
        for x,y in b: c.drawRect(skia.Rect.MakeXYWH(x-7,y-7,14,14),P(A(WHITE,a)))
    menu(c,mx,my,p(t,15.0,15.14)*(1-p(t,15.42,15.5)),1 if t>15.1 else -1,p(t,15.22,15.27))
    x,y=key(t,[(13.98,1000,1420),(14.35,PL[0]+20,PL[1]),(15.0,PL[0]+20,PL[1]),(15.1,PC[0]+20,PC[1]),(15.22,mx+205,my+77),(15.5,mx+205,my+77),(15.67,PZ[0]+20,PZ[1]+20),(15.75,PZ[0]+20,PZ[1]+20),(16.13,560,1130)])
    if t>15.72 and b: s_open(c,t,b)
    cursor(c,x,y,tag=1-p(t,14.33,14.4)+p(t,15.55,15.65),click=p(t,14.9,14.96)-p(t,15.03,15.08)+p(t,15.3,15.34)-p(t,15.4,15.44)+p(t,15.68,15.72)-p(t,15.76,15.82)+p(t,16.09,16.13))
_fin=None
def s_open(c,t,b):                    # 15.72 -> 16.13 : the tapped post lifts off the phone and becomes the whole screen
    """b = selection-frame corners of the post on the phone; the post itself is slightly larger"""
    global _fin
    if _fin is None: _fin=skia.Image.open(HERE+'/assets/final.png')
    k=io(p(t,15.72,16.13),3.4); b=np.array(b); m=b.mean(0); w0=(b[:,0].max()-b[:,0].min())*1080/1008; h0=(b[:,1].max()-b[:,1].min())*640/588
    w,h=lerp(w0,W+4,k),lerp(h0,H+4,k); cx,cy=lerp(m[0],W/2,k),lerp(m[1],H/2,k); r=skia.Rect.MakeXYWH(cx-w/2,cy-h/2,w,h); rad=46*math.sin(math.pi*min(1,k*1.0))
    if 0<k<1: c.drawRoundRect(skia.Rect.MakeXYWH(cx-w/2,cy-h/2+30*k,w,h),rad,rad,P(A(BLACK,.55*math.sin(math.pi*k)),blur=60))
    z=w/W*(1+.045*out(p(t,16.13,17.6),2)); iy=lerp(m[1],900,k)                         # calligraphy sits at y=900 on the paper
    c.save(); q=skia.Path(); q.addRoundRect(r,rad,rad); c.clipPath(q,True); c.translate(cx,iy); c.scale(z/2,z/2); c.translate(-W,-1800); c.drawImage(_fin,0,0,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)); c.restore()
def s_end(c,t):                       # 16.13 - 17.6 : full-screen calligraphy, small wordmark signs it
    c.clear(0xFFF0F0F0); s_open(c,t,_box.get('483') if _box else [(345,1022),(735,1022),(735,1243),(345,1243)])
    c.save(); c.clipRect(skia.Rect.MakeLTRB(0,1255,W,1345)); word(c,330,540,1300,0xFF111113,lambda i:((1-out(p(t,16.42+i*.03,16.72+i*.03)))*70,p(t,16.42+i*.03,16.58+i*.03),1)); c.restore()
    x,y=key(t,[(16.13,560,1130),(16.32,560,1130),(16.75,770,1330)]); cursor(c,x,y,click=1-p(t,16.13,16.2))
def draw(c,t,f):
    if t<2.0: s_draw(c,t)
    elif t<4.4667: s_black(c,t)
    elif t<4.9667: s_launch(c,t)
    elif t<6.97: s_neon(c,t,f)
    elif t<7.47: s_small(c,t)
    elif t<9.47: s_word(c,t)
    elif t<10.48: s_glassword(c,t,f)
    elif t<11.97: s_pal(c,t)
    elif t<12.97: s_iri(c,t)
    elif t<13.98: s_ball(c,t)
    elif t<16.13: s_phone(c,t,f)
    else: s_end(c,t)
CUTS=(2.0,4.4667,4.9667,6.97,7.47,7.97,8.47,8.97,9.47,10.48,11.97,12.97,13.98,14.97,16.13)
def frame(f,sub=14):
    t0=f/FPS; seg=sum(t0>=x for x in CUTS); acc=np.zeros((H,W,4),np.float32); s=skia.Surface(W,H); n=0
    if 4.9667<=t0<6.97 or 9.47<=t0<10.48: sub=1
    for i in range(sub):
        t=t0+(i/sub)*.55/FPS
        if sum(t>=x for x in CUTS)!=seg: break
        c=s.getCanvas(); c.resetMatrix(); draw(c,t,f); acc+=s.toarray(colorType=skia.kRGBA_8888_ColorType); n+=1
    return (acc/n+.5).astype(np.uint8)
if __name__=='__main__':
    import cv2
    a,b=int(sys.argv[1]),int(sys.argv[2]); st=int(sys.argv[3]) if len(sys.argv)>3 else 1; d=sys.argv[4] if len(sys.argv)>4 else 'out'; os.makedirs(f'{HERE}/frames/{d}',exist_ok=True)
    for f in range(a,b+1,st): cv2.imwrite(f'{HERE}/frames/{d}/{f:04d}.png',frame(f)[...,2::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])

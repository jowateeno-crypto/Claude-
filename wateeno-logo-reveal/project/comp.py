"""2D scenes + compositing of the Blender passes.  python3 comp.py first last [step] -> frames/out"""
import skia, sys, os, numpy as np
from common import *
END=17.6
RED=0xFFDB0012; BLACK=0xFF000000; WHITE=0xFFFFFFFF; YEL=0xFFFDB913; GREY=0xFFD6D4D7; LIGHT=0xFFE4E4E4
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
S=560; CX,CY=540,930
def px(q,s=S,cx=CX,cy=CY): return path([q],s,cx,cy)
def shaded(c,s,cx,cy,mode='silver',a=1,shadow=0):
    """flat W with soft folded shading per piece"""
    pal=dict(silver=((WHITE,0xFFC9C9D0),(WHITE,0xFFDADAE0),(0xFFF4F4F7,0xFFB9B9C2),(WHITE,WHITE)),dark=((0xFF2A2A2D,0xFF0A0A0B),(0xFF1B1B1D,0xFF000000),(0xFF242427,0xFF050506),(0xFFF00A1C,0xFFC2000F)))[mode]
    for n,(u,v) in zip(ORDER,pal):
        x0,y0,x1,y1=bb(n); pn=P(WHITE); pn.setShader(skia.GradientShader.MakeLinear([(cx+x0*s,cy+y0*s),(cx+x1*s,cy+y1*s)],[A(u,a),A(v,a)])); c.drawPath(px(PT[n],s,cx,cy),pn)

# ---------- scenes
def s_draw(c,t):                      # 0 - 2.0
    c.clear(RED); wR=.30
    g=out(p(t,-.1,.28)); sk=io(p(t,.72,1.05)); ser=back(p(t,1.05,1.32),1.3); dup=io(p(t,.34,.52))
    a=1-p(t,1.85,2.0)
    # left piece: rect grows -> skews -> gets its serifs
    xL=lerp(lx0+.2,LQ[0][0],sk); base=lrect(lx0+.17,wR); base=(base-base[0])*[lerp(.75,1,g),lerp(.72,1,g)]+base[0]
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
    fill=P(A(WHITE,.2*a)); act=lambda k:P(A(WHITE,a*lerp(.45,1,k)),lerp(2,4,k))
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
    ks=[(0,*L(base[60])),(.34,*L(LQ[0]*0+r0[60])),(.52,*L(r1[60])),(.66,*L(r1[60])),(.74,*L(r0[120]+[0,.01])),(1.05,*L(LQ[120]+[0,.01])),(1.12,*L(RO[180])),(1.3,*L((mx1,my1))),(1.38,*L((px0,py0))),(1.6,*L((px1,cc[1]))),(1.72,*SL(0)),(1.8,*SL(0)),(1.8,*SL(0))]
    if t<.34: pos=L(base[60])
    elif t<1.8: pos=key(t,ks)
    else: pos=SL(slk(t))
    cursor(c,*pos,click=p(t,1.72,1.78))
SY=1330
def slk(t): return io(p(t,1.8,2.22),2)
def SL(k): return (lerp(330,750,k),SY)
def slider(c,t,dark=0):
    a=p(t,1.55,1.68)*(1-p(t,2.3,2.45))
    if a<=0: return
    x,_=SL(slk(t)); c.drawLine(330,SY,750,SY,P(A(WHITE if dark else BLACK,.35*a),5)); c.drawLine(330,SY,x,SY,P(A(WHITE,a),5)); c.drawCircle(x,SY,13,P(A(WHITE,a)))
OFF=(.44,.40)   # where the triangle gets dragged to (W-heights)
def s_black(c,t):                     # 2.0 - 4.45
    c.clear(BLACK)
    z=key(t,[(1.95,560),(2.2,380),(2.85,372),(3.12,520),(4.45,560)],lambda k:out(k,3))[0]; cy=CY
    fk=p(t,1.9,2.65)
    pn=P(WHITE); yy=lambda v:cy+v*z
    e=lerp(-.55,2.1,out(fk,2)); pn.setShader(skia.GradientShader.MakeLinear([(CX+.7*z,yy(-.5)),(CX-.5*z,yy(.5))],[WHITE,mixc(BLACK,WHITE,fk*1.0)],[clamp(e*.4),clamp(max(e*.4+.02,e))] ))
    grow=1 
    hk=p(t,2.92,3.02); rk=p(t,3.1,3.35); dk=io(p(t,3.42,3.62),3)
    for n in ORDER:
        q=px(PT[n],z,CX,cy)
        if n!='play' or hk==0: c.drawPath(q,pn); c.drawPath(q,P(A(WHITE,.35*(1-fk)),2))
    ox,oy=OFF[0]*dk*z,OFF[1]*dk*z
    if dk>0:
        a=.28
        for v in ((px0,py0+.02),(px1,(py0+py1)/2)): 
            x,y=CX+v[0]*z,cy+v[1]*z; d=np.array(OFF)/np.linalg.norm(OFF); guide(c,x-d[0]*2200,y-d[1]*2200,x+d[0]*2200,y+d[1]*2200,a*dk)
        # ghost of the extrusion left behind
        for i in range(70):
            k=i/70; c.drawPath(px(PT['play'],z,CX+ox*k,cy+oy*k),P(A(0xFF7A000E,1.4/255+.008*k*k)))
        c.drawPath(px(PT['play'],z,CX,cy),P(A(0xFFB00014,.6),2))
    if hk>0:
        col=mixc(mixc(WHITE,0xFF8A8A90,hk),0xFFD6001A,rk); q=px(PT['play'],z*lerp(1,1.12,rk),CX+ox-px0*z*.0,cy+oy); c.drawPath(q,P(col)); c.drawPath(q,P(A(mixc(WHITE,0xFFFF4A5C,rk),hk),4))
    slider(c,t,1)
    tx,ty=CX+(px0+px1)/2*z+4,cy+(py0+py1)/2*z
    mx,my=250,1290
    menu(c,mx,my,p(t,3.72,3.95),0 if t>3.98 else -1,p(t,3.98,4.05))
    if t<2.3: cursor(c,*SL(slk(t)),a=1-p(t,2.2,2.3),click=1)
    elif t<3.42: x,y=key(t,[(2.5,800,1250),(2.8,tx,ty)],out); cursor(c,x,y,a=p(t,2.5,2.62),click=p(t,2.88,2.94)-p(t,3.0,3.06)+p(t,3.38,3.42))
    else: x,y=key(t,[(3.42,tx,ty),(3.62,tx+OFF[0]*z,ty+OFF[1]*z),(3.8,tx+OFF[0]*z,ty+OFF[1]*z),(3.99,mx+190,my+18),(4.4,mx+190,my+18)]); cursor(c,x,y,click=1-p(t,3.66,3.7)+p(t,4.3,4.36))
def s_launch(c,t):                    # 4.45 - 5.0 : triangle lights up
    c.clear(BLACK); k=out(p(t,4.42,4.68),4); z=560
    f=inn(p(t,4.42,4.72),2)
    for n in('left','mid','right'): c.drawPath(px(PT[n],z,CX+120*f,CY+1250*f),P(A(0xFFB8A0A4,.8*(1-p(t,4.5,4.7))),blur=14))
    menu(c,250,1290+1250*f,1-p(t,4.42,4.5),0,1)
    tc=((px0+px1)/2,(py0+py1)/2); s=lerp(1.12,1.95,k); gx=lerp(CX+(tc[0]+OFF[0])*z,540,k); gy=lerp(CY+(tc[1]+OFF[1])*z,935-60*(1-p(t,4.7,5)),k)
    q=px(PT['play'],z*s,gx-tc[0]*z*s,gy-tc[1]*z*s); lit=p(t,4.42,4.97); yy=gy+lerp(-.25,.55,lit)*z*.6
    c.drawCircle(gx,gy,330,P(A(0xFFE00018,.55),blur=110)); c.drawCircle(gx-20,yy-40,120,P(A(0xFFFF8090,.7),blur=60))
    c.drawPath(q,P(A(0xFFFF2038,.8),blur=26))
    pn=P(WHITE); pn.setShader(skia.GradientShader.MakeLinear([(0,yy-10),(0,yy+150)],[WHITE,0xFF6A0010])); c.drawPath(q,pn)
_c={}
def img(d,f):
    k=(d,f)
    if k not in _c:
        if len(_c)>4: _c.clear()
        _c[k]=skia.Image.open(f'{HERE}/frames/{d}/{f:04d}.png')
    return _c[k]
def s_neon(c,t,f):                    # 5.0 - 6.95
    c.clear(BLACK); im=img('neon',f); T=f/FPS
    hot=(1-p(T,5.4,5.75)); wh=skia.GradientShader.MakeRadial((520,960),560,[A(WHITE,.75*hot),A(0xFFBBBBBB,.28*hot),A(BLACK,0)],[0,.45,1])
    c.drawPaint(skia.Paint(Shader=wh))
    c.drawImage(im,0,0,skia.SamplingOptions(),skia.Paint(BlendMode=skia.BlendMode.kPlus if hot<=0 else skia.BlendMode.kScreen))
    for b,a in((14,.55),(60,.75),(170,.9)):
        c.drawImage(im,0,0,skia.SamplingOptions(),skia.Paint(ImageFilter=skia.ImageFilters.Blur(b,b),BlendMode=skia.BlendMode.kPlus,Alphaf=a*(1-.5*p(T,6.3,6.9))*(1-.6*hot)))
def s_small(c,t):                     # 6.95 - 7.47
    c.clear(BLACK); z=lerp(300,232,out(p(t,6.93,7.25))); 
    c.save(); c.scale(1,1); shaded(c,z,540,960); c.restore()
    x=lerp(-1.2,1.2,p(t,7.0,7.42)); c.save(); c.clipPath(path(PT.values(),z,540,960),True)
    pn=P(WHITE); pn.setShader(skia.GradientShader.MakeLinear([(540+x*z-60,900),(540+x*z+60,960)],[A(0xFF55555E,0),0xFF6A6A74,A(0xFF55555E,0)])); c.drawPaint(pn); c.restore()
WY=960
def word(c,s,cx,cy,col,off=None):
    for i,l in enumerate(LET):
        dy,a,sc=off(i) if off else (0,1,1)
        if a<=0: continue
        c.save(); c.translate(cx,cy+dy); c.scale(s,s)
        if sc!=1: b=l.getBounds(); c.translate(b.centerX(),b.bottom()); c.scale(sc,sc); c.translate(-b.centerX(),-b.bottom())
        c.drawPath(l,P(A(col,a))); c.restore()
def grid(c,col,a):
    pn=P(A(col,a),1.5)
    for i in range(0,W+1,36): c.drawLine(i,0,i,H,pn)
    for j in range(12,H+1,36): c.drawLine(0,j,W,j,pn)
def s_word(c,t):                      # 7.47 - 9.47
    top,bot=WY-.0890*940,WY+.0890*940
    if t<7.97:
        c.clear(0xFFE7E6EA); grid(c,BLACK,.07); s=lerp(960,930,p(t,7.47,7.97)); h=.089*s
        ga=p(t,7.47,7.6)
        c.drawRect(skia.Rect.MakeLTRB(0,WY-h-26,W,WY-h),P(A(RED,.2*ga))); c.drawRect(skia.Rect.MakeLTRB(0,WY+h,W,WY+h+26),P(A(RED,.2*ga)))
        q=skia.Path(); q.addOval(skia.Rect.MakeLTRB(-260,WY-h*2.2,W+260,WY+h*2.2)); c.drawPath(q,P(A(RED,.4*ga),2,PathEffect=DOT))
        def off(i): 
            j=max(0,i-1) if i>0 else 0; k=out(p(t,7.45+j*.035,7.68+j*.035),4); return ((1-k)*(-190 if j%2 else 190),min(1,k*1.6),1)
        c.save(); c.clipRect(skia.Rect.MakeLTRB(0,WY-h-26,W,WY+h+26)); word(c,s,540,WY,RED,off); c.restore()
    elif t<8.47:
        c.clear(RED); a=1-p(t,8.3,8.47); grid(c,BLACK,.09*a); s=lerp(910,820,out(p(t,7.97,8.4)))*lerp(1,.8,inn(p(t,8.33,8.47))); h=.089*s
        c.drawRect(skia.Rect.MakeLTRB(0,WY-h-26,W*lerp(1,.0,inn(p(t,8.3,8.47))),WY-h),P(A(BLACK,.2))); word(c,s,540,WY,BLACK)
    else:
        s=lerp(600,470,out(p(t,8.47,8.75))); wave=lambda t0:(lambda i:(0,1,1-.45*math.sin(math.pi*p(t,t0+i*.028,t0+.16+i*.028))))
        if t<8.97: c.clear(BLACK); word(c,s,540,WY,0xFFE3001A,wave(8.76))
        else:
            c.clear(RED); z=inn(p(t,9.25,9.47),3); word(c,lerp(470,1500,z),lerp(540,1100,z),WY,WHITE,wave(8.90) if t<9.3 else None)
def s_glassword(c,t,f): c.clear(RED); c.drawImage(img('word',f),0,0)
def s_pal(c,t):                       # 10.5 - 11.97
    c.clear(GREY); x0,w=235,152.5; hh=690; cols=[0xFF9E000D,RED,WHITE,BLACK]; m=io(p(t,11.36,11.62),3)
    tgt=[('left',0xFF111113),('mid',0xFF111113),('play',RED),('right',0xFF111113)]; z=lerp(470,330,out(p(t,11.5,11.9)))
    if t<11.62:
        O={'left':(LO,),'mid':(MO,),'right':(RO,)}
        for i,(n,tc) in enumerate(tgt):
            k=back(p(t,10.45+i*.03+(.05 if i in(0,3) else 0),10.72+i*.03),1.2); ex=inn(p(t,11.25,11.36))*(.05 if i==2 else 0); h=hh*k*(1-ex)
            r=lrect(0,1)*[w,h]+[x0+i*w,960]
            if n=='play':
                o=PT['play']; br=int(np.argmax(o[:,0])); up=sorted((o[br-5],o[(br+5)%len(o)]),key=lambda v:v[1]); o,_=corr(o,[o[np.argmin(o@[1,1.8])],up[0],up[1],o[np.argmin(o@[1,-1.8])]])
            else: o=O[n][0]
            pts=lerp(r,o*470+[540,960],m) if m>0 else r
            c.drawPath(path([pts]),P(mixc(cols[i],tc,m)))
            a=p(t,10.6,10.75)*(1-p(t,11.33,11.42))
            if a>0:
                c.save(); c.translate(x0+(i+.5)*w,960); c.rotate(-90)
                if i==2: word(c,430,0,0,BLACK,lambda _:(0,a,1))
                else: s=['#9E000D','#DB0012','','#000000'][i]; ft=F(22,600); c.drawString(s,-ft.measureText(s)/2,8,ft,P(A(WHITE,a)))
                c.restore()
    else: shaded(c,z,540,960,'dark')
IRI=skia.RuntimeEffect.MakeForShader('''
uniform float t; uniform float3 g;
half3 ramp(float x){ x=fract(x); 
 half3 c[10]; c[0]=half3(.30,0,.03);c[1]=half3(.72,.02,.07);c[2]=half3(1,.45,.1);c[3]=half3(1,.88,.25);c[4]=half3(.25,.9,.95);c[5]=half3(.35,.3,1);c[6]=half3(.95,.25,.75);c[7]=half3(1,.93,.95);c[8]=half3(1,1,1);c[9]=half3(.62,.03,.08);
 float f=x*10.; int i=int(floor(f)); float k=smoothstep(0.,1.,f-floor(f)); half3 a=c[0]; half3 b=c[0];
 for(int j=0;j<10;j++){ if(j==i)a=c[j]; if(j==i+1||(i==9&&j==0))b=c[j]; } return mix(a,b,half(k)); }
half4 main(float2 p){ float2 q=(p-g.xy)/g.z; 
 float v=q.y*.85+.30*sin(q.x*2.3+t*1.1)+.16*sin(q.y*4.-q.x*3.+t*1.7)-t*.62;
 half3 c=ramp(v); c*=half(.9+.18*sin(q.x*5.+t*2.)); return half4(min(c,half3(1)),1); }''')
IRI=IRI[0] if isinstance(IRI,tuple) else IRI
def fl(*v): return skia.Data.MakeWithCopy(np.array(v,np.float32).tobytes())
def s_iri(c,t):                       # 11.97 - 12.97
    c.clear(RED); z=560*lerp(.72,1,back(p(t,11.93,12.2)))*lerp(1,.45,inn(p(t,12.8,12.99))); cx,cy=540,940
    w=path(PT.values(),z,cx,cy)
    c.save(); c.translate(0,46); c.drawPath(w,P(A(0xFF4A0006,.95),blur=60)); c.restore(); c.drawPath(w,P(A(0xFF5A0008,.5),blur=22))
    for n in ORDER:
        pn=P(WHITE); pn.setShader(IRI.makeShader(fl(t-12,cx+{'left':0,'mid':60,'right':-30,'play':130}[n],cy+{'left':0,'mid':70,'right':40,'play':-90}[n],z))); c.drawPath(px(PT[n],z,cx,cy),pn)
    c.save(); c.clipPath(w,True); c.drawPath(w,P(A(0xFF400008,.55),16,blur=5)); c.drawPath(w,P(A(WHITE,.95),7)); c.restore()
_ball=skia.Surface(1024,1024); _b=_ball.getCanvas(); _b.clear(BLACK)
_b.drawPath(path(PT.values(),355,512,512),P(WHITE)); BALL=_ball.makeImageSnapshot()
SPH=skia.RuntimeEffect.MakeForShader('''
uniform shader tex; uniform float3 g; uniform float yaw; uniform float lit;
half4 main(float2 p){ float2 q=(p-g.xy)/g.z; float d=dot(q,q); if(d>1.) return half4(0);
 float3 n=float3(q.x,q.y,sqrt(1.-d)); float s=sin(yaw),c=cos(yaw); float3 m=float3(n.x*c+n.z*s,n.y,-n.x*s+n.z*c);
 half3 col=half3(.0); if(m.z>0.){ float2 uv=float2(atan(m.x,m.z),asin(m.y))*(1024./2.7)+512.; col=tex.eval(uv).rgb; }
 float3 L=normalize(float3(.25,-.75,.75)); float df=max(dot(n,L),0.); float sp=pow(max(dot(normalize(L+float3(0,0,1)),n),0.),14.);
 float sh=mix(1.,.30+.75*df,lit); half3 r=col*half(sh)+half3((.018+.16*df*df+.30*sp)*lit); float a=1.-smoothstep(1.-2.5/g.z,1.,sqrt(d)); return half4(r*half(a),half(a)); }''')
SPH=SPH[0] if isinstance(SPH,tuple) else SPH
def s_ball(c,t):                      # 12.97 - 13.98
    bg=mixc(0xFF262626,0xFF3C3C3C,p(t,13.3,13.65)); bg=mixc(bg,LIGHT,inn(p(t,13.62,14.0),2)); c.clear(bg)
    r=lerp(1100,150,out(p(t,12.95,13.12),3)); r=lerp(r,178,spring(t-13.12,2.4,7)); r*=lerp(1,1.0,1); bl=lerp(120,0,p(t,12.95,13.12))+26*math.sin(math.pi*p(t,13.18,13.34))
    yaw=2.4*inn(p(t,13.5,13.98),2); lit=p(t,13.4,13.62); y=960-10*math.sin(math.pi*p(t,13.5,13.9)); r*=1+.25*inn(p(t,13.86,13.99))
    if bl>.5: c.drawCircle(540,y,r,P(BLACK,blur=bl)); c.save(); c.translate(540,y); z=lerp(230,.0+178*.86,p(t,12.95,13.12)); c.drawPath(path(PT.values(),z),P(WHITE)); c.restore()
    else:
        ch=skia.RuntimeEffectChildPtr(BALL.makeShader(skia.TileMode.kClamp,skia.TileMode.kClamp,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)))
        pn=P(WHITE); pn.setShader(SPH.makeShader(fl(540,y,r,yaw,lit),skia.SpanRuntimeEffectChildPtr(ch,1))); c.drawCircle(540,y,r+2,pn)
_box=None
def s_bucket(c,t,f):                  # 13.98 - 15.95
    global _box
    red=t>=14.97; c.clear(RED if red else LIGHT)
    if t<15.95: c.drawImage(img('bucket',min(f,478)),0,0)
    if _box is None:
        try:_box=json.load(open(HERE+'/frames/box.json'))
        except Exception:_box={}
    b=_box.get(str(f)); a=p(t,14.97,15.05)*(1-p(t,15.48,15.55))
    mx,my=lerp(700,770,out(p(t,14.97,15.12))),985
    if b and a>0:
        q=skia.Path(); q.addPoly([skia.Point(*v) for v in b],True); c.drawPath(q,P(A(WHITE,a),3))
        for x,y in b: c.drawRect(skia.Rect.MakeXYWH(x-7,y-7,14,14),P(A(WHITE,a)))
    menu(c,mx,my,p(t,15.0,15.14)*(1-p(t,15.44,15.52)),3 if t>15.1 else -1,p(t,15.25,15.3))
    x,y=key(t,[(13.98,1000,1420),(14.35,575,1010),(15.1,560,1000),(15.24,960,1163),(15.45,960,1163),(15.75,745,900),(16.0,745,900),(16.12,560,960)])
    cursor(c,x,y,tag=1-p(t,14.33,14.4)+p(t,15.55,15.65),click=p(t,14.9,14.96)-p(t,15.03,15.08)+p(t,15.3,15.34)-p(t,15.4,15.44)+p(t,16.1,16.14))
def s_end(c,t):                       # 16.15 - 17.6
    c.clear(RED); z=430
    for i,n in enumerate(('play','left','right','mid')):
        t0=16.13+[0,.07,.11,.15][i]; k=back(p(t,t0,t0+.3),1.5)
        if k<=0: continue
        x0,y0,x1,y1=bb(n); m=((x0+x1)/2,(y0+y1)/2); s=z*k; c.drawPath(px(PT[n],s,540+m[0]*(z-s),850+m[1]*(z-s)),P(WHITE))
    word(c,560,540,1190,WHITE,lambda i:((1-out(p(t,16.45+i*.03,16.72+i*.03)))*70,p(t,16.45+i*.03,16.62+i*.03),1))
    x,y=key(t,[(16.12,560,960),(16.3,560,960),(16.75,850,1235)]); cursor(c,x,y,click=1-p(t,16.16,16.24))
def draw(c,t,f):
    if t<2.0: s_draw(c,t)
    elif t<4.44: s_black(c,t)
    elif t<4.985: s_launch(c,t)
    elif t<6.97: s_neon(c,t,f)
    elif t<7.47: s_small(c,t)
    elif t<9.47: s_word(c,t)
    elif t<10.48: s_glassword(c,t,f)
    elif t<11.97: s_pal(c,t)
    elif t<12.97: s_iri(c,t)
    elif t<13.98: s_ball(c,t)
    elif t<16.13: s_bucket(c,t,f)
    else: s_end(c,t)
CUTS=(2.0,4.44,4.985,6.97,7.47,7.97,8.47,8.97,9.47,10.48,11.97,12.97,13.98,14.97,16.13)
def frame(f,sub=14):
    t0=f/FPS; seg=sum(t0>=x for x in CUTS); acc=np.zeros((H,W,4),np.float32); s=skia.Surface(W,H); n=0
    if 4.985<=t0<6.97 or 9.47<=t0<10.48: sub=1
    for i in range(sub):
        t=t0+(i/sub)*.55/FPS
        if sum(t>=x for x in CUTS)!=seg: break
        c=s.getCanvas(); c.resetMatrix(); draw(c,t,f); acc+=s.toarray(colorType=skia.kRGBA_8888_ColorType); n+=1
    return (acc/n+.5).astype(np.uint8)
if __name__=='__main__':
    import cv2
    a,b=int(sys.argv[1]),int(sys.argv[2]); st=int(sys.argv[3]) if len(sys.argv)>3 else 1; d=sys.argv[4] if len(sys.argv)>4 else 'out'; os.makedirs(f'{HERE}/frames/{d}',exist_ok=True)
    for f in range(a,b+1,st): cv2.imwrite(f'{HERE}/frames/{d}/{f:04d}.png',frame(f)[...,2::-1],[cv2.IMWRITE_PNG_COMPRESSION,1])

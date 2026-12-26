# final 4K compositor: python comp.py OUT.mp4 f0 f1 [--stills f,f,..]
import numpy as np,cv2,json,os,subprocess,sys,tm
cv2.setNumThreads(1)
W,H=2160,3840; FPS=24
SH=[('s1',0,82),('s2',82,170),('s3a',170,216),('s3b',216,308),('s4',308,348),('s5',348,516)]
sm=lambda x:(lambda u:u*u*(3-2*u))(min(max(x,0),1)); out=lambda x:1-(1-min(max(x,0),1))**3
CAP=[('q',.35,3.12,(0,0,1.5,1.7,1.95,2.45)),('r',3.75,6.95,None),('m1',7.35,8.75,None),('m2',9.25,10.42,None),('m3',10.70,11.78,None),('m4',12.0,12.62,None),
     ('lo',9.05,12.6,None),('ln',9.15,12.6,None),('p',12.95,14.25,None),('a1',14.6,16.08,None),('a2',16.32,18.15,None),('z1',18.6,99,None),('z2',19.4,99,None)]
meta=json.load(open('tx/meta.json')); cache={}
def layer(id):
    if id not in cache:
        L=[]
        for i in range(meta[id]):
            a=cv2.imread(f'tx/{id}_{i}.png',-1); ys,xs=np.where(a[...,3]>0); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
            p=60; c=cv2.copyMakeBorder(a[y0:y1,x0:x1],p,p,p,p,cv2.BORDER_CONSTANT).astype(np.float32)/255; c[...,:3]*=c[...,3:]
            L.append((c,x0-p,y0-p))
        cache[id]=L
    return cache[id]
def over(F,c,x,y,op=1.):
    x=int(round(x));y=int(round(y));h,w=c.shape[:2];X0,Y0=max(x,0),max(y,0);X1,Y1=min(x+w,W),min(y+h,H)
    if X1<=X0 or Y1<=Y0:return
    c=c[Y0-y:Y1-y,X0-x:X1-x]*op; R=F[Y0:Y1,X0:X1]; R*=1-c[...,3:]; R+=c[...,:3]
# --- logo: artwork untouched; only invisible stray alpha outside the mark is cleared
lg=cv2.imread('/root/.claude/uploads/f84811e9-bcdf-540a-92c3-a1a361d0693c/ba450d5c-image.png',-1).astype(np.float32)/255
al=lg[...,3]; keep=cv2.dilate((cv2.morphologyEx((al>.5).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9)))),np.ones((7,7))); al*=keep; lg[...,:3]*=al[...,None]
lg=lg[140:1150,100:1140]
def logo(F,t):
    a=sm((t-14.55)/.7)
    if a<=0:return F
    k=out((t-18.35)/.8); s=1.28+.05*(t-14.5)/4+.14*k+.012*max(0,t-19.1)
    s*=1+.10*(1-out((t-14.55)/1.1))
    h,w=lg.shape[:2]; cx,cy=W/2,H*(.375-.005*k); A=np.float32([[s,0,cx-w/2*s],[0,s,cy-h/2*s]])
    L=cv2.warpAffine(lg,A,(W,H),flags=cv2.INTER_CUBIC if s<1.6 else cv2.INTER_LANCZOS4); L=np.clip(L,0,1)
    # red back-light behind the mark
    m=cv2.resize(L[...,3],(270,480),interpolation=cv2.INTER_AREA); g=cv2.GaussianBlur(m,(0,0),34)*.55+cv2.GaussianBlur(m,(0,0),12)*.35
    hit=np.exp(-max(0,t-18.4)*2.2) if t>=18.4 else 0
    g=cv2.resize(g,(W,H),interpolation=cv2.INTER_CUBIC)*a*(.42+.25*k+.9*hit)
    F+=g[...,None]*np.float32([.05,.03,1.])
    F*=1-L[...,3:]*a; 
    # light sweep: specular glint gliding across the mark (screened, brief)
    sw=0
    for t0 in(15.0,18.55):
        u=(t-t0)/1.0
        if 0<u<1:
            X=(np.arange(W)[None,:]+.45*np.arange(H)[:,None])/W; c0=-.1+u*2.1; sw=np.exp(-((X-c0)/.07)**2)*.38*np.sin(np.pi*u)
    C=L[...,:3]*a
    if not np.isscalar(sw): C=C+(sw*L[...,3]*a)[...,None]*(1-C)
    F+=C; return F
yy,xx=np.mgrid[0:480,0:270].astype(np.float32); vig=1-.42*np.clip((((xx-135)/190)**2+((yy-240)/330)**2)-.25,0,1); vig=cv2.resize(vig,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]
SC={}
def scrim(yc,h):
    if (yc,h) not in SC: y=np.arange(H)/H; SC[(yc,h)]=np.exp(-((y-yc)/h)**4)[:,None,None].astype(np.float32)
    return SC[(yc,h)]
def plate(s,i,cut):
    p=f'R/{s}_{i:03d}.exr'
    while not os.path.exists(p) and i>0 and '--draft' in sys.argv: i-=1; p=f'R/{s}_{i:03d}.exr'
    a=tm.load(p); h=a.shape[0]; c=np.minimum(a,9)
    q=cv2.resize(c,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)     # bloom + volumetric-style haze
    g=cv2.GaussianBlur(q,(0,0),1.6)*.10+cv2.GaussianBlur(q,(0,0),6)*.07+cv2.GaussianBlur(q,(0,0),26)*.07+cv2.GaussianBlur(q,(0,0),70)*.05
    st=cv2.GaussianBlur(np.maximum(q-1.2,0),(0,0),sigmaX=26,sigmaY=.7)*.05   # faint anamorphic streak
    a=a+cv2.resize(g+st,(a.shape[1],h),interpolation=cv2.INTER_CUBIC)
    return a
def shake(t): return sum(np.exp(-(t-h)*7)*A*np.array([np.sin((t-h)*71),np.cos((t-h)*83)]) for h,A in((3.42,16),(12.83,12),(18.4,14)) if t>=h)+np.zeros(2)
def frame(n):
    t=n/FPS; s,a,b=next(x for x in SH if x[1]<=n<x[2]); A=plate(s,n-a,0)
    d0,d1=n-a,b-1-n                                     # whip / motion-blur transitions
    k=0; vert=False
    if a>0 and d0<4: k=(4-d0)/4
    if s!='s5' and d1<3: k=max(k,(3-d1)/3)
    if k and s!='s1' or (s=='s1' and k):
        L=int(A.shape[0]*.075*k**1.5)|1
        if L>3:
            hz=s not in('s4','s5') and not(s=='s3b' and d1<3)
            for _ in range(3): A=cv2.blur(A,(L,1) if hz else (1,L))
    A=tm.aces(A*1.08)**(1/2.2)
    z=1+.0; F=cv2.resize(A.astype(np.float32),(W,H),interpolation=cv2.INTER_LANCZOS4); F=np.clip(F,0,1)
    bl=cv2.GaussianBlur(F,(0,0),2.2); F=np.clip(F+.45*(F-bl),0,1)     # recover edge acuity after upscale
    dx=shake(t); 
    if np.abs(dx).max()>.4: F=cv2.warpAffine(F,np.float32([[1.012,0,dx[0]-.006*W],[0,1.012,dx[1]-.006*H]]),(W,H),borderMode=cv2.BORDER_REFLECT)
    F*=vig
    for h,g in((3.42,.5),(12.83,.35)):
        if t>=h-1e-3: F+=(1-F)*g*np.exp(-(t-h)*12)*np.float32([.55,.5,1.])
    if s=='s5': F*=1-.68*scrim(.72,.14)*sm((t-14.6)/.4); F=logo(F,t)
    for id,t0,t1,cues in CAP:
        if not(t0<=t<t1+.3):continue
        L=layer(id); y=np.mean([l[2]+l[0].shape[0]/2 for l in L])/H; o=1-sm((t-t1)/.25)
        if id[0] not in 'zal': F*=1-.55*scrim(round(y,3),.115)*sm((t-t0)/.3)*o
        for i,(c,x,yy0) in enumerate(L):
            u=(t-t0-(cues[i] if cues else i*(.055 if len(L)>5 else .09)))/.42
            if u<=0:continue
            e=out(u); op=min(1,u*1.6)*o; bl=(1-e)*16+(1-o)*10; S=1+.0*t
            if bl>.6: c=cv2.GaussianBlur(c,(0,0),bl)
            if e>.0:  # soft dark + coloured glow for legibility
                key=(id,i); G=cache.setdefault(('g',)+key,cv2.GaussianBlur(L[i][0],(0,0),20))
                q=G.copy(); q[...,:3]*=.35; over(F,q,x,yy0+(1-e)*46,op*.75)
            over(F,c,x,yy0+(1-e)*46-(1-o)*20,op)
    f0=sm(t/.35)*(1-sm((t-21.15)/.33)*1.0)
    F*=f0
    rng=np.random.default_rng(n); g=cv2.resize(rng.standard_normal((H//2,W//2)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]
    F+=g*.011*(.4+F.mean(2,keepdims=True))
    return (np.clip(F,0,1)*255+.5).astype(np.uint8)
if __name__=='__main__':
    if '--stills' in sys.argv:
        fs=list(map(int,sys.argv[sys.argv.index('--stills')+1].split(','))); I=[cv2.resize(frame(n),(432,768),interpolation=cv2.INTER_AREA) for n in fs]
        cv2.imwrite(sys.argv[1],np.vstack([np.hstack(I[i:i+6]+[I[0]*0]*(6-len(I[i:i+6]))) for i in range(0,len(I),6)])); sys.exit()
    f0,f1=int(sys.argv[2]),int(sys.argv[3])
    P=subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset veryfast -crf 12 -threads 2 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 {sys.argv[1]}',shell=True,stdin=subprocess.PIPE)
    for n in range(f0,f1): P.stdin.write(frame(n).tobytes())
    P.stdin.close(); P.wait()

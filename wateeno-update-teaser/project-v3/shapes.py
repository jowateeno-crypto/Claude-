import uharfbuzz as hb,json,pathops,numpy as np,potrace
from fontTools.ttLib import TTFont
from fontTools.pens.transformPen import TransformPen
from PIL import Image
from scipy import ndimage as nd
F='../v2/node_modules/@fontsource/ibm-plex-sans-arabic/files/ibm-plex-sans-arabic-arabic-%s-normal.woff2'
FT={}
for w in('700','500'):
    t=TTFont(F%w);t.flavor=None;t.save(f'p{w}.ttf');FT[w]=(t,hb.Font(hb.Face(open(f'p{w}.ttf','rb').read())))
W={'upd':'تحديث','new':'جديد','imp':'تحسينات','perf':'في الأداء','chg':'تغييرات','spec':'مميزة','gam':'ألعاب','newf':'جديدة','surp':'مفاجآت','swt':'حلوة','soon':'قريـــبًا','gn':'ألعاب جديدة'}
out={}
def segs(path):
    C=[];cur=None
    for v,p in path.segments:
        if v=='moveTo':cur=[list(p[0])];C.append(dict(s=list(p[0]),c=[]));last=p[0]
        elif v=='lineTo':C[-1]['c'].append(['l',*map(list,p)]);last=p[0]
        elif v=='curveTo':C[-1]['c'].append(['c',*map(list,p)]);last=p[-1]
        elif v=='qCurveTo':
            q=list(p)
            for i in range(len(q)-1):
                a=q[i];b=q[i+1] if i==len(q)-2 else((q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2)
                C[-1]['c'].append(['c',[last[0]+2/3*(a[0]-last[0]),last[1]+2/3*(a[1]-last[1])],[b[0]+2/3*(a[0]-b[0]),b[1]+2/3*(a[1]-b[1])],list(b)]);last=b
    return C
for k,s in W.items():
    t,f=FT['700'];gs=t.getGlyphSet();b=hb.Buffer();b.add_str(s);b.guess_segment_properties();hb.shape(f,b);x=0;P=pathops.Path()
    for i,p in zip(b.glyph_infos,b.glyph_positions):
        gs[t.getGlyphName(i.codepoint)].draw(TransformPen(P.getPen(glyphSet=gs),(1,0,0,1,x+p.x_offset,p.y_offset)));x+=p.x_advance
    P.simplify(fix_winding=True);out[k]=dict(c=segs(P),b=P.bounds)
m=np.array(Image.open('mask.png'))>0;m=nd.binary_opening(m,iterations=2);l,n=nd.label(m);keep=np.zeros_like(m)
for i in range(1,n+1):
    q=l==i;ys,xs=np.where(q)
    if q.sum()>700 and not(ys.min()<310) and q.sum()/((np.ptp(ys)+1)*(np.ptp(xs)+1))>.2:keep|=q
def trace(m):
    m=nd.gaussian_filter(nd.zoom(m.astype(float),2,order=1),1.6)>.5
    C=[]
    for c in potrace.Bitmap(m).trace(turdsize=20,alphamax=1.1,opttolerance=.4):
        if max(abs(g.end_point.x-c.start_point.x) for g in c.segments)>m.shape[1]*.9:continue
        f=lambda p:[p.x/2,-p.y/2];d=dict(s=f(c.start_point),c=[])
        for g in c.segments:
            if g.is_corner:d['c']+=[['l',f(g.c)],['l',f(g.end_point)]]
            else:d['c'].append(['c',f(g.c1),f(g.c2),f(g.end_point)])
        C.append(d)
    return C
yy=np.arange(m.shape[0])[:,None]*np.ones((1,m.shape[1]))
def rdp(P,e):
    a,b=P[0],P[-1];d=b-a;L=np.hypot(*d)
    h=np.abs(d[0]*(P[:,1]-a[1])-d[1]*(P[:,0]-a[0]))/L if L>1e-6 else np.hypot(*(P-a).T)
    i=int(h.argmax())
    return [0,len(P)-1] if h[i]<e else rdp(P[:i+1],e)[:-1]+[i+j for j in rdp(P[i:],e)]
def rtri(A,rad):
    o=[];n=len(A)
    for i in range(n):
        p,a,b=A[i],A[i-1],A[(i+1)%n];u=(a-p)/np.linalg.norm(a-p);v=(b-p)/np.linalg.norm(b-p);h=np.arccos(u@v)/2;t=rad/np.tan(h);c=p+(u+v)/np.linalg.norm(u+v)*rad/np.sin(h)
        s0,s1=p+u*t-c,p+v*t-c;w=np.arccos(np.clip(s0@s1/rad**2,-1,1))
        o+=[c+(np.sin((1-k)*w)*s0+np.sin(k*w)*s1)/np.sin(w) for k in np.linspace(0,1,14)]
    return np.array(o)
def clean(Q):
    w,h=np.ptp(Q,0)
    if w<140 and h<140: # play button: exact rounded triangle fitted to the traced box
        x0,y0=Q.min(0);x1,y1=Q.max(0);cy=(y0+y1)/2;rad=11.;A=np.array([[x0,y0-9.],[x1+10,cy],[x0,y1+9.]])
        T=rtri(A,rad);T=(T-T.min(0))/np.ptp(T,0)*[w,h]+[x0,y0];return T
    # start at a corner far from straight runs
    st=int((Q[:,1]).argmax());Q=np.roll(Q,-st,0);P=np.vstack([Q,Q[:1]]);K=rdp(P,2.2);o=[]
    for a,b in zip(K,K[1:]):
        if np.linalg.norm(P[b]-P[a])>70:o+=[(P[a],1),(P[b],1)]
        else:o+=[(p,0) for p in P[a:b]]
    X=np.array([p for p,_ in o]);S=np.array([f for _,f in o]);k=np.r_[True,np.linalg.norm(np.diff(X,axis=0),axis=1)>1.2];X,S=X[k],S[k]
    for _ in range(3):
        Y=(np.roll(X,1,0)+2*X+np.roll(X,-1,0))/4;X=np.where((S==1)[:,None],X,Y)
    return X
def dense(C):
    R=[]
    for c in C:
        P=[np.array(c['s'])]
        for g in c['c']:
            if g[0]=='l':P.append(np.array(g[1]))
            else:
                a,b,d,e=P[-1],*map(np.array,g[1:])
                n=max(2,int(np.linalg.norm(e-a)/6)+4)
                P+=[(1-u)**3*a+3*u*(1-u)**2*b+3*u*u*(1-u)*d+u**3*e for u in np.linspace(0,1,n+1)[1:]]
        Q=[P[0]]
        for p in P[1:]:
            if np.linalg.norm(p-Q[-1])>1.6:Q.append(p)
        if np.linalg.norm(Q[-1]-Q[0])<1.6:Q.pop()
        Q=clean(np.array(Q));R.append(dict(s=Q[0].tolist(),c=[['l',q.tolist()] for q in Q[1:]]))
    return R
out['W']=dict(c=dense(trace(keep&(yy<900))));out['name']=dict(c=trace(keep&(yy>900)))
print({k:(len(v['c'])) for k,v in out.items()});json.dump(out,open('shapes.json','w'))

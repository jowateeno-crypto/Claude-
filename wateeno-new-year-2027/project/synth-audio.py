"""Original soundtrack, 26 s, 96 BPM, cut to the picture."""
import numpy as np, wave, sys
from scipy.signal import butter, sosfilt, fftconvolve
SR=44100; N=int(26*SR); rng=np.random.default_rng(7); mus=np.zeros((N,2)); drm=np.zeros((N,2)); fx=np.zeros((N,2))
T=lambda d:np.arange(int(d*SR))/SR
def add(b,s,t,g=1,pan=0.):
    i=int(t*SR)
    if i<0: s=s[-i:]; i=0
    s=s[:max(0,N-i)]; b[i:i+len(s),0]+=s*g*np.sqrt((1-pan)/2)*1.41; b[i:i+len(s),1]+=s*g*np.sqrt((1+pan)/2)*1.41
def filt(s,f,k='low',o=2): return sosfilt(butter(o,f,k,fs=SR,output='sos'),s)
nz=lambda d:rng.standard_normal(int(d*SR)); hz=lambda m:440*2**((m-69)/12)
def saw(f,d,n=5,det=.006): t=T(d); return sum(2*((f*(1+det*(k-(n-1)/2)/n*2)*t+rng.random())%1)-1 for k in range(n))/n
def kick(): t=T(.42); return np.tanh(1.8*np.sin(2*np.pi*np.cumsum(46+150*np.exp(-t*38))/SR)*np.exp(-t*7.5))+.25*filt(nz(.42),3000,'high')*np.exp(-t*300)
def clap(): t=T(.28); return filt(nz(.28),[900,6000],'band')*sum(np.where(t>=o,np.exp(-(t-o)*(160 if o<.02 else 20)),0) for o in (0,.011,.022))
def hat(d=.018): t=T(.12); return filt(nz(.12),7500,'high')*np.exp(-t/d)
def sweep(d,f0,f1,pk=.8):  # whoosh; its peak lands at pk*d
    x=nz(d); t=T(d)/d; o=np.zeros_like(x); B=1024; w=np.hanning(B)
    for i in range(0,len(x)-B,B//2):
        F=np.fft.rfft(x[i:i+B]*w); fr=np.fft.rfftfreq(B,1/SR)+1; c=f0*(f1/f0)**(i/len(x)); o[i:i+B]+=np.fft.irfft(F*np.exp(-(np.log(fr/c)/.55)**2),B)
    return o*np.where(t<pk,(t/pk)**3,np.exp(-(t-pk)*12))*2.2
def boom(d=2.6,f=38): t=T(d); return np.tanh(2*np.sin(2*np.pi*np.cumsum(f+70*np.exp(-t*9))/SR)*np.exp(-t*1.7))+.5*filt(nz(d),900)*np.exp(-t*5)
def crash(d=3): t=T(d); return filt(nz(d),3500,'high')*np.exp(-t*1.7)
def bell(f,d=1.6): t=T(d); return sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t*k) for r,a,k in ((1,1,3),(2.01,.5,5),(3.98,.3,8),(6.7,.12,14)))
def pluck(f,d=.45,c=2600): t=T(d); return filt(saw(f,d,3),c)*np.exp(-t*9)*np.minimum(t/.003,1)
ch=[[50,57,62,65,69],[46,53,58,62,65],[41,53,57,60,65],[48,55,60,64,67]]; bass=[38,34,29,36]   # Dm Bb F C
B=.625; SC=(3.75,6.25,8.75,11.25,13.75); DROP,END=16.25,21.25
# opening hit → groove (beat 2…26) → drop (16.25) → logo (21.25)
for b in range(2,33):
    t=b*B; d=t>=DROP
    if DROP-B*1.5<t<DROP: continue
    add(drm,kick(),t,1 if d else .8 if t>=3.75 else .6)
    if t>=3.75:
        b%2 and add(drm,clap(),t,.5 if d else .34); add(drm,hat(.04 if d else .018),t+B/2,.25 if d else .20,.2); [add(drm,hat(.009),t+k*B/4,.10,-.3) for k in (1,3)]
        if b%4==2: add(drm,kick(),t+B*.75,.5)
def pad(c,t,d,cut,g,lift=0,duck=False):
    tt=T(d); e=np.minimum(tt/.02,1)*np.minimum((d-tt)/.06,1)
    if duck: e=e*(1-.7*np.exp(-(tt%B)*8))
    add(mus,filt(sum(saw(hz(n+lift),d,6,.01) for n in c),cut)/5*e,t,g)
pad(ch[0],0,3.0,5200,.42,12); add(mus,np.tanh(2*filt(saw(hz(38),2.4,2),260))*np.exp(-T(2.4)*1.1),0,.45)
for k,n in enumerate([74,77,81,86,89,93]): add(mus,bell(hz(n),2),.3+k*B/4,.12,(-1)**k*.5)
for i,t in enumerate((1.25,)+SC):
    c=ch[i%4]; bs=bass[i%4]; d=2.5 if t>1.25 else 2.5
    pad(c,t,d,700+i*330,.24+.02*i)
    for k in range(16): 
        if k%4 and t>1.3 and not(i==5 and k>11): x=T(B/4); add(mus,np.tanh(2*filt(saw(hz(bs+12),B/4,2),420+40*i))*np.exp(-x*9),t+k*B/4,.34)
        add(mus,pluck(hz(c[[1,3,4,2][k%4]]+12+(12 if k%8==6 else 0)),.32,1400+i*450),t+k*B/4,.13,.5*(-1)**k)
for i,(c,t,d) in enumerate(((ch[0],DROP,2.5),(ch[1],DROP+2.5,1.25),(ch[2],DROP+3.75,1.25))):
    pad(c,t,d,7000,.55,12,True); x=T(d); add(mus,np.tanh(2.2*filt(saw(hz(bass[i]+12),d,2),300))*(1-.7*np.exp(-(x%B)*8)),t,.42)
    for k in range(round(d/(B/4))): add(mus,pluck(hz([[74,77,81,86],[74,77,82,86],[72,77,81,84]][i][[0,1,2,3,2,1,2,1][k%8]]),.42,5400),t+k*B/4,.20,.6*(-1)**k)
t=T(4.7); s=sum(saw(hz(n+12),4.7,7,.01) for n in [50,57,62,66,69,74])/6; add(mus,filt(s,3200)*np.exp(-t*.65)*np.minimum(t/.01,1)*np.minimum((4.7-t)/.8,1),END,.55)   # D major resolve
for k,n in enumerate([74,78,81,86,90,93]): add(mus,bell(hz(n),2.4),END+.55+k*B/4,.12,(-1)**k*.5)
# picture sync
for c,g in zip(SC+(19.97,END),(.65,.6,.55,.55,.55,.6,.7)): add(fx,sweep(.95,250,4200),c-.76,g)
for c in SC: add(fx,boom(1.1),c,.38); add(fx,bell(hz(86),.5),c+.02,.11)
for k in range(14): add(fx,pluck(hz(74+[0,3,5,7,10,12,15][k%7]),.12,4000),8.85+k*.07,.10,(k/7-1)*.5)   # star being drawn
for k in range(9): add(fx,np.sin(2*np.pi*np.cumsum(420+k*40+900*T(.09)/.09)/SR)*np.sin(np.pi*T(.09)/.09)**2,11.33+k*.085,.16,(-1)**k*.5) # droplets
t=T(1.7); add(fx,filt(nz(1.7),1500,'high')*(t/1.7)**3,14.47,.30); add(fx,np.sin(2*np.pi*np.cumsum(180*2**(t/1.7*2.4))/SR)*(t/1.7)**2.5,14.47,.20)
for c in (0,DROP,END): add(fx,boom(3.2,34),c,.95); add(fx,crash(),c,.34)
def fw(t0,g,pan): t=T(1.1); add(fx,filt(nz(1.1),700)*np.exp(-t*9),t0,g,pan); cr=filt(nz(1.1),4000,'high')*(rng.random(len(t))>.985)*np.exp(-t*3.2)*np.minimum(t/.12,1); add(fx,cr,t0,g*4,pan)
for a,g,pn in ((.1,.25,0),(16.35,.25,0),(21.27,.3,-.4),(21.75,.3,.4),(22.25,.28,0),(22.75,.28,.5),(23.15,.25,-.5),(23.75,.2,.2),(24.25,.14,-.3)): fw(a,g,pn)
for b in (mus,drm): b[int(16.14*SR):int(DROP*SR)]*=0
L=int(2.2*SR); ir=np.stack([filt(rng.standard_normal(L),5500)*np.exp(-np.arange(L)/SR*3.1) for _ in (0,1)],1); ir/=np.sqrt((ir**2).sum(0))
send=mus*.35+fx*.35+drm*.07; wet=np.stack([fftconvolve(send[:,k],ir[:,k])[:N] for k in (0,1)],1)
m=mus+drm*.8+fx*.85+wet*.55; m=np.stack([filt(m[:,k],28,'high') for k in (0,1)],1); m/=np.percentile(np.abs(m),99.7); m=np.tanh(m*1.05)
m[-int(.9*SR):]*=np.linspace(1,0,int(.9*SR))[:,None]**1.5; m*=.89/np.abs(m).max()
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes())

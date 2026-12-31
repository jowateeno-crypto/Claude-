"""Original 120 BPM soundtrack + UI sound design -> audio_raw.wav
Sparse club groove: kick / clap alternating, bright off-beat hats, reese sub drone, a held pad that climbs in the last third,
full stop before PLAY fires (4.05-4.5 s) and before the phone section (12.6-13.0 s)."""
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=48000; D=17.6; N=int(SR*D); rng=np.random.default_rng(11)
B={k:np.zeros((N,2)) for k in('kick','drum','bass','pad','fx','rev')}
T=lambda d:np.arange(int(SR*d))/SR
m=lambda n:440*2**((n-69)/12)
def flt(x,f,kind,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
def add(b,t,x,g=1.,pan=0.,rev=0.):
    if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4)*1.41,x*np.sin((pan+1)*np.pi/4)*1.41],1)
    i=max(0,int(t*SR)); x=x[:N-i]; B[b][i:i+len(x)]+=x*g
    if rev: B['rev'][i:i+len(x)]+=x*g*rev
def seg(t0,t1,a=.004,r=.012):
    t=np.arange(N)/SR; return np.clip((t-t0)/a,0,1)*np.clip((t1-t)/r,0,1)
wn=lambda n:rng.normal(size=n)
# ---- instruments
def kick():
    t=T(.34); f=43+150*np.exp(-t*42)+30*np.exp(-t*9); x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4)*(1/(1+np.exp((t-.125)*55)))
    return np.tanh(2.1*x)*.95+flt(wn(t.size),[1500,9000],'band')*np.exp(-t*260)*.8
def clap():
    t=T(.42); w=wn(t.size); e=sum((t>=d)*np.exp(-np.maximum(t-d,0)*(170 if d<.02 else 30)) for d in(0,.008,.017,.024))
    body=np.sin(2*np.pi*(195*t+9*(1-np.exp(-t*45))))*np.exp(-t*26)
    s=flt(w,[900,15500],'band')*e*.50+flt(w,[1400,3200],'band')*np.exp(-t*24)*.4+np.tanh(body*1.6)*.95
    l=flt(wn(t.size),[1500,14000],'band')*np.exp(-t*20)*.16; r=flt(wn(t.size),[1500,14000],'band')*np.exp(-t*20)*.16
    return np.stack([s+l,s+r],1)
def hat():
    t=T(.13); w=wn(t.size); sq=sum(np.sign(np.sin(2*np.pi*f*t)) for f in(4030,5470,6790,8210,9310,11030))/6
    return flt(w*.8+sq*.7,[4600,13000],'band',3)*np.exp(-t*42)
def reese(f,det):
    t=np.arange(N)/SR; out=np.zeros((N,2))
    for ch,ph in((0,0.),(1,1.7)):
        for d in(-det,0,det*1.13):
            for k in range(1,9): out[:,ch]+=np.sin(2*np.pi*(f+d)*k*t+ph*k*.35+d)/k**1.25
    return out/5
def click(f=2600,g=1.): t=T(.035); return (np.sin(2*np.pi*f*t)*np.exp(-t*230)+flt(wn(t.size),[2000,14000],'band')*np.exp(-t*330)*1.1)*g
def pop(f=520,up=1.7,d=.10): t=T(d); k=t/d; return np.sin(2*np.pi*np.cumsum(f*(1+(up-1)*k**.6))/SR)*np.exp(-t*30)*np.minimum(1,t*900)
def zipup(f0,f1,d): t=T(d); f=f0*(f1/f0)**((t/d)**1.4); x=np.cumsum(f)/SR; return (np.sin(2*np.pi*x)+.4*np.sin(4*np.pi*x))*np.sin(np.pi*(t/d)**1.5)**.8
def whoosh(d,lo,hi,peak=.8):
    t=T(d); k=t/d; out=np.zeros((t.size,2)); S=20; n=t.size//S
    for ch in(0,1):
        w=wn(t.size+2*n)
        for i in range(S):
            f=lo*(hi/lo)**(i/S); s=flt(w[i*n:(i+3)*n],[f*.7,min(f*1.7,20000)],'band')[n:]; a=i*n; L=min(len(s),t.size-a); out[a:a+L,ch]+=(s*np.hanning(2*n))[:L]
    env=np.where(k<peak,(k/peak)**2.2,((1-k)/(1-peak))**1.3); return out*env[:,None]
def shimmer(d,lo,hi):
    t=T(d); out=np.zeros((t.size,2))
    for j in range(26):
        t0=rng.random()*d*.8; k=t0/d; f=lo*(hi/lo)**k*rng.uniform(.93,1.07); u=np.maximum(t-t0,0); g=(t>=t0)*np.exp(-u*16)*np.minimum(1,u*300)*np.sin(np.pi*min(1,.15+k*.95))
        p=rng.random(); s=np.sin(2*np.pi*f*u)*g; out[:,0]+=s*(1-p); out[:,1]+=s*p
    return out/4
def stab(n,d=.2):          # formant-ish synth chirp answering the groove
    t=T(d); f=m(n)*(1+.03*np.exp(-t*40)); ph=2*np.pi*np.cumsum(f)/SR; x=sum(np.sin(ph*k)/k*np.exp(-((m(n)*k-1900)/1500)**2*.8) for k in range(1,16)); return x*np.minimum(1,t*200)*np.exp(-t*9)
def impact(d=2.2):
    t=T(d); sub=np.sin(2*np.pi*np.cumsum(34+75*np.exp(-t*7))/SR)*np.exp(-t*2.4); out=[]
    for _ in(0,1):
        w=wn(t.size); out.append(np.tanh(1.7*sub)*.8+flt(w,[60,900],'band')*np.exp(-t*3.6)*.75+flt(w,[900,12000],'band')*(np.exp(-t*24)*.7+np.exp(-t*4.0)*.10))
    return np.stack(out,1)
# ---- groove
OFF=[(4.02,4.5),(12.55,13.0),(15.62,16.0)]
on=lambda t:not any(a<=t<b for a,b in OFF)
for i in range(int(16*4)):
    t=i*.25
    if t==4.0: add('kick',t,kick(),.9); continue
    if i%4==0 and on(t): add('kick',t,kick(),1.)
    if i%4==2 and (on(t)) and t!=4.5: add('drum',t,clap(),.62,rev=.16)
    if i%2==1 and (on(t) or t in(4.25,12.75)): add('drum',t+.012,hat(),.42,(-.18,.18)[i//2%2],rev=.10)
kt=np.zeros(N)+1
for i in range(17):
    if on(i) : j=i*SR; u=T(.30); L=min(len(u),N-j); kt[j:j+L]=np.minimum(kt[j:j+L],1-.95*np.exp(-(u[:L]/.10)**3))
gate=sum(seg(a,b) for a,b in((.0,4.03),(4.5,12.6),(13.,15.62)))
half=np.zeros(N)
for i in range(32):         # sub drops out on some off-beats -> breathing pattern
    if i%2==1 and (i//2)%3!=1: half+=seg(i*.5+.25,i*.5+.5,.01,.01)
sub=reese(m(31)/1.0,1.6)                 # G1 fundamental reese
low=flt(sub,72,'low'); mid=flt(flt(reese(m(43),2.3),420,'low'),75,'high')
g=(gate*kt)[:,None]; B['bass']+=low*g*(1-.9*half[:,None])*.50+mid*g*.27
# ---- held pad: one note low + octave, climbing from 9.7 s
t=np.arange(N)/SR
line=[(1.0,4.03,55),(4.5,9.72,55),(9.72,10.85,57),(10.85,12.0,58),(12.0,12.58,60),(13.0,14.05,62),(14.05,15.0,63),(15.0,15.62,65)]
for a,b,n in line:
    e=seg(a,b,.03,.05)
    for ch,dt in((0,-.6),(1,.6)):
        for o,gg in((0,.075),(12,.105),(24,.034),(31,.012),(36,.012)):
            B['pad'][:,ch]+=np.sin(2*np.pi*(m(n+o)+dt*(1+o/24))*t+ch*o)*e*gg*(.8+.2*np.sin(2*np.pi*(4+o/12)*t+ch))
B['pad']*=(.55+.45*kt)[:,None]; B['rev']+=B['pad']*.10
# ---- sound design, sparse and dry, on the cuts
fx=lambda *a,**k:add('fx',*a,**k)
fx(.02,click(1800),.35); fx(.34,pop(420,1.3),.16); fx(.72,click(2100),.22); fx(.94,pop(620),.22); fx(1.12,pop(760),.20); fx(1.40,click(3000),.28); fx(1.44,pop(980,1.4),.18)
for q,n in((1.27,67),(3.27,67),(5.27,70),(7.27,67),(9.27,70),(11.27,70),(13.27,74)): fx(q,stab(n),.26,(-.3,.3)[int(q)%4==1],rev=.5)
fx(1.55,shimmer(.55,7000,12000),.55); fx(1.8,click(2400),.3); fx(2.2,click(1900),.22); fx(2.9,click(2600),.35); fx(3.06,pop(560,2.0,.12),.38)
fx(3.24,whoosh(.36,700,5000,.7),.42); fx(3.62,click(1700),.3); fx(3.76,pop(520),.34); fx(3.87,pop(700),.26); fx(3.94,click(3200),.42); fx(4.03,pop(900,1.5),.36)
fx(4.27,click(2300),.55); fx(4.31,click(3600),.25); fx(4.38,whoosh(.13,900,9000,.9),.7); fx(4.485,impact(),.80,rev=.55)
fx(5.24,whoosh(.32,500,3500,.6),.20); fx(5.86,whoosh(.42,1200,8000,.35),.42); fx(6.0,shimmer(.6,2500,5000),.10)
fx(6.76,shimmer(.72,7500,12500),1.5,rev=.3); fx(6.72,whoosh(.26,3000,700,.5),.18); fx(7.47,click(2000),.3)
for i in range(4): fx(7.52+i*.055,click(2200+i*350),.24,-.4+i*.27)
fx(8.76,pop(480,1.4),.14); fx(9.24,whoosh(.30,900,5200,.78),.50); fx(9.47,click(1500),.35); fx(10.2,whoosh(.30,700,6000,.85),.42)
for i in range(4): fx(10.50+i*.045,click(1800+i*300),.28,-.45+i*.3)
fx(10.63,pop(640),.24); fx(11.34,whoosh(.18,900,4500,.7),.3); fx(11.60,pop(380,1.5),.28); fx(11.96,shimmer(.5,8000,13500),.95,rev=.3); fx(12.11,click(4200),.2)
fx(12.84,whoosh(.16,4000,600,.6),.25); fx(13.10,pop(230,1.5,.14),.35); fx(13.34,zipup(480,5200,.14),.20); fx(13.42,click(3400),.35)
for q in(14.02,14.07,14.13,14.18,14.24,14.31): fx(q,pop(rng.uniform(560,1100),1.6,.08),.17,rng.uniform(-.6,.6))
fx(13.86,whoosh(.30,800,4200,.55),.30); fx(14.93,click(2500),.45); fx(15.0,pop(420),.24); fx(15.22,click(3300),.3); fx(15.26,shimmer(.25,6000,9000),.14)
fx(15.32,click(1900),.6); fx(15.36,whoosh(.34,600,7000,.45),.55)
for i in range(16): fx(15.38+i*.026,pop(480+i*55,1.5,.07),.15,rng.uniform(-.8,.8))
fx(15.70,click(2600),.55); fx(15.71,pop(430,1.6),.26); fx(15.72,whoosh(.42,350,6500,.93),.75)
# end card
fx(16.115,click(2300),.5); add('kick',16.13,kick(),.95); fx(16.13,impact(1.45),.42,rev=.35); fx(16.16,shimmer(.7,6000,11000),.22,rev=.3)
for i in range(3): fx(16.42+i*.07,pop(520+i*160),.20)
e=seg(16.13,17.6,.02,.9)
for ch,dt in((0,-.5),(1,.5)):
    for n,gg in((43,.10),(55,.07),(62,.05),(67,.05),(74,.025)): B['pad'][:,ch]+=np.sin(2*np.pi*(m(n)+dt)*t)*e*gg
# ---- space + master
L=int(1.5*SR); u=np.arange(L)/SR; ir=np.stack([flt(wn(L),[250,9000],'band')*np.exp(-u*4.6) for _ in(0,1)],1); ir/=np.sqrt((ir**2).sum(0))
wet=np.stack([fftconvolve(B['rev'][:,c],ir[:,c])[:N] for c in(0,1)],1)*.55
stop=1-.96*(seg(4.10,4.47,.05,.01)+seg(12.70,12.99,.12,.01))       # the full stops are really silent
x=B['kick']*.78+B['drum']*.80+B['bass']+B['pad']*.80+B['fx']*.86*(.75+.25*kt)[:,None]+wet*stop[:,None]
x=flt(flt(x,26,'high'),15500,'low',4); x=np.tanh(x*1.25)/np.tanh(1.25)
f=np.ones(N); L=int(.45*SR); f[-L:]=np.linspace(1,0,L)**1.6; x*=f[:,None]; x*=.92/abs(x).max()
wavfile.write('audio_raw.wav',SR,(x*32767).astype(np.int16))

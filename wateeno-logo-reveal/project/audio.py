"""Original 120 BPM soundtrack + UI sound design, synced to the cuts -> audio.wav"""
import numpy as np, sys
from scipy.signal import butter, sosfilt
from scipy.io import wavfile
SR=48000; D=17.6; N=int(SR*D); rng=np.random.default_rng(3); mus=np.zeros((N,2)); fx=np.zeros((N,2))
T=lambda d:np.arange(int(SR*d))/SR
def flt(x,f,kind,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x,axis=0)
def add(b,t,x,g=1.,pan=0.):
    i=int(t*SR); x=x[:max(0,N-i)] if i>=0 else x[-i:]; i=max(i,0)
    b[i:i+len(x),0]+=x*g*np.cos((pan+1)*np.pi/4)*1.41; b[i:i+len(x),1]+=x*g*np.sin((pan+1)*np.pi/4)*1.41
def kick(): t=T(.32); return np.tanh(1.6*np.sin(2*np.pi*(48*t+ 11*(1-np.exp(-t*32))))*np.exp(-t*10))+.25*rng.normal(size=t.size)*np.exp(-t*400)
def clap(): 
    t=T(.25); e=sum(np.exp(-np.maximum(t-d,0)*(120 if d<.02 else 22))*(t>=d) for d in(0,.01,.021)); return flt(rng.normal(size=t.size)*e,[900,6500],'band')*.7
def hat(d=.05): t=T(d*3); return flt(rng.normal(size=t.size),8000,'high')*np.exp(-t/d*2)*.5
def bass(f,d):
    t=T(d); x=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,14)); x=flt(x,520,'low'); return np.tanh(1.5*x)*np.minimum(1,t*200)*np.minimum(1,(d-t)*60)*np.exp(-t*2.5)
def pluck(f,d=.35): t=T(d); return (np.sin(2*np.pi*f*t+1.8*np.exp(-t*18)*np.sin(2*np.pi*f*2*t))+.3*np.sin(4*np.pi*f*t))*np.exp(-t*11)
def tick(f=2200): t=T(.05); return np.sin(2*np.pi*f*t)*np.exp(-t*120)+.5*rng.normal(size=t.size)*np.exp(-t*500)
def pop(f=420): t=T(.14); return np.sin(2*np.pi*(f*t+f*.9*t*t*6))*np.exp(-t*26)
def whoosh(d,up=1):
    t=T(d); n=rng.normal(size=t.size); out=np.zeros_like(n); B=24; m=len(n)//B
    for i in range(B):
        k=i/B; f=300*(14**(k if up else 1-k)); seg=flt(n[max(0,i*m-m):(i+2)*m],[f,min(f*2.2,20000)],'band'); w=np.hanning(len(seg)); a=max(0,i*m-m); out[a:a+len(seg)]+=seg*w
    return out*np.sin(np.pi*(t/d)**(1.8 if up else .6))
def boom(): t=T(1.3); return np.sin(2*np.pi*(38*t+16*(1-np.exp(-t*9))))*np.exp(-t*3.2)
def shimmer(root,d=1.): t=T(d); return sum(np.sin(2*np.pi*root*r*t+rng.random()*6)*np.exp(-t*(3+r*.6)) for r in(1,2,3,4.02,5.98,8.1))/4*np.minimum(1,t*60)
m=lambda n:440*2**((n-69)/12)
# --- groove (A minor), kicks on beats, breaks around 4.5-5 and 12.75-13
roots=[33,33,29,31]
for b in range(int(D*2)):
    t=b*.5; brk=4.45<=t<5 or t>=16.5
    if not brk and t!=12.5 or t==16.0: add(mus,t,kick(),.85)
    if b%2 and not brk and t>=1: add(mus,t,clap(),.45)
    r=roots[(b//4)%4]
    if t<16:
        for k,(o,l) in enumerate(((0,.2),(.25,.1),(.375,.1))):
            if not brk: add(mus,t+o,bass(m(r+(12 if k==2 else 0)),l),.42)
    for k in range(4):
        if t>=2 and not brk: add(mus,t+k*.125,hat(.09 if k==2 else .035),.24 if k==2 else .13,(-.4,.4)[k%2])
    ch=[0,7,12,15 if r==33 else 16,19]; 
    if t<16 and not brk:
        for k,o in enumerate((0,.125,.375)): add(mus,t+o,pluck(m(r+36+ch[(b*3+k*2)%5])),.17,(-.5,.5,.1)[k])
for n in(57,64,69,72,76): add(mus,16.13,shimmer(m(n),1.45),.22)
# --- sound design
for t,f in((.02,520),(.34,600),(.72,680),(1.08,760),(1.14,860),(1.4,980)): add(fx,t,pop(f),.35)
add(fx,.72,whoosh(.35),.18); add(fx,1.76,tick(),.4)
for i in range(12): add(fx,1.84+i*.032,tick(1400+i*130),.13)
add(fx,2.9,tick(),.45); add(fx,3.1,pop(330),.3); add(fx,3.4,whoosh(.26),.35); add(fx,3.74,pop(700),.25)
for i in range(4): add(fx,3.78+i*.05,tick(1800+200*i),.12)
add(fx,3.82,whoosh(.24),.25); add(fx,4.03,pop(880),.4); add(fx,3.99,tick(3000),.2); add(fx,4.32,tick(2000),.55); add(fx,4.4,whoosh(.6),.55); add(fx,4.99,boom(),.8); add(fx,4.99,shimmer(m(81),1.4),.35)
for d in(0,.06,.12): add(fx,5.34+d,whoosh(.32),.28,.5-d*6)
add(fx,5.75,shimmer(m(76),1.),.3); add(fx,6.72,whoosh(.28,0),.35); add(fx,6.98,shimmer(m(88),.8),.22)
for i in range(7): add(fx,7.47+i*.035,pop(450+i*70),.2,-.6+i*.2)
add(fx,7.97,tick(1200),.4); add(fx,8.47,tick(1500),.4)
for i in range(8): add(fx,8.76+i*.028,pluck(m(76+[0,3,5,7,10,12,15,17][i]),.2),.13,-.5+i*.14)
add(fx,9.24,whoosh(.36),.5); add(fx,9.47,boom(),.45); add(fx,10.15,whoosh(.42),.6)
for i in range(4): add(fx,10.47+i*.03,pop(380+i*90),.3,-.5+i*.33)
add(fx,11.33,whoosh(.28),.35); add(fx,11.62,pop(300),.4); add(fx,11.95,shimmer(m(84),1.1),.5); add(fx,11.95,boom(),.35)
add(fx,12.75,whoosh(.26,0),.4); add(fx,13.1,pop(200),.6); add(fx,13.34,pop(300),.35); add(fx,13.5,whoosh(.5),.45)
for i in range(16): add(fx,14.0+rng.random()*.4,pop(500+rng.random()*700),.16,rng.uniform(-.7,.7))
add(fx,14.93,tick(),.5); add(fx,14.97,pop(260),.45)
for i in range(14): add(fx,15.02+rng.random()*.3,pop(500+rng.random()*700),.14,rng.uniform(-.7,.7))
add(fx,15.32,tick(2000),.6); add(fx,15.40,boom(),.4); add(fx,15.36,whoosh(.6),.55); add(fx,15.40,shimmer(m(81),.7),.3)
for i in range(26): add(fx,15.38+i*.017,pop(420+i*38),.17,rng.uniform(-.9,.9))
add(fx,16.12,tick(2300),.5); add(fx,16.14,boom(),.7)
for i in range(4): add(fx,16.14+i*.05,pop(420+i*110),.3)
# sidechain, glue, master
sc=np.ones(N)
for b in range(int(D*2)): i=int(b*.5*SR); t=T(.3); L=min(len(t),N-i); sc[i:i+L]=np.minimum(sc[i:i+L],1-.35*np.exp(-t[:L]*12))
x=mus*.8+fx*sc[:,None]*.95; dl=int(.031*SR); w=fx.copy(); rv=np.zeros_like(x)
for k in range(1,9): d=int(dl*k*1.37); rv[d:]+=w[:-d][:, ::-1 if k%2 else 1]*.62**k
x+=rv*.22; x=flt(x,28,'high'); x=np.tanh(x*1.15)*.92
f=np.ones(N); L=int(.35*SR); f[-L:]=np.linspace(1,0,L)**1.5; x*=f[:,None]
wavfile.write('audio_raw.wav',SR,(x*32767*.95).astype(np.int16))

import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
SR=48000;D=15.0;N=int(SR*D);R=np.random.default_rng(7)
def bus():return np.zeros((N+SR*4,2))
mus,drm,fx=bus(),bus(),bus()
def add(b,x,t,g=1,pan=0):
    if x.ndim==1:x=np.stack([x*(1-max(0,pan)),x*(1+min(0,pan))],1)
    i=int(round(t*SR))
    if i<0:x=x[-i:];i=0
    n=min(len(x),len(b)-i);b[i:i+n]+=x[:n]*g
def T(d):return np.arange(int(d*SR))/SR
def filt(x,f,k='low',o=2):return sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
def mid(n):return 440*2**((n-69)/12)
def saw(f,d,det=(0,),ph=None):
    t=T(d);x=0
    for c in det:
        F=f*2**(c/1200);p=(t*F+R.random())%1;dt=F/SR
        y=2*p-1;a=p<dt;q=p[a]/dt;y[a]-=q+q-q*q-1;a=p>1-dt;q=(p[a]-1)/dt;y[a]-=q*q+q+q+1;x=x+y
    return x/len(det)
def env(n,a,r):
    e=np.ones(n);A=max(1,int(a*SR));Q=max(1,int(r*SR));e[:A]=np.linspace(0,1,A);e[-Q:]*=np.linspace(1,0,Q)**1.5;return e
def sweep(x,f0,f1,k='low'):  # block-wise moving filter
    o=np.zeros_like(x);B=512;zi=None
    for i in range(0,len(x),B):
        f=f0*(f1/f0)**(i/len(x));s=butter(2,min(f,20000),k,fs=SR,output='sos')
        if zi is None:zi=np.zeros((len(s),2))
        o[i:i+B],zi=sosfilt(s,x[i:i+B],zi=zi)
    return o
def kick(v=1):
    t=T(.42);f=46+150*np.exp(-t*34);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*8.5);x+=.5*filt(R.standard_normal(len(t)),3000,'high')*np.exp(-t*380);return np.tanh(x*1.9)*v
def clap():
    t=T(.3);n=R.standard_normal(len(t));e=sum(np.where(t>=d,np.exp(-(t-d)*k),0)for d,k in((0,160),(.011,160),(.023,17)));x=filt(filt(n,900,'high'),7500)*e
    return x*.55+.35*np.sin(2*np.pi*190*t)*np.exp(-t*26)
def hat(o=False):
    t=T(.2 if o else .06);return filt(R.standard_normal(len(t)),8000,'high',4)*np.exp(-t*(20 if o else 75))
def pluck(n,d=.3,wave='saw'):
    f=mid(n);t=T(d)
    if wave=='sq':x=np.sign(np.sin(2*np.pi*f*t+.001))*.6;x=filt(x,6500)*np.exp(-t*11)
    else:x=sweep(saw(f,d,(-7,7)),6500,500)*np.exp(-t*9)
    return x*env(len(x),.002,.02)
# ---- tension 0-4
t=T(4.05);dr=filt(saw(mid(26),4.05,(-9,0,9))+.6*saw(mid(38),4.05,(-6,6)),900);dr=sweep(dr,140,1500)*(.35+.65*(t/4)**1.3)*env(len(t),.05,.05)
trem=1-.55*(t>2)*((t*8%1)>.5);add(mus,dr*trem,0,.42)
for i,n in enumerate((62,65,69,70)):add(mus,sweep(saw(mid(n),2.1,(-12,0,12)),300,5000)*np.linspace(0,1,int(2.1*SR))**2*env(int(2.1*SR),.01,.03),1.95,.1,(-.5,.5,-.2,.2)[i])
for b in(0,.5,1,1.5):  # heartbeat
    add(drm,kick()*.8,b,.6);add(drm,filt(kick(),160),b+.16,.35)
roll=[2,2.5,3,3.25,3.5,3.625,3.75,3.8125,3.875]
for i,b in enumerate(roll):add(drm,kick(),b,.35+.05*i);add(drm,clap(),b,.1+.055*i)
def tick(f):t=T(.05);return np.sin(2*np.pi*f*t)*np.exp(-t*140)+.4*filt(R.standard_normal(len(t)),5000,'high')*np.exp(-t*400)
b=0
while b<3.99:
    add(fx,tick(2300 if round(b*4)%2 else 1700),b,.13+.03*b,.35*(-1)**round(b*8));b+=.25 if b<2.9 else .125
t=T(2.0);add(mus,sweep(R.standard_normal(len(t)),400,11000,'high')*(t/2)**2.5*env(len(t),.01,.01),2.0,.13)
f=mid(50)*2**(t/2*2);add(mus,filt(np.sign(np.sin(2*np.pi*np.cumsum(f)/SR)),4000)*(t/2)**2*env(len(t),.01,.01),2.0,.1)
# ---- groove 4-11.5
roots=[38,34,41,36];ch=[(62,65,69),(58,62,65),(60,65,69),(60,64,67)];kicks=[]
for bar in range(4):
    B=4+2*bar;rt=roots[bar]-12
    brk=bar==3
    for k in(0,.375,.75,1.0,1.375,1.625):
        T0=B+k
        if T0>=11.5 or(brk and .05<k<.5):continue
        kicks.append(T0);add(drm,kick(),T0,.95)
    for k in(.5,1.5):
        if B+k<11.55:add(drm,clap(),B+k,.62)
    for i in range(16):
        T0=B+i*.125
        if T0>=11.5 or(brk and i<4):continue
        add(drm,hat(i%4==2),T0,(.2 if i%4==2 else .13+.07*(i%2==0)),.25*(-1)**i)
        if i in(7,15):add(drm,hat(),T0+.0625,.11)
    if bar==1:  # font swaps: stutter
        for i in range(4):add(drm,clap(),6+.25*i,.22)
    # bass
    for i,o in enumerate((0,0,12,0,0,12,0,7,0,0,12,0,10,7,3,0)):
        T0=B+i*.125
        if T0>=11.5 or(brk and i<4):continue
        x=saw(mid(rt+12+o),.125,(-8,8))+.8*np.sin(2*np.pi*mid(rt+12)*T(.125));add(mus,np.tanh(sweep(x,2600,350)*1.6)*env(len(x),.003,.03),T0,.36)
    # stabs
    d=2 if not brk else 1.5
    for i,n in enumerate(ch[bar]):
        x=saw(mid(n),d,(-14,-5,5,14));g=1-.5*((T(d)*4%1)>.5);add(mus,filt(x,3200)*g*env(len(x),.005,.1),B,.085,(-.6,0,.6)[i])
    # arp
    for i in range(16):
        T0=B+i*.125
        if T0>=11.5 or(brk and i<4):continue
        n=ch[bar][(0,1,2,1,2,0,1,2)[i%8]]+12*(1+(i%8>4));w='sq' if bar==2 else 'saw'
        x=pluck(n,.28,w);g=.2 if w=='sq' else .17
        add(mus,x,T0,g,.3*(-1)**i);add(mus,x,T0+.1875,g*.35,-.6*(-1)**i);add(mus,x,T0+.375,g*.16,.6*(-1)**i)
t=T(.5);add(mus,sweep(R.standard_normal(len(t)),500,9000,'high')*(t/.5)**2,11.45,.2)
for i in range(6):add(drm,clap(),11.5+i*.0625,.1+.06*i)
# ---- logo 12-15
dd=3.0;t=T(dd)
for i,n in enumerate((38,50,57,62,65,69,74)):
    x=saw(mid(n),dd,(-16,-6,6,16));add(mus,sweep(x,5200,700)*env(len(x),.01,1.1),12.05,.13 if i>1 else .2,(0,0,-.5,.5,-.7,.7,0)[i])
add(mus,np.sin(2*np.pi*mid(26)*t)*np.exp(-t*1.1)*env(len(t),.005,.5),12.05,.5)
for i in range(20):
    n=(62,69,74,77,81,77,74,69)[i%8]+(12 if i>11 else 0);x=pluck(n,.35);g=.13*(1-i/26);add(mus,x,12.5+i*.125,g,.4*(-1)**i);add(mus,x,12.6875+i*.125,g*.4,-.5*(-1)**i)
for b in(12.05,13.5):add(drm,kick(),b,.9)
for b in(13,14,14.16):add(drm,filt(kick(),200),b,.4)
# sidechain
sc=np.ones(len(mus));
for k in kicks:
    i=int(k*SR);n=int(.2*SR);sc[i:i+n]=np.minimum(sc[i:i+n],.25+.75*np.linspace(0,1,n)**.8)
mus*=sc[:,None]
# ---- SFX (library), aligned: L(name, hit time, gain, offset of hit in file, start, dur, rate)
C={}
def L(nm,at,g,off=0,dur=None,pan=0,rate=1.0,rev=False):
    a=C.setdefault(nm,np.load(f'sfx/{nm}.npy').astype(float));a=a/np.abs(a).max()
    if rate!=1:
        n=int(len(a)/rate);i=np.linspace(0,len(a)-1,n);a=np.stack([np.interp(i,np.arange(len(a)),a[:,c])for c in(0,1)],1);off/=rate
    if dur:a=a[:int((off+dur)*SR)].copy();q=int(.05*SR);a[-q:]*=np.linspace(1,0,q)[:,None]
    a=a*np.array([1-max(0,pan),1+min(0,pan)]);add(fx,a,at-off,g)
def zap(d,f0,f1):t=T(d);f=f0*(f1/f0)**(t/d);return np.sin(2*np.pi*np.cumsum(f)/SR)*env(len(t),.003,d*.5)
L('neon',.02,.32,.05,.9);L('whoosh',1.02,.6,.84);L('boom',1.05,.7,.02)
for i,b in enumerate((1.95,2.45,2.95)):L('rubber',b,.34,.14,.42,rate=1+.18*i);L('swish',b+.05,.35,.5,pan=(-.4,.4,0)[i]);add(fx,zap(.4+.2*i,180,700+350*i),b,.07)
L('riser',4,.5,4.35);L('revcym',4,.4,1.36)
L('boombig',4,.95);L('swish',4,.4,.5)
for i in range(11):x=tick(900*2**(i/9));add(fx,x,4.15+.068*i,.2,-.5+.1*i)   # loading bar
L('tech',4.55,.3,.55);L('coin',4.88,.28,.1,.3)
L('boombig',5,.8);L('boom',5,.8,.02);L('whoosh',5.33,.38,.84)            # NEW + circle
L('whoosh',5.92,.6,.84,rate=1.25)
for i in range(4):L('shutter',6+.25*i,.65,.045,pan=(-.4,.4,-.2,.2)[i]);L('swish',6+.25*i,.22,.5,rate=1.3)
L('boom',7,.6,.02);L('swish',7.22,.5,.5);L('rubber',7.28,.26,.14,.4);L('shimmer',7.32,.5,.12,1.4)
L('whoosh',7.97,.6,.84)
for i in range(5):
    b=8.17+i*.075;add(fx,filt(kick(),700),b,.42);add(fx,zap(.09,260*2**(i/5),520*2**(i/5)),b,.12)
L('powerup',8.5,.3,.09,.5);L('boom',9,.75,.02)
for i in range(14):add(fx,np.sign(np.sin(2*np.pi*R.uniform(180,2400)*T(.022))),9+i*.024,.07*(1-i/18),R.uniform(-.7,.7))  # glitch
L('coin',9.28,.42,.1);L('whoosh',9.85,.45,.84)
for i in range(12):add(fx,filt(kick(),900),9.63+i*.028,.16+.012*i,R.uniform(-.6,.6))   # blocks filling
L('powerup',9.98,.22,.09,.35,rate=1.3)
L('boom',10.16,.7,.02)
for i in range(6):add(fx,tick(500+90*i),10.3+i*.034,.22,.4*(-1)**i)       # box rattle
L('confetti',10.5,.85,.01,1.2);L('boom',10.5,.55,.02);L('shimmer',10.55,.5,.12,1.6);L('whoosh',10.6,.4,.84)
L('confetti',11,.6,.01,.8);L('rubber',11.08,.42,.14,.75);add(fx,zap(.5,240,1000),11.06,.07)
L('revcym',11.93,.6,1.38);L('whoosh',11.85,.6,.84)
L('braam',12.05,.7,.01,2.6);L('boombig',12.05,1.0);L('whoosh',12.12,.5,.84);L('shimmer',12.75,.45,.12)
L('swish',13.05,.35,.5);L('boom',13.5,.6,.02);L('rubber',13.57,.24,.14,.5);L('swish',13.6,.3,.5);L('shimmer',14.05,.25,.12)
# ---- reverb + gate + master
ir=R.standard_normal((int(1.8*SR),2))*np.exp(-T(1.8)*3.4)[:,None];ir=filt(filt(ir,5500),250,'high');ir/=np.sqrt((ir**2).sum(0))
def rv(x):return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)]for c in(0,1)],1)
def rms(x):return np.sqrt((x**2).mean())
drm=filt(drm,28,'high')
mix=(mus*1.35+drm*.6+fx*.78)*.85+.16*rv(mus*.8+fx*.6+drm*.12)
g=np.ones(len(mix));a,b,c=[int(x*SR)for x in(11.94,11.97,12.04)];g[a:b]=np.linspace(1,.02,b-a);g[b:c]=.02;mix*=g[:,None]
mix=mix[:N];q=int(.55*SR);mix[-q:]*=(np.linspace(1,0,q)**1.4)[:,None]
print('peak',np.abs(mix).max(),'rms m/d/f',[round(rms(x[:N]),3)for x in(mus,drm,fx)])
mix=np.tanh(mix*.85);wavfile.write('mix.wav',SR,(mix*.97*32767).astype(np.int16))
for i in range(0,30):print(round(i*.5,1),round(20*np.log10(rms(mix[int(i*.5*SR):int((i+1)*.5*SR)])+1e-9),1),end=' | ')

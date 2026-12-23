# Wateeno teaser v3 - trailer score, synthesised here. SFX: Ihsan Free SFX Pack (CC0) + synthesised neon hum.
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
src=open('../project/audio.py').read();exec(src[:src.index('# ---- tension')].replace('D=15.0','D=18.75'))
CUT=[0,54/24,112/24,170/24,226/24,282/24,346/24,450/24];A,B,C_,E1,E2,F_,G,END=CUT;HIT=G+.75;BURST=F_+1.0
def braam(n,d,g,at):
    x=sum(saw(mid(k),d,(-14,-6,0,7,15)) for k in(n,n+7,n+12))/3+.5*saw(mid(n-12),d,(-5,5));L=len(x);k=int(.35*SR)
    y=np.concatenate([sweep(x[:k],180,2600),sweep(x[k:],2600,160)]);y=np.tanh(y*2.4)*env(L,.03,.5)*np.exp(-T(d)*.75)
    add(mus,y,at,g,-.25);add(mus,np.roll(y,int(.011*SR)),at,g,.25)
def taiko(v=1,f0=52):
    t=T(1.1);f=f0+70*np.exp(-t*26);x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*4.2);n=R.standard_normal(len(t));x+=.45*filt(n,900)*np.exp(-t*32)+.12*filt(n,2500,'high')*np.exp(-t*90);return np.tanh(x*1.8)*v
def low(n,d=.24):  # muted low string
    x=sweep(saw(mid(n),d,(-9,0,9)),1500,260)*np.exp(-T(d)*9)*env(int(d*SR),.004,.03);return x
def keys(n,d):
    f=mid(n);t=T(d);x=np.sin(2*np.pi*f*t+1.2*np.exp(-t*6)*np.sin(2*np.pi*f*t))+.3*np.sin(4*np.pi*f*t)*np.exp(-t*4);return x*np.exp(-t*1.5)*env(len(t),.004,.2)
# drone, breathing, cut to silence before the reveal
d=G+.25;t=T(d);dr=saw(mid(26),d,(-8,0,8))+.6*saw(mid(38),d,(-6,7))+.35*saw(mid(45),d,(-9,9));dr=sweep(dr,110,900)*(.55+.45*np.sin(2*np.pi*.21*t-1))*env(len(t),.8,.06);add(mus,dr,0,.34)
air=sweep(filt(R.standard_normal((len(t),))*1.0,300,'high'),700,3500)*env(len(t),1.5,.06);add(mus,air,0,.02)
# lonely piano motif D - A - Bb - A
for b,n in((.5,62),(1.15,69),(1.75,70)):add(mus,keys(n,3),b,.3,.2);add(mus,keys(n+12,3),b,.08,-.3)
SC=[(B,C_,26),(C_,E1,26),(E1,E2,29),(E2,F_,22),(F_,F_+.95,24)]
for i,(a,b,n) in enumerate(SC):
    braam(n,2.3,.42+.05*i,a);add(drm,taiko(1),a,.8);add(drm,taiko(.8,46),a+.02,.4)
    m=8 if i<2 else 16;s=(E1-C_)/8 if i<2 else(b-a)/16 if i<4 else(b-a)/8;m=8 if i==4 else m
    for k in range(m):
        add(mus,low(n+12+(0,0,7,0,3,0,7,2)[k%8]),a+k*s,.3+.05*i,.3*(-1)**k);add(mus,low(n+24,.16),a+k*s,.1+.03*i,-.3*(-1)**k)
        if i and k%4==3:add(drm,taiko(.6,70),a+k*s,.35)
        if i>1 and k in(6,10,14,15):add(drm,taiko(.5,84),a+k*s,.3)
    for k in range(m*2 if i>1 else m):add(drm,hat(),a+k*s/(2 if i>1 else 1),.07+.02*i,.4*(-1)**k)
# high tremolo strings rising in tension
for i,(a,b,ns) in enumerate(((C_,E1,(74,77)),(E1,E2,(77,81)),(E2,F_,(77,82)),(F_,BURST-.05,(79,85)))):
    x=sum(saw(mid(q),b-a+.05,(-12,0,12)) for q in ns);u=T(b-a+.05);x=sweep(x[:len(u)],900+300*i,2200+900*i)*(.6+.4*np.sin(2*np.pi*(9+i)*u))*env(len(u),.3,.08);add(mus,x,a,.045+.015*i,.1)
# gift opens: suspended chord swell, then a pull-out into nothing
for n in(62,69,74,77,81):x=sweep(saw(mid(n),G-BURST+.2,(-10,0,10)),4500,700)*env(int((G-BURST+.2)*SR),.02,.15);add(mus,x,BURST,.075,(n%5-2)*.25)
add(drm,taiko(1.2),BURST,.9);u=T(1.3);add(mus,sweep(R.standard_normal(len(u)),400,9000,'high')*(u/1.3)**3,G-1.05,.14)
# reveal
braam(26,3.3,.75,HIT);add(drm,taiko(1.3,40),HIT,1.1);add(drm,taiko(1.1,60),HIT+.015,.6)
for n in(50,57,62,65,69,74):x=sweep(saw(mid(n),3.6,(-11,-4,4,11)),5200,700)*env(int(3.6*SR),.03,1.4);add(mus,x,HIT,.085,(n%5-2)*.25)
for b,n in((.62,74),(1.1,81),(1.6,82),(2.05,81),(2.6,86)):add(mus,keys(n,2.5),HIT+b,.2,.2)
add(drm,taiko(1,44),G+2.35,.7)
# ---- SFX
Q={}
def L(nm,at,g,off=0,dur=None,start=0,pan=0,rate=1.0):
    if nm not in Q:a=np.load(f'../project-v2/sfx2/{nm}.npy').astype(float);Q[nm]=a/np.abs(a).max()
    a=Q[nm][int(start*SR):];off-=start
    if rate!=1:
        n=int(len(a)/rate);i=np.linspace(0,len(a)-1,n);a=np.stack([np.interp(i,np.arange(len(a)),a[:,c])for c in(0,1)],1);off/=rate
    a=a.copy()
    if dur:a=a[:int((off+dur)*SR)];q=min(len(a),int(.08*SR));a[-q:]*=np.linspace(1,0,q)[:,None]
    add(fx,a*np.array([1-max(0,pan),1+min(0,pan)]),at-off,g)
def neon(at,seq,end,g,pan=0,dt=.05,f=100):
    t=T(end-at);x=np.tanh(3*np.sin(2*np.pi*f*t))+.5*np.sign(np.sin(2*np.pi*2*f*t));x=filt(filt(x,2600),180,'high')+.25*filt(R.standard_normal(len(t)),4000,'high')
    e=np.array([seq[min(int(q/dt),len(seq)-1)] if q<dt*len(seq) else .35 for q in t]);e=np.maximum(filt(e,300,o=1),0)*np.minimum(1,(end-at-t)/.05);add(fx,x*e,at,g,pan)
    for i,v in enumerate(seq):
        if v and(i==0 or not seq[i-1]):
            k=T(.03);add(fx,filt(R.standard_normal(len(k)),2500,'high')*np.exp(-k*160),at+i*dt,g*5*v,pan);L('ui-click-05',at+i*dt,g*2.2*v,.07,pan=pan)
L('sub-boom-05',.02,.5,.01);neon(.35,(.8,0,.5,0,0,0,.9,.2,0,1,.4,1),B,.10);L('whoosh-03',1.2,.35,.06,rate=.7)
for i,c in enumerate(CUT[1:6]):L('impact-04',c,.6,.13,1.2);L('sub-boom-04',c,.45,.02);L('whoosh-05',c,.4,.98,.5,start=.5)
for k,q in((.35,-.5),(.55,.5),(.75,0)):neon(B+k,(1,0,1),C_,.05,q)
L('impact-02',B+.98,.45,.11)
neon(C_+.15,(1,0,.7,1),E1,.03);L('riser-01',C_+1.75,.6,1.97,.1);L('impact-06',C_+1.76,.4,.07)
for i in range(18):L('tick-05',C_+.4+1.35*(i/18)**.8,.16+.01*i,.04,rate=1+.04*i)
for k in(.55,1.0):L('ui-click-04',C_+k,.4,0,.5)
neon(E1+.2,(1,0,0,.4,0,1,.2,1),E2,.08,-.2);neon(E1+.95,(1,0,.6,0,0,0,1,.3,1),E2,.13,.2,f=120);L('glitch-01',E1+1.72,.3,.25,.3);L('glitch-04',E1+.95,.25,.05,.35)
neon(E2+.25,(1,0,.5,1),F_,.03);neon(E2+.8,(1,0,.5,0,1),F_,.05)
for k in(.57,.97,1.27,1.77):L('ui-click-06',E2+k,.55,.11,pan=-.4,rate=.75);L('shutter-05',E2+k,.2,0,.12,pan=-.4)
for i,k in enumerate((.79,1.04,1.34,1.59,1.84,2.09)):L('ui-click-03',E2+k,.5,0,rate=.8,pan=.4);L('pop-04',E2+k,.4,.09,pan=.4,rate=1+.12*i);L('notification-01',E2+k,.12,.02,.25,rate=1+.12*i,pan=.4)
for i in range(9):L('paper-04',F_+.4+i*.062,.10+.03*i,.05,.12,rate=.8);L('tick-04',F_+.4+i*.062,.1+.02*i,0,.1,rate=.7)
L('riser-02',BURST,.5,.77,.05);L('pop-03',BURST,.8,.02);L('impact-04',BURST,.9,.13);L('whoosh-01',BURST+.05,.6,.53,.9);L('sparkle-02',BURST+.12,.5,.1,1.5);L('paper-06',BURST+.4,.25,.3,1.0);L('whoosh-02',BURST+.3,.4,.07)
L('riser-03',G+.12,.6,3.72,.02)
L('sub-boom-04',HIT,1,.02);L('sub-boom-06',HIT,.6,.02);L('impact-04',HIT,1,.13);L('impact-06',HIT+.01,.6,.07);L('sparkle-04',HIT+.3,.35,.1,2.4);L('whoosh-01',HIT+.1,.4,.53,1.0)
neon(HIT,(1,.7,1),END-.3,.06);neon(G+2.35,(1,0,.6,0,0,1,.3,1),END-.3,.09,f=120);L('glitch-04',G+2.35,.3,.05,.35);L('impact-02',G+2.7,.5,.11)
ir=R.standard_normal((int(3.2*SR),2))*np.exp(-T(3.2)*1.9)[:,None];ir=filt(filt(ir,4200),160,'high');ir/=np.sqrt((ir**2).sum(0))
def rv(x):return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)]for c in(0,1)],1)
def rms(x):return np.sqrt((x[:N]**2).mean())
gm,gd,gf=.10/rms(mus),.10/rms(drm),.075/rms(fx);mix=mus*gm+drm*gd+fx*gf;mix=mix+.32*rv(mus*gm*.7+fx*gf*.5+drm*gd*.6)
mix=filt(mix,26,'high');a,b,c=[int(x*SR)for x in(G+.12,G+.3,HIT-.004)];g=np.ones(len(mix));g[a:b]=np.linspace(1,.03,b-a);g[b:c]=.03;mix*=g[:,None]
mix=mix[:N];q=int(1.1*SR);mix[-q:]*=(np.linspace(1,0,q)**1.4)[:,None];mix=np.tanh(mix*1.35)/1.02;wavfile.write('mix.wav',SR,(mix*32767*.97).astype(np.int16))
print(' '.join('%d'%(20*np.log10(np.sqrt((mix[i:i+12000]**2).mean())+1e-9)) for i in range(0,N,12000)))

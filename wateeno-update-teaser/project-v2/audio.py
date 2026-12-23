# Wateeno teaser v2 - 96 bpm. Music: synthesised here. SFX: Ihsan Free SFX Pack (CC0) only.
import numpy as np
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.io import wavfile
src=open('../project/audio.py').read();exec(src[:src.index('# ---- tension')].replace('D=15.0','D=20.0'))
BT=.625
def keys(n,d,v=1):  # soft felt-piano / electric key
    f=mid(n);t=T(d);x=np.sin(2*np.pi*f*t+1.5*np.exp(-t*6)*np.sin(2*np.pi*f*t))+.35*np.sin(4*np.pi*f*t)*np.exp(-t*4)+.12*np.sin(2*np.pi*f*7*t)*np.exp(-t*22)
    nz=filt(R.standard_normal(len(t)),2500)*np.exp(-t*120)*.12;return(x*np.exp(-t*2.6)+nz)*env(len(t),.003,.08)*v
def bell(n,d=1.2):
    f=mid(n);t=T(d);return(np.sin(2*np.pi*f*t+2.2*np.exp(-t*5)*np.sin(2*np.pi*f*3.5*t)))*np.exp(-t*4.5)*env(len(t),.002,.1)
def sub8(n,d):
    t=T(d);f=mid(n)*(1+.9*np.exp(-t*30));x=np.sin(2*np.pi*np.cumsum(f)/SR);return np.tanh(x*1.7)*np.exp(-t*1.3)*env(len(t),.004,.08)
def strings(ns,d,g,at,f0,f1):
    for i,n in enumerate(ns):
        x=saw(mid(n),d,(-13,-5,5,13));x=sweep(x,f0,f1)*env(len(x),.25,.3);add(mus,x,at,g,(-.6,.6,-.25,.25,0)[i%5])
def snap():
    t=T(.22);x=filt(filt(R.standard_normal(len(t)),1500,'high'),6000)*(np.exp(-t*38)+.7*np.where(t>.012,np.exp(-(t-.012)*30),0));return x*.8
# chords per 2.5 s bar: Am | F | C | G | Am | F | Gsus-G | Am9
CH=[(57,64,69,72),(53,60,69,72),(48,64,67,72),(55,62,67,71),(57,64,69,72),(53,60,69,72),(55,60,62,67),(57,64,71,72)]
RT=[33,29,36,31,33,29,31,33]
# intro: single notes + airy pad
strings((57,64,69),2.8,.05,0,300,1500)
for i,(b,n) in enumerate(((0,69),(.625,72),(1.25,76),(1.875,74))):add(mus,keys(n,1.6),b,.26,(-.3,.3)[i%2]);add(mus,keys(n-12,1.6),b,.12)
t=T(1.2);add(mus,sweep(R.standard_normal(len(t)),300,8000,'high')*(t/1.2)**3*env(len(t),.01,.01),1.3,.1)
kicks=[]
for bar in range(1,7):
    B=2.5*bar;c=CH[bar];last=bar==6;half=1.25
    strings([c[1],c[2],c[3],c[2]+12],2.6 if not last else 1.3,.052+.006*bar,B,900+250*bar,1800+500*bar)
    for k,l in((0,1.1),(1.5*BT,.35),(2.5*BT,.8)):
        if last and k>.1:continue
        add(mus,sub8(RT[bar],l),B+k,.5);kicks.append(B+k);add(drm,kick(),B+k,.62)
    if not last:
        for k in(1,3):add(drm,snap(),B+k*BT,.62);add(drm,clap(),B+k*BT,.2)
        for i in range(16):
            if i%2==0 or(bar>2 and i in(7,13,15)):add(drm,hat(i==10),B+i*BT/4,.13+.05*(i%4==2),.3*(-1)**(i//2))
        for j in range(3 if bar in(2,4) else 0):add(drm,hat(),B+3.5*BT+j*BT/6,.1+.03*j,.4)
    # melody motif (keys) + 8th arpeggio (bells) answering
    m=[c[3],c[2],c[3]+4 if bar in(2,3) else c[3]+3,c[3]];
    n8=2 if last else 8
    pat=(0,2,3,2,1,2,3,2)
    for i in range(n8):
        n=c[pat[i]]+12;g=.16*(1 if i%2==0 else .75);add(mus,keys(n,.9),B+i*BT/2,g,.35*(-1)**i);add(mus,keys(n,.7),B+i*BT/2+BT*.75,g*.3,-.6*(-1)**i)
    if bar>=2 and not last:
        for k,n in((0,c[3]+12),(1.5,c[2]+12),(2.5,c[3]+12),(3,c[3]+14 if bar%2 else c[3]+15)):add(mus,bell(n),B+k*BT,.075,.2)
# build 15 -> 16.25
t=T(1.25);add(mus,sweep(R.standard_normal(len(t)),500,10000,'high')*(t/1.25)**2.6*env(len(t),.01,.005),15,.17)
for i,b in enumerate([15,15.3125,15.625,15.78,15.9375,16.0156,16.09,16.17]):add(drm,snap(),b,.22+.05*i);add(drm,filt(kick(),400),b,.25+.03*i)
for i in range(8):add(mus,keys((67,71,74,79)[i%4]+(12 if i>3 else 0),.5),15+i*.15625,.1+.018*i,.4*(-1)**i)
# logo 16.25: Am9 bloom, then F -> Am
for at,ns,rt,d in((16.25,(57,60,64,71,76),33,1.4),(17.5,(53,60,64,69,76),29,1.4),(18.75,(57,64,69,72,76),33,1.25)):
    strings(ns,d,.085,at,4200,1500)
    for n in ns:add(mus,keys(n,2.0),at,.17,(n%5-2)*.2)
    add(mus,sub8(rt,1.3),at,.55 if at<17 else .36)
for i,n in enumerate((76,81,83,88,86,83,81,76,77,81,84,88,84,81,83,81)):add(mus,bell(n,1.4),16.5625+i*BT/4*1.0,.07*(1-i/22),.5*(-1)**i)
add(drm,kick(),16.25,.8);add(drm,kick(),17.5,.55);add(drm,snap(),18.125,.3)
sc=np.ones(len(mus))
for k in kicks:
    i=int(k*SR);n=int(.22*SR);sc[i:i+n]=np.minimum(sc[i:i+n],.5+.5*np.linspace(0,1,n))
mus*=sc[:,None]
# ---- SFX
C={}
def L(nm,at,g,off=0,dur=None,start=0,pan=0,rate=1.0):
    if nm not in C:a=np.load(f'sfx2/{nm}.npy').astype(float);C[nm]=a/np.abs(a).max()
    a=C[nm][int(start*SR):];off-=start
    if rate!=1:
        n=int(len(a)/rate);i=np.linspace(0,len(a)-1,n);a=np.stack([np.interp(i,np.arange(len(a)),a[:,c])for c in(0,1)],1);off/=rate
    a=a.copy()
    if dur:a=a[:int((off+dur)*SR)];q=min(len(a),int(.08*SR));a[-q:]*=np.linspace(1,0,q)[:,None]
    if start:q=int(.01*SR);a[:q]*=np.linspace(0,1,q)[:,None]
    add(fx,a*np.array([1-max(0,pan),1+min(0,pan)]),at-off,g)
TC=[2.1375,4.577,7.046,9.871,12.121,14.817]
# play button wakes up and takes off
L('sub-boom-05',.03,.5,.01);L('ui-click-06',.04,.35,.11);
for b in(.1,.62):L('tick-05',b,.32,.04)
L('notification-01',.1,.16,.02);L('whoosh-03',.98,.6,.06);L('slide-05',1.3,.32,.46)
# travel: a different whoosh per direction
W=[('whoosh-01',.53,.62),('whoosh-06',.11,.5),('slide-05',.46,.5),('whoosh-01',.53,.62),('whoosh-06',.11,.5),('whoosh-01',.53,.7)]
for i,(n,o,g) in enumerate(W):L(n,TC[i],g,o,1.0,pan=(.25,0,.25,0,.25,0)[i]);L('whoosh-05',TC[i]+.05,.3,.98,.6,start=.6)
# words: soft hit + pop on every line
for i,b in enumerate((1.25,2.5,3.125,5,5.625,7.5,8.125,10,10.625,12.5,13.125)):
    L('impact-02',b+.03,.36 if i%2==0 else .46,.11,.5);L('pop-04',b+.1,.34,.09,rate=1+.12*(i%2));L('sub-boom-05',b,.45,.01)
for b in(1.72,3.62,6.12,8.77,11.27,13.62,18.14):L('paper-03',b+.1,.2,.25);L('ui-click-03',b,.13,0)       # sub-lines
for b in(1.875,8.75,13.76,17.62):L('whoosh-02',b+.08,.55,.07,rate=.75)              # kashida stretches
# refresh ring
for i in range(13):
    k=i/12;L('ui-click-05',2.82+1.08*(.5+.5*np.sign(k-.5)*abs(2*k-1)**(1/1.0)),.26+.012*i,.07,pan=-.3+.05*i,rate=1+.03*i)
L('notification-02',3.95,.42,.02);L('sparkle-05',3.97,.3,.2,.9)
# gauge revs up with the needle
L('riser-01',6.48,.42,1.97);L('tick-04',5.1,.2,0,1.3);L('impact-06',6.5,.3,.07,.8);L('glitch-01',6.55,.16,.25)
# star
for i in range(9):L('tick-05',7.62+i*.12,.17,.04,pan=.3*(-1)**i,rate=1+.05*i)
L('paper-02',8.25,.5,.18);L('shutter-05',8.71,.42,0,.2);L('sparkle-03',8.76,.4,.1,2.0)
# gamepad
for i in range(6):L('pop-04',10.65+i*.08,.3,.09,rate=1+.14*i,pan=-.3+.12*i)
L('ui-click-04',11.2,.42,.0,.8)
for i in range(5):L('ui-click-03',11.2+i*.15625,.24,0,rate=(1,1.26,1.5,1.26,1)[i],pan=.25)
L('glitch-04',10.62,.2,.05,.35)
# gift
L('paper-01',13.2,.24,.5,.75);L('riser-02',13.72,.34,.77,.05)
L('pop-03',13.75,.75,.02);L('impact-04',13.75,.5,.13,1.2);L('sparkle-02',13.85,.42,.1,1.7);L('paper-06',14.0,.16,.3,.9)
# logo
L('riser-03',16.24,.55,3.72,.02);L('riser-01',16.24,.35,1.97)
L('sub-boom-04',16.25,.8,.02);L('impact-04',16.25,.9,.13);L('impact-06',16.26,.4,.07);L('sparkle-04',16.45,.42,.1,2.6)
L('slide-05',16.95,.3,.46);L('impact-02',17.53,.55,.11);L('pop-04',17.6,.35,.09);L('notification-02',18.15,.3,.02);L('sparkle-05',18.65,.22,.2,1.0)
ir=R.standard_normal((int(2.2*SR),2))*np.exp(-T(2.2)*2.7)[:,None];ir=filt(filt(ir,5200),260,'high');ir/=np.sqrt((ir**2).sum(0))
def rv(x):return np.stack([fftconvolve(x[:,c],ir[:,c])[:len(x)]for c in(0,1)],1)
def rms(x):return np.sqrt((x[:N]**2).mean())
gm,gd,gf=.115/rms(mus),.07/rms(drm),.085/rms(fx);print('gains',gm,gd,gf)
mus*=gm;drm*=gd;fx*=gf
mix=mus+drm+fx+.2*rv(mus*.9+fx*.45+drm*.1);mix=filt(mix,26,'high')
g=np.ones(len(mix));a,b,c=[int(x*SR)for x in(16.17,16.2,16.243)];g[a:b]=np.linspace(1,.06,b-a);g[b:c]=.06;mix*=g[:,None]
mix=mix[:N];q=int(.8*SR);mix[-q:]*=(np.linspace(1,0,q)**1.4)[:,None]
print('peak',np.abs(mix).max());mix=np.tanh(mix*1.25)/1.02;wavfile.write('mix.wav',SR,(mix*32767*.97).astype(np.int16))

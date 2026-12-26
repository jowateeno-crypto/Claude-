# 120 BPM, original score + synthesized design hits, locked to film.js
import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=26.2;N=int(SR*D);t=np.arange(N)/SR;rng=np.random.default_rng(3);B=.5
z=lambda:np.zeros((2,N));drm=z();mus=z();wet=z();fx=z();duck=np.ones(N)
def f(x,k,fc,o=2): return sosfilt(butter(o,fc,k,fs=SR,output='sos'),x)
def put(b,x,at,g=1,p=.5):
    x=np.atleast_2d(x); x=np.vstack([x[0]*np.sqrt(1-p)*1.41,x[0]*np.sqrt(p)*1.41]) if len(x)==1 else x
    i=int(at*SR); n=min(x.shape[1],N-i)
    if i>=0 and n>0:b[:,i:i+n]+=x[:,:n]*g
tt=lambda L:np.arange(int(L*SR))/SR; hz=lambda m:440*2**((m-69)/12); ns=lambda n:rng.standard_normal(n)
def kick(at,g=1):
    x=tt(.4);s=np.sin(2*np.pi*(47*x+5.2*(1-np.exp(-x*34))))*np.exp(-x*8.5)+f(ns(len(x)),'high',2500)*np.exp(-x*300)*.18;put(drm,np.tanh(s*1.6)*.62,at,g);i=int(at*SR);n=min(int(.26*SR),N-i);duck[i:i+n]=np.minimum(duck[i:i+n],1-.72*g*np.exp(-np.arange(n)/SR*13))
def clap(at,g=1):
    for d in(0,.012,.025):x=tt(.2);h=f(ns((2,len(x))),'band',[1000,6500])*np.exp(-x*(80 if d<.02 else 20));put(drm,h,at+d,.22*g);put(wet,h,at+d,.10*g)
def hat(at,g=1,o=0): x=tt(.25 if o else .06);put(drm,f(ns((2,len(x))),'high',8000)*np.exp(-x*(16 if o else 70)),at,.085*g)
def boom(at,g=1): x=tt(1.8);s=np.sin(2*np.pi*(36*x+9*(1-np.exp(-x*12))))*np.exp(-x*2.6);h=f(ns((2,len(x))),'low',1800)*np.exp(-x*9)*.5;put(fx,np.tanh(np.vstack([s,s])*1.5+h)*.55,at,g);put(wet,h,at,.4*g)
def whoosh(end,L=.5,g=1,up=True,a=300,b=7000):
    n=int(L*SR);x=ns((2,n));o=np.zeros((2,n));K=24
    for k in range(K):
        q=(k+.5)/K;fc=a*(b/a)**(q if up else 1-q);e=np.exp(-((np.arange(n)/n-q)*K/2.2)**2);o+=f(x,'band',[fc*.7,min(fc*1.4,22000)])*e
    e=np.linspace(0,1,n)**2.2;p=np.linspace(.15,.85,n);o*=e;o[0]*=np.sqrt(1-p)*1.4;o[1]*=np.sqrt(p)*1.4;o[:,-int(.012*SR):]*=np.linspace(1,0,int(.012*SR));put(fx,o,end-L,.38*g);put(wet,o,end-L,.15*g)
def tick(at,g=1,m=96): x=tt(.05);put(fx,(np.sin(2*np.pi*hz(m)*x)+.4*f(ns(len(x)),'high',4000))*np.exp(-x*110),at,.10*g,.3+.4*rng.random())
def saw(m,x,d=0): p=(hz(m+d)*x+rng.random())%1;return 2*p-1
def stab(ch,at,L=.32,g=1,fc=2600):
    x=tt(L);o=np.zeros((2,len(x)))
    for m in ch:
        for d in(-.11,-.04,.05,.12):s=saw(m,x,d);p=.5+d*3.6;o+=np.vstack([s*(1-p),s*p])
    o=f(o,'low',fc)*np.exp(-x*7)*np.minimum(1,x*400)*np.minimum(1,(L-x)/.02);put(mus,o,at,.085*g);put(wet,o,at,.05*g)
def bass(m,at,L=.24,g=1): x=tt(L);s=np.tanh((np.sin(2*np.pi*hz(m)*x)+.5*f(saw(m,x),'low',500))*1.5)*np.minimum(1,x*300)*np.minimum(1,(L-x)/.03);put(mus,s,at,.24*g)
def pluck(m,at,g=1,p=.5): x=tt(.6);s=(np.sin(2*np.pi*hz(m)*x+1.8*np.exp(-x*14)*np.sin(4*np.pi*hz(m)*x)))*np.exp(-x*8);put(mus,s,at,.09*g,p);put(wet,s,at,.07*g,p)
def pad(ch,at,L,g=1,fc=1500):
    x=tt(L);o=np.zeros((2,len(x)))
    for m in ch:
        for d,p in((-.07,.1),(.07,.9)):s=saw(m,x,d);o+=np.vstack([s*(1-p),s*p])
    o=f(o,'low',fc)*np.minimum(1,x/.25)*np.minimum(1,(L-x)/.3);put(mus,o,at,.035*g);put(wet,o,at,.04*g)
Am=[57,60,64,69];Fm=[53,57,60,65];Cm=[55,60,64,67];Gm=[55,59,62,67];CH=[(33,Am),(29,Fm),(36,Cm),(31,Gm)]
# 0-1 motion loop, abrupt tape stop, near silence
i=int(.98*SR);x=tt(.98);seq=np.zeros((2,i))
for k in range(8):
    if k%2==0:kick(k*.125,.9)
    hat(k*.125+.0625,1.1);pluck([69,72,76,81][k%4],k*.125,1.4,.3+.4*(k%2))
stab(Am,0,.5,1.1);x=tt(.32);put(fx,np.tanh(np.sin(2*np.pi*(330*x-470*x*x))*2)*(1-x/.32)*.16,.97)
boom(1.03,1.1);boom(1.12,.5)
for q in(1.42,1.82):whoosh(q+.1,.3,.55);kick(q+.08,.6)
for k in range(5):tick(1.9+k*.25,.8,88)
pad([57,64],1.3,1.9,1.1,700)
whoosh(3.22,.5,.9)
# B glitchy question then answer
kick(3.25,1);boom(3.25,.6)
for k in range(9):
    if rng.random()>.3:x=tt(.045);put(fx,np.sign(np.sin(2*np.pi*(180+rng.random()*900)*x))*.07,3.48+k*.055,1,rng.random())
boom(4.0,1.1);stab([45,57,60,64],4.0,.6,1.6);whoosh(4.38,.25,.7,a=1200,b=11000);whoosh(4.95,.35,1.1);boom(4.95,.8)
# groove from C to the end of F
for k in range(28):
    at=4.75+.25+k*.5     # 5.0 .. 18.5
    if at>=15.7:break
    bar=int((at-5)//2)%4;r,ch=CH[bar];e=min(1,.62+(at-5)*.06)
    if not 9.7<=at<10.95:
        kick(at,1)
        if k%2:clap(at,e)
        for q in range(4):hat(at+q*.125,(1.2 if q==2 else .6)*e,q==2 and at>10.9)
        for q in(.125,.25,.375):bass(r+(12 if q==.375 else 0),at+q,.115,e)
        stab(ch,at+(.25 if k%2 else 0),.26,.8*e,1500+at*160)
        if at>10.9:
            for q in range(4):pluck(ch[(q+k)%4]+12+(12 if q==3 else 0),at+q*.125,.9,.25+.5*(q%2))
    if k%4==0:pad(ch,at,2.05,e)
whoosh(6.1,.35,.7);tick(6.2,1);whoosh(7.75,.5,1);boom(7.75,.7)
for k in range(5):tick(8.25+k*.07,1.1,84+3*k)
whoosh(10.0,.4,.8,up=False);boom(9.95,.6)
for k in range(6):tick(9.95+k*.05,.9,76+2*k)
x=tt(1.0);put(fx,np.sin(2*np.pi*np.cumsum(110*2**(x*3.0))/SR)*x**2*.16,10.0);whoosh(11.0,.75,1.2);boom(11,1.2)
whoosh(11.35,.3,.8);whoosh(12.62,.4,1.);boom(12.62,.5);whoosh(14.24,.24,.6,up=False);boom(14.26,1.5);kick(14.26,.8)
# G door opens: bright section
whoosh(16.1,.6,1.1);boom(16.0,.9)
for k in range(11):
    at=16.0+k*.5;r,ch=[(29,Fm),(36,Cm),(31,Gm)][min(int((at-16)//1.0)%3,2)] if at<19 else (33,Am)
    kick(at);[hat(at+q*.125,(1.3 if q==2 else .7),q==2) for q in range(4)]
    if k%2:clap(at)
    for q in(.125,.25,.375):bass(r,at+q,.115)
    stab([m+12 for m in ch],at,.4,.8,5200);[pluck(ch[(q+k)%4]+24,at+q*.125,.8,.2+.6*(q%2)) for q in range(4)]
    if k%2==0:pad(ch+[ch[0]+12],at,1.05,1.3,3000)
    if at>=19:break
for k in(1,2):q=16.2+k*.62;tick(q,1.4,90);whoosh(q+.05,.2,.4)
for k in range(8):x=tt(.05);put(drm,f(ns((2,len(x))),'band',[1200,7000])*np.exp(-x*60),18.75+k*.0625,.10+.012*k)
whoosh(19.4,.4,.9,up=False);boom(19.35,.8)
# H breath
pad([53,57,60,64],19.4,1.25,2.2,1400);pad([55,59,62,67],20.5,1.2,2.2,1600)
for q,m in((19.5,69),(19.75,72),(20.05,76),(20.25,81),(20.5,79),(20.75,74),(21.0,71)):pluck(m,q,1.4,.5)
whoosh(21.75,.55,1.0);boom(21.75,.5)
# Z play: riser, release
x=tt(1.35);put(fx,np.sin(2*np.pi*np.cumsum(90*2**(x*1.9))/SR)*(x/1.35)**2*.14,21.8);whoosh(23.12,1.2,1.1);boom(23.15,1.6);kick(23.15)
for m,q in((60,0),(64,0),(67,0),(72,.0),(76,.12),(79,.25),(84,.4),(88,.6)):pluck(m+(0 if m>70 else 0),23.15+q,2,.5)
pad([48,55,60,64,67],23.1,2.9,2.6,2600);x=tt(2.8);put(mus,np.sin(2*np.pi*hz(36)*x)*np.exp(-x*1.2),23.15,.3)
ir=ns((2,int(1.8*SR)))*np.exp(-np.arange(int(1.8*SR))/SR*3.6);ir=f(f(ir,'low',7500),'high',250);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
rv=np.vstack([fftconvolve(wet[c],ir[c])[:N] for c in(0,1)])
m=drm+(mus+rv*.9)*duck+fx;m=f(m,'high',28);m*=.9/np.percentile(np.abs(m),99.9);m=np.tanh(m*1.05)
m*=np.interp(t,[0,.004,D-1.2,D-.02,D],[0,1,1,0,0]);m.T.astype(np.float32).tofile('mix3.f32')
subprocess.run('ffmpeg -y -v error -f f32le -ar 48000 -ac 2 -i mix3.f32 -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 mix3.wav',shell=True)
print([round(20*np.log10(np.sqrt((m[:,int(a*SR/2):int((a+1)*SR/2)]**2).mean())+1e-9)) for a in range(52)])

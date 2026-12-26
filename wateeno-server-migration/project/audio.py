import numpy as np,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000;D=21.5;N=int(SR*D);t=np.arange(N)/SR;rng=np.random.default_rng(3)
def load(f,tempo=None,ss=0,to=None):
    c=['ffmpeg','-v','error','-i',f'sfx/{f}.mp3']+(['-af',f'atrim={ss}:{to},asetpts=N/SR/TB'+(f',atempo={tempo}' if tempo else '')] if to else [])+['-ac','2','-ar',str(SR),'-f','f32le','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,2).T.copy()
def put(bus,x,at,g=1):
    i=int(at*SR); 
    if i<0: x=x[:,-i:]; i=0
    n=min(x.shape[1],N-i); bus[:,i:i+n]+=x[:,:n]*g
def f(x,k,fc,o=2): return sosfilt(butter(o,fc,k,fs=SR,output='sos'),x)
def fade(x,a=.01,b=.05):
    x=x.copy();a=int(a*SR);b=int(b*SR);x[:,:a]*=np.linspace(0,1,a);x[:,-b:]*=np.linspace(1,0,b)**2;return x
hz=lambda m:440*2**((m-69)/12)
mus=np.zeros((2,N));wet=np.zeros((2,N));sfx=np.zeros((2,N))
C=[(0,3.42,[38,45,50,53],.55),(3.42,7.08,[38,50,57,62,65],.7),(7.08,9.,[34,50,58,62,65],.75),(9.,10.75,[41,53,57,60,67],.8),(10.75,12.83,[36,52,55,60,67],.85),
   (12.83,14.5,[43,55,58,62,69],.95),(14.5,16.4,[34,53,58,62,65,69],.8),(16.4,18.4,[36,52,55,60,64,67],.85),(18.4,21.5,[41,48,53,57,60,65,72],1.05)]
for a,b,ch,g in C:   # detuned saw pad through opening filter
    n=int((b-a+.7)*SR);tt=np.arange(n)/SR;o=np.zeros((2,n))
    for m in ch:
        for d,p in((-.07,.2),(0,.5),(.08,.8)):
            ph=(hz(m+d)*tt+rng.random())%1; s=(2*ph-1)*(.5 if m<45 else .3); o[0]+=s*np.sqrt(1-p);o[1]+=s*np.sqrt(p)
    fc=350+a*95; o=f(o,'low',fc,2); e=np.minimum(1,tt/.45)*np.clip((b-a+.7-tt)/.7,0,1); put(wet,o*e*g*.13,a)
    if a>0:
        sub=np.sin(2*np.pi*hz(ch[0] if ch[0]>36 else ch[0])*tt)*e*g*.22; put(mus,np.vstack([sub,sub]),a)
B=.2  # 16ths pulse
k=0
for i in np.arange(3.42,18.3,B):
    ch=next(c for c in C if c[0]<=i+1e-6<c[1]); hi=[m for m in ch[2] if m>48]; m=hi[k%len(hi)]+(12 if k%4==2 else 0); n=int(.5*SR);tt=np.arange(n)/SR
    s=(np.sin(2*np.pi*hz(m)*tt)+.35*np.sin(4*np.pi*hz(m)*tt)+.15*np.sin(6*np.pi*hz(m)*tt))*np.exp(-tt*11)*(1-np.exp(-tt*900))
    p=.5+.35*np.sin(k*1.7); g=.05+.045*min(1,(i-3.4)/9); x=np.vstack([s*np.sqrt(1-p),s*np.sqrt(p)])*g*(1.35 if k%4==0 else .8); put(mus,x,i);put(wet,x*.9,i)
    if k%4==0 and i<18:   # soft pulse kick
        tt=np.arange(int(.35*SR))/SR; q=np.sin(2*np.pi*(46*tt+9*(1-np.exp(-tt*28))/1.))*np.exp(-tt*9); put(mus,np.vstack([q,q]),i,.24)
    if k%2==1 and i>7: h=f(rng.standard_normal((2,int(.06*SR))),'high',7000)*np.exp(-np.arange(int(.06*SR))/SR*70); put(mus,h,i,.022)
    k+=1
for a,m in((14.5,77),(15.45,74),(16.4,79),(17.4,76),(18.4,81),(19.3,84),(20.,77)):  # hopeful bells
    tt=np.arange(int(2.2*SR))/SR; s=sum(np.sin(2*np.pi*hz(m)*r*tt)*g*np.exp(-tt*d) for r,g,d in((1,1,2),(2,.4,3),(3.01,.18,5))); put(wet,np.vstack([s,s]),a,.055)
ir=rng.standard_normal((2,int(2.6*SR)))*np.exp(-np.arange(int(2.6*SR))/SR*2.4); ir=f(f(ir,'low',5500),'high',180); ir/=np.sqrt((ir**2).sum(1,keepdims=True))
mus+=wet*.75+np.vstack([fftconvolve(wet[c],ir[c])[:N] for c in(0,1)])*.55
# ---- sfx
def env(p): return np.interp(t,*zip(*p))
room=load('room')[:,SR*20:SR*20+N]; room/=np.abs(room).max(); sfx+=room*env([(0,.5),(.6,.5),(2.6,.03),(3.35,.02),(3.6,.42),(12.8,.35),(14.5,.12),(18,.03),(21.5,0)])
dr=load('drone')[:,:N]; dr/=np.abs(dr).max(); sfx+=dr*env([(0,.5),(3.3,.55),(4,.15),(7,0),(21.5,0)])
nm=lambda x:x/np.abs(x).max()
boom=nm(load('boom')); down=nm(load('down')); data=nm(load('data')); up=nm(load('up')); ris=nm(load('riser')); logo=nm(load('logo')); clk=nm(load('click'))
put(sfx,boom,.0,.45); put(sfx,down,.35,.5); put(sfx,boom,3.15,.6)
for i,a in enumerate(np.linspace(.45,2.55,8)): put(sfx,clk,a,.30+.03*i)
put(sfx,fade(data[:,:int(5.6*SR)],.05,.6),7.1,.17)
put(sfx,fade(up[:,:int(3.4*SR)],.1,1.2),11.9,.3); put(sfx,boom,12.6,.4)
pk=lambda x:np.argmax(np.convolve(np.abs(x).mean(0),np.ones(2400)/2400,'same'))/SR
print('logo peak',pk(logo),'riser peak',pk(ris),'boom',pk(boom))
r=fade(ris[:,:int(3.15*SR)],.4,.05); put(sfx,r,18.4-3.15,.3)
lp=pk(logo); put(sfx,fade(logo[:,int(max(0,lp-.12)*SR):],.01,.5),18.4-min(.12,lp),.7); put(sfx,boom,18.1,.5)
def whoosh(at,L=.9,g=.3):
    n=int(L*SR);tt=np.linspace(0,1,n);x=rng.standard_normal((2,n));o=np.zeros((2,n));bl=1024
    for j in range(0,n-bl,bl//2):
        c=.5+.5*np.cos(2*np.pi*(j/n-.6)); fc=300+4200*c**2; X=np.fft.rfft(x[:,j:j+bl]*np.hanning(bl)); fr=np.fft.rfftfreq(bl,1/SR); o[:,j:j+bl]+=np.fft.irfft(X*np.exp(-(np.log2((fr+1)/fc)/.8)**2))
    o*=np.where(tt<.6,(tt/.6)**3,((1-tt)/.4)**1.6); p=np.linspace(0.15,.85,n); o=np.vstack([o[0]*np.sqrt(1-p),o[1]*np.sqrt(p)]); put(sfx,o/np.abs(o).max(),at-.6*L,g)
for a,g in((3.42,.55),(7.08,.35),(9.,.35),(10.4,.2),(11.7,.2),(12.83,.45),(14.5,.4),(16.35,.15)): whoosh(a,.9,g)
# ---- voice
vo=np.zeros((2,N))
for nme,s0,s1,at in(('vo',0,3.62,.2),('vo',4.26,8.56,3.5),('vo2',0,6.2,7.4),('vo',14.42,17.9,15.3),('vo',18.36,21.3,18.55)):
    put(vo,fade(load(nme,1.12,s0,s1),.01,.04),at)
vo=f(vo,'high',75); vo+= .25*f(vo,'low',220)
v=np.vstack([fftconvolve(vo[c],ir[c][:int(.9*SR)])[:N] for c in(0,1)]); vo=vo/np.abs(vo).max()*.8; vo+=v/np.abs(v).max()*.05
e=np.convolve(np.abs(vo).mean(0),np.ones(4800)/4800,'same'); duck=1-.5*np.clip(e/.06,0,1); duck=np.convolve(duck,np.ones(9600)/9600,'same')
bed=mus/np.abs(mus).max()*.62+sfx*.62; mix=bed*duck+vo
mix*=env([(0,1),(20.7,1),(21.5,0)]); mix=np.tanh(mix*1.05)
mix.T.astype(np.float32).tofile('mix.f32')
subprocess.run('ffmpeg -y -v error -f f32le -ar 48000 -ac 2 -i mix.f32 -af loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000 mix.wav',shell=True)
for a in range(0,22,1): print(a,round(20*np.log10(np.sqrt((bed*duck)[:,a*SR:(a+1)*SR].__pow__(2).mean())+1e-9),1),round(20*np.log10(np.sqrt((vo[:,a*SR:(a+1)*SR]**2).mean())+1e-9),1),end=' | ')

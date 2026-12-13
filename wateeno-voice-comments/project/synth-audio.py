import numpy as np, wave, sys
SR=44100; DUR=19.5; N=int(SR*DUR)
out=np.zeros((N,2))
t=np.arange(N)/SR
rng=np.random.default_rng(3)
def add(sig,start,gain=1.0,pan=0.0):
    i=int(start*SR); sig=sig[:max(0,N-i)]
    out[i:i+len(sig),0]+=sig*gain*(1-pan*0.5); out[i:i+len(sig),1]+=sig*gain*(1+pan*0.5)
def env(n,a,d):
    tt=np.arange(n)/SR; return np.minimum(tt/a,1)*np.exp(-tt/d)
BPM=112; beat=60/BPM
def kick():
    n=int(.35*SR); tt=np.arange(n)/SR
    f=50+120*np.exp(-tt*30); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-tt*9)
def hat():
    n=int(.06*SR); s=rng.standard_normal(n); s=np.diff(s,prepend=0)
    return s*env(n,.001,.015)
def snare():
    n=int(.25*SR); tt=np.arange(n)/SR
    return (rng.standard_normal(n)*0.6+np.sin(2*np.pi*190*tt)*0.5)*np.exp(-tt*18)
def pluck(freq,d=.5):
    n=int(d*SR*1.6); tt=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*freq*k*tt)/k**1.3 for k in range(1,6))
    return s*env(n,.004,d*0.45)
def pad(freqs,d):
    n=int(d*SR); tt=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*f*tt+np.sin(2*np.pi*.3*tt))+0.5*np.sin(2*np.pi*f*1.004*tt) for f in freqs)
    e=np.minimum(tt/.3,1)*np.minimum((d-tt)/.3,1)
    return s*e/len(freqs)
# chords Am F C G
chords=[[220,261.6,329.6],[174.6,220,261.6],[130.8,196,261.6*1.0],[196,246.9,293.7]]
bass=[55*2,43.65*2,65.41,49*2]
bar=beat*4
nb=int(DUR/beat)+1
start_music=1.6
for b in range(nb):
    tb=b*beat
    if tb>DUR: break
    ci=(b//4)%4
    if tb>=start_music:
        add(kick(),tb,0.55)
        if b%2==1: add(snare(),tb,0.18)
        add(hat(),tb+beat/2,0.12,0.4)
        add(hat(),tb+beat*0.75,0.06,-0.4)
        add(pluck(bass[ci],.35),tb,0.22)
        if 10.1<tb<14.0:  # music-comment section: melody arpeggio
            arp=chords[ci]
            add(pluck(arp[b%3]*2,.3),tb,0.10,0.3)
            add(pluck(arp[(b+1)%3]*2,.3),tb+beat/2,0.08,-0.3)
    if b%4==0:
        add(pad([c for c in chords[ci]],bar),tb,0.10)
# intro riser
n=int(1.6*SR); tt=np.arange(n)/SR
add(rng.standard_normal(n)*(tt/1.6)**2*0.15,0)
add(np.sin(2*np.pi*(200+400*(tt/1.6)**2)*tt)*(tt/1.6)*0.08,0)
def tap(f0=1800):
    n=int(.08*SR); tt=np.arange(n)/SR
    return np.sin(2*np.pi*f0*tt)*np.exp(-tt*60)+rng.standard_normal(n)*np.exp(-tt*200)*.3
def whoosh(d=.45,up=True):
    n=int(d*SR); s=rng.standard_normal(n); tt=np.arange(n)/SR
    # simple lowpass via moving average of varying length
    k=24; s=np.convolve(s,np.ones(k)/k,'same')
    e=np.sin(np.pi*tt/d)**2
    return s*e*3
def chime(f0=880):
    n=int(.7*SR); tt=np.arange(n)/SR
    return (np.sin(2*np.pi*f0*tt)+0.6*np.sin(2*np.pi*f0*1.5*tt)+0.3*np.sin(2*np.pi*f0*2*tt))*np.exp(-tt*6)
def pop(f0=600):
    n=int(.12*SR); tt=np.arange(n)/SR
    f=f0+900*np.exp(-tt*40); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt*30)
fr=lambda x:x/30
for x in [98,170,242,302,378,406,505]: add(tap(),fr(x),0.35)
add(tap(1200),fr(452),0.3); add(tap(1500),fr(466),0.25)
for x,g in [(52,.25),(104,.3),(308,.3),(360,.22),(394,.18),(410,.22),(528,.3)]: add(whoosh(),fr(x)-0.1,g)
add(chime(988),fr(250),0.16); add(chime(1175),fr(420),0.16)
for i in range(7): add(pop(500+i*90),fr(470+i*3),0.12)
add(chime(1318),fr(518),0.18)
# record beep
add(np.sin(2*np.pi*1046*np.arange(int(.12*SR))/SR)*np.exp(-np.arange(int(.12*SR))/SR*20),fr(174),0.18)
# fade out
fade=np.ones(N); fs=int(1.2*SR); fade[-fs:]=np.linspace(1,0,fs)
out*=fade[:,None]
out/=np.max(np.abs(out))*1.12
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((out*32767).astype(np.int16).tobytes()); w.close()

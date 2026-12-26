# "We're back": bright major score, 120 BPM, synthesized, locked to k2/film.js
src=open('audio3.py').read().split('# 0-1 motion loop')[0].replace("D=25.;","D=20.;").replace("D=26.2;","D=20.;").replace("default_rng(3)","default_rng(11)")
exec(src)
G=[55,59,62,67];Dm=[54,57,62,69];Em=[55,59,64,67];Cc=[55,60,64,67];PR=[(31,G),(38,Dm),(28,Em),(36,Cc)]
def bell(m,at,g=1,p=.5): x=tt(1.3);s=(np.sin(2*np.pi*hz(m)*x)+.5*np.sin(2*np.pi*hz(m)*2.76*x)*np.exp(-x*6)+.25*np.sin(2*np.pi*hz(m)*5.4*x)*np.exp(-x*14))*np.exp(-x*4.5);put(mus,s,at,.06*g,p);put(wet,s,at,.08*g,p)
def brass(ch,at,L=.42,g=1):
    x=tt(L);o=np.zeros((2,len(x)))
    for m in ch:
        for d in(-.08,.0,.09):s=saw(m,x*(1),d);p=.5+d*3.5;o+=np.vstack([s*(1-p),s*p])
    lo=f(o,'low',900);hi=f(o,'low',4200);en=np.minimum(1,x/.035);w=np.exp(-x*5)*en;o=(lo*(1-w)+hi*w)*np.minimum(1,x/.012)*np.minimum(1,(L-x)/.05)*np.exp(-x*1.4);put(mus,o,at,.075*g);put(wet,o,at,.06*g)
def pop(at,g=1):  # confetti cannon
    x=tt(.5);h=f(ns((2,len(x))),'band',[500,9000])*(np.exp(-x*45)+.10*np.exp(-x*7));put(fx,h,at,.5*g);put(wet,h,at,.2*g)
    for k in range(26):q=.05+rng.random()**1.5*.9;put(fx,np.sin(2*np.pi*(3500+rng.random()*4500)*tt(.03))*np.exp(-tt(.03)*160),at+q,.018*g,rng.random())
def boing(at,m=60,g=1): x=tt(.22);put(fx,np.sin(2*np.pi*np.cumsum(hz(m)*(1+.9*np.exp(-x*28)))/SR)*np.exp(-x*17),at,.20*g)
def click(at,g=1): x=tt(.09);put(fx,f(ns((2,len(x))),'band',[1400,6000])*np.exp(-x*110)+np.sin(2*np.pi*190*x)*np.exp(-x*55)*.9,at,.42*g)
# intro
pad([43,55,59,62],0,1.5,1.5,600);boing(.22,55,.7)
for k in range(3):bell([79,83,86][k],.45+k*.25,.9,.3+.2*k)
x=tt(.5);put(fx,np.sin(2*np.pi*np.cumsum(160*2**(x*3.2))/SR)*(x/.5)**2*.13,.93);click(1.45,1.3);whoosh(1.58,.3,.8);boom(1.5,1.3);pop(1.62,1);pop(1.68,.8)
# groove 1.5 → 16.75, thinner under the apology
for k in range(31):
    at=1.5+k*.5;r,ch=PR[(k//4)%4] if k<14 else PR[((k-14)//4+2)%4] if k<20 else PR[((k-20)//2)%4]
    soft=8.5<=at<11.5;e=.45 if soft else 1
    if not soft:
        kick(at)
        if k%2:clap(at,1.1)
        for q in range(4):hat(at+q*.125,1.2 if q==2 else .6,q==2)
        for q,o in((0,0),(.125,12),(.25,0),(.375,12)):bass(r+o,at+q,.105,.95)
        if k%2==0:brass(ch+[ch[0]+12],at,.3,1);brass([m+12 for m in ch[1:]],at+.375,.14,.7)
        for q in range(4):pluck(ch[[0,2,1,3][q]]+24,at+q*.125,.7,.2+.6*(q%2))
    else:
        if k%2==0:kick(at,.55);[bell(m+12,at+j*.125,.9,.3+.13*j) for j,m in enumerate(ch)]
        else:hat(at,.8,1)
        bass(r+12,at,.4,.6)
    if k%4==0:pad(ch,at,2.05,1.5 if soft else .8,1500 if soft else 2400)
# transitions & accents
for i in range(4):boing(1.62+i*.07,60+3*i,.6)
boing(2.27,50,1);whoosh(4.1,.4,.9);boom(4.05,.6);boing(4.12,62,.8)
for i in range(5):tick(4.62+i*.08,1,86+2*i)
whoosh(6.65,.4,.9);[bell(m,6.6+i*.05,.9,.2+.15*i) for i,m in enumerate((79,83,86,91,95))]
boing(7.12,57,1.1);click(7.14,.6);boing(7.37,60,1.1);click(7.39,.6)
whoosh(8.78,.5,1);boom(8.75,.35)
for h in(9.1,10.1,11.1):
    for d,g in((0,1),(.16,.7)):x=tt(.25);put(fx,np.sin(2*np.pi*(52+18*np.exp(-x*30))*x)*np.exp(-x*16),h+d,.32*g)
whoosh(10.2,.3,.45);whoosh(11.72,.4,1);boom(12.0,.9);click(12.0,.7)
for k in range(15):x=tt(.05);put(fx,f(ns((2,len(x))),'band',[300,2600])*np.exp(-x*70),12.55+k*.052,.10+.022*k)   # box rattle
x=tt(.8);put(fx,np.sin(2*np.pi*np.cumsum(140*2**(x*2.6))/SR)*(x/.8)**2*.13,12.55)
pop(13.35,1.1);whoosh(13.55,.3,.8);boom(13.5,1.2);[bell(m,13.5+i*.06,1.2,.2+.15*i) for i,m in enumerate((74,79,83,86,91))]
for q,m in((14.5,62),(15.5,66)):whoosh(q+.05,.32,.9);boing(q+.06,m,1);kick(q,.5)
sq=lambda m,at,g=1:put(fx,np.sign(np.sin(2*np.pi*hz(m)*tt(.075)))*np.exp(-tt(.075)*18),at,.055*g)
for i,m in enumerate((79,83,86,91,86,91,95,98)):sq(m,15.62+i*.0833)   # arcade arpeggio for the games
pop(15.6,.6)
# finale
whoosh(16.95,.45,1.1);boom(16.9,1.4);kick(17.0);brass([55,59,62,67,71],17.0,1.2,1.3);pad([43,55,59,62,67,71],17.0,2.9,2.4,3000)
for i,m in enumerate((79,83,86,91,95,98)):bell(m,17.05+i*.11,1.5,.2+.12*i)
for i,(q,m) in enumerate(((17.75,86),(18.0,90),(18.25,91),(18.75,95))):bell(m,q,1.4)
kick(17.5,.6);clap(17.5,.6);kick(18.0,.7);x=tt(1.9);put(mus,np.sin(2*np.pi*hz(31)*x)*np.exp(-x*1.3),17.0,.34)
ir=ns((2,int(1.6*SR)))*np.exp(-np.arange(int(1.6*SR))/SR*4);ir=f(f(ir,'low',8500),'high',280);ir/=np.sqrt((ir**2).sum(1,keepdims=True))
rv=np.vstack([fftconvolve(wet[c],ir[c])[:N] for c in(0,1)])
m=drm+(mus+rv*.9)*duck+fx;m=f(m,'high',28);m*=.9/np.percentile(np.abs(m),99.9);m=np.tanh(m*1.05);m*=np.interp(t,[0,.004,D-1.1,D-.02,D],[0,1,1,0,0]);m.T.astype(np.float32).tofile('mix4.f32')
subprocess.run('ffmpeg -y -v error -f f32le -ar 48000 -ac 2 -i mix4.f32 -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 mix4.wav',shell=True)
print([int(round(20*np.log10(np.sqrt((m[:,int(a*SR/2):int((a+1)*SR/2)]**2).mean())+1e-9))) for a in range(40)])

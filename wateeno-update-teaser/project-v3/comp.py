# grade + captions + grain + cut shake -> mp4.   python3 comp.py out.mp4 | python3 comp.py test g 5 ...
import sys,numpy as np,subprocess,os
from PIL import Image
import cv2
cv2.setNumThreads(4)
LEN=dict(a=54,b=58,c=58,d=56,e=56,f=64,g=104);W,H=1080,1920
SUB=dict(a=(26,50),b=(30,57),c=(30,57),d=(28,55),e=(26,55),f=(36,63),g=(66,999));SY=dict(a=1640,b=1620,c=1745,d=1540,e=1690,f=1700,g=1720)
SCR=dict(a=.8,b=.45,c=.2,d=.2,e=.6,f=.4,g=.65)
subs={k:np.array(Image.open(f'sub_{k}.png')).astype(np.float32)/255 for k in LEN}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);vig=1-.38*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2)*2.1,0,1)[...,None]
rn=np.random.default_rng(3);G=[cv2.GaussianBlur(rn.standard_normal((H,W)).astype(np.float32),(0,0),.8)*1.5 for _ in range(9)]
def frame(s,f):
    im=cv2.imread(f'fr/{s}_{f:03d}.png',cv2.IMREAD_UNCHANGED)[...,:3].astype(np.float32)/65535;im=cv2.resize(im,(W,H),interpolation=cv2.INTER_LANCZOS4)
    im=np.clip(im+.45*(im-cv2.GaussianBlur(im,(0,0),1.4)),0,1)
    hit=[(0,1)] if s!='a' else []
    if s=='f':hit.append((24,1.3))
    if s=='g':hit=[(18,1.8)]
    k=sum(a*np.exp(-(f-t)/3.2) for t,a in hit if f>=t)
    if k>.03:
        r=np.random.default_rng(f*7+ord(s));dx,dy=r.uniform(-1,1,2)*13*k;z=1.02+.035*k;M=np.float32([[z,0,W/2*(1-z)+dx],[0,z,H/2*(1-z)+dy]]);im=cv2.warpAffine(im,M,(W,H),borderMode=cv2.BORDER_REPLICATE)
        o=int(round(5*k));ed=lambda c,q:cv2.warpAffine(c,np.float32([[1,0,q],[0,1,0]]),(W,H),borderMode=cv2.BORDER_REPLICATE);im=np.stack([ed(im[...,0],o),im[...,1],ed(im[...,2],-o)],-1) if o else im
        im=im*(1+.45*k*(f-max(t for t,_ in hit if f>=t)<2))
    im=np.clip(im,0,1);im=im*vig;l=im.mean(-1,keepdims=True);im=im+(1-l)**3*np.array([.012,.006,.004],np.float32) # cool lift in blacks (BGR)
    a,b=SUB[s]
    if a<=f<=b:
        u=min(1,(f-a+1)/9);u=1-(1-u)**3;v=min(1,(b-f+1)/5);S=subs[s];bl=(1-u)*14
        if bl>.4:S=cv2.GaussianBlur(S,(0,0),bl)
        im=im*(1-SCR[s]*u*v*np.exp(-((yy-SY[s])/150)**2)[...,None]);y=int(SY[s]-110+(1-u)*24);A=S[...,3:]*u*v;im[y:y+220]=im[y:y+220]*(1-A)+S[...,2::-1]*A if False else im[y:y+220]*(1-A)+S[...,:3]*A
    if s=='g' and f>LEN['g']-12:im=im*((LEN['g']-1-f)/11)
    g=np.roll(G[(f*5+ord(s))%9],(f*37%200,f*91%300),(0,1))[...,None];im=im+g*(.010+.018*np.sqrt(np.clip(im.mean(-1,keepdims=True),0,1))*(1-im.mean(-1,keepdims=True)))
    return (np.clip(im,0,1)*255+rn.random((H,W,1))-.5).clip(0,255).astype(np.uint8)
if sys.argv[1]=='test':
    a=sys.argv[2:];cv2.imwrite('ct.jpg',np.hstack([cv2.resize(frame(a[i],int(a[i+1])),(540,960),interpolation=cv2.INTER_AREA) for i in range(0,len(a),2)]))
else:
    p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -i mix.wav -af alimiter=limit=0.84:level=false,aresample=48000 -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset medium -crf 19 -maxrate 15M -bufsize 36M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -c:a aac -b:a 256k -t 18.75 -movflags +faststart {sys.argv[1]}'.split(),stdin=subprocess.PIPE)
    for s,n in LEN.items():
        for f in range(n):p.stdin.write(frame(s,f).tobytes())
    p.stdin.close();print(p.wait())

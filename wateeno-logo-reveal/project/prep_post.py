"""assets/post.png (feed post, 1080:640) and assets/final.png (same framing, paper extended to full 9:16) from the calligraphy; story photos from the app screenshot.
python3 prep_post.py calligraphy.jpg screenshot.jpg"""
import cv2, numpy as np, sys
a=cv2.imread(sys.argv[1]); X0,X1,CY0,Z=60,1008,278,2            # Z = 2160 px wide masters
src=a[4:576]; k=1080*Z/(X1-X0); big=cv2.resize(src,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC).astype(np.float32); big+=.8*(big-cv2.GaussianBlur(big,(0,0),3.2))
big=big[:,int(X0*k):int(X0*k)+1080*Z]; h=big.shape[0]; cy=int((CY0-4)*k); H=1920*Z; top=int(900*Z)-cy; bot=H-top-h
lf=cv2.GaussianBlur(big,(0,0),45); q=int(70*k); clean=big[8:q]-cv2.GaussianBlur(big[8:q],(0,0),25)          # paper grain only
def ext(n,edge,seed):
    r=np.random.default_rng(seed); g=np.concatenate([clean[::r.choice((1,-1)),::r.choice((1,-1))] for _ in range(n//len(clean)+1)])[:n]; return np.repeat(edge[None],n,0)+g
e0=cv2.GaussianBlur(np.median(big[4:40],0)[None],(0,0),90)[0]; e1=cv2.GaussianBlur(np.median(big[-40:-4],0)[None],(0,0),90)[0]
f=np.concatenate([ext(top,e0,1),big,ext(bot,e1,2)])
for y,e in((top,e0),(top+h,e1)):                                # feather the two joins
    n=60; w=np.linspace(0,1,n)[:,None,None]; s=slice(y,y+n) if y==top else slice(y-n,y); ww=w if y==top else w[::-1]; f[s]=f[s]*ww+(e[None]+(clean[:n]))*(1-ww)
f=np.clip(f,0,255).astype(np.uint8); cv2.imwrite('assets/final.png',f)
c=900*Z; cv2.imwrite('assets/post.png',cv2.resize(f[c-320*Z:c+320*Z],(1620,960),interpolation=cv2.INTER_AREA))
s=cv2.imread(sys.argv[2])
for n,cx,cy,r in(('story1',408,163,64),('story2',570,167,68)):
    p=cv2.copyMakeBorder(s,0,0,0,60,cv2.BORDER_REPLICATE)[cy-r:cy+r,cx-r:cx+r]; p=cv2.resize(p,(420,420),interpolation=cv2.INTER_LANCZOS4); cv2.imwrite(f'assets/{n}.png',p)

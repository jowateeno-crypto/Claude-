"""Builds clean vector outlines (W + play triangle, wordmark) from the source logo -> logo.json"""
import json, sys, numpy as np, cv2
from skimage import measure
from scipy.ndimage import gaussian_filter, gaussian_filter1d
src = sys.argv[1]

def rounded(vs, n=14):
    """vs: (x,y,r) polygon -> dense polyline with filleted corners. ('q',cx,cy,x,y,r) = quadratic edge."""
    P=[]; N=len(vs)
    for i,(x,y,r) in enumerate(vs):
        p=np.array([x,y],float); a=np.array(vs[i-1][:2],float)-p; b=np.array(vs[(i+1)%N][:2],float)-p
        la,lb=np.linalg.norm(a),np.linalg.norm(b); a/=la; b/=lb
        th=np.arccos(np.clip(a@b,-1,1)); t=r/np.tan(th/2)
        t=min(t,la*.49 if r<30 else la*.9,lb*.49 if r<30 else lb*.9); r=t*np.tan(th/2)
        c=p+(a+b)/np.linalg.norm(a+b)*r/np.sin(th/2)
        s,e=p+a*t-c,p+b*t-c
        a0,a1=np.arctan2(s[1],s[0]),np.arctan2(e[1],e[0]); d=(a1-a0+np.pi)%(2*np.pi)-np.pi
        for k in np.linspace(0,1,n): P.append(c+r*np.array([np.cos(a0+d*k),np.sin(a0+d*k)]))
    return np.array(P)
L=rounded([(38,42,24),(508,42,24),(508,133,26),(412,133,49),(646,828,190),(803,844,24),(694,1171,32),(456,1171,34),(103,133,60),(38,133,20)])
R=rounded([(1209,42,24),(1675,42,24),(1675,133,20),(1610,133,60),(1238,1171,34),(1019,1171,32),(912,846,24),(1066,828,190),(1306,133,49),(1209,133,26)])
arc=[(1023-(1023-752)*k, 352-4*42*k*(1-k)*.9, 60) for k in np.linspace(0,1,9)]
arc=[(x,y,10 if i in(0,8) else 1) for i,(x,y,_) in enumerate(arc)]
M=rounded([(643,42,24),(1063,42,24),(1063,133,26),(980,133,44),]+arc+[(697,133,42),(643,133,20)],8)
T=rounded([(750,386,24),(1092,572,22),(750,775,24)])
c=np.array([856.5,606.5]); S=1129.
W={k:((v-c)/S) for k,v in dict(left=L,mid=M,right=R,play=T).items()}   # height = 1, y down, centered

# wordmark
im=cv2.imread(src,-1).astype(np.float32)[925:1140,120:1130]
lum=im[...,:3].mean(2)*im[...,3]/255
k=6; up=cv2.resize(lum,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC); up=gaussian_filter(up,4)
lab=measure.label(up>105); out=[]
for r in measure.regionprops(lab):
    if r.area<3000 or r.bbox[2]-r.bbox[0]<200: continue
    m=np.where(lab==r.label,up,0); m=gaussian_filter(np.maximum(m,0),3)
    cs=[c for c in measure.find_contours(np.pad(m,4),105) if len(c)>250]
    cs.sort(key=len,reverse=True)
    rings=[]
    for q in cs:
        q=q[:-1]; q=np.stack([gaussian_filter1d(q[:,j],9,mode='wrap') for j in(1,0)],1)[::7]; rings.append(q)
    out.append((r.bbox[1],rings))
out.sort(key=lambda o:o[0])
al=np.concatenate([q for _,rs in out for q in rs]); lo,hi=al.min(0),al.max(0); cc=(lo+hi)/2; w=hi[0]-lo[0]
word=[[((q-cc)/w).tolist() for q in rs] for _,rs in out]     # width = 1
json.dump(dict(W={k:v.tolist() for k,v in W.items()},word=word),open('logo.json','w'))
print(len(word),[len(x) for x in word],(hi-lo)/w)
# overlay check
if len(sys.argv)>2:
    f=cv2.imread(src,-1).astype(np.float32); a=f[300:790,280:960]; a=a[...,:3]*a[...,3:]/255
    a=cv2.resize(a,None,fx=2.5,fy=2.5).astype(np.uint8).copy()
    for v in (L,R,M,T): cv2.polylines(a,[np.round(v*16).astype(np.int32)],True,(0,0,255),2,cv2.LINE_AA,4)
    b=cv2.resize(lum,None,fx=1700/lum.shape[1],fy=1700/lum.shape[1]); b=cv2.cvtColor(np.clip(b,0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR); h=b.shape[0]
    for _,rs in out:
        for q in rs: cv2.polylines(b,[np.round(q/k*1700/lum.shape[1]*16).astype(np.int32)],True,(0,0,255),2,cv2.LINE_AA,4)
    cv2.imwrite(sys.argv[2],np.vstack([a,b]))

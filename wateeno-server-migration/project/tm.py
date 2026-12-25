import os,sys
os.environ['OPENCV_IO_ENABLE_OPENEXR']='1'
import cv2,numpy as np
def aces(x): return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
import OpenEXR
def load(p):
    c=OpenEXR.File(p).channels(); a=c.get('RGBA',c.get('RGB')).pixels if ('RGBA' in c or 'RGB' in c) else np.dstack([c[k].pixels for k in 'RGB'])
    return np.nan_to_num(a[...,:3].astype(np.float32))[...,::-1].copy()
if __name__=='__main__':
    ims=[]
    for p in sys.argv[2:]:
        a=load(p); h=a.shape[0]
        g=sum(cv2.GaussianBlur(np.minimum(a,12),(0,0),h*s)*w for s,w in((.004,.12),(.018,.07),(.07,.05)))
        ims.append((aces((a+g)*1.0)**(1/2.2)*255).astype(np.uint8))
    cv2.imwrite(sys.argv[1],np.hstack(ims))

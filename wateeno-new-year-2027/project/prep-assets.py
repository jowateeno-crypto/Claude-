"""Builds the derived assets: digit outlines, the liquid '2' distance field, clean logo layers."""
import json, numpy as np, cv2
from scipy import ndimage as nd
A='assets/'
out={}
from shapely.geometry import Polygon,Point,box; from shapely import affinity as af; from shapely.ops import unary_union as U
rd=lambda g,r:g.buffer(r).buffer(-2*r).buffer(r)
th=np.linspace(0,2*np.pi,400,endpoint=False)
heart=Polygon(np.stack([16*np.sin(th)**3,13*np.cos(th)-5*np.cos(2*th)-2*np.cos(3*th)-np.cos(4*th)],1)).buffer(1.2)
st=Polygon([(r*np.sin(k*np.pi/5),r*np.cos(k*np.pi/5)) for k in range(10) for r in [(1.6,.84)[k%2]]]); star=rd(st,.13)
loop=af.rotate(Point(0,0).buffer(1).difference(af.scale(Point(0,0).buffer(1),.5,.42)),0); loop=af.scale(loop,.2,.125)
gift=U([box(-.40,-.5,.40,.14).buffer(-.03).buffer(.03),box(-.48,.1,.48,.28).buffer(-.03).buffer(.03),af.rotate(af.translate(loop,-.17,.385),-24),af.rotate(af.translate(loop,.17,.385),24),box(-.07,.25,.07,.38)]).difference(box(-.065,-.45,.065,.05))
cr=[(-1,-.62),(1,-.62),(1.18,.5),(.55,-.02),(0,.85),(-.55,-.02),(-1.18,.5)]; crown=U([rd(Polygon(cr),.03),box(-1.02,-.8,1.02,-.55).buffer(.03)]+[Point(x,y).buffer(.14) for x,y in((1.18,.55),(0,.93),(-1.18,.55))])
for k,g in dict(heart=heart,gift=gift,star=star,crown=crown).items():
    x0,y0,x1,y1=g.bounds; g=af.scale(af.translate(g,-(x0+x1)/2,-(y0+y1)/2),1/(y1-y0),1/(y1-y0),origin=(0,0)).simplify(.0006)
    print(k,g.geom_type,len(g.interiors),(x1-x0)/(y1-y0)); out[k]=[[(round(a,5),round(b,5)) for a,b in list(r.coords)[:-1]] for r in [g.exterior,*g.interiors]]
json.dump(out,open(A+'shapes.json','w'))
# signed distance field of the heart : 320x480 over [-.6667,.6667]x[-1,1] (glyph height 1)
S=4; W,H=320*S,480*S; m=np.zeros((H,W),np.uint8)
for c in out['heart']:
    p=np.array(c); q=np.stack([(p[:,0]/1.3333+.5)*W,(.5-p[:,1]/2)*H],1); cv2.fillPoly(m,[np.int32(q.round())],255 if c is out['heart'][0] else 0)
d=(nd.distance_transform_edt(m==0)-nd.distance_transform_edt(m>0))/(H/2)
d=nd.gaussian_filter(d,S*1.6)[::S,::S].astype('<f4'); d[::-1].tofile(A+'sdf-heart.bin')
# logo
im=cv2.imread(A+'logo-source.png',cv2.IMREAD_UNCHANGED); print(im.shape, im[...,3].min() if im.shape[2]>3 else '')
rgb=im[...,:3].astype(float); a=im[...,3:]/255. if im.shape[2]==4 else np.ones(im.shape[:2]+(1,))
rgb=rgb*a; lum=rgb.min(2)
lab,n=nd.label(lum>105); sz=nd.sum(np.ones_like(lab),lab,range(1,n+1))
for i in np.argsort(-sz)[:22]:
    ys,xs=np.where(lab==i+1); print(i+1,int(sz[i]),xs.min(),xs.max(),ys.min(),ys.max())
def soft(mask,s=1.6): return np.clip((nd.gaussian_filter(mask.astype(float),s)-.5)*3+.5,0,1)
# wordmark: only the silver letters, the noisy fringe of the source is dropped
ids=[110,116,118,111,119,120,121,117]; M=np.isin(lab,ids); M=nd.binary_fill_holes(M) & (M | (lum>150)); 
al=soft(M); idx=nd.distance_transform_edt(~nd.binary_erosion(M,iterations=2),return_distances=False,return_indices=True)
col=rgb[idx[0],idx[1]]; w=np.dstack([col,al*255])[930:1140,120:1130]
cv2.imwrite(A+'wordmark.png',cv2.resize(w.clip(0,255).astype(np.uint8),None,fx=1.5,fy=1.5,interpolation=cv2.INTER_CUBIC))
# tile: squircle mask + W removed (inpainted); W pieces traced for extrusion
H,W=lab.shape; yy,xx=np.mgrid[0:H,0:W]; X0,X1,Y0,Y1=229,1014,169,902; cx,cy=(X0+X1)/2,(Y0+Y1)/2; n=3.7
se=(np.abs(xx-cx)/((X1-X0)/2))**n+(np.abs(yy-cy)/((Y1-Y0)/2))**n
Wm=np.isin(lab,[18,20,19,45]); hole=(nd.binary_dilation(Wm,iterations=22)*255).astype(np.uint8)
tile=cv2.inpaint(rgb.astype(np.uint8),hole,9,cv2.INPAINT_TELEA); tile=np.where(hole[...,None]>0,cv2.GaussianBlur(tile,(0,0),9),tile)
sq=slice(int(cy-400),int(cy+400)),slice(int(cx-400),int(cx+400))
cv2.imwrite(A+'tile.png',tile[sq]); front=np.dstack([rgb,255*np.clip((1-se)*60+.5,0,1)])[sq].astype(np.uint8); cv2.imwrite(A+'logo-tile.png',front)
idx=nd.distance_transform_edt(~nd.binary_erosion(Wm,iterations=3),return_distances=False,return_indices=True)
cv2.imwrite(A+'w-face.png',rgb[sq])
pieces=[]
for i in [18,20,19,45]:
    m=(soft(nd.binary_dilation(lab==i),1.5)*255).astype(np.uint8); m=cv2.resize(m,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC)
    c=max(cv2.findContours((m>127).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)[0],key=len)[:,0].astype(float)/3
    c=np.stack([nd.gaussian_filter1d(c[:,k],4,mode='wrap') for k in (0,1)],1)
    c=cv2.approxPolyDP(np.float32(c)[:,None],.35,True)[:,0]; pieces.append(((c-[cx,cy])/400*[1,-1]).round(4).tolist())
t=np.linspace(0,2*np.pi,160,endpoint=False); s=lambda v:np.sign(v)*np.abs(v)**(2/n)
json.dump({'w':pieces,'tile':np.stack([s(np.cos(t))*(X1-X0)/800,s(np.sin(t))*(Y1-Y0)/800],1).round(4).tolist()},open(A+'logo.json','w'))

import cv2,numpy as np,glob
from nav import *;from kgeo import R2K
m=cv2.imread('h.png');W=11660;H=m.shape[0];o=np.full((H,W,3),255,np.uint8);o[:,:m.shape[1]]=m
xs=np.arange(9800,W);ys=np.arange(0,1500);gx,gy=np.meshgrid(xs,ys);K=R2K(h2raw(np.stack([gx,gy],-1).astype(float)))
best=np.zeros(gx.shape,bool);out=np.full(gx.shape+(3,),255,np.uint8)
for f,cx,cy,off in (('9ce96128',538800,1132800,400),('310e6eaf',531500,1130800,1140),('e1762187',531500,1130800,400)):
    im=cv2.imread(glob.glob(f'kk/*{f}.jpg')[0]);px=1135+(K[...,0]-cx)/5-off;py=506-(K[...,1]-cy)/5
    a=cv2.remap(im,px.astype(np.float32),py.astype(np.float32),cv2.INTER_LINEAR);ok=(px>25)&(px<(757 if off==400 else 705))&(py>52)&(py<985)&~((py>915)&(px<100)&(off==400));out[ok&~best]=a[ok&~best];best|=ok
s=np.zeros(gx.shape,bool);s[:,xs>=10318]=True;s&=best
q=o[0:1500,9800:W];q[s]=out[s];cv2.imwrite('hx.png',o)
cv2.imwrite('/tmp/e.png',np.hstack([o[250:1150,9850:11650]]))

import cv2,numpy as np,json,glob
ids="55ff8e79 82054aa8 554233b8 88501894 542ad77b a8d9115c ae1d75a1 ffa419a9 88920926 31fd432e 80370a6c 6475c77f c454c98b 69dbaf52 327119d2 5f04dfcc f912b86d 0253e035 07f893ee e08bc97c d1df5669 e5d475e6 0877d570 30316eb7 7d62a13e dd7afdd4 0a0e8fbb 7fe639c6 21153fd5".split()
F=json.load(open('fj.json'));X0,Y1,W,H=504800,1165200,6750,21400  # 1px=2 WCONG
u=2560/1211/2
out=np.zeros((H,W,3),np.uint8);best=np.full((H,W),1e9,np.float32)
for i,(cx,cy) in enumerate(F):
    f=glob.glob(f'/tmp/claude-tool-results/*/*-{ids[i]}.jpg')[0];im=cv2.imread(f);cv2.imwrite(f'j/{i}.jpg',im)
    im[875:,:170]=0
    px,py=(cx-X0)/2,(Y1-cy)/2
    A=np.float32([[u,0,px-605.5*u],[0,u,py-454*u]])
    x0,x1=max(0,int(px-640)),min(W,int(px+640));y0,y1=max(0,int(py-480)),min(H,int(py+480))
    A[0,2]-=x0;A[1,2]-=y0
    a=cv2.warpAffine(im,A,(x1-x0,y1-y0),flags=cv2.INTER_AREA,borderValue=(0,0,0))
    yy,xx=np.mgrid[y0:y1,x0:x1].astype(np.float32);d=np.maximum(abs(xx-px),abs(yy-py)*1.33)+(900 if i==0 else 450 if i==1 else 0);d[a.sum(-1)==0]=1e8
    s=d<best[y0:y1,x0:x1];out[y0:y1,x0:x1][s]=a[s];best[y0:y1,x0:x1][s]=d[s]
np.save('mj.npy',out);cv2.imwrite('mj_s.jpg',cv2.resize(out,None,fx=.1,fy=.1,interpolation=cv2.INTER_AREA))

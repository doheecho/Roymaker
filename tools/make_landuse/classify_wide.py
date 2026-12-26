# 가운데 토지 마스크(landuse_core)를 정답으로 배워 네이버 위성(sat_wide) 전체를 저층 주택가·숲·그 밖으로 나눈다 → img/landuse_seoul.png/json
# 쓰는 법: python3 tools/make_landuse/classify_wide.py (numpy, opencv-python, pillow, scikit-learn)
import os,json,cv2,numpy as np
from sklearn.ensemble import HistGradientBoostingClassifier as H
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../');sc,ox,oz=1.2367,227.09,-302.86
m=json.load(open(R+'img/landuse_core.json'));old=cv2.imread(R+'img/landuse_core.png',0);C=7.609
e=json.load(open(R+'img/editor_naver/index.json'))['layers']['sat'][0]
im=np.array(Image.open(R+'img/editor_naver/'+e['file']).convert('RGB'))[:,:,::-1];print(im.shape)
X0,Z0,X1,Z1=-7700,-4400,3900,6700;S=C/2;W=int((X1-X0)/S);Hh=int((Z1-Z0)/S)
a=sc*e['width']/im.shape[1];b=sc*e['depth']/im.shape[0];px=(X0-(e['minX']*sc+ox))/a;pz=(Z0-(e['minZ']*sc+oz))/b
crop=im[int(pz):int(pz+(Z1-Z0)/b),int(px):int(px+(X1-X0)/a)];g=cv2.resize(crop,(W,Hh),interpolation=cv2.INTER_AREA);print(g.shape,'m/px',a)
f=g.astype(np.float32);hsv=cv2.cvtColor(g,cv2.COLOR_BGR2HSV).astype(np.float32);gray=cv2.cvtColor(g,cv2.COLOR_BGR2GRAY).astype(np.float32)
F=[]
gr=((f[:,:,1]>f[:,:,2]*1.04)&(f[:,:,1]>f[:,:,0]*1.04)).astype(np.float32);dk=(gray<55).astype(np.float32);br=(gray>150).astype(np.float32);hf=np.abs(gray-cv2.GaussianBlur(gray,(0,0),2))
for k in (3,9,21,45):
  for q in (f[:,:,0],f[:,:,1],f[:,:,2],hsv[:,:,1],gr,dk,br,hf): F.append(cv2.blur(q,(k,k)))
  mu=cv2.blur(gray,(k,k));F.append(np.sqrt(np.maximum(cv2.blur(gray*gray,(k,k))-mu*mu,0)))
F=np.stack([x[::2,::2] for x in F],-1);h2,w2=F.shape[:2]
X=X0+(np.arange(w2)+.5)*C;Z=Z0+(np.arange(h2)+.5)*C;XX,ZZ=np.meshgrid(X,Z)
u=np.floor((m['cu'][0]*XX+m['cu'][1]*ZZ+m['cu'][2])/4).astype(int);v=np.floor((m['cv'][0]*XX+m['cv'][1]*ZZ+m['cv'][2])/4).astype(int)
ok=(u>=0)&(v>=0)&(u<1024)&(v<1024);y=np.zeros((h2,w2),int);y[ok]=old[v[ok],u[ok]];y=(y==120)*1+(y==240)*2
rng=np.random.default_rng(1);idx=np.flatnonzero(ok);tr=rng.choice(idx,90000,False);te=rng.choice(idx,30000,False)
FF=F.reshape(-1,F.shape[-1]);c=H(max_iter=180,learning_rate=.12).fit(FF[tr],y.ravel()[tr]);p=c.predict(FF[te]);print('acc',(p==y.ravel()[te]).mean(),[((p==k)&(y.ravel()[te]==k)).sum()/max(1,(y.ravel()[te]==k).sum()) for k in range(3)])
P=c.predict(FF).reshape(h2,w2);
for k in (1,2):
  M=(P==k).astype(np.uint8);M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8));P[(P==k)&(M==0)]=0;P[(P==0)&(M==1)]=k
P[ok]=y[ok];out=np.zeros((h2,w2),np.uint8);out[P==1]=120;out[P==2]=240;
# 예전 칸 격자를 그대로 이어 넓힌 판에 옮기고, 가운데는 원래 마스크를 그대로 붙인다
k=m['cu'][0]/4;off=(int(np.ceil(9050*k-m['cu'][2]/4)),int(np.ceil(4500*k-m['cv'][2]/4)));W=1024+off[0];Hn=1024+off[1]+int(np.ceil(2850*k))
c2,r2=np.meshgrid(np.arange(W)+.5,np.arange(Hn)+.5);x=((c2-off[0])*4-m['cu'][2])/m['cu'][0];z=((r2-off[1])*4-m['cv'][2])/m['cv'][1]
i=np.floor((x-X0)/C).astype(int);j=np.floor((z-Z0)/C).astype(int);q=(i>=0)&(j>=0)&(i<w2)&(j<h2);o=np.zeros((Hn,W),np.uint8);o[q]=out[j[q],i[q]];o[off[1]:off[1]+1024,off[0]:off[0]+1024]=old
cv2.imwrite(R+'img/landuse_seoul.png',o,[cv2.IMWRITE_PNG_COMPRESSION,9])
m2=dict(m);m2['size']=[W,Hn];m2['cu']=[m['cu'][0],m['cu'][1],m['cu'][2]+off[0]*4];m2['cv']=[m['cv'][0],m['cv'][1],m['cv'][2]+off[1]*4]
json.dump(m2,open(R+'img/landuse_seoul.json','w'),ensure_ascii=False,indent=1);print(W,Hn)

# 서울 서쪽(용산 서편~) 땅 그림: 위성사진이 없어 하얀 네이버 지도(글자·선)가 깔려 있던 것을 위성사진 같은 바닥으로 바꿔 그린다.
# 지도 색으로 물·녹지·큰길·시가지를 나누고, 시가지와 숲은 우리 지도 가운데 위성사진 조각을 이어 붙여(퀼팅) 채운다.
# 쓰는 법: python3 paint.py <저장할 폴더>  → 타일 20장(webp) → node put.mjs <폴더> 로 GameMap_ngii_west.glb에 넣는다
import os,sys,json,cv2,numpy as np
from PIL import Image;Image.MAX_IMAGE_PIXELS=None
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../');out=sys.argv[1];os.makedirs(out,exist_ok=True);D=R+'img/editor_naver/'
W,H=1336*4,1352+1352+1368+1352+1368
m=np.array(Image.open(D+'map_west.webp').convert('RGB').resize((W,H),Image.LANCZOS))[:,:,::-1].copy()
med=cv2.medianBlur(m,9);hsv=cv2.cvtColor(med,cv2.COLOR_BGR2HSV);h,s,v=hsv[:,:,0],hsv[:,:,1],hsv[:,:,2]
water=((h>92)&(h<118)&(s>38)&(v>170)).astype(np.uint8);park=((h>34)&(h<88)&(s>16)).astype(np.uint8)
k=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
water=cv2.morphologyEx(cv2.morphologyEx(water,cv2.MORPH_CLOSE,k(15)),cv2.MORPH_OPEN,k(5));park=cv2.morphologyEx(cv2.morphologyEx(park,cv2.MORPH_CLOSE,k(9)),cv2.MORPH_OPEN,k(5))
big=cv2.cvtColor(cv2.resize(cv2.medianBlur(cv2.resize(m,(W//4,H//4),interpolation=cv2.INTER_AREA),11),(W,H)),cv2.COLOR_BGR2HSV) # 산은 아주 옅은 초록
hill=((big[:,:,0]>45)&(big[:,:,0]<100)&(big[:,:,1]>=5)&(big[:,:,2]>215)).astype(np.uint8);hill=cv2.morphologyEx(cv2.morphologyEx(hill,cv2.MORPH_OPEN,k(41)),cv2.MORPH_CLOSE,k(25));park|=hill&(1-water)
def drop(q,n): # 지도 아이콘·글자에서 생긴 작은 얼룩 빼기
    c,l,st,_=cv2.connectedComponentsWithStats(q);keep=st[:,4]>=n;keep[0]=False;return keep[l].astype(np.uint8)
water,park=drop(water,1500),drop(park,900)
raw=cv2.cvtColor(cv2.medianBlur(m,3),cv2.COLOR_BGR2HSV);road=((raw[:,:,0]>8)&(raw[:,:,0]<32)&(raw[:,:,1]>60)&(raw[:,:,2]>190)).astype(np.uint8);road=cv2.morphologyEx(road,cv2.MORPH_CLOSE,k(5))
# 위성 조각 모으기: 가운데 토지 마스크에서 저층 주택가·숲으로만 된 자리
sat=np.array(Image.open(D+'sat_wide.webp').convert('RGB'))[:,:,::-1];e=[x for x in json.load(open(D+'index.json'))['layers']['sat'] if x['file']=='sat_wide.webp'][0];lu=cv2.imread(R+'img/landuse_core.png',0);M=json.load(open(R+'img/landuse_core.json'));sc,ox,oz=1.2367,227.09,-302.86;a=sc*e['width']/sat.shape[1];b=sc*e['depth']/sat.shape[0]
B=72;O=24;rng=np.random.default_rng(3)
def patches(val,n):
    L=[]
    while len(L)<n:
        c,r=rng.integers(40,984,2);bl=lu[r-32:r+32,c-32:c+32]
        x=((c)*4-M['cu'][2])/M['cu'][0];z=((r)*4-M['cv'][2])/M['cv'][1];px=int((x-(e['minX']*sc+ox))/a);pz=int((z-(e['minZ']*sc+oz))/b)
        if (bl==val).mean()<(.8 if val==120 else .95): continue
        p=sat[pz-B//2:pz+B//2,px-B//2:px+B//2]
        if p.shape==(B,B,3): L.append(p.astype(np.float32))
    return L
ramp=np.minimum(1,(np.minimum(np.arange(B),np.arange(B)[::-1])+1)/O).astype(np.float32);w2=np.outer(ramp,ramp)[:,:,None]
def quilt(L,hh,seed):
    S=B-O;g=np.random.default_rng(seed);acc=np.zeros((hh+B,W+B,3),np.float32);ww=np.zeros((hh+B,W+B,1),np.float32)
    for y in range(0,hh,S):
        for x in range(0,W,S):
            p=np.rot90(L[g.integers(len(L))],g.integers(4));acc[y:y+B,x:x+B]+=p*w2;ww[y:y+B,x:x+B]+=w2
    acc/=np.maximum(ww,1e-6);return acc[:hh,:W]
CP,WP=patches(120,60),patches(240,40);del sat
soft=lambda q,n:cv2.GaussianBlur(q.astype(np.float32),(0,0),n)[:,:,None]
y=0;small=[]
for r,hh in enumerate((1352,1352,1368,1352,1368)): # 메모리를 아끼려고 한 줄씩
    img=quilt(CP,hh,r)*.94+8;q=slice(y,y+hh)
    f=soft(road[q],1)*.85;img=img*(1-f)+np.array([92,92,90],np.float32)*f
    f=soft(park[q],2);img=img*(1-f)+quilt(WP,hh,r+9)*f
    f=soft(water[q],1.5);img=img*(1-f)+np.array([52,56,36],np.float32)*f
    img=np.clip(img,0,255).astype(np.uint8)
    for c in range(4): Image.fromarray(img[:,c*1336:(c+1)*1336,::-1]).save(f'{out}/NGII_WEST_{r}_{c}.webp',quality=82,method=4)
    small.append(cv2.resize(img,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA))
    if r==2: cv2.imwrite(out+'/_crop.jpg',np.hstack([m[y+300:y+1000,4500:5300],img[300:1000,4500:5300]]))
    y+=hh
cv2.imwrite(out+'/_all.jpg',np.vstack(small))

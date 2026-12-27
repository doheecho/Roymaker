# 저장소 안 네이버 지도 그림(map_west + map_wide)으로 만든 한강 띠 그림. 좌표는 raw와 1차식
import numpy as np,cv2
from PIL import Image
S,OX,OZ=1.2367,227.09,-302.86;MPP=20207.66196099053/5340;MINX,MINZ=-26619.6829457086,-17263.143044925593;Y0=3300
def h2raw(P): P=np.asarray(P,float);return np.stack([(MINX+P[...,0]*MPP)*S+OX,(MINZ+(P[...,1]+Y0)*MPP)*S+OZ],-1)
def raw2h(P): P=np.asarray(P,float);return np.stack([((P[...,0]-OX)/S-MINX)/MPP,((P[...,1]-OZ)/S-MINZ)/MPP-Y0],-1)
if __name__=='__main__':
    D='/home/claude/roymaker/img/editor_naver/'
    a=np.array(Image.open(D+'map_west.webp').convert('RGB'))[Y0:];b=np.array(Image.open(D+'map_wide.webp').convert('RGB'))[Y0:]
    m=np.hstack([a,b])[...,::-1].copy();cv2.imwrite('h.png',m);print(m.shape,MPP*S)
    from kgeo import ll2raw
    print(raw2h(ll2raw(37.5548,126.8945)),raw2h(ll2raw(37.5225,127.105)))
    cv2.imwrite('/tmp/h_s.jpg',cv2.resize(m[:,3000:],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA))

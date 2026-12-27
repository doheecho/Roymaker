import numpy as np,cv2
def masks(m,st=1000):
    out={}
    for y in range(0,m.shape[0],st):
        for k,v in _masks(np.asarray(m[y:y+st])).items():
            if k not in out: out[k]=np.zeros(m.shape[:2],np.uint8)
            out[k][y:y+st]=v
    return out
def _masks(m):
    h=cv2.cvtColor(m,cv2.COLOR_BGR2HSV);H,S,V=[h[...,i].astype(np.int16) for i in range(3)]
    org=(H>=11)&(H<=21)&(S>=58)&(V>=225)&~((H>=20)&(S>118))
    lab=(H>=8)&(H<=17)&(S>110)&(V>=90)&(V<215)       # 도로 이름 글자
    yel=(H>=22)&(H<=31)&(S>=22)&(V>=236)
    wat=(H>=94)&(H<=104)&(S>=38)&(S<110)&(V>=205)
    grn=(H>=32)&(H<=52)&(S>=16)&(S<75)&(V>=190)
    wht=(S<8)&(V>=246)
    return dict(org=org,lab=lab,yel=yel,wat=wat,grn=grn,wht=wht)

# 카카오 좌표(WCONG) ↔ 게임 raw. 넓은 범위(한강·중랑천)용 다항식
import numpy as np,math,json
R=6378137.0;WX,WY=14140452.565,4516947.625;S,OX,OZ=1.2367,227.09,-302.86
def ll2raw(la,lo):
    wx=math.radians(lo)*R;wy=math.log(math.tan(math.pi/4+math.radians(la)/2))*R
    return (wx-WX)*S+OX,(WY-wy)*S+OZ
import re
_T=np.array(json.load(open('/home/claude/gw/han/grid.json')))
_K=_T[:,:2];_R=np.array([ll2raw(a,b) for a,b in _T[:,2:]])
def _b(P,c,s):
    X=(P[...,0]-c[0])/s;Y=(P[...,1]-c[1])/s
    return np.stack([X**i*Y**j for i in range(5) for j in range(5-i)],-1)
_ck,_cr=(500000,1140000),(0,0)
_F=np.linalg.lstsq(_b(_K,_ck,40000),_R,rcond=None)[0];_B=np.linalg.lstsq(_b(_R,_cr,30000),_K,rcond=None)[0]
def K2R(P): return _b(np.asarray(P,float),_ck,40000)@_F
def R2K(P): return _b(np.asarray(P,float),_cr,30000)@_B
if __name__=='__main__':
    print(abs(K2R(_K)-_R).max(),abs(R2K(_R)-_K).max())
    import sys;sys.path.insert(0,'../cg')
    import cgeo
    P=np.array([[500000,1130000],[495000,1130500],[509000,1131000]]);print(K2R(P)-cgeo.K2R(P))

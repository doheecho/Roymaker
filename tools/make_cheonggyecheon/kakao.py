import math,numpy as np
R=6378137.0;WX,WY=14140452.565,4516947.625;S,OX,OZ=1.2367,227.09,-302.86
PT=[[494900,1130500],[496050,1130400],[497200,1130250],[498350,1130230],[499500,1130380],[500650,1130550],[501800,1130630],[502950,1130630],[504100,1130900],[505250,1131100],[506400,1130750],[507500,1130900],[508600,1131180],[509700,1130850],[510450,1130000],[510750,1129200],[511050,1128400],[511350,1127550],[511580,1126700]]
def k2ll(x,y):   # SDK 격자값에서 구한 식
    X=x-500000;Y=y-1130500
    lat=37.56933991+Y*3.60397933e-6-3.35e-14*X*X*2.59
    lon=127+X*4.5277750e-6*(1+0)+X*Y*2.18e-13
    return lat,lon
def ll2raw(la,lo):
    wx=math.radians(lo)*R;wy=math.log(math.tan(math.pi/4+math.radians(la)/2))*R
    return (wx-WX)*S+OX,(WY-wy)*S+OZ
def k2raw(x,y): return ll2raw(*k2ll(x,y))
# 전체를 1차식+2차항으로 맞춤(빠른 변환·역변환)
_g=[(x,y) for x in np.linspace(493000,513000,21) for y in np.linspace(1125000,1133000,9)]
_r=np.array([k2raw(*q) for q in _g]);_G=np.array(_g)
def _b(P,c): 
    X=(P[...,0]-c[0])/1000;Y=(P[...,1]-c[1])/1000
    return np.stack([np.ones_like(X),X,Y,X*X,X*Y,Y*Y],-1)
CK=(503000,1129000);CR=k2raw(*CK)
FA=np.linalg.lstsq(_b(_G,CK),_r,rcond=None)[0];BA=np.linalg.lstsq(_b(_r,CR),_G,rcond=None)[0]
OFF=np.array([0.,0.])   # 게임 도로와 맞추는 보정(raw)
def K2R(P): return _b(np.asarray(P,float),CK)@FA+OFF
def R2K(P): return _b(np.asarray(P,float)-OFF,CR)@BA
if __name__=='__main__':
    for (x,y),(la,lo) in [((494000,1132000),(37.57474276,126.97283139)),((494000,1125000),(37.54951485,126.97284055)),((506000,1132000),(37.57474276,127.02716861)),((506000,1125000),(37.54951485,127.02715945)),((502000,1129000),(37.56393359,127.0090549))]:
        a=k2ll(x,y);print([(p-q)*111000 for p,q in zip(a,(la,lo))])
    print(np.abs(K2R(_G)-OFF-_r).max(), np.abs(R2K(K2R(_G))-_G).max())

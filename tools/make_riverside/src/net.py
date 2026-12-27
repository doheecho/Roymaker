# 길 그물 만들기: 가운데 선들 → 높이 풀기 → ROAD_SEGMENTS 줄. 중랑천·한강 같이 씀
import numpy as np,json
from shapely.geometry import LineString,Point
from scipy.ndimage import gaussian_filter1d
def cum(P): return np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
def res(P,st=6.0):
    d=cum(P);n=max(2,int(round(d[-1]/st))+1);t=np.linspace(0,d[-1],n);return np.stack([np.interp(t,d,P[:,i]) for i in(0,1)],1)
def sm(P,s):
    if len(P)<6: return P
    s=min(s,len(P)/5);Q=np.stack([gaussian_filter1d(P[:,i],s,mode='nearest') for i in(0,1)],1)
    # 끝점은 그대로 두고 이어지게
    w=np.clip(np.minimum(np.arange(len(P)),np.arange(len(P))[::-1])/(2.5*s),0,1)[:,None];return Q*w+P*(1-w) if len(P)>8 else P
class Road:
    def __init__(s,name,P,w,lanes=None,sw=0,kind=None,one=0,cls='g',extra=None):
        s.name=name;s.P=res(np.asarray(P,float));s.w=w;s.lanes=lanes;s.sw=sw;s.kind=kind;s.one=one;s.cls=cls;s.extra=extra or {};s.nodes=set();s.lo=[];s.fix=[];s.y=None;s.open=[]
    def upd(s): s.d=cum(s.P);s.line=LineString(s.P);s.L=s.d[-1]
    def at(s,t): return np.array([np.interp(t,s.d,s.P[:,i]) for i in(0,1)])
    def proj(s,q): return s.line.project(Point(*q))
    def yat(s,t): return float(np.interp(t,s.d,s.y))
def solve(R,g,slope=.07,smooth=4):
    """g: 바닥 높이(표본마다, 무시할 곳은 -999). R.lo=[(s,h)] 적어도, R.fix=[(s,h)] 꼭"""
    d=R.d;y=np.array(g,float)
    for t,h in R.lo: y=np.maximum(y,h-slope*np.maximum(0,abs(d-t)))
    for t,h in R.fix:
        y=np.where(abs(d-t)<1e-6,h,y);y=np.minimum(y,h+slope*1.6*abs(d-t));y=np.maximum(y,h-slope*1.6*abs(d-t))
    ys=gaussian_filter1d(y,smooth,mode='nearest');w=np.ones(len(d))
    for t,h in R.fix: w=np.minimum(w,np.clip(abs(d-t)/40,0,1))
    y=ys*w+y*(1-w);R.y=y
def bez(R,s0,s1):
    """구간을 2차 곡선 하나로. 조절점 = 가운데 점이 맞도록"""
    a,b,m=R.at(s0),R.at(s1),R.at((s0+s1)/2);c=2*m-(a+b)/2
    return a,b,(c if np.hypot(*(m-(a+b)/2))>.35 else None)
def cuts(R,forced,step):
    F=sorted(set(round(float(t),2) for t in forced if 0<t<R.L));F=[0.]+[t for t in F]+[R.L];out=[0.]
    for a,b in zip(F[:-1],F[1:]):
        if b-a<1: continue
        # 굽은 정도에 맞춰 나눔
        i0,i1=np.searchsorted(R.d,[a,b]);T=np.diff(R.P[i0:i1+1],axis=0) if i1-i0>1 else np.array([[1.,0]])
        an=np.unwrap(np.arctan2(T[:,1],T[:,0]));turn=np.abs(np.diff(an)).sum() if len(an)>1 else 0
        n=max(1,int(np.ceil((b-a)/step)),int(np.ceil(turn/.42)));out+=[a+(b-a)*k/n for k in range(1,n+1)]
    return out
r1=lambda v:float(round(v,1))
def fmt(o):
    s=[]
    for k,v in o.items():
        if v is None or v is False or (k in('sidewalk','oneway') and v==0): continue
        if isinstance(v,(list,tuple,np.ndarray)): v='['+', '.join(f'{r1(q):g}' for q in v)+']'
        elif isinstance(v,bool): v='true'
        elif isinstance(v,str): v=json.dumps(v,ensure_ascii=False)
        else: v=f'{r1(v):g}'
        s.append(f'{k}: {v}')
    return '{ '+', '.join(s)+' }'

# 중랑천 묶음을 브이월드 자리로 옮기는 이동장. ../../map_data.js 를 읽어 새 도로 줄을 만든다(한 번만 쓴다 — README)
import re,json,os,sys,math,collections
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
H=os.path.dirname(os.path.abspath(__file__));R=os.path.join(H,'../..');SH=np.array([-2.,-23.])
def m_(x,z): return 1. if z<0 else min(1.,max(0.,(x-2640)/220))
def sh(p): return np.asarray(p,float)+SH*m_(p[0],p[1])
SRC=os.environ.get('SRC',os.path.join(R,'map_data.js'));L=open(SRC,encoding='utf8').read().split('\n');i0=next(i for i,l in enumerate(L) if l.startswith('export const ROAD_SEGMENTS'));i1=next(i for i in range(i0,len(L)) if L[i].startswith('];'))
num=r'(-?[\d.]+)';pt=lambda k,l:(lambda q:(float(q[1]),float(q[2])) if q else None)(re.search(rf'\b{k}: \[{num}, {num}\]',l))
J={tuple(q) for q in json.load(open(os.path.join(H,'../make_riverside/placed_j.json')))}
S={}
for i in range(i0+1,i1):
    l=L[i];a=pt('a',l)
    if a is None: continue
    S[i]=dict(a=a,b=pt('b',l),c=pt('curve',l),na=pt('nodeA',l),nb=pt('nodeB',l),w=float(re.search(r'width: ([\d.]+)',l)[1]),ex='"expressway"' in l,ramp='ramp: true' in l,l=l,bike='"bike"' in l or '"walk"' in l)
    S[i]['j']=S[i]['a']+S[i]['b'] in J and ('서울숲]' not in l)
def bz(a,b,c,t): return [(1-t)**2*a[k]+2*t*(1-t)*c[k]+t*t*b[k] if c else a[k]+t*(b[k]-a[k]) for k in(0,1)]
def chain(st,pred):
    at=collections.defaultdict(list)
    for i,s in S.items():
        if s['ex'] and not s['ramp'] and pred(s): at[s['a']].append((i,0));at[s['b']].append((i,1))
    cur=st;o=[];used=set()
    while True:
        c=[q for q in at[cur] if q[0] not in used]
        if not c: return o
        i,e=c[0];used.add(i);o.append((i,e));cur=S[i]['a'] if e else S[i]['b']
CH={'W':chain((920.4,1858.4),lambda s:16<=s['w']<=20),'E':chain((939.6,1881.6),lambda s:s['w']>=16)}
OFF=json.load(open(os.path.join(H,'offsets.json')));D={};NEW={};PATH={}
r1=lambda v:float(f'{round(float(v),1):g}')
for k,C in CH.items():
    P=[];nd=[]
    for i,e in C:
        s=S[i];a,b=(s['b'],s['a']) if e else (s['a'],s['b']);n=12 if s['c'] else 4;nd.append(len(P));P+=[bz(a,b,s['c'],q/n) for q in range(n)]
    nd.append(len(P));P.append(list(b));P=np.array([sh(p) for p in P]);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    t=np.arange(0,d[-1],4.);Q=np.stack([np.interp(t,d,P[:,j]) for j in(0,1)],1);a=Q[np.maximum(0,np.arange(len(Q))-5)];b=Q[np.minimum(len(Q)-1,np.arange(len(Q))+5)];T=b-a;T/=np.hypot(*T.T)[:,None];N=np.stack([-T[:,1],T[:,0]],1)
    O=np.array(OFF[k],float);f=PchipInterpolator(O[:,0],O[:,1],extrapolate=False);o=np.nan_to_num(f(t));X=Q+N*o[:,None]
    for it,extra in enumerate(OFF.get(k+'+',[])):                # 다시 재서 더한 보정: [[길이, 벗어난 값]…] 새 선 기준
        e_=np.array(extra,float);dd=np.r_[0,np.cumsum(np.hypot(*np.diff(X,axis=0).T))];tt=np.arange(0,dd[-1],4.);Y=np.stack([np.interp(tt,dd,X[:,j]) for j in(0,1)],1);a=Y[np.maximum(0,np.arange(len(Y))-5)];b=Y[np.minimum(len(Y)-1,np.arange(len(Y))+5)];T=b-a;T/=np.hypot(*T.T)[:,None];oo=np.nan_to_num(PchipInterpolator(e_[:,0],e_[:,1],extrapolate=False)(tt));X=np.stack([np.interp(dd,tt,(Y+np.stack([-T[:,1],T[:,0]],1)*oo[:,None])[:,j]) for j in(0,1)],1)
    G=np.stack([gaussian_filter1d(X[:,j],7,mode='nearest') for j in(0,1)],1);w=np.clip(np.minimum(np.arange(len(X)),len(X)-1-np.arange(len(X)))/18,0,1)[:,None];G=gaussian_filter1d(G,1,axis=0)*w+X*(1-w);PATH[k]=G
    at=lambda s:np.array([np.interp(s,t,G[:,j]) for j in(0,1)])
    ns=[d[q] for q in nd]
    for (i,e),s0,s1,q0,q1 in zip(C,ns[:-1],ns[1:],nd[:-1],nd[1:]):
        s=S[i];A,B=(s['b'],s['a']) if e else (s['a'],s['b'])
        for old,ss in((A,s0),(B,s1)): D.setdefault(old,at(ss)-np.array(old))
        def rec(u,v,dep=0):
            a_,b_,m=at(u),at(v),at((u+v)/2);c=2*m-(a_+b_)/2;tq=np.linspace(0,1,9);g=np.array([bz(a_,b_,list(c),q) for q in tq]);er=max(min(np.hypot(*(g[j]-at(u+(v-u)*x)) ) for x in np.linspace(max(0,tq[j]-.06),min(1,tq[j]+.06),9)) for j in range(1,8))
            if er>.6 and v-u>36 and dep<4: return rec(u,(u+v)/2,dep+1)+rec((u+v)/2,v,dep+1)
            return [(u,v,a_,b_,c if np.hypot(*(m-(a_+b_)/2))>.3 else None)]
        NEW[i]=(e,[(( u-s0)/(s1-s0),(v-s0)/(s1-s0),a_,b_,c) for u,v,a_,b_,c in rec(s0,s1)])
# 이름 있는 네거리(왕십리로·광나루로·성동교)
JN=(2730.1,552.5);SET={JN:(1.9,-37.5),(2728.7,522.3):(0,-25),(2726.7,492.4):(-1,-31.4),(2719.8,420.7):(0,-3),(2717.6,396.9):(0,0),(2738.4,550.4):(1.9,-37.5),(2730.0,549.3):(1.9,-37.5),(2738.6,548.8):(1.9,-37.5),(2774.2,527.5):(0,-23),(2805.4,552.9):(-1,-27)}
HW={i for C in CH.values() for i,_ in C}
# ── 나머지 길 ──
free={i for i,s in S.items() if i not in HW and s['j'] and not s['bike']};hw=set(D)
# 간선도로 마디에 붙은 옛 램프(성수대교 북단)
ch=True
ends=lambda s:[(s['na'] or s['a']),(s['nb'] or s['b'])]
while ch:
    ch=False;nodes={p for i in free for p in ends(S[i])}|hw
    for i,s in S.items():
        if i in free or i in HW or not s['ex'] or '서울숲]' in s['l'] or s['j']: continue
        if s['ramp'] and any(p in nodes for p in ends(s)): free.add(i);ch=True
fixed=set()
for i,s in S.items():
    if i in free or i in HW or s['bike']: continue
    for p in(s['a'],s['b']): fixed.add(p)
nn=sorted({p for i in free for p in ends(S[i])});ix={p:k for k,p in enumerate(nn)};n=len(nn);A=np.zeros((n,n));B=np.zeros((n,2))
LAM=1/110.**2
for i in free:
    s=S[i];p,q=ends(s);l=max(4,math.dist(p,q));a,b=ix[p],ix[q];A[a,a]+=1/l;A[b,b]+=1/l;A[a,b]-=1/l;A[b,a]-=1/l
    for v in(p,q):
        k=ix[v]
        if s['j'] and not s['ex']: A[k,k]+=LAM*l/2;B[k]+=LAM*l/2*SH*m_(*v)
        elif not s['j']: A[k,k]+=LAM*l/2
        else: A[k,k]+=LAM*l/80;B[k]+=LAM*l/80*SH*m_(*v)
FX=[]
for p,k in ix.items():
    v=None
    if p in SET: v=np.array(SET[p],float)
    elif p in D: v=D[p]
    elif p in fixed: v=np.zeros(2);FX.append(p)
    if v is not None: A[k]=0;A[k,k]=1;B[k]=v
U=np.linalg.solve(A,B)
for p,k in ix.items(): D.setdefault(p,U[k])
for p,v in SET.items(): D[p]=np.array(v,float)
# 고정점이지만 옮긴 네거리에 닿는 도시 길은 함께 끝을 옮긴다
if __name__=='__main__':
    print({k:(len(v),len(PATH[k])*4) for k,v in CH.items()},'램프·다리',len(free),'고정점',len(FX)); print('많이 옮긴 램프 마디',sorted(((round(float(np.hypot(*D[p])),1),p) for p in nn),reverse=True)[:12]);print('고정',FX)
    print('토막 늘어남',sum(len(v[1]) for v in NEW.values())-len(NEW))

import json,numpy as np,sys,collections,re
from scipy.spatial import cKDTree
Z=np.load('/home/claude/w/osmr.npz'); P,U,A,used,MP,MU,MA=(Z[k] for k in('P','U','A','used','MP','MU','MA'))
# 목표: 왕복 한 줄(가운데 선) / 일방 따로
CP=np.vstack([P[~used],MP]); CU=np.vstack([U[~used],MU]); CA=np.vstack([A[~used],MA]); TC=cKDTree(CP); TO=cKDTree(P)
def samp(r,st=8):
    a,b=np.array(r['a'],float),np.array(r['b'],float); c=np.array(r['curve'],float) if r.get('curve') else (a+b)/2; n=max(1,int(round(np.hypot(*(b-a))/st))); t=np.linspace(0,1,n+1)[:,None]; Q=a*(1-t)**2+c*2*t*(1-t)+b*t*t; d=np.diff(Q,axis=0); l=np.hypot(*d.T)[:,None]+1e-9; return (Q[1:]+Q[:-1])/2,d/l
def load(md):
    S=[];V=[];I=[]
    for i,r in enumerate(md['ROAD_SEGMENTS']):
        if r.get('kind') in ('bike','walk','palace') or r['width']<8 or r.get('bore') or r.get('townGate'): continue
        p,u=samp(r); S.append(p);V.append(u);I.append(np.repeat([[r['width'],bool(r.get('oneway')),bool(r.get('ramp')),i]],len(p),0))
    return np.vstack(S),np.vstack(V),np.vstack(I)
def reg(S,V,I,R=60,cap=14.,maxn=300,seed=0):
    if len(S)>maxn: k=np.random.default_rng(seed).choice(len(S),maxn,False); S,V,I=S[k],V[k],I[k]
    pr=[]
    for s,v,w in zip(S,V,I):
        T,pp,uu,aa=(TO,P,U,A) if w[1] else (TC,CP,CU,CA); j=np.array(T.query_ball_point(s,R*1.45),int)
        if len(j): j=j[(abs(uu[j]@v)>.94)&((aa[j,0]==1)|(w[0]<19))]
        pr.append((pp[j]-s,uu[j]) if len(j) else (np.zeros((0,2)),np.zeros((0,2))))
    k=np.concatenate([np.full(len(d),i) for i,(d,u) in enumerate(pr)]) if pr else []; D=np.vstack([d for d,_ in pr]);W=np.vstack([u for _,u in pr])
    if len(D)<5: return None
    n=len(pr)
    def cost(t):
        e=D-t; al=abs((e*W).sum(1)); pe=abs(-e[:,0]*W[:,1]+e[:,1]*W[:,0]); ok=(al<6)&(pe<cap); b=np.full(n,cap); np.minimum.at(b,k[ok],pe[ok]); return b.mean()
    g=np.arange(-R,R+.1,6); S_=[(cost(np.array((a,b))),a,b) for a in g for b in g]; best=min(S_)
    for s in (3,1.5,.7):
        c,x,z=best; best=min([best]+[(cost(np.array((x+a*s,z+b*s))),x+a*s,z+b*s) for a in range(-2,3) for b in range(-2,3)])
    alt=min(c for c,a,b in S_ if np.hypot(a-best[1],b-best[2])>20); H=np.einsum('i,ij->j',np.ones(len(V)),abs(V))/len(V)
    return dict(t=(round(float(best[1]),1),round(float(best[2]),1)),c0=round(float(cost(np.zeros(2))),1),c1=round(float(best[0]),1),alt=round(float(alt),1),n=n,ew=round(float(H[0]),2),ns=round(float(H[1]),2))
if __name__=='__main__':
    md=json.load(open('/home/claude/md.json')); S,V,I=load(md)
    Z={'서울숲':(2450,1450,900),'광화문':(-6500,-3000,900),'응봉네단지':(950,450,350),'옥수동':(-1450,2250,450),'서숲푸':(-150,1550,350),'월드컵':(-17500,-2400,900),'강동':(14900,3050,700),'어린이대공원':(8000,800,900),'한남':(-2000,3050,450),'중랑천':(3000,-3000,900),'중랑천북':(5000,-9000,1200),
       '신금호':(-500,-50,350),'파크힐스':(-100,50,350),'행당':(700,-400,350),'행당한진':(500,-350,300),'벽산':(300,250,300),'금호초':(-550,300,250),'청계벽산':(1000,-2450,350),'왕십리':(1700,-1100,500),'텐즈힐':(300,-2450,350),'센트라스':(300,-2000,350),'하이베르':(-200,-1300,350),'DDP':(-1950,-2150,400),'청구':(-1050,-1000,400),'장충':(-2700,-350,500),'용산역':(-8100,4300,700),'용산길':(-7400,3800,500),'이촌':(-7000,5550,400),'서빙고':(-4750,6050,500),'한남역':(-2200,4400,500),'삼각지':(-6800,3200,600),'효창':(-8700,1850,600),'세운':(-3950,-1900,500),'국립극장':(-3250,300,600),'평창':(-7050,-9200,700),'청량리':(3200,-4450,600),'불암산':(7900,-17350,900),'워커힐':(11900,-300,900),'한양도성':(-2350,-4700,800)}
    for k,(x,z,r) in Z.items():
        q=(abs(S-[x,z])<r).all(1); print(k,int(q.sum()),reg(S[q],V[q],I[q]) if q.sum()>8 else None)

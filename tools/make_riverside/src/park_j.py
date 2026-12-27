# 산책로(자전거길 + 보행로)·운동장·물가 → riverside 자료(중랑천)
import pickle,json,numpy as np
from trace import *;from net import *;from shapely.geometry import Point,Polygon,LineString;from shapely import affinity;from shapely.ops import unary_union;import shapely.ops
D=pickle.load(open('net_j.pkl','rb'));BANK,W,Cw,Cn,L,S0,S1=[D[k] for k in('BANK','W','Cw','Cw_n','L','S0','S1')]
pp=pickle.load(open('paths_j.pkl','rb'));z=np.load('sec_j.npz');P,N=z['P'],z['N']
BIKE=[];WALK=[];EDGE=[];COURT=[];FB=[]
SZ=dict(basket=(44,24),futsal=(58,30),soccer=(86,46),tennis=(37,19),track=(150,46),gate=(40,24),skate=(60,30))
import shapely
land=BANK.buffer(-1);B25=BANK.buffer(-2.5);B18=BANK.buffer(-1.8);inner=BANK.buffer(-6.5);inb=inner.boundary
for g_ in(land,B25,B18,inner,W): shapely.prepare(g_)
cin=lambda g,Q:shapely.contains_xy(g,np.asarray(Q)[:,0],np.asarray(Q)[:,1])
for side in 'LR':
    Q=px2raw(P+N*pp[side][:,None])[S0:S1+1];Q=sm(res(Q,8),4)
    s=-1 if side=='L' else 1
    T=np.gradient(Q,axis=0);T/=np.hypot(*T.T)[:,None];nr=np.stack([-T[:,1],T[:,0]],1)
    # 땅쪽 방향
    j=np.array([np.hypot(*(Cw-q).T).argmin() for q in Q]);out=np.sign(((Q-Cw[j])*nr).sum(1))[:,None]*nr
    # 둔치 안으로 밀어 넣기: 가장자리에서 6 raw 이상
    Q2=Q.copy()
    for i in np.nonzero(~cin(inner,Q))[0]:
        if 1:
            q=Q[i];lb=inb.intersection(Point(*q).buffer(17))
            if lb.is_empty: continue
            c=shapely.ops.nearest_points(lb,Point(*q))[0]
            if np.hypot(c.x-q[0],c.y-q[1])<16: Q2[i]=[c.x,c.y]
    Q=sm(Q2,3);on=cin(B25,Q);wet=cin(W,Q)
    # 이어진 토막
    for g in np.split(np.arange(len(Q)),np.nonzero(np.diff(on.astype(int)))[0]+1):
        if on[g[0]] and len(g)>6:
            q=Q[g];wk=q+out[g]*5.6;wk_ok=cin(B18,wk);
            alt=q-out[g]*5.6
            wk=np.where(wk_ok[:,None],wk,np.where(cin(B18,alt)[:,None],alt,q));wk=sm(wk,2)
            BIKE.append(q);WALK.append(wk)
        elif not on[g[0]] and wet[g].any() and 2<len(g)<45 and g[0]>0 and g[-1]<len(Q)-1:
            FB.append(Q[g[0]-1:g[-1]+2])   # 지류를 건너는 작은 다리
print('자전거길',len(BIKE),sum(cum(b)[-1] for b in BIKE)/1.561,'m 작은다리',[round(cum(f)[-1]) for f in FB])
bk=unary_union([LineString(b).buffer(9) for b in BIKE])
deck=unary_union([R.line.buffer(R.w/2+2) for k,R in D['RD'].items()]);shapely.prepare(bk);shapely.prepare(deck)
M=[(6,585,470,'tennis',2),(6,665,280,'track',1),(6,715,190,'skate',1),(6,815,290,'basket',2),(6,760,60,'skate',1),(7,500,770,'basket',1),(7,480,830,'skate',1),(7,620,465,'tennis',3),(7,635,800,'basket',1),(7,660,390,'futsal',1),(8,735,660,'skate',1),(8,712,425,'basket',1),(8,720,520,'basket',2),(8,590,640,'soccer',1),(9,395,210,'track',1),(9,485,340,'skate',1),(9,685,400,'futsal',1),(10,515,350,'skate',1),(10,560,430,'basket',1),(10,620,520,'basket',2),(10,550,655,'basket',1),(10,755,715,'soccer',1),(10,645,800,'futsal',1),(11,465,310,'basket',1),(11,500,430,'futsal',1),(12,480,600,'gate',1),(13,565,315,'futsal',1),(13,580,440,'basket',2),(13,610,610,'track',1),(13,680,200,'skate',1),(13,697,290,'basket',1),(13,712,390,'basket',1),(13,738,525,'basket',1),(13,750,690,'soccer',1),(14,607,230,'basket',1),(17,430,330,'basket',1),(19,570,380,'gate',3),(19,720,560,'gate',2),(20,665,700,'basket',1),(20,590,600,'gate',2),(20,740,520,'skate',1),(21,600,215,'basket',2),(21,600,300,'futsal',1),(21,680,650,'gate',1),(22,700,600,'basket',1),(24,695,510,'basket',1),(24,560,560,'gate',1),(26,640,300,'gate',1),(27,960,600,'gate',1),(28,840,360,'basket',1),(4,600,430,'soccer',1),(4,500,600,'gate',2),(4,820,360,'basket',1),(3,900,540,'gate',2)]
used=[]
for i,x,y,t,cn in M:
    q=px2raw([f(i,x,y)])[0];j=int(np.hypot(*(Cw-q).T).argmin());tv=np.array([Cn[j][1],-Cn[j][0]]);done=0
    for k in range(cn):
        w,d=SZ[t];ok=False
        for sc in(1,.85,.72):
            for ds in(0,12,-12,24,-24,40,-40,60,-60,85,-85,120,-120):
                for du in(0,5,-5,10,-10,16,-16,23,-23,32,-32,42,-42):
                    c=q+tv*(ds+k*(w+4))+Cn[j]*du;W2,D2=w*sc,d*sc
                    ang=np.arctan2(tv[1],tv[0]);u=np.array([np.cos(ang),np.sin(ang)]);v=np.array([-u[1],u[0]])
                    pg=Polygon([c+u*a*W2/2+v*b*D2/2 for a,b in((1,1),(1,-1),(-1,-1),(-1,1))])
                    if land.contains(pg) and not pg.intersects(bk) and not pg.intersects(deck) and all(not pg.intersects(o) for o in used):
                        ok=True;break
                if ok: break
            if ok: break
        if ok: used.append(pg.buffer(2));COURT.append([r1(c[0]),r1(c[1]),r1(W2),r1(D2),round(float(ang),3),t]);done+=1
print('운동장',len(COURT),'/',sum(m[-1] for m in M))
for U in(D['A_'],D['B_']): EDGE.append(U[S0:S1+1:2])
pickle.dump(dict(BIKE=BIKE,WALK=WALK,EDGE=EDGE,COURT=COURT,FB=FB,used=used),open('park_j.pkl','wb'))
# 자전거길·작은 다리를 도로 자료로
new=[]
for q in BIKE:
    R=Road('bike',q,5);R.upd();cs=cuts(R,[],150)
    for s0,s1 in zip(cs[:-1],cs[1:]):
        a,b,c=bez(R,s0,s1);o=dict(a=a,b=b,width=5)
        if c is not None: o['curve']=c
        o['kind']='bike';o['bikeStyle']='bike';new.append(fmt(o))
for q in FB:
    j=int(np.hypot(*(Cw-q[len(q)//2]).T).argmin());h=round(float(L[j])+1.25,2);n=max(1,int(cum(q)[-1]//110));R=Road('fb',q,8);R.upd();cs=cuts(R,[],110)
    for s0,s1 in zip(cs[:-1],cs[1:]):
        a,b,c=bez(R,s0,s1);o=dict(a=a,b=b,width=8)
        if c is not None: o['curve']=c
        o['kind']='walk';o['bridge']=True;new.append(fmt(o)[:-2]+f', elevA: 1, elevB: 1, deckA: {h}, deckB: {h} }}')
json.dump(new,open('out_bike_j.json','w'),ensure_ascii=False);print('자전거 줄',len(new))

fl=lambda Q:[r1(v) for q in Q for v in q]
def thin(Q,e=.35):
    from vec import rdp
    return rdp(np.asarray(Q),e)
WL=[]
for b,w in zip(BIKE,WALK):
    w=np.asarray(w);T=w[min(5,len(w)-1)]-w[0];j=len(w)//2;t=w[min(j+1,len(w)-1)]-w[j-1];n_=np.array([-t[1],t[0]]);c=Cw[int(np.hypot(*(Cw-w[j]).T).argmin())]
    WL.append(dict(p=fl(thin(w)),w=3.2,s=1 if n_@(w[j]-c)>0 else -1))
lv=lambda q:float(L[int(np.hypot(*(Cw-q).T).argmin())])+1.09
PEDS=[]
for w in WALK:
    q=res(np.asarray(w),40)
    for i in range(0,len(q)-1,20):
        g=q[i:i+21]
        if len(g)>4: PEDS.append(dict(p=[v for c in g for v in(r1(c[0]),r1(c[1]),round(lv(c),2))],w=1.6))
json.dump(dict(WALKS=WL,EDGES=[fl(thin(e,.8)) for e in EDGE],COURTS=COURT,LOTS=[],PEDS=PEDS),open('out_park_j.json','w'),ensure_ascii=False)

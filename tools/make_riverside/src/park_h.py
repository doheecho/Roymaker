# 한강공원: 자전거길·보행로·주차장·운동장·물가
import pickle,json,numpy as np,shapely
from net import *;from nav import h2raw,raw2h;import roads_h as RH;from side_h import SIDE
from shapely.geometry import Polygon,LineString,Point;from shapely.ops import unary_union,linemerge,nearest_points
from scipy.ndimage import median_filter;from scipy.spatial import cKDTree
D=pickle.load(open('net_h.pkl','rb'));RD=D['RD'];K=unary_union([D['K0'],D['KE']]);W=unary_union([D['W0'],D['WE']]);G=json.load(open('g2.json'));old=G['roads']
K=K.buffer(1).buffer(-1);land=K.buffer(-2);land7=K.buffer(-6)
sl=K.boundary.difference(W.buffer(4)).buffer(14);land=land.difference(sl);land7=land7.difference(sl.buffer(1.5))
for g_ in(K,land,land7,W): shapely.prepare(g_)
cin=lambda g,q:shapely.contains_xy(g,np.asarray(q)[:,0],np.asarray(q)[:,1])
HV=np.concatenate([np.array(r['p']).reshape(-1,3) for r in G['riv'] if r['n']=='한강']+[np.array([[x,-3900,-53.9] for x in range(15700,21900,200)])]);from scipy.spatial import cKDTree;HT=cKDTree(HV[:,:2])
Lv=lambda q:float(min(HV[HT.query(q)[1],2],-53.5))
ob=[LineString([o['a'],o['b']]) for i,o in enumerate(old) if i not in D['RM'] and o.get('kind') in('bike','walk')];OB=unary_union(ob).buffer(45);shapely.prepare(OB)
gst=Polygon([(-3700,5300),(2400,2400),(2400,3200),(-3300,6400)])
roads=unary_union([R.line.buffer(R.w/2+R.sw+2,cap_style=2) for k,R in RD.items()]+[LineString(r['Pc']).buffer(8) for r in D['ND']]+[LineString([o['a'],o['b']]).buffer(o['width']/2+4) for i,o in enumerate(old) if i not in D['RM']])
nd=unary_union([LineString(r['Pc']).buffer(7) for r in D['ND']]);shapely.prepare(roads)
# 기준선: 강 쪽 줄. 여의도는 섬 북쪽 둘레길
def seq(k,rev): p=RD[k].P;return p[::-1] if rev else p
yd=np.vstack([sm(res(h2raw(np.array(SIDE['여의서로'][3][4:]))),4),sm(res(h2raw(np.array(SIDE['여의동로'][3]))),4)])
REF=[('N',seq('NE1',0),1),('N',seq('NE2',0),1),('N',seq('N3',0),1),('S',seq('SW',1),-1),('S',yd,-1)]
BIKE=[];WALK=[]
for side,P,sg in REF:
    P=res(P,8);P=sm(P,10);n=nrm_=np.gradient(P,axis=0);n/=np.hypot(*n.T)[:,None];n=np.stack([-n[:,1],n[:,0]],1)*sg
    o=np.arange(0,460,4.);XY=P[:,None]+n[:,None]*o[None,:,None];ik=shapely.contains_xy(K,XY[...,0],XY[...,1]);iw=shapely.contains_xy(W,XY[...,0],XY[...,1])
    b0=np.full(len(P),np.nan);b1=b0.copy()
    for i in range(len(P)):
        j=np.nonzero(ik[i])[0]
        if not len(j) or o[j[0]]>150: continue
        e=j[0]
        while e+1<len(o) and (ik[i,e+1] or (e+3<len(o) and ik[i,e+1:e+4].any())): e+=1
        if o[e]-o[j[0]]<20: continue
        b0[i],b1[i]=o[j[0]],o[e]
    ok=~np.isnan(b0)
    if not ok.any(): continue
    I=np.arange(len(P));b0=np.interp(I,I[ok],b0[ok]);b1=np.interp(I,I[ok],b1[ok]);wd=b1-b0
    t=np.clip(b0+wd*.42,b0+22,np.maximum(b1-12,b0+22));t=np.minimum(t,b0+110);t=median_filter(t,15);t=gaussian_filter1d(t,8)
    Q=P+n*t[:,None];Q=sm(res(Q,8),5);good=cin(land7,Q)&~cin(OB,Q)&~shapely.contains_xy(gst,Q[:,0],Q[:,1])
    # 둔치 밖으로 조금 나간 점은 안으로 당긴다
    inb=land7.boundary
    for i in np.nonzero(~good)[0]:
        q=Point(*Q[i])
        if OB.contains(q) or gst.contains(q) or land7.distance(q)>22: continue
        c=nearest_points(land7,q)[0];Q[i]=[c.x,c.y];good[i]=True
    Q=sm(Q,4);good&=cin(land,Q);wet=cin(W,Q)
    idx=np.nonzero(np.diff(good.astype(int)))[0]+1
    for g in np.split(np.arange(len(Q)),idx):
        if good[g[0]] and len(g)>8:
            q=Q[g];tt=np.gradient(q,axis=0);tt/=np.hypot(*tt.T)[:,None];nn=np.stack([-tt[:,1],tt[:,0]],1)*sg
            a=q+nn*5.6;b=q-nn*5.6;w=np.where(cin(land,a)[:,None],a,np.where(cin(land,b)[:,None],b,q));BIKE.append(q);WALK.append((sm(w,2),-sg))
print('자전거길',len(BIKE),round(sum(cum(b)[-1] for b in BIKE)/1.561),'m')
bk=unary_union([LineString(b).buffer(9) for b in BIKE]);shapely.prepare(bk)
SZ=dict(basket=(44,24),futsal=(58,30),soccer=(110,62),tennis=(37,19),track=(170,54),gate=(52,32),skate=(60,30),lot=(96,34))
used=[];COURT=[];LOTS=[];LR=[]
bar=unary_union([roads,bk])
shapely.prepare(bar)
UT=[]
def place(q,ang,t,rng=260,sc_=(1,.85,.7)):
    w,d=SZ[t];u=np.array([np.cos(ang),np.sin(ang)]);v=np.array([-u[1],u[0]])
    C=sorted(((ds,du) for ds in range(-rng,rng+1,14) for du in range(-150,151,7)),key=lambda x:np.hypot(*x))
    for sc in sc_:
        W2,D2=w*sc,d*sc
        for ds,du in C:
            c=q+u*ds+v*du
            if not shapely.contains_xy(land,c[0],c[1]): continue
            pg=Polygon([c+u*a*W2/2+v*b*D2/2 for a,b in((1,1),(1,-1),(-1,-1),(-1,1))])
            if land.contains(pg) and not pg.intersects(bar) and all(not pg.intersects(o) for o in UT if abs(o.centroid.x-c[0])<260): return c,W2,D2,pg
    return None
allb=np.vstack(BIKE);bt=cKDTree(allb);dirs=np.vstack([np.gradient(b,axis=0) for b in BIKE])
def angat(q): j=bt.query(q)[1];return float(np.arctan2(dirs[j][1],dirs[j][0]))
# 나들목마다 주차장
for r in D['ND']:
    if gst.contains(Point(*r['a'])): continue
    A=angat(r['a']);s=place(r['a'],A,'lot',200)
    if s:
        c,w,d,pg=s;UT.append(pg.buffer(4));LOTS.append([r1(c[0]),r1(c[1]),r1(w),r1(d),round(A,3)])
        e=nearest_points(pg,Point(*r['a']))[0];l=LineString([r['a'],(c+ (np.array([e.x,e.y])-c)*.8)]);LR.append(l)
bar=unary_union([bar]+[l.buffer(6) for l in LR]);shapely.prepare(bar)
miss=[]
for nm,x,y,nl,cs_ in RH.PARK:
    q=h2raw(np.array([x,y],float));A=angat(q)
    if K.distance(Point(*q))>150: miss.append(nm);continue
    near=sum(1 for l in LOTS if np.hypot(l[0]-q[0],l[1]-q[1])<420)
    for t in ['lot']*max(0,nl-near)+cs_.split():
        s=place(q,A,t)
        if not s: miss.append(nm+t);continue
        c,w,d,pg=s;UT.append(pg.buffer(4))
        (LOTS.append([r1(c[0]),r1(c[1]),r1(w),r1(d),round(A,3)]) if t=='lot' else COURT.append([r1(c[0]),r1(c[1]),r1(w),r1(d),round(A,3),t]))
print('주차장',len(LOTS),'운동장',len(COURT),'못 넣음',miss)
sh=W.boundary.intersection(K.buffer(2.5));sh=linemerge([g for g in (sh.geoms if hasattr(sh,'geoms') else [sh]) if g.geom_type=='LineString']);EDGE=[np.array(g.simplify(.8).coords) for g in (sh.geoms if hasattr(sh,'geoms') else [sh]) if g.length>60]
new=[]
for q in BIKE:
    R=Road('bike',q,5);R.upd();cs=cuts(R,[],220)
    for s0,s1 in zip(cs[:-1],cs[1:]):
        a,b,c=bez(R,s0,s1);o=dict(a=a,b=b,width=5)
        if c is not None: o['curve']=c
        o['kind']='bike';o['bikeStyle']='bike';new.append(fmt(o))
for l in LR:
    c=np.array(l.coords);new.append(fmt(dict(a=c[0],b=c[1],width=8,lanes=2)))
json.dump(new,open('out_bike_h.json','w'),ensure_ascii=False)
from vec import rdp
fl=lambda Q:[r1(v) for q in Q for v in q]
WL=[dict(p=fl(rdp(np.asarray(w),.35)),w=3.2,s=s) for w,s in WALK];PEDS=[]
for w,_ in WALK:
    q=res(np.asarray(w),40)
    for i in range(0,len(q)-1,20):
        g=q[i:i+21]
        if len(g)>4: PEDS.append(dict(p=[v for c in g for v in(r1(c[0]),r1(c[1]),round(Lv(c)+1.09,2))],w=1.6))
DRV=[dict(p=fl(np.array(l.coords)),w=8) for l in LR]+[dict(p=fl(np.array([r['Pc'][-1],r['b']] if r['side']=='Y' else [r['Pc'][0],r['p']+r['n']*(r['edge']+2)])),w=8) for r in D['ND']]
json.dump(dict(WALKS=WL,EDGES=[fl(e) for e in EDGE],COURTS=COURT,LOTS=LOTS,PEDS=PEDS,DRIVES=DRV),open('out_park_h.json','w'),ensure_ascii=False);print('자전거 줄',len(new),'물가',len(EDGE))
pickle.dump(dict(BIKE=BIKE,WALK=WALK,COURT=COURT,LOTS=LOTS,EDGE=EDGE,LR=LR),open('park_h.pkl','wb'))

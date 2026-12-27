#!/usr/bin/env python3
"""종로·청계천로·건너는 길 — map_data.js의 ROAD_SEGMENTS 줄을 고친다(여러 번 돌려도 된다).
옛 줄은 DROP(좌표)로 찾아 지우고, 새 줄은 '// [청계천]' 표시를 달아 넣는다. 맵에디터로 저장해 표시가 사라졌으면
out_roads.json(지난번에 넣은 좌표)으로 찾아 지운 뒤 다시 넣는다."""
import json,re,sys,os,math
import numpy as np
from layout import *
from kakao import PT,K2R
MD='../../map_data.js'
u2=1.05698
A=lambda n,x,y:K2R([PT[n][0]+(x-605.5)*u2,PT[n][1]-(y-454)*u2])
L3=lambda c,x,y:K2R([c+(x-605.5)*2.114,1130500-(y-454)*2.114])
src=open(MD,encoding='utf8').read().split('\n')
i0=next(i for i,l in enumerate(src) if 'export const ROAD_SEGMENTS' in l);i1=next(i for i in range(i0,len(src)) if src[i].startswith('];'))
key=lambda a,b:tuple(round(v,1) for v in (*a,*b))
def parse(l):
    m=re.search(r'a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]',l)
    return tuple(round(float(v),1) for v in m.groups()) if m else None
prev=set()
if os.path.exists('out_roads.json'): prev={tuple(k) for k in json.load(open('out_roads.json'))['keys']}
first=not prev
OUT=[]
r1=lambda p:[round(float(p[0]),1),round(float(p[1]),1)]
def road(a,b,w,sw,curve=None,**k):
    a,b=r1(a),r1(b)
    if math.hypot(a[0]-b[0],a[1]-b[1])<1: return
    OUT.append((a,b,w,sw,r1(curve) if curve is not None else None,k))
# ── 청계천로 가운데선 ──
SW=5.6
def wid(side,S):
    if side=='N': return 8.6 if S<880 else 12
    return 8.6 if S<880 else 16 if S<3390 else 14
def cu(side,S):
    q=at(S);w=q['W'+side];v=np.interp(S,[860,900],[wid(side,0),wid(side,1000)]) if S<1000 else np.interp(S,[3370,3410],[wid(side,1000),wid(side,4000)])
    return sg[side]*(w+SW+v/2)
def cp(side,S): return np.array(pt(S,cu(side,S)))
def ctan(side,S): d=cp(side,S+4)-cp(side,S-4);return d/np.hypot(*d)
def isect(p,d,q,e):
    M_=np.array([d,-e]).T
    if abs(np.linalg.det(M_))<.03: return None
    t=np.linalg.solve(M_,q-p);return p+d*t[0] if t[0]>0 and t[1]<0 else None
def chain(side,S0,S1,P0=None,P1=None,step=75,**k): # S0→S1 곡선 도로(가운데 매끈)
    m=max(1,round((S1-S0)/step));g=[S0+(S1-S0)*i/m for i in range(m+1)]
    pts=[cp(side,S) for S in g]
    if P0 is not None: pts[0]=np.array(P0)
    if P1 is not None: pts[-1]=np.array(P1)
    for i in range(m):
        c=None
        a0,b0=pts[i],pts[i+1];mid=cp(side,(g[i]+g[i+1])/2)
        c_=2*mid-(a0+b0)/2;dev=np.linalg.norm(c_-(a0+b0)/2)
        if dev>1.2 and dev<14: c=c_
        road(a0,b0,wid(side,(g[i]+g[i+1])/2),SW,c,bikeLane='R' if side=='N' else 'L',**k)
# ── 남북 길이 청계천로와 만나는 점 ──
def cross(side,line): # 꺾은선 line과 가운데선의 만나는 점, s
    P=np.array([cp(side,S) for S in np.arange(0,5400,4)]);best=None
    for (p,q) in zip(line,line[1:]):
        p,q=np.array(p,float),np.array(q,float);d=q-p
        e=P[1:]-P[:-1];den=d[0]*e[:,1]-d[1]*e[:,0];w=P[:-1]-p
        with np.errstate(all='ignore'): t=(w[:,0]*e[:,1]-w[:,1]*e[:,0])/den;v=(w[:,0]*d[1]-w[:,1]*d[0])/den
        for i in np.where((t>=-1e-6)&(t<=1+1e-6)&(v>=0)&(v<=1))[0]: best=(r1(p+d*t[i]),float(i*4+4*v[i]))
    return best
# ── 종로 · 을지로 다시 나누기 ──
JR=[(-6313.9,-2699.4),(-6290.6,-2699.6),(-5692.4,-2704.4),(-5044.7,-2709.6),(-4014.6,-2778.5),(-3082.4,-2849.4),(-2273.3,-2872.7)]
EJ=[(-6229.1,-1980.9),(-5060,-2004.9),(-4362.4,-2040.8),(-3600.2,-2086.2),(-3026.5,-2131.9)]
def online(chain_,line): # 꺾은선끼리 만나는 점
    for a_,b_ in zip(chain_,chain_[1:]):
        for j,(p,q) in enumerate(zip(line,line[1:])):
            a1,b1,p1,q1=[np.array(v,float) for v in(a_,b_,p,q)];M_=np.array([b1-a1,-(q1-p1)]).T
            if abs(np.linalg.det(M_))<1e-6: continue
            t,v=np.linalg.solve(M_,p1-a1)
            if -1e-6<=t<=1+1e-6 and (-1.5 if j==0 else -.02)<=v<=(2.5 if j==len(line)-2 else 1.02): return r1(a1+(b1-a1)*t)
def split(line,nodes): # 선 위 점들을 끼워 넣는다
    out=[];
    for a_,b_ in zip(line,line[1:]):
        a1,b1=np.array(a_,float),np.array(b_,float);d=b1-a1;l=np.hypot(*d);on=[]
        for q in nodes:
            v=np.array(q)-a1;t=v@d/l/l
            if 0.0005<t<.9995 and abs(v[0]*d[1]-v[1]*d[0])/l<.6: on.append((t,q))
        out.append(list(a_));out+=[list(q) for t,q in sorted(on)]
    return out+[list(line[-1])]
# 남북 길(북→남): 이름, 다리 s, 꺾은선, 폭, 보도, 속성
NS=[
 ('무교로',140,[L3(495700,478,338),A(0,1104,470),A(0,1103,545),L3(495700,484,600),L3(495700,487,740),L3(495700,474,893)],14,5,dict(lanes=3,oneway=-1)),
 ('남대문로',448,[(-5692.4,-2704.4),L3(495700,848,470),A(1,741,480),L3(495700,835,700),L3(495700,830,890)],36,8,dict(lanes=8)),
 ('장통',710,[A(2,274,10),A(2,272,420),A(2,250,515),A(2,292,575),A(2,285,700),L3(495700,1143,880)],9,3,dict(lanes=2)),
 ('삼일대로',892,[L3(498100,221,336),A(2,683,470),A(2,680,600),L3(498100,190,868)],38,7,dict(lanes=8)),
 ('관수',1308,[L3(498100,684,312),A(3,572,380),A(3,584,520),L3(498100,733,838)],14,5,dict(lanes=3,oneway=-1)),
 ('배오개로',1804,[L3(500500,133,270),A(4,645,380),A(4,656,520),L3(500500,176,805)],16,5,dict(lanes=4,oneway=1)),
 ('동호로',2174,[(-3082.4,-2849.4),(-3063.3,-2642.7),(-3059.4,-2588.3),(-3026.5,-2131.9)],26,8,dict(lanes=6)),
 ('버들',2584,[A(6,306,150),A(6,308,440),A(6,288,545)],10,3,dict(lanes=2,oneway=1)),
 ('장충단로',2852,[(-2094.9,-2908.7),(-2032.0,-2780.0),(-2011.9,-2670.5),(-2010,-2617.6),(-2004.2,-2461.6)],36,8,dict(lanes=8)),
 ('다산로',3398,[(-1189.9,-3213.6),(-1152.7,-2684.4),(-1150,-2623.6),(-1142.5,-2340)],30,8,dict(lanes=8)),
 ('영도교',3708,[A(8,655,325),A(8,745,440)],14,5,dict(lanes=2)),
 ('난계로',4120,[(-125.1,-3206.2),(-119.1,-2935.7),(-117.4,-2884.8)],25,8,dict(lanes=6)),
 ('비우당',4424,[(356.3,-2915.9),(338.7,-2864.9),(310.7,-2783.5),(299.1,-2722.9)],15,6,dict(lanes=2)),
 ('무학로',4768,[(887.9,-3374.9),(844.2,-2696.7),(838.9,-2613.2),(835.7,-2564.3)],20,8,dict(lanes=6)),
]
DROP=set() # 지울 옛 도로(좌표)
def drop(ids_):
    for l in ids_.strip().split('\n'): DROP.add(tuple(float(v) for v in l.split()))
drop("""-3026.5 -2131.9 -3059.4 -2588.3
-3063.3 -2642.7 -3082.4 -2849.4
-3059.4 -2588.3 -3063.3 -2642.7
-2430.2 -2595.3 -3059.4 -2588.3
-2414 -2649.5 -3063.3 -2642.7
-2262.1 -2663 -2414 -2649.5
-2011.9 -2670.5 -2094.9 -2908.7
-2011.9 -2670.5 -1608.8 -2674
-2011.9 -2670.5 -2262.1 -2663
-2010 -2617.6 -1389.2 -2618.6
-2010 -2617.6 -2011.9 -2670.5
-2010 -2617.6 -2430.2 -2595.3
-2004.2 -2461.6 -2010 -2617.6
-1608.8 -2674 -1152.7 -2684.4
-1389.2 -2618.6 -1150 -2623.6
-1150 -2623.6 -913.1 -2708.6
-1150 -2623.6 -1152.7 -2684.4
-1150 -2623.6 -1142.5 -2340
-1152.7 -2684.4 -903.4 -2789.6
-1152.7 -2684.4 -1189.9 -3213.6
-913.1 -2708.6 -708.7 -2843.7
-903.4 -2789.6 -745.1 -2896.7
-745.1 -2896.7 -654.9 -2961
-708.7 -2843.7 -745.1 -2896.7
-708.7 -2843.7 -646.4 -2884.9
-646.4 -2884.9 -293.2 -2985.9
-654.9 -2961 -315.8 -3061.5
-315.8 -3061.5 -117.6 -3023
-293.2 -2985.9 -119.1 -2935.7
-117.6 -3023 338.7 -2864.9
-119.1 -2935.7 -125.1 -3206.2
-117.4 -2884.8 -119.1 -2935.7
338.7 -2864.9 657.8 -2754.4
338.7 -2864.9 356.3 -2915.9
310.7 -2783.5 -119.1 -2935.7
310.7 -2783.5 338.7 -2864.9
299.1 -2722.9 310.7 -2783.5
657.8 -2754.4 844.2 -2696.7
667.1 -2657.3 646.1 -2604
667.1 -2657.3 310.7 -2783.5
687.3 -2650.1 667.1 -2657.3
844.2 -2696.7 887.9 -3374.9
839.9 -2629.4 844.2 -2696.7
838.9 -2613.2 839.9 -2629.4
838.9 -2613.2 687.3 -2650.1
835.7 -2564.3 838.9 -2613.2
975.3 -2611.3 838.9 -2613.2
1140.7 -2671.1 1146 -2657.9
1271.4 -2765.8 1423.4 -2904.9
1271.4 -2765.8 975.3 -2611.3
1423.4 -2904.9 1633.7 -3010.9
1633.7 -3010.9 1713.8 -3027.1
1713.8 -3027.1 1894.2 -2930
1897 -2993.9 1972.7 -4714.4
-3900 -2150 -3950 -3050
-6497 -2697.9 -6498.3 -1925.9
-2273.3 -2872.7 -3082.4 -2849.4
-3082.4 -2849.4 -4014.6 -2778.5
-4014.6 -2778.5 -5044.7 -2709.6
-5044.7 -2709.6 -5692.4 -2704.4
-5692.4 -2704.4 -6290.6 -2699.6
-6290.6 -2699.6 -6313.9 -2699.4
-6229.1 -1980.9 -5060 -2004.9
-5060 -2004.9 -4362.4 -2040.8
-4362.4 -2040.8 -3600.2 -2086.2
-3600.2 -2086.2 -3026.5 -2131.9""")
if first: # 이미 넣은 걸 지울 땐 필요 없다
    have={parse(l) for l in src[i0:i1]};miss=[d for d in DROP if d not in have]
    if miss: print('못 찾은 옛 도로',miss)
BRG=[];nodesN,nodesS=[],[];jn,en=[],[]
GAPB=SW-1.2   # 다리 상판은 돌벽보다 이만큼 땅 쪽까지
for name,S,line,w,sw,k in NS:
    line=[r1(p) for p in line]
    if name in('무교로','남대문로','장통','삼일대로','관수','배오개로','동호로','버들'):
        q=online(JR,line);line[0]=q;jn.append(q)
    if name in('무교로','남대문로','장통','삼일대로','관수','배오개로'):
        q=online(EJ,line);line[-1]=q;en.append(q)
    n_,sN=cross('N',line);s_,sS=cross('S',line)
    nodesN.append((sN,n_,name));nodesS.append((sS,s_,name))
    # 다리 끝점: 북·남 돌벽에서 땅 쪽으로 GAPB
    v=np.array(s_,float)-np.array(n_,float);l=np.hypot(*v);v/=l
    dN=SW+wid('N',sN)/2-GAPB;dS=SW+wid('S',sS)/2-GAPB
    bN=np.array(n_)+v*dN;bS=np.array(s_)-v*dS
    qN,qS=at(sN),at(sS)
    top=[p for p in line if proj(p)[1]<cu('N',proj(p)[0])-3] if name!='영도교' else []
    bot=[p for p in line if proj(p)[1]>cu('S',proj(p)[0])+3] if name not in('영도교','버들') else []
    pts=top+[n_]
    for a_,b_ in zip(pts,pts[1:]): road(a_,b_,w,sw,**k)
    road(n_,bN,w,sw,**k);road(bN,bS,w,sw,bridge=True,deckA=round(float(qN['GN']),1),deckB=round(float(qS['GS']),1),noPier=True,noWall='LR',**k);road(bS,s_,w,sw,**k)
    pts=[s_]+bot
    for a_,b_ in zip(pts,pts[1:]): road(a_,b_,w,sw,**k)
    BRG.append(dict(n=name,s=(sN+sS)/2,a=r1(bN),b=r1(bS),w=w,sw=sw,ya=round(float(qN['GN']),2),yb=round(float(qS['GS']),2)))
# 수표로(남쪽만) — 수표교는 걷는 다리
sp=[A(2,1078,560),A(2,1085,690),A(2,1096,890),L3(498100,436,858)];sp[-1]=online(EJ,[r1(p) for p in sp]);s_,sS=cross('S',[A(2,1078,500)]+sp[:2]);nodesS.append((sS,s_,'수표로'));en.append(sp[-1])
pts=[s_]+[r1(p) for p in sp[1:]]
for a_,b_ in zip(pts,pts[1:]): road(a_,b_,9,3,lanes=2,oneway=1)
# 버들다리 남쪽은 길 끝에서 멈추지 않게 평화시장 옆길로 둔다
# 세종대로 쪽
SJ=[(-6497,-2697.9),(-6498.3,-1925.9)]
wn=A(0,690,424);wn[0]=-6497;ws=A(0,693,524);ws[0]=-6497.2
P=split(SJ,[]);seg=[SJ[0],r1(wn),r1(ws),SJ[1]]
for a_,b_ in zip(seg,seg[1:]): road(a_,b_,50,20)
nN=sorted(nodesN);nS=sorted(nodesS)
road(r1(wn),cp('N',20),8.6,SW,lanes=2,oneway=-1);chain('N',20,nN[0][0],None,nN[0][1],lanes=2,oneway=-1)
road(r1(ws),cp('S',20),8.6,SW,lanes=2,oneway=1);chain('S',20,nS[0][0],None,nS[0][1],lanes=2,oneway=1)
ln=lambda side,S:2 if S<880 else 2 if side=='N' else 3
for sd,ND,o in(('N',nN,-1),('S',nS,1)):
    for (s0,p0,_),(s1,p1,_) in zip(ND,ND[1:]): 
        if s0<870<s1: chain(sd,s0,s1,p0,p1,lanes=2,oneway=o)
        else: chain(sd,s0,s1,p0,p1,lanes=ln(sd,(s0+s1)/2),oneway=o)
# 동쪽 끝: 남쪽은 옛 천변길로, 북쪽은 고산자로까지
chain('S',nS[-1][0],5230,nS[-1][1],None,lanes=3,oneway=1);f1=A(12,30,428);f2=A(12,190,402);f3=[1894.2,-2930]
road(cp('S',5230),f1,14,SW,bikeLane='L',lanes=3,oneway=1);road(f1,f2,14,SW,A(12,110,405),bikeLane='L',lanes=3,oneway=1);road(f2,f3,14,SW,A(12,300,405),lanes=3,oneway=1)
gN_=A(12,400,205);gx=[1897,-2993.9];gy=[1972.7,-4714.4];t=(gN_[1]-gx[1])/(gy[1]-gx[1]);gn=r1([gx[0]+(gy[0]-gx[0])*t,gN_[1]])
chain('N',nN[-1][0],5290,nN[-1][1],None,lanes=2,oneway=-1);e0=A(11,760,140);e1=A(12,60,262);e2=A(12,250,215)
road(cp('N',5290),e1,12,SW,bikeLane='R',lanes=2,oneway=-1);road(e1,gn,12,SW,e2,lanes=2,oneway=-1)
# 고산자교
qq=at(5526);d=np.array(gy)-np.array(gx);d=d/np.hypot(*d);g=lambda zz:[gx[0]+(zz-gx[1])*d[0]/d[1],zz]
zS=C[ix(5526)][1]+qq['b']+7;zN=C[ix(5526)][1]-qq['a']-34
hS=dem(ix(5526),qq['b']+7);hN=dem(ix(5526),-(qq['a']+34))
road(gx,g(zS),28,8,lanes=6);road(g(zS),g(zN),28,8,lanes=6,bridge=True,deckA=round(float(hS),1),deckB=round(float(hN),1));road(g(zN),gn,28,8,lanes=6);road(gn,gy,25,15,lanes=6)
# 청계벽산 단지 입구 — 옮긴 천변길에 다시 붙인다
tg,_=cross('S',[(1146,-2657.9),(1138.1,-2623.7),(1131,-2593)]) if False else cross('S',[(1149,-2670.9),(1138.1,-2623.7)])
OUT.append((tg,[1138.1,-2623.7],11,0,None,dict(townGate=True)))
# 종로·을지로
n1810=online(JR,[(-3950,-3050),(-3900,-2150)]);jn.append(n1810);road(n1810,(-3950,-3050),32,5,lanes=6)
for a_,b_ in zip(J:=split(JR,jn),J[1:]): road(a_,b_,36,8,lanes=8)
for a_,b_ in zip(E_:=split(EJ,en),E_[1:]): road(a_,b_,24,8,lanes=6)
def line(r):
    a_,b_,w,sw,c,k=r;f=lambda p:f'[{p[0]:g}, {p[1]:g}]'
    t=f"  {{ a: {f(a_)}, b: {f(b_)}, width: {w:g}"+(f", curve: {f(c)}" if c else '')+(f", sidewalk: {sw:g}" if sw else '')
    for q,v in k.items(): t+=f", {q}: "+('true' if v is True else 'false' if v is False else f'"{v}"' if isinstance(v,str) else f'{v:g}')
    return t+' }, // [청계천]'
new=[line(r) for r in OUT]
if __name__=='__main__':
    json.dump(BRG,open('out_bridges.json','w'),ensure_ascii=False);json.dump(dict(keys=[key(r[0],r[1]) for r in OUT],nodesN=nN,nodesS=nS,roads=[dict(a=r[0],b=r[1],w=r[2],sw=r[3],c=r[4],**r[5]) for r in OUT]),open('out_roads.json','w'),ensure_ascii=False)
    keep=[l for l in src[i0+1:i1] if not('[청계천]' in l or parse(l) in DROP or parse(l) in prev)]
    print('지운 줄',i1-i0-1-len(keep),'새 줄',len(new))
    if '--dry' not in sys.argv:
        open(MD,'w',encoding='utf8').write('\n'.join(src[:i0+1]+keep+new+src[i1:]))

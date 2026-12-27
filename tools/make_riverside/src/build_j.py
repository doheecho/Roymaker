# 중랑천: 단면·길 → 물/둔치/길터 조각 + ROAD_SEGMENTS 줄 + 공원 자료
import json,pickle,sys
from trace import *;from net import *;from dem import ground;import roads_j as RJ
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union
import shapely
from scipy.spatial import cKDTree
G=json.load(open('g0.json'));old=G['roads']
z=np.load('sec_j.npz');P,N,a,b,gl,gr=[z[k].copy() for k in('P','N','a','b','gl','gr')]
n=len(P);I=np.arange(n)
# 도심 쪽 산비탈 풀밭은 둔치에서 뺀다(카카오맵 둔치 폭)
cap=np.full(n,400.);cap[:110]=75;cap[110:240]=70
gl=np.minimum(gl,cap)
S0,S1=146,n-1    # 성동교 동쪽 ~ 서울시계
C=lambda u,i=slice(None):px2raw(P[i]+N[i]*np.asarray(u)[:,None])
Cw=px2raw(P);A_,B_=C(a),C(b);GL,GR=C(a-np.maximum(gl,6)),C(b+np.maximum(gr,6))
# 물 높이: 옛 강 자료 → 하류로 갈수록 낮게
V=np.concatenate([np.array(r['p']).reshape(-1,3) for r in G['riv'] if r['n'] in('중랑천','한강')])
t=cKDTree(V[:,:2]);D1,j1=t.query(A_);D2,j2=t.query(B_);ok=(np.minimum(D1,D2)<70)&(I>300)&(I<1880)
Lv=np.where(D1<D2,V[j1,2],V[j2,2]);X=[0,S0]+list(I[ok]);Y=[-56.2,-56.0]+list(Lv[ok]);
Y=np.minimum.accumulate(np.array(Y)[::-1])[::-1] if 0 else np.maximum.accumulate(Y)
L=np.interp(I,X,Y);L[I>1880]=np.interp(I[I>1880],[1880,n],[L[1880],L[1880]+2.4]);L=gaussian_filter1d(L,14,mode='nearest')
tr=cKDTree(Cw)
def st(q): d,j=tr.query(np.asarray(q,float));return j
# ── 길 ──
M=pickle.load(open('main_j.pkl','rb'));Q=pickle.load(open('roads_j.pkl','rb'));RD={}
def add(nm,P_,w,**k): RD[nm]=Road(nm,P_,w,**k);return RD[nm]
for k in 'ABN':
    p=res(px2raw(M[k][::3]),6);p=sm(p,8 if k!='N' else 16);add(k,p,16 if k!='N' else 30,lanes=3 if k!='N' else 6,kind='expressway',one=1 if k!='N' else 0,cls='e')
# 두 줄이 한 띠로 붙어 그려진 곳: 바깥쪽 줄을 밀어 떼어 놓는다
Ra,Rb=RD['A'],RD['B'];TA=LineString(Ra.P)
for it in range(3):
    p=Rb.P;T=np.gradient(p,axis=0);T/=np.hypot(*T.T)[:,None];nr=np.stack([-T[:,1],T[:,0]],1)   # B 진행 오른쪽(바깥)
    dd=np.array([TA.distance(Point(*q)) for q in p]);sel=(p[:,0]>2700)&(st(p)<345)
    push=gaussian_filter1d(np.where(sel,np.clip(19.5-dd,0,20),0),5);Rb.P=res(p+nr*push[:,None],6)
Rb.P=sm(Rb.P,5)
# 성동교 옆 옛 동부간선 끝에 잇기
def blend(R,q,end):
    p=R.P if end=='a' else R.P[::-1];k=int(np.hypot(*(p-q).T).argmin())
    k+=np.argmax(cum(p[k:])>0);p=p[k:];d=cum(p);w=1-np.clip(d/420,0,1);w=w*w*(3-2*w);p=p+(np.array(q)-p[0])*w[:,None];R.P=res(p if end=='a' else p[::-1],6)
blend(Rb,[2602.0,452.9],'a');blend(Ra,[2598.0,423.1],'b')
for k,(w,W,l,sw,ms) in RJ.SIDE.items(): add(k,sm(res(px2raw(Q[k][::2] if len(Q[k])>30 else Q[k])),7),W,lanes=l,sw=sw,cls='s')
add('북부간선',sm(res(px2raw(Q['북부간선'][::2])),8),30,lanes=6,kind='expressway',cls='k')
for k in RJ.RAMP: add(k,sm(res(px2raw(Q[k][::2])),3),8,lanes=1,kind='expressway',one=1,cls='r')
for k in RJ.FOOT: add(k,px2raw(Q[k]),7 if k=='살곶이다리' else 5,kind='walk',cls='f')
def ext(R,pts,end):
    pts=np.array(pts,float);R.P=res(np.vstack([R.P,pts]) if end=='b' else np.vstack([pts[::-1],R.P]),6);R.P=sm(R.P,4)
def snap(R,q,end):  # 끝을 옛 마디로
    p=R.P if end=='b' else R.P[::-1];d=cum(p);w=np.clip(1-(d[-1]-d)/200,0,1);p=p+(np.array(q)-p[-1])*(w*w*(3-2*w))[:,None];R.P=p if end=='b' else p[::-1]
E_=RD
snap(E_['광나루로서'],[1672.5,1141.2],'a')
ext(E_['성동교'],[(2350,-750)],'a');ext(E_['성동교'],[(2900,1250),(3600,1780)],'b')
ext(E_['광나루로'],[(5000,1150),(5680,1280)],'b');ext(E_['동일로'],[(5680,1280)],'a');ext(E_['동일로'],[(7537,-5546),(7380,-6150)],'b')
snap(E_['군자교'],[5550,-1350],'a');ext(E_['군자교'],[(7600,-420)],'b')
ext(E_['장평교'],[(5850,-3050)],'a');ext(E_['장안교'],[(6120,-4620)],'a');ext(E_['장안교'],[(8950,-4820)],'b')
ext(E_['겸재교'],[(5750,-5850)],'a')
ext(E_['중랑교'],[(5150,-6720)],'a');ext(E_['중랑교'],[(7150,-7300)],'b')
ext(E_['이화교'],[(5958,-8256),(5480,-8300)],'a');ext(E_['이화교'],[(7450,-8600)],'b')
snap(E_['월릉교'],[5680,-10520],'a');ext(E_['월릉교'],[(6950,-10850)],'b') if 0 else snap(E_['월릉교'],E_['월릉교'].P[-1],'b')
ext(E_['한내교'],[(5050,-12750)],'a');ext(E_['월계1교'],[(4250,-12450)],'a');ext(E_['월계1교'],[(6050,-13850)],'b') if 0 else None
ext(E_['녹천교'],[(3080,-17180)],'a') if 0 else None
snap(E_['녹천교'],E_['녹천교'].P[0],'a');ext(E_['녹천교'],[(5450,-15450)],'b')
ext(E_['창동교'],[(3080,-17180)],'a');ext(E_['창동교'],[(4920,-17750)],'b')
ext(E_['상계교'],[(2701.1,-18409.6)],'a');ext(E_['상계교'],[(4480,-19050)],'b')
ext(E_['노원교'],[(3180,-21550)],'a');snap(E_['노원교'],[4180,-21550],'b')
ext(E_['상도교'],[(3180,-21550)],'a');ext(E_['창포원로'],[(2900,-20650)],'a');ext(E_['마들로'],[(3950,-14200)],'b')
ext(E_['북부간선'],[(5750,-10520)],'a') if 0 else None
LINK_=[('l1',[(5700,-7220)],'장안벚꽃로',28),('l2',[(3220,-18350)],'상계교',24),('l3',[(7232,-11044),(6950,-10850)],None,28)]
SK=['광나루로서','광나루로','동일로','장안벚꽃로','마들로','창포원로','가람길남','가람교']   # 나란한 길
X_=[k for k in RJ.SIDE if k not in SK]                                              # 건너는 길
for R in RD.values(): R.upd()
# 옛 마디(남는 길)와 이어지는 새 길 위의 점
RM=set([1821,1822,1831,1832,1835,1836,1845,1846,1856,1920]+list(range(1857,1862))+[1894,1906,1907,1913,1914,1921,1922,1946,1947,1955,2063,2064,2069]+list(range(2074,2096)))
def cross(R,S):
    if R.line.distance(S.line)>1e-6: return []
    g=R.line.intersection(S.line);return [(q.x,q.y) for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Point']
# 평면 교차 마디
J=[]
sk=[RD[k] for k in SK]+[RD[k] for k in X_]
for i,R in enumerate(sk):
    for S in sk[i+1:]:
        pts=cross(R,S)
        for e in(0,R.L):    # 끝이 상대 길 옆에 붙어 끝나는 곳
            q=R.at(e)
            if S.line.distance(Point(*q))<30 and not any(np.hypot(q[0]-c[0],q[1]-c[1])<90 for c in pts): pts.append(tuple(S.at(S.proj(q))))
        for e in(0,S.L):
            q=S.at(e)
            if R.line.distance(Point(*q))<30 and not any(np.hypot(q[0]-c[0],q[1]-c[1])<90 for c in pts): pts.append(tuple(R.at(R.proj(q))))
        for c in pts:
            c=(r1(c[0]),r1(c[1]));J.append((R.name,S.name,c))
            for U in(R,S):
                k=U.proj(c);i0=int(np.abs(U.d-k).argmin())
                U.P[i0]=c;U.nodes.add(c)
for R in RD.values(): R.upd()
# ── 높이 ──
base=lambda p:L[st(p)]+2.75
inU=lambda p,m:(lambda j:(((p-Cw[j])*(Cw_n[j])).sum(1)))(st(p))
Cw_n=C(np.ones(n))-Cw;Cw_n/=np.hypot(*Cw_n.T)[:,None];Ua=((A_-Cw)*Cw_n).sum(1);Ub=((B_-Cw)*Cw_n).sum(1)
def over(R,m=16):    # 물·물가 산책로 위를 지나는 표본
    j=st(R.P);u=((R.P-Cw[j])*Cw_n[j]).sum(1);return (u>Ua[j]-m)&(u<Ub[j]+m)
for k in 'ABN':
    R=RD[k];y=base(R.P);o=over(R);R.lo=[(R.d[i],L[st(R.P[i:i+1])[0]]+8.4) for i in np.nonzero(o)[0][::3]]
    if k=='A': R.fix=[(R.L,-44.)]
    if k=='B': R.fix=[(0,-44.)]
    solve(R,y,.055,5);print(k,'강 위',o.sum()*6)
RD['A'].fix=[];RD['N'].y[0]=RD['B'].y[-1]
Rn=RD['N'];w_=np.clip(Rn.d/60,0,1);Rn.y=Rn.y*w_+RD['B'].y[-1]*(1-w_)
def regionbank(R):   # 이 길 표본이 둔치·물 안인가(넉넉히)
    j=st(R.P);u=((R.P-Cw[j])*Cw_n[j]).sum(1)
    o=np.zeros(len(R.P),bool)
    lo=((GL-Cw)*Cw_n).sum(1);hi=((GR-Cw)*Cw_n).sum(1)
    for k in 'ABN':
        d=np.array([RD[k].line.distance(Point(*q)) for q in R.P]);o|=d<RD[k].w/2+9
    return o|((u>lo[j]-4)&(u<hi[j]+4))
def gsolve(R,clear=7.2,slope=.075):
    g=ground(R.P);bk=regionbank(R)
    if bk.any():
        i=np.nonzero(~bk)[0]
        if len(i): g=np.where(bk,np.interp(R.d,R.d[i],g[i]) if len(i)>1 else g[i][0],g)
    for k in 'ABN':
        for c in cross(R,RD[k]): R.lo.append((R.proj(c),RD[k].yat(RD[k].proj(c))+clear))
    for i in np.nonzero(over(R))[0][::4]: R.lo.append((R.d[i],L[st(R.P[i:i+1])[0]]+8.4))
    R.g=ground(R.P);R.bk=bk;solve(R,g,slope,3)
for k in X_+['가람교']:
    gsolve(RD[k],slope=.09)
for k in SK:
    if k!='가람교': R=RD[k];R.g=ground(R.P);R.y=R.g.copy();R.bk=regionbank(R)&False
R=RD['북부간선'];R.lo=[]
for c in cross(R,RD['월릉교']): R.lo.append((R.proj(c),RD['월릉교'].yat(RD['월릉교'].proj(c))+8))
gsolve(R,clear=11);
for i in(0,-1): pass
for m_,s_,c in J:
    for nm in(m_,s_):
        R=RD[nm];k=R.proj(c);dy=R.yat(k)-float(ground(np.array([c]))[0])
        if dy>.8: print('높은 교차',m_,s_,nm,c,round(dy,1))
for a_,b_ in (('마들로','월계1교'),('가람길남','가람교')):
    for m_,s_,c in J:
        if (m_,s_)==(a_,b_): R=RD[a_];h=RD[b_].yat(RD[b_].proj(c));R.fix=[(R.proj(c),h)];R.lo=[(R.proj(c),h)];solve(R,R.g,.05,3)
# 램프: 두 길 사이를 잇는다
for k,(w,s,e) in RJ.RAMP.items():
    R=RD[k];h=[]
    for end,nm in((0,s),(1,e)):
        q=R.P[0 if end==0 else -1]
        if nm=='땅':
            h.append(float(ground(q[None])[0])+.2);continue
        S=RD[nm];p=S.proj(q);p=np.clip(p,3,S.L-3)
        c=S.at(p);c=(r1(c[0]),r1(c[1]));i0=int(np.abs(S.d-p).argmin());S.P[i0]=c;S.nodes.add(c);S.d=cum(S.P);S.line=LineString(S.P);S.L=S.d[-1]
        S.open.append((c,k));h.append(S.yat(S.proj(c)))
        pp=R.P if end==1 else R.P[::-1];d=cum(pp);wt=np.clip(1-(d[-1]-d)/70,0,1);pp=pp+(np.array(c)-pp[-1])*(wt*wt*(3-2*wt))[:,None];R.P=pp if end==1 else pp[::-1]
    R.upd();y=np.interp(R.d,[0,R.L],h);R.fix=[(0,h[0]),(R.L,h[1])];R.lo=[(R.d[i],L[st(R.P[i:i+1])[0]]+7.6) for i in np.nonzero(over(R,12))[0][::2]]
    g=ground(R.P);bk=regionbank(R);R.g=g;R.bk=bk;solve(R,np.where(bk,np.minimum(y,1e9),np.maximum(y,g+.1)),.09,3);R.y[0],R.y[-1]=h
    sl=np.abs(np.diff(R.y)/np.diff(R.d)).max()
    if sl>.16: print('가파름',k,round(sl,2),[round(v,1) for v in h],round(R.L))
for k in RJ.FOOT:
    R=RD[k];R.upd();g=ground(R.P);bk=regionbank(R);R.g=g;R.bk=bk
    if k=='살곶이다리': R.y=np.full(len(R.P),0.)+L[st(R.P)]+2.4
    elif k in('방학보행교','도봉보행교','전농천보행교'): R.y=np.full(len(R.P),0.)+L[st(R.P)].mean()+3.0
    else:
        R.lo=[(R.proj(c),RD[q].yat(RD[q].proj(c))+6.8) for q in 'ABN' for c in cross(R,RD[q])]+[(R.d[i],L[st(R.P[i:i+1])[0]]+7) for i in np.nonzero(over(R))[0][::3]]
        solve(R,np.where(bk,-999,g),.12,3)

# ── ROAD_SEGMENTS 줄 ──
OUTR=[]
def emit(R):
    e=R.cls in 'ekrf';up=(R.y-R.g>.4)|R.bk if not e else np.ones(len(R.P),bool)
    if R.cls=='k': up=(R.y-R.g>.4)|R.bk
    # 짧은 토막은 메움
    k=0
    idx=[i for i in range(1,len(up)) if up[i]!=up[i-1]]
    for i0,i1 in zip([0]+idx,idx+[len(up)]):
        if R.d[min(i1,len(up)-1)]-R.d[i0]<24 and up[i0]==False: up[i0:i1]=True
    idx=[i for i in range(1,len(up)) if up[i]!=up[i-1]]
    F=[R.d[i] for i in idx]+[R.proj(c) for c in R.nodes];W=[]
    for c,k in R.open:
        p=R.proj(c);S=RD[k];q=S.P[len(S.P)//3] if np.hypot(*(S.P[0]-c))<np.hypot(*(S.P[-1]-c)) else S.P[-len(S.P)//3]
        j=int(np.clip(np.abs(R.d-p).argmin(),1,len(R.P)-2));t=R.P[j+1]-R.P[j-1];side='R' if t[0]*(q[1]-c[1])-t[1]*(q[0]-c[0])>0 else 'L'
        m=(70 if R.cls in 'ek' else 16);W.append((p-m,p+m,side));F+=[p-m,p+m]
    if R.cls=='r':
        _,s_,e_=RJ.RAMP[R.name];ld=[]
        for end,nm in((0,s_),(1,e_)):
            if nm=='땅': ld.append(20.);continue
            S=RD[nm];dd=np.array([S.line.distance(Point(*q)) for q in (R.P if end==0 else R.P[::-1])]);j=int(np.argmax(dd>S.w/2+S.sw+R.w/2+.6));ld.append(float(max(18,min(R.L*.45,R.d[j]+4))))
        R.ld=ld;F+=[ld[0],R.L-ld[1]]
    F=[f for f in F if 0<f<R.L];F=sorted(F);G_=[]
    must={round(R.proj(c),2) for c in R.nodes}
    for f in F:
        if G_ and f-G_[-1]<9:
            if round(f,2) in must: G_[-1]=f
            continue
        G_.append(f)
    # 높이가 꺾이는 곳도 나눈다
    cs=cuts(R,G_,150 if R.cls in 'ek' else 130)
    while True:
        add_=[]
        for a0,b0 in zip(cs[:-1],cs[1:]):
            k=(R.d>a0+8)&(R.d<b0-8)
            if b0-a0>34 and k.any():
                er=np.abs(R.y[k]-np.interp(R.d[k],[a0,b0],[R.yat(a0),R.yat(b0)]));u_=up[k].any()
                if u_ and er.max()>.45: add_.append(float(R.d[k][er.argmax()]))
        if not add_: break
        cs=sorted(cs+add_)
    for s0,s1 in zip(cs[:-1],cs[1:]):
        if s1-s0<1.5: continue
        a_,b_,c_=bez(R,s0,s1);m=(s0+s1)/2;u_=bool(up[int(np.abs(R.d-m).argmin())]);o=dict(a=a_,b=b_,width=R.w)
        if c_ is not None: o['curve']=c_
        if R.sw and R.cls=='s': o['sidewalk']=R.sw
        if R.kind: o['kind']=R.kind
        if R.one: o['oneway']=1
        if R.lanes: o['lanes']=R.lanes
        if u_:
            wet=bool(over(type('q',(),{'P':np.array([R.at(s0),R.at(m),R.at(s1)])})()).any())
            if R.cls in 'sfk' or wet: o['bridge']=True
            o['elevA']=1;o['elevB']=1;lift=.05 if R.cls=='r' else 0
            o['deckA']=round(R.yat(s0)+lift,2);o['deckB']=round(R.yat(s1)+lift,2)
            if R.cls=='s': o['railing']=True
        nw=''.join(sorted({w[2] for w in W if w[0]<m<w[1]}))
        if R.cls=='r' and (m<R.ld[0] or m>R.L-R.ld[1]): nw='LR'
        if nw and u_: o['noWall']=nw
        if R.cls in 'er' or u_: o['crosswalkA']=o['crosswalkB']=o['signalA']=o['signalB']='F'
        if R.cls=='f': o.pop('railing',None)
        OUTR.append((R.name,o))
def fm2(o):
    d={k:v for k,v in o.items() if not(k.startswith('crosswalk') or k.startswith('signal') or k.startswith('deck'))};s=fmt(d)[:-2]
    for k in('deckA','deckB'):
        if k in o: s+=f', {k}: {o[k]:g}'
    for k in('crosswalkA','signalA','crosswalkB','signalB'):
        if k in o: s+=f', {k}: false'
    return s+' }'
for R in RD.values(): emit(R)
node={}
for nm,o in OUTR:
    for e in 'ab': node.setdefault((r1(o[e][0]),r1(o[e][1])),[]).append(nm)
# 이음 길(옛 마디 ↔ 새 마디)
def nearest(nm,q): 
    K=[k for k,v in node.items() if nm in v];return min(K,key=lambda k:np.hypot(k[0]-q[0],k[1]-q[1]))
def link(p,q,w,l=4,sw=4,**k): OUTR.append(('이음',dict(a=p,b=q,width=w,sidewalk=sw,lanes=l,**k)))
link((5700,-7220),nearest('장안벚꽃로',(5700,-7220)),28);link((3220,-18350),nearest('상계교',(3220,-18350)),24)
link((6950,-10850),nearest('월릉교',(6950,-10850)),30,6);link((3520,-13820),nearest('월계1교',(3520,-13820)),26);link((6620,-12150),nearest('한내교',(6620,-12150)),16,2,3)
link((5750,-10520),nearest('북부간선',(5750,-10520)),28,6,0,kind='expressway');link((7050,-10850),nearest('북부간선',(7050,-10850)),28,6,0,kind='expressway')
link((6050,-13850),nearest('월계1교',(6050,-13850)),26)
json.dump(dict(new=[fm2(o) for _,o in OUTR],rm=[[old[i]['a'],old[i]['b']] for i in sorted(RM)]),open('out_roads_j.json','w'),ensure_ascii=False)
print('도로 줄',len(OUTR),'램프',sum(1 for k,_ in OUTR if k in RJ.RAMP))
# ── 땅 조각 ──
def strip(U0,U1,i0,i1): return unary_union([Polygon([U0[i],U0[i+1],U1[i+1],U1[i]]).convex_hull for i in range(i0,i1)]).buffer(.4).buffer(-.4)
water=strip(A_,B_,S0,S1);green=strip(GL,GR,S0,S1)
near=lambda R,m:R.line.buffer(R.w/2+m,cap_style=2)
zone=green
side_=unary_union([RD[k].line.buffer(RD[k].w/2+RD[k].sw+1.5,cap_style=2) for k in SK])
bed=unary_union([near(RD[k],2.6) for k in 'ABN'])
rp=[]
for k in RJ.RAMP:
    R=RD[k];i=np.nonzero(R.y-R.g<1.2)[0]
    if len(i)>2:
        for g_ in np.split(i,np.nonzero(np.diff(i)>1)[0]+1):
            if len(g_)>1: rp.append(LineString(R.P[g_]).buffer(R.w/2+3,cap_style=2))
zone=unary_union([zone,bed.buffer(2.5)]+rp).buffer(7).buffer(-7)
# 물가 옹벽이 길 위로 올라오지 않게 나란한 길 자리는 뺀다
zone=zone.difference(side_)
def fill(g_,A):
    return unary_union([Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>A]) for p in (g_.geoms if hasattr(g_,'geoms') else [g_]) if p.geom_type=='Polygon'])
zone=fill(unary_union([zone,water]),45000).difference(side_)
half=lambda i,s:Polygon([Cw[i]+Cw_n[i]*900,Cw[i]-Cw_n[i]*900,Cw[i]-Cw_n[i]*900+s*np.array([Cw_n[i][1],-Cw_n[i][0]])*-1500,Cw[i]+Cw_n[i]*900+s*np.array([Cw_n[i][1],-Cw_n[i][0]])*-1500])
up_=half(S0,1);T_=Cw[S0+6]-Cw[S0]
if not up_.contains(Point(*Cw[S0+20])): up_=half(S0,-1)
zone=zone.intersection(unary_union([up_,box(2900,-30000,9000,2000)]))
oldW=[];oldB=[];keep=[];TRB=[]
for i,r in enumerate(G['riv']):
    if r.get('jn'): continue
    q=np.array(r['p']).reshape(-1,3);pg=Polygon(q[:,:2]).buffer(0)
    if r['n']=='중랑천' or (r['n']=='청계천' and r.get('cg')!=2 and q[:,0].mean()>-1000):
        (oldW if r['k']=='w' else oldB).append((i,pg,q))
        if q[:,0].max()<Cw[S0,0]-200: keep.append(i)
    elif r['n'] in('청계천','우이천','당현천'): TRB.append((i,pg,q,r['k']))
trib=unary_union([t[1] for t in TRB]);oW=unary_union([p for _,p,_ in oldW]);oB=unary_union([p for _,p,_ in oldB])
far=unary_union([up_,box(2900,-30000,9000,2000)])
exW=oW.intersection(far).difference(water).difference(bed.buffer(3)).buffer(-7).buffer(7)
exW=[g_ for g_ in (exW.geoms if hasattr(exW,'geoms') else [exW]) if g_.area>900]
# 본류를 따라 길게 남은 얇은 조각은 버리고, 지류 어귀만 남긴다
exW=[g_ for g_ in exW if g_.distance(trib)<25]
exW=unary_union(exW).buffer(.5) if exW else Polygon()
exB=oB.intersection(far).difference(unary_union([water,exW,zone,trib])).buffer(-6).buffer(6);exB=[g_ for g_ in (exB.geoms if hasattr(exB,'geoms') else [exB]) if g_.area>500 and g_.distance(trib)<30]
exB=unary_union(exB).difference(unary_union([water,exW,zone])) if exB else Polygon()
W=unary_union([water,exW]);BED=Polygon();BANK=unary_union([zone,exB]).difference(W).difference(trib)
PIE=[]
def lev(q): return L[st(q)]
def polys(g_):
    if g_.is_empty: return []
    return [p for p in (g_.geoms if hasattr(g_,'geoms') else [g_]) if p.geom_type=='Polygon' and p.area>25]
def put(kind,reg,k,off,step,wide=0,nm='중랑천'):
    same=reg.buffer(.3)
    for i0 in range(S0,S1,step):
        i1=min(i0+step,S1);a0,a1=Cw[i0],Cw[i1];n0,n1=Cw_n[i0],Cw_n[i1];H=430
        mid=[Cw[j]+Cw_n[j]*H for j in range(i0,i1+1,4)]+([Cw[i1]+n1*H] if (i1-i0)%4 else []);mid2=[Cw[j]-Cw_n[j]*H for j in range(i0,i1+1,4)]+([Cw[i1]-n1*H] if (i1-i0)%4 else [])
        cell=Polygon(mid+mid2[::-1]).buffer(.5)
        if i0==S0: cell=cell.union(half(S0,1) if up_.equals(half(S0,-1)) else half(S0,-1)) if 0 else cell
        for p in polys(reg.intersection(cell)):
            p=p.simplify(.2)
            for q in ([p] if not p.interiors else polys(split_holes(p))):
                c=np.array(q.exterior.coords)[:-1]
                if len(c)<3: continue
                h=lev(c)+off;ew=''
                for u,v in zip(c,np.roll(c,-1,0)):
                    m=(u+v)/2;t_=v-u;l_=np.hypot(*t_) or 1;nr=np.array([-t_[1],t_[0]])/l_
                    ew+='0' if (same.contains(Point(*(m+nr*1.2))) and same.contains(Point(*(m-nr*1.2)))) or (k=='b' and W.distance(Point(*m))<.3) else '1'
                PIE.append(dict(n=nm,k=k,wide=wide,jn=1,p=[x for (x_,z_),h_ in zip(c,h) for x in(round(float(x_),1),round(float(z_),1),round(float(h_),2))],ew=ew))
def split_holes(p):
    g_=p
    for h in p.interiors:
        c=Polygon(h).centroid;x0,z0,x1,z1=p.bounds;g_=unary_union([]) if 0 else g_
        from shapely.ops import split
        ln=LineString([(x0-5,c.y),(x1+5,c.y)]);out=[]
        for q in polys(g_): out+=list(split(q,ln).geoms)
        g_=MultiPolygon([q for q in out if q.geom_type=='Polygon'])
    return g_
ZB=BANK.union(BANK.buffer(.8).intersection(W));put('b',ZB,'b',0,16);put('w',W,'w',0,24)
rmr=[i for i,_,_ in oldW+oldB if i not in keep]
# 남는 하구 조각은 새 구역과 겹치는 데를 잘라 낸다
CUT=[]
new_=unary_union([far,W,zone])
for i,pg,q in oldW+oldB:
    if i in keep: continue
    k=G['riv'][i]['k'];tt=cKDTree(q[:,:2])
    for p in polys(pg.difference(new_)):
        if p.area<200 or p.centroid.x>Cw[S0,0]+60: continue
        c=np.array(p.simplify(.3).exterior.coords)[:-1];h=q[tt.query(c)[1],2];ew=''
        for u,v in zip(c,np.roll(c,-1,0)):
            m=(u+v)/2;ew+='0' if new_.distance(Point(*m))<1.5 and (W if k=='w' else unary_union([zone])).distance(Point(*m))<2 else ('0' if any(np.hypot(*(q[a_,:2]-u))<.5 and np.hypot(*(q[(a_+1)%len(q),:2]-v))<.5 and G['riv'][i]['ew'][a_]=='0' for a_ in range(len(q))) else '1')
        PIE.append(dict(n='중랑천',k=k,wide=0,jn=1,p=[x for (x_,z_),h_ in zip(c,h) for x in(round(float(x_),1),round(float(z_),1),round(float(h_),2))],ew=ew))
json.dump(dict(add=PIE,rmkeys=[[G['riv'][i]['n'],G['riv'][i]['k'],G['riv'][i]['p'][:6]] for i in rmr],keep=keep),open('out_riv_j.json','w'),ensure_ascii=False)
print('조각',len(PIE),'점',sum(len(q['p'])//3 for q in PIE),'지움',len(rmr),'남김',len(keep),'외곽 넓이',W.area,BANK.area,BED.area)
pickle.dump(dict(RD=RD,L=L,J=J,Cw=Cw,Cw_n=Cw_n,Ua=Ua,Ub=Ub,A_=A_,B_=B_,GL=GL,GR=GR,BANK=BANK,BED=BED,W=W,S0=S0,S1=S1),open('net_j.pkl','wb'))
for k in X_: R=RD[k];print(k,'len',round(R.L),'최고+',round((R.y-R.g).max(),1),'경사',round(np.abs(np.diff(R.y)/np.diff(R.d)).max(),3))

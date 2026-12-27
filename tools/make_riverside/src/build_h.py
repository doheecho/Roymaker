# 한강: 강변북로·올림픽대로·다리·램프·나들목·나란한 길 → ROAD_SEGMENTS 줄 + 강 조각(나들목 땅깎기, 서울시계 바깥 물·둔치)
import json,pickle,sys
from net import *;from dem import ground as gr0;import roads_h as RH;from side_h import *;from nav import h2raw,raw2h
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box;from shapely.ops import unary_union;import shapely
from scipy.spatial import cKDTree
ground=lambda p:gr0(p,'h')
G=json.load(open('g2.json'));old=G['roads'];pl=json.load(open('g1.json'))['places'];PLT=cKDTree(np.array([(p['x'],p['z']) for p in pl]))
HV=np.concatenate([np.array(r['p']).reshape(-1,3) for r in G['riv'] if r['n']=='한강']+[np.array([[x,-3900,-53.9] for x in range(15700,21900,200)])]);HT=cKDTree(HV[:,:2])
Lv=lambda q:np.minimum(HV[HT.query(np.asarray(q,float).reshape(-1,2))[1],2],-53.5)
# 물·둔치 (지금 게임)
def pol(k,ns=None): return unary_union([Polygon(np.array(r['p']).reshape(-1,3)[:,:2]).buffer(.2) for r in G['riv'] if r['k']==k and (not ns or r['n'] in ns)])
W0=pol('w');K0=pol('b').difference(W0)
# 동쪽 바깥(x>15590): 지도 색에서 물·둔치
WPN=[(10190,653),(10250,622),(10320,593),(10365,582),(10440,577),(10535,576),(10610,563),(10680,545),(10760,497),(10852,441),(10980,363),(11035,328),(11060,297),(11085,288),(11200,240),(11300,200),(11400,155),(11500,112),(11600,75)]
WPS=[(11600,330),(11455,373),(11400,398),(11320,415),(11290,400),(11220,432),(11150,485),(11090,540),(11015,608),(10940,648),(10880,680),(10860,700),(10765,772),(10745,810),(10705,830),(10690,806),(10620,828),(10550,832),(10490,822),(10365,819),(10320,840),(10255,871),(10190,905)]
WE=Polygon(h2raw(np.array(WPN+WPS,float))).buffer(0)
M=pickle.load(open('main_h.pkl','rb'));Q=pickle.load(open('roads_h.pkl','rb'));RD={}
def nrm(p): T=np.gradient(p,axis=0);T/=np.hypot(*T.T)[:,None];return np.stack([-T[:,1],T[:,0]],1)   # 진행 오른쪽
def add(nm,P_,w,**k): RD[nm]=Road(nm,P_,w,**k);return RD[nm]
OFF=12.;c1e=sm(res(h2raw(M['NE1'])),9);c1w=sm(res(h2raw(M['NW1'])),9);c2=sm(res(h2raw(M['N2'])),14);cs_=sm(res(h2raw(M['S'])),14)
def push(p,q,sg):
    d=cKDTree(q).query(p)[0];o=gaussian_filter1d(np.maximum(0,OFF-np.maximum(0,d-3)/2),6);return p+nrm(p)*o[:,None]*sg
ne1,nw1=push(c1e,c1w,1),push(c1w,c1e,-1);ne2,nw2=c2+nrm(c2)*OFF,c2-nrm(c2)*OFF;se,sw=cs_+nrm(cs_)*OFF,cs_-nrm(cs_)*OFF
def ends(p,a=None,b=None,La=420,Lb=420):
    p=res(p)
    for q,L_ in((a,La),(None,0)):
        if q is None: continue
        q=np.array(q,float);k=int(np.hypot(*(p-q).T).argmin());p=p[k:];d=cum(p);w=np.clip(1-d/L_,0,1);p=p+(q-p[0])*(w*w*(3-2*w))[:,None]
    if b is not None: p=ends(p[::-1],a=b,La=Lb)[::-1]
    return p
# 옛 길 마디
wn=[(o['a'],o['b']) for o in (old[1984],old[1995])]
AW,AE=max(old[1985]['a'],old[1985]['b']),max(old[1994]['a'],old[1994]['b'])
add('NE1',ends(ne1,AE,(-3441.2,5848.4)),22);add('NW1',ends(nw1,AW,(-3458.8,5821.6))[::-1],22)
N3=sm(res(h2raw(M['N3'])),10);add('N3',N3,26,lanes=4,sw=3,cls='s')
add('NE2',ends(ne2,(2400,2836),N3[0]),22);add('NW2',ends(nw2,(2400,2790),N3[0])[::-1],22)
add('SE',se,22);add('SW',sw[::-1],22);MAIN=['NE1','NW1','NE2','NW2','SE','SW']
for k in MAIN: R=RD[k];R.lanes=4;R.kind='expressway';R.one=1;R.cls='e';R.P=sm(R.P,3)
for k,(w,l,s,p) in SIDE.items(): add(k,sm(res(h2raw(np.array(p))),7),w,lanes=l,sw=s,cls='s')
def pts(s):
    o=[]
    for t in s.split():
        if t.startswith('R:'): o.append(tuple(map(float,t[2:].split(','))))
        else: o.append(tuple(h2raw(np.array(list(map(float,t.split(',')))))))
    return o
BR=[]
for k,(p,w,l,s,sty,) in RH.B.items():
    if k=='반포대교': continue
    q=h2raw(Q[k]);q=np.array(q);a,b=EXT[k];a,b=pts(a),pts(b)
    def cut(q,t):   # 늘이는 첫 점에 가까운 데서 자른다
        i=int(np.hypot(*(q-t).T).argmin());return q[:max(2,i-12 if np.hypot(*(q[i]-t))>25 and i<len(q)-1 else i)]
    if b: q=np.vstack([cut(q,b[0]),b])
    if a: q=np.vstack([cut(q[::-1],a[0]),a])[::-1]
    p=res(q);p=sm(p,9 if k!='청담대교' else 14);add(k,p,w,lanes=l,sw=s,cls='b',extra=dict(style=sty));BR.append(k)
    if k in('청담대교','고덕토평대교','강동대교'): RD[k].kind='expressway'
add('한남대교남',sm(res(np.array([(-1672.8,4580.6),(-1115.7,5329.6),(-886.2,5680.9)])),5),56,lanes=12,sw=4.5,cls='b',extra=dict(girder='green',swStyle='red',fix0=-31.26));BR.append('한남대교남')
for R in RD.values(): R.upd()
# 지울 옛 길
ML=unary_union([RD[k].line for k in MAIN]+[RD['N3'].line]);RM=set();KEEP={1108,1155,1156,1534,1535,1536,1537}
ln=lambda r:LineString([r['a'],r['b']]);EX=set(range(1177,1190))|set(range(1202,1213))|{255,262,1334,1553,1573,1559,1592,1607,1608,2012,1954,1927,1946,1965}
gst=unary_union([Polygon([(-3300,5300),(2400,2400),(2400,3200),(-3000,6200)])])
for i,r in enumerate(old):
    L_=ln(r);m=Point((r['a'][0]+r['b'][0])/2,(r['a'][1]+r['b'][1])/2);k=r.get('kind')
    if i in EX: RM.add(i);continue
    if i in KEEP: continue
    if k=='expressway' and (1108<=i<=1176 or 1213<=i<=1304 or 1960<=i<=2075) and ML.distance(m)<330 and not(i in(1985,1994)) and i!=2013: RM.add(i)
    elif k in('walk','bike') and ML.distance(m)<17 and not gst.contains(m): RM.add(i)
print('지울 옛 길',len(RM))
NEW=[]   # 나눠서 다시 놓는 옛 길
def resplit(i,pts_):
    r=old[i];ps=[r['a'],*pts_,r['b']]
    for a,b in zip(ps[:-1],ps[1:]):
        o={k:v for k,v in r.items() if k not in('a','b')};NEW.append(dict(a=a,b=b,**o))
resplit(1946,[(9955,2510)]);resplit(1965,[(11300,1215)]);resplit(1592,[(-12863,1493.5)]);NEW=[o for o in NEW if not(o['a']==[-12840,1780] or o['b']==[-12840,1780])] if 0 else NEW
def cross(R,S):
    if R.line.distance(S.line)>1e-6: return []
    g=R.line.intersection(S.line);return [(q.x,q.y) for q in (g.geoms if hasattr(g,'geoms') else [g]) if q.geom_type=='Point']
# 평면 교차 마디
J=[];sk=[RD[k] for k in list(SIDE)+BR+['N3']]
for i,R in enumerate(sk):
    for S in sk[i+1:]:
        if R.cls=='b' and S.cls=='b': continue
        ps=cross(R,S)
        for A,B in((R,S),(S,R)):
            for e_ in(0,A.L):
                q=A.at(e_)
                if B.line.distance(Point(*q))<14 and not any(np.hypot(q[0]-c[0],q[1]-c[1])<90 for c in ps): ps.append(tuple(B.at(B.proj(q))))
        for c in ps:
            if 'N3' in(R.name,S.name) and('강동대교' in(R.name,S.name) or '고덕토평대교' in(R.name,S.name)): continue
            c=(r1(c[0]),r1(c[1]))
            near=[x for _,_,x in J if np.hypot(x[0]-c[0],x[1]-c[1])<12];c=near[0] if near else c
            J.append((R.name,S.name,c))
            for U in(R,S):
                k=U.proj(c);i0=int(np.abs(U.d-k).argmin())
                if abs(U.d[i0]-0)<20: i0=0
                if abs(U.d[i0]-U.L)<20: i0=len(U.P)-1
                U.P[i0]=c;U.nodes.add(c)
for R in RD.values(): R.upd()
print('교차',[(a,b) for a,b,_ in J])
# ── 높이 ──
WA=unary_union([W0,WE]);KA=K0;shapely.prepare(WA);W12=WA.buffer(12);shapely.prepare(W12);KW=unary_union([WA,K0]).buffer(4);shapely.prepare(KW)
isin=lambda g,p:shapely.contains_xy(g,np.asarray(p)[:,0],np.asarray(p)[:,1])
over=lambda p:isin(W12,p);bank=lambda p:isin(KW,p)
def gmax(R,m):
    n=nrm(R.P);return np.max([ground(R.P+n*o) for o in np.linspace(-m,m,5)],0)
def gfill(R):
    g=gmax(R,R.w/2+2);bk=bank(R.P)
    if bk.any() and not bk.all(): i=np.nonzero(~bk)[0];g=np.where(bk,np.interp(R.d,R.d[i],g[i]),g)
    return g,bk
for k in MAIN:
    R=RD[k];g,bk=gfill(R);L=Lv(R.P);y=np.maximum(np.minimum(g+.7,L+15),L+7.5);R.g=ground(R.P);R.bk=bk
    if k[0]=='N':
        for e_ in(0,-1):
            if np.hypot(*(R.P[e_]-N3[0]))>50: R.fix.append((R.d[e_],float(ground(R.P[e_][None])[0])+.06))
            else: R.fix.append((R.d[e_],float(ground(N3[0][None])[0])+.1))
    solve(R,y,.04,16)
    # 고른 뒤에도 땅보다 낮아지지 않게
    lo=np.maximum(gmax(R,R.w/2)*(~bk)+(-99)*bk+.25,L+6.8);w=np.ones(len(lo))
    for t,h in R.fix: w=np.minimum(w,np.clip(abs(R.d-t)/60,0,1))
    dy=np.maximum(0,lo-R.y)*w;R.y=R.y+np.minimum(gaussian_filter1d(dy,5)*1.4,3)
    print(k,round(R.L),'높이',R.y.min().round(1),R.y.max().round(1),'경사',np.abs(np.diff(R.y)/np.diff(R.d)).max().round(3),'땅보다',np.percentile(R.y-g,[1,50,99]).round(1))
CLEAR=7.6
for k in list(SIDE)+['N3']:
    R=RD[k];R.g=ground(R.P);R.bk=over(R.P);R.y=R.g.copy()
    if R.bk.any(): R.lo=[(R.d[i],Lv(R.P[i:i+1])[0]+8) for i in np.nonzero(R.bk)[0][::3]];solve(R,gfill(R)[0],.07,3)
for k in BR:
    R=RD[k];g,bk=gfill(R);R.g=ground(R.P);R.bk=bk
    for m in MAIN+['N3']:
        S=RD[m]
        for c in cross(R,S): R.lo.append((R.proj(c),S.yat(S.proj(c))+CLEAR))
    for i in np.nonzero(over(R.P))[0][::4]: R.lo.append((R.d[i],Lv(R.P[i:i+1])[0]+18.5))
    for i in np.nonzero(bk)[0][::4]: R.lo.append((R.d[i],Lv(R.P[i:i+1])[0]+9))
    ga=ground(R.P[[0,-1]]);R.fix=[(0,R.extra.get('fix0') or float(ga[0])+.05),(R.L,float(ga[1])+.05)]
    solve(R,g,.065,4)
    for _ in range(3):   # 고르면서 깎인 만큼 다시 올린다
        for m in MAIN+['N3']:
            for c in cross(R,RD[m]):
                t=R.proj(c);e_=RD[m].yat(RD[m].proj(c))+CLEAR-R.yat(t)
                if e_>.05: R.y=R.y+e_*np.exp(-((R.d-t)/70)**2)*np.clip(np.minimum(R.d,R.L-R.d)/60,0,1)
    for m in MAIN:
        for c in cross(R,RD[m]):
            dd=R.yat(R.proj(c))-RD[m].yat(RD[m].proj(c))
            if dd<6.4: print('낮은 다리',k,m,round(dd,1))
for a,b,c in J:
    for nm in(a,b):
        R=RD[nm];k=R.proj(c);dy=R.yat(k)-float(ground(np.array([c]))[0])
        if dy>.9: print('높은 교차',a,b,nm,raw2h(np.array(c)).round(),round(dy,1))
# ── 램프 ──
CAND=MAIN+BR+list(SIDE)+['N3'];RAMPS={}
def tangent(S,t): a,b=S.at(max(0,t-6)),S.at(min(S.L,t+6));v=b-a;return v/np.hypot(*v)
def attach(k,q,t,only=None,no=()):
    """램프 끝 q(바깥을 보는 방향 t)를 붙일 길"""
    best=None
    for nm in (only or CAND):
        if nm in no: continue
        S=RD[nm];d=S.line.distance(Point(*q))
        lim=S.w/2+S.sw+(80 if S.cls=='e' else 36)
        if d>lim: continue
        s=d-(6 if S.cls=='b' else 0)
        if best is None or s<best[0]: best=(s,nm,d)
    return best
oldL=[(i,ln(r)) for i,r in enumerate(old) if i not in RM and r.get('kind') not in('walk','bike')];oT=shapely.STRtree([l for _,l in oldL])
bad=[]
for k in RH.RAMP:
    if k=='반포북서': continue
    P_=sm(res(h2raw(Q[k])),3)
    if len(P_)<8: bad.append(k);continue
    T0,T1=P_[0]-P_[4],P_[-1]-P_[-5];e0=attach(k,P_[0],T0);e1=attach(k,P_[-1],T1,no=(e0[1],) if e0 else ())
    grp=lambda e:None if e is None else 'N' if e[1] in('NE1','NW1','NE2','NW2') else 'S' if e[1] in('SE','SW') else e[1]
    if e0 and e1 and grp(e0)==grp(e1): e1=attach(k,P_[-1],T1,no=[c for c in CAND if RD[c].cls=='e'] if RD[e0[1]].cls=='e' else (e0[1],))
    n0,n1=(e0[1] if e0 else '땅'),(e1[1] if e1 else '땅')
    if n0=='땅' and n1=='땅' or (n0 not in MAIN and n1 not in MAIN): bad.append((k,n0,n1));continue
    # 방향: 본선 흐름과 같은 쪽으로
    fl=False
    m,q,t=(n0,P_[0],P_[4]-P_[0]) if n0 in MAIN else (n1,P_[-1],P_[-1]-P_[-5])
    # 가까운 두 줄 가운데 접선이 맞는 쪽 말고 가까운 쪽을 쓴다
    S=RD[m];tv=tangent(S,S.proj(q))
    if tv@t<0: fl=True
    if fl: P_=P_[::-1];n0,n1=n1,n0
    RAMPS[k]=(n0,n1);add(k,P_,8.5,lanes=1,kind='expressway',one=1,cls='r')
print('못 붙인 램프',bad)
OB=[(i,r) for i,r in enumerate(old) if i not in RM and r.get('bridge') and 'deckA' in r and r['width']>=13 and r.get('kind') not in('walk','bike','expressway')];OSP={}
def oldend(q,k):
    best=None
    for i,r in OB:
        a,b=np.array(r['a'],float),np.array(r['b'],float);v=b-a;L_=np.hypot(*v);t=float(np.clip((q-a)@v/L_**2,0,1));c=a+v*t;d=np.hypot(*(q-c))
        if d<55 and (best is None or d<best[0]): best=(d,i,t,c,v,L_)
    if best is None: return None
    d,i,t,c,v,L_=best;r=old[i];t=float(np.clip(t,20/L_,1-20/L_));c=np.array(r['a'])+v*t;c=(r1(c[0]),r1(c[1]))
    OSP.setdefault(i,[]).append((t,'R' if v[0]*(q[1]-c[1])-v[1]*(q[0]-c[0])>0 else 'L',c,k));RAMPOLD[k]=i
    return c,r['deckA']+(r['deckB']-r['deckA'])*t
RAMPOLD={}
for k,(s_,e_) in list(RAMPS.items()):
    R=RD[k];h=[]
    for end,nm in((0,s_),(1,e_)):
        q=R.P[0 if end==0 else -1]
        if nm=='땅':
            o_=oldend(q,k)
            if o_ is None: h.append(float(ground(q[None])[0])+.2);continue
            c,hh=o_;h.append(hh);pp=R.P if end==1 else R.P[::-1];d=cum(pp);wt=np.clip(1-(d[-1]-d)/90,0,1);pp=pp+(np.array(c)-pp[-1])*(wt*wt*(3-2*wt))[:,None];R.P=pp if end==1 else pp[::-1];continue
        S=RD[nm];p=S.proj(q)
        if S.cls=='e':   # 본선에는 앞뒤로 조금 밀어 비스듬히 붙인다
            p+=(-1 if end==0 else 1)*max(30,3*(S.line.distance(Point(*q))-S.w/2))
        p=float(np.clip(p,3,S.L-3));tv=tangent(S,p);sd=0
        c=S.at(p);c=(r1(c[0]),r1(c[1]));i0=int(np.abs(S.d-p).argmin())
        if tuple(S.P[i0]) not in S.nodes: S.P[i0]=c;S.nodes.add(c)
        else: c=tuple(S.P[i0])
        S.upd() if S.y is None else (setattr(S,'d',cum(S.P)),setattr(S,'line',LineString(S.P)),setattr(S,'L',S.d[-1]))
        S.open.append((c,k));h.append(S.yat(S.proj(c)))
        pp=R.P if end==1 else R.P[::-1]
        if S.cls=='e':   # 부드럽게 다가가기: 끝 토막을 본선 방향 곡선으로
            j=max(0,len(pp)-8);dv=tv*(1 if end==1 else -1);a=pp[j];g_=a+(pp[j]-pp[max(0,j-3)])*2;L_=np.hypot(*(np.array(c)-a));b1=np.array(c)-dv*L_*.45
            t=np.linspace(0,1,14)[1:,None];u=pp[j]-pp[max(0,j-3)];u=u/(np.hypot(*u) or 1);b0=a+u*L_*.3
            cv=(1-t)**3*a+3*(1-t)**2*t*b0+3*(1-t)*t*t*b1+t**3*np.array(c);pp=np.vstack([pp[:j+1],cv])
        else:
            d=cum(pp);wt=np.clip(1-(d[-1]-d)/70,0,1);pp=pp+(np.array(c)-pp[-1])*(wt*wt*(3-2*wt))[:,None]
        R.P=pp if end==1 else pp[::-1]
    ends_=R.P[0].copy(),R.P[-1].copy();R.P=res(R.P);R.P=sm(R.P,2);R.P[0],R.P[-1]=ends_
    R.upd();R.g=ground(R.P);R.bk=bank(R.P);y=np.interp(R.d,[0,R.L],h);R.fix=[(0,h[0]),(R.L,h[1])];R.lo=[(R.d[i],Lv(R.P[i:i+1])[0]+7.6) for i in np.nonzero(over(R.P))[0][::2]]
    # 남의 본선 위를 넘으면 높이를 비운다
    for m in MAIN:
        if m in(s_,e_): continue
        for c in cross(R,RD[m]): R.lo.append((R.proj(c),RD[m].yat(RD[m].proj(c))+6.8))
    solve(R,np.where(R.bk,y,np.maximum(y,np.minimum(R.g+.15,y+6))),.1,3);R.y[0],R.y[-1]=h
    sl=np.abs(np.diff(R.y)/np.diff(R.d)).max()
    if sl>.17: print('가파름',k,(s_,e_),round(sl,2),[round(v,1) for v in h],round(R.L))
print('램프',len(RAMPS),RAMPS)
# ── 서쪽 둔치: 본선(여의도는 섬 둘레길)과 물 사이 ──
XW=float(h2raw(np.array([5235.,0]))[0]);BW=26
yd=np.vstack([RD['여의서로'].P[int(np.hypot(*(RD['여의서로'].P-h2raw(np.array([3680.,2165]))).T).argmin()):],RD['여의동로'].P])
sP=RD['SW'].P[::-1];ia=int(np.hypot(*(sP-yd[0]).T).argmin());ib=int(np.hypot(*(sP-yd[-1]).T).argmin());yeo=Polygon(np.vstack([yd,sP[ia:ib+1][::-1]])).buffer(0)
wst=Polygon(np.vstack([RD['NE1'].P[RD['NE1'].P[:,0]<XW],sP[sP[:,0]<XW][::-1]])).buffer(0).union(yeo.buffer(1))
mb=unary_union([RD[k].line.buffer(RD[k].w/2+3,cap_style=2) for k in MAIN]+[LineString(yd).buffer(20)])
wb_=wst.difference(unary_union([yeo,W0,K0,mb])).buffer(-5).buffer(5);edge_=unary_union([RD['NE1'].line,RD['SW'].line,LineString(yd)])
KW_=unary_union([q for q in (wb_.geoms if hasattr(wb_,'geoms') else [wb_]) if q.area>1500 and q.distance(edge_)<45]);print('서쪽 둔치 넓이',round(KW_.area),len(KW_.geoms))
K0b=K0;K0=unary_union([K0,KW_])
# ── 나들목(지하로 둔치에 내려가는 길) ──
RIVN=[];ND=[];KA_=unary_union([K0]).buffer(-3);shapely.prepare(KA_)
allnew=unary_union([R.line.buffer(R.w/2+R.sw) for k,R in RD.items() if k not in MAIN]);shapely.prepare(allnew)
def oldhit(L_,m,skip=()):
    return [i for i in oT.query(L_.buffer(m+20)) if oldL[i][1].distance(L_)<m+old[oldL[i][0]]['width']/2+(old[oldL[i][0]].get('sidewalk') or 0)]
def tryND(cx,cz,side):
    ms=[('NE1','NW1'),('NE2','NW2')] if side=='N' else [('SW','SE')]
    q=np.array([cx,cz]);riv,inl=min(ms,key=lambda m:RD[m[0]].line.distance(Point(*q)));A,B=RD[riv],RD[inl];t0=A.proj(q)
    for dt in [0,20,-20,40,-40,60,-60,80,-80,110,-110,140,-140,180,-180,220,-220,270,-270,330,-330]:
        t=t0+dt
        if not 40<t<A.L-40: continue
        p=A.at(t);tv=tangent(A,t);n=np.array([-tv[1],tv[0]]) if A.line.distance(Point(*p))<9 else 0
        if (B.at(B.proj(p))-p)@n>0: n=-n          # n = 강 쪽
        gap=float((p-B.at(B.proj(p)))@n)
        if gap<10 or gap>70: continue
        p=p-n*gap/2;L=float(Lv(p[None])[0]);fl=L+1.;yb=min(A.yat(t),B.yat(B.proj(p)));edge=gap/2+11
        fl=min(fl,yb-5.6)
        riv_out=edge+10;ok=False
        for ro in(30,45,60,80,100,130):
            if isin(KA_,(p+n*(edge+ro))[None])[0] and isin(KA_,(p+n*(edge+ro+12))[None])[0]: ok=True;break
        if not ok: continue
        a=p+n*(edge+ro+10)
        for skew in(0,.35,-.35,.7,-.7):
            dirv=-(n*np.cos(skew)+tv*np.sin(skew));s0=p-n*(edge+10);up=max(4,float(ground((s0+dirv*120)[None])[0])-fl);ln_=up/.085
            b=s0+dirv*ln_;up=float(ground(b[None])[0])-fl
            if not 3<up<17: continue
            ln_=max(60,up/.085);b=s0+dirv*ln_
            lg=LineString([a,s0,b]);co=lg.buffer(11)
            if LineString([s0-n*4,b]).distance(unary_union([A.line,B.line]))<11: continue
            if allnew.intersects(co) or oldhit(LineString([p,b]),11): continue
            if len(PLT.query_ball_point((s0+b)/2,ln_/2+14)) and min(LineString([s0,b]).distance(Point(*PLT.data[i])) for i in PLT.query_ball_point((s0+b)/2,ln_/2+30))<26: continue
            # 이어질 길: 위 끝에서 곧장 또는 가까운 길까지
            best=None
            for L2 in [R.line for k,R in RD.items() if R.cls=='s']+[oldL[i][1] for i in oT.query(Point(*b).buffer(330)) if old[oldL[i][0]].get('kind')!='expressway']:
                d=L2.distance(Point(*b))
                if d<330 and (best is None or d<best[0]): c=L2.interpolate(L2.project(Point(*b)));best=(d,(r1(c.x),r1(c.y)))
            return dict(a=a,p=p,s0=s0,b=b,n=n,fl=fl,up=float(ground(b[None])[0]),L=L,link=best,side=side,t=t,edge=edge)
    return None
for side,k in(('N','N'),('S','S')):
    for x,y in RH.NDM[k]:
        q=h2raw(np.array([x,y],float))
        if side=='N' and gst.contains(Point(*q)): continue
        r=tryND(*q,side)
        if r: r['px']=(x,y);ND.append(r)
        else: print('나들목 자리 없음',side,x,y)
for x,y in ((3780,2101),(3930,2130),(4110,2205),(4225,2275),(4310,2362),(4400,2450),(4490,2538)):
    q=h2raw(np.array([x,y],float));l=LineString(yd)
    for dt in (0,30,-30,60,-60,100,-100,150,-150):
        t=l.project(Point(*q))+dt;c=np.array(l.interpolate(t).coords[0]);v=np.array(l.interpolate(t+5).coords[0])-c;v/=np.hypot(*v);n=np.array([v[1],-v[0]])
        L=float(Lv(c[None])[0]);s0=c+n*16.5;top=float(ground(s0[None])[0]);ln_=max(50,(top-L-1)/.09);a=s0+n*ln_
        co=LineString([c+n*8,a]).buffer(9)
        if not K0.contains(Point(*a)) or not K0.contains(Point(*(a+n*14))) or any(co.intersects(RD[k].line.buffer(RD[k].w/2+4)) for k in BR+MAIN): continue
        ND.append(dict(a=a,p=c,s0=s0,b=c,n=n,fl=L+1,up=top,L=L,link=None,side='Y',t=t,edge=0,px=(x,y),top=top));break
    else: print('여의도 경사로 자리 없음',x,y)
print('나들목',len(ND),'이음',sum(1 for r in ND if r['link']))
TR=[]
for r in ND:
    hw=6.5;a,s0,b,p,n=r['a'],r['s0'],r['b'],r['p'],r['n'];fl=r['fl'];bankY=r['L']+1.0
    Pc=[a,p+n*(r['edge']+4),s0]+[s0+(b-s0)*u for u in(.25,.5,.75,1)];Y=[bankY,fl,fl]+[fl+(r['up']-fl)*u for u in(.22,.5,.78,1.0)]
    if r['side']=='Y': Pc=[s0+(a-s0)*u for u in(0,.33,.67,1)];Y=[r['top']+(bankY-r['top'])*u for u in(0,.33,.67,1)]
    Pc=np.array(Pc);T=np.gradient(Pc,axis=0);T/=np.hypot(*T.T)[:,None];nn=np.stack([-T[:,1],T[:,0]],1)
    for i in range(len(Pc)-1):
        q=[Pc[i]+nn[i]*hw,Pc[i+1]+nn[i+1]*hw,Pc[i+1]-nn[i+1]*hw,Pc[i]-nn[i]*hw];h=[Y[i],Y[i+1],Y[i+1],Y[i]]
        RIVN.append(dict(n='한강',k='b',wide=0,jn=2,nd=1,p=[v for c,y_ in zip(q,h) for v in(r1(c[0]),r1(c[1]),round(y_-1,2))],ew='1010'))
    r['Pc'],r['Y']=Pc,Y
# ── 동쪽 바깥 물·둔치 조각 ──
SEW=RD['SW'].line.buffer(26);N3b=RD['N3'].line.buffer(26)
far=box(15600,-9000,21700,9000);WE_=WE.intersection(far);far=box(14900,-9000,21700,9000)
river_side=Polygon(list(RD['NE2'].P[RD['NE2'].P[:,0]>14500])+list(RD['N3'].P[::4])+list(RD['SW'].P[RD['SW'].P[:,0]>14300]))   # 구리 강변북로 ~ 올림픽대로 사이
if not river_side.is_valid: river_side=river_side.buffer(0)
KE=river_side.intersection(far).difference(unary_union([WE_,W0,K0])).difference(unary_union([SEW,N3b])).buffer(-4).buffer(4)
def polys(g_): return [] if g_.is_empty else [q for q in (g_.geoms if hasattr(g_,'geoms') else [g_]) if q.geom_type=='Polygon' and q.area>40]
def noholes(p):
    if not p.interiors: return [p]
    from shapely.ops import split
    c=Polygon(p.interiors[0]).centroid;x0,z0,x1,z1=p.bounds;o=[]
    for q in split(p,LineString([(c.x,z0-5),(c.x,z1+5)])).geoms: o+=noholes(q)
    return o
def put(kind,reg,off,step,x0=15600,x1=21700,WX=None):
    same=reg.buffer(.4);WX=WE_ if WX is None else WX
    for x in range(x0,x1,step):
        for p in polys(reg.intersection(box(x-.4,-9000,min(x+step,x1)+.4,9000))):
            for q in noholes(p.simplify(.6)):
                c=np.array(q.exterior.coords)[:-1];ew=''
                for u,v in zip(c,np.roll(c,-1,0)):
                    m=(u+v)/2;t_=v-u;l_=np.hypot(*t_) or 1;nr=np.array([-t_[1],t_[0]])/l_
                    ew+='0' if (same.contains(Point(*(m+nr*1.5))) and same.contains(Point(*(m-nr*1.5)))) or (kind=='b' and WX.distance(Point(*m))<1.5) or (x0==15600 and m[0]<15602) else '1'
                RIVN.append(dict(n='한강',k=kind,wide=0,jn=2,p=[v for (x_,z_),h_ in zip(c,Lv(c)) for v in(r1(x_),r1(z_),round(float(h_),2))],ew=ew))
E0=len(RIVN);put('b',KE.union(KE.buffer(1).intersection(WE_)),0,300,14900);put('w',WE_,0,300);put('b',KW_.union(KW_.buffer(1).intersection(W0)),0,300,-19000,int(XW)+300,W0);print('동·서쪽 조각',len(RIVN)-E0,'나들목 조각',E0)
# 지금 있는 한강 둔치: 잔디·나무를 그리려고 표시만 바꿔 다시 넣는다
KB=[r for r in G['riv'] if r['n']=='한강' and r['k']=='b'];RIV=[dict(r,jn=2) for r in KB]+[r for r in RIVN if not r.get('nd')]+[r for r in RIVN if r.get('nd')]
json.dump(dict(add=RIV,rmkeys=[[r['n'],r['k'],r['p'][:6]] for r in KB]),open('out_riv_h.json','w'),ensure_ascii=False)
# ── ROAD_SEGMENTS 줄 ──
OUTR=[]
def emit(R):
    e=R.cls in 'er';up=np.ones(len(R.P),bool) if e else (R.y-R.g>.45)|R.bk
    if R.cls=='s' and not R.bk.any(): up[:]=False
    idx=[i for i in range(1,len(up)) if up[i]!=up[i-1]]
    for i0,i1 in zip([0]+idx,idx+[len(up)]):
        if R.d[min(i1,len(up)-1)]-R.d[i0]<24 and not up[i0]: up[i0:i1]=True
    idx=[i for i in range(1,len(up)) if up[i]!=up[i-1]]
    F=[R.d[i] for i in idx]+[R.proj(c) for c in R.nodes];Wn=[]
    for c,k in R.open:
        p=R.proj(c);S=RD[k];q=S.P[min(14,len(S.P)//2)] if np.hypot(*(S.P[0]-c))<np.hypot(*(S.P[-1]-c)) else S.P[-min(14,len(S.P)//2)]
        j=int(np.clip(np.abs(R.d-p).argmin(),1,len(R.P)-2));t=R.P[j+1]-R.P[j-1];side='R' if t[0]*(q[1]-c[1])-t[1]*(q[0]-c[0])>0 else 'L'
        m=(80 if R.cls=='e' else 18);Wn.append((p-m,p+m,side));F+=[p-m,p+m]
    if R.cls=='r':
        s_,e_=RAMPS[R.name];ld=[]
        for end,nm in((0,s_),(1,e_)):
            if nm=='땅' and R.name in RAMPOLD:
                r=old[RAMPOLD[R.name]];l_=LineString([r['a'],r['b']]);dd=np.array([l_.distance(Point(*q)) for q in (R.P if end==0 else R.P[::-1])]);j=int(np.argmax(dd>r['width']/2+(r.get('sidewalk') or 0)+R.w/2+.6));ld.append(float(max(18,min(R.L*.45,R.d[j]+4))));continue
            if nm=='땅': ld.append(20.);continue
            S=RD[nm];dd=np.array([S.line.distance(Point(*q)) for q in (R.P if end==0 else R.P[::-1])]);j=int(np.argmax(dd>S.w/2+S.sw+R.w/2+.6));ld.append(float(max(18,min(R.L*.45,R.d[j]+4))))
        R.ld=ld;F+=[ld[0],R.L-ld[1]]
    must={round(R.proj(c),2) for c in R.nodes}
    sty=R.extra.get('style');span=None
    if sty=='cable':
        w_=over(R.P);i=np.nonzero(w_)[0];mid=(R.d[i[0]]+R.d[i[-1]])/2;span=(mid-170,mid+170);must|={round(span[0],2),round(span[1],2)};F=[f for f in F if not span[0]<f<span[1]]+list(span)
    F=sorted(f for f in F if 0<f<R.L);G_=[]
    for f in F:
        if G_ and f-G_[-1]<9:
            if round(f,2) in must: G_[-1]=f
            continue
        G_.append(f)
    cs=cuts(R,G_,230 if R.cls=='e' else 170);
    if span: cs=[c for c in cs if not(span[0]+1<c<span[1]-1)]
    while True:
        add_=[]
        for a0,b0 in zip(cs[:-1],cs[1:]):
            if span and abs(a0-span[0])<2: continue
            k=(R.d>a0+8)&(R.d<b0-8)
            if b0-a0>34 and k.any():
                er=np.abs(R.y[k]-np.interp(R.d[k],[a0,b0],[R.yat(a0),R.yat(b0)]))
                if up[k].any() and er.max()>(.8 if R.cls=='e' else .5): add_.append(float(R.d[k][er.argmax()]))
        if not add_: break
        cs=sorted(cs+add_)
    ov=over(R.P)
    for s0,s1 in zip(cs[:-1],cs[1:]):
        if s1-s0<1.5: continue
        a_,b_,c_=bez(R,s0,s1);m=(s0+s1)/2;u_=bool(up[int(np.abs(R.d-m).argmin())]);o=dict(a=a_,b=b_,width=R.w)
        if c_ is not None: o['curve']=c_
        if R.sw: o['sidewalk']=R.sw
        if R.kind: o['kind']=R.kind
        if R.one: o['oneway']=1
        if R.lanes: o['lanes']=R.lanes
        for x_ in('girder','swStyle'):
            if x_ in R.extra: o[x_]=R.extra[x_]
        if u_:
            i0,i1=np.searchsorted(R.d,[s0,s1]);wet=ov[i0:i1+1].any()
            if R.cls in 'sb' or wet: o['bridge']=True
            o['elevA']=1;o['elevB']=1;lift=.05 if R.cls=='r' else 0;o['deckA']=round(R.yat(s0)+lift,2);o['deckB']=round(R.yat(s1)+lift,2)
            if R.cls in 'sb': o['railing']=True
            if sty and sty!='cable' and ov[i0:i1+1].mean()>.6 and s1-s0>40: o['bridgeStyle']=sty
            if span and abs(s0-span[0])<2: o['bridgeStyle']='cable'
        nw=''.join(sorted({w[2] for w in Wn if w[0]<m<w[1]}))
        if R.cls=='r' and (m<R.ld[0] or m>R.L-R.ld[1]): nw='LR'
        if nw and u_: o['noWall']=nw
        if R.cls in 'er' or u_: o['crosswalkA']=o['crosswalkB']=o['signalA']=o['signalB']='F'
        OUTR.append((R.name,o))
def fm2(o):
    d={k:v for k,v in o.items() if not(k.startswith('crosswalk') or k.startswith('signal') or k.startswith('deck'))};s=fmt(d)[:-2]
    for k in('deckA','deckB'):
        if k in o: s+=f', {k}: {o[k]:g}'
    for k in('crosswalkA','signalA','crosswalkB','signalB'):
        if k in o: s+=f', {k}: false'
    return s+' }'
for R in RD.values(): emit(R)
for i,L_ in OSP.items():   # 옛 다리에 램프가 붙는 자리: 난간을 튼다
    r=old[i];RM.add(i);a,b=np.array(r['a'],float),np.array(r['b'],float);n_=np.hypot(*(b-a));ts=sorted({0.,1.}|{x for t,_,c,_k in L_ for x in(max(0,t-20/n_),t,min(1,t+20/n_))})
    ts=[t for j,t in enumerate(ts) if j in(0,len(ts)-1) or(t*n_>6 and (1-t)*n_>6)]
    for u,v in zip(ts[:-1],ts[1:]):
        if (v-u)*n_<2: continue
        o={k:x for k,x in r.items() if k not in('a','b','deckA','deckB')};m=(u+v)/2
        pt=lambda t:next((c for t_,_,c,_k in L_ if abs(t_-t)<1e-9),tuple(r['a']) if t==0 else tuple(r['b']) if t==1 else tuple(a+(b-a)*t))
        nw=''.join(sorted({sd for t,sd,_,_k in L_ if abs(t-m)*n_<20.5}));o.update(a=pt(u),b=pt(v),deckA=round(r['deckA']+(r['deckB']-r['deckA'])*u,2),deckB=round(r['deckA']+(r['deckB']-r['deckA'])*v,2))
        if nw: o['noWall']=nw
        NEW.append(o)
for o in NEW: OUTR.append(('옛 길',o))
for r in ND:   # 나들목 길
    Pc=r['Pc'];ps=[Pc[0],r['s0'],r['b']];o=dict(width=8,lanes=2)
    if r['side']=='Y': ps=[Pc[-1],r['b']]
    for a,b in zip(ps[:-1],ps[1:]): OUTR.append(('나들목',dict(a=a,b=b,**o)))
    if r['link'] and r['link'][0]>6: OUTR.append(('나들목',dict(a=r['b'],b=r['link'][1],**o)))
json.dump(dict(new=[fm2(o) for _,o in OUTR],rm=[[old[i]['a'],old[i]['b']] for i in sorted(RM)]),open('out_roads_h.json','w'),ensure_ascii=False)
from collections import Counter
print('도로 줄',len(OUTR),Counter((RD[k].cls if k in RD else k) for k,_ in OUTR),Counter(k for k,_ in OUTR).most_common(12))
# 새 본선과 부딪히는 남은 옛 길
for i,l in oldL:
    for k in MAIN:
        if l.crosses(RD[k].line) and not old[i].get('elevA') and not old[i].get('deckA'): print('본선에 걸친 옛 길',i,k,old[i].get('kind'),raw2h(np.array([old[i]['a'],old[i]['b']],float)).round().tolist())
pickle.dump(dict(RD=RD,J=J,ND=ND,RAMPS=RAMPS,K0=K0,KW=KW_,W0=W0,WE=WE_,KE=KE,RM=RM),open('net_h.pkl','wb'))

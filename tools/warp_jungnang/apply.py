# 이동장을 게임 자료에 쓴다: python3 apply.py  (한 번만! 다시 돌리면 두 번 옮겨진다 — README)
import json,re,os,sys
from field import *
import shapely
from shapely.geometry import Polygon,Point,LineString,MultiPolygon
from shapely.ops import unary_union
from shapely import STRtree
MR=os.path.join(H,'../make_riverside')
f2=lambda p:f'[{r1(p[0]):g}, {r1(p[1]):g}]'
def put(l,k,v): return re.sub(rf'(\b{k}: )\[{num}, {num}\]',lambda m:m[1]+f2(v),l,count=1)
def deck(l,k,v): return re.sub(rf'(\b{k}: )-?[\d.]+',lambda m:m[1]+f'{round(v,2):g}',l,count=1)
DK={(2726.7,492.4):-45.9}                                  # 성동교: 간선도로 위 높이를 지킨다
out={};jnew=[];jbike=[];moved=[]
for i,s in S.items():
    l=s['l']
    if i in NEW:
        e,parts=NEW[i];da=re.search(r'deckA: (-?[\d.]+)',l);db=re.search(r'deckB: (-?[\d.]+)',l);ls=[]
        for u,v,a_,b_,c in parts:
            q=l
            if e: u,v,a_,b_=1-v,1-u,b_,a_
            q=put(put(q,'a',a_),'b',b_)
            if c is None: q=re.sub(r' curve: \[[^\]]*\],','',q)
            elif s['c']: q=put(q,'curve',c)
            else: q=re.sub(r'(width: [\d.]+,)',lambda m:m[1]+f' curve: {f2(c)},',q,count=1)
            if da and len(parts)>1: d0,d1=float(da[1]),float(db[1]);q=deck(deck(q,'deckA',d0+(d1-d0)*u),'deckB',d0+(d1-d0)*v)
            if len(parts)>1 and not q.rstrip().endswith(',') and '//' not in q: q=q.rstrip()+','
            ls.append(q)
        out[i]=ls
    elif s['j'] and s['bike']: out[i]=[put(put(put(l,'a',sh(s['a'])),'b',sh(s['b'])),'curve',sh(s['c'])) if s['c'] else put(put(l,'a',sh(s['a'])),'b',sh(s['b']))]
    else:
        pa,pb=ends(s)
        if not (i in free or pa in SET or pb in SET or s['a'] in D or s['b'] in D): continue
        if '서울숲]' in l: continue                          # make_seoulsup이 다시 놓는다
        z_=np.zeros(2);ga=D.get(pa,D.get(s['a'],z_));gb=D.get(pb,D.get(s['b'],z_))
        q=put(put(l,'a',np.add(s['a'],ga)),'b',np.add(s['b'],gb))
        if s['c']: q=put(q,'curve',np.add(s['c'],(ga+gb)/2))
        if s['na']: q=put(q,'nodeA',np.add(s['na'],ga))
        if s['nb']: q=put(q,'nodeB',np.add(s['nb'],gb))
        for k,p in(('deckA',pa),('deckB',pb)):
            if p in DK: q=deck(q,k,DK[p])
        out[i]=[q]
    if s['j']: (jbike if s['bike'] else jnew).extend(out[i])
    a=np.array([bz(s['a'],s['b'],s['c'],t) for t in np.linspace(0,1,9)]);G0=lambda p,q:np.asarray(D.get(p,D.get(q,np.zeros(2))),float);moved.append((LineString(a),s,G0(ends(s)[0],s['a']),G0(ends(s)[1],s['b'])))
# 버스정류장: 옮긴 길 가장자리에 선 것만 길을 따라 옮긴다
TR=STRtree([m[0] for m in moved]);other=[LineString([bz(s['a'],s['b'],s['c'],t) for t in np.linspace(0,1,9)]) for i,s in S.items() if i not in out];TO=STRtree(other);nb=0
p0=next(i for i,l in enumerate(L) if l.startswith('export const PLACES'))
for i in range(p0,i0):
    l=L[i]
    if '버스정류장' not in l: continue
    m=re.search(r' x: (-?[\d.]+), z: (-?[\d.]+)',l)
    if not m: continue
    p=Point(float(m[1]),float(m[2]));k=TR.nearest(p);g,s,da,db=moved[k];d=g.distance(p)
    if d>s['w']/2+22 or other[TO.nearest(p)].distance(p)<d-1: continue
    t=g.project(p,normalized=True);v=(sh(s['a'])-s['a']) if s['bike'] else (da*(1-t)+db*t)
    if np.hypot(*v)<.5: continue
    L[i]=l.replace(m[0],f' x: {r1(p.x+v[0]):g}, z: {r1(p.y+v[1]):g}',1);nb+=1
T=[]
for i,l in enumerate(L): T+=out.get(i,[l])
open(os.path.join(R,'map_data.js'),'w',encoding='utf8').write('\n'.join(T))
key=lambda l:list(pt('a',l)+pt('b',l));strip_=lambda l:re.sub(r',?\s*(//.*)?$','',l.strip()).rstrip(',')
json.dump([key(l) for l in jnew+jbike],open(os.path.join(MR,'placed_j.json'),'w'))
ro=json.load(open(os.path.join(MR,'out_roads_j.json')));ro['new']=[strip_(l) for l in jnew];json.dump(ro,open(os.path.join(MR,'out_roads_j.json'),'w'),ensure_ascii=False);json.dump([strip_(l) for l in jbike],open(os.path.join(MR,'out_bike_j.json'),'w'),ensure_ascii=False)
print('도로 줄',len(out),'→',sum(len(v) for v in out.values()),'정류장',nb)
# ── 물길·둔치 ──
p=os.path.join(R,'river_data.js');T=open(p,encoding='utf8').read();a=T.index('export const RIVERS');b=T.index('[',a);e=T.rindex(']');A=json.loads(re.sub(r',\s*\]$',']',re.sub(r'(?m)^\s*//.*$','',T[b:e+1])))
JP=[];VT=[]
for r in A:
    if r.get('jn')!=1 or r.get('vw'): continue      # vw = 워커힐 앞 한강 물(이미 브이월드 자리)
    q=np.array(r['p']).reshape(-1,3)
    for v in q: v[:2]=sh(v[:2])
    r['p']=[x for v in q for x in(r1(v[0]),r1(v[1]),round(float(v[2]),2))];JP.append(Polygon(q[:,:2]).buffer(0));VT.append(q)
JZ=unary_union(JP).buffer(.3);shapely.prepare(JZ);n_=0
for r in A:                                                # 지류 어귀는 200 raw에 걸쳐 따라간다
    if r.get('jn') or r['n'] not in('우이천','당현천'): continue
    q=np.array(r['p']).reshape(-1,3);w=np.clip(1-shapely.distance(JZ,shapely.points(q[:,0],q[:,1]))/200,0,1)
    if w.max()<=0: continue
    q[:,:2]+=SH*(w*w*(3-2*w))[:,None];r['p']=[x for v in q for x in(r1(v[0]),r1(v[1]),round(float(v[2]),2))];n_+=1
# 비켜 간 본선 밑에 길터를 더 깐다
VT=np.vstack(VT);from scipy.spatial import cKDTree
kt=cKDTree(VT[:,:2]);allw=unary_union([Polygon(np.array(r['p']).reshape(-1,3)[:,:2]).buffer(0) for r in A if r['n'] in('중랑천','우이천','당현천','청계천')]);BED=[]
for i,(e_,parts) in NEW.items():
    s=S[i];
    if min(s['a'][0],s['b'][0])<2640 and s['a'][1]>0: continue
    da=re.search(r'deckA: (-?[\d.]+)',s['l']);db=re.search(r'deckB: (-?[\d.]+)',s['l'])
    if not da: continue
    for u,v,a_,b_,c in parts:
        d0,d1=float(da[1]),float(db[1]);d0,d1=(d1,d0) if e_ else (d0,d1);ya,yb=d0+(d1-d0)*u,d0+(d1-d0)*v;G=LineString([bz(a_,b_,list(c) if c is not None else None,t) for t in np.linspace(0,1,7)])
        lv=VT[kt.query([a_,b_])[1],2]
        if max(ya-lv[0],yb-lv[1])>5: continue
        g=G.buffer(s['w']/2+4,cap_style=2).difference(allw.buffer(.2)).buffer(-.8).buffer(.8)
        for h in (g.geoms if hasattr(g,'geoms') else [g]):
            if h.geom_type!='Polygon' or h.area<50: continue
            co=np.array(h.simplify(.2).exterior.coords)[:-1];pp=[]
            for x,z in co: t=G.project(Point(x,z),normalized=True);pp+=[r1(x),r1(z),round(ya+(yb-ya)*t-2.75,2)]
            mid=(co+np.roll(co,-1,0))/2;ew=''.join('0' if allw.distance(Point(*q))<1.2 or G.distance(Point(*q))<s['w']/2+3 else '1' for q in mid);BED.append(dict(n='중랑천',k='b',wide=0,jn=1,p=pp,ew=ew))
k=max(i for i,r in enumerate(A) if r.get('jn')==1)+1;k0=next(i for i,r in enumerate(A) if r.get('jn')==1);A[k0:k0]=BED
open(p,'w',encoding='utf8').write(T[:b]+'[\n'+',\n'.join(json.dumps(r,ensure_ascii=False,separators=(',',':')) for r in A)+'\n]'+T[e+1:]);print('지류 조각',n_,'새 길터',len(BED))
rv=json.load(open(os.path.join(MR,'out_riv_j.json')));rv['add']=[r for r in A if r.get('jn')==1 and not r.get('vw')];json.dump(rv,open(os.path.join(MR,'out_riv_j.json'),'w'),ensure_ascii=False)
# ── 산책로·운동장 ──
def sp(P,st): return [r1(c) if k%st<2 else c for k in range(0,len(P)) for c in [float((sh(P[k-k%st:k-k%st+2])[k%st]) if k%st<2 else P[k])]]
PK=os.path.join(MR,'out_park_j.json');o=json.load(open(PK));p=os.path.join(R,'riverside_data.js');t=open(p,encoding='utf8').read()
D={kk:json.loads(v) for kk,v in re.findall(r'export const (\w+) = (\[.*?\]);\n',t,re.S)};nm=lambda v:json.loads(json.dumps(v),parse_int=float)
mv={'WALKS':lambda r:{**r,'p':sp(r['p'],2)},'EDGES':lambda q:sp(q,2),'COURTS':lambda r:[r1(v) for v in sh(r[:2])]+r[2:],'PEDS':lambda r:{**r,'p':sp(r['p'],3)}}
# 중랑천(j)이 만든 줄만 찾아 바꾼다 — 다른 작업이 고친 한강 줄은 건드리지 않는다
for kk,f in mv.items():
    L=D[kk];N=[nm(x) for x in L];miss=0
    for j,r in enumerate(o[kk]):
        new=f(r)
        try: L[N.index(nm(r))]=new
        except ValueError: miss+=1
        o[kk][j]=new
    print(kk,'옮김',len(o[kk])-miss,'못 찾음',miss)
json.dump(o,open(PK,'w'),ensure_ascii=False)
t=t[:t.index('export const')]+''.join(f'export const {kk} = '+json.dumps(v,ensure_ascii=False,separators=(',',':')).replace('},{','},\n{')+';\n' for kk,v in D.items())
open(p,'w',encoding='utf8').write(t)

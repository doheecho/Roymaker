#!/usr/bin/env python3
"""layout.py가 만든 out_pieces.json → river_data.js(물·하류 둔치)와 cheonggye_data.js(산책로·화단·길가 땅).
river_data.js를 make_rivers.py로 다시 만들었으면 이걸 한 번 더 돌린다(청계천 줄을 갈아 끼운다)."""
import json,re,os
import numpy as np, shapely
from layout import *
R='../../river_data.js';src=open(R,encoding='utf8').read().split('\n')
P=json.load(open('out_pieces.json'))
# 우리가 새로 만든 구간을 덮는 띠(옛 조각을 잘라 낼 자리)
S=np.arange(60,NATEND+1,10);N_=[pt(v,-(at(v)['WN']+60)) for v in S];S_=[pt(v,at(v)['WS']+60) for v in S]
zone=shapely.make_valid(shapely.Polygon(N_+S_[::-1]))
out=[];cut=0
for l in src:
    if '"n":"청계천"' in l:
        if '"cg":2' in l: continue
        r=json.loads(l.rstrip().rstrip(','));p=np.array(r['p']).reshape(-1,3);g=shapely.make_valid(shapely.Polygon(p[:,:2]))
        if not g.intersects(zone):
            if g.area<3000 and g.distance(zone)<1: continue
            out.append(l);continue
        d=g.difference(zone);cut+=1
        for q in getattr(d,'geoms',[d]):
            if q.geom_type!='Polygon' or q.area<30 or (q.area<3000 and q.distance(zone)<1): continue
            c=np.array(q.exterior.coords)[:-1];v=[];ew=''
            for k,(x,y) in enumerate(c):
                i=np.argmin(((p[:,:2]-(x,y))**2).sum(1));v+=[round(float(x),1),round(float(y),1),float(p[i,2])]
            for k in range(len(c)):
                m=(c[k]+c[(k+1)%len(c)])/2;ew+='0' if zone.distance(shapely.Point(*m))<.6 else (r['ew'][int(np.argmin([shapely.LineString([p[j,:2],p[(j+1)%len(p),:2]]).distance(shapely.Point(*m)) for j in range(len(p))]))])
            out.append(json.dumps(dict(r,p=v,ew=ew),ensure_ascii=False,separators=(',',':'))+',')
        continue
    out.append(l)
i=next(i for i,l in enumerate(out) if 'export const RIVERS' in l)
new=[json.dumps({'n':'청계천','k':q['k'],'wide':0,'p':q['p'],'ew':q['ew'],'cg':2},ensure_ascii=False,separators=(',',':'))+',' for q in P if q['k'] in 'wb']
open(R,'w',encoding='utf8').write('\n'.join(out[:i+1]+new+out[i+1:]))
BAND={'청계천 둔치':1,'청계천 화단':2,'청계천로 터':3,'청계천 비탈':0}
rows=[]
for q in P:
    if q['k'] in 'wb': continue
    b=BAND[q['n']]
    if q['n']=='청계천 화단' and q.get('gap'): b=4
    s0=proj(q['p'][:2])[0];t=1 if 2290<s0<2800 else 0
    rows.append(json.dumps({'n':q['n'],'b':b,'t':t,'p':[round(v,1) if k%3<2 else round(v,2) for k,v in enumerate(q['p'])],'ew':q['ew']},ensure_ascii=False,separators=(',',':'))+',')
# 산책로 사람 길(물가 걷는 길 가운데)
paths=[]
for sd in 'NS':
    for a0 in range(160,END-20,400):
        L_=[]
        for v in range(a0,min(a0+401,END-10),20):
            qv=at(v);e=qv['a'] if sd=='N' else qv['b'];w=lowW(sd,v);u=sg[sd]*(e+w-(3.3 if sd=='N' else 2))
            L_+=[*pt(v,u),round(float(qv['L']+1),2)]
        paths.append({'w':4 if sd=='N' else 2.6,'p':L_})
open('../../cheonggye_data.js','w',encoding='utf8').write('''// 자동 생성 — tools/make_cheonggyecheon(layout.py → apply_river.py). 손으로 고치지 않는다.
// 청계천 도심 구간의 산책로 둔치(b1)·화단(b2)·길가 땅(b3)·계단과 경사로 자리(b4)·하류 비탈(b0). p: [x, z, 땅 높이, …] (raw), t: 1 = 분홍빛 돌벽
export const CG_PIECES = [
'''+'\n'.join(rows)+'''
];
// 산책로를 걷는 사람 길: w 폭, p [x, z, 높이, …]
export const CG_PATHS = [
'''+'\n'.join(json.dumps(p,separators=(',',':'))+',' for p in paths)+'''
];
''')
print('자른 옛 조각',cut,'새 물·둔치',len(new),'띠',len(rows),'길',len(paths))

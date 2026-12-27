#!/usr/bin/env python3
"""청계천 모델 자리(PLACES) — out_places_*.json을 map_data.js에 넣는다(같은 번호 줄은 갈아 끼운다)."""
import json,re,os
MD='../../map_data.js';s=open(MD,encoding='utf8').read()
rows=[];
for f,base in (('out_places_walk.json',1200),('out_places_bridge.json',1240)):
    if os.path.exists(f):
        for i,p in enumerate(json.load(open(f))): rows.append((base+i,p))
for i,p in rows:
    l=re.search(r'\n[^\n]*\{ id: %d, [^\n]*'%i,s)
    if l:
        assert '청계천' in l[0] or '청계광장' in l[0] or 'make_cheong' in l[0] or p['name'] in l[0],('번호가 겹친다',i,l[0])
        s=s.replace(l[0],'',1)
new='\n'.join('  { id: %d, name: "%s", floors: 1, type: "기타", x: %g, z: %g,%s model: "models/place_%s.glb", rotationDeg: 0, terrain: "baked" },'%(i,p.get('label',p['name']),round(p['x'],1),round(p['z'],1),'' if p.get('show') else ' noLabel: true,',p['name']) for i,p in rows)
k=s.index('export const PLACES');e=s.index('\n];',k);s=s[:e]+'\n'+new+s[e:]
open(MD,'w',encoding='utf8').write(s);print(len(rows),'곳')

# 미리보기 장면 목록(view.mjs용): python3 scene.py 출력폴더
import sys, json; from ground import *
O = sys.argv[1]; M = os.path.abspath(ROOT + 'models') + '/'; L = [dict(f=f'{O}/{n}.glb', x=OX, y=0, z=OZ, rot=0, s=S) for n in ('danji', 'shops', 'signs')]
for k, (x, z, r, s) in APT.items():
    f = M + f'place_서울숲삼부{k}.glb'
    if os.path.exists(f): L.append(dict(f=f, x=x, y=HB[k], z=z, rot=r, s=s))
for k, (x, z, r, s) in SHP.items(): f = {'블루라군': O + '/lagoon.glb'}.get(k); f = f if f and os.path.exists(f) else M + f'place_{k}.glb'; L.append(dict(f=f, x=x, y=HB[k], z=z, rot=r, s=s))
L.append(dict(f=M + 'place_왕십리역_비트플렉스.glb', x=1943.9, y=-39.3, z=-1220.7, rot=.1, s=1.5)); print(json.dumps(L, ensure_ascii=False))

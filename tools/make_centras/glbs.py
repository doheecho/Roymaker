# 동 GLB를 게임에 넣을 파일로: python3 glbs.py 받은GLB폴더 [동…]   NODE_DIR = node_modules가 있는 폴더, PREP=폴더면 손질만 해서 그 폴더에(압축 안 함)
import sys, os, subprocess, shutil, json
from layout import *
SRC, only = sys.argv[1], sys.argv[2:]; ND = os.environ.get('NODE_DIR', ROOT); PRE = os.environ.get('PREP')
def node(f, *a): p = os.path.join(ND, '_c_' + os.path.basename(f)); shutil.copy(f, p); subprocess.run(['node', p, *map(str, a)], check=True, cwd=ND); os.remove(p)
WJ = json.load(open(os.path.join(HERE, 'warp.json')))
for k in only or BB:
    f = os.path.join(SRC, f'센트라스{k}.glb'); t = os.path.join(ND, '_c.glb'); node(HERE + '/prep.mjs', f, t, POD.pattern if k in TOWER + WING else '', *STRETCH[k], *([json.dumps(dict(n=WJ[k], a=[*np.linalg.inv(np.array([[M[1][0], M[2][0]], [M[1][1], M[2][1]]])).ravel()], o=[PL[k][0] - M[0][0], PL[k][1] - M[0][1]], s=S, m=M[2]))] if k in WJ else []))
    if PRE: os.makedirs(PRE, exist_ok=True); shutil.copy(t, f'{PRE}/{k}.glb')
    else: node(HERE + '/../make_byeoksan/pack.mjs', t, ROOT + f'models/place_센트라스{k}.glb')
    os.remove(t)

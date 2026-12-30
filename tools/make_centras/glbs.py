# 동 GLB를 게임에 넣을 파일로: python3 glbs.py 받은GLB폴더 [동…]   NODE_DIR = node_modules가 있는 폴더, PREP=폴더면 손질만 해서 그 폴더에(압축 안 함)
import sys, os, subprocess, shutil, json
from layout import *
SRC, only = sys.argv[1], sys.argv[2:]; ND = os.environ.get('NODE_DIR', ROOT); PRE = os.environ.get('PREP')
def node(f, *a): p = os.path.join(ND, '_c_' + os.path.basename(f)); shutil.copy(f, p); subprocess.run(['node', p, *map(str, a)], check=True, cwd=ND); os.remove(p)
for k in only or BB:
    f = os.path.join(SRC, f'센트라스{k}.glb'); t = os.path.join(ND, '_c.glb'); node(HERE + '/prep.mjs', f, t, POD.pattern if k in TOWER + WING else '', *STRETCH[k])
    if PRE: os.makedirs(PRE, exist_ok=True); shutil.copy(t, f'{PRE}/{k}.glb')
    else: node(HERE + '/../make_byeoksan/pack.mjs', t, ROOT + f'models/place_센트라스{k}.glb')
    os.remove(t)

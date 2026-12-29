# 받은 동 GLB 15개 → 가로·세로 배율을 굽고 압축해 models/에 넣는다: NODE_DIR=… python3 glbs.py 받은GLB폴더 [101 …]
import sys, os, subprocess, shutil
from layout import *
SRC, only = sys.argv[1], sys.argv[2:]; ND = os.environ.get('NODE_DIR', ROOT); MD = ROOT + 'models/'
def node(f, *a): p = os.path.join(ND, '_t_' + os.path.basename(f)); shutil.copy(f, p); subprocess.run(['node', p, *map(str, a)], check=True, cwd=ND); os.remove(p)
for k in only or list(PL): t = os.path.join(ND, '_t.glb'); shutil.copy(os.path.join(SRC, k + '.glb'), t); node(HERE + '/stretch.mjs', t, t, round(SC[k] / SCY, 4)); node(HERE + '/../make_byeoksan/pack.mjs', t, f'{MD}place_왕십리풍림아이원{k}.glb'); os.remove(t)

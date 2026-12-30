# 받은 동 GLB 7개와 정문 → 101동은 옛 상가를 덜어 내고, 가로·세로 배율(fit.json)을 굽고 압축해 models/에 넣는다: NODE_DIR=… python3 glbs.py 받은GLB폴더 [101 …]
import sys, os, subprocess, shutil
from layout import *
SRC, only = sys.argv[1], sys.argv[2:]; ND = os.environ.get('NODE_DIR', ROOT); MD = ROOT + 'models/'
def node(f, *a): p = os.path.join(ND, '_t_' + os.path.basename(f)); shutil.copy(f, p); subprocess.run(['node', p, *map(str, a)], check=True, cwd=ND); os.remove(p)
for k in only or list(PL):
    t = os.path.join(ND, '_t.glb'); shutil.copyfile(os.path.join(SRC, k + '.glb'), t)
    if k == '101': node(HERE + '/clip101.mjs', t, t, HERE + '/foot.json', 10.5)
    node(HERE + '/../make_pungnim/stretch.mjs', t, t, round(SC[k] / SCY, 4)); node(HERE + '/../make_byeoksan/pack.mjs', t, f'{MD}place_왕십리자이{k}.glb'); os.remove(t)

# 동·정문 GLB를 게임에 넣을 파일로: python3 glbs.py 받은GLB폴더 [이름…]   NODE_DIR = node_modules가 있는 폴더, PREP=1이면 손질만 해서 /home/claude/work/pk2에
import sys, os, subprocess, shutil
from ground import *
SRC, only = sys.argv[1], sys.argv[2:]; ND = os.environ.get('NODE_DIR', ROOT); PRE = os.environ.get('PREP')
def node(f, *a): p = os.path.join(ND, '_t2_' + os.path.basename(f)); shutil.copy(f, p); subprocess.run(['node', p, *map(str, a)], check=True, cwd=ND); os.remove(p)
MALLRE = r'^(L1_TenshillMall|Mall\d*F?_|Mall_|Mall20\d)'
for k in only or [*BB, '정문2']:
    f = os.path.join(SRC, k + '.glb'); t = os.path.join(ND, '_t2.glb'); node(HERE + '/prep.mjs', f, t, MALLRE if k in ('201', '202', '203', '204', '205') else '', *STRETCH.get(k, (1, 1)))
    if PRE: os.makedirs('/home/claude/work/pk2', exist_ok=True); shutil.copy(t, f'/home/claude/work/pk2/{k}.glb')
    else: node(HERE + '/../make_byeoksan/pack.mjs', t, ROOT + 'models/place_텐즈힐' + ('2정문' if k == '정문2' else k) + '.glb')
    os.remove(t)

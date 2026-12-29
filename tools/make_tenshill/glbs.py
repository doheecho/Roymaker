# 동·학교·교회·문주 GLB를 게임에 넣을 파일로 만든다: python3 glbs.py 받은GLB폴더 [이름…]   (NODE_MODULES가 있는 폴더에서 node를 돌린다: NODE_DIR)
import sys, os, subprocess, json, shutil
from ground import *
SRC, only = sys.argv[1], sys.argv[2:]; ND = os.environ.get('NODE_DIR', ROOT); MD = ROOT + 'models/'
OUTN = {'116+117': '텐즈힐116_117', '숭신초': '숭신초', '청계열린교회': '청계열린교회', '정문': '텐즈힐정문', '후문': '텐즈힐후문'}
def node(f, *a): p = os.path.join(ND, '_t_' + os.path.basename(f)); shutil.copy(f, p); subprocess.run(['node', p, *map(str, a)], check=True, cwd=ND); os.remove(p)
def clippoly(k):                                         # 상가 밑동을 GLB 자리(m)로 되돌린 네모(조금 넓게)
    q = POD[k]; p, r = np.array(D(*q[0])), np.array(D(*q[3])); u = (r - p) / np.hypot(*(r - p)); n = np.array((-u[1], u[0])) * 3; w = Polygon([p - u * 2, r + u * 2, r + u * 2 + n, p - u * 2 + n]); g = PODG[k].buffer(.35, join_style=2).union(w); c = [turn((x - PL[k][0], z - PL[k][1]), -ROT[k]) for x, z in g.exterior.coords]; return [[round(a / S / SC[k], 2), round(b / S / SC[k], 2)] for a, b in c], round((PTOP - LIFT[k]) / SC[k] + .02, 2)
if __name__ == '__main__':
    for k in only or list(PL):
        f = os.path.join(SRC, k + '.glb'); o = MD + 'place_' + OUTN.get(k, '텐즈힐' + k) + '.glb'; t = os.path.join(ND, '_t.glb'); shutil.copy(f, t)
        if k in POD: q, top = clippoly(k); node(HERE + '/clip.mjs', t, t, json.dumps(q), top); os.path.isdir('/home/claude/work/pk') and shutil.copy(t, f'/home/claude/work/pk/{k}.glb')
        if k in STRETCH: node(HERE + '/stretch.mjs', t, t, STRETCH[k])
        node(HERE + '/../make_byeoksan/pack.mjs', t, o); os.remove(t)

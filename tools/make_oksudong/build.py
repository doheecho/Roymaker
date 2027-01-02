# 옥수동 블록 GLB 만들기: python3 build.py 나올폴더   (동마다 하나, 집 묶음, 큰 건물, 바닥 9장, 간판)
import sys, os, json
from signs import *            # 간판이 먼저(1층 가게 집을 정한다)
import site as _; import importlib.util as iu
_s = iu.spec_from_file_location('oksite', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'site.py')); ST = iu.module_from_spec(_s); _s.loader.exec_module(ST)
OUT = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/w/o'; os.makedirs(OUT, exist_ok=True); MAN = []
def out(M, name, ori, y, title): t, b = M.save(f'{OUT}/place_옥수동_{name}.glb', '옥수동_' + name); MAN.append(dict(f=f'place_옥수동_{name}', n=title, x=float(OX + ori[0] * S), z=float(OZ + ori[1] * S), h=float(y), tris=int(t), bytes=int(b)))
GN = {'E': '한림말집', 'M': '학교옆집', 'S': '한림말길집', 'W': '독서당로39길집', 'N': '독서당로집', 'X': '둘레집'}
LN = {'lm': '옥정중학교', 'el': '옥정초등학교', 'mid': '독서당로건물'}
if __name__ == '__main__':
    PADH = {n: h for n, g, h, m in PD}
    for n in TW.T: M, c, h = TW.build(n); out(M, n, c, h, n)
    for k, M in build_groups().items(): out(M, GN[k], (0, 0), 0, GN[k])
    for k, M in all_lm().items(): out(M, LN.get(k, k), (0, 0), 0, LN.get(k, k))
    ST.build_site()
    for (i, j), M in ST.TILE.items(): out(M, f'바닥{i}{j}', (M.o[0], M.o[2]), 0, f'바닥{i}{j}')
    out(SG, '간판', (0, 0), 0, '간판')
    json.dump(dict(man=MAN, names=NAMES), open(OUT + '/manifest.json', 'w'), ensure_ascii=False, indent=0); print(len(MAN), sum(m['tris'] for m in MAN), sum(m['bytes'] for m in MAN) // 1024, 'KB')

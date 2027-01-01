# 신당동 삼성아파트 모델 — python3 build.py 출력폴더 [t=동만|d=땅만] → t101~t117·danji·signs .glb (공통 함수는 make_haengdang/build.py 앞부분을 쓴다)
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
_hd = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_haengdang/build.py'), encoding='utf8').read()
_hd = _hd[:_hd.index("exec(open(os.path.join(HERE, 'landmarks.py')")].replace("exec(_g); exec(", "_g = _g.replace(\"'conc' if ea[i] - ha[i] > 1.2\", \"wmat(p) if ea[i] - ha[i] > 1.2\").replace(\"else 'conc', lo[0]\", \"else wmat(p), lo[0]\"); exec(_g); exec(", 1)
def wmat(p):                                            # 옹벽 무늬: 길가는 켜쌓은 자연석, 안쪽은 무늬 콘크리트
    return 'lstone' if SITE.exterior.distance(Point(p)) < 3.5 else 'expc'
exec(_hd); import blds
def lab(w, k, c, y0, h, o=.06): v = btex.b.SIGNS[k]; b = h * v[0] / v[1]; p, q = w.P(c - b / 2, o, 0), w.P(c + b / 2, o, 0); sign(k, (p[0], p[2]), (q[0], q[2]), y0, y0 + h, 0)      # 바꿀 수 있는 간판은 간판 GLB로 모인다
exec(open(os.path.join(HERE, 'tower.py'), encoding='utf8').read())
MODE = sys.argv[2] if len(sys.argv) > 2 else ''
if MODE != 'd': apts()
if MODE != 't': exec(open(os.path.join(HERE, 'yard.py'), encoding='utf8').read())
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt if k != 'logo' else '아파트 옆벽', cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
if not MODE: out('signs', 'SsaptSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))

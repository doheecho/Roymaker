# 응봉동 신동아 · 금호현대 · 대림2차 · 행당동 신동아 — python3 build.py 출력폴더 [dong land shops signs 중 일부]
# 동 24개는 GLB 하나씩(D_*.glb), 땅은 단지별 셋(land_A·H·B), 상가·교회 따로, 글자·로고는 signs.glb 하나
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE0); sys.path.append(os.path.join(HERE0, '../make_xi'))
import btex; sys.path.insert(0, HERE0)      # make_xi/tex.py가 앞에 끼워 넣은 폴더보다 먼저
from kit import *; import kit, ground as GR
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.clear(); MASK.update(btex.MASKS); OUTD = os.path.abspath(sys.argv[1]); os.makedirs(OUTD + '/ctx', exist_ok=True); WHAT = set(sys.argv[2:]) or {'dong', 'land', 'shops'}
V3 = lambda p, y: (X(p[0]), y, Z(p[1])); ys = lambda P: gha([p[0] for p in P], [p[1] for p in P]); FOOT = GR.FOOT; SIGNQ, SQ = [], []; _q = random.Random(7)
_ts = open(os.path.join(HERE0, '../make_tenshill/build.py'), encoding='utf8').read(); exec(_ts[_ts.index('class Wall:'):_ts.index('def recess(')])
_by = open(os.path.join(HERE0, '../make_byeoksan/build.py'), encoding='utf8').read(); exec(_by[_by.index('def along('):_by.index('def rims():')])
CEN = {}
def out(name, root, c=None, ctx=False):                 # c = 원점(모델 m). ctx: 옮기기 전 것을 간판 편집기 배경으로 남긴다
    if ctx: save(os.path.join(OUTD, 'ctx', name + '.glb'), root)
    if c is not None:
        for m in G: G[m][0][:] = [(p[0] - c[0], p[1] - c[1], p[2] - c[2]) for p in G[m][0]]
    save(os.path.join(OUTD, name + '.glb'), root); G.clear()
def outc(name, root, x, y):                             # 자리(sky px)를 원점으로 옮겨 저장. 높이는 그대로 둔다
    q = r1_(D(x, y)); CEN[name] = q; out(name, root, (X(q[0]), 0, Z(q[1])), True)
def sgn(k, part, p, n, w, h): SQ.append((k, float(p[0]), float(p[1]), float(p[2]), float(w), float(h), float(n[0]), float(n[1]), part))      # p = 아래 가운데
exec(open(os.path.join(HERE0, 'tower.py'), encoding='utf8').read())
for k, t in TW.items():
    SIGNQ.clear(); G.clear(); tower(k, t); ox, oy, oz = X(t['c_'][0]), Y(t['h']), Z(t['c_'][1])
    for key, _, p, n, w, h in SIGNQ: sgn(key, btex.SHOP[t['c']], (p[0] + ox, p[1] + oy, p[2] + oz), n, w, h)
    if 'dong' in WHAT:
        full = {m: tuple(list(v) for v in q) for m, q in G.items()}; out('D_' + k, 'Dong_' + k); G.update(full)
        for m in G: G[m][0][:] = [(p[0] + ox, p[1] + oy, p[2] + oz) for p in G[m][0]]
        save(os.path.join(OUTD, 'ctx', 'D_' + k + '.glb'), 'Dong_' + k); G.clear()
G.clear()
if 'land' in WHAT or 'shops' in WHAT: exec(open(os.path.join(HERE0, 'land.py'), encoding='utf8').read())
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
out('signs', 'Eungbong4Signs')
if {'land', 'shops'} <= WHAT: json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False)
print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))

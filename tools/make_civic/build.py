# 성동구청·성동광진교육지원청·구의회·청소년센터·성동경찰서 블록(block.glb)과 간판(signs.glb) — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; from layout import _big; import btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(btex.MASKS); OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True)
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _ts = open(os.path.join(HERE, '../make_tenshill/build.py'), encoding='utf8').read()
_sign0 = sign; SQ = []; PART = ['']
def sign(k, p0, p1, y0, y1, off=.05):                   # 바꿀 수 있는 간판은 간판 GLB로 모은다
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1]), PART[0]])
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
def wm(p):                                              # 옹벽 무늬: 경찰서 남쪽 = 크림색 골 콘크리트, 나머지 둘레 = 막돌, 정문 비탈·꽃마루·램프 = 화강석
    q = Point(p)
    if SITE_B.contains(q): return 'gstl' if GATE.buffer(1.2).contains(q) else 'corrw' if p[1] > D(0, 1325)[1] and p[0] > D(1215, 0)[0] else 'rubble'
    return 'gst'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('base', 'plawn', 'yard'); f = f or base_h").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)").replace('contains_xy(SITE,', 'contains_xy(ALLP,')
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_ts[_ts.index('class Wall:'):_ts.index('def recess(')])
def lab(w, k, c, y0, h, o=.06): v = btex.b.SIGNS[k]; b = h * v[0] / v[1]; w.sg(k, c - b / 2, c + b / 2, o, y0, y0 + h, False)
def oriented(m, q, inward, uv=None, col=None):
    a = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])); f = np.dot(a, inward) >= 0; quad(m, *(q if f else [q[1], q[0], q[3], q[2]]), (uv if f or uv is None else (uv[1], uv[0], uv[3], uv[2])), col)
def cap(poly, y, m, up=True, col=None):                  # 지붕·처마 밑면
    V, T = earcut(poly); t = TX[m][1] if m in TX else (1, 1)
    for a, b, c in T:
        if ((V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0) == up: b, c = c, b
        Q = [(X(V[i][0]), y, Z(V[i][1])) for i in (a, b, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q], col)
def prism(poly, y0, y1, m, roof='conc', par=.9, th=.35, parm=None):      # 다각형 기둥 + 난간벽. 바깥을 보는 Wall 목록을 돌려준다
    C = list(shapely.geometry.polygon.orient(poly, -1).exterior.coords)[:-1]; W_ = []
    for p, r in zip(C, C[1:] + C[:1]):
        if dist(p, r) < .15: continue
        w = Wall(p, r); q = w.P(w.L / 2, .05, 0)
        if poly.contains(Point(q[0] * S + OX, q[2] * S + OZ)): w = Wall(r, p)
        W_.append(w); m and w.face(m, 0, w.L, 0, y0, y1)
        if par: w.box(parm or m or 'gst', 0, w.L, -th, 0, y1, y1 + par, None, 'ftk')
    roof and cap(poly, y1 + .02, roof); return W_
def side(W_, d, k=0):                                    # d 쪽을 보는 벽 가운데 긴 것
    v = {'n': (0, -1), 's': (0, 1), 'e': (1, 0), 'w': (-1, 0)}[d]; return sorted([w for w in W_ if w.n @ v > .75], key=lambda w: -w.L)[k]
def wins(w, m, s0, s1, n, y0, y1, wd, o=.05):            # 고른 간격 창
    for i in range(n): c = s0 + (s1 - s0) * (i + .5) / n; w.pic(m, c - wd / 2, c + wd / 2, o, y0, y1)
def pxy(x, y): return D(x, y)
FL = {k: Y(v) for k, v in HB.items()}
ground()
print('땅', sum(len(s[4]) // 3 for s in G.values()))
exec(open(os.path.join(HERE, 'bldg.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'yard.py'), encoding='utf8').read())
save(os.path.join(OUTD, 'block.glb'), 'SeongdongCivicBlock'); G.clear()
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUTD, 'signs.glb'), 'SeongdongCivicSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))

# 동대문 현대아울렛·평화시장 일대 — python3 build.py 출력폴더   (좌표는 layout.py, 윤곽·바닥은 ground.py, 무늬·간판은 btex.py)
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi')); sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_byeoksan'))
from kit import *; import btex, shapely.ops
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('bfence', 'wire', 'snd', 'brail', 'urail', 'gfen', 'wpick', 'krail', 'fan', 'trel', 'sfence')); OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True)
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _ten = open(os.path.join(HERE, '../make_tenshill/build.py'), encoding='utf8').read(); _mh = open(os.path.join(HERE, '../make_muhak/build.py'), encoding='utf8').read()
_sign0 = sign; SQ = []; GRP = ['']                        # 간판은 모아 두었다가 묶음별 간판 GLB로 낸다(편집기에서 이미지로 바꿀 수 있게)
def sign(k, p0, p1, y0, y1, off=.05):
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([GRP[0], k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1])])
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
wm = lambda p: 'conc'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('bld', 'pit')").replace('cells(g, 5)', 'cells(g, 12)').replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)")
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_src[_src.index('def strip('):_src.index('def flyover():')]); exec(_ten[_ten.index('class Wall:'):_ten.index('# ── 상가 밑동(118~121동 아래)')])
exec(_mh[_mh.index('def poly('):_mh.index('def edge(blk')])      # poly walls shell face_ wins band awning shop
exec(_mh[_mh.index('def two('):_mh.index('def barrel(')])
ALLREG = REG
# ── 여러 층 건물 ──────────────────────────────────────────────
def street(k, d=24):                                      # 길을 보는 벽부터 차례로
    ws = walls(B[k]); C = B[k].centroid
    def far(w):
        q = w.P(w.L / 2, 1.2, 0); p = Point(q[0] * S + OX, q[2] * S + OZ); return min([r.buf().distance(p) for r in ROADS] + [l.buffer(h).distance(p) for l, h in KEEP])
    return sorted((w for w in ws if w.L > 3 and far(w) < d), key=lambda w: (round(far(w) / 4), -w.L)), ws
def gy(w, s, o=.8): q = w.P(s, o, 0); return Y(float(gha(q[0] * S + OX, q[2] * S + OZ)[0]))
def fronts(w, y0, keys, h=2.7, sh=.95, awn=None, bay=4.4, tex=None, col=None, s0=.25, s1=None, stall=False):      # 1층 가게 줄: 땅이 기울면 유리만 아래로 늘인다
    s1 = w.L - .25 if s1 is None else s1; n = max(1, round((s1 - s0) / bay)); st = (s1 - s0) / n
    for i in range(n):
        a, b_ = s0 + i * st, s0 + (i + 1) * st; g = min(y0, gy(w, (a + b_) / 2)); t = 'stall' if stall else tex or SHOPT[(i * 3 + int(w.L)) % 5]; w.pic(t, a + .1, b_ - .1, .07, g + .02, y0 + h); k = keys[i % len(keys)] if keys else None
        w.box('paint', a + .02, b_ - .02, 0, .24, y0 + h, y0 + h + sh, col or R0.choice(['#d9dbdc', '#3a3c40', '#2f3a52', '#5a4a3e']), 'frltb')
        if k: w.sg(k, a + .15, b_ - .15, .28, y0 + h + .05, y0 + h + sh - .05)
        if awn: awning(w, a + .05, b_ - .05, y0 + h, awn[i % len(awn)])
def bld(k, n, mat, fh=3.3, g1=3.9, keys=None, win=('dwin', 2.4, 1.6, .8), awn=None, roof='#a9aaa8', roofm='paint', vs=(), sides=1, col=None, up=(), band_=None, par=.7, mech=True, shopw=None, bay=4.4):
    y = Y(BY[k]); H = g1 + fh * (n - 1); shell(B[k], y, H, mat, col, par, roof, roofm=roofm, skirt=3.2); st, ws = street(k); fr = (st or sorted(ws, key=lambda w: -w.L))[:sides]
    for w in ws:
        lng = w in fr
        for f in range(1, n): yy = y + g1 + fh * (f - 1); (wins(w, yy, win[0], win[1], win[2], win[3], .9) if lng or w.L > 4 else None); band_ and w.box('paint', 0, w.L, 0, .12, yy - .16, yy + .1, band_, 'ftb')
    for j, w in enumerate(fr):
        ks = (keys or [None]); fronts(w, y, ks[j % len(ks)] if ks and isinstance(ks[0], (list, tuple)) else ks, awn=awn, tex=shopw, bay=bay)
        for i, (f, t) in enumerate(up): j == 0 and w.sg(t, w.L * .06, w.L * .94, .16, y + g1 + fh * (f - 1) - .42, y + g1 + fh * (f - 1) + .72)
        for i, t in enumerate(vs): blade(w, w.L - .5 if j % 2 == 0 else .5, y + g1 + .4 + i * 2.9, t)
    if mech and B[k].area > 200: roofstuff(k, y + H)
    return y, y + H, fr, ws
def blade(w, s, y, t, h=2.7, d=.95):                      # 돌출 세로 간판(양면)
    v = btex.b.SIGNS[t]; d = min(d, h * v[0] / v[1]); h = d * v[1] / v[0]; w.box('paint', s - .13, s + .13, .2, .3 + d, y, y + h, '#d3d5d6', 'frltbk')
    for sg_ in (1, -1): a, b_ = w.P(s + .15 * sg_, .27 + (0 if sg_ < 0 else d), 0), w.P(s + .15 * sg_, .27 + (d if sg_ < 0 else 0), 0); sign(t, (a[0], a[2]), (b_[0], b_[2]), y + .04, y + h - .04, 0)
def roofstuff(k, y, n=None):                              # 옥상: 물탱크실·냉각기·덕트
    P = B[k].buffer(-3.2); q = geoms(P, 20)
    if not q: return
    P = max(q, key=lambda g: g.area); b_ = P.bounds; r = random.Random(k); w = max(walls(B[k]), key=lambda w: w.L); an = atan2(-w.u[1], w.u[0]); m = n or min(9, 2 + int(P.area / 420)); i = t = 0
    while i < m and t < 60:
        t += 1; p = (r.uniform(b_[0], b_[2]), r.uniform(b_[1], b_[3])); a, d, h = r.choice([(3.2, 2.6, 2.5), (2.2, 1.4, 1.5), (1.5, 1.5, 1.3), (4.4, 1.0, .9)])
        if not P.contains(Point(p).buffer(a * .7)): continue
        box3('paint', Fr(p[0], p[1], an), -a / 2, a / 2, -d / 2, d / 2, y, y + h, r.choice(['#c9cbca', '#b3b7b8', '#8fa7b8', '#d8d6d0', '#7fa0bd']), 'nsewt'); i += 1
def disc(p, y, r, col, n=20): c = V3(p, y); [tri('paint', (c[0] + r * cos(t0), y, c[2] - r * sin(t0)), (c[0] + r * cos(t1), y, c[2] - r * sin(t1)), c, ((0, 0),) * 3, col) for t0, t1 in ((2 * pi * i / n, 2 * pi * (i + 1) / n) for i in range(n))]
def ctower(p, y, r=2.2): c = V3(p, 0); cyl('paint', c[0], c[2], y, y + 2.3, r, r * .96, 14, '#d5d7d6', False); disc(p, y + 2.0, r * .95, '#3a3d40', 14); cyl('paint', c[0], c[2], y + 1.9, y + 2.5, r * .3, n=8, col='#c0c4c4')
def gable(P4, y, rise, mat, wall=None, ov=.5):            # 맞배지붕: P4 = 네 점(raw), 용마루는 0-1 가운데 → 3-2 가운데
    p = [np.array(q, float) for q in P4]; r0, r1 = (p[0] + p[1]) / 2, (p[3] + p[2]) / 2; ax = (r1 - r0) / dist(r0, r1) * ov * S; r0_, r1_b = r0 - ax, r1 + ax
    for a, b_, s in ((p[0], p[3], 1), (p[1], p[2], -1)):
        o = (a - r0) / dist(a, r0) * ov * S; a_, b2 = a + o - ax, b_ + o + ax; Q = [V3(a_, y - .1), V3(b2, y - .1), V3(r1_b, y + rise), V3(r0_, y + rise)]; c = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[3], Q[0])); Q = Q if c[1] > 0 else Q[::-1]; quad(mat, *Q); quad('paint', *[(q[0], q[1] - .1, q[2]) for q in Q[::-1]], None, '#8a8780')
    for a, b_, r in ((p[0], p[1], r0), (p[3], p[2], r1)): t = (V3(a, y), V3(b_, y), V3(r, y + rise)); uv = ((0, 0), (1, 0), (.5, .3)); tri(wall or 'paint', *t, uv, '#e0ddd4'); tri(wall or 'paint', t[1], t[0], t[2], uv, '#e0ddd4')
def quad4(k): q = list(B[k].minimum_rotated_rectangle.exterior.coords)[:4]; return q if dist(q[0], q[1]) < dist(q[1], q[2]) else q[1:] + q[:1]
def tank(p, y, r=1.0, h=2, c='#4f8fc0'): q = V3(p, 0); cyl('paint', q[0], q[2], y, y + h, r, n=10, col=c)
for f in ('market', 'blocks', 'west'): exec(open(os.path.join(HERE, f + '.py'), encoding='utf8').read())
# ── 묶음(가까이 가면 따로 불러온다): 이름 → (중심 E, 바닥 구역, 그리는 함수) ──
PARTS = {}
LEFT = Polygon(D_((90, 240), (640, 240), (640, 303), (782, 303), (766, 340), (712, 405), (796, 432), (762, 530), (790, 548), (600, 1000), (90, 1000))).buffer(0)
AREA = dict(west=LEFT.difference(G_((210, 240), (1010, 240), (1010, 301), (210, 301))), plaza=BLK['plaza'], med=BLK['med'], south=unary_union([BLK['star'], BLK['good'], BLK['apm']])); AREA['tong'] = SITE.difference(unary_union(list(AREA.values())).buffer(.05))
AT = dict(west=(430, 640), plaza=(1318, 470), med=(935, 730), south=(1170, 860), tong=(985, 400)); GF = dict(west=draw_west, plaza=draw_plaza, med=draw_med, south=draw_south, tong=draw_tong); SNAME = dict(west='훈련원', plaza='현대두타', med='의료원', south='을지로43길', tong='평화동화')
def shift(c): ox, oz = X(c[0]), Z(c[1]); [s.__setitem__(slice(0, 5), ([(p[0] - ox, p[1], p[2] - oz) for p in s[0]], s[1], s[2], s[3], s[4])) for s in G.values()]
SLOT = {}; CEN = {}; ALLSQ = []
_only = sys.argv[2].split(',') if len(sys.argv) > 2 else list(AT)
for t in _only:
    G.clear(); SQ.clear(); GRP[0] = SNAME[t]; R0.seed(7); REG = [(n, q, f, m) for n, g, f, m in ALLREG for q in geoms(g.intersection(AREA[t]), .3)]; ground(); GF[t](); c = D(*AT[t]); CEN[t] = [round(c[0], 1), round(c[1], 1)]
    for k in list(G): G[k] = list(G[k])
    shift(c); save(os.path.join(OUTD, f'{t}.glb'), 'Dongdaemun_' + t); G.clear(); ALLSQ += SQ
c = D(*AT['tong']); ox, oz = X(c[0]), Z(c[1])               # 간판은 모두 한 GLB로(편집기에서 통째로 바꾼다)
for pt, k, x, y, z, w, h, nx, nz in ALLSQ:
    x -= ox; z -= oz; tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUTD, 'signs.glb'), 'DongdaemunSigns')
if len(_only) == len(AT): json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); print('간판', len(SLOT), '안 쓴 간판', sorted(set(btex.SHOPC) - set(SLOT)))

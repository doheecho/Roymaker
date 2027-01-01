# 힐스테이트 서울숲리버 단지 땅·상가 벽·문주(danji), 아파트 15개 동(apt), 둘레 건물·공공시설(near), 금호로 서쪽 주택(west), 응봉산(hill), 간판(signs) — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import btex, layout
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(btex.MASKS); OUTD = os.path.abspath(sys.argv[1]); os.makedirs(OUTD, exist_ok=True)
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _ts = open(os.path.join(HERE, '../make_tenshill/build.py'), encoding='utf8').read()
import layout; F2 = layout.F
_sign0 = sign; SQ = []; PART = ['힐스테이트']
def sign(k, p0, p1, y0, y1, off=.05):                     # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1]), PART[0], NEWF[0]])
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
_pw, _ew, _ow = POD.exterior.buffer(3), EST.exterior.buffer(3), OV.buffer(6); _nE = unary_union([EST, NCT]).buffer(4)
def wm(p): q = Point(p); return 'nstone' if (_ew.contains(q) and p[0] > 262) or (p[0] > 400 and p[0] < 530) else 'gwall' if _pw.contains(q) else 'pstone' if _ow.contains(q) or p[1] > 1480 else 'gwall' if p[0] < 420 else 'nstone'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace('def ground():', 'def ground(REG, FS, FL):').replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('base', 'ebpad', 'oval', 'ovalg', 'ovalp', 'pond', 'view'); f = f or base_h").replace('cells(g, 5)', 'cells(g, FL if n in ("hill", "rock") else FS)')
_g = _g.replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)")
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_ts[_ts.index('class Wall:'):_ts.index('def recess(')])
def lab(w, k, c, y0, h, o=.06, wd=None):                  # 벽 위 간판: 가운데 c, 아래 y0, 높이 h
    v = btex.b.SIGNS[k]; b = h * v[0] / v[1] if wd is None else wd; h = b * v[1] / v[0]; p, q = w.P(c - b / 2, o, 0), w.P(c + b / 2, o, 0); sign(k, (p[0], p[2]), (q[0], q[2]), y0, y0 + h, 0)
def facing(a, b, toward): w = Wall(a, b); t = np.array((X(toward[0]), Z(toward[1]))) - w.a; return w if w.n @ t > 0 else Wall(b, a)
def outw(a, b, g): w = Wall(a, b); m = w.P(w.L / 2, .4, 0); return w if not g.contains(Point(m[0] * S + OX, m[2] * S + OZ)) else Wall(b, a)
def top(m, g, y, col=None, cell=0):
    t = TX.get(m, (0, (1, 1)))[1]
    for q_ in geoms(g, .01):
        V, T = earcut(q_)
        for a, b, c in T:
            if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
            Q = [(X(V[i][0]), y, Z(V[i][1])) for i in (a, b, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q], col)
def walls(m, g, y0, y1, col=None, uvh=None):              # 다각형 둘레 벽
    for q_ in geoms(g, .01):
        C = list(q_.exterior.coords); run = 0
        for a, b in zip(C, C[1:]):
            if dist(a, b) < .05: continue
            w = outw(a, b, q_); w.face(m, 0, w.L, 0, y0, y1, None, col)
def parapet(g, y, h=1.1, m='gwall', th=.25, rail=None):
    inn = g.buffer(-th * S, join_style=2); walls(m, g, y, y + h); top(m, g.difference(inn), y + h)
    for q_ in geoms(inn, .01):
        C = list(q_.exterior.coords)
        for a, b in zip(C, C[1:]):
            if dist(a, b) > .05: w = outw(a, b, q_); w.back(m, 0, w.L, 0, y, y + h)
    if rail: [fence(along(LineString(q_.exterior.coords), 6), rail, .9, None, [(y + h) * S] * 999) for q_ in geoms(g.buffer(-.3), 1)]
def bench(x, z, a=0): f = Fr(x, z, a); y = YG(x, z); box3('wood', f, -.9, .9, -.22, .22, y + .4, y + .47, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .2, y, y + .4, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def ilamp(x, z, h=4): p = V3((x, z), YG(x, z)); cyl('paint', p[0], p[2], p[1] - .1, p[1] + h, .07, .05, 6, '#33373a', False); cyl('paint', p[0], p[2], p[1] + h, p[1] + h + .12, .42, .3, 8, '#4a4e51'); blob(p[0], p[1] + h - .08, p[2], .26, .1, .26, '#f6f2e2')
# 무늬: 아파트 외벽(skin)·상가(shoptex). 동은 tower.py, 상가·시계탑·문주는 podium.py
import io, skin, shoptex
for _k, (_im, _s) in {**skin.skins(), **shoptex.tex()}.items(): _u = io.BytesIO(); _im.save(_u, 'WEBP', quality=86, method=4); TX[_k] = (_u.getvalue(), _s)
TX['gwall'], TX['gwalld'] = TX['tile'], TX['flame']
for _f in ('tower.py', 'podium.py'): exec(open(os.path.join(HERE, _f), encoding='utf8').read())
def rims():                                               # 데크 가장자리 검은 난간과 화단 나무
    for g, h in ((POD, DA), (EST, DC)):
        IN = LineString(max(geoms(g.buffer(-.7)), key=lambda q: q.area).exterior.coords); P = along(IN, 4); E_ = LineString(g.exterior.coords); hh = ys(P); k = []
        for p in P: q = E_.interpolate(E_.project(Point(p))); o = (p[0] + (q.x - p[0]) * 3.4, p[1] + (q.y - p[1]) * 3.4); k.append(gh(*o) if SITE.contains(Point(o)) else float(OUT(*o)[0]))
        for i in range(len(P) - 1):
            if hh[i] - k[i] > 1.2 and hh[i + 1] - k[i + 1] > 1.2 and not DRV.buffer(1).contains(Point(P[i])): fence([P[i], P[i + 1]], 'bfence', 1.15, None, hh[i:i + 2])
def garden():
    slide(268, 1277, .5); swing(226, 1371, .3); slide(497, 1214, 1.2, '#3f9a5a', '#8f9699', '#e0a52a'); [bench(*q) for q in ((244, 1301, 0), (253, 1311, 1.2), (229, 1452, .5), (236, 1464, 2), (206, 1381, .4), (222, 1385, 2.2), (281, 1284, 1), (484, 1222, 1.2), (398, 1268, 0))]
    f = Fr(252, 1259, 0); fence(along(LineString(list(CRT.buffer(1).exterior.coords)), 5), 'wire', 2.6, '#3f6a50', None, .07)
    for x, z, a in ((233, 1459, .5), (205, 1384, .2)):    # 정자 그늘
        f = Fr(x, z, a); y = YG(x, z); [box3('wood', f, i - .1, i + .1, j - .1, j + .1, y - .1, y + 2.6, None, 'nsew') for i in (-2.2, 2.2) for j in (-1.6, 1.6)]; box3('wood', f, -2.8, 2.8, -2.2, 2.2, y + 2.6, y + 2.8, None, 'nsewtb'); [box3('wood', f, -1.8, 1.8, j - .2, j + .2, y + .4, y + .48, None, 'nsewtb') for j in (-1.1, 1.1)]
    for d in np.arange(10, IN1.length, 22): a, b = IN1.interpolate(d), IN1.interpolate(d + 1); ilamp(a.x - (b.y - a.y) * 5.2, a.y + (b.x - a.x) * 5.2)
    for x, z in ((205, 1392), (196, 1344), (250, 1376), (222, 1300), (290, 1292), (300, 1434), (222, 1440), (205, 1478), (440, 1232), (376, 1400), (350, 1380)): ilamp(x, z)
    for c, n, r in (((240, 1354), 9, 9), ((210, 1452), 5, 5)):
        for i in range(n): a = 2 * pi * i / n; x, z = c[0] + cos(a) * r * 1.4, c[1] + sin(a) * r * .8; blob(X(x), YG(x, z) + .2, Z(z), R0.uniform(.4, .8), R0.uniform(.35, .6), R0.uniform(.4, .8), R0.choice(['#8f8a80', '#7f7b72', '#a09a8e']))
T = []
AV = unary_union([g.buffer(3) for g in [*AF.values(), *PUB.values(), *NB.values()]] + [r[1].buffer(1.3) for r in REG if r[0] in ('drive', 'walk', 'play', 'court', 'pond', 'plaza', 'gate', 'gatew', 'ramp', 'sr', 'srw', 'nr', 'nrw', 'shopw', 'lot', 'pumpy', 'oval', 'ovalp', 'ovw', 'trail', 'deck', 'dirt', 'top', 'view', 'ebpad', 'play3', 'nbw', 'pubw')]); shapely.prepare(AV)
def plant(poly, n, kinds, gap, s=(.8, 1.1), fn=None):
    gap = max(gap, 14) if fn is None else gap             # 나무 규칙: 나무끼리 실제 약 9m
    b = poly.bounds; k = 0; poly = poly.intersection(SITE.buffer(-2.5)).difference(AV); shapely.prepare(poly)
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s)) if fn is None else fn(p)
def green():
    edge_ = POD.buffer(-1.6).difference(POD.buffer(-6)); plant(edge_, 46, ['pine', 'maple', 'round', 'pine'], 8, (.55, .8)); plant(POD.buffer(-5), 52, ['round', 'pine', 'round', 'ginkgo', 'maple'], 10, (.6, .85)); plant(EST.buffer(-2), 34, ['pine', 'round', 'round'], 10, (.6, .9)); plant(NCT.buffer(-2), 26, ['pine', 'pine', 'round', 'maple'], 9, (.7, 1.0)); plant(unary_union([r[1] for r in REG if r[0] in ('wood', 'nrg')]).buffer(-1.5), 64, ['round', 'pine', 'round', 'ginkgo'], 11, (.8, 1.15)); plant(SPL.buffer(-1), 4, ['pine'], 8, (.7, .9))
    for x, z in ((197, 1252), (189, 1270), (183, 1286), (177, 1302), (171, 1318), (165.5, 1334), (160, 1350)): tree(x - 3.2, z + 2, 'round', .72)
    sh = unary_union([POD.buffer(-1), EST.buffer(-1), NCT.buffer(-1)]).difference(AV); shapely.prepare(sh); b = sh.bounds
    for i in range(420):
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if shapely.contains_xy(sh, *p): bush(*p, R0.uniform(.5, .8), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#8a4a3a' if i % 5 == 0 else '#5f8a3c']))
exec(open(os.path.join(HERE, 'near.py'), encoding='utf8').read()); exec(open(os.path.join(HERE, 'civic.py'), encoding='utf8').read()); exec(open(os.path.join(HERE, 'hill.py'), encoding='utf8').read())
HO = (760.0, 1230.0)                                       # 응봉산 GLB의 원점(raw)
WD = [0]
def warpG():                                              # 옛 좌표로 쌓은 점들을 새 자리로(layout.F)
    if WD[0]: return
    for s_ in G.values():
        if not s_[0]: continue
        P = np.array(s_[0], float); N = np.array(s_[1], float); x, z = P[:, 0] * S + OX, P[:, 2] * S + OZ; a, b = F2(x, z); c, d = F2(x + N[:, 0] * .4, z + N[:, 2] * .4); u, v = c - a, d - b; h = np.hypot(N[:, 0], N[:, 2]); l = np.maximum(np.hypot(u, v), 1e-9)
        s_[0][:] = [tuple(q) for q in np.c_[(a - OX) / S, P[:, 1], (b - OZ) / S]]; s_[1][:] = [tuple(q) for q in np.c_[np.where(h > 1e-4, u / l * h, N[:, 0]), N[:, 1], np.where(h > 1e-4, v / l * h, N[:, 2])]]
_save0 = save
def save(*q): warpG(); WD[0] = 0; return _save0(*q)
def shift(o):
    warpG(); WD[0] = 1
    dx, dz = X(o[0]), Z(o[1])
    for s_ in G.values(): s_[0][:] = [(p[0] - dx, p[1], p[2] - dz) for p in s_[0]]
SLOT = {}
def signs():                                              # 간판 모음(편집기 hillstate_sign_editor.html이 shop_slots.json으로 자리를 찾는다)
    for k, x, y, z, w, h, nx, nz, pt, new in SQ:
        if not new: tx, tz = nz * w / 2, -nx * w / 2; a, b = [F1(((x + q * tx) * S + OX, (z + q * tz) * S + OZ)) for q in (-1, 1)]; l = hypot(b[0] - a[0], b[1] - a[1]); nx, nz = -(b[1] - a[1]) / l, (b[0] - a[0]) / l; x, z = X((a[0] + b[0]) / 2) + nx * .05, Z((a[1] + b[1]) / 2) + nz * .05
        tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
        SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(float(v), 2) for v in (x, y + h / 2, z, nx, nz)])
    WD[0] = 1
if __name__ == '__main__':
    HSR = [r for r in REG if HS.contains(r[1].representative_point())]; EBR = [r for r in REG if not HS.contains(r[1].representative_point())]
    ground(HSR, 5, 8); rims(); garden(); green(); save(os.path.join(OUTD, 'danji.glb'), 'HillstateGround'); G.clear(); shops(); clock(); gate(); ramp103()
    apts(); civic(); west(); save(os.path.join(OUTD, 'west.glb'), 'GeumhoWest'); G.clear()
    ground(EBR, 5, 9); hill(); shift(HO); save(os.path.join(OUTD, 'hill.glb'), 'Eungbongsan'); G.clear(); signs(); save(os.path.join(OUTD, 'signs.glb'), 'HillstateSigns'); G.clear()
    json.dump({**{f't{n}': [*TORG[n], TH[n]] for n in T_}, **{k: [*map(float, o), float(h)] for k, (o, h) in PIECES.items()}}, open(os.path.join(HERE, 'pieces.json'), 'w'))      # 조각마다 원점(x, z)과 바닥 높이
    json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))

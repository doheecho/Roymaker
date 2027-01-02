# 외벽: 창을 벽에서 파서 입체로 만든다. 땅에 묻힌 창은 만들지 않는다
from terrain import *
from kit import *
import kit, ktex; ktex.std()
def opens(wm, a, b, y0, y1, cols, rows, dep=.28, glass='win', rv='#a9a39a', col='#ffffff', vis=None, uw=3.6, sill=None, gf=None):
    """벽 a→b(밖에서 왼→오른쪽), 높이 y0~y1. cols = [(u0, u1)], rows = [(v0, v1)] 칸마다 창"""
    a2, b2 = A(a[0], 0, a[1]), A(b[0], 0, b[1]); L = np.linalg.norm(b2 - a2); d = (b2 - a2) / L; n = np.cross(d, (0, 1, 0)); P = lambda u, v, o=0.: a2 + d * u + A(0, v, 0) - n * o
    def w(u0, u1, v0, v1):
        if u1 - u0 > .01 and v1 - v0 > .01: quv(wm, P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1), u0, u1, v0, v1, col)
    def w1(u0, u1, v0, v1):                                    # 땅에 걸친 벽은 3m씩, 땅 위·땅속을 나눈다(게임은 땅에서 시작하는 면만 걷기 벽으로 본다)
        if not gf or max(gf(k) for k in np.linspace(u0, u1, 5)) + .05 < v0: return w(u0, u1, v0, v1)
        k = max(1, ceil((u1 - u0) / 3))
        for e0, e1 in zip(np.linspace(u0, u1, k + 1), np.linspace(u0, u1, k + 1)[1:]):
            g = max(gf(e0), gf((e0 + e1) / 2), gf(e1)) + .05
            if v0 < g < v1 - .05: w(e0, e1, v0, g); w(e0, e1, g, v1)
            else: w(e0, e1, v0, v1)
    y = y0
    for v0, v1 in sorted(rows):
        cs = [c for c in cols if vis is None or vis((c[0] + c[1]) / 2, v0)]
        if not cs: continue
        w1(0, L, y, v0); u = 0
        for c0, c1 in cs:
            w1(u, c0, v0, v1); u = c1; k = rq.randint(0, 2) / 3; quad(glass, P(c0, v0, dep), P(c1, v0, dep), P(c1, v1, dep), P(c0, v1, dep), '#ffffff', ((k, 1), (k + (c1 - c0) / uw, 1), (k + (c1 - c0) / uw, 0), (k, 0)))
            quad('paint', P(c0, v0), P(c1, v0), P(c1, v0, dep), P(c0, v0, dep), sill or rv); quad('paint', P(c0, v1, dep), P(c1, v1, dep), P(c1, v1), P(c0, v1), '#77736c'); quad('paint', P(c0, v0), P(c0, v0, dep), P(c0, v1, dep), P(c0, v1), rv); quad('paint', P(c1, v0, dep), P(c1, v0), P(c1, v1), P(c1, v1, dep), rv)
        w1(u, L, v0, v1); y = v1
    w1(0, L, y, y1); return P, L
def ubox(m, P, u0, u1, v0, v1, o0, o1, col='#ffffff', faces='flrtb'):        # 벽 자리표로 상자(o: 바깥으로 나온 깊이, 음수 = 안쪽)
    q = lambda u, v, o: P(u, v, -o)
    if 'f' in faces: quad(m, q(u0, v0, o1), q(u1, v0, o1), q(u1, v1, o1), q(u0, v1, o1), col)
    if 'l' in faces: quad(m, q(u0, v0, o0), q(u0, v0, o1), q(u0, v1, o1), q(u0, v1, o0), col)
    if 'r' in faces: quad(m, q(u1, v0, o1), q(u1, v0, o0), q(u1, v1, o0), q(u1, v1, o1), col)
    if 't' in faces: quad(m, q(u0, v1, o1), q(u1, v1, o1), q(u1, v1, o0), q(u0, v1, o0), col)
    if 'b' in faces: quad(m, q(u0, v0, o0), q(u1, v0, o0), q(u1, v0, o1), q(u0, v0, o1), col)
def frame(a, b): a2, b2 = A(a[0], 0, a[1]), A(b[0], 0, b[1]); L = np.linalg.norm(b2 - a2); d = (b2 - a2) / L; n = np.cross(d, (0, 1, 0)); return (lambda u, v, o=0.: a2 + d * u + A(0, v, 0) - n * o), L
def gcyl(x, z, y1, r, n, col, m, **k):                        # 둥근 벽: 땅 위·땅속을 나눈다
    g = [fh(x + cos(t) * (r + .5), z + sin(t) * (r + .5)) for t in np.linspace(0, 2 * pi, 17)]; cyl(x, z, min(g) - 1, max(g) + .05, r, r, n, col, m, cap=False); cyl(x, z, max(g) + .05, y1, r, r, n, col, m, **k)
def gwalls(m, g, y1, col='#ffffff', st=3.):
    for q in geoms(g):
        C = list(shapely.geometry.polygon.orient(q, -1).exterior.segmentize(st).coords)
        for a, b in zip(C, C[1:]): d = ((b[0] - a[0]), (b[1] - a[1])); L = hypot(*d) or 1; n = (-d[1] / L * .6, d[0] / L * .6); g0 = max(fh(a[0] + n[0], a[1] + n[1]), fh(b[0] + n[0], b[1] + n[1])) + .05; wall(m, a, b, g0 - 1.5, g0, col); wall(m, a, b, g0, y1, col)
def simp(g, t=.25): return Polygon(shapely.geometry.polygon.orient(g, -1).exterior.simplify(t), [r.simplify(t) for r in g.interiors])
STY = dict(
    ribbon=dict(kind='ribbon', sill=.95, head=.6, mg=.7, dep=.3), punch=dict(kind='punch', bay=4.2, ww=2.9, sill=.9, head=.75, mg=.8, dep=.22),
    small=dict(deco=None, kind='punch', bay=3.2, ww=1.5, sill=1., head=.9, mg=.8, dep=.2), grid=dict(kind='punch', bay=3.6, ww=2.7, sill=.75, head=.6, mg=.5, dep=.6), none=dict(kind='none'))
def facade(g, base, nf, fh_, wall='beige', style='ribbon', glass='win', par=.9, roof='roof', over=None, deco=None, col='#ffffff', parc=None, g1=None, uw=3.6, t=.25, **kw):
    """g 윤곽, base 1층 바닥, nf 층수. over(a, b, 방향각) → 그 벽만 다른 모양(사전) 또는 None. 아래로는 땅까지 내려가고 드러난 반지하에도 창을 낸다"""
    top = base + nf * fh_; zt = top + par
    for q in geoms(g):
        q = simp(q, t); q = shapely.geometry.polygon.orient(q, -1)
        for R in [q.exterior, *q.interiors]:
            C = [p[:2] for p in R.coords]
            for a, b in zip(C, C[1:]):
                L = dist(a, b)
                if L < .05: continue
                s = dict(STY[style], wall=wall, glass=glass); s.update(kw); az = degrees(atan2(b[1] - a[1], b[0] - a[0])) % 360; o = over(a, b, L, az) if over else None
                if o: s.update(STY.get(o.get('style'), {})); s.update(o)
                d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1], d[0]); us = np.linspace(0, L, max(2, int(L / 3) + 1)); gy = fh(a[0] + d[0] * us + n[0] * 1., a[1] + d[1] * us + n[1] * 1.); gm = float(gy.min()); y0 = gm - 1.2
                vis = lambda u, v: v > np.interp(u, us, gy) + .35
                rows, cols = [], []
                if s['kind'] != 'none' and L > 2.2:
                    f0 = floor((gm - base) / fh_ + .25)
                    for f in range(min(f0, 0) if gm < base - 1 else 0, nf):
                        y = base + f * fh_; sill, head = s['sill'], s['head']
                        if g1 and f == 0: sill, head = g1
                        rows.append((y + sill, y + fh_ - head))
                    mg = min(s['mg'], L * .2)
                    if s['kind'] == 'ribbon': k = max(1, round((L - 2 * mg) / 7.2)); e = np.linspace(mg, L - mg, k + 1); cols = [(e[i], e[i + 1]) for i in range(k)]
                    else: k = max(1, int((L - 2 * mg + .4) / s['bay'])); bw = (L - 2 * mg) / k; w_ = min(s['ww'], bw - .35); cols = [(mg + bw * (i + .5) - w_ / 2, mg + bw * (i + .5) + w_ / 2) for i in range(k)]
                P, _ = opens(s['wall'], a, b, y0, zt, cols, rows, s.get('dep', .25), s['glass'], s.get('rv', '#b3aca0'), col, vis, s.get('uw', uw), s.get('sillc'), lambda u: float(np.interp(u, us, gy)))
                dc = s['deco'] if 'deco' in s else deco
                if dc: dc(P, L, base, nf, fh_, zt, rows, cols, gy, us)
        inn = q.buffer(-.35, join_style=2); walls('conc', inn, top, zt, '#ffffff', out=False); flat('conc', q.difference(inn), zt, parc or '#e9e6df'); flat(roof, inn, top)
    return top
def hvac(g, y, n=6, s=1.):                                      # 옥상 설비
    b = g.buffer(-2.2); k = 0
    if b.is_empty: return
    x0, z0, x1, z1 = b.bounds
    for _ in range(n * 12):
        p = Point(rq.uniform(x0, x1), rq.uniform(z0, z1))
        if b.contains(p): f = Fr(p.x, p.y, radians(33)); w, d, h = rq.uniform(1., 2.4) * s, rq.uniform(.8, 1.6) * s, rq.uniform(.9, 1.7) * s; box('metal', f, -w / 2, w / 2, -d / 2, d / 2, y, y + h, rq.choice(['#ffffff', '#dfe3e4', '#c9ced0'])); k += 1
        if k >= n: break
def house(g, y, h, m='beige', col='#ffffff', roof='roof'): walls(m, g, y - .1, y + h, col); flat(roof, g, y + h)     # 옥탑
def solars(c, ang, nx, nz, y, w=5.2, d=2.6, gx=8., gz=8.):
    for i in range(nx):
        for j in range(nz): f = Fr(*c, radians(ang)); u, v = i * gx, j * gz; quad('solar', f(u, v + d, y + .4), f(u + w, v + d, y + .4), f(u + w, v, y + 1.5), f(u, v, y + 1.5)); quad('paint', f(u + w, v, y), f(u, v, y), f(u, v, y + 1.5), f(u + w, v, y + 1.5), '#8f979b'); tri('paint', f(u, v, y), f(u, v + d, y + .4), f(u, v, y + 1.5), '#8f979b'); tri('paint', f(u + w, v + d, y + .4), f(u + w, v, y), f(u + w, v, y + 1.5), '#8f979b')
def garden(g, y): flat('grassr' if 'grassr' in TEX else 'grass', g, y + .25); walls('conc', g, y, y + .25); x0, z0, x1, z1 = g.bounds; [bush(p.x, p.y, rq.uniform(.5, .9), y=y + .2) for p in (Point(rq.uniform(x0, x1), rq.uniform(z0, z1)) for _ in range(int(g.area / 22))) if g.buffer(-1).contains(p)]
DOORS = []
def snap(p):                                                   # 가장 가까운 건물 벽에 붙인다 → 점, 바깥 방향(도)
    best = None
    for g in BD.values():
        for q in geoms(g):
            C = list(shapely.geometry.polygon.orient(simp(q), -1).exterior.coords)
            for a, b in zip(C, C[1:]):
                L = LineString([a, b]); d = L.distance(Point(p))
                if L.length > 3 and (best is None or d < best[0]): t = min(max(L.project(Point(p)), min(2.8, L.length / 2)), L.length - min(2.8, L.length / 2)); m = L.interpolate(t); best = (d, (m.x, m.y), degrees(atan2(b[0] - a[0], -(b[1] - a[1]))))
    return best[1], best[2]
def door(p, ang, w=5., h=3.1, y=None, canopy=(7., 3.2), col='#8d8f90', ck='paint', stick=True):      # p: 벽 둘레의 점, ang: 바깥을 보는 방향(도, 동 0 · 남 90)
    if stick: p, ang = snap(p)
    DOORS.append((p, ang))
    f = Fr(p[0], p[1], radians(ang - 90)); y = fh(*f(0, 1.5)[[0, 2]]) if y is None else y
    quad('curtw', f(-w / 2, .08, y), f(w / 2, .08, y), f(w / 2, .08, y + h), f(-w / 2, .08, y + h)); [box('steel', f, u - .06, u + .06, .05, .2, y, y + h, '#6d7377') for u in np.linspace(-w / 2, w / 2, 5)]; box('steel', f, -w / 2, w / 2, .05, .2, y + 2.3, y + 2.4, '#6d7377')
    if canopy: cw, cd = canopy; box(ck, f, -cw / 2, cw / 2, 0, cd, y + h + .1, y + h + .55, col, 'nsewtb'); [box(ck, f, u - .2, u + .2, cd - .6, cd - .2, y - .3, y + h + .1, col, 'nsew') for u in (-cw / 2 + .5, cw / 2 - .5)]
    return f, y

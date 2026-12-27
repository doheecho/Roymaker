# 금호동 벽산아파트 땅(옹벽·주차장·화단·울타리·나무)과 벽산하이피아 상가 만들기 — python3 build.py 출력폴더 [mall]
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import kit, btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.add('picket'); OUT = sys.argv[1]; ONLY = sys.argv[2:]
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
def ground():
    # 옹벽 무늬: 301동 밑·상가 뒷길·난계로 쪽은 엇갈린 블록, 나머지는 무늬 콘크리트
    vb = unary_union([RD['상가 뒷길'].line.buffer(26), RD['독서당로55길'].line.buffer(30), Polygon([(60, 180), (180, 180), (220, 420), (120, 420)])])
    for n, g, f, m in REG:
        t = TX[m][1]; flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')
        for q_ in ([g] if flat else cells(g, 5)):
            V, T = earcut(q_); h = f(V[:, 0], V[:, 1])
            for a, b, c in T:
                if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
                Q = [(X(V[i][0]), Y(h[i]), Z(V[i][1])) for i in (a, b, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q])
        for ring in [g.exterior, *g.interiors]:
            l = LineString(ring.coords); P = []; C = list(ring.coords)
            for a, b in zip(C, C[1:]): k = max(1, ceil(dist(a, b) / 3)); P += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
            P = np.array(P + [C[-1]]); A, B = P[:-1], P[1:]; L = np.hypot(*(B - A).T); ok = L > .03; A, B, L = A[ok], B[ok], L[ok]; N = np.c_[(B - A)[:, 1], -(B - A)[:, 0]] / L[:, None]; mid = (A + B) / 2
            N = np.where(shapely.intersects_xy(g.buffer(.01), *(mid + N * .08).T)[:, None], -N, N); e = .16; a2 = A + N * e + (mid - A) * .05; b2 = B + N * e + (mid - B) * .05
            out = ~shapely.contains_xy(SITE, *(mid + N * .3).T); ha, hb = f(*A.T), f(*B.T); oa, ob = gha(*a2.T), gha(*b2.T); ea, eb = outer(*A.T) + .45, outer(*B.T) + .45; oa = np.where(out, outer(*a2.T) + .45, oa); ob = np.where(out, outer(*b2.T) + .45, ob); run = 0
            for i in range(len(A)):
                w = L[i] / S; run += w; p, r, n_ = A[i], B[i], N[i]; swap = n_[0] * (r[1] - p[1]) - n_[1] * (r[0] - p[0]) > 0
                def wall(mt, l0, l1, u0, u1, flip=False):
                    if (swap != flip): q = [(r, l1, u1), (p, l0, u0)]
                    else: q = [(p, l0, u0), (r, l1, u1)]
                    if flip and mt == 'pstone':              # 산 쪽 벽은 1.5 앞에 세우고 윗면을 덮는다(땅이 벽 앞으로 비치지 않게)
                        q0 = q; q = [((v[0] - n_[0] * 1.5, v[1] - n_[1] * 1.5), l, u + .25) for v, l, u in q]; quad('curb', V3(q[0][0], Y(q[0][2])), V3(q[1][0], Y(q[1][2])), V3(q0[1][0], Y(q[1][2])), V3(q0[0][0], Y(q[0][2])))
                    (a, al, au), (b, bl, bu) = q; t = TX[mt][1]; s0 = run / t[0]; s1 = (run + w) / t[0]
                    quad(mt, V3(a, Y(al)), V3(b, Y(bl)), V3(b, Y(bu)), V3(a, Y(au)), ((s0, -Y(al) / t[1]), (s1, -Y(bl) / t[1]), (s1, -Y(bu) / t[1]), (s0, -Y(au) / t[1])))
                if out[i]:
                    if max(ea[i] - ha[i], eb[i] - hb[i]) > .06: wall('pstone' if ea[i] - ha[i] > 1.2 else 'curb', ha[i] - .4, hb[i] - .4, max(ea[i], ha[i]) + .02, max(eb[i], hb[i]) + .02, True)    # 바깥이 더 높다(산 쪽·위쪽 길): 안쪽을 보는 벽
                    lo = (oa[i] - 1.1, ob[i] - 1.1)
                else: lo = (min(oa[i], ha[i]) - .3, min(ob[i], hb[i]) - .3)
                d = max(ha[i] - oa[i], hb[i] - ob[i])
                if d < .04: continue
                wall('curb' if d < 1.1 else 'vblock' if vb.contains(Point(p)) else 'pstone', lo[0], lo[1], ha[i], hb[i])
def apron():                                            # 블록 둘레 보도 밑을 포장으로 받친다(모퉁이처럼 보도가 덮지 못한 맨땅이 보이지 않게)
    car_ = unary_union([r.line.buffer(r.w / 2 + 1.1) for r in ROADS] + [l.buffer(12.5 + 1.1) for l in _NG_ALL]); band = SITE.buffer(9).intersection(unary_union([ALLB, KL])).difference(unary_union([SITE.buffer(-.2), car_, HILL])).buffer(-.2).buffer(.2); t = TX['conc'][1]
    for g in geoms(band):
        for q_ in cells(g.simplify(.15), 4):
            V, T = earcut(q_); h = outer(V[:, 0], V[:, 1]) + .3
            for a, b, c in T:
                if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
                Q = [(X(V[i][0]), Y(h[i]), Z(V[i][1])) for i in (a, b, c)]; tri('conc', *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q])
_NG_ALL = [LineString(bez(r['a'], r['b'], r.get('curve'), 24)) for r in MAP if r['width'] == 25] + [LineString(bez(r['a'], r['b'], r.get('curve'), 24)).buffer(r['width'] / 2 - 12.5) for r in MAP if r['width'] > 25]
def along(line, st): n = max(1, round(line.length / st)); return [(lambda p: (p.x, p.y))(line.interpolate(i / n, normalized=True)) for i in range(n + 1)]
def fence(P, m, h, col, H=None, post=.08, every=1):
    H = ys(P) if H is None else H; u = 0; t = TX[m][1]
    for i, (a, b) in enumerate(zip(P, P[1:])):
        w = dist(a, b) / S; ya, yb = Y(H[i]), Y(H[i + 1]); quad(m, V3(a, ya), V3(b, yb), V3(b, yb + h), V3(a, ya + h), ((u / t[0], 1), ((u + w) / t[0], 1), ((u + w) / t[0], 0), (u / t[0], 0))); u += w
        if col and i % every == 0: bar('paint', V3(a, ya), V3(a, ya + h + .08), post, col)
def rims():                                             # 옹벽 위 울타리: 밖이 1.3 넘게 낮은 둘레
    for g in geoms(SITE):
        IN = LineString(g.buffer(-.5, join_style=2).exterior.coords) if g.buffer(-.5).geom_type == 'Polygon' else LineString(geoms(g.buffer(-.5))[0].exterior.coords); P = np.array(along(IN, 5.7)); h = ys(P)
        q = [LineString(g.exterior.coords).interpolate(LineString(g.exterior.coords).project(Point(p))) for p in P]; o = np.array([(2 * c.x - p[0], 2 * c.y - p[1]) for c, p in zip(q, P)]); eo = ys(P + (o - P) * 2.2); low = (h - eo > 1.3) & ~shapely.intersects_xy(PADG['mall'].buffer(4), *P.T); i = 0
        while i < len(P) - 1:
            if low[i] and low[i + 1]:
                j = i
                while j < len(P) - 1 and low[j + 1]: j += 1
                fence([tuple(p) for p in P[i:j + 1]], 'picket', 1.2, None, h[i:j + 1]); i = j
            i += 1
def stalls(poly, h, side):                              # 주차 칸을 주차장 긴 변에 줄지어 그린다
    x0, y0, x1, y1 = poly.bounds; w, l = 2.45 * S, 5 * S; y = Y(h) + .035; ps = prepared.prep(poly.buffer(.3)); av = prepared.prep(unary_union([r[1] for r in REG if r[0] == 'drive']).buffer(2))
    rows = [('v', x0 + .4, 1), ('v', x1 - .4 - l, 0)] if y1 - y0 > x1 - x0 else [('h', y0 + .4, 1), ('h', y1 - .4 - l, 0)]
    if min(x1 - x0, y1 - y0) < l * 2 + 9: rows = rows[side:side + 1]
    for k, s, fl in rows:
        a, b = (y0, y1) if k == 'v' else (x0, x1)
        for i in range(int((b - a - 2) // w)):
            p = a + 1 + i * w; R4 = box(s, p, s + l, p + w) if k == 'v' else box(p, s, p + w, s + l)
            if not ps.contains(R4) or av.intersects(R4): continue
            c = [(R4.bounds[0], R4.bounds[3]), (R4.bounds[2], R4.bounds[3]), (R4.bounds[2], R4.bounds[1]), (R4.bounds[0], R4.bounds[1])]; uv = ((0, 1), (0, 0), (1, 0), (1, 1)) if k == 'v' else ((0, 1), (1, 1), (1, 0), (0, 0)); uv = uv if not fl else (((0, 0), (0, 1), (1, 1), (1, 0)) if k == 'v' else ((0, 0), (1, 0), (1, 1), (0, 1)))
            quad('park', *[V3(q, y) for q in c], uv)
            if R0.random() < .3: q = R4.centroid; car(q.x, q.y, (0 if k == 'v' else pi / 2) + (pi if R0.random() < .5 else 0))
if not ONLY:
    ground(); apron(); rims()
    for i, (n, g, f, m) in enumerate(REG):
        if n == 'lot' and g.area > 250: stalls(g, float(f(np.array([0.]), np.array([0.]))[0]), i % 2)
    for k, g in EMPTY.items():                          # 동이 들어올 자리: 번호만
        for q in [max(geoms(g), key=lambda q: q.area)]:
            c = q.representative_point() if q.exterior.length > 0 else q.centroid; x0, y0, x1, y1 = q.bounds; h = gh(c.x, c.y); v = y1 - y0 > x1 - x0; f = Fr(c.x, c.y, pi / 2 if v else 0); y = Y(h) + .04; u0, v0, u1, v1 = CELL['n' + k][-4:]; quad('sign', f(-5, 2.5, y), f(5, 2.5, y), f(5, -2.5, y), f(-5, -2.5, y), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    # 테니스장
    for n, g, f, m in REG:
        if n == 'tennis' and g.area > 500:
            x0, z0, x1, z1 = g.bounds; y = Y(-1.0)
            for s in (0, 1):
                a = x0 + 2 + s * (x1 - x0) / 2; b = a + (x1 - x0) / 2 - 4
                for p, q in (((a, z0 + 5), (a, z1 - 5)), ((b, z0 + 5), (b, z1 - 5)), ((a, z0 + 5), (b, z0 + 5)), ((a, z1 - 5), (b, z1 - 5)), ((a, (z0 + z1) / 2 - 9), (b, (z0 + z1) / 2 - 9)), ((a, (z0 + z1) / 2 + 9), (b, (z0 + z1) / 2 + 9))): bar('paint', V3(p, y + .0), V3(q, y + .0), .09, '#f2f2ee')
                fence([(a, (z0 + z1) / 2), (b, (z0 + z1) / 2)], 'rail', .95, '#555')
            fence(along(LineString(g.buffer(-.5).exterior.coords), 6), 'rail', 2.6, '#5d7f6a')
    slide(*R_(1460, 966), .3); swing(*R_(1452, 985)); slide(*R_(1300, 955), 1.2); swing(*R_(1090, 505), .4)
    # 난계로 모퉁이 옹벽의 단지 이름판과 바위
    def onwall(px, py, k, w, h, y0): 
        g = min(geoms(SITE), key=lambda g: g.exterior.distance(Point(px, py))); L = LineString(g.exterior.coords); d = L.project(Point(px, py)); a, b = L.interpolate(d - w * S / 2), L.interpolate(d + w * S / 2); m = ((a.x + b.x) / 2, (a.y + b.y) / 2); n = (-(b.y - a.y), b.x - a.x); l = hypot(*n); s = 1 if not g.contains(Point(m[0] + n[0] / l * 2, m[1] + n[1] / l * 2)) else -1
        p, q = (a, b) if s > 0 else (b, a); y = Y(float(outer(m[0] + s * n[0] / l * 2, m[1] + s * n[1] / l * 2)[0])) + y0; sign(k, (X(p.x), Z(p.y)), (X(q.x), Z(q.y)), y, y + h, .22); return m, (s * n[0] / l, s * n[1] / l), y - y0
    onwall(176, 389, 'bsapt', 9, 2.8, 2.6); m, n, y = onwall(170, 382, 'rock', .01, .01, 0); r = (m[0] + n[0] * 2.6, m[1] + n[1] * 2.6); blob(X(r[0]), y + 1.1, Z(r[1]), 1.9, 1.3, .8, '#c9c6bd')
    r_ = RD['지하주차장 길']; e, e0 = r_.line.interpolate(r_.L), r_.line.interpolate(r_.L - 3); q = np.array((e.x - e0.x, e.y - e0.y)) / dist((e.x, e.y), (e0.x, e0.y)); n = np.array((q[1], -q[0])); yb = Y(float(r_.h(e.x, e.y)) + .1); D_ = lambda a, o: (e.x - q[0] * o - n[0] * a * S, e.y - q[1] * o - n[1] * a * S)      # 지하주차장 문(길 끝 옹벽)
    for m_, a, z0, z1, o, col in (('wall', 3.9, 0, 3.6, .12, None), ('paint', 3.2, 0, 2.7, .2, '#141517')): quad(m_, V3(D_(a, o), yb + z0), V3(D_(-a, o), yb + z0), V3(D_(-a, o), yb + z1), V3(D_(a, o), yb + z1), None, col)
    # 나무: 옹벽 위 비탈은 빽빽하게, 동 앞은 드문드문
    av = unary_union([ALLF.buffer(5), unary_union([r[1] for r in REG if r[0] in ('lot', 'drive', 'play', 'tennis', 'pave')]).buffer(2.6)]); T = []
    def plant(poly, n, kinds, gap, s=(.8, 1.1)):
        b = poly.bounds; k = 0; poly = poly.difference(av); shapely.prepare(poly)
        for _ in range(n * 40):
            if k >= n: break
            p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
            if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
            T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
    I = SITE.buffer(-2.6)
    plant(BLK['bk'].buffer(-2.6), 60, ['round', 'round', 'maple', 'pine'], 9, (.8, 1.1)); plant(BLK['bw1'].buffer(-2.6), 14, ['pine', 'round'], 10, (.6, .9)); plant(BLK['bm'].buffer(-2.2).intersection(box(0, 640, 900, 999)), 34, ['round', 'maple'], 9, (.7, .9))
    for b, n in (('b5', 58), ('b3', 44), ('b2', 30), ('b22', 34), ('b1', 90)): plant(BLK[b].buffer(-2.8), n, ['round', 'round', 'ginkgo', 'pine', 'maple'], 12, (.7, 1.05))
    for k in ('b5', 'b3', 'b2', 'b22', 'b1'):
        for p in along(LineString(max(geoms(BLK[k].buffer(-4)), key=lambda g: g.area).exterior.coords), 46):
            if not av.contains(Point(p)): lamp(*p)
    # ── 꼬마에디슨어린이집·관리사무소(분홍 타일 2층) ──
    e = PADG['edison']; c = R_(1229, 1201); f = Fr(*c); y = Y(-22.4); box3('pink', f, -6.5, 6.5, -5.5, 6.5, y - 1, y + 6.4); box3('wall', f, -7.3, 7.3, -6.3, 7.3, y + 6.4, y + 6.8, faces='nsewtb'); box3('pink', f, -4.5, 6.0, 6.5, 24, y - 1, y + 3.4); box3('wall', f, -5.1, 6.6, 6.5, 24.6, y + 3.4, y + 3.75, '#6c7f7a', 'nsewtb')
    P = lambda a, b: (f(a, b, 0)[0], f(a, b, 0)[2])
    for a, z in ((-5.2, 1), (2.8, 1), (-5.2, 4), (3, 4.2)): quad('twin1', *[f(a + u, -5.55, y + z + v) for u, v in ((1.4, 0), (0, 0), (0, 1.5), (1.4, 1.5))], ((0, 1), (1, 1), (1, 0), (0, 0)))
    for b in (8, 12, 16, 20): quad('twin1', *[f(6.05, b + u, y + 1 + v) for u, v in ((1.6, 0), (0, 0), (0, 1.5), (1.6, 1.5))], ((0, 1), (1, 1), (1, 0), (0, 0)))
    sign('edison', P(1.6, -5.5), P(-3.6, -5.5), y + 3.6, y + 5.5); sign('golfc', P(6.5, 5.6), P(6.5, -.6), y + 4.6, y + 6.0); sign('office', P(6.5, 5), P(6.5, .5), y + 2.9, y + 3.6)
    # ── 하나아파트(필로티 1층 + 6층) ──
    c = R_(1230, 1300); f = Fr(*c, radians(-8)); y = Y(-32.4); a0, a1, b0, b1 = -7.5, 7, -14, 14; box3('maroon', f, a0, a1, b0, b1, y - 1, y + 3.4); box3('aptw', f, a0 + .3, a1, b0, b1, y + 3.4, y + 3.4 + 2.8 * 6, faces='sew'); box3('wall', f, a0 + .3, a1, b0, b1, y + 3.4, y + 20.2, '#fff', 'n'); box3('wall', f, a0 - .3, a1 + .4, b0 - .4, b1 + .4, y + 20.2, y + 20.7, '#fff', 'nsewtb')
    P = lambda a, b: (f(a, b, 0)[0], f(a, b, 0)[2])
    for b in (-11, 5): box3('paint', f, a0 - .06, a0, b, b + 6, y, y + 2.6, '#1b1a1a', 'w')
    sign('hanaapt', P(a0, -4), P(a0, 4), y + 2.2, y + 3.1)
    # ── 경동유치원 ──
    c = R_(1567, 1508); f = Fr(*c); y = Y(-18.0); box3('wall', f, -9, 9, -7, 7, y - 1, y + 7, '#fff'); box3('paint', f, -9.5, 9.5, -7.5, 7.5, y + 7, y + 7.4, '#7f8f96', 'nsewtb'); cy = f(-8, 6.5, 0); cyl('paint', cy[0], cy[2], y - 1, y + 9.4, 3.6, n=8, col='#dcc45e'); cyl('paint', cy[0], cy[2], y + 3, y + 8.4, 3.66, n=8, col='#4a5c66', cap=False); cyl('paint', cy[0], cy[2], y + 9.4, y + 10, 4, n=8, col='#a88a4a'); q = f(9.5, 5, 0); cyl('paint', q[0], q[2], y - 1, y + 5.4, 3, n=10, col='#6f98a6')
    P = lambda a, b: (f(a, b, 0)[0], f(a, b, 0)[2])
    for a in (-3, .5, 4):
        for z in (1, 4.2): quad('twin1', *[f(a + u, 7.04, y + z + v) for u, v in ((0, 0), (2.2, 0), (2.2, 1.7), (0, 1.7))], ((0, 1), (1, 1), (1, 0), (0, 0))); quad('twin1', *[f(a + u, -7.04, y + z + v) for u, v in ((2.2, 0), (0, 0), (0, 1.7), (2.2, 1.7))], ((0, 1), (1, 1), (1, 0), (0, 0)))
    sign('kg', P(7, -7), P(-1, -7), y + 6, y + 7.6)
    save(os.path.join(OUT, 'danji.glb'), 'ByeoksanGround'); G.clear()
exec(open(os.path.join(HERE, 'mall.py'), encoding='utf8').read())
G.clear(); exec(open(os.path.join(HERE, 'west_shops.py'), encoding='utf8').read())

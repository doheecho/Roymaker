# 땅: 바닥면·옹벽·난간·차선·주차칸·차·나무·가로등·전봇대·놀이터. 아홉 조각(약 300m 네모)으로 나눈 GLB
from landmarks import *
TS_ = 300.; TC = lambda x, z: (int((x + 455) // TS_), int((z + 400) // TS_))
TILE = {}
def tl(x, z):
    k = TC(x, z)
    if k not in TILE:                                     # 장의 원점은 부지 안에 둔다(밖이면 이웃 블록 땅 높이에 얹혀 뜨거나 가라앉는다)
        c = (-455 + TS_ * (k[0] + .5), -400 + TS_ * (k[1] + .5)); IN_ = SITE.buffer(-5); q = Point(c) if IN_.contains(Point(c)) else shapely.ops.nearest_points(IN_.intersection(box(c[0] - 150, c[1] - 150, c[0] + 150, c[1] + 150)) if not IN_.intersection(box(c[0] - 150, c[1] - 150, c[0] + 150, c[1] + 150)).is_empty else IN_, Point(c))[0]; TILE[k] = Mesh((round(q.x, 2), 0, round(q.y, 2)))
    return TILE[k]
CPLX = [('k', PG((430, 690), (1010, 90), (1330, 330), (1400, 400), (1330, 620), (1060, 800), (800, 1030), (600, 850))), ('g', PG((230, 770), (600, 800), (800, 1040), (860, 1130), (800, 1230), (560, 1260), (360, 1230), (240, 1150))), ('hh', PG((960, 1580), (1500, 1560), (1640, 1480), (1990, 1480), (1985, 2200), (1400, 2060), (1000, 1760))), ('sb', PG((1040, 1850), (1420, 1850), (1420, 2200), (1100, 2200))), ('m', PG((1150, 800), (1560, 600), (1960, 500), (1960, 900), (1720, 1130), (1700, 1410), (1380, 1400), (1340, 1060), (1150, 1050))), ('oh', PG((1985, 1330), (2520, 1300), (2500, 1600), (2200, 2260), (2000, 2240)))]
[shapely.prepare(g) for _, g in CPLX]
WM = dict(k='rwall', g='rubble', hh='stone', sb='stone', m='flute', oh='rwall'); RM_ = dict(k='rail_g', g='rail_w', hh='rail_d', sb='rail_g', m='rail_w', oh='rail_g')
def cx(x, z):
    p = Point(x, z)
    for n, g in CPLX:
        if g.contains(p): return n
    return 'w'
SLD = {'road': 5., 'walk': 5., 'pad': 9., 'base': 7.}
def surfaces():
    for (t, n, g, h, m) in REG:
        slope = t in ('road', 'walk', 'base') or n in ('h_l1', 'h_l2', 'm102w', 'm109lot', 'm_stair'); cs = SLD[t] if slope or g.area > 4000 else 14.; kind = RBY[n].kind if t in ('road', 'walk') else ''; col = None; tx = TEX[m][1]
        for c in cells(g, cs):
            V, T = tris(c)
            if not len(T): continue
            c0 = c.representative_point(); M = tl(c0.x, c0.y); Y = h(V[:, 0], V[:, 1]) / S; a, b, d = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; s_ = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (d[:, 0] - a[:, 0]); T = np.where((s_ > 0)[:, None], T[:, [0, 2, 1]], T); mm = m
            if n == 'town': col = (.62, .6, .56)
            t2 = TEX[mm][1]; M.add(mm, np.column_stack([V[:, 0], Y, V[:, 1]]), np.column_stack([V[:, 0] / t2[0], V[:, 1] / t2[1]]), W1 if col is None else col, T)
        # 둘레: 옆 구역보다 높으면 벽, 많이 높으면 난간
        for ri, R_ in enumerate([g.exterior] + list(g.interiors)):
            ccw = R_.is_ccw if ri == 0 else not R_.is_ccw; C_ = np.array(R_.coords)[:, :2]; L_ = LineString(C_); n_ = max(3, int(L_.length / 2.6)); ds = np.unique(np.r_[np.linspace(0, L_.length, n_), [L_.project(Point(p)) for p in C_[1:-1]]]); P = np.array([L_.interpolate(d).coords[0] for d in ds]); D_ = np.diff(P, axis=0); l = np.hypot(*D_.T); k = l > .02; Q0, Q1, D_, l = P[:-1][k], P[1:][k], D_[k], l[k]; o = np.column_stack([D_[:, 1], -D_[:, 0]]) / l[:, None] * (1 if ccw else -1); mid = (Q0 + Q1) / 2 + o * .16
            out = region(mid[:, 0], mid[:, 1]); ins = np.zeros(len(mid), bool); ho = gha(mid[:, 0], mid[:, 1]) / S; q0, q1 = Q0 + o * .16, Q1 + o * .16; h0, h1 = h(Q0[:, 0], Q0[:, 1]) / S, h(Q1[:, 0], Q1[:, 1]) / S; n0, n1 = gha(q0[:, 0], q0[:, 1]) / S, gha(q1[:, 0], q1[:, 1]) / S; _o = (out < 0) & (shapely.distance(SE, shapely.points(mid[:, 0], mid[:, 1])) < 1.2); n0, n1 = np.where(_o, np.minimum(n0, (SEH - 1) / S), n0), np.where(_o, np.minimum(n1, (SEH - 1) / S), n1); run = 0.; dr = np.maximum(h0 - n0, h1 - n1)
            rr = region(mid[:, 0], mid[:, 1])
            for i in range(len(l)):
                if dr[i] < .035: continue
                a, b = (Q1[i], Q0[i]) if ccw else (Q0[i], Q1[i]); ya, yb, za, zb = (h1[i], h0[i], n1[i], n0[i]) if ccw else (h0[i], h1[i], n0[i], n1[i]); M = tl(*mid[i]); c_ = cx(*mid[i]); big = dr[i] > .5; w = WM.get(c_, 'rwall') if big else 'curb'; za, zb = min(za, ya), min(zb, yb); t2 = TEX[w][1]; u0, u1 = run / t2[0], (run + l[i]) / t2[0]; run += l[i]; y_ = lambda v: (v / t2[1]) if big else 0.
                M.add(w, [(a[0], za - .12, a[1]), (b[0], zb - .12, b[1]), (b[0], yb, b[1]), (a[0], ya, a[1])], [(u0, -y_(za)), (u1, -y_(zb)), (u1, -y_(yb)), (u0, -y_(ya))] if big else [(u0, .9), (u1, .9), (u1, .1), (u0, .1)], W1, [(0, 1, 2), (0, 2, 3)])
                if dr[i] > 1.1 and not (rr[i] >= 0 and REG[rr[i]][0] == 'base' and dr[i] < 1.8):
                    f = np.array(o[i]) * -.14; a_, b_ = a + f, b + f; r_ = RM_.get(c_, 'rail_g'); M.add(r_, [(a_[0], ya, a_[1]), (b_[0], yb, b_[1]), (b_[0], yb + 1.1, b_[1]), (a_[0], ya + 1.1, a_[1])], [(run / 2, 1), ((run - l[i]) / 2, 1), ((run - l[i]) / 2, 0), (run / 2, 0)], W1, [(0, 1, 2), (0, 2, 3)])
shapely.prepare(TOWNU); in_town = lambda x, z: TOWNU.contains(Point(x, z))
BUILT = unary_union([b['g'] for b in BL] + [TWF] + LMB).buffer(.2); shapely.prepare(BUILT)
SIN = SITE.buffer(.25); shapely.prepare(SIN)
def hems():                                              # 어귀에서 게임 보도가 끊기는 자리에 깔아 두는 보도 블록(게임 보도보다 낮다)
    R_ = [(DOK, 12.5 / S), (HAN.line, HAN.hw), (H3.line, H3.hw)]; core = unary_union([l.buffer(w - .1, cap_style=2) for l, w in R_]); g = PUBB.difference(core).intersection(SITE.buffer(7)).intersection(unary_union([l.buffer(w + 6, cap_style=2) for l, w in R_]))
    for q in geoms(g, .5):
        for c in cells(q, 4.):
            V, T = tris(c)
            if not len(T): continue
            c0 = c.representative_point(); a, b, d = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; s_ = (b[:, 0] - a[:, 0]) * (d[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (d[:, 0] - a[:, 0]); T = np.where((s_ > 0)[:, None], T[:, [0, 2, 1]], T); t2 = TEX['pave'][1]; tl(c0.x, c0.y).add('pave', np.column_stack([V[:, 0], (pubh(V[:, 0], V[:, 1]) + .1) / S, V[:, 1]]), np.column_stack([V[:, 0] / t2[0], V[:, 1] / t2[1]]), W1, T)
def ribbon(line, w, m, col, off=0., y=.03, d0=0, d1=None, step=4., dash=None, hf=None):
    d1 = line.length if d1 is None else d1; ds = np.arange(d0, d1, step if not dash else dash[0] + dash[1])
    for d in ds:
        a, b = d, min(d1, d + (step if not dash else dash[0])); p, q = np.array(line.interpolate(a).coords[0]), np.array(line.interpolate(b).coords[0]); v = q - p; l = np.hypot(*v)
        if l < .05: continue
        v /= l; n = np.array((-v[1], v[0])); e0 = np.array(line.interpolate(max(0, a - .2)).coords[0]); e1 = np.array(line.interpolate(min(line.length, a + .2)).coords[0]); u = (e1 - e0) / max(1e-6, np.hypot(*(e1 - e0))); na = np.array((-u[1], u[0])); e0 = np.array(line.interpolate(max(0, b - .2)).coords[0]); e1 = np.array(line.interpolate(min(line.length, b + .2)).coords[0]); u = (e1 - e0) / max(1e-6, np.hypot(*(e1 - e0))); nb = np.array((-u[1], u[0]))
        P = [p + na * (off + w / 2), q + nb * (off + w / 2), q + nb * (off - w / 2), p + na * (off - w / 2)]; X_ = np.array(P)
        if not shapely.contains_xy(SIN, X_[:, 0], X_[:, 1]).all(): continue      # 부지 밖(큰길 위)에는 긋지 않는다
        Y = (gha(X_[:, 0], X_[:, 1]) if hf is None else hf(X_[:, 0], X_[:, 1])) / S + y; tl(*p).add(m, np.column_stack([X_[:, 0], Y, X_[:, 1]]), [(0, 0)] * 4, lin(col), [(0, 1, 2), (0, 2, 3)])
def markings():
    for r in RD:
        if r.hw > 3.5 and r.name not in ('h_w',): ribbon(r.line, .13, 'line', '#d9a92e', 0, d0=6, dash=(3, 3.4), hf=r.at)
        if r.hw >= 3.3: [ribbon(r.line, .11, 'line', '#dedede', s_ * (r.hw - .3), d0=3, step=6, hf=r.at) for s_ in (1, -1)]
        if r.kind == 'yellow': ribbon(r.line, r.hw * 2 - .1, 'line', '#cf9a35', 0, .02, step=3, hf=r.at)
        if r.kind == 'brown': ribbon(r.line, r.hw * 2 - .1, 'line', '#8d5f4b', 0, .02, step=3, hf=r.at)
    def bump(road, p, n=5):                               # 과속방지턱(노랑·흰 줄)
        r = RBY[road]; d = r.line.project(Point(L(p))); [ribbon(r.line, r.hw * 2 - .5, 'line', '#e2b233' if k % 2 else '#e9e9e6', 0, .04 + .05 * sin(pi * (k + .5) / n), d + k * .55 - n * .27, d + k * .55 + .5 - n * .27, step=1, hf=r.at) for k in range(n)]
    for q in (('m_gate', (1640, 1105)), ('m_gate', (1700, 908)), ('m_back', (1858, 585)), ('k_ring1', (1180, 548)), ('k_ring1', (790, 708)), ('k_gate', (1092, 700)), ('g_gate', (655, 992)), ('a_gate', (1340, 1645)), ('a_gate', (1813, 1900)), ('a_7', (1760, 1498)), ('h_main', (2203, 1560)), ('h_main', (2207, 1738)), ('r39', (620, 1385)), ('r39', (480, 1605))): bump(*q)
STALL = []
def stalls(x0, y0, x1, y1, side, name=None, dp=5., p=.72, w=2.45):          # 선분을 따라 늘어선 주차칸. side: 선에서 칸이 놓이는 쪽(+1 = 오른쪽)
    a, b = np.array(L((x0, y0))), np.array(L((x1, y1))); l = np.hypot(*(b - a)); d = (b - a) / l; n = np.array((-d[1], d[0])) * side; k = int(l / w); w_ = l / max(1, k); r = random.Random(int(x0 * 7 + y0))
    for i in range(k + 1):
        q0, q1 = a + d * w_ * i, a + d * w_ * i + n * dp; ribbon(LineString([q0, q1]), .1, 'line', '#e4e4e0', y=.03, step=9)
        if i < k:
            c = a + d * w_ * (i + .5) + n * dp / 2
            if r.random() < p and not BUILT.contains(Point(c)):
                hs_ = gha([c[0] + n[0] * 1.8, c[0] - n[0] * 1.8], [c[1] + n[1] * 1.8, c[1] - n[1] * 1.8]) / S
                if abs(hs_[0] - hs_[1]) < .35: s_ = r.choice((1, -1)); car(tl(*c), c[0], float(hs_.mean()) + .02, c[1], atan2(n[1] * s_, n[0] * s_), r)
    ribbon(LineString([a + n * dp, b + n * dp]), .1, 'line', '#e4e4e0', y=.03, step=5)
PARK = [(748, 535, 852, 425, -1), (790, 540, 870, 455, 1), (850, 388, 745, 500, -1), (700, 628, 628, 735, 1), (745, 660, 640, 770, -1), (1052, 590, 1205, 428, 1), (1085, 595, 1225, 462, 1), (1115, 632, 1260, 492, 1), (900, 600, 985, 570, 1), (880, 690, 1000, 580, -1), (905, 655, 980, 590, 1), (735, 912, 875, 785, 1), (757, 940, 890, 812, 1), (795, 975, 925, 838, 1), (668, 882, 712, 915, 1),
        (413, 1085, 413, 915, -1), (448, 915, 448, 1090, -1), (461, 1090, 461, 930, -1), (492, 940, 492, 1085, -1), (529, 1085, 529, 950, 1), (440, 890, 500, 825, 1), (655, 1010, 735, 1062, 1), (680, 1180, 780, 1172, 1), (680, 1212, 780, 1206, -1),
        (1110, 1622, 1230, 1615, 1), (1300, 1665, 1480, 1655, 1), (1545, 1668, 1775, 1656, 1), (1060, 1608, 1480, 1625, -1, .8), (1510, 1628, 1770, 1617, -1), (1478, 1770, 1484, 1870, 1), (1556, 1785, 1566, 1940, -1), (1612, 1846, 1680, 1846, 1), (1604, 1815, 1680, 1808, -1), (1832, 1670, 1832, 1910, -1), (1898, 1560, 1908, 1690, 1), (1950, 1965, 1962, 2140, -1), (1845, 1970, 1852, 2130, 1),
        (1345, 830, 1400, 890, 1), (1352, 1030, 1352, 990, -1), (1760, 955, 1888, 868, 1), (1815, 1000, 1785, 955, 1), (1710, 985, 1750, 1045, 1), (1600, 1066, 1690, 1040, 1), (1560, 1125, 1618, 1225, 1), (1470, 1175, 1535, 1205, 1), (1645, 1245, 1575, 1135, 1), (1225, 880, 1170, 918, -1), (1560, 640, 1480, 700, -1), (1470, 715, 1390, 775, -1), (1760, 590, 1690, 625, -1),
        (2020, 1446, 2190, 1438, 1), (2040, 1520, 2180, 1512, -1), (2040, 1478, 2180, 1471, 1), (2020, 1620, 2020, 1700, -1), (2055, 1700, 2055, 1620, -1), (2090, 1620, 2090, 1700, -1), (2120, 1700, 2120, 1620, -1), (2155, 1620, 2155, 1700, -1), (2138, 1835, 2136, 1980, -1), (2320, 1450, 2392, 1450, 1), (2330, 1540, 2400, 1535, -1), (1198, 1900, 1285, 1905, 1), (1120, 1985, 1180, 1985, 1), (1745, 1240, 1700, 1315, 1), (1780, 1195, 1845, 1170, 1), (1950, 1270, 2000, 1245, -1), (2020, 1360, 2090, 1338, 1)]
def props():
    r = random.Random(20270102)
    for q in PARK: stalls(*q[:5], p=q[5] if len(q) > 5 else .7)
    # ── 나무 ── 잔디 단과 비탈, 산기슭. 실제 9m 간격
    pts = []; bb = OUTER.bounds; noT = unary_union([r_.buf(1.6) for r_ in RD] + [PUBB.buffer(1.2), BUILT.buffer(2.4)]); shapely.prepare(noT); SI = SITE.buffer(-2); shapely.prepare(SI); grid_ = {}
    def free(x, z, gap):
        i, j = int(x // 9), int(z // 9)
        return all(hypot(x - u, z - v) > gap for a in range(i - 1, i + 2) for b in range(j - 1, j + 2) for u, v in grid_.get((a, b), ()))
    X_ = np.array([(r.uniform(bb[0], bb[2]), r.uniform(bb[1], bb[3])) for _ in range(26000)]); rg = region(X_[:, 0], X_[:, 1]); Hh = gha(X_[:, 0], X_[:, 1]) / S; ok = shapely.contains_xy(SI, X_[:, 0], X_[:, 1]) & ~shapely.contains_xy(noT, X_[:, 0], X_[:, 1]); nT = 0
    for (x, z), k, y, o in zip(X_, rg, Hh, ok):
        if not o or k < 0: continue
        t, n, g, h, m = REG[k]
        if not (t == 'base' or m in ('lawn', 'park')) or not free(x, z, 9.): continue
        c_ = cx(x, z); wood = t == 'base' and c_ == 'w' and not in_town(x, z)
        if in_town(x, z) and r.random() < .7: continue
        if t == 'pad' and g.boundary.distance(Point(x, z)) < 1.0: continue
        if nT > 900: break
        kind = 'round' if r.random() < (.8 if wood else .72) else r.choice(('pine', 'pine', 'pine', 'fall', 'gink')); ht = r.uniform(7, 11) if wood else r.uniform(5, 8.5); rd_ = ht * r.uniform(.24, .31) if kind != 'pine' else ht * .25; tree(tl(x, z), x, y, z, ht, rd_, r, kind); grid_.setdefault((int(x // 9), int(z // 9)), []).append((x, z)); nT += 1
    print('나무', nT); nS = 0
    for (x, z), k, y, o in zip(X_[::3], rg[::3], Hh[::3], ok[::3]):
        if o and k >= 0 and REG[k][0] == 'pad' and REG[k][4] == 'lawn' and nS < 420: shrub(tl(x, z), x, y, z, r.uniform(.6, 1.1), r.uniform(.8, 1.3), r); nS += 1
    # ── 가로등·전봇대 ──
    for rn in ('k_ring1', 'g_gate', 'a_gate', 'm_gate', 'm_nw', 'h_main', 'r39', 's_a'):
        q = RBY[rn]
        for i, d in enumerate(np.arange(14, q.line.length - 8, 34)):
            p, p2 = np.array(q.line.interpolate(d).coords[0]), np.array(q.line.interpolate(d + .5).coords[0]); u = (p2 - p) / np.hypot(*(p2 - p)); n = np.array((-u[1], u[0])) * (1 if i % 2 else -1); c = p + n * (q.hw + .6)
            if noT.contains(Point(p + n * (q.hw + 3))) and BUILT.distance(Point(c)) < .4: continue
            F = Frame(tl(*c), (c[0], g1(c) / S, c[1]), tuple(u)); F.cyl('metal', 0, 0, -.3, 6.2, .08, .06, 6, '#6d7472'); s_ = -1 if np.dot(F.n, n) > 0 else 1; F.bar('metal', (0, 6.2, 0), (0, 6.45, s_ * 1.5), .07, '#6d7472'); F.box('lamp', -.14, .14, 6.36, 6.5, s_ * 1.5 - .3, s_ * 1.5 + .3, '#f2ecd8', 'flrbtd')
    for rn, st in (('y_main', 30), ('r39', 42), ('a_w1', 30), ('b_low', 30), ('y_w2', 30)):
        q = RBY[rn]; prev = None
        for d in np.arange(8, q.line.length - 4, st):
            p, p2 = np.array(q.line.interpolate(d).coords[0]), np.array(q.line.interpolate(d + .5).coords[0]); u = (p2 - p) / np.hypot(*(p2 - p)); n = np.array((-u[1], u[0])); c = p + n * (q.hw + .1); y = g1(c) / S; F = Frame(tl(*c), (c[0], y, c[1]), tuple(u)); F.cyl('conc0', 0, 0, -.3, 9.6, .16, .11, 7, '#9a978e'); F.box('metal', -.05, .05, 8.6, 8.72, -.9, .9, '#7c8080', 'flrbtd'); F.cyl('paint', 0, .42, 6.9, 7.9, .26, n=8, col='#8b9092') if r.random() < .5 else None
            F.box('paint', -.17, .17, .1, 1.7, -.17, .17, '#d9b23a', 'flrb')
            if prev is not None:
                for w_ in (-.8, 0, .8):
                    A_, B_ = prev[0] + prev[2] * w_, c + n * w_; 
                    for t0 in range(4): a, b = t0 / 4, (t0 + 1) / 4; P = [(A_ + (B_ - A_) * t, prev[1] + (y - prev[1]) * t + 8.75 - 2.4 * t * (1 - t)) for t in (a, b)]; G = Frame(tl(*c), (0, 0, 0), (1, 0)); G.bar('dark', (P[0][0][0], P[0][1], P[0][0][1]), (P[1][0][0], P[1][1], P[1][0][1]), .035, '#1c1d1e')
            prev = (c, y, n)
    # ── 놀이터 ──
    for p, c1, c2_ in (((2085, 1797), '#c8403a', '#3a7ac0'), ((1595, 925), '#e0a030', '#3a9a6a'), ((1650, 1905), '#3a7ac0', '#d8b030'), ((628, 968), '#e07a3a', '#3a8ac0'), ((1262, 1005), '#3a9a6a', '#c8403a'), ((2330, 1325), '#c8403a', '#3a9a6a')):
        q = L(p); F = Frame(tl(*q), (q[0], g1(q) / S, q[1]), (.9, .43)); [F.cyl('paint', x, w, 0, 3.0, .07, n=6, col=c2_) for x in (-.8, .8) for w in (-.8, .8)]; F.box('paint', -.9, .9, 1.35, 1.45, -.9, .9, '#8a6a44', 'flrbtd'); F.M.add('paint', [F.p(-1.2, 3.0, 1.2), F.p(1.2, 3.0, 1.2), F.p(1.2, 3.0, -1.2), F.p(-1.2, 3.0, -1.2), F.p(0, 4.0, 0)], [(0, 0)] * 5, lin(c1), [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]); F.quad('paint', (.9, 1.42, .4), (3.6, .15, .4), (3.6, .15, -.4), (.9, 1.42, -.4), col=c1); [F.bar('paint', (.9, 1.6, w), (3.6, .35, w), .08, c1) for w in (-.42, .42)]; [F.bar('paint', (-.9, .3 * k, -.4), (-.9, .3 * k, .4), .06, c2_) for k in range(1, 5)]
        G = F.sub(-4.5, 0, 1.5); [G.bar('paint', (x, 0, w), (x, 2.3, 0), .08, c2_) for x in (-1.6, 1.6) for w in (-.7, .7)]; G.bar('paint', (-1.6, 2.3, 0), (1.6, 2.3, 0), .09, c2_); [(G.bar('dark', (x, .55, 0), (x, 2.3, 0), .03, '#444'), G.box('paint', x - .25, x + .25, .5, .56, -.12, .12, '#333', 'flrbtd')) for x in (-.7, .7)]
    # ── 단지 어귀 ── 경비실·차단기
    for rn, p in (('k_gate', (1100, 706)), ('a_gate', (1030, 1662)), ('m_gate', (1678, 1318)), ('h_main', (2262, 1340)), ('m_back', (1868, 560))):
        q = RBY[rn]; d = q.line.project(Point(L(p))); p0, p1 = np.array(q.line.interpolate(d - .5).coords[0]), np.array(q.line.interpolate(d + .5).coords[0]); u = (p1 - p0) / np.hypot(*(p1 - p0)); F = Frame(tl(*p0), (p0[0], q.at(*p0)[0] / S, p0[1]), tuple(u)); F.box('paint', -1.1, 1.1, 0, 2.5, -.55, .55, '#9aa0a2', 'flrb'); F.box('paint', -1.25, 1.25, 2.5, 2.65, -.7, .7, '#55595c', 'flrbt'); [F.box('carg', -.9, .9, 1.1, 2.1, s_ * .56 - .005, s_ * .56 + .005, '#39464c', 'fb') for s_ in (-1, 1)]
        for s_ in (-1, 1): F.box('paint', s_ * 2.6 - .15, s_ * 2.6 + .15, 0, 1.05, s_ * .5 - .15, s_ * .5 + .15, '#e0ae25', 'flrbt'); F.bar('paint', (s_ * 2.6, .95, s_ * .5), (s_ * 2.6, 1.05, s_ * (q.hw - .2)), .08, '#e8e8e4')
    # ── 운동장 선 ──
    def poly_line(P, c='#f2f2ee', w=.12, close=True): Q = [L(p) for p in P]; ribbon(LineString(Q + (Q[:1] if close else [])), w, 'line', c, y=.03, step=3.)
    FP = [(1984, 1097), (2084, 1032), (2171, 1172), (2074, 1237)]; poly_line(FP); m0, m1 = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in ((FP[0], FP[3]), (FP[1], FP[2]))]; poly_line((m0, m1), close=False); c0 = ((m0[0] + m1[0]) / 2, (m0[1] + m1[1]) / 2); poly_line([(c0[0] + 17 * cos(t), c0[1] + 17 * sin(t)) for t in np.linspace(0, 2 * pi, 20)][:-1])
    for k, (A_, B_, E_) in enumerate(((FP[0], FP[1], FP[3]), (FP[3], FP[2], FP[0]))): u = np.array(B_) - A_; v = (np.array(E_) - A_) / np.hypot(*(np.array(E_) - A_)) * 26; A2 = np.array(A_) + u * .22; B2 = np.array(A_) + u * .78; poly_line((tuple(A2), tuple(A2 + v), tuple(B2 + v), tuple(B2)), close=False)
    ell = lambda a, b: [(1240 + a * cos(t) * (1 if cos(t) > 0 else 1.02), 1222 + b * sin(t)) for t in np.linspace(0, 2 * pi, 40)][:-1]
    for a, b in ((108, 54), (118, 62)): poly_line(ell(a, b), '#e9e2d0')
    # ── 111동 앞 나무 울타리, 초등학교 담장 ──
    for rn, a, b, s_, m, h_ in (('han', (1450, 1414), (1662, 1420), -1, 'woodf', 1.9), ('han', (2080, 1290), (2240, 1252), -1, 'rail_y', 1.2), ('han', (985, 1300), (1095, 1275), -1, 'rail_y', 1.1)):
        r_ = HAN; d0, d1 = sorted(r_.line.project(Point(L(p))) for p in (a, b)); o = []
        for d in np.arange(d0, d1, 3.0):
            p, p2 = np.array(r_.line.interpolate(d).coords[0]), np.array(r_.line.interpolate(d + .5).coords[0]); u = (p2 - p) / np.hypot(*(p2 - p)); n = np.array((-u[1], u[0])) * s_; o.append(p + n * (r_.hw + r_.sw + .5))
        for p, q in zip(o, o[1:]):
            if SITE.contains(Point(p)) and SITE.contains(Point(q)): y0, y1 = gha([p[0], q[0]], [p[1], q[1]]) / S; F = Frame(tl(*p), (p[0], 0, p[1]), (q[0] - p[0], q[1] - p[1])); l = hypot(*(q - p)); [F.quad(m, *P, uv=[(0, 1), (l / TEX[m][1][0], 1), (l / TEX[m][1][0], 0), (0, 0)]) for P in (((0, y0 - .2, 0), (l, y1 - .2, 0), (l, y1 + h_, 0), (0, y0 + h_, 0)), ((l, y1 - .2, -.06), (0, y0 - .2, -.06), (0, y0 + h_, -.06), (l, y1 + h_, -.06))) ][:1 if m != 'woodf' else 2]
def sewall():                                            # 두무개길 옹벽 뒤판: 구역이 바뀌는 자리의 틈을 막는다
    t2 = TEX['rwall'][1]
    for d in np.arange(0, SE.length - .1, 3.):
        a, b = np.array(SE.interpolate(d).coords[0]), np.array(SE.interpolate(min(SE.length, d + 3)).coords[0]); u = (b - a) / max(1e-6, np.hypot(*(b - a))); n = np.array((-u[1], u[0])); n = n if SITE.contains(Point((a + b) / 2 + n)) else -n
        if np.array((-u[1], u[0])) @ n > 0: a, b = b, a
        a, b = a + n * .2, b + n * .2; l = np.hypot(*(b - a)); ya, yb = [float(min(seh(*p)[0], g1(p + n * .4))) / S - .12 for p in (a, b)]; z0 = (SEH - 1) / S; tl(*a).add('rwall', [(a[0], z0, a[1]), (b[0], z0, b[1]), (b[0], yb, b[1]), (a[0], ya, a[1])], [(0, -z0 / t2[1]), (l / t2[0], -z0 / t2[1]), (l / t2[0], -yb / t2[1]), (0, -ya / t2[1])], W1, [(0, 1, 2), (0, 2, 3)])
def build_site(): surfaces(); hems(); sewall(); markings(); props(); return TILE
if __name__ == '__main__':
    import time; t = time.time(); build_site(); print(round(time.time() - t), '초')
    for k, M in TILE.items(): print(k, M.tris(), M.save(f'/home/claude/w/o/s_{k[0]}{k[1]}.glb'), tuple(M.o))

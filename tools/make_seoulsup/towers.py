# 아파트·큰 건물(동마다 GLB 하나). 좌표는 배치용 k. python3 towers.py [이름 일부…]
import sys; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
from bld import *
U_ = lambda *L: max(geoms(unary_union([Polygon(p).buffer(.4, join_style=2) for p in L]).buffer(-.4, join_style=2), 1), key=lambda q: q.area)
rnd = lambda P, r=2: (P if hasattr(P, 'area') else Polygon(P)).buffer(-r).buffer(2 * r, quad_segs=3).buffer(-r)
def base_y(g): c = np.array(g.exterior.coords); return float(gys(c).min())
def glassband(e, M, u0, u1, y0, y1, col, step=3.3, band='#c9cfd1', fin=None):        # 세로 유리 띠(층마다 가로 띠)
    n = max(1, int(round((y1 - y0) / step))); v = np.linspace(y0, y1, n + 1); k = np.random.RandomState(int(e.L * 31) % 99).randint(0, len(col), n)
    for i, c in enumerate(col): q = k == i; e.rect(M, 'glass', u0, u1, v[:-1][q], v[1:][q], -.12, c)
    M.quads('paint', [[e.p(u0, y0, 0), e.p(u0, y0, -.12), e.p(u0, y1, -.12), e.p(u0, y1, 0)], [e.p(u1, y0, -.12), e.p(u1, y0, 0), e.p(u1, y1, 0), e.p(u1, y1, -.12)]], None, band); e.box(M, 'paint', u0, u1, v[:-1] - .02, v[:-1] + .42, -.12, .03, band, 'ftb')
    if u1 - u0 > 2.2: m = np.arange(1, int((u1 - u0) / 1.5) + 1) * (u1 - u0) / (int((u1 - u0) / 1.5) + 1); e.box(M, 'paint', m - .03, m + .03, y0, y1, -.12, -.04, fin or band, 'flr')
def apt(M, g, nf, fh, wall, wc, gl, strip, seed=1, y0=None, y1st=5., win=(2.3, 1.65), gap=1.2, sv=.75, accent=None, top=3.2, glassy=.35, base='stone', bcol=None, sash='#f2f2f0', band=None):
    P = mring(g); y = base_y(g) if y0 is None else y0; r = random.Random(seed); H_ = y1st + nf * fh; rows = [(y1st + i * fh + sv, y1st + i * fh + sv + win[1]) for i in range(nf)]
    for e in ring_edges(P, y):
        if y1st: (e.holes(M, base, bays(e.L, 2.6, 1.0, .7), [(.25, y1st - 1.2)], -1, y1st, bcol, .25, ('#3f4c54', '#55636b'), '#6a6e70', .07, 1) if e.L > 4 else e.rect(M, base, 0, e.L, -1, y1st, 0, bcol)); e.box(M, 'paint', -.06, e.L + .06, y1st - .35, y1st + .05, 0, .12, strip, 'ftb')
        if e.L < 2.2: e.rect(M, wall, 0, e.L, y1st, H_, 0, accent if accent and e.L > .9 else wc); continue
        if e.L < 4.2 or r.random() < glassy: a = .45 if e.L < 9 else r.choice((.5, e.L * .5)); b = e.L - .45 if e.L < 9 else a + e.L * .42; e.rect(M, wall, 0, a, y1st, H_, 0, wc); glassband(e, M, a, b, y1st, H_, gl, fh, strip); (e.rect(M, wall, b, e.L, y1st, H_, 0, wc) if e.L - b < 3 else e.holes(M, wall, [(b + q, b + w) for q, w in bays(e.L - b, win[0], gap, .6)], rows, y1st, H_, wc, .18, gl, sash, .06, 1, u=(b, e.L))); continue
        e.holes(M, wall, bays(e.L, win[0], gap, .6), rows, y1st, H_, wc, .18, gl, sash, .06, 1)
        if band: q = [y1st + i * fh for i in range(0, nf + 1, band)]; e.box(M, 'paint', -.05, e.L + .05, np.array(q) - .12, np.array(q) + .12, 0, .07, strip, 'ftb')
    [e.rect(M, wall, 0, e.L, H_, H_ + 1.3, 0, wc) for e in ring_edges(P, y)]; parapet(M, P, y + H_, 1.3, wall, wc, strip, .3); G = Polygon(P).buffer(0); crown(M, G, y + H_, top, wall, wc, strip); return y + H_
def crown(M, G, y, h, wall, wc, strip, helip=False):       # 옥상 기계실
    q = G.buffer(-2.6, join_style=2)
    if q.is_empty or not h: return
    q = max(geoms(q, .1) or [q], key=lambda s: s.area); M.prism(wall, 'paint', q, y, y + h, wc, strip); c = q.representative_point()
    for e in ring_edges(list(shapely.geometry.polygon.orient(q, -1).exterior.coords)[:-1], y): 
        if e.L > 4: e.box(M, 'paint', np.arange(.5, e.L - .5, .5), np.arange(.5, e.L - .5, .5) + .12, .6, h - .6, 0, .08, strip, 'flr')
def podium(M, g, h, wall, wc, gl, nf=2, strip='#d8d6d0', shop=True, y0=None, roof=('lot', None)):
    P = mring(g); y = base_y(g) if y0 is None else y0; fh = h / nf
    for e in ring_edges(P, y):
        if e.L < 3: e.rect(M, wall, 0, e.L, -1, h, 0, wc); continue
        c = bays(e.L, 3.4, .5, .4)
        for i in range(nf): e.holes(M, wall, c, [(i * fh + (.15 if i == 0 else .7), (i + 1) * fh - .75)], -1 if i == 0 else i * fh, (i + 1) * fh, wc, .3, gl, '#4a4e50', .07, 1, rail=.72 if i == 0 else 0)
        if shop: k = np.arange(len(c)); r = random.Random(int(e.L * 9)); [e.rect(M, f'shop{r.randint(0, 3)}', a + .06, b - .06, .2, fh - 1.6, -.27, None, 'fit') for a, b in c if r.random() < .6]
        e.box(M, 'paint', -.05, e.L + .05, h - .3, h + .1, 0, .18, strip, 'ftb')
    [e.rect(M, wall, 0, e.L, h, h + 1.1, 0, wc) for e in ring_edges(P, y)]; parapet(M, P, y + h, 1.1, wall, wc, strip, .25, roof)
NAMES = {}
def make(name):
    def deco(f):
        NAMES[name] = f; return f
    return deco
def out(M, name, g): save(M, name, orig(g))
LB = []                                                   # 이름표: (이름, x, z, 층)
# ══ 서울숲 아이파크 리버포레 1·2차 ══
IPG = ('#7f9db4', '#8fadc2', '#6c8ba3')
IP = {101: (U_([(2609, 738), (2620, 728), (2676, 785), (2664, 798)], [(2652, 764), (2670, 744), (2683, 757), (2664, 776)], [(2636, 790), (2652, 776), (2664, 790), (2648, 804)]), 33), 102: (U_([(2483, 724), (2512, 720), (2522, 735), (2521, 764), (2492, 776)], [(2490, 783), (2500, 768), (2526, 764), (2530, 783), (2515, 799), (2498, 794)], [(2522, 767), (2570, 758), (2574, 776), (2528, 784)]), 33), 103: (U_([(2477, 600), (2492, 599), (2493, 613), (2500, 613), (2500, 646), (2483, 648)], [(2468, 657), (2484, 644), (2502, 646), (2508, 660), (2500, 673), (2482, 671)], [(2503, 646), (2551, 636), (2553, 657), (2502, 669)]), 33), 104: (U_([(2596, 590), (2606, 580), (2632, 603), (2620, 617), (2607, 606)], [(2622, 594), (2640, 583), (2652, 594), (2632, 607)]), 30), 105: (U_([(2593, 643), (2603, 633), (2652, 680), (2640, 691)], [(2622, 656), (2640, 640), (2665, 660), (2646, 679)], [(2612, 690), (2626, 676), (2642, 690), (2628, 706)]), 33),
      201: (U_([(2668, 855), (2681, 843), (2714, 881), (2700, 894)], [(2645, 862), (2660, 847), (2697, 884), (2682, 898)], [(2659, 908), (2700, 872), (2712, 884), (2672, 922)], [(2660, 908), (2682, 893), (2710, 914), (2697, 925), (2676, 928)]), 33), 202: (Polygon([(2533, 965), (2546, 943), (2622, 974), (2630, 989), (2620, 1006)]), 29), 203: (U_([(2507, 853), (2516, 844), (2552, 888), (2543, 897)], [(2508, 882), (2552, 850), (2560, 860), (2516, 896)], [(2516, 894), (2530, 880), (2539, 890), (2526, 903)]), 33), 204: (U_([(2573, 876), (2594, 857), (2611, 868), (2583, 890)], [(2583, 890), (2622, 860), (2631, 872), (2602, 908)]), 31)}
for k, (g, n) in IP.items():
    def f(k=k, g=g, n=n): M = Mesh(k); t = k in (102, 103, 202); apt(M, g, n, 2.95, 'panelw', '#f4f4f2' if not t else '#a4a8ac', IPG, '#d7dbdc' if not t else '#e6e8e8', k, accent='#5c6269' if not t else '#e9e9e6', y1st=5.5, base='br_brn', glassy=.42); sgn(M, g, n * 2.95 + 5.5, f'{k}', 'IPARK'); out(M, f'서울숲아이파크{k}동', g)
    NAMES[f'서울숲아이파크{k}동'] = f; LB.append((f'서울숲아이파크 리버포레 {"" if k < 200 else "2차 "}{k}동', g, n))
SGT = Signs()
def sgn(M, g, h, num, word=None, col='#3a3f44', wc='#1f4f8f'):     # 동 번호·이름(가장 넓은 벽 위쪽)
    E = sorted(ring_edges(mring(g), base_y(g)), key=lambda e: -e.L)[:2]; s = Signs()
    for i, e in enumerate(E): w = min(6., e.L * .7); s.add(num + 'n', num, '동', signim(w, 2.6, None, [(num, 'black', col, (0, 0, 1, 1))]), w, 2.6, e, (e.L - w) / 2, h - 3.4, .1); (s.add(num + 'w', word, '동', signim(w * 1.2, 1.6, None, [(word, 'mont' if word.isascii() else 'black', wc, (0, 0, 1, 1))]), w * 1.2, 1.6, e, (e.L - w * 1.2) / 2, h - 5.4, .1) if word and e.L > w * 1.25 else None)
    s.build(M, 60)
@make('서울숲아이파크상가')
def f():
    M = Mesh(5); 
    for g, h in ((Polygon([(2572, 572), (2640, 560), (2658, 602), (2626, 634), (2628, 645), (2664, 641), (2673, 708), (2611, 716), (2597, 690), (2586, 655), (2581, 610)]), 8.4), (Polygon([(2604, 733), (2624, 729), (2640, 745), (2655, 736), (2682, 731), (2690, 780), (2680, 802), (2611, 804)]), 8.4), (Polygon([(2530, 785), (2575, 777), (2577, 802), (2516, 801)]), 8.4), (Polygon([(2628, 962), (2655, 913), (2661, 927), (2642, 966), (2624, 1006), (2616, 990)]), 7.5), (Polygon([(2700, 896), (2716, 906), (2722, 954), (2702, 955), (2672, 928), (2698, 922)]), 11)): podium(M, g, h, 'br_brn', None, ('#50626e', '#62757f'), 2)
    out(M, '서울숲아이파크상가', IP1.union(IP2))
# ══ 갤러리아포레 ══
GF = {102: rnd([(2386, 1480), (2392, 1470), (2428, 1484), (2440, 1494), (2447, 1489), (2461, 1491), (2453, 1507), (2437, 1521), (2429, 1540), (2420, 1546), (2401, 1541), (2407, 1520), (2403, 1501), (2384, 1493)], 2.2), 101: rnd([(2532, 1530), (2546, 1518), (2561, 1524), (2597, 1516), (2598, 1531), (2583, 1540), (2581, 1556), (2565, 1580), (2563, 1592), (2546, 1590), (2549, 1568), (2546, 1548)], 2.2)}
for k, g in GF.items():
    def f(k=k, g=g):
        M = Mesh(k); P = mring(g); y = base_y(g); curtain(M, P, y - .5, 45, 3.5, ('#6f95a3', '#7ca2b0', '#64899a', '#88aebb'), '#aebfc4', .55, .1, '#9fb2b8', 1.6, .07, .06, k, top=3); yt = y - .5 + 45 * 3.5 + 3; parapet(M, P, yt, 1.2, 'paint', '#b6c4c8', '#c6d0d2', .3, ('conc', None)); G = Polygon(P); crown(M, G.buffer(-1), yt, 4, 'paint', '#a9b7bb', '#8ea0a6'); c = G.buffer(-4).representative_point()
        for a in ring_edges(P, y): a.box(M, 'paint', -.05, a.L + .05, [45 * 3.5 * .5 - .5, 45 * 3.5 * .995], [45 * 3.5 * .5 + .9, 45 * 3.5 * .995 + 1.2], 0, .35, '#dfe5e6', 'ftb')
        M.cyl('paint', c.x, c.y, yt + 4, yt + 4.3, 7, 7, 20, '#5f7f6a'); M.cyl('paint', c.x, c.y, yt + 4.3, yt + 4.34, 6.2, 6.2, 20, '#e7e4d6'); out(M, f'갤러리아포레{k}동', g)
    NAMES[f'갤러리아포레{k}동'] = f; LB.append((f'갤러리아포레 {k}동', g, 45))
@make('갤러리아포레상가')
def f():
    M = Mesh(9); C = Point(2487, 1556); ring = C.buffer(63, quad_segs=10).difference(C.buffer(46, quad_segs=10)).difference(Polygon([(2390, 1568), (2390, 1700), (2620, 1700), (2620, 1600)])).difference(unary_union(list(GF.values())).buffer(.5)); ring = max(geoms(ring, 5), key=lambda q: q.area); S_ = Polygon([(2428, 1548), (2436, 1542), (2546, 1572), (2544, 1592), (2536, 1592), (2428, 1560)]).difference(unary_union(list(GF.values())).buffer(.5)); S_ = max(geoms(S_, 5), key=lambda q: q.area)
    for g, h, nf in ((ring, 17, 4), (S_, 9, 2)): P = mring(g); y = base_y(g); curtain(M, P, y - .5, nf, h / nf, ('#7d9fad', '#93b3bf', '#6b8e9d'), '#d6dcdc', .6, .16, '#aab8bb', 1.7, .1, .07, 3); parapet(M, P, y - .5 + h, 1, 'paint', '#d6dcdc', '#e6e9e8', .25, ('grass', None))
    y = gy(2487, 1550); t = np.linspace(-1, 1, 15); ax = np.array((sin(radians(14)), cos(radians(14)))); ay = np.array((ax[1], -ax[0])); c0 = np.array((X(2493), Z(1546))); leaf = [c0 + ax * s * 24 + ay * 13 * (1 - s * s) for s in t] + [c0 + ax * s * 24 - ay * 13 * (1 - s * s) for s in t[::-1][1:-1]]; F_ = lambda p: y + 13 + 3.2 * (1 - (np.linalg.norm((np.array(p) - c0) / 24)) ** 2); top = [(p[0], F_(p), p[1]) for p in leaf]; cc = (c0[0], F_(c0), c0[1]); n = len(top)
    T = [(top[i], top[(i + 1) % n], cc) for i in range(n)]; T = [t_ if np.cross(np.array(t_[1]) - t_[0], np.array(t_[2]) - t_[0])[1] > 0 else t_[::-1] for t_ in T]; M.tris('glass', T, [((0, 0), (.2, 0), (.1, .3))] * n, '#86b4d4'); M.tris('glass', [t_[::-1] for t_ in T], [((0, 0), (.2, 0), (.1, .3))] * n, '#6d9ab8'); [M.bar('paint', top[i], top[(i + 1) % n], .35, '#dfe6e8') for i in range(n)]; [M.bar('paint', top[i], cc, .12, '#cfdadd') for i in range(0, n, 2)]; [M.cyl('paint', *c0 + ax * s * 15 + ay * w * 5, y, y + 14, .3, n=8, col='#cfd6d8') for s in (-1, 1) for w in (-1, 1)]
    out(M, '갤러리아포레상가', GAL)
# ══ 아크로서울포레스트 · 디타워 · 디뮤지엄 · 언더스탠드에비뉴 ══
AC = {'A': Polygon([(2653, 1617), (2671, 1609), (2690, 1640), (2716, 1668), (2700, 1684), (2686, 1665), (2655, 1682), (2642, 1668), (2673, 1645)]), 'B': Polygon([(2609, 1766), (2622, 1756), (2644, 1785), (2668, 1815), (2652, 1831), (2637, 1812), (2608, 1828), (2594, 1810), (2626, 1793)])}
for k, g in AC.items():
    def f(k=k, g=g):
        M = Mesh(ord(k)); P = mring(g); y = base_y(g); nf = 47; fh = 3.9; y1 = 12
        for e in ring_edges(P, y): e.holes(M, 'granite', bays(e.L, 2.4, .9), [(.3, 10)], -1, y1, '#e6e2da', .5, ('#5c6f7a', '#6e828c'), '#8d8f90', .08, 0)
        curtain(M, P, y + y1, nf, fh, ('#7390a0', '#86a3b2', '#65818f'), '#e3e2dd', .9, .25, '#eceae5', 3.1, .6, .55, 7); yt = y + y1 + nf * fh
        [e.box(M, 'paint', (q := np.linspace(0, e.L, max(2, round(e.L / 3.1) + 1))) - .28, q + .28, nf * fh, nf * fh + 6.5, .1, .6, '#eceae5', 'flrtb') for e in ring_edges(P, y + y1)]; parapet(M, P, yt, 1.2, 'paint', '#e3e2dd', '#d8d6d0', .3, ('conc', None)); crown(M, Polygon(P).buffer(-1.5), yt, 5.5, 'paint', '#c9c8c3', '#b4b3ae'); out(M, f'아크로서울포레스트{k}동', g)
    NAMES[f'아크로서울포레스트{k}동'] = f; LB.append((f'아크로서울포레스트 {k}동', g, 49))
DT, DM = Polygon([(2720, 1728), (2768, 1732), (2760, 1815), (2716, 1812)]), Polygon([(2714, 1820), (2758, 1818), (2757, 1872), (2711, 1874)]); LB += [('디타워 서울포레스트', DT, 33), ('디뮤지엄', DM, 8)]
@make('디타워서울포레스트')
def f():
    M = Mesh(3); P = mring(DT); y = base_y(DT); r = np.random.RandomState(4); nf, fh = 32, 4.4
    for e in ring_edges(P, y):
        e.holes(M, 'granite', bays(e.L, 3.2, .6), [(.2, 7)], -1, 8, '#dcdad4', .4, ('#50626c', '#647680'), '#6c7274', .08, 1, rail=.6); n = max(1, round(e.L / 2.9)); U = np.linspace(0, e.L, n + 1); u0, v0 = [q.ravel() for q in np.meshgrid(U[:-1], 8 + np.arange(nf) * fh)]; u1 = np.tile(U[1:], nf); k = (np.tile(np.arange(n), nf) + np.repeat(np.arange(nf), n)) % 2; k2 = r.randint(0, 3, len(u0))
        for i, c in enumerate(('#4f7f86', '#5d8d93', '#44727a')): q = (k == 0) & (k2 == i); e.rect(M, 'glass', u0[q], u1[q], v0[q], v0[q] + fh, -.25, c)
        q = k == 1; e.box(M, 'paint', u0[q], u1[q], v0[q], v0[q] + fh, -.25, .05, '#e7e9e7'); w = (u1[q] - u0[q]) * .62; e.rect(M, 'glass', u0[q] + (u1[q] - u0[q]) * .19, u0[q] + (u1[q] - u0[q]) * .81, v0[q] + .9, v0[q] + fh - .55, .07, '#7da3a8')
        v = 8 + np.arange(nf + 1) * fh; e.box(M, 'paint', -.05, e.L + .05, v - .1, v + .1, -.25, .12, '#d4d8d6', 'ftb')
    yt = y + 8 + nf * fh; [e.rect(M, 'paint', 0, e.L, 8 + nf * fh, 8 + nf * fh + 2, 0, '#e7e9e7') for e in ring_edges(P, y)]; parapet(M, P, yt, 2, 'paint', '#dfe2e0', '#d0d4d2', .3, ('conc', None)); crown(M, Polygon(P).buffer(-2), yt, 4, 'metal', '#c4c8c8', '#a9aeae'); P2_ = mring(DM); y2 = base_y(DM)
    for e in ring_edges(P2_, y2): e.holes(M, 'panelw', bays(e.L, 4.2, 1.0), [(.2, 5.2)], -1, 6, '#f2f1ee', .5, ('#55656f', '#6a7a84'), '#5a5e60', .08, 1); e.holes(M, 'panelw', bays(e.L, 9, 2.2, 1.4) if e.L > 12 else [], [(8, 12.5), (20, 30)], 6, 36, '#f2f1ee', .7, ('#8ba3ae', '#7891a0'), '#d8d8d4', .09, 3, rail=.5)
    [e.rect(M, 'panelw', 0, e.L, 36, 37.3, 0, '#f2f1ee') for e in ring_edges(P2_, y2)]; parapet(M, P2_, y2 + 36, 1.3, 'panelw', '#f2f1ee', '#e0deda', .3, ('conc', None)); s = Signs(); E = sorted(ring_edges(P2_, y2), key=lambda e: -abs(e.n[0])); [s.add('dm', 'D MUSEUM', '아크로', signim(10, 1.7, None, [('D MUSEUM', 'mont', '#1a1a1a', (0, 0, 1, 1))]), 10, 1.7, e, e.L / 2 - 5, 14.5, .08) for e in E[:2]]; E = sorted(ring_edges(P, y), key=lambda e: -abs(e.n[0])); [s.add('dt', 'D TOWER', '아크로', signim(9, 1.5, None, [('D TOWER', 'mont', '#1a1a1a', (0, 0, 1, 1))]), 9, 1.5, e, e.L / 2 - 4.5, 8 + nf * fh + .2, .08) for e in E[:2]]; s.build(M, 60)
    c = Point(2732, 1652); g = c.buffer(21, quad_segs=6); P3 = mring(g); y3 = base_y(g); curtain(M, P3, y3 - .5, 1, 5.2, ('#8fb0bc', '#a2c0ca'), '#e0ded8', .8, .5, '#c4c8c6', 2.4, .1, .07, 2); parapet(M, P3, y3 + 4.7, .5, 'paint', '#e0ded8', '#e8e6e0', .4, ('grass', None)); [M.bush(X(c.x + cos(a) * 12), Z(c.y + sin(a) * 12), y3 + 4.7, 1.1) for a in np.linspace(0, 6.2, 9)]; out(M, '디타워서울포레스트', DT)
@make('언더스탠드에비뉴')
def f():                                                  # 컨테이너 두 줄
    M = Mesh(11); r = random.Random(3); a, b = np.array((2558., 1842.)), np.array((2788., 1912.)); u = (b - a) / np.linalg.norm(b - a); n = np.array((-u[1], u[0])); L_ = np.linalg.norm(b - a); cs = ['#e9e9e4', '#d8dad6', '#e6a13a', '#3f9a8c', '#d9533a', '#3c6fa8', '#f0efe8', '#4a4d50', '#e7c64a']; s = Signs(); N_ = ['언더스탠드에비뉴', '아트스탠드', '유스스탠드', '맘스탠드', '하트스탠드', '오픈스탠드', '소셜스탠드', '파트너스탠드', '파워스탠드']; k = 0
    for row in (-1, 1):
        d = 6
        while d < L_ - 14:
            l = r.choice((9.6, 12.2, 12.2)) * S; c = a + u * (d + l / 2) + n * row * 9; y = gy(*c); m = (X(c[0]), Z(c[1])); col = r.choice(cs); up = r.random() < .45; e = None
            M.box('metal', m, u, l / S, 4.6, y, y + 2.9, col, 'paint', 'wet'); q = [(m[0] + u[0] * t * l / S / 2 - row * n[0] * 2.3, m[1] + u[1] * t * l / S / 2 - row * n[1] * 2.3) for t in (-1, 1)]; q = q if row < 0 else q[::-1]; e = Edge(q[0], q[1], y); e2 = Edge((q[1][0] + row * n[0] * 4.6, q[1][1] + row * n[1] * 4.6), (q[0][0] + row * n[0] * 4.6, q[0][1] + row * n[1] * 4.6), y); e.holes(M, 'metal', bays(e.L, 2.6, .35, .4), [(.1, 2.35)], 0, 2.9, col, .12, ('#8aa0ac', '#9db1bb'), '#33373a', .07, 1); [e.rect(M, f'shop{r.randint(0, 3)}', p + .08, w - .08, .15, 2.3, -.1, None, 'fit') for p, w in bays(e.L, 2.6, .35, .4)]; e2.rect(M, 'metal', 0, e2.L, 0, 2.9, 0, col)
            if up: col2 = r.choice(cs); M.box('metal', (m[0], m[1]), u, l / S * .8, 4.4, y + 2.9, y + 5.7, col2, 'paint'); f_ = (m[0] - row * n[0] * 2.22, m[1] - row * n[1] * 2.22); M.box('glass', f_, u, l / S * .5, .08, y + 3.5, y + 5.2, '#8fa6b2')
            if k < 18: t = N_[k % 9]; e.box(M, 'paint', e.L / 2 - 2.1, e.L / 2 + 2.1, 2.42, 2.86, 0, .08, '#2c2e30'); s.add(t, t, '언더스탠드에비뉴', signim(4.2, .44, '#2c2e30', [(t, 'dohyeon', '#ffffff', (.02, .05, .98, .95))]), 4.2, .44, e, e.L / 2 - 2.1, 2.42, .1)
            k += 1; d += l + r.choice((2, 4, 9))
    for d in np.arange(20, L_ - 10, 30): p = a + u * d; M.tree(X(p[0]), Z(p[1]), gy(*p), 'round', 5.5); bench(M, p + u * 7, atan2(u[1], u[0]))
    P = [(2562, 1874), (2588, 1864), (2778, 1928), (2785, 1950), (2762, 2080), (2738, 2146), (2642, 2126), (2488, 2090), (2562, 1874)]; l = LineString(P); D = np.arange(0, l.length, 6.2); q = [l.interpolate(d).coords[0] for d in D] + [l.coords[-1]]; G = gys(q); M.quads('metal', [[(X(a_[0]), g1 - .1, Z(a_[1])), (X(b_[0]), g2 - .1, Z(b_[1])), (X(b_[0]), g2 + 5, Z(b_[1])), (X(a_[0]), g1 + 5, Z(a_[1]))][::o] for a_, b_, g1, g2 in zip(q, q[1:], G, G[1:]) for o in (1, -1)], None, '#e9ecea'); [M.cyl('paint', X(a_[0]), Z(a_[1]), g1, g1 + 5.1, .06, n=5, col='#9aa09e') for a_, g1 in zip(q[::2], G[::2])]; s.build(M, 110); out(M, '언더스탠드에비뉴', ACRO)
LB.append(('언더스탠드에비뉴', Point(2680, 1878).buffer(5), 1))
# ══ 트리마제 ══
TG = {101: [(2730, 2748), (2738, 2743), (2760, 2738), (2770, 2743), (2785, 2742), (2788, 2757), (2796, 2765), (2793, 2776), (2778, 2779), (2773, 2790), (2757, 2790), (2751, 2775), (2738, 2765)], 102: [(2826, 2780), (2846, 2766), (2860, 2779), (2876, 2780), (2889, 2803), (2884, 2809), (2866, 2813), (2860, 2807), (2842, 2820), (2828, 2812), (2838, 2796), (2826, 2789)], 103: [(2795, 2609), (2808, 2605), (2813, 2625), (2819, 2636), (2830, 2634), (2835, 2643), (2813, 2652), (2801, 2665), (2789, 2660), (2776, 2647), (2775, 2638), (2793, 2631)], 104: [(2863, 2665), (2877, 2659), (2881, 2668), (2896, 2664), (2905, 2653), (2914, 2663), (2900, 2676), (2911, 2700), (2880, 2706), (2875, 2686)]}
for k, p in TG.items():
    g = rnd(p, 2.); n = {101: 46, 102: 47, 103: 40, 104: 37}[k]
    def f(k=k, g=g, n=n): M = Mesh(k); apt(M, g, n, 3.15, 'panelw', '#fafafa', ('#6f93ab', '#82a6bd', '#5f839c'), '#f2f4f4', k, y1st=7, win=(2.5, 2.0), gap=.7, sv=.55, glassy=.5, base='granite', accent='#ffffff', top=4, band=1); sgn(M, g, n * 3.15 + 7, str(k), 'TRIMAGE', '#4a4f55', '#4a4f55'); out(M, f'트리마제{k}동', g)
    NAMES[f'트리마제{k}동'] = f; LB.append((f'트리마제 {k}동', g, n))
@make('트리마제상가')
def f():
    M = Mesh(8); L_ = LineString(Polygon([(0, 0), (1, 0), (1, 1)]).exterior.coords); c = LineString([(2823, 2605), (2860, 2612), (2900, 2629), (2945, 2652), (2970, 2670), (2981, 2690), (2984, 2704)]); g = c.buffer(8, cap_style=2, quad_segs=6).intersection(TRIN).buffer(-.2); g = max(geoms(g, 1), key=lambda q: q.area); podium(M, g, 9, 'panelw', '#fbfbf9', ('#7f97a4', '#93aab6'), 2, '#ffffff', roof=('grass', None)); E = [e for e in ring_edges(mring(g), base_y(g)) if e.n[1] < -.2 and e.L > 5]; s = Signs(); T = [('TRIMAGE', '#f6f6f3', '#3a3f44'), ('CU', '#6a3a92', '#ffffff'), ('달링동물병원', '#ffffff', '#3a8a5a'), ('트리마제 부동산', '#ffffff', '#c0392b'), ('TRIMAGE PLAZA', '#f6f6f3', '#3a3f44'), ('약국', '#ffffff', '#2f9a4a'), ('세탁', '#2f6fb0', '#ffffff')]
    for e, (t, b, f_) in zip(E * 2, T): w = min(5, e.L * .8); s.add(t, t, '트리마제', signim(w, .75, b, [(t, 'black', f_, (.04, .08, .96, .92))]), w, .75, e, (e.L - w) / 2, 3.75, .1)
    s.build(M, 110); out(M, '트리마제상가', g)
LB.append(('트리마제 상가', Point(2950, 2655).buffer(5), 2))
# ══ 성수 현대아파트 · 파크빌 ══
HD = {101: ([(2152, 1078), (2192, 1076), (2193, 1070), (2220, 1068), (2221, 1085), (2200, 1087), (2200, 1096), (2153, 1099)], 14), 102: ([(2222, 1100), (2285, 1097), (2285, 1101), (2348, 1099), (2349, 1118), (2288, 1121), (2286, 1115), (2222, 1117)], 12), 103: ([(2255, 1172), (2326, 1170), (2327, 1187), (2256, 1190)], 12)}
for k, (p, n) in HD.items():
    g = Polygon(p)
    def f(k=k, g=g, n=n):
        M = Mesh(k); yt = apt(M, g, n, 2.75, 'stucco', '#f3efe4', ('#8ba0ac', '#9db0ba', '#788d99'), '#c9b79a', k, y1st=0, win=(2.9, 1.5), gap=.55, sv=.9, glassy=0, top=0, sash='#f4f4f0'); P = mring(g); M.flat('roofg', Polygon(P).buffer(-.35), yt + .04, None, loc=True)
        for e in ring_edges(P, yt): 
            if e.L > 12: [M.box('stucco', e.p(u, 0, -3)[[0, 2]], e.t, 4.2, 3.6, yt, yt + 3.4, '#f3efe4', 'paint') for u in np.arange(6, e.L - 4, 16)] if e.n[1] > 0 else None
        sgn(M, g, n * 2.75, str(k), '현대아파트', '#3c5a46', '#2f6a4a'); out(M, f'성수현대{k}동', g)
    NAMES[f'성수현대{k}동'] = f; LB.append((f'성수 현대아파트 {k}동', g, n))
# ══ 학교 ══
SC = [('성수고등학교', [(1863, 1214), (1951, 1240), (1945, 1268), (1858, 1245)], 5, 'br_tan'), ('서울성수중학교', [(1958, 1246), (2045, 1272), (2040, 1297), (1952, 1272)], 5, 'br_org'), ('', [(2035, 1187), (2061, 1195), (2047, 1239), (2022, 1231)], 4, 'br_tan'), ('', [(1932, 1193), (1962, 1188), (1991, 1204), (1988, 1226), (1962, 1232), (1930, 1222)], 3, 'stucco'), ('', [(1905, 1083), (1943, 1095), (1928, 1149), (1894, 1138)], 3, 'panelw'), ('', [(1881, 1153), (1914, 1164), (1903, 1212), (1870, 1203)], 4, 'stucco')]
@make('성수중고등학교')
def f():
    M = Mesh(21); s = Signs()
    for n, p, nf, w in SC:
        g = Polygon(p); yt = apt(M, g, nf, 3.5, w, '#f4f2ec' if w == 'stucco' else None, ('#8fa3af', '#a3b5bf', '#7c909c'), '#dcd8ce', len(p) + nf, y1st=0, win=(2.6, 2.0), gap=.9, sv=.9, glassy=0, top=0); P = mring(g); M.flat({'br_tan': 'roofw', 'br_org': 'roofw', 'stucco': 'conc', 'panelw': 'roofg'}[w], Polygon(P).buffer(-.35), yt + .05, None, loc=True)
        if n: LB.append((n, g, nf)); E = sorted([e for e in ring_edges(P, base_y(g)) if e.n[1] < 0], key=lambda e: -e.L)[0]; s.add(n, n, '학교', signim(9, 1.1, None, [(n, 'black', '#1f4f8f', (0, 0, 1, 1))]), 9, 1.1, E, E.L / 2 - 4.5, nf * 3.5 + .15, .1); E.box(M, 'paint', E.L / 2 - 4, E.L / 2 + 4, 3.1, 3.5, 0, 3, '#dcd8ce', 'ftblr'); [E.box(M, 'paint', E.L / 2 + q - .2, E.L / 2 + q + .2, 0, 3.1, 2.5, 2.9, '#dcd8ce', 'flr') for q in (-3.7, 3.7)]
        if w == 'panelw': c, u, l, d = frame(g); t = np.linspace(-pi / 2, pi / 2, 9); uu = np.array(u); nn = np.array((-uu[1], uu[0])); c = np.array((X(c[0]), Z(c[1]))); l, d = l / S * .96, d / S * .9; pt = lambda a, e: (*(q := c + uu * e * l / 2 + nn * sin(a) * d / 2)[:1], yt + .3 + cos(a) * 2.6, q[1]); M.quads('glass', [[pt(a, -1), pt(b, -1), pt(b, 1), pt(a, 1)][::o] for a, b in zip(t, t[1:]) for o in (1, -1)], None, '#6f9a94')
    fence_wall(M, [(1908, 1070), (1932, 1077), (2100, 1126), (2096, 1140), (2050, 1298)]); s.build(M, 70); out(M, '성수중고등학교', SCHOOL)
def fence_wall(M, P, h=1.0, rail=1.0, mat='br_red', col=None):
    l = LineString(P); q = [l.interpolate(d).coords[0] for d in np.arange(0, l.length, 7)] + [l.coords[-1]]; G = gys(q)
    for a, b, g1, g2 in zip(q, q[1:], G, G[1:]): m = ((X(a[0]) + X(b[0])) / 2, (Z(a[1]) + Z(b[1])) / 2); u = np.array((X(b[0]) - X(a[0]), Z(b[1]) - Z(a[1]))); w = np.linalg.norm(u); y = min(g1, g2); M.box(mat, m, u / w, w, .22, y - .3, y + h, col, 'paint'); rail and railing(M, [(X(a[0]), Z(a[1])), (X(b[0]), Z(b[1]))], y + h, rail, '#5a6a60', .16)
# ══ 성동구민종합체육센터 ══
@make('성동구민종합체육센터')
def f():
    M = Mesh(31); A, B, C = Polygon([(2700, 1470), (2737, 1482), (2720, 1533), (2683, 1519)]), Polygon([(2741, 1486), (2778, 1500), (2758, 1551), (2722, 1539)]), Polygon([(2663, 1524), (2760, 1553), (2752, 1585), (2654, 1555)]); s = Signs()
    for g in (A, B):
        P = mring(g); y = base_y(g)
        for e in ring_edges(P, y): e.holes(M, 'tilew', bays(e.L, 2.2, 1.6), [(8, 11.5)], -1, 14, '#f6f8f8', .2, ('#7fa3b8', '#92b5c8'), '#e8ecec', .07, 1)
        c, u, l, d = frame(g); u = np.array(u); n = np.array((-u[1], u[0])); c = np.array((X(c[0]), Z(c[1]))); l, d = l / S, d / S; t = np.linspace(-1, 1, 13); H_ = lambda q: y + 14 + 3.6 * (1 - q * q); pt = lambda q, e, k=0: (c[0] + u[0] * e * l / 2 + n[0] * q * d / 2, H_(q) + k, c[1] + u[1] * e * l / 2 + n[1] * q * d / 2)
        for a, b in zip(t, t[1:]): M.quads('metal', [[pt(a, -1, .2), pt(b, -1, .2), pt(b, 1, .2), pt(a, 1, .2)]], None, '#eef1f1'); M.quads('glass', [[(pt(a, e)[0], y + 14, pt(a, e)[2]), (pt(b, e)[0], y + 14, pt(b, e)[2]), pt(b, e), pt(a, e)][::o] for e in (-1, 1) for o in (1, -1)], None, '#6ea0c0')
        [M.bar('paint', pt(a, e, .2), pt(b, e, .2), .35, '#f4f6f6') for a, b in zip(t, t[1:]) for e in (-1, 1)]
    P = mring(C); y = base_y(C)
    for e in ring_edges(P, y): e.holes(M, 'tilew', bays(e.L, 3.2, .7), [(.2, 3.1)], -1, 4, '#f6f8f8', .3, ('#58707e', '#6b8492'), '#d8dcdc', .07, 1, rail=.7); e.holes(M, 'tilew', bays(e.L, 2.4, 1.2), [(4 + i * 3.9 + .9, 4 + i * 3.9 + 2.9) for i in range(3)], 4, 16, '#f6f8f8', .22, ('#7fa3b8', '#92b5c8'), '#e8ecec', .07, 1); e.rect(M, 'tilew', 0, e.L, 16, 17.2, 0, '#f6f8f8')
    parapet(M, P, y + 16, 1.2, 'tilew', '#f6f8f8', '#e6eaea', .25, ('deck', '#c8c0b0')); E = max([e for e in ring_edges(P, y) if e.n[1] > .3], key=lambda e: e.L); s.add('c', '성동구민종합체육센터', '공공', signim(17, 1.5, None, [('성동구민종합체육센터', 'black', '#1f5fa8', (0, 0, 1, 1))]), 17, 1.5, E, E.L / 2 - 8.5, 14.2, .1); E.box(M, 'paint', E.L * .5 - 6, E.L * .5 + 6, 3.6, 4, 0, 4.2, '#e9eded'); [E.box(M, 'paint', E.L * .5 + q - .15, E.L * .5 + q + .15, 0, 3.6, 3.7, 4, '#cfd6d6', 'flr') for q in (-5.6, 0, 5.6)]; t = np.linspace(0, pi, 11); [M.bar('paint', tuple(E.p(E.L * .5 + cos(a) * 7, 4 + sin(a) * 9, 1.2)), tuple(E.p(E.L * .5 + cos(b) * 7, 4 + sin(b) * 9, 1.2)), .4, '#3f86c0') for a, b in zip(t, t[1:])]
    s.build(M, 70); out(M, '성동구민종합체육센터', C)
LB.append(('성동구민종합체육센터', Polygon([(2663, 1524), (2760, 1553), (2752, 1585), (2654, 1555)]), 4))
# ══ 서울숲복합문화체육센터 ══
CU = Polygon([(2327, 905), (2398, 903), (2402, 996), (2345, 998), (2341, 962), (2330, 958)])
@make('서울숲복합문화체육센터')
def f():
    M = Mesh(33); P = mring(CU); y = base_y(CU); s = Signs(); H_ = 21
    for e in ring_edges(P, y):
        e.rect(M, 'glass', 0, e.L, 0, 5, -1.4, '#6f8995'); u = np.arange(1, e.L, 1.8); e.box(M, 'paint', u - .04, u + .04, 0, 5, -1.4, -1.25, '#c9ced0', 'flr'); M.quads('paint', [[e.p(0, 5, -1.4), e.p(e.L, 5, -1.4), e.p(e.L, 5, 0), e.p(0, 5, 0)]], None, '#e2e2de'); k = np.arange(.6, e.L - .3, 7.2); e.box(M, 'pconc', k - .3, k + .3, 0, 5, -.8, -.2, None, 'flr'); n = 4; v = 5 + np.arange(n) * 4; e.rect(M, 'glass', 0, e.L, v, v + 4, -.5, '#8aa5b2'); e.box(M, 'paint', 0, e.L, v - .15, v + .35, -.5, -.1, '#d4d8d8', 'ftb'); q = np.arange(.1, e.L, .55); e.box(M, 'paint', q - .05, q + .05, 5, H_, -.1, .32, '#dfe3e3', 'flr'); e.box(M, 'paint', -.1, e.L + .1, [4.8, H_ - .2], [5.1, H_ + .9], -.1, .42, '#e9ecec')
    parapet(M, P, y + H_, .9, 'paint', '#dfe3e3', '#e9ecec', .3, ('deck', '#d8cbb8')); [M.box('paint', (X(2350 + i * 6.5), Z(915 + j * 6)), (1, 0), 3.6, 3, y + H_ + .8, y + H_ + .95, '#2f3f5c') for i in range(6) for j in range(4)]; E = max([e for e in ring_edges(P, y) if e.n[0] > .5], key=lambda e: e.L); s.add('k', '서울숲복합문화체육센터', '공공', signim(16, 1.3, None, [('서울숲복합문화체육센터', 'black', '#2a4d3a', (0, 0, 1, 1))]), 16, 1.3, E, E.L / 2 - 8, 2.4 + H_ - 6, .46); s.build(M, 70); out(M, '서울숲복합문화체육센터', CU)
LB.append(('서울숲복합문화체육센터', CU, 5))
KB = Polygon([(2660, 982), (2679, 950), (2716, 975), (2727, 990), (2725, 1014), (2715, 1019), (2660, 1004)])
@make('국민은행서울숲')
def f():
    M = Mesh(35); g = rnd(KB, 2); P = mring(g); y = base_y(g); curtain(M, P, y - .5, 6, 4, ('#7d99a8', '#90abb8', '#6c8897'), '#eef0ee', 1.0, .18, '#d8dcdc', 1.8, .1, .07, 5); parapet(M, P, y + 23.5, 1, 'paint', '#eef0ee', '#dfe2e0', .3, ('conc', None)); E = sorted(ring_edges(P, y), key=lambda e: -e.L)[:3]; s = Signs(); [s.add('kb', 'KB국민은행', '은행', signim(6, 1, '#f6b81a', [('KB국민은행', 'black', '#4a3a2a', (.04, .08, .96, .92))]), 6, 1, e, e.L / 2 - 3, 4, .25) for e in E]; s.build(M, 90); [M.box('paint', (X(2680 + i * 7), Z(975 + j * 8)), (.97, .24), 4, 4, y + 24.6, y + 24.8, '#2f3f5c') for i in range(5) for j in range(4) if g.buffer(-3).contains(Point(2680 + i * 7, 975 + j * 8))]; out(M, '국민은행서울숲', g)
LB.append(('KB국민은행 서울숲', KB, 6))
if __name__ == '__main__':
    for k, f in NAMES.items():
        if not ARG or any(a in k for a in ARG): f()
    json.dump([(n, round(g.centroid.x, 1), round(g.centroid.y, 1), fl) for n, g, fl in LB], open(os.path.join(HERE, 'labels_towers.json'), 'w'), ensure_ascii=False)

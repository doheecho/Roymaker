# 바닥·옹벽·계단·울타리·가로시설·주차된 차·지하철 출입구. 나무 자리는 스카이뷰에서 뽑은 trees.json
from mk import *
SU = unary_union(SITE); FP = unary_union([h['g'] for h in HS]); rl = random.Random(31)
KIDB = UB(93, -160, 158, -70)
EXH = unary_union([Point(D(3309, 1487)).buffer(11 * S), UB(93, -62, 121, 70), UB(121, -62, 150, 66), UG((118, 60), (160, 60), (160, 128), (100, 128), (100, 100)).buffer(0)])
def ground_():
    for m, T_, f in tiles():
        w, h = kit.TX[m][1]; p = T_.reshape(-1, 2); hh = np.asarray(f(p[:, 0], p[:, 1])).reshape(-1, 3)
        for t, v in zip(T_, hh):
            P = [(X(a), Y(c), Z(b)) for (a, b), c in zip(t, v)]
            if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[1] < 0: P = P[::-1]
            tri(m, *P, [(q[0] / w, q[2] / h) for q in P])
    for s in STAIR: steps_(s, '#bdb8ae', .17)
    for s in AST: steps_(s, '#d6cfc1', .15)
# ── 성당 언덕 옹벽과 비탈길 담 ──
def hwall(g, fi, skip, up=1.0, t=.3, mat='v_pl', col='#9c978c', cap='#7c7870', mn=.5):
    for a, b in zip(*(lambda P: (P, P[1:] + P[:1]))([tuple(p) for p in np.array(orient(g, -1).exterior.segmentize(3.2 * S).coords)[:-1]])):
        m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if dist(a, b) < .05 or skip.contains(Point(m)): continue
        u = np.subtract(b, a) / dist(a, b); n = np.array((-u[1], u[0])) * 1.1; oa, ob = (float(ghv(*(np.array(q) + n))[0]) for q in (a, b)); ia, ib = fi(a), fi(b)
        if max(ia - oa, ib - ob) < mn * S: continue
        A, B_ = pl(a), pl(b); w = Wall(A, B_); ya, yb = Y(oa) - .4, Y(ob) - .4; ta, tb = Y(ia) + up, Y(ib) + up; o = lambda s, d, y: w.P(s, d, y); L = w.L; uv = lambda y0, y1: None
        quad(mat, o(0, 0, ya), o(L, 0, yb), o(L, 0, tb), o(0, 0, ta), ((w.h / 4, -ya / 4), ((w.h + L) / 4, -yb / 4), ((w.h + L) / 4, -tb / 4), (w.h / 4, -ta / 4)), L3(vary(col, .04))); quad('v_pl', o(0, 0, ta), o(L, 0, tb), o(L, -t, tb), o(0, -t, ta), None, L3(cap)); quad('v_pl', o(L, -t, Y(ib) - .1), o(0, -t, Y(ia) - .1), o(0, -t, ta), o(L, -t, tb), None, L3(col, .95))
def sth(s, p):                                           # 계단 위 한 점의 높이
    a, c = np.array(s[0]), np.array(s[3]); d = c - a; t = np.clip(((np.array(p[:2]) - a) @ d) / (d @ d), 0, 1); return s[4] + (s[5] - s[4]) * t + LIFT
def hill():
    sk = unary_union([LineString([s[0], s[1]]).buffer(.8) for s in STAIR]); SP_ = [(Polygon(s[:4]).buffer(.3), s) for s in STAIR]
    global ghv; g0 = ghv
    def out(x, z):
        for g, s in SP_:
            if g.contains(Point(float(x), float(z))): return np.array([sth(s, (float(x), float(z)))])
        return g0(x, z)
    ghv = out; hwall(PLT.difference(unary_union([Polygon(s[:4]) for s in STAIR])), lambda p: HT + LIFT, sk.union(RP.buffer(1.0)), 1.1, mat='v_rk', col='#a39d90', mn=.12); ghv = g0
    fr = lambda p: float(rampf(*[np.array([v]) for v in p])[0]) + LIFT; hwall(RP, fr, PLT.buffer(1.5), .9, col='#aaa59b', mn=.25)
    for p in ((1905, 2300), (1900, 2292), (2040, 2276), (2054, 2276), (2047, 2262)):      # 계단 옆 화분
        q = D(*p); y = YG(*q); cyl('paint', X(q[0]), Z(q[1]), y, y + .4, .2, .28, 8, '#a8573c'); blob(X(q[0]), y + .6, Z(q[1]), .35, .3, .35, '#5f8a3c')
# ── 나무 ──
def trees():
    T_ = json.load(open(H_ + '/trees.json')); soil = unary_union([g for m, g in ZN if m in ('soil', 'dirt')]); ok = unary_union([MEM.difference(unary_union([EXH, UB(-61, -60, 61, 26), UB(100, -126, 152, -84)])), soil, GREENP, ISL_N, ISL_E, ISL_S, ISL_W, YARD.boundary.buffer(9), G_((880, 600), (1700, 480), (1780, 1000), (1700, 1180), (900, 960)), G_((2160, 1470), (2460, 1470), (2460, 1800), (2160, 1700))]).difference(unary_union([FP.buffer(4)] + [g.buffer(5) for g in TOW] + [Point(D(1368, 738)).buffer(18), G_((1400, 570), (1475, 570), (1490, 790), (1420, 790))]))
    n = 0
    for x, y in T_:
        p = D(x, y)
        if not ok.contains(Point(p)): continue
        hillz = x > 1980 and y > 2280; k = rl.choices(['round', 'pine', 'ginkgo', 'maple'], [5, 3, 1.2, .5] if MEM.contains(Point(p)) else [6, 1.5, 1.5, .3] if not hillz else [6, 2, 0, 0])[0]; tree(*p, k, rl.uniform(.85, 1.15) * (1.15 if k == 'pine' else 1)); n += 1
    wb = WBANK.buffer(-5); k_ = 0
    for _ in range(900):
        b = wb.bounds; q = Point(rl.uniform(b[0], b[2]), rl.uniform(b[1], b[3]))
        if wb.contains(q) and all(q.distance(t) > 11 * S for t in WB_): WB_.append(q); tree(q.x, q.y, rl.choice(['round', 'round', 'pine']), rl.uniform(.8, 1.05)); n += 1
    # 길가 은행나무·버즘나무(보도 안쪽)
    PL_ = [Point(D(x, y)) for x, y in T_]; pp = shapely.STRtree(PL_)
    for name, sd, k, st in (('이태원로 2', 1, 'ginkgo', 11), ('이태원로 3', -1, 'ginkgo', 11), ('이태원로 4', -1, 'ginkgo', 11), ('한강대로 남 3', 1, 'round', 12), ('한강대로 남 3', -1, 'round', 12), ('한강대로 남 4', 1, 'round', 12), ('한강대로 남 4', -1, 'round', 12), ('한강대로 북 2', 1, 'round', 12), ('한강대로 옆길', -1, 'ginkgo', 13), ('이태원로4길 1', -1, 'ginkgo', 11), ('이태원로4길 2', -1, 'ginkgo', 11), ('이태원로4길 3', -1, 'ginkgo', 11)):
        r = RD[name]; l = r.line.parallel_offset(r.w / 2 + r.sw + .9, 'right' if sd > 0 else 'left'); l = max(getattr(l, 'geoms', [l]), key=lambda g: g.length)
        for s in np.arange(6, l.length - 6, st * S):
            q = l.interpolate(s)
            if SU.buffer(-.4).contains(q) and FP.distance(q) > 1.6 and (pp.query(q.buffer(8 * S)).size == 0 or not ok.contains(q)): tree(q.x, q.y, k, .82 if FP.distance(q) < 5 else 1); n += 1
    print('나무', n)
# ── 시설 ──
def fence(P, h, draw, step=1.0):                         # 점 목록을 따라 살을 세운다
    l = LineString(P); N = max(1, round(l.length / S / step)); Q = [l.interpolate(i / N, True).coords[0] for i in range(N + 1)]; R = [(X(x), YG(x, z), Z(z)) for x, z in Q]; [draw(a, b, i) for i, (a, b) in enumerate(zip(R, R[1:]))]
WB_ = []
CB = ['#d8503c', '#e8a02c', '#e8d04a', '#5fa858', '#3f8fc0', '#7a5aa8', '#f0f0ec']
def colour(a, b, i): bar('paint', (a[0], a[1], a[2]), (a[0], a[1] + 1.25, a[2]), .07, CB[i % 7]); bar('paint', (a[0], a[1] + .25, a[2]), (b[0], b[1] + .25, b[2]), .05, '#dfe2e2'); bar('paint', (a[0], a[1] + 1.05, a[2]), (b[0], b[1] + 1.05, b[2]), .05, '#dfe2e2'); m = [(p + q) / 2 for p, q in zip(a, b)]; bar('paint', (m[0], m[1] + .1, m[2]), (m[0], m[1] + 1.2, m[2]), .05, CB[(i * 3 + 2) % 7])
def steel(a, b, i, c='#5a6066', h=1.5): bar('paint', a, (a[0], a[1] + h + .1, a[2]), .08, c); [bar('paint', (a[0], a[1] + v, a[2]), (b[0], b[1] + v, b[2]), .045, c) for v in (.2, h)]; [bar('paint', tuple(np.array(a) + np.subtract(b, a) * t + (0, .2, 0)), tuple(np.array(a) + np.subtract(b, a) * t + (0, h, 0)), .025, c) for t in (.2, .4, .6, .8)]
def block_wall(P, h, col='#b9b2a2', mat='v_rk', t=.35, step=3, cap='#8f8a7e'):      # 땅을 따라가는 담
    l = LineString(P); N = max(1, round(l.length / S / step)); Q = [l.interpolate(i / N, True).coords[0] for i in range(N + 1)]
    for a, b in zip(Q, Q[1:]):
        w = Wall(pl(a), pl(b)); ya, yb = YG(*a), YG(*b); y = max(ya, yb) + h; L = w.L
        for o, s in ((t / 2, 1), (-t / 2, -1)): q = [w.P(0, o, ya - .4), w.P(L, o, yb - .4), w.P(L, o, y), w.P(0, o, y)]; uv = ((w.h / 4, -ya / 4), ((w.h + L) / 4, -yb / 4), ((w.h + L) / 4, -y / 4), (w.h / 4, -y / 4)); quad(mat, *(q if s > 0 else [q[1], q[0], q[3], q[2]]), uv if s > 0 else (uv[1], uv[0], uv[3], uv[2]), L3(col))
        w.box('v_pl', -.02, L + .02, -t / 2 - .06, t / 2 + .06, y - .02, y + .12, cap, 'frltkb')
def edge_near(g, name, d, clip=None):                    # 땅 가장자리 가운데 길 name에 붙은 부분
    r = RD[name]; e = LineString(g.exterior.coords).intersection(r.line.buffer(r.w / 2 + r.sw + d)); e = e.intersection(clip) if clip is not None else e; e = shapely.line_merge(e) if e.geom_type != 'LineString' else e; return [list(q.coords) for q in getattr(e, 'geoms', [e]) if q.length > 6]
def ornate(x, z, y, h=4.2):                              # 기념관 마당의 등
    cyl('paint', x, z, y - .1, y + .5, .2, .14, 8, '#3f4a44'); cyl('paint', x, z, y + .5, y + h, .07, .05, 7, '#4a564f', False); [bar('paint', (x, y + h - .5, z), (x + a, y + h - .1, z), .05, '#4a564f') for a in (-.55, .55)]; [ball('paint', (x + a, y + h + .12, z), .24, '#f6f0dc', 8, 4) for a in (-.55, .55)]; ball('paint', (x, y + h + .5, z), .26, '#f6f0dc', 8, 4); cyl('paint', x, z, y + h, y + h + .3, .05, n=5, col='#4a564f')
def bench(f, y, c='#8a5f3c'): [box3('paint', f, -.9, .9, b, b + .12, y + .42, y + .48, c, 'nsewtb') for b in (-.22, -.06, .1)]; [box3('paint', f, a, a + .08, -.2, .2, y, y + .42, '#4a4d50', 'nsew') for a in (-.75, .67)]
def bus(px, py, ang, c, L=11.2, band_='#e8e8e4'):
    y = YG(px, py) + .05; f = Fr(px, py, -ang); a, b = L / 2, 1.25; box3('paint', f, -a, a, -b, b, y + .35, y + 1.35, c, 'nsewb'); box3('paint', f, -a, a, -b, b, y + 1.35, y + 2.45, '#242c32', 'nsew'); box3('paint', f, -a, a, -b, b, y + 2.45, y + 3.1, c, 'nsewt'); box3('paint', f, -a * .5, a * .3, -.8, .8, y + 3.1, y + 3.35, '#e9ebeb', 'nsewt'); [box3('paint', f, x - .05, x + .05, -b - .02, b + .02, y + 1.35, y + 2.45, c, 'ns') for x in np.linspace(-a + .3, a - 1.6, 7)]; box3('paint', f, -a, a, -b - .015, b + .015, y + .8, y + .95, band_, 'ns')
    for x in (-a * .55, a * .62):
        for s in (1, -1): q = [f(x + .48 * cos(t), s * (b + .03), y + .48 + .48 * sin(t)) for t in np.linspace(0, 2 * pi, 11)[:-1]]; [tri('paint', *(lambda T: T if s > 0 else T[::-1])([q[0], q[j], q[j + 1]]), ((0, 0),) * 3, '#17181a') for j in range(1, 9)]
def stall(px, py, ang, w=2.5, l=5.0, sides='ab'):        # 주차칸 흰 선
    f = Fr(px, py, -ang)
    for s in (-w / 2, w / 2): P = [f(a, s + d, 0) for a, d in ((-l / 2, -.06), (l / 2, -.06), (l / 2, .06), (-l / 2, .06))]; P = [(p[0], YG(p[0] * S + OX, p[2] * S + OZ) + .05, p[2]) for p in P]; quad('paint', *(P if np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[1] > 0 else P[::-1]), None, '#e9eae6')
def row(a, b, ang, fill=.55, w=2.5, l=5.0):              # 주차칸 한 줄(그림 px 두 끝)
    A, B_ = np.array(D(*a)), np.array(D(*b)); L = dist(A, B_) / S; n = int(L / w)
    for i in range(n): p = A + (B_ - A) * (i + .5) / n; stall(*p, ang, L / n, l); rl.random() < fill and car(*p, ang + (pi if rl.random() < .3 else 0))
def parking():
    V = pi / 2; H = 0
    # 북쪽 소형 주차장(스카이뷰의 겹줄 네 줄)
    for x in (2216, 2292, 2316, 2388, 2412, 2474): row((x, 520), (x, 672), H, .62)
    # 남쪽 대형버스 주차장과 승용차 줄
    for y0, y1, c, k in ((1150, 1330, None, 1),):
        for i in range(9): x, y = 2206 + (i % 3) * 20, 1016 + (i // 3) * 68
        for i, c in enumerate(['#d8d3c4', '#e8b81e', '#f0f0ee', '#e8b81e', '#2f6fb0', '#e9e9e6', '#c8423a']): bus(*D(2202 + i * 17.5, 1420 + (i % 2) * 3), V, c)
        for i, c in enumerate(['#e8b81e', '#f0f0ee', '#3f8f7a']): bus(*D(2212 + i * 18, 1230), V, c)
    row((2270, 1120), (2272, 1320), H, .5); row((2196, 1010), (2200, 1180), H, .45)
    V2 = atan2(2300 - 2150, 1380 - 1170) 
    for a, b in (((1330, 2290), (1180, 2540)), ((1352, 2302), (1202, 2552)), ((1428, 2380), (1300, 2600)), ((1120, 2480), (1060, 2590))): an = atan2(b[1] - a[1], b[0] - a[0]) + pi / 2; row(a, b, an, .6)
    for x, y, a in ((1560, 2010, .1), (1600, 2040, .1), (1560, 2050, .1), (1500, 2060, .1), (1860, 1755, 0), (1900, 1752, 0), (1960, 1690, V), (1982, 1690, V), (2006, 1690, V), (1110, 1600, .8), (1130, 1625, .8), (1060, 1660, .8), (1390, 1400, .5), (1430, 1425, .5), (1745, 2210, V), (1690, 2466, 0), (2010, 1130, 0), (2030, 1262, 0), (1250, 1302, .35), (1400, 1352, .35)): Point(D(x, y)).within(SU.buffer(-3)) and not FP.buffer(2).contains(Point(D(x, y))) and car(*D(x, y), a)
def exit_(no, px, py, ang, L=7.5):                       # 지하철 출입구: 돌 난간벽 + 살울타리 + 내려가는 계단
    f = PF(px, py, ang); f = Fr(*D(px, py), -radians(ang)); y = gy(f); c = '#cfcbc2'; h = L / 2
    box3('paint', f, -h, h, -1.5, 1.5, y + .02, y + .05, '#202325', 't')
    for i in range(12): box3('v_pl', f, h - .1 - (i + 1) * L * .066, h - .1 - i * L * .066, -1.5, 1.5, y + .05, y + .07, L3('#%02x%02x%02x' % ((178 - i * 12,) * 3)), 't')
    for z in ((-h, h, -1.85, -1.5), (-h, h, 1.5, 1.85), (-h - .35, -h, -1.85, 1.85)): box3('v_st', f, *z, y - .5, y + .95, L3(c), 'nsewt')
    for z in ((-h, h, -1.68, -1.66), (-h, h, 1.66, 1.68)): [bar('paint', f(a, z[2], y + .95), f(a, z[2], y + 1.75), .05, '#8d9497') for a in np.arange(-h, h + .1, .62)]; bar('paint', f(-h, z[2], y + 1.75), f(h, z[2], y + 1.75), .07, '#8d9497')
    bar('v_gl', f(-.2, 0, y + 1.0), f(h - .4, 0, y + .95), .06, L3('#c9ccce')); k = 'sub6' if no > 6 else 'sub4'; g = f.sub(h + .5, 1.95); ys = gy(g); box3('paint', g, -.34, .34, -.16, .16, ys, ys + 3.1, '#5a6064', 'nsewt'); [signf(k, g, 0, .18 * s, ys + 1.3, .66, '삼각지역 출입구', (0, s)) for s in (1, -1)]; W_ = '%d' % no; 
def furniture():
    # 기념관 둘레 울타리: 이태원로 쪽은 색색 살, 옆길 쪽은 담과 철책
    gate = UB(-44, 120, 42, 170)
    for nm in ('이태원로 2', '이태원로 3', '이태원로 4'):
        for P in edge_near(MEM, nm, 2.5): [fence(list(q.coords), 1.2, colour, 1.1) for q in getattr(LineString(P).difference(gate), 'geoms', [LineString(P).difference(gate)]) if q.length > 4]
    B2_ = max((g for g in SITE if g.contains(Point(D(2240, 1200)))), key=lambda g: g.area)
    block_wall(D_((2100, 470), (2128, 700), (2140, 950), (2150, 1200), (2160, 1480)), 2.0, '#b0a898')                       # 주택가와 기념관 사이 담
    for nm in ('이태원로 1', '이태원로 2'):
        for P in edge_near(B2_, nm, 3.5, G_((2170, 1480), (2460, 1480), (2460, 1830), (2170, 1830))): block_wall(P, 1.5, '#a39c8c')
    fence(D_((2176, 1482), (2390, 1482), (2440, 1560), (2448, 1740)), 1.5, steel, 2.0)
    # 기름 저장통
    for x, y, r, h in ((2281, 1535, 8.5, 9), (2363, 1528, 8.3, 9)):
        q = D(x, y); yb = YG(*q); cyl('v_pl', X(q[0]), Z(q[1]), yb - .6, yb + h, r, n=40, col='#dcd6c8', cap=False); cyl('v_pl', X(q[0]), Z(q[1]), yb + h, yb + h + 1.1, r + .1, .4, 40, '#cdc7b9'); [cyl('v_pl', X(q[0]), Z(q[1]), yb + v, yb + v + .12, r + .06, n=40, col='#bab4a6', cap=False) for v in (2.4, 4.8, 7.2, 8.8)]; f = Fr(*q, .6); [bar('paint', f(r + .25, b, yb), f(r + .25, b, yb + h + .6), .06, '#8a8f90') for b in (-.25, .25)]; [bar('paint', f(r + .25, -.25, yb + v), f(r + .25, .25, yb + v), .04, '#8a8f90') for v in np.arange(.4, h, .45)]
    # 마당 등과 긴의자
    for u, v in [(s * 22, v) for s in (-1, 1) for v in (78, 96, 114, 128)] + [(s * u, 77.5) for s in (-1, 1) for u in (45, 68, 90)] + [(93.5, v) for v in (-50, -28, -6, 16, 38, 60)] + [(120.3, v) for v in (-46, -20, 6, 32, 58)] + [(s * 47 * cos(a), -47 * sin(a)) for s in (1,) for a in (.25, .7, 2.44, 2.9)] + [(-93 + 14 * cos(a), 101 + 14 * sin(a)) for a in (.5, 2.1, 3.7, 5.3)]:
        p = UR(u, v); SU.contains(Point(p)) and ornate(X(p[0]), Z(p[1]), YG(*p))
    for u, v, a in [(s * 30, 77.8, 0) for s in (-1, 1)] + [(s * 55, 77.8, 0) for s in (-1, 1)] + [(119.4, v, pi / 2) for v in (-52, -33, -13, 12, 25, 45)] + [(100 + 9 * i, -83.4, 0) for i in range(5)]: f = UF(u, v, a); bench(f, gy(f))
    for i in range(7):                                    # 상징탑 앞 긴 화단 줄
        for s in (-1, 1): f = UF(s * (6.5 + 4.2 * i), 137 - abs(i - 3) * 0.2); y = gy(f); box3('v_pl', f, -1.6, 1.6, -.7, .7, y - .3, y + .5, L3('#8f8b83'), 'nsewt'); blob(f.o[0], y + .75, f.o[1], 1.5, .45, .7, rl.choice(['#6d9a43', '#54783a', '#c8607a', '#d8a03a']))
    f = UF(-38, 139); y = gy(f); box3('paint', f, -2.4, 2.4, -.28, .28, y, y + 1.3, '#2c2e31', 'nsewtb'); signf('wmGate', f, 0, .3, y + .1, 4.4, '전쟁기념관'); signf('wmGate', f, 0, -.3, y + .1, 4.4, '전쟁기념관', (0, -1))
    f = PF(2420, 1716, 8); y = gy(f); box3('paint', f, -.55, .55, -.12, .12, y, y + 1.9, '#33363a', 'nsewtb'); signf('wmOut', f, 0, .14, y + .5, 1.0, '전쟁기념관'); f = PF(2250, 980, 0); y = gy(f); [bar('paint', f(a, 0, y), f(a, 0, y + 2.5), .08, '#8f9496') for a in (-2.6, 2.6)]; box3('paint', f, -2.9, 2.9, -.05, .05, y + 2.0, y + 2.95, '#f2c31c', 'nsewtb'); signf('wmBig', f, 0, .07, y + 2.02, 5.6, '전쟁기념관')
    # 주차장 차단기
    for x, y_ in ((2316, 1006), (2186, 968)): f = PF(x, y_); y = gy(f); box3('paint', f, -.25, .25, -.25, .25, y, y + 1.1, '#e0a020', 'nsewt'); bar('paint', f(0, .1, y + .95), f(4.2, .1, y + 1.0), .09, '#e84a3a')
    # 지하철 출입구(카카오맵 자리)
    for no, x, y, a in ((9, 1668, 1142, -28), (11, 2010, 1290, 72), (12, 2046, 1402, 72), (8, 1562, 1420, 92), (7, 1552, 1508, 92), (14, 1818, 1624, -6), (13, 1920, 1615, 4), (6, 1420, 1712, -52), (1, 1560, 1830, 128), (2, 1424, 1990, 128)):
        q = Point(D(x, y)); A_ = SU.buffer(-3.4).difference(FP.buffer(3.2)); q = shapely.ops.nearest_points(A_, q)[0]; exit_(no, *PXY((q.x, q.y)), a)
    # 어린이공원 놀이터·정자
    x, y = D(2252, 1888); slide(x, y, .4); swing(*D(2290, 1905), .9); f = PF(2222, 1812, 20); y = gy(f); [bar('paint', f(a, b, y), f(a, b, y + 2.6), .18, '#7a4f34') for a in (-1.8, 1.8) for b in (-1.8, 1.8)]; T_ = f(0, 0, y + 4.1); Q = [f(a, b, y + 2.6) for a, b in ((-2.6, 2.6), (2.6, 2.6), (2.6, -2.6), (-2.6, -2.6))]; [(tri('v_tile', Q[i], Q[(i + 1) % 4], T_, ((0, 0), (2.6, 0), (1.3, 1.5)), L3('#4f5558')), tri('v_pl', Q[(i + 1) % 4], Q[i], T_, ((0, 0),) * 3, L3('#6a4a34'))) for i in range(4)]; box3('paint', f, -1.6, 1.6, -1.6, 1.6, y + .3, y + .42, '#a8784c', 'nsewtb'); [bench(PF(x, y_, a), gy(PF(x, y_, a))) for x, y_, a in ((2310, 1862, 30), (2330, 1940, 100), (2200, 1800, 50))]
def poles():                                              # 전봇대와 늘어진 전선
    LNS = [((1706, 1660), (1710, 1750), (1698, 1860), (1698, 1985), (1688, 2120), (1672, 2260), (1652, 2400), (1642, 2520), (1634, 2610)), ((1710, 1752), (1870, 1762), (2040, 1770), (2138, 1764)), ((1700, 1994), (1800, 1972), (1910, 1934), (2050, 1882), (2150, 1846)), ((2170, 1846), (2230, 1936), (2306, 2024), (2350, 2050)), ((2346, 2050), (2312, 2160), (2296, 2270), (2284, 2400), (2266, 2560)), ((1902, 1950), (1950, 2050), (1972, 2150), (1988, 2226)), ((2090, 1890), (2130, 1980), (2200, 2044)), ((1920, 500), (1950, 640), (1958, 750), (1992, 905), (2028, 1060)), ((1060, 1240), (1180, 1282), (1310, 1326), (1440, 1378)), ((1310, 1612), (1240, 1700), (1160, 1808), (1096, 1900)), ((1340, 1616), (1440, 1470), (1512, 1352)), ((1730, 2340), (1808, 2470), (1880, 2580)), ((1260, 2100), (1180, 2205), (1100, 2310))]
    for L_ in LNS:
        T_ = []
        for p in L_:
            q = shapely.ops.nearest_points(SU.buffer(-.7).difference(FP.buffer(.5)), Point(D(*p)))[0]; x, z = X(q.x), Z(q.y); y = YG(q.x, q.y); h = rl.uniform(8.6, 9.8); cyl('v_pl', x, z, y - .3, y + h, .17, .11, 9, '#b5b2aa', False); bar('paint', (x - .9, y + h - .7, z), (x + .9, y + h - .7, z), .09, '#7d8183'); rl.random() < .5 and cyl('paint', x + .38, z, y + h - 2.4, y + h - 1.4, .26, n=10, col='#9a9fa1'); rl.random() < .5 and box3('paint', Fr(q.x, q.y), .1, .5, -.2, .2, y + 1.4, y + 2.1, '#c9cccb', 'nsewtb'); T_.append((x, y + h, z))
        for a, b in zip(T_, T_[1:]):
            for o, d in ((-.8, .65), (0, .65), (.8, .65), (.1, 2.9), (-.1, 3.2)): P = [(a[0] + (b[0] - a[0]) * t + o, a[1] + (b[1] - a[1]) * t - d - 2.2 * t * (1 - t), a[2] + (b[2] - a[2]) * t) for t in np.linspace(0, 1, 6)]; [bar('paint', m, n, .035, '#26282a') for m, n in zip(P, P[1:])]
TOW = [G_(*q) for q in ([(1282, 580), (1408, 568), (1425, 682), (1304, 706)], [(1448, 672), (1560, 652), (1580, 762), (1470, 782)], [(1418, 1045), (1468, 1040), (1482, 992), (1530, 1000), (1538, 1030), (1525, 1060), (1558, 1095), (1498, 1142), (1465, 1085), (1420, 1095)], [(1195, 900), (1230, 840), (1280, 870), (1330, 905), (1365, 885), (1382, 930), (1325, 950), (1310, 980), (1240, 955), (1195, 930)], [(1486, 885), (1520, 845), (1560, 870), (1610, 860), (1620, 920), (1575, 955), (1540, 988), (1505, 970), (1512, 925)], [(1022, 640), (1125, 615), (1152, 715), (1052, 745)], [(915, 850), (955, 798), (1060, 825), (1040, 905), (975, 925)])]
SAM = [G_((1447, 2105), (1628, 2118), (1612, 2255), (1432, 2240)).difference(G_((1478, 2142), (1590, 2150), (1580, 2222), (1468, 2212))), G_((1447, 2248), (1513, 2255), (1485, 2345), (1460, 2375), (1390, 2315)), G_((1495, 2335), (1560, 2340), (1548, 2490), (1530, 2495), (1520, 2605), (1455, 2595), (1460, 2510), (1480, 2510))]
FP = unary_union([FP] + TOW + [Polygon(g.exterior) for g in SAM] + [G_((2205, 705), (2358, 697), (2368, 955), (2212, 958)), G_((2352, 1040), (2426, 1040), (2426, 1138), (2352, 1138)), G_((2420, 1250), (2495, 1248), (2500, 1370), (2440, 1372))])
def land(): ground_(); hill()
def land2(): trees(); furniture(); parking(); poles()
PARTS = dict(land=land, street=land2)

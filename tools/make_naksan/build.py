# 한양도성 낙산구간 공원 — python3 build.py 출력폴더 → hi·ih·ns·nb(땅 네 조각)·mus(박물관) .glb. 부품은 make_jangchung/build.py 것을 쓴다. 성곽은 여기 없다(map_data.js의 FENCES)
import sys, os
_j = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_jangchung/build.py'), encoding='utf8').read(); exec(_j[:_j.index("PDH = {d['n']")])
PDH = {d['n']: d for d in PD}; cen = lambda n: (PDH[n]['g'].centroid.x, PDH[n]['g'].centroid.y); off = lambda n, a, r: (cen(n)[0] + r * S * cos(a), cen(n)[1] + r * S * sin(a)); CEN = {}; PART[0] = '공원'; ONE = 0
ZB = [-9999, CUTS[2], CUTS[1], CUTS[0], 9999]; ZONES = dict(hi=3, ih=2, ns=1, nb=0); ZBOX = {k: box(-4000, ZB[i], -1000, ZB[i + 1]) for k, i in ZONES.items()}; zone = lambda z: next(k for k, i in ZONES.items() if ZB[i] <= z < ZB[i + 1])
BLD = [dict(g=MUS), dict(g=HALL), dict(g=GYM), dict(g=WC)]; ALLREG = list(REG)
def gnd(k):
    REG[:] = [(n, q, f, m) for n, g, f, m in ALLREG if g.intersects(ZBOX[k]) for q in geoms(g.intersection(ZBOX[k]), .02)]; ground(); REG[:] = ALLREG
def bench2(c, a): f = Fr(*c, a); g = YG(*c); box3('wood', f, -.9, .9, -.22, .22, g + .4, g + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .26, g + .6, g + .95, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .26, g - .1, g + .6, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def post(p, y0, y1, r=.08, col='#5d6a66', n=6): cyl('paint', X(p[0]), Z(p[1]), y0, y1, r, n=n, col=col)
def ring_rail(P, h=1.05, every=2.2, skip=None):          # 나무 난간(닫힌 줄)
    L = LineString(list(P) + [P[0]]); n = max(3, round(L.length / S / every)); Q = [L.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]
    for a, e in zip(Q, Q[1:]):
        if skip is not None and skip.intersects(LineString([a, e])): continue
        A, E = (X(a[0]), YG(*a), Z(a[1])), (X(e[0]), YG(*e), Z(e[1])); bar('paint', (A[0], A[1] - .3, A[2]), (A[0], A[1] + h, A[2]), .1, '#7a5a3a'); [bar('paint', (A[0], A[1] + t, A[2]), (E[0], E[1] + t, E[2]), .07, '#8f6e48') for t in (h, h * .55)]
IT = []; it = lambda c, fn: IT.append((c, fn)); brd = lambda c, k, to, *a: it(c, lambda: board(c, k, to, *a)); wayp = unary_union([p['l'].buffer(p['w'] / 2 + 14) for p in PT])
# ── 안내판 ──
for c, k, to, *a in (((-2110.4, -2986.4), 'hp', (-2124.5, -2965.4)), ((-2083.5, -2973.4), 'map', (-2089.5, -2955.3), 2.2, 1.5), ((-2232.2, -3165.8), 'hp', (-2254.2, -3170.8)), ((-2127.1, -3217.9), 'road', (-2137.1, -3210.9)), ((-2001.5, -2977.4), 'road', (-1996.5, -2960.4)), ((-2187.9, -3979.5), 'ih', (-2197.8, -3992.5)), ((-2163.8, -4047.6), 'road', (-2171.8, -4047.6)), ((-2145, -4516.6), 'ns', (-2127, -4508.6)), ((-2173, -4520.6), 'map', (-2159, -4516.6), 2.2, 1.5),
                     ((-2147.1, -4478.5), 'top', (-2159.1, -4480.5)), ((-2193.9, -4557.7), 'pl', (-2184.9, -4568.7)), ((-2178.8, -4650.9), 'js', (-2184.8, -4638.9)), ((-2322.7, -4725.1), 'j1', (-2311.7, -4721)), ((-2398.5, -4847.3), 'j2', (-2406.5, -4855.3)), ((-2357.3, -4943.5), 'j3', (-2348.3, -4954.5)), ((-2410.1, -4478.5), 'ns', (-2423.1, -4486.6)), ((-2379.1, -4436.4), 'map', (-2377.1, -4453.5), 2.2, 1.5), ((-2277.2, -4405.4), 'nj', (-2265.2, -4406.4)),
                     ((-2356.8, -5300.3), 'road', (-2367.7, -5306.3)), ((-2505.2, -5643), 'v369', (-2509.2, -5633)), ((-2723.1, -5733.2), 'hh', (-2743, -5746.2)), ((-2087.1, -4484.5), 'road', (-2099, -4500.6))): brd(c, k, to, *a)
# ── 가로등: 안팎 산책로를 따라 약 25m마다, 의자 ──
for p in PT:
    if p['L'] < 70 or p['n'] in ('주차장 길', '이화장 윗길'): continue
    sgn = -1 if p['i'] else 1
    for j, s in enumerate(np.arange(18, p['L'] - 10, 40)):
        a, e = [np.array(p['l'].interpolate(s + v).coords[0]) for v in (-.5, .5)]; u = (e - a) / np.hypot(*(e - a)); n = np.array((-u[1], u[0]))
        for q in (1, -1):
            c = tuple(a + n * q * (p['w'] / 2 + 1.6)); P9 = Point(c)
            if SITE.buffer(-2).contains(P9) and NOT.distance(P9) > .6 and WL.distance(P9) > 5 and all(b_['g'].distance(P9) > 3 for b_ in BLD) and bool(side(*[A1(v) for v in c])[0]) == (p['i'] is not False):
                if j % 3 == 1 and p['m'] != 'asphalt': c2 = tuple(a + n * q * (p['w'] / 2 + 1.2)); it(c2, lambda c2=c2, n=n, q=q: bench2(c2, -atan2(-(n * q)[1], -(n * q)[0]) - pi / 2))
                else: it(c, lambda c=c: lamp(*c))
                break
# ── 낙산정·쉼터·운동기구 ──
it(cen('낙산정'), lambda: pavilion(cen('낙산정'), 3.2, 'nj', n=4, ang=.35))
for n, a, r, k in (('공원 쉼터', 1.2, 2.6, 'p'), ('이화 쉼터', .4, 1.2, 'p'), ('운동 마당', 1.45, 9, 'g'), ('운동 마당', -1.7, 9, 'g'), ('낙산 정상', 1.57, 5.5, 'g'), ('제3전망광장', 2.6, 3, 'b'), ('제2전망광장', 3.1, 6, 'b'), ('제2전망광장', 2.2, 6, 'b'), ('제2전망광장', 4.0, 6, 'b'), ('제1전망광장', 2.6, 5, 'b'), ('잔디 쉼터', 1.5, 2.8, 'b'), ('놀이광장', .9, 8, 'p'), ('붉은 마당', 0, 2, 'b'), ('붉은 마당', -1.57, 14, 'g')):
    c = off(n, a, r); it(c, (lambda c=c: pergola(c, .4)) if k == 'p' else (lambda c=c: gymset(c, .5)) if k == 'g' else (lambda c=c, a=a: bench2(c, -a - pi / 2)))
it(cen('제2전망광장'), lambda: ring_rail([off('제2전망광장', t, 8.2) for t in np.linspace(1.9, 4.9, 16)], skip=LineString([off('제2전망광장', 1.9, 8.2), off('제2전망광장', 4.9, 8.2)]).buffer(.1) if 0 else unary_union([p['l'].buffer(p['w'] / 2 + 1) for p in PT if p['n'] in ('제2전망 길', '운동 마당길')] + [Polygon([off('제2전망광장', 1.9, 7.6), off('제2전망광장', 4.9, 7.6), cen('제2전망광장')]).buffer(-2)])))
_w3 = PDH['제3전망광장']['g'].buffer(-1); it(cen('제3전망광장'), lambda: ring_rail(list(_w3.exterior.coords)[:-1], skip=box(-2342.3, -4969.6, -2326.3, -4939.5).union(next(p for p in PT if p['n'] == '전망광장 사잇길')['l'].buffer(4.5))))
_w1 = PDH['제1전망광장']['g'].buffer(-1); it(cen('제1전망광장'), lambda: ring_rail(list(_w1.exterior.coords)[:-1], skip=unary_union([p['l'].buffer(p['w'] / 2 + 1.2) for p in PT if p['n'] in ('전망광장 사잇길', '놀이광장 앞길', '제1전망 암문길', '운동 마당길', '숲길 윗갈래')])))
# ── 놀이광장: 둥근 무대와 반원 계단 의자 ──
def stage():
    c = (-2178.9, -4589.8); y = YG(*c); cyl('gran1', X(c[0]), Z(c[1]), y - .5, y + .35, 4.2, n=18)
    for r in (7.5, 9.2):
        for t in np.linspace(2.5, 4.6, 9): f = Fr(c[0] + r * S * cos(t), c[1] + r * S * sin(t), -t); h = YG(c[0] + r * S * cos(t), c[1] + r * S * sin(t)); box3('gran1', f, -.25, .25, -r * .12, r * .12, h - .3, h + .42, None, 'nsewt')
it((-2178.9, -4589.8), stage)
# ── 운동장: 테니스장·농구장·배드민턴장·흙 운동장 ──
def court(P, W_, L_, ang, kind):
    y = YG(*P) + .04; R = lambda a, e: (P[0] + (a * cos(ang) - e * sin(ang)) * S, P[1] + (a * sin(ang) + e * cos(ang)) * S); a, l = W_ / 2, L_ / 2; c0 = '#f4f2ea'; lines([R(-a, -l), R(a, -l), R(a, l), R(-a, l)], .08, y, c0, True); lines([R(-a, 0), R(a, 0)], .08, y, c0)
    if kind == 'net': [post(R(s * (a + .5), 0), y - .2, y + 1.25, .05, '#3a3d40') for s in (-1, 1)]; fence([R(-a - .5, 0), R(a + .5, 0)], 'wire', 1.0, None, [(y + .08) * S] * 2)
    else:
        for s in (-1, 1): p = R(0, s * (l - .3)); post(p, y - .2, y + 3.0, .09, '#4a4f54'); f = Fr(*p, -ang); box3('paint', f, -.9, .9, -.05 - s * .6 - .03, .05 - s * .6, y + 2.6, y + 3.6, '#f4f4f2', 'nsewtb'); cyl('paint', f(0, -s * 1.0, 0)[0], f(0, -s * 1.0, 0)[2], y + 2.88, y + 2.92, .28, n=10, col='#e06a2a')
def high(P, h=3.0):                                     # 운동장 둘레 그물
    Q = [tuple(p) for p in P]; L = LineString(Q + [Q[0]]); n = round(L.length / 6); Q = [L.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]; acc = NOT.buffer(0)
    for a, e in zip(Q, Q[1:]):
        if any(p['l'].distance(LineString([a, e])) < p['w'] / 2 + .6 for p in PT): continue
        [fence(list(v), 'wire', h, None, [YG(*q) * S for q in v]) for v in ((a, e), (e, a))]; post(a, YG(*a) - .3, YG(*a) + h + .1, .05, '#4a7a5a')
it(cen('테니스장'), lambda: ([court((cen('테니스장')[0] + dx, cen('테니스장')[1]), 10.97, 23.77, -.1, 'net') for dx in (-11,)], high(PDH['테니스장']['g'].buffer(-1).exterior.coords[:-1], 3.2)))
it(cen('농구장'), lambda: (court(cen('농구장'), 11, 20, -.1, 'hoop'), high(PDH['농구장']['g'].buffer(-.8).exterior.coords[:-1], 2.6)))
it(cen('배드민턴장'), lambda: [court((cen('배드민턴장')[0] - k * 2, cen('배드민턴장')[1] + k * 10), 13.4, 6.1, .18, 'flat') or [post((cen('배드민턴장')[0] + e * 1.6, cen('배드민턴장')[1] + k * 10 + e * 4.9), YG(*cen('배드민턴장')), YG(*cen('배드민턴장')) + 1.6, .05, '#3a3d40') for e in (-1, 1)] for k in (-1, 0, 1)] if 0 else court(cen('배드민턴장'), 6.1, 13.4, .2, 'net'))
# ── 중앙광장 흰 그늘막, 낙산전시관·체육관·화장실 ──
def low(g): return min(float(v) for v in TF(*np.array(g.exterior.coords).T)) / S - .6
def canopy():
    c = (-2386.6, -4485.6); y = YG(*c); P = [(c[0] - 5, c[1] - 16), (c[0] + 5, c[1] - 6), (c[0] + 5, c[1] + 8), (c[0] - 5, c[1] + 14), (c[0] - 7, c[1])]; T = (X(c[0] + 1), y + 6.2, Z(c[1])); V = [(X(p[0]), y + 3.1 + (.9 if i % 2 else 0), Z(p[1])) for i, p in enumerate(P)]
    for a, e in zip(V, V[1:] + V[:1]): tri('paint', a, e, T, ((0, 0),) * 3, '#f6f7f6'); tri('paint', e, a, T, ((0, 0),) * 3, '#e2e5e4')
    [cyl('paint', v[0], v[2], y - .3, v[1], .1, n=6, col='#d9dcdd') for v in V]; cyl('paint', T[0], T[2], y - .3, T[1], .14, n=8, col='#d9dcdd')
it((-2386.6, -4485.6), canopy)
def hall():
    y = YG(*HALL.centroid.coords[0]); W_ = mass(HALL, 'cpanel', low(HALL), y + 4.6, 'whroof', .5, '#c9ccca')
    for w in W_: band(w, 'nglassd', .6, w.L - .6, y + .5, y + 3.4, .05)
    w = max(W_, key=lambda w: -w.n[0] + w.n[1]); w.pic('sf_grey', w.L / 2 - 1.4, w.L / 2 + 1.4, .1, y, y + 2.6); tx_(w, 'hall', w.L / 2, y + 3.65, .7, .12); hipr('grglass', HALL.buffer(-1.5), y + 4.7, 1.5, 0)
it(HALL.centroid.coords[0], hall)
def gym():
    y = YG(*GYM.centroid.coords[0]); W_ = mass(GYM, 'rbrick', low(GYM), y + 3.4, 'brroof', 0); [band(w, 'nglassd', .8, w.L - .8, y + 1.6, y + 2.6, .05) for w in W_ if w.L > 4]; hipr('brroof', GYM, y + 3.3, 1.6, .5); w = max(W_, key=lambda w: -w.n[0] * (w.L > 2)); w.pic('sf_wood', w.L / 2 - .9, w.L / 2 + .9, .08, y, y + 2.3); w = max(W_, key=lambda w: w.L); tx_(w, 'gym', w.L / 2, y + 2.7, .55, .1)
it(GYM.centroid.coords[0], gym)
def wc():
    y = YG(*WC.centroid.coords[0]); W_ = mass(WC, 'wbrick', low(WC), y + 3.0, 'groofc', 0); hipr('slate', WC, y + 2.9, 1.5, .5); w = max(W_, key=lambda w: w.n[0]); w.pic('sf_wh', w.L * .25, w.L * .75, .06, y, y + 2.2); w.sg('wc', w.L * .3, w.L * .7, .1, y + 2.25, y + 2.75)
it(WC.centroid.coords[0], wc)
# 한성대입구역 쪽 끝의 나무 계단
def deck():
    p = next(p for p in PT if p['n'] == '도성 바깥길 2'); w9 = p['w'] / 2 / S
    for s in np.arange(p['L'] - 62, p['L'] - 4, .9 * S):
        c, e = [p['l'].interpolate(s + v) for v in (0, .5)]
        if SITE.contains(c): y = YG(c.x, c.y); box3('wood', Fr(c.x, c.y, -atan2(e.y - c.y, e.x - c.x)), -.44, .44, -w9, w9, y - .2, y + .06, None, 'nsewt')
    for o in (1, -1):
        V = []
        for s in np.arange(p['L'] - 62, p['L'] - 4, 3.2):
            c, e = [np.array(p['l'].interpolate(s + v).coords[0]) for v in (0, .5)]; n = np.array((-(e - c)[1], (e - c)[0])); q = c + n / np.hypot(*n) * o * (p['w'] / 2 + .3); SITE.contains(Point(q)) and V.append((X(q[0]), YG(*q), Z(q[1])))
        [bar('paint', (v[0], v[1] - .3, v[2]), (v[0], v[1] + 1.05, v[2]), .1, '#7a5a3a') for v in V]; [bar('paint', (a[0], a[1] + t, a[2]), (e[0], e[1] + t, e[2]), .07, '#8f6e48') for a, e in zip(V, V[1:]) for t in (1.05, .55)]
it((-2742.1, -5701.1), deck)
# ── 나무: 성곽과 산책로가 보이게 성기게, 다섯 종류 안에서(둥근 활엽수·소나무·은행나무·단풍) ──
NOT = unary_union([NOT, WB_.buffer(13), Point(cen('낙산정')).buffer(26)] + [Point(c).buffer(4) for c, _ in IT]); shapely.prepare(NOT); FR = unary_union([g for n, g, f, m in ALLREG if m == 'forest']); LW = unary_union([g for n, g, f, m in ALLREG if m == 'grass'])
def ltree(px, py, s, k): tree(px, py, _q.choices(['round', 'pine', 'ginkgo', 'maple'], [70, 18, 7, 5])[0], s * 1.05)
_f0 = forest
def forest(g, n, gap): g.buffer(-3.4).difference(NOT.buffer(2.6)).area > 20 and _f0(g, n, gap)
def woods(k):
    g = FR.intersection(ZBOX[k]).buffer(0); forest(g, int(g.area / 290), 14.5); g = LW.intersection(ZBOX[k]).buffer(0); forest(g, int(g.area / 1500), 24)
# 흥인지문공원 억새와 노란 꽃
def reeds():
    for c, r, n, cs in (((-2097.3, -3105.7), 26, 60, ('#cdbf95', '#bfae82', '#d8ccaa')), ((-2061.3, -3089.6), 22, 50, ('#cdbf95', '#bfae82', '#d8ccaa')), ((-2074.4, -3039.5), 22, 40, ('#d8b43a', '#8fa04a', '#c9a93e')), ((-2159.2, -3137.7), 20, 34, ('#d8b43a', '#8fa04a', '#c9a93e'))):
        for _ in range(n):
            a, d = _q.uniform(0, 6.28), r * sqrt(_q.random()); p = (c[0] + d * cos(a), c[1] + d * sin(a))
            if LW.contains(Point(p)) and NOT.distance(Point(p)) > 1: lblob(X(p[0]), YG(*p) + .3, Z(p[1]), _q.uniform(.5, .9), _q.uniform(.45, .8), _q.choice(cs))
it((-2089.3, -3095.6), reeds)
NAME = dict(hi='HeunginjimunPark', ih='NaksanWallIhwa', ns='NaksanPark', nb='NaksanWallNorth')
for k in ZONES:
    gnd(k)
    for p in PT:
        if p['m'] in ('path', 'dirt') or p['n'] in ('공원 가운뎃길', '율곡로 나들목'): q = p['l'].intersection(ZBOX[k]); q.length > 20 and abs(q.length - p['l'].length) < 1 and along_path(p)
    [fn() for c, fn in IT if zone(c[1]) == k]; woods(k); g = SITE.intersection(ZBOX[k]); c = (round(g.centroid.x), round(g.centroid.y)); out(k, NAME[k], c)
# ══ 한양도성박물관(서울디자인지원센터): 지붕 윤곽·옥상 잔디는 스카이뷰, 겉모습은 사용자 모델(models/place_흥인지문공원.glb)의 흰 판 + 초록 띠창 + 세로 살 + 녹슨 철문. 층수·높이는 어림 ══
PART[0] = '박물관'; y = YG(*MUS.centroid.coords[0]); H = 15.6; W_ = mass(MUS, 'paint', low(MUS), y + H, 'grass', 1.0, '#f3f4f2')
for m9, (P9, N9, U9, C9, I9) in list(G.items()):
    if m9 == 'paint': C9[:] = [tuple(lin('#d3d6da')) if max(c) > .98 else c for c in C9]
for w in W_:
    if w.L < 2: continue
    w.box('paint', 0, w.L, 0, .12, y + H + .6, y + H + 1.02, '#fafbf9', 'frltb')
    for fl in range(5):
        t = y + .75 + fl * 3.05; w.box('paint', .25, w.L - .25, -.02, .05, t, t + 1.75, '#2f5a53', 'f')
        for h in (.0, .58, 1.16, 1.75): w.box('paint', .1, w.L - .1, .22, .27, t + h, t + h + .05, '#e3e6e8', 'frtb')
    n = max(1, round(w.L / 2.9)); [w.box('paint', min(w.L - .22, max(0, w.L * i / n - .11)), min(w.L, max(.22, w.L * i / n + .11)), 0, .34, y + .1, y + H + .6, '#b9bdc2', 'frl') for i in range(n + 1)]
w = max(W_, key=lambda w: -w.n[0] * w.L); w.box('paint', w.L / 2 - 3.2, w.L / 2 + 3.2, 0, 2.2, y + 3.05, y + 3.3, '#eef0ee', 'frltb'); w.box('grglass', w.L / 2 - 2.6, w.L / 2 + 2.6, 0, .42, y, y + 3.05, None, 'frl'); tx_(w, 'sdc', w.L / 2, y + 3.4, .62, 2.24); w.box('paint', w.L / 2 - 4.9, w.L / 2 + 4.9, 0, .45, y + 12.5, y + 14.4, '#e9ebec', 'frltb'); tx_(w, 'mus', w.L / 2, y + 12.85, 1.2, .5)
w = max(W_, key=lambda w: w.n[1] * w.L); w.box('paint', w.L / 2 - 4, w.L / 2 + 4, 0, .45, y + 12.5, y + 14.4, '#e9ebec', 'frltb'); tx_(w, 'mus', w.L / 2, y + 12.95, .98, .5); w = max(W_, key=lambda w: w.n[0] * w.L); w.pic('sf_grey', w.L / 2 - 1.3, w.L / 2 + 1.3, .42, y + .3, y + 2.9)
c = (-2141.7, -3154.8); f = Fr(*c, 0); g9 = YG(*c); box3('paint', f, -.2, .2, -2.6, 2.6, g9 - .4, g9 + 3.6, '#5a3020', 'nsewt'); [tree(-2150.2, z9, 'pine', .42) for z9 in np.arange(-3208, -3156, 7.5)] if 0 else None
RF = Polygon([(-2158.1, -3194.8), (-2145.1, -3193.8), (-2145.2, -3168.8), (-2158.2, -3169.8)]); mass(RF, 'cpanel', y + H, y + H + 3.2, 'whroof', .3, '#dfe2e0'); acs([], 0)
CEN_M = (round(MUS.centroid.x, 1), round(MUS.centroid.y, 1)); out('mus', 'HanyangdoseongMuseum', CEN_M)
print('무늬 없는 재질', sorted(MISS)); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w'))

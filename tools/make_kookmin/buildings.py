# 건물. 층수·높이는 로드뷰(2010·2026)에서 세고 어림했다. base = 1층 바닥 높이(m)
from facade import *
c_ = lambda g: (g.centroid.x, g.centroid.y)
def near(a, b, *q, r=6.): m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); return any(dist(m, p) < r for p in q)
# ── 윗동네: 북악관·조형관 ──
def bukak():
    g = BD['북악관']; B, N, F_ = 45.2, 15, 3.55
    def deco(P, L, base, nf, fh_, zt, rows, cols, gy, us):
        if L < 20: return
        for f in range(1, nf + 1): ubox('pink', P, 1.9, L - 1.9, base + f * fh_ - .28, base + f * fh_ + .12, 0, .75, '#fff5ee')      # 층마다 나온 차양
        for u in np.linspace(1.9, L - 1.9, max(2, round((L - 3.8) / 3.7)) + 1): ubox('pink', P, u - .13, u + .13, base + fh_ + .1, zt - .9, 0, .7, '#f4e8e0', 'flr')
    def over(a, b, L, az):
        if L > 20: return dict(glass='winb', uw=3., mg=2.2, dep=.45)
        if 9 < L <= 40: return dict(style='small', bay=6.5, ww=1.7, glass='winb', deco=None)
    top = facade(g, B, N, F_, 'pink', 'ribbon', 'winb', over=over, deco=deco, g1=(.3, .5), par=1.2)
    ring_ = list(shapely.minimum_rotated_rectangle(g).exterior.coords); E = sorted(zip(ring_, ring_[1:]), key=lambda e: dist(*e)); ends = E[:2]
    for a, b in ends:                                         # 짧은 벽 가운데 파란 유리 띠
        if shapely.geometry.polygon.orient(g, -1).exterior is None: continue
        P, L = frame(*((a, b) if Polygon([a, b, c_(g)]).exterior.is_ccw is False else (b, a))); u = L / 2
        quad('curtb', P(u - 1.9, B + 4, -.25), P(u + 1.9, B + 4, -.25), P(u + 1.9, top + .8, -.25), P(u - 1.9, top + .8, -.25), '#ffffff', ((0, 0), (.76, 0), (.76, 8), (0, 8))); ubox('pink', P, u - 2.2, u - 1.9, B + 3.6, top + 1., 0, .35); ubox('pink', P, u + 1.9, u + 2.2, B + 3.6, top + 1., 0, .35)
    r = shapely.affinity.scale(g, 1.03, 1.05); flat('conc', r.difference(g.buffer(-.5)), top + 1.75, '#e8dfd8'); walls('conc', r, top + 1.2, top + 1.75, '#e8dfd8'); flat('conc', r, top + 1.2, '#b9b0a8', False)       # 꼭대기 처마
    pent = PG(K('north', (1352, 270), (1428, 322), (1392, 372), (1318, 322))) if False else shapely.affinity.translate(shapely.affinity.scale(g, .36, .5), -12.5, -9); house(pent, top, 4.2, 'pink'); hvac(g.difference(pent.buffer(2)), top, 8)
    f, y = door(U(1215, 1405), 122, 7., 3.6, None, (11., 6.5), '#d9cdc4', 'pink'); [quad('step', f(-5.5, 6.5 + i * .35, y - .16 * i - .02), f(5.5, 6.5 + i * .35, y - .16 * i - .02), f(5.5, 6.15 + i * .35, y - .16 * i - .02), f(-5.5, 6.15 + i * .35, y - .16 * i - .02)) for i in range(1, 2)]
def johyeong():
    g = BD['조형관']; B = 43.6
    def over(a, b, L, az):
        if 195 < az < 245 and L > 12: return dict(style='ribbon', glass='win', mg=1.)                                 # 산 쪽
        if L < 9: return dict(style='none')
    def deco(P, L, base, nf, fh_, zt, rows, cols, gy, us):
        ubox('conc', P, 0, L, zt - .5, zt + .02, 0, .25, '#e6e0d6')
        if L > 9: [ubox('conc', P, 1., L - 1., base + f * fh_ + .72, base + f * fh_ + .9, 0, .1, '#e6e0d6', 'ft') for f in range(1, nf)]
    top = facade(g, B, 6, 3.75, 'bricko', 'punch', 'win', over=over, deco=deco, roof='metal', bay=5.4, ww=4.3)
    f = PG(K('ne', (898, 110), (1000, 180), (960, 236), (862, 166))); house(f.intersection(g.buffer(-1)), top, 3.2, 'bricko', roof='metal'); hvac(g, top, 12)
    p = U(2015, 1230); gcyl(*p, top + 1.5, 3.4, 20, '#e9e5dc', 'conc')                                        # 꺾인 곳의 흰 둥근 계단실과 발코니
    for k in range(1, 6): cyl(*p, B + k * 3.75 - .1, B + k * 3.75 + 1., 5.2, 5.2, 24, '#f1eee6', 'conc', cap=False); flat('conc', Point(*p).buffer(5.2, 6), B + k * 3.75, '#dcd7cb'); flat('conc', Point(*p).buffer(5.2, 6), B + k * 3.75 - .1, '#b5b0a5', False)
    door(U(1920, 1455), 125 + 180, 5., 3., None, (7., 3.)); door(U(2300, 1010), 122, 6., 3.1, None, (8., 3.4), '#c9c3b8', 'conc')
# ── 광장 둘레 ──
def bonbu():
    g = BD['본부관']; B = 39.
    def deco(P, L, base, nf, fh_, zt, rows, cols, gy, us):
        if L < 12: return
        for c0, c1 in cols: m = (c0 + c1) / 2; [ubox('cream', P, u - .32, u + .32, max(float(gy.min()) - .3, base - .5), base + (nf - 1) * fh_ + .1, 0, .55, '#fffaf0', 'flr') for u in (c0 - .45,)]
        ubox('cream', P, cols[-1][1] + .13, cols[-1][1] + .77, max(float(gy.min()) - .3, base - .5), base + (nf - 1) * fh_ + .1, 0, .55, '#fffaf0', 'flr')
        for f in range(1, nf): ubox('cream', P, 0, L, base + f * fh_ - .12, base + f * fh_ + .4, 0, .4, '#fffaf0', 'ftb')
        for c0, c1 in cols: ubox('cream', P, c0 - .6, c0 - .3, base + (nf - 1) * fh_ + .4, zt - .6, .2, .9, '#fffaf0', 'flr')
        ubox('cream', P, -.9, L + .9, zt - .6, zt + .1, -.2, 1.7, '#f3ecdd')                                          # 깊은 처마
    def over(a, b, L, az): return dict(style='small', deco=None) if L < 12 else None
    top = facade(g, B, 5, 4., 'cream', 'grid', 'wind', over=over, deco=deco, g1=(.4, .6)); house(PG(K('ne', (1008, 566), (1034, 584), (1020, 604), (994, 586))), top, 3.5, 'cream'); hvac(g, top, 9)
    [bar((x, top + .9, z), (x, top + 8.5, z), .12, '#d9dcde', 'steel', 6) for x, z in (U(2240, 745), U(2255, 736), U(2270, 727))]
    for (x, z), c in zip((U(2240, 745), U(2255, 736), U(2270, 727)), ('#ffffff', '#ffffff', '#2d57ad')): both('paint', (x, top + 6.9, z), (x + 2.1, top + 6.9, z - .5), (x + 2.1, top + 8.3, z - .5), (x, top + 8.3, z), c)
    door(U(2250, 645), 122, 8., 3.4, None, (13., 6.), '#e9e2d3', 'cream')
    h = BD['본부관강당']; over = lambda a, b, L, az: dict(style='ribbon', glass='wing', sill=.4, head=1.2) if 20 < az % 180 < 50 and L > 20 else dict(style='none')
    top = facade(h, 39., 2, 6.2, 'cream', 'none', 'wing', over=over, roof='roofw'); hvac(h, top, 2); door(U(1640, 748), 122, 6., 3.2, None, (9., 3.))
def beobhak():
    def deco(P, L, base, nf, fh_, zt, rows, cols, gy, us): L > 9 and [ubox('beige', P, 0, L, base + f * fh_ + .55, base + f * fh_ + .9, 0, .16, '#ffffff', 'ft') for f in range(1, nf)]
    over = lambda a, b, L, az: dict(style='small') if L < 14 else None
    top = facade(BD['법학관'], 39., 6, 3.9, 'beige', 'ribbon', 'wing', over=over, deco=deco, roof='roofw'); g = BD['법학관']
    t = PG(W('2346,299 2416,375 2505,325 2435,250')); facade(t.intersection(g.buffer(.02)), top, 1, 4.6, 'beige', 'small', 'wing'); house(PG(W('2735,690 2798,760 2850,728 2790,660')), top, 3.6, 'beige')
    flat('solar', PG(W('2600,230 2640,265 2960,600 2920,565')).buffer(1.1), top + .5); hvac(g.difference(t.buffer(1)), top, 16, .8); door(U(2472, 440), 212, 6., 3.2, 39., (8., 3.5))
    h = BD['형설관']; top = facade(h, 37.2, 5, 3.6, 'sand', 'punch', 'wing', deco=None); garden(PG(W('3085,545 3190,650 3150,690 3060,600')).intersection(h.buffer(-1)), top); hvac(h, top, 3); door(U(3080, 748), 305, 4., 2.9, None, (6., 2.6))
def gyeongsang():
    g = BD['경상관']; top = facade(g, 34.7, 5, 3.8, 'sand', 'punch', 'wing', g1=(.6, .8), bay=4.4, ww=3.4); house(PG(W('1092,520 1150,585 1190,560 1130,495')), top, 3.6, 'bricko'); hvac(g, top, 7)
    p = U(742, 812); gcyl(*p, 52.6, 5.4, 22, '#ffffff', 'curtg'); cyl(*p, 52.6, 53.3, 5.9, 5.9, 22, '#d9cdbb', 'conc'); door(U(960, 838), 302, 5., 3., None, (7., 3.)); door(U(900, 618), 122, 5., 3., None, (7., 3.))
def gukje():
    g = BD['국제관']
    def deco(P, L, base, nf, fh_, zt, rows, cols, gy, us): ubox('sand', P, 0, L, zt - .45, zt + .05, 0, .3, '#fff6e8')
    top = facade(g, 34.6, 4, 3.8, 'sand', 'punch', 'win', deco=deco, g1=(.5, .7)); house(PG(W('1195,452 1240,500 1285,475 1240,427')), top, 3., 'sand'); hvac(g, top, 7); door(U(1550, 502), 302, 6., 3., None, (9., 3.)); door(U(1385, 322), 122, 5., 3., None, (7., 3.))
def concert():
    g = BD['콘서트홀']; C = shapely.geometry.polygon.orient(g, -1).exterior.coords[:-1]; T = 47.; c = c_(g)
    for a, b in zip(C, C[1:] + C[:1]):                         # 밖으로 기운 유리벽
        P, L = frame(a, b); gy = min(fh(*P(0, 0, -1.)[[0, 2]]), fh(*P(L, 0, -1.)[[0, 2]])); az = degrees(atan2(b[1] - a[1], b[0] - a[0])) % 180; front = 20 < az < 50; o = 1.9 if front else 0
        gwalls('sand', PG([tuple(P(u, 0, o_)[[0, 2]]) for u, o_ in ((0, -.12), (L, -.12), (L, .5), (0, .5))]), gy + .9); ubox('sand', P, 0, L, gy + .5, gy + .9, -.5, .12, '#ffffff', 't'); q = (P(0, gy + .9, 0), P(L, gy + .9, 0), P(L, T, -o), P(0, T, -o)); quad('curtw' if front else 'sand', *q, '#ffffff', ((0, 2), (L / 4.8, 2), (L / 4.8, 0), (0, 0)))
        if front:
            [bar(P(u, gy + .9, -.05), P(u, T, -o - .05), .22, '#eef1f1', 'steel') for u in np.linspace(0, L, round(L / 3) + 1)]; [bar(P(0, gy + .9 + (T - gy - .9) * k, -o * k - .05), P(L, gy + .9 + (T - gy - .9) * k, -o * k - .05), .16, '#eef1f1', 'steel') for k in (.25, .5, .75, 1)]
            [tri('curtw', *(t if s else t[::-1]), uv=((0, 0), (0, 2), (.4, 0))) for s, t in ((0, (P(0, gy + .9), P(0, T), P(0, T, -o))), (1, (P(L, gy + .9), P(L, T), P(L, T, -o))))]
    r = g.buffer(1.9, join_style=2); flat('space', r, T + 1.3); walls('steel', r, T, T + 1.3, '#dfe3e4'); flat('space', r, T, '#8a9298', False)
    f, y = door(U(1683, 121), 122, 6., 2.9, None, None, stick=False); box('steel', f, -7, 7, 0, 3.4, y + 3., y + 3.5, '#7b8087', 'nsewtb'); quad('csign', f(-5.2, 3.45, y + 3.02), f(-.8, 3.45, y + 3.02), f(-.8, 3.45, y + 3.48), f(-5.2, 3.45, y + 3.48), uv=((0, 1), (1, 1), (1, 0), (0, 0))); [box('granite', f, u - .5, u + .5, 2.4, 3.2, y - .3, y + 3., '#ffffff', 'nsew') for u in (-6, 6)]
def gyeongyeong():
    g = BD['경영관']; top = facade(g, 34.5, 5, 3.9, 'pink', 'punch', 'win', bay=4.6, ww=3.7, g1=(.6, .7), rv='#f2f2ee'); house(PG(W('1850,55 1935,140 1975,115 1890,30')), top, 4., 'pink'); hvac(g, top, 9); door(U(2230, 78), 302, 5., 3., None, (7., 3.)); door(U(2040, -92), 122, 5., 3., None, (7., 3.))
def gym():
    g = BD['체육관']; c = Point(c_(g)); B = 34.; H = 12.2; R = 24.6; an = [radians(22.5 + 45 * i + 8) for i in range(8)]; O = Polygon([(c.x + R * cos(t), c.y + R * sin(t)) for t in an])
    def deco(P, L, base, nf, fh_, zt, rows, cols, gy, us):
        for u in np.linspace(.4, L - .4, 4): ubox('white', P, u - .4, u + .4, base - 3, zt, 0, .9, '#ffffff', 'flr')
        ubox('white', P, 0, L, base + fh_ * 2 + .2, base + fh_ * 2 + 1., 0, .5)
    facade(O, B, 3, H / 3, 'white', 'ribbon', 'wing', deco=deco, over=lambda a, b, L, az: dict(mg=.6)); e = Polygon([(c.x + (R + 3.2) * cos(t), c.y + (R + 3.2) * sin(t)) for t in an]); C = list(shapely.geometry.polygon.orient(e, -1).exterior.coords); y0, y1 = B + H + .9, B + H + 6.6
    walls('white', e, y0 - 1.3, y0, '#ffffff'); flat('white', e, y0 - 1.3, '#cfccc5', False)
    cc = A(c.x, 0, c.y)
    for a, b in zip(C, C[1:]):
        a3, b3 = A(a[0], y0, a[1]), A(b[0], y0, b[1]); k = 3. / (R + 3.2); a4, b4 = a3 + (cc + A(0, y1, 0) - a3) * (1 - k), b3 + (cc + A(0, y1, 0) - b3) * (1 - k); L = dist(a, b); quad('blueroof', a3, b3, b4, a4, '#ffffff', ((0, 5), (L / 5, 5), (L / 10 + .3, 0), (L / 10 - .3, 0))); bar(a3, a4, .35, '#7cc0e8', 'steel')
    flat('blueroof', Point(c.x, c.y).buffer(3.1, 2), y1 - .35); cyl(c.x, c.y, y1 - .6, y1 + .8, 2.4, 2., 8, '#6bb6e4', 'steel'); door(U(3390, 290), -12, 6., 3., None, (9., 3.)); door(U(2835, 225), 190, 6., 3., None, (8., 3.))
# ── 서쪽: 공학관·산학협력관·도서관·글로벌센터 ──
def brick_deco(P, L, base, nf, fh_, zt, rows, cols, gy, us):
    for v0, v1 in rows:
        for c0, c1 in cols:
            if v0 > float(np.interp((c0 + c1) / 2, us, gy)) + .35: ubox('conc', P, c0 - .1, c1 + .1, v1, v1 + .28, 0, .1, '#f4f1ea', 'ftb'); ubox('conc', P, c0 - .1, c1 + .1, v0 - .2, v0, 0, .12, '#f4f1ea', 'ftb')
    ubox('conc', P, 0, L, zt - .35, zt + .03, 0, .14, '#f4f1ea', 'ftb')
def gonghak():
    g = BD['공학관']; over = lambda a, b, L, az: dict(style='small', bay=5) if L < 11 else None
    top = facade(g, 35.2, 5, 3.6, 'brick', 'punch', 'win', over=over, deco=brick_deco, bay=4.4, ww=3.5); solars(U(-1830, 760), -57, 1, 4, top, gz=11.); solars(U(-1780, 800), -57, 1, 4, top, gz=11.)
    garden(PG(W('-1560,1420 -1450,1545 -1290,1460 -1400,1335')), top); flat('asph', PG(W('-1300,960 -1060,1240 -960,1190 -1200,905')), top + .05); house(PG(W('-1560,1290 -1500,1355 -1440,1320 -1500,1255')), top, 4.2, 'brick'); hvac(g, top, 12); house(PG(W('-870,1270 -915,1215 -1000,1262 -955,1317')), top, 3.4, 'brick')
    door(U(-1310, 1120), 33, 6., 3., None, (8., 3.2)); door(U(-1550, 1315), 120, 5., 3., None, (7., 3.)) if 0 else None
def sanhak():
    g = BD['산학협력관']; top = facade(g, 35., 4, 3.8, 'white', 'ribbon', 'wing', deco=lambda P, L, b, n, f, zt, *k: [ubox('steel', P, 0, L, b + i * f - .1, b + i * f + .12, 0, .35, '#aab0b2', 'ftb') for i in range(1, n + 1)]); garden(g.buffer(-1.6).difference(PG(W('-1960,1120 -1900,1190 -1840,1150 -1900,1085')).buffer(1)), top); house(PG(W('-1960,1120 -1900,1190 -1840,1150 -1900,1085')).intersection(g), top, 3.4, 'white'); door(U(-1710, 1420), -40, 4., 2.9, None, (6., 2.6))
def library():
    g = BD['도서관']; B = 36.1; fr = U(-1640, 1840); GL = [U(-1700, 1805), U(-1590, 1868), U(-1830, 2075), U(-1905, 2020)]; gl = PG(GL); body = g.difference(gl.buffer(.05)); body = unary_union([v for v in geoms(body, 20)])
    over = lambda a, b, L, az: dict(style='none') if L < 3.5 else None
    top = facade(body, B, 4, 4.3, 'white', 'ribbon', 'wing', over=over, deco=lambda P, L, b, n, f, zt, *k: [ubox('paint', P, 0, L, b + i * f - .05, b + i * f + .05, 0, .06, '#c3c0b8', 'ft') for i in range(1, n)], roof='roofw', par=1.3, mg=1.2)
    a, b, c, d = [A(x, 0, z) for x, z in GL]; H0, H1 = top + 1.2, top + 6.8; up = lambda p, y: p + A(0, y, 0); m0, m1 = (a + b) / 2, (c + d) / 2       # 입구에서 안쪽으로 뻗은 뾰족 유리 지붕
    gy = B; L = np.linalg.norm(b - a); D = np.linalg.norm(m1 - m0)
    quad('curtg', up(a, gy), up(b, gy), up(b, H0), up(a, H0), '#ffffff', ((0, 3), (L / 6, 3), (L / 6, 0), (0, 0))); tri('curtg', up(a, H0), up(b, H0), up(m0, H1), uv=((0, 1), (L / 6, 1), (L / 12, 0))); tri('curtg', up(c, H0), up(d, H0), up(m1, H1), uv=((0, 1), (1, 1), (.5, 0)))
    quad('curtg', up(b, H0), up(c, H0), up(m1, H1), up(m0, H1), '#ffffff', ((0, 1.3), (D / 6, 1.3), (D / 6, 0), (0, 0))); quad('curtg', up(d, H0), up(a, H0), up(m0, H1), up(m1, H1), '#ffffff', ((0, 1.3), (D / 6, 1.3), (D / 6, 0), (0, 0))); [quad('white', up(p, top), up(q, top), up(q, H0), up(p, H0)) for p, q in ((b, c), (c, d), (d, a))]
    gwalls('white', gl.buffer(-.1, join_style=2), top)
    for k in np.linspace(0, 1, 9): p, q, r = a + (d - a) * k, b + (c - b) * k, m0 + (m1 - m0) * k; bar(up(p, H0), up(r, H1 + .05), .2, '#dfe8e4', 'steel'); bar(up(q, H0), up(r, H1 + .05), .2, '#dfe8e4', 'steel')
    for k in np.linspace(0, 1, 6): p = a + (b - a) * k; bar(up(p, gy), up(p, H0), .2, '#dfe8e4', 'steel')
    n = np.cross((b - a) / L, (0, 1, 0)); ang = degrees(atan2(n[2], n[0])); f, y = door((m0[0] + n[0] * .1, m0[2] + n[2] * .1), ang, 7., 3.2, B, None, stick=False); box('steel', f, -5.5, 5.5, 0, 4.2, y + 3.3, y + 3.6, '#8fb0a8', 'nsewtb'); quad('curtg', f(-5.5, 4.2, y + 3.6), f(5.5, 4.2, y + 3.6), f(5.5, 0, y + 5.), f(-5.5, 0, y + 5.)); [box('steel', f, u - .15, u + .15, 3.6, 3.9, y - .2, y + 3.3, '#c9d2ce', 'nsew') for u in (-5, 5)]
    house(PG(W('-1960,1985 -1905,1985 -1905,1935 -1960,1935')), top, 3.4, 'white'); p = U(-2120, 1935); [tri('curtg', *t) for t in [(A(p[0] + 4 * cos(x), top, p[1] + 4 * sin(x))[[0, 1, 2]], A(p[0] + 4 * cos(x - pi / 2), top, p[1] + 4 * sin(x - pi / 2)), A(p[0], top + 4, p[1])) for x in (0, pi / 2, pi, 3 * pi / 2)]]; hvac(body, top, 12)
def globalc(): g = BD['글로벌센터']; top = facade(g, 35.4, 4, 3.7, 'white', 'ribbon', 'win'); garden(PG(W('-2050,1735 -2030,1590 -1800,1605 -1800,1750')), top); house(PG(W('-1795,1640 -1700,1640 -1700,1600 -1795,1600')), top, 3.4, 'white'); door(U(-1655, 1690), 0, 4., 2.9, None, (6., 2.6))
# ── 남쪽: 예술관·미래관·종합복지관 ──
def yesul():
    g = BD['예술관'].buffer(.01); cr = [PG(W(s)) for s in ('1985,-395 2110,-470 2050,-540 1925,-465', '2210,-505 2330,-580 2230,-690 2110,-615', '2440,-640 2560,-715 2460,-825 2340,-750')]; g2 = g.difference(unary_union(cr[1:]))
    def deco(P, L, base, nf, fh_, zt, rows, cols, gy, us):
        ubox('salmon', P, 0, L, zt - .4, zt + .03, 0, .2, '#f3e6dd', 'ftb')
        if L > 8: [ubox('conc', P, c0 - .1, c1 + .1, v1, v1 + .22, 0, .22, '#f1ece4', 'ftb') for v0, v1 in rows for c0, c1 in cols if v0 > float(np.interp((c0 + c1) / 2, us, gy)) + .35]
    over = lambda a, b, L, az: dict(style='small') if L < 9 else None
    top = facade(g2, 32.6, 5, 3.7, 'salmon', 'punch', 'win', over=over, deco=deco, roof='roofw', bay=4.4, ww=3.1); [(flat('space', c.buffer(.3), top + .5), walls('steel', c.buffer(.3), top, top + .5, '#9aa1a4')) for c in cr[1:]]; house(cr[0], top, 1., 'conc'); house(PG(W('1775,-420 1830,-360 1880,-392 1825,-452')), top, 4.5, 'salmon'); hvac(g2, top, 14)
    door(U(2390, -520), 302, 6., 3., None, (9., 3.4)); door(U(1790, -500), 212, 5., 3., None, (8., 3.2))
def mirae():
    B, F_, N = 22.4, 4.15, 7
    def deco(P, L, base, nf, fh_, zt, rows, cols, gy, us): [ubox('beige', P, u - .22, u + .22, base - 1, zt, 0, .3, '#ffffff', 'flr') for u in (.22, L - .22)] if L > 6 else None
    def over(a, b, L, az):
        if 8 < L and 110 < az < 150 or 8 < L and 290 < az < 330: return dict(style='ribbon', wall='beige', glass='curtb', uw=5., sill=.35, head=.3, mg=L * .2, dep=.15)
        if L < 7: return dict(style='ribbon', wall='curtb', glass='curtb', uw=5, sill=.3, head=.3)
    for k, h in (('a', 0), ('b', 0), ('c', 0), ('d', -1)):
        top = facade(MR[k], B, N + h, F_, 'beige', 'punch', 'winb', over=over, deco=deco, bay=3.9, ww=2.8, uw=3.); hvac(MR[k], top, 6)
    for p, s in ((U(1190, -560), 1.), (U(1120, -640), 1.)): q = Point(*p).buffer(4.5, 1); house(q, B + N * F_, 2.2, 'metal')
    facade(MR['e'], B, 5, F_, 'white', 'ribbon', 'win', roof='roofw'); facade(MR['f'], B, 4, F_, 'beige', 'none', roof='grassr' if 'grassr' in TEX else 'grass')
    y = B + 3.4 * F_; gwalls('curtw', MRG, y); flat('space', MRG, y + .1); walls('steel', MRG, y - .2, y + .15, '#dfe3e4')             # 유리 로비
    for c in MRC: facade(c, B, 2, 4.6, 'white', 'none', over=lambda a, b, L, az: dict(style='ribbon', glass='curtb', sill=.5, head=.6, uw=5) if 20 < az < 50 or 200 < az < 230 else None, roof='roofw'); flat('conc', c.buffer(-1.5), B + 9.3, '#f5f4f0')
    f = Fr(*U(1085, -905), radians(28)); gy = fh(*U(1085, -915))                                                       # 길가 벽돌 옹벽과 지하주차장 들머리
    a, b = U(860, -800), U(1560, -1135); P, L = frame(b, a) if False else frame(a, b); gs = lambda u: fh(*P(u, 0, -1.2)[[0, 2]])
    U0, U1 = 12., 27.; yy = 26.6
    for u0, u1 in ((0, U0), (U1, L)): gwalls('bricko', PG([tuple(P(u, 0, o_)[[0, 2]]) for u, o_ in ((u0, 0), (u1, 0), (u1, .6), (u0, .6))]), yy); ubox('bricko', P, u0, u1, yy - .5, yy, -.6, 0, '#ffffff', 't')
    yd = gs((U0 + U1) / 2); ubox('granite', P, U0, U1, yd + 3.3, yy + .3, -6, .5, '#ffffff', 'flrtb'); [ubox('granite', P, u, u + .8, yd - 1, yd + 3.3, -6, .5, '#ffffff', 'flr') for u in (U0, U1 - .8)]; quad('paint', P(U0, yd - 1, 5.9), P(U1, yd - 1, 5.9), P(U1, yd + 3.3, 5.9), P(U0, yd + 3.3, 5.9), '#15181a'); quad('gsign', P(U0 + 3.2, yd + 3.55, -.53), P(U1 - 3.2, yd + 3.55, -.53), P(U1 - 3.2, yd + 4.85, -.53), P(U0 + 3.2, yd + 4.85, -.53), uv=((0, 1), (1, 1), (1, 0), (0, 0)))
    quad('asph', P(U0, yd - .05, -.6), P(U1, yd - .05, -.6), P(U1, yd - .3, 5.9), P(U0, yd - .3, 5.9)); door(U(1085, -445), 305, 6., 3., 31.4, (9., 3.4))
def welfare():
    Y = 31.2; PY = 33.2; ed = WELED; L_ = LineString(ed)               # 정릉로 쪽 짙은 화강석 벽
    S0 = PADS['welf'][0]
    for a, b in zip(ed, ed[1:]):
        P, L = frame(a, b); gy = lambda u: nat(*P(u, 0, -1.2)[[0, 2]]); k = max(2, round(L / 5)); y0 = min(gy(0), gy(L)) - 2.; P, L = opens('granite', a, b, y0, PY, [((i + .5) * L / k - .9, (i + .5) * L / k + .9) for i in range(k)], [(28.9, 30.3)], .3, 'wind', '#3f4246', gf=gy); flat('granite', band([a, b], 0, -.8), PY); walls('granite', band([a, b], -.1, -.8), Y - .2, PY - .01)
        for u in np.arange(.8, L - .5, 1.6): p = P(u, 0, .5 + .8); bush(p[0], p[2], .75, y=Y + .9)
    for a, b, h in ((ed[0], U(-98, 45), 33.2), (ed[-1], U(700, -640), 33.2)): P, L = frame(b, a) if a is ed[0] else frame(a, b); gy = min(fh(*P(0, 0, -1.2)[[0, 2]]), fh(*P(L, 0, -1.2)[[0, 2]])); gwalls('granite', PG([tuple(P(u, 0, o_)[[0, 2]]) for u, o_ in ((0, 0), (L, 0), (L, .8), (0, .8))]), h); ubox('granite', P, 0, L, h - .5, h, -.8, 0, '#ffffff', 't')
    TOP = Y + 3 * 4.1
    def deco(P, L, base, nf, fh_, zt, rows, cols, gy, us): ubox('conc', P, 0, L, zt - .5, zt + .02, 0, .12, '#f6f5f1', 'ftb')
    for k in 'ab':
        over = lambda a, b, L, az: dict(style='ribbon', wall='curtw', glass='curtw', uw=4.8, sill=.3, head=.3, mg=.3, dep=.1)
        facade(WF[k], Y, 3, 4.1, 'curtw', 'ribbon', 'curtw', over=over, deco=deco, roof='roof', par=1.1); hvac(WF[k], TOP, 4); walls('conc', WF[k].buffer(-.45, join_style=2), Y + .04, Y + 3.)      # 안쪽 벽(걷기 막음)
    drum = WF['c']; c = c_(drum); gcyl(*c, TOP + .4, 7.6, 28, '#ffffff', 'curtg', cap=False); cyl(*c, TOP + .4, TOP + 1., 7.9, 7.9, 28, '#dfe6e6', 'steel'); flat('curtg', drum, TOP + 1.05)
    # 길 쪽 끝마다 튀어나온 유리 상자 + 남색 현수막
    q = m_((200, 524), (262, 578)), m_((300, 606), (236, 552)), m_((366, 650), (412, 676)), m_((452, 712), (492, 738))
    i = 0
    for k in 'ab':
        C = shapely.geometry.polygon.orient(WF[k], -1).exterior.coords[:-1]
        for a, b in zip(C, C[1:] + C[:1]):
            P, L = frame(a, b); n = P(0, 0, -1) - P(0, 0); m = P(L / 2, 0)
            if 8 < L < 15 and n[2] > .7 and L_.distance(Point(m[0], m[2])) < 13:
                y0, y1 = PY + .25, TOP + 1.1; o = 2.6; quad('curtw', P(0, y0, 0), P(0, y0, -o * .5), P(0, y1, -o), P(0, y1, 0), uv=((0, 2), (.3, 2), (.5, 0), (0, 0))); quad('curtw', P(L, y0, -o * .5), P(L, y0, 0), P(L, y1, 0), P(L, y1, -o), uv=((0, 2), (.3, 2), (.5, 0), (0, 0))); quad('conc', P(0, y1, -o), P(L, y1, -o), P(L, y1, 0), P(0, y1, 0)); quad('conc', P(0, y0, 0), P(L, y0, 0), P(L, y0, -o * .5), P(0, y0, -o * .5), '#8b8f92')
                quad(('ban1', 'ban2')[i % 2], P(0, y0, -o * .5 - .02), P(L, y0, -o * .5 - .02), P(L, y1, -o - .02), P(0, y1, -o - .02), uv=((0, 1), (1, 1), (1, 0), (0, 0))); i += 1
    print('현수막', i); door(U(90, 2), 302, 5., 3., Y, (7., 3.)); door(U(560, -285), 302, 5., 3., Y, (7., 3.))
# ── 동쪽: 과학관·생활관·영빈관·평생교육실기관 ──
def science():
    g = BD['과학관']; over = lambda a, b, L, az: dict(style='small', bay=6) if L < 12 else None
    top = facade(g, 34.6, 5, 3.6, 'brickd', 'punch', 'wing', over=over, deco=brick_deco, bay=4.2, ww=3.3); hvac(g, top, 12); house(PG(W('3900,850 3960,900 4010,860 3950,810')), top, 3.4, 'brickd'); p = U(3830, 772); f, y = door(p, 120, 7., 3.1, 35.2, (11., 5.), '#ffffff', 'brickd')
    for i in range(7): box('step', f, -4.5, 4.5, 2.5 + i * .4, 2.9 + i * .4, y - 2.2, y - .16 * i - .1, '#ffffff', 'sewt')
    box('step', f, -4.5, 4.5, 0, 2.5, y - 1.5, y, '#ffffff', 'sewt')
def dorms():
    g = BD['생활관']; over = lambda a, b, L, az: dict(style='small', bay=4) if L < 10 else None
    top = facade(g, 29.2, 4, 3.2, 'salmon', 'punch', 'win', over=over, deco=brick_deco, bay=3.6, ww=2.); hvac(g, top, 9); door(U(3000, -310), 212, 4., 2.8, None, (6., 2.6)); door(U(3210, -875), 30, 4., 2.8, None, (6., 2.6)) if 0 else None
    g = BD['생활관C']; top = facade(g, 32.4, 3, 3.2, 'cream', 'small', 'win'); hvac(g, top, 2); g = BD['영빈관']; top = facade(g, 32.9, 2, 3.5, 'white', 'punch', 'win'); hvac(g, top, 2); door(U(3160, -228), 212, 3., 2.7, None, (5., 2.4))
    g = BD['생활관D']; top = facade(g, 33.3, 4, 3.3, 'curtg', 'ribbon', 'wing', deco=lambda P, L, b, n, f, zt, *k: [ubox('conc', P, 0, L, b + i * f - .15, b + i * f + .2, 0, .3, '#eceae5', 'ftb') for i in range(1, n + 1)], sill=.2, head=.2, mg=.2); hvac(g, top, 5, .7)
def pyeong(): g = BD['평생교육']; top = facade(g, 23.6, 3, 3.7, 'white', 'punch', 'win', roof='roofw'); house(PG(W('2630,-1330 2660,-1290 2700,-1305 2675,-1345')), top, 3., 'white'); hvac(g, top, 4); door(U(2670, -1292), 290, 4., 2.9, None, (6., 2.6))
SETS = dict(north=[bukak, johyeong, bonbu, beobhak], mid=[gyeongsang, gukje, concert, gyeongyeong, gym], west=[gonghak, sanhak, library, globalc], south=[yesul, mirae, welfare], east=[science, dorms, pyeong])
if __name__ == '__main__':
    O = sys.argv[1]
    for k, fs in SETS.items():
        if len(sys.argv) > 2 and k not in sys.argv[2].split(','): continue
        kit.rq.seed(7); [f() for f in fs]; save(f'{O}/{k}.glb', k)

# 단지 땅·상가·시설. 좌표는 px.py, 높이는 ground.py
_q = random.Random(7); VR = lambda x, y, h: (X(D(x, y)[0]), h, Z(D(x, y)[1])); G0 = lambda x, y: Y(hp(gha, x, y)); YP = lambda p: YG(*p)
U = np.array((cos(radians(27.5)), sin(radians(27.5)))); V = np.array((-U[1], U[0]))      # 단지 축(px): U 동남쪽, V 남서쪽
PART[0] = '단지'; ground()
PV = unary_union([r[1] for r in REG if r[0] != 'free']); HARD = unary_union([PV, FPU.buffer(1)])
# ── 차선·주차칸·차 ──
def strip(a, b, w, col, dy=.05, m='paint'):              # 바닥 줄(px 두 점, 폭 m)
    a, b = np.array(D(*a)), np.array(D(*b)); l = np.hypot(*(b - a)); n = max(1, round(l / 5)); u = (b - a) / l; v = np.array((-u[1], u[0])) * w * S / 2
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
        if not SITE.contains(Point((p + q) / 2)): continue
        Q = [p - v, q - v, q + v, p + v]; P = [(X(c[0]), YG(*c) + dy, Z(c[1])) for c in Q]; quad(m, *P[::-1], None, col)
CAR_N = 0
def stalls(p, n, u, v, w=21, d=43, fill=.55, col='#e9eaea'):      # p에서 u 방향으로 n칸, 칸 깊이는 v 쪽
    global CAR_N
    p, u, v = np.array(p, float), np.array(u), np.array(v); ok = [ASPH.buffer(.4).contains(Polygon(D_(*[p + u * w * (i + s) + v * d * t for s, t in ((.04, .06), (.96, .06), (.96, .96), (.04, .96))]))) for i in range(n)]
    for i in range(n + 1):
        if (i < n and ok[i]) or (i and ok[i - 1]): strip(p + u * w * i, p + u * w * i + v * d, .1, col)
    for i in range(n):
        if not ok[i]: continue
        strip(p + u * w * i, p + u * w * (i + 1), .1, col)
        if _q.random() < fill: c = p + u * w * (i + .5) + v * d * .5; a = atan2(v[1], v[0]); car(*D(*c), a + (pi if _q.random() < .4 else 0)); CAR_N += 1
for p, n, u, v in (((548, 934), 13, U, V), ((432, 1150), 11, U, V), ((302, 692), 6, U, V), ((140, 1088), 5, U, V), ((205, 1322), 4, U, V), ((322, 1384), 11, U, V), ((296, 1492), 9, U, V), ((747, 1620), 14, V, -U), ((708, 1812), 12, V, U), ((1050, 1036), 9, U, V), ((1022, 1106), 7, U, V), ((1210, 1900), 6, U, V),
                   ((702, 2312), 6, U, V), ((905, 2418), 10, U, V), ((1042, 2178), 7, U, V), ((1592, 2262), 6, V, -U), ((935, 280), 8, U, V), ((1032, 432), 6, U, V), ((1306, 2448), 5, V, -U), ((860, 1640), 7, U, V)): stalls(p, n, u, v)
def zebra(x, y, col, n=None):                            # 가장 가까운 안길을 가로지르는 횡단 줄무늬
    p = Point(D(x, y)); k = min(LN, key=lambda k: LN[k][0].distance(p)); l, w = LN[k][0], LN[k][1]; s = min(l.project(p), l.length - 1.5); c, e = [np.array(l.interpolate(s + t).coords[0]) for t in (0, 1)]; t = (e - c) / np.hypot(*(e - c)); nn = np.array((-t[1], t[0])); m = max(3, int(w / 1.55)); L = 2.6 * S
    for i in range(m):
        o = (i - (m - 1) / 2) * w / m; a, b = c + nn * o - t * L / 2, c + nn * o + t * L / 2; strip(P_(*a), P_(*b), .5, col)
for x, y, c in ((725, 1385, '#eceded'), (682, 1452, '#d9a93c'), (610, 1555, '#d9a93c'), (935, 1365, '#d9a93c'), (1190, 1452, '#d9a93c'), (1420, 1515, '#eceded'), (1250, 1620, '#eceded'), (1075, 1960, '#d9a93c'), (1000, 2100, '#eceded'), (395, 1670, '#eceded'), (275, 1615, '#d9a93c'), (1330, 590, '#eceded'), (1290, 2370, '#d9a93c')): zebra(x, y, c)
for k, (l, w, *_ ) in LN.items():                        # 가운데 노란 점선(넓은 길만)
    if w < 11 or k in ('101동앞길',): continue
    for s in np.arange(6, l.length - 6, 9): a, b = l.interpolate(s), l.interpolate(s + 4.5); strip(P_(a.x, a.y), P_(b.x, b.y), .12, '#d9a93c')
# 길 가장자리 경계석: 현관 길·문 앞에서는 끊는다
_op = unary_union([r[1].buffer(.6) for r in REG if r[0] in ('path', 'stair', 'gate', 'shopf')])
for g in geoms(ASPH.difference(FPU.buffer(1))):
    for ring_ in [g.exterior, *g.interiors]:
        l = LineString(ring_.coords); n = int(l.length / 4); P = [l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]
        for a, b in zip(P, P[1:]):
            m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
            if _op.contains(m) or SITE.exterior.distance(m) < 1.2 or not SITE.contains(m): continue
            bar('paint', (X(a[0]), Y(hp(drive, *P_(*a))) + .04, Z(a[1])), (X(b[0]), Y(hp(drive, *P_(*b))) + .04, Z(b[1])), .17, '#c9c8c2')
# ── 난간·담·울타리 ──
def edge_runs(off, ok, st=3.0):                          # 부지 둘레 안쪽 off(raw) 선 가운데 ok(px)인 토막
    L = LineString(max(geoms(SITE.buffer(-off)), key=lambda q: q.area).exterior.coords); n = int(L.length / st); R, c = [], []
    for i in range(n + 1):
        p = L.interpolate(i / n, normalized=True).coords[0]
        if ok(*P_(*p)) and not _op.buffer(1).contains(Point(p)) and not ASPH.buffer(.5).contains(Point(p)): c.append(p)
        else: len(c) > 1 and R.append(c); c = []
    len(c) > 1 and R.append(c); return R
RB2 = unary_union([l.buffer(h + s + 2) for l, h, s, *_ in ROADS]); atroad = lambda x, y: RB2.contains(Point(D(x, y)))
for c in edge_runs(.7, lambda x, y: atroad(x, y) and y < 2400): fence(c, 'bfence', 1.05, '#33383a', None, .07, 2)
for c in edge_runs(1.0, lambda x, y: not atroad(x, y)): fence(c, 'gfence' if 'gfence' in TX else 'wire', 1.5, '#4f6f58', None, .06, 2)
for c in edge_runs(3.4, lambda x, y: atroad(x, y) and y < 2300, 3.6):      # 길가 산울타리
    for p in c[::1]: not HARD.buffer(.8).contains(Point(p)) and bush(*p, .75, _q.choice(['#5f8a3c', '#4f7a38', '#6d9a43']))
def rail(pts, h=1.05, m='bfence', col='#3a3f41'): l = L_(*pts); P = along(l, 3.0); fence(P, m, h, col, None, .07, 2)
# 마당보다 높은 단 끝 난간(옹벽 위)
for q in ([(842, 1965), (700, 1985), (655, 2040)], [(595, 2120), (480, 2085)], [(1195, 1480), (1040, 1402), (880, 1330)]):
    rail(q)
# 배드민턴장·풋살장 철망
def mesh(q, h, m='wire', col='#5a6a5c'):
    l = LineString(D_(*q, q[0])); P = along(l, 4.5); H_ = [float(np.mean(ys(P)))] * len(P); fence(P, m, h, col, H_, .1, 1)
mesh([(452, 402), (560, 458), (440, 700), (327, 642)], 3.4); mesh([(600, 497), (725, 556), (680, 655), (548, 615)], 2.6)
def box_line(c, u, a, b, col='#e8ece6'): c, u = np.array(c, float), np.array(u); v = np.array((-u[1], u[0])); Q = [c + u * s * a + v * t * b for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [strip(Q[i], Q[(i + 1) % 4], .07, col) for i in range(4)]; return u, v
for c in ((478, 497), (412, 625)):                       # 배드민턴 코트 둘
    u, v = box_line(c, V, 46, 22); strip(np.array(c) - v * 22, np.array(c) + v * 22, .07, '#e8ece6'); [bar('paint', VR(*(np.array(c) + v * 23 * s), G0(*c)), VR(*(np.array(c) + v * 23 * s), G0(*c) + 1.55), .07, '#3a3f41') for s in (-1, 1)]; A = [VR(*(np.array(c) + v * 23 * s), G0(*c) + t) for s, t in ((-1, .8), (1, .8), (1, 1.55), (-1, 1.55))]; quad('wire', *A)
box_line((640, 578), U, 48, 36); strip((640 + V[0] * 36, 578 + V[1] * 36), (640 - V[0] * 36, 578 - V[1] * 36), .07, '#e8ece6')
# ── 놀이터·쉼터 ──
slide(*D(760, 632), -.5); swing(*D(800, 675), .6); slide(*D(880, 1150), 1.1, '#2f8f7c', '#e08a2a', '#4f9ac8'); swing(*D(905, 1178), .2); slide(*D(842, 2435), -.3, '#e0b02a', '#3a7ab0', '#d8433a')
def bench(x, y, a=0): f = Fr(*D(x, y), a); g = G0(x, y); box3('wood', f, -.9, .9, -.22, .22, g + .4, g + .47, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .2, g, g + .42, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def pav(x, y, r=2.4, n=6, col='#6e4436', h=2.5):
    c = D(x, y); cx, cz = X(c[0]), Z(c[1]); g = YG(*c); P = [(cx + r * cos(i * 2 * pi / n), cz + r * sin(i * 2 * pi / n)) for i in range(n)]; [cyl('paint', *p, g - .2, g + h, .1, n=6, col='#7a5a40') for p in P]; Q = [(cx + (p[0] - cx) * 1.3, g + h - .1, cz + (p[1] - cz) * 1.3) for p in P]
    for i in range(n): a, b_ = Q[i], Q[(i + 1) % n]; tri('paint', b_, a, (cx, g + h + 1.3, cz), ((0, 0),) * 3, col); tri('paint', a, b_, (cx, g + h - .1, cz), ((0, 0),) * 3, '#5a4434')
    f = Fr(*c, .3); box3('wood', f, -r * .7, r * .7, -r * .7, r * .7, g + .3, g + .42, None, 'nsewt')
pav(870, 245, 2.6, 4); pav(1500, 590, 2.8, 4); pav(790, 485, 2.4, 6); pav(1452, 1190, 2.2, 4); pav(915, 1800, 2.6, 6, '#c9973a'); pav(455, 750, 2.6, 4, '#5f7a72')
[bench(x, y, a) for x, y, a in ((1120, 700, -.5), (1180, 770, -.5), (1260, 730, -.5), (1300, 800, -.5), (700, 700, .6), (845, 668, .6), (845, 1800, 0), (930, 1860, .4), (880, 1110, -.5), (800, 2420, -.5))]
p = D(840, 1745); cx, cz = X(p[0]), Z(p[1]); g = G0(840, 1750); cyl('gran', cx, cz, g - .2, g + .5, 2.2, n=16); cyl('paint', cx, cz, g + .5, g + .8, 1.5, .9, 12, '#e0b04a'); cyl('paint', cx, cz, g + .8, g + 2.0, .35, .2, 8, '#d9a441')      # 마당 가운데 조형물
[lamp(*D(x, y)) for x, y in ((520, 905), (850, 1085), (660, 1320), (905, 1235), (1130, 1390), (1470, 1580), (1330, 1480), (560, 1535), (360, 1605), (130, 1480), (770, 1570), (560, 1900), (800, 1890), (1190, 1800), (1090, 2010), (900, 2130), (1120, 2340), (1330, 2330), (1500, 2420), (1700, 2200), (1230, 560), (1030, 470), (1400, 720), (880, 410), (700, 590), (1190, 830), (330, 745), (215, 1030))]
# ── 지하주차장 경사로 지붕(초록 유리) ──
def barrel(c, u, l, w, h=2.6, wall_=.9):
    c, u = np.array(c, float), np.array(u); v = np.array((-u[1], u[0])); g = min(G0(*(c + u * l * s + v * w * t)) for s in (-1, 1) for t in (-1, 1)); n = 7; m = max(3, round(2 * l * KP / S / 2.4))
    at = lambda s, t, y: VR(*(c + u * l * s + v * w * t), y); arc = [(-cos(pi * i / n), wall_ + (h - wall_) * sin(pi * i / n)) for i in range(n + 1)]
    for t in (-1, 1): A = [at(-1, t, g - .5), at(1, t, g - .5), at(1, t, g + wall_), at(-1, t, g + wall_)]; quad('conc', *A); quad('conc', *A[::-1])
    for (t0, y0), (t1, y1_) in zip(arc, arc[1:]): A = [at(-1, t0, g + y0), at(1, t0, g + y0), at(1, t1, g + y1_), at(-1, t1, g + y1_)]; quad('grglass', *A); quad('grglass', *A[::-1])
    for i in range(m + 1):
        s = -1 + 2 * i / m; [bar('paint', at(s, t0, g + y0 + .03), at(s, t1, g + y1_ + .03), .1, '#dfe5e2') for (t0, y0), (t1, y1_) in zip(arc, arc[1:])]
    for s, k in ((-1, 0), (1, 1)):                       # 한쪽은 막힌 벽, 한쪽은 내려가는 입구
        P0 = at(s, 0, g - .3); _f = [(-1, -.5), *arc, (1, -.5)]; n_ = len(_f) - 1; [tri('garaged' if k else 'conc', *(q if f_ else q[::-1]), ((0, 0), (1, 0), (.5, 1))) for f_ in (0, 1) for q in [[P0, at(s, _f[i + 1][0], g + _f[i + 1][1]), at(s, _f[i][0], g + _f[i][1])] for i in range(n_)]]
    return g
barrel((645, 1128), U, 92, 42, 2.9); barrel((1095, 1235), U, 62, 30, 2.5); barrel((885, 470), np.array((.5, -.866)), 62, 26, 2.5)
# ── 켜쌓은 돌벽 대문: 서쪽 정문 문패, 동쪽 후문 돋을새김 벽 ──
def slab_(a, b, h0, h1, m, th=.5, yy=None):
    w = Wall(D(*a), D(*b)); g = min(G0(*a), G0(*b)) - .4 if yy is None else yy
    for q, s in ((w, 1), (Wall(D(*b), D(*a)), -1)): quad(m, q.P(0, th / 2, g), q.P(q.L, th / 2, g), q.P(q.L, th / 2, g + (h1 if s > 0 else h0) + .4), q.P(0, th / 2, g + (h0 if s > 0 else h1) + .4), ((0, 1), (q.L / TX[m][1][0], 1), (q.L / TX[m][1][0], 1 - h1 / TX[m][1][1]), (0, 1 - h0 / TX[m][1][1])))
    quad('paint', w.P(0, th / 2, g + h0 + .4), w.P(w.L, th / 2, g + h1 + .4), w.P(w.L, -th / 2, g + h1 + .4), w.P(0, -th / 2, g + h0 + .4), None, '#e6dcc8'); [q.rt(m, q.L, -th / 2, th / 2, g, g + (h1 if s > 0 else h0) + .4) for q, s in ((w, 1), (Wall(D(*b), D(*a)), -1))]; return w, g + .4
def front_to(w, pt): return w if w.n @ (np.array((X(D(*pt)[0]), Z(D(*pt)[1]))) - w.a) > 0 else None
w, g = slab_((1120, 1478), (1290, 1590), 2.2, 1.6, 'relief'); 
q = front_to(w, (1250, 1480)) or Wall(D(1290, 1590), D(1120, 1478)); lab(q, 'gname', q.L * .5, g + .35, 1.15, .29)
w, g = slab_((70, 1560), (-30, 1508), 1.9, 2.1, 'relief'); q = front_to(w, (0, 1440)) or Wall(D(-30, 1508), D(70, 1560)); lab(q, 'gname', q.L * .5, g + .45, 1.1, .29)
def guard(x, y, a=.48):                                  # 경비실
    f = Fr(*D(x, y), -a); g = G0(x, y); box3('btile', f, -1.5, 1.5, -1.1, 1.1, g - .3, g + 1.0, None, 'nsew'); box3('paint', f, -1.45, 1.45, -1.05, 1.05, g + 1.0, g + 2.3, '#3f565c', 'nsew'); [box3('paint', f, s * 1.42 - .1, s * 1.42 + .1, t * 1.02 - .1, t * 1.02 + .1, g + 1.0, g + 2.3, '#e9e6df', 'nsew') for s in (-1, 1) for t in (-1, 1)]; box3('paint', f, -1.9, 1.9, -1.5, 1.5, g + 2.3, g + 2.55, '#8a4a38', 'nsewtb')
def island(a, b, w=7):                                   # 가운데 화단 섬
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])); Q = [a + v * w, b + v * w, b - v * w, a - v * w]; P = [(X(D(*p)[0]), G0(*p), Z(D(*p)[1])) for p in Q]; C_ = [(p[0], p[1] + .28, p[2]) for p in P]
    for i in range(4): j = (i + 1) % 4; quad('paint', P[j], P[i], C_[i], C_[j], None, '#d8c24a'); quad('paint', P[i], P[j], C_[j], C_[i], None, '#d8c24a')
    quad('grass', *C_[::-1]); quad('grass', *C_); [bush(*D(*(a + (b - a) * t)), .55) for t in np.linspace(.1, .9, max(2, int(np.hypot(*(b - a)) / 16)))]
island((20, 1470), (125, 1524)); island((215, 1580), (345, 1646)); island((1352, 1540), (1462, 1512)); guard(470, 1352); guard(1390, 1470, -.2); guard(1492, 632, .7)
for (x, y), d in (((30, 1448), V), ((1400, 1560), -V), ((1470, 790), np.array((.1, -1)))):      # 차단기
    f = Fr(*D(x, y), 0); g = G0(x, y); box3('paint', f, -.2, .2, -.2, .2, g, g + 1.05, '#e2b52c'); e = np.array((x, y)) + np.array(d) * 30; bar('paint', f(0, 0, g + .95), VR(*e, g + 1.0), .09, '#e7e3da')
f = Fr(*D(152, 1438), -.48); g = G0(152, 1438); box3('dkst', f, -.75, .75, -.12, .12, g - .1, g + 2.5); w = Wall(D(152 - U[0] * 6, 1438 - U[1] * 6), D(152 + U[0] * 6, 1438 + U[1] * 6)); w = w if w.n @ np.array(V) > 0 else Wall(D(152 + U[0] * 6, 1438 + U[1] * 6), D(152 - U[0] * 6, 1438 - U[1] * 6)); lab(w, 'info', w.L / 2, g + .25, 2.1, .14)
# ── 서쪽 상가(옥상 운동장) ──
def shopfront(w, y, n, hh=2.7, skip=()):
    for i in range(n):
        a, b = w.L * (i + .06) / n, w.L * (i + .94) / n
        if i in skip: continue
        w.pic('w_st', a, b, .05, y + .15, y + hh, max(1, round((b - a) / 3.4))); w.box('paint', a - .05, b + .05, 0, .55, y + hh + .02, y + hh + .12, '#5d6266', 'frltb')
yw = Y(HW); H2 = 6.6; WS, _ = ring(MW)
for w in WS:
    w.face('btile', 0, w.L, 0, yw - 2.4, yw + H2 + .9); w.back('btile', 0, w.L, -.25, yw + H2, yw + H2 + .9); w.top('paint', 0, w.L, -.27, .05, yw + H2 + .9, '#d9d0bd'); w.box('paint', 0, w.L, 0, .06, yw + 3.35, yw + 3.55, '#9a8f7a', 'f')
    west, south = w.n[0] < -.6, w.n[1] > .6
    if west or south:
        n = max(2, round(w.L / 4.2)); shopfront(w, yw, n); [w.pic('w_st', w.L * (i + .12) / n, w.L * (i + .88) / n, .05, yw + 4.1, yw + 5.9, 1) for i in range(n) if not (south and .28 < (i + .5) / n < .72)]
        if west: PART[0] = '서쪽 상가'; w.box('paint', w.L * .1 - .05, w.L * .46 + .05, 0, .2, yw + 2.85, yw + 3.85, '#23407a', 'frltb'); lab(w, 'taek', w.L * .28, yw + 2.9, .9, .22); lab(w, 'angel', w.L * .72, yw + 2.95, .8, .1); PART[0] = '단지'
        if south: _sign0('saname', *[(lambda p: (p[0], p[2]))(w.P(w.L * t, .08, 0)) for t in (.32, .68)], yw + 3.6, yw + 3.6 + w.L * .36 * 200 / 620, 0)
    else: n = max(2, round(w.L / 5)); [w.pic('w_st', w.L * (i + .25) / n, w.L * (i + .75) / n, .05, yw + 4.2, yw + 5.6, 1) for i in range(n)]
flat_('courtv', MW, yw + H2); _in = MW.buffer(-.9, join_style=2); P = along(LineString(_in.exterior.coords), 4.5); fence(P, 'wire', 3.4, '#8a9490', [HW + H2 * S] * len(P), .1, 1); fence(P[::-1], 'wire', 3.4, None, [HW + H2 * S] * len(P))
# ── 동쪽 상가(GS25) ──
ye = Y(HE); ES, _ = ring(ME); H3 = 9.9
for w in ES:
    w.face('gtile', 0, w.L, 0, ye - 3.5, ye + H3 + .7); w.back('gtile', 0, w.L, -.25, ye + H3, ye + H3 + .7); w.box('paint', -.3, w.L + .3, -.3, .5, ye + H3 + .55, ye + H3 + .9, '#3a3634', 'frltbk'); north, east = w.n[1] < -.6, w.n[0] > .8; n = max(2, round(w.L / 3.8))
    for fl in (1, 2): [w.pic('w_st', w.L * (i + .14) / n, w.L * (i + .86) / n, .05, ye + 3.5 + (fl - 1) * 3.2 + .9, ye + 3.5 + (fl - 1) * 3.2 + 2.5, 1) for i in range(n)]
    if north or east:
        gy = max(ye, max(G0(*P_(*[(lambda p: (p[0] * S + OX, p[2] * S + OZ))(w.P(w.L * t, 1.5, 0)) for _ in (0,)][0])) for t in (.2, .8))) if east else ye
        if north or gy < ye + 1: shopfront(w, ye, n)
        PART[0] = '동쪽 상가'
        if north: w.box('paint', w.L * .06, w.L * .94, 0, .3, ye + 2.95, ye + 3.75, '#eef1f3', 'frltb'); lab(w, 'gs', w.L * .5, ye + 3.0, .7, .32); lab(w, 'easy', w.L * .5, ye + 7.1, .95, .12)
        else: lab(w, 'easy', w.L * .72, ye + 9.05, 1.0, .12); lab(w, 'gs', w.L * .2, ye + 3.0, .7, .12)
        PART[0] = '단지'
flat_('brroof', ME, ye + H3); f = Fr(*ME.centroid.coords[0], 0); box3('gtile', f, -2, 2, -2.6, 2.6, ye + H3, ye + H3 + 2.5); [box3('paint', f, -2.4 + i * 1.3, -1.5 + i * 1.3, 4, 4.6, ye + H3, ye + H3 + .9, '#dfe1e1') for i in range(4)]
# ── 관리사무소·북동쪽 시설·작은 지붕집 ──
def lodge(g_, y, h, roof, rh, wall_m='btile', name=None, face_=None):
    W_, P = ring(g_)
    for w in W_:
        w.face(wall_m, 0, w.L, 0, y - 1.6, y + h); n = max(1, round(w.L / 3.4)); [w.pic('w_st', w.L * (i + .16) / n, w.L * (i + .84) / n, .05, y + 1.0, y + 2.5, 1) for i in range(n)]
        if name and w.n @ np.array(face_) > .8: w.pic('door', w.L / 2 - .9, w.L / 2 + .9, .09, y + .05, y + 2.3, 1); w.box('paint', w.L / 2 - 1.3, w.L / 2 + 1.3, 0, 1.2, y + 2.55, y + 2.7, '#5a4a40', 'frltb'); v_ = btex.b.SIGNS[name]; bb = .6 * v_[0] / v_[1]; _sign0(name, *[(lambda p: (p[0], p[2]))(w.P(w.L / 2 + s * bb / 2, .1, 0)) for s in (-1, 1)], y + 2.75, y + 3.35, 0)
    hipr(roof, g_, y + h, rh, .7)
lodge(HALL.buffer(-.5), Y(YH), 3.5, 'slate', 2.6, 'btile', 'office', tuple(U)); lodge(KID.buffer(-.5), Y(YK), 3.3, 'slate', 2.3)
HX = G_((955, 2283), (1078, 2342), (1050, 2402), (930, 2342)); lodge(HX, Y(-2.6), 2.9, 'zinc', .9, 'gtile')
# 117동 옆 설비 데크(길가 콘크리트 지붕)
DK = G_((577, 214), (630, 237), (560, 386), (470, 365)); _h = Y(hp(gha, 540, 300)); [w.box('conc', 0, w.L, -.2, 0, _h - .2, _h + .7, None, 'frltk') for w in ring(DK.intersection(SITE.buffer(-1.5)))[0]]
# ── 입구 양옆: 게임이 비워 두는 보도 모퉁이를 보도블록으로 받친다(보도 윗면보다 조금 낮게) ──
for a, far, w in (((-1050.8, -683.7), (120, 1533), 19), ((-736.7, -670.3), (1530, 1494), 20), ((-749.0, -791.4), (1500, 750), 15)):
    g_ = unary_union([l.buffer(h + s) for l, h, s, *_ in ROADS]).difference(unary_union([l.buffer(h + .1) for l, h, *_ in ROADS])).difference(LineString([a, D(*far)]).buffer(w / 2 + .1)).difference(SITE.buffer(-.05)).intersection(Point(a).buffer(32)).intersection(SITE.buffer(15))
    for q in geoms(g_, .5): [flat_('paver', c, 0, None, lambda x, z: Y(float(outer(x, z)[0]) + .4)) for c in cells(q, 4)]
# ── 나무: 동 사이 잔디와 둘레 비탈. 시야를 가리지 않게 약 9m 간격 ──
NOT = unary_union([PV.buffer(1.2), FPU.buffer(3.2), ME.buffer(3), MW.buffer(3)]); TREE = []
def scatter(g, n, kinds, gap, s=(.8, 1.1), m=2.2):
    g = g.intersection(SITE.buffer(-m)).difference(NOT)
    if g.is_empty: return
    b = g.bounds; k = 0
    for _ in range(n * 80):
        p = (_q.uniform(b[0], b[2]), _q.uniform(b[1], b[3]))
        if k < n and g.contains(Point(p)) and all(dist(p, a) > gap for a in TREE): TREE.append(p); k += 1; tree(*p, _q.choice(kinds), _q.uniform(*s))
scatter(G_((-100, 1540), (100, 1620), (250, 1900), (480, 2120), (420, 2440), (700, 2480), (900, 2700), (1190, 2900), (700, 3000), (0, 2400)), 34, ('round', 'pine', 'round', 'maple'), 14)      # 응봉근린공원 쪽 비탈
scatter(G_((1380, 2560), (2100, 2300), (2000, 2100), (2200, 2700), (1300, 2950)), 22, ('round', 'pine', 'round'), 14); scatter(G_((1380, 1560), (1720, 1560), (1720, 2240), (1380, 2240)), 16, ('round', 'pine', 'maple'), 14)
scatter(G_((500, -60), (1500, -60), (1500, 260), (500, 260)), 12, ('pine', 'round', 'round'), 15, (.7, .95)); scatter(G_((1280, 560), (1600, 760), (1600, 1380), (1380, 1380), (1000, 760)), 14, ('round', 'pine', 'ginkgo'), 15, (.75, 1.0))
scatter(SITE, 62, ('round', 'pine', 'round', 'ginkgo', 'maple'), 15.5, (.7, .95))
print('나무', len(TREE), '차', CAR_N); out('danji', 'SindangSamsung')

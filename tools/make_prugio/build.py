# 신당푸르지오 일대 모델 — python3 build.py 출력폴더 → danji·mall·center·church·shops·signs .glb (공통 함수는 make_haengdang/build.py 앞부분을 쓴다)
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
_hd = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_haengdang/build.py'), encoding='utf8').read(); _st = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_haengdang/stores.py'), encoding='utf8').read()
_hd = _hd[:_hd.index("exec(open(os.path.join(HERE, 'landmarks.py')")].replace("exec(_g); exec(", "_g = _g.replace(\"'conc' if ea[i] - ha[i] > 1.2\", \"wmat(p) if ea[i] - ha[i] > 1.2\").replace(\"else 'conc', lo[0]\", \"else wmat(p), lo[0]\"); exec(_g); exec(", 1); exec(_hd); import ground as GR; _su, _sv, _pv = GR._su, GR._sv, GR._pv
def wmat(p):                                            # 옹벽 무늬: 텃밭 견치석, 상가 데크 앞 타일, 나머지 콘크리트
    x, y = P_(*p); return 'nstone' if 610 < x < 745 and 150 < y < 262 else 'dblock' if abs((np.array((x, y)) - (1082, 333)) @ _sv - 11) < 5 and -8 < (np.array((x, y)) - (1082, 333)) @ _su < SL + 14 else 'rough' if y < 330 and x < 610 else 'expc'
_q = random.Random(5); VR = lambda x, y, h: (X(D(x, y)[0]), h, Z(D(x, y)[1])); G0 = lambda x, y: Y(hp(gha, x, y))
NOT = unary_union([F_(k, 3) for k in RC] + [r[1] for r in REG if r[0] in ('stair', 'path', 'drive', 'garage', 'mall', 'deck', 'yard', 'play', 'gate', 'front', 'bridge', 'alley', 'shops', 'garden')] + [CHF.buffer(1.5), MCF.buffer(1.5)])
def scatter(g, n, kinds, gap, s=(.8, 1.1), m=1.6, avoid=True):
    g = g.intersection(SITE.buffer(-m)); g = g.difference(NOT.buffer(1.0)) if avoid else g; b = g.bounds; P = []
    for _ in range(n * 60):
        p = (_q.uniform(b[0], b[2]), _q.uniform(b[1], b[3]))
        if len(P) < n and g.contains(Point(p)) and all(dist(p, a) > gap for a in P): P.append(p); tree(*p, _q.choice(kinds), _q.uniform(*s))
def srail(L, col='#c4c8ca', h=1.0, r=.06, every=2.2, ys_=None):     # 난간(파이프 두 줄): px 점들, 바닥은 걷는 높이
    l = LineString(D_(*L)); n = max(1, round(l.length / S / every)); P = [l.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]; H = [YG(*p) if ys_ is None else Y(ys_(i / n)) for i, p in enumerate(P)]; V = [(X(p[0]), y, Z(p[1])) for p, y in zip(P, H)]
    for v in V: bar('paint', (v[0], v[1] - .1, v[2]), (v[0], v[1] + h, v[2]), r, col)
    for a, b_ in zip(V, V[1:]): [bar('paint', (a[0], a[1] + t, a[2]), (b_[0], b_[1] + t, b_[2]), r, col) for t in (h, h * .5)]
def edge_pts(g, off, ok, st=3.0):                       # 부지 둘레 안쪽 off(raw) 선 가운데 ok(px)인 토막들
    L = LineString(max(geoms(g.buffer(-off)), key=lambda q: q.area).exterior.coords); n = int(L.length / st); R, c = [], []
    for i in range(n + 1):
        p = L.interpolate(i * L.length / n).coords[0]
        if ok(*P_(*p)): c.append(p)
        else: len(c) > 1 and R.append(c); c = []
    len(c) > 1 and R.append(c); return R
def wallf(P, m, h, col=None, two=True):                 # 양쪽에서 보이는 담
    H = [float(outer(*p)[0]) + .3 for p in P]; fence(P, m, h, col, H); two and fence(P[::-1], m, h, None, H[::-1])
def portal(a, b_, y0, y1, o0, o1, h, dp, m='expc'):     # 지하주차장 입구: 앞벽 a→b(px, 바깥에서 왼→오른), 구멍 o0~o1(비율), 속 깊이 dp(m)
    w = Wall(D(*a), D(*b_)); L = w.L; s0, s1 = L * o0, L * o1; w.face(m, 0, s0, 0, y0 - .5, y1); w.face(m, s1, L, 0, y0 - .5, y1); w.face(m, s0, s1, 0, y0 + h, y1); w.lt(m, 0, -dp, 0, y0 - .5, y1); w.rt(m, L, -dp, 0, y0 - .5, y1); w.back(m, 0, L, -dp, y0 - .5, y1); w.top('grass', 0, L, -dp, 0, y1)
    w.rt('ypl', s0, -dp, 0, y0, y0 + h); w.lt('ypl', s1, -dp, 0, y0, y0 + h); w.bot('paint', s0, s1, -dp, 0, y0 + h, '#4a4d4c'); w.face('garaged', s0, s1, -dp + .1, y0, y0 + h); w.box('paint', -.1, L + .1, -.3, .12, y1, y1 + .25, '#c9c7c0', 'frltk'); return w
def bench(x, y, a=0): f = Fr(*D(x, y), a); g = YG(*D(x, y)); box3('wood', f, -.9, .9, -.22, .22, g + .4, g + .47, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .2, g, g + .42, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def pav(x, y, r=2.2, n=6, col='#9a4a34', h=2.5):
    c = D(x, y); cx, cz = X(c[0]), Z(c[1]); g = YG(*c); P = [(cx + r * cos(i * 2 * pi / n), cz + r * sin(i * 2 * pi / n)) for i in range(n)]; [cyl('paint', *p, g, g + h, .09, n=6, col='#7a5a40') for p in P]; Q = [(cx + (p[0] - cx) * 1.25, g + h - .1, cz + (p[1] - cz) * 1.25) for p in P]
    for i in range(n): a, b_ = Q[i], Q[(i + 1) % n]; tri('paint', b_, a, (cx, g + h + 1.3, cz), ((0, 0),) * 3, col); tri('paint', a, b_, (cx, g + h - .1, cz), ((0, 0),) * 3, '#6a4a34')
    f = Fr(*c, .3); box3('wood', f, -r * .7, r * .7, -r * .7, r * .7, g + .3, g + .42, None, 'nsewt')
def csign(k, c, r, a, wd, y0, h):                       # 둥근 벽 글씨: c(raw) 중심, a = 글씨 가운데 방향(화면 각)
    z = CELL[k]; m = 'sign' if len(z) == 4 else z[0]; u0, v0, u1, v1 = z[-4:]; n = 14; t = wd / r; A = [a + t / 2 - t * i / n for i in range(n + 1)]; P = [(X(c[0]) + r * cos(q), Z(c[1]) + r * sin(q)) for q in A]
    for i in range(n): p, q = P[i], P[i + 1]; a_, b_ = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; quad(m, (p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y0 + h, q[1]), (p[0], y0 + h, p[1]), ((a_, v1), (b_, v1), (b_, v0), (a_, v0)))
# ══ 단지와 땅 ══
PART[0] = '단지'; ground()
CH_E = [c for c in edge_pts(B_W, .55, lambda x, y: x < 800 and 505 < y < 968)]                       # 청구로 방음벽
for c in CH_E: wallf(c, 'swall', 3.5, '#4a4541')
for c in edge_pts(B_W, .55, lambda x, y: x < 790 and 285 < y < 505 and not 458 < y < 480): wallf(c, 'wleaf', 1.2, None, False); [bush(*(np.array(p) + (2.2, 0)), .8, '#5f8a3c') for p in c[::1]]
on36 = lambda x, y: x > 830 and y > 545 and not (650 < y < 692 and 1040 < x < 1130) and not (772 < y < 808) and not 874 < y < 900
for c in edge_pts(B_W, .5, lambda x, y: on36(x, y) and y < 930): wallf(c, 'wleaf', 1.2, None, False)
for c in edge_pts(B_W, .5, lambda x, y: x > 812 and y >= 925): wallf(c, 'gpanel', 2.6, '#8b8a84')
def curb(line, off, ok, m='bfence', st=3.0):            # 보도 끝(차도 쪽) 난간
    L = line.parallel_offset(abs(off), 'left' if off > 0 else 'right'); n = int(L.length / st); c = []
    for i in range(n + 2):
        p = L.interpolate(min(1, i / n), normalized=True).coords[0]
        if i <= n and ok(*P_(*p)): c.append(p); continue
        if len(c) > 1: fence(c, m, 1.0, '#2c2a29', [float(outer(*q)[0]) + .3 for q in c], .07, 2)
        c = []
_sg = lambda line, pt: 1 if line.parallel_offset(5, 'left').distance(Point(D(*pt))) < line.parallel_offset(5, 'right').distance(Point(D(*pt))) else -1
s36, sC = _sg(R36L, (1015, 565)), _sg(R_C.line, (1015, 565))
curb(R36L, s36 * 6.1, lambda x, y: y > 560 and x > 845 and not 650 < y < 695 and not 768 < y < 812 and not 868 < y < 905)
curb(R_C.line, sC * 11.7, lambda x, y: x > 330 and y < 965 and not 455 < y < 485 and not (560 < x < 612 and y < 300) and not (375 < x < 402 and y < 300) and not 594 < y < 640)
curb(R_C.line, -sC * 11.7, lambda x, y: x > 330 and y < 960 and not 594 < y < 640 and not (375 < x < 402) and not (y > 880))
curb(R_L.line, _sg(R_L.line, (760, 100)) * 5.3, lambda x, y: 620 < x < 850, 'bfence')
# 게임이 보도를 비워 두는 갈림길 맞은편(서문길 앞·청구로 모퉁이·공원길 끝)을 보도블록으로 받친다
_car = unary_union([R36L.buffer(5.5), R_C.line.buffer(11), R_L.line.buffer(3.5, cap_style=2)] + [l.buffer(w - 3.4) for l, w in KEEP[2:]]); _sd = KEEP[2][0]; _jp = min((Point(_sd.coords[0]), Point(_sd.coords[-1])), key=lambda p: p.distance(R36L))
for g_ in geoms(unary_union([R36L.buffer(9.1).intersection(_jp.buffer(26)), R36L.buffer(9.1).union(R_C.line.buffer(19.6)).intersection(Point(KK).buffer(46))]).difference(_car).difference(SITE.buffer(-.1)).difference(OTH), .5):
    if g_.distance(B_W) < 1: [flat_('paver', c, 0, None, lambda x, z: Y(float(outer(x, z)[0]) + .43)) for c in cells(g_, 4)]
# 계단 난간: 청구로로 오르는 화강석 계단(가운데 두 줄 + 양옆), 옹벽 계단, 청구로 보행 입구, 정문 옆 계단
def stair_rails(a, b_, w, offs, h0, h1, col='#c4c8ca'):
    a, b_ = np.array(a, float), np.array(b_, float); u = (b_ - a) / np.hypot(*(b_ - a)); v = np.array((-u[1], u[0])) / KP; [srail([tuple(a + v * o), tuple(b_ + v * o)], col, .95, .06, 2.4, lambda t: h0 + (h1 - h0) * t) for o in offs]
stair_rails(SA, SB, 9.6, (-4.7, -.5, .5, 4.7), hS0, hS1); stair_rails(TA, TB, 4.6, (-2.2, 2.2), hT0, YPL, '#3a3c3e'); stair_rails((800, 470), (776, 470), 7, (-3.4, 0, 3.4), YPL, hW); stair_rails(STA, STB, 3.6, (-1.75, 1.75), -22.05, YPL, '#8a5f3a')
# 텃밭 '동화의뜰'
for i in range(5):
    for j in range(3): c = D(648 + i * 9 + j * -2, 186 + j * 15); f = Fr(*c, .5); g = YG(*c); GD.buffer(-2.5).contains(Point(c)) and (box3('wood', f, -1.3, 1.3, -.7, .7, g - .3, g + .3, None, 'nsew'), box3('paint', f, -1.2, 1.2, -.6, .6, g, g + .27, '#6a5038', 't'), [blob(*(lambda p: (p[0], g + .45, p[2]))(f(q, 0, 0)), .4, .3, .45, _q.choice(['#6d9a43', '#8db352', '#4f7a38'])) for q in (-.8, 0, .8)])
_c = list(GD.exterior.coords); [fence([_c[i], _c[i + 1]], 'wire', 1.4, '#5a5d5e') for i in range(len(_c) - 1) if Point(np.mean(_c[i:i + 2], 0)).distance(R_L.line) < 34]
w = Wall(D(664, 173), D(686, 173)); w = w if w.n[1] < 0 else Wall(D(686, 173), D(664, 173)); lab(w, 'garden', w.L / 2, G0(675, 178) + .3, .9, .15)
# P-1 주차장 입구(북향, 금색 글자), P-2 정문 주차장, 원통 돌벽
w = portal((897, 216), (851, 216), Y(YP1), Y(-19.8), .13, .87, 2.7, 5.2); tx_(w, 'pru', w.L * .5, Y(YP1) + 4.2, .62); w.box('paint', w.L * .13, w.L * .87, 0, .25, Y(YP1) + 2.7, Y(YP1) + 3.7, '#5f6265', 'frltb'); band(w, 'w_grid', w.L * .17, w.L * .83, Y(YP1) + 2.8, Y(YP1) + 3.6, .27)
_a, _b = P2a - (P2b - P2a) / np.hypot(*(P2b - P2a)) * 2, P2b + (P2b - P2a) / np.hypot(*(P2b - P2a)) * 2; w = Wall(D(*_a), D(*_b)); w = portal(tuple(_a), tuple(_b), Y(YP2), Y(YPL) + .05, .1, .9, 2.8, 5.4) if w.n @ _pv > 0 else portal(tuple(_b), tuple(_a), Y(YP2), Y(YPL) + .05, .1, .9, 2.8, 5.4)
w.box('paint', w.L * .1, w.L * .9, 0, .2, Y(YP2) + 2.8, Y(YP2) + 3.4, '#26282b', 'frltb'); tx_(w, 'p2', w.L * .5, Y(YP2) + 2.86, .48, .24); tx_(w, 'pru', w.L * .5, Y(YP2) + 3.65, .5)
c = D(1171, 503); r = 3.1; cx, cz = X(c[0]), Z(c[1]); y0 = Y(-22.3); cyl('conc', cx, cz, y0 - .5, Y(YPL) + 1.0, r, n=24); cyl('paint', cx, cz, Y(YPL) + .2, Y(YPL) + .55, r + .1, n=24, col='#6a6864', cap=False)
csign('fit1', c, r + .06, -.35, 3.4, y0 + 2.5, .66); csign('fit2', c, r + .06, -.35, 3.0, y0 + 1.5, .39)
w = Wall(D(1174, 459), D(1174, 492)); w = w if w.n[0] > 0 else Wall(D(1174, 492), D(1174, 459)); w.face('flag', 0, w.L, .06, y0 - .3, Y(YPL) - .1)
srail([(1166, 446), (1187, 446)], '#6a5a4a'); srail([(1060, 352), (1072, 361)], '#6a5a4a')
for k in range(6): p = D(1222 + k * 7.5, 430 + k * 8.5); cyl('conc', X(p[0]), Z(p[1]), YG(*p) - .1, YG(*p) + .6, .22, n=8)
f = Fr(*D(1212, 452), .8); g = YG(*D(1212, 452)); box3('rbrickp2', f, -1.6, 1.6, -1.1, 1.1, g - .2, g + .55); [blob(*(lambda p: (p[0], g + .8, p[2]))(f(q, 0, 0)), .7, .5, .8, _q.choice(['#5f8a3c', '#c95a6a'])) for q in (-.9, .1, 1)]
p = D(1210, 470); cx, cz = X(p[0]), Z(p[1]); g = YG(*p); cyl('paint', cx, cz, g, g + 2.7, .05, n=6, col='#6a5040'); cyl('paint', cx, cz, g + 2.3, g + 3.0, 1.9, .05, 8, '#2f6a50'); bench(1222, 462, .8)
b_ = P2b + _pv * 26; f = Fr(*D(*(P2a + _pv * 24)), atan2(-_pv[1], _pv[0])); g = YG(*D(*(P2a + _pv * 24))); box3('paint', f, -.3, .3, -.3, .3, g, g + 1.1, '#e2b52c'); q = (P2b - P2a) * .8; bar('paint', f(0, 0, g + 1.0), VR(*(P2a + _pv * 24 + q), g + 1.0), .1, '#e9b93a')
# 지하주차장 입구(안마당): 노란 벽, 초록 철골 유리지붕
yt, yb = Y(YCT), Y(YPD); xs = np.linspace(922, 1012, 7)
for y_, n_ in ((779.5, 1), (800.5, -1)):
    for a, b_ in zip(xs, xs[1:]):
        ya, yb_ = [Y(hp(gha, v, 790)) for v in (max(a, 924), min(b_, 1009))]; A, B, C_, D__ = VR(a, y_, ya - .2), VR(b_, y_, yb_ - .2), VR(b_, y_, yt + 1.0), VR(a, y_, yt + 1.0); [quad('paint', *Q_, None, '#e2b83a') for Q_ in ((A, B, C_, D__), (D__, C_, B, A))]
        for v in (a,): bar('paint', VR(v, y_, yt + .9), VR(v, y_, yt + 3.2), .16, '#2f5a4c')
    bar('paint', VR(1012, y_, yt - .2), VR(1012, y_, yt + 3.2), .16, '#2f5a4c'); bar('paint', VR(922, y_, yt + 3.2), VR(1012, y_, yt + 3.2), .2, '#2f5a4c')
A = [VR(920, 777, yt + 3.35), VR(1016, 777, yt + 3.35), VR(1016, 803, yt + 3.35), VR(920, 803, yt + 3.35)]; quad('grglass', *A[::-1]); quad('grglass', *A); [bar('paint', VR(v, 779, yt + 3.2), VR(v, 801, yt + 3.2), .14, '#2f5a4c') for v in xs]
w = Wall(D(923, 800), D(923, 780)); w = w if w.n[0] > 0 else Wall(D(923, 780), D(923, 800)); w.face('garaged', 0, w.L, 0, yb - .2, yt + 1.0)
f = Fr(*D(1018, 808), 0); g = YG(*D(1018, 808)); box3('paint', f, -.35, .35, -.12, .12, g, g + 2.2, '#3c4046'); _p = Wall(D(1019.5, 806), D(1019.5, 809.5)); _p = _p if _p.n[0] > 0 else Wall(D(1019.5, 809.5), D(1019.5, 806)); lab(_p, 'ppole', _p.L / 2, g + .3, 1.7, 0)
pav(955, 830); pav(860, 285, 2.4, 4, '#6a5a4a')
# 중앙 놀이터: 화강석 아치 세 개 + 놀이대, 고리길 벤치
for a in (-.55, 0, .55):
    c = np.array(RC0) + np.array((cos(pi * .55 + a * 1.3), sin(pi * .55 + a * 1.3))) * 41 * KP; f = Fr(*c, -(pi * .55 + a * 1.3) + pi / 2); g = YG(*c); n = 8
    for i in range(n):
        t0, t1 = pi * i / n, pi * (i + 1) / n; R1_, R2_ = 1.35, 1.9; q = lambda r, t, b: f(r * cos(t), b, g + .9 + r * sin(t))
        quad('gran', q(R1_, t0, .25), q(R2_, t0, .25), q(R2_, t1, .25), q(R1_, t1, .25)); quad('gran', q(R1_, t1, -.25), q(R2_, t1, -.25), q(R2_, t0, -.25), q(R1_, t0, -.25)); quad('gran', q(R2_, t0, .25), q(R2_, t0, -.25), q(R2_, t1, -.25), q(R2_, t1, .25)); quad('gran', q(R1_, t1, .25), q(R1_, t1, -.25), q(R1_, t0, -.25), q(R1_, t0, .25))
    [box3('gran', f, s * 1.62 - .28, s * 1.62 + .28, -.25, .25, g - .1, g + .92) for s in (-1, 1)]
slide(*D(1008, 556), .5); slide(*D(1032, 578), 2.2, '#2f8f7c', '#d8433a'); swing(*D(990, 585), .9)
for a in np.linspace(0, 2 * pi, 9)[:-1]: bench(1015 + 80 * cos(a), 565 + 70 * sin(a), -a + pi / 2)
def gate(x, y, a, k):                                   # 회색 돌 경비실
    f = Fr(*D(x, y), a); g = YG(*D(x, y)); box3('dkst', f, -2.2, 2.2, -1.4, 1.4, g - .4, g + 1.0, None, 'nsew'); box3('paint', f, -2.1, 2.1, -1.3, 1.3, g + 1.0, g + 2.3, '#4d6064', 'nsew'); [box3('dkst', f, s * 2.0 - .2, s * 2.0 + .2, t * 1.2 - .2, t * 1.2 + .2, g + 1.0, g + 2.3, None, 'nsew') for s in (-1, 1) for t in (-1, 1)]; box3('paint', f, -2.7, 2.7, -1.8, 1.8, g + 2.3, g + 2.65, '#77797b', 'nsewtb')
    p, q = f(2.25, .5, 0), f(2.25, -.5, 0); _sign0(k, (p[0], p[2]), (q[0], q[2]), g + .15, g + .95, .02)
gate(1052, 676, .5, 'g2'); gate(1010, 868, 0, 'g1')
w = Wall(D(1100, 648), D(1078, 648)); w = w if w.n[1] > 0 else Wall(D(1078, 648), D(1100, 648)); g = min(G0(1078, 648), G0(1100, 648)); w.box('gran', 0, w.L, -.3, .3, g - .3, g + 1.5, None, 'frltk'); lab(w, 'gname', w.L / 2, g + .4, .72, .33)
# 청구로 보행 입구 자연석, 105동 옆 비탈 자연석
for x, y in ((774, 455), (780, 452), (775, 484), (781, 488), (787, 455), (786, 487)): p = D(x, y); blob(X(p[0]), YG(*p) + .3, Z(p[1]), 1.2, .8, 1.0, _q.choice(['#8d8b86', '#9d9b95', '#7c7a75']))
for c in edge_pts(B_W, 2.2, lambda x, y: 757 < x < 850 and 140 < y < 175, 3.4): [blob(X(p[0]), YG(*p) + .2, Z(p[1]), 1.1, .8, .9, _q.choice(['#8d8b86', '#9d9b95', '#7c7a75'])) for p in c]
# 106동 필로티
Q = [np.array(p, float) for p in RC['106']]
for i in range(6):
    for j in (.06, .5, .94): p = Q[0] + (Q[1] - Q[0]) * (.03 + .94 * i / 5) + (Q[3] - Q[0]) * j; box3('paint', Fr(*D(*p), -.755), -.3, .3, -.3, .3, Y(YYD) - .2, Y(-20.3), '#d8d2b8', 'nsew')
w = Wall(D(*(Q[0] + (Q[3] - Q[0]) * .3)), D(*(Q[1] + (Q[2] - Q[1]) * .3))); w = w if w.n[1] < 0 else Wall(D(*(Q[1] + (Q[2] - Q[1]) * .3)), D(*(Q[0] + (Q[3] - Q[0]) * .3))); w.face('paint', 0, w.L, 0, Y(YYD) - .2, Y(-20.3), None, '#5f5b50')
# 주민센터 마당: 차·민원발급 부스, 담
for x, y, a in ((990, 262, .75), (1000, 272, .75)): car(*D(x, y), a)
f = Fr(*D(990, 292), -.75); g = YG(*D(990, 292)); box3('paint', f, -1.3, 1.3, -.8, .8, g, g + 2.5, '#dfe5e2'); box3('paint', f, -1.35, 1.35, -.85, .85, g + 2.5, g + 2.95, '#2f6a58'); box3('paint', f, -.9, .9, -.83, -.8, g + .1, g + 2.2, '#2a3a3c', 'n'); p, q = f(1.2, -.86, 0), f(-1.2, -.86, 0); _sign0('kiosk', (p[0], p[2]), (q[0], q[2]), g + 2.53, g + 2.92, .02)
# ── 동화어린이공원 시설 ──
w = Wall(D(588, 78), D(606, 96)); w = w if w.n[0] > 0 else Wall(D(606, 96), D(588, 78)); g = min(G0(588, 78), G0(606, 92)); w.box('expc', 0, w.L, -.15, .15, g - .5, g + 1.5, None, 'frltk'); lab(w, 'parkn', w.L / 2, g + .75, .62, .2)
def wplay(x, y, a):                                     # 나무 놀이대
    f = Fr(*D(x, y), a); g = YG(*D(x, y))
    for cx, h in ((0, 1.6), (3.2, 1.2)):
        [bar('paint', f(cx + s, t, g), f(cx + s * .8, t * .8, g + h + 1.9), .16, '#b98a52') for s in (-1, 1) for t in (-1, 1)]; box3('wood', f, cx - 1, cx + 1, -1, 1, g + h, g + h + .12, None, 'nsewtb'); T_ = f(cx, 0, g + h + 2.7); Q_ = [f(cx + s, t, g + h + 1.8) for s, t in ((-1.2, 1.2), (1.2, 1.2), (1.2, -1.2), (-1.2, -1.2))]; [(tri('paint', Q_[i], Q_[(i + 1) % 4], T_, ((0, 0),) * 3, '#8a6238'), tri('paint', Q_[(i + 1) % 4], Q_[i], T_, ((0, 0),) * 3, '#6f4e2c')) for i in range(4)]
    box3('wood', f, .95, 2.25, -.45, .45, g + 1.35, g + 1.45, None, 'nsewtb'); q = [f(-1, -.4, g + 1.7), f(-1, .4, g + 1.7), f(-3.8, .4, g + .2), f(-3.8, -.4, g + .2)]; quad('paint', *q, None, '#c9ced0'); quad('paint', *q[::-1], None, '#c9ced0')
wplay(505, 62, .3); swing(*D(465, 74), .1); slide(*D(530, 78), 1.2, '#2f8f7c', '#e08a2a', '#4f9ac8'); pav(420, 78, 2.6, 4, '#6a5238'); pav(560, 40, 2.2, 6, '#5a4632')
[bench(x, y, a) for x, y, a in ((440, 38, .5), (470, 24, .3), (505, 116, 0), (460, 114, -.1), (575, 84, -.6))]; [lamp(*D(x, y)) for x, y in ((432, 52), (545, 98), (590, 88), (754, 172), (835, 480), (905, 560), (955, 650), (1100, 600), (1000, 895), (860, 335), (1025, 385))]
for g_, m_ in ((G_((553, 118), (560, 205), (548, 205), (545, 118)), 0),): fence([D(556, 112), D(553, 160), D(556, 200)], 'wire', 1.3, '#7ac04a')
# 나무: 시야를 가리지 않게 건물 옆·비탈·담 옆에만
PKZ = B_W.intersection(G_((300, 190), (330, -20), (620, -20), (612, 95), (565, 110), (555, 210), (560, 260), (300, 260))); scatter(PKZ.difference(PLAY.buffer(7)), 34, ('pine', 'pine', 'round', 'ginkgo'), 9, (.8, 1.15))
scatter(G_((612, 60), (870, 40), (870, 145), (612, 135)), 14, ('pine', 'pine', 'round'), 9, (.75, 1.0), 1.2); scatter(G_((700, 175), (850, 165), (850, 215), (735, 285), (690, 270)), 9, ('round', 'pine', 'maple'), 9)
scatter(PLZ, 26, ('round', 'pine', 'round', 'maple'), 13, (.75, 1.05)); scatter(CTY, 9, ('round', 'pine', 'ginkgo'), 12, (.75, 1.0)); scatter(G_((784, 500), (800, 500), (800, 960), (790, 960)), 10, ('round', 'pine'), 13, (.7, .9), 2)
scatter(G_((1170, 560), (1300, 560), (1300, 690), (1100, 690)), 7, ('round', 'round', 'maple'), 11, (.8, 1.0), 2); scatter(G_((800, 965), (1010, 965), (1010, 1010), (800, 1020)), 7, ('round', 'pine'), 10, (.7, .9), 2); scatter(G_((850, 236), (930, 215), (960, 300), (905, 290)), 5, ('round', 'maple'), 9, (.7, .9))
for p in [D(x, y) for x, y in ((1090, 366), (1102, 378), (1130, 402), (1146, 418))]: tree(*p, 'round', .75)
bushes = [D(x, y) for x, y in ((897, 208), (897, 222), (848, 222), (848, 208), (1064, 330), (1072, 340))]; [bush(*p, 1.1) for p in bushes]
out('danji', 'SindangPrugio')
exec(open(os.path.join(HERE, 'houses.py'), encoding='utf8').read())
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
out('signs', 'PrugioSigns'); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))

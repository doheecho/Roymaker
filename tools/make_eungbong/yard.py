_car0 = car; car = lambda x, y, a, col=None: None if FOOT.buffer(2.6).contains(Point(x, y)) else _car0(x, y, a, col)
# 땅 위 것들: 담·옹벽 위 구멍 벽돌담·방음벽·정문·운동장·놀이터·나무·주차한 차·전봇대 (build.py가 이어서 돌린다). 좌표는 px
hi = lambda P: [max(float(outer(*p)[0]) + .42, float(gha(*p)[0])) for p in P]
def wall2(P, m, h, top=None, H=None, th=.16):           # 양면 담 + 윗면
    H = hi(P) if H is None else H; fence(P, m, h, None, H); fence(P[::-1], m, h, None, H[::-1])
    for i in range(len(P) - 1):
        a, b_ = np.array(P[i]), np.array(P[i + 1]); u = (b_ - a) / max(1e-6, np.hypot(*(b_ - a))); n = np.array((-u[1], u[0])) * th; q = [V3(a + n, Y(H[i]) + h), V3(b_ + n, Y(H[i + 1]) + h), V3(b_ - n, Y(H[i + 1]) + h), V3(a - n, Y(H[i]) + h)]; quad('paint', *q, None, top or '#d8d4ca'); quad('paint', *q[::-1], None, top or '#d8d4ca')
def two(P, m, h, post=None, H=None, every=1, pw=.07): H = hi(P) if H is None else H; fence(P, m, h, post, H, pw, every); fence(P[::-1], m, h, None, H[::-1])
ev = lambda g, ok, off=.6, st=3.0: edge_pts(g, off, ok, st); near = lambda R, d: (lambda x, y: R.line.distance(Point(D(x, y))) - R.w / 2 - R.sw < d)
n62, nD, nW = near(R_62, 3), near(R_D, 3), near(R_W, 3); dsl = lambda R, x, y: R.line.project(Point(D(x, y)))
gap = lambda x, y, L: all(hypot(x - a, y - b_) > r_ for a, b_, r_ in L)
# ── 독서당로 ── 서쪽: 산비탈을 막은 누런 돌벽 + 산울타리 + 흰 난간, 동쪽: 초록 방음벽과 산울타리
_open = [(872, 1262, 64), (905, 1150, 46), (850, 1290, 34), (1215, 420, 62), (600, 1470, 60), (560, 1480, 60)]
for c in ev(RA, lambda x, y: nD(x, y) and y > 470 and gap(x, y, _open), .5): wall2(c, 'sbar', 3.0, '#9aa4a6')
c = [D(*p) for p in ((1262, 336), (1306, 306), (1334, 268))]; wall2([tuple(p) for p in np.vstack([np.linspace(c[i], c[i + 1], 6)[:-1 if i == 0 else None] for i in (0, 1)])], 'sbar', 3.0, '#9aa4a6'); c = np.linspace(D(1336, 268), D(1530, 268), 16); wall2([tuple(p) for p in c], 'sbar', 2.6, '#9aa4a6')
# ── 62길 쪽 옹벽 위 구멍 벽돌담, 고산자로 옆길의 흰 장식 울타리 ──
_gt = [(1375, 785, 26), (1345, 800, 20), (1178, 1210, 30), (1172, 1236, 30), (725, 1566, 42), (1352, 790, 26)]
for c in ev(RA, lambda x, y: n62(x, y) and gap(x, y, _gt) and x > 700, .5): two(c, 'latt', 1.2)
for c in ev(RA, lambda x, y: nW(x, y) and 300 < y < 735 and not n62(x, y), .5): two(c, 'wdeco', 1.5)
def bwall(P, h, H0=None, sg_=None, m='rbw'):            # 정문 옆 굽은 벽돌담
    P = [D(*p) for p in P]; H = [max(hi(P))] * len(P) if H0 is None else H0
    for i in range(len(P) - 1):
        for a, b_ in ((P[i], P[i + 1]), (P[i + 1], P[i])): w = Wall(a, b_); w.box(m, 0, w.L, -.15, .15, Y(H[0]) - 1.4, Y(H[0]) + h, None, 'f'); w.top('paint', -.05, w.L + .05, -.2, .2, Y(H[0]) + h, '#7a3f30')
    if sg_: k, i, wd, yy, to = sg_; w = fw(P[i], P[i + 1], D(*to)); tx_(w, k, w.L / 2, Y(H[0]) + yy, wd, .2)
arc = lambda cx, cy, r_, a0, a1, n=8: [(cx + r_ * cos(t), cy + r_ * sin(t)) for t in np.linspace(radians(a0), radians(a1), n)]
def gate(c, to, w_=5, arm=True):                        # 차단기
    c = np.array(D(*c)); u = np.array(D(*to)) - c; u = u / np.hypot(*u); f = Fr(*c, -atan2(u[1], u[0])); g = YG(*c)
    for s in (-1, 1): box_(f, -.3, .3, s * w_ - .25, s * w_ + .25, g - .2, g + 1.1, 'paint', '#e8a02c'); arm and [bar('paint', f(0, s * (w_ - k * .5), g + .95), f(0, s * (w_ - k * .5 - .5), g + .95), .09, '#e8b92e' if k % 2 else '#2b2d30') for k in range(int(w_ * 1.7))]
    for i in range(int(w_ * 2 / .7)): b0 = -w_ + .2 + i * .7; quad('paint', f(1.6, b0 + .35, g + .07), f(2.3, b0 + .35, g + .07), f(2.3, b0, g + .07), f(1.6, b0, g + .07), None, '#e8b92e' if i % 2 else '#f4f4f0')
def booth(x, y, a, roof='#2f8a78', m='rbw', s=1.25):     # 경비실(기와 모양 지붕)
    c = D(x, y); f = Fr(*c, a); g = YG(*c); box_(f, -s, s, -s, s, g - .8, g + 2.4, m); [box_(f, a0, a1, b0, b1, g + 1, g + 2, 'paint', '#3a4a50') for a0, a1, b0, b1 in ((-.8, .8, s, s + .03), (-.8, .8, -s - .03, -s), (s, s + .03, -.8, .8), (-s - .03, -s, -.8, .8))]; q = [f(a_ * (s + .6), b_ * (s + .6), g + 2.4) for a_, b_ in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; t = f(0, 0, g + 3.3); [(tri('paint', q[i], q[(i + 1) % 4], t, ((0, 0),) * 3, roof), tri('paint', q[(i + 1) % 4], q[i], t, ((0, 0),) * 3, '#5a4a3a')) for i in range(4)]
# 북문(62길 꺾이는 자리)
gate((1352, 752), (1340, 690), 4.6); booth(1327, 735, .4); bwall(arc(1318, 786, 17, -50, 60), 1.6, sg_=('dwel', 3, .42, .8, (1400, 800))); bwall(arc(1400, 741, 16, 190, 110), 1.3)
# 동문(응봉초 앞): 굽은 벽돌담에 금색 글씨
gate((1150, 1216), (1100, 1228), 5.2); bwall(arc(1127, 1254, 19, -95, 40), 2.0, sg_=('dgate', 3, .5, 1.1, (1210, 1215))); bwall(arc(1139, 1184, 16, 95, -20), 1.9, sg_=('dgate', 3, .45, 1.1, (1210, 1215))); booth(1143, 1190, .2, '#3f8a6a')
# ── 놀이터·쉼터 ──
slide(*D(1474, 566), .4); swing(*D(1482, 590), .3); slide(*D(1030, 934), 1.0); swing(*D(1040, 950), .8); slide(*D(1118, 1276), .5); pav(1536, 575, 3.0, 4, '#5f9a8c', 2.6); [bench(x, y, a) for x, y, a in ((1452, 590, .3), (1020, 960, .6), (1280, 620, .9), (1115, 950, -.4), (1060, 1350, -.3))]
# ── 주차 ── 줄마다 흰 칸 선과 차(절반쯤)
def lotrow(a, b_, side, n=None, fill=.55, seed=0, dep=5.0):      # a→b: 칸 앞줄(px), side: 차가 놓이는 쪽(px 점)
    A_, B__ = np.array(D(*a)), np.array(D(*b_)); L = np.hypot(*(B__ - A_)); u = (B__ - A_) / L; v = np.array((-u[1], u[0])); v = v if v @ (np.array(D(*side)) - A_) > 0 else -v; n = n or int(L / S / 2.45); r = random.Random(seed + n)
    for i in range(n + 1):
        p = A_ + u * L * i / n; q = p + v * dep * S; gp, gq = YG(*p) + .05, YG(*q) + .05; w_ = u * .05 * S; _up('paint', [V3(p - w_, gp), V3(p + w_, gp), V3(q + w_, gq), V3(q - w_, gq)], None, '#eef0ee')
        if i < n and r.random() < fill: c = A_ + u * L * (i + .5) / n + v * dep * S * .5; car(*c, atan2(v[1], v[0]) + (pi if r.random() < .5 else 0))
for k, (a, b_, sd) in enumerate((((1345, 405), (1352, 470), (1365, 430)), ((1395, 378), (1408, 462), (1420, 420)), ((1372, 395), (1385, 470), (1358, 430)), ((1352, 632), (1560, 590), (1450, 600)), ((1385, 668), (1572, 630), (1480, 660)), ((1390, 563), (1438, 553), (1414, 580)), ((1222, 640), (1116, 820), (1240, 650)), ((1246, 668), (1122, 872), (1220, 650)), ((1262, 678), (1134, 890), (1290, 690)), ((1300, 706), (1180, 905), (1270, 690)), ((1060, 1078), (1195, 1032), (1120, 1040)), ((1084, 1096), (1160, 1070), (1120, 1100)), ((1098, 1135), (1104, 1200), (1120, 1165)), ((840, 1385), (900, 1366), (870, 1390)), ((958, 1390), (1040, 1362), (1000, 1360)), ((1008, 1000), (992, 1050), (985, 1020)), ((984, 1090), (992, 1165), (1000, 1120)), ((1204, 1020), (1181, 1064), (1175, 1035)))): lotrow(a, b_, sd, seed=k)
for k, (a, b_, sd) in enumerate((((1460, 802), (1620, 787), (1540, 810)), ((1464, 832), (1628, 815), (1540, 810)))): lotrow(a, b_, sd, seed=k + 40, fill=.6)
for k, (a, b_, sd) in enumerate((((1290, 268), (1330, 210), (1310, 250)), ((1462, 150), (1468, 205), (1480, 180)), ((1420, 262), (1480, 256), (1450, 245)), ((718, 1515), (720, 1560), (740, 1540)), ((1750, 969), (1786, 952), (1760, 940)))): lotrow(a, b_, sd, seed=k + 60, fill=.6)
# ── 광희중 운동장 ── 선·골대·농구대
fy = Y(-39.5) + .06; qf = [np.array(D(*p)) for p in ((1471, 864), (1615, 845), (1647, 1054), (1506, 1083))]; at2 = lambda s, t: tuple((qf[0] * (1 - s) + qf[1] * s) * (1 - t) + (qf[3] * (1 - s) + qf[2] * s) * t)
lines([at2(0, 0), at2(1, 0), at2(1, 1), at2(0, 1)], .12, fy, close=True); lines([at2(0, .5), at2(1, .5)], .12, fy); cc = at2(.5, .5); lines([(cc[0] + 9 * S * cos(t), cc[1] + 9 * S * sin(t)) for t in np.linspace(0, 2 * pi, 29)], .12, fy)
for t0, t1 in ((0, .15), (1, .85)): lines([at2(.18, t0), at2(.18, t1), at2(.82, t1), at2(.82, t0)], .12, fy); t2 = t0 + (t1 - t0) * .4; lines([at2(.34, t0), at2(.34, t2), at2(.66, t2), at2(.66, t0)], .12, fy)
def goal(p, q, to, y0, h=2.3):
    a, b_ = np.array(p), np.array(q); [bar('paint', V3(v_, y0), V3(v_, y0 + h), .12, '#f4f6f6') for v_ in (a, b_)]; bar('paint', V3(a, y0 + h), V3(b_, y0 + h), .12, '#f4f6f6'); d = np.array(to) - (a + b_) / 2; d = -d / np.hypot(*d) * 1.6 * S; [bar('paint', V3(v_, y0 + h), V3(v_ + d, y0), .06, '#c9cdce') for v_ in (a, b_)]; fence([tuple(a + d), tuple(b_ + d)], 'wire', h * .8, None, [y0 * S] * 2)
goal(at2(.42, 0), at2(.58, 0), cc, fy); goal(at2(.42, 1), at2(.58, 1), cc, fy)
def hoop(x, y, to, y0):
    c = np.array(D(x, y)); u = np.array(D(*to)) - c; f = Fr(*c, -atan2(u[1], u[0])); bar('paint', f(0, 0, y0), f(0, 0, y0 + 3.2), .16, '#3a3f45'); bar('paint', f(0, 0, y0 + 3.1), f(1.1, 0, y0 + 3.1), .12, '#3a3f45'); box_(f, 1.1, 1.16, -.9, .9, y0 + 2.8, y0 + 3.85, 'paint', '#f2f4f4'); R = [f(1.45 + .23 * cos(t), .23 * sin(t), y0 + 3.0) for t in np.linspace(0, 2 * pi, 9)]; [bar('paint', a, b_, .03, '#e0622a') for a, b_ in zip(R, R[1:])]
by = Y(-39.7) + .05; [hoop(*q, by) for q in ((1503, 1128, (1540, 1130)), (1572, 1150, (1560, 1110)), (1560, 1094, (1555, 1130)))]; qb = [D(*p) for p in ((1508, 1108), (1598, 1094), (1562, 1154), (1506, 1122))]; lines(qb, .08, by + .01, close=True); cb = D(1545, 1118); lines([(cb[0] + 3.6 * S * cos(t), cb[1] + 3.6 * S * sin(t)) for t in np.linspace(0, 2 * pi, 21)], .08, by + .01)
for x, y in ((1470, 1030), (1656, 1000)): f = Fr(*D(x, y), .15); g = YG(*D(x, y)); [box_(f, -1.2, 1.2, -2.6 + i * 2.7, -.1 + i * 2.7, g + 1.9, g + 2.0, 'paint', '#e9eeec' if i else '#3f9a68', 'nsewtb') for i in (0, 1)]; [bar('paint', f(a, b_, g), f(a, b_, g + 1.9), .06, '#c9cdce') for a in (-1.1, 1.1) for b_ in (-2.5, 2.5)]
bwall(arc(1437, 1040, 25, 30, 80, 4), .45, m='gran1')
# ── 응봉초 운동장 ──
ey = Y(-39.5) + .06; lines([_pt(a, b_) for a, b_ in ((-26, -18), (26, -18), (26, 18), (-26, 18))], .1, ey, close=True); lines([_pt(0, -18), _pt(0, 18)], .1, ey); lines([_pt(7 * cos(t) * S / 1.56, 7 * sin(t)) for t in np.linspace(0, 2 * pi, 21)], .1, ey); [goal(_pt(s * 26, -3.5), _pt(s * 26, 3.5), _pt(0, 0), ey, 2.0) for s in (-1, 1)]; [lines(list(stad(21, r_).exterior.coords), .07, ey) for r_ in (26.8, 28.2)]
for i in range(7): t = -46 + i * 15; p = _pt(t, 40); q = _pt(t + 13, 40); f = Fr(*_pt(t + 6.5, 40), -_u); g = YG(*_pt(t, 39)); D_((0, 0)); box_(f, -4.4, 4.4, -1.4, 1.4, g + 2.7, g + 2.82, 'paint', '#e6eaec', 'nsewtb') if EBS.contains(Point(p)) and EBS.contains(Point(q)) else None; [bar('paint', f(a, 1.2, g), f(a, 1.2, g + 2.7), .09, '#8f979b') for a in (-4, 4)] if EBS.contains(Point(p)) and EBS.contains(Point(q)) else None
slide(*D(1432, 1362), .7); [bench(x, y, a) for x, y, a in ((1300, 1345, .5), (1315, 1405, 1.1), (1424, 1050, .2))]
# 학교 담: 62길 쪽 초록 철망 + 보도 난간, 응봉역 쪽 철망
_gs = [(1400, 790, 34), (1188, 1212, 24), (1172, 1256, 46)]
for g_, ok in ((GHS, lambda x, y: n62(x, y) and gap(x, y, _gs)), (GHS, lambda x, y: y > 800 and not n62(x, y) and RB_.exterior.distance(Point(D(x, y))) < 2), (EBS, lambda x, y: RB_.exterior.distance(Point(D(x, y))) < 2 and not n62(x, y) and gap(x, y, _gs))):
    for c in ev(g_, ok, .8): two(c, 'gmesh', 1.7, '#2f7a44', None, 1)
for c in ev(EBS, lambda x, y: HOU.distance(Point(D(x, y))) < 4 and gap(x, y, _gs) and y < 1500, .6): wall2(c, 'rbw', 1.5, '#a8a39a')
for c in ev(EBS, lambda x, y: HOU.distance(Point(D(x, y))) < 4 and y >= 1500, .6): two(c, 'gmesh', 3.4, '#2f7a44', None, 2)
for c in ev(GHS, lambda x, y: EBS.distance(Point(D(x, y))) < 2 and x > 1225, .5): wall2(c, 'rbw', 1.3, '#a8a39a')
for P in (((1455, 850), (1498, 1100)), ((1455, 846), (1630, 824)), ((1634, 826), (1664, 1060))): c = [tuple(p) for p in np.linspace(D(*P[0]), D(*P[1]), 18)]; two(c, 'gmesh', 4.0, '#2f7a44', [max(float(gha(*p)[0]), -39.5) for p in c], 3)
curb(R_62.line, (6 + .5) * _sg(R_62.line, (1420, 950)), lambda x, y: (y < 1180 and not (1380 < x < 1425) and int(dsl(R_62, x, y) // 13) % 7) or (1290 < y < 1440 and int(dsl(R_62, x, y) // 13) % 4), 'krail', 3.1) if 0 else None
_sg = lambda line, pt: 1 if line.parallel_offset(5, 'left').distance(Point(D(*pt))) < line.parallel_offset(5, 'right').distance(Point(D(*pt))) else -1
def rail2(line, off, ok, m='krail', st=3.1, h=1.0):
    L = line.parallel_offset(abs(off), 'left' if off > 0 else 'right'); n = int(L.length / st); c = []
    for i in range(n + 2):
        p = L.interpolate(min(1, i / n), normalized=True).coords[0]
        if i <= n and ok(*P_(*p)): c.append(p); continue
        if len(c) > 1: Hc = [float(outer(*q)[0]) + .42 for q in c]; two(c, m, h, None, Hc)
        c = []
rail2(R_62.line, (6 + .7) * _sg(R_62.line, (1420, 950)), lambda x, y: gap(x, y, ((1400, 790, 30), (1188, 1214, 34), (1172, 1262, 40), (1655, 752, 40), (1545, 752, 22), (1230, 1030, 18), (1008, 1456, 50), (1130, 1322, 16), (1098, 1356, 16))) and x > 1010)
rail2(R_62.line, (6 + .7) * _sg(R_62.line, (1480, 690)), lambda x, y: 1420 < x < 1626 and gap(x, y, ((1545, 752, 22),)))
rail2(R_W.line, (4 + .5) * _sg(R_W.line, (1440, 420)), lambda x, y: 300 < y < 690, 'krail')
# ── 나무 ── 단지 둘레 비탈·동 사이·학교 둘레
K_ = ('round', 'round', 'ginkgo', 'ginkgo', 'pine', 'maple'); rim = RA.difference(RA.buffer(-20)).difference(unary_union(list(PLOT.values())))
scatter(rim, 105, K_, 14, (.95, 1.25), 2.8); scatter(RA.buffer(-20), 70, K_, 14, (.85, 1.15), 2)
scatter(GHS.difference(G_((1440, 780), (1720, 780), (1720, 1130), (1480, 1130))), 48, ('pine', 'ginkgo', 'ginkgo', 'round'), 14, (.9, 1.15), 2.4); scatter(G_((1380, 830), (1400, 830), (1408, 930), (1392, 930)).union(G_((1440, 850), (1452, 850), (1458, 930), (1446, 930))), 10, ('ginkgo',), 14, (.8, .9), .5)
scatter(EBS.difference(stad(23, 37)), 26, ('round', 'pine', 'ginkgo', 'maple'), 14, (.9, 1.15), 2.4); scatter(G_((1836, 850), (1868, 846), (1880, 893), (1914, 884), (1922, 900), (1846, 950), (1838, 930)).intersection(RE), 9, ('round', 'round', 'ginkgo'), 13, (1, 1.3), 2)
for i in range(9): a = radians(i * 40); p = D(1437 + 20 * cos(a), 1040 + 56 * sin(a)); tree(*p, R0.choice(['pine', 'round', 'maple']), .8) if i % 2 else bush(*p, 1.1)
for g_, n_ in ((RA, 170), (GHS, 50), (EBS, 30)):
    for i in range(n_): L_9 = max(geoms(g_.buffer(-3.6)), key=lambda q: q.area).exterior; c = L_9.interpolate(_q.random(), normalized=True); P = (c.x, c.y); NOT.distance(Point(P)) > 1.2 and all(Point(P).distance(Point(D(a, b_))) > r_ * .55 for a, b_, r_ in _gt + _gs) and bush(*P, _q.uniform(.7, 1.1))
[lamp(*D(x, y)) for x, y in ((1322, 560), (1440, 636), (1292, 690), (1160, 810), (1210, 870), (1052, 960), (982, 1080), (1060, 1236), (930, 1290), (900, 1390), (1420, 900), (1480, 1120), (1290, 1222), (1290, 1310), (1300, 1420), (1362, 440))]
for x, y in ((1196, 1236), (1188, 1276)): flag(*[x, y], Y(h1(gha, D(x, y))), 8) if 0 else None
# 새말어린이공원: 놀이대와 이름판
slide(*D(1856, 900), .6); f = Fr(*D(1846, 916), .5); g = YG(*D(1846, 916)); w = fw(D(1840, 920), D(1852, 915), D(1854, 966)); w.box('wood', 0, w.L, -.1, .05, g, g + 1.2, None, 'frltk'); tx_(w, 'saem', w.L / 2, g + .45, min(.7, w.L * .24), .08)
# 전봇대·전깃줄
def pole(p, h=8.5, H=None): x, z = X(p[0]), Z(p[1]); g = Y((float(outer(*p)[0]) + .42)); cyl('paint', x, z, g - .3, g + h, .16, .11, 6, '#a9a9a4', False); bar('paint', (x - .8, g + h - .6, z), (x + .8, g + h - .6, z), .08, '#8a8a86'); box3('paint', Fr(*p, 0), -.17, .17, -.17, .17, g, g + 1.5, '#2f56b0', 'nsew'); return (x, g + h - .5, z)
for r_, to, st in ((R_62, (1420, 950), 46), (R_LO, (1000, 1540), 40), (R_2, (1850, 850), 44), (R_D, (1120, 720), 58)):
    l = r_.line.parallel_offset(r_.w / 2 + r_.sw - .5, 'left' if _sg(r_.line, to) > 0 else 'right'); V_ = []
    for t in np.arange(20, l.length - 14, st):
        p = l.interpolate(t).coords[0]; bad = min((q.line.distance(Point(p)) - q.w / 2 for q in ROADS if q is not r_), default=9) < 1 or KEEPB.contains(Point(p)) or DECK.buffer(2).contains(Point(p)) or not gap(*P_(*p), ((1400, 790, 22), (1188, 1214, 26), (1172, 1262, 30), (872, 1262, 20), (1215, 420, 20)))
        V_.append(None if bad else pole(p, 9 if r_ is R_D else 8.5))
    for a, b_ in zip(V_, V_[1:]):
        if a and b_: [(bar('paint', tuple(np.array(a) + (0, -.3 * k, 0)), tuple((np.array(a) + b_) / 2 + (0, -.55 - .3 * k, 0)), .035, '#2e2e30'), bar('paint', tuple((np.array(a) + b_) / 2 + (0, -.55 - .3 * k, 0)), tuple(np.array(b_) + (0, -.3 * k, 0)), .035, '#2e2e30')) for k in (0, 1)]
# 갈림길 모퉁이에서 게임 보도가 비는 자리를 보도블록으로 받친다
_ln = lambda l, h: l.buffer(h); _ca = unary_union([_ln(l, w / 2 + .1) for q in ROADS for (l, _), (w, _s) in zip(q.parts, q.W)] + [_ln(l, 15) for l, h in LY.KEEP]); _wk = unary_union([_ln(l, h - .3) for q in ROADS for l, h in q.parts])
for J, b_ in ((D(*X4), 44), (D(*JF), 22), (D(*JL), 20), (JW, 20), (JE, 20), (D(*JS), 22)):
    z9 = Point(J).buffer(b_); c9 = _ca.intersection(z9.buffer(8)).buffer(3.2).buffer(-3.2)
    for g_ in geoms(_wk.intersection(z9).difference(c9).difference(SITE.buffer(-.1)).difference(OTH), .4): [flat_('paver', c, 0, None, lambda x, z: Y(float(outer(x, z)[0]) + .43)) for c in cells(g_, 4)]

# ── 응봉역 앞 진입로 ── 역 GLB 앞길 끝에서 철길 옆 길까지 아스팔트로 잇는다
_gd = GCL.length; _gs = np.r_[0, np.cumsum(np.hypot(*np.diff(GC, axis=0).T))] / _gd; _gt = np.gradient(GC, axis=0); _gn = np.c_[-_gt[:, 1], _gt[:, 0]] / np.hypot(*_gt.T)[:, None]; _gw = 4.9 + 3.6 * np.clip((_gs - .45) / .55, 0, 1) ** 1.5; _gh = -46.33 + 1.53 * LY.sm((_gs - .35) / .65)
_gl, _gr = GC + _gn * _gw[:, None], GC - _gn * np.maximum(_gw, 4.9 + 2.25 * LY.sm(_gs / .3))[:, None]; _g3 = lambda p, h: (X(p[0]), Y(h), Z(p[1]))
for i in range(len(GC) - 1):
    flat_('asphalt', Polygon([_gl[i], _gl[i + 1], _gr[i + 1], _gr[i]]).buffer(0), 0, None, (lambda i: lambda x, z: Y(float(np.interp(GCL.project(Point(x, z)) / _gd, _gs, _gh))))(i))
    for A, s_ in ((_gl, 1), (_gr, -1)): a, b_ = (i, i + 1) if s_ > 0 else (i + 1, i); [quad('conc', _g3(A[j], -46.9), _g3(A[k], -46.9), _g3(A[k], _gh[k]), _g3(A[j], _gh[j])) for j, k in ((a, b_), (b_, a))]

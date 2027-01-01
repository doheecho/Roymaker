_car0 = car; car = lambda x, y, a, col=None: None if FOOT.buffer(2.4).contains(Point(x, y)) else _car0(x, y, a, col)
# 금호삼성래미안 단지: 담·방음벽·정문·남문·놀이터·나무, 둘레 골목의 전봇대·주차차 (build.py가 이어서 돌린다). 좌표는 px
hi = lambda P: [max(float(outer(*p)[0]) + .42, float(gha(*p)[0])) for p in P]
def wall2(P, m, h, top=None, H=None):                   # 양면 담 + 윗면
    H = hi(P) if H is None else H; fence(P, m, h, None, H); fence(P[::-1], m, h, None, H[::-1])
    for i in range(len(P) - 1):
        a, b_ = np.array(P[i]), np.array(P[i + 1]); u = (b_ - a) / max(1e-6, np.hypot(*(b_ - a))); n = np.array((-u[1], u[0])) * .16; q = [V3(a + n, Y(H[i]) + h), V3(b_ + n, Y(H[i + 1]) + h), V3(b_ - n, Y(H[i + 1]) + h), V3(a - n, Y(H[i]) + h)]; quad('paint', *q, None, top or '#d8d4ca'); quad('paint', *q[::-1], None, top or '#d8d4ca')
ev = lambda ok, off=.6, st=3.0: edge_pts(RZ, off, ok, st); DP = lambda x, y: LineString(D_((600, 1160), (700, 1120), (820, 1035), (1000, 930), (1150, 840))).distance(Point(D(x, y)))
south = lambda x, y: x > 690 and y > 820 and DP(x, y) < 30
# 독서당로 쪽 방음벽(세로널 5m) + 앞 낮은 벽돌 화단
for c in ev(lambda x, y: south(x, y) and x < 1060): wall2(c, 'soundw', 5.0, '#8f9699'); [box3('paint', Fr(*p, 0), -.12, .12, -.12, .12, Y(h), Y(h) + 5.2, '#7f878b', 'nsewt') for p, h in list(zip(c, hi(c)))[::4]]
for c in ev(lambda x, y: y > 1080 and x < 604): wall2(c, 'soundw', 3.6, '#8f9699')
# 55길 쪽: 낮은 담 + 담쟁이 철망
for c in ev(lambda x, y: (x > 736 and y < 830) or x > 1060): wall2(c, 'conc', .5); fence(c, 'ivy', 1.7, '#5a6a5a', [v + .5 * S for v in hi(c)]); fence(c[::-1], 'ivy', 1.7, None, [v + .5 * S for v in hi(c)][::-1])
# 서쪽·북쪽 옹벽 위 연주황 세로살 울타리
for c in ev(lambda x, y: (x < 640 and y < 1090) and not (x > 560 and y > 760) or (x < 622 and y < 560)): fence(c, 'ofence', 1.5, '#d9a47c', hi(c), .07, 2)
# 정문(55길): 기둥간판·경비실·차단기·과속방지턱
p, q = D(722, 548), D(686, 604); u = np.array(q) - p; u = u / np.hypot(*u); v = np.array((-u[1], u[0])); at_ = lambda a, b_: tuple(np.array(p) + u * a + v * b_); ga = -atan2(u[1], u[0])
def road_y(P): return Y(h1(gha, P)) + .04
for a0 in (6, 30):
    for i in range(10): c = at_(a0, -6.3 + i * 1.4); f = Fr(*c, ga); g = road_y(c); quad('paint', f(-.35, .45, g + .02), f(.35, .45, g + .02), f(.35, -.45, g + .02), f(-.35, -.45, g + .02), None, '#e8b92e' if i % 2 else '#f4f4f0')
for s in (-1, 1):
    c = at_(18, s * 8.2); f = Fr(*c, ga); g = YG(*c); box3('paint', f, -.3, .3, -.25, .25, g - .2, g + 1.1, '#e8a02c', 'nsewt'); bar('paint', f(0, 0, g + .95), f(0, -s * 4.4, g + .95), .07, '#f2f2f0'); [bar('paint', f(0, -s * k, g + .95), f(0, -s * (k + .4), g + .95), .09, '#d8433a') for k in (1, 2, 3)]
c = at_(20, 12.5); f = Fr(*c, ga); g = YG(*c); box3('white', f, -1.7, 1.7, -1.3, 1.3, g - .6, g + 2.6, None, 'nsew'); box3('paint', f, -2.1, 2.1, -1.7, 1.7, g + 2.6, g + 2.85, '#4f6f84', 'nsewtb'); [box3('paint', f, -1.3, 1.3, b_ - .03, b_ + .03, g + 1, g + 2.1, '#35505e', 'ns') for b_ in (-1.3, 1.3)]
c = np.array(D(698, 549)); d = np.array(D(725, 515)) - c; d = d / np.hypot(*d); e_ = np.array((-d[1], d[0])) * 1.0; g = YG(*c); w = fw(c - e_, c + e_, c + d * 9); w.box('paint', -.12, w.L + .12, -.32, .05, g - .5, g + 5.0, '#f3f5f5', 'frltk'); w.sg('gatev', 0, w.L, .1, g + .4, g + 4.9); w = fw(c - e_, c + e_, c - d * 9); w.sg('gatev', 0, w.L, .36, g + .4, g + 4.9)
_in = lambda x, y, m=5: (lambda c: c if RZ.buffer(-m).contains(Point(c)) else (lambda g: (lambda q: (q.x, q.y))(g.exterior.interpolate(g.exterior.project(Point(c)))))(max(geoms(RZ.buffer(-m)), key=lambda q: q.area)))(D(x, y))
# 남문(독서당로): 낮은 돌기둥, 자연석 화단, 휜 소나무, 글씨 담
for a, b_ in (((600, 1137), (622, 1130)), ((694, 1118), (716, 1106))):
    A_, B_ = _in(*a, 2.2), _in(*b_, 2.2); w = fw(A_, B_, D(a[0] + 30, a[1] + 60)); g = min(YG(*A_), YG(*B_)); w.box('gran1', 0, w.L, -.5, 0, g - .8, g + 1.7, None, 'frltk'); w.box('paint', -.15, w.L + .15, -.65, .15, g + 1.7, g + 1.95, '#8f8a82', 'frltbk'); a[0] < 650 and tx_(w, 'gate', w.L / 2, g + .6, .8, .06)
for x, y, k in ((606, 1122, 1.1), (618, 1108, 1.0), (700, 1104, 1.15), (712, 1094, 1.0), (604, 1096, .9), (694, 1086, .95)): tree(*_in(x, y, 6), 'pine', k)
for i in range(16): t_ = i / 15; x, y = (604 + 20 * (i % 8) / 8, 1130 - 26 * (i % 8) / 8) if i < 8 else (694 + 20 * (i % 8) / 8, 1108 - 14 * (i % 8) / 8); c = _in(x, y, 4.2); blob(X(c[0]), YG(*c) + .2, Z(c[1]), _q.uniform(.7, 1.1), .7, _q.uniform(.6, 1), _q.choice(['#8d8b86', '#9d9b95', '#7c7a75']))
c = D(618, 1122); f = Fr(*c, .5); g = YG(*c); box3('white', f, -1.5, 1.5, -1.2, 1.2, g - .4, g + 2.5, None, 'nsew'); box3('paint', f, -1.9, 1.9, -1.6, 1.6, g + 2.5, g + 2.75, '#4f6f84', 'nsewtb')
# 301동 밑 흰 지하 구조물(51길에서 보이는 높은 흰 벽 + 옥상 난간)
g9 = max(geoms(G_((530, 690), (552, 676), (580, 712), (557, 728)).difference(FOOT.buffer(.3))), key=lambda q: q.area); lo = Y(hp(outer, 512, 720)); t9 = Y(hp(gha, 566, 706)) + 1.2; W9 = mass(g9, 'whroof', lo, t9, 'groofc', 1.0, '#eceeee'); w = max(W9, key=lambda w: -w.n[0]); [w.pic('w_dark', w.L * a - .7, w.L * a + .7, .05, t9 - 3.2 - i * 2.4, t9 - 1.6 - i * 2.4) for a in (.3, .62) for i in (0, 1)]
# 가운데 섬: 초록 지붕 지하주차장 입구
a, b_ = np.array(D(664, 684)), np.array(D(702, 738)); n = 12; L = np.hypot(*(b_ - a)); uu = (b_ - a) / L; vv = np.array((-uu[1], uu[0])); ang = -atan2(uu[1], uu[0])
for i in range(n):
    P0, P1 = a + (b_ - a) * i / n, a + (b_ - a) * (i + 1) / n; g0 = min(YG(*P0), YG(*P1)) + 2.1
    for s0, s1 in zip(np.linspace(0, pi, 6), np.linspace(0, pi, 6)[1:]): q = [V3(P + vv * 3.6 * S * cos(s), g0 + 1.3 * sin(s)) for P, s in ((P0, s0), (P1, s0), (P1, s1), (P0, s1))]; quad('paint', *q, None, '#3f9a78'); quad('paint', *q[::-1], None, '#2f7a5e')
    [cyl('paint', X((P0 + vv * 3.5 * S * s)[0]), Z((P0 + vv * 3.5 * S * s)[1]), YG(*(P0)) - .2, g0, .08, n=5, col='#2f7a5e', cap=False) for s in (-1, 1)]
# 놀이터·원형 광장·의자
slide(*D(628, 996), .8); swing(*D(646, 976), .6); slide(*D(806, 862), -.5); [bench(x, y, a) for x, y, a in ((604, 1000, .6), (640, 1016, -.6), (672, 882, 1.0), (690, 898, 1.0), (794, 872, .7), (818, 852, .7))]
c = D(680, 890); cyl('gran1', X(c[0]), Z(c[1]), YG(*c) - .2, YG(*c) + .5, 1.9, n=14); tree(*c, 'round', 1.2)
# 주차한 차
for i in range(9):
    if i in (3, 6): continue
    a = np.array(D(721 + 46 * i / 8.6, 613 + 56 * i / 8.6)); car(*a, radians(-38))
for x, y, a in ((858, 757, 60), (872, 755, 60), (892, 764, 20), (690, 800, 40), (716, 846, -25), (776, 838, -38), (812, 888, -35), (590, 966, -35), (586, 1030, 50), (642, 700, 50), (606, 640, -40), (720, 948, 50), (722, 1000, -40)): car(*D(x, y), radians(a))
for x, y, a in ((505, 600, 84), (509, 622, 84), (513, 660, 84), (508, 700, -84), (506, 726, -84), (400, 512, 10), (378, 512, 6), (420, 990, 10), (445, 996, 10), (444, 912, 100), (456, 626, 90), (470, 626, 90), (406, 806, 100), (412, 1090, 6), (440, 1094, 6), (464, 1140, 0), (464, 1160, 0)): car(*D(x, y), radians(a))
# 나무: 둘레 비탈과 동 사이
wb = RZ.difference(RZ.buffer(-13)); K_ = ('round', 'round', 'ginkgo', 'pine', 'maple')
scatter(wb.intersection(G_((470, 440), (690, 440), (600, 800), (620, 1060), (470, 1140))), 46, K_, 9.5, (.9, 1.25), 2.6); scatter(wb.intersection(G_((700, 440), (1160, 440), (1160, 900), (700, 1140))), 44, K_, 10, (.8, 1.1), 2.6); scatter(RZ.buffer(-13), 46, K_, 11, (.75, 1.05), 2)
for g_ in _west_ if '_west_' in globals() else []: scatter(g_, 8, ('round', 'pine'), 10)
for g_ in [q for q in BLOCKS if q.centroid.x < D(300, 0)[0]]: scatter(g_, 10, ('round', 'pine', 'ginkgo'), 10, (.9, 1.2), 2.5)
for i in range(70):
    s_ = _q.random() * RZ.length; c = RZ.buffer(-3.4); c = max(geoms(c), key=lambda q: q.area).exterior.interpolate(s_ / RZ.length, normalized=True); P = (c.x, c.y); NOT.distance(Point(P)) > 1.2 and Point(P).distance(Point(D(700, 545))) > 14 and bush(*P, _q.uniform(.7, 1.0))
[lamp(*D(x, y)) for x, y in ((672, 640), (648, 780), (690, 912), (760, 740), (826, 800), (900, 850), (770, 962), (700, 1018), (600, 950), (600, 1050), (560, 1010), (652, 860))]
# 골목 전봇대·전깃줄
def pole(p, h=8.5): x, z = X(p[0]), Z(p[1]); g = YG(*p); cyl('paint', x, z, g - .3, g + h, .16, .11, 6, '#a9a9a4', False); bar('paint', (x - .8, g + h - .6, z), (x + .8, g + h - .6, z), .08, '#8a8a86'); return (x, g + h - .5, z)
for r_, sd, st in ((R_51, 'left', 52), (R_C4, 'left', 40)):
    l = r_.line.parallel_offset(r_.w / 2 + r_.sw - .35, sd); V = []
    for t in np.arange(12, l.length - 8, st):
        p = l.interpolate(t).coords[0]; bad = min((q.line.distance(Point(p)) - q.w / 2 for q in ROADS if q is not r_), default=9) < 1 or min(a.distance(Point(p)) - b_ for a, b_ in KEEP) < 0
        V.append(None if bad else pole(p))
    for a, b_ in zip(V, V[1:]):
        if a and b_: [bar('paint', tuple(np.array(a) + (0, -.3 * k, 0)), tuple((np.array(a) + b_) / 2 + (0, -.55 - .3 * k, 0)), .035, '#2e2e30') or bar('paint', tuple((np.array(a) + b_) / 2 + (0, -.55 - .3 * k, 0)), tuple(np.array(b_) + (0, -.3 * k, 0)), .035, '#2e2e30') for k in (0, 1)]
_sg = lambda line, pt: 1 if line.parallel_offset(5, 'left').distance(Point(D(*pt))) < line.parallel_offset(5, 'right').distance(Point(D(*pt))) else -1
# 큰길 보도 난간(금호사거리 둘레와 남문 동쪽)
curb(R_G.line, (12.5 + .6) * _sg(R_G.line, (430, 900)), lambda x, y: 930 < y < 1130 and int(y // 22) % 5, 'rail', 3.0)
curb(R_D.line, (15 + .6) * _sg(R_D.line, (700, 900)), lambda x, y: (380 < x < 470 or 740 < x < 1030) and int(x // 24) % 6, 'rail', 3.0)
# 갈림길 모퉁이에서 게임 보도가 비는 자리를 보도블록으로 받친다
_ln = lambda l, h: l.buffer(h); _ca = unary_union([_ln(l, w / 2 + .1) for q in ROADS for (l, _), (w, _s) in zip(q.parts, q.W)] + [_ln(l, h - (6 if h > 20 else 2)) for l, h in LY.KEEP]); _wk = unary_union([_ln(l, h - .3) for q in ROADS for l, h in q.parts] + [_ln(l, h - .3) for l, h in LY.KEEP])
for J, b_ in ((D(*JX), 48), (D(*JK), 24), (D(*JP), 26), (D(*JA), 26), (D(*J4), 15), (D(*J5), 15), (D(*JE), 34), (D(*JG), 28), (M55, 22), (N57, 16), (JF, 15)):
    z9 = Point(J).buffer(b_); c9 = _ca.intersection(z9.buffer(8)).buffer(3.2).buffer(-3.2)
    for g_ in geoms(_wk.intersection(z9).difference(c9).difference(SITE.buffer(-.1)).difference(OTH), .4): [flat_('paver', c, 0, None, lambda x, z: Y(float(outer(x, z)[0]) + .43)) for c in cells(g_, 4)]

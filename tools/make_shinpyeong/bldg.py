# 건물들 (build.py가 이어서 돌린다). 높이 단위는 실제 m, px = 스카이뷰
# ══ 땅·광장·주차장 ══
PART[0] = '광장'; ground()
# 갈림길 입구에서 게임 도로·보도가 비는 자리를 받친다: 보도는 게임 보도 바로 밑, 찻길은 게임 찻길 바로 밑에 깔아 빈 곳에서만 보인다
_kc = [(KEEP[0][0], 8), (KEEP[1][0], 18), (KEEP[2][0], 24), (KEEP[3][0], 12), (KEEP[4][0], 6)]; _car = unary_union([r.line.buffer(r.w / 2, cap_style=2) for r in ROADS] + [l.buffer(w) for l, w in _kc]); _rim = BOUND.difference(SITE.buffer(-.1)); _jn = unary_union([Point(p).buffer(q) for p, q in ((JE, 34), (N1, 30), (J3, 26), (M1, 34), (M2, 26), (J1, 13), (J2, 13))])
for q in geoms(_rim.difference(_car).intersection(_jn), .2): [flat_('paver', c, 0, None, lambda x, z: Y(float(outer(x, z)[0]) + .4)) for c in cells(q, 5)]
_al = RD['맥스타일 동쪽길'].line; _st = substring(_al, _al.length - 34, _al.length).buffer(4.2, cap_style=2).difference(LineString(MJ).buffer(12)).difference(LineString(MJN).buffer(6))      # 맥스타일 동쪽길 입구: 턱을 넘는 높인 찻길(실제로도 노란 줄 고원식 횡단보도)
for q in geoms(_st, .2): [flat_('asphalt', c, 0, None, lambda x, z: Y(float(outer(x, z)[0]) + .5)) for c in cells(q, 4)]
for q in geoms(_rim.intersection(Point(M1).buffer(34)).difference(_st).difference(LineString(MJ).buffer(12)).difference(LineString(MJN).buffer(6)), .2): [flat_('paver', c, 0, None, lambda x, z: Y(float(outer(x, z)[0]) + .43)) for c in cells(q, 4)]
for q in geoms(BOUND.intersection(SITE.buffer(4.2).union(LineString([(-1823, -2391), (-1819.3, -2387.3), (-1814.5, -2384.5)]).buffer(3))).difference(SITE.buffer(-.1)).intersection(Point(M1).buffer(48)).difference(_st), .2): [flat_('paver', c, 0, None, lambda x, z: Y(float(outer(x, z)[0]) + .4)) for c in cells(q, 3)]      # 모퉁이 보도 안쪽 빈 조각
for i in range(5):                                      # 노란 줄
    p, q = [np.array(_al.interpolate(_al.length - 26 + o).coords[0]) for o in (0, .8)]; d = (q - p) / np.hypot(*(q - p)); n = np.array((-d[1], d[0])); m = p + n * (i - 2) * 1.6; flat_('paint', Polygon([m - n * .4 - d * 2, m + n * .4 - d * 2, m + n * .4 + d * 2, m - n * .4 + d * 2]), 0, '#d8a22c', lambda x, z: Y(float(outer(x, z)[0]) + .53))
def lines(P, n, a0, a1, d):                             # 주차 칸 흰 줄: 앞선 P[0]→P[1], 깊이 d(px)
    p, q = map(np.array, P)
    for i in range(n + 1): v = p + (q - p) * i / n; a, b_ = D(*v), D(v[0], v[1] + d); u = .06 * S; flat_('paint', Polygon([(a[0] - u, a[1]), (a[0] + u, a[1]), (b_[0] + u, b_[1]), (b_[0] - u, b_[1])]), 0, '#e8e8e4', lambda x, z: YG(x, z) + .03)
def cars(P, n, skip=()):
    p, q = map(np.array, P)
    for i in range(n):
        if i not in skip: v = p + (q - p) * (i + .5) / n; car(*D(*v), pi / 2 if _q.random() < .5 else -pi / 2)
for P, d, n, c0, sk in ((((1266, 764), (1338, 760)), 30, 5, 779, ()), (((1457, 736), (1604, 729)), 32, 10, 750, (3,)), (((1652, 704), (1796, 700)), 26, 9, 715, (1, 6)), (((1310, 822), (1434, 818)), 30, 8, 835, (3,)), (((1470, 818), (1556, 816)), 30, 6, 833, ())):
    lines(P, n, 0, 1, d); cars(((P[0][0], c0 + (P[0][1] - P[1][1]) / 2), (P[1][0], c0 - (P[0][1] - P[1][1]) / 2)), n, sk)
def booth(px, py, a=0):                                 # 요금정산소
    f = Fr(*D(px, py), a); y = YG(*D(px, py)); box3('paint', f, -1.1, 1.1, -.9, .9, y, y + 1.0, '#dfe0dc'); box3('paint', f, -1.05, 1.05, -.85, .85, y + 1.0, y + 2.1, '#3c4a50', 'nsew'); box3('paint', f, -1.25, 1.25, -1.05, 1.05, y + 2.1, y + 2.55, '#eceae6', 'nsewtb'); [box3('paint', f, s * 1.08 - .06, s * 1.08 + .06, t * .88 - .06, t * .88 + .06, y, y + 2.1, '#d8a82c', 'nsew') for s in (-1, 1) for t in (-1, 1)]
booth(1640, 752); booth(1448, 834)
def upine(px, py, h=8.5):                              # 가지가 층층이 퍼진 가로수 소나무
    p = D(px, py)
    if not SITE.buffer(-1).contains(Point(p)): return
    x, z, y = X(p[0]), Z(p[1]), YG(*p); a = _q.uniform(0, 6); q = [(x, y - .2, z), (x + .25 * cos(a), y + h * .4, z + .25 * sin(a)), (x - .2 * cos(a), y + h * .72, z + .3 * sin(a)), (x, y + h * .95, z)]; [bar('paint', u, v, .3 - i * .07, '#94614a') for i, (u, v) in enumerate(zip(q, q[1:]))]
    for i, (t, r) in enumerate(((.55, 1.5), (.62, 1.25), (.72, 1.3), (.8, 1.0), (.9, 1.05), (.99, .8))): b_ = a + i * 2.4; o = r * .8 if i < 5 else 0; blob(x + o * cos(b_), y + h * t, z + o * sin(b_), r, .42, r, _q.choice(['#5d7d42', '#547640', '#67864a'])); bar('paint', (x, y + h * t - .3, z), (x + o * cos(b_), y + h * t, z + o * sin(b_)), .08, '#94614a')
# 소나무(장충단로·마장로 쪽), 은행나무(마장로1길). 시야를 가리지 않게 성기게
for p in ((752, 600), (756, 670), (757, 742), (752, 822), (798, 938), (878, 992), (950, 1034), (1030, 1078), (1520, 1310)): upine(*p)
for p in ((1815, 640), (1818, 700), (1868, 1140), (1886, 1260), (1895, 1330)): tree(*D(*p), 'ginkgo', .8)
for p in ((1160, 835), (1200, 835), (1190, 890)): tree(*D(*p), 'round', .62)
for g in PLANTER:                                       # 돌 화단
    for w in ring(g)[0]: y = YG(*raw(w.P(w.L / 2, 0, 0))); w.box('gran', -.05, w.L + .05, -.3, .05, y - .3, y + .5, None, 'frltk')
    c = g.representative_point(); [bush(c.x + _q.uniform(-2, 2), c.y + _q.uniform(-7, 7), .7) for _ in range(7)]
# 지하철 환기구·엘리베이터(신평화 서쪽), 화단 앞 유리 난간
f = [w for w in RW(G_((740, 468), (760, 468), (762, 545), (742, 545)))]; y = YG(*D(750, 505)); [(w.face('louv', 0, w.L, 0, y - .3, y + 3.0), w.box('paint', -.1, w.L + .1, -.2, .15, y + 3.0, y + 3.35, '#a9adb0', 'frltk')) for w in f]; flat_('paint', G_((740, 468), (760, 468), (762, 545), (742, 545)), y + 3.1, '#9da1a4')
# 쇼핑백 조형물
f = Fr(*D(893, 905), .5); y = YG(*D(893, 905)); [box3('paint', f, a - s, a + s, -s * .6, s * .6, y + h, y + h + s * 1.9, c) for a, s, h, c in ((-.4, .55, 0, '#3a6ab0'), (.7, .55, 0, '#e8d8b0'), (.2, .6, 1.05, '#f0b81c'), (-.6, .45, 2.2, '#5ac04a'), (.5, .5, 2.2, '#c8406a'), (.1, .55, 3.1, '#d8902c'), (.4, .45, 4.1, '#4ac0b0'))]
# 지하주차장 비탈(맥스타일 동쪽) 담
for a, b_ in (((1215, 858), (1215, 947)), ((1241, 947), (1241, 858))):
    w = Wall(D(*a), D(*b_)); y = [yg(w, 0, 0), yg(w, w.L, 0)]; w.box('gran', 0, w.L, -.15, .15, min(y) - .4, max(y) + 1.0, None, 'frltk')
f = Fr(*D(1236, 1052), 0)
for i in range(7): p = D(1234, 1000 + i * 15); cyl('gran', X(p[0]), Z(p[1]), YG(*p) - .1, YG(*p) + .75, .55, .6, 10); bush(*p, .55)
# 남평화 골목 아치
a, b_ = D(1006, 545), D(1034, 582); y = max(YG(*a), YG(*b_)); n = 12; q = lambda i, h: (X(a[0]) + (X(b_[0]) - X(a[0])) * i / n, y + 5.2 + 1.5 * sin(pi * i / n) + h, Z(a[1]) + (Z(b_[1]) - Z(a[1])) * i / n)
for i in range(n): quadb('paint', q(i, 0), q(i + 1, 0), q(i + 1, 1.15), q(i, 1.15), '#2f62b0')
for p in (a, b_): cyl('paint', X(p[0]), Z(p[1]), YG(*p) - .2, y + 6.2, .28, n=8, col='#2f62b0')
_w = Wall(b_, a); _w = _w if _w.n[1] < 0 else Wall(a, b_)
for s in (1, -1): v = Wall(a, b_) if s > 0 else Wall(b_, a); v.sg('npha', v.L * .28, v.L * .72, .06, y + 6.62, y + 7.7)
for px, py, a, c in ((1806, 408, .3, '#2b2d30'), (1816, 414, .5, '#e9e9e6'), (1812, 430, .2, '#8a3038'), (1770, 408, 1.4, '#3a4a5a'), (1756, 408, 1.4, '#e9e9e6'), (1744, 408, 1.5, '#26282b')): scooter(px, py, a, c)
out('danji', 'ShinpyeongGround')
# ══ 신평화패션타운 ══
PART[0] = '신평화패션타운'; H0 = top0('sp'); H = H0 + 17.2; W_ = body(B['sp'], None, H, .9, 'groof')
N_, S_ = face_(W_, 'n'), face_(W_, 's', (1000, 534)); S2 = face_(W_, 's', (1600, 542)); WW = face_(W_, 'w', (796, 480)); EN, ES = face_(W_, 'e', (1773, 448)), face_(W_, 'e', (1799, 505)); NN = face_(W_, 'n', (1786, 468)); LV = [H0 + v for v in (6.9, 10.9, 14.9)]; A1 = H0 + 5.3
for w in W_:                                            # 1층 가게 위는 흰 판 + 가로 띠창
    y0 = min(yg(w, 0), yg(w, w.L)) - 1.2; m = 'spb' if w in (WW, ES) else 'spw'; w.face(m, 0, w.L, 0, y0, H + .9)
    if w in (N_, S_, S2): strips(w, 0, w.L, LV)
def rng(w, x0, x1, y): return sorted((so(w, x0, y), so(w, x1, y)))
def pillar(w, c, hw, y):                                # 갈색 기둥: 붉은 세로대, 둥근 창, 분홍 간판
    a, b_ = rng(w, c - hw, c + hw, y); m = (a + b_) / 2; w.box('spb', a, b_, 0, .3, A1, H + .7, None, 'frlt'); [disc(w, s, LV[j] + .5, .72, '#3f7478', .34) or disc(w, s, LV[j] + .5, .85, '#8a7a7c', .32) for s in (a + 1.5, b_ - 1.5) for j in range(3)]
    for i in range(7): s = m - 1.9 + i * .633; w.box('paint', s - .07, s + .07, .3, .62, A1 + .6, H + 3.4, '#8a2f36', 'frlk'); i < 6 and w.box('paint', s, s + .633, .5, .6, H + 3.25, H + 3.4, '#8a2f36', 'ftk') if i % 2 == 0 else None
    return a, b_, m
CS = ['alpago', 'danche', 'sambo', 'jingw', 'hana', 'lotto', 'semang', 'boram', 'hongmun', 'daesan', 'dongsin', 'hduni', 'hdss', 'yongmun', 'dain', 'hyerim', 'susan', 'hanyoung', 'aram', 'dongle']
shops(N_, 0, N_.L, 5.6, CS, aw='#2f6a55', sh=1.0, yt=A1, so_=.8, d=2.1, seed=1)
for c, k in ((1600, 'g3'), (1045, 'g5')):
    a, b_, m = pillar(N_, c, 29, 430); bill(N_, 'spp', m - 2.4, m + 2.4, H - 2.7, H + .9, .75, '#c8606a'); bd(N_, k, m - 3.4, m + 3.4, A1 - 1.55, A1 + .1, 1.0, True, O_) if 0 else bd(N_, k, m - 3.4, m + 3.4, A1 - 1.55, A1 + .1, 1.0, True, '#e8752a')
a, b_ = rng(N_, 1288, 1372, 432); m = (a + b_) / 2; N_.box('spb', a, b_, 0, .2, A1, H + .7, None, 'frlt'); fins(N_, a, b_, A1, H + .7, 1.2, .3, o=.2); bill(N_, 'spad2', m - 3.9, m + 3.9, A1 + 1.0, A1 + 11.4, .85); bd(N_, 'g4', m - 3.4, m + 3.4, A1 - 1.55, A1 + .1, 1.0, True, '#e8752a')
a, b_ = rng(N_, 796, 868, 434); N_.box('spb', a, b_, 0, .2, A1, H + .9, None, 'frlt'); fins(N_, a, b_, A1, H + .9, 1.15, .28, o=.2); tx_(N_, 'spcor', (a + b_) / 2, H - 4.6, 2.2, .72); bd(N_, 'cu', b_ - 9, b_ - .1, A1 - 1.35, A1 - .05, .98, True, '#5a2f8a')
a, b_ = rng(N_, 1072, 1156, 432); N_.box('spw', a, b_, -8, .06, H + .8, H + 4.2, None, 'frltk'); tx_(N_, 'spbig', (a + b_) / 2, H + 1.6, 2.1, .2); bill(N_, 'mgs', (a + b_) / 2 - 5.2, (a + b_) / 2 + 5.2, H - 1.05, H + .65, .16, '#b9b5bc')
a, b_ = rng(N_, 925, 990, 433); N_.box('paint', a, b_, .06, .1, H - 1.0, H + .85, '#8f8c94', 'f')       # 색유리 조각 장식
for i in range(26): s = a + (b_ - a) * (i + .5) / 26; t = .85; u = _q.uniform(0, 6); tri('paint', *[N_.P(s + t * cos(u - 2.09 * j), .14, H - .08 + t * .8 * sin(u - 2.09 * j)) for j in range(3)][::1], ((0, 0),) * 3, _q.choice(['#e8b83a', '#3a8a9a', '#c8503c', '#e9e6e0', '#4a7ab0']))
for i in range(12): s = N_.L * (i + .5) / 12; proj(N_, 'spy', s, A1 + .15, 1.15, .2, '#f0b51f')
proj(N_, 'spne', .3, A1 + 1.6, 10.4, .15, '#f09a24')
# 서쪽(장충단로) 면: 갈색 판 + 은색 살, 큰 주황 간판, 회색 빈 광고판
w = WW; L = w.L; fins(w, 0, L, A1, H + .9, 1.15, .28); w.box('spv_', 0, L, .05, .1, H - 3.4, H + .9, None, 'f'); m = L * .36; [w.box('paint', m - 1.75, m + 1.75, .4, .6 + .12 * i, H - 5.2 + .2 * i, H + 1.4 - .2 * i, O_ if 0 else '#e07a3a', 'frltb') for i in range(2)]; w.sg('spv', m - 1.5, m + 1.5, .76, H - 4.7, H + 1.0); w.box('paint', L * .1, L * .92, .4, .5, A1 + 1.2, H - 5.6, '#c9cbce', 'frltb'); w.face('spb', L * .115, L * .905, .52, A1 + 1.35, H - 5.75); band(w, 'strip', L * .62, L * .9, A1 + 1.6, A1 + 3.4, .55, 2)
shops(w, 0, L, 5.2, ('cu', 'g6', 'g7'), ('sf_blk', 'stall1', 'stall0'), ['#4a5058', '#4a5058', '#d8508a'], sh=1.0, yt=A1, so_=.8, seed=2); f = Fr(*raw(w.P(L * .8, 1.6, 0)), 0)
# 남쪽(뒷길) 면
a, b_ = rng(S_, 796, 868, 534); S_.box('spb', a, b_, 0, .2, A1, H + .9, None, 'frlt'); fins(S_, a, b_, A1, H + .9, 1.15, .28, o=.2); m = a + 3.4
for i in range(7): s = m - 1.9 + i * .633; S_.box('paint', s - .07, s + .07, .6, .95, H - 6, H + 2.6, '#a8323c', 'frlk')
bill(S_, 'spo', m - 2.5, m + 2.5, H - 2.9, H + .9, 1.05, '#c8602a'); bill(S_, 'spad3', m - 2.6, m + 3.2, A1 + .8, H - 4.6, .8)
f = Fr(*raw(S_.P(2.6, 1.7, 0)), 0); y = yg(S_, 2.6); box3('paint', f, -1.9, 1.9, -1.2, 1.2, y, y + 2.5, '#4a5a62'); box3('paint', f, -2, 2, -1.3, 1.3, y + 2.5, y + 3.3, '#2f6fb0'); p, q = f(-1.9, 1.33, 0), f(1.9, 1.33, 0); sign('mga', (p[0], p[2]), (q[0], q[2]), y + 2.55, y + 3.25, 0)
shops(S_, 0, 6, 6, ('mga',), ('sf_grey',), None, 2.9, .9, A1 - .2, .5, seed=12); shops(S_, 6, S_.L, 5.4, ('g8', 'any', 'dongle', 'susan', 'boram', 'yongmun', 'hanyoung'), aw=['#d8508a', '#d8508a', '#2f6a55', '#c8b04a'], sh=.9, yt=A1 - .2, so_=.6, d=1.5, seed=3); shops(S2, 0, S2.L, 5.8, ('hdss', 'hongmun', 'samsin', 'aram'), aw=['#3a5a8a', '#2f6a55'], sh=.9, yt=A1 - .2, so_=.5, d=1.2, seed=4)
for x0, x1, yy in ((880, 1080, 517), (1090, 1340, 515), (1400, 1600, 535)): p, q = D(x0, yy), D(x1, yy); [bar('paint', (X(p[0]), H + 1.2 + .5 * i, Z(p[1])), (X(q[0]), H + 1.2 + .5 * i, Z(q[1])), .45, '#c9cbcc') for i in range(2)]
# 동쪽(마장로1길) 면
w = EN; m = w.L / 2; w.face('spv_', 0, w.L, .04, A1, H + .9)
for i in range(7): s = m - 1.9 + i * .633; w.box('paint', s - .07, s + .07, .1, .45, A1 + .5, H + 4.6, '#8a3a34', 'frlk')
bill(w, 'spp', m - 2.4, m + 2.4, H - 2.6, H + .9, .6, '#c8606a'); shops(w, 0, w.L, 4.6, ('any', 'samsin'), aw='#6a4a44', sh=1.1, yt=A1, so_=.8, seed=5)
NN.face('spv_', 0, NN.L, .05, A1, H + 3.4); NN.back('spv_', 0, NN.L, -.3, H, H + 3.4)
w = ES; L = w.L; w.face('spb', 0, L, .02, H, H + 3.4); w.back('spb', 0, L, -.3, H, H + 3.4); w.top('paint', 0, L, -.3, .4, H + 3.4, '#a9a7a6'); fins(w, 0, L, A1 + 2.6, H + 3.4, .75, .4); bill(w, 'spad1', L * .12, L * .74, A1 + 2.9, H - 1.9, .62); bill(w, 'sdir', L * .1, L * .9, A1 + .1, A1 + 2.5, .5); shops(w, 0, L, 4.4, ('jeils', 'g1', 'mgs'), aw=['#2f6a55', '#2f6a55', '#1f6a50'], sh=1.1, yt=A1, so_=.8, seed=6); bd(NN, 'g2', .1, NN.L - .1, A1 - 1.3, A1 + .1, .7, True, '#e8752a')
c = D(1790, 505); cx, cz = X(c[0]), Z(c[1]); cyl('paint', cx, cz, H - 2.6, H + 5.2, 2.5, n=22, col='#e5808a', cap=False); [bar('paint', (cx + 2.52 * cos(t), H - 2.6, cz + 2.52 * sin(t)), (cx + 2.52 * cos(t), H + 5.2, cz + 2.52 * sin(t)), .05, '#c8606a') for t in np.linspace(0, 2 * pi, 23)[:-1]]
csign('spcyl', cx, cz, 2.66, -.1, 5.2, H + .1, 2.7); cyl('paint', cx, cz, H + 5.2, H + 5.6, 4.1, n=24, col='#b9822c'); cyl('paint', cx, cz, H + 5.3, H + 5.0, 4.1, 2.4, n=24, col='#8f6420', cap=False); [bar('paint', (cx + 2.2 * cos(t), H + 5.5, cz + 2.2 * sin(t)), (cx + 2.8 * cos(t), H + 6.8, cz + 2.8 * sin(t)), .22, '#c8963a') for t in np.linspace(0, 2 * pi, 13)[:-1]]; cyl('paint', cx, cz, H + 6.7, H + 7.9, 2.9, 3.7, n=24, col='#c08a30')
# 옥상 구조물(스카이뷰)
for P, h, m, r_ in ((((884, 456), (955, 456), (955, 499), (884, 499)), 3.4, 'shp', 'groofc'), (((1160, 456), (1195, 456), (1195, 508), (1160, 508)), 2.6, 'shp', 'jegl'), (((1196, 462), (1266, 462), (1266, 506), (1196, 506)), 3.4, 'epw', 'groofc'), (((1425, 450), (1493, 450), (1493, 493), (1425, 493)), 3.2, 'epw', 'groofc'), (((1386, 492), (1438, 492), (1438, 540), (1386, 540)), 2.6, 'epw', None), (((1668, 448), (1736, 448), (1736, 490), (1668, 490)), 3.0, 'epw', 'blroof2'), (((1300, 450), (1345, 450), (1345, 478), (1300, 478)), 1.6, 'epw', 'groofc')): rbox(P, H, h, m, None, r_)
for x0, x1, yy, d in ((1050, 1085, 485, 18), (1160, 1280, 447, 10), (1410, 1630, 446, 10), (1300, 1390, 487, 10)): rbox(((x0, yy), (x1, yy), (x1, yy + d), (x0, yy + d)), H, .9, 'paint', '#d8d6cf')
for p in ((973, 470), (989, 470), (1514, 469), (1529, 469)): vent(*p, H, 0, 2.4)
# Yogo
PART[0] = 'Yogo 건물'; y0 = top0('yogo'); Hy = y0 + 14.2; W_ = body(B['yogo'], 'conc', Hy, .5, 'groofc'); w = face_(W_, 'e'); L = w.L; w.box('paint', 0, L, 0, .3, y0 + 3.8, Hy + .5, '#d8532c', 'frltb'); [w.pic('w_ava', L * .09, L * .91, .34, y0 + a, y0 + b_, 1) for a, b_ in ((4.4, 7.0), (7.8, 10.3), (11.0, 13.4))]; tx_(w, 'yogo', L * .55, y0 + 7.7, 1.75, .5); w.pic('stall2', .1, L - .1, .06, yg(w, L / 2) - .1, y0 + 3.0, 1); awn(w, -.2, L + .2, y0 + 2.8, 2.0, '#b8404c', .8); w.box('paint', 0, L, .2, .3, Hy + .5, Hy + 1.3, '#26282b', 'k'); [bar('paint', w.P(0, .1, Hy + h), w.P(L, .1, Hy + h), .07, '#2b2d30') for h in (.9, 1.3)]
out('sp', 'ShinpyeonghwaFashionTown', D(1290, 485))
# ══ 남평화상가 · 벽화 건물 · Sh수협은행 ══
PART[0] = '남평화상가'; y0 = top0('np'); H = y0 + 16.5; W_ = body(B['np'], 'npt', H, .8, 'groof'); FS = [w for w in W_ if w.n[1] > .75]; WS = [w for w in W_ if w.n[0] < -.6]; NW_ = face_(W_, 'n'); EE = face_(W_, 'e')
for w in FS + [w for w in W_ if w not in FS and w.n[1] > .3]:
    w.pic('npm', 0, w.L, .05, y0 + 4.6, y0 + 12.4, max(1, round(w.L / 24))); w.box('npd', 0, w.L, 0, .15, y0 + 12.4, H + .8, None, 'f') if w is not FS[0] or 1 else 0; awn(w, 0, w.L, y0 + 3.6, 2.2, _q.choice(['#2a8a90', '#2f6a9a']), .7); shops(w, 0, w.L, 5.0, ('npbag', 'npk'), ('stall2', 'stall0'), None, 2.6, .9, y0 + 4.4, .5, seed=8); w.box('paint', -.3, w.L + .3, -1.5, 1.6, H + 1.5, H + 1.8, '#b9bdbb', 'frltbk'); [bar('paint', w.P(s, -.1, H + .7), w.P(s, -.1, H + 1.5), .2, '#8f9391') for s in np.arange(1, w.L, 4)]
w = max(FS, key=lambda w: w.L); L = w.L; a = so(w, 1090, 762) + 0; bill(w, 'nphb', 1.0, 10.0, H - 3.4, H + .5, .4, '#1d1f22'); tx_(w, 'npw', L * .58, y0 + 7.3, 4.2, .25); bd(w, 'npg', L * .3, L * .52, y0 + 3.5, y0 + 4.8, .9); w = max(FS, key=lambda w: w.a[0]); w.box('paint', w.L - 3.4, w.L - .3, 0, .5, y0 + 4.0, H - .2, '#c9cccd', 'frltb'); w.sg('nphv', w.L - 3.25, w.L - .45, .56, y0 + 4.2, H - .4)
for w in WS: band(w, 'strip', .3, w.L - .3, y0 + 5.0, y0 + 11.5, .06, max(1, w.L / 7)); shops(w, 0, w.L, 5.2, ('npk',), ('sf_grey', 'stall0'), '#d8503c', 2.7, .9, y0 + 4.5, .5, seed=9)
strips(NW_, 1, NW_.L - 1, [y0 + v for v in (6.2, 10.0, 13.6)], 1.2, 'strip'); shops(NW_, 0, NW_.L, 5.0, (), ('stall0', 'stall2', 'sf_grey'), ['#d8508a', '#4a6a8a', '#c8b04a'], 2.6, .4, y0 + 3.4, .4, 1.4, seed=10)
for P, h, m, r_ in ((((1122, 575), (1238, 572), (1238, 622), (1127, 627)), 2.6, 'epw', 'blroof2'), (((1239, 572), (1308, 570), (1308, 620), (1240, 623)), 2.6, 'epw', 'jew_'), (((1232, 662), (1336, 660), (1340, 736), (1235, 722)), 2.4, 'epw', 'jew_'), (((1072, 700), (1110, 700), (1110, 736), (1073, 736)), 2.2, 'paint', None)): rbox(P, H, h, m, '#5a4f48' if m == 'paint' else None, r_)
for p in ((1181, 724), (1203, 723)): cyl('paint', X(D(*p)[0]), Z(D(*p)[1]), H, H + 1.8, 1.3, n=14, col='#5a9ad0')
[vent(*p, H, 0, 2.6) for p in ((1320, 616), (1322, 646))]
PART[0] = '벽화 건물'; y0 = top0('ep'); H = y0 + 19.5; W_ = body(B['ep'], 'epw', H, .9, 'bpm'); w = max((v for v in W_ if v.n[1] > .75), key=lambda v: v.L); L = w.L; w.face('epm', 0, L, .05, yg(w, L / 2) - .8, H + .9, ((0, 1), (1.35, 1), (1.35, 0), (0, 0)))
rbox(((1493, 569), (1596, 563), (1605, 712), (1498, 718)), H, 5.6, 'epw', None, 'bpm'); _r = RW(G_((1493, 569), (1596, 563), (1605, 712), (1498, 718))); [louvs(v, .6, v.L - .6, [H + 4.0], 1.1, 3.4, .5) for v in _r]
for i, s in enumerate((.3, .55, .8)): w.pic('w_dark', L * s, L * s + 1.7, .09, y0 + 1.2, y0 + 3.4, 1); i < 2 and w.pic('w_dark', L * (s - .12), L * (s - .12) + 1.6, .09, y0 + 13.6, y0 + 15.4, 1)
s0, s1 = 2.0, 9.0                                       # 바깥 계단: 층마다 꺾인다
for i in range(5):
    a, b_, o0, o1 = (s0, s1, 0, 1.3) if i % 2 == 0 else (s1, s0, 1.3, 2.6); ya, yb = y0 + .2 + i * 3.5, y0 + .2 + (i + 1) * 3.5
    for o in (o0 + .05, o1): quadb('paint', w.P(a, o, ya - .2), w.P(b_, o, yb - .2), w.P(b_, o, yb + .95), w.P(a, o, ya + .95), '#5f656c')
    quadb('paint', w.P(a, o1, ya), w.P(b_, o1, yb), w.P(b_, o0, yb), w.P(a, o0, ya), '#8f9499', '#c9c4b4'); m0, m1 = (s1, s1 + 1.6) if i % 2 == 0 else (s0 - 1.6, s0); w.box('paint', m0, m1, 0, 2.6, yb - .3, yb, '#8f9499', 'frltb'); w.box('paint', m0, m1, 2.5, 2.6, yb, yb + .95, '#5f656c', 'frltk')
b1 = Wall(D(1446, 733), D(1612, 723)); b1 = b1 if b1.n[1] > 0 else Wall(D(1612, 723), D(1446, 733)); y = min(yg(b1, 0), yg(b1, b1.L)); b1.box('expc', 0, b1.L, -.12, .12, y - .4, y + 1.0, None, 'frltk'); [bar('paint', b1.P(0, 0, y + h), b1.P(b1.L, 0, y + h), .06, '#8ac04a') for h in (1.15, 1.6, 2.05)]; [bar('paint', b1.P(q, 0, y + 1), b1.P(q, 0, y + 2.1), .07 if n % 5 else .16, '#8ac04a') for n, q in enumerate(np.arange(.1, b1.L, .5))]; [b1.sg('pkw', b1.L * t, b1.L * t + 1.4, .16, y + .12, y + .98) for t in (.1, .35, .6, .85)]
PART[0] = 'Sh수협은행 건물'; y0 = top0('sh'); H = y0 + 13.4; W_ = body(B['sh'], 'shp', H, .5, 'groofc'); w, v = face_(W_, 's'), face_(W_, 'e')
for u in W_:
    u.box('paint', 0, u.L, 0, .06, H - 1.6, H + .5, '#3a3f7a', 'f')
    if u.L > 6: n = max(2, int(u.L // 4.6)); [u.pic('w_ava', u.L * (i + .5) / n - 1.5, u.L * (i + .5) / n + 1.5, .06, y0 + h, y0 + h + 1.25, 1) for i in range(n) for h in (5.4, 9.0)]
for u in (w, v): u.box('dkst', 0, u.L, 0, .25, y0 - .8, y0 + 3.9, None, 'frlt'); n = max(1, round(u.L / 5)); [u.pic('sf_blk', u.L * i / n + .4, u.L * (i + 1) / n - .4, .3, yg(u, u.L * (i + .5) / n), y0 + 2.9, 1) for i in range(n)]; u.box('paint', -.3, u.L + .3, -.4, 1.3, H + 1.8, H + 1.92, '#b4cfcc', 'frltbk'); [bar('paint', u.P(s, 0, H + .4), u.P(s, 1.1, H + 1.8), .1, '#c9d0d0') for s in np.arange(.5, u.L, 2.4)]
bd(w, 'shb', w.L * .3, w.L * .72, y0 + 3.0, y0 + 4.5, .5); bd(v, 'shb', .1, v.L * .55, y0 + 3.0, y0 + 4.1, .5); bd(v, 'gs', v.L * .62, v.L * .98, y0 + 3.0, y0 + 4.1, .5); proj(v, 'shv', v.L - .8, y0 + 8.6, 4.2, .15); proj(v, 'gsv', v.L - .8, y0 + 4.4, 4.0, .15); n_ = face_(W_, 'n'); bd(n_, 'bonga', .2, 3.4, y0 + 2.6, y0 + 3.4, .3); bd(n_, 'jinsu', 3.6, 6.8, y0 + 2.4, y0 + 3.2, .3)
out('np', 'Nampyeonghwa', D(1320, 655))
exec(open(os.path.join(HERE, 'bldg2.py'), encoding='utf8').read())

# 성동고(정보관·체육관·본관)와 신당초·보훈회관 (build.py가 이어서 돌린다)
def bldg(g, y, nf, m, f1=3.8, fh=3.5, win='w_sch', roof='whroof', par=.9, cap='#e4e3dd', wh=1.9, gap=.6, base=1.0, strip='#e6e2d8', skip=()):      # 층마다 띠창을 두른 학교 건물
    g = Polygon(g.exterior); H = f1 + fh * (nf - 1); W_ = mass(g, m, y - base, y + H, roof, par, cap)
    for i, w in enumerate(W_):
        if w.L < 3 or i in skip: continue
        for f in range(nf):
            y0 = y + (f1 + fh * (f - 1) if f else 0) + 1.0; n = max(1, round(w.L / 14)); u = w.L / n
            for j in range(n): a, b_ = j * u + gap, (j + 1) * u - gap; b_ - a > 1.4 and (band(w, win, a, b_, y0, y0 + wh, .05), strip and w.box('paint', a - .1, b_ + .1, 0, .09, y0 - .22, y0, strip, 'ft'))
    return W_, H
best = lambda W_, u, v: max(W_, key=lambda w: (w.n @ (lambda d: d / np.hypot(*d))(np.array(SR(u, v)) - SR(0, 0))) * min(w.L, 40) + (w.L > 6) * 5)      # (u,v) 쪽을 보는 넓은 벽
# ══ 정보관 ══ 부채꼴로 나뉜 둥근 건물
PART[0] = '성동고등학교'; C_ = SR(*GR.CN); cx, cz = X(C_[0]), Z(C_[1]); y = Y(TI); H = 15.4; PX = KP / S; A0_ = 13
def Pr(a, r_, h): t = radians(a + A0_); return (cx + r_ * PX * cos(t), h, cz + r_ * PX * sin(t))
def curve(m, r_, a0, a1, y0, y1, o=0, col=None, one=False, inn=False):      # 바깥(또는 안)을 보는 둥근 벽
    n = max(2, round(abs(a1 - a0) / 6)); A = np.linspace(a0, a1, n + 1); t = TX[m][1] if m in TX else (1, 1); R_ = r_ + (o / PX) * (-1 if inn else 1); L = lambda a: radians(a) * r_ * PX / t[0]
    for a, b_ in zip(A, A[1:]): p, q = (b_, a) if not inn else (a, b_); v0, v1 = (1, 0) if one else (-y0 / t[1], -y1 / t[1]); s = -1 if not inn else 1; quad(m, Pr(p, R_, y0), Pr(q, R_, y0), Pr(q, R_, y1), Pr(p, R_, y1), ((s * L(p), v0), (s * L(q), v0), (s * L(q), v1), (s * L(p), v1)), col)
def fan(m, r0, r1, a0, a1, h0, h1=None, col=None):      # 부채꼴 지붕(안 h0 → 바깥 h1)
    h1 = h0 if h1 is None else h1; n = max(2, round(abs(a1 - a0) / 6)); A = np.linspace(a0, a1, n + 1); t = TX[m][1] if m in TX else (1, 1); f = lambda v: (v[0] / t[0], v[2] / t[1])
    for a, b_ in zip(A, A[1:]): Q = [Pr(b_, r0, h0), Pr(b_, r1, h1), Pr(a, r1, h1), Pr(a, r0, h0)]; Q = Q if np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[2], Q[0]))[1] > 0 else Q[::-1]; quad(m, *Q, [f(v) for v in Q], col)
def rad(m, a, r0, r1, y0, y1): [quad(m, Pr(a, p, y0), Pr(a, q, y0), Pr(a, q, y1), Pr(a, p, y1)) for p, q in ((r0, r1), (r1, r0))]
for r_, a0, a1 in ((52, 138, 246), (70, 270, 360)):
    curve('obrick', r_, a0, a1, y - .6, y + H - 2.6); curve('gpan', r_, a0, a1, y + H - 2.6, y + H + .9); curve('conc', r_, a0, a1, y + H, y + H + .9, -.3, None, False, True) if 0 else None; fan('whroof', 21, r_, a0, a1, y + H); curve('obrick', 21, a0, a1, y - .2, y + H + .5, 0, None, False, True); [rad('obrick', a, 21, r_, y - .6, y + H + .9) for a in (a0, a1)]
    curve('gpan', r_, a0, a1, y + H, y + H + .9, .28, None, False, True); fan('paint', r_ - .28 / PX, r_, a0, a1, y + H + .9, None, '#e4e3dd')
    for f in range(4):
        h = y + [1.0, 4.9, 8.5, 12.95][f]; n = max(2, round((a1 - a0) / 27)); u = (a1 - a0) / n
        for j in range(n): curve('w_sch', r_, a0 + j * u + 2.2, a0 + (j + 1) * u - 2.2, h, h + (1.9 if f < 3 else 1.5), .06, None, True); curve('paint', r_, a0 + j * u + 1.8, a0 + (j + 1) * u - 1.8, h - .22, h, .1, '#e6e2d8')
    for a in np.arange(a0 + 4, a1 - 2, 9): p, q = Pr(a, r_ + .5, y + H - 2.4), Pr(a, r_ + 3.2, y + H + 1.4); bar('paint', p, q, .16, '#b8422e')
    R9 = r_ + 4.2; curve('paint', R9, a0, a1, y + H + 1.3, y + H + 1.75, 0, '#a9b8ae'); curve('paint', R9 - 6, a0, a1, y + H + 1.3, y + H + 1.75, 0, '#a9b8ae', False, True); fan('paint', R9 - 6, R9, a0, a1, y + H + 1.75, None, '#b4c2b8'); n = 24      # 떠 있는 고리 처마
    A = np.linspace(a0, a1, n + 1); [quad('paint', *[Pr(a, R9 - 6, y + H + 1.3), Pr(a, R9, y + H + 1.3), Pr(b_, R9, y + H + 1.3), Pr(b_, R9 - 6, y + H + 1.3)][::1], None, '#8f9c93') for a, b_ in zip(A, A[1:])]
# 안뜰 유리 고깔, 남쪽 파란 유리 부채
n = 16; [tri('bglass', Pr((i + 1) * 360 / n, 12.5, y + H - 1.5), Pr(i * 360 / n, 12.5, y + H - 1.5), (cx, y + H + 1.4, cz), ((0, 1), (.5, 1), (.25, 0))) for i in range(n)]; curve('gpan', 12.5, 0, 360, y - .2, y + H - 1.5)
fan('bglass', 21, 50, 0, 138, y + H - 1.2, y + 5.0); curve('cwg', 50, 0, 138, y - .4, y + 5.0); fan('whroof', 12, 21, 0, 360, y + 4.4); [rad('gpan', a, 21, 50, y - .4, y + 5) for a in (0, 138)]
for a in (45, 92): quad('paint', Pr(a + 1.4, 21, y + H - 1.12), Pr(a + 1.4, 50, y + 5.1), Pr(a - 1.4, 50, y + 5.1), Pr(a - 1.4, 21, y + H - 1.12), None, '#eef2f5')
# 정문 쪽 진회색 세로판 탑(위가 굽음)과 유리 계단실
ty = y + H + 3.6
for m, a0, a1, r_, h in (('dpan', 246, 259, 57, ty), ('cwg', 259, 270, 55, y + H + 1.2)): curve(m, r_, a0, a1, y - .6, h); fan('whroof', 18, r_, a0, a1, h - .3); [rad('dpan' if m == 'dpan' else 'gpan', a, 18, r_, y - .6, h) for a in (a0, a1)]; curve('gpan', 18, a0, a1, y, h, 0, None, False, True)
csign('sdhv', C_, 57 * PX + .1, radians(252.5 + A0_), 1.7, y + 6.0, 9.8); csign('info', C_, 52 * PX + .16, radians(222 + A0_), 4.6, y + 7.4 - 1.05 + .35, 1.0)
w = Wall(*[(lambda v: (v[0] * S + OX, v[2] * S + OZ))(Pr(a, 52.6, 0)) for a in (244, 231)]) if 0 else None
curve('dkst', 52, 226, 245, y - .4, y + 3.2, .12); curve('sf_grey', 52, 230, 241, y, y + 2.8, .18, None, True); curve('paint', 52, 226, 245, y + 3.2, y + 3.6, 1.4, '#4b5158'); fan('paint', 52, 52 + 1.4 / PX, 226, 245, y + 3.6, None, '#5a6068')
[box3('gpan', Fr(*SR(u, 50), -radians(13)), -2.8, 2.8, -1.0, 1.0, y + 7.4, y + 10.2, None, 'nstb') for u in (244,)]      # 본관으로 가는 구름다리
# ══ 체육관 ══
PART[0] = '성동고 체육관'; W_, H9 = bldg(GR.GYM, Y(TI), 3, 'bbrick', 5.6, 4.6, wh=1.6, strip='#d8c4a4', gap=1.6); H = H9; y = Y(TI); yt = y + H + .9
g = GR.GYM.buffer(1.3 * S, join_style=2); flat_('whroof', g, yt + .7); [(w.face('gpan', 0, w.L, 0, yt - .1, yt + .7), w.bot('paint', 0, w.L, -1.3, 0, yt - .1, '#9a9c98')) for w in ring(g)[0]]
for u in (91, 211): f = Fr(*SR(u, 151), -radians(13)); box3('paint', f, -1.0, 1.0, -10, 10, yt + .7, yt + 1.0, '#5f6a70', 'nsewt')
w = best(W_, -100, 0); [w.pic('signarch', w.L * t - 1.1, w.L * t + 1.1, .08, y + 10.9, y + 13.2) for t in (.2, .5, .8)]; lab(w, 'gymn', w.L * .5, y + H - .75, 1.1, .1); n_ = best(W_, 0, -100); lab(n_, 'gymn', n_.L * .8, y + H - .75, 1.1, .1)
s_ = best(W_, 0, 100); yy = Y(TM); [s_.pic('sf_grey', s_.L * t - 2.6, s_.L * t + 2.6, .1, yy, yy + 2.9, 1) for t in (.2, .5, .8)]; s_.box('gpan', s_.L * .1, s_.L * .9, 0, 1.6, yy + 3.1, yy + 3.4, None, 'frltb')
P9 = SQ9((87, 108), (110, 89), (130, 104), (152, 114), (87, 114)); mass(P9, 'gpan', y - .4, y + 8.4, 'whroof', .7); P9 = SQ9((174, 114), (198, 106), (216, 93), (221, 93), (221, 114)); mass(P9, 'gpan', y - .4, y + 8.4, 'whroof', .7)
# ══ 본관 ══
PART[0] = '성동고 본관'; y = Y(TM); A9, B9, W9, S9, E9 = GR.MAIN
bldg(A9, y, 4, 'obrick', base=3.6); bldg(W9, y, 3, 'obrick', gap=.3); bldg(E9, y, 3, 'obrick', gap=.3); bldg(S9, y, 4, 'obrick'); WB, HB_ = bldg(B9, y, 5, 'gpan', base=2.6, strip='#dadcd8', wh=1.5)
e = best(WB, 100, 0); L = e.L; e.pic('cwg', L * .28, L * .52, .12, y + 2, y + HB_ - .6, 1); tx_(e, 'sdh', L * .5, y + HB_ - .55, 1.35, .14); nn = max((w for w in WB if w.L > 8), key=lambda w: w.n @ (np.array(SR(0, -10)) - SR(0, 0))); tx_(nn, 'sdh', nn.L * .5, y + HB_ - .55, 1.35, .14)
f = Fr(*SR(372, 55), -radians(13)); box3('gpanel', f, -2.4, 2.4, -1.0, 2.2, y - .5, y + 17.2, None, 'nsewt'); f = Fr(*SR(300, 13), -radians(13)); box3('gpanel', f, -1.8, 1.8, -2.6, 1.0, y - 3.4, y + 16.4, None, 'nsewt'); f = Fr(*SR(366, 158), -radians(13)); box3('gpan', f, -2.2, 2.2, -4.0, 3.0, y + 13, y + 17, None, 'nsewt')
s_ = max((w for w in ring(S9)[0] if w.L > 20), key=lambda w: w.n @ (np.array(SR(0, 10)) - SR(0, 0))); [s_.pic('sf_grey', s_.L * t - 2.2, s_.L * t + 2.2, .09, y, y + 2.8, 1) for t in (.25, .7)]; s_.box('gpan', s_.L * .16, s_.L * .34, 0, 2.2, y + 3.0, y + 3.35, None, 'frltb'); s_.box('gpan', s_.L * .61, s_.L * .79, 0, 2.2, y + 3.0, y + 3.35, None, 'frltb')
f = Fr(*SR(303, 146), -radians(13)); box3('navyw', f, -3.4, 3.4, -2.2, 2.2, y + 15.4, y + 15.9, None, 'nsewt')
out('school', 'SeongdongHigh', SR(260, 110))
# ══ 신당초 ══
PART[0] = '신당초등학교'; y = Y(TS); g9 = Polygon(SQ9(*GR.EGG).exterior.coords)
cs = LineString(g9.exterior.coords); g9 = Polygon([cs.interpolate(t, normalized=True).coords[0] for t in np.linspace(0, 1, 33)[:-1]])      # 촘촘한 달걀꼴
H = 14.6; W_ = mass(g9, 'obrick', y - 1.2, y + H, 'whroof', .3, '#2f7a5e'); g8 = g9.buffer(.7 * S); [(w.box('paint', 0, w.L, -.7, 0, y + H - .7, y + H + .35, '#2f7a5e', 'fbt')) for w in ring(g8)[0]]; g7 = g9.buffer(-3); flat_('whroof', g7, y + H + .9); [w.face('whroof', 0, w.L, 0, y + H, y + H + .9) for w in ring(g7)[0]]
for w in W_: [(band(w, 'w_sch', 0, w.L, y + h, y + h + 1.9, .05, w.L / 6.4), w.box('paint', 0, w.L, 0, .1, y + h - .25, y + h, '#e6e2d8', 'ft')) for h in (1.0, 4.7, 8.2, 11.5)]
ce = g9.centroid; ang = atan2(SR(0, -40)[1] - SR(-40, 0)[1], SR(0, -40)[0] - SR(-40, 0)[0]); w = max(W_, key=lambda w: w.n @ np.array((.75, -.66))); lab(w, 'sds', w.L / 2, y + 7.15, .82, .5); w.box('paint', w.L / 2 - 1.0, w.L / 2 + 1.0, .1, .34, y + 12.0, y + 14.0, '#f4f4f0', 'frltb'); w.box('paint', w.L / 2 - .05, w.L / 2 + .05, .34, .37, y + 13.0, y + 13.75, '#26282b', 'f'); w.box('paint', w.L / 2, w.L / 2 + .55, .34, .37, y + 12.95, y + 13.05, '#26282b', 'f')
bldg(GR.SD_A, y, 4, 'obrick', gap=.05, cap='#2f7a5e', roof='bconc'); bldg(GR.SD_C, y, 4, 'obrick', cap='#2f7a5e'); bldg(GR.SD_B, y, 4, 'obrick', cap='#2f7a5e')
f = Fr(*SR(504, 262), -radians(13)); box3('gpanel', f, -2, 2, -3, 3, y + 10, y + 17, None, 'nsewt')
# 강당: 분홍 벽돌 + 은색 반원 지붕
PART[0] = '신당초 강당'; y = Y(TS - .4); Ha = 9.2; W_ = mass(GR.HALL, 'pbrick', y - .8, y + Ha, 'conc', 0)
f = Fr(*SR(452.5, 274), -radians(13)); hw, hl = 36.5 * PX, 57 * PX; n = 14; T9 = np.linspace(0, pi, n + 1); q = lambda t, b_: f(-hw * cos(t), b_, y + Ha + 5.4 * sin(t))
for a, b_ in zip(T9, T9[1:]): quad('corrg', q(a, hl + .5), q(b_, hl + .5), q(b_, -hl - .5), q(a, -hl - .5)); [tri('pbrick', *((q(a, s * hl), q(b_, s * hl), f(0, s * hl, y + Ha)) if s < 0 else (q(b_, s * hl), q(a, s * hl), f(0, s * hl, y + Ha))), ((0, 0), (.6, 0), (.3, 2))) for s in (-1, 1)]
for w in W_:
    L = w.L; k = 4 if L > 30 else 3; [w.pic('signarch', L * (i + .5) / k - 1.4, L * (i + .5) / k + 1.4, .06, y + 4.6, y + 7.6) for i in range(k)]; [w.box('paint', L * i / k - .2, L * i / k + .2, 0, .25, y - .5, y + Ha, '#b98572', 'frlt') for i in range(1, k)]; w.box('paint', 0, L, 0, .2, y + Ha - .5, y + Ha, '#e6e2d8', 'fbt')
w = best(W_, 0, 100); w.pic('sf_red', w.L * .38, w.L * .62, .08, y + .4, y + 3.2, 1)
out('sindang', 'SindangElementary', SR(552, 130))
# ══ 중구보훈회관 ══ 굽은 앞면, 옥상 뾰족보, 주황 네모, 1층 필로티
PART[0] = '중구보훈회관'; y = Y(TB); g = SQ9(*GR.BOH); H = 3.6 + 3.3 * 4; W_ = ring(g)[0]; P9 = ring(g)[1]
for w in W_:
    w.face('gpan', 0, w.L, 0, y + 3.4, y + H + .8); w.back('gpan', 0, w.L, -.25, y + H, y + H + .8); w.top('paint', 0, w.L, -.25, .03, y + H + .8, '#d4d6d3'); east = w.n @ np.array((.97, .22)) > .3
    [band(w, 'w_dark', .15, w.L - .15, y + 4.5 + 3.3 * f, y + 6.3 + 3.3 * f, .05) for f in range(4) if w.L > 2 and (east or f % 2 == 0)]
flat_('groof', Polygon(P9), y + H); gi = Polygon(P9).buffer(-1.6 * S); [w.face('w_low' if w.L > 2 else 'gpan', 0, w.L, 0, y - 1, y + 3.4, None) for w in ring(gi)[0]]; flat_('paint', Polygon(P9), y + 3.42, '#b5b7b4'); [quad('paint', V3(a, y + 3.4), V3(b_, y + 3.4), V3(b_, y + 3.42), V3(a, y + 3.42), None, '#b5b7b4') for a, b_ in zip(P9, P9[1:])]
for p in P9[::1]: q = Polygon(P9).buffer(-.5 * S).exterior.interpolate(Polygon(P9).buffer(-.5 * S).exterior.project(Point(p))).coords[0]; cyl('gpan', X(q[0]), Z(q[1]), y - 1, y + 3.4, .32, n=8)
w = max((w for w in W_ if w.L > 4), key=lambda w: w.n @ np.array((1, .1))); w.box('terra', w.L * .1, w.L * .9, 0, .5, y + 7.6, y + 13.6, None, 'frltb'); [w.box('paint', w.L * t - .3, w.L * t + .3, .5, .53, y + 8.4, y + 12.8, '#2f3a40', 'f') for t in (.28, .5, .72)]
w = max((w for w in W_ if w.L > 4), key=lambda w: w.n @ np.array((.6, .8)) * 1 + w.L * .01); tx_(w, 'boh', w.L / 2, y + 3.55, .72, .14)
for a, b_ in ((( 602, 104), (632, 172)), ((602, 150), (634, 178)), ((603, 190), (633, 176))): p, q = SR(*a), SR(*b_); bar('gpan', V3(p, y + H + .8), V3(q, y + H + 4.2), .5)
out('boh', 'BohunHall', SR(614, 150))

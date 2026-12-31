# 학교 둘레 담·운동장 선·나무, 골목 소품 (build.py가 이어서 돌린다)
def ebd(ok, off=.5): return edge_pts(B_SCH, off, lambda x, y: ok(*(lambda q: (float(q[0]), float(q[1])))(P_FS(*D(x, y)))))
hi = lambda P: [max(float(outer(*p)[0]) + .42, float(gha(*p)[0])) for p in P]
def wall2(P, m, h, top=None, th=.9, H=None):            # 양면 담 + 윗면
    H = hi(P) if H is None else H; fence(P, m, h, None, H); fence(P[::-1], m, h, None, H[::-1])
    for i in range(len(P) - 1):
        a, b_ = np.array(P[i]), np.array(P[i + 1]); u = (b_ - a) / max(1e-6, np.hypot(*(b_ - a))); n = np.array((-u[1], u[0])) * .16; q = [V3(a + n, Y(H[i]) + h), V3(b_ + n, Y(H[i + 1]) + h), V3(b_ - n, Y(H[i + 1]) + h), V3(a - n, Y(H[i]) + h)]; quad('paint', *q, None, top or '#d8d4ca'); quad('paint', *q[::-1], None, top or '#d8d4ca')
up = lambda P, h: [v + h * S for v in hi(P)]
# 90길 쪽: 벽화 담 + 연두 살 + 노란 난간
for c in ebd(lambda u, v: u < 84 and 0 < v < 338): wall2(c, 'mural_' if P_FS(*c[0])[1] > 60 or 1 else 'conc', 1.5); fence(c, 'lfence', 1.5, None, up(c, 1.5))
for c in ebd(lambda u, v: u < 84 and 204 < v < 336, 1.6): fence(c, 'wire', 5.5, '#4a8a5a', up(c, .6), .09, 3)
# 42길 쪽: 흰 담 + 연두 살 + 초록 그물
for c in ebd(lambda u, v: v > 300 and 84 <= u < 486): wall2(c, 'conc', .7); fence(c, 'lfence', 1.5, None, up(c, .7))
for c in ebd(lambda u, v: v > 300 and 84 <= u < 412, 1.6): fence(c, 'wire', 5.0, '#4a8a5a', up(c, .4), .09, 3)
for c in ebd(lambda u, v: v > 280 and 504 < u < 562): wall2(c, 'pbrick', .9); fence(c, 'lfence', 1.4, None, up(c, .9))
# 44길 쪽: 벽돌기둥 + 연두 살, 꼭대기는 방음벽
for c in ebd(lambda u, v: v < 0 and 104 < u < 372):
    wall2(c, 'mural_', 1.3); fence(c, 'lfence', 1.4, None, up(c, 1.3)); H = hi(c)
    for p, h in list(zip(c, H))[::3]: box3('obrick', Fr(*p, -radians(13)), -.24, .24, -.24, .24, Y(h) - .4, Y(h) + 2.9, None, 'nsewt')
_c = ebd(lambda u, v: v < 0 and 170 < u < 270, .25); _c and (lambda w: lab(w, 'mural', w.L / 2, Y(hi([_c[0][len(_c[0]) // 2]])[0]) + .1, 1.15, .12))(fw(_c[0][len(_c[0]) // 2 - 2], _c[0][len(_c[0]) // 2 + 3], SR(220, -90)))
for c in ebd(lambda u, v: v < 0 and 372 <= u < 498): wall2(c, 'mural_', 1.2); wall2(c, 'nwall', 4.8, '#8a8f8e', H=up(c, 1.2))
# 난계로 쪽
for a, b_ in ((498, 511), (528, 541)):
    for c in ebd(lambda u, v: v < 40 and a < u < b_): wall2(c, 'mural_', 1.2); fence(c, 'wire', 1.6, '#4a8a5a', up(c, 1.2), .07, 2)
for c in ebd(lambda u, v: u > 590 and 62 < v < 92): wall2(c, 'pbrick', .8); fence(c, 'wire', 1.6, '#4a8a5a', up(c, .8), .07, 2)
# 길가 노란 난간(차도 쪽)
for r_, s_, a, b_ in ((R_90, 'r', 60, 330), (R_44E, 'r', 90, 500), (R_42, 'l', 70, 470)):
    pt = SR(200, 150); o = r_.w / 2 + .25; L_l, L_r = r_.line.parallel_offset(o, 'left'), r_.line.parallel_offset(o, 'right'); l = L_l if L_l.distance(Point(pt)) < L_r.distance(Point(pt)) else L_r; c = []
    for t in np.arange(0, l.length, 3.0):
        p = l.interpolate(t).coords[0]; u, v = [float(q) for q in P_FS(*p)]; k = v if r_ is R_90 else u; good = a < k < b_ and not (r_ is R_42 and 485 < u < 505) and int(t // 48) % 5 != 4
        if good: c.append(p)
        elif len(c) > 1: fence(c, 'yrail', 1.05, None, [float(outer(*q)[0]) + .42 for q in c]); c = []
        else: c = []
    len(c) > 1 and fence(c, 'yrail', 1.05, None, [float(outer(*q)[0]) + .42 for q in c])
# 운동장·농구장
y = Y(TF + .03) + .03; R4 = lambda a, b, c, d: [SR(a, b), SR(c, b), SR(c, d), SR(a, d)]; lines(R4(91, 208, 331, 327), .14, y, close=True); lines([SR(211, 208), SR(211, 327)], .14, y); ci = lambda u, v, r_, a0=0, a1=360, n=30: [SR(u + r_ * cos(radians(t)), v + r_ * sin(radians(t))) for t in np.linspace(a0, a1, n)]
lines(ci(211, 267, 19), .14, y)
for x0, x1, x2, s in ((91, 130, 103, 1), (331, 291, 319, -1)): lines([SR(x0, 230), SR(x1, 230), SR(x1, 302), SR(x0, 302)], .14, y); lines([SR(x0, 249), SR(x2, 249), SR(x2, 283), SR(x0, 283)], .14, y); lines(ci(x1 - s * 8, 266, 14, -52 if s > 0 else 128, 52 if s > 0 else 232, 10), .14, y)
for u, s in ((90, -1), (332, 1)):
    P = [SR(u, 255), SR(u, 277)]; V = [(X(p[0]), Z(p[1])) for p in P]; [bar('paint', (a, y, b_), (a, y + 2.3, b_), .11, '#f3f4f4') for a, b_ in V]; bar('paint', (V[0][0], y + 2.3, V[0][1]), (V[1][0], y + 2.3, V[1][1]), .11, '#f3f4f4'); fence([SR(u + s * 5, 255), SR(u + s * 5, 277)], 'wire', 1.9, None, [TF, TF])
for R9, y9, c9 in (((357, 208, 408, 262), TF, '#dfe5ee'), ((357, 270, 408, 325), TF, '#dfe5ee'), ((247, -44, 290, -5), TN, '#e9efe9'), ((292, -44, 334, -5), TN, '#e9efe9')):
    a, b, c, d = R9; yy = Y(y9 + .03) + .03; lines(R4(a + 2, b + 2, c - 2, d - 2), .1, yy, c9, True); lines(ci((a + c) / 2, (b + d) / 2, 6, n=16), .1, yy, c9)
for u, v, a in ((382, 210, 0), (382, 323, 180), (268, -43, 0), (313, -6, 180)):
    p = SR(u, v); g = YG(*p); cyl('paint', X(p[0]), Z(p[1]), g, g + 3.1, .08, n=6, col='#e9eaea'); f = Fr(*p, -radians(13)); s = 1 if a == 0 else -1; box3('paint', f, -.8, .8, s * .5 - .04, s * .5 + .04, g + 2.6, g + 3.6, '#f2f3f3', 'nsewtb')
_n = [SR(u, v) for u, v in ((243, -47), (338, -47), (338, -2), (243, -2), (243, -47))]; [fence([a, b_], 'wire', 4.0, '#3f7a4f', [TN, TN]) for a, b_ in zip(_n, _n[1:])]
_n = [SR(u, v) for u, v in ((355, 204), (411, 204), (411, 329), (355, 329), (355, 204))]; [fence([a, b_], 'wire', 4.0, '#3f7a4f', [TF, TF]) for a, b_ in zip(_n, _n[1:])]
# 정문: 화강석 문틀(보 글씨)·검은 문, 안내 기둥
w = fw(SR(64, -26), SR(88, -54), SR(40, -70)); L = w.L; g = min(YG(*SR(66, -28)), YG(*SR(86, -52))); w.box('gran1', 0, 1.1, -.6, .6, g - 1, g + 5.0, None, 'frltk'); w.box('gran1', L - 1.1, L, -.6, .6, g - 1, g + 5.0, None, 'frltk'); w.box('gran1', -.1, L + .1, -.7, .7, g + 4.4, g + 5.5, None, 'frltbk'); lab(w, 'gate', L / 2, g + 4.58, .74, .74); w.box('paint', 1.2, 2.6, -.05, .05, g + .1, g + 1.9, '#26282b', 'frltk')
[cyl('paint', X(p[0]), Z(p[1]), YG(*p), YG(*p) + .8, .1, n=7, col='#d8622a') for p in (SR(70, -44), SR(78, -48))]
fence([SR(66, -14), SR(66, 8), SR(70, 34)], 'lfence', 1.1, None)
# 후문·신당초 정문
for a, b_, to in ((SR(511, -6), SR(527, 2), SR(530, -40)),):
    w = fw(a, b_, to); L = w.L; g = min(YG(*a), YG(*b_)); [w.box('gran1', s - .55, s + .55, -.55, .55, g - .8, g + 2.9, None, 'frltk') for s in (0, L)]; w.box('paint', .6, L * .42, -.05, .05, g + .1, g + 1.7, '#26282b', 'frltk'); lab(w, 'gateb', L, g + .5, 1.9, .58)
p = SR(531, 3); f = Fr(*p, -radians(40)); g = YG(*p); w = fw(SR(530, 1), SR(533, 4), SR(560, -40)); w.box('paint', 0, 1.15, -.12, .12, g, g + 4.4, '#f4f4f0', 'frltk'); w.sg('pool', .05, 1.1, .14, g + .3, g + 4.3)
w = fw(SR(562, 22), SR(589, 48), SR(610, 0)); L = w.L; g = min(YG(*SR(562, 24)), YG(*SR(588, 48))); [w.box('gran1', s - .6, s + .6, -.6, .6, g - .8, g + 4.6, None, 'frltk') for s in (0, L)]; w.box('paint', -.8, L + .8, -.5, .5, g + 4.4, g + 5.7, '#2f7a5e', 'frltbk'); bd(w, 'sdsg', .8, L - .8, g + 4.5, g + 5.6, .54, True, '#2f7a5e'); w.box('paint', .7, L * .45, -.05, .05, g + .1, g + 1.6, '#26282b', 'frltk')
for t in np.arange(.5, L * .45, .5): w.box('paint', L * .5 + t - .2, L * .5 + t + .2, -.3, .3, g, g + .8, _q.choice(['#e79aa6', '#f0cf6a', '#5fb8ae', '#8ac0dc']), 'frltk')
# 신당초 남문: 초록 지붕 통로
a, b_ = np.array(SR(495, 299)), np.array(SR(495, 333)); n = 10
for i in range(n + 1): p = a + (b_ - a) * i / n; g = YG(*p); f = Fr(*p, -radians(13)); [box3('paint', f, s - .05, s + .05, -.05, .05, g, g + 2.5, '#e6e8e6', 'nsew') for s in (-1.3, 1.3)]; i < n and [quad('paint', *(q if k == 0 else q[::-1]), None, '#4a9a7a') for t0, t1 in ((0, 1), (1, 2), (2, 3)) for q in [[(lambda pp, ss: (lambda ff, gg: ff(1.5 * cos(pi * ss / 3), 0, gg + 2.5 + .7 * sin(pi * ss / 3)))(Fr(*pp, -radians(13)), YG(*pp)))(a + (b_ - a) * (i + e) / n, s) for e, s in ((0, t0), (1, t0), (1, t1), (0, t1))]] for k in (0, 1)]
slide(*SR(520, 292), .8); swing(*SR(540, 300), .3)
for u, v, a in ((524, 194, 90), (533, 194, 90), (541, 194, 90), (519, 230, 90), (527, 230, 90), (535, 230, 90), (544, 230, 90), (552, 230, 90), (478, 184, 80), (98, -8, -35), (108, -8, -50), (120, 0, -20), (84, -2, 30), (232, 100, 90), (380, 0, 0)): car(*SR(u, v), radians(a + 13))
# 학교 나무: 둘레 띠와 안마당
T_ = lambda *q: SQ9(*q); SQ9 = lambda *q: U_(FS, *q)
scatter(SQ9((58, 200), (70, 200), (70, 340), (52, 340)), 9, ('round', 'ginkgo'), 7, (.7, .9), 1.6); scatter(SQ9((64, 34), (96, 34), (96, 108), (66, 108)), 9, ('round', 'pine', 'maple'), 8, (.7, .95), 2); scatter(SQ9((165, -44), (240, -44), (240, -6), (236, 0), (165, -20)), 12, ('round', 'pine', 'ginkgo'), 8, (.8, 1.05), 2)
scatter(SQ9((342, -44), (500, -44), (505, -10), (480, 4), (342, 4)), 14, ('round', 'pine', 'maple'), 8.5, (.8, 1.05), 2.4); scatter(SQ9((460, 60), (480, 50), (460, 120), (444, 116)), 5, ('round', 'pine'), 8, (.8, 1)); scatter(SQ9((476, 96), (508, 62), (500, 100), (484, 140)), 6, ('round', 'maple'), 7, (.7, .95)); scatter(SQ9((562, 192), (598, 192), (580, 250), (562, 274)), 6, ('round', 'pine'), 7.5, (.8, 1)); scatter(SQ9((500, 314), (560, 314), (556, 334), (500, 334)), 5, ('round',), 8, (.7, .9), 2)
for u, v, k in ((290, 70, 'round'), (312, 80, 'round'), (338, 74, 'round'), (300, 104, 'maple'), (330, 102, 'round'), (354, 92, 'pine')): tree(*SR(u, v), k, .95)
for v in range(335, 336): [tree(*SR(u, 334), 'round', .6) for u in range(100, 345, 27)]
[bench(*FS(u, v), radians(13)) for u, v in ((280, 192), (320, 192), (360, 192), (430, 90))]
[lamp(*SR(u, v)) for u, v in ((236, 2), (222, 180), (420, 190), (440, 70), (100, 20), (560, 205))]
# ── 골목 ── 전봇대와 전깃줄, 신당오길 만국기
def pole(p, h=8.5): x, z = X(p[0]), Z(p[1]); g = YG(*p); cyl('paint', x, z, g - .3, g + h, .16, .11, 6, '#a9a9a4', False); bar('paint', (x - .8, g + h - .6, z), (x + .8, g + h - .6, z), .08, '#8a8a86'); return (x, g + h - .5, z)
for r_, sd, st in ((R_90, 'left', 60), (R_44E, 'left', 62), (R_44W, 'right', 58), (R_42, 'right', 62), (R_88G, 'left', 60), (R_88B, 'left', 60), (R_IN, 'left', 58), (R_SE, 'left', 55), (R_337, 'left', 60)):
    l = r_.line.parallel_offset(r_.w / 2 + r_.sw - .35, sd); V = []
    for t in np.arange(16, l.length - 8, st):
        p = l.interpolate(t).coords[0]
        if min((q.line.distance(Point(p)) - q.w / 2 for q in ROADS if q is not r_), default=9) < 1: V.append(None); continue
        V.append(pole(p))
    for a, b_ in zip(V, V[1:]):
        if a and b_: [bar('paint', tuple(np.array(a) + (0, -.3 * k, 0)), tuple((np.array(a) + b_) / 2 + (0, -.55 - .3 * k, 0)), .035, '#2e2e30') or bar('paint', tuple((np.array(a) + b_) / 2 + (0, -.55 - .3 * k, 0)), tuple(np.array(b_) + (0, -.3 * k, 0)), .035, '#2e2e30') for k in (0, 1)]
_fc = ['#d8433a', '#f2c62e', '#2f6fb0', '#3f9a5a', '#f1f2f0', '#e8842e']
for t in np.arange(30, R_88.L - 20, 21):
    a, b_ = [np.array(R_88.line.interpolate(v).coords[0]) for v in (t, t + 1)]; n = np.array((-(b_ - a)[1], (b_ - a)[0])); p, q = a + n * 5.6, a - n * 5.6; g = Y(float(outer(*a)[0])) + 5.6; A_, B_ = V3(p, g), V3(q, g); bar('paint', A_, B_, .03, '#d9d9d4'); [cyl('paint', v[0], v[2], g - 5.6, g + .1, .05, n=5, col='#b9bcbc', cap=False) for v in (A_, B_)]
    for i in range(8): u0 = np.array(A_) + (np.array(B_) - A_) * (i + .2) / 8; u1 = np.array(A_) + (np.array(B_) - A_) * (i + .8) / 8; m_ = (u0 + u1) / 2 - (0, .62, 0); c = _fc[i % 6]; tri('paint', tuple(u0), tuple(u1), tuple(m_), ((0, 0),) * 3, c); tri('paint', tuple(u1), tuple(u0), tuple(m_), ((0, 0),) * 3, c)
for i in range(6): car(*D(*FE(494 + i * 14, 113)), radians(12 - 90))
car(*D(*FN(222, -92)), radians(100)); car(*D(*FN(224, -62)), radians(100)); car(*D(*FW(96, -20)), radians(13)); car(*D(*FW(118, -22)), radians(13)); car(*D(*FC(236, -310)), radians(100))
tree(*D(*FA(188, -52)), 'round', 1.5)
# 갈림길 모퉁이에서 게임 보도가 비는 자리를 보도블록으로 받친다
_ln = lambda l, h: l.buffer(h); _ca = unary_union([_ln(l, w / 2 + .1) for q in ROADS for (l, _), (w, _s) in zip(q.parts, q.W)] + [_ln(l, 12.6 if h > 20 else 5.6 if h > 9 else 4.4) for l, h in LY.KEEP]); _wk = unary_union([_ln(l, h - .3) for q in ROADS for l, h in q.parts] + [_ln(l, h - .3) for l, h in LY.KEEP])
for J, b_ in ((P1, 34), (P3, 34), (NE_, 40), (NN, 32), (D(*JT), 16), (D(*J9), 15), (D(*J1), 15), (D(*J2), 15), (D(*J5), 15), (D(*J8), 15), (D(*J3), 15), (D(*J4), 15), (D(*J10), 15), (D(*J6), 15), (D(*J7), 15), (J90, 16)):
    z9 = Point(J).buffer(b_); c9 = _ca.intersection(z9.buffer(8)).buffer(3.2).buffer(-3.2)
    for g_ in geoms(_wk.intersection(z9).difference(c9).difference(SITE.buffer(-.1)).difference(OTH), .4): [flat_('paver', c, 0, None, lambda x, z: Y(float(outer(x, z)[0]) + .43)) for c in cells(g_, 4)]

# ══ 맥스타일 ══ 휘어진 회색 상가동(8층) + 무늬판 탑 + 검은 돌 계단탑
PART[0] = '맥스타일'; y0 = top0('mx'); H = y0 + 41.5; g = B['mx']; W_, P = ring(g); BB = y0 + 5.0
east = lambda w: w.n[0] > .2 or (w.n[1] < -.3); arc = [w for w in W_ if not east(w)]
for w in W_:
    m = 'mxl' if east(w) else 'mxp'; b0 = min(yg(w, 0), yg(w, w.L)) - 1.2; w.face(m, 0, w.L, 0, b0, H + 1.2); w.back(m, 0, w.L, -.4, H, H + 1.2); w.top('paint', 0, w.L, -.4, .05, H + 1.2, '#b9bbc0')
    if w.L > 1.5: band(w, 'jg', 0, w.L, H - 5.2, H - 3.2, .06, max(1, round(w.L / 6)) * .5); w.box('paint', 0, w.L, 0, .3, H - .4, H + 1.2, '#7d7f86' if not east(w) else '#c4c7d0', 'ftb')
flat_('groofc', Polygon(P), H)
for g_, m in ((G_((1040, 905), (1190, 1000), (1188, 1046), (1162, 1074), (1066, 1012), (1020, 966)), 'rbrickp2'), (G_((915, 800), (962, 850), (1025, 850), (1050, 900), (1010, 940), (950, 910)), 'grass')): flat_(m, g_, H + .08)
CY[0] = H * 1.0
for p in ((985, 860), (1010, 880), (960, 890), (1080, 1012), (1115, 1038)): x, z = D(*p); blob(X(x), H + 1.6, Z(z), 2.2, 1.7, 2.2, _q.choice(GREENS)); cyl('paint', X(x), Z(z), H, H + 1.2, .15, n=5, col='#6b5a49')
CY[0] = None
for a, b_ in (((1062, 862), (1090, 880)), ((1100, 890), (1125, 912)), ((1140, 925), (1165, 945)), ((1168, 950), (1195, 968))): rbox((a, (b_[0], a[1]), b_, (a[0], b_[1])), H, 2.4, 'paint', '#c9c6c0')
# 탑과 계단탑
Tg = G_((878, 650), (946, 641), (970, 638), (979, 690), (1001, 770), (965, 847), (925, 814), (901, 770), (887, 720)); HT = y0 + 75
for w in ring(Tg)[0]:
    w.face('mxt', 0, w.L, 0, H, HT - 1.6); w.box('paint', 0, w.L, -.25, 0, HT - .2, HT + .9, '#d3d7da', 'fktb'); [w.box('paint', s, s + .9, -.25, .0, HT - 1.6, HT - .2, _q.choice(['#d3d7da', '#a9b4ba', '#c4ccd0']), 'fklr') for s in np.arange(0, w.L - .8, 1.7)]
    if w.n[0] > .6 and w.L > 14: louvs(w, w.L * .3, w.L * .46, [H + 2.6 + 3.3 * i for i in range(9)], 1.6, 3.6, .1)
flat_('groofc', Polygon(ring(Tg)[1]), HT - 1.6); [vent(*p, HT - 1.6, .3, 3.0) for p in ((902, 710), (930, 725), (962, 685), (970, 722), (914, 755), (975, 760), (948, 775))]
Cg = Polygon(ring(G_((871, 606), (944, 606), (947, 652), (878, 672)))[1]).buffer(.5, join_style=2); HC = y0 + 88
for w in ring(Cg)[0]:
    w.face('mxk', 0, w.L, 0, min(yg(w, 0), yg(w, w.L)) - 1.2, HC); w.back('mxk', 0, w.L, -.3, HC - 2, HC)
    if w.n[1] < -.7: [w.pic('w_grid', w.L * .55, w.L * .55 + 2.4, .06, HC - 4.4 - 3.4 * i, HC - 1.6 - 3.4 * i, .5) for i in range(7)]
    for i in range(16): s, t = _q.uniform(.05, .85) * w.L, y0 + 6 + _q.random() * 76; w.box('paint', s, s + .45, .02, .05, t, t + 3.4, _q.choice(['#34363a', '#3a3f42', '#7d9a9c']), 'f')
flat_('groofc', Cg, HC - 2); c = D(882, 616); x, z = X(c[0]), Z(c[1])
for i in range(5): [bar('paint', (x + a, HC - 2 + i * 1.8, z + b_), (x + b_, HC - .2 + i * 1.8, z - a), .1, '#d8d3cc') for a, b_ in ((.7, .7), (-.7, .7), (-.7, -.7), (.7, -.7))]
[bar('paint', (x + a, HC - 2, z + b_), (x + a, HC + 7, z + b_), .14, '#d8d3cc') for a, b_ in ((.7, .7), (-.7, .7), (-.7, -.7), (.7, -.7))]; bar('paint', (x, HC + 7, z), (x, HC + 13, z), .08, '#c9c4bc')
# 서쪽 면: 큰 글씨, 전광판, 현수막, 도드라진 판
def aw_(p, q, o): w = Wall(D(*p), D(*q)); c = D(1000, 850); return w if w.n @ (w.a - np.array((X(c[0]), Z(c[1])))) > 0 else Wall(D(*q), D(*p))
w = aw_((873, 684), (897, 812), 0); tx_(w, 'mx', w.L * .5, H - 2.8, 2.6, 1.6)
w = aw_((880, 733), (895, 803), 0); w.box('ledk', w.L * .02, w.L * .98, .1, 2.4, y0 + 16.5, y0 + 35.5, None, 'frltb'); w.sg('mxled', w.L * .06, w.L * .94, 2.46, y0 + 17.2, y0 + 34.9)
w = aw_((1062, 1025), (1116, 1063), 0); bill(w, 'mxad', w.L * .08, w.L * .9, y0 + 21, y0 + 32.5, .6, '#7a7c82'); w = aw_((940, 930), (992, 974), 0); w.box('mxp', w.L * .12, w.L * .8, 0, .5, y0 + 21, y0 + 34.5, None, 'frltb')
w = aw_((1114, 1062), (1168, 1090), 0); w.box('mxp', w.L * .1, w.L * .55, 0, .5, y0 + 17, y0 + 34, None, 'frltb')
for p in ((991, 981), (1007, 994)):                      # 유리 승강기 두 대
    c = D(*p); x, z = X(c[0]), Z(c[1]); n = 16; t = TX['tube'][1]
    for i in range(n): a, b_ = [2 * pi * (i + j) / n for j in (0, 1)]; q = lambda a, y: (x + 1.9 * cos(a), y, z - 1.9 * sin(a)); quad('tube', q(a, y0 - 1), q(b_, y0 - 1), q(b_, y0 + 42), q(a, y0 + 42), ((a * 1.9 / t[0], 43 / t[1]), (b_ * 1.9 / t[0], 43 / t[1]), (b_ * 1.9 / t[0], 0), (a * 1.9 / t[0], 0)))
    cyl('paint', x, z, y0 + 42, y0 + 46.5, 2.1, n=16, col='#8f9197')
# 남동쪽 모서리 유리 계단실과 처마
for w in W_:
    c = P_(*raw(w.P(w.L / 2, 0, 0)))
    if w.n[0] > .9 and w.L > 12 and c[1] > 1040: a = w.L - 0; [w.pic('jg', 0, 9, .15, y0 + 5 + 4.4 * i, y0 + 9 + 4.4 * i, .8) for i in range(8)]; [w.box('paint', 0, 9.2, 0, .5, y0 + 4.5 + 4.4 * i, y0 + 5 + 4.4 * i, '#b9bcc4', 'frltb') for i in range(9)]; [w.box('paint', 9.2, w.L, 0, .35, y0 + 5 + 4.4 * i, y0 + 5.25 + 4.4 * i, '#8f929c', 'ftb') for i in range(9)]; proj(w, 'mxe', w.L * .8, y0 + 9, 9, .1, '#e8a83c')
    if w.n[1] > .8 and c[0] > 1160 and w.L > 8: [w.pic('jg', w.L - 6.5, w.L, .15, y0 + 5 + 4.4 * i, y0 + 9 + 4.4 * i, .6) for i in range(8)]; [w.box('paint', w.L - 6.6, w.L, 0, .5, y0 + 4.5 + 4.4 * i, y0 + 5 + 4.4 * i, '#b9bcc4', 'frltb') for i in range(9)]
Q = [D(1158, 1091), D(1228, 1036), D(1230, 1122)]; hs = (H + 2.0, H + 2.0, H + 4.4); T_ = [(X(p[0]), h, Z(p[1])) for p, h in zip(Q, hs)]; tri('shp', T_[0], T_[2], T_[1], ((0, 6), (6, 0), (6, 6))); tri('shp', *T_, ((0, 6), (6, 6), (6, 0))); [quadb('paint', a, b_, (b_[0], b_[1] - .5, b_[2]), (a[0], a[1] - .5, a[2]), '#9a9da5') for a, b_ in zip(T_, T_[1:] + T_[:1])]
# 1층 가게와 문
sg = iter([('mxs1', 'mxs7'), ('mxs4', 'mxs2'), ('mxs2', 'mxs1'), (), ('mxs3',), ('mxs5', 'mxs6'), ('mxs8',), ('mxs8', 'mxg')])
AR = [w for w in arc if w.L > 5 and w.n[1] > -.5]; AR.sort(key=lambda w: w.a[1] + w.a[0])
for i, w in enumerate(AR): shops(w, 0, w.L, 5.0, next(sg, ('mxs6',)), ('sf_blk', 'sf_grey', 'stall2') if i > 4 else ('sf_grey', 'sf_blk'), ['#4a4648', '#c06a78', '#7a3038'] if i >= 5 else None, 2.8, 1.2, None, .6, 2.4, seed=20 + i, fc='#8f9197')
w = aw_((917, 882), (940, 930), 0); y = yg(w, w.L / 2); w.box('grglass', -2, w.L + 1, 0, 3.6, y + 4.4, y + 4.55, None, 'frltb'); [bar('paint', w.P(s, 3.4, y + 4.5), w.P(s, .1, y + 8.2), .06, '#b9bcc0') for s in np.linspace(-1.6, w.L + .6, 7)]; w.pic('w_grid', .5, w.L - .5, .7, y, y + 3.4, 2); bill(w, 'mxw', .5, w.L - .5, y + 3.45, y + 4.35, .75, '#2b2d30')
for w in W_:
    if east(w) and w.L > 6 and w.n[1] > -.98: w.box('paint', 0, w.L, 0, .12, min(yg(w, 0), yg(w, w.L)) - .3, y0 + 4.2, '#8a8580', 'ft'); n = int(w.L // 6); [w.pic('sf_grey', 6 * i + .8, 6 * i + 5.2, .16, yg(w, 6 * i + 3), yg(w, 6 * i + 3) + 2.7, 1) for i in range(n)]
f = Fr(*D(1234, 1118), .3); y = YG(*D(1234, 1118)); box3('paint', f, -.12, .12, -.8, .8, y, y + 3.0, '#8a8e96'); [sign('mxp', (p[0], p[2]), (q[0], q[2]), y + 1.1, y + 2.9, .02) for s in (1, -1) for p, q in [(f(s * .12, s * .7, 0), f(s * .12, -s * .7, 0))]]
out('mx', 'Maxtyle', D(1010, 860))
# ══ 신한빌딩 · 제일평화시장 ══
PART[0] = '신한빌딩'; y0 = top0('si'); H = y0 + 19; W_ = body(B['si'], 'wbrick', H, .8, 'groofc'); S_ = [w for w in W_ if w.n[1] > .3 and w.L > 1]; WW = face_(W_, 'w'); s_ = max(S_, key=lambda w: w.L)
n = int(WW.L // 3.6); [WW.pic('w_dark', (i + .5) * WW.L / n - .75, (i + .5) * WW.L / n + .75, .05, y0 + 4.6 + 3.4 * j, y0 + 6.1 + 3.4 * j, 1) for i in range(n) for j in range(4)]; shops(WW, 0, WW.L, 5.4, ('sib', 'sih'), ('sf_blk', 'sf_grey'), None, 2.7, .9, y0 + 4.2, .4, seed=30); tx_(WW, 'siw', WW.L * .5, y0 + 10.6, .9, .15)
for w in S_: w.L > 3 and [w.pic('w_dark', w.L * .55, w.L * .55 + 1.5, .05, y0 + 5.2 + 3.6 * j, y0 + 6.6 + 3.6 * j, 1) for j in range(4)]
a = min(S_, key=lambda w: w.a[0] + w.u[0] * w.L / 2); bill(a, 'sib', .2, a.L - .2, H - .8, H + .5, .2, '#2560b4'); proj(s_, 'siv', .8, H - 3.4, 4.0, .1, '#2560b4'); proj(s_, 'sik', .8, H - 7.6, 3.8, .1, '#3a3436'); bd(s_, 'sih', s_.L * .2, s_.L * .7, y0 + 4.2, y0 + 5.2, .2)
y = yg(s_, s_.L * .6, 2)                                 # 붉은 바깥 계단
for i in range(9): s_.box('paint', s_.L * .35 + i * .28, s_.L * .35 + i * .28 + .3, .2, 1.5, y + i * .28, y + (i + 1) * .28, '#8a3a34', 'frltb')
s_.box('paint', s_.L * .35 + 2.5, s_.L * .35 + 4.6, .1, 1.7, y + 2.4, y + 2.55, '#8a3a34', 'frltb'); s_.box('paint', s_.L * .35 + 2.7, s_.L * .35 + 4.5, .1, 1.5, y + 2.55, y + 4.9, '#7a8a90', 'frlt'); [box3('paint', Fr(*D(1300 + i * 8, 1176), .2), -.12, .12, -.25, .25, H + 1, H + 3.6, '#e2e2de') for i in range(4)]
rbox(((1300, 1075), (1355, 1072), (1353, 1105), (1300, 1108)), H, 2.6, 'wbrick', None, 'groofc')
PART[0] = '제일평화시장'; y0 = top0('je'); H = y0 + 35.5; W_ = body(B['je'], lambda w: 'jew_' if abs(w.n[0]) > .7 else 'jep', H, 1.6, 'bpm', '#8a7e74'); EE = face_(W_, 'e'); LVS = [y0 + 9.5 + 3.75 * i for i in range(7)]
louvs(EE, 1, EE.L - 1, LVS, 2.3, 2.5, .55)
for w in W_:
    if w.n[0] < -.7 and w.L > 10: louvs(w, 1, w.L - 1, LVS, 2.3, 2.5, .8)
    if abs(w.n[0]) > .7 and w.L > 10:                    # 아래층: 기둥 사이 어두운 주차·상가, 보라색 철골, 초록 차양
        n = max(1, round(w.L / 6.2)); u = w.L / n
        for i in range(n): y = min(yg(w, i * u), yg(w, i * u + u)); w.box('jep', i * u - .35, i * u + .35, 0, .5, y - .8, y0 + 8.6, None, 'frl'); w.pic('sf_blk' if i % 2 else 'stall0', i * u + .4, i * u + u - .4, .08, y, y + 2.9, 1); w.face('garaged', i * u + .35, i * u + u - .35, .06, y + 3.6, y0 + 8.4); awn(w, i * u + .3, i * u + u - .3, y + 3.0, 1.3, '#1f5a4a', .5); [bar('paint', w.P(i * u + a * u, .2, y + 3.9), w.P(i * u + b_ * u, .2, y0 + 8.2), .22, '#4a3a8a') for a, b_ in ((.1, .5), (.9, .5))]
N1_ = face_(W_, 'n', (1456, 857)); N2_ = face_(W_, 'n', (1340, 893))      # 북쪽 유리벽과 초록 철골
N1_.face('jg', 0, N1_.L, .06, y0 + 4.2, H - .4); N1_.box('jep', 0, N1_.L, .02, .2, H - .4, H + 1.6, None, 'ftb')
for s in np.linspace(N1_.L * .36, N1_.L - .4, 4): N1_.box('paint', s - .14, s + .14, 1.1, 1.4, yg(N1_, s, 1.2), H - 2, '#5a8a6a', 'frltk'); [bar('paint', N1_.P(s, 0, y0 + h), N1_.P(s, 1.2, y0 + h), .14, '#5a8a6a') for h in (8, 13, 18, 23, 28)]
[bar('paint', N1_.P(N1_.L * .36, 1.25, y0 + h), N1_.P(N1_.L - .4, 1.25, y0 + h), .28, '#5a8a6a') for h in (8, 13, 18, 23, 28)]
bill(N1_, 'jen', N1_.L * .05, N1_.L * .62, y0 + 4.4, y0 + 8.4, .22, '#c9cbcc'); bd(N1_, 'jel', N1_.L * .06, N1_.L * .06 + 2.6, yg(N1_, 2) + .3, y0 + 4.1, .3); shops(N1_, N1_.L * .2, N1_.L, 5, (), ('sf_grey', 'sf_blk'), None, 2.9, .5, None, .4, seed=33)
N2_.box('expc', 0, N2_.L, 0, 3.6, y0 - 1.4, y0 + 7.4, None, 'frlt'); louvs(N2_, .5, N2_.L - .5, [y0 + 3], 3, 3, .6)
S_ = [w for w in W_ if w.n[1] > .75]; q = min(S_, key=lambda w: abs(w.a[0] + w.u[0] * w.L / 2 - X(D(1541, 0)[0]))); tx_(q, 'je', q.L * .52, H - .9, 2.1, .2); louvs(q, q.L * .5, q.L - .5, [H - 5.4 - 4.2 * i for i in range(3)], 2.8, 2.8, .5)
[w.pic('louv', w.L * .3, w.L * .3 + 2.6, .06, H - 6 - 4 * i, H - 3 - 4 * i, 1) for w in S_ if w.L > 8 and w is not q for i in range(5)]
W2 = body(B['jn'], 'jg', y0 + 14.5, .4, 'groofc'); w = face_(W2, 'n'); y = yg(w, w.L * .5)           # 초록 차양 계단
for i in range(14): w.box('paint', w.L * .15 + i * .32, w.L * .15 + i * .32 + .34, 1.0, 2.8, y + i * .29, y + (i + 1) * .29, '#6a7a72', 'frltb')
A = [w.P(w.L * .15 - .6, .8, y + 2.7), w.P(w.L * .15 - .6, 3.0, y + 2.7), w.P(w.L * .15 + 5.2, 3.0, y + 7.0), w.P(w.L * .15 + 5.2, .8, y + 7.0)]; quadb('paint', *A, '#1f5a4a', '#2a6a58'); quadb('paint', A[1], A[2], (A[2][0], A[2][1] - .7, A[2][2]), (A[1][0], A[1][1] - .7, A[1][2]), '#1f5a4a'); bd(w, 'jec', w.L * .3, w.L * .8, y + 4.4, y + 5.3, 3.12)
[bar('paint', p, (p[0], y - .1, p[2]), .12, '#8a8f8c') for p in (A[1], A[2])]
for x in np.arange(1310, 1560, 24): rbox(((x, 905), (x + 4, 905), (x + 5, 1035), (x + 1, 1035)), H, .25, 'paint', '#b9b7b0')
# 마장로 쪽 돌출 타워
yb = top0('jb'); Hb = y0 + 38.5; W2 = body(B['jb'], lambda w: 'jep' if w.n[0] < .4 else 'jew_', Hb, .3, 'blroof2'); S2 = sorted((w for w in W2 if w.n[1] > .3), key=lambda w: -w.L)
for w in W2:
    if w.L > 3 and w.n[1] > -.2: [w.pic('w_grid', w.L * .02 + .2, w.L * .02 + 2.0, .06, yb + 7 + 3.4 * i, yb + 10 + 3.4 * i, .4) for i in range(8)]
w = S2[0]; tx_(w, 'jes', w.L * .62, yb + 4.6, 1.3, .15); w.pic('sf_blk', w.L * .45, w.L * .92, .06, yg(w, w.L * .7), yb + 3.4, 1); awn(w, w.L * .4, w.L * .96, yb + 3.4, 1.5, '#1f5a4a', .6)
# 구멍 뚫린 철판을 두른 낮은 동
yb = top0('jl'); Hl = yb + 15.5; g = B['jl']; W3, Pq = ring(g); flat_('groof', Polygon(Pq), Hl - 1)
for w in W3:
    w.back('perf', 0, w.L, -.25, Hl - 1, Hl); w.top('paint', 0, w.L, -.25, .03, Hl, '#6f6e69'); c = P_(*raw(w.P(w.L / 2, 0, 0)))
    if w.n[1] > .5 and w.L > 6:                          # 앞은 뚫린 1층(쉼터·주차장)
        w.face('perf', 0, w.L, 0, yb + 4.6, Hl); n = max(1, round(w.L / 7)); w.face('garaged', 0, w.L, -5, yb - 1, yb + 4.6); w.bot('paint', 0, w.L, -5, 0, yb + 4.6, '#4a4a48'); [w.box('paint', w.L * i / n - .25, w.L * i / n + .25, -.5, 0, yb - 1.5, yb + 4.6, '#4a3a8a', 'frlk') for i in range(n + 1)]; awn(w, 0, w.L, yb + 4.2, 1.4, '#1f5a4a', .5)
    else: w.face('perf', 0, w.L, 0, min(yg(w, 0), yg(w, w.L)) - 1.2, Hl)
Bx = Polygon(ring(G_((1560, 1300), (1597, 1296), (1600, 1345), (1562, 1328)))[1]).intersection(B['jl'].buffer(.15)); Hx = yb + 21
_bw = ring(max(geoms(Bx, .1), key=lambda q: q.area))[0]
for w in _bw:
    w.face('perf', 0, w.L, .1, min(yg(w, 0), yg(w, w.L)) - 1.2, Hx); w.back('perf', 0, w.L, -.1, Hl, Hx)
    if w.n[1] > .5 and w is max((v for v in _bw if v.n[1] > .5), key=lambda v: v.L): tx_(w, 'jey', w.L * .5, yb + 5.2, min(1.0, w.L / 6.2), .25); tx_(w, 'jew', w.L * .5, yb + 2.6, min(1.5, w.L / 4), .25)
    if w.n[0] > .7 and w.L > 4: bd(w, 'jeb', w.L * .4, w.L * .95, yb + 4.4, yb + 5.4, .3); tx_(w, 'jew', w.L * .45, yb + 2.6, 1.3, .25)
flat_('groofc', Bx, Hx); w = max((w for w in W3 if w.n[1] > .5), key=lambda w: w.L); bd(w, 'jeq', w.L * .3, w.L * .7, yb + 4.7, yb + 5.6, .15)
p = D(1603, 1352); x, z = X(p[0]), Z(p[1]); y = YG(*p); cyl('paint', x, z, y, y + 13.5, .28, n=8, col='#d87a9a'); [bar('paint', (x, y + h, z), (x - 1.8, y + h, z - .6), .3, '#a84a62') for h in (4.2, 8.4, 12.9)]
out('je', 'JeilPyeonghwa', D(1440, 1080))
# ══ 광희패션몰 · 벨포스트 ══
PART[0] = '광희패션몰'; y0 = top0('kh'); H = y0 + 27.5; W_ = body(B['kh'], 'khs', H, .7, 'groof', '#c4b49a'); EE = face_(W_, 'e'); WW = face_(W_, 'w')
def corn(w, y, h=.55, o=.5, col='#cbb99f'): w.box('paint', -o * .3, w.L + o * .3, 0, o, y, y + h * .6, col, 'frltb'); w.box('paint', -o * .5, w.L + o * .5, 0, o * 1.4, y + h * .6, y + h, '#d8c8b0', 'frltb')
def pil(w, s, y1, y2, wd=.9): w.box('khs', s - wd / 2, s + wd / 2, 0, .35, y1, y2, None, 'frl'); w.box('paint', s - wd * .7, s + wd * .7, 0, .5, y2 - .5, y2, '#d8c8b0', 'frltb'); w.box('paint', s - wd * .65, s + wd * .65, 0, .45, y1, y1 + .4, '#d8c8b0', 'frltb')
for w in W_:
    if w.L < 3: continue
    [corn(w, y, .8, .6) for y in (y0 + 8.4, y0 + 21.8, H + .1)]; n = max(1, round(w.L / 5.2)); u = w.L / n
    for i in range(n):
        s = i * u; pil(w, s + .5, y0 + 9.2, y0 + 21.8); pil(w, s + .5, y0 + 22.6, H + .1, .7); w.box('khl', s + u * .5 - 1.0, s + u * .5 + 1.6, 0, .12, y0 + 10.4, y0 + 20.6, None, 'frltb'); w.box('khs', s + u * .5 - .75, s + u * .5 + 1.35, .1, .13, y0 + 10.7, y0 + 20.3, None, 'f'); w.pic('w_grid', s + u * .5 - .5, s + u * .5 + 1.1, .06, y0 + 23.6, y0 + 25.8, .34); w.box('paint', s + u * .5 - .8, s + u * .5 + 1.4, 0, .3, y0 + 25.9, y0 + 26.2, '#cbb99f', 'frltb')
        if i % 4 == 2: [w.pic('w_dark', s + u * .5 - .6, s + u * .5 + 1.2, .16, y0 + h, y0 + h + 1.5, 1) for h in (12, 17)]
def base_kh(w, s0, s1, y0_):                             # 1층: 검붉은 천막과 금색 띠
    n = max(1, round((s1 - s0) / 5.2)); u = (s1 - s0) / n
    for i in range(n):
        s = s0 + i * u; y = min(yg(w, s), yg(w, s + u)); w.pic('sf_blk', s + .5, s + u - .5, .08, y, y + 2.7, 1); w.box('khs', s - .4, s + .4, 0, .4, y - .6, y0_ + 4.2, None, 'frl'); w.box('paint', s + .4, s + u - .4, 0, .7, y + 2.7, y0_ + 4.0, '#5e1820', 'frltb'); lab(w, 'kha', s + u / 2, y + 2.75, .55, .73)
    w.box('goldp', s0, s1, 0, .95, y0_ + 4.0, y0_ + 4.7, None, 'frltb')
base_kh(EE, 0, EE.L, y0)
for t, k in ((.3, 'kh7'), (.76, 'kh8')): s = EE.L * t; y = yg(EE, s); EE.box('goldp', s - 2.9, s + 2.9, 0, 1.5, y - .3, y0 + 8.3, None, 'frlt'); EE.pic('w_grid', s - 1.9, s + 1.9, 1.55, y0 + 4.6, y0 + 7.6, .6); EE.pic('sf_blk', s - 1.9, s + 1.9, 1.55, y, y + 2.9, 1); bd(EE, k, s - 1.6, s + 1.6, y + 3.0, y + 3.8, 1.66, True, '#6a5018'); EE.box('goldp', s - 3.2, s + 3.2, 0, 2.4, y0 + 8.0, y0 + 8.5, None, 'frltb')
s = 5.0; EE.box('khs', .4, 9.6, 0, .5, y0 + 9.2, H + 2.6, None, 'frltk'); EE.box('khl', 1.6, 8.4, .5, .56, y0 + 10.5, y0 + 22.6, None, 'f'); [EE.box('paint', 1.6 + a, 1.6 + a + .3, .5, .7, y0 + 10.5, y0 + 22.6, '#6a6058', 'frltb') for a in (0, 6.5)]; tx_(EE, 'kh', s, y0 + 23.6, 1.15, .7)
for i in range(10): a, b_ = pi * i / 10, pi * (i + 1) / 10; quad('paint', EE.P(s - 3.8 * cos(a), .62, y0 + 22.8 + 3.8 * sin(a)), EE.P(s - 4.3 * cos(a), .62, y0 + 22.8 + 4.3 * sin(a)), EE.P(s - 4.3 * cos(b_), .62, y0 + 22.8 + 4.3 * sin(b_)), EE.P(s - 3.8 * cos(b_), .62, y0 + 22.8 + 3.8 * sin(b_)), None, '#cbb99f')
tx_(EE, 'khe', EE.L * .6, H + 1.0, 2.1, .1); shops(WW, 0, WW.L, 5.4, ('khm',), ('sf_grey', 'sf_blk', 'stall0'), None, 2.8, .9, y0 + 4.4, .5, seed=40, fc='#a8842c'); proj(WW, 'khv', WW.L * .12, y0 + 5, 4.6, .3, '#7a1f28')
N_ = [w for w in W_ if w.n[1] < -.7 and w.L > 4]
for w in N_: base_kh(w, 0, w.L, y0)
w = max(N_, key=lambda w: w.L); y = yg(w, w.L * .5); w.box('goldp', w.L * .1, w.L, 0, 3.4, y + 4.0, y + 4.9, None, 'frltb'); [w.box('goldp', w.L * t, w.L * t + .5, 2.8, 3.3, y - .3, y + 4.0, None, 'frlk') for t in (.12, .5, .92)]; bd(w, 'khm', w.L * .3, w.L * .75, y + 3.0, y + 3.9, .8)
rbox(((1616, 868), (1770, 858), (1772, 900), (1618, 906)), H, 1.6, 'paint', '#a9aaa6'); rbox(((1692, 952), (1748, 948), (1752, 996), (1696, 1000)), H, 2.8, 'epw', None, 'groof'); [vent(1630 + (i * 41) % 150, 920 + (i * 57) % 120, H, 0, 1.3) for i in range(9)]
# 낮은 동(주차장 입구·전광판)
yk = top0('ks'); Hk = yk + 15.8; W2 = body(B['ks'], 'khs', Hk, .6, 'groof', '#c4b49a'); w = face_(W2, 'e', (1850, 1100)); W2w = face_(W2, 'w'); L = w.L
for v in W2: v.L > 5 and abs(v.n[0]) > .7 and (corn(v, Hk + .1, .7, .5), corn(v, yk + 4.0, .5, .4))
rbox(((1645, 1068), (1838, 1058), (1846, 1120), (1650, 1130)), Hk, 5.4, 'khl', None, 'groofc'); [louvs(v, 1, v.L - 1, [Hk + 1.6], 2.4, 1.5, 2.2, 'bpm') for v in RW(G_((1645, 1068), (1838, 1058), (1846, 1120), (1650, 1130)))]
w.box('ledk', L * .3, L * .68, 0, .55, yk + 5.2, yk + 12.4, None, 'frltb'); w.box('paint', L * .34, L * .65, .55, .6, yk + 5.8, yk + 11.8, '#6a645a', 'f'); tx_(w, 'kh', L * .5, yk + 12.8, 2.0, .2); bill(w, 'khd', L * .74, L * .97, yk + 5.4, yk + 11.8, .3); bill(w, 'bpad2', L * .02, L * .21, yk + 5.0, yk + 12.4, .3)
w.box('goldp', L * .23, L, 0, .9, yk + 4.0, yk + 4.7, None, 'frltb'); [w.face('garaged', L * a, L * b_, .07, yg(w, L * (a + b_) / 2) - .1, yk + 3.4) for a, b_ in ((.03, .2), (.27, .44))]; w.pic('sf_blk', L * .47, L * .67, .07, yg(w, L * .57), yk + 3.0, 1); [w.pic('sf_grey', L * a, L * b_, .07, yg(w, L * a), yk + 3.0, 1) for a, b_ in ((.7, .83), (.86, .98))]; bd(w, 'khb', L * .47, L * .67, yk + 3.0, yk + 4.1, .5); bd(w, 'khp', L * .27, L * .44, yk + 3.3, yk + 4.0, .5)
shops(W2w, 0, W2w.L, 5.4, ('khm', 'khp'), ('sf_grey', 'garaged'), None, 2.8, .9, yk + 4.0, .4, seed=41, fc='#a8842c')
rbox(((1665, 1076), (1722, 1073), (1726, 1126), (1668, 1130)), Hk + 5.4, 2.2, 'epw', None, 'bpm')
# ══ 벨포스트 ══ 남쪽이 둥근 4층
PART[0] = '벨포스트'; yb = top0('bp'); H = yb + 15; W_ = body(B['bp'], 'bpp', H, 1.8, 'groof', '#a9a59e'); c = D(1760, 1305); cc = np.array((X(c[0]), Z(c[1]))); cur = [w for w in W_ if w.n[1] > -.5]
def ringp(off, h, m='paint', col='#d5d1c8', th=.22):     # 둘레를 따라 도는 쇠테
    g = Polygon(ring(B['bp'])[1]).buffer(off * S, join_style=1, quad_segs=3).simplify(.25); Q = list(g.exterior.coords); [bar(m, (X(a[0]), h, Z(a[1])), (X(b_[0]), h, Z(b_[1])), th, col) for a, b_ in zip(Q, Q[1:]) if (a[1] + b_[1]) / 2 > D(0, 1244)[1]]; return Q
for w in cur: w.face('bpm', 0, w.L, .04, H - .8, H + 1.8)
[ringp(o, H + 2.7) for o in (.2, .8, 1.4, 2.0)]; Q = ringp(1.1, H + 2.6, th=.05)
for a in Q[::2]: v = np.array((X(a[0]), Z(a[1]))); d = (v - cc) / np.hypot(*(v - cc)); (a[1] > D(0, 1246)[1]) and bar('paint', (v[0] - d[0] * 1.3, H + 1.6, v[1] - d[1] * 1.3), (v[0] + d[0] * .9, H + 2.7, v[1] + d[1] * .9), .16, '#c4c0b6')
LG = [w for w in cur if w.L > 1.2]; LG.sort(key=lambda w: atan2(w.n[1], w.n[0])); R_ = lambda a: min(LG, key=lambda w: abs(atan2(w.n[1], w.n[0]) - radians(a)))
def csg(k, a, wd, y, h):                                # 둥근 면 위 평평한 간판(편집기에서 바꿀 수 있게)
    t = radians(a); r = rad(a) + .3; m = cc + np.array((cos(t), sin(t))) * r; d = np.array((sin(t), -cos(t))) * wd / 2; sign(k, tuple(m - d), tuple(m + d), y, y + h, 0) if (d[0] * sin(t) - d[1] * cos(t)) < 0 else sign(k, tuple(m - d), tuple(m + d), y, y + h, 0)
def rad(a): v = np.array((cos(radians(a)), sin(radians(a)))); return max(float(((w.a + w.u * w.L * t) - cc) @ v) for w in LG for t in (0, 1))
csg('bp', 35, 11.5, H - .7, 2.2); csg('bp2', 95, 12.5, H - .6, 1.7); csg('bpb', 48, 7.2, yb + 6.2, 5.4)
sh_ = [('kerz',), ('zc',), ('pag',), ('lemon',)]
for i, w in enumerate(LG):                               # 1층 진열창과 차양
    y = min(yg(w, 0), yg(w, w.L)); n = max(1, round(w.L / 4.6)); [w.pic(_q.choice(('sf_blk', 'sf_grey')), w.L * j / n + .05, w.L * (j + 1) / n - .05, .06, y, y + 2.8, w.L / n / 5) for j in range(n)]; w.box('paint', 0, w.L, 0, .5, y + 2.8, yb + 4.3, '#8f8b85', 'frltb')
    if i % 3 != 1: awn(w, 0, w.L, y + 2.6, 1.1, _q.choice(['#4a4648', '#3a3436', '#a8323c']), .4)
EE, WW = [max((w for w in W_ if w.n[0] * s > .9), key=lambda w: w.L) for s in (1, -1)]
for w, t in ((EE, .55), (WW, .6)):
    s = w.L * t; y = yg(w, s); w.box('spb', s - 2.6, s + 2.6, 0, .8, y - .4, H + 3.2, None, 'frltk'); w.pic('sf_blk', s - 1.7, s + 1.7, .84, y, y + 4.2, 1); w.box('paint', s - 3, s + 3, 0, 2.2, y + 4.4, y + 4.8, '#5a4a48', 'frltb'); w.sg('bpad', s - 1.8, s + 1.8, .86, y + 5.4, y + 11.4); w.sg('bpg', s - 2.2, s + 2.2, .86, H - .4, H + 2.2)
for i, (k, a) in enumerate((('lemon', 128), ('zc', 150), ('pag', 62), ('kerz', 95))): w = R_(a); y = yg(w, w.L / 2); bd(w, k, 0, w.L, y + 2.95, y + 3.75, .62)
for P, h, m, r_ in ((((1722, 1305), (1805, 1300), (1808, 1335), (1725, 1340)), 2.6, 'epw', 'groofc'), (((1790, 1258), (1830, 1256), (1832, 1290), (1792, 1292)), 2.2, 'epw', 'jegl'), (((1650, 1262), (1700, 1260), (1700, 1290), (1652, 1292)), 1.4, 'paint', None), (((1832, 1244), (1846, 1243), (1848, 1290), (1834, 1291)), 1.6, 'paint', None)): rbox(P, H, h, m, '#c4c4be' if m == 'paint' else None, r_)
out('kh', 'KwangheeBelpost', D(1745, 1080))

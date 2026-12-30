# ── 무학중학교 ──
GRP[0] = '무학중학교'; y0 = Y(YS); WH = '#e8e8e5'; F = 3.6
def deco(w, y, n, fh, c_lo, c_hi, seed=0, zinc=True, win='swin', skip=(), low=0):      # 층마다 창띠 + 색띠, 군데군데 징크 상자
    if w.L < 3.2: return
    r = random.Random(seed)
    for i in range(low, n):
        if i in skip: continue
        yy = y + i * fh; wins(w, yy, win, 2.6, 1.75, .35, 1.0, .5, w.L - .5); c = c_lo if i < n / 2 else c_hi
        if c and i < n - 1 or (c and seed % 2): a = r.choice([0, 0, .25, .4]) * w.L; b_ = min(w.L, a + r.uniform(.45, .8) * w.L); band(w, yy + 2.86, yy + fh + .92, c, a, b_, .16)
        w.box('paint', 0, w.L, 0, .1, yy + .82, yy + .96, '#c9c9c5', 'ft')
    if zinc and w.L > 14:
        for s in np.arange(5, w.L - 5, 13): w.box('zinc', s, s + 4.4, 0, .75, y + fh * (n - 2) + .4, y + fh * n + .3, None, 'frltb'); w.pic('dwin', s + .5, s + 3.9, .8, y + fh * (n - 1) + .7, y + fh * (n - 1) + 2.1)
hN = 4 * F; wsN = shell(B['mN'], y0, hN, 'white', None, .7, '#a9adb0')
nf = [w for w in wsN if w.n[1] < -.6]
for i, w in enumerate(sorted(nf, key=lambda w: -w.L)):    # 행당로 쪽: 주황 골판띠가 층마다 어긋난다
    if w.L < 12: continue
    for fl in range(4): wins(w, y0 + fl * F, 'swin', 2.6, 1.7, .5, 1.0, .5, w.L - .5)
    for fl, a, b_ in ((0, .5, 1), (1, .0, .62), (1, .7, 1), (2, .22, .9), (3, .0, .3), (3, .46, 1)): band(w, y0 + fl * F + 2.78, y0 + (fl + 1) * F + .94, 'corro', a * w.L, b_ * w.L, .5)
    for s in np.arange(3, w.L, 9): w.box('paint', s, s + .14, 0, .62, y0, y0 + hN, '#d9d9d5', 'frl')
for i, w in enumerate(wsN):
    if w in nf: continue
    if w is min(wsN, key=lambda v: v.a[1] * 2 + v.u[1] * v.L if v.n[0] < -.6 and v.L > 5 else 1e9):      # 골목 모퉁이: 흰 벽에 깔때기 창
        for s, yy, a, h, c in ((.12, 1.6, 1.8, 2.2, YEL), (.12, 6.0, 1.9, 3.0, PURP), (.12, 10.6, 1.7, 2.9, GRY), (.55, 4.2, 1.6, 2.2, TEAL), (.56, 8.0, 1.6, 2.5, TEAL), (.55, 11.4, 1.5, 2.2, NAVY)): s * w.L + a < w.L and funnel(w, s * w.L, y0 + yy, a, h, c)
    elif w is max(wsN, key=lambda v: v.a[0] * 2 + v.u[0] * v.L if v.n[0] > .5 and v.L > 5 else -1e9): band(w, y0 + 4.5, y0 + 11.6, 'corry', 0, w.L * .34, .3); w.sg('mname', w.L * .3, w.L * .98, .1, y0 + 12.6, y0 + 14.4); wins(w, y0 + F * 2, 'tglass', 1.6, 4.5, 1, .3, w.L * .55, w.L * .95)
    else: deco(w, y0, 4, F, 'corro', 'corry', i)
wsS = shell(B['mS'], y0, hN - F, 'white', None, .7, '#a9adb0'); [deco(w, y0, 3, F, 'corro', 'corry', i + 3) for i, w in enumerate(wsS)]
wsT = shell(B['mT'], y0, hN + 3.4, 'white', None, .6, '#c9cbcb'); [w.face('bglass', w.L * .3, w.L * .55, .06, y0 + 1, y0 + hN + 2) for w in wsT if w.L > 3]
wsW = shell(B['mW'], y0, 3 * F - .4, 'white', None, .7, '#b3b6b6'); [(band(w, y0 + F * .9, y0 + F * 1.75, 'corro'), band(w, y0 + F * 2.1, y0 + F * 3.0, 'corry'), wins(w, y0 + F * .92 - .2, 'swin', 2.6, 1.4, 1.4, 2.0, 1, w.L - 1, .2), wins(w, y0 + F * 2 - .3, 'swin', 2.6, 1.5, 2.6, 1.2, 1, w.L - 1, .2)) for w in wsW if w.L > 6]
for w in wsW:
    if w.L > 18: [(w.box('zinc', s, s + 3.6, 0, .9, y0 + .2, y0 + 3 * F, None, 'frltb'), w.pic('dwin', s + .5, s + 3.1, .95, y0 + F * 2 + .4, y0 + F * 2 + 2.0)) for s in (w.L * .3, w.L * .66)]
for q in (B['mN'], B['mS']):                              # 옥상 태양광
    c = q.representative_point()
for px, py, a in ((752, 197, .17), (752, 222, .17), (648, 370, -1.45), (656, 402, -1.45)):
    f = Fr(*D(px, py), a); h = y0 + (hN if py < 300 else hN - F); L_x = 10 if py < 300 else 4.5; Q = [f(-L_x, 1.6, h + .4), f(L_x, 1.6, h + .4), f(L_x, -1.6, h + 1.3), f(-L_x, -1.6, h + 1.3)]; quad('paint', *Q, None, '#2f4a78'); quad('paint', *Q[::-1], None, '#8a9098')
# 본관: 벽돌 밑동, 주황 기둥틀, 둥근 회색 지붕
P = B['mMain']; hM = 14.6; ws = shell(P, y0, hM, 'white', None, .2, '#6a6a6c'); q = [D(560 + x / 3, 100 + y / 3) for x, y in ((668, 495), (455, 830), (780, 1045), (1000, 695))]
for w in ws: w.face('dbrick', 0, w.L, .05, y0 - 1.2, y0 + 3.4); w.box('paint', 0, w.L, 0, .5, y0 + hM - 2.2, y0 + hM, '#dcdcda', 'frltb')
fE, fW = face_(ws, .85, .5), face_(ws, .5, -.85)
for w in ws:
    for fl in range(4): wins(w, y0 + fl * 3.5, 'swin', 2.4, 1.6, .9, 1.0, 1, w.L - 1, .09)
w = fE; [band(w, y0 + 3.3 + 3.5 * i, y0 + 4.2 + 3.5 * i, 'corro') for i in (0, 1, 2)]; [w.box('paint', s - .5, s + .5, 0, .9, y0 - .5, y0 + hM - 2.2, '#b9694a', 'frl') for s in (.6, w.L * .36, w.L * .64, w.L - .6)]; w.box('tglass', w.L * .38, w.L * .62, 0, .3, y0 + .2, y0 + hM - 3.2, None, 'frl'); w.box('paint', w.L * .34, w.L * .66, 0, 2.6, y0 + 3.4, y0 + 3.9, '#8f5a44', 'frltb'); w.sg('mcrest', w.L * .5 - .8, w.L * .5 + .8, .96, y0 + hM - 4.2, y0 + hM - 2.6); w.sg('mname2', w.L * .28, w.L * .72, .56, y0 + hM - 1.7, y0 + hM - .3)
w = fW; w.box('dbrick', w.L * .4, w.L * .64, 0, .6, y0 - .4, y0 + 8.4, None, 'frlt'); w.pic('tglass', w.L * .44, w.L * .6, .65, y0 + .1, y0 + 3.6); w.sg('mled', w.L * .45, w.L * .59, .68, y0 + 4.3, y0 + 5.4); w.sg('mcrest', w.L * .5, w.L * .54, .68, y0 + 6.0, y0 + 7.2); w.box('paint', w.L * .4, w.L * .64, 0, 2.6, y0 + 3.7, y0 + 4.05, '#4a4a4c', 'frltb')
barrel([q[0], q[1], q[2], q[3]], y0 + hM + .2, 2.0, '#5f5f61', 10, 1.0, 'paint', '#d9d9d6')
f = Fr(*D(804, 338), -.52); box3('bglass', f, -5, 5, -2.6, 2.6, y0 + hM + .6, y0 + hM + 2.9, None, 'nsewt')
for px, py, a, L_x, hh in ((873, 280, .95, 9.5, 3.6), (703, 343, .16, 8.5, 7.2), (775, 432, .95, 6.5, 3.6)): f = Fr(*D(px, py), a); box3('paint', f, -L_x, L_x, -1.3, 1.3, y0 + hh, y0 + hh + 3.0, '#c9cbca', 'nsewtb'); [box3('swin', f, -L_x + .4, L_x - .4, s * 1.32 - .01, s * 1.32 + .01, y0 + hh + .9, y0 + hh + 2.3, None, 'n' if s < 0 else 's') for s in (1, -1)]
# 정문 옆 계단탑(깔때기 창)과 청람관(체육관)
hT = 16.5; ws = shell(B['gT'], y0, hT, 'white', None, .7, '#77777a')
for w in ws:
    w.face('dbrick', 0, w.L, .05, y0 - 1.2, y0 + 3.0)
    if w.n[0] < -.5 or w.n[1] < -.6:
        r = random.Random(int(w.L * 10))
        for i in range(4):
            s = .6
            while s < w.L - 2.4: a = r.uniform(1.5, 2.6); h = r.uniform(1.5, 2.5); funnel(w, s, y0 + 3.5 + i * 3.1 + r.uniform(0, .5), a, h, r.choice([TEAL, PURP, GRY, YEL, NAVY]), *r.choice([(.08, .1), (.45, .1), (.1, .3)])); s += a + r.uniform(1.0, 2.2)
    else: [wins(w, y0 + i * F, 'swin') for i in range(1, 4)]
hU = 11.4; ws = shell(B['gM'], y0, hU, 'white', None, .5, '#c3c6c8'); [(w.face('dbrick', 0, w.L, .05, y0 - 1.2, y0 + 3.0), [wins(w, y0 + 3.4 * i, 'swin', 3.4, 1.5, .4) for i in (1, 2)]) for w in ws]
P = B['gym']; hG = 12.6; ws = shell(P, y0, hG, 'white', None, 0, '#c3c6c8')
for w in ws: w.face('dbrick', 0, w.L, .06, y0 - 1.2, y0 + 3.4); w.face('paint', 0, w.L, .08, y0 + 4.3, y0 + 8.6, None, '#c4633a'); w.face('corry', 0, w.L, .08, y0 + 9.4, y0 + 12.4); w.L < 30 and w.box('paint', w.L * .32, w.L * .4, 0, .7, y0 + 3.4, y0 + 8.8, '#b9592f', 'frlt')
q = [np.array(D(560 + x / 3, 100 + y / 3)) for x, y in ((1105, 142), (1370, 88), (1462, 510), (1195, 565))]; barrel(q, y0 + hG, 3.6, '#d6dade', 12, 1.4, 'paint', '#e3e4e2')
for w, k in ((face_(ws, 0, -1), 'mgymn'), (face_(ws, 0, 1), 'mgyms')): c = w.L / 2; w.sg(k, c - 6.6, c + 6.6, .12, y0 + hG + .35, y0 + hG + 1.5) if k == 'mgymn' else w.sg(k, c - 3, c + 3, .12, y0 + hG + .7, y0 + hG + 2.2)
ws = shell(B['gS'], y0, 4.2, 'white', None, .4, '#c9c3b8'); [w.pic('tglass', .5, w.L - .5, .06, y0 + .3, y0 + 3.4, max(1, round(w.L / 3.4))) for w in ws if w.n[1] > .3 and w.L > 2]
# 교문·담·방음벽
GRP[0] = '무학중 교문'
def pillar(p, w_, h, m='obrick', cap=.55, y=None): f = Fr(*p, 0); y = YG(*p) if y is None else y; box3(m, f, -w_, w_, -w_, w_, y - 1, y + h, None, 'nsew'); box3('rough', f, -w_ - .12, w_ + .12, -w_ - .12, w_ + .12, y + h, y + h + cap, None, 'nsewtb')
def wallrun(P, h, m='obrick', cap='#8a4a38', H=None, th=.3): slab(P, ys(P) if H is None else H, h, m, th, None, cap)
g0, g1, g2, g3 = D(816, 147), D(848, 137), D(853, 135), D(862, 132)
for p in (g0, g1, g3): pillar(p, .6, 2.6)
wallrun(along(LineString([g3, D(884, 124), D(893, 113)]), 3), 1.7); wallrun(along(LineString([D(800, 151), g0]), 3), 1.9)
def leafgate(a, b_, h=1.8):                               # 흰 철문
    f = [np.array(a), np.array(b_)]; fence([tuple(f[0]), tuple(f[1])], 'wpick', h, '#f0f1ee', ys(f), .1)
leafgate(g0, tuple(np.array(g0) + (np.array(g1) - g0) * .42)); leafgate(tuple(np.array(g1) + (np.array(g3) - g1) * .15), g3)
for p in (D(818, 141), D(850, 131)): cyl('paint', X(p[0]), Z(p[1]), YG(*p) - .3, YG(*p) + 5.6, .07, n=6, col='#b9bec4')
w = Wall(D(850, 131), D(818, 141)); yy = YG(*g0); w = w if w.n[1] < 0 else Wall(D(818, 141), D(850, 131)); w.sg('mban', .3, w.L - .3, .05, yy + 4.0, yy + 5.5); w2 = Wall((w.P(w.L, 0, 0)[0] * S + OX, w.P(w.L, 0, 0)[2] * S + OZ), (w.P(0, 0, 0)[0] * S + OX, w.P(0, 0, 0)[2] * S + OZ)); w2.sg('mban', .3, w.L - .3, .05, yy + 4.0, yy + 5.5)
f = Fr(*D(806, 160), .3); yy = YG(*D(806, 160)); box3('paint', f, -1.3, 1.3, -1.1, 1.1, yy - .3, yy + 2.5, '#d9d8d2', 'nsew'); box3('paint', f, -1.6, 1.6, -1.4, 1.4, yy + 2.5, yy + 2.8, '#55585c', 'nsewtb'); [box3('shopw', f, -1, 1, s * 1.12 - .01, s * 1.12 + .01, yy + 1, yy + 2.2, None, 'n' if s < 0 else 's') for s in (1, -1)]
def noise_wall(P, H, h=5.0, base=.7):                     # 방음벽: 돌 밑단 + 기둥 + 투명판
    slab(P, H, base, 'nstone', .5, None, '#a5a39c'); u = 0
    for i in range(len(P) - 1): a, b_ = P[i], P[i + 1]; u = two('signnw', a, b_, Y(H[i]) + base, Y(H[i + 1]) + base, Y(H[i]) + base + h, Y(H[i + 1]) + base + h, u)
    for p, h0 in zip(P, H): bar('paint', V3(p, Y(h0) + base - .1), V3(p, Y(h0) + base + h + .15), .17, '#aab2c2')
P = edge(SC, (594, 184), (797, 134), .5, 4.05); noise_wall(P, OH(P))
hedge = lambda P, r=.55, c=None, st=1: [bush(*p, R0.uniform(r * .8, r * 1.15), c or R0.choice(['#7fa63c', '#6d8f3a', '#8a6a4a', '#93b040', '#5f8a3c'])) for p in P[::st]]
P = edge(SC, (893, 112), (1283, 20), .5, 3.4); H = np.maximum(OH(P), YS); slab(P, H - .4, .5, 'pstone', .4, None, '#a5a39c'); fence(P, 'gfen', 1.35, '#8cc05a', H + .2, .09)
P = edge(SC, (893, 112), (1283, 20), 2.6, 3); hedge([p for p in P if shapely.contains_xy(SC, *p) and not B['brick'].buffer(1).contains(Point(p)) and not COURT.buffer(1).contains(Point(p))], .5, '#5f8a3c')
# 골목(무학로) 벽돌담과 학 장식, 지하주차장 비탈
GRP[0] = '무학로 담장'; P = edge(SC, (572, 196), (590, 410), .55, 3); wallrun(P, 1.75, H=OH(P))
R1 = random.Random(3)
for i in range(1, len(P) - 1, 2):                         # 흰 학
    a, b_ = np.array(P[i + 1]), np.array(P[i]); w = Wall(a, b_); w = w if w.n[0] < 0 else Wall(b_, a); s, yy, k = w.L * .5, Y(float(OH([P[i]])[0])) + R1.uniform(.75, 1.05), R1.uniform(.7, 1.0); T_ = lambda *q: [w.P(s + x * k, .19, yy + v * k) for x, v in q]
    for t in (((-.55, .1), (0, 0), (-.1, .16)), ((-.1, .0), (.35, .03), (0, .18)), ((-.05, .12), (.22, .1), (.3, .62)), ((.3, .03), (.62, .22), (.34, .1))): tri('paint', *T_(*t), ((0, 0),) * 3, '#eef0ee'); tri('paint', *T_(*t)[::-1], ((0, 0),) * 3, '#eef0ee')
_i = len(P) - 2; w = Wall(P[_i], P[_i - 2]); w = w if w.n[0] < 0 else Wall(P[_i - 2], P[_i]); w.sg('mhroad', .4, 2.4, .2, Y(float(OH([P[_i]])[0])) + .6, Y(float(OH([P[_i]])[0])) + 1.1)
for i, c in enumerate(('#2f9a4a', '#ee7a2a', '#3a8fd8', '#d0322f')):      # 골목 플라스틱 의자
    f = Fr(P[4][0] - 1.0, P[4][1] + 1.0 + i * .85, 0); yy = Y(float(OH([P[4]])[0])); box3('paint', f, -.22, .22, -.22, .22, yy + .36, yy + .44, c, 'nsewtb'); box3('paint', f, .18, .24, -.22, .22, yy + .4, yy + .85, c, 'nsewt'); box3('paint', f, -.18, .18, -.04, .04, yy, yy + .36, '#55585c', 'nsew')
w = max((w for w in wsN if w.n[0] < -.5), key=lambda w: w.L); w.sg('mpark', .4, 2.6, .12, y0 + 2.3, y0 + 2.8)
# 운동장: 골대, 조명 기둥, 철망
def goal(p, a, w_=2.6, h=2.1): f = Fr(*p, a); yy = YG(*p); [cyl('paint', *(lambda q: (q[0], q[2]))(f(0, s * w_, 0)), yy, yy + h, .05, n=5, col='#f1f2f0') for s in (1, -1)]; bar('paint', f(0, -w_, yy + h), f(0, w_, yy + h), .1, '#f1f2f0'); [bar('paint', f(0, s * w_, yy + h), f(-1.4, s * w_, yy), .05, '#d9dbd9') for s in (1, -1)]
goal(D(878, 516), 1.35); goal(D(982, 354), -1.75)
YF = lambda x, z: np.full(np.shape(x), YH + .06)
def lines(P, close=True, w=.12, col='#f3f4f0', dy=.03): strip('paint', LineString([*P, P[0]] if close else P), w * S, dy, 4, 0, YF, col)
_q4 = lambda *q: D_(*[(1000 + x / 2.5, y / 2.5) for x, y in q]); T0 = _q4((240, 706), (774, 600), (853, 1005), (352, 1100)); lines(T0); mid = lambda a, b_: tuple((np.array(a) + b_) / 2); m0, m1 = mid(T0[0], T0[1]), mid(T0[3], T0[2]); lines([m0, m1], False); c = np.array(mid(m0, m1)); lines([tuple(c + 11 * np.array((cos(t), sin(t)))) for t in np.linspace(0, 2 * pi, 25)[:-1]])
for a, b_, d in ((T0[1], T0[2], T0[0]), (T0[0], T0[3], T0[1])):      # 벌칙 구역
    a, b_, d = np.array(a), np.array(b_), np.array(d); u = (d - a) / dist(a, d)
    for r0, Lx in ((.24, 17), (.37, 7.5)): lines([tuple(a + (b_ - a) * r0), tuple(a + (b_ - a) * r0 + u * Lx), tuple(a + (b_ - a) * (1 - r0) + u * Lx), tuple(a + (b_ - a) * (1 - r0))], False)
    g_ = (a + b_) / 2; goal(tuple(g_), atan2(-u[1], u[0]), 3.0, 2.3)
for d_, c_1 in ((1.6, '#f0e4dc'), (3.2, '#f0e4dc')): lines(list(C4((190, 668), (800, 556), (893, 1030), (285, 1146)).buffer(-d_, join_style=2).exterior.coords)[:-1], True, .07, c_1, .02)
YF = lambda x, z: np.full(np.shape(x), YS + .05); Q = _q4((235, 258), (618, 175), (690, 478), (306, 560)); lines(Q, True, .1); lines([mid(Q[0], Q[3]), mid(Q[1], Q[2])], False, .1)
P = along(LineString(_q4((222, 236), (636, 146), (712, 492), (292, 582), (222, 236))), 6); P = [p for p in P if not B['brick'].buffer(.6).contains(Point(p))]; run = [[P[0]]]
for a, b_ in zip(P, P[1:]): run[-1].append(b_) if dist(a, b_) < 8 else run.append([b_])
for r in run: len(r) > 1 and (fence(r, 'wire', 4.2, '#4aa860', None, .1), [two('paint', a, b_, YG(*a), YG(*b_), YG(*a) + 1.7, YG(*b_) + 1.7, 0, '#2f8a66') for a, b_ in zip(r, r[1:])])
P = along(LineString(_q4((800, 556), (893, 1030))), 7); fence(P, 'wire', 3.2, '#58b8a0', None, .08)
# ── 무학여자고등학교 ──
GRP[0] = '무학여고'
P = B['brick']; hB = 3.2; FB = 3.7; top = y0 + hB + 3 * FB      # 필로티 벽돌 동
for w in walls(P):
    w.face('paint', 0, w.L, 0, y0 + hB, top + .6, None, '#aca49c'); w.back('paint', 0, w.L, -.2, top, top + .6, '#a9a8a2'); w.top('paint', 0, w.L, -.24, .3, top + .6, '#c9ced4'); r = random.Random(int(w.L * 7)); n = max(1, round(w.L / 9)); st = w.L / n
    for i in range(3):
        yy = y0 + hB + i * FB
        for j in range(n):
            br = (i + j) % 2 == 0; br and w.box('obrick', st * j, st * (j + 1), 0, .3, yy + .5, yy + FB, None, 'frltb'); o = .34 if br else .05; a, b_ = st * j + st * .2, st * (j + 1) - st * .2; w.box('paint', a - .15, b_ + .15, o - .04, o + .12, yy + 1.15, yy + 2.75, '#c3cad2', 'frltb'); w.pic('bwin', a, b_, o + .13, yy + 1.27, yy + 2.63, max(1, round((b_ - a) / 2.6)))
        w.box('paint', 0, w.L, 0, .36, yy, yy + .5, '#c3cad2', 'frltb')
    for s in np.arange(.4, w.L, 6): w.box('paint', s, s + .7, -.7, 0, y0 - .4, y0 + hB, '#b3b2ae', 'frlk')
poly('paint', P, top, True, '#4f9a72'); poly('paint', P, y0 + hB, False, '#c9b9b0'); poly('conc', P.buffer(.1), y0 + .02); f = Fr(*D(1036, 116), .22); box3('obrick', f, -4, 4, -3, 3, y0 - .2, y0 + hB, None, 'nsew'); f = Fr(*D(1040, 125), .22); box3('paint', f, -3, 3, -2.4, 2.4, top, top + 3, '#c9cbc9', 'nsewt'); cyl('paint', X(D(1050, 150)[0]), Z(D(1050, 150)[1]), top, top + 1.4, .7, n=8, col='#9aa0a4')
y0 = Y(YH)                                               # 여기부터 무학여고 마당 높이
FH = 3.55; hF = 4 * FH; P = B['hF']; ws = shell(P, y0, hF, 'stile', None, .9, '#5f9478', '#a9c4d8')      # 본관
for i, w in enumerate(ws):
    for fl in range(4): wins(w, y0 + fl * FH, 'swin', 2.7, 1.8, .55, .95, .8, w.L - .8)
    w.box('paint', 0, w.L, 0, .22, y0 + hF - .1, y0 + hF + .9, '#8fb0d0', 'frt')
def bay(w, s0, s1, ped=False): w.box('tglass', s0, s1, 0, .5, y0 + .2, y0 + hF + .4, None, 'frlt'); [w.box('stile', s - .5, s + .5, 0, .7, y0 - .4, y0 + hF + .7, None, 'frlt') for s in (s0, s1)]
fN = sorted([w for w in ws if w.n[1] < -.6], key=lambda w: -w.L)[:3]; fN = sorted([w for w in fN if w.L > 10], key=lambda w: -w.L); wE = max(fN, key=lambda w: w.a[0] + w.u[0] * w.L / 2); wW = min(fN, key=lambda w: w.a[0] + w.u[0] * w.L / 2)
w = wE; c = w.L * .55; bay(w, c - 3.6, c + 3.6)          # 박공 달린 가운데 유리창
for sgn in (0, 1): A_ = [w.P(c - 4.6, .75, y0 + hF + .7), w.P(c + 4.6, .75, y0 + hF + .7), w.P(c, .75, y0 + hF + 3.0)]; tri('paint', *(A_ if not sgn else A_[::-1]), ((0, 0),) * 3, '#d9d8d2')
w.sg('hcrest', c - .7, c + .7, .82, y0 + hF + .75, y0 + hF + 2.1); (lambda e: e.sg('hname', 1, min(e.L * .42, 16), .3, y0 + hF - .02, y0 + hF + 1.3))(w)
w.box('paint', c + 4.8, c + 8.2, 0, .9, y0 - .4, y0 + hF + 2.2, '#cfd0cd', 'frlt')
w = wW; c = w.L * .55; bay(w, c - 1.8, c + 1.8); w.box('paint', c - 6, c + 6, 0, 3.4, y0 + 3.2, y0 + 3.7, '#dcdcd8', 'frltb'); [w.box('paint', s - .2, s + .2, 2.9, 3.2, y0 - .3, y0 + 3.2, '#cfcfcb', 'frlk') for s in (c - 5.4, c, c + 5.4)]; w.sg('hban', c - 5.9, c + 5.9, 3.45, y0 + 3.0, y0 + 4.3); w.pic('fitg', c - 3, c + 3, .08, y0, y0 + 2.7)
wL = min(ws, key=lambda w: w.n[0]); wL.box('paint', -.3, wL.L + .3, 0, .5, y0 + hF - 1, y0 + hF + 1.2, '#8c2f3a', 'frltb'); wW.box('paint', *((0, 9) if wW.u[0] > 0 else (wW.L - 9, wW.L)), 0, .4, y0 + hF - .9, y0 + hF + 1.3, '#8c2f3a', 'frltb')
wEe = max(ws, key=lambda w: w.n[0]); f = Fr(*D(1395, 478), .2)
LIL, BRN = '#cbc3c6', '#4b3f3d'
for k, nf_ in (('hBw', 3), ('hBe', 4)):                   # 뒷건물: 연보라 벽, 밤색 처마
    ws = shell(B[k], y0, nf_ * 3.4, 'paint', LIL, .2, '#6d9a7e')
    for w in ws:
        band(w, y0 + nf_ * 3.4 - .5, y0 + nf_ * 3.4 + .75, 'paint', 0, None, .5, BRN)
        for fl in range(nf_): w.L > 12 and wins(w, y0 + fl * 3.4, 'swin', 2.6, 1.7, .9, .9, 1, w.L - 1); w.L <= 12 and wins(w, y0 + fl * 3.4, 'gwin', 1.6, 1.4, 3, 1.0)
        if w.L > 12: [w.box('paint', 0, w.L, 0, .12, y0 + fl * 3.4 + .7, y0 + fl * 3.4 + .86, '#e6e1e2', 'ft') for fl in range(nf_)]
f = Fr(*D(1285, 607), .17); box3('paint', f, -2.5, 2.5, -3.4, 3.4, y0 + 13.6, y0 + 16, '#b9c9d4', 'nsewt')
for px, py, a in ((1122, 575, 1.4), (1355, 541, 1.4)): f = Fr(*D(px, py), a); box3('paint', f, -5.6, 5.6, -1.7, 1.7, y0 + 3.4, y0 + 10, '#d3d2cf', 'nsewtb'); [box3('swin', f, -5, 5, s * 1.72 - .01, s * 1.72 + .01, y0 + 3.4 * i + 1, y0 + 3.4 * i + 2.6, None, 'n' if s < 0 else 's') for s in (1, -1) for i in (1, 2)]
ws = shell(B['hQ'], y0, 4 * 3.4, 'lgran', None, .8, '#5f9478'); [[wins(w, y0 + fl * 3.4, 'dwin' if w.L < 8 else 'swin', 2.2, 1.9, .5, .8) for fl in range(4)] for w in ws if w.L > 3]
IV = '#efe6da'; P = B['hG']; hS = 11.4; ws = shell(P, y0, hS, 'dbrick', None, .1, '#a9c3dc')      # 체육관: 상아색 박공에 청록 글씨
for w in ws:
    n = max(2, round(w.L / 5.2)); [w.box('paint', w.L * i / n - .45, w.L * i / n + .45, 0, .45, y0 - .5, y0 + hS, IV, 'frl') for i in range(n + 1)]; band(w, y0 + 3.3, y0 + 4.8, 'paint', 0, None, .6, IV); band(w, y0 + hS - .3, y0 + hS + .5, 'paint', 0, None, .5, IV)
    for i in range(n): a = w.L * (i + .5) / n; w.box('paint', a - 1.45, a + 1.45, 0, .2, y0 + 7.4, y0 + 9.4, IV, 'frltb'); w.pic('dwin', a - 1.2, a + 1.2, .24, y0 + 7.6, y0 + 9.2); w.pic('dwin', a - 1.6, a + 1.6, .08, y0 + .9, y0 + 2.9)
q = [np.array(D(900 + x / 2, 420 + y / 2)) for x, y in ((1135, 452), (1160, 625), (822, 690), (785, 517))]; a0, a1, a2, a3 = q; r0, r1 = (a0 + a1) / 2, (a2 + a3) / 2; yb = y0 + hS + .4; yt = yb + 3.4; ax = (r1 - r0) / dist(r0, r1) * 1.0
for A_, B_2, C_1, D_1 in ((a1 - ax, a2 + ax, r1 + ax, r0 - ax), (a3 + ax, a0 - ax, r0 - ax, r1 + ax)): Q = [V3(A_, yb), V3(B_2, yb), V3(C_1, yt), V3(D_1, yt)]; c = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[3], Q[0])); Q = Q if c[1] > 0 else Q[::-1]; quad('paint', *Q, None, '#a3bdd8'); quad('paint', *[(v[0], v[1] - .15, v[2]) for v in Q[::-1]], None, '#e0d8cc')
for a, b_, c in ((a0, a1, r0), (a2, a3, r1)): [tri('paint', *T_, ((0, 0),) * 3, IV) for T_ in ([V3(a, yb - .4), V3(b_, yb - .4), V3(c, yt - .1)], [V3(b_, yb - .4), V3(a, yb - .4), V3(c, yt - .1)])]
w = face_(ws, 1, .2); GRP[0] = '무학여고 체육관'; w.sg('hgym', w.L * .08, w.L * .92, .62, y0 + hS - .75, y0 + hS + .75); w.sg('hcrest2', w.L / 2 - .8, w.L / 2 + .8, .1, yb + .75, yb + 2.3)
ws = shell(B['hGs'], y0, 8.4, 'paint', LIL, .3, '#c9cbc9'); [(band(w, y0 + 7.6, y0 + 8.9, 'paint', 0, None, .4, '#d9d2d4'), [wins(w, y0 + 3.6 * i, 'swin', 3.0, 2.2, .7, 1.0) for i in (0, 1)]) for w in ws]
def hip(P, yy0, yy1, ov, col='#b8423c', dk='#96342f'):    # 모임지붕
    g = P.buffer(ov, join_style=2).simplify(.4); r = np.array(P.minimum_rotated_rectangle.exterior.coords)[:3]; e = sorted([(np.hypot(*(r[i + 1] - r[i])), tuple(r[i + 1] - r[i])) for i in range(2)]); ax_ = np.array(e[1][1]) / e[1][0] * max(0, (e[1][0] - e[0][0]) / 2); c = np.array(P.centroid.coords[0]); R_ = [c - ax_, c + ax_]; q = [np.array(p) for p in list(g.exterior.coords)[:-1]]
    for a, b_ in zip(q, q[1:] + q[:1]):
        ra, rb = [min(R_, key=lambda t: np.hypot(*(t - p))) for p in (a, b_)]; k = col if abs(a[0] - b_[0]) > abs(a[1] - b_[1]) else dk; F_ = [V3(a, yy0), V3(b_, yy0), V3(rb, yy1)] + ([V3(ra, yy1)] if dist(ra, rb) > .1 else [])
        for T_ in ((0, 1, 2), (0, 2, 3))[:len(F_) - 2]: tri('paint', *[F_[i] for i in T_], ((0, 0),) * 3, k); tri('paint', *[F_[i] for i in T_[::-1]], ((0, 0),) * 3, k)
    poly('paint', g, yy0 - .05, False, '#d9d5cb')
ya = Y(YA); ws = shell(B['red'], ya, 3.6, 'obrick', None, 0, '#b8423c'); [wins(w, ya, 'gwin', 1.8, 1.4, 1.8) for w in ws]; hip(B['red'], ya + 3.6, ya + 6.6, 1.6)
slide(*D(1445, 872), .3); swing(*D(1425, 905), .6); [bush(*D(x, y_), .6) for x, y_ in ((1420, 870), (1460, 900), (1400, 890))]
y0 = Y(YS)
for k, c in (('shed', '#5f9478'), ('shed2', '#c9c0ae')): ws = shell(B[k], y0, 3.0, 'paint', '#cfc9bd', .15, c); [wins(w, y0, 'dwin', 1.6, 1.2, 2.4) for w in ws if w.n[1] < 0]
ws = shell(B['club'], y0, 2.9, 'paint', '#e0a050', .25, '#5f9478'); [w.face('bbrick', 0, w.L, .05, y0 - .8, y0 + 1.9) for w in ws]; f = Fr(*D(1268, 86), 1.78); box3('bbrick', f, -4.5, 3, -1.7, 1.7, y0 + 2.9, y0 + 5.4, None, 'nsew'); box3('paint', f, -5, 3.5, -2.2, 2.2, y0 + 5.4, y0 + 5.7, '#e8a848', 'nsewtb')
y0 = Y(YH)
# 트랙 서쪽 차양 관람석, 유리 지붕 통학로
Q = [np.array(p) for p in _q4((222, 748), (358, 728), (420, 1070), (312, 1100))]; n = 7
for i in range(n): a, b_, c, e = [Q[0] + (Q[3] - Q[0]) * t + (Q[1] + (Q[2] - Q[1]) * t - (Q[0] + (Q[3] - Q[0]) * t)) * s for t, s in ((i / n + .008, 0), (i / n + .008, 1), ((i + 1) / n - .008, 1), ((i + 1) / n - .008, 0))]; q = [V3(a, y0 + 3.2), V3(b_, y0 + 3.9), V3(c, y0 + 3.9), V3(e, y0 + 3.2)]; m = np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])); q = q if m[1] > 0 else q[::-1]; quad('paint', *q, None, '#8f959b'); quad('paint', *[(v[0], v[1] - .1, v[2]) for v in q[::-1]], None, '#5f8f8c'); [cyl('paint', X(p[0]), Z(p[1]), y0 - .1, y0 + 3.3, .09, n=6, col='#6a7076') for p in (a, b_)]
L = L_((1066, 262), (1080, 340), (1093, 420), (1108, 503)); P = along(L, 3.2); T_ = np.gradient(np.array(P), axis=0); T_ /= np.hypot(*T_.T)[:, None]; NN = np.c_[-T_[:, 1], T_[:, 0]] * 2.5; arc = [(-1, 2.5), (-.75, 3.2), (-.3, 3.6), (.3, 3.6), (.75, 3.2), (1, 2.5)]
for i in range(len(P) - 1):
    for (s0, h0), (s1, h1) in zip(arc, arc[1:]): q = [V3(np.array(P[i]) + NN[i] * s0, y0 + h0), V3(np.array(P[i]) + NN[i] * s1, y0 + h1), V3(np.array(P[i + 1]) + NN[i + 1] * s1, y0 + h1), V3(np.array(P[i + 1]) + NN[i + 1] * s0, y0 + h0)]; c = '#6a8fae' if i % 2 else '#5c81a0'; quad('paint', *q, None, c); quad('paint', *q[::-1], None, c)
    i % 2 == 0 and [cyl('paint', X((np.array(P[i]) + NN[i] * s)[0]), Z((np.array(P[i]) + NN[i] * s)[1]), y0 - .1, y0 + 2.55, .08, n=5, col='#7a858c') for s in (-1, 1)]
# 본관 앞 계단과 화단
f = Fr(*D(1243, 489), .17)
# 정문(至誠)·경비실·담
GRP[0] = '무학여고 정문'; ga, gb = D(1417, 262), D(1442, 282); yy = YG(*ga); YF2 = Y(YS)
def gpost(p, q): w = Wall(p, q); w = w if w.n[0] > 0 else Wall(q, p); w.box('lgran', 0, w.L, -.9, 0, yy - .8, yy + 2.5, None, 'frlkt'); w.box('lgran', -.12, w.L + .12, -1.0, .12, yy + 2.5, yy + 2.7, None, 'frltbk'); return w
u = (np.array(gb) - ga) / dist(ga, gb); w = gpost(tuple(np.array(ga) - u * 4.2), tuple(np.array(ga) - u * .2)); w.sg('hji', .1, w.L - .1, .04, yy + 1.6, yy + 2.35); w.sg('hcrest2', w.L / 2 - .33, w.L / 2 + .33, .05, yy + 1.64, yy + 2.3); w.sg('hno', .4, 1.1, .04, yy + .9, yy + 1.35)
w = gpost(tuple(np.array(gb) + u * .2), tuple(np.array(gb) + u * 4.2)); w.sg('hhan', .15, w.L - .15, .04, yy + 1.8, yy + 2.3)
for a, s in ((np.array(ga), 1), (np.array(gb), -1)): [bar('paint', V3(a + u * s * i * .7, yy), V3(a + u * s * i * .7, yy + 1.55), .07, '#b9bdc0') for i in range(5)]; [bar('paint', V3(a, yy + h), V3(a + u * s * 2.8, yy + h), .05, '#a9adb0') for h in (.4, 1.0, 1.5)]
for p in (np.array(ga) - u * 1, np.array(gb) + u * 1): cyl('paint', X(p[0]), Z(p[1]), yy, yy + 7.4, .09, n=6, col='#b9bdc0')
P0 = B['guard']; ws = shell(P0, y0, 2.6, 'obrick', None, 0, '#e4e2db', skirt=1.0); poly('paint', P0.buffer(1.2, join_style=2), y0 + 2.62, False, '#d9d7d0'); poly('paint', P0.buffer(1.2, join_style=2), y0 + 3.2, True, '#e9e7e0'); [w.face('paint', 0, w.L, 0, y0 + 2.6, y0 + 3.2, None, '#e9e7e0') for w in walls(P0.buffer(1.2, join_style=2))]; [w.pic('shopw', .4, w.L - .4, .06, y0 + 1.0, y0 + 2.3) for w in ws if w.L > 3]
P = edge(SC, (1452, 292), (1478, 350), .5, 3); wallrun(P, 2.4, H=OH(P))
P = edge(SC, (1300, 118), (1404, 246), .6, 3.4); H = OH(P); slab(P, H - .4, .7, 'nstone', .4, None, '#a5a39c'); fence(P, 'wpick', 1.5, '#f0f1ee', H + .5, .1); hedge(edge(SC, (1300, 118), (1400, 244), 2.2, 2.4), .55)
w = Wall(P[-2], P[-6]); w = w if w.n[0] > 0 else Wall(P[-6], P[-2])
for i, k in enumerate(('zone1', 'zone2', 'gfz', 'quake')): s = .3 + i * 1.5; s + 1.3 < w.L and w.sg(k, s, s + 1.3, .3, Y(H[-3]) + .6, Y(H[-3]) + 1.9)
# 고산자로 쪽: 방음벽 → 격자 담 → 담쟁이 옹벽
P = edge(SC, (1481, 356), (1488, 690), .5, 4.05); noise_wall(P, OH(P)); hedge(edge(SC, (1481, 380), (1488, 690), 2.4, 4), .5)
P = edge(SC, (1488, 690), (1490, 762), .5, 3); H = OH(P); slab(P, H, 4.6, 'cwall2', .4, None, '#a5a39c'); fence([(p[0] + .5, p[1]) for p in P], 'trel', 4.2, None, H + .2)
P = edge(SC, (1491, 768), (1494, 928), .8, 3); H = ys(P); fence(P, 'wire', 1.6, '#4a7a4a', H, .08); [blob(X(p[0]), YG(*p) + .5, Z(p[1]), 1.6, .9, .8, R0.choice(['#5f8a3c', '#4f7a38', '#6d9a43'])) for p in P[::2]]
# 행당로8길 쪽: 색띠 넣은 흰 판 울타리와 살구나무
P = edge(SC, (640, 505), (1352, 862), .9, 3.2); H = OH(P); u = 0
for i in range(len(P) - 1): u = two('cpan', P[i], P[i + 1], Y(H[i]) - .3, Y(H[i + 1]) - .3, Y(H[i]) + 2.2, Y(H[i + 1]) + 2.2, u)
P = edge(SC, (1362, 872), (1440, 1010), .9, 3.2); fence(P, 'wire', 2.2, '#5fb03a', OH(P), .1)
# ── 육교 ── 초록 거더, 부챗살 난간, 흰 아치, 양쪽 계단
GRP[0] = '육교'; oa, ob = np.array(D(1475, 367)), np.array(D(1573, 367)); yo = Y(float(OUT(*[np.array([v]) for v in D(1475, 367)])[0])); yd = yo + 5.7; w = Wall(oa, ob); GN = '#3f9a72'
w.box('paint', -1, w.L + 1, -1.7, 1.7, yd - 1.1, yd - .12, GN, 'frltbk'); w.box('conc', -1, w.L + 1, -1.7, 1.7, yd - .12, yd, None, 'frltk')
for o_ in (1.62, -1.62):
    a, b_ = [np.array((w.P(s, o_, 0)[0] * S + OX, w.P(s, o_, 0)[2] * S + OZ)) for s in (-1, w.L + 1)]; fence([tuple(a + (b_ - a) * i / 12) for i in range(13)], 'fan', 1.35, '#b9c1cc', [yd * S] * 13, .1); pr = None
    for i in range(17): t = i / 16; p = w.P(-1 + (w.L + 2) * t, o_, yd + .2 + 5.2 * sin(pi * t)); pr is not None and bar('paint', pr, p, .22, '#d9dce0'); 0 < i < 16 and i % 2 == 0 and bar('paint', p, (p[0], yd + 1.3, p[2]), .05, '#c3c8ce'); pr = p
def flight(a, b_, wd, h0, h1):                            # 떠 있는 계단 a(아래) → b(위), raw
    a, b_ = np.array(a), np.array(b_); n = max(3, int(abs(h1 - h0) / .27)); u = (b_ - a) / dist(a, b_); v = np.array((-u[1], u[0])) * wd / 2
    for i in range(n):
        p, q = a + (b_ - a) * i / n, a + (b_ - a) * (i + 1) / n; h = Y(h0 + (h1 - h0) * (i + 1) / n); d = (h1 - h0) / n / S; Q = [V3(p - v, h), V3(p + v, h), V3(q + v, h), V3(q - v, h)]; m = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[3], Q[0])); Q = Q if m[1] > 0 else Q[::-1]; quad('conc', *Q); quad('paint', *Q[::-1], None, GN)
        Q = [V3(p + v, h - d), V3(p - v, h - d), V3(p - v, h), V3(p + v, h)]; quad('paint', *Q, None, GN); quad('paint', *Q[::-1], None, GN)
        for e in (1, -1): Q = [V3(p + v * e, h - d - .55), V3(q + v * e, h - .55), V3(q + v * e, h + .05), V3(p + v * e, h - d + .05)]; quad('paint', *Q, None, GN); quad('paint', *Q[::-1], None, GN)
    for e in (1, -1): fence([tuple(a + v * e), tuple(b_ + v * e)], 'rail', 1.05, None, [h0, h1])
gnd = lambda p: float(OUT(np.array([p[0]]), np.array([p[1]]))[0])
for c, sx in ((oa, 1), (ob, -1)):
    c = c + np.array((.6 * sx, 0)); g_ = gnd(c)
    for sz in (1, -1): foot_ = c + np.array((0, sz * 16.)); flight(tuple(foot_), tuple(c + np.array((0, sz * 2.6))), 3.2, gnd(foot_), yd * S)
    box3('paint', Fr(*c), -.6, .6, -.6, .6, Y(g_) - .5, yd - 1.0, GN, 'nsew'); box3('conc', Fr(*c), -1, 1, -1, 1, Y(g_) - .5, Y(g_) + .5, None, 'nsewt')
w3 = Wall(tuple(np.array(D(1520, 361))), tuple(np.array(D(1524, 361)))); w3 = w3 if w3.n[1] < 0 else Wall(tuple(np.array(D(1524, 361))), tuple(np.array(D(1520, 361))));

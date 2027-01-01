# 상가 줄·둥근 모퉁이·시계탑·주차장 입구 셋·정문 문주 — 2026년 6월 거리뷰를 보고 놓은 것. 조각마다 GLB를 따로 뽑는다(piece)
FRONT = [(204, 1247), (193, 1268), (182, 1297), (172, 1325), (163, 1350), (156, 1368), (153, 1380)]
CURVE = [(153, 1380), (157, 1389), (168, 1397), (181, 1409), (194, 1424), (207, 1432), (213.5, 1443.5)]
YT = Y(DA); GR_, FL_ = 'tile', 'flame'
GY = lambda w, s, o=.8: (lambda p: YG(p[0] * S + OX, p[2] * S + OZ))(w.P(s, o, 0))
NEWF = [0]; yN = lambda x, z: YG(*[float(v[0]) for v in layout.Fi([x], [z])])      # NEWF: 새 좌표로 바로 그리는 중
PIECES = {}
def piece(fn, title, at, h):                               # 자기 자리를 원점으로(새 좌표 raw, 높이 raw)
    if NEWF[0]: WD[0] = 1
    o = at if NEWF[0] else F1(at); o = (round(o[0], 1), round(o[1], 1)); shift(o); [s_[0].__setitem__(slice(None), [(p[0], p[1] - Y(h), p[2]) for p in s_[0]]) for s_ in G.values()]; PIECES[fn] = (o, h); save(os.path.join(OUTD, fn + '.glb'), title); G.clear(); NEWF[0] = 0
def bays(P, step): L = LineString(P); n = max(1, round(L.length / S / step)); return [Wall(*[(lambda q: (q.x, q.y))(L.interpolate(t / n, normalized=True)) for t in (i, i + 1)]) for i in range(n)]
def westw(w): a, b = [(p[0] * S + OX, p[2] * S + OZ) for p in (w.P(0, 0, 0), w.P(w.L, 0, 0))]; return w if w.n[0] < 0 else Wall(b, a)
def reveal(w, s0, s1, o0, o1, y0, y1, m=GR_):              # 움푹한 칸의 옆·위
    w.rt(m, s0, o0, o1, y0, y1); w.lt(m, s1, o0, o1, y0, y1); w.bot(m, s0, s1, o0, o1, y1)
def juliet(w, s0, s1, o, y, h=1.05, c='#25282b'):          # 검은 세로살 난간
    for q in np.arange(s0, s1 + .01, .13): w.box('paint', q - .012, q + .012, o, o + .03, y, y + h, c, 'f')
    w.box('paint', s0, s1, o - .01, o + .05, y + h - .05, y + h, c, 'ftbk'); w.box('paint', s0, s1, o - .01, o + .04, y + .06, y + .1, c, 'ft')
def steps_(w, s0, s1, o, g, top_): n = max(1, round((top_ - g) / .15)); [w.box('conc', s0, s1, o - .2, o + .36 * (n - i), g - .5, g + (top_ - g) * (i + 1) / n, '#c9c8c4', 'ftrl') for i in range(n)]
def awn(w, s0, s1, o, y, c, d=1.3): a, b, p, q = w.P(s0, o, y), w.P(s1, o, y), w.P(s1, o + d, y - .5), w.P(s0, o + d, y - .5); quad('paint', q, p, b, a, None, c); quad('paint', a, b, p, q, None, mulc(c, .6)); w.box('paint', s0, s1, o + d - .02, o + d, y - .75, y - .5, c, 'fk')
mulc = lambda c, k: '#' + ''.join('%02x' % int(int(c[i:i + 2], 16) * k) for i in (1, 3, 5))
# 상가 칸(북 → 남): (폭 비율, 1층 유리, 2층 유리, 띠벽 간판, 사이벽 간판, 그 밖)
BAY = [(.8, 'g_curt', None, None, None, 'north'), (.55, None, None, None, None, 'stair'), (1.05, 'g_yel', 'u_B', 'irum', 'geumb', 'yel'), (1.0, 'g_yel', 'u_A', 'jfloor', 'hanb', ''), (1.0, 'g_dark', 'u_B', 'soo', 'book', ''), (1.0, 'g_dark', 'u_A', 'wel', 'nail', ''), (1.0, 'g_yel', 'u_O', 'hsmark', 'geumb', 'yel'), (1.1, 'g_purp', 'u_O', 'choi', 'conv', ''), (1.05, 'g_dark', 'u_B', 'bliss', 'art', ''), (1.5, 'g_bake', 'u_A', 'lepus', 'tous', 'wide'), (.95, None, None, None, None, 'pier'), (.55, None, None, None, None, 'slot'), (1.15, 'g_dark', 'u_P', 'crown', None, 'awn')]
OP, OC, HO_ = .95, 1.38, 8.35                              # 띠벽·기둥이 나온 정도, 칸 높이
def shops():
    PART[0] = '금호로 상가'; L = LineString(FRONT); tot = sum(b[0] for b in BAY); d = 0
    for i, (r, lo, up, st, sl, ex) in enumerate(BAY):
        a, b = [L.interpolate(t / tot, normalized=True).coords[0] for t in (d, d + r)]; d += r; w = westw(Wall(a, b)); wl = w.L; g = min(GY(w, .5, 2), GY(w, wl - .5, 2)); gm = max(GY(w, .5, 2), GY(w, wl - .5, 2)); fl = gm + .42; hp = gm + HO_; cw = 1.05
        # 바라보는 쪽에서 왼쪽이 s=0. 기둥은 북쪽 끝(s 큰 쪽이 북인지에 상관없이 양 끝 반씩)
        for s0, s1 in ((-.04, cw / 2), (wl - cw / 2, wl + .04)): w.box(GR_, s0, s1, 0, OC, g - .6, hp + .55, None, 'frlt')
        w.box(GR_, -.06, wl + .06, 0, OP, hp, YT + .02, None, 'ftb'); w.box('conc', -.08, wl + .08, 0, OP + .09, YT - .02, YT + .16, '#cfcfcc', 'ftb'); s0, s1 = cw / 2, wl - cw / 2
        if ex == 'pier': w.face(GR_, s0, s1, OC, g - .6, hp + .55); w.top(GR_, s0, s1, 0, OC, hp + .55); continue
        if ex == 'slot':                                   # 높고 어두운 틈: 위에는 계단실 창, 아래는 골목 입구
            w.face(FL_, s0, s1, .06, g - .5, hp); w.face('paint', s0, s1, .1, g - .5, g + 3.3, None, '#24272a'); w.box(GR_, s0, s1, .1, .5, g + 3.3, g + 4.9, None, 'ftb'); w.pic('u_B', s0 + .2, s1 - .2, .12, g + 5.2, hp - .1, .5); w.box('paint', s1 + .1, s1 + .34, OC, OC + .12, g + 2.6, g + 3.1, '#e9ebec', 'frltb'); continue
        if ex == 'stair': w.face(GR_, s0, s1, .06, g - .5, hp); w.pic('g_dark', s0 + .2, s1 - .2, .1, fl, fl + 3.0, .5); steps_(w, s0, s1, .5, g, fl); w.pic('u_B', s0 + .3, s1 - .3, .1, g + 5, hp - .2, .5); continue
        if ex == 'north': w.face(GR_, s0, s1, .3, g + 3.9, hp); w.pic('g_curt', s0, s1, .1, fl - .1, g + 3.9, .8); w.bot(GR_, s0, s1, 0, .3, g + 3.9); w.box('paint', s0, s1, .1, .4, g - .5, fl - .1, '#a9a8ab', 'ft'); continue
        y2 = fl + 5.05; n = 1.5 if ex == 'wide' else 1
        w.top('conc', s0, s1, 0, OP + .15, fl, '#bdbcb8'); steps_(w, s0, s1, OP + .15, g, fl); w.pic(lo, s0, s1, .1, fl, fl + 3.55, n); w.box(GR_, s0, s1, .1, .42, fl + 3.55, y2, None, 'ftb'); w.pic(up, s0, s1, .1, y2, hp, n); juliet(w, s0 + .05, s1 - .05, .36, y2); reveal(w, s0, s1, 0, .1, fl, hp)
        if sl: lab(w, sl, wl / 2, fl + 3.85, .85, .48, min(s1 - s0 - .5, 4.6))
        if st == 'hsmark': lab(w, st, wl / 2, hp + .55, 2.5, OP + .06, 2.9)
        elif st == 'lepus': lab(w, 'lepus', wl * .72, hp + .2, 1.0, OP + .08, 4.8); lab(w, 'mago', wl * .26, hp + .3, .6, OP + .08, 3.4)
        elif st == 'crown': lab(w, 'raon', wl * .72, hp - .1, 1.0, OP + .2, 3.6); lab(w, 'crown', wl * .24, hp - .05, .7, OP + .2, 3.4)
        elif st: lab(w, st, wl / 2, hp + .28, 1.0, OP + .08, {'jfloor': 2.6, 'bliss': 2.8, 'choi': 6.4}.get(st, 4.2))
        for q in (s0 - .26, s1 + .04): w.box('paint', q, q + .2, OC, OC + .1, g + 4.3, g + 5.0, '#eceeee', 'frltb')      # 기둥 벽등
        if ex == 'yel': lab(w, 'hanbv', s0 + .36, fl + .5, 2.9, .62); w.box('paint', s0, s0 + .72, .42, .6, fl + .45, fl + 3.45, '#f0c83a', 'frltb')
        if ex == 'awn': awn(w, s0 + .1, s1 - .1, .42, fl + 3.3, '#1d1f21', 1.1); lab(w, 'down', wl / 2, fl + 3.55, .9, .5, 3.4)
    north(); warpG(); NEWF[0] = 1; curve(); piece('shops', 'HillstateShops', F1((181, 1330)), float(gha([170], [1330])[0]))
def curve():                                              # 모퉁이부터 시계탑 쪽까지 매끈한 곡면 벽
    from scipy.interpolate import splprep, splev             # 새 좌표에서 매끈하게 다시 긋고, 땅 모델의 벽보다 늘 바깥에 오게 민다
    PN = FP(POD); P = np.array([F1(p) for p in (FRONT[-2], *CURVE)]); tk, _ = splprep(P.T, s=22, k=3); Q = np.array(splev(np.linspace(0, 1, 400), tk)).T; k0 = np.argmin(np.hypot(*(Q - P[1]).T)); Q = Q[k0:]; BL = LineString(Q); Lm = BL.length / S; OB = max((PN.exterior.distance(Point(q)) / S for q in Q if PN.contains(Point(q))), default=0) + .06
    def at(s, o):                                          # 거리 s(m), 밖으로 o(m) → 모델 x,z
        o += OB; s = min(max(s, 0), Lm); a, b = [np.array(BL.interpolate(min(max(s + e, 0), Lm) * S).coords[0]) for e in (-.6, .6)]; u = (b - a) / np.hypot(*(b - a)); c = np.array(BL.interpolate(s * S).coords[0]); n = np.array((-u[1], u[0])); n = n if not PN.contains(Point(c + n * 6)) else -n; c = c + n * o * S; return X(c[0]), Z(c[1])
    def W_(s0, s1, o): a, b = at(s0, o), at(s1, o); a, b = [(p[0] * S + OX, p[1] * S + OZ) for p in (a, b)]; w = Wall(a, b); c = np.array(at((s0 + s1) / 2, o + 1)) - np.array(at((s0 + s1) / 2, o)); return w if w.n @ c > 0 else Wall(b, a)
    gnd = lambda s: yN(*(lambda p: (p[0] * S + OX, p[1] * S + OZ))(at(s, 2)))
    def sk(m, s0, s1, o, y0, y1, n=0, col=None):           # 곡면 한 장(무늬 이어서). n: 그림을 몇 번 되풀이
        k = max(1, round((s1 - s0) / 1.2)); T_s = np.linspace(s0, s1, k + 1); t = TX.get(m, (0, (1, 1)))[1]
        for a, b in zip(T_s, T_s[1:]):
            w = W_(a, b, o); flip = np.hypot(*(np.array(w.P(0, 0, 0))[::2] - np.array(at(a, o)))) > .05; u0, u1 = ((b, a) if flip else (a, b)); uv = lambda q: ((s1 - q) if flip else (q - s0)) * n / (s1 - s0) if n else (-q if flip else q) / t[0]
            quad(m, w.P(0, 0, y0), w.P(w.L, 0, y0), w.P(w.L, 0, y1), w.P(0, 0, y1), ((uv(u0), 1), (uv(u1), 1), (uv(u1), 0), (uv(u0), 0)) if n else ((uv(u0), -y0 / t[1]), (uv(u1), -y0 / t[1]), (uv(u1), -y1 / t[1]), (uv(u0), -y1 / t[1])), col)
    def lid(m, s0, s1, o0, o1, y, col=None, up=True):
        k = max(1, round((s1 - s0) / 1.2)); T_s = np.linspace(s0, s1, k + 1)
        for a, b in zip(T_s, T_s[1:]): q = [(*at(a, o0), y), (*at(b, o0), y), (*at(b, o1), y), (*at(a, o1), y)]; q = [(p[0], p[2], p[1]) for p in q]; n = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1]; quad(m, *(q if (n > 0) == up else q[::-1]), None, col)
    def side(m, s, o0, o1, y0, y1, d): p, q = at(s, o0), at(s, o1); v = [(p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y1, q[1]), (p[0], y1, p[1])]; quad(m, *v); quad(m, *v[::-1])
    def bx(m, s0, s1, o0, o1, y0, y1): sk(m, s0, s1, o1, y0, y1); lid(m, s0, s1, o0, o1, y1); lid(m, s0, s1, o0, o1, y0, None, False); side(m, s0, o0, o1, y0, y1, 0); side(m, s1, o0, o1, y0, y1, 1)
    def sg(k, s, y, h, o, wd):
        p, q = [np.array(at(s + e * wd / 2, o)) for e in (-1, 1)]; d = (q - p) / np.hypot(*(q - p)); o += max(abs(d[0] * (r - p)[1] - d[1] * (r - p)[0]) for r in [np.array(at(s + e * wd / 2, o)) for e in np.linspace(-.9, .9, 13)]); w = W_(s - wd / 2, s + wd / 2, o); lab(w, k, w.L / 2, y, h, .05 + .0, wd)
    g = gnd(5); O = 1.0; k9 = 9.6; yA, yB, yC = g + 4.05, g + 5.35, g + 8.55
    bx(GR_, 0, Lm, 0, O, yC, YT); lid('conc', 0, Lm, 0, O + .09, YT + .14, '#cfcfcc'); sk('paint', 0, Lm, O + .09, YT - .04, YT + .14, 0, '#c9c9c6')
    for s0, s1 in ((-.2, 1.1), (9.7, 10.7), (19.3, 20.6)): bx(GR_, max(s0, 0), s1, 0, O + .08, g - .8, yC)
    bx(GR_, 1.1, 19.3, 0, O, yA, yB); sk('g_brick', 1.1, 9.7, .2, g, yA, 1); sk('g_fold', 10.7, 19.3, .75, g + .1, yA, 1); lid('paint', 10.7, 19.3, .1, 1.7, yA - .02, '#1b1d1f'); bx('pbd', 10.9, 19.1, .7, 2.0, g - .5, g + .14)
    sk('teal', 1.1, 9.9, .55, yB, yC, 1); sk('teal2', 10.5, 19.3, .55, yB, yC, 1); bx(GR_, 9.9, 10.5, 0, .8, yB, yC)
    sg('napil', 5.6, yC + .25, .85, O + .12, 7.4); sg('soop', 12.4, yB - .95, .6, O + .1, 4.2); sg('ban10', 7.0, yB + .12, 1.25, O + .05, 4.0); [sk('paint', 1.1, 9.9, .95, y, y + .05, 0, '#26292c') for y in (yB + .35, yB + 1.0)]
    # 움푹한 베란다 칸 → 비스듬한 흰 벽과 홈통 → 작은 창 벽
    sk(GR_, 20.6, 24.6, .06, g - .8, yC); bx(GR_, 20.6, 24.6, 0, .9, yB - .9, yB + .05); sk('gal', 21.0, 22.0, .1, yB + .05, yB + 2.2, 1); sk('paint', 20.6, 24.6, .85, yB + 1.05, yB + 1.11, 0, '#25282b'); [side('paint', s, .83, .87, yB, yB + 1.06, 0) for s in np.arange(20.7, 24.6, .16)]; p = at(22.9, 1.5); box3('paint', Fr(p[0] * S + OX, p[1] * S + OZ), -.5, .5, -.35, .35, yB - .9, yB - .1, '#dfe1e2', 'nsewt')
    bx(GR_, 24.6, 30.6, 0, O + .35, g - 1, yC + .01); p = at(27.5, O + .45); cyl('paint', p[0], p[1], gnd(27.5) - .2, yC + 1, .07, n=6, col='#eef0f1', cap=False)
    pa, pb = [BL.project(Point(F1(p))) / S for p in ((192.6, 1423.0), (206.0, 1431.4))]; pb = min(pb, Lm - .6); pa = pb - 12.6; w = W_(pa, pb, .0); gp = min(GYN(w, 1, 2.6), GYN(w, w.L - 1, 2.6)); gt = gp + 4.7
    sk(GR_, 30.6, Lm, O * .9, gt, yC); sk(GR_, 30.6, pa + .1, O * .9, g - 1.5, gt); sk(GR_, pb - .1, Lm, O * .9, g - 1.5, gt); lid(GR_, pa, pb, -.5, O * .9, gt, None, False); PART[0] = '힐스테이트'; portal(w, w.L * .46, w.L - .75, gp, 2.75, 1, o=2.1)
    DK_ = lambda s0, s1, y0, y1: (sk('paint', s0 - .05, s1 + .05, O * .9 + .03, y0 - .06, y1 + .06, 0, '#8f9296'), sk('paint', s0, s1, O * .9 + .05, y0, y1, 0, '#2f3a3f'), sk('paint', s0, s1, O * .9 + .09, y0 + (y1 - y0) * .42, y0 + (y1 - y0) * .46, 0, '#9da2a5'))
    for c, n in ((32.0, 2), (35.6, 3), (39.4, 2), (43.2, 3), (47.6, 2)):
        if c + n * 1.2 < Lm: [DK_(c + i * 1.15, c + i * 1.15 + .78, yB + .75, yB + 2.3) for i in range(n)]
    pa > 34.5 and [DK_(c, c + .7, g + .9, g + 2.5) for c in (31.8, 33.2)]
GYN = lambda w, s, o: (lambda p: yN(p[0] * S + OX, p[2] * S + OZ))(w.P(s, o, 0))
def portal(w, c0, c1, g, h, booth=0, white=False, num=True, o=1.6, kind='info'):      # 얼룩 화강석 문틀: 이름 띠(위) + 안쪽 안내 띠 + 차 들어가는 어두운 입구 + 경비실
    L = w.L; top_ = g + h + 1.95; w.box(FL_, 0, L, 0, o, g + h + .75, top_, None, 'frltb'); [w.box(FL_, s, s + .75, 0, o, g - .6, g + h + .75, None, 'frl') for s in (0, L - .75)]; c = '#e6e7e8' if white else '#1f2123'
    w.box('paint', .75, L - .75, 0, o - .25, g + h, g + h + .75, c, 'fb')
    w.face('paint', c0, c1, .12, g - .4, g + h, None, '#0f1113'); [w.face('paint', s, s + .9, .14, g + h - .35, g + h - .28, None, '#f3e3ae') for s in np.arange(c0 + .6, c1 - 1, 1.9)]
    if booth:
        b0, b1 = (.75, c0) if c0 > L - c1 else (c1, L - .75); w.box('pbd', b1 - .5 if b0 < c0 else b0, b1 if b0 < c0 else b0 + .5, 0, o - .3, g - .4, g + h, None, 'frl'); w.box(GR_, b0, b1, 0, .9, g - .5, g + 1.05, None, 'ft'); w.pic('u_B', b0 + .15, b1 - .6 if b0 < c0 else b1 - .15, .55, g + 1.05, g + h, .5); w.box('paint', b0, b1, .5, 1.0, g + 1.02, g + 1.14, '#d9dbda', 'ftb')
        lab(w, 'info', (b0 + b1) / 2, g + h + .2, .36, o - .18, 2.3)
    lab(w, 'pinout', (c0 + c1) / 2, g + h + .1, .56, o - .18, min(c1 - c0, 6.6)); num and lab(w, 'd344', 1.9, g + h + 1.08, .62, o + .05, 2.7); lab(w, 'hsgate', L * (.56 if num else .5), g + h + 1.02, .8, o + .05, min(6.6, L * .55))
    for s in (c0 + .35, c1 - .35): w.box('paint', s - .09, s + .09, o + .6, o + .78, g - .2, g + 1.05, '#1f2123', 'frltk'); w.box('paint', s - .05, s + .05, o + .78, o + .8, g + .25, g + .95, '#d8382f', 'f')
    w.box('paint', c0 + .4, c1 - .4, o + .66, o + .72, g + .86, g + .95, '#f0f1f0', 'fktb')
def north():                                              # 북쪽 골목: 큰 화강석 벽·긴 띠창·갈색 갤러리문·입구, 오른쪽 둥근 벽의 큰 창
    PART[0] = '힐스테이트'; w = facing((233, 1246.9), (254, 1246.1), (245, 1230)); g = YG(245, 1242); L = w.L; w.face(GR_, 0, L, .25, g - .8, YT); portal(w, *((L * .12, L * .62) if 1 else 0), g, 2.75, 1, num=False, o=1.5); w.box('conc', -.1, L + .1, 0, .45, YT - .02, YT + .16, '#cfcfcc', 'ftb')
    w.box('paint', L * .12, L * .8, .25, .32, g + 5.5, g + 7.1, '#33373a', 'f'); [(w.face('paint', a, a + L * .68 / 6 - .08, .34, g + 5.6, g + 6.25, None, '#5f6f74'), w.face('paint', a, a + L * .68 / 6 - .08, .34, g + 6.32, g + 7.0, None, '#8ea0a4')) for a in np.arange(L * .12 + .05, L * .8 - .2, L * .68 / 6)]
    for a, b in zip([(204, 1247), (208.6, 1245.6), (213.5, 1245), (219, 1245.4)], [(208.6, 1245.6), (213.5, 1245), (219, 1245.4), (224, 1246.2)]): v = facing(a, b, (212, 1228)); gg = GY(v, v.L / 2, 1.5); v.face(GR_, -.05, v.L + .05, .5, gg - .8, YT); v.pic('u_B', .15, v.L - .15, .56, gg + 5.0, gg + 7.9, .7); v.pic('g_curt' if a[0] < 210 else 'g_dark', .15, v.L - .15, .56, gg + .5, gg + 3.7, .6); v.box('conc', -.1, v.L + .1, 0, .6, YT - .02, YT + .16, '#cfcfcc', 'ftb')
def clock():                                              # 시계탑과 독서당로 344 주차장 입구
    PART[0] = '힐스테이트'
    x, z = 210.2, 1443.6; f = Fr(x, z, radians(32)); g = YG(207, 1446); ht = 21.0; R = 2.75; box3(GR_, f, -R, R, -R, R, g - .8, g + ht - .8, None, 'nsew')
    c = [f(a_, b_, g + ht - .8 + (1.6 if a_ > 0 else .5)) for a_, b_ in ((-R, R), (R, R), (R, -R), (-R, -R))]; lo = [f(a_, b_, g + ht - .8) for a_, b_ in ((-R, R), (R, R), (R, -R), (-R, -R))]; quad('conc', *c, None, '#cfcfcc'); [quad(GR_, lo[i], lo[(i + 1) % 4], c[(i + 1) % 4], c[i]) for i in range(4)]
    for s in range(4):
        q = Fr(0, 0, 0); q.o = f.o; q.ang = f.ang + s * pi / 2; q.c, q.s = cos(q.ang), sin(q.ang); A_, B_ = [(q(R, t, 0)[0] * S + OX, q(R, t, 0)[2] * S + OZ) for t in (R, -R)]; w = Wall(A_, B_)
        if w.n @ (np.array(w.P(R, 0, 0))[::2] - np.array(f.o)) < 0: w = Wall(B_, A_)
        w.box(GR_, .0, w.L, 0, .08, g + 15.6, g + 15.75, None, 'ftb'); w.pic('lat', 2.35, 4.75, .05, g + .5, g + 15.3, 1); w.lt('conc', 2.3, 0, .12, g + .5, g + 15.3); w.box('conc', 2.25, 2.35, 0, .12, g + .4, g + 15.4, None, 'frl'); w.box('conc', 4.75, 4.85, 0, .12, g + .4, g + 15.4, None, 'frl')
        for j in range(5): y = g + 1.2 + j * 2.9; w.box('paint', .72, 1.62, .0, .04, y - .06, y + 1.86, '#8f9296', 'f'); w.face('paint', .78, 1.56, .06, y, y + 1.8, None, '#33403f')
        cc = np.array(w.P(R, .1, g + 19.3)); u = np.array((w.u[0], 0, w.u[1])); nv = np.array((w.n[0], 0, w.n[1])); K_ = 28; R_ = lambda r, t, o: tuple(cc + u * r * sin(t) + np.array((0, r * cos(t), 0)) + nv * o)
        for r, col, o in ((1.02, '#6d7276', 0), (.93, '#e9ebeb', .04), (.16, '#3a3d40', .07)): [tri('paint', R_(0, 0, o), R_(r, -t0, o), R_(r, -t0 - 2 * pi / K_, o), ((0, 0),) * 3, col) for t0 in np.linspace(0, 2 * pi, K_, endpoint=False)]
        [bar('paint', R_(.7 if i % 3 else .62, t, .06), R_(.86, t, .06), .05 if i % 3 else .09, '#2b2d2f') for i, t in enumerate(np.linspace(0, 2 * pi, 12, endpoint=False))]; bar('paint', R_(0, 0, .07), R_(.5, radians(305), .07), .09, '#1d1f20'); bar('paint', R_(0, 0, .09), R_(.74, radians(60), .09), .06, '#1d1f20'); lab(w, 'hsclock', R, g + 16.0, 2.0, .1, 4.3)
    boards(217.5, 1452, radians(200)); piece('clock', 'HillstateClock', (205, 1437), float(gha([205], [1444])[0]))
def boards(x, z, a, yy=None):                             # 짙은 남회색 안내판 한 쌍
    f = Fr(x, z, a); y = YG(x, z) if yy is None else yy
    for b0, h in ((-1.15, 2.5), (.05, 2.35)): box3('paint', f, -.11, .11, b0, b0 + 1.05, y - .2, y + h, '#4a4f63', 'nsewt'); [box3('paint', f, sgn * .115 - .004, sgn * .115 + .004, b0 + .1, b0 + .95, y + 1.0, y + h - .45, c, 'ew') for sgn, c in ((1, '#dfe3ea' if b0 < 0 else '#6a7088'), (-1, '#5a6078'))]; [box3('paint', f, .112, .12, b0 + .12, b0 + .12 + q, y + yy_, y + yy_ + .05, '#c9cdd8', 'e') for q, yy_ in ((.7, h - .22), (.5, h - .33), (.6, .7), (.45, .58))]
def wedge(x0, z0, x1, z1, y):                             # 흰 화강석 비스듬한 낮은 벽
    w = Wall((x0, z0), (x1, z1)); L = w.L; t = .45; n = 8; h = lambda s: 2.0 - 1.15 * (s / L) ** 1.3
    for i in range(n):
        a, b = L * i / n, L * (i + 1) / n
        for o, fl in ((t, 0), (0, 1)): p = [w.P(a, o, y - .4), w.P(b, o, y - .4), w.P(b, o, y + h(b)), w.P(a, o, y + h(a))]; uv = [(a / 4.8, 0), (b / 4.8, 0), (b / 4.8, -h(b) / 2.4), (a / 4.8, -h(a) / 2.4)]; quad('pbl', *(p if not fl else p[::-1]), uv if not fl else uv[::-1])
        quad('conc', w.P(a, t, y + h(a)), w.P(b, t, y + h(b)), w.P(b, 0, y + h(b)), w.P(a, 0, y + h(a)), None, '#d3d3d1')
    w.lt('pbl', 0, 0, t, y - .4, y + h(0)); w.rt('pbl', L, 0, t, y - .4, y + h(L))
def gate():                                               # 정문: 길고 얇은 얼룩 화강석 보 + 오른쪽 두꺼운 다리, 안쪽은 계단처럼 접힌 세로 골 돌. 새 좌표로 바로 그린다
    PART[0] = '힐스테이트'; NEWF[0] = 1; NL = LineString([F1(GR.interpolate(d).coords[0]) for d in np.arange(0, GR.length, 1.5)]); D = 24
    c, e = [np.array(NL.interpolate(t).coords[0]) for t in (D - 1, D + 1)]; u = (e - c) / np.hypot(*(e - c)); c = (c + e) / 2; n = np.array((-u[1], u[0])); y = yN(*c); HW, HR = 10.4 * S, 8.5 * S; w = Wall(tuple(c - n * HW), tuple(c + n * HR)); w = w if w.n @ u < 0 else Wall(tuple(c + n * HW), tuple(c - n * HR)); L = w.L; rt_ = w.u      # 길에서 들어오며 보는 방향: 왼 s=0, 오른 s=L
    y0, y1, dp = y + 4.75, y + 6.35, 1.35
    w.box(FL_, 0, L, -dp, dp, y0, y1, None, 'frltk'); w.box(FL_, L - 1.5, L, -dp, dp, y - .6, y0, None, 'frk'); w.box(FL_, 0, .55, -dp, dp, y - .6, y0, None, 'flk')
    for i in range(5):                                     # 접힌 골 안감: 안으로 갈수록 얇아진다
        k = .2 * i; a, b = .55 + k * .6, L - 1.5 - k; o0, o1 = -dp + .18 + k * 1.1, dp - .18 - k * 1.1; w.box('rib', b - .2, b, o0, o1, y - .5, y0 - k, None, 'flk'); w.box('rib', a, b, o0, o1, y0 - k - .2, y0 - k, None, 'fbk'); w.box('rib', a, a + .12, o0, o1, y - .5, y0 - k, None, 'frk')
    for v, nm in ((w, 1), (Wall(*[(p[0] * S + OX, p[2] * S + OZ) for p in (w.P(L, 0, 0), w.P(0, 0, 0))]), 0)): lab(v, 'hsgate2', L * .40, y0 + .33, .98, dp + .05, 5.4); lab(v, 'hsriver', L * .84, y0 + .5, .55, dp + .05, 2.6); nm and lab(v, 'd344', L * .075, y0 + .5, .6, dp + .05, 2.5)
    w.box('paint', L - .95, L - .2, dp, dp + .03, y + 2.5, y + 3.2, '#c9304a', 'f'); w.box('paint', L - 1.0, L - .88, dp, dp + .1, y + 1.6, y + 2.3, '#eef0f0', 'f')
    def booth(s0, s1, o0, o1, info):
        yb = y + .12; w.box(FL_, s0, s1, o0, o1, y - .4, yb + .9, None, 'frltk'); w.box('paint', s0 + .06, s1 - .06, o0 + .06, o1 - .06, yb + .9, yb + 2.35, '#7f979e' if info else '#9fb0b3', 'frlk'); w.box(FL_ if info else 'paint', s0 - .25, s1 + .25, o0 - .25, o1 + .25, yb + 2.35, yb + 2.95 if info else yb + 2.55, None if info else '#1b1d1f', 'frltbk')
        for s in np.linspace(s0, s1 - .08, 4): w.box('paint', s, s + .08, o1 - .05, o1 + .03, yb + .9, yb + 2.35, '#1b1d1f', 'frl'); w.box('paint', s, s + .08, o0 - .03, o0 + .05, yb + .9, yb + 2.35, '#1b1d1f', 'krl')
        for o in np.linspace(o0, o1 - .08, 3): w.box('paint', s0 - .03, s0 + .05, o, o + .08, yb + .9, yb + 2.35, '#1b1d1f', 'lfk'); w.box('paint', s1 - .05, s1 + .03, o, o + .08, yb + .9, yb + 2.35, '#1b1d1f', 'rfk')
        info and lab(w, 'info', (s0 + s1) / 2, yb + 2.45, .4, o1 + .3, 2.3); info or [w.box('paint', s0 + .4, s1 - .9, o1 + .03, o1 + .05, yb + q, yb + q + .5, '#f1f1ee', 'f') for q in (1.5,)]
    booth(1.1, 3.9, -1.2, .9, 1); booth(L - 4.0, L - 2.0, -.6, 1.3, 0)
    for s, sg_ in ((6.1, 1), (10.4, -1), (10.9, 1), (15.9, -1)):      # 빨강·초록 불 들어오는 차단기 기둥과 가로대
        w.box('paint', s - .14, s + .14, -2.4, -2.1, y - .3, y + 1.35, '#1b1d1f', 'frltk'); w.box('paint', s - .08, s + .08, -2.1, -2.08, y + .35, y + 1.25, '#e0362f' if sg_ > 0 else '#39b36a', 'f')
    for a, b, d in ((6.1, 9.9, 1), (15.9, 12.1, -1)): bar('paint', w.P(a, -2.24, y + 1.02), w.P(a + d * .8, -2.24, y + 4.4), .09, '#f4f4f2'); [bar('paint', w.P(a + d * .8 * t, -2.24, y + 1.02 + 3.38 * t), w.P(a + d * .8 * (t + .09), -2.24, y + 1.02 + 3.38 * (t + .09)), .1, '#e8b92e') for t in (.2, .45, .7)]      # 가로대는 들어 올린 채로(걸어 다닐 수 있게)
    for s0, s1 in ((4.3, 5.2), (L - 4.9, L - 4.3)): w.box('paint', s0, s0 + .07, -1.5, 2.2, y - .2, y + 1.25, '#2b2e31', 'frlkt'); [w.box('paint', s0, s0 + .05, o, o + .05, y, y + 1.9, '#2b2e31', 'frlk') for o in (-1.5, .4, 2.2)]
    # 길 위 색: 붉은 두 차로, 하늘색·분홍 유도선, 흰 점선, 화살표
    def P_(t, o): p, q = [np.array(NL.interpolate(v).coords[0]) for v in (t - .8, t + .8)]; d = (q - p) / np.hypot(*(q - p)); m = np.array((-d[1], d[0])); m = m if m @ rt_ > 0 else -m; p = np.array(NL.interpolate(t).coords[0]) + m * o * S; return tuple(p)
    def band(t0, t1, a, b, col, dy=.05, a2=None, b2=None, st=2.5):
        a2, b2 = a if a2 is None else a2, b if b2 is None else b2; T_s = np.linspace(t0, t1, max(1, round((t1 - t0) / st)) + 1); m = lambda p, q, t: p + (q - p) * (t - t0) / (t1 - t0)
        for s, t in zip(T_s, T_s[1:]): q = [P_(s, m(a, a2, s)), P_(s, m(b, b2, s)), P_(t, m(b, b2, t)), P_(t, m(a, a2, t))]; v = [V3(p, yN(*p) + dy) for p in q]; nn = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0]))[1]; quad('paint', *(v if nn > 0 else v[::-1]), None, col)
    r0, r1 = .25, 5.6; band(5, D + 6, r0, r1, '#a8434b'); band(5, D + 2, 1.0, 1.5, '#8cc4e6', .07); band(5, D + 2, 4.9, 5.4, '#eda3c2', .07, 3.9, 4.4); [band(t, t + 3.2, 2.95, 3.1, '#f2f2ee', .07) for t in (6.5, 13, 19.5)]; band(5, D + 9, .05, .2, '#f0c62c', .07); band(5, D + 9, r1 + .05, r1 + .2, '#f0c62c', .07)
    band(12.5, 17, -2.7, -2.5, '#f2f2ee', .07)
    for t, o in ((11, -2.6),): q = [P_(t, o), P_(t + 2.6, o - .75), P_(t + 2.6, o + .75)]; v = [V3(p, yN(*p) + .07) for p in q]; nn = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0]))[1]; v = v if nn > 0 else v[::-1]; tri('paint', *v, ((0, 0),) * 3, '#f2f2ee')
    for t in range(3): band(D + 11 + t * 1.1, D + 11.6 + t * 1.1, -5, 5.3, '#eceae4', .06, st=.6)
    piece('gate', 'HillstateGate', tuple(c), round(y * S, 2))
def ramp103():                                            # 103동 옆 지하주차장: 얼룩 화강석 문틀, 흰 안내 띠, 갈색 골 옆벽
    PART[0] = '힐스테이트'; a, b = [np.array(GRMP.interpolate(t).coords[0]) for t in (1.5, 3)]; u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])); y = Y(GH); w = facing(tuple(a - n * 6.9), tuple(a + n * 6.9), tuple(a - u * 9)); L = w.L
    w.box(FL_, 0, L, -.9, .9, y + 3.35, y + 4.75, None, 'frltbk'); [w.box(FL_, s, s + .85, -.9, .9, y - .5, y + 3.35, None, 'frlk') for s in (0, L - .85)]; w.box('paint', .85, L - .85, -.5, .62, y + 2.55, y + 3.35, '#e3e5e7', 'fbk'); lab(w, 'hsgate', L * .5, y + 3.65, .85, .95, 6.0); lab(w, 'pinout2', L / 2, y + 2.67, .56, .68, L - 2.2); w.box('paint', L - .55, L - .4, .9, 1.0, y + 1.7, y + 2.4, '#eef0f0', 'f')
    e = np.array(GRMP.interpolate(GRMP.length).coords[0]); ye = Y(GH - 5.8); v = facing(tuple(e - n * 6), tuple(e + n * 6), tuple(e - u * 9)); v.face('paint', 0, v.L, .3, ye - .2, ye + 3, None, '#15181a'); v.box(GR_, 0, v.L, -.4, .35, ye + 3, Y(GH) + .9, None, 'frltbk')
    for sg in (1, -1): P = [tuple(np.array(GRMP.interpolate(t).coords[0]) + n * sg * 6.3) for t in np.linspace(3, GRMP.length, 8)]; fence(P, 'bfence', 1.0, None, [GH if gh(*p) < GH else gh(*p) for p in P])
    w0, w1 = F1((411, 1227)), F1((420, 1237)); wedge(411, 1227, 418, 1235, YG(415, 1231)); boards(424, 1224, -.9)
    y = YG(394, 1258); bx_, bz_ = X(394), Z(1258); [blob(bx_ + .62 * cos(t) * k, y + 1.25 + h_, bz_ + .62 * sin(t) * k, .62, .62, .62, '#d3d7dc') for h_, k, m in ((-.55, .85, 5), (.05, 1.15, 6), (.65, .8, 5)) for t in np.linspace(0, 2 * pi, m, endpoint=False)]; cyl('paint', bx_, bz_, y + 2.3, y + 2.9, .05, n=6, col='#c3c7cb', cap=False)
    piece('ramp103', 'HillstateRamp103', tuple(a), GH)

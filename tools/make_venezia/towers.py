# 101~106동: 사진대로 벽마다 성격을 나눈다 — 층마다 띠창(창틀을 하나하나 세움), 창 없는 모서리 벽(쌍줄 몰딩·LOTTE CASTLE·동 번호), 가운데 파란 유리, 실외기 살
FH, Y0T = 2.9, H(22.7); DKT, NUM = '#8a847d', '#4f4a47'
def tmat(y, e=0): return 'tg' if y < H(28.3) else 'tb' if y < H(49.9 + e * FH) else 'tw'
def tface(R, a, b, y0, y1, e=0, o=0):                     # 타일벽: 아래 회갈색, 크림색, 흰색
    ys = sorted({y0, y1, *[v for v in (H(28.3), H(49.9 + e * FH)) if y0 < v < y1]}); [R.face(tmat((p + q) / 2, e), a, b, p, q, o) for p, q in zip(ys, ys[1:])]
def dmould(R, a, b, y): R.box('paint', a - .05, b + .05, 0, .22, y, y + .28, DKT, 'frltb'); R.box('paint', a - .05, b + .05, 0, .16, y + .5, y + .7, DKT, 'frltb')
def winface(R, a, b, y0, n, e=0, ac=None, pier=.55, seed=0):      # 층마다 창 띠 하나: 높이 1.55, 칸 1.2m. ac = (s0, s1) 실외기 살 자리
    tface(R, a, a + pier, y0, y0 + n * FH, e); tface(R, b - pier, b, y0, y0 + n * FH, e); u, v = a + pier, b - pier; segs = [(u, v)] if not ac else [(u, ac[0]), (ac[1], v)]
    for i in range(n):
        y = y0 + i * FH; w0, w1 = y + .95, y + 2.5; tface(R, u, v, y, w0, e); tface(R, u, v, w1, y + FH, e)
        for p, q in segs:
            if q - p < .6: continue
            m = max(1, round((q - p) / 1.2)); j, k = _r.integers(6), _r.integers(8) / 8
            for w, s0, s1, s in R.cut(p, q): f = lambda t: k + (s + t - p) / (q - p) * m / 8; uvq(w, 'win', s0, s1, w0, w1, -.16, (f(s0), j / 6 + .006, f(s1), (j + 1) / 6 - .012))
            R.box('paint', p, q, -.16, .0, w0 - .01, w0, '#cfd0cc', 't'); R.box('paint', p, q, -.16, .0, w1, w1 + .01, '#b9bab6', 'b'); R.box('paint', p, q, -.02, .1, w0 - .1, w0 + .05, '#eceae6', 'ftb'); R.box('paint', p, q, .05, .09, w0 + .32, w0 + .36, '#f2f2ef', 'ftb'); [R.box('paint', x - .03, x + .03, -.16, -.06, w0, w1, '#eceeec', 'frl') for x in np.linspace(p, q, m + 1)[:: 2 if m > 3 else 1]]
        if ac: louver(R, ac[0], ac[1], w0 - .2, w1, .0, .26, .1, '#b6b9b8', '#54575a'); R.box('paint', ac[0] - .06, ac[1] + .06, 0, .14, w1, w1 + .08, '#e6e6e2', 'ftb')
def smallwin(R, c, wd, y0, n, e):                          # 좁은 창 한 줄
    for i in range(n): y = y0 + i * FH + .95; R.face('win', c - wd / 2, c + wd / 2, y, y + 1.45, .02); frame(R, c - wd / 2, c + wd / 2, y, y + 1.45, 2, (.3,), .02, .07, .07, '#eceeec')
def tcorn(Gp, T):                                         # 꼭대기: 난간벽과 두꺼운 처마 판
    q = Gp.buffer(.75 * S, join_style=2)
    for w in walls(Gp): w.face('tw', 0, w.L, T, T + 1.5); w.back('tw', 0, w.L, T, T + 1.5, -.3); w.box('tw', 0, w.L, -.32, .04, T + 1.5, T + 1.6, None, 'ft')
    for y, h, e in ((T - .15, .3, 0), (T + 1.15, .45, 1)):
        for w in walls(q): w.face('paint', 0, w.L, y, y + h, 0, 0, '#e3e2de' if e else DKT)
        flat('paint', q.difference(Gp), y + h, '#eceae6'); flat('paint', q.difference(Gp), y, '#a9a59f', down=True)
    flat('roofc', Gp, T + .1)
def number(R, c, k, y, h=1.9, em=False):
    w = R.at(c); text3(w, k, 'M6', w.c0, y, h, .08, NUM, '#37332f')
    if em: text3(w, 'LOTTE', 'CZ', w.c0, y + 4.9, .95, .07, NUM, '#37332f'); text3(w, 'CASTLE', 'CZ', w.c0, y + 3.6, .95, .07, NUM, '#37332f'); sign('m_eagle', R, c, y + 6.1, .05, 4.2, 2.75)
def heli(P, CO, yc, T, ring_=True):                      # 헬기장: 초록 바닥, 흰 네모·동그라미·H, 고리 구조물
    for w in walls(CO): w.face('tw', 0, w.L, T, yc); w.back('tw', 0, w.L, yc, yc + .5, -.3); w.box('paint', 0, w.L, -.32, .06, yc + .45, yc + .55, '#eceeed', 'ftk'); w.face('tw', 0, w.L, yc, yc + .5)
    flat('paint', CO, yc, '#6b9a84'); sq = [P(-36, -36), P(36, -36), P(36, 50), P(-36, 50), P(-36, -36)]; z = lambda *q: yc
    for a, b in zip(sq, sq[1:]): line(LineString([a, b]), .45, '#f2f4f2', z, .04)
    line(LineString([P(23 * cos(a), 6 + 23 * sin(a)) for a in np.linspace(0, 2 * pi, 49)]), .45, '#f2f4f2', z, .05)
    for a, b in (((-9, -7), (-9, 19)), ((9, -7), (9, 19)), ((-9, 6), (9, 6))): line(LineString([P(*a), P(*b)]), .6, '#f2f4f2', z, .05)
def ringroof(P, y, y0, sgn, r0=50, r1=31, base=0):       # 둥근 격자 고리 지붕
    A = np.linspace(0, pi, 25); Q = [[P(r_ * cos(a), y0 + sgn * r_ * sin(a)) for a in A] for r_ in (r0, r0 * .5 + r1 * .5, r1)]
    for j, q in enumerate(Q): [beam('paint', V3(a, y), V3(b, y), .55 if j != 1 else .25, .65 if j != 1 else .3, '#eeefec') for a, b in zip(q, q[1:])]
    for i in range(0, 25, 2): beam('paint', V3(Q[0][i], y - .05), V3(Q[2][i], y - .05), .22, .4, '#e4e6e3')
    for i in (0, 4, 8, 12, 16, 20, 24): post('paint', Q[0][i], 0, .38, .38, base, y - .5, '#e4e6e4')
EK = ['n', 'W', 'B', 'c', 'W', 'c', 'f', 'A', 'W', 'c', 'S', 'F', 's']      # HALF 변마다 성격
for k, t in TW.items():
    PART[0] = k + '동'; Gp = t['G']; T = H(HT[k] - 3.2); nf = int((T - Y0T) / FH); T = Y0T + nf * FH; P = lambda x, y, k=k: loc(k, x, y); emb = k in ('101', '104'); ins = lambda w, v=.2: POD.buffer(-v).contains(Point(w.raw(w.L / 2)))
    E_ = [(HALF[i], HALF[i + 1], EK[i], 1) for i in range(len(EK))]; E_ += [((-b[0], b[1]), (-a[0], a[1]), c, -1) for a, b, c, _ in E_] + [((-18, -72), (18, -72), 'N', 0), ((8, 112), (-8, 112), 'K', 0)]
    for j, (a, b, c, sd) in enumerate(E_):
        w = Wall(P(*a), P(*b)); w = w if not Gp.contains(Point(w.raw(w.L / 2, .05))) else Wall(w.q, w.p); R = Run([w]); L = w.L; i0 = 0
        if ins(w) and ins(Wall(w.raw(0, 0), w.raw(.1, 0))) and ins(Wall(w.raw(L - .1, 0), w.raw(L, 0))): i0 = int((YU - Y0T) / FH)      # 상가 속에 묻힌 층은 만들지 않는다
        y0 = Y0T + i0 * FH; n = nf - i0; e = (j * 7) % 3 - 1
        if c == 'W': winface(R, 0, L, y0, n, e)
        elif c == 'A': s_ = L * .42; winface(R, 0, L, y0, n, e, (s_, s_ + 1.3))
        elif c == 'F': winface(R, 0, L * .49, y0, n, e, None, .45); winface(R, L * .49, L, y0, n, e, None, .45); R.box('paint', L * .49 - .12, L * .49 + .12, 0, .1, y0, T, '#dcdad5', 'frl')
        elif c == 'N': R.face('gb', 0, L, y0, T, -.05); R.box('tw', 0, L * .3, -.05, .12, y0, T, None, 'fr'); R.box('tw', L * .72, L, -.05, .12, y0, T, None, 'fl'); frame(R, L * .3, L * .72, y0, T, 3, tuple(np.arange(1, n * 2) / n / 2), -.05, .1, .07, '#c9d6e4')
        elif c == 'K': R.face('gb' if k in ('102', '104') else 'gd', 0, L, y0, T); [R.box('tw', 0, L, 0, .5, y0 + i * FH - .1, y0 + i * FH + .25, None, 'ftb') for i in range(1, n)]; frame(R, 0, L, y0, T, 3, (), 0, .08, .06)
        else:
            tface(R, 0, L, y0, T, e)
            if c == 'f': smallwin(R, L * .5, 1.5, y0, n, e)
            if c == 'n': smallwin(R, L * .72 if sd > 0 else L * .28, 1.0, y0, n, e)
            if c == 'S': bk = L - 1.9 if sd < 0 else 1.9; bk = bk if Point(w.raw(bk)).distance(Point(P(0, 72))) < Point(w.raw(L - bk)).distance(Point(P(0, 72))) else L - bk; smallwin(R, bk, 2.4, y0, n, e); m_ = L - 4.6 if bk < L / 2 else 4.6; number(R, m_, k, T - 9.5); number(R, m_, k, H(46.5))
            if c == 'B': number(R, L / 2, k, T - 15.5 if emb else T - 9.5, 1.9, emb and sd < 0 or emb and k == '104'); number(R, L / 2, k, H(47), 1.7)
        if c in 'BcfS': [dmould(R, 0, L, T - v) for v in (.9, 6.4)]
        (not i0) and [dmould(R, 0, L, H(v)) for v in (34.5,)]
        if c != 'K' and not ins(w, -.4): R.box('ro', -.15, L + .15, -.1, .32, Y0T - .1, Y0T + .9, None, 'frltb'); [R.box('ro', x, x + .6, -.1, .5, Y0T - .55, Y0T + .25, None, 'frltb') for x in np.arange(.2, L - .5, 1.25)]; R.box('pls', -.1, L + .1, 0, .2, Y0T + .9, Y0T + 1.1, None, 'frltb')
    tcorn(Gp, T); CO = Polygon([P(*q) for q in ((-50, -48), (50, -48), (50, 66), (-50, 66))]); yc = T + 3.2; heli(P, CO, yc, T); ringroof(P, yc + 2.6, -48, -1, base=T); ringroof(P, yc + 2.6, 66, 1, base=T)
    for s in np.linspace(-30, 30, 7): beam('paint', V3(P(s, 74), T + 3.2), V3(P(s, 140), T + 3.2), .3, .5, '#eeefec')      # 남쪽 날개 위 H자 구조물
    for v in (76, 92, 108, 124, 138): beam('paint', V3(P(-32, v), T + 3.25), V3(P(32, v), T + 3.25), .3, .5, '#eeefec')
    for a in ((-30, 76), (30, 76), (-30, 138), (30, 138), (-30, 108), (30, 108)): post('paint', P(*a), 0, .45, .45, T, T + 2.8, '#e4e6e4')
    for sg_ in (-1, 1): c_ = P(sg_ * 112, -112); post('tw', c_, radians(TOWN[k][1]) + sg_ * .57, 6.5, 5.0, T + .1, T + 3.4); post('paint', c_, radians(TOWN[k][1]) + sg_ * .57, 7.0, 5.5, T + 3.4, T + 3.65, '#dcdad5')      # 옥탑
    o = Gp.difference(POD.buffer(-.2))
    for g in geoms(o, 3): flat('sof', g, Y0T, down=True, cell=16)
    # ── 상가 밖으로 나온 남쪽 날개를 받치는 분홍 기둥과 보 ──
    if o.area > 60:
        ang = radians(TOWN[k][1]); C_ = []; LOWK = lowoff(LW + .9); y1 = Y0T - .5
        for x_ in (-74, -27, 27, 74):
            for y_ in (80, 108, 134):
                p = P(x_, y_); q = Point(p)
                if POD.buffer(1.8).contains(q) or LOWK.buffer(1.2).contains(q) or R_U.edge(np.array([q]))[0] < 1.4: continue
                b0 = (DY(*p) if SLAB.contains(q) else gh(*p) / S) - .3; C_.append((x_, y_, p))
                if SLAB.contains(q): pcol(p, ang, 1.9, 1.9, HY(LH, p) - .2, DY(*p) - .7, [YB + v for v in (.9, 2.0, 3.1)])
                post('pg', p, ang, 2.0, 2.0, b0, y1); [post('pgd', tuple(np.array(p) + np.array((cos(ang + r_), sin(ang + r_))) * 1.0 * S), ang + r_ + pi / 2, .22, .12, b0, y1) for r_ in (0, pi / 2, pi, -pi / 2)]
                for v, h in ((b0, 1.1), (YD + 5.9, .75), (YD + 12.0 - .9, .9)): v < y1 and post('ro', p, ang, 2.35, 2.35, v, min(v + h, y1 + .3))
        for v in (YD + 6.9, YD + 11.9):
            for i, a in enumerate(C_):
                for b in C_[i + 1:]:
                    if (a[0] == b[0]) != (a[1] == b[1]) and abs(a[0] - b[0]) < 60 and abs(a[1] - b[1]) < 60: beam('pg', V3(a[2], min(v, y1 + .45)), V3(b[2], min(v, y1 + .45)), 1.1, 1.25)
        for s0 in (-74, 74):                             # 기둥에서 상가 벽으로 건너가는 보와 45도 보
            q = [c for c in C_ if c[0] == s0]
            if not q: continue
            a = min(q, key=lambda c: c[1])[2]; d_ = np.array(P(s0, 0)) - P(s0, 100); d_ = d_ / np.hypot(*d_); h_ = podhit(a, d_); e_ = np.array(P(s0 * .3, 100)) - P(s0, 100); e_ = e_ / np.hypot(*e_)
            if h_ and h_ < 32:
                for v in (YD + 6.9, y1 + .45): beam('pg', V3(a, v), V3(np.array(a) + d_ * (h_ + .6), v), 1.1, 1.25)
                beam('pg', V3(np.array(a) + d_ * h_ * .05, YD + 6.9), V3(np.array(a) + d_ * (h_ + .3) * .9 + e_ * h_ * .9, YD + 6.9), .9, 1.1); beam('pg', V3(a, YD + 7.0), V3(np.array(a) + d_ * h_ * .7, y1 + .3), .9, 1.0)
    done('t' + k, 'Venezia' + k, R1(D(*TOWN[k][0])))
# ── 106동 ── 가로로 긴 몸, 북쪽은 아홉 칸 창 격자, 동·서쪽은 막힌 벽에 유리 세로띠
k = '106'; PART[0] = '106동'; Gp = T106['G']; y0 = YU - .3; T = H(HT[k] - 3.2); nf = int((T - y0) / FH); T = y0 + nf * FH
for j, w in enumerate(walls(Gp)):
    R = Run([w]); L = w.L
    if abs(w.n[1]) > .8 and L > 20:                      # 긴 앞·뒤
        for i, (a, b) in enumerate(spans(0, L, L / 9)):
            s_ = b - 1.15; winface(R, a, b, y0, nf, 0, (s_ - .45, s_ + .75 - .3) if i % 2 == 0 else None, .42); i and R.box('tw', a - .25, a + .25, 0, .28, y0, T, None, 'frl')
        [R.box('tw', 0, L, 0, .28, y0 + FH * i - .2, y0 + FH * i + .2, None, 'ftb') for i in range(3, nf, 3)]
    elif L > 8 and abs(w.n[0]) > .8:
        a = L * .48; west = w.n[0] < 0; f = (lambda p, q: (p, q)) if west else (lambda p, q: (L - q, L - p)); tface(R, *f(0, a), y0, T); p, q = f(a, a + 2.6); R.face('gd', p, q, y0, T, -.1); frame(R, p, q, y0, T, 2, tuple(np.arange(1, nf * 2) / nf / 2), -.1, .14, .08, '#c9ccce'); p, q = f(a + 2.6, L - 5.0); tface(R, p, q, y0, T); p, q = f(L - 5.0, L - 2.2); R.face('gb', p, q, y0, T, -.1); frame(R, p, q, y0, T, 2, tuple(np.arange(1, nf * 2) / nf / 2), -.1, .14, .08, '#c9d6e4'); tface(R, *f(L - 2.2, L), y0, T); c = sum(f(0, a)) / 2; number(R, c, k, T - 15.5, 1.9, True); number(R, c, k, H(47), 1.7); [dmould(R, *f(0, a), T - v) for v in (.9, 6.4)]
    else: tface(R, 0, L, y0, T)
    dmould(R, 0, L, H(34.5))
tcorn(Gp, T); P = lambda x, y: D(1196 + x, 638 + y); CO = Polygon([P(*q) for q in ((-50, -50), (50, -50), (50, 50), (-50, 50))]); yc = T + 2.8; heli(lambda x, y: P(x, y - 7), CO, yc, T); ringroof(P, yc + 2.6, 46, 1, 54, 34, T); ringroof(P, yc + 2.6, -44, -1, 54, 34, T)
for s in np.linspace(1045, 1136, 7): beam('paint', V3(D(s, 566), T + 3.0), V3(D(s, 684), T + 3.0), .3, .5, '#eeefec')
for v in (568, 606, 644, 682): beam('paint', V3(D(1043, v), T + 3.05), V3(D(1138, v), T + 3.05), .3, .5, '#eeefec')
for p in ((1045, 568), (1045, 682), (1136, 568), (1136, 682), (1090, 568), (1090, 682)): post('paint', D(*p), 0, .45, .45, T, T + 2.7, '#e4e6e4')
done('t106', 'Venezia106', R1(D(1140, 625)))

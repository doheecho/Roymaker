# 상가(베네치아메가몰): 벽 둘레를 성격별로 나눠 앞면·1층 가게·처마를 두르고, 정문·문루·통로·옥상정원을 얹는다
YU = Y1 + 16.8                                           # 지붕(처마) 높이
def cls(p):
    x, y = P_(*p)
    if 1588 < x < 1682 and (y > 900 or y < 600): return 'passS' if y > 900 else 'passN'
    for n, (c, r_) in (('C1', C1), ('C2', C2)):
        if abs(hypot(x - c[0], y - c[1]) - r_) < 7 and not (n == 'C1' and x > 470): return n
    if LOW.distance(Point(p)) < LW + WK_ + 1.6: return 'S'
    if x > 2060: return 'E'
    if 1058 < x < 1182 and y < 532: return 'gate'
    return 'NW' if x < 1400 else 'NM' if x < 1588 else 'NP' if x < 1850 else 'NG'
_xs = [1588, 1682, 1400, 1850, 1058, 1182, 2060]
_rg = ring(POD); _rr = []
for a, b in zip(_rg, _rg[1:]):                           # 성격이 바뀌는 자리에서 끊는다
    ts = sorted({0, 1, *[t for v in _xs for t in [(D(v, 0)[0] - a[0]) / (b[0] - a[0]) if abs(b[0] - a[0]) > 1e-6 else -1] if 0 < t < 1]}); _rr += [tuple(np.array(a) + (np.array(b) - a) * t) for t in ts[:-1]]
_rr = dens(_rr + [_rr[0]], 3.0); SEG = [(Wall(a, b), cls(tuple((np.array(a) + b) / 2))) for a, b in zip(_rr, _rr[1:]) if dist(a, b) > .01]
k0 = next(i for i in range(len(SEG)) if SEG[i][1] != SEG[i - 1][1]); SEG = SEG[k0:] + SEG[:k0]; RUN = []
for w, c in SEG:
    if not RUN or RUN[-1][0] != c: RUN.append((c, []))
    RUN[-1][1].append(w)
FAC = dict(S='fS', NW='fW', NM='fM', NP='fP', NG='fG', E='fE', C1='fC', C2='fC', passS='fS', passN='fM', gate='pg')
def span(ws, s0, s1):                                    # 꺾인 벽에서 s0~s1 m 구간을 토막으로
    s = 0
    for w in ws:
        a, b = max(0, s0 - s), min(w.L, s1 - s)
        if b - a > .004: yield w, a, b, s + a
        s += w.L
for c, ws in RUN:
    L = sum(w.L for w in ws); f = FAC[c]; n = max(1, round(L / 12)); k = n * 12 / L; s = 0
    for w in ws:
        if c == 'gate': w.face('pg', 0, w.L, YF - .6, YU + 2.5, 0, s)
        else: quad(f, w.P(0, 0, Y1), w.P(w.L, 0, Y1), w.P(w.L, 0, YU), w.P(0, 0, YU), ((s * k / 12, 1), ((s + w.L) * k / 12, 1), ((s + w.L) * k / 12, 0), (s * k / 12, 0)))
        if c != 'gate': w.box('pgd', 0, w.L, 0, .22, Y1 - .4, Y1 + .1, None, 'ftb')
        s += w.L
    if c in ('gate', 'passS', 'passN'): continue
    if c == 'S':
        for w, a, b, s in span(ws, 0, L): w.face('pg', a, b, YF - .8, Y1 - .3, 0, s - a)
    else:
        n = max(1, round(L / 6.9)); m = L / n; [w.face('pgd', 0, w.L, YF - .8, Y1 - .3, -.03) for w in ws]
        for i in range(n):
            for w, a, b, s in span(ws, i * m, i * m + .9): w.face('pgd', a, b, YF - .8, Y1 - .3, .12, s - a)
            for w, a, b, s in span(ws, i * m + .9, (i + 1) * m): t = s - i * m - .9; quad('shop', w.P(a, 0, YF - .25), w.P(b, 0, YF - .25), w.P(b, 0, YF + 3.75), w.P(a, 0, YF + 3.75), ((t / 6, 1), ((t + b - a) / 6, 1), ((t + b - a) / 6, 0), (t / 6, 0))); w.face('pg', a, b, YF + 3.75, Y1 - .3); w.face('conc', a, b, YF - .9, YF - .25)
        for w, a, b, s in span(ws, 0, L): w.box('paint', a, b, 0, 1.25, Y1 - .12, Y1, '#c3c8cb', 'ftb')      # 은색 금속 차양
# ── 처마·옥상 ──
EV = POD.buffer(1.3 * S, join_style=1).simplify(.15); flat('paint', EV.difference(POD.buffer(-.3)), YU + .55, '#dadddd'); flat('paint', EV.difference(POD.buffer(-.1)), YU + .25, '#c4c8c9', down=True)
for w in walls(EV): w.face('paint', 0, w.L, YU + .25, YU + .55, 0, 0, '#e6e8e8')
for w in walls(POD): w.face('paint', 0, w.L, YU - .02, YU + .3, 0, 0, '#b9bdbe'); w.back('wt', 0, w.L, YU, YU + 1.15, -.25); w.face('wt', 0, w.L, YU + .55, YU + 1.15, 0); w.box('paint', 0, w.L, -.28, .03, YU + 1.15, YU + 1.25, '#d5d7d6', 'ft')
for c, ws in RUN:                                        # 처마 버팀대
    L = sum(w.L for w in ws)
    if c in ('S', 'NP', 'NG', 'NW', 'passS'):
        for s0 in np.arange(3, L - 1, 6):
            for w, a, b, s in span(ws, s0, s0 + .02): beam('paint', w.P(a, .02, YU - 1.5), w.P(a, 1.2, YU + .25), .12, .16, '#9ea4a7'); break
YG_ = YU + .12; flat('roofc', POD.buffer(-.3), YU + .04, cell=30); _gr = POD.buffer(-5).difference(TALL.buffer(4.5)); flat('grass', _gr, YG_, cell=14)
for l, w in ((L_((420, 840), (560, 820), (700, 860), (800, 920), (960, 900), (1020, 940)), 2), (L_((900, 620), (960, 700), (980, 800), (1020, 900)), 2), (L_((1290, 560), (1330, 660), (1380, 760), (1450, 860), (1518, 940)), 2), (L_((1700, 600), (1760, 690), (1740, 800), (1680, 900), (1540, 930)), 2), (L_((1860, 640), (1960, 690), (2040, 760), (2080, 900)), 2)): flat('granp', l.buffer(w, join_style=1).intersection(_gr), YG_ + .05)
for c, r_ in (((1000, 790), 7), ((1400, 720), 7), ((1740, 690), 6), ((680, 930), 5)): flat('granp', Point(D(*c)).buffer(r_ + 2).intersection(_gr), YG_ + .06); flat('tile', Point(D(*c)).buffer(r_ - 2).intersection(_gr), YG_ + .08)
_in = POD.buffer(-3.0).exterior
for s in np.arange(0, _in.length, 8.5): p = _in.interpolate(s); q = (p.x, p.y); TALL.distance(p) > 3 and tree(q, YG_, _r.uniform(2.6, 3.8), 'c')
_k = 0
while _k < 34:
    b = POD.bounds; p = Point(_r.uniform(b[0], b[2]), _r.uniform(b[1], b[3]))
    if _gr.buffer(-3).contains(p): tree((p.x, p.y), YG_, _r.uniform(3.6, 5.4), 'op'[_k % 3 == 0]); _k += 1
for (cx, cy), r0, r1, a0, a1 in ((C1[0], 106, 142, 95, 290), (C2[0], 53, 68, -110, 80)):      # 모서리 원통 위 둥근 판 처마(스카이뷰의 활 모양)
    A = np.radians(np.linspace(a0, a1, 40)); arc = Polygon([D(cx + r1 * cos(a), cy + r1 * sin(a)) for a in A] + [D(cx + r0 * .8 * cos(a), cy + r0 * .8 * sin(a)) for a in A[::-1]]); y = YU + 1.5; flat('paint', arc, y + .5, '#e9ebeb', cell=10); flat('paint', arc, y, '#d3d6d6', down=True, cell=10)
    for w in walls(arc): w.face('paint', 0, w.L, y, y + .5, 0, 0, '#f2f3f3')
    for a in A[2::5]: p = D(cx + r0 * .97 * cos(a), cy + r0 * .97 * sin(a)); q = D(cx + r1 * .9 * cos(a), cy + r1 * .9 * sin(a)); beam('paint', V3(p, YU - 1.2), V3(q, y), .2, .25, '#aab0b3')
# ── 간판 자리 ──
def at(px, py, L=8, o=0):                                # 상가 벽에서 (px,py)에 가장 가까운 자리의 벽
    p = Point(D(px, py)); w, _ = min(SEG, key=lambda e: LineString([e[0].p, e[0].q]).distance(p)); c = w.p + w.u * S * np.clip(((np.array((p.x, p.y)) - w.p) @ w.u) / S, 0, w.L); return Wall(c - w.u * S * L / 2 + w.n * S * o, c + w.u * S * L / 2 + w.n * S * o)
def sg(k, px, py, y, o=.16, extra=0): w = at(px, py, 8, extra); sign(k, w, 4, y, o)
F1, F2 = YF + 3.95, Y1 + 1.5
PART[0] = '북쪽 가게'
for k, px, py, y in (('chick', 300, 1000, F1), ('ibk', 292, 930, F1), ('mega2', 300, 900, YU - 2.6), ('mega2', 330, 1050, YU - 2.6), ('alice', 440, 790, F1), ('comp', 560, 714, F1), ('spa', 690, 654, F1), ('ghfit', 980, 568, F1), ('styles', 1230, 524, F1), ('lee', 1330, 519, F1), ('shabu', 1745, 563, F1), ('sbux', 1815, 582, F1), ('kit', 1888, 604, F1), ('deal', 1948, 625, F1), ('kyung', 1725, 557, F2), ('attic', 1790, 575, F2), ('yoga', 1870, 599, F2),
    ('kal', 2000, 618, F1), ('gdr', 2045, 604, F2), ('gate11', 2060, 610, F1), ('pharm', 2086, 655, F1), ('mega1', 2072, 618, YU - 2.5), ('pari', 2092, 718, F1), ('woori', 2098, 812, F1), ('kim', 2102, 852, F1), ('tempo', 2104, 893, F1), ('dent', 2104, 885, F2)):
    sg(k, px, py, y, 1.3 if y == F1 else 1.0 if k == 'mega1' else .5 if k.startswith('mega') else .18)
for k, px, y in (('emart', 1635, Y1 + 1.2),): sg(k, px, 540, y)
w = at(2106, 935, 4)
for i, k in enumerate(('t1', 't2', 't3', 't4', 't5', 't6', 't7', 't8')): sign(k, w, 2, Y1 + 7.0 - i * .92, .2)
w = at(2085, 962, 4)
for i, k in enumerate(('t1', 't2', 't3', 't4', 't6', 't8')): sign(k, w, 2, Y1 + 5.2 - i * .92, .2)
# ── 아랫길 쪽 1층 ──
def shopf(px, w_, k=None, aw=None):
    w = at(px, 958, w_); w.box('shop', .1, w_ - .1, 0, .06, YF - .1, YF + 3.35, None, 'f'); w.box('pgd', -.1, .1, 0, .1, YF - .3, YF + 3.5, None, 'frl'); w.box('pgd', w_ - .1, w_ + .1, 0, .1, YF - .3, YF + 3.5, None, 'frl')
    if aw: quad('paint', w.P(0, 1.3, YF + 2.7), w.P(w_, 1.3, YF + 2.7), w.P(w_, .1, YF + 3.9), w.P(0, .1, YF + 3.9), None, aw); w.face('paint', 0, w_, YF + 2.5, YF + 2.72, 1.3, 0, aw)
    else: [beam('paint', w.P(s, .05, YF + 4.35), w.P(s, 1.7, YF + 4.05), .1, .18, '#aeb3b5') for s in np.arange(.4, w_, 2.2)]; quad('nwall', w.P(0, 1.75, YF + 4.1), w.P(w_, 1.75, YF + 4.1), w.P(w_, .05, YF + 4.42), w.P(0, .05, YF + 4.42))
    k and sign(k, w, w_ / 2, YF + 3.0 if not aw else Y1 - 1.0, .22)
for a in ((850, 6, 'spa'), (925, 6, 'mar'), (1345, 6.4, 'sams'), (1383, 5.6, 'solm'), (1416, 5.0, 'style'), (1447, 5.0, 'gimb'), (1566, 6.8, 'hanna', '#ec7f34'), (1722, 8, 'tenn'), (1775, 6), (1822, 7), (2040, 8, 'gdr'), (1100, 7), (1150, 7)): shopf(*a)
for px, k in ((1248, 'e103'), (520, 'e101'), (880, 'e102'), (1990, 'e105'), (1480, 'e104')):      # 동 출입구: 어두운 문
    w = at(px, 958 if px > 1000 else P_(*LOW.interpolate(LOW.project(Point(D(px, 990)))).coords[0])[1] - 25, 5.6); w.box('pgd', -.5, 6.1, 0, .2, YF - .3, YF + 4.3, None, 'frlt'); w.box('paint', .2, 5.4, .2, .23, YF - .1, YF + 3.5, '#2c2422', 'f'); w.box('shop', 1.6, 4, .23, .25, YF, YF + 2.6, None, 'f'); sign(k, w, 2.8, YF + 3.45, .26)
# ── 남북 통로(이마트·GS25) ──
PART[0] = '상가 아랫길'; yc = YF + 4.75; flat('sof', PASS, yc, down=True, cell=16); _pw = PASS.bounds
for x_, d_ in ((_pw[0], 1), (_pw[2], -1)):
    a, b = (x_, _pw[1] + .1), (x_, _pw[3] - .1); w = Wall(b, a) if d_ > 0 else Wall(a, b); w = w if w.n[0] * d_ > 0 else Wall(w.q, w.p); n = round(w.L / 8); m = w.L / n
    for i in range(n): w.face('pgd', i * m, i * m + .8, YF - .1, yc); w.face('shop', i * m + .8, (i + 1) * m, YF - .1, YF + 3.9); w.face('pg', i * m + .8, (i + 1) * m, YF + 3.9, yc)
    for i, k in enumerate(('gs', 'roy', 'em2', 'attic') if d_ > 0 else ('em2', 'yoga', 'tenn', 'deal')): sign(k, w, m * (i * 2 + .4 + .5) + .4, YF + 3.6, .1)
for z in np.linspace(_pw[1] + 8, _pw[3] - 8, 7):
    for x_ in (_pw[0] + 6.5, _pw[2] - 6.5): post('pgc', (x_, z), 0, .9, .9, YF - .1, yc)
    post('paint', ((_pw[0] + _pw[2]) / 2, z), 0, 4, .3, yc - .08, yc - .02, '#fbf6e6', 'bfrlk')
for c, ws in RUN:                                        # 통로 위쪽 벽 밑동과 통로 천장 사이
    if c[:4] == 'pass': [w.face('pgd', 0, w.L, yc, Y1 - .35) or w.back('pgd', 0, w.L, yc - .02, Y1) for w in ws]
# ── 윗길에서 상가로 들어가는 문루 두 곳 ──
def tri2(w, m, s0, s1, y0, h, o0, o1, col=None):         # 삼각 박공(앞뒤로 두께가 있다)
    c = (s0 + s1) / 2; t = TX[m][1] if m in TX else (1, 1); tri(m, w.P(s0, o1, y0), w.P(s1, o1, y0), w.P(c, o1, y0 + h), ((s0 / t[0], 0), (s1 / t[0], 0), (c / t[0], -h / t[1])), col); tri(m, w.P(s1, o0, y0), w.P(s0, o0, y0), w.P(c, o0, y0 + h), ((s0 / t[0], 0), (s1 / t[0], 0), (c / t[0], -h / t[1])), col)
    quad(m, w.P(s0, o1, y0), w.P(c, o1, y0 + h), w.P(c, o0, y0 + h), w.P(s0, o0, y0), None, col or '#ffffff'); quad(m, w.P(c, o1, y0 + h), w.P(s1, o1, y0), w.P(s1, o0, y0), w.P(c, o0, y0 + h), None, col or '#ffffff')
PART[0] = '아파트'
for px, hw in GATE_S:
    yd = (DK + .45) / S; rc = G_((px - hw, 925), (px + hw, 925), (px + hw, 1030), (px - hw, 1030)); br = rc.difference(POD).difference(SLAB).intersection(MAIN); br = max(geoms(br), key=lambda g: -g.distance(Point(D(px, 975)))); flat('gran', br, yd, cell=10); flat('conc', br, yd - .8, down=True)
    for w in walls(br):
        if abs(w.u[1]) > abs(w.u[0]): w.face('pgd', 0, w.L, yd - .8, yd + .05); beam('pg', w.P(0, -.15, yd + .5), w.P(w.L, -.15, yd + .5), .3, .5); fence([w.raw(0, -.15), w.raw(w.L, -.15)], 'rail', .8, lambda x, z: yd + .46)
    W2 = 2 * hw * K / S + 2.4; w = at(px, 960, W2); t0 = YU + 2.2; w.box('pg', 0, W2, -2.5, 1.3, yd - 1.1, t0, None, 'frltkb'); c = W2 / 2
    w.box('paint', c - 3.1, c + 3.1, 1.3, 1.33, yd, yd + 4.3, '#241d1b', 'f'); [w.box('pgd', c + s - .35, c + s + .35, 1.3, 1.6, yd, yd + 4.6) for s in (-3.4, 3.4)]; w.box('pgd', c - 3.9, c + 3.9, 1.3, 1.75, yd + 4.6, yd + 5.7); sign('lcv', w, c, yd + 4.75, 1.8)
    for j in range(3): [w.box('bgl', c + s - 1.15, c + s + 1.15, 1.3, 1.36, yd + 6.9 + j * 3.3, yd + 9.2 + j * 3.3, None, 'f') for s in (-1.7, 1.7)]
    w.box('pgd', -.3, W2 + .3, -2.7, 1.7, t0, t0 + .6); tri2(w, 'pg', -.3, W2 + .3, t0 + .6, 2.6, -2.5, 1.6); w.box('paint', c - .55, c + .55, 1.6, 1.64, t0 + 1.0, t0 + 2.0, '#4b3a35', 'f')
# ── 북쪽 정문: 분홍 화강석 신고전풍 ──
PART[0] = '북쪽 정문'; w = Wall(D(1178, 513), D(1062, 527)); L = w.L; c = L / 2
def arch(w, c, r_, y0, ys, o, m, col=None, n=14):        # 반원 아치 면(ys = 반원이 시작하는 높이)
    w.face(m, c - r_, c + r_, y0, ys, o, 0, col); t = TX[m][1] if m in TX else (1, 1)
    for a, b in zip(np.linspace(0, pi, n + 1), np.linspace(0, pi, n + 1)[1:]): P = [(c, ys), (c + r_ * cos(a), ys + r_ * sin(a)), (c + r_ * cos(b), ys + r_ * sin(b))]; tri(m, *[w.P(s, o, y) for s, y in P], [(s / t[0], -y / t[1]) for s, y in P], col)
def archf(w, c, r_, ys, o, th, col, n=14):                # 아치 테두리 돌
    for a, b in zip(np.linspace(0, pi, n + 1), np.linspace(0, pi, n + 1)[1:]): q = [(r_, a), (r_ + th, a), (r_ + th, b), (r_, b)]; quad('paint', *[w.P(c + v * cos(t), o, ys + v * sin(t)) for v, t in q], None, col)
def column(w, s, o, y0, y1, r_, col='#e6c9bb'):            # 코린트풍 기둥: 받침·몸·머리
    p = w.raw(s, o); a = atan2(w.u[1], w.u[0]); post('paint', p, a, r_ * 3, r_ * 3, y0, y0 + .5, col); cyl('paint', p, y0 + .5, y1 - 1.1, r_, r_ * .86, 12, col, False); cyl('paint', p, y1 - 1.1, y1 - .3, r_ * .86, r_ * 1.5, 12, '#d9b8a8', False); [cyl('paint', p, y1 - v, y1 - v + .12, r_ * 1.15, r_ * 1.3, 12, '#f0ddd2', False) for v in (1.0, .7)]; post('paint', p, a, r_ * 3.2, r_ * 3.2, y1 - .3, y1, col)
LT, PK = '#ecd6ca', '#d7ad9b'; arch(w, c, 3.3, YF - .3, YF + 4.9, .06, 'bgl'); archf(w, c, 3.3, YF + 4.9, .1, .6, LT); [w.box('paint', c + s - .3, c + s + .3, 0, .12, YF - .3, YF + 4.9, LT, 'frl') for s in (-3.6, 3.6)]
for s in (-5.2, 5.2): column(w, c + s, 1.0, YF - .3, YF + 9.4, .55)
w.box('paint', c - 6.6, c + 6.6, 0, 1.9, YF + 9.4, YF + 10.7, PK); w.box('paint', c - 6.9, c + 6.9, 0, 2.2, YF + 10.7, YF + 11.0, LT); sign('vmk', w, c, YF + 9.6, 1.95)
[w.box('paint', c + s - .09, c + s + .09, 1.75, 1.95, YF + 11.0, YF + 11.9, LT) for s in np.linspace(-6.5, 6.5, 22)]; w.box('paint', c - 6.7, c + 6.7, 1.7, 2.0, YF + 11.9, YF + 12.1, LT)
for s in (-3.6, 0, 3.6): arch(w, c + s, 1.05, YF + 11.1, YF + 15.2, .06, 'bgl', None, 10); archf(w, c + s, 1.05, YF + 15.2, .1, .3, LT, 10)
for s in (-5.5, -1.8, 1.8, 5.5): column(w, c + s, .9, YF + 11.0, YF + 18.4, .42)
w.box('paint', c - 6.6, c + 6.6, 0, 1.6, YF + 18.4, YF + 20.2, PK); sign('vmm', w, c, YF + 18.75, 1.66); w.box('paint', c - 7.1, c + 7.1, -1.2, 2.0, YF + 20.2, YF + 20.7, LT); tri2(w, 'paint', c - 7.1, c + 7.1, YF + 20.7, 4.0, -1.2, 1.7, PK)
for a, b in (((c - 7.2, YF + 21.0), (c, YF + 25.0)), ((c, YF + 25.0), (c + 7.2, YF + 21.0))): beam('paint', w.P(a[0], .4, a[1]), w.P(b[0], .4, b[1]), 3.4, .45, LT)
for n in range(16): a, b = 2 * pi * n / 16, 2 * pi * (n + 1) / 16; f_ = lambda t, k_: w.P(c + 1.5 * k_ * cos(t), 1.76, YF + 22.3 + .95 * k_ * sin(t)); tri('paint', w.P(c, 1.76, YF + 22.3), f_(a, .8), f_(b, .8), None, '#8a5f52'); quad('paint', f_(a, .8), f_(a, 1), f_(b, 1), f_(b, .8), None, LT)
for s in (1.5, L - 1.5): w.box('shop', s - 1, s + 1, 0, .05, YF - .2, YF + 3.0, None, 'f'); w.box('paint', s - 1.25, s + 1.25, 0, .25, YF + 3.0, YF + 3.5, LT); w.box('bgl', s - .9, s + .9, 0, .05, YF + 11.6, YF + 15.6, None, 'f')
w.box('pgd', 0, L, 0, .3, YU + 2.2, YU + 2.5)
# ── 난계로 쪽 기둥 현관 ──
PART[0] = '난계로 쪽'; w = at(2096, 765, 7); w.box('pg', -.3, 7.3, 0, 3.2, YF + 4.1, YF + 5.3); [w.box('pgc', s, s + .8, 2.2, 3.0, YF - .5, YF + 4.1) for s in (0, 6.2)]; w = Wall(w.raw(0, 3.2), w.raw(7, 3.2)); sign('vmk', w, 3.5, YF + 4.25, .06)

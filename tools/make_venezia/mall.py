# 상가(베네치아메가몰): 벽 둘레를 사진의 구간대로 나눠 창호·루버·돌벽을 하나하나 세운다. H(v) = 아랫길 바닥에서 v m
H = lambda v: YB + v
YU = H(28.4)                                              # 처마
ST_, WH_, BR_ = '#c9ccce', '#e9ebea', '#5f4238'
CX = [560, 638, 692, 1011, 1054, 1178, 1229, 1588, 1682, 1850]
def cls(p, a, b):
    x, y = P_(*p); d = abs(P_(*a)[0] - P_(*b)[0])
    for n, (c, r_) in (('C1', C1), ('C2', C2)):
        if abs(hypot(x - c[0], y - c[1]) - r_) < 7 and not (n == 'C1' and (x > 470 or LOW.distance(Point(p)) < LW + WK_ + .6)): return n
    if LOW.distance(Point(p)) < LW + WK_ + 1.6: return 'Sa' if x < 470 else 'Sb' if x < 716 else 'Sp' if 1588 < x < 1682 else 'Sd' if x > 2012 else 'Sc'
    if x > 2060: return 'E'
    if y < 620 and 1004 < x < 1236 and dist(a, b) < 16 and d < .45 * dist(a, b) / K: return 'GS'
    return ('NB0', 'PW', 'HM', 'TW', 'GW', 'GF', 'GW', 'TE', 'EM', 'PE', 'NB1')[int(np.searchsorted(CX, x))]
_rg = ring(POD); _rr = []
for a, b in zip(_rg, _rg[1:]):                           # 성격이 바뀌는 자리에서 끊는다
    ts = sorted({0, 1, *[t for v in CX + [470, 716, 2012] for t in [(D(v, 0)[0] - a[0]) / (b[0] - a[0]) if abs(b[0] - a[0]) > 1e-6 else -1] if 0 < t < 1]}); _rr += [tuple(np.array(a) + (np.array(b) - a) * t) for t in ts[:-1]]
_rr.append(_rr[0]); SEG = [(Wall(a, b), cls(tuple((np.array(a) + b) / 2), a, b)) for a, b in zip(_rr, _rr[1:]) if dist(a, b) > .01]
k0 = next(i for i in range(len(SEG)) if SEG[i][1] != SEG[i - 1][1]); SEG = SEG[k0:] + SEG[:k0]; _g = []
for w, c in SEG:
    if not _g or _g[-1][0] != c: _g.append((c, []))
    _g[-1][1].append(w)
RUN = [(c, Run(ws)) for c, ws in _g]; RR = {}
for c, R in RUN:
    if c not in RR or R.L > RR[c].L: RR[c] = R
print('벽 구간', [(c, round(R.L, 1)) for c, R in RUN])
def smid(R, px, py=None):                                # 벽 R에서 px(또는 점)에 가장 가까운 자리(m)
    best = (9e9, 0)
    for w, s in zip(R.ws, R.s):
        p = np.array(D(px, py if py is not None else P_(*w.p)[1])); t = float(np.clip((p - w.p) @ w.u / S, 0, w.L)); q = P_(*w.raw(t)); e = abs(q[0] - px) + (abs(q[1] - py) if py is not None else 0)
        if e < best[0]: best = (e, s + t)
    return best[1]
def pic(R, m, a, b, y0, y1, o, u):                       # 그림 한 장을 꺾인 벽에 이어 붙인다
    for w, p, q, s in R.cut(a, b): f = lambda v: u[0] + (u[2] - u[0]) * (s + v - a) / (b - a); uvq(w, m, p, q, y0, y1, o, (f(p), u[1], f(q), u[3]))
_sk = [0]
def shopw(R, a, b, y0=None, y1=None, d=.35, col='#8d8a86', door=True, k=None, nx=None, trans=.8):      # 가게 유리: 안이 보이는 그림 + 창틀 + 문
    y0 = H(.3) if y0 is None else y0; y1 = H(3.55) if y1 is None else y1
    for p, q in spans(a, b, 6.0): i = _sk[0] % 4 if k is None else k; _sk[0] += 1; u = (i % 2 * .5 + .005, i // 2 * .5 + .005, i % 2 * .5 + .495, i // 2 * .5 + .495); pic(R, 'shop', p, q, y0, y1, -d, u)
    reveal(R, 'paint', a, b, y0, y1, d, 0, col); frame(R, a, b, y0, y1, nx or max(2, round((b - a) / 1.45)), (trans, .09), -d, .09, .06, col)
    if door and b - a > 2.5: c = a + (b - a) * (.5 if b - a < 7 else .36); [R.box('paint', c + v - .05, c + v + .05, -d, -d + .13, y0, y0 + (y1 - y0) * trans, '#5c5a58', 'frl') for v in (-.95, 0, .95)]; [R.box('paint', c + v - .02, c + v + .02, -d + .13, -d + .19, y0 + .8, y0 + 1.5, '#e8e9ea') for v in (-.14, .14)]
def ground1(R, a, b, pier=.9, bay=6.6, m='pg', top=4.1, shop=True, **kw):      # 1층: 분홍돌 기둥 사이 가게 유리
    bs = spans(a, b, bay); HO = [(p + pier / 2, q - pier / 2, H(.3), H(3.55)) for p, q in bs]; holed(R, m, a, b, H(-.6), H(top), HO)
    for p, q, *_ in HO: shopw(R, p, q, **kw)
    R.box('pl', a, b, 0, .05, H(3.68), H(top - .05), None, 'ftb'); return HO
def bandglass(R, a, b, top=None, nw=1.4):                # 원통·양옆의 가로 띠: 유리와 기운 가로살
    n = max(1, round((b - a) / nw)); R.box('pl', a, b, -.05, .1, H(4.1), H(5.6), None, 'ftb'); R.box('pls', a, b, 0, .2, H(4.1), H(4.28), None, 'ftb'); R.box('pls', a, b, 0, .2, H(5.42), H(5.6), None, 'ftb')
    glass(R, 'gl', a, b, H(5.6), H(11.0), n, (.1, .22, .5, .8), .2, 0, ST_, .07, None, .12); R.box('paint', a, b, -.05, .22, H(10.85), H(11.15), BR_, 'ftb'); glass(R, 'gd', a, b, H(11.15), H(13.2), n, (), .16, 0, ST_, .07)
    for y0, y1, k in ((13.2, 15.1, 'l'), (15.1, 16.6, 'g'), (16.6, 18.6, 'l'), (18.6, 19.8, 'g'), (19.8, 22.0, 'l'), (22.0, 23.6, 'g'), (23.6, 25.4, 'l'), (25.4, 25.8, 'g')):
        if k == 'l': louver(R, a, b, H(y0) + .05, H(y1) - .05, .04, .19, .15, '#8b8f90', '#3b3d3f'); [R.box('paint', x - .035, x + .035, 0, .2, H(y0), H(y1), '#9fa3a5', 'frl') for x in np.linspace(a, b, n // 2 + 1)]
        else: glass(R, 'gt', a, b, H(y0), H(y1), n, (), .1, 0, ST_, .06)
        R.box('paint', a, b, -.05, .2, H(y0) - .07, H(y0) + .07, ST_, 'ftb')
    R.box('paint', a, b, -.05, .24, H(25.75), H(25.95), ST_, 'ftb')
def chev(R, c, y, wd=1.5, h=1.75):                       # 화살 살창
    a, b = c - wd / 2, c + wd / 2; glass(R, 'gd', a, b, y, y + h, 1, (), .22, 0, '#d9d4cf', .07); w = R.at(c); m = w.c0
    for v in np.linspace(-.35, 1.0, 6):
        for sg_ in (-1, 1):
            A, B = np.array((0, y + h * v)), np.array((sg_ * wd / 2, y + h * (v - .38))); t0, t1 = 0, 1
            lo, hi = y + .05, y + h - .05; ya, yb_ = A[1], B[1]
            if max(ya, yb_) < lo or min(ya, yb_) > hi: continue
            f = lambda Y_: (Y_ - ya) / (yb_ - ya); t0 = max(0, f(hi)) if ya > hi else 0; t1 = min(1, f(lo)) if yb_ < lo else 1
            if t1 - t0 > .05: P, Q = A + (B - A) * t0, A + (B - A) * t1; beam('paint', w.P(m + P[0], -.14, P[1]), w.P(m + Q[0], -.14, Q[1]), .05, .06, '#e3e0dc')
def sqwin(R, a, b, y0, y1, nx=2, ys=(.5,), m='gl', d=.28, col=WH_): glass(R, m, a, b, y0, y1, nx, ys, d, 0, col, .07)
# ── 분홍벽 두 군데 ──
def pinkwall(R, cols=6, rows=5):
    HO = ground1(R, 0, R.L); R.box('pl', 0, R.L, 0, .12, H(4.1), H(5.5), None, 'ftb'); R.box('pls', 0, R.L, 0, .24, H(5.4), H(5.6), None, 'ftb'); h2 = [(p + .6, q - .6, H(6.1), H(10.3)) for p, q in spans(0, R.L, 6.6)]; ch = [(R.L * (i + .5) / cols, H(12.3 + j * 2.75)) for i in range(cols) for j in range(rows)]
    holed(R, 'pg', 0, R.L, H(5.6), YU + .9, h2 + [(c - .75, c + .75, y, y + 1.75) for c, y in ch]); [chev(R, *q) for q in ch]
    for p, q, y0, y1 in h2:                              # 2층 흰 틀 창: 가운데 큰 유리, 양옆 작은 칸 세 단
        glass(R, 'gl', p, q, y0, y1, 1, (), .3, 0, WH_, .09); k = min(1.2, (q - p) * .24); [R.box('paint', x - .045, x + .045, -.3, -.18, y0, y1, WH_, 'frl') for x in (p + k, q - k)]; [frame(R, u, v, y0, y1, 1, (.27, .6), -.3, .1, .06, WH_, True) for u, v in ((p, p + k), (q - k, q))]; R.box('paint', p + k, q - k, -.3, -.2, y0 + .75, y0 + .83, WH_, 'ftb')
    R.box('pgd', 0, R.L, 0, .12, H(11.1), H(11.35), None, 'ftb'); R.box('pls', 0, R.L, 0, .3, YU + .5, YU + .9, None, 'frltb'); R.box('pls', 0, R.L, 0, .18, YU + .1, YU + .5, None, 'frlb')
pinkwall(RR['PW'], 3); pinkwall(RR['PE'], 6)
# ── 흰 타일벽 ── 밑 두 층은 청록 커튼월과 은색 지느러미, 위는 긴 세로창과 내민 창 상자
def lobby(R, a, b):
    glass(R, 'gd', a, b, H(.2), H(4.4), round((b - a) / 3), (.72,), 1.6, 0, '#7f8385', .08, 'wt'); R.face('wt', a, b, H(-.6), H(.2)); R.box('paint', a, b, -.1, .25, H(4.4), H(4.95), '#d9dcdc', 'ftb'); n = round((b - a) / 1.5); glass(R, 'gt', a, b, H(4.95), H(10.9), n, (.25, .5, .75), .12, 0, WH_, .07)
    [R.box('paint', x - .05, x + .05, 0, .55, H(4.6), H(11.0), '#dfe2e3', 'frltb') for x in np.linspace(a, b, n + 1)]; R.box('paint', a, b, -.1, .35, H(10.9), H(11.25), '#d9dcdc', 'ftb'); [(lambda w: pcol(w.raw(w.c0, -.55), atan2(w.u[1], w.u[0]), .7, .7, H(-.3), H(4.4), []))(R.at(x)) for x in np.linspace(a + .5, b - .5, max(2, round((b - a) / 8)))]
def tallwin(c): return [(c - .75, c + .75, H(12.6), H(20.4)), (c - .75, c + .75, H(21.8), H(25.0))]
def winbox(R, a, b):                                     # 은색 테를 두른 내민 창: 유리/가로살이 번갈아 든다
    y0, y1, o = H(13.0), H(26.0), .95; n = 7 if b - a < 24 else 10; R.box('paint', a, b, 0, o, y0, y0 + .35, '#d3d7d9', 'frltb'); R.box('paint', a, b, 0, o, y1 - .35, y1, '#d3d7d9', 'frltb'); [R.box('paint', x, x + .4, 0, o, y0, y1, '#d3d7d9', 'frl') for x in (a, b - .4)]; u, v = a + .4, b - .4; ys = np.array((0, .2, .42, .6, .82, 1)) * (y1 - y0 - .7) + y0 + .35
    for i, (p, q) in enumerate(zip(ys, ys[1:])):
        if i % 2: louver(R, u, v, p, q, o - .3, .19, .15, '#b3b7b8', '#4a4d4f')
        else: R.face('gt', u, v, p, q, o - .3); frame(R, u, v, p, q, n * 2, (), o - .3, .08, .05, ST_)
    [R.box('paint', x - .06, x + .06, o - .3, o - .02, y0, y1, '#dde0e1', 'frl') for x in np.linspace(u, v, n + 1)]
def tilewall(R, cols, bx):
    lobby(R, 0, R.L); holed(R, 'wt', 0, R.L, H(11.25), YU + .6, [h for c in cols for h in tallwin(c)] + [(*bx, H(13.0), H(26.0))]); winbox(R, *bx)
    for c in cols:
        for h in tallwin(c): n = max(2, round((h[3] - h[2]) / 1.25)); glass(R, 'gl', *h, 2, tuple(np.arange(1, n) / n), .28, 0, WH_, .07)
R = RR['TE']; L = R.L; tilewall(R, [3.5, 7.2] + [L - 3.5 - 3.4 * i for i in range(3)], (L * .5 - 15.5, L * .5 + 13.5)); R = RR['TW']; L = R.L; tilewall(R, [3.2, 6.4, 9.6, L - 16.5, L - 13.0], (13.2, 33.5) if L > 52 else (12.6, 31))
# ── 회색 금속판 홈 두 군데(이마트 통로 위·서쪽) ── 마름모 격자판, 은색 가로살 차양, 굽은 버팀대
def metal(R, base, cols):
    a, b = 0, R.L; R.face('mt', a, b, base, YU + .2, -.9); reveal(R, 'mt', a, b, base, YU + .2, .9, 0, None, 'lr'); R.box('mt', a, b, -.9, -.4, base - .5, base + .25, None, 'ftb')
    for p, q in spans(a + 1.1, b - 1.1, cols):
        for j in range(2): y0 = base + 1.6 + j * 6.6; y1 = y0 + 5.6; R.face('lat', p + .35, q - .35, y0 + .35, y1 - .35, -.78); [[R.box('paint', u, v, -.9, -.9 + dp, s_, t, '#cdd1d3', 'frltb') for u, v, s_, t in ((p + i, q - i, y0 + i, y0 + i + .14), (p + i, q - i, y1 - i - .14, y1 - i), (p + i, p + i + .14, y0 + i, y1 - i), (q - i - .14, q - i, y0 + i, y1 - i))] for i, dp in ((0, .3), (.32, .2))]
    yc = YU - 2.0; [R.box('paint', a + .3, b - .3, .1 + i * .32, .1 + i * .32 + .05, yc, yc + .3, '#d5d9da', 'ftkb') for i in range(8)]
    for x in np.linspace(a + .8, b - .8, max(3, round((b - a) / 4))): w = R.at(x); P = [(-.9, yc - 2.2), (-.2, yc - 1.5), (1.0, yc - .5), (2.6, yc + .1)]; [beam('paint', w.P(w.c0, p[0], p[1]), w.P(w.c0, q[0], q[1]), .12, .18, '#c5c9cb') for p, q in zip(P, P[1:])]
metal(RR['EM'], H(9.1), 7.0); metal(RR['HM'], H(9.1), 9.0)
def inward(poly, edge=1.2):                              # 안으로 물러난 자리의 벽(안쪽을 보는 면)
    o = [Wall(b, a) for a, b in zip(ring(poly), ring(poly)[1:]) if dist(a, b) > .05]; o = [w for w in o if POD.buffer(-edge * .25).contains(Point(w.raw(w.L / 2)))]; return o
for w in inward(HOLL):
    w.face('pg', 0, w.L, H(0), H(8.7), 0, 0, None, None, YB); R_ = Run([w])
    if w.L > 5: shopw(R_, 1.2, w.L - 1.2, H(.3), H(3.8), -.02); louver(R_, 1.2, w.L - 1.2, H(5.0), H(8.0), .02, .2)
flat('sof', HOLL, H(8.7), down=True, cell=16); R = RR['HM']; [pcol(R.raw(x, -.6), atan2(R.at(x).u[1], R.at(x).u[0]), 1.1, 1.1, H(-.2), H(8.7), [H(1.2), H(3.0), H(4.8), H(6.6)]) for x in (.6, R.L - .6)]
# ── 양옆 띠·원통 ──
for c in ('NB0', 'NB1', 'C1', 'C2'):
    R = RR[c]; ground1(R, 0, R.L, 1.0, 6.4); bandglass(R, 0, R.L)
    if c[0] == 'C': R.face('mw', 0, R.L, H(25.9), H(30.1), .0); R.box('paint', 0, R.L, -.2, .18, H(30.1), H(30.35), ST_, 'ftb'); R.box('paint', 0, R.L, 0, .05, H(27.95), H(28.05), '#a9adaf', 'f'); [R.box('paint', x - .02, x + .02, 0, .03, H(25.9), H(30.1), '#a9adaf', 'f') for x in np.linspace(0, R.L, max(2, round(R.L / 2.4)))]
    else: R.face('wt', 0, R.L, H(25.9), YU + .6)
for (cx, cy), r0, r1, a0, a1 in ((C1[0], 104, 124, 60, 330), (C2[0], 52, 66, -150, 130)):      # 모서리 원통 위 큰 원판 처마
    A = np.radians(np.linspace(a0, a1, 64)); pt = lambda r_, a: D(cx + r_ * cos(a), cy + r_ * sin(a)); q = lambda r_, a, y: V3(pt(r_, a), y); ri = r0 * .86; yb0, yb1, yt = H(33.9), H(33.5), H(35.1)
    for b, a in zip(A, A[1:]):
        quad('paint', q(ri, a, yb0), q(ri, b, yb0), q(r1 - 5, b, yb1), q(r1 - 5, a, yb1), None, '#8c9092'); quad('paint', q(r1 - 5, a, yb1), q(r1 - 5, b, yb1), q(r1, b, yb1 + .55), q(r1, a, yb1 + .55), None, '#b7bbbd'); quad('paint', q(r1, b, yb1 + .55), q(r1, a, yb1 + .55), q(r1, a, yt - .25), q(r1, b, yt - .25), None, '#d9dcdd'); quad('paint', q(r1, b, yt - .25), q(r1, a, yt - .25), q(r1 - 3, a, yt), q(r1 - 3, b, yt), None, '#e4e7e8'); quad('paint', q(r1 - 3, b, yt), q(r1 - 3, a, yt), q(ri, a, yt + .1), q(ri, b, yt + .1), None, '#e1e3e3'); quad('paint', q(ri, a, yb0), q(ri, b, yb0), q(ri, b, H(30.1)), q(ri, a, H(30.1)), None, '#5d6163'); quad('paint', q(ri, b, H(30.1)), q(ri, a, H(30.1)), q(ri, a, yt + .1), q(ri, b, yt + .1), None, '#7d8183')
    for a in A[3::6]: p = pt(r0 * .97, a); post('paint', pt(r0 * .985, a), a + pi / 2, .42, .7, H(29.2), H(34.1), '#c3c7c8'); beam('paint', V3(p, H(33.2)), V3(pt(r1 - 6, a), yb1 + .1), .16, .3, '#9ea2a4')
    for a in (a0, a1): a = radians(a); [quad('paint', *z, None, '#d3d6d7') for z in ((q(ri, a, yb0), q(r1 - 5, a, yb1), q(r1 - 3, a, yt), q(ri, a, yt + .1)), (q(r1 - 5, a, yb1), q(ri, a, yb0), q(ri, a, yt + .1), q(r1 - 3, a, yt)))]
exec(open(os.path.join(HERE, 'mall_gate.py'), encoding='utf8').read()); exec(open(os.path.join(HERE, 'mall_south.py'), encoding='utf8').read())

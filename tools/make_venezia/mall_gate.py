# ── 북쪽 정문: 분홍 화강석 신고전풍 ── 높이·폭은 사진에서 잰 값(앞면 21.2m, 아치 반지름 4.6, 꼭대기 38)
PART[0] = '북쪽 정문'; w = Wall(D(*GATE_A[1]), D(*GATE_A[0])); L = w.L; c = L / 2; RA, YA = 4.6, H(11.6); GR1 = Run([w]); LT = '#e7cfc3'
for cc, R in RUN:
    if cc == 'GF' and R.L < 5: R.face('pg', 0, R.L, H(-.6), H(33.3))
    if cc == 'GS': R.face('pg', 0, R.L, H(-.6), H(33.3)); [R.box('pls', 0, R.L, 0, d, H(a), H(b), None, 'ftb') for a, b, d in ((17.6, 18.0, .12), (20.5, 21.5, .3), (28.8, 29.3, .12), (32.6, 33.3, .35))]
for s, f_ in ((0, 'l'), (L - .02, 'r')): w.box('pg', s, s + .02, -8, .3, H(-.6), H(33.3), None, f_)
def arcpts(r_, n=28): return [(c + r_ * cos(t), YA + r_ * sin(t)) for t in np.linspace(0, pi, n + 1)]
def mould(w, a, b, y0, y1, o, m='pls', e=0):              # 계단처럼 나온 몰딩 세 줄
    h = (y1 - y0) / 3; [w.box(m, a - e * v, b + e * v, 0, o * v, y0 + h * i, y0 + h * (i + 1), None, 'frltb') for i, v in enumerate((.45, .75, 1))]
def panel(w, a, b, y0, y1, o, t=.12, d=.06): [w.box('pls', p, q, o, o + d, u, v, None, 'frltb') for p, q, u, v in ((a, b, y0, y0 + t), (a, b, y1 - t, y1), (a, a + t, y0 + t, y1 - t), (b - t, b, y0 + t, y1 - t))]
def fcol(p, ang, y0, y1, r_, fl=16, sq=True):             # 세로홈 원기둥: 받침·홈 몸통·코린트풍 머리
    post('pls', p, ang, r_ * 2.9, r_ * 2.9, y0, y0 + r_ * .7); cyl('pls', p, y0 + r_ * .7, y0 + r_ * 1.05, r_ * 1.35, r_ * 1.3, 20, None, True); cyl('pls', p, y0 + r_ * 1.05, y0 + r_ * 1.35, r_ * 1.12, r_ * 1.08, 20, None, True); x, z = X(p[0]), Z(p[1]); ya, yb_ = y0 + r_ * 1.3, y1 - r_ * 2.9; n = fl * 2
    for i in range(n): a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; ra, rb = (r_, r_ * .9) if i % 2 == 0 else (r_ * .9, r_); k = .87; f = lambda t, r0, y: (x + r0 * cos(t), y, z + r0 * sin(t)); quad('paint', f(b, rb, ya), f(a, ra, ya), f(a, ra * k, yb_), f(b, rb * k, yb_), None, '#d9a898' if i % 2 else '#cf9a89')
    cyl('pls', p, yb_, yb_ + r_ * .18, r_ * 1.0, r_ * 1.0, 20); cyl('pls', p, yb_ + r_ * .18, y1 - r_ * .5, r_ * .85, r_ * 1.25, 16, None, False)
    for j, (yy, rr, hh) in enumerate(((yb_ + r_ * .2, .88, 1.0), (yb_ + r_ * .95, .95, 1.1))):      # 아칸서스 잎 두 단
        for i in range(8): t = 2 * pi * (i + j * .5) / 8; d_ = np.array((cos(t), 0, sin(t))); s_ = np.array((-sin(t), 0, cos(t))); A = np.array((x, yy, z)) + d_ * r_ * rr; B = A + d_ * r_ * .22 + (0, r_ * hh * .8, 0); C_ = B + d_ * r_ * .25 + (0, -r_ * .05, 0); quad('paint', tuple(A + s_ * -r_ * .26), tuple(A + s_ * r_ * .26), tuple(B + s_ * r_ * .22), tuple(B - s_ * r_ * .22), None, LT); quad('paint', tuple(A + s_ * r_ * .26), tuple(A - s_ * r_ * .26), tuple(B - s_ * r_ * .22), tuple(B + s_ * r_ * .22), None, LT); quad('paint', tuple(B - s_ * r_ * .22), tuple(B + s_ * r_ * .22), tuple(C_ + s_ * r_ * .1), tuple(C_ - s_ * r_ * .1), None, LT); quad('paint', tuple(B + s_ * r_ * .22), tuple(B - s_ * r_ * .22), tuple(C_ - s_ * r_ * .1), tuple(C_ + s_ * r_ * .1), None, '#c9ab9d')
    for i in range(4): t = ang + pi / 4 + pi / 2 * i; q = (p[0] + cos(t) * r_ * 1.45 * S, p[1] + sin(t) * r_ * 1.45 * S); cyl('pls', q, y1 - r_ * .85, y1 - r_ * .4, r_ * .24, r_ * .24, 10, None, True, True)
    post('pls', p, ang, r_ * 2.7, r_ * 2.7, y1 - r_ * .42, y1, None, 'frltkb')
ANG = atan2(w.u[1], w.u[0]); t_ = TX['pg'][1]
def pq(m, *P, o=0): T__ = TX[m][1]; quad(m, *[w.P(s, o, y) for s, y in P], [(s / T__[0], 1 - (y - YB) / T__[1]) for s, y in P])
A = arcpts(RA); w.face('pg', 0, c - RA, H(-.6), YA, 0, 0, None, None, YB); w.face('pg', c + RA, L, H(-.6), YA, 0, 0, None, None, YB)
for (x1, y1), (x0, y0) in zip(A, A[1:]): pq('pg', (x0, y0), (x1, y1), (x1, H(17.6)), (x0, H(17.6)))
w.face('pg', 0, c - RA, YA, H(17.6), 0, 0, None, None, YB); w.face('pg', c + RA, L, YA, H(17.6), 0, 0, None, None, YB)
for r0, r1, o, m in ((RA, RA + .5, .22, 'pls'), (RA + .5, RA + .95, .14, 'pl'), (RA + .95, RA + 1.15, .26, 'pls')):      # 겹 테두리
    P, Q = arcpts(r0), arcpts(r1)
    for (a, b), (d, e) in zip(zip(P, P[1:]), zip(Q, Q[1:])): pq(m, b, a, d, e, o=o); quad(m, w.P(d[0], o, d[1]), w.P(d[0], 0, d[1]), w.P(e[0], 0, e[1]), w.P(e[0], o, e[1])); quad(m, w.P(a[0], 0, a[1]), w.P(a[0], o, a[1]), w.P(b[0], o, b[1]), w.P(b[0], 0, b[1]))
w.box('pls', c - .45, c + .45, .1, .5, YA + RA - .1, YA + RA + 1.35, None, 'frltb')      # 이맛돌
DV = 6.0                                                 # 아치 안: 옆벽, 둥근 천장, 안쪽 유리벽
for s, sg_ in ((c - RA, 1), (c + RA, -1)):
    v = Wall(w.raw(s, 0), w.raw(s, -DV)) if sg_ > 0 else Wall(w.raw(s, -DV), w.raw(s, 0)); v.face('pg', 0, v.L, H(-.3), YA, 0, 0, None, None, YB); v.box('pls', 0, v.L, 0, .22, YA - .7, YA, None, 'ftb'); [v.box('pl', a, a + 1.0, 0, .12, H(-.2), YA - .7, None, 'frl') for a in (.3, 2.6, 4.9)]
for (x1, y1), (x0, y0) in zip(A, A[1:]): quad('gceil', w.P(x1, 0, y1), w.P(x0, 0, y0), w.P(x0, -DV, y0), w.P(x1, -DV, y1), ((0, (x1 - c) / 6.4), (0, (x0 - c) / 6.4), (.94, (x0 - c) / 6.4), (.94, (x1 - c) / 6.4)))
o = -DV + .02; w.face('gd', c - RA, c + RA, H(6.4), YA, o); [tri('gd', w.P(c, o, YA), w.P(x1, o, y1), w.P(x0, o, y0), [(.5, .5), (.5 + (x1 - c) / 14, .5 - (y1 - YA) / 10), (.5 + (x0 - c) / 14, .5 - (y0 - YA) / 10)]) for (x1, y1), (x0, y0) in zip(A, A[1:])]
for x in np.linspace(-RA, RA, 9): w.box('paint', c + x - .05, c + x + .05, o, o + .12, H(6.4), YA + sqrt(max(0, RA ** 2 - x * x)), '#3a3634', 'frl')
for y in (H(8.1), H(9.8), YA): w.box('paint', c - RA, c + RA, o, o + .1, y - .05, y + .05, '#3a3634', 'ftb')
for v in (1.7, 3.2): h_ = sqrt(RA ** 2 - v * v); w.box('paint', c - h_, c + h_, o, o + .1, YA + v - .05, YA + v + .05, '#3a3634', 'ftb')
w.box('pls', c - RA, c + RA, o, o + .7, H(5.3), H(6.4), None, 'ftb'); mould(Wall(w.raw(c - RA, o + .7), w.raw(c + RA, o + .7)), 0, 2 * RA, H(6.0), H(6.4), .25); w.face('shop', c - RA, c + RA, H(-.1), H(5.3), o - .05); frame(GR1, c - RA, c + RA, H(-.1), H(5.3), 10, (.56,), o, .14, .09, '#8f9395'); [GR1.box('paint', c + x - .03, c + x + .03, o + .14, o + .22, H(.9), H(2.1), '#e9ebec') for x in np.linspace(-3.68, 3.68, 5) for x in (x - .15, x + .15)]
v = Wall(w.raw(c - RA, o + .7), w.raw(c + RA, o + .7)); text3(v, '베네치아 메가몰', 'G9', RA + .5, H(5.42), .72, .1, '#ffffff'); sign('m_va', v, RA - 2.9, H(5.42), .05, 1.0, .62); sign('gate01', v, RA + 4.0, H(3.9), .05)
for s in (-1, 1):                                        # 아치 옆 세로홈 기둥과 사각기둥
    fcol(w.raw(c + s * 5.6, .95), ANG, H(-.2), YA + .35, .5); w.box('pls', c + s * 5.6 - .8, c + s * 5.6 + .8, 0, 1.75, YA + .35, YA + .95, None, 'frltb'); w.box('pl', c + s * 5.6 - .62, c + s * 5.6 + .62, 0, .25, H(-.2), YA + .35, None, 'frl')
    a = 0 if s < 0 else L - 3.7; w.box('pg', a, a + 3.7, 0, .55, H(-.6), H(17.6), None, 'frl'); v = Wall(w.raw(a, .55), w.raw(a + 3.7, .55)); v.box('ro', -.1, 3.8, -.5, .12, H(-.4), H(1.3), None, 'frlt'); v.box('pls', -.15, 3.85, -.5, .18, H(1.3), H(1.55), None, 'frltb')
    for y0, y1 in ((2.1, 5.6), (6.2, 10.9), (12.6, 16.8)): panel(v, .55, 3.15, H(y0), H(y1), 0); v.face('pl', .75, 2.95, H(y0) + .2, H(y1) - .2, .01, 0, None, None, YB)
    v.box('pls', -.12, 3.82, -.5, .16, H(11.4), H(12.2), None, 'frltb')
E0 = Wall(w.raw(-.25, .55), w.raw(L + .25, .55)); LE_ = E0.L      # 글자가 붙는 띠
E0.face('pg', 0, LE_, H(17.6), H(21.5), 0, 0, None, None, YB); [E0.box('pg', p, q, -.8, 0, H(17.6), H(21.5), None, 'rl') for p, q in ((0, LE_),)]; E0.box('pg', 0, LE_, -.6, 0, H(17.58), H(17.62), None, 'b'); E0.box('pls', -.1, LE_ + .1, -.5, .14, H(17.6), H(17.95), None, 'frltb'); E0.box('pls', -.15, LE_ + .15, -.5, .2, H(17.95), H(18.2), None, 'frltb'); mould(E0, 0, LE_, H(20.5), H(21.5), .75, 'pls', .5); E0.box('pgd', 0, LE_, 0, .05, H(18.25), H(20.45), None, 'f')
text3(E0, 'VENEZIA MEGA MALL', 'M6', LE_ / 2 + .9, H(18.75), 1.5, .28, '#f7f7f5', '#c9cbcc', .05, 0, 14.5); sign('m_va', E0, LE_ / 2 - 7.6, H(18.7), .25, 1.5, 1.0)
# 로지아: 바닥 21.5, 천장 28.8, 깊이 4m
DL = 4.0; B_ = Wall(w.raw(0, -DL), w.raw(L, -DL)); BR2 = Run([B_]); y0, y1 = H(21.5), H(28.8); quad('gran', w.P(0, .55, y0 + .02), w.P(L, .55, y0 + .02), w.P(L, -DL, y0 + .02), w.P(0, -DL, y0 + .02), ((0, 0), (4.4, 0), (4.4, .9), (0, .9))); quad('gceil', w.P(0, -DL, y1), w.P(L, -DL, y1), w.P(L, .55, y1), w.P(0, .55, y1), ((0, 0), (3.3, 0), (3.3, .7), (0, .7)))
[beam('pls', w.P(s, .4, y1 - .0), w.P(s, -DL, y1 - .0), .4, .35) for s in np.linspace(2.5, L - 2.5, 6)]; B_.face('pg', 0, L, y0, y1, 0, 0, None, None, YB)
def awin(v, cx, r_, y0, ys, o, col='#3a3634'):           # 아치창
    P = [(cx + r_ * cos(t), ys + r_ * sin(t)) for t in np.linspace(0, pi, 17)]; v.face('gd', cx - r_, cx + r_, y0, ys, o)
    for p, q in zip(P, P[1:]): tri('gd', v.P(cx, o, ys), v.P(*(p[0], o, p[1])), v.P(*(q[0], o, q[1])), [(.5, .5), (.6, .4), (.4, .4)]); e = [(cx + (r_ + .3) * (a[0] - cx) / r_, ys + (r_ + .3) * (a[1] - ys) / r_) for a in (p, q)]; quad('pls', v.P(q[0], o + .1, q[1]), v.P(p[0], o + .1, p[1]), v.P(e[0][0], o + .1, e[0][1]), v.P(e[1][0], o + .1, e[1][1])); quad('pls', v.P(e[0][0], o + .1, e[0][1]), v.P(e[0][0], 0, e[0][1]), v.P(e[1][0], 0, e[1][1]), v.P(e[1][0], o + .1, e[1][1]))
    [v.box('pls', cx + s * (r_ + .15) - .15, cx + s * (r_ + .15) + .15, 0, o + .1, y0, ys, None, 'frlt') for s in (-1, 1)]; [v.box('paint', cx + x - .03, cx + x + .03, o, o + .07, y0, ys + sqrt(max(0, r_ * r_ - x * x)), col, 'frl') for x in np.linspace(-r_, r_, 5)]; [v.box('paint', cx - r_, cx + r_, o, o + .07, y - .03, y + .03, col, 'ftb') for y in np.arange(y0, ys + .1, (ys - y0) / 3)]; v.box('pls', cx - r_ - .4, cx + r_ + .4, 0, .3, y0 - .25, y0, None, 'frltb')
for s in (-5.3, 0, 5.3): awin(B_, c + s, 1.35, H(22.6), H(25.9), .03)
for a, b in ((0, 2.2), (L - 2.2, L)):
    w.box('pg', a, b, -DL, .5, y0, y1, None, 'frlk'); v = Wall(w.raw(a, .5), w.raw(b, .5)); panel(v, .35, 1.85, y0 + 1.5, y1 - 1.2, 0); v.box('pls', -.1, 2.3, -.5, .14, y0, y0 + .9, None, 'frlt'); v.box('pls', -.1, 2.3, -.5, .14, y1 - .8, y1, None, 'frlt')
for s in (4.1, 8.43, L - 8.43, L - 4.1): w.box('pls', s - .55, s + .55, -.6, .5, y0, y0 + 1.0, None, 'frltk'); fcol(w.raw(s, -.05), ANG, y0 + 1.0, y1, .4)
for a, b in zip((2.2, 4.65, 8.98, L - 7.88, L - 3.55), (3.55, 7.88, L - 8.98, L - 4.65, L - 2.2)): w.box('pls', a, b, -.1, .25, y0 + .85, y0 + 1.0, None, 'ftkb'); [cyl('pls', w.raw(x, .07), y0, y0 + .85, .07, .11, 8, None, False) for x in np.arange(a + .2, b, .34)]
E1 = Wall(w.raw(-.1, .55), w.raw(L + .1, .55)); l1 = E1.L; E1.box('pg', 0, l1, -3, 0, y1, H(33.3), None, 'frlb'); E1.box('pls', -.08, l1 + .08, -.5, .12, y1, y1 + .5, None, 'frltb'); E1.box('pls', -.12, l1 + .12, -.5, .2, y1 + .5, y1 + .75, None, 'frltb'); [panel(E1, a + .25, b - .25, H(30.1), H(31.9), 0) for a, b in spans(.3, l1 - .3, 2.3)]; mould(E1, 0, l1, H(32.3), H(33.3), .95, 'pls', .7)
a0, b0 = -.9, l1 + .9; ya, yp = H(33.3), H(38.0); m0 = l1 / 2; GD = 16.0      # 박공: 세 겹 몰딩, 둥근 메달, 뒤로 긴 지붕
pqe = lambda m, o, *P: [tri(m, *[E1.P(s, o, y) for s, y in P], [(s / 7.2, 1 - (y - YB) / 7.2) for s, y in P])]
pqe('pg', .1, (a0 + .9, ya), (b0 - .9, ya), (m0, yp - .55))
for i, (e, d, h) in enumerate(((0, 1.05, .32), (.34, .75, .28), (.64, .45, .26))):
    for s0, s1 in ((a0 + e * 2, m0), (b0 - e * 2, m0)): beam('pls', E1.P(s0, d / 2, ya + .12 + .32 - (0 if i == 0 else e * .0)), E1.P(s1, d / 2, yp + .3 - e), d, h)
v = E1.P; roof = lambda s0, s1: quad('paint', v(s0, 1.0, ya + .45), v(s1, 1.0, yp + .32), v(s1, -GD, yp + .32), v(s0, -GD, ya + .45), None, '#c9ced0'); quad('paint', v(a0, 1.0, ya + .45), v(m0, 1.0, yp + .32), v(m0, -GD, yp + .32), v(a0, -GD, ya + .45), None, '#c4c9cb'); quad('paint', v(m0, 1.0, yp + .32), v(b0, 1.0, ya + .45), v(b0, -GD, ya + .45), v(m0, -GD, yp + .32), None, '#c4c9cb')
pqb = [v(b0 - .9, -GD, ya), v(a0 + .9, -GD, ya), v(m0, -GD, yp)]; tri('pg', *pqb, ((0, 0), (3, 0), (1.5, -.65)))
for s0, s1 in ((a0 + .9, a0 + .91), (b0 - .91, b0 - .9)): E1.box('pg', s0, s1, -GD, -3 + .01, YU - .5, ya + .4, None, 'rlk')
E1.box('pg', a0 + .9, b0 - .9, -GD - .01, -GD, YU - .5, ya, None, 'k')
for r0, r1, d in ((0, .62, .14), (.62, .78, .3), (.95, 1.15, .24)):
    for i in range(24): a, b = 2 * pi * i / 24, 2 * pi * (i + 1) / 24; q = lambda r_, t, o: E1.P(m0 + r_ * cos(t), o, H(35.15) + r_ * sin(t)); quad('pls' if r0 else 'pgd', q(r0, a, d), q(r1, a, d), q(r1, b, d), q(r0, b, d)); quad('pls', q(r1, a, d), q(r1, a, .05), q(r1, b, .05), q(r1, b, d))
# 양옆 물러난 날개
for cc, R in RUN:
    if cc == 'GW':
        l = R.L; m0_ = l / 2; HO = [(m0_ - 1.5, m0_ + 1.5, H(.3), H(3.7)), (m0_ - 1.1, m0_ + 1.1, H(7.4), H(11.0)), (m0_ - 1.1, m0_ + 1.1, H(13.4), H(16.8)), (m0_ - 1.1, m0_ + 1.1, H(22.9), H(26.2))]; holed(R, 'pg', 0, l, H(-.6), YU + 1.2, HO); shopw(R, *HO[0], door=False)
        for h in HO[1:]: sqwin(R, *h, 2, (.33, .66), 'gl'); R.box('pls', h[0] - .3, h[1] + .3, 0, .22, h[2] - .25, h[2], None, 'frltb'); R.box('pls', h[0] - .25, h[1] + .25, 0, .16, h[3], h[3] + .3, None, 'frltb')
        R.box('pls', 0, l, 0, .3, H(4.3), H(4.9), None, 'frltb'); R.box('pls', 0, l, 0, .25, H(17.6), H(18.1), None, 'frltb'); R.box('pls', 0, l, 0, .5, H(20.7), H(21.5), None, 'frltb'); R.box('pls', 0, l, 0, .5, YU + .5, YU + 1.2, None, 'frltb'); R.box('ro', 0, l, 0, .12, H(-.4), H(.28), None, 'ft')
        W_ = R.at(m0_); K0 = W_.c0
        for i in range(10): a, b = pi * i / 10, pi * (i + 1) / 10; q = lambda r_, t: W_.P(K0 + r_ * cos(t), .18, H(4.95) + r_ * sin(t)); quad('pls', q(.9, a), q(1.25, a), q(1.25, b), q(.9, b)); tri('pl', W_.P(K0, .1, H(4.95)), q(.9, a), q(.9, b))

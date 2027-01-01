# 단지 안 시설(build.py가 이어서 실행한다)
YG = lambda x, y: Y(gh(x, y))
def F_(px, py, ang=ANG): return Fr(px, py, ang)
def rows(P0, P1, side=1, occ=.55, skip=(), dep=24, w=11.8):   # 주차 줄: 선에서 side(진행 오른쪽 +)로 dep
    L = hypot(P1[0] - P0[0], P1[1] - P0[1]); d = ((P1[0] - P0[0]) / L, (P1[1] - P0[1]) / L); n = (-d[1] * side, d[0] * side); k = int(L // w)
    for i in range(k):
        a, b = i * w, (i + 1) * w; cx, cy = P0[0] + d[0] * (a + b) / 2, P0[1] + d[1] * (a + b) / 2; mx, my = cx + n[0] * dep / 2, cy + n[1] * dep / 2
        if any(abs(mx - s) < 24 for s in skip): continue
        q = [(P0[0] + d[0] * s + n[0] * t, P0[1] + d[1] * s + n[1] * t) for s, t in ((a, 0), (b, 0), (b, dep), (a, dep))]; h = [YG(*p) + .035 for p in q]; Q = [(X(p[0]), h[j], Z(p[1])) for j, p in enumerate(q)]; U = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if side > 0: Q, U = Q[::-1], U[::-1]
        quad('park', *Q, U)
        if R0.random() < occ: car(mx, my, atan2(n[1], n[0]) + (pi if R0.random() < .3 else 0))
CARC = ['#f1f2f2', '#f1f2f2', '#e6e7e8', '#25272a', '#1d1f22', '#8c9196', '#62676c', '#274a7e', '#a9adb0', '#7a2a2a']
def car(px, py, ang, col=None):                        # ang = 화면(y 아래) 진행 방향
    y = YG(px, py) + .03; f = Fr(px, py, -ang); c = col or R0.choice(CARC); L, W = 2.2, .9; t = R0.random(); hr = 1.45 if t < .6 else 1.72; van = t > .88
    pr = [(-L, .35), (L, .35), (L, .72), (L * .52, .92), (L * .22, hr), (-L * .62, hr), (-L * .9, .98), (-L, .9)] if not van else [(-L, .35), (L, .35), (L, .95), (L * .75, 1.1), (L * .5, 1.9), (-L * .96, 1.9), (-L, 1.0), (-L, .9)]
    gl = {3, 5} if not van else {3, 5}
    for i in range(len(pr)):
        p, q = pr[i], pr[(i + 1) % len(pr)]; w = W if i not in (3, 4, 5) else W * .93
        quad('paint', f(p[0], w, y + p[1]), f(p[0], -w, y + p[1]), f(q[0], -w, y + q[1]), f(q[0], w, y + q[1]), None, '#1f2a30' if i in gl else c)
    for s in (1, -1):
        for a, b, cc in (((0, 1, 2, 3, 6, 7), 0, c), ((3, 4, 5, 6), 0, '#2a363c')):
            z = [f(pr[i][0], s * W, y + pr[i][1]) for i in a]; [tri('paint', *(lambda T: T if s > 0 else T[::-1])([z[0], z[j], z[j + 1]]), ((0, 0),) * 3, cc) for j in range(1, len(z) - 1)]
        for x in (-L * .62, L * .62):
            P = [f(x + .33 * cos(t), s * (W + .02), y + .33 + .33 * sin(t)) for t in np.linspace(0, 2 * pi, 9)[:-1]]; [tri('paint', *(lambda T: T if s > 0 else T[::-1])([P[0], P[j], P[j + 1]]), ((0, 0),) * 3, '#17181a') for j in range(1, 7)]
ICO = None
def ico():
    global ICO
    if ICO is None:
        t = (1 + 5 ** .5) / 2; V = [np.array(v) / hypot(1, t) for v in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]
        Fc = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; m = {}
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in m: v = V[a] + V[b]; V.append(v / np.linalg.norm(v)); m[k] = len(V) - 1
            return m[k]
        T = [z for a, b, c in Fc for ab, bc, ca in [(mid(a, b), mid(b, c), mid(c, a))] for z in ((a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca))]; ICO = (np.array(V), T)
    return ICO
def blob(x, y, z, rx, ry, rz, col, low=False):          # 잎 덩어리(부드러운 음영)
    V, _ = ico(); T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]   # 나무 규칙: 잎 덩어리는 20면(.claude/CLAUDE.md)
    j = np.array([1 + R0.uniform(-.17, .17) for _ in V])[:, None]; P = V * j * (rx, ry, rz) + (x, y, z); c = np.array(lin(col)); s = G.setdefault('leaf', ([], [], [], [], [])); ix = {}; ou, ov = R0.random(), R0.random()
    for t in T:
        n = np.abs(np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])); ax = int(np.argmax(n))
        for i in t:                                    # 넓은 면이 보는 축으로 무늬를 입힌다(늘어짐 방지)
            if (i, ax) not in ix:
                v, p = V[i], P[i]; ix[i, ax] = len(s[0]); q = v / np.array((rx, ry, rz)); q /= np.linalg.norm(q); a, b = [(p[2], p[1]), (p[0], p[2]), (p[0], p[1])][ax]
                s[0].append(tuple(p)); s[1].append(tuple(q)); s[2].append((a / 2 + ou, b / 2 + ov)); s[3].append(tuple(c * (.66 + .5 * (v[1] * .5 + .5))))
            s[4].append(ix[i, ax])
GR = ['#7ea64a', '#6d9a43', '#8db352', '#5f8b3e', '#9cbb4e']
def tree(px, py, kind=None, s=1):
    x, z = X(px), Z(py); y = YG(px, py); k = kind or R0.choices(['round', 'ginkgo', 'pine', 'maple'], [5, 3, 3, .4])[0]; s *= R0.uniform(.85, 1.2)
    if k in ('round', 'maple'): h = 7 * s; cyl('paint', x, z, y - .2, y + h * .55, .2 * s, .12 * s, 5, '#6b5a49', False); c = '#a04a3a' if k == 'maple' else R0.choice(GR); blob(x, y + h * .68, z, 2.7 * s, 2.1 * s, 2.7 * s, c); blob(x + 1.2 * s * R0.choice([-1, 1]), y + h * .52, z + .9 * s * R0.choice([-1, 1]), 1.8 * s, 1.4 * s, 1.8 * s, c)
    elif k == 'ginkgo': h = 10.5 * s; cyl('paint', x, z, y - .2, y + h * .5, .19 * s, .12 * s, 5, '#6b5a49', False); c = R0.choice(['#a3bb4c', '#8fb04a', '#79a045']); blob(x, y + h * .42, z, 2.1 * s, 2.2 * s, 2.1 * s, c); blob(x, y + h * .74, z, 1.35 * s, 2.7 * s, 1.35 * s, c)
    else:
        h = 8.5 * s; cyl('paint', x, z, y - .2, y + h * .5, .18 * s, .12 * s, 5, '#7a5a44', False); c = R0.choice(['#4d7a45', '#456f45', '#5a8350'])
        for r, a, b in ((2.0, .28, .62), (1.55, .5, .82), (1.0, .72, 1.02)):
            n = 5; tw = R0.random(); P = [(x + r * s * R0.uniform(.8, 1.1) * cos(i * 2 * pi / n + tw), y + h * a, z - r * s * R0.uniform(.8, 1.1) * sin(i * 2 * pi / n + tw)) for i in range(n)]; [tri('leaf', P[i], P[(i + 1) % n], (x, y + h * b, z), ((0, 0), (r * .4, 0), (r * .2, r * .55)), c) for i in range(n)]; [tri('leaf', P[(i + 1) % n], P[i], (x, y + h * a + .1, z), ((0, 0), (1, 0), (.5, 1)), '#33502f') for i in range(n)]
def bush(px, py, r=.9, col=None): blob(X(px), YG(px, py) + r * .45, Z(py), r * 1.25, r * .8, r * 1.25, col or R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38']))
def hedge(P, h=.75, w=.8, col='#5b8439'):               # 울타리 나무: 낮고 긴 상자
    for a, b in zip(P, P[1:]):
        L = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / 16)); 
        for i in range(n):
            p, q = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in (i, i + 1)]; f = Fr(*p, -atan2(b[1] - a[1], b[0] - a[0])); l = L / n * K; y = min(YG(*p), YG(*q)); box3('leaf', f, 0, l, -w / 2, w / 2, y - .1, y + h + abs(YG(*p) - YG(*q)), col)
def lamp(px, py, two=False):
    x, z = X(px), Z(py); y = YG(px, py); cyl('paint', x, z, y, y + .9, .1, n=6, col='#9ba0a3', cap=False); cyl('paint', x, z, y + .9, y + 5, .06, n=5, col='#b3b7ba')
    for s in ((1, -1) if two else (1,)): e = (x + s * 1.0, y + 5.0, z); bar('paint', (x, y + 4.8, z), e, .05, '#b3b7ba'); cyl('paint', e[0], e[2], y + 4.92, y + 5.05, .42, .2, 7, '#55595c'); blob(e[0], y + 4.7, z, .28, .3, .28, '#f4f1e4')
def pavilion(px, py, r=2.6, roof='shingle', col='#6a4a36', n=6, deck=True):
    x, z = X(px), Z(py); y = YG(px, py); P = lambda i, q, h: (x + q * cos(i * 2 * pi / n), h, z - q * sin(i * 2 * pi / n))
    for i in range(n):
        p = P(i, r * .82, y); cyl('paint', p[0], p[2], y, y + 2.5, .13, n=5, col=col, cap=False); a, b = P(i, r * 1.25, y + 2.45), P(i + 1, r * 1.25, y + 2.45); tri(roof, a, b, (x, y + 3.7, z), ((0, 1), (1, 1), (.5, 0)), None); tri('paint', b, a, (x, y + 2.6, z), ((0, 0),) * 3, '#4d3a2e')
        if deck: quad('paint', P(i, r * .85, y), P(i + 1, r * .85, y), P(i + 1, r * .85, y + .42), P(i, r * .85, y + .42), None, '#7d5a3e'); tri('paint', P(i, r * .85, y + .42), P(i + 1, r * .85, y + .42), (x, y + .42, z), ((0, 0),) * 3, '#a5764c')
    cyl('paint', x, z, y + 3.6, y + 3.95, .16, .1, 6, '#5a4032')
def slide(px, py, ang=0, c1='#d8433a', c2='#2f55b0', c3='#f0c02e'):   # 복합 놀이대
    f = Fr(px, py, ang); y = YG(px, py)
    for cx, h, rc in ((0, 1.5, c1), (3.4, 1.2, '#2f8f7c')):
        for a in (-.8, .8):
            for b in (-.8, .8): p = f(cx + a, b, 0); cyl('paint', p[0], p[2], y, y + h + 2, .07, n=5, col=c2, cap=False)
        box3('paint', f, cx - .85, cx + .85, -.85, .85, y + h, y + h + .1, '#4c70c4', 'nsewtb'); T_ = f(cx, 0, y + h + 2.9); Q = [f(cx + a, b, y + h + 1.95) for a, b in ((-1.05, 1.05), (1.05, 1.05), (1.05, -1.05), (-1.05, -1.05))]; [tri('paint', Q[i], Q[(i + 1) % 4], T_, ((0, 0),) * 3, rc) for i in range(4)]; [tri('paint', Q[(i + 1) % 4], Q[i], T_, ((0, 0),) * 3, rc) for i in range(4)]
        for s in (1, -1): b = .86 * s; q = [f(cx - .75, b, y + h + .1), f(cx + .75, b, y + h + .1), f(cx + .75, b, y + h + .8), f(cx - .75, b, y + h + .8)]; quad('paint', *q, None, c3); quad('paint', *q[::-1], None, c3)
    box3('paint', f, .85, 2.55, -.5, .5, y + 1.3, y + 1.42, '#c8a02a', 'nsewtb')
    for b0, l, c, x0, h in ((-.35, 3.2, c1, -.9, 1.5), (-.35, 2.8, '#2f9a66', 4.25, 1.2)):
        s = -1 if x0 < 0 else 1; A_, B_ = [f(x0, b, y + h + .1) for b in (b0, b0 + .7)], [f(x0 + s * l, b, y + .2) for b in (b0, b0 + .7)]
        for q in ([A_[0], A_[1], B_[1], B_[0]], [B_[0], B_[1], A_[1], A_[0]]): quad('paint', *q, None, c)
        for j in (0, 1): u = (0, .28, 0); q = [A_[j], B_[j], tuple(np.add(B_[j], u)), tuple(np.add(A_[j], u))]; quad('paint', *q, None, c); quad('paint', *q[::-1], None, c)
def swing(px, py, ang=0):
    f = Fr(px, py, ang); y = YG(px, py)
    for a in (-1.8, 1.8): [bar('paint', f(a, b, y), f(a, 0, y + 2.3), .07, '#3a9a8b') for b in (-.8, .8)]
    bar('paint', f(-1.8, 0, y + 2.3), f(1.8, 0, y + 2.3), .08, '#c9ccce')
    for a in (-.8, .8): [bar('paint', f(a + d, 0, y + 2.3), f(a + d, 0, y + .5), .025, '#8a8f92') for d in (-.22, .22)]; box3('paint', f, a - .26, a + .26, -.13, .13, y + .45, y + .52, '#2c3d8f', 'nsewtb')
def gatebar(px, py, ang, l=3.2):
    f = Fr(px, py, ang); y = YG(px, py); box3('paint', f, -.2, .2, -.18, .18, y, y + 1.15, '#2a2c2f'); box3('paint', f, -.22, .22, -.2, .2, y + 1.15, y + 1.22, '#e3b32c')
    for i in range(6): bar('paint', f(.2 + i * l / 6, 0, y + .95), f(.2 + (i + 1) * l / 6, 0, y + .95), .09, '#f0f0ee' if i % 2 else '#d0402f')
def hump(px, py, ang, w, l=1.9): f = Fr(px, py, ang); y = lambda a, b: (lambda p: YG(p[0] / K + C[0], p[2] / K + C[1]))(f(a, b, 0)); quad('hump', *[f(a, b, y(a, b) + (.04 if e else .09)) for a, b, e in ((-l / 2, w / 2, 1), (0, w / 2, 0), (0, -w / 2, 0), (-l / 2, -w / 2, 1))][::1], [(0, .5), (0, 0), (w / 6, 0), (w / 6, .5)]); quad('hump', *[f(a, b, y(a, b) + (.04 if e else .09)) for a, b, e in ((0, w / 2, 0), (l / 2, w / 2, 1), (l / 2, -w / 2, 1), (0, -w / 2, 0))], [(0, 0), (0, .5), (w / 6, .5), (w / 6, 0)])
def garage(k):                                          # 지하주차장 입구
    p = RAMPS[k]; (e, d) = p.at(p.l[-1] - .3); ang = -atan2(d[1], d[0]); f = Fr(*e, ang); w = p.w * K / 2; y0, y1 = Y(p.p[-1][2]), Y(p.p[0][2]); L = p.l[-1] * K; top = Y(-34.5 if k in ('P1', 'P2') else B); h = min(2.5, top - y0 - 1)
    B_ = lambda b, y, a=-.05: f(a, b, y); quad('paint', B_(-w + .12, y0), B_(w - .12, y0), B_(w - .12, y0 + h), B_(-w + .12, y0 + h), None, '#15181a'); quad('paint', B_(-w + .3, y0, -.12), B_(-w + .3 + .3, y0, -.12), B_(-w + .3 + .3, y0 + h, -.12), B_(-w + .3, y0 + h, -.12), None, '#3f78ae')
    a, b = B_(-w, 0), B_(w, 0); sign(k, (a[0], a[2]), (b[0], b[2]), y0 + h, min(top, y0 + h + 1.25), .12)
    for s in (-1, 1):
        b0, b1 = sorted((s * w, s * (w + .3))); 
        for i in range(4):
            a0, a1 = -L + i * L / 4, -L + (i + 1) * L / 4; ya = lambda a: y1 + (y0 - y1) * (a + L) / L; bi = s * (w - .25); q = [f(a0, bi, ya(a0) + .2), f(a1, bi, ya(a1) + .2)]; z = [f(a0, bi, ya(a0)), f(a1, bi, ya(a1))]; r = [f(a0, s * w, ya(a0) + .2), f(a1, s * w, ya(a1) + .2)]
            u = ((i * .6, 1), (i * .6 + .6, 1), (i * .6 + .6, 0), (i * .6, 0)); (quad('warn', z[0], z[1], q[1], q[0], u), quad('warn', q[0], q[1], r[1], r[0], u)) if s < 0 else (quad('warn', z[1], z[0], q[0], q[1], u), quad('warn', q[1], q[0], r[0], r[1], u))
            if k != 'P5' or i < 3: x = f(a0 + .1, s * (w + .15), 0); cyl('paint', x[0], x[2], y1, y1 + 1.05, .08, n=6, col='#5b5f62'); cyl('paint', x[0], x[2], y1 + .62, y1 + .8, .09, n=6, col='#e8b92c', cap=False)
        for hh in (.45, .9): bar('paint', f(-L, s * (w + .15), y1 + hh), f(-L * .1, s * (w + .15), y1 + hh), .06, '#6b6f72')
    q = [f(a, b, (y1 + (y0 - y1) * (a + L) / L) + .04) for a, b in ((-L, .07), (0, .07), (0, -.07), (-L, -.07))]; quad('paint', *q, None, '#dcae2f')
    if k == 'P5':                                       # 청록 아치 지붕
        W2, n = w + 1.6, 8; A0, A1 = -L - 1.2, 1.2; C_ = lambda t, a: f(a, -W2 * cos(t), y1 + 2.9 + 1.15 * sin(t))
        for i in range(n): t0, t1 = i * pi / n, (i + 1) * pi / n; q = [C_(t0, A1), C_(t0, A0), C_(t1, A0), C_(t1, A1)]; quad('canopyg', *q, None, '#6fc2b4')
        for a in np.linspace(A0, A1, 6): [bar('paint', C_(i * pi / n, a), C_((i + 1) * pi / n, a), .07, '#a7aba6') for i in range(n)]
        for s in (-1, 1): [bar('paint', f(a, s * W2, y1 if a < -L * .5 else y1 - .2), f(a, s * W2, y1 + 2.9), .1, '#9a9e99') for a in (A0, 0)]
        a, b = f(A0, -1.7, 0), f(A0, 1.7, 0); sign('h23', (a[0], a[2]), (b[0], b[2]), y1 + 2.95, y1 + 3.4, .1)
    else:                                               # 초록 줄무늬 지붕 계단
        b0 = -(w + 2.4); W2 = 1.35; h0 = top + 2.0; n = 8
        for i in range(n):
            t0, t1 = i * pi / n, (i + 1) * pi / n; Cc = lambda t, a, yy: f(a, b0 - W2 * cos(t), yy + 1.0 * sin(t)); q = [Cc(t0, 4.2, h0), Cc(t0, -1.2, h0 - .5), Cc(t1, -1.2, h0 - .5), Cc(t1, 4.2, h0)]; u = [(5.4 / 2.4, i / 4), (0, i / 4), (0, i / 4 + .25), (5.4 / 2.4, i / 4 + .25)]; quad('canopy', *q, u); quad('canopy', *q[::-1], u[::-1])
        box3('conc', f, 0, 4.2, b0 - W2, b0 + W2, top - .2, top + .9, None, 'nsew'); [bar('paint', f(a, b0 + s * W2, top), f(a, b0 + s * W2, h0), .09, '#a7aba6') for a in (0, 4.1) for s in (-1, 1)]
def bikeshed(px, py, l=12, ang=ANG):
    f = Fr(px, py, ang); y = YG(px, py); [bar('paint', f(a, 1.1, y), f(a, 1.1, y + 2.3), .08, '#5d6466') for a in np.linspace(0, l, 5)]; P = [(1.25, 2.25), (.6, 2.65), (-.4, 2.6), (-1.2, 2.2)]
    for i in range(3): p, q = P[i], P[i + 1]; z = [f(0, p[0], y + p[1]), f(l, p[0], y + p[1]), f(l, q[0], y + q[1]), f(0, q[0], y + q[1])]; quad('canopyg', *z, None, '#3f9d86')
    for a in np.arange(.4, l - .3, .75):
        c = R0.choice(['#2b2d30', '#6c2f2f', '#2f4d7c', '#8a8e91', '#3b6b4a'])
        for b in (-.55, .5): O = [f(a, b + .3 * cos(t), y + .32 + .3 * sin(t)) for t in np.linspace(0, 2 * pi, 7)]; [bar('paint', O[i], O[i + 1], .035, '#1c1d1f') for i in range(6)]
        bar('paint', f(a, -.55, y + .32), f(a, .1, y + .75), .04, c); bar('paint', f(a, .1, y + .75), f(a, .5, y + .32), .04, c); bar('paint', f(a - .2, .45, y + .95), f(a + .2, .45, y + .95), .035, '#333')
def boothh(px, py, L=3.4, W=2.6): small(px, py, ANG, L, W, YG(px, py), 2.5, 'brick', rise=.9, eave=.5)
def wallalong(P, h, m='stone', w=.35, fence=None, fh=1.5, base=None):
    run = 0
    for a, b in zip(P, P[1:]):
        L = hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / 20))
        for i in range(n):
            p, q = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in (i, i + 1)]; y0, y1 = YG(*p), YG(*q); f = Fr(*p, -atan2(b[1] - a[1], b[0] - a[0])); l = L / n * K; g = lambda x, z, y: f(x, z, y)
            def pan(m, h0, h1, w):
                t = TX[m][1]; u = (run / t[0], (run + l) / t[0]); v = (0, -(h1 - h0) / t[1])
                quad(m, g(0, w / 2, y0 + h0), g(l, w / 2, y1 + h0), g(l, w / 2, y1 + h1), g(0, w / 2, y0 + h1), ((u[0], v[0]), (u[1], v[0]), (u[1], v[1]), (u[0], v[1]))); quad(m, g(l, -w / 2, y1 + h0), g(0, -w / 2, y0 + h0), g(0, -w / 2, y0 + h1), g(l, -w / 2, y1 + h1), ((-u[1], v[0]), (-u[0], v[0]), (-u[0], v[1]), (-u[1], v[1]))); quad(m, g(0, w / 2, y0 + h1), g(l, w / 2, y1 + h1), g(l, -w / 2, y1 + h1), g(0, -w / 2, y0 + h1))
            pan(m, -.6, h, w)
            if fence == 'wfence': z = [g(0, 0, y0 + h), g(l, 0, y1 + h), g(l, 0, y1 + h + fh), g(0, 0, y0 + h + fh)]; quad('wfence', *z, ((0, 1), (l / 3.4, 1), (l / 3.4, 0), (0, 0)))
            elif fence: pan(fence, h, h + fh, .22)
            run += l
# ════ 짓기 ════
ground(); print('바닥', sum(len(g[4]) for g in G.values()) // 3)
for k in BLD: slab(k)
f, yg, y0, top, V = ell(P109, L109, 15, '109'); w = 47 * K; solar_field(f, 1, 7.4, 1, 8, top); solar_field(f, 1, 7.4, 14, 26, top); solar_field(f, 7, 20.5, 32.6, 41, top)
for a, b in ((7.6, 9.5), (2.6, 33)): box3('paint', f, a - 2.4, a + 2.4, b - 2.6, b + 2.6, top, top + 5.2, '#c3b3a8', mt='conc')
arch_door(f, 0, 14, -1, yg, y0, 'e109a'); g9 = f.sub(1.5, 206 * K, 0); 
g = f.sub(0, 37, -pi / 2); box3('curb', g, -1.6, 1.6, 0, 2.4, yg - .3, y0); quad('paint', g(-1.2, .06, y0), g(1.2, .06, y0), g(1.2, .06, y0 + 2.3), g(-1.2, .06, y0 + 2.3), None, '#1f2a28')
for i in range(6): t0, t1 = i * pi / 6, (i + 1) * pi / 6; q = [g(-1.9 * cos(t), b, y0 + 2.45 + .7 * sin(t)) for t, b in ((t0, 0), (t0, 2.8), (t1, 2.8), (t1, 0))]; quad('canopyg', *q, None, '#6fb7a4')
a, b = g(-1.3, 2.75, 0), g(1.3, 2.75, 0); sign('e109b', (a[0], a[2]), (b[0], b[2]), y0 + 2.2, y0 + 2.75)
for i in range(5): box3('curb', g, -1.6, 1.6, 2.4 + i * .32, 2.72 + i * .32, yg - .3, y0 - (i + 1) * .15)
f, yg, y0, top, V = ell(P110, L110, 15, '110'); solar_field(f, 12, 30, 20.6, 26, top); solar_field(f, 37, 49, 20.6, 28, top)
for a, b, h in ((7.8, 18.5, 5), (35, 20.6, 6.4)): box3('paint', f, a - 2, a + 2, b - 2.6, b + 2.6, top, top + h, '#c3b3a8', mt='conc')
arch_door(f, 0, 24, -1, yg, y0, 'e110a'); p = f(-1.05, 28.6, 0); chimney(p[0], p[2], yg - .5, top + 13)
g = f.sub(33, 146 * K, 0); box3('paint', g, -2.1, 2.1, 0, 1.6, yg - .3, y0 + 3.4, '#c9cacd', 'nsewt'); quad('paint', g(-1.45, 1.63, y0), g(1.45, 1.63, y0), g(1.45, 1.63, y0 + 2.5), g(-1.45, 1.63, y0 + 2.5), None, '#2b3034'); a, b = g(-1.3, 1.62, 0), g(1.3, 1.62, 0); sign('e110b', (a[0], a[2]), (b[0], b[2]), y0 + 2.72, y0 + 3.32)
for i in range(5): box3('curb', g, -1.6, 1.6, 1.6 + i * .32, 1.92 + i * .32, yg - .3, y0 - i * .15)
print('동까지', sum(len(g[4]) for g in G.values()) // 3)
for k in RAMPS: garage(k)
for k, p in STAIRS.items():
    n = round(abs(p.p[-1][2] - p.p[0][2]) / S / .17); w = p.w * K / 2; L = p.l[-1]
    for i in range(n): (q, d) = p.at((i + .5) * L / n); f = Fr(*q, -atan2(d[1], d[0])); l = L / n * K / 2; y = Y(p.p[0][2] + (p.p[-1][2] - p.p[0][2]) * (i + 1) / n); box3('curb', f, -l, l, -w, w, y - .45, y + .02, None, 'wt' if p.p[-1][2] > p.p[0][2] else 'et')
    for s in (-1, 1): P = [(lambda q: (X(q[0]), Y(p.h(*q)), Z(q[1])))(p.at(t * L, s * p.w * .47)[0]) for t in (.02, .5, .98)]; [bar('paint', tuple(np.add(P[i], (0, .95, 0))), tuple(np.add(P[i + 1], (0, .95, 0))), .06, '#a9adaf') for i in (0, 1)]; [bar('paint', q, tuple(np.add(q, (0, .95, 0))), .06, '#a9adaf') for q in P]
# 주차
A3 = [905, 1088]; rows(at(708, 729), at(1352, 729), 1, .6); rows(at(800, 782), at(884, 782), 1, .6); rows(at(733, 782), at(778, 782), 1, .6); rows(at(990, 782), at(1070, 782), 1, .5); rows(at(1112, 782), at(1362, 782), 1, .6)
rows(at(640, 1012), at(985, 1012), 1, .6, skip=(852, 846)); rows(at(1050, 1012), at(1376, 1012), 1, .6, skip=(1196, 1190))
for v in (1074, 1112): rows(at(736, v), at(996, v), 1, .5); rows(at(1074, v), at(1372, v), 1, .5)
rows(at(752, 1160), at(985, 1160), 1, .5); rows(at(1012, 1160), at(1370, 1160), 1, .5); rows(at(1038, 868), at(1226, 868), 1, .5, dep=21)
rows(at(1482, 913), at(1640, 913), 1, .6); rows(at(1494, 965), at(1640, 965), 1, .7)
rows((1771, 776), (1797, 892), -1, .6); rows((1886, 862), (1866, 768), -1, .6, dep=22)
for d in np.arange(120, 760, 34):                       # 남쪽 길 평행주차
    if R0.random() < .5: q, t = R['loop'].at(560 + d * .9, -8 if False else 9); car(*q, atan2(t[1], t[0]) + pi)
for d in np.arange(60, 800, 30):
    if R0.random() < .6: q, t = R['north'].at(d, -11); car(*q, atan2(t[1], t[0]) + pi)
# 부속 건물
for x, v in ((845 - 5, 794), (1385 - 330, 794)): pass
boothh(*at(790, 795)); boothh(*at(935, 795)); boothh(*at(1380, 1100)); boothh(*at(1028 - 8 - 12, 1128 - 25)); boothh(*at(1652, 928), 6, 3.6); boothh(*at(1480, 929), 4, 3)
small(1550, 512, ANG - .75, 13, 9, Y(-43.3), 5.6, 'brick', rise=2); q = Fr(1550, 512, ANG - .75); a, b = q(-2.4, 4.6, 0), q(2.4, 4.6, 0); sign('office', (a[0], a[2]), (b[0], b[2]), Y(-43.3) + 2.6, Y(-43.3) + 3.5)
small(1456, 1118, ANG, 17, 9.5, Y(-35.2), 6.2, 'brick', rise=2.6, eave=.7); q = Fr(1456, 1118, ANG); a, b = q(8.6, 3.8, 0), q(8.6, -3.8, 0); sign('academy', (a[0], a[2]), (b[0], b[2]), Y(-35.2) + 3.0, Y(-35.2) + 3.8)
small(1690, 1072, ANG, 14, 8, Y(-36.9), 3.0, 'brick', rise=1.3); q = Fr(1690, 1072, ANG); a, b = q(1.6, -4.1, 0), q(-1.6, -4.1, 0); sign('senior', (a[0], a[2]), (b[0], b[2]), Y(-36.9) + 2.3, Y(-36.9) + 2.9)
# 놀이터·광장
slide(1668 - 1000, 878 - 20, .4); pavilion(640, 838, 2.8, 'shingle', '#5b5f66'); swing(632, 880, 1.2)
slide(666, 1176, -1.2, '#d8433a', '#2f55b0', '#f0c02e'); pavilion(668, 1226, 2.7, 'shingle', '#4f3f38')
slide(1636, 600, .3, '#f0c02e', '#3a7fc0', '#e0563c'); swing(1600, 632, .25); pavilion(1580, 640, 2.4)
pavilion(1782, 1052, 2.9, 'shingle', '#7a4f33'); slide(1858, 1036, .2, '#7fae5a', '#8a9aa0', '#d9c36a'); x, z = X(1822), Z(1052); y = YG(1822, 1052); cyl('paint', x, z, y + .3, y + .42, 1.2, n=12, col='#2f6fb0'); [bar('paint', (x + .9 * cos(t), y + .4, z + .9 * sin(t)), (x, y + 1.2, z), .05, c) for t, c in zip(np.linspace(0, 5.2, 6), ['#d8433a', '#8a4fb0'] * 3)]
slide(1548, 1128, .2, '#c23f3a', '#6b4a36', '#e0b63c')
wallalong([(1512, 1090), (1580, 1072), (1590, 1108)], .5, 'curb', .25, 'wfence', 1.0); wallalong([(1420, 1106), (1424, 1160)], .3, 'curb', .25, 'wfence', 1.0)
for x, y, l in ((1500, 893, 14), (1590, 872, 14), (1520, 938, 9)): bikeshed(x, y, l)
for cx, cy in ((1600, 905), (1660, 872), (1560, 912)):
    f = Fr(cx, cy, ANG); y = YG(cx, cy); box3('curb', f, -3.6, 3.6, -1.7, 1.7, y - .1, y + .22); 
    for i in range(9): p = f(-3 + (i % 5) * 1.5 + (i // 5) * .7, -.8 + (i // 5) * 1.6, 0); blob(p[0], y + .45, p[2], .8, .5, .8, R0.choice(['#d9568e', '#e07aa8', '#cf4a4a', '#5f8a3c', '#6d9a43']))
for i in range(4): cx, cy = 1490 + i * 11, 925 - i * 2; f = Fr(cx, cy, .3); y = YG(cx, cy); [bar('paint', f(a, 0, y), f(a, 0, y + 1.6), .09, '#4d8f7a') for a in (-.5, .5)]; bar('paint', f(-.5, 0, y + 1.5), f(.5, 0, y + 1.5), .08, '#d9a23a')
f = Fr(1494, 990 - 118 + 0, ANG)
# 차단기·방지턱·길 글씨
(q, d) = R['gate'].at(205); an = -atan2(d[1], d[0]); f = Fr(*q, an); y = YG(*q); box3('curb', f, -2.5, 2.5, -.35, .35, y - .1, y + .16); gatebar(q[0] + 2, q[1], an + pi / 2, 3.3); gatebar(q[0] - 4, q[1] + 1, an - pi / 2, 3.3); boothh(q[0] - 14, q[1] - 32, 3, 2.4)
(q, d) = R['rear'].at(118); an = -atan2(d[1], d[0]); gatebar(*R['rear'].at(118, -13)[0], an - pi / 2, 4.6); (q, d) = R['exit'].at(62); an = -atan2(d[1], d[0]); gatebar(*R['exit'].at(62, -12)[0], an - pi / 2, 4.6)
for k, s in (('gate', 175), ('mid', 118), ('north', 60), ('north', 520), ('rear', 96), ('exit', 30), ('loop', 430)): (q, d) = R[k].at(s); hump(*q, -atan2(d[1], d[0]), (R[k].w - 6) * K)
for k, s, t, w, l in (('loop', 210, 'arrow', 1, 2.8), ('loop', 235, 'oneway', 2.4, 1.3), ('loop', 700, 'arrow', 1, 2.8), ('mid', 200, 'arrow', 1.1, 3), ('north', 110, 'slow', 2.4, 1.4), ('north', 460, 'slow', 2.4, 1.4)): (q, d) = R[k].at(s); decal(t, *q, atan2(d[1], d[0]) + (pi if k == 'north' else 0), w, l)
decal('fire', 1560, 822, -ANG + pi / 2, 9, 2.4); decal('fire', 1838, 830, 1.35 + pi / 2, 9, 2.4)
x, z = 1640, 1096; f = Fr(1648, 1118, -.4); y = YG(1648, 1118); box3('paint', f, -.8, .8, -.15, .15, y, y + 2.1, '#2d4a83'); a, b = f(-.75, .16, 0), f(.75, .16, 0); sign('board', (a[0], a[2]), (b[0], b[2]), y + .15, y + 2.05)
# 분리수거장
for x, v in ((1462 + 8, 975), (1100 - 30, 1120)): 
    q = at(x, v); f = Fr(*q, ANG); y = YG(*q)
    for i in range(3): box3('paint', f, i * 1.1, i * 1.1 + 1, -.5, .5, y, y + 1.4, ['#2f7a5c', '#2f7a5c', '#6f9fc0'][i])
# 담장·울타리
SB = [(1396, 1210), (1355, 1204), (1090, 1264), (930, 1315), (760, 1347), (640, 1380)]; wallalong(SB, 1.3, 'stone', .4, 'brickh', 1.7)
wallalong([(1700, 590), (1760, 645), (1838, 720), (1876, 774), (1889, 862), (1901, 947), (1918, 1033), (1840, 1081), (1797, 1105)], .3, 'curb', .3, 'brickh', 1.5)
# 놀이터 난간의 원판
for i in range(9): p = (629, 1160 + i * 11); y = Y(-37.4); a, b = (X(p[0]) - .1, Z(p[1])), (X(p[0]) - .1, Z(p[1]) + .55); sign('disc', a, b, y + .3, y + .85, .1)
for a, b in zip([(632, 1158 + i * 16) for i in range(7)], [(632, 1174 + i * 16) for i in range(6)]): ya = Y(-37.4); quad('fence', (X(a[0]), ya, Z(a[1])), (X(b[0]), ya, Z(b[1])), (X(b[0]), ya + 1.15, Z(b[1])), (X(a[0]), ya + 1.15, Z(a[1])), ((0, 1), (1, 1), (1, 0), (0, 0)))
# 나무: 풀밭에 고르게, 길·건물·출입구를 피해서
blds = [bpoly(c, L, W) for c, L, W, *_ in BLD.values()] + [lpoly(P109, L109), lpoly(P110, L110), Polygon([(596, 520), (890, 518), (890, 600), (596, 672)]), Polygon([(1190, 440), (1420, 350), (1480, 360), (1434, 450), (1226, 516), (1180, 500)]), bpoly((1412, 1105), 88, 50), bpoly((1652, 1064), 72, 44), Polygon([(1505, 470), (1560, 460), (1600, 530), (1540, 560)]), EM]
hard = unary_union([p.poly for p in RAMPS.values()] + [p.poly.buffer(6) for p in STAIRS.values()] + [b.buffer(11) for b in blds] + [p.poly.buffer(5) for p in R.values()])
ent = []
for k, (c, L, W, fl, h) in BLD.items():
    n = 4 if k in ('106', '107') else 3; s = -1 if k in ('101', '102', '108') else 1
    for i in range(n): a = L * (2 * i + 1) / n / 2; b = W + 16 if s > 0 else -16; q = (c[0] + cos(ANG) * a + sin(ANG) * b, c[1] - sin(ANG) * a + cos(ANG) * b); ent.append(Point(q).buffer(24))
ent = unary_union(ent + [Point(1690, 830).buffer(20), Point(1742, 965).buffer(18), Point(1425, 745).buffer(14), Point(1600, 745).buffer(16)]); bad = prepared.prep(hard.union(ent)); T = []; tries = 0
while tries < 9000 and len(T) < 250:
    tries += 1; x, y = R0.uniform(560, 1925), R0.uniform(400, 1395)
    if any((x - a) ** 2 + (y - b) ** 2 < 25 ** 2 for a, b in T) or bad.contains(Point(x, y)): continue
    n, m = matat(x, y)
    if m not in ('grass', 'lawn') or (n == 'free' and x < 1200 and y < 690 - (x - 590) * .23 - 20 and R0.random() < .3): continue
    if SITE.exterior.distance(Point(x, y)) < 7: continue
    T.append((x, y)); near = min(b.distance(Point(x, y)) for b in blds); tree(x, y, R0.choice(['round', 'ginkgo', 'pine', 'round', 'maple', 'pine', 'ginkgo']) if near < 16 else None, .72 if near < 16 else 1)
nb = 0
for _ in range(9000):
    x, y = R0.uniform(560, 1925), R0.uniform(400, 1395); p = Point(x, y)
    if nb > 330 or bad.contains(p): continue
    n, m = matat(x, y)
    if m == 'grass' and SITE.exterior.distance(p) > 5 and (n == 'bank' or min(b.distance(p) for b in blds) < 26 or R0.random() < .12): bush(x, y, R0.uniform(.6, 1.05)); nb += 1
for v, x0, x1 in ((820, 740, 890), (820, 1000, 1060), (820, 1115, 1370), (1000, 1050, 1385), (999, 625, 980)): hedge([at(x0, v), at(x1, v)], .7, .9)
for q, two in ((at(760, 822), 0), (at(1040, 822), 0), (at(1250, 822), 0), (at(830 - 60, 1070.5), 1), (at(1140, 1070.5), 1), (at(980, 1136), 0), (at(1300, 1136), 0), (at(1240, 700), 0), (at(880, 700), 0), ((1016, 650), 0), ((1474, 880), 0), ((1640, 925), 0), ((1716, 850), 0), ((1420, 1085), 0), ((1750, 1040), 0), ((1500, 625), 0), ((1650, 625), 0), ((1850, 700), 0), ((1845, 950), 0), ((632, 1140), 0), ((632, 1245), 0), ((700, 1385 - 35), 0), ((1000, 1300 - 34), 0), ((1300, 1230 - 34), 0)): lamp(*q, two)
# ════ 저장 ════
def save(path, root='CheonggyeByucksan'):
    J = dict(asset=dict(version='2.0', generator='make_cheonggye'), extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp'], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=root, children=[])], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[], buffers=[]); B = bytearray(); by = {}
    def view(b, tg=None): 
        while len(B) % 4: B.append(0)
        v = dict(buffer=0, byteOffset=len(B), byteLength=len(b)); tg and v.update(target=tg); B.extend(b); J['bufferViews'].append(v); return len(J['bufferViews']) - 1
    def acc(a, t, ct, tg): a = np.ascontiguousarray(a); v = view(a.tobytes(), tg); d = dict(bufferView=v, componentType=ct, count=len(a), type=t); t == 'VEC3' and d.update(min=a.min(0).tolist(), max=a.max(0).tolist()); J['accessors'].append(d); return len(J['accessors']) - 1
    for m, s in G.items():
        gl = m in ('n_navy', 'n_dark', 's_balc'); M = dict(name=m, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.85 if not gl else .6)); at_ = {}
        if m in TX: J['images'].append(dict(bufferView=view(TX[m][0]), mimeType='image/webp', name=m)); J['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); M['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(J['textures']) - 1)
        if m.startswith(('sign', 'shopsign')): M.update(alphaMode='BLEND')
        elif m in MASK: M.update(alphaMode='MASK', alphaCutoff=.45, doubleSided=True)
        if m == 'canopyg': M.update(doubleSided=True); M['pbrMetallicRoughness']['roughnessFactor'] = .4
        J['materials'].append(M); P = np.array(s[0], np.float32); at_ = dict(POSITION=acc(P, 'VEC3', 5126, 34962), NORMAL=acc(np.array(s[1], np.float32), 'VEC3', 5126, 34962))
        if m in TX: at_['TEXCOORD_0'] = acc(np.array(s[2], np.float32), 'VEC2', 5126, 34962)
        if m in ('paint', 'leaf', 'canopyg'): at_['COLOR_0'] = acc(np.array(s[3], np.float32), 'VEC3', 5126, 34962)
        i = acc(np.array(s[4], np.uint32), 'SCALAR', 5125, 34963); by[m] = len(s[4]) // 3; J['meshes'].append(dict(name=m, primitives=[dict(attributes=at_, indices=i, material=len(J['materials']) - 1)])); J['nodes'].append(dict(name=m, mesh=len(J['meshes']) - 1)); J['nodes'][0]['children'].append(len(J['nodes']) - 1)
    while len(B) % 4: B.append(0)
    J['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(J, ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B)); print(path, len(B) // 1024, 'KB 삼각형', sum(by.values()), '나무', len(T), sorted(by.items(), key=lambda t: -t[1])[:12])

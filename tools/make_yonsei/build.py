# 연세대 신촌캠퍼스 모델: python3 build.py 출력폴더 [묶음…]   묶음: land trees quad west lib east dorm hosp signs
import sys, time
from mk import *
O_ = sys.argv[1] if len(sys.argv) > 1 else '/tmp/yonsei'; only = sys.argv[2:]; os.makedirs(O_, exist_ok=True)
M = Mesh(); SQ = []; PYL = []
OB = lambda p, h=0.: (p[0], float(hm(p[0], p[1])[0]) + h, p[1])
# ── 겉모습 ──
K = {
 'gran': dict(m='dwg', bay=3.3, win=('w2', 1.9, 1.8, .9), base=('dwr', 1)), 'wht': dict(m='wht', bay=3.2, win=('w2', 2.1, 1.7, .95)), 'byk': dict(m='white', bay=3, win=('rib', 0, 1.75, .95), glass='band', rec=.35),
 'gbrn': dict(m='brnb', bay=3.2, win=('w2', 1.9, 2., .9), base=('dwg', 1)), 'cwl': dict(m='wht', bay=4.4, win=('cw', 3.7, 2.8, .4), rec=.18), 'sci': dict(m='greyp', bay=3.1, win=('w1', 1.25, 1.75, 1.), rec=.35), 'scg': dict(m='stgy', bay=3.6, win=('w2', 2.4, 2.1, .9), rec=.3),
 'bkb2': dict(m='brnb', bay=3.3, win=('w2', 1.8, 1.6, .95)), 'eng': dict(m='beige', bay=3, win=('rib', 0, 1.7, .95), glass='band', rec=.28), 'eng2': dict(m='beige', bay=3.3, win=('w3', 2.6, 1.8, .9)), 'tile': dict(m='bkt', bay=3.3, win=('w2', 1.9, 1.7, .9)),
 'sng': dict(m='orng', bay=3.4, win=('w2', 1.8, 1.7, .95), frame=None, sill='#efece6'), 'krl': dict(m='redb', bay=3.1, win=('w3', 2.5, 1.6, .9), bands=[('f', .95, .05, '#ece9e2')]), 'smc': dict(m='orng', bay=3.2, win=('w2', 2., 1.9, .9), base=('lime', 2)), 'dor': dict(m='yelb', bay=2.9, win=('w2', 1.7, 1.6, .9)),
 'hos': dict(m='lime', bay=4, win=('rib', 0, 1.9, .9), glass='band'), 'hosg': dict(m='greyp', bay=3.9, win=('cw', 3.1, 2.6, .6), rec=.12), 'hosr': dict(m='redb', bay=4, win=('cw', 3, 2.6, .6), rec=.15), 'hosb': dict(m='beige', bay=3.7, win=('w3', 2.9, 1.9, .9)),
 'rubs': dict(m='rub', bay=3.5, win=('w3', 2.3, 1.95, .85), rec=.28, frame='gran', rc='#a39b8c'), 'ivy': dict(m='ivy', bay=3.5, win=('w3', 2.3, 1.95, .85), rec=.28, frame='gran', rc='#a39b8c'), 'dwg': dict(m='dwg', bay=3.3, win=('w2', 1.7, 1.9, .9), base=('dwr', .55), rec=.3, sill='#d9d5cc'),
}
K['rub'] = K['rubs']; K['bkd'] = dict(m='brnb', bay=3., win=('wh', 1.3, 1.6, .8), rec=.15)
def block(name, no, parts, kind, fh, seed=0, top=None, sign=True):
    st = K[kind]; Qs = [(LQ(p), f) for p, f in parts]; lv = [foot(Q) for Q, f in Qs]; y0 = float(np.median([l[0] for l in lv])); best = None
    for i, (Q, f) in enumerate(Qs):
        H_ = f * fh + .9; lo = min(float(hm(*(np.array(a) + (np.array(b) - a) * t))[0]) for a, b in ringq(Q) for t in (0, .5)); fd = max(.6, y0 - lo + .8); others = [q for j, (q, g) in enumerate(Qs) if j != i and (g > f or (g == f))]
        for a, b in sub(Q, others):
            F = Fr(M, a, b, y0); face(F, H_, f, fh, st, fd, seed=seed * 31 + i)
            mid = (np.array(a) + b) / 2; c = np.array(PX(mid[0] * S + OX, mid[1] * S + OZ)); drop = abs(float(hm(*mid)[0]) - y0); sc = F.L - drop * 12 - 25 * any(Polygon(q).buffer(2).contains(Point(mid + F.n * 3)) for q, g in Qs)
            if F.L > 7 and (best is None or sc > best[0]): best = (sc, F)
        topflat(M, Q, y0 + H_, seed=seed * 7 + i, eq=kind != 'dor' or i % 2 == 0)
    if best:
        F = best[1]; door(F, F.L / 2, 3.2, 2.9)
        if sign and no: PYL.append((name, no, F.p(F.L / 2 + 4.2, 0, 2.6), F.u, F.n))
    return y0
def old(name, no, wings, kind, seed=0):
    st = dict(K[kind]); fh = 3.9; Qs = [LQ(w[0]) for w in wings]; y0 = float(np.median([foot(Q)[0] for Q in Qs])); rw = {'rub': 'rub', 'ivy': 'ivy', 'dwg': 'dwg', 'bkd': 'brnb'}[kind]; best = None
    for i, (Q, (_, f, rf)) in enumerate(zip(Qs, wings)):
        H_ = f * fh + (.35 if rf not in 'tf' else 1.1); lo = min(float(hm(*a)[0]) for a, b in ringq(Q)); fd = max(.6, y0 - lo + .8); pri = {'g': 0, 'f': 1, 'G': 2, 't': 3}; others = [Qs[j] for j in range(len(Qs)) if j != i and (pri[wings[j][2]], wings[j][1]) > (pri[rf], f) and wings[j][1] >= f]; E_ = sub(Q, others)
        for a, b in E_:
            F = Fr(M, a, b, y0); face(F, H_, f, fh, st, fd, seed=seed * 31 + i)
            if kind != 'bkd' and F.L > 3: F.box('gran', 0, F.L, .35, .62, 0, .12, None, 'flrtb'); rf in 'gG' and F.box('gran', 0, F.L, H_ - .5, H_ - .12, 0, .16, None, 'flrtb')
            if F.L > 4 and F.n[1] > .5: sc = F.L * .1 + (40 if rf == 't' else 0); best = (sc, F) if best is None or sc > best[0] else best
        w = min(np.hypot(*(np.array(Q[(k + 1) % 4]) - Q[k])) for k in range(4))
        if rf in 'gG': gableroof(M, Q, y0 + H_, w * (.44 if rf == 'g' else .56), 'slt' if kind != 'dwg' else 'dwro', rw, copen='gran' if kind != 'bkd' else None, dormer=0 if rf == 'G' or kind == 'bkd' else max(1, int(len(E_) and max(np.hypot(*(np.array(b) - a)) for a, b in ringq(Q)) / 11)))
        elif rf == 't':
            topflat(M, Q, y0 + H_, eq=False); merlon(M, Q, y0 + H_ - .1)
            for a, b in ringq(Q): M.bar('rub' if kind == 'ivy' else 'dwg', (a[0], y0 - fd, a[1]), (a[0], y0 + H_ + 1.7, a[1]), .68, None, 8); M.cone5((a[0], y0 + H_ + 1.65, a[1]), .8, .55, '#a59d8e', m='paint')
        else: topflat(M, Q, y0 + H_, 'slt', seed=seed)
    F = best[1]; u = F.L / 2
    if kind != 'bkd':                                     # 뾰족 아치 현관
        F.box('gran', u - 2.5, u + 2.5, -1.2, 3.5, 0, 1.3, None, 'flrt'); F.box('glsd', u - 1.45, u + 1.45, 0, 2.3, 1.3, 1.34, None, 'f'); n = 8; A_ = [(-1.45 + 2.9 * i / n, 2.3 + .75 * sin(pi * i / n)) for i in range(n + 1)]
        for (a, h), (b, h2) in zip(A_, A_[1:]): M.tri('glsd', [F.p(u, 2.3, 1.34), F.p(u + a, h, 1.34), F.p(u + b, h2, 1.34)][::-1] if 0 else [F.p(u, 2.3, 1.34), F.p(u + b, h2, 1.34), F.p(u + a, h, 1.34)])
        F.box('paint', u - .05, u + .05, 0, 3, 1.34, 1.4, '#3c3026', 'flr'); merlon(M, [F.p(u - 2.5, 0, 1.3)[::2], F.p(u + 2.5, 0, 1.3)[::2], F.p(u + 2.5, 0, 0)[::2], F.p(u - 2.5, 0, 0)[::2]], y0 + 3.5, w=.5, h=.5, t=.2); stairs(F, u, 4.6, 1.3)
    else: door(F, u, 1.8, 2.3, canopy=False)
    if no: PYL.append((name, no, F.p(u + 5, 0, 4.5), F.u, F.n))
    return y0
def stairs(F, u, w, d0, rise=None, tread=.34, step=.16, m='gran'):      # 현관에서 땅까지
    p = F.p(u, 0, d0 + 2); g = float(hm(p[0], p[2])[0]) - F.y; n = min(30, max(1, int(ceil(-g / step)))) if rise is None else rise
    for i in range(n): F.box(m, u - w / 2, u + w / 2, -step * (i + 1) - 1.2, -step * i, d0 + tread * i, d0 + tread * (i + 1), None, 'flrt')
def flight(p0, p1, w, m='gran', rail=True):               # 비탈 돌계단: 아래 p0 → 위 p1 (px)
    a, b = np.array(L(*p0)), np.array(L(*p1)); d = b - a; ln = np.hypot(*d); u = d / ln; v = np.array((-u[1], u[0])); ya, yb = [float(hm(*q)[0]) for q in (a, b)]; n = max(2, int(abs(yb - ya) / .15)); 
    for i in range(n):
        y = ya + (yb - ya) * (i + 1) / n; c0, c1 = a + u * ln * i / n, a + u * ln * (i + 1) / n; q = [c0 + v * w / 2, c0 - v * w / 2, c1 - v * w / 2, c1 + v * w / 2]; T = lambda p, h: (p[0], h, p[1]); y += .1
        flat(M, m, [tuple(t) for t in q], y); M.quad(m, T(q[1], y - .6), T(q[0], y - .6), T(q[0], y), T(q[1], y)); M.quad(m, T(q[0], y - .6), T(q[1], y - .6), T(q[1], y), T(q[0], y))
    if rail:
        for s in (-1, 1): c = v * s * (w / 2 + .3); P = [a + c, b + c]; M.box('dwr', tuple(a + c), u, .45, .45, ya - .6, ya + 1.3); M.box('dwr', tuple(b + c), u, .45, .45, yb - .6, yb + 1.3); q = [(P[0] - v * .25, ya), (P[1] - v * .25, yb), (P[1] + v * .25, yb), (P[0] + v * .25, ya)]; M.quad('gran', *[(t[0][0], t[1] + .75, t[0][1]) for t in q[::-1]]); [M.quad('dwr', (i[0][0], i[1] - .8, i[0][1]), (j[0][0], j[1] - .8, j[0][1]), (j[0][0], j[1] + .75, j[0][1]), (i[0][0], i[1] + .75, i[0][1])) for i, j in ((q[1], q[0]), (q[3], q[2]))]
MAT['dwr'] = (*MAT['dwr'][:5], 1); MAT['gran'] = (*MAT['gran'][:5], 1)
# ── 바닥 ──
GATEP = Polygon([(1122, 2480), (1155, 2428), (1186, 2470), (1216, 2552), (1096, 2552)])
def p_land():
    global M
    R = regions(); R = [(n, g, dh, m) for n, g, dh, m in R]; CUR = dict(pave='#c9c5bb', lawn='#b5b0a4', green='#8d8a72')
    left = SITE.difference(unary_union([g.buffer(.2, join_style=2) for n, g, dh, m in R] + [AMPH.buffer(1)])); R += [('gap', g.buffer(.8, join_style=2), .01, 'pav') for g in (left.geoms if hasattr(left, 'geoms') else [left]) if g.area > .02]; print('틈', sum(n == 'gap' for n, *_ in R))
    for n, g, dh, m in R:
        if n in ('bld', 'amph'): continue
        m = {'pave': 'pav'}.get(m, m)
        for g_ in geoms(g.buffer(.28, join_style=2), .05):
            for c in cells(g_, 22 if n != 'green' else 26):
                V, T = tris(c); X_ = np.array([L(*v) for v in V]); Y = hm(X_[:, 0], X_[:, 1]) + dh; P = np.stack([X_[:, 0], Y, X_[:, 1]], 1)[T]; nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; P[nn < 0] = P[nn < 0][:, ::-1]; Ps = P.reshape(-1, 3); N = np.zeros_like(Ps); e = .8; N[:, 0] = -(hm(Ps[:, 0] + e, Ps[:, 2]) - hm(Ps[:, 0] - e, Ps[:, 2])) / (2 * e); N[:, 2] = -(hm(Ps[:, 0], Ps[:, 2] + e) - hm(Ps[:, 0], Ps[:, 2] - e)) / (2 * e); N[:, 1] = 1; N /= np.linalg.norm(N, axis=1, keepdims=True); M.tri(m, Ps, N=N)
            if dh > .05:
                for ring_ in [g_.exterior, *g_.interiors]:
                    c = [np.array(L(*p)) for p in ring_.coords]
                    for a, b in zip(c, c[1:]):
                        if np.hypot(*(b - a)) < .05: continue
                        ya, yb = [float(hm(*q)[0]) + dh for q in (a, b)]; M.quad('paint', (b[0], yb - .28, b[1]), (a[0], ya - .28, a[1]), (a[0], ya, a[1]), (b[0], yb, b[1]), col=CUR.get(n, '#b0aca2')); 
    # 정문 바닥
    for c in cells(GATEP.intersection(SITE), 24): V, T = tris(c); X_ = np.array([L(*v) for v in V]); P = np.stack([X_[:, 0], hm(X_[:, 0], X_[:, 1]) + .14, X_[:, 1]], 1)[T]; nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; P[nn < 0] = P[nn < 0][:, ::-1]; M.tri('gatep', P.reshape(-1, 3))
    # 부지 가장자리 치마
    c = [np.array(L(*p)) for p in SITE.exterior.segmentize(20).coords]
    for a, b in zip(c, c[1:]): ya, yb = [float(hm(*q)[0]) for q in (a, b)]; M.quad('conc', (b[0], yb - 2.2, b[1]), (a[0], ya - 2.2, a[1]), (a[0], ya + .05, a[1]), (b[0], yb + .05, b[1])); M.quad('conc', (a[0], ya - 2.2, a[1]), (b[0], yb - 2.2, b[1]), (b[0], yb + .05, b[1]), (a[0], ya + .05, a[1]))
    amph(); stadium(); ball(); campus()
def arcpts(c, r, a0, a1, n): return [(c[0] + r * cos(t), c[1] + r * sin(t)) for t in np.linspace(a0, a1, n)]
def amph():                                               # 노천극장 돌계단 관람석
    c = (ACX, ACZ); cm_ = np.array(L(*c)); y0 = AMH / S
    def ang(r):                                           # 반지름 r(px)에서 관람석이 차지하는 각도
        t = np.linspace(-pi, pi, 721); P = [AMPH.buffer(.5).contains(Point(c[0] + r * cos(a), c[1] + r * sin(a))) for a in t]; k = np.nonzero(P)[0]; return (t[k[0]], t[k[-1]]) if len(k) else None
    for i in range(NS):
        r0, r1 = 56 + (158 - 56) * i / NS, 56 + (158 - 56) * (i + 1) / NS; a = ang((r0 + r1) / 2); h = y0 + RISE * (i + 1) / NS / S; n = 44
        if not a: continue
        A, B_ = [np.array([L(*p) for p in arcpts(c, r, a[0], a[1], n)]) for r in (r0, r1)]; aisle = [int(n * t) for t in (.14, .28, .42, .56, .7, .84)]
        for j in range(n - 1):
            m = 'gran' if j in aisle or i == 9 else 'seat'; T = lambda p, y: (p[0], y, p[1]); M.quad(m, T(A[j], h), T(A[j + 1], h), T(B_[j + 1], h), T(B_[j], h)); dh = RISE / NS / S; M.quad(m, T(A[j + 1], h - dh - .3), T(A[j], h - dh - .3), T(A[j], h), T(A[j + 1], h))
            if i == NS - 1: M.quad('dwr', T(B_[j + 1], y0 - 3), T(B_[j], y0 - 3), T(B_[j], h + .9), T(B_[j + 1], h + .9)); M.quad('dwr', T(B_[j], h), T(B_[j + 1], h), T(B_[j + 1], h + .9), T(B_[j], h + .9))
        for q, w in ((0, 0), (-1, 1)): a_, b_ = A[q], B_[q]; z = [T(a_, y0 - 1.5), T(b_, y0 - 1.5), T(b_, h), T(a_, h)]; M.quad('dwr', *z); M.quad('dwr', *z[::-1])
    flat(M, 'pav', [L(*p) for p in arcpts(c, 57, -pi, pi, 49)[:-1]], y0 + .12)
    Q = LQ(BL.LM['stage']); [Fr(M, a, b, y0).q('dwd' if 0 else 'conc', 0, np.hypot(*(np.array(b) - a)), -1.5, 1.2) for a, b in ringq(Q)]; flat(M, 'deck', Q, y0 + 1.2)      # 무대 + 막 지붕
    P = [np.array(q) for q in Q]; cen = np.mean(P, 0); T = lambda p, y: (p[0], y, p[1]); back, front = [P[0], P[4]], [P[1], P[2], P[3]]
    for i in range(6):
        t0, t1 = i / 6, (i + 1) / 6; b0, b1 = [back[0] + (back[1] - back[0]) * t for t in (t0, t1)]; f = lambda t: front[0] + (front[1] - front[0]) * t * 2 if t < .5 else front[1] + (front[2] - front[1]) * (t * 2 - 1); f0, f1 = f(t0), f(t1); bm, fm = (b0 + b1) / 2, (f0 + f1) / 2; w = '#e9ecee'
        for a, b, ya, yb in ((b0, bm, 9.5, 11.6), (bm, b1, 11.6, 9.5)):
            fa, fb = (f0, fm) if a is b0 else (fm, f1); q = [T(a, y0 + ya), T(b, y0 + yb), T(fb, y0 + yb + 2.2), T(fa, y0 + ya + 2.2)]; M.quad('white', *q, col=w); M.quad('white', *q[::-1], col='#cfd4d8')
        M.bar('metal', T(b0, y0 - 1), T(b0, y0 + 9.6), .16, '#c9ced2', 5); i % 2 == 0 and M.bar('metal', T(f0, y0 + 1.2), T(f0, y0 + 11.7), .14, '#c9ced2', 5)
def stadium():
    c = np.array(L(*STC)); a = radians(STA); u = np.array((cos(a), sin(a))); v = np.array((-u[1], u[0])); y = float(hm(*c)[0]) + .05; W = lambda s, t, h=0.: (c[0] + u[0] * s + v[0] * t, y + h, c[1] + u[1] * s + v[1] * t)
    def line(p, q, w=.12, col='#f2f4f0', h=.02):
        p, q = np.array(p, float), np.array(q, float); d = q - p; d /= np.hypot(*d); n = np.array((-d[1], d[0])) * w; Z = [W(*(p - n), h), W(*(q - n), h), W(*(q + n), h), W(*(p + n), h)]; up = np.cross(np.array(Z[1]) - Z[0], np.array(Z[2]) - Z[0])[1] > 0; M.quad('paint', *(Z if up else Z[::-1]), col=col)
    X_, Z_ = 50., 33.; B_ = [(-X_, -Z_), (X_, -Z_), (X_, Z_), (-X_, Z_)]; [line(p, q) for p, q in zip(B_, B_[1:] + B_[:1])]; line((0, -Z_), (0, Z_)); C = [(9.15 * cos(t), 9.15 * sin(t)) for t in np.linspace(0, 2 * pi, 33)]; [line(p, q) for p, q in zip(C, C[1:])]
    for s in (-1, 1):
        for d, w in ((16.5, 20.2), (5.5, 9.2)): q = [(s * X_, -w), (s * (X_ - d), -w), (s * (X_ - d), w), (s * X_, w)]; [line(p, r) for p, r in zip(q, q[1:])]
        for t in (-3.66, 3.66): M.bar('metal', W(s * X_, t), W(s * X_, t, 2.44), .07, '#f4f4f4', 6); M.bar('metal', W(s * (X_ + 1.8), t), W(s * X_, t, 2.44), .04, '#dddddd', 4)
        M.bar('metal', W(s * X_, -3.66, 2.44), W(s * X_, 3.66, 2.44), .07, '#f4f4f4', 6)
    sl = 185 * .375 / 2
    for k in range(5):                                    # 트랙 줄
        R = 210 * .375 / 2 + 1.4 + k * 1.95; line((-sl, -R), (sl, -R), .05); line((-sl, R), (sl, R), .05)
        for s, t0 in ((1, -pi / 2), (-1, pi / 2)): q = [(s * sl + R * cos(t), R * sin(t)) for t in np.linspace(t0, t0 + pi, 15)]; [line(p, r, .05) for p, r in zip(q, q[1:])]
    a_, b_ = np.array(L(348, 2132)), np.array(L(512, 1996)); F = Fr(M, b_, a_, float(hm(*((a_ + b_) / 2))[0])); F = F if F.n @ (c - a_) > 0 else Fr(M, a_, b_, F.y)
    for k in range(6): F.box('conc', 0, F.L, -1, .35 * (k + 1), -1.0 * k - .0, -1.0 * k + 1.0, None, 'flrt'); F.box('paint', .5, F.L - .5, .35 * (k + 1), .35 * (k + 1) + .09, -k + .1, -k + .5, ['#3d62a8', '#e9ebee'][k % 2], 'flrt')
    for i in range(9): w = F.L * (.25 + .5 * i / 8); M.bar('metal', F.p(w, 0, -5.4), F.p(w, 5, -5.4), .1, '#e5e7ea', 5)
    M.quad('blur', F.p(F.L * .24, 5.4, 1.2), F.p(F.L * .76, 5.4, 1.2), F.p(F.L * .76, 4.9, -5.6), F.p(F.L * .24, 4.9, -5.6)); M.quad('white', F.p(F.L * .24, 4.85, -5.6), F.p(F.L * .76, 4.85, -5.6), F.p(F.L * .76, 5.35, 1.2), F.p(F.L * .24, 5.35, 1.2), col='#dfe3e8')
def disc(p, r, m, h, col=None, n=20, z=0): c = np.array(L(*p)); flat(M, m, [(c[0] + r * cos(t), c[1] + r * sin(t)) for t in np.linspace(0, 2 * pi, n + 1)[:-1]], float(hm(*c)[0]) + h, True, col)
def ball():                                               # 야구장
    for p, r in (((518, 2160), 2.7), ((470, 2163), 2.2), ((565, 2167), 2.2), ((515, 2211), 2.2), ((520, 2113), 4)): disc(p, r, 'paint', .06, '#a35a3c')
    for a, b in (((518, 2160), 0),): c = L(*a); M.box('paint', c, (1, 0), .1, .3, float(hm(*c)[0]), float(hm(*c)[0]) + .1, '#ffffff')
    P = [(300, 2262), (480, 2398), (598, 2432), (650, 2238), (632, 2206), (520, 2096), (408, 2186)]
    for a, b in zip(P, P[1:]):
        a_, b_ = np.array(L(*a)), np.array(L(*b)); n = max(1, int(np.hypot(*(b_ - a_)) / 9))
        for i in range(n): p, q = a_ + (b_ - a_) * i / n, a_ + (b_ - a_) * (i + 1) / n; yp, yq = [float(hm(*t)[0]) for t in (p, q)]; ht = 7 if b[1] > 2235 else 4; M.bar('metal', (p[0], yp - .3, p[1]), (p[0], yp + ht, p[1]), .07, '#4b6a56', 4); w = np.hypot(*(q - p)); M.quad('net', (p[0], yp, p[1]), (q[0], yq, q[1]), (q[0], yq + ht, q[1]), (p[0], yp + ht, p[1]), uv=((0, ht * 1.2), (w * 1.2, ht * 1.2), (w * 1.2, 0), (0, 0)))
def lampp(mx, my, h=4.6):
    p = OB(L(mx, my)); q = (p[0], p[1] + h, p[2]); M.bar('metal', p, q, .07, '#7a4a38', 6); M.bar('metal', p, (p[0], p[1] + .6, p[2]), .14, '#7a4a38', 6); M.ico((q[0], q[1] + .2, q[2]), .24, '#fff4d8', 1, 1., 'lamp')
def figure(p, y, s=1., col='#4b5a50'):                    # 단순한 청동 입상
    x, z = p; B_ = M.bar; M.box('paint', p, (1, 0), .45 * s, .4 * s, y, y + .12, col); B_('paint', (x - .14 * s, y, z), (x - .12 * s, y + .9 * s, z), .13 * s, col, 6); B_('paint', (x + .14 * s, y, z), (x + .12 * s, y + .9 * s, z), .13 * s, col, 6); B_('paint', (x, y + .55 * s, z), (x, y + 1.5 * s, z), .29 * s, col, 8); B_('paint', (x - .32 * s, y + 1.45 * s, z), (x - .42 * s, y + .85 * s, z + .12 * s), .09 * s, col, 5); B_('paint', (x + .32 * s, y + 1.45 * s, z), (x + .55 * s, y + 1.3 * s, z + .35 * s), .09 * s, col, 5); M.ico((x, y + 1.74 * s, z), .17 * s, col, 1, 1.2, 'paint')
def hedge(a, b, w=.8, h=.9):
    a, b = np.array(L(*a)), np.array(L(*b)); n = max(1, int(np.hypot(*(b - a)) / 6))
    for i in range(n): p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; m = (p + q) / 2; y = float(hm(*m)[0]); M.box('hedge', tuple(m), q - p, np.hypot(*(q - p)) / 2 + .05, w / 2, y - .3, y + h)
def campus():                                             # 백양로 둘레 시설
    flight((1533, 1078), (1541, 1046), 9); flight((1420, 1302), (1452, 1311), 7) if 0 else None; flight((1520, 1322), (1556, 1331), 9); flight((742, 1470), (702, 1459), 24); flight((1640, 515), (1645, 500), 5) if 0 else None
    # 언더우드 동상과 정원 울타리
    c = L(1552, 908); y = float(hm(*c)[0]); disc((1552, 908), 5.2, 'gran', .22); disc((1552, 908), 3.4, 'gran', .5); M.bar('gran', (c[0], y, c[1]), (c[0], y + .5, c[1]), 3.4, None, 20); M.bar('gran', (c[0], y + .2, c[1]), (c[0], y + .24, c[1]), 5.2, None, 20); M.box('gran', c, (1, .24), 1., 1., y + .5, y + 2.9); M.box('gran', c, (1, .24), 1.2, 1.2, y + 2.8, y + 3.05); figure(c, y + 3.05, 1.5)
    for a, b in (((1478, 808), (1440, 985)), ((1680, 852), (1628, 1005)), ((1530, 815), (1510, 905)), ((1640, 842), (1612, 940)), ((1560, 545), (1712, 582)), ((1712, 590), (1690, 655)), ((1552, 560), (1540, 620)), ((1450, 1130), (1400, 1330)), ((1525, 1130), (1492, 1290))): hedge(a, b)
    # 독수리 기둥: 백양로 삼거리 둥근 마당
    c = L(1280, 1672); y = float(hm(*c)[0]); disc((1280, 1672), 9, 'gran', .16); disc((1280, 1672), 3, 'gran', .6); M.bar('gran', (c[0], y, c[1]), (c[0], y + .6, c[1]), 3, None, 16); M.bar('gran', (c[0], y + .5, c[1]), (c[0], y + 8, c[1]), .62, None, 10); M.ico((c[0], y + 8.7, c[1]), .75, '#3e4a46', 2, 1.25, 'paint'); M.ico((c[0], y + 9.75, c[1] + .22), .33, '#3e4a46', 3, 1., 'paint'); [M.tri('paint', [(c[0] + s * .3, y + 8.6, c[1]), (c[0] + s * 2.7, y + 10.6, c[1] - .5), (c[0] + s * 1.3, y + 8.3, c[1] - .2)][::k], col='#35403c') for s in (-1, 1) for k in (1, -1)]
    # 백양누리 둥근 채광 우물, 유리 지붕
    c = np.array(L(1218, 1900)); y = float(hm(*c)[0]); r0, r1 = 9.5, 14.5; P0, P1 = [[(c[0] + r * cos(t), c[1] + r * sin(t)) for t in np.linspace(0, 2 * pi, 33)] for r in (r0, r1)]; T = lambda p, h: (p[0], y + h, p[1])
    for i in range(32): M.quad('brnb', T(P1[i], .5), T(P1[i + 1], .5), T(P0[i + 1], .5), T(P0[i], .5)) if 0 else M.quad('redp', T(P0[i], .45), T(P0[i + 1], .45), T(P1[i + 1], .45), T(P1[i], .45)) if 0 else None
    flat(M, 'redp', P1[:-1], y + .42); flat(M, 'glsd', P0[:-1], y + .5); [(M.quad('gran', T(P1[i + 1], -.2), T(P1[i], -.2), T(P1[i], .42), T(P1[i + 1], .42)), M.quad('gls', T(P0[i + 1], .5), T(P0[i], .5), T(P0[i], 1.55), T(P0[i + 1], 1.55)), M.bar('metal', T(P0[i], 1.55), T(P0[i + 1], 1.55), .03, '#c5cacc', 4)) for i in range(32)]
    Q = LQ([(1316, 1427), (1368, 1440), (1352, 1483), (1305, 1472)]); y = max(float(hm(*q)[0]) for q in Q); [Fr(M, a, b, y).q('cwa', 0, np.hypot(*(np.array(b) - a)), -1, 1.5) for a, b in ringq(Q)]; flat(M, 'cwa', Q, y + 1.5)
    # 정문 기둥
    for i, (mx, my) in enumerate(((1098, 2546), (1130, 2547), (1186, 2547), (1222, 2546))): p = L(mx, my); y = float(hm(*p)[0]); M.box('dwr', p, (1, 0), 1., 1., y - .5, y + 3.3); M.box('gran', p, (1, 0), 1.2, 1.2, y + 3.3, y + 3.65); M.box('gran', p, (1, 0), .8, .8, y + 3.65, y + 3.9); M.ico((p[0], y + 4.25, p[1]), .4, '#fff4d8', 2, 1., 'lamp')
    # 백양로 가로등과 긴 의자
    for t in np.linspace(0, 1, 24):
        mx, my = 1180 + (1478 - 1180) * t, 2440 + (1150 - 2440) * t
        for s in (-26, 30):
            if not BLD.contains(Point(mx + s, my)): lampp(mx + s, my)
        p = OB(L(mx + 22, my + 20)); M.box('deck', (p[0], p[2]), (.25, -1), .9, .25, p[1] + .42, p[1] + .5); [M.box('metal', (p[0] + .25 * k, p[2] - k), (1, 0), .05, .2, p[1], p[1] + .42, '#55585a') for k in (-.6, .6)]
    for mx, my in ((1380, 700), (1385, 560), (1560, 660), (1700, 700), (1820, 800), (1760, 900), (1650, 1020), (1760, 1250), (1770, 1400), (1940, 520), (1985, 480), (2150, 480), (2300, 590), (2420, 690), (2440, 850), (2400, 1000), (2365, 1200), (2340, 1330), (850, 1530), (1000, 1620), (700, 1640), (680, 1760), (640, 1900), (600, 2100), (700, 2230), (1000, 2240), (330, 2200), (540, 2010), (2560, 700), (2640, 900), (2850, 760), (3050, 905), (900, 1420), (980, 1280), (1110, 1110), (1320, 920)): lampp(mx, my, 6)
# ── 나무 ──
GARD = unary_union([Polygon(p) for p in ([(1478, 800), (1685, 850), (1628, 1015), (1438, 995)], [(1552, 530), (1735, 575), (1700, 665), (1530, 630)], [(1610, 210), (1835, 268), (1790, 400), (1585, 345)], [(1300, 1420), (1400, 1445), (1330, 1640), (1220, 1610)])])
FOREST = unary_union([Polygon(p) for p in ([(440, 800), (900, 300), (1350, 30), (1600, 60), (1450, 300), (1180, 560), (1060, 800), (1060, 1080), (870, 1330), (560, 1290), (640, 1050), (470, 1200)], [(1790, 460), (1930, 40), (2400, 380), (3300, 820), (3290, 900), (2700, 720), (2420, 720), (2330, 1250), (2030, 1380), (1760, 1400), (1760, 1180), (2010, 1200), (2010, 820), (1790, 800)])])
def p_trees():
    T = json.load(open(HERE + '/trees.json')); rd = cut([g for n, g, d, m in regions() if n in ('road', 'track', 'field', 'turf', 'sand', 'amph')]); no = unary_union([BLD.buffer(7), rd.buffer(4), Point(1218, 1900).buffer(42), Point(BL.LM['dish']).buffer(34), Point(1552, 908).buffer(20), Point(1280, 1672).buffer(26), GATEP.buffer(5), Point(ACX, ACZ).buffer(172).intersection(box(1760, 800, 2010, 1210))]); shapely.prepare(no); ax = LineString([(1180, 2440), (1478, 1150)]); n = [0] * 5
    for i, (x, y, g, d) in enumerate(T):
        if no.contains(Point(x, y)): continue
        if GARD.contains(Point(x, y)): p = L(x, y); h_ = float(hm(*p)[0]); M.ico((p[0], h_ + .55, p[1]), 1.05 + .3 * (i % 3) / 2, GREEN[i % 5], i, .75); continue
        if not FOREST.contains(Point(x, y)) and i % 10 < 3: continue
        r = random.Random(i); da = ax.distance(Point(x, y)); k = 'g' if da < 95 and 1120 < y < 2500 else 'f' if d > 3 or r.random() < .035 else 'p' if r.random() < (.28 if g < 46 else .12) else 'm' if r.random() < .03 else 'b'; s = r.uniform(.85, 1.25) * (1.28 if da > 130 and (x < 1000 and y < 1300 or x > 1800 and y < 1400) else 1.); p = L(x, y); tree(M, p[0], float(hm(*p)[0]), p[1], k, s, i); n['bgpfm'.index(k)] += 1
    print('나무', dict(zip('활엽 은행 소나무 꽃단풍 메타'.split(), n)))
# ── 건물 묶음 ──
def p_quad():
    for i, b in enumerate(BL.OLD + BL.GRAN): old(b[0], b[1], b[2], b[3], i)
NW_ = {b[0]: b for b in BL.NEW}
def news(names, s0):
    for i, n in enumerate(names): b = NW_[n]; n in SPECIAL or block(b[0], b[1], b[2], b[3], b[4], s0 + i)
SPECIAL = {'중앙도서관', '학술정보관', '학생회관', 'IBS관'}
def curt(Q, y0, h, m, fd=1., cap='gran', bands=0, fh=4., top='roof', fin=None, eq=True):      # 유리벽 덩어리
    for a, b in ringq(Q):
        F = Fr(M, a, b, y0); F.q(m, 0, F.L, -fd, h); [F.box('paint', 0, F.L, k * fh - .25, k * fh + .25, 0, .12, '#dfe1e0', 'ftb') for k in range(1, int(h / fh) + 1)] if bands else None
        if fin: n = max(1, int(F.L / fin)); [F.box('paint', F.L * i / n - .12, F.L * i / n + .12, -fd, h, 0, .38, '#e6e7e5', 'flr') for i in range(n + 1)]
    topflat(M, Q, y0 + h + .9, top, pm=cap, eq=eq); [Fr(M, a, b, y0).box(cap, -.1, np.hypot(*(np.array(b) - a)) + .1, h - .1, h + .9, 0, .15, None, 'flrtb') for a, b in ringq(Q)]
def fdeep(Q, y0): return max(.6, y0 - min(float(hm(*(np.array(a) + (np.array(b) - a) * t))[0]) for a, b in ringq(Q) for t in (0, .5)) + .8)
def p_lib():
    news(['백양관', '광복관', '광복관 별관'], 40)
    # 중앙도서관: 흰 돌기둥 사이 어두운 벽, 기둥 위는 둥근 아치
    Q = LQ(NW_['중앙도서관'][2][0][0]); y0 = foot(Q)[0]; fd = fdeep(Q, y0); H_ = 23.5; best = None
    for a, b in ringq(Q):
        F = Fr(M, a, b, y0); n = max(3, round(F.L / 6.1)); w = F.L / n; F.q('stgy', 0, F.L, -fd, H_ - 3, -1.5); F.q('lime', 0, F.L, H_ - 1.6, H_); F.box('lime', 0, F.L, H_ - 3.4, H_ - 1.6, -1.5, 0, None, 'fb')
        for i in range(n):
            u = i * w; F.box('lime', u, u + .75, -fd, H_ - 1.6, -1.5, 0, None, 'flr'); F.box('lime', u + w - .75, u + w, -fd, H_ - 1.6, -1.5, 0, None, 'flr'); k = 8; A_ = [(u + .75 + (w - 1.5) * j / k, H_ - 4.6 + 1.2 * sin(pi * j / k)) for j in range(k + 1)]
            for (x0, ya), (x1, yb) in zip(A_, A_[1:]): P = F.p; M.quad('lime', P(x0, ya), P(x1, yb), P(x1, H_ - 3.3), P(x0, H_ - 3.3))
            for f in range(5):
                for j in (0, 1): c = u + w / 2 + (j - .5) * 2.1; F.glass('w2', c - .85, c + .85, 1 + f * 3.9, 3.2 + f * 3.9, -1.44, None, rr); F.box('louv', c - .9, c + .9, 3.3 + f * 3.9, 4.5 + f * 3.9, -1.5, -1.36, None, 'flrt')
        sc = F.L + 30 * (F.n[0] > .5); best = (sc, F) if best is None or sc > best[0] else best
    topflat(M, Q, y0 + H_, pm='lime'); C = LQ([(1158, 1452), (1197, 1462), (1172, 1584), (1128, 1572)]); [Fr(M, a, b, y0 + H_ - 1).q('white', 0, np.hypot(*(np.array(b) - a)), 0, 3.6) for a, b in ringq(C)]; flat(M, 'roof', C, y0 + H_ + 2.6); F = best[1]; door(F, F.L / 2, 7, 3.4); PYL.append(('중앙도서관', 301, F.p(F.L / 2 + 8, 0, 4), F.u, F.n)); SQ.append(('s_lib', F, F.L / 2, H_ - 1.45, 1.2, .06))
    # 학술정보관: 유리벽 + 흰 돌 세로살 + 흰 테
    W_ = NW_['학술정보관'][2]; Q = LQ(W_[0][0]); y0 = foot(Q)[0]; curt(Q, y0, 27, 'cwb', fdeep(Q, y0), 'wht', 1, 4.1, fin=5.2); Q2 = LQ(W_[1][0]); curt(Q2, y0, 31, 'cwd', fdeep(Q2, y0), 'wht', 1, 4.1, eq=False); ro = inset(cw(Q), -2.2); [Fr(M, a, b, y0 + 27.4).box('wht', 0, np.hypot(*(np.array(b) - a)), 0, 1., -2.6, 0, None, 'fktb') for a, b in zip(ro, list(ro[1:]) + [ro[0]])]
    F = max((Fr(M, a, b, y0) for a, b in ringq(Q)), key=lambda f: f.L + 40 * (f.n[0] > .5)); door(F, F.L * .45, 8, 3.6); PYL.append(('학술정보관', 302, F.p(F.L * .45 + 7, 0, 4), F.u, F.n)); SQ.append(('s_ysl', F, F.L * .45, 24.6, 1.5, .5))
def p_west():
    news(['위당관', '교육과학관', '외솔관', '과학관', '과학원', '첨단과학기술연구관', '삼성관', '스포츠과학관', '제2공학관', '제3공학관', '제4공학관', '제1공학관', '산학협동연구관', 'GS칼텍스산학협력관', '학군단'], 60)
    # 과학관 가운데 갈색 세로살 띠
    for p0, p1, y_ in (((700, 1380), (684, 1448), 0),):
        a, b = L(*p0), L(*p1); y0 = float(np.median([foot(LQ(p))[0] for p, f in NW_['과학관'][2]])); F = Fr(M, a, b, y0); F = F if F.n[0] > 0 else Fr(M, b, a, y0); [F.box('louv', .5, F.L - .5, 4.2 + k * 3.7, 5. + k * 3.7, 0, .3, None, 'flrtb') for k in range(4)]; door(F, F.L / 2, 7, 3.2)
    W_ = NW_['IBS관'][2]; P = Polygon(W_[0][0]); c = P.centroid; y0 = foot(LQ(W_[0][0]))[0]; Q = [L(*p) for p in P.buffer(-20).buffer(20, quad_segs=5).simplify(1).exterior.coords[:-1]]; curt(Q, y0, 33, 'cwd', fdeep(Q, y0), 'wht', 0, 4, fin=2.2); Q2 = LQ(W_[1][0]); curt(Q2, y0, 15, 'cwa', fdeep(Q2, y0), 'wht', 1, 4); PYL.append(('IBS관', 324, OB(L(665, 1795)), np.array((.9, .3)), np.array((.5, .8))))
    # 체육교육관(파란 지붕)·체육관(둥근 회색 지붕)
    for key, col, h, nm, no in (('pe', 'blur', 9, '체육교육관', 306), ('gym', 'gryr', 9.5, '체육관', 304)):
        Q = cw(LQ(BL.LM[key])); y0 = foot(Q)[0]; fd = fdeep(Q, y0); [face(Fr(M, a, b, y0), h, 2, 4.4, dict(m='beige', bay=5, win=('w3', 3.6, 1.8, 1.6)), fd) for a, b in ringq(Q)]
        if key == 'pe': gableroof(M, Q, y0 + h, 2.2, col, 'beige', over=.8)
        else:
            e = [np.hypot(*(Q[(i + 1) % 4] - Q[i])) for i in range(4)]; k = 0 if e[0] > e[1] else 1; A, B_, C_, D_ = [Q[(i + k) % 4] for i in range(4)]; n = 12; f = lambda t, a, d: (a[0] + (d[0] - a[0]) * t, y0 + h + 4.6 * sin(pi * t), a[1] + (d[1] - a[1]) * t)
            for i in range(n): t0, t1 = i / n, (i + 1) / n; M.quad(col, f(t0, A, D_), f(t0, B_, C_), f(t1, B_, C_), f(t1, A, D_)); [M.tri('beige', [((a[0] + d[0]) / 2, y0 + h, (a[1] + d[1]) / 2), f(t0, a, d), f(t1, a, d)][::s]) for a, d in ((A, D_), (B_, C_)) for s in (1, -1)]
        F = max((Fr(M, a, b, y0) for a, b in ringq(Q)), key=lambda q: q.L + 20 * (q.n[1] > .5)); door(F, F.L / 2, 4, 3); PYL.append((nm, no, F.p(F.L / 2 + 5, 0, 3), F.u, F.n))
    # 공학원: 베이지 돌벽, 모서리 초록 뾰족지붕 탑, 가운데 푸른 유리 지붕
    Q = cw(LQ(BL.LM['eng'])); y0 = foot(Q)[0]; fd = fdeep(Q, y0); st = dict(m='beige', bay=4.2, win=('w3', 3.1, 2, .9), base=('stgy', 1), bands=[('f', .35, .14, '#d9cfbd')]); best = None
    for a, b in ringq(Q): F = Fr(M, a, b, y0); face(F, 23.5, 6, 3.8, st, fd); best = F if best is None or F.n[0] * 2 + F.L * .001 > best.n[0] * 2 + best.L * .001 else best
    topflat(M, Q, y0 + 23.5, seed=3); R_ = cw(LQ(BL.LM['atr'])); [Fr(M, a, b, y0 + 22.5).q('wht', 0, np.hypot(*(b - a)), 0, 2.4) for a, b in ringq(R_)]; gableroof(M, R_, y0 + 24.9, 4, 'cwb', 'cwb', over=.2)
    for i, q in enumerate(Q):
        for dd in (0, 1):
            e = Q[(i + 1) % 4] - q; p = q + bld.unit(e) * (4.2 if dd == 0 else np.hypot(*e) / 2); dd and i % 2 and None
            if dd and np.hypot(*e) < 70: continue
            inn = bld.unit(np.mean(Q, 0) - p) * 1.4; c = p + inn; u = bld.unit(e); M.box('beige', tuple(c), u, 4.3, 4.3, y0 - fd, y0 + 26.2); V = [c + u * a * 4.6 + np.array((-u[1], u[0])) * b * 4.6 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [M.tri('copg', [(x[0], y0 + 26.2, x[1]), (w[0], y0 + 26.2, w[1]), (c[0], y0 + 31, c[1])][::s]) for x, w in zip(V, V[1:] + V[:1]) for s in (1, -1)]; g = [c + u * a * 4.33 + np.array((-u[1], u[0])) * b * 4.33 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; [[Fr(M, x, w, y0).glass('tall', 2.6, 6, 2 + k * 8, 9 + k * 8, .03, k % 3) for k in range(3)] for x, w in ringq(g)]
    F = best; door(F, F.L / 2, 9, 4); PYL.append(('공학원', 102, F.p(F.L / 2 + 10, 0, 4), F.u, F.n)); SQ.append(('s_eng', F, F.L / 2, 20.9, 1.7, .2))
def p_east():
    news(['음악관', '유진어린이집', '어린이생활지도연구원', '어린이생활지도연구원 별관', '김명선기념센터', '알렌관', '상남경영원', '새천년관', '총장공관', '영빈관', '대학사택', '평화학사', '주차장 건물', '관리동', '학생휴게실'], 90)
    # 학생회관: 청록 뾰족 아치 무늬 벽
    for j, (p, f) in enumerate(NW_['학생회관'][2]):
        Q = LQ(p); y0 = foot(LQ(NW_['학생회관'][2][1][0]))[0]; h = f * 4 + 1; fd = fdeep(Q, y0)
        for a, b in sub(Q, [LQ(q) for k, (q, g) in enumerate(NW_['학생회관'][2]) if k != j and g > f]):
            F = Fr(M, a, b, y0); n = max(1, round(F.L / 7)); F.q('conc', 0, F.L, -fd, 3.6); k = 4
            [F.q('stu', F.L * i / n, F.L * (i + 1) / n, 3.6 + v * (h - 5) / 2, 3.6 + (v + 1) * (h - 5) / 2, uv=((0, 1), (1, 1), (1, 0), (0, 0))) for i in range(n) for v in (0, 1)]; F.box('conc', 0, F.L, h - 1.4, h, 0, .25, None, 'flrtb'); F.box('conc', 0, F.L, 3.3, 3.75, 0, .6, None, 'flrtb'); [F.glass('shop', F.L * i / n + .5, F.L * (i + 1) / n - .5, .4, 3.1, .03, None, rr) for i in range(n)]
        topflat(M, Q, y0 + h, seed=j)
    Q = LQ(NW_['학생회관'][2][1][0]); F = max((Fr(M, a, b, y0) for a, b in ringq(Q)), key=lambda q: q.L - 60 * (q.n[0] > 0)); door(F, F.L * .5, 6, 3); PYL.append(('학생회관', 207, F.p(F.L * .5 + 6, 0, 4), F.u, F.n))
    # 대강당: 흰 돌 박공 정면(서쪽) + 갈색 지붕
    H4 = [cw(LQ(q)) for q in BL.LM['hall']]; y0 = foot(H4[0])[0]; st = dict(m='lime', bay=4.6, win=('strip', 1.5, 9.5, 3), rec=.4)
    for i, (Q, h, rs) in enumerate(zip(H4, (15.5, 9.5, 9.5, 11), (5.6, 2.2, 2.2, 1.6))):
        fd = fdeep(Q, y0)
        for a, b in sub(Q, [H4[0]] if i else []): F = Fr(M, a, b, y0); face(F, h, 1 if i == 0 else 2, 12.5 if i == 0 else 4.2, st if i == 0 else dict(m='lime', bay=3.6, win=('w2', 1.8, 2.2, 1.2)), fd)
        gableroof(M, Q, y0 + h, rs, 'brnr', 'lime', over=.4, copen='gran')
    F = min((Fr(M, a, b, y0) for a, b in ringq(H4[0])), key=lambda q: q.n[0]); [door(F, F.L * t, 3.2, 3.6, canopy=False) for t in (.38, .5, .62)]; F.box('gran', F.L * .3, F.L * .7, 4, 4.5, 0, 2.6, None, 'flrtb'); [F.box('gran', F.L * t - .3, F.L * t + .3, -1, 4, 2, 2.6, None, 'flr') for t in (.31, .44, .56, .69)]; PYL.append(('대강당', 211, F.p(F.L * .75, 0, 5), F.u, F.n)); SQ.append(('s_hall', F, F.L / 2, 13.2, 1.4, .1))
    # 경영관: 청록 유리 3층 위로 회색 돌 덩어리가 튀어나온다
    Z = [cw(LQ(q)) for q in BL.LM['biz']]; y0 = foot(Z[1])[0]; gl = dict(m='cwg', bay=99, win=('w2', 1, 1, 1)); sb = dict(m='stgy', bay=3.4, win=('w1', 1.3, 1.9, 1), rec=.3)
    for i, (Q, a0, a1) in enumerate(((Z[0], 0, 25), (Z[1], 0, 12), (Z[2], 0, 7.5), (Z[3], 0, 11))):
        fd = fdeep(Q, y0)
        for a, b in sub(Q, [Z[0]] if i in (1, 2) else []): F = Fr(M, a, b, y0); (face(F, a1, 6, 4, sb, fd) if i == 0 else F.q('cwg' if i < 3 else 'stgy', 0, F.L, -fd, a1)); i == 1 and [F.box('paint', 0, F.L, k * 4 - .3, k * 4 + .3, 0, .1, '#9fc4b6', 'ftb') for k in (1, 2)]
        topflat(M, Q, y0 + a1, 'turfg' if i == 1 else 'roof', eq=i == 0)
    T_ = inset(Z[1], -.0); U2 = cw(LQ([(1655, 1086), (1716, 1100), (1703, 1238), (1628, 1221)])); [face(Fr(M, a, b, y0 + 12), 12, 3, 3.9, sb, 0) for a, b in sub(U2, [Z[0]])]; flat(M, 'stgy', [tuple(q) for q in U2], y0 + 12.01, False); topflat(M, U2, y0 + 24, seed=8); F = min((Fr(M, a, b, y0) for a, b in ringq(Z[1])), key=lambda q: q.n[0]); door(F, F.L / 2, 6, 3.4, canopy=False); PYL.append(('경영관', 212, F.p(F.L / 2 + 6, 0, 4), F.u, F.n)); F2 = min((Fr(M, a, b, y0 + 12) for a, b in ringq(U2)), key=lambda q: q.n[0]); SQ.append(('s_biz', F2, F2.L * .12, 10.5, 1.1, .1))
    # 루스채플: 유리 상자 위 넓은 흰 지붕
    Q, Q2 = [cw(LQ(q)) for q in BL.LM['luce']]; y0 = foot(Q)[0]; I = inset(Q, 5.5); fd = fdeep(Q, y0); [Fr(M, a, b, y0).q('cwd', 0, np.hypot(*(b - a)), -fd, 6.2) for a, b in zip(I, I[1:] + I[:1])]; [(M.box('white', tuple(q), (1, .25), .45, .45, y0 - fd, y0 + 6.3)) for q in inset(Q, 1.6)]; bld.ring(M, Q, y0 + 6.2, y0 + 7.8, 'white'); flat(M, 'white', [tuple(q) for q in Q], y0 + 6.2, False, '#d6d6d0'); flat(M, 'roof', [tuple(q) for q in Q], y0 + 7.8); [face(Fr(M, a, b, y0), 5, 1, 4, K['wht'], fd) for a, b in ringq(Q2)]; topflat(M, Q2, y0 + 5, eq=False); F = max((Fr(M, a, b, y0) for a, b in zip(I, I[1:] + I[:1])), key=lambda f: f.n[1]); door(F, F.L / 2, 4, 3, canopy=False); PYL.append(('루스채플', 208, F.p(F.L / 2, 0, 9), F.u, F.n)); p = OB(L(1640, 1735)); M.bar('white', p, (p[0], p[1] + 11, p[2]), .14, '#efefec', 6); M.bar('white', (p[0] - 1.6, p[1] + 8.6, p[2]), (p[0] + 1.6, p[1] + 8.6, p[2]), .13, '#efefec', 6)
    # 100주년기념관: 흰 돌 원통 + 덩어리
    dc, dr = BL.LM['drum']; Q = [L(*p) for p in Point(dc).buffer(dr, quad_segs=10).exterior.coords[:-1]]; B2 = cw(LQ(BL.LM['cent'])); y0 = foot(Q)[0]; fd = max(fdeep(Q, y0), fdeep(B2, y0)); [Fr(M, a, b, y0).q('lime', 0, np.hypot(*(np.array(b) - a)), -fd, 15.5) for a, b in ringq(Q)]; topflat(M, Q, y0 + 16.3, eq=False, pm='lime'); [Fr(M, a, b, y0 + 15.5).q('lime', 0, np.hypot(*(np.array(b) - a)), 0, .8) for a, b in ringq(Q)]
    for a, b in sub(B2, [Q]): F = Fr(M, a, b, y0); F.wall('lime', 0, F.L, -fd, 13.4, [(1, F.L - 1, 0, 3.8)] if F.L > 12 else []); F.L > 12 and [F.glass('shop', 1 + (F.L - 2) * i / 4, 1 + (F.L - 2) * (i + 1) / 4, 0, 3.8, -.3, None, rr) for i in range(4)]; F.L > 12 and F.box('louv', 2, F.L - 2, 9.6, 11, 0, .1, None, 'flrtb')
    topflat(M, B2, y0 + 13.4, seed=5, pm='lime'); wl = cw(LQ([(1350, 2040), (1392, 1960), (1402, 1966), (1366, 2050)])); [Fr(M, a, b, y0).q('lime', 0, np.hypot(*(np.array(b) - a)), -fd, 11) for a, b in ringq(wl)]; flat(M, 'roof', [tuple(q) for q in wl], y0 + 11); F = min((Fr(M, a, b, y0) for a, b in ringq(wl)), key=lambda q: q.n[0]); door(F, F.L / 2, 6, 3.4); PYL.append(('백주년기념관', 201, F.p(F.L / 2 + 6, 0, 4), F.u, F.n)); SQ.append(('s_100', F, F.L / 2, 8.6, 1.3, .1))
    # 수경원 한옥 두 채(광혜원·정자각)
    for Q in BL.LM['hanok']:
        Q = cw(LQ(Q)); y0 = foot(Q)[0]; B_ = inset(Q, -.9); bld.ring(M, B_, y0 - 1.2, y0 + .5, 'gran'); flat(M, 'gran', [tuple(q) for q in B_], y0 + .5); w = inset(Q, .9); [(Fr(M, a, b, y0 + .5).q('paint', 0, np.hypot(*(b - a)), 0, 2.7, 0, '#efe8d8'), [Fr(M, a, b, y0 + .5).box('paint', t - .11, t + .11, 0, 2.9, 0, .12, '#6e4630', 'flr') for t in np.linspace(.11, np.hypot(*(b - a)) - .11, max(3, int(np.hypot(*(b - a)) / 2.4)))], Fr(M, a, b, y0 + .5).box('paint', .6, np.hypot(*(b - a)) - .6, .9, 2.1, 0, .05, '#c9a877', 'f')) for a, b in zip(w, w[1:] + w[:1])]; gableroof(M, Q, y0 + 3.3, 2.9, 'giwa', 'white', over=1.1, copen=None)
    # 상남경영원 앞 굽은 벽돌 동
    Q = cw(LQ(BL.LM['sng'])); y0 = foot(Q)[0]; fd = fdeep(Q, y0)
    for a, b in ringq(Q): F = Fr(M, a, b, y0); F.wall('yelb', 0, F.L, -fd, 8, [(.6, F.L - .6, .3, 3.6)] if F.L > 8 else []); F.L > 8 and [F.glass('shop', .6 + (F.L - 1.2) * i / 3, .6 + (F.L - 1.2) * (i + 1) / 3, .3, 3.6, -.25, None, rr) for i in range(3)]; F.box('white', 0, F.L, 7.6, 8.1, 0, .3, None, 'flrtb')
    topflat(M, Q, y0 + 8.1, eq=False); PYL.append(('상남경영원', 414, OB(L(2432, 1120)), np.array((.1, 1.)), np.array((-1., .1))))
    # 전파천문대 안테나(지름 21 m)
    c = np.array(L(*BL.LM['dish'])); y = float(hm(*c)[0]); disc(BL.LM['dish'], 11.5, 'pav', .12, None, 24); M.bar('white', (c[0], y - .5, c[1]), (c[0], y + 7, c[1]), 3.1, '#e9eaea', 14); M.box('white', tuple(c), (1, 0), 2.6, 2.2, y + 7, y + 11, '#dfe1e2'); ax = np.array((.35, .84, .42)); ax /= np.linalg.norm(ax); e1 = np.cross(ax, (1, 0, 0)); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); o = np.array((c[0], y + 11.5, c[1])); W = lambda r, t: o + ax * (r * r / 30) + (e1 * cos(t) + e2 * sin(t)) * r
    for i in range(5):
        for j in range(24): r0, r1, t0, t1 = 10.5 * i / 5, 10.5 * (i + 1) / 5, j * pi / 12, (j + 1) * pi / 12; q = [W(r0, t0), W(r1, t0), W(r1, t1), W(r0, t1)]; M.quad('white', *q, col='#f4f5f5'); M.quad('white', *[p - ax * .18 for p in q[::-1]], col='#cdd1d4')
    f = o + ax * 8; [M.bar('white', W(7, t), f, .12, '#e3e5e6', 5) for t in (.5, 2.07, 3.64, 5.2)]; M.ico(tuple(f), .9, '#e3e5e6', 1, 1., 'white')
def p_dorm(): news(['국제학사', 'SK국제학사', '에비슨하우스', '법현학사', '언어연구교육원', '이윤재관'], 120)
def p_hosp():
    for i, (n, parts, k) in enumerate(BL.HOSP):
        big = n in ('세브란스병원 본관', '연세암병원'); y = block(n, 0, parts, k, 4.1, 150 + i)
    Q = LQ(BL.HOSP[0][1][2][0]); F = max((Fr(M, a, b, y_h(BL.HOSP[0])) for a, b in ringq(Q)), key=lambda f: f.L * (f.n[1] > 0)); SQ.append(('s_sev', F, F.L / 2, 78, 4, .15))
    Q = LQ(BL.HOSP[1][1][0][0]); F = max((Fr(M, a, b, y_h(BL.HOSP[1])) for a, b in ringq(Q)), key=lambda f: f.L * (f.n[1] > .3)); SQ.append(('s_can', F, F.L / 2, 57.6, 3.2, .15))
    for (mx, my), r, h in (((1722, 2215), 15, 9), ((1765, 2190), 13, 8), ((1745, 2235), 11, 6)):      # 은빛 둥근 유리 지붕
        c = np.array(L(mx, my)); y = float(hm(*c)[0]); n, k = 16, 5; P = lambda i, j: (c[0] + r * cos(2 * pi * i / n) * cos(pi / 2 * j / k), y + h * sin(pi / 2 * j / k), c[1] + r * .8 * sin(2 * pi * i / n) * cos(pi / 2 * j / k))
        for i in range(n):
            for j in range(k): M.quad('gryr', P(i + 1, j), P(i, j), P(i, j + 1), P(i + 1, j + 1))
def y_h(b): return float(np.median([foot(LQ(p))[0] for p, f in b[1]]))
# ── 안내판(번호·이름)과 바꿔 끼우는 간판 ──
def p_signs():
    global M
    for f in ('quad', 'west', 'lib', 'east', 'dorm', 'hosp', 'land'):      # 자리만 모은다
        if f != 'land' and not PARTS_DONE.get(f): M = Mesh(); globals()['p_' + f](); PARTS_DONE[f] = 1
    M = Mesh(); W_ = dict(s_gate=('연세대학교', 'YONSEI UNIVERSITY'), s_lib=('중앙도서관', None), s_ysl=('연세·삼성 학술정보관', None), s_eng=('연세공학원', None), s_hall=('대강당', None), s_biz=('212 경영관', None), s_100=('백주년기념관', None), s_sev=('세브란스병원', None), s_can=('연세암병원', None))
    for k, (t, s2) in W_.items(): MAT[k] = MS.word(k, t, (52, 60, 74) if k not in ('s_sev', 's_can') else (20, 62, 128), 150, sub=s2)
    for k, F, u, y, h, d in SQ: w = h * MS.SA[k] / 1.16; F.q(k, u - w / 2, u + w / 2, y, y + h, d + .05, uv=((0, 1), (1, 1), (1, 0), (0, 0)))
    p = np.array(L(1040, 2530)); q = np.array(L(1086, 2536)); y = float(hm(*((p + q) / 2))[0]); M.box('dwr', tuple((p + q) / 2), q - p, np.hypot(*(q - p)) / 2, .55, y - .6, y + 2.3); M.box('gran', tuple((p + q) / 2), q - p, np.hypot(*(q - p)) / 2 + .15, .7, y + 2.3, y + 2.5); F = Fr(M, p, q, y); F = F if F.n[1] > 0 else Fr(M, q, p, y); h = 1.7; w = min(F.L - 1, h * MS.SA['s_gate'] / 1.1); F.q('s_gate', F.L / 2 - w / 2, F.L / 2 + w / 2, .35, .35 + w / MS.SA['s_gate'], .6, uv=((0, 1), (1, 1), (1, 0), (0, 0)))
    n = len(PYL); cols = 8; rows = ceil(n / cols); cwid, chei = 200, 420; im = Image.new('RGB', (cols * cwid, rows * chei), (44, 78, 140)); d = ImageDraw.Draw(im); f1, f2 = ImageFont.truetype(FB, 62, index=1), None
    for i, (nm, no, p, u, nn) in enumerate(PYL):
        x, y0 = i % cols * cwid, i // cols * chei; d.rectangle((x, y0, x + cwid, y0 + 150), fill=(36, 66, 126)); d.rectangle((x, y0 + 150, x + cwid, y0 + chei), fill=(120, 138, 158)); d.text((x + cwid / 2, y0 + 72), str(no), font=f1, fill='white', anchor='mm'); nm = nm.split('(')[0]; ch = [nm[j:j + 5] for j in range(0, len(nm), 5)]
        for j, c in enumerate(ch): d.text((x + cwid / 2, y0 + 200 + j * 48), c, font=ImageFont.truetype(FB, 36, index=1), fill='white', anchor='mm')
    MAT['pyl'] = (lambda: im, 0, '#ffffff', .6, 0, 0)
    for i, (nm, no, p, u, nn) in enumerate(PYL):
        g = float(hm(p[0], p[2])[0]); u = bld.unit(u); nn = bld.unit(nn); c = np.array((p[0], p[2])); F = Fr(M, c - u * .45, c + u * .45, g); a, b = i % cols / cols, i // cols / rows; uv = ((a, b + 1 / rows), (a + 1 / cols, b + 1 / rows), (a + 1 / cols, b), (a, b)); F.q('pyl', 0, .9, 0, 1.9, .1, uv=uv); G = Fr(M, c + u * .45, c - u * .45, g); G.q('pyl', 0, .9, 0, 1.9, .1, uv=uv); F.box('metal', 0, .9, -.3, 1.92, -.095, .095, '#5b6b80', 'lrt')
PARTS_DONE = {}; PARTS = ['land', 'trees', 'quad', 'west', 'lib', 'east', 'dorm', 'hosp', 'signs']
if __name__ == '__main__':
    import mesh
    for n_ in PARTS:
        if only and n_ not in only: continue
        t0 = time.time(); M = Mesh(); globals()['p_' + n_](); PARTS_DONE[n_] = 1; b = SITEL.bounds; y = float(hm(0, 0)[0]) - 1
        for x, z in ((b[0], b[1]), (b[2], b[3])): yy = float(hm(x, z)[0]) - 3; M.tri('conc', [(x, yy, z), (x + .05, yy, z), (x, yy, z + .05)])      # 묶음마다 크기를 부지 전체로 재게
        M.write(f'{O_}/{n_}.glb'); print(n_, round(time.time() - t0, 1), '초')
    print('안내판', len(PYL), '간판', len(SQ))

# 주택가·절·상가·문주 (build.py가 읽어서 돌린다). 좌표는 땅 GLB와 같은 원점(OX, OZ), y는 게임 높이/S
MX = lambda p: (X(p[0]), Z(p[1]))
FHH = 3.0; BS = 4.2
KIND = dict(white='hwht', cream='hcrm', salt='hstn', gtile='hgry', terrace='hwht', brown='hbrk', grayst='hstn', red='hred', red2='hred', black='hblk', temple3='hwht', church='hbei', shed='hshed')
def sgn(k, a, b, n, y, h, off=.12, w=None):              # 벽 a→b 가운데에 간판(모델 좌표)
    a, b = np.array(a, float), np.array(b, float); L = float(np.hypot(*(b - a))); u = (b - a) / L; v = btex.b.SIGNS[k]; w = min(w or h * v[0] / v[1], L * .95); h = w * v[1] / v[0]; c = (a + b) / 2; sign(k, tuple(c - u * w / 2), tuple(c + u * w / 2), y, y + h, off)
def ac(p, n, y): u = np.array((n[1], -n[0])); boxw('paint', p - u * .42, p + u * .42, n, .05, .42, y, y + .62, '#d5d6d3', True, True)
def house(k, d):
    B = Bld2([MX(p) for p in list(d['g'].exterior.coords)[:-1]]); y0 = Y(d['h']); F = d['F']; H = F * FHH; y1 = y0 + H; kd = d['k']; t = KIND[kd]; R0.seed(k); cols = TX[t][1][0] / 3.2; rows = TX[t][1][1] / FHH; near = min(B.E, key=lambda e: FRONT.distance(Point((e[0][0] + e[1][0]) / 2 * S + OX, (e[0][1] + e[1][1]) / 2 * S + OZ)) - e[4] * .15)
    plain = {'hbrk': 'redw', 'hred': 'redw'}.get(t, t)
    for a, b, u, n, L in B.E:
        if kd in ('black', 'shed'): wallt(t, a, b, y0 - BS, y1); continue
        wallq(t, a, b, y0 - BS, y0, 0, .02, .02, .05) if t != 'hred' else wallt('redw', a, b, y0 - BS, y0)
        c = max(1, round(L / 3.3)) if L > 2.2 else 0
        if not c: wallq(t, a, b, y0, y1, .0, .2 / max(cols, 1), -F / rows, 0); continue
        for i in range(c): p, q = a + u * L * i / c, a + u * L * (i + 1) / c; j = i % max(1, round(cols)); wallq(t, p, q, y0, y1, j / max(1, round(cols)), (j + 1) / max(1, round(cols)), -F / rows, 0); R0.random() < .3 and ac(p + u * .55, n, y0 + R0.randint(0, F - 1) * FHH + .35)
        if F > 1: [boxw('paint', a, b, n, -.02, .1, y0 + j * FHH - .1, y0 + j * FHH + .08, '#c9c6be' if kd not in ('red', 'red2', 'brown') else '#b9a694', True, True) for j in range(1, F)]
    a, b, u, n, L = near; m = (a + b) / 2; boxw('paint', m - u * .95, m + u * .95, n, .0, .1, y0, y0 + 2.45, '#3a3634'); wallq('hdoor', m - u * .8 + n * .12, m + u * .8 + n * .12, y0 + .05, y0 + 2.35); boxw('paint', m - u * 1.4, m + u * 1.4, n, 0, 1.0, y0 + 2.5, y0 + 2.65, '#8d9092', True, True); boxw('paint', m - u * 1.1, m + u * 1.1, n, 0, 1.1, y0 - BS, y0 + .04, '#b1afa8')
    rc = d.get('roof', {'white': '#d9dad6', 'terrace': '#c9cac5', 'salt': '#3a3d40', 'black': '#3a3d40', 'church': '#d9dad6', 'shed': '#a9aba8', 'grayst': '#b9bab6', 'cream': '#e4e4de'}.get(kd, '#b5b2aa')); cap('paint', B.poly, y1 + .03, rc)
    if kd == 'shed': [boxw('paint', a, b, n, -.05, .25, y1 - .2, y1 + .08, '#8f9290', True, True) for a, b, u, n, L in B.E]; (k == 'h10') and solar(B, y1 + .25); return
    if kd == 'red':                                      # 빨간 지붕널 경사 처마 + 노란 옥탑
        for a, b, u, n, L in B.E: A, B_, A1, B1 = a + n * .55 - u * .5, b + n * .55 + u * .5, a - n * .5, b - n * .5; q = L / 3; quad('shing', V(A, y1 - .9), V(B_, y1 - .9), V(B1, y1 + 1.0), V(A1, y1 + 1.0), ((0, .8), (q, .8), (q, 0), (0, 0))); quad('paint', V(B_, y1 - .9), V(A, y1 - .9), V(a, y1 - .9), V(b, y1 - .9), None, '#6c2e29'); wallq('paint', B1, A1, y1, y1 + 1.0, col='#9a8a80')
        g = B.poly.buffer(-1.9, join_style=2); [boxw('hcrm', a, b, n, 0, .02, y1, y1 + 2.5, None, False) for a, b, u, n, L in edges(list(g.exterior.coords)[:-1])]; cap('paint', g.buffer(.5, join_style=2), y1 + 2.6, '#5f8f6a'); cap('paint', g.buffer(.5, join_style=2), y1 + 2.5, '#c9b04a', up=False); return
    parapet2(B, y1, .9, {'red2': '#8f4f3a', 'brown': '#9a7a6a', 'black': '#26292c'}.get(kd, '#dcdcd6'))
    e = max(B.E, key=lambda v: v[4])
    if kd == 'salt':                                     # 4층: 검은 금속 꼭대기, 서쪽 푸른 유리 커튼월
        [boxw('hblk', a, b, n, -.02, .12, y1 - 2.7, y1 + .9, None, False) for a, b, u, n, L in B.E]; a, b, u, n, L = min(B.E, key=lambda v: v[3][0]); boxw('hblu', a + u * L * .28, a + u * L * .66, n, 0, .3, y0 + 1.6, y1 - 1.6); sgn('salt', a, b, n, y1 + .05, .6, .2)
    elif kd == 'terrace':
        a, b, u, n, L = near; [boxw('paint', a, b, n, 0, 1.5, y0 + FHH - .25, y0 + FHH + .05, '#e9e9e4', True, True)]; railz([a + n * 1.45, b + n * 1.45], y0 + FHH, 1.0); boxw('paint', a + u * L * .55, b, n, -3, 1.3, y1 + 1.9, y1 + 2.05, '#6a5f54', True, True); [boxw('paint', p - u * .06, p + u * .06, n, 1.1, 1.22, y0 + FHH, y1 + 1.9, '#5a5048') for p in (a + u * L * .57, b - u * .15)]
    elif kd == 'church':                                 # 남강교회: 크림색 돌 앞면, 짙은 회색 높은 벽체, 십자가
        a, b, u, n, L = min(B.E, key=lambda v: v[3][0]); Q = [a, a + u * min(L, 5), a + u * min(L, 5) - n * 4, a - n * 4]
        for p, q, d_, k_, l_ in edges(Q): wallq('paint', p, q, y0, y1 + 7, col='#6f7579')
        cap('paint', Polygon(Q), y1 + 7, '#5a6064'); c = np.mean(Q, 0); bar('paint', V(c, y1 + 7), V(c, y1 + 11), .22, '#e9ecec'); bar('paint', V(c - u * 1.1, y1 + 9.6), V(c + u * 1.1, y1 + 9.6), .22, '#e9ecec'); sgn('namgang', a + u * 5, b, n, y1 - 1.3, .95) if L > 8 else sgn('namgang', a, b, n, y1 - 1.3, .8)
    elif kd == 'black': sgn('onlab', near[0], near[1], near[3], y1 - 1.1, .7)
    if kd not in ('black', 'church'):
        w = min(1.7, e[4] * .2); p = B.m + e[2] * e[4] * .15; penth(B, p, e[2], e[3], w, 1.4, y1, 2.3, '#dad9d3', '#9a9c98', .15); q = B.m - e[2] * e[4] * .26; cyl('paint', q[0], q[1], y1, y1 + 1.5, .7, n=10, col=R0.choice(['#e0b43a', '#3f78b4', '#3f78b4']))
    if d.get('solar'): solar(B, y1 + .9)
    if k == 'h7': sgn('hanv', near[0], near[1], near[3], y0 + 2.75, .5)
    if k == 'h8': sgn('hanart', near[0], near[1], near[3], y0 + 2.75, .5)
    if k == 'h9': w = min(B.E, key=lambda v: v[3][0]); boxw('shop2', w[0] + w[2] * .2, w[1] - w[2] * .2, w[3], 0, .1, y0, y0 + 2.5, None, False); sgn('banbaek', w[0], w[1], w[3], y0 + 2.55, .8, .2)
    if k == 'h18': w = max((v for v in B.E if v[3][0] < .4), key=lambda v: v[4]); boxw('paint', w[0], w[1], w[3], 0, .9, y0 + 2.55, y0 + 2.75, '#d9cbb8', True, True); sgn('bubu', w[0], w[1], w[3], y0 + 2.8, .8, .2)
class Bld2(Bld):
    def __init__(s, P): s.P = P; s.poly = Polygon(P); s.E = list(edges(P)); s.m = np.array(s.poly.centroid.coords[0])
def parapet2(B, y, h, col): parapet(B, y, h, col, t=.22)
def solar(B, y):
    e = max(B.E, key=lambda v: v[4]); u, n = e[2], e[3]; c = B.m
    for j in (-1.1, 1.1): a, b = c - u * 1.9 + n * j, c + u * 1.9 + n * j; quad('paint', V(a + n * .9, y), V(b + n * .9, y), V(b - n * .9, y + .9), V(a - n * .9, y + .9), None, '#22304f'); quad('paint', V(b + n * .9, y - .02), V(a + n * .9, y - .02), V(a - n * .9, y + .88), V(b - n * .9, y + .88), None, '#9a9da0'); [bar('paint', V(p - n * .9, y - .9), V(p - n * .9, y + .9), .06, '#9a9da0') for p in (a, b)]
def railz(P, y, h, m='bfence'):
    for a, b in zip(P, P[1:]): w = float(np.hypot(*(np.array(b) - a))) / TX[m][1][0]; quad(m, V(a, y), V(b, y), V(b, y + h), V(a, y + h), ((0, 1), (w, 1), (w, 0), (0, 0)))
# ════ 한옥 ════ 팔작지붕: 긴 쪽은 용마루까지 오목하게 오르고 짧은 쪽은 합각 아래로 내려온다
def hanok(k, d):
    P = np.array([MX(p) for p in list(d['g'].exterior.coords)[:-1]]); P = P[:4] if len(P) >= 4 else P; c = P.mean(0); e0, e1 = P[1] - P[0], P[2] - P[1]; w0, w1 = (np.hypot(*(P[1] - P[0])) + np.hypot(*(P[2] - P[3]))) / 2, (np.hypot(*(P[2] - P[1])) + np.hypot(*(P[3] - P[0]))) / 2
    u = norm(e0) if w0 >= w1 else norm(e1); A, B = max(w0, w1) / 2, min(w0, w1) / 2; v = np.array((-u[1], u[0])); kd = d['k']; FD_ = dict(E=(1, 0), W=(-1, 0), N=(0, -1), S=(0, 1))[d['front']]; fv = np.array(FD_, float); y0 = Y(d['h']); up = d.get('up', .35); H = d['H']; ya = y0 + up; yt = ya + H; W = lambda a, b: c + u * a + v * b; ov = 1.7 if kd in ('hall', 'kinder') else 1.1; A, B = A - .5, B - .5
    Q = [W(-A, B), W(A, B), W(A, -B), W(-A, -B)]; Eg = list(edges(Q)); t = {'hall': 'kwall', 'brick': 'kbrk', 'kinder': 'kcrm', 'small': 'kbrk', 'flat': 'kcrm'}[kd]
    for a, b, du, n, L in Eg:                            # 벽: 법당은 앞면이 살문
        m = 'kdoor' if kd == 'hall' and n @ fv > .5 else t; cw, ch = (2.8, 3) if kd == 'hall' else (3, 3); nb = max(1, round(L / cw)); rw = max(1, round(H / ch)) if kd == 'kinder' else 1
        for i in range(nb): p, q = a + du * L * i / nb, a + du * L * (i + 1) / nb; wallq(m, p, q, ya, yt, (i % 3) / 3, (i % 3 + 1) / 3, -rw / (2 if kd == 'kinder' else 1), 0)
        if kd == 'hall':                                  # 기둥과 기단 돌
            [cyl('paint', *(a + du * L * i / nb + n * .12), ya, yt + .1, .2, n=8, col='#8a2f26', cap=False) for i in range(nb + 1)]; boxw('gran', a - du * 1.6, b + du * 1.6, n, 0, 1.6, y0 - BS, ya)
            if n @ fv > .5: [boxw('gran', a + du * L * .12, b - du * L * .12, n, 1.6, 1.6 + .36 * (j + 1), y0 - 1, ya - (j + 1) * up / 7 if up > .9 else ya - (j + 1) * up / 5) for j in range(6 if up > .9 else 4)]; m_ = (a + b) / 2 + n * 1.0; (k == 'm1') and sign('mita', tuple(m_ - du * 1.5), tuple(m_ + du * 1.5), yt - 1.0, yt - .08, .05)
        else: wallt('redw' if kd in ('brick', 'small') else 'paint', a, b, y0 - BS, ya, 0, None if kd in ('brick', 'small') else '#cfc6b4')
        if kd == 'kinder': boxw('paint', a, b, n, 0, 1.1, ya + 3.3, ya + 3.55, '#d9cfba', True, True); railz([a + n * 1.05, b + n * 1.05], ya + 3.5, .8, 'gfence')
    if kd == 'kinder': a, b, du, n, L = max(Eg, key=lambda e: e[3] @ fv); sgn('kinder', a, b, n, ya + 2.55, .7, .15)
    if kd == 'flat':                                     # 평지붕 요사채 + 가운데 작은 기와
        g = Polygon(Q).buffer(.8, join_style=2); [wallq('paint', a, b, yt, yt + .45, col='#eceae4') for a, b, *_ in edges(list(g.exterior.coords)[:-1])]; cap('paint', g, yt + .45, d.get('roof', '#e6e6e0')); cap('paint', g, yt, '#d9d6cc', up=False)
        if d.get('roof'): return
        A, B, ov, yt = A * .28, B * .7, .5, yt + .5
    tl = 'btile_' if d.get('tile') else 'gtile_'; a, b = A + ov, B + ov; hr = b * .62 + .3; r = max(.6, a - b * .82); pg = .46; N_ = 7; ye = yt - .25; lift = .55 if kd in ('hall', 'kinder') else .3
    prof = lambda p: ye + hr * (1 - p) ** 1.28
    xe = lambda p: r + .35 if p <= pg else r + .35 + (a - r - .35) * (p - pg) / (1 - pg)
    yy = lambda x, z, p: prof(p) + lift * (abs(x) / a) ** 3 * p ** 3 * (abs(z) / b) ** 2
    ps = [0, .2, pg, .62, .8, 1.0]; ts = np.linspace(-1, 1, N_ + 1); ln = np.cumsum([0] + [hypot(b * (q - p), prof(p) - prof(q)) for p, q in zip(ps, ps[1:])])
    for s in (1, -1):
        for i in range(len(ps) - 1):
            p, q = ps[i], ps[i + 1]
            for j in range(N_):
                f = lambda p_, t_: (xe(p_) * t_, s * b * p_); (x0, z0), (x1, z1), (x2, z2), (x3, z3) = f(q, ts[j]), f(q, ts[j + 1]), f(p, ts[j + 1]), f(p, ts[j]); pt = [V(W(x, z), yy(x, z, e_)) for (x, z, e_) in ((x0, z0, q), (x1, z1, q), (x2, z2, p), (x3, z3, p))]; uv = [(x0 / 3, ln[i + 1] / 3), (x1 / 3, ln[i + 1] / 3), (x2 / 3, ln[i] / 3), (x3 / 3, ln[i] / 3)]; quad(tl, *(pt if s > 0 else pt[::-1]), uv if s > 0 else uv[::-1])
        for i in range(2, len(ps) - 1):                  # 짧은 쪽
            p, q = ps[i], ps[i + 1]; M = 4
            for j in range(M): t0, t1 = -1 + 2 * j / M, -1 + 2 * (j + 1) / M; pt = [V(W(s * xe(e_), b * e_ * t_), yy(xe(e_), b * e_ * t_, e_)) for e_, t_ in ((q, t0), (q, t1), (p, t1), (p, t0))]; uv = [(b * e_ * t_ / 3, ln[i + 1 if e_ == q else i] / 3) for e_, t_ in ((q, t0), (q, t1), (p, t1), (p, t0))]; quad(tl, *(pt[::-1] if s > 0 else pt), uv[::-1] if s > 0 else uv)
        xg = s * r; g3 = [V(W(xg, -b * pg), prof(pg)), V(W(xg, b * pg), prof(pg)), V(W(xg, 0), prof(0))]; gc = {'hall': '#7f4a3a', 'kinder': '#e6dcc8'}.get(kd, '#8a7058'); tri('paint', *(g3[::-1] if s > 0 else g3), ((0, 0),) * 3, gc)      # 합각
        for z in (-1, 1): bar('paint', V(W(s * (r + .35), 0), prof(0) + .12), V(W(s * (r + .35), z * b * pg), prof(pg) + .12), .26, '#6a6f74' if not d.get('tile') else '#4f6a76'); pl = [V(W(s * xe(p), z * b * p), yy(xe(p), b * p, p) + .1) for p in ps[2:]]; [bar('paint', p, q, .26, '#565b60') for p, q in zip(pl, pl[1:])]
    bar('paint', V(W(-r - .4, 0), prof(0) + .18), V(W(r + .4, 0), prof(0) + .18), .46, '#565b60')
    so = 'ksof' if kd == 'hall' else 'ksofw'             # 처마 밑
    O = [W(-a, b), W(a, b), W(a, -b), W(-a, -b)]; I = [W(-A, B), W(A, B), W(A, -B), W(-A, -B)]; ly = [yy(a, b, 1)] * 4
    for i in range(4):
        o0, o1, i0, i1 = O[i], O[(i + 1) % 4], I[i], I[(i + 1) % 4]; M = 6
        for j in range(M):
            t0, t1 = j / M, (j + 1) / M; f = lambda t_: lift * abs(2 * t_ - 1) ** 3; oo0, oo1, ii0, ii1 = [x + (y - x) * t_ for x, y, t_ in ((o0, o1, t0), (o0, o1, t1), (i0, i1, t0), (i0, i1, t1))]; L = float(np.hypot(*(o1 - o0))) / 2.4; ysm = ye - .1
            pt = [V(ii0, yt + .15), V(ii1, yt + .15), V(oo1, ysm + f(t1)), V(oo0, ysm + f(t0))]; quad(so, *pt, ((L * t0, 0), (L * t1, 0), (L * t1, 1), (L * t0, 1))); quad(so, *pt[::-1], ((L * t0, 1), (L * t1, 1), (L * t1, 0), (L * t0, 0))); wallq('paint', oo0, oo1, 0, 0) if 0 else quad('paint', V(oo0, ysm + f(t0)), V(oo1, ysm + f(t1)), V(oo1, ysm + f(t1) + .16), V(oo0, ysm + f(t0) + .16), None, '#6a6f74')
# ════ 옥수현대 상가동 ════ 106동 앞 주차장 밑에 길게 늘어선 가게. 빨간 지붕널 처마
def hmall():
    a, b = [np.array(MX(E(*p))) for p in ((978.5, 774.5), (1094, 819.5))]; u = norm(b - a); n = np.array((-u[1], u[0])); L = float(np.hypot(*(b - a))); K_ = 9; w = L / K_; names = ['hshop1', 'hshop2', 'hshop3', 'hshop6', 'hshop4', None, 'hshop5', 'hshop7', None]
    gy = lambda p: Y(float(outer(p[0] * S + OX, p[1] * S + OZ)[0]) + .45); back = 2.9
    for i in range(K_):
        p, q = a + u * w * i, a + u * w * (i + 1); m = (p + q) / 2; yr = gy(m + n * 1.5); yt = Y(float(l106(np.array([m[0] * S + OX]), 0)[0])); yf = min(yr + .75, yt - 2.55); pp, qq = p - n * 1.4, q - n * 1.4
        boxw('rwall', p, q, n, -.12, .12, yr - 1.5, yf + .9 if i % 3 != 1 else yf, None, True); quad('paver', V(p, yf), V(q, yf), V(qq, yf), V(pp, yf)); wallq(f'shop{(1, 4, 0, 3, 2)[i % 5]}', pp, qq, yf, yf + 2.35); wallq('paint', pp, qq, yf + 2.35, yt + .2, col='#d9d8d2')
        boxw('paint', p - u * .28, p + u * .28, n, -.35, .1, yr - 1, yt + .1, '#e6e5df'); boxw('paint', p, q, n, -1.4, .1, yt - .35, yt - .1, '#c9c6be', True, True)
        A, B_ = p + n * .55, q + n * .55; quad('shing', V(A, yt - .35), V(B_, yt - .35), V(q - n * .5, yt + 1.05), V(p - n * .5, yt + 1.05), ((i, .7), (i + 1, .7), (i + 1, 0), (i, 0))); quad('paint', V(B_, yt - .35), V(A, yt - .35), V(p - n * .5, yt - .35), V(q - n * .5, yt - .35), None, '#5a2a26'); quad('paint', V(q - n * .5, yt), V(p - n * .5, yt), V(p - n * .5, yt + 1.05), V(q - n * .5, yt + 1.05), None, '#8a7f78'); quad('roof', V(p - n * .4, yt + .02), V(q - n * .4, yt + .02), V(q - n * back, yt + .02), V(p - n * back, yt + .02), ((0, 0), (1, 0), (1, .5), (0, .5)))
        if names[i]: sgn(names[i], p, q, n, yt - 1.02, .62, .14)
    for s, p in ((-1, a), (1, b)): q = p - n * back; yr = gy(p); yt = Y(float(l106(np.array([p[0] * S + OX]), 0)[0])); e0, e1 = (q, p) if s < 0 else (p, q); wallt('wconc', e0, e1, yr - 2, yt + .3)
    for i in (1, 4, 7): m = a + u * w * (i + .5); [boxw('gran', m - u * .8, m + u * .8, n, .12 + .3 * j, .42 + .3 * j, gy(m) - 1, gy(m) + .75 - .25 * (j + 1)) for j in range(2)]
# ════ 옥수현대 문주 ════ 흰 돌기둥 둘에 남색 가로살 보, 차단기와 경비실, 옆 담
def hgate():
    l = R_H1.line; d = 15; p0, p1 = [np.array(l.interpolate(d + e).coords[0]) for e in (-1, 1)]; t = norm(p1 - p0); u = np.array((-t[1], t[0])); c = (p0 + p1) / 2; y = Y(R_H1.h(*c)) ; hw = (R_H1.w / 2 + R_H1.sw) / S + .5; c = np.array(MX(c)); n = -t      # n = 바깥(40길 쪽)
    a, b = c + u * hw, c - u * hw; a, b = (a, b) if np.array((-(b - a)[1], (b - a)[0])) @ n > 0 else (b, a); u = norm(b - a)
    for p in (a, b): [boxw('paint', p - u * .55, p + u * .55, n, -.55, .55, y - 1 + .85 * j + (.02 if j else 0), y - 1 + .85 * (j + 1), '#dcdfe2' if j % 2 else '#d3d7da', True) for j in range(8)]
    for j in range(4): boxw('paint', a - u * 1.3, b + u * 1.3, n, -.5 - .06 * j, .5 + .06 * j, y + 5.8 + .32 * j, y + 6.06 + .32 * j, '#4a5568' if j % 2 == 0 else '#566276', True, True)
    boxw('paint', a - u * 1.2, b + u * 1.2, n, -.45, .45, y + 5.8, y + 7.1, '#39424f', True, True); sgn('hgate', a + u * 1, b - u * 1, n, y + 5.95, 1.0, .74, 8.4)
    q = c - n * 9; yy_ = Y(R_H1.h(q[0] * S + OX, q[1] * S + OZ)) + .1; [boxw('warn', q - u * .3 - n * s, q + u * .3 - n * s, n, 0, .5, yy_, yy_ + .55) for s in range(-5, -1)]; Q = [q + np.array(v) @ np.array([u, n]) for v in ((-.9, 1.3), (.9, 1.3), (.9, -1.3), (-.9, -1.3))]
    for p, r, d_, k_, L in edges(Q): wallq('paint', p, r, yy_, yy_ + .9, col='#e9ebec'); wallq('hblu', p, r, yy_ + .9, yy_ + 2.3, 0, .5, 0, .3)
    cap('paint', Polygon(Q).buffer(.35, join_style=2), yy_ + 2.55, '#6a7480'); [wallq('paint', p, r, yy_ + 2.3, yy_ + 2.55, col='#4f5a66') for p, r, *_ in edges(list(Polygon(Q).buffer(.35, join_style=2).exterior.coords)[:-1])]; cap('paint', Polygon(Q).buffer(.35, join_style=2), yy_ + 2.3, '#e9ebec', up=False)
    for s in (-1, 1): r = q + u * 1.5 * s + n * 1.5; cyl('paint', r[0], r[1], yy_, yy_ + 1.05, .16, n=8, col='#e2b21e'); bar('paint', V(r, yy_ + .95), V(r + u * 3.2 * s, yy_ + .95), .09, '#f0efe9'); [bar('paint', V(r + u * 3.2 * s * k_, yy_ + .95), V(r + u * 3.2 * s * (k_ + .12), yy_ + .95), .1, '#d2392c') for k_ in (.2, .5, .8)]
    w0, w1 = [np.array(MX(E(*p))) for p in ((781, 917), (800, 916))]; w0, w1 = (w0, w1); uu = norm(w1 - w0); nn = np.array((-uu[1], uu[0])); yw = Y(h1(gha, E(790, 915))); boxw('gran', w0, w1, nn, -.25, .25, yw - 1.2, yw + 1.5); boxw('wbrk', w0 - uu * .1, w1 + uu * .1, nn, -.32, .32, yw + 1.5, yw + 1.72); sgn('hwall', w0, w1, nn, yw + .5, .8, .3)
# ════ 어울림 상가 ════ 회색 줄판 벽의 2층 상가. 지붕은 단지 마당(소나무)
def umall():
    P = [np.array(MX(p)) for p in SFP]; ln = LineString(P); L = ln.length; yt = Y(PODH); gy = lambda p: Y(float(FRONT_H(np.array([p[0] * S + OX]), np.array([p[1] * S + OZ]))[0])); at = lambda t: np.array(ln.interpolate(t * L).coords[0])
    SEG = [(0, .07, 'wall', []), (.07, .19, 'shop3', [('c4', 1), ('c1', 3), ('c2', 2)]), (.19, .29, 'shop2', [('c6', 1), ('c5', 1.9), ('c3', 2.9)]), (.29, .38, 'shop0', [('cafe', 1), ('c7', 3), ('c8', 2.3)]), (.38, .385, 'pil', []), (.385, .525, 'mart', []), (.525, .53, 'pil', []), (.53, .67, 'shop2', [('cen', 3), ('cen2', 2.05)]), (.67, .675, 'pil', []), (.675, .82, 'shop4', [('hanchon', 1), ('nasol', 3), ('dosu', 1.85)]), (.82, .93, 'shop1', [('chuck', 1.9)]), (.93, 1, 'wall', [])]
    for s0, s1, m, sg in SEG:
        cuts = sorted({s0, s1} | {ln.project(Point(p)) / L for p in P if s0 < ln.project(Point(p)) / L < s1}); big = max(zip(cuts, cuts[1:]), key=lambda v: v[1] - v[0])
        for c0, c1 in zip(cuts, cuts[1:]):
            a, b = at(c0), at(c1); u = norm(b - a); n = np.array((-u[1], u[0])); w = float(np.hypot(*(b - a))); yg = gy((a + b) / 2 + n * 1.5); H = yt - yg; f1 = yg + 3.1
            if m == 'pil': [boxw('paint', a, b, n, -.1, .35, yg - .5 + .62 * j, yg - .5 + .62 * (j + 1), '#2c2e31' if j % 2 else '#d9d3ca', j > 9) for j in range(ceil((H + 1.9) / .62))]; continue
            boxw('siding', a, b, n, -.1, .02, yg - 1, yt + 1.15, None, True)
            if m == 'wall': boxw('gdark', a, b, n, 0, .1, yg - 1, yg + 1); continue
            if m == 'mart':                              # 동물병원·웰빙마트: 아래는 주차장 입구, 위는 노란 판
                boxw('paint', a + u * .3, b - u * .3, n, .0, .06, yg, yg + 2.7, '#17181a'); [boxw('paint', p - u * .25, p + u * .25, n, 0, .3, yg, yg + 2.9, '#3a3c3f') for p in (a + u * .3, b - u * .3)]; (c1 - c0 > .04) and (sgn('mart', a, b, n, f1 - .15, 1.0, .22, w * .7), sgn('martb', a, b, n, f1 + .9, 2.6, .16, w * .72), sgn('vet', a, b, n, yt + .05, .75, .2, w * .8)); continue
            nb = max(1, round(w / 4.2)); [boxw(m, a + u * w * (i + .03) / nb, a + u * w * (i + .97) / nb, n, .03, .1, yg + .05, yg + 2.75, None, False) or boxw('wup', a + u * w * (i + .05) / nb, a + u * w * (i + .95) / nb, n, .02, .08, f1 + .35, min(f1 + 2.1, yt - .5), None, False) for i in range(nb)]
            col = '#d99aa6' if m == 'shop4' else '#6a4a38' if m == 'shop2' else '#3a3c3f'; boxw('paint', a, b, n, .02, .95, f1 - .42, f1 - .3, col, True, True); [ac(a + u * w * t_, n, yg) or ac(a + u * w * t_, n, yg + .66) for t_ in (.47,) if w > 7]
            if (c0, c1) == big:
                for k, lv in sg: v = btex.b.SIGNS[k]; h = .72 if lv != 2.05 else 1.3; sgn(k, a + u * .2, b - u * .2, n, {1: f1 - .28}.get(lv, f1 + lv - .0 if lv < 2 else yt - .3 + (lv - 2) * .8), h if k != 'c5' else 1.3, .24 if lv > 1 else .98, min(w * .86, h * v[0] / v[1]) if k != 'c5' else None)
                if m == 'shop2' and s0 > .5: q = a + u * .6; sign('hanso', tuple(q - u * .5), tuple(q + u * .5), yg + .1, yg + 2.75 + .8, .3)
        a, b = at(s0), at(s1)
    for (a, b) in zip(P, P[1:]): u = norm(b - a); n = np.array((-u[1], u[0])); boxw('paint', a, b, n, -.15, .22, yt + 1.12, yt + 1.3, '#4a4d50', True, True); wallq('siding', b - n * .1, a - n * .1, yt, yt + 1.15, 0, 2, 0, .2)
# ════ 어울림 정문·주차장 입구 ════
def ugate():
    pr = GTL.project(R_P.line.interpolate(R_P.line.project(Point(GTL.coords[0])))); g0, g1 = [np.array(GTL.interpolate(d).coords[0]) for d in (11, 14)]; t = norm(g1 - g0); c = np.array(MX((g0 + g1) / 2)); y = Y(h1(gha, tuple((g0 + g1) / 2))); u = np.array((-t[1], t[0])); hw = 4.6 / S + .8; n = -t; a, b = c + u * hw, c - u * hw; a, b = (a, b) if np.array((-(b - a)[1], (b - a)[0])) @ n > 0 else (b, a); u = norm(b - a)
    boxw('gpink', a - u * 1.4, a + u * .2, n, -.6, .6, y - 2, y + 4.6); boxw('gpink', b - u * .2, b + u * .5, n, -.5, .5, y - 2, y + 4.6); boxw('gpink', a - u * 1.4, b + u * 2.2, n, -.45, .45, y + 4.3, y + 5.3, None, True, True); boxw('paint', a - u * 2.2, b + u * 3, n, -.9, .9, y + 5.3, y + 5.5, '#3a3532', True, True); sgn('ugate', a, b, n, y + 4.5, .6, .5)
    q = b + u * 1.9 - n * .5; Q = [q + np.array(v) @ np.array([u, n]) for v in ((-1, 1.3), (1, 1.3), (1, -1.3), (-1, -1.3))]      # 경비실
    for p, r, d_, k_, L in edges(Q): wallq('gpink', p, r, y - 2, y + 1, 0, .4, 0, .6); wallq('hblk', p, r, y + 1, y + 2.5, 0, .4, 0, .25)
    cap('paint', Polygon(Q).buffer(.4, join_style=2), y + 2.75, '#3a3532'); [wallq('paint', p, r, y + 2.5, y + 2.75, col='#3a3532') for p, r, *_ in edges(list(Polygon(Q).buffer(.4, join_style=2).exterior.coords)[:-1])]; cap('paint', Polygon(Q).buffer(.4, join_style=2), y + 2.5, '#d9d5cc', up=False)
    a, b = [np.array(MX(E(*p))) for p in ((1092, 1224), (1116, 1232))]; u = norm(b - a); n = np.array((-u[1], u[0])); y = Y(h1(gha, E(1108, 1240))); a = b - u * 7.2; boxw('paint', a + u * .5, b - u * .5, n, -.1, .05, y - .5, y + 2.5, '#121314'); [boxw('gdark', p, p + u * .6, n, -.5, 1.6, y - 1.5, y + 2.6) for p in (a, b - u * .6)]; boxw('gdark', a - u * .2, b + u * .2, n, -.6, 1.7, y + 2.5, y + 3.3, None, True, True); sgn('uio', a, b, n, y + 2.6, .6, 1.76)
    a, b = [np.array(MX(E(*p))) for p in ((1098, 1322), (1115, 1288))]; u = norm(b - a); n = np.array((-u[1], u[0])); yw = Y(-45.5); boxw('gdark', a, b, n, -.3, .25, yw - 1.5, yw + 4.6); sgn('ustone', a + u * 5, b, n, yw + 1.0, 2.6, .32)
# ════ 풍림 안내판 · 정자 ════
def ppole():
    p = np.array(MX(E(1150, 1322))); y = Y(h1(gha, E(1150, 1322))); u = norm(np.array((1, -.25))); n = np.array((-u[1], u[0])); a, b = p - u * .85, p + u * .85; boxw('paint', a, b, n, -.2, .2, y - .3, y + 4.2, '#dfe6ea'); sign('ppole', tuple(a), tuple(b), y + .2, y + 4.1, .22); sign('ppole', tuple(b), tuple(a), y + .2, y + 4.1, .22)
def pavil(p, yy_=None, r=2.0):                           # 기와 정자
    c = np.array(MX(E(*p))); y = Y(h1(gha, E(*p))); [cyl('paint', c[0] + r * cos(t), c[1] + r * sin(t), y, y + 2.7, .12, n=6, col='#7a4a3a', cap=False) for t in np.arange(6) * pi / 3]; cyl('wood', c[0], c[1], y - .5, y + .45, r + .25, n=6); R_ = r + 1.1; T_ = (c[0], y + 4.4, c[1])
    for i in range(6): a, b = [(c[0] + R_ * cos(t), y + 2.65, c[1] + R_ * sin(t)) for t in (i * pi / 3, (i + 1) * pi / 3)]; tri('gtile_', b, a, T_, ((0, 1), (1, 1), (.5, 0))); tri('paint', a, b, T_, ((0, 0),) * 3, '#8a5a44')

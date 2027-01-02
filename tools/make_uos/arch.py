# 건물 짓기: 덩어리(다각형 + 높이)마다 벽면 꼴(창·유리벽·기둥…)을 붙인다. 이웃 덩어리에 가린 벽은 만들지 않는다
from layout import *
class St(dict): __getattr__ = lambda s, k: s.get(k)
def st(mode='punch', m='brickO', col='#ffffff', bay=4., fh=3.6, w=2.4, h=2., sill=.95, gl='wB', rec=.22, **k): return St(mode=mode, m=m, col=col, bay=bay, fh=fh, w=w, h=h, sill=sill, gl=gl, rec=rec, **k)
class Wl:                                                     # 벽 자리표: u 오른쪽(밖에서 보아), y 위, o 바깥
    def __init__(s, a, b): s.a = np.array(a, float); d = np.array(b, float) - s.a; s.L = float(np.hypot(*d)); s.d = d / s.L; s.n = np.array([-s.d[1], s.d[0]])
    def __call__(s, u, y, o=0): q = s.a + s.d * u + s.n * o; return (q[0], y, q[1])
    def q(s, m, u0, u1, y0, y1, o=0, col='#ffffff'):
        if u1 - u0 > .005 and y1 - y0 > .005: quv(m, s(u0, y0, o), s(u1, y0, o), s(u1, y1, o), s(u0, y1, o), u0, u1, y0, y1, col)
    def box(s, m, u0, u1, y0, y1, o0, o1, col='#ffffff', f='flrtb'):       # 벽에서 o0~o1로 나온 상자
        c = lambda u, y, o: s(u, y, o)
        if 'f' in f: quad(m, c(u0, y0, o1), c(u1, y0, o1), c(u1, y1, o1), c(u0, y1, o1), col)
        if 'l' in f: quad(m, c(u0, y0, o0), c(u0, y0, o1), c(u0, y1, o1), c(u0, y1, o0), col)
        if 'r' in f: quad(m, c(u1, y0, o1), c(u1, y0, o0), c(u1, y1, o0), c(u1, y1, o1), col)
        if 't' in f: quad(m, c(u0, y1, o1), c(u1, y1, o1), c(u1, y1, o0), c(u0, y1, o0), col)
        if 'b' in f: quad(m, c(u0, y0, o0), c(u1, y0, o0), c(u1, y0, o1), c(u0, y0, o1), col)
    def hole(s, t, u0, u1, y0, y1, gl, rec, uv01=True, rc=None):           # 뚫린 창: 옆면 넷 + 유리
        c = rc or t.rc or '#b9b4aa'; r = 'paint'
        quad(r, s(u0, y0, 0), s(u0, y0, -rec), s(u0, y1, -rec), s(u0, y1, 0), c); quad(r, s(u1, y0, -rec), s(u1, y0, 0), s(u1, y1, 0), s(u1, y1, -rec), c); quad(r, s(u0, y0, 0), s(u1, y0, 0), s(u1, y0, -rec), s(u0, y0, -rec), t.sc or c); quad(r, s(u0, y1, -rec), s(u1, y1, -rec), s(u1, y1, 0), s(u0, y1, 0), c)
        if uv01: quad(gl, s(u0, y0, -rec), s(u1, y0, -rec), s(u1, y1, -rec), s(u0, y1, -rec), vary('#ffffff', .05))
        else: s.q(gl, u0, u1, y0, y1, -rec)
def face(a, b, yb, yv, y0, y1, t):                            # yb 벽 밑(땅속), yv 보이기 시작하는 높이, y0 1층 바닥, y1 지붕
    f = Wl(a, b); L = f.L; nf = max(1, round((y1 - y0 - (t.g or 0)) / t.fh)); fh = (y1 - y0 - (t.g or 0)) / nf; lo = max(yb, yv); rows = [(y0 + (t.g or 0) + k * fh, fh) for k in range(nf)]; y = lo
    if t.g and lo < y0 + t.g - .6:                            # 1층: 기둥 사이 유리(lobby) 또는 지정 무늬
        g1 = y0 + t.g; gm = t.gm or 'lobby'; f.q(t.gb or t.m, 0, L, lo, y0 + .15, 0, t.col); o = -(t.gr if t.gr is not None else .5)
        if L > 1.5: f.q(gm, 0, L, y0 + .15, g1 - .5, o); quad('paint', f(0, g1 - .5, o), f(L, g1 - .5, o), f(L, g1 - .5, 0), f(0, g1 - .5, 0), '#8d8c86'); quad('paint', f(0, y0 + .15, 0), f(L, y0 + .15, 0), f(L, y0 + .15, o), f(0, y0 + .15, o), '#a8a59c')
        else: f.q(t.m, 0, L, y0 + .15, g1 - .5, 0, t.col)
        n = max(1, round(L / (t.gbay or t.bay * 1.5))); w = t.gw or .7
        for i in range(n + 1): u = min(max(i * L / n, w / 2), L - w / 2); L > 1.5 and f.box(t.gc or t.m, u - w / 2, u + w / 2, y0 + .15, g1 - .5, o, 0, t.gcol or t.col, 'flr')
        f.q(t.gt or t.m, 0, L, g1 - .5, g1, 0, t.gtc or t.col); y = g1
    mode = t.mode if L > (t.min or 2.2) else 'blank'
    if mode == 'blank': return f.q(t.m, 0, L, y, y1, 0, t.col)
    if mode == 'curtain':                                     # 유리벽 + 세로 살
        f.q(t.gl, 0, L, y, y1, 0, t.col); k = max(1, round(L / (t.fin or 1.5)))
        for i in range(k + 1): u = i * L / k; f.box('paint', max(0, u - .04), min(L, u + .04), y, y1, 0, t.fo or .12, t.fc or '#d5dada', 'flr')
        for yy, _ in rows: yy > y + .5 and f.box('paint', 0, L, yy - .16, yy + .16, 0, .09, t.fc or '#d5dada', 'ftb')
        return
    if mode == 'fins':                                        # 어두운 벽 앞에 흰 세로 살
        f.q(t.m, 0, L, y, y1, 0, t.col)
        for yy, h in rows:
            n = max(1, round(L / t.bay))
            for i in range(n): u = (i + R2.uniform(.25, .75)) * L / n; w = R2.choice([.9, 1.6, 2.6]); yy > y - .5 and f.q('wS', max(.1, u - w / 2), min(L - .1, u + w / 2), yy + .9, yy + 2.4, .04)
        for u in np.arange(t.fin / 2, L, t.fin): f.box('paint', u - .06, u + .06, y + R2.choice([0, 0, .8]), y1 + R2.choice([0, .3, .9]), .18, t.fo or .5, t.fc or '#f2f3f1', 'flr')
        return
    if mode == 'brise':                                       # 콘크리트 격자 틀 안 깊은 창
        n = max(1, round(L / t.bay)); w = L / n
        for yy, h in rows:
            if yy + h < y + .3: continue
            for i in range(n): f.q(t.gl, i * w, (i + 1) * w, max(yy + .9, y), yy + h - .35, -t.rec); f.q(t.m, i * w, (i + 1) * w, max(yy, y), yy + .9, -t.rec, t.col)
            f.box('paint', 0, L, yy + h - .35, yy + h, -t.rec, 0, t.fc or '#b5b3ab', 'ftb')
        for i in range(n + 1): u = min(max(i * w, .12), L - .12); f.box('paint', u - .12, u + .12, y, y1, -t.rec, .02, t.fc or '#b5b3ab', 'flr')
        return
    if mode == 'mesh':                                        # 발코니 가로 살(조형관)
        for yy, h in rows:
            if yy + h < y + .3: continue
            f.q(t.gl, 0, L, yy + .25, yy + h - .25, -1.1); f.box('paint', 0, L, yy - .25, yy + .25, -1.1, .1, '#b9b8b0', 'ftb'); f.box('louv', 0, L, yy + .5, yy + 1.5, 0, .08, '#ffffff', 'ft'); quad('louv', f(L, yy + .5, 0), f(0, yy + .5, 0), f(0, yy + 1.5, 0), f(L, yy + 1.5, 0))
        for u in np.linspace(0, L, max(2, round(L / 8) + 1)): u = min(max(u, .2), L - .2); f.box('conc', u - .2, u + .2, y, y1, -1.1, 0, '#ffffff', 'flr')
        f.box('paint', 0, L, y1 - .35, y1, -1.1, .1, '#b9b8b0', 'ftb'); return
    n = max(1, int((L - .5) / t.bay + .25)) if mode != 'band' else max(1, round(L / t.bay)); w = L / n; ww = min(t.w, w - .35); arch = t.arch
    for r, (yy, h) in enumerate(rows):
        wa, wb = yy + t.sill, yy + t.sill + min(t.h, h - t.sill - .25)
        if wa < y + .05:
            continue
        f.q(t.m, 0, L, y, wa, 0, t.col)
        if mode == 'band':                                    # 창 사이를 흰 벽돌로 메운 가로 띠(인문학관) / 이어진 가로창
            e = t.end if t.end is not None else .5; f.q(t.m, 0, e, wa, wb, 0, t.col); f.q(t.m, L - e, L, wa, wb, 0, t.col); W_ = (L - 2 * e) / n
            f.hole(t, e, L - e, wa, wb, t.gl, t.rec, False) if t.strip else None
            if not t.strip:
                f.box('paint', e, L - e, wa - .12, wa, 0, .1, '#eceae4', 'flrtb')
                for i in range(n): u = e + i * W_; f.hole(t, u + .28, u + W_ - .28, wa, wb, t.gl, t.rec); f.q(t.fm or 'white', u, u + .28, wa, wb, .0); f.q(t.fm or 'white', u + W_ - .28, u + W_, wa, wb, .0)
        else:
            us = [(i + .5) * w for i in range(n)]; f.q(t.m, 0, us[0] - ww / 2, wa, wb, 0, t.col); f.q(t.m, us[-1] + ww / 2, L, wa, wb, 0, t.col)
            for p, q in zip(us, us[1:]): f.q(t.m, p + ww / 2, q - ww / 2, wa, wb, 0, t.col)
            for u in us: f.hole(t, u - ww / 2, u + ww / 2, wa, wb, t.gl, t.rec); t.lint and f.box('paint', u - ww / 2 - .1, u + ww / 2 + .1, wa - .14, wa, 0, .09, '#e6e3db', 'flrtb')
        y = wb
    f.q(t.m, 0, L, y, y1, 0, t.col)
    if mode == 'col':                                         # 튀어나온 세로 기둥
        for i in range(n + 1): u = min(max(i * w, .35), L - .35); f.box(t.cm or 'stone', u - .35, u + .35, lo, y1 + .1, 0, t.co or .55, t.cc or '#ffffff', 'flrt')
R2 = random.Random(11)
def norm_side(nx, nz): return 's' if nz > abs(nx) else 'n' if -nz > abs(nx) else 'e' if nx > 0 else 'w'
def mass(g, y0, y1, s, par=.9, roof='roofC', rc='#ffffff', pc=None, yb=None, top=True): return St(g=g, y0=y0, y1=y1, s=s, par=par, roof=roof, rc=rc, pc=pc, yb=yb, top=top)
def rings(g): return [list(r.coords) for q in geoms(g) for q in [shapely.geometry.polygon.orient(q, -1)] for r in [q.exterior, *q.interiors]]
def erect(M):
    for k, m in enumerate(M):
        for R in rings(m.g):
            for a, b in zip(R, R[1:]):
                if dist(a, b) < .05: continue
                w = Wl(a, b); e = LineString([a, b]); ol = LineString([tuple(np.array(a) + w.n * .35), tuple(np.array(b) + w.n * .35)]); cut = [(0., w.L, -99.)]
                for j, o in enumerate(M):
                    if j == k: continue
                    i = ol.intersection(o.g)
                    for q in (i.geoms if hasattr(i, 'geoms') else [i]):
                        if q.is_empty or q.length < .2: continue
                        u = sorted(ol.project(Point(c)) for c in (q.coords[0], q.coords[-1])); nc = []
                        for c0, c1, yy in cut:
                            s0, s1 = max(c0, u[0]), min(c1, u[1])
                            if s1 - s0 < .2: nc.append((c0, c1, yy)); continue
                            s0 - c0 > .05 and nc.append((c0, s0, yy)); nc.append((s0, s1, max(yy, o.y1 + (o.par if o.par < .5 else 0)))); c1 - s1 > .05 and nc.append((s1, c1, yy))
                        cut = nc
                for c0, c1, yy in cut:
                    if yy >= m.y1 - .1: continue
                    p, q = w.a + w.d * c0, w.a + w.d * c1; yb = m.yb if m.yb is not None else min(H(*(p + w.n * .6)), H(*(q + w.n * .6)), H(*((p + q) / 2 + w.n * .6))) - .7; sd = norm_side(*w.n); t = m.s(sd, c1 - c0, (p + q) / 2) if callable(m.s) else m.s
                    face(p, q, yb, yy, m.y0, m.y1, t)
                    if m.par: f = Wl(p, q); pm = t.pm or t.m; f.q(pm, 0, f.L, m.y1, m.y1 + m.par, 0, t.col); ca = m.pc or '#d8d6cf'; quad('paint', f(0, m.y1 + m.par, 0), f(f.L, m.y1 + m.par, 0), f(f.L, m.y1 + m.par, -.3), f(0, m.y1 + m.par, -.3), ca); quad('paint', f(f.L, m.y1, -.3), f(0, m.y1, -.3), f(0, m.y1 + m.par, -.3), f(f.L, m.y1 + m.par, -.3), '#bdbbb3')
        if m.top: flat(m.roof, m.g, m.y1 + .02, m.rc)
def solar(P, y, t=.5): g = Polygon(P) if not hasattr(P, 'area') else P; flat('solar', g, y + t); walls('paint', g, y + t - .12, y + t, '#8f979b')
def ac(P, y, n=6, seed=1):                                    # 옥상 실외기: 네모 안에 줄지어
    x0, z0, x1, z1 = P.bounds; r = random.Random(seed); nx = max(1, round(n * (x1 - x0) / max(.1, (x1 - x0) + (z1 - z0)))); nz = max(1, round(n / nx))
    for i in range(nx):
        for j in range(nz): x, z = x0 + (i + .5) * (x1 - x0) / nx, z0 + (j + .5) * (z1 - z0) / nz; h = r.uniform(.9, 1.6); box('paint', W0, x - .55, x + .55, z - .4, z + .4, y, y + h, r.choice(['#c9ccca', '#dcdedb', '#b7bbb9'])); flat('paint', Point(x, z).buffer(.3, 2), y + h + .02, '#4a4f50')
def hut(g, y, h, c='#dcdad2', m='paint'): walls(m, g, y, y + h, c); flat('paint', g, y + h, c)
def hipr(g, y, ov, pitch, m='slate', gable=(), wm='brickD'):   # 네모(축에 맞춘) 지붕. gable: 박공으로 세울 끝('w','e','n','s')
    x0, z0, x1, z1 = g.bounds; a0, b0, a1, b1 = x0 - ov, z0 - ov, x1 + ov, z1 + ov; lx, lz = a1 - a0, b1 - b0; al = lx >= lz; h = (lz if al else lx) / 2 * pitch; hw = (lz if al else lx) / 2; t = tsz(m)
    if al: cz = (b0 + b1) / 2; r0, r1 = a0 + (0 if 'w' in gable else hw), a1 - (0 if 'e' in gable else hw); E = [(a0, b1), (a1, b1), (a1, b0), (a0, b0)]; R0, R1 = (r0, cz), (r1, cz); F = [(E[0], E[1], R1, R0), (E[1], E[2], R1, R1), (E[2], E[3], R0, R1), (E[3], E[0], R0, R0)]
    else: cx = (a0 + a1) / 2; r0, r1 = b0 + (0 if 'n' in gable else hw), b1 - (0 if 's' in gable else hw); E = [(a0, b1), (a1, b1), (a1, b0), (a0, b0)]; R0, R1 = (cx, r1), (cx, r0); F = [(E[0], E[1], R0, R0), (E[1], E[2], R1, R0), (E[2], E[3], R1, R1), (E[3], E[0], R0, R1)]
    for p, q, r, s_ in F:
        A_, B2, C_, D_ = [A(v[0], yy, v[1]) for v, yy in ((p, y), (q, y), (r, y + h), (s_, y + h))]; n = np.cross(B2 - A_, C_ - A_); vert = abs(n[1]) < 1e-6 * np.linalg.norm(n) + 1e-9
        if np.linalg.norm(C_ - D_) < .01: w = dist(p, q); (tri(wm if vert else m, A_, B2, C_, uv=((0, 0), (w / t[0], 0), (w / 2 / t[0], -hypot(hw, h) / t[1])))); vert and tri(wm, B2, A_, C_)
        else: L = dist(p, q); sl = hypot(hw, h) / t[1]; u0, u1 = dist(p, s_), 0; quad(m, A_, B2, C_, D_, '#ffffff', ((0, 0), (L / t[0], 0), ((L - (L - dist(r, s_)) / 2) / t[0], -sl), ((L - dist(r, s_)) / 2 / t[0], -sl)))
    for p, q in zip(E, E[1:] + E[:1]): quad('paint', A(p[0], y - .28, p[1]), A(q[0], y - .28, q[1]), A(q[0], y, q[1]), A(p[0], y, p[1]), '#e9e6dc')
    flat('paint', shapely.box(a0, b0, a1, b1), y - .28, '#d9d5ca', False); return h
def steps(f, u0, u1, y0, y1, o0, depth=.32, m='stone', rise=.16):           # 벽 앞 계단: y1(문)에서 y0으로 내려온다. o0 = 문 앞 바닥 끝
    n = max(1, ceil((y1 - y0) / rise))
    for i in range(n): yy = y1 - (i + 1) * (y1 - y0) / n; f.box(m, u0, u1, yy - .05 if i < n - 1 else y0 - .3, yy + (y1 - y0) / n, o0 + i * depth, o0 + (i + 1) * depth, '#ffffff', 'flrt')
def sign(s, a, b, y, h, col='#f2f2ee', dp=.12, k=KR, sp=0, off=.08, side=None): return text3(s, on_wall(a, b, y, off), h, dp, col, side or col, 'paint', k, sp, cap=.74 if k == KR else .7)
def railing(P, y, h=1.1, col='#e8eaea', n=2, step=2.):        # 난간: 꺾은선 P, y = 높이 또는 함수
    Q = resample(P, step); Y = [y(*q) if callable(y) else y for q in Q]
    for (p, a), (q, b) in zip(zip(Q, Y), zip(Q[1:], Y[1:])): [both('paint', (p[0], a + h * k / n - .05, p[1]), (q[0], b + h * k / n - .05, q[1]), (q[0], b + h * k / n, q[1]), (p[0], a + h * k / n, p[1]), col) for k in range(1, n + 1)]
    for p, a in zip(Q, Y): bar((p[0], a - .1, p[1]), (p[0], a + h, p[1]), .07, col, n=3)

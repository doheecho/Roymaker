# 청계벽산아파트 단지 GLB 만들기 — python3 build.py [출력.glb]
import sys, struct, json, random
from ground import *
import tex
R0 = random.Random(21); FH = 2.65
TX, CELL = tex.textures()
MASK = {'rail', 'fence', 'wfence', 'sign'}; TWO = MASK | {'canopyg'}
G = {}
def lin(c): c = c.lstrip('#'); c = c if len(c) == 6 else ''.join(q * 2 for q in c); return [(lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)(int(c[i:i + 2], 16) / 255) for i in (0, 2, 4)]
def quad(m, a, b, c, d, uv=None, col=None):
    x = (c[0] - a[0], c[1] - a[1], c[2] - a[2]); y = (d[0] - b[0], d[1] - b[1], d[2] - b[2]); n = (x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]); l = sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
    if l < 1e-6: return
    n = (n[0] / l, n[1] / l, n[2] / l)
    if uv is None:
        t = TX[m][1] if m in TX else (1, 1); w = dist(a, b) / t[0]; h = dist(b, c) / t[1]; uv = ((0, h), (w, h), (w, 0), (0, 0))
    s = G.setdefault(m, ([], [], [], [], [])); o = len(s[0]); s[0].extend((a, b, c, d)); s[1].extend((n,) * 4); s[2].extend(uv); s[3].extend((lin(col) if isinstance(col, str) else col or (1, 1, 1),) * 4); s[4].extend((o, o + 1, o + 2, o, o + 2, o + 3))
def tri(m, a, b, c, uv, col=None):
    x = np.subtract(b, a); y = np.subtract(c, a); n = np.cross(x, y); l = np.linalg.norm(n)
    if l < 1e-9: return
    s = G.setdefault(m, ([], [], [], [], [])); o = len(s[0]); s[0].extend((a, b, c)); s[1].extend((tuple(n / l),) * 3); s[2].extend(uv); s[3].extend((lin(col) if isinstance(col, str) else col or (1, 1, 1),) * 3); s[4].extend((o, o + 1, o + 2))
class Fr:                                              # 자리표: a 앞(동), b 오른쪽(남) — 모델 m
    def __init__(s, px, py, ang=ANG): s.o = (X(px), Z(py)); s.c, s.s = cos(ang), sin(ang); s.ang = ang
    def __call__(s, a, b, y): return (s.o[0] + a * s.c + b * s.s, y, s.o[1] - a * s.s + b * s.c)
    def sub(s, a, b, t=0): f = Fr(0, 0, s.ang + t); p = s(a, b, 0); f.o = (p[0], p[2]); return f
def box3(m, f, a0, a1, b0, b1, y0, y1, col=None, faces='nsewt', mt=None):
    p = f
    if 's' in faces: quad(m, p(a0, b1, y0), p(a1, b1, y0), p(a1, b1, y1), p(a0, b1, y1), None, col)
    if 'n' in faces: quad(m, p(a1, b0, y0), p(a0, b0, y0), p(a0, b0, y1), p(a1, b0, y1), None, col)
    if 'e' in faces: quad(m, p(a1, b1, y0), p(a1, b0, y0), p(a1, b0, y1), p(a1, b1, y1), None, col)
    if 'w' in faces: quad(m, p(a0, b0, y0), p(a0, b1, y0), p(a0, b1, y1), p(a0, b0, y1), None, col)
    if 't' in faces: quad(mt or m, p(a0, b1, y1), p(a1, b1, y1), p(a1, b0, y1), p(a0, b0, y1), None, col)
    if 'b' in faces: quad(m, p(a0, b0, y0), p(a1, b0, y0), p(a1, b1, y0), p(a0, b1, y0), None, col)
def bar(m, A_, B_, w, col=None):                       # 가는 막대(네모 단면)
    a, b = np.array(A_), np.array(B_); d = b - a; l = np.linalg.norm(d)
    if l < 1e-6: return
    d /= l; r = np.cross(d, (0, 1, 0)); n = np.linalg.norm(r); r = np.array((1, 0, 0)) if n < 1e-3 else r / n; v = np.cross(r, d); h = w / 2; q = [r * h + v * h, -r * h + v * h, -r * h - v * h, r * h - v * h]
    for i in range(4): p, s = q[i], q[(i + 1) % 4]; quad(m, tuple(a + p), tuple(a + s), tuple(b + s), tuple(b + p), None, col)
def cyl(m, x, z, y0, y1, r0, r1=None, n=8, col=None, cap=True):
    r1 = r0 if r1 is None else r1; P = lambda i, r, y: (x + cos(i * 2 * pi / n) * r, y, z - sin(i * 2 * pi / n) * r)
    for i in range(n):
        quad(m, P(i, r0, y0), P(i + 1, r0, y0), P(i + 1, r1, y1), P(i, r1, y1), None, col)
        if cap: tri(m, P(i, r1, y1), P(i + 1, r1, y1), (x, y1, z), ((0, 0),) * 3, col)
def sign(k, p0, p1, y0, y1, off=.05):                  # p0→p1 = 바깥에서 보아 왼→오른(모델 x,z)
    d = np.array(p1) - np.array(p0); d /= np.linalg.norm(d); n = (-d[1], d[0]); a, b = (p0[0] + n[0] * off, p0[1] + n[1] * off), (p1[0] + n[0] * off, p1[1] + n[1] * off); z = CELL[k]; u0, v0, u1, v1 = z[-4:]
    quad('sign' if len(z) == 4 else z[0], (a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
def decal(k, px, py, ang, w, l, dy=.05):               # 바닥 글씨. 가는 쪽 = ang(px, 라디안 화면 기준 오른쪽 0)
    c, s = cos(ang), sin(ang); u0, v0, u1, v1 = CELL[k]; f = lambda a, b: (lambda x, y: (X(x), Y(gh(x, y)) + dy, Z(y)))(px + (c * a - s * b) / K, py + (s * a + c * b) / K)
    quad('sign', f(-l / 2, -w / 2), f(-l / 2, w / 2), f(l / 2, w / 2), f(l / 2, -w / 2), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
# ════ 바닥 ════
def ground():
    TM = {'rampg': 'ramp'}
    for n, g, f, m in REG:
        m = TM.get(m, m); t = TX[m][1]; hs = [f(*p) for p in g.exterior.coords[:-1]]; flat = max(hs) - min(hs) < .01 and n != 'free'
        for q in ([g] if flat else cells(g, 14 if n in ('free', 'bank') else 18)):
            V, T = earcut(q)
            for a, b, c in T:
                P = [V[i] for i in (a, b, c)]
                if (P[1][0] - P[0][0]) * (P[2][1] - P[0][1]) - (P[1][1] - P[0][1]) * (P[2][0] - P[0][0]) > 0: P = [P[0], P[2], P[1]]
                Q = [(X(x), Y(f(x, y)), Z(y)) for x, y in P]
                tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q])
        # 옆 구역보다 높은 변 = 옹벽·연석
        for ri, ring in enumerate([g.exterior, *g.interiors]):
            P = list(ring.coords)
            if ri == 0 and not Polygon(P).exterior.is_ccw: P = P[::-1]
            elif ri and Polygon(P).exterior.is_ccw: P = P[::-1]
            run = 0
            for a, b in zip(P, P[1:]):                 # 화면 좌표(y 아래)에서 안쪽이 오른쪽
                L = hypot(b[0] - a[0], b[1] - a[1])
                if L < .05: continue
                k = max(1, ceil(L / 9)); nx, ny = (b[1] - a[1]) / L, -(b[0] - a[0]) / L
                for i in range(k):
                    p, q = [(a[0] + (b[0] - a[0]) * j / k, a[1] + (b[1] - a[1]) * j / k) for j in (i, i + 1)]; mx, my = (p[0] + q[0]) / 2 + nx * .9, (p[1] + q[1]) / 2 + ny * .9; dx, dy = (q[0] - p[0]) * .47, (q[1] - p[1]) * .47
                    if not SITE.contains(Point(mx, my)): h2 = [nat(mx - dx, my - dy) - .5, nat(mx + dx, my + dy) - .5]
                    else: h2 = [gh(mx - dx, my - dy), gh(mx + dx, my + dy)]
                    h1 = [f(*p), f(*q)]; e = max(h1[0] - h2[0], h1[1] - h2[1])
                    lo = [min(h1[j], h2[j]) - .25 for j in (0, 1)]; w = L / k * K; m2 = m if e < .1 else 'curb' if e < .8 else ('conc' if n in ('deck1', 'deck2', 'plaza', 'stripB', 'lotC', 'gate') or n.startswith('ramp') else 'stone'); t = TX[m2][1]
                    u0 = run / t[0]; u1 = (run + w) / t[0]; run += w; A_ = [(X(p[0]), Z(p[1])), (X(q[0]), Z(q[1]))]; yy = [Y(v) for v in (*lo, *h1)]
                    quad(m2, (A_[1][0], yy[1], A_[1][1]), (A_[0][0], yy[0], A_[0][1]), (A_[0][0], yy[2], A_[0][1]), (A_[1][0], yy[3], A_[1][1]), ((-u1, -yy[1] / t[1]), (-u0, -yy[0] / t[1]), (-u0, -yy[2] / t[1]), (-u1, -yy[3] / t[1])))
                    if e > 1.9 and n not in ('bank', 'free') and not n.startswith('st') and SITE.exterior.distance(Point(mx, my)) > 8 and matat(mx, my)[0] not in STAIRS:
                        r = [(X(z[0] - nx * 1.2), Z(z[1] - ny * 1.2)) for z in (p, q)]; h = 1.1; uu = (run - w) / 4, run / 4
                        quad('fence', (r[1][0], yy[3], r[1][1]), (r[0][0], yy[2], r[0][1]), (r[0][0], yy[2] + h, r[0][1]), (r[1][0], yy[3] + h, r[1][1]), ((uu[1], 1), (uu[0], 1), (uu[0], 0), (uu[1], 0)))
# ════ 아파트 ════
def face(m, P0, P1, y0, y1, u=(0, 1), fl=None, col=None):
    if fl is None: quad(m, (P0[0], y0, P0[1]), (P1[0], y0, P1[1]), (P1[0], y1, P1[1]), (P0[0], y1, P0[1]), None, col); return
    top, off = fl; v = lambda y: (top - y) / (4 * FH) + off / 4
    quad(m, (P0[0], y0, P0[1]), (P1[0], y0, P1[1]), (P1[0], y1, P1[1]), (P0[0], y1, P0[1]), ((u[0], v(y0)), (u[1], v(y0)), (u[1], v(y1)), (u[0], v(y1))), col)
PL = {'n_navy': '#46536f', 'n_dark': '#74737d', 'n_lite': '#c8cad4', 'n_gray': '#8d8d97', 'n_stair': '#a9abb4', 's_wall': '#eeeff2', 's_stair': '#f3f3f5', 's_plain': '#e8e9ed', 'corrL': '#c3c6cf', 'corrD': '#74757e', 'corrW': '#e2e3e6', 'c_blue': '#7389b9', 'c_sky': '#b3c4e0', 'c_white': '#eceef3', 'o_white': '#e9e8e6', 'o_beige': '#cbbeb6', 'o_gray': '#8f8b89', 's_balc': '#8b9093'}
def facade(P0, P1, y0, fl, cols, skip=()):             # cols = [(폭, 종류, 내민 길이)] 왼→오른
    P0, P1 = np.array(P0, float), np.array(P1, float); L = np.linalg.norm(P1 - P0); d = (P1 - P0) / L; n = np.array((-d[1], d[0])); W = sum(c[0] for c in cols); s = 0; top = y0 + fl * FH
    for w, k, pr in cols:
        w = w * L / W; a, b = P0 + d * s, P0 + d * (s + w); s += w; a2, b2 = a + n * pr, b + n * pr; off = R0.randrange(4); u = (0, 1)
        if k.startswith('corr'): u = (0, max(1, round(w / 3.2)))
        if k.startswith('c_'): u = (0, max(1, round(w / 6)))
        low = {'n_lite': 'n_base', 'corrL': 'corrD', 'n_gray': None}.get(k)
        if low: face(low, a2, b2, y0 - .9, y0 + 2 * FH, u, (top, off)); face(k, a2, b2, y0 + 2 * FH, top + .5, u, (top, off))
        else: face(k, a2, b2, y0 - .9, top + (.5 if pr > 0 else .1), u, (top, off))
        if pr > .02:
            c = PL[k]; face('paint', a, a2, y0 - .9, top + .5, col=c); face('paint', b2, b, y0 - .9, top + .5, col=c)
            quad('paint', (a2[0], top + .5, a2[1]), (b2[0], top + .5, b2[1]), (b[0], top + .5, b[1]), (a[0], top + .5, a[1]), None, c)
        if k == 's_balc' or k[0] == 'o' or k == 'n_gray':
            for i in range(fl):
                y = y0 + i * FH
                if k == 's_balc':
                    e = .42; q = [(a + n * e), (b + n * e)]; face('paint', q[0], q[1], y - .12, y + .3, col='#a9adb1' if i % 1 == 0 else '#777')
                    quad('paint', (q[0][0], y + .3, q[0][1]), (q[1][0], y + .3, q[1][1]), (b[0], y + .3, b[1]), (a[0], y + .3, a[1]), None, '#8b8f93'); quad('paint', (a[0], y - .12, a[1]), (b[0], y - .12, b[1]), (q[1][0], y - .12, q[1][1]), (q[0][0], y - .12, q[0][1]), None, '#6d7175')
                    q = [(a + n * .38), (b + n * .38)]; quad('rail', (q[0][0], y + .3, q[0][1]), (q[1][0], y + .3, q[1][1]), (q[1][0], y + 1.25, q[1][1]), (q[0][0], y + 1.25, q[0][1]), ((0, 1), (w / 4, 1), (w / 4, 0), (0, 0)))
                    if R0.random() < .8: ac(a + d * (w * R0.choice([.12, .5, .86])), d, n, y + .35, .42)
                elif k[0] == 'o':
                    a3, b3 = a2 + d * w * .06, a2 + d * w * .64; q = [a3 + n * .28, b3 + n * .28]; quad('rail', (q[0][0], y + .28, q[0][1]), (q[1][0], y + .28, q[1][1]), (q[1][0], y + 1.2, q[1][1]), (q[0][0], y + 1.2, q[0][1]), ((0, 1), (.7, 1), (.7, 0), (0, 0)))
                    quad('paint', (q[0][0], y + .28, q[0][1]), (q[1][0], y + .28, q[1][1]), (b3[0], y + .28, b3[1]), (a3[0], y + .28, a3[1]), None, '#8b8f93')
                    r = R0.random()
                    if r < .7: ac(a2 + d * w * R0.choice([.5, .8]), d, n, y + .3, .05)
                    if R0.random() < .24: t0, t1 = a3 + n * .34, b3 + n * .34; e = n * .5; quad('solar', (t0[0] + e[0], y + .2, t0[1] + e[1]), (t1[0] + e[0], y + .2, t1[1] + e[1]), (t1[0], y + 1.2, t1[1]), (t0[0], y + 1.2, t0[1]), ((0, 1), (1, 1), (1, 0), (0, 0)))
def ac(p, d, n, y, off):
    f = Fr(0, 0, 0); f.o = (p[0] + n[0] * off, p[1] + n[1] * off); f.c, f.s = d[0], -d[1]; box3('paint', f, -.42, .42, 0, .36, y, y + .66, '#dfe0de', 'sewtb'); quad('paint', f(-.3, .37, y + .08), f(.18, .37, y + .08), f(.18, .37, y + .58), f(-.3, .37, y + .58), None, '#8f9496')
def tower(f, a, b, y, sgn, col='#c4c7cf'):             # 옥탑: 앞쪽 높은 판(둥근 어깨) + 뒤 낮은 상자. sgn = 앞 방향(b)
    hw, h, r = 1.75, 5.4, .9; pr = [(-hw, 0), (hw, 0), (hw, h - r)] + [(hw - r + r * cos(t), h - r + r * sin(t)) for t in (.5, 1.05, pi / 2)] + [(-hw + r - r * sin(t), h - r + r * cos(t)) for t in (0, .5, 1.05, pi / 2)]
    b0, b1 = sorted((b, b - sgn * 2.4)); n = len(pr)
    for i in range(n): p, q = pr[i], pr[(i + 1) % n]; quad('paint', f(a + p[0], b1, y + p[1]), f(a + p[0], b0, y + p[1]), f(a + q[0], b0, y + q[1]), f(a + q[0], b1, y + q[1]), None, col)
    for i in range(1, n - 1): P = [pr[0], pr[i], pr[i + 1]]; tri('paint', *[f(a + p[0], b1, y + p[1]) for p in P], ((0, 0),) * 3, col); tri('paint', *[f(a + p[0], b0, y + p[1]) for p in P[::-1]], ((0, 0),) * 3, col)
    c0, c1 = sorted((b - sgn * 2.4, b - sgn * 7.2)); box3('paint', f, a - 1.7, a + 1.7, c0, c1, y, y + 3.1, '#b7bac2', mt='roofg')
    e = b + sgn * .03; g = lambda x0, x1, y0, y1, c: quad('paint', *([f(x0, e, y0), f(x1, e, y0), f(x1, e, y1), f(x0, e, y1)] if sgn > 0 else [f(x1, e, y0), f(x0, e, y0), f(x0, e, y1), f(x1, e, y1)]), None, c)
    g(a - .5, a + .5, y + 3.7, y + 4.4, '#eceef0'); g(a - .42, a - .04, y + 3.78, y + 4.32, '#4a5a60'); g(a + .04, a + .42, y + 3.78, y + 4.32, '#5b6d73')
def parapet(P, y, col='#dcdee4', h=.9):                # P = 바깥 둘레(모델 x,z), 화면에서 시계방향
    q = Polygon(P).buffer(-.35, join_style=2); I = list(q.exterior.coords)
    if q.exterior.is_ccw != Polygon(P).exterior.is_ccw: I = I[::-1]
    O = [min(P, key=lambda p: hypot(p[0] - i[0], p[1] - i[1])) for i in I[:-1]]; n = len(O)
    for k in range(n):
        a, b, c, d = O[k], O[(k + 1) % n], I[(k + 1) % n], I[k]
        if (b[0] - a[0]) * (d[1] - a[1]) - (b[1] - a[1]) * (d[0] - a[0]) < 0: a, b, c, d = b, a, d, c
        face('paint', b, a, y - .15, y + h, col=col); quad('paint', (a[0], y + h, a[1]), (d[0], y + h, d[1]), (c[0], y + h, c[1]), (b[0], y + h, b[1]), None, col); face('paint', d, c, y - .05, y + h, col='#9fa3a9')
def porch(f, a, b, sgn, yg, yf, key, dep=2.8, ramp=1):   # 박공 출입구. b = 벽, sgn = 바깥
    hw = 2.0; B_ = lambda d: b + sgn * d; W_ = '#eceef0'; yt = yf + 2.75
    lo, hi = sorted((B_(0), B_(dep))); box3('curb', f, a - hw, a + hw, lo, hi, yg - .3, yf)
    for s in (-1, 1): l2, h2 = sorted((B_(dep - .5), B_(dep))); box3('paint', f, a + s * (hw - .2) - .2, a + s * (hw - .2) + .2, l2, h2, yf, yt, W_, 'nsew')
    box3('paint', f, a - hw, a + hw, lo, hi, yt, yt + .55, W_, 'nsewb')
    F = lambda x, d, y: f(a + x * sgn, B_(d), y); r = hw + .35; yr = yt + .55
    for s, m in ((0, 0),): tri('paint', F(-hw, dep, yr), F(hw, dep, yr), F(0, dep, yr + .75), ((0, 0),) * 3, W_)
    quad('paint', F(-r, dep + .25, yr - .08), F(0, dep + .25, yr + .82), F(0, 0, yr + .82), F(-r, 0, yr - .08), None, '#5a5d63'); quad('paint', F(0, dep + .25, yr + .82), F(r, dep + .25, yr - .08), F(r, 0, yr - .08), F(0, 0, yr + .82), None, '#5a5d63')
    quad('paint', F(-1.3, .06, yf), F(1.3, .06, yf), F(1.3, .06, yf + 2.4), F(-1.3, .06, yf + 2.4), None, '#2c3438'); quad('paint', F(-.6, .09, yf + .05), F(.6, .09, yf + .05), F(.6, .09, yf + 2.2), F(-.6, .09, yf + 2.2), None, '#5f8287')
    p0, p1 = F(-1.25, dep, 0), F(1.25, dep, 0); sign(key, (p0[0], p0[2]), (p1[0], p1[2]), yt + .02, yt + .56)
    n = max(1, round((yf - yg) / .18))
    for i in range(n): d0 = dep + i * .32; l2, h2 = sorted((B_(d0), B_(d0 + .32))); box3('curb', f, a - 1.4, a + 1.4, l2, h2, yg - .2, yf - (i + 1) * (yf - yg) / (n + 1))
    if ramp and yf - yg > .4:                          # 옆으로 뻗는 흰 경사로
        for s in (ramp,):
            x0, x1 = hw, hw + 6.5; d0, d1 = dep - 1.5, dep - .1; g = lambda x, d, y: f(a + s * x, B_(d), y); o = s * sgn > 0; Q = lambda m, p, c: quad(m, *(p if o else p[::-1]), None, c)
            Q('curb', [g(x0, d1, yf), g(x1, d1, yg + .03), g(x1, d0, yg + .03), g(x0, d0, yf)], None); Q('paint', [g(x0, d1, yg - .2), g(x1, d1, yg - .2), g(x1, d1, yg + .35), g(x0, d1, yf + .35)], '#eceef0')
            for h in (.6, .95): bar('paint', g(x0, d1, yf + h), g(x1, d1, yg + h), .05, '#a9adaf')
            for t in (0, .33, .66, 1): bar('paint', g(x0 + (x1 - x0) * t, d1, yf + (yg - yf) * t), g(x0 + (x1 - x0) * t, d1, yf + (yg - yf) * t + .95), .05, '#a9adaf')
def chimney(x, z, y0, y1):
    q = Fr(0, 0, ANG); q.o = (x, z); box3('corrL', q, -1.05, 1.05, -1.05, 1.05, y0, y1, faces='nsew'); r0, r1 = 1.05, 1.9; P = lambda r, y: [q(-r, r, y), q(r, r, y), q(r, -r, y), q(-r, -r, y)]; a, b = P(r0, y1), P(r1, y1 + 1.3)
    for i in range(4): j = (i + 1) % 4; quad('paint', a[i], a[j], b[j], b[i], None, '#aeb1ba')
    box3('paint', q, -r1, r1, -r1, r1, y1 + 1.3, y1 + 1.9, '#b9bcc4'); cyl('paint', x, z, y1 + 1.9, y1 + 2.8, .8, col='#8a8d95')
    for i in range(4): j = (i + 1) % 4; c, d = P(r1 - .1, y1 + 1.9)[i], P(r1 - .1, y1 + 1.9)[j]; quad('rail', c, d, (d[0], d[1] + 1, d[2]), (c[0], c[1] + 1, c[2]), ((0, 1), (1, 1), (1, 0), (0, 0)))
def slab(k):
    c, L, W, fl, h = BLD[k]; L *= K; W *= K; f = Fr(*c); yg = Y(h); y0 = yg + (.45 if k in ('101', '102') else .9); top = y0 + fl * FH; n = 4 if k in ('106', '107') else 3; u = L / n / 2; ent = -1 if k in ('101', '102', '108') else 1
    q = lambda a, b: (lambda p: (p[0], p[2]))(f(a, b, 0))
    S = []; N = []; big = n == 3 and k != '108'; bw, ww, st = (.62, .2, 1.5) if big else (.68, .15, 1.35)
    for i in range(n):
        s0 = ('s_stair', .38) if ent > 0 else ('s_plain', .3); half = [(u * (1 - ww) - st, 's_balc', 0), (u * ww, 's_wall', .3)]; fin = (.35, 's_plain', .45)
        S += [fin, half[0], half[1], (2 * st, *s0), half[1], half[0], fin]
        o = 'n_navy' if i == 0 else 'n_dark'; e = 'n_navy' if i == n - 1 else 'n_dark'; mid = 'n_navy' if n == 3 and i == 1 else 'n_gray'; w = u - 1.4
        N += [(w * .34, o, 0), (w * .32, 'n_lite', .45), (w * .34, mid, .12), (2.8, 'n_stair', .7), (w * .34, mid, .12), (w * .32, 'n_lite', .45), (w * .34, e, 0)]
    facade(q(0, W), q(L, W), y0, fl, S); facade(q(L, 0), q(0, 0), y0, fl, N[::-1])
    # 옆벽
    for side in 'we':
        P0, P1 = (q(0, 0), q(0, W)) if side == 'w' else (q(L, W), q(L, 0)); navy = (k, side) in (('101', 'w'), ('103', 'w'), ('106', 'w'), ('107', 'w'), ('107', 'e'))
        a, b = np.array(P0), np.array(P1); d = (b - a) / W; at_ = lambda s: tuple(a + d * s)
        if navy:
            face('corrL', a, at_(W), y0 - .9, top + .1, (0, 4), (top, 0)); nn = np.array((-d[1], d[0])) * .04; o0, o1 = (3.0, W - .5) if side == 'w' else (.5, W - 3.0); face('paint', a + d * o0 + nn, a + d * o1 + nn, y0, top + .05, col='#3b475f')
            for j in range(4): x = (.9 + j * .5) if side == 'w' else W - .9 - j * .5; face('paint', a + d * (x - .13) + nn, a + d * (x + .13) + nn, y0, top + .05, col=('#eceef2', '#7d879b', '#d0d4dd', '#56627c')[j])
            for i in range(1, fl): y = y0 + i * FH; face('paint', a + d * o0 + nn * 1.6, a + d * o1 + nn * 1.6, y, y + .05, col='#28334a')
            m = (o0 + o1) / 2; full = (k, side) != ('107', 'w'); yn = top - 21 if full else top - 9
            if full: sign('cheong', at_(m - 1.5), at_(m + 1.5), top - 4, top - 2.3, .1); sign('byucksan', at_(m - .95), at_(m + .95), top - 17.5, top - 4.6, .1)
            sign('w' + k, at_(m - 1.6), at_(m + 1.6), yn, yn + 1.7, .1)
        else:
            facade(a, b, y0, fl, [(W * .2, 'corrL', 0), (W * .8, 'corrL', 0)]); nn = np.array((-d[1], d[0])) * .04; x = W * .2 if side == 'w' else W * .72; face('paint', a + d * x + nn, a + d * (x + .8) + nn, y0 + 2 * FH, top + .05, col='#8a8c97')
            for i in range(1, fl): y = y0 + i * FH; face('paint', a + nn * .7, b + nn * .7, y, y + .06, col='#8f929c')
            if k == '103' and side == 'w':
                sign('byucksan', at_(W * .55 - .95), at_(W * .55 + .95), top - 17.5, top - 4.6, .1); sign('k103', at_(W * .55 - 1.6), at_(W * .55 + 1.6), top - 20.5, top - 18.8, .1)
            else: m = W * (.3 if (k, side) == ('105', 'e') else .5); y = top - 8.5 if fl > 15 else top - 11; sign('k' + k, at_(m - 1.7), at_(m + 1.7), y, y + 1.8, .1)
    P = [q(0, 0), q(L, 0), q(L, W), q(0, W)]; r = [(p[0], top, p[1]) for p in (P[3], P[2], P[1], P[0])]; quad('roofg', *r); parapet(P, top)
    for i in range(n):
        a = u + 2 * u * i; tower(f, a, W + .2 if ent > 0 else -.4, top + .02, ent); porch(f, a, W + .35 if ent > 0 else -.65, ent, yg, y0, f'e{k}_{i if ent > 0 or True else i}', dep=2.2 if k in ('101', '102') else 2.8, ramp=0 if k in ('101', '102') else (1 if i % 2 == 0 else -1))
        if i % 2 == 0:
            for j in range(3): p = f(a - .8 + j * .7, (W - .8 if ent > 0 else .8), 0); cyl('paint', p[0], p[2], top + 5.2, top + 6.9, .16, col='#d9dbd8')
    if k == '105': p = f(L + 1.05, W / 2, 0); chimney(p[0], p[2], yg - .5, top + 14)
def ell(P, pts, fl, name):                              # ㄴ자 복도식(109·110)
    f = Fr(*P['c'], P['ang']); yg = Y(P['h']); y0 = yg + .9; top = y0 + fl * FH; V = [(p[0] * K, p[1] * K) for p in pts]; q = lambda p: (lambda r: (r[0], r[2]))(f(p[0], p[1], 0)); n = len(V)
    for i in range(n):
        p, r = V[i], V[(i + 1) % n]; L = hypot(r[0] - p[0], r[1] - p[1]); P0, P1 = q(r), q(p)
        if i in (0, 3): facade(P0, P1, y0, fl, [(L * .3, 'corrW', 0), (L * .12, 'corrD', .02), (L * .58, 'corrW', 0)]); t = np.array(P0) * .5 + np.array(P1) * .5; d = (np.array(P1) - np.array(P0)) / L; sign('k' + name, tuple(t - d * 1.7), tuple(t + d * 1.7), top - 9, top - 7.2, .12)
        elif i in (1, 2):
            m = max(2, round(L / 7)); cs = []
            for j in range(m): cs.append((L / m, ('c_blue', 'c_white', 'c_white', 'c_sky')[(j + i) % 4] if name == '110' else ('c_white', 'c_white', 'c_sky')[(j + i) % 3], 0))
            cs.insert(1 if i == 1 else m // 2, (3.4, 'corrD', 1.1)); cs.insert(len(cs) - 1, (2.4, 'corrL', .8)); facade(P0, P1, y0, fl, cs)
        else:
            m = round(L / 4.7); ks = {'109': ['o_beige', 'o_white', 'o_white', 'o_gray'], '110': ['o_white', 'o_white', 'o_beige', 'o_white']}[name]; cs = []
            for j in range(m):
                if j and j % 3 == 0: cs.append((.5, 's_plain', .4))
                cs.append((4.6, ks[(j // 3) % 4], 0))
            if name == '109' and i == 5: cs.insert(len(cs) - 5, (3.2, 'corrD', -.0))
            facade(P0, P1, y0, fl, cs)
    pl = Polygon([q(v) for v in V]); E, T = earcut(pl)
    for t in T:
        Q = [E[j] for j in t]
        if (Q[1][0] - Q[0][0]) * (Q[2][1] - Q[0][1]) - (Q[1][1] - Q[0][1]) * (Q[2][0] - Q[0][0]) > 0: Q = Q[::-1]
        tri('conc', *[(z[0], top, z[1]) for z in Q], [(z[0] / 8, z[1] / 8) for z in Q])
    parapet([q(v) for v in V], top); return f, yg, y0, top, V
def solar_field(f, a0, a1, b0, b1, y, along='a'):
    r = b0
    while r + 1.7 < b1: quad('solar', f(a0, r + 1.6, y + .5), f(a1, r + 1.6, y + .5), f(a1, r, y + 1.2), f(a0, r, y + 1.2), ((0, 1), ((a1 - a0) / 2, 1), ((a1 - a0) / 2, 0), (0, 0))); quad('paint', f(a1, r, y + .0), f(a0, r, y + .0), f(a0, r, y + 1.2), f(a1, r, y + 1.2), None, '#6f747a'); r += 1.75
def arch_door(f, a, b, sx, yg, yf, key):                # 서쪽(sx=-1: a 방향으로 나옴) 아치 출입구
    g = f.sub(a, b, pi / 2 if sx < 0 else -pi / 2)       # g: a축 = 벽을 따라, b축(+) = 바깥
    g = f.sub(a, b, -pi / 2) if sx < 0 else f.sub(a, b, pi / 2)
    box3('paint', g, -2.1, 2.1, 0, 1.6, yg - .3, yf + 3.4, '#c9cacd', 'nsewt'); quad('paint', g(-1.45, 1.63, yf), g(1.45, 1.63, yf), g(1.45, 1.63, yf + 2.0), g(-1.45, 1.63, yf + 2.0), None, '#2b3034')
    P = [(cos(t) * 1.45, 2.0 + sin(t) * .62) for t in np.linspace(0, pi, 9)]
    for i in range(8): tri('paint', g(P[i][0], 1.63, yf + P[i][1]), g(P[i + 1][0], 1.63, yf + P[i + 1][1]), g(0, 1.63, yf + 2.0), ((0, 0),) * 3, '#2b3034')
    p0, p1 = g(-1.3, 1.62, 0), g(1.3, 1.62, 0); sign(key, (p0[0], p0[2]), (p1[0], p1[2]), yf + 2.72, yf + 3.32); box3('curb', g, -1.6, 1.6, 1.6, 3.1, yg - .3, yf)
    n = max(1, round((yf - yg) / .18))
    for i in range(n): box3('curb', g, -1.6, 1.6, 3.1 + i * .32, 3.42 + i * .32, yg - .3, yf - (i + 1) * (yf - yg) / (n + 1))
def small(px, py, ang, L, W, y0, h, wall, roof='shingle', rise=1.4, eave=.6, col=None, wins=2, door=True): # 작은 건물(모임지붕)
    f = Fr(px, py, ang); a, b = L / 2, W / 2; box3(wall, f, -a, a, -b, b, y0 - .6, y0 + h, col, 'nsew'); e = eave; m = max(0, a - b); y = y0 + h
    box3('paint', f, -a - e, a + e, -b - e, b + e, y - .02, y + .22, '#e4e2dc', 'nsewb')
    A_ = [f(-a - e, b + e, y + .22), f(a + e, b + e, y + .22), f(a + e, -b - e, y + .22), f(-a - e, -b - e, y + .22)]; R1, R2 = f(m, 0, y + .22 + rise), f(-m, 0, y + .22 + rise)
    quad(roof, A_[0], A_[1], R1, R2); quad(roof, A_[2], A_[3], R2, R1); t = TX[roof][1]
    for p, q, r in ((A_[1], A_[2], R1), (A_[3], A_[0], R2)): w = dist(p, q) / t[0]; tri(roof, p, q, r, ((0, 1), (w, 1), (w / 2, 0)))
    fl = max(1, round(h / 3))
    for k in range(fl):
        yy = y0 + k * h / fl + .9
        for s in (1, -1):
            n = max(1, int(L / 3.4))
            for i in range(n):
                x = -a + (i + .5) * L / n
                if door and k == 0 and s == 1 and i == n // 2: P = [(x - .7, y0), (x + .7, y0 + 2.2)]; c = '#3a4347'
                else: P = [(x - .8, yy), (x + .8, yy + 1.35)]; c = '#5c8288'
                for g, cc, o in ((.09, '#eceeec', .03), (0, c, .05)): b2 = s * (b + o); z = [f(P[0][0] - g, b2, P[0][1] - g), f(P[1][0] + g, b2, P[0][1] - g), f(P[1][0] + g, b2, P[1][1] + g), f(P[0][0] - g, b2, P[1][1] + g)]; quad('paint', *(z if s > 0 else [z[1], z[0], z[3], z[2]]), None, cc)
    return f
def flatb(P, y0, fl, wall='tile', roof='roofg', wcol='#3c5550', fh=3.3, awn=False):   # 평지붕 건물, P = px 둘레(시계방향)
    y1 = y0 + fl * fh; Q = [(X(p[0]), Z(p[1])) for p in P]; n = len(Q)
    for i in range(n):
        p, q = np.array(Q[(i + 1) % n]), np.array(Q[i]); face(wall, p, q, y0 - 1.5, y1); L = np.linalg.norm(q - p); d = (q - p) / L; nn = np.array((-d[1], d[0])); m = int(L / 4.2)
        for k in range(fl):
            for j in range(m):
                a = p + d * ((j + .5) * L / m - .95); b = a + d * 1.9; y = y0 + k * fh + 1; face('paint', a - d * .08 + nn * .04, b + d * .08 + nn * .04, y - .08, y + 1.4, col='#e3e5e3'); face('paint', a + nn * .07, b + nn * .07, y, y + 1.32, col=wcol)
                if awn: c = nn * .6; quad('paint', (a[0] + c[0], y + 1.25, a[1] + c[1]), (b[0] + c[0], y + 1.25, b[1] + c[1]), (b[0], y + 1.6, b[1]), (a[0], y + 1.6, a[1]), None, '#5fae9f')
    E, T = earcut(Polygon(Q))
    for t in T:
        z = [E[j] for j in t]
        if (z[1][0] - z[0][0]) * (z[2][1] - z[0][1]) - (z[1][1] - z[0][1]) * (z[2][0] - z[0][0]) > 0: z = z[::-1]
        tri(roof, *[(v[0], y1, v[1]) for v in z], [(v[0] / 12, v[1] / 12) for v in z])
    parapet(Q, y1, '#d5d0ca', .8); return Q, y1
exec(open(os.path.join(HERE, 'props.py')).read())
M_ = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '../../models')   # 저장할 폴더
save(os.path.join(M_, 'place_청계벽산아파트.glb')); G.clear()
exec(open(os.path.join(HERE, 'shops.py')).read())                               # 상가 세 곳은 따로(간판 그림을 바꿔 끼울 수 있게)
save(os.path.join(M_, 'place_청계벽산상가.glb'), 'CheonggyeByucksanShops')
json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False)

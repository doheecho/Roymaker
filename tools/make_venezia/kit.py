# 면을 모아 GLB로 쓰는 작은 도구. 좌표: 모델 m (X, Y, Z 함수는 layout.py), 벽은 바깥에서 보아 왼(p) → 오른(q)
import numpy as np, io, json, struct
from math import *
from ground import *
import ground as GR, layout as LY, art, signart
from shapely.geometry.polygon import orient
TX = art.tex(); SG = signart.SG; PAGES, CELL = signart.atlas(); G = {}
lin = lambda c: tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))
def tri(m, a, b, c, uv=None, col=None):
    n = np.cross(np.subtract(b, a), np.subtract(c, a)); l = np.linalg.norm(n)
    if l < 1e-9: return
    g = G.setdefault(m, ([], [], [], [])); n = tuple(n / l); C = lin(col) if col else (1, 1, 1); uv = uv or ((0, 0),) * 3
    for p, t in zip((a, b, c), uv): g[0].append(p); g[1].append(n); g[2].append(t); g[3].append(C)
def quad(m, a, b, c, d, uv=None, col=None):              # 왼아래, 오른아래, 오른위, 왼위(앞에서 보아)
    uv = uv or ((0, 1), (1, 1), (1, 0), (0, 0)); tri(m, a, b, c, (uv[0], uv[1], uv[2]), col); tri(m, a, c, d, (uv[0], uv[2], uv[3]), col)
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
class Wall:                                              # raw 두 점. s = 왼쪽에서 잰 m, o = 앞으로 나온 m
    def __init__(w, p, q): w.p, w.q = np.array(p, float), np.array(q, float); w.L = float(np.hypot(*(w.q - w.p))) / S; w.u = (w.q - w.p) / S / max(w.L, 1e-9); w.n = np.array((-w.u[1], w.u[0]))
    def P(w, s, o, y): r = w.p + (w.u * s + w.n * o) * S; return (X(r[0]), y, Z(r[1]))
    def raw(w, s, o=0): r = w.p + (w.u * s + w.n * o) * S; return (float(r[0]), float(r[1]))
    def face(w, m, s0, s1, y0, y1, o=0, u0=0, col=None, fit=None, v0=None):      # fit=(가로 장수) 무늬를 딱 맞춤, v0 = 무늬 바닥 높이
        t = TX[m][1] if m in TX else (1, 1); ua, ub = (0, fit) if fit else ((u0 + s0) / t[0], (u0 + s1) / t[0]); vb = y0 if v0 is None else v0; quad(m, w.P(s0, o, y0), w.P(s1, o, y0), w.P(s1, o, y1), w.P(s0, o, y1), ((ua, 1 - (y0 - vb) / t[1]), (ub, 1 - (y0 - vb) / t[1]), (ub, 1 - (y1 - vb) / t[1]), (ua, 1 - (y1 - vb) / t[1])), col)
    def back(w, m, s0, s1, y0, y1, o=0, col=None): t = TX[m][1] if m in TX else (1, 1); quad(m, w.P(s1, o, y0), w.P(s0, o, y0), w.P(s0, o, y1), w.P(s1, o, y1), ((s1 / t[0], 1), (s0 / t[0], 1), (s0 / t[0], 1 - (y1 - y0) / t[1]), (s1 / t[0], 1 - (y1 - y0) / t[1])), col)
    def box(w, m, s0, s1, o0, o1, y0, y1, col=None, f='frltkb', m2=None):      # f 앞 r 오른 l 왼 t 위 b 밑 k 뒤
        A = lambda s, o, y: w.P(s, o, y); t = TX[m][1] if m in TX else (1, 1); h = (y1 - y0) / t[1]
        uv = lambda l: ((0, 1), (l / t[0], 1), (l / t[0], 1 - h), (0, 1 - h)); uu = lambda l, k: ((0, 0), (l / t[0], 0), (l / t[0], k / t[1]), (0, k / t[1]))
        if 'f' in f: quad(m, A(s0, o1, y0), A(s1, o1, y0), A(s1, o1, y1), A(s0, o1, y1), uv(s1 - s0), col)
        if 'k' in f: quad(m, A(s1, o0, y0), A(s0, o0, y0), A(s0, o0, y1), A(s1, o0, y1), uv(s1 - s0), col)
        if 'r' in f: quad(m, A(s1, o1, y0), A(s1, o0, y0), A(s1, o0, y1), A(s1, o1, y1), uv(o1 - o0), col)
        if 'l' in f: quad(m, A(s0, o0, y0), A(s0, o1, y0), A(s0, o1, y1), A(s0, o0, y1), uv(o1 - o0), col)
        if 't' in f: quad(m2 or m, A(s0, o1, y1), A(s1, o1, y1), A(s1, o0, y1), A(s0, o0, y1), uu(s1 - s0, o1 - o0), col)
        if 'b' in f: quad(m2 or m, A(s0, o0, y0), A(s1, o0, y0), A(s1, o1, y0), A(s0, o1, y0), uu(s1 - s0, o1 - o0), col)
def cw(p, ang, w): u = np.array((cos(ang), sin(ang))) * w * S / 2; return Wall(np.array(p) - u, np.array(p) + u)      # 가운데 p(raw), 앞면 가로 방향 ang(라디안, 0 = 남쪽을 봄), 폭 w
def post(m, p, ang, a, b, y0, y1, col=None, f='frltk', m2=None): w = cw(p, ang, a); w.box(m, 0, a, -b / 2, b / 2, y0, y1, col, f, m2)
def ring(g): return [tuple(q) for q in orient(Polygon(g.exterior), -1).exterior.coords]
def walls(g): P = ring(g); return [Wall(a, b) for a, b in zip(P, P[1:]) if dist(a, b) > .03]
def flat(m, g, y, col=None, down=False, cell=0):         # y: 숫자(모델 m) 또는 raw 점 배열 → m
    t = TX[m][1] if m in TX else (1, 1)
    for q0 in geoms(g, .004):
        for q in (cells(q0, cell) if cell else [q0]):
            V, T_ = earcut(q); H = np.full(len(V), y) if not callable(y) else y(V[:, 0], V[:, 1])
            for a, b, c in T_:
                if ((V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) - (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) < 0) != down: b, c = c, b
                Q = [(X(V[i][0]), float(H[i]), Z(V[i][1])) for i in (a, b, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q], col)
def cyl(m, p, y0, y1, r, r1=None, n=10, col=None, cap=True, bot=False):      # p raw, 반지름 m
    r1 = r if r1 is None else r1; x, z = X(p[0]), Z(p[1]); A = np.linspace(0, 2 * pi, n + 1); t = TX[m][1] if m in TX else (1, 1); f = lambda a, r_, y: (x + r_ * cos(a), y, z + r_ * sin(a))
    for i, (a, b) in enumerate(zip(A, A[1:])):
        l = r * (b - a) / t[0]; h = (y1 - y0) / t[1]; quad(m, f(b, r, y0), f(a, r, y0), f(a, r1, y1), f(b, r1, y1), ((-l * (i + 1), 1), (-l * i, 1), (-l * i, 1 - h), (-l * (i + 1), 1 - h)), col)
        if cap and r1 > .01: tri(m, (x, y1, z), f(b, r1, y1), f(a, r1, y1), None, col)
        if bot: tri(m, (x, y0, z), f(a, r, y0), f(b, r, y0), None, col)
def beam(m, a, b, w, h, col=None):                       # 모델 좌표 두 점을 잇는 각재(윗변 높이가 점 높이)
    a, b = np.array(a, float), np.array(b, float); d = b - a; u = np.array((-d[2], 0, d[0])); l = np.hypot(u[0], u[2])
    if l < 1e-6: return
    u = u / l * w / 2; k = np.array((0, h, 0)); L = np.linalg.norm(d); t = TX[m][1] if m in TX else (1, 1); q = L / t[0]; v = h / t[1]
    F = lambda p, s, y: tuple(p + s * u - y * k)
    quad(m, F(a, 1, 1), F(b, 1, 1), F(b, 1, 0), F(a, 1, 0), ((0, v), (q, v), (q, 0), (0, 0)), col); quad(m, F(b, -1, 1), F(a, -1, 1), F(a, -1, 0), F(b, -1, 0), ((0, v), (q, v), (q, 0), (0, 0)), col)
    quad(m, F(a, 1, 0), F(b, 1, 0), F(b, -1, 0), F(a, -1, 0), ((0, .2), (q, .2), (q, 0), (0, 0)), col); quad(m, F(a, -1, 1), F(b, -1, 1), F(b, 1, 1), F(a, 1, 1), ((0, .2), (q, .2), (q, 0), (0, 0)), col); quad(m, F(a, -1, 1), F(a, 1, 1), F(a, 1, 0), F(a, -1, 0), None, col); quad(m, F(b, 1, 1), F(b, -1, 1), F(b, -1, 0), F(b, 1, 0), None, col)
def fence(P, m, h, y, two=True):                         # P raw 점들, y(x,z) → m
    s = 0; t = TX[m][1]
    for a, b in zip(P, P[1:]):
        l = dist(a, b) / S; ya, yb_ = y(*a), y(*b); A, B = V3(a, ya), V3(b, yb_); C, D__ = V3(b, yb_ + h), V3(a, ya + h); uv = ((s / t[0], .999), ((s + l) / t[0], .999), ((s + l) / t[0], .001), (s / t[0], .001)); quad(m, A, B, C, D__, uv); two and quad(m, B, A, D__, C, (uv[1], uv[0], uv[3], uv[2])); s += l
def pts(l, step=4.0): n = max(1, ceil(l.length / step)); return [tuple(l.interpolate(l.length * i / n).coords[0]) for i in range(n + 1)]
_r = np.random.default_rng(8)
# ── 나무(게임 나무 규칙): 둥근 활엽수·꽃/단풍나무 = 20면 덩어리 2개, 소나무 = 옆 5면 원뿔 3단, 메타세쿼이아 = 원뿔 2단, 관목 = 20면 덩어리
_t = (1 + 5 ** .5) / 2; _l = hypot(1, _t); ICO = [((x * _t + y) / _l ** 2, (y * _t - x) / _l ** 2, z / _l) for x, y, z in ((-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1))]
ICF = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def blob(x, y, z, r, h, col, n=0):                       # (x, z) 모델 m, 밑 높이 y, 반지름 r, 키 h
    a = _r.uniform(0, 6); V = [(x + r * (p[0] * cos(a) - p[2] * sin(a)), y + h / 2 + h / 2 * p[1], z + r * (p[0] * sin(a) + p[2] * cos(a))) for p in ICO]; [tri('leaf', V[a_], V[b_], V[c_], None, col) for a_, b_, c_ in ICF]
def cone(x, y, z, r, h, col):
    A = np.linspace(0, 2 * pi, 6) + _r.uniform(0, 6); P = [(x + r * cos(a), y, z + r * sin(a)) for a in A]
    for p, q in zip(P, P[1:]): tri('leaf', q, p, (x, y + h, z), None, col)
    for i in (1, 2, 3): tri('leaf', P[0], P[i], P[i + 1], None, col)
GRN = ['#4f7a3a', '#5b8641', '#477036', '#638d47']; TREES_ = []
def tree(p, y, h=6, kind='o', gap=13.5):                 # 나무끼리 9m 넘게 띄운다
    if any(dist(p, q) < gap for q in TREES_): return
    TREES_.append(tuple(p)); x, z = X(p[0]), Z(p[1]); c = GRN[_r.integers(4)]
    if kind == 'p': c = ['#3f6a3c', '#466f3a', '#3a6238'][_r.integers(3)]; cyl('paint', p, y, y + h * .5, .2, .13, 6, '#8a5a3f', False); [cone(x, y + h * b, z, h * q, h * .3, c) for b, q in ((.38, .27), (.55, .22), (.72, .16))]
    elif kind == 'm': cyl('paint', p, y, y + h * .3, .16, .1, 6, '#7d5a43', False); cone(x, y + h * .2, z, h * .17, h * .5, c); cone(x, y + h * .5, z, h * .12, h * .5, c)
    else:
        if kind == 'r': c = ['#8c3b33', '#9a4438'][_r.integers(2)]
        cyl('paint', p, y, y + h * .45, .15, .1, 6, '#7c664f', False); blob(x, y + h * .32, z, h * .3, h * .6, c); blob(x + h * .15, y + h * .3, z - h * .1, h * .21, h * .42, c)
def hedge(P, w, h, y, col='#56803a'): [beam('ivy', (X(a[0]), y(*a) + h, Z(a[1])), (X(b[0]), y(*b) + h, Z(b[1])), w, h) for a, b in zip(P, P[1:])]
SQ = {}; PART = ['']
def sign(k, w, c, y0, o=.1, W_=None, H_=None, th=.14):   # 벽 w의 c(m)를 가운데로 간판 k. 바탕이 있으면 두께 있는 판
    bw, bh = W_ or SG[k]['w'], H_ or SG[k]['h']; w = w.at(c) if hasattr(w, 'at') else w; c = w.c0 if hasattr(w, 'c0') else c; q = w.P(c, o, y0); SQ.setdefault(k, []).append((q[0], y0, q[2], bw, bh, float(w.n[0]), float(w.n[1])))
    if SG[k]['bg']: w.box('paint', c - bw / 2 - .03, c + bw / 2 + .03, o - th, o - .012, y0 - .03, y0 + bh + .03, '#55524f', 'frltb')
# ── 이어진 벽 ── 꺾인 벽 여럿을 한 벽처럼 다룬다(s = 왼쪽 끝부터 잰 m)
class Run:
    def __init__(R, ws): R.ws = ws; R.s = np.concatenate([[0], np.cumsum([w.L for w in ws])]); R.L = float(R.s[-1])
    def cut(R, a, b):
        for w, s in zip(R.ws, R.s):
            p, q = max(0, a - s), min(w.L, b - s)
            if q - p > .002: yield w, p, q, s
    def at(R, c, L=8):                                   # c를 지나는 곧은 벽(간판용)
        i = int(np.clip(np.searchsorted(R.s, c) - 1, 0, len(R.ws) - 1)); w = R.ws[i]; m = w.p + w.u * S * (c - R.s[i]); v = Wall(m - w.u * S * L / 2, m + w.u * S * L / 2); v.c0 = L / 2; return v
    def P(R, c, o, y): w = R.at(c); return w.P(w.c0, o, y)
    def raw(R, c, o=0): w = R.at(c); return w.raw(w.c0, o)
    def face(R, m, a, b, y0, y1, o=0, u0=0, col=None, fit=None, v0=0): [w.face(m, p, q, y0, y1, o, s + u0, col, None, v0) for w, p, q, s in R.cut(a, b)]
    def box(R, m, a, b, o0, o1, y0, y1, col=None, f='frltkb', m2=None):
        for w, p, q, s in R.cut(a, b): w.box(m, p, q, o0, o1, y0, y1, col, ''.join(c for c in f if c not in 'rl' or (c == 'l' and s + p < a + .01) or (c == 'r' and s + q > b - .01)), m2)
def uvq(w, m, s0, s1, y0, y1, o, u):                     # 그림을 칸에 꼭 맞게(u = u0,v0,u1,v1)
    quad(m, w.P(s0, o, y0), w.P(s1, o, y0), w.P(s1, o, y1), w.P(s0, o, y1), ((u[0], u[3]), (u[2], u[3]), (u[2], u[1]), (u[0], u[1])))
def holed(R, m, a, b, y0, y1, H, o=0, col=None):         # 구멍 H = [(s0, s1, y0, y1)]를 뺀 벽
    xs = sorted({a, b, *[min(max(v, a), b) for h in H for v in h[:2]]})
    for p, q in zip(xs, xs[1:]):
        if q - p < .004: continue
        y = y0
        for h in sorted([h for h in H if h[0] < (p + q) / 2 < h[1]], key=lambda h: h[2]):
            if h[2] > y + .004: R.face(m, p, q, y, min(h[2], y1), o, 0, col)
            y = max(y, h[3])
        if y < y1 - .004: R.face(m, p, q, y, y1, o, 0, col)
def reveal(R, m, a, b, y0, y1, d, o=0, col=None, f='lrtb'):      # 구멍 안쪽 옆면(깊이 d)
    A = lambda s, k, y: R.P(s, o - k, y); q = lambda *p: quad(m, *p, ((0, .1), (.1, .1), (.1, 0), (0, 0)), col)
    'l' in f and q(A(a, 0, y0), A(a, d, y0), A(a, d, y1), A(a, 0, y1)); 'r' in f and q(A(b, d, y0), A(b, 0, y0), A(b, 0, y1), A(b, d, y1))
    if 'b' in f: [quad(m, w.P(p, o, y0), w.P(q_, o, y0), w.P(q_, o - d, y0), w.P(p, o - d, y0), None, col) for w, p, q_, s in R.cut(a, b)]
    if 't' in f: [quad(m, w.P(p, o - d, y1), w.P(q_, o - d, y1), w.P(q_, o, y1), w.P(p, o, y1), None, col) for w, p, q_, s in R.cut(a, b)]
def frame(R, a, b, y0, y1, nx, ys=(), o=0, d=.08, t=.06, col='#c9ccce', edge=True):      # 창살: 세로 nx칸, 가로 살 높이 ys(0~1)
    xs = np.linspace(a, b, nx + 1); xs = xs if edge else xs[1:-1]
    for i, x in enumerate(xs): e = t / 2; x0 = min(max(x - e, a), b - t); R.box('paint', x0, x0 + t, o, o + d, y0, y1, col, 'frl')
    for v in [*((0, 1) if edge else ()), *ys]: y = y0 + (y1 - y0) * v; y = min(max(y - t / 2, y0), y1 - t); R.box('paint', a, b, o, o + d * .9, y, y + t, col, 'ftb')
def glass(R, m, a, b, y0, y1, nx, ys=(), d=.18, o=0, col='#c9ccce', t=.06, rv=None, fd=.08): reveal(R, rv or 'paint', a, b, y0, y1, d, o, None if rv else col); R.face(m, a, b, y0, y1, o - d); frame(R, a, b, y0, y1, nx, ys, o - d, fd, t, col)
def louver(R, a, b, y0, y1, o=0, pit=.17, dp=.13, col='#a7abac', back='#4a4c4d', fr=None, nx=0):      # 기운 가로살을 하나하나 만든다
    R.face('paint', a, b, y0, y1, o - .02, 0, back); n = max(1, round((y1 - y0) / pit)); h = (y1 - y0) / n
    for i in range(n):
        for w, p, q, s in R.cut(a, b): y = y0 + i * h; quad('paint', w.P(p, o + dp, y + h * .12), w.P(q, o + dp, y + h * .12), w.P(q, o, y + h * .8), w.P(p, o, y + h * .8), None, col); quad('paint', w.P(p, o + dp, y + h * .12 - .03), w.P(q, o + dp, y + h * .12 - .03), w.P(q, o + dp, y + h * .12), w.P(p, o + dp, y + h * .12), None, '#d4d7d8')
    nx and [R.box('paint', x - .04, x + .04, o, o + dp + .03, y0, y1, fr or '#c9ccce', 'frl') for x in np.linspace(a, b, nx + 1)[1:-1]]
def rail(P, y, h=1.0, n=6, sp=2.0, col='#c9cdcf', r=.025, post_=.05):      # 은색 가로줄 난간. y(x, z) → m
    for a, b in zip(P, P[1:]):
        A, B = V3(a, y(*a)), V3(b, y(*b)); up = lambda p, v: (p[0], p[1] + v, p[2]); beam('paint', up(A, h), up(B, h), .06, .06, col); [beam('paint', up(A, h * (i + .6) / n), up(B, h * (i + .6) / n), r, r, col) for i in range(n - 1)]; k = max(1, round(dist(a, b) / S / sp)); [beam('paint', up(tuple(np.array(A) + (np.array(B) - A) * i / k + (0, 0, 0)), h), tuple(np.array(up(tuple(np.array(A) + (np.array(B) - A) * i / k), h)) + (.001, 0, post_)), post_, h, col) for i in range(k)]
def vrail(R, a, b, y0, h=1.0, o=0, pit=.14, col='#c9cdcf'): [R.box('paint', x - .012, x + .012, o - .012, o + .012, y0, y0 + h, col, 'frl') for x in np.arange(a, b, pit)]; R.box('paint', a, b, o - .03, o + .03, y0 + h, y0 + h + .06, col, 'ftkb'); R.box('paint', a, b, o - .02, o + .02, y0 + .06, y0 + .1, col, 'ftk')
def spans(a, b, w): n = max(1, round((b - a) / w)); return [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
# ── 입체 글자 ── 글꼴 윤곽을 그대로 두께 있게 세운다
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
_fo = {}
def glyphs(k, t):                                        # → [(Polygon, …)], 전체 폭(글자 키 1 기준)
    f = _fo.setdefault(k, TTFont(signart.path(k))); gs, cm_, u = f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm; x = 0; o = []
    for ch in t:
        g = gs[cm_.get(ord(ch), '.notdef')]; pen = DecomposingRecordingPen(gs); g.draw(pen); C = []; cur = None
        for op, a in pen.value:
            if op == 'moveTo': C.append([a[0]]); cur = a[0]
            elif op == 'lineTo': C[-1].append(a[0]); cur = a[0]
            elif op == 'qCurveTo':
                Q = list(a); on = [cur]; P = []
                for i in range(len(Q) - 1): c = Q[i]; e = Q[-1] if i == len(Q) - 2 else ((Q[i][0] + Q[i + 1][0]) / 2, (Q[i][1] + Q[i + 1][1]) / 2); P += [tuple(bz(cur, e, c, v)) for v in (.34, .67, 1)]; cur = e
                C[-1] += P or [Q[-1]]; cur = Q[-1]
            elif op == 'curveTo': p0, p1, p2, p3 = [np.array(v, float) for v in (cur, *a)]; C[-1] += [tuple((1 - v) ** 3 * p0 + 3 * (1 - v) ** 2 * v * p1 + 3 * (1 - v) * v * v * p2 + v ** 3 * p3) for v in (.25, .5, .75, 1)]; cur = a[-1]
        R_ = [Polygon(c) for c in C if len(c) > 2]; R_ = [(q.buffer(0), q.exterior.is_ccw) for q in R_ if q.area > 1]
        if R_:
            big = max(R_, key=lambda q: q[0].area)[1]; s_ = unary_union([q for q, c in R_ if c == big]).difference(unary_union([q for q, c in R_ if c != big])); o += [shapely.affinity.affine_transform(q, [1 / u, 0, 0, 1 / u, x / u, 0]).simplify(.004) for q in geoms(s_, 1)]
        x += g.width
    return o, x / u
def text3(w, t, f, c, y, h, d=.15, col='#ffffff', side=None, o=0, sp=0, fit=None):      # 벽 w의 c를 가운데로, 글자 키 h
    L = glyphs(f, t); gs, W_ = L; k = h if not fit else min(h, fit / W_); w = w.at(c) if hasattr(w, 'at') else w; c = w.c0 if hasattr(w, 'c0') else c; x0 = c - W_ * k / 2; side = side or '#b9bcbe'
    for g in gs:
        V, T_ = earcut(g); q = [w.P(x0 + p[0] * k, o + d, y + p[1] * k) for p in V]
        for a, b, c_ in T_:
            if (V[b][0] - V[a][0]) * (V[c_][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c_][0] - V[a][0]) < 0: b, c_ = c_, b
            tri('paint', q[a], q[b], q[c_], None, col)
        for r_ in (g.exterior, *g.interiors):
            P = list(orient(Polygon(r_), 1 if r_ is g.exterior else -1).exterior.coords) if r_.is_ring else []
            hole = r_ is not g.exterior and not (r_.equals(g.exterior))
            P = P if not hole else list(orient(Polygon(r_), -1).exterior.coords)
            for a, b in zip(P, P[1:]): quad('paint', w.P(x0 + a[0] * k, o, y + a[1] * k), w.P(x0 + b[0] * k, o, y + b[1] * k), w.P(x0 + b[0] * k, o + d, y + b[1] * k), w.P(x0 + a[0] * k, o + d, y + a[1] * k), None, side)
    return W_ * k
def _tx(im, kind):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True) if kind else im.convert('RGB').save(b, 'JPEG', quality=86); return b.getvalue(), 'image/png' if kind else 'image/jpeg'
def save(path, root, M=None, imgs=None):
    M = M if M is not None else G; J = dict(asset=dict(version='2.0', generator='make_venezia'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=root, children=[])], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[]); B = bytearray()
    def bv(d, tg=None):
        while len(B) % 4: B.append(0)
        J['bufferViews'].append({k: v for k, v in dict(buffer=0, byteOffset=len(B), byteLength=len(d), target=tg).items() if v is not None}); B.extend(d); return len(J['bufferViews']) - 1
    def acc(a, t): q = dict(bufferView=bv(a.astype('<f4').tobytes(), 34962), componentType=5126, count=len(a), type=t); t == 'VEC3' and q.update(min=[float(v) for v in a.min(0)], max=[float(v) for v in a.max(0)]); J['accessors'].append(q); return len(J['accessors']) - 1
    n = 0
    for m in sorted(M):
        P, N_, U, C = [np.array(v, np.float64) for v in M[m]]; mt = dict(name=m, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.88)); im = (imgs or {}).get(m) or (TX[m][0::2] if m in TX else None)
        if im: d, mi = _tx(*im); J['images'].append(dict(name=m, mimeType=mi, bufferView=bv(d))); J['textures'].append(dict(sampler=0, source=len(J['images']) - 1)); mt['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(J['textures']) - 1); im[1] == 1 and mt.update(alphaMode='MASK', alphaCutoff=.5); im[1] == 2 and mt.update(alphaMode='BLEND')
        if m in ('gl', 'gt', 'gd', 'gb', 'win', 'clr'): mt['pbrMetallicRoughness']['roughnessFactor'] = .35
        at = dict(POSITION=acc(P, 'VEC3'), NORMAL=acc(N_, 'VEC3'))
        if im: at['TEXCOORD_0'] = acc(U, 'VEC2')
        if m in ('paint', 'leaf') : at['COLOR_0'] = acc(C, 'VEC3')
        J['materials'].append(mt); J['meshes'].append(dict(name=m, primitives=[dict(attributes=at, material=len(J['materials']) - 1)])); J['nodes'].append(dict(name=m, mesh=len(J['meshes']) - 1)); J['nodes'][0]['children'].append(len(J['nodes']) - 1); n += len(P) // 3
    while len(B) % 4: B.append(0)
    J['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(J, ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x4E4942) + bytes(B)); print(os.path.basename(path), '삼각형', n, round((28 + len(j) + len(B)) / 1e6, 2), 'MB')

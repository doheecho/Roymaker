# 건물 벽 도구. 벽 틀 Fr(a, b): 밖에서 볼 때 왼쪽 a → 오른쪽 b. 좌표 (u 오른쪽, y 위, d 바깥)
import numpy as np, random
from mesh import Mesh, MAT, MATK, WIN, img
img('win')
def unit(v): v = np.asarray(v, float); return v / max(1e-9, np.hypot(*v))
class Fr:
    def __init__(s, M, a, b, y=0.): s.M, s.a, s.b, s.y = M, np.array(a, float), np.array(b, float), y; s.L = float(np.hypot(*(s.b - s.a))); s.u = unit(s.b - s.a); s.n = np.array((-s.u[1], s.u[0]))
    def p(s, u, y, d=0.): q = s.a + s.u * u + s.n * d; return (q[0], s.y + y, q[1])
    def q(s, m, u0, u1, y0, y1, d=0., col=None, uv=None):      # 바깥을 보는 네모
        if u1 - u0 < 1e-3 or y1 - y0 < 1e-3: return
        k = MATK(m)
        if uv is None and k: uv = ((u0 / k, -y0 / k), (u1 / k, -y0 / k), (u1 / k, -y1 / k), (u0 / k, -y1 / k))
        s.M.quad(m, s.p(u0, y0, d), s.p(u1, y0, d), s.p(u1, y1, d), s.p(u0, y1, d), uv=uv, col=col)
    def glass(s, kind, u0, u1, y0, y1, d=0., i=None, r=random): W = WIN[kind]; x0, v0, x1, v1 = W[(i if i is not None else r.randrange(99)) % len(W)]; s.q('win', u0, u1, y0, y1, d, uv=((x0, v1), (x1, v1), (x1, v0), (x0, v0)))
    def box(s, m, u0, u1, y0, y1, d0, d1, col=None, f='flrtb'):      # 벽에 붙은 상자. f 앞 l 왼 r 오른 t 위 b 밑 k 뒤
        P = s.p; M = s.M
        if 'f' in f: s.q(m, u0, u1, y0, y1, d1, col)
        if 'l' in f: M.quad(m, P(u0, y0, d0), P(u0, y0, d1), P(u0, y1, d1), P(u0, y1, d0), col=col)
        if 'r' in f: M.quad(m, P(u1, y0, d1), P(u1, y0, d0), P(u1, y1, d0), P(u1, y1, d1), col=col)
        if 't' in f: M.quad(m, P(u0, y1, d1), P(u1, y1, d1), P(u1, y1, d0), P(u0, y1, d0), col=col)
        if 'b' in f: M.quad(m, P(u0, y0, d0), P(u1, y0, d0), P(u1, y0, d1), P(u0, y0, d1), col=col)
        if 'k' in f: M.quad(m, P(u1, y0, d0), P(u0, y0, d0), P(u0, y1, d0), P(u1, y1, d0), col=col)
    def wall(s, m, u0, u1, y0, y1, holes=(), d=0., col=None):      # 구멍(창) 난 벽
        hs = [h for h in holes if h[1] > u0 + 1e-4 and h[0] < u1 - 1e-4 and h[3] > y0 + 1e-4 and h[2] < y1 - 1e-4]; Y = sorted({round(v, 4) for v in [y0, y1] + [max(y0, h[2]) for h in hs] + [min(y1, h[3]) for h in hs]})
        if not hs: return s.q(m, u0, u1, y0, y1, d, col)
        runs = {}                                         # 같은 모양의 가로줄을 세로로 이어 붙여 면 수를 줄인다
        for a, b in zip(Y, Y[1:]):
            c = (a + b) / 2; x = u0; row = sorted(h for h in hs if h[2] < c < h[3]); segs = []
            for h in row + [(u1, u1)]:
                if h[0] - x > 1e-3: segs.append((round(x, 4), round(h[0], 4)))
                x = max(x, h[1])
            new = {}
            for g in segs: new[g] = runs.pop(g, a)
            for g, a0 in runs.items(): s.q(m, g[0], g[1], a0, a, d, col)
            runs = new
        for g, a0 in runs.items(): s.q(m, g[0], g[1], a0, y1, d, col)
    def win(s, kind, u0, u1, y0, y1, rec=.22, d=0., rv='stg', i=None, r=random, rail=None, sill=None, rc=None):      # 안으로 들어간 창 + 안쪽 옆면. rail: glass(유리 난간)·bar(세로살)
        P, M = s.p, s.M; e = d - rec; c = rc or '#c9c4ba'
        for q in ((P(u0, y0, e), P(u0, y0, d), P(u0, y1, d), P(u0, y1, e)), (P(u1, y0, d), P(u1, y0, e), P(u1, y1, e), P(u1, y1, d)), (P(u0, y0, e), P(u1, y0, e), P(u1, y0, d), P(u0, y0, d)), (P(u0, y1, d), P(u1, y1, d), P(u1, y1, e), P(u0, y1, e))): M.quad('paint', *(q if 1 else q), col=c)
        s.glass(kind, u0, u1, y0, y1, e, i, r)
        if sill: s.box('paint', u0 - .06, u1 + .06, y0 - .1, y0, d, d + .08, sill, 'flrtb')
        if rail: s.rail(u0, u1, y0, .95, d + .02, rail)
    def rail(s, u0, u1, y, h, d, kind='glass', col='#5d6266', ends=0.):
        M, P = s.M, s.p; M.bar('metal', P(u0, y + h, d), P(u1, y + h, d), .028, col, 4)
        if kind == 'glass': s.M.quad('gls', P(u0, y + .05, d), P(u1, y + .05, d), P(u1, y + h - .03, d), P(u0, y + h - .03, d)); n = max(1, round((u1 - u0) / 1.5)); [M.bar('metal', P(u0 + (u1 - u0) * i / n, y, d), P(u0 + (u1 - u0) * i / n, y + h, d), .018, col, 3) for i in range(n + 1)]
        else: n = max(2, round((u1 - u0) / .26)); [M.bar('metal', P(u0 + (u1 - u0) * i / n, y, d), P(u0 + (u1 - u0) * i / n, y + h, d), .011, col, 3) for i in range(n + 1)]
        if ends:
            for u in (u0, u1): M.bar('metal', P(u, y + h, d), P(u, y + h, d - ends), .028, col, 4); M.quad('gls', P(u, y + .05, d), P(u, y + .05, d - ends), P(u, y + h - .03, d - ends), P(u, y + h - .03, d))
def num(F, s_, uc, y, h, d=.03):                         # 동 번호
    w = h * .62
    for i, c in enumerate(str(s_)): k = int(c); u = uc + (i - len(str(s_)) / 2) * w; F.q('digit', u - h * .09, u + w + h * .09, y, y + h, d, uv=((k / 10, 1), ((k + 1) / 10, 1), ((k + 1) / 10, 0), (k / 10, 0)))
import mapbox_earcut as ec
def flat(M, m, Q, y, up=True, col=None, holes=()):       # 수평 다각형. Q = [(x, z)…]
    rings = [list(map(tuple, Q))] + [list(map(tuple, h)) for h in holes]; V = np.array([p for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); t = ec.triangulate_float64(V, e).reshape(-1, 3); T = np.stack([V[:, 0], np.full(len(V), float(y)), V[:, 1]], 1)[t]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1]; b = n < 0 if up else n > 0; T[b] = T[b][:, ::-1]; M.tri(m, T.reshape(-1, 3), col=col)
def cw(Q): Q = [np.array(q, float) for q in Q]; a = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(Q, Q[1:] + Q[:1])); return Q if a < 0 else Q[::-1]      # 이 순서로 돌면 변마다 밖에서 볼 때 왼 → 오른쪽
def inset(Q, d):
    n = len(Q); o = []
    for i in range(n): a, b, c = np.array(Q[i - 1], float), np.array(Q[i], float), np.array(Q[(i + 1) % n], float); u, v = unit(b - a), unit(c - b); n1, n2 = np.array((-u[1], u[0])), np.array((-v[1], v[0])); k = d / max(.3, 1 + n1 @ n2); o.append(b - (n1 + n2) * k)
    return o
def ring(M, Q, y0, y1, m, col=None): [Fr(M, a, b).q(m, 0, np.hypot(*(np.array(b) - a)), y0, y1, 0, col) for a, b in zip(Q, list(Q[1:]) + [Q[0]])]
def slab(M, Q, y0, y1, m, top=None, col=None, under=True): ring(M, Q, y0, y1, m, col); flat(M, top or m, Q, y1, True, col); under and flat(M, m, Q, y0, False, col)
def parapet(M, Q, y, h, t, m, col=None, top='paint', tcol='#eceae4'):      # 지붕 둘레 낮은 벽
    I = inset(Q, t); ring(M, Q, y, y + h, m, col); ring(M, I[::-1], y, y + h, m, col); [M.quad(top, (a[0], y + h, a[1]), (b[0], y + h, b[1]), (d[0], y + h, d[1]), (c[0], y + h, c[1]), col=tcol) for a, b, c, d in zip(Q, list(Q[1:]) + [Q[0]], I, list(I[1:]) + [I[0]])]
def ibox(M, c, u, hx, hz, y0, y1, m, col=None, top=None):      # 돌려 놓은 상자(가운데, 방향)
    u = unit(u); v = np.array((-u[1], u[0])); c = np.array(c, float); slab(M, cw([c - u * hx - v * hz, c + u * hx - v * hz, c + u * hx + v * hz, c - u * hx + v * hz]), y0, y1, m, top, col, False)
def gable(M, Q, y, h, m, over=.5, eave='paint', ecol='#8c8f94', hip=0.):      # 네모 윤곽 위 모임/박공 지붕. 긴 변 쪽으로 용마루
    Q = inset(Q, -over); a, b, c, d = Q
    if np.hypot(*(b - a)) < np.hypot(*(c - b)): a, b, c, d = b, c, d, a
    L = np.hypot(*(b - a)); k = hip / L; r0, r1 = (a + d) / 2 + (b - a) * k, (b + c) / 2 - (b - a) * k; V = lambda p, y_: (p[0], y_, p[1]); K = MATK(m); sl = np.hypot(np.hypot(*(d - a)) / 2, h) / K; l = L / K
    M.quad(m, V(a, y), V(b, y), V(r1, y + h), V(r0, y + h), uv=((0, sl), (l, sl), (l - k * l, 0), (k * l, 0))); M.quad(m, V(c, y), V(d, y), V(r0, y + h), V(r1, y + h), uv=((0, sl), (l, sl), (l - k * l, 0), (k * l, 0))); w = np.hypot(*(d - a)) / K
    for p, q, r in ((b, c, r1), (d, a, r0)): M.tri(m, [V(p, y), V(q, y), V(r, y + h)], uv=[(0, sl), (w, sl), (w / 2, 0)])
    flat(M, eave, Q, y - .02, False, ecol); [Fr(M, p, q).q(eave, 0, np.hypot(*(q - p)), y - .22, y + .02, 0, ecol) for p, q in ((a, b), (b, c), (c, d), (d, a))]; flat(M, eave, Q, y - .22, False, ecol)

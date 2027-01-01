# 모양 도구. V(x, z, h) = raw → 모델 m. 국립극장 build.py의 도구를 옮겨 다듬었다
from ground import *
from mtex import Mesh, MAT, SA
M, B, F, H_, G, E_ = (Mesh() for _ in range(6))                 # 땅·시설 · 본관 · 숲 · 한글박물관 · 간판 · 야외 유물과 정자
V = lambda x, z, h: (X(x), h / S, Z(z)); rnd = np.random.RandomState(27); vf = lambda f, p: f(p[:, 0], p[:, 1])
def flat(m, poly, f, s=6., col=None, up=True, T=None):
    T = T or M
    for c in (cells(poly, s) if s else geoms(poly, .01)):
        v, t = tris(c); h = vf(f, v); P = np.stack([X(v[:, 0]), h / S, Z(v[:, 1])], 1)[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; b = n < 0 if up else n > 0; P[b] = P[b][:, ::-1]; T.tri(m, P.reshape(-1, 3), col=col)
def edge(g, s=3.):                                      # 바깥선을 잘게: (점, 다음 점, 바깥 법선)
    for j_, r in enumerate([g.exterior] + list(g.interiors)):
        c = np.array(r.coords); ccw = r.is_ccw if j_ == 0 else not r.is_ccw
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a))
            if L < .02: continue
            u = (b - a) / L; o = np.array((u[1], -u[0])) * (1 if ccw else -1); k = max(1, ceil(L / s))
            for i in range(k): yield a + (b - a) * i / k, a + (b - a) * (i + 1) / k, o
def npts(L, st): l = LineString(L) if isinstance(L, list) else L; n = max(1, round(l.length / st)); return [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]
def wall(L, h, w=1., f=None, m='gslab', st=6., T=None, down=.4, col=None):      # 담: h·w는 m
    T = T or M; f = f or gha; P = npts(L, st)
    for a, b in zip(P, P[1:]): u = b - a; c = (a + b) / 2; y0, y1 = float(f(*a)[0]) / S, float(f(*b)[0]) / S; T.box(m, (X(c[0]), Z(c[1])), u, np.hypot(*u) / 2 / S + .02, w / 2, min(y0, y1) - down, y0 + h, y1b=y1 + h, col=col)
def rail(L, h=1.1, f=None, col='#c9ccce', st=4., T=None, glass=False):      # 난간(m)
    T = T or M; f = f or gha; P = npts(L, st); Y = [float(f(*p)[0]) / S for p in P]; Q = [(X(p[0]), Z(p[1])) for p in P]; A = lambda i, d: (Q[i][0], Y[i] + d, Q[i][1])
    for i in range(len(P)): T.bar('paint', A(i, -.1), A(i, h), .03, col, 4)
    for i in range(len(P) - 1):
        T.bar('paint', A(i, h), A(i + 1, h), .035, col, 4)
        if glass: T.quad('glassr', A(i, .1), A(i + 1, .1), A(i + 1, h - .05), A(i, h - .05))
        else: T.bar('paint', A(i, h * .5), A(i + 1, h * .5), .022, col, 4)
def prism(T, poly, y0, y1, side, top=None, col=None, tcol=None, cap=True, inset=0):      # 세운 기둥꼴. 높이는 raw
    poly = shapely.geometry.polygon.orient(poly)
    for r in [poly.exterior] + list(poly.interiors):
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a)) / S
            if L < .02: continue
            k = MAT[side][1]; T.quad(side, V(*b, y0), V(*a, y0), V(*a, y1), V(*b, y1), uv=None if not k else ((0, 0), (L / k, 0), (L / k, -(y1 - y0) / S / k), (0, -(y1 - y0) / S / k)), col=col)
    if cap: flat(top or side, poly, C(y1), 0, tcol, T=T)
def parapet(T, poly, y, h=.9, w=.45, m='wallst', col=None):      # 지붕 난간벽: y raw, h·w m
    for r in [poly.exterior] + list(poly.interiors):
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            u = b - a; L = np.hypot(*u)
            if L < .5: continue
            n = np.array((-u[1], u[0])) / L; q = (a + b) / 2; q = q + n * w / 2 * S if poly.contains(Point(q + n * .3)) else q - n * w / 2 * S; T.box(m, (X(q[0]), Z(q[1])), u, L / 2 / S, w / 2, y / S - .1, y / S + h, col=col)
class Side:                                             # 벽면: a→b를 바깥에서 볼 때 왼→오른쪽. s·d·y는 m (d: 바깥쪽 +, y: y0에서 잰 높이)
    def __init__(s, a, b, y0, T): s.a, s.b = np.array(a, float), np.array(b, float); v = s.b - s.a; s.L = np.hypot(*v) / S; s.u = v / np.hypot(*v); s.o = np.array((-s.u[1], s.u[0])); s.y0 = y0; s.T = T
    def xz(s, q, d=0.): return s.a + s.u * q * S + s.o * d * S
    def p(s, q, d, y): return V(*s.xz(q, d), s.y0 + y * S)
    def quad(s, m, *q, col=None, uv=None, T=None): (T or s.T).quad(m, *[s.p(*k) for k in q], uv=uv, col=col)
    def face(s, m, s0, s1, d, y0, y1, col=None, uv=None, T=None):
        k = MAT[m][1]
        if uv is None and k: uv = ((s0 / k, -y0 / k), (s1 / k, -y0 / k), (s1 / k, -y1 / k), (s0 / k, -y1 / k))
        elif uv is None: uv = ((0, 1), (1, 1), (1, 0), (0, 0))
        s.quad(m, (s0, d, y0), (s1, d, y0), (s1, d, y1), (s0, d, y1), col=col, uv=uv, T=T)
    def box(s, m, s0, s1, d0, d1, y0, y1, col=None, back=False, T=None):
        s.face(m, s0, s1, d1, y0, y1, col, T=T); q = lambda *k: s.quad(m, *k, col=col, T=T); q((s0, d0, y0), (s0, d1, y0), (s0, d1, y1), (s0, d0, y1)); q((s1, d1, y0), (s1, d0, y0), (s1, d0, y1), (s1, d1, y1)); q((s0, d1, y1), (s1, d1, y1), (s1, d0, y1), (s0, d0, y1)); q((s0, d0, y0), (s1, d0, y0), (s1, d1, y0), (s0, d1, y0))
        if back: q((s1, d0, y0), (s0, d0, y0), (s0, d0, y1), (s1, d0, y1))
    def sign(s, k, c, d, y, h, n=3, th=.08, w=None):    # 두께가 있는 글자
        w = w or h * SA[k]
        for i in range(n): e = d + th * i / max(1, n - 1); G.quad(k, s.p(c - w / 2, e, y), s.p(c + w / 2, e, y), s.p(c + w / 2, e, y + h), s.p(c - w / 2, e, y + h), uv=((0, 1), (1, 1), (1, 0), (0, 0)), col=None if i == n - 1 else '#8f8b84')
    def grid(s, s0, s1, d, y0, y1, nx, ny, col='#3f5656', t=.06, e=.1):      # 창살
        for i in range(nx + 1): q = s0 + (s1 - s0) * i / nx; s.box('paint', q - t / 2, q + t / 2, d, d + e, y0, y1, col)
        for j in range(ny + 1): q = y0 + (y1 - y0) * j / ny; s.box('paint', s0, s1, d, d + e * 1.3, q - t / 2, q + t / 2, col)
def outward(a, b, inside):                              # 바깥이 inside 반대쪽이 되도록 차례를 맞춘 Side 끝점
    a, b = np.array(a, float), np.array(b, float); v = b - a; o = np.array((-v[1], v[0])); return (a, b) if o @ ((a + b) / 2 - np.array(inside)) > 0 else (b, a)
def kroof(T, c, n, re, ye, yt, rot, mat, depth=.34, lift=.55, pw=1.75, bw=None, ridge='#54585e', soff='#2f7a60'):      # 모임지붕: 네모·여덟모. c raw, re 처마 꼭짓점까지 m, ye·yt raw
    cx, cz = X(c[0]), Z(c[1]); ye, yt = ye / S, yt / S; rn, sn = 7, 8; A = [rot + 2 * pi * i / n for i in range(n + 1)]; cr = [(cos(t), sin(t)) for t in A]
    def P(i, r, s): a, b = np.array(cr[i]), np.array(cr[i + 1]); q = (a + (b - a) * s) * re * (1 - r) * (1 + .035 * abs(2 * s - 1) ** 3 * (1 - r)); return (cx + q[0], ye + (yt - ye) * r ** pw + lift * abs(2 * s - 1) ** 2.6 * (1 - r) ** 2, cz + q[1])
    wd = 2 * re * sin(pi / n); k = MAT[mat][1]
    for i in range(n):
        for a in range(rn):
            for b in range(sn):
                r0, r1, s0, s1 = a / rn, (a + 1) / rn, b / sn, (b + 1) / sn; r1 = min(r1, .985); uv = lambda r, s: ((s - .5) * wd * (1 - r) / k, r * re * 1.1 / k); T.quad(mat, P(i, r0, s1), P(i, r0, s0), P(i, r1, s0), P(i, r1, s1), uv=(uv(r0, s1), uv(r0, s0), uv(r1, s0), uv(r1, s1)))
        for b in range(sn):                             # 처마 두께와 밑면(서까래)
            s0, s1 = b / sn, (b + 1) / sn; p0, p1 = np.array(P(i, 0, s0)), np.array(P(i, 0, s1)); dn = np.array((0, depth, 0)); T.quad('paint', p1 - dn, p0 - dn, p0, p1, col='#8d3b2c'); ib = bw or re * .62; q0, q1 = [np.array((cx + (np.array(cr[i]) + (np.array(cr[i + 1]) - cr[i]) * s)[0] * ib, ye - depth + .1, cz + (np.array(cr[i]) + (np.array(cr[i + 1]) - cr[i]) * s)[1] * ib)) for s in (s0, s1)]; T.quad('dan', p0 - dn, p1 - dn, q1, q0, uv=((s0 * 3, 1), (s1 * 3, 1), (s1 * 3, 0), (s0 * 3, 0)))
        R_ = [np.array(P(i, r, 0)) + (0, .1, 0) for r in np.linspace(0, .97, 9)]; [T.bar('paint', a, b, .15, ridge, 6) for a, b in zip(R_, R_[1:])]
def lathe(T, m, c, prof, n=24, col=None, a0=0., a1=2 * pi):      # 돌림꼴: prof [(반지름 m, 높이 raw)...] 아래→위
    th = np.linspace(a0, a1, n + 1); cx, cz = X(c[0]), Z(c[1]); k = MAT[m][1] or 1; v = 0
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        dv = np.hypot(r1 - r0, (y1 - y0) / S); rm = max(r0, r1)
        for a, b in zip(th, th[1:]): q = lambda r, y, t: (cx + r * cos(t), y / S, cz + r * sin(t)); T.quad(m, q(r0, y0, b), q(r0, y0, a), q(r1, y1, a), q(r1, y1, b), uv=((-b * rm / k, -v / k), (-a * rm / k, -v / k), (-a * rm / k, -(v + dv) / k), (-b * rm / k, -(v + dv) / k)), col=col)
        v += dv
def sq(T, c, u, hw, y0, y1, hw1=None, m='gran', col=None):      # 네모 돌 한 단: 가운데 raw, 반폭 m, 높이 m
    if hw1 is None: return T.box(m, (X(c[0]), Z(c[1])), u, hw, hw, y0, y1, col=col)
    u = np.array(u, float) / np.hypot(*u); v = np.array((-u[1], u[0])); cc = np.array((X(c[0]), Z(c[1]))); q = lambda h, y: [(*(cc + u * a * h + v * b * h), y) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; P, Q = q(hw, y0), q(hw1, y1); f = lambda p: (p[0], p[2], p[1])
    for i in range(4): j = (i + 1) % 4; T.quad(m, f(P[j]), f(P[i]), f(Q[i]), f(Q[j]), col=col)
    T.quad(m, f(Q[3]), f(Q[2]), f(Q[1]), f(Q[0]), col=col)
def pine(T, x, z, k=1., s=0):                           # 소나무: 원뿔 3단
    y = gh(x, z) / S; h = 9.4 * k; c = (X(x), Z(z)); T.bar('paint', (c[0], y - .4, c[1]), (c[0], y + h * .46, c[1]), .17 * k, '#8a5b41', 4)
    for i, (a0, a1, r) in enumerate(((.34, .66, 2.3), (.52, .84, 1.8), (.7, 1.04, 1.2))): T.cone5((c[0], y + h * a0, c[1]), r * k, h * (a1 - a0), ('#4a7040', '#52793f', '#446a3c')[s % 3], s + i)
def leaf(T, x, z, k=1., col='#5f8a3c', s=0):            # 둥근 활엽수·단풍: 덩어리 2개
    y = gh(x, z); h = 8.2 * k * S; T.bar('paint', V(x, z, y - .5), V(x, z, y + h * .6), .16 * k, '#5b4a3c', 4); t = s * 2.4
    for i, (d, a, r) in enumerate(((0, .78, 2.5), (1.9, .58, 1.8))): T.ico(V(x + d * cos(t) * k, z + d * sin(t) * k, y + h * a), r * k, col, s * 5 + i)

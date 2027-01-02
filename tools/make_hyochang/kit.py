# 부품: 바닥 펴기, 벽·계단, 지역 좌표 틀(Fr), 기와집, 나무, 차, 가로등
from ground import *; import tex; from tex import MAT, AS; from mesh import Mesh
M, B, G, H_, F_ = Mesh(), Mesh(), Mesh(), Mesh(), Mesh()       # 공원 땅 · 운동장 · 기념관 · 묘역과 동상 · 나무
V = lambda x, z, h: (X(x), h / S, Z(z)); rnd = np.random.RandomState(21); vf = lambda f, p: f(p[:, 0], p[:, 1]); TXK = lambda m: MAT[m][1]
def flat(T, m, poly, f, s=6., col=None, up=True):
    for c in (cells(poly, s) if s else geoms(poly, .01)):
        v, t = tris(c); h = vf(f, v); P = np.stack([X(v[:, 0]), h / S, Z(v[:, 1])], 1)[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; b = n < 0 if up else n > 0; P[b] = P[b][:, ::-1]; T.tri(m, P.reshape(-1, 3), col=col)
def slices(poly, L, n, W=60):                           # 계단을 축 L을 따라 n칸으로
    o = []
    for i in range(n):
        s, e = L.length * i / n, L.length * (i + 1) / n; q = []
        for d in (s - (6 if i == 0 else 0), e + (6 if i == n - 1 else 0)):
            c = np.clip(d, .2, L.length - .2); a, b = [np.array(L.interpolate(c + k).coords[0]) for k in (-.2, .2)]; u = U_(b - a); p = (a + b) / 2 + u * (d - c); w = np.array((-u[1], u[0])) * W; q += [p - w, p + w] if len(q) == 0 else [p + w, p - w]
        o.append(poly.intersection(Polygon(q).buffer(0)))
    return o
def edge(g, s=3.):                                      # 바깥선을 잘게: (점, 다음 점, 바깥 법선)
    for j_, r in enumerate([g.exterior] + list(g.interiors)):
        c = np.array(r.coords); ccw = r.is_ccw if j_ == 0 else not r.is_ccw
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a))
            if L < .02: continue
            u = (b - a) / L; o = np.array((u[1], -u[0])) * (1 if ccw else -1); k = max(1, ceil(L / s))
            for i in range(k): yield a + (b - a) * i / k, a + (b - a) * (i + 1) / k, o
def strip(T, L, w, f, col=None, lift=.05, s=3., m='paint'):      # 바닥에 그은 띠
    l = LineString(L) if not hasattr(L, 'coords') else L; n = max(1, ceil(l.length / s)); P = [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; D_ = [P[min(i + 1, n)] - P[max(i - 1, 0)] for i in range(n + 1)]; Q = [np.array((-d[1], d[0])) / max(1e-6, np.hypot(*d)) * w / 2 for d in D_]
    for i in range(n): a, b = P[i], P[i + 1]; T.quad(m, *[V(*p, float(f(*p)[0]) + lift) for p in (a + Q[i], b + Q[i + 1], b - Q[i + 1], a - Q[i])], col=col) if up_(a + Q[i], b + Q[i + 1], a - Q[i]) else T.quad(m, *[V(*p, float(f(*p)[0]) + lift) for p in (a - Q[i], b - Q[i + 1], b + Q[i + 1], a + Q[i])], col=col)
def up_(a, b, c): return (b[1] - a[1]) * (c[0] - a[0]) - (b[0] - a[0]) * (c[1] - a[1]) > 0
class Fr:                                               # 지역 좌표: a = 앞에서 볼 때 오른쪽(m), b = 앞(m), y = 바닥에서 위(m)
    def __init__(s, c, f, y0, T): s.c, s.f, s.y0, s.T = np.array(c, float), U_(f), y0 / S, T; s.r = np.array((s.f[1], -s.f[0]))
    def xz(s, a, b): return s.c + (s.r * a + s.f * b) * S
    def p(s, a, b, y): q = s.xz(a, b); return (X(q[0]), s.y0 + y, Z(q[1]))
    def at(s, a, b, y=0., rot=0.): t = radians(rot); return Fr(s.xz(a, b), s.f * cos(t) + s.r * sin(t), (s.y0 + y) * S, s.T)
    def quad(s, m, A, B_, C_, D_, uv=None, col=None): s.T.quad(m, s.p(*A), s.p(*B_), s.p(*C_), s.p(*D_), uv=uv, col=col)
    def face(s, m, a0, a1, b, y0, y1, uv=None, col=None, back=False):      # 앞(b쪽)을 보는 네모
        k = TXK(m); uv = uv or (((0, 1), (1, 1), (1, 0), (0, 0)) if not k else ((0, (y1 - y0) / k), ((a1 - a0) / k, (y1 - y0) / k), ((a1 - a0) / k, 0), (0, 0))); A = [(a0, b, y0), (a1, b, y0), (a1, b, y1), (a0, b, y1)]
        if back: A = [A[1], A[0], A[3], A[2]]
        s.quad(m, *A, uv=uv, col=col)
    def side(s, m, a, b0, b1, y0, y1, right=True, uv=None, col=None):      # 옆(a쪽)을 보는 네모
        k = TXK(m); w = abs(b1 - b0); uv = uv or (((0, 1), (1, 1), (1, 0), (0, 0)) if not k else ((0, (y1 - y0) / k), (w / k, (y1 - y0) / k), (w / k, 0), (0, 0))); p, q = (b1, b0) if right else (b0, b1); s.quad(m, (a, p, y0), (a, q, y0), (a, q, y1), (a, p, y1), uv=uv, col=col)
    def top(s, m, a0, a1, b0, b1, y, col=None, up=True, uv=None):
        k = TXK(m) or 1; A = [(a0, b1, y), (a1, b1, y), (a1, b0, y), (a0, b0, y)]; uv = uv or ((a0 / k, -b1 / k), (a1 / k, -b1 / k), (a1 / k, -b0 / k), (a0 / k, -b0 / k))
        if not up: A, uv = A[::-1], uv[::-1]
        s.quad(m, *A, uv=uv, col=col)
    def box(s, m, a0, a1, b0, b1, y0, y1, col=None, f='frlktb', tm=None):   # f: 앞 오른쪽 왼쪽 뒤 위 아래
        if 'f' in f: s.face(m, a0, a1, b1, y0, y1, col=col)
        if 'k' in f: s.face(m, a0, a1, b0, y0, y1, col=col, back=True)
        if 'r' in f: s.side(m, a1, b0, b1, y0, y1, True, col=col)
        if 'l' in f: s.side(m, a0, b0, b1, y0, y1, False, col=col)
        if 't' in f: s.top(tm or m, a0, a1, b0, b1, y1, col)
        if 'b' in f: s.top(m, a0, a1, b0, b1, y0, col, False)
    def cyl(s, m, a, b, y0, y1, r0, r1=None, n=10, col=None, cap=True, ph=0.):
        r1 = r0 if r1 is None else r1; th = np.linspace(0, 2 * pi, n + 1) + ph; P = [[(a + r * cos(t), b + r * sin(t), y) for t in th] for r, y in ((r0, y0), (r1, y1))]; k = TXK(m) or 1; L = 2 * pi * max(r0, r1)
        for i in range(n): s.quad(m, P[0][i + 1], P[0][i], P[1][i], P[1][i + 1], uv=(((i + 1) * L / n / k, (y1 - y0) / k), (i * L / n / k, (y1 - y0) / k), (i * L / n / k, 0), ((i + 1) * L / n / k, 0)), col=col)
        if cap and r1 > .01:
            for i in range(n): s.T.tri(m, [s.p(a, b, y1), s.p(*P[1][i + 1]), s.p(*P[1][i])], uv=[(.5, .5), (.5 + cos(th[i + 1]) * r1 / k, .5 + sin(th[i + 1]) * r1 / k), (.5 + cos(th[i]) * r1 / k, .5 + sin(th[i]) * r1 / k)], col=col)
    def bar(s, m, A, B_, r, col=None, n=5): s.T.bar(m, s.p(*A), s.p(*B_), r, col, n)
    def sign(s, k, a, b, y, h, hw=None, col=None):       # 가운데 (a, y)에 높이 h인 글자판
        w = h * AS[k] if hw is None else hw * 2; s.face(k, a - w / 2, a + w / 2, b, y - h / 2, y + h / 2, col=col); return w
    def dome(s, m, a, b, y, rx, rb, h, n=20, v=6, col=None):      # 봉분
        P = [[(a + rx * cos(t) * sin(u), b + rb * sin(t) * sin(u), y + h * cos(u) ** .8 if u < pi / 2 - .01 else y) for t in np.linspace(0, 2 * pi, n + 1)] for u in np.linspace(0.02, pi / 2, v + 1)]; k = TXK(m) or 1
        for j in range(v):
            for i in range(n): q = (P[j][i + 1], P[j][i], P[j + 1][i], P[j + 1][i + 1]); N_ = [np.array((w[0] - a, 0, w[1] - b)) / rx + np.array((0, (w[2] - y) / h + .25, 0)) for w in q]; W_ = np.array([s.p(*w) for w in q]); nn = np.array([s.r[0] * n_[0] + s.f[0] * n_[2] for n_ in N_]), np.array([n_[1] for n_ in N_]), np.array([s.r[1] * n_[0] + s.f[1] * n_[2] for n_ in N_]); NN = np.stack(nn, 1); NN /= np.linalg.norm(NN, axis=1, keepdims=True); I = [0, 1, 2, 0, 2, 3]; g = np.cross(W_[1] - W_[0], W_[2] - W_[0]); I = I if g @ NN[0] > 0 else I[::-1]; s.T.tri(m, W_[I], uv=W_[I][:, [0, 2]] / k, N=NN[I], col=col)
def statue(T, key, fr, a, b, y, k, col, m='bronze'):     # 빚은 동상을 세운다(k = 배율)
    z = statue.z; v, f = z[key + '_v'] * k, z[key + '_f']; W_ = np.array([0, fr.y0 + y, 0]) + np.stack([X(fr.c[0]) + (fr.r[0] * (a - 0) + fr.f[0] * b) + fr.r[0] * v[:, 0] + fr.f[0] * v[:, 2], v[:, 1], Z(fr.c[1]) + (fr.r[1] * a + fr.f[1] * b) + fr.r[1] * v[:, 0] + fr.f[1] * v[:, 2]], 1)
    t = W_[f]; n = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); c = W_.mean(0)
    if np.einsum('ij,ij->i', t[:, 0] - c, np.cross(t[:, 1] - c, t[:, 2] - c)).sum() < 0: f = f[:, ::-1]; n = -n
    N_ = np.zeros_like(W_); [np.add.at(N_, f[:, i], n) for i in range(3)]; N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-9); q = f.ravel(); base = np.array(MS_lin(col)); sh = (.72 + .38 * np.clip(N_[:, 1:2], -.4, 1)) * (.94 + .12 * np.sin(W_[:, 1:2] * 7 + W_[:, :1] * 5)); T.tri(m, W_[q], N=N_[q], uv=np.zeros((len(q), 2)), col=(base * sh)[q])
statue.z = np.load(os.path.join(HERE, 'statues.npz')); MS_lin = lambda h: tex.MS.lin(tex.MS.hexc(h))
# ── 기와집 ── 앞면 폭 2*hw, 깊이 2*hd(기둥 가운데), 처마는 ov만큼 더
def hanok(fr, hw, hd, bays, colh, ov=1.7, rise=2.9, kind='팔작', y0=0., front=None, sides=None, back=None, colr=.19, dbays=2, sign=None):
    PR = lambda s: rise * (.42 * s + .58 * s * s); LX, LZ = hw + ov, hd + ov; ye = y0 + colh + .95; yf = lambda b: ye + PR(np.clip((LZ - abs(b)) / LZ, 0, 1)); lift = lambda a, b: .5 * (abs(a) / LX) ** 4 * np.clip(abs(b) / LZ, 0, 1) ** 3
    xs = [hw * (2 * i / bays - 1) for i in range(bays + 1)]; zs = [hd * (2 * i / dbays - 1) for i in range(dbays + 1)]
    for a in xs:
        for b in (-hd, hd): fr.cyl('gran', a, b, y0 - .05, y0 + .16, colr * 1.75, n=10); fr.cyl('paint', a, b, y0 + .16, y0 + colh, colr, n=10, col='#9c2f27', cap=False)
    for b in zs[1:-1]:
        for a in (-hw, hw): fr.cyl('gran', a, b, y0 - .05, y0 + .16, colr * 1.75, n=10); fr.cyl('paint', a, b, y0 + .16, y0 + colh, colr, n=10, col='#9c2f27', cap=False)
    for a0, a1 in zip(xs, xs[1:]):                       # 창방과 공포
        for b, bk in ((hd, False), (-hd, True)): fr.face('danc', a0, a1, b + (.13 if not bk else -.13), y0 + colh - .42, y0 + colh + .02, back=bk)
        for b in (hd, -hd): fr.box('paint', a0, a1, b - .12, b + .12, y0 + colh - .42, y0 + colh + .02, '#2c6a55', 'tb'); fr.box('danc', a0, a1, b - .2, b + .2, y0 + colh + .02, y0 + colh + .24, None, 'fktb')
    for b0, b1 in zip(zs, zs[1:]):
        for a, r in ((hw, True), (-hw, False)): fr.side('danc', a + (.13 if r else -.13), b0, b1, y0 + colh - .42, y0 + colh + .24, r); fr.box('paint', a - .12, a + .12, b0, b1, y0 + colh - .42, y0 + colh + .24, '#2c6a55', 'tb')
    for a in [q + d for q in xs[:-1] for d in np.linspace(0, 2 * hw / bays, 3)[:-1]] + [hw]:
        for s in (1, -1): b = s * hd; fr.box('paint', a - .1, a + .1, min(b, b + s * .62), max(b, b + s * .62), y0 + colh + .24, y0 + colh + .46, '#3a7f66', 'frlkb'); fr.box('paint', a - .24, a + .24, min(b + s * .2, b + s * .42), max(b + s * .2, b + s * .42), y0 + colh + .46, y0 + colh + .62, '#b4543c', 'frlkb')
    for s in (1, -1): fr.box('paint', -hw, hw, s * hd - .08, s * hd + .08, y0 + colh + .24, y0 + colh + .9, '#a5493a', 'fk')
    for s in (1, -1): fr.box('paint', s * hw - .08, s * hw + .08, -hd, hd, y0 + colh + .24, y0 + colh + .9, '#a5493a', 'rl')
    n = 18; A = np.linspace(-1, 1, n + 1) * LX; XG = LX if kind == '맞배' else LX - LZ * .72; k = TXK('giwa'); nz = 7
    hz = lambda a: LZ if abs(a) <= XG + 1e-6 else LZ - (LX - abs(a)) * 0 - 0                                   # (모임선은 아래에서)
    def sheet(a0, a1, f0, f1, Y, sgn):                   # a0..a1, 깊이 비율 f → (b, y)
        for i in range(nz):
            P = [(a, f(i2 / nz)) for a, f, i2 in ((a0, f0, i), (a1, f1, i), (a1, f1, i + 1), (a0, f0, i + 1))]; Q = [(a, b * sgn, Y(a, b)) for a, b in P]; uv = [(a / k, b / k) for a, b in P]; Q, uv = (Q[::-1], uv[::-1]) if sgn > 0 else (Q, uv); fr.quad('giwa', *Q, uv=uv)
    AA = sorted(set([a for a in A if abs(a) < XG - .05] + [-XG, XG])); Yt = lambda a, b: yf(b) + lift(a, b)
    for a0, a1 in zip(AA, AA[1:]):
        for s in (1, -1): sheet(a0, a1, lambda t: LZ * t, lambda t: LZ * t, Yt, s)
    if kind != '맞배':
        E = np.linspace(XG, LX, 6); hip = lambda a: LZ - (LX - a)
        for a0, a1 in zip(E, E[1:]):
            for e in (1, -1):
                for s in (1, -1): h0, h1 = hip(a0), hip(a1); P = lambda a, h: (lambda t: h + (LZ - h) * t); sheet(*((e * a0, e * a1, P(a0, h0), P(a1, h1)) if e > 0 else (e * a1, e * a0, P(a1, h1), P(a0, h0))), Yt, s)
                ys = lambda a, b: yf(LZ - (LX - a)) + lift(LX * (1 if a >= LX - .01 else a / LX), LZ * (abs(b) / LZ)) * (abs(b) / LZ > 0)
                for j in range(8):
                    t0, t1 = -1 + j / 4, -1 + (j + 1) / 4; q = [(a0, t0 * hip(a0)), (a1, t0 * hip(a1)), (a1, t1 * hip(a1)), (a0, t1 * hip(a0))]; Q = [(e * a, b, yf(hip(a)) + lift(a, b)) for a, b in q]; uv = [(b / k, a / k) for a, b in q]; fr.quad('giwa', *(Q if e < 0 else Q[::-1]), uv=uv if e < 0 else uv[::-1])
        zg = hip(XG)
        for e in (1, -1):                                # 합각
            for j in range(6): b0, b1 = zg * (j / 3 - 1), zg * ((j + 1) / 3 - 1); q = [(e * (XG - .12), b0, yf(zg)), (e * (XG - .12), b1, yf(zg)), (e * (XG - .12), b1, yf(b1)), (e * (XG - .12), b0, yf(b0))]; fr.quad('paint', *(q[::-1] if e > 0 else q), col='#a8503c')
            [fr.bar('paint', (e * XG, b0, yf(b0) - .06), (e * XG, b1, yf(b1) - .06), .1, '#8a3a2c', 4) for b0, b1 in zip(np.linspace(-zg, zg, 9), np.linspace(-zg, zg, 9)[1:])]
            for s in (1, -1):                            # 내림마루·추녀마루
                Z_ = np.linspace(.05, zg, 5); [fr.bar('paint', (e * (XG - .25), s * b0, yf(b0) + .12), (e * (XG - .25), s * b1, yf(b1) + .12), .17, '#5d5f63', 6) for b0, b1 in zip(Z_, Z_[1:])]; E2 = np.linspace(XG, LX - .1, 6); [fr.bar('paint', (e * a0, s * hip(a0), Yt(a0, hip(a0)) + .1), (e * a1, s * hip(a1), Yt(a1, hip(a1)) + .1), .15, '#5d5f63', 6) for a0, a1 in zip(E2, E2[1:])]
    else:
        for e in (1, -1):
            Z_ = np.linspace(-LZ, LZ, 13); [fr.bar('paint', (e * (LX - .15), b0, Yt(LX, b0) + .1), (e * (LX - .15), b1, Yt(LX, b1) + .1), .14, '#5d5f63', 6) for b0, b1 in zip(Z_, Z_[1:])]; [fr.quad('paint', *((lambda q: q[::-1] if e > 0 else q)([(e * (LX - .02), b0, Yt(LX, b0) - .42), (e * (LX - .02), b1, Yt(LX, b1) - .42), (e * (LX - .02), b1, Yt(LX, b1) + .06), (e * (LX - .02), b0, Yt(LX, b0) + .06)])), col='#8a3a2c') for b0, b1 in zip(Z_, Z_[1:])]
            for j in range(6): b0, b1 = hd * (j / 3 - 1), hd * ((j + 1) / 3 - 1); q = [(e * hw, b0, y0 + colh + .8), (e * hw, b1, y0 + colh + .8), (e * hw, b1, yf(b1) - .1), (e * hw, b0, yf(b0) - .1)]; fr.quad('paint', *(q[::-1] if e > 0 else q), col='#c8b9a0')
    R_ = np.linspace(-XG + .1, XG - .1, 9); rg = lambda a: yf(0) + .22 + .16 * (abs(a) / XG) ** 2
    for a0, a1 in zip(R_, R_[1:]): fr.quad('paint', (a0, .16, yf(0) - .1), (a1, .16, yf(0) - .1), (a1, .12, rg(a1) + .2), (a0, .12, rg(a0) + .2), col='#64666a'); fr.quad('paint', (a1, -.16, yf(0) - .1), (a0, -.16, yf(0) - .1), (a0, -.12, rg(a0) + .2), (a1, -.12, rg(a1) + .2), col='#64666a'); fr.quad('paint', (a0, .12, rg(a0) + .2), (a1, .12, rg(a1) + .2), (a1, -.12, rg(a1) + .2), (a0, -.12, rg(a0) + .2), col='#54565a')
    for e in (1, -1): fr.box('paint', e * (XG - .1) - .12, e * (XG - .1) + .12, -.2, .2, yf(0) - .1, rg(XG) + .5, '#4c4e52')
    # 처마 끝 막새와 처마 밑 서까래
    U = np.linspace(-1, 1, 15); kr = TXK('rafter')
    for u0, u1 in zip(U, U[1:]):
        for s in (1, -1):
            a0, a1 = u0 * LX, u1 * LX; q = [(a0, s * LZ, Yt(a0, LZ) - .16), (a1, s * LZ, Yt(a1, LZ) - .16), (a1, s * LZ, Yt(a1, LZ) + .03), (a0, s * LZ, Yt(a0, LZ) + .03)]; fr.quad('paint', *(q if s > 0 else q[::-1]), col='#6a6c70'); c0, c1 = u0 * hw, u1 * hw; q = [(c0, s * hd, ye - .02), (c1, s * hd, ye - .02), (a1, s * (LZ - .05), Yt(a1, LZ) - .17), (a0, s * (LZ - .05), Yt(a0, LZ) - .17)]; uv = [(a0 / kr, 0), (a1 / kr, 0), (a1 / kr, .999), (a0 / kr, .999)]; fr.quad('rafter', *(q if s < 0 else q[::-1]), uv=uv if s < 0 else uv[::-1])
    if kind != '맞배':
        for u0, u1 in zip(np.linspace(-1, 1, 9), np.linspace(-1, 1, 9)[1:]):
            for e in (1, -1): b0, b1 = u0 * LZ, u1 * LZ; q = [(e * LX, b0, Yt(LX, b0) * 0 + yf(LZ) + lift(LX, b0) - .16), (e * LX, b1, yf(LZ) + lift(LX, b1) - .16), (e * LX, b1, yf(LZ) + lift(LX, b1) + .03), (e * LX, b0, yf(LZ) + lift(LX, b0) + .03)]; fr.quad('paint', *(q if e < 0 else q[::-1]), col='#6a6c70'); q = [(e * hw, u0 * hd, ye - .02), (e * hw, u1 * hd, ye - .02), (e * (LX - .05), b1, yf(LZ) + lift(LX, b1) - .17), (e * (LX - .05), b0, yf(LZ) + lift(LX, b0) - .17)]; uv = [(b0 / kr, 0), (b1 / kr, 0), (b1 / kr, .999), (b0 / kr, .999)]; fr.quad('rafter', *(q if e > 0 else q[::-1]), uv=uv if e > 0 else uv[::-1])
    else:
        for e in (1, -1): a0, a1 = sorted((e * hw, e * LX)); fr.quad('paint', (a0, hd, ye + .25), (a1, hd, ye + .25), (a1, 0, yf(0) - .25), (a0, 0, yf(0) - .25), col='#8c4634'); fr.quad('paint', (a0, 0, yf(0) - .25), (a1, 0, yf(0) - .25), (a1, -hd, ye + .25), (a0, -hd, ye + .25), col='#8c4634')
    fr.top('paint', -hw, hw, -hd, hd, ye - .03, '#4f7a66', False)
    yy = y0 + .08; top_ = y0 + colh - .42
    for i, (a0, a1) in enumerate(zip(xs, xs[1:])):       # 벽과 문
        for spec, b, bk in ((front, hd, False), (back, -hd, True)):
            k_ = spec[i] if spec else None
            if k_ == '문': fr.face('lattice', a0 + .2, a1 - .2, b - (.05 if not bk else -.05), yy, top_, back=bk); fr.face('lattice', a0 + .2, a1 - .2, b - (.09 if not bk else -.09), yy, top_, back=not bk)
            elif k_ == '판문': fr.face('plank', a0 + .2, a1 - .2, b - (.05 if not bk else -.05), yy, top_ - .5, back=bk); fr.face('plank', a0 + .2, a1 - .2, b - (.1 if not bk else -.1), yy, top_ - .5, back=not bk); [fr.box('paint', q, q + .06, b - .12, b, top_ - .5, top_, '#8c2d26', 'frlk') for q in np.arange(a0 + .24, a1 - .24, .2)]; fr.box('paint', a0 + .18, a1 - .18, b - .14, b + .02, top_ - .56, top_ - .44, '#8c2d26')
            elif k_ == '벽': fr.box('paint', a0 + .18, a1 - .18, b - .08, b + .04, yy, top_, '#e6ddc8', 'fk'); fr.box('paint', a0 + .18, a1 - .18, b - .1, b + .07, yy, yy + .9, '#b59a84', 'fkt')
    for b0, b1 in zip(zs, zs[1:]):
        for a, r in ((hw, True), (-hw, False)):
            if sides: fr.box('paint', a - .06, a + .06, b0 + .15, b1 - .15, yy, top_, '#e6ddc8', 'rl'); fr.box('paint', a - .1, a + .1, b0 + .15, b1 - .15, yy, yy + .9, '#b59a84', 'rlt')
    if sign: fr.sign(sign, 0, hd + .34, y0 + colh + .12, .95)
    return yf(0)
def dolwall(T, L, h=1.7, t=.36, f=None, m='sago', st=4.5, lv=False):      # 사괴석 담 + 기와 지붕(비탈에서는 계단처럼 꺾는다). h = m
    f = f or gha; l = LineString(L) if not hasattr(L, 'coords') else L; n = max(1, round(l.length / st)); P = [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; k = TXK('giwa')
    for a, b in zip(P, P[1:]):
        w = np.hypot(*(b - a)) / S; u = U_(b - a); c = (a + b) / 2; h0, h1 = [float(f(*q)[0]) for q in (a, b)]; fr = Fr(c, (-u[1], u[0]), max(h0, h1) if not lv else h0, T); lo = (min(h0, h1) - max(h0, h1)) / S - .5 if not lv else -.5; fr.box(m, -w / 2, w / 2, -t / 2, t / 2, lo, h, None, 'frlk'); e = .34; y = h
        for s in (1, -1): q = [(-w / 2, s * (t / 2 + e), y - .04), (w / 2, s * (t / 2 + e), y - .04), (w / 2, 0, y + .36), (-w / 2, 0, y + .36)]; uv = [(0, .55 / k), (w / k, .55 / k), (w / k, 0), (0, 0)]; fr.quad('giwa', *(q if s > 0 else q[::-1]), uv=uv if s > 0 else uv[::-1]); q = [(-w / 2, s * t / 2, y - .06), (w / 2, s * t / 2, y - .06), (w / 2, s * (t / 2 + e), y - .05), (-w / 2, s * (t / 2 + e), y - .05)]; fr.quad('paint', *(q[::-1] if s < 0 else q), col='#6a5a4c')
        fr.box('paint', -w / 2, w / 2, -.09, .09, y + .3, y + .47, '#5c5e62', 'frlkt')
        for e_, s in ((-w / 2, False), (w / 2, True)): fr.T.tri('paint', [fr.p(e_, *q) for q in ([(t / 2 + e, y - .04), (-t / 2 - e, y - .04), (0, y + .36)] if s else [(-t / 2 - e, y - .04), (t / 2 + e, y - .04), (0, y + .36)])], col='#77706a')
def rail(T, L, h=1.1, f=None, col='#4a4e50', st=3.2, bars=True, m='paint'):      # 쇠 난간(h = m)
    f = f or gha; l = LineString(L) if not hasattr(L, 'coords') else L; n = max(1, round(l.length / st)); P = [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; Y_ = [float(f(*p)[0]) for p in P]; hh = h * S
    for p, y in zip(P, Y_): T.bar(m, V(*p, y - .2), V(*p, y + hh), .035, col, 4)
    for (a, b), (y0, y1) in zip(zip(P, P[1:]), zip(Y_, Y_[1:])):
        for k in ((1., .12) if bars else (1., .55)): T.bar(m, V(*a, y0 + hh * k), V(*b, y1 + hh * k), .025, col, 4)
        if bars: [T.quad(m, *[V(*(a + (b - a) * t + U_(b - a) * d * .03), y0 + (y1 - y0) * t + hh * k) for d, k in ((-1, .12), (1, .12), (1, 1), (-1, 1))], col=col) for t in np.linspace(.12, .88, 6)]
def netw(T, L, h, f=None, st=6., col='#3c5a4c'):
    f = f or gha; l = LineString(L) if not hasattr(L, 'coords') else L; n = max(1, round(l.length / st)); P = [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; Y_ = [float(f(*p)[0]) for p in P]; k = TXK('net')
    for i in range(n): w = np.hypot(*(P[i + 1] - P[i])) / S; T.quad('net', V(*P[i], Y_[i]), V(*P[i + 1], Y_[i + 1]), V(*P[i + 1], Y_[i + 1] + h * S), V(*P[i], Y_[i] + h * S), uv=((0, h / k), (w / k, h / k), (w / k, 0), (0, 0)))
    for p, y in zip(P, Y_): T.bar('paint', V(*p, y - .3), V(*p, y + h * S + .1), .05, col, 4)
def prism(T, poly, y0, y1, side, top=None, col=None, tcol=None, cap=True):      # 세운 기둥꼴(raw 높이)
    poly = shapely.geometry.polygon.orient(poly); k = TXK(side)
    for r in [poly.exterior] + list(poly.interiors):
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a)) / S
            if L > .02: T.quad(side, V(*b, y0), V(*a, y0), V(*a, y1), V(*b, y1), uv=((0, (y1 - y0) / S / k), (L / k, (y1 - y0) / S / k), (L / k, 0), (0, 0)) if k else ((0, 1), (1, 1), (1, 0), (0, 0)), col=col)
    if cap: flat(T, top or side, poly, C(y1), 0, tcol)
def walls(poly):                                        # 벽면마다 (지역 틀을 만들 가운데, 바깥 방향, 반폭 m)
    poly = shapely.geometry.polygon.orient(poly); c = np.array(poly.exterior.coords); o = []
    for a, b in zip(c, c[1:]): d = b - a; o.append(((a + b) / 2, U_((d[1], -d[0])), np.hypot(*d) / 2 / S))
    return o
# ── 나무 ── (.claude/CLAUDE.md의 나무 규칙)
def pine(x, z, k=1., s=0):
    y = gh(x, z) / S; h = 9.4 * k; c = (X(x), Z(z)); F_.bar('paint', (c[0], y - .4, c[1]), (c[0], y + h * .42, c[1]), .2 * k, '#8a5a3e', 4)
    for i, (a0, a1, r) in enumerate(((.26, .6, 2.5), (.46, .82, 1.95), (.66, 1.04, 1.3))): F_.cone5((c[0], y + h * a0, c[1]), r * k, h * (a1 - a0), ('#4a7040', '#52793f', '#446a3c')[s % 3], s + i)
def leaf(x, z, k=1., col='#5f8a3c', s=0):
    y = gh(x, z); h = 8.4 * k * S; F_.bar('paint', V(x, z, y - .5), V(x, z, y + h * .6), .17 * k, '#5b4a3c', 4); t = s * 2.4
    for i, (d, a, r) in enumerate(((0, .78, 2.6), (1.9, .58, 1.9))): F_.ico(V(x + d * cos(t) * k, z + d * sin(t) * k, y + h * a), r * k, col, s * 5 + i)
def lamp(q, h=3.6, T=None):
    q = np.array(q, float); fr = Fr(q, (0, 1), gh(*q), T or M); fr.cyl('paint', 0, 0, -.1, .5, .12, n=8, col='#2f3a36'); fr.cyl('paint', 0, 0, .5, h, .05, n=6, col='#2f3a36'); fr.cyl('paint', 0, 0, h, h + .1, .24, n=8, col='#2f3a36'); fr.cyl('paint', 0, 0, h + .1, h + .5, .17, .22, 8, '#fbf3da'); fr.cyl('paint', 0, 0, h + .5, h + .72, .28, .04, 8, '#2f3a36')
def bench(q, d, T=None):
    fr = Fr(q, d, gh(*q), T or M); [fr.box('wood', -.8, .8, b, b + .13, .42, .47) for b in (-.22, -.06, .1)]; [fr.box('wood', -.8, .8, -.3, -.26, y, y + .12) for y in (.6, .78)]; [(fr.box('paint', a - .03, a + .03, -.26, .22, -.05, .42, '#33383a', 'frlk'), fr.box('paint', a - .03, a + .03, -.32, -.27, .42, .92, '#33383a')) for a in (-.62, .62)]
def board(q, d, k, w, h, y=.9, T=None, slope=0., post='#5a4030'):      # 안내판
    fr = Fr(q, d, gh(*q), T or M); [fr.box('paint', a - .05, a + .05, -.07, .03, -.2, y + h + (.08 if not slope else -.02), post) for a in (-w / 2 - .02, w / 2 + .02)]; fr.box('paint', -w / 2 - .06, w / 2 + .06, -.05, .05, y - .06, y + h + .06, post); fr.face(k, -w / 2, w / 2, .06, y, y + h)
def plate(q, d, k, T=None):                             # 묘역 앞의 비스듬한 흰 안내석
    fr = Fr(q, d, gh(*q), T or H_); [fr.box('grand', a - .09, a + .09, -.3, .2, -.2, .75) for a in (-.5, .5)]; fr.box('gran', -.72, .72, -.42, -.36, .72, 1.2); fr.quad('gran', (-.72, .4, .74), (.72, .4, .74), (.72, -.4, 1.24), (-.72, -.4, 1.24)); fr.quad(k, (-.66, .36, .79), (.66, .36, .79), (.66, -.36, 1.24), (-.66, -.36, 1.24), uv=((0, 1), (1, 1), (1, 0), (0, 0))); fr.box('gran', -.72, .72, .34, .4, .66, .76)
CARC = ('#eceff0', '#d9dbdc', '#24272b', '#8b9096', '#f4f5f5', '#35506f', '#7c2a2a', '#3a3d41')
def car(q, d, i, T=None):                               # 서 있는 차(가벼운 모양)
    fr = Fr(q, d, gh(*q), T or M); c = CARC[i % 8]; PF = [(-2.2, .34), (-2.24, .7), (-2.1, .95), (-1.45, 1.0), (-.85, 1.42), (.55, 1.45), (1.35, 1.0), (2.05, .86), (2.22, .62), (2.18, .34)]; W = lambda y: .88 if y < .97 else .85 if y < 1.1 else .66
    for k, ((b0, h0), (b1, h1)) in enumerate(zip(PF, PF[1:])): w0, w1 = W(h0), W(h1); fr.quad('paint', (-w1, b1, h1), (w1, b1, h1), (w0, b0, h0), (-w0, b0, h0), col='#222b33' if k in (3, 5) else c)
    for e in (-1, 1):
        L_ = [(e * .88, b, h) for b, h in PF[:4] + PF[6:]]; o = (lambda q: q if e < 0 else q[::-1]); [fr.T.tri('paint', o([fr.p(*L_[0]), fr.p(*L_[j]), fr.p(*L_[j + 1])]), col=c) for j in range(1, len(L_) - 1)]; fr.T.quad('paint', *o([fr.p(e * W(h), b, h) for b, h in (PF[3], PF[4], PF[5], PF[6])]), col='#222b33')
        for b in (-1.35, 1.38): [fr.T.tri('paint', [fr.p(e * .9, b, .33), fr.p(e * .9, b + .33 * cos(t0), .33 + .33 * sin(t0)), fr.p(e * .9, b + .33 * cos(t1), .33 + .33 * sin(t1))], col='#17191b') for t0, t1 in zip(np.linspace(0, 2 * pi, 11), np.linspace(0, 2 * pi, 11)[1:])]

# 국립극장 GLB 넷: python3 build.py 출력폴더 → danji(땅·담·공원·테니스장) · hall(건물) · forest(나무) · signs(글자·안내판)
import sys
from ground import *; from mesh import Mesh
M = Mesh(); F = Mesh(); B = Mesh(); G = Mesh()           # 단지 · 숲 · 건물 · 간판
V = lambda x, z, h: (X(x), h / S, Z(z)); rnd = np.random.RandomState(21); P2 = lambda *q: [np.array(p) for p in N(*q)]; vf = lambda f, p: f(p[:, 0], p[:, 1])
def flat(m, poly, f, s=6., col=None, up=True, T_=None):
    T_ = T_ or M
    for c in (cells(poly, s) if s else geoms(poly, .01)):
        v, t = tris(c); h = vf(f, v); P = np.stack([X(v[:, 0]), h / S, Z(v[:, 1])], 1)[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; b = n < 0 if up else n > 0; P[b] = P[b][:, ::-1]; T_.tri(m, P.reshape(-1, 3), col=col)
def slices(poly, L, n):                                 # 계단을 축 L을 따라 n칸으로
    o = []; W = 14
    for i in range(n):
        s, e = L.length * i / n, L.length * (i + 1) / n; q = []
        for d in (s - (6 if i == 0 else 0), e + (6 if i == n - 1 else 0)):
            c = np.clip(d, .3, L.length - .3); a, b = [np.array(L.interpolate(c + k).coords[0]) for k in (-.3, .3)]; u = (b - a) / np.hypot(*(b - a)); p = (a + b) / 2 + u * (d - c); w = np.array((-u[1], u[0])) * W; q += [p - w, p + w] if len(q) == 0 else [p + w, p - w]
        o += geoms(poly.intersection(Polygon(q).buffer(0)), .05)
    return o
PC = []; MUS_FLR = []
for n, g, f, m in REG:
    if n in ('stp', 'mstair', 'stc'):
        L_, k_ = (STP, nST) if n == 'stp' else (STC, 16) if n == 'stc' else (MPX, 7); done = None
        for q in slices(g, L_, k_): r = q if done is None else q.difference(done); done = q if done is None else done.union(q); [PC.append((n, w, C(float(f(*w.representative_point().coords[0])[0])), m)) for w in geoms(r, .05)]
    else: PC.append((n, g, f, m))
CELL = dict(floor=7, lawn=5, drive=5, wtop=4, walk=5, cpv=6, gard=6, mpath=3, bld=40, plaza=20, court=40, pit=20)
for n, g, f, m in PC: flat(m, g, f, CELL.get(n, 4))
def edge(g, s=3.):                                      # 바깥선을 잘게: (점, 다음 점, 바깥 법선)
    for j_, r in enumerate([g.exterior] + list(g.interiors)):
        c = np.array(r.coords); ccw = r.is_ccw if j_ == 0 else not r.is_ccw
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a))
            if L < .02: continue
            u = (b - a) / L; o = np.array((u[1], -u[0])) * (1 if ccw else -1); k = max(1, ceil(L / s))
            for i in range(k): yield a + (b - a) * i / k, a + (b - a) * (i + 1) / k, o
shapely.prepare(SITE); EGS = []
for n, g, f, m in PC: EGS += [(a, b, o, f, n) for a, b, o in edge(g, 4 if n in ('floor', 'lawn') else 3)]
A_, B_, O_ = (np.array([e[i] for e in EGS]) for i in range(3)); T_ = (B_ - A_); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); pa, pb = A_ + O_ * .14 + T_ * .05, B_ + O_ * .14 - T_ * .05; ga, gb = vf(gha, pa), vf(gha, pb); mid = (A_ + B_) / 2; outs = ~shapely.contains_xy(SITE, *(mid + O_ * .14).T)
WM = dict(wtop='gwall', stp='brick', mstair='gran', pit='conc', court='conc', stand='conc', cpv='conc', drive='gran', walk='gran', plaza='gran', gard='gran', isl='gran')
for i, (a, b, o, f, n) in enumerate(EGS):
    ha, hb = float(f(*a)[0]), float(f(*b)[0]); da, db = ha - ga[i], hb - gb[i]; mt = WM.get(n, 'gran' if max(abs(da), abs(db)) < .8 else 'rock')
    if max(da, db) > .07: M.quad(mt, V(*a, ha), V(*b, hb), V(*b, min(hb, gb[i]) - .3), V(*a, min(ha, ga[i]) - .3))
    elif outs[i] and min(da, db) < -.1: M.quad(mt, V(*a, ga[i]), V(*b, gb[i]), V(*b, hb - .1), V(*a, ha - .1))
def wall(L, h, w=1.0, f=None, m='conc', st=4., cap=None, T_=None):
    T_ = T_ or M; f = f or gha; l = LineString(L) if isinstance(L, list) else L; n = max(1, round(l.length / st)); P = [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; hh = h if callable(h) else (lambda t: h)
    for i, (a, b) in enumerate(zip(P, P[1:])):
        u = b - a; c = (a + b) / 2; y0, y1 = float(f(*a)[0]), float(f(*b)[0]); T_.box(m, (X(c[0]), Z(c[1])), u, np.hypot(*u) / 2 / S + .02, w / 2 / S, (min(y0, y1) - .4) / S, (y0 + hh(i / n)) / S, y1b=(y1 + hh((i + 1) / n)) / S)
        if cap: T_.bar(cap, V(*a, y0 + hh(0)), V(*b, y1 + hh(0)), .05)
def rail(L, h=1.7, f=None, col='#c9ccce', st=5., T_=None, glass=False):      # 난간
    T_ = T_ or M; f = f or gha; l = LineString(L) if isinstance(L, list) else L; n = max(1, round(l.length / st)); P = [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; Y_ = [float(f(*p)[0]) for p in P]
    for i in range(n + 1): T_.bar('paint', V(*P[i], Y_[i] - .1), V(*P[i], Y_[i] + h), .035, col, 4)
    for i in range(n):
        T_.bar('paint', V(*P[i], Y_[i] + h), V(*P[i + 1], Y_[i + 1] + h), .04, col, 4)
        if glass: T_.quad('glassc', V(*P[i], Y_[i] + .15), V(*P[i + 1], Y_[i + 1] + .15), V(*P[i + 1], Y_[i + 1] + h), V(*P[i], Y_[i] + h))
        else: T_.bar('paint', V(*P[i], Y_[i] + h * .5), V(*P[i + 1], Y_[i + 1] + h * .5), .025, col, 4)
def face(T_, m, a, b, y0, y1, off=.18, uv=True, col=None):          # a→b를 바깥에서 볼 때 왼→오른쪽. 네모 면
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); o = np.array((-u[1], u[0])) * off; a, b = a + o, b + o; T_.quad(m, V(*a, y0), V(*b, y0), V(*b, y1), V(*a, y1), uv=((0, 1), (1, 1), (1, 0), (0, 0)) if uv else None, col=col)
def prism(T_, poly, y0, y1, side, top=None, col=None, tcol=None, tf=None, cap=True):      # 세운 기둥꼴(윤곽, 밑 높이, 윗 높이)
    poly = shapely.geometry.polygon.orient(poly)
    for r in [poly.exterior] + list(poly.interiors):
        c = np.array(r.coords)
        for a, b in zip(c, c[1:]):
            if np.hypot(*(b - a)) > .02: L = np.hypot(*(b - a)) / S; k = MATK(side); w_ = (max(1, round(L / 12)) if L > 5 else L / 12) if side == 'band' else L / k if k else 0; T_.quad(side, V(*b, y0), V(*a, y0), V(*a, y1), V(*b, y1), uv=None if not k else ((0, (y1 - y0) / S / k), (w_, (y1 - y0) / S / k), (w_, 0), (0, 0)), col=col)
    if cap: flat(top or side, poly, C(y1), 0, tcol, T_=T_)
from mesh import MAT
MATK = lambda m: MAT[m][1]
# ══ 해오름극장 ══ 비스듬히 벌어진 기둥, 주름진 처마, 2층 높이로 내민 테라스
t0 = T
def ccw_(q): return Polygon(q).exterior.is_ccw
def hall(T_, pts, sides, y_ter, y_bot, y_top, inset, nc, fold, ter=None, ter_w=5., cw=.62, wallm='curt', door=()):
    """pts: 처마 윤곽의 꺾인 점(바깥에서 볼 때 왼→오른쪽으로 차례), sides: 만들 변 번호"""
    for i in sides:
        a, b = np.array(pts[i], float), np.array(pts[(i + 1) % len(pts)], float); L = np.hypot(*(b - a)); u = (b - a) / L; o = np.array((-u[1], u[0])); Pt = lambda s, d: a + u * s + o * d      # d > 0 = 바깥
        n = max(4, round(L / fold)); w = L / n; prof = []                                                                 # 주름: 볼록·오목이 번갈아 난다
        for k in range(n): prof += [(k * w, -1.15), (k * w + w * .2, -.25), (k * w + w * .5, 0), (k * w + w * .8, -.25)]
        prof.append((L, -1.15)); lean = 1.1
        for (s0, d0), (s1, d1) in zip(prof, prof[1:]):
            T_.quad('board', V(*Pt(s0, d0 - lean), y_bot), V(*Pt(s1, d1 - lean), y_bot), V(*Pt(s1, d1), y_top), V(*Pt(s0, d0), y_top), uv=((s0 / 8, 1), (s1 / 8, 1), (s1 / 8, 0), (s0 / 8, 0)), col='#efe9dc' if d1 > d0 else '#e2dac9')
            T_.quad('conc', V(*Pt(s0, d0), y_top), V(*Pt(s1, d1), y_top), V(*Pt(s1, -2.6), y_top), V(*Pt(s0, -2.6), y_top)); T_.quad('conc', V(*Pt(s1, d1 - lean), y_bot), V(*Pt(s0, d0 - lean), y_bot), V(*Pt(s0, -inset), y_bot - .9), V(*Pt(s1, -inset), y_bot - .9), col='#cfc6b4')
        T_.quad('conc', V(*Pt(L, -2.6), y_top), V(*Pt(0, -2.6), y_top), V(*Pt(0, -2.6), y_top - 1.4), V(*Pt(L, -2.6), y_top - 1.4))
        e0, e1 = inset * .98, L - inset * .98; kL = (e1 - e0) / S / 6; T_.quad(wallm, V(*Pt(e0, -inset), y_ter), V(*Pt(e1, -inset), y_ter), V(*Pt(e1, -inset), y_bot - .8), V(*Pt(e0, -inset), y_bot - .8), uv=((0, (y_bot - y_ter) / S / 6), (kL, (y_bot - y_ter) / S / 6), (kL, 0), (0, 0)))
        for k in range(nc):                                                                                               # 기둥: 아래는 좁고 위로 갈수록 바깥으로 벌어진다
            c = inset * .75 + (L - 1.5 * inset) * k / (nc - 1)
            for g in (-1, 1):
                m0, m1 = c + g * (cw * .72), c + g * (cw * 1.05); q = []
                for (m_, hw, din, dout, y) in ((m0, cw * .42, -inset + .1, -inset + 1.7, y_ter), (m0, cw * .42, -inset + .1, -inset + 2.1, y_ter + (y_bot - y_ter) * .5), (m1, cw * .62, -inset + .1, -2.4, y_bot + .1)): q.append([V(*Pt(m_ + sx * hw, d), y) for sx, d in ((-1, dout), (1, dout), (1, din), (-1, din))])
                for lo, hi in zip(q, q[1:]):
                    for j in range(3): j2 = (j + 1) % 4 if j < 2 else 0; A, B2 = ((3, 0), (0, 1), (1, 2))[j]; T_.quad('conc', lo[A], lo[B2], hi[B2], hi[A], col='#e9e2d2')
        # 1층: 유리벽과 기둥, 위로 내민 테라스
        if ter and i in ter:
            d1 = ter[i]; T_.quad('conc', V(*Pt(-1, d1), y_ter - 1.5), V(*Pt(L + 1, d1), y_ter - 1.5), V(*Pt(L + 1, d1), y_ter + 1.5), V(*Pt(-1, d1), y_ter + 1.5), col='#f2ede2'); T_.quad('conc', V(*Pt(L + 1, d1), y_ter + 1.5), V(*Pt(-1, d1), y_ter + 1.5), V(*Pt(-1, d1 - .6), y_ter + 1.5), V(*Pt(L + 1, d1 - .6), y_ter + 1.5)); T_.quad('conc', V(*Pt(L + 1, d1 - .6), y_ter), V(*Pt(-1, d1 - .6), y_ter), V(*Pt(-1, d1 - .6), y_ter + 1.5), V(*Pt(L + 1, d1 - .6), y_ter + 1.5))
            T_.quad('gran', V(*Pt(-1, d1 - .6), y_ter), V(*Pt(L + 1, d1 - .6), y_ter), V(*Pt(L + 1, -inset - .2), y_ter), V(*Pt(-1, -inset - .2), y_ter)); T_.quad('conc', V(*Pt(L + 1, d1), y_ter - 1.5), V(*Pt(-1, d1), y_ter - 1.5), V(*Pt(-1, -inset - 2), y_ter - 1.5), V(*Pt(L + 1, -inset - 2), y_ter - 1.5), col='#d8d0c0')
            for s in (-1, L + 1): p, q_ = (Pt(s, -inset - 2), Pt(s, d1)) if s < 0 else (Pt(s, d1), Pt(s, -inset - 2)); T_.quad('conc', V(*p, y_ter - 1.5), V(*q_, y_ter - 1.5), V(*q_, y_ter + 1.5), V(*p, y_ter + 1.5), col='#f2ede2')
            dw = -inset + 1.2
            for k in range(nc): c = inset + (L - 2 * inset) * k / (nc - 1); p = Pt(c, d1 - 2.6); T_.box('conc', (X(p[0]), Z(p[1])), u, .55, .55, t0 / S - .2, (y_ter - 1.4) / S, col='#ded6c6')
        else: dw = -inset * .55
        T_.quad('curt' if (ter and i in ter) or i in door else 'band', V(*Pt(2, dw), t0 - .3), V(*Pt(L - 2, dw), t0 - .3), V(*Pt(L - 2, dw), y_ter - (1.4 if ter and i in ter else 0)), V(*Pt(2, dw), y_ter - (1.4 if ter and i in ter else 0)), uv=((0, 1), (L / S / (6 if (ter and i in ter) or i in door else 12), 1), (L / S / (6 if (ter and i in ter) or i in door else 12), 0), (0, 0)))
        if not (ter and i in ter): T_.quad('conc', V(*Pt(2, dw), y_ter), V(*Pt(L - 2, dw), y_ter), V(*Pt(L - 2, -inset - .2), y_ter), V(*Pt(2, -inset - .2), y_ter))
h_ = lambda m: t0 + m * S
def roofp(T_, poly, y, m='conc', col=None): flat(m, poly.buffer(-2.4, join_style=2), C(y), 0, col, T_=T_)
HP = [np.array(p) for p in N((3433, 385.6), (3359, 457.7), (3283, 377.9), (3356, 305.8))]       # 바깥에서 볼 때 왼→오른쪽: 남서면 → 앞면(남동) → 북동면 → (뒤)
hall(B, HP, (0, 1, 2), h_(5.0), h_(13.8), h_(18.8), 7.2, 13, 4.5, ter={1: 9.0}); roofp(B, Polygon(HP), h_(17.9), 'conc', '#eeebe4')
a, b = HP[3], HP[0]; B.quad('board', V(*a, h_(0)), V(*b, h_(0)), V(*b, h_(18.8)), V(*a, h_(18.8)))
a, b = HP[1], HP[2]; u = (b - a) / np.hypot(*(b - a))
for k in range(5): c = a + (b - a) * (.34 + k * .08); face(B, 'paint', c - u * 2.3, c + u * 2.3, t0 + .1, t0 + 4.9, -5.3, False, '#1f2528'); face(B, 'steel', c - u * .15, c + u * .15, t0 + .1, t0 + 4.9, -5.2, False)
prism(B, AUD, h_(17.8), h_(22.6), 'board', 'conc', tcol='#a99d88'); prism(B, FLY, h_(10), h_(31), 'board', 'conc', col='#ece6da', tcol='#f4f3f0')
for l in (LN((3389, 345), (3352, 388)), LN((3371, 350), (3390, 370))): wall([l.coords[0], l.coords[-1]], .5, .5, C(h_(22.6)), 'conc', T_=B)
_s0, _s1 = P2((3302, 367.3), (3369.4, 438.5)); _dv = np.array(N((3313.5, 356.5))[0]) - np.array(N((3291, 378.3))[0]); _dv /= np.hypot(*_dv)
def panel(T_, c, d, hl, hw, y, tilt=.5, post=0):        # 태양광판
    d = np.array(d, float) / np.hypot(*d); n = np.array((-d[1], d[0])); q = [(c - d * hl - n * hw, y - tilt), (c + d * hl - n * hw, y - tilt), (c + d * hl + n * hw, y + tilt), (c - d * hl + n * hw, y + tilt)]; Q = [V(*p, h) for p, h in q]; T_.quad('solar', Q[3], Q[2], Q[1], Q[0], uv=((0, 0), (2 * hl / S / 2.6, 0), (2 * hl / S / 2.6, 2 * hw / S / 2.6), (0, 2 * hw / S / 2.6))); T_.quad('paint', Q[0], Q[1], Q[2], Q[3], col='#8f959b')
    if post:
        for t in np.linspace(-.9, .9, max(2, round(hl / 6))): [T_.bar('paint', V(*(c + d * hl * t + n * hw * s), y - post), V(*(c + d * hl * t + n * hw * s), y + tilt * s), .09, '#9a9fa4', 4) for s in (-.75, .75)]
for k in range(9): panel(B, _s0 + (_s1 - _s0) * k / 8, _dv, 15.2, 2.5, h_(18.9), .7)
for p in N((3395, 401), (3388, 408), (3383, 401), (3391, 394), (3379, 414)): B.box('metal', (X(p[0]), Z(p[1])), (1, 1), 2.2, 1.5, h_(17.9) / S, h_(20.3) / S)
# ══ 달오름극장 ══
DP_ = [np.array(p) for p in N((3344.4, 315.4), (3302, 272), (3345.4, 228.8), (3395.4, 279.8))]
hall(B, DP_, (0, 1, 2), h_(4.2), h_(9.4), h_(12.6), 5.2, 9, 4.2, door=(0, 1)); roofp(B, DAL, h_(11.9), 'conc', '#e6e6e6'); prism(B, DALR, h_(11.8), h_(16.6), 'board', 'conc', tcol='#f0f0ee')
# ══ 뒤채(분장실·연습장)와 초록 지붕 별채 ══
BP_ = [np.array(p) for p in N((3395.4, 279.8), (3413.6, 261.5), (3479, 329.8), (3456, 359.6))]; hall(B, BP_, (0, 1), h_(4.0), h_(8.6), h_(11.6), 4.6, 6, 4.4); roofp(B, BAK, h_(10.8), 'grass', '#8d8a78'); a, b = BP_[2], BP_[3]; B.quad('board', V(*a, t0), V(*b, t0), V(*b, h_(11.6)), V(*a, h_(11.6)))
prism(B, ANX, t0, h_(10.2), 'band', 'turf', tcol='#a9b89a'); wall(LineString(list(ANX.exterior.coords)), .9, .7, C(h_(10.2)), 'conc', 12, T_=B)
for p, hx, hz in ((N((3452, 340))[0], 5, 3), (N((3462, 333))[0], 4, 2.2)): B.box('metal', (X(p[0]), Z(p[1])), (1, -1), hx, hz, h_(10.7) / S, h_(14.2) / S, col='#9fb4c4')
# ══ 하늘극장: 둥근 지붕 ══
cx, cz = SKC; cir = lambda r, n=48: [np.array((cx + r * cos(t), cz + r * sin(t))) for t in np.linspace(0, 2 * pi, n + 1)]
def cone(T_, m, r0, y0, r1, y1, col=None, n=48):
    A, Bq = cir(r0, n), cir(r1, n)
    for i in range(n): T_.quad(m, V(*A[i + 1], y0), V(*A[i], y0), V(*Bq[i], y1), V(*Bq[i + 1], y1), col=col)
prism(B, Point(SKC).buffer(28.2, 12), t0 - .2, h_(3.4), 'curt', cap=False); prism(B, Point(SKC).buffer(28.6, 12), h_(3.4), h_(5.9), 'board', cap=False, col='#dcd6ca'); cone(B, 'metal', 30.8, h_(5.9), 30.8, h_(6.7), '#cfd6de'); cone(B, 'paint', 28.2, h_(5.9), 30.8, h_(5.9), '#8d9298'); cone(B, 'metal', 30.8, h_(6.7), 15.2, h_(9.0), '#d3dae3'); cone(B, 'metal', 15.2, h_(9.0), 15.2, h_(10.1), '#b9c2cc'); cone(B, 'metal', 15.2, h_(10.1), 2.8, h_(11.4), '#d9e0e8'); B.box('paint', (X(cx), Z(cz)), (1, 0), 1.9, 1.9, h_(11.2) / S, h_(11.9) / S, col='#4a4f55')
for i in range(24): t = 2 * pi * i / 24; d = np.array((cos(t), sin(t))); p = np.array(SKC); B.bar('conc', V(*(p + d * 29.6), t0 - .2), V(*(p + d * 29.6), h_(5.9)), .34, n=6); B.bar('metal', V(*(p + d * 30.6), h_(6.78)), V(*(p + d * 15.3), h_(9.08)), .09, '#a3acb6', 4)
# ══ 둥근 정자 건물 둘·광장 작은 건물 둘·공연예술박물관·하늘자리 ══
for g in (EG1, EG2): y = float(fPARK(0, g.centroid.y)[()] if np.ndim(fPARK(0, g.centroid.y)) == 0 else fPARK(0, g.centroid.y)[0]); prism(B, g.buffer(-2.2), y, y + 5.4, 'curt', cap=False); prism(B, g, y + 5.4, y + 6.6, 'conc', col='#e4e3de', tcol='#dcdcd8'); flat('conc', g, C(y + 5.4), 0, '#c9c8c2', up=False, T_=B)
prism(B, PAV1, T, h_(4.4), 'band', 'conc'); prism(B, PAV2, T, h_(3.6), 'curt', 'conc'); prism(B, PAV2.buffer(1.1, join_style=2), h_(3.6), h_(4.1), 'conc', 'conc'); flat('conc', PAV2.buffer(1.1, join_style=2), C(h_(3.6)), 0, '#c9c8c2', up=False, T_=B)
mh = lambda m: TM + m * S
prism(B, MUS, TM - .2, mh(12.9), 'band', 'conc', tcol='#e6dfd0'); prism(B, MUS.buffer(.9, join_style=2), mh(12.9), mh(13.9), 'conc', 'conc', col='#d9ceb6', tcol='#e3dac6'); flat('conc', MUS.buffer(.9, join_style=2), C(mh(12.9)), 0, '#c4bba8', up=False, T_=B); prism(B, MUSB, TM - .2, mh(8.6), 'band', 'conc', tcol='#c9cac9'); prism(B, PG((3279, 107), (3250, 108), (3250.5, 118), (3279.6, 117)), mh(13.8), mh(16.4), 'board', 'conc', tcol='#f2f1ec')
for x0, x1, z in ((3320.5, 3290, 121), (3270, 3211, 127)): [panel(B, np.array(((-x0 - x1) / 2, z + k * 4.3)), (1, .045), (x0 - x1) / 2, 1.9, mh(14.7), .5) for k in (-1, 0, 1)]
MP = PG((3272, 135), (3259.5, 135), (3259.5, 151.5), (3272, 151.5)); prism(B, MP, mh(3.5), mh(4.2), 'conc', 'conc'); flat('conc', MP, C(mh(3.5)), 0, '#c9c8c2', up=False, T_=B); [B.box('conc', (X(-x), Z(150.4)), (1, 0), .35, .35, TP / S - .2, mh(3.5) / S) for x in (3271, 3260.5)]
ms = [np.array(p) for p in N((3327.9, 133.0), (3204.7, 141.5))]; u = (ms[1] - ms[0]) / np.hypot(*(ms[1] - ms[0])); c = ms[0] + u * 62; face(B, 'paint', c - u * 4, c + u * 4, TM + .1, mh(3.2), .2, False, '#2a3034')
prism(B, MECH, 40.2, 40.4 + 8 * S, 'curt', 'grass', tcol='#8f8c78'); prism(B, MECH2, 40.2, 40.4 + 10 * S, 'band', 'turf'); wall(LineString(list(MECH.exterior.coords)), 1.3, 1.6, C(40.4 + 8 * S), 'paint', 14, T_=B); prism(B, MECH.buffer(.5, join_style=2), 40.4 + 3.7 * S, 40.4 + 4.3 * S, 'paint', 'paint', col='#eceae4')
# ══ 태양광 지붕 주차장·차 ══
py = lambda p: float(fPARK(*p)[0])
for x in (3243.8, 3214.5):
    for z in np.arange(174, 221, 9.4): p = np.array((-x, z)); panel(M, p, (1, 0), 7.6 if x > 3230 else 8.3, 3.3, py(p) + 5.2, .45, 5.2)
for z in (212, 226, 240): p = np.array((-3194.5, z)); panel(M, p, (0, 1), 6.8, 3.9, py(p) + 6.2, .5, 6.2)
for a, b, w in ((N((3304, 166))[0], N((3277, 192))[0], 3.2), (N((3323, 176))[0], N((3347, 195))[0], 3.6)): a, b = np.array(a), np.array(b); panel(M, (a + b) / 2, b - a, np.hypot(*(b - a)) / 2, w, py((a + b) / 2) + 5.6, .5, 5.6)
CARC = ('#eceff0', '#d9dbdc', '#24272b', '#8b9096', '#f4f5f5', '#35506f', '#7c2a2a', '#3a3d41')
def car(p, d, i, T_=M, big_=False):
    p = np.array(p, float); d = np.array(d, float) / np.hypot(*d); y = gh(*p) / S; c = CARC[i % 8]; n = np.array((-d[1], d[0])); L_ = 2.2 if not big_ else 5.4; cc = (X(p[0]), Z(p[1]))
    if big_: T_.box('paint', cc, d, L_, 1.25, y + .45, y + 3.2, col=c); [T_.box('paint', (cc[0] + n[0] * s * 1.26, cc[1] + n[1] * s * 1.26), d, L_ - .5, .02, y + 1.7, y + 2.6, col='#2b343b') for s in (-1, 1)]
    else: T_.box('paint', cc, d, L_, .9, y + .3, y + .92, col=c); q = np.array(cc) - d * .15; T_.box('paint', q, d, 1.25, .8, y + .92, y + 1.42, col='#27303a'); T_.box('paint', q, d, .95, .74, y + 1.42, y + 1.47, col=c)
    for s in (-1, 1): [T_.box('paint', (cc[0] + d[0] * L_ * .62 * e + n[0] * s * (.86 if not big_ else 1.15), cc[1] + d[1] * L_ * .62 * e + n[1] * s * (.86 if not big_ else 1.15)), d, .33 if not big_ else .5, .1, y, y + (.64 if not big_ else .95), col='#17191b') for e in (-1, 1)]
k = 0
for x0, x1, z, sk in ((3326, 3276, 146.5, (2, 3, 7, 9)), (3236, 3206, 152.6, (1, 4, 5)), (3247, 3202, 97.5, (0, 3, 4, 5, 8))):
    for j, x in enumerate(np.arange(x1, x0, 5.2)):
        if j not in sk and rnd.rand() < .6: k += 1; car((-x, z), (0, 1), k)
for x in (3247.6, 3240, 3218.5, 3210.5):
    for z in np.arange(173, 221, 4.7):
        if rnd.rand() < .42: k += 1; car((-x, z), (1, 0), k)
for z in np.arange(165, 205, 4.4):
    if rnd.rand() < .5: k += 1; car((-3264.5, z), (1, 0), k)
a, b = P2((3412, 250), (3360, 207)); dd = (b - a) / np.hypot(*(b - a))
for t in np.linspace(0, 1, 15):
    if rnd.rand() < .8: k += 1; car(a + (b - a) * t, (-dd[1], dd[0]), k)
for p, q in ((N((3222.5, 271))[0], (0, 1)), (N((3217, 271))[0], (0, 1))): car(p, q, 0, big_=True)
for p, q in zip(N((3424, 441), (3417, 447), (3385, 470), (3380, 474), (3376, 478)), [(1, .8)] * 5): k += 1; car(p, q, k)
# ══ 바닥 그림: 주차 칸·차선·횡단보도·광장 소용돌이 ══
def strip(L, w, f, col, lift=.05, s=3., T_=M, m='paint'):
    l = LineString(L) if isinstance(L, list) else L; n = max(1, ceil(l.length / s)); P = [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; D = [P[min(i + 1, n)] - P[max(i - 1, 0)] for i in range(n + 1)]; Q = [np.array((-d[1], d[0])) / np.hypot(*d) * w / 2 for d in D]
    for i in range(n): a, b = P[i], P[i + 1]; r = [a - Q[i], b - Q[i + 1], b + Q[i + 1], a + Q[i]]; T_.quad(m, *[V(*p, float(f(*p)[0]) + lift) for p in (r[3], r[2], r[1], r[0])], col=col)
WHT, YEL = '#e9e8e2', '#dba63a'
def dash(L, w, f, col, on=4., off=5.): [strip(substring(L, d, min(d + on, L.length)), w, f, col) for d in np.arange(2, L.length - 2, on + off)]
inn = unary_union([D_RB.buffer(1)])
for s in ('left', 'right'):
    l = LOOP.parallel_offset(4.5, s); [strip(q, .3, fLOOP, YEL) for q in (l.difference(inn).geoms if hasattr(l.difference(inn), 'geoms') else [l.difference(inn)]) if q.length > 2]
strip(substring(LOOP, 14, LOOP.length - 20), .28, fLOOP, YEL); dash(substring(BACK, 30, BACK.length - 16), .28, fBACK, WHT); dash(substring(FRONT, 12, FRONT.length - 6), .28, fFRONT, WHT); dash(substring(NLANE, 26, NLANE.length - 8), .28, fPARK, WHT)
def zebra(c, d, w, n=6, ln=4.2, f=gha, col=WHT):        # c 가운데, d 길 방향, w 길 폭
    c = np.array(N(c)[0]); d = np.array(d, float) / np.hypot(*d); v = np.array((-d[1], d[0]))
    for i in range(n): p = c + v * w * ((i + .5) / n - .5); strip([tuple(p - d * ln / 2), tuple(p + d * ln / 2)], w / n * .55, f, col, .06, 9)
zebra((3345, 475.5), (1, 0), 13); zebra((3311.5, 483.5), (1, .6), 13); zebra((3327, 224), (1, .9), 13); zebra((3306, 242), (1, .85), 13, 7, 7); zebra((3279.5, 264.5), (1, .8), 13); zebra((3212.5, 344.5), (-1, 1), 9.5, 6, 7, col=YEL); zebra((3269, 158), (1, 0), 12, 7, 8); zebra((3276, 207), (1, 1), 12, 6, 6); zebra((3197, 126), (0, 1), 13)
def bays(a, b, n, d, f=fPARK):                          # 주차 칸 금
    a, b = np.array(N(a)[0]), np.array(N(b)[0]); [strip([tuple(a + (b - a) * i / n), tuple(a + (b - a) * i / n + np.array(d))], .18, f, WHT, .05, 9) for i in range(n + 1)]
bays((3328, 143), (3276, 145.5), 10, (0, 8)); bays((3247, 149), (3204, 150), 8, (0, 7.5)); bays((3270, 163), (3270, 206), 9, (8, 0)); bays((3251.5, 170), (3251.5, 223), 11, (15.5, 0)); bays((3223.5, 170), (3223.5, 223), 11, (17, 0)); bays((3251, 94), (3202, 95), 9, (0, 8)); bays((3318, 177), (3262, 232), 17, (-5, -5)); bays((3229, 262), (3211, 262), 4, (0, 18))
SP = [(RC[0] + r * cos(t), RC[1] + r * sin(t)) for t in np.linspace(pi * 1.1, pi * 1.1 + 2 * pi * 2.85, 150) for r in [32.2 - 24 * ((t - pi * 1.1) / (2 * pi * 2.85)) ** .95]]; strip(SP, .9, C(T), '#8d887e', .05, 2.4); PW = Point(-3270, 458.5)
flat('paint', PW.buffer(8.6, 12), C(T + .07), 0, '#6f6b66'); flat('paint', PW.buffer(3.9, 10), C(T + .1), 0, '#e7e2d6'); M.box('paint', (X(-3270), Z(458.5)), (1, 1), 1.7, 1.0, T / S, T / S + .5, col='#33363a')
for k in range(7): a = np.array(N((3309 + k * 4.6, 450 + k * 3.2))[0]); strip([tuple(a), tuple(a + np.array((23, 30)) * (.9 - k * .05))], .45, C(T), '#a8a196', .04, 9) if PLZ.contains(LineString([tuple(a), tuple(a + np.array((23, 30)) * .9)])) else None
strip(N((3217, 377), (3262, 426)), 5.2, lambda x, z: gha(x, z), '#8a867e', .08, 3); rail(LineString(PIT.exterior.coords), 1.8, C(T), glass=True)
strip(LineString(N((3274, 381), (3256, 380), (3236, 392), (3222, 412), (3217, 434), (3222, 452))), 1.0, gha, '#9b958a', .07, 3)
# ══ 장충단로 옹벽: 윗돌·튀어나온 돌·난간 ══
WL = R_J.line.parallel_offset(21.2, 'left') if Point(N((3180, 490))[0]).distance(R_J.line.parallel_offset(21.2, 'left')) < Point(N((3180, 490))[0]).distance(R_J.line.parallel_offset(21.2, 'right')) else R_J.line.parallel_offset(21.2, 'right')
def wp(d):                                              # 옹벽 앞면의 점과 바깥 방향(도로 쪽)
    c = np.array(R_J.line.interpolate(d).coords[0]); a, b = [np.array(R_J.line.interpolate(d + k).coords[0]) for k in (-1, 1)]; u = (b - a) / np.hypot(*(b - a)); n = np.array((u[1], -u[0])); p0 = Point(c)
    if not SITE.contains(Point(c + n * 26)): n = -n
    lo, hi = 14., 27.
    for _ in range(18): m = (lo + hi) / 2; lo, hi = (lo, m) if SITE.contains(Point(c + n * m)) else (m, hi)
    return c + n * hi, -n, u
r_ = np.random.RandomState(5); PO = [22, 64, 74.5, 85, 116, 127]
for i in range(70):
    d = WDS[0] + 8 + (WDS[4] - WDS[0] - 8) * r_.rand()
    if any(abs(d - WDS[0] - v) < 7 for v in PO) or STP.distance(Point(wp(d)[0])) < 6: continue
    p, o, u = wp(d); y = float(OUT(*p)[0]); H_ = float(WHF(d)); q = y + H_ * r_.uniform(.3, .78); c = p + o * .5; M.box('gwall', (X(c[0]), Z(c[1])), u, .42, .5, q / S, q / S + .75, col='#d8cdb8')
_wl = [wp(d) for d in np.linspace(WDS[0] + 1, WDS[-1] - 1, 90)]
_wn = unary_union([STP.buffer(5), STC.buffer(5), R_E.buf(2)])
for (p, o, u), (q, _, _) in zip(_wl, _wl[1:]):
    if _wn.intersects(LineString([p, q])): continue
    a, b = p - o * .5, q - o * .5; v = b - a; c = (a + b) / 2; ya, yb = gh(*(p - o * 1.0)), gh(*(q - o * 1.0)); M.box('conc', (X(c[0]), Z(c[1])), v, np.hypot(*v) / 2 / S + .02, .42, min(ya, yb) / S - .2, ya / S + .22, col='#e6e4de', y1b=yb / S + .22)
def onwall(d, w, y0, h, m, out=.35):                    # 옹벽에 붙는 안내판(m)
    p, o, u = wp(d); q = wp(d + w * S / 2)[0]; r = wp(d - w * S / 2)[0]; v = q - r; v /= np.hypot(*v); a, b = p - v * w * S / 2 + o * 1.0, p + v * w * S / 2 + o * 1.0; y = float(OUT(*p)[0]) + y0 * S
    if (b - a) @ np.array((-o[1], o[0])) < 0: a, b = b, a
    a, b = (a, b) if np.cross(np.append(b - a, 0), np.append(o, 0))[2] > 0 else (b, a); face(G, m, a, b, y, y + h * S, 0.02); c = (a + b) / 2 - o * .45; M.box('paint', (X(c[0]), Z(c[1])), b - a, w / 2 + .12, .26, y / S - .12, y / S + h + .12, col='#7d8186')
for d, w, m in ((WDS[0] + 22, 6.4, 's_p5'), (WDS[0] + 64, 5.2, 's_p4'), (WDS[0] + 74.5, 5.2, 's_p1'), (WDS[0] + 85, 5.2, 's_p2'), (WDS[0] + 116, 5.2, 's_p3'), (WDS[0] + 127, 5.2, 's_p4')): onwall(d, w, 1.3, w * .56, m)
d = WDS[4] + 2; p, o, u = wp(d); c = p - o * 2.0; y = gh(*c); v = u if np.cross(np.append(u, 0), np.append(o, 0))[2] > 0 else -u; face(G, 's_wall', c - v * 9.5, c + v * 9.5, y + 1.0, y + 6.0, 0); [M.bar('steel', V(*(c + v * k), y - .3), V(*(c + v * k), y + 1.6), .05, n=4) for k in (-7.5, -4, 0, 4, 7.5)]
# ══ 세로 현수막 탑(교차로 모퉁이) ══
c = np.array(N((3236, 520))[0]); y = gh(*c); e = np.array((.72, -.69)); f_ = np.array((.69, .72)); hw = 3.6
for s in (-1, 1): [M.bar('steel', V(*(c + e * s * hw + f_ * q * hw), y - 1), V(*(c + e * s * hw + f_ * q * hw), y + 27.5), .09, n=4) for q in (-1, 1)]
cs = [c + e * hw * i + f_ * hw * j for i, j in ((1, 1), (1, -1), (-1, -1), (-1, 1))]
for i in range(4): a, b = cs[i], cs[(i + 1) % 4]; o = (a + b) / 2 - c; a, b = (a, b) if np.cross(np.append(b - a, 0), np.append(o, 0))[2] > 0 else (b, a); face(G, ('s_t1', 's_t2', 's_t1', 's_t3')[i], a, b, y + 4.5, y + 26.5, .12)
# ══ 글자 ══
a, b = HP[1], HP[2]; u = (b - a) / np.hypot(*(b - a)); L = np.hypot(*(b - a)); c = a + u * L * .74; face(G, 's_roof', c - u * 15, c + u * 15, h_(14.5), h_(14.5) + 7.3, .35); c = a + u * L * .5; face(G, 's_hae', c - u * 9, c + u * 9, h_(3.95), h_(3.95) + 3.55, 9.25)
for m, L0, hw, yy, r in (('s_sky', (3250, 338), 6.5, h_(3.75), 28.9),): d = np.array(N(L0)[0]) - SKC; d /= np.hypot(*d); c = np.array(SKC) + d * (r + .5); v = np.array((d[1], -d[0])); v = v if np.cross(np.append(v, 0), np.append(d, 0))[2] > 0 else -v; face(G, m, c - v * hw, c + v * hw, yy, yy + 3.2, .1)
a, b = DP_[1], DP_[2]; u = (b - a) / np.hypot(*(b - a)); c = (a + b) / 2; face(G, 's_dal', c - u * 9, c + u * 9, h_(9.6), h_(9.6) + 3.6, .3); u = (ms[1] - ms[0]) / np.hypot(*(ms[1] - ms[0])); c = ms[0] + u * 24; face(G, 's_mus', c - u * 11.5, c + u * 11.5, mh(11.1), mh(11.1) + 3.5, .3); c = ms[0] + u * 97; face(G, 's_byeol', c - u * 9, c + u * 9, mh(11.1), mh(11.1) + 3.4, .3)
# ══ 3·1독립운동기념탑 ══
p = np.array((-3085., 325.)); y0 = gh(*p) / S; o = np.array((1., .18)); o /= np.hypot(*o); cc = (X(p[0]), Z(p[1])); W_c = '#efece3'
for i, r in enumerate((5.6, 4.9, 4.2)): M.box('gran', cc, o, r, r, y0 + i * .22 - .1, y0 + (i + 1) * .22)
yb = y0 + .66; M.box('gran', cc, o, 2.9, 3.4, yb, yb + 1.1, col='#c9c7c0'); M.box('paint', cc, o, 2.55, 3.0, yb + 1.1, yb + 2.7, col='#8f9190'); M.box('gran', cc, o, 2.8, 3.3, yb + 2.7, yb + 3.3)
def shaft(r0, y_0, r1, y_1, n=8, col=W_c):
    R_ = lambda r, y, t: (cc[0] + (o[0] * cos(t) - o[1] * sin(t)) * r, y, cc[1] + (o[1] * cos(t) + o[0] * sin(t)) * r); th = np.linspace(pi / 8, 2 * pi + pi / 8, n + 1)
    for a, b in zip(th, th[1:]): M.quad('gran', R_(r0, y_0, b), R_(r0, y_0, a), R_(r1, y_1, a), R_(r1, y_1, b), col=col)
yt = yb + 3.3
for a in ((2.1, 0, 1.75, .9), (1.75, .9, 1.25, 10.2), (1.25, 10.2, 1.2, 11), (1.2, 11, 2.0, 11.7), (2.0, 11.7, 1.9, 12.3), (1.9, 12.3, 1.1, 12.9), (1.1, 12.9, .8, 14.2), (.8, 14.2, .02, 16.2)): shaft(a[0], yt + a[1], a[2], yt + a[3])
wall(MWALL, lambda t: 3.4 + 1.2 * sin(pi * t), 1.6, m='gran', st=3.4); q = P2((3100, 345.5), (3076, 352.3)); face(G, 's_mon', np.array(N((3099, 349.2))[0]), np.array(N((3079, 353))[0]), 19.0 + 1.2, 19.0 + 3.1, -1.15) if 0 else None
c0 = p + o * 2.62 * S; v = np.array((o[1], -o[0])); v = v if np.cross(np.append(v, 0), np.append(o, 0))[2] > 0 else -v; face(G, 's_mon', c0 - v * 4.3, c0 + v * 4.3, (yb + 1.55) * S, (yb + 2.3) * S, .12)
for q in N((3066, 343), (3062.5, 341)): y = gh(*q); M.bar('steel', V(*q, y), V(*q, y + 14), .06, n=5)
for s in (-1, 1): l = STP.parallel_offset(3.5, 'left' if s < 0 else 'right').intersection(SITE.buffer(-.9)); l = max(getattr(l, 'geoms', [l]), key=lambda q: q.length); wall(l, 1.0, .7, fSTL, 'brick', 4.); rail(l, 1.9, lambda x, z: fSTL(x, z) + .8, '#6a5544', 7)
# ══ 테니스장 ══
CRT = [((3050, 64), 0, 196), ((3024, 74), 0, 196), ((2996, 83), 0, 196), ((3066.4, 120.4), 1, 196), ((3039.4, 129.4), 1, 196), ((3012.6, 138.6), 1, 196), ((3059, 198), 2, 196), ((3031, 206.4), 2, 196), ((3108, 184), 3, 193)]
for c, k, ang in CRT:
    c = np.array(N(c)[0]); y = (CTH + [CCH])[k]; t = radians(ang - 90); d = np.array((cos(t), sin(t))); d = d if abs(d[1]) > abs(d[0]) else np.array((-d[1], d[0])); d = np.array((-abs(d[0]), abs(d[1]))); n = np.array((-d[1], d[0])); q = lambda a, b: tuple(c + d * a * S + n * b * S); cy = C(y)
    flat('paint', Polygon([q(-11.9, -5.5), q(11.9, -5.5), q(11.9, 5.5), q(-11.9, 5.5)]), C(y + .05), 0, '#3b4666')
    for l in ([(-11.9, -5.5), (11.9, -5.5)], [(-11.9, 5.5), (11.9, 5.5)], [(-11.9, -4.1), (11.9, -4.1)], [(-11.9, 4.1), (11.9, 4.1)], [(-11.9, -5.5), (-11.9, 5.5)], [(11.9, -5.5), (11.9, 5.5)], [(-6.4, -4.1), (-6.4, 4.1)], [(6.4, -4.1), (6.4, 4.1)], [(-6.4, 0), (6.4, 0)]): strip([q(*l[0]), q(*l[1])], .2, cy, '#f1f2f0', .09, 99)
    a, b = q(0, -6.2), q(0, 6.2); M.quad('mesh', V(*a, y + .1), V(*b, y + .1), V(*b, y + 1.6), V(*a, y + 1.6)); strip([a, b], .15, C(y), '#f4f4f2', 1.62, 99); [M.bar('paint', V(*e, y), V(*e, y + 1.7), .05, '#2c3238', 4) for e in (a, b)]
def fence(L, h=5.4, f=None, st=6.):
    l = LineString(L); n = max(1, round(l.length / st)); P = [np.array(l.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; Y_ = [float((f or gha)(*p)[0]) for p in P]
    for i in range(n): M.quad('mesh', V(*P[i], Y_[i]), V(*P[i + 1], Y_[i + 1]), V(*P[i + 1], Y_[i + 1] + h), V(*P[i], Y_[i] + h))
    for p, y in zip(P, Y_): M.bar('paint', V(*p, y - .2), V(*p, y + h), .05, '#22282e', 4)
fence(N((3060, 32.6), (2971.6, 60.4), (2987.4, 114.6)), f=C(CTH[0])); fence(N((2987.8, 116), (3007, 169.4)), f=C(CTH[1])); fence(N((3069, 167.6), (3006.6, 184.4)), f=C(CTH[2])); fence(N((3006.6, 184.4), (3021.2, 228.6), (3080.6, 218.6)), f=C(CTH[2])); fence(N((3074, 89.3), (2988, 115.2)), 3.4, C(CTH[1]))
for q, k in (((3036, 50), 0), ((3008, 58), 0), ((3070, 106), 1), ((3026, 133), 1), ((2994, 108), 1), ((3045, 175), 2), ((3018, 222), 2), ((3084, 168), 2), ((3084, 216), 2)): q = N(q)[0]; y = gh(*q); M.bar('steel', V(*q, y), V(*q, y + 15), .09, n=5); M.box('paint', (X(q[0]), Z(q[1])), (1, .3), .25, 1.3, (y + 14.6) / S, (y + 15.6) / S, col='#dfe3e6')
for q in ((3134, 185), (3084, 181), (3089.5, 202)): q = N(q)[0]; y = gh(*q); panel(M, np.array(q), (.1, 1), 8 if q[0] < -3100 else 6.5, 3.6, y + 4.6, .3, 4.6); 
for q, hx, hz, h, c in (((3109, 131), 3.5, 2.6, 3.0, '#d8d4c8'), ((3098, 127), 3.0, 2.0, 2.7, '#7d8c9a')): q = N(q)[0]; M.box('paint', (X(q[0]), Z(q[1])), (1, .3), hx, hz, gh(*q) / S - .2, gh(*q) / S + h, col=c)
a, b = P2((3013, 190), (3018.5, 205)); a, b = (b, a); face(G, 's_ten', a, b, CTH[2] + 1.6, CTH[2] + 5.2, .2) if 1 else None
# ══ 광장·길가 살림: 가로등, 긴 의자, 말뚝, 깃대, 버스 표지 ══
def lamp(q, h=6.2, T_=M):
    q = np.array(q); y = gh(*q); T_.bar('paint', V(*q, y - .2), V(*q, y + h), .1, '#e6e1d4', 6); T_.box('gran', (X(q[0]), Z(q[1])), (1, 0), .4, .4, y / S - .1, y / S + .5)
    for t in (0, 2.1, 4.2): e = q + np.array((cos(t), sin(t))) * 1.0; T_.bar('paint', V(*q, y + h - .2), V(*e, y + h + .2), .05, '#e6e1d4', 4); T_.blob(V(*e, y + h + .7), .34, '#fbf8ea', 1, 1, 'paint', 6, 3)
for q in N((3180, 478), (3199, 497), (3222, 508), (3172, 456), (3172, 400), (3300, 480), (3246, 352), (3208, 372), (3330, 250), (3196, 300), (3246, 536), (3110, 360), (3060, 300), (3058, 362)): lamp(q)
for q in N((3238, 340), (3246, 334), (3211, 440), (3216, 452), (3232, 470), (3250, 479), (3290, 487), (3256, 412), (3241, 431), (3284, 350)):      # 광장의 둥근 화분
    y = gh(*q); M.bar('conc', V(*q, y), V(*q, y + 1.0), .75, '#c9c4b8', 8); M.ico(V(*q, y + 2.3), 1.0, '#4d7264', int(abs(q[0])), .95)
for q, u in zip(N((3226, 452), (3232, 458), (3240, 464), (3208, 400), (3206, 412), (3250, 364), (3256, 370)), [(1, 1)] * 3 + [(0, 1)] * 2 + [(1, -1)] * 2): y = gh(*q); M.box('wood', (X(q[0]), Z(q[1])), u, 1.3, .35, y / S + .32, y / S + .46); [M.box('conc', (X(q[0]) + u[0] * s, Z(q[1]) + u[1] * s), u, .15, .3, y / S, y / S + .32) for s in (-.55, .55)]
for i, q in enumerate(N((3362, 462), (3365.5, 465.5), (3369, 469))): y = gh(*q); M.bar('steel', V(*q, y), V(*q, y + 19), .08, n=5)
y = gh(-3161.5, 409); [M.bar('steel', V(-3161.5 + 7.8 * cos(t), 409 + 7.8 * sin(t), y), V(-3161.5 + 7.8 * cos(t), 409 + 7.8 * sin(t), y + 5.2), .1, n=6) for t in np.linspace(0, 2 * pi, 7)[:-1]]; prism(M, FOUNT, y + 5.2, y + 5.9, 'conc', 'conc', tcol='#e3e6e8'); flat('conc', FOUNT, C(y + 5.2), 0, '#d5d5d0', up=False)      # 둥근 그늘 지붕
for i in range(19): t = i * 2.4; r = 1.9 * sqrt(i); flat('paint', Point(-3161.5 + r * cos(t), 409 + r * sin(t)).buffer(.75, 3), C(y + 5.95), 0, '#4a545c')
for q in N((3360, 496), (3352, 499)): y = gh(*q); M.bar('steel', V(*q, y), V(*q, y + 4), .05, n=4); R_ = [np.array(V(*q, y + 3.6)) + (1.5 * cos(t), 0, 1.5 * sin(t)) for t in np.linspace(0, 2 * pi, 9)]; [M.tri('paint', [V(*q, y + 4.6), R_[k_ + 1], R_[k_]], col='#f2efe6') for k_ in range(8)]
rail(LN((3187, 286), (3188, 250), (3188, 200), (3188, 150), (3183, 108), (3180, 72)), 1.8, lambda x, z: gha(x, z), '#5b6166', 6)
for a, b in ((R_E, 0),): pass
# 남산공원길 들머리 차단기·안내석
c = np.array(R_T.line.interpolate(38).coords[0]); u = np.array(R_T.line.interpolate(39).coords[0]) - c; n = np.array((-u[1], u[0])); n = n if SITE.distance(Point(c + n * 10)) < SITE.distance(Point(c - n * 10)) else -n; q = c + n * 12.6; y = gh(*q); M.box('paint', (X(q[0]), Z(q[1])), u, .25, .25, y / S, y / S + 1.1, col='#e0a92e')
# ══ 숲과 나무 ══
no = unary_union([BLD, DAL, BAK, ANX, MECH, MECH2, SKY, MUS, MUSB, EG1, EG2, PAV1, PAV2, PIT, MP]).buffer(4.5).union(unary_union([PARK, D_LOOP, D_FRONT, D_BACK, D_N, D_RB, CROW, PLZ, CAFE, TURF, FOUNT.buffer(4), MON.buffer(6), MPLZ, CPV, CCS, *CT]).buffer(2.6)).union(STP.buffer(6.5)).union(STC.buffer(6)).union(Point(-3236, 520).buffer(8)).union(unary_union([l.buffer(5) for l in MPATH + [MWALL]])).union(WSTR.buffer(3.4))
def pine(T_, x, z, k=1., s=0):                          # 소나무: 원뿔 3단
    y = gh(x, z) / S; h = 9.6 * k; c = (X(x), Z(z)); T_.bar('paint', (c[0], y - .4, c[1]), (c[0], y + h * .4, c[1]), .18 * k, '#7d553c', 4)
    for i, (a0, a1, r) in enumerate(((.2, .58, 2.3), (.42, .8, 1.8), (.64, 1.04, 1.2))): T_.cone5((c[0], y + h * a0, c[1]), r * k, h * (a1 - a0), ('#4a7040', '#52793f', '#446a3c')[s % 3], s + i)
def leaf(T_, x, z, k=1., col='#5f8a3c', s=0):           # 둥근 활엽수·단풍: 덩어리 2개
    y = gh(x, z); h = 8.4 * k * S; T_.bar('paint', V(x, z, y - .5), V(x, z, y + h * .6), .17 * k, '#5b4a3c', 4); t = s * 2.4
    for i, (d, a, r) in enumerate(((0, .78, 2.6), (1.9, .58, 1.9))): T_.ico(V(x + d * cos(t) * k, z + d * sin(t) * k, y + h * a), r * k, col, s * 5 + i)
TR = []; fre = SITE.difference(no).buffer(-1.5); shapely.prepare(fre); b = SITE.bounds; park_ = LAWN.union(MLAWN); shapely.prepare(park_)
CAND = np.stack([rnd.uniform(b[0], b[2], 26000), rnd.uniform(b[1], b[3], 26000)], 1); CAND = CAND[shapely.contains_xy(fre, *CAND.T)]; grid = {}
for p in CAND:
    pk = shapely.contains_xy(park_, *p); gap = 19. if pk else 14.1; k_ = (int(p[0] // 19), int(p[1] // 19)); nb = [q for i in (-1, 0, 1) for j in (-1, 0, 1) for q in grid.get((k_[0] + i, k_[1] + j), [])]
    if all(np.hypot(*(p - q)) > gap for q in nb): grid.setdefault(k_, []).append(p); TR.append((p, pk))
print('나무', len(TR), '풀밭', sum(k for _, k in TR)); CL = ('#5f8a3c', '#6c9442', '#507a38', '#7d9a45', '#587f3e')
for i, (p, pk) in enumerate(TR):
    k_ = .82 + .42 * rnd.rand(); q = rnd.rand(); pine(F, *p, k_, i) if q < (.6 if pk else .46) else leaf(F, *p, k_, CL[rnd.randint(5)], i)
PL = []
for q in N((3222, 353), (3206, 390), (3206, 404), (3234, 414), (3232, 456), (3285, 394), (3336, 460), (3292, 222), (3276, 234), (3256, 250), (3296, 166), (3320, 138), (3300, 139), (3250, 143), (3222, 145), (3340, 230), (3317, 282), (3311, 328), (3240, 303)):
    if all(np.hypot(q[0] - w[0], q[1] - w[1]) > 14 for w in PL): PL.append(q)
for i, q in enumerate(PL): (pine if i % 4 == 0 else leaf)(F, *q, .62 + .12 * (i % 3), *(() if i % 4 == 0 else (('#6f9440', '#8d5a3a', '#5f8a3c')[i % 3 if i != 5 else 1],)), s=i)
bs = unary_union([LAWN, MLAWN, *GARD, *GR2]).intersection(SITE).difference(unary_union([EG1, EG2, FOUNT, MON, WSTR, STP.buffer(4), STC.buffer(7), D_LOOP, *[l.buffer(3) for l in MPATH]]).buffer(1.5)); shapely.prepare(bs); nb = 0; bb = bs.bounds
while nb < 150:
    p = (rnd.uniform(bb[0], bb[2]), rnd.uniform(bb[1], bb[3]))
    if shapely.contains_xy(bs, *p): nb += 1; F.ico(V(*p, gh(*p) + .5), .6 + .55 * rnd.rand(), ('#4f7a34', '#6d7f38', '#8a5a3c', '#5c8238')[rnd.randint(4)], nb, .7)
if __name__ == '__main__':
    O = sys.argv[1]; os.makedirs(O, exist_ok=True); [m.write(f'{O}/{n}.glb') for n, m in (('danji', M), ('hall', B), ('forest', F), ('signs', G))]

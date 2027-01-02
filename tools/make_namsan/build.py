# 모델 만들기: python3 build.py 출력폴더 → bb(백범광장)·top(위 광장 땅)·climb(오름길)·ahn(안중근의사기념관)·lib(남산도서관)·exh(유적전시관) .glb
import sys, random
from ground import *
import tex
from kit import *
from shapely.geometry import box as SBX
OUTD = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/out'; os.makedirs(OUTD, exist_ok=True); Q = random.Random(5)
ORG = dict(bb=(-6260, -60), top=(-5880, 160), climb=(-5340, 190), ahn=(-6048, 198), lib=(-5917, 282), exh=(-5780, 160))
class Loc:                                              # 모델마다 원점이 다르다
    def __init__(s, k): s.k, (s.ox, s.oz), s.M = k, ORG[k], Mesh()
    def X(s, x): return (x - s.ox) / S
    def Z(s, z): return (z - s.oz) / S
    def P(s, x, z, h): return (s.X(x), h / S, s.Z(z))
    def fr(s, x, z, a=0): return Fr(s.X(x), s.Z(z), a)
LC = {k: Loc(k) for k in ORG}
# ══ 바닥 ══
CELL = 7.
def ground(L, G, clip=None):
    for n, g, f, m in G.reg:
        for part in (geoms(g.intersection(clip), .3) if clip is not None else [g]):
            V, I = [], []
            for c in cells(part, CELL):
                v, t = tris(c); I.append(t + sum(len(q) for q in V)); V.append(v)
            if not V: continue
            V = np.vstack(V); I = np.vstack(I); a = V[I]; cw = (a[:, 1, 0] - a[:, 0, 0]) * (a[:, 2, 1] - a[:, 0, 1]) - (a[:, 1, 1] - a[:, 0, 1]) * (a[:, 2, 0] - a[:, 0, 0]); I = np.where(cw[:, None] > 0, I[:, ::-1], I); h = f(V[:, 0], V[:, 1]); e = .8
            gx = (f(V[:, 0] + e, V[:, 1]) - f(V[:, 0] - e, V[:, 1])) / (2 * e); gz = (f(V[:, 0], V[:, 1] + e) - f(V[:, 0], V[:, 1] - e)) / (2 * e); N = np.stack([-gx, np.ones(len(V)), -gz], 1); w, hh = tex.TEX[m][1:3]
            L.M.tri_arr(m, np.stack([(V[:, 0] - L.ox) / S, h / S, (V[:, 1] - L.oz) / S], 1), N, np.stack([V[:, 0] / S / w, V[:, 1] / S / hh], 1), I)
        for ring in [g.exterior] + list(g.interiors):   # 옆면: 이웃보다 높으면 그만큼 벽, 아니면 이음매만 가린다
            l = LineString(ring.coords); k = max(3, int(l.length / 3.5)); ds = sorted(set(np.round(np.linspace(0, l.length, k + 1), 3)) | {round(l.project(Point(c)), 3) for c in ring.coords[:-1]}); p = np.array([l.interpolate(d).coords[0] for d in ds]); a, b = p[:-1], p[1:]; d = b - a; ln = np.hypot(*d.T); ok = ln > .05; a, b, d, ln = a[ok], b[ok], d[ok], ln[ok]; n_ = np.stack([d[:, 1], -d[:, 0]], 1) / ln[:, None]
            mid = (a + b) / 2; inn = shapely.contains_xy(g, *(mid + n_ * .12).T); n_[inn] *= -1; flip = inn
            if clip is not None: q = shapely.contains_xy(clip, *mid.T)
            else: q = np.ones(len(a), bool)
            ins = shapely.contains_xy(G.site, *(mid + n_ * .3).T); ha, hb = f(*a.T), f(*b.T); oa, ob = [np.where(ins, G.gha(*(v + n_ * .3).T), outer(*(v + n_ * .3).T) - .2) for v in (a, b)]
            for i in np.nonzero(q)[0]:
                dr = max(ha[i] - oa[i], hb[i] - ob[i]); A, B = (a[i], b[i]) if not flip[i] else (b[i], a[i]); hA, hB, lA, lB = (ha[i], hb[i], oa[i], ob[i]) if not flip[i] else (hb[i], ha[i], ob[i], oa[i])
                if dr < .05: lA, lB = hA - .35, hB - .35; mt = m
                else: lA, lB = min(lA, hA) - .45, min(lB, hB) - .45; mt = ('wallst' if n not in ('path', 'pl', 'plaza', 'park', 'lib') else 'gran') if dr > 1.0 else ('gran' if n not in ('forest', 'lawn', 'lawn2', 'grass') else m)
                L.M.poly(mt, [L.P(*B, lB), L.P(*A, lA), L.P(*A, hA), L.P(*B, hB)])
SPL = -5545.
ground(LC['bb'], GA); ground(LC['top'], GB, SBX(-7000, -2000, SPL, 2000)); ground(LC['climb'], GB, SBX(SPL, -2000, 0, 2000))
def apron(L, G, clip=None):                             # 길가: 보도 바깥선의 톱니 틈으로 땅이 비치지 않게 보도 밑으로 포장을 조금 내민다
    l = G.site.exterior; ds = np.arange(0, l.length, 2.5); P = np.array([l.interpolate(d).coords[0] for d in np.append(ds, 0)])
    for a, b in zip(P, P[1:]):
        m = (a + b) / 2
        if near(*m)[0] > .8 or (clip is not None and not clip.contains(Point(m))) or np.hypot(*(b - a)) < .01: continue
        d = (b - a) / np.hypot(*(b - a)); n = np.array((d[1], -d[0])); n = n if not G.site.contains(Point(m + n * .5)) else -n; q = [a - n * .1, b - n * .1, b + n * 2, a + n * 2]; h = [float(OUT(*p)[0]) - .1 for p in (a, b)]; L.M.up('paver', [L.P(*q[0], h[0]), L.P(*q[1], h[1]), L.P(*q[2], h[1]), L.P(*q[3], h[0])])
apron(LC['bb'], GA); apron(LC['top'], GB)
def lip(L, G, clip):                                    # 숲 가장자리: 게임 땅과 맞닿는 톱니를 숲 바닥을 조금 내밀어 덮는다
    l = G.site.exterior; P = np.array([l.interpolate(d).coords[0] for d in np.append(np.arange(0, l.length, 2.5), 0)]); N = []
    for p, q in zip(np.roll(P[:-1], 1, 0), np.roll(P[:-1], -1, 0)): d = (q - p) / max(1e-6, np.hypot(*(q - p))); N.append((d[1], -d[0]))
    N = np.array(N + N[:1]); m = P + N * .5; N[shapely.contains_xy(G.site, *m.T)] *= -1; top = lambda Q, r=2.4: np.max([outer(*(Q + np.array(o) * r).T) for o in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))], 0)
    rows = [(P - N * .6, G.gha(*(P - N * .6).T) + .02)] + [(P + N * k, top(P + N * k) + e) for k, e in ((.2, .25), (1.6, .3), (3.4, .2), (4.6, -1.6))]; rows[1] = (rows[1][0], np.maximum(rows[1][1], rows[0][1]))
    for i in range(len(P) - 1):
        c = (P[i] + P[i + 1]) / 2
        if near(*c)[0] < 6 or not clip.contains(Point(c)) or TWR.distance(Point(c)) < 4.5 or STEPS.g.distance(Point(c)) < 3: continue
        for (a, ha), (b, hb) in zip(rows, rows[1:]): L.M.up('forest', [L.P(*a[i], float(ha[i])), L.P(*a[i + 1], float(ha[i + 1])), L.P(*b[i + 1], float(hb[i + 1])), L.P(*b[i], float(hb[i]))])
lip(LC['climb'], GB, SBX(SPL, -2000, 0, 2000)); lip(LC['top'], GB, SBX(-7000, -2000, SPL, 2000))
# ══ 작은 것들 ══
def ga(L, x, z): return float((GA if SA.contains(Point(x, z)) else GB).gha(x, z)[0])
def bench(L, x, z, a=0, y=None):
    f = L.fr(x, z, a); y = (ga(L, x, z) if y is None else y) / S; M = L.M
    for b in (-.18, 0, .18): box(M, 'wood', f, -.85, .85, b - .07, b + .07, y + .42, y + .47)
    for b in (.1, .3): box(M, 'wood', f, -.85, .85, .27, .31, y + .5 + b, y + .62 + b)
    for c in (-.65, .65): box(M, 'paint', f, c - .04, c + .04, -.22, .3, y, y + .42, '#3c3f41', 'nsew'); box(M, 'paint', f, c - .04, c + .04, .26, .31, y, y + .95, '#3c3f41', 'nsew')
def lamp(L, x, z, y=None):
    y = (ga(L, x, z) if y is None else y) / S; X_, Z_ = L.X(x), L.Z(z); cyl(L.M, 'paint', X_, Z_, y - .2, y + 3.4, .07, .05, 6, '#3d4143'); cyl(L.M, 'paint', X_, Z_, y + 3.4, y + 3.85, .16, .2, 8, '#f3ead2'); cyl(L.M, 'paint', X_, Z_, y + 3.85, y + 3.95, .26, .05, 8, '#3d4143')
def board(L, x, z, k, to, y=None):                      # 안내판(to 쪽을 본다)
    w, h = tex.TEX[k][1:3]; y = (ga(L, x, z) if y is None else y) / S; d = np.array(to, float) - (x, z); a = atan2(-d[0], d[1]); f = L.fr(x, z, a)
    for c in (-w / 2 + .08, w / 2 - .08): box(L.M, 'paint', f, c - .05, c + .05, -.05, .05, y - .2, y + .7 + h, '#4a4d4c')
    box(L.M, 'paint', f, -w / 2, w / 2, -.04, .03, y + .6, y + .6 + h, '#4a4d4c', 'newtb'); L.M.poly(k, [f(-w / 2, .035, y + .6), f(w / 2, .035, y + .6), f(w / 2, .035, y + .6 + h), f(-w / 2, .035, y + .6 + h)], [(0, 1), (1, 1), (1, 0), (0, 0)])
def sgn(L, k, f, a0, b, y0, face=1, w=None):            # 벽 간판: b면에 붙임(face 1 = +b를 본다)
    w0, h0 = tex.TEX[k][1:3]; w = w or w0; h = h0 * w / w0; q = [f(a0, b, y0), f(a0 + w, b, y0), f(a0 + w, b, y0 + h), f(a0, b, y0 + h)]; L.M.poly(k, q if face > 0 else [f(a0 + w, b, y0), f(a0, b, y0), f(a0, b, y0 + h), f(a0 + w, b, y0 + h)], [(0, 1), (1, 1), (1, 0), (0, 0)])
def rail(L, P, hf, h=1.05, m='wood', col=None, step=2.1, rails=(1., .55), pw=.1):      # 난간: raw 점들, 높이 함수
    l = LineString(P); n = max(1, round(l.length / S / step)); V = [l.interpolate(l.length * i / n).coords[0] for i in range(n + 1)]; V = [L.P(x, z, hf(x, z)) for x, z in V]
    for v in V: bar(L.M, m, (v[0], v[1] - .15, v[2]), (v[0], v[1] + h, v[2]), pw, col)
    for a, b in zip(V, V[1:]):
        for t in rails: bar(L.M, m, (a[0], a[1] + t * h, a[2]), (b[0], b[1] + t * h, b[2]), pw * .65, col)
LEAF = dict(r=['#6d8f48', '#5f8340', '#789a50', '#587a3c', '#82a058'], g=['#c9a93c', '#d4b548'], m=['#b06a3c', '#a8503c', '#c98a48'], p=['#44693f', '#4d7445', '#3c603a'])
def tree(L, x, z, s, k, y=None):                        # 나무 규칙: 20면 덩어리 2개, 소나무는 5면 원뿔 3단
    y = (ga(L, x, z) if y is None else y) / S; X_, Z_ = L.X(x), L.Z(z); H = 8.2 * s; cyl(L.M, 'paint', X_, Z_, y - .4, y + H * .55, .2 * s, .12 * s, 4, '#6b5744', False); c = Q.choice(LEAF[k])
    if k == 'p':
        for i in range(3): cyl(L.M, 'leaf', X_, Z_, y + H * (.34 + i * .2), y + H * (.34 + i * .2) + 2.9 * s, (2.3 - i * .55) * s, .05, 5, c, False, i)
    else: blob(L.M, X_, y + H * .68, Z_, 2.7 * s, 2.4 * s, c, Q); blob(L.M, X_ + Q.uniform(-1.2, 1.2) * s, y + H * .5, Z_ + Q.uniform(-1.2, 1.2) * s, 2.0 * s, 1.6 * s, c, Q)
def forest(L, g, n, gap=14.5, G=None):
    b = g.bounds; P = []; GR = {}; shapely.prepare(g)
    for _ in range(n * 60):
        if len(P) >= n: break
        p = (Q.uniform(b[0], b[2]), Q.uniform(b[1], b[3])); k = (int(p[0] // gap), int(p[1] // gap))
        if any(dist(p, q) < gap for a in (-1, 0, 1) for c in (-1, 0, 1) for q in GR.get((k[0] + a, k[1] + c), ())) or not g.contains(Point(p)): continue
        P.append(p); GR.setdefault(k, []).append(p)
    H = G.gha(*np.array(P).T)
    for p, h in zip(P, H): r = Q.random(); tree(L, *p, Q.uniform(.85, 1.3), 'p' if r < .2 else 'm' if r < .27 else 'g' if r < .31 else 'r', h)
    print('나무', L.k, len(P))
def shrub(L, x, z, s=.7, c='#5f7f45', y=None): y = (ga(L, x, z) if y is None else y) / S; blob(L.M, L.X(x), y + s * .55, L.Z(z), s, s * .8, c, Q)
def giwa_roof(L, f, a, b, y, h, ov=1.1, col=None):      # 팔작 비슷한 기와지붕: 반폭 a·b(미터), 처마 높이 y, 용마루 높이 y+h
    A, B = a + ov, b + ov; r = a * .62; M = L.M; up = .35
    c = [f(-A, -B, y + up), f(A, -B, y + up), f(A, B, y + up), f(-A, B, y + up)]; m0, m1, m2, m3 = f(0, -B, y), f(A, 0, y), f(0, B, y), f(-A, 0, y); g0, g1 = f(-r, 0, y + h), f(r, 0, y + h); w = lambda *q: M.poly('giwa', q)
    def tuv(pts, dv): M.poly('giwa', pts, [((np.array(p) @ dv[0]) / 2.6, (np.array(p) @ dv[1]) / 2.6) for p in pts])
    ua = np.array(f(1, 0, 0)) - np.array(f(0, 0, 0)); ub = np.array(f(0, 1, 0)) - np.array(f(0, 0, 0)); yv = np.array((0, 1., 0))
    tuv([c[3], m2, g0], (ua, yv)); tuv([m2, g1, g0], (ua, yv)); tuv([m2, c[2], g1], (ua, yv)); tuv([c[1], m0, g1], (ua, yv)); tuv([m0, g0, g1], (ua, yv)); tuv([m0, c[0], g0], (ua, yv)); tuv([c[2], m1, g1], (ub, yv)); tuv([m1, c[1], g1], (ub, yv)); tuv([c[0], m3, g0], (ub, yv)); tuv([m3, c[3], g0], (ub, yv))
    M.poly('dan', [c[0], m0, c[1], m1, c[2], m2, c[3], m3][::1], None); bar(M, 'giwa', g0, g1, .45); [bar(M, 'giwa', g, q, .3) for g, q in ((g0, c[0]), (g0, c[3]), (g1, c[1]), (g1, c[2]))]
# ══ 동상 ══
BZ = '#5a4a38'
def pedestal(L, x, z, w, d, h, a, k=None, y=None):
    f = L.fr(x, z, a); y = (ga(L, x, z) if y is None else y) / S; box(L.M, 'gran', f, -w / 2 - .5, w / 2 + .5, -d / 2 - .5, d / 2 + .5, y - .2, y + .25); box(L.M, 'gran', f, -w / 2 - .2, w / 2 + .2, -d / 2 - .2, d / 2 + .2, y + .25, y + .5); box(L.M, 'gran', f, -w / 2, w / 2, -d / 2, d / 2, y + .5, y + h)
    if k: sgn(L, k, f, -min(w * .9, 2.2) / 2, d / 2 + .02, y + h * .45, 1, min(w * .9, 2.2))
    return f, y + h
def man(L, f, y, s=1., coat=True, arm=0, a=0):           # 두루마기 차림으로 선 사람
    M = L.M; p = lambda q, r, h: f(q * s, r * s, y + h * s); c0 = p(0, 0, 0); cyl(M, 'bronze', c0[0], c0[2], y, y + 1.05 * s, .36 * s, .27 * s, 10, BZ); cyl(M, 'bronze', c0[0], c0[2], y + 1.05 * s, y + 1.5 * s, .27 * s, .3 * s, 10, BZ); ball(M, 'bronze', c0[0], y + 1.48 * s, c0[2], .3 * s, .12 * s, .2 * s, BZ, a); ball(M, 'bronze', c0[0], y + 1.76 * s, c0[2], .12 * s, .17 * s, .13 * s, BZ)
    bar(M, 'bronze', p(-.3, 0, 1.45), p(-.36, .08, .8), .13 * s, BZ); bar(M, 'bronze', p(.3, 0, 1.45), p(.4, .1, 1.1) if arm else p(.36, .08, .8), .13 * s, BZ)
    if arm: bar(M, 'bronze', p(.4, .1, 1.1), p(.38, .5, 1.55), .11 * s, BZ)
f, y = pedestal(LC['bb'], -6127, -98, 3, 3, 3.6, radians(38) + 0, 'k_kim', 31); man(LC['bb'], f, y, 2.1, arm=1)                     # 백범 김구 선생 상
f, y = pedestal(LC['bb'], -6212, -138, 3.2, 3, 2.6, radians(32), 'k_lee', 28.4); M = LC['bb'].M                                          # 성재 이시영 선생 상(앉은 모습)
for (a0, a1, b0, b1, h0, h1) in ((-.9, .9, -1, .5, 0, .9), (-.9, .9, -1, -.7, .9, 2.3), (-.95, -.7, -1, .5, .9, 1.35), (.7, .95, -1, .5, .9, 1.35)): box(M, 'bronze', f, a0, a1, b0, b1, y + h0, y + h1, BZ)
c0 = f(0, -.35, 0); cyl(M, 'bronze', c0[0], c0[2], y + .9, y + 2.2, .5, .42, 10, BZ); c1 = f(0, .35, 0); box(M, 'bronze', f, -.5, .5, -.3, .75, y + .9, y + 1.25, BZ); box(M, 'bronze', f, -.5, .5, .5, .8, y, y + 1.0, BZ); ball(M, 'bronze', c0[0], y + 2.5, c0[2], .21, .28, .23, BZ)
f, y = pedestal(LC['bb'], -6371, -196, 2.6, 5, 3.8, radians(150), 'k_yu', None); hb = f(0, 0, 0)                                       # 김유신 장군 상(말 탄 모습)
ball(M, 'bronze', hb[0], y + 2.3, hb[2], .6, .62, 1.35, BZ, radians(150)); [bar(M, 'bronze', f(a, b, y + 1.9), f(a * 1.05, b + (.25 if b > 0 else -.1), y), .24, BZ) for a in (-.32, .32) for b in (-.9, .85)]; bar(M, 'bronze', f(0, 1.0, y + 2.5), f(0, 1.75, y + 3.5), .46, BZ); bar(M, 'bronze', f(0, 1.65, y + 3.5), f(0, 2.25, y + 3.15), .32, BZ); bar(M, 'bronze', f(0, -1.25, y + 2.5), f(0, -1.75, y + 1.4), .2, BZ)
g_ = f(0, -.1, 0); cyl(M, 'bronze', g_[0], g_[2], y + 2.7, y + 3.9, .42, .36, 10, BZ); ball(M, 'bronze', g_[0], y + 4.2, g_[2], .2, .28, .22, BZ); cyl(M, 'bronze', g_[0], g_[2], y + 4.3, y + 4.62, .24, .05, 8, BZ); [bar(M, 'bronze', f(a * .4, -.1, y + 2.8), f(a * .72, .25, y + 1.7), .24, BZ) for a in (-1, 1)]; bar(M, 'bronze', f(.4, 0, y + 3.7), f(.9, .5, y + 4.5), .17, BZ); bar(M, 'bronze', f(.9, .5, y + 4.3), f(1.0, .9, y + 6.0), .07, BZ); bar(M, 'bronze', f(-.4, 0, y + 3.7), f(-.3, .8, y + 3.1), .17, BZ)
# ══ 백범광장 ══
L = LC['bb']; M = L.M
def steps_band(L, line, n, d, h0, dh, m='gran'):         # 넓은 계단 줄: line(raw 두 점) 에서 오른쪽(법선)으로 n단
    a, b = [np.array(v, float) for v in line]; u = (b - a) / np.hypot(*(b - a)); nn = np.array((-u[1], u[0]))
    for i in range(n): p, q = a + nn * d * i, b + nn * d * i; r, s = b + nn * d * n, a + nn * d * n; h = h0 + dh * (i + 1); L.M.up(m, [L.P(*p, h), L.P(*q, h), L.P(*r, h), L.P(*s, h)]); L.M.poly(m, [L.P(*q, h - dh - .05), L.P(*p, h - dh - .05), L.P(*p, h), L.P(*q, h)])
cx, cz = -6037.5, -83; hf = L.fr(cx, cz, atan2(17.5, 26)); y = 31.4 / S                  # 호현당(한옥)
box(M, 'gran', hf, -9.6, 9.6, -5.4, 5.4, y - .3, y + .6)
for a in np.linspace(-8.4, 8.4, 6):
    for b in (-4, 4): c = hf(a, b, 0); cyl(M, 'wood', c[0], c[2], y + .6, y + 3.5, .17, n=8)
box(M, 'plas', hf, -8.3, 8.3, -3.9, 2.2, y + .6, y + 3.3, None, 'nsew'); box(M, 'wood', hf, -8.5, 8.5, -4.1, 4.1, y + 3.3, y + 3.6); box(M, 'wood', hf, -8.4, 8.4, 2.2, 4.0, y + .6, y + .95)
for i in range(5): a = -8.4 + 3.36 * i; box(M, 'wood', hf, a + .35, a + 3.0, 2.2, 2.26, y + 1.0, y + 3.0, None, 's'); box(M, 'plas', hf, a + .5, a + 1.6, 2.26, 2.28, y + 1.15, y + 2.85, None, 's'); box(M, 'plas', hf, a + 1.75, a + 2.85, 2.26, 2.28, y + 1.15, y + 2.85, None, 's')
giwa_roof(L, hf, 8.6, 4.2, y + 3.5, 3.0, 1.3); sgn(L, 's_ho', hf, -.95, 4.14, y + 2.75)
for l, c in (([(-6115, -62), (-6163, -95)], None),): steps_band(L, (l[0], l[1]), 3, 1.2, 29.5, .5)
for a, b in (((-6241, -136), (-6199, -113)),): bar(M, 'gran', L.P(*a, 28.5), L.P(*b, 28.5), .5)
for p, a in (((-6250, -105), 1.2), ((-6246, -62), 1.9), ((-6215, -47), 3.1), ((-6180, -46), 3.1), ((-6190, -108), .3), ((-6290, -60), 2.9), ((-6350, -84), 2.6), ((-6430, -137), 2.5), ((-6150, -14), 2.6), ((-6206, 12), 2.5)): bench(L, *p, a)
for P_ in PA:
    if P_.n in ('들머리', '분홍 벽돌길', '성곽 아랫길', '윗길'):
        for d in np.arange(12, P_.L - 6, 46): c, e = P_.l.interpolate(d), P_.l.interpolate(d + .5); u = np.array((e.x - c.x, e.y - c.y)); u /= np.hypot(*u); q = (c.x + u[1] * (P_.w / 2 + 1.6), c.y - u[0] * (P_.w / 2 + 1.6)); SA.contains(Point(q)) and lamp(L, *q)
board(L, -6488, -212, 'b_bb', (-6500, -235)); board(L, -6246, -126, 'b_bb', (-6256, -118))
for i in range(5): cyl(M, 'gran', L.X(-6489 + i * 3.4), L.Z(-226.5 - i * .6), -2.4 / S - .2, -2.4 / S + .7, .14, n=8)
PTHA = unary_union([p.g.buffer(3.4) for p in PA]); WLA = LineString([(-6506.8, -155.7), (-6503.5, -134), (-6489.6, -116.8), (-6460, -101), (-6396, -75.5), (-6339, -35.4), (-6314, -18.5), (-6289, -17.7), (-6245.5, -30)]).buffer(15)
FA = SA.buffer(-4).difference(unary_union([PTHA, WLA, LAWN.buffer(7), KIM.buffer(4), LEE.buffer(4), YUS.buffer(5), HAN.buffer(8), HANY.buffer(3), HPK.buffer(3), HPV.buffer(2), DECK.buffer(7), PG((-6130, 60), (-6060, -10), (-6080, -40), (-6150, 20))])); forest(L, FA, 210, 15, GA)
for _ in range(40): d = Q.uniform(0, PA[2].L); c = PA[2].l.interpolate(d); q = (c.x + Q.choice((-1, 1)) * Q.uniform(4, 6), c.y + Q.uniform(-3, 3)); SA.buffer(-3).contains(Point(q)) and not unary_union([p.g for p in PA]).buffer(1.5).contains(Point(q)) and shrub(L, *q, Q.uniform(.5, .9), Q.choice(('#6c8a4a', '#87995a', '#a56a78')))
# ══ 굴(소월로3길 위를 덮은 땅) ══
L = LC['top']; M = L.M; n = 16; W2 = R_3.w / 2 + R_3.sw + .8; rows = []
for i in range(n + 1):
    d = TS0 + (TS1 - TS0) * i / n; c, e = R_3.line.interpolate(d), R_3.line.interpolate(d + .3); u = np.array((e.x - c.x, e.y - c.y)); u /= np.hypot(*u); nn = np.array((-u[1], u[0])); rows.append((np.array((c.x, c.y)), nn, u, float(R_3.f(d)), float(DKH(c.x, c.y)[0])))
off = np.linspace(-W2, W2, 9)
for (c0_, n0, _, r0, d0), (c1_, n1, _, r1, d1) in zip(rows, rows[1:]):
    for a, b in zip(off, off[1:]): q = [c0_ + n0 * a, c1_ + n1 * a, c1_ + n1 * b, c0_ + n0 * b]; brick = None; M.up('grass', [L.P(*q[0], d0), L.P(*q[1], d1), L.P(*q[2], d1), L.P(*q[3], d0)])
    t0, t1 = d0 - 1.1, d1 - 1.1; M.up('conc', [L.P(*(c0_ - n0 * W2), t0), L.P(*(c0_ + n0 * W2), t0), L.P(*(c1_ + n1 * W2), t1), L.P(*(c1_ - n1 * W2), t1)], None, True)
    for s_ in (-1, 1): q0, q1 = c0_ + n0 * (W2 - .6) * s_, c1_ + n1 * (W2 - .6) * s_; v = [L.P(*q0, r0 - .3), L.P(*q1, r1 - .3), L.P(*q1, t1), L.P(*q0, t0)]; M.poly('conc', v if s_ < 0 else v[::-1]); M.poly('paint', [tuple(np.array(p) + np.array((n0[0], 0, n0[1])) * (-s_ * .03)) for p in ([L.P(*q0, t0 - 1.6), L.P(*q1, t1 - 1.6), L.P(*q1, t1 - 1.2), L.P(*q0, t0 - 1.2)] if s_ < 0 else [L.P(*q0, t0 - 1.2), L.P(*q1, t1 - 1.2), L.P(*q1, t1 - 1.6), L.P(*q0, t0 - 1.6)])], None, '#f6edcf')
for k_, sg_ in ((0, -1), (n, 1)):                        # 굴 입구: 둥근 아치 벽
    c, nn, u, r, d = rows[k_]; ov = c + u * sg_ * .5; top = d + 1.5; ht = d - 1.1 - r; N_ = 14; hw = W2 - .6; arch = [(-hw + 2 * hw * i / N_, r + ht * (.62 + .38 * sqrt(max(0, 1 - (2 * i / N_ - 1) ** 2)))) for i in range(N_ + 1)]
    for (a, ha), (b, hb) in zip(arch, arch[1:]): q = [L.P(*(ov + nn * a), ha), L.P(*(ov + nn * b), hb), L.P(*(ov + nn * b), top), L.P(*(ov + nn * a), top)]; M.poly('gran', q if sg_ < 0 else q[::-1]); q2 = [L.P(*(ov + nn * a), ha), L.P(*(ov + nn * b), hb), L.P(*(ov - u * sg_ * 1.2 + nn * b), hb), L.P(*(ov - u * sg_ * 1.2 + nn * a), ha)]; M.poly('conc', q2 if sg_ > 0 else q2[::-1])
    for s_ in (-1, 1): w_ = [ov + nn * s_ * hw, ov + nn * s_ * (hw + 8) + u * sg_ * 2.5]; q = [L.P(*w_[0], r - .5), L.P(*w_[1], r - .5), L.P(*w_[1], top - 5), L.P(*w_[0], top)]; M.poly('wallst', q if (sg_ < 0) == (s_ > 0) else q[::-1])
    P0_, P1_ = ov - nn * (hw + 1), ov + nn * (hw + 1); bar(M, 'gran', L.P(*P0_, top), L.P(*P1_, top), .7, None, .35); bar(M, 'gran', L.P(*(P0_ - u * sg_ * .8), top - .8), L.P(*(P1_ - u * sg_ * .8), top - .8), .5, None, 1.1)
bl = curve([(-6092, 2), (-6079, 10), (-6066, 22), (-6060, 30)]); ww = 3.2; m_ = int(bl.length / 3)          # 덮은 땅 위 벽돌길
for i in range(m_): d = [bl.length * (i + k) / m_ for k in (0, 1)]; pp = [np.array(bl.interpolate(v).coords[0]) for v in d]; uu = (pp[1] - pp[0]) / np.hypot(*(pp[1] - pp[0])); nn = np.array((-uu[1], uu[0])) * ww; hh = [max(float(DKH(*p)[0]), 0) + .12 for p in pp]; M.up('brick', [L.P(*(pp[0] - nn), hh[0]), L.P(*(pp[0] + nn), hh[0]), L.P(*(pp[1] + nn), hh[1]), L.P(*(pp[1] - nn), hh[1])])
for d in np.linspace(.12, .88, 7):
    for s_ in (-1, 1): c, nn, u, r, h_ = rows[int(d * n)]; q = c + nn * s_ * Q.uniform(3, 9); LineString(bl).buffer(5).contains(Point(q)) or shrub(L, *q, Q.uniform(.6, 1.0), y=h_)
# ══ 위 광장 ══
def stripe(L, a, b, w, h, col='#eef0ee'): a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); nn = np.array((-u[1], u[0])) * w / 2; L.M.up('line', [L.P(*(a - nn), h), L.P(*(a + nn), h), L.P(*(b + nn), h), L.P(*(b - nn), h)], col)
th = atan2(81, -34); ux, vx = np.array((cos(th), sin(th))), np.array((sin(th), -cos(th)))                    # 주차장 방향(북동→남서)
for base, n_, side in (((-5953.5, 54), 16, 1), ((-5925, 62), 16, 1), ((-5925, 62), 16, -1), ((-5900.5, 66), 5, -1)):
    for i in range(n_ + 1): p = np.array(base) + ux * i * 4.1; stripe(L, p, p + vx * side * 8.2, .22, T + .05)
    p = np.array(base); stripe(L, p, p + ux * n_ * 4.1, .22, T + .05)
CARC = ['#e8e8e6', '#2c2f33', '#9aa0a4', '#5c6f86', '#b9433a', '#d9d6cc']
def car(L, x, z, a, h, c):                               # 세워 둔 차(단순형)
    f = L.fr(x, z, a); y = h / S; M = L.M; box(M, 'paint', f, -2.2, 2.2, -.9, .9, y + .32, y + .85, c, 'nsewt'); q = [(-1.5, -.82), (1.15, -.82), (1.15, .82), (-1.5, .82)]; r_ = [(-1.05, -.7), (.45, -.7), (.45, .7), (-1.05, .7)]; B_ = [f(*p, y + .85) for p in q]; T_ = [f(*p, y + 1.42) for p in r_]; [M.poly('dglass', [B_[j], B_[i], T_[i], T_[j]], None, '#2b343b') for i, j in ((0, 1), (1, 2), (2, 3), (3, 0))]; M.poly('paint', T_[::-1], None, c)
    for a_ in (-1.35, 1.35):
        for b_ in (-.86, .86): box(M, 'paint', f, a_ - .32, a_ + .32, b_ - .1, b_ + .1, y, y + .62, '#1d1e20', 'nsew')
for base, side, idx in (((-5953.5, 54), 1, (1, 2, 4, 7, 8, 11, 14)), ((-5925, 62), 1, (3, 5, 6, 9, 12, 13)), ((-5925, 62), -1, (2, 4, 8, 10, 15))):
    for i in idx: p = np.array(base) + ux * (i + .5) * 4.1 + vx * side * 4.3; car(L, *p, atan2(vx[1], vx[0]), T, Q.choice(CARC))
for p, a in (((-5975, 168), .4), ((-5946, 175), -.4), ((-5990, 140), 1.2)): bench(L, *p, a, T)
for p in ((-5960, 50), (-5975, 92), (-5984, 133), (-5896, 84), (-5893, 130), (-5930, 168), (-5976, 160)): lamp(L, *p, T)
board(L, -5900, 90, 'b_top', (-5925, 92), T); board(L, -5998, 130, 'b_top', (-5990, 118), T)
rail(L, [E_(-39.4, 4.2), (-5973, 49), (-5969, 72), (-5984, 110)], lambda x, z: T, m='metal', col='#8f9598', pw=.07, rails=(1., .66, .33))
y = 55.4 / S; f = L.fr(-5867, 65, atan2(26, 14) - pi / 2)                                              # 전시관 안내센터
box(M, 'paint', f, -6, 6, -4, 4, y + 3.3, y + 3.7, '#dfe3e4'); box(M, 'dglass', f, -5.4, 5.4, -3.4, 3.4, y, y + 3.3, '#5f7f8a', 'nsew'); box(M, 'paint', f, -5.6, -3.6, -3.6, 3.6, y, y + 3.3, '#a7a39a', 'nsew'); [box(M, 'paint', f, a - .08, a + .08, -3.5, 3.5, y, y + 3.3, '#e6e8e8', 'nsew') for a in (-1.2, 1.2, 3.4, 5.4)]; sgn(L, 's_info', f, -2.4, 4.02, y + 3.2 - .0, 1, 4.4); sgn(L, 's_info', f, -2.4, -4.02, y + 3.2, -1, 4.4)
for P_ in PB[:1]: rail(L, [tuple(p) for p in P_.l.parallel_offset(7.2, 'left').coords][6:-22:3], lambda x, z: float(GB.gha(x, z)[0]), m='paint', col='#6a6f70', pw=.08)
for i in range(1, 30): c, e = LANE.l.interpolate(i * 11.5), LANE.l.interpolate(i * 11.5 + 5); stripe(L, (c.x, c.y), (e.x, e.y), .2, float(LANE.f(i * 11.5 + 2.5)) + .06, '#e9c34a') if i * 11.5 + 5 < 318 else None
for p in ((-5893, 388), (-5917, 372)): board(L, *p, 'b_top', (-5905, 405))
cl = unary_union([PLAZA.buffer(4), LYARD.buffer(6), LANE.g.buffer(4), DRIVE.g.buffer(4), ALAWN.buffer(2), AHNP.buffer(12), AYARD.buffer(3), DECK.buffer(6), WSTR[0].buffer(6), NSTR[0].buffer(6), INFO.buffer(5)] + [p.g.buffer(3.4) for p in PB[2:]] + [g for n, g, f, m in GB.reg if n in ('lawn', 'can', 'fount', 'josen')] + [FRONT.buffer(7), PG((-6000, -30), (-5855, -36), (-5855, 40), (-5990, 20))])
forest(L, SB.intersection(SBX(-7000, -2000, SPL, 2000)).buffer(-4).difference(cl), 300, 15, GB)
for q in ((-5990, 158), (-5982, 172), (-5936, 150), (-5900, 158), (-5985, 138), (-5918, 176)): tree(L, *q, 1.25, 'r', T)
for q in ((-5850, 103), (-5800, 130), (-5742, 142), (-5716, 156), (-5716, 190), (-5780, 205), (-5830, 185), (-5690, 180)): tree(L, *q, .95, 'p' if Q.random() < .5 else 'r')
exec(open(os.path.join(HERE, 'halls.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'climb.py'), encoding='utf8').read())
for k, L in LC.items(): save(L.M, f'{OUTD}/{k}.glb', '남산공원_' + k)
json.dump({k: list(v) for k, v in ORG.items()}, open(os.path.join(HERE, 'origins.json'), 'w'))

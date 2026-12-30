# 왕십리풍림아이원 땅·옹벽·주차장·울타리·조경과 상가동·어린이집·휘트니스센터 만들기 — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import kit, btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(btex.MASKS); OUTD = sys.argv[1]
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _ten = open(os.path.join(HERE, '../make_tenshill/build.py'), encoding='utf8').read()
_sign0 = sign; SQ = []; PART = ['단지 문·안내판']
PLACED = []                                               # 놓은 시설물 자리(서로 겹치지 않게, 나무도 피하게)
def spot(px, py, r, m=1.4):                               # 가장 가까운 빈자리(px): 단지 경계 안쪽이고 길·주차장·계단·동·다른 시설물에 닿지 않고 바닥이 평평한 곳
    if not hasattr(spot, 'no'): spot.no = unary_union([foot(k).buffer(.6) for k in PL] + [L.buffer(W_ + .3) for L, _ in LANES.values()] + [r_[1] for r_ in REG if r_[0] in ('lot', 'stair', 'under', 'narrow', 'path', 'court', 'play')]); spot.a = [(0, 0)] + [(d * cos(t), d * sin(t)) for d in np.arange(4, 260, 4) for t in np.linspace(0, 2 * pi, 25)[:-1]]
    for dx, dy in spot.a:
        c = Point(D(px + dx, py + dy)); q = c.buffer(r)
        if not SITE.buffer(-m).contains(q) or q.intersects(spot.no) or any(q.intersects(o) for o in PLACED): continue
        h = [gh(c.x + r * cos(t), c.y + r * sin(t)) for t in np.linspace(0, 2 * pi, 13)] + [gh(c.x, c.y)]
        if max(h) - min(h) > .55: continue
        PLACED.append(q); (dx or dy) and print('자리 옮김', (px, py), '→', (round(px + dx), round(py + dy))); return px + dx, py + dy
    raise SystemExit(f'빈자리 없음 {px, py}')
exec(_ten[_ten.index('def sign('):_ten.index('V3 = lambda')])            # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
_cut = lambda a, b, s=_src: s[s.index(a):s.index(b, s.index(a) + 5)]
# ── 땅과 자동 옹벽(구역 높이 차이) ──
NAT = unary_union([MH.line.buffer(27), M7.line.buffer(20)]).difference(G_((1100, 640), (1130, 560), (1500, 420), (1500, 700), (1100, 700))); DARK = unary_union([foot('111').buffer(12), foot('104').buffer(9), foot('115').buffer(3)])
_g = _cut('def ground():', 'def apron():'); _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('lot', 'walk', 'lawn', 'base', 'bridge', 'play', 'court', 'stair', 'under')").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)")
wm = lambda p: (lambda q: 'dwall' if DARK.contains(q) else 'nstone' if NAT.contains(q) else 'kwall')(Point(p))
exec(_g); exec(_cut('def along(', 'def rims():')); exec(_cut('def strip(', 'def flyover():')); exec(_cut('class Wall:', 'def recess(', _ten)); exec(_cut('def recess(', '# ──', _ten).replace("'gran'", "'kwall'")); exec(_cut('def portal(', '_q = D_(', _ten).replace("m='gran'", "m='kwall'").replace("w.lt('paint', L, -d", "w.lt('paint', L - .03, -d").replace("w.rt('paint', 0, -d", "w.rt('paint', .03, -d"))
exec(_cut('def pavil(', 'pavil(1572', _ten)); exec(_cut('def bench(', 'def snap(', _ten))
LANES = {n: (max((lambda q: q.geoms if hasattr(q, 'geoms') else [q])(L.intersection(SITE.buffer(.8))), key=lambda t: t.length), f) for n, (L, f) in LANES.items()}
ground()
for n, g, f, m in REG:                                   # 구역 사이 실금 메우기: 같은 무늬를 아주 조금 넓게 밑에 깐다
    if n in ('lot', 'walk', 'lawn', 'base', 'play', 'court', 'bridge'):
        V, T9 = earcut(g.buffer(.14, join_style=2)); h = float(np.ravel(f(*g.representative_point().coords[0]))[0]) - .035; t = TX[m][1]
        for a, b_, c in T9:
            if (V[b_][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b_][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b_, c = c, b_
            Q = [(X(V[i][0]), Y(h), Z(V[i][1])) for i in (a, b_, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q])
# ── 단 끝 난간: 안쪽이 1.5 넘게 높은 자리 ──
SKIPR = unary_union([Polygon([D(a[0] - 14, min(a[1], b_[1]) - 6), D(a[0] + 14, min(a[1], b_[1]) - 6), D(a[0] + 14, max(a[1], b_[1]) + 6), D(a[0] - 14, max(a[1], b_[1]) + 6)]) for a, b_, *_ in STAIRS] + [foot(k).buffer(1) for k in PL] + [L.buffer(W_ - .8) for L, _ in LANES.values()])
for n in ('lot', 'walk', 'lawn', 'bridge', 'drive', 'gate', 'plaza'):
    for r in [r for r in REG if r[0] == n and r[1].area > 12]:
        l = LineString(r[1].exterior.coords); P = np.array(along(l, 2.4)); T_ = np.gradient(P, axis=0); N_ = np.c_[T_[:, 1], -T_[:, 0]]; N_ /= np.hypot(*N_.T)[:, None] + 1e-9; ins = shapely.contains_xy(r[1], *(P + N_ * .4).T); N_[ins] *= -1; q = P + N_ * 1.6; h = r[2](*(P - N_ * .3).T); low = (h - gha(*q.T) > 1.5) & (h - gha(*(P + N_ * .5).T) > 1.2) & ~shapely.contains_xy(SKIPR, *P.T) & shapely.contains_xy(SITE.buffer(-1.5), *P.T); i = 0
        while i < len(P) - 1:
            if low[i] and low[i + 1]:
                j = i
                while j < len(P) - 1 and low[j + 1]: j += 1
                fence([tuple(p) for p in (P - N_ * .35)[i:j + 1]], 'bfence', 1.15, None, h[i:j + 1]); i = j
            i += 1
# ── 길 위 그림: 붉은 띠, 노란 가운뎃줄, 과속방지턱, 횡단보도 ──
def sub(L, a, b): return substring(L, a, b)
ORD = ['MAIN', 'FE', 'GF', 'FW', 'SH']
for i, n in enumerate(ORD[:4]):
    L, f = LANES[n]; oth = unary_union([LANES[m][0].buffer(W_ + .3, cap_style=2) for m in ORD if m != n and m != 'SH']); own = unary_union([Point(0, 0).buffer(.01)] + [LANES[m][0].buffer(W_, cap_style=2) for m in ORD[:i]])
    for o, w_, c, dy, cut in [(-W_ + 1.1, .9, '#8e4a3c', .035, oth), (W_ - 1.1, .9, '#8e4a3c', .035, oth)] + ([(0, .2, '#d8a92c', .04, own)] if n in ('MAIN', 'FE') else []):
        K = (L.parallel_offset(abs(o), 'left' if o < 0 else 'right') if o else L).difference(cut)
        for k in (K.geoms if hasattr(K, 'geoms') else [K]):
            if k.length > 3: strip('paint', k, w_, dy, 2.2, 0, f, c)
def cross(L, f, s, l=3.2, col='#eceeea', n=7):           # 횡단보도: 길을 가로지르는 줄무늬
    p, q = L.interpolate(s), L.interpolate(s + .5); u = np.array((q.x - p.x, q.y - p.y)) * 2; v = np.array((-u[1], u[0])); c = np.array((p.x, p.y))
    for i in range(n):
        o = (i - (n - 1) / 2) * 2 * W_ / n; w = W_ / n * 1.1; Q = [c + u * a + v * (o + b_) for a, b_ in ((-l / 2, w / 2), (l / 2, w / 2), (l / 2, -w / 2), (-l / 2, -w / 2))]; Q = [V3(t, Y(float(np.ravel(f(*t))[0])) + .05) for t in Q]; quad('paint', *Q, None, col if i % 2 == 0 or col != '#d8b02c' else '#eceeea')
def hump(L, f, s): cross(L, f, s, 3.4, '#d8b02c', 8)
for n, ss in (('MAIN', (.18, .42, .66)), ('FE', (.35, .72)), ('FW', (.45,))): L, f = LANES[n]; [hump(L, f, L.length * t) for t in ss]
for n, ss in (('MAIN', (20, LANES['MAIN'][0].length * .55, LANES['MAIN'][0].length * .8)), ('FE', (LANES['FE'][0].length - 22, 30)), ('GF', (LANES['GF'][0].length * .12,))): L, f = LANES[n]; [cross(L, f, s) for s in ss]
# ── 주차 칸: 주차장 둘레를 따라 안쪽으로 5m ──
DRV = unary_union([L.buffer(W_, cap_style=2) for L, _ in LANES.values()]); USED = []; NC = [0, 0]
def stalls(g, h, skip=()):
    pd = prepared.prep(unary_union([DRV.buffer(-.4), *[Polygon(D_(*s)) for s in skip]])); y = Y(h) + .035; C_ = list(shapely.geometry.polygon.orient(g.simplify(.8), 1).exterior.coords); E = sorted(zip(C_, C_[1:]), key=lambda e: -dist(*e)); w, l = 2.45 * S, 5 * S; gi = prepared.prep(g.buffer(.5))
    for a, b_ in E:
        a, b_ = np.array(a), np.array(b_); L = np.hypot(*(b_ - a)); n = int(L // w)
        if n < 2: continue
        u = (b_ - a) / L; v = np.array((-u[1], u[0])); a = a + u * (L - n * w) / 2 + v * .3
        for i in range(n):
            q = [a + u * i * w, a + u * (i + 1) * w, a + u * (i + 1) * w + v * l, a + u * i * w + v * l]; P4 = Polygon(q)
            if not gi.contains(P4) or pd.intersects(P4) or any(P4.buffer(-.2).intersects(o) for o in USED): continue
            aisle = Polygon([q[3], q[2], q[2] + v * 6.5, q[3] + v * 6.5])
            if any(aisle.buffer(-.4).intersects(o) for o in USED): continue
            USED.append(P4); NC[0] += 1; Q = [V3(t, y) for t in q]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]; k = 'pblue' if NC[0] % 17 in (3, 4) else 'park'
            if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) > 0: Q, uv = Q[::-1], uv[::-1]
            quad(k, *Q, uv)
            if k == 'park' and R0.random() < .36: c = P4.centroid; NC[1] += 1; car(c.x, c.y, atan2(v[1], v[0]) + (pi if R0.random() < .5 else 0))
for n, (g_, h) in LOTS.items(): [stalls(g, h, {'I': [[(1355, 470), (1396, 440), (1440, 500), (1396, 540)]], 'G': [[(605, 755), (660, 755), (660, 820), (605, 820)]]}.get(n, [])) for g in geoms(g_.difference(DRV), 60)]
print('주차 칸', NC)
# ── 지하주차장 입구 ──
for k, (a, b_, h) in UND.items():
    a, b_ = [np.array(D(*t)) for t in ((b_, a) if k == '107' else (a, b_))]; u_ = (b_ - a) / dist(a, b_); n_ = np.array((-u_[1], u_[0])) * 3 * S * (k != '104'); portal(a + n_, b_ + n_, h, 2.7, 3 if k != '104' else 6, 'pin', .95 if k != '104' else 1.05, 'kwall', 1.2)
# ── 계단 손잡이와 옆벽 ──
def srail(a, b, w, h0, h1, m='bfence'):
    a, b = np.array(D(*a)), np.array(D(*b)); u = (b - a) / dist(a, b); v = np.array((-u[1], u[0])); k = max(2, round(dist(a, b) / 3))
    for s in (-1, 1): P = [tuple(a + (b - a) * i / k + v * s * (w / 2 + .15)) for i in range(k + 1)]; fence(P, m, 1.05, None, [h0 + (h1 - h0) * i / k + .1 for i in range(k + 1)])
for a, b_, w, h0, h1, r in STAIRS: srail(a, b_, w, h0, h1)
# ── 둘레 울타리 ──
def ring(m): return LineString(max(geoms(SITE.buffer(-m)), key=lambda g: g.area).exterior.coords)
def seg(a, mid, b_, m):                                  # px a → b(mid 옆을 지나는 쪽)
    R = ring(m); L = R.length; p, q, c = (R.project(Point(D(*t))) for t in (a, b_, mid)); fw = (q - p) % L; cc = (c - p) % L
    def cut(s, l): return substring(R, s, s + l) if s + l <= L else LineString(list(substring(R, s, L).coords)[:-1] + list(substring(R, 0, s + l - L).coords))
    return cut(p, fw) if cc <= fw else LineString(list(cut(q, L - fw).coords)[::-1])
def wall2(P, H, m, y0, y1, th=.0):                       # 양면 벽(P 줄을 따라)
    t = TX[m][1]; u = 0
    for (a, b_), (h0, h1) in zip(zip(P, P[1:]), zip(H, H[1:])):
        w = dist(a, b_) / S; v = (np.array(b_) - np.array(a)) / (w * S + 1e-9); n = np.array((-v[1], v[0])) * th * S / 2; uv = lambda s0, s1: ((s0 / t[0], -y0 / t[1]), (s1 / t[0], -y0 / t[1]), (s1 / t[0], -y1 / t[1]), (s0 / t[0], -y1 / t[1]))
        A, B_ = [np.array(q) for q in (a, b_)]; quad(m, V3(A + n, Y(h0) + y0), V3(B_ + n, Y(h1) + y0), V3(B_ + n, Y(h1) + y1), V3(A + n, Y(h0) + y1), uv(u, u + w)); quad(m, V3(B_ - n, Y(h1) + y0), V3(A - n, Y(h0) + y0), V3(A - n, Y(h0) + y1), V3(B_ - n, Y(h1) + y1), uv(u, u + w))
        if th: quad(m, V3(A + n, Y(h0) + y1), V3(B_ + n, Y(h1) + y1), V3(B_ - n, Y(h1) + y1), V3(A - n, Y(h0) + y1), ((u / t[0], 0), ((u + w) / t[0], 0), ((u + w) / t[0], .06), (u / t[0], .06)))
        u += w
    for e, k in ((0, 1), (-1, -2)):
        if th: A, B_ = np.array(P[e]), np.array(P[k]); v = (A - B_) / (dist(A, B_) + 1e-9); n = np.array((-v[1], v[0])) * th * S / 2; q = [V3(A + n, Y(H[e]) + y0), V3(A - n, Y(H[e]) + y0), V3(A - n, Y(H[e]) + y1), V3(A + n, Y(H[e]) + y1)]; quad(m, *q); quad(m, *q[::-1])
eh = lambda P: edgeh(*np.array(P).T)
def pfence(L, m, h, st, post=None, col=None, y=0, H=None):    # 뚫린 울타리: 무늬 한 장이 st(m)
    P = along(L, st * S); H = eh(P) if H is None else H; t = TX[m][1]
    for i, (a, b_) in enumerate(zip(P, P[1:])): quad(m, V3(a, Y(H[i]) + y), V3(b_, Y(H[i + 1]) + y), V3(b_, Y(H[i + 1]) + y + h), V3(a, Y(H[i]) + y + h), ((0, 1), (st / t[0], 1), (st / t[0], 0), (0, 0))); post and bar('paint', V3(a, Y(H[i])), V3(a, Y(H[i]) + y + h + .1), post, col)
def panels(L, m, y, h, col='#8f9498', every=lambda i: True):
    P = along(L, 2.2 * S); H = eh(P)
    for i, (a, b_) in enumerate(zip(P, P[1:])):
        if not every(i): continue
        q = [V3(a, Y(H[i]) + y), V3(b_, Y(H[i + 1]) + y), V3(b_, Y(H[i + 1]) + y + h), V3(a, Y(H[i]) + y + h)]; uv = ((0, 1), (1, 1), (1, 0), (0, 0)); quad(m, *q, uv); quad(m, *q[::-1], uv[::-1]); [bar('paint', V3(c, Y(k) + y - .4), V3(c, Y(k) + y + h + .06), .1, col) for c, k in ((a, H[i]), (b_, H[i + 1]))]
SWC, GW0, GW1, NWC = (512, 1395), (393, 921), (393, 889), (432, 560)
IV = 2.0                                                 # 담쟁이벽: 땅 끝에서 2.0(raw) 안쪽
for a, mid, b_ in ((SWC, (400, 1100), GW0), (GW1, (420, 720), NWC)):       # 난계로(극동미라주 맞은편): 담쟁이 옹벽 3m + 벽돌 화단 + 투명판 + 은색 난간
    L = seg(a, mid, b_, IV); P = along(L, 3); H = eh(P); wall2(P, H, 'ivy', -.5, 3.0, .5); j = R0.random()
    for i, p in enumerate(P):                            # 벽 위로 넘친 덩굴
        for _ in range(2): o = R0.uniform(-1.4, 1.4); q = L.interpolate(min(L.length, max(0, i * L.length / (len(P) - 1) + o))); blob(X(q.x), Y(H[i]) + 3.0 + R0.uniform(-.12, .1), Z(q.y), R0.uniform(.7, 1.1), R0.uniform(.22, .42), R0.uniform(.4, .6), R0.choice(['#4f6b2c', '#5d7a34', '#6c8a3c', '#8a4a2c', '#74402a']))
    panels(seg(a, mid, b_, IV + .3), 'signpan', 3.0, 1.0, every=lambda i: (i // 5) % 3 != 1)
    B0 = along(seg(a, mid, b_, .35), 3); wall2(B0, eh(B0), 'rbrick', -.4, .5, .22)      # 낮은 붉은 벽돌 화단
    Lb = seg(a, mid, b_, 1.05); [blob(X(p[0]), Y(h) + .42, Z(p[1]), R0.uniform(.6, .85), R0.uniform(.3, .55), .42, R0.choice(['#4f7a38', '#5f8a3c', '#456b30', '#7a5a34'])) for p, h in zip(along(Lb, 1.9), eh(along(Lb, 1.9)))]
_c = NANL.parallel_offset(22.5 - 10 + .9, 'left'); _c = _c if _c.distance(Point(D(500, 900))) < NANL.distance(Point(D(500, 900))) else NANL.parallel_offset(22.5 - 10 + .9, 'right')
def curb(L, a, b_, m, h, st, skip=()):                   # 차도 옆 난간(보도 끝)
    s0, s1 = sorted(L.project(Point(D(*t))) for t in (a, b_)); K = substring(L, s0, s1)
    for p in skip: K = K.difference(Point(p).buffer(p[2] if len(p) > 2 else 11))
    for k in (K.geoms if hasattr(K, 'geoms') else [K]):
        if k.length > 6: P = along(k, st * S); pfence(k, m, h, st, H=OUT(*np.array(P).T))
curb(_c, (520, 1400), (400, 590), 'srail', .95, 2.0, [(*D(360, 905), 9), (-44.4, -777.7, 10)])
def off(r, d): a, b_ = r.line.parallel_offset(d, 'left'), r.line.parallel_offset(d, 'right'); return a if a.distance(SITE) < b_.distance(SITE) else b_
curb(off(N4, 5.5 + .7), (585, 1500), (1180, 1440), 'srail', .95, 2.0, [(*D(870, 1450), 12)])
curb(off(MH, 7.5 + .7), (520, 520), (1700, 180), 'grail', .85, 4.0, [(199.5, -888.5, 13), (306, -967, 13), (*D(1268, 470), 12)])
# 남서 모서리: 노란 벽돌담 → 통나무 방음벽 + 투명판, 난계로4길 서쪽: 통나무 방음벽
L = seg(SWC, (524, 1418), (560, 1434), IV - .5); P = along(L, 3); wall2(P, eh(P), 'cream', -.4, 2.2, .3); panels(L, 'signpan', 2.2, .9)
L = seg((560, 1434), (700, 1440), (833, 1440), IV - .5); P = along(L, 3); wall2(P, eh(P), 'logw', -.35, 2.05, .22); [cyl('paint', X(p[0]), Z(p[1]), Y(h) + 2.0, Y(h) + 2.3, .17, .1, 5, '#3f8fd0') for p, h in zip(along(L, 4 * S), eh(along(L, 4 * S)))]
# 북서 모서리: 통나무 무늬 아래 + 푸른 투명판
L = seg(NWC, (440, 538), (530, 590), IV - .4); P = along(L, 3); wall2(P, eh(P), 'logw', -.4, 1.5, .22); panels(L, 'signblue', 1.5, 1.1)
# 무학봉길: 검은 철제 울타리와 관목 띠 → 북문
L = seg((530, 590), (900, 720), (1690, 175), 1.5); pfence(L, 'kfence', 1.45, 2.9); Lb = seg((530, 590), (900, 720), (1690, 175), .7); [blob(X(p[0]), Y(h) + .3, Z(p[1]), R0.uniform(.55, .8), R0.uniform(.32, .5), .4, R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#c9b03c' if R0.random() < .3 else '#5f8a3c'])) for p, h in zip(along(Lb, 2.1), eh(along(Lb, 2.1)))]
# 난계로4길 동쪽: 흰 말뚝 울타리(남문 → 정문 → 어린이집 앞), 어린이집 둘레 초록 철망
def picket(L): pfence(L, 'pick', 1.05, 3.0)
picket(seg((907, 1440), (1100, 1410), (1284, 1240), .8)); picket(seg((1420, 1062), (1550, 900), (1995, 290), .8))
pfence(seg((1700, 610), (1900, 390), (2003, 280), 1.9), 'gwire', 1.7, 2.0); L = seg((2003, 280), (2018, 200), (1985, 80), 1.2); P = along(L, 3); wall2(P, eh(P), 'kwall', -.4, .55, .3); panels(L, 'signpan', .55, 1.3)
# ── 문: 남문(검은 철문), 서문(이름판 + 철문 + 초록 지붕 통로), 정문·북문 문주 ──
def gate(a, b_, h, col='#1f2022', board=None):           # 보행문: 두 기둥 + 들보 + 격자 문짝
    w = Wall(D(*a), D(*b_)); y = Y(h)
    for s in (0, w.L): w.box('paint', s - .09, s + .09, -.09, .09, y - .3, y + 2.6, col, 'frltk')
    w.box('paint', -.09, w.L + .09, -.08, .08, y + 2.5, y + 2.66, col, 'frltbk')
    for s0, d in ((0, 1), (w.L, -1)):                     # 열린 문짝(안쪽으로 접힘)
        for i in range(5): bar('paint', w.P(s0, -.15 - i * .38, y + .1), w.P(s0, -.15 - i * .38, y + 2.2), .04, col)
        for k in (.1, 1.1, 2.2): bar('paint', w.P(s0, -.1, y + k), w.P(s0, -1.75, y + k), .05, col)
        for k in (.1, 1.1): bar('paint', w.P(s0, -.1, y + k), w.P(s0, -1.7, y + k + 1.05), .035, col)
    return w, y
w, y = gate((838, 1423), (902, 1423), float(np.ravel(edgeh(*D(870, 1423)))[0]))
for i in range(18): t0, t1 = i / 18, (i + 1) / 18; q = lambda t: w.P(w.L * (.15 + .7 * t), 0, y + 2.75 + .42 * abs(sin(t * 3 * pi))); bar('paint', q(t0), q(t1), .035, '#1f2022')       # 문 위 곡선 철장식
w, y = gate((408, 889), (408, 921), HW); w = Wall(D(407, 885), D(407, 925)); w.box('paint', -.1, w.L + .1, .1, .3, y + 2.35, y + 3.45, '#1b1c1f', 'frltbk'); w.sg('name', .1, w.L - .1, .33, y + 2.4, y + 3.4)
for px in range(410, 500, 18):                           # 서문 통로 지붕
    for pz in (895, 915): cyl('paint', X(D(px, pz)[0]), Z(D(px, pz)[1]), y - .1, y + 2.4, .06, n=6, col='#4a5a50', cap=False)
f_ = [D(406, 890), D(496, 890), D(496, 920), D(406, 920)]; m0, m1 = V3(D(406, 905), y + 3.0), V3(D(496, 905), y + 3.0); a, b_, c, d = [V3(p, y + 2.4) for p in f_]
for q in ((d, c, m1, m0), (b_, a, m0, m1)): quad('paint', *q, None, '#3f7a5a'); quad('paint', *q[::-1], None, '#6d8a78')
def stone(px, py, w, d, h, ang=0, m='conc', cap=True): c = D(px, py); f = Fr(*c, ang); y = YG(*c); box3(m, f, -w / 2, w / 2, -d / 2, d / 2, y - .4, y + h); cap and box3('conc', f, -w / 2 - .08, w / 2 + .08, -d / 2 - .08, d / 2 + .08, y + h, y + h + .14, None, 'nsewtb'); return f, y
def nameboard(p, r, h, k, hh, m='conc', post=1):         # p→r(px, 바깥에서 왼→오른): 돌기둥 사이 이름판
    PLACED.append(LineString(D_(p, r)).buffer(1.6)); assert SITE.contains(PLACED[-1].buffer(-.5)) and not PLACED[-1].buffer(-.5).intersects(unary_union([L.buffer(W_) for L, _ in LANES.values()])), (p, '이름판이 땅 밖이나 길 위에 있음')
    w = Wall(D(*p), D(*r)); y = YG(*[(a + b_) / 2 for a, b_ in zip(D(*p), D(*r))]); w.box(m, 0, w.L, -.5, 0, y - .5, y + h, None, 'frltk'); w.box('conc', -.15, w.L + .15, -.6, .1, y + h, y + h + .16, None, 'frltbk'); w.sg(k, .25, w.L - .25, .04, y + h - hh - .2, y + h - .2); post and [w.box('conc', s, s + .7, -.7, .2, y - .5, y + h + .5, None, 'frltk') for s in (-.7, w.L)]; return w, y
w, y = nameboard((1735, 178), (1713, 192), 2.6, 'rock', 1.35); w.box('rbrick', -1.2, w.L + 1, .5, 1.6, y - .3, y + .5, None, 'frlt'); [blob(*w.P(s, 1.05, y + .75), .8, .5, .5, '#6b6a3a') for s in np.linspace(-.6, w.L + .4, 5)]      # 북문
def pboard(px, py, ang): px, py = spot(px, py, 1.3); f = Fr(*D(px, py), ang); y = YG(*D(px, py)); box3('paint', f, -.8, .8, -.12, .12, y - .1, y + 2.4, '#5b2a6e'); [sign('pboard', (f(s * -.78, s * .13, 0)[0], f(s * -.78, s * .13, 0)[2]), (f(s * .78, s * .13, 0)[0], f(s * .78, s * .13, 0)[2]), y + .05, y + 2.35, .01) for s in (1, -1)]
pboard(1690, 206, .5); pboard(1304, 1086, -.6)
w, y = nameboard((1296, 1211), (1317, 1187), 2.3, 'rock', 1.5, 'rbrick'); w, y = nameboard((1319, 1093), (1355, 1125), 2.6, 'main', .8, 'rbrick', 0); [(PLACED.append(Point(D(x_, z_)).buffer(1)), stone(x_, z_, .7, .7, h_, -.6)) for x_, z_, h_ in ((1315, 1088, 3.1), (1360, 1131, 3.1))]
c = D(1366, 1090); PLACED.append(Point(c).buffer(4.2)); assert SITE.contains(PLACED[-1]); q = [tuple(np.array(c) + np.array((cos(t) * 3.6, sin(t) * 3.6))) for t in np.linspace(0, 2 * pi, 17)]; y = YG(*c); [quad('rbrick', V3(b_, y - .3), V3(a, y - .3), V3(a, y + .5), V3(b_, y + .5)) or quad('rbrick', V3(a, y - .3), V3(b_, y - .3), V3(b_, y + .5), V3(a, y + .5)) or tri('grass', V3(a, y + .48), V3(b_, y + .48), V3(c, y + .6), ((0, 0), (.3, 0), (.1, .3))) or tri('grass', V3(b_, y + .48), V3(a, y + .48), V3(c, y + .6), ((0, 0), (.3, 0), (.1, .3))) for a, b_ in zip(q, q[1:])]
def booth(px, py, ang, k='gw'):                          # 경비실: 붉은 벽돌 + 검은 모임지붕
    px, py = spot(px, py, 3.2)
    c = D(px, py); f = Fr(*c, ang); y = YG(*c); box3('rbrick', f, -1.6, 1.6, -1.3, 1.3, y - .4, y + 2.5)
    for b0, s in ((1.31, 1), (-1.31, -1)): q = [f(-1.1 * s, b0, y + 1.0), f(1.1 * s, b0, y + 1.0), f(1.1 * s, b0, y + 2.1), f(-1.1 * s, b0, y + 2.1)]; quad('gwin', *q, ((0, 1), (1, 1), (1, 0), (0, 0)))
    for a0, s in ((1.61, -1), (-1.61, 1)): quad('gwin', *[f(a0, -.8 * -s, y + 1.0), f(a0, .8 * -s, y + 1.0), f(a0, .8 * -s, y + 2.1), f(a0, -.8 * -s, y + 2.1)], ((0, 1), (1, 1), (1, 0), (0, 0)))
    T_ = f(0, 0, y + 3.7); Q = [f(a, b_, y + 2.45) for a, b_ in ((-2.1, 1.8), (2.1, 1.8), (2.1, -1.8), (-2.1, -1.8))]
    for i in range(4): tri('paint', Q[i], Q[(i + 1) % 4], T_, ((0, 0),) * 3, ['#2e3136', '#25282c'][i % 2]); tri('paint', Q[(i + 1) % 4], Q[i], T_, ((0, 0),) * 3, '#3a3d42')
def bars(n, s, w=1):                                     # 차단기 + 노란 봉
    L, f = LANES[n]; p, q = L.interpolate(s), L.interpolate(s + 1); u = np.array((q.x - p.x, q.y - p.y)); v = np.array((-u[1], u[0])); y = Y(float(np.ravel(f(p.x, p.y))[0]))
    for sd in (-1, 1): a = np.array((p.x, p.y)) + v * sd * (W_ + .8); f1 = Fr(*a, -atan2(u[1], u[0])); box3('paint', f1, -.18, .18, -.18, .18, y - .2, y + 1.05, '#e0b12a'); e = np.array((p.x, p.y)) + v * sd * .5; bar('paint', V3(a, y + .95), V3(e, y + .95), .08, '#e8e9e6'); [bar('paint', V3(a + (e - a) * t, y + .95), V3(a + (e - a) * (t + .12), y + .95), .09, '#c93a30') for t in (.15, .45, .75)]
PLACED += [Point(D(*p)).buffer(5) for p in ((1068, 742), (1112, 752), (655, 1138), (676, 1162), (1356, 656))]; booth(1742, 226, .5); booth(1452, 352, .7); booth(1290, 1060, -.7); booth(1165, 712, .8); bars('MAIN', 40); bars('FE', LANES['FE'][0].length - 40)
# ── 놀이터·막구조 그늘막·운동장 ──
slide(*D(1068, 742), .3); swing(*D(1112, 752), .2); slide(*D(655, 1138), -.3); swing(*D(676, 1162), .5); slide(*D(1356, 656), .8)
def tent(px, py, r=4.2): c = D(px, py); y = YG(*c); x, z = X(c[0]), Z(c[1]); cyl('paint', x, z, y - .2, y + 4.6, .1, n=6, col='#d8dadb', cap=False); P = [(x + r * cos(t), y + (2.3 if i % 2 else 2.9), z - r * sin(t)) for i, t in enumerate(np.linspace(0, 2 * pi, 13)[:-1])]; [(tri('paint', P[i], P[(i + 1) % 12], (x, y + 4.5, z), ((0, 0),) * 3, '#eef0ee' if i % 2 else '#e2e5e4'), tri('paint', P[(i + 1) % 12], P[i], (x, y + 4.5, z), ((0, 0),) * 3, '#cfd3d2')) for i in range(12)]; [cyl('paint', P[i][0], P[i][2], y - .2, P[i][1], .06, n=5, col='#b9bdbf', cap=False) for i in range(0, 12, 2)]
tent(*spot(1152, 742, 6.6)); tent(*spot(985, 770, 4.8), 3)
y = Y(-3.2) + .04; bar2 = lambda a, b_: bar('paint', V3(D(*a), y), V3(D(*b_), y), .08, '#eef0ec'); Q = [(958, 1095), (1086, 1095), (1086, 1160), (958, 1160)]; [bar2(a, b_) for a, b_ in zip(Q, Q[1:] + Q[:1])]; bar2((1022, 1095), (1022, 1160))
for px, s in ((952, 1), (1092, -1)): c = D(px, 1128); bar('paint', V3(c, y - .1), V3(c, y + 3.1), .16, '#5a5f64'); f = Fr(*c); box3('paint', f, .35 * s - .05, .35 * s + .05, -.9, .9, y + 2.7, y + 3.7, '#eceeee', 'nsewtb'); bar('paint', f(0, 0, y + 3.0), f(.35 * s, 0, y + 3.0), .1, '#5a5f64')
for p in ((930, 1190), (1118, 1200), (610, 1170), (700, 1180), (1250, 1180)): pavil(*spot(*p, 4))
for px, py, a in ((1010, 720, .3), (1050, 716, .3), (640, 1100, 0), (690, 1108, 0), (1330, 690, 1), (1390, 640, 1), (1022, 1055, 0), (1080, 1200, 0), (1335, 1078, -.7), (880, 1382, 0), (900, 1240, 1.5), (1240, 905, 1.5)): bench(*spot(px, py, 1.4), a)
def recyc(px, py, ang=0): px, py = spot(px, py, 6); c_ = D(px, py); f = Fr(*c_, ang); y = YG(*c_); [cyl('paint', *f(a, b_, 0)[::2], y - .3, y + 2.6, .08, n=6, col='#3a3c3e', cap=False) for a in (-3.4, 0, 3.4) for b_ in (-1.4, 1.4)]; box3('paint', f, -3.8, 3.8, -1.8, 1.8, y + 2.6, y + 2.8, '#26282a', 'nsewtb'); [box3('paint', f, a, a + 1.0, -1.1, -.1, y, y + 1.15, c, 'nsewt') for a, c in ((-3.2, '#3f7ab0'), (-2.0, '#4f9a57'), (-.8, '#d9a92e'), (.5, '#b8483c'), (1.8, '#8d9396'))]; p, q = f(-2.4, 1.83, 0), f(2.4, 1.83, 0); _sign0('recyc', (p[0], p[2]), (q[0], q[2]), y + 1.75, y + 2.6, 0)
recyc(860, 1200, pi / 2) if 0 else recyc(690, 1052, 0); recyc(1330, 735, .8); recyc(1560, 345, .7)
# ── 나무 ──
BAD = unary_union([foot(k).buffer(4) for k in PL] + [r[1].buffer(1.4) for r in REG if r[0] in ('drive', 'lot', 'stair', 'path', 'play', 'court', 'side', 'gate', 'plaza', 'bridge')] + [Polygon(D_(*KID)).buffer(3), Polygon(D_(*ECC)).buffer(3), *PLACED]); TT_ = []
def plant(poly, n, kinds, gap, s=(.8, 1.1)):
    poly = poly.difference(BAD); shapely.prepare(poly); b_ = poly.bounds; k = 0
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b_[0], b_[2]), R0.uniform(b_[1], b_[3]))
        if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in TT_): continue
        TT_.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
    print('나무', k, end=' ')
I_ = SITE.buffer(-4.2)
plant(NW_.intersection(SITE.buffer(-3.6)), 60, ['pine', 'pine', 'round', 'ginkgo'], 5.5, (.75, 1.05)); plant(I_.intersection(G_((400, 520), (640, 520), (640, 740), (400, 740))), 26, ['pine', 'pine', 'round'], 7, (.9, 1.2)); plant(I_.intersection(N4.line.buffer(27)), 90, ['pine', 'pine', 'round', 'round', 'ginkgo'], 7, (.75, 1.05)); plant(I_.intersection(MH.line.buffer(26)), 34, ['pine', 'round', 'pine'], 8, (.6, .8)); plant(I_, 130, ['round', 'round', 'pine', 'ginkgo', 'maple'], 9, (.7, 1.05)); print()
KD = I_.difference(BAD)
for i in range(330):
    p = (R0.uniform(*SITE.bounds[::2]), R0.uniform(*SITE.bounds[1::2]))
    if shapely.contains_xy(KD, *p): [bush(p[0] + R0.uniform(-2.2, 2.2), p[1] + R0.uniform(-2.2, 2.2), R0.uniform(.5, .8), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#c9647f' if i % 5 == 0 else '#5f8a3c'])) for _ in range(3)]
for n, (L, f) in LANES.items():
    for k in range(1, int(L.length // 36) + 1): p, q = L.interpolate(k * 36 - 12), L.interpolate(k * 36 - 11); n_ = np.array((-(q.y - p.y), q.x - p.x)) * (1 if k % 2 else -1); c = np.array((p.x, p.y)) + n_ * (W_ + 1.3); shapely.contains_xy(SITE.buffer(-1), *c) and not DRV.contains(Point(c)) and lamp(*c)
_e = Wall(D(*ECC[0]), D(*ECC[3])); _p = lambda s, o: (_e.P(s, o, 0)[0] * S + OX, _e.P(s, o, 0)[2] * S + OZ); car(*_p(5.2, -2.2), atan2(_e.n[1], _e.n[0]), '#e8b41c'); car(*_p(_e.L + 2.6, -2.5), atan2(_e.n[1], _e.n[0]), '#e8b41c')
save(os.path.join(OUTD, 'danji.glb'), 'Pungnim'); G.clear()
# ══ 새 건물 셋: 저마다 따로 GLB(가운데 바닥 = 0) ══
def saveb(name, c, h): cx, cz, y = X(c[0]), Z(c[1]), Y(h); [s[0].__setitem__(slice(None), [(float(p[0] - cx), float(p[1] - y), float(p[2] - cz)) for p in s[0]]) for s in G.values()]; save(os.path.join(OUTD, name + '.glb'), 'Pungnim' + name); G.clear()
NEWB = {}
def cap4(m, P, y, col=None): a = [V3(p, y) for p in P]; quad(m, a[3], a[2], a[1], a[0], None, col)
# ── 상가동(ECC어학원): 1층 화강석·노란 필로티, 2·3층 짙은 갈색 나무판, 옥상 격자 퍼걸러 ──
PART[0] = '상가동'; E4 = D_(*ECC); h0 = T['J'] + .02; y = Y(h0); W4 = dict(zip(('nw', 'ne', 'se', 'sw'), [Wall(b_, a) for a, b_ in zip(E4, E4[1:] + E4[:1])])); HT = 11.2; F1 = 3.9
for k, w in W4.items(): w.face('lgran2', 0, w.L, 0, y - 3.4, y + (F1 if k != 'sw' else 0)); w.face('board', 0, w.L, .1, y + F1, y + HT); w.box('zinc', -.1, w.L + .1, -.3, .2, y + HT, y + HT + .3, None, 'frltbk'); w.bot('board', 0, w.L, 0, .1, y + F1)
w = W4['sw']; w.box('lgran2', 0, 1.7, -.6, 0, y, y + F1, None, 'frl'); w.box('lgran2', w.L - 1.4, w.L, -.6, 0, y, y + F1, None, 'frl'); recess(w, 1.7, w.L - 4.4, 5, y, y + 2.75, 'yel', 'conc'); w.face('paint', 1.7, w.L - 4.4, -5, y, y + 2.75, None, '#8f8240'); w.face('yel', 1.7, w.L - 4.4, 0, y + 2.75, y + F1); recess(w, w.L - 4.4, w.L - 1.4, .8, y, y + 3.3, 'yel', 'conc'); w.pic('shop1', w.L - 4.3, w.L - 1.5, -.75, y, y + 3.2); w.face('yel', w.L - 4.4, w.L - 1.4, 0, y + 3.3, y + F1); w.box('gwin', 1.7, w.L - 1.4, .0, .12, y + F1 - .5, y + F1, None, 'f'); w.sg('eccs', w.L * .5, w.L * .5 + 2.2, .14, y + 7.2, y + 8.6)
w.box('paint', -.55, .75, .1, .45, y + 3.3, y + 12.3, '#dfe2e4', 'frltbk'); w.sg('ecc', -.5, .7, .47, y + 3.35, y + 12.25, False); v = W4['nw']; v.box('paint', v.L - .1, v.L + .02, .1, .12, y, y, '#fff', '')
w = W4['nw']; [(w.pic('winb', .9, w.L - 1.6, .14, y + f0, y + f0 + 1.55, 1), w.box('paint', .85, w.L - 1.55, .1, .2, y + f0 - .1, y + f0, '#6d7074', 'frltb')) for f0 in (F1 + .9, F1 + 4.4)]; w.pic('winb', 1.2, w.L - 2, .03, y + 1.0, y + 2.6); w.sg('eccw', 1.2, 5.6, .16, y + F1 + 2.65, y + F1 + 3.5)
w = W4['ne']; w.sg('eccb', w.L * .55, w.L * .55 + 4.4, .13, y + 7.4, y + 9.8); w.face('yel', 0, 4.4, .03, y - 3.3, y - .3); w.pic('shop3', .5, 3.7, .06, y - 3.2, y - .8); [w.pic('winc', s, s + 1.5, .13, y + F1 + 1, y + F1 + 2.5) for s in (1.4, 4.2)]
w = W4['se']; [w.pic('winc', s, s + 1.6, .13, y + f0, y + f0 + 1.4) for s in np.linspace(1.4, w.L - 3, 3) for f0 in (F1 + 1, F1 + 4.4)]; w.pic('shutter', w.L - 4.5, w.L - 1.2, .04, y, y + 2.6)
W4['se'].sg('blank1', 1.2, 6.2, .14, y + F1 + 2.75, y + F1 + 4.1); W4['sw'].sg('blank2', .1, 1.6, .06, y + 1.3, y + 2.4); W4['nw'].sg('blank3', 6.2, 11, .16, y + F1 + 2.65, y + F1 + 3.9)
cap4('conc', E4, y + HT); cc = np.mean(E4, axis=0); q = [np.array(p) * .82 + cc * .18 for p in E4]; cap4('grass', q, y + HT + .06); f = Fr(*(cc * .75 + np.array(E4[0]) * .25), -atan2(E4[3][1] - E4[0][1], E4[3][0] - E4[0][0]))
for a in (-1.8, 1.8): [cyl('paint', *f(a, b_, 0)[::2], y + HT, y + HT + 2.4, .08, n=5, col='#4a3226', cap=False) for b_ in (-1.5, 1.5)]
[bar('paint', f(a, -1.9, y + HT + 2.45), f(a, 1.9, y + HT + 2.45), .09, '#4a3226') for a in np.linspace(-2.1, 2.1, 8)]; [bar('paint', f(-2.2, b_, y + HT + 2.38), f(2.2, b_, y + HT + 2.38), .1, '#3d291f') for b_ in (-1.5, -.5, .5, 1.5)]
for s in (.25, .5, .75): p = np.array(E4[1]) * s + np.array(E4[2]) * (1 - s); p = p * .85 + cc * .15; blob(*V3(p, y + HT + .6), 1.1, .8, 1.1, '#4f7a38')
NEWB['상가동'] = (cc.tolist(), h0); saveb('상가동', cc, h0)
# ── 아이원어린이집: 큰 둥근 지붕(어두운 징크) + 앞쪽 낮은 초록 지붕, 베이지 벽 ──
PART[0] = '아이원어린이집'; K4 = D_(*KID); h0 = TK + .02; y = Y(h0); wn, we, ws, ww = [Wall(b_, a) for a, b_ in zip(K4, K4[1:] + K4[:1])]; L, Dp = we.L, wn.L; EV = 3.3; RI = 3.2; n = 14      # we: 길(난계로4길 북쪽) 쪽 박공, 등성이는 we에 수직
arc = [(L * (-.05 + 1.1 * i / n), EV + RI * (1 - (2 * i / n - 1) ** 2)) for i in range(n + 1)]
for w, o in ((we, 0), (ww, 0)):
    for (s0, a0), (s1, a1) in zip(arc, arc[1:]):
        s0, s1 = max(0, s0), min(L, s1); quad('cream', w.P(s0, o, y - 1.4), w.P(s1, o, y - 1.4), w.P(s1, o, y + a1 - .1), w.P(s0, o, y + a0 - .1), ((s0 / 5, 1.4 / 5), (s1 / 5, 1.4 / 5), (s1 / 5, -a1 / 5), (s0 / 5, -a0 / 5)))
for (s0, a0), (s1, a1) in zip(arc, arc[1:]):
    q = [we.P(s0, .7, y + a0), we.P(s1, .7, y + a1), we.P(s1, -Dp - .7, y + a1), we.P(s0, -Dp - .7, y + a0)]; quad('zinc', *q); quad('paint', *[(p[0], p[1] - .22, p[2]) for p in q[::-1]], None, '#d9cdb4')
    for o, s in ((.7, 1), (-Dp - .7, -1)): e = [we.P(s0, o, y + a0 - .22), we.P(s1, o, y + a1 - .22), we.P(s1, o, y + a1), we.P(s0, o, y + a0)]; quad('paint', *(e if s > 0 else e[::-1]), None, '#4a4c50')
for w in (wn, ws): w.face('cream', 0, w.L, 0, y - 1.4, y + EV + .3); [w.pic('winc', s, s + 1.6, .04, y + .9, y + 2.4) for s in np.linspace(1.2, w.L - 2.8, 3)]
for w in (we,): [w.pic('wina', s, s + 3, .05, y + .8, y + 2.4) for s in (1.6, 6.2, 10.8) if s + 3 < L]; w.sg('kid', L / 2 - 3.4, L / 2 + 3.4, .07, y + 3.1, y + 4.3)
w = ww; m = w.L / 2; [w.pic('wina', s, s + 3, .05, y + .8, y + 2.4) for s in (.9, w.L - 4)]; w.pic('shop1', m - 1.5, m + 1.5, .06, y, y + 2.5); w.sg('kid', m - 3.2, m + 3.2, .07, y + 3.35, y + 4.5); w.sg('kidb', m + 2, m + 3.6, .08, y + 1.2, y + 2.3)
a = [(m - 3 + 6 * i / 8, 2.75 + .55 * (1 - (i / 4 - 1) ** 2)) for i in range(9)]
for (s0, a0), (s1, a1) in zip(a, a[1:]): q = [w.P(s0, 2.6, y + a0), w.P(s1, 2.6, y + a1), w.P(s1, 0, y + a1), w.P(s0, 0, y + a0)]; quad('paint', *q, None, '#4f8a5e'); quad('paint', *q[::-1], None, '#8fae96')
[cyl('paint', *w.P(s, 2.4, 0)[::2], y - .2, y + 2.8, .07, n=6, col='#e0e2e0', cap=False) for s in (m - 2.8, m + 2.8)]
cc = np.mean(K4, axis=0); NEWB['아이원어린이집'] = (cc.tolist(), h0); saveb('아이원어린이집', cc, h0)
# ── 풍림휘트니스센터: 106동 앞마당 단 밑, 104·105동 주차장 쪽 벽 ──
PART[0] = '풍림휘트니스센터'; a, b_ = D(1224, 846), D(1218, 780); w = Wall(a, b_); h0 = float(np.ravel(LANES['SH'][1](*((np.array(a) + b_) / 2)))[0]); y = Y(h0); top = Y(PLZ) - y
w.box('kwall', 0, w.L, -3, .55, y - .5, y + top + .7, None, 'frltk'); w.box('conc', -.1, w.L + .1, -3, .7, y + top + .7, y + top + .85, None, 'frltbk'); w.sg('fit', .6, w.L - .6, .6, y + 2.55, y + 3.65); [w.pic('wina', s, s + 2.4, .58, y + .75, y + 2.35) for s in (.5, 3.1)]; w.pic('shop1', w.L / 2 - .3, w.L / 2 + 1.9, .6, y, y + 2.4); w.sg('fitw', w.L - 2.9, w.L - .4, .6, y + .8, y + 2.3, False)
w.box('paint', w.L / 2 - .6, w.L / 2 + 2.2, .55, 1.6, y + 2.42, y + 2.52, '#4a4d52', 'frltb')
c = (np.array(a) + b_) / 2; NEWB['풍림휘트니스센터'] = (c.tolist(), h0); saveb('풍림휘트니스센터', c, h0)
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUTD, 'signs.glb'), 'PungnimSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))
json.dump({k: [[round(float(t), 2) for t in v[0]], round(float(v[1]), 2)] for k, v in NEWB.items()}, open(os.path.join(HERE, 'newb.json'), 'w'), ensure_ascii=False)
for f in sorted(os.listdir(OUTD)): print(f, round(os.path.getsize(os.path.join(OUTD, f)) / 1e6, 2), 'MB')

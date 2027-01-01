# 시설 (build.py가 이어서 돌린다). 길이 단위는 m, 자리는 raw
import px as _px; A, B, C, E, F, K = _px.A, _px.B, _px.C, _px.E, _px.F, _px.K      # 공용 부품의 같은 이름 대신 조각 좌표
B9 = {b_['n']: b_ for b_ in BLD}; PTN = {p['n']: p for p in PT}; dd = lambda f, *q: [D(*p) for p in f(*q)]
def bench2(c, a): f = Fr(*c, a); g = YG(*c); box3('wood', f, -.9, .9, -.22, .22, g + .4, g + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .26, g + .6, g + .95, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .26, g - .1, g + .6, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def bench_to(p, t): bench2(p, -atan2(t[1] - p[1], t[0] - p[0]) - pi / 2)
def tri2(a, b_, c, col): tri('paint', a, b_, c, ((0, 0),) * 3, col); tri('paint', c, b_, a, ((0, 0),) * 3, '#cfd0cc' if col.startswith('#f') else col)
def post(p, y0, y1, r=.06, col='#c9cdce', n=6): cyl('paint', X(p[0]), Z(p[1]), y0, y1, r, n=n, col=col)
def tent4(c, h, a, y, t=2.5, pk=.95, col='#f6f6f2', posts=True):      # 네모 천막: 네 귀 기둥 + 뾰족 지붕
    f = Fr(*c, a); Q = [f(u * h, v * h, y + t) for u, v in ((-1, 1), (1, 1), (1, -1), (-1, -1))]; T_ = f(0, 0, y + t + pk)
    for i in range(4): tri2(Q[i], Q[(i + 1) % 4], T_, col); A_, C_ = Q[i], Q[(i + 1) % 4]; dn = lambda p: (p[0], p[1] - .22, p[2]); quad('paint', dn(A_), dn(C_), C_, A_, None, col)
    if posts: [cyl('paint', q[0], q[2], y - .2, y + t, .045, n=5, col='#d5d8d8', cap=False) for q in Q]
def star(c, r, y, h0=2.7, h1=5.2, n=8, a0=0, col='#f8f8f5'):          # 별 모양 막 지붕
    x, z = X(c[0]), Z(c[1]); T_ = (x, y + h1, z); P = lambda a, q, h: (x + q * cos(a), y + h, z + q * sin(a)); cyl('paint', x, z, y - .2, y + h1 + .3, .11, n=7, col='#dfe2e2')
    for i in range(n): a, m_, e = a0 + 2 * pi * i / n, a0 + 2 * pi * (i + .5) / n, a0 + 2 * pi * (i + 1) / n; A, M_, E9 = P(a, r, h0), P(m_, r * .78, h0 + .55), P(e, r, h0); tri2(M_, A, T_, col); tri2(E9, M_, T_, col); bar('paint', P(a, r, h0), P(a, r + .35, -.2), .07, '#dfe2e2')
def parasol(c, y, r=1.5, h=2.5, col='#f6f6f2', tb=True):
    x, z = X(c[0]), Z(c[1]); cyl('paint', x, z, y, y + h, .035, n=5, col='#dcdcd6', cap=False); cyl('paint', x, z, y + h - .45, y + h + .1, r, .04, 8, col); tri_ = [(x + r * cos(i * pi / 4), y + h - .45, z - r * sin(i * pi / 4)) for i in range(8)]; [tri('paint', tri_[(i + 1) % 8], tri_[i], (x, y + h - .4, z), ((0, 0),) * 3, '#b9b6ae') for i in range(8)]
    if tb: cyl('wood', x, z, y + .66, y + .72, .5, n=8); [cyl('paint', x + .95 * cos(a), z + .95 * sin(a), y, y + .44, .2, n=6, col='#6a5a48') for a in (.4, 2.0, 3.6, 5.1)]
def rock(p, r, col=None): cyl('gran1', X(p[0]), Z(p[1]), YG(*p) - .4, YG(*p) + r * .75, r, r * .62, 6)
def pblob(x, y, z, rx, ry, rz, col, n=7):               # 조형물용 매끈한 덩어리
    R_ = [(sin(pi * i / 5), cos(pi * i / 5)) for i in range(6)]; P = lambda i, j: (x + rx * R_[i][0] * cos(2 * pi * j / n), y + ry * R_[i][1], z + rz * R_[i][0] * sin(2 * pi * j / n))
    for i in range(5):
        for j in range(n): a, b_, c, d = P(i, j), P(i, j + 1), P(i + 1, j + 1), P(i + 1, j); quad('paint', a, b_, c, d, None, col) if 0 < i < 4 else tri('paint', *((a, c, d) if i == 0 else (a, b_, c)), ((0, 0),) * 3, col)
def animal(c, to, kind='rabbit', s=1.0, cl='#3f8fc8', fur='#f1e7dc'):  # 어린이 정원 동물 조형물(단순한 새 모양)
    y = YG(*c); d = np.array(to) - c; d = d / np.hypot(*d); x, z = X(c[0]), Z(c[1]); R9 = (-d[1], d[0]); q = lambda f, r: (x + (d[0] * f + R9[0] * r) * s, z + (d[1] * f + R9[1] * r) * s); B8 = lambda f, r, h, a, b_, col: pblob(*(lambda v: (v[0], y + h * s, v[1]))(q(f, r)), a * s, b_ * s, a * s, col)
    [B8(.08, r, .12, .13, .12, fur) for r in (-.14, .14)]; B8(0, 0, .5, .3, .42, cl); B8(.02, 0, .98, .25, .27, fur); [B8(.12, r, .62, .09, .2, fur) for r in (-.32, .32)]; B8(.25, 0, .92, .09, .08, '#fbf8f2'); [B8(.22, r, 1.04, .035, .045, '#26221f') for r in (-.1, .1)]
    if kind == 'rabbit': [B8(-.02, r, 1.45, .065, .3, fur) for r in (-.1, .1)]
    elif kind == 'bear': [B8(0, r, 1.2, .09, .09, fur) for r in (-.19, .19)]
    else: B8(.34, 0, .95, .09, .05, '#e8962c')
def pinet(px, py, s):                                  # 소나무: 원뿔 3단
    x, z, y = X(px), Z(py), YG(px, py); h = 8.5 * s; cyl('paint', x, z, y - .3, y + h * .5, .18 * s, .12 * s, 5, '#7a5a44', False); c = _q.choice(['#4d7a45', '#456f45', '#5a8350'])
    for r, a, b_ in ((2.0, .28, .62), (1.55, .5, .82), (1.0, .72, 1.02)): tw = _q.random(); P = [(x + r * s * _q.uniform(.8, 1.1) * cos(i * 2 * pi / 5 + tw), y + h * a, z - r * s * _q.uniform(.8, 1.1) * sin(i * 2 * pi / 5 + tw)) for i in range(5)]; [tri('leaf', P[i], P[(i + 1) % 5], (x, y + h * b_, z), ((0, 0), (r * .4, 0), (r * .2, r * .55)), c) for i in range(5)]
def woods(g, n, gap, keep=3, pine=.2, blossom=.05, lo=.85, hi=1.3):
    g = g.intersection(SITE).buffer(-4).difference(unary_union([NOT.buffer(keep), NOTREE])); b = g.bounds; P = []; GRD = {}; shapely.prepare(g)
    for _ in range(n * 40):
        if len(P) >= n: break
        p = (_q.uniform(b[0], b[2]), _q.uniform(b[1], b[3])); k = (int(p[0] // gap), int(p[1] // gap))
        if any(dist(p, q) < gap for a in (-1, 0, 1) for c in (-1, 0, 1) for q in GRD.get((k[0] + a, k[1] + c), ())) or not shapely.contains_xy(g, *p): continue
        P.append(p); GRD.setdefault(k, []).append(p); s = _q.uniform(lo, hi); r = _q.random()
        if r < pine: pinet(*p, s)
        else:
            x, z, y = X(p[0]), Z(p[1]), YG(*p); h = 8.5 * s; c = _q.choice(['#efc4d8', '#f3d3e0']) if r > 1 - blossom else _q.choice(['#6d9a43', '#5f8b3e', '#7ea64a', '#587f38', '#86a84e']); cyl('paint', x, z, y - .3, y + h * .55, .2 * s, .12 * s, 4, '#5f5043', False); lblob(x, y + h * .68, z, 2.9 * s, 2.5 * s, c); lblob(x + _q.uniform(-1.3, 1.3) * s, y + h * .5, z + _q.uniform(-1.3, 1.3) * s, 2.0 * s, 1.6 * s, c)
    print('나무', len(P)); return P
def flowers(g, n, cols, r=(.25, .45), keep=.4):
    g = g.difference(NOT.buffer(keep)) if keep is not None else g; b = g.bounds; k = 0
    for _ in range(n * 30):
        p = (_q.uniform(b[0], b[2]), _q.uniform(b[1], b[3]))
        if g.contains(Point(p)): s = _q.uniform(*r); blob(X(p[0]), YG(*p) + s * .2, Z(p[1]), s * 1.25, s * .75, s * 1.15, _q.choice(cols)); k += 1
        if k >= n: break
def rails(P, h=1.05, m='rail', col='#2b2c2d'): P = [p for p in P]; len(P) > 1 and (fence(P, m, h, col), fence(P[::-1], m, h, None))
def side(l, o, s0=0, s1=1, st=3.0):                     # 길 가장자리를 따라 점
    o_ = l.parallel_offset(abs(o), 'left' if o > 0 else 'right'); o_ = max(o_.geoms, key=lambda q: q.length) if hasattr(o_, 'geoms') else o_; n = max(2, int(o_.length / S / st)); return [tuple(o_.interpolate(t, normalized=True).coords[0]) for t in np.linspace(s0, s1, n)]
PINK, GRN = ['#f07cc4', '#f79ad2', '#e562b4', '#fbb0dc'], ['#5f8b3e', '#6d9a43', '#587f38']; MIX = ['#e0503a', '#f0c23a', '#e88ab4', '#f4f0e0', '#8a5ac0', '#6d9a43']
def lamp(px, py, two=False):                            # 공원 등: 짙은 기둥에 둥근 흰 등
    x, z = X(px), Z(py); y = YG(px, py); cyl('paint', x, z, y - .2, y + 3.5, .055, n=6, col='#3a3c3e', cap=False); cyl('paint', x, z, y + 3.5, y + 3.62, .2, .2, 7, '#2c2e30'); pblob(x, y + 3.82, z, .19, .22, .19, '#fbf6e2', 6)
NOTREE = unary_union([FIELD.buffer(4), POND.buffer(5), G_(*B((440, 90), (600, 60), (800, 150), (790, 420), (560, 440), (440, 440))), G_(*B((185, 430), (460, 430), (460, 530), (340, 600), (180, 630)))] + [w['l'].buffer(w['w'] + 4) for w in WATERS] + [d['g'].buffer(5) for d in PD] + [b_['g'].buffer(10) for b_ in BLD] + [G_(*A((60, 700), (330, 640), (330, 860), (200, 880), (60, 860)))])
def cy(n): return YG(*B9[n]['g'].centroid.coords[0])
def low(n): return min(float(v) for v in TF(*np.array(B9[n]['g'].exterior.coords).T)) / S - .6
# ═════════ 공원 땅 ═════════
gnd(0); [along_path(p) for p in PT if p['m'] not in ('deck', 'gbrk', 'bgpv', 'paver', 'conc')]
for p in PT:                                            # 데크길 검은 턱
    if p['m'] not in ('deck', 'deckw'): continue
    OTH = unary_union([q['l'].buffer(q['w'] / 2 + .1) for q in PT if q is not p] + [d['g'].buffer(.1) for d in PD])
    for o in (p['w'] / 2, -p['w'] / 2):
        Q = side(p['l'], o, st=2.4)
        for a, b_ in zip(Q, Q[1:]):
            if not OTH.contains(Point(a)) and not OTH.contains(Point(b_)): bar('paint', V3(a, YG(*a) + .06), V3(b_, YG(*b_) + .06), .14, '#2f2e2c')
def under(Q, no, o=.4):                                     # 길·마당 가장자리 밑에 얇은 띠를 깔아 이음매 틈으로 아래가 비치지 않게
    for a, b_ in zip(Q, Q[1:]):
        d = np.subtract(b_, a); l = np.hypot(*d)
        if l < .3 or no.contains(Point((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2)): continue
        n9 = np.array((-d[1], d[0])) / l * o * S; q = [(a[0] + n9[0], a[1] + n9[1]), (b_[0] + n9[0], b_[1] + n9[1]), (b_[0] - n9[0], b_[1] - n9[1]), (a[0] - n9[0], a[1] - n9[1])]; V9 = [V3(p, YG(*p) - .12) for p in q]; V9 = V9 if np.cross(np.subtract(V9[1], V9[0]), np.subtract(V9[2], V9[0]))[1] > 0 else V9[::-1]; quad('forest', *V9)
U9 = [p['l'].buffer(p['w'] / 2) for p in PT] + [d['g'] for d in PD] + [FIELD]
for i9, g9 in enumerate(U9): no = unary_union([g for j, g in enumerate(U9[:-1]) if j != i9]).buffer(.8); shapely.prepare(no); L9 = g9.exterior; n = max(8, int(L9.length / S / 1.6)); under([tuple(L9.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)], no)
# 물: 실개천·개울·연못
for w in WATERS:
    L9 = w['l']; n = int(L9.length / 5); Q = [np.array(L9.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; lv = gaussian_filter1d(np.array([float(TF(*q, water=False)[0]) for q in Q]), 1.2, mode='nearest') / S - w['d'] * .42 / S; E9 = [(lambda t: np.array((-t[1], t[0])) / np.hypot(*t))(Q[min(n, i + 1)] - Q[max(0, i - 1)]) for i in range(n + 1)]; hw = w['w'] * .62; u = 0
    for i in range(n): a, b_, c, d = [V3(Q[k] + E9[k] * s * hw, lv[k]) for k, s in ((i, 1), (i + 1, 1), (i + 1, -1), (i, -1))]; quad('water', a, b_, c, d, ((0, u), (0, u + .64), (1, u + .64), (1, u))); u += .64
    for i in range(int(L9.length / 2.2)):
        t = _q.random(); p = np.array(L9.interpolate(t, normalized=True).coords[0]); k = min(n, int(t * n)); s = _q.choice((-1, 1)) if w['n'] != '실개천' else _q.choice((-1, 1, 1)); q = p + E9[k] * s * (w['w'] * .55 + _q.uniform(.6, 2.2))
        if SITE.buffer(-2).contains(Point(q)) and all(o['l'].distance(Point(q)) > o['w'] / 2 + 1 for o in PT): rock(q, _q.uniform(.25, .6))
flat_('water', POND.buffer(-.9), PDH['연못']['h'] / S - .42)
for i in range(46): p = POND.exterior.interpolate(i / 46, normalized=True); q = (p.x + _q.uniform(-.8, .8), p.y + _q.uniform(-.8, .8)); all(o['l'].distance(Point(q)) > o['w'] / 2 + .8 for o in PT) and rock(q, _q.uniform(.3, .65))
y = PDH['연못']['h'] / S; g9 = G_(*A((105, 384), (170, 388), (166, 438), (108, 432))); flat_('deckw', g9, y + .16); [q.box('paint', 0, q.L, -.1, 0, y - 1.0, y + .18, '#4a4038', 'f') for q in ring(g9)[0]]; rails(dd(A, (169, 434), (172, 412), (170, 390)), 1.0)      # 연못 전망 마루
for q in ((196, 380), (290, 372), (250, 430), (200, 470), (300, 460)): p = D(*A(q)[0]); [lblob(X(p[0]) + dx, y - .32, Z(p[1]) + dz, .5, .06, '#5f8b3e') for dx, dz in ((0, 0), (.8, .5), (-.6, .7))]
# 분수 광장: 둥근 무늬와 바닥분수
y = PDH['분수 광장']['h'] / S; c = Point(CQ)
ann = lambda r0, r1, a0, a1, cw=0: Polygon([(CQ[0] + r1 * cos(a), CQ[1] + r1 * sin(a)) for a in np.linspace(a0, a1, 14)] + [(CQ[0] + r0 * cos(a), CQ[1] + r0 * sin(a)) for a in np.linspace(a1 + cw, a0 + cw, 14)])
for a0 in (.3, 2.4, 4.5): flat_('paint', ann(6.6, 13.4, a0, a0 + .9, .8).buffer(0), y + .02, '#8b8a86')
flat_('paint', c.buffer(6.4).difference(c.buffer(5.6)), y + .025, '#4e4f50'); flat_('gran2', c.buffer(5.6), y + .02); flat_('paint', c.buffer(2.6), y + .03, '#3e4042')
for i in range(13): a = i * 2 * pi / 12; r = 0 if i == 12 else 2.3; h = 2.4 if i == 12 else 1.3; x, z = X(CQ[0]) + r * cos(a), Z(CQ[1]) + r * sin(a); cyl('paint', x, z, y, y + h, .035, .09, 5, '#e6f3f8', False); pblob(x, y + h, z, .16, .12, .16, '#eef8fb', 5)
# 무대 막 지붕
Q = dd(B, (572, 392), (640, 364), (656, 380), (578, 415)); ys_ = (3.9, 3.9, 3.0, 3.0); V9 = [V3(p, YG(*p) + h) for p, h in zip(Q, ys_)]; m9 = tuple(np.mean(V9, 0) + (0, -.35, 0)); [tri2(V9[(i + 1) % 4], V9[i], m9, '#f7f7f4') for i in range(4)]; [post(p, YG(*p) - .3, YG(*p) + h, .09, '#e4e6e6') for p, h in zip(Q, ys_)]
g9 = Polygon(dd(B, (578, 396), (640, 371), (650, 381), (583, 409))); yy = max(YG(*p) for p in g9.exterior.coords) + .25; flat_('deckw', g9, yy); [q.face('paint', 0, q.L, 0, yy - .9, yy, None, '#4a4038') for q in ring(g9)[0]]
# 천막 마당: 흰 천막 세 줄
y = PDH['천막 마당']['h'] / S
for j, (x0, k) in enumerate(((231, 6), (214, 7), (214, 7))):
    for i in range(k): p = D(*B((x0 + 24.2 * i, 462 + 25.5 * j))[0]); tent4(p, 1.56, 0, y, 2.4, .8)
for i in range(5): p = D(*B((226 + 30 * i, 488))[0]); f = Fr(*p, 0); box3('wood', f, -.9, .9, -.38, .38, y + .7, y + .76, None, 'nsewtb'); [box3('wood', f, -.9, .9, s - .15, s + .15, y + .4, y + .46, None, 'nsewtb') for s in (-.75, .75)]; [box3('paint', f, a - .05, a + .05, -.6, .6, y, y + .7, '#3a3c3d', 'ew') for a in (-.7, .7)]
# 철쭉: 밭 위로 낮은 덤불, 길가는 촘촘히
flowers(FIELD, 520, PINK * 2 + GRN, (.35, .62), 1.1); DK = unary_union([p['l'].buffer(p['w'] / 2 + 3.2) for p in PT if p['m'] == 'deck']); flowers(DK.intersection(FIELD), 260, PINK * 3 + GRN[:1], (.28, .46), .8)
def hoop(c, to, r=1.25, col='#e88ab0'):                 # 분홍 고리 사진 자리
    d = np.array(to) - c; d = d / np.hypot(*d); g = YG(*c); P = [(X(c[0]) - d[1] * r * cos(a), g + r + .1 + r * sin(a), Z(c[1]) + d[0] * r * cos(a)) for a in np.linspace(0, 2 * pi, 17)]; [bar('paint', a, b_, .13, col) for a, b_ in zip(P, P[1:])]
hoop(D(*B((284, 798))[0]), D(*B((284, 700))[0])); hoop(D(*B((524, 902))[0]), D(*B((480, 860))[0]), 1.15, '#f0a8c8')
for q, t in (((312, 800), (300, 780)), ((256, 800), (270, 780)), ((366, 886), (375, 860)), ((390, 886), (380, 860)), ((512, 912), (516, 890)), ((556, 262), (590, 320)), ((636, 262), (590, 320)), ((662, 340), (590, 320)), ((522, 330), (590, 320))): bench_to(D(*B(q)[0]), D(*B(t)[0]))
def bear_topiary(c):                                   # 초록 곰 꽃탑
    x, z, y = X(c[0]), Z(c[1]), YG(*c); [lblob(x + dx, y + h, z + dz, r, r * 1.05, '#4f8a3a') for dx, h, dz, r in ((0, .9, 0, .85), (0, 2.1, .05, .62), (-.45, 2.65, 0, .24), (.45, 2.65, 0, .24), (-.75, 1.2, .25, .3), (.75, 1.2, .25, .3), (-.4, .3, .5, .35), (.4, .3, .5, .35))]; [pblob(x + dx, y + 2.2, z + .62, .07, .08, .05, '#26221f') for dx in (-.2, .2)]; pblob(x, y + 1.98, z + .66, .1, .08, .06, '#3a2a20')
bear_topiary(D(*B((690, 240))[0]))
# 안내판·가로등
for f, q, k, t, wh in ((A, (92, 856), 'town', (40, 800), (2.8, .8)), (A, (150, 905), 'map', (120, 850), (2.4, 1.7)), (B, (446, 108), 'cheol', (440, 60), (2.4, .7)), (B, (700, 300), 'cheol', (740, 260), (2.4, .7)), (A, (122, 470), 'pond', (90, 450), (1.8, .55)), (C, (118, 300), 'trail', (70, 320), (2.2, .65)), (F, (1030, 1172), 'town', (1000, 1150), (2.4, .7)), (K, (84, 356), 'park', (20, 350), (3.0, .9))): board(D(*f(q)[0]), k, D(*f(t)[0]), *wh)
for f, L9 in ((B, ((470, 180), (530, 200), (540, 395), (500, 500), (430, 650), (300, 760), (150, 752), (200, 880), (420, 850), (560, 750), (560, 860), (440, 1010), (250, 1060), (730, 330), (690, 560), (660, 760), (700, 930), (800, 1050), (300, 420), (380, 300))), (A, ((80, 480), (140, 560), (230, 690), (280, 820), (420, 960), (640, 915), (830, 958), (1000, 900), (1180, 850), (1330, 690), (420, 330), (700, 500))), (C, ((280, 450), (360, 560), (470, 790), (600, 940), (760, 1040), (940, 1100), (480, 110), (700, 210), (764, 420))), (K, ((150, 300), (330, 300), (500, 300), (200, 458), (380, 462), (510, 470))), (F, ((1000, 1140), (1060, 1222), (1180, 1200), (1290, 1076), (960, 1020), (1010, 905)))): [lamp(*D(*f(q)[0])) for q in L9]
# 주차장: 칸·차·화살표·붉은 바닥
y = PDH['주차장']['h'] / S; PKG = PDH['주차장']['g'].buffer(-1); kq = lambda x, y_: D(*K((x, y_ + (x - 160) * .085))[0]); Rn = random.Random(31)
for x0, x1, a, b_, dr in ((160, 490, 214, 268, -1), (196, 462, 318, 372, 1), (122, 462, 380, 434, -1), (128, 502, 478, 532, 1)):
    n = round((x1 - x0) / 25.5); st = (x1 - x0) / n; ca = Polygon([kq(x0, a), kq(x1, a), kq(x1, b_), kq(x0, b_)]); flat_('conc', ca.intersection(PKG), y + .02)
    for i in range(n + 1): p, q = kq(x0 + st * i, a), kq(x0 + st * i, b_); PKG.contains(LineString([p, q])) and lines([p, q], .1, y + .04)
    lines([kq(x0, b_ if dr < 0 else a), kq(x1, b_ if dr < 0 else a)], .1, y + .04)
    for i in range(n): p = kq(x0 + st * (i + .5), (a + b_) / 2 + Rn.uniform(-2, 2)); Rn.random() < .66 and PKG.buffer(-3).contains(Point(p)) and car(*p, dr * pi / 2 + .085)
for x, y_, s in ((250, 290, 1), (385, 292, 1), (160, 455, 1), (340, 455, 1), (455, 456, 1)):
    f = Fr(*kq(x, y_), -.085); quad('paint', f(-1.4, .09, y + .04), f(.6, .09, y + .04), f(.6, -.09, y + .04), f(-1.4, -.09, y + .04), None, '#f1f3f1'); tri('paint', f(.6, .35, y + .04), f(1.5, 0, y + .04), f(.6, -.35, y + .04), ((0, 0),) * 3, '#f1f3f1')
for q in (((96, 310), (142, 306), (142, 342), (96, 346)), ((472, 368), (514, 366), (514, 442), (474, 446))): flat_('rbrickp', G_(*K(*q)).intersection(SITE.buffer(-.5)), 0, None, lambda x, z: YG(x, z) + .03)
NOT = unary_union([NOT] + [G_(*B((180, 455), (372, 440), (440, 462), (345, 588), (185, 612)))]); shapely.prepare(NOT)
flowers(G_(*K((84, 368), (116, 366), (116, 414), (84, 416))), 9, GRN + PINK[:1], (.5, .8), None); flowers(G_(*K((84, 484), (118, 482), (122, 524), (84, 530))), 9, GRN + PINK[:1], (.5, .8), None); flowers(G_(*K((152, 168), (494, 212), (494, 232), (150, 190))), 34, GRN * 2 + PINK[:2], (.5, .9), None)
for i in range(60): p = D(*K((_q.uniform(152, 494), 0))[0]); x9 = P_(*p)[0]; q = D(x9, K((0, 178 + (x9 * 3.2 - 2560 - 150) * .13 + _q.uniform(0, 12)))[0][1]); SITE.buffer(-2).contains(Point(q)) and rock(q, _q.uniform(.35, .7))
rails([tuple(LineString(dd(K, (522, 306), (522, 560))).interpolate(t, normalized=True).coords[0]) for t in np.linspace(0, 1, 9)], 1.0); rails([tuple(LineString(dd(K, (122, 538), (512, 575))).interpolate(t, normalized=True).coords[0]) for t in np.linspace(0, 1, 14)], 1.0)
# 정자·운동기구·전망 쉼터
gymset(D(*F((1008, 1182))[0]), .3); pergola(D(*F((962, 1030))[0]), 1.2, 4); bench_to(D(*F((1140, 1262))[0]), D(*F((1135, 1252))[0])); bench_to(D(*F((1236, 1108))[0]), D(*F((1225, 1125))[0]))
for i in range(26):                                     # 치유센터 들머리 옆 붉은 숲 객석
    p = D(*C((118 + 13 * (i % 7) + 2 * (i // 7), 362 + 6 * (i % 7) + 13 * (i // 7)))[0]); f = Fr(*p, .45); g = YG(*p); box3('paint', f, -.28, .28, -.28, .28, g - .1, g + .42, '#c8323c' if i % 2 else '#e6e2dc', 'nsewt')
# 꽃밭과 숲
flowers(G_(*A((96, 612), (212, 612), (226, 690), (150, 760), (92, 700))), 60, MIX, (.25, .5)); flowers(PTN['카페 가는 길']['l'].buffer(8).difference(PTN['카페 가는 길']['l'].buffer(4.2)), 110, MIX, (.22, .42)); flowers(PTN['힐링타운 큰길']['l'].buffer(7.5).difference(PTN['힐링타운 큰길']['l'].buffer(4.2)), 120, GRN + PINK, (.3, .6)); flowers(PTN['치유센터 뒷산책길']['l'].buffer(6).difference(PTN['치유센터 뒷산책길']['l'].buffer(2.6)), 60, MIX, (.25, .45))
woods(BLOCKS[0], 560, 14.5)
for q in ((215, 230), (560, 400), (210, 300), (420, 500), (380, 430), (240, 740), (150, 700), (80, 690)):      # 연못가 큰 나무
    p = D(*A(q)[0]); NOT.buffer(1).contains(Point(p)) or ltree(*p, 1.15, 'r')
CEN['park'] = (OX, OZ); out('park', 'BuramsanHealingTown')
# ═════════ 불암산아트포레 갤러리: 붉은 벽돌 옆벽, 청록 틀, 그림 접이문, 나무 마루 위 살 지붕 ═════════
g9 = B9['gal']['g']; y = cy('gal'); W_ = mass(g9, 'rbrick', low('gal'), y + 4.1, 'groofc', .35, '#16474a'); w = max(W_, key=lambda w: w.n[0]); TEAL = '#12474b'; L9 = w.L
w.box('paint', 0, .75, 0, .9, y - .1, y + 4.2, TEAL, 'frltb'); w.box('paint', L9 - .75, L9, 0, .9, y - .1, y + 4.2, TEAL, 'frltb'); w.box('paint', .75, L9 - .75, 0, .9, y + 2.75, y + 4.2, TEAL, 'ftb'); w.face('paint', .75, L9 - .75, .02, y, y + 2.75, None, '#f1f1ed')
w.pic('sf_grey', .85, 2.55, .05, y, y + 2.65); w.pic('mural', 2.6, L9 - .8, .06, y + .05, y + 2.65); tx_(w, 'gal', L9 / 2, y + 3.2, .5, .93)
for q in W_: q is not w and q.L > 4 and [q.pic('w_dark', q.L * t - .7, q.L * t + .7, .04, y + 1.2, y + 2.5) for t in (.3, .7)]
for i in range(15): w.box('paint', .1 + (L9 - .2) * i / 14 - .04, .1 + (L9 - .2) * i / 14 + .04, .9, 5.2, y + 3.95, y + 4.17, '#8f9092', 'frltb')
w.box('paint', 0, L9, 5.1, 5.3, y + 3.75, y + 4.1, '#4a4c4e', 'frltbk'); [w.box('paint', s - .09, s + .09, 5.1, 5.28, y - .4, y + 3.8, '#4a4c4e', 'frlk') for s in (.3, L9 - .3)]; [(lambda p: cyl('paint', p[0], p[2], y, y + .62, .38, .46, 8, '#3a3c3d') or lblob(p[0], y + .95, p[2], .5, .45, _q.choice(PINK)))(w.P(s, 1.5, 0)) for s in (.4, L9 - .4)]
p = w.P(L9 + .9, 3.5, 0); board((p[0] * S + OX, p[2] * S + OZ), 'map', (w.P(L9 + .9, 9, 0)[0] * S + OX, w.P(L9 + .9, 9, 0)[2] * S + OZ), 1.8, 1.3)
for q in ((214, 20), (214, 60), (266, 40), (266, 96), (212, 150), (268, 150), (270, 186)): p = D(*A(q)[0]); car(*p, 0 if q[0] > 240 else pi)
out('gal', 'ArtForetGallery', tuple(g9.centroid.coords[0]))
# ═════════ 불암산나비정원 ═════════
y = PDH['나비정원 마당']['h'] / S; H = 8.8; b1 = B9['bf1']['g']; W_ = mass(b1, 'dkbk', y - .8, y + H, 'groofc', .5, '#2f3133'); w = min(W_, key=lambda w: w.n[0]); s_ = max(W_, key=lambda w: w.n[1]); L9 = w.L; FIN = '#a8a184'
def fins(w, s0, s1, y0, y1, st=.55, o=.42, tip=True):   # 세로 살
    n = round((s1 - s0) / st)
    for i in range(n + 1): s = s0 + (s1 - s0) * i / n; w.box('paint', s - .045, s + .045, .08, o, y0, y1, FIN, 'frl'); tip and w.box('paint', s - .05, s + .05, .07, o + .01, y0 - .3, y0, '#e8b820', 'frlb')
g0 = L9 * .36; w.box('paint', g0 - .15, L9 - .05, 0, .06, y + .2, y + 5.9, '#e6e8e6', 'frltb'); band(w, 'fgl', g0, L9 - .2, y + .3, y + 5.8, .08); fins(w, g0, L9 - .25, y + .55, y + 6.1); fins(w, .4, g0 - .7, y + 1.5, y + 6.6, .5, .3, False); w.pic('w_gry', g0 * .5 - .55, g0 * .5 + .55, .32, y + 3.0, y + 4.5)
tx_(w, 'bf', L9 - 4.1, y + 6.45, 2.0, .1)
def bfly(w, s, y_, k=1.0, col='#d8a02c'):                # 금빛 나비(새로 그린 단순한 모양)
    P = lambda a, b_: w.P(s + a * k, .14, y_ + b_ * k)
    for m_ in (1, -1):
        for Q in (((0, .1), (.35, .75), (.95, .95), (1.0, .45), (.5, .05)), ((0, 0), (.5, -.02), (.75, -.4), (.45, -.8), (.1, -.45))):
            q = [P(a * m_, b_) for a, b_ in Q]; q = q if m_ < 0 else q[::-1]; [tri('paint', q[0], q[i], q[i + 1], ((0, 0),) * 3, col) for i in range(1, 4)]; [tri('paint', q[0], q[i + 1], q[i], ((0, 0),) * 3, col) for i in range(1, 4)]
    w.box('paint', s - .05 * k, s + .05 * k, .1, .2, y_ - .7 * k, y_ + .5 * k, '#8a5a1a', 'frltb')
bfly(w, L9 - 8.2, y + 7.4)
s_.box('paint', .5, 10.3, 0, .14, y + 3.7, y + 8.5, '#2f3133', 'frltb'); s_.sg('bill', .6, 10.2, .18, y + 3.8, y + 8.4, False); s_.box('paint', .8, 9.6, 0, 3.0, y + 3.05, y + 3.4, '#3a3c3e', 'frltb'); [s_.box('paint', a - .08, a + .08, 2.7, 2.86, y - .1, y + 3.05, '#3a3c3e', 'frlk') for a in (1.0, 5.2, 9.4)]; band(s_, 'fgl', 1.3, 9.1, y, y + 2.95, .07)
k9 = [tuple(np.array(a) * (1 - u) * (1 - v) + np.array(b_) * u * (1 - v) + np.array(c) * u * v + np.array(d) * (1 - u) * v) for (a, b_, c, d) in [dd(A, (366, 668), (573, 707), (545, 822), (338, 786))] for u, v in ((.06, .1), (.94, .1), (.94, .84), (.06, .84))]
for i in range(6):                                      # 지붕 태양광 여섯 줄(남쪽으로 기울게)
    a, b_ = [np.array(k9[0]) * (1 - t) + np.array(k9[3]) * t for t in (i / 6, (i + .78) / 6)]; c, d = [np.array(k9[1]) * (1 - t) + np.array(k9[2]) * t for t in ((i + .78) / 6, i / 6)]; yr = y + H + .2; V9 = [V3(b_, yr), V3(c, yr), V3(d, yr + .75), V3(a, yr + .75)]; n = dist(b_, c) / S / 3.3; quad('solar', *V9, ((0, 1), (n, 1), (n, .05), (0, .05))); quad('paint', V9[2], V9[1], V9[0], V9[3], None, '#8a8f93')
b2 = B9['bf2']['g']; y2 = low('bf2'); W2 = mass(b2, 'lgran2', y2, y + 5.6, 'whroof', .6, '#d9d5cb'); [w.L > 8 and band(w, 'nglassd', w.L * .08, w.L * .92, y + 1.1, y + 3.3, .05) for w in W2 if w.n[1] < 0]; r9 = dd(A, (396, 573), (661, 640), (654, 706), (380, 642)); cq = lambda u, v: tuple(np.array(r9[0]) * (1 - u) * (1 - v) + np.array(r9[1]) * u * (1 - v) + np.array(r9[2]) * u * v + np.array(r9[3]) * (1 - u) * v)
for u0, u1 in ((.06, .25), (.44, .95)): g9 = Polygon([cq(u0, .2), cq(u1, .2), cq(u1, .82), cq(u0, .82)]); flat_('grass', g9, y + 5.68); [lblob(X(p[0]), y + 5.85, Z(p[1]), .5, .35, _q.choice(GRN)) for p in [cq(_q.uniform(u0, u1), _q.uniform(.25, .78)) for _ in range(9)]]
g9 = Polygon([cq(.29, -.25), cq(.4, -.25), cq(.4, .95), cq(.29, .95)]); W3 = ring(g9)[0]; [q.face('ghw', 0, q.L, 0, y2, y + 6.6) for q in W3]; flat_('ghr', g9, y + 6.6)
mass(B9['bf3']['g'], 'cpanel', y - .8, y + 6.2, 'groofc', .3, '#5a5f63')
b4 = B9['bfg']['g'].buffer(-.02); W4 = ring(b4)[0]; [q.face('conc', 0, q.L, .02, y - .8, y + .5) or q.face('ghw', 0, q.L, 0, y + .5, y + 6.0) for q in W4]; flat_('ghr', b4, y + 6.05); [q.box('paint', 0, q.L, -.12, .1, y + 5.95, y + 6.25, '#dfe3e2', 'frltk') for q in W4]
for q in W4:                                            # 온실 안 나무가 비치는 느낌: 아래쪽 초록 그늘
    q.n[1] > .5 and q.L > 6 and [q.box('paint', s - .05, s + .05, 0, .08, y + .5, y + 6, '#eef1ef', 'frl') for s in np.arange(.1, q.L, 2.4)]
car(*D(*A((300, 752))[0]), 1.4)
flowers(G_(*A((340, 664), (360, 664), (332, 786), (312, 782))).difference(b1.buffer(.6)), 22, GRN + PINK[:1], (.4, .7), None); flowers(G_(*A((398, 884), (606, 922), (604, 942), (392, 900))), 60, MIX + GRN, (.25, .5), None)
[bench_to(D(*A(q)[0]), D(*A(t)[0])) for q, t in (((320, 908), (340, 925)), ((350, 922), (370, 940)), ((376, 940), (396, 958)))]; out('bf', 'ButterflyGarden', tuple(b1.centroid.coords[0]))
# ═════════ 노원정원지원센터·카페포레스트: 박공 유리온실 두 채, 흰 그늘막, 야외 자리 ═════════
y = PDH['카페 마당']['h'] / S
for n in ('cf1', 'cf2'):
    P = list(B9[n]['g'].exterior.coords)[:-1]; P = ring(B9[n]['g'])[1]; i0 = max(range(4), key=lambda i: dist(P[i], P[(i + 1) % 4])); P = P[i0:] + P[:i0]; W_ = ring(P)[0]; gable('ghr', P, y + 3.3, 1.9, 'ghw', .25)
    for w in W_: w.face('ghw', 0, w.L, 0, y + .5, y + 3.3); w.face('rbrick', 0, w.L, .03, y - .7, y + .5); w.box('paint', 0, w.L, -.05, .08, y + 3.2, y + 3.36, '#e9ecea', 'frltb'); w.L > 9 and [w.box('paint', s - .05, s + .05, 0, .07, y + .5, y + 3.25, '#f1f3f1', 'frl') for s in np.arange(.05, w.L, 2.4)]
    w = min(W_, key=lambda w: w.n[0]); m9 = w.L / 2
    if n == 'cf2': w.box('rbrick', m9 - 1.9, m9 + 1.9, 0, 1.2, y - .3, y + 3.0, None, 'frlt'); w.pic('sf_wood', m9 - 1.3, m9 + 1.3, 1.23, y, y + 2.45); w.box('paint', m9 - 2.3, m9 + 2.3, 0, 1.4, y + 2.95, y + 3.55, '#3a3c3d', 'frltb'); tx_(w, 'cafew', m9, y + 3.04, .44, 1.43)
    else: w.pic('sf_grey', m9 - 1.2, m9 + 1.2, .07, y, y + 2.5)
    e = max(W_, key=lambda w: w.n[0]); e.pic('sf_grey', e.L / 2 - 1.2, e.L / 2 + 1.2, .07, y, y + 2.5)
ta = -.1
for q0, nu, nv, st in (((768, 688), 2, 2, (23, 26)), ((818, 674), 3, 3, (27, 25)), ((984, 742), 2, 5, (22, 26))):
    for i in range(nu):
        for j in range(nv): p = D(*A((q0[0] + st[0] * i, q0[1] + st[1] * j + 2 * i))[0]); tent4(p, 1.6, ta, y, 2.6, .18, '#f4f4ef'); (i + j) % 2 == 0 and (cyl('wood', X(p[0]), Z(p[1]), y + .68, y + .74, .5, n=8), cyl('paint', X(p[0]), Z(p[1]), y, y + .68, .05, n=5, col='#3a3c3d', cap=False), [cyl('paint', X(p[0]) + .85 * cos(a), Z(p[1]) + .85 * sin(a), y, y + .45, .2, n=6, col='#4f5a4a') for a in (.5, 2.6, 4.7)])
for q in ((955, 720), (960, 770), (960, 820), (1046, 724), (1085, 720)): p = D(*A(q)[0]); parasol(p, y, 1.5, 2.6, '#8d8272')
for b_ in BEDS: [q.box('wood', 0, q.L, -.1, .06, y - .1, y + .28, None, 'frltk') for q in ring(b_)[0]]; flowers(b_, 24, MIX, (.22, .45), None)
c = D(*A((1136, 760))[0]); cyl('gran1', X(c[0]), Z(c[1]), y, y + .5, 1.1, 1.1, 10); cyl('gran1', X(c[0]), Z(c[1]), y + .5, y + 1.2, .3, .2, 8); cyl('gran1', X(c[0]), Z(c[1]), y + 1.2, y + 1.35, .6, .7, 8)
board(D(*A((722, 912))[0]), 'cafe', D(*A((660, 935))[0]), 1.5, 2.2); p = D(*A((1232, 798))[0]); [rock((p[0] + dx, p[1] + dz), r) for dx, dz, r in ((0, 0, 1.0), (4, 1.5, .8), (-4, 2, .9), (2, 4, .6))]; w = fw(D(*A((1222, 806))[0]), D(*A((1246, 794))[0]), D(*A((1262, 830))[0])); w.box('paint', 0, w.L, -.1, 0, y + .5, y + 1.05, '#5a3d26', 'frltk'); w.sg('cafeh', .05, w.L - .05, .03, y + .5, y + 1.05)
flowers(G_(*A((905, 642), (1060, 672), (1060, 696), (905, 690))), 50, MIX, (.22, .4), None)
Q = dd(A, (742, 874), (840, 880), (940, 884)); rails([tuple(LineString(Q).interpolate(t, normalized=True).coords[0]) for t in np.linspace(0, 1, 10)], .9, 'rail'); out('cafe', 'CafeForest', tuple(B9['cf2']['g'].centroid.coords[0]))
# ═════════ 불암산 산림치유센터: 검게 그을린 나무판 벽 ═════════
y = PDH['치유센터 마당']['h'] / S
for n, H in (('h1', 5.0), ('h2', 4.4), ('h3', 5.4)):
    W_ = mass(B9[n]['g'], 'bwood', y - .8, y + H, 'groofc', .35, '#2b2c2e')
    for w in W_:
        if w.L < 4: continue
        k = max(1, int(w.L / 4.2))
        for i in range(k):
            s = w.L * (i + .5) / k
            if n == 'h1' and w.n[0] < -.5: w.box('paint', s - .85, s + .85, 0, .02, y + .95, y + 2.35, '#232426', 'f'); w.pic('w_dark', s - .7, s + .7, .04, y + 1.05, y + 2.25)
            else: w.pic('sf_grey' if i % 2 == 0 and w.n[1] > .1 else 'w_dark', s - 1.15, s + 1.15, .05, y + (0 if i % 2 == 0 and w.n[1] > .1 else 1.0), y + 2.5)
w = min(ring(B9['h1']['g'])[0], key=lambda w: w.n[0] - w.L * .05); tx_(w, 'heal', w.L * .7, y + 3.35, .95, .12); w.box('paint', w.L - .7, w.L - .3, 0, .05, y + 1.9, y + 2.4, '#2f56a4', 'frlt')
Q = [p for p in B9['h1']['g'].buffer(-.5).exterior.coords]; rf = lambda P: [(fence([a, b_], 'rail', 1.1, '#2b2c2e', [(y + 5.1) * S] * 2), fence([b_, a], 'rail', 1.1, None, [(y + 5.1) * S] * 2)) for a, b_ in zip(P, P[1:])]; rf(Q)
h = dd(C, (338, 392), (410, 355), (507, 507), (426, 551)); hq = lambda u, v: tuple(np.array(h[0]) * (1 - u) * (1 - v) + np.array(h[1]) * u * (1 - v) + np.array(h[2]) * u * v + np.array(h[3]) * (1 - u) * v)
for v0, v1 in ((.05, .46), (.52, .92)): g9 = Polygon([hq(.2, v0), hq(.5, v0), hq(.5, v1), hq(.2, v1)]); [q.face('paint', 0, q.L, 0, y + 5, y + 5.7, None, '#eceeee') for q in ring(g9)[0]]; flat_('whroof', g9, y + 5.7)
for i in range(16): p = hq(.82, .06 + .055 * i); lblob(X(p[0]), y + 5.6, Z(p[1]), .55, .6, _q.choice(GRN))
e = max(ring(B9['h3']['g'])[0], key=lambda w: w.L * (w.n[0] > 0)); h = dd(C, (530, 334), (616, 283), (702, 458), (606, 499)); hq = lambda u, v: tuple(np.array(h[0]) * (1 - u) * (1 - v) + np.array(h[1]) * u * (1 - v) + np.array(h[2]) * u * v + np.array(h[3]) * (1 - u) * v); yr = y + 5.6; V9 = [V3(hq(*q), yr + k) for q, k in (((.94, .05), 0), ((.94, .9), 0), ((.62, .9), .7), ((.62, .05), .7))]; n = 7; (lambda up: quad('solar', *(V9 if up else V9[::-1]), ((0, 1), (n, 1), (n, 0), (0, 0))))(np.cross(np.subtract(V9[1], V9[0]), np.subtract(V9[2], V9[0]))[1] > 0)
for q in ((245, 340), (266, 357)): p = D(*C(q)[0]); parasol(p, YG(*p), 1.6, 2.6)
for q in ((505, 462), (524, 458), (560, 520)): parasol(D(*C(q)[0]), y, 1.5, 2.6)
[bench_to(D(*C(q)[0]), D(*C(t)[0])) for q, t in (((470, 570), (500, 540)), ((552, 536), (545, 510)), ((340, 290), (380, 260)), ((450, 222), (420, 260)))]
flowers(G_(*C((286, 288), (440, 196), (446, 206), (294, 300))), 46, MIX, (.25, .45), None); flowers(G_(*C((628, 290), (652, 284), (724, 440), (704, 452))), 46, MIX + GRN, (.25, .5), None); flowers(G_(*C((330, 400), (340, 396), (424, 556), (412, 562))), 30, GRN, (.4, .7), None)
p = D(*C((296, 470))[0]); board(p, 'town', D(*C((270, 480))[0]), 2.2, .65); out('heal', 'ForestHealingCenter', tuple(B9['h2']['g'].centroid.coords[0]))
# ═════════ 유아숲체험장 ═════════
y = PDH['방긋 마당']['h'] / S; W_ = mass(B9['bk']['g'], 'whroof', low('bk'), y + 3.3, 'whroof', .3, '#eceeee'); w = max(W_, key=lambda w: w.n[1] + w.L * .02); k = max(2, round(w.L / 3)); [w.pic('sf_wood', w.L * (i + .5) / k - 1.25, w.L * (i + .5) / k + 1.25, .05, y + .05, y + 2.5) for i in range(k)]; w.box('paint', 0, w.L, 0, .12, y + 2.65, y + 3.5, '#f2c23a', 'frltb'); tx_(w, 'bang', w.L / 2, y + 2.78, .62, .15); [q.pic('w_wht', q.L / 2 - .8, q.L / 2 + .8, .04, y + 1.1, y + 2.3) for q in W_ if q is not w and q.L > 3]
for q in ((516, 690), (558, 712), (592, 728), (500, 724), (540, 748), (532, 784)): tent4(D(*C(q)[0]), 2.35, .55, y, 2.7, 1.3)
for q in ((520, 705), (548, 735)): p = D(*C(q)[0]); f = Fr(*p, .55); box3('wood', f, -.9, .9, -.38, .38, y + .55, y + .61, None, 'nsewtb'); [box3('wood', f, -.9, .9, s - .15, s + .15, y + .3, y + .36, None, 'nsewtb') for s in (-.7, .7)]
y = PDH['별그늘 마당']['h'] / S; star(D(*C((995, 692))[0]), 7.2, y); [tent4(D(*C(q)[0]), 1.9, -.6, y, 2.5, .8) for q in ((914, 756), (934, 740), (926, 770), (946, 754))]
c9 = D(*C((995, 692))[0]); [(lambda p: cyl('wood', X(p[0]), Z(p[1]), y, y + .42, .28, n=7))((c9[0] + r * S * cos(a), c9[1] + r * S * sin(a))) for r, k in ((2.2, 7), (3.8, 11)) for a in np.linspace(0, 2 * pi, k, endpoint=False)]
p = D(*C((1108, 668))[0]); f = Fr(*p, .5); g = YG(*p); box3('wood', f, -1.9, 1.9, -1.6, 1.6, g - .3, g + 2.4, None, 'nsew'); P = [f(a, b_, 0) for a, b_ in ((-1.9, 1.6), (1.9, 1.6), (1.9, -1.6), (-1.9, -1.6))]; gable('brroof', [(q[0] * S + OX, q[2] * S + OZ) for q in P], g + 2.4, 1.1, 'wood', .35)
# 나무집 마당: 고무칩 원, 흰 그늘막 탁자, 나무집 놀이대
y = PDH['나무집 마당']['h'] / S; p = D(*C((735, 827))[0]); f = Fr(*p, -.18); box3('paint', f, -1.3, 1.3, -3.4, 3.4, y + 2.6, y + 2.72, '#f6f6f2', 'nsewtb'); [box3('paint', f, a - .05, a + .05, b_ - .05, b_ + .05, y, y + 2.6, '#8a6a48', 'nsew') for a in (-1.1, 1.1) for b_ in (-3.1, 3.1)]; box3('wood', f, -.45, .45, -2.6, 2.6, y + .55, y + .62, None, 'nsewtb'); [box3('wood', f, s - .16, s + .16, -2.6, 2.6, y + .3, y + .36, None, 'nsewtb') for s in (-.85, .85)]
p = D(*C((692, 852))[0]); f = Fr(*p, .3); [box3('wood', f, a - .1, a + .1, b_ - .1, b_ + .1, y - .2, y + 3.6, None, 'nsew') for a in (-1.1, 1.1) for b_ in (-1.1, 1.1)]; box3('wood', f, -1.3, 1.3, -1.3, 1.3, y + 1.5, y + 1.62, None, 'nsewtb'); [box3('wood', f, *q, y + 1.62, y + 2.4, None, 'nsewt') for q in ((-1.25, 1.25, -1.25, -1.15), (-1.25, -1.15, -1.25, 1.25), (1.15, 1.25, -1.25, .2))]; P = [f(a, b_, 0) for a, b_ in ((-1.4, 1.4), (1.4, 1.4), (1.4, -1.4), (-1.4, -1.4))]; gable('brroof', [(q[0] * S + OX, q[2] * S + OZ) for q in P], y + 3.5, 1.2, 'wood', .3)
A_, B8 = [f(a, 1.3, y + 1.6) for a in (-.4, .4)], [f(a, 4.1, y + .15) for a in (-.4, .4)]; quad('paint', B8[0], B8[1], A_[1], A_[0], None, '#e8b82c'); quad('paint', A_[0], A_[1], B8[1], B8[0], None, '#c8981c'); [bar('paint', f(-1.35 - .28 * i, -.5, y + 1.45 - .3 * i), f(-1.35 - .28 * i, .5, y + 1.45 - .3 * i), .12, '#8a6a48') for i in range(5)]
# 동물 정원
y = PDH['동물 정원']['h'] / S; [parasol(D(*C(q)[0]), y, 1.1, 2.1) for q in ((646, 706), (663, 718))]
for q, t, k, cl, fu in (((606, 812), (570, 870), 'rabbit', '#3f8fc8', '#f3e6d8'), ((622, 826), (590, 870), 'rabbit', '#c8323c', '#f1d8c4'), ((640, 742), (620, 800), 'bear', '#3f6fb0', '#a8743c'), ((690, 712), (660, 730), 'rabbit', '#e8a0b8', '#f6f1ea'), ((716, 708), (700, 740), 'duck', '#f4f4f0', '#f6f6f2'), ((752, 704), (730, 720), 'bear', '#c8502c', '#c89a5c'), ((790, 676), (770, 690), 'duck', '#3f8fc8', '#f6f6f2'), ((822, 664), (800, 670), 'rabbit', '#5f9a4a', '#d9b48c'), ((642, 808), (620, 850), 'bear', '#e0b02c', '#8a5a34')): animal(D(*C(q)[0]), D(*C(t)[0]), k, 1.35, cl, fu)
board(D(*C((588, 826))[0]), 'welc', D(*C((560, 880))[0]), 1.2, .45); board(D(*C((574, 866))[0]), 'kids', D(*C((540, 900))[0]), 2.6, .75); board(D(*C((752, 716))[0]), 'kgar', D(*C((730, 730))[0]), 1.8, .5)
flowers(PTN['동물길']['l'].buffer(8).difference(PTN['동물길']['l'].buffer(2.6)), 90, ['#e8c23a', '#d8b030', '#e0503a', '#6d9a43', '#e88ab4'], (.25, .45)); [rock(D(*C((_q.uniform(690, 870), _q.uniform(640, 720)))[0]), _q.uniform(.3, .7)) for _ in range(16)]
# 교통 놀이길: 건널목·신호등·작은 표지
T9 = PTN['교통놀이길']; l = T9['l']; s0 = l.length * .72; a, b_ = [np.array(l.interpolate(s0 + v).coords[0]) for v in (-1, 1)]; u = (b_ - a) / np.hypot(*(b_ - a)); v9 = np.array((-u[1], u[0])); c = (a + b_) / 2
for i in range(6): p = c + v9 * (i - 2.5) * 1.35; q9 = [p + u * 2.2 + v9 * .4, p - u * 2.2 + v9 * .4, p - u * 2.2 - v9 * .4, p + u * 2.2 - v9 * .4]; V9 = [V3(q, YG(*q) + .04) for q in q9]; quad('paint', *(V9 if np.cross(np.subtract(V9[1], V9[0]), np.subtract(V9[2], V9[0]))[1] > 0 else V9[::-1]), None, '#f3f4f1')
for s in (1, -1): p = c + v9 * s * 5.6; g = YG(*p); post(p, g - .2, g + 2.1, .05, '#4a4c4e'); f = Fr(*p, -atan2(u[1], u[0])); box3('paint', f, -.16, .16, -.13, .13, g + 2.0, g + 2.75, '#26282a', 'nsewtb'); [pblob(*f(.17, 0, g + 2.58 - .2 * i), .07, .07, .07, k, 5) for i, k in enumerate(('#d8322c', '#e8b82c', '#3a9a4a'))]
for i in range(1, 8): a, b_ = [l.interpolate(l.length * t) for t in ((i + .15) / 9, (i + .6) / 9)]; i != 6 and lines([(a.x, a.y), (b_.x, b_.y)], .12, YG((a.x + b_.x) / 2, (a.y + b_.y) / 2) + .05, '#f2d23a')
# 물놀이 마당: 놀이대·그늘막·그네
y = PDH['물놀이 마당']['h'] / S; slide(*D(*C((958, 975))[0]), -.35); tent4(D(*C((1030, 984))[0]), 1.9, -.35, y, 2.6, .9); swing(*D(*C((945, 1016))[0]), -.3); [tent4(D(*C(q)[0]), 1.5, -.5, YG(*D(*C(q)[0])), 2.3, .7) for q in ((966, 882), (1008, 914))]
for i, k in enumerate(('#e8b82c', '#3f8fc8', '#d8502c', '#5f9a4a')): p = D(*C((990 + 9 * i, 1000 + 4 * i))[0]); cyl('paint', X(p[0]), Z(p[1]), y, y + .35 + .12 * i, .35, n=8, col=k)
# 줄타기·통나무 다리
a, b_ = dd(C, (800, 806), (846, 866)); ga, gb = YG(*a), YG(*b_); [[bar('paint', V3(p, g - .2), V3(p, g + 2.4), .16, '#8a6a48')] for p, g in ((a, ga), (b_, gb))]; [bar('paint', V3(a, ga + h), V3(b_, gb + h), .05, '#c9a86a') for h in (.45, 1.2, 1.9)]
for i in range(9): p = D(*C((816 + 7 * i, 720 + 5 * i * (i % 2) + 4 * i))[0]); cyl('wood', X(p[0]), Z(p[1]), YG(*p) - .2, YG(*p) + .25 + .1 * (i % 3), .24, n=7)
out('kids', 'ForestPlayground', D(*C((735, 827))[0]))
# ═════════ 피크닉장 ═════════
y = PDH['피크닉장']['h'] / S; c = PICT; x, z = X(c[0]), Z(c[1]); R9 = 3.0; A9 = [(x + R9 * cos(a), y + .05, z + R9 * sin(a)) for a in np.linspace(.2, .2 + 2 * pi, 9)[:-1]]; cyl('paint', x, z, y, y + 4.0, .09, n=6, col='#c8622c'); T9 = (x, y + 3.9, z)
for i in range(8):                                      # 그물 오름탑
    a, b_ = A9[i], A9[(i + 1) % 8]; bar('paint', a, T9, .05, '#d8862c'); [bar('paint', tuple(np.array(a) * (1 - t) + np.array(T9) * t), tuple(np.array(b_) * (1 - t) + np.array(T9) * t), .035, '#8a3a2a') for t in (.12, .3, .48, .66, .82)]
for q, col in (((702, 412), '#e8b04a'), ((726, 406), '#e88a8a'), ((752, 402), '#f0a8b4'), ((786, 392), '#e8b04a'), ((652, 436), '#8fb86a'), ((600, 448), '#7ab0c8')): parasol(D(*E(q)[0]), y, 1.6, 2.5, col)
for q in ((700, 435), (726, 430), (754, 424), (782, 414), (640, 330), (690, 300), (740, 275), (600, 380), (560, 430)): p = D(*E(q)[0]); f = Fr(*p, .33); box3('wood', f, -1.1, 1.1, -.85, .85, y + .28, y + .36, None, 'nsewtb'); [box3('paint', f, a - .05, a + .05, -.75, .75, y, y + .3, '#4a4038', 'ew') for a in (-.95, .95)]
p = D(*E((860, 262))[0]); f = Fr(*p, 0); box3('paint', f, -1.6, 1.6, -1.1, 1.1, y, y + 2.5, '#f1f1ec', 'nsew'); box3('paint', f, -1.8, 1.8, -1.3, 1.3, y + 2.5, y + 2.75, '#e8762c', 'nsewtb'); box3('paint', f, -1.1, 1.1, 1.08, 1.12, y + 1.0, y + 2.1, '#2c3236', 's'); box3('wood', f, -1.3, 1.3, 1.1, 1.5, y + .92, y + 1.0, None, 'nsewtb')
W_ = mass(B9['wc']['g'], 'wood', low('wc'), y + 3.1, 'zinc', .3, '#4a4d50'); w = min(W_, key=lambda w: w.n[1]); [w.pic('sf_wh', w.L * t - .8, w.L * t + .8, .05, y, y + 2.2) for t in (.3, .7)]; w.sg('wc', w.L * .38, w.L * .62, .1, y + 2.35, y + 2.95)
rg = LineString(D_(*RING)); rails([p for p in side(rg, 4.4 if Polygon(D_(*RING)).exterior.is_ccw else 4.4, .12, .62, 3.2) if SITE.buffer(-2).contains(Point(p))] if not Polygon(D_(*RING)).contains(Point(side(rg, 4.4)[10])) else [p for p in side(rg, -4.4, .12, .62, 3.2) if SITE.buffer(-2).contains(Point(p))], 1.0)
flowers(Polygon(D_(*RING)).buffer(-3.2).difference(Polygon(D_(*RING)).buffer(-5.4)).difference(PGREEN.buffer(1)), 80, MIX + GRN * 2, (.25, .5), None); board(D(*E((478, 438))[0]), 'pic', D(*E((430, 470))[0]), 2.4, .7); [lamp(*D(*E(q)[0])) for q in ((520, 410), (640, 290), (800, 235), (985, 330), (850, 400), (700, 455), (200, 440))]
[bench_to(D(*E(q)[0]), D(*E(t)[0])) for q, t in (((850, 330), (932, 312)), ((880, 270), (932, 312)), ((880, 356), (932, 312)))]; out('pic', 'PicnicGarden', D(*E((760, 350))[0]))
# ═════════ 공사장 가림막(동북선 공사 터 둘레 — 나중에 그 터를 만들면 이 모델만 지운다) ═════════
z0, x0, x1 = D(*F((0, 372))[0])[1], 7455., D(*F((1160, 0))[0])[0]
def hoard(P, h=3.0):
    for a, b_ in zip(P, P[1:]):
        n = max(1, round(dist(a, b_) / S / 2.5)); Q = [tuple(np.array(a) + (np.array(b_) - a) * i / n) for i in range(n + 1)]
        for i, (p, q) in enumerate(zip(Q, Q[1:])):
            g = min(float(nat(*p)[0]), float(nat(*q)[0])) / S; col = '#eceeed' if i % 5 else '#3f9a6a'
            for r, s in ((p, q), (q, p)): w = Wall(r, s); w.face('paint', 0, w.L, .03, g - .8, g + h, None, col); w.face('paint', 0, w.L, .04, g + h - .5, g + h - .3, None, '#3f9a6a')
hoard([(x0, D(*F((0, 752))[0])[1]), (x0, z0), (x1, z0), (x1, D(*F((0, 638))[0])[1])]); hoard([p for p in dd(F, (1172, 640), (1172, 756), (1118, 760), (930, 748), (880, 756), (868, 826), (800, 924))]); c = ((x0 + x1) / 2, D(*F((0, 553))[0])[1]); out('gong', 'ConstructionHoarding', c)

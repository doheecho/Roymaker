# 단지 안 조경과 시설(스카이뷰 + 거리뷰): 화강석 경계석, 길섶 화단의 관목 줄, 공동 현관 앞, 놀이터, 둥근 뜰, 퍼걸러, 가로등, 안내판, 차단봉, 분리수거장, 환기구
def stone_(x, y, z, rx, ry, rz, col):                      # 매끈한 돌덩이(잎 무늬 없이)
    V, _ = ico(); P = np.array(V) * (rx, ry, rz) + (x, y, z); F_ = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for a, b, c in F_:
        m = [(P[i] + P[j]) / 2 for i, j in ((a, b), (b, c), (c, a))]; m = [(np.array((x, y, z)) + (v - (x, y, z)) * 1.14) for v in m]
        for q in ((P[a], m[0], m[2]), (m[0], P[b], m[1]), (m[2], m[1], P[c]), (m[0], m[1], m[2])): k = .78 + .3 * max(0, float(np.cross(q[1] - q[0], q[2] - q[0])[1] / (np.linalg.norm(np.cross(q[1] - q[0], q[2] - q[0])) + 1e-9))); tri('paint', *[tuple(v) for v in q], ((0, 0),) * 3, mulc(col, min(k, 1)))
KEEP = []                                                 # 시설 자리(관목을 심지 않는다)
def keep(fn, r):
    def g(x, z, *a, **k): KEEP.append((x, z, r)); return fn(x, z, *a, **k)
    return g
def rims():                                               # 데크 가장자리 검은 난간
    for g, h in ((POD, DA), (EST, DC), (NCT, DC)):
        IN = LineString(max(geoms(g.buffer(-.7)), key=lambda q: q.area).exterior.coords); P = along(IN, 4); E_ = LineString(g.exterior.coords); hh = ys(P); k = []
        for p in P: q = E_.interpolate(E_.project(Point(p))); o = (p[0] + (q.x - p[0]) * 3.4, p[1] + (q.y - p[1]) * 3.4); k.append(gh(*o) if SITE.contains(Point(o)) else float(OUT(*o)[0]))
        for i in range(len(P) - 1):
            if hh[i] - k[i] > 1.2 and hh[i + 1] - k[i + 1] > 1.2 and not DRV.buffer(1).contains(Point(P[i])): fence([P[i], P[i + 1]], 'bfence', 1.15, None, hh[i:i + 2])
_bd = unary_union(list(AF.values())); _solid = unary_union([_bd.buffer(1.4), CRT.buffer(1.5), *[affinity.scale(Point(x, z).buffer(r, 20), 1.15, .95) for x, z, r in PLAY.values()], DEC.buffer(.6)])
def curb(line, w=.17, h=.15, c='#c9c9c6'):                 # 화강석 경계석: 길보다 한 뼘 높은 낮은 턱
    P = along(line, 3.2)
    for a, b in zip(P, P[1:]):
        l = dist(a, b)
        if l < .05: continue
        ya, yb = YG(*a), YG(*b); n = ((b[1] - a[1]) / l * w * S / 2, -(b[0] - a[0]) / l * w * S / 2); A0, A1, B0, B1 = (a[0] - n[0], a[1] - n[1]), (a[0] + n[0], a[1] + n[1]), (b[0] - n[0], b[1] - n[1]), (b[0] + n[0], b[1] + n[1]); up = lambda p, y: V3(p, y + h)
        q = [up(A0, ya), up(B0, yb), up(B1, yb), up(A1, ya)]; nn = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1]; quad('paint', *(q if nn > 0 else q[::-1]), None, c)
        for s, t in ((A0, B0), (B1, A1)): ys_, yt = (ya, yb) if s is A0 else (yb, ya); r = [V3(s, ys_ - .05), V3(t, yt - .05), up(t, yt), up(s, ys_)]; quad('paint', *(r if nn < 0 else r[::-1]), None, '#aeaeab')
RED, GRN_ = ['#8f5a48', '#9a6450', '#86503f', '#a8705a'], ['#5a7f3a', '#648c40', '#4d7236', '#72994a']
def shrub(x, z, r, h, c): blob(X(x), YG(x, z) + h * .42, Z(z), r, h * .62, r, c)
def edges(g, d): return [LineString(q.exterior.coords) for q in geoms(g.buffer(d), 4)] + [LineString(i.coords) for q in geoms(g.buffer(d), 4) for i in q.interiors if Polygon(i).area > 12]
def beds():                                               # 길섶 화단: 경계석 바로 뒤 낮은 산울타리 줄, 그 뒤로 철쭉·회양목 무리, 원뿔 상록수
    R = random.Random(77); ok = unary_union([r[1] for r in REG if r[0] in ('bed', 'deckA', 'deckC', 'deckN')]).difference(_solid).difference(unary_union([Point(x, z).buffer(r) for x, z, r in KEEP] + [q.buffer(1.9) for q in (PRM, IN1, IN2, IN3, IN4, IN5, IN6, IN7, IN8)])); shapely.prepare(ok); inner = HARD.buffer(.3); shapely.prepare(inner)
    for L in edges(HARD, 1.15):
        k = 0; n = int(L.length / 2.35); c = None
        for i in range(n):
            p = L.interpolate((i + .5) * 2.35)
            if k <= 0: k, c, gap = R.randint(7, 18), R.choice([RED, GRN_, GRN_, GRN_, GRN_]), R.random() < .1
            k -= 1
            if gap or not shapely.contains_xy(ok, p.x, p.y): continue
            shrub(p.x, p.y, .84, R.uniform(.5, .62), R.choice(c))
    b = ok.bounds; PTS = []
    for _ in range(9000):
        if len(PTS) > 380: break
        p = (R.uniform(b[0], b[2]), R.uniform(b[1], b[3]))
        if not shapely.contains_xy(ok, *p) or HARD.distance(Point(p)) > 7.5 or HARD.distance(Point(p)) < 2.4 or any(abs(p[0] - q[0]) < 2.6 and dist(p, q) < 2.6 for q in PTS[-160:]): continue
        PTS.append(p); r = R.uniform(.6, 1.15); shrub(*p, r, r * R.uniform(.95, 1.25), R.choice(GRN_ + GRN_ + GRN_ + RED[:2] + ['#8aa84e', '#9ab35a']))
    for o in _bd.geoms if hasattr(_bd, 'geoms') else [_bd]:        # 동 둘레 낮은 화단 줄
        L = LineString(o.buffer(2.7).exterior.coords)
        for i in range(int(L.length / 3.1)):
            p = L.interpolate(i * 3.1)
            if shapely.contains_xy(ok, p.x, p.y) and R.random() < .8: shrub(p.x, p.y, R.uniform(.6, .85), R.uniform(.6, .95), R.choice(GRN_))
def walls_low():                                          # 자연석 낮은 화단 벽
    for P in ([(372, 1324), (369, 1332), (369, 1340)], [(283, 1352), (279, 1360), (282, 1372)], [(309, 1437), (304, 1443), (301, 1450)], [(244, 1318), (256, 1322), (268, 1328)], [(414, 1262), (404, 1270), (404, 1282)], [(346, 1400), (332, 1402), (322, 1410)]):
        L = along(BZ(*P), 2.5)
        for a, b in zip(L, L[1:]):
            ya, yb = YG(*a), YG(*b)
            for s, t, u, v in ((a, b, ya, yb), (b, a, yb, ya)): quad('nstone', V3(s, u - .1), V3(t, v - .1), V3(t, v + .6), V3(s, u + .6), ((0, 0), (dist(a, b) / S / 3, 0), (dist(a, b) / S / 3, -.25), (0, -.25)))
def slamp(x, z, a=0, h=4.6):                              # 기둥이 비스듬히 꺾인 검은 가로등
    f = Fr(x, z, a); y = YG(x, z); box3('paint', f, -.11, .11, -.08, .08, y - .1, y + .9, '#33383e', 'nsew'); bar('paint', f(0, 0, y + .8), f(.35, 0, y + h), .13, '#33383e'); bar('paint', f(.35, 0, y + h), f(1.5, 0, y + h + .25), .1, '#33383e'); p = f(1.35, 0, y + h + .12); blob(p[0], p[1], p[2], .42, .09, .3, '#3c4147'); q = f(1.35, 0, y + h + .04); cyl('paint', q[0], q[2], q[1] - .02, q[1] + .01, .28, n=8, col='#fff4d2')
def cone_(x, z, r=.9, h=2.4): y = YG(x, z); blob(X(x), y + h * .36, Z(z), r, h * .46, r, '#3f6236'); blob(X(x), y + h * .74, Z(z), r * .6, h * .42, r * .6, '#47703c')
def stopsign(x, z, a=0):                                  # 빨간 세움 표지
    f = Fr(x, z, a); y = YG(x, z); cyl('paint', f.o[0], f.o[1], y, y + .16, .27, .2, 8, '#c9302b'); cyl('paint', f.o[0], f.o[1], y + .16, y + .75, .07, n=6, col='#d8382f', cap=False); n = 14
    for s in (1, -1): [tri('stopc', f(.03 * s, 0, y + 1.0), f(.03 * s, s * .27 * cos(t0), y + 1.0 + .27 * sin(t0)), f(.03 * s, s * .27 * cos(t1), y + 1.0 + .27 * sin(t1)), ((.5, .5), (.5 - .5 * cos(t0), .5 - .5 * sin(t0)), (.5 - .5 * cos(t1), .5 - .5 * sin(t1)))) for t0, t1 in [(2 * pi * i / n, 2 * pi * (i + 1) / n) for i in range(n)]]
def bollard(x, z): p = V3((x, z), YG(x, z)); cyl('paint', p[0], p[2], p[1], p[1] + .85, .07, n=6, col='#3a3f45'); cyl('paint', p[0], p[2], p[1] + .62, p[1] + .7, .08, n=6, col='#d9c04a', cap=False)
def mirror(x, z, a): f = Fr(x, z, a); y = YG(x, z); bar('paint', f(0, 0, y), f(0, 0, y + 2.9), .1, '#d8472f'); blobp = f(.1, 0, y + 2.75); cyl('paint', blobp[0], blobp[2], y + 2.3, y + 2.3, .01, n=4, col='#333333', cap=False); [tri('paint', f(.16, 0, y + 2.8), f(.06, .5 * cos(t), y + 2.8 + .5 * sin(t)), f(.06, .5 * cos(t + .45), y + 2.8 + .5 * sin(t + .45)), ((0, 0),) * 3, '#9fb0ba') for t in np.arange(0, 2 * pi, .45)]; [tri('paint', f(.02, 0, y + 2.8), f(.04, .58 * cos(t + .45), y + 2.8 + .58 * sin(t + .45)), f(.04, .58 * cos(t), y + 2.8 + .58 * sin(t)), ((0, 0),) * 3, '#d8692f') for t in np.arange(0, 2 * pi, .45)]; [bar('paint', f(.07, .54 * cos(t), y + 2.8 + .54 * sin(t)), f(.07, .54 * cos(t + .45), y + 2.8 + .54 * sin(t + .45)), .07, '#d8692f') for t in np.arange(0, 2 * pi, .45)]
def ybar(x, z, a): f = Fr(x, z, a); y = YG(x, z); box3('paint', f, -.25, .25, -.2, .2, y, y + 1.05, '#e3b92a', 'nsewt'); box3('paint', f, -.27, .27, -.22, .22, y + .55, y + .72, '#23262a', 'nsew'); bar('paint', f(0, 0, y + .92), f(.7, 0, y + 4.9), .1, '#f2f2ee'); [bar('paint', f(.7 * t, 0, y + .92 + 3.98 * t), f(.7 * (t + .08), 0, y + .92 + 3.98 * (t + .08)), .11, '#d8382f') for t in (.15, .4, .65, .88)]; [quad('ybar', *(v if s > 0 else v[::-1]), ((0, 1), (1, 1), (1, 0), (0, 0)) if s > 0 else ((0, 0), (1, 0), (1, 1), (0, 1))[::1]) for s in (1, -1) for v in [[f(.35, .07 * s, y + .15), f(1.75, .07 * s, y + .15), f(1.75, .07 * s, y + .5), f(.35, .07 * s, y + .5)]]]
def pergola(x, z, a, L=5.6, W=3.0, roof='slat'):          # 나무 그늘집과 긴 의자
    f = Fr(x, z, a); y = YG(x, z); [box3('wood', f, i - .1, i + .1, j - .1, j + .1, y - .1, y + 2.6, None, 'nsew') for i in (-L / 2 + .3, L / 2 - .3) for j in (-W / 2 + .25, W / 2 - .25)]; [box3('wood', f, -L / 2, L / 2, j - .07, j + .07, y + 2.5, y + 2.72, None, 'nsewtb') for j in (-W / 2 + .25, W / 2 - .25)]
    if roof == 'slat': [box3('wood', f, i - .05, i + .05, -W / 2, W / 2, y + 2.72, y + 2.86, None, 'nsewtb') for i in np.arange(-L / 2 + .2, L / 2, .5)]
    else: box3('paint', f, -L / 2 - .3, L / 2 + .3, -W / 2 - .3, W / 2 + .3, y + 2.72, y + 2.9, roof, 'nsewtb')
    [box3('wood', f, -L / 2 + .6, L / 2 - .6, j - .2, j + .2, y + .4, y + .48, None, 'nsewtb') for j in (-W / 2 + .5, W / 2 - .5)]; [box3('pbd', f, i - .15, i + .15, j - .18, j + .18, y, y + .4, None, 'nsew') for i in (-L / 2 + .9, L / 2 - .9) for j in (-W / 2 + .5, W / 2 - .5)]
def vent(x, z, a, L=4.2, W=2.0, h=1.5):                   # 지하주차장 환기구: 화강석 상자 + 갤러리
    f = Fr(x, z, a); y = YG(x, z); box3('tile', f, -L / 2, L / 2, -W / 2, W / 2, y - .2, y + h, None, 'nsew'); box3('conc', f, -L / 2 - .08, L / 2 + .08, -W / 2 - .08, W / 2 + .08, y + h, y + h + .12, None, 'nsewtb')
    for s in (1, -1):
        v = [f(-L / 2 + .35, s * (W / 2 + .02), y + .35), f(L / 2 - .35, s * (W / 2 + .02), y + .35), f(L / 2 - .35, s * (W / 2 + .02), y + h - .25), f(-L / 2 + .35, s * (W / 2 + .02), y + h - .25)]; quad('gal', *(v if s > 0 else v[::-1]), ((0, 0), (2, 0), (2, .5), (0, .5)))
def recycle(x, z, a):                                     # 분리수거장: 지붕·기둥·색색 통
    f = Fr(x, z, a); y = YG(x, z); [box3('paint', f, i - .06, i + .06, j - .06, j + .06, y, y + 2.5, '#5a6068', 'nsew') for i in (-3, 0, 3) for j in (-1.2, 1.2)]; box3('paint', f, -3.4, 3.4, -1.6, 1.6, y + 2.5, y + 2.64, '#6f7680', 'nsewtb'); box3('wood', f, -3, 3, -1.24, -1.16, y + .1, y + 2.1, None, 'ns'); box3('paint', f, -2.8, 2.8, -1.0, -.1, y, y + 1.3, '#8f959c', 'ewt'); quad('bins', f(-2.8, -.1, y), f(2.8, -.1, y), f(2.8, -.1, y + 1.35), f(-2.8, -.1, y + 1.35), ((0, 1), (1, 1), (1, 0), (0, 0)))
def bikes(x, z, a, n=6):                                  # 자전거 거치대
    f = Fr(x, z, a); y = YG(x, z); [box3('paint', f, i - .05, i + .05, .7, .8, y, y + 2.1, '#4a5058', 'nsew') for i in (-n * .3, n * .3)]; box3('paint', f, -n * .3 - .3, n * .3 + .3, -.7, 1.0, y + 2.1, y + 2.17, '#8fa3ad', 'nsewtb'); R = random.Random(int(x))
    for i in range(n):
        o = (i - (n - 1) / 2) * .6; c = R.choice(['#c8443c', '#3f6fb0', '#2f3338', '#4f9a6a', '#d9a23a']); pts = lambda b: [(f(o, b + .32 * cos(t), y + .33 + .32 * sin(t))) for t in np.linspace(0, 2 * pi, 8)]
        for b in (-.5, .45): q = pts(b); [bar('paint', u, v, .04, '#26292c') for u, v in zip(q, q[1:])]
        bar('paint', f(o, -.5, y + .33), f(o, -.1, y + .8), .05, c); bar('paint', f(o, -.1, y + .8), f(o, .35, y + .78), .05, c); bar('paint', f(o, .45, y + .33), f(o, .32, y + .98), .05, c); bar('paint', f(o, -.1, y + .8), f(o, -.02, y + .33), .05, c); bar('paint', f(o - .2, .32, y + .98), f(o + .2, .32, y + .98), .04, '#26292c'); box3('paint', f, o - .07, o + .07, -.2, .02, y + .86, y + .91, '#26292c', 'nsewt')
def gym(x, z, a):                                         # 운동기구 넷
    f = Fr(x, z, a); y = YG(x, z)
    for i, c in enumerate(('#2f7fb0', '#e0a52a', '#3f9a5a', '#d8553c')): o = (i - 1.5) * 2.4; bar('paint', f(o, 0, y), f(o, 0, y + (1.5 if i % 2 else 2.1)), .12, c); bar('paint', f(o - .5, 0, y + 1.4), f(o + .5, 0, y + 1.4), .07, '#c9ced2'); box3('paint', f, o - .35, o + .35, .15, .45, y + .3, y + .36, c, 'nsewtb'); bar('paint', f(o, 0, y + .33), f(o, .4, y + .33), .07, '#c9ced2')
def table(x, z):                                          # 둥근 돌 탁자와 의자
    p = V3((x, z), YG(x, z)); cyl('paint', p[0], p[2], p[1], p[1] + .7, .12, n=6, col='#8a8f95', cap=False); cyl('paint', p[0], p[2], p[1] + .7, p[1] + .78, .5, n=10, col='#dcdcd8'); [cyl('paint', p[0] + .95 * cos(t), p[2] + .95 * sin(t), p[1], p[1] + .42, .2, n=7, col='#b9a68c') for t in np.arange(0, 2 * pi, pi / 2)]
def playset(x, z, a, c1='#e0553c', c2='#3f7fc4', c3='#f0c23a'):   # 성 모양 복합 놀이대: 지붕 탑 셋, 미끄럼틀 둘, 그물, 난간
    f = Fr(x, z, a); y = YG(x, z); tw = [(0, 0, 1.5, c1), (3.1, .4, 1.1, c2), (-2.9, .9, 1.2, '#4f9a5a')]
    for i, j, h, rc in tw:
        [box3('paint', f, i + p - .06, i + p + .06, j + q - .06, j + q + .06, y, y + h + 1.9, '#8a9096', 'nsew') for p in (-.8, .8) for q in (-.8, .8)]; box3('wood', f, i - .85, i + .85, j - .85, j + .85, y + h - .1, y + h, None, 'nsewtb'); t = f(i, j, y + h + 2.9); c = [f(i + p, j + q, y + h + 1.85) for p, q in ((-1.1, 1.1), (1.1, 1.1), (1.1, -1.1), (-1.1, -1.1))]; [(tri('paint', c[k], c[(k + 1) % 4], t, ((0, 0),) * 3, rc), tri('paint', c[(k + 1) % 4], c[k], t, ((0, 0),) * 3, mulc(rc, .7))) for k in range(4)]; [box3('paint', f, i - .8, i + .8, j + q - .03, j + q + .03, y + h + .1, y + h + .85, c3 if q > 0 else c2, 'nst') for q in (-.8,)]
    for (i0, j0, h0), (i1, j1, h1) in (((.8, 0, 1.5), (2.3, .4, 1.1)), ((-.8, .3, 1.5), (-2.1, .9, 1.2))): p = [f(i0, j0 - .45, y + h0), f(i1, j1 - .45, y + h1), f(i1, j1 + .45, y + h1), f(i0, j0 + .45, y + h0)]; n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))[1]; quad('wood', *(p if n > 0 else p[::-1])); [bar('paint', f(i0, j0 + s, y + h0 + .8), f(i1, j1 + s, y + h1 + .8), .05, c3) for s in (-.45, .45)]
    for i, j, h, sg, c in ((0, .8, 1.5, 1, c3), (3.1, -.45, 1.1, -1, '#e0553c')):
        for s in (-.3, .3): bar('paint', f(i + s, j, y + h + .15), f(i + s, j + sg * 2.5, y + .3), .07, c)
        p = [f(i - .28, j, y + h), f(i + .28, j, y + h), f(i + .28, j + sg * 2.6, y + .2), f(i - .28, j + sg * 2.6, y + .2)]; n = np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))[1]; quad('paint', *(p if n > 0 else p[::-1]), None, c)
    for k in np.linspace(-.7, .7, 5): bar('paint', f(-3.7, .9 + k, y + 1.3), f(-4.7, .9 + k, y), .04, '#c9a05a'); bar('paint', f(-3.7 - (k + .7) * .7, .2, y + 1.3 - (k + .7) * .93), f(-3.7 - (k + .7) * .7, 1.6, y + 1.3 - (k + .7) * .93), .04, '#c9a05a')
def rider(x, z, c): p = V3((x, z), YG(x, z)); cyl('paint', p[0], p[2], p[1], p[1] + .4, .09, n=6, col='#6a7077', cap=False); blob(p[0], p[1] + .62, p[2], .48, .24, .2, c); blob(p[0] + .38, p[1] + .9, p[2], .18, .2, .15, c)
def rocks_(C, n, r, R):
    for i in range(n): a = 2 * pi * i / n + R.uniform(-.2, .2); x, z = C[0] + cos(a) * r[0], C[1] + sin(a) * r[1]; stone_(X(x), YG(x, z) + .2, Z(z), R.uniform(.45, .95), R.uniform(.35, .75), R.uniform(.45, .9), R.choice(['#8f8a80', '#7f7b72', '#a09a8e', '#96908a']))
bench, pergola, vent, recycle, bikes, ib_, gym, table, slamp = keep(bench, 2.0), keep(pergola, 5.2), keep(vent, 4.2), keep(recycle, 5.4), keep(bikes, 4.0), None, keep(gym, 7), keep(table, 2.4), keep(slamp, .9)
def garden():
    R = random.Random(5)
    for g, d in ((unary_union([DRV, *PLZ]), 0), (WLK, 0)):  # 길·마당 가장자리 경계석(다른 길과 맞닿는 곳은 비운다)
        oth = unary_union([DRV, WLK, *PLZ, *[affinity.scale(Point(x, z).buffer(r, 20), 1.15, .95) for x, z, r in PLAY.values()]]).buffer(-.3); E_ = unary_union([LineString(q.exterior.coords) for q in geoms(g, 4)] + [LineString(i.coords) for q in geoms(g, 4) for i in q.interiors]).intersection(YARD.buffer(-.4)).difference(oth).difference(_bd.buffer(2.4)).difference(GR.buffer(12)); [curb(l) for l in getattr(E_, 'geoms', [E_]) if l.length > 1]
    walls_low()
    for g in ISL:                                          # 무늬 뜰의 화단 섬: 흰 돌 테두리와 꽃
        C = list(g.exterior.coords); c = g.centroid
        for a, b in zip(C, C[1:]): dist(a, b) > .1 and (lambda w: (w.face('pbl', 0, w.L, .05, Y(DA) - .1, Y(DA) + .5), w.top('conc', 0, w.L, -.25, .05, Y(DA) + .5)))(outw(a, b, g))
        for _ in range(14): x, z = R.uniform(*g.bounds[::2]), R.uniform(*g.bounds[1::2]); g.buffer(-.8).contains(Point(x, z)) and shrub(x, z, R.uniform(.5, .8), R.uniform(.6, .9), R.choice(['#c9607a', '#d98fa5', *GRN_, '#b84a5a']))
    # 놀이터 셋: 복합 놀이대, 그네, 흔들 말, 시소
    playset(270, 1284, .5); swing(262, 1293, .3); [rider(x, z, c) for x, z, c in ((277, 1291, '#f0c23a'), (280, 1287, '#3f9a8b'), (263, 1279, '#d8553c'))]; slide(224, 1370, .9); [rider(x, z, c) for x, z, c in ((229, 1375, '#3f7fc4'), (219, 1375, '#e0a52a'))]; slide(499, 1219, 1.2, '#3f9a5a', '#8f9699', '#e0a52a'); swing(503, 1227, 1.4)
    fence(along(LineString(list(CRT.buffer(1).exterior.coords)), 5), 'wire', 2.6, '#3f6a50', None, .07); f = Fr(265, 1257.5, radians(58)); y = YG(265, 1257.5); [box3('paint', f, i - .06, i + .06, -.06, .06, y, y + 1.2, '#dfe3e6', 'nsew') for i in (-2.6, 2.6)]; quad('wire', f(-2.6, 0, y + .3), f(2.6, 0, y + .3), f(2.6, 0, y + 1.15), f(-2.6, 0, y + 1.15), ((0, 1), (3, 1), (3, .6), (0, .6))); quad('wire', f(2.6, 0, y + .3), f(-2.6, 0, y + .3), f(-2.6, 0, y + 1.15), f(2.6, 0, y + 1.15), ((0, 1), (3, 1), (3, .6), (0, .6)))
    # 가운데 둥근 뜰: 바위 언덕, 긴 퍼걸러, 나무 데크, 조각
    rocks_((331, 1346), 16, (11, 9), R); rocks_((330, 1362), 14, (8, 5), R); pergola(347.5, 1340, 1.15, 7.5, 2.6); pergola(348.5, 1356, 1.9, 6.5, 2.6); pergola(336.5, 1333, -.35, 4.6, 3.6, '#7d6a55')
    for x, z, k in ((336, 1372, 0), (285, 1305, 1)):        # 흰 조각: 둥근 고리 / 포개진 조약돌
        p = V3((x, z), YG(x, z)); cyl('tile', p[0], p[2], p[1] - .1, p[1] + .45, 1.1, 1.0, 10); q = [(p[0] + .85 * cos(t), p[1] + 1.35 + .85 * sin(t), p[2]) for t in np.linspace(0, 2 * pi, 15)]
        if k == 0: [bar('paint', a, b, .28, '#eef0f2') for a, b in zip(q, q[1:])]
        else: [stone_(p[0] + o, p[1] + .45 + h_, p[2], r, r * .7, r * .9, '#f1f2f3') for o, h_, r in ((0, .6, .95), (.25, 1.55, .7), (-.1, 2.25, .48))]
    # 은빛 조약돌 조각(103동 앞 마당)
    p = V3((382, 1267.5), YG(382, 1267.5)); cyl('pbd', p[0], p[2], p[1] - .1, p[1] + .35, 1.5, 1.4, 12); [stone_(p[0] + .7 * cos(t) * k, p[1] + 1.1 + h_, p[2] + .7 * sin(t) * k, .6, .6, .6, '#d3d7dc') for h_, k, m in ((-.3, .85, 5), (.35, 1.1, 6), (.95, .75, 5)) for t in np.linspace(0, 2 * pi, m, endpoint=False)]
    # 서쪽 마당: 흰 지붕 정자, 105·106동 사이 / 탁자·의자
    pergola(217, 1455, .6, 6.4, 5.0, '#e9eaeb'); pergola(240, 1298, .55, 4.8, 2.6); pergola(208, 1381, -.6, 5.2, 2.6); pergola(313, 1414.5, .2, 4.6, 2.4); [table(*q) for q in ((228, 1464), (233, 1459), (231, 1297), (247, 1306), (239, 1354.5), (216, 1383), (334, 1390))]
    [bench(*q) for q in ((301, 1299.6, .1), (256, 1295, 1.0), (352, 1327, .9), (204, 1342, 1.4), (326, 1389, .1), (304, 1399.5, 0), (229.5, 1356, .5), (246, 1361.5, -.6), (369, 1350, 1.5), (341, 1368, .5), (357, 1381, .8), (440, 1211, 1.3), (486, 1222, 1.2), (398, 1268, 0), (281, 1295, 1), (262, 1459, .2), (420, 1292, .3), (430, 1352, 1.1), (350, 1432, .5), (345, 1421.5, .1))]
    gym(212, 1318, 1.2); gym(329, 1462, 1.45)
    # 가로등·차단봉·표지·거울·차단기
    for L, o, st, b0 in ((IN1, 5.4, 20, 14), (IN2, -4.9, 20, 12), (IN3, 4.4, 20, 8), (IN4, 4.5, 18, 8), (IN5, -4.2, 20, 10), (IN6, 4.4, 18, 8), (PRM, 2.8, 26, 10), (GR, -11.6, 24, 78)):
        for d in np.arange(b0, L.length - 2, st):
            a, b = L.interpolate(d), L.interpolate(d + 1); u = (b.x - a.x, b.y - a.y); q = (a.x - u[1] * o, a.y + u[0] * o)
            if not _solid.contains(Point(q)) and not HARD.contains(Point(q)) and SITE.contains(Point(q)): slamp(*q, atan2(-u[0] * (1 if o > 0 else -1), -u[1] * (1 if o > 0 else -1)) if 0 else -atan2(a.y - q[1], a.x - q[0]))
    [stopsign(*q) for q in ((392, 1262, .6), (401, 1263, .2), (361, 1318, 1), (353, 1329, .7), (431, 1196, 2.2), (428, 1202, 2.2), (310, 1400, .4), (242, 1452, 0), (250, 1303, 1.1), (216, 1340, .3))]; [bollard(x, z) for x, z in ((420, 1288), (262, 1487), (254, 1487), (228, 1440), (234, 1440), (374, 1268), (372, 1272))]
    mirror(388, 1266, -2.2); ybar(405.5, 1258.5, pi * 1.4); a = Fr(411, 1246, .4); y = YG(411, 1246); bar('paint', a(0, 0, y), a(0, 0, y + 2.4), .07, '#4a5058'); n = 12; [tri('stopc', a(s * .03, 0, y + 2.3), a(s * .03, s * .32 * cos(t), y + 2.3 + .32 * sin(t)), a(s * .03, s * .32 * cos(t + 2 * pi / n), y + 2.3 + .32 * sin(t + 2 * pi / n)), ((.5, .5), (.5 - .5 * cos(t), .5 - .5 * sin(t)), (.5 - .5 * cos(t + 2 * pi / n), .5 - .5 * sin(t + 2 * pi / n)))) for s in (1, -1) for t in np.linspace(0, 2 * pi, n, endpoint=False)]
    # 정문 안 왼쪽: 흰 비스듬한 벽과 안내판(거리뷰), 앞쪽 영산홍
    wedge(430.5, 1186, 438, 1195.5, YG(434, 1191)); [bush(429.3 + i * 1.3, 1187.5 + i * 1.65, .55, R.choice(RED)) for i in range(7)]; ib(426.5, 1183.5, 2.45); ib(372, 1262.5, .6); ib(352, 1320, 2.1); ib(238, 1448, .3)
    # 지하주차장 환기구·승강기 출입구, 분리수거장, 자전거 거치대
    [vent(*q) for q in ((378, 1288.5, .9), (262, 1322, -.57), (276, 1408, 1.1), (244, 1476, .2), (296, 1338, 1.05), (322, 1436, .7), (444, 1232, 1.1))]; [recycle(*q) for q in ((207, 1330, 1.35), (312, 1297.5, -.1), (246, 1463.5, 0), (372, 1338, -1.5), (262, 1385.5, -.6), (430, 1228, 1.4))]; [bikes(*q) for q in ((258, 1317.5, -.55), (300, 1326, 1.05), (338, 1311, -.1), (376, 1355.5, 0), (354, 1395.5, .15), (224, 1386.5, -.6), (244, 1409, .1), (300, 1456, .5), (232, 1471.5, .1), (442, 1196, .6))]
    for x, z, a in ((352, 1311.5, .1), (286, 1383, -.6), (252, 1463, 0)):      # 유리 승강기 홀
        f = Fr(x, z, a); y = YG(x, z); box3('tile', f, -2.2, 2.2, -1.6, 1.6, y - .2, y + .25, None, 'nsewt'); box3('cwblk', f, -2, 2, -1.4, 1.4, y + .2, y + 2.9, None, 'nsew'); box3('paint', f, -2.5, 2.5, -1.9, 1.9, y + 2.9, y + 3.1, '#5a6068', 'nsewtb'); box3('pbd', f, -2.05, -.9, -1.45, 1.45, y + .2, y + 3.5, None, 'nsewt')
    # 106·107동 사이 계단길
    a, b = (249, 1496), (234, 1514); L = LineString([a, b]); h0, h1 = YG(*a), YG(*b); n = max(3, round(abs(h0 - h1) / .16)); f = Fr(a[0], a[1], -atan2(b[1] - a[1], b[0] - a[0])); LL = L.length / S; [box3('conc', f, LL * i / 30, LL * (i + 1) / 30, -1.5, 1.5, (h0 + (h1 - h0) * (i + .5) / 30) - .5, max(h0 + (h1 - h0) * (i + .5) / 30, YG(a[0] + (b[0] - a[0]) * (i + .5) / 30, a[1] + (b[1] - a[1]) * (i + .5) / 30)) + .06, '#c9c8c4', 'nsewt') for i in range(30)]; [bar('paint', f(0, s, h0 + .95), f(LL, s, h1 + .95), .06, '#9aa0a6') for s in (-1.45, 1.45)]
    # 정문길 차선: 노란 중앙선, 흰 가장자리
    for t0 in np.arange(GD + 16, GR.length - 3, 4):
        for o, w_, c, k in ((0, .12, '#e9bd2c', .6), (6.5, .1, '#eeeeea', 1), (-6.5, .1, '#eeeeea', 1)):
            A, B = GR.interpolate(t0), GR.interpolate(t0 + 4 * k); u = (B.x - A.x, B.y - A.y); l = hypot(*u); n_ = (-u[1] / l, u[0] / l); q = [(p.x + n_[0] * (o + s * w_), p.y + n_[1] * (o + s * w_)) for p, s in ((A, -1), (A, 1), (B, 1), (B, -1))]; v = [V3(p, YG(*p) + .04) for p in q]; nn = np.cross(np.subtract(v[1], v[0]), np.subtract(v[2], v[0]))[1]; quad('paint', *(v if nn > 0 else v[::-1]), None, c)
def ib(x, z, a):
    KEEP.append((x, z, 2.4))
    return ib0(x, z, a)
def ib0(x, z, a):                                          # 안내판 한 쌍(지도·방향)
    f = Fr(x, z, a); y = YG(x, z)
    for b0, h, m in ((-1.15, 2.45, 'bmap'), (.05, 2.3, 'bdir')):
        box3('paint', f, -.1, .1, b0, b0 + 1.05, y - .2, y + h, '#4a5066', 'nsewt')
        for s in (1, -1): v = [f(.11 * s, b0 + 1.05 if s > 0 else b0, y + .05), f(.11 * s, b0 if s > 0 else b0 + 1.05, y + .05), f(.11 * s, b0 if s > 0 else b0 + 1.05, y + h - .03), f(.11 * s, b0 + 1.05 if s > 0 else b0, y + h - .03)]; quad(m, *v, ((0, 1), (1, 1), (1, 0), (0, 0)))
T = []
AV = unary_union([g.buffer(4.2) for g in [*AF.values(), *PUB.values(), *NB.values()]] + [r[1].buffer(1.5) for r in REG if r[0] in ('drive', 'walk', 'play', 'court', 'pond', 'plaza', 'gate', 'gatew', 'gpad', 'ramp', 'sr', 'srw', 'nr', 'nrw', 'shopw', 'lot', 'pumpy', 'oval', 'ovalp', 'ovw', 'trail', 'deck', 'dirt', 'top', 'view', 'ebpad', 'play3', 'nbw', 'pubw', 'wdk', 'sand')]); shapely.prepare(AV)
def plant(poly, n, kinds, gap, s=(.8, 1.1), fn=None):
    gap = max(gap, 14) if fn is None else gap             # 나무 규칙: 나무끼리 실제 약 9m
    b = poly.bounds; k = 0; poly = poly.intersection(SITE.buffer(-2.5)).difference(AV); shapely.prepare(poly)
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s)) if fn is None else fn(p)
def green():
    beds(); T.extend((x, z) for x, z, r in KEEP if r > 2)
    edge_ = POD.buffer(-1.6).difference(POD.buffer(-6)); plant(edge_, 46, ['pine', 'maple', 'round', 'pine'], 8, (.55, .8)); plant(POD.buffer(-5), 60, ['round', 'pine', 'round', 'ginkgo', 'maple'], 10, (.6, .9)); plant(EST.buffer(-2), 42, ['pine', 'round', 'round', 'maple'], 10, (.6, .95)); plant(NCT.buffer(-2), 26, ['pine', 'pine', 'round', 'maple'], 9, (.7, 1.0)); plant(unary_union([r[1] for r in REG if r[0] in ('wood', 'nrg')]).buffer(-1.5), 64, ['round', 'pine', 'round', 'ginkgo'], 11, (.8, 1.15)); plant(SPL.buffer(-1), 4, ['pine'], 8, (.7, .9))
    for x, z in ((197, 1252), (189, 1270), (183, 1286), (177, 1302), (171, 1318), (165.5, 1334), (160, 1350)): tree(x - 3.2, z + 2, 'round', .72)

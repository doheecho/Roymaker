# 파크자이 build.py에서 가져온 그리기 함수(문주·주차장 입구·간판·난간·나무). build.py가 exec로 읽는다
_sign0 = sign; SQ = []
def sign(k, p0, p1, y0, y1, off=.05):                   # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1])])
def signa(k, p, r, y, h=None, off=.08, w=None):         # p→r(raw, 바깥에서 왼→오른) 가운데에 간판 비율대로
    a, b = np.array((X(p[0]), Z(p[1]))), np.array((X(r[0]), Z(r[1]))); L = np.linalg.norm(b - a); c = (a + b) / 2; u = (b - a) / L; v = btex.b.SIGNS[k]; h = h or 1; w = min(w or h * v[0] / v[1], L * .94); h = w * v[1] / v[0]; sign(k, tuple(c - u * w / 2), tuple(c + u * w / 2), y, y + h, off)
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
def rims():
    ex = LineString(SITE.buffer(-.6).exterior.coords); P = np.array(along(ex, 4)); h = ys(P); E_ = LineString(SITE.exterior.coords); q = [E_.interpolate(E_.project(Point(p))) for p in P]; o = np.array([(2 * c.x - p[0], 2 * c.y - p[1]) for c, p in zip(q, P)]); oh = outer(*(P + (o - P) * 1.6).T) + .45
    skip = np.array([SKIP.contains(Point(p)) for p in P]); low = (h - oh > 1.2) & ~skip; hi = (oh - h > 1.6) & ~skip; i = 0
    while i < len(P) - 1:
        for flag, up in ((low, 0), (hi, 1)):
            if flag[i] and flag[i + 1]:
                j = i
                while j < len(P) - 1 and flag[j + 1]: j += 1
                m = P[i:j + 1]; east = False; fence([tuple(p) for p in m], 'signglass' if east else 'bfence', 1.7 if east else 1.2, None, oh[i:j + 1] if up else h[i:j + 1]); i = j; break
        i += 1
def rail(q, h, gaps=(), m='bfence', hh=1.15):            # 단 끝 난간(px 꺾은선). gaps: 비우는 자리(px 중심, raw 반지름)
    P = along(LineString(D_(*q)), 3.6); gp = [(D(*g[:2]), g[2]) for g in gaps]; run = []
    for p in P + [None]:
        if p is None or any(dist(p, c) < r for c, r in gp) or not SITE.contains(Point(p)):
            if len(run) > 1: fence(run, m, hh, None, [h] * len(run))
            run = []
        else: run.append(p)
def bx(m, p, r, d, y0, y1, col=None, faces='nsewtb'):   # p→r(raw) 앞면, 안쪽으로 d(raw)만큼 두꺼운 상자
    a, b = np.array(p, float), np.array(r, float); f = Fr(*a, -atan2(b[1] - a[1], b[0] - a[0])); box3(m, f, 0, dist(a, b) / S, -d / S, 0, y0, y1, col, faces)
def portal(a, b, y0, top, h=2.9, lab=None, ext=2.0):     # a→b: 바깥에서 보아 왼→오른(raw). 어두운 굴, 갈비 들보, 높이 제한 막대
    a, b = np.array(a, float), np.array(b, float); u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])); y = Y(y0); t = Y(top)
    bx('paint', a - n * 2.6, b - n * 2.6, .5, y - .1, y + h, '#121314'); [bx('paint', p - n * .2, p - n * .2 + u * .4, 2.4, y - .1, y + h, '#26282a') for p in (a, b - u * .4)]
    bx('gdark', a - u * ext, b + u * ext, 3.2, y + h, y + h + 1.5); bx('ptile', a - u * ext, b + u * ext, 3.0, y + h + 1.5, t + .1); bx('louver', a + u * 1, b - u * 1, .3, y + h + 1.7, min(y + h + 3.0, t - .4)); bx('paint', a - u * ext + n * .5, b + u * ext + n * .5, 4, t + .1, t + .25, '#8c8a86')
    for p in (a - u * ext, b): bx('gdark', p, p + u * ext, 3, y - .4, y + h)
    q = [a + n * .5, b + n * .5]; _sign0('inout', *[(X(p[0]), Z(p[1])) for p in q], y + h + .35, y + h + 1.15, .1); _sign0('height', *[(X(p[0]), Z(p[1])) for p in (a + u * 3 + n * 1.5, b - u * 3 + n * 1.5)], y + h - .75, y + h - .45, .1)
def gatebar(p, u, y, w):                                 # 차단기
    p = np.array(p, float); y = Y(y); cyl('paint', X(p[0]), Z(p[1]), y, y + 1.25, .22, n=8, col='#e7e7e2'); cyl('paint', X(p[0]), Z(p[1]), y, y + .3, .34, n=8, col='#e2b21e'); q = p + np.array(u) * w; bar('paint', V3(p, y + 1.05), V3(q, y + 1.05), .1, '#f0efe9'); [bar('paint', V3(p + np.array(u) * w * k, y + 1.05), V3(p + np.array(u) * w * (k + .1), y + 1.05), .112, '#d2392c') for k in (.2, .5, .8)]
def bay(a, b, y0, y1, tex, off=.1):                      # a→b 바깥에서 왼→오른
    a, b = np.array(a), np.array(b); u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])) * off * S; w = dist(a, b) / S; quad(tex, V3(a + n, y0), V3(b + n, y0), V3(b + n, y1), V3(a + n, y1), ((0, 1), (max(1, round(w / 4)), 1), (max(1, round(w / 4)), 0), (0, 0)) if tex.startswith('shop') else None)
def parasol(p, col='#2f6fc0'):
    y = Y(float(gha(*p)[0])); x, z = X(p[0]), Z(p[1]); cyl('paint', x, z, y, y + 2.5, .05, n=5, col='#d8d8d4', cap=False); cyl('paint', x, z, y + 2.1, y + 2.7, 1.5, .05, 10, col, False); P = [(x + cos(i * pi / 5) * 1.5, y + 2.1, z - sin(i * pi / 5) * 1.5) for i in range(10)]; [tri('paint', P[(i + 1) % 10], P[i], (x, y + 2.35, z), ((0, 0),) * 3, '#e9eef4') for i in range(10)]; cyl('paint', x, z, y + .68, y + .74, .5, n=10, col='#eceae4')
    for a in (.4, 2.5, 4.6): cyl('paint', x + cos(a), z + sin(a), y, y + .42, .22, n=6, col='#3f74b8')
def srail(a, b, w, h0, h1, m='bfence'):                  # 계단 손잡이
    a, b = np.array(D(*a)), np.array(D(*b)); u = (b - a) / dist(a, b); v = np.array((-u[1], u[0])); k = max(2, round(dist(a, b) / 3))
    for s in (-1, 1): P = [tuple(a + (b - a) * i / k + v * s * w / 2) for i in range(k + 1)]; fence(P, m, 1.0, None, [h0 + (h1 - h0) * i / k for i in range(k + 1)])
def pavil(px, py, h=None):                               # 정자
    c = D(px, py); f = Fr(*c); y = YG(*c); [cyl('paint', *f(a, b, 0)[::2], y, y + 2.6, .11, n=6, col='#5a4436', cap=False) for a in (-1.8, 1.8) for b in (-1.8, 1.8)]; T_ = f(0, 0, y + 3.7); Q = [f(a, b, y + 2.55) for a, b in ((-2.6, 2.6), (2.6, 2.6), (2.6, -2.6), (-2.6, -2.6))]
    for i in range(4): tri('paint', Q[i], Q[(i + 1) % 4], T_, ((0, 0),) * 3, '#6a4c3b'); tri('paint', Q[(i + 1) % 4], Q[i], T_, ((0, 0),) * 3, '#54392c')
    box3('wood', f, -1.3, 1.3, -.4, .4, y + .35, y + .45, None, 'nsewtb')
T = []
def plant(poly, n, kinds, gap, s=(.8, 1.1)):
    b = poly.bounds; k = 0; poly = poly.difference(av); shapely.prepare(poly)
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))

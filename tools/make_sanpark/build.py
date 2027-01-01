# 무학봉(mh)·대현산(dh)·금호산(gh) — SITEK=mh python3 build.py 출력폴더 → mh.glb / dh.glb·gym·park·book .glb / gh.glb·mak.glb
import sys, os
HERE0 = os.path.dirname(os.path.abspath(__file__)); rd_ = lambda p: open(os.path.join(HERE0, p), encoding='utf8').read(); sys.path.append(os.path.join(HERE0, '../make_xi'))
_hd, _pr = rd_('../make_haengdang/build.py'), rd_('../make_prugio/build.py')
_hd = _hd[:_hd.index("exec(open(os.path.join(HERE, 'landmarks.py')")].replace("exec(_g); exec(", "_g = _g.replace(\"'conc' if ea[i] - ha[i] > 1.2\", \"'rwall' if ea[i] - ha[i] > 1.2\").replace(\"else 'conc', lo[0]\", \"else 'rwall', lo[0]\").replace('cells(g, 9)', 'cells(g, 7)').replace('if d < .04: continue', 'if d < .04 or (out[i] and PORT(mid[i])): continue'); exec(_g); exec(", 1); exec(_hd); import ground as GR, layout as LY
PORT = lambda p: LY.PLINE is not None and LY.PLINE.distance(Point(p)) < 2.5      # 굴 입구 선에는 벽을 세우지 않는다
MISS = set(); _qd = quad
def quad(m, *a, **k): m in TX or m == 'paint' or MISS.add(m); return _qd(m, *a, **k)
_q = random.Random(11); YG = lambda x, y: Y(gh(x, y)); NOT = unary_union([r[1] for r in REG if r[0] in ('pad', 'path')]); shapely.prepare(NOT)
R1 = r1_
# ── 가벼운 나무(숲용) ──
_ph = (1 + 5 ** .5) / 2; _iv = np.array([(-1, _ph, 0), (1, _ph, 0), (-1, -_ph, 0), (1, -_ph, 0), (0, -1, _ph), (0, 1, _ph), (0, -1, -_ph), (0, 1, -_ph), (_ph, 0, -1), (_ph, 0, 1), (-_ph, 0, -1), (-_ph, 0, 1)], float) / sqrt(1 + _ph ** 2); _it = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def lblob(x, y, z, rx, ry, col):
    c = np.array(lin(col)); s = G.setdefault('leaf', ([], [], [], [], [])); o = len(s[0]); a = _q.uniform(0, 6.28); ou = _q.random()
    for v in _iv: p = (v[0] * cos(a) - v[2] * sin(a), v[1], v[0] * sin(a) + v[2] * cos(a)); j = _q.uniform(.85, 1.15); s[0].append((x + p[0] * rx * j, y + p[1] * ry * j, z + p[2] * rx * j)); s[1].append(p); s[2].append((atan2(p[2], p[0]) * rx / 4 + ou, p[1] * ry / 2 + ou)); s[3].append(tuple(c * (.62 + .5 * (p[1] * .5 + .5))))
    for t in _it: s[4].extend(o + i for i in t)
def ltree(px, py, s, k):
    x, z, y = X(px), Z(py), YG(px, py); h = 8.5 * s; cyl('paint', x, z, y - .3, y + h * .55, .2 * s, .12 * s, 4, '#5f5043', False)
    if k == 'pine': [lblob(x, y + h * (.55 + i * .2), z, (2.3 - i * .7) * s, 1.3 * s, _q.choice(['#3f6a3a', '#4a7442', '#386034'])) for i in (0, 1)]
    else: c = _q.choice(['#6d9a43', '#5f8b3e', '#7ea64a', '#587f38', '#86a84e'] if _q.random() < .93 else ['#b5743a', '#a04a3a', '#c9a13e']); lblob(x, y + h * .68, z, 2.9 * s, 2.5 * s, c); lblob(x + _q.uniform(-1.3, 1.3) * s, y + h * .5, z + _q.uniform(-1.3, 1.3) * s, 2.0 * s, 1.6 * s, c)
def forest(g, n, gap, keep=2.6):
    g = g.buffer(-3.4).difference(NOT.buffer(keep)).difference(unary_union([d['g'].buffer(5.5) for d in PD])).difference(unary_union([b_['g'].buffer(4) for b_ in BLD] or [Polygon()])); b = g.bounds; P = []; GRD = {}
    for _ in range(n * 40):
        p = (_q.uniform(b[0], b[2]), _q.uniform(b[1], b[3])); k = (int(p[0] // gap), int(p[1] // gap))
        if len(P) >= n: break
        if any(dist(p, q) < gap for a in (-1, 0, 1) for c in (-1, 0, 1) for q in GRD.get((k[0] + a, k[1] + c), ())) or not g.contains(Point(p)): continue
        P.append(p); GRD.setdefault(k, []).append(p); ltree(*p, _q.uniform(.85, 1.35), 'pine' if _q.random() < .22 else 'r')
    print('나무', len(P))
# ── 시설 ──
def pavilion(c, r, sg=None, n=8, ang=0):                # 정자: 나무 기둥·기와 지붕·둘레 마루
    x, z, y = X(c[0]), Z(c[1]), YG(*c); cyl('gran1', x, z, y - .6, y + .45, r + .5, n=n); A = [ang + 2 * pi * (i + .5) / n for i in range(n)]; p = lambda a, q, h: (x + q * cos(a), h, z + q * sin(a)); yy = y + .45
    for a, b_ in zip(A, A[1:] + [A[0] + 2 * pi]):
        cyl('paint', p(a, r, 0)[0], p(a, r, 0)[2], yy, yy + 2.9, .16, n=8, col='#8a3a2a'); bar('paint', p(a, r, yy + 2.75), p(b_, r, yy + 2.75), .22, '#3f7a5a'); t = TX['giwa'][1]; w = 2 * (r + 1.5) * sin(pi / n)
        q = [p(b_, r + 1.5, yy + 2.7), p(a, r + 1.5, yy + 2.7), p((a + b_) / 2, .15, yy + 5.0)]; tri('giwa', *q, ((0, r / t[1]), (w / t[0], r / t[1]), (w / 2 / t[0], 0))); tri('paint', q[1], q[0], q[2], ((0, 0),) * 3, '#a8583a')
        if int(round((a - ang) / (2 * pi / n) - .5)) % n != 2: bar('paint', p(a, r - .1, yy + .9), p(b_, r - .1, yy + .9), .08, '#8a3a2a'); bar('paint', p(a, r - .1, yy + .45), p(b_, r - .1, yy + .45), .3, '#a8703a')
    cyl('paint', x, z, yy + 4.8, yy + 5.5, .25, .1, 8, '#4a4a4c')
    if sg: a = ang + 2 * pi * 2 / n + 2 * pi / n; w = Wall((c[0] + r * S * cos(a + .35), c[1] + r * S * sin(a + .35)), (c[0] + r * S * cos(a - .35), c[1] + r * S * sin(a - .35))); w.sg(sg, w.L / 2 - .8, w.L / 2 + .8, .15, yy + 2.25, yy + 2.75)
def board(c, k, to, w_=2.4, h=.75, legs=True):          # 나무 안내판
    c, d = np.array(c), np.array(to) - c; d = d / np.hypot(*d); e = np.array((-d[1], d[0])) * w_ / 2 * S; w = fw(tuple(c - e), tuple(c + e), to); g = YG(*c); y = g + (1.0 if h < 1 else .7); [w.box('wood', s - .07, s + .07, -.1, .02, g - .3, y + h + .15, None, 'frltk') for s in (.1, w.L - .1)]; w.box('wood', 0, w.L, -.08, 0, y - .05, y + h + .05, None, 'frltbk'); w.sg(k, .05, w.L - .05, .03, y, y + h)
def fw(p, q, to): w = Wall(p, q); c = w.P(w.L / 2, 0, 0); return w if (np.array((X(to[0]) - c[0], Z(to[1]) - c[2])) @ w.n) > 0 else Wall(q, p)
def stone(c, k, hk, to):                                # 봉우리 표지석
    g = YG(*c); d = np.array(to) - c; f = Fr(*c, atan2(-d[1], d[0]) - pi / 2 + pi); x, z = X(c[0]), Z(c[1]); box3('gran1', f, -1.0, 1.0, -.6, .6, g - .2, g + .35); cyl('gran1', x, z, g + .35, g + 2.3, .62, .45, 7); e = np.array((-d[1], d[0])) / np.hypot(*d); n = d / np.hypot(*d); a, b_ = [tuple(np.array(c) + n * .66 * S + e * s * S) for s in (-.6, .6)]; w = fw(a, b_, to); w.box('gran1', .05, w.L - .05, -.5, 0, g + .35, g + 2.35, None, 'frltk'); w.sg(k, .2, w.L - .2, .03, g + .85, g + 2.25); w.sg(hk, .1, w.L - .1, .03, g + .45, g + .75)
def gymset(c, a=0):                                     # 야외 운동기구
    f = Fr(*c, a); g = YG(*c)
    for i, col in enumerate(('#2f8f7c', '#e8a02c', '#2f6fb0')):
        b_ = (i - 1) * 2.6; cyl('paint', f(0, b_, 0)[0], f(0, b_, 0)[2], g, g + 1.9, .07, n=6, col='#9aa2a6'); bar('paint', f(-.6, b_, g + 1.5), f(.6, b_, g + 1.5), .07, col); bar('paint', f(-.5, b_, g + .4), f(.5, b_, g + .4), .09, col); box3('paint', f, -.62, -.3, b_ - .15, b_ + .15, g + .3, g + .38, col, 'nsewt'); box3('paint', f, .3, .62, b_ - .15, b_ + .15, g + .3, g + .38, col, 'nsewt')
    for a_ in (-3.6, -2.4): cyl('paint', f(a_, 2.4, 0)[0], f(a_, 2.4, 0)[2], g, g + 2.3, .06, n=6, col='#9aa2a6')
    bar('paint', f(-3.6, 2.4, g + 2.25), f(-2.4, 2.4, g + 2.25), .06, '#9aa2a6')
def pergola(c, a=0, L=5):
    f = Fr(*c, a); g = YG(*c); [box3('wood', f, x_ - .1, x_ + .1, b_ - .1, b_ + .1, g - .3, g + 2.5, None, 'nsew') for x_ in (-L / 2, L / 2) for b_ in (-1.4, 1.4)]; [box3('wood', f, -L / 2 - .5, L / 2 + .5, b_ - .07, b_ + .07, g + 2.45, g + 2.65, None, 'nsewtb') for b_ in (-1.4, 1.4)]; [box3('wood', f, x_ - .05, x_ + .05, -2, 2, g + 2.65, g + 2.78, None, 'nsewtb') for x_ in np.linspace(-L / 2 - .3, L / 2 + .3, 11)]; [box3('wood', f, -L / 2 + .5, L / 2 - .5, b_ - .22, b_ + .22, g + .42, g + .5, None, 'nsewtb') for b_ in (-1.1, 1.1)]; [box3('wood', f, x_ - .05, x_ + .05, b_ - .2, b_ + .2, g, g + .42, None, 'nsew') for x_ in (-L / 2 + .8, L / 2 - .8) for b_ in (-1.1, 1.1)]
def along_path(p):                                      # 비탈길 통나무 계단과 난간
    d = np.arange(1.5, p['L'] - 1, 1.5); sl = np.gradient(p['f'](d), d)
    for s, k in zip(d, sl):
        if abs(k) < .2 or p['m'] == 'asphalt': continue
        c = p['l'].interpolate(s); e = p['l'].interpolate(s + .5); a = -atan2(e.y - c.y, e.x - c.x)
        if SITE.contains(c): y = YG(c.x, c.y); box3('wood', Fr(c.x, c.y, a), -.1, .1, -p['w'] / 2 / S, p['w'] / 2 / S, y - .15, y + .07, None, 'ewt')
    run = []
    for s in np.arange(2, p['L'] - 2, 3.2):
        i = min(len(sl) - 1, int(np.searchsorted(d, s))); c, e = [np.array(p['l'].interpolate(v).coords[0]) for v in (s, s + .5)]; n = np.array((-(e - c)[1], (e - c)[0])); n = n / np.hypot(*n); q = c + n * (p['w'] / 2 + .5)
        ok = abs(sl[i]) > .24 and p['m'] != 'asphalt' and SITE.buffer(-1).contains(Point(q)) and NOT.buffer(-.2).distance(Point(q)) > .1
        if ok: run.append(tuple(q))
        if (not ok or s > p['L'] - 5.3) and len(run) > 1:
            V = [(X(q[0]), YG(*q), Z(q[1])) for q in run]; [bar('paint', (v[0], v[1] - .2, v[2]), (v[0], v[1] + 1.0, v[2]), .1, '#7a5a3a') for v in V]; [bar('paint', (a_[0], a_[1] + t, a_[2]), (b_[0], b_[1] + t, b_[2]), .05, '#b9a078') for a_, b_ in zip(V, V[1:]) for t in (.95, .55)]
        if not ok: run = []
def lines(P, w, y, col='#f1f3f1', close=False):
    P = list(P) + ([P[0]] if close else [])
    for a, b_ in zip(P, P[1:]): f = Fr((a[0] + b_[0]) / 2, (a[1] + b_[1]) / 2, -atan2(b_[1] - a[1], b_[0] - a[0])); l = dist(a, b_) / S / 2 + w / 2; quad('paint', f(-l, w / 2, y), f(l, w / 2, y), f(l, -w / 2, y), f(-l, -w / 2, y), None, col)
PDH = {d['n']: d for d in PD}; cen = lambda n: (PDH[n]['g'].centroid.x, PDH[n]['g'].centroid.y); off = lambda n, a, r: (cen(n)[0] + r * S * cos(a), cen(n)[1] + r * S * sin(a)); CEN = {}
PART[0] = '공원'; ground(); [along_path(p) for p in PT]; exec(rd_(f'build_{SITEK}.py')); print('무늬 없는 재질', sorted(MISS))
json.dump(CEN, open(os.path.join(HERE, f'centers_{SITEK}.json'), 'w'))

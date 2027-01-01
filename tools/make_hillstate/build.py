# 힐스테이트 서울숲리버 단지 땅·상가 벽·문주(danji), 아파트 15개 동(apt), 둘레 건물·공공시설(near), 금호로 서쪽 주택(west), 응봉산(hill), 간판(signs) — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import btex, layout
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(btex.MASKS); OUTD = os.path.abspath(sys.argv[1]); os.makedirs(OUTD, exist_ok=True)
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _ts = open(os.path.join(HERE, '../make_tenshill/build.py'), encoding='utf8').read()
import layout; F2 = layout.F
_sign0 = sign; SQ = []; PART = ['힐스테이트']
def sign(k, p0, p1, y0, y1, off=.05):                     # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1]), PART[0]])
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
_pw, _ew, _ow = POD.exterior.buffer(3), EST.exterior.buffer(3), OV.buffer(6); _nE = unary_union([EST, NCT]).buffer(4)
def wm(p): q = Point(p); return 'nstone' if (_ew.contains(q) and p[0] > 262) or (p[0] > 400 and p[0] < 530) else 'gwall' if _pw.contains(q) else 'pstone' if _ow.contains(q) or p[1] > 1480 else 'gwall' if p[0] < 420 else 'nstone'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace('def ground():', 'def ground(REG, FS, FL):').replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('base', 'ebpad', 'oval', 'ovalg', 'ovalp', 'pond', 'view'); f = f or base_h").replace('cells(g, 5)', 'cells(g, FL if n in ("hill", "rock") else FS)')
_g = _g.replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)")
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_ts[_ts.index('class Wall:'):_ts.index('def recess(')])
def lab(w, k, c, y0, h, o=.06, wd=None):                  # 벽 위 간판: 가운데 c, 아래 y0, 높이 h
    v = btex.b.SIGNS[k]; b = h * v[0] / v[1] if wd is None else wd; h = b * v[1] / v[0]; p, q = w.P(c - b / 2, o, 0), w.P(c + b / 2, o, 0); sign(k, (p[0], p[2]), (q[0], q[2]), y0, y0 + h, 0)
def facing(a, b, toward): w = Wall(a, b); t = np.array((X(toward[0]), Z(toward[1]))) - w.a; return w if w.n @ t > 0 else Wall(b, a)
def outw(a, b, g): w = Wall(a, b); m = w.P(w.L / 2, .4, 0); return w if not g.contains(Point(m[0] * S + OX, m[2] * S + OZ)) else Wall(b, a)
def top(m, g, y, col=None, cell=0):
    t = TX.get(m, (0, (1, 1)))[1]
    for q_ in geoms(g, .01):
        V, T = earcut(q_)
        for a, b, c in T:
            if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
            Q = [(X(V[i][0]), y, Z(V[i][1])) for i in (a, b, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q], col)
def walls(m, g, y0, y1, col=None, uvh=None):              # 다각형 둘레 벽
    for q_ in geoms(g, .01):
        C = list(q_.exterior.coords); run = 0
        for a, b in zip(C, C[1:]):
            if dist(a, b) < .05: continue
            w = outw(a, b, q_); w.face(m, 0, w.L, 0, y0, y1, None, col)
def parapet(g, y, h=1.1, m='gwall', th=.25, rail=None):
    inn = g.buffer(-th * S, join_style=2); walls(m, g, y, y + h); top(m, g.difference(inn), y + h)
    for q_ in geoms(inn, .01):
        C = list(q_.exterior.coords)
        for a, b in zip(C, C[1:]):
            if dist(a, b) > .05: w = outw(a, b, q_); w.back(m, 0, w.L, 0, y, y + h)
    if rail: [fence(along(LineString(q_.exterior.coords), 6), rail, .9, None, [(y + h) * S] * 999) for q_ in geoms(g.buffer(-.3), 1)]
def bench(x, z, a=0): f = Fr(x, z, a); y = YG(x, z); box3('wood', f, -.9, .9, -.22, .22, y + .4, y + .47, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .2, y, y + .4, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def ilamp(x, z, h=4): p = V3((x, z), YG(x, z)); cyl('paint', p[0], p[2], p[1] - .1, p[1] + h, .07, .05, 6, '#33373a', False); cyl('paint', p[0], p[2], p[1] + h, p[1] + h + .12, .42, .3, 8, '#4a4e51'); blob(p[0], p[1] + h - .08, p[2], .26, .1, .26, '#f6f2e2')
# ════════ 아파트 ════════
F = 2.85
def compose(L, kind):                                     # 벽 길이(m) → [(무늬, 아래층 무늬, 폭, 튀어나온 정도)] — 로드뷰 사진대로
    A_, B_, C_, CG, LV, N_ = ('hsA', 'hsAb'), ('hsB', 'hsBb'), ('hsC', 'hsCb'), ('hsCg', 'hsCb'), ('hsL', 'hsCb'), ('hsN', 'hsNp'); W_, G_, T_2, K_ = ('hsW', 'hsS'), ('hsG', 'hsS'), ('hsT', 'hsS'), ('hsK', 'hsKb'); m = lambda q, w, o=0: (*q, w, o)
    if kind == 'front':
        if L > 30: r = L - 3.8 - 24; return [m(N_, 1.9, .35), m(A_, 6, .55), m(B_, r / 4), m(B_, r / 4), m(A_, 6, .55), m(A_, 6, .55), m(B_, r / 4), m(B_, r / 4), m(A_, 6, .55), m(N_, 1.9, .35)]
        r = L - 3.8; a = min(6, r * .36); b = r - 2 * a; n = max(1, round(b / 3.5)); return [m(N_, 1.9, .35), m(A_, a, .55), *[m(B_, b / n)] * n, m(A_, a, .55), m(N_, 1.9, .35)]
    if kind == 'rear':
        if L > 26: u = (L - 7.2) / 8; return [m(C_, u, .25), m(CG, u), m(K_, 3.6, 1.0), m(C_, u, .25), m(CG, u), m(LV, u, .25), m(C_, u, .25), m(CG, u), m(K_, 3.6, 1.0), m(LV, u, .25)][:10] + [m(C_, u, .25)]
        u = (L - 3.6) / max(2, round((L - 3.6) / 3.1)); n = round((L - 3.6) / u); P = [m(q, u, .25 * (q != CG)) for q in ([C_, CG, LV, C_, CG, LV] * 2)[:n]]; return P[:n // 2] + [m(K_, 3.6, 1.0)] + P[n // 2:]
    if kind == 'tk': a = (L - 3.6) * .42; return [m(T_2, a), m(K_, 3.6, .9), m(('hsCt', 'hsCb'), 3.0), m(T_2, L - 3.6 - a - 3.0)] if L > 12 else [m(T_2, (L - 3.6) / 2), m(K_, 3.6, .9), m(T_2, (L - 3.6) / 2)]
    if kind == 'navy': return [m(W_, .7, .05), m(('hsNp', 'hsP'), L - 1.4, .12), m(W_, .7, .05)]
    if kind == 'strip': return [m(W_, L - 2.0, .05), m(('hsNp', 'hsP'), 2.0, .1)]
    if kind == 'gray': e = L * .24; return [m(W_, e, .1), m(G_, L - 2 * e), m(W_, e, .1)]
    if kind == 'rib': h = L / 2; return [m(('hsRt', 'hsPb'), h), m(('hsR', 'hsPb'), h, .25)]
    if kind == 'ribt': return [m(('hsRt', 'hsPb'), L * .8), m(('hsCt', 'hsPb'), L * .2)]
    if kind == 'ribn': h = L / 2; return [m(('hsRn', 'hsPb'), h), m(('hsR', 'hsPb'), h)]
    if L < 9: return [m(C_, (L - 2.4) / 2, .2), m(N_, 2.4, .4), m(C_, (L - 2.4) / 2, .2)]
    if L < 14: return [m(C_, (L - 2.4) / 2, .2), m(N_, 2.4, .4), m(CG, (L - 2.4) / 2)]
    u = (L - 2.4) / 4; return [m(C_, u, .25), m(C_, u, .25), m(N_, 2.4, .4), m(CG, u), m(LV, u, .25)]
NUM = {}
DIR8 = ['E', 'SE', 'S', 'SW', 'W', 'NW', 'N', 'NE']
# (동, 덩어리, 향) → (벽 종류, 로고, 동 번호: t 금색 / u 짙은 회색 / v 흰색)
WK = {('114', 0, 'SW'): ('navy', 'hstower', 't'), ('114', 0, 'NE'): ('strip', None, 'u'), ('114', 0, 'NW'): ('rib', None, None), ('115', 0, 'N'): ('navy', 'hstower', 't'), ('115', 0, 'W'): ('ribt', None, None), ('115', 0, 'S'): ('strip', None, None), ('115', 1, 'W'): ('strip', None, 'u'), ('115', 1, 'N'): ('ribn', None, None),
      ('103', 0, 'NW'): ('navy', 'hstower', 't'), ('103', 2, 'NE'): ('gray', None, 'v'), ('102', 0, 'NW'): ('navy', 'hstower', None), ('102', 0, 'SE'): ('gray', None, 'v'), ('113', 0, 'NW'): ('navy', 'hstower', 't'), ('113', 0, 'SW'): ('gray', 'hsmark', 'v'), ('113', 1, 'NE'): ('gray', None, 'v'), ('112', 1, 'NW'): ('navy', None, 't'), ('112', 0, 'SW'): ('gray', None, 'v'), ('112', 0, 'NE'): ('gray', None, 'v'),
      ('111', 1, 'NW'): ('gray', None, 'v'), ('111', 2, 'NE'): ('gray', None, 'v'), ('101', 0, 'NW'): ('gray', None, 'v'), ('101', 0, 'SE'): ('gray', None, 'v'), ('104', 1, 'NE'): ('gray', None, 'v'), ('105', 1, 'NE'): ('gray', None, 'v'), ('108', 1, 'NE'): ('gray', None, 'v')}
def face_(w, kind, y0, n, base, skip, stone='hsS'):       # 한 벽: 칸마다 튀어나온 상자
    s = 0; y1 = y0 + n * F; yb = y0 + base * F
    for m, mb, wd, o in compose(w.L, kind):
        if wd <= .05: continue
        a, b = s, s + wd; s = b; mid = w.P((a + b) / 2, o + .5, 0)
        if skip.contains(Point(mid[0] * S + OX, mid[2] * S + OZ)): continue
        t = TX[m][1]; cols = max(1, round(wd / t[0])) if m not in ('hsW', 'hsG', 'hsNp', 'hsS', 'hsD', 'hsT') else wd / 3; ht = y1 + (4.6 if m == 'hsK' else 0); mb = stone if mb == 'hsS' else mb
        for mm, ya, yc in ((mb, y0 - .5, yb), (m, yb, ht)):
            tt = TX[mm][1]; c_ = cols if mm in (m, 'hsKb') or mm.endswith('b') else wd / tt[0]; w.face(mm, a, b, o, ya, yc, ((0, -(ya - y0) / tt[1]), (c_, -(ya - y0) / tt[1]), (c_, -(yc - y0) / tt[1]), (0, -(yc - y0) / tt[1])))
        sd = 'hsD' if m == 'hsK' else 'hsNp' if m.startswith('hsN') else 'hsT' if m in ('hsT', 'hsCt', 'hsRt') else 'hsW' if m in ('hsA', 'hsC', 'hsW', 'hsL', 'hsR') else 'hsG'
        if o > .04: [(fn(md, q, 0, o, ya, yc)) for fn, q in ((w.lt, a), (w.rt, b)) for md, ya, yc in ((stone if sd != 'hsD' else 'hsSd', y0 - .5, yb), (sd, yb, ht))]; w.top(sd, a, b, 0, o, ht)
        if m == 'hsA': [w.box('paint', a + .1, b - .1, o, o + .22, y0 + j * F + .3, y0 + j * F + .42, '#e4e6e8' if j >= base else '#b9b3b0', 'ftb') for j in range(n)]
        if m in ('hsC', 'hsL', 'hsW') and wd > 2: [w.box('paint', b - .32, b - .22, o, o + .1, yb, y1, '#d9dbdd', 'frl')]      # 홈통
        if m == 'hsK':                                    # 계단실은 지붕보다 높이 솟고, 아래에 공동 현관
            w.back(sd, a, b, -3.4, y1, ht); [fn(sd, q, -3.4, 0, y1, ht) for fn, q in ((w.lt, a), (w.rt, b))]; w.top('hsroof', a, b, -3.4, 0, ht)
            c = (a + b) / 2; w.box('gwalld', c - 2.1, c + 2.1, o, o + 1.9, y0 + 2.7, y0 + 3.25, None, 'frltb'); [w.box('gwalld', q, q + .4, o, o + 1.7, y0 - .3, y0 + 2.7, None, 'frl') for q in (c - 2.1, c + 1.7)]; w.face('paint', c - 1.6, c + 1.6, o + .04, y0, y0 + 2.65, None, '#27333a'); [w.box('paint', q - .04, q + .04, o + .04, o + .09, y0, y0 + 2.65, '#c9cdd0', 'frl') for q in (c - .8, c, c + .8)]
    w.box('gwall', -.06, w.L + .06, 0, .2, yb - .12, yb + .06, None, 'ftb')
def block_(part, y0, all_, name, pi_):
    x, z, l, wd, ang, n = part; r = rect(x, z, l, wd, ang); C = list(r.exterior.coords)[:4]; rest = all_.difference(r.buffer(.3, join_style=2)).buffer(-.5); E = []; done = NUM.setdefault(name, [])
    for i in range(4): w = outw(C[i], C[(i + 1) % 4], r); E.append(w)
    longm = l / S; sq = l / wd < 1.6; base = 4 if name == '114' else 3; y1 = y0 + n * F; stone = 'hsP' if name in ('114', '115') else 'hsS'
    for w in E:
        d8 = DIR8[int(round(atan2(w.n[1], w.n[0]) / (pi / 4))) % 8]; out = lambda s=.5: rest.contains(Point(*(lambda p: (p[0] * S + OX, p[2] * S + OZ))(w.P(w.L * s, 1, 1)))); isL = w.L > 12.4; spec = WK.get((name, pi_, d8))
        if spec: kind, logo, num = spec
        elif sq: kind, logo, num = {'S': 'front', 'N': 'tk', 'W': 'end', 'E': 'rear'}.get(d8, 'end'), None, None
        else: kind, logo, num = (('front' if w.n[1] + w.n[0] * .25 > 0 else 'rear') if isL else 'end'), None, None
        face_(w, kind, y0, n, base, rest, stone)
        if kind == 'tk' and not out(.12): num = 'v'
        if logo: PART[0] = '힐스테이트'; lab(w, logo, w.L / 2, y1 - 8.4, 3.9, .22, min(8, w.L * .68))
        if num and num + name in btex.b.SIGNS: c = w.L / 2 if kind in ('navy', 'gray') else (w.L - 2) * .5 if kind == 'strip' else w.L * .16; lab(w, num + name, c, yb_(y0, base) + .9, 1.9, .3, min(4.4, w.L * (.34 if kind != 'tk' else .22)))
    roof = r.buffer(.25 * S, join_style=2); top('hsroof', r, y1 + .05); parapet(r.buffer(.1), y1, 1.0, 'hsW', .25)
    fence(along(LineString(list(r.buffer(-.3).exterior.coords)), 5), 'prail', .75, None, [(y1 + 1.0) * S] * 99)
    ir = r.buffer(-4.4, join_style=2); ir.is_empty or ir.area < 12 or (top('conc', ir, y1 + .5), walls('conc', ir, y1, y1 + .5)); a = radians(ang)
    for s in (-.2, .2): p = (x + cos(a) * l * s, z + sin(a) * l * s); cyl('paint', X(p[0]), Z(p[1]), y1, y1 + 1.5, .5, n=8, col='#b9bcbe')
    return E, y1
yb_ = lambda y0, b: y0 + b * F
def pergola(part, y1):                                    # 옥상 곡선 지붕(101·114·115동)
    x, z, l, wd, ang, n = part; f = Fr(x, z, -radians(ang)); L = l / S; k = 10; h = lambda t: y1 + 2.6 + 1.3 * sin(pi * t)
    for i in range(k):
        t0, t1 = i / k, (i + 1) / k; a0, a1 = -L / 2 + L * .5 * t0, -L / 2 + L * .5 * t1; b = wd / S / 2
        for s0, s1 in ((-b, -b + .9), (b - .9, b)): q = [f(a0, s1, h(t0)), f(a1, s1, h(t1)), f(a1, s0, h(t1)), f(a0, s0, h(t0))]; quad('paint', *q, None, '#eeefef'); quad('paint', *q[::-1], None, '#c9cbcc')
        bar('paint', f(a0, -b, h(t0)), f(a0, b, h(t0)), .22, '#e9eaea')
        if i % 3 == 0: [cyl('paint', *f(a0, s, 0)[::2], y1, h(t0), .12, n=6, col='#dfe1e1', cap=False) for s in (-b + .4, b - .4)]
def apts():
    for k, parts in T_.items():
        for i, p in enumerate(parts):
            E, y1 = block_(p, Y(TH[k]), AF[k], k, i)
            if k in ('101', '114') or (k == '115' and i == 0): pergola(p, y1 + .9)
# ════════ 상가 벽 ════════
FRONT = [(204, 1247), (193, 1268), (182, 1297), (172, 1325), (163, 1350), (156, 1368), (153, 1380)]
CURVE = [(153, 1380), (157, 1389), (168, 1397), (181, 1409), (194, 1424), (207, 1432), (213.5, 1443.5)]
YT = Y(DA)
def bays(P, step, poly=False):                            # 꺾은선을 따라 기둥 간격으로 나눈 벽들(poly: 꺾인 점을 지킨다)
    if poly: return [v for a, b in zip(P, P[1:]) for v in bays([a, b], step)]
    L = LineString(P); n = max(1, round(L.length / S / step)); return [Wall(*[(lambda q: (q.x, q.y))(L.interpolate(t / n, normalized=True)) for t in (i, i + 1)]) for i in range(n)]
GY = lambda w, s, o=.8: (lambda p: YG(p[0] * S + OX, p[2] * S + OZ))(w.P(s, o, 0))
def shops():
    PART[0] = '금호로 상가'; B = bays(FRONT, 5.6)           # 북 → 남
    B = [w if w.n[0] < 0 else Wall((w.P(w.L, 0, 0)[0] * S + OX, w.P(w.L, 0, 0)[2] * S + OZ), (w.P(0, 0, 0)[0] * S + OX, w.P(0, 0, 0)[2] * S + OZ)) for w in B]
    top_ = ['yeol', None, 'irum', 'jfloor', 'soo', 'wel', 'yepp', 'choi', 'bliss', 'lepus', 'mago', 'crown', None, None]; low_ = ['daeh', 'nail', None, 'hanb', 'book', 'geumb', None, 'conv', 'art', 'tous', None, 'raon', 'soop', None]; sf = ['sf_grey', 'sf_blk', 'sf_wh', 'sf_wood', 'sf_grey', 'sf_blu', 'sf_blk', 'sf_wh', 'sf_wood', 'sf_grey', None, 'sf_blk', 'sf_wood', 'sf_grey']
    n = len(B)
    seen = set()
    for i, w in enumerate(B):
        g = min(GY(w, .5), GY(w, w.L - .5)); k = int(i * 14 / n); blank = k in (6, 10); dup = k in seen; seen.add(k)
        for s0 in ([0] if i else [0, w.L - .9]): w.box('gwall', s0, s0 + .9, 0, .75, g - .4, g + 8.7, None, 'frlt')      # 기둥
        w.box('gwall', -.05, w.L + .05, 0, .55, g + 8.5, YT, None, 'ftb')                                                # 위쪽 넓은 벽
        if blank:
            w.face('gwall', .9, w.L, .5, g - .4, g + 8.5)
            if k == 10 and not dup: w.face('paint', w.L * .3, w.L * .72, .54, g, g + 7.2, None, '#23272b'); w.box('gwalld', w.L * .3, w.L * .72, .5, .7, g + 7.2, g + 7.6, None, 'frltb')
            elif not dup: lab(w, 'hsmark', w.L / 2, g + 8.9, 2.0, .62)
            continue
        [w.box('conc', .9, w.L, .5, 1.6 - .5 * j, g - .3, g + .16 * (j + 1), None, 'ftrl') for j in range(2)]             # 가게 앞 계단
        w.pic(sf[k], .95, w.L - .05, .12, g + .3, g + 4.1); w.face('gwall', .9, w.L, .5, g + 4.1, g + 5.5); w.box('gwall', .9, w.L, .1, .5, g + 4.0, g + 4.1, None, 'fb')
        w.pic('w_up', .95, w.L - .05, .1, g + 5.5, g + 8.5, 1); w.bot('gwall', .9, w.L, 0, .55, g + 8.5); q = [(p[0] * S + OX, p[2] * S + OZ) for p in (w.P(.95, .5, 0), w.P(w.L, .5, 0))]; fence(q, 'bfence', 1.0, None, [(g + 5.5) * S] * 2)
        if low_[k] and not dup: lab(w, low_[k], w.L / 2 + .4, g + 4.32, .8, .58, min(4.2, w.L - 1.4))
        if top_[k] and not dup: lab(w, top_[k], w.L / 2 + .4, g + 8.85, .9, .62, min(3.0 if top_[k] == 'jfloor' else 4.4, w.L - 1.2))
        if k == 3 and not dup: w.box('paint', .1, .8, .76, .8, g + .5, g + 3.2, '#f0c83a', 'f'); lab(w, 'hanbv', .45, g + .5, 2.7, .82)
    # 남쪽 모퉁이 둥근 상가 → 시계탑까지 벽
    C = [outw(tuple(np.array((w.P(0, 0, 0)[0], w.P(0, 0, 0)[2])) * S + (OX, OZ)), tuple(np.array((w.P(w.L, 0, 0)[0], w.P(w.L, 0, 0)[2])) * S + (OX, OZ)), POD) for w in bays(CURVE, 4.6, True)]; m = len(C); ng = m - 3
    for i, w in enumerate(C):
        g = min(GY(w, .3), GY(w, w.L - .3)); w.box('gwall', -.06, w.L + .06, 0, .4, g + 8.6, YT, None, 'ftb')
        if i < 4:                                         # 카페·필라테스: 1층 짙은 창, 2층 초록 유리
            w.pic('sf_blk', .1, w.L - .1, .1, g + .1, g + 4.0); w.box('gwall', -.06, w.L + .06, 0, .4, g + 4.0, g + 5.4, None, 'ftb'); w.pic('gglass', .2, w.L - .2, .1, g + 5.4, g + 8.6, .6); w.box('gwall', -.3, .3, 0, .5, g - .3, g + 8.6, None, 'frl')
            i == 1 and lab(w, 'napil', w.L / 2, g + 8.9, .8, .46, w.L * 1.0); i == 2 and lab(w, 'soop', w.L / 2, g + 4.4, .6, .46, w.L * .9)
        else:
            w.face('gwall', -.06, w.L + .06, .38, g - .4, g + 8.6)
            if i < ng: [w.box('paint', s, s + .8, .38, .42, y_, y_ + 1.7, '#2b3a40', 'f') for s in (w.L * .28, w.L * .6) for y_ in (g + 6.2,)]; i % 2 == 0 and [w.box('paint', s, s + .8, .38, .42, g + 2.2, g + 4.4, '#2b3a40', 'f') for s in (w.L * .45,)]
    # 지하주차장 입구(독서당로 344)와 관리실: 시계탑 왼쪽 벽
    a, b = (194.4, 1424.1), (206.6, 1431.8); w = outw(a, b, POD); g = min(GY(w, 1, 2.6), GY(w, w.L - 1, 2.6)); PART[0] = '힐스테이트'; c0, c1 = w.L * .46, w.L
    w.box('gwalld', -.3, w.L + .3, .3, 1.7, g + 3.3, g + 5.3, None, 'frltb'); [w.box('gwalld', s, s + .7, .3, 1.7, g - .3, g + 3.3, None, 'frl') for s in (-.3, c0 - .4, w.L - .4)]; w.face('paint', c0 + .3, w.L - .4, .45, g - .1, g + 3.3, None, '#15181a'); w.face('paint', .5, c0 - .5, .6, g + 1.0, g + 2.9, None, '#9fbcc4'); w.face('gwall', .4, c0 - .4, .55, g - .2, g + 3.3)
    lab(w, 'hsgate', w.L * .62, g + 4.45, .6, 1.74, w.L * .5); lab(w, 'd344', w.L * .16, g + 4.45, .5, 1.74, 2.2); lab(w, 'info', w.L * .2, g + 3.5, .4, 1.74, 2); lab(w, 'pinout', w.L * .72, g + 3.45, .5, 1.76, w.L * .5)
    # 시계탑
    x, z = 210.2, 1443.6; f = Fr(x, z, radians(32)); g = YG(207, 1446); ht = 23.5; box3('gwall', f, -2.7, 2.7, -2.7, 2.7, g - .5, g + ht, None, 'nsewt'); box3('gwalld', f, -2.85, 2.85, -2.85, 2.85, g + ht, g + ht + .35, None, 'nsewtb')
    for s in (0, 1, 2, 3):
        q = Fr(0, 0, 0); q.o = f.o; q.ang = f.ang + s * pi / 2; q.c, q.s = cos(q.ang), sin(q.ang); w = Wall((q(2.7, 2.7, 0)[0] * S + OX, q(2.7, 2.7, 0)[2] * S + OZ), (q(2.7, -2.7, 0)[0] * S + OX, q(2.7, -2.7, 0)[2] * S + OZ))
        if w.n @ (np.array(w.P(2.7, 0, 0))[::2] - np.array(f.o)) < 0: w = Wall((q(2.7, -2.7, 0)[0] * S + OX, q(2.7, -2.7, 0)[2] * S + OZ), (q(2.7, 2.7, 0)[0] * S + OX, q(2.7, 2.7, 0)[2] * S + OZ))
        [w.pic('bglass', a_, a_ + 1.35, .06, g + .6, g + 17, .34) for a_ in (1.05, 3.0)]; [w.box('paint', .9, 4.5, .06, .12, yy, yy + .12, '#8d9093', 'ft') for yy in np.arange(g + 2, g + 17, 2.2)]
        c = np.array(w.P(2.7, .14, g + 21.2)); u = np.array((w.u[0], 0, w.u[1])); K_ = 20; R_ = lambda r, t: tuple(c + u * r * cos(t) + np.array((0, r * sin(t), 0)))
        for r, col, o in ((1.25, '#8d9093', 0), (1.08, '#f3f2ec', .03)):
            n_ = np.array((w.n[0], 0, w.n[1])) * o; [tri('paint', tuple(c + n_), tuple(np.array(R_(r, t0)) + n_), tuple(np.array(R_(r, t0 + 2 * pi / K_)) + n_), ((0, 0),) * 3, col) for t0 in np.linspace(0, 2 * pi, K_, endpoint=False)]
        nn = np.array((w.n[0], 0, w.n[1])) * .06; [bar('paint', tuple(np.array(R_(.88, t)) + nn), tuple(np.array(R_(1.02, t)) + nn), .06, '#2b2d2f') for t in np.linspace(0, 2 * pi, 12, endpoint=False)]; bar('paint', tuple(c + nn), tuple(np.array(R_(.6, radians(150))) + nn), .1, '#1d1f20'); bar('paint', tuple(c + nn), tuple(np.array(R_(.9, radians(60))) + nn), .07, '#1d1f20'); lab(w, 'hsclock', 2.7, g + 17.6, 1.7, .08)
    # 북쪽 골목 지하주차장 입구
    w = facing((237.5, 1246.6), (252.2, 1246.2), (245, 1230)); g = YG(245, 1242); w.box('gwalld', -.6, w.L + .6, -.2, 1.5, g + 3.3, g + 5.2, None, 'frltb'); [w.box('gwalld', s, s + .7, -.2, 1.5, g - .3, g + 3.3, None, 'frl') for s in (-.6, w.L - .1)]; w.face('paint', 0, w.L, .1, g - .1, g + 3.3, None, '#15181a'); w.pic('bglass', .3, w.L - .3, .08, g + 5.9, g + 7.3, 1); lab(w, 'hsgate', w.L / 2, g + 4.3, .7, 1.56, 6); lab(w, 'pinout', w.L / 2, g + 3.45, .6, 1.58, 6.4)
    # 북쪽 모퉁이 가게 창
    for w in bays([(204, 1247), (213.5, 1245)], 6): w = facing(tuple(np.array((w.P(0, 0, 0)[0], w.P(0, 0, 0)[2])) * S + (OX, OZ)), tuple(np.array((w.P(w.L, 0, 0)[0], w.P(w.L, 0, 0)[2])) * S + (OX, OZ)), (208, 1230)); g = GY(w, w.L / 2); w.pic('sf_grey', .3, w.L - .3, .1, g, g + 3.6); w.pic('w_dark', .3, w.L - .3, .1, g + 4.8, g + 7.4)
def rims():                                               # 데크 가장자리 검은 난간과 화단 나무
    for g, h in ((POD, DA), (EST, DC)):
        IN = LineString(max(geoms(g.buffer(-.7)), key=lambda q: q.area).exterior.coords); P = along(IN, 4); E_ = LineString(g.exterior.coords); hh = ys(P); k = []
        for p in P: q = E_.interpolate(E_.project(Point(p))); o = (p[0] + (q.x - p[0]) * 3.4, p[1] + (q.y - p[1]) * 3.4); k.append(gh(*o) if SITE.contains(Point(o)) else float(OUT(*o)[0]))
        for i in range(len(P) - 1):
            if hh[i] - k[i] > 1.2 and hh[i + 1] - k[i + 1] > 1.2 and not DRV.buffer(1).contains(Point(P[i])): fence([P[i], P[i + 1]], 'bfence', 1.15, None, hh[i:i + 2])
# ════════ 문주·주차장 입구·경비실 ════════
def gates():
    PART[0] = '힐스테이트'; d = 24; c = np.array(GR.interpolate(d).coords[0]); e = np.array(GR.interpolate(d + 1).coords[0]); u = (e - c) / np.hypot(*(e - c)); n = np.array((-u[1], u[0])); y = YG(*c)
    a, b = c - n * 10.5, c + n * 10.5; w = facing(tuple(a), tuple(b), tuple(c - u * 10)); w.box('gwalld', -.4, w.L + .4, -1.3, 1.3, y + 4.6, y + 6.3, None, 'frltbk'); [w.box('gwalld', s, s + 1.3, -1.3, 1.3, y - .5, y + 4.6, None, 'frlk') for s in (-.4, w.L - .9)]; [w.box('gwall', s, s + .25, -1.1, 1.32, y + 3.2 - j * .0, y + 4.6, None, 'frlk') for j, s in enumerate((w.L - 1.5,))]
    lab(w, 'hsgate', w.L * .5, y + 5.1, .85, 1.34, 6.5); lab(w, 'd344', w.L * .12, y + 5.1, .5, 1.34, 2.3); v = facing(tuple(a), tuple(b), tuple(c + u * 10)); lab(v, 'hsgate', v.L / 2, y + 5.1, .85, 1.34, 6.5)
    for s, lx in ((-8.0, 2.6), (8.0, 2.2)): p = c + n * s + u * 1; f = Fr(*p, -atan2(u[1], u[0])); box3('gwalld', f, -lx, lx, -1.1, 1.1, y - .3, y + 1.0, None, 'nsewt'); box3('paint', f, -lx + .05, lx - .05, -1.05, 1.05, y + 1.0, y + 2.5, '#8fb0ba', 'nsew'); box3('gwalld', f, -lx - .2, lx + .2, -1.3, 1.3, y + 2.5, y + 2.8, None, 'nsewtb')
    for s in (-3.2, 3.2): p = c + n * s * .2 + u * 6; q = p + n * (5.5 if s > 0 else -5.5); ya = YG(*p); box3('paint', Fr(*p, 0), -.2, .2, -.2, .2, ya, ya + 1.1, '#e0a52a'); bar('paint', V3(p, ya + .95), V3(q, ya + 1.0), .1, '#f1f1ef')
    # 103동 옆 지하주차장 문틀·벽
    a, b = [np.array(GRMP.interpolate(t).coords[0]) for t in (1.5, 3)]; u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])); y = Y(GH); w = facing(tuple(a - n * 6.6), tuple(a + n * 6.6), tuple(a - u * 9)); w.box('gwalld', -.3, w.L + .3, -.5, .5, y + 2.7, y + 4.5, None, 'frltbk'); [w.box('gwalld', s, s + .7, -.5, .5, y - .4, y + 2.7, None, 'frlk') for s in (-.3, w.L - .4)]; lab(w, 'hsgate', w.L * .6, y + 3.7, .6, .54, 4.6); lab(w, 'pinout', w.L / 2, y + 2.85, .6, .56, 6)
    e = np.array(GRMP.interpolate(GRMP.length).coords[0]); ye = Y(GH - 5.8); v = facing(tuple(e - n * 6), tuple(e + n * 6), tuple(e - u * 9)); v.face('paint', 0, v.L, .3, ye - .2, ye + 3, None, '#15181a'); v.box('gwall', 0, v.L, -.4, .35, ye + 3, Y(GH) + .9, None, 'frltbk')
    for sg in (1, -1): P = [tuple(np.array(GRMP.interpolate(t).coords[0]) + n * sg * 6.3) for t in np.linspace(3, GRMP.length, 8)]; fence(P, 'bfence', 1.0, None, [GH if gh(*p) < GH else gh(*p) for p in P])
    f = Fr(417, 1232, -.9); y = YG(417, 1232); box3('gwall', f, -2.4, 2.4, -.3, .3, y - .2, y + 1.5, None, 'nsewt'); f = Fr(424, 1224, -.9); [box3('gwalld', f, s, s + 1.1, -.15, .15, y - .2, y + 2.6, None, 'nsewt') for s in (-1.4, .1)]
    # 은색 조형물·노란 차단기
    y = YG(397, 1258); blob(X(394), YG(394, 1258) + 1.3, Z(1258), 1.15, 1.25, 1.15, '#d8dadd'); p = (403, 1254); ya = YG(*p); box3('paint', Fr(*p, 0), -.25, .25, -.25, .25, ya, ya + 1.1, '#e8b92e'); bar('paint', V3(p, ya + .9), V3((396, 1252), ya + .9), .12, '#e8b92e')
def garden():
    slide(268, 1277, .5); swing(226, 1371, .3); slide(497, 1214, 1.2, '#3f9a5a', '#8f9699', '#e0a52a'); [bench(*q) for q in ((244, 1301, 0), (253, 1311, 1.2), (229, 1452, .5), (236, 1464, 2), (206, 1381, .4), (222, 1385, 2.2), (281, 1284, 1), (484, 1222, 1.2), (398, 1268, 0))]
    f = Fr(252, 1259, 0); fence(along(LineString(list(CRT.buffer(1).exterior.coords)), 5), 'wire', 2.6, '#3f6a50', None, .07)
    for x, z, a in ((233, 1459, .5), (205, 1384, .2)):    # 정자 그늘
        f = Fr(x, z, a); y = YG(x, z); [box3('wood', f, i - .1, i + .1, j - .1, j + .1, y - .1, y + 2.6, None, 'nsew') for i in (-2.2, 2.2) for j in (-1.6, 1.6)]; box3('wood', f, -2.8, 2.8, -2.2, 2.2, y + 2.6, y + 2.8, None, 'nsewtb'); [box3('wood', f, -1.8, 1.8, j - .2, j + .2, y + .4, y + .48, None, 'nsewtb') for j in (-1.1, 1.1)]
    for d in np.arange(10, IN1.length, 22): a, b = IN1.interpolate(d), IN1.interpolate(d + 1); ilamp(a.x - (b.y - a.y) * 5.2, a.y + (b.x - a.x) * 5.2)
    for x, z in ((205, 1392), (196, 1344), (250, 1376), (222, 1300), (290, 1292), (300, 1434), (222, 1440), (205, 1478), (440, 1232), (376, 1400), (350, 1380)): ilamp(x, z)
    for c, n, r in (((240, 1354), 9, 9), ((210, 1452), 5, 5)):
        for i in range(n): a = 2 * pi * i / n; x, z = c[0] + cos(a) * r * 1.4, c[1] + sin(a) * r * .8; blob(X(x), YG(x, z) + .2, Z(z), R0.uniform(.4, .8), R0.uniform(.35, .6), R0.uniform(.4, .8), R0.choice(['#8f8a80', '#7f7b72', '#a09a8e']))
T = []
AV = unary_union([g.buffer(3) for g in [*AF.values(), *PUB.values(), *NB.values()]] + [r[1].buffer(1.3) for r in REG if r[0] in ('drive', 'walk', 'play', 'court', 'pond', 'plaza', 'gate', 'gatew', 'ramp', 'sr', 'srw', 'nr', 'nrw', 'shopw', 'lot', 'pumpy', 'oval', 'ovalp', 'ovw', 'trail', 'deck', 'dirt', 'top', 'view', 'ebpad', 'play3', 'nbw', 'pubw')]); shapely.prepare(AV)
def plant(poly, n, kinds, gap, s=(.8, 1.1), fn=None):
    gap = max(gap, 14) if fn is None else gap             # 나무 규칙: 나무끼리 실제 약 9m
    b = poly.bounds; k = 0; poly = poly.intersection(SITE.buffer(-2.5)).difference(AV); shapely.prepare(poly)
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s)) if fn is None else fn(p)
def green():
    edge_ = POD.buffer(-1.6).difference(POD.buffer(-6)); plant(edge_, 46, ['pine', 'maple', 'round', 'pine'], 8, (.55, .8)); plant(POD.buffer(-5), 52, ['round', 'pine', 'round', 'ginkgo', 'maple'], 10, (.6, .85)); plant(EST.buffer(-2), 34, ['pine', 'round', 'round'], 10, (.6, .9)); plant(NCT.buffer(-2), 26, ['pine', 'pine', 'round', 'maple'], 9, (.7, 1.0)); plant(unary_union([r[1] for r in REG if r[0] in ('wood', 'nrg')]).buffer(-1.5), 64, ['round', 'pine', 'round', 'ginkgo'], 11, (.8, 1.15)); plant(SPL.buffer(-1), 4, ['pine'], 8, (.7, .9))
    for x, z in ((197, 1252), (189, 1270), (183, 1286), (177, 1302), (171, 1318), (165.5, 1334), (160, 1350)): tree(x - 3.2, z + 2, 'round', .72)
    sh = unary_union([POD.buffer(-1), EST.buffer(-1), NCT.buffer(-1)]).difference(AV); shapely.prepare(sh); b = sh.bounds
    for i in range(420):
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if shapely.contains_xy(sh, *p): bush(*p, R0.uniform(.5, .8), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#8a4a3a' if i % 5 == 0 else '#5f8a3c']))
exec(open(os.path.join(HERE, 'near.py'), encoding='utf8').read()); exec(open(os.path.join(HERE, 'hill.py'), encoding='utf8').read())
HO = (760.0, 1230.0)                                       # 응봉산 GLB의 원점(raw)
WD = [0]
def warpG():                                              # 옛 좌표로 쌓은 점들을 새 자리로(layout.F)
    if WD[0]: return
    for s_ in G.values():
        if not s_[0]: continue
        P = np.array(s_[0], float); N = np.array(s_[1], float); x, z = P[:, 0] * S + OX, P[:, 2] * S + OZ; a, b = F2(x, z); c, d = F2(x + N[:, 0] * .4, z + N[:, 2] * .4); u, v = c - a, d - b; h = np.hypot(N[:, 0], N[:, 2]); l = np.maximum(np.hypot(u, v), 1e-9)
        s_[0][:] = [tuple(q) for q in np.c_[(a - OX) / S, P[:, 1], (b - OZ) / S]]; s_[1][:] = [tuple(q) for q in np.c_[np.where(h > 1e-4, u / l * h, N[:, 0]), N[:, 1], np.where(h > 1e-4, v / l * h, N[:, 2])]]
_save0 = save
def save(*q): warpG(); WD[0] = 0; return _save0(*q)
def shift(o):
    warpG(); WD[0] = 1
    dx, dz = X(o[0]), Z(o[1])
    for s_ in G.values(): s_[0][:] = [(p[0] - dx, p[1], p[2] - dz) for p in s_[0]]
SLOT = {}
def signs():                                              # 간판 모음(편집기 hillstate_sign_editor.html이 shop_slots.json으로 자리를 찾는다)
    for k, x, y, z, w, h, nx, nz, pt in SQ:
        tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
        SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append((lambda p, q: [round(float(v), 2) for v in (X(p[0]), y + h / 2, Z(p[1]), *((np.array(q) - p) / np.hypot(*(np.array(q) - p))))])(F1((x * S + OX, z * S + OZ)), F1((x * S + OX + nx, z * S + OZ + nz))))
if __name__ == '__main__':
    HSR = [r for r in REG if HS.contains(r[1].representative_point())]; EBR = [r for r in REG if not HS.contains(r[1].representative_point())]
    ground(HSR, 5, 8); shops(); rims(); gates(); garden(); green(); save(os.path.join(OUTD, 'danji.glb'), 'HillstateGround'); G.clear()
    apts(); save(os.path.join(OUTD, 'apt.glb'), 'HillstateTowers'); G.clear(); near(); save(os.path.join(OUTD, 'near.glb'), 'GeumhoNear'); G.clear(); west(); save(os.path.join(OUTD, 'west.glb'), 'GeumhoWest'); G.clear()
    ground(EBR, 5, 9); hill(); shift(HO); save(os.path.join(OUTD, 'hill.glb'), 'Eungbongsan'); G.clear(); signs(); save(os.path.join(OUTD, 'signs.glb'), 'HillstateSigns'); G.clear()
    json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))

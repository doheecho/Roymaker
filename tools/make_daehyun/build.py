# 대현산배수지공원 GLB(남·북 두 개)와 모노레일 승강장·궤도 GLB, 차량 GLB, monorail_data.js 만들기 — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import kit, btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(btex.MASKS); OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True)
_rd = lambda p: open(os.path.join(HERE, p), encoding='utf8').read(); _src = _rd('../make_byeoksan/build.py'); _ten = _rd('../make_tenshill/build.py'); _cut = lambda a, b, s=_src: s[s.index(a):s.index(b, s.index(a) + 5)]
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
MZ = ML.buffer(16)
def wm(p): return 'conc' if MZ.contains(Point(p)) else 'nstone'
_g = _cut('def ground():', 'def apron():'); _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = FLAT(g, f)").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)").replace("for n, g, f, m in REG:", "for n, g, f, m in RG_:")
def FLAT(g, f): c = np.array(g.exterior.coords); v = np.ravel(f(c[:, 0], c[:, 1])); return np.ptp(v) < .02 and f is not lap
exec(_g); exec(_cut('def along(', 'def rims():')); exec(_cut('def strip(', 'def flyover():')); exec(_cut('class Wall:', 'def recess(', _ten))
def lab(w, k, s0, s1, o, y0, y1): p, q = w.P(s0, o, 0), w.P(s1, o, 0); sign(k, (p[0], p[2]), (q[0], q[2]), y0, y1, 0)
def poly(m, P, y, up=True, col=None):
    t = TX[m][1] if m in TX else (1, 1)
    for g in geoms(P, .1):
        V, T_ = earcut(g)
        for a, b_, c in T_:
            if ((V[b_][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b_][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0) == up: b_, c = c, b_
            tri(m, *[V3(V[i], y) for i in (a, b_, c)], [(X(V[i][0]) / t[0], Z(V[i][1]) / t[1]) for i in (a, b_, c)], col)
def ringw(P, cw=True):                                   # 다각형 → 바깥을 보는 벽들
    q = [tuple(p) for p in list(Polygon(P).exterior.coords)[:-1]]; o = []; pg = Polygon(P)
    for a, b_ in zip(q, q[1:] + q[:1]):
        w = Wall(a, b_); m = (np.array(a) + b_) / 2
        o.append(w if not pg.contains(Point(m + w.n * .2)) else Wall(b_, a))
    return o
# ── 가벼운 나무(숲이 넓어 삼각형을 아낀다) ──
def lb(x, y, z, rx, ry, rz, col, n=7):                   # 둥근 잎 덩어리 28면
    t = R0.random() * 6; R = lambda r, h, i: (x + rx * r * cos(t + i * 2 * pi / n), y + ry * h, z - rz * r * sin(t + i * 2 * pi / n)); uv = ((0, 0), (.8, 0), (.4, .8)); d = '#%02x%02x%02x' % tuple(int(int(col[i:i + 2], 16) * .72) for i in (1, 3, 5)); l = '#%02x%02x%02x' % tuple(min(255, int(int(col[i:i + 2], 16) * 1.1)) for i in (1, 3, 5))
    for i in range(n): a, b_, c, e = R(.86, -.45, i), R(.86, -.45, i + 1), R(.84, .42, i + 1), R(.84, .42, i); tri('leaf', (x, y - ry, z), b_, a, uv, d); tri('leaf', a, b_, c, uv, col); tri('leaf', a, c, e, uv, col); tri('leaf', e, c, (x, y + ry, z), uv, l)
def cone(x, y0, y1, z, r, col, n=7):
    t = R0.random() * 6; P = [(x + r * R0.uniform(.85, 1.1) * cos(t + i * 2 * pi / n), y0 + R0.uniform(-.2, .2), z - r * R0.uniform(.85, 1.1) * sin(t + i * 2 * pi / n)) for i in range(n)]; uv = ((0, 0), (r * .5, 0), (r * .25, .9))
    for i in range(n): tri('leaf', P[i], P[(i + 1) % n], (x, y1, z), uv, col); tri('leaf', P[(i + 1) % n], P[i], (x, y0 + .25, z), uv, '#33502f')
def mtree(p, k, s=1):
    x, z, y = X(p[0]), Z(p[1]), YG(*p); s *= R0.uniform(.85, 1.18); tr = lambda h, r, c='#6b5a49': cyl('paint', x, z, y - .4, y + h, r, r * .6, 5, c, False)
    if k == 'meta': h = 13 * s; tr(h * .7, .2 * s, '#7a5a46'); c = R0.choice(['#7fa552', '#8bb05a', '#739b4c']); cone(x, y + h * .2, y + h * .72, z, 1.9 * s, c); cone(x, y + h * .5, y + h, z, 1.3 * s, c)
    elif k == 'pine': h = 9.5 * s; tr(h * .75, .2 * s, '#7a5844'); c = R0.choice(['#4a7544', '#426b42', '#56804e']); [cone(x, y + h * a, y + h * b_, z, r * s, c) for r, a, b_ in ((2.3, .34, .68), (1.75, .55, .86), (1.1, .74, 1.02))]
    elif k == 'maple': h = 5.6 * s; tr(h * .55, .14 * s); c = R0.choice(['#a8483a', '#94382f', '#b5573f']); lb(x, y + h * .7, z, 2.2 * s, 1.5 * s, 2.2 * s, c)
    elif k == 'blossom': h = 5.6 * s; tr(h * .55, .15 * s); lb(x, y + h * .7, z, 2.2 * s, 1.6 * s, 2.2 * s, R0.choice(['#e9ead8', '#f0e4e4', '#dfe6c4']))
    else: h = 8 * s; tr(h * .55, .2 * s); c = R0.choice(['#7ea64a', '#6d9a43', '#8db352', '#5f8b3e', '#9cbb4e']); lb(x, y + h * .68, z, 2.9 * s, 2.2 * s, 2.9 * s, c); a = R0.random() * 6; lb(x + 1.5 * s * cos(a), y + h * .54, z + 1.5 * s * sin(a), 1.9 * s, 1.5 * s, 1.9 * s, c)
AZ = ['#c9559a', '#b94a8c', '#d673ae', '#c25fa8', '#5f8a3c', '#4f7a38']
def shrub(p, r=.75, cols=AZ): lb(X(p[0]), YG(*p) + r * .35, Z(p[1]), r * 1.3, r * .75, r * 1.3, R0.choice(cols), 6)
def lampc(p):                                            # 갈색 주철 가로등(둥근 등)
    x, z, y = X(p[0]), Z(p[1]), YG(*p); cyl('paint', x, z, y - .2, y + 1.0, .17, .11, 7, '#7d4a2c', False); cyl('paint', x, z, y + 1.0, y + 4.6, .06, .05, 6, '#8a5432', False); bar('paint', (x, y + 4.55, z), (x + .55, y + 4.7, z), .06, '#8a5432'); lb(x + .6, y + 4.4, z, .24, .27, .24, '#f6f2e2', 6)
def benchc(p, a): f = Fr(p[0], p[1], a) if 0 else FR(p, a); y = YG(*p); box3('wood', f, -.9, .9, -.22, .22, y + .4, y + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .25, y + .55, y + .9, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .25, y, y + .85, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def FR(p, a):                                            # raw 자리와 각도(라디안, 동쪽 0) → 자리표 함수
    c, s_ = cos(a), sin(a); return lambda u, v, y: (X(p[0]) + u * c - v * s_, y, Z(p[1]) + u * s_ + v * c)
def pavilc(p, a=0, w=2.4, l=2.4, col='#6a4c3b'):         # 정자·그늘막
    f = FR(p, a); y = YG(*p); [cyl('paint', *f(u, v, 0)[::2], y - .2, y + 2.6, .11, n=6, col='#5a4436', cap=False) for u in (-l * .75, l * .75) for v in (-w * .75, w * .75)]; Q = [f(u, v, y + 2.55) for u, v in ((-l, w), (l, w), (l, -w), (-l, -w))]; T_ = f(0, 0, y + 3.6)
    for i in range(4): tri('paint', Q[i], Q[(i + 1) % 4], T_, ((0, 0),) * 3, col); tri('paint', Q[(i + 1) % 4], Q[i], T_, ((0, 0),) * 3, '#54392c')
    box3('wood', f, -l * .5, l * .5, -.35, .35, y + .38, y + .46, None, 'nsewtb')
def boardc(k, p, a, w, h, up=.7, col='#4a3524'):
    f = FR(p, a); y = YG(*p); [box3('paint', f, s - .07, s + .07, -.07, .07, y - .3, y + up + h + .1, col, 'nsewt') for s in (-w / 2, w / 2)]
    for e in (1, -1): q = [f(-w / 2 * e, .06 * e, 0), f(w / 2 * e, .06 * e, 0)]; sign(k, (q[0][0], q[0][2]), (q[1][0], q[1][2]), y + up, y + up + h, 0)
def fenc(P, m, h, H=None, col=None): fence([tuple(p) for p in P], m, h, col, H)
def bodyw(P, y0, y1, m, win=(), wm_='winc', roof='conc', n_=5.0, par=.5):
    for w in ringw(P):
        w.face(m, 0, w.L, 0, y0 - .8, y1 + par); w.back(m, 0, w.L, -.25, y1, y1 + par); w.top('conc', 0, w.L, -.25, 0, y1 + par); k = max(1, round(w.L / n_))
        for z in win: w.L > 3 and [w.pic(wm_, w.L * (i + .2) / k, w.L * (i + .8) / k, .04, y0 + z + .9, y0 + z + 2.4) for i in range(k)]
    poly(roof, P, y1)
# ══════════ 공원(z로 남·북을 나눠 두 파일) ══════════
ZC = -335.0; AVOID = unary_union([r[1].buffer(1.3) for r in REG if r[0] not in ('lawn', 'free', 'yardg', 'gbed', 'bed')] + [ML.buffer(12), APR.buffer(14), Point(sd(0, 0)).buffer(15)]); TT_ = []; shapely.prepare(AVOID); IN_ = SITE.buffer(-2.4)
PARTS = {'북': box(-700, -900, 0, ZC), '남': box(-700, ZC, 0, 0)}
def plant(poly_, n, kinds, gap, s=(.8, 1.1)):
    poly_ = poly_.intersection(IN_).difference(AVOID).intersection(PT)
    if poly_.is_empty: return
    b_ = poly_.bounds; k = 0; shapely.prepare(poly_)
    for _ in range(n * 30):
        if k >= n: break
        p = (R0.uniform(b_[0], b_[2]), R0.uniform(b_[1], b_[3]))
        if not shapely.contains_xy(poly_, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in TT_): continue
        TT_.append(p); k += 1; mtree(p, R0.choice(kinds), R0.uniform(*s))
def row(L, d, st, fn, s0=0, s1=None):                    # 선 옆 d(왼쪽 +)에 st 간격으로
    s1 = L.length if s1 is None else s1
    for s in np.arange(s0 + st / 2, s1, st):
        p, q = [np.array(L.interpolate(min(max(s + e, 0), L.length)).coords[0]) for e in (-.3, .3)]; u = (q - p) / (np.hypot(*(q - p)) + 1e-9); c = (p + q) / 2 + np.array((u[1], -u[0])) * d
        if PT.contains(Point(c)) and IN_.contains(Point(c)): fn(tuple(c), atan2(u[1], u[0]))
def rail(L, d, m, h, st=3, s0=0, s1=None, need=1.4, H=None):    # 길 옆 난간: 바깥이 need 넘게 낮은 곳만
    s1 = L.length if s1 is None else s1; run = []
    for s in list(np.arange(s0, s1, st)) + [None]:
        ok = False
        if s is not None:
            p, q = [np.array(L.interpolate(min(max(s + e, 0), L.length)).coords[0]) for e in (-.3, .3)]; u = (q - p) / (np.hypot(*(q - p)) + 1e-9); v = np.array((u[1], -u[0])) * np.sign(d); c = (p + q) / 2 + v * abs(d); o = c + v * 6
            ok = PT.contains(Point(c)) and SITE.contains(Point(c)) and not AV2.contains(Point(c)) and (need < 0 or YG(*c) * S - gh(*o) > need)
        if ok: run.append(tuple(c))
        else: len(run) > 2 and fenc(run, m, h); run = []
AV2 = unary_union([r[1].buffer(.4) for r in REG if r[0] in ('path', 'walk', 'station', 'stair', 'ramp', 'lot')]); shapely.prepare(AV2)
hs = lambda s: s
def park(PT_):
    global PT, RG_; PT = PT_; RG_ = [(n, q, f, m) for n, g, f, m in REG if n not in ('stair', 'mono', 'station') or not MZ.buffer(4).contains(g) for q in geoms(g.intersection(PT), .05)]
    ground(); here = lambda *k: PT.contains(Point(D(*k)))
    # 조깅로 흰 줄·거리 글씨, 진달래 띠, 메타세쿼이아 줄, 가로등·의자
    for L, f in (LP1, LP2):
        for g in [q for q in (lambda t: t.geoms if hasattr(t, 'geoms') else [t])(L.intersection(PT)) if q.length > 3]: strip('paint', g, .22, .035, 2.5, 0, f, '#eceeea'); [strip('paint', g, .16, .035, 2.5, o, f, '#eceeea') for o in (LW - .25, -LW + .25)]
        row(L, LW + 1.6, 2.7, lambda p, a: not AVOID.contains(Point(p)) and shrub(p, R0.uniform(.55, .85))); row(L, -LW - 1.7, 2.7, lambda p, a: not AVOID.contains(Point(p)) and R0.random() < .8 and shrub(p, R0.uniform(.55, .85)))
        row(L, LW + 5.2, 11, lambda p, a: not AVOID.contains(Point(p)) and (TT_.append(p), mtree(p, 'meta', R0.uniform(.85, 1.1)))); row(L, -LW - 5.4, 11, lambda p, a: not AVOID.contains(Point(p)) and (TT_.append(p), mtree(p, R0.choice(['round', 'round', 'meta']), R0.uniform(.8, 1.05))))
        row(L, -LW - 1.0, 46, lambda p, a: not AV2.contains(Point(p)) and lampc(p)); row(L, -LW - 2.6, 64, lambda p, a: not AVOID.contains(Point(p)) and benchc(p, a + pi))
        rail(L, LW + .8, 'bfence', 1.0); rail(L, -LW - .8, 'pick', .9)
    for q in [r for r in REG if r[0] in ('walk', 'plaza') and r[3] in ('paver', 'path', 'vpave')]:
        l = LineString(q[1].exterior.coords); [lampc(p) for p in ((lambda t: (t.x, t.y))(q[1].buffer(1.2).exterior.interpolate(s)) for s in np.arange(9, l.length, 52)) if PT.contains(Point(p)) and not AVOID.buffer(-.9).contains(Point(p)) and IN_.contains(Point(p))]
    y20, ysp = Y(PK), Y(SP)
    if PT.contains(Point(D(850, 1160))):
        # 원형광장 둥근 무늬와 물결 조형 둔덕
        for r, w_, c in ((31, .5, '#8a5a4c'), (22, .4, '#94604f'), (12, .4, '#94604f'), (7, .3, '#6d6f70')): P = [(PC[0] + (r - .4) * cos(t), PC[1] + (r - .4) * sin(t)) for t in np.linspace(0, 2 * pi, 61)]; strip('paint', LineString(P), w_ * S, .03, 3, 0, c_(PK), c)
        for i in range(12): t = i * pi / 6; bar('paint', V3((PC[0] + 12 * cos(t), PC[1] + 12 * sin(t)), y20 + .01), V3((PC[0] + 30.5 * cos(t), PC[1] + 30.5 * sin(t)), y20 + .01), .16, '#94604f')
        poly('paint', Point(PC).buffer(6.4), y20 + .03, True, '#c9cdce'); poly('paint', Point(PC).buffer(3.6), y20 + .045, True, '#7f8f86')
        for i, r in enumerate(np.arange(36, 66, 6.2)):    # 부채꼴 줄무늬: 어두운 띠
            a = Point(PC).buffer(r + 2.6, 48).difference(Point(PC).buffer(r, 48)).intersection(FAN.buffer(-.4)); poly('paint', a, y20 + .025, True, ['#5c6064', '#8b9094'][i % 2])
        for (x, y_), a, l in (((893, 1328), .9, 5.5), ((872, 1366), -.4, 4.2)):
            f = FR(D(x, y_), a); P = [(u, .5 + .55 * cos(u * 1.15)) for u in np.linspace(-l, l, 15)]
            for (u0, h0), (u1, h1) in zip(P, P[1:]): [quad('paint', *q, None, '#5c6166') for q in ([f(u0, .45, y20), f(u1, .45, y20), f(u1, .45, y20 + h1 + .12), f(u0, .45, y20 + h0 + .12)], [f(u1, -.45, y20), f(u0, -.45, y20), f(u0, -.45, y20 + h0 + .12), f(u1, -.45, y20 + h1 + .12)], [f(u0, .45, y20 + h0 + .12), f(u1, .45, y20 + h1 + .12), f(u1, -.45, y20 + h1 + .12), f(u0, -.45, y20 + h0 + .12)])]
        # 트랙 줄, 잔디 배수 덮개, 가운데 화단, 북쪽 그늘 의자
        for r_, c in ((-2.2, '#dfe8e2'), (-4.4, '#dfe8e2')): strip('paint', LineString(TRO.buffer(r_).exterior.coords), .13, .035, 3, 0, c_(PK), c)
        strip('paint', LineString(TRI_.buffer(.3).exterior.coords), .7, .03, 3, 0, c_(PK), '#b79f68')
        for i in range(70): p = (R0.uniform(*BED0.bounds[::2]), R0.uniform(*BED0.bounds[1::2])); shrub(p, R0.uniform(.35, .6), ['#5f8a3c', '#c9a53a', '#c95f8a', '#d8d8c8', '#6d9a43'])
        w = Wall(D(793, 1262), D(850, 1262)); [w.box('wood', w.L * i / 6 + .1, w.L * (i + 1) / 6 - .1, -.3, .3, y20 + .38, y20 + .48) for i in range(6)]; [w.box('paint', w.L * i / 6 - .05, w.L * i / 6 + .05, -1.1, -.95, y20, y20 + 2.7, '#8d9396', 'frlk') for i in range(7)]; w.box('paint', -.3, w.L + .3, -1.6, 1.0, y20 + 2.7, y20 + 2.82, '#c4cacc', 'frltbk')
        for x in (740, 775, 812, 890, 925, 960): benchc(D(x, 1284), pi if x % 2 else 0)
        # 남쪽 계단 의자
        w = Wall(D(800, 1069), D(900, 1069)); [w.box('conc', s0, s1, -.35 - .5 * i, .15 - .5 * i, y20 - .1, y20 + .38 + .3 * i, None, 'frlt') for i in range(2) for s0, s1 in ((0, w.L * .44), (w.L * .56, w.L))]
        # 놀이터(나무 놀이대, 초록 둔덕), 운동기구, 정원 화단·장미 아치, 게이트볼장 울타리
        slide_(D(840, 1432), .4, '#c8662c'); swing_(D(853, 1410), 1.0); p = D(836, 1415); lb(X(p[0]), y20, Z(p[1]), 3.4, .9, 2.4, '#d0824a', 9)
        for x, y_ in ((884, 1406), (891, 1414), (886, 1419)): pavilc(D(x, y_), .1, 1.7, 1.7)
        for g in [r[1] for r in REG if r[0] == 'gbed']:
            for i in range(int(g.area / 9)): p = (R0.uniform(*g.bounds[::2]), R0.uniform(*g.bounds[1::2])); g.buffer(-.8).contains(Point(p)) and shrub(p, R0.uniform(.4, .75), ['#5f8a3c', '#4f7a38', '#6d9a43', '#c95f8a', '#d9b23a', '#8a5aa0'])
        for y_ in (1480, 1500, 1518): f = FR(D(819, y_), 0); [bar('paint', f(1.9 * cos(t0), 0, y20 + 2.0 * sin(t0) + 1), f(1.9 * cos(t1), 0, y20 + 2.0 * sin(t1) + 1), .09, '#7d8a80') for t0, t1 in zip(np.linspace(-.5, pi + .5, 10), np.linspace(-.5, pi + .5, 10)[1:])]
        for g in CTS: P = along(LineString(g.exterior.coords), 6); fenc(P, 'gwire', 2.6, [PK] * len(P), '#3f7a52'); q = g.buffer(-3.5); [strip('paint', LineString(q.exterior.coords), .1, .045, 9, 0, c_(PK + .04), '#e8ece8')]
        # 대현산체육관(벽돌+화강석, 둥근 입구)과 옆 테니스장
        bodyw(GYMB, y20, y20 + 7.0, 'rbrick', (.4, 3.6)); w = max(ringw(GYMB), key=lambda w: w.n[0]); c = w.L * .5; w.box('gran', c - 3, c + 3, 0, 1.6, y20 - .3, y20 + 6.6, None, 'frlt'); w.pic('f_lob', c - 1.8, c + 1.8, 1.65, y20, y20 + 3.0); w.box('paint', c - 2.6, c + 2.6, 1.6, 3.2, y20 + 3.0, y20 + 3.3, '#b8392e', 'frltb'); lab(w, 'gym', c - 2.7, c + 2.7, 1.68, y20 + 4.6, y20 + 5.6); q = GYMB.bounds
        [quad('paint', V3((q[0] + 5 + i * 6, q[1] + 6), y20 + 7.2), V3((q[0] + 5 + i * 6, q[1] + 11), y20 + 7.2), V3((q[0] + 10 + i * 6, q[1] + 11), y20 + 8.4), V3((q[0] + 10 + i * 6, q[1] + 6), y20 + 8.4), None, '#24365a') for i in range(3)]
        g = BX(641, 678, 1056, 1106); P = along(LineString(g.exterior.coords), 6); fenc(P, 'gwire', 3.4, [PK] * len(P), '#3f7a52'); court_(g, PK)
        # 중부수도사업소
        yd = Y(YD); bodyw(WB1, yd, yd + 7.2, 'rbrick', (.3, 3.7)); bodyw(WB2, yd, yd + 4.2, 'gran', (.4,)); w = max(ringw(WB1), key=lambda w: w.n[1]); lab(w, 'water', w.L * .35, w.L * .65, .06, yd + 5.9, yd + 6.9); w.pic('f_lob', w.L * .46, w.L * .54, .07, yd, yd + 2.6)
        for i, x in enumerate((700, 712, 736, 776, 790, 830, 846)): car(*D(x, 921 if x < 750 else 933), pi / 2)
        # 북문길 입구: 안내판, 계단 난간
        boardc('pmap', (-206, -561.2), -.5, 2.4, 1.75); a, b_, w_, h0, h1 = STAIRS[0]; a, b_ = np.array(a), np.array(b_); u = (b_ - a) / dist(a, b_); v = np.array((-u[1], u[0])) * (w_ / 2 + .1); [fenc([a + v * e + (b_ - a) * t for t in (0, .5, 1)], 'srail', 1.0, [h0, (h0 + h1) / 2, h1]) for e in (1, -1)]
        # 나무
        plant(UP, 95, ['pine', 'round', 'maple', 'pine', 'round', 'blossom'], 8.5, (.7, 1.0)); plant(G_((880, 1395), (985, 1390), (985, 1560), (890, 1560)), 70, ['pine', 'pine', 'round', 'meta'], 7.5, (.85, 1.15))
        plant(SITE.difference(Polygon(UPL).buffer(6)), 330, ['pine', 'round', 'round', 'pine', 'meta'], 8.5, (.85, 1.25))
        for i in range(120): p = (R0.uniform(*UP.bounds[::2]), R0.uniform(*UP.bounds[1::2])); UP.contains(Point(p)) and not AVOID.contains(Point(p)) and [shrub((p[0] + R0.uniform(-2, 2), p[1] + R0.uniform(-2, 2)), R0.uniform(.45, .7)) for _ in range(3)]
    else:
        # 남쪽: 원형광장, 테니스장·농구장·풋살장, 모래 놀이터, 아래 광장
        c = D(674, 849)
        for r in (18.8, 11, 6): strip('paint', LineString([(c[0] + r * cos(t), c[1] + r * sin(t)) for t in np.linspace(0, 2 * pi, 49)]), .5, .03, 3, 0, c_(SP), '#94604f')
        P = along(LineString(TEN.exterior.coords), 6); fenc(P, 'gwire', 3.2, [SP] * len(P), '#3f7a52'); court_(TEN, SP); P = along(LineString(FUT.exterior.coords), 6); fenc(P, 'gwire', 4.2, [SP] * len(P), '#7fc04a'); strip('paint', LineString(FUT.buffer(-2.2).exterior.coords), .14, .05, 9, 0, c_(SP + .04), '#eef0ec')
        q = [np.array(p) for p in D_((573, 746), (625, 752), (640, 656), (589, 650))]; bar('paint', V3((q[0] + q[3]) / 2, ysp + .06), V3((q[1] + q[2]) / 2, ysp + .06), .12, '#eef0ec')
        for a, b_ in ((q[0], q[1]), (q[3], q[2])): m = (a + b_) / 2; o = ((q[0] + q[2]) / 2 - m); o = o / np.hypot(*o) * 3; u = (b_ - a) / dist(a, b_) * 2.4; [bar('paint', V3(m + o + u * e, ysp), V3(m + o + u * e, ysp + 2), .1, '#f2f2ee') for e in (1, -1)]; bar('paint', V3(m + o + u, ysp + 2), V3(m + o - u, ysp + 2), .1, '#f2f2ee')
        strip('paint', LineString(BSK.buffer(-1.6).exterior.coords), .14, .05, 9, 0, c_(SP + .04), '#eef0ec'); b0 = BSK.centroid; strip('paint', LineString([(b0.x + 3 * cos(t), b0.y + 3 * sin(t)) for t in np.linspace(0, 2 * pi, 25)]), .14, .05, 1, 0, c_(SP + .04), '#eef0ec')
        for x, y_, e in ((566, 797, 1), (627, 806, -1)): p = D(x, y_); f = FR(p, .14); box3('paint', f, -.1, .1, -.1, .1, ysp, ysp + 3.2, '#3c4a5c', 'nsew'); box3('paint', f, *sorted((.9 * e, 1.0 * e)), -.9, .9, ysp + 2.7, ysp + 3.8, '#f2f3f3', 'nsewtb'); bar('paint', f(0, 0, ysp + 3.1), f(.95 * e, 0, ysp + 3.1), .1, '#3c4a5c'); bar('paint', f(1.0 * e, -.2, ysp + 3.0), f(1.45 * e, -.2, ysp + 3.0), .05, '#d8602c'); bar('paint', f(1.0 * e, .2, ysp + 3.0), f(1.45 * e, .2, ysp + 3.0), .05, '#d8602c')
        for i in range(7): p = D(572 + i * 9, 765 + i * 1.2); f = FR(p, .2 * i); [bar('paint', f(a, 0, ysp), f(a, 0, ysp + 1.5), .09, '#2e3a3a') for a in (-.6, .6)]; bar('paint', f(-.6, 0, ysp + 1.5), f(.6, 0, ysp + 1.5), .09, '#2e3a3a'); box3('paint', f, -.3, .3, -.2, .2, ysp + .5, ysp + .6, '#3c4848', 'nsewt')
        slide_(D(706, 682), .3, '#d9a02c'); swing_(D(724, 668), 1.3); [bar('paint', V3(D(700 + i * 5, 664), ysp + .5), V3(D(705 + i * 5, 663), ysp + .5), .14, '#8a4f2c') for i in range(3)]
        for x, y_ in ((634, 634), (632, 621), (631, 608)): pavilc(D(x, y_), 1.35, 2.2, 3.0, '#a5503a')
        g = BX(806, 820, 634, 655); bodyw(g, ysp, ysp + 3.2, 'gst', (.2,), 'winc', 'conc', 4, .2); boardc('pmap', D(826, 606), .3, 2.4, 1.75); boardc('park', D(-0 + 836, 622), .4, 4.4, 1.0, .9)
        strip('paint', LineString(OVL.exterior.coords), .5, .03, 3, 0, c_(SP), '#7d8288'); [benchc(D(x, y_), a) for x, y_, a in ((660, 632, 0), (700, 624, 0), (742, 620, 0), (690, 556, pi), (735, 562, pi), (655, 742, 1.5), (742, 700, .4), (766, 700, 1.4), (640, 860, 0), (705, 868, 0))]
        plant(SPG, 120, ['pine', 'round', 'blossom', 'pine', 'round', 'maple'], 8.0, (.7, 1.0)); plant(SITE, 230, ['pine', 'round', 'round', 'pine', 'meta'], 8.0, (.8, 1.15))
        for i in range(90): p = (R0.uniform(*SPG.bounds[::2]), R0.uniform(*SPG.bounds[1::2])); SPG.contains(Point(p)) and not AVOID.contains(Point(p)) and [shrub((p[0] + R0.uniform(-2, 2), p[1] + R0.uniform(-2, 2)), R0.uniform(.45, .7)) for _ in range(3)]
        f = FR(D(478, 934), 0); boardc('park', D(478, 936), .25, 5.0, 1.15, 1.0)
def court_(g, h):                                        # 테니스 코트 줄과 네트
    q = [np.array(p) for p in list(g.minimum_rotated_rectangle.exterior.coords)[:4]]; q = q if dist(q[0], q[1]) > dist(q[1], q[2]) else q[1:] + q[:1]; f = lambda s, t: tuple(q[0] + (q[1] - q[0]) * s + (q[3] - q[0]) * t); y = Y(h + .04) + .03
    for a, b_ in (((.14, .2), (.86, .2)), ((.14, .8), (.86, .8)), ((.14, .2), (.14, .8)), ((.86, .2), (.86, .8)), ((.32, .5), (.68, .5)), ((.32, .27), (.32, .73)), ((.68, .27), (.68, .73)), ((.14, .27), (.86, .27)), ((.14, .73), (.86, .73))): bar('paint', V3(f(*a), y), V3(f(*b_), y), .1, '#f0f2ee')
    a, b_ = f(.5, .16), f(.5, .84); fenc([a, b_], 'gwire', 1.0, [h, h], '#e8e8e4')
slide_ = lambda p, a, c: slide(p[0], p[1], a, c, '#7a4a2a', '#c8a05c'); swing_ = lambda p, a: swing(p[0], p[1], a)
def save_at(path, root, c):                              # 기준점을 c(raw)로 옮겨 저장한다
    dx, dz = X(c[0]), Z(c[1])
    for m in G: G[m][0][:] = [(p[0] - dx, p[1], p[2] - dz) for p in G[m][0]]
    save(path, root)
for k_, p_ in PARTS.items(): G.clear(); park(p_); save_at(os.path.join(OUTD, f'park_{k_}.glb'), 'DaehyunPark', ORG[k_]); print('나무', len(TT_))
exec(open(os.path.join(HERE, 'mono.py'), encoding='utf8').read())

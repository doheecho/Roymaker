# 서울숲푸르지오 단지 땅·옹벽·상가·문주·공원·간판 만들기 — python3 build.py 출력폴더 (동은 tower.py가 먼저)
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
import kit
from kit import *
import btex, ground as GR
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('wfence', 'bfence')); OUTD = sys.argv[1]
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _sign0 = sign; SQ = []
SHOPN = {'1차 상가': ('hs', 'dw', 'geo', 'jung', 'hp', 'cu', 'eden', 'm1c', 'm1d', 'mall1'), '2차 상가': ('gs', 'salon', 'sea', 'haru', 'gate2', 'pru', 'sfr', 'from', 'gold', 'mateo'), '단지': ('logo1', 'logo2', 'canopy', 'kid1', 'kid2', 'church')}
def sign(k, p0, p1, y0, y1, off=.05):                   # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1])])
def signa(k, p, r, y, h=None, off=.08, w=None):         # p→r(raw, 바깥에서 왼→오른) 가운데에 간판 비율대로
    a, b = np.array((X(p[0]), Z(p[1]))), np.array((X(r[0]), Z(r[1]))); L = np.linalg.norm(b - a); c = (a + b) / 2; u = (b - a) / L; v = btex.b.SIGNS[k]; h = h or 1; w = min(w or h * v[0] / v[1], L * .94); h = w * v[1] / v[0]; sign(k, tuple(c - u * w / 2), tuple(c + u * w / 2), y, y + h, off)
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
E_S2 = SITE2.buffer(3); shapely.prepare(E_S2); _hill = unary_union([LineString([E1(*p) for p in ((-62, 400), (-58, 246), (18, 246), (36, 322), (96, 388), (180, 390), (400, 366), (470, 330), (536, 276))]).buffer(4), LY._edge.buffer(4)])
def wm(p):                                              # 옹벽 무늬: 2차 갈색 화강석, 1차 산 쪽 바위 쌓기, 1차 나머지 벽돌
    q = Point(p); return 'gwall' if E_S2.contains(q) else 'rough' if _hill.contains(q) else 'bwall'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('court', 'stair', 'pond', 'ring', 'bed')").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)")
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_src[_src.index('def strip('):_src.index('def flyover():')])
def bx(m, p, r, d, y0, y1, col=None, faces='nsewtb'):   # p→r(raw, 바깥에서 왼→오른) 앞면, 안쪽으로 d(raw) 두꺼운 상자
    a, b = np.array(p, float), np.array(r, float); f = Fr(*a, -atan2(b[1] - a[1], b[0] - a[0])); box3(m, f, 0, dist(a, b) / S, -d / S, 0, y0, y1, col, faces)
unit = lambda a, b: (np.array(b, float) - np.array(a, float)) / dist(a, b)
nrm = lambda u: np.array((-u[1], u[0]))
def portal(a, b, y0, top, h=2.5, lab='parking'):        # 지하주차장 굴: a→b 바깥에서 왼→오른
    a, b = np.array(a, float), np.array(b, float); u = unit(a, b); n = nrm(u); y, t = Y(y0), Y(top)
    bx('paint', a - n * 2.2, b - n * 2.2, .5, y - .1, y + h, '#111213'); [bx('paint', p - n * .1, p - n * .1 + u * .4, 2.4, y - .1, y + h, '#242628') for p in (a, b - u * .4)]; quad('asphalt', V3(a, y + .03), V3(b, y + .03), V3(b - n * 2.4, y + .03), V3(a - n * 2.4, y + .03))
    bx('gdark', a - u * 1.2, b + u * 1.2, 2.6, y + h, t + .3); [bx('gwall', p, p + u * 1.2, 2.4, y - .6, y + h) for p in (a - u * 1.2, b)]
    c0, c1 = a + u * 3 + n * .1, b - u * 3 + n * .1; _sign0(lab, (X(c0[0]), Z(c0[1])), (X(c1[0]), Z(c1[1])), y + h + .12, y + h + .12 + dist(c0, c1) / S * 90 / 420 * .9, .05); q = (a + u * 1.2 + n * 1.2, b - u * 1.2 + n * 1.2); _sign0('height', *[(X(p[0]), Z(p[1])) for p in q], y + h - .32, y + h - .02, .05)
def gatebar(p, u, y, w):                                 # 차단기
    p = np.array(p, float); y = Y(y); cyl('paint', X(p[0]), Z(p[1]), y, y + 1.1, .22, n=8, col='#eceae4'); cyl('paint', X(p[0]), Z(p[1]), y, y + .5, .3, n=8, col='#e2b21e'); u = np.array(u); bar('paint', V3(p, y + .95), V3(p + u * w, y + .95), .1, '#f0efe9'); [bar('paint', V3(p + u * w * k, y + .95), V3(p + u * w * (k + .12), y + .95), .112, '#d2392c') for k in (.2, .5, .8)]
def rail(P, h=None, m='bfence', hh=1.1, gaps=()):        # 난간(raw 꺾은선)
    Q = along(LineString(P), 3.4); run = []
    for p in Q + [None]:
        if p is None or any(dist(p, c) < r for c, r in gaps): 
            if len(run) > 1: fence(run, m, hh, None, None if h is None else [h] * len(run))
            run = []
        else: run.append(p)
STG = [((np.array(a) + b) / 2, w / 2 + 1.6) for a, b, w, h0, h1 in GR.STL] + [(np.array(b), w / 2 + 1.4) for a, b, w, h0, h1 in GR.STL] + [(np.array(a), w / 2 + 1.4) for a, b, w, h0, h1 in GR.STL]
def rims(S_, fm):                                        # 밖이 1.2 넘게 낮은 둘레에 난간, 산 쪽 옹벽 위에는 흰 울타리
    for g in geoms(S_):
        q0 = g.buffer(-.55, join_style=2); q0 = max(geoms(q0), key=lambda v: v.area); ex = LineString(g.exterior.coords); P = np.array(along(LineString(q0.exterior.coords), 3.6)); h = ys(P); q = [ex.interpolate(ex.project(Point(p))) for p in P]; o = np.array([(2 * c.x - p[0], 2 * c.y - p[1]) for c, p in zip(q, P)]); oh = outer(*(P + (o - P) * 1.6).T) + .45
        sk = np.array([any(dist(p, c) < r for c, r in STG + GAPS) for p in P]); low = (h - oh > 1.2) & ~sk; hi = (oh - h > 2.2) & ~sk; i = 0
        while i < len(P) - 1:
            for fl, up in ((low, 0), (hi, 1)):
                if fl[i] and fl[i + 1]:
                    j = i
                    while j < len(P) - 1 and fl[j + 1] and j - i < 7: j += 1
                    m, hh = ('wfence', 1.1) if up else fm(P[i:j + 1].mean(0)); R_ = [tuple(p) for p in P[i:j + 1]]; H_ = (oh if up else h)[i:j + 1]; fence(R_, m, hh, '#6d7a74' if m == 'signpanel' else None, H_)
                    if m == 'signpanel': fence(R_[::-1], m, hh, None, H_[::-1])
                    i = j - 1; break
            i += 1
T_ALL = []; TR = unary_union([ALLF.buffer(3.4), LY.GATEF, LY.CANP.buffer(1.5)] + [r.buf(1) for r in ROADS] + [r[1] for r in REG if r[0] not in ('lawn', 'bed')]).buffer(.6)
def plant(poly, n, kinds, gap=8, s=(.7, 1.0)):
    gap = max(gap, 14)                                    # 나무 규칙: 나무끼리 실제 약 9m
    poly = poly.difference(TR); 
    if poly.is_empty: return
    shapely.prepare(poly); b = poly.bounds; k = 0
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T_ALL): continue
        T_ALL.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
def rock(p, r, y=None):                                  # 조경석
    y = Y(gh(*p)) if y is None else y; n0 = len(G.get('leaf', ([],))[0]); blob(X(p[0]), y + r * .25, Z(p[1]), r, r * R0.uniform(.6, 1.1), r * R0.uniform(.7, 1.1), R0.choice(['#b9b6ae', '#a8a59e', '#c8c5bd', '#94918a']))
def bench(p, a=0):
    f = Fr(*p, a); y = YG(*p); box3('wood', f, -.9, .9, -.25, .25, y + .4, y + .47, None, 'nsewtb'); [box3('paint', f, x - .05, x + .05, -.22, .22, y, y + .4, '#3b3d3f') for x in (-.7, .7)]; box3('wood', f, -.9, .9, -.3, -.25, y + .6, y + .9, None, 'nsewtb')
def pavil(p, a=0):
    f = Fr(*p, a); y = YG(*p); [cyl('paint', *f(i, j, 0)[::2], y - .4, y + 2.6, .11, n=6, col='#5a4436', cap=False) for i in (-1.8, 1.8) for j in (-1.8, 1.8)]; T_ = f(0, 0, y + 3.8); Q = [f(i, j, y + 2.55) for i, j in ((-2.7, 2.7), (2.7, 2.7), (2.7, -2.7), (-2.7, -2.7))]
    for i in range(4): tri('paint', Q[i], Q[(i + 1) % 4], T_, ((0, 0),) * 3, '#6a4c3b'); tri('paint', Q[(i + 1) % 4], Q[i], T_, ((0, 0),) * 3, '#54392c')
    box3('wood', f, -1.7, 1.7, -1.7, 1.7, y + .3, y + .42, None, 'nsewt')
def srails(sel):
    for a, b, w, h0, h1 in GR.STL:
        if not sel(a): continue
        a, b = np.array(a), np.array(b); v = nrm(unit(a, b)); k = max(2, round(dist(a, b) / 3)); ss = (-1, 1) if w < 12 else (-1, 0, 1)
        for s in ss: fence([tuple(a + (b - a) * i / k + v * s * w / 2 * .97) for i in range(k + 1)], 'bfence', 1.0, None, [h0 + (h1 - h0) * i / k for i in range(k + 1)])
def stallrow(a, b, side, n_car=.45):                      # 주차 칸 줄(raw)
    a, b = np.array(a, float), np.array(b, float); u = unit(a, b); v = nrm(u) * side; w, l = 2.5 * S, 5 * S
    for i in range(int(dist(a, b) // w)):
        q = [a + u * i * w, a + u * (i + 1) * w, a + u * (i + 1) * w + v * l, a + u * i * w + v * l]
        if ALLF.buffer(.8).intersects(Polygon(q)) or not SITE.contains(Polygon(q)): continue
        Q = [V3(t, Y(h) + .05) for t, h in zip(q, ys(q))]; uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
        if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) > 0: Q, uv = Q[::-1], uv[::-1]
        quad('park', *Q, uv)
        if R0.random() < n_car: c = (q[0] + q[2]) / 2; car(c[0], c[1], atan2(v[1], v[0]) + (pi if R0.random() < .5 else 0))
def shopbay(a, b, y0, y1, tex, off=.1):
    a, b = np.array(a), np.array(b); n = nrm(unit(a, b)) * off * S; w = dist(a, b) / S; r = max(1, round(w / 4)); quad(tex, V3(a + n, y0), V3(b + n, y0), V3(b + n, y1), V3(a + n, y1), ((0, 1), (r, 1), (r, 0), (0, 0)) if tex.startswith('shop') else None)
LOGO = json.load(open(os.path.join(HERE, 'logos.json')))
def logos(ks, sg, pick):                                 # 동 옆벽 위쪽 로고판(간판 GLB): 동 번호 위
    for k in ks:
        if not LOGO[str(k)]: print('옆벽 없음', k); continue
        x, z, nx, nz, w, H, n = LOGO[str(k)][pick.get(k, 0)]; d = DONG[k]; q = SB / S; cx, cz = X(d['c'][0]) + x * q, Z(d['c'][1]) + z * q; w *= q * .8; h = w * 300 / 520; top = Y(d['h']) + (H - .7) * q; t = (-nz * -1, nx * -1); t = (nz, -nx); a, b_ = (cx - t[0] * w / 2, cz - t[1] * w / 2), (cx + t[0] * w / 2, cz + t[1] * w / 2); sign(sg, a, b_, top - h, top, .12 * q + .05)
GAPS = []; REGA = list(REG)
def part(site): s = site.buffer(.5); shapely.prepare(s); return [r for r in REGA if s.contains(r[1].representative_point())]
# ════════ 1차 ════════
REG = part(SITE1); GAPS = [(np.array(PZ), 12), (LY.G1P, 15), ((15, 1665), 27)]
ground(); rims(SITE1, lambda p: ('signpanel', 2.6) if min(l.distance(Point(p)) - h for l, h in KEEP[:3]) < 4 else ('bfence', 1.1))
# 정문 문주·경비실·차단기는 따로 놓는 GLB(place_서울숲푸르지오1차정문)
def canopy(p, ang, L=9, w=6.2, y=None):                   # 지하주차장 입구: 벽돌 옆벽 + 파란 아치 덮개. ang = 들어가는 방향
    f = Fr(*p, -ang); y = YG(*p) if y is None else Y(y); N_ = 8; h0 = 1.5; R1 = w / 2; rise = 1.9; P = [(-R1 * cos(pi * i / N_), h0 + rise * sin(pi * i / N_)) for i in range(N_ + 1)]
    for b in (-R1, R1): box3('bwall', f, 0, L, b - .18, b + .18, y - 1, y + h0)
    for i in range(N_):
        (b0, h_0), (b1, h_1) = P[i], P[i + 1]; q = [f(0, b0, y + h_0), f(L, b0, y + h_0), f(L, b1, y + h_1), f(0, b1, y + h_1)]; W_ = L / 2.4; uv = ((0, i / 4), (W_, i / 4), (W_, (i + 1) / 4), (0, (i + 1) / 4)); quad('signblue', *q, uv); quad('signblue', *q[::-1], uv[::-1]); bar('paint', f(-.05, b0, y + h_0), f(-.05, b1, y + h_1), .16, '#e9ecec'); tri('paint', f(L, b0, y + h_0), f(L, 0, y + h0), f(L, b1, y + h_1), ((0, 0),) * 3, '#2a3f52')
    box3('paint', f, L * .45, L, -R1, R1, y - 1, y + 2.35, '#141618', 'w'); quad('asphalt', f(0, R1, y + .05), f(L * .45, R1, y + .05), f(L * .45, -R1, y + .05), f(0, -R1, y + .05)); box3('paint', f, L * .4, L * .45, -R1, R1, y + 2.0, y + 2.6, '#1d2124', 'w'); a, b = f(L * .4, -R1 * .8, 0), f(L * .4, R1 * .8, 0); _sign0('inout', (a[0], a[2]), (b[0], b[2]), y + 2.03, y + 2.55, .04)
    a, b = f(-.1, -R1 * .55, 0), f(-.1, R1 * .55, 0); wd = R1 * 1.1; sign('canopy', (a[0], a[2]), (b[0], b[2]), y + h0 + rise + .1, y + h0 + rise + .1 + wd * 120 / 620, .05)
canopy(LY.CAN1, LY.CANA, LY.CANL); canopy(E1(408, 517), pi, 5.5); canopy(E1(134, 790), pi / 2, 7)
# 1차 상가동: shops.py
exec(open(os.path.join(HERE, 'shops.py'), encoding='utf8').read())
mall1()
# 놀이터·연못·나무다리·테니스장·바위 정원
slide(*E1(657, 760), .6); slide(*E1(219, 884), 2.2, '#3f9a5a', '#c84a3a'); slide(*E1(586, 462), .2); swing(*E1(600, 484), 0); swing(*E1(670, 776), .5)
for r in REGA:
    if r[0] == 'play': fence(along(LineString(r[1].exterior.coords), 3), 'wfence', .6, None)
_pc = np.array(E1(630, 725)); ring = LineString(Point(_pc).buffer(8.4).exterior.coords); [rock(ring.interpolate(i * ring.length / 26).coords[0], R0.uniform(.35, .8)) for i in range(26)]; f = Fr(*_pc, .4); y = YG(*(_pc + (9, 0))) + .1
for i in range(8): a0, a1 = -4.6 + i * 1.15, -4.6 + (i + 1) * 1.15; z0, z1 = [y + .9 * (1 - (v / 4.6) ** 2) for v in (a0, a1)]; quad('wood', f(a0, .8, z0), f(a1, .8, z1), f(a1, -.8, z1), f(a0, -.8, z0)); [bar('paint', f(a0, s, z0 + .85), f(a1, s, z1 + .85), .08, '#8a4f35') or bar('paint', f(a0, s, z0 - .1), f(a0, s, z0 + .9), .07, '#8a4f35') for s in (-.8, .8)]
q = LineString([E1(*p) for p in ((40, 398), (120, 398), (180, 393), (300, 380), (400, 372))]); [rock((lambda p: (p.x + R0.uniform(-2, 2), p.y + R0.uniform(-2.4, 1)))(q.interpolate(R0.random(), normalized=True)), R0.uniform(.5, 1.5)) for _ in range(60)]
q = LineString([E1(*p) for p in ((-36, 810), (22, 810), (22, 860), (-36, 860), (-36, 810))]); _ty = h1(gha, E1(-6, 836)); fence([(x, z) for x, z in along(q, 4)], 'bfence', 2.6, '#3d423f', [_ty] * (len(along(q, 4))))
for x in (-20, 6): a, b = np.array(E1(x - 9, 816)), np.array(E1(x + 9, 854)); q = [(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])]; [bar('paint', V3(q[i], Y(_ty) + .04), V3(q[(i + 1) % 4], Y(_ty) + .04), .07, '#f2f2ee') for i in range(4)]; bar('paint', V3((a[0], (a[1] + b[1]) / 2), Y(_ty) + .5), V3((b[0], (a[1] + b[1]) / 2), Y(_ty) + .5), .06, '#e9eae6')
stallrow(E1(398, 800), E1(398, 876), 1); stallrow(E1(352, 812), E1(352, 876), -1); stallrow(E1(280, 566), E1(280, 636), 1); stallrow(E1(406, 446), E1(406, 506), 1); stallrow(E1(126, 524), E1(126, 686), 1, .5)
pavil(E1(640, 795)); pavil(E1(300, 872)); [bench(E1(*p), a) for p, a in (((612, 700), 0), ((590, 496), 0), ((640, 790), .5), ((240, 868), 0), ((560, 170), 0))]
_lp = lamp; lamp = lambda x, z, *k: None if LY.GATEF.union(LY.CANP.buffer(3)).contains(Point(x, z)) else _lp(x, z, *k)
for r in INR: [lamp(*(lambda p, t: (p.x + t[1] * (r.w / 2 + r.sw + 1), p.y - t[0] * (r.w / 2 + r.sw + 1)))(r.line.interpolate(d), unit(r.line.interpolate(d - 1).coords[0], r.line.interpolate(d + 1).coords[0]))) for d in np.arange(14, r.L - 8, 34)]
I = SITE1.buffer(-2.6); plant(I.intersection(KEEPB.buffer(16)), 20, ['pine', 'pine', 'round'], 9); plant(I, 150, ['round', 'round', 'pine', 'pine', 'ginkgo', 'ginkgo', 'round', 'pine', 'maple'], 11)
_ed = [LineString(g.buffer(-1.9).exterior.coords) for g in BL1 if g.buffer(-1.9).geom_type == 'Polygon']; [bush(*p, R0.uniform(.6, .9), R0.choice(['#5f8a3c', '#6d9a43', '#c05a86', '#4f7a38'])) for l in _ed for p in along(l, 7) if not TR.contains(Point(p))]
# 금호로 삼거리 모퉁이: 길과 단지 사이에 남는 세모 땅을 보도블록으로 메운다
_fl = Polygon([(46, 1636), (92, 1634), (114, 1641), (106, 1667), (96, 1698), (86, 1724), (54, 1738), (18, 1736), (18, 1696), (16, 1686), (30, 1660)]).buffer(-.3).difference(unary_union([R_P.line.buffer(R_P.w / 2 + .2), R_KH.line.buffer(R_KH.w / 2 + .2), LY._RNW.buffer(4.4), LY._RM.buffer(16), LineString([(-11, 1754.7), (8.3, 1738.9), (29.9, 1726.7), (54, 1719), (76, 1709)]).buffer(6.5), SITE.buffer(.02), box(67.8, 1600, 200, 1800), LineString([(67.8, 1654), (69, 1682), (76, 1709)]).buffer(11.5)]))
for q in geoms(_fl.buffer(-.2).buffer(.2), 3): V, T = earcut(q); [tri('paver', *[V3(V[i], Y(-43.5) + .05) for i in (t if (V[t[1]][0] - V[t[0]][0]) * (V[t[2]][1] - V[t[0]][1]) - (V[t[1]][1] - V[t[0]][1]) * (V[t[2]][0] - V[t[0]][0]) < 0 else t[::-1])], [(V[i][0] / 5, V[i][1] / 5) for i in t]) for t in T]; print('모퉁이', round(q.area), [round(v) for v in q.bounds])
save(os.path.join(OUTD, 'danji1.glb'), 'SeoulForestPrugio1'); G.clear()
# ════════ 2차 ════════
REG = part(SITE2); _ga = np.array((2.2, 1634)); GAPS = [(_ga, 15), (np.array(N(1100, 540)), 13)]
ground(); rims(SITE2, lambda p: ('wfence', 1.1) if R_KH.line.distance(Point(p)) < 24 else ('bfence', 1.1)); srails(lambda a: SITE2.buffer(6).contains(Point(a)))
_w = LineString([D(806, -120), D(806, 388)]); rail([(x - .5, z) for x, z in _w.coords], None, 'bfence', 1.1, [(c, r) for c, r in STG])
portal((-4.5, 1601.4), (9.3, 1601.4), GR.GY, PE); [rail([(x, z) for z in np.arange(1601, z1, 3)], None, 'bfence', 1.1) for x, z1 in ((-5.4, 1618), (10.2, 1624))]; portal(N(1034, 541), N(1052, 559), GR.G3, PE) if nrm(unit(N(1034, 541), N(1052, 559))) @ (np.array(N(1090, 510)) - N(1043, 550)) > 0 else portal(N(1052, 559), N(1034, 541), GR.G3, PE)
# 2차 정문 문주도 따로 놓는 GLB(place_서울숲푸르지오2차정문)
# 금호로 상가: 단(아파트 마당)이 금호로 쪽으로 드러난 한 층
KL_ = R_KH.line; at = lambda s: np.array(KL_.interpolate(s).coords[0]) + KN_(s) * 20.42
def KN_(s): a, b = [np.array(KL_.interpolate(np.clip(s + e, 0, KL_.length)).coords[0]) for e in (-1, 1)]; v = nrm(unit(a, b)); return v if v[0] < 0 else -v
TOP = Y(PE); row2(at, KN_, LY.SH0, LY.SH1, TOP)
# 새행복교회(2층), 어린이집 간판, 놀이터·족구장
cp = list(shapely.geometry.polygon.orient(GR.CHURCH, 1).exterior.coords)[:-1]; m = GR.CHURCH.centroid; cp = cp if nrm(unit(cp[0], cp[1])) @ (np.array(cp[0]) - (m.x, m.y)) > 0 else cp[::-1]; y = Y(GR.CH_)
for i in range(len(cp)):
    a, b = np.array(cp[i]), np.array(cp[(i + 1) % len(cp)]); u = unit(a, b); wl = dist(a, b); bx('white', a, b, 1, y - 1, y + 7.2, None); k = max(1, round(wl / 9)); [shopbay(a + u * (wl * t / k + 1), a + u * (wl * (t + 1) / k - 1), y + j * 3.4 + .9, y + j * 3.4 + 2.7, 'gwin', .05) for t in range(k) for j in (0, 1)]; bx('paint', a + nrm(u) * .3, b + nrm(u) * .3, .6, y + 7.2, y + 7.7, '#8f979c')
V, T = earcut(GR.CHURCH); [tri('conc', *[V3(V[i], y + 7.25) for i in (t if (V[t[1]][0] - V[t[0]][0]) * (V[t[2]][1] - V[t[0]][1]) - (V[t[1]][1] - V[t[0]][1]) * (V[t[2]][0] - V[t[0]][0]) < 0 else t[::-1])], [(V[i][0] / 9, V[i][1] / 9) for i in t]) for t in T]
e = max(((np.array(cp[i]), np.array(cp[(i + 1) % len(cp)])) for i in range(len(cp))), key=lambda e: nrm(unit(*e))[1] * 1 + dist(*e) * .001); signa('church', *e, y + 5.9, .9, .1); x, z = X(m.x), Z(m.y); bar('paint', (x, y + 7.2, z), (x, y + 11.5, z), .18, '#d9dcdf'); bar('paint', (x - 1, y + 10.3, z), (x + 1, y + 10.3, z), .18, '#d9dcdf')
q = [N(*p) for p in ((980, 775), (1030, 720), (1068, 755), (1015, 805))]; q = q + [q[0]]; fence(along(LineString(q), 4), 'bfence', 2.8, '#3c5a46', [PE] * len(along(LineString(q), 4))); m = [(np.array(q[i]) + q[i + 1]) / 2 for i in range(4)]; [bar('paint', V3(a, Y(PE) + .05), V3(b, Y(PE) + .05), .08, '#eef0ea') for a, b in zip([np.array(p) * .92 + np.mean(q[:4], 0) * .08 for p in q[:4]], [np.array(p) * .92 + np.mean(q[:4], 0) * .08 for p in q[1:]])]; bar('paint', V3(m[0], Y(PE) + 1), V3(m[2], Y(PE) + 1), .06, '#dfe2dd') if 0 else bar('paint', V3(m[1], Y(PE) + .05), V3(m[3], Y(PE) + .05), .08, '#eef0ea')
slide(*D(888, 196), .3, '#d8632f', '#6b3a2a', '#c9a13a'); swing(*D(912, 182), .9); slide(*N(668, 410), 1, '#3f8fb0', '#2f9a66'); slide(*N(884, 280), 0); [bench(D(*p), a) for p, a in (((822, 0), pi / 2), ((822, 120), pi / 2), ((822, 260), pi / 2), ((940, 250), 0))]; pavil(D(880, 300)); pavil(N(700, 440) if 0 else N(806, 362)); pavil(D(776, 60))
a, b = N(606, 470), N(628, 470); c = np.array(N(612, 448)); f = Fr(*c, .3); y = YG(*c); box3('wood', f, -1.9, 1.9, -.08, .08, y + .5, y + 1.6, None, 'nsewt'); q0, q1 = f(-1.8, .1, 0), f(1.8, .1, 0); _sign0('parkn', (q0[0], q0[2]), (q1[0], q1[2]), y + .57, y + 1.53, .03)
for s in (D(836, -30), D(842, 40), D(838, 86)): [rock((s[0] + R0.uniform(-3, 3), s[1] + R0.uniform(-5, 5)), R0.uniform(.3, .6)) for _ in range(6)]
for p in [D(824, y) for y in range(-130, 350, 62)] + [D(782, y) for y in range(-190, 400, 84)] + [N(600, 420), N(700, 372), N(800, 420)]: lamp(*p)
I = SITE2.buffer(-2.6); plant(EZ.intersection(I).intersection(R_KH.line.buffer(32)), 18, ['round', 'pine'], 8, (.6, .8)); plant(PARKZ.intersection(I), 44, ['round', 'round', 'pine', 'pine', 'ginkgo', 'ginkgo', 'maple'], 9); plant(WZ.intersection(I), 40, ['round', 'pine', 'round', 'pine', 'ginkgo', 'round', 'maple'], 10); plant(EZ.intersection(I), 46, ['round', 'pine', 'round', 'pine', 'ginkgo', 'round', 'maple'], 10, (.6, .9))
_ed = [LineString(g.buffer(-1.9).exterior.coords) for g in BL2 if g.buffer(-1.9).geom_type == 'Polygon']; [bush(*p, R0.uniform(.6, .9)) for l in _ed for p in along(l, 7) if not TR.contains(Point(p)) and R_KH.line.distance(Point(p)) > 24 and SX.distance(Point(p)) > 36]
save(os.path.join(OUTD, 'danji2.glb'), 'SeoulForestPrugio2'); G.clear()
# ════════ 달맞이근린공원 ════════
ow = lambda x, z: outer(x, z); gy = lambda p: Y(h1(outer, p)); YG = lambda x, z: gy((x, z)); kit.YG = YG; kit.gh = lambda x, z: h1(outer, (x, z)); gh = kit.gh
for q in PATHS:                                          # 가파른 데는 나무 계단, 완만한 데는 흙길 + 밧줄 난간
    L = q.L; d = 4 if q.name != '능선길' else 1; run = []
    while d < L - 1:
        sl = abs(float(q.f(min(L, d + 2.4)) - q.f(d))) / 2.4; stp = 1.5 if sl > .17 else 3
        e = min(L, d + stp); a, b = [np.array(q.line.interpolate(v).coords[0]) for v in (d, e)]; u = unit(a, b); n = nrm(u) * q.w / 2; ha, hb = float(q.f(d)), float(q.f(e))
        if sl > .17:
            h = max(ha, hb); P = [V3(a - n, Y(h) + .14), V3(a + n, Y(h) + .14), V3(b + n, Y(h) + .14), V3(b - n, Y(h) + .14)]; quad('wood', P[1], P[2], P[3], P[0]); [quad('paint', (p[0], p[1] - .55, p[2]), (r[0], r[1] - .55, r[2]), r, p, None, '#5b4231') or quad('paint', (r[0], r[1] - .55, r[2]), (p[0], p[1] - .55, p[2]), p, r, None, '#5b4231') for p, r in ((P[0], P[1]), (P[2], P[3]), (P[1], P[2]), (P[3], P[0]))]; run.append((a, b, n, h)); 
        else: quad('path', V3(a + n, Y(ha) + .1), V3(b + n, Y(hb) + .1), V3(b - n, Y(hb) + .1), V3(a - n, Y(ha) + .1))
        if int(d / 9) != int(e / 9): [bar('paint', V3(a + n * s * 1.12, Y(ha) - .3), V3(a + n * s * 1.12, Y(ha) + 1.0), .11, '#6b4c36') for s in (-1, 1)]
        d = e
    for s in (-1, 1): R_ = along(q.line.parallel_offset(q.w / 2 * 1.12, 'left' if s < 0 else 'right'), 9); [bar('paint', V3(a, gy(a) + .95), V3(b, gy(b) + .95), .05, '#c9b48a') for a, b in zip(R_, R_[1:]) if dist(a, CLR) > 15 and dist(a, ENT) > 9]
def disc(c, r, m, n=28, dy=.12, col=None):
    for i in range(n): a, b = [(c[0] + r * cos(t), c[1] + r * sin(t)) for t in (2 * pi * i / n, 2 * pi * (i + 1) / n)]; P = [V3(c, gy(c) + dy), V3(b, gy(b) + dy), V3(a, gy(a) + dy)]; tri(m, *P, [(p[0] / 5, p[2] / 5) for p in P], col)
disc(CLR, 14.5, 'clay'); disc(ENT, 8.2, 'gran'); disc(PX, 4.2, 'path', 16)
# 강 쪽 전망 데크
w = np.array((.62, .78)); w /= np.hypot(*w); t = nrm(w); c = np.array(CLR) + w * 15.5; yd = Y(CLH) + .35; f = Fr(*c, -atan2(w[1], w[0])); box3('wood', f, -3.4, 4.6, -5.5, 5.5, yd - .2, yd, None, 'nsewtb'); [bar('paint', f(a, b, yd - .2), f(a, b, gy((lambda q: (q[0] * S + OX, q[2] * S + OZ))(f(a, b, 0))) - .6), .22, '#5b4231') for a in (-2.8, .8, 4.2) for b in (-5, 0, 5)]
q = [f(-3.3, 5.4, 0), f(4.5, 5.4, 0), f(4.5, -5.4, 0), f(-3.3, -5.4, 0)]; q = [(p[0] * S + OX, p[2] * S + OZ) for p in q]; P = along(LineString(q), 3); fence(P, 'bfence', 1.1, '#3a3d3f', [yd * S] * len(P)); [box3('wood', f, a - .2, a + .2, -1.2, 1.2, yd + .4, yd + .47, None, 'nsewtb') for a in (1, 2.6)]
p = f(3.6, 0, 0); cyl('paint', p[0], p[2], yd, yd + 1.1, .09, n=6, col='#3d4f63'); bar('paint', (p[0] - .3, yd + 1.3, p[2] - .3), (p[0] + .4, yd + 1.2, p[2] + .4), .2, '#3d6f9a')
# 운동기구·정자·의자·안내판·바위
cx, cz = CLR; pavil((cx - 7, cz - 6), .3); [bench((cx + a, cz + b), r) for a, b, r in ((9, -6, .8), (-10, 4, -1.2), (4, -11, 0))]; bench((PX[0] - 5, PX[1]), pi / 2); bench((ENT[0] - 4, ENT[1] - 4), .7)
def gym(p, k):
    x, z = X(p[0]), Z(p[1]); y = gy(p)
    if k == 0: [cyl('paint', x + s, z, y, y + 2.3, .06, n=6, col='#2f6fb0') for s in (-.9, .9)]; bar('paint', (x - .9, y + 2.25, z), (x + .9, y + 2.25, z), .06, '#d8dcdd')
    elif k == 1: cyl('paint', x, z, y, y + 1.5, .08, n=6, col='#e0a02c'); [bar('paint', (x, y + 1.4, z), (x + s * .6, y + 1.3, z), .06, '#2f6fb0') for s in (-1, 1)]; cyl('paint', x, z, y + .12, y + .2, .5, n=10, col='#3a3d3f')
    else: box3('paint', Fr(*p, .6), -1.1, 1.1, -.3, .3, y + .42, y + .5, '#2f8f6c', 'nsewtb'); [box3('paint', Fr(*p, .6), s - .05, s + .05, -.25, .25, y, y + .42, '#3a3d3f') for s in (-.9, .9)]
for i, (a, b) in enumerate(((2, 6), (5, 3), (-2, 9), (-5, 6), (8, 0), (-9, -1))): gym((cx + a, cz + b), i % 3)
def board(p, a, name=0): f = Fr(*p, a); y = gy(p); [cyl('paint', *f(s, 0, 0)[::2], y - .3, y + 1.9, .07, n=6, col='#5b4231') for s in (-.9, .9)]; box3('wood', f, -1.1, 1.1, -.06, .06, y + .8, y + 1.8, None, 'nsewtb'); q0, q1 = f(-1, .07, 0), f(1, .07, 0); _sign0('moon', (q0[0], q0[2]), (q1[0], q1[2]), y + 1.05, y + 1.58, .02)
board((ENT[0] - 3, ENT[1] - 5), .6); board((CLR[0] + 2, CLR[1] - 13), 0); board(M_(1246, 352), .2)
[rock((ENT[0] + cos(t) * R0.uniform(8, 10.5), ENT[1] + sin(t) * R0.uniform(8, 10.5)), R0.uniform(.5, 1.4), gy((ENT[0] + cos(t) * 9, ENT[1] + sin(t) * 9))) for t in np.linspace(radians(150), radians(330), 22)]
_pk = PARK.buffer(-6).difference(unary_union([q.line.buffer(5) for q in PATHS] + [Point(CLR).buffer(18), Point(ENT).buffer(12), Point(np.array(CLR) + w * 20).buffer(16)])); T_ALL = []
def plantp(g, n, kinds, gap, s):
    gap = max(gap, 14)
    shapely.prepare(g); b = g.bounds; k = 0
    for _ in range(n * 40):
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if k >= n: break
        if shapely.contains_xy(g, *p) and all(dist(p, q) > gap for q in T_ALL): T_ALL.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
_bare = Polygon([M_(*p) for p in ((1310, 590), (1390, 590), (1440, 640), (1420, 720), (1360, 745), (1320, 690))]).buffer(-14).buffer(14); plantp(_pk.difference(_bare).intersection(unary_union([q.line.buffer(24) for q in PATHS])), 110, ['round', 'round', 'pine', 'pine', 'round', 'ginkgo', 'round', 'maple'], 10, (.8, 1.15))
for q in cells(_bare.buffer(3).buffer(-3), 4):            # 나무 없는 맨땅 비탈
    V, T = earcut(q); h = outer(V[:, 0], V[:, 1]); [tri('path', *(lambda P: P)([V3(V[i], Y(h[i]) + .1) for i in (t if (V[t[1]][0] - V[t[0]][0]) * (V[t[2]][1] - V[t[0]][1]) - (V[t[1]][1] - V[t[0]][1]) * (V[t[2]][0] - V[t[0]][0]) < 0 else t[::-1])]), [(V[i][0] / 7, V[i][1] / 7) for i in t]) for t in T]
for i in range(30): a = np.array(_bare.centroid.coords[0]) + (R0.uniform(-24, 24), R0.uniform(-34, 34)); _bare.contains(Point(a)) and bush(*a, R0.uniform(.4, .8), R0.choice(['#9a9a58', '#7f8f4a', '#b0a468']))
save(os.path.join(OUTD, 'park.glb'), 'DalmajiPark'); G.clear()
def shift(path, p0):                                     # 장소 원점을 p0(raw)로 옮긴다: 뿌리 노드만 민다
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); J['nodes'][0]['translation'] = [(OX - p0[0]) / S, 0, (OZ - p0[1]) / S]; j = json.dumps(J, ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 20 + len(j) + len(r)) + struct.pack('<I4s', len(j), b'JSON') + j + r)
[shift(os.path.join(OUTD, f + '.glb'), p) for f, p in (('danji1', LY.D1O), ('danji2', LY.D2O), ('park', LY.PO))]
# ════════ 간판 ════════
logos((101, 103, 105, 104, 117), 'logo1', {}); logos((201, 202, 204, 208, 212), 'logo2', {})
d = DONG[118]; p = [d['kidp'].exterior.coords[i] for i in (0, 1, 2, 3)]; q = sorted(p, key=lambda v: -v[1])[:2]; q = sorted(q); signa('kid1', q[0], q[1], Y(d['h']) + 5.0 * SB / S, .75, .3); d = DONG[204]; e = np.array(D(884, -55)), np.array(D(925, -14)); signa('kid2', e[0] + (0, 0), e[1], Y(PE) + 2.9, .8, 1.0)
SLOT = {}
for k, x, y, z, w, h, nx, nz in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=next(n for n, v in SHOPN.items() if k in v), cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
SLOT = dict(sorted(SLOT.items(), key=lambda t: [list(SHOPN).index(t[1]['shop']), SHOPN[t[1]['shop']].index(t[0])])); save(os.path.join(OUTD, 'signs.glb'), 'SeoulForestPrugioSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), [k for k in btex.SHOPC if k not in SLOT])

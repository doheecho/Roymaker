# 바닥·길·주차장·운동장·하늘못·옹벽·시설과 나무
from arch import *
import tex
CL = lambda P, k=2: [tuple(p) for p in smoothline(P, k)]
bufl = lambda P, w, c=2: LineString(P).buffer(w / 2, cap_style=c, join_style=1)
# ── 건물 밑동(바닥을 깔지 않을 곳) ──
BIDS = [i for i, w in OSM.items() if 'building' in w['t'] or 'building:part' in w['t']]; BLD = U([O(i).buffer(-.2) for i in BIDS if i not in (224705928, 989256445, 989256446, 989256440, 224705100, 1216686497, 618116467, 224707149)] + [PG([(-235, -60), (-212.5, -60.7), (-212.5, -48), (-235, -47)]), PG([(-232, -47), (-215, -47), (-215, -24), (-231, -23)]), bx(fC, 620, 1135, 602, 903), bx(fB, 917, 1090, 102, 312).difference(bx(fB, 961, 1029, 90, 162)), bx(fB, 342, 456, 492, 680), bx(fB, 285, 500, 328, 490), bx(fB, 272, 455, 200, 328), bx(fB, 464, 520, 112, 300), bx(fE, 142, 252, 463, 550), bx(fE, 130, 184, 136, 272)])
# ── 찻길 ──
WD = {224705979: 7., 495453591: 7.6, 495453589: 6.8, 1216407045: 7.6, 1216407056: 6.6, 224706003: 6.6, 941648195: 6.6, 183521111: 11.5, 1270741264: 6, 1270741265: 6, 1270741266: 6, 1270741267: 6, 1270741579: 6, 1270741580: 6, 1270741581: 6, 1270741582: 6, 1270741583: 6}
NOT = {1270741260, 1272624589, 1272624590, 1272624591, 495611134, 1065109002, 1065109017, 1479120181, 1479120183, 1270741255, 1270741256, 495611128, 1216407048, 1216407047, 495453590}
SRV = {i: L_(i) for i, w in OSM.items() if w['t'].get('highway') == 'service' and i not in NOT or i == 183521111}
_cut = LineString(RING2).buffer(4.2, cap_style=2)
ROAD = U([bufl(P, WD.get(i, 5.6), 1).difference(_cut) if i == 224705979 else bufl(P, WD.get(i, 5.6), 1) for i, P in SRV.items()] + [bufl(RING2, 4.6)] + [bufl([(189, -180), (182, -168), (176, -156)], 6, 1), bufl([(-43.5, -152), (-64, -140)], 5)])
PARK = U([O(i) for i in (224704941, 224705871, 224705872, 224705873, 224705874, 495453592, 694323550, 1270741269, 495622930)] + [PG(fC((215, 300), (400, 290), (440, 365), (215, 365))), PG(fE((280, 150), (440, 95), (440, 385), (290, 400))), bx(fD, 1095, 1190, 490, 690), PG(fF((270, 215), (435, 225), (435, 262), (300, 275), (295, 385), (262, 385))), bx(fE, 430, 545, 805, 895), bx(fD, 607, 690, 388, 540), bx(fD, 25, 130, 600, 720), bx(fH, 455, 500, 300, 410), PG(fH((590, 180), (700, 200), (690, 250), (590, 240)))])
ASPH = U([ROAD, PARK]).buffer(.6).buffer(-.6).intersection(SITE).difference(BLD).simplify(.06)
ISLE = Point(*O(941648196).centroid.coords[0]).buffer(4.6, 12); ISLE2 = ISLE.buffer(1.7)
# ── 마당·보행로 ──
GATEP = PG(fC((345, 170), (375, 120), (480, 60), (560, 25), (640, -5), (668, 0), (668, 185), (600, 195), (575, 250), (572, 330), (455, 333), (440, 290), (400, 230)))
NGATE = PG(fB((175, 750), (305, 738), (318, 700), (335, 672), (500, 660), (560, 668), (470, 712), (330, 772), (250, 766), (175, 792)))
EASTW = PG([(-264, 6), (-252.5, 6), (-247.3, -95), (-250, -98.5), (-266, -98.5)])
MPLZ = U([PG(fB((700, 430), (935, 425), (1090, 315), (1100, 330), (1080, 372), (960, 455), (850, 540), (735, 612), (695, 580), (690, 520))), PG(fB((590, 300), (640, 300), (640, 420), (600, 560), (640, 620), (700, 600), (690, 545), (640, 545), (628, 430))), bx(fB, 735, 930, 425, 470)])
YARD = PG(fB((560, 236), (915, 236), (915, 358), (600, 330), (560, 300)))
MAIN = U([bufl(CL([(-118, -47), (-90, -50), (-60, -47), (-33, -43.5), (40, -42), (120, -42), (196, -43.5), (222, -44)]), 11), bufl(CL([(-286, 40), (-262, 20), (-236, 9), (-190, -14), (-150, -36), (-118, -47)]), 5.4)])
HQP = U([O(224705468).buffer(1), O(495453593), PG(fD((338, 592), (612, 560), (620, 700), (522, 700), (530, 838), (440, 838), (440, 702), (345, 702)))])
COB = PG(fD((440, 604), (500, 602), (522, 830), (448, 832)))
AV1 = bx(fE, 757, 852, 438, 782); EW = bufl([(50, 44), (89, 44.5), (150, 47.5), (216, 52)], 7); NS = bufl([(155, -40), (152, -5), (149.5, 47), (134, 92), (122, 124)], 6.4)
C21P = bx(fE, 298, 384, 438, 640); HER = U([O(224704349).buffer(7), O(224705272).buffer(6), bx(fC, 1090, 1142, 240, 475), PG(fC((465, 335), (580, 335), (580, 430), (620, 480), (600, 500), (530, 400), (465, 372)))]).buffer(2).buffer(-2); STRIP = bufl(CL([(-240, 65.5), (-201, 66), (-140, 66), (-100, 68), (-76, 72)]), 7)
LIBP = PG(fH((40, 300), (62, 352), (120, 372), (200, 388), (285, 412), (300, 445), (270, 450), (215, 418), (130, 400), (55, 378), (28, 330))); DORMP = PG(fH((300, 640), (345, 545), (400, 440), (470, 430), (470, 560), (440, 610), (400, 620), (330, 660)))
JAJU = [bx(fE, 534, 735, 165, 258), PG(fE((508, 335), (790, 342), (786, 410), (512, 400))), bx(fE, 818, 934, 205, 250)]; POND = O(224704568); STAGE = PG([(fF((925, 842))[0][0] + 13.5 * cos(a), fF((925, 842))[0][1] + 13.5 * sin(a)) for a in np.linspace(.1, 3.3, 16)] + fF((880, 800), (985, 795))); AMP = fG((905, 112))[0]; AFAN = PG([AMP] + [(AMP[0] + 47 * cos(a), AMP[1] + 47 * sin(a)) for a in np.linspace(-.02, 1.02, 14)])
GARD = [bufl(CL(fF((1003, 592), (965, 625), (1000, 660), (1055, 645), (1040, 590), (1003, 592))), 2.6), bufl(CL(fF((1050, 640), (1068, 680), (1040, 720), (1050, 785))), 2.4), bufl(CL(fF((895, 640), (930, 670), (965, 715))), 2.6), bufl(CL(fF((970, 480), (1000, 590))), 2.2)]
PLAZ = U([GATEP, NGATE, EASTW, MPLZ, YARD, MAIN, HQP, COB, AV1, EW, NS, C21P, HER, STRIP, LIBP, DORMP, STAGE] + GARD)
FOOT = U([bufl(w['m'], 2.8) for i, w in OSM.items() if w['t'].get('highway') in ('footway', 'pedestrian', 'path') and len(w['m']) > 1 and w['m'][0] != w['m'][-1]]); SIDE = ROAD.buffer(2.3).difference(ROAD)
WOODS = U([O(i) for i, w in OSM.items() if (w['t'].get('landuse') == 'forest' or w['t'].get('natural') == 'wood') and w['m'][0] == w['m'][-1]] + [B_(355, -50, 470, 215), B_(232, 60, 400, 215)])
# ── 운동장 ──
def rrect(f, x0, y0, x1, y1, r): g = bx(f, x0, x1, y0, y1); return g.buffer(-r).buffer(r, 10)
TRK = rrect(fA, 512, 322, 905, 852, 13).union(bx(fA, 512, 549, 250, 380)); TIN = rrect(fA, 549, 350, 882, 813, 9); TURF = bx(fA, 556, 874, 364, 808); BC1, BC2 = bx(fA, 547, 712, 238, 333), bx(fA, 712, 884, 230, 330)
# ── 깔기 ──
def hgrad(x, z): e = 1.5; return (H0(x + e, z) - H0(x - e, z)) / (2 * e), (H0(x, z + e) - H0(x, z - e)) / (2 * e)
def drape(m, g, off=0., col='#ffffff', hf=None):
    t = tsz(m)
    for q in geoms(g, .02):
        x0, z0, x1, z1 = q.bounds; I, J = np.meshgrid(np.arange(floor((x0 - GX0) / GS), ceil((x1 - GX0) / GS)), np.arange(floor((z0 - GZ0) / GS), ceil((z1 - GZ0) / GS))); C = shapely.box(GX0 + I * GS, GZ0 + J * GS, GX0 + (I + 1) * GS, GZ0 + (J + 1) * GS).ravel(); shapely.prepare(q); ins = shapely.contains_properly(q, C); cut = C[~ins & shapely.intersects(q, C)]; V, F_ = [], []
        for b in shapely.bounds(C[ins]): k = len(V); V += [(b[0], b[3]), (b[2], b[3]), (b[2], b[1]), (b[0], b[1])]; F_ += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
        for p in shapely.intersection(q, cut):
            for w in geoms(p, 1e-4):
                R = [np.array(r.coords)[:-1, :2] for r in [w.exterior, *w.interiors]]; vv = np.vstack(R); tr = earcut.triangulate_float64(vv, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3); k = len(V); V += [tuple(v) for v in vv]
                for a, b, c in tr: s = (vv[b][0] - vv[a][0]) * (vv[c][1] - vv[a][1]) - (vv[b][1] - vv[a][1]) * (vv[c][0] - vv[a][0]); F_.append((k + a, k + b, k + c) if s < 0 else (k + a, k + c, k + b))
        if not F_: continue
        V = np.array(V); f = hf or H0; P = np.array([(x, f(x, z) + off, z) for x, z in V]); N = np.array([(-gx, 1, -gz) for gx, gz in (hgrad(x, z) if not hf else (0, 0) for x, z in V)], float); N /= np.linalg.norm(N, axis=1, keepdims=True); put(m, P, N, V / t, np.tile(hx(col), (len(V), 1)), np.array(F_))
def lay(m, g, off=0., col='#ffffff'):                         # 단 위와 바깥을 나눠 깐다
    drape(m, g.difference(PADU), off, col)
    for _, p, f, _ in PADS: drape(m, g.intersection(p), off, col, f)
def rib(P, w, col='#f2f2ec', m='line', off=.03, dash=None, base=None):      # 바닥에 붙는 선
    L = LineString(P); s = 0
    while s < L.length - .05:
        e = min(L.length, s + (dash[0] if dash else 2.)); n = max(1, ceil((e - s) / 2)); pts = [L.interpolate(s + (e - s) * i / n).coords[0] for i in range(n + 1)]
        for a, b in zip(pts, pts[1:]):
            l = dist(a, b)
            if l < .02: continue
            nx, nz = -(b[1] - a[1]) / l * w / 2, (b[0] - a[0]) / l * w / 2; y = lambda q: (base if base is not None else H(*q)) + off; quad(m, A(a[0] + nx, y(a), a[1] + nz), A(b[0] + nx, y(b), b[1] + nz), A(b[0] - nx, y(b), b[1] - nz), A(a[0] - nx, y(a), a[1] - nz), col)
        s = e + (dash[1] if dash else 0)
CRB = .13
FLOORS = []; _used = BLD.difference(U([O(i) for i in (224705870, 224705607, 627291866, 224706307, 224706306, 224705272, 224704349, 1474307292, 1474307294)] + [B_(-138, 140, -127, 147)]).buffer(.5))   # 모델이 윤곽을 다 덮지 않는 건물 밑과 짓지 않은 바깥 건물 자리에는 바닥을 깐다
def _add(m, g, off=0.):
    global _used; g = g.intersection(SITE).difference(_used).buffer(0); FLOORS.append((m, g, off)); _used = _used.union(g.buffer(.0005))
DUG = U([POND, ISLE2])
for m_, g_, o_ in [('hole', DUG, 0), ('trk', U([TRK, BC1, BC2, COURT2, COURT]), 9), ('pvD', COB.buffer(-.1), 0), ('asph', ASPH, -CRB), ('curb', ASPH.buffer(.3).difference(ASPH), 0), ('pvP', U([GATEP, HQP, MPLZ]), 0), ('pvL', U([NGATE, EASTW, STRIP, C21P]), 0), ('pvC', U([MAIN, YARD] + GARD), 0), ('pvR', U([AV1, EW, NS, HER, LIBP, DORMP, STAGE]), 0), ('soil', U(JAJU), 0), ('pvC', FIELD, 0), ('pvL', SIDE.intersection(B_(-400, -400, -60, 400)), 0), ('pvR', U([SIDE, FOOT]), 0), ('woodl', WOODS, 0), ('grass', SITE, 0)]: _add(m_, g_, o_)
FL_ = {}
def floors():
    for m, g, o in FLOORS:
        if m not in ('hole', 'trk'): lay(m, g, o)
    for g in geoms(ASPH):                                     # 길 턱
        for R in rings(g):
            R = [tuple(p) for p in LineString(R[::-1]).segmentize(3).coords]
            for a, b in zip(R, R[1:]): dist(a, b) > .05 and quad('curb', (a[0], H(*a) - CRB - .02, a[1]), (b[0], H(*b) - CRB - .02, b[1]), (b[0], H(*b), b[1]), (a[0], H(*a), a[1]))
    edge = SITE.buffer(1.2).difference(SITE); drape('grass', edge, -.25)
def walls_():                                                 # 단 둘레 옹벽과 난간
    for n, g, f, m in PADS:
        oth = U([p[1] for p in PADS if p[0] != n]).buffer(.4)
        for R in rings(g):
            R = [tuple(p) for p in LineString(R).segmentize(2.5).coords]; run = []
            for a, b in zip(R, R[1:]):
                w = Wl(a, b) if dist(a, b) > .03 else None
                if w is None: continue
                c = (w.a + np.array(b)) / 2 + w.n * .5
                if oth.contains(Point(c)) or BLD.contains(Point(c)): continue
                ya, yb, ga, gb = f(*a), f(*b), H0(*a), H0(*b); d = max(ya - ga, yb - gb)
                if d > .12: t = tsz(m); u = w.L; quad(m, (a[0], ga - .5, a[1]), (b[0], gb - .5, b[1]), (b[0], yb, b[1]), (a[0], ya, a[1]), '#ffffff', ((a[0] / t[0] + a[1] / t[0], -(ga - .5) / t[1]), (a[0] / t[0] + a[1] / t[0] + u / t[0], -(gb - .5) / t[1]), (a[0] / t[0] + a[1] / t[0] + u / t[0], -yb / t[1]), (a[0] / t[0] + a[1] / t[0], -ya / t[1]))); d > .5 and w.box('curb', 0, w.L, max(ya, yb), max(ya, yb) + .25, -.45, .08, f='fbtl')
                elif d < -.12: quad('conc', (b[0], yb - .3, b[1]), (a[0], ya - .3, a[1]), (a[0], ga + .05, a[1]), (b[0], gb + .05, b[1]))
                if d > 1. and not (n == '운동장' and a[1] > -100 and w.n[1] > .5): railing([tuple(np.array(a) - w.n * .2), tuple(np.array(b) - w.n * .2)], max(ya, yb) + .2, 1.1, '#e6e8e6' if n != '운동장' else '#6a6f70', 3, 2.5)
ZEB = [((-322, 37), 90, 7), ((-286, 47), -30, 6), ((-240, -4), 100, 6.5), ((-246, -71), 0, 6), ((-131, -108), 0, 7.5), ((-205, -10), 62, 7), ((-120, -66), 50, 7), ((-131, -150), 0, 7), ((-118, -138), 90, 7), ((-60, -140.6), 90, 6), ((227, -48), 0, 6), ((232, 0), 0, 6), ((216.2, 72), 0, 4.2), ((122.5, 122.7), 90, 4.2), ((225.2, 18), 0, 4.2), ((30, 115), 90, 6), ((-62, 92), 20, 6), ((-109, 139), 80, 6), ((190, -150), 60, 6), ((160, -118), 80, 6), ((18, -144.5), 88, 6), ((306, -52), 70, 6)]
def marks():
    for i in (224705979, 495453591, 1216407045, 1216407056, 224706003): P = [p for p in L_(i)]; g = LineString(P).difference(U([ISLE.buffer(9), LineString(RING2).buffer(3)] + [Point(z[0]).buffer(4) for z in ZEB] + [PARK.buffer(1), Point(-128, -66).buffer(13), Point(-127, -137).buffer(11), Point(-62, 110).buffer(9), Point(150, -117).buffer(9)])); [rib(list(q.coords), .15, '#e9b62e', off=.03 - CRB) for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.length > 2]
    e = ASPH.buffer(-.45).exterior if ASPH.geom_type == 'Polygon' else max(geoms(ASPH), key=lambda g: g.area).buffer(-.45).exterior; 
    for q in geoms(ROAD.buffer(-.4).intersection(ASPH.buffer(-.35))): [rib(r, .12, '#e3b53a', off=.025 - CRB) for r in [list(q.exterior.coords)] + [list(h.coords) for h in q.interiors] if LineString(r).length > 20]
    for (x, z), a, w in ZEB:                                  # 건널목: a = 길 방향에 직각인 각도
        a = radians(a); u, v = (cos(a), sin(a)), (-sin(a), cos(a)); k = int(w / .9)
        for i in range(k): s = (i - (k - 1) / 2) * .9; p = (x + u[0] * s, z + u[1] * s); rib([(p[0] - v[0] * 1.7, p[1] - v[1] * 1.7), (p[0] + v[0] * 1.7, p[1] + v[1] * 1.7)], .45, '#f4f4ef', off=.04 - CRB)
    for i, w in OSM.items():
        if w['t'].get('amenity') == 'parking_space': rib(w['m'], .1, '#eeeeea', off=.035 - CRB)
    for s in np.arange(-4, 30, 3.2): a, b = NGATE.bounds[0], NGATE.bounds[2]; x = a + (s + 4) / 34 * (b - a); g = PG([(x, 15), (x + .6, 15), (x + 3.2, 34), (x + 2.6, 34)]).intersection(NGATE).difference(ASPH.buffer(.5)).difference(BLD); drape('pvD', g, .025)
    for z in np.arange(10, 80, 7.5): [drape('pvD', g, .02) for g in [B_(-292, z, -228, z + .35).intersection(GATEP.buffer(-.4)).difference(ASPH.buffer(.4)).difference(BLD)]]
    for x in np.arange(-290, -228, 9): drape('pvD', B_(x, 0, x + .35, 82).intersection(GATEP.buffer(-.4)).difference(ASPH.buffer(.4)).difference(BLD), .024)
    for x in np.arange(-110, 220, 12): drape('pvD', bufl([(x, -52), (x, -34)], .3).intersection(MAIN.buffer(-.1)).difference(ASPH.buffer(.3)), .02)
CARC = ['#f2f3f2', '#f2f3f2', '#e7e9ea', '#2b2f33', '#2b2f33', '#8d9398', '#5d6368', '#9a2f2a', '#2f4f86', '#c9ccce']
def car(x, z, ang, c=None, suv=False):
    f = Fr(x, z, ang, H(x, z) - CRB); c = c or rq.choice(CARC); h = 1.62 if suv else 1.42; box('car', f, -2.2, 2.2, -.9, .9, .32, .86, c, 'nsewt'); P = lambda a, b, y: f(a, b, y); lo, hi = (-1.55, 1.0), (-1.15, .35) if not suv else (-1.45, .4)
    a0, a1, b0, b1 = lo[0], lo[1], hi[0], hi[1]; w0, w1 = .86, .7
    quad('glassc', P(a1, w0, .86), P(a1, -w0, .86), P(b1, -w1, h), P(b1, w1, h), '#ffffff'); quad('glassc', P(a0, -w0, .86), P(a0, w0, .86), P(b0, w1, h), P(b0, -w1, h)); quad('glassc', P(a0, w0, .86), P(a1, w0, .86), P(b1, w1, h), P(b0, w1, h)); quad('glassc', P(a1, -w0, .86), P(a0, -w0, .86), P(b0, -w1, h), P(b1, -w1, h)); quad('car', P(b0, w1, h), P(b1, w1, h), P(b1, -w1, h), P(b0, -w1, h), c)
    for a in (-1.38, 1.38):
        for b in (-.91, .91): q = f(a, b, .32); T = [(a + .33 * cos(t), .33 + .33 * sin(t)) for t in np.linspace(0, 2 * pi, 8)[:-1]]; [tri('paint', f(a, b * 1.01, .33), f(*((u, b * 1.01, v))), f(*((u2, b * 1.01, v2))), '#1f2122') if b > 0 else tri('paint', f(a, b * 1.01, .33), f(*((u2, b * 1.01, v2))), f(*((u, b * 1.01, v))), '#1f2122') for (u, v), (u2, v2) in zip(T, T[1:] + T[:1])]
    quad('paint', P(2.21, .8, .55), P(2.21, -.8, .55), P(2.21, -.8, .72), P(2.21, .8, .72), '#d9dfe2'); quad('paint', P(-2.21, -.8, .58), P(-2.21, .8, .58), P(-2.21, .8, .72), P(-2.21, -.8, .72), '#8f2a26')
def bus(x, z, ang): f = Fr(x, z, ang, H(x, z) - CRB); box('car', f, -5.4, 5.4, -1.2, 1.2, .4, 3.1, '#f4f5f4'); [quad('glassc', f(-5, s * 1.21, 1.5), f(5, s * 1.21, 1.5), f(5, s * 1.21, 2.6), f(-5, s * 1.21, 2.6)) if s > 0 else quad('glassc', f(5, s * 1.21, 1.5), f(-5, s * 1.21, 1.5), f(-5, s * 1.21, 2.6), f(5, s * 1.21, 2.6)) for s in (-1, 1)]; quad('glassc', f(5.41, 1.1, 1.3), f(5.41, -1.1, 1.3), f(5.41, -1.1, 2.8), f(5.41, 1.1, 2.8)); box('paint', f, -5.42, 5.42, -1.22, 1.22, .8, 1.0, '#2f62a8', 'nsew'); [box('paint', f, a - .5, a + .5, -1.18, 1.18, 0, .9, '#232527', 'nsew') for a in (-3.4, 3.4)]
def cars():
    for i, w in OSM.items():                                  # 건설공학관 앞 주차 칸(칸마다 실제 자리)
        if w['t'].get('amenity') == 'parking_space' and rq.random() < .72: c = PG(w['m']).centroid; car(c.x, c.y, rq.choice([0, pi]), suv=rq.random() < .4)
    def row(f, a, b, n, ang, fill=.8):
        for x, y in np.linspace(a, b, n): rq.random() < fill and car(*f((x, y))[0], radians(ang) + rq.choice([0, pi]), suv=rq.random() < .4)
    row(fD, (1107, 528), (1107, 618), 5, 0); row(fD, (1173, 595), (1178, 680), 7, 0); row(fD, (905, 672), (935, 672), 2, 90); row(fF, (308, 248), (430, 240), 10, 88); row(fF, (277, 262), (280, 348), 6, 0); row(fD, (620, 405), (620, 475), 5, 0); row(fD, (676, 405), (672, 480), 5, 0); row(fD, (35, 645), (95, 640), 4, 90); row(fG, (196, 266), (282, 268), 9, 88); row(fG, (200, 314), (275, 316), 8, 92); row(fG, (298, 345), (270, 408), 6, 15); row(fG, (365, 302), (318, 440), 10, 14); row(fE, (1113, 772), (1188, 640), 6, -28); row(fE, (478, 828), (512, 828), 3, 90); row(fE, (478, 862), (512, 862), 3, 90); row(fH, (490, 315), (480, 400), 5, 5, .7); row(fH, (640, 168), (690, 190), 4, 115, .7); row(fA, (945, 300), (968, 350), 3, 0); row(fA, (1020, 340), (1016, 420), 5, 0); row(fF, (495, 184), (545, 184), 4, 90); row(fE, (350, 190), (375, 190), 1, 0)
    bus(*fC((315, 340))[0], pi / 2); bus(*fC((373, 341))[0], pi); bus(*fC((608, 174))[0], 0)
def lampp(x, z, k='globe'):
    y = H(x, z)
    if k == 'globe': cyl(x, z, y, y + 3.9, .07, .055, 6, '#a9adab', 'paint', False); blob_ = np.linspace(0, 2 * pi, 9); sheet('lamp', [[(x + .24 * cos(v) * cos(u), y + 4.1 + .24 * sin(v), z - .24 * cos(v) * sin(u)) for v in np.linspace(-pi / 2, pi / 2, 5)] for u in blob_], np.zeros((9, 5, 2)), '#f7f4e6')
    else: cyl(x, z, y, y + 7.2, .09, .06, 6, '#d5d9da', 'paint', False); box('lamp', Fr(x, z), -.1, 1.1, -.14, .14, y + 7.1, y + 7.25, '#f4f4ee')
def benchw(x, z, a): f = Fr(x, z, a, H(x, z)); box('deck', f, -.9, .9, -.22, .22, .38, .46); [box('paint', f, k - .05, k + .05, -.2, .2, 0, .38, '#5f6568', 'nsew') for k in (-.7, .7)]
def stadium():
    y = 9.; F = lambda m, g, o, c='#ffffff': flat(m, g, y + o, c); F('trk', TRK.difference(TIN), .02); F('pvC', TIN.difference(TURF), .02); x0, z0, x1, z1 = TURF.bounds; flat('turf', TURF, y + .03); W_ = '#f6f6f2'
    R = lambda P, w=.12, c=W_, o=.05: rib(P, w, c, off=o, base=y); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; a0, a1, b0, b1 = x0 + 2, x1 - 2, z0 + 1.5, z1 - 1.5; R([(a0, b0), (a1, b0), (a1, b1), (a0, b1), (a0, b0)]); R([(a0, cz), (a1, cz)]); R([(cx + 9.15 * cos(t), cz + 9.15 * sin(t)) for t in np.linspace(0, 2 * pi, 33)])
    for zz, s in ((b0, 1), (b1, -1)): R([(cx - 20, zz), (cx - 20, zz + s * 16.5), (cx + 20, zz + s * 16.5), (cx + 20, zz)]); R([(cx - 9.2, zz), (cx - 9.2, zz + s * 5.5), (cx + 9.2, zz + s * 5.5), (cx + 9.2, zz)]); R([(cx + 9.15 * cos(t), zz + s * (11 + 9.15 * sin(t))) for t in np.linspace(.65, pi - .65, 12)]); [bar((cx + k, y, zz), (cx + k, y + 2.44, zz), .14, '#ffffff') for k in (-3.66, 3.66)]; bar((cx - 3.66, y + 2.44, zz), (cx + 3.66, y + 2.44, zz), .14, '#ffffff'); [both('net', (cx - 3.66, y, zz - s * 1.8), (cx + 3.66, y, zz - s * 1.8), (cx + 3.66, y + 2.44, zz), (cx - 3.66, y + 2.44, zz))]
    for k in range(1, 6): R(list(TIN.buffer(k * 1.22 - .6, 6).exterior.coords), .07, '#dfe9f2', .04)
    for g, c, c2 in ((BC1, '#3c6ea6', '#6fb2dc'), (BC2, '#7cc4e6', '#3c6ea6')):
        F('crtB', g, .025, c); i = g.buffer(-1.6, join_style=2); F('crtB', i, .035, c2); a, b, c_, d = i.bounds; R(list(i.exterior.coords), .1, o=.055); m = (a + c_) / 2, (b + d) / 2; R([(m[0], b), (m[0], d)], .1, o=.055); R([(m[0] + 1.8 * cos(t), m[1] + 1.8 * sin(t)) for t in np.linspace(0, 2 * pi, 17)], .1, o=.055)
        for xx, s in ((a, 1), (c_, -1)): F('crtB', B_(min(xx, xx + s * 5.8), m[1] - 2.4, max(xx, xx + s * 5.8), m[1] + 2.4), .045, c); R([(xx, m[1] + 6.6), (xx + s * 2.5, m[1] + 6.4)] + [(xx + s * (1.5 + 6.6 * cos(t)), m[1] + 6.6 * sin(t)) for t in np.linspace(1.2, -1.2, 10)] + [(xx + s * 2.5, m[1] - 6.4), (xx, m[1] - 6.6)], .1, o=.06); bar((xx - s * .9, y, m[1]), (xx - s * .5, y + 3.4, m[1]), .2, '#4a4f55'); bar((xx - s * .5, y + 3.2, m[1]), (xx + s * .9, y + 3.2, m[1]), .1, '#4a4f55'); box('paint', W0, min(xx + s * .9, xx + s * .95), max(xx + s * .9, xx + s * .95), m[1] - .9, m[1] + .9, y + 2.8, y + 3.85, '#f4f5f4')
    def stand(g, dx, dz, n=5):                                # 계단 관람석: (dx, dz) 쪽으로 높아진다
        a, b, c, d = g.bounds
        for k in range(n): q = B_(a + (c - a) * k / n if dx > 0 else a, b + (d - b) * k / n if dz > 0 else b, c - (c - a) * k / n if dx < 0 else c, d - (d - b) * k / n if dz < 0 else d); prism(q, y + k * .42, y + (k + 1) * .42, '#dcdad2', 'conc', 'curb', '#efede6')
    stand(bx(fA, 480, 905, 203, 236), 0, -1); stand(bx(fA, 476, 509, 237, 350), -1, 0); stand(bx(fA, 884, 910, 237, 320), 1, 0, 4); stand(bx(fA, 486, 512, 398, 510), -1, 0, 4); stand(bx(fA, 486, 512, 684, 794), -1, 0, 4); stand(bx(fA, 486, 512, 511, 683), -1, 0, 5); stand(bx(fA, 909, 934, 372, 760), 1, 0, 4)
    g = bx(fA, 482, 536, 510, 683); a, b, c, d = g.bounds; quad('panelW', (a, y + 6.4, d), (c, y + 7.3, d), (c, y + 7.3, b), (a, y + 6.4, b)); quad('panelW', (a, y + 6.25, b), (c, y + 7.15, b), (c, y + 7.15, d), (a, y + 6.25, d), '#d5d8d8'); [(bar((a + .6, y, z), (a + .6, y + 6.4, z), .3, '#e9ebea'), bar((a + .6, y + 4.6, z), (c - 1, y + 7, z), .16, '#e9ebea')) for z in np.linspace(b + 1, d - 1, 7)]
    for p in ((478, 380), (478, 820), (930, 360), (930, 800)): x, z = fA(p)[0]; cyl(x, z, y, y + 17, .22, .12, 7, '#cfd4d5', 'paint', False); f = Fr(x, z, 0 if x < -190 else pi); box('paint', f, -.2, .3, -1.5, 1.5, y + 16.2, y + 18, '#e9ecec'); [box('lamp', f, .3, .36, k - .3, k + .3, y + j, y + j + .5, '#fbfaf0', 'e') for k in (-1, 0, 1) for j in (16.4, 17.2)]
    # 정구장
    for g, yy in ((COURT, 8.7), (COURT2, 11.2)): flat('crtG' if g is COURT else 'crtR', g, yy + .02)
    def tennis(c, ang, yy, col):
        f = Fr(*c, ang); g = PG([f(a, b)[::2] for a, b in ((-5.5, -12), (5.5, -12), (5.5, 12), (-5.5, 12))]); flat('crtG', g, yy + .035, col); Q = lambda *s: [tuple(f(a, b)[::2]) for a, b in s]; [rib(Q(*s), .07, '#f3f3ee', off=.05, base=yy) for s in (((-5.4, -11.9), (5.4, -11.9), (5.4, 11.9), (-5.4, 11.9), (-5.4, -11.9)), ((-4.1, -11.9), (-4.1, 11.9)), ((4.1, -11.9), (4.1, 11.9)), ((-4.1, -6.4), (4.1, -6.4)), ((-4.1, 6.4), (4.1, 6.4)), ((0, -6.4), (0, 6.4)))]; both('net', f(-6.4, 0, yy), f(6.4, 0, yy), f(6.4, 0, yy + 1), f(-6.4, 0, yy + 1)); [bar(f(k, 0, yy), f(k, 0, yy + 1.1), .1, '#4f5658') for k in (-6.4, 6.4)]
    tennis(fA((446, 755))[0], 0, 8.7, '#ffffff'); tennis(fF((668, 108))[0], 0, 11.2, '#dfe4c8'); tennis(fF((745, 105))[0], 0, 11.2, '#dfe4c8'); tennis(fF((815, 262))[0], -.05, 11.2, '#e9ecd8')
    for g, yy in ((COURT2, 11.2), (COURT, 8.7)):              # 철망
        for R_ in rings(g): Q = [tuple(p) for p in LineString(R_).segmentize(5).coords]; [(both('net', (a[0], yy, a[1]), (b[0], yy, b[1]), (b[0], yy + 3.2, b[1]), (a[0], yy + 3.2, a[1]), '#3f6b54'), bar((a[0], yy, a[1]), (a[0], yy + 3.3, a[1]), .09, '#3f5f50', n=3)) for a, b in zip(Q, Q[1:]) if dist(a, b) > .3]
def pond():
    yw = 8.75; flat('water', POND, yw); g = POND.buffer(1.); lay('rock', g.difference(POND), .05); walls('rock', POND, yw - .5, 9.45, out=False); isl = Point(*fF((872, 730))[0]).buffer(5.5, 5); prism(isl, yw - .3, yw + .45, '#8a8a72', 'rock', 'grass')
    for _ in range(90):
        x, z = rq.uniform(*POND.bounds[::2]), rq.uniform(*POND.bounds[1::2]); POND.buffer(-1).contains(Point(x, z)) and not isl.buffer(.5).contains(Point(x, z)) and (z > 2 or rq.random() < .25) and (flat('leafy', Point(x, z).buffer(rq.uniform(.35, .7), 2), yw + .03, rq.choice(['#5f8f4a', '#6d9b52', '#547f42'])), rq.random() < .12 and blob(x + .5, yw + .25, z, .22, .2, .22, '#e79ab5', 'paint'))
    a, b = fF((846, 603), (902, 640)); L = Wl(a, b); n = 8; [both('deck', L(i * L.L / n, 9.5 + .5 * sin(pi * i / n), -1.3), L((i + 1) * L.L / n, 9.5 + .5 * sin(pi * (i + 1) / n), -1.3), L((i + 1) * L.L / n, 9.5 + .5 * sin(pi * (i + 1) / n), 1.3), L(i * L.L / n, 9.5 + .5 * sin(pi * i / n), 1.3)) for i in range(n)]
    for o in (-1.3, 1.3): railing([L(u, 0, o)[::2] for u in np.linspace(0, L.L, n + 1)], lambda x, z: 9.5 + .5 * sin(pi * min(1, max(0, dist((x, z), a) / L.L))), 1.15, '#7a4630', 3, 1.5)
    gap = U([bufl([a, b], 4), STAGE.buffer(1), *[g.buffer(.5) for g in GARD]]); [railing(list(q.coords), lambda x, z: H(x, z), 1.05, '#4f3a2e', 3, 2.2) for q in (lambda s: s.geoms if hasattr(s, 'geoms') else [s])(POND.buffer(2.).exterior.difference(gap)) if q.length > 3]
    f = Fr(*fF((838, 655))[0]); cyl(f.x, f.z, yw - .2, yw + .3, .5, n=10, col='#b9b9b2'); [bar((f.x, yw + .3, f.z), (f.x + .8 * cos(t), yw + 3, f.z + .8 * sin(t)), .05, '#e6f2f6', 'spray', 3) for t in np.linspace(0, 2 * pi, 9)[:-1]]
    for k, r in enumerate((15, 21, 27, 33, 39, 45)):          # 야외 관람석: 잔디 단과 돌 턱
        P = [(AMP[0] + r * cos(t), AMP[1] + r * sin(t)) for t in np.linspace(.04, .98, 5 + k)]; [(lambda w, ya: (w.box('stone', 0, w.L, ya - .3, ya + .42, -.5, 0, f='ftlr'), quad('stone', w(w.L, ya - .1, -.5), w(0, ya - .1, -.5), w(0, ya + .42, -.5), w(w.L, ya + .42, -.5))))(Wl(q, p), min(H(*p), H(*q))) for p, q in zip(P, P[1:])]
    p, q = fG((962, 158))[0], fG((1068, 272))[0]; n = 14; W_ = Wl(p, q); [W_.box('deck', i * W_.L / n, (i + .85) * W_.L / n, H(*W_(i * W_.L / n, 0)[::2]) - .1, H(*W_((i + .5) * W_.L / n, 0)[::2]) + .18, -1.2, 1.2) for i in range(n)]
def things():
    y = H(ISLE.centroid.x, ISLE.centroid.y); drape('pvD', ISLE2.difference(ISLE), .02); drape('grass', ISLE, .12); [walls('curb', g, lambda x, z: H0(x, z) - .4, lambda x, z, o=o: H0(x, z) + o) for g, o in ((ISLE2.segmentize(1.5), .02), (ISLE.segmentize(1.5), .12))]
    w = Wl((-330.5, 17.2), (-315.5, 17.2)); ya = H(-323, 18); w.box('stone', 0, 15, ya - .6, ya + 1.25, -.5, 0, '#8f9496'); sign('서울시립대학교', w(2.6, 0)[::2], w(14.6, 0)[::2], ya + .42, 1.25, '#f6f7f6', dp=.25, off=.02); sign('UNIVERSITY OF SEOUL', w(6, 0)[::2], w(14.6, 0)[::2], ya + .1, .24, '#f0f1f0', k=MS, dp=.04, off=.01)
    s = Wl((-313.5, 18), (-309.5, 18)); [s.box('stone', 0, 4, H(-311, 17) - .3, H(-311, 17) + .16 * (i + 1), -(i + 1) * .34, -i * .34) for i in range(14)]
    f = Fr(*fB((450, 757))[0], radians(-28), H(*fB((450, 757))[0])); T = np.linspace(-.9, .9, 8)       # 정문 차단기 위 푸른 지붕
    for p, q in zip(T, T[1:]): both('bluec', f(-4, 6.2 * sin(p), 3.4 + 2.2 * cos(p)), f(4, 6.2 * sin(p), 3.4 + 2.2 * cos(p)), f(4, 6.2 * sin(q), 3.4 + 2.2 * cos(q)), f(-4, 6.2 * sin(q), 3.4 + 2.2 * cos(q)))
    for a in (-3.7, 3.7): bar(f(a, 0, 0), f(a, 0, 5.5), .26, '#c9cdce', n=8); [bar(f(a, 6.2 * sin(p), 3.34 + 2.2 * cos(p)), f(a, 6.2 * sin(q), 3.34 + 2.2 * cos(q)), .12, '#c9cdce') for p, q in zip(T, T[1:])]
    for s_ in (-1, 1): box('paint', f, -.3, .3, s_ * .8 - .25, s_ * .8 + .25, 0, 1.15, '#e3e5e4'); bar(f(0, s_ * 1., 1.), f(0, s_ * 4.6, 1.), .1, '#e9c02e')
    # 안내도 판, 정류장처럼 생긴 쉼터들
    x, z = fC((305, 190))[0]; g = Fr(x, z, -.9, H(x, z)); box('paint', g, -3, 3, -.12, .12, 0, 2.9, '#27457e'); box('paint', g, -2.6, 2.6, .12, .14, 1.1, 2.6, '#eef1ea', 's')
    # 지하 주차장 입구(100주년기념관 옆길 끝)
    yy = H(-250, -95); B0 = W0; box('brickR', B0, -256.2, -244.2, -122, -99, yy - 1, yy + 4.6, '#d9a890', 'nsew', 'pvC'); flat('pvC', B_(-256.2, -122, -244.2, -99), yy + 4.6); box('dark', B0, -255, -245.4, -99.5, -98.95, yy - .2, yy + 3.1, '#1a1d1f', 's'); box('paint', B0, -255.4, -245., -99, -98.7, yy + 3.1, yy + 3.7, '#e3b53a', 'nsewt'); railing([(-256, -99.3), (-244.4, -99.3)], yy + 4.6, 1.1, '#6a6f70', 3)
    br = Wl((-254.5, -71.5), (-213, -72)); ytop = 19.0; br.box('zinc', 0, 13.5, 17.6, 18.5, -1.4, 1.4, '#a9b0b3'); [railing([br(0, 0, o)[::2], br(13.5, 0, o)[::2]], 18.5, 1.2, '#8f979a', 4) for o in (-1.35, 1.35)]; br.box('conc', 13.2, 14.2, 7, 18.5, -1.3, 1.3)
    # 북문길 지하 주차장 내리막 지붕
    c = bx(fA, 940, 980, 367, 520); a, b, c_, d = c.bounds; ym = H(-131, -200); box('browna', W0, a, c_, b, d, ym + 2.9, ym + 3.2, '#8f7f74', 'nsewtb'); [bar((x, ym - .3, z), (x, ym + 2.9, z), .2, '#5f554e') for x in (a + .3, c_ - .3) for z in np.linspace(b + .3, d - .3, 9)]; railing([(c_ - .3, b), (c_ - .3, d)], ym, 1., '#5f554e', 3); box('conc', W0, a, c_, b, d, ym - .5, ym + .35, '#ffffff', 'nsewt')
    for x, z, a_ in ((-262, 36, 0), (-250, 44, 0), (-238, 30, 1.5), (34, 60, 1.57), (34, 74, 1.57), (34, 92, 1.57), (50, 62, 1.57), (50, 84, 1.57), (80, -36, 0), (110, -36, 0), (140, -36, 0), (-20, -37, 0), (152, 20, 1.57), (152, -15, 1.57), (262, 2, .8), (270, -8, .4), (-184, -45, .4), (-166, -58, .4)): benchw(x, z, a_)
    for x, z in ((-169, -60), (-163, -54), (-176, -52), (-158, -62), (-185, -40)): cyl(x, z, H(x, z), H(x, z) + .55, .5, .95, 12, '#4b4e50', cap=False); blob(x, H(x, z) + .6, z, .95, .35, .95, rq.choice(['#c8523a', '#d9a13a', '#b0486a']))
    x, z = 29, -3; yy = H(x, z); box('wood', W0, x - 5.5, x + 5.5, z - 4.6, z + 4.6, yy + 2.9, yy + 3.15, '#c7a58a', 'nsewtb'); [bar((x + i, yy, z + j), (x + i, yy + 2.9, z + j), .22, '#7f5a44') for i in (-5, 0, 5) for j in (-4, 4)]
    w = Wl((226, -98), (236, -91)); sign('테니스장', fF((745, 330))[0], fF((790, 395))[0], H(224, -80) + .5, 1.0, '#f3f4f2', dp=.3) if False else None
    for P in ([(-286, 17), (-262, 9)], ): pass
    for g in (bufl([(-84, 147), (-74, 158)], .2),): pass
    # 실습 밭
    for q in ((500, 560, 800, 842), (822, 850, 655, 775)): g = bx(fG, *q); [drape('soil', B_(g.bounds[0], z, g.bounds[2], z + 1.1), .12) for z in np.arange(g.bounds[1], g.bounds[3], 1.9)]
def planting():
    T = []; hard = U([ISLE2.buffer(2), B_(-345, 14, -300, 24), BLD.buffer(2.6), ASPH.buffer(1.), PLAZ.buffer(.4), FIELD.buffer(1), COURT.buffer(1.5), COURT2.buffer(1.5), POND.buffer(1.2), FOOT.buffer(.2), bx(fG, 320, 850, 630, 852), bx(fC, 1150, 1215, 630, 870), B_(-259, -124, -243, -60)])
    def scat(g, d, kinds, s=(.85, 1.1), n=3.):
        g = g.buffer(-.8)
        for q in geoms(g, 4):
            x0, z0, x1, z1 = q.bounds; shapely.prepare(q)
            for _ in range(int(q.area * n * .5) + 30):
                p = (rq.uniform(x0, x1), rq.uniform(z0, z1)); k = (int(p[0] // d), int(p[1] // d))
                if shapely.contains_xy(q, *p) and all(dist(p, w) >= d for i in (-1, 0, 1) for j in (-1, 0, 1) for w in _g.get((d, k[0] + i, k[1] + j), ())) and all(dist(p, t[:2]) > 5.5 for t in T[-900:] if abs(t[0] - p[0]) < 6): _g.setdefault((d, *k), []).append(p); T.append((*p, rq.choice(kinds), rq.uniform(*s)))
    R, P, M = 'round', 'pine', 'maple'; _g = {}
    def line(Q, d, k, s=1., o=0):
        L = LineString(Q); a = o
        while a < L.length: p = L.interpolate(a).coords[0]; (not U_.contains(Point(p))) and all(dist(p, t[:2]) > 5 for t in T) and T.append((*p, k, s)); a += d
    U_ = U([BLD.buffer(1.6), ROAD.buffer(.5), FIELD, COURT2, COURT])
    line([(-284, 27), (-262, 15.5), (-236, 4.6), (-190, -18.5), (-150, -40.5), (-130, -51)], 10, M, .85); line([(-236, 12.5), (-200, -5), (-165, -24), (-130, -42)], 10, M, .8); line([(-234, -12), (-242, -20), (-242, -70)], 10, 'ginkgo', .8); line([(33.5, 50), (33.5, 106)], 9, R, .8); line([(-138.5, -145), (-137, -180)], 9, R, .8); line([(0, -49.5), (196, -50.5)], 10, R, .9); line([(20, -34.5), (196, -34.5)], 10, R, .9); line([(100, 50.5), (212, 55)], 11, R, .9); line([(222, -38), (219, 50)], 11, R, .9); line([(94, 62), (94, 50)], 9, 'ginkgo', .8); line([(-90, 134), (-50, 127)], 9, 'ginkgo', .85); line([(100, 128), (30, 121)], 9, R, .8); line([(214, 62), (212, 112)], 10, P, .7); line([(165, 127), (205, 127)], 9, P, .6); line([(-225, 128), (-160, 126), (-120, 130)], 9.5, R, .8)
    scat(WOODS.intersection(SITE).difference(hard), 9., [R, R, R, R, P, M]); scat(U([O(224705739), O(1213960450)] if 224705739 in OSM else []).intersection(SITE).difference(hard), 10, [R, P, M, R], (.7, 1)); scat(SITE.difference(WOODS).difference(hard).buffer(-1), 10.5, [R, R, R, P, M], (.75, 1.)); w = fF((872, 730))[0]; T.append((*w, R, .9))
    for x, z, k, s in T: tree2(x, z, k, s, H(x, z))
    B = []                                                    # 길가 나지막한 나무(20면 덩어리)
    for Q in ([(-283, 24.5), (-262, 12.5), (-236, 2)], [(-236, 2), (-196, -21)], [(-172, -33), (-132, -54)], [(-238, 17), (-190, -6), (-150, -28)], [(-118, 150), (-95, 149)], [(-230, 128.5), (-150, 129)], [(-62, -68), (-62, -98)], [(-88, -61), (-106, -65)], [(222, -74), (222, -58)], [(229, 58), (226, 112)], [(-60, -36), (-98, -42)], [(-36, 112), (-30, 98)], [(-310, 66), (-300, 76)], [(-280, 90), (-264, 120)], [(-310, 5), (-284, 10)], [(292, -60), (262, -68)], [(312, -30), (306, 0), (322, 22)]):
        B += [p for p in resample(Q, 2.)]
    for p in B:
        if not U_.contains(Point(p)) and SITE.contains(Point(p)): bush(*p, rq.uniform(.6, .85), y=H(*p))
    lw = [(-296, 15), (-236, 0), (-200, -19), (-160, -41), (-246, -30), (-246, -60), (-126, -120), (-127, -170), (-100, -134), (-40, -138.5), (20, -141), (80, -135), (140, -122), (205, -117), (224, -70), (237, -20), (237, 15), (221, 60), (209, 112), (160, 128), (110, 128), (60, 125), (10, 126), (-54, 110), (-90, 142), (-140, 132), (-190, 126), (-240, 128), (-276, 88), (262, -56), (292, -46), (312, 5)]
    [lampp(x, z, 'arm') for x, z in lw]; [lampp(x, z) for x, z in [(x, zz) for x in np.arange(-90, 215, 24) for zz in (-48.8, )] + [(37, 52), (37, 76), (37, 100), (-262, 30), (-240, 40), (-250, 62), (150, 30), (150, 5), (150, -25), (262, -25), (275, 5), (-180, 62), (-140, 62)] if not U_.contains(Point(x, z))]
    print('나무', len(T), '관목', len(B)); return T
def tree2(x, z, k, s, y):
    if k == 'ginkgo': h = 8.5 * s * rq.uniform(.9, 1.1); cyl(x, z, y - .3, y + h * .4, .18, .12, 5, '#6b5a49', cap=False); c = rq.choice(['#93ad45', '#a3b64c', '#86a340']); blob(x, y + h * .55, z, 1.7 * s, 2.4 * s, 1.7 * s, c); blob(x, y + h * .85, z, 1.05 * s, 1.7 * s, 1.05 * s, c)
    elif k == 'pine': tree(x, z, 'pine', s * .85, y)
    else: tree(x, z, k, s, y)
def run(out):
    tex.std(); tex.ground(); tx('crtB', noise('#f2f4f6', 4, 128, 1, .1), (6, 6), 78, rough=.9); PROP.update(car=dict(rough=.3, metal=.25), glassc=dict(rough=.15, metal=.2), net=dict(alpha='MASK', two=True, rough=.9), leafy=dict(rough=.9), bluec=dict(alpha='BLEND', op=.75, rough=.2, glow=(.02, .05, .12)), spray=dict(alpha='BLEND', op=.5, glow=.1), dark=dict(rough=.9)); im = Image.new('RGBA', (64, 64), (215, 220, 218, 0)); d = ImageDraw.Draw(im); [(d.line((k, 0, k, 64), fill=(215, 220, 218, 255), width=2), d.line((0, k, 64, k), fill=(215, 220, 218, 255), width=2)) for k in range(0, 64, 16)]; tx('net', im, (.8, .8), 90, alpha='MASK', rough=.9); TEX['glassc'] = TEX['wS']; T0 = dict(TEX)
    TEX.pop('glassc'); tx('glassc', noise('#3c474d', 3, 32), (4, 4), 80, rough=.12, metal=.25); T0 = dict(TEX)
    def sv(n, nm): [TEX.pop(t) for t in list(TEX) if t not in M_]; save(f'{out}/{n}.glb', '서울시립대_' + nm, (0, 0)); TEX.clear(); TEX.update(T0)
    def split(n, nm):                                         # 넓은 바닥·나무는 동서로 세 조각(가까운 조각만 불러오게)
        full = {m: [np.concatenate(v[i]) for i in range(5)] for m, v in M_.items()}; keep = dict(TEX)
        for part, lo, hi in (('서', -999, -60), ('가운데', -60, 150), ('동', 150, 999)):
            M_.clear(); TEX.clear(); TEX.update(keep)
            for m, (P, N, U_, C, I) in full.items():
                I3 = I.reshape(-1, 3); c = P[I3][:, :, 0].mean(1); q = I3[(c >= lo) & (c < hi)]
                if len(q): u, inv = np.unique(q, return_inverse=True); M_[m] = [[P[u]], [N[u]], [U_[u]], [C[u]], [inv.ravel().astype(np.uint32)], len(u)]
            [TEX.pop(t) for t in list(TEX) if t not in M_]; save(f'{out}/{n}_{part}.glb', f'서울시립대_{nm}{part}')
        TEX.clear(); TEX.update(T0)
    floors(); walls_(); marks(); split('ground', '땅'); stadium(); sv('stadium', '운동장'); pond(); things(); cars(); sv('props', '시설'); planting(); split('trees', '나무')
    json.dump({**(json.load(open(f'{out}/org.json')) if os.path.exists(f'{out}/org.json') else {}), **ORG}, open(f'{out}/org.json', 'w'), ensure_ascii=False)
if __name__ == '__main__': run(sys.argv[1])

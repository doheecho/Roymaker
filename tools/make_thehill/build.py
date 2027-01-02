# 한남더힐 땅·문주·담·조경(danji), 나무(forest), 간판(signs): python3 build.py 출력폴더. 원점 (OX, OZ), y 0 = raw 0
import sys
from ground import *; from bld import *; import near
O = sys.argv[1]; M = Mesh(); F_ = Mesh(); G_ = Mesh(); rnd = np.random.RandomState(21); rr = random.Random(9)
V = lambda p, h: (X(p[0]), h / S, Z(p[1])); vf = lambda f, p: f(p[:, 0], p[:, 1]); pm = lambda p: np.array((X(c2(p)[0]), Z(c2(p)[1]))); m2r = lambda q: (q[0] * S + OX, q[1] * S + OZ)
# ══ 바닥 ══
def slices(poly, L, n):                                  # 계단을 축을 따라 n칸으로
    o = []; W = 14
    for i in range(n):
        s, e = L.length * i / n, L.length * (i + 1) / n; q = []
        for d in (s - (6 if i == 0 else 0), e + (6 if i == n - 1 else 0)): c = np.clip(d, .3, L.length - .3); a, b = [np.array(L.interpolate(c + k).coords[0]) for k in (-.3, .3)]; u = unit(b - a); p = (a + b) / 2 + u * (d - c); w = np.array((-u[1], u[0])) * W; q += [p - w, p + w] if not q else [p + w, p - w]
        o += geoms(poly.intersection(Polygon(q).buffer(0)), .05)
    return o
PC = []
for n, g, f, m in REG:
    if n == 'stn':
        done = None
        for q in slices(g, STN, NST): r = q if done is None else q.difference(done); done = q if done is None else done.union(q); [PC.append((n, w, C(float(f(*w.representative_point().coords[0])[0])), m)) for w in geoms(r, .05)]
    else: PC.append((n, g, f, m))
FLATN = {'bld', 'terr', 'pad', 'amph', 'ovl', 'plaza', 'lawnc', 'deck', 'court', 'play', 'yard', 'isl', 'artp'}; CELL = dict(floor=8, lawn=6, drive=5, walk=5, path=4, lane=5, lanew=5, wtop=5, lot=12, front=5)
for n, g, f, m in PC:
    if n == 'bld': continue
    for c in cells(g, 40 if n in FLATN else CELL.get(n, 5)):
        v, t = tris(c); h = vf(f, v); T = np.stack([X(v[:, 0]), h / S, Z(v[:, 1])], 1)[t]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1]; b = nn < 0; T[b] = T[b][:, ::-1]; M.tri(m, T.reshape(-1, 3))
def edge(g, s=3.):
    for j_, r in enumerate([g.exterior] + list(g.interiors)):
        c = np.array(r.coords); ccw = r.is_ccw if j_ == 0 else not r.is_ccw
        for a, b in zip(c, c[1:]):
            L = np.hypot(*(b - a))
            if L < .02: continue
            u = (b - a) / L; o = np.array((u[1], -u[0])) * (1 if ccw else -1); k = max(1, ceil(L / s))
            for i in range(k): yield a + (b - a) * i / k, a + (b - a) * (i + 1) / k, o
EG = [(a, b, o, f, n) for n, g, f, m in PC for a, b, o in edge(g, 4 if n in ('floor', 'lawn') else 3)]; A_, B_, O_ = (np.array([e[i] for e in EG]) for i in range(3)); T_ = B_ - A_; T_ /= np.linalg.norm(T_, axis=1, keepdims=True); pa, pb = A_ + O_ * .14 + T_ * .05, B_ + O_ * .14 - T_ * .05; ga, gb = vf(gha, pa), vf(gha, pb); mid = (A_ + B_) / 2; outs = ~shapely.contains_xy(SITE, *(mid + O_ * .14).T)
SBx = SB.buffer(1)
def wmat(n, p, dh):                                      # 옹벽 무늬: 자리마다 사진대로
    if n in ('stn', 'amph', 'isl', 'ovl', 'plaza', 'walk', 'path', 'drive', 'deck', 'lawnc'): return 'gran'
    if n == 'wtop': return 'cblock' if px(*p)[0] > 1680 else 'ledger'
    if n in ('lane', 'lanew'): return 'green' if 1735 < px(*p)[0] < 1940 and px(*p)[1] > 395 else 'concw' if px(*p)[1] < 330 else 'cblock'
    if SBx.contains(Point(p)): return 'cblock' if dh > 1 else 'gran'
    if px(*p)[1] < 345 and px(*p)[0] > 1560: return 'concw'
    return 'gran' if dh < 1.0 else 'rock'
_w7 = np.array(LANE.coords); _w7 = _w7[np.argsort(_w7[:, 1])]      # 윗길 서쪽 옹벽은 옥수동 블록이 세운다
for i, (a, b, o, f, n) in enumerate(EG):
    ha, hb = float(f(*a)[0]), float(f(*b)[0]); da, db = ha - ga[i], hb - gb[i]; mt = wmat(n, mid[i], max(abs(da), abs(db)))
    if max(da, db) > .07: M.quad(mt, V(a, ha), V(b, hb), V(b, min(hb, gb[i]) - .3), V(a, min(ha, ga[i]) - .3))
    elif outs[i] and min(da, db) < -.1 and not (mid[i][1] < 2662 and mid[i][0] < float(np.interp(mid[i][1], _w7[:, 1], _w7[:, 0]))): M.quad(mt, V(a, ga[i]), V(b, gb[i]), V(b, hb - .1), V(a, ha - .1))
# 교차로 모퉁이·입구: 게임 보도 조각 사이로 맨땅이 보이지 않게 아스팔트보다 낮은 보도 바닥을 깐다(아스팔트 +0.24, 보도 +0.5)
ud = unary_union([r.buf() for r in ROADS]).intersection(unary_union([Point(p).buffer(40) for p in (JE, JS, JF, JB, JL, WG, c2((1704, 842)))])).difference(SITE.buffer(-.05)).difference(unary_union([r.line.buffer(r.w / 2 + .3, cap_style=2) for r in ROADS] + [Point(p).buffer(14 if p == JB else 7) for p in (JE, JS, JF, JB, JL)]))
for g in geoms(ud, .1):
    for c in cells(g, 4):
        v, t = tris(c); h = road_ow(v[:, 0], v[:, 1])[0] + .17; T = np.stack([X(v[:, 0]), h / S, Z(v[:, 1])], 1)[t]; nn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1]; b_ = nn < 0; T[b_] = T[b_][:, ::-1]; M.tri('pave', T.reshape(-1, 3))
# ══ 담·울타리 ══
RDU = unary_union([r.buf(-.6) for r in ROADS])
def fence(L, kind, h, f=None, st=4.2, k=2.0, base=0., post=None, M_=None):      # 그림 울타리(살 사이 투명), 계단식으로 꺾이지 않게 바닥을 따라간다
    q = L.difference(RDU)                                # 길 위로 나간 토막은 버린다
    if q.length < L.length - .01: return [fence(g, kind, h, f, st, k, base, post, M_) for g in (q.geoms if hasattr(q, 'geoms') else [q]) if g.length > 2]
    f = f or gha; M_ = M_ or M; n = max(1, round(L.length / st)); P = [np.array(L.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]; Y = [float(f(*p)[0]) / S + base for p in P]; s = 0
    for i in range(n):
        a, b = (X(P[i][0]), Z(P[i][1])), (X(P[i + 1][0]), Z(P[i + 1][1])); l = hypot(b[0] - a[0], b[1] - a[1]); M_.quad(kind, (a[0], Y[i], a[1]), (b[0], Y[i + 1], b[1]), (b[0], Y[i + 1] + h, b[1]), (a[0], Y[i] + h, a[1]), uv=((s / k, 1), ((s + l) / k, 1), ((s + l) / k, 0), (s / k, 0))); s += l
        if post: M_.bar('paint', (a[0], Y[i] - .2, a[1]), (a[0], Y[i] + h + .05, a[1]), .05, post, 4)
def off(r, a, b, d):                                     # 길과 나란한 선: 보도 바깥에서 d만큼, 단지 쪽
    L = substring(r.line, r.line.project(Point(c2(a))), r.line.project(Point(c2(b)))); o = [L.offset_curve(s * (r.w / 2 + r.sw + d)) for s in (1, -1)]; return max(o, key=lambda q: q.buffer(.5).intersection(SA if not r is R_29 else SA).area)
for r, a, b, h in ((R_29, (1764, 966), (1715, 888), 1.3), (R_29, (1700, 800), (1772, 645), 1.3), (R_29, (1772, 645), (1872, 480), 1.3), (R_20, (1690, 1236), (1340, 1304), 1.3), (R_20, (1020, 1326), (800, 1470), 1.3)): fence(off(r, a, b, .8), 'slat', h)
W0 = off(R_D, (1795, 1040), (1738, 1190), 1.0); fence(off(R_20, (1326, 1312), (1270, 1380), 1.6), 'iron', 1.3); fence(off(R_20, (1162, 1364), (1090, 1312), 1.6), 'iron', 1.3)
fence(SL((600, 1302), (640, 1332), (655, 1392), (700, 1436), (758, 1462)), 'slat', 1.3); fence(LANE.parallel_offset(5.4, 'left') if LANE.parallel_offset(5.4, 'left').distance(Point(c2((1900, 200)))) < LANE.parallel_offset(5.4, 'right').distance(Point(c2((1900, 200)))) else LANE.parallel_offset(5.4, 'right'), 'slat', 1.05)
fence(LN((1758, 424), (1800, 423), (1860, 423), (1905, 421)), 'slat', 1.05)
fence(LineString(TEN.exterior), 'net', 3.2, k=.8, post='#5b6b60'); fence(LineString(GTURF.exterior), 'net', 2.6, k=.8, post='#5b6b60')
e_ = P((1906, 612), (1990, 590)); fence(LN((1993, 592), (2000, 640), (1996, 672)), 'iron', 1.6); [fence(l, 'iron', 1.5) for l in (LN((1972, 512), (1992, 560), (1995, 590)),)]
def wall_(L, h, w, m, f=None, cap=None, st=4.):
    f = f or gha; n = max(1, round(L.length / st)); Q = [np.array(L.interpolate(i / n, normalized=True).coords[0]) for i in range(n + 1)]
    for a, b in zip(Q, Q[1:]): c = (a + b) / 2; y0, y1 = float(f(*a)[0]) / S, float(f(*b)[0]) / S; M.box(m, (X(c[0]), Z(c[1])), b - a, np.hypot(*(b - a)) / 2 / S + .02, w / 2, min(y0, y1) - .8, y0 + h, y1b=y1 + h); cap and M.box('paint', (X(c[0]), Z(c[1])), b - a, np.hypot(*(b - a)) / 2 / S + .02, w / 2 + .05, max(y0, y1) + h - .02, y0 + h + .12, cap, y1b=y1 + h + .12)
wall_(LN((1970, 508), (1994, 560)), 1.6, .3, 'bkc'); wall_(LN((2003, 640), (2000, 690), (1994, 712)), 1.5, .3, 'bkc', cap='#8b8882'); wall_(LN((1846, 690), (1830, 735), (1820, 760), (1818, 825)), 1.5, .3, 'cblock'); wall_(LN((1596, 366), (1625, 356), (1690, 347)), 1.5, .3, 'paint'); wall_(LN((1728, 332), (1735, 300), (1750, 280)), 1.8, .3, 'paint')
# ══ 정문(동쪽): 흰 돌 문틀 ══
def box_(c, u, hx, hz, y0, y1, m='st', col=None, top='paint'): ibox(M, c, u, hx, hz, y0, y1, m, col, top)
g0, g1 = pm((1676, 808)), pm((1690, 879)); gu = unit(g1 - g0); gv = np.array((-gu[1], gu[0])); gy = hp(fD3, (1680, 846)) / S; gL = np.hypot(*(g1 - g0))
box_(g0 + gu * .6, gu, 1.1, 1.5, gy - 1, gy + 7.2); box_(g0 + gu * 3.0 - gv * .2, gu, .35, .7, gy - 1, gy + 4.4); box_(g1 - gu * 1.3, gu, 1.6, 1.3, gy - 1, gy + 4.4)
for s, t in ((0, .75), (-2.2, .3), (2.2, .3)): box_((g0 + g1) / 2 + gv * s * (-1), gu, gL / 2, t, gy + 4.3, gy + (6.0 if s == 0 else 5.2))
gate_sign = Fr(G_, *((g1 - gv * 0, g0) if 0 else (g1, g0)), 0); gate_sign = gate_sign if gate_sign.n[0] > 0 else Fr(G_, g0, g1, 0)
bt = pm((1664, 848)); box_(bt, gu, 1.7, 1.1, gy - .3, gy + 1.0, 'paint', '#efeeea'); M_b = Fr(M, bt - gu * 1.7 + gv, bt + gu * 1.7 + gv, gy); [Fr(M, *q, gy).glass('band', 0, np.hypot(*(np.array(q[1]) - q[0])), 1.0, 2.1, 0) for q in (lambda Q: list(zip(Q, Q[1:] + Q[:1])))(cw([bt - gu * 1.7 - gv * 1.1, bt + gu * 1.7 - gv * 1.1, bt + gu * 1.7 + gv * 1.1, bt - gu * 1.7 + gv * 1.1]))]; box_(bt, gu, 2.1, 1.5, gy + 2.1, gy + 2.5, 'paint', '#f4f3ef'); box_(bt, gu, 2.3, 1.7, gy - .3, gy + .16, 'paint', '#d8b64a')
for p, k in (((1672, 824), 1), ((1680, 868), 1), ((1652, 818), 0)): q = pm(p); box_(q, gu, .28, .22, gy - .5, gy + 2.7, 'paint', '#f2f1ed')
def ball(p, y, r, col='#4c6a34', base='#4a4744'): M.ico((p[0], y + r * .95, p[1]), r, col, int(abs(p[0] * 7 + p[1]))); M.bar('paint', (p[0], y, p[1]), (p[0], y + .45, p[1]), .42, base, 8)
for p in ((1655, 838), (1650, 838), (1645, 837), (1672, 851), (1640, 836)): ball(pm(p), gy + .05, .62)
def arm(p, u, y, L=3.6): q = pm(p); box_(q, u, .22, .22, y, y + 1.05, 'paint', '#2c2d30'); M.bar('paint', (q[0], y + .95, q[1]), (q[0] + u[0] * L, y + .95, q[1] + u[1] * L), .05, '#e8e6df', 4)
arm((1666, 838), -gu, gy); arm((1668, 858), gu, gy)
# ══ 후문: 흰 경비실과 돌기둥 ══
by = hp(gha, (1852, 462)) / S; bu = unit(pm((1870, 455)) - pm((1830, 465))); bv = np.array((-bu[1], bu[0])); hb = pm((1848, 463)); box_(hb, bu, 2.6, 2.1, by - 1.5, by + 1.3, 'gran', None, 'paint'); Q = cw([hb - bu * 2.3 - bv * 1.8, hb + bu * 2.3 - bv * 1.8, hb + bu * 2.3 + bv * 1.8, hb - bu * 2.3 + bv * 1.8]); [Fr(M, a, b, by).glass('w3', 0, np.hypot(*(b - a)), 1.3, 2.9, 0) for a, b in zip(Q, Q[1:] + Q[:1])]; box_(hb, bu, 2.9, 2.3, by + 2.9, by + 4.1, 'st'); box_(pm((1838, 455)), bu, .7, .5, by - 1, by + 8.2); box_(pm((1828, 457)), bu, .5, .9, by - 1, by + 6.4); arm((1842, 441), bv, by + .4, 3.2); [box_(pm((1840 + i * 3, 440 - i)), bu, .2, .2, by, by + 1.1, 'paint', '#26272a') for i in range(2)]
# ══ 서문: 더줌아트센터 앞 흰 기둥·경비실·화단 ══
for p, h in (((512, 1322), 4.6), ((530, 1310), 6.2), ((549, 1297), 8.6)): q = pm(p); y = hp(gha, p) / S; box_(q, (.85, -.52), .5, .32, y - .6, y + h)
wy = hp(fD1, (597, 1284)) / S; wu = unit(pm((632, 1222)) - pm((597, 1284))); wv = np.array((-wu[1], wu[0])); q = pm((600, 1283)); box_(q, wu, 2.3, 1.0, wy - .2, wy + 1.0, 'paint', '#efeeea'); Q = cw([q - wu * 2.2 - wv * .9, q + wu * 2.2 - wv * .9, q + wu * 2.2 + wv * .9, q - wu * 2.2 + wv * .9]); [Fr(M, a, b, wy).glass('band', 0, np.hypot(*(b - a)), 1.0, 2.0, 0) for a, b in zip(Q, Q[1:] + Q[:1])]; box_(q, wu, 2.6, 1.3, wy + 2.0, wy + 2.9, 'paint', '#f4f3ef'); arm((594, 1291), wv, wy + .1); arm((604, 1276), -wv, wy + .1)
for p in ((576, 1284), (588, 1276), (610, 1262), (617, 1290), (606, 1298)): ball(pm(p), hp(gha, p) / S, .7)
for i, p in enumerate(((634, 1240), (640, 1246), (648, 1244), (652, 1236), (650, 1226), (644, 1220))): q = pm(p); y = hp(gha, p) / S; F_.cone5((q[0], y, q[1]), .85, 2.3, '#3f5a34', i)
for i in range(7): p = (520 + i * 7.5, 1327 - i * 4.6); q = pm(p); y = hp(gha, (p[0], p[1] - 8)) / S; q = pm((p[0], p[1] - 9)); box_(q, (.85, -.52), 1.1, .55, y - .2, y + .55, 'deck', None, 'hedge')
# ══ 지하주차장 지붕·가운데 벽천·남쪽 승강탑 ══
def canopy(Q_, h, top, post='#55585c', side=None):
    Q = cw([pm(px(*p)) for p in Q_]); ys = [float(gha(*m2r(q))[0]) / S for q in Q]; y = max(ys); slab(M, Q, y + h, y + h + .28, 'paint', top, '#8d9194'); [M.bar('paint', (q[0], yy - .3, q[1]), (q[0], y + h, q[1]), .09, post, 5) for q, yy in zip(inset(Q, .5), ys)]; L = [np.hypot(*(b - a)) for a, b in zip(Q, Q[1:] + Q[:1])]; lo = np.argsort(L)[2:]
    if side: [Fr(M, Q[i], Q[(i + 1) % 4], 0).q(side, 0, L[i], min(ys) - .4, y + h, -.15) for i in lo]; flat(M, 'glsd', inset(Q, .3), y + .06)
    return y
for q in RAMPS: canopy(q, 2.5, 'zinc', side='gls')
canopy(CAMO, 3.6, 'camo', '#e8e8e4'); box_(pm((1422, 800)), pm((1425, 812)) - pm((1400, 778)), 7.5, 1.5, hp(gha, (1410, 795)) / S - .5, hp(gha, (1410, 795)) / S + 3.0, 'st')
Q = [pm(px(*p)) for p in BRDG]; yb = -11.3 / S; u = unit(Q[3] - Q[0]); c = sum(Q) / 4; L = np.hypot(*(Q[3] - Q[0])); [box_(c + np.array((-u[1], u[0])) * s * 2.2, u, L / 2, .25, yb - .3, yb + 1.5) for s in (-1, 1)]; box_(c, u, L / 2, 2.1, yb - .2, yb + .9, 'gran', None, 'water'); box_(c + u * L * .5, u, .25, 2.45, yb - .3, yb + 2.6); box_(c - u * L * .47, u, 1.6, .9, yb, yb + 1.9, 'st', None, 'water')
sy = -28.2 / S; c = pm((1228, 1268)); box_(c, (0, 1), 1.5, 1.5, sy - .5, sy + 9.6, 'gls', None, 'paint'); box_(c, (0, 1), 1.1, 1.1, sy, sy + 9.4, 'glsd', None, 'paint'); [M.bar('metal', (c[0] + a * 1.5, sy, c[1] + b * 1.5), (c[0] + a * 1.5, sy + 9.8, c[1] + b * 1.5), .09, '#dfe2e4', 4) for a in (-1, 1) for b in (-1, 1)]; box_((c + pm((1216, 1222))) / 2 + (0, 1.5), pm((1216, 1222)) - c, 7.6, 1.0, -15.6 / S - .35, -15.6 / S - .02, 'paint', '#d9d7d0', 'gran')
for s in (-1, 1): L_ = STN.parallel_offset(4.1, 'left' if s > 0 else 'right'); fence(L_, 'iron', 1.0, lambda x, z: fSL(x, z))
# 모노리스 꼴 조형(실제 작품 대신 단순한 금속 판)
def plates(p, n, col, h=3.4): q = pm(p); y = hp(gha, p) / S; [box_(q + np.array((cos(a), sin(a))) * 1.1, (cos(a + .9), sin(a + .9)), .9, .07, y - .2, y + h * (.7 + .3 * ((i * 3) % 5) / 4), 'metal', col, 'metal') for i, a in enumerate(np.linspace(0, 2 * pi, n, endpoint=False))]
plates((1352, 642), 6, '#c3c8cd', 3.6); plates((1475, 955), 6, '#d3d7db', 2.4); plates((641, 1232), 3, '#b9b4aa', 2.8)
# ══ 벤치·파라솔·가로등·놀이터 ══
def parasol(p): q = pm(p); y = hp(gha, p) / S; M.bar('metal', (q[0], y, q[1]), (q[0], y + 2.7, q[1]), .04, '#d8dadc', 5); T = (q[0], y + 3.0, q[1]); a = [(q[0] + 1.7 * cos(t), y + 2.45, q[1] + 1.7 * sin(t)) for t in np.linspace(0, 2 * pi, 9)]; [M.tri('paint', [T, b, c_], col='#f5f3ee') for b, c_ in zip(a, a[1:])]; [M.tri('paint', [T, c_, b], col='#d9d6cf') for b, c_ in zip(a, a[1:])]
[parasol(p) for p in ((1265, 893), (1147, 925), (893, 1198))]
def bench(p, u): q = pm(p); y = hp(gha, p) / S; box_(q, u, .9, .24, y + .36, y + .44, 'deck', None, 'deck'); [box_(q + unit(u) * s * .7, u, .06, .2, y - .1, y + .36, 'paint', '#5d5f62') for s in (-1, 1)]
for p, u in (((1120, 945), (1, 0)), ((1200, 948), (1, 0)), ((1215, 1090), (0, 1)), ((1160, 1120), (1, .3)), ((735, 1230), (.4, 1)), ((800, 1330), (1, -.3)), ((820, 1232), (.8, .6)), ((1440, 385), (1, .2)), ((1465, 432), (1, -.3)), ((1560, 1012), (1, -.8)), ((1525, 1120), (1, 0)), ((1630, 606), (1, .1))): bench(p, u)
def lamp(p, h=4.4):
    q = pm(p); y = hp(gha, p) / S; M.bar('metal', (q[0], y - .2, q[1]), (q[0], y + h, q[1]), .055, '#8e9498', 5); M.bar('metal', (q[0], y + h - .25, q[1]), (q[0], y + h, q[1]), .24, '#c6cacc', 8); M.bar('lamp', (q[0], y + h - .33, q[1]), (q[0], y + h - .25, q[1]), .2, '#fff2cf', 8)
for L, w, st in ((DR1, W1 + 2.4, 46), (DR2, W2 + 2.4, 46), (DR4, W4_ + 1.4, 44), (PA[2], 3.6, 44), (PA[5], 3.4, 50), (PA[8], 3.4, 50)):
    for i, d in enumerate(np.arange(18, L.length - 8, st)):
        a, b = [np.array(L.interpolate(d + k).coords[0]) for k in (-.5, .5)]; u = unit(b - a); q = (a + b) / 2 + np.array((-u[1], u[0])) * w * (1 if i % 2 else -1)
        if SA.contains(Point(q)): lamp(px(*q))
def slide(p, rot, col): 
    q = pm(p); y = hp(gha, p) / S; u = np.array((cos(rot), sin(rot))); v = np.array((-u[1], u[0])); [M.bar('paint', (*(q + u * a + v * b)[:1], y, (q + u * a + v * b)[1]), ((q + u * a + v * b)[0], y + 2.9, (q + u * a + v * b)[1]), .06, '#d9b13c', 5) for a in (-.8, .8) for b in (-.8, .8)]; box_(q, u, .9, .9, y + 1.3, y + 1.42, 'paint', '#4f86b8'); flat(M, 'paint', cw([q + u * a * 1.1 + v * b * 1.1 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]), y + 2.9, True, col); a_, b_ = q + u * .9, q + u * 3.6; M.quad('paint', (*(a_ - v * .35)[:1], y + 1.4, (a_ - v * .35)[1]), ((b_ - v * .35)[0], y + .25, (b_ - v * .35)[1]), ((b_ + v * .35)[0], y + .25, (b_ + v * .35)[1]), ((a_ + v * .35)[0], y + 1.4, (a_ + v * .35)[1]), col='#e7793c'); M.quad('paint', ((a_ + v * .35)[0], y + 1.38, (a_ + v * .35)[1]), ((b_ + v * .35)[0], y + .23, (b_ + v * .35)[1]), ((b_ - v * .35)[0], y + .23, (b_ - v * .35)[1]), ((a_ - v * .35)[0], y + 1.38, (a_ - v * .35)[1]), col='#c9652f')
slide((1530, 1088), .6, '#c9483c'); slide((1585, 1042), 2.2, '#3f7fb5'); slide((600, 952), 1.0, '#e0a43a')
# 테니스장 줄
q = [pm(px(*p)) for p in list(TENC.exterior.coords)[:-1]]; yt = -15.5 / S + .03; cT = sum(q) / 4; tu, tv = unit(q[1] - q[0]), unit(q[3] - q[0]); a0, b0_ = np.hypot(*(q[1] - q[0])), np.hypot(*(q[3] - q[0])); a0, b0_, tu, tv = (a0, b0_, tu, tv)
for s in (-.25, .25):
    cc = cT + (tv if b0_ > a0 else tu) * max(a0, b0_) * s * 0 + (tu if b0_ > a0 else tv) * 0 + (tu * a0 * 0 + tv * b0_ * s)
    for hx, hz in ((a0 * .42, b0_ * .19),):
        for o_, du, l in ((tv * hz, tu, hx), (-tv * hz, tu, hx), (tu * hx, tv, hz), (-tu * hx, tv, hz), (tu * hx * .5, tv, hz * .75), (-tu * hx * .5, tv, hz * .75), (tv * 0, tu, hx * .5)): w = np.array((-du[1], du[0])) * .05; p0, p1 = cc + o_ - du * l, cc + o_ + du * l; M.quad('paint', *[(p[0], yt, p[1]) for p in ((p0 - w, p1 - w, p1 + w, p0 + w) if np.cross((*(p1 - p0), 0), (*w, 0))[2] < 0 else (p0 + w, p1 + w, p1 - w, p0 - w))], col='#e9ece6')
    M.bar('metal', (*(cc - tv * b0_ * .21)[:1], yt + .9, (cc - tv * b0_ * .21)[1]), ((cc + tv * b0_ * .21)[0], yt + .9, (cc + tv * b0_ * .21)[1]), .03, '#f0f0ee', 4)
# 안뜰 네 잎 낮은 산울타리, 타원 뜰 둘레
def hring(g, h=.55, w=1.1, f=None): L = LineString(g.exterior) if g.geom_type == 'Polygon' else g; wall_(L, h, w / S, 'hedge', f, st=3.4)
for dx, dz, r in ((-15, -14, 14), (20, -16, 21), (-22, 14, 20), (16, 14, 19)): hring(CI((CLOV[0] + dx, CLOV[1] + dz), r).difference(CI(CLOV, 10)).buffer(0) if 0 else CI((CLOV[0] + dx, CLOV[1] + dz), r), .5, .9, C(-24.9))
hring(OVAL.buffer(-1.6), .5, 1.2, C(-10.9))
for r in (25, 32): hring(CI(AMPH, r + 2), .28, .5, C({25: -8.7, 32: -8.0}[r]))
# ══ 나무 ══ 규칙(.claude/CLAUDE.md): 20면 덩어리 2개 / 소나무 원뿔 3단, 9m 넘게 띄움
GC = ['#5f7f3c', '#6b8a42', '#557539', '#74924a', '#4f7040']; PCOL = ['#3f5f38', '#4a6a3e', '#456439']; RC = ['#9c4a34', '#a8603a', '#8d4038']
def tree(p, y, h, r, col, k): x, z = p; M_ = F_; M_.bar('paint', (x, y - .6, z), (x, y + h * .56, z), .13 + h * .008, '#6a5646', 5); M_.ico((x, y + h * .6, z), r, col, k, .86); M_.ico((x + r * .25, y + h * .84, z - r * .2), r * .66, col, k + 1, .86)
def pine(p, y, h, r, k): x, z = p; c = PCOL[k % 3]; F_.bar('paint', (x, y - .6, z), (x, y + h * .5, z), .13, '#8a5a40', 5); [F_.cone5((x, y + h * a, z), r * s, h * .32, c, k + i) for i, (a, s) in enumerate(((.38, 1.), (.55, .8), (.72, .56)))]
NO = unary_union([d['ft'].buffer(5.5) for d in DONG.values()] + [g.buffer(4) for g in NBP.values()] + [ARTP.buffer(9), D1.buffer(4.6), D2.buffer(4.6), D3.buffer(4), D4.buffer(2.6), RBD.buffer(5), PLZ.buffer(1), INNER_P.buffer(-7), OVAL.buffer(5), COURT, TEN.buffer(3), PLAY1.buffer(2), PLAY2.buffer(2), PLAY3.buffer(3), CI(RINGC, 40), CI(AMPH, 42), STN.buffer(7), SENT.buffer(-4), LN_, AWS, AW, APARK, CPARK, DPARK, GTURF, YARD1, YARD2, MPARK, DYARD, FRONT, RFRONT, Polygon(CAMO).buffer(4), Polygon(BRDG).buffer(4)] + [Polygon(q).buffer(4) for q in RAMPS] + [L.buffer(4.4) for L in PA])
OKT = SITE.buffer(-2.6).difference(NO); shapely.prepare(OKT); TR = []; b = SITE.bounds; gr = {}
def put(x, z, d):
    k = (int(x // 16), int(z // 16))
    if any((x - a) ** 2 + (z - c_) ** 2 < d * d for i in (-1, 0, 1) for j in (-1, 0, 1) for a, c_ in gr.get((k[0] + i, k[1] + j), [])): return False
    gr.setdefault(k, []).append((x, z)); return True
FIX = [((1085, 915), 0), ((1105, 922), 0), ((1100, 940), 0), ((1215, 838), 0), ((1180, 1075), 0), ((1215, 1120), 0), ((1168, 1100), 0), ((1168, 1305), 0), ((1240, 1306), 0), ((1540, 1040), 0), ((1628, 975), 0)]
for p, _ in FIX: q = c2(p); put(*q, 1) and TR.append((*q, 'b'))
q_ = np.array([(rnd.uniform(b[0], b[2]), rnd.uniform(b[1], b[3])) for _ in range(26000)]); ok = shapely.contains_xy(OKT, q_[:, 0], q_[:, 1]); GRN = unary_union([d['ft'] for d in DONG.values()]).buffer(46).buffer(-14); inG = shapely.contains_xy(GRN, q_[:, 0], q_[:, 1]); sB = shapely.contains_xy(SB, q_[:, 0], q_[:, 1]); nr = np.array([0.])
for (x, z), o, g, s in zip(q_, ok, inG, sB):
    if o and put(x, z, 15.2 if g else 14.6): TR.append((x, z, 'g' if g else 's' if s else 'f'))
yy = gha([t[0] for t in TR], [t[1] for t in TR]) / S
for k, ((x, z, t), y) in enumerate(zip(TR, yy)):
    p = (X(x), Z(z)); u = rnd.rand(); v = rnd.rand()
    if t == 'g' and u < .4 or t == 'f' and u < .22: pine(p, y, 7 + 3.5 * v, 2.2 + .6 * v, k)
    elif t == 'g' and u < .5: tree(p, y, 4.6 + 1.2 * v, 1.7 + .4 * v, RC[k % 3], k)
    else: tree(p, y, 6.2 + 3.2 * v, 2.2 + .9 * v, GC[k % 5], k)
print('나무', len(TR), '숲', sum(t[2] == 'f' for t in TR))
for d in np.arange(6, off(R_20, (1690, 1236), (1340, 1304), 5).length, 7.5):      # 남쪽 비탈 아래 낮은 덤불
    q = off(R_20, (1690, 1236), (1340, 1304), 5.5).interpolate(d); y = gh(q.x, q.y) / S; F_.ico((X(q.x), y + .35, Z(q.y)), .9 + .3 * rr.random(), GC[int(d) % 5], int(d), .7)
# ══ 간판 ══ 글자만(보통 글꼴). 로고 그림은 thehill_sign_editor.html에서 넣는다
MAT['s_hill'] = (hill_ := __import__('mesh').hill, 0, '#ffffff', .6, 0, 1, 'MASK'); SAR = {'s_hill': 1024 / 360}; import mesh as MM
def W(k, *a, **q): MAT[k] = MM.word(k, *a, **q); SAR[k] = MM.SA[k]
W('s_ad', '리플레이스 한남', (120, 104, 92), 130, bg=(246, 240, 236), pad=150, sub='REPLACE HANNAM'); W('s_rep', 'REPLACE HANNAM', (70, 66, 60), 90); W('s_cafe', '카페', (70, 72, 74), 130); W('s_style', 'STYLE CURATION', (236, 234, 228), 90); W('s_cap', 'CAPELLA', (96, 84, 70), 120, sp=10); W('s_dsc', '서울독일학교', (52, 56, 62), 110); W('s_char', "CHARLIE'S BIG RED HOUSE", (246, 240, 230), 90); W('s_play', 'LEARN PLAY GROW', (70, 130, 170), 110, bg=(250, 248, 240), pad=60); W('s_mal', 'EMBASSY OF MALAYSIA', (214, 184, 110), 70, bg=(34, 32, 32), pad=40, sub='말레이시아 대사관'); W('s_zoom', '더줌아트센터', (70, 74, 80), 130); W('s_pk', 'PARKING', (96, 98, 102), 110)
def grapv():
    im = Image.new('RGBA', (160, 1000), (248, 244, 240, 0)); d = MM.ImageDraw.Draw(im); [d.text((80, 50 + i * 66), c, font=MM.ImageFont.truetype(MM.FB, 62, index=1), fill=(248, 244, 240, 255), anchor='mm') for i, c in enumerate('GALLERY GRAPPE')]; return im
from PIL import Image
MAT['s_grap'] = (grapv, 0, '#ffffff', .6, 0, 1, 'MASK'); SAR['s_grap'] = .16
def sg(k, a, b, y, u, y0, h, d=.05, w=None): G = Fr(G_, a, b, y); w = w or h * SAR[k]; G.q(k, u - w / 2, u + w / 2, y0, y0 + h, d, uv=((0, 1), (1, 1), (1, 0), (0, 0)))
for k, G, u, y0, h, d in near.SG:
    if k == 's_grap': sg(k, G.a, G.b, G.y, u, 3.4, 8.8, d)
    elif k == 's_ad': w = G.L - 2.4; sg(k, G.a, G.b, G.y, u, 1.7, h + 1.0, d, w)
    else: sg(k, G.a, G.b, G.y, u, y0, min(h, (G.L - .4) / SAR[k]), d)
for n, L in json.load(open(O + '/logo.json')).items(): [sg('s_hill', a[:2], a[2:4], DONG[int(n)]['h'] / S, a[4], a[5] + .2, a[6] / SAR['s_hill'], .07) for a in L if int(n) in (102, 115, 116, 117)]
sg('s_hill', gate_sign.a + gate_sign.n * .76, gate_sign.b + gate_sign.n * .76, gy, gate_sign.L - 4.6, 4.5, 1.25, .03)
a_, b_ = pm((2003, 612)), pm((2004, 590)); G = Fr(M, a_, b_, hp(gha, (1998, 606)) / S); G = G if G.n[0] > 0 else Fr(M, b_, a_, G.y); G.box('bkc', -.3, G.L + .3, -.8, 2.3, -.3, 0, None, 'flrtk'); sg('s_mal', G.a, G.b, G.y, G.L / 2, .7, 1.25, .04)
az = cw([pm(px(*p)) for p in ART]); E_ = max(zip(az, az[1:] + az[:1]), key=lambda e: unit(np.array((-(e[1] - e[0])[1], (e[1] - e[0])[0]))) @ np.array((.8, .6))); sg('s_zoom', *E_, ARTH / S, np.hypot(*(E_[1] - E_[0])) * .5, 3.9, .75, .3)
M.write(O + '/danji.glb'); F_.write(O + '/forest.glb'); G_.write(O + '/signs.glb')

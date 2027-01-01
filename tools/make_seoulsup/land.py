# 바닥 GLB들과 나무: python3 land.py 출력폴더
import sys
from zone import *
from zone import _pw, _ew, _gapz
from kit import _pav, _base, _im
OUT = sys.argv[1] if len(sys.argv) > 1 and "/" in sys.argv[1] else '/home/claude/w/glb'; os.makedirs(OUT, exist_ok=True)
def small(k): im, sz = TEX[k]; TEX[k] = (im.resize((512, 512), Image.LANCZOS), sz)
for k in ('grass', 'forest', 'path', 'dirt', 'asphalt', 'conc', 'paver', 'paverg', 'granite', 'deck', 'lot', 'grasscrete', 'pconc', 'paverr', 'rubble'): small(k)
pts = lambda *a: Polygon(a); sub = lambda g, *o: g.difference(unary_union(o)) if o else g
HOUSES = [Polygon(q).buffer(0) for q in json.load(open(os.path.join(HERE, 'houses_raw.json')))[0]]
IP1, IP2, ACRO, TRI = piece(2600, 700), piece(2600, 900), piece(2660, 1900), piece(1400, 1900).intersection(box_(2670, 2480, 3060, 3000)).buffer(0)
TRIN = TRI.intersection(Polygon([(2690, 2490), (3060, 2590), (3060, 2900), (2900, 2890), (2690, 2800)])); EMPTY = Polygon([(2560, 1872), (2590, 1862), (2770, 1925), (2782, 1950), (2760, 2080), (2735, 2150), (2640, 2130), (2484, 2092)])     # 아크로 남쪽 빈터(울타리)
RIVERG = max(geoms(TRI.difference(TRIN), 1), key=lambda g: g.area)
AXIS = Polygon([(2548, 1640), (2566, 1646), (2482, 1905), (2464, 1899)])        # 은행나무길
GARD = dict(
    ip1=[pts((2465, 620), (2476, 618), (2488, 700), (2476, 702)), pts((2495, 585), (2590, 575), (2592, 600), (2500, 612)), Point(2548, 722).buffer(15), pts((2640, 625), (2690, 620), (2694, 660), (2660, 660)), pts((2585, 640), (2600, 690), (2590, 740), (2572, 700)), pts((2680, 690), (2698, 690), (2704, 780), (2690, 780))],
    ip2=[Point(2585, 905).buffer(13), pts((2505, 830), (2640, 832), (2640, 842), (2506, 840)), pts((2500, 850), (2508, 850), (2512, 915), (2500, 915)), pts((2540, 965), (2600, 1000), (2590, 1008), (2530, 975))],
    acro=[pts((2700, 1615), (2760, 1630), (2770, 1680), (2735, 1690), (2705, 1660)), pts((2640, 1700), (2700, 1715), (2690, 1760), (2650, 1740)), pts((2785, 1650), (2800, 1652), (2805, 1740), (2792, 1730)), pts((2580, 1700), (2600, 1690), (2590, 1745), (2572, 1740)), pts((2795, 1830), (2808, 1830), (2800, 1900), (2786, 1896))],
    tri=[pts((2705, 2530), (2790, 2560), (2770, 2600), (2745, 2640), (2735, 2690), (2705, 2690)), Point(2830, 2735).buffer(24), pts((2760, 2690), (2810, 2690), (2800, 2712), (2765, 2712)), pts((2870, 2700), (2900, 2712), (2895, 2770), (2872, 2765)), pts((2790, 2800), (2860, 2830), (2850, 2842), (2780, 2816)), pts((2900, 2790), (2940, 2800), (2930, 2850), (2890, 2840))],
    hy=[pts((2140, 1112), (2372, 1120), (2372, 1126), (2140, 1132)), pts((2165, 1108), (2205, 1110), (2200, 1128), (2160, 1126))], hy3=[pts((2300, 1196), (2330, 1198), (2326, 1216), (2290, 1208))],
    gal=[pts((2396, 1416), (2500, 1448), (2494, 1462), (2392, 1434)), pts((2366, 1490), (2384, 1492), (2400, 1545), (2358, 1534)), pts((2420, 1560), (2540, 1594), (2536, 1600), (2400, 1554)), pts((2575, 1480), (2615, 1490), (2600, 1520), (2570, 1510))],
    sch=[pts((1942, 1076), (2092, 1126), (2088, 1138), (1938, 1088)), pts((2040, 1150), (2075, 1160), (2060, 1196), (2030, 1180)), pts((1896, 1190), (1920, 1196), (1912, 1232), (1888, 1226))], cult=[pts((2410, 905), (2485, 905), (2487, 918), (2410, 920)), pts((2424, 935), (2452, 935), (2462, 985), (2432, 990)), pts((2464, 935), (2480, 935), (2486, 985), (2474, 985)), pts((2312, 950), (2332, 950), (2336, 995), (2314, 998))])
GARDEN = {k: unary_union([g.buffer(2, join_style=1) for g in v]) for k, v in GARD.items()}
CULTLOT = piece(1560, 1600).buffer(-9); CULTLOT = max(geoms(CULTLOT, 1), key=lambda g: g.area)      # 성수문화예술마당(옛 레미콘 공장 터)
wat = unary_union(POND + [MIRROR]); crt = unary_union(list(COURT.values())); ply = unary_union(PLAY)
L = []; add = lambda m, g, col=None, rot=0.: L.append((m, g, col, rot))                       # 아래에서 위로
WEDGE = piece(1560, 1600).union(unary_union([p for p in PIECES if p.area < 20000 and p.centroid.x < 2400 and p.centroid.y < 1420 and not p.within(box_(2030, 1000, 2830, 1480))])); green = PARK.union(ECO).union(WET).union(WEDGE)
NORTHLOT = piece(1400, 1900).intersection(Polygon([(2042, 1236), (2420, 1330), (2830, 1440), (2850, 1640), (2600, 1600), (2660, 1480), (2400, 1400), (2200, 1338), (2062, 1284), (2042, 1302)])).difference(PARK).difference(GAL)
add('grass', SITE); add('lot', unary_union([p for p in PIECES if p.within(box_(2030, 1000, 2830, 1480))] + [P1, NORTHLOT])); add('grass', WET)
add('forest', green.difference(_pw).difference(_ew)); add('grass', LAWN); add('grass', ECOB.union(PLANT)); add('pconc', unary_union([r.line.buffer(r.w / 2 + r.sw + 2, cap_style=2) for r in DECKS if r.name in ('서울숲다리', '성수대교')]).intersection(SITE)); add('path', PATH.difference(PLANT), None, .3)
add('path', cls_poly([2], ECOB, .8, 20).intersection(ECOB).buffer(-7).buffer(7).symmetric_difference(Point(0, 0)) if False else unary_union([LineString(c).buffer(w) for c, w in (([(1775, 2208), (1808, 2120), (1804, 2088), (1862, 1968)], 4), ([(1808, 2090), (1985, 2165), (2012, 2122), (2090, 2150), (2130, 2170), (2210, 2215)], 4), ([(1785, 2205), (1950, 2295)], 4), ([(2130, 2170), (2125, 2235), (2120, 2290)], 3), ([(2060, 2160), (2045, 2215)], 3), ([(1720, 2020), (1760, 2075), (1804, 2088)], 4), ([(1862, 1968), (1745, 1930), (1712, 1960), (1700, 2040), (1735, 2092), (1790, 2092)], 4))]), None, .3)
add('granite', unary_union([FOUNT]), None, -.35); add('paver', AXIS, None, -.35); add('deck', STAGE, None, -.35); add('conc', SKATE, '#b8c4b4'); add('dirt', HORSE); add('dirt', ply)
add('asphalt', CARD); add('grass', BOT); add('path', unary_union([LineString(c).buffer(w) for c, w in (([(2640, 2200), (2612, 2360)], 2.2), ([(2672, 2215), (2642, 2372)], 2.2), ([(2632, 2240), (2690, 2256)], 2.2), ([(2622, 2290), (2682, 2306)], 2.2), ([(2612, 2340), (2672, 2356)], 2.2))] + [Point(2658, 2262).buffer(9)]))
add('asphalt', CULTLOT, '#e4e2dc'); add('conc', YARD); add('asphalt', CNG); add('path', SIDE); add('asphalt', LOT, '#dcdcdc'); add('dirt', SPORT2, '#d8c8b8'); add('paver', CULT, None, .05); add('asphalt', SLOT); add('lot', SCHOOL); add('grass', FIELD, '#b8e0b0'); add('asphalt', HYUN.union(HY3)); add('granite', GAL.intersection(SITE), None, -.35)
add('granite', IP1.union(IP2), None, .1); add('granite', ACRO, None, -.45); add('dirt', EMPTY); add('paverg', TRIN, None, .3); add('grass', RIVERG); [add('grass', g) for g in GARDEN.values()]
TC = dict(bad=('#8fb89a', '#c9744a'), ten=('#7fae92', '#c87850'), ten2=('#a9c08a', None), gate=('#b7a878', None), multi=('#5f9468', None), jok=('#c9784e', '#7aa88c'), bas=('#c46a4e', '#6f9fa8'))
for k, g in COURT.items(): add('conc', g, TC[k][0])
# 위에 얹히는 것이 아래를 잘라 낸다
LAY = []; top = wat
for m, g, c, r in reversed(L): q = g.intersection(SITE).difference(top).buffer(0); top = top.union(g.buffer(0)); LAY.append((m, q, c, r))
T_ = dict(북공원=PARK.intersection(box_(0, 0, 5000, 1600)), 남공원=PARK.intersection(box_(0, 1600, 5000, 5000)), 유수지=P1.intersection(box_(0, 0, 2283, 1060)).difference(HYUN), 체육마당=P1.intersection(box_(2283, 0, 3000, 1012)), 정수센터=piece(1400, 1900).intersection(box_(2210, 2040, 2740, 3000)).difference(PARK), 식물원=piece(1400, 1900).intersection(box_(1700, 1900, 2210, 3000)).difference(PARK), 생태숲=piece(1400, 1900).intersection(box_(900, 1500, 1700, 3000)).difference(PARK), 아이파크=IP1.union(IP2), 아크로=ACRO, 트리마제=TRI)
_u = unary_union(list(T_.values())); T_['동네'] = SITE.difference(_u).intersection(box_(1850, 1000, 2830, 1640)).buffer(-.01); T_['길가'] = SITE.difference(_u).difference(T_['동네'])
OR = {}                                                   # GLB 이름 → 원점(브이월드 기준 raw)
def orig(g): p = g.buffer(-8); c = (p if not p.is_empty else g).representative_point(); return (c.x, c.y)      # k 좌표
def vorg(o): v = k2v(o); return (float(round(v[0] / 2) * 2), float(round(v[1] / 2) * 2))
def save(M, name, o):                                     # 꼭짓점을 k → 브이월드 raw로 바꾸고 원점 둘레 m로 쓴다
    o = vorg(o)
    for q in M.G.values(): q[0] = [np.c_[(v := (k2v(np.c_[p[:, 0] * S + OX, p[:, 2] * S + OZ]) - o) / SV)[:, 0], p[:, 1] * S / SV, v[:, 1]].astype(np.float32) for p in q[0]]
    OR[name] = o; M.save(f'{OUT}/{name}.glb', name); f = f'{OUT}/_org.json'; J = json.load(open(f)) if os.path.exists(f) else {}; J[name] = o; json.dump(J, open(f, 'w'), ensure_ascii=False); return o
def seg(M, mat, pts_, w, y, col, lift=.02):                # 바닥에 그은 선(raw 점들)
    l = LineString([(X(a), Z(b)) for a, b in pts_]); M.ribbon(mat, l, w, y, col, lift)
def frame(g):                                             # 네모에 가까운 다각형의 가운데·방향·크기(raw)
    r = g.minimum_rotated_rectangle; c = np.array(r.exterior.coords)[:4]; a, b = c[1] - c[0], c[2] - c[1]; la, lb = np.linalg.norm(a), np.linalg.norm(b); u = a / la if la >= lb else b / lb; u = u if u[0] > 0 else -u; return np.array(r.centroid.coords[0]), u, max(la, lb), min(la, lb)
def courts(M):
    W = '#f4f4f0'
    def rect(c, u, l, w, y, lw=.08, col=W): n = np.array((-u[1], u[0])); P = [c + u * a * l / 2 + n * b * w / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]; [seg(M, 'paint', [P[i], P[i + 1]], lw, y, col) for i in range(4)]
    def line(c, u, a, b, y, lw=.08): n = np.array((-u[1], u[0])); seg(M, 'paint', [c + u * a[0] + n * a[1], c + u * b[0] + n * b[1]], lw, y, W)
    def net(c, u, w, y, h=.95): n = np.array((-u[1], u[0])); a, b = c - n * w / 2, c + n * w / 2; M.quads('net', [[(X(a[0]), y, Z(a[1])), (X(b[0]), y, Z(b[1])), (X(b[0]), y + h, Z(b[1])), (X(a[0]), y + h, Z(a[1]))]]); [M.cyl('paint', X(p[0]), Z(p[1]), y, y + h + .1, .05, n=6, col='#3c5a48') for p in (a, b)]
    m = S
    c, u, l, w = frame(COURT['ten']); n = np.array((-u[1], u[0])); y = float(gys([c]).max()) + .0
    for i in range(4): q = c + u * ((i - 1.5) * l / 4.15) + n * (1 * (0)); rect(q, n, 23.77 * m * .78, 10.97 * m * .82, y); net(q, n, 11 * m * .85, y); line(q, n, (-6.4 * m * .78, 0), (6.4 * m * .78, 0), y)
    c, u, l, w = frame(COURT['bad']); n = np.array((-u[1], u[0])); y = float(gys([c])[0])
    for i in range(6): q = c + u * ((i - 2.5) * l / 6.2); [(rect(q + n * s * w * .24, n, 13.4 * m * .55, 6.1 * m * .8, y), net(q + n * s * w * .24, n, 6.1 * m * .8, y, 1.5)) for s in (-1, 1)]
    for k, L_, W_ in (('multi', 40, 20), ('jok', 15, 7), ('bas', 28, 15)):
        c, u, l, w = frame(COURT[k]); n = np.array((-u[1], u[0])); y = float(gys([c])[0]); L2, W2 = min(L_ * m, l * .86), min(W_ * m, w * .84); rect(c, u, L2, W2, y, .1); line(c, u, (0, -W2 / 2), (0, W2 / 2), y, .1)
        if k != 'jok': t = np.linspace(0, 2 * pi, 25); [seg(M, 'paint', [c + np.array((cos(a), sin(a))) * 3 * m for a in (t[i], t[i + 1])], .1, y, W) for i in range(24)]
        for s in (-1, 1):
            e = c + u * s * L2 / 2
            if k == 'bas': hoop(M, e, -u * s, y); rect(c + u * s * (L2 / 2 - 2.9 * m), u, 5.8 * m, 4.9 * m, y, .08)
            if k == 'multi': goal(M, e, -u * s, y, 3, 2)
        if k == 'jok': net(c, u, W2, y, 1.1)
    c, u, l, w = frame(FIELD); n = np.array((-u[1], u[0])); y = float(gys([c])[0]); rect(c, u, l * .92, w * .86, y, .12); line(c, u, (0, -w * .43), (0, w * .43), y, .12); t = np.linspace(0, 2 * pi, 33); [seg(M, 'paint', [c + np.array((cos(a), sin(a))) * 7 * m for a in (t[i], t[i + 1])], .12, y, W) for i in range(32)]
    for s in (-1, 1): goal(M, c + u * s * l * .46, -u * s, y, 6, 2.2); rect(c + u * s * (l * .46 - 6 * m), u, 12 * m, 24 * m, y, .12)
    for k, h in (('ten', 3.5), ('multi', 4), ('bas', 3.5), ('ten2', 2.5)): fence(M, list(COURT[k].buffer(1.5, join_style=2).exterior.coords), h)
    fence(M, list(FIELD.buffer(2.5, join_style=2).exterior.coords), 5)
def hoop(M, e, d, y): x, z = X(e[0]), Z(e[1]); M.cyl('paint', x, z, y, y + 3.6, .08, n=6, col='#3a5a8a'); q = (x + d[0] * 1.1, z + d[1] * 1.1); M.bar('paint', (x, y + 3.5, z), (q[0], y + 3.2, q[1]), .08, '#3a5a8a'); M.box('paint', q, (-d[1], d[0]), 1.8, .06, y + 2.9, y + 3.95, '#f4f4f4'); r = (q[0] + d[0] * .3, q[1] + d[1] * .3); M.cyl('paint', r[0], r[1], y + 3.03, y + 3.07, .23, n=10, col='#e0582c')
def goal(M, e, d, y, w, h):
    n = np.array((-d[1], d[0])); x, z = X(e[0]), Z(e[1]); a, b = (x - n[0] * w / 2, z - n[1] * w / 2), (x + n[0] * w / 2, z + n[1] * w / 2); W = '#f6f6f4'; [M.bar('paint', (p[0], y, p[1]), (p[0], y + h, p[1]), .1, W) for p in (a, b)]; M.bar('paint', (a[0], y + h, a[1]), (b[0], y + h, b[1]), .1, W); k = (d[0] * -1.2, d[1] * -1.2)
    M.quads('net', [[(a[0] + k[0], y, a[1] + k[1]), (b[0] + k[0], y, b[1] + k[1]), (b[0], y + h, b[1]), (a[0], y + h, a[1])]])
def _net(): im = Image.new('RGBA', (128, 128), (235, 238, 236, 0)); d = ImageDraw.Draw(im); [(d.line((i, 0, i, 128), fill=(235, 238, 236, 255), width=3), d.line((0, i, 128, i), fill=(235, 238, 236, 255), width=3)) for i in range(0, 129, 16)]; return im
def _mesh(): im = Image.new('RGBA', (128, 128), (62, 92, 74, 0)); d = ImageDraw.Draw(im); [(d.line((i, 0, i + 128, 128), fill=(62, 92, 74, 255), width=3), d.line((i + 128, 0, i, 128), fill=(62, 92, 74, 255), width=3)) for i in range(-128, 129, 32)]; return im
TEX['net'] = (_net(), (1.2, 1.2)); PROP['net'] = dict(alpha='MASK', two=True); TEX['mesh'] = (_mesh(), (.8, .8)); PROP['mesh'] = dict(alpha='MASK', two=True)
def fence(M, P, h, step=3., col='#3e5c4a', mat='mesh', gaps=()):
    l = LineString(P); D = np.arange(0, l.length, step * S); Q_ = [l.interpolate(d).coords[0] for d in D] + [l.coords[-1]]; G = gys(Q_)
    for i, ((a, b), (ya, yb)) in enumerate(zip(zip(Q_, Q_[1:]), zip(G, G[1:]))):
        if any(Point(a).distance(Point(g[:2])) < g[2] or Point(b).distance(Point(g[:2])) < g[2] for g in gaps): continue
        A, B_ = (X(a[0]), ya, Z(a[1])), (X(b[0]), yb, Z(b[1])); M.cyl('paint', A[0], A[2], ya - .1, ya + h, .04, n=5, col=col, cap=False); ln = hypot(B_[0] - A[0], B_[2] - A[2]) / TEX[mat][1][0]; M.quads(mat, [[(A[0], ya + .05, A[2]), (B_[0], yb + .05, B_[2]), (B_[0], yb + h, B_[2]), (A[0], ya + h, A[2])]], [[(0, h / .8), (ln, h / .8), (ln, 0), (0, 0)]]); M.bar('paint', (A[0], ya + h, A[2]), (B_[0], yb + h, B_[2]), .05, col)
def lamp(M, p, h=4.2, col='#3a3d40'): y = gy(*p); x, z = X(p[0]), Z(p[1]); M.cyl('paint', x, z, y, y + h, .06, .045, 6, col); M.cyl('paint', x, z, y + h, y + h + .12, .28, .22, 8, col); M.cyl('paint', x, z, y + h - .1, y + h, .18, .24, 8, '#fff4d8')
def bench(M, p, a, back=True):
    y = gy(*p); c = np.array((X(p[0]), Z(p[1]))); u = np.array((cos(a), sin(a))); n = np.array((-u[1], u[0])); [M.box('paint', c + n * o, u, 1.7, .12, y + .42, y + .46, '#9a6a42') for o in (-.15, 0, .15)]; [M.box('paint', c + u * s * .65, u, .06, .42, y, y + .42, '#4a4d50') for s in (-1, 1)]
    if back: M.box('paint', c + n * .24, u, 1.7, .04, y + .6, y + .85, '#9a6a42'); [M.box('paint', c + u * s * .65 + n * .24, u, .05, .05, y + .4, y + .85, '#4a4d50') for s in (-1, 1)]
def walk_props(M, zone, lines, seed=5):                    # 산책로 옆 벤치와 등
    r = random.Random(seed)
    for l in lines:
        d = 12
        while d < l.length - 8:
            p, q = l.interpolate(d).coords[0], l.interpolate(d + 1).coords[0]; u = np.array(q) - p; u /= max(np.linalg.norm(u), 1e-6); n = np.array((-u[1], u[0])); s = r.choice((-1, 1)); o = np.array(p) + n * s
            for w in np.arange(3, 22, .5):
                t = np.array(p) + n * s * w
                if not PATH.contains(Point(t)): 
                    if zone.contains(Point(t)) and not wat.buffer(3).contains(Point(t)): (lamp(M, t) if r.random() < .55 else bench(M, t, atan2(u[1], u[0]) + (0 if s > 0 else pi)))
                    break
            d += 42
def pond(M, g, z0=None):
    c = np.array(g.exterior.segmentize(4).coords); h = TIN.at(c[:, 0], c[:, 1]); wy = float(np.percentile(h, 5)) - .9; M.flat('water', g.buffer(.2), float(Y(wy)))
    y = Y(h + UP); q = [[(X(c[i + 1][0]), float(Y(wy)) - .3, Z(c[i + 1][1])), (X(c[i][0]), float(Y(wy)) - .3, Z(c[i][1])), (X(c[i][0]), y[i], Z(c[i][1])), (X(c[i + 1][0]), y[i + 1], Z(c[i + 1][1]))] for i in range(len(c) - 1)]; q = q[::-1] if not g.exterior.is_ccw else [a[::-1] for a in q]; M.quads('rubble', q); M.quads('rubble', [a[::-1] for a in q]); return float(Y(wy))
if __name__ == '__main__':
    for k, g in T_.items():
        M = Mesh(len(k))
        for m, q, c, r in LAY:
            q = q.intersection(g)
            if q.area > .5: TIN.drape(M, m, q, UP, c, r)
        TIN.edge(M, 'pconc', g.intersection(SITE).buffer(0))
        if k in ('북공원', '체육마당'): pass
        if k == '북공원': courts(M)
        for i, w in enumerate(POND + [MIRROR]):
            if g.contains(w.representative_point()): pond(M, w)
        save(M, '서울숲땅_' + k, orig(max(geoms(g, 1), key=lambda p: p.area)))
    # 보도와 부지 사이·교차로 모퉁이 틈으로 위성사진 땅이 비치지 않게 얇은 포장을 깐다
    NR = [r for r in GRADED if 'expressway' not in r.ex]; zn = unary_union([r.line.buffer(r.w / 2 + r.sw + 3, cap_style=2) for r in NR] + [Point(r.line.coords[i]).buffer(r.w / 2 + r.sw + 8) for r in NR for i in (0, -1)]).intersection(BIG.buffer(-1)).difference(SITE).difference(unary_union([r.line.buffer(r.w / 2 - 1, cap_style=2) for r in GRADED] + [r.line.buffer(r.w / 2 + 3) for r in R if 'expressway' in r.ex or r.mode == 'tunnel']))
    import zone as _z; _h = _z.H; _z.H = lambda x, z, inner=False: _h(x, z, False); T2x = Tin(zn, low=5); _z.H = _h
    for nm, bx in (('서', box_(0, 0, 2030, 5000)), ('동', box_(2030, 0, 5000, 5000))): M = Mesh(3); q = zn.intersection(bx); T2x.drape(M, 'lot', q, .06); save(M, '서울숲길밑_' + nm, orig(max(geoms(SITE.intersection(bx), 1), key=lambda p: p.area)))

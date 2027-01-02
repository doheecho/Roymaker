# 바닥 구역과 높이. gp.json = 지도·스카이뷰에서 딴 길·포장·운동장(px). 땅 높이 H(x, z)는 raw, 구역마다 조금씩만 올린다
from frame import *; from frame import _o, _I; import blds as BL
import mapbox_earcut as ec
from shapely import prepared
GPJ = {k: [Polygon(r[0], r[1:]).buffer(0) for r in v] for k, v in json.load(open(HERE + '/ground_polys.json')).items()}
BP = []                                                   # 모든 건물 윤곽(px)
for b in BL.OLD + BL.GRAN: BP += [Polygon(w[0]) for w in b[2]]
for b in BL.NEW: BP += [Polygon(w[0]) for w in b[2]]
for b in BL.HOSP: BP += [Polygon(w[0]) for w in b[1]]
for v in BL.LM.values():
    for t in (v if isinstance(v, list) and isinstance(v[0], list) else [v]):
        if isinstance(t, list): BP.append(Polygon(t))
BP.append(Point(BL.LM['drum'][0]).buffer(45)); BLD = unary_union([p.buffer(0) for p in BP if p.bounds[2] < 2790 or 1]).buffer(.5).buffer(-.5)
ROADGAP = 37.                                             # 성산로 가운데선에서 부지 가장자리까지(raw)
def _rd():
    import re; s = open(ROOT + 'map_data.js', encoding='utf8').read(); i = s.index('export const ROAD_SEGMENTS'); o = []
    for m in re.finditer(r'a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\], width: ([\d.]+)', s[i:]):
        v = [float(t) for t in m.groups()]
        if -13100 < v[0] < -10400 and -3700 < v[1] < 0: o.append((LineString([PX(v[0], v[1]), PX(v[2], v[3])]), v[4]))
    return o
_rj = HERE + '/roads_px.json'
if not os.path.exists(_rj): json.dump([[list(map(list, l.coords)), w] for l, w in _rd()], open(_rj, 'w'))
RDS = [(LineString(c), w) for c, w in json.load(open(_rj))]; SSR = unary_union([l for l, w in RDS if w == 26 and l.centroid.y > 500 and l.centroid.x < 3400 and l.distance(Point(1160, 2605)) < 2400 and l.centroid.y > 900])
SITE = max(geoms(Polygon(BOUND).buffer(0).difference(SSR.buffer(ROADGAP / (.375 * S), cap_style=1)).buffer(-1).buffer(1), 100), key=lambda g: g.area)
SITEL = toL(SITE)
# 운동장·야구장·노천극장 바닥
TRK = Polygon([(146, 2090)] ) if 0 else None
def oval(c, L_, W_, ang, n=40):                           # 트랙 모양: 곧은 길이 L_, 폭 W_(지름)
    a = radians(ang); u = np.array((cos(a), sin(a))); return LineString([np.array(c) - u * L_ / 2, np.array(c) + u * L_ / 2]).buffer(W_ / 2, quad_segs=n)
STC = (342, 1952); STA = -36.5; TRACK = oval(STC, 185, 268, STA); FIELD = oval(STC, 185, 210, STA); ACX, ACZ = BL.LM['amph']
SAND = Polygon([(355, 2200), (415, 2190), (405, 2180), (520, 2095), (655, 2235), (600, 2435), (480, 2400), (290, 2260)]).buffer(0); DIAM = Polygon([(405, 2190), (518, 2100), (632, 2205), (512, 2302)])
AMPH = Point(ACX, ACZ).buffer(160).difference(Polygon([(1600, 800), (1800, 800), (1817, 905), (1832, 1015), (1876, 1130), (1905, 1250), (1600, 1250)]))
PADS = [(TRACK.buffer(14), -19.6), (SAND.union(DIAM).buffer(4), -27.0)]
# ── 높이 격자(raw, 2.5 raw) ──
CS = 2.5; _b = SITE.bounds; _c = np.array([D(*p) for p in ((_b[0], _b[1]), (_b[2], _b[1]), (_b[2], _b[3]), (_b[0], _b[3]))]); GX, GZ = floor(_c[:, 0].min()) - 20, floor(_c[:, 1].min()) - 20; NX, NZ = int((_c[:, 0].max() - GX) / CS) + 9, int((_c[:, 1].max() - GZ) / CS) + 9
gx, gz = np.meshgrid(GX + CS * np.arange(NX), GZ + CS * np.arange(NZ)); _pp = (np.stack([gx.ravel() - _o[0], gz.ravel() - _o[1]], 1) @ _I.T); ppx, ppz = _pp[:, 0], _pp[:, 1]; PTS = shapely.points(ppx, ppz)
def rsh(a): return a.reshape(NZ, NX)
ins = rsh(shapely.contains(SITE, PTS)); _ds = rsh(shapely.distance(SITE.exterior, PTS)) * .375; _wS = np.clip((_ds - 1) / 22, 0, 1) * ins
H0 = rsh(nat(gx.ravel(), gz.ravel())); Hs = gaussian_filter(rsh(natS(gx.ravel(), gz.ravel())), 9); H = H0 + (Hs - H0) * _wS
# 건물 밑 땅은 건물마다 한 높이로(둘레 7 m 동안 이어짐), 운동장은 평평하게
BH = []
def flatten(g, h, fall):
    global H
    d = rsh(shapely.distance(g, PTS)) * .375; w = np.clip(1 - d / fall, 0, 1); w = w * w * (3 - 2 * w); w *= np.clip((_ds - .5) / 8, 0, 1) * ins; H = H + (h - H) * w
def hs(mx, my): x, z = D(mx, my); return float(map_coordinates(H, [[(z - GZ) / CS], [(x - GX) / CS]], order=1, mode='nearest')[0])
GRP = [[w[0] for w in b[2]] for b in BL.OLD + BL.GRAN] + [[w[0] for w in b[2]] for b in BL.NEW] + [[w[0] for w in b[1]] for b in BL.HOSP]
for g, h in PADS: flatten(g, h, 20)
def group_h(ps): P = unary_union([Polygon(p).buffer(0) for p in ps]); e = P.convex_hull.exterior; return P, float(np.mean([hs(*e.interpolate(t, True).coords[0]) for t in np.linspace(0, .98, 50)]))
LMG = [BL.LM['hall'], BL.LM['biz'], BL.LM['luce'], [BL.LM['cent'], list(Point(BL.LM['drum'][0]).buffer(45).exterior.coords)], [BL.LM['eng']], [BL.LM['pe']], [BL.LM['gym']], BL.LM['hanok'], [BL.LM['sng']]]
for ps in GRP + LMG:
    P, h = group_h(ps); rng = [hs(*P.convex_hull.exterior.interpolate(t, True).coords[0]) for t in np.linspace(0, .98, 50)]
    if max(rng) - min(rng) < 9: flatten(P.buffer(6), h, 13)           # 비탈이 아주 센 곳은 두고 아랫벽으로 받친다
AMH = hs(ACX, ACZ) + 0; flatten(AMPH.buffer(8), AMH, 14); H = gaussian_filter(H, .8) * _wS + H * (1 - _wS)
# 노천극장 관람석: 안쪽 20 m ~ 바깥 60 m, 계단으로 높아진다
def base_h(x, z): return map_coordinates(H, [(np.atleast_1d(z) - GZ) / CS, (np.atleast_1d(x) - GX) / CS], order=1, mode='nearest')
AXR = D(ACX, ACZ); R0, R1_, NS = 56 * .375, 158 * .375, 20; RISE = 15.5
shapely.prepare(AMPH); shapely.prepare(SITE)
def seat(x, z, step=True):                                # 관람석 높이(raw) 더하기
    r = np.hypot(np.atleast_1d(x) - AXR[0], np.atleast_1d(z) - AXR[1]) / S; t = np.clip((r - R0) / (R1_ - R0), 0, 1); t = np.ceil(t * NS) / NS if step else t; p = np.stack([np.atleast_1d(x) - _o[0], np.atleast_1d(z) - _o[1]], 1) @ _I.T; return np.where(shapely.contains_xy(AMPH, p[:, 0], p[:, 1]), t * RISE, 0)
def walk_h(x, z): return base_h(x, z) + seat(x, z)
def hp(mx, my): x, z = D(mx, my); return float(base_h(x, z)[0])
def hm(x, z): return base_h(np.atleast_1d(x) * S + OX, np.atleast_1d(z) * S + OZ) / S      # 모델 m 자리 → 모델 높이
# ── 바닥 구역(px) ── 앞이 이긴다
def cut(ps): return unary_union([p.buffer(0) for p in ps]).buffer(0)
LIB_ = Polygon([(880, 1470), (915, 1345), (960, 1270), (1010, 1185), (1060, 1115), (1120, 1080), (1240, 1050), (1290, 1095), (1215, 1280), (1205, 1330), (1262, 1420), (1200, 1640), (985, 1600), (865, 1568)]); LIBP = Polygon([(925, 1335), (1000, 1270), (1030, 1205), (1090, 1165), (1155, 1160), (1172, 1116), (1216, 1116), (1236, 1140), (1215, 1280), (1205, 1330), (1262, 1352), (1250, 1440), (1200, 1640), (985, 1600), (865, 1565), (880, 1470)])
white = cut(GPJ['white']); pave = cut(GPJ['pave'] + GPJ['pink']).difference(Polygon([(1200, 30), (1510, 30), (1480, 190), (1400, 235), (1300, 262), (1200, 300)])); noN = Polygon([(840, 1060), (1230, 1060), (1230, 400), (760, 400), (760, 1060)])
road = white.difference(BLD.buffer(6)).buffer(-2.8).buffer(3.4); road = cut([g for g in geoms(road, 420)]).difference(LIB_)
wr = lambda *p, w=18: LineString(p).buffer(w / 2, cap_style=2, join_style=1)
NW = [wr((1240, 575), (1290, 560), (1380, 578), (1392, 600), w=12), wr((1392, 590), (1382, 700), (1374, 780), (1372, 830), w=20), wr((1222, 1080), (1120, 1100), (1060, 1140), (1040, 1180), (1000, 1250), (945, 1330), (900, 1390), (870, 1450), (835, 1560), (826, 1572), w=20)]
road = road.union(cut(NW)).difference(BLD.buffer(1)); RING = [(1393, 860), (1400, 930), (1415, 1010), (1450, 1075), (1530, 1105), (1590, 1080), (1680, 985), (1765, 880)]
spur = cut([Polygon([(1230, 640), (1272, 740), (1400, 770), (1365, 700), (1345, 690)]), Polygon([(1290, 560), (1240, 585), (1190, 640), (1230, 700), (1340, 720), (1390, 600)]), LIBP, Polygon([(1060, 790), (1210, 800), (1200, 920), (1075, 980)]), Polygon([(1300, 835), (1400, 840), (1390, 900), (1300, 880)])])
REG0 = [('bld', BLD, 0, 'conc'), ('turf', DIAM, .02, 'turfg'), ('field', FIELD, .03, 'turfg'), ('track', TRACK, .02, 'track'), ('sand', SAND, .0, 'sand'), ('amph', AMPH, 0, 'seat'), ('road', road, .0, 'asph'), ('pave', pave.union(spur).difference(AMPH), .1, 'pave')]
LAWN = [Polygon(p) for p in ([(1262, 1485), (1385, 1517), (1342, 1610), (1228, 1580)], [(1475, 805), (1680, 850), (1620, 1010), (1440, 990)], [(1265, 1375), (1380, 1400), (1365, 1480), (1240, 1455)], [(1550, 525), (1740, 572), (1705, 668), (1525, 628)], [(1615, 205), (1840, 265), (1792, 405), (1585, 345)], [(1050, 2310), (1100, 2320), (1100, 2420), (1040, 2400)], [(1010, 1700), (1190, 1740), (1180, 1880), (1000, 1830)])]
green = SITE; REG0 += [('lawn', cut(LAWN + [Polygon([(1040, 1640), (1480, 1700), (1420, 2540), (980, 2540)]), Polygon([(1240, 1120), (1500, 1120), (1440, 1700), (1180, 1700)])]), .06, 'lawn'), ('green', green, .04, 'floor')]
def regions():
    o, used = [], None
    for n, p, dh, m in REG0:
        p = p.intersection(SITE).buffer(0); r = p if used is None else p.difference(used); r = r.buffer(-.25).buffer(.25); used = p if used is None else used.union(p)
        for g in geoms(r, 12): o.append((n, g.simplify(.35), dh, m))
    return o
def tris(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; Q = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if Q.intersects(k): yield from geoms(k if Q.contains(k) else poly.intersection(k), .02)

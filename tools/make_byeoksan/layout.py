# 금호동 벽산아파트 배치 — 좌표는 게임 raw, 높이도 raw(우리집 = 0). px = 네이버 지도 캡처(폭 2352)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator
from px import R, R_, P_
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.585; OX, OZ = 370.0, 400.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['o']).reshape(_n['nz'], _n['nx'])
def nat(x, z):                                          # 원래 지형(배열도 됨)
    x, z = np.asarray(x, float), np.asarray(z, float); u = np.clip((x - _n['x0']) / _n['c'], 0, _n['nx'] - 1.001); v = np.clip((z - _n['z0']) / _n['c'], 0, _n['nz'] - 1.001); i, j = u.astype(int), v.astype(int); p, q = u - i, v - j; A = _G
    return (A[j, i] * (1 - p) + A[j, i + 1] * p) * (1 - q) + (A[j + 1, i] * (1 - p) + A[j + 1, i + 1] * p) * q
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bez(a, b, c=None, n=20):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
J = dict(A=(156.1, -85.6), W0=(128, -44), K=(146.8, 402.9), H=(131.5, -189.9), N1=(77.6, -126.1), N2=(114, 276))   # 이미 있는 길에 잇는 점
for k, p in dict(X=(1292, 610), T=(1278, 752), C=(1374, 1182), G=(1486, 1500), M=(1512, 1547), R=(1222, 962), S=(1257, 1182), W=(957, 525), E=(1575, 1595), D=(1099, 975)).items(): J[k] = tuple(round(v, 1) for v in R_(*p))
J['Q'] = tuple(round(v, 1) for v in R_(1208, 1296))
# 독서당로51길이 난계로(281번 토막)와 만나는 점: 그 토막을 둘로 나눈다
_a, _b, _c = [np.array(v, float) for v in ((177.7, 545), (228.9, 713.3), (187, 619.4))]; _q = bez(_a, _b, _c, 400); _k = int(np.argmin(np.hypot(*(_q - np.array(R_(1040, 1206))).T))); _t = _k / 399; J['N3'] = tuple(np.round(_q[_k], 1)); SPLIT = [(_a, J['N3'], _a + (_c - _a) * _t), (J['N3'], _b, _c + (_b - _c) * _t)]
class raw(tuple): pass
_w = lambda *q: [raw(p) for p in q]
# 도로: 이름, 마디(px · J 이름 · raw 좌표), 폭, 보도, 높이{마디 번호: raw}, 새로 그리는지
NEW = [
 ('북쪽 진입로', ['H', raw((141, -136.2)), 'A'], 14, 4, {0: None, 1: -1.0, 2: 1.2}, 0),
 ('북쪽 진입로 서쪽', [raw((151, -87.5)), raw((140, -66)), 'W0'], 10.7, 4, {0: 1.2, 2: .8}, 0),
 ('북동 순환로', ['A', (1030, 266), (1095, 293), (1150, 322), (1172, 352), (1178, 395), (1190, 428), (1225, 462), (1258, 505), (1280, 560), 'X'], 11, 3, {0: 1.2, 1: 1.6, 4: 3.0, 6: 3.4, 8: 3.0, 10: 2.4}, 1),
 ('북동 순환로2', ['X', (1302, 650), (1300, 700), 'T'], 11, 3, {0: 2.4, 1: .8, 3: -2.2}, 1),
 ('중앙길', ['T', (1318, 783), (1352, 800), (1370, 828), (1372, 880), (1373, 1060), 'C'], 11, 3, {0: -2.2, 2: -3.8, 4: -7.6, 5: -13.4, 6: -16.4}, 1),
 ('중앙길2', ['C', (1384, 1212), (1442, 1238), (1462, 1262), (1463, 1360), (1463, 1450), 'G'], 11, 3, {0: -16.4, 2: -16.8, 4: -17.6, 6: -19.6}, 1),
 ('서쪽 순환로', ['T', (1242, 812), (1220, 868), (1217, 925), 'R'], 11, 3, {0: -2.2, 2: -10.4, 4: -17}, 1),
 ('서쪽 순환로 끝', ['R', (1226, 1018)], 10, 2.4, {0: -17, 1: -17.2}, 1),
 ('지하주차장 길', ['S', (1256, 1130), (1247, 1092)], 9, 2, {0: -23, 2: -23.6}, 1),
 ('서쪽 순환로3', ['S', (1257, 1300), (1275, 1330), (1345, 1382), (1410, 1430), 'G'], 10, 2.4, {0: -23, 1: -23.8, 3: -22.2, 5: -19.6}, 1),
 ('서쪽 진입로', ['W0', (934, 325), (949, 372), (972, 425), (973, 470), 'W'], 8.5, 2.2, {0: .8, 1: 1.6, 3: 3.4, 5: 3.2}, 1),
 ('서쪽 진입로2', ['W', (951, 575), (958, 625), (990, 668), (1012, 720), (1016, 790), (1022, 844), (1060, 888), (1128, 923), (1180, 958), 'R'], 8.5, 2.2, {0: 3.2, 2: -4.4, 4: -13.0, 6: -19.4, 7: -20.4, 8: -19.8, 10: -17}, 1),
 ('503·303동 사잇길', ['W', (1010, 548), (1075, 578), (1140, 612), (1185, 630), (1240, 614), 'X'], 10, 2.6, {0: 3.2, 4: 2.8, 6: 2.4}, 1),
 ('가로길', ['C', 'S'], 11, 3, {0: -16.4, 1: -23}, 1),
 ('상가 뒷길', ['D', (1145, 988), (1182, 1004), (1204, 1036), (1206, 1115), (1214, 1160), (1235, 1180), 'S'], 7.5, 1.8, {0: -30.6, 2: -28.6, 4: -25.6, 7: -23}, 1),
 ('독서당로55길', ['K', (1026, 910), (1066, 950), 'D'], 13, 3.2, {0: None, 3: -30.6}, 1),
 ('독서당로55길2', ['D', (1112, 1040), (1120, 1120), (1160, 1182), (1202, 1238), 'Q'], 13, 3.2, {0: -30.6, 2: -32.4, 5: -33.4}, 1),
 ('독서당로55길3', ['Q', (1213, 1322), (1250, 1354), (1325, 1410), (1395, 1466), 'M'], 13, 3.2, {0: -33.4, 2: -32.6, 3: -30.4, 5: -22.6}, 1),
 ('독서당로51길', ['N3', (1064, 1220), (1110, 1255), (1155, 1291), 'Q'], 9, 1.8, {0: None, 1: -22.6, 2: -27.4, 3: -31.8, 4: -33.4}, 1),
 ('독서당로55길 남쪽', ['M', 'E'], 13, 3.2, {0: -22.6, 1: None}, 1),
 ('남문', ['G', 'M'], 14, 3, {0: -19.6, 1: -22.6}, 1),
 ('난계로 옆길', ['N1', *_w((94, -114), (101, -88), (103.5, -55), (104.5, -20), (108, 15), (121.5, 55), (119, 118), (116.5, 150), (113.5, 188), (120, 222), (131, 244)), 'N2'], 7.5, 1.8, {0: None, 2: -4.2, 3: -1.4, 5: 3.4, 6: 5.0, 7: 4.6, 8: 2.6, 9: -2.6, 10: -9, 11: -13.4, 12: None}, 1)]
class Road:
    def __init__(s, name, nodes, w, sw, hs, new):
        s.name, s.w, s.sw, s.new = name, w, sw, new; N = [np.array(J[n] if isinstance(n, str) else n if isinstance(n, raw) else R_(*n), float) for n in nodes]
        if len(N) == 2: s.segs = [(N[0], N[1], None)]
        else:                                           # 가운데점끼리 잇는 매끈한 곡선
            m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; s.segs = [(m[i], m[i + 1], N[i + 1]) for i in range(len(m) - 1)]
        s.segs = [tuple(None if q is None else np.round(q, 1) for q in g) for g in s.segs]
        s.line = LineString(np.vstack([bez(*g, 16)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); d = [s.line.project(Point(N[k])) for k in hs]; d[0] = 0
        s.f = PchipInterpolator(d, [float(nat(*N[k])) if v is None else v for k, v in hs.items()]); s.L = s.line.length
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m, cap_style=2 if s.name in ('서쪽 순환로 끝', '지하주차장 길') else 1)
ROADS = [Road(*n) for n in NEW]; RD = {r.name: r for r in ROADS}; ALLB = unary_union([r.buf() for r in ROADS])
MAP = json.load(open(os.path.join(HERE, 'old_roads.json')))      # 그대로 두는 둘레 도로(번호는 처음 map_data.js 기준)
SW10 = {22, 11}                                         # 난계로 도서관·아이사랑 앞: 보도 15 → 10(옹벽 자리)
KEEP = [(LineString(bez(r['a'], r['b'], r.get('curve'), 24)), r['width'] / 2 + (10 if r['i'] in SW10 else r.get('sidewalk', 0))) for r in MAP]
KL = unary_union([l.buffer(h) for l, h in KEEP]); _NG = [LineString(bez(r['a'], r['b'], r.get('curve'), 24)) for r in MAP if r['i'] in (72, 97, 95, 22, 11)]
# ── 터 ──
EAST = [(1165, 334), (1196, 338), (1206, 400), (1240, 440), (1285, 490), (1312, 545), (1326, 610), (1345, 652), (1440, 676), (1492, 740), (1508, 800), (1522, 880), (1556, 900), (1566, 1000), (1564, 1050), (1580, 1090), (1592, 1200), (1604, 1260), (1602, 1400), (1598, 1480), (1590, 1545)]
HILL = Polygon(P_(*EAST) + [(900, R_(1590, 1545)[1]), (900, -40), (R_(1196, 338)[0], -40)]).buffer(0)
OUTL = unary_union([Polygon(P_(*EAST) + [(560, 960), (250, 800), (205, 655), (178, 545), (146.8, 402.9), (110, 262), (76, 198), (62, 81), (68, -10), (75, -95), (110, -95), (156, -85), (240, -60)]).buffer(0)])
BLOCKS = [Polygon(g.exterior).simplify(.15) for g in geoms(OUTL.difference(unary_union([ALLB, KL])).buffer(-1.4).buffer(1.4), 60)]
_nm = dict(b5=(1080, 420), b3=(1100, 800), b2=(1290, 960), b22=(1330, 1250), b1=(1450, 960), bm=(1165, 1060), bp=(1228, 1100), bh=(1238, 1250), bk=(1040, 893), bl=(1120, 962), bt=(1060, 1060))
SEED = {**{k: R_(*p) for k, p in _nm.items()}, 'bw1': (100, 90), 'bw2': (134, 222), 'bw3': (160, 300), 'bs': (400, 790)}
BLK = {}
for k, p in SEED.items():
    for g in BLOCKS:
        if g.contains(Point(p)): BLK[k] = g
SITE = unary_union(list({id(g): g for g in BLK.values()}.values()))
FALL = 44; sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
_ends = MultiPoint([J[k] for k in ('H', 'K', 'E', 'N1', 'N2', 'N3')])
def road_ow(x, z):                                      # 단지 밖: (길에서 이어지는 높이, 비중)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in ROADS:
        q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); de = shapely.distance(_ends, P)
    w = sm(1 - (d0 - 2) / (FALL - 4)) * sm(dk / 14); w = w * (1 - shapely.contains(HILL, P) * sm((z + 40) / 45))
    w = w * sm((z + 100) / 14)
    on = sm(1 - d0 / 2.5) * np.where(de < 46, sm(np.maximum(dk / 12, 0) + np.maximum(de - 34, 0) / 12), 1); return num / den, np.maximum(w, on * np.where((z < -95) & (x > 112), 0, 1))
def outer(x, z): o, w = road_ow(x, z); n = nat(x, z); return n + (o - n) * w
def edge_h(x, z): return float(outer(x, z)[0]) + .45     # 둘레 보도 윗면
# ── 동 자리: 이름 → (지도에서 읽은 가로 x0,x1 세로 y0,y1) ──
MB = {'501': (962, 1075, 270, 360), '502': (1082, 1166, 312, 424), '503': (988, 1084, 386, 496), '505': (1152, 1230, 448, 552), '303': (972, 1100, 604, 670), '305': (1128, 1250, 664, 806), '301': (1040, 1202, 846, 950), '201': (1354, 1448, 1316, 1352)}
def tris(k): return np.fromfile(f'/home/claude/w/bs/m/{k}.f32', np.float32).reshape(-1, 3, 3)
_fp = os.path.join(HERE, 'foot.json')
if not os.path.exists(_fp):
    o = {}
    for k in MB:
        T = tris(k); T = T[T[:, :, 1].max(1) < 12][:, :, [0, 2]]; g = unary_union([t for t in (Polygon(t).buffer(.02) for t in T) if t.area > .05]).buffer(.3).buffer(-.3); g = max(geoms(g), key=lambda q: q.area); A = tris(k)
        o[k] = dict(p=[[round(a, 2), round(b, 2)] for a, b in Polygon(g.exterior).simplify(.15).exterior.coords], b=[float(v) for v in (A[:, :, 0].min(), A[:, :, 0].max(), A[:, :, 2].min(), A[:, :, 2].max())])
    json.dump(o, open(_fp, 'w'))
FT = json.load(open(_fp)); PL = {}
for k, (x0, x1, y0, y1) in MB.items(): c = R_((x0 + x1) / 2, (y0 + y1) / 2); b = FT[k]['b']; PL[k] = (round(c[0] - S * (b[0] + b[1]) / 2, 1), round(c[1] - S * (b[2] + b[3]) / 2, 1))
SHIFT = {'301': (-1, -19), '502': (-9, 5), '505': (-4, 1)}
for k, (a, b) in SHIFT.items(): PL[k] = (PL[k][0] + a, PL[k][1] + b)
def foot(k): return Polygon([(PL[k][0] + S * a, PL[k][1] + S * b) for a, b in FT[k]['p']]).buffer(0)
bx = lambda a, b, c, d: Polygon(P_((a, c), (b, c), (b, d), (a, d)))
EMPTY = {'111': bx(1322, 1440, 737, 763), '110': bx(1445, 1473, 798, 857), '109': bx(1393, 1453, 885, 912), '108': bx(1500, 1540, 922, 988), '107': bx(1395, 1512, 1024, 1055), '106': bx(1512, 1542, 1077, 1146), '105': bx(1395, 1512, 1172, 1200), '103': bx(1538, 1578, 1227, 1295), '102': bx(1482, 1542, 1320, 1344), '101': bx(1541, 1568, 1360, 1452), '207': unary_union([bx(1278, 1325, 870, 895), bx(1233, 1280, 882, 908)]), '206': bx(1326, 1353, 922, 1013), '205': bx(1233, 1325, 1025, 1053), '203': unary_union([bx(1328, 1353, 1075, 1165), bx(1282, 1330, 1138, 1165)]), '202': unary_union([bx(1327, 1356, 1207, 1295), bx(1286, 1331, 1295, 1318)]), '302': Polygon(P_((1077, 703), (1108, 716), (1068, 812), (1037, 799)))}

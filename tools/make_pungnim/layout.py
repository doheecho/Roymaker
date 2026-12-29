# 왕십리풍림아이원 배치 — 좌표는 게임 raw, 높이도 raw(우리집 = 0). px = 카카오 스카이뷰(px.py)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union, substring
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from px import D, D_
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 170.0, -810.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['s']).reshape(_n['nz'], _n['nx'])      # 손대기 전 게임 땅 높이
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bez(a, b, c=None, n=20):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
G_ = lambda *q: Polygon(D_(*q)); L_ = lambda *q: LineString(D_(*q))
# ── 둘레 도로. segs = [(a, b, 휘는 점)], H = [(길 위의 점 raw, 높이)]. new: 게임 도로를 새로 놓는다(아니면 높이만 바꾼다) ──
NJ = (-50.9, -887.2)                                    # 난계로 ↔ 무학봉길
A, CU, JE, JS = (341.0, -1000.0), (404.0, -1020.5), (415.9, -951.0), (-17.6, -619.4)
R1 = lambda p: tuple(np.round(p, 1))
def chain(px, a=None, b=None):                          # px 마디 → 매끈한 곡선 토막들
    N = [np.array(D(*q), float) for q in px]; N[0] = np.array(a or N[0]); N[-1] = np.array(b or N[-1]); m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]
    return [(R1(m[i]), R1(m[i + 1]), R1(N[i + 1])) for i in range(len(m) - 1)]
XJ = R1(D(1268, 428))                                   # 무학봉길 ↔ 왕십리자이 입구
_map = open(ROOT + 'map_data.js', encoding='utf8').read()
def old(a0, b0):                                        # 이미 있는 난계로4길 토막들(모양은 그대로)
    o = []; p = a0
    for _ in range(40):
        m = re.search(r'\{ a: \[%s, %s\], b: \[([-\d.]+), ([-\d.]+)\], width: 11(?:, curve: \[([-\d.]+), ([-\d.]+)\])?' % tuple(f'{v:g}' for v in p), _map); q = (float(m[1]), float(m[2])); o.append((p, q, (float(m[3]), float(m[4])) if m[3] else None)); p = q
        if p == b0: return o
class Road:
    def __init__(s, name, segs, w, sw, H, lanes=2, new=True, fall=26):
        s.name, s.segs, s.w, s.sw, s.lanes, s.new, s.fall = name, segs, w, sw, lanes, new, fall; s.line = LineString(np.vstack([bez(*g, 14)[(0 if i == 0 else 1):] for i, g in enumerate(segs)])); s.L = s.line.length
        d = [s.line.project(Point(p)) for p, _ in H]; d[0] = 0; d[-1] = s.L; s.f = PchipInterpolator(d, [float(nat(*p)[0]) if h is None else h for p, h in H])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
hA, hCU, hJE = -19.5, -21.5, -15.8
MH = Road('무학봉길', chain([(340, 480), (472, 470), (560, 545), (650, 630), (720, 662), (800, 672), (900, 660), (960, 642), (1060, 585), (1130, 525), (1200, 472), (1268, 428)], NJ, XJ) + chain([(1268, 428), (1340, 380), (1450, 305), (1600, 185), (1747, 92)], XJ, A), 15, 7,
          [(NJ, None), (D(472, 470), 7.2), (D(560, 545), 3.8), (D(650, 630), 0), (D(720, 662), -2.6), (D(800, 672), -5), (D(900, 660), -7.2), (D(1060, 585), -9.8), (D(1130, 525), -11.5), (XJ, -14.4), (D(1400, 340), -16.9), (D(1500, 270), -18), (D(1600, 185), -18.8), (A, hA)], fall=34)
ME = Road('무학봉길 동', [(A, CU, (363, -1025))], 15, 5, [(A, hA), (CU, hCU)], fall=44)
MX = Road('무학봉길 동쪽 끝', [(CU, (549.0, -1038.5), None)], 15, 10, [(CU, hCU), ((470, -1028.7), -20.2), ((549.0, -1038.5), None)], fall=40)
M7 = Road('무학봉7길', [((109.7, -1164.5), (203.1, -1014.7), (90.6, -1060.1)), ((203.1, -1014.7), A, (290, -1004))], 13, 4, [((109.7, -1164.5), None), ((113, -1090), 3.5), ((150, -1045), -1), ((203.1, -1014.7), -7.5), ((270, -1005), -14.5), (A, hA)], fall=30)
NE = Road('난계로4길 북', [(CU, JE, (432, -985))], 10, 4, [(CU, hCU), ((418, -985), -18.6), (JE, hJE)], fall=26)
N4 = Road('난계로4길', old(JS, JE), 11, 4, [(JS, None), ((39, -618), 2.4), ((96, -618), 1.2), ((125, -618.4), .2), ((160, -629.8), -1.6), ((200, -658), -3.6), ((222, -679), -5.6), ((236, -695), -6.1), ((254, -729), -7.2), ((270, -778), -8.4), ((288, -811), -10.1), ((310, -840), -11.7), ((345, -881.5), -13.6), ((380, -920.5), -15), (JE, hJE)], 2, False, 20)
XZ = Road('왕십리자이 앞', [((196.0, -924.5), XJ, None)], 13, 4, [((196.0, -924.5), -12.2), (XJ, -14.4)], fall=22)
ROADS = [MH, ME, MX, M7, NE, N4, XZ]; RD = {r.name: r for r in ROADS}
_seg = lambda k: [(tuple(map(float, m[:2])), tuple(map(float, m[2:4])), tuple(map(float, m[4:6])) if m[4] else None) for m in re.findall(k, _map)]
NAN = [((-54.1, -1005.7), NJ, (-49.7, -948.9)), (NJ, (-53.7, -821.8), (-51.5, -855.2)), ((-53.7, -821.8), (-60.3, -738.6), (-61.9, -776.5)), ((-60.3, -738.6), (-35.2, -644.9), (-58, -684)), ((-35.2, -644.9), (-17.5, -620.2), (-27.5, -631.7)), ((-17.5, -620.2), (29.7, -554.8), (10, -589.1))]
NANL = LineString(np.vstack([bez(*s, 14) for s in NAN]))
KEEP = [(NANL, 22.5), (LineString([(441.7, -957.5), (470, -966), (520, -985)]), 9.5), (LineString([(-54.1, -1005.7), (-58.6, -1112), (-14, -1200.6)]), 22.5), (LineString([(549, -1038.5), (743.6, -1071.5)]), 17.5)]      # 높이를 그대로 두는 길
def blend(x, z):                                        # 단지 밖 땅: (높이, 비중). 길 폭 안은 길 높이, 멀어지면 원래 지형
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); num = den = 0; w1 = np.zeros(x.shape)
    for r in ROADS: q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; w1 = np.maximum(w1, sm(1 - (d - 1.5) / r.fall))
    w = w1 * sm(dk / 14 + .02); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 단지 땅: 난계로·무학봉길·난계로4길로 둘러싸인 한 덩이(상가동·어린이집 포함) ──
_ring = Polygon(np.vstack([NANL.coords[i] for i in range(len(NANL.coords)) if -887.3 <= NANL.coords[i][1] <= -619.9][::-1] + [MH.line.coords, ME.line.coords, NE.line.coords, N4.line.coords[::-1]])).buffer(0)
SITE = max(geoms(_ring.difference(unary_union([NANL.buffer(22.5)] + [r.buf() for r in ROADS]))), key=lambda g: g.area); SITE = max(geoms(Polygon(SITE.exterior).simplify(.12).buffer(-1.2).buffer(1.2)), key=lambda g: g.area)
# ── 단 높이 ──
T = dict(C=-2.2, F=-6.8, G=-10.8, H=-14.8, I=-18.9, J=-19.4); PLZ = -10.2; T108 = -4.4; T107 = -5.9; TK = -18.6      # C 윗마당(110·112~114), F 가운뎃길, G 111·106동 앞, H 104·105동 앞, I 102·103동 주차장, J 정문 안
PADH = {'101': T['J'] + .1, '102': T['I'] + .1, '103': T['I'] + .1, '104': T['H'] + .1, '105': T['H'] + .1, '106': PLZ + .1, '107': T107 + .1, '108': T108 + .1, '109': T['C'] + .1, '110': T['C'] + .1, '111': T['C'] + .1, '112': T['C'] + .1, '113': T['C'] + .1, '114': T['C'] + .1, '115': T['C'] + .1}
# ── 동 자리: 스카이뷰 지붕 네 꼭짓점(px) ──
RF = {'101': [(1866, 246), (1908, 287), (1757, 445), (1714, 403)], '102': [(1625, 319), (1705, 397), (1666, 438), (1585, 360)], '103': [(1670, 448), (1713, 490), (1562, 648), (1518, 606)], '104': [(1407, 509), (1488, 584), (1447, 628), (1368, 550)], '105': [(1475, 660), (1524, 707), (1348, 890), (1299, 845)],
      '106': [(906, 817), (1200, 817), (1200, 886), (906, 886)], '107': [(1290, 922), (1360, 922), (1357, 1056), (1288, 1054)], '108': [(1240, 1098), (1283, 1139), (1131, 1298), (1088, 1257)], '109': [(902, 1290), (1069, 1290), (1069, 1361), (902, 1361)], '110': [(842, 1023), (905, 1023), (902, 1246), (840, 1246)],
      '111': [(541, 843), (833, 843), (833, 915), (541, 915)], '112': [(672, 1288), (838, 1288), (838, 1362), (672, 1362)], '113': [(541, 1177), (630, 1267), (586, 1313), (495, 1222)], '114': [(435, 1019), (503, 1019), (502, 1148), (434, 1148)], '115': [(437, 709), (507, 709), (507, 837), (437, 837)]}
SCY = 1.36                                              # 높이 배율(모든 동 같게). 가로·세로는 동마다 스카이뷰 길이에 맞춘다
_fp = os.path.join(HERE, 'foot.json'); FT = json.load(open(_fp)) if os.path.exists(_fp) else {}
def tris(k): return np.fromfile(f'/home/claude/work/tri/{k}.f32', np.float32).reshape(-1, 3, 3)
for k in RF:
    if k in FT: continue
    t = tris(k); q = unary_union([MultiPoint([(a, b) for a, b in u]).convex_hull.buffer(.05) for u in t[(t[:, :, 1].min(1) < 6)][:, :, [0, 2]]]).buffer(.5).buffer(-.5); r = max(geoms(q), key=lambda g: g.area)
    FT[k] = [[round(a, 2), round(b, 2)] for a, b in Polygon(r.exterior).simplify(.2).exterior.coords]
json.dump(FT, open(_fp, 'w'), separators=(',', ':'))
def turn(p, r): r = radians(r); return (p[0] * cos(r) + p[1] * sin(r), -p[0] * sin(r) + p[1] * cos(r))      # 게임 rotationDeg와 같은 방향
def _rect(g):
    r = np.array(g.minimum_rotated_rectangle.exterior.coords)[:4]; a, b = r[1] - r[0], r[2] - r[1]
    if np.hypot(*a) < np.hypot(*b): a, b = b, a
    return np.hypot(*a), np.hypot(*b), degrees(atan2(a[1], a[0])) % 180, r.mean(0)
WA = {'101': 43.9, '102': 42.9, '103': 43.9, '104': 42.9, '105': 42.9, '106': 0, '107': 88, '108': 124.9, '109': 1.8, '110': 91.8, '111': 1.8, '112': 1.8, '113': 54.9, '114': 54.9, '115': 95.8}      # GLB 벽이 향한 각(도)
PL, ROT, SC = {}, {}, {}
for k, q in RF.items():
    L, W, a, c = _rect(affinity.rotate(Polygon(FT[k]), -WA[k], origin=(0, 0)).buffer(-1.6, join_style=2).buffer(1.6, join_style=2)); l, w, b, d = _rect(Polygon(D_(*q))); r = ((WA[k] - b + 45) % 90) - 45; r = r - 45 if k == '114' and r > 0 and r > 40 else r
    c = np.array(turn(c, -WA[k])) * (1, 1); ROT[k] = round(r, 1) if abs(r) > .7 else 0; SC[k] = round(float(np.clip(.65 * l / L + .35 * w / W, 1.2, 1.5)), 3); u = turn(c, ROT[k]); PL[k] = (round(float(d[0] - u[0] * SC[k]), 1), round(float(d[1] - u[1] * SC[k]), 1))
def foot(k): return Polygon([(PL[k][0] + SC[k] * a, PL[k][1] + SC[k] * b) for a, b in (turn(p, ROT[k]) for p in FT[k])]).buffer(0)
# ── 새로 만드는 건물 ──
ECC = [(1797, 112), (1858, 61), (1928, 107), (1866, 160)]                       # 상가동: 서 → 북 → 동 → 남
KID = [(1876, 200), (1926, 152), (1992, 222), (1942, 270)]                      # 아이원어린이집(둥근 지붕): 서 → 북 → 동 → 남
if __name__ == '__main__':
    for k in RF: print(k, PL[k], ROT[k], SC[k])
    print('땅', round(SITE.area), SITE.bounds)

# 왕십리자이 배치 — 좌표는 게임 raw, 높이도 raw(우리집 = 0). px = 카카오 스카이뷰(px.py)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union, substring
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from px import D, D_, U
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = 110.0, -1060.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['s']).reshape(_n['nz'], _n['nx'])      # 손대기 전 게임 땅 높이(난계로·무학봉길 포함)
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bez(a, b, c=None, n=20):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
G_ = lambda *q: Polygon(D_(*q)); L_ = lambda *q: LineString(D_(*q)); R1 = lambda p: tuple(float(v) for v in np.round(p, 1))
# ── 게임에 이미 있는 길(높이를 그대로 둔다) ──
_map = open(ROOT + 'map_data.js', encoding='utf8').read()
_segs = [(tuple(map(float, m[:2])), tuple(map(float, m[2:4])), float(m[4]), tuple(map(float, m[5:7])) if m[5] else None) for m in re.findall(r'\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\], width: ([\d.]+)(?:, curve: \[([-\d.]+), ([-\d.]+)\])?', _map)]
def road_of(names): return [s for l, s in zip([l for l in _map.split('\n') if re.match(r'\s*\{ a: \[[-\d.]+, [-\d.]+\], b: \[[-\d.]+, [-\d.]+\], width: [\d.]+', l)], _segs) if any(n in l for n in names)]
def joined(ss):
    ss = list(ss); C = [s for s in ss]; o = [C.pop(0)]
    while C:
        e = o[-1][1]; k = next((i for i, s in enumerate(C) if dist(s[0], e) < .3), None)
        if k is None: break
        o.append(C.pop(k))
    return LineString(np.vstack([bez(s[0], s[1], s[3], 14) for s in o]))
J0, A, NJ = (7.8, -1302.8), (341.0, -1000.0), (-50.9, -887.2)
GN = R1((-34.8, -1096.0))                               # 난계로에서 정문길이 갈라지는 자리
NG1 = [((-54.1, -1005.7), NJ, (-49.7, -948.9)), ((-54.1, -1005.7), (-17, -1194.5), (-58.4, -1108.3)), ((-17, -1194.5), (-14, -1200.6), (-15.5, -1197.5)), ((-14, -1200.6), J0, (7, -1251.7)), (J0, (-9.1, -1400.4), (8.6, -1351.6))]
def cut(seg, p):                                        # 휜 길을 p에 가까운 자리에서 둘로
    a, b, c = [np.array(v, float) for v in seg]; T = np.linspace(0, 1, 2001)[:, None]; P = (1 - T) ** 2 * a + 2 * T * (1 - T) * c + T * T * b; t = float(T[np.argmin(np.hypot(*(P - p).T))][0]); q0, q1 = a + (c - a) * t, c + (b - c) * t; m = q0 + (q1 - q0) * t; return R1(m), (R1(a), R1(m), R1(q0)), (R1(m), R1(b), R1(q1))
GN, NGa, NGb = cut(NG1[1], D(1147, 824))
NAN = LineString(np.vstack([bez(*NG1[0][:2], NG1[0][2], 16)[::-1], bez(*NG1[1][:2], NG1[1][2], 30)[1:], bez(*NG1[2][:2], NG1[2][2], 4)[1:], bez(*NG1[3][:2], NG1[3][2], 16)[1:], bez(*NG1[4][:2], NG1[4][2], 16)[1:]]))
MH = joined(road_of(['[풍림] 무학봉길\r', '[풍림] 무학봉길'] and ['[풍림] 무학봉길'])) if '[풍림] 무학봉길' in _map else None
_mh = [s for l, s in zip([l.rstrip() for l in _map.split('\n') if re.match(r'\s*\{ a: \[[-\d.]+, [-\d.]+\], b: \[[-\d.]+, [-\d.]+\], width: [\d.]+', l)], _segs) if l.endswith('[풍림] 무학봉길')]; _mh.sort(key=lambda s: s[0][0]); MH = LineString(np.vstack([bez(s[0], s[1], s[3], 14) for s in _mh]))
ME = LineString(np.vstack([bez(A, (404, -1020.5), (363, -1025), 14), [(549, -1038.5)]]))
KEEP = [(NAN, 22.5), (MH, 14.5), (ME, 12.5)]
def chain(px, a=None, b=None):                          # px 마디 → 매끈한 곡선 토막들
    N = [np.array(D(*q), float) for q in px]; N[0] = np.array(a or N[0]); N[-1] = np.array(b or N[-1]); m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]
    return [(R1(m[i]), R1(m[i + 1]), R1(N[i + 1])) for i in range(len(m) - 1)] if len(N) > 2 else [(R1(N[0]), R1(N[1]), None)]
class Road:
    def __init__(s, name, segs, w, sw, H, lanes=2, fall=26, ex=''):
        s.name, s.segs, s.w, s.sw, s.lanes, s.fall, s.ex = name, segs, w, sw, lanes, fall, ex; s.line = LineString(np.vstack([bez(*g, 14)[(0 if i == 0 else 1):] for i, g in enumerate(segs)])); s.L = s.line.length
        d = [s.line.project(Point(p)) for p, _ in H]; d[0] = 0; d[-1] = s.L; s.f = PchipInterpolator(d, [float(nat(*p)[0]) if h is None else h for p, h in H])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
def pr_(q, h): return (D(*q), h)
CN, HN_, VN = R1(D(1487, 487)), R1(D(1404, 425)), R1(D(1700, 545))      # 사거리(무학봉7길 ↔ 난계로 갈림길 ↔ 베스트빌), 무학봉 산책길 갈림, 베스트빌 안 갈림
hC, hA = 6.6, -19.5
NB = Road('난계로 갈림길', chain([(1248, 437), (1285, 414), (1340, 409), (1404, 425)], J0, HN_) + chain([(1404, 425), (1448, 458), (1487, 487)], HN_, CN), 13, 4, [(J0, None), (D(1262, 428), None), pr_((1290, 416), -7.4), pr_((1345, 412), -3.6), (HN_, .6), pr_((1448, 456), 4), (CN, hC)], fall=24, ex='kind: "school", ')
M7 = Road('무학봉7길', chain([(1487, 487), (1462, 520), (1449, 575), (1437, 640), (1433, 690), (1437, 738), (1452, 795), (1485, 843), (1535, 880), (1605, 913), (1675, 943), (1760, 964), (1847, 972)], CN, A), 13, 4, [(CN, hC), pr_((1447, 590), 5.8), pr_((1434, 655), 4.7), pr_((1437, 730), 2.4), pr_((1460, 806), -1.2), pr_((1530, 877), -5.8), pr_((1600, 910), -9.6), pr_((1675, 942), -13.2), pr_((1770, 965), -17.4), (A, hA)], fall=28)
GH = R1(D(1587, 1100)); XJ = (206.5, -906.6)
XZ = Road('왕십리자이 주차장 앞', [(XJ, GH, None)], 13, 4, [(XJ, None), (GH, -13.5)], fall=1)
BV = Road('베스트빌 가운데길', chain([(1487, 487), (1520, 500), (1640, 501), (1675, 520), (1700, 545)], CN, VN), 12, 3.4, [(CN, hC), pr_((1530, 500), 8), pr_((1610, 501), 10), (VN, 11.4)], fall=22)
BE = Road('베스트빌 동쪽 고리', chain([(1700, 545), (1742, 524), (1772, 500), (1773, 440), (1762, 424), (1715, 424)], VN), 9.5, 2, [(VN, 11.4), pr_((1772, 490), 12.4), pr_((1715, 424), 12.6)], fall=18)
BSN = R1(D(1712, 702))
BS = Road('베스트빌 남쪽길', chain([(1700, 545), (1692, 575), (1712, 612), (1713, 660), (1712, 702)], VN, BSN) + chain([(1712, 702), (1650, 704), (1580, 704), (1480, 706)], BSN), 9.5, 2, [(VN, 11.4), pr_((1712, 640), 9.4), (BSN, 8.4), pr_((1580, 704), 7.4), pr_((1480, 706), 6.6)], fall=18)
SWJ = cut((A, (404., -1020.5), (363., -1025.)), (373.8, -1019.6))[0]     # 무학봉길 동쪽에서 갈라지는 자리
SW = Road('스위첸 앞길', chain([(1905, 938), (1893, 912), (1855, 911), (1800, 921), (1750, 925), (1706, 916), (1690, 906)], SWJ), 9, 2, [(SWJ, None), pr_((1893, 912), -18.8), pr_((1850, 912), -16.4), pr_((1800, 921), -14.2), pr_((1750, 925), -12.4), pr_((1690, 906), -10.6)], fall=16)
W31 = (396.3, -1358.2)
HL = Road('무학봉 산책로', chain([(1404, 425), (1432, 400), (1480, 381), (1530, 374), (1568, 354), (1640, 346), (1760, 345), (1880, 345), (1925, 342)], HN_, W31), 9, 3, [(HN_, .6), pr_((1440, 397), 3.8), pr_((1500, 379), 7.6), pr_((1575, 352), 11), pr_((1700, 345), 13.4), pr_((1830, 345), 12.4), (W31, None)], fall=20, ex='noLamp: true, ')
SP = Road('배롱소공원 앞', [(R1(D(1397, 1250)), R1(D(1397, 1240)), None)], 4, 0, [(D(1397, 1250), None), (D(1397, 1240), None)])
ROADS = [NB, M7, XZ, BV, BE, BS, SW, HL]; RD = {r.name: r for r in ROADS}
# ── 앞으로 지을 단지 터: (이름, 둘레 px, 높이) — 길 높이와 어울리는 평평한 단. 사이는 비탈로 잇는다 ──
PADS_ = [('베스트빌 107동·주차장', [(1484, 545), (1574, 545), (1574, 692), (1472, 692), (1480, 620)], 7.0), ('베스트빌 105·106동', [(1475, 718), (1695, 718), (1695, 764), (1475, 764)], 6.4), ('베스트빌 104동', [(1590, 600), (1696, 612), (1700, 690), (1590, 690)], 8.4), ('베스트빌 상가', [(1592, 516), (1660, 516), (1684, 560), (1682, 595), (1592, 595)], 10.0),
         ('베스트빌 101동', [(1508, 368), (1690, 368), (1690, 486), (1508, 486)], 10.8), ('베스트빌 102·103동', [(1712, 372), (1845, 372), (1848, 560), (1845, 605), (1800, 620), (1730, 612), (1716, 560), (1790, 510), (1790, 408), (1712, 408)], 12.6), ('베스트빌 놀이터', [(1712, 440), (1755, 440), (1755, 490), (1712, 520)], 12.2),
         ('어울림 위 마당', [(1475, 778), (1548, 778), (1548, 815), (1530, 832), (1492, 800)], 2.2), ('어울림소공원', [(1590, 840), (1662, 838), (1668, 880), (1650, 900), (1606, 884)], -5.2), ('스위첸 101동', [(1688, 772), (1836, 772), (1838, 870), (1822, 902), (1712, 903), (1690, 885)], -8.4), ('스위첸 102동', [(1845, 790), (1982, 790), (1990, 862), (1925, 880), (1885, 896), (1848, 885)], -13.2), ('스위첸 103동', [(1866, 700), (1935, 590), (2022, 590), (2022, 690), (1925, 772), (1866, 776)], .5)]
PADG = [(n, G_(*q), h) for n, q, h in PADS_]
ZB = G_((1500, 470), (1420, 420), (1470, 372), (1560, 340), (1900, 340), (1960, 400), (2030, 570), (2036, 700), (2004, 800), (2002, 872), (1935, 905), (1880, 930), (1845, 955), (1770, 955), (1680, 930), (1600, 900), (1530, 860), (1470, 790), (1450, 730), (1450, 620), (1475, 530))      # 통째로 새로 정하는 땅
_pg = Polygon([]);                                      # 풍림아이원·하이베르 부지(그 안은 그대로 둔다)
def blend(x, z):                                        # 단지 밖 땅: (높이, 비중)
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); num = den = 0; w1 = np.zeros(x.shape)
    dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0)
    for r in ROADS: q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; w1 = np.maximum(w1, sm(1 - (d - 1.5) / r.fall))
    for _, g, h in PADG: d = shapely.distance(g, P); w = (1 / (d + .9)) ** 3; num = num + w * h; den = den + w
    w1 = np.maximum(w1, sm((np.where(shapely.contains(ZB, P), shapely.distance(ZB.exterior, P), 0)) / 16)); w = w1 * sm(dk / 12 + .01); w = np.where(dk <= 0, 0, w); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 단지 땅: 난계로·갈림길·무학봉7길·무학봉길로 둘러싸인 한 덩이(왕도교회·배롱소공원 포함) ──
_a = [c for c in NAN.coords if -1302.9 <= c[1] <= -887.1]; _ring = Polygon(np.vstack([_a, NB.line.coords, M7.line.coords, list(MH.coords)[::-1]])).buffer(0)
SITE = max(geoms(_ring.difference(unary_union([NAN.buffer(22.5), MH.buffer(14.5)] + [r.buf() for r in (NB, M7)] + [XZ.line.buffer(10.5, cap_style=2)]))), key=lambda g: g.area); SITE = max(geoms(Polygon(SITE.exterior).simplify(.12).buffer(-1.2).buffer(1.2)), key=lambda g: g.area)
# ── 단 높이 ──
P1 = 5.0; PN1 = 2.4; TD = 7.1; TS_ = -3.6; T102 = 4.6; T103 = 4.6; T104 = 3.4; P0 = -3.6; GF_ = -13.4      # 회차로, 101동 앞마당, 상가 지붕 마당(101동 2층), 상가 바닥, 102·103·104동, 아래 마당(105~107동), 주차장 입구
PADH = {'101': 0.0, '102': T102, '103': T103, '104': T104, '105': P0, '106': P0, '107': P0}
SCY = 1.5                                               # 높이 배율(모든 동 같게). 가로·세로는 fit.json(스카이뷰 윤곽에 맞춘 값)
FIT, FT = [json.load(open(os.path.join(HERE, f))) for f in ('fit.json', 'foot.json')]
def turn(p, r): r = radians(r); return (p[0] * cos(r) + p[1] * sin(r), -p[0] * sin(r) + p[1] * cos(r))      # 게임 rotationDeg와 같은 방향
PL = {k: (v['x'], v['z']) for k, v in FIT.items()}; ROT = {k: v['rot'] for k, v in FIT.items()}; SC = {k: v['sc'] for k, v in FIT.items()}
def foot(k): return Polygon([(PL[k][0] + SC[k] * a, PL[k][1] + SC[k] * b) for a, b in (turn(p, ROT[k]) for p in FT[k])]).buffer(0)
CH = dict(x=-8.6, z=-981.8, y=7.7, sc=1.5)              # 왕도교회
GATE = (D(1216, 822), P1 - .6)                           # 정문 문주 가운데
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    print('땅', round(SITE.area), SITE.bounds); gx, gz = np.meshgrid(np.arange(-70, 480, 3), np.arange(-1400, -825, 3)); O = outer(gx.ravel(), gz.ravel()).reshape(gx.shape); f, a = plt.subplots(figsize=(24, 24)); c = a.contour(gx, gz, O, levels=np.arange(-26, 24, 1), cmap='jet', linewidths=.8); a.clabel(c, fontsize=9); a.plot(*SITE.exterior.xy, 'k-', lw=2)
    for r in ROADS: a.plot(*r.line.xy, 'k--', lw=1); [a.text(p.x, p.y, f'{float(r.f(d)):.1f}', color='r', fontsize=9) for d in np.arange(0, r.L, 25) for p in [r.line.interpolate(d)]]
    for k in PL: a.plot(*foot(k).exterior.xy, 'b-')
    for q in list(SITE.exterior.coords)[::4]: a.text(*q, f'{float(outer(*q)[0]) + .45:.1f}', fontsize=8, color='m')
    a.invert_yaxis(); a.set_aspect('equal'); plt.tight_layout(); plt.savefig('/home/claude/work/lay.jpg', dpi=70)
    # 상류 기울기 점검
    for r in ROADS: d = np.arange(0, r.L, 5); print(r.name, round(r.L), '최대 기울기 %', round(float(np.abs(np.diff(r.f(d)) / 5).max() * 100), 1))

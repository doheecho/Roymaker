# 바닥 구역·높이: 건물 터는 평평하게, 나머지는 둘레 보도 높이와 매끈하게 잇는다(서울숲삼부 블록과 같은 방식)
from layout import *; from layout import _big
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt as edt
OUT = lambda x, z: outer(x, z) + .45; ALLP = SITE
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
reg = []; add = lambda n, g, f, m: reg.append((n, g, f, m))
at = lambda *p: n1(*D(*p)) + .45
YARD = -34.0                                            # 경찰서 마당(둘레 길보다 1~4 높다)
HB = {'edu': at(1420, 552), 'tower': at(1420, 700), 'annex': at(1500, 700), 'council': at(1440, 845), 'kid': at(1440, 990), 'youth': at(1310, 1020)}
for a, b in (('edustair', 'edu'), ('towern', 'tower'), ('pod', 'tower'), ('atr', 'tower'), ('annst', 'annex'), ('wing', 'council')): HB[a] = HB[b]
for k in ('riot', 'riotlow', 'round', 'police', 'polback', 'pollow', 'annexp'): HB[k] = YARD
PADS = [(g.buffer(1.2, join_style=2), HB[k]) for k, g in FP.items()]
for k, g in FP.items(): add('base', g, c_(HB[k]), 'conc')
# ── 청소년센터 지하주차장 내려가는 길 ──
RA0, RA1 = np.array(D(1322, 1090.5)), np.array(D(1392, 1097.5)); RU = (RA1 - RA0) / np.hypot(*(RA1 - RA0)); RL = float(np.hypot(*(RA1 - RA0))); RH0 = at(1322, 1090); RW = 2.9
add('ramp', LineString([RA0, RA1]).buffer(RW, cap_style=2).intersection(SITE_A), lambda x, z: RH0 - 5.4 * np.clip(((np.asarray(x) - RA0[0]) * RU[0] + (np.asarray(z) - RA0[1]) * RU[1]) / RL, 0, 1), 'rampf')
# ── 경찰서: 정문 비탈길(붉은 포장)·마당 ──
GTOP, GBOT = np.array(D(1368, 1304)), np.array(D(1368, 1352)); GLEN = float(np.hypot(*(GBOT - GTOP))); GATE = P_((1357, 1304), (1379, 1304), (1380, 1362), (1356, 1362)).intersection(SITE_B); gb = float(OUT(*D(1368, 1350))[0])
GF = lambda x, z: YARD + (gb - YARD) * np.clip((np.asarray(z) - GTOP[1]) / GLEN, 0, 1)
add('gate', P_((1368, 1304), (1373.5, 1304), (1374, 1362), (1368, 1362)).intersection(GATE), GF, 'greenp'); add('gate', GATE, GF, 'redp')
BG = [P_((1190, 1200), (1238, 1200), (1246, 1262), (1216, 1262), (1216, 1312), (1240, 1318), (1262, 1343), (1354, 1340), (1354, 1362), (1180, 1370)), P_((1381, 1328), (1440, 1331), (1440, 1362), (1381, 1362))]
SET = 2.6; YP = _big(SITE_B.buffer(-SET, join_style=2))      # 담 안쪽 마당. 담 밖은 길가 화단
add('plawn', unary_union(BG).intersection(YP), c_(YARD), 'grass'); add('yard', YP, c_(YARD), 'asphalt'); PADS.append((YP, YARD))
add('verge', SITE_B, OUT, 'grass')
# ── 청소년센터 옆 꽃마루 화단: 남쪽이 한 단 높고 북쪽 광장으로 비스듬히 내려온다 ──
GD = P_((1326, 898), (1392, 903), (1404, 978), (1343, 976), (1343, 966), (1318, 965)); gn, gs = at(1360, 900), HB['youth'] + 1.6
GDF = lambda x, z: gn + .2 + (gs - gn - .2) * np.clip((np.asarray(z) - D(0, 905)[1]) / (D(0, 945)[1] - D(0, 905)[1]), 0, 1)
add('bed', P_((1352, 930), (1382, 933), (1380, 960), (1350, 957)), GDF, 'soil'); add('garden', GD, GDF, 'grass')
# ── 구청 쪽 바닥 ──
add('court', P_((1419, 590), (1449, 592), (1446, 627), (1416, 624)), None, 'court'); add('redw', P_((1325, 578), (1372, 581), (1450, 587), (1450, 591), (1372, 586), (1325, 584)), None, 'redp')
add('lot', P_((1421, 440), (1447, 436), (1475, 455), (1497, 450), (1512, 470), (1488, 478), (1485, 497), (1436, 490), (1432, 476), (1421, 476)), None, 'asphalt')
add('lot2', P_((1503, 516), (1535, 520), (1550, 545), (1566, 573), (1586, 597), (1535, 592), (1531, 570), (1503, 562)), None, 'asphalt')
add('plaza', P_((1322, 553), (1346, 551), (1366, 562), (1395, 557), (1412, 560), (1480, 562), (1500, 575), (1488, 592), (1446, 630), (1362, 626), (1362, 594), (1322, 592)), None, 'btile')
WALKP = P_((1364, 640), (1392, 645), (1387, 727), (1397, 760), (1402, 800), (1408, 840), (1419, 900), (1428, 960), (1440, 1036), (1421, 1042), (1409, 962), (1399, 900), (1389, 840), (1379, 800), (1372, 760), (1363, 690))
add('plaza', P_((1316, 642), (1366, 645), (1364, 692), (1340, 668), (1316, 666)), None, 'lpave'); add('walk', WALKP, None, 'lpave')
add('pond', P_((1357, 832), (1384, 834), (1392, 862), (1354, 866)), None, 'water'); add('deck', P_((1353, 828), (1387, 830), (1396, 866), (1350, 870)), None, 'gran1')
add('plaza', P_((1326, 742), (1372, 733), (1444, 737), (1446, 780), (1456, 795), (1478, 800), (1474, 818), (1430, 824), (1404, 842), (1388, 840), (1366, 826), (1358, 780), (1322, 776)), None, 'btile')
add('plaza', P_((1310, 872), (1400, 878), (1404, 896), (1306, 893)), None, 'btile')
add('ypath', P_((1412, 900), (1438, 905), (1434, 955), (1424, 958)), None, 'paver')
# ── 놀이터 ──
PLC = P_((1444, 1012), (1470, 1006), (1502, 1012), (1508, 1032), (1492, 1052), (1470, 1058), (1450, 1050), (1440, 1034))
MOUND = [(P_((1452, 1012), (1476, 1010), (1484, 1022), (1462, 1027), (1450, 1022)), 1.5), (P_((1460, 1028), (1474, 1028), (1480, 1042), (1470, 1050), (1458, 1046)), 2.4), (P_((1447, 1036), (1456, 1037), (1456, 1047), (1447, 1046)), .9)]
add('play', unary_union([g for g, _ in MOUND]).buffer(.4), None, 'rubteal'); add('play', PLC, None, 'ruborg')
add('ppath', P_((1424, 998), (1512, 1002), (1514, 1092), (1486, 1102), (1440, 1102), (1420, 1072)), None, 'rubgrey'); add('tri', P_((1410, 1098), (1520, 1098), (1520, 1140), (1440, 1165)), None, 'gran1')
# ── 청소년센터 둘레·지하철 공사 자리 ──
add('front', P_((1300, 975), (1323, 965), (1295, 1082), (1290, 1090), (1255, 1090)), None, 'brickg'); add('front', P_((1285, 1080), (1395, 1084), (1410, 1000), (1424, 1040), (1412, 1110), (1285, 1100)), None, 'brickg')
add('kidy', P_((1434, 952), (1508, 960), (1508, 1000), (1432, 998)), None, 'paver'); add('epath', P_((1490, 860), (1512, 860), (1512, 960), (1482, 960)), None, 'grass')
WOOD = 'grass'
REG = []; used = None
for n, p, f, m in reg:
    p = p.intersection(ALLP).buffer(0)
    if p.is_empty: continue
    r = p if used is None else p.difference(used); r = r.buffer(-.02).buffer(.02); used = p if used is None else used.union(p)
    for g in geoms(r, .4): REG.append((n, g.simplify(.04), f, m))
for g in geoms(ALLP.difference(used).buffer(-.02).buffer(.02), .3): REG.append(('wood', g, None, WOOD))
ST_ = 1.5; b0 = ALLP.bounds; GX, GZ = floor(b0[0]) - 6, floor(b0[1]) - 6; NX, NZ = int((b0[2] - GX) / ST_) + 6, int((b0[3] - GZ) / ST_) + 6
gx_, gz_ = np.meshgrid(GX + ST_ * np.arange(NX), GZ + ST_ * np.arange(NZ)); PT = shapely.points(gx_, gz_); shapely.prepare(ALLP); inside = shapely.contains(ALLP, PT)
EH = OUT(gx_.ravel(), gz_.ravel()).reshape(NZ, NX); H = EH.copy(); fix = ~inside
for g, h in PADS: k = shapely.contains(g, PT) & inside; H[k] = h; fix |= k
WT = .004; free = inside & ~fix; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); n0 = len(fj); A_r, A_c, A_v = [], [], []; b = WT * EH[fj, fi]; dg = np.full(n0, WT)
for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    q = ids[fj + dj, fi + di]; Fx = q < 0; hh = H[fj + dj, fi + di]; m = q >= 0; A_r.append(np.nonzero(m)[0]); A_c.append(q[m]); A_v.append(-np.ones(m.sum())); dg += m; b = b + np.where(Fx, hh, 0); dg += Fx
A = sp.csr_matrix((np.concatenate(A_v + [dg]), (np.concatenate(A_r + [np.arange(n0)]), np.concatenate(A_c + [np.arange(n0)]))), shape=(n0, n0)); H[fj, fi] = sla.spsolve(A, b)
def base_h(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); return map_coordinates(H, [np.clip((z - GZ) / ST_, 0, NZ - 1), np.clip((x - GX) / ST_, 0, NX - 1)], order=1)
FX = [r for r in REG if r[2] is not None]; [shapely.prepare(r[1]) for r in FX]
def gha(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = base_h(x, z); d = np.zeros(o.shape, bool)
    for _, g, f, _m in FX:
        k = ~d & shapely.intersects_xy(g, x, z)
        if k.any(): o[k] = np.ravel(f(x[k], z[k])); d |= k
    return o
gh = lambda x, z: float(gha(x, z)[0])
def earcut(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; P = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if P.intersects(k): yield from geoms(k if P.contains(k) else poly.intersection(k), .01)
if __name__ == '__main__': print(len(REG), {k: round(v, 1) for k, v in HB.items()}, 'gate', round(gb, 1), 'garden', round(gn, 1), round(gs, 1), {n for n, *_ in REG})

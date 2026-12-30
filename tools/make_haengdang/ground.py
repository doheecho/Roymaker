# 바닥 구역·높이: 둘레 보도 높이와 건물 터 사이를 매끈하게 잇는다(먼저 넣은 구역이 위)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도 윗면
reg = []; add = lambda n, g, f, m: reg.append((n, g, f, m))
HB = {}; PADS = []
def pad(k, g, h, m=1.2): HB[k] = h; PADS.append((g.buffer(m, join_style=2), h))
def front(v): e = SITE.exterior.interpolate(SITE.exterior.project(Point((np.array(v[0]) + np.array(v[1])) / 2))); return float(OUT(e.x, e.y)[0]) + .02
nc = lambda *p: n1(*E(*p)) + .45
pad('KT', KT, nc(610, 1290)); pad('KTA', KTA, nc(625, 1075)); LB = nc(1010, 1240); [pad(k, KEY[k], LB) for k in ('LIB', 'LIBN', 'LIBW', 'ROT')]
HH = -41.1; [pad(k, KEY[k], HH) for k in ('HALL', 'FLY', 'HALN', 'GLS')]; WH = nc(1260, 1160); [pad(k, KEY[k], WH) for k in ('WAT', 'WATB', 'WATG')]
pad('NAR', NAR, nc(1190, 215)); pad('KAM', KAM, front([E(1459, 374), E(1400, 288)]))
for k, v in ST.items(): pad(k, STF[k], front(v), .5)
for k, g in {**KEY, **STF}.items(): add('base', g, c_(HB[k]), 'conc')
# ── 소월아트홀 앞 넓은 계단(광장 → 현관): 바닥은 비탈, 계단은 build.py가 얹는다 ──
SA, SB = np.array(E(1500, 1177)), np.array(E(1614, 1147)); SU = (SB - SA) / np.hypot(*(SB - SA)); SN = np.array((-SU[1], SU[0])); SL = 13.5; SLAND = 3.6      # SN: 남쪽으로 내려간다
SH0 = min(n1(*(SA + SN * (SL + 1))), n1(*(SB + SN * (SL + 1)))) + .45
STEPS = Polygon([SA - SU * 7 + SN * .0, SB, SB + SN * SL, SA - SU * 7 + SN * SL]).buffer(0)
def stepf(x, z): d = (np.asarray(x) - SA[0]) * SN[0] + (np.asarray(z) - SA[1]) * SN[1]; return HH + (SH0 - HH) * np.clip((d - SLAND) / (SL - SLAND), 0, 1)
add('steps', STEPS, stepf, 'gran1')
# ── 차가 다니는 길(px) ──
AL = {'12길': (curve((860, 432), (905, 455), (940, 492), (972, 540), (985, 585), (1030, 632), (1075, 672), (1130, 706), (1222, 754), (1290, 792), (1350, 818), (1430, 838), (1520, 850), (1620, 852), (1700, 842), (1760, 822), (1800, 800)), 7.2),
      '왕십리로 안길': (curve((1625, 520), (1575, 540), (1520, 560), (1450, 582), (1395, 588), (1345, 570), (1300, 535), (1262, 500), (1232, 466)), 7.4),
      '남쪽 골목': (curve((1222, 754), (1200, 800), (1170, 850), (1140, 895), (1108, 945)), 5.0), '북쪽 골목': (curve((1238, 760), (1252, 690), (1280, 660), (1292, 600)), 4.0),
      '도서관길': (curve((525, 1006), (600, 1016), (700, 1044), (782, 1076), (828, 1112), (880, 1160), (935, 1220), (990, 1276), (1048, 1326), (1092, 1352)), 8.6),
      '수도사업소 길': (curve((1190, 1345), (1200, 1310), (1222, 1268), (1235, 1225)), 7.6), '예술회관 주차장': (curve((1850, 882), (1790, 905), (1700, 922), (1600, 922), (1520, 900), (1440, 890)), 8.0),
      '블루핸즈': (curve((640, 762), (720, 786), (800, 822), (900, 880)), 9.0), 'KT 마당': (curve((585, 1118), (640, 1118), (760, 1122), (830, 1175)), 9.5)}
ALLEY = unary_union([l.buffer(w / 2, cap_style=2) for l, w in AL.values()])
FREE = MAJOR.buffer(.3)
# 공원
PLAY = PP((1452, 1392), (1460, 1345), (1490, 1312), (1540, 1292), (1610, 1284), (1650, 1255), (1700, 1240), (1706, 1262), (1690, 1272), (1650, 1300), (1625, 1322), (1580, 1330), (1550, 1345), (1510, 1352), (1480, 1372), (1470, 1395)).union(PP((1500, 1350), (1560, 1338), (1640, 1318), (1690, 1290), (1710, 1310), (1660, 1350), (1560, 1375), (1500, 1380)))
DUNE = PP((1535, 1348), (1552, 1320), (1582, 1318), (1580, 1340), (1558, 1352)); FUT = PP((1356, 1318), (1440, 1340), (1432, 1372), (1348, 1346)); SAND = PP((1722, 1262), (1800, 1212), (1822, 1226), (1748, 1290), (1728, 1284))
add('dune', DUNE, None, 'bconc'); add('fut', FUT, None, 'courtv'); add('sand', SAND, None, 'sand'); add('play', PLAY, None, 'rubberb')
PLZ = PP((1440, 1190), (1462, 1172), (1610, 1150), (1660, 1192), (1700, 1228), (1770, 1198), (1812, 1190), (1890, 1158), (1930, 1120), (1960, 1100), (2010, 1130), (1980, 1190), (1880, 1212), (1790, 1212), (1716, 1262), (1660, 1290), (1600, 1310), (1500, 1330), (1462, 1375), (1466, 1420), (1440, 1420), (1444, 1340), (1360, 1312), (1240, 1332), (1222, 1330), (1240, 1306), (1330, 1296), (1412, 1262), (1408, 1200))
EPL = PP((1662, 990), (1700, 985), (1790, 968), (1822, 930), (1850, 925), (1960, 1070), (1930, 1080), (1880, 1020), (1800, 1040), (1720, 1058), (1700, 1072), (1690, 1104), (1672, 1000))
PATH = unary_union([curve((1690, 1100), (1740, 1110), (1800, 1120), (1860, 1140), (1930, 1120)).buffer(2.2), curve((1790, 1212), (1830, 1230), (1900, 1200), (1960, 1160)).buffer(2.0)])
add('alley', AL['도서관길'][0].buffer(4.3, cap_style=2), None, 'asphalt'); add('yel', PP((1156, 1316), (1180, 1310), (1186, 1334), (1158, 1338)).union(PP((1216, 1312), (1236, 1308), (1240, 1330), (1220, 1334))).union(PP((1000, 1352), (1022, 1346), (1022, 1368), (1004, 1384))), None, 'yelp')
add('plz', PLZ.difference(FREE), None, 'paver'); add('eplz', EPL.difference(FREE), None, 'rbrickp2'); add('path', PATH, None, 'paver')
WLOT = PP((1190, 1160), (1330, 1130), (1398, 1110), (1402, 1240), (1240, 1272), (1230, 1300), (1200, 1310), (1192, 1240)); add('lot', WLOT, None, 'asphalt')
HLOT = PP((1345, 846), (1440, 862), (1560, 882), (1700, 872), (1790, 852), (1850, 862), (1870, 900), (1790, 945), (1640, 962), (1626, 930), (1560, 915), (1450, 940), (1435, 905), (1350, 920)); add('lot', HLOT, None, 'asphalt')
NLOT = PP((1200, 340), (1290, 288), (1330, 330), (1396, 420), (1330, 500), (1250, 480), (1200, 430)); add('lot', NLOT, None, 'asphalt')
BLOT = PP((608, 860), (640, 772), (690, 716), (760, 752), (965, 858), (935, 940), (800, 870), (660, 905), (600, 900)); add('lot', BLOT, None, 'asphalt'); add('dirt', PP((590, 905), (660, 905), (780, 925), (870, 1012), (840, 1040), (760, 1036), (640, 1004), (588, 990)), None, 'dirt')
KLOT = PP((590, 1080), (660, 1068), (790, 1086), (900, 1200), (905, 1240), (860, 1200), (790, 1190), (600, 1190)); add('lot', KLOT, None, 'asphalt')
add('alley', unary_union([l.buffer(w / 2, cap_style=2) for k, (l, w) in AL.items() if k != '도서관길']), None, 'asphalt')
# 길가 띠·골목 바탕·풀밭
NPLZ = PP((1040, 60), (1420, 60), (1480, 420), (1300, 290), (1290, 222), (1140, 215), (1040, 330), (940, 390), (900, 380)); add('nplz', NPLZ, None, 'walkg')
_far = SITE.exterior.buffer(9); FRW = unary_union([PP((1380, 280), (1470, 380), (1800, 830), (1870, 905), (1830, 905), (1740, 830), (1640, 720), (1540, 580), (1440, 400), (1370, 290)), PP((560, 1190), (612, 1184), (624, 1400), (560, 1420)), PP((560, 1000), (590, 900), (620, 760), (700, 670), (845, 540), (1035, 310), (900, 300), (560, 700))]); add('front', FRW, None, 'walkg')
GRN = unary_union([PP((900, 1240), (950, 1250), (1010, 1330), (990, 1390), (620, 1400), (560, 1440), (560, 1480), (1010, 1420), (1010, 1340)), PP((655, 1040), (720, 1066), (796, 1100), (690, 1092), (656, 1068)), PP((580, 1020), (690, 1048), (650, 1062), (598, 1058)), PP((1168, 1144), (1330, 1106), (1332, 1124), (1190, 1158)), PP((1240, 1276), (1400, 1240), (1412, 1262), (1330, 1294), (1238, 1304)), PP((1400, 1106), (1452, 1130), (1470, 1165), (1412, 1200), (1402, 1190)), PP((1346, 824), (1440, 846), (1600, 862), (1700, 854), (1790, 826), (1800, 850), (1700, 872), (1560, 882), (1440, 862)), PP((1790, 920), (1830, 900), (1836, 930), (1812, 970), (1700, 990), (1700, 976)), PP((1380, 470), (1440, 520), (1430, 575), (1395, 575), (1370, 556)), PP((880, 940), (960, 930), (1000, 960), (985, 990), (900, 1040), (860, 1050)), PP((1096, 1290), (1160, 1290), (1160, 1320), (1100, 1340))])
add('lawn', GRN.difference(FREE), None, 'grass'); PARK = PP((1236, 1330), (1360, 1310), (1450, 1330), (1500, 1330), (1700, 1240), (1790, 1212), (2020, 1090), (2080, 1130), (1900, 1300), (1700, 1420), (1420, 1500), (1100, 1400)).union(PP((1610, 1130), (1690, 1104), (1700, 1060), (1800, 1040), (1900, 1030), (1960, 1090), (1900, 1160), (1700, 1228), (1620, 1170))); add('park', PARK.difference(FREE), None, 'grass')
WOOD = 'conc'
REG = []; used = None
for n, p, f, m in reg:
    p = p.intersection(ALLP).buffer(0)
    if p.is_empty: continue
    r = p if used is None else p.difference(used); r = r.buffer(-.02).buffer(.02); used = p if used is None else used.union(p)
    for g in geoms(r, .4): REG.append((n, g.simplify(.04), f, m))
for g in geoms(ALLP.difference(used).buffer(-.02).buffer(.02), .3): REG.append(('wood', g, None, WOOD))
# ── 매끈한 높이판(1.5 raw 격자, 라플라스) ──
ST_ = 1.5; b0 = ALLP.bounds; GX, GZ = floor(b0[0]) - 6, floor(b0[1]) - 6; NX, NZ = int((b0[2] - GX) / ST_) + 6, int((b0[3] - GZ) / ST_) + 6
gx_, gz_ = np.meshgrid(GX + ST_ * np.arange(NX), GZ + ST_ * np.arange(NZ)); PT = shapely.points(gx_, gz_); shapely.prepare(ALLP); inside = shapely.contains(ALLP, PT)
EH = OUT(gx_.ravel(), gz_.ravel()).reshape(NZ, NX); NH = nat(gx_.ravel(), gz_.ravel()).reshape(NZ, NX) + .45; H = np.where(inside, NH, EH); fix = ~inside
for g, h in PADS: k = shapely.contains(g, PT) & inside; H[k] = h; fix |= k
_st = shapely.contains(STEPS, PT) & inside; H[_st] = stepf(gx_[_st], gz_[_st]); fix |= _st
_far = ~inside & ~fix
WT = .03                                               # 원래 땅 쪽으로 아주 조금 당긴다
free = inside & ~fix; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = range(len(fj)); n0 = len(fj); A_r, A_c, A_v = [], [], []; b = WT * NH[fj, fi]; dg = np.full(n0, WT)
for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    q = ids[fj + dj, fi + di]; F = fix[fj + dj, fi + di] & (q < 0); hh = H[fj + dj, fi + di]; m = q >= 0; A_r.append(np.nonzero(m)[0]); A_c.append(q[m]); A_v.append(-np.ones(m.sum())); dg += m; b = b + np.where(F, hh, 0); dg += F
A = sp.csr_matrix((np.concatenate(A_v + [dg]), (np.concatenate(A_r + [np.arange(n0)]), np.concatenate(A_c + [np.arange(n0)]))), shape=(n0, n0)); H[fj, fi] = sla.spsolve(A, b)
H = np.where(_far, NH, H); H0 = H.copy()
from scipy.ndimage import distance_transform_edt as edt
_i = edt(~(inside | fix), return_distances=False, return_indices=True); H = np.where(inside | fix, H, H[_i[0], _i[1]])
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
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f, a = plt.subplots(figsize=(20, 20)); C = dict(asphalt='#666', grass='#7b5', paver='#ccc', conc='#ddd', walkg='#bbb', rubberb='#49c', dirt='#a86', sand='#da7', gran1='#fff')
    for n, g, _, m in REG: a.fill(*g.exterior.xy, color=C.get(m, '#e88'), lw=.6, ec='k')
    c = a.contour(gx_, gz_, np.where(inside, H, np.nan), levels=np.arange(-46, -33, .5), colors='b', linewidths=.6); a.clabel(c, fontsize=8); a.invert_yaxis(); a.set_aspect('equal'); plt.tight_layout(); plt.savefig('/home/claude/work/grd.jpg', dpi=60); print(len(REG), {k: round(v, 1) for k, v in HB.items()}, SH0)

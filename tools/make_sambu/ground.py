# 바닥 구역·높이: 광장·단지·마을마당을 구역으로 나누고, 건물 터와 길가 높이 사이를 매끈하게 잇는다
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45                    # 둘레 보도 윗면
ALLP = SITE.union(NPL)
# ── 단지 담 안(아스팔트가 바탕) ──
COMP = P_((1637, -1098), (1650, -1110), (1684, -1076), (1700, -1094), (1722, -1103), (1731, -1086), (1743, -1088), (1772, -1061), (1776, -1057), (1893, -1069), (1900, -1060), (1904, -1012), (1899, -994), (1898, -980), (1902, -962), (1912, -953), (1921, -890), (1926, -873), (1941, -872), (1955, -770), (1949, -764), (1925, -768), (1909, -775), (1904, -789), (1846, -824), (1833, -838), (1806, -850), (1795, -843), (1777, -857), (1771, -866), (1790, -893), (1788, -914), (1778, -924), (1764, -931), (1752, -944), (1736, -958), (1722, -969), (1714, -985), (1710, -1002), (1699, -1022), (1686, -1040), (1668, -1064)).intersection(SITE)
# ── 행당지하차도로 내려가는 마을마당 길 ──
IRP = [(1789, -846), (1812, -834), (1836, -816), (1862, -799), (1890, -781), (1925, -758), (1950, -742), (1970, -729), (1984.5, -719.5)]
IR = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain(IRP))])); IRW = 9.0
_d = lambda p: IR.project(Point(p)); IRF = PchipInterpolator([0, _d((1862, -799)), _d((1918, -762)), _d((1950, -742)), _d((1974, -726)), IR.length], [n1(1789, -846) + .45, n1(1862, -799) + .4, n1(1918, -762) + .3, -44.6, -46.4, -46.9]); IRH = lambda x, z: IRF(np.clip(shapely.line_locate_point(IR, shapely.points(x, z)), 0, IR.length))
reg = []; add = lambda n, g, f, m: reg.append((n, g, f, m))      # f = 높이 함수 또는 None(매끈한 땅)
PADS = []                                               # (터, 높이): 건물마다 평평하게
HB = {}
for k, g in {**AF, **SF}.items(): c = g.centroid; HB[k] = n1(c.x, c.y) + .45; PADS.append((g.buffer(1.5, join_style=2), HB[k]))
HB['105'] = n1(1930, -835) + .45
for k, v in ST.items(): e = SITE.exterior.interpolate(SITE.exterior.project(Point((np.array(v[0]) + np.array(v[1])) / 2))); HB[k] = float(OUT(e.x, e.y)[0]) + .02; PADS.append((STF[k].buffer(.6, join_style=2), HB[k]))
# 지하주차장 내려가는 길 두 곳: 위 → 아래
RAMP = {'A': ((1787.5, -983), (1832, -987.5), 6.4), 'B': ((1812, -898.8), (1841, -901.6), 5.0)}; RH = {}
for k, (a, b, w) in RAMP.items():
    a, b = np.array(a), np.array(b); u = (b - a) / np.hypot(*(b - a)); L = np.hypot(*(b - a)); h0 = n1(*a) + .45; RH[k] = (a, b, u, L, w, h0, h0 - 5.6)
    add('ramp' + k, LineString([a, b]).buffer(w, cap_style=2), (lambda a, u, L, h0: lambda x, z: h0 - 5.6 * np.clip(((np.asarray(x) - a[0]) * u[0] + (np.asarray(z) - a[1]) * u[1]) / L, 0, 1))(a, u, L, h0), 'rampf')
for k, g in {**AF, **SF, **STF}.items(): add('base', g, c_(HB[k]), 'conc')
# ── 왕십리역 광장(남쪽): 밝고 어두운 줄무늬 ──
PLZ = P_((1580, -1165), (1874, -1165), (1874, -1130), (1864, -1126), (1864, -1100), (1853, -1103), (1841, -1089.5), (1832, -1091), (1820, -1103), (1810, -1094), (1800, -1090.5), (1788, -1091), (1780, -1100), (1769, -1117), (1767.5, -1126), (1770, -1133), (1768, -1140), (1762, -1146), (1720, -1146), (1709, -1141), (1640, -1139), (1637, -1128), (1624, -1121), (1614, -1106), (1607, -1098), (1598, -1090)).intersection(SITE)
_isl = [affinity.rotate(affinity.scale(Point(1604, -1117).buffer(1), 5.5, 11), 25), affinity.scale(Point(1620, -1131).buffer(1), 7, 6)]
for g in _isl: add('isl', g, None, 'grass')
add('plaza', PLZ, None, 'stripe'); add('plaza', P_((1853, -1104), (1870, -1100), (1888, -1096), (1893, -1080), (1884, -1078), (1872, -1090), (1860, -1093)).intersection(SITE), None, 'stripe')
# ── 북쪽 광장 ──
NC = (1793.5, -1246.5); add('stage', Point(NC).buffer(13.2, 24), None, 'gran2'); add('stage', Point(NC).buffer(23.4, 40).intersection(NPL), None, 'gran1')
GRN = P_((1787, -1198), (1789, -1204), (1800, -1206.5), (1815, -1213), (1826, -1223), (1832, -1236), (1833.5, -1248), (1839, -1258), (1843, -1262), (1850, -1206), (1848, -1191), (1793, -1190.5)).intersection(NPL); GP = LineString([(1829, -1227), (1838, -1214), (1849, -1202)]).buffer(2)
add('nroof', P_((1819, -1200), (1846, -1200.5), (1846, -1189.5), (1819, -1189.5)).intersection(NPL), None, 'stripe'); add('path', GP.intersection(NPL), None, 'paver'); add('lawnN', GRN, None, 'grass')
add('plazaN', P_((1739, -1200), (1762, -1201), (1763, -1230), (1772, -1232), (1812, -1238), (1816, -1248), (1826, -1252), (1838, -1262), (1846, -1262), (1846, -1150), (1734, -1150)).intersection(NPL), None, 'stripe'); add('path', P_((1779, -1270), (1786, -1270), (1784, -1296), (1776, -1296)).intersection(NPL), None, 'paver')
# ── 마을마당 길과 광장 ──
_e1, _e0 = IR.interpolate(IR.length - 5), IR.interpolate(IR.length - 7); HPU = np.array((_e1.x - _e0.x, _e1.y - _e0.y)); HPU /= np.hypot(*HPU); HPN = np.array((HPU[1], -HPU[0])); HP = np.array((_e1.x, _e1.y))      # 행당지하차도 입구 가운데, HPN = 들어가며 왼쪽
HDW = 5.4; HDK = 3.0                                    # 차 굴 반 폭(raw), 굴 높이(모델 m)
HDT = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(chain([tuple(HP), tuple(HP + HPU * 13), (2010, -711.5), (2036, -721), (2054, -727), (EPX, -727)]))])); HDH = pw([(0, -46.85), (HDT.length * .5, -47.1), (HDT.length, EH_)])
_cap = Polygon([HP + HPN * 60, HP + HPN * 60 + HPU * 60, HP - HPN * 60 + HPU * 60, HP - HPN * 60]).intersection(SITE); add('hcap', _cap, c_(TOP + .45), 'conc')
add('ir', IR.buffer(IRW / 2, cap_style=2), IRH, 'asphalt'); _t = substring(IR, _d((1896, -777)), IR.length); add('irg', _t.parallel_offset(-(IRW / 2 + 1.9), 'left').buffer(1.9, cap_style=2).intersection(SITE), lambda x, z: IRH(x, z) + .22, 'greenw')
IRL = _t if 0 else substring(IR, 10, IR.length); add('irs', IRL.parallel_offset(IRW / 2 + 1.7, 'left').buffer(1.7, cap_style=2).intersection(SITE).difference(COMP), lambda x, z: IRH(x, z) + .22, 'paver')
MP = LineString([(1800, -829), (1812, -823), (1826, -812), (1838, -801), (1848, -788), (1862, -778), (1880, -776), (1894, -768)]); MM = unary_union([MP.buffer(4.2), affinity.rotate(affinity.scale(Point(1835, -806).buffer(1), 13, 6.5), 35), affinity.rotate(affinity.scale(Point(1886, -770).buffer(1), 12, 7), 30), LineString([(1826, -812), (1824, -797)]).buffer(2.4), LineString([(1880, -776), (1876, -760), (1868, -752)]).buffer(2.2)]).intersection(SITE)
add('mm', MM.difference(IR.buffer(IRW / 2 + .1)), None, 'mosaic')
add('gate', P_((1758, -860), (1772, -866), (1806, -850), (1800, -838), (1784, -828), (1770, -836)).intersection(SITE).difference(COMP), None, 'asphalt')
# ── 단지 안 잔디·놀이터·포장 ──
PLAY = P_((1858, -1011), (1897, -1010), (1896, -985), (1867, -985), (1866, -999), (1858, -999)); add('play', PLAY, None, 'rubberd'); add('walk', P_((1851, -1019), (1893, -1021), (1893, -1009), (1899, -1009), (1898, -983), (1853, -983)), None, 'rbrickp')
add('lot', P_((1849, -816), (1897, -786), (1890, -778), (1842, -809)).intersection(COMP), None, 'paver')
_lw = {'101': 5.5, '102': 5, '103': 5.5, '104': 6, '105': 6, '106': 6.5, '107': 5}
LAW = unary_union([AF[k].buffer(v, join_style=1) for k, v in _lw.items()] + [P_((1859, -984), (1897, -984), (1901, -960), (1890, -952), (1888, -971), (1862, -968)), P_((1806, -866), (1818, -876), (1822, -851), (1832, -842), (1812, -851)), P_((1699, -1040), (1709, -1030), (1702, -1024), (1693, -1034)), P_((1722, -970), (1746, -960), (1752, -946), (1737, -957)), P_((1893, -1034), (1902, -1030), (1903, -1012), (1893, -1021)), P_((1938, -872), (1954, -772), (1960, -772), (1945, -872))]).intersection(COMP).difference(unary_union([RAMP and LineString([a, b]).buffer(w + 1) for a, b, w in RAMP.values()]))
add('lawn', LAW, None, 'grass')
add('comp', COMP, None, 'asphalt')
# ── 상가 줄 앞·뒤 ──
_w = LineString([(1587, -1118), (1600, -1090), (1640, -1032), (1672, -984), (1705, -940), (1738, -893), (1768, -862)]).buffer(60, cap_style=2).intersection(SITE); STRIP = _w.difference(COMP).intersection(P_((1590, -1112), (1640, -1112), (1652, -1100), (1700, -1040), (1730, -970), (1775, -935), (1800, -900), (1790, -862), (1760, -850), (1580, -1090)))
_e = SITE.exterior.buffer(9); add('shopw', STRIP.intersection(_e), None, 'walkg'); add('yard', STRIP, None, 'conc')
WOOD = 'forest'
# 땅을 뚫는 자리: 굴 입구(어귀 바로 안쪽만)
def rect(p, u, hw, d0, d1): p, u = np.array(p, float), np.array(u, float); n = np.array((-u[1], u[0])); return Polygon([p + u * d0 + n * hw, p + u * d1 + n * hw, p + u * d1 - n * hw, p + u * d0 - n * hw])
HOLES = [('행당지하차도 서쪽', rect(HP, HPU, HDW + 4.2, -.6, 8)), ('행당지하차도 동쪽', rect((EPX, -727), (-1, 0), 9.6, -.4, 6.5))] + [(f'성동지하차도 {k}', rect(v['b'], v['u'], v['hw'] - .2, -.6, 9)) for k, v in UN.items()] + [(f'서울숲삼부 지하주차장 {k}', rect(b, u, w - .3, -.4, 7)) for k, (a, b, u, L, w, h0, h1) in RH.items()]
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
RAIL_E = shapely.distance(unary_union([RG3.line, RGW.line]), PT) < 30; RAIL_E &= (gz_ > -905)
fix &= ~(RAIL_E & (EH - NH > .8))                       # 오르막 도로 쪽은 옹벽이라 높이를 끌고 오지 않는다
for g, h in PADS: k = shapely.contains(g, PT) & inside; H[k] = h; fix |= k
_ir = shapely.distance(IR, PT) < IRW / 2 + 3; H[_ir & inside] = IRH(gx_[_ir & inside], gz_[_ir & inside]); fix |= _ir & inside
_far = ~inside & ~fix
WT = .004                                               # 원래 땅 쪽으로 아주 조금 당긴다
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
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f, a = plt.subplots(figsize=(22, 24)); a.imshow(np.where(inside, H, np.nan), extent=[GX, GX + NX * ST_, GZ + NZ * ST_, GZ], cmap='terrain', vmin=-48, vmax=-34); C = dict(asphalt='k', grass='g', stripe='b', forest='#063', mosaic='m')
    c = a.contour(gx_, gz_, np.where(inside, H, np.nan), levels=np.arange(-48, -33, .5), colors='k', linewidths=.4); a.clabel(c, fontsize=7)
    for n, g, _, m in REG: a.plot(*g.exterior.xy, lw=1, color=C.get(m, 'r')); q = g.representative_point(); g.area > 60 and a.text(q.x, q.y, n + f' {gh(q.x, q.y):.1f}', fontsize=7)
    a.set_aspect('equal'); plt.tight_layout(); plt.savefig('/home/claude/work/grd.jpg', dpi=62); print(len(REG), {k: round(v, 1) for k, v in HB.items()})

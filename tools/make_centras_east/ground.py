# 바닥: 상가 뒤 마당·학교 마당·산책로·계단·주차장 길을 겹치지 않게 나누고 남은 땅은 매끈하게 잇는다(나누고 잇는 부분은 텐즈힐 1단지 ground.py를 그대로 쓴다)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
exec(cut('ground.py', 'c_ = lambda', '# ── 높이 ──'))      # OUT, ho, L_, prof, add, stairs
exec(cut('ground.py', 'avg = lambda', 'N_, S_', CW)); N_, S_ = BLK['n'], BLK['s']; EL = lambda x, y, r, q=None, n=32: Polygon(D_(*[(x + r * cos(t), y + (q or r) * sin(t)) for t in np.linspace(0, 2 * pi, n + 1)[:-1]]))
# ── 높이 ── 상가 1층은 앞 보도, 그 뒤 마당은 한 층쯤 위. 동쪽(무학로)으로 갈수록 높아진다
FL = {k: avg([(EX, a), (EX, b)], -12) for k, (a, b) in EB.items()}
BASE0 = {'126': -36.4, '125': -36.4, '124': -36.0, '123': -35.2, '111': -34.0, '112': -32.6, '113': -32.6, '114': -32.2, '115': -30.8, '116': -29.8, '117': -30.6, '118': -31.0, '119': -31.2, '120': -31.3, '121': -30.6, '122': -31.6}
BASES = {'센트라스129': -28.35, '센트라스153타워': -32.9, '베스티안병원': -29.4}
WT = {k: BASE0[k] + h * S for k, h in (('126', 11.8), ('125', 8.4), ('124', 8.6), ('123', 8.5))}; HSCH, HCHU, HSAM = -37.5, -35.6, round(ho(596, 795) + .15, 2)
def around(k, m, w='base'): return foot(k, w).buffer(m, join_style=2)
# ── 건물이 앉는 자리 ──
EG = {k: BX(EX, EW, a, b) for k, (a, b) in EB.items()}; EG['H'] = EG['H'].union(Polygon(D_(*PROW))).buffer(0)
for k, g in EG.items(): add('pod', g, FL[k] - .1, 'conc')
for k in PL: add('base', foot(k, 'base').buffer(-.35).difference(unary_union(list(EG.values())).buffer(.2)), BASE0[k] - .3, 'conc')
SAMG = BX(*SAMS); SCHG = unary_union([BX(*q) for q in SCH.values()]); CYL = Polygon(D_((1237, 186), (1296, 184), *[(1310 + 73 * cos(t), 250 + 66 * sin(t)) for t in np.linspace(-pi / 2, pi / 2, 22)], (1296, 315), (1237, 314))); CHUG = unary_union([BX(*CHUR['tw']), CYL, BX(1163, 1242, 306, 334)])
add('base', SAMG.buffer(-.3), HSAM - .1, 'conc'); add('base', SCHG.buffer(-.3), HSCH - .1, 'conc'); add('base', CHUG.buffer(-.3), HCHU - .1, 'conc')
# 남쪽 상가 GLB 안의 주차장 경사로는 땅이 그 바닥을 따라 내려간다
_rp = HERE + '/ramps.json'; RMP = json.load(open(_rp)) if os.path.exists(_rp) else {}
if not RMP:
    from glbio import Glb
    for k in PS:
        G = Glb(f'{os.environ.get("CE_WORK", "/home/claude/work/e4")}/so/{k}.glb'); RMP[k] = [np.round(P[I].reshape(-1, 3), 2).tolist() for n, p, P, I, N, U in G.prims() if n.startswith('Ramp_Floor')][0]
    json.dump(RMP, open(_rp, 'w'), separators=(',', ':'))
NOBY = 1.4                                               # 153타워 GLB 가운데 CU·쉐보레 건물은 지대가 높아 1.4(raw) 들어 올린다(morph_s.py lift)
for k, v in RMP.items():
    v = np.array(v); c = PS[k]; q = v * S + (c[0], 0, c[1]); q[:, 1] += BASES[k] + (np.where(v[:, 0] > 9, NOBY, 0) if '153' in k else 0); g = unary_union([Polygon(t).buffer(.05) for t in q[:, [0, 2]].reshape(-1, 3, 2) if Polygon(t).area > .1]); u, i = np.unique(q[:, [0, 2]].round(2), axis=0, return_index=True); f1, f2 = LinearNDInterpolator(u, q[i, 1]), NearestNDInterpolator(u, q[i, 1])
    add('drive', g.intersection(S_), lambda x, z, f1=f1, f2=f2: (lambda a: np.where(np.isnan(a), f2(x, z), a) - .12)(f1(x, z)), 'ramp')
for k in PS:
    if '153' in k: g = foot(k, 'p').buffer(-.35); nob = BX(884, 1110, 880, 1020); add('base', g.difference(nob), BASES[k] - .3, 'conc'); add('base', g.intersection(nob), BASES[k] + NOBY - .3, 'conc')
    else: add('base', foot(k, 'p').buffer(-.35), BASES[k] - .3 - (3.4 if '베' in k else 0), 'conc')
# ── 주차장 길: 126동 북동쪽(마장로), 정문 안쪽, 남동쪽 ──
RN = L_((751, 10), (751, 40), (751, 80), (751, 128)); RG = L_((1440, 676), (1466, 700), (1494, 731), (1530, 771)); RE_ = L_((1811, 800), (1805, 752), (1792, 706), (1776, 640))
fRN = prof(RN, [(0, ho(751, 24)), (1, ho(751, 24) - .1), (2, -42.6), (3, -45.0)]); fRG = prof(RG, [(0, -31.6), (1, -32.6), (2, -34.8), (3, -37.8)]); fRE = prof(RE_, [(0, ho(1811, 798)), (1, ho(1811, 798) - .5), (2, -34.0), (3, -37.2)])
for L, f, w in ((RN, fRN, 5.4), (RG, fRG, 4.4), (RE_, fRE, 5.6)): add('drive', L.buffer(w, cap_style=2, join_style=1).intersection(N_), f, 'ramp')
# 정문 안길: 차가 드나드는 짧은 길 + 돌아 나오는 자리
RD = L_((1281, 850), (1284, 818), (1291, 790), (1304, 757), (1331, 725), (1371, 694), (1405, 676), (1428, 670)); fRD = prof(RD, [(0, ho(1281, 838)), (1, ho(1281, 838)), (3, -32.3), (5, -31.75), (7, -31.6)]); add('drive', RD.buffer(5.0, cap_style=2, join_style=1).intersection(N_), fRD, 'asphalt'); add('drive', EL(1430, 668, 21), -31.6, 'asphalt')
# ── 계단: 상가 토막 사이(왕십리로길 → 마당), 무학로 ──
STN = [((603, 218.7), (642, 218.7), 13.5, ho(603, 218.7), -36.45), ((603, 399.4), (640, 399.4), 6.6, ho(603, 399.4), -36.3), ((1974, 493), (1950, 493), 8.5, ho(1974, 493), -30.1)]
for a, b, w, h0, h1 in STN: abs(h1 - h0) > .3 and stairs(a, b, w, h0, h1, 'conc', .27)
hP = lambda *q: (lambda L: (L, prof(L, [(i, p[2]) for i, p in enumerate(q) if p[2] is not None])))(L_(*[p[:2] for p in q]))
ht = lambda x, y: ho(x, y)
# ── 산책로: (마디 x, y, 높이), 폭 ── 스카이뷰의 길 그대로
PATHS = [
 (hP((590, 585, ht(588, 585)), (625, 584, -35.95), (690, 578, -35.8), (759, 575, -35.6), (829, 575, -35.1), (937, 575, -34.5), (1000, 584, -33.9), (1077, 575, -33.4), (1141, 559, -33.0), (1184, 548, -32.9), (1206, 538, -32.8)), 7),
 (hP((753, 180, -36.5), (753, 330, -36.3), (753, 480, -35.9), (759, 575, -35.6), (763, 640, -35.2), (763, 740, -34.6), (759, 832, ht(759, 838))), 6),
 (hP((990, 586, -34.0), (990, 670, -33.8), (992, 760, -33.7), (990, 846, ht(990, 846))), 6),
 (hP((988, 690, -33.8), (930, 670, -33.9), (878, 680, -34.0), (864, 710, -34.0), (884, 750, -34.0), (940, 754, -33.9), (990, 732, -33.7)), 5.6),
 (hP((1196, 690, -32.6), (1130, 674, -32.6), (1078, 688, -32.6), (1070, 722, -32.6), (1100, 750, -32.6), (1160, 752, -32.6), (1196, 728, -32.5)), 6),
 (hP((1206, 538, -32.8), (1217, 600, -32.7), (1214, 650, -32.6), (1196, 690, -32.6), (1202, 726, -32.4), (1246, 778, -32.3), (1262, 806, ht(1262, 832))), 4.6),
 (hP((1206, 538, -32.8), (1192, 500, -33.0), (1176, 440, -33.6), (1215, 430, -33.8), (1290, 425, -33.6), (1345, 392, -33.2), (1396, 335, -32.8), (1440, 285, -32.5), (1478, 244, -32.2)), 5.4),
 (hP((1290, 425, -33.6), (1262, 480, -33.2), (1206, 538, -32.8)), 4.4),
 (hP((1345, 392, -33.2), (1383, 424, -32.8), (1414, 464, -32.5), (1446, 462, -32.3), (1500, 482, -32.0), (1560, 522, -31.6), (1598, 556, -31.3), (1624, 578, -31.2)), 5.6),
 (hP((1414, 464, -32.5), (1408, 500, -32.5), (1378, 536, -32.4), (1334, 580, -32.2), (1310, 640, -32.0), (1312, 696, -32.0), (1331, 725, -31.8)), 6),
 (hP((1428, 668, -31.6), (1500, 645, -31.5), (1560, 627, -31.4), (1614, 588, -31.2)), 5.4),
 (hP((1510, 398, -32.0), (1560, 375, -31.8), (1630, 384, -31.2), (1690, 397, -30.9), (1760, 425, -30.4), (1800, 458, -30.2), (1812, 500, -30.2), (1786, 534, -30.4), (1732, 548, -30.8)), 6),
 (hP((1812, 496, -30.2), (1880, 496, -30.1), (1952, 493, -30.1)), 5),
 (hP((1478, 862, ht(1478, 866)), (1512, 806, -31.4), (1540, 778, -31.2), (1593, 733, -31.2), (1608, 716, -31.2), (1646, 754, -31.1), (1700, 764, -31.0), (1776, 760, -31.2)), 6),
 (hP((1836, 748, -31.3), (1862, 742, -31.0), (1900, 728, -30.9), (1950, 738, -31.2), (1978, 744, ht(1980, 744))), 5),
 (hP((690, 212, -36.45), (704, 270, -36.4), (700, 345, -36.3)), 5), (hP((746, 445, -36.0), (700, 440, -36.1), (662, 445, -36.1), (655, 400, -36.3), (640, 399.4, -36.3)), 4)]
GC = EL(1667, 476, 71, n=48); PLAY = {'g': (EL(1667, 476, 54, n=40), 'clay', -30.95), 'kid': (EL(1217, 390, 60, 31), 'rubber', -34.0), 'k124': (BX(690, 742, 362, 426), 'rubberb', -36.1), 'k111': (G_((894, 700), (906, 692), (950, 694), (955, 728), (900, 732)), 'rubberb', -33.95), 'k113': (EL(1359, 616, 24, 18), 'rubber', -32.0), 'ks': (BX(723, 744, 768, 822), 'rubberb', -34.6), 'ke': (BX(1812, 1862, 515, 556), 'rubber', -30.2), 'sand': (BX(872, 1115, 386, 534), 'clay', HSCH), 'fut': (BX(782, 870.5, 386, 530), 'court', HSCH), 'gym': (BX(1905, 1956, 706, 722).union(BX(1905, 1940, 690, 710)), 'clay', -30.9)}
for k, (g, m, h) in PLAY.items(): add('play', g.intersection(N_), h, m)
CARD = L_((1788, 548), (1806, 572)).buffer(8, cap_style=2); add('play', CARD, -30.5, 'asphalt')
for (L, f), w in PATHS: add('path', L.buffer(w / 2 * 1.25, cap_style=1, join_style=1).intersection(N_).difference(unary_union([RN.buffer(6), RG.buffer(5), RE_.buffer(6)])), f, 'paver')
add('walk', GC, -31.05, 'paver')
# ── 마당 ──
WY = BX(EW, 758, 127, 246); add('walk', WY.intersection(unary_union([BX(670, 746, 127, 214), EL(700, 185, 40, 36)])).difference(EL(724, 184, 21, 16)), -36.45, 'paver'); add('walk', BX(EW, 668, 200, 240), -36.45, 'paver'); add('walk', BX(686, 746, 344, 440), -36.15, 'brick')
add('walk', G_((1513, 375), (1548, 344), (1580, 352), (1560, 398), (1524, 408)), -31.95, 'paver'); add('walk', G_((1446, 206), (1540, 224), (1566, 262), (1540, 264), (1470, 250), (1448, 232)), -32.2, 'paver'); add('front', G_((1436, 150), (1542, 172), (1542, 226), (1444, 208)).intersection(N_), OUT, 'paver'); add('walk', G_((1384, 578), (1410, 570), (1420, 596), (1394, 606)), -32.1, 'paver'); add('lawn', G_((1403, 528), (1420, 512), (1500, 596), (1470, 624)), -32.15, 'grass')
add('walk', G_((1190, 700), (1218, 690), (1262, 760), (1262, 812), (1226, 800)), -32.35, 'paver'); add('walk', BX(1636, 1668, 748, 772), -31.1, 'paver'); add('walk', BX(1826, 1866, 740, 786), -31.3, 'paver')
# ── 도선고 ── 북쪽 주차장, 앞마당, 현관 앞 / 꽃재교회 앞마당(마장로 쪽 버스 자리)
SCY = Polygon(D_((779, 40), (1118, 100), (1136, 118), (1136, 347), (1124, 380), (1122, 537), (779, 537))).intersection(N_); CHY = Polygon(D_((1136, 110), (1400, 160), (1400, 350), (1136, 345))).intersection(N_)
def yard(G, h): return lambda x, z: (lambda o, d: h + (o - h) * sm(1 - (d - 5) / 16))(OUT(x, z), shapely.distance(LineString(D_((560, -11), (1980, 275))), shapely.points(x, z)))
fSC, fCH = yard(SCY, HSCH), yard(CHY, HCHU)
for g in (G_((786, 40), (868, 57), (868, 68), (782, 68)), G_((952, 86), (1098, 116), (1098, 126), (952, 100)), G_((1092, 130), (1100, 130), (1100, 330), (1092, 330)), BX(1030, 1060, 225, 262)): add('bed', g.intersection(SCY), lambda x, z: fSC(x, z) + .4, 'grass')
add('play', BX(1019, 1086, 206, 264).difference(EL(1050, 240, 24)), HSCH, 'brick'); add('front', SCY.intersection(BX(783, 902, 60, 160)), fSC, 'asphalt'); add('front', SCY.difference(BX(779, 784, 60, 540)).difference(BX(1116, 1140, 330, 540)), fSC, 'paver')
for g in (BX(1136, 1146, 130, 345), G_((1330, 160), (1392, 172), (1392, 300), (1378, 220))): add('bed', g.intersection(CHY), lambda x, z: fCH(x, z) + .3, 'grass')
add('front', CHY.intersection(unary_union([CHUG.buffer(3.5), BX(1146, 1330, 100, 200)])), fCH, 'paver')
# ── 둘레 보도: 왕십리로길 상가 앞(나무·긴 화단), 삼성교회 앞, 정문·주차장 앞 ──
GB = [BX(579, 588, a, b) for a, b in ((70, 128), (140, 196), (246, 300), (312, 384), (414, 470), (480, 540), (626, 676), (688, 734))]
for g in GB: add('bed', g.intersection(N_), lambda x, z: OUT(x, z) + .3, 'grass')
add('front', BX(560, 602, -20, 860).intersection(N_), OUT, 'paver'); add('front', unary_union([BX(560, 660, -20, 62), BX(720, 782, 0, 60)]).intersection(N_).difference(RN.buffer(5.4)), OUT, 'paver')
add('front', unary_union([BX(560, 716, 815, 880), SAMG.buffer(2.4)]).intersection(N_), lambda x, z: np.minimum(OUT(x, z), HSAM + 2), 'paver'); add('front', unary_union([G_((1226, 800), (1346, 838), (1346, 910), (1226, 880)), BX(1784, 1850, 776, 830)]).intersection(N_), OUT, 'paver')
# ── 동 둘레 ──
for k in PL: add('walk', around(k, 2.4).intersection(N_), BASE0[k], 'paver')
# ── 비탈: 126동 북쪽(화단), 주차장 길 옆 ──
add('bed', RN.buffer(9.5, cap_style=2).intersection(N_), lambda x, z: np.minimum(OUT(x, z) + 1.3, -36.6), 'grass'); add('bank', BX(655, 735, 0, 62).intersection(N_), lambda x, z: np.minimum(OUT(x, z) + .5 + 2.6 * sm((z - D(690, 22)[1]) / 16), -36.5), 'grass')
add('bed', unary_union([RG.buffer(8, cap_style=2), RE_.buffer(10, cap_style=1)]).intersection(N_).difference(BX(1700, 1900, 780, 860)), lambda x, z: np.where(x < 660, -31.1, -31.2), 'grass')
for k, (a, b) in EB.items(): add('bed', BX(EW, 668, a, b).intersection(N_), BASE0[WK[k]] - .05, 'paver')
# 무학로·마장로 쪽은 자연석을 낮게 쌓고 그 위는 심은 비탈
_be = Polygon(D_((1955, 200), (2000, 200), (2000, 790), (1955, 790))).intersection(N_); add('bank', _be, lambda x, z: OUT(x, z) + .9, 'grass'); _bn = L_((1545, 187), (1990, 277)).buffer(9).intersection(N_); add('bank', _bn, lambda x, z: OUT(x, z) + .8, 'grass')
_bs = L_((1040, 846), (1215, 846)).buffer(7).intersection(N_); add('bank', _bs, lambda x, z: OUT(x, z) + .7, 'grass')
# ── 남쪽 상가 블록: 길가 보도는 길 높이, 건물 둘레는 1층 높이, 사이는 매끈하게 ──
for g in (G_((1392, 958), (1422, 966), (1440, 1010), (1424, 1040), (1398, 1030)), G_((1560, 955), (1600, 930), (1640, 922), (1690, 938), (1640, 944), (1600, 946)), G_((1716, 905), (1752, 888), (1742, 925), (1720, 932))): add('bed', g.intersection(S_).difference(unary_union([foot(k, 'base').buffer(1.5) for k in PS])), lambda x, z: OUT(x, z) + .5, 'grass')
add('front', unary_union([S_.difference(S_.buffer(-5.5)), foot('베스티안병원').buffer(2.6).intersection(S_), foot('센트라스153타워').buffer(2).intersection(S_)]), OUT, 'paver'); add('walk', foot('센트라스129').buffer(2.6).intersection(S_), BASES['센트라스129'], 'paver')
exec(cut('ground.py', 'used = None; REG = []', "if __name__ == '__main__':").replace("REG.append(('free', g, lap, 'grass'))", "REG.append(('free', g, lap, 'grass' if N_.contains(g.representative_point()) else 'paver'))"))
if __name__ == '__main__':
    print('상가 바닥', FL, 'WT', WT, '삼성', HSAM); f, a = None, None
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f, a = plt.subplots(figsize=(24, 21)); Dd = np.where(inside, H, EH); a.imshow(Dd, extent=[GX, GX + inside.shape[1] * ST, GZ + inside.shape[0] * ST, GZ], cmap='terrain', vmin=-46, vmax=-24); a.contour(gx_, gz_, Dd, levels=np.arange(-46, -24, 1), colors='k', linewidths=.3)
    for n, g, fn, m in REG:
        a.plot(*g.exterior.xy, lw=.6, color=dict(drive='m', free='c', stair='r', path='w').get(n, 'y'))
        if g.area > 40 and n not in ('stair',): p = g.representative_point(); a.text(p.x, p.y, f'{n[:4]}{float(np.ravel(fn(np.array([p.x]), np.array([p.y])))[0]):.1f}', fontsize=7)
    for k in FT:
        for g in geoms(foot(k)): a.plot(*g.exterior.xy, 'b-', lw=1)
    for g in geoms(SITE):
        for p in list(g.exterior.coords)[::2]: a.text(p[0], p[1], f'{float(outer(*p)[0]) + .45:.1f}', fontsize=7, color='r')
    a.set_xlim(215, 815); a.set_ylim(-1700, -2260); plt.tight_layout(); plt.savefig('/home/claude/work/grd4.jpg', dpi=82); print(len(REG))

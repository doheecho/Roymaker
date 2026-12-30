# 바닥: 단·길·계단·비탈을 겹치지 않게 나누고 남은 땅은 매끈하게 잇는다(뒤쪽 계산은 make_sdhd/ground.py와 같은 것을 쓴다)
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f if callable(f) else c_(f), m))
PG = lambda *q: Polygon(q).buffer(0)
def stairs(a, b, w, h0, h1, m='gran', rise=.27, n='stair'):   # a(아래) → b(위), raw
    a, b = np.array(a, float), np.array(b, float); k = max(2, ceil(abs(h1 - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1 - h0) * (i + 1) / k, m)
def ramp(a, b, w, h0, h1, m, n='path'):
    L = LineString([a, b]); add(n, L.buffer(w / 2, cap_style=2), lambda x, z: h0 + (h1 - h0) * shapely.line_locate_point(L, shapely.points(x, z)) / L.length, m)
NE_ = R_G.buf().union(R_A.buf())
def dG(x, z): return np.maximum(0, R_G.edge(shapely.points(np.atleast_1d(x), np.atleast_1d(z))))      # 금호로 보도 끝에서 떨어진 거리
def oG(x, z): return R_G.h(x, z) + .45
# ── 신금호공원 ── 보도 → 자연석 화단 → 잔디 비탈 → 평평한 위쪽(파크힐스 옹벽 아래)
PARK = B_W.intersection(PG((-300, 120), (-125.5, 120), (-125.5, 260), (-300, 260))); XPK = -128.5
def fP(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); d = dG(x, z); o = oG(x, z); t = np.interp(x, [-262, -235, -190, -168, -146, -129], [-5.4, -5.0, -4.9, -5.9, -7.9, -9.5]); r = np.interp(x, [-258, -240, -170, -128], [.3, 1.2, 1.9, 2.4]) * np.clip((d - .9) / 1.2, 0, 1); return o + r + np.maximum(0, t - o - r) * sm((d - 2) / 24)
pk = lambda *q: [PK(*p) for p in q]; pl = lambda q, w: LineString(pk(*q)).buffer(w / 2, join_style=1)
_s0 = PK(-186, 219); _s0 = R_G.line.interpolate(R_G.line.project(Point(_s0))); _s0 = np.array((_s0.x, _s0.y)); _un = np.array((.03, -1.)); SA = _s0 + _un * (HF + .4); SB = SA + _un * 11; hA, hB = h1(oG, SA), h1(fP, (SB + _un * 1.5))
add('planter', LineString([SA + (-6.1, -.8), SB + (-6.1, 0)]).buffer(3.1, cap_style=2), hA + 2.6, 'grass'); add('planter', LineString([SA + (6.1, -.8), SB + (6.1, 0)]).buffer(3.1, cap_style=2), hA + 2.6, 'grass')
stairs(SA, SB, 5.6, hA, hB)
_e = PK(-186, 197); PTOP = PG(SB + (-3, .2), SB + (3, .2), (SB[0] + 3, _e[1]), (SB[0] - 3, _e[1])); add('path', PTOP, fP, 'paver')
W0, W1_ = np.array(PK(-271, 197)), np.array(PK(-258, 181)); _wo = R_G.line.interpolate(R_G.line.project(Point(W0))); _wv = (W1_ - W0) / np.hypot(*(W1_ - W0)); _pw = np.array((_wo.x, _wo.y)); 
while float(R_G.edge(shapely.points(*_pw))) < .5: _pw = _pw + _wv * .4
WA, WB = _pw, _pw + _wv * 15; _wn = np.array((-_wv[1], _wv[0])); hWA, hWB = h1(oG, WA), h1(fP, (WB + _wv * 2)); _k = 1 if _wn[0] > 0 else -1
stairs(WA + _wn * 2.9 * _k, WB + _wn * 2.9 * _k, 4.4, hWA, hWB); ramp(WA - _wn * 2.2 * _k, WB - _wn * 2.2 * _k, 4.2, hWA, hWB, 'conc'); add('wall', LineString([WA + _wn * .35 * _k, WB + _wn * .35 * _k]).buffer(.32, cap_style=2), lambda x, z: np.maximum(hWA + 1.2, fP(x, z) + .5), 'gran')
TEAL = PG(*pk((-219, 154.5), (-190.5, 153.5), (-190.5, 166), (-192, 186), (-206, 184), (-213, 175), (-214, 168), (-219, 163))); YT = h1(fP, PK(-203, 170)); add('play', TEAL, YT, 'rubber')
RING = PG(*pk((-181, 173.5), (-151, 173.5), (-151, 203.5), (-181, 203.5))); YR = h1(fP, PK(-166, 188)); RIN = PG(*pk((-175.5, 178), (-151.5, 178), (-151.5, 197.5), (-175.5, 197.5)))
DECKW = PG(*pk((-173.5, 200), (-153, 200), (-153, 206), (-173.5, 206))); add('deck', DECKW, YR + .35, 'wood'); add('lawn', PG(*pk((-171, 179), (-149, 179), (-149, 195), (-171, 195))), YR + .02, 'paver'); add('lawn', RIN, YR + .05, 'grass'); add('play', RING, YR, 'rubber')
BED = Point(PK(-246, 173)).buffer(5.8); add('bed', BED, lambda x, z: fP(x, z) + .7, 'grass'); PLZ = PG(*pk((-262, 177), (-252, 163), (-243, 160), (-236, 163), (-237, 172), (-240, 184), (-252, 186), (-258, 183))); add('path', PLZ, fP, 'paver'); add('path', LineString([WB, PK(-254, 180)]).buffer(4.6), fP, 'paver')
add('path', PG(*pk((-236.5, 150.5), (-220, 150.5), (-220, 159.5), (-236.5, 159.5))), fP, 'paver')
for q, w in (([(-262, 150), (-250, 152), (-241, 158), (-236, 164)], 3.6), ([(-240, 160), (-228, 163), (-219, 172), (-210, 182)], 4), ([(-184, 199), (-183.5, 185), (-184, 165), (-187, 160)], 5), ([(-190, 163), (-184, 165)], 5), ([(-186, 201), (-195, 201), (-202, 197), (-208, 193)], 4.4), ([(-242, 184), (-226, 192), (-212, 199), (-200, 202), (-188, 202)], 2.2), ([(-184, 170), (-166, 171), (-150, 170)], 2.4)): add('path', pl(q, w), fP, 'paver')
add('park', PARK, fP, 'grass')
# ── 금호고 ──
GY = Polygon(GYM); GY = GY.difference(Point(GYM[2]).buffer(9).difference(Point(GYM[2][0] - 9, GYM[2][1] - 9).buffer(9))) if 0 else GY
MAIN = unary_union([Polygon(_sw), Polygon(_nw + [(_nw[0][0] + _nw[2][0] - _nw[1][0], _nw[0][1] + _nw[2][1] - _nw[1][1])]), Polygon([_lk[0], _lk[1], (_lk[1][0] + _lk[2][0] - _lk[0][0], _lk[1][1] + _lk[2][1] - _lk[0][1]), _lk[2]])]).buffer(.05)
_wl = [np.array(p) for p in WALL_]; _wu = (_wl[1] - _wl[0]) / np.hypot(*(_wl[1] - _wl[0])); _wn2 = np.array((_wu[1], -_wu[0])); _gs = lambda u: _wl[0] + (_wl[1] - _wl[0]) * ((u + 20) / 42.9)      # 담 위 자리(원본 GLB의 x)
GAR = Polygon([_gs(11.7) - _wn2 * .3, _gs(19.2) - _wn2 * .3, _gs(19.2) + _wn2 * 8.4, _gs(11.7) + _wn2 * 8.4]); YG_ = YF - 5.65 * _sdk; GAPR = Polygon([_gs(10.9) - _wn2 * 12, _gs(19.8) - _wn2 * 12, _gs(19.8) - _wn2 * .3, _gs(10.9) - _wn2 * .3])
add('garage', GAR, YG_, 'asphalt'); add('drive', GAPR, lambda x, z: np.minimum(OUT(x, z), YG_ + .05 + 0 * x) * 0 + OUT(x, z) + (YG_ - OUT(x, z)) * sm(1 - shapely.distance(LineString([_gs(10.9), _gs(19.8)]), shapely.points(x, z)) / 4.5), 'paver')
SAND = Polygon(sc((-90, 246), (-77, 211), (-13, 241), (-27, 271)))
UP = Polygon([_wl[0] + _wn2 * .5, _wl[1] + _wn2 * .5, (-8.8, 280.6), (-5.2, 282.3), (-3.4, 280.4), (-3.2, 276), (-2, 232), (1.8, 209), (1.4, 197.5), (4, 190), (6, 160), (6, 132.5), (-61, 129.6), _nw[0], tuple(_lk[2]), _sw[0], sc((-84, 200))[0], sc((-82, 211))[0], sc((-92, 243))[0]]).buffer(0)
add('bld', MAIN.buffer(-.5).difference(PG((-95, 130), (-60, 130), (-78, 195), (-95, 195)).buffer(0) if 0 else Point(0, 0).buffer(.01)), YF - .1, 'conc'); add('sand', SAND.intersection(UP), YF - .03, 'sand'); add('yardU', UP, YF, 'paver')
GATE = [np.array(p) for p in _ga]; _gl2 = LineString([GATE[0], GATE[1]])
def fY(x, z):                                           # 체육관 앞 마당: 정문(금호로 높이)에서 안쪽으로 완만히 올라 공원 땅과 같은 높이가 된다
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); d = shapely.distance(LineString([GATE[0] - (GATE[1] - GATE[0]) * .6, GATE[1] + (GATE[1] - GATE[0]) * .6]), shapely.points(x, z)); return YGT + (YW - YGT) * np.clip((d - 2.5) / 24, 0, 1)
WYP = PG(tuple(GATE[0] + (0, -1)), tuple(GATE[1] + (0, -1.2)), (-100, 226), (-94, 209), (-86, 197), tuple(_sw[0]), tuple(_lk[2]), _nw[0], (-61.5, 129), (-123, 126.5), (-123, 138), (-126.4, 139), (-126.4, 205), (-128, 226))
RMP = LineString([(-98, 201.5), (-79, 210)]); reg.insert(next(i for i, r in enumerate(reg) if r[0] == 'yardU'), ('ramp', RMP.buffer(3.4, cap_style=2).difference(MAIN.buffer(.3)), lambda x, z: YW + (YF - YW) * np.clip(shapely.line_locate_point(RMP, shapely.points(x, z)) / RMP.length, 0, 1), 'paver'))
add('bld', GY.buffer(-.4), YW - .1, 'conc'); add('front', _gl2.buffer(9, cap_style=2).intersection(PG(tuple(GATE[0] + (4, -1)), tuple(GATE[1] + (-1, -1.2)), tuple(GATE[1] + (-6, 14)), tuple(GATE[0] + (0, 14)))), lambda x, z: OUT(x, z) + (YGT - OUT(x, z)) * sm(1 - shapely.distance(_gl2, shapely.points(x, z)) / 5), 'paver'); add('yardY', WYP, fY, 'paver')
add('slope', PG((-131.5, 135), (-126.4, 135), (-126.4, 226), (-129, 236), (-134, 236)), fP, 'grass'); add('front', LineString(WALL_).buffer(12).intersection(PG((-104, 235), (4, 265), (4, 300), (-104, 262))), lambda x, z: OUT(x, z) + .15 * np.clip(dG(x, z) - .8, 0, 2), 'grass')
# ── 난계로 옆(119안전센터·상가·교회) ──
BE = B_E
XS = PG((7, 66), (45, 66), (46, 120), (60, 190), (82, 235), (90, 250), (70, 253), (51, 252), (30, 232), (6, 200), (7, 131)); FT = {k: v for k, v in dict(f119=Polygon([(8.8, 73.6), (30.8, 73.6), (30.8, 104), (8.8, 104)]), m172=Polygon([(8.2, 109.4), (29.4, 109.4), (29.4, 126.8), (13.6, 126.8), (13.6, 121.4), (8.2, 121.4)])).items()}
add('bld', FT['f119'].buffer(-.5), F119 - .08, 'conc'); add('bld', FT['m172'].buffer(-.5), F172 - .08, 'conc')
CHM = Polygon([tuple(np.array(_main['m']) @ (*p, 1)) for p in ((-8.3, -.8), (5.7, -7.3), (11.6, 5.4), (-2.4, 11.9))]); CHH = Polygon([tuple(np.array(_hall['m']) @ (*p, 1)) for p in ((-20.5, -15.7), (-13.5, -22.7), (1, -8.7), (-6.3, -1.5))]); CHA = Polygon([tuple(np.array(_anx['m']) @ (*p, 1)) for p in ((-12.6, -20.8), (-2.8, -25.4), (3.9, -11.1), (-.7, -8.9))]); CHU = unary_union([CHM, CHH, CHA]); add('bld', CHU.buffer(-.6), YCH - .1, 'conc')
SHP = unary_union([Polygon(q) for q in (((8.8, 137.2), (20.8, 137.2), (20.8, 155), (8.8, 155)), ((9, 159.5), (21.4, 158), (25.4, 178), (13, 179.5)), ((22.2, 132), (38.4, 132), (38.4, 160.4), (22.2, 160.4)), ((26, 163), (39, 160.6), (44, 180.6), (31, 183)))])
APR = PG((31.2, 73), (45, 73), (45, 104.5), (31.2, 104.5)); add('apron', APR, lambda x, z: F119 + (NKH(x, z) - F119) * np.clip((np.asarray(x) - 31.2) / 6, 0, 1), 'asphalt'); add('apron', PG((6, 66), (46, 66), (46, 73.2), (6, 73.2)), lambda x, z: NKH(x, z), 'asphalt'); add('apron', PG((29.4, 106), (45, 106), (45, 128), (29.4, 128)), lambda x, z: F172 + (NKH(x, z) - F172) * np.clip((np.asarray(x) - 29.4) / 6, 0, 1), 'paver')
def fPl(x, z):                                          # 교회 앞마당: 난계로 보도에서 교회 입구(YCH) 쪽으로 이어진다
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = NKH(x, z); d = shapely.distance(CHU, P); return n
add('plaza', PG((38.3, 128), (46, 128), (60, 180), (84, 238), (72, 243), (67.5, 238), tuple(CHM.exterior.coords[1]), (60, 214), (45, 183), (44, 180.6), (39, 160.6), (38.3, 160)).difference(CHU.buffer(-.3)), fPl, 'check')
add('alley', XS.difference(PG((52, 236), (70, 236), (92, 252), (70, 256), (50, 256), (36, 234)).buffer(0)), lambda x, z: np.where(shapely.distance(FT['f119'], shapely.points(x, z)) < 3, F119, NKH(x, z)), 'conc')
# ── 117동: 데크(GLB) 밑 땅, 주차장 입구, 둘레 자연석 비탈 ──
DK = Polygon(DECK); TUN = Polygon([_pw_ for _pw_ in (tuple(map(float, q)) for q in (np.array(DECK[0]) + (np.array(DECK[6]) - np.array(DECK[0])) * t + np.array((o, 0)) for t, o in ((.535, -1.2), (.795, -1.2), (.795, 13), (.535, 13))))]); add('tunnel', TUN, YTN - .03, 'asphalt')
_ta = LineString([np.array(DECK[0]) + (np.array(DECK[6]) - np.array(DECK[0])) * t for t in (.5, .83)]); add('drive', _ta.buffer(9, cap_style=2).difference(DK).intersection(B_E), lambda x, z: OUT(x, z) + (YTN - OUT(x, z)) * sm(1 - shapely.distance(_ta, shapely.points(x, z)) / 5), 'asphalt')
add('deck117', DK.buffer(-1.6), YD - .12, 'conc'); _dkN = PG((6, 236), (40, 236), (90, 246), (90, 262), (76, 250), (12, 248)).difference(DK)
def fR(x, z):                                           # 데크 둘레 비탈: 길 높이에서 데크 쪽으로 조금씩 오른다
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); o = outer(x, z) + .45; q = shapely.distance(NKL, P) - 22.5; o = np.where(q < 14, o + (NKH(x, z) - o) * sm(1 - (q - 2) / 12), o); d = np.minimum(np.minimum(np.maximum(0, R_G.edge(P)), np.maximum(0, q)), np.maximum(0, R_A.edge(P))); return np.minimum(YD - .8, o + np.minimum(4.6, np.maximum(0, d - .8) * .62))
add('rock', B_E.intersection(PG((0, 240), (12, 240), (12, 234), (36, 236), (50, 252), (68, 250), (95, 240), (140, 390), (60, 345), (-12, 300))), fR, 'grass')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))

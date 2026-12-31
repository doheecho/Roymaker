# 바닥: 단·길·계단을 겹치지 않게 나누고(먼저 넣은 것이 우선) 남은 땅은 매끈하게 잇는다. 뒤쪽 계산은 make_sdhd/ground.py와 같은 것을 쓴다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import LinearNDInterpolator
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
hp = lambda f, x, y: h1(f, D(x, y))
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f if callable(f) else c_(f), m))
def stairs(a, b, w, h0, h1_, m='gran', rise=.27, n='stair'):    # a(아래, px) → b(위)
    a, b = np.array(D(*a)), np.array(D(*b)); k = max(2, ceil(abs(h1_ - h0) / rise)); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])) * w / 2
    for i in range(k): p, q = a + (b - a) * i / k, a + (b - a) * (i + 1) / k; add(n, Polygon([p - v, q - v, q + v, p + v]).buffer(.02), h0 + (h1_ - h0) * (i + 1) / k, m)
def ramp(pts, w, H, m, n='path'):                       # 꺾인 선을 따라가는 비탈길. H = 마디 높이
    L = L_(*pts); d = [L.project(Point(p)) for p in L.coords]; f = PchipInterpolator(d, H); add(n, L.buffer(w / 2, cap_style=2, join_style=1), lambda x, z: f(shapely.line_locate_point(L, shapely.points(x, z))), m)
F_ = lambda k, m=0: Polygon(D_(*RC[k])).buffer(m, join_style=2)
eo = lambda x, y: hp(OUT, x, y)                         # 그 자리의 길(보도) 높이
def toroad(line, h, d=5):                               # 길가에서 h로 d만큼 이어지는 바닥
    return lambda x, z: OUT(x, z) + (h - OUT(x, z)) * sm(shapely.distance(line, shapely.points(x, z)) / d)
YYD, YMC, YP1, YP2, YS1, YS2, YPG = -25.4, -27.5, -28.9, -22.3, -22.0, -21.0, -28.6     # 주민센터 마당·현관, 주차장 입구 P-1·P-2, 상가 데크 서·동, 공원 놀이터
# ── 계단·입구 ──
hS0, hS1 = eo(735, 156), eo(672, 252); SA, SB = (729, 172), (676, 256); stairs(SA, SB, 9.6, hS0, hS1); add('path', L_((736, 160), SA).buffer(5.4, cap_style=2), hS0, 'gran'); add('path', L_(SB, (668, 268)).buffer(5.4, cap_style=2), OUT, 'gran')
hT0 = eo(1066, 302); TA, TB = (1056, 318), (1015, 361); stairs(TA, TB, 4.6, hT0, YPL); add('path', L_(TA, (1070, 303)).buffer(2.6, cap_style=2), OUT, 'paver')
P1 = G_((853, 152), (894, 160), (893, 216), (855, 216)); _p1 = L_((850, 155), (898, 163)); add('drive', P1, toroad(_p1, YP1, 9), 'asphalt'); add('garage', G_((857, 216), (891, 216), (891, 236), (857, 236)), YP1, 'asphalt')
# P-2: 문 앞 비탈은 길에서 반듯하게 들어온다. 문 선은 108동 끝과 109동 사이
P2a, P2b = np.array((1180, 513)), np.array((1204, 536)); _pv = np.array((P2b - P2a)[::-1] * (1, -1)) / np.hypot(*(P2b - P2a)); P2 = G_(P2a, P2b, P2b + _pv * 70, P2a + _pv * 70); _p2 = G_((1215, 408), (1300, 500), (1310, 480), (1230, 395)); add('drive', P2, lambda x, z: YP2 + (OUT(x, z) - YP2) * sm((shapely.distance(LineString(D_(P2a, P2b)), shapely.points(x, z)) - 14) / 10), 'asphalt'); add('garage', G_(P2a, P2b, P2b - _pv * 22, P2a - _pv * 22), YP2, 'asphalt')
STA, STB = (1186, 490), (1182, 458); stairs(STA, STB, 3.6, -22.05, YPL); add('path', G_((1165, 447), (1187, 447), (1187, 459), (1165, 459)), YPL, 'gran')
_su, _sv = np.array((108, 101)) / np.hypot(108, 101), np.array((101, -108)) / np.hypot(108, 101); SP = lambda s, o: tuple(np.array((1082, 333)) + _su * s + _sv * o); SL = float(np.hypot(108, 101)); DP = 8 / KP      # 상가 앞선 좌표: s 서→동(px), o 길 쪽
add('mall', G_(SP(0, 0), SP(SL / 2, 0), SP(SL / 2, -DP), SP(0, -DP)), YS1, 'conc'); add('mall', G_(SP(SL / 2, 0), SP(SL, 0), SP(SL, -DP), SP(SL / 2, -DP)), YS2, 'conc')
for s0, h in ((SL * .27, YS1), (SL * .73, YS2)):         # 데크로 오르는 계단 두 곳
    p = SP(s0, 11); stairs(SP(s0, 15.5), p, 5.2, eo(*SP(s0, 18)), h)
add('deck', G_(SP(-4, 11), SP(SL / 2, 11), SP(SL / 2, 0), SP(-4, 0)), YS1, 'gran'); add('deck', G_(SP(SL / 2, 11), SP(SL + 3, 11), SP(SL + 3, 0), SP(SL / 2, 0)), YS2, 'gran')
stairs(SP(SL + 13, 5.5), SP(SL + 3, 5.5), 4.2, eo(*SP(SL + 16, 8)), YS2)
add('front', G_(SP(-22, 10), SP(SL + 4, 10), SP(SL + 4, 40), SP(-22, 40)), OUT, 'rbrickp2')
C2C = (1200, 474); add('gate', G_((1176, 432), (1200, 405), (1262, 470), (1250, 520), (1226, 545), (1200, 540), (1160, 500)), lambda x, z: OUT(x, z), 'rbrickp2')
# 지하주차장(안마당): 36길에서 서쪽으로 내려간다
_pk0 = np.array(D(1030, 790)); YPD = YCT - 5.6; add('garage', G_((922, 780), (1010, 780), (1010, 800), (922, 800)), lambda x, z: YPD + (YCT - .3 - YPD) * sm((np.asarray(x) - D(938, 0)[0]) / (D(1008, 0)[0] - D(938, 0)[0])), 'asphalt'); add('drive', G_((1010, 777), (1050, 777), (1050, 803), (1010, 803)), lambda x, z: YCT - .3 + (OUT(x, z) - YCT + .3) * sm((np.asarray(x) - D(1009, 0)[0]) / 4), 'asphalt')
# ── 주민센터 ──
CYL, CR = (913, 177), 21; MCM = G_((931, 160), (984, 212), (958, 240), (905, 198)); MCF = MCM.union(Point(D(*CYL)).buffer(CR * KP)); add('bld', MCF.buffer(-.4), YMC - .1, 'conc')
YRD = G_((958, 242), (972, 230), (988, 216), (1010, 206), (1062, 262), (1036, 296), (1020, 296), (1006, 316), (974, 286)); _ye = L_((995, 200), (1070, 278)); add('yard', YRD, toroad(_ye, YYD, 8), 'paver')
add('front', G_((880, 140), (912, 130), (1000, 206), (988, 216), (972, 230), (958, 242), (896, 205), (888, 180)), lambda x, z: np.minimum(OUT(x, z), YMC + 1.6), 'paver')
# ── 동 바닥 ──
add('bld', F_('106', -.5), YYD, 'conc')
for k in RC: add('bld', F_(k, -.5), BASE[k] - .12, 'conc')
# ── 교회·텃밭·공원 ──
CHP = [(592, 118), (645, 150), (605, 213), (565, 205)]; CHF = G_(*CHP); YC1, YC2 = -27.5, eo(588, 220); add('bld', CHF.buffer(-.4), YC1 - .1, 'conc'); add('front', G_((560, 100), (598, 96), (668, 135), (650, 160), (640, 150), (592, 112), (566, 200), (555, 190)), lambda x, z: np.minimum(OUT(x, z), YC1), 'conc'); add('bridge', G_((560, 203), (610, 211), (612, 226), (556, 222)), OUT, 'gran')
GD = G_((652, 172), (706, 173), (668, 232), (640, 222), (628, 206)); fGD = lambda x, z: np.interp((np.asarray(z) - A0[1]) / KP, [165, 232], [-23.8, -19.6]); add('garden', GD, fGD, 'clay')
PLC = D(497, 67); PLAY = Polygon([(PLC[0] + 62 * KP * cos(t), PLC[1] + 40 * KP * sin(t)) for t in np.linspace(0, 2 * pi, 48)[:-1]]); fPK = lambda x, z: YPG + 0 * np.asarray(x); add('play', PLAY, YPG, 'rubberb')
PPT = [([(600, 100), (580, 88), (560, 74), (540, 62)], 5.0), ([(497, 20), (450, 32), (424, 44), (396, 58)], 7), ([(555, 90), (520, 116), (470, 118), (430, 100)], 3.4)]; hL = eo(600, 105)
for q, w in PPT: add('path', L_(*q).buffer(w / 2), (lambda x, z: YPG + (hL - YPG) * sm((np.asarray(x) - D(558, 0)[0]) / (D(600, 0)[0] - D(558, 0)[0]))) if q[0][0] > 590 else YPG, 'rbrickp2')
add('park', Polygon([(PLC[0] + 78 * KP * cos(t), PLC[1] + 56 * KP * sin(t)) for t in np.linspace(0, 2 * pi, 48)[:-1]]), YPG, 'grass')
# ── 단지 안 ──
RC0 = D(1015, 565); ell = lambda a, b: Polygon([(RC0[0] + a * KP * cos(t), RC0[1] + b * KP * sin(t)) for t in np.linspace(0, 2 * pi, 64)[:-1]])
add('play', Point(RC0).buffer(43 * KP), YPL + .04, 'rubber'); add('lawn', ell(62, 56), YPL + .1, 'grass'); add('path', ell(88, 78), YPL, 'paver')
hG2 = eo(1092, 668); ramp([(1118, 668), (1085, 664), (1062, 650), (1050, 632)], 8, [hG2, (hG2 + YPL) / 2, YPL, YPL], 'paver')     # 남문
W1S = (770, 470); hW = eo(766, 466); stairs((800, 470), (776, 470), 7, YPL, hW); add('path', L_((778, 470), (758, 470)).buffer(3.8, cap_style=2), OUT, 'gran')
for q, w in (([(800, 470), (870, 474), (905, 505), (940, 535)], 5), ([(1016, 363), (1030, 380), (1000, 420), (975, 495)], 4.4), ([(852, 330), (870, 474)], 4), ([(890, 560), (930, 565)], 4), ([(955, 690), (960, 636)], 4), ([(870, 474), (890, 600), (892, 690)], 3), ([(1100, 565), (1150, 600)], 4), ([(1016, 363), (900, 330), (852, 330), (800, 330)], 4)): add('path', L_(*q).buffer(w / 2, join_style=1), YPL, 'paver')
ramp([(806, 490), (806, 690), (806, 750), (806, 960)], 5, [YPL, YPL, YCT, YCT], 'paver')
hG1 = eo(1034, 887); ramp([(1050, 887), (1022, 887), (1000, 887)], 7.5, [hG1, (hG1 + YCT) / 2, YCT], 'paver'); add('path', L_((1002, 887), (892, 887)).buffer(3.4, cap_style=2), YCT, 'paver'); add('path', L_((958, 890), (958, 912)).buffer(3, cap_style=2), YCT, 'paver'); add('path', L_((905, 752), (905, 886)).buffer(2, cap_style=2), YCT, 'paver'); add('path', L_((892, 757), (1010, 757)).buffer(1.8, cap_style=2), YCT, 'paver')
_rs = lambda x, z: shapely.points(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)))
CTY = G_((888, 744), (1016, 744), (1012, 925), (888, 928)).intersection(B_W.buffer(-1.6)); add('court', CTY, YCT, 'grass')
PLZ = G_((780, 330), (745, 292), (790, 268), (850, 232), (905, 292), (1010, 372), (1056, 350), (1070, 362), (1168, 456), (1172, 505), (1204, 540), (1236, 528), (1262, 560), (1180, 662), (1100, 655), (1060, 640), (1030, 660), (1022, 688), (780, 690)).intersection(B_W.buffer(-1.4)); add('court', PLZ, YPL, 'grass')
add('court', G_((788, 745), (836, 745), (842, 960), (788, 940)).intersection(B_W.buffer(-1.6)), YCT, 'grass')
# ── 다산로36길 북쪽 상가 ── 바닥은 앞길을 따라 비스듬히
RNL = LineString(np.vstack([np.array(R_N.line.coords), np.array(R36L.coords)[1:]])); _q = np.linspace(0, RNL.length, 400); _qp = np.array([RNL.interpolate(t).coords[0] for t in _q]); _qh = outer(*_qp.T); fSH = lambda x, z: np.interp(shapely.line_locate_point(RNL, _rs(x, z)), _q, _qh) + .45
def fS(x, z): d = shapely.distance(B_S.exterior, _rs(x, z)); d3 = shapely.distance(RNL, _rs(x, z)); w = np.where(d3 < 10, 1, sm(d / 5)); return OUT(x, z) + (fSH(x, z) - OUT(x, z)) * w
add('alley', L_((906, 62), (930, 30), (985, -14)).buffer(3), fS, 'rbrickp2'); add('shops', B_S, fS, 'conc')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
if __name__ == '__main__':
    for k in RC: print(k, '부지 밖 넓이', round(F_(k).difference(SITE).area, 1))
    from PIL import Image, ImageDraw
    C = dict(grass=(110, 150, 80), asphalt=(80, 80, 85), conc=(170, 170, 165), paver=(200, 190, 170), gran=(225, 225, 225), rubber=(200, 110, 80), rubberb=(90, 190, 190), rbrickp2=(180, 100, 80), clay=(190, 150, 100)); k = 1.4; im = Image.new('RGB', (int(1420 * k - 420), int(1120 * k)), (40, 40, 44)); d = ImageDraw.Draw(im); T = lambda p: ((P_(*p)[0] - 300) * k, (P_(*p)[1] + 45) * k)
    for n, g, f, m in REG: d.polygon([T(p) for p in g.exterior.coords], fill=C.get(m, (255, 0, 255)), outline=(30, 30, 30))
    for q in RC.values(): d.line([T(D(*p)) for p in q + q[:1]], fill=(255, 0, 255))
    for x in range(330, 1300, 45):
        for y in range(-20, 1040, 30):
            if SITE.contains(Point(D(x, y))): d.text(T(D(x, y)), f'{hp(gha, x, y):.1f}', fill=(0, 0, 0) if 1 else 0)
            elif abs(x - 800) < 700: d.text(T(D(x, y)), f'{hp(outer, x, y):.1f}', fill=(150, 150, 160))
    im.save('/home/claude/pg/zones.png')

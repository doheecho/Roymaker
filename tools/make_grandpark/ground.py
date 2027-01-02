# 바닥: 지도에서 가른 구역(landcover.npz)에 손으로 본 것을 덧칠해 재질 구역을 만들고, 높이를 매끈하게 푼다.
from layout import *
import cv2, pickle, sys
import scipy.sparse as sp, scipy.sparse.linalg as sla
K = dict(none=0, lawn=1, forest=2, path=3, brick=4, gran=5, asph=6, sand=7, conc=8, turf=9, water=10, track=11, wood=12, soil=13, pool=14, rubber=15, lane=16, play=17); NAME = {v: k for k, v in K.items()}
R0 = (180, 440); F0 = np.load(os.path.join(HERE, 'landcover.npz'))['F']; HH, WW = F0.shape
g_ = np.zeros((HH, WW), np.uint8)
for a, b in ((1, 'forest'), (2, 'path'), (3, 'path'), (4, 'water'), (5, 'conc'), (6, 'gran'), (7, 'sand'), (8, 'path')): g_[F0 == a] = K[b]
def mask(q, r=0):
    m = np.zeros((HH, WW), np.uint8)
    if r: cv2.polylines(m, [np.int32([(x - R0[0], y - R0[1]) for x, y in q])], False, 1, r)
    else: cv2.fillPoly(m, [np.int32([(x - R0[0], y - R0[1]) for x, y in q])], 1)
    return m > 0
def circ(c, r): m = np.zeros((HH, WW), np.uint8); cv2.circle(m, (round(c[0] - R0[0]), round(c[1] - R0[1])), int(r), 1, -1); return m > 0
def P(q, c, only=None, r=0):
    m = mask(q, r) if not isinstance(q, np.ndarray) else q
    if only: m = m & np.isin(g_, [K[o] for o in only.split()])
    g_[m] = K[c]
# 공원 밖 뒷길
_m = np.zeros((HH, WW), np.uint8); cv2.fillPoly(_m, [np.int32([(x - R0[0], y - R0[1]) for x, y in RING])], 1); g_[(_m == 0)] = K['lane']
# 지도 글씨가 흐린 곳 바로잡기: 북문 건물 둘레
# ── 잔디밭 ──
for q in (Z1((664, 262), (700, 240), (800, 238), (900, 250), (940, 290), (930, 322), (840, 318), (760, 332), (672, 322)), Z1((552, 392), (600, 372), (640, 388), (690, 430), (676, 470), (600, 498), (550, 470)),
          Z1((640, 606), (700, 556), (780, 528), (900, 512), (1100, 522), (1100, 585), (900, 590), (760, 596), (660, 618)), Z2((0, 545), (60, 540), (150, 556), (170, 575), (90, 590), (0, 592)), Z1((188, 905), (240, 885), (330, 880), (366, 920), (356, 965), (230, 968), (192, 940)),
          Z2((498, 930), (600, 896), (610, 950), (520, 985), (502, 965)), Z4((604, 40), (690, 12), (712, 60), (622, 90)), Z4((500, 352), (560, 352), (640, 400), (690, 470), (694, 540), (660, 560), (620, 500), (560, 430), (500, 392)), Z3((50, 160), (92, 148), (160, 190), (122, 275), (48, 250)),
          Z4((130, 30), (170, 20), (180, 60), (150, 90), (120, 70)), Z4((120, 130), (185, 140), (180, 186), (120, 180)), Z1((820, 820), (900, 800), (900, 830), (830, 846)), Z2((468, 800), (500, 830), (530, 890), (476, 890)), Z2((1000, 0), (1100, 0), (1100, 40), (1010, 60))): P(q, 'lawn', 'forest')
# ── 정문~음악분수~꿈마루 앞: 붉은 벽돌 포장 ──
P(A((380, 420), (520, 420), (640, 480), (760, 470), (800, 330), (930, 360), (960, 440), (1000, 470), (960, 540), (990, 600), (900, 560), (720, 570), (480, 550), (380, 560)), 'brick', 'path')
P(Z1((60, 640), (120, 640), (134, 700), (110, 760), (50, 800), (10, 800)), 'gran', 'path'); P(Z1((300, 520), (440, 520), (450, 590), (420, 640), (390, 615), (330, 590), (300, 560)), 'gran', 'path')
P(Z1((205, 360), (330, 395), (292, 512), (190, 480)), 'asph', 'path')                                       # 정문 주차장
P(Z1((240, 235), (330, 235), (300, 360), (232, 345)), 'rubber', 'path'); P(Z1((280, 210), (480, 210), (470, 530), (330, 530)), 'gran', 'path asph')
P(Z1((430, 190), (560, 190), (545, 262), (470, 300), (420, 260)), 'rubber', 'path')                          # 키즈오토파크
FTN = Z1((515.5, 695))[0]; P(circ(FTN, 52), 'gran'); P(circ(FTN, 24), 'pool')
P(circ(Z1((379, 572))[0], 13), 'lawn')
# 포시즌가든·자연체험·맨발공원
P(Z1((722, 368), (855, 362), (862, 432), (728, 442)), 'lawn'); P(Z1((728, 442), (862, 432), (868, 492), (742, 508)), 'soil'); P(Z1((640, 604), (745, 535), (900, 500), (1100, 505), (1100, 518), (905, 513), (752, 548), (648, 618)), 'sand', 'path lawn forest')
P(Z2((0, 516), (150, 530), (150, 545), (0, 530)), 'sand', 'path lawn forest'); P(Z1((925, 372), (1010, 360), (1010, 432), (930, 430)), 'sand', 'path'); P(circ(Z1((1041, 406))[0], 17), 'water')
# 숲속의무대 객석·식물원 둘레
FAN = Z1((858, 812))[0]
P([(FAN[0] + r * cos(radians(a)), FAN[1] + r * sin(radians(a))) for r, aa in ((136, range(-92, 6, 4)), (26, range(4, -94, -4))) for a in aa], 'conc'); P(circ(FAN, 24), 'lawn')
P(Z1((680, 890), (900, 960), (1000, 1000), (1100, 1000), (1100, 1090), (880, 1040), (690, 940)), 'brick', 'path'); P(Z1((1090, 930), (1100, 1000), (1000, 1000), (960, 960)), 'brick', 'path')
# 꿈틀꿈틀 놀이터·물놀이장·새싹마루
P(Z3((880, 110), (960, 82), (1020, 96), (1040, 130), (1000, 162), (900, 158)), 'sand'); P(circ(Z3((834, 66))[0], 7), 'pool'); P(circ(Z3((869, 72))[0], 11), 'gran'); P(circ(Z3((1006, 194))[0], 15), 'pool')
P(Z3((905, 180), (940, 172), (972, 186), (976, 208), (930, 206)), 'pool'); P(Z3((884, 168), (1030, 160), (1030, 215), (890, 215)), 'gran', 'path forest'); P(Z3((880, 110), (900, 158), (1000, 162)), 'sand'); P(Z3((860, 226), (900, 226), (900, 250), (860, 250)), 'soil')
P(Z4((158, 262), (240, 254), (268, 262), (268, 296), (160, 300)), 'sand'); P(Z4((60, 136), (100, 130), (118, 170), (100, 212), (62, 200)), 'sand')
# ── 동물원 ──
P(B((205, 420), (560, 470), (600, 620), (560, 700), (330, 760), (205, 640)), 'gran', 'path'); P(Z2((180, 860), (290, 810), (330, 930), (240, 960), (150, 920)), 'brick', 'gran path')
P(Z2((66, 776), (110, 760), (160, 830), (150, 876), (90, 860)), 'sand'); P(Z2((304, 786), (345, 776), (356, 850), (330, 870), (352, 950), (330, 960), (306, 880)), 'lawn'); P(Z2((140, 930), (180, 922), (196, 980), (150, 990)), 'sand')
P(Z4((312, 180), (350, 176), (380, 206), (370, 232), (322, 226)), 'sand'); P(Z4((392, 140), (440, 130), (470, 146), (450, 180), (402, 186)), 'sand'); P(Z4((250, 40), (300, 40), (296, 84), (256, 92)), 'sand')
# ── 놀이동산 ──
P(Z2((395, 110), (520, 100), (640, 120), (640, 230), (610, 260), (560, 330), (620, 440), (600, 470), (470, 500), (365, 500), (365, 380), (395, 380)), 'play', 'path'); P(Z2((372, 384), (414, 378), (416, 440), (380, 446)), 'rubber'); P(Z2((452, 372), (470, 372), (486, 458), (462, 462)), 'brick', 'play path')
# ── 후문 큰길: 붉은 벽돌 ──
P(Z2((380, 540), (470, 500), (560, 498), (700, 440), (1000, 335), (1100, 300), (1100, 350), (1010, 385), (720, 500), (520, 580), (440, 590)), 'brick', 'path'); ROT = Z2((482, 552))[0]; P(circ(ROT, 30), 'gran'); P(circ(ROT, 11), 'conc')
P([(2355, 800), (2480, 745), (2700, 660), (2900, 590), (2920, 700), (2700, 720), (2480, 800), (2370, 870)], 'gran', 'path'); RAIN = Z2((719, 455), (725, 467), (804, 441), (799, 428)); P(RAIN, 'pool')
P(Z2((930, 300), (1100, 225), (1100, 290), (960, 335)), 'asph', 'path'); P([(2290, 785), (2440, 700), (2560, 650), (2610, 660), (2470, 740), (2310, 815)], 'asph', 'path')       # 후문 주차장
P(Z2((702, 262), (790, 250), (800, 318), (726, 338), (704, 300)), 'soil'); P(Z2((834, 518), (868, 512), (872, 580), (842, 582)), 'sand')
# ── 축구장·아트센터·다함께나눔길·구의문 ──
FLD = Z4((606, 108), (722, 72), (796, 254), (676, 298)); P(Z4((596, 98), (726, 60), (808, 260), (672, 312)), 'track'); P(FLD, 'turf'); P(Z4((700, 470), (900, 470), (900, 800), (700, 800)), 'asph', 'path'); P(Z4((690, 560), (706, 556), (760, 700), (744, 706)), 'gran', 'path asph')
P(Z4((190, 350), (340, 330), (380, 380), (340, 440), (200, 430)), 'gran', 'path'); P(Z4((520, 340), (600, 380), (670, 470), (700, 540), (712, 536), (680, 440), (620, 360), (540, 320)), 'sand', 'path')
# ── 어린이회관 쪽 ──
P(Z3((0, 190), (40, 180), (60, 270), (180, 200), (260, 260), (280, 400), (230, 420), (100, 330), (0, 330)), 'asph', 'path'); P(Z3((262, 300), (520, 390), (700, 470), (720, 660), (640, 680), (680, 520), (420, 400), (440, 440), (390, 500), (350, 500)), 'asph', 'path'); P(Z3((350, 300), (440, 300), (440, 350), (360, 340)), 'asph', 'path')
P(Z3((732, 350), (800, 345), (880, 400), (890, 480), (860, 510), (760, 480), (732, 440)), 'sand', 'path'); P(Z3((700, 600), (880, 600), (880, 680), (700, 680)), 'asph', 'path')
POOL = C((1145, 440), (1180, 420), (1230, 418), (1275, 450), (1330, 450), (1362, 470), (1358, 500), (1332, 515), (1340, 535), (1325, 548), (1230, 550), (1160, 530), (1142, 490))
P(C((1110, 390), (1290, 380), (1380, 440), (1390, 560), (1290, 590), (1110, 560)), 'gran', 'path forest'); P(C((1130, 400), (1200, 388), (1290, 400), (1375, 445), (1375, 520), (1340, 560), (1290, 480), (1180, 410), (1140, 470)), 'rubber', 'gran'); P(POOL, 'pool'); P(D((212, 365), (255, 372), (240, 535), (196, 540)), 'soil')
# ── 학교 ──
TURF = [(2289, 973), (2372, 946), (2416, 1066), (2335, 1097)]; P(TURF, 'turf'); P(G((-80, 330), (140, 330), (140, 560), (-80, 560)), 'conc', 'path forest lawn'); SC = (2430, 1180); _q = lambda a, b: [(SC[0] + (a * cos(t)) * cos(-.16) - b * sin(t) * sin(-.16), SC[1] + a * cos(t) * sin(-.16) + b * sin(t) * cos(-.16)) for t in np.linspace(0, 2 * pi, 40)]
P(_q(57, 48), 'track'); P(_q(45, 34), 'turf'); P(G((0, 40), (300, 0), (290, 110), (200, 250), (120, 300), (20, 200)), 'conc', 'path')
# 못: 환경연못 나무다리
BRG = Z1((232, 668), (262, 660), (292, 640), (300, 656), (272, 690), (304, 722)); BRG2 = Z1((262, 660), (256, 690), (272, 712), (304, 722))
# 부지 밖
INS = np.zeros((HH, WW), np.uint8); cv2.fillPoly(INS, [np.int32([(x - R0[0], y - R0[1]) for x, y in (UL(*p) for p in SITE.exterior.coords)])], 1)
# 작은 얼룩 없애기(같은 재질 30㎡ 미만은 이웃에 붙인다)
from scipy.ndimage import label, distance_transform_edt
for c in set(np.unique(g_)) - {0}:
    lb, n = label(g_ == c); sz = np.bincount(lb.ravel()); bad = (sz[lb] < (60 if c in (K['pool'], K['water'], K['wood']) else 130)) & (lb > 0); g_[bad] = 0
_, (iy, ix) = distance_transform_edt(g_ == 0, return_indices=True); g_ = g_[iy, ix]
COL = dict(lawn=(120, 170, 80), forest=(60, 100, 50), path=(150, 140, 130), brick=(180, 90, 70), gran=(205, 200, 195), asph=(90, 90, 95), sand=(225, 195, 140), conc=(190, 190, 185), turf=(50, 140, 70), water=(70, 110, 120), track=(170, 80, 60), wood=(140, 100, 60), soil=(140, 105, 75), pool=(60, 160, 220), rubber=(90, 170, 130), lane=(110, 110, 112), play=(170, 172, 170))

# ── 높이 ── 2m 격자. 원래 지형에서 출발해, 평평해야 하는 자리를 못 박고 사이를 매끈하게 푼다
ST = 2.; GX, GZ = floor(SITE.bounds[0]) - 6, floor(SITE.bounds[1]) - 6; NX, NZ = int((SITE.bounds[2] - GX) / ST) + 5, int((SITE.bounds[3] - GZ) / ST) + 5
gx, gz = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); N0 = nat(gx.ravel(), gz.ravel()).reshape(NZ, NX); inS = shapely.contains_xy(SITE, gx, gz)
def roadh(x, z):                                        # 둘레 길 높이(가까운 길)
    p = shapely.points(A1(x), A1(z)); d = np.array([shapely.distance(r.line, p) - r.half for r in ROADS]); w = 1 / (np.maximum(d, 0) + .3) ** 3; h = np.array([r.h(A1(x), A1(z)) for r in ROADS]); return (h * w).sum(0) / w.sum(0), np.maximum(d.min(0), 0)
FALL = 16.
def outer(x, z): h, d = roadh(x, z); w = sm(1 - (d - 1.) / FALL); n = nat(x, z); return n + (h - n) * w, w
def OUT(x, z): h, d = roadh(x, z); return outer(x, z)[0] + .06 + .39 * sm(1 - d / 4)        # 길가는 보도 윗면(+.45)
PADS = []                                               # (다각형, 높이|None=가운데 지형, 묶음 이름)
pad = lambda n, g, h=None, d=0.: PADS.append((n, g, h, d))
bh = {}                                                 # 건물 바닥 높이(raw)
mean = lambda g: float(np.mean(nat(*np.array([p for p in _grid(g)]).T)))
def _grid(g): x0, z0, x1, z1 = g.bounds; q = [(x, z) for x in np.linspace(x0, x1, 9) for z in np.linspace(z0, z1, 9) if g.contains(Point(x, z))]; return q or [g.centroid.coords[0]]
H_PAL = -21.4
FIX = dict(pal=H_PAL, palx=H_PAL, gate=-44.2, info=-44., mart=-43.8, open=-43.2)
for n, g in BL.items():
    if n == 'stage': continue
    bh[n] = FIX.get(n, mean(g))
for a, b_ in (('bot2', 'bot'), ('botf', 'botc'), ('bot', 'botc'), ('bot2', 'botc'), ('carn2', 'carn1'), ('kids2', 'kids1'), ('geun2', 'geun'), ('ridea', 'bump'), ('tent', 'rest'), ('uni2', 'uni1'), ('sch2', 'sch1'), ('uni3', 'uni2'), ('uni4', 'uni2'), ('uni5', 'uni2'), ('sch4', 'sch3'), ('sch5', 'sch3'), ('artx', 'artc')): bh[a] = bh[b_]
FC = np.array(L(*FAN)); HF = float(nat(*FC)[0]) - 2.2; RS0, RS1 = 15., 57.; RISE = 7.2
NROW = 15
def fFAN(x, z): r = np.hypot(A1(x) - FC[0], A1(z) - FC[1]); return HF + RISE * np.clip((r - RS0) / (RS1 - RS0), 0, 1)
FANP = Polygon([tuple(FC + r * np.array((cos(radians(a)), sin(radians(a))))) for r, aa in ((68, range(-94, 9, 4)), (1, (0,))) for a in aa]).buffer(0)
C_ = lambda v: (lambda x, z: np.full(np.shape(A1(x)), float(v)))
WAT = {}                                                # 못: (다각형, 물 높이)
def comp(c, pt):                                        # 재질 그림에서 그 점이 든 덩어리
    from scipy.ndimage import label as lb_; lb, n = lb_(np.isin(g_, [K[c]])); i, j = round(pt[0] - R0[0]), round(pt[1] - R0[1]); k = lb[j, i]; cs, _ = cv2.findContours((lb == k).astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); q = max(cs, key=cv2.contourArea)[:, 0]; return Polygon([L(x + R0[0], y + R0[1]) for x, y in q]).buffer(0).simplify(.6)
for n, c, p, d in (('env', 'water', A((640, 420))[0], 1.5), ('eco', 'water', A((920, 735))[0], 1.6), ('sea', 'water', D((505, 170))[0], .6), ('small', 'water', D((193, 330))[0], 1.2), ('dew', 'water', Z1((1041, 406))[0], .8), ('ftn', 'pool', FTN, .0), ('swim', 'pool', C((1230, 480))[0], .5), ('rain', 'pool', Z2((762, 447))[0], .1), ('wp', 'pool', Z3((1006, 194))[0], .2)):
    g = comp(c, p); WAT[n] = (g, float(np.min(nat(*np.array(g.buffer(2).exterior.coords).T))) - d)
for _k, _h in (('ftn', -43.25), ('rain', float(np.mean(nat(*np.array([L(*p) for p in RAIN]).T))) - .25)): WAT[_k] = (WAT[_k][0], _h)
PADS = [(Point(L(*ROT)).buffer(17), C_(float(nat(*L(*ROT))[0])))]
PADS += [(FANP, fFAN), (Point(FC).buffer(17).union(BL['stage'].buffer(5)), C_(HF))]
PLAT = PM(Z2((222, 620), (232, 596), (262, 574), (300, 572), (330, 592), (388, 578), (396, 606), (340, 628), (318, 672), (270, 682), (232, 668))); PADS += [(PLAT, C_(H_PAL))]
PADS += [(g.buffer(1.6, join_style=2), C_(bh[n])) for n, g in BL.items() if n in bh]
PADS += [(Point(L(*FTN)).buffer(28), C_(-43.)), (PM(FLD).buffer(6), C_(mean(PM(FLD)))), (PM(TURF).buffer(3), C_(mean(PM(B((1090, 185), (1230, 310), (1140, 342))))))]
PADS += [(Point(L(*SC)).buffer(31), C_(mean(Point(L(*SC)).buffer(25)))), (PM(RAIN).buffer(1.5), C_(WAT['rain'][1] + .25))]
H = N0.copy(); fix = ~inS; H[~inS] = OUT(gx[~inS], gz[~inS]); rim = shapely.contains_xy(SITE, gx, gz) & ~shapely.contains_xy(SITE.buffer(-1.5), gx, gz); H[rim] = OUT(gx[rim], gz[rim]); fix |= rim
for n, (g, h) in WAT.items():
    if n in ('ftn', 'rain'): continue
    k = shapely.contains_xy(g.buffer(1.5), gx, gz) & inS & ~fix; H[k] = h + .35; fix |= k
for g, h in PADS: k = shapely.contains_xy(g, gx, gz) & inS & ~fix; H[k] = h(gx[k], gz[k]); fix |= k
U = H - N0; free = ~fix; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); ids[fj, fi] = np.arange(len(fj)); n0 = len(fj); Ar, Ac, Av = [], [], []; b = np.zeros(n0); dg = np.full(n0, .004)
for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)):
    q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, U[fj + dj, fi + di])
U[fj, fi] = sla.spsolve(sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n0)]), np.concatenate(Ac + [np.arange(n0)]))), shape=(n0, n0)), b); H = N0 + U
def hgt(x, z): return map_coordinates(H, [np.clip((A1(z) - GZ) / ST, 0, NZ - 1), np.clip((A1(x) - GX) / ST, 0, NX - 1)], order=1)      # 바닥 높이(raw)
hh = lambda x, z: float(hgt(x, z)[0])
# ── 재질 구역을 다각형으로(이웃끼리 선을 나눠 갖는다) ──
def regions():
    fn = os.path.join('/tmp', 'gp_regions.pkl'); m = g_ * INS
    m = m[::1, ::1]; h, w = m.shape; seg = []
    for axis in (0, 1):
        D_ = np.diff(m.astype(int), axis=axis) != 0
        for j, i in zip(*np.nonzero(D_)): seg.append(((i, j + 1), (i + 1, j + 1)) if axis == 0 else ((i + 1, j), (i + 1, j + 1)))
    from scipy.ndimage import gaussian_filter1d as g1
    arcs = shapely.line_merge(shapely.union_all(shapely.linestrings(np.array(seg, float)))); out = []
    for a in arcs.geoms:                                # 이웃이 함께 쓰는 선을 먼저 매끈하게 다듬고 다시 면으로 묶는다
        q = np.array(shapely.segmentize(a, 1.).coords)
        if len(q) > 12:
            if np.allclose(q[0], q[-1]): q = g1(q[:-1], 3., axis=0, mode='wrap'); q = np.vstack([q, q[:1]])
            else: t = np.linspace(0, 1, len(q))[:, None]; b_ = q[0] + (q[-1] - q[0]) * t; d = q - b_; d = np.vstack([-d[::-1][:-1], d, -d[::-1][1:]]); q = b_ + g1(d, 3., axis=0)[len(q) - 1:2 * len(q) - 1]; q[0], q[-1] = a.coords[0], a.coords[-1]
        out.append(LineString(q).simplify(.55))
    faces = list(polygonize(shapely.union_all(out).geoms)); T = lambda a: np.stack(L(a[:, 0] + R0[0], a[:, 1] + R0[1]), 1); res = []
    for f in faces:                                     # 면 안쪽 여러 점의 재질 중 많은 것
        x0, y0, x1, y1 = f.bounds; p = f.representative_point(); c = int(m[min(h - 1, int(p.y)), min(w - 1, int(p.x))]); xs, ys = np.meshgrid(np.linspace(x0, x1, 12), np.linspace(y0, y1, 12)); k = shapely.contains_xy(f, xs, ys)
        if k.sum() > 4: c = int(np.bincount(m[np.clip(ys[k].astype(int), 0, h - 1), np.clip(xs[k].astype(int), 0, w - 1)]).argmax())
        if c: res.append((NAME[c], shapely.transform(f, T)))
    return res
if __name__ == '__main__':
    import time; t = time.time(); R = regions(); print('구역', len(R), sum(len(g.exterior.coords) for _, g in R), round(time.time() - t, 1), '초'); print('높이', H[inS].min(), H[inS].max()); print({k: round(v, 1) for k, v in bh.items()}); print({k: round(v[1], 1) for k, v in WAT.items()})
    gy_, gx__ = np.gradient(H, ST); sh = np.clip(150 + 130 * (gx__ + gy_), 0, 255); c = cv2.applyColorMap(np.uint8(np.clip((H + 48) * 9, 0, 255)), cv2.COLORMAP_TURBO); im = np.uint8(c * (sh[..., None] / 255)); im[~inS] //= 3; im = cv2.resize(im, None, fx=2, fy=2); cv2.imwrite('/home/claude/gp/h.png', im)

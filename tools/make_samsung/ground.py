# 바닥: 구역을 겹치지 않게 나누고(먼저 넣은 것이 우선) 남은 땅은 매끈하게 잇는다. 뒤쪽 계산은 make_sdhd/ground.py와 같은 것을 쓴다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
hp = lambda f, x, y: h1(f, D(x, y))
exec(open(os.path.join(HERE, 'towers.py'), encoding='utf8').read())
reg = []; FT1 = FOOT.buffer(1.6); add = lambda n, g, f, m: reg.append((n, (lambda g: g.difference(FT1) if n in ('drive', 'walk', 'lot', 'play', 'plaza', 'isle') else g)(g if g.is_valid else g.buffer(0)), f if callable(f) else c_(f), m))
# ── 래미안 단지 높이 ── 북쪽 정문(55길)에서 남문(독서당로)으로 완만히 낮아지는 한 장의 면. 점: px, 높이 raw
TP = [((650, 590), -27.6), ((640, 690), -28.2), ((740, 640), -27.8), ((770, 700), -28.2), ((600, 760), -29.2), ((660, 800), -29.8), ((680, 890), -31.6), ((760, 790), -29.4), ((840, 740), -28.2), ((910, 780), -27.8), ((955, 820), -27.4), ((860, 850), -29.0), ((900, 890), -28.8), ((790, 930), -31.0), ((745, 930), -31.6), ((620, 900), -32.0), ((560, 960), -33.2), ((640, 980), -33.4), ((540, 1000), -33.8), ((600, 1070), -34.2), ((660, 1060), -34.4), ((740, 1010), -33.0), ((570, 640), -28.0), ((560, 720), -28.6), ((520, 850), -30.5), ((500, 1000), -33.0), ((490, 1100), -34.4), ((700, 590), -27.4)]
_tf = RBFInterpolator(np.array([p for p, _ in TP], float) / 100, np.array([v for _, v in TP]), kernel='linear', smoothing=.08)
def TF(x, z): x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); q = np.c_[np.clip((x - A0[0]) / KX, 480, 1010), np.clip((z - A0[1]) / KZ, 540, 1120)]; return pads(x, z, _tf(q / 100))
def pads(x, z, h):                                      # 동 둘레는 동마다 평평하게, 12 raw에 걸쳐 둘레 높이로 잇는다
    P = shapely.points(x, z); W = [1 - sm((shapely.distance(t['foot'], P) - 2) / 12) for t in TW.values()]; s = np.maximum(1, np.sum(W, 0)); return h + sum(w * (t['h'] - h) for w, t in zip(W, TW.values())) / s
for t_ in TW.values(): t_['h'] = float(_tf(np.array([P_(*t_['c'])], float) / 100)[0])
_rb = RZ.exterior; shapely.prepare(RZ)
def LAWN(x, z):                                         # 단지 안 잔디: 가장자리에서 담(옹벽) 높이만큼 오른 뒤 비탈로 마당 높이에 닿는다
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); s = shapely.line_locate_point(_rb, P); q = shapely.line_interpolate_point(_rb, s); o = OUT(shapely.get_x(q), shapely.get_y(q)); d = shapely.distance(_rb, P); t = TF(x, z); pxx = (shapely.get_x(q) - A0[0]) / KX
    w0 = 1.2 + 5.6 * (1 - sm((pxx - 540) / 40)); up = np.minimum(t, o + w0 + .85 * d); dn = t + (o - t) * (1 - sm((d - 1) / 15)); return np.where(t > o, up, dn)
RB = lambda *q: G_(*q).intersection(RZ.buffer(-.05))
def RD(w, *q): return L_(*q).buffer(w / 2, cap_style=2, join_style=1)
def gate_ramp(p0, n, w, name='drive', m='asphalt'):      # 바깥 길(p0 px)에서 안(n px)으로: 바깥 높이 → 마당 높이
    a, b = np.array(D(*p0)), np.array(D(*n)); L = np.hypot(*(b - a)); u = (b - a) / L; v = np.array((-u[1], u[0])) * w / 2; add(name, Polygon([a - v, b - v, b + v, a + v]).intersection(RZ), lambda x, z: (lambda t: OUT(x, z) + (TF(x, z) - OUT(x, z)) * sm(t))(((np.asarray(x) - a[0]) * u[0] + (np.asarray(z) - a[1]) * u[1]) / L), m)
gate_ramp((722, 548), (686, 604), 15); gate_ramp((700, 535), (668, 588), 5, 'walk', 'paver'); gate_ramp((656, 1140), (620, 1066), 11, 'drive', 'paver'); gate_ramp((636, 1149), (606, 1086), 4.5, 'walk', 'gran1')
add('isle', RB((646, 662), (656, 650), (672, 646), (690, 658), (742, 716), (728, 734), (692, 752), (668, 726)), TF, 'grass')
add('play', RB((598, 992), (612, 976), (642, 958), (662, 972), (664, 996), (650, 1016), (628, 1028), (606, 1012)), TF, 'rubberb'); add('play', Point(D(806, 862)).buffer(12.5), TF, 'rubberb'); add('court', RB((556, 572), (612, 524), (624, 536), (566, 584)), -33.0, 'clay')
add('plaza', Point(D(680, 890)).buffer(11.5), TF, 'gran1')
for w, q in ((9.5, ((700, 590), (676, 608), (620, 652), (612, 664), (636, 700), (662, 742), (668, 770), (655, 800), (662, 850), (680, 890))), (7, ((694, 600), (690, 618), (732, 676), (743, 706), (730, 738), (700, 764), (668, 785))), (8, ((680, 890), (742, 862), (800, 812), (846, 782), (868, 784), (884, 812), (900, 842), (884, 856))), (7.5, ((890, 850), (862, 866), (824, 892), (790, 912), (772, 922))), (8, ((680, 890), (708, 930), (742, 972), (776, 984))), (7.5, ((738, 966), (702, 990), (664, 1020), (630, 1048), (612, 1050))), (8, ((680, 890), (648, 924), (606, 952), (572, 978), (566, 1000), (590, 1034), (622, 1066), (646, 1100)))): add('drive', RD(w, *q).intersection(RZ.buffer(-1)), TF, 'paver' if w > 9 or w == 8 else 'asphalt')
for n, q in (('lot', ((716, 612), (724, 606), (770, 664), (764, 672))), ('lot', ((846, 752), (884, 748), (900, 772), (884, 764), (850, 766)))): add(n, RB(*q), TF, 'asphalt')
add('yard', RZ, LAWN, 'grass')
# ── 주택가 ── 51길 옹벽 밑 주차 자리, 가게 앞 통로, 막다른 골목
add('lot', G_((497, 556), (512, 560), (522, 640), (530, 668), (517, 706), (511, 745), (496, 742)).difference(RZ), OUT, 'asphalt')
for w, q in ((4.4, ((604, 450), (588, 480), (564, 504), (544, 514))), (6, ((345, 664), (430, 665))), (4, ((340, 862), (396, 860))), (3, ((322, 381), (404, 352))), (2.6, ((370, 554), (474, 556)))): add('drive', RD(w, *q), OUT, 'asphalt')
for q in (((366, 505), (392, 505), (420, 510), (420, 519), (370, 519)), ((404, 972), (470, 980), (462, 1003), (402, 1000)), ((436, 896), (452, 900), (444, 928), (430, 926)), ((390, 1070), (462, 1078), (452, 1100), (384, 1100)), ((432, 610), (480, 610), (482, 642), (436, 640)), ((400, 780), (416, 772), (434, 776), (418, 822), (396, 816)), ((450, 1106), (480, 1120), (480, 1172), (450, 1170))): add('lot', G_(*q), OUT, 'asphalt')
add('plaza', G_((322, 1084), (352, 1084), (360, 1150), (352, 1182), (306, 1180)), OUT, 'gran1'); add('plaza', G_((640, 505), (720, 560), (690, 575), (640, 560)).difference(RZ), OUT, 'paver')
for g in _bl: add('yard', g, OUT, 'grass' if g.centroid.x < D(300, 0)[0] and g.centroid.y < 870 else 'conc')
exec(open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read().split('used = None; REG = []')[1].join(['used = None; REG = []', '']))
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    C = dict(grass=(110, 150, 80), asphalt=(80, 80, 85), conc=(170, 170, 165), paver=(200, 190, 170), gran1=(215, 215, 210), rubberb=(70, 90, 150), clay=(190, 110, 70)); k = 1.9; im = Image.new('RGB', (int(840 * k), int(1000 * k)), (40, 40, 44)); d = ImageDraw.Draw(im); T = lambda p: ((P_(*p)[0] - 250) * k, (P_(*p)[1] - 200) * k)
    for n, g, f, m in REG: d.polygon([T(p) for p in g.exterior.coords], fill=C.get(m, (255, 0, 255)), outline=(30, 30, 30))
    for x in range(260, 1090, 30):
        for y in range(210, 1200, 20): s_ = SITE.contains(Point(D(x, y))); d.text(T(D(x, y)), f'{hp(gha, x, y) if s_ else hp(outer, x, y):.1f}', fill=(0, 0, 0) if s_ else (150, 150, 160))
    im.save('/home/claude/rm/zones.png'); print(len(REG))

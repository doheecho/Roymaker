# 바닥: 구역을 겹치지 않게 나누고(먼저 넣은 것이 우선) 남은 땅은 매끈하게 잇는다. 뒤쪽 계산은 make_sdhd/ground.py와 같은 것을 쓴다
from layout import *
import layout as LY; globals().update({k: v for k, v in vars(LY).items() if not k.startswith("__")})
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec
from shapely import prepared
from scipy.ndimage import distance_transform_edt
c_ = lambda v: (lambda x, z: np.full(np.shape(x), float(v)))
OUT = lambda x, z: outer(x, z) + .45
h1 = lambda f, p: float(np.ravel(f(np.array([p[0]], float), np.array([p[1]], float)))[0])
reg = []; add = lambda n, g, f, m: reg.append((n, g if g.is_valid else g.buffer(0), f if callable(f) else c_(f), m))
PT = lambda x, z: shapely.points(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)))
FL = B0 + .4                                             # 상가 1층 바닥
_e = MAIN.exterior; _ls = lambda x, z: shapely.line_locate_point(LOW, PT(x, z))
def LH(x, z):                                            # 아랫길 높이: 양 끝은 바깥 길, 가운데는 B0
    s = _ls(x, z); w = np.minimum(sm(s / 45), sm((LOW.length - s) / 60)); o = OUT(x, z); return o + (B0 - o) * w
def DH(x, z):                                            # 데크(윗길 옆 마당) 높이: 가장 가까운 윗길 높이
    h = R_U.h(x, z) + .45; o = OUT(x, z); d = shapely.distance(R_9.line, PT(x, z)); return o + (h - o) * sm((d - 14) / 20)
def PH(x, z):                                            # 상가 둘레 광장: 길가에서 상가 바닥 높이로
    o = OUT(x, z); d = shapely.distance(_e, PT(x, z)); return o + (np.minimum(o, FL) - o) * sm((d - 1) / 14)
sx = lambda px, py=985: LOW.project(Point(D(px, py)))
def lowpart(a, b, d): return substring(LOW, a, b).buffer(d, cap_style=2, join_style=1)
S0R, S1R, RDP, GUT = sx(735, 957), sx(1800), 6.5, .9     # 데크 밑이 뚫린 구간, 그 깊이, 길가 도랑
FACE = LW + GUT                                          # 길 가운데에서 데크 앞면까지
RECESS = lowpart(S0R, S1R, FACE + RDP).intersection(SOUTH).intersection(MAIN).difference(R_U.buf(.6))
add('pass', PASS, FL, 'tile'); add('bld', POD, FL, 'conc')
add('low', lowoff(LW).intersection(MAIN), LH, 'asphalt'); add('lwalk', lowoff(LW + WK_ + .6).intersection(NORTH).intersection(MAIN), lambda x, z: np.maximum(LH(x, z) + .25, 0 * x - 99), 'paver')
add('recess', RECESS, LH, 'asphalt'); add('gut', lowoff(FACE).intersection(SOUTH).intersection(MAIN), LH, 'conc')
_dk = MAIN.intersection(SOUTH)
VENT = G_((1118, 1106), (1180, 1100), (1250, 1118), (1330, 1108), (1436, 1100), (1440, 1134), (1400, 1172), (1300, 1174), (1230, 1146), (1130, 1116))      # 103동 남쪽 환기동
add('bed', VENT.buffer(3).intersection(_dk), lambda x, z: DH(x, z) + .3, 'grass')
add('bed', G_((2012, 1018), (2100, 1018), (2100, 1046), (2012, 1046)).intersection(_dk), lambda x, z: DH(x, z) + .9, 'grass')      # 사철나무 화단
add('bed', G_((1390, 1085), (1480, 1085), (1400, 1190), (1340, 1190)).intersection(_dk.buffer(-3)), lambda x, z: DH(x, z) + .3, 'grass')
add('bed', G_((300, 1000), (620, 1000), (640, 1050), (560, 1100), (500, 1130), (440, 1110)).intersection(_dk.buffer(-1.4)).difference(lowoff(FACE + 2)), lambda x, z: DH(x, z) + .3, 'grass')
add('deck', _dk.intersection(G_((240, 900), (2108, 900), (2108, 1300), (240, 1300))), DH, 'gran')
# ── 북쪽 광장 ── 정문 앞 둥근 바닥, 길가 화단
PLZ = Point(D(1118, 462)); add('plaza2', PLZ.buffer(12.2).difference(PLZ.buffer(10.2)).intersection(MAIN), PH, 'granp'); add('plaza2', PLZ.buffer(4.2), PH, 'granp'); PL2 = Point(D(1640, 440)); add('bed', PL2.buffer(6), lambda x, z: PH(x, z) + .7, 'grass')
BEDS = []
_edge = LineString(D_((330, 745), (420, 683), (520, 620), (640, 556), (760, 506), (880, 470), (1000, 447), (1060, 440), (1200, 428), (1330, 420), (1480, 416), (1560, 418), (1720, 436), (1860, 466), (1990, 510), (2070, 580)))
for a, b in ((6, 44), (54, 92), (104, 142), (154, 190), (238, 268), (278, 312), (322, 342), (372, 404), (414, 452)):
    g = substring(_edge, a, b).buffer(3.1, cap_style=2, join_style=1).intersection(MAIN.buffer(-2.2)).difference(POD.buffer(5)); BEDS.append(g); add('bed', g, lambda x, z: PH(x, z) + .7, 'grass')
for q in (G_((2126, 640), (2146, 660), (2146, 830), (2126, 830)),): add('bed', q.intersection(MAIN.buffer(-2)), lambda x, z: PH(x, z) + .7, 'grass')
add('plaza', MAIN, PH, 'paver')
# ── 윗길과 21길·23길 사이 화단 ── 윗길 높이로 평평하게, 낮은 쪽은 옹벽
def strip(o):
    def f(x, z):
        P = PT(x, z); a, b = np.maximum(0, R_U.edge(P)), np.maximum(0, o.edge(P)); hu, ho = R_U.h(x, z) + .45, o.h(x, z) + .45; t = a / (a + b + 1e-6); return np.where(ho > hu + .2, hu + (ho - hu) * t, hu + .35)
    return f
for g in BLOCKS[1:]: add('strip', g, strip(R_23 if g.centroid.x > D(1560, 0)[0] else R_21) if g.centroid.y > D(0, 1000)[1] else OUT, 'grass' if g.centroid.y > D(0, 1000)[1] else 'paver')
_src = open(os.path.join(HERE, '../make_sdhd/ground.py'), encoding='utf8').read(); exec('used = None; REG = []' + _src.split('used = None; REG = []')[1])
if __name__ == '__main__':
    from PIL import Image, ImageDraw
    C = dict(grass=(110, 150, 80), asphalt=(80, 80, 85), conc=(170, 170, 165), paver=(200, 190, 170), gran=(215, 190, 180), granp=(230, 170, 150), tile=(240, 230, 200)); k = .85; im = Image.new('RGB', (int(2300 * k), int(1050 * k)), (40, 40, 44)); d = ImageDraw.Draw(im); T = lambda p: (P_(*p)[0] * k, (P_(*p)[1] - 320) * k)
    for n, g, f, m in REG: d.polygon([T(p) for p in g.exterior.coords], fill=C.get(m, (255, 0, 255)), outline=(30, 30, 30))
    for x in range(60, 2240, 62):
        for y in range(400, 1330, 24): q = D(x, y); s_ = SITE.contains(Point(q)); d.text(T(q), f'{h1(gha, q) if s_ else h1(outer, q):.1f}', fill=(0, 0, 0) if s_ else (150, 150, 160))
    im.save('/home/claude/venezia/zones.png'); print(len(REG), [(round(g.area, 1)) for g in FREE][:8])

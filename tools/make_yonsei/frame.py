# 연세대 신촌캠퍼스 좌표. 배치 숫자(px)는 카카오 좌표 0.375 m 눈금: E = 193990 + .375·px, N = 452150 − .375·py (EPSG:5181 m)
# raw 자리는 tools/basemap.py(브이월드 기준)로 구한다. 모델 좌표 = (raw − O) / 1.56, 높이는 raw 그대로 재고 모델에는 /1.56
import os, sys, json, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPolygon, box
from shapely.ops import unary_union
from scipy.ndimage import map_coordinates, gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); sys.path[:0] = [os.path.join(HERE, '..'), os.path.join(HERE, '../make_thehill')]
import basemap as B
S = 1.56; _k = lambda mx, my: B.kakao((193990 + .375 * mx) * 2.5, (452150 - .375 * my) * 2.5)
_f = B.fit([((a, b), _k(a, b)) for a, b in ((0, 0), (3300, 0), (0, 2700), (3300, 2700), (1600, 1300))])
_o, _x, _y = [np.array(_f(*p)) for p in ((0, 0), (1, 0), (0, 1))]; _A = np.c_[_x - _o, _y - _o]; _I = np.linalg.inv(_A)
OX, OZ = [round(float(v), 1) for v in _f(1230, 1650)]
def D(mx, my): return tuple(_o + _A @ (mx, my))           # px → raw
def PX(x, z): return tuple(_I @ (np.array((x, z)) - _o))  # raw → px
def L(mx, my): x, z = D(mx, my); return (x - OX) / S, (z - OZ) / S      # px → 모델 m
def LQ(q): return [L(*p) for p in q]
U = 1 / L(1, 0)[0] + 0; U = (L(1001, 0)[0] - L(1, 0)[0]) / 1000       # 1px = U 모델 m
def PL(q): return Polygon(LQ(q)).buffer(0)
def toL(g): return shapely.transform(g, lambda a: np.array([L(*p) for p in a]))      # px 도형 → 모델 m
def geoms(g, a=1.): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
# ── 땅 높이(raw). 만들기 전 게임 지형을 조금 고르게 한 것 ──
_n = json.load(open(HERE + '/natural.json')); NAT = np.array(_n['s']).reshape(_n['nz'], _n['nx']); _G = gaussian_filter(NAT, 1.2)
def nat(x, z, G=NAT): x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); return map_coordinates(G, [(z - _n['z0']) / _n['c'], (x - _n['x0']) / _n['c']], order=1, mode='nearest')
def natS(x, z): return nat(x, z, _G)
# 교정 경계(px): 성산로 안쪽 ~ 연희동·대신동 집 앞 ~ 안산 자락
BOUND = [(20, 1975), (0, 1930), (0, 1745), (90, 1700), (110, 1722), (205, 1745), (240, 1690), (330, 1640), (395, 1590), (440, 1560), (470, 1440), (473, 1332), (447, 1310), (440, 1170), (443, 1090), (463, 1005), (483, 985), (470, 860), (590, 790), (690, 720), (760, 640), (790, 510), (900, 335), (1010, 250), (1110, 212), (1240, 190), (1300, 130), (1330, 40), (1900, 40), (1960, 110), (2010, 190), (2200, 210), (2400, 400), (2700, 500), (3000, 620), (3150, 745), (3290, 830), (3296, 890), (3215, 1012), (3130, 962), (3070, 1000), (2990, 1080), (2945, 1150), (2905, 1180), (2870, 1235), (2810, 1310), (2745, 1375), (2760, 1480), (2640, 1620), (2560, 1690), (2500, 1745), (2500, 1925), (2290, 2120), (2070, 2330), (1900, 2480), (1700, 2545), (1480, 2560), (1160, 2562), (900, 2535), (700, 2508), (590, 2482), (460, 2428), (330, 2315), (270, 2252), (130, 2075)]

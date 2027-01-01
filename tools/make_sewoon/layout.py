# 세운상가군(종로~퇴계로) 자리. 좌표는 게임 raw(1m = 1.56), 높이는 natural.json(만들기 전 게임 땅)에서 읽는다.
# 축(AX): 스카이뷰(Screenshot_20270101_184217)를 종로·청계천로·을지로·퇴계로 게임 길에 겹쳐 잰 상가 가운데 선. u = 축에서 옆으로(raw, + = 동쪽)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
import mapbox_earcut as ec
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); S = 1.56
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['g']).reshape(_n['nz'], _n['nx'])
def nat(x, z):                                          # 게임 땅(raw)
    a = min(max((x - _n['x0']) / _n['c'], 0), _n['nx'] - 1.001); b = min(max((z - _n['z0']) / _n['c'], 0), _n['nz'] - 1.001); i, j = int(a), int(b); f, g = a - i, b - j
    return float((_G[j, i] * (1 - f) + _G[j, i + 1] * f) * (1 - g) + (_G[j + 1, i] * (1 - f) + _G[j + 1, i + 1] * f) * g)
OX, OZ = 0., 0.                                         # GLB마다 save할 때 기준점을 뺀다
X = lambda x: x / S
Z = lambda z: z / S
dist = lambda a, b: hypot(a[0] - b[0], a[1] - b[1])
geoms = lambda g, a=1.0: [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def earcut(p): R = [list(p.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in p.interiors]; V = np.array([q[:2] for r in R for q in r], np.float64); return V, ec.triangulate_float64(V, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3)
def cells(p, s):
    a, b, c, d = p.bounds
    for i in range(int(a // s), int(c // s) + 1):
        for j in range(int(b // s), int(d // s) + 1): yield from geoms(p.intersection(box(i * s, j * s, i * s + s, j * s + s)), .01)
AXP = [(-4001, -2790), (-3988.5, -2640), (-3971.5, -2455), (-3968.5, -2395), (-3937, -2063), (-3909, -1680), (-3877, -1230)]
_z = [p[1] for p in AXP]; _x = [p[0] for p in AXP]; AX = lambda z: float(np.interp(z, _z, _x))
NV = np.array((1., .0785)); NV /= np.hypot(*NV); NV = np.array((NV[0], -NV[1]))      # 축에 직각(동쪽)
def P(u, z): return (AX(z) + u * NV[0], z + u * NV[1])
yg = lambda p: nat(*p) / S + .29                        # 보도 윗면(m) = 땅 + .45raw
_zz = np.arange(-2790, -1200, 10.); _h = np.array([max(nat(*P(u, z)) for u in (-30, -20, 0, 20, 30)) for z in _zz]); _k = np.exp(-np.linspace(-2, 2, 13) ** 2); _h = np.convolve(np.pad(_h, 6, 'edge'), _k / _k.sum(), 'valid')
DK = lambda z: float(np.interp(z, _zz, _h)) / S + .29 + 7.5      # 3층 보행데크 윗면(m): 땅 위 7.5m
# ── 길 ── (이름, 점들, 폭, 보도, 차로, oneway)
JW, JE = (-4027., -2777.7), (-3975., -2781.5); C1W, C1E, C2W, C2E = (-3996.9, -2449.8), (-3939.5, -2456.8), (-3998.6, -2388.6), (-3939.1, -2394.8)
EW, EE = (-3963., -2064.6), (-3911., -2067.7); MW, ME = (-3934., -1667.), (-3882., -1668.); TW, TE = (-3905., -1216.7), (-3849., -1232.9)
M0, M1, M2, MX = (-4310.5, -1685.), (-4120., -1677.), (-3760., -1678.), (-3559.9, -1692.); K0, K1, K2 = (-4347.4, -2041.7), (-4282.8, -1395.), (-4208.7, -1128.6)
CX = lambda u, z: tuple(round(v, 1) for v in P(u, z))
SIDE = [('종로26길', [JW, CX(-26, -2610), C1W], 1), ('종로28길', [JE, CX(26, -2610), C1E], -1), ('을지로19길', [C2W, CX(-26, -2230), EW], 1), ('을지로 대림상가 동쪽길', [C2E, CX(26, -2230), EE], -1),
        ('을지로20길', [EW, CX(-26, -1870), MW], 1), ('을지로 삼풍상가 동쪽길', [EE, CX(26, -1870), ME], -1), ('퇴계로41길', [MW, CX(-26, -1440), TW], 1), ('퇴계로 진양상가 동쪽길', [ME, CX(27, -1440), TE], -1)]
MAIN = {'마른내로': [M0, M1, MW, ME, M2, MX], '충무로': [K0, M0, K1, K2]}
RB = unary_union([LineString(p).buffer(7) for _, p, _ in SIDE] + [LineString(MAIN['마른내로']).buffer(15), LineString([(-4413, -2751.8), JW, JE, (-3643, -2806.7)]).buffer(27), LineString([(-4269.6, -2423.4), (-4049.6, -2443.4), (-3830.6, -2468.9), (-3722, -2485.7)]).buffer(12), LineString([(-4266, -2362.6), (-3998.6, -2388.6), (-3829, -2404.6), (-3719, -2419.7)]).buffer(14),
                  LineString([(-4347, -2041.7), (-4071.7, -2058.1), EW, EE, (-3699.6, -2080.3)]).buffer(21), LineString([(-4208.8, -1128.6), TW, TE, (-3539, -1322.5)]).buffer(26)])
Q = lambda u0, u1, z0, z1: Polygon([P(u0, z0), P(u1, z0), P(u1, z1), P(u0, z1)])
def Qs(u0, u1, z0, z1, d=30): n = max(1, ceil((z1 - z0) / d)); zs = np.linspace(z0, z1, n + 1); return Polygon([P(u1, z) for z in zs] + [P(u0, z) for z in zs[::-1]])
# ── 건물: 이름 → (북, 남, 층수, 아래 반폭, 위 반폭) ── 층수: 세운 8 = 옥상 안내, 신성 10 = 현장 간판(5층-10층). 나머지는 눈대중
BL = dict(sewoon=(-2620, -2468, 8, 20, 17), cheonggye=(-2362, -2284, 8, 20, 16.5), daerim=(-2280, -2092, 12, 20, 16.5), sampung=(-2036, -1890, 14, 20, 17), pj=(-1866, -1702, 10, 20, 15), inhyeon=(-1632, -1524, 10, 20, 16), jinyang=(-1512, -1386, 17, 20, 15.5), jinyang2=(-1386, -1262, 17, 20, 15.5))
# ── 블록(자동 건물 비우기) ── 상가 띠와 양옆 첫째·둘째 줄
W0, WN = 42, 94
BLK = [(-2752, -2436), (-2384, -2084), (-2048, -1682), (-1654, -1222)]
ALL = unary_union([Qs(-WN - 2, WN + 2, a, b) for a, b in BLK]).difference(RB.buffer(.5))

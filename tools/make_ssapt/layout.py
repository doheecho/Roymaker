# 신당동 삼성아파트(101~117동)·단지 상가 배치. 높이는 게임 raw(우리집 = 0), 점은 px.py. 둘레 길(청구로·청구로1길)은 게임 길 그대로 쓴다
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import map_coordinates
from px import D, D_, P_, K as KP, A0
import blds
E = D
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = -890.0, -740.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_nt = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_nt['o']).reshape(_nt['nz'], _nt['nx'])      # 이 단지를 만들기 전 게임 땅(서쪽 길을 고친 뒤)
def nat(x, z): return map_coordinates(_G, [(np.atleast_1d(np.asarray(z, float)) - _nt['z0']) / _nt['c'], (np.atleast_1d(np.asarray(x, float)) - _nt['x0']) / _nt['c']], order=1, mode='nearest')
outer = nat
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bz(a, b, c, t): a, b, c = map(np.asarray, (a, b, c)); return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
r1_ = lambda p: tuple(float(round(float(v), 1)) for v in p); R1 = r1_
G_ = lambda *q: Polygon(D_(*q)).buffer(0); L_ = lambda *q: LineString(D_(*q))
# ── 둘레 길 ── map_data.js에서 읽는다
ROADS = []
for m in re.finditer(r'a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\], width: ([\d.]+)([^\n]*)', open(ROOT + 'map_data.js', encoding='utf8').read()):
    a, b, w, t = (float(m[1]), float(m[2])), (float(m[3]), float(m[4])), float(m[5]), m[6]
    if not any(-1120 < p[0] < -560 and -980 < p[1] < -360 for p in (a, b)) or 'townGate' in t: continue
    c = re.search(r'curve: \[([-\d.]+), ([-\d.]+)\]', t); c = (float(c[1]), float(c[2])) if c else tuple((np.array(a) + b) / 2); sw = re.search(r'sidewalk: ([\d.]+)', t); sw = float(sw[1]) if sw else 0
    ROADS.append((LineString([bz(a, b, c, v) for v in np.linspace(0, 1, 14)]), w / 2, sw, a, b))
RBUF = unary_union([l.buffer(h + s) for l, h, s, *_ in ROADS])
# ── 부지 ── 청구로 남·서쪽, 청구로1길 동쪽, 응봉근린공원 비탈(남·서쪽)은 단지를 감싸는 만큼만. 금성교회 자리는 비워 둔다
_all = G_((-90, 1480), (20, 1530), (110, 1620), (140, 1760), (230, 1900), (330, 1990), (420, 2080), (380, 2200), (360, 2340), (480, 2460), (680, 2470), (740, 2560), (840, 2690), (1000, 2800), (1190, 2880), (1420, 2810), (1620, 2660), (1760, 2620), (1990, 2570), (2060, 2400), (1960, 2260), (1810, 2190), (1640, 2160), (1470, 2030), (1460, 1900), (1540, 1750), (1640, 1680), (1900, 1600), (1700, 600), (1500, 100), (1000, -80), (600, 0), (380, 350), (-120, 1300))
SITE = max(geoms(Polygon(max(geoms(_all.difference(RBUF.buffer(.03)).buffer(-.6).buffer(.6)), key=lambda g: g.area).exterior).simplify(.1)), key=lambda g: g.area); BLOCKS = [SITE]
# ── 동 바닥 높이 ── 둘레 땅(게임 지형)에 맞춘 단
BASE = {'101': -17.5, '102': -7.0, '103': -5.0, '104': 1.6, '105': 2.4, '106': -.4, '107': -2.6, '108': -4.6, '109': -5.4, '110': -9.6, '111': -19.0, '112': -22.0, '113': -9.6, '114': -17.4, '115': -14.6, '116': -19.0, '117': -21.6}
FP = {k: unary_union([Polygon(D_(*blds.rect(r))) for r in v[2]]).buffer(2.5, join_style=2).buffer(-2.5, join_style=2) for k, v in blds.B.items()}
if __name__ == '__main__':
    print('부지', round(SITE.area), SITE.bounds)
    for k, g in FP.items(): c = g.centroid; h = nat(*np.array(g.exterior.coords).T); print(k, '단', BASE[k], '둘레 땅', round(float(h.min()), 1), round(float(h.max()), 1), '가운데', round(float(nat(c.x, c.y)[0]), 1), '부지 밖', round(g.difference(SITE).area, 1))

# 센트라스 동쪽(111~126동) 배치 — 좌표는 게임 raw, 높이도 raw. E = 스카이뷰 좌표(px.py). 공통 코드는 텐즈힐 1단지·센트라스 서쪽 것을 잘라 쓴다
import json, os, re, sys, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); T1 = os.path.join(HERE, '../make_tenshill'); CW = os.path.join(HERE, '../make_centras')
from px import D, D_, M
S = 1.56; OX, OZ = 510.0, -2040.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
def cut(f, a, b=None, d=T1): s = open(os.path.join(d, f), encoding='utf8').read(); i = s.index(a); return s[i:s.index(b, i) if b else None]
exec(cut('layout.py', '_n = json.load', 'G_ = lambda'))
G_ = lambda *q: Polygon(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d))
IV = lambda p: np.linalg.solve(np.array([[M[1][0], M[2][0]], [M[1][1], M[2][1]]]), (p[0] - M[0][0], p[1] - M[0][1]))
R1 = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1))
# ── 둘레 길(그대로): 왕십리로길·마장로·무학로·왕십리로 / 새로 다듬는 남쪽 길(주거동과 상가동 사이) ──
XE, XM = (221.1, -1897.9), (806.1, -1897.3); GE_, GS_ = (225, -2495.6), (220.6, -1828.5); J = {'XE': XE, 'XM': XM}
MJ = [(219.7, -2252.6), (304.9, -2235.2), (686.5, -2157.2), (807.9, -2132.4)]; MH = [(827.8, -2441.3), (807.9, -2132.4), XM, (805.2, -1780.6), (804.3, -1668)]
WL_ = np.vstack([[(-82.7, -1846.1), GS_, (251.4, -1826.7)], bez((251.4, -1826.7), (434.2, -1800), (352.3, -1822.5), 16), bez((434.2, -1800), (553.9, -1766.2), (495.2, -1784.7), 12), bez((553.9, -1766.2), (804.3, -1668), (684.9, -1725), 20), bez((804.3, -1668), (1003.6, -1557.3), (908.3, -1618.6), 12)])
KEEP = [(LineString([GE_, XE]), 10), (LineString([XE, GS_]), 10), (LineString([(121.7, -2272.7), *MJ, (1255.4, -2069.2)]), 17.5), (LineString(MH), 20), (LineString(WL_), 27.5), (LineString([XM, (1213.5, -1837.6)]), 12.5), (LineString([(127.8, -1924.2), XE]), 12.5)]
ROADN = [('센트라스 남쪽길', ['XE', (800, 854), (911, 871), (1069, 873.5), (1250, 873), (1369, 922), (1440, 926), (1530, 893), (1640, 850), (1760, 818), (1900, 818), 'XM'], 15, 5, {0: None, 2: -34.2, 3: -33.8, 4: -33.2, 5: -32.6, 6: -32.0, 7: -31.3, 8: -30.8, 9: -31.0, 10: -31.8, 11: None}, 2)]
exec(cut('layout.py', 'class Road:', 'ROADS = ')); ROADS = [Road(*r) for r in ROADN]
exec(cut('layout.py', 'FALL = 14', '# ── 블록').replace('FALL = 14', 'FALL = 34').replace('for l, h in KEEP], axis=0)', 'for l, h in KEEP[:4] + KEEP[4:5]], axis=0)'))
_in = Polygon([MJ[0], MJ[1], MJ[2], MJ[3], XM, MH[3], MH[4], *[tuple(p) for p in WL_[::-1] if 221 < p[0] < 804], GS_, XE])
BLOCKS = [Polygon(g.exterior).simplify(.12) for g in geoms(_in.difference(unary_union([r.buf() for r in ROADS] + [l.buffer(h) for l, h in KEEP])).buffer(-1.6).buffer(1.6), 200)]
BLK = {k: next(g for g in BLOCKS if g.contains(Point(D(*p)))) for k, p in dict(n=(1300, 600), s=(1300, 990)).items()}; SITE = unary_union(list(BLK.values()))
# ── 왕십리로길 동쪽 상가(126·125·124·123동 아래) ──
EX, EW = 598.9, 647.1; EB = {'H': (58.2, 198.3), 'G': (239.2, 389.6), 'F': (409.2, 548.9), 'E': (618.1, 737.7)}; WK = {'H': '126', 'G': '125', 'F': '124', 'E': '123'}
PROW = [(598.9, 58.2), (598.9, 47), (610, 36.5), (639, 39.5), (647.1, 45), (647.1, 58.2)]      # H동 북쪽 모서리 덩이
# ── 새로 만드는 건물 자리(E) ──
SAMS = (601.4, 707.8, 771.7, 815.8)                       # 삼성교회
SCH = dict(gym=(789.4, 933.5, 160, 249), gar=(969.7, 1089, 132, 204.6), con=(943, 1012, 160, 271), w=(806.7, 905, 283, 345.6), m=(905, 1087.7, 264, 345.6))      # 도선고
CHUR = dict(tw=(1147.5, 1236, 182, 311), cy=(1296, 254, 84))      # 꽃재교회: 높은 몸통, 둥근 유리 몸통(가운데 x, y, 반지름)
# ── 동 자리: morph.py가 스카이뷰에 맞춰 옮긴 GLB의 원점(place.json)과 평면 ──
PL = {k: tuple(v) for k, v in json.load(open(HERE + '/place.json')).items()}; PS = {k: tuple(v) for k, v in json.load(open(HERE + '/place_s.json')).items()}
_fp = HERE + '/foot.json'; FT = json.load(open(_fp)) if os.path.exists(_fp) else {}
if len(FT) < 19:
    from glbio import Glb
    MO = os.environ.get('CE_WORK', '/home/claude/work/e4')
    for k in [*PL, *PS]:
        G = Glb(f'{MO}/{"mo" if k in PL else "so"}/{k}.glb'); T = np.concatenate([P[I].reshape(-1, 3, 3) for n, p, P, I, N, U in G.prims()]).astype(float); f = lambda T: unary_union([p for p in (Polygon(t).buffer(.05) for t in T[:, :, [0, 2]]) if p.area > .3]).buffer(.4).buffer(-.4)
        ly = T[:, :, 1].min(1); FT[k] = {w: [[[round(a, 2), round(b, 2)] for a, b in q.simplify(.15).exterior.coords] for q in geoms(f(t), 8)] for w, t in (('p', T[ly > (14 if k in ('123', '124', '125', '126') else 9)]), ('base', T[ly < 3]))}
    json.dump(FT, open(_fp, 'w'), separators=(',', ':'))
def foot(k, w='p'): c = PL.get(k) or PS[k]; return unary_union([Polygon([(c[0] + S * a, c[1] + S * b) for a, b in r]).buffer(0) for r in FT[k][w]])
if __name__ == '__main__':
    print([round(g.area) for g in BLOCKS]); import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt; f, a = plt.subplots(figsize=(19, 17)); P = lambda g, **k: [a.plot(*np.array([IV(c) for c in q.exterior.coords]).T, **k) for q in geoms(g, .5)]
    for g in BLOCKS: P(g, c='c')
    for r in ROADS: P(r.buf(), c='k', lw=.7); a.plot(*np.array([IV(c) for c in r.line.coords]).T, 'y')
    for l, h in KEEP: P(l.buffer(h), c='gray', lw=.5)
    for k in FT: P(foot(k), c='r'); P(foot(k, 'base'), c='orange', lw=.6); a.text(*IV(PL.get(k) or PS[k]), k)
    a.set_xlim(500, 2080); a.set_ylim(1330, -20); a.set_aspect('equal'); a.grid(alpha=.3); plt.tight_layout(); plt.savefig('/home/claude/work/lay4.jpg', dpi=70)

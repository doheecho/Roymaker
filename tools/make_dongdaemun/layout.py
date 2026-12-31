# 동대문 현대아울렛·평화시장 일대 배치 — 좌표와 높이는 게임 raw. E = 카카오 스카이뷰 캡처(2560px)를 폭 1920으로 줄인 화면 좌표
import json, os, re, base64, gzip, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, box
from shapely.ops import unary_union, substring
from scipy.ndimage import gaussian_filter, map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
M = ((-3124.945, -2748.891), (.686742, .008188), (-.009890, .676616))      # 게임의 청계천로·배오개로·장충단로·을지로 교차점 8곳에 맞춘 식(오차 10 안팎)
S = 1.44                                                  # 이 자리에서는 실제 1m = raw 1.44
def D(x, y): return (M[0][0] + M[1][0] * x + M[2][0] * y, M[0][1] + M[1][1] * x + M[2][1] * y)
def D_(*q): return [D(*p) for p in q]
_i = np.linalg.inv(np.array(M[1:]).T)
def PXY(p): v = _i @ (np.array(p[:2]) - M[0]); return float(v[0]), float(v[1])
OX, OZ = -2500.0, -2330.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['r']).reshape(_n['nz'], _n['nx']); _GS = gaussian_filter(_G, 1.2)
def _smp(A, x, z): return map_coordinates(A, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
outer = lambda x, z: _smp(_G, x, z)                       # 둘레 길·보도는 원래 지형을 그대로 따른다(평지)
nats = lambda x, z: _smp(_GS, x, z)
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bez(a, b, c=None, n=20):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
G_ = lambda *q: Polygon(D_(*q)).buffer(0)
r1_ = lambda p: tuple(float(round(v, 1)) for v in p)
# ── 게임에 있던 마디(raw) ──
# 장충단로·을지로 서쪽 토막은 DDP 블록(tools/make_ddp)이 놓은 선 그대로 쓴다. 골목이 닿는 곳만 같은 곡선 위에서 둘로 나눈다
def cut_(a, c, b, t): l = lambda p, q: tuple(p[i] + (q[i] - p[i]) * t for i in (0, 1)); ac, cb = l(a, c), l(c, b); m = r1_(l(ac, cb)); return m, r1_(ac), r1_(cb)
K13, _c1, _c2 = cut_((-2127.8, -2250.5), (-2098.7, -2301.5), (-2075.3, -2342.8), .27); K43 = r1_((-2409, -2018.3))
J = dict(C5=(-3058.1, -2570.6), C6=(-2009.2, -2597.4), B0=(-2417.3, -2577.5), E5=(-3026.5, -2131.9), DDP=(-2267.5, -1985.2), JA=(-2188.5, -2146.8), JC=(-2026.3, -2421.5), JD=(-2004.2, -2461.6), JE=(-2007.5, -2551.7),
         K13=K13, KP=(-2005.8, -2505.0), K39=r1_(D(598, 966)), K41=(-2516.4, -2043.4), K43=K43, P13=r1_(D(1142, 611)), T13=r1_(D(1028, 592)), Q39=r1_(D(790, 548)), W43=r1_(D(1238, 633)), A43=r1_(D(1156, 795)), N41=r1_(D(1100, 858)), H41=r1_(D(945, 812)), PC=r1_(D(1158, 307)))
JG = ('KP', 'K13', 'JA', 'K39', 'K41', 'K43', 'B0')
# 이름, 마디, 폭, 보도, 차로, 덧붙임
ROADN = [
 ('을지로 1', ['E5', (300, 906), (400, 926), (500, 948), 'K39'], 32, 8, 6, ''), ('을지로 2', ['K39', (700, 993), (800, 1017), 'K41'], 32, 8, 6, ''),
 ('장충단로 6', ['JD', 'KP'], 36, 8, 8, ''), ('장충단로 7', ['KP', 'JE'], 36, 8, 8, ''),
 ('평화시장 뒷길', ['KP', (1592, 318), (1562, 289), (1500, 286), (1400, 292), (1300, 299), 'PC'], 9, 2.2, 2, ''),
 ('동화상가 동쪽길 1', ['PC', (1125, 311), (1126, 400), (1133, 500), 'P13'], 8.6, 2.6, 2, ''),
 ('통일상가길', ['B0', (1016, 295), (1016, 380), (1022, 480), 'T13'], 8, 1.3, 2, ''),
 ('장충단로13길 1', ['Q39', (880, 563), (960, 580), 'T13'], 9.4, 2.6, 2, ''), ('장충단로13길 2', ['T13', 'P13'], 9.4, 2.6, 2, ''), ('장충단로13길 3', ['P13', 'W43'], 9.4, 2.6, 2, ''), ('장충단로13길 4', ['W43', (1300, 646), (1400, 667), 'K13'], 9.4, 2.6, 2, ''),
 ('을지로39길', ['K39', (622, 915), (645, 858), (694, 762), (760, 612), 'Q39'], 14, 4.4, 4, ''), ('을지로39길 끝', ['Q39', (808, 490), (828, 430), (850, 370), (864, 322)], 6.4, .6, 1, ''),
 ('을지로43길 1', ['W43', (1212, 690), (1183, 745), 'A43'], 6.6, 2, 1, 'oneway: -1, '), ('을지로43길 2', ['A43', (1130, 834), 'N41'], 6.6, 2, 1, 'oneway: -1, '), ('을지로43길 3', ['N41', (1082, 930), (1070, 1000), 'K43'], 7, 2.2, 1, 'oneway: -1, '),
 ('apm 남쪽길', ['A43', (1250, 836), (1320, 868), 'JA'], 6.6, 2, 1, 'oneway: 1, '),
 ('을지로41길 1', ['N41', (1050, 838), (1000, 822), 'H41'], 6.4, 1, 1, 'oneway: 1, '), ('을지로41길 2', ['H41', (930, 850), (918, 910), 'K41'], 7, 1.2, 1, 'oneway: 1, ')]
class Road:
    def __init__(s, name, nodes, w, sw, lanes, ex):
        s.name, s.w, s.sw, s.lanes, s.ex = name, w, sw, lanes, ex; N = [np.array(J[n] if isinstance(n, str) else D(*n), float) for n in nodes]; N[-1] = np.round(N[-1], 1)
        if len(N) == 2: s.segs = [(N[0], N[1], None)]
        else:
            m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; s.segs = [tuple(np.round(q, 1) for q in (m[i], m[i + 1], N[i + 1])) for i in range(len(m) - 1)]
        s.line = LineString(np.vstack([bez(*g, 12)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
class Given(Road):                                       # 이미 정해진 토막들(끝, 끝, 굽는 점)
    def __init__(s, name, segs, w, sw, keep=True): s.name, s.w, s.sw, s.lanes, s.ex, s.keep = name, w, sw, 8, '', keep; s.segs = [tuple(None if q is None else np.array(q, float) for q in g) for g in segs]; s.line = LineString(np.vstack([bez(*g, 12)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
_A, _B = (-2127.8, -2250.5), (-2075.3, -2342.8)
GIVEN = [Given('장충단로 1', [(J['DDP'], J['JA'], (-2220, -2094)), (J['JA'], _A, (-2157, -2199.5))], 48, 8), Given('장충단로 2', [(_A, K13, _c1)], 48, 8, False), Given('장충단로 3', [(K13, _B, _c2)], 48, 8, False), Given('장충단로 4', [(_B, J['JC'], (-2052, -2384)), (J['JC'], J['JD'], None)], 48, 8), Given('을지로 3', [(J['K41'], K43, None)], 32, 8, False), Given('을지로 4', [(K43, J['DDP'], None)], 32, 8, False)]
ROADS = GIVEN + [Road(*r) for r in ROADN]; RD = {r.name: r for r in ROADS}
# 그대로 두는 길: 청계천로 남쪽(보도 5.6), 배오개로·동호로
KEEP = [(LineString(np.vstack([bez((-3058.1, -2570.6), (-2932.2, -2574.2), (-2997.7, -2574.6)), [(-2804.1, -2575.3), (-2675.6, -2575.8), (-2547.6, -2575.4)], bez((-2547.6, -2575.4), (-2417.3, -2577.5), (-2482.4, -2573.9)), [(-2314.3, -2584.1), (-2211.9, -2590.9), (-2110.3, -2596.7)], bez((-2110.3, -2596.7), (-2009.2, -2597.4), (-2060.5, -2598.7))])), 13.6),
        (LineString([(-3058.1, -2570.6), (-3040.7, -2328.8), (-3026.5, -2131.9)]), 21.0)]
_all = Polygon(list(KEEP[0][0].coords) + [tuple(p) for n in (7, 6, 4, 3, 2, 1) for p in list(RD[f'장충단로 {n}'].line.coords)[::-1]] + [tuple(p) for n in range(4, 0, -1) for p in list(RD[f'을지로 {n}'].line.coords)[::-1]] + list(KEEP[1][0].coords)[::-1]).buffer(0)
_cut = unary_union([r.buf() for r in ROADS] + [l.buffer(h) for l, h in KEEP])
BLOCKS = [Polygon(g.exterior).simplify(.1) for g in geoms(_all.difference(_cut).buffer(-.5).buffer(.5), 60)]
_pt = dict(pw=(600, 283), pe=(1300, 275), tong=(930, 450), dong=(1070, 450), plaza=(1250, 450), med=(840, 700), park=(400, 700), apm=(1290, 740), good=(1200, 920), star=(980, 950), scan=(1080, 720))
BLK = {k: min(BLOCKS, key=lambda g: g.distance(Point(D(*p)))) for k, p in _pt.items()}
_rest = [g for g in BLOCKS if not any(g.equals(q) for q in BLK.values())]
for g in _rest: k = min(BLK, key=lambda k: BLK[k].distance(g)); BLK[k] = unary_union([BLK[k], g])
SITE = unary_union(list(BLK.values()))
if __name__ == '__main__':
    print(len(BLOCKS), {k: (round(g.area), [round(v) for v in PXY(g.centroid.coords[0])]) for k, g in BLK.items()}, 'rest', len(_rest), 'ids', len({id(g) for g in BLK.values()}))
    from PIL import Image, ImageDraw
    im = Image.open('/home/claude/w/ph/sat.png').resize((1920, 1200)); d = ImageDraw.Draw(im)
    for r in ROADS: [d.line([PXY(p) for p in q.exterior.coords], fill=(255, 220, 0)) for q in geoms(r.buf())]; [d.line([PXY(p) for p in q.exterior.coords], fill=(255, 60, 60)) for q in geoms(r.line.buffer(r.w / 2, cap_style=2))]
    for k, g in BLK.items(): [d.line([PXY(p) for p in q.exterior.coords], fill=(0, 255, 255), width=2) for q in geoms(g)]; d.text(PXY(g.centroid.coords[0]), k, fill=(255, 255, 255))
    im.crop((80, 200, 1700, 1140)).save('/home/claude/w/r/lay.jpg', quality=90)

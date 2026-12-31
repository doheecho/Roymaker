# 신당현대아파트 배치 — 좌표는 게임 raw, 높이도 raw(우리집 = 0). px = 드라이브의 카카오 스카이뷰(px.py)
import json, os, re, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union
from shapely import affinity
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates
from px import D, D_, M
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56; OX, OZ = -350.0, -860.0
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['o']).reshape(_n['nz'], _n['nx']); _GS = gaussian_filter(_G, 1.6)
def _smp(A, x, z): return map_coordinates(A, [(np.atleast_1d(np.asarray(z, float)) - _n['z0']) / _n['c'], (np.atleast_1d(np.asarray(x, float)) - _n['x0']) / _n['c']], order=1, mode='nearest')
nat = lambda x, z: _smp(_G, x, z)
nats = lambda x, z: _smp(_GS, x, z)
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def bez(a, b, c=None, n=20):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
sm = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
G_ = lambda *q: Polygon(D_(*q)); BX = lambda a, b, c, d: G_((a, c), (b, c), (b, d), (a, d)); L_ = lambda *q: LineString(D_(*q))
r1_ = lambda p: tuple(float(round(v, 1)) for v in p); rd_ = lambda *p: r1_(D(*p))
# ── 그대로 두는 길: 하이베르가 만든 현대아파트 앞길·꿈누리공원 아랫길(높이까지), 난계로, 청구로, 다산로36길 북쪽 ──
HVR = json.load(open(os.path.join(HERE, 'hv_roads.json')))
_P0 = r1_((-572.1 - 212 * .394946 , -889.7 - 212 * .394946 * 486.1 / 511.2)); NC = (-1083.3, -1375.8)
OUTER = [(NC, _P0, None, 17.5), ((-714.7, -614.3), (-737.7, -804.3), (-749.3, -709.6), 19.5), ((-737.7, -804.3), (-787.7, -915.3), (-739.1, -908), 19.5), ((-641.2, -469), (-714.7, -614.3), (-691.8, -537.2), 19.5), ((-54.1, -1005.7), (-50.9, -887.2), (-49.7, -948.9), 22.5)]
KEEP = [(LineString(bez(a, b, c, 24)), h) for a, b, c, h in OUTER] + [(LineString([p[:2] for p in v['p']]), v['w'] / 2 + v['sw']) for v in HVR.values()]
KH = [(LineString([p[:2] for p in v['p']]), v['w'] / 2 + v['sw'], np.array([p[2] for p in v['p']])) for v in HVR.values()]
_n0 = nat
def nat(x, z):                                          # 원래 지형 + 하이베르 길 폭 안은 그 길 높이
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); o = _n0(x, z); P = shapely.points(x, z)
    for l, w, h in KH: d = shapely.distance(l, P); k = np.clip(1 - (d - w - .4) / 2.5, 0, 1); v = np.interp(shapely.line_locate_point(l, P) / l.length, np.linspace(0, 1, len(h)), h); o = o + (v - o) * k
    return o
nats = nat
_e = [tuple(p) for p in HVR['현대아파트 앞길']['ends']]
J = dict(WE=_e[-1], GT=min(_e, key=lambda p: hypot(p[0] - D(1366, 0)[0], p[1] - D(0, 188)[1])), Q=tuple(HVR['꿈누리공원 아랫길']['ends'][-1]), P0=_P0, KK=(-714.7, -614.3), WG=rd_(226, 588), WJ=rd_(368, 512), SW=rd_(402, 694))
# ── 길: 이름, 마디(px 또는 J), 폭, 보도, 높이 {마디 번호: 높이}, 차로, 덧붙임 ──
ROADN = [
 ('신당현대 서쪽길', ['WE', (357, 392), (361, 450), 'WJ'], 9.6, 1.6, {0: -17.2, 2: -19.0, 3: -19.8}, 2, ''),
 ('신당현대 서쪽길 남', ['WJ', (372, 580), (378, 640), (386, 676), 'SW'], 9.6, 1.6, {0: -19.8, 1: -19.4, 3: -18.4, 4: -17.6}, 2, ''),
 ('신당현대 서문길', ['WJ', (330, 535), (285, 561), 'WG'], 10.4, 2.0, {0: -19.8, 1: -20.6, 3: -23.4}, 2, ''),
 ('신당현대 남서길', ['SW', (430, 709), (465, 727), (505, 762), (547, 800), (592, 846), (622, 878), (648, 891), (700, 888), (800, 880), (900, 872), (985, 865), (1010, 851), (1045, 812), (1075, 799), (1110, 793), (1142, 776), (1170, 748), (1198, 700), (1238, 622), (1275, 568), (1310, 520), (1337, 476), (1348, 410), (1353, 340), (1358, 260), 'GT'], 10.4, .9, {0: -17.6, 2: -14.6, 4: -8.0, 6: -4.7, 7: -4.2, 9: -2.0, 10: -.6, 11: -.3, 14: -.1, 17: 0, 19: .5, 21: 1.0, 23: .3, 24: -1.4, 25: -3.4, 26: None}, 2, ''),
 ('다산로36길', ['P0', (120, 476), (175, 530), 'WG'], 11, 3.4, {0: None, 1: -25.4, 3: -23.4}, 2, ''),
 ('다산로36길 언덕', ['WG', (262, 614), (302, 650), (334, 686), (356, 720), (384, 768), (404, 822), (412, 870), (402, 910), (372, 938), (332, 951), (280, 950), (230, 945), (190, 955), (166, 984), (153, 1030), (150, 1070), (152, 1130), (150, 1195), (132, 1250), (70, 1276), (0, 1286), (-48, 1304), 'KK'], 11, 3.0, {0: -23.4, 2: -22.9, 4: -22.4, 7: -20.4, 10: -17.6, 14: -14.6, 16: -13.2, 19: -11.6, 23: None}, 2, ''),
 ('다산로36다길', ['Q', (222, 398), (248, 450), rd_(268, 502)], 7, .9, {0: -28.4, 3: -23.6}, 2, 'kind: "school", ')]
class Road:
    def __init__(s, name, nodes, w, sw, H, lanes, ex):
        s.name, s.w, s.sw, s.lanes, s.ex = name, w, sw, lanes, ex; nodes = [('' , n) if isinstance(n, tuple) and n in J.values() else n for n in nodes]
        s.nodes = nodes; N = [np.array(J[n] if isinstance(n, str) else (n if i in (0, len(nodes) - 1) else D(*n)), float) for i, n in enumerate([n[1] if n[0] == '' else n for n in nodes])]; m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]
        s.segs = [tuple(np.round(q, 1) for q in (m[i], m[i + 1], N[i + 1])) for i in range(len(m) - 1)]
        s.line = LineString(np.vstack([bez(*g, 12)[(0 if i == 0 else 1):] for i, g in enumerate(s.segs)])); s.L = s.line.length
        d = [s.line.project(Point(N[k])) for k in H]; d[0] = 0; d[-1] = s.L if len(N) - 1 in H else d[-1]; s.f = PchipInterpolator(d, [float(nats(*N[k])[0]) if v is None else v for k, v in H.items()])
    def h(s, x, z): return s.f(np.clip(shapely.line_locate_point(s.line, shapely.points(x, z)), 0, s.L))
    def buf(s, m=0): return s.line.buffer(s.w / 2 + s.sw + m)
ROADS = [Road(*r) for r in ROADN]; RD = {r.name: r for r in ROADS}; R_S, R_W, R36, R36B = RD['신당현대 남서길'], RD['신당현대 서쪽길'], RD['다산로36길'], RD['다산로36길 언덕']
FALL = 12
def blend(x, z):                                        # 부지 밖 땅: (높이, 비중). 새 길 폭은 길 높이, 멀어지면 원래 지형
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); P = shapely.points(x, z); n = nat(x, z); dk = np.min([shapely.distance(l, P) - h for l, h in KEEP], axis=0); num = den = 0; d0 = np.full(x.shape, 1e9)
    for r in ROADS: q = shapely.distance(r.line, P); d = np.maximum(0, q - r.w / 2 - r.sw); w = (1 / (np.minimum(1, q / (r.w / 2 + r.sw)) + d + .2)) ** 3; num = num + w * r.h(x, z); den = den + w; d0 = np.minimum(d0, d)
    w = sm(1 - (d0 - 1.5) / FALL) * sm(dk / 9); return n + (num / den - n) * w, w
def road_ow(x, z): H, W = blend(x, z); n = nat(x, z); return np.where(W > .02, n + (H - n) / np.maximum(W, .02), H), np.where(W > .02, W, 0)
def outer(x, z): return blend(x, z)[0]
# ── 부지 ── in: 순환길 안, sg: 현대종합상가 블록, wb: 경로당 블록, hill: 모노레일 비탈·금호중·숲, pru: 신당푸르지오, ew: 동쪽길 옆 옹벽 띠
def _load(f): s = open(ROOT + f, encoding='utf8').read(); return json.loads(s[s.index('= ') + 2:].strip().rstrip(';'))
_k = _load('kukdong_ground_data.js'); KUK = Polygon([(_k['fit'][0] + _k['fit'][2] * t, _k['fit'][1] + _k['fit'][2] * u) for t, u in _k['edge']]).buffer(0)
import gzip, base64
_kt, _ks, _kq, _kc, _kr = _k['i']; _KJ = np.cumsum(np.frombuffer(gzip.decompress(base64.b64decode(_k['J'])), '<i2').reshape(_kr, _kc).astype(np.int64), 1) / 100
def kukf(x, z): x, z = np.atleast_1d(x), np.atleast_1d(z); f = _k['fit']; return map_coordinates(_KJ, [((np.asarray(z, float) - f[1]) / f[2] - _ks) / _kq, ((np.asarray(x, float) - f[0]) / f[2] - _kt) / _kq], order=1, mode='nearest') + .45
_hv = _load('hyver_ground_data.js'); HVE = unary_union([Polygon([(_hv['fit'][0] + 1.56 * t, _hv['fit'][1] + 1.56 * u) for t, u in r]).buffer(0) for r in [_hv['edge']] + _hv['rings']])
_all = G_((190, 300), (560, 60), (1545, 60), (1545, 210), (1440, 215), (1400, 420), (1290, 600), (1190, 800), (1180, 1105), (1040, 1130), (900, 1185), (700, 1290), (640, 1410), (420, 1425), (240, 1455), (-20, 1490), (-190, 1330), (-190, 660), (0, 480)).buffer(0).difference(G_((-60, 280), (205, 280), (228, 398), (276, 512), (262, 530), (216, 566), (60, 432)))      # 36다길 서쪽 주택가는 그대로 둔다
DHZ = Polygon(json.load(open(os.path.join(HERE, '../make_daehyun/zone.json')))).buffer(0)      # 대현산배수지공원·모노레일 자리는 make_daehyun이 만든다
_cut = unary_union([DHZ.buffer(.05)] + [r.buf() for r in ROADS] + [l.buffer(h) for l, h in KEEP] + [KUK.buffer(.03), HVE.buffer(.03)])
BLOCKS = [Polygon(g.exterior).simplify(.1) for g in geoms(_all.difference(_cut).buffer(-.15).buffer(.15), 12)]
_pt = dict(yd=(620, 520), sg=(300, 420), wb=(330, 610), hill=(300, 1000), pru=(130, 830)); BLK = {k: next(g for g in BLOCKS if g.contains(Point(D(*p)))) for k, p in _pt.items()}
HL0 = BLK['hill']; BLK['hill'] = unary_union([HL0, BLK['wb']])      # 경로당 블록은 원래 산비탈과 한 덩이였는데 모노레일 승강장 때문에 떨어졌다
EW = [g for g in BLOCKS if not any(g.equals(q) or q.contains(g.representative_point()) for q in BLK.values()) and g.distance(R_S.line) < 7 and g.distance(KUK) < .5]; GB = [g for g in BLOCKS if not any(g.equals(q) or q.contains(g.representative_point()) for q in BLK.values()) and g not in EW and 1395 < (g.centroid.x - M[0][0]) / M[1][0] < 1545 and g.centroid.y < D(0, 235)[1]]; SITE = unary_union([g for k, g in BLK.items() if k != 'pru'] + EW + GB)      # 신당푸르지오(pru)는 ../make_prugio가 만든다
# ── 동 자리: 스카이뷰 지붕 네모 (x0, x1, y0, y1 px), adj.json = [회전, 배율, dx, dz(px)] ──
BB = {'1': (418, 485, 432, 640), '2': (514, 742, 345, 434), '3': (711, 932, 183, 263), '4': (1028, 1234, 191, 263), '5': (1038, 1333, 257, 501), '6': (946, 1019, 263, 451), '7': (734, 956, 412, 592), '8': (547, 755, 611, 683), '9': (623, 1000, 764, 866), '10': (975, 1167, 562, 756), 'sg': (257, 346, 337, 498)}
ADJ = json.load(open(os.path.join(HERE, 'adj.json'))) if os.path.exists(os.path.join(HERE, 'adj.json')) else {}
_fp = os.path.join(HERE, 'foot.json'); FT = json.load(open(_fp)) if os.path.exists(_fp) else {}
def _foot(k):
    import trimesh; s = trimesh.load(f'/home/claude/work/hd/warp/{k}.glb'); A = np.concatenate([g.triangles for g in s.dump() if hasattr(g, 'triangles')]); f = lambda T: unary_union([p for p in (Polygon(t).buffer(.05) for t in T[:, :, [0, 2]]) if p.area > .3]).buffer(.4).buffer(-.4)
    w = lambda T: unary_union([LineString(t[[0, 1, 2, 0]][:, [0, 2]]).buffer(.08) for t in T]); lv = A[(A[:, :, 1].min(1) < 6) & (A[:, :, 1].max(1) > 6)]      # 6m 높이에서 자른 외벽
    r = lambda g, a: [[[round(a_, 2), round(b_, 2)] for a_, b_ in Polygon(q.exterior).simplify(.15).exterior.coords] for q in geoms(g, a)]
    return dict(p=r(f(A[A[:, :, 1].min(1) > (28 if k != 'sg' else 13)]), 8), base=r(unary_union([Polygon(q.exterior) for q in geoms(w(lv).buffer(.5).buffer(-.5), 8)]), 8))
for k in BB:
    if k not in FT: FT[k] = _foot(k)
json.dump(FT, open(_fp, 'w'), separators=(',', ':'))
def turn(p, r): r = radians(r); return (p[0] * cos(r) + p[1] * sin(r), -p[0] * sin(r) + p[1] * cos(r))      # 게임 rotationDeg와 같은 방향
WARP = json.load(open(os.path.join(HERE, 'warp.json')))      # 동마다 늘인 값과 GLB 원점 자리(px)
PL = {k: r1_(D(*WARP[k]['at'])) for k in BB}; ROT = {k: 0 for k in BB}; SC = {k: 1.0 for k in BB}
def foot(k, w='p'): return unary_union([Polygon([(PL[k][0] + S * SC[k] * a, PL[k][1] + S * SC[k] * b) for a, b in (turn(p, ROT[k]) for p in r)]).buffer(0) for r in FT[k][w]])

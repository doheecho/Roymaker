# 서울시립대학교 배치. 로컬 m: x 동, z 남, 원점 = (37.5838, 127.0588). raw = 로컬 × 1.56 + (OX, OZ), 로컬 y 0 = raw −40. 자리는 브이월드(tools/basemap.py)
# 건물 밑동·길·연못은 osm.json(© OpenStreetMap 기여자, ODbL). 지붕 갈래·바닥 무늬·운동장은 카카오 스카이뷰 화면 px(A~H)에서 읽었다
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); sys.path.insert(0, os.path.join(HERE, '..'))
from basemap import latlon
from kit import *
from scipy.ndimage import map_coordinates
from shapely.ops import unary_union as U_
S = 1.56; OX, OZ = (round(v, 2) for v in latlon(37.5838, 127.0588)); OY = -40.
OSM = {int(k): v for k, v in json.load(open(os.path.join(HERE, 'osm.json'), encoding='utf8')).items()}
# 공개 지도 윤곽이 브이월드 영상과 4 m 넘게 다른 것은 영상에서 다시 읽은 값으로 바꾼다(2027-01-02, 맵 에디터 배경에 겹쳐 잼)
def _mv(i, f): OSM[i]['m'] = [list(f(*p)) for p in OSM[i]['m']]
SCI = (-5.5, 1.6); HUM = (6.3, -6.0)
_mv(627291866, lambda x, z: (x + SCI[0], z + SCI[1])); _mv(224704817, lambda x, z: (x + HUM[0], z + HUM[1]))                 # 과학기술관 · 국제도시과학대학원
OSM[224704996]['m'] = [list(p) for p in Polygon([(x + HUM[0], z + HUM[1]) for x, z in OSM[224704996]['m']]).difference(U_([shapely.box(150, -60, 240, -12.2), shapely.box(211.3, -60, 240, -4.8)])).exterior.coords]   # 인문학관
_mv(989256435, lambda x, z: (x, z + 5.2) if z > 93 else (x + .6, z + 3.2))                                                  # 정보기술관
OSM[495622929]['m'] = [[313.1, 21.7], [352.3, 33.8], [341.5, 66.6], [302.5, 53.9], [313.1, 21.7]]                           # 음악관
_r = OSM[224705979]['m']; _a = next(k for k, p in enumerate(_r) if p == [31.7, 117.7]); _b = next(k for k, p in enumerate(_r) if p == [224.67, 9.73])
RING2 = [[108.6, 122.2], [122., 122.6], [133.1, 123.3], [169.3, 123.4], [191.1, 123.8], [202., 123.6], [207., 122.6], [210.6, 120.3], [213.6, 115.6], [215.2, 109.3], [215.4, 94.8], [216.3, 71.6], [216.9, 60.3], [219.1, 49.], [220.8, 42.3], [223.7, 34.4], [225., 19.7], [225.6, 9.7]]   # 정보기술관 앞 좁은 일방통행
OSM[224705979]['m'] = _r[:_a] + [[31.7, 115.5], [85.95, 121.6]] + RING2 + _r[_b + 1:]
PG = lambda P: Polygon(P).buffer(0)
O = lambda i: PG(OSM[i]['m'])
L_ = lambda i: [tuple(p) for p in OSM[i]['m']]
K = .2114; fr = lambda cx, cz: lambda *q: [(cx + (x - 605.5) * K, cz + (y - 454) * K) for x, y in q]           # 스카이뷰 한 장(1211×908) = 256 × 192 m
fA, fB, fC, fD, fE, fF, fG, fH = fr(-210, -200), fr(-240, -40), fr(-240, 110), fr(0, -130), fr(0, 40), fr(190, -60), fr(190, 90), fr(370, -80)
def bx(f, x0, x1, y0, y1): a, b = f((x0, y0), (x1, y1)); return shapely.box(a[0], a[1], b[0], b[1])
B_ = shapely.box; U = unary_union
CAMP = PG(OSM[1012785889]['m'])
SITE = CAMP.intersection(B_(-360, -300, 468, 214)).union(PG([(-352, 20), (-330, 22), (-330, 60), (-352, 52)])).buffer(-1).buffer(1.5, join_style=2).simplify(.25)
SITE = Polygon(max(geoms(SITE), key=lambda g: g.area).exterior)
# ── 만들기 전 땅(로컬 m) ──
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _N = gaussian_filter((np.array(_n['s']).reshape(_n['nz'], _n['nx']) - OY) / S, 1.2)
GX0, GZ0, GC, GR = -420, -320, 980, 620                       # 1 m 격자
_x, _z = np.meshgrid(GX0 + np.arange(GC), GZ0 + np.arange(GR)); NAT = map_coordinates(_N, [(_z * S + OZ - _n['z0']) / _n['c'], (_x * S + OX - _n['x0']) / _n['c']], order=1, mode='nearest')
PTS = shapely.points(_x.astype(float), _z.astype(float))
def bil(G, x, z): i, j = min(max(x - GX0, 0), GC - 1.001), min(max(z - GZ0, 0), GR - 1.001); a, b = int(i), int(j); f, g = i - a, j - b; return float((G[b, a] * (1 - f) + G[b, a + 1] * f) * (1 - g) + (G[b + 1, a] * (1 - f) + G[b + 1, a + 1] * f) * g)
nat = lambda x, z: bil(NAT, x, z)
sst = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
GND = NAT.copy()
def rail(P, hw, bl):                                          # 길: P = (x, z, 높이 | None=원래 땅). 폭 hw 안은 그 높이, bl m에 걸쳐 둘레 땅으로
    L = LineString([p[:2] for p in P]); s = [L.project(Point(p[:2])) for p in P]; h = [nat(p[0], p[1]) if p[2] is None else p[2] for p in P]; near = shapely.dwithin(L, PTS, hw + bl)
    d = shapely.distance(L, PTS[near]); t = shapely.line_locate_point(L, PTS[near]); H_ = np.interp(t, s, h); w = sst((hw + bl - d) / bl); GND[near] = GND[near] + (H_ - GND[near]) * w
def pad(g, h, bl): near = shapely.dwithin(g, PTS, bl); d = shapely.distance(g, PTS[near]); w = sst(1 - d / bl); GND[near] = GND[near] + (h - GND[near]) * w
NORTH = [(-130, -58, None), (-129, -74, 7.9), (-131, -104, 5.7), (-133, -136, 4.1), (-133, -184, 3.9), (-136, -232, 3.9)]
pad(B_(-127, -228, -97, -147), 4.1, 7)                        # 과학기술관
rail([(-133, -134, 4.1), (-110, -138, 4.4), (-89, -140, 5.1), (-64, -140, 6.2), (-17, -143, 6.9), (30, -146, None)], 4.5, 7); rail(NORTH, 5, 6)
rail([(-243, 4, None), (-247, -30, 11.6), (-248, -61, 10.2), (-250, -96, 8.3)], 5, 7)                                   # 100주년기념관 옆길
rail([(-298, 53, None), (-284, 76, 12.6), (-262, 118, 10.6), (-240, 135, 9.4), (-200, 131, 8.9), (-130, 137, 8.2), (-109, 140, 7.9), (-80, 131, 7.7), (-62, 108, None)], 4.2, 7)   # 법학관 앞길
pad(O(224704349).buffer(6), 12.2, 9); pad(O(224705272).buffer(4), 12.2, 7); pad(O(224705114).buffer(3), 11.2, 7); pad(PG([(-292, 20), (-230, -2), (-228, 60), (-262, 66)]), 12.9, 10)
pad(O(224703878).buffer(8), 14.0, 14); pad(O(495622929).buffer(5), 10.6, 9); pad(O(224704568).buffer(3.5), 9.3, 7); pad(PG([(306, -60), (335, -75), (395, -130), (380, -30), (325, -35)]), 14.6, 16)
for i in (224703879, 224705104, 224705166, 224705116, 224704817, 224704996, 224703876, 224703877, 224704430, 989256435, 224703949, 1223148949, 224705102, 224704348, 224705607): g = O(i); c = g.centroid; pad(g.buffer(1.5), float(np.median(NAT[shapely.contains_xy(g, _x, _z)])), 8)
GND = gaussian_filter(GND, .8)
GS = 3; G3 = GND[::GS, ::GS].copy()                             # 바닥 면은 3 m 칸으로 깐다. 걷는 높이도 같은 칸에서 읽어야 발이 뜨지 않는다
def H0(x, z): i, j = min(max((x - GX0) / GS, 0), G3.shape[1] - 1.001), min(max((z - GZ0) / GS, 0), G3.shape[0] - 1.001); a, b = int(i), int(j); f, g = i - a, j - b; return float((G3[b, a] * (1 - f) + G3[b, a + 1] * f) * (1 - g) + (G3[b + 1, a] * (1 - f) + G3[b + 1, a + 1] * f) * g)
# ── 가장자리가 곧게 떨어지는 단: (이름, 모양, 높이 함수, 벽 무늬) ──
FIELD = U([PG(fA((473, 200), (905, 200), (913, 330), (936, 370), (943, 865), (560, 865), (560, 905), (455, 905), (455, 870), (490, 860), (485, 400), (478, 350))), bx(fB, 595, 921, 104, 236)]).buffer(.3).buffer(-.3)
COURT = PG(fA((396, 642), (482, 642), (489, 862), (403, 868))).difference(FIELD); COURT2 = U([PG(fF((622, 30), (778, 22), (790, 182), (628, 192))), PG(fF((760, 184), (852, 180), (880, 340), (772, 350)))])
BONP = PG([(-123.6, -131.5), (-61.5, -131.5), (-61.5, -72), (-88, -62.5), (-104, -66), (-118, -80), (-123.2, -96)])
RAMPW = PG([(-256, -97), (-243.6, -97), (-243.6, -122), (-256, -122)]).intersection(B_(-400, -400, 400, 400))
PADS = [('운동장', FIELD, lambda x, z: 9.0, 'rock'), ('테니스장', COURT, lambda x, z: 8.7, 'conc'), ('테니스장2', COURT2, lambda x, z: 11.2, 'brickR'), ('본부', BONP, lambda x, z: max(7.9, nat(x, z)) if z > -90 else 7.9, 'rock')]
PADS = [(n, g, f, m) for n, g, f, m in PADS]; _pp = [(shapely.prepared.prep(g), f) for _, g, f, _ in PADS]
def H(x, z):                                                  # 걷는 바닥 높이
    p = Point(x, z)
    for g, f in _pp:
        if g.contains(p): return f(x, z)
    return H0(x, z)
PADU = U([p[1] for p in PADS])

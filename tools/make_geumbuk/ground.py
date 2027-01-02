# 금북초 블록 땅 높이(raw, 우리집 = 0) — F 걷는 바닥, G 땅 메시. 옛 높이는 이동장으로 옮기고, 구역 E 안은 새 길에 맞춰 다시 만든다
import os, re, gzip, base64, json, numpy as np, shapely
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import minimum_filter, map_coordinates
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from math import *
from layout import *
HERE = os.path.dirname(os.path.abspath(__file__))
def load(p):
    s = open(p, encoding='utf8').read(); o = json.loads(re.search(r'"o": (\[[^\]]+\])', s)[1]); r = {}
    for k in 'GF': d = np.frombuffer(gzip.decompress(base64.b64decode(re.search(rf'"{k}": "([^"]+)"', s)[1])), '<i2').reshape(o[4], o[3]).astype(np.int32); r[k] = np.cumsum(d, 1).astype(np.int16) / 100.
    r['edge'] = json.loads(re.search(r'"edge": (\[\[.*?\]\])', s)[1]); r['o'] = o; return r
OLDG = load(os.path.join(HERE, 'old_ground.js.txt')); X0, Z0, _, NC, NR = [int(v) for v in OLDG['o']]
gx, gz = np.meshgrid(X0 + np.arange(NC), Z0 + np.arange(NR)); GP = np.c_[gx.ravel(), gz.ravel()].astype(float)
def samp(K, x, z): x, z = np.asarray(x, float), np.asarray(z, float); return map_coordinates(K, [np.atleast_1d(z) - Z0, np.atleast_1d(x) - X0], order=1, mode='nearest').reshape(x.shape)
_edge = [(tuple(p)) for p in OLDG['edge']]
EDGE = [(62.3, -227), (62.3, FRONT), (-100, FRONT), (-141, FRONT), (-141, -227)] + [p for p in _edge if p not in ((62, -227), (-17, -227), (-97, -227))]
BLOCK = Polygon(EDGE)
def _carry():
    f = os.path.join('/tmp', 'gb_carry.npy')
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(os.path.join(HERE, 'layout.py')): return np.load(f)
    a, b = np.meshgrid(np.arange(X0, X0 + NC - 1, .5), np.arange(Z0, Z0 + NR - 1, .5)); m = shapely.contains_xy(Polygon(_edge).buffer(6), a, b); P = np.c_[a[m], b[m]]; q = fwd(P); F = LinearNDInterpolator(q, samp(OLDG['F'], P[:, 0], P[:, 1]))(GP).reshape(NR, NC); F = np.where(np.isnan(F), OLDG['F'], F); np.save(f, F); return F
FC = _carry()
def prof(L, hs, x, z):                                    # 선 위 가장 가까운 자리의 높이
    l = LineString(L); d = [l.project(Point(p)) for p in L]; s = shapely.line_locate_point(l, shapely.points(np.c_[np.ravel(x), np.ravel(z)])); return np.interp(s, d, hs).reshape(np.shape(x))
H1 = [11.0, 11.05, 11.25, 11.4, 11.55, 11.75, 11.95, 12.2, 12.45, 12.6, 12.7, 12.8, 12.7, 12.45, 12.1, 11.5, 11.0, 10.5, 9.9, 9.2, 8.4, 7.5, 6.4, 5.5]
H3 = [12.3, 10.7, 8.2, 4.8, 2.0, -1.5, -2.5, -2.6, -2.8, -3.1, -3.4, -3.5, -3.6, -3.7, -3.8, -4.1]
H5 = [6.4, 5.0, 2.9, -.3, -1.7, -3.0, -5.0, -7.1, -8.8, -9.4, -9.3, -7.2, -4.1, .9, 5.4]
H5M = [-2.5, -2.7, -2.85, -3.0]
AL1 = [(-11.5, -563), (-11, -545), (-9.8, -500), (-9.2, -486)]; AL2 = [(10.3, -563), (9.6, -540), (11, -500), (11.5, -487)]      # 북쪽 골목 둘
HA1, HA2 = [7.3, 8.9, 9.9, 9.7], [4.9, 6.3, 8.2, 8.6]
STEP1 = [(-62.5, -359), (-55, -358), (-48, -357), (-42, -353.7), (-35, -352.1), (-28, -350.9)]; HS1 = [12.4, 11.2, 9.9, 8.4, 7.4, 6.4]      # 12번지와 12-1번지 사이 계단 골목
STEP2 = [(-70.3, -333.6), (-76, -336.6), (-82.5, -340), (-88, -333), (-93, -322)]; HS2 = [12.4, 14.9, 17.6, 17.8, 17.9]      # 9-1 옆 긴 돌계단
LOT = Polygon([(-133.5, -300), (-81, -297), (-80.6, -262), (-80.6, -258.5), (-123, -258.5), (-126, FRONT + 2), (-137, FRONT + 2), (-134.5, -262)])
H_LOT = lambda x, z: np.interp(z, [-262, FRONT], [16.2, 18.2])
FRONT_H = [[-139, 18.84], [-131, 18.24], [-123, 17.64], [-115, 16.83], [-107, 15.97], [-99, 15.08], [-91, 14.17], [-83, 13.25], [-75, 12.33], [-67, 11.05], [-59, 9.88], [-51, 9.43], [-43, 8.18], [-35, 6.89], [-27, 5.59], [-19, 4.29], [-11, 2.99], [-3, 1.69], [5, 0.5], [13, -0.72], [21, -1.86], [29, -2.26], [37, -2.58], [45, -2.85], [53, -3.09], [61, -3.32], [61, -3.32]]      # 행당로 북쪽 보도 끝의 높이(게임에서 잰 값: x, 높이) — 블록 앞턱이 생기지 않게 여기에 맞춘다
EE = [(-1, -571.9), (8, -569), (17, -566), (25, -549), (36, -524), (41, -508), (49, -492)]; HEE = [5.9, 5.0, 4.7, 5.1, 5.7, 6.2, 6.5]      # 난계로 쪽 둘레
H_NB = [float(samp(FC, x, z)) for x, z in NB[:3]] + [14.4, 9.0, 6.2, 2.9]      # 북문길: 난계로 보도(x≈0, 5.2)로 이어지게 내려간다
def solve():
    m = shapely.contains_xy(E, gx, gz); H = FC.copy(); fix = ~m; w = np.hypot(*np.gradient(np.zeros_like(H)))
    front = lambda x: np.interp(x, [v[0] for v in FRONT_H], [v[1] for v in FRONT_H])
    def put(mask, v): H[mask] = v[mask]; fix[mask] = True
    near = lambda L, d: shapely.contains_xy(LineString(L).buffer(d, cap_style=2), gx, gz) & m
    k = m & (gz <= FRONT + 2.2) & (gz >= FRONT - 1.5); k = m & (gz >= FRONT - 2.5); put(k, front(gx.astype(float)))
    put(shapely.contains_xy(LOT, gx, gz) & m, H_LOT(gx, gz))
    for L, hs, d in (([(-79.3, -258.6), (-79.1, -280)], [11.35, 11.6], 1.3), (EE, HEE, 2.4), (AL1, HA1, 2.6), (AL2, HA2, 2.2), (STEP1, HS1, 1.3), (STEP2, HS2, 2.0), (R5, H5, 4.4), (R5M, H5M, 4), (R3, H3, 4), (R1[1:-1], H1[1:-1], 7.2)): put(near(L, d), prof(L, hs, gx, gz))
    idx = -np.ones_like(H, int); u = ~fix; n = u.sum(); idx[u] = np.arange(n); r, c = np.where(u); I, J, V, b = [], [], [], np.zeros(n); I.append(np.arange(n)); J.append(np.arange(n)); V.append(np.full(n, 4.))
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)): q = idx[r + dr, c + dc]; s = q >= 0; I.append(np.arange(n)[s]); J.append(q[s]); V.append(np.full(s.sum(), -1.)); b[~s] += H[r + dr, c + dc][~s]
    H[u] = spsolve(coo_matrix((np.concatenate(V), (np.concatenate(I), np.concatenate(J))), shape=(n, n)).tocsc(), b)
    nb = shapely.contains_xy(LineString(NB).buffer(5.2), gx, gz); H[nb] = prof(NB, H_NB, gx, gz)[nb]
    for p in FLAT: H[shapely.contains_xy(Polygon(p).buffer(.8), gx, gz)] = 21.0      # 운동장·교사동·농구코트·주차장은 같은 높이의 평지(저장소 주인 요청)
    return H, m
FLAT = [C([(645, 418), (985, 355), (1138, 345), (1138, 437), (988, 440), (655, 500)]), C([(682, 263), (1112, 197), (1120, 275), (690, 338)]), C([(555, 522), (648, 512), (685, 722), (605, 737)]), C([(692, 519), (888, 489), (952, 777), (745, 808)]), C([(784, 822), (917, 806), (925, 870), (792, 884)]), C([(940, 450), (1090, 440), (1040, 700), (975, 715)])]
F, INE = solve()
ROADM = shapely.contains_xy(unary_union([RBUF.buffer(.6)]), gx, gz) & shapely.contains_xy(BLOCK.buffer(8), gx, gz)
_wold = shapely.contains_xy(Polygon([(-187, -260), (-130, -218), (-118, -222), (-176, -330), (-150, -360), (-130, -340), (-170, -300)]).buffer(0), gx, gz)
def gmesh():                                              # 땅 메시: 모델 바닥보다 아래, 게임 도로 밑은 바닥 높이 그대로
    a, b = np.meshgrid(np.arange(X0, X0 + NC - 1, .5), np.arange(Z0, Z0 + NR - 1, .5)); f = os.path.join('/tmp', 'gb_carry_d.npy')
    if os.path.exists(f) and os.path.getmtime(f) > os.path.getmtime(os.path.join(HERE, 'layout.py')): D = np.load(f)
    else: m = shapely.contains_xy(Polygon(_edge).buffer(6), a, b); P = np.c_[a[m], b[m]]; D = LinearNDInterpolator(fwd(P), samp(OLDG['F'] - OLDG['G'], P[:, 0], P[:, 1]))(GP).reshape(NR, NC); D = np.nan_to_num(D, nan=1.); np.save(f, D)
    G = F - np.maximum(D, 0); low = minimum_filter(F, 5) - .9; n = INE | shapely.contains_xy(LineString(NB).buffer(9), gx, gz) | shapely.contains_xy(LineString(R1[:18]).buffer(8), gx, gz); G = np.where(n, low, G); G = np.where(ROADM, F, G); return np.minimum(G, F)
gh = lambda x, z: float(samp(F, x, z))
S = 1.56; OX, OZ = -10., -390.; X = lambda x: (x - OX) / S; Z = lambda z: (z - OZ) / S; Y = lambda h: h / S; dist = lambda a, b: hypot(*[p - q for p, q in zip(a, b)])      # 새 골목 모델: 1 단위 = 1 m
if __name__ == '__main__':
    import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
    G = gmesh(); fig, ax = plt.subplots(1, 2, figsize=(22, 13))
    for a, K, t in zip(ax, (F, F - G), ('F', 'F-G')): i = a.imshow(K[20:380, 190:], extent=(X0 + 190, X0 + NC, Z0 + 380, Z0 + 20), cmap='nipy_spectral', vmin=-10 if t == 'F' else 0, vmax=22 if t == 'F' else 6); plt.colorbar(i, ax=a); a.plot(*E.exterior.xy, 'w-', lw=1); [a.plot(*np.array(p).T, 'k-', lw=.7) for p, _, _ in ROADS.values()]; a.set_title(t)
    plt.tight_layout(); plt.savefig('/home/claude/work/F.png', dpi=60); print('F', F.min(), F.max())

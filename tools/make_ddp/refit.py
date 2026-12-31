# 사용자가 만든 DDP GLB(source_DDP.glb)를 실제 자리에 맞춘다. 무늬·모양·글씨는 그대로 두고
#  · 본관: 위에서 본 윤곽을 스카이뷰 윤곽(layout.OUTL)에 맞춰 부드럽게 휘고, 동남쪽 날개는 끝으로 갈수록 땅까지 낮춘다
#  · 조각·깃대·조명 상자·조명탑·간판·패션몰: 실제 자리로 옮긴다  · 네모 바닥판·둥근 잔디·모형 나무 등은 뺀다(단지 GLB가 새로 그린다)
# 쓰는 법: python3 refit.py 풀어낸.glb 출력폴더 → refit.json (refit.mjs가 원본에 입힌다)
import sys, base64
from ground import *; from glbio import Glb
from scipy.interpolate import RBFInterpolator
SRC, OUT_ = sys.argv[1], sys.argv[2]; ns = Glb(SRC).nodes(); th = radians(-2.1)
def T(P): x, z = P[:, 0] * 1.45, P[:, 2] * 1.45; return np.stack([-1920.8 + x * cos(th) + z * sin(th), -2159.6 - x * sin(th) + z * cos(th)], 1)      # 지금 게임에 놓인 자리
sh = next(n for n in ns if n['name'] == 'DDP_DoubleCurved_Shell'); Q = T(sh['P'])
U = big(unary_union([t.buffer(.05) for t in (Polygon(Q[t]) for t in sh['I'].reshape(-1, 3)) if t.area > .001])); U = Polygon(U.exterior)
E = np.array(U.exterior.coords)[:-1]; E = E if Polygon(E).exterior.is_ccw else E[::-1]      # (x, z) 평면에서 반시계 = 북쪽 끝 → 동쪽… 방향은 아래에서 맞춘다
L = LineString(np.vstack([E, E[:1]])); near = lambda p: L.project(Point(p))
A, B_, C_, D_ = E[E[:, 1].argmin()], (-2037.5, -2177), E[(E[:, 0] + (E[:, 1] < -2110) * -999).argmax()], (-2047.5, -2077.5)
def arc(a, b, via, n):                                  # 바깥선 위 a→b(가운데 via를 지나는 쪽) n등분
    s, e, v = near(a), near(b), near(via); f = (e - s) % L.length; g = (v - s) % L.length; f = f if g < f else f - L.length; return [L.interpolate((s + f * i / n) % L.length).coords[0] for i in range(n)]
def res(P, n): l = LineString(P); return [l.interpolate(i / n, normalized=True).coords[0] for i in range(n)]
P0, P1 = [], []
for k, a, b, v, n in (('AB', A, B_, (-2060, -2250), 14), ('BC', B_, C_, (-2090, -1975), 30), ('CD', C_, D_, (-1960, -2075), 12), ('DA', D_, A, (-1925, -2260), 20)): P0 += arc(a, b, v, n); P1 += res(OUTL[k], n)
P0, P1 = np.array(P0), np.array(P1); W = RBFInterpolator(P0, P1 - P0, kernel='thin_plate_spline', smoothing=20); warp = lambda q: q + W(q)
print('윤곽 차이(전 → 뒤) raw', round(float(np.hypot(*(P1 - P0).T).mean()), 1), '→', round(float(np.hypot(*(warp(P0) - P1).T).mean()), 1))
def taper(q, y):                                        # 동남쪽 날개
    s = q[:, 1] > np.interp(q[:, 0], [-2055, -1868], [-2060, -2076]); f = np.interp(q[:, 0], [-2050, -2005, -1960, -1920, -1885, -1868], [1, .86, .66, .42, .2, .1]); return np.where(s & (y > 0), y * f, y)
loc = lambda q, h: np.stack([(q[:, 0] - OX) / S, h / S, (q[:, 1] - OZ) / S], 1)
def shell(n): q = warp(T(n['P'])); y = taper(q, n['P'][:, 1]); return loc(q, DD0 + y * S)
def rigid(P, c0, c1, h0, a=0., y0=0.):                  # c0(원본 m) 둘레로 a만큼 돌려 c1(raw)에
    x, z = P[:, 0] - c0[0], P[:, 2] - c0[1]; q = np.stack([c1[0] + S * (x * cos(a) - z * sin(a)), c1[1] + S * (x * sin(a) + z * cos(a))], 1); return loc(q, h0 + (P[:, 1] - y0) * S)
def sign(n, c, d, h):                                   # 네모 간판: 가운데 c(raw), 바깥 방향 d, 가운데 높이 h
    P = n['P']; t = P[n['I'][:3]]; nn = np.cross(t[1] - t[0], t[2] - t[0]); a = atan2(d[1], d[0]) - atan2(nn[2], nn[0]); m = (P.min(0) + P.max(0)) / 2; return rigid(P, (m[0], m[2]), c, h, a, m[1])
NP = lambda x, z: (-float(x), -float(z)); nrm = lambda a, b: ((b[1] - a[1]), -(b[0] - a[0]))
g_ = lambda p: gh(*p); R = []                           # [{i: 노드, p: 새 좌표, flip, ds}]
put = lambda i, P, **k: R.append(dict(i=i, p=base64.b64encode(P.astype('<f4').tobytes()).decode(), **k))
ang = lambda a, b: atan2(b[1] - a[1], b[0] - a[0])
TW = {'StadiumTower_North': ((93.9, -52.7), NP(1735.5, 2275), ang((93.3, -55.8), (94.9, -49.6)), ang(NP(1741, 2283), NP(1730, 2267))), 'StadiumTower_South': ((121.5, 28.1), NP(1812.5, 2348.5), ang((121.6, 24.9), (121.2, 31.3)), ang(NP(1822, 2352.5), NP(1803, 2344.5)))}
FA = np.array([(132.6, -78.8), (174.2, -77.3), (185.6, -65.9), (179.5, .8), (169.7, 12.9), (134.8, 15.2)]); FB = np.array(N((1710, 2275.5), (1654, 2282.5), (1632, 2262), (1650.5, 2159.5), (1660, 2148), (1699, 2143.5))); FW = RBFInterpolator(FA, FB, kernel='thin_plate_spline')
MH = -38.45; SLC = [((2108, 2180), 1.05), ((2133, 2152), .72), ((2205, 2058), 1.2), ((2164, 2076), .78)]; flags = [n for n in ns if n['name'] in ('OullimFlagP', 'OullimFlagC')]
fp0, fp1 = np.array((-98., -20.)), None; pole = flags[0]['P']; u = np.array((15.4, -26.6)); u /= np.hypot(*u); t = (pole[:, [0, 2]] - fp0) @ u; tk = np.unique(np.round(t, 0)); gr = [tk[0]]
for v in tk:
    if v - gr[-1] > 2: gr.append(v)
gr = np.array(gr); F0, F1 = np.array(NP(2136, 2160)), np.array(NP(2090, 2239)); print('깃대', len(gr))
for i, n in enumerate(ns):
    nm, pa, P = n['name'], n['path'], n['P']
    if nm == 'DDP_Domed_RoofCap' or nm.startswith('GreenRoof'): continue      # 지붕은 아래에서 다시 덮는다
    if 'L1_DDP_MainShell' in pa: put(i, shell(n), smooth=nm == 'DDP_DoubleCurved_Shell')
    elif nm.startswith('Stat'): p = NP(2206, 2034); put(i, rigid(P, (-172, 46), p, g_(p)))
    elif nm.startswith('SL_') or nm == 'Sign_SeoulLight':
        for (c, a) in SLC: p = NP(*c); put(i, rigid(P, (-142, 10), p, g_(p) - .05, a - pi / 2 + pi))
    elif nm.startswith('OullimFlag'):
        t = (P[:, [0, 2]] - fp0) @ u; k = np.abs(t[:, None] - gr[None] - (1.2 if nm[-1] == 'C' else 0)).argmin(1); c0 = fp0 + gr[k][:, None] * u; c1 = F0 + (F1 - F0) * (k / (len(gr) - 1))[:, None]; h = gha(*c1.T); put(i, loc(c1 + (P[:, [0, 2]] - c0) * S, h + P[:, 1] * S))
    elif nm == 'Sign_SW_DDP_Deboss': a, b = NP(2197, 2022), NP(2190, 2005.5); c = NP(2172, 1997.7); put(i, sign(n, c, (-13, 32), hp(base_h, *c) + 3.4))
    elif nm == 'Sign_SW_DDPTour': c = NP(2178.6, 2085.2); put(i, sign(n, c, (-23, -16), hp(base_h, *c) + 3.6))
    elif nm == 'Sign_Memorial': c = NP(1782, 2296.2); put(i, sign(n, c, (0, -1), g_(NP(1782, 2300)) + 4.6))
    elif any(k in pa for k in TW): k = next(k for k in TW if k in pa); c0, c1, a0, a1 = TW[k]; put(i, rigid(P, c0, c1, hp(base_h, *c1), a1 - a0))
    elif 'L4_DDP_FashionMall' in pa:
        q = P.copy()
        if nm == 'FM_CanopyBot': q[:, 2] *= -1          # 원본은 처마 밑판이 남북으로 뒤집혀 공원 위에 떠 있었다
        if nm == 'FM_WestAnnex': xz = np.stack([np.interp(P[:, 0], [125, 133], [-1711.5, -1698]), np.interp(P[:, 2], [-75, -53], [-2181, -2143.6])], 1)
        else: xz = FW(q[:, [0, 2]])
        put(i, loc(xz, MH + P[:, 1] * S), flip=nm == 'FM_CanopyBot')
# ── 지붕 다시 덮기 ── 원본은 외벽 윗테두리와 지붕판 사이가 벌어져 하늘이 비쳤고 잔디 모양도 달랐다. 윗테두리에 꼭 맞게 잇고 스카이뷰의 잔디·흰 길을 얹는다(재질은 원본 것)
from scipy.spatial import Delaunay; from scipy.interpolate import LinearNDInterpolator
LAWN = [PG((1972, 2385), (1962, 2378), (1955, 2363), (1948, 2340), (1941, 2315), (1941, 2307), (1946, 2303), (1962, 2296), (1969, 2288), (1990, 2250), (2010, 2217), (2021, 2202), (2027, 2199), (2033, 2202), (2035, 2210), (2030, 2232), (2018, 2290), (2010, 2310), (2003, 2340), (1990, 2365), (1980, 2382)),
        PG((1941, 2296), (1944, 2299), (1950, 2298), (1960, 2293), (1966, 2286), (1985, 2253), (2016, 2203), (2018, 2196), (2010, 2185), (1990, 2176), (1970, 2171), (1955, 2171), (1945, 2178), (1940, 2190), (1940, 2250)),
        PG((2062, 2152), (2050, 2158), (2030, 2159), (2010, 2158), (1995, 2153), (1982, 2146), (1972, 2138), (1970, 2129), (1976, 2118), (2000, 2102), (2040, 2085), (2070, 2068), (2080, 2065), (2090, 2067), (2094, 2075), (2093, 2082), (2085, 2105), (2075, 2130)),
        PG((2072, 2042), (2065, 2048), (2040, 2053), (2000, 2057), (1960, 2061), (1920, 2063), (1895, 2063), (1881, 2059), (1874, 2052), (1877, 2046), (1890, 2036), (1900, 2032), (1915, 2032), (1935, 2038), (1950, 2038), (1980, 2032), (2010, 2026), (2040, 2021), (2055, 2022), (2068, 2032)).difference(LN((2024, 2018), (1964, 2064)).buffer(2.4))]
_K = {}; PS = shell(sh); _w = np.array([_K.setdefault(tuple(np.round(p, 2)), i) for i, p in enumerate(sh['P'])]); _ed = {}
for t in _w[sh['I'].reshape(-1, 3)]:
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        if a != b: _ed[tuple(sorted((a, b)))] = _ed.get(tuple(sorted((a, b))), 0) + 1
_ad = {}; [(_ad.setdefault(a, []).append(b), _ad.setdefault(b, []).append(a)) for (a, b), v in _ed.items() if v == 1 and sh['P'][a, 1] > 5]
loop = [next(iter(_ad))]
while True:
    nx = [v for v in _ad[loop[-1]] if v not in loop[-2:] and (v != loop[0] or len(loop) > 5)]
    if not nx or nx[0] == loop[0]: break
    loop.append(nx[0])
RM = PS[loop]; RX = np.stack([RM[:, 0] * S + OX, RM[:, 2] * S + OZ], 1); RP = Polygon(RX).buffer(0); shapely.prepare(RP); x0, z0, x1, z1 = RP.bounds
gx_, gz_ = np.meshgrid(np.arange(x0, x1, 7), np.arange(z0, z1, 7)); GP = np.stack([gx_.ravel(), gz_.ravel()], 1); GP = GP[shapely.contains_xy(RP.buffer(-4), *GP.T)]; V2 = np.vstack([RX, GP]); DT = Delaunay(V2).simplices
DT = DT[shapely.contains_xy(RP, *V2[DT].mean(1).T)]; nb = [[] for _ in V2]
for t in DT: [nb[t[a]].extend((t[(a + 1) % 3], t[(a + 2) % 3])) for a in range(3)]
nr, nv = len(RX), len(V2); rows, cols, vals, rhs = [], [], [], np.zeros(nv); rhs[:nr] = RM[:, 1]
for i in range(nv):
    rows.append(i); cols.append(i); vals.append(1.)
    if i >= nr and nb[i]: rows += [i] * len(nb[i]); cols += nb[i]; vals += [-1 / len(nb[i])] * len(nb[i])
hh_ = sla.spsolve(sp.csr_matrix((vals, (rows, cols)), shape=(nv, nv)), rhs); dd_ = shapely.distance(RP.exterior, shapely.points(V2)); hh_ += 2.6 * (1 - np.exp(-dd_ / 20)) * np.clip(hh_ / 14, .1, 1)
def new(V, H_, T_, src, uv, nm):                        # 새 조각: 위를 보게 감는다
    P_ = np.stack([(V[:, 0] - OX) / S, H_, (V[:, 1] - OZ) / S], 1); a, b, c = (P_[T_[:, k]] for k in range(3)); f = np.cross(b - a, c - a)[:, 1] < 0; T_ = T_.copy(); T_[f] = T_[f][:, ::-1]; e = lambda q, t: base64.b64encode(q.astype(t).tobytes()).decode()
    R.append(dict(new=nm, src=src, p=e(P_, '<f4'), idx=e(T_.ravel(), '<u4'), uv=e(uv, '<f4')))
idx = lambda k: next(i for i, n in enumerate(ns) if n['name'] == k); m2 = lambda V: np.stack([(V[:, 0] - OX) / S, (V[:, 1] - OZ) / S], 1)
new(V2, hh_, DT, idx('DDP_DoubleCurved_Shell'), m2(V2) / (400, 40), 'DDP_Roof'); HF = LinearNDInterpolator(V2, hh_)
for k, l in enumerate(LAWN):
    V, F = [], []
    for c in cells(l.intersection(RP.buffer(-1)), 7): v, t = tris(c); F.append(t + sum(map(len, V))); V.append(v)
    V, F = np.vstack(V), np.vstack(F); new(V, HF(V) + .22, F, idx('GreenRoof_North'), m2(V) / 60, f'GreenRoof_{k}')
print('윗테두리', len(loop), '지붕 삼각형', len(DT)); json.dump(dict(parts=R), open(OUT_ + '/refit.json', 'w')); print('조각', len(R), '/', len(ns))
P = shell(sh); seg = []                                 # 바닥이 물러날 자리: 본관이 땅과 만나는 선(높이 두 군데)
def cut(h):
    y = P[:, 1] * S - h; s = []
    for t in sh['I'].reshape(-1, 3):
        p = [P[a] + (P[b] - P[a]) * (y[a] / (y[a] - y[b])) for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])) if (y[a] < 0) != (y[b] < 0)]
        if len(p) == 2: s.append(LineString([(q[0] * S + OX, q[2] * S + OZ) for q in p]).buffer(.3))
    u = unary_union(s); return big(unary_union([Polygon(g.exterior) for g in geoms(u, 0)]))
b0, b1 = cut(-37.8), cut(-44.4); json.dump(dict(up=[R1(p) for p in b0.simplify(.3).exterior.coords], dn=[R1(p) for p in b1.simplify(.3).exterior.coords]), open(os.path.join(HERE, 'shell_base.json'), 'w')); print('본관 밑둥', round(b0.area), round(b1.area))

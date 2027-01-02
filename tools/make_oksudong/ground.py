# 땅 높이: 큰길·단지 길·단(플랫폼)은 정해진 높이, 그 사이는 매끈한 막으로 잇는다. 모두 raw 높이, 자리는 로컬 m
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec, pickle
from shapely import prepared
C = 1.5; _b = OUTER.bounds; GX, GZ = _b[0] - 9, _b[1] - 9; NX, NZ = int((_b[2] + 9 - GX) / C) + 2, int((_b[3] + 9 - GZ) / C) + 2
_gx, _gz = np.meshgrid(GX + C * np.arange(NX), GZ + C * np.arange(NZ)); _P = shapely.points(_gx, _gz)
LIFT = .3                                                # 큰길 보도 윗면 = 길 높이 + .3
def pubh(x, z):                                          # 큰길(보도 포함) 높이
    x, z = A1(x), A1(z); p = shapely.points(x, z); R = [DOKR] + PUB; W = [DOKW] + [r.hw + r.sw for r in PUB]
    D = np.stack([shapely.distance(r.line if r is not DOKR else DOK, p) / w for r, w in zip(R, W)]); H_ = np.stack([r.at(x, z) for r in R]); w = 1 / np.maximum(D, .05) ** 6; return (w * H_).sum(0) / w.sum(0)
def proadh(r): return lambda x, z: r.at(x, z)
def padh(h): return (lambda x, z: np.full(A1(x).shape, float(h))) if not isinstance(h, str) else RBY[h].at
# ── 구역: (종류, 이름, 다각형, 높이함수, 무늬) 앞이 이긴다 ──
REG0 = []
_rb = unary_union([r.buf() for r in RD])
for r in RD: REG0.append(('road', r.name, r.buf(), r.at, {'yellow': 'asph', 'brown': 'asph'}.get(r.kind, 'asph')))
for r in RD:
    if r.sw: REG0.append(('walk', r.name, r.buf(r.sw), (lambda r: lambda x, z: r.at(x, z) + .2)(r), 'pave'))
for n, g, h, m in PD: REG0.append(('pad', n, g, padh(h), m))
# 두무개길(남동쪽) 가장자리: 비탈 대신 옹벽. 길 높이 -46.7에서 곧게 올라간다
_ex = Polygon(OUTER.exterior).exterior; _a, _b9 = _ex.project(Point(R2L(-1172, 2836))), _ex.project(Point(R2L(-968, 2480))); from shapely.ops import substring as _ss
_c1 = _ss(_ex, min(_a, _b9), max(_a, _b9)); _c2 = LineString(list(_ss(_ex, max(_a, _b9), _ex.length).coords) + list(_ss(_ex, 0, min(_a, _b9)).coords)[1:]); SE = _c1 if _c1.length < _c2.length else _c2; SEH = -46.7; SEW = 4.5
def _smooth():
    f = os.path.join('/tmp', 'oksu_H.pkl'); key = repr([(r.name, r.hw, [tuple(np.round(p, 3)) for p in r.node], list(r.h)) for r in RD + PUB + [DOKR]]) + repr([(n, g.wkt, h) for n, g, h, m in PD]) + repr(GATEH) + 'SE3'
    if os.path.exists(f):
        k, H = pickle.load(open(f, 'rb'))
        if k == key: return H
    N = nat(_gx.ravel(), _gz.ravel()).reshape(NZ, NX); ins = shapely.contains(OUTER, _P); _k = ~ins & shapely.contains(SE.buffer(6, cap_style=2), _P); N[_k] = SEH; H = N.copy(); fix = ~ins
    k = shapely.contains(PUBB.buffer(.8), _P); H[k] = pubh(_gx[k], _gz[k]) + LIFT; fix |= k
    for t, n, g, h, m in REG0: k = shapely.contains(g.buffer(.5), _P) & ~fix; H[k] = h(_gx[k], _gz[k]); fix |= k
    lam = .0016; free = ~fix; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); n0 = len(fj); ids[fj, fi] = range(n0); Ar, Ac, Av = [], [], []; b = lam * N[fj, fi]; dg = np.full(n0, lam)
    for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)): q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, H[fj + dj, fi + di])
    A = sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n0)]), np.concatenate(Ac + [np.arange(n0)]))), shape=(n0, n0)); H[fj, fi] = sla.spsolve(A, b); pickle.dump((key, H), open(f, 'wb')); return H
H = _smooth()
def _bh(x, z): return map_coordinates(H, [(A1(z) - GZ) / C, (A1(x) - GX) / C], order=1, mode='nearest')
# 한남더힐과 맞닿는 선: 경계 밖은 윗길(37길)이나 39길 높이로 답하고, 39길과 경계 사이 0.7m 띠는 길 높이로 눕힌다(옛 땅 높이로 짐작하면 벽이 톱니가 되고 뒤로 땅이 비친다)
_L7 = np.array(json.load(open(os.path.join(HERE, 'thehill_seam.json')))['lane']); _l7 = LineString([R2L(*p[:2]) for p in _L7]); _d7 = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(_l7.coords), axis=0).T))]; _q39 = RBY['r39']; shapely.prepare(TH_L); _THB = TH_L.buffer(1.); shapely.prepare(_THB)
def thh(x, z): p = shapely.points(x, z); return np.where(shapely.distance(_l7, p) < 5.6 / S + .6, np.interp(shapely.line_locate_point(_l7, p), _d7, _L7[:, 2]), _q39.at(x, z))
def baseh(x, z):
    x, z = A1(x), A1(z); h = _bh(x, z); k = shapely.intersects_xy(_THB, x, z)
    if k.any(): d = shapely.distance(_q39.line, shapely.points(x, z)); k &= d < _q39.hw + 1.1; h = np.where(k, _q39.at(x, z), h)
    return h
_sd = np.arange(0, SE.length + 2, 2.); _sp = np.array([SE.interpolate(d).coords[0] for d in _sd]); _st = np.gradient(_sp, axis=0); _st /= np.hypot(*_st.T)[:, None]; _sn = np.c_[-_st[:, 1], _st[:, 0]]; _sn *= -1 if not SITE.buffer(2).contains(Point(_sp[len(_sp) // 2] + _sn[len(_sp) // 2] * 8)) else 1
_sh = baseh(*(_sp + _sn * (SEW + 2.5)).T); _sh = np.convolve(np.pad(_sh, 4, 'edge'), np.ones(9) / 9, 'valid')
def seh(x, z): return np.interp(shapely.line_locate_point(SE, shapely.points(A1(x), A1(z))), _sd, _sh)
REG0.append(('pad', 'se_wall', SITE.intersection(SE.buffer(SEW, cap_style=2)), seh, 'lawn'))
from shapely.ops import unary_union as _uu
TOWNU = _uu(TOWN); REG0.append(('base', 'town', TOWNU, baseh, 'deck')); REG0.append(('base', 'base', SITE, baseh, 'ground'))
REG = []; _used = Polygon()
for t, n, g, h, m in REG0:
    g = g.intersection(SITE).buffer(0); r = g.difference(_used).buffer(-.04).buffer(.04); _used = _used.union(g)
    for q in geoms(r, .4): REG.append((t, n, q.simplify(.03), h, m))
[shapely.prepare(r[2]) for r in REG]; shapely.prepare(SITE); shapely.prepare(PUBB)
_BB = [r[2].bounds for r in REG]
def region(x, z):                                        # 점마다 구역 번호(-1 = 부지 밖)
    x, z = A1(x), A1(z); o = np.full(x.shape, -1)
    for i, (r, b) in enumerate(zip(REG, _BB)):
        k = (o < 0) & (x >= b[0]) & (x <= b[2]) & (z >= b[1]) & (z <= b[3])
        if k.any(): j = np.nonzero(k)[0]; o[j[shapely.intersects_xy(r[2], x[j], z[j])]] = i
    return o
def gha(x, z):                                           # 걷는 바닥 높이(raw)
    x, z = A1(x), A1(z); o = region(x, z); h = baseh(x, z)
    for i in np.unique(o):
        if i >= 0 and REG[i][0] != 'base': k = o == i; h[k] = REG[i][3](x[k], z[k])
    k = o < 0
    if k.any(): q = np.nonzero(k)[0]; u = shapely.intersects_xy(PUBB.buffer(.1), x[q], z[q]); h[q[u]] = pubh(x[q[u]], z[q[u]]) + LIFT * np.clip(shapely.distance(SITE, shapely.points(x[q[u]], z[q[u]])) < 2.4, 0, 1)
    if k.any(): u = shapely.intersects_xy(TH_L, x[q], z[q]) & (shapely.distance(SITE, shapely.points(x[q], z[q])) < 3); h[q[u]] = thh(x[q[u]], z[q[u]])
    return h
g1 = lambda p: float(gha(p[0], p[1])[0])
def tris(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; Q = prepared.prep(poly)
    for i in range(int(floor(x0 / s)), int(floor(x1 / s)) + 1):
        for j in range(int(floor(y0 / s)), int(floor(y1 / s)) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if Q.contains(k): yield k
            elif Q.intersects(k): yield from geoms(poly.intersection(k), .002)
if __name__ == '__main__':
    import cv2
    print('구역', len(REG)); x, z = np.meshgrid(np.arange(_b[0], _b[2], 1.), np.arange(_b[1], _b[3], 1.)); h = gha(x.ravel(), z.ravel()).reshape(x.shape); print(h.min(), h.max())
    gy, gx = np.gradient(h * S if 0 else h); im = np.clip(140 + (gx - gy) * 90, 0, 255).astype(np.uint8); hue = ((h + 50) / 90 * 150).clip(0, 150).astype(np.uint8); hsv = cv2.merge([hue, np.full_like(hue, 110), im]); cv2.imwrite('/home/claude/w/h.png', cv2.cvtColor(hsv, cv2.COLOR_HSV2BGR))

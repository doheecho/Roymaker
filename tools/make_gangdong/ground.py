# 땅 높이와 바닥 구역. 좌표·높이 모두 로컬 m(layout.py). REG = [(이름, 다각형, 높이함수, 무늬, 옹벽 무늬)] 앞에 있는 것이 이긴다
# 구역끼리 높이가 다르면 그 경계에 옹벽이 선다. python3 ground.py → /tmp/gd_ground.json·gd_hgrid.bin(build.mjs가 읽는다)
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla, mapbox_earcut as ec_
from shapely import prepared
from scipy.interpolate import PchipInterpolator
_n = json.load(open(os.path.join(HERE, 'natural.json'))); _G = np.array(_n['s']).reshape(_n['nz'], _n['nx'])      # 만들기 전 게임 지형
def nat(x, z): return (map_coordinates(_G, [(A1(z) * S + OZ - _n['z0']) / _n['c'], (A1(x) * S + OX - _n['x0']) / _n['c']], order=1, mode='nearest') - OY) / S
loc = lambda p, L: shapely.line_locate_point(L, shapely.points(A1(p[0]), A1(p[1])))
def along(L, pts):
    d = np.array([L.project(Point(c2(p))) if isinstance(p, tuple) else p for p, h in pts], float); o = np.argsort(d); f = PchipInterpolator(d[o], np.array([h for p, h in pts], float)[o])
    return lambda x, z: f(np.clip(loc((x, z), L), d.min(), d.max()))
C = lambda v: (lambda x, z: np.full(np.shape(A1(x)), float(v)))
# ── 둘레 길 높이: 가까운 길일수록 크게 섞어 교차로에서 끊기지 않게 한다 ──
RF = [(r['L'], along(r['L'], r['h']), r['w'] / 2) for r in ROADS.values()]
def roadh(x, z):
    x, z = A1(x), A1(z); p = shapely.points(x, z); W = 0; H_ = 0
    for L, f, hw in RF: w = 1 / (np.maximum(shapely.distance(L, p) - hw * .75, .05)) ** 2; W = W + w; H_ = H_ + w * f(x, z)
    return H_ / W
RBAND = RB.intersection(box(*c2((-360, -150)), *c2((2590, 2090))))
def solve(fix, H, ins, NA, lam):                         # ins 안에서 fix가 아닌 칸을 매끈한 막으로
    free = ins & ~fix; NZ, NX = H.shape; ids = -np.ones((NZ, NX), int); fj, fi = np.nonzero(free); n0 = len(fj); ids[fj, fi] = range(n0); Ar, Ac, Av = [], [], []; b = lam * NA[fj, fi]; dg = np.full(n0, float(lam))
    for dj, di in ((-1, 0), (1, 0), (0, -1), (0, 1)): q = ids[fj + dj, fi + di]; m = q >= 0; Ar.append(np.nonzero(m)[0]); Ac.append(q[m]); Av.append(-np.ones(m.sum())); dg += 1; b += np.where(m, 0, H[fj + dj, fi + di])
    H[fj, fi] = sla.spsolve(sp.csr_matrix((np.concatenate(Av + [dg]), (np.concatenate(Ar + [np.arange(n0)]), np.concatenate(Ac + [np.arange(n0)]))), shape=(n0, n0)), b); return H
FD, oc = 46., 2. / S; _u = SITE.union(RBAND); _b = _u.buffer(FD + 6).bounds; ONX, ONZ = int((_b[2] - _b[0]) / oc) + 2, int((_b[3] - _b[1]) / oc) + 2; OGX, OGZ = _b[0], _b[1]
_ox, _oz = np.meshgrid(OGX + oc * np.arange(ONX), OGZ + oc * np.arange(ONZ)); _pt = shapely.points(_ox, _oz); ON = nat(_ox.ravel(), _oz.ravel()).reshape(ONZ, ONX); OH = ON.copy(); _in = shapely.contains(_u.buffer(FD), _pt); _in[[0, -1]] = _in[:, [0, -1]] = False
_rb = shapely.contains(RBAND.buffer(.9), _pt); _se = shapely.contains(SITE.buffer(.5), _pt) & ~_rb; OH[_rb] = roadh(_ox[_rb], _oz[_rb]); OH[_se] = roadh(_ox[_se], _oz[_se]); OH = solve(_rb | _se, OH, _in, ON, .0012)
def outer(x, z): return map_coordinates(OH, [(A1(z) - OGZ) / oc, (A1(x) - OGX) / oc], order=1, mode='nearest')
def OUT(x, z):                                           # 부지 밖에서 걷는 바닥(보도 윗면은 길보다 조금 높다)
    return outer(x, z) + .1
# ── 부지 안 높이 ──
PADH = dict(ect=.4, hill=1.35, t101=3.0, t102=3.7, t103=.2)
B = dict(ect=ECT, hill=HILL, **TW)
fW = along(WDRV, [(.0, 3.3), (WDRV.length * .5, 3.0), (WDRV.length, 3.3)]); fP = along(PATH, [(.0, 2.45), ((860, 872), 2.1), ((1070, 958), 1.5), ((1262, 1000), .95), ((1420, 1062), .5), (PATH.length, .05)])
fED = lambda x, z: np.interp(A1(x), [c2((1440, 0))[0], c2((1600, 0))[0], c2((1700, 0))[0]], [.25, -.25, -.42])
fPS = along(PSOUTH, [(.0, 2.5), ((1262, 870), 1.7), (PSOUTH.length, .6)]); fPE = along(PEAST, [(.0, 2.6), ((1330, 492), 1.9), ((1540, 492), .6), (PEAST.length, -.7)])
fHY = lambda x, z: np.interp(A1(z), [c2((0, 1060))[1], c2((0, 1180))[1], c2((0, 1420))[1]], [1.25, 1.15, .95])
WB = WDRV.buffer(3.0, cap_style=2); PB = PATH.buffer(2.9, cap_style=2); PSB = PSOUTH.buffer(1.5); PEB = PEAST.buffer(1.5)
RINGB = RING.difference(COURT); EDB = EDRV; hsite = SITE.buffer(.6)
PADS = [(B[k].buffer(1.0), C(h)) for k, h in PADH.items()] + [(WB.buffer(.3), fW), (PB, fP), (RINGB, C(2.3)), (EDB, fED), (TERR, C(3.6)), (HYARD, fHY), (PLAY1, C(1.9)), (PLAY2, C(2.0)), (ell(1262, 655, 70, 55), C(1.5))]
ST = .8; b0 = SITE.bounds; GX, GZ = b0[0] - 3, b0[1] - 3; NX, NZ = int((b0[2] - GX) / ST) + 5, int((b0[3] - GZ) / ST) + 5; gx, gz = np.meshgrid(GX + ST * np.arange(NX), GZ + ST * np.arange(NZ)); PT = shapely.points(gx, gz); ins = shapely.contains(SITE, PT)
H = OUT(gx.ravel(), gz.ravel()).reshape(NZ, NX); fix = ~ins
for g, h in PADS: k = shapely.contains(g, PT) & ins & ~fix; H[k] = h(gx[k], gz[k]); fix |= k
H = solve(fix, H, ins, nat(gx.ravel(), gz.ravel()).reshape(NZ, NX), .0001)
def base_h(x, z): return map_coordinates(H, [np.clip((A1(z) - GZ) / ST, 0, NZ - 1), np.clip((A1(x) - GX) / ST, 0, NX - 1)], order=1)
REG0 = []; add = lambda n, g, f, m, w='granl': REG0.append((n, g, f, m, w))
add('pit', SUNK.difference(SSTAIR), C(-4.6), 'floor', 'granl')
STAIR = dict(exit1=(ec(31, 9.8), ec(41.5, 9.8), 2.6, .32, -4.6))
_a, _b2 = np.array(STAIR['exit1'][0]), np.array(STAIR['exit1'][1]); _l = np.hypot(*(_b2 - _a)); _uu = (_b2 - _a) / _l
add('stair', SSTAIR, lambda x, z: .32 - 4.92 * np.clip(((A1(x) - _a[0]) * _uu[0] + (A1(z) - _a[1]) * _uu[1]) / _l, 0, 1), 'none', 'granl')
for k, h in PADH.items(): add('pad', B[k], C(h), 'conc', 'conc')
add('lane', WB.difference(RAMPB), fW, 'asph', 'curb'); add('ramp', RAMPB, C(3.15), 'pave', 'dstone')
add('lane', EDB, fED, 'asph', 'curb'); add('lane', HYARD, fHY, 'asph', 'curb')
add('curb', WB.buffer(.25), lambda x, z: fW(x, z) + .13, 'curb', 'curb'); add('curb', EDB.buffer(.25), lambda x, z: fED(x, z) + .13, 'curb', 'curb')
add('path', PB, fP, 'gpath', 'granl'); add('ring', RINGB, C(2.3), 'bpav', 'rubble'); add('path', PSB, fPS, 'bpav', 'granl'); add('path', PEB, fPE, 'gpath', 'granl')
add('play', PLAY1, C(1.9), 'rub', 'curb'); add('play', PLAY2, C(2.0), 'rub', 'curb'); add('court', ell(1262, 655, 48, 36), C(1.52), 'deck', 'rubble')
add('terr', TERR, C(3.6), 'pave', 'gwall'); add('plaza', PLAZA, base_h, 'bpav', 'granl'); add('plaza', NPLZ, base_h, 'pave', 'granl'); add('plaza', HFRONT, base_h, 'bpav', 'granl')
add('apron', unary_union([B[k].buffer(2.2) for k in TW]), base_h, 'pave', 'granl'); add('grd', SITE, base_h, 'lawn', 'rubble')
REG = []; used = Polygon()
for n, p, f, m, w in REG0:
    p = p.intersection(SITE).buffer(0); r = p.difference(used).buffer(-.03).buffer(.03); used = used.union(p)
    for g in geoms(r, .15): REG.append((n, g.simplify(.03), f, m, w))
[shapely.prepare(r[1]) for r in REG]; shapely.prepare(SITE)
def gha(x, z):
    x, z = A1(x), A1(z); o = OUT(x, z); d = np.zeros(o.shape, bool)
    for n, g, f, m, w in REG:
        b = g.bounds; k = ~d & (x >= b[0]) & (x <= b[2]) & (z >= b[1]) & (z <= b[3])
        if k.any(): k[k] = shapely.intersects_xy(g, x[k], z[k])
        if k.any(): o[k] = f(x[k], z[k]); d |= k
    r = ~d & shapely.contains_xy(SITE, x, z)
    if r.any(): o[r] = base_h(x[r], z[r])
    return o
def tris(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec_.triangulate_float64(V, e).reshape(-1, 3)
def cells(poly, s):
    x0, y0, x1, y1 = poly.bounds; Q = prepared.prep(poly)
    for i in range(int(x0 // s), int(x1 // s) + 1):
        for j in range(int(y0 // s), int(y1 // s) + 1):
            k = box(i * s, j * s, i * s + s, j * s + s)
            if Q.intersects(k): yield from geoms(k if Q.contains(k) else poly.intersection(k), .002)
def export():
    out = {}; flat_ = {'pad', 'terr', 'ring', 'court', 'play', 'pit', 'ramp'}
    for n, g, f, m, w in REG:
        if n in ('pad', 'stair'): continue
        q = out.setdefault(m, [[], []]); V_, T_, F_ = [], [], 0
        for c in cells(g, 8. if n in flat_ else 2.4):
            v, t = tris(c); V_.append(v); T_.append(t + F_); F_ += len(v)
        if not V_: continue
        v = np.vstack(V_); t = np.vstack(T_); u, inv = np.unique(v.round(3), axis=0, return_inverse=True); inv = inv.ravel(); h = f(u[:, 0], u[:, 1]); t = inv[t]; a, b, c = u[t[:, 0]], u[t[:, 1]], u[t[:, 2]]; cr = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); t[cr > 0] = t[cr > 0][:, ::-1]; t = t[np.abs(cr) > 1e-6]
        o = len(q[0]) // 3; q[0] += np.c_[u[:, 0], h, u[:, 1]].round(3).ravel().tolist(); q[1] += (t + o).ravel().tolist()
    walls = []
    for n, g, f, m, w in REG:
        for ri, ring in enumerate([g.exterior, *g.interiors]):
            L = LineString(ring.coords) if ring.is_ccw == (ri == 0) else LineString(list(ring.coords)[::-1]); L = shapely.segmentize(L, 1.5); p = np.array(L.coords); a, b = p[:-1], p[1:]; d = b - a; l = np.hypot(*d.T); ok = l > .01; a, b, d, l = a[ok], b[ok], d[ok], l[ok]; nx, nz = d[:, 1] / l, -d[:, 0] / l
            e = .05; ha, hb = f(a[:, 0], a[:, 1]), f(b[:, 0], b[:, 1]); oa = gha(a[:, 0] + nx * e + d[:, 0] * .02, a[:, 1] + nz * e + d[:, 1] * .02); ob = gha(b[:, 0] + nx * e - d[:, 0] * .02, b[:, 1] + nz * e - d[:, 1] * .02); s = 0
            for i in range(len(a)):
                if max(ha[i] - oa[i], hb[i] - ob[i]) > .05: walls.append([w, *np.round([a[i, 0], a[i, 1], b[i, 0], b[i, 1], min(oa[i], ha[i]) - .08, min(ob[i], hb[i]) - .08, ha[i], hb[i]], 3).tolist(), round(s, 2), n])
                s += l[i]
    G = .5; x0, z0 = floor(b0[0]) - 30, floor(b0[1]) - 30; nx_, nz_ = int((b0[2] + 30 - x0) / G), int((b0[3] + 30 - z0) / G); xx, zz = np.meshgrid(x0 + G * np.arange(nx_), z0 + G * np.arange(nz_)); gha(xx.ravel(), zz.ravel()).astype('<f4').tofile('/tmp/gd_hgrid.bin')
    cs = lambda g: [[round(float(v), 3) for v in p[:2]] for p in g.coords]
    json.dump(dict(mesh=out, walls=walls, grid=[x0, z0, G, nx_, nz_], B={k: cs(g.exterior)[:-1] for k, g in B.items()}, PAD=PADH, lines={k: cs(shapely.segmentize(L, 1.)) for k, L in dict(wdrv=WDRV, path=PATH, psouth=PSOUTH, peast=PEAST).items()}, Z={k: cs(g.exterior)[:-1] for k, g in dict(site=SITE, ramp=RAMPB, edrv=EDRV, play1=PLAY1, play2=PLAY2, terr=TERR, hyard=HYARD, plaza=PLAZA, nplz=NPLZ, sunk=SUNK, court=COURT, ring=RING).items()}, stair={k: [*map(float, a), *map(float, b), w, h, t] for k, (a, b, w, h, t) in STAIR.items()}, tw={k: list(c2(v)) for k, v in TWC.items()}, ect=[*E0, EA]), open('/tmp/gd_ground.json', 'w'), separators=(',', ':')); print('구역', len(REG), '벽', len(walls), '삼각형', sum(len(q[1]) // 3 for q in out.values()), os.path.getsize('/tmp/gd_ground.json') >> 10, 'KB')
if __name__ == '__main__':
    export()

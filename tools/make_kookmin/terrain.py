# 부지 땅 높이 FG(1m 칸). 길·평평한 자리·계단은 정한 높이, 부지 둘레는 원래 땅, 그 사이는 매끈하게 잇는다(조화 함수). 직접 돌리면 확인 그림
from layout import *
import scipy.sparse as sp, scipy.sparse.linalg as sla
from scipy.ndimage import gaussian_filter
b = SITE.bounds; X0, Z0 = floor(b[0]) - 3, floor(b[1]) - 3; NX, NZ = ceil(b[2]) + 4 - X0, ceil(b[3]) + 4 - Z0
GX, GZ = np.meshgrid(X0 + np.arange(NX, dtype=float), Z0 + np.arange(NZ, dtype=float)); inside = lambda g: shapely.contains_xy(g, GX, GZ)
def stair_h(a, b_, h0, h1, x, z): d = np.array(b_) - a; L = hypot(*d); return h0 + (h1 - h0) * np.clip(((x - a[0]) * d[0] + (z - a[1]) * d[1]) / L / L, 0, 1)
def solve():
    V = np.full(GX.shape, np.nan); N0 = nat(GX, GZ); core = inside(SITE.buffer(-1.)); V[~core] = N0[~core]; fixed = ~core
    for k in reversed(list(ROADS)): m = inside(RL[k].buffer(ROADS[k][2] / 2 + 1.2)) & core; V[m] = rheight(k, GX[m], GZ[m])
    acc = np.zeros(GX.shape); cnt = np.zeros(GX.shape)
    for k in ROADS: m = inside(RL[k].buffer(ROADS[k][2] / 2 + .4)) & core; acc[m] += rheight(k, GX[m], GZ[m]); cnt[m] += 1
    m = cnt > 0; V[m] = acc[m] / cnt[m]
    for k, (g, h, w) in PADS.items(): m = inside(g.buffer(0 if w else .6)) & core & np.isnan(V) if not w else inside(g.buffer(-.3)) & core; V[m] = h
    for a, b_, w, h0, h1 in ST: m = inside(srect(a, b_, w + 1.)) & core; V[m] = stair_h(a, b_, h0, h1, GX[m], GZ[m]) - .25
    m = inside(STRIP) & ~inside(PADS['welf'][0]) & core; V[m] = N0[m]
    fix = ~np.isnan(V); idx = -np.ones(GX.size, int); free = np.nonzero(~fix.ravel())[0]; idx[free] = np.arange(len(free)); v = np.nan_to_num(V).ravel(); I, J_, D, R = [], [], [], np.zeros(len(free))
    for s in (1, -1, NX, -NX):
        n = free + s; f = fix.ravel()[n]; R[f] += v[n[f]]; k = np.nonzero(~f)[0]; I.append(k); J_.append(idx[n[k]]); D.append(-np.ones(len(k)))
    k = np.arange(len(free)); A = sp.csr_matrix((np.concatenate(D + [4. * np.ones(len(free))]), (np.concatenate(I + [k]), np.concatenate(J_ + [k]))), shape=(len(free),) * 2); v[free] = sla.spsolve(A.tocsc(), R); F = v.reshape(GX.shape)
    return F
_c = os.path.join('/tmp', 'kookmin_fg.npy'); _src = (os.path.getmtime(os.path.join(HERE, 'layout.py')), os.path.getmtime(os.path.abspath(__file__)))
if os.path.exists(_c) and os.path.getmtime(_c) > max(_src): FG = np.load(_c)
else: FG = solve(); np.save(_c, FG)
def fh(x, z): r = map_coordinates(FG, [np.atleast_1d(np.asarray(z, float)) - Z0, np.atleast_1d(np.asarray(x, float)) - X0], order=1, mode='nearest'); return float(r[0]) if np.ndim(x) == 0 else r
def pad_at(x, z):
    p = Point(x, z)
    for k, (g, h, w) in PADS.items():
        if g.contains(p): return h
    return None
if __name__ == '__main__':
    from PIL import Image
    gz, gx = np.gradient(FG); sl = np.hypot(gx, gz); sh = np.clip(.75 - (gx * .6 + gz * .6) * .5, .2, 1.2); c = np.clip((FG - 18) / 50, 0, 1); im = np.stack([c * 200 + 40, 200 - abs(c - .5) * 200, 220 - c * 180], -1) * sh[..., None]
    im[sl > 1.] = im[sl > 1.] * .4 + np.array([255, 0, 0]) * .6; im[~inside(SITE)] = im[~inside(SITE)] * .5; Image.fromarray(np.uint8(np.clip(im, 0, 255))).resize((NX * 2, NZ * 2)).save('/home/claude/w/sky/fg.png'); print(FG.min(), FG.max(), 'NaN', np.isnan(FG).sum())
    for n, a, b_ in [('경상관남', 950, 560), ('국제관남', 1380, 290), ('경영관남', 1950, -20), ('법학관뒤', 2750, 730), ('예술관남', 1900, -640), ('미래관남', 1400, -1050), ('도서관뒤', -1900, 2200), ('복지관길', 300, -620)]: print(n, round(fh(*U(a, b_)), 1))

# 땅 높이 자료(*_ground_data.js)를 새 자리로 다시 뽑는다: python3 ground.py 이름… (이미 옮긴 파일에 두 번 돌리지 않는다)
import sys, re, json, gzip, base64; from field import *
from scipy.ndimage import distance_transform_edt, map_coordinates
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
def dec(s, nc): d = np.frombuffer(gzip.decompress(base64.b64decode(s)), '<i2').reshape(-1, nc).astype(np.int32); return ((np.cumsum(d, 1) + 32768) % 65536 - 32768) / 100.
def enc(A): D = np.round(A * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda s, n, m: np.unpackbits(np.frombuffer(gzip.decompress(base64.b64decode(s)), np.uint8))[:n * m].reshape(m, n).astype(bool)
ebits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
def fill(A, ok): i = distance_transform_edt(~ok, return_distances=False, return_indices=True); return A[tuple(i)]
def one(d, nm):
    tx, tz, k = d['fit']; out = dict(d); moved = 0; T0, S0, c, nx, nz = d['i']; same = d['i'] == d['m']
    if not same: F = M = None
    if same: F, M, I, J = bits(d['F'], nx, nz), bits(d['M'], nx, nz), dec(d['I'], nx), dec(d['J'], nx); gx, gz = np.meshgrid(tx + k * (T0 + c * np.arange(nx)), tz + k * (S0 + c * np.arange(nz))); a, b = UV(gx, gz); A = F | M; moved = max(moved, np.hypot(a, b)[A].max())
    else: print('  ', nm, 'i≠m: 안쪽은 그대로')
    if moved > .4:
        wx, wz = (gx + a)[A], (gz + b)[A]; t0, t1, s0, s1 = [(v - o) / k for v, o in ((wx.min(), tx), (wx.max(), tx), (wz.min(), tz), (wz.max(), tz))]; n0, m0 = int(np.floor(t0)) - 2, int(np.floor(s0)) - 2; n, m = int(np.ceil((t1 - n0) / c)) + 4, int(np.ceil((s1 - m0) / c)) + 4
        hx, hz = np.meshgrid(tx + k * (n0 + c * np.arange(n)), tz + k * (m0 + c * np.arange(m))); u, v = Wi(hx, hz); q = [((v - tz) / k - S0) / c, ((u - tx) / k - T0) / c]; ok = distance_transform_edt(~A) < 3; I_, J_ = fill(I, ok), fill(J, ok)
        nn = lambda B: map_coordinates(B.astype(float), q, order=1, mode='constant', cval=0) > .5
        out['i'] = out['m'] = [n0, m0, c, n, m]; F2 = nn(F); out['F'], out['M'] = ebits(F2), ebits(nn(M) & F2 if not (M & ~F).any() else nn(M)); out['I'], out['J'] = [enc(map_coordinates(v_, q, order=1, mode='nearest')) for v_ in (I_, J_)]
        def ring(P): P = np.array(P, float); L = shapely.segmentize(shapely.LinearRing(P), 4 / k); P = np.array(L.coords)[:-1]; x, z = W(tx + k * P[:, 0], tz + k * P[:, 1]); return [[round(float((x_ - tx) / k), 2), round(float((z_ - tz) / k), 2)] for x_, z_ in zip(x, z)]
        out['edge'] = ring(d['edge'])
        if 'rings' in d: out['rings'] = [ring(r) for r in d['rings']]
    if 'o' in d:
        x0, z0, c, nx, nz = d['o']; O, Wt = dec(d['O'], nx), dec(d['W'], nx); gx, gz = np.meshgrid(x0 + c * np.arange(nx), z0 + c * np.arange(nz)); a, b = UV(gx, gz); A = Wt > .01; mo = np.hypot(a, b)[A].max()
        if mo > .4:
            wx, wz = (gx + a)[A], (gz + b)[A]; n0, m0 = int(wx.min()) - 2 * c, int(wz.min()) - 2 * c; n, m = int((wx.max() - n0) / c) + 4, int((wz.max() - m0) / c) + 4; hx, hz = np.meshgrid(n0 + c * np.arange(n), m0 + c * np.arange(m)); u, v = Wi(hx, hz); q = [(v - z0) / c, (u - x0) / c]
            W2 = map_coordinates(Wt, q, order=1, mode='constant', cval=0); O2 = map_coordinates(fill(O, A), q, order=1, mode='nearest'); O2 = np.where(distance_transform_edt(W2 <= .005) + distance_transform_edt(W2 > .005) * 0 > 0, O2, np.where(distance_transform_edt(W2 <= .005) < 1, O2, O2)); far = distance_transform_edt(W2 <= .005) * 0 + distance_transform_edt(~(W2 > .005)) > 4; O2[far] = 0
            out['o'] = [n0, m0, c, n, m]; out['O'], out['W'] = enc(O2), enc(W2)
        moved = max(moved, mo)
    return out, moved
if __name__ == '__main__':
    for nm in sys.argv[1:]:
        p = f'{ROOT}{nm}_ground_data.js'; s = open(p, encoding='utf8', newline='').read(); m = re.search(r'export const \w+ = (\{.*\});?', s); d = json.loads(m[1]); o, mv = one(d, nm); print(nm, '이동 최대', round(float(mv), 1), 'i', d['i'], '→', o['i'], 'o', d.get('o'), '→', o.get('o'))
        if o != d: open(p, 'w', encoding='utf8', newline='').write(s[:m.start(1)] + json.dumps(o, separators=(',', ':')) + s[m.end(1):])

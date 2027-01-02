# 기본 지형(수치표고)도 옮긴 만큼 따라가게 하는 높이 차이 → downtown_shift_ground_data.js(도심 것을 품어 다시 쓴다)
# W_/base.json: 게임 rawTerrainBaseY를 12 raw 격자로 뽑은 것(×100). 한 번만 돌린다: 옛 DOWNTOWN_SHIFT는 git HEAD에서 읽는다
import sys, gzip, base64, subprocess; from solve_field import *; from scipy.ndimage import map_coordinates, distance_transform_edt
dec = lambda s, nc: ((np.cumsum(np.frombuffer(gzip.decompress(base64.b64decode(s)), '<i2').reshape(-1, nc).astype(np.int32), 1) + 32768) % 65536 - 32768) / 100.
def enc(A): D = np.round(A * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
REV = os.environ.get('OLD_REV', 'c1a388e'); old = lambda f: json.loads(re.search(r'= (\{.*\});?', subprocess.run(['git', '-C', ROOT, 'show', f'{REV}:{f}'], capture_output=True, text=True, check=True).stdout)[1])
def sampler(d):
    x0, z0, c, n, m = d['o']; A = dec(d['D'], n); return lambda x, z: map_coordinates(A, [(z - z0) / c, (x - x0) / c], order=1, mode='constant', cval=0)
GS, DT = sampler(old('geumho_shift_ground_data.js')), sampler(old('downtown_shift_ground_data.js')); B = json.load(open(W_ + 'base.json')); x0, z0, c, n, m = (B[k] for k in ('x0', 'z0', 'c', 'n', 'm')); Y = np.array(B['y'], float).reshape(m, n) / 100
gx, gz = np.meshgrid(x0 + c * np.arange(n), z0 + c * np.arange(m)); u = gx.ravel().astype(float); v = gz.ravel().astype(float); qx, qz = u.copy(), v.copy()
for _ in range(5): a, b = np.concatenate([np.stack(U1(qx[i:i + 200000], qz[i:i + 200000])) for i in range(0, len(u), 200000)], 1); qx, qz = u - a, v - b
ax, az = a.reshape(m, n), b.reshape(m, n); ox, oz = gx - ax, gz - az; T = lambda x, z: map_coordinates(Y, [(z - z0) / c, (x - x0) / c], order=1, mode='nearest') + GS(x, z) + DT(x, z)
D = T(ox, oz) - Y - GS(gx, gz); keep = DT(gx, gz)      # 보정이 없는 자리는 도심 것 그대로
K = np.zeros((m, n), bool); S = open(ROOT + '/map_data.js', encoding='utf8').read(); R = S.split('export const ROAD_SEGMENTS')[1].split('\n];')[0]; disp = np.hypot(ax, az)
for l in R.split('\n'):
    q = re.search(r'a: \[(-?[\d.]+), (-?[\d.]+)\], b: \[(-?[\d.]+), (-?[\d.]+)\]', l)
    if not q: continue
    p, e = np.array([float(q[1]), float(q[2])]), np.array([float(q[3]), float(q[4])]); t = np.linspace(0, 1, max(2, int(np.hypot(*(e - p)) / 6)))[:, None]; P = p + (e - p) * t; i, j = np.round((P[:, 0] - x0) / c).astype(int), np.round((P[:, 1] - z0) / c).astype(int); ok = (i >= 0) & (j >= 0) & (i < n) & (j < m); K[j[ok], i[ok]] = True
for nm, g, d, ids in ZS:
    if d != (0, 0): K |= shapely.contains_xy(shapely.affinity.translate(g, *d), gx, gz)
K &= disp > 2.5; sm = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); w = sm((130 - distance_transform_edt(~K) * c) / 80)
K = np.zeros((m, n), bool)
for l in S.split('\n'):
    if '// [갈림목]' not in l or 'bore:' in l: continue
    P = np.array(re.findall(r'\[(-?[\d.]+), (-?[\d.]+)', l), float)
    if len(P): i, j = np.round((P[:, 0] - x0) / c).astype(int), np.round((P[:, 1] - z0) / c).astype(int); ok = (i >= 0) & (j >= 0) & (i < n) & (j < m); K[j[ok], i[ok]] = True
if K.any(): w *= sm((distance_transform_edt(~K) * c - 60) / 90)
for nm, g, d, ids in ZS:                                 # 안 움직인 단지 둘레는 지금 높이 그대로
    if d == (0, 0): w *= sm(shapely.distance(g, shapely.points(gx, gz)) / 60)
D = keep + (D - keep) * w; D[np.abs(D) < .03] = 0; J, I = np.nonzero(D); i0, i1, j0, j1 = I.min() - 1, I.max() + 2, J.min() - 1, J.max() + 2; i0, j0 = max(i0, 0), max(j0, 0); D = D[j0:j1, i0:i1]
o = {'o': [x0 + c * int(i0), z0 + c * int(j0), c, D.shape[1], D.shape[0]], 'D': enc(D)}; print(o['o'], '보정', D.min().round(1), D.max().round(1), '보통', np.abs(D[D != 0]).mean().round(2), '칸', (D != 0).sum(), 'KB', len(o['D']) // 1024)
open(ROOT + '/downtown_shift_ground_data.js', 'w', encoding='utf8').write('// 단지·도로를 브이월드 자리로 옮기며 기본 지형도 같이 옮긴 만큼의 높이 차이(raw). 도심은 tools/warp_downtown, 나머지는 tools/warp_vworld/terrain.py\nexport const DOWNTOWN_SHIFT = ' + json.dumps(o, separators=(',', ':')) + ';\n')

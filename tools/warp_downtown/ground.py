# 단지 땅 자료(통째 이동)와 기본 지형 보정(downtown_shift_ground_data.js)을 만든다: python3 ground.py base.json roads.json
# base.json: 게임 rawTerrainBaseY를 12 raw 격자로 뽑은 것 {x0,z0,c,n,m,y(×100)}, roads.json: 옮긴 뒤 map_data.js 내용. 한 번만 돌린다. SHIFT_ONLY=1이면 기본 지형 보정만 다시
import sys, os, re, json, gzip, base64; from field import *; from scipy.ndimage import map_coordinates, distance_transform_edt
R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
for f, d in () if os.environ.get('SHIFT_ONLY') else (('namsan', C['남산']), ('namsanpark', C['남산']), ('seoulstation', C['서울역앞'])):
    p = f'{R_}{f}_ground_data.js'; s = open(p, encoding='utf8', newline='').read(); k = 0
    def one(m):
        global k; v = json.loads(m[2]); v[0] = round(v[0] + d[0], 4); v[1] = round(v[1] + d[1], 4); k += 1; return f'{m[1]}{json.dumps(v, separators=(",", ":"))}'
    s = re.sub(r'("(?:fit|o)": ?)(\[[^\]]*\])', one, s); open(p, 'w', encoding='utf8', newline='').write(s); print(f, '옮긴 기준점', k)
B = json.load(open(sys.argv[1])); M = json.load(open(sys.argv[2])); x0, z0, c, n, m = (B[k] for k in ('x0', 'z0', 'c', 'n', 'm')); Y = np.array(B['y'], float).reshape(m, n) / 100
gx, gz = np.meshgrid(x0 + c * np.arange(n), z0 + c * np.arange(m)); a, b = V(gx, gz); D = map_coordinates(Y, [(gz - b - z0) / c, (gx - a - x0) / c], order=1, mode='nearest') - Y
# 도로·구역 둘레에서만(그 밖의 산비탈은 그대로)
K = np.zeros((m, n), bool)
for r in M['ROAD_SEGMENTS']:
    A, E = np.array(r['a'], float), np.array(r['b'], float)
    if not(-8700 < A[0] < -3900 and -6400 < A[1] < 2000): continue
    q = np.array(r['curve'], float) if r.get('curve') else (A + E) / 2; t = np.linspace(0, 1, max(2, int(np.hypot(*(E - A)) / 6)))[:, None]; P = A * (1 - t) ** 2 + q * 2 * t * (1 - t) + E * t ** 2; i, j = np.round((P[:, 0] - x0) / c).astype(int), np.round((P[:, 1] - z0) / c).astype(int); ok = (i >= 0) & (j >= 0) & (i < n) & (j < m); K[j[ok], i[ok]] = True
for k, gs in AREA.items():
    for g in gs: g = shapely.affinity.translate(g, *C[k]); K |= shapely.contains_xy(g, gx, gz)
for p in M['PLACES']:
    if p.get('model') and -8600 < p['x'] < -3900 and -6300 < p['z'] < 1900: i, j = round((p['x'] - x0) / c), round((p['z'] - z0) / c); K[max(0, j - 3):j + 4, max(0, i - 3):i + 4] = True
d = distance_transform_edt(~K) * c; t = np.clip((130 - d) / 80, 0, 1); D *= t * t * (3 - 2 * t)
# 터널 진입로·깎은 길은 안 옮긴 지형에 맞춰 만든 것이라 그 둘레 지형은 그대로 둔다
K = np.zeros((m, n), bool)
for l in open(R_ + 'map_data.js', encoding='utf8'):
    if '// [갈림목]' not in l or 'bore:' in l: continue
    P = np.array(re.findall(r'\[(-?[\d.]+), (-?[\d.]+)', l), float)
    if len(P): i, j = np.round((P[:, 0] - x0) / c).astype(int), np.round((P[:, 1] - z0) / c).astype(int); ok = (i >= 0) & (j >= 0) & (i < n) & (j < m); K[j[ok], i[ok]] = True
if K.any(): d = distance_transform_edt(~K) * c; t = np.clip((d - 60) / 90, 0, 1); D *= t * t * (3 - 2 * t)
D[np.abs(D) < .03] = 0; J, I = np.nonzero(D); i0, i1, j0, j1 = I.min() - 1, I.max() + 2, J.min() - 1, J.max() + 2; D = D[j0:j1, i0:i1]
def enc(A): D = np.round(A * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
o = {'o': [x0 + c * int(i0), z0 + c * int(j0), c, D.shape[1], D.shape[0]], 'D': enc(D)}; print(o['o'], '보정', D.min().round(1), D.max().round(1), '보통', np.abs(D[D != 0]).mean().round(2), 'KB', len(o['D']) // 1024)
open(R_ + 'downtown_shift_ground_data.js', 'w', encoding='utf8').write('// 도심(경복궁~광화문~시청~숭례문~서울역~남산)을 브이월드 자리로 옮기며 기본 지형도 같이 옮긴 만큼의 높이 차이(raw). tools/warp_downtown/ground.py가 만든다\nexport const DOWNTOWN_SHIFT = ' + json.dumps(o, separators=(',', ':')) + ';\n')

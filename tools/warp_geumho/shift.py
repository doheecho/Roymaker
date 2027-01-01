# 단지 자료를 얹기 전의 기본 지형(국토정보 수치표고)도 옮긴 단지·도로 둘레에서는 같은 만큼 옮긴다 → geumho_shift_ground_data.js
# (길은 기본 지형 높이를 따르는데 단지 바닥은 옛 자리 높이라, 지형을 그대로 두면 길과 단지 사이에 턱이 생긴다)
# python3 shift.py base.json now.json   base: 기본 지형 격자 {x0,z0,c,n,m,y}, now: 옮긴 뒤 도로 {r:[{a,b,curve,width}]}
import sys, json; from ground import *
from scipy.ndimage import gaussian_filter
B = json.load(open(sys.argv[1])); R = json.load(open(sys.argv[2])); x0, z0, c, n, m = (B[k] for k in ('x0', 'z0', 'c', 'n', 'm')); Y = np.array(B['y']).reshape(m, n)
gx, gz = np.meshgrid(x0 + c * np.arange(n), z0 + c * np.arange(m)); u, v = Wi(gx, gz); D = map_coordinates(Y, [(v - z0) / c, (u - x0) / c], order=1, mode='nearest') - Y; disp = np.hypot(gx - u, gz - v)
K = np.zeros((m, n), bool)
for nm in ('byeoksan', 'hiriver', 'samsung', 'sforest'):
    d = json.loads(re.search(r'export const \w+ = (\{.*\});?', open(f'{ROOT}{nm}_ground_data.js', encoding='utf8').read())[1]); tx, tz, k = d['fit']; t0, s0, dc, nx, nz = d['m']; F = bits(d['F'], nx, nz); K |= map_coordinates(F.astype(float), [((gz - tz) / k - s0) / dc, ((gx - tx) / k - t0) / dc], order=0, mode='constant', cval=0) > .5
for r in R['r']:
    a, b = np.array(r['a'], float), np.array(r['b'], float); q = np.array(r['curve'], float) if r.get('curve') else (a + b) / 2; t = np.linspace(0, 1, max(2, int(np.hypot(*(b - a)) / 3)))[:, None]; P = a * (1 - t) ** 2 + q * 2 * t * (1 - t) + b * t ** 2
    i, j = np.round((P[:, 0] - x0) / c).astype(int), np.round((P[:, 1] - z0) / c).astype(int); ok = (i >= 0) & (j >= 0) & (i < n) & (j < m); K[j[ok], i[ok]] |= disp[j[ok], i[ok]] > .8
K &= disp > .5; s = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); d = distance_transform_edt(~K) * c; r = s((66 - d) / 50) * s((1110 - gz) / 70)   # 1110 아래(힐스테이트)는 새 자리 지형으로 만든 블록이라 그대로 둔다
D = np.where(r > 0, D * r, 0); D[np.abs(D) < .02] = 0; J, I = np.nonzero(D); i0, i1, j0, j1 = I.min() - 1, I.max() + 2, J.min() - 1, J.max() + 2; D = D[j0:j1, i0:i1]
o = {'o': [x0 + c * int(i0), z0 + c * int(j0), c, D.shape[1], D.shape[0]], 'D': enc(D)}; print(o['o'], '최대', D.min().round(1), D.max().round(1), len(o['D']))
open(ROOT + 'geumho_shift_ground_data.js', 'w', encoding='utf8').write('// 금호동(벽산~금호사거리)을 기준 지도 자리로 옮기며 기본 지형도 같이 옮긴 만큼의 높이 차이(raw). tools/warp_geumho/shift.py가 만든다\nexport const GEUMHO_SHIFT = ' + json.dumps(o, separators=(',', ':')) + ';\n')

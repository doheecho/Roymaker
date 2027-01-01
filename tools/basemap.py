# 기준 지도(브이월드) 좌표 ↔ 게임 raw. 새 단지·도로는 꼭 이 식으로 자리를 잡는다(사진마다 좌표식을 새로 만들지 않는다).
# 맵 에디터의 브이월드 배경(vworld_bg.js)과 같은 식이라, 여기서 나온 자리는 에디터 배경 위에 그대로 겹친다. 실제 1m = raw 1.56(동서·남북 같음)
#   from basemap import latlon, kakao, raw_latlon, fit
#   latlon(37.54771, 127.02806) → (x, z)      kakao(505690, 1124589) → (x, z)   카카오맵 주소창·공유 좌표(WCONGNAMUL)
#   fit([((px, py), (x, z)), …]) → 사진 px를 raw로 바꾸는 함수. 회전 + 같은 배율만 허용하고, 배율이 1.56과 다르거나 점이 안 맞으면 알려 준다
import math, os, re
import numpy as np
M = 1.56
_R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); _v = open(os.path.join(_R, 'vworld_bg.js'), encoding='utf8').read(); _t = open(os.path.join(_R, 'terrain_align.js'), encoding='utf8').read()
_O = [float(v) for v in re.search(r'WM_ORIGIN = \[([\d.]+), ([\d.]+)\]', _v).groups()]; _S = [float(v) for v in re.search(r'VWORLD_SHIFT = \{ x: (-?[\d.]+), z: (-?[\d.]+)', _v).groups()]; _A = {k: float(re.search(rf'\b{k}: (-?[\d.]+)', re.search(r'TERRAIN_ALIGN = \{(.*?)\}', _t)[1])[1]) for k in ('scale', 'offsetX', 'offsetZ')}
def latlon(la, lo): R = 6378137.0; x, y = R * math.radians(lo), R * math.log(math.tan(math.pi / 4 + math.radians(la) / 2)); return (x - _O[0]) * _A['scale'] + _A['offsetX'] + _S[0], (_O[1] - y) * _A['scale'] + _A['offsetZ'] + _S[1]
def raw_latlon(x, z): R = 6378137.0; X, Y = (x - _S[0] - _A['offsetX']) / _A['scale'] + _O[0], _O[1] - (z - _S[1] - _A['offsetZ']) / _A['scale']; return math.degrees(2 * math.atan(math.exp(Y / R)) - math.pi / 2), math.degrees(X / R)
def tm_latlon(E, N, lat0=38, lon0=127, k0=1.0, FE=200000, FN=500000):      # GRS80 횡메르카토르(중부원점 EPSG:5181)
    a = 6378137.0; f = 1 / 298.257222101; e2 = f * (2 - f); ep = e2 / (1 - e2); c = (1 - e2 / 4 - 3 * e2 ** 2 / 64 - 5 * e2 ** 3 / 256)
    Mf = lambda p: a * (c * p - (3 * e2 / 8 + 3 * e2 ** 2 / 32 + 45 * e2 ** 3 / 1024) * math.sin(2 * p) + (15 * e2 ** 2 / 256 + 45 * e2 ** 3 / 1024) * math.sin(4 * p) - (35 * e2 ** 3 / 3072) * math.sin(6 * p))
    mu = (Mf(math.radians(lat0)) + (N - FN) / k0) / (a * c); e1 = (1 - math.sqrt(1 - e2)) / (1 + math.sqrt(1 - e2)); p = mu + (3 * e1 / 2 - 27 * e1 ** 3 / 32) * math.sin(2 * mu) + (21 * e1 ** 2 / 16 - 55 * e1 ** 4 / 32) * math.sin(4 * mu) + (151 * e1 ** 3 / 96) * math.sin(6 * mu)
    C = ep * math.cos(p) ** 2; T = math.tan(p) ** 2; N1 = a / math.sqrt(1 - e2 * math.sin(p) ** 2); R = a * (1 - e2) / (1 - e2 * math.sin(p) ** 2) ** 1.5; D = (E - FE) / (N1 * k0)
    return math.degrees(p - (N1 * math.tan(p) / R) * (D * D / 2 - (5 + 3 * T + 10 * C - 4 * C * C - 9 * ep) * D ** 4 / 24)), math.degrees(math.radians(lon0) + (D - (1 + 2 * T + C) * D ** 3 / 6) / math.cos(p))
def kakao(cx, cy): return latlon(*tm_latlon(cx / 2.5, cy / 2.5))
def fit(pairs, m_per_px=None, tol=3.0):
    P = np.array([p for p, _ in pairs], float); Q = np.array([q for _, q in pairs], float); a, b = P @ [1, 1j], Q @ [1, 1j]; A = np.c_[a, np.ones(len(a))]; (k, t), *_ = np.linalg.lstsq(A, b, rcond=None); e = np.abs(A @ [k, t] - b) / M
    if e.max() > tol: raise ValueError(f'점이 안 맞는다: 최대 {e.max():.1f}m (점마다 {np.round(e, 1).tolist()}) — 잘못 짚은 점을 고친다. 가로·세로 배율을 따로 늘려 맞추지 않는다')
    if m_per_px and abs(abs(k) / (M * m_per_px) - 1) > .02: raise ValueError(f'배율이 다르다: {abs(k) / M:.4f} m/px, 사진은 {m_per_px} m/px')
    return lambda x, y: ((v := k * complex(x, y) + t).real, v.imag)
if __name__ == '__main__':
    print('금호사거리(카카오)', [round(v, 1) for v in kakao(505693, 1124589)]); x, z = latlon(37.5551875, 127.0245625); print('왕복', [round(v, 7) for v in raw_latlon(x, z)]); f = fit([((0, 0), (10, 10)), ((100, 0), (166, 10)), ((0, 100), (10, 166))]); print(f(50, 50))

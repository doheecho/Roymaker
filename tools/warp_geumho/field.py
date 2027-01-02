# 금호사거리 일대(벽산·하이리버·금호삼성래미안·힐스테이트·서울숲푸르지오)를 지도상 실제 자리로 옮기는 변환.
# W(x, z): 예전 raw → 새 raw, Wi: 거꾸로, UV: 이동량. ZL 밖은 정확히 그대로다(2027-01-02 적용, README 참고)
import json, os, numpy as np, shapely
from shapely.geometry import Polygon
from scipy.interpolate import RectBivariateSpline
_d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'field.json'))); _x = _d['x0'] + _d['c'] * np.arange(_d['nx']); _z = _d['z0'] + _d['c'] * np.arange(_d['nz'])
_s = [RectBivariateSpline(_z, _x, np.array(_d[k]).reshape(_d['nz'], _d['nx'])) for k in ('dx', 'dz')]
ZL = Polygon([(90, 150), (0, 320), (-22, 405), (-112, 606), (-165, 800), (-190, 985), (-235, 1055), (-332, 1088), (-330, 1250), (-200, 1560), (-38, 1641), (68, 1654), (160, 1625), (300, 1590), (420, 1556), (520, 1510), (600, 1475), (700, 1452), (800, 1400), (1000, 1250), (1200, 700), (1130, 480), (1036, 275), (985, 85), (700, -60), (420, 5), (300, -40), (165, -90), (100, 60)]); shapely.prepare(ZL)
RAMP = 60
def UV0(x, z):
    x, z = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))); s = x.shape; x, z = x.ravel(), z.ravel(); o = np.zeros((2, len(x))); k = shapely.contains_xy(ZL, x, z)
    if k.any(): t = np.clip(shapely.distance(ZL.exterior, shapely.points(x[k], z[k])) / RAMP, 0, 1); t = t * t * (3 - 2 * t); o[:, k] = [q.ev(z[k], x[k]) * t for q in _s]
    return o[0].reshape(s), o[1].reshape(s)
# 동처럼 모양을 지킬 건물(rigid.json: 바닥 윤곽)은 가운데 이동량만큼 평행 이동하고, 거기 붙은 간판도 같은 만큼 옮긴다(UVR). 나머지는 2 raw 격자의 부드러운 이동량
Q = 2.0; GX, GZ = np.arange(-360, 1230, Q), np.arange(-120, 1672, Q)
def _grid():
    gx, gz = np.meshgrid(GX, GZ); return UV0(gx, gz)

_A, _B = _grid()
def UV(x, z):
    x, z = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))); u, v = (x - GX[0]) / Q, (z - GZ[0]) / Q; n, m = _A.shape; i, j = np.clip(u.astype(int), 0, m - 2), np.clip(v.astype(int), 0, n - 2); p, q = np.clip(u - i, 0, 1), np.clip(v - j, 0, 1)
    return [(g[j, i] * (1 - p) + g[j, i + 1] * p) * (1 - q) + (g[j + 1, i] * (1 - p) + g[j + 1, i + 1] * p) * q for g in (_A, _B)]
def W(x, z): a, b = UV(x, z); return np.asarray(x, float) + a, np.asarray(z, float) + b
def Wi(x, z):
    x, z = np.asarray(x, float), np.asarray(z, float); u, v = x.copy(), z.copy()
    for _ in range(60):
        a, b = UV(u, v); a, b = a.reshape(x.shape), b.reshape(x.shape); e = np.hypot(x - u - a, z - v - b).max(initial=0); u, v = x - a, z - b
        if e < .003: break
    return u, v
def W1(p): a, b = W(p[0], p[1]); return float(np.ravel(a)[0]), float(np.ravel(b)[0])
def rigids():                                           # [(id, 윤곽, 이동량)]. nudge.json: 좁아지며 이웃 동과 겹친 것을 조금 밀어 준 양
    D = os.path.dirname(os.path.abspath(__file__)); R = json.load(open(D + '/rigid.json')); N = json.load(open(D + '/nudge.json')); o = []
    for r in R: h = Polygon(r['hull']); a, b = UV(h.centroid.x, h.centroid.y); n = N.get(str(r['id']), (0, 0)); o.append((r['id'], h, (float(a[0]) + n[0], float(b[0]) + n[1])))
    return o
if __name__ == '__main__':
    gx, gz = np.meshgrid(np.arange(-400, 1260, 10.), np.arange(-200, 1700, 10.)); a, b = W(gx, gz); J = (np.gradient(a, 10, axis=1) * np.gradient(b, 10, axis=0) - np.gradient(a, 10, axis=0) * np.gradient(b, 10, axis=1)); print('넓이 배율', J.min().round(2), J.max().round(2)); u, v = Wi(a, b); print('거꾸로 오차', np.hypot(u - gx, v - gz).max().round(3)); print(W1((231, 1222)), W1((68, 1654)), W1((-144, 610)))

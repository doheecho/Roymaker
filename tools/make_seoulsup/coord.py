# 위치 기준 = 브이월드(EPSG:3857). vworld_bg.js와 같은 식:
#   raw = (Web Mercator − WM_ORIGIN) × 1.2367 + (227.09, −302.86) + VWORLD_SHIFT(−2, −23)      실제 1m ≒ 1.56 raw
# tools/basemap.py(공통 좌표 도구)의 kakao()와 같은 값이다(차이 0.1 raw 안). # 배치 코드(layout.py 등)는 카카오 캡처에서 딴 임시 좌표 k(1m = 1.55)로 적혀 있고, 내보낼 때 반드시 k2v로 브이월드 raw로 바꾼다.
# 게임에 이미 있는 마디(브이월드 raw)를 배치에 쓸 때는 v2k로 되돌려 쓴다.
import numpy as np
SV = 1.56
# 카카오 WCONGNAMUL(EPSG:5181 × 2.5) → 위경도 → 웹 메르카토르로 정확히 계산한 값을 이 범위에서 일차식으로 맞춘 것(최대 오차 0.11 raw)
_A = np.array([[1.00504550, -4.14986425e-04], [4.16744656e-04, 1.00930369]]); _B = np.array([2.06093442, -14.4775411]); _AI = np.linalg.inv(_A)
def k2v(p): p = np.asarray(p, float); return p[..., :2] @ _A.T + _B
def v2k(p): p = np.asarray(p, float); return (p[..., :2] - _B) @ _AI.T
g = lambda x, z: tuple(float(v) for v in v2k((x, z)))      # 게임 마디 → k
if __name__ == '__main__':                                # 정확한 식과 견줘 보기: pip install pyproj
    from pyproj import Transformer; t = Transformer.from_crs('EPSG:5181', 'EPSG:3857', always_xy=True)
    P = np.array([(x, z) for x in range(900, 3200, 100) for z in range(400, 3100, 100)], float); mx, my = t.transform((505690 + (P[:, 0] - 210) / .62) / 2.5, (1124589 - (P[:, 1] - 1130) / .62) / 2.5); q = np.stack([(mx - 14140452.565) * 1.2367 + 227.09 - 2, (4516947.625 - my) * 1.2367 - 302.86 - 23], 1); print('최대 오차 raw', np.abs(k2v(P) - q).max(), ' 되돌림', np.abs(v2k(k2v(P)) - P).max())

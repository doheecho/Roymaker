# 스카이뷰 이어 붙인 그림(sky) px → 게임 raw. 위치 기준은 브이월드(=실제 좌표) 하나뿐이다: 카카오 좌표(EPSG:5181 × 2.5) → 웹메르카토르 → raw(vworld_bg.js의 식과 VWORLD_SHIFT)
# sky = 첨부 1·2번(2560px)을 (0,853)에, 3번을 (603,0)에 놓은 좌표. 1px = 0.3333m. 아래 수는 그 변환을 한 번에 적은 것(이 구역 안 오차 0.03 raw)
import numpy as np
SHIFT = np.array((-2.0, -23.0))                         # vworld_bg.js VWORLD_SHIFT와 같아야 한다. 거기가 바뀌면 여기도 바꾼다
_O, _X, _Y = np.array((241.328, 153.374)) + SHIFT, np.array((.519325, .000171)), np.array((-.00017, .521525))
_L = np.linalg.inv(np.array([_X, _Y]))
def D_(P): P = np.atleast_2d(np.asarray(P, float)); return _O + P[:, :1] * _X + (P[:, 1:] - 853) * _Y
def D(x, y): return tuple(float(v) for v in D_([(x, y)])[0])
def P_(x, z): return tuple(float(v) for v in (np.array((x, z), float) - _O) @ _L + (0, 853))
jac = lambda x, y: 0.0                                  # 도는 각 없음(0.02도)

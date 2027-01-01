# 카카오 스카이뷰 캡처(사용자, 2027-01-01) px → 게임 raw. 무학봉 그림은 (600,50), 대현산 그림은 (250,250)부터 자른 좌표를 쓴다. 둘레 동 자리에 맞춘 식(오차 3~8). gh(금호산)는 raw를 그대로 쓴다
import numpy as np, os
SITEK = os.environ.get('SITEK', 'mh')
_M = dict(mh=([[-271.868, -1559.875], [.3882, -.0220], [.0005, .3598]], (600, 50)), dh=([[230.84893, -312.76459], [.56992, -.01722], [.00551, .63074]], (250, 250)), gh=([[0., 0.], [1., 0.], [0., 1.]], (0, 0)))
M, O_ = np.array(_M[SITEK][0]), _M[SITEK][1]
def D(x, y): v = np.array([1, x + O_[0], y + O_[1]], float) @ M; return float(v[0]), float(v[1])
def D_(*q): return [D(*p) for p in q]
def P_(x, z): q = (np.array([x, z]) - M[0]) @ np.linalg.inv(M[1:]); return float(q[0] - O_[0]), float(q[1] - O_[1])

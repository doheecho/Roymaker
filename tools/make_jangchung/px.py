# 카카오 스카이뷰 캡처(사용자, 2027-01-01, 2448×1635) px → 게임 raw. 장충단로·동호로 중심선에 맞춘 식(장충단로 오차 2 안쪽)
import numpy as np
SITEK = 'jc'
M = np.array([[-3501.9, -866.5], [.467, 0], [0, .467]])
def D(x, y): v = np.array([1, x, y], float) @ M; return float(v[0]), float(v[1])
def D_(*q): return [D(*p) for p in q]
def P_(x, z): return (x - M[0][0]) / M[1][0], (z - M[0][1]) / M[1][0]
K1 = lambda x, y: (1200 + x / 2, 150 + y / 2)           # 공원 조각(두 배로 키운 그림) → px
K2 = lambda x, y: (1260 + x / 4, 1020 + y / 4)          # 야구장 조각(네 배)

# 사용자가 준 카카오 스카이뷰 그림(2560×1600) px ↔ 게임 raw
# 그림을 카카오 좌표(EPSG:5181)에 맞춘 뒤(1px = 1.33336m, 겹친 점 854개 차이 1.5px 안) vworld_bg.js와 같은 식으로 raw로 바꿔 일차식으로 푼 것(남는 차이 0.34 raw)
import json, os, numpy as np
from scipy.ndimage import map_coordinates
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../')
S = 1.56                                     # 실제 1m = 1.56 raw(가로). 땅 높이는 1m ≈ 1 raw
F_ = np.array([[2.0777613010, .0023248759, -20329.7696083], [-.0023347202, 2.0865590710, -3858.4767756]])
_I = np.linalg.inv(F_[:, :2])
def D(x, y): return float(F_[0] @ (x, y, 1)), float(F_[1] @ (x, y, 1))
def D_(*q): return [D(*p) for p in q]
def PX(x, z): v = _I @ (np.array([x, z], float) - F_[:, 2]); return float(v[0]), float(v[1])
M1 = 1.33336                                 # 그림 1px의 실제 미터
_n = dict(np.load(HERE + '/natural.npz')); _G = _n['r'] / 10   # 만들기 전 게임 땅(4 raw 격자) — 다시 뽑지 말 것
def nat(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float))
    return map_coordinates(_G, [(z - _n['z0']) / _n['c'], (x - _n['x0']) / _n['c']], order=1, mode='nearest')
n1 = lambda x, z: float(nat(x, z)[0])

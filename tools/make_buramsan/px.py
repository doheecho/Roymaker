# 카카오 스카이뷰 캡처(사용자, 2027-01-02, 2560×1600) px → 게임 raw. 기준 지도(tools/basemap.py)에 맞춘 식:
# 카카오맵에서 좌표 517788, 1154442에 표시를 찍어 본 화면과 캡처를 특징점으로 맞추니 그 점이 캡처의 (1426.4, 611.5) px이고 1m = 3.0004 px이다
import os, sys
import numpy as np
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); import basemap as _bm
_o, _s = _bm.kakao(517788, 1154442), 1.5620 / 3.0004    # 이 위도에서 웹 메르카토르 1m = raw 1.562
M = np.array([[_o[0] - _s * 1426.4, _o[1] - _s * 611.5], [_s, 0], [0, _s]])
def D(x, y): return float(M[0][0] + M[1][0] * x), float(M[0][1] + M[2][1] * y)
def D_(*q): return [D(*p) for p in q]
def P_(x, z): return (x - M[0][0]) / M[1][0], (z - M[0][1]) / M[2][1]
_k = lambda ox, oy, s: lambda *q: [(ox + x / s, oy + y / s) for x, y in q]      # 확대해서 본 조각의 좌표 → px
F = _k(0, 0, 2419 / 2560)                               # 폭 2419로 줄여 본 전체 그림
A = _k(1230, 360, 2.6)                                  # 갤러리·나비정원·카페
B = _k(1100, 640, 2.4)                                  # 철쭉동산
C = _k(1380, 950, 2.6)                                  # 산림치유센터·유아숲
E = _k(1850, 1360, 3)                                   # 피크닉장
K = _k(800, 1160, 3.2)                                  # 주차장

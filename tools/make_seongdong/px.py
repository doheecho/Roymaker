# 성동고 일대 스카이뷰(카카오, 원본 2560px) → 게임 raw (하이베르 스카이뷰와 맞춘 오차 0.15px). 실제 1m = raw 1.56
from math import radians, cos, sin
K = .526510; A0 = (-805.3510, -2085.1243)
def D(x, y): return (A0[0] + K * x, A0[1] + K * y)
def D_(*q): return [D(*p) for p in q]
def P_(x, z): return ((x - A0[0]) / K, (z - A0[1]) / K)
def fr(a, ox, oy): c, n = cos(radians(a)), sin(radians(a)); return lambda u, v: (ox + u * c - v * n, oy + u * n + v * c)      # 골목 방향으로 돌린 좌표 → px
FS = fr(13, 930, 580); FC = fr(15, 530, 890); FN = fr(12, 997, 528); FA = fr(14, 765, 465); FE = fr(12, 893, 940); FF = fr(12, 856, 1055); FG = fr(-21, 473, 972); FW = fr(13, 473, 972)

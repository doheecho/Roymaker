# 금호삼성래미안 일대 스카이뷰(카카오, 세로 215px 아래부터) px → 게임 raw. 금호벽산 동 다섯 개와 독서당로55길에 맞춘 식(어긋남 1~3). 실제 1m = raw 1.56
from math import radians, cos, sin
KX, KZ = .49942, .55516; A0 = (98.653, 556.17)
def D(x, y): return (A0[0] + KX * x, A0[1] + KZ * y)
def D_(*q): return [D(*p) for p in q]
def P_(x, z): return ((x - A0[0]) / KX, (z - A0[1]) / KZ)

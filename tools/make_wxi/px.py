# 카카오 스카이뷰 캡처(왕십리자이, 폭 2419로 본 px) → 게임 raw. 풍림아이원 동 자리에 맞춘 식(오차 0.6 안쪽). 실제 1m = raw 1.56
P = (-688.99, -1547.27, .559746, -.004879, .002706, .558181)
def D(x, y): return (P[0] + P[2] * x + P[3] * y, P[1] + P[4] * x + P[5] * y)
def D_(*q): return [D(*p) for p in q]
def U(X, Z): a, b, c, d = P[2:]; k = a * d - b * c; u, v = X - P[0], Z - P[1]; return ((d * u - b * v) / k, (a * v - c * u) / k)

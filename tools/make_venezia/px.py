# 카카오 스카이뷰(Screenshot_20270101_174938, 폭 2448px) px → 게임 raw. 청계천로 남쪽·난계로 길 선에 맞춘 식(어긋남 1~4). 실제 1m = raw 1.56
K = .26611; A0 = (-384.12 - K * 1224, -2838.26 - K * 800)
def D(x, y): return (A0[0] + K * x, A0[1] + K * y)
def D_(*q): return [D(*p) for p in q]
def P_(x, z): return ((x - A0[0]) / K, (z - A0[1]) / K)

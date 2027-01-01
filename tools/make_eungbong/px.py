# 응봉동 스카이뷰(카카오, 2560×1600) px → 게임 raw. 게임 배경 위성(img/editor_naver/sat_core)에 특징점 146개로 맞춘 식(기울기 0). 실제 1m = raw 1.56
KX = KZ = .5208; A0 = (626.8, 11.4)
def D(x, y): return (A0[0] + KX * x, A0[1] + KZ * y)
def D_(*q): return [D(*p) for p in q]
def P_(x, z): return ((x - A0[0]) / KX, (z - A0[1]) / KZ)

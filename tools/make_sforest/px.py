# 서울숲푸르지오 1·2차 좌표식 — 자리의 기준은 브이월드 지도(tools/basemap.py와 같은 식: 실제 1m = raw 1.56, 동서·남북 같은 배율)
# D·E1·N: 배치를 적을 때 쓴 카카오 지도 px → raw. 브이월드 건물 윤곽 30개 동에 맞춘 닮은꼴 변환 하나(남는 차이 약 1m)
_K, _T = complex(0.43614267, 0.00249917), complex(-390.48172, 1423.76361)
def D(x, y): w = complex(x, y) * _K + _T; return (w.real, w.imag)
E1 = D
def N(x, y): return D(x, y - 720)                       # 북쪽 그림(2차 북반부) px
def P_(x, z): w = (complex(x, z) - _T) / _K; return (w.real, w.imag)      # raw → px(점검 그림용)
def V(cx, cz, s=4.): return lambda x, y: (round((x - 756) * 1.12897 / s + cx, 2), round((y - 405) * 1.1284 / s + cz, 2))      # 브이월드 화면(가운데 raw, 확대)에서 잰 점
VA, VB, VC, VE, VF, VJ, VH = V(-230, 1610), V(-230, 1800), V(-20, 1680), V(0, 1500), V(0, 1310), V(40, 1680, 8), V(-420, 1840, 2.4)

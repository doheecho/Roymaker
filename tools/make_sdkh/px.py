# 스카이뷰(카카오, 20m = 93px로 본 화면)에서 잰 점 → 게임 raw. 기준은 브이월드(../../vworld_bg.js와 같은 식): 위도·경도를 아는 두 점(핀)으로 맞췄다
from math import radians, log, tan, pi
WM, SC, OFF, SH = (14140452.565, 4516947.625), 1.2367, (227.09, -302.86), (-2, -23)      # vworld_bg.js WM_ORIGIN · terrain_align.js · VWORLD_SHIFT
def LL(lat, lng): return ((radians(lng) * 6378137 - WM[0]) * SC + OFF[0] + SH[0], (WM[1] - 6378137 * log(tan(pi / 4 + radians(lat) / 2))) * SC + OFF[1] + SH[1])
P1, P2, Q1, Q2 = (275., 485.5), (862., 1379.2), LL(37.5646, 127.0247), LL(37.5629, 127.0261)
_u, _v = complex(*P2) - complex(*P1), complex(*Q2) - complex(*Q1); R = _v / _u      # 크기와 (아주 작은) 회전
def D(x, y): q = complex(*Q1) + (complex(x, y) - complex(*P1)) * R; return (q.real, q.imag)
def D_(*q): return [D(*p) for p in q]
def U(X, Z): q = complex(*P1) + (complex(X, Z) - complex(*Q1)) / R; return (q.real, q.imag)
P_, K = U, abs(R)
if __name__ == '__main__': print(R, abs(R), D(275, 485.5), D(862, 1379.2))

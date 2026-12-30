# 정문(난계로24길 쪽) — 사용자 GLB를 길에 맞춰 놓는다. 앞(+z)이 24길을 본다. 길은 GLB의 왼쪽 기둥(x=-9)과 경비실(x=6.4) 사이
from ground import *
_p = GR.line.interpolate(GR.line.project(Point(D(816, 414)))); _q = GR.line.interpolate(GR.line.project(Point(D(816, 414))) + 6); _n = np.array((_q.x - _p.x, _q.y - _p.y)); _n /= np.hypot(*_n)      # 북쪽(24길)으로 나가는 방향
_s = 1.12; _r = degrees(atan2(_n[0], _n[1])); _u = turn((1, 0), _r); _ax = -1.6 * _s * S
GATE = (round(_p.x - _u[0] * _ax, 1), round(_p.y - _u[1] * _ax, 1), round(_r, 1), round(_s, 3), round(float(OUT(_p.x + _u[0] * 14, _p.y + _u[1] * 14)[0]) - .15, 2))
if __name__ == '__main__': print(GATE)

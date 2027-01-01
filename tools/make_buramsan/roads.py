# 둘레 도로. 한글비석로는 이미 있는 길인데 굽은 곳이 기준 지도보다 북쪽으로 약 14m 밀려 있어 제자리로 옮기고, 한글비석로12길 어귀에서 둘로 나눈다. 12길은 새로 놓는다
import numpy as np
from shapely.geometry import LineString
from px import D, F
R1 = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1)); f = lambda x, y: R1(D(*F((x, y))[0]))
MW, MS = 24, 5; SO, NO = (7435.2, -17171.4), (7003.9, -17958.9)      # 그대로 두는 남쪽·북서쪽 끝
GONE = [(SO, (7436., -17641.4)), ((7436., -17641.4), (7261.2, -17862.8)), (NO, (7261.2, -17862.8))]      # 지우는 옛 토막
A0, AC, A1 = (f(739, 478)[0], f(739, 478)[1]), f(744, 172), f(416.6, 78)
bz = lambda a, b, c, t: (1 - t) ** 2 * np.array(a) + 2 * t * (1 - t) * np.array(b) + t * t * np.array(c)
ZJ = f(0, 346.5)[1]; TJ = min(np.linspace(0, 1, 4001), key=lambda t: abs(bz(A0, AC, A1, t)[1] - ZJ)); J = R1(bz(A0, AC, A1, TJ)); _m = lambda a, b, t: R1(np.array(a) + (np.array(b) - a) * t); C1, C2 = _m(A0, AC, TJ), _m(AC, A1, TJ)
MAIN = [(SO, None, A0), (A0, C1, J), (J, C2, A1), (A1, None, NO)]; KEEPX = [(SO, (7435.6, -17098.4), (7393.5, -17034.3))]
X12 = f(1180, 0)[0]; NEW = [(J, None, (7555., ZJ)), ((7555., ZJ), None, (X12 - 21, ZJ)), ((X12 - 21, ZJ), (X12, ZJ), (X12, ZJ + 21)), ((X12, ZJ + 21), None, (X12, f(0, 500)[1])), ((X12, f(0, 500)[1]), None, (X12, f(0, 622)[1]))]; NEW = [tuple(None if q is None else R1(q) for q in n) for n in NEW]; NW, NS = 9, 3
def keep():
    q = lambda a, c, b: LineString([bz(a, c or tuple((np.array(a) + b) / 2), b, t) for t in np.linspace(0, 1, 16)])
    return [(q(*m), MW / 2 + MS) for m in MAIN + KEEPX] + [(q(*n), NW / 2 + NS) for n in NEW]
if __name__ == '__main__': print(MAIN, NEW)

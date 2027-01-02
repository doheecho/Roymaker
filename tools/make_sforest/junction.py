# 금호로 삼거리·뚝섬로 본선 서쪽(고가·옹벽 길·오르내림길): make_hillstate가 처음 놓은 것을 브이월드 자리로 다시 놓는다. 높이 규칙은 그대로
import numpy as np, shapely
from math import *
from shapely.geometry import LineString, Point, Polygon
from scipy.interpolate import PchipInterpolator
R1 = lambda p: tuple(float(v) for v in np.round(p, 1))
def bez(a, b, c=None, n=14):
    a, b = np.array(a, float), np.array(b, float); c = (a + b) / 2 if c is None else np.array(c, float); t = np.linspace(0, 1, n)[:, None]; return (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b
def chain(P):
    N = [np.array(p, float) for p in P]
    if len(N) == 2: return [(R1(N[0]), R1(N[1]), None)]
    m = [N[0]] + [(N[i] + N[i + 1]) / 2 for i in range(1, len(N) - 2)] + [N[-1]]; return [(R1(m[i]), R1(m[i + 1]), R1(N[i + 1])) for i in range(len(m) - 1)]
def pw(pts): xs, ys = zip(*pts); f = PchipInterpolator(xs, ys) if len(xs) > 2 else (lambda d: np.interp(d, xs, ys)); return lambda d: f(np.clip(d, xs[0], xs[-1]))
class JR:
    def __init__(s, name, segs, w, sw, lanes, f=None, ex=''): s.name, s.segs, s.w, s.sw, s.lanes, s.ex, s.f = name, segs, w, sw, lanes, ex, f; s.line = LineString(np.vstack([bez(*g)[(0 if i == 0 else 1):] for i, g in enumerate(segs)]))
    def d(s, p): return s.line.project(Point(p))
JS = (30.0, 1655.0); JU = (20.0, 1733.2); G0, W0, DK = -43.5, -47.0, -33.9      # 삼거리 · 굴다리 남쪽 끝 · 땅·서쪽 끝·고가 높이
WJ = (-131.5, 1851.0); WN = (-163.0, 1887.0); JB = (-147.0, 1850.0); WE = (-434.2, 2126.4); BW = (4.0, 1720.2)      # 본선 서쪽 끝 · 오르내림길이 만나는 곳 · 1차 후문 어귀 · 옛 길에 잇는 마디 · 고가 서쪽 끝
E0 = (181.9, 1642.7)                                    # 여기서 동쪽(용비교)은 힐스테이트가 놓은 그대로
RM = JR('뚝섬로', [(WJ, (-100.5, 1817.2), None), ((-100.5, 1817.2), (-71.1, 1786), (-86, 1801.6)), ((-71.1, 1786), (-40.1, 1756.2), (-55.9, 1770.2)), ((-40.1, 1756.2), (-7.7, 1729.3), (-24.3, 1742.2)), ((-7.7, 1729.3), BW, None), (BW, (27.7, 1706.5), (15.4, 1712.9)), ((27.7, 1706.5), (100, 1672.1), (62.8, 1687)), ((100, 1672.1), (140.6, 1656.5), (120.2, 1663.8)), ((140.6, 1656.5), E0, (161.1, 1649.2))], 24, 1.2, 6)
B0, B1 = RM.d(BW), RM.d((100, 1672.1)); _hw = W0 + .5
RM.f = pw([(0, _hw), (40, W0 + 1.5), (B0 - 4, DK - .3), (B0 + 10, DK), (B1, DK), (B1 + 16, DK - .2), (RM.d(E0) + 30, -36.6)])
def offs(d0, d1, o, n=7):                                 # 본선에서 o만큼 비껴 가는 점(+ = 북쪽)
    P = []
    for t in np.linspace(0, 1, n):
        d = d0 + (d1 - d0) * t; a, b = [np.array(RM.line.interpolate(v).coords[0]) for v in (max(0, d - .5), d + .5)]; u = (b - a) / np.hypot(*(b - a)); P.append(tuple((a + b) / 2 + np.array((u[1], -u[0])) * (o(t) if callable(o) else o)))
    return P
RW = 8.4; ONE = 'oneway: 1, '
RNE = JR('뚝섬로 → 금호로', [((115.6, 1646.9), (67, 1662.8), (92, 1655.5)), ((67, 1662.8), JS, (47, 1668.5))], RW, .8, 1, lambda d: np.full(np.shape(d), G0), ONE)
RNW = JR('금호로 → 옥수동', chain([JS, (11, 1666), (4.5, 1686)] + offs(RM.d((-5, 1727)), 12, lambda t: 17.6 - 5.5 * t ** 3) + [JB]), RW, .8, 1, None, ONE)
RNW2 = JR('금호로 → 옥수동', [(JB, (-155, 1862), None)], RW, .8, 1, None, ONE)
RSW = JR('옥수동 → 금호로', [((-122.5, 1859), (-86.2, 1819.3), (-104, 1838)), ((-86.2, 1819.3), (-48.8, 1786.7), None), ((-48.8, 1786.7), (-11, 1754.7), (-30.3, 1770.3)), ((-11, 1754.7), JU, (3, 1744.5))], RW, .8, 1, None, ONE)
RSE = JR('금호로 → 용비교', [(JU, (76, 1709), (48, 1719.5)), ((76, 1709), (112.8, 1688.2), (94.3, 1698.4))], RW, .8, 1, lambda d: np.full(np.shape(d), G0), ONE)
RU = JR('금호로 굴다리', [(JS, (27.6, 1690), (29.6, 1672)), ((27.6, 1690), JU, (25, 1712))], 18, 1.6, 4, lambda d: np.full(np.shape(d), G0))
L = RNW.line.length; RNW.f = pw([(0, G0), (40, G0), (L - 10, W0 + .3), (L, W0 + .2)]); L = RSW.line.length; RSW.f = pw([(0, W0 + .3), (4, W0 + .3), (L - 26, G0), (L, G0)])
FLOOR = [(4, 1664), (46, 1640), (92, 1634), (114, 1641), (106, 1667), (96, 1698), (86, 1724), (54, 1738), (12, 1749), (-8, 1741), (-4, 1716), (-3, 1690)]
def strip(name, r, d0, d1, wl, wr, step=16, walls='1010'):
    ds = np.linspace(d0, d1, max(2, int(round((d1 - d0) / step)) + 1)); o = []; E = []
    for d in ds: a, b = r.line.interpolate(max(0, d - 1)), r.line.interpolate(min(r.line.length, d + 1)); u = np.array((b.x - a.x, b.y - a.y)); u /= np.hypot(*u); n = np.array((u[1], -u[0])); c = np.array(r.line.interpolate(d).coords[0]); E.append((c + n * wl, c - n * wr, float(r.f(d))))
    for i, ((a, b, h), (c, e, g)) in enumerate(zip(E, E[1:])): o.append((f'{name} {i + 1}', [(*R1(a), round(h, 2)), (*R1(c), round(g, 2)), (*R1(e), round(g, 2)), (*R1(b), round(h, 2))], walls))
    return o
SHAPES = [('금호로 삼거리 바닥', [(*p, G0) for p in FLOOR], '000011100000')]; _w = RW / 2 + 1.3
for r, a, b in ((RNW, 34, 12), (RSW, 6, 22)): q = strip(r.name, r, a, r.line.length - b, _w, _w); q[0] = (*q[0][:2], '1011'); q[-1] = (*q[-1][:2], '1110'); SHAPES += q
q = strip('뚝섬로 서쪽 오르막', RM, 0, B0, 13, 13); q[-1] = (*q[-1][:2], '1110'); SHAPES += q
NAMES = {n.rsplit(' ', 1)[0] if n[-1].isdigit() else n for n, _, _ in SHAPES}

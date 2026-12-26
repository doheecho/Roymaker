"""원래 지형 높이(base.npz: 10 raw 격자)와 물길 높이"""
import os, math, numpy as np, layout as Y
_d = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'base.npz')); _x, _z, _H = _d['xs'], _d['zs'], _d['H'] + Y.DATUM
def base(x, z):
    i, j = (x - _x[0]) / 10, (z - _z[0]) / 10; a, b = int(i), int(j); p, q = i - a, j - b
    return float((_H[b, a] * (1 - p) + _H[b, a + 1] * p) * (1 - q) + (_H[b + 1, a] * (1 - p) + _H[b + 1, a + 1] * p) * q)
def stream_line(step=9):
    """물길 가운데 선 [(x, z, 둑 높이)] — 모퉁이를 둥글리고, 물이 거꾸로 오르지 않게 높이를 고른다"""
    P = Y.STREAM
    for _ in range(2): P = [P[0]] + [q for a, b in zip(P, P[1:]) for q in ((a[0] * .75 + b[0] * .25, a[1] * .75 + b[1] * .25), (a[0] * .25 + b[0] * .75, a[1] * .25 + b[1] * .75))] + [P[-1]]
    D = [0]
    for a, b in zip(P, P[1:]): D.append(D[-1] + math.dist(a, b))
    n = round(D[-1] / step); t = np.linspace(0, D[-1], n + 1); X, Z = np.interp(t, D, [p[0] for p in P]), np.interp(t, D, [p[1] for p in P])
    H = np.array([min(base(x + a, z + b) for a, b in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -3))) for x, z in zip(X, Z)]); H = np.minimum.accumulate(H)
    return [(float(x), float(z), float(h)) for x, z, h in zip(X, Z, H)]

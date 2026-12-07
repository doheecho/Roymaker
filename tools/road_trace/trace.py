import numpy as np, heapq, json, sys
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from skimage.morphology import skeletonize

sk = np.load('sk_main.npy')
ys, xs = np.nonzero(sk)
P = np.stack([xs, ys], 1).astype(float)  # (x, y)
idx = {(int(x), int(y)): i for i, (x, y) in enumerate(P)}
N = len(P)
# adjacency
nbrs = [[] for _ in range(N)]
for i, (x, y) in enumerate(P.astype(int)):
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            if dx == 0 and dy == 0: continue
            j = idx.get((x + dx, y + dy))
            if j is not None: nbrs[i].append((j, (dx * dx + dy * dy) ** 0.5))
deg = np.array([len(n) for n in nbrs])
tree = cKDTree(P)
# gap jumps between different skeleton components (labels/junctions break the band)
from scipy import ndimage as _ndi
_lab, _n = _ndi.label(sk, structure=np.ones((3, 3)))
comp = _lab[ys, xs]
# component-level links: closest pixel pair for every component pair; keep pairs < 150 px plus a
# minimum spanning tree so the whole network is connected (long jumps are expensive: x2.5)
from scipy.sparse.csgraph import minimum_spanning_tree
M = np.full((_n + 1, _n + 1), np.inf); PAIR = {}
for c in range(1, _n + 1):
    mine = np.nonzero(comp == c)[0]
    ct = cKDTree(P[mine])
    others = np.nonzero(comp > c)[0]
    if not len(others): continue
    d, k = ct.query(P[others])
    for cc in np.unique(comp[others]):
        sel = comp[others] == cc
        a = np.argmin(np.where(sel, d, np.inf))
        M[c, cc] = d[a]; PAIR[(c, cc)] = (others[a], mine[k[a]])
W = np.where(np.isfinite(M), M + 1e-3, 0)
mst = minimum_spanning_tree(W).toarray()
for (c, cc), (o, m) in PAIR.items():
    if M[c, cc] < 320 or mst[c, cc] > 0 or mst[cc, c] > 0:
        dd = M[c, cc]
        nbrs[o].append((m, dd * 2.5)); nbrs[m].append((o, dd * 2.5))
def densify(V, step=3.0):
    out = [V[0]]
    for a, b in zip(V[:-1], V[1:]):
        L = np.hypot(*(b - a)); n = max(1, int(L / step))
        for k in range(1, n + 1): out.append(a + (b - a) * k / n)
    return np.array(out)

def route(via, sidefn=None, wrong_pen=0.0, corridor=None):
    via = densify(np.array(via, float))
    vt = cKDTree(via)
    dist, vi = vt.query(P)
    # cost per unit length
    w = 1.0 + np.minimum((dist / 60.0) ** 2, 3.0)
    if sidefn is not None:
        w = w + wrong_pen * (sidefn > 0)
    s = tree.query(via[0])[1]; t = tree.query(via[-1])[1]
    D = np.full(N, np.inf); prev = np.full(N, -1); D[s] = 0
    pq = [(0.0, s)]
    while pq:
        d, i = heapq.heappop(pq)
        if d > D[i]: continue
        if i == t: break
        for j, L in nbrs[i]:
            nd = d + L * 0.5 * (w[i] + w[j])
            if nd < D[j]: D[j] = nd; prev[j] = i; heapq.heappush(pq, (nd, j))
    path = [t]
    while path[-1] != s and prev[path[-1]] >= 0: path.append(prev[path[-1]])
    path = path[::-1]
    return P[path], via

def signed_side(points, via):
    """+ = right side of via direction (image coords: x right, y down)"""
    vt = cKDTree(via)
    _, k = vt.query(points)
    k = np.clip(k, 0, len(via) - 2)
    a = via[k]; b = via[k + 1]
    d = b - a; v = points - a
    # right of direction in screen coords (y down): cross = d.x*v.y - d.y*v.x > 0 => right
    return d[:, 0] * v[:, 1] - d[:, 1] * v[:, 0]

# 선로 묶음 가운데 선을 공개 지도 선로에 맞춘다 → rails.json {번호: [[x, z], …]}
import json, sys; from field import *; from scipy.spatial import cKDTree
W_ = '/home/claude/w/'; import gzip; O = json.load(gzip.open(W_ + 'osm.json.gz')); md = json.load(open('/home/claude/md.json'))
def dens(g, st=6.):
    g = np.array(g, float); o = []
    for a, b in zip(g[:-1], g[1:]):
        n = max(1, int(np.hypot(*(b - a)) / st)); o += [(a + (b - a) * (i + .5) / n, (b - a) / (np.hypot(*(b - a)) + 1e-9)) for i in range(n)]
    return np.array([p for p, _ in o]).reshape(-1, 2), np.array([u for _, u in o]).reshape(-1, 2)
K = {}
for k in ('rail', 'subway'):
    P = []; U = []; I = []
    for w in O['rw']:
        if w['t'] == 'way' and w['k'] == k and w['b'] != 't': p, u = dens(w['g']); P.append(p); U.append(u); I.append(np.full(len(p), w['i']))
    K[k] = (np.vstack(P), np.vstack(U), np.concatenate(I)); K[k] += (cKDTree(K[k][0]),)
def crossings(kind, p, d, R):
    P, U, I, T = K[kind]; j = np.array(T.query_ball_point(p, R + 6), int)
    if not len(j): return []
    j = j[abs(U[j] @ d) > .96]; e = P[j] - p; al = abs(e @ d); pe = e @ np.array([-d[1], d[0]]); k = (al < 4.5) & (abs(pe) < R); o = {}
    for w, v in zip(I[j][k], pe[k]): o.setdefault(w, []).append(v)
    return sorted(float(np.mean(v)) for v in o.values())
if __name__ == '__main__':
    from solve_field import U1
    rep = []
    for i, r in enumerate(md['RAILWAYS']):
        kind = 'subway' if r['name'][1:3] == '호선' else 'rail'; q = np.array(r['pts'], float); a, b = U1(q[:, 0], q[:, 1]); q2 = q + np.c_[a, b]; p, u = dens(q2, 25); hw = (r.get('tracks', 2) - 1) * r.get('gap', 6) / 2
        v = [crossings(kind, x, d, hw + 30) for x, d in zip(p, u)]; c = [np.mean(x) if x else np.nan for x in v]; n = [len(x) for x in v]; two = [((x[i_] + x[i_ + 1]) / 2) for x in v if len(x) >= 2 for i_ in [min(range(len(x) - 1), key=lambda k: abs(x[k] + x[k + 1]))]]
        print(i, r['name'][:22], r.get('tracks'), 'n', len(p), '줄 수', np.median(n), '평균자리', np.round(np.nanpercentile(c, [10, 50, 90]), 1) if np.isfinite(c).any() else None, '가까운 두 줄', np.round(np.percentile(two, [10, 50, 90]), 1) if two else None)
    # ── 맞추기: 점마다 옆 이동량을 한꺼번에 푼다
    import scipy.sparse as sp; from scipy.sparse.linalg import spsolve
    from solve_field import ZS
    V = {}; X = []; RW = md['RAILWAYS']; key = lambda p: (round(p[0], 1), round(p[1], 1))
    for r in RW:
        for p in r['pts']:
            if key(p) not in V: V[key(p)] = len(X); X.append(p)
    X = np.array(X, float); a, b = U1(X[:, 0], X[:, 1]); B0 = np.c_[a, b]; ST = {'용산역': 0, '이촌역': 0, '서빙고역': 0, '한남역': 0, '남영역': 0}; stz = [(z[1].buffer(14), z[2]) for z in ZS if z[0] in ST]; hold = np.zeros(len(X), bool)
    for g, d in stz: k = shapely.contains_xy(g, X[:, 0], X[:, 1]); B0[k] = d; hold |= k
    for x, z, rr in ((-748, 2430, 190), (1407, 806, 200), (-7400, -300, 480), (1900, -1200, 420), (3300, -4500, 480)): hold |= np.hypot(X[:, 0] - x, X[:, 1] - z) < rr      # 옥수·응봉·서울역·왕십리·청량리역 끝
    D = B0.copy()
    for it, R in enumerate((34, 24, 16, 12)):
        I, J, W, B = [], [], [], []; n = 0; sr = []
        def add(c, rhs, w):
            global n
            for j, v in c: I.append(n); J.append(j); W.append(w * v)
            B.append(w * rhs); n += 1
        for r in RW:
            kind = 'subway' if r['name'][1:3] == '호선' else 'rail'; ids = [V[key(p)] for p in r['pts']]; nt = r.get('tracks', 2); gp = r.get('gap', 6)
            for i, j in zip(ids[:-1], ids[1:]):
                p, q = X[i] + D[i], X[j] + D[j]; L = np.hypot(*(q - p)); d = (q - p) / L; nv = np.array([-d[1], d[0]])
                for k in (0, 1): add([(2 * i + k, 1), (2 * j + k, -1)], B0[i, k] - B0[j, k], 1.5 / (L / 40) ** .5)
                for t in (np.arange(max(1, int(L / 25))) + .5) / max(1, int(L / 25)):
                    x = p + (q - p) * t; c = crossings(kind, x, d, (nt - 1) * gp / 2 + R)
                    if nt <= 2 or (nt <= 4 and len(c) < 4): c2 = [(c[u] + c[u + 1]) / 2 for u in range(len(c) - 1) if 4.5 < c[u + 1] - c[u] < 12]; v = min(c2, key=abs) if c2 else None
                    elif len(c) >= nt - 1: m = min(range(len(c) - nt + 2), key=lambda u: abs(np.mean(c[u:u + nt - (1 if len(c) < nt else 0)]))); v = float(np.mean(c[m:m + nt]))
                    else: v = None
                    if v is None or abs(v) > R: continue
                    sr.append(abs(v)); w = 1 / (1 + (v / 10) ** 2) ** .5; rhs = v + sum(f * (nv @ D[g]) for g, f in ((i, 1 - t), (j, t))); add([(2 * g + k, f * nv[k]) for g, f in ((i, 1 - t), (j, t)) for k in (0, 1)], rhs, w)
        for i in range(len(X)):
            for k in (0, 1): add([(2 * i + k, 1)], B0[i, k], 60 if hold[i] else .15)
        M = sp.csr_matrix((W, (I, J)), shape=(n, 2 * len(X))); D = spsolve((M.T @ M).tocsc(), M.T @ np.array(B)).reshape(-1, 2); print(it, '옆 어긋남', np.percentile(sr, [50, 90, 99]).round(1), len(sr))
    json.dump({str(i): [[round(float(X[V[key(p)]][k] + D[V[key(p)]][k]), 1) for k in (0, 1)] for p in r['pts']] for i, r in enumerate(RW)}, open(W_ + 'rails.json', 'w')); print('움직인 양', np.percentile(np.hypot(*D.T), [50, 90, 99, 100]).round(1))

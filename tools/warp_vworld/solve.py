# 도로 마디를 공개 지도 중심선(브이월드와 같은 좌표)에 맞춘다 → out/nodes.json (옛 마디 → 새 마디), out/curves.json. 도로 모양은 부드럽게만 바뀐다
import json, sys, re, collections; from field import *; sys.path.insert(0, '/home/claude/w'); from rreg import P, U, A, CP, CU, CA, TC, TO
import scipy.sparse as sp; from scipy.sparse.linalg import spsolve, cg
W_ = '/home/claude/w/'; HU = json.load(open(W_ + 'hulls.json')); md = json.load(open('/home/claude/md.json')); S = open(ROOT + '/map_data.js', encoding='utf8').read()
tags = {int(m[1]): m[2] for m in re.finditer(r'\n\s*\{ id: (\d+), name[^\n]*// ?\[([^\]]+)\]', S)}
rl = [l for l in S.split('export const ROAD_SEGMENTS')[1].split('\n];')[0].split('\n') if re.match(r'\s*\{', l)]; RS = md['ROAD_SEGMENTS']; assert len(rl) == len(RS); RT = [(re.search(r'// ?\[([^\]]+)\]', l) or [0, '-'])[1] for l in rl]
zs = build(HU, tags); zs = [z for z in zs if z[1] is not None]; print('구역', len(zs), [(z[0], round(z[1].area / 1e4), len(z[3])) for z in zs][:60])
key = lambda p: (round(p[0], 1), round(p[1], 1)); N = {}; X = []
for r in RS:
    for k in 'ab':
        q = key(r[k])
        if q not in N: N[q] = len(X); X.append(r[k])
# 1.1 안에서 거의 겹친 마디는 하나로 움직인다
from scipy.spatial import cKDTree
X = np.array(X, float); T = cKDTree(X); par = np.arange(len(X))
def fd(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
for i, j in T.query_pairs(1.6): par[fd(i)] = fd(j)
root = np.array([fd(i) for i in range(len(X))]); na = [root[N[key(r['a'])]] for r in RS]; nb = [root[N[key(r['b'])]] for r in RS]
u0 = np.array(idw(zs, [], X[:, 0], X[:, 1])[:2]).T
deg = collections.defaultdict(set)
for i, r in enumerate(RS): deg[na[i]].add(RT[i]); deg[nb[i]].add(RT[i])
ZT = {t: z[4] for z in Z for t in z[3]}; fixed = np.zeros(len(X), bool)
for n, ts in deg.items():
    if ts & FIXTAG: u0[n] = 0; fixed[n] = True
    else:
        t = [x for x in ts if x in ZT]
        if t and len(ts) == 1: u0[n] = ZT[t[0]]
zin = idw(zs, [], X[:, 0], X[:, 1])[2]; 
M1 = {'bike', 'palace'}; skip = [r.get('kind') in ('bike', 'walk', 'palace') or bool(r.get('bore')) or bool(r.get('townGate')) or bool(r.get('tunnel')) for r in RS]
nn = len(X); ci = {}; 
for i, r in enumerate(RS):
    if r.get('curve'): ci[i] = nn + len(ci)
nv = nn + len(ci); D = np.zeros((nv, 2)); D[:nn] = u0
for i, c in ci.items(): D[c] = (u0[na[i]] + u0[nb[i]]) / 2
base = D.copy(); CUR = {i: np.array(RS[i]['curve'], float) for i in ci}
def seg(i, D):
    r = RS[i]; a = X[na[i]] + D[na[i]] + (np.array(r['a']) - X[na[i]]); b = X[nb[i]] + D[nb[i]] + (np.array(r['b']) - X[nb[i]]); return a, b, (CUR[i] + D[ci[i]] if i in ci else None)
L = np.array([max(4., np.hypot(r['a'][0] - r['b'][0], r['a'][1] - r['b'][1])) for r in RS]); near = zin >= 0
BIGW = 19
NAMED = [((10900, 12900, 3400, 5200), 30, '강동대로|올림픽대교'), ((12500, 13700, 2000, 2900), 30, '천호대로'), ((14600, 16900, -2900, -900), 28, '양재대로|구리암사')]      # 크게 어긋난 다리 길목은 이름으로 짝을 짓는다
WN = [w['n'] for w in __import__('osm').O['hw']]
HC = np.array([{'motorway': 2, 'trunk': 2, 'primary': 1}.get(w['h'], 0) for w in __import__('osm').O['hw']]); hP, hC = HC[A[:, 3]], HC[CA[:, 3]]; CNT = collections.Counter()
EXC = [(9400, 12700, -11600, -9000)]      # 지도와 짝이 잘못 지어지는 곳: 맞추지 않는다
for it, (R0, RX) in enumerate([(34, 90), (30, 60), (26, 40), (18, 24), (14, 16), (12, 12), (12, 12)]):
    I, J, V, B = [], [], [], []; row = 0; stat = []
    for i, r in enumerate(RS):
        if skip[i] or r['width'] < 8 or (fixed[na[i]] and fixed[nb[i]]) or any(u < r['a'][0] < v and w < r['a'][1] < q for u, v, w, q in EXC): continue
        a, b, c = seg(i, D); n = max(1, int(L[i] / 9)); t = (np.arange(n) + .5) / n; cc = c if c is not None else (a + b) / 2; Pt = a * ((1 - t) ** 2)[:, None] + cc * (2 * t * (1 - t))[:, None] + b * (t * t)[:, None]; dv = (cc - a) * (2 * (1 - t))[:, None] + (b - cc) * (2 * t)[:, None]; dv /= np.hypot(*dv.T)[:, None] + 1e-9; dv = -dv if r.get('oneway') == -1 else dv
        one = bool(r.get('oneway')); tr, pp, uu, aa = (TO, P, U, A) if one else (TC, CP, CU, CA); big = r['width'] >= BIGW; ramp = bool(r.get('ramp')) or ((r.get('elevA') is not None or r.get('kind') == 'expressway') and r['width'] < 16); big = big or r.get('kind') == 'expressway'
        xw = r.get('kind') == 'expressway' and r['width'] >= 16; br = xw and bool(r.get('bridge')); R_ = RX if xw else R0; hh = hP if one else hC; nmd = next((n for (u, v, w_, q), mw, n in NAMED if not one and r['width'] >= mw and u < r['a'][0] < v and w_ < r['a'][1] < q), None); R_ = max(R_, [150, 150, 110, 60, 30, 20, 14][it]) if nmd else R_; crude = not one and not xw and not ramp and RT[i] == '-' and r['width'] >= 19 and not r.get('kind') and not (near[na[i]] or near[nb[i]]); R_ = max(R_, [115, 115, 90, 60, 30, 18, 14][it]) if crude else R_
        for s, d, tt, js in zip(Pt, dv, t, tr.query_ball_point(Pt, R_ + 5)):
            if not js: continue
            js = np.array(js); dot = uu[js] @ d; ok = (dot > .95) if one else (abs(dot) > .95)
            ok &= (aa[js, 0] == 1) if big else True
            ok &= (aa[js, 2] == (1 if ramp else 0)) if (ramp or big) else True
            js = js[ok]
            if not len(js): continue
            if nmd: js = js[[bool(re.search(nmd, WN[z])) for z in aa[js, 3]]]
            if not len(js): continue
            if xw and one: jt = js[hh[js] == 2]; js = jt if len(jt) else js[hh[js] == 1]
            elif xw: js = js[hh[js] >= 1]
            if not len(js): continue
            e = pp[js] - s; al = abs(e @ d); pe = e @ np.array([-d[1], d[0]]); k = (al < 5.5) & (abs(pe) < R_)
            if not k.any(): continue
            q = pe[k]; v = q[np.argmin(abs(q))]; stat.append(abs(v)); w = (9 / max(9, L[i] / n)) ** .5 / (1 + (v / (90 if nmd or crude else 40 if xw and it < 3 else 9)) ** 2); nx, nz = -d[1], d[0]
            bs = [(na[i], (1 - tt) ** 2), (nb[i], tt * tt), (ci[i], 2 * tt * (1 - tt))] if c is not None else [(na[i], 1 - tt), (nb[i], tt)]; rhs = v
            for vi, f in bs: rhs += f * (nx * D[vi, 0] + nz * D[vi, 1]); I += [row, row]; J += [2 * vi, 2 * vi + 1]; V += [w * f * nx, w * f * nz]
            B.append(w * rhs); row += 1
    def add(cs, rhs, w):
        global row
        for j, v in cs: I.append(row); J.append(j); V.append(w * v)
        B.append(w * rhs); row += 1
    for i, r in enumerate(RS):                       # 이웃 마디끼리 비슷하게(옆으로 벌어지지 않게), 조절점은 두 끝의 가운데를 따라
        w = 2.2 / (L[i] / 40) ** .5
        for k in (0, 1):
            add([(2 * na[i] + k, 1), (2 * nb[i] + k, -1)], base[na[i], k] - base[nb[i], k], w)
            if i in ci: add([(2 * ci[i] + k, 1), (2 * na[i] + k, -.5), (2 * nb[i] + k, -.5)], 0, 1.6)
    for n in set(root.tolist()):
        w = 200 if fixed[n] else 3.5 if near[n] else .35
        for k in (0, 1): add([(2 * n + k, 1)], base[n, k], w)
    for n in range(nn):
        if root[n] != n:
            for k in (0, 1): add([(2 * n + k, 1)], 0, 1)
    M = sp.csr_matrix((V, (I, J)), shape=(row, 2 * nv)); B_ = np.array(B); D = spsolve((M.T @ M + 1e-6 * sp.eye(2 * nv)).tocsc(), M.T @ B_).reshape(-1, 2); s = np.array(stat); print(it, R0, '표본', len(s), '옆 어긋남 중앙', np.median(s).round(2), '평균', s.mean().round(2), '90%', np.percentile(s, 90).round(2))
mv = np.hypot(*(D[:nn] - base[:nn])[root].T); print('추가로 움직인 양', np.percentile(mv, [50, 75, 90, 95, 99, 100]).round(1))
use = np.zeros(nn, bool)
for i, r in enumerate(RS):
    if not skip[i] and r['width'] >= 8: use[na[i]] = use[nb[i]] = True
use &= ~((mv > 60) & ~near)      # 크게 끌려온 간략 도로는 둘레 땅까지 끌고 가지 않는다
out = {'nodes': [[float(x), float(z), round(float(d[0]), 2), round(float(d[1]), 2), 1. if f else 0.] for (x, z), d, f in zip(X, D[:nn][root], use[root])], 'curves': {str(i): [round(float(v), 2) for v in D[c]] for i, c in ci.items()}}

# 구간마다 남은 어긋남(옆, 90 raw 안에서 가장 가까운 같은 방향 길)
bad = []
for i, r in enumerate(RS):
    if skip[i] or r['width'] < 16 or (fixed[na[i]] and fixed[nb[i]]): continue
    a, b, c = seg(i, D); p = (a + b) / 2 if c is None else (a + 2 * c + b) / 4; d = (b - a) / (np.hypot(*(b - a)) + 1e-9); one = bool(r.get('oneway')); tr, pp, uu, aa = (TO, P, U, A) if one else (TC, CP, CU, CA); js = np.array(tr.query_ball_point(p, 110), int)
    if len(js): js = js[((uu[js] @ d) > .94 if one else abs(uu[js] @ d) > .94) & (aa[js, 0] == 1)]
    if not len(js): continue
    e = pp[js] - p; k = abs(e @ d) < 6; pe = e[k] @ np.array([-d[1], d[0]])
    if len(pe): v = pe[np.argmin(abs(pe))]; (abs(v) > 6) and bad.append((round(float(p[0])), round(float(p[1])), round(float(v)), r['width'], RT[i]))
json.dump(bad, open(W_ + 'bad.json', 'w')); print('6 넘게 남은 구간', len(bad))
json.dump(out, open(W_ + 'nodes.json', 'w')); np.save(W_ + 'base.npy', base[:nn][root])

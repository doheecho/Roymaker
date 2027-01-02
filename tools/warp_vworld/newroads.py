# 게임에 없던 큰길(고속·도시고속·주간선·보조간선)을 공개 지도에서 넣는다. map_data.js의 "// [주요도로]" 줄은 지우고 다시 만든다
import json, re, sys, os, collections, subprocess, math, numpy as np; from shapely.geometry import LineString, Point, Polygon; from shapely.strtree import STRtree; from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + '/../..'); W_ = '/home/claude/w/'; sys.path.insert(0, W_); from osm import O
B = (-32700, 15600, -21650, 10070); EXP = re.compile(r'고속|순환로|북부간선|서부간선로|동부간선|강변북로|올림픽대로|자유로|분당수서|권율대로|천호대교남단')
S = open(ROOT + '/map_data.js', encoding='utf8', newline='').read(); S = '\n'.join(l for l in S.split('\n') if '// [주요도로]' not in l); i0 = S.index('export const ROAD_SEGMENTS'); i1 = S.index('\n];', i0); RL = S[i0:i1].split('\n'); head, RL = RL[0], RL[1:]
open('/tmp/_nr.mjs', 'w').write(S); subprocess.run(['node', '-e', "import('/tmp/_nr.mjs').then(m=>require('fs').writeFileSync('/tmp/_nr.json',JSON.stringify({R:m.ROAD_SEGMENTS,W:m.RAILWAYS})))"], check=True); R = json.load(open('/tmp/_nr.json'))['R']; RI = [i for i, l in enumerate(RL) if re.match(r'\s*\{', l)]; assert len(RI) == len(R)
def qb(r, n=None):
    a, b = np.array(r['a'], float), np.array(r['b'], float)
    if not r.get('curve'): return np.array([a, b])
    c = np.array(r['curve'], float); t = np.linspace(0, 1, n or 9)[:, None]; return a * (1 - t) ** 2 + c * 2 * t * (1 - t) + b * t * t
def resample(g, st=8.):
    g = np.array(g, float); d = np.hypot(*np.diff(g, axis=0).T); k = np.r_[True, d > .01]; g = g[k]; s = np.r_[0, np.cumsum(np.hypot(*np.diff(g, axis=0).T))]; n = max(1, round(s[-1] / st)); t = np.linspace(0, s[-1], n + 1); return np.c_[np.interp(t, s, g[:, 0]), np.interp(t, s, g[:, 1])]
def tang(p): d = np.gradient(p, axis=0); return d / (np.hypot(*d.T)[:, None] + 1e-9)
# 0) 실제로는 길이 없는 자리에 놓인 옛 간략 도로: 가까이(350 안)에 나란한 진짜 큰길이 있으면 뺀다(우리집에서 먼 곳만)
def ghosts():
    import rreg; PW = {'motorway', 'trunk', 'primary', 'secondary'}; big = np.array([w['h'] in PW and w['b'] != 't' for w in O['hw']])[rreg.A[:, 3]]; T0, T1 = cKDTree(rreg.P), cKDTree(rreg.P[big]); U1_ = rreg.U[big]; out = []
    for i, r in enumerate(R):
        l = RL[RI[i]]
        if r['width'] < 16 or '// [' in l or any(r.get(k) is not None for k in ('kind', 'bridge', 'deckA', 'elevA', 'oneway', 'bore', 'tunnel', 'townGate', 'nodeA', 'nodeB')) or math.hypot(*r['a']) < 3000 or math.dist(r['a'], r['b']) < 4: continue
        p = resample(qb(r)); u = tang(p); m = range(len(p)); ok = [any(abs(rreg.U[j] @ u[q]) > .9 for j in js) for q, js in zip(m, T0.query_ball_point(p, 26))]
        if np.mean(ok) > .3: continue
        c = len(p) // 2; js = T1.query_ball_point(p[c], 350)
        if any(abs(U1_[j] @ u[c]) > .85 for j in js): out.append(i)
    return out
GH = ghosts(); print('뺀 옛 간략 도로', len(GH), '토막', round(sum(math.dist(R[i]['a'], R[i]['b']) for i in GH) / 1560, 1), 'km'); json.dump([[R[i]['a'], R[i]['b']] for i in GH], open(W_ + 'gh.json', 'w')); gs = set(GH)
for i in GH: RL[RI[i]] = None
RI = [k for i, k in enumerate(RI) if i not in gs]; R = [r for i, r in enumerate(R) if i not in gs]; k_ = np.cumsum([0] + [l is not None for l in RL]); RI = [int(k_[k]) for k in RI]; RL = [l for l in RL if l is not None]
# 1) 길 조각을 줄로 잇는다
WS = []
for w in O['hw']:
    if w['h'] not in ('motorway', 'trunk', 'primary', 'secondary') or w['b'] == 't' or re.search('지하차?도|터널', w['n']): continue
    g = np.array(w['g'], float)
    if len(g) < 2 or not ((g[:, 0] > B[0]) & (g[:, 0] < B[1]) & (g[:, 1] > B[2]) & (g[:, 1] < B[3])).any(): continue
    ex = w['h'] == 'motorway' or bool(EXP.search(w['n'])); WS.append(dict(g=g[::-1] if w['o'] == -1 else g, one=bool(w['o']), ex=ex, h=w['h'], n=w['n'], l=w['l'] or 0, br=w['b'] == 'b'))
k2 = lambda p: (round(p[0], 1), round(p[1], 1)); st = collections.defaultdict(list)
for i, w in enumerate(WS):
    st[k2(w['g'][0])].append((i, 0))
    if not w['one']: st[k2(w['g'][-1])].append((i, 1))
usedw = set(); CH = []
def nxt(i, rev):
    w = WS[i]; g = w['g'][::-1] if rev else w['g']; d = g[-1] - g[-2]; d /= np.hypot(*d) + 1e-9; best = None
    for j, r in st[k2(g[-1])]:
        v = WS[j]
        if j in usedw or j == i or v['one'] != w['one'] or v['ex'] != w['ex']: continue
        h = v['g'][::-1] if r else v['g']; e = h[1] - h[0]; e /= np.hypot(*e) + 1e-9; c = d @ e + (.2 if v['n'] == w['n'] else 0)
        if c > .75 and (best is None or c > best[0]): best = (c, j, r)
    return best
starts = set()
for i, w in enumerate(WS): starts.add(k2(w['g'][-1]))
order = sorted(range(len(WS)), key=lambda i: (k2(WS[i]['g'][0]) in starts, i))
for i in order:
    if i in usedw: continue
    usedw.add(i); seq = [(i, 0)]
    while (b := nxt(*seq[-1])): usedw.add(b[1]); seq.append((b[1], b[2]))
    if not WS[i]['one']:
        back = [(i, 1)]
        while (b := nxt(*back[-1])): usedw.add(b[1]); back.append((b[1], b[2]))
        seq = [(j, 1 - r) for j, r in back[:0:-1]] + seq
    P, At = [], []
    for j, r in seq:
        p = resample(WS[j]['g'][::-1] if r else WS[j]['g']); p = p if not len(P) else p[1:]; P.append(p); At += [(WS[j]['l'] * (2 if WS[j]['one'] and not WS[j]['ex'] else 1), WS[j]['br'], j)] * len(p)
    CH.append(dict(p=np.vstack(P), at=At, one=WS[i]['one'], ex=WS[i]['ex'], h=WS[i]['h'], n=WS[i]['n']))
print('줄', len(CH), '그중 일방', sum(c['one'] for c in CH))
# 2) 따로 그려진 상하행은 가운데 한 줄로(고속화도로는 두 줄 그대로)
ON = [c for c in CH if c['one'] and not c['ex']]; ON.sort(key=lambda c: -len(c['p'])); AP = np.vstack([c['p'] for c in ON]); AU = np.vstack([tang(c['p']) for c in ON]); AC = np.concatenate([np.full(len(c['p']), i) for i, c in enumerate(ON)]); AL = np.array([a[0] for c in ON for a in c['at']]); eat = np.zeros(len(AP), bool); T = cKDTree(AP); off = np.cumsum([0] + [len(c['p']) for c in ON]); OUT = [c for c in CH if not c['one'] or c['ex']]
for ci, c in enumerate(ON):
    u = tang(c['p']); m = []; 
    for q, (p, d) in enumerate(zip(c['p'], u)):
        if eat[off[ci] + q]: m.append(None); continue
        j = np.array(T.query_ball_point(p, 64), int); j = j[(AU[j] @ d < -.9) & (AC[j] != ci)]; e = AP[j] - p; al = abs(e @ d); pe = e @ np.array([-d[1], d[0]]); k = al < 7
        if not k.any(): m.append((p, 0, 0)); continue
        v = pe[k][np.argmin(abs(pe[k]))]; m.append((p + np.array([-d[1], d[0]]) * v / 2, 1, AL[j[k]][np.argmin(abs(pe[k]))])); z = j[k & (abs(pe) < abs(v) + 6)]; eat[z] = True
        z = T.query_ball_point(p, 64); z = np.array(z, int); z = z[(abs(AU[z] @ d) > .9) & (AC[z] != ci)]; ee = AP[z] - p; eat[z[(abs(ee @ d) < 7) & (abs(ee @ np.array([-d[1], d[0]]) - v / 2) < abs(v) / 2 + 5)]] = True
    run = []
    def flush(run):
        if len(run) < 5: return
        pr = np.array([r[1][1] for r in run]); 
        for s in range(len(pr)):                       # 잠깐 짝을 못 찾은 자리는 앞뒤 짝을 따른다
            pass
        seg = []; cur = pr[0]
        P = np.array([r[1][0] for r in run]); at = [(int((c['at'][r[0]][0] + r[1][2]) if r[1][1] else c['at'][r[0]][0]), c['at'][r[0]][1], c['at'][r[0]][2]) for r in run]
        a = 0
        for s in range(1, len(pr) + 1):
            if s == len(pr) or pr[s] != pr[a]:
                if s - a >= 5: OUT.append(dict(p=P[a:s], at=at[a:s], one=not pr[a], ex=False, h=c['h'], n=c['n']))
                a = s
    for q, x in enumerate(m + [None]):
        if x is None: flush(run); run = []
        else: run.append((q, x))
# 매끈하게: 가운데 선의 잔떨림을 없앤다
for c in OUT:
    p = c['p']; 
    if len(p) > 6 and not c['ex']: q = np.vstack([np.repeat(p[:1], 2, 0), p, np.repeat(p[-1:], 2, 0)]); k = np.array([1, 2, 3, 2, 1]) / 9; s = np.c_[np.convolve(q[:, 0], k, 'valid'), np.convolve(q[:, 1], k, 'valid')]; s[0], s[-1] = p[0], p[-1]; c['p'] = s
# 표본이 튀는 자리(짝이 바뀐 곳)에서 끊는다
O2 = []
for c in OUT:
    j = np.nonzero(np.hypot(*np.diff(c['p'], axis=0).T) > 26)[0] + 1
    for a, b in zip([0, *j], [*j, len(c['p'])]):
        if b - a >= 5: O2.append({**c, 'p': c['p'][a:b], 'at': c['at'][a:b]})
OUT = O2
# 3) 이미 게임에 있는 길과 겹치는 곳은 뺀다
SP, SU, SI = [], [], []
for i, r in enumerate(R):
    if r.get('kind') in ('bike', 'walk', 'palace') or r['width'] < 8 or r.get('townGate'): continue
    p = resample(qb(r)); SP.append((p[1:] + p[:-1]) / 2); d = np.diff(p, axis=0); SU.append(d / (np.hypot(*d.T)[:, None] + 1e-9)); SI.append(np.full(len(d), i))
SP, SU, SI = np.vstack(SP), np.vstack(SU), np.concatenate(SI); TS = cKDTree(SP); HU = [Polygon(h['hull']).buffer(0) for h in json.load(open(W_ + 'hulls.json')) if len(h['hull']) > 2]; HU = [g for g in HU if g.area > 400]; HT = STRtree(HU); NEW = []
for c in OUT:
    p, u = c['p'], tang(c['p']); rad = 34; cov = np.zeros(len(p), bool)
    for q, js in enumerate(TS.query_ball_point(p, rad)): cov[q] = bool(len(js)) and bool((abs(SU[js] @ u[q]) > .88).any())
    cov |= ~((p[:, 0] > B[0]) & (p[:, 0] < B[1]) & (p[:, 1] > B[2]) & (p[:, 1] < B[3])); cov |= np.array([len(HT.query(Point(x).buffer(6), 'intersects')) > 0 for x in p])
    c0 = cov.copy(); s = 0
    while s < len(cov):                                # 아주 짧게만 겹친 곳은 이어 둔다
        e = s
        while e < len(cov) and cov[e] == cov[s]: e += 1
        if cov[s] and s > 0 and e < len(cov) and e - s <= (14 if c['ex'] else 4): c0[s:e] = False
        s = e
    s = 0
    while s < len(c0):
        e = s
        while e < len(c0) and c0[e] == c0[s]: e += 1
        if not c0[s] and e - s >= (9 if c['ex'] else 20 if c['one'] else 7): NEW.append({**c, 'p': p[s:e].copy(), 'at': c['at'][s:e], 'cutA': s > 0, 'cutB': e < len(c0)})
        s = e
km = lambda l: round(sum(len(c['p']) * 8 for c in l) / 1560, 1); print('새 줄', len(NEW), km(NEW), 'km', {h: km([c for c in NEW if c['h'] == h]) for h in ('motorway', 'trunk', 'primary', 'secondary')}, '고속화', km([c for c in NEW if c['ex']]), '일방 보통길', km([c for c in NEW if c['one'] and not c['ex']]))
json.dump([{**c, 'p': c['p'].tolist()} for c in NEW], open(W_ + 'new0.json', 'w'), ensure_ascii=False)
# 4) 만나는 곳에서 나눈다
LOWK = lambda r: r.get('kind') in ('bike', 'walk', 'palace') or r.get('bore') or r.get('tunnel') or r.get('townGate') or r.get('oneway') and r.get('kind') == 'expressway'
flat = lambda r: not LOWK(r) and r.get('kind') != 'expressway' and not r.get('bridge') and not r.get('ramp') and not any(abs(r.get(k) or 0) > 2 for k in ('elevA', 'elevB')) and r.get('deckA') is None
ELS = [(i, LineString(qb(r, 13))) for i, r in enumerate(R) if flat(r)]; ET = STRtree([g for _, g in ELS]); ECUT = collections.defaultdict(list); NODES = []; stats = collections.Counter()
alln = np.array([r[k] for i, r in enumerate(R) if flat(r) for k in 'ab'], float); NT = cKDTree(alln)
AV = [c for c in NEW if not c['ex']]; EX = [c for c in NEW if c['ex']]
def cum(p): return np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
# 끊긴 자리는 앞으로 조금 늘려 기존 길이나 다른 새 길에 닿게 한다
def extend(c, which, lines, tree, own):
    p = c['p'] if which else c['p'][::-1]; e = p[-1]; d = p[-1] - p[max(0, len(p) - 4)]; d /= np.hypot(*d) + 1e-9; best = None
    for k in tree.query(Point(e).buffer(70)):
        if k == own: continue
        g = lines[k]; s = g.project(Point(e)); q = np.array(g.interpolate(s).coords[0]); v = q - e; n = np.hypot(*v)
        if n < 70 and (n < 16 or v @ d / n > .25) and (best is None or n < best[0]): best = (n, q)
    return best
ALL = [LineString(c['p']) for c in AV]; 
for rnd in range(2):
    T1 = STRtree(ALL); EG = [g for _, g in ELS]
    for ci, c in enumerate(AV):
        for which in (0, 1):
            b1, b2 = extend(c, which, EG, ET, -1), extend(c, which, ALL, T1, ci); b = min([x for x in (b1, b2) if x], key=lambda x: x[0], default=None)
            if b and b[0] > .5:
                d, j = NT.query(b[1]); q = alln[j] if d < 18 else b[1]; c['p'] = np.vstack([c['p'], q]) if which else np.vstack([q, c['p']]); c['at'] = c['at'] + [c['at'][-1]] if which else [c['at'][0]] + c['at']; stats['끝 이음'] += 1
        ALL[ci] = LineString(c['p'])
T1 = STRtree(ALL); CUT = collections.defaultdict(list)
def pts(g): return [] if g.is_empty else [g] if g.geom_type == 'Point' else [x for h in getattr(g, 'geoms', []) for x in pts(h)] if g.geom_type != 'LineString' else [Point(g.interpolate(.5, normalized=True))]
for ci, c in enumerate(AV):
    g = ALL[ci]; gb = g.buffer(1.2)
    for k in ET.query(gb, 'intersects'):
        i, e = ELS[k]; x = pts(g.intersection(e)) or [Point(e.interpolate(e.project(Point(c['p'][q])))) for q in (0, -1) if e.distance(Point(c['p'][q])) < 1.2]
        for o in x: NODES.append([(o.x, o.y), [(ci, g.project(o))], [(i, e.project(o))]])
    for k in T1.query(gb, 'intersects'):
        if k <= ci: continue
        h = ALL[k]; x = pts(g.intersection(h)) or [Point(c['p'][q]) for q in (0, -1) if h.distance(Point(c['p'][q])) < 1.2] + [Point(AV[k]['p'][q]) for q in (0, -1) if g.distance(Point(AV[k]['p'][q])) < 1.2]
        for o in x: NODES.append([(o.x, o.y), [(ci, g.project(o)), (int(k), h.project(o))], []])
# 가까운 만남(26 안)은 한 마디로
XY = np.array([n[0] for n in NODES]); par = list(range(len(NODES)))
def fd(i):
    while par[i] != i: i = par[i]
    return i
for a, b in cKDTree(XY).query_pairs(26): par[fd(a)] = fd(b)
grp = collections.defaultdict(list); [grp[fd(i)].append(i) for i in range(len(NODES))]; print('만나는 곳', len(grp))
for g in grp.values():
    m = XY[g].mean(0); d, j = NT.query(m); ex = [x for i in g for x in NODES[i][2]]; loc = tuple(alln[j]) if d < 30 and ex else tuple(np.round(m, 1))
    if ex and d >= 30:                                 # 기존 길 가운데에 새 마디: 선 위의 자리로
        i, s = ex[0]; e = dict(ELS)[i]; q = e.interpolate(e.project(Point(m))); loc = (round(q.x, 1), round(q.y, 1))
        for i in {x[0] for x in ex}:
            e = dict(ELS)[i]; s = e.project(Point(loc))
            if 14 < s < e.length - 14: ECUT[i].append((s / e.length, loc))
    byc = collections.defaultdict(list); [byc[c].append(s) for i in g for c, s in NODES[i][1]]
    for c, s in byc.items(): CUT[c].append((float(np.mean(s)), loc))
def rdp(p, tol):
    if len(p) < 3: return [0, len(p) - 1]
    a, b = p[0], p[-1]; d = b - a; L = np.hypot(*d) + 1e-9; v = abs((p[:, 0] - a[0]) * d[1] - (p[:, 1] - a[1]) * d[0]) / L; i = int(np.argmax(v))
    return [0, len(p) - 1] if v[i] < tol else rdp(p[:i + 1], tol)[:-1] + [i + k for k in rdp(p[i:], tol)]
def simp(p, tol, mn, mx):
    k = rdp(p, tol); s = cum(p); o = [0]
    for i in k[1:-1]:
        if s[i] - s[o[-1]] >= mn and s[-1] - s[i] >= mn: o.append(i)
    o.append(len(p) - 1); r = [0]
    for a, b in zip(o[:-1], o[1:]):
        n = math.ceil((s[b] - s[a]) / mx); r += [int(np.searchsorted(s, s[a] + (s[b] - s[a]) * t / n)) for t in range(1, n)] + [b]
    return sorted(set(r))
WL = {2: (15, 2, 4), 4: (19, 4, 5), 6: (26, 6, 6), 8: (34, 8, 6), 10: (40, 10, 6)}; f1 = lambda v: f'{round(float(v), 1):g}'; LINES = []; SEG = []
def emit(a, b, w, rest, c): LINES.append(f'  {{ a: [{f1(a[0])}, {f1(a[1])}], b: [{f1(b[0])}, {f1(b[1])}], width: {w:g}{rest} }}, // [주요도로] {c["n"]}'); SEG.append(dict(a=[float(v) for v in a], b=[float(v) for v in b], h=c['h'], ex=c['ex'], one=c['one'], w=w))
from shapely.geometry import MultiLineString
MAINL = [LineString(c['p']) for c in NEW]; 
# 고가 높이: 공개 지도의 다리 표시가 다른 큰길·철길 위를 지날 때만 올린다
RWL = [LineString(w['g']) for w in O['rw'] if w['t'] == 'way' and w['k'] in ('rail', 'subway') and w['b'] != 't' and len(w['g']) > 1]; RWT = STRtree(RWL); XT = STRtree([LineString(c['p']) for c in EX]); XG = [LineString(c['p']) for c in EX]
def elev(c, p, at, hi, slope):
    br = np.array([a[1] for a in at]); s = cum(p); h = np.zeros(len(p)); q = 0
    while q < len(br):
        e = q
        while e < len(br) and br[e] == br[q]: e += 1
        if br[q] and e - q >= 2:
            g = LineString(p[q:e]); need = c['ex'] or any(g.crosses(RWL[k]) for k in RWT.query(g)) or any(g.crosses(XG[k]) for k in XT.query(g))
            if need: h[q:e] = hi
        q = e
    top = np.nonzero(h)[0]
    if len(top):
        d = np.min(abs(s[:, None] - s[top][None]), 1) if len(top) < 3000 else np.array([abs(s[top] - v).min() for v in s]); h = np.maximum(h, hi - d * slope); h[h < 0] = 0
    return h
nofill = ', crosswalkA: false, crosswalkB: false, signalA: false, signalB: false'
for ci, c in enumerate(AV):
    p = c['p']; s = cum(p); L = s[-1]; cs = sorted(CUT[ci]); cs2 = []
    for t, loc in cs:
        if np.hypot(*(np.array(ALL[ci].interpolate(t).coords[0]) - loc)) > 42: continue
        if cs2 and t - cs2[-1][0] < 26: continue
        cs2.append((t, loc))
    ends = [(0., tuple(p[0]))] + [x for x in cs2 if 26 <= x[0] <= L - 26] + [(L, tuple(p[-1]))]
    for x in cs2:
        if x[0] < 26: ends[0] = (x[0], x[1])
        if x[0] > L - 26: ends[-1] = (x[0], x[1])
    hh = elev(c, p, c['at'], 8, .06)
    for (s0, n0), (s1, n1) in zip(ends[:-1], ends[1:]):
        if s1 - s0 < 16: continue
        k = (s > s0 + 6) & (s < s1 - 6); q = np.vstack([n0, p[k], n1]); ln = [a[0] for a, z in zip(c['at'], k) if z and a[0]]; l = int(round(np.median(ln))) if ln else (6 if c['h'] != 'secondary' else 4)
        if c['one']: l = max(2, min(5, l)); w, sw = {2: 12, 3: 15, 4: 18, 5: 21}[l], 4; base = f', sidewalk: {sw}, oneway: 1, lanes: {l}'
        else: l = max(2, min(10, 2 * round(l / 2 + .01))); w, l, sw = WL[l]; base = f', sidewalk: {sw}, lanes: {l}'
        h = np.r_[0 if len(ends) > 2 or True else 0, hh[k], 0]; h[0], h[-1] = (np.interp(s0, s, hh), np.interp(s1, s, hh)); ix = simp(q, 3, 34, 460)
        for a, b in zip(ix[:-1], ix[1:]):
            if np.hypot(*(q[b] - q[a])) < 6: continue
            e0, e1 = h[a], h[b]; emit(q[a], q[b], w, base + (f', elevA: {max(.1, e0):.1f}, elevB: {max(.1, e1):.1f}' if max(e0, e1, h[a:b + 1].max()) > 1 else '') + (nofill if max(e0, e1) > 1 else ''), c)
# 고속화도로: 한쪽씩. 끝은 같은 방향 기존 고속화도로 끝에 붙인다
XE = [(np.array(r[k], float), np.array(r['b'], float) - np.array(r['a'], float), i) for i, r in enumerate(R) if r.get('kind') == 'expressway' for k in 'ab']; XT2 = cKDTree(np.array([x[0] for x in XE]))
for c in EX:
    p = c['p']; 
    for which in (0, -1):
        e = p[which]; d = (p[1] - p[0]) if which == 0 else (p[-1] - p[-2]); d = d / (np.hypot(*d) + 1e-9); o = []
        for j in XT2.query_ball_point(e, 60): v = XE[j][1]; v = v / (np.hypot(*v) + 1e-9); (v @ d > .9 or (not c['one'] and abs(v @ d) > .9)) and o.append((np.hypot(*(XE[j][0] - e)), j))
        if o: q = XE[min(o)[1]][0]; p = np.vstack([p, q]) if which else np.vstack([q, p]); c['at'] = c['at'] + [c['at'][-1]] if which else [c['at'][0]] + c['at']; stats['고속 이음'] += 1
    h = elev(c, p, c['at'], 11, .045); ix = simp(p, 3, 40, 460); ln = [a[0] for a in c['at'] if a[0]]; l = int(round(np.median(ln))) if ln else 2; l = l if c['one'] else l
    l = max(1, min(6, l)); w = ({1: 8.5, 2: 12, 3: 16, 4: 22, 5: 27, 6: 30}[l] if c['one'] else {1: 12, 2: 14, 3: 18, 4: 20, 5: 24, 6: 28}[l])
    for a, b in zip(ix[:-1], ix[1:]):
        if np.hypot(*(p[b] - p[a])) < 4: continue
        m = h[a:b + 1].max() > .6; emit(p[a], p[b], w, f', kind: "expressway"{", oneway: 1" if c["one"] else ""}, lanes: {l}' + (f', elevA: {max(.1, h[a]):.1f}, elevB: {max(.1, h[b]):.1f}' if m else '') + nofill, c)
# 거의 겹쳐 놓인 새 토막은 하나만
M_ = np.array([[(q['a'][0] + q['b'][0]) / 2, (q['a'][1] + q['b'][1]) / 2] for q in SEG]); dpl = np.zeros(len(SEG), bool); LG = [LineString([q['a'], q['b']]) for q in SEG]
for i, j in cKDTree(M_).query_pairs(90):
    if SEG[i]['ex'] or SEG[j]['ex'] or dpl[i] or dpl[j]: continue
    a, b = (i, j) if LG[i].length < LG[j].length else (j, i); u, v = (np.subtract(SEG[k]['b'], SEG[k]['a']) for k in (a, b))
    if abs(u @ v) > .94 * np.hypot(*u) * np.hypot(*v) and LG[a].intersection(LG[b].buffer(11)).length > .8 * LG[a].length: dpl[a] = True
print('겹쳐 뺀 토막', dpl.sum()); LINES = [l for l, k in zip(LINES, dpl) if not k]; SEG = [l for l, k in zip(SEG, dpl) if not k]
# 기존 길과 이어지지 않은 짧은 외톨이는 뺀다
nk = {}; pr = []
def nid(p):
    k = (round(p[0]), round(p[1]))
    for dx in (0, -1, 1):
        for dz in (0, -1, 1):
            if (k[0] + dx, k[1] + dz) in nk: return nk[(k[0] + dx, k[1] + dz)]
    nk[k] = len(pr); pr.append(len(pr)); return nk[k]
def f2(i):
    while pr[i] != i: i = pr[i]
    return i
E_ = [(nid(q['a']), nid(q['b'])) for q in SEG]; [pr.__setitem__(f2(a), f2(b)) for a, b in E_]; tot = collections.Counter(); tie = collections.Counter(); ET2 = cKDTree(np.vstack([alln, [x[0] for x in XE]] + [[x[1] for c in ECUT.values() for x in c] or [[1e9, 1e9]]]))
for q, (a, b) in zip(SEG, E_): g = f2(a); tot[g] += math.dist(q['a'], q['b']); tie[g] += sum(ET2.query(q[k])[0] < 3 for k in 'ab')
keep = [not (tot[f2(a)] < 160 or (tot[f2(a)] < 500 and tie[f2(a)] == 0)) for a, _ in E_]; print('뺀 외톨이', len(keep) - sum(keep)); LINES = [l for l, k in zip(LINES, keep) if k]; SEG = [l for l, k in zip(SEG, keep) if k]
# 5) 나뉜 기존 길
def put(l, k, v): return re.sub(rf'\b{k}: \[[^\]]*\]', f'{k}: [{f1(v[0])}, {f1(v[1])}]', l, count=1)
rm = lambda l, ks: re.sub('|'.join(', ' + k + r': [^,}\]]+(?=[,} ])' for k in ks), '', l)
nc = 0; OUTL = list(RL)
for i, cs in ECUT.items():
    l = RL[RI[i]]; r = R[i]
    if r.get('railGap') or r.get('joinA') or r.get('swL') is not None: continue
    cs = sorted(cs); k = [cs[0]]; [k.append(x) for x in cs[1:] if (x[0] - k[-1][0]) * 1e9 > 0 and np.hypot(x[1][0] - k[-1][1][0], x[1][1] - k[-1][1][1]) > 20]; t = [0] + [x[0] for x in k] + [1]; P = [r['a']] + [x[1] for x in k] + [r['b']]; o = []
    for j in range(len(P) - 1):
        m = put(put(l, 'a', P[j]), 'b', P[j + 1])
        if r.get('curve'): A_, C_, B_ = (np.array(r[q], float) for q in ('a', 'curve', 'b')); u, v = t[j], t[j + 1]; m = put(m, 'curve', A_ * (1 - u) * (1 - v) + C_ * (u * (1 - v) + v * (1 - u)) + B_ * u * v)
        if j: m = rm(m, ['crosswalkA', 'signalA'])
        if j < len(P) - 2: m = rm(m, ['crosswalkB', 'signalB'])
        for q in ('elevA',): pass
        o.append(m)
    OUTL[RI[i]] = '\n'.join(o); nc += len(o) - 1
if OUTL[-1].strip() and not OUTL[-1].rstrip().endswith(',') and not OUTL[-1].lstrip().startswith('//'): OUTL[-1] += ','
new = S[:i0] + '\n'.join([head] + OUTL + LINES) + S[i1:]; open(ROOT + '/map_data.js', 'w', encoding='utf8', newline='').write(new); json.dump(SEG, open(W_ + 'new1.json', 'w')); print('새 토막', len(LINES), '나눈 기존 길', nc, dict(stats), '고가', sum('elevA' in l for l in LINES))

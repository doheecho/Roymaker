# 워커힐 둘레를 브이월드 자리로: 강변북로(물 위 고가)·아차산로·천호대로·광나루로·광진교·천호대교·자전거길, 강 자료의 물가. 다시 돌려도 된다: python3 apply_east.py [버전]
# base_east.json = 고치기 전 줄(다시 뽑지 않는다). 여기 적힌 줄을 지우고 `// [동쪽 큰길]` 줄로 바꾼다.
import re, json, os, sys, shapely
from shapely.geometry import Polygon, LineString, Point, box
from shapely.ops import unary_union
from east import *
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../'); VER = sys.argv[1] if len(sys.argv) > 1 else re.search(r'map_data\.js\?v=(\w+)', open(ROOT + 'neighborhood3d.js', encoding='utf8').read())[1]; tag = '// [동쪽 큰길]'
rd = lambda p: open(ROOT + p, encoding='utf8', newline='').read()
def wr(p, t): open(ROOT + p, 'w', encoding='utf8', newline='').write(t)
BASE = json.load(open(os.path.join(HERE, 'base_east.json'))); BASE |= json.load(open(os.path.join(HERE, 'base_ends.json'))); r1 = lambda v: f'{round(float(v), 1) + 0.:g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'; num = lambda l, k, d=None: float(m[1]) if (m := re.search(rf'\b{k}: (-?[\d.]+)', l)) else d
AB = re.compile(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]')
def ab(l): q = AB.match(l); return (float(q[1]), float(q[2])), (float(q[3]), float(q[4]))
def cv(l): q = re.search(r'curve: \[([-\d.]+), ([-\d.]+)\]', l); return np.array((float(q[1]), float(q[2]))) if q else None
NOX = ', crosswalkA: false, crosswalkB: false, signalA: false, signalB: false'; out = []
def add(a, b, c, w, rest, name): out.append(f'  {{ a: {pr(a)}, b: {pr(b)}, width: {w:g}' + (f', curve: {pr(c)}' if c is not None else '') + f', {rest} }}, {tag} {name}')
# ── 강변북로 본선 ──
def chainof(L):
    d = {ab(l)[0]: l for l in L}; ends = {ab(l)[1] for l in L}; s = [k for k in d if k not in ends]; C = []
    for k in s:
        c = []
        while k in d: c.append(d.pop(k)); k = ab(c[-1])[1]
        C.append(c)
    return sorted(C, key=len, reverse=True)
BASE['main'] = BASE['main'] + BASE['main2']; up = [l for l in BASE['main'] if ab(l)[0][1] > ab(l)[1][1]]; dn = [l for l in BASE['main'] if ab(l)[0][1] < ab(l)[1][1]]
LV = lambda z: np.interp(z, [-1490, 853], [-41.1, -43.7])      # 물 위 고가는 두 차로를 같은 높이로
MV = {}; MS = {}
def split(l):      # 끝 구간의 긴 마디는 70쯤으로 나눠 램프 붙일 자리를 촘촘히 한다
    (a, b), ya, yb = ab(l), num(l, 'deckA'), num(l, 'deckB'); n = max(1, round(hypot(a[0] - b[0], a[1] - b[1]) / 70)) if (zm := (a[1] + b[1]) / 2) > 2440 or zm < -2700 or 1560 < zm < 1960 else 1
    if n == 1 or max(a[1], b[1]) > 3350 or min(a[1], b[1]) < -3530: return [l]
    P = [tuple(round(a[k] + (b[k] - a[k]) * i / n, 1) for k in (0, 1)) for i in range(n + 1)]; rest = re.sub(r'curve: \[[^\]]*\], ', '', l[l.index('width:'):])
    return [f'  {{ a: {pr(p)}, b: {pr(q)}, ' + re.sub(r'deckB: [-\d.]+', f'deckB: {ya + (yb - ya) * (i + 1) / n:.1f}', re.sub(r'deckA: [-\d.]+', f'deckA: {ya + (yb - ya) * i / n:.1f}', rest)) for i, (p, q) in enumerate(zip(P, P[1:]))]
for side, L in ((1, up), (-1, dn)):
    L = sorted([l for l in L if hypot(ab(l)[0][0] - ab(l)[1][0], ab(l)[0][1] - ab(l)[1][1]) > 20], key=lambda l: -ab(l)[0][1] * side)      # 진행 차례
    L = [q for l in L for q in split(l)]
    V = [[ab(l)[0], num(l, 'deckA')] for l in L] + [[ab(L[-1])[1], num(L[-1], 'deckB')]]; N = []
    for (p, y) in V:
        z = p[1]; w = float(np.clip((3560 - z) / 200, 0, 1)); q, t = express(side, z); q = q if w == 1 else np.array(p) + (q - np.array(p)) * w; q = np.array(JE) if z < -3605 else q; y = float(LV(z)) if -1500 < z < 860 else y
        N.append((q, t * side, y)); MV[p] = q; MS[p] = side
    nd_ = [need(N[i][0], N[i + 1][0], ctrl(N[i][0], N[i][1], N[i + 1][0], N[i + 1][1]), 22) + .5 if not -2690 < N[i][0][1] < 2440 else -99 for i in range(len(L))]
    N = [(q, t, float(y)) for (q, t, _), y in zip(N, lift([v[0] for v in N], [v[2] for v in N], nd_, .03, [i for i, v in enumerate(N) if v[0][1] < -3590]))]
    for i, l in enumerate(L):
        (a, ta, ya), (b, tb, yb) = N[i], N[i + 1]; zm = (a[1] + b[1]) / 2; nw = re.search(r'noWall: "\w+"', l); c = ctrl(a, ta, b, tb); c = c if c is not None or cv(l) is None or abs(a[0] - ab(l)[0][0]) + abs(b[0] - ab(l)[1][0]) > 1 else cv(l)
        add(a, b, c, 22, 'kind: "expressway", oneway: 1, lanes: 4' + (', bridge: true' if -1500 < zm < 1140 else '') + f', elevA: 1, elevB: 1, deckA: {ya:.1f}, deckB: {yb:.1f}' + (', ' + nw[0] if nw else '') + NOX, '강변북로')
# ── 다리 둘: 옛 마디를 새 중심선으로 옮긴다(교각·높이 순서 유지) ──
def remap(name, L, label, first=90, dk={}, over=False):
    f, u = spline(LINES[name]); dd = np.linspace(0, u[-1], 6000); G = f(dd); L = chainof(L)[0]; V = [ab(l)[0] for l in L] + [ab(L[-1])[1]]; ds = [0.] + [float(dd[np.argmin(np.hypot(*(G - p).T))]) for p in V[1:-1]] + [float(u[-1])]; keep = [0]; n = len(V)
    for i in range(1, n - 1):
        if ds[i] - ds[keep[-1]] > 12 and ds[i] > first and u[-1] - ds[i] > 12: keep.append(i)
    keep.append(n - 1); tn = lambda d: f(d, 1) / np.hypot(*f(d, 1)); R = {}
    if over:      # 땅 위로, 강변북로 위로는 7.6 넘게 띄운다
        I = [i for i in keep if any(num(q, 'deckA') is not None for q in L[max(0, i - 1):i + 1])]; Y = [num(L[i], 'deckA') if i < len(L) and num(L[i], 'deckA') is not None else num(L[i - 1], 'deckB') for i in I]; Y = [dk.get(V[i], y) for i, y in zip(I, Y)]; F_ = [f(ds[i]) for i in I]; nd_ = []
        for i, j in zip(I, I[1:]):
            n_ = need(f(ds[i]), f(ds[j]), None, num(L[i], 'width')) + .5 if num(L[j - 1], 'deckA') is not None else -99
            for q in [f(d) for d in np.linspace(ds[i], ds[j], 9)]:
                for l in out:
                    if '강변북로' in l and num(l, 'width') == 22 and Point(q).distance(LineString(ab(l))) < 20: n_ = max(n_, max(num(l, 'deckA'), num(l, 'deckB')) + 7.8)
            nd_.append(n_)
        EG = [k_ for k_, i in enumerate(I) if (i > 0 and num(L[i - 1], 'deckA') is None) or (i < len(L) and num(L[i], 'deckA') is None)]      # 땅 위 길과 만나는 마디는 땅 높이
        for k_ in EG: Y[k_] = ground(*F_[k_]) + .3
        dk = {V[i]: round(float(y), 1) for i, y in zip(I, lift(F_, Y, nd_, .078, EG))}
    for i, j in zip(keep, keep[1:]):
        l = L[j - 1]; a, b = f(ds[i]), f(ds[j]); R[V[i]], R[V[j]] = a, b; rest = re.sub(r', curve: \[[^\]]*\]', '', re.search(r'width: [\d.]+(.*?)\s*\}', l)[1]).lstrip(', ')
        for k_, v_ in (('deckA', V[i]), ('deckB', V[j])):
            if v_ in dk: rest = re.sub(k_ + r': [-\d.]+', f'{k_}: {dk[v_]}', rest)
        m = max(1, round((ds[j] - ds[i]) / 190)) if 'deckA' not in rest else 1; k = np.linspace(ds[i], ds[j], m + 1)
        for p, q in zip(k, k[1:]): add(f(p), f(q), ctrl(f(p), tn(p), f(q), tn(q)), num(l, 'width'), rest, label)
    if name == '구리암사대교':      # 요금소 앞 자동차 길: 건널목·신호등 없음
        for i, l in enumerate(out):
            if l.endswith(' ' + label) and 'crosswalkA' not in l: out[i] = l.replace(f' }}, {tag}', f'{NOX} }}, {tag}')
    return R, f, dd, G
RC, *_ = remap('천호대교', BASE['cheonho'], '천호대교'); RG, *_ = remap('광진교', BASE['gwangjin'], '광진교')
for l in BASE['joint']: add(JE, ab(l)[1], None, num(l, 'width'), re.search(r'width: [\d.]+, (.*?)\s*\}', l)[1], '강변북로(구리 쪽 이음)')
RO, *_ = remap('올림픽대교', BASE['olympic'], '올림픽대교', 30, {}, True); RM, *_ = remap('구리암사대교', BASE['amsa'], '구리암사대교', 30, {(14388.5, -3215.1): -29.3, (14456.3, -3126.2): -31.5, (14499.1, -3065.7): -33, (14512.7, -3045.9): -33.5, (14537.3, -3009.8): -34.3, (14569.8, -2961.5): -35.2}, True)
def plain(name, w, sw, lanes, step=150, ex=''):
    k = cut(LINES[name], step)
    for (a, ta), (b, tb) in zip(k, k[1:]): add(a, b, ctrl(a, ta, b, tb), w, f'sidewalk: {sw}, lanes: {lanes}' + (ex if (a, b) else ''), name.replace('아차산로북', '아차산로(구리)'))
plain('천호대로', 42, 7, 8, 170); plain('광나루로', 36, 6, 8, 170); plain('아차산로', 36, 5, 8, 170); plain('아차산로북', 24, 3, 4, 150)
# ── 램프 ──
def ramp(P, ya, yb, br, name):
    f, u = spline(P); k = [(f(d), f(d, 1) / np.hypot(*f(d, 1)), ya + (yb - ya) * d / u[-1]) for d in u]
    for i, ((a, ta, y0), (b, tb, y1)) in enumerate(zip(k, k[1:])): add(a, b, ctrl(a, ta, b, tb), 8.5, 'kind: "expressway", oneway: 1, lanes: 1' + (', bridge: true' if br((a + b) / 2) else '') + f', elevA: 1, elevB: 1, deckA: {y0:.1f}, deckB: {y1:.1f}' + (', noWall: "LR"' if i == 0 or i >= len(k) - 3 else '') + NOX, name)
ga = ab(chainof(BASE['rampA'])[0][0])[0]; gb = ab(chainof(BASE['rampA'])[0][-1])[1]; ca = ab(chainof(BASE['rampB'])[0][0])[0]; cb = ab(chainof(BASE['rampB'])[0][-1])[1]
RA0 = min((tuple(v) for v in RG.values()), key=lambda v: hypot(v[0] - RAMP_A[0][0], v[1] - RAMP_A[0][1])); ramp([RA0] + RAMP_A[1:] + [tuple(MV[gb])], -35.3, -43.1, lambda p: True, '광진교 램프'); ramp([tuple(MV[ca])] + RAMP_B + [tuple(RC[cb])], -39.6, -35.3, lambda p: p[0] > 11470, '천호대교 램프')
# 양쪽 끝 나들목 램프와 천호대교 원형 램프(east_ends.py). 높이는 붙는 마디의 상판 높이 사이를 고르게
YV = {}
for l in out:
    a, b = ab(l); ya, yb = num(l, 'deckA'), num(l, 'deckB')
    for p, y in ((a, ya), (b, yb)): YV[p] = y if y is not None else YV.get(p)
r2_ = lambda p: (float(r1(p[0])), float(r1(p[1]))); POOL = {'U': [r2_(v) for p, v in MV.items() if MS[p] == 1], 'D': [r2_(v) for p, v in MV.items() if MS[p] == -1], 'C': [r2_(v) for v in RC.values()], 'O': [r2_(v) for v in RO.values()], 'A': [r2_(v) for v in RM.values()]}
WATER = lambda p: (11612 < p[0] and p[1] > 1600 and p[1] < 1900) or (p[0] > 10440 and 2960 < p[1] < 3300) or (p[0] > 14530 and -2950 < p[1] < -2000)
for name, A_, P_, B_ in RAMPS:
    a, b = (min(POOL[k], key=lambda v: hypot(v[0] - x, v[1] - z)) for k, x, z in (A_, B_)); f, u = spline([a] + P_ + [b]); n = max(3, round(u[-1] / 45)); k = np.linspace(0, u[-1], n + 1); ya, yb = YV[a], YV[b]; ya = ground(*a) + .3 if ya is None else ya; yb = ground(*b) + .3 if yb is None else yb; print(name, a, ya, '→', b, yb, '길이', round(u[-1]))
    KP = [f(d) for d in k]; KY = lift(KP, [ya + (yb - ya) * d / u[-1] for d in k], [need(p, q, None, 8.5) + .5 for p, q in zip(KP, KP[1:])], .06, (0, n))
    for i, (p, q) in enumerate(zip(k, k[1:])):
        t = lambda d: f(d, 1) / np.hypot(*f(d, 1)); add(f(p), f(q), ctrl(f(p), t(p), f(q), t(q)), 8.5, 'kind: "expressway", oneway: 1, lanes: 1' + (', bridge: true' if WATER(f((p + q) / 2)) else '') + f', elevA: 1, elevB: 1, deckA: {KY[i]:.1f}, deckB: {KY[i + 1]:.1f}' + NOX, name)
# 램프가 겹쳐 들고나는 자리는 양쪽 난간을 튼다
def shp(l): (a, b), c = ab(l), cv(l); t = np.linspace(0, 1, 9)[:, None]; a, b = np.array(a), np.array(b); return LineString(a + (b - a) * t if c is None else (1 - t) ** 2 * a + 2 * t * (1 - t) * c + t * t * b)
RN = {r[0] for r in RAMPS}; nm_ = lambda l: l.split(tag + ' ')[1]; RL = [(i, shp(l), (num(l, 'deckA') + num(l, 'deckB')) / 2) for i, l in enumerate(out) if nm_(l) in RN]; HL = [(i, shp(l), None if num(l, 'deckA') is None else (num(l, 'deckA') + num(l, 'deckB')) / 2, num(l, 'width')) for i, l in enumerate(out) if nm_(l) in ('강변북로', '올림픽대교', '구리암사대교', '천호대교')]; OPEN = {}
for i, g, y in RL:
    for j, h, yy, w in HL:
        if (yy is None or abs(y - yy) < 3.2) and g.distance(h) < w / 2 + 5:      # yy 없음 = 땅 위 길
            OPEN[i] = 'LR'
            if yy is None: continue
            c = h.coords; m = g.interpolate(.5, normalized=True); s_ = (c[-1][0] - c[0][0]) * (m.y - c[0][1]) - (c[-1][1] - c[0][1]) * (m.x - c[0][0]); OPEN[j] = ''.join(sorted(set(OPEN.get(j, '')) | {'R' if s_ > 0 else 'L'}))
for j, h, yy, w in HL:      # 옛 램프 자리의 튼 난간은 지운다(끝 구간만)
    z = h.centroid.y
    if (z > 2620 or z < -2700) and h.centroid.x < 14990: out[j] = re.sub(r', noWall: "\w+"', '', out[j])
for i, v in OPEN.items(): o_ = re.search(r', noWall: "(\w+)"', out[i]); v = ''.join(sorted(set(v) | set(o_[1] if o_ else ''))); out[i] = re.sub(r', noWall: "\w+"', '', out[i]); out[i] = out[i].replace(f' }}, {tag}', f', noWall: "{v}" }}, {tag}')
# 강 남쪽 램프: 옮긴 다리에 끝을 붙이고, 넓은 다리 자리에서 비켜 세운다
SV = {(12748.3, 2216.5): tuple(RC[(12748.3, 2216.5)]), (12778.6, 2258.3): (12774, 2288), (12952.1, 1933.8): tuple(RG[(12952.1, 1933.8)]), (12977.7, 1932.1): (12976, 1945), (13008.8, 2357.5): (13006, 2370), (13101.7, 2382.4): (13097, 2411), (13184.9, 2432.2): (13180, 2460), (13261., 2492.5): (13258, 2511)}
for l in BASE['south']:
    (a, b), c = ab(l), cv(l); a2, b2 = np.array(SV.get(a, a)), np.array(SV.get(b, b)); c2 = None if c is None else c + (a2 - a + b2 - b) / 2
    add(a2, b2, c2, 8.5, re.sub(r'curve: \[[^\]]*\], ', '', re.search(r'width: [\d.]+, (.*?)\s*\}', l)[1]), '다리 남쪽 램프')
# ── 자전거길: 아차산로와 강변북로 사이 땅 ──
k = cut(BIKE, 110)
for (a, ta), (b, tb) in zip(k, k[1:]): add(a, b, ctrl(a, ta, b, tb), 5, 'kind: "bike"', '자전거길')
k = cut([(11583.8, 1806.2), (11575, 1780), (11588, 1745), (11608, 1715), (11614, 1688)], 60)      # 천호대교 밑 ~ 원형 램프 밑
for (a, ta), (b, tb) in zip(k, k[1:]): add(a, b, ctrl(a, ta, b, tb), 5, 'kind: "bike"', '자전거길')
s = rd('map_data.js'); nl = '\r\n' if '\r\n' in s else '\n'; fr = lambda l: frozenset(ab(l)); kill = {fr(l) for v in BASE.values() for l in v}
def edit(name, fn, add_):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]; print(name, len(L), '→', len(K), '+', len(add_)); K[-1] += '' if '//' in K[-1] or K[-1].rstrip().endswith((',', '[')) else ','; s = s[:i] + nl.join(K + add_) + s[e:]
edit('ROAD_SEGMENTS', lambda l: None if tag in l or (AB.match(l) and fr(l) in kill and '[워커힐]' not in l) else l, out)
# 새 길 위에 걸친 옛 나무는 뺀다
ln = [LineString([a, *([(a[0] + 2 * c[0] + b[0]) / 4, (a[1] + 2 * c[1] + b[1]) / 4] and [((a[0] + 2 * c[0] + b[0]) / 4, (a[1] + 2 * c[1] + b[1]) / 4)] if (c := cv(l)) is not None else []), b]).buffer(num(l, 'width') / 2 + num(l, 'sidewalk', 0) + 3) for l in out for a, b in [ab(l)]]; RB = unary_union(ln)
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m_[1]); T2 = [q for q in T if not RB.contains(Point(q[:2]))]; print('길에 걸린 나무', len(T) - len(T2)); s = s[:m_.start(1)] + json.dumps(T2) + s[m_.end(1):]; wr('map_data.js', s)
# ── 물가 ── SHORE 동쪽을 물로: 둔치 조각은 도려내고, 모자란 물을 채운다
EAST = Polygon(SHORE + [(11700, 1850), (12600, 1850), (13100, -1660)]).buffer(0); ZONE = EAST
t = rd('river_data.js'); n2 = '\r\n' if '\r\n' in t else '\n'; L = t.split(n2); mark = '"vw":1'; keep = []; W = []
RF = os.path.join(HERE, 'base_river.json')
if not os.path.exists(RF): json.dump([l for l in L if l.startswith('{"n":"한강"') and '"k":"b"' in l and (p := json.loads(l.rstrip().rstrip(',')))and Polygon(list(zip(p['p'][::3], p['p'][1::3]))).buffer(0).intersection(EAST).area > 1 and min(p['p'][::3]) < 12700 and 'nd' not in p], open(RF, 'w'), ensure_ascii=False, indent=0)
BR = json.load(open(RF)); pts3 = []; added = []
for l in L:
    if mark in l or l in BR: continue
    if l.startswith('{"n":"한강"') and '"k":"b"' in l and (p := json.loads(l.rstrip().rstrip(','))) and 'nd' not in p and min(p['p'][::3]) < 12700 and Polygon(list(zip(p['p'][::3], p['p'][1::3]))).buffer(0).intersection(EAST).area > 1: continue      # make_riverside가 되살린 옛 둔치
    keep.append(l)
    if l.startswith('{"n":"한강"') and '"k":"w"' in l: p = json.loads(l.rstrip().rstrip(',')); q = [tuple(p['p'][i:i + 3]) for i in range(0, len(p['p']), 3)]; W.append(Polygon([v[:2] for v in q]).buffer(0)); pts3 += q
OLDW = unary_union([w for w in W if w.intersects(EAST.buffer(50))]); P3 = np.array(pts3); S_ = LineString(SHORE); near = lambda x, z: float(P3[np.argmin(np.hypot(P3[:, 0] - x, P3[:, 1] - z)), 2])
def piece(g, kind, lv, extra):
    for q in (g.geoms if hasattr(g, 'geoms') else [g]):
        if q.geom_type != 'Polygon' or q.area < 30: continue
        c = list(shapely.geometry.polygon.orient(Polygon(q.exterior), 1).exterior.coords)[:-1]; c = [v for i, v in enumerate(c) if hypot(v[0] - c[i - 1][0], v[1] - c[i - 1][1]) > .15]
        ew = ''.join('1' if (S_.distance(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) < .6) == (kind == 'w') else '0' for a, b in zip(c, c[1:] + c[:1]))
        added.append(json.dumps(dict(n='한강', k=kind, wide=1, p=[v for x, z in c for v in (round(x, 1), round(z, 1), round(lv(x, z), 2))], ew=ew, **extra, vw=1), ensure_ascii=False, separators=(',', ':')) + ',')
new = EAST.difference(OLDW); WF = os.path.join(HERE, 'base_water.json')      # 맞닿은 옛 물 조각은 새 물과 한 덩이로 합친다(이음선이 안 보이게)
OW = []
for l in list(keep):
    if not (l.startswith('{"n":"한강"') and '"k":"w"' in l): continue
    p = json.loads(l.rstrip().rstrip(',')); q = [tuple(p['p'][i:i + 3]) for i in range(0, len(p['p']), 3)]; g = Polygon([v[:2] for v in q]).buffer(0)
    if g.distance(EAST) < 1 and min(v[0] for v in q) < 12700: OW.append((l, q, g))
if not os.path.exists(WF): json.dump([l for l, *_ in OW], open(WF, 'w'), ensure_ascii=False, indent=0)
OW = []
for l in json.load(open(WF)): p = json.loads(l.rstrip().rstrip(',')); q = [tuple(p['p'][i:i + 3]) for i in range(0, len(p['p']), 3)]; OW.append((l, q, Polygon([v[:2] for v in q]).buffer(0)))
keep = [l for l in keep if l not in {o[0] for o in OW}]; zs = sorted((o[2].bounds[1], o[2].bounds[3], i) for i, o in enumerate(OW)); OE = {frozenset((a[:2], b[:2])) for l, q, _ in OW for a, b, e in zip(q, q[1:] + q[:1], json.loads(l.rstrip().rstrip(','))['ew']) if e == '1'}
P3 = np.array([v for _, q, _ in OW for v in q]); print('합친 물 조각', [(round(a), round(b)) for a, b, _ in zs]); new = EAST.difference(unary_union([o[2] for o in OW]))
def piece2(g, q):
    c = list(shapely.geometry.polygon.orient(Polygon(g.exterior), 1).exterior.coords)[:-1]; c = [(round(a, 1), round(b, 1)) for a, b in c]; c = [v for i, v in enumerate(c) if v != c[i - 1]]; lv = {v[:2]: v[2] for v in q}
    ew = ''.join('1' if S_.distance(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)) < .6 or frozenset((a, b)) in OE else '0' for a, b in zip(c, c[1:] + c[:1]))
    added.append(json.dumps(dict(n='한강', k='w', wide=1, p=[v for x, z in c for v in (x, z, lv.get((x, z), round(near(x, z), 2)))], ew=ew, jn=1, vw=1), ensure_ascii=False, separators=(',', ':')) + ',')
done = []
for a, b, i in zs:
    if OW[i][2].area < 1000: added.append(OW[i][0].replace('"wide":1', '"wide":1,"vw":1')); continue
    add_ = new.intersection(box(11000, a, 13500, b)).difference(unary_union(done) if done else Polygon()); done.append(add_); g = unary_union([OW[i][2].buffer(.06, join_style=2), add_.buffer(.06, join_style=2)]).buffer(-.06, join_style=2); g = max(g.geoms, key=lambda v: v.area) if hasattr(g, 'geoms') else g; piece2(g.simplify(.05), OW[i][1])
left = new.difference(unary_union(done)); piece(left, 'w', near, dict(jn=1)); print('남은 물 넓이', round(left.area))
for l in BR:      # 둔치에서 물이 된 부분을 뺀 나머지
    p = json.loads(l.rstrip().rstrip(',')); q = [tuple(p['p'][i:i + 3]) for i in range(0, len(p['p']), 3)]; A = np.array(q); piece(Polygon([v[:2] for v in q]).buffer(0).difference(EAST.buffer(.05)).difference(box(11000, -1490, 13500, 1640)), 'b', lambda x, z: float(A[np.argmin(np.hypot(A[:, 0] - x, A[:, 1] - z)), 2]), {k: p[k] for k in ('jn',) if k in p and isinstance(p[k], int)})
i = next(i for i, l in enumerate(keep) if l.startswith('export const RIVERS')) + 1; wr('river_data.js', n2.join(keep[:i] + added + keep[i:])); print('강 조각: 바꾼 둔치', len(BR), '새로', len(added))
# ── 산책로·물가 풀(riverside_data.js) ──
q = rd('riverside_data.js'); CUT = Polygon(SHORE + [(11800, 1850), (12600, 1850), (13200, -1700), (12960, -1760)]).buffer(12)
def clip(P, k):      # 고친 구역에 든 마디를 빼고 토막 낸다
    o, c = [], []
    for i in range(0, len(P), k):
        if CUT.contains(Point(P[i], P[i + 1])): o.append(c); c = []
        else: c += P[i:i + k]
    return [v for v in o + [c] if len(v) >= 2 * k]
for name, k in (('WALKS', 2), ('EDGES', 2), ('PEDS', 3)):
    m = re.search(rf'export const {name} = (\[.*?\]);', q, re.S); J = json.loads(m[1]); O = []
    for v in J:
        P = v['p'] if isinstance(v, dict) else v; C = clip(P, k); O += [v] if len(C) == 1 and len(C[0]) == len(P) else [dict(v, p=c) if isinstance(v, dict) else c for c in C]
    if name == 'EDGES': O.append([round(float(c), 1) for v in LineString(SHORE).parallel_offset(-.1).coords for c in v]) if not any(abs(v[0] - SHORE[0][0]) < 1 or abs(v[-2] - SHORE[0][0]) < 1 for v in O) else None
    print(name, len(J), '→', len(O)); q = q[:m.start(1)] + '[' + ',\n'.join(json.dumps(v, separators=(',', ':')) for v in O) + ']' + q[m.end(1):]
wr('riverside_data.js', q)
for n in ('neighborhood3d.js', 'map_editor.html', 'index.html', 'riverside.js'):
    if os.path.exists(ROOT + n): f = rd(n); g = re.sub(r'((?:river_data|riverside_data|riverside|map_data|neighborhood3d)\.js\?v=)\w+', r'\g<1>' + VER, f); g != f and wr(n, g)
f = rd('neighborhood3d.js'); a, b = 'jn: !!r.jn }', 'const sealGap = !!S.meta?.rail'      # vw: 물가 벽 둘레 틈을 땅 색 띠로 막는다
if 'vw: !!r.vw' not in f: assert f.count(a) == 1 and f.count(b) == 1, (f.count(a), f.count(b)); wr('neighborhood3d.js', f.replace(a, 'jn: !!r.jn, vw: !!r.vw }').replace(b, 'const sealGap = !!S.meta?.rail || !!S.meta?.vw'))

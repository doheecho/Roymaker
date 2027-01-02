# map_data.js와 좌표가 박힌 자료·코드를 새 자리로 옮긴다. 한 번만 돌린다(README 참고). MAP_ONLY=1이면 map_data.js만
import re, os, json; from field import *
R_ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); rd = lambda p: open(R_ + p, encoding='utf8', newline='').read()
def wr(p, s): open(R_ + p, 'w', encoding='utf8', newline='').write(s)
fm = lambda v: f'{round(float(v), 1):g}'; NUM = r'(-?\d+(?:\.\d+)?)'; n = {}
near = lambda x, z: -8700 < x < -3800 and -6300 < z < 2100
def u(x, z): a, b = U(x, z); return float(a[0]), float(b[0])
SAM = C['삼성']; TAGC = {'삼성본관': C['삼성'], '시청': C['시청'], '서울역앞': C['서울역앞'], '남산공원': C['남산']}
ID = {538: C['삼성'], 552: C['광화문'], 553: C['광화문'], 760: C['광화문'], 761: C['광화문'], 606: C['시청'], 635: C['서울역'], 767: (13.5, -23.), 663: C['남산'], 547: (19.2, -27.8), 548: (23.2, -32.5), 768: (5., -17.)}      # 767·547·548·768은 브이월드 건물 윤곽에 따로 맞춤
S = rd('map_data.js').split('\n'); tag = lambda l: (re.findall(r'// \[([^\]]+)\]', l) or ['-'])[0]
# 1) 도로 마디: 삼성본관 도로의 마디는 그 구역을 따르고, 나머지는 이동장. 몇 마디는 영상의 차도 가운데로 직접 놓는다(KNOT: 옛 자리 → 새 자리)
KNOT = {(-6555, -1005.): (-6635.5, -1055.5), (-6588., -868.): (-6661.5, -897.5)}
cur = ''; segs = []
P2 = lambda k, l: (lambda m: m and (float(m[1]), float(m[2])))(re.search(rf'\b{k}: \[ *{NUM} *, *{NUM}', l))
for l in S:
    m = re.match(r'export const (\w+)', l); cur = m[1] if m else cur
    if cur == 'ROAD_SEGMENTS' and re.match(r'\s*\{', l): segs.append((P2('a', l), P2('b', l), P2('curve', l), tag(l)))
SN = {p for a, b, c, t in segs if t == '삼성본관' for p in (a, b)}
HYO = {p for a, b, c, t in segs if t == '효창공원' for p in (a, b)}      # 이미 브이월드 자리인 이웃 도로
kn = {}
# 터널·진입로(make_roads, '갈림목' 표시)는 이미 브이월드 자리라 두고, 옛 도로와 만나는 마디만 옛 도로를 따라간다
GAL = {p for a, b, c, t in segs if t == '갈림목' for p in (a, b)} - {p for a, b, c, t in segs if t != '갈림목' for p in (a, b)}
def knot(p):
    if not near(*p) or p in HYO or p in GAL: return p
    if p in kn: return kn[p]
    for k, v in KNOT.items():
        if abs(k[0] - p[0]) < 1.1 and abs(k[1] - p[1]) < 1.1: kn[p] = v; return v
    d = SAM if p in SN else u(*p)
    # 세종대로사거리~청계광장: 차도가 브이월드보다 동쪽이라 조금 더 서쪽으로
    for q, e in NUDGE.items():
        if abs(q[0] - p[0]) < 1.1 and abs(q[1] - p[1]) < 1.1: d = (d[0] + e[0], d[1] + e[1])
    kn[p] = (p[0] + d[0], p[1] + d[1]); return kn[p]
NUDGE = {}
for a, b, c, t in segs:
    if t == '-' and a and -6530 < a[0] < -6460 and -2780 < a[1] < -2480 and -6530 < b[0] < -6460: 
        for p in (a, b): NUDGE[p] = {True: (-12., 0.), False: (-7., 0.)}[p[1] < -2540] if p[1] > -2700 else (0., 0.)
def ctrl(a, b, c, t):                                   # 조절점: 두 끝의 이동량을 섞어 굽은 모양을 지킨다
    if t == '삼성본관': return c[0] + SAM[0], c[1] + SAM[1]
    A, B = knot(a), knot(b); w = np.hypot(c[0] - a[0], c[1] - a[1]); w = w / (w + np.hypot(c[0] - b[0], c[1] - b[1]) + 1e-6)
    return c[0] + (A[0] - a[0]) * (1 - w) + (B[0] - b[0]) * w, c[1] + (A[1] - a[1]) * (1 - w) + (B[1] - b[1]) * w
CURVE = {((-6636., -1030.), (-6555., -1005.)): None, ((-6555., -1005.), (-6471., -1088.)): (-6530, -1081), ((-6555., -1005.), (-6588., -868.)): None, ((-6588., -868.), (-6673., -765.)): (-6663, -840)}
def curve_fix(a, b):
    for (p, q), v in CURVE.items():
        if all(abs(x - y) < 1.1 for x, y in zip((*p, *q), (*a, *b))): return True, v
    return False, None
# 2) 정류장은 가장 가까운 도로의 같은 자리·같은 쪽으로
def bez(a, b, c, t): c = c or ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); t = t[:, None]; A, B, Q = map(np.array, (a, b, c)); return A * (1 - t) ** 2 + 2 * Q * t * (1 - t) + B * t ** 2
T = np.linspace(0, 1, 41); BZ = [(bez(a, b, c, T), k) for k, (a, b, c, t) in enumerate(segs) if near(*a) and near(*b)]
def stop(x, z):
    d, i, k = min((float(np.hypot(P[:, 0] - x, P[:, 1] - z).min()), int(np.hypot(P[:, 0] - x, P[:, 1] - z).argmin()), k) for P, k in BZ)
    if d > 60: a, b = u(x, z); return x + a, z + b
    a, b, c, t = segs[k]; P = bez(a, b, c, T); fx, v = curve_fix(a, b); Q = bez(knot(a), knot(b), (v if fx else ctrl(a, b, c, t) if c else None), T); i = min(max(i, 1), 39)
    tn = lambda P: (lambda v: v / np.hypot(*v))(P[i + 1] - P[i - 1]); e, f = tn(P), tn(Q); r = np.array([x, z]) - P[i]; al, lat = r @ e, r @ np.array([-e[1], e[0]]); q = Q[i] + f * al + np.array([-f[1], f[0]]) * lat; da = np.degrees(np.arctan2(e[1], e[0]) - np.arctan2(f[1], f[0])); return float(q[0]), float(q[1]), float((da + 180) % 360 - 180)
def pairs(l, d=None, k=''):
    def f(m):
        x, z = float(m[1]), float(m[2])
        if not near(x, z): return m[0]
        a, b = d or u(x, z)
        if abs(a) + abs(b) < .05: return m[0]
        n[k] = n.get(k, 0) + 1; return f'[{fm(x + a)}, {fm(z + b)}{m[3] or ""}]'
    return re.sub(rf'\[ *{NUM} *, *{NUM}( *, *-?\d+(?:\.\d+)?)? *\]', f, l)
def put(l, k, v): return re.sub(rf'\b{k}: \[[^\]]*\]', f'{k}: [{fm(v[0])}, {fm(v[1])}]', l, count=1)
out = []; cur = ''; ids = {}
for l in S:
    m = re.match(r'export const (\w+)', l); cur = m[1] if m else cur; t = tag(l)
    if l.lstrip().startswith('//') or (t in ('효창공원', '갈림목') and cur != 'ROAD_SEGMENTS'): out.append(l); continue
    if cur == 'PLACES':
        i = re.search(r'\bid: (\d+)', l); q = re.search(rf'\bx: {NUM}, z: {NUM}', l)
        if i and q and near(float(q[1]), float(q[2])):
            x, z = float(q[1]), float(q[2]); i = int(i[1]); rot = 0
            if i in ID: X, Z = x + ID[i][0], z + ID[i][1]
            elif '정류장.glb' in l: r = stop(x, z); X, Z = r[:2]; rot = r[2] if len(r) > 2 else 0
            elif '경복궁_' in l: X, Z = x + C['궁'][0], z + C['궁'][1]
            elif t in TAGC: X, Z = x + TAGC[t][0], z + TAGC[t][1]
            else: a, b = u(x, z); X, Z = x + a, z + b
            if abs(X - x) + abs(Z - z) > .05:
                n['PLACES'] = n.get('PLACES', 0) + 1; l = l[:q.start()] + f'x: {fm(X)}, z: {fm(Z)}' + l[q.end():]; ids[i] = (round(X - x, 2), round(Z - z, 2))
                if abs(rot) > .3: l = re.sub(r'rotationDeg: (-?[\d.]+)', lambda m: f'rotationDeg: {fm((float(m[1]) + rot + 180) % 360 - 180)}', l)
    elif cur == 'ROAD_SEGMENTS':
        a, b, c = P2('a', l), P2('b', l), P2('curve', l)
        if a and (near(*a) or near(*b)):
            A, B = knot(a), knot(b)
            if max(abs(A[0] - a[0]), abs(A[1] - a[1]), abs(B[0] - b[0]), abs(B[1] - b[1])) > .05:
                n['ROAD'] = n.get('ROAD', 0) + 1; fx, v = curve_fix(a, b)
                if fx: l = re.sub(r', curve: \[[^\]]*\]', '', l); l = re.sub(r'(\bwidth: [\d.]+)', rf'\1, curve: [{v[0]}, {v[1]}]', l, count=1) if v else l      # 맵 에디터는 a, b, width 순서만 읽는다
                elif c: l = put(l, 'curve', ctrl(a, b, c, t))
                l = put(put(l, 'a', A), 'b', B)
                for k in ('nodeA', 'nodeB'):
                    if (p := P2(k, l)): l = put(l, k, knot(p))
    elif cur in ('TREES', 'PARKS', 'CROSSWALKS', 'FENCES', 'TERRAIN_SHAPES', 'FILL_ZONES', 'GROUND_ZONES', 'INTERSECTION_ZONES', 'PONDS', 'WATERS', 'APT_COMPLEXES', 'RAILWAYS', 'ROAD_ISLANDS', 'SIMPLE_RAIL_STATIONS', 'GROUND_SPLATS'):
        d = TAGC.get(t) if cur in ('PARKS', 'TERRAIN_SHAPES', 'FILL_ZONES', 'PLACES') else C['궁'] if '경복궁' in l else None
        if d is None and '경복궁' in l: d = C['궁']
        if cur == 'GROUND_SPLATS' and '경복궁' in l: l = re.sub(r'box: \[([^\]]*)\]', lambda m: 'box: [' + ', '.join(fm(float(v) + C['궁'][k % 2]) for k, v in enumerate(m[1].split(','))) + ']', l); n['SPLAT'] = 1
        else: l = pairs(l, d, cur)
        q = re.search(rf'\bx: {NUM}, z: {NUM}', l)
        if q and near(float(q[1]), float(q[2])): x, z = float(q[1]), float(q[2]); a, b = d or u(x, z); n[cur + ' x,z'] = n.get(cur + ' x,z', 0) + 1; l = l[:q.start()] + f'x: {fm(x + a)}, z: {fm(z + b)}' + l[q.end():]
    out.append(l)
wr('map_data.js', '\n'.join(out)); json.dump(ids, open('/tmp/downtown_ids.json', 'w'))
if os.environ.get('MAP_ONLY'): print(n); raise SystemExit                    # main의 새 map_data.js에 다시 입힐 때: 나머지 자료는 이미 옮겨져 있다
# 3) 걷는 길·청계천·궁궐 나무·코드에 박힌 좌표
wr('town_lanes.js', '\n'.join(pairs(l, C['남산'] if 'namsan' in l else None, 'town_lanes') for l in rd('town_lanes.js').split('\n')))
def tri(f, only):
    def one(m):
        v = m[1].split(','); x, z = np.array(v[0::3], float), np.array(v[1::3], float)
        if not near(float(x[0]), float(z[0])): return m[0]
        a, b = U(x, z)
        if np.abs(a).max() + np.abs(b).max() < .05: return m[0]
        n[f] = n.get(f, 0) + 1; v[0::3] = [f'{p:g}' for p in np.round(x + a, 2)]; v[1::3] = [f'{p:g}' for p in np.round(z + b, 2)]; return '"p":[' + ','.join(v) + ']'
    wr(f, '\n'.join(re.sub(r'"p":\[([^\]]+)\]', one, l) if only in l else l for l in rd(f).split('\n')))
tri('cheonggye_data.js', '"p"'); tri('river_data.js', '"n":"청계천"')
s = rd('palace_garden.js'); m = re.search(r'(PALACE_GARDEN = \[)([^\]]+)(\])', s); v = [int(x) for x in m[2].split(',')]; v[0::4] = [x + round(C['궁'][0] * 10) for x in v[0::4]]; v[1::4] = [x + round(C['궁'][1] * 10) for x in v[1::4]]; wr('palace_garden.js', s[:m.start(2)] + ','.join(map(str, v)) + s[m.end(2):]); n['궁 나무'] = len(v) // 4
s = rd('city_fill.js'); assert '[[-6710, -1505, 26]]' in s; wr('city_fill.js', s.replace('[[-6710, -1505, 26]]', f'[[{round(-6710 + SAM[0])}, {round(-1505 + SAM[1])}, 26]]'))
s = rd('neighborhood3d.js'); i = s.index('const SOWOL_TUNNEL'); j = s.index('\n', i); k = s.index('\n', j + 1); D = C['남산']
s = s[:i] + pairs(s[i:j], D, '소월로 굴') + s[j:k].replace('x > -6150 && x < -6040 && z > -25 && z < 75', f'x > {-6150 + D[0]} && x < {-6040 + D[0]} && z > {-25 + D[1]} && z < {75 + D[1]}') + s[k:]
a = '{ x0: -6820, x1: -6250, z0: -3950, z1: -2600 }'; assert a in s; wr('neighborhood3d.js', s.replace(a, '{ x0: -6797, x1: -6227, z0: -3976, z1: -2626 }')); print(n)

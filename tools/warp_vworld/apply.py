# 이동장을 게임 자료에 입힌다(한 번만. 다시 돌리면 두 번 옮겨진다). W_/map_data.old.js = 옮기기 전
import sys; from solve_field import *; from solve_field import _N; from zones import Z as ZN
OLD = open(W_ + 'map_data.old.js', encoding='utf8', newline='').read(); fm = lambda v: f'{round(float(v), 1):g}'; NUM = r'(-?\d+(?:\.\d+)?)'; cnt = {}
rails = json.load(open(W_ + 'rails.json')); crv = {int(k): v for k, v in json.load(open(W_ + 'nodes.json'))['curves'].items()}
def wr(p, s): open(f'{ROOT}/{p}', 'w', encoding='utf8', newline='').write(s)
rd = lambda p: open(f'{ROOT}/{p}', encoding='utf8', newline='').read()
ZID = {i: z[2] for z in ZS for i in z[3]}; ZT = {t: z[4] for z in ZN for t in z[3]}
# 점을 한꺼번에 계산해 둔다
class Lazy:
    def __init__(s): s.m = {}
    def need(s, P):
        P = [p for p in set(P) if p not in s.m]
        if P: a = np.array(P); x, z = U1(a[:, 0], a[:, 1]); s.m.update({p: (float(u), float(v)) for p, u, v in zip(P, x, z)})
    def __getitem__(s, p):
        if p not in s.m: s.need([p])
        return s.m[p]
F = Lazy(); PR = re.compile(rf'\[ *{NUM} *, *{NUM}( *, *-?\d+(?:\.\d+)?)? *\]')
lines = OLD.split('\n'); cur = ''; sec = []
for l in lines: m = re.match(r'export const (\w+)', l); cur = m[1] if m else cur; sec.append(cur)
GEO = {'TREES', 'PARKS', 'CROSSWALKS', 'FENCES', 'TERRAIN_SHAPES', 'FILL_ZONES', 'GROUND_ZONES', 'INTERSECTION_ZONES', 'PONDS', 'WATERS', 'APT_COMPLEXES', 'ROAD_ISLANDS'}
F.need([(float(a), float(b)) for l, s in zip(lines, sec) if s in GEO for a, b, _ in PR.findall(l)]); XZ = re.compile(rf'\bx: {NUM}, z: {NUM}'); F.need([(float(m[1]), float(m[2])) for l in lines for m in [XZ.search(l)] if m])
ND = {(round(n[0], 1), round(n[1], 1)): n for n in _N['nodes']}; F.need([k for k, n in ND.items() if not n[4]])
def node(p):
    n = ND.get((round(p[0], 1), round(p[1], 1)))
    return (n[2], n[3]) if n and n[4] else F[(p[0], p[1])]
def pairs(l, tag, k):
    d = ZT.get(tag)
    def f(m):
        x, z = float(m[1]), float(m[2]); a, b = d or F[(x, z)]
        if abs(a) + abs(b) < .05: return m[0]
        cnt[k] = cnt.get(k, 0) + 1; return f'[{fm(x + a)}, {fm(z + b)}{m[3] or ""}]'
    return PR.sub(f, l)
P2 = lambda k, l: (lambda m: m and (float(m[1]), float(m[2])))(re.search(rf'\b{k}: \[ *{NUM} *, *{NUM}', l)); put = lambda l, k, v: re.sub(rf'\b{k}: \[[^\]]*\]', f'{k}: [{fm(v[0])}, {fm(v[1])}]', l, count=1); add = lambda p, d: (p[0] + d[0], p[1] + d[1])
out = []; ri = -1; rw = -1; moved = {}
for l, s in zip(lines, sec):
    tg = (re.findall(r'// ?\[([^\]]+)\]', l) or ['-'])[0]
    if l.lstrip().startswith('//'): out.append(l); continue
    if s == 'PLACES':
        i = re.search(r'\bid: (\d+)', l); q = XZ.search(l)
        if i and q:
            i = int(i[1]); x, z = float(q[1]), float(q[2]); d = ZID.get(i) or (ZT.get(tg) if tg in ZT else F[(x, z)]) if i not in ZID else ZID[i]
            if tg in FIXTAG and '정류장' not in l: d = (0, 0)
            if abs(d[0]) + abs(d[1]) > .05: l = l[:q.start()] + f'x: {fm(x + d[0])}, z: {fm(z + d[1])}' + l[q.end():]; cnt['PLACES'] = cnt.get('PLACES', 0) + 1; moved[i] = (float(d[0]), float(d[1]))
    elif s == 'ROAD_SEGMENTS' and re.match(r'\s*\{', l):
        ri += 1; a, b, c = P2('a', l), P2('b', l), P2('curve', l); da, db = node(a), node(b); dc = crv.get(ri, (0, 0)) if c else None
        if c and not (ND[(round(a[0], 1), round(a[1], 1))][4] or ND[(round(b[0], 1), round(b[1], 1))][4]): dc = ((da[0] + db[0]) / 2, (da[1] + db[1]) / 2)
        l = put(put(l, 'a', add(a, da)), 'b', add(b, db)); l = put(l, 'curve', add(c, dc)) if c else l; cnt['ROAD'] = cnt.get('ROAD', 0) + 1
        for k in ('nodeA', 'nodeB'):
            if (p := P2(k, l)): l = put(l, k, add(p, node(p)))
    elif s == 'RAILWAYS' and re.match(r'\s*\{', l):
        rw += 1; l = re.sub(r'pts: \[\[.*?\]\]', 'pts: [' + ', '.join(f'[{fm(a)}, {fm(b)}]' for a, b in rails[str(rw)]) + ']', l, count=1)
        l = re.sub(rf'\bx: {NUM}, z: {NUM}', lambda m: (lambda d: f'x: {fm(float(m[1]) + d[0])}, z: {fm(float(m[2]) + d[1])}')(F[(float(m[1]), float(m[2]))]), l)
    elif s == 'SIMPLE_RAIL_STATIONS' and (q := XZ.search(l)):      # 역 가운데 = 옮긴 선로 위 가장 가까운 자리
        x, z = float(q[1]), float(q[2]); o = [(np.hypot(p[0] - x, p[1] - z), i, k) for i, r in enumerate(json.load(open('/home/claude/md.json'))['RAILWAYS']) for k, p in enumerate(r['pts'])]; _, i, k = min(o); p0 = json.load(open('/home/claude/md.json'))['RAILWAYS'][i]['pts'][k]; p1 = rails[str(i)][k]; d = (p1[0] - p0[0], p1[1] - p0[1]) if '한남' not in l and '용산' not in l else (-4, -8) if '한남' in l else (26, -22)
        l = l[:q.start()] + f'x: {fm(x + d[0])}, z: {fm(z + d[1])}' + l[q.end():]
    elif s in GEO:
        l = pairs(l, tg, s)
        if (q := XZ.search(l)): x, z = float(q[1]), float(q[2]); d = ZT.get(tg) or F[(x, z)]; l = l[:q.start()] + f'x: {fm(x + d[0])}, z: {fm(z + d[1])}' + l[q.end():]
    out.append(l)
# 동호대교 서쪽 차도: 압구정 쪽 강 위에 비어 있던 약 200m를 앞뒤 토막 사이에 잇는다
k = next(i for i, l in enumerate(out) if 'deckA: -35.5, deckB: -38.3' in l and 'oneway: 1' in l); e = next(l for l in out if 'deckA: -41.1, deckB: -43.2' in l and 'oneway: 1' in l and 'width: 14' in l)
out.insert(k + 1, re.sub(r'deckA: [-\d.]+, deckB: [-\d.]+', 'deckA: -38.3, deckB: -41.1', put(put(out[k], 'a', P2('b', out[k])), 'b', P2('a', e))))
wr('map_data.js', '\n'.join(out)); json.dump(moved, open(W_ + 'moved.json', 'w')); print(cnt)
if os.environ.get('MAP_ONLY'): raise SystemExit
# ── 단지 땅 자료: 구역째 ──
for nm, rx, gs, tg, d in ZN:
    for g in gs:
        f = f'{g}_ground_data.js'; t = rd(f); k = 0
        def sh(m):
            global k; v = json.loads(m[2]); v[0] = round(v[0] + d[0], 4); v[1] = round(v[1] + d[1], 4); k += 1; return m[1] + json.dumps(v, separators=(',', ':'))
        def abs_(m): global k; k += 1; return m[1] + json.dumps([[round(a + d[0], 2), round(b + d[1], 2)] for a, b in json.loads(m[2])], separators=(',', ':'))
        fit = '"fit"' in t; t = re.sub(r'("(?:fit|o)": ?)(\[[^\]]*\])', sh, t)
        if not fit: t = re.sub(r'("edge": ?)(\[\[.*?\]\])', abs_, t)
        if g == 'shilla': t = re.sub(r'("ring": ?)(\[\[.*?\]\])', abs_, t)
        wr(f, t); print(g, '기준점', k)
# ── 좌표가 [x, z, …] 평평한 배열인 것들 ──
def flat(v, n): v = list(v); P = [(v[i], v[i + 1]) for i in range(0, len(v) - 1, n)]; F.need(P); [v.__setitem__(slice(i, i + 2), [round(v[i] + F[p][0], 2), round(v[i + 1] + F[p][1], 2)]) for i, p in zip(range(0, len(v) - 1, n), P)]; return v
js = lambda v: json.dumps(v, separators=(',', ':'))
def seg(f, n, skip=None):
    o = []; 
    for l in rd(f).split('\n'):
        o.append(l if skip and skip in l else re.sub(r'"p":(\[[^\]]+\])', lambda m: '"p":' + js(flat(json.loads(m[1]), n)), l))
    wr(f, '\n'.join(o)); print(f)
seg('river_data.js', 3, '"vw":1'); seg('cheonggye_data.js', 3)
t = rd('riverside_data.js'); L = t.split('\n'); cur = ''
for i, l in enumerate(L):
    m = re.match(r'export const (\w+) = ', l); cur = m[1] if m else cur
    if cur in ('WALKS', 'DRIVES'): L[i] = re.sub(r'"p":(\[[^\]]+\])', lambda m: '"p":' + js(flat(json.loads(m[1]), 2)), l)
    elif cur == 'PEDS': L[i] = re.sub(r'"p":(\[[^\]]+\])', lambda m: '"p":' + js(flat(json.loads(m[1]), 3)), l)
    elif cur == 'EDGES': L[i] = re.sub(r'\[(-?[\d.]+(?:,-?[\d.]+)+)\]', lambda m: js(flat(json.loads(m[0]), 2)), l)
    elif cur in ('COURTS', 'LOTS'): L[i] = re.sub(r'\[(-?[\d.]+),(-?[\d.]+),', lambda m: (lambda d: f'[{float(m[1]) + d[0]:.1f},{float(m[2]) + d[1]:.1f},')(F[(float(m[1]), float(m[2]))]), l)
wr('riverside_data.js', '\n'.join(L))
t = rd('town_lanes.js'); wr('town_lanes.js', '\n'.join(l if l.lstrip().startswith('//') else pairs(l, '-', 'town_lanes') for l in t.split('\n')))
# ── 모노레일: 대현산배수지공원 구역째 ──
DM = next(z[4] for z in ZN if z[0] == '대현산배수지'); print(rd('monorail_data.js')[-900:])
json.dump([list(DM)], open(W_ + 'mono.json', 'w')); print(cnt)
# geumho 바깥 격자(p), 모노레일, 코드에 박힌 자리
t = rd('geumho_ground_data.js'); dg = next(z[4] for z in ZN if z[0] == '금호초'); t = re.sub(r'("p": ?)(\[[^\]]*\])', lambda m: m[1] + js([round(v + (dg[i] if i < 2 else 0), 2) for i, v in enumerate(json.loads(m[2]))]), t, count=1); wr('geumho_ground_data.js', t)
t = rd('monorail_data.js'); i = t.index('{', t.index('export const MONORAIL')); e = t.rindex('}') + 1; M = json.loads(t[i:e]); print({k: type(v).__name__ for k, v in M.items()}); M['path'] = [[round(a + DM[0], 2), b, round(c + DM[1], 2)] for a, b, c in M['path']]
for s_ in M.get('stations', []):
    if 'x' in s_: s_['x'] = round(s_['x'] + DM[0], 2); s_['z'] = round(s_['z'] + DM[1], 2); s_['inX'] = round(s_['inX'] + DM[0], 2); s_['inZ'] = round(s_['inZ'] + DM[1], 2)
M['walls'] = [[round(w[0] + DM[0], 2), round(w[1] + DM[1], 2), round(w[2] + DM[0], 2), round(w[3] + DM[1], 2), *w[4:]] for w in M['walls']]; wr('monorail_data.js', t[:i] + js(M) + t[e:])
n3 = rd('neighborhood3d.js'); PHD = (-9, -4); a = 'const PH2_GATE_ANCHORS = { main: [-367.2, 133.4], back: [-56, -168.7] };'; assert a in n3; n3 = n3.replace(a, f'const PH2_GATE_ANCHORS = {{ main: [{-367.2 - 9:g}, {133.4 - 4:g}], back: [{-56 - 9}, {-168.7 - 4:g}] }};')
i = n3.index('function buildParkHillsGreenGround()'); j = n3.index('\n  ];', i); blk = n3[i:j]; n3 = n3[:i] + PR.sub(lambda m: f'[{fm(float(m[1]) - 9)}, {fm(float(m[2]) - 4)}]', blk) + n3[j:]
i = n3.index('for (const [x1, z1, x2, z2] of [[-7063.07,'); j = n3.index(']])', i) + 2; n3 = n3[:i] + re.sub(r'\[(-?[\d.]+),(-?[\d.]+),(-?[\d.]+),(-?[\d.]+)\]', lambda m: '[' + ','.join(f'{float(m[k]) + (8 if k % 2 else -20):g}' for k in (1, 2, 3, 4)) + ']', n3[i:j]) + n3[j:]; wr('neighborhood3d.js', n3)
# 노선표(busstops.csv)에 없는 정류장도 안내판에 이름이 나오게: busstop_names.json
n3 = rd('neighborhood3d.js')
for a, b in [('let acc = (Math.abs(Math.round(poly[0][0] * 7 + poly[0][1] * 3)) % 200) + 60;', 'let acc = 320; // 첫 자리부터 놓아 본다(물길 좌표가 조금 바뀌어도 사라지지 않게)'),
             ('async function loadBusStopData() {\n', 'let busStopNames = {}; // 노선표에 없는 정류장의 이름(번호 → 이름)\nfetch("busstop_names.json").then((r) => (r.ok ? r.json() : {})).then((d) => { busStopNames = d; }).catch(() => {});\nasync function loadBusStopData() {\n'),
             ('const info = busStopData.get(stopId) || { stopName: "버스정류장", routes: [] };', 'const info = busStopData.get(stopId) || { stopName: busStopNames[stopId] || "버스정류장", routes: [] };'),
             (': { stopId: id, stopName: "버스정류장", routes: [] };', ': { stopId: id, stopName: busStopNames[id] || "버스정류장", routes: [] };')]: assert n3.count(a) == 1, a; n3 = n3.replace(a, b)
wr('neighborhood3d.js', n3)
# 금호파크힐스 동쪽 차로 경사로 보도(좌표가 코드에 박혀 있음)도 파크힐스만큼
n3 = rd('neighborhood3d.js'); i = n3.index('function buildParkHillsEastRampSidewalks()'); j = n3.index('\n}\n', i); b = n3[i:j]
b = re.sub(r'\[(-?\d+\.\d+), (-\d+\.\d+)\]', lambda m: f'[{float(m[1]) - 9:g}, {float(m[2]) - 4:g}]', b)
for p, q in (('-52.8', '-56.8'), ('52.6 + Math', '43.6 + Math'), ('(-46.5 - rz)', '(-50.5 - rz)')): assert p in b, p; b = b.replace(p, q)
n3 = n3[:i] + b + n3[j:]; wr('neighborhood3d.js', n3)

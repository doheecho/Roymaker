# 삼성본관 일대를 map_data.js에 넣는다. 다시 돌려도 된다(`[삼성본관]` 줄을 지우고 새로 넣는다)
# 쓰는 법: python3 apply_map.py [버전]   (버전을 주면 캐시 숫자도 올린다)
import re, sys, json
from layout import *
VER = sys.argv[1] if len(sys.argv) > 1 else None; TAG = '// [삼성본관]'; MD = ROOT + 'map_data.js'
s = open(MD, encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; g1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{g1(p[0])}, {g1(p[1])}]'
def edit(name, keep, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [q for q in (keep(l) for l in L) if q is not None]
    if add:
        b, c, m = K[-1].partition(' //')
        if b.rstrip().endswith('}'): K[-1] = b.rstrip() + ',' + c + m
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
# ── 도로 ──
OLD = [(NE, (-6573.7, -1471.2)), ((-6573.7, -1471.2), (-6722.1, -1017.7)), ((-6722.1, -1017.7), (-6835.3, -938.6)), ((-6841.7, -908.8), (-6913.5, -732.9)), ((-6913.5, -732.9), S0), (E0, (-6722.1, -1017.7)), (W0, (-6926, -915.3)), ((-6835.3, -938.6), (-6926, -915.3)), ((-6835.3, -938.6), (-6841.7, -908.8))]
OLDK = {frozenset(q) for q in OLD}; hit = []
def rf(l):
    if TAG in l: return None
    m = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if m and frozenset(((float(m[1]), float(m[2])), (float(m[3]), float(m[4])))) in OLDK: hit.append(l); return None
    return l
SIG = {r1(p) for p in (J1, J2, J3, JMS, JMN, J12N, JW, J7, J7S)}; MID = {r1(p) for p in (X1, X2, X3, X4, JS, J1N, JM, J11)}; KEEP0 = {r1(p) for p in (NE, E0, W0, S0)}
rows = []
for v in SEG:
    f = ''
    for e in 'ab':
        p = v[e]
        if p in MID: f += f', crosswalk{e.upper()}: false, signal{e.upper()}: false'
        elif p not in SIG and p not in KEEP0: f += f', signal{e.upper()}: false'
    rows.append(f'  {{ a: {pr(v["a"])}, b: {pr(v["b"])}, width: {v["w"]:g}' + (f', curve: {pr(v["k"])}' if v['k'] else '') + f', sidewalk: {v["sw"]:g}, lanes: {v["lanes"]}{f} }}, {TAG} {v["name"]}')
edit('ROAD_SEGMENTS', rf, rows); print('지운 예전 도로', len(hit))
# ── 장소 ──
Cc = lambda g: (g.representative_point().x, g.representative_point().y)
M = f'rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", noBox: true, noLabel: true'
P0 = [(3900, '삼성본관 일대', 'place_삼성본관일대'), (3901, '삼성본관 일대 간판', 'place_삼성본관일대간판')] if os.path.exists(ROOT + 'models/place_삼성본관일대.glb') else []
NM = [(3902, '삼성본관빌딩', B['main'], 5), (3903, '부영태평빌딩', B['bt0'], 5), (3904, '태평로빌딩', B['tpr'], 5), (3905, '신한은행 본점', B['shin'], 5), (3906, '대한상공회의소', B['kcB'], 5), (3907, '서울시청 서소문2청사', B['city'], 5), (3908, '부영그룹 본사', B['by'], 5), (3909, '퍼시픽타워', B['pac'], 5), (3910, '소공동주민센터', B['jumin'], 3), (3911, '서소문교회', B['church'], 3)]
add = [f'  {{ id: {i}, name: "{n}", floors: 1, type: "기타", x: {OX:g}, z: {OZ:g}, model: "models/{f}.glb", {M} }}, {TAG}' for i, n, f in P0] + [f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "상가", x: {g1(Cc(g)[0])}, z: {g1(Cc(g)[1])}, noBox: true }}, {TAG}' for i, n, g, fl in NM]
GATE = D(912, 842)                                       # 숭례문: 카카오맵 자리에서 공원 울타리가 찻길에 안 걸리게 남동쪽으로 조금 비켰다. 정류장은 옮긴 길의 보도 위로
MV = {538: GATE, **{int(k): v for k, v in json.load(open(HERE + '/stops.json')).items()}} if os.path.exists(HERE + '/stops.json') else {538: GATE}
def pf(l):
    if TAG in l: return None
    m = re.match(r'\s*\{ id: (\d+),', l); i = m and int(m[1])
    if i and 3900 <= i <= 3911: raise SystemExit('번호 겹침 ' + l[:90])
    if i not in MV: return l
    l = re.sub(r'x: [-\d.]+, z: [-\d.]+', f'x: {g1(MV[i][0])}, z: {g1(MV[i][1])}', l, count=1)
    return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {MV[i][2]:g}', l, count=1) if len(MV[i]) > 2 else l
edit('PLACES', pf, add)
# ── 자동 채움 ── 만든 땅은 비우고, 길 건너(서소문로 북쪽·세종대로 동쪽)는 사무 건물로 채워 도심처럼 보이게
ring = lambda g: '[' + ', '.join(pr(p) for p in list(Polygon(g.exterior).simplify(.8).exterior.coords)[:-1]) + ']'
def side(names, w, sd, a=0, b=1): l = LineString([p for v in SEG if v['name'] in names for p in v['line'].coords]); return l
n_ = unary_union([LineString([D(-330, -195), D(-60, -275), D(210, -335), D(480, -455), D(840, -625), D(1190, -795)]).buffer(62, cap_style=2, single_sided=True)]); e_ = Polygon([D(1395, -500), D(1330, -380), D(1190, 90), D(1115, 320), D(1060, 520), D(1230, 520), D(1400, 60), D(1560, -470)])
OFFICE = [g for z in (n_, e_) for g in geoms(z.buffer(0).difference(RB.buffer(2)), 400)]
edit('FILL_ZONES', lambda l: None if TAG in l else l, [f'  {{ name: "삼성본관 일대", style: "empty", pts: {ring(g)} }}, {TAG}' for g in SITE] + [f'  {{ name: "삼성본관 건너편 사무 구역", style: "office", floors: [8, 16], pts: {ring(g)} }}, {TAG}' for g in OFFICE])
from shapely import contains_xy
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m[1]); no = unary_union([RB] + SITE); T2 = [t for t in T if not contains_xy(no, *t[:2])]
if len(T) != len(T2): s = s[:m.start(1)] + json.dumps(T2) + s[m.end(1):]
open(MD, 'w', encoding='utf8', newline='').write(s); print('나무', len(T), '→', len(T2))
if VER:
    for fn, pat in (('index.html', r'(neighborhood3d\.js\?v=)\w+'), ('neighborhood3d.js', r'(map_data\.js\?v=)\w+')): q = open(ROOT + fn, encoding='utf8', newline='').read(); q, k = re.subn(pat, r'\g<1>' + VER, q); print(fn, k); open(ROOT + fn, 'w', encoding='utf8', newline='').write(q)

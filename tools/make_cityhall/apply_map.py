"""layout.py의 도로·땅·장소를 map_data.js에 넣고 버전을 올린다. 다시 돌려도 된다: python3 apply_map.py 버전"""
import json, re, sys
import layout as L
VER = sys.argv[1]; R_ = L.ROOT; TAG = '// [시청]'; s = open(R_ + 'map_data.js', encoding='utf8').read()
r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: '[' + ', '.join([r1(p[0]), r1(p[1])] + [f'{v:g}' for v in p[2:]]) + ']'; js = lambda v: {True: 'true', False: 'false'}.get(v, v) if isinstance(v, bool) else pr(v) if isinstance(v, (tuple, list)) else f'{v:g}'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index('\n];', i); K = [k for k in map(fn, s[i:e].split('\n')) if k is not None]
    if add and not re.search(r'[,\[]\s*(//.*)?$', K[-1]): K[-1] = re.sub(r'\}(\s*//.*)?$', lambda m: '},' + (m[1] or ''), K[-1])
    s = s[:i] + '\n'.join(K + add) + s[e:]
key = lambda a, b: frozenset((r1(p[0]), r1(p[1])) for p in (a, b)); DEL = {key(*q) for q in L.OLD} | {key(r['a'], r['b']) for r in L.R}; n = [0]
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if (q and key((q[1], q[2]), (q[3], q[4])) in DEL) or TAG in l: n[0] += 1; return None
    return l
edit('ROAD_SEGMENTS', rf, ['  { ' + ', '.join(f'{k}: {js(v)}' for k, v in r.items() if k != 'name') + f' }}, {TAG} {r["name"]}' for r in L.R]); print('지운 도로', n[0], '새 도로', len(L.R))
edit('TERRAIN_SHAPES', lambda l: None if '"서울시청 터"' in l or '"서울시청 둘레 ' in l else l, [f'  {{ name: "{m}", walls: false, pts: [{", ".join(map(pr, p))}] }}, {TAG}' for m, p in L.shapes()])
def pf(l):
    if re.match(r'\s*\{ id: 606,', l): return f'  {{ id: 606, name: "서울시청", floors: 15, type: "기타", x: {L.CX}, z: {L.CZ:g}, y: {L.LIFT}, model: "models/place_서울시청.glb", ver: "c1", rotationDeg: 0, scaleRatio: {L.SC}, terrain: "baked" }},'
    if re.match(r'\s*\{ id: 561,', l): l = re.sub(r'x: [-\d.]+, z: [-\d.]+', f'x: {L.EXIT5[0]}, z: {L.EXIT5[1]}', l, count=1); return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {L.EXIT5[2]}', l)
    return l
edit('PLACES', pf, []); edit('FILL_ZONES', lambda l: None if '"서울시청 블록"' in l else l, [f'  {{ name: "서울시청 블록", style: "empty", pts: [{", ".join(pr(p) for p in L.block.simplify(1).exterior.coords[:-1])}] }}, {TAG}'])
i = s.index('export const TREES = [') + 21; e = s.index('];', i) + 1; T = json.loads(s[i:e]); box_ = L.block.buffer(3); T2 = [t for t in T if not box_.contains(L.Point(t[:2]))] + [list(t) for t in L.TREES]; s = s[:i] + json.dumps(T2) + s[e:]; print('나무', len(T), '→', len(T2))
# 삼성본관 구역의 서소문로 첫 구간: 시작에서 거꾸로 꺾이던 곡선을 편다(사거리에 보도가 튀어나오던 것)
s = s.replace('b: [-6677, -1542.1], width: 36, curve: [-6454.3, -1659]', 'b: [-6677, -1542.1], width: 36')
open(R_ + 'map_data.js', 'w', encoding='utf8').write(s)
for f, p in (('index.html', r'(neighborhood3d\.js\?v=)\w+'), ('neighborhood3d.js', r'(map_data\.js\?v=)\w+')): t = open(R_ + f, encoding='utf8', newline='').read(); open(R_ + f, 'w', encoding='utf8', newline='').write(re.sub(p, r'\g<1>' + VER, t))

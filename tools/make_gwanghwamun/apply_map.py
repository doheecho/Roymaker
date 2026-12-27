"""layout.py(roads.json)·build.mjs(trees.json) 결과를 map_data.js에 넣는다. 다시 돌려도 된다([광화문블록] 표시가 있는 줄을 지우고 새로 넣는다)."""
import json, os, re
import layout as L
H = L.HERE; MD = H + '/../../map_data.js'; TAG = '// [광화문블록]'; t = open(MD, encoding='utf8').read()
d = json.load(open(H + '/roads.json')); P = L.P; f = lambda v: json.dumps(v)
def block(name, fn):
    global t; i = t.index(f'export const {name} = ['); j = t.index('\n];', i); t = t[:i] + fn(t[i:j]) + t[j:]
def add(s, rows):
    s = '\n'.join(l for l in s.split('\n') if TAG not in l).rstrip(); k = s.rfind('\n') + 1; last = s[k:]
    body, _, com = last.partition(' //')
    if body.rstrip().endswith('}'): s = s[:k] + body.rstrip() + ',' + (' //' + com if com else '')
    return s + '\n' + '\n'.join(rows)
# ── 도로 ── 예전 줄(두 끝 자리로 찾는다)을 빼고 새로 넣는다
OLD = ['-6497,-2697.9|-6490.2,-2933.8', '-6497,-2697.9|-6603.3,-2697', '-6306.3,-3140.7|-6490,-3138', '-6490,-3138|-6498.6,-3423.4', '-6498.6,-3423.4|-6312.8,-3429.4', '-6498.6,-3423.4|-6512,-3561', '-6313.9,-2699.4|-6497,-2697.9', '-6490.2,-2933.8|-6490,-3138', '-6299,-2936.5|-6490.2,-2933.8', '-6894.6,-3670.7|-6864.6,-3383.7', '-6792.7,-2695.5|-7127.2,-2692.8',
       '-6738.6,-2950.1|-6603.3,-2697', '-6603.3,-2697|-6792.7,-2695.5', '-6738.6,-2950.1|-6819.3,-2950.3', '-6819.3,-2950.3|-6792.7,-2695.5', '-6738.6,-2950.1|-6607.9,-2955.6', '-6864.6,-3383.7|-6610.7,-3400.2', '-6864.6,-3383.7|-6819.3,-2950.3', '-6610.7,-3400.2|-6498.6,-3423.4', '-6610.7,-3400.2|-6604.2,-3525.4', '-6604.2,-3525.4|-6612,-3586.5']
def isold(l):
    m = re.search(r'a: \[(-?[\d.]+), *(-?[\d.]+)\], b: \[(-?[\d.]+), *(-?[\d.]+)\]', l)
    return bool(m) and TAG not in l and '{},{}|{},{}'.format(*['%g' % float(v) if abs(float(v)) < 1e5 else v for v in m.groups()]) in OLDN
OLDN = {'{},{}|{},{}'.format(*['%g' % float(v) for v in re.split('[,|]', o)]) for o in OLD}
def roads(s):
    rows = []
    for o in d['roads']:
        q = dict(o); n = q.pop('name'); rows.append('  { ' + ', '.join(f'{k}: {f(v)}' for k, v in q.items()) + f' }}, // {n} {TAG}')
    keep = [l for l in s.split('\n') if not isold(l)]; print('뺀 도로', len(s.split('\n')) - len(keep)); return add('\n'.join(keep), rows)
block('ROAD_SEGMENTS', roads)
# ── 땅 파기 ──
block('TERRAIN_SHAPES', lambda s: add(s, [f'  {{ name: "{o["name"]}", pts: {f(o["pts"])} }}, {TAG}' for o in d['shapes']]))
# ── 장소 ──
pt = lambda p: f'x: {p[0]:.1f}, z: {p[1]:.1f}'
MODEL = 'rotationDeg: 0, terrain: "baked", noBox: true'
rows = [f'  {{ id: 760, name: "광화문광장 블록", floors: 1, type: "기타", {pt(L.r1(P("A3", 560, 700)))}, model: "models/place_광화문광장블록.glb", {MODEL}, noLabel: true }}, {TAG}',
        f'  {{ id: 761, name: "광화문광장 블록 간판", floors: 1, type: "기타", {pt(L.r1(P("A3", 560, 700)))}, model: "models/place_광화문광장블록_간판.glb", {MODEL}, noLabel: true }}, {TAG}']
for i, n, ty, p, fl in [(549, '정부서울청사', '상가', P('A2', 300, 262), 5), (762, '정부서울청사 별관', '상가', P('A3', 250, 220), 5), (551, '세종문화회관', '상가', P('A3', 690, 726), 6), (559, '현대해상 광화문사옥', '상가', P('A5', 690, 40), 5), (763, '포시즌스호텔서울', '상가', P('A5', 300, 345), 5), (764, '세종로공원', '공원', P('A3', 616, 240), 2), (765, '예술의정원', '공원', P('A4', 230, 330), 2), (766, '해치마당', '기타', P('A4', 933, 420), 1)]:
    rows.append(f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", {pt(p)}, noBox: true }}, {TAG}')
def places(s):
    s = '\n'.join(l for l in s.split('\n') if not re.search(r'\bid: (549|551|559),', l) or TAG in l)
    for i, x, z, sc in [(552, -6532, -2815, 1.5), (553, -6543.5, -3158, 1.4)]: s = re.sub(rf'(id: {i}, .*?)x: [-\d.]+, z: [-\d.]+(.*?)scaleRatio: [\d.]+', rf'\g<1>x: {x}, z: {z}\g<2>scaleRatio: {sc}', s)
    e = P('A5', 765, 275); s = re.sub(r'(id: 554, .*?)x: [-\d.]+, z: [-\d.]+', rf'\g<1>x: {e[0]:.1f}, z: {e[1]:.1f}', s); return add(s, rows)
block('PLACES', places)
# ── 광화문광장(관광객이 걷는 자리) — 이름은 게임 이벤트가 쓴다 ──
block('PARKS', lambda s: re.sub(r'(id: 4, name: "광화문광장", pts: )\[\[.*?\]\]', lambda m: m[1] + f([L.r1(q) for q in [(-6526, -2736), (-6530, -3150), (-6536, -3385), (-6607, -3385), P('A3', 690, 300), P('A4', 715, 200), P('A4', 720, 700), P('A5', 725, 300)]]), s))
# ── 나무 ──
T = json.load(open(H + '/trees.json')); i = t.index('export const TREES = ['); a = t.index('[', i); j = t.index('];', a); old = json.loads(re.sub(r',\s*\]$', ']', t[a:j + 1])); B = L.block
from shapely.geometry import Point
old = [q for q in old if not B.contains(Point(q[0], q[1]))]; t = t[:a] + '[' + ', '.join(f(q) for q in old + T) + ']' + t[j + 1:]
open(MD, 'w', encoding='utf8').write(t); print('도로', len(d['roads']), '땅', len(d['shapes']), '나무', len(T))

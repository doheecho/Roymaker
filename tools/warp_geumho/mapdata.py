# map_data.js·town_lanes.js·glb_walks.js의 좌표를 새 자리로(힐스테이트 꼬리표 줄은 tools/make_hillstate가 다시 쓴다). 한 번만 돌린다
import re, sys; from field import *
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../'); PL = {int(k): v for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'places.json'))).items()}
fm = lambda v: f'{round(float(v), 1):g}'
def mv(x, z):
    a, b = UV(x, z); a, b = float(a[0]), float(b[0]); return None if abs(a) + abs(b) < .05 else (x + a, z + b)
n = {}
def pairs(l, k):
    def f(m):
        p = mv(float(m[1]), float(m[2]))
        if p is None: return m[0]
        n[k] = n.get(k, 0) + 1; return f'[{fm(p[0])}, {fm(p[1])}{m[3] or ""}]'
    return re.sub(r'\[ *(-?\d+(?:\.\d+)?) *, *(-?\d+(?:\.\d+)?)( *, *-?\d+(?:\.\d+)?)? *\]', f, l)
def place(l):
    m = re.search(r'\bid: (\d+)', l); q = re.search(r'\bx: (-?[\d.]+), z: (-?[\d.]+)', l)
    if not (m and q): return l
    i = int(m[1]); v = PL.get(i)
    if v: nx, nz, ver = v
    else:
        if 'baked' in l: return l
        p = mv(float(q[1]), float(q[2])); ver = None
        if p is None: return l
        nx, nz = p
    n['PLACES'] = n.get('PLACES', 0) + 1; l = l[:q.start()] + f'x: {fm(nx)}, z: {fm(nz)}' + l[q.end():]
    if ver: l = re.sub(r', ver: "[^"]*"', '', l); l = re.sub(r'(model: "[^"]+")', rf'\1, ver: "{ver}"', l, count=1)
    return l
p = ROOT + 'map_data.js'; s = open(p, encoding='utf8', newline='').read(); out = []; cur = ''
for l in s.split('\n'):
    m = re.match(r'export const (\w+)', l); cur = m[1] if m else cur
    if '[힐스테이트]' not in l and not l.lstrip().startswith('//'):
        if cur == 'PLACES': l = place(l)
        elif cur in ('ROAD_SEGMENTS', 'TREES', 'PARKS', 'CROSSWALKS', 'FENCES', 'TERRAIN_SHAPES', 'FILL_ZONES', 'GROUND_ZONES', 'INTERSECTION_ZONES', 'PONDS', 'WATERS', 'APT_COMPLEXES'):
            l = re.sub(r'((?:polygon|pts|a|b|curve|center|at)?.*)', lambda m: pairs(m[0], cur), l, count=1)
            q = re.search(r'\bx: (-?[\d.]+), z: (-?[\d.]+)', l)
            if q and (r := mv(float(q[1]), float(q[2]))): n[cur + ' x,z'] = n.get(cur + ' x,z', 0) + 1; l = l[:q.start()] + f'x: {fm(r[0])}, z: {fm(r[1])}' + l[q.end():]
    out.append(l)
open(p, 'w', encoding='utf8', newline='').write('\n'.join(out))
p = ROOT + 'town_lanes.js'; s = open(p, encoding='utf8', newline='').read(); open(p, 'w', encoding='utf8', newline='').write('\n'.join(l if re.search('hillstate|eungbong', l) else pairs(l, 'town_lanes') for l in s.split('\n')))
H = {h['model'].split('/')[-1]: h for h in json.load(open(os.environ['HULLS']))}; p = ROOT + 'glb_walks.js'; s = open(p, encoding='utf8', newline='').read(); out = []; cur = None      # 모델 안 걷는 길(모델 좌표)
for l in s.split('\n'):
    m = re.match(r'\s*"(place_[^"]+\.glb)"', l); cur = m[1] if m else cur; h = H.get(cur); v = PL.get(h['id']) if h else None
    if v and v[2] and not (h['rot'] or 0):
        def f(m):
            x, y, z = map(float, m.groups()); a, b = W(h['x'] + h['s'] * x, h['z'] + h['s'] * z); n['glb_walks'] = n.get('glb_walks', 0) + 1; return f'[{round((float(a[0]) - v[0]) / h["s"], 2):g},{y:g},{round((float(b[0]) - v[1]) / h["s"], 2):g}]'
        l = re.sub(r'\[(-?[\d.]+), *(-?[\d.]+), *(-?[\d.]+)\]', f, l)
    out.append(l)
open(p, 'w', encoding='utf8', newline='').write('\n'.join(out)); print(n)

# 도로·장소·정류장·땅 자료를 게임에 넣는다: python3 apply_map.py [버전] [roads]   다시 돌려도 된다([전쟁기념관] 줄을 새로 쓴다)
import sys
VER = sys.argv[1] if len(sys.argv) > 1 else '20270323a'; ONLY = 'roads' in sys.argv
from layout import *
TAG = '// [전쟁기념관]'; ID0 = 4800
r1 = lambda v: f'{round(float(v), 1):g}'
pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
deg = lambda dx, dz: round(degrees(atan2(dx, dz)), 1)
MID = 'models/asset_중앙차로정류장.glb'
def side(road, t, sd, off=None):                          # 길이 비율 t, 진행(a→b) 오른쪽이면 1
    r = RD[road]; d = r.L * t; p, a, b = [np.array(r.line.interpolate(v).coords[0]) for v in (d, d - 1, d + 1)]; u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])) * sd; return p + n * (r.w / 2 + 2.4 if off is None else off), deg(*-n)
_mb = lambda road: RD[road].w / RD[road].lanes * 1.5
STOPS = {1501: (*side('한강대로 북 2', .6, 1, _mb('한강대로 북 2')), MID), 1500: (*side('한강대로 남 2', .5, -1, _mb('한강대로 남 2')), MID), 1499: (*side('한강대로 남 5', .78, 1), None), 1498: (*side('한강대로 남 5', .9, -1), None), 1515: (*side('이태원로 3', .3, -1), None), 1516: (*side('이태원로 2', .42, 1), None), 1573: (*side('한강대로 옆길', .5, 1), None)}
OLD = '''-7080, 2360|-6960.4, 2900.3 -6960.4, 2900.3|-6945, 2970 -6945, 2970|-6930, 3260 -6930, 3260|-7137.5, 3549.7 -7137.5, 3549.7|-7195, 3630 -7195, 3630|-7445, 3960 -7235, 3175|-6930, 3260 -6930, 3260|-6902, 3276 -6902, 3276|-6823.1, 3321.1 -6823.1, 3321.1|-6710.6, 3437.8
-6950, 3280|-6924.5, 3307.2 -6924.5, 3307.2|-6800, 3440 -6800, 3440|-6768.7, 3439.2 -6768.7, 3439.2|-6710.6, 3437.8 -6710.6, 3437.8|-6200, 3425 -6200, 3425|-5500, 3405 -7057.7, 2254.2|-7015.8, 2459.8 -7015.8, 2459.8|-6923.6, 2892.2
-6923.6, 2892.2|-6898.5, 3019.5 -6898.5, 3019.5|-6873.4, 3146.7 -6873.4, 3146.7|-6881.4, 3211.2 -6881.4, 3211.2|-6902, 3276 -6902, 3276|-6924.5, 3307.2 -6924.5, 3307.2|-7010.4, 3426.4 -7010.4, 3426.4|-7137.7, 3549.9 -6923.6, 2892.2|-6960.4, 2900.3'''
OK_ = {tuple(re.findall(r'-?[\d.]+', t)) for t in re.findall(r'-?[\d.]+, -?[\d.]+\|-?[\d.]+, -?[\d.]+', OLD)}
P_ = ROOT + 'map_data.js'; s = open(P_, encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K_[-1].rstrip().endswith((',', '[')) and '//' not in K_[-1]: K_[-1] += ','
    print(name, len(L), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
rd = []; mine = {tuple(r1(v) for p in g[:2] for v in p) for r in ROADS for g in r.segs}
NOX = {'한강대로 북 잇기', '백범로 남쪽 옆길', '고가 밑길', '언덕길', '한강대로 안길'}
for r in ROADS:
    n = len(r.segs)
    for i, (a, b_, k) in enumerate(r.segs):
        f = ''
        for e in 'AB':
            inner = i > 0 if e == 'A' else i < n - 1
            if inner or r.name in NOX or r.w < 7: f += f', crosswalk{e}: false, signal{e}: false'
            elif r.w < 20: f += f', signal{e}: false'
        rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, {"" if k is None else f"curve: {pr(k)}, "}{f"sidewalk: {r.sw:g}, " if r.sw else ""}{r.ex if i == 0 or "elev" not in r.ex else ""}lanes: {r.lanes}{f} }}, {TAG} {r.name}')
hit = [0]
def old(l):
    if TAG in l: return None
    q = re.search(r'a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and q.groups() in mine: return None
    if q and q.groups() in OK_: hit[0] += 1; return None
    return l
edit('ROAD_SEGMENTS', old, rd); print('지운 예전 길', hit[0], '/', len(OK_))
def place(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if TAG in l: return None
    if not q: return l
    i = int(q[1])
    if ID0 <= i < ID0 + 100:
        if 'place_전쟁기념관' in l or 'place_삼각지' in l or i >= ID0 + 30: return None
        raise SystemExit('번호 겹침 ' + l[:90])
    if i in STOPS:
        (x, z), rot, mdl = STOPS[i]; l = re.sub(r'\bx: [-\d.]+', f'x: {r1(x)}', l, count=1); l = re.sub(r'\bz: [-\d.]+', f'z: {r1(z)}', l, count=1); l = re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {rot}', l, count=1)
        if mdl: l = re.sub(r'model: "[^"]+"', f'model: "{mdl}"', l)
    return l
add = []
if not ONLY: exec(open(os.path.join(HERE, 'apply_site.py'), encoding='utf8').read())
edit('PLACES', place, add)
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); no = unary_union([g.buffer(1) for g in SITE] + [RB]); T2 = [t for t in T if not no.contains(Point(t[:2]))]; print('나무', len(T), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T) != len(T2) else m.group(1)) + s[m.end(1):]
open(P_, 'w', encoding='utf8', newline='').write(s)

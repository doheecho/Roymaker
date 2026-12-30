# 행당1동 블록 땅 높이 자료(haengdang_ground_data.js)와 도로·장소·공원·차 길을 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = ALLP.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(ALLP, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(ALLP.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m])
OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; IN_ = ALLP.buffer(-3.2); BM = shapely.contains_xy(IN_, px_, pz_) | (BF & (OT > FL - .6))
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=[[round(X(x), 2), round(Z(y), 2)] for x, y in list(SITE.exterior.coords)[:-1]])
VER = sys.argv[1] if len(sys.argv) > 1 else '20270202a'
s = '// 행당1동 블록(KT 행당지사·성동구립도서관·소월아트홀·어린이꿈공원·나래타워) 땅 높이 (tools/make_haengdang/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\nexport const HAENGDANG_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'haengdang_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'HAENGDANG_GROUND' not in h: h = h.replace('import { SAMBU_GROUND }', f'import {{ HAENGDANG_GROUND }} from "./haengdang_ground_data.js?v={VER}"; // 행당1동(KT 행당지사~나래타워)\nimport {{ SAMBU_GROUND }}', 1); i = h.index(']];', h.index('const INNER_DATA')); h = h[:i] + '], ["행당1동", HAENGDANG_GROUND' + h[i:]
h = re.sub(r'(haengdang_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [행당1동]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
# 도로: 고산자로는 자리·폭 그대로 보도만 15 → 9(실제 보도 폭), 고산자로10길은 새 곡선(폭 13·보도 5)
cv = lambda k: f', curve: {pr(k)}' if k else ''
rd = [f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}{cv(k)}, sidewalk: {r.sw:g}{f", lanes: {r.lanes}" if r.lanes else ""}{"" if i == 0 and r is R10 or r is GS else ", crosswalkA: false, signalA: false"}{"" if i == len(r.segs) - 1 or r is GS else ", crosswalkB: false, signalB: false"} }}, {tag} {r.name}' for r in (GS, R10) for i, (a, b_, k) in enumerate(r.segs)]
OLD = [((1338.7, -825.5), (1349.6, -695.9)), ((1338.7, -825.5), (1349.1, -876.2)), ((1349.1, -876.2), (1413.7, -1006.5)), ((1349.6, -695.9), (1475.6, -736.4)), ((1475.6, -736.4), (1582.5, -726.5)), ((1582.5, -726.5), (1640.1, -735.8)), ((1640.1, -735.8), (1773, -815.5))]; NEW = [(tuple(a), tuple(b_)) for r in (GS, R10) for a, b_, _ in r.segs]; KS = {frozenset(k) for k in OLD + NEW}; hit = 0
def rf(l):
    global hit; q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if tag in l: return None
    if q: v = tuple(float(t) for t in q.groups()); x = frozenset((v[:2], v[2:])) in KS; hit += x; return None if x else l
    return l
edit('ROAD_SEGMENTS', rf, rd); print('지운 옛 도로', hit)
CEN = json.load(open(os.path.join(HERE, 'centers.json')))
def pl(i, name, g, c, ty, ex=''): return f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(-lowat(round(c[0], 1), round(c[1], 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
O_ = (OX, OZ); add = [pl(3200, 'KT 행당지사', 'place_KT행당지사', CEN['kt'], '상가'), pl(3201, '성동구립도서관', 'place_성동구립도서관', CEN['lib'], '도서관'), pl(3202, '소월아트홀·성동문화원', 'place_소월아트홀', CEN['hall'], '기타'), pl(3203, '나래타워(스타벅스)', 'place_나래타워', CEN['narae'], '상가'), pl(3204, '스시도쿠 카미동', 'place_스시도쿠카미동', CEN['kami'], '식당'),
    pl(3205, '행당1동 상가·골목', 'place_행당1동상가', O_, '상가', 'noLabel: true, '), pl(3206, '행당1동 블록', 'place_행당1동블록', O_, '기타', 'noLabel: true, '), pl(3207, '행당1동 간판', 'place_행당1동간판', O_, '기타', 'noLabel: true, ')]
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l: return None
    if q and 3200 <= int(q[1]) <= 3207:
        if not any(f'name: "{q[2]}"' in a for a in add): raise SystemExit('번호 겹침: ' + l[:120])
        return None
    return l
edit('PLACES', pf, add); ring_ = lambda g, t=.6: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
edit('FILL_ZONES', lambda l: None if tag in l or '"행당1동 블록"' in l else l, [f'  {{ name: "행당1동 블록", style: "empty", pts: {ring_(SITE, .8)} }}, {tag}'])
big = lambda g: max(geoms(g.buffer(-.8).buffer(.8)), key=lambda q: q.area); pk = big(unary_union([PARK, PLZ, PLAY, SAND, FUT, EPL, PATH]).buffer(.5).intersection(SITE).difference(unary_union([MAJOR.buffer(1.5), WLOT, HLOT])))
edit('PARKS', lambda l: None if tag in l or 'id: 3208,' in l else l, [f'  {{ id: 3208, name: "어린이꿈공원", noPaint: true, pts: {ring_(pk)} }}, {tag}'])
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([ALLP.buffer(1), GS.buf(), R10.buf()]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# 단지 안 차 길: 양 끝은 큰길 가운데 선에 닿게
def lane(k, a=None, b_=None): L = [tuple(p) for p in AL[k][0].simplify(.5).coords]; near = lambda r, p: (lambda q: (q.x, q.y))(r.line.interpolate(r.line.project(Point(p)))); return ([near(a, L[0])] if a else []) + L + ([near(b_, L[-1])] if b_ else [])
ln = [lane('12길', GSX, WR), lane('도서관길', GS, R10), lane('왕십리로 안길', WR), lane('예술회관 주차장', WR), lane('수도사업소 길', R10)]
ln = [[p for i, p in enumerate(q) if i == 0 or dist(p, q[i - 1]) > 1.5] for q in ln]
t = open(ROOT + 'town_lanes.js', encoding='utf8').read(); t = '\n'.join(l for l in t.split('\n') if 'town: "haengdang"' not in l); k = t.rindex('];'); t = t[:k] + ''.join('  { town: "haengdang", pts: [' + ', '.join(pr(p) for p in q) + '] },\n' for q in ln) + t[k:]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8').write(t)
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'((?:neighborhood3d\.js)\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|town_lanes|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

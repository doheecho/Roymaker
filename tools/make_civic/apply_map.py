# 성동구청·경찰서 블록 땅 자료(civic_ground_data.js)와 도로·장소·빈 구역을 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다: python3 apply_map.py [버전]
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = ALLP.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(ALLP, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(ALLP.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; IN_ = ALLP.buffer(-3.2); BM = shapely.contains_xy(IN_, px_, pz_) | (BF & (OT > FL - .6))
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
def ground_at(x, z): return lowat(x, z) if shapely.contains_xy(IN_, x, z) else float(outer(x, z)[0])
rg = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in SITES]
o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=rg[0], rings=rg[1:])
s = '// 성동구청·교육지원청·구의회·청소년센터·성동경찰서 땅 높이 (tools/make_civic/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\nexport const CIVIC_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'civic_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
VER = sys.argv[1] if len(sys.argv) > 1 else '20270202a'; h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'CIVIC_GROUND' not in h: h = h.replace('import { GEUMBUK_GROUND as B }', f'import {{ CIVIC_GROUND }} from "./civic_ground_data.js?v={VER}"; // 성동구청·성동경찰서 블록\nimport {{ GEUMBUK_GROUND as B }}', 1); i = h.index(']];', h.index('const INNER_DATA')); h = h[:i] + '], ["성동구청", CIVIC_GROUND' + h[i:]; open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [성동구청]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
def split_at(p, tol=9):                                  # 이미 있는 길 가운데에 닿는 끝: 그 길을 나누고 만나는 점을 돌려준다
    global s; i = s.index('export const ROAD_SEGMENTS = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); best = None
    for n, l in enumerate(L):
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if not q or tag in l or 'elevA' in l or 'kind: "walk"' in l: continue
        v = [float(t) for t in q.groups()]; c = re.search(r', curve: \[([-\d.]+), ([-\d.]+)\]', l); c = c and tuple(float(t) for t in c.groups()); a_, b_ = np.array(v[:2]), np.array(v[2:])
        if not min(a_[0], b_[0]) - 60 < p[0] < max(a_[0], b_[0]) + 60 or not min(a_[1], b_[1]) - 60 < p[1] < max(a_[1], b_[1]) + 60: continue
        C_ = np.array(c) if c else (a_ + b_) / 2; t = np.linspace(0, 1, 201)[:, None]; B_ = (1 - t) ** 2 * a_ + 2 * t * (1 - t) * C_ + t * t * b_; d = np.hypot(*(B_ - p).T); k = int(d.argmin())
        if best is None or d[k] < best[0]: best = (d[k], n, float(t[k, 0]), a_, b_, C_, bool(c), B_[k])
    if best is None or best[0] > tol: print('닿는 길 없음', p, best and best[0]); return R1(p)
    _, n, t, a_, b_, C_, cu, m = best
    if min(dist(m, a_), dist(m, b_)) < 6: return tuple(float(v) for v in (a_ if dist(m, a_) < dist(m, b_) else b_))
    m = R1(m); tail = re.sub(r', curve: \[[^\]]*\]', '', L[n][L[n].index('], b: [') + 6:]); tail = tail[tail.index(']') + 1:]; cu_ = lambda c: f', curve: {pr(c)}' if cu else ''; dl = lambda x, k: re.sub(rf', (?:crosswalk|signal){k}: \w+', '', x)
    L[n:n + 1] = [f'  {{ a: {pr(a_)}, b: {pr(m)}{cu_(a_ + (C_ - a_) * t)}{dl(tail, "B")}', f'  {{ a: {pr(m)}, b: {pr(b_)}{cu_(C_ + (b_ - C_) * t)}{dl(tail, "A")}']; s = s[:i] + nl.join(L) + s[e:]; print('길 나눔', m); return m
for r, w in ((NEAR[0], 1), (NEAR[1], 0)):
    g = list(r.segs[-w]); g[w] = split_at(np.array(g[w])); r.segs[-w] = tuple(g)
cv = lambda k: f', curve: {pr(k)}' if k else ''; mj = {R1(GT), R1(NE0), R1(RGN), R1(SQN)}; rd = []; cw = {R1(GT), R1(NE0), R1(RGN), JE}
for r in ROADS + NEAR:
    for a, b_, k in r.segs: f = ''.join('' if R1(p) in cw else f', crosswalk{e}: false' for e, p in zip('AB', (a, b_))) + ''.join(f', signal{e}: false' for e in 'AB'); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}{cv(k)}, sidewalk: {r.sw:g}, {r.ex}lanes: {r.lanes}{f} }}, {tag} {r.name}')
rd += [f'  {{ a: {pr(a)}, b: {pr(b)}, width: 25, sidewalk: 15, lanes: 6 }}, {tag} 고산자로' for a, b in ((GM, GT), (GT, GU))]
NEW = {tuple(tuple(float(v) for v in re.search(k + r': \[([-\d.]+), ([-\d.]+)\]', l).groups()) for k in 'ab') for l in rd} | {(GM, GU)}
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if tag in l: return None
    if q: k = tuple(float(v) for v in q.groups()); k = (k[:2], k[2:]); return None if k in NEW or k[::-1] in NEW else l
    return l
edit('ROAD_SEGMENTS', rf, rd)
edit('TERRAIN_SHAPES', lambda l: None if tag in l or 'name: "왕십리광장로 이음길' in l else l, ['  { name: "%s", walls: false, pts: [%s] }, %s' % (n, ', '.join(f'[{r1(p[0])}, {r1(p[1])}, {p[2]:g}]' for p in P), tag) for n, P in SHAPES])
def pl(i, name, g): return f'  {{ id: {i}, name: "{name}", floors: 1, type: "기타", x: {OX:g}, z: {OZ:g}, y: {round(0 - ground_at(OX, OZ), 2):g}, noLabel: true, model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
def nm(i, name, fl, k): c = FP[k].centroid; return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "기타", x: {r1(c.x)}, z: {r1(c.y)} }}, {tag} 이름표만(모델은 3030)'
add = [nm(382, '서울성동경찰서', 5, 'police'), nm(2801, '성동구청', 14, 'tower'), pl(3030, '성동구청 블록', 'place_성동구청블록'), pl(3031, '성동구청 블록 간판', 'place_성동구청블록간판'), nm(3032, '성동광진교육지원청', 5, 'edu'), nm(3033, '성동구의회', 4, 'council'), nm(3034, '시립성동청소년센터', 4, 'youth')]; ids = {re.search(r'id: (\d+)', l)[1] for l in add}
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l: return None
    if q and q[1] in ids:
        if int(q[1]) >= 3000 and '성동' not in q[2]: raise SystemExit('번호 겹침: ' + l[:120])
        return None
    if q and q[1] == '383': l = re.sub(r'x: [-\d.]+, z: [-\d.]+', 'x: 1632.8, z: -1179.9', l)      # 왕십리역 3번 출구: 스카이뷰 자리
    return l
edit('PLACES', pf, add); ring = lambda g, t=.6: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
RDS = unary_union([r.buf(3) for r in ROADS + NEAR]); fz = [('성동구청 블록', SITE_A), ('성동경찰서 블록', SITE_B)]
edit('FILL_ZONES', lambda l: None if tag in l or re.search('"(?:' + '|'.join(n for n, _ in fz) + ')"', l) else l, [f'  {{ name: "{n}", style: "empty", pts: {ring(g, .8)} }}, {tag}' for n, g in fz])
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = ALLP.buffer(1).union(RDS); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
F_ = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js', 'hanjin_ground.js')}; F_['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F_['index.html']); F_['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F_['neighborhood3d.js']); F_['hanjin_ground.js'] = re.sub(r'(civic_ground_data\.js\?v=)\w+', r'\g<1>' + VER, F_['hanjin_ground.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F_.items()]

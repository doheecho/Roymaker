# 땅 높이 자료(ddp_ground_data.js)와 도로·장소·정류장·나무를 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270209a'; tag = '// [DDP]'
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안 ── I = GLB 바닥 바로 밑으로 내린 땅, J = 걷는 바닥
AREA = [SITE] + ([ISL] if ISL is not None else []); ALL = unary_union(AREA); bx = ALL.bounds; Q = 1.; T0, S0 = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2; C2, R2 = int(ceil(X(bx[2])) + 2 - T0) + 1, int(ceil(Z(bx[3])) + 2 - S0) + 1
px, pz = np.meshgrid((T0 + Q * np.arange(C2)) * S + OX, (S0 + Q * np.arange(R2)) * S + OZ); sh = px.shape; BF = shapely.contains_xy(ALL, px, pz); FL = gha(px.ravel(), pz.ravel()).reshape(sh); OT = OUT(px.ravel(), pz.ravel()).reshape(sh)
BM = shapely.contains_xy(ALL.buffer(-3.2), px, pz) | (BF & (OT > FL - .6)); rim = BF & ~shapely.contains_xy(ALL.buffer(-1.1), px, pz); BM &= ~(rim & (OT - .45 < FL - .1))
LOWX = FL.copy(); b_ = shapely.contains_xy(BRID.intersection(box(-2186, -2100, -2100, -2000)).buffer(1), px, pz); LOWX[b_] = SK; FL = np.where(b_, SK, FL)      # 다리 밑은 아래 마당까지 비운다
_w = np.where(BF, LOWX, 99); LO = np.where(shapely.contains_xy(ALL.buffer(-9), px, pz), minimum_filter(_w, 15), minimum_filter(_w, 5)) - .6;      # 낮은 마당 옆은 넓게 낮춰 흙이 담을 뚫고 나오지 않게
LO = np.where(LO > 50, FL - .6, LO)
# ── 둘레 길 ──
C_ = 2.; b = unary_union([r.buf(FALL + 10) for r in ROADS]).bounds; ox, oz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - ox) / C_) + 3, int((b[3] - oz) / C_) + 3; gx_, gz_ = np.meshgrid(ox + C_ * np.arange(nc), oz + C_ * np.arange(nr)); O, WT = [a.reshape(nr, nc) for a in road_ow(gx_.ravel(), gz_.ravel())]
def ground_at(x, z):
    j, i = int(round(((z - OZ) / S - S0) / Q)), int(round(((x - OX) / S - T0) / Q)); return float(LO[j, i]) if 0 <= j < R2 and 0 <= i < C2 and BM[j, i] else float(outer(x, z)[0])
rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in AREA]
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], o=[ox, oz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(WT), edge=rings[0], rings=rings[1:])
t = '// DDP 블록(본관·어울림광장·동대문역사문화공원·DDP패션몰·119안전센터) 땅 높이 (tools/make_ddp/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길(장충단로·을지로·을지로45길·마장로) 높이 O와 비중 W\nexport const DDP_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'ddp_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'DDP_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { PRUGIO_GROUND as PU }', f'import {{ DDP_GROUND as DP }} from "./ddp_ground_data.js?v={VER}"; // DDP 블록(부지 안쪽 + 장충단로·을지로·을지로45길·마장로 둘레)\n'); ins('const INNER_DATA = [', '["DDP", DP], ', True)
    ins('// 신당푸르지오: 청구로', '''// DDP: 둘레 길 높이. 수치표고에 남은 옛 공사 구덩이(을지로 쪽 약 4m)를 메운다
const [dpx, dpz, dpc, dpcols, dprows] = DP.o;
let DPO = null, DPW = null;
try { if (INNER.some((t) => t.name === "DDP")) [DPO, DPW] = await Promise.all([grid(DP.O, dpcols), grid(DP.W, dpcols)]); } catch (e) { console.warn("[DDP] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); DPO = null; }
const DP_BOX = DPO ? [dpx, dpz, dpx + (dpcols - 1) * dpc, dpz + (dprows - 1) * dpc] : null; // raw
const dpIn = (x, z) => DP_BOX && x > DP_BOX[0] && x < DP_BOX[2] && z > DP_BOX[1] && z < DP_BOX[3];
const dpW = (x, z) => (dpIn(x, z) && !innerAt(x, z) ? bil(DPW, dpcols, dprows, (x - dpx) / dpc, (z - dpz) / dpc) : 0);
const dpO = (x, z) => bil(DPO, dpcols, dprows, (x - dpx) / dpc, (z - dpz) / dpc);
const dpY = (x, z, y, w) => y + (dpO(x, z) - y) * w;
const dpRegion = (x, z) => (dpW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -26000 - Math.round((dpO(x, z) + 60) / 0.6));

''')
    ins('?? puRegion(x, z)', ' ?? dpRegion(x, z)', True); ins('MH_BOX, PU_BOX', ', DP_BOX', True); ins('mhW(x, z), puW(x, z)', ', dpW(x, z)', True)
    ins('  const pu = puW(x, z);\n  if (pu > 0) return puY(x, z, outerBaseY', '  const dp = dpW(x, z);\n  if (dp > 0) return dpY(x, z, outerBaseY(x, z, base), dp);\n'); ins('  const pu = puW(x, z);\n  if (pu > 0) return puY(x, z, groundBaseY', '  const dp = dpW(x, z);\n  if (dp > 0) return dpY(x, z, groundBaseY(x, z, base), dp) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n')
h = re.sub(r'(ddp_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
SEG, rd = [], []
CWX = {R1(MS), R1(JS)}                                  # 갈라지는 자리: 횡단보도·신호등 없음
for r in ROADS:
    for a, b_, k in r.segs: SEG.append((a, b_)); f = ''.join(f', crosswalk{e}: false, signal{e}: false' for e, p in zip('AB', (a, b_)) if R1(p) in CWX); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {r.sw:g}, {r.ex}lanes: {min(r.lanes, 8)}{f} }}, {tag} {r.name}')
q0, q1, q2, q3 = (-2026.2, -1893.7), (-1932.6, -1858.2), (-1637.4, -1798.4), (-2347.6, -1668.1); m = [(-1961.1, -2446.7), (-1944.4, -2448.6), (-1948.2, -2441.2), (-1899.9, -2430.4), (-1846.4, -2391.1)]; w = [(-1853, -2403.9), (-1709.4, -2309.5), (-1648.5, -2305.5)]; j4 = (-2026.4, -2421.5)
OLD = [(J0, q0), (q0, q1), (q1, q2), (J0, q3), (J0, (-2177.8, -2147.6)), ((-2177.8, -2147.6), (-2098.7, -2290.7)), ((-2098.7, -2290.7), j4), (j4, JN), ((-2516.4, -2043.4), J0), (JN, m[0]), *zip(m, m[1:]), *zip(w, w[1:]), (JE, w[2])]
fr = lambda a, b: frozenset((R1(a), R1(b))); KS = {fr(*q) for q in OLD + SEG}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and fr((float(q[1]), float(q[2])), (float(q[3]), float(q[4]))) in KS: hit.append(l); return None
    return None if tag in l and 'a: [' in l else l
edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit), '/', len(OLD))
yy = round(0 - ground_at(OX, OZ), 2); base = f'x: {OX:g}, z: {OZ:g}, y: {yy:g}, '; end = f'rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
lab = lambda i, n, g, ty='기타', fl=1: f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(g.x)}, z: {r1(g.y)} }}, {tag} 이름표만(모델은 523·3600)'
add_ = [f'  {{ id: 523, name: "DDP", floors: 4, type: "상가", {base}model: "models/place_DDP.glb", {end}', f'  {{ id: 3600, name: "DDP 단지", floors: 1, type: "기타", {base}noLabel: true, model: "models/place_DDP단지.glb", {end}',
        lab(3601, 'DDP패션몰', MALL.centroid, '상가', 5), lab(3602, '동대문운동장기념관', MEM.centroid), lab(3603, '이간수문전시장', YG.centroid), lab(3604, '을지로119안전센터', FIRE.centroid, '기타', 2), lab(3605, '동대문역사문화공원', G_B.centroid)]
IDS = {523, *range(3600, 3606)}
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l and 'id: ' in l: return None
    if q and int(q[1]) in IDS:
        if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
        return None
    if 'type: "버스정류장"' not in l: return l
    c = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); p = Point(float(c[1]), float(c[2])); r = min(ROADS, key=lambda r: r.line.distance(p) - r.w / 2)
    if r.line.distance(p) > r.w / 2 + r.sw + 12 or not 1 < r.line.project(p) < r.L - 1: return l
    d = float(np.clip(r.line.project(p), 26, r.L - 26)); a, e = [np.array(r.line.interpolate(d + v).coords[0]) for v in (-.5, .5)]; g = (a + e) / 2; n = np.array((e[1] - a[1], a[0] - e[0])); n /= np.hypot(*n); n = n if (np.array((p.x, p.y)) - g) @ n > 0 else -n; u = g + n * (r.w / 2 + min(4.6, r.sw * .6)); an = degrees(atan2(-n[0], -n[1])); old = float(re.search(r'rotationDeg: ([-\d.]+)', l)[1])
    print('정류장', re.search(r'stopId: "(\w+)"', l)[1], r.name, (p.x, p.y, old), '→', R1(u), round(an, 1)); l = l.replace(c[0], f'x: {r1(u[0])}, z: {r1(u[1])}', 1); return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {r1(an)}', l)
edit('PLACES', pf, add_); ring = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
edit('FILL_ZONES', lambda l: None if tag in l or '"DDP 블록' in l else l, [f'  {{ name: "DDP 블록", style: "empty", pts: {ring(g)} }}, {tag}' for g in AREA])
pk = big(PG((1926, 2275), (1905, 2240), (1880, 2205), (1845, 2212), (1815, 2225), (1795, 2190), (1790, 2160), (1786, 2060), (1815, 2060), (1845, 2090), (1925, 2085)).buffer(0)); edit('PARKS', lambda l: None if tag in l or 'id: 3615,' in l else l, [f'  {{ id: 3615, name: "동대문역사문화공원", noPaint: true, pts: {ring(pk)} }}, {tag}'])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([ALL.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m_.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m_[1]) + s[m_.end(1):]
i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); CW = [(R_J, N((2056, 2372))[0], 'DDP 북쪽 큰 횡단보도(밀리오레 앞)'), (R_45, N((1640, 2098))[0], '119안전센터 앞'), (R_45, N((1622, 2166))[0], 'DDP패션몰 동쪽')]
cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {tag} {n}' for r, p, n in CW for q in [r.line.interpolate(r.line.project(Point(p)))]]; ck = [re.match(r'\s*\{ x: [-\d.]+, z: [-\d.]+', l)[0].strip() for l in cw]; K = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l and not any(c in l for c in ck)]; s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K + cw) + nl + s[e:]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]

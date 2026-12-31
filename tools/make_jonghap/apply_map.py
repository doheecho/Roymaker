# 땅 높이 자료(jonghap_ground_data.js)와 도로·장소·정류장·나무를 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270212a'; tag = '// [종합시장]'
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안 ── I = GLB 바닥 바로 밑으로 내린 땅, J = 걷는 바닥
AREA = AREAS; ALL = unary_union(AREA); bx = ALL.bounds; Q = 1.; T0, S0 = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2; C2, R2 = int(ceil(X(bx[2])) + 2 - T0) + 1, int(ceil(Z(bx[3])) + 2 - S0) + 1
px, pz = np.meshgrid((T0 + Q * np.arange(C2)) * S + OX, (S0 + Q * np.arange(R2)) * S + OZ); sh = px.shape; BF = shapely.contains_xy(ALL, px, pz); FL = gha(px.ravel(), pz.ravel()).reshape(sh); OT = OUT(px.ravel(), pz.ravel()).reshape(sh)
BM = shapely.contains_xy(ALL.buffer(-3.2), px, pz) | (BF & (OT > FL - .6)); rim = BF & ~shapely.contains_xy(ALL.buffer(-1.1), px, pz); BM &= ~(rim & (OT - .45 < FL - .1))
LOWX = FL.copy(); _w = np.where(BF, LOWX, 99); LO = np.where(shapely.contains_xy(ALL.buffer(-9), px, pz), minimum_filter(_w, 15), minimum_filter(_w, 5)) - .6;      # 낮은 마당 옆은 넓게 낮춰 흙이 담을 뚫고 나오지 않게
LO = np.where(LO > 50, FL - .6, LO)
# ── 둘레 길 ──
C_ = 2.; b = unary_union([r.buf(FALL.get(r.name, 14) + 10).intersection(box(-2430, -3230, -1560, -2640)) for r in HR]).bounds; ox, oz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - ox) / C_) + 3, int((b[3] - oz) / C_) + 3; gx_, gz_ = np.meshgrid(ox + C_ * np.arange(nc), oz + C_ * np.arange(nr)); O, WT = [a.reshape(nr, nc) for a in road_ow(gx_.ravel(), gz_.ravel())]
def ground_at(x, z):
    j, i = int(round(((z - OZ) / S - S0) / Q)), int(round(((x - OX) / S - T0) / Q)); return float(LO[j, i]) if 0 <= j < R2 and 0 <= i < C2 and BM[j, i] else float(outer(x, z)[0])
rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in AREA]
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], o=[ox, oz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(WT), edge=rings[0], rings=rings[1:])
t = '// 동대문종합시장·흥인지문 블록 땅 높이 (tools/make_jonghap/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길(종로·율곡로·종로46길) 높이 O와 비중 W\nexport const JONGHAP_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'jonghap_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'JONGHAP_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { DDP_GROUND as DP }', f'import {{ JONGHAP_GROUND as JH }} from "./jonghap_ground_data.js?v={VER}"; // 동대문종합시장·흥인지문 블록(부지 두 곳 + 종로·율곡로·종로46길 둘레)\n'); ins('const INNER_DATA = [', '["종합시장", JH], ', True)
    ins('// DDP: 둘레 길 높이.', '''// 종합시장: 둘레 길 높이. 수치표고(90m)의 낙산 자락이 종로까지 번져 흥인지문 교차로가 7m 솟아 있던 것을 편다
const [jhx, jhz, jhc, jhcols, jhrows] = JH.o;
let JHO = null, JHW = null;
try { if (INNER.some((t) => t.name === "종합시장")) [JHO, JHW] = await Promise.all([grid(JH.O, jhcols), grid(JH.W, jhcols)]); } catch (e) { console.warn("[종합시장] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); JHO = null; }
const JH_BOX = JHO ? [jhx, jhz, jhx + (jhcols - 1) * jhc, jhz + (jhrows - 1) * jhc] : null; // raw
const jhIn = (x, z) => JH_BOX && x > JH_BOX[0] && x < JH_BOX[2] && z > JH_BOX[1] && z < JH_BOX[3];
const jhW = (x, z) => (jhIn(x, z) && !innerAt(x, z) ? bil(JHW, jhcols, jhrows, (x - jhx) / jhc, (z - jhz) / jhc) : 0);
const jhO = (x, z) => bil(JHO, jhcols, jhrows, (x - jhx) / jhc, (z - jhz) / jhc);
const jhY = (x, z, y, w) => y + (jhO(x, z) - y) * w;
const jhRegion = (x, z) => (jhW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -27000 - Math.round((jhO(x, z) + 60) / 0.6));

''')
    ins('?? dpRegion(x, z)', ' ?? jhRegion(x, z)', True); ins('PU_BOX, DP_BOX', ', JH_BOX', True); ins('puW(x, z), dpW(x, z)', ', jhW(x, z)', True)
    _k = lambda f: re.search(r'  const dp = dpWo?\(x, z\);\n  if \(dp > 0\) return dpY\(x, z, ' + f, h)[0]; ins(_k('outerBaseY'), '  const jh = jhW(x, z);\n  if (jh > 0) return jhY(x, z, outerBaseY(x, z, base), jh);\n'); ins(_k('groundBaseY'), '  const jh = jhW(x, z);\n  if (jh > 0) return jhY(x, z, groundBaseY(x, z, base), jh) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n')
h = re.sub(r'(jonghap_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
SEG, rd = [], []
NOS = {R1(C46), P44, R1((-1916.5, -2859.5))}                # 골목이 만나는 자리: 신호등 없음
for r in ROADS:
    if not r.out: continue
    for a, b_, k in r.segs: SEG.append((a, b_)); f = ''.join(f', crosswalk{e}: false, signal{e}: false' for e, p in zip('AB', (a, b_)) if R1(p) in NOS); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {r.sw:g}, {r.ex}lanes: {min(r.lanes, 8)}{f} }}, {tag} {r.name}')
for a, b_, k in R_CN.segs[3:5]: SEG.append((a, b_)); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: 12, curve: {pr(k)}, sidewalk: 5.6, oneway: -1, lanes: 2, bikeLane: "R"' + ''.join(f', signal{e}: false' for e, p in zip('AB', (a, b_)) if R1(p) == R1(C46)) + f' }}, {tag} 청계천로(종로46길 앞에서 나눔)')
W0, N41 = (-2406.7, -2868.9), (-2402.8, -2979.6); SEG.append((JW1, N41)); rd.append(f'  {{ a: {pr(JW1)}, b: {pr(N41)}, width: 19, sidewalk: 5, lanes: 4 }}, {tag} 종로41길')
d1, d2, d3, d4, d5 = (-1811.4, -2661.6), (-1955.4, -2668), (-1972.6, -2668.8), (-1954.2, -2693.9), (-1971.6, -2692.1); Y1, Y2 = (-2032, -2780), (-2011.9, -2670.5)
OLD = [(JW0, W0), (W0, JW2), (J, JW2), (J, JE1), (JE1, JE2), (JE2, JE3), (J, Y1), (Y1, Y2), (Y2, CG), (J, (-2608.3, -3622.4)), (W0, CGW), (W0, N41), ((-2398.4, -2921.9), N41), (CG, (-1888.4, -2659.3)),
       (d1, d2), (d2, d3), (d3, Y2), (d4, d5), (d4, d2), (d5, d3), ((-2547.6, -2575.4), (-2413.1, -2602.7)), ((-2413.1, -2602.7), (-2211.9, -2590.9)), ((-2009.5, -2606.6), (-1845.5, -2596.3))]      # 뒤 9줄은 자동 도로망이 청계천 위·청계천로에 겹쳐 놓은 길
fr = lambda a, b: frozenset((R1(a), R1(b))); KS = {fr(*q) for q in OLD + SEG}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and fr((float(q[1]), float(q[2])), (float(q[3]), float(q[4]))) in KS: hit.append(l); return None
    return None if tag in l and 'a: [' in l else l
edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit), '/', len(OLD))
yy = round(0 - ground_at(OX, OZ), 2); base = f'x: {OX:g}, z: {OZ:g}, y: {yy:g}, '; end = f'rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
lab = lambda i, n, p, ty='상가', fl=9: f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(p[0])}, z: {r1(p[1])} }}, {tag} 이름표만(모델은 545·3720)'
own = lambda q, n, f, ty, fl: f'  {{ id: {q["id"]}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(q["x"])}, z: {r1(q["z"])}, y: {q["y"] - ground_at(q["x"], q["z"]):.2f}, model: "models/{f}", rotationDeg: {q["rot"]:g}, scaleRatio: {q["s"]:g} }}, {tag}'
add_ = [own(MK, '동대문종합시장', 'place_동대문종합시장.glb', '상가', 9), own(GT, '흥인지문(동대문)', 'place_흥인지문.glb', '기타', 2), f'  {{ id: 3720, name: "종합시장 블록", floors: 1, type: "기타", {base}noLabel: true, model: "models/place_동대문종합시장블록.glb", {end}',
        lab(3721, 'JW 메리어트 동대문', loc(MK, (92, 5))), lab(3722, '동대문관광호텔', B['hotel'][0].centroid.coords[0]), lab(3723, '다이소 동대문', B['daiso'][0].centroid.coords[0], '상가', 8),
        f'  {{ id: 575, name: "동대문역", floors: 1, type: "지하철역", x: {EX8[0][0]:g}, z: {EX8[0][1]:g}, model: "models/place_왕십리역3.glb", rotationDeg: 108, station: "동대문", line: "4호선" }}, {tag} 8번 출구']
IDS = {545, 526, 575, *range(3720, 3724)}
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l and 'id: ' in l: return None
    if q and int(q[1]) in IDS:
        if q[2] not in ('남평화상가', '') and not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
        return None
    if 'type: "버스정류장"' not in l: return l
    c = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); p = Point(float(c[1]), float(c[2])); r = min((r for r in ROADS if r.out and r.w > 12), key=lambda r: r.line.distance(p) - r.w / 2)
    if r.line.distance(p) > r.w / 2 + r.sw + 12 or not 1 < r.line.project(p) < r.L - 1: return l
    d = float(np.clip(r.line.project(p), 26, r.L - 26)); a, e = [np.array(r.line.interpolate(d + v).coords[0]) for v in (-.5, .5)]; g = (a + e) / 2; n = np.array((e[1] - a[1], a[0] - e[0])); n /= np.hypot(*n); n = n if (np.array((p.x, p.y)) - g) @ n > 0 else -n; u = g + n * (r.w / 2 + min(4.6, r.sw * .6)); an = degrees(atan2(-n[0], -n[1])); old = float(re.search(r'rotationDeg: ([-\d.]+)', l)[1])
    print('정류장', re.search(r'stopId: "(\w+)"', l)[1], r.name, (p.x, p.y, old), '→', R1(u), round(an, 1)); l = l.replace(c[0], f'x: {r1(u[0])}, z: {r1(u[1])}', 1); return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {r1(an)}', l)
edit('PLACES', pf, add_); ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
edit('FILL_ZONES', lambda l: None if tag in l or '"종합시장 블록' in l else l, [f'  {{ name: "종합시장 블록", style: "empty", pts: {ring_(g)} }}, {tag}' for g in AREA])

m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([ALL.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m_.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m_[1]) + s[m_.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]

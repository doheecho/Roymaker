# 땅 높이 자료(theater_ground_data.js)와 도로·장소·정류장·차 길을 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270310a'; tag = '// [국립극장]'
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안 ── I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥
bx = SITE.bounds; Q = 1.; T0, S0 = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2; C2, R2 = int(ceil(X(bx[2])) + 2 - T0) + 1, int(ceil(Z(bx[3])) + 2 - S0) + 1
px, pz = np.meshgrid((T0 + Q * np.arange(C2)) * S + OX, (S0 + Q * np.arange(R2)) * S + OZ); sh = px.shape; BF = shapely.contains_xy(SITE, px, pz); FL = gha(px.ravel(), pz.ravel()).reshape(sh); OT = OUT(px.ravel(), pz.ravel()).reshape(sh)
BM = shapely.contains_xy(SITE.buffer(-3.2), px, pz) | (BF & (OT > FL - .6)); rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px, pz); BM &= ~(rim & (OT - .45 < FL - .1))
_w = np.where(BF, FL, 99); LO = np.where(shapely.contains_xy(SITE.buffer(-9), px, pz), minimum_filter(_w, 9), minimum_filter(_w, 5)) - .6; LO = np.where(LO > 90, FL - .6, LO)
# ── 둘레 길 ──
C_ = 2.; b = unary_union([r.buf(FALL + 10) for r in ROADS]).bounds; ox, oz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - ox) / C_) + 3, int((b[3] - oz) / C_) + 3; gx_, gz_ = np.meshgrid(ox + C_ * np.arange(nc), oz + C_ * np.arange(nr)); O, WT = [a.reshape(nr, nc) for a in road_ow(gx_.ravel(), gz_.ravel())]
def ground_at(x, z): j, i = int(round(((z - OZ) / S - S0) / Q)), int(round(((x - OX) / S - T0) / Q)); return float(LO[j, i]) if 0 <= j < R2 and 0 <= i < C2 and BM[j, i] else float(outer(x, z)[0])
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], o=[ox, oz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(WT), edge=[[round(X(x), 2), round(Z(y), 2)] for x, y in list(SITE.exterior.coords)[:-1]])
t = '// 국립극장·장충단공원 남쪽(3·1독립운동기념탑·테니스장) 땅 높이 (tools/make_theater/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길(장충단로·진입로·남산공원길) 높이 O와 비중 W\nexport const THEATER_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'theater_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'THEATER_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { DDP_GROUND as DP }', f'import {{ THEATER_GROUND as NT }} from "./theater_ground_data.js?v={VER}"; // 국립극장·장충단공원 남쪽(부지 안쪽 + 장충단로·진입로·남산공원길 둘레)\n'); ins('const INNER_DATA = [', '["국립극장", NT], ', True)
    ins('// DDP: 둘레 길 높이', '''// 국립극장: 장충단로(신라호텔 남쪽~국립극장교차로)·극장 진입로·남산공원길 둘레 높이. 신라호텔·반얀트리 둘레 땅 위에 얹는다
const [ntx, ntz, ntc, ntcols, ntrows] = NT.o;
let NTO = null, NTW = null;
try { if (INNER.some((t) => t.name === "국립극장")) [NTO, NTW] = await Promise.all([grid(NT.O, ntcols), grid(NT.W, ntcols)]); } catch (e) { console.warn("[국립극장] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); NTO = null; }
const NT_BOX = NTO ? [ntx, ntz, ntx + (ntcols - 1) * ntc, ntz + (ntrows - 1) * ntc] : null; // raw
const ntIn = (x, z) => NT_BOX && x > NT_BOX[0] && x < NT_BOX[2] && z > NT_BOX[1] && z < NT_BOX[3];
const ntW = (x, z) => (ntIn(x, z) && !innerAt(x, z) ? bil(NTW, ntcols, ntrows, (x - ntx) / ntc, (z - ntz) / ntc) : 0);
const ntO = (x, z) => bil(NTO, ntcols, ntrows, (x - ntx) / ntc, (z - ntz) / ntc);
const ntY = (x, z, y, w) => y + (ntO(x, z) - y) * w;
const ntRegion = (x, z) => (ntW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -33000 - Math.round((ntO(x, z) + 60) / 0.6));

''')
    ins('if (!geumbukInside(x, z)) return ', 'ntRegion(x, z) ?? ', True); ins('].filter(Boolean); // 단지별', ', NT_BOX'); ins('const xw = Math.max(', 'ntW(x, z), ', True)
    ins('export function hanjinOuterY(x, z, base) {\n', '  const nt = ntW(x, z);\n  if (nt > 0) return ntY(x, z, outerBaseY(x, z, base), nt);\n', True); ins('export function hanjinGroundY(x, z, base) {\n', '  const nt = ntW(x, z);\n  if (nt > 0) return ntY(x, z, groundBaseY(x, z, base), nt) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n', True)
h = re.sub(r'(theater_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
SEG, rd = [], []
for r in ROADS:
    for (a, b_, k), w in zip(r.segs, r.W): SEG.append((a, b_)); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {r.sw:g}, {r.ex}lanes: {r.lanes} }}, {tag} {r.name}')
SEG.append((JC, BE)); rd.append(f'  {{ a: {pr(JC)}, b: {pr(BE)}, width: 22, sidewalk: 5, lanes: 6 }}, {tag} 장충단로(반얀트리 앞, 예전 길의 남쪽 토막)')
GB = (-3236.5, 588.0); SEG.append((JC, GB)); rd.append(f'  {{ a: {pr(JC)}, b: {pr(GB)}, width: 18, sidewalk: 0, townGate: true }}, {tag} 반얀트리 진입로 앞(교차로와 모델 사이를 잇는 포장)')
G1, G2 = (-3279.6, 496.6), (-3303.6, 491.0)
for g, w, n in ((G1, 12, '순환로'), (G2, 13, '뒷길')): SEG.append((FK, g)); rd.append(f'  {{ a: {pr(FK)}, b: {pr(g)}, width: {w}, sidewalk: 0, townGate: true }}, {tag} 국립극장 {n} 입구')
OLD = [(A0, (-2915.9, 11.7)), ((-2915.9, 11.7), (-2988, 222)), ((-2988, 222), (-3040, 354)), ((-3040, 354), BE)]
fr = lambda a, b: frozenset((R1(a), R1(b))); KS = {fr(*q) for q in OLD + SEG}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and fr((float(q[1]), float(q[2])), (float(q[3]), float(q[4]))) in KS: hit.append(l); return None
    return None if tag in l and 'a: [' in l else l
edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit), '/', len(OLD))
yy = round(0 - ground_at(OX, OZ), 2); bs_ = f'x: {OX:g}, z: {OZ:g}, y: {yy:g}, '; end = f'rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
mdl = lambda i, n, f: f'  {{ id: {i}, name: "{n}", floors: 1, type: "기타", {bs_}noLabel: true, model: "models/place_{f}.glb", {end}'
lab = lambda i, n, p, ty='기타', fl=1: f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(p[0])}, z: {r1(p[1])} }}, {tag} 이름표만(모델은 4600~4603)'
add_ = [mdl(4600, '국립극장 단지', '국립극장단지'), mdl(4601, '국립극장 건물', '국립극장'), mdl(4602, '국립극장 숲', '국립극장숲'), mdl(4603, '국립극장 간판', '국립극장간판'), lab(4604, '국립극장(해오름극장)', N((3330, 395))[0], fl=4), lab(4605, '달오름극장', N((3342, 268))[0], fl=3), lab(4606, '하늘극장', SKC), lab(4607, '공연예술박물관·별별실감극장', N((3266, 124))[0], fl=3), lab(4608, '3·1독립운동기념탑', N((3085, 325))[0]), lab(4609, '장충테니스장', N((3050, 140))[0])]
IDS = set(range(4600, 4610)); OLDN = {'국립극장 해오름극장', '국립극장 달오름극장', '국립극장 하늘극장'}
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l and 'id: ' in l: return None
    if q and int(q[1]) in IDS:
        if not any(f'name: "{q[2]}"' in a for a in add_) and q[2] not in OLDN: raise SystemExit('번호 겹침: ' + l[:120])
        return None
    if 'type: "버스정류장"' not in l: return l
    c = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); p = Point(float(c[1]), float(c[2])); r = R_J
    if r.line.distance(p) > 45 or not 1 < r.line.project(p) < r.L - 1: return l
    d = float(np.clip(r.line.project(p), 26, r.L - 58)); a, e = [np.array(r.line.interpolate(d + v).coords[0]) for v in (-.5, .5)]; g = (a + e) / 2; n = np.array((e[1] - a[1], a[0] - e[0])); n /= np.hypot(*n); old = radians(float(re.search(r'rotationDeg: ([-\d.]+)', l)[1])); n = n if n @ np.array((-sin(old), -cos(old))) > 0 else -n; w = min(zip(r.parts, r.W), key=lambda q: q[0][0].distance(p))[1]; u = g + n * (w / 2 + 3.6); an = degrees(atan2(-n[0], -n[1])); old = float(re.search(r'rotationDeg: ([-\d.]+)', l)[1])
    print('정류장', re.search(r'stopId: "(\w+)"', l)[1], (p.x, p.y, old), '→', R1(u), round(an, 1)); l = l.replace(c[0], f'x: {r1(u[0])}, z: {r1(u[1])}', 1); return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {r1(an)}', l)
edit('PLACES', pf, add_); ring = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
edit('FILL_ZONES', lambda l: None if tag in l or 'name: "국립극장"' in l else l, [f'  {{ name: "국립극장", style: "empty", pts: {ring(SITE)} }}, {tag}'])
edit('PARKS', lambda l: None if tag in l or 'id: 4610,' in l else l, [f'  {{ id: 4610, name: "장충단공원 남쪽", noPaint: true, pts: {ring(LAWN)} }}, {tag}'])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2_ = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2_)); s = s[:m_.start(1)] + (json.dumps(T2_) if len(T9) != len(T2_) else m_[1]) + s[m_.end(1):]
i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); CW = [(N((2968, 141))[0], '장충테니스장 앞'), (N((3011, 291))[0], '3·1독립운동기념탑 앞'), (N((3172, 514))[0], '국립극장 정류장 앞')]
cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {tag} {n}' for p, n in CW for q in [R_J.line.interpolate(R_J.line.project(Point(p)))]]; ck = [re.match(r'\s*\{ x: [-\d.]+, z: [-\d.]+', l)[0].strip() for l in cw]; K = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l and not any(c in l for c in ck)]
if K and not K[-1].rstrip().endswith(',') and '//' not in K[-1]: K[-1] += ','
s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K + cw) + nl + s[e:]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 단지 안 차 길 ──
arc = lambda a0, a1, r=14.6: [(RB[0] + r * cos(t), RB[1] + r * sin(t)) for t in np.linspace(radians(a0), radians(a1), 9)]
q_ = lambda L, a, e_: [tuple(L.interpolate(d).coords[0]) for d in np.arange(a, L.length - e_, 8)]
aS, aN, aW = 82, -60, 207; Rs, Rn, Rw = arc(aS, aS)[0], arc(aN, aN)[0], arc(aW, aW)[0]; J1 = (-3346., 210.5); K1, K2 = (-3197., 156.), (-3199.5, 255.); K3 = (-3334., 163.)
LN_ = [[G1] + q_(LOOP, 22, 6) + [Rs], arc(aS, aN), arc(aN + 360, aW), arc(aW, aS), [Rw] + q_(FRONT, 8, 6) + [J1], [J1] + q_(BACK, 9, 22) + [G2], [Rn, (-3208, 281), (-3202, 270), K2], [K2, (-3197.5, 235), (-3197, 200), K1], [K1, (-3230, 156), (-3270, 156), (-3320, 155), K3], [K3, (-3322, 176), (-3296, 200), (-3270, 224), (-3250, 244), (-3232, 253), K2], [K1, (-3194, 130), (-3192, 104), (-3196, 88), (-3236, 88)]]
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(n2) if 'town: "theater"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];')); L[e:e] = ['  { town: "theater", pts: [' + ', '.join(pr(p) for p in l) + '] },' for l in LN_]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(n2.join(L))
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); f = re.sub(r'((?:map_data|hanjin_ground|town_lanes)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
if '"theater"' not in f: a = 'new Set(["eungbong", "shilla"])'; assert f.count(a) == 1; f = f.replace(a, 'new Set(["eungbong", "shilla", "theater"])')
if '|국립극장' not in f: a = '그랜드하얏트|신라호텔|'; assert f.count(a) == 1; f = f.replace(a, a + '국립극장|')
F['neighborhood3d.js'] = f; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]

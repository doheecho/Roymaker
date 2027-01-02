# 땅 높이 자료(namsanpark_ground_data.js)와 도로·장소·성곽·나무를 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전] [모델 ver]
import gzip, base64, re, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270325a'; MV = sys.argv[2] if len(sys.argv) > 2 else 'a1'; TAG = '// [남산공원]'; ID0 = 4660
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
def block(G, ox, oz, Q=1.):                             # I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥
    site = G.site; b = site.bounds; X = lambda x: (x - ox) / S; Z = lambda z: (z - oz) / S; T0, S0 = floor(X(b[0])) - 2, floor(Z(b[1])) - 2; C2, R2 = int(ceil(X(b[2])) + 2 - T0) + 1, int(ceil(Z(b[3])) + 2 - S0) + 1
    px, pz = np.meshgrid((T0 + Q * np.arange(C2)) * S + ox, (S0 + Q * np.arange(R2)) * S + oz); sh = px.shape; BF = shapely.contains_xy(site, px, pz); FL = np.zeros(sh); m = shapely.contains_xy(site.buffer(6), px, pz); FL[m] = G.gha(px[m], pz[m]); OT = np.full(sh, -99.); OT[m] = EDGE(px[m], pz[m])
    BM = shapely.contains_xy(site.buffer(-3.2), px, pz) | (BF & (OT > FL - .6)); rim = BF & ~shapely.contains_xy(site.buffer(-1.1), px, pz); BM &= ~(rim & (OT - .45 < FL - .1)); tun = np.zeros(sh, bool); tun[m] = shapely.distance(DECK, shapely.points(px[m], pz[m])) < 2.2; BM &= ~(tun & BF)
    w = np.where(BF, FL, 999); dp = np.zeros(sh); dp[BF] = shapely.distance(site.boundary, shapely.points(px[BF], pz[BF])); mf = minimum_filter(w, 5); LO = np.where(FL - mf > 3, mf - .5, FL - .45 - .6 * np.clip((dp - 3) / 8, 0, 1))      # 비탈은 바닥 바로 밑을 따라가고, 옹벽 둘레만 낮은 쪽에 맞춘다
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(site)]
    return dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], fit=[ox, oz, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=rings[0], rings=rings[1:]), (lambda x, z: float(LO[int(round((Z(z) - S0) / Q)), int(round((X(x) - T0) / Q))]))
A, lowA = block(GA, -6260., -60.); B, lowB = block(GB, -5650., 200.)
C_ = 3.; b = unary_union([r.buf(FALL + 10) for r in ROADS]).bounds; ox, oz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - ox) / C_) + 3, int((b[3] - oz) / C_) + 3; gx_, gz_ = np.meshgrid(ox + C_ * np.arange(nc), oz + C_ * np.arange(nr)); O, WT = [a.reshape(nr, nc) for a in road_ow(gx_.ravel(), gz_.ravel())]; O = np.where(WT > 0, O, 0); WT[0] = WT[-1] = 0; WT[:, 0] = WT[:, -1] = 0
t = '// 남산공원(백범광장 ~ 위 광장·도서관·유적전시관·오름길) 땅 높이 (tools/make_namsan/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. NP.o: 둘레 길(소월로·소파로·소월로3길) 높이 O와 비중 W\nexport const NAMSANPARK_A = ' + json.dumps(A, separators=(',', ':')) + ';\nexport const NAMSANPARK_B = ' + json.dumps({**B, 'o': [ox, oz, C_, nc, nr], 'O': cm(O), 'W': cm(WT)}, separators=(',', ':')) + ';\n'
open(ROOT + 'namsanpark_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read(); hn = '\r\n' if '\r\n' in h else '\n'
if 'NAMSANPARK_A' not in h:
    def ins(a, new, after=False):
        global h; a, new = a.replace('\n', hn), new.replace('\n', hn); assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { DDP_GROUND as DP }', f'import {{ NAMSANPARK_A, NAMSANPARK_B as NP }} from "./namsanpark_ground_data.js?v={VER}"; // 남산공원(백범광장 + 위 광장·도서관·유적전시관·오름길 + 소월로·소파로·소월로3길 둘레)\n'); ins('const INNER_DATA = [', '["백범광장", NAMSANPARK_A], ["남산공원", NP], ', True)
    ins('// 국립극장: 장충단로(신라호텔 남쪽', '''// 남산공원: 소월로(힐튼호텔 앞~후암초 옆)·소파로·소월로3길(굴 포함) 둘레 높이
const [npx, npz, npc, npcols, nprows] = NP.o;
let NPO = null, NPW = null;
try { if (INNER.some((t) => t.name === "남산공원")) [NPO, NPW] = await Promise.all([grid(NP.O, npcols), grid(NP.W, npcols)]); } catch (e) { console.warn("[남산공원] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); NPO = null; }
const NP_BOX = NPO ? [npx, npz, npx + (npcols - 1) * npc, npz + (nprows - 1) * npc] : null; // raw
const npIn = (x, z) => NP_BOX && x > NP_BOX[0] && x < NP_BOX[2] && z > NP_BOX[1] && z < NP_BOX[3];
const npWo = (x, z) => (npIn(x, z) ? bil(NPW, npcols, nprows, (x - npx) / npc, (z - npz) / npc) : 0); // 부지 안쪽에서도 길 둘레 높이를 안다(입구 앞자락·보도 높이용)
const npW = (x, z) => (innerAt(x, z) ? 0 : npWo(x, z));
// 비중이 0인 칸의 높이는 비어 있어서 비중으로 나눠 섞는다
const npO = (x, z) => {
  const u = (x - npx) / npc, v = (z - npz) / npc, c = Math.max(0, Math.min(npcols - 2, Math.floor(u))), r = Math.max(0, Math.min(nprows - 2, Math.floor(v))), p = u - c, q = v - r, i = r * npcols + c;
  let s = 0, w = 0;
  for (const [k, f] of [[i, (1 - p) * (1 - q)], [i + 1, p * (1 - q)], [i + npcols, (1 - p) * q], [i + npcols + 1, p * q]]) { const g = f * NPW[k]; s += g * NPO[k]; w += g; }
  return w > 1e-6 ? s / w : NPO[i];
};
const npY = (x, z, y, w) => y + (npO(x, z) - y) * w;
const npRegion = (x, z) => (npW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -38000 - Math.round((npO(x, z) + 60) / 0.6));

''')
    ins('if (!geumbukInside(x, z)) return ', 'npRegion(x, z) ?? ', True); ins('].filter(Boolean); // 단지별', ', NP_BOX'); ins('const xw = Math.max(', 'npW(x, z), ', True)
    ins('export function hanjinOuterY(x, z, base) {\n', '  const np = npWo(x, z);\n  if (np > 0) return npY(x, z, outerBaseY(x, z, base), np);\n', True); ins('export function hanjinGroundY(x, z, base) {\n', '  const np = npW(x, z);\n  if (np > 0) return npY(x, z, groundBaseY(x, z, base), np) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n', True)
h = re.sub(r'(namsanpark_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
SEG, rd = [], []
for r in ROADS:
    n = len(r.segs)
    for i, (a, b_, k) in enumerate(r.segs):
        f = ''.join(f', crosswalk{e}: false, signal{e}: false' for e, inner in (('A', i > 0 or r in (R_W, R_P)), ('B', i < n - 1 or r in (R_W2, R_P2))) if inner); tun_ = ', noLamp: true' if r is R_3 and LineString([bz(a, b_, k, t) for t in np.linspace(0, 1, 9)]).intersection(DECK).length > 6 else ''; f += tun_; SEG.append((a, b_)); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, curve: {pr(k)}, sidewalk: {r.sw:g}, lanes: {r.lanes}{f} }}, {TAG} {r.name}')
near_end = lambda p: min((q for a, b_ in SEG for q in (a, b_)), key=lambda q: dist(p, q))
for P_, w, n in ((LANE, 11, '순환 찻길'), (DRIVE, 13, '도서관 진입로')): p = tuple(P_.l.interpolate(2).coords[0]); e = near_end(p); SEG.append((e, r1_(p))); rd.append(f'  {{ a: {pr(e)}, b: {pr(p)}, width: {w}, sidewalk: 0, townGate: true }}, {TAG} {n} 입구'); print(n, '입구', e, p)
fr = lambda a, b: frozenset((r1_(a), r1_(b))); KS = {fr(*q) for q in SEG + [((-6364.5, 17.2), (-6235.2, 108))]}
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l); return None if (TAG in l and 'a: [' in l) or (q and fr((float(q[1]), float(q[2])), (float(q[3]), float(q[4]))) in KS) else l
edit('ROAD_SEGMENTS', rf, rd)
OG = {k: tuple(v) for k, v in json.load(open(os.path.join(HERE, 'origins.json'))).items()}; low = lambda p: (lowA if SA.contains(Point(p)) else lowB)(*p)
mdl = lambda i, n, f, p, ty='기타', ex='noLabel: true, ', h0=0.: f'  {{ id: {i}, name: "{n}", floors: 1, type: "{ty}", x: {p[0]:g}, z: {p[1]:g}, y: {round(h0 - low(p), 2):g}, {ex}model: "models/place_남산공원_{f}.glb", rotationDeg: 0, scaleRatio: {S}, terrain: "baked", ver: "{MV}" }}, {TAG}'
lab = lambda i, n, p, ty='공원': f'  {{ id: {i}, name: "{n}", floors: 1, type: "{ty}", x: {r1(p[0])}, z: {r1(p[1])}, noBox: true }}, {TAG} 이름표만'
add = [mdl(4660, '남산공원 백범광장 땅', '백범광장', OG['bb']), mdl(4661, '남산공원 위 광장 땅', '위광장', OG['top']), mdl(4662, '남산공원 오름길', '오름길', OG['climb']), mdl(4663, '안중근의사기념관', '안중근의사기념관', OG['ahn'], '박물관', ''), mdl(4664, '남산도서관', '남산도서관', OG['lib'], '도서관', ''), mdl(4665, '한양도성 유적전시관', '유적전시관', OG['exh'], '박물관', ''), mdl(4666, '과학교육원 남산분원(교육연구정보원)', '교육연구정보원', EDU, '기타', '', ST0),
       lab(4670, '백범광장', (-6200, -80)), lab(4671, '잠두봉 전망대', (-5392, 62)), lab(4672, '팔각정 쉼터', PAV), lab(4673, '호현당', (-6037.5, -83)), lab(4674, '김유신 장군 동상', (-6371, -196)), lab(4675, '남산 분수대 터', (-5827, 113))]
IDS = set(range(4660, 4680))
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if q and int(q[1]) == 663 and 'ver:' not in l: return l.replace('terrain: "baked"', 'terrain: "baked", ver: "n4"')      # 오름길 위 나무를 뺀 파일
    if not q or int(q[1]) not in IDS: return l
    if not any(f'name: "{q[2]}"' in a for a in add): raise SystemExit('번호 겹침: ' + l[:120])
edit('PLACES', pf, add); ring = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
FILL = [('회현동', [(-6368, -300), (-6300, -306), (-6205, -284), (-6130, -236), (-6030, -172), (-5935, -112), (-5900, -100), (-5862, -190), (-5872, -330), (-5800, -420), (-5790, -520), (-6090, -520), (-6380, -490)]), ('후암동', [(-6366, 62), (-6338, 82), (-6300, 126), (-6292, 200), (-6280, 245), (-6236, 306), (-6186, 356), (-6118, 420), (-6060, 450), (-5960, 456), (-5900, 470), (-5896, 620), (-6366, 620)])]      # 길 건너 낮은 집(자동 채우기)
edit('FILL_ZONES', lambda l: None if TAG in l or 'name: "남산공원 ' in l else l, [f'  {{ name: "남산공원 {n}", style: "empty", pts: {ring(g)} }}, {TAG}' for n, g in (('백범광장', SA), ('위', SB))] + [f'  {{ name: "남산공원 채움 {n}", style: "town", shops: true, apts: true, pts: [' + ', '.join(pr(p) for p in P) + f'] }}, {TAG}' for n, P in FILL])
edit('PARKS', lambda l: None if TAG in l or re.match(r'\s*\{ id: (4680|4681),', l) else l, [f'  {{ id: {i}, name: "{n}", noPaint: true, pts: {ring(g)} }}, {TAG}' for i, n, g in ((4680, '남산공원 백범광장', SA), (4681, '남산공원', SB))])
W_ = [tuple(np.round(p, 1)) for p in curve(WALL, 2).coords]; W_[0], W_[-1] = WALL[0], WALL[-1]; wk = {tuple(r1(v) for p in (a, b_) for v in p) for a, b_ in zip(W_, W_[1:])}
edit('FENCES', lambda l: None if TAG in l or ((q := re.search(r'a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)) and q.groups() in wk) else l, [f'  {{ a: {pr(a)}, b: {pr(b_)}, type: "hanyang_wall", innerSide: 1 }}, {TAG}' for a, b_ in zip(W_, W_[1:])])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([SA.buffer(1), SB.buffer(1)] + [r.buf() for r in ROADS]); T2_ = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2_)); s = s[:m_.start(1)] + (json.dumps(T2_) if len(T9) != len(T2_) else m_[1]) + s[m_.end(1):]
i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); CW = [(R_W2, (-5943, 417), '남산도서관 앞'), (R_P, (-6012, -124), '백범광장 북쪽'), (R_3, (-6163, 105), '소월로3길'), (R_3, (-5990, -31), '호현당 앞'), (R_W, (-6262, 118), '봄바니에 앞')]
cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {TAG} {n}' for r, p, n in CW for q in [r.line.interpolate(r.line.project(Point(p)))]]; ck = [re.match(r'\s*\{ x: [-\d.]+, z: [-\d.]+', l)[0].strip() for l in cw]; K = [l for l in s[i:e].split(nl)[1:] if l.strip() and TAG not in l and not any(c in l for c in ck)]
if K and not K[-1].rstrip().endswith(',') and '//' not in K[-1]: K[-1] += ','
s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K + cw) + nl + s[e:]; open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 차 길 ── 순환 찻길 → 주차장 한 바퀴
q_ = lambda l, a, e_: [tuple(l.interpolate(d).coords[0]) for d in np.arange(a, l.length - e_, 9)]; ux = np.array((-.387, .922))
a1 = [tuple(np.array((-5938.5, 54)) + ux * t) for t in (0, 20, 40, 60, 72)]; a2 = [tuple(np.array((-5912.5, 62)) + ux * t) for t in (0, 20, 40, 60, 72)]; J0 = tuple(LANE.l.interpolate(2).coords[0]); J1 = (-5921., 158.)
LN = [[J0] + q_(LANE.l, 10, 10) + [J1], [J1, (-5931, 142)] + a2[::-1] + [(-5916, 54), (-5926, 50.5)] + a1 + [(-5964, 128), (-5952, 139), (-5936, 148), J1]]
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(n2) if 'town: "namsan_park"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];')); L[e:e] = ['  { town: "namsan_park", pts: [' + ', '.join(pr(p) for p in l) + '] },' for l in LN]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(n2.join(L))
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); f = re.sub(r'((?:map_data|hanjin_ground|town_lanes)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
if '"namsan_park"' not in f: a = '"theater", "pyeongchang"])'; assert f.count(a) == 1; f = f.replace(a, '"theater", "pyeongchang", "namsan_park"])')
if '4662:' not in f: q = '663: 1550, '; assert f.count(q) == 1; f = f.replace(q, q + '4661: 650, 4662: 900, 4666: 900, ')
F['neighborhood3d.js'] = f; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]

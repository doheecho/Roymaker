# 땅 높이 자료(pyeongchang_ground_data.js)와 도로·장소·차 길을 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import gzip, base64, sys, re
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270318b'; tag = '// [평창동]'; HY = lambda v: np.asarray(v) * S + OY
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안 ── I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥(다리 상판 포함)
DK = [(substring(ALLEY, 22.5, 33).buffer(3.1, cap_style=2), .03), (substring(ALLEY, 23.9, 31.6).parallel_offset(4.05, 'left').buffer(.85, cap_style=2), .3)]
def walk_(x, z):
    h = gha(x, z)
    for g, d in DK: k = shapely.contains_xy(g, x, z) & (fALLEY(x, z) - h > .8); h = np.where(k, fALLEY(x, z) + d, h)
    return h
bx = SITE.bounds; Q = .75; T0, S0 = floor(bx[0]) - 2, floor(bx[1]) - 2; C2, R2 = int((bx[2] + 2 - T0) / Q) + 2, int((bx[3] + 2 - S0) / Q) + 2
lx, lz = np.meshgrid(T0 + Q * np.arange(C2), S0 + Q * np.arange(R2)); sh = lx.shape; BF = shapely.contains_xy(SITE, lx, lz); G0 = HY(gha(lx.ravel(), lz.ravel())).reshape(sh); FL = HY(walk_(lx.ravel(), lz.ravel())).reshape(sh); OT = HY(OUT(lx.ravel(), lz.ravel())).reshape(sh)
BM = shapely.contains_xy(SITE.buffer(-2.1), lx, lz) | (BF & (OT > FL - .6)); rim = BF & ~shapely.contains_xy(SITE.buffer(-.75), lx, lz); BM &= ~(rim & (OT - .45 < FL - .1))
_w = np.where(BF, G0, 999); LO = np.where(shapely.contains_xy(SITE.buffer(-6), lx, lz), minimum_filter(_w, 9), minimum_filter(_w, 5)) - .6; LO = np.where(LO > 900, FL - .6, LO); LO[shapely.contains_xy(EEL.buffer(-2), lx, lz)] -= .5
# ── 둘레: 새 평창문화로와 비탈 ──
_u = SITE.union(RBAND); C_ = 2.; b = _u.buffer(FD + 2).bounds; ox, oz = floor(b[0] * S + OX), floor(b[1] * S + OZ); nc, nr = int((b[2] * S + OX - ox) / C_) + 3, int((b[3] * S + OZ - oz) / C_) + 3; gx_, gz_ = np.meshgrid(ox + C_ * np.arange(nc), oz + C_ * np.arange(nr)); px_, pz_ = (gx_ - OX) / S, (gz_ - OZ) / S
O = HY(outer(px_.ravel(), pz_.ravel())).reshape(nr, nc); _p = shapely.points(px_, pz_); _k = shapely.contains(SITE, _p) & (shapely.distance(RBAND, _p) < 7); O[_k] = HY(roadh(px_[_k], pz_[_k])) # 부지 안 길가는 길 높이(입구 앞자락 경사의 기준)
WT = sm((FD - shapely.distance(_u, shapely.points(px_, pz_))) / 8)
def ground_at(x, z): j, i = int(round(((z - OZ) / S - S0) / Q)), int(round(((x - OX) / S - T0) / Q)); return float(LO[j, i])
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], o=[ox, oz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(WT), edge=[[round(x, 2), round(y, 2)] for x, y in list(SITE.exterior.coords)[:-1]])
t = '// 평창동(벽산평창힐스·크래스빌·형우럭스빌·종로써밋39·평창7교·식당가·섬진강민물장어) 땅 높이 (tools/make_pyeongchang/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레(평창문화로와 비탈) 높이 O와 비중 W\nexport const PYEONGCHANG_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'pyeongchang_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'PYEONGCHANG_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { DDP_GROUND as DP }', f'import {{ PYEONGCHANG_GROUND as PC }} from "./pyeongchang_ground_data.js?v={VER}"; // 평창동 벽산평창힐스 일대(부지 안쪽 + 평창문화로 둘레)\n'); ins('const INNER_DATA = [', '["평창동", PC], ', True)
    ins('// DDP: 둘레 길 높이', '''// 평창동: 새로 놓은 평창문화로와 둘레 비탈 높이. 멀어지면 원래 지형으로 돌아간다
const [pcx, pcz, pcc, pccols, pcrows] = PC.o;
let PCO = null, PCW = null;
try { if (INNER.some((t) => t.name === "평창동")) [PCO, PCW] = await Promise.all([grid(PC.O, pccols), grid(PC.W, pccols)]); } catch (e) { console.warn("[평창동] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); PCO = null; }
const PC_BOX = PCO ? [pcx, pcz, pcx + (pccols - 1) * pcc, pcz + (pcrows - 1) * pcc] : null; // raw
const pcIn = (x, z) => PC_BOX && x > PC_BOX[0] && x < PC_BOX[2] && z > PC_BOX[1] && z < PC_BOX[3];
const pcW = (x, z) => (pcIn(x, z) && !innerAt(x, z) ? bil(PCW, pccols, pcrows, (x - pcx) / pcc, (z - pcz) / pcc) : 0);
const pcWo = (x, z) => (pcIn(x, z) ? bil(PCW, pccols, pcrows, (x - pcx) / pcc, (z - pcz) / pcc) : 0); // 부지 안도 새 높이로 답한다(입구 앞자락 경사 계산용)
const pcO = (x, z) => bil(PCO, pccols, pcrows, (x - pcx) / pcc, (z - pcz) / pcc);
const pcY = (x, z, y, w) => y + (pcO(x, z) - y) * w;
const pcRegion = (x, z) => (pcW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -36000 - Math.round((pcO(x, z) + 60) / 0.6));

''')
    ins('if (!geumbukInside(x, z)) return ', 'pcRegion(x, z) ?? ', True); ins('].filter(Boolean); // 단지별', ', PC_BOX'); ins('const xw = Math.max(', 'pcW(x, z), ', True)
    ins('export function hanjinOuterY(x, z, base) {\n', '  const pc = pcWo(x, z);\n  if (pc > 0) return pcY(x, z, base, pc);\n', True); ins('export function hanjinGroundY(x, z, base) {\n', '  const pc = pcW(x, z);\n  if (pc > 0) return pcY(x, z, base, pc) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n', True)
h = re.sub(r'(pyeongchang_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'; raw = lambda p: (p[0] * S + OX, p[1] * S + OZ)
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
OLD = [((-7338.7, -9098.5), (-7699.9, -8954.3)), ((-7338.7, -9098.5), (-7314.6, -9110.5)), ((-7314.6, -9110.5), (-7232, -9137.5)), ((-7232, -9137.5), (-7158.6, -9200)), ((-7158.6, -9200), (-6998.5, -9441.9)), ((-6998.5, -9441.9), (-6939.3, -9495.6)), ((-6939.3, -9495.6), (-6316.1, -9829.6))]
rd = [f'  {{ a: {pr(raw(a))}, b: {pr(raw(c))}, width: 26' + (f', curve: {pr(raw(k))}' if k else '') + f', sidewalk: 5, lanes: 6 }}, {tag} 평창문화로' for a, c, k in RSEG]; GT = lambda L, d: L.interpolate(d).coords[0]; ge, ae, be, ce = GT(GATE, HW + SW + .6), GT(ALLEY, HW + SW + .9), GT(BACK, HW + SW + .8), GT(BACK, BACK.length - HW - SW - .8); m23 = mid(RN[2], RN[3])
for a, c, w, n in ((RN[7], ge, 9, '벽산평창힐스 정문'), (RN[6], ae, 8.6, '평창7교 길'), (BACK.coords[0], be, 7.4, '식당 뒷길 동쪽'), (m23, ce, 7.4, '식당 뒷길 서쪽')): rd.append(f'  {{ a: {pr(raw(a))}, b: {pr(raw(c))}, width: {w}, sidewalk: 0, townGate: true }}, {tag} {n} 입구')
fr = lambda a, c: frozenset(((round(a[0], 1), round(a[1], 1)), (round(c[0], 1), round(c[1], 1)))); KS = {fr(*q) for q in OLD}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and fr((float(q[1]), float(q[2])), (float(q[3]), float(q[4]))) in KS: hit.append(l); return None
    return None if tag in l and 'a: [' in l else l
edit('ROAD_SEGMENTS', rf, rd); print('지운 옛 길', len(hit), '/', len(OLD))
g0 = ground_at(OX, OZ); yy = round(OY - g0, 2); bs_ = f'x: {OX:g}, z: {OZ:g}, y: {yy:g}, '; end = f'rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'; cen = lambda k: raw(B[k].centroid.coords[0])
mdl = lambda i, n, f: f'  {{ id: {i}, name: "{n}", floors: 1, type: "기타", {bs_}noLabel: true, model: "models/place_{f}.glb", ver: "{VER[-4:]}", {end}'
lab = lambda i, n, k, ty='기타', fl=1: f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(cen(k)[0])}, z: {r1(cen(k)[1])} }}, {tag} 이름표만(모델은 4620~4631)'
M = ['벽산평창힐스101동', '벽산평창힐스102동', '벽산평창힐스103동', '크래스빌아파트', '형우럭스빌아파트', '종로써밋39아레나', '평창7교빌라', '평창문화로식당가', '평창문화로뒷집', '평창힐스땅', '평창힐스길가', '평창힐스숲']
LB = [('벽산평창힐스 101동', 'b101', '아파트', 5), ('벽산평창힐스 102동', 'b102', '아파트', 5), ('벽산평창힐스 103동', 'b103', '아파트', 5), ('크래스빌아파트', 'cras', '아파트', 5), ('형우럭스빌아파트', 'hyung', '아파트', 5), ('종로써밋39 아레나', 'summit', '아파트', 7), ('청기와타운', 'chung', '아파트', 4), ('귀빈빌라', 'guibin', '아파트', 4), ('블루스케이프 평창38', 'blue', '아파트', 4), ('서울시립미술아카이브 배움동', 'sema', '기타', 2), ('더코너키친', 'corner', '식당', 4), ('협신부동산', 'sense', '기타', 3), ('평창동 부대찌개', 'yuk', '식당', 1), ('중앙부동산', 'row', '기타', 2), ('위닝복싱', 'yj', '기타', 5)]
add_ = [mdl(4620 + i, n + ' 모델', n) for i, n in enumerate(M)] + [lab(4640 + i, *q) for i, q in enumerate(LB)]; IDS = set(range(4620, 4620 + len(M))) | set(range(4640, 4640 + len(LB)))
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l and 'id: ' in l: return None
    if q and int(q[1]) in IDS:
        if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
        return None
    return re.sub(r'\by: [-\d.]+', f'y: {yy:g}', l) if q and q[1] == '377' else l
edit('PLACES', pf, add_); ring = lambda g, t=.5: '[' + ', '.join(pr(raw(v)) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
edit('TERRAIN_SHAPES', lambda l: None if 'name: "섬진강민물장어 터' in l else l, [])
edit('FILL_ZONES', lambda l: None if tag in l or 'name: "평창동"' in l or 'name: "섬진강민물장어' in l else l, [f'  {{ name: "평창동", style: "empty", pts: {ring(SITE)} }}, {tag}'])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([SITE.buffer(1), RBAND.buffer(.5)]); T2_ = [q for q in T9 if not no.contains(Point((q[0] - OX) / S, (q[1] - OZ) / S))]; print('나무', len(T9), len(T2_)); s = s[:m_.start(1)] + (json.dumps(T2_) if len(T9) != len(T2_) else m_[1]) + s[m_.end(1):]
i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); CW = [(c2((1390, 1775)), '더코너키친 앞')]
cw = [f'  {{ x: {r1(q[0])}, z: {r1(q[1])} }}, {tag} {n}' for p, n in CW for q in [raw(ROAD.interpolate(ROAD.project(Point(p))).coords[0])]]; ck = [re.match(r'\s*\{ x: [-\d.]+, z: [-\d.]+', l)[0].strip() for l in cw]; K_ = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l and not any(c in l for c in ck)]
if K_ and not K_[-1].rstrip().endswith(',') and '//' not in K_[-1]: K_[-1] += ','
s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K_ + cw) + nl + s[e:]; open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 단지 안 차 길 ──
q_ = lambda L, a, e_, st=6: [raw(L.interpolate(d).coords[0]) for d in np.arange(a, L.length - e_, st)]; J0 = raw(GATE.coords[-1]); H0 = LOOP.length / 2
LN_ = [[raw(ge)] + q_(GATE, 16, 3) + [J0], [J0] + q_(LineString(substring(LOOP, 0, H0)), 5, 3) + [raw(GT(LOOP, H0))], [raw(GT(LOOP, H0))] + q_(LineString(substring(LOOP, H0, LOOP.length)), 5, 3) + [J0], [raw(ae)] + q_(ALLEY, 17, 6) + [raw(GT(ALLEY, ALLEY.length - 4))], [raw(be)] + q_(BACK, 17, 16) + [raw(ce)]]
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(n2) if 'town: "pyeongchang"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];')); L[e:e] = ['  { town: "pyeongchang", pts: [' + ', '.join(pr(p) for p in l) + '] },' for l in LN_]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(n2.join(L))
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js', 'optimize_glb.py')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); f = re.sub(r'((?:map_data|hanjin_ground|town_lanes)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
if '"pyeongchang"' not in f: a = '"shilla", "theater"'; assert f.count(a) == 1; f = f.replace(a, a + ', "pyeongchang"')
if '|평창' not in f: a = '그랜드하얏트|신라호텔|국립극장|'; assert f.count(a) == 1; f = f.replace(a, a + '벽산평창|평창힐스|평창7교|평창문화로|크래스빌|형우럭스빌|종로써밋39|')
F['neighborhood3d.js'] = f; g = F['optimize_glb.py']
if 'place_평창문화로식당가.glb' not in g: g = g.replace('"place_섬진강민물장어.glb": 2048, ', '"place_섬진강민물장어.glb": 2048, "place_평창문화로식당가.glb": 2048, "place_평창힐스길가.glb": 2048, "place_평창힐스땅.glb": 2048, "place_평창7교빌라.glb": 2048, ', 1)
F['optimize_glb.py'] = g; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]; print('모델 y', yy)

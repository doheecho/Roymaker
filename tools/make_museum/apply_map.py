# 땅 높이 자료(museum_ground_data.js)와 도로·장소·못·차 길·행인 길을 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270335a'; tag = '// [국립중앙박물관]'
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안 ── I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥. 거울못은 부지에서 빠져 게임의 물이 된다
bx = SITE0.bounds; Q = 1.; T0, S0 = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2; C2, R2 = int(ceil(X(bx[2])) + 2 - T0) + 1, int(ceil(Z(bx[3])) + 2 - S0) + 1
px, pz = np.meshgrid((T0 + Q * np.arange(C2)) * S + OX, (S0 + Q * np.arange(R2)) * S + OZ); sh = px.shape; BF = shapely.contains_xy(SITE, px, pz); FL = gha(px.ravel(), pz.ravel()).reshape(sh); OT = OUT(px.ravel(), pz.ravel()).reshape(sh)
inP = shapely.contains_xy(POND, px, pz); FL = np.where(inP, WL - 1.6, FL); nearP = shapely.contains_xy(POND.buffer(6), px, pz)
BM = shapely.contains_xy(SITE0.buffer(-3.2), px, pz) & BF | (BF & (OT > FL - .6)); rim = BF & ~shapely.contains_xy(SITE0.buffer(-1.1), px, pz); BM &= ~(rim & (OT - .45 < FL - .1))
_w = np.where(BF, FL, 99); LO = np.where(shapely.contains_xy(SITE0.buffer(-9), px, pz), minimum_filter(_w, 9), minimum_filter(_w, 5)) - .6; LO = np.where(LO > 90, FL - .6, LO); LO = np.where(nearP, np.minimum(LO, WL - 1.5), LO)
def ground_at(x, z): j, i = int(round(((z - OZ) / S - S0) / Q)), int(round(((x - OX) / S - T0) / Q)); return float(LO[j, i]) if 0 <= j < R2 and 0 <= i < C2 and BM[j, i] else float(nat(x, z)[0])
ring_m = lambda g: [[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.coords)[:-1]]
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=ring_m(SITE0.exterior), rings=[ring_m(POND.exterior)])
t = '// 국립중앙박물관·국립한글박물관 땅 높이 (tools/make_museum/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. rings: 거울못 둘레(부지에서 뺀 자리)\nexport const MUSEUM_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'museum_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
rd_ = lambda n: open(ROOT + n, encoding='utf8', newline='').read()
def wr(n, v): open(ROOT + n, 'w', encoding='utf8', newline='').write(v)
h = rd_('hanjin_ground.js')
if 'MUSEUM_GROUND' not in h:
    a = 'import { THEATER_GROUND as NT }'; assert h.count(a) == 1; h = h.replace(a, f'import {{ MUSEUM_GROUND }} from "./museum_ground_data.js?v={VER}"; // 국립중앙박물관·국립한글박물관(부지 안쪽만, 거울못은 뺀다)\n' + a); a = 'const INNER_DATA = ['; assert h.count(a) == 1; h = h.replace(a, a + '["국립중앙박물관", MUSEUM_GROUND], ')
wr('hanjin_ground.js', re.sub(r'(museum_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h))
# ── map_data.js ──
s = rd_('map_data.js'); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'; ring = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
G1 = R(566, 1299); SEG, rd = [], []
for a, b_, w in zip(SBG, SBG[1:], SW): SEG.append((a, b_)); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w}, sidewalk: {SSW}, lanes: 8 }}, {tag} 서빙고로(국립중앙박물관 앞)')
for a, b_ in zip(OLDE, OLDE[1:]):
    if a != (-5950., 5932.): SEG.append((a, b_)); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: 32, sidewalk: 4, lanes: 6 }}, {tag} 서빙고로(국립한글박물관 앞)')
SEG.append((JC, G1)); rd.append(f'  {{ a: {pr(JC)}, b: {pr(G1)}, width: 24, sidewalk: 0, townGate: true }}, {tag} 국립중앙박물관 서문')
OLD = [((-6050, 5885), (-6300, 5803)), ((-6300, 5803), (-6520, 5728)), ((-6520, 5728), (-6789, 5625)), ((-6050, 5885), (-5950, 5932)), ((-5850, 5973), (-5695, 6016))]
fr = lambda a, b: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b))); KS = {fr(*q) for q in OLD + SEG}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and fr((q[1], q[2]), (q[3], q[4])) in KS: hit.append(l); return None
    return None if tag in l and 'a: [' in l else l
edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit))
yy = round(0 - ground_at(OX, OZ), 2); end = f'rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
MV = {'국립중앙박물관_땅': 'm2', '국립중앙박물관_숲': 'm2'}                          # 모델을 다시 뽑으면 올린다(휴대폰에 새 파일이 내려가게)
mdl = lambda i, n, f: f'  {{ id: {i}, name: "{n}", floors: 1, type: "기타", x: {OX:g}, z: {OZ:g}, y: {yy:g}, noLabel: true, noBox: true, model: "models/place_{f}.glb",{f' ver: "{MV[f]}",' if f in MV else ''} {end}'
lab = lambda i, n, p, ty='기타', fl=1: f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(p[0])}, z: {r1(p[1])} }}, {tag} 이름표만(모델은 5100~5105)'
add_ = [mdl(5100, '국립중앙박물관 땅', '국립중앙박물관_땅'), mdl(5101, '국립중앙박물관 건물', '국립중앙박물관'), mdl(5102, '국립중앙박물관 숲', '국립중앙박물관_숲'), mdl(5103, '국립중앙박물관 야외', '국립중앙박물관_야외'), mdl(5104, '국립한글박물관 건물', '국립한글박물관'), mdl(5105, '국립중앙박물관 간판', '국립중앙박물관_간판'),
        lab(5106, '국립중앙박물관', R(1620, 560), fl=6), lab(5107, '으뜸홀', ROT, fl=6), lab(5108, '극장 용', R(880, 420), fl=5), lab(5109, '어린이박물관', R(800, 520), fl=5), lab(5110, '국립한글박물관', (HAN.centroid.x, HAN.centroid.y), fl=3), lab(5111, '거울못식당', (REST.centroid.x, REST.centroid.y)), lab(5112, '청자정', PAV), lab(5113, '옛 보신각 동종', BELL), lab(5114, '남계원 칠층석탑', R(1545, 1071)), lab(5115, '갈항사 동서 삼층석탑', R(1486, 1128)), lab(5116, '국립중앙박물관 안내동', (INFO.centroid.x, INFO.centroid.y)), lab(5117, '보존과학센터', (CONS.centroid.x, CONS.centroid.y), fl=3)]
IDS = set(range(5100, 5118))
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l and 'id: ' in l: return None
    if q and int(q[1]) in IDS:
        if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
        return None
    return l
edit('PLACES', pf, add_)
edit('FILL_ZONES', lambda l: None if tag in l or 'name: "국립중앙박물관"' in l else l, [f'  {{ name: "국립중앙박물관", style: "empty", pts: {ring(SITE0)} }}, {tag}'])
_site = SITE0.buffer(1)
def parkf(l):                                            # 용산가족공원·용산어린이정원 구역에서 박물관 부지와 겹친 만큼 뺀다
    q = re.match(r'(\s*\{ id: (?:8|10), name: "[^"]*", pts: )(\[\[.*?\]\])', l)
    if not q: return l
    g = Polygon(json.loads(q[2])).buffer(0); d = g.difference(_site)
    return l if d.area > g.area - 20 else q[1] + ring(big(d), 1) + l[q.end():]
edit('PARKS', parkf, [])
edit('TERRAIN_SHAPES', lambda l: None if 'name: "거울못 바닥"' in l else l, [f'  {{ name: "거울못 바닥", h: {WL - 1.6:g}, walls: false, pts: {ring(POND.buffer(3), .3)} }}, {tag}'])
edit('PONDS', lambda l: None if 'name: "거울못"' in l else l, [f'  {{ name: "거울못", level: {WL:g}, deep: "#2f5f58", shallow: "#5b8a7c", pts: {ring(POND, .3)} }}, {tag}'])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([SITE0.buffer(1), ROADB]); T2_ = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2_)); s = s[:m_.start(1)] + (json.dumps(T2_) if len(T9) != len(T2_) else m_[1]) + s[m_.end(1):]
i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); CW = [(R(995, 1512), '국립중앙박물관 남문 앞'), (R(458, 1305), '국립중앙박물관 서문 앞')]
cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {tag} {n}' for p, n in CW for q in [ROADL.interpolate(ROADL.project(Point(p)))]]; ck = [re.match(r'\s*\{ x: [-\d.]+, z: [-\d.]+', l)[0].strip() for l in cw]; K9 = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l and not any(c in l for c in ck)]
if K9 and not K9[-1].rstrip().endswith(',') and '//' not in K9[-1]: K9[-1] += ','
s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K9 + cw) + nl + s[e:]; wr('map_data.js', s)
# ── 단지 안 차 길 ── 서문 → 북쪽 길 → 버스주차장 → 다시 서문 길
q_ = lambda L, a, b: [tuple(L.interpolate(d).coords[0]) for d in np.arange(a, b, 8 if b > a else -8)]
at = lambda L, p: L.project(Point(R(*p))); dN0, dN1, dN2 = at(ENT, (612, 890)), at(ENT, (558, 770)), at(NRD, (733, 155)); N0, N1, N2 = [tuple(L.interpolate(d).coords[0]) for L, d in ((ENT, dN0), (ENT, dN1), (NRD, dN2))]
LN_ = [[G1] + q_(ENT, 10, dN0 + 4)[::1] + [N0] if ENT.project(Point(G1)) < 20 else [G1] + q_(ENT, ENT.length - 10, dN0 + 4) + [N0], [N0] + q_(ENT, dN0 - 8, dN1 + 4) + [N1], [N1] + q_(NRD, 12, dN2 - 4) + [N2], [N2, *curve(RR([(700, 122), (668, 150), (640, 260), (600, 380), (545, 540), (505, 640), (488, 700)]), 4)[1:], *q_(BLK, 20, BLK.length - 2), R(572, 885), N0]]
t = rd_('town_lanes.js'); n2 = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(n2) if 'town: "museum"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];')); L[e:e] = ['  { town: "museum", pts: [' + ', '.join(pr(p) for p in l) + '] },' for l in LN_]; wr('town_lanes.js', n2.join(L))
# ── 행인 길 ──
def wk(name, pts, kind='plaza', w=3):
    P = RR(pts); L = LineString(P); n = max(1, round(L.length / 14)); V_ = [L.interpolate(i / n, normalized=True).coords[0] for i in range(n + 1)]; return f'    {{ name: "{name}", kind: "{kind}", w: {w}, pts: [' + ','.join(f'[{X(x):.2f},{gh(x, z) / S:.2f},{Z(z):.2f}]' for x, z in V_) + '] },'
WKS = [wk('남문 광장길', [(1000, 1440), (1045, 1320), (1085, 1210), (1090, 1140)], w=5), wk('아래 광장', [(1090, 1140), (980, 1085), (860, 1030), (760, 985)], w=5), wk('안내동 앞', [(760, 985), (850, 960), (905, 925)], w=4), wk('오름 광장 아래', [(1090, 1140), (930, 1010), (885, 905)], w=4), wk('오름 광장', [(885, 905), (893, 850), (930, 790), (985, 748), (1050, 728), (1110, 715)], 'stairs', 4), wk('열린마당', [(1110, 715), (1200, 690), (1240, 640), (1230, 560)], w=5), wk('큰 벽 앞', [(1200, 700), (1400, 690), (1600, 705), (1880, 712)], w=4), wk('큰 계단', [(1200, 560), (1200, 478), (1203, 418), (1204, 392)], 'stairs', 4), wk('북쪽 마당', [(1080, 385), (1204, 392), (1390, 390)], w=4), wk('북쪽 정원 길', [(1120, 165), (1120, 250), (1110, 335), (1000, 340), (780, 335), (745, 480), (775, 600)], w=4), wk('보신각 길', [(1240, 748), (1400, 760), (1600, 772), (1860, 795)], w=4), wk('거울못 동쪽 길', [(1365, 885), (1410, 930), (1427, 1010), (1385, 1100), (1300, 1147), (1225, 1165)], w=3), wk('한글박물관 가는 길', [(1100, 1180), (1210, 1215), (1300, 1260), (1420, 1330), (1410, 1420), (1375, 1480)], w=3), wk('석조물정원', [(1500, 1190), (1512, 1140), (1520, 1060), (1530, 985), (1600, 940)], w=2)]
t = rd_('glb_walks.js'); n2 = '\r\n' if '\r\n' in t else '\n'; t = re.sub(r'  // \[국립중앙박물관 시작\].*?// \[국립중앙박물관 끝\]\r?\n', '', t, flags=re.S); a = 'export const GLB_WALKS = {' + n2; assert t.count(a) == 1; wr('glb_walks.js', t.replace(a, a + n2.join(['  // [국립중앙박물관 시작]', '  "place_국립중앙박물관_땅.glb": [', *WKS, '  ],', '  // [국립중앙박물관 끝]']) + n2))
# ── 버전·이름 목록 ──
f = rd_('neighborhood3d.js'); f = re.sub(r'((?:map_data|hanjin_ground|town_lanes|glb_walks)\.js\?v=)\w+', r'\g<1>' + VER, f)
if '"museum"' not in f: a = '"theater", "pyeongchang"'; assert f.count(a) == 1; f = f.replace(a, a + ', "museum"')
if '|국립중앙박물관' not in f: a = '신라호텔|국립극장|'; assert f.count(a) == 1; f = f.replace(a, a + '국립중앙박물관|국립한글박물관|')
wr('neighborhood3d.js', f); wr('index.html', re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, rd_('index.html')))
k = rd_('tools/ktx2_textures.mjs')
if '국립중앙박물관' not in k: a = 'HIGH_QUALITY = /'; assert k.count(a) == 1; wr('tools/ktx2_textures.mjs', k.replace(a, a + '국립중앙박물관|국립한글박물관|'))

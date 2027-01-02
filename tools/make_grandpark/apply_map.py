# 땅 높이 자료(grandpark_ground_data.js)와 도로·장소·정류장·횡단보도를 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import gzip, base64, sys, re
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270336a'; tag = '// [어린이대공원]'
def cm(A_): D_ = np.round(A_ * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B_: base64.b64encode(gzip.compress(np.packbits(B_.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안 ── I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥
bx = SITE.bounds; Q = 1.5; T0, S0 = floor(bx[0]) - 3, floor(bx[1]) - 3; C2, R2 = int((bx[2] + 3 - T0) / Q) + 2, int((bx[3] + 3 - S0) / Q) + 2
px, pz = np.meshgrid(T0 + Q * np.arange(C2), S0 + Q * np.arange(R2)); sh = px.shape; BF = shapely.contains_xy(SITE, px, pz); FL = hgt(px.ravel(), pz.ravel()).reshape(sh); OT = OUT(px.ravel(), pz.ravel()).reshape(sh)
BM = shapely.contains_xy(SITE.buffer(-2.1), px, pz) | (BF & (OT > FL - .6)); rim_ = BF & ~shapely.contains_xy(SITE.buffer(-.75), px, pz); BM &= ~(rim_ & (OT - .45 < FL - .1))
_w = np.where(BF, FL, 999); LO = minimum_filter(_w, 3) - .7; LO = np.where(LO > 900, FL - .7, LO)
# ── 둘레 ── 새 큰길과 부지 바깥 16m. 동쪽 끝(광나루역 쪽)은 원래 지형으로 돌아간다
C_r = 4.; X_0, Z_0, X_1, Z_1 = 6790., -540., 9640., 1730.; nc, nr = int((X_1 - X_0) / C_r) + 1, int((Z_1 - Z_0) / C_r) + 1; gx_, gz_ = np.meshgrid(X_0 + C_r * np.arange(nc), Z_0 + C_r * np.arange(nr)); mx, mz = (gx_ - OX) / S, (gz_ - OZ) / S; p_ = shapely.points(mx, mz)
O, W_ = [a.reshape(nr, nc) for a in outer(mx.ravel(), mz.ravel())]; ds = shapely.distance(SITE, p_); WT = np.maximum(W_, sm(1 - (ds - 3) / 14)); WT = WT * sm((X_1 - gx_) / 160) * sm((gx_ - X_0) / 40) * sm((gz_ - Z_0) / 60) * sm((Z_1 - gz_) / 40); WT[WT < .004] = 0
def ground_at(x, z): j, i = int(round(((z - OZ) / S - S0) / Q)), int(round(((x - OX) / S - T0) / Q)); return float(LO[j, i])
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], o=[X_0, Z_0, C_r, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(np.where(WT > 0, O, 0)), W=cm(WT), edge=[[round(x, 2), round(y, 2)] for x, y in list(SITE.exterior.coords)[:-1]])
t = '// 서울어린이대공원(능동로~천호대로~광나루로) 땅 높이 (tools/make_grandpark/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레(능동로·광나루로·자양로·천호대로) 높이 O와 비중 W\nexport const GRANDPARK_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'grandpark_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'GRANDPARK_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { DDP_GROUND as DP }', f'import {{ GRANDPARK_GROUND as GP }} from "./grandpark_ground_data.js?v={VER}"; // 서울어린이대공원(부지 안쪽 + 능동로·광나루로·자양로·천호대로 둘레)\n'); ins('const INNER_DATA = [', '["어린이대공원", GP], ', True)
    ins('// DDP: 둘레 길 높이', '''// 어린이대공원: 새로 놓은 큰길과 부지 바로 바깥 높이. 멀어지면 원래 지형으로 돌아간다
const [gpx, gpz, gpc, gpcols, gprows] = GP.o;
let GPO = null, GPW = null;
try { if (INNER.some((t) => t.name === "어린이대공원")) [GPO, GPW] = await Promise.all([grid(GP.O, gpcols), grid(GP.W, gpcols)]); } catch (e) { console.warn("[어린이대공원] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); GPO = null; }
const GP_BOX = GPO ? [gpx, gpz, gpx + (gpcols - 1) * gpc, gpz + (gprows - 1) * gpc] : null; // raw
const gpIn = (x, z) => GP_BOX && x > GP_BOX[0] && x < GP_BOX[2] && z > GP_BOX[1] && z < GP_BOX[3];
const gpW = (x, z) => (gpIn(x, z) && !innerAt(x, z) ? bil(GPW, gpcols, gprows, (x - gpx) / gpc, (z - gpz) / gpc) : 0);
const gpWo = (x, z) => (gpIn(x, z) ? bil(GPW, gpcols, gprows, (x - gpx) / gpc, (z - gpz) / gpc) : 0);
const gpO = (x, z) => bil(GPO, gpcols, gprows, (x - gpx) / gpc, (z - gpz) / gpc);
const gpY = (x, z, y, w) => y + (gpO(x, z) - y) * w;
const gpRegion = (x, z) => (gpW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -46000 - Math.round((gpO(x, z) + 60) / 0.6));

''')
    ins('if (!geumbukInside(x, z)) return ', 'gpRegion(x, z) ?? ', True); ins('].filter(Boolean); // 단지별', ', GP_BOX'); ins('const xw = Math.max(', 'gpW(x, z), ', True)
    ins('function hanjinOuterY1(x, z, base) {\n', '  const gp = gpWo(x, z);\n  if (gp > 0) return gpY(x, z, base, gp);\n', True); ins('function hanjinGroundY1(x, z, base) {\n', '  const gp = gpW(x, z);\n  if (gp > 0) return gpY(x, z, base, gp) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n', True)
h = re.sub(r'(grandpark_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L_ = s[i:e].split(nl); KL = [k for k in (fn(l) for l in L_) if k is not None]
    if add and not KL[-1].rstrip().endswith((',', '[')) and '//' not in KL[-1]: KL[-1] += ','
    print(name, len(L_), '→', len(KL), '+', len(add)); s = s[:i] + nl.join(KL + add) + s[e:]
x1, x2 = RAW(X1), RAW(X2); rd = []
for r in ROADS:
    for a, b, c in r.segs: rd.append(f'  {{ a: {pr(a)}, b: {pr(b)}, width: {r.w:g}' + (f', curve: {pr(c)}' if c is not None else '') + f', sidewalk: {r.sw:g}, lanes: {r.lanes} }}, {tag} {r.name}')
rd.append(f'  {{ a: {pr(x2)}, b: [8517.9, 1644.6], width: 34, sidewalk: 6, lanes: 8 }}, {tag} 광나루로(구의사거리 동쪽)'); jx = RAW(XJ); rd.append(f'  {{ a: {pr(jx)}, b: [8863.4, 66.9], width: 26, sidewalk: 6, lanes: 6 }}, {tag} 용마산로 끝')
side = RAW(GN.line.interpolate(GN.line.project(Point(unraw(8300.5, 1626.7)))).coords[0]); rd.append(f'  {{ a: {pr(side)}, b: [8249.2, 1796.3], width: 13, sidewalk: 4, lanes: 2 }}, {tag} 광나루로30길')
R1_ = lambda p: (round(float(p[0]), 1), round(float(p[1]), 1)); fr = lambda a, b: frozenset((R1_(a), R1_(b)))
ch = [(6883.1, 1258.7), (6968.2, 1290.3), (7140.7, 1392.5), (7314.3, 1494.9), (7474.8, 1538.6), (7634.2, 1582), (7793, 1591.9), (7951.7, 1601.8), (8110.4, 1611.6), (8269.2, 1621.5), (8304.8, 1626.8), (8378.6, 1637.8), (8517.9, 1644.6)]
OLD = [*zip(ch, ch[1:]), ((8811.5, 138.8), (8846.9, 172.1)), ((8846.9, 172.1), (8883.3, 206.4)), ((8846.9, 172.1), (8866.3, 117.1)), ((8304.8, 1626.8), (8257.2, 1798)), ((9950, 820), (10950, 1480)), ((6883.1, 1258.7), (6897.6, 1233))]; KS = {fr(*q) for q in OLD}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if tag in l and 'a: [' in l: return None
    if q and fr((float(q[1]), float(q[2])), (float(q[3]), float(q[4]))) in KS: hit.append(l); return None
    return l
s = s.replace('{ a: [9569.3, 998.5]', '{ a: [9569.3, 1006]')   # 동쪽 큰길과 만나는 마디
edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit), '/', len(OLD))
yy = round(-ground_at(OX, OZ), 2); MV = VER; ids = iter(range(8000, 8100)); mdl = lambda n, f, **k: f'  {{ id: {next(ids)}, name: "{n}", floors: 1, type: "{k.get("ty", "기타")}", x: {OX:g}, z: {OZ:g}, y: {yy:g}, noLabel: true, noBox: true, model: "models/place_어린이대공원_{f}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", texShare: "grandpark", ver: "{MV}" }}, {tag}'
lab = lambda n, p, ty='기타': f'  {{ id: {next(ids)}, name: "{n}", floors: 1, type: "{ty}", x: {r1(RAW(L(*p))[0])}, z: {r1(RAW(L(*p))[1])} }}, {tag} 이름표만(모델은 8000~)'
add_ = [mdl(f'어린이대공원 땅 {i}', f'땅{i}', ty='공원') for i in range(1, 7)] + [mdl(f'어린이대공원 숲 {i}', f'숲{i}', ty='공원') for i in range(1, 7)] + [mdl(f'어린이대공원 {n}', n) for n in ('정문', '상상나라', '꿈마루', '숲속의무대', '식물원', '팔각당', '동물원', '놀이동산', '후문', '남쪽시설', '어린이회관', '학교', '간판')]
LB = [('서울어린이대공원 정문', (522, 1228)), ('음악분수', FTN), ('서울상상나라', Z1((410, 440))[0]), ('광나루안전체험관', Z1((330, 300))[0]), ('꿈마루', Z1((710, 760))[0]), ('숲속의무대', Z1((828, 850))[0]), ('어린이대공원 식물원', B((166, 620))[0]), ('팔각당', (1615, 1112)), ('열대동물관', B((280, 478))[0]), ('원숭이마을', B((392, 627))[0]), ('맹수마을', B((536, 616))[0]), ('바다동물관', D((495, 180))[0]), ('어린이대공원 놀이동산', Z2((510, 330))[0]), ('어린이대공원 후문', Z2((1014, 352))[0]), ('어린이대공원 아트센터', D((315, 255))[0]), ('어린이대공원 축구장', Z4((701, 184))[0]), ('육영재단 어린이회관', C((856, 222))[0]), ('1975씨어터', C((588, 272))[0]), ('본다빈치뮤지엄', A((492, 752))[0]), ('유니버설아트센터', G((160, 168))[0]), ('선화예술중학교', G((116, 320))[0]), ('경복초등학교', G((-18, 362))[0]), ('어린이대공원 구의문', Z4((694, 548))[0]), ('꿈틀꿈틀정원놀이터', Z3((950, 130))[0])]
add_ += [lab(n, p) for n, p in LB]
def exit_(name, no, line, p, deg, model, r=None):   # r: 그 길 보도 위(공원 쪽)에 세운다
    x, z = RAW(L(*p)) if r is None else kerb(r, p, 4.6); return f'  {{ id: {next(ids)}, name: "{name}역", floors: 1, type: "지하철역", x: {r1(x)}, z: {r1(z)}, model: "models/{model}.glb", rotationDeg: {deg:g}, station: "{name}", line: "{line}", exitNo: {no} }}, {tag} {no}번 출구'
add_ += [exit_(*q) for q in EXITS]
IDS = {int(re.search(r'id: (\d+)', l)[1]) for l in add_}; RS = [r for r in ROADS if r not in (CE, CE2)]
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l and 'id: ' in l: return None
    if q and int(q[1]) in IDS:
        if '어린이대공원' in l or any(f'name: "{q[2]}"' in a for a in add_): return None
        raise SystemExit('번호 겹침: ' + l[:120])
    if 'type: "버스정류장"' not in l: return l
    c = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); p = np.array(unraw(float(c[1]), float(c[2]))); k = min(RS, key=lambda r: r.line.distance(Point(p)))
    if k.line.distance(Point(p)) > 26 or not 6 < k.line.project(Point(p)) < k.L - 6: return l
    d = float(np.clip(k.line.project(Point(p)), 32, k.L - 32)); a, e = [np.array(k.line.interpolate(d + v).coords[0]) for v in (-.5, .5)]; g = (a + e) / 2; n = np.array((e[1] - a[1], a[0] - e[0])); n /= np.hypot(*n); od = float(re.search(r'rotationDeg: ([-\d.]+)', l)[1]); old = radians(od); n = n if n @ np.array((-sin(old), -cos(old))) > 0 else -n; u = RAW(g + n * (k.w / 2 + 3.6) / S); an = degrees(atan2(-n[0], -n[1]))
    print('정류장', re.search(r'stopId: "(\w+)"', l)[1], k.name, (c[1], c[2], od), '→', R1_(u), round(an, 1)); l = l.replace(c[0], f'x: {r1(u[0])}, z: {r1(u[1])}', 1); return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {r1(an)}', l)
edit('PLACES', pf, add_); ring = lambda g, t_=.8: '[' + ', '.join(pr(RAW(v)) for v in list(Polygon(g.exterior).simplify(t_).exterior.coords)[:-1]) + ']'
edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "어린이대공원(자동 채움 비움)", style: "empty", pts: {ring(SITE)} }}, {tag}'])
edit('PARKS', lambda l: None if tag in l else l, [f'  {{ id: 8090, name: "서울어린이대공원", noPaint: true, pts: {ring(big(PARKLINE.intersection(SITE)), 2)} }}, {tag}'])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([SITE.buffer(1)] + [r.line.buffer(r.half) for r in ROADS]); T2_ = [t_ for t_ in T9 if not no.contains(Point(unraw(*t_[:2])))]; print('나무', len(T9), len(T2_)); s = s[:m_.start(1)] + (json.dumps(T2_) if len(T9) != len(T2_) else m_[1]) + s[m_.end(1):]
CW = [(ND, (366, 1278), '정문 앞'), (ND, (614, 634), '능동 CU 앞'), (GN, (556, 1900), '1975씨어터 앞'), (GN, (972, 2066), '어린이회관 입구'), (GN, (1638, 2142), '아트센터 남쪽'), (CH, (2826, 516), '아차산역 북쪽'), (CH, (2946, 772), '아차산역 남쪽'), (JY, (2780, 1420), '자양로 세븐일레븐 앞')]
cw = []
for r, p, n in CW: q = RAW(r.line.interpolate(r.line.project(Point(L(*p)))).coords[0]); cw.append(f'  {{ x: {r1(q[0])}, z: {r1(q[1])} }}, {tag} {n}')
ck = [re.match(r'\s*\{ x: [-\d.]+, z: [-\d.]+', l)[0].strip() for l in cw]; edit('CROSSWALKS', lambda l: None if tag in l or any(c in l for c in ck) else l, cw); open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 관람객이 걷는 길 ──
from walks import walks
g_ = open(ROOT + 'glb_walks.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in g_ else '\n'; g_ = re.sub(r'  // \[어린이대공원 시작\].*?// \[어린이대공원 끝\]\r?\n', '', g_, flags=re.S); a = 'export const GLB_WALKS = {' + n2; assert g_.count(a) == 1
open(ROOT + 'glb_walks.js', 'w', encoding='utf8', newline='').write(g_.replace(a, a + n2.join(['  // [어린이대공원 시작]', '  "place_어린이대공원_땅5.glb": ['] + ['    ' + json.dumps(w, ensure_ascii=False, separators=(',', ':')) + ',' for w in walks()] + ['  ],', '  // [어린이대공원 끝]']) + n2))
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); f = re.sub(r'((?:map_data|hanjin_ground|glb_walks)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
if '|어린이대공원' not in f: a = '신라호텔|국립극장|'; assert f.count(a) == 1; f = f.replace(a, a + '어린이대공원|')
F['neighborhood3d.js'] = f; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]
# 워커힐 둘레(천호대로 동쪽·아차산로 일대)의 브이월드 자리를 다시 입힌다. 빼면 옛 길이 되살아난다
import subprocess; subprocess.run([sys.executable, ROOT + 'tools/make_walkerhill/apply_east.py'], check=True)

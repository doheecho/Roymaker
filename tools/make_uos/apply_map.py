# 땅 높이(uos_ground_data.js)·정문 앞 길·장소·공원·차 길·행인 길을 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py 버전 출력폴더
import re, gzip, base64, subprocess
import blds
from campus import *
from scipy.ndimage import minimum_filter
VER, OUT = sys.argv[1], sys.argv[2]; tag = '// [시립대]'; HY = lambda v: np.asarray(v) * S + OY; raw = lambda p: (p[0] * S + OX, p[1] * S + OZ); back = lambda p: ((p[0] - OX) / S, (p[1] - OZ) / S)
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안: I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥 ──
b = SITE.bounds; Q = 1.; T0, S0 = floor(b[0]) - 2, floor(b[1]) - 2; C2, R2 = int((b[2] + 2 - T0) / Q) + 2, int((b[3] + 2 - S0) / Q) + 2; lx, lz = np.meshgrid(T0 + Q * np.arange(C2), S0 + Q * np.arange(R2)); BF = shapely.contains_xy(SITE, lx, lz)
FL = map_coordinates(G3, [(lz - GZ0) / GS, (lx - GX0) / GS], order=1, mode='nearest')
for n, g, f, _ in PADS: k = shapely.contains_xy(g, lx, lz); FL[k] = [f(x, z) for x, z in zip(lx[k], lz[k])]
FL[shapely.contains_xy(ASPH, lx, lz)] -= CRB; LW = FL.copy(); FL[shapely.contains_xy(POND, lx, lz)] = 8.6; LW[shapely.contains_xy(POND.buffer(.6), lx, lz)] = 7.9
rim = BF & ~shapely.contains_xy(SITE.buffer(-.9), lx, lz); BM = BF & ~rim; LO = minimum_filter(np.where(BF, LW, 999.), 3) - .55; LO = np.where(LO > 900, LW - .55, LO)
# ── 둘레: 부지 가장자리 높이에서 16 m에 걸쳐 원래 지형으로 ──
FD = 16.; C_ = 3.; bb = SITE.buffer(FD + 3).bounds; ox, oz = floor(bb[0] * S + OX), floor(bb[1] * S + OZ); nc, nr = int((bb[2] * S + OX - ox) / C_) + 3, int((bb[3] * S + OZ - oz) / C_) + 3; gx_, gz_ = np.meshgrid(ox + C_ * np.arange(nc), oz + C_ * np.arange(nr)); px_, pz_ = (gx_ - OX) / S, (gz_ - OZ) / S; WT = sst((FD - shapely.distance(SITE, shapely.points(px_, pz_))) / 13); O_ = HY(map_coordinates(G3, [(pz_ - GZ0) / GS, (px_ - GX0) / GS], order=1, mode='nearest') - .1)
def ground_at(x, z): return float(HY(LO[int(round((z - S0) / Q)), int(round((x - T0) / Q))])) if SITE.contains(Point(x, z)) else None
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], o=[ox, oz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(HY(LO)), J=cm(HY(FL) - .03), O=cm(O_), W=cm(WT), edge=[[round(x, 2), round(y, 2)] for x, y in list(SITE.exterior.coords)[:-1]])
t = '// 서울시립대학교 땅 높이 (tools/make_uos/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 높이 O와 비중 W\nexport const UOS_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'uos_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'UOS_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { LOTTETOWER_GROUND as LT }', f'import {{ UOS_GROUND as UO }} from "./uos_ground_data.js?v={VER}"; // 서울시립대학교\n'); ins('const INNER_DATA = [', '["서울시립대", UO], ', True)
    ins('// 잠실 롯데월드타워: 올림픽로', '''// 서울시립대학교: 부지 둘레 높이. 멀어지면 원래 지형으로 돌아간다
const [uox, uoz, uoc, uocols, uorows] = UO.o;
let UOO = null, UOW = null;
try { if (INNER.some((t) => t.name === "서울시립대")) [UOO, UOW] = await Promise.all([grid(UO.O, uocols), grid(UO.W, uocols)]); } catch (e) { console.warn("[서울시립대] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); UOO = null; }
const UO_BOX = UOO ? [uox, uoz, uox + (uocols - 1) * uoc, uoz + (uorows - 1) * uoc] : null; // raw
const uoIn = (x, z) => UO_BOX && x > UO_BOX[0] && x < UO_BOX[2] && z > UO_BOX[1] && z < UO_BOX[3];
const uoWo = (x, z) => (uoIn(x, z) ? bil(UOW, uocols, uorows, (x - uox) / uoc, (z - uoz) / uoc) : 0);
const uoW = (x, z) => (uoIn(x, z) && !innerAt(x, z) ? uoWo(x, z) : 0);
const uoO = (x, z) => bil(UOO, uocols, uorows, (x - uox) / uoc, (z - uoz) / uoc);
const uoY = (x, z, y, w) => y + (uoO(x, z) - y) * w;
const uoRegion = (x, z) => (uoW(x, z) <= 0.02 || innerAt(x, z) ? null : -42000 - Math.round((uoO(x, z) + 60) / 0.6));

''')
    ins('ltRegion(x, z) ?? ', 'uoRegion(x, z) ?? ', True); ins(', LT_BOX', ', UO_BOX', True); ins('ltW(x, z), ', 'uoW(x, z), ', True)
    ins('  const lt = ltWo(x, z);\n', '  const uo = uoWo(x, z);\n  if (uo > 0) return uoY(x, z, base, uo);\n'); ins('  const lt = ltW(x, z);\n', '  const uo = uoW(x, z);\n  if (uo > 0) return uoY(x, z, base, uo) - (outlineAt(x, z) ? 0.1 : 0);\n')
    open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'; P_ = lambda p: pr(raw(p))
def edit(name, add, fn=lambda l: l):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (None if tag in l else fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
GATE = (-352.2, 31.2); NODE = back((4045.1, -5023.5)); SP = [NODE, (-446, 31), (-424, 20.5), (-390, 20), (-373, 24), GATE]
edit('ROAD_SEGMENTS', [f'  {{ a: {P_(a)}, b: {P_(c)}, width: 18, sidewalk: 5, lanes: 2 }}, {tag} 정문 앞 길' for a, c in zip(SP, SP[1:])]); assert pr((4045.1, -5023.5)) in s
org = json.load(open(f'{OUT}/org.json')); ID = 8200; M_N = []; IDS = set(range(ID, ID + 80))
M_N = [(f'서울시립대_{n}', tuple(org[f'서울시립대_{n}'])) for n in ('땅서', '땅가운데', '땅동', '운동장', '시설', '나무서', '나무가운데', '나무동')]
M_N += [(f'서울시립대_{n}', tuple(org[f'서울시립대_{n}'])) for n in blds.ALL.values()] + [('서울시립대_간판', (0, 0))]; add = []
for k, (n, p) in enumerate(M_N): x, z = raw(p); g = ground_at(*p); add.append(f'  {{ id: {ID + k}, name: "{n.replace("_", " ")} 모델", floors: 1, type: "기타", x: {x:.2f}, z: {z:.2f}, y: {OY - g:.2f}, noLabel: true, noBox: true, model: "models/place_{n}.glb", ver: "{VER[-5:]}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", texShare: "uos" }}, {tag}')
LAB = [('서울시립대학교', (-312, 30), '학교', 1)] + [(nm, tuple(org[f'서울시립대_{nm}']), ty, fl) for nm, ty, fl in (('100주년기념관', '기타', 5), ('조형관', '학교', 7), ('미래관', '학교', 10), ('대학본부', '학교', 8), ('과학기술관', '학교', 6), ('시대융합관', '학교', 5), ('제2공학관', '학교', 4), ('배봉관', '학교', 3), ('창공관', '학교', 4), ('언무관', '학교', 4), ('중앙도서관', '도서관', 4), ('생활관', '숙박', 6), ('국제도시과학대학원', '학교', 4), ('인문학관', '학교', 4), ('학생회관', '학교', 3), ('대강당', '기타', 1), ('21세기관', '학교', 8), ('건설공학관', '학교', 3), ('자연과학관', '학교', 7), ('미디어관', '학교', 3), ('정보기술관', '학교', 6), ('음악관', '학교', 3), ('전농관', '학교', 3), ('법학관', '학교', 6))] + [('경농관', (-192, 99), '기타', 1), ('서울시립대 박물관', (-164, 76), '박물관', 1), ('자작마루', (-98, 106), '기타', 1), ('웰니스센터', (-205, 152), '체육관', 2), ('서울시립대 대운동장', (-191, -178), '기타', 1), ('서울시립대 하늘못', (262, -4), '공원', 1)]
SHIFT = {'생활관': '서울시립대 생활관', '학생회관': '서울시립대 학생회관', '대학본부': '서울시립대 대학본부', '중앙도서관': '서울시립대 중앙도서관', '대강당': '서울시립대 대강당'}
LB = ID + 40
for k, (n, p, ty, fl) in enumerate(LAB): x, z = raw(p); add.append(f'  {{ id: {LB + k}, name: "{SHIFT.get(n, n)}", floors: {fl}, type: "{ty}", x: {r1(x)}, z: {r1(z)}{", noBox: true" if ty == "공원" else ""} }}, {tag} 이름표만(모델은 {ID}~{ID + len(M_N) - 1})')
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if q and int(q[1]) in IDS: raise SystemExit('번호 겹침: ' + l[:120])
    return l
edit('PLACES', add, pf); rg = lambda g, t=.6: '[' + ', '.join(P_(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
pk = U([O(224705739), O(1213960450), POND.buffer(4), STAGE, AFAN]).buffer(5).buffer(-5).difference(ASPH.buffer(.5)).difference(BLD.buffer(1)); pk = max(geoms(pk), key=lambda g: g.area)
edit('PARKS', [f'  {{ id: {ID + 75}, name: "서울시립대 하늘못", noPaint: true, noBike: true, pts: {rg(pk)} }}, {tag}']); edit('FILL_ZONES', [f'  {{ name: "서울시립대학교", style: "empty", pts: {rg(SITE)} }}, {tag}'])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); nog = U([SITE.buffer(1), LineString(SP).buffer(9)]); T2 = [q for q in T9 if not nog.contains(Point(back(q[:2])))]; print('나무', len(T9), len(T2)); s = s[:m_.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m_[1]) + s[m_.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 교내를 한 바퀴 도는 차(정문 → 법학관 → 정보기술관 → 하늘못 → 본부 → 정문) ──
W = lambda i, r=False: L_(i)[::-1] if r else L_(i)
loop = W(183521111)[6:] + W(1270741582) + [(-311, 46), (-304, 50)] + W(224705979) + W(1216407056) + W(1216407045) + [(-126, -58)] + W(495453591, True)[1:] + [(-247, 11)] + W(1270741266) + [(-292, 27), (-302, 26.5), (-311, 30)]
loop = [tuple(p) for p in np.array(loop)[np.r_[True, np.hypot(*np.diff(np.array(loop), axis=0).T) > .6]]]; lp = np.array(resample(smoothline(loop, 1), 5)); d = np.gradient(lp, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; lp = lp + np.c_[-d[:, 1], d[:, 0]] * np.array([.3 if LineString(RING2).distance(Point(q)) < 2 else 1.6 for q in lp])[:, None]; lane = [GATE] + [tuple(p) for p in lp if dist(p, GATE) > 3] + [GATE]
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(n2) if 'town: "uos"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];')); L[e:e] = ['  { town: "uos", pts: [' + ', '.join(P_(p) for p in lane) + '] },']; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(n2.join(L))
# ── 행인 길 ──
WK = [('정문~중앙로', 4, [(-340, 24), (-300, 20), (-286, 24), (-262, 14), (-236, 3), (-200, -17), (-168, -35), (-130, -53)] and [(-284, 38), (-262, 21), (-236, 9.5), (-190, -13.5), (-150, -35.5), (-118, -47)]), ('중앙로', 6, [(-118, -47), (-60, -47), (-33, -43.5), (40, -42), (120, -42), (196, -43.5), (216, -44)]), ('정문 광장', 5, [(-284, 38), (-250, 48), (-240, 65), (-200, 66), (-140, 66), (-100, 68), (-78, 71)]), ('학생회관 앞', 6, [(42, -42), (42, -10), (42, 44), (42, 76), (42, 108)]), ('대강당 뒤', 4, [(42, 44), (89, 44.5), (150, 47.5), (210, 51.5)]), ('인문학관 옆', 4, [(155, -40), (152, -5), (149.5, 47), (134, 92), (124, 120)]), ('미래관 앞', 4, [(-188, -14), (-180, -46), (-160, -56), (-142, -50)]), ('도서관 앞', 3, [(290, -62), (288, -84), (262, -94), (254, -104)]), ('운동장', 4, [(-226, -108), (-180, -108), (-146, -112)]), ('경농관 마당', 3, [(-240, 65), (-244, 84), (-246, 112), (-190, 110), (-134, 110), (-128, 92), (-132, 68)])]
def wk(P): return [[round(x, 2), round(H(x, z), 2), round(z, 2)] for x, z in resample(P, 6)]
g = open(ROOT + 'glb_walks.js', encoding='utf8', newline='').read(); g = re.sub(r'  // \[서울시립대 시작\].*?// \[서울시립대 끝\]\r?\n', '', g, flags=re.S); a = 'export const GLB_WALKS = {\n' if 'export const GLB_WALKS = {\n' in g else 'export const GLB_WALKS = {\r\n'; assert a in g
g = g.replace(a, a + '  // [서울시립대 시작]\n  "place_서울시립대_시설.glb": [\n' + ',\n'.join('    ' + json.dumps(dict(name=n, kind='plaza', w=w, pts=wk(P)), ensure_ascii=False, separators=(',', ':')) for n, w, P in WK) + '\n  ],\n  // [서울시립대 끝]\n'); open(ROOT + 'glb_walks.js', 'w', encoding='utf8', newline='').write(g)
F_ = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('neighborhood3d.js', 'tools/ktx2_textures.mjs')}; f = F_['neighborhood3d.js']
if '"uos"' not in f: a = '"lottetower", "museum"'; assert f.count(a) == 1; f = f.replace(a, '"lottetower", "uos", "museum"')
if '|서울시립대|' not in f: a = '|롯데월드타워|'; assert f.count(a) == 1; f = f.replace(a, '|서울시립대|롯데월드타워|')
if f' {ID}: ' not in f: a = '4661: 650, '; assert f.count(a) == 1; f = f.replace(a, f'{ID}: 470, {ID + 1}: 470, {ID + 2}: 470, {ID + 3}: 400, {ID + 4}: 750, ' + a)     # 시립대 바닥은 건물보다 멀리서부터 깔려 있게
F_['neighborhood3d.js'] = f; k = F_['tools/ktx2_textures.mjs']
if '서울시립대' not in k: assert k.count('|롯데월드타워|') == 1; k = k.replace('|롯데월드타워|', '|롯데월드타워|서울시립대|')
F_['tools/ktx2_textures.mjs'] = k; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F_.items()]
T_ = open(ROOT + 'data/world3d_triggers.json', encoding='utf8', newline='').read()                 # 다른 줄 꼴을 건드리지 않게 글로 끼워 넣는다
if 'park_uos_pond' not in T_:
    m = list(re.finditer(r'\n([ \t]*)\{[^{}]*"park_buramsan_[^{}]*\}', T_))[-1]; T_ = T_[:m.end()] + f',\n{m[1]}' + json.dumps(dict(kind='park', id='park_uos_pond', name='서울시립대 하늘못', place3dId=LB + len(LAB) - 1, radiusRaw=40), ensure_ascii=False) + T_[m.end():]; json.loads(T_); open(ROOT + 'data/world3d_triggers.json', 'w', encoding='utf8', newline='').write(T_)
subprocess.run([sys.executable, ROOT + 'tools/warp_vworld/bump.py', VER, 'HEAD'], check=True)

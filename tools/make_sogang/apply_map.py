# 서강대: 땅 높이 자료(sogang_ground_data.js)·장소·도로·채움·사람 길을 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py 버전
import gzip, base64, sys, re, subprocess; from layout import *; from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270426a'; tag = '// [서강대]'; ID = 6400
def cm(A_, q=2): D = np.round(A_ * 100 / q).astype(np.int32) * q; D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda b: base64.b64encode(gzip.compress(np.packbits(b.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode(); HY = lambda v: np.asarray(v) * S + OY
b = SITE.bounds; Q = 1.; T0, S0 = floor(b[0]) - 2, floor(b[1]) - 2; C2, R2 = int(b[2] + 2 - T0) + 2, int(b[3] + 2 - S0) + 2; lx, lz = np.meshgrid(T0 + Q * np.arange(C2), S0 + Q * np.arange(R2)); BF = shapely.contains_xy(SITE, lx, lz); m = shapely.contains_xy(SITE.buffer(6), lx, lz)
NT = HY(nat(lx, lz)); FL = HY(TF(lx, lz)); dp = np.where(BF, shapely.distance(SITE.exterior, shapely.points(lx, lz)), 0)
E_ = Ar['타원'].buffer(1.5); k = shapely.contains_xy(E_, lx, lz); FL[k] = HY(tf(*c_(Ar['타원'])) - 4.8)      # 타원 안은 지하로 파였다
BM = BF & ((dp > 3.2) | (NT > FL - .6)) & ~(BF & (dp < 1.1) & (NT < FL - .1)); w = np.where(BF, FL, 999.); LO = np.where(dp > 7, minimum_filter(w, 7), minimum_filter(w, 5)); LO = np.where(LO > 900, FL, LO) - .6 - 1.2 * np.clip((dp - 4) / 8, 0, 1); LOr = np.round(LO * 50) / 50
def ground_at(x, z):                                          # 게임이 그 자리에서 읽는 땅 높이(raw)
    lx_, lz_ = (x - OX) / S, (z - OZ) / S
    if not BM[int(round(lz_ - S0)), int(round(lx_ - T0))]: return float(HY(nat([lx_], [lz_])[0]))
    u, v = lx_ - T0, lz_ - S0; c, r = int(u), int(v); p, q = u - c, v - r; return float((LOr[r, c] * (1 - p) + LOr[r, c + 1] * p) * (1 - q) + (LOr[r + 1, c] * (1 - p) + LOr[r + 1, c + 1] * p) * q)
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(np.where(m, LO, 0)), J=cm(np.where(m, FL - .45, 0)), edge=[[round(x, 2), round(z, 2)] for x, z in list(SITE.exterior.coords)[:-1]])
t = '// 서강대학교 땅 높이 (tools/make_sogang/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. edge: 부지 둘레\nexport const SOGANG_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'sogang_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
rd_ = lambda n: open(ROOT + n, encoding='utf8', newline='').read()
def wr(n, s): open(ROOT + n, 'w', encoding='utf8', newline='').write(s)
h = rd_('hanjin_ground.js')
if 'SOGANG_GROUND' not in h:
    for a, new, aft in (('import { LOTTETOWER_GROUND as LT }', f'import {{ SOGANG_GROUND }} from "./sogang_ground_data.js?v={VER}"; // 서강대학교(부지 안쪽만)\n', 0), ('const INNER_DATA = [', '["서강대학교", SOGANG_GROUND], ', 1)): assert h.count(a) == 1, a; h = h.replace(a, a + new if aft else new + a)
    wr('hanjin_ground.js', h)
s = rd_('map_data.js'); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'; P_ = lambda p: pr((p[0] * S + OX, p[1] * S + OZ))
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
NL = {'곤자가국제학사A동', '로욜라도서관2관', '로욜라도서관3관', '예수회공동체'}      # 이름표가 겹치지 않게
BD, LD, SC = [json.load(open(os.path.join(HERE, n), encoding='utf8')) for n in ('places.json', 'land.json', 'sign_c.json')]; add = []; CEN = {}
def pl(i, name, f, c, fl, ex): x, z = round(c[0] * S + OX, 1), round(c[1] * S + OZ, 1); return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "기타", x: {x:g}, z: {z:g}, y: {round(OY - ground_at(x, z), 2):g}, {ex}model: "models/place_서강대_{f}.glb", ver: "{VER[-4:]}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
fix = lambda c: ((round(c[0] * S + OX, 1) - OX) / S, (round(c[1] * S + OZ, 1) - OZ) / S)
for i, (n, d) in enumerate(LD.items()): add.append(pl(ID + i, d['title'], n, d['c'], 1, 'noLabel: true, noBox: true, ')); CEN[n] = fix(d['c'])
add.append(pl(ID + 9, '서강대 간판', '간판', SC['c'], 1, 'noLabel: true, noBox: true, '))
for i, (n, d) in enumerate(BD.items()): add.append(pl(ID + 10 + i, d['title'], n, d['c'], d['fl'], ('noLabel: true, ' if n in NL else '') + 'noBox: true, texShare: "서강대", '))
lab = lambda i, n, p: f'  {{ id: {i}, name: "{n}", floors: 1, type: "기타", x: {r1(p[0] * S + OX)}, z: {r1(p[1] * S + OZ)} }}, {tag} 이름표만'
add += [lab(ID + 50, '서강대학교', ll(-1900, 1520)), lab(ID + 51, '알바트로스탑', ll(-1414, 1452)), lab(ID + 52, '서강대 청년광장', c_(Ar['청년광장'])), lab(ID + 53, '서강대 대운동장', ll(1200, 600)), lab(ID + 54, '서강대 후문', ll(4050, 800)), lab(ID + 55, '노고산', ll(2200, 3000))]
ids = set(range(ID, ID + 60))
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if not q or int(q[1]) not in ids: return l
    if tag not in l: raise SystemExit('번호 겹침: ' + l[:120])
# 백범로(대흥역 ~ 신촌 쪽 갈림길): 실제 폭(약 22m)으로 넓히고, 길 안에 들어온 정류장은 길가로 물린다
WB = LineString([(-11329.4, 1156), (-11607.4, 997.5), (-11682.3, 949.9), (-11745.3, 898.3), (-11785.4, 846.3), (-11882.3, 642.2), (-11912.1, 558.5), (-11948.4, 426.7), (-11966.4, 339.7), (-12017.6, -50.7)])
def pf2(l):
    l = pf(l)
    if l and 'type: "버스정류장"' in l and '중앙차로' not in l:
        q = re.search(r'x: (-?[\d.]+), z: (-?[\d.]+)', l); p = Point(float(q[1]), float(q[2])); d = WB.distance(p)
        if d < 19.2 and 60 < WB.project(p) < WB.length - 30: c = WB.interpolate(WB.project(p)); k = 20.2 / max(d, .1); l = l.replace(q[0], f'x: {r1(c.x + (p.x - c.x) * k)}, z: {r1(c.y + (p.y - c.y) * k)}'); print('정류장', l.split('stopId')[1][:9], f'{d:.1f} → 20.2')
    return l
edit('PLACES', pf2, add)
SG = [(x * S + OX, z * S + OZ) for x, z in SGD]; pj = lambda l, p: l.interpolate(l.project(Point(p))).coords[0]; DHr = LineString([(-10957.1, 495.1), (-10999, 563.4), (-11043.3, 734.8), (-11066.5, 772)]); SG[0], SG[-1] = pj(WB, SG[0]), pj(DHr, SG[-1])
rows = [f'  {{ a: {pr(a)}, b: {pr(c)}, width: {SGW:g}, sidewalk: {SGS:g}, lanes: 2 }}, {tag} 서강대길' for a, c in zip(SG, SG[1:])]
def rf(l):
    if tag in l: return None
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\], width: 19, sidewalk: 5, lanes: 4 \}, // \[주요도로\] 백범로', l)
    return l.replace('width: 19, sidewalk: 5, lanes: 4', 'width: 34, sidewalk: 6, lanes: 6') if q and all(WB.distance(Point(float(q[i]), float(q[i + 1]))) < 1 for i in (1, 3)) else l
edit('ROAD_SEGMENTS', rf, rows); no = lambda l: None if tag in l else l; rg = lambda g, t=.6: '[' + ', '.join(P_(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
edit('FILL_ZONES', no, [f'  {{ name: "서강대학교", style: "empty", pts: {rg(SITE)} }}, {tag}'])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); ng = SITE.buffer(1); T2 = [q for q in T9 if not ng.contains(Point((q[0] - OX) / S, (q[1] - OZ) / S))]; print('나무', len(T9), len(T2)); s = s[:m_.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m_[1]) + s[m_.end(1):]; wr('map_data.js', s)
# 사람이 다니는 길
off = CEN['시설']; W = []
def walk(n, P, w): l = LineString(P); Q = [l.interpolate(v).coords[0] for v in np.linspace(0, l.length, max(2, round(l.length / 8)) + 1)]; W.append(f'    {{ name: "{n}", kind: "plaza", w: {w:g}, pts: [' + ','.join(f'[{x - off[0]:.2f},{tf(x, z) + .1:.2f},{z - off[1]:.2f}]' for x, z in Q) + '] },')
sd = lambda n, d: list(rd[n].parallel_offset(rw[n] / 2 + d, 'right' if d > 0 else 'left').coords) if 0 else [tuple(p) for p in np.array(shapely.offset_curve(rd[n], (rw[n] / 2 + abs(d)) * (1 if d > 0 else -1)).coords)]
walk('정문남길 보도', sd('정문남길', 1.3), 2); walk('정문북길 보도', sd('정문북길', 1.2), 2); walk('후문길 보도', sd('후문길', -1.3)[3:], 2); walk('도서관길', rd['도서관길'].coords, 3); walk('메리홀뒤 보도', sd('메리홀뒤', -.9)[8:], 1.6); walk('다산관 앞', [ll(2071, 1313), ll(2400, 1517), ll(2694, 1653), ll(2960, 1790)], 3)
for a, c in (((2140, 640), (2640, 800)), ((2230, 900), (2560, 1020))): walk('세모광장', [ll(*a), ll(*c)], 3)
g = rd_('glb_walks.js'); g = re.sub(r'  // \[서강대 시작\].*?// \[서강대 끝\]\r?\n', '', g, flags=re.S); a = 'export const GLB_WALKS = {\n'; assert g.count(a) == 1; g = g.replace(a, a + '  // [서강대 시작]\n  "place_서강대_시설.glb": [\n' + '\n'.join(W) + '\n  ],\n  // [서강대 끝]\n'); wr('glb_walks.js', g)
f = rd_('neighborhood3d.js')
if '|서강대_|' not in f: a = '|롯데월드타워|롯데월드몰|강동역앞|'; assert f.count(a) == 1; f = f.replace(a, '|롯데월드타워|롯데월드몰|서강대_|강동역앞|'); wr('neighborhood3d.js', f)
if f'{ID}: 700' not in f: a = ', 5250: 1550, '; assert f.count(a) == 1; f = f.replace(a, a + ''.join(f'{ID + i}: 700, ' for i in range(8)))      # 땅·나무는 학교 어디서나 보이게
wr('neighborhood3d.js', f)
k = rd_('tools/ktx2_textures.mjs')
if '서강대_' not in k: a = '|강동역앞_|'; assert k.count(a) == 1; wr('tools/ktx2_textures.mjs', k.replace(a, '|강동역앞_|서강대_|'))
subprocess.run([sys.executable, ROOT + 'tools/warp_vworld/bump.py', VER, 'HEAD'], check=True)

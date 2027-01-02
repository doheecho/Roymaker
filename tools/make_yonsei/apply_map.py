# 땅 자료·도로·장소·정류장을 게임에 넣는다: python3 apply_map.py 버전   다시 돌려도 된다([연세대] 줄을 새로 쓴다)
import sys, re, gzip, base64
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1]; GV = sys.argv[2] if len(sys.argv) > 2 else 'a1'; TAG = '// [연세대]'; ID0 = 6000
r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda b: base64.b64encode(gzip.compress(np.packbits(b.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
SR_ = shapely.transform(SITE, lambda a: np.array([D(*p) for p in a])); X = lambda x: (x - OX) / S; Z = lambda z: (z - OZ) / S
bx = SR_.bounds; Q = 1.8; T0, S0 = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2; C2, R2 = int((X(bx[2]) + 2 - T0) / Q) + 1, int((Z(bx[3]) + 2 - S0) / Q) + 1
px_, pz_ = np.meshgrid((T0 + Q * np.arange(C2)) * S + OX, (S0 + Q * np.arange(R2)) * S + OZ); sh = px_.shape; BF = shapely.contains_xy(SR_, px_, pz_); FL = walk_h(px_.ravel(), pz_.ravel()).reshape(sh) + .08
OT = nat(px_.ravel(), pz_.ravel()).reshape(sh); BM = shapely.contains_xy(SR_.buffer(-2.5), px_, pz_) | (BF & (OT > FL - .6))
GR = base_h(px_.ravel(), pz_.ravel()).reshape(sh); LO = minimum_filter(np.where(BF, GR, 99), 5) - .9; LO = np.where(LO > 50, GR - .9, LO)
def lowat(x, z): return float(LO[int(round((Z(z) - S0) / Q)), int(round((X(x) - T0) / Q))])
ring = [[round(X(x), 2), round(Z(y), 2)] for x, y in list(SR_.exterior.coords)[:-1]]
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=ring, rings=[])
t = '// 연세대 신촌캠퍼스 땅 높이 (tools/make_yonsei/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\nexport const YONSEI_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'yonsei_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024, sh)
rd_ = lambda f: open(ROOT + f, encoding='utf8', newline='').read()
def wr_(f, s): open(ROOT + f, 'w', encoding='utf8', newline='').write(s)
h = rd_('hanjin_ground.js'); nl = '\r\n' if '\r\n' in h else '\n'
if 'YONSEI_GROUND' not in h: a = 'import { MUHAK_GROUND as MH }'; assert h.count(a) == 1 and h.count('const INNER_DATA = [') == 1; h = h.replace(a, f'import {{ YONSEI_GROUND }} from "./yonsei_ground_data.js?v={VER}"; // 연세대 신촌캠퍼스·세브란스(부지 안쪽만){nl}' + a).replace('const INNER_DATA = [', 'const INNER_DATA = [["연세대", YONSEI_GROUND], ')
wr_('hanjin_ground.js', re.sub(r'yonsei_ground_data\.js\?v=\w+', f'yonsei_ground_data.js?v={VER}', h))
n3 = rd_('neighborhood3d.js')
if '|연세대|' not in n3: a = '|국립극장|'; assert n3.count(a) == 1; n3 = n3.replace(a, a + '연세대|')
n3 = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, n3); wr_('neighborhood3d.js', n3); wr_('index.html', re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, rd_('index.html')))
# ── map_data.js ──
s = rd_('map_data.js'); nl = '\r\n' if '\r\n' in s else '\n'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); K = [k for k in (fn(l) for l in s[i:e].split(nl)) if k is not None]
    if add and not K[-1].split('//')[0].rstrip().endswith((',', '[')): q = K[-1].split('//', 1); K[-1] = q[0].rstrip() + ',' + (' //' + q[1] if len(q) > 1 else '')
    print(name, len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
# 성산로(연희동 ~ 이대 앞): 실제 폭(왕복 8차로 + 중앙버스차로)으로 넓힌다
W_, SW = 56, 6; MAIN = []
def road(l):
    if TAG in l: return None
    q = re.search(r'a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\], width: ([\d.]+)', l)
    if not q or '중앙로' not in l: return l
    v = [float(t) for t in q.groups()]; c = ((v[0] + v[2]) / 2, (v[1] + v[3]) / 2)
    if not (-12900 < v[0] < -10900 and -12900 < v[2] < -10900 and -1660 < c[1] < -940) or v[4] not in (26, W_): return l
    MAIN.append(((v[0], v[1]), (v[2], v[3]))); l = re.sub(r'width: [\d.]+, sidewalk: [\d.]+,( busway: true,)? lanes: \d+', f'width: {W_}, sidewalk: {SW}, busway: true, lanes: 8', l); return l
GN = (-12017.1, -945.6); gp = D(1158, 2500); gate = []
ROWS = s[s.index('export const ROAD_SEGMENTS'):]
def nearest(p): return min((e for a in MAIN for e in a), key=lambda e: hypot(e[0] - p[0], e[1] - p[1]))
JN = ((-12359.5, -986.2), (-12258.2, -962.9)); edit('ROAD_SEGMENTS', road, []); MAIN.append(JN) if JN not in MAIN else None; G0 = nearest(D(1160, 2600)); G1 = next(p for p in (LineString([G0, gp]).interpolate(d) for d in np.arange(0, 120, .5)) if SR_.buffer(-1).contains(p)); edit('ROAD_SEGMENTS', lambda l: l, [f'  {{ a: {pr(G0)}, b: {pr((G1.x, G1.y))}, width: 20, sidewalk: 0, townGate: true }}, {TAG} 정문', f'  {{ a: {pr(JN[0])}, b: {pr(JN[1])}, width: {W_}, sidewalk: {SW}, busway: true, lanes: 8, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }}, {TAG} 성산로 끊긴 곳 이음']); print('성산로', len(MAIN), '정문', G0, (round(G1.x, 1), round(G1.y, 1)))
LM_ = unary_union([LineString(a) for a in MAIN])
yy = round(-lowat(OX, OZ), 2); MODELS = [('land', '연세대', '바닥'), ('trees', '연세대_나무', '나무'), ('quad', '연세대_석조관', '언더우드관·연희관·대우관'), ('west', '연세대_공학과학관', '공학관·과학관'), ('lib', '연세대_도서관', '도서관·백양관'), ('east', '연세대_학생회관대강당', '학생회관·대강당·경영관'), ('dorm', '연세대_기숙사', '기숙사'), ('hosp', '연세대_세브란스', '세브란스'), ('signs', '연세대_간판', '간판')]
add = [f'  {{ id: {ID0 + i}, name: "연세대 {n}", floors: 1, type: "기타", x: {OX:g}, z: {OZ:g}, y: {yy:g}, model: "models/place_{f}.glb", ver: "{GV}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", noBox: true, noLabel: true }}, {TAG}' for i, (k, f, n) in enumerate(MODELS)]
LB = [('연세대학교', '학교', (1160, 2440)), ('언더우드관', '학교', (1600, 790)), ('연희관', '학교', (1655, 530)), ('대우관', '학교', (1735, 215)), ('연세대 중앙도서관', '도서관', (1225, 1530)), ('연세·삼성 학술정보관', '도서관', (1030, 1480)), ('백양관', '학교', (1405, 1260)), ('연세대 대강당', '학교', (1550, 1340)), ('연세대 학생회관', '학교', (1450, 1640)), ('연세대 경영관', '학교', (1620, 1160)), ('루스채플', '교회', (1640, 1710)), ('백주년기념관', '학교', (1360, 2030)), ('연세대 공학원', '학교', (985, 2380)), ('제1공학관', '학교', (1150, 2100)), ('연세대 과학관', '학교', (760, 1445)), ('위당관', '학교', (1440, 520)), ('연세대 노천극장', '공원', (1825, 1015)), ('청송대', '공원', (2100, 800)), ('연세대 대운동장', '공원', STC), ('연세대 야구장', '공원', (500, 2250)), ('새천년관', '학교', (2640, 850)), ('국제학사', '학교', (2780, 1020)), ('상남경영원', '학교', (2420, 1130)), ('윤동주기념관', '박물관', (1280, 1010)), ('세브란스병원', '병원', (1930, 2040)), ('연세암병원', '병원', (1580, 2400)), ('치과대학병원', '병원', (2220, 1840))]
add += [f'  {{ id: {ID0 + 20 + j}, name: "{n}", floors: 1, type: "{t_}", x: {r1(D(*p)[0])}, z: {r1(D(*p)[1])}, noBox: true }}, {TAG}' for j, (n, t_, p) in enumerate(LB)]
MID = 'asset_중앙차로정류장'
def place(l):
    if TAG in l: return None
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if q and ID0 <= int(q[1]) < ID0 + 100: raise SystemExit('번호 겹침 ' + l[:100])
    if 'type: "버스정류장"' not in l: return l
    c = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); p = Point(float(c[1]), float(c[2])); d = LM_.distance(p)
    if d > 48: return l
    a, b_ = min(MAIN, key=lambda m: LineString(m).distance(p)); a, b_ = np.array(a), np.array(b_); u = (b_ - a) / np.hypot(*(b_ - a)); n = np.array((-u[1], u[0])); v = np.array((p.x, p.y)) - a; sd = 1 if v @ n > 0 else -1; off = W_ / 8 * 1.5 if MID in l else W_ / 2 + 2.4; w = a + u * np.clip(v @ u, 0, np.hypot(*(b_ - a))) + n * sd * off
    return l.replace(c[0], f'x: {r1(w[0])}, z: {r1(w[1])}', 1)
edit('PLACES', place, add)
edit('FILL_ZONES', lambda l: None if TAG in l else l, ['  { name: "연세대", style: "empty", pts: [' + ', '.join(pr(v) for v in list(SR_.simplify(1).exterior.coords)[:-1]) + f'] }}, {TAG}'])
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m[1]); no = SR_.buffer(1).union(LM_.buffer(W_ / 2 + SW)); T2 = [q for q in T if not no.contains(Point(q[:2]))]; print('나무', len(T), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T2) != len(T) else m[1]) + s[m.end(1):]
wr_('map_data.js', s)

# 땅 높이 자료(hyochang_ground_data.js)와 도로·장소·차 길·채움 구역을 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270324a'; tag = '// [효창공원]'
def cm(A_): D_ = np.round(A_ * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안 땅 ── I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥. 둘레 길은 원래 지형 그대로
bx = SITE.bounds; Q = 1.; T0, S0 = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2; C2, R2 = int(ceil(X(bx[2])) + 2 - T0) + 1, int(ceil(Z(bx[3])) + 2 - S0) + 1
px, pz = np.meshgrid((T0 + Q * np.arange(C2)) * S + OX, (S0 + Q * np.arange(R2)) * S + OZ); sh = px.shape; BF = shapely.contains_xy(SITE, px, pz); FL = gha(px.ravel(), pz.ravel()).reshape(sh); OT = OUT(px.ravel(), pz.ravel()).reshape(sh)
BM = shapely.contains_xy(SITE.buffer(-3.2), px, pz) | (BF & (OT > FL - .6)); rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px, pz); BM &= ~(rim & (OT - .45 < FL - .1))
_w = np.where(BF, FL, 99); LO = np.where(shapely.contains_xy(SITE.buffer(-9), px, pz), minimum_filter(_w, 9), minimum_filter(_w, 5)) - .6; LO = np.where(LO > 90, FL - .6, LO)
def ground_at(x, z): j, i = int(round(((z - OZ) / S - S0) / Q)), int(round(((x - OX) / S - T0) / Q)); return float(LO[j, i]) if 0 <= j < R2 and 0 <= i < C2 and BM[j, i] else float(nat(x, z)[0])
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=[[round(X(x), 2), round(Z(y), 2)] for x, y in list(SITE.exterior.coords)[:-1]])
t = '// 효창공원·효창운동장·백범김구기념관 땅 높이 (tools/make_hyochang/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. edge: 부지 둘레\nexport const HYOCHANG_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'hyochang_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'HYOCHANG_GROUND' not in h:
    a = 'import { SAMSUNG_GROUND as SR }'; assert h.count(a) == 1; h = h.replace(a, f'import {{ HYOCHANG_GROUND as HY }} from "./hyochang_ground_data.js?v={VER}"; // 효창공원(부지 안쪽만)\n' + a); a = 'const INNER_DATA = ['; assert h.count(a) == 1; h = h.replace(a, a + '["효창공원", HY], ')
h = re.sub(r'(hyochang_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, add, fn=lambda l: l):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L if tag not in l) if k is not None]
    if add and not K_[-1].rstrip().endswith((',', '[')) and '//' not in K_[-1]: K_[-1] += ','
    print(name, len(L), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
rd = []
for r in ROADS:
    for a, b, k in r.segs: rd.append(f'  {{ a: {pr(a)}, b: {pr(b)}, width: {r.w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {r.sw:g}, {r.ex}lanes: {r.lanes} }}, {tag} {r.name}')
NOX = 'crosswalkA: false, crosswalkB: false, signalA: false, signalB: false'
for a, b, k in RING: rd.append(f'  {{ a: {pr(a)}, b: {pr(b)}, width: {RBW:g}, curve: {pr(k)}, sidewalk: 0, oneway: 1, lanes: 1, noLamp: true, {NOX} }}, {tag} 숙명여대 앞 회전교차로')
G1, G2 = D(1552, 977.5), D(1261.5, 1020)
for a, g, w, n in ((JP, G1, 11, '주차장 길'), (JW, G2, 7, '운동장 서쪽 길')): rd.append(f'  {{ a: {pr(a)}, b: {pr(g)}, width: {w}, sidewalk: 0, townGate: true }}, {tag} {n} 입구')
edit('ROAD_SEGMENTS', rd)
yy = round(0 - ground_at(OX, OZ), 2); end = f'rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", noBox: true, noLabel: true }}, {tag}'
mdl = lambda i, n, f: f'  {{ id: {i}, name: "{n}", floors: 1, type: "공원", x: {OX:g}, z: {OZ:g}, y: {yy:g}, model: "models/place_{f}.glb", ver: "{VER}", {end}'
lab = lambda i, n, p, ty='공원', fl=1: f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(p[0])}, z: {r1(p[1])}, noBox: true }}, {tag} 이름표만(모델은 5000~5004)'
ADD = [mdl(5000, '효창공원 땅', '효창공원'), mdl(5001, '효창운동장 모델', '효창운동장'), mdl(5002, '백범김구기념관 모델', '백범김구기념관'), mdl(5003, '효창공원 묘역과 동상', '효창공원묘역'), mdl(5004, '효창공원 나무', '효창공원나무'),
       lab(5005, '효창운동장', STC, '기타', 2), lab(5006, '백범김구기념관', D(1180, 850), '기타', 3), lab(5007, '백범 김구 선생 묘', TKIM.c), lab(5008, '삼의사 묘', T3.c), lab(5009, '임정 요인 묘', TIM.c), lab(5010, '의열사', SHC, '기타', 2), lab(5011, '이봉창 의사 동상', LEE), lab(5012, '원효대사 동상', WON, fl=2), lab(5013, '북한반공투사위령탑', BAN, fl=3), lab(5014, '창열문', CYG, '기타', 2), lab(5015, '효창공원', D(1524, 768))]
clash = [l for l in s.split(nl) if re.match(r'\s*\{ id: 50(0\d|1[0-6]),', l) and tag not in l]; assert not clash, clash[:2]
edit('PLACES', ADD); ring = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
edit('PARKS', [f'  {{ id: 5016, name: "효창공원", noPaint: true, pts: {ring(SITE)} }}, {tag}'])
# 둘레 동네: 공원만 빈 땅에 떠 있지 않게 길 건너 한두 블록을 자동 집으로 채운다
BUF = unary_union([r.buf(1) for r in ROADS] + [RBB]); ZN = [('효창공원', 'empty', SITE)]
for n, st, g in (('효창동 남쪽', 'town', PG((1085, 1045), (1265, 1030), (1330, 1115), (1400, 1168), (1530, 1230), (1530, 1420), (1380, 1420), (1230, 1340), (1100, 1230))), ('효창동 서쪽', 'town', PG((820, 820), (980, 760), (935, 880), (935, 960), (1000, 1040), (1085, 1052), (1100, 1230), (980, 1190), (880, 1070), (815, 930))), ('신공덕동', 'town', PG((1010, 372), (1150, 390), (1300, 410), (1400, 461), (1200, 590), (1100, 640), (1000, 720), (970, 765), (850, 800), (850, 640), (935, 500))), ('청파동 북쪽', 'town', PG((1390, 290), (1683, 290), (1683, 500), (1560, 470), (1400, 458), (1330, 415))), ('청파동 동쪽', 'town', PG((1683, 290), (1920, 290), (1920, 470), (1700, 500))), ('숙명여대 자리', 'office', PG((1665, 500), (1720, 480), (1940, 478), (1950, 745), (1830, 745), (1715, 770), (1660, 680), (1655, 600))), ('숙명여대 남쪽 자리', 'office', PG((1715, 770), (1830, 744), (1960, 750), (1960, 930), (1700, 950), (1742, 880), (1740, 820))), ('청파동 남쪽', 'town', PG((1562, 981), (1690, 940), (1740, 915), (1940, 930), (1940, 1180), (1860, 1340), (1520, 1340), (1540, 1100)))):
    for q in geoms(g.difference(BUF).difference(SITE.buffer(2)), 3000): ZN.append((f'{n}(효창공원 둘레)', st, q))
edit('FILL_ZONES', [f'  {{ name: "{n}", style: "{st}", ' + ('shops: true, floors: [2, 5], ' if st == 'town' else 'floors: [4, 7], ' if st == 'office' else '') + f'pts: {ring(g, 1.5)} }}, {tag}' for n, st, g in ZN])
i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); K_ = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l]
if K_ and not K_[-1].rstrip().endswith(',') and '//' not in K_[-1]: K_[-1] += ','
cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {tag} {n}' for r, p, n in ((R_E1, (1664, 660), '숙명여대 앞'), (R_E3, (1552, 1035), '효창운동장 앞'), (R_N1, (1509, 461), '공원 북문'), (R_N2, (1226, 570), '공원 북서문'), (R_W, (1028, 1053), '공원 남서문')) for q in [r.line.interpolate(r.line.project(Point(D(*p))))]]
s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K_ + cw) + nl + s[e:]
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2_ = [t for t in T9 if not no.contains(Point(t[:2]))]; s = s[:m_.start(1)] + (json.dumps(T2_) if len(T9) != len(T2_) else m_[1]) + s[m_.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 부지 안 차 길: 동쪽 들머리 → 주차장 → 갈림 마당 → 운동장 서쪽 길 → 공원 서쪽 길 끝 ──
q_ = lambda L, a, b: [tuple(L.interpolate(d).coords[0]) for d in np.linspace(a, b, max(2, round(abs(b - a) / 9)))]
LP, LW_ = PT['주차장 길']['L'], PT['운동장 서쪽 길']['L']; P = [G1] + q_(LP, LP.length - 12, 2) + [D(1376, 842), D(1360, 843)] + q_(LW_, LW_.length - 2, 8) + [G2]
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(n2) if 'town: "hyochang"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];')); L[e:e] = ['  { town: "hyochang", pts: [' + ', '.join(pr(p) for p in P) + '] },']; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(n2.join(L))
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); f = re.sub(r'((?:map_data|hanjin_ground|town_lanes)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
if '"hyochang"' not in f: f, c = re.subn(r'(const QUIET_TOWNS = new Set\(\[[^\]]*)\]', r'\1, "hyochang"]', f); assert c == 1
if '|효창공원' not in f: a = '국립극장|'; assert f.count(a) == 1; f = f.replace(a, a + '효창공원|효창운동장|백범김구기념관|')
F['neighborhood3d.js'] = f; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]
k = open(ROOT + 'tools/ktx2_textures.mjs', encoding='utf8', newline='').read()
if '효창공원' not in k: a = '|삼성본관일대|'; assert k.count(a) == 1; open(ROOT + 'tools/ktx2_textures.mjs', 'w', encoding='utf8', newline='').write(k.replace(a, a + '효창공원|효창운동장|백범김구기념관|'))

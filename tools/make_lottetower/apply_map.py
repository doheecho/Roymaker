# 땅 높이(lottetower_ground_data.js)·둘레 도로·장소·공원·차 길을 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
# 지운 옛 길은 removed_roads.json에 처음 한 번만 적어 둔다(되돌릴 때 본다)
import sys, re, gzip, base64, subprocess
from park import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270425a'; tag = '// [잠실]'; HY = lambda v: np.asarray(v) * S + OY; raw = lambda p: (p[0] * S + OX, p[1] * S + OZ)
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안: I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥(굴 위는 공원 바닥, 내리막은 길바닥) ──
RL_ = -.1                                                     # 둘레 길바닥(로컬 m). 보도 윗면이 부지 바닥(0)과 만난다
bx = SITE.bounds; Q = .75; T0, S0 = floor(bx[0]) - 2, floor(bx[1]) - 2; C2, R2 = int((bx[2] + 2 - T0) / Q) + 2, int((bx[3] + 2 - S0) / Q) + 2
lx, lz = np.meshgrid(T0 + Q * np.arange(C2), S0 + Q * np.arange(R2)); BF = shapely.contains_xy(SITE, lx, lz); FL = np.zeros(lx.shape); LW = np.zeros(lx.shape)
def dig(g, f, both_=True):
    k = shapely.contains_xy(g, lx, lz); v = np.array([f(x, z) for x, z in zip(lx[k], lz[k])]); LW[k] = np.minimum(LW[k], v)
    if both_: FL[k] = v
axs = lambda x, z: (x - UA[0]) * UU[0] + (z - UA[1]) * UU[1]
for g in (TUN_W, TUN_E): dig(g, lambda x, z: udeck(axs(x, z)) - .1); dig(g, lambda x, z: udeck(axs(x, z)) - 1.3, False)   # 길바닥 위로 풀이 솟지 않게 더 내린다
dig(TUN, lambda x, z: UD - 1.6, False)
for g, f in PITS: dig(g, f)
def gdepth(x, z): s = _lg.project(Point(x, z)); i = (s - GS[0]) / (GS[1] - GS[0]); return -4.2 * sst(i / (len(GS) - 2))
import park; _lg = park._lg; dig(GPOLY, gdepth)
dig(POND, lambda x, z: -.9, False)
for n, g, c in REG: c and [FL.__setitem__(k_, np.where(shapely.contains_xy(g, lx[k_], lz[k_]), c - .08, FL[k_])) for k_ in [shapely.contains_xy(g, lx, lz)]]
rim = BF & ~shapely.contains_xy(SITE.buffer(-.75), lx, lz); BM = BF & ~rim; _w = np.where(BF, LW, 999.); LO = minimum_filter(_w, 5) - .6; LO = np.where(LO > 900, -.6, LO)
# ── 둘레 길: 평평하게(잠실은 평지) 깔고 14m 밖에서 원래 지형으로 ──
HOLES = [BUSP.buffer(.25, cap_style=2)]
RBAND = unary_union([SWK, LineString([(-302.6, -46.3), JW]).buffer(24), LineString([(-272, -155), JW]).buffer(24)]).difference(Polygon([(-400, -700), (700, -700), (700, -340), (-400, -340)]))
FD = 16.; _u = SITE.union(RBAND); C_ = 3.; b = _u.buffer(FD + 3).bounds; ox, oz = floor(b[0] * S + OX), floor(b[1] * S + OZ); nc, nr = int((b[2] * S + OX - ox) / C_) + 3, int((b[3] * S + OZ - oz) / C_) + 3
gx_, gz_ = np.meshgrid(ox + C_ * np.arange(nc), oz + C_ * np.arange(nr)); px_, pz_ = (gx_ - OX) / S, (gz_ - OZ) / S; sm = lambda t: (lambda q: q * q * (3 - 2 * q))(np.clip(t, 0, 1)); WT = sm((FD - shapely.distance(_u, shapely.points(px_, pz_))) / 13); O = np.full((nr, nc), float(HY(RL_)))
def ground_at(x, z): j, i = int(round(((z - OZ) / S - S0) / Q)), int(round(((x - OX) / S - T0) / Q)); return float(HY(LO[j, i]))
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], o=[ox, oz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(HY(LO)), J=cm(HY(FL) - .05), O=cm(O), W=cm(WT), edge=[[round(x, 2), round(y, 2)] for x, y in list(SITE.exterior.coords)[:-1]], holes=[[[round(v, 1) for v in raw(p)] for p in list(g.exterior.coords)[:-1]] for g in HOLES])
t = '// 롯데월드타워·롯데월드몰·월드파크 땅 높이 (tools/make_lottetower/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레(올림픽로·송파대로·잠실로) 높이 O와 비중 W. holes: 송파대로 가운데 버스 내리막\nexport const LOTTETOWER_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'lottetower_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'LOTTETOWER_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { GANGDONG_GROUND as GN }', f'import {{ LOTTETOWER_GROUND as LT }} from "./lottetower_ground_data.js?v={VER}"; // 잠실 롯데월드타워·롯데월드몰(부지 안쪽 + 올림픽로·송파대로·잠실로)\n'); ins('const INNER_DATA = [', '["롯데월드타워", LT], ', True); ins('...(WC.holes || [])', ', ...(LT.holes || [])', True)
    ins('// 강동역 앞: 천호대로', '''// 잠실 롯데월드타워: 올림픽로·송파대로·잠실로 높이. 멀어지면 원래 지형으로 돌아간다
const [ltx, ltz, ltc, ltcols, ltrows] = LT.o;
let LTO = null, LTW = null;
try { if (INNER.some((t) => t.name === "롯데월드타워")) [LTO, LTW] = await Promise.all([grid(LT.O, ltcols), grid(LT.W, ltcols)]); } catch (e) { console.warn("[롯데월드타워] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); LTO = null; }
const LT_BOX = LTO ? [ltx, ltz, ltx + (ltcols - 1) * ltc, ltz + (ltrows - 1) * ltc] : null; // raw
const ltIn = (x, z) => LT_BOX && x > LT_BOX[0] && x < LT_BOX[2] && z > LT_BOX[1] && z < LT_BOX[3];
const ltW = (x, z) => (ltIn(x, z) && !innerAt(x, z) ? bil(LTW, ltcols, ltrows, (x - ltx) / ltc, (z - ltz) / ltc) : 0);
const ltWo = (x, z) => (ltIn(x, z) ? bil(LTW, ltcols, ltrows, (x - ltx) / ltc, (z - ltz) / ltc) : 0); // 부지 안도 길 높이로 답한다
const ltO = (x, z) => bil(LTO, ltcols, ltrows, (x - ltx) / ltc, (z - ltz) / ltc);
const ltY = (x, z, y, w) => y + (ltO(x, z) - y) * w;
const ltRegion = (x, z) => (ltW(x, z) <= 0.02 || innerAt(x, z) ? null : -38000 - Math.round((ltO(x, z) + 60) / 0.6));

''')
    ins('gnRegion(x, z) ?? ', 'ltRegion(x, z) ?? ', True); ins(', GN_BOX', ', LT_BOX', True); ins('gnW(x, z), ', 'ltW(x, z), ', True)
    ins('  const gn = gnWo(x, z);\n', '  const lt = ltWo(x, z);\n  if (lt > 0) return ltY(x, z, base, lt);\n'); ins('  const gn = gnW(x, z);\n', '  const lt = ltW(x, z);\n  if (lt > 0) return ltY(x, z, base, lt) - (outlineAt(x, z) ? 0.1 : 0);\n')
    open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'; P_ = lambda p: pr(raw(p))
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
NX = 'crosswalkA: false, crosswalkB: false, signalA: false, signalB: false'
rd = []
def road(P, w, n, ex='', first='', last=''):
    for i, (a, c) in enumerate(zip(P, P[1:])): q = [ex] + ([first] if i == 0 else []) + ([last] if i == len(P) - 2 else []); rd.append(f'  {{ a: {P_(a)}, b: {P_(c)}, width: {w:g}, ' + ', '.join(v for v in q if v) + f' }}, {tag} {n}')
WN, NN, EN_ = (-302.6, -46.3), (-385.6, -352.5), (441.5, -57.3); back = lambda p: ((p[0] - OX) / S, (p[1] - OZ) / S)
road([(-404.4, -15.3), (-303, -48), JW], 57, '올림픽로 서쪽', 'sidewalk: 6, lanes: 10'); road(OLY[:5], 56, '올림픽로', 'sidewalk: 6, lanes: 10'); road(OLY[4:], 46, '올림픽로', 'sidewalk: 6, lanes: 8')
road([NN, (-335, -257), (-301, -198.5), (-270.5, -149), JW], 62, '송파대로 북쪽', 'sidewalk: 6, lanes: 10')
road(SGS, 28, '송파대로 남쪽 행', 'sidewalk: 6, swL: 0, oneway: 1, lanes: 5'); road(SGN, 31, '송파대로 북쪽 행', 'sidewalk: 7, swL: 0, oneway: 1, lanes: 6')
road(SIDE, 11.7, '올림픽로 정류장 옆길', f'sidewalk: 3.8, oneway: 1, lanes: 2, {NX}')
road(JAM_W, 46, '잠실로', 'sidewalk: 5, swL: 0.5, swR: 5, lanes: 8, crosswalkB: false, signalB: false'); road(JAM_E, 46, '잠실로', 'sidewalk: 6, lanes: 8'); road(GATE, 14, '올림픽로35길', 'sidewalk: 4, lanes: 2')
road([EN_, (424, -90), JO, (391.8, -187), (372.6, -232), JE], 34, '오금로', 'sidewalk: 5, lanes: 6')
SS = lambda a, b, k: list(np.linspace(a, b, k)); dk = lambda q: f'{float(HY(udeck(q) - .1)):.2f}'
def deep(n, w, lanes, nm, rev):
    st = SS(US0, US1, 7) + SS(US2, US3, 7); e0, e1 = ux(US0 - 3.5, n), ux(US3 + 5, n); sg = []
    sg.append((e0, ux(US0, n), f'nodeA: {P_(SPW)}', None)); sg += [(ux(a, n), ux(c, n), '', (a, c)) for a, c in zip(st, st[1:])]; sg.append((ux(US3, n), e1, f'nodeB: {P_(SPE)}', None))
    for a, c, x, d in sg:
        if rev: a, c = c, a; x = x.replace('nodeA', 'n_').replace('nodeB', 'nodeA').replace('n_', 'nodeB'); d = d and d[::-1]
        ex = f'sidewalk: 0.8, oneway: 1, lanes: {lanes}, ' + (f'elevA: 1, elevB: 1, deckA: {dk(d[0])}, deckB: {dk(d[1])}, noWall: "LR", tunnel: true, noPier: true, ' if d else '') + f'noLamp: true, {NX}' + (', ' + x if x else '')
        rd.append(f'  {{ a: {P_(a)}, b: {P_(c)}, width: {w:g}, {ex} }}, {tag} 송파나루지하차도 {nm}')
deep(-5.4, 13.4, 3, '서쪽 행', True); deep(4.2, 11.4, 2, '동쪽 행', False)
# 옛 길: 교차로 둘레에서 겹쳐 있던 두 벌을 걷어 내고 위 길로 바꾼다
near2 = lambda a, c, K: any((dist(a, p) < .3 and dist(c, q) < .3) or (dist(a, q) < .3 and dist(c, p) < .3) for p, q in K)
CH = [[(-404.4, -15.3), (-302.6, -46.3), (-230.4, -78.9), (-215.2, -79.9), (-116.7, -121.1), (-20.1, -163.3), (77, -200.9), (170.3, -245.3), (264, -286.4), (357.3, -325.5)], [(-385.6, -352.5), (-332.2, -260.1), (-280.1, -165.9), (-215.2, -79.9)], [(-348.5, -293.8), (-311.1, -221.2), (-273.6, -147.8), (-235.2, -93.6), (-230.4, -78.9), (-219.9, -69.8), (-181.4, -14.5), (-176.8, -7.3), (-127, 71.2), (-71.3, 156.8)], [(-177, -15.8), (-189.9, 37.8)], [(-483.9, 8.6), (-428.4, -8), (-329.2, -38), (-321.4, -40.8), (-219.9, -69.8)]]
KS = [(a, c) for L in CH for a, c in zip(L, L[1:])]; hit = []; og = [0]
def rf(l):
    if tag in l and 'a: [' in l: return None
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if not q: return l
    a, c = back((float(q[1]), float(q[2]))), back((float(q[3]), float(q[4])))
    if near2(a, c, KS): hit.append(l); return None
    nr_ = lambda p, t: dist(p, t) < .6
    if nr_(a, (-71.3, 156.8)): og[0] += 1; return l.replace(f'a: [{q[1]}, {q[2]}]', f'a: {P_(JS)}')
    if nr_(a, (-527.7, 22.4)) and nr_(c, (-483.9, 8.6)): og[0] += 1; return l.replace(f'b: [{q[3]}, {q[4]}]', f'b: {P_((-506.7, 15.4))}')
    if nr_(a, EN_) and nr_(c, (357.3, -325.5)): og[0] += 1; return None                # 오금로 북쪽 끝: 아래에서 실제 가운데·폭으로 다시 놓는다
    return l
edit('ROAD_SEGMENTS', rf, rd); print('지운 옛 길', len(hit), '/', len(KS), '고친 이음', og[0])
if len(hit) > 2: json.dump(hit, open(os.path.join(HERE, 'removed_roads.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=0)
yy = round(OY - ground_at(OX, OZ), 2); end = f'rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'; ID = 5250
mdl = lambda i, n: f'  {{ id: {i}, name: "{n} 모델", floors: {123 if n == '롯데월드타워' else 1}, type: "기타", x: {OX:g}, z: {OZ:g}, y: {yy:g}, noLabel: true, noBox: true, model: "models/place_{n}.glb", ver: "{VER[-4:]}", {end}'
MD = ['롯데월드타워', '롯데월드몰_에비뉴엘동', '롯데월드몰_쇼핑몰동', '롯데월드타워_광장', '롯데월드타워_나무']; add_ = [mdl(ID + i, n) for i, n in enumerate(MD)]
lab = lambda i, n, p, ty, fl: f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(raw(p)[0])}, z: {r1(raw(p)[1])} }}, {tag} 이름표만(모델은 {ID}~{ID + 4})'
add_ += [lab(ID + 10, '롯데월드타워', (0, 0), '회사', 123), lab(ID + 11, '에비뉴엘 월드타워점', AVENUEL.representative_point().coords[0], '상가', 8), lab(ID + 12, '롯데월드몰', (78, -140), '상가', 12), lab(ID + 13, '롯데콘서트홀', PG(DOME).centroid.coords[0], '기타', 12), lab(ID + 14, '롯데시네마 월드타워', PG(ENT).centroid.coords[0], '기타', 11)]
IDS = set(range(ID, ID + 15))
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l and 'id: ' in l: return None
    if q and int(q[1]) in IDS: raise SystemExit('번호 겹침: ' + l[:120])
    return l
edit('PLACES', pf, add_); rg = lambda g, t=.6: '[' + ', '.join(P_(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'; no = lambda l: None if tag in l else l
wp = unary_union([LAWN, BE, B2, FG, ST3, BS1, SKY, B3, EV, NEG, SND, SOUTH, PROM]).intersection(SITE).buffer(9).buffer(-9).difference(unary_union([BLD.buffer(1), ASPH, TUN_W.buffer(1), TUN_E.buffer(1)])).buffer(-1).buffer(1); wp = max(geoms(wp), key=lambda q: q.area)
edit('PARKS', no, [f'  {{ id: {ID + 20}, name: "월드파크", noPaint: true, pts: {rg(wp)} }}, {tag}'])
edit('FILL_ZONES', no, [f'  {{ name: "롯데월드타워 블록", style: "empty", pts: {rg(SITE)} }}, {tag}'])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); nog = unary_union([SITE.buffer(1), SWK]); T2 = [q for q in T9 if not nog.contains(Point(back(q[:2])))]; print('나무', len(T9), len(T2)); s = s[:m_.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m_[1]) + s[m_.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 승하차장·유턴 길을 도는 차 ──
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(n2) if 'town: "lottetower"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];'))
mid = lambda a, b, k: (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
W1 = [SPW, ux(-80, 12.1), ux(-20, 12.1), ux(4, 12.1)] + Z2((1540, 440), (1500, 385), (1440, 335), (1340, 275), (1190, 180), (1100, 215), (1000, 250), (900, 285), (790, 298), (700, 295), (610, 262), (540, 238), (480, 228), (420, 262), (350, 305), (240, 365), (205, 420), (215, 500), (255, 590), (340, 640), (480, 590), (650, 525), (760, 478), (850, 490), (895, 540), (910, 600)) + [ux(-50, -14.3), ux(-80, -14.3), SPW]
E1 = [SPE, ux(255, -14), ux(215, -14), ux(182, -14), ux(163, -10), ux(160.5, -2), ux(163, 7), ux(182, 12.1), ux(215, 12.1), ux(255, 12.1), SPE]
L[e:e] = ['  { town: "lottetower", pts: [' + ', '.join(P_(p) for p in resample(np.vstack([np.array(w[:1]), smoothline(w[1:-1], 2), np.array(w[-1:])]), 5)) + '] },' for w in (W1, E1)]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(n2.join(L))
F_ = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('neighborhood3d.js', 'optimize_glb.py', 'tools/ktx2_textures.mjs')}; f = F_['neighborhood3d.js']
if '"lottetower"' not in f: a = '"gangdong", "museum"'; assert f.count(a) == 1; f = f.replace(a, '"gangdong", "lottetower", "museum"')
if '|롯데월드타워|' not in f: a = '|강동역앞|'; assert f.count(a) == 1; f = f.replace(a, '|롯데월드타워|롯데월드몰|강동역앞|')
if 'LOTTETOWER_PLACE_ID' not in f:                            # 타워는 N서울타워처럼 1500 안이면 멀리서도 보인다(그 밖은 먼 실루엣)
    for a, c in ((', 663: 1550, ', f', 663: 1550, {ID}: 1550, {ID + 1}: 700, {ID + 2}: 700, {ID + 3}: 700, {ID + 4}: 700, '), ('function visibleRangeFor(id) {', f'const LOTTETOWER_PLACE_ID = {ID}; // 롯데월드타워 — 위와 같다\nconst FAR_PLACE_IDS = new Set([NAMSAN_PLACE_ID, LOTTETOWER_PLACE_ID]);\nfunction visibleRangeFor(id) {{'), ('if (entry.place.id === NAMSAN_PLACE_ID) return visibleRangeFor(NAMSAN_PLACE_ID);', 'if (FAR_PLACE_IDS.has(entry.place.id)) return visibleRangeFor(entry.place.id);'), ('if (entry.place.id === NAMSAN_PLACE_ID) thinFog', 'if (FAR_PLACE_IDS.has(entry.place.id)) thinFog'), ('name: "롯데월드타워", x: 10780, z: 7300', f'name: "롯데월드타워", x: {OX:.0f}, z: {OZ:.0f}')): assert f.count(a) == 1, a; f = f.replace(a, c)
F_['neighborhood3d.js'] = f; g = F_['optimize_glb.py']
if '롯데월드타워' not in g: a = '"place_섬진강민물장어.glb": 2048, '; assert g.count(a) == 1; g = g.replace(a, a + ''.join(f'"place_{n}.glb": 2048, ' for n in MD))
F_['optimize_glb.py'] = g; k = F_['tools/ktx2_textures.mjs']
if '롯데월드타워' not in k: assert k.count('|강동역앞_|') == 1; k = k.replace('|강동역앞_|', '|강동역앞_|롯데월드타워|롯데월드몰_|')
F_['tools/ktx2_textures.mjs'] = k; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F_.items()]; subprocess.run([sys.executable, ROOT + 'tools/warp_vworld/bump.py', VER, 'HEAD'], check=True); print('모델 y', yy)

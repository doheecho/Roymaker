# 땅 높이 자료(gangdong_ground_data.js)와 도로·장소·차 길을 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import gzip, base64, sys, re
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270324a'; tag = '// [강동역]'; HY = lambda v: np.asarray(v) * S + OY
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안 ── I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥
bx = SITE.bounds; Q = .75; T0, S0 = floor(bx[0]) - 2, floor(bx[1]) - 2; C2, R2 = int((bx[2] + 2 - T0) / Q) + 2, int((bx[3] + 2 - S0) / Q) + 2
lx, lz = np.meshgrid(T0 + Q * np.arange(C2), S0 + Q * np.arange(R2)); sh = lx.shape; BF = shapely.contains_xy(SITE, lx, lz); FL = HY(gha(lx.ravel(), lz.ravel())).reshape(sh); OT = HY(OUT(lx.ravel(), lz.ravel())).reshape(sh)
BM = shapely.contains_xy(SITE.buffer(-2.1), lx, lz) | (BF & (OT > FL - .6)); rim = BF & ~shapely.contains_xy(SITE.buffer(-.75), lx, lz); BM &= ~(rim & (OT - .45 < FL - .1))
_w = np.where(BF, FL, 999); LO = np.where(shapely.contains_xy(SITE.buffer(-6), lx, lz), minimum_filter(_w, 9), minimum_filter(_w, 5)) - .6; LO = np.where(LO > 900, FL - .6, LO)
# ── 둘레 길 ──
_u = SITE.union(RBAND); C_ = 2.; b = _u.buffer(FD + 2).bounds; ox, oz = floor(b[0] * S + OX), floor(b[1] * S + OZ); nc, nr = int((b[2] * S + OX - ox) / C_) + 3, int((b[3] * S + OZ - oz) / C_) + 3; gx_, gz_ = np.meshgrid(ox + C_ * np.arange(nc), oz + C_ * np.arange(nr)); px_, pz_ = (gx_ - OX) / S, (gz_ - OZ) / S
O = HY(outer(px_.ravel(), pz_.ravel())).reshape(nr, nc); WT = sm((FD - shapely.distance(_u, shapely.points(px_, pz_))) / 8)
def ground_at(x, z): j, i = int(round(((z - OZ) / S - S0) / Q)), int(round(((x - OX) / S - T0) / Q)); return float(LO[j, i])
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], o=[ox, oz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .3), O=cm(O), W=cm(WT), edge=[[round(x, 2), round(y, 2)] for x, y in list(SITE.exterior.coords)[:-1]])
t = '// 강동역 앞(이스트센트럴타워·래미안강동팰리스·힐탑프라자) 땅 높이 (tools/make_gangdong/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레(천호대로·진황도로·천호대로163길·167길) 높이 O와 비중 W\nexport const GANGDONG_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'gangdong_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'GANGDONG_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { DDP_GROUND as DP }', f'import {{ GANGDONG_GROUND as GN }} from "./gangdong_ground_data.js?v={VER}"; // 강동역 앞 이스트센트럴타워·래미안강동팰리스(부지 안쪽 + 둘레 네 길)\n'); ins('const INNER_DATA = [', '["강동역", GN], ', True)
    ins('// DDP: 둘레 길 높이', '''// 강동역 앞: 천호대로·진황도로·천호대로163길·167길과 둘레 높이. 멀어지면 원래 지형으로 돌아간다
const [gnx, gnz, gnc, gncols, gnrows] = GN.o;
let GNO = null, GNW = null;
try { if (INNER.some((t) => t.name === "강동역")) [GNO, GNW] = await Promise.all([grid(GN.O, gncols), grid(GN.W, gncols)]); } catch (e) { console.warn("[강동역] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); GNO = null; }
const GN_BOX = GNO ? [gnx, gnz, gnx + (gncols - 1) * gnc, gnz + (gnrows - 1) * gnc] : null; // raw
const gnIn = (x, z) => GN_BOX && x > GN_BOX[0] && x < GN_BOX[2] && z > GN_BOX[1] && z < GN_BOX[3];
const gnW = (x, z) => (gnIn(x, z) && !innerAt(x, z) ? bil(GNW, gncols, gnrows, (x - gnx) / gnc, (z - gnz) / gnc) : 0);
const gnWo = (x, z) => (gnIn(x, z) ? bil(GNW, gncols, gnrows, (x - gnx) / gnc, (z - gnz) / gnc) : 0); // 부지 안도 길 높이로 답한다(입구 앞자락 경사 계산용)
const gnO = (x, z) => bil(GNO, gncols, gnrows, (x - gnx) / gnc, (z - gnz) / gnc);
const gnY = (x, z, y, w) => y + (gnO(x, z) - y) * w;
const gnRegion = (x, z) => (gnW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -37000 - Math.round((gnO(x, z) + 60) / 0.6));

''')
    ins('if (!geumbukInside(x, z)) return ', 'gnRegion(x, z) ?? ', True); ins('].filter(Boolean); // 단지별', ', GN_BOX'); ins('const xw = Math.max(', 'gnW(x, z), ', True)
    ins('function hanjinOuterY1(x, z, base) {\n', '  const gn = gnWo(x, z);\n  if (gn > 0) return gnY(x, z, base, gn);\n', True); ins('function hanjinGroundY1(x, z, base) {\n', '  const gn = gnW(x, z);\n  if (gn > 0) return gnY(x, z, base, gn) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n', True)
h = re.sub(r'(gangdong_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'; raw = lambda p: (p[0] * S + OX, p[1] * S + OZ); rp = lambda *p: raw(c2(p))
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
# 도로: 천호대로(천호사거리 ~ 지도 동쪽 끝)를 실제 자리로 옮기고 넓힌다. 나머지 세 길은 새로 놓는다
CH = dict(busway=True, width=54, sidewalk=8.5, lanes=10); J163, J167, JN, JW = rp(517, 1280), rp(1469, 1650), rp(1881, 503), rp(988, -3)
X0 = (13660, 2753)                                        # 천호사거리(브이월드 영상의 실제 교차점)
chain = [(p, None) for p in (X0, (13725.5, 2778.8), (13815.7, 2813.7), (13906, 2846), (13955, 2868), (14045.5, 2901), (14240, 2978), rp(-390, 942), rp(0, 1089), J163, rp(1100, 1506), J167, rp(1757, 1765), rp(2162, 1924), (15240, 3369), (15344.5, 3411), (15546, 3491.4))]
rd = []
for (a, _), (c, k) in zip(chain, chain[1:]): rd.append(f'  {{ a: {pr(a)}, b: {pr(c)}, width: {CH["width"]}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {CH["sidewalk"]}, busway: true, lanes: {CH["lanes"]} }}, {tag} 천호대로')
def road(P, w, sw, ln, n):
    for a, c in zip(P, P[1:]): rd.append(f'  {{ a: {pr(a)}, b: {pr(c)}, width: {w:g}, sidewalk: {sw:g}, lanes: {ln} }}, {tag} {n}')
road([rp(700, -165), JW, rp(1213, 128), rp(1413, 244), rp(1781, 455), JN, rp(2203, 649), rp(2508, 839), rp(2800, 1010)], 19.5, 5.6, 4, '진황도로')
road([JW, rp(921, 203), rp(874, 326), rp(817, 470), rp(778, 555), rp(710, 755), rp(640, 930), rp(566, 1145), J163], 15.6, 5.3, 2, '천호대로163길')
road([JN, rp(1846, 623), rp(1740, 853), rp(1720, 914), rp(1667, 1053), rp(1552, 1431), J167], 17.2, 6.2, 3, '천호대로167길')
def cut(L, other):                                       # L이 부지 밖(보도 바깥선)에서 끝나는 점
    d = [v for v in np.arange(0, L.length, .2) if SITE.buffer(.3).contains(L.interpolate(v))]; return L.interpolate(d[0]).coords[0], L.interpolate(d[-1]).coords[0]
def near(r, p): L = ROADS[r]['L']; return L.interpolate(L.project(Point(p))).coords[0]
w0, w1 = cut(WDRV, None); e_ = c2((1690, 985)); ge = c2((1655, 972)); hx = c2((1034, 1390)); hy = LineString([c2((1068, 1290)), c2((985, 1480))]); h_ = min((hy.interpolate(v).coords[0] for v in np.arange(0, hy.length, .2) if not SITE.contains(hy.interpolate(v))), key=lambda p: p[1])
def snap(r, q):                                          # 길의 마디에 붙지 않게, 입구는 길 가운데선 위 점에서 시작
    return near(r, q)
for a, c, w, n in ((snap('r163', w0), w0, 6.5, '래미안강동팰리스 서문 들어오는 길'), (snap('r163', w1), w1, 6.5, '래미안강동팰리스 서문 나가는 길'), (snap('r167', ge), ge, 15, '이스트센트럴타워·래미안 동문'), (snap('cheonho', h_), h_, 7.5, '힐탑프라자 주차장')): rd.append(f'  {{ a: {pr(raw(a))}, b: {pr(raw(c))}, width: {w}, sidewalk: 0, townGate: true }}, {tag} {n} 입구')
fr = lambda a, c: frozenset(((round(a[0], 1), round(a[1], 1)), (round(c[0], 1), round(c[1], 1)))); ON_ = [(13686.1, 2702.2), (13841.4, 2762.8), (13998.4, 2818.9), (14155.4, 2875), (14312.2, 2931.9), (14465.1, 2998.3), (14492.4, 3010.8), (14636.9, 3077), (14781.4, 3143.2), (14814.1, 3158.2), (14901.4, 3198.2)]; KS = {fr(a, c) for a, c in zip(ON_, ON_[1:])}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and fr((float(q[1]), float(q[2])), (float(q[3]), float(q[4]))) in KS: hit.append(l); return None
    return None if tag in l and 'a: [' in l else l
# 천호사거리 둘레: 브이월드 영상에 재서 옮긴 마디(올림픽로는 7~11m 서쪽, 교차점은 남서쪽 약 37m). 천호대교 남단 쪽은 다리·램프와 물려 있어 (13213, 2410)부터만 잇는다
MV = {(13330.6, 3971.4): -3, (13369, 3811.2): -6.5, (13409, 3651.3): -7, (13456.5, 3493.5): -8.5, (13504.5, 3335.9): -10.5, (13552.2, 3178.1): -11, (13597.1, 3019.5): -11, (13641.5, 2860.8): -11, (13726.6, 2562.9): -15, (13767.2, 2423.7): -17, (13807.8, 2284.5): -16, (13848.2, 2145.2): -12.5, (13891.7, 1988.5): -9.5, (13934.9, 1831.7): -11, (13978.2, 1674.9): -11, (14021.4, 1518.2): -7, (14065.2, 1361.5): -3, (13312.1, 4051.7): -1.5, (13387.6, 3730.9): -6.7}
MV = {k: (k[0] + d, k[1]) for k, d in MV.items()}; MV[(13686.1, 2702.2)] = X0
WO = [(13213.1, 2410), (13338, 2485.2), (13460.8, 2563.8), (13476, 2573.5), (13491.2, 2583.2), (13587.5, 2644.7), (13686.1, 2702.2)]; RM = [(13337.8, 2552.2), (13425.1, 2581), (13476, 2573.5)]; WJ = (13345, 2535)
KW = {fr(p, q) for L in (WO, RM) for p, q in zip(L, L[1:])}; WN = [(13213.1, 2410), (13280, 2460), WJ, (13400, 2600), (13456, 2650), (13534, 2701.5), X0]
for p, q in zip(WN, WN[1:]): rd.append(f'  {{ a: {pr(p)}, b: {pr(q)}, width: 36, sidewalk: 4, lanes: 6{", crosswalkA: false, signalA: false" if p == WJ else ", crosswalkB: false, signalB: false" if q == WJ else ""}}}, {tag} 천호대로(천호대교 남단~천호사거리)')
rf0, mv, hw = rf, [], []
def rf(l):
    l = rf0(l)
    if l is None or 'a: [' not in l: return l
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if not q: return l
    a, b = (float(q[1]), float(q[2])), (float(q[3]), float(q[4]))
    if fr(a, b) in KW: hw.append(l); return None
    if a == (13261, 2492.5) and b == (13337.8, 2552.2): hw.append(l); return l.replace('b: [13337.8, 2552.2]', f'b: {pr(WJ)}').replace('curve: [13299.9, 2521.8]', 'curve: [13303, 2517]')
    n = re.sub(r'\[([-\d.]+), ([-\d.]+)\]', lambda m: pr(MV[(float(m[1]), float(m[2]))]) if (float(m[1]), float(m[2])) in MV else m[0], l)
    if n != l: mv.append(l)
    return n
edit('ROAD_SEGMENTS', rf, rd); print('천호사거리: 지운 길', len(hw), '옮긴 길', len(mv)); print('지운 옛 길', len(hit), '/', len(KS))
yy = round(OY - ground_at(OX, OZ), 2); end = f'rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
mdl = lambda i, n, f, x=OX, z=OZ, y=yy, ex='': f'  {{ id: {i}, name: "{n}", floors: 1, type: "기타", x: {x:g}, z: {z:g}, y: {y:g}, noLabel: true, noBox: true, model: "models/place_{f}.glb", ver: "{VER[-4:]}", {ex}{end}'
lab = lambda i, n, p, ty, fl: f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(raw(p)[0])}, z: {r1(raw(p)[1])} }}, {tag} 이름표만(모델은 4950~4958)'
X1, Z1 = raw(ec(33, 11)); X1, Z1 = round(X1, 1), round(Z1, 1)
add_ = [mdl(4950 + i, n + ' 모델', n) for i, n in enumerate(['강동역앞_이스트센트럴타워', '강동팰리스101동', '강동팰리스102동', '강동팰리스103동', '힐탑프라자', '강동역앞_땅', '강동역앞_길가', '강동역앞_숲'])]
add_.append(f'  {{ id: 4958, name: "강동역", floors: 1, type: "지하철역", x: {X1:g}, z: {Z1:g}, y: {round(OY - ground_at(X1, Z1), 2):g}, model: "models/place_강동역앞_1번출구.glb", ver: "{VER[-4:]}", station: "강동", line: "5호선", exitNo: 1, {end} 1번 출구(이스트센트럴타워 앞)')
add_ += [lab(380, '이스트센트럴타워', ECT.centroid.coords[0], '회사', 36), lab(4960, '래미안강동팰리스 101동', c2(TWC['t101']), '아파트', 45), lab(4961, '래미안강동팰리스 102동', c2(TWC['t102']), '아파트', 45), lab(4962, '래미안강동팰리스 103동', c2(TWC['t103']), '아파트', 45), lab(4963, '힐탑프라자오피스텔', HILL.centroid.coords[0], '기타', 15)]
# 중앙차로 정류장(남쪽 동행 차로, 횡단보도 서쪽 — 항공사진의 50m 승강장 자리에 모델 둘을 잇는다). 게임 버스 노선은 여기까지 안 온다
CL = ROADS['cheonho']['L']
for i, q in ((4964, (915, 1457)), (4965, (1020, 1499))):
    d = CL.project(Point(c2(q))); (ax, ay), (bx_, by_), (cx, cy) = [CL.interpolate(v).coords[0] for v in (d - 1, d + 1, d)]; L_ = hypot(bx_ - ax, by_ - ay); n_ = (-(by_ - ay) / L_, (bx_ - ax) / L_); x, z = raw((cx, cy)); k = CH['width'] / CH['lanes'] * 1.5
    add_.append(f'  {{ id: {i}, name: "", floors: 1, type: "버스정류장", x: {r1(x + n_[0] * k)}, z: {r1(z + n_[1] * k)}, model: "models/asset_중앙차로정류장.glb", rotationDeg: {round(degrees(atan2(-n_[0], -n_[1])), 1):g} }}, {tag} 강동역 중앙차로 정류장')
IDS = {380, *range(4950, 4966)}
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l and 'id: ' in l: return None
    if q and int(q[1]) in IDS:
        if int(q[1]) != 380: raise SystemExit('번호 겹침: ' + l[:120])
        return None
    return l
edit('PLACES', pf, add_); ring = lambda g, t=.5: '[' + ', '.join(pr(raw(v)) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
# 자동 채움: 부지는 비우고, 길 건너는 낮은 건물·상가로(주택가 "town"은 토지 이용 그림이 여기까지 안 와서 한 채도 안 선다)
RBW = unary_union([RBAND.buffer(1.), LineString([((x - OX) / S, (z - OZ) / S) for (x, z), _ in chain]).buffer(25)]); around = lambda *q: max(geoms(PG(*q).difference(RBW).difference(SITE).intersection(RBW.buffer(60))), key=lambda g: g.area)
FZ = [('강동역 북쪽 낮은 건물', 'office', '[3, 6]', around((760, -520), (2350, -420), (2780, 300), (2760, 960), (2203, 610), (1897, 460), (1413, 190), (980, -60), (720, -210))), ('강동역 서쪽 낮은 건물', 'office', '[3, 7]', around((-560, -260), (660, -170), (950, 0), (820, 420), (470, 1210), (0, 1040), (-560, 830))), ('강동역 남쪽 낮은 건물', 'office', '[3, 7]', around((-520, 1020), (0, 1170), (1102, 1590), (2000, 1930), (2300, 2050), (2200, 2700), (-400, 2400))), ('강동역 동쪽 상가', 'office', '[8, 18]', around((1930, 590), (2203, 720), (2800, 1080), (2760, 2060), (2000, 1750), (1500, 1560), (1700, 1100)))]
edit('FILL_ZONES', lambda l: None if tag in l or 'name: "강동역' in l else l, [f'  {{ name: "강동역 앞 블록", style: "empty", pts: {ring(SITE)} }}, {tag}'] + [f'  {{ name: "{n}", style: "{st}", ' + ('shops: true, offices: "few", ' if st == 'town' else '') + f'floors: {fl}, pts: {ring(g.buffer(-1.5), 1)} }}, {tag}' for n, st, fl, g in FZ])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([SITE.buffer(1), RBAND.buffer(.5)]); T2_ = [q for q in T9 if not no.contains(Point((q[0] - OX) / S, (q[1] - OZ) / S))]; print('나무', len(T9), len(T2_)); s = s[:m_.start(1)] + (json.dumps(T2_) if len(T9) != len(T2_) else m_[1]) + s[m_.end(1):]
i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); cw = [f'  {{ x: {r1(q[0])}, z: {r1(q[1])} }}, {tag} {n}' for p, r, n in (((1150, 1500), 'cheonho', '강동역 1번 출구 앞 천호대로'), ((1623, 1196), 'r167', '천호대로167길 이스트센트럴타워 동문 앞'), ((1560, 330), 'jin', '진황도로')) for q in [raw(near(r, c2(p)))]]; K_ = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l]
if K_ and not K_[-1].rstrip().endswith(',') and '//' not in K_[-1]: K_[-1] += ','
s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K_ + cw) + nl + s[e:]; open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 단지 안 차 길 ──
GT = lambda L, d: L.interpolate(d).coords[0]; d0, d1 = WDRV.project(Point(w0)), WDRV.project(Point(w1)); q_ = [raw(w0)] + [raw(GT(WDRV, d)) for d in np.arange(d0 + 4, d1 - 3, 5)] + [raw(w1)]
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(n2) if 'town: "gangdong"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];')); L[e:e] = ['  { town: "gangdong", pts: [' + ', '.join(pr(p) for p in q_) + '] },']; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(n2.join(L))
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js', 'optimize_glb.py', 'tools/ktx2_textures.mjs')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); f = re.sub(r'((?:map_data|hanjin_ground|town_lanes)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
if '"gangdong"' not in f: a = '"theater", "pyeongchang"'; assert f.count(a) == 1; f = f.replace(a, a + ', "gangdong"')
if '|강동역앞' not in f: a = '종로써밋39|'; assert f.count(a) == 1; f = f.replace(a, a + '강동역앞|강동팰리스|힐탑프라자|')
F['neighborhood3d.js'] = f; g = F['optimize_glb.py']
if '강동역앞' not in g: g = g.replace('"place_섬진강민물장어.glb": 2048, ', '"place_섬진강민물장어.glb": 2048, ' + ''.join(f'"place_{n}.glb": 2048, ' for n in ('강동역앞_이스트센트럴타워', '강동역앞_길가', '강동역앞_1번출구', '강동역앞_땅', '강동팰리스101동', '강동팰리스102동', '강동팰리스103동', '힐탑프라자')), 1)
F['optimize_glb.py'] = g; k = F['tools/ktx2_textures.mjs']
if '강동역앞_' not in k: assert k.count('|서울역앞_|') == 1; k = k.replace('|서울역앞_|', '|서울역앞_|강동역앞_|강동팰리스|힐탑프라자|')
F['tools/ktx2_textures.mjs'] = k; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]; print('모델 y', yy)
# 천호대교·광진교 북쪽 일대의 브이월드 자리를 다시 입힌다(다리 남쪽 끝 이음 포함)
import subprocess; subprocess.run([sys.executable, ROOT + 'tools/make_walkerhill/apply_east.py'], check=True)

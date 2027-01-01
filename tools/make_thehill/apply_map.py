# 땅 높이 자료(thehill_ground_data.js)와 도로·장소·정류장·차 길을 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import gzip, base64
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270334a'; tag = '// [한남더힐]'
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안 ── I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥
bx = SITE.bounds; Q = 1.; T0, S0 = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2; C2, R2 = int(ceil(X(bx[2])) + 2 - T0) + 1, int(ceil(Z(bx[3])) + 2 - S0) + 1
gx2, gz2 = np.meshgrid((T0 + Q * np.arange(C2)) * S + OX, (S0 + Q * np.arange(R2)) * S + OZ); sh = gx2.shape; BF = shapely.contains_xy(SITE, gx2, gz2); FL = gha(gx2.ravel(), gz2.ravel()).reshape(sh); OT = OUT(gx2.ravel(), gz2.ravel()).reshape(sh)
BM = shapely.contains_xy(SITE.buffer(-3.2), gx2, gz2) | (BF & (OT > FL - .6)); rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), gx2, gz2); BM &= ~(rim & (OT - .45 < FL - .1))
_w = np.where(BF, FL, 99); LO = np.where(shapely.contains_xy(SITE.buffer(-9), gx2, gz2), minimum_filter(_w, 9), minimum_filter(_w, 5)) - .6; LO = np.where(LO > 90, FL - .6, LO)
# ── 둘레 길 ──
C_ = 2.; b = unary_union([r.buf(FALL + 10) for r in ROADS]).bounds; ox, oz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - ox) / C_) + 3, int((b[3] - oz) / C_) + 3; gx_, gz_ = np.meshgrid(ox + C_ * np.arange(nc), oz + C_ * np.arange(nr)); O, WT = [a.reshape(nr, nc) for a in road_ow(gx_.ravel(), gz_.ravel())]
# 부지보다 높은 바깥 땅은 둘레 18 안에서 부지 바닥까지 비탈로 낮추고(톱니 방지), 입구 안쪽은 길 면이 부지 바닥을 따르게 한다
fo = ~shapely.contains_xy(SITE.buffer(-7), gx_, gz_) & shapely.contains_xy(SITE.buffer(19), gx_, gz_); ins_ = unary_union([SA.buffer(-1.5), SB.buffer(-1.5)]); px_, pz_ = gx_[fo], gz_[fo]; ps = shapely.points(px_, pz_); ln = shapely.shortest_line(ps, ins_); q1 = shapely.get_coordinates(shapely.get_point(ln, -1)); fl_ = gha(q1[:, 0], q1[:, 1]) - .15; n_ = nat(px_, pz_); ws = np.where(n_ > fl_, np.clip(1 - (shapely.length(ln) - 2.5) / 17, 0, 1), 0); ws = ws * ws * (3 - 2 * ws)
w0, o0 = WT[fo], O[fo]; wt = 1 - (1 - w0) * (1 - ws); WT[fo] = np.where(wt > .02, wt, 0); O[fo] = np.where(wt > .02, n_ + ((1 - w0) * ws * (fl_ - n_) + w0 * (o0 - n_)) / np.maximum(wt, .02), o0)
gt = shapely.contains_xy(SITE.intersection(unary_union([Point(p).buffer(30) for p in (WG, JB, JF, JL, c2((1704, 842)))])), gx_, gz_); O[gt] = gha(gx_[gt], gz_[gt]); WT[gt] = 1
def ground_at(x, z): j, i = int(round(((z - OZ) / S - S0) / Q)), int(round(((x - OX) / S - T0) / Q)); return float(LO[j, i]) if 0 <= j < R2 and 0 <= i < C2 and BM[j, i] else float(outer(x, z)[0])
rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in (SA, SB)]
o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], o=[ox, oz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(WT), edge=rings[0], rings=rings[1:])
t = '// 한남더힐·코트빌라·말레이시아대사관 블록 땅 높이 (tools/make_thehill/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길(독서당로·29길·한남대로20길·서문길) 높이 O와 비중 W. edge/rings: 부지 둘레\nexport const THEHILL_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'thehill_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'THEHILL_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { THEATER_GROUND as NT }', f'import {{ THEHILL_GROUND as TH }} from "./thehill_ground_data.js?v={VER}"; // 한남더힐·말레이시아대사관 블록(부지 안쪽 + 독서당로·29길·한남대로20길 둘레)\n'); ins('const INNER_DATA = [', '["한남더힐", TH], ', True)
    ins('// 국립극장: 장충단로', '''// 한남더힐: 독서당로(옥수동 고개~한남대로20길 아래)·독서당로29길·한남대로20길·서문 앞길 둘레 높이
const [thx, thz, thc, thcols, throws] = TH.o;
let THO = null, THW = null;
try { if (INNER.some((t) => t.name === "한남더힐")) [THO, THW] = await Promise.all([grid(TH.O, thcols), grid(TH.W, thcols)]); } catch (e) { console.warn("[한남더힐] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); THO = null; }
const TH_BOX = THO ? [thx, thz, thx + (thcols - 1) * thc, thz + (throws - 1) * thc] : null; // raw
const thIn = (x, z) => TH_BOX && x > TH_BOX[0] && x < TH_BOX[2] && z > TH_BOX[1] && z < TH_BOX[3];
const thW = (x, z) => (thIn(x, z) && !innerAt(x, z) ? bil(THW, thcols, throws, (x - thx) / thc, (z - thz) / thc) : 0);
const thWo = (x, z) => (thIn(x, z) ? bil(THW, thcols, throws, (x - thx) / thc, (z - thz) / thc) : 0); // 부지 안도 새 높이로 답한다(입구 토막)
const thO = (x, z) => bil(THO, thcols, throws, (x - thx) / thc, (z - thz) / thc);
const thY = (x, z, y, w) => y + (thO(x, z) - y) * w;
const thRegion = (x, z) => (thW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -37000 - Math.round((thO(x, z) + 60) / 0.6));

''')
    ins('if (!geumbukInside(x, z)) return ', 'thRegion(x, z) ?? ', True); ins('].filter(Boolean); // 단지별', ', TH_BOX'); ins('const xw = Math.max(', 'thW(x, z), ', True)
    ins('function hanjinOuterY1(x, z, base) {\n', '  const th = thWo(x, z);\n  if (th > 0) return thY(x, z, outerBaseY(x, z, base + shiftY(x, z)), th);\n', True); ins('function hanjinGroundY1(x, z, base) {\n', '  const th = thW(x, z);\n  if (th > 0) return thY(x, z, groundBaseY(x, z, base + shiftY(x, z)), th) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n', True)
h = re.sub(r'(thehill_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K_[-1].split('//')[0].rstrip().endswith((',', '[')): q = K_[-1].split('//', 1); K_[-1] = q[0].rstrip() + ',' + (' //' + q[1] if len(q) > 1 else '')
    print(name, len(L), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
fr = lambda a, b: frozenset((R1(a), R1(b))); rd = []; SEG = []
CW_ = {('독서당로29길', R1(JE)), ('한남더힐 후문 앞길', R1(JF)), ('한남대로20길', R1(JS)), ('독서당로', R1(JE)), ('독서당로', R1(JS))}      # 신호·횡단보도를 두는 끝
for r in ROADS:
    for i, (a, b_, k) in enumerate(r.segs):
        f = ''
        for e, p in (('A', a), ('B', b_)):
            on = (r.name, tuple(p)) in CW_ and ((e == 'A' and i == 0) or (e == 'B' and i == len(r.segs) - 1)); sig = on and tuple(p) == R1(JE); f += '' if sig else f', signal{e}: false' if on else f', crosswalk{e}: false, signal{e}: false'
        SEG.append((a, b_)); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {r.sw:g}, lanes: {r.lanes}, swStyle: "twotone"{f} }}, {tag} {r.name}')
for a, b_ in ((HE_, HS), (HS, HN)): SEG.append((a, b_)); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: 35, sidewalk: 15 }}, {tag} 한남대로(한남대로20길 마디에서 나눔)')
def gate(node, L, w, name):                              # 입구 토막: 바깥 마디 → 부지 가장자리
    q = L.interpolate(0) if Point(node).distance(Point(L.coords[0])) < Point(node).distance(Point(L.coords[-1])) else L.interpolate(L.length); n = np.array(node, float); rev = Point(node).distance(Point(L.coords[0])) > Point(node).distance(Point(L.coords[-1]))
    for d in np.arange(0, 60, .5):
        p = L.interpolate(L.length - d if rev else d)
        if SITE.buffer(-.8).contains(p): break
    rd.append(f'  {{ a: {pr(node)}, b: {pr((p.x, p.y))}, width: {w:g}, sidewalk: 0, townGate: true }}, {tag} {name}'); SEG.append((R1(node), R1((p.x, p.y)))); return R1((p.x, p.y)), (L.length - d if rev else d)
N29 = min((a for a, b_, k in R_29.segs), key=lambda p: dist(p, c2((1704, 842))))
gW, dW = gate(WG, DR1, 13, '서문'); gE, dE = gate(N29, DR3, 15, '정문'); gN, dN = gate(JB, DR2, 12, '후문'); gL1, dL1 = gate(JL, LANE, 9, '독서당로 옆 윗길 북쪽')
OLD = [(DN0, (-1696.6, 2656.2)), ((-1696.6, 2656.2), (-1623.7, 2846.7)), ((-1700.5, 3129.1), (-1623.7, 2846.7)), ((-1700.5, 3129.1), (-1776.6, 3297.3)), ((-1776.6, 3297.3), DN1), (HE_, HN)]; KS = {fr(*q) for q in OLD}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and tag not in l and fr((float(q[1]), float(q[2])), (float(q[3]), float(q[4]))) in KS: hit.append(l); return None
    return None if tag in l else l
edit('ROAD_SEGMENTS', rf, rd); print('지운 예전 도로', len(hit), '/', len(OLD))
def mdl(i, name, f, c, h_=0., ty='기타', fl=1, ex=''): x, z = R1(c); return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {x:g}, z: {z:g}, y: {round(h_ - ground_at(x, z), 2):g}, {ex}model: "models/place_{f}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", ver: "{VER}" }}, {tag}'
lab = lambda i, n, p, ty='기타', fl=1: f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(p[0])}, z: {r1(p[1])} }}, {tag} 이름표만'
O0 = (OX, OZ); nl_ = 'noLabel: true, '; sh_ = 'texShare: "thehill", '; ce = lambda k: NBP[k].centroid.coords[0]
add_ = [mdl(5160, '한남더힐 단지', '한남더힐단지', O0, ex=nl_), mdl(5161, '한남더힐 숲', '한남더힐숲', O0, ex=nl_), mdl(5162, '한남더힐 간판', '한남더힐간판', O0, ex=nl_), mdl(5163, '더줌아트센터', '더줌아트센터', ARTP.centroid.coords[0], ARTH, fl=4, ex=sh_), *[mdl(5164 + i, n, n, O0, ex=nl_ + sh_) for i, n in enumerate(('말레이시아대사관', '리플레이스한남', '독서당로상가', '서울독일학교', '코트빌라', '독서당로35길'))]]
add_ += [mdl(5100 + n, f'한남더힐 {n}동', f'한남더힐{n}동', d['c'], d['h'] + .02, '아파트', d['F'], sh_) for n, d in DONG.items()]
add_ += [lab(5170, '말레이시아대사관', ce('b_mal'), fl=3), lab(5171, '리플레이스 한남', ce('b_r3'), fl=3), lab(5172, '갤러리그라페', ce('b_grap'), fl=4), lab(5173, '서울독일학교', ce('b_dsc'), fl=3), lab(5174, '코트빌라', ce('a_court'), fl=3), lab(5175, '윌로뜨 다이닝룸', ce('a_hul'), fl=3), lab(5176, '카펠라', ce('a_cap'), fl=4), lab(5177, '찰리스 빅레드하우스', ce('a_char'), fl=2)]
IDS = set(range(5160, 5240))
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l and 'id: ' in l: return None
    if q and int(q[1]) in IDS:
        if not any(f'id: {q[1]}, name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
        return None                                      # 맵 에디터로 저장해 꼬리표가 떨어진 줄
    if 'type: "버스정류장"' not in l: return l
    c = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); p = Point(float(c[1]), float(c[2])); r = min((R_A, R_B, R_C, R_D, R_E), key=lambda q: q.line.distance(p))
    if r.line.distance(p) > 48 or not 1 < r.line.project(p) < r.L - 1: return l
    d = float(np.clip(r.line.project(p), 24, r.L - 24)); a, e = [np.array(r.line.interpolate(d + v).coords[0]) for v in (-.5, .5)]; g = (a + e) / 2; n = np.array((e[1] - a[1], a[0] - e[0])); n /= np.hypot(*n); old = radians(float(re.search(r'rotationDeg: ([-\d.]+)', l)[1])); n = n if n @ np.array((-sin(old), -cos(old))) > 0 else -n; u = g + n * (r.w / 2 + 3.2); an = degrees(atan2(-n[0], -n[1]))
    print('정류장', re.search(r'stopId: "(\w+)"', l)[1], R1((p.x, p.y)), '→', R1(u), round(an, 1)); l = l.replace(c[0], f'x: {r1(u[0])}, z: {r1(u[1])}', 1); return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {r1(an)}', l)
edit('PLACES', pf, add_); ring = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "한남더힐", style: "empty", pts: {ring(SA)} }}, {tag}', f'  {{ name: "말레이시아대사관 블록", style: "empty", pts: {ring(SB)} }}, {tag}'])
FOR = big(SA.intersection(PG((480, 900), (560, 900), (800, 780), (822, 560), (905, 385), (1260, 168), (1540, 50), (1560, 110), (1320, 205), (1160, 290), (1010, 400), (960, 600), (900, 740), (840, 900), (740, 990), (620, 1100), (520, 1200), (480, 1200))))
edit('PARKS', lambda l: None if tag in l or 'id: 5180,' in l else l, [f'  {{ id: 5180, name: "매봉산 자락 숲(한남더힐 뒤)", noPaint: true, pts: {ring(FOR)} }}, {tag}'])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2_ = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2_)); s = s[:m_.start(1)] + (json.dumps(T2_) if len(T9) != len(T2_) else m_[1]) + s[m_.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 단지 안 차 길 ──
q_ = lambda L, a, e_: [tuple(L.interpolate(d).coords[0]) for d in np.linspace(a, e_, max(2, round(abs(e_ - a) / 8) + 1))]; rc = np.array(c2(RB)); RR = 18.5; on = lambda p: tuple(rc + (np.array(p) - rc) / np.hypot(*(np.array(p) - rc)) * RR); a1, a2 = [atan2(*(np.array(L) - rc)[::-1]) for L in (DR1.coords[-1], DR2.coords[0])]; RS, RN = on(DR1.coords[-1]), on(DR2.coords[0]); arc = lambda a, b_: [tuple(rc + RR * np.array((cos(t), sin(t)))) for t in np.linspace(a, b_, 9)]; JD = DR1.project(Point(DR3.coords[0])); J0 = tuple(DR1.interpolate(JD).coords[0])
A13 = tuple(AL35.coords[-1]); JA = AL35.project(Point(AL35B.coords[0])); PA_ = tuple(AL35.interpolate(JA).coords[0]); LA0 = LANE.project(Point(AL35.coords[0])) 
LNS = [[gW] + q_(DR1, dW + 8, JD - 6) + [J0], [J0] + q_(DR1, JD + 8, DR1.length - 2) + [RS], arc(a1, a2), arc(a2, a1 - 2 * pi), [RN] + q_(DR2, 4, dN - 8) + [gN], [J0] + q_(DR3, 8, dE - 8) + [gE]]
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(n2) if 'town: "thehill"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];')); L[e:e] = ['  { town: "thehill", pts: [' + ', '.join(pr(p) for p in l) + '] },' for l in LNS]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(n2.join(L))
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); f = re.sub(r'((?:map_data|hanjin_ground|town_lanes)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
if '"thehill"' not in f: a = '"theater", "pyeongchang"'; assert f.count(a) == 1; f = f.replace(a, a + ', "thehill"')
if '|한남더힐' not in f: a = '|국립극장|'; assert f.count(a) == 1; f = f.replace(a, a + '한남더힐|더줌아트센터|말레이시아대사관|리플레이스한남|독서당로상가|서울독일학교|코트빌라|독서당로35길|')
F['neighborhood3d.js'] = f; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]

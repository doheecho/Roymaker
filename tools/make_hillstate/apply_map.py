# 땅 높이 자료(hillstate_ground_data.js)·도로·지형 구역·장소·공원을 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다 — python3 apply_map.py [버전]
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
HO = (760.0, 1230.0)
def site(g, Q_, drop, rim):
    bx = g.bounds; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
    px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(g, px_, pz_); FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE, px_, pz_) | BF; FL[m] = gha(px_[m], pz_[m]); ed = shapely.contains_xy(g.buffer(7), px_, pz_) & ~m; FL[ed] = outer(px_[ed], pz_[ed]) + .45
    OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; IN_ = g.buffer(-3.2); ib = SITE.buffer(-3.2); BM = shapely.contains_xy(ib, px_, pz_) & BF | (BF & (OT > FL - .6)); _r = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_); BM &= ~(_r & (OT - .45 < FL - .1))
    LO = minimum_filter(np.where(BF, FL, 99), 5) - drop; LO = np.where(LO > 90, FL - drop, LO); i = [T0, S0, Q_, C2, R2]
    return dict(i=i, m=i, fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]]), LO, BM
def low(D, LO, x, z): T0, S0, Q_, C2, R2 = D['i']; return float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
A, LA, MA = site(HS, .75, .6, 1); B, LB, MB = site(EB, 1.5, 1.0, 1)
C_ = 3; b = unary_union([r.buf(FALL + 8) for r in SURF]).bounds; gx, gz = floor(max(b[0], -130)), floor(max(b[1], 1050)); nc, nr = int((min(b[2], 740) - gx) / C_) + 2, int((min(b[3], 1740) - gz) / C_) + 2; ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]
O = np.where(minimum_filter(-W, 5) < -.001, O, 0); A.update(o=[gx, gz, C_, nc, nr], O=cm(O), W=cm(W))
t = '// 힐스테이트 서울숲리버·금호로·독서당로(A)와 응봉산(B) 땅 높이 (tools/make_hillstate/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 길 둘레(raw 3) O=길 높이, W=비중. edge: 부지 둘레\nexport const HILLSTATE_GROUND = ' + json.dumps(A, separators=(',', ':')) + ';\nexport const EUNGBONG_GROUND = ' + json.dumps(B, separators=(',', ':')) + ';\n'; open(ROOT + 'hillstate_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
VER = sys.argv[1] if len(sys.argv) > 1 else '20270304a'
# ── hanjin_ground.js에 한 번만 연결 ──
p = ROOT + 'hanjin_ground.js'; h = open(p, encoding='utf8', newline='').read()
if 'HILLSTATE_GROUND' not in h:
    def rp(a, b_, n=1):
        global h; assert a in h, a[:70]; h = h.replace(a, b_, n)
    rp('import { GEUMBUK_GROUND as B }', f'import {{ HILLSTATE_GROUND as HS, EUNGBONG_GROUND }} from "./hillstate_ground_data.js?v={VER}"; // 힐스테이트 서울숲리버 블록(부지 안쪽 + 금호로·독서당로·금호로 서쪽 길 둘레)과 응봉산\nimport {{ GEUMBUK_GROUND as B }}'); rp('const INNER_DATA = [', 'const INNER_DATA = [["힐스테이트", HS], ["응봉산", EUNGBONG_GROUND], ')
    i = h.index('const [ndx, ndz, ndc, ndcols, ndrows] = ND.o;'); j = h.index('// 성동고 일대'); k = h.rindex('//', 0, i); bl = h[i:j]; bl = re.sub(r'\bND\b(?=\.)', 'HS', bl); bl = bl.replace('NDO', 'HSO').replace('NDW', 'HSW').replace('ND_BOX', 'HS_BOX').replace('ndcols', 'hscols').replace('ndrows', 'hsrows').replace('ndRegion', 'hsRegion').replace('금파힐남단', '힐스테이트').replace('-23000', '-31000'); bl = re.sub(r'\bnd([xzcWOY])\b', r'hs\1', bl)
    h = h[:j] + '// 힐스테이트 서울숲리버 둘레: 금호로·독서당로·금호로 서쪽 비스듬한 길·금호로3가길 높이. 금파힐 남단과 같은 방식\n' + bl + h[j:]
    rp('return mhRegion(x, z) ??', 'return hsRegion(x, z) ?? mhRegion(x, z) ??'); rp('ND_BOX, MH_BOX', 'HS_BOX, ND_BOX, MH_BOX'); rp('ndW(x, z), mhW(x, z)', 'hsW(x, z), ndW(x, z), mhW(x, z)')
    rp('export function hanjinOuterY(x, z, base) {', 'export function hanjinOuterY(x, z, base) {\n  const hs = hsW(x, z);\n  if (hs > 0) return hsY(x, z, outerBaseY(x, z, base), hs);'); rp('export function hanjinGroundY(x, z, base) {', 'export function hanjinGroundY(x, z, base) {\n  const hs = hsW(x, z);\n  if (hs > 0) return hsY(x, z, groundBaseY(x, z, base), hs) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);')
h = re.sub(r'(hillstate_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(p, 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [힐스테이트]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
def cut(line, D_, step=46):                               # 선을 마디 D_에서 끊고 그 사이를 굽은 토막으로
    o = []
    for d0, d1 in zip(D_, D_[1:]):
        n = max(1, round((d1 - d0) / step)); q = np.linspace(d0, d1, n + 1)
        for a, b_ in zip(q, q[1:]): P0, Pm, P1 = [np.array(line.interpolate(v).coords[0]) for v in (a, (a + b_) / 2, b_)]; c = 2 * Pm - (P0 + P1) / 2; o.append((R1(P0), R1(P1), None if np.hypot(*(c - (P0 + P1) / 2)) < .25 else R1(c), a, b_))
    return o
rd = []; cvx = lambda k: f', curve: {pr(k)}' if k else ''
def seg(a, b_, w, sw, lanes, k=None, ex='', cw='', nm=''): rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}{cvx(k)}, sidewalk: {sw:g}, {ex}lanes: {lanes}{cw} }}, {tag} {nm}')
def flags(i, n, ca, cb, sa=None, sb=None): sa = ca if sa is None else sa; sb = cb if sb is None else sb; A_ = ca and i == 0; B_ = cb and i == n - 1; return ''.join(('' if v else f', {k}: false') for k, v in (('crosswalkA', A_), ('crosswalkB', B_), ('signalA', sa and i == 0), ('signalB', sb and i == n - 1)))
def road(r, D_, ca, cb, ex='', step=46, na='', nb=''):
    Q = cut(r.line, D_, step)
    for i, (a, b_, k, d0, d1) in enumerate(Q): seg(a, b_, r.w, r.sw, r.lanes, k, ex + r.ex, flags(i, len(Q), ca, cb) + (na if i == 0 else '') + (nb if i == len(Q) - 1 else ''), r.name)
    return Q
dN = RK1.d((187.3, 1219.5)); JN = R1(RK1.line.interpolate(dN).coords[0]); road(RK1, [0, dN], True, False); q1 = road(RK1, [dN, RK1.line.length], False, True); road(RK2, [0, RK2.line.length], True, True)
dG = RD1.d((399, 1124)); JG = R1(RD1.line.interpolate(dG).coords[0]); D_ = [0, dG, RD1.line.length]
for i, (a, b_, k, d0, d1) in enumerate(cut(RD1.line, D_, 70)): rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: 30{cvx(k)}, sidewalk: 7, lanes: 8, swStyle: "twotone"{"" if d0 < 1 or abs(d0 - dG) < 1 else ", crosswalkA: false, signalA: false"}{"" if abs(d1 - RD1.line.length) < 1 else ", crosswalkB: false, signalB: false"} }}, {tag} 독서당로')
road(RH, [0, RH.d(N1), RH.line.length], True, False); q = cut(RH2.line, [0, RH2.line.length]); q[-1] = (q[-1][0], JN, None, 0, 0); [seg(a, b_, RH2.w, RH2.sw, 2, k, '', flags(1, 3, False, False), RH2.name) for a, b_, k, _, _ in q]
pB0, pB1, pM, pW = [R1(RM.line.interpolate(v).coords[0]) for v in (B0, B1, mg, wm)]
road(RM, [0, wm, B0], False, False); seg(pB0, pB1, RM.w, RM.sw, 6, cut(RM.line, [B0, B1], 200)[0][2], f'bridge: true, elevA: 1, elevB: 1, girder: "#8f9294", deckA: {DK}, deckB: {DK}, noPier: true, railing: true, ', flags(1, 3, False, False), '금호로 삼거리 고가'); road(RM, [B1, mg], False, False)
for a, b_, k, d0, d1 in cut(RM.line, [mg, RM.line.length]): seg(a, b_, 34, 2.4, 8, k, '', flags(1, 3, False, False), '뚝섬로')
YQ = cut(RY.line, [0, LY], 84)
for i, (a, b_, k, d0, d1) in enumerate(YQ): seg(a, b_, 34 if d1 < LY - 130 else 30 if i < len(YQ) - 1 else 27, 4, 8 if d1 < LY - 60 else 6, k, f'bridge: true, elevA: 1, elevB: 1, girder: "#8b98a3", deckA: {float(RY.f(d0)):.2f}, deckB: {float(RY.f(d1)):.2f}, ', flags(1, 3, False, False), '용비교')
road(RNE, [0, RNE.line.length], False, False, na=f', nodeA: {pr(pM)}'); road(RSE, [0, RSE.line.length], False, False, nb=f', nodeB: {pr(pM)}'); road(RNW, [0, RNW.line.length], False, False, nb=f', nodeB: {pr(pW)}'); road(RSW, [0, RSW.line.length], False, False, na=f', nodeA: {pr(pW)}'); seg(JS, JU, RU.w, RU.sw, 4, (36, 1690), '', ', crosswalkA: false, crosswalkB: false, signalB: false', '금호로 굴다리')
gN, gS, gK = R1(GR.interpolate(6).coords[0]), R1(SR.interpolate(14).coords[0]), R1(NR.interpolate(20).coords[0]); rd += [f'  {{ a: {pr(JG)}, b: {pr(gN)}, width: 14, townGate: true }}, {tag} 정문(독서당로)', f'  {{ a: {pr(JM)}, b: {pr(gS)}, width: 13, townGate: true }}, {tag} 시계탑 쪽 입구', f'  {{ a: {pr(JN)}, b: {pr(gK)}, width: 10, townGate: true }}, {tag} 북쪽 골목']
OLD = '210.2,1128.9>131,1373.7 131,1373.7>10,1702 -168.3,1877.3>-77.3,1791.6 -77.3,1791.6>10,1702 10,1702>105.7,1660.3 105.7,1660.3>205.3,1626.9 205.3,1626.9>297.8,1592.8 297.8,1592.8>388.7,1554.7 388.7,1554.7>478.1,1513.1 478.1,1513.1>566.6,1469.7 566.6,1469.7>659.9,1438.6 659.9,1438.6>745.6,1434.8 745.6,1434.8>828.6,1457.7 828.6,1457.7>909.3,1487.7 909.3,1487.7>988.5,1521.6 988.5,1521.6>1067.2,1556.6 1067.2,1556.6>1146.3,1590.9 210.2,1128.9>344.1,1133.5 344.1,1133.5>478.8,1084.4 478.8,1084.4>633,985 515.8,1519>386.9,1578.7 386.9,1578.7>267.6,1617.4 205.3,1626.9>267.6,1617.4'
OLD = {tuple(tuple(float(v) for v in p.split(',')) for p in q.split('>')) for q in OLD.split()}; NEW = {tuple(tuple(float(v) for v in re.search(k + r': \[([-\d.]+), ([-\d.]+)\]', l).groups()) for k in 'ab') for l in rd}; hit = 0
JSp = (10.0, 1702.0)
rd = [l.replace('sidewalk:', 'noCrossing: true, sidewalk:', 1) if re.search(r'\] (뚝섬로|금호로 → |옥수동 → )', l) else l for l in rd]     # 선로 바로 옆 높은 길 — 자동 건널목이 생기면 땅이 선로 높이로 눌린다
def rf(l):
    global hit; q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if tag in l: return None
    if q: k = tuple(float(v) for v in q.groups()); k = (k[:2], k[2:]); x = k in OLD or k[::-1] in OLD or k in NEW; hit += x; return None if x else l
    return l
edit('ROAD_SEGMENTS', rf, rd); print('지운 옛 도로', hit, '/', len(OLD))
NMS = '|'.join(('금호로 삼거리 바닥', '뚝섬로 → 금호로', '금호로 → 용비교', '금호로 → 옥수동', '옥수동 → 금호로', '뚝섬로 서쪽 오르막', '뚝섬로 동쪽 옹벽길'))
edit('TERRAIN_SHAPES', lambda l: None if tag in l or re.search(rf'name: "(?:{NMS})', l) else l, ['  { name: "%s", %spts: [%s] }, %s' % (n, f'edgeWalls: "{e}", ' if e else 'walls: false, ', ', '.join(f'[{r1(p[0])}, {r1(p[1])}, {p[2]:g}]' for p in P), tag) for n, P, e in SHAPES])
def pl(i, name, g, o, ty='기타', ex=''): gy = low(A, LA, *o) if o == (OX, OZ) else low(B, LB, *o); return f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(o[0])}, z: {r1(o[1])}, y: {round(0 - gy, 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
M_ = (OX, OZ); nl_ = 'noLabel: true, '; add_ = [pl(4200, '힐스테이트 서울숲리버', 'place_힐스테이트서울숲리버', M_, '아파트'), pl(4201, '힐스테이트 서울숲리버 단지', 'place_힐스테이트서울숲리버단지', M_, '기타', nl_), pl(4202, '금호스포츠센터·독서당로 둘레 건물', 'place_금호스포츠센터일대', M_, '기타', nl_), pl(4203, '금호로 서쪽 주택가', 'place_금호로서쪽주택', M_, '기타', nl_), pl(4204, '응봉산', 'place_응봉산', HO, '공원', nl_), pl(4205, '힐스테이트 서울숲리버 간판', 'place_힐스테이트서울숲리버간판', M_, '기타', nl_)]
STOP = {1711: RK2, 1739: RK2, 1712: RK1, 1738: RK1}
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name:', l)
    if tag in l: return None
    if not q: return l
    i = int(q[1])
    if 4200 <= i <= 4205: return None
    if i in STOP:
        r = STOP[i]; v = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); x, z = float(v[1]), float(v[2]); d = r.d((x, z)); a, b_ = r.line.interpolate(d - .5), r.line.interpolate(d + .5); u = np.array((b_.x - a.x, b_.y - a.y)); c = np.array(r.line.interpolate(d).coords[0]); n = np.array((-u[1], u[0])); E = i in (1711, 1712); n = n if (n[0] > 0) == E else -n; e = R1(c + n * (r.w / 2 + 3)); return l[:v.start()] + f'x: {e[0]:g}, z: {e[1]:g}' + l[v.end():]
    return l
edit('PLACES', pf, add_); ring = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
WB = max(geoms(Polygon([JK, JM, (4, 1208), JW]).buffer(0).difference(unary_union([r.buf(0, 1) for r in SURF if r is not RH2]))), key=lambda g: g.area); IC = max(geoms(M24.buffer(3)), key=lambda g: g.area)
fz = [('힐스테이트 서울숲리버 블록', HS), ('응봉산', EB), ('금호로 서쪽 주택가', WB), ('뚝섬로·용비교 자리', IC)]; edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "{n}", style: "empty", pts: {ring(g, .8)} }}, {tag}' for n, g in fz])
PK = [(4210, '응봉산공원', EB.buffer(-2).difference(PG3.buffer(16))), (4211, '응봉신개나리공원', PG3.buffer(13).intersection(EB.buffer(-1)))]; PK = [(i, n, max(geoms(g), key=lambda q: q.area)) for i, n, g in PK]; edit('PARKS', lambda l: None if tag in l else l, [f'  {{ id: {i}, name: "{n}", noPaint: true, pts: {ring(g)} }}, {tag}' for i, n, g in PK])
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1), WB, M24] + [r.buf() for r in SURF]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); K = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l]; K and not K[-1].rstrip().endswith(',') and '//' not in K[-1] and K.__setitem__(-1, K[-1] + ','); c1 = RK2.line.interpolate(RK2.d((59, 1583))); s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K + [f'  {{ x: {r1(c1.x)}, z: {r1(c1.y)} }}, {tag} 금호스포츠센터 앞']) + nl + s[e:]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 차 다니는 단지 길 ──
sm = lambda L, d0, d1, st=14: [tuple(L.interpolate(d).coords[0]) for d in np.linspace(d0, d1, max(2, round((d1 - d0) / st) + 1))]
ga = GR.project(Point(402, 1246)); N0 = R1(GR.interpolate(ga).coords[0]); ln = [[gN] + sm(GR, 12, ga), [N0] + sm(IN1, 12, IN1.project(Point(356, 1316))), sm(IN1, IN1.project(Point(356, 1316)), IN1.project(Point(284, 1430))), sm(IN1, IN1.project(Point(284, 1430)), IN1.length - 4), sm(IN2, 0, IN2.length - 4), [N0] + sm(GR, ga + 8, GR.length) + sm(GRMP, 3, GRMP.length - 6), [gS] + sm(SR, 24, SR.length - 4), [gK] + sm(NR, 34, NR.length - 6)]
t = open(ROOT + 'town_lanes.js', encoding='utf8').read(); t = '\n'.join(l for l in t.split('\n') if 'town: "hillstate"' not in l); k = t.rindex('];'); t = t[:k] + ''.join('  { town: "hillstate", pts: [' + ', '.join(pr(p) for p in q) + '] },\n' for q in ln) + t[k:]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8').write(t)
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|town_lanes|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

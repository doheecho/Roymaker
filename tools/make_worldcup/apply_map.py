# 도로·물·땅 자료·모델·이름표를 게임에 넣는다: python3 apply_map.py 버전 [roads]   다시 돌려도 된다([월드컵경기장] 줄을 새로 쓴다)
import sys, re, gzip, base64
VER = sys.argv[1]; ONLY = 'roads' in sys.argv
from ground import *
from scipy.ndimage import minimum_filter
from layout import _x, _z
TAG = '// [월드컵경기장]'; ID0 = 6300
r1 = lambda v: f'{round(float(v), 1):g}'; r2 = lambda v: f'{round(float(v), 2):g}'
pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
P_ = ROOT + 'map_data.js'; s = open(P_, encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K_[-1].rstrip().endswith((',', '[')) and '//' not in K_[-1]: K_[-1] += ','
    print(name, len(L), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
mine = lambda l: None if TAG in l else l
# ── 도로 ──
CROSS = {('증산로 북쪽', 1), ('증산로 2', 1), ('증산로 3', 0), ('월드컵로 북서', 1), ('월드컵로 1', 0), ('월드컵로 1', 1), ('농수산시장로', 0), ('월드컵북로 1', 1), ('월드컵북로 2', 0), ('성산로 서', 1), ('성산로 동', 0), ('농수산시장로 2', 1), ('증산로 4', 0), ('하늘공원로(평화의공원 앞길)', 0)}
rd = []
for r in R:
    for a, b, sd in r.open: r.cuts += [a, b]
    Q = r.segs(); n = len(Q); deck = r.kind == 'deck'
    for i, (ta, tb, A, B, c) in enumerate(Q):
        m = (ta + tb) / 2; f = ''
        if deck:
            f += f', elevA: 1, elevB: 1, deckA: {r2(A[2])}, deckB: {r2(B[2])}'
            nw = set(r.walls) | {k for a, b, sd in r.open if a - .5 <= m <= b + .5 for k in sd}
            if min(A[2], B[2]) < -43 and 'tunnel' not in r.ex: nw |= set()
            if nw: f += f', noWall: "{"".join(sorted(nw))}"'
            if r.ex: f += ', ' + r.ex
            if max(A[2], B[2]) < -41.5 and 'noPier' not in r.ex: f += ', noPier: true'
        elif r.ex: f += ', ' + r.ex
        for e, end in (('A', 0), ('B', 1)):
            at_end = (i == 0 if end == 0 else i == n - 1)
            if deck or not at_end or (r.name, end) not in CROSS: f += f', crosswalk{e}: false, signal{e}: false'
        rd.append(f'  {{ a: {pr(A)}, b: {pr(B)}, width: {r.w:g}, {"" if c is None else f"curve: {pr(c)}, "}{f"sidewalk: {r.sw:g}, " if r.sw else ""}{"kind: " + chr(34) + "expressway" + chr(34) + ", " if r.exp or r.name == "내부순환로" else ""}{"oneway: 1, " if r.oneway else ""}lanes: {r.lanes}{f} }}, {TAG} {r.name}')
OK_ = {tuple(round(float(v), 1) for v in q) for q in json.load(open(HERE + '/old_roads.json'))}; hit = [0]
def old(l):
    if TAG in l: return None
    q = re.search(r'a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and tuple(round(float(v), 1) for v in q.groups()) in OK_: hit[0] += 1; return None
    return l
edit('ROAD_SEGMENTS', old, rd); print('지운 예전 길', hit[0], '/', len(OK_))
# ── 물: 난지연못, 불광천, 홍제천 ──
pd = [f'  {{ name: "난지연못", level: {POND_L:g}, deep: "#2f6a63", shallow: "#5f9484", pts: [' + ', '.join(pr(p) for p in list(POND.simplify(.8).exterior.coords)[:-1]) + f'] }}, {TAG}']
for nm, Q in (('불광천', SB_), ('홍제천', HJ_)):
    L = spline(np.array([(*D(x, y), l) for x, y, l, a, b in Q])); H = spline(np.array([(*D(x, y), a) for x, y, l, a, b in Q]))[:, 2] * S + 2; t = np.gradient(L[:, :2], axis=0); t /= np.hypot(*t.T)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); st = 12
    for i in range(0, len(L) - 1, st):
        j = min(i + st, len(L) - 1); a = L[i:j + 1:3] if (j - i) % 3 == 0 else L[i:j + 1]; k = list(range(i, j + 1, 3)); k = k if k[-1] == j else k + [j]
        left = [L[q, :2] + n[q] * H[q] for q in k]; right = [L[q, :2] - n[q] * H[q] for q in k][::-1]; pd.append(f'  {{ name: "{nm}", level: {r2(L[i:j + 1, 2].mean())}, deep: "#4d6a5c", shallow: "#7d9480", pts: [' + ', '.join(pr(p) for p in left + right) + f'] }}, {TAG}')
edit('PONDS', mine, pd)
# ── 땅 자료 ──
def cm(A): D__ = np.round(A * 100).astype(np.int32); D__ = np.hstack([D__[:, :1], np.diff(D__, axis=1)]); return base64.b64encode(gzip.compress(D__.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
SU_ = SU.difference(POND.buffer(-.3)); bx = SU.bounds; Q_ = 1.8; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2_, R2_ = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2_)) * S + OX, (S0 + Q_ * np.arange(R2_)) * S + OZ); BF = shapely.contains_xy(SU_, px_, pz_); FL = ghv(px_.ravel(), pz_.ravel()).reshape(px_.shape)
FLw = np.where(shapely.contains_xy(POND.buffer(1), px_, pz_), GP + LIFT, FL)                      # 연못가 바닥은 물 바닥과 섞지 않는다
BM = shapely.contains_xy(SU_.buffer(-3.2), px_, pz_)
LO = minimum_filter(FLw, 7) - .7; DP_ = shapely.contains_xy(SU.buffer(-22), px_, pz_); LD = minimum_filter(FL, 33) - 2.2; LO = np.where(DP_, np.minimum(LO, LD), LO)
near = shapely.contains_xy(POND.buffer(30), px_, pz_); LO = np.where(near, np.minimum(LO, POND_L - 1.6), LO)
tn = shapely.contains_xy(tun.line.buffer(THW + 12, cap_style=2), px_, pz_); LO = np.where(tn, np.maximum(LO, FL - .9), LO)          # 터널 위는 내리지 않는다
def lowat(x, z): return float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))]) if SU_.contains(Point(x, z)) else gh(x, z) - LIFT
GS_ = geoms(SU, 60); rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in GS_]
Ng = nat(_x, _z).reshape(T.shape); dlt = np.abs(T - Ng); w_ = np.where(dlt < .05, 0, 1.); w_ = np.maximum(w_ * 1., 0)
from scipy.ndimage import binary_dilation
ke = binary_dilation(w_ > 0, iterations=3); To = np.where(ke, T, -45.)                 # 안 바뀐 자리는 비워 파일을 줄인다
# 바뀐 자리만 네모(350 raw)로 쪼개 알려 준다: 땅 메시를 잘게 나누는 자리
tl = []; k = 50
for i in range(0, T.shape[0], k):
    for j in range(0, T.shape[1], k):
        m = dlt[i:i + k + 1, j:j + k + 1] > .35
        if m.sum() > 2: a = np.argwhere(m); (i0, j0), (i1, j1) = a.min(0), a.max(0); tl.append([int(v) for v in (TX0 + (j + j0 - 1) * TC, TZ0 + (i + i0 - 1) * TC, TX0 + (j + j1 + 1) * TC, TZ0 + (i + i1 + 1) * TC)])
o = dict(i=[T0, S0, Q_, C2_, R2_], m=[T0, S0, Q_, C2_, R2_], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=rings[0], rings=rings[1:], o=[TX0, TZ0, TC, TNX, TNZ], O=cm(To), W=cm(w_), tiles=tl, holes=[[[round(float(a), 1), round(float(b), 1)] for a, b in list(g.exterior.coords)[:-1]] for g in HOLES])
t_ = '// 서울월드컵경기장·평화의공원 땅 높이 (tools/make_worldcup/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\nexport const WORLDCUP_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'worldcup_ground_data.js', 'w', encoding='utf8').write(t_); print('땅 자료 KB', len(t_) // 1024, '네모', len(tl))
h_ = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in h_ else '\n'
if 'WORLDCUP_GROUND' not in h_:
    def rep(a, b, n=1):
        global h_; assert h_.count(a) >= 1, a; h_ = h_.replace(a, b, n)
    rep('import { MUHAK_GROUND as MH }', f'import {{ WORLDCUP_GROUND as WC }} from "./worldcup_ground_data.js?v={VER}"; // 서울월드컵경기장·평화의공원(부지 안쪽 + 둘레 길·하천){n2}import {{ MUHAK_GROUND as MH }}')
    rep('const INNER_DATA = [', 'const INNER_DATA = [["월드컵경기장", WC], '); rep('export const TOWN_HOLES = SAMBU_GROUND.holes || [];', 'export const TOWN_HOLES = [...(SAMBU_GROUND.holes || []), ...(WC.holes || [])];')
    blk = '''// 월드컵경기장: 증산로·월드컵로·농수산시장로·성산로, 강변북로와 나들목, 불광천·홍제천 둑 높이. 멀어지면 원래 지형으로 돌아간다
const [wcx, wcz, wcc, wccols, wcrows] = WC.o;
let WCO = null, WCW = null;
try { if (INNER.some((t) => t.name === "월드컵경기장")) [WCO, WCW] = await Promise.all([grid(WC.O, wccols), grid(WC.W, wccols)]); } catch (e) { console.warn("[월드컵경기장] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); WCO = null; }
const WC_BOX = WCO ? [wcx, wcz, wcx + (wccols - 1) * wcc, wcz + (wcrows - 1) * wcc] : null; // raw
const wcIn = (x, z) => WC_BOX && x > WC_BOX[0] && x < WC_BOX[2] && z > WC_BOX[1] && z < WC_BOX[3];
const wcW = (x, z) => (wcIn(x, z) && !innerAt(x, z) ? bil(WCW, wccols, wcrows, (x - wcx) / wcc, (z - wcz) / wcc) : 0);
const wcWo = (x, z) => (wcIn(x, z) ? bil(WCW, wccols, wcrows, (x - wcx) / wcc, (z - wcz) / wcc) : 0);
const wcO = (x, z) => bil(WCO, wccols, wcrows, (x - wcx) / wcc, (z - wcz) / wcc);
const wcY = (x, z, y, w) => y + (wcO(x, z) - y) * w;
const wcRegion = (x, z) => (wcW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -57000 - Math.round((wcO(x, z) + 60) / 0.6));

'''.replace('\n', n2)
    rep('// DDP: 둘레 길 높이.', blk + '// DDP: 둘레 길 높이.'); rep('if (!geumbukInside(x, z)) return ', 'if (!geumbukInside(x, z)) return wcRegion(x, z) ?? '); i = h_.index('].filter(Boolean)', h_.index('export const TOWN_BOXES')); h_ = h_[:i] + ', ...(WC_BOX ? WC.tiles : [])' + h_[i:]
    rep('const xw = Math.max(', 'const xw = Math.max(wcW(x, z), ')
    rep(f'  const pc = pcWo(x, z);{n2}', f'  const wc = wcWo(x, z);{n2}  if (wc > 0) return wcY(x, z, base, wc);{n2}  const pc = pcWo(x, z);{n2}'); rep(f'  const pc = pcW(x, z);{n2}', f'  const wc = wcW(x, z);{n2}  if (wc > 0) return wcY(x, z, base, wc) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);{n2}  const pc = pcW(x, z);{n2}')
h_ = re.sub(r'worldcup_ground_data\.js\?v=\w+', f'worldcup_ground_data.js?v={VER}', h_); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h_)
for fn, pat in (('index.html', r'(neighborhood3d\.js\?v=)\w+'), ('neighborhood3d.js', r'(map_data\.js\?v=)\w+'), ('neighborhood3d.js', r'(hanjin_ground\.js\?v=)\w+')): q = open(ROOT + fn, encoding='utf8', newline='').read(); q, k = re.subn(pat, r'\g<1>' + VER, q); print(fn, k); open(ROOT + fn, 'w', encoding='utf8', newline='').write(q)
yy = round(0 - lowat(OX, OZ), 2); add = []
if not ONLY: exec(open(HERE + '/apply_site.py', encoding='utf8').read())
def place(l):
    if TAG in l: return None
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if q and ID0 <= int(q[1]) < ID0 + 80: raise SystemExit('번호 겹침 ' + l[:90])
    return l
edit('PLACES', place, add)
edit('FILL_ZONES', mine, [f'  {{ name: "월드컵경기장 {i + 1}", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(1).exterior.coords)[:-1]) + f'] }}, {TAG}' for i, g in enumerate(GS_)])
PK = [('서울월드컵경기장', [g for g in GS_ if g.centroid.y < D(1300, 850)[1]]), ('평화의공원', [g for g in GS_ if g.centroid.y >= D(1300, 850)[1]])]
WTR = unary_union([LineString(D_(Q[i][:2], Q[i + 1][:2])).buffer(max(Q[i][3], Q[i + 1][3]) * S + 5) for Q in (SB_, HJ_) for i in range(len(Q) - 1)])      # 물 위에는 잔디를 칠하지 않는다
low_ = unary_union([RB.buffer(1), SU.buffer(.6), WTR] + TMR + [LineString(r.L[max(0, i - 1):i + 2, :2]).buffer(r.w / 2 + 1, cap_style=2) for r in DECK if 'tunnel' not in r.ex for i in range(len(r.L)) if r.L[i, 2] < -41])
GREEN = [(None, LineString(D_(*[q[:2] for q in SB_])).buffer(24 * S + 15)), (None, LineString(D_(*[q[:2] for q in HJ_])).buffer(26 * S + 15)), ('매봉산', N(C[:2], (1030, 655), (960, 545), (905, 455), (900, 380), (1000, 280), (1130, 270), (1300, 262), (1455, 300), TN[:2], (1400, 385), TS[:2], N1[:2], PN[:2])), (None, N(PS[:2], S1[:2], (945, 1008), (900, 1066), (800, 1100), (560, 1000), (560, 850), (760, 500), (900, 560), (1020, 660), C[:2])), (None, N((560, 1060), (900, 1090), (866, 1222), (955, 1318), (1085, 1368), (1240, 1297), (1440, 1216), (1440, 1290), (1305, 1355), (1130, 1480), (1000, 1420), (800, 1270), (600, 1130)))]
gp = []; done = Polygon()
for nm, g in GREEN:
    for q in geoms(g.difference(low_).difference(done).buffer(-2).buffer(2).simplify(.8), 700): gp.append(f'  {{ id: {ID0 + 60 + len(gp)}, {f"name: {chr(34)}{nm}{chr(34)}, " if nm else ""}fine: {14 if nm else 9}, pts: [' + ', '.join(pr(v) for v in list(Polygon(q.exterior).exterior.coords)[:-1]) + f'] }}, {TAG}')
    done = done.union(g)
edit('PARKS', mine, gp + [f'  {{ id: {ID0 + 90 + i * 4 + j}, name: "{n}", noPaint: true, pts: [' + ', '.join(pr(v) for v in list(g.simplify(1).exterior.coords)[:-1]) + f'] }}, {TAG}' for i, (n, L) in enumerate(PK) for j, g in enumerate(L)])
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T_ = json.loads(m.group(1)); no = unary_union([g.buffer(1) for g in SITE] + [RB]); T2 = [t for t in T_ if not no.contains(Point(t[:2]))]; print('나무', len(T_), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T_) != len(T2) else m.group(1)) + s[m.end(1):]
open(P_, 'w', encoding='utf8', newline='').write(s)

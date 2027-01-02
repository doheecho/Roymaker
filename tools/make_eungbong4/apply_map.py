# 네 단지: 땅 높이 자료(eungbong4_ground_data.js)와 도로·장소·정류장·나무를 게임에 넣는다. 다시 돌려도 된다
# 쓰는 법: python3 apply_map.py 버전 [모델ver]   (build.py·pack_all.sh 다음)
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1]; MV = sys.argv[2] if len(sys.argv) > 2 else 'a'
def cm(A): D0 = np.round(A * 100).astype(np.int32); D0 = np.hstack([D0[:, :1], np.diff(D0, axis=1)]); return base64.b64encode(gzip.compress(D0.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0_, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0_) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0_ + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45
BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6)); _rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_); BM &= ~(_rim & (OT - .45 < FL - .1))      # 가장자리 한 뼘은 길 높이 그대로
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
C_ = 2; b = unary_union([r_.buf(FALL + 10) for r_ in ROADS]).bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3; ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
_ix = lambda x, z: (int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0_) / Q_)))
ground_at = lambda x, z: float(LO[_ix(x, z)]) if SITE.contains(Point(x, z)) and BM[_ix(x, z)] else float(outer(x, z)[0])
rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in BLOCKS]
o = dict(i=[T0_, S0, Q_, C2, R2], m=[T0_, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
t = '// 응봉신동아·금호현대·대림2차·행당신동아 땅 높이 (tools/make_eungbong4/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const EUNGBONG4_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'eungbong4_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
# ── hanjin_ground.js ──
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'EUNGBONG4_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { GEUMBUK_GROUND as B }', f'import {{ EUNGBONG4_GROUND as E4 }} from "./eungbong4_ground_data.js?v={VER}"; // 응봉신동아·금호현대·대림2차·행당신동아(부지 셋 + 독서당로·59길·63길 둘레)\n'); ins('const INNER_DATA = [', '["응봉네단지", E4], ', True)
    ins('// 성동고 일대: 새 골목길', '''// 응봉네단지: 독서당로·59길·63길 둘레 높이. 다른 단지 둘레 땅 위에 마지막으로 얹는다(단지 부지 안에서는 비중 0)
const [e4x, e4z, e4c, e4cols, e4rows] = E4.o;
let E4O = null, E4G = null;
try { if (INNER.some((t) => t.name === "응봉네단지")) [E4O, E4G] = await Promise.all([grid(E4.O, e4cols), grid(E4.W, e4cols)]); } catch (e) { console.warn("[응봉네단지] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); E4O = null; }
const E4_BOX = E4O ? [e4x, e4z, e4x + (e4cols - 1) * e4c, e4z + (e4rows - 1) * e4c] : null; // raw
const e4W = (x, z) => (E4_BOX && x > E4_BOX[0] && x < E4_BOX[2] && z > E4_BOX[1] && z < E4_BOX[3] && !innerAt(x, z) ? bil(E4G, e4cols, e4rows, (x - e4x) / e4c, (z - e4z) / e4c) : 0);
const e4O = (x, z) => bil(E4O, e4cols, e4rows, (x - e4x) / e4c, (z - e4z) / e4c);
const e4Region = (x, z) => (e4W(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -38000 - Math.round((e4O(x, z) + 60) / 0.6));

''')
    for a_, b_ in (('return pcRegion(x, z) ??', 'return e4Region(x, z) ?? pcRegion(x, z) ??'), ('SR_BOX].filter', 'SR_BOX, E4_BOX].filter'), ('const xw = Math.max(pcW(x, z), ', 'const xw = Math.max(e4W(x, z), pcW(x, z), '), ('export function hanjinOuterY(', 'export function hanjinOuterY(x, z, base) { const y = hanjinOuterY1(x, z, base), w = e4W(x, z); return w > 0 ? y + (e4O(x, z) - y) * w : y; }\nfunction hanjinOuterY1('), ('export function hanjinGroundY(', 'export function hanjinGroundY(x, z, base) { const y = hanjinGroundY1(x, z, base), w = e4W(x, z); return w > 0 ? y + (e4O(x, z) - y) * w - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0) : y; }\nfunction hanjinGroundY1(')):
        if h.count(a_) != 1 and 'filter' in a_: a_ = re.search(r'\w+_BOX\]\.filter', h)[0]; b_ = a_.replace('].filter', ', E4_BOX].filter')
        assert h.count(a_) == 1, (a_, h.count(a_)); h = h.replace(a_, b_)
h = re.sub(r'(eungbong4_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [응봉네단지]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
SW2 = ', swStyle: "twotone"'; rd = []; XA, XB = (1240.9, 209.1), (1407.0, -37.4)
def row(a, b_, k, w, sw, lanes, nm, fa=True, fb=True, ex=''): rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {sw:g}, lanes: {lanes}{ex}{SW2}' + ('' if fa else ', crosswalkA: false, signalA: false') + ('' if fb else ', crosswalkB: false, signalB: false') + f' }}, {tag} {nm}')
for r_ in ROADS:
    n = len(r_.segs)
    for i, (a, b_, k) in enumerate(r_.segs): row(a, b_, k, r_.w, r_.sw, r_.lanes, r_.name, i == 0 and r_ is not R_59 and r_ is not R_D and r_ is not R_DN, False)
row(XA, N_X, None, 30, 7, 8, '독서당로(63길 갈림목 남쪽)', True, False); row(N_X, XB, None, 30, 7, 8, '독서당로(63길 갈림목 북쪽)', False, True)
OLD = json.load(open(os.path.join(HERE, 'old_roads.json'))); fz = lambda a, b_: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b_))); KS = {fz(*q[:2]) for q in OLD} | {fz(XA, XB)}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and tag in l: return None
    if q and fz((q[1], q[2]), (q[3], q[4])) in KS: hit.append(l); return None
    return l
edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit), '/', len(KS))
CEN = json.load(open(os.path.join(HERE, 'centers.json'))); ID0 = 4480
def pl(i, name, g, c, ty, h=0., fl=1, ex='', share=''): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(h - ground_at(round(c[0], 1), round(c[1], 1)), 2):g}, {ex}model: "models/place_{g}.glb", ver: "{MV}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked"{share} }}, {tag}'
nol = 'noLabel: true, '; NM = {'A': ('응봉신동아', '신동아아파트(응봉)'), 'H': ('금호현대', '금호현대아파트'), 'D': ('응봉대림2차', '대림2차아파트'), 'B': ('행당신동아', '신동아아파트(행당)')}
add_ = [pl(ID0, '응봉 신동아 단지', '응봉신동아단지', CEN['land_A'], '기타', ex=nol), pl(ID0 + 1, '금호현대 단지', '금호현대단지', CEN['land_H'], '기타', ex=nol), pl(ID0 + 32, '대림2차 단지', '응봉대림2차단지', CEN['land_D'], '기타', ex=nol), pl(ID0 + 2, '행당 신동아 단지', '행당신동아단지', CEN['land_B'], '기타', ex=nol),
    pl(ID0 + 3, '시온성교회·신동아상가', '응봉신동아상가', CEN['sangaA'], '상가', fl=3), pl(ID0 + 4, '응봉파출소', '응봉파출소', CEN['police'], '기타', fl=3), pl(ID0 + 5, '현대종합상가', '현대종합상가', CEN['sangaH'], '상가', fl=4), pl(ID0 + 6, '천성교회', '천성교회', CEN['church'], '교회' if 'type: "교회"' in s else '기타', fl=7), pl(ID0 + 7, '응봉 네 단지 간판', '응봉네단지간판', (OX, OZ), '기타', ex=nol)]
for i, (k, t_) in enumerate(TW.items()): no = k[1:]; lab = k in ('A103', 'H106', 'D102', 'B104'); add_.append(pl(ID0 + 8 + i, NM[k[0]][1] if lab else f'{NM[k[0]][1]} {no}동', NM[k[0]][0] + no, t_['c_'], '아파트', t_['h'], max(q['nf'] for q in t_['B']), '' if lab else nol, share=', texShare: "eungbong4"'))
IDS = set(range(ID0, ID0 + 9 + len(TW))); OL = [LineString([bz(a, b_, c or tuple((np.array(a) + b_) / 2), t_) for t_ in np.linspace(0, 1, 30)]) for a, b_, c in [(q[0], q[1], q[2]) for q in OLD[:7]]]; SF = os.path.join(HERE, 'stops.json'); STOPS = json.load(open(SF)) if os.path.exists(SF) else {}; mv = {}
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if not q: return l
    if tag in l: return None
    i = int(q[1]); assert i not in IDS, '번호 겹침: ' + l[:120]
    m_ = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l)
    if 'type: "버스정류장"' not in l or not m_ or not OL: return l
    p = np.array((float(m_[1]), float(m_[2])))
    if i == 341 and tuple(p) == (1143.9, 405.3): return l.replace('x: 1143.9, z: 405.3', 'x: 1141.1, z: 404.2')      # 대림2차 앞 길을 서쪽으로 2m 옮긴 만큼
    if i in (451, 1748):                                    # 옮겨 둔 정류장: 새 가운데선 옆에 다시 붙인다
        v = R_D.line.project(Point(p)); a, b_ = [np.array(R_D.line.interpolate(v + e).coords[0]) for e in (-1, 1)]; u = (b_ - a) / np.hypot(*(b_ - a)); n = np.array((-u[1], u[0])); c = (a + b_) / 2; n = n if (p - c) @ n > 0 else -n; c = c + n * (R_D.hw - 1.4); return l.replace(f'x: {m_[1]}, z: {m_[2]}', f'x: {r1(c[0])}, z: {r1(c[1])}')
    if str(i) in STOPS and STOPS[str(i)][0] != [float(v) for v in p]: return l      # 이미 옮겼다
    oln = min(OL, key=lambda v: v.distance(Point(p))); d = oln.distance(Point(p))
    if d > 30: return l
    s0 = oln.project(Point(p)); a, b_ = [np.array(oln.interpolate(np.clip(s0 + e, 0, oln.length)).coords[0]) for e in (-1, 1)]; u = (b_ - a) / np.hypot(*(b_ - a)); c0 = (a + b_) / 2; side = np.sign(u[0] * (p - c0)[1] - u[1] * (p - c0)[0])
    s1 = R_D.line.project(Point(c0)); s1 = np.clip(s1, 25, R_D.L - 25); a, b_ = [np.array(R_D.line.interpolate(s1 + e).coords[0]) for e in (-1, 1)]; u2 = (b_ - a) / np.hypot(*(b_ - a)); side = side if np.dot(u, u2) > 0 else -side; c = (a + b_) / 2 + side * np.array((-u2[1], u2[0])) * (R_D.hw - 1.4)
    rot = re.search(r'rotationDeg: ([-\d.]+)', l); da = degrees(atan2(u2[1], u2[0]) - atan2(u[1], u[0])); l = l.replace(f'x: {m_[1]}, z: {m_[2]}', f'x: {r1(c[0])}, z: {r1(c[1])}'); mv[str(i)] = [[float(v) for v in p], [round(float(v), 1) for v in c]]
    return l.replace(rot[0], f'rotationDeg: {r1(((float(rot[1]) - da + 180) % 360) - 180)}') if rot else l
edit('PLACES', pf, add_); print('옮긴 정류장', mv); json.dump({**STOPS, **mv}, open(SF, 'w'))
ring_ = lambda g, t_=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t_).exterior.coords)[:-1]) + ']'
edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "응봉 네 단지", style: "empty", pts: {ring_(g)} }}, {tag}' for g in BLOCKS])
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r_.buf() for r_ in ROADS]); T2 = [t_ for t_ in T9 if not no.contains(Point(t_[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {tag} {n}' for r_, p, n in ((R_D, (1322, 2085), '현대종합상가 앞'), (R_59, (1112, 1684), '신동아 주차장 앞')) for q in [r_.line.interpolate(r_.line.project(Point(D(*p))))]]; K = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l]
if K and not K[-1].rstrip().endswith(',') and '//' not in K[-1]: K[-1] += ','
s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K + cw) + nl + s[e:]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

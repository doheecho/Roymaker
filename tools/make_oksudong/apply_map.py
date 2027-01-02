# 옥수동 블록: 땅 높이 자료(oksudong_ground_data.js)와 도로·장소·정류장·차 길을 게임에 넣는다. 다시 돌리면 [옥수동] 줄을 지우고 새로 넣는다
# 쓰는 법: python3 apply_map.py 버전 [굽은폴더]   (build.py 다음. 굽은폴더의 manifest.json에서 모델 자리를 읽는다)
import gzip, base64, sys, re
from ground import *
from scipy.ndimage import minimum_filter
from shapely.ops import substring
VER = sys.argv[1]; BO = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/w/p'; tag = '// [옥수동]'; MAN = json.load(open(BO + '/manifest.json', encoding='utf8'))['man']; ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
sm = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1)); FD = 9.
def road_ow(x, z, G=None):                                       # 큰길 높이와 비중(길에서 멀어지면 0)
    return pubh(x, z), sm(1.06 - shapely.distance(PUBO if G is None else G, shapely.points(x, z)) / FD)
def outer(x, z): o, w = road_ow(x, z, PUBB); return nat(x, z) * (1 - w) + o * w
bx = SITE.bounds; Q_ = 1.; T0, S0 = floor(bx[0]) - 2, floor(bx[1]) - 2; C2, R2 = int((bx[2] + 2 - T0) / Q_) + 2, int((bx[3] + 2 - S0) / Q_) + 2
lx, lz = np.meshgrid(T0 + Q_ * np.arange(C2), S0 + Q_ * np.arange(R2)); BF = shapely.contains_xy(SITE, lx, lz)
FL = np.zeros(lx.shape); m = shapely.contains_xy(SITE.buffer(5), lx, lz); FL[m] = gha(lx[m], lz[m]); OT = np.full(lx.shape, -99.); OT[BF] = outer(lx[BF], lz[BF]) + .45
BM = shapely.contains_xy(SITE.buffer(-2.2), lx, lz) | (BF & (OT > FL - .6)); rim = BF & ~shapely.contains_xy(SITE.buffer(-.9), lx, lz); BM &= ~(rim & (OT - .45 < FL - .1))
LO = minimum_filter(np.where(BF, FL, 999), 5) - .7; LO = np.where(LO > 900, FL - .7, LO)
_se = BF & (shapely.distance(SE, shapely.points(lx, lz)) < 6.6); BM |= _se; LO[_se] = np.minimum(LO[_se], SEH - 1.3)      # 옹벽 안쪽 땅이 벽을 뚫고 나오지 않게
_L7 = np.array(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thehill_seam.json')))['lane']); _l7 = LineString([R2L(*p[:2]) for p in _L7]); _d7 = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(_l7.coords), axis=0).T))]; _q7 = shapely.points(lx, lz); _t7 = BF & (shapely.distance(_l7, _q7) < 5.6 / S + 6)
BM |= _t7; LO[_t7] = np.minimum(LO[_t7], np.interp(shapely.line_locate_point(_l7, _q7[_t7]), _d7, _L7[:, 2]) - 1.3)      # 한남더힐 윗길(37길) 서쪽 옹벽도 같은 까닭
C_ = 2.; b = PUBO.buffer(FD + 3).bounds; gx, gz = floor(b[0] * S + OX), floor(b[1] * S + OZ); nc, nr = int((b[2] * S + OX - gx) / C_) + 3, int((b[3] * S + OZ - gz) / C_) + 3; ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr))
O, W = [a.reshape(nr, nc) for a in road_ow((ox_.ravel() - OX) / S, (oz_.ravel() - OZ) / S)]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
def ground_at(x, z):                                     # raw → 게임이 답할 땅 높이
    l = R2L(x, z); i, j = int(round((l[1] - S0) / Q_)), int(round((l[0] - T0) / Q_)); return float(LO[i, j]) if 0 <= i < R2 and 0 <= j < C2 and BM[i, j] else float(outer(*l)[0])
rings = [[[round(x, 2), round(y, 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
t = '// 옥수동(옥수극동·극동그린·옥수삼성·한남하이츠·옥수하이츠·시범아파트·옥정중·옥정초·둘레 주택가) 땅 높이 (tools/make_oksudong/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 독서당로·한림말길·한림말3길(raw 2) O=길 높이, W=비중. edge/rings: 길로 나뉜 네 블록\nexport const OKSUDONG_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'oksudong_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'OKSUDONG_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { DDP_GROUND as DP }', f'import {{ OKSUDONG_GROUND as OK }} from "./oksudong_ground_data.js?v={VER}"; // 옥수동 블록(길로 나뉜 네 블록 + 독서당로·한림말길·한림말3길)\n'); ins('const INNER_DATA = [', '["옥수동", OK], ', True)
    ins('// DDP: 둘레 길 높이', '''// 옥수동: 새로 놓은 독서당로·한림말길·한림말3길 높이. 길에서 멀어지면 원래 지형으로 돌아간다
const [okx, okz, okc, okcols, okrows] = OK.o;
let OKO = null, OKW = null;
try { if (INNER.some((t) => t.name === "옥수동")) [OKO, OKW] = await Promise.all([grid(OK.O, okcols), grid(OK.W, okcols)]); } catch (e) { console.warn("[옥수동] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); OKO = null; }
const OK_BOX = OKO ? [okx, okz, okx + (okcols - 1) * okc, okz + (okrows - 1) * okc] : null; // raw
const okIn = (x, z) => OK_BOX && x > OK_BOX[0] && x < OK_BOX[2] && z > OK_BOX[1] && z < OK_BOX[3];
const okWo = (x, z) => (okIn(x, z) ? bil(OKW, okcols, okrows, (x - okx) / okc, (z - okz) / okc) : 0); // 부지 안도 길 높이로 답한다(입구 앞자락 경사 계산용)
const okW = (x, z) => (okIn(x, z) && !innerAt(x, z) ? okWo(x, z) : 0);
const okO = (x, z) => bil(OKO, okcols, okrows, (x - okx) / okc, (z - okz) / okc);
const okY = (x, z, y, w) => y + (okO(x, z) - y) * w;
const okBase = (x, z, base) => { const b = base + shiftY(x, z), t = thWo(x, z); return t > 0 ? thY(x, z, b, t) : b; }; // 독서당로 남쪽은 한남더힐 땅 위에 얹는다
const okRegion = (x, z) => (okW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -39000 - Math.round((okO(x, z) + 60) / 0.6));

''')
    ins('if (!geumbukInside(x, z)) return ', 'okRegion(x, z) ?? ', True); ins('].filter(Boolean); // 단지별', ', OK_BOX'); ins('const xw = Math.max(', 'okW(x, z), ', True)
    def fn(pat, new):                                    # 여러 줄로 된 (Y 또는 Y1) 함수 첫머리에 넣는다
        global h; m = re.search(pat, h); assert m, pat; h = h[:m.end()] + new + h[m.end():]
    fn(r'(?:export )?function hanjinOuterY1?\(x, z, base\) \{\r?\n', '  const ok = okWo(x, z);\n  if (ok > 0) return okY(x, z, okBase(x, z, base), ok);\n'); fn(r'(?:export )?function hanjinGroundY1?\(x, z, base\) \{\r?\n', '  const ok = okW(x, z);\n  if (ok > 0) return okY(x, z, okBase(x, z, base), ok) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n')
h = re.sub(r'(oksudong_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; raw_ = lambda p: (p[0] * S + OX, p[1] * S + OZ); pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L_ = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L_) if k is not None]
    if add and not K_[-1].split('//')[0].rstrip().endswith((',', '[')): q = K_[-1].split('//', 1); K_[-1] = q[0].rstrip() + ',' + (' //' + q[1] if len(q) > 1 else '')
    print(name, len(L_), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
# 길: 마디(입구)에서 나누고, 토막마다 2차 곡선으로
N_ = lambda p: tuple(R2L(*p)); GATES = []                # (단지 길, 단지 쪽 끝, 큰길 선, 거리)
LINES = dict(DOK=(DOK, 12.5 / S, 6 / S), HAN=(HAN.line, HAN.hw, HAN.sw), H3=(H3.line, H3.hw, H3.sw))
for r in RD:
    for k in (0, -1):
        q = Point(r.node[k]); c = [(l.distance(q) - w - sw, n) for n, (l, w, sw) in LINES.items() if l.distance(q) < w + sw + 2.6]
        if c and (r.name, k) not in (('h_w', 0), ('s_a', 0), ('r39', -1), ('d_e', 0), ('d_e', -1)): n = min(c)[1]; GATES.append([r, k, n, LINES[n][0].project(q)])
JN = {n: [0., l.length] for n, (l, _, _) in LINES.items()}; L_DN, L_JL = DOKR.line.length, DOK.project(Point(R2L(*JL))); JN['DOK'] = [0., L_DN, L_JL, DOK.project(Point(L(JW)) if JW[1] < 1500 else Point(R2L(*JW)))]
for g in GATES:
    l = JN[g[2]]; c = min(l, key=lambda v: abs(v - g[3]))
    if abs(c - g[3]) < 7: g[3] = c
    else: l.append(g[3])
XY = {}; snap = {'DOK': {0.: (-1211., 1814.), L_DN: DN0, L_JL: JL}, 'HAN': {HAN.line.length: (-1067.1, 2297.)}, 'H3': {0.: (-1211., 1814.), H3.line.length: (-1067.1, 2297.)}}
jd = [v for v in JN['DOK'] if abs(v - DOK.project(HAN.line.interpolate(0))) < 7][0]; snap['HAN'][0.] = raw_(DOK.interpolate(jd).coords[0])
def at(n, d): return snap[n].get(d) or raw_(LINES[n][0].interpolate(d).coords[0])
def fit(n, a, b_):                                       # [a,b] 토막 → 곡선 토막들
    l = LINES[n][0]; P0, P2 = np.array(at(n, a)), np.array(at(n, b_)); q = np.array([raw_(l.interpolate(v).coords[0]) for v in np.linspace(a, b_, 13)]); t_ = np.linspace(0, 1, 13)[:, None]; B1 = 2 * t_ * (1 - t_); K1 = ((q - (1 - t_) ** 2 * P0 - t_ ** 2 * P2) * B1).sum(0) / (B1 ** 2).sum()
    e = np.abs((1 - t_) ** 2 * P0 + B1 * K1 + t_ ** 2 * P2 - q).max()
    if (e > .55 or b_ - a > 75) and b_ - a > 16: c = (a + b_) / 2; return fit(n, a, c) + fit(n, c, b_)
    return [(P0, P2, K1)]
rd_ = []; CROSS = {('DOK', round(jd, 1)), ('HAN', 0.)}; ATTR = {'DOK': ('독서당로', 25, 6, 4), 'HAN': ('한림말길', 14, 4, 2), 'H3': ('한림말3길', 9, 2, 2)}
yd = H3.line.project(Point(L((2123, 937))))
for n in LINES:
    v = sorted(JN[n]); nm, w, sw, la = ATTR[n]
    for a, b_ in zip(v, v[1:]):
        F = fit(n, a, b_); d = a
        for i, (p, q, k) in enumerate(F):
            f = ''; ends = (('A', a if i == 0 else None), ('B', b_ if i == len(F) - 1 else None))
            for e, dd in ends:
                real = dd is not None and (dd in (0., LINES[n][0].length) or (n, round(dd, 1)) in CROSS)
                if not real: f += f', crosswalk{e}: false, signal{e}: false'
            ex = ', kind: "school"' if n == 'H3' and a + (b_ - a) * (i + .5) / len(F) > yd else ''
            rd_.append(f'  {{ a: {pr(p)}, b: {pr(q)}, width: {w if not (n == "DOK" and a >= L_DN - .01) else 24}, curve: {pr(k)}, sidewalk: {sw if not (n == "DOK" and a >= L_DN - .01) else 3}{ex}, lanes: {la}' + (', swStyle: "twotone"' if n == 'DOK' and a >= L_DN - .01 else '') + f'{f} }}, {tag} {nm}')
GP = []                                                  # 입구 토막
for r, k, n, d in GATES:
    l, w, sw = LINES[n]; ln = r.line if k == 0 else LineString(list(r.line.coords)[::-1]); j = next((v for v in np.arange(0, ln.length, .25) if l.distance(ln.interpolate(v)) > w + sw + .5), 0.); GP.append((r.name, k, at(n, d), raw_(ln.interpolate(j).coords[0]))); rd_.append(f'  {{ a: {pr(GP[-1][2])}, b: {pr(GP[-1][3])}, width: {round(2 * r.hw * S, 1):g}, sidewalk: 0, townGate: true }}, {tag} {r.name} 입구')
_r = RBY['d_e']; _v = next(v for v in np.arange(0, 40, .25) if DOK2.distance(_r.line.interpolate(_r.line.length - v)) > DOKW2 + .5); GP.append(('d_e', -1, JF, raw_(_r.line.interpolate(_r.line.length - _v).coords[0]))); rd_.append(f'  {{ a: {pr(JF)}, b: {pr(GP[-1][3])}, width: {round(2 * _r.hw * S, 1):g}, sidewalk: 0, townGate: true }}, {tag} 독서당로 동쪽 윗길 남쪽')
for nm_, a, e in (('h_main', (-1067.1, 2297), None),):   # 한림말길 동쪽 끝(옥수역 쪽 길)에 닿는 옥수하이츠 어귀
    r = RBY[nm_]; p = np.array(raw_(r.node[0])); GP.append((nm_, 0, a, tuple(p))); rd_.append(f'  {{ a: {pr(a)}, b: {pr(p)}, width: {round(2 * r.hw * S, 1):g}, sidewalk: 0, townGate: true }}, {tag} {nm_} 입구')
fr = lambda a, c: frozenset(((round(float(a[0]), 1), round(float(a[1]), 1)), (round(float(c[0]), 1), round(float(c[1]), 1))))
OLD = [((-1211, 1814), (-1473.9, 1940.3)), ((-1473.9, 1940.3), (-1683.8, 2111.6)), ((-1683.8, 2111.6), (-1796, 2396.7)), ((-1796, 2396.7), (-1764.8, 2478.3)), ((-1200, 2330), (-1067.1, 2297)), ((-1067.1, 2297), (-1089.6, 2196)), ((-1089.6, 2196), (-1144.5, 2108.5)), ((-1144.5, 2108.5), (-1197.7, 2019.7)), ((-1197.7, 2019.7), (-1211.6, 1917.6)), ((-1211.6, 1917.6), (-1211, 1814)), ((-1796, 2396.7), (-1794.8, 2327.6))]; KS = {fr(*q) for q in OLD}; TH1 = fr(DN0, JL); hit = []
assert '[한남더힐]' in s, '한남더힐(tools/make_thehill/apply_map.py)을 먼저 넣는다'
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and '[한남더힐] 독서당로' in l and fr((q[1], q[2]), (q[3], q[4])) == TH1: return None      # 첫 토막은 입구 마디에서 나눠 다시 놓는다
    if q and tag not in l and fr((q[1], q[2]), (q[3], q[4])) in KS: hit.append(l); return None
    return None if tag in l else l
edit('ROAD_SEGMENTS', rf, rd_); print('지운 옛 길', len(hit), '/', len(OLD))
# 장소
cen = lambda n: [m for m in MAN if m['n'] == n][0]; add_ = []; LAB = {}
NAMES_ = {'옥정중학교': ('옥정중학교', '학교', (1180, 1140)), '옥정초등학교': ('서울옥정초등학교', '학교', (1990, 1190)), '옥수동성당': ('옥수동성당', '교회', None), 'GS칼텍스': ('GS칼텍스 주유소', '상가', None), '한남더리버오피스텔': ('한남더리버', '상가', None), '레미테지': ('레미테지', '아파트', None)}
def nice(n):
    for a, b_ in (('극동그린', '극동그린아파트 '), ('극동옥정아파트', '극동옥정아파트'), ('극동', '옥수극동아파트 '), ('옥수삼성', '옥수삼성아파트 '), ('한남하이츠빌라', '한남하이츠 '), ('한남하이츠', '한남하이츠아파트 '), ('옥수하이츠', '옥수하이츠아파트 '), ('시범', '시범아파트 ')):
        if n.startswith(a): return b_ + n[len(a):]
import towers as TW
for i, m in enumerate(MAN):
    x, z = round(m['x'], 1), round(m['z'], 1); tw = m['n'] in TW.T; nf = TW.T[m['n']][2] if tw and isinstance(TW.T[m['n']][2], int) else 1; y = m['h'] - ground_at(x, z)
    add_.append(f'  {{ id: {5400 + i}, name: "{nice(m["n"]) if tw else "옥수동 " + m["n"]}", floors: {nf}, type: "{"아파트" if tw else "기타"}", x: {x:g}, z: {z:g}, y: {round(y, 2):g}, ' + ('' if tw else 'noLabel: true, ') + f'model: "models/{m["f"]}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", texShare: "oksudong", ver: "{VER[-5:]}" }}, {tag}')
import landmarks as LM_
LB = [('옥정중학교', '학교', (1180, 1140), 5), ('서울옥정초등학교', '학교', (1900, 1120), 4), ('옥정교육문화관', '체육관', (1916, 1206), 3), ('옥수동성당', '교회', None, 3), ('GS칼텍스 주유소', '상가', (888, 1360), 1), ('한남더리버', '상가', None, 10), ('옥수동주민센터', '기타', (1352, 480), 5), ('옥수종합사회복지관', '기타', (1187, 1420), 4), ('스타벅스 옥수점', '카페', (1335, 660), 6), ('하나은행', '은행', (2330, 1175), 4), ('중앙농협', '은행', (1041, 1004), 3), ('옥수극동상가', '상가', (1030, 788), 5), ('옥수행복탁구장', '상가', (1740, 1320), 5)]
pos = {'옥수동성당': LM_.LMB[5].centroid, '한남더리버': LM_.LMB[6].centroid}
for i, (n, ty, p, fl) in enumerate(LB): q = raw_(L(p) if p else (pos[n].x, pos[n].y)); add_.append(f'  {{ id: {5490 + i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(q[0])}, z: {r1(q[1])} }}, {tag} 이름표만')
IDS = {int(re.search(r'id: (\d+)', l)[1]) for l in add_}; RS = Polygon([raw_(p) for p in OUTER.exterior.coords]).buffer(14); nst = []
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l and 'id: ' in l: return None
    if not q: return l
    if int(q[1]) in IDS: raise SystemExit('번호 겹침: ' + l[:120])
    if int(q[1]) in (459, 460, 461, 462, 1696, 1698, 1764, 1765, 1766, 1767):      # 정류장을 새 보도 위로
        m = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); p = np.array(R2L(float(m[1]), float(m[2]))); rt = float(re.search(r'rotationDeg: ([-\d.]+)', l)[1]); d = DOK.project(Point(p)); a, b_ = [np.array(DOK.interpolate(d + e).coords[0]) for e in (-1, 1)]; u = (b_ - a) / np.hypot(*(b_ - a)); n = np.array((-u[1], u[0])); n = n if n @ (-sin(radians(rt)), -cos(radians(rt))) > 0 else -n
        c = raw_((a + b_) / 2 + n * (12.5 + 3.2) / S); nst.append((int(q[1]), m[0], [round(v, 1) for v in c])); l = l.replace(m[0], f'x: {r1(c[0])}, z: {r1(c[1])}', 1); l = re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {round(degrees(atan2(-n[0], -n[1])), 1):g}', l)
    return l
from math import atan2, degrees, radians, sin, cos
edit('PLACES', pf, add_); print('정류장', nst)
ring = lambda g, t=.5: '[' + ', '.join(pr(raw_(v)) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "옥수동", style: "empty", pts: {ring(g)} }}, {tag}' for g in geoms(SITE)])
# 지형 도형: 옥수역 서쪽 비탈은 이제 부지 안이다
RSITE = unary_union([Polygon([raw_(p) for p in g.exterior.coords]) for g in geoms(SITE)]); RPUB = shapely.affinity.affine_transform(PUBB, [S, 0, 0, S, OX, OZ]); nq = []
def tf(l):
    if tag in l: return None
    if '"옥수역 두무개길 비탈"' in l and RSITE.contains(Polygon([(float(a), float(b_)) for a, b_ in re.findall(r'\[(-?[\d.]+), (-?[\d.]+)', l)]).centroid): return None      # 부지 안 네 토막만
    if 'name: "옥수역 서쪽 비탈"' in l: return f'  {{ name: "옥수역 서쪽 비탈", walls: false, pts: [[-1168, 2838.8, -45.2], [-1204.8, 2812.1], [-1312, 2950], [-1275, 2984.3, -43.1]] }}, // 북쪽 절반은 옥수동 부지'
    if 'name: "옥수역 사거리 터(평지)"' in l and 'walls' not in l:
        g = Polygon([(float(a), float(b_)) for a, b_ in re.findall(r'\[(-?[\d.]+), (-?[\d.]+)\]', l)]).difference(unary_union([RSITE, RPUB]).buffer(.3)).buffer(-.5).buffer(.5); g = max(geoms(g, 20), key=lambda q: q.area).simplify(.3); nq.append(g.area); return f'  {{ name: "옥수역 사거리 터(평지)", walls: false, h: -47, pts: [' + ', '.join(pr(p) for p in list(g.exterior.coords)[:-1]) + '] }, // 서쪽 끝은 옥수동 부지'
    return l
_l = np.array([raw_(SE.interpolate(d).coords[0]) for d in np.linspace(0, SE.length, int(SE.length * S / 24) + 2)]); _t = np.gradient(_l, axis=0); _t /= np.hypot(*_t.T)[:, None]; _n = np.c_[-_t[:, 1], _t[:, 0]]; _n *= 1 if RSITE.contains(Point(_l[len(_l) // 2] + _n[len(_l) // 2] * 8)) else -1; _h = -47 + 3.9 * np.clip((_l[:, 1] - 2719.7) / (2984.3 - 2719.7), 0, 1)
_p3 = lambda p, h_: f'[{r1(p[0])}, {r1(p[1])}, {round(float(h_), 1):g}]'; STRIP = []      # 옥수역 도형과 부지 사이 틈. 앞에 두어 옥수역 도형이 이긴다. 토막끼리 조금 겹친다(딱 맞닿으면 이음매로 땅이 솟는다)
for i in range(len(_l) - 1):
    e0, e1 = (6 if i == 0 else 2.5), (6 if i == len(_l) - 2 else 2.5); v = _l[i + 1] - _l[i]; v /= np.hypot(*v); a_, b_ = _l[i] - v * e0, _l[i + 1] + v * e1; STRIP.append('  { name: "옥수동 옹벽 밑", walls: false, pts: [' + ', '.join((_p3(a_ + _n[i] * 9, _h[i]), _p3(b_ + _n[i + 1] * 9, _h[i + 1]), _p3(b_ - _n[i + 1] * 20, _h[i + 1]), _p3(a_ - _n[i] * 20, _h[i]))) + f'] }}, {tag}')
# 한남더힐과 맞닿는 39길 남쪽 선도 같은 까닭으로 띠를 깐다(두 도형 사이 실틈으로 옛 땅이 바늘처럼 솟았다)
_9 = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'make_thehill', 'gil39.json'))); _r9 = np.array(_9['road']); _D9 = LineString(_9['div']); _v9 = np.array([_D9.interpolate(d).coords[0] for d in np.linspace(0, _D9.length, int(_D9.length / 12) + 2)]); _h9 = [_r9[np.argmin(np.hypot(_r9[:, 0] - p[0], _r9[:, 1] - p[1])), 2] - 1.6 for p in _v9]
_T9 = np.array([p for p in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'thehill_seam.json')))['lane'] if 2480 < p[1] < 2690])[::3]      # 39길이 37길(위쪽 길)에 붙는 자리
for a_, b_ in zip(_T9[:-1], _T9[1:]):
    v = (b_ - a_)[:2]; v /= np.hypot(*v); w_ = np.array((-9., 0.)); p_, q_ = a_[:2] - v * 2, b_[:2] + v * 2; STRIP.append('  { name: "옥수동 39길 이음", walls: false, pts: [' + ', '.join((_p3(p_, a_[2] - 1.6), _p3(q_, b_[2] - 1.6), _p3(q_ + w_, b_[2] - 1.6), _p3(p_ + w_, a_[2] - 1.6))) + f'] }}, {tag}')
for i in range(len(_v9) - 1):
    v = _v9[i + 1] - _v9[i]; v /= np.hypot(*v); n_ = np.array((-v[1], v[0])); a_, b_ = _v9[i] - v * 2, _v9[i + 1] + v * 2; STRIP.append('  { name: "옥수동 39길 이음", walls: false, pts: [' + ', '.join((_p3(a_ + n_ * 5, _h9[i]), _p3(b_ + n_ * 5, _h9[i + 1]), _p3(b_ - n_ * 5, _h9[i + 1]), _p3(a_ - n_ * 5, _h9[i]))) + f'] }}, {tag}')
edit('TERRAIN_SHAPES', tf, []); _i = s.index('export const TERRAIN_SHAPES = ['); _i = s.index(nl, _i) + len(nl); s = s[:_i] + nl.join(STRIP) + nl + s[_i:]; print('사거리 터', nq)
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = unary_union([RSITE.buffer(1.5), RPUB.buffer(.5)]); shapely.prepare(no); T2_ = [q for q in T9 if not no.contains(Point(q[:2]))]; print('나무', len(T9), len(T2_)); s = s[:m_.start(1)] + (json.dumps(T2_) if len(T9) != len(T2_) else m_[1]) + s[m_.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 단지 안 차 길 ── 만나는 점에서 끊어 잇는다
CR = [r for r in RD if (r.hw >= 2.5 or r.name == 'd_e') and not r.name.startswith(('y_', 'b_', 'c_', 'a_w', 'g_south', 'g_west', 'k_1', 'v_'))]; LN_ = []; cut = {r.name: {0., r.line.length} for r in CR}; P9 = {}
def snapnode(p):
    for q in P9.values():
        if hypot(q[0] - p[0], q[1] - p[1]) < 4.2: return q
    P9[len(P9)] = p; return p
for r in CR:
    for e in (r.node[0], r.node[-1]):
        for q in CR:
            if q is not r and q.line.distance(Point(e)) < q.hw + 1:
                d = q.line.project(Point(e))
                if 6 < d < q.line.length - 6 and all(abs(d - v) > 6 for v in cut[q.name]): cut[q.name].add(d)
for r in CR:
    v = sorted(cut[r.name])
    for a, b_ in zip(v, v[1:]):
        p = [snapnode(r.line.interpolate(a).coords[0])] + [r.line.interpolate(d).coords[0] for d in np.arange(a + 5, b_ - 4, 5)] + [snapnode(r.line.interpolate(b_).coords[0])]; p = [raw_(q) for q in p]
        for nm_, k, na, nb in GP:
            if nm_ == r.name and ((k == 0 and a == 0) or (k == -1 and b_ == r.line.length)):
                if k == 0: p = [nb] + [q for q in p[1:] if hypot(q[0] - nb[0], q[1] - nb[1]) > 6 and hypot(q[0] - na[0], q[1] - na[1]) > hypot(nb[0] - na[0], nb[1] - na[1])]
                else: p = [q for q in p[:-1] if hypot(q[0] - nb[0], q[1] - nb[1]) > 6 and hypot(q[0] - na[0], q[1] - na[1]) > hypot(nb[0] - na[0], nb[1] - na[1])] + [nb]
        LN_.append(p)
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; L9 = [l for l in t.split(n2) if 'town: "oksudong"' not in l]; e = max(i for i, l in enumerate(L9) if l.startswith('];')); L9[e:e] = ['  { town: "oksudong", pts: [' + ', '.join(pr(p) for p in l) + '] },' for l in LN_ if len(l) > 1]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(n2.join(L9)); print('차 길', len(LN_), '입구', [g[0] for g in GP])
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); f = re.sub(r'((?:map_data|hanjin_ground|town_lanes)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
if '"oksudong"' not in f: a = '"theater", "pyeongchang"'; assert f.count(a) == 1; f = f.replace(a, a + ', "oksudong"')
if '옥수동_|' not in f: a = '|국립극장|'; assert f.count(a) == 1; f = f.replace(a, a + '옥수동_|')
F['neighborhood3d.js'] = f; [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

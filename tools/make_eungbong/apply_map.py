# 응봉동 일대: 땅 높이 자료(eungbongdong_ground_data.js)와 도로·장소·공원·나무·정류장을 게임에 넣는다. 다시 돌려도 된다
# 쓰는 법: python3 apply_map.py [버전] [모델판]   (build.py·pack_all.sh 다음)
import gzip, base64, sys
from ground import *
import layout as LY, ground as GR
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270401a'; MV = sys.argv[2] if len(sys.argv) > 2 else 'e1'
def cm(A): D9 = np.round(A * 100).astype(np.int32); D9 = np.hstack([D9[:, :1], np.diff(D9, axis=1)]); return base64.b64encode(gzip.compress(D9.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45
BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6)); _rim2 = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_); BM &= ~(_rim2 & (OT - .45 < FL - .1))      # 가장자리 한 뼘은 길 높이 그대로
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
C_ = 2; b = unary_union([r.buf(44) for r in ROADS]).bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3; ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
def ground_at(x, z):
    j, i = int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_)); return lowat(x, z) if 0 <= j < R2 and 0 <= i < C2 and BM[j, i] else float(outer(x, z)[0]) - (.1 if SITE.contains(Point(x, z)) else 0)
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    t = '// 응봉동 대림1차·광희중·응봉초 일대 땅 높이 (tools/make_eungbong/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const EUNGBONGDONG_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'eungbongdong_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'EUNGBONGDONG_GROUND' not in h:
        nl0 = '\r\n' if '\r\n' in h else '\n'; L9 = lambda s: s.replace('\n', nl0)
        def ins(a, new, after=False):
            global h; a, new = L9(a), L9(new); assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
        ins('import { SAMSUNG_GROUND as SR }', f'import {{ EUNGBONGDONG_GROUND as EB }} from "./eungbongdong_ground_data.js?v={VER}"; // 응봉동 대림1차·광희중·응봉초·주택가(네 블록 + 독서당로 동쪽·62길·고산자로 옆길 둘레)\n'); ins('const INNER_DATA = [', '["응봉동", EB], ', True)
        ins('// 금호삼성래미안: 옮긴 금호로', '''// 응봉동: 실제 자리로 옮긴 독서당로 동쪽 절반·62길·고산자로 옆길 둘레 높이. 다른 단지 둘레 땅 위에 맨 나중에 얹는다(단지 부지 안에서는 비중 0)
const [ebx, ebz, ebc, ebcols, ebrows] = EB.o;
let EBO = null, EBW = null;
try { if (INNER.some((t) => t.name === "응봉동")) [EBO, EBW] = await Promise.all([grid(EB.O, ebcols), grid(EB.W, ebcols)]); } catch (e) { console.warn("[응봉동] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); EBO = null; }
const EB_BOX = EBO ? [ebx, ebz, ebx + (ebcols - 1) * ebc, ebz + (ebrows - 1) * ebc] : null; // raw
const ebIn = (x, z) => EB_BOX && x > EB_BOX[0] && x < EB_BOX[2] && z > EB_BOX[1] && z < EB_BOX[3];
const ebW = (x, z) => (ebIn(x, z) && !innerAt(x, z) ? bil(EBW, ebcols, ebrows, (x - ebx) / ebc, (z - ebz) / ebc) : 0);
const ebO = (x, z) => bil(EBO, ebcols, ebrows, (x - ebx) / ebc, (z - ebz) / ebc);
const ebY = (x, z, y, w) => y + (ebO(x, z) - y) * w;
const ebRegion = (x, z) => (ebW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -41000 - Math.round((ebO(x, z) + 60) / 0.6));

''')
        for a_, b_ in (('if (!geumbukInside(x, z)) return ', 'if (!geumbukInside(x, z)) return ebRegion(x, z) ?? '), ('_BOX].filter', '_BOX, EB_BOX].filter')): assert h.count(a_) == 1, (a_, h.count(a_)); h = h.replace(a_, b_)
        i = h.index('export function hanjinWeight'); e = h.index('srW(x, z)', i); h = h[:e] + 'ebW(x, z), ' + h[e:]
        for fn, low in (('hanjinOuterY', ''), ('hanjinGroundY', ' - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0)')):
            a = f'export function {fn}(x, z, base) {{'; assert h.count(a) == 1, a; h = h.replace(a, L9(f'export function {fn}(x, z, base) {{\n  const y = {fn}9(x, z, base), eb = ebW(x, z); // 응봉동은 맨 위에 얹는다\n  return eb > 0 ? ebY(x, z, y, eb){low} : y;\n}}\nfunction {fn}9(x, z, base) {{'))
    h = re.sub(r'(eungbongdong_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [응봉동]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K_[-1].split('//')[0].rstrip().endswith((',', '[')): q = K_[-1].split('//', 1); K_[-1] = q[0].rstrip() + ',' + (' //' + q[1] if len(q) > 1 else '')
        print(name, len(L), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
    # ── 길 ── 금호삼성래미안이 옮겨 둔 독서당로 동쪽 절반, 옛 62길·고산자로 옆길·철길 옆 길을 걷어 내고 실제 자리에 다시 놓는다
    fr_ = lambda a, b_: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b_)))
    _6 = [(1163, 760.1), (1236.3, 680.8), (1245.5, 643.8), (1252.2, 616.5), (1301.5, 522.2), (1350.9, 427.9), (1402.7, 408.2), (1445.5, 407.5), (1485.4, 406.8), (1522.1, 424.7), (1554.3, 423.1)]; _w = [(1445.3, 155.9), (1400, 222), (1437.5, 375), (1445.5, 407.5), (1475, 528), (1486.1, 570.5), (1592.7, 495.6), (1798.9, 334.8), (1956.1, 178.5)]
    SPL = fr_((1413.6, -4), (1445.3, 155.9))      # 응봉교 앞 고산자로 토막은 옆길이 갈라지는 NS에서 둘로 나눈다
    OLD = [((1163.5, 762.9), (1236.3, 680.8))] + [q for V in (_6, _w) for q in zip(V, V[1:])]; KS = {fr_(*q) for q in OLD}; hit = []
    def rf(l):
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if q and tag not in l and fr_((q[1], q[2]), (q[3], q[4])) == SPL: return None
        if q and fr_((q[1], q[2]), (q[3], q[4])) in KS: hit.append(l); return None
        if '[응봉네단지] 독서당로' in l and '59길' not in l:      # 62길·59길 네거리에 횡단보도와 신호를 켠다
            for e, p in (('A', 1), ('B', 3)):
                if q and (float(q[p]), float(q[p + 1])) == (880.5, 804.9): l = l.replace(f', crosswalk{e}: false, signal{e}: false', '')
        return None if tag in l else l
    CROSS = {(R_D.name, r1_(D(*X4))): 2, (R_62.name, r1_(D(*X4))): 2, (R_62.name, r1_(JW)): 1, (R_2.name, r1_(JE)): 1, (R_2.name, r1_(D(*JS))): 1, (R_AL.name, r1_(D(*JF))): 1, (R_LO.name, r1_(D(*JL))): 1}      # 1 횡단보도만, 2 신호까지
    rd = []
    for r in ROADS:
        if r is R_D: continue      # 응봉네단지가 놓은 그대로
        n = len(r.segs)
        for i, ((a, b_, k), (w, sw)) in enumerate(zip(r.segs, r.W)):
            if r is R_R and i == 0: A_, K_, B9 = map(np.array, (a, k, b_)); t_ = .32; a = r1_((1 - t_) ** 2 * A_ + 2 * t_ * (1 - t_) * K_ + t_ * t_ * B9); k = r1_(K_ * (1 - t_) + B9 * t_); GA = a      # 첫 토막은 역 입구 토막(townGate)이 맡는다
            f = ''
            for e, p in (('A', a), ('B', b_)): v = CROSS.get((r.name, tuple(p)), 0); f += ['', f', signal{e}: false', ''][v] if v else f', crosswalk{e}: false, signal{e}: false'
            c = P_(*((np.array(a) + b_) / 2)); red = (r is R_62 and ((c[0] > 1385 and c[1] < 800) or (1050 < c[1] < 1470 and c[0] < 1240) or (870 < c[0] < 1010 and c[1] > 1400))) or (r is R_2 and (c[0] < 1890 or c[0] > 2030)); kd = ', kind: "school"' if red else ''; lanes = f', lanes: {r.lanes}' if not red else (', lanes: 1' if r.lanes == 1 else '')
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {sw:g}{lanes}{kd}{r.ex}' + (', noCrossing: true' if r is R_R else '') + (', swStyle: "twotone"' if r is R_D else '') + f'{f} }}, {tag} {r.name}')
    rd += [f'  {{ a: {pr(a)}, b: {pr(b_)}, width: 30, sidewalk: 10 }}, {tag} 고산자로(옆길 갈림에서 나눔)' for a, b_ in (((1413.6, -4), NS), (NS, JB))]
    rd.append(f'  {{ a: {pr(GA)}, b: [1491.5, 573.8], width: 10, townGate: true }}, {tag} 응봉역 앞 입구')
    edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit), '/', len(OLD))
    # ── 장소 ──
    CEN = json.load(open(os.path.join(HERE, 'centers.json')))
    def pl(i, name, g, c, ty, fl=1, ex=''): c = tuple(round(float(v), 1) for v in c); return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(-ground_at(*c), 2):g}, {ex}model: "models/place_{g}.glb", ver: "{MV}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", texShare: "eungbong" }}, {tag}'
    nl_ = 'noLabel: true, '; add_ = [pl(6100, '응봉동 일대 땅', '응봉동일대땅', (OX, OZ), '기타', 1, nl_)] + [pl(6100 + i + 1, f'응봉대림1차 {k}동', f'응봉대림1차{k}동', CEN[f'd{k}'], '아파트', 12) for i, k in enumerate((1, 2, 3, 5, 6, 7, 8, 9, 10, 11))]
    add_ += [pl(6111, '아이온수영장 성동점', '아이온수영장성동점', CEN['aion'], '상가', 4), pl(6112, '응봉동 주민센터', '응봉동주민센터', CEN['jumin'], '주민센터', 3), pl(6113, '응봉 노선상가', '응봉노선상가', CEN['nosun'], '상가', 1), pl(6114, '파리바게뜨 응봉점', '응봉파리바게뜨상가', CEN['paris'], '상가', 3), pl(6115, '광희중학교', '광희중학교', CEN['gwanghui'], '학교', 4), pl(6116, '서울응봉초등학교', '서울응봉초등학교', CEN['eungbong'], '학교', 4), pl(6117, '응봉동 주택가', '응봉동주택가', CEN['south'], '기타', 3, nl_), pl(6118, '응봉교 동쪽 주택가', '응봉교동쪽주택가', CEN['east'], '기타', 3, nl_)]
    at9 = lambda x, y: D(x, y); add_ += [f'  {{ id: {6120 + i}, name: "{n}", floors: 1, type: "{ty}", x: {r1(D(*p)[0])}, z: {r1(D(*p)[1])} }}, {tag} 이름표만' for i, (n, ty, p) in enumerate((('CU', '편의점', (1180, 1305)), ('메리베이', '카페', (1153, 1338)), ('교촌치킨', '음식점', (880, 1255)), ('GS25', '편의점', (2074, 716)), ('CU', '편의점', (1758, 860)), ('응봉새말어린이공원', '공원', (1872, 905))))]
    add_.append(pl(6130, '응봉동 간판', '응봉동간판', (OX, OZ), '기타', 1, nl_)); IDS = {int(re.search(r'id: (\d+)', l)[1]) for l in add_}
    # 정류장: 옮긴 길 위의 실제 자리(스카이뷰의 정류장 표시)로
    STOP = {450: (R_D, (569, 1437)), 1775: (R_D, (606, 1408)), 1786: (R_62, (559, 1527)), 1720: (R_D, (490, 1556)), 1774: (R_D, (455, 1580)), 1747: (R_62, (970, 1445)), 1721: (R_62, (1024, 1463)), 1746: (R_62, (1166, 1195)), 1723: (R_62, (1219, 1118)), 1745: (R_62, (1525, 748)), 1726: (R_62, (1523, 781))}
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q: return l
        i = int(q[1])
        if i in IDS and tag not in l: raise SystemExit('번호 겹침: ' + l[:120])
        if i in IDS: return None
        if i in STOP and '버스정류장' in l:
            r, sd = STOP[i]; sd = np.array(sd[1] if sd[0] == 'r' else D(*sd)); t = Point(sd); m = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); d = r.line.project(t); a, b_ = [np.array(r.line.interpolate(d + e).coords[0]) for e in (-1, 1)]; u = (b_ - a) / np.hypot(*(b_ - a)); n = np.array((-u[1], u[0])); c = (a + b_) / 2; n = n if (sd - c) @ n > 0 else -n
            j = min(range(len(r.parts)), key=lambda j: r.parts[j][0].distance(Point(c))); w, sw = r.W[j]; c = c + n * (w / 2 + sw * .62); l = l.replace(m[0], f'x: {r1(c[0])}, z: {r1(c[1])}', 1); l = re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {round(degrees(atan2(-n[0], -n[1])), 1):g}', l)
        return l
    edit('PLACES', pf, add_)
    ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "응봉동", style: "empty", pts: {ring_(g)} }}, {tag}' for g in BLOCKS])
    edit('PARKS', lambda l: None if tag in l else l.replace('[[1565, 555], [1760, 410], [2025, 255]', '[[1570, 566], [1767, 421], [2028, 260]') if 'name: "응봉체육공원"' in l else l, [f'  {{ id: 6140, name: "응봉새말어린이공원", noPaint: true, pts: {ring_(next(g for n, g, f, m in REG if n == "park"))} }}, {tag}'])
    s = s.replace('[1730, 415], [1647, 482], [1560.6, 566]', '[1735, 424], [1652.5, 491], [1563.5, 572]').replace('[1897.1, 297.6], [1816.2, 359.3], [1735, 424]', '[1897.1, 297.6], [1820, 365.5], [1735, 424]')      # 왕십리역~응봉역 선로: 위성사진의 선로 가운데로 약 6~8m
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1), R_D.line.buffer(34)] + [r.buf(1) for r in ROADS]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); CW = [(R_62, (1172, 1240), '응봉초 정문 앞'), (R_62, (1545, 752), '대림1차 7동 앞')]; cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {tag} {n}' for r, p, n in CW for q in [r.line.interpolate(r.line.project(Point(D(*p))))]]; K_ = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l]
    if K_ and not K_[-1].split('//')[0].rstrip().endswith(','): q = K_[-1].split('//', 1); K_[-1] = q[0].rstrip() + ',' + (' //' + q[1] if len(q) > 1 else '')
    s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K_ + cw) + nl + s[e:]; open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    # 응봉역 앞 차 길: 옛 고산자로 옆길로 나가던 토막을 뺀다
    t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); t2 = t if '[1491.5, 573.8]' in t else re.sub(r'\s*\{ town: "eungbong", pts: \[\[1477\.8, 547\.9\], \[1481\.5, 560\.8\], \[1483\.6, 572\.9\]\] \},', '', t).replace('pts: [[1483.6, 572.9], ', 'pts: [[1490.3, 571.6], '); open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(t2)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground|town_lanes)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

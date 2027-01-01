# 금호삼성래미안 일대: 땅 높이 자료(samsung_ground_data.js)와 도로·장소·공원·나무를 게임에 넣는다. 다시 돌려도 된다(맵 에디터가 꼬리표를 지워도 번호·좌표로 예전 줄을 찾는다)
# 쓰는 법: python3 apply_map.py [버전]   (build.py·pack_all.sh 다음)
import gzip, base64, sys
from ground import *
import layout as LY, ground as GR
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270304a'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45
BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6)); _rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_); BM &= ~(_rim & (OT - .45 < FL - .1))      # 가장자리 한 뼘은 길 높이 그대로
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
C_ = 2; b = unary_union([r.buf(FALL + 10) for r in ROADS]).bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3; ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
ground_at = lambda x, z: lowat(x, z) if BM[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))] else float(outer(x, z)[0])
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    t = '// 금호삼성래미안 일대 땅 높이 (tools/make_samsung/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길과 골목(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const SAMSUNG_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'samsung_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'SAMSUNG_GROUND' not in h:
        def ins(a, new, after=False):
            global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
        ins('import { SEONGDONG_GROUND as SG }', f'import {{ SAMSUNG_GROUND as SR }} from "./samsung_ground_data.js?v={VER}"; // 금호삼성래미안·독서당로51길 주택가(블록들 + 금호로·독서당로·51·55길 둘레)\n'); ins('const INNER_DATA = [', '["삼성래미안", SR], ', True)
        ins('// 성동고 일대: 새 골목길', '''// 금호삼성래미안: 옮긴 금호로·독서당로와 51길 둘레 높이. 벽산·하이리버 둘레 땅 위에 얹는다(다른 단지 부지 안에서는 비중 0)
const [srx, srz, src, srcols, srrows] = SR.o;
let SRO = null, SRW = null;
try { if (INNER.some((t) => t.name === "삼성래미안")) [SRO, SRW] = await Promise.all([grid(SR.O, srcols), grid(SR.W, srcols)]); } catch (e) { console.warn("[삼성래미안] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); SRO = null; }
const SR_BOX = SRO ? [srx, srz, srx + (srcols - 1) * src, srz + (srrows - 1) * src] : null; // raw
const srIn = (x, z) => SR_BOX && x > SR_BOX[0] && x < SR_BOX[2] && z > SR_BOX[1] && z < SR_BOX[3];
const srW = (x, z) => (srIn(x, z) && !innerAt(x, z) ? bil(SRW, srcols, srrows, (x - srx) / src, (z - srz) / src) : 0);
const srO = (x, z) => bil(SRO, srcols, srrows, (x - srx) / src, (z - srz) / src);
const srY = (x, z, y, w) => y + (srO(x, z) - y) * w;
const srRegion = (x, z) => (srW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -29000 - Math.round((srO(x, z) + 60) / 0.6));

''')
        for a_, b_ in (('?? sgRegion(x, z)', '?? srRegion(x, z) ?? sgRegion(x, z)'), ('SG_BOX].filter', 'SG_BOX, SR_BOX].filter')): assert h.count(a_) == 1, (a_, h.count(a_)); h = h.replace(a_, b_)
        i = h.index('export function hanjinWeight'); e = h.index('sgW(x, z)', i); h = h[:e] + 'srW(x, z), ' + h[e:]
        ins('  const sg = sgW(x, z);\n  if (sg > 0) return sgY(x, z, outerBaseY', '  const sr = srW(x, z);\n  if (sr > 0) return srY(x, z, outerBaseY(x, z, base), sr);\n'); ins('  const sg = sgW(x, z);\n  if (sg > 0) return sgY(x, z, groundBaseY', '  const sr = srW(x, z);\n  if (sr > 0) return srY(x, z, groundBaseY(x, z, base), sr) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n')
    h = re.sub(r'(samsung_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [래미안]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    # ── 길 ── 금호로·독서당로를 실제 자리로 옮기고 51길·옆길을 새로 놓는다. 신호는 금호사거리와 55길 네거리만
    rd = []; RJ = lambda p: r1_(D(*p)); KN = {**{RJ(p): '' for p in (JP, JK, JG, J4, J5)}, RJ(JA): 's', r1_(M55): '', r1_(N57): '', r1_(JF): '', (197.0, 863.0): ''}; SW2 = ', swStyle: "twotone"'; BIGJ = {RJ(JX), RJ(JE)}
    def row(a, b_, k, w, sw, lanes, nm, ex=''):
        f = ''
        for e, p in (('A', a), ('B', b_)):
            j = KN.get(tuple(p)); inner = j is None and tuple(p) in MID; f += f', crosswalk{e}: false, signal{e}: false' if inner or j == '' else f', signal{e}: false' if j == 's' else ''
        rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {sw:g}, lanes: {lanes}{ex}{SW2}{f} }}, {tag} {nm}')
    for r_ in ROADS:
        MID = {tuple(q[1]) for q in r_.segs[:-1]} - BIGJ
        for (a, b_, k), (w, sw) in zip(r_.segs, r_.W):
            if r_ is R_51 and a == JF: pass
            if tuple(a) == RJ(JA) and r_ is R_G: KN_ = KN.pop(RJ(JA)); KN[RJ(JA)] = ''; row(a, b_, k, w, sw, r_.lanes, r_.name); KN[RJ(JA)] = KN_; continue      # 태능숯불갈비 앞 횡단보도는 한쪽만
            row(a, b_, k, w, sw, r_.lanes, r_.name, ', oneway: 1' if r_ is R_C4 and 0 else '')
    MID = set(); _a, _b2, _c2 = LY._51; row(r1_(_a), JF, LY._f1, 9, 1.8, 2, '독서당로51길 북쪽'); rd[-1] = rd[-1].replace(', crosswalkB: false', ', crosswalkA: false, signalA: false, crosswalkB: false', 1) if 'crosswalkA' not in rd[-1] else rd[-1]; row(JF, r1_(_b2), LY._f2, 9, 1.8, 2, '독서당로51길 북쪽'); rd[-1] = rd[-1].replace(' }, //', ', crosswalkB: false, signalB: false }, //')
    row(r1_(M55), (599.5, 941.5), (614.7, 954.2), 7, 1.6, 1, '55길 고가 밑 차로', ', oneway: 1'); rd[-1] = rd[-1].replace(' }, //', ', crosswalkB: false, signalB: false }, //')
    V9 = [N0, (228.9, 713.3), (250.4, 879.6), (210.2, 1128.9), (131.0, 1373.7), NS]; W9 = [(210.2, 1128.9), (344.1, 1133.5), (478.8, 1084.4), (633.0, 985.0), (662.8, 965.8), (948.5, 764.4), NE9]
    OLD = [*zip(V9, V9[1:]), *zip(W9, W9[1:]), ((210.2, 1128.9), NW_), ((662.8, 965.8), (662.8, 965.8)), ((197.0, 863.0), (251.5, 861.0)), ((280.2, 706.0), (333.0, 724.8)), ((633.0, 985.0), (599.5, 941.5))]; OLDL = {V9[i]: 0 for i in range(6)}
    fr_ = lambda a, b_: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b_))); KS = {fr_(*q) for q in OLD} | {frozenset((tuple(map(float, json.loads(m_[0]))), tuple(map(float, json.loads(m_[1]))))) for l in rd for m_ in re.findall(r'a: (\[[^\]]*\]), b: (\[[^\]]*\])', l)}; hit = []
    def rf(l):
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if q and frozenset(((float(q[1]), float(q[2])), (float(q[3]), float(q[4])))) in KS: hit.append(l); return None
        return None if tag in l and 'a: [' in l else l
    edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit), '/', len(OLD))
    # ── 장소 ──
    CEN = json.load(open(os.path.join(HERE, 'centers.json')))
    def pl(i, name, g, c, ty, ex='', h=0., fl=1, ga=None): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(h - (ga or ground_at)(round(c[0], 1), round(c[1], 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
    nl_ = 'noLabel: true, '; add_ = [pl(3760, '금호삼성래미안 일대', 'place_금호삼성래미안땅', (OX, OZ), '기타', nl_), *[pl(3761 + i, f'금호삼성래미안 {k}동', f'place_금호신당래미안{k}', t['c'], '아파트', '', t['h'] + .3, 15).replace('rotationDeg: 0', f"rotationDeg: {t['rot']}") for i, (k, t) in enumerate(GR.TW.items())],
        pl(3772, '하나아파트', 'place_하나아파트', CEN['hana'], '아파트', '', 0, 7, lambda x, z: float(nat(x, z)[0])), pl(3773, '금호로 상가', 'place_금호로상가', CEN['geumho'], '상가', nl_, 0, 5), pl(3774, '독서당로51길 주택가', 'place_독서당로51길주택가', CEN['alley'], '기타', nl_, 0, 4), pl(3775, '금호삼성래미안 일대 간판', 'place_금호삼성래미안간판', (OX, OZ), '기타', nl_)]
    IDS = {*range(3760, 3776)}; bz2 = lambda a, b_, c: LineString([bz(a, b_, c, t) for t in np.linspace(0, 1, 30)]); OL = [(bz2(*q), R_G) for q in ((V9[0], V9[1], (215.7, 683.6)), (V9[1], V9[2], (258.3, 785.6)), (V9[2], V9[3], (240.4, 1004.6)))] + [(bz2(*q), R_G2) for q in ((V9[3], V9[4], (180.4, 1251.7)), (V9[4], V9[5], (52, 1580)))] + [(LineString(q), t) for q, t in (((W9[0], NW_), R_DW), ((W9[0], W9[1]), R_D), ((W9[2], W9[3]), R_D), ((W9[3], W9[5]), R_D))] + [(bz2(W9[1], W9[2], (428.1, 1118.4)), R_D), (bz2(W9[5], W9[6], (1079.1, 668.6)), R_D)]; mv = []; SF = os.path.join(HERE, 'stops.json'); STOPS = json.load(open(SF)) if os.path.exists(SF) else None
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q: return l
        i = int(q[1])
        if i in IDS and '래미안' not in l and '금호' not in l and '하나아파트' not in l and '독서당로51길' not in l: raise SystemExit('번호 겹침: ' + l[:120])
        if i in IDS: return None
        m = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l)
        if 'type: "버스정류장"' not in l or not m: return l
        if STOPS: o_, n_ = STOPS.get(str(i), (None, None)); return l.replace(f'x: {m[1]}, z: {m[2]}', f'x: {r1(n_[0])}, z: {r1(n_[1])}') if o_ and [float(m[1]), float(m[2])] == o_ else l      # 한 번 정한 자리(stops.json)로만 옮긴다
        p = np.array((float(m[1]), float(m[2]))); o, R_ = min(OL, key=lambda v: v[0].distance(Point(p))); d = o.distance(Point(p)); new = min((x_.line.distance(Point(p)) - (x_.w / 2 + x_.sw) for x_ in BIG), default=9); edge = R_.line.distance(Point(p))
        if d > 30 or d < 9 or abs(edge - d) < 1.5: return l      # 이미 옮겼거나 이 길 정류장이 아니다
        s0 = o.project(Point(p)); q0 = np.array(o.interpolate(s0).coords[0]); n = p - q0; t = R_.line; sg_ = lambda L, pt: (lambda s_: (lambda a, b_: np.sign((b_[0] - a[0]) * (pt[1] - a[1]) - (b_[1] - a[1]) * (pt[0] - a[0])))(np.array(L.interpolate(max(0, s_ - 1)).coords[0]), np.array(L.interpolate(s_ + 1).coords[0])))(L.project(Point(pt))); same = np.dot(np.array(o.coords[-1]) - o.coords[0], np.array(t.coords[-1]) - t.coords[0]) > 0
        side = sg_(o, p) * (1 if same else -1); s1 = t.project(Point(q0)); a, b_ = [np.array(t.interpolate(np.clip(s1 + e, 0, t.length)).coords[0]) for e in (-1, 1)]; u = (b_ - a) / np.hypot(*(b_ - a)); w_ = next((w / 2 + sw for (l_, h_), (w, sw) in zip(R_.parts, R_.W) if l_.distance(Point((a + b_) / 2)) < .5), 15 + 6); ow = 15 + (15 if R_ is R_DW else 7) if R_ in (R_D, R_DW) else 22.5; k = np.clip(d - (ow - w_), w_ - min(5, w_ - 12.5 - 1) if R_ in (R_G, R_G2) else w_ - 4, w_ - 1.2)
        c = (a + b_) / 2 + side * np.array((-u[1], u[0])) * k; mv.append((i, [round(float(v), 1) for v in p], [round(float(v), 1) for v in c])); return l.replace(f'x: {m[1]}, z: {m[2]}', f'x: {r1(c[0])}, z: {r1(c[1])}')
    edit('PLACES', pf, add_); print('옮긴 정류장', mv); STOPS or json.dump({str(i): [a, b_] for i, a, b_ in mv}, open(SF, 'w'))
    ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
    edit('FILL_ZONES', lambda l: None if tag in l or 'name: "금호삼성래미안 일대"' in l else l, [f'  {{ name: "금호삼성래미안 일대", style: "empty", pts: {ring_(g)} }}, {tag}' for g in BLOCKS])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); CW = [(R_51, (493, 690), '래미안 옹벽 밑 51길'), (R_JE, (1060, 862), '55길 남쪽 끝')]
    cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {tag} {n}' for r, p, n in CW for q in [r.line.interpolate(r.line.project(Point(D(*p))))]]; ck = [re.match(r'\s*\{ x: [-\d.]+, z: [-\d.]+', l)[0].strip() for l in cw]; K = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l and not any(c in l for c in ck)]
    if K and not K[-1].rstrip().endswith(',') and '//' not in K[-1]: K[-1] += ','
    s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K + cw) + nl + s[e:]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

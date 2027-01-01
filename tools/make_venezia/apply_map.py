# 베네치아메가몰: 땅 높이 자료(venezia_ground_data.js)와 도로·장소·공원·나무를 게임에 넣는다. 다시 돌려도 된다(맵 에디터가 꼬리표를 지워도 번호·좌표로 예전 줄을 찾는다)
# 쓰는 법: python3 apply_map.py [버전]   (build.py·pack_all.sh 다음)
import gzip, base64, sys
from ground import *
import layout as LY, ground as GR
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270314a'; MV = 'v' + VER[4:]      # MV = 모델 파일 버전(바뀌어야 휴대폰에 새로 내려간다)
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
    t = '// 베네치아메가몰 일대 땅 높이 (tools/make_venezia/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길과 골목(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const VENEZIA_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'venezia_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'VENEZIA_GROUND' not in h:
        def ins(a, new, after=False):
            global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
        ins('import { SAMSUNG_GROUND as SR }', f'import {{ VENEZIA_GROUND as VZ }} from "./venezia_ground_data.js?v={VER}"; // 베네치아메가몰·황학동 롯데캐슬(부지 + 마장로9길·21길·23길·윗길 둘레)\n'); ins('const INNER_DATA = [', '["베네치아", VZ], ', True)
        ins('// 금호삼성래미안: 옮긴 금호로', '''// 베네치아메가몰: 마장로9길·롯데캐슬 윗길·난계로21길·23길 둘레 높이
const [vzx, vzz, vzc, vzcols, vzrows] = VZ.o;
let VZO = null, VZW = null;
try { if (INNER.some((t) => t.name === "베네치아")) [VZO, VZW] = await Promise.all([grid(VZ.O, vzcols), grid(VZ.W, vzcols)]); } catch (e) { console.warn("[베네치아] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); VZO = null; }
const VZ_BOX = VZO ? [vzx, vzz, vzx + (vzcols - 1) * vzc, vzz + (vzrows - 1) * vzc] : null; // raw
const vzIn = (x, z) => VZ_BOX && x > VZ_BOX[0] && x < VZ_BOX[2] && z > VZ_BOX[1] && z < VZ_BOX[3];
const vzW = (x, z) => (vzIn(x, z) && !innerAt(x, z) ? bil(VZW, vzcols, vzrows, (x - vzx) / vzc, (z - vzz) / vzc) : 0);
const vzO = (x, z) => bil(VZO, vzcols, vzrows, (x - vzx) / vzc, (z - vzz) / vzc);
const vzY = (x, z, y, w) => y + (vzO(x, z) - y) * w;
const vzRegion = (x, z) => (vzW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -31000 - Math.round((vzO(x, z) + 60) / 0.6));

''')
        for a_, b_ in (('?? srRegion(x, z)', '?? vzRegion(x, z) ?? srRegion(x, z)'), ('SR_BOX].filter', 'SR_BOX, VZ_BOX].filter')): assert h.count(a_) == 1, (a_, h.count(a_)); h = h.replace(a_, b_)
        i = h.index('export function hanjinWeight'); e = h.index('srW(x, z)', i); h = h[:e] + 'vzW(x, z), ' + h[e:]
        ins('  const sr = srW(x, z);\n  if (sr > 0) return srY(x, z, outerBaseY', '  const vz = vzW(x, z);\n  if (vz > 0) return vzY(x, z, outerBaseY(x, z, base), vz);\n'); ins('  const sr = srW(x, z);\n  if (sr > 0) return srY(x, z, groundBaseY', '  const vz = vzW(x, z);\n  if (vz > 0) return vzY(x, z, groundBaseY(x, z, base), vz) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n')
    h = re.sub(r'(venezia_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [베네치아]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    # ── 길 ── 새 길 다섯. 난계로와 청계천로 남쪽은 만나는 자리에서 토막만 나눈다
    rd = []; KEY = {JU: 'n', J23: 'n', JS: 'n', JT: 'n'}; RJ = lambda p: r1_(D(*p)); SIG = {RJ(J1), RJ(J2), RJ(JC), RJ(JD), JU, J23, JS, JT}
    def row(a, b_, k, w, sw, lanes, nm, ex=''):          # 신호등은 새로 두지 않고, 횡단보도는 마장로9길이 청계천로와 만나는 자리만 남긴다
        f = ''.join(f', crosswalk{e}: false, signal{e}: false' for e, p in (('A', a), ('B', b_)) if tuple(p) != YD)
        rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {sw:g}, lanes: {lanes}{ex}{f} }}, {tag} {nm}')
    for r_ in ROADS:
        for (a, b_, k), (w, sw) in zip(r_.segs, r_.W): row(a, b_, k, w, sw, r_.lanes, r_.name, ', oneway: 1' if r_ is R_S else ', noLamp: true' if r_ is R_U else '')
    NV = [NV0, JS, JU, J23, NV1]; fl = lambda e: f', crosswalk{e}: false, signal{e}: false'
    nvr = [f'  {{ a: {pr(b_)}, b: {pr(a)}, width: 25, sidewalk: 10, lanes: 6' + ('' if b_ == NV1 else fl('A')) + ('' if a == NV0 else fl('B')) + f' }}, {tag} 난계로' for a, b_ in zip(NV, NV[1:])]
    cgr = [f'  {{ a: {pr(a)}, b: {pr(b_)}, width: 14, curve: {pr(c)}, sidewalk: 5.6, oneway: 1, lanes: 3, bikeLane: "L"{f} }}, {tag} 청계천로' for a, b_, c, f in ((CGA, JT, CT1, fl('B')), (JT, CGB, CT2, fl('A')))]
    K2 = {frozenset((NV0, NV1)), frozenset((tuple(map(float, CGA)), tuple(map(float, CGB))))} | {frozenset((tuple(map(float, json.loads(m_[0]))), tuple(map(float, json.loads(m_[1]))))) for l in rd + nvr + cgr for m_ in re.findall(r'a: (\[[^\]]*\]), b: (\[[^\]]*\])', l)}; hit = []
    def rf(l):
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if q and frozenset(((float(q[1]), float(q[2])), (float(q[3]), float(q[4])))) in K2: hit.append(l); return None
        return None if tag in l and 'a: [' in l else l
    edit('ROAD_SEGMENTS', rf, rd + nvr + cgr); print('지운 도로', len(hit))
    # ── 장소 ──
    CEN = json.load(open(os.path.join(HERE, 'centers.json')))
    def pl(i, name, g, c, ty, ex='', fl_=1): return f'  {{ id: {i}, name: "{name}", floors: {fl_}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(-ground_at(round(c[0], 1), round(c[1], 1)), 2):g}, {ex}model: "models/{g}.glb", ver: "{MV}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
    nl_ = 'noLabel: true, '; TID = dict(zip(('101', '102', '103', '104', '105', '106'), (3802, 3804, 3806, 3807, 3808, 3809))); IDS = {3800, 3801, 3803, *TID.values()}
    add_ = [pl(3800, '베네치아메가몰 땅', 'place_베네치아땅', CEN['land'], '기타', nl_), pl(3801, '베네치아메가몰', 'place_베네치아메가몰', CEN['mall'], '상가', '', 5), *[pl(i, f'롯데캐슬 베네치아 {k}동', f'place_황학롯데캐슬{k}', CEN['t' + k], '아파트', '', 33) for k, i in TID.items()], pl(3803, '베네치아메가몰 간판', 'place_베네치아간판', (OX, OZ), '기타', nl_)]
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if q and int(q[1]) in IDS:
            if '베네치아' not in q[2]: raise SystemExit('번호 겹침: ' + l[:120])
            return None
        return l
    edit('PLACES', pf, add_)
    ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
    edit('FILL_ZONES', lambda l: None if tag in l or 'name: "베네치아메가몰"' in l else l, [f'  {{ name: "베네치아메가몰", style: "empty", pts: {ring_(g)} }}, {tag}' for g in BLOCKS])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

# 청구이편한세상: 땅 높이 자료(epyeon_ground_data.js)와 도로·장소·공원·나무를 게임에 넣는다. 다시 돌려도 된다(맵 에디터가 꼬리표를 지워도 번호·좌표로 예전 줄을 찾는다)
# 쓰는 법: python3 apply_map.py [버전]   (build.py·pack_all.sh 다음)
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270208a'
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
    t = '// 청구이편한세상 땅 높이 (tools/make_epyeon/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 청구로 서쪽·청구로4길·다산로32·34·36길 둘레(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const EPYEON_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'epyeon_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'EPYEON_GROUND' not in h:
        def ins(a, new, after=False):
            global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
        ins('import { PRUGIO_GROUND as PU }', f'import {{ EPYEON_GROUND as EP }} from "./epyeon_ground_data.js?v={VER}"; // 청구이편한세상(부지 안쪽 + 청구로 서쪽·청구로4길·다산로32·34·36길 둘레)\n'); ins('const INNER_DATA = [', '["청구이편한세상", EP], ', True)
        ins('// 신당푸르지오: 청구로', '''// 청구이편한세상: 청구로 서쪽·청구로4길·다산로32·34·36길 북서쪽 둘레 높이. 신당푸르지오 둘레 땅 위에 얹는다(다른 단지 부지 안에서는 비중 0)
const [epx, epz, epc, epcols, eprows] = EP.o;
let EPO = null, EPW = null;
try { if (INNER.some((t) => t.name === "청구이편한세상")) [EPO, EPW] = await Promise.all([grid(EP.O, epcols), grid(EP.W, epcols)]); } catch (e) { console.warn("[청구이편한세상] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); EPO = null; }
const EP_BOX = EPO ? [epx, epz, epx + (epcols - 1) * epc, epz + (eprows - 1) * epc] : null; // raw
const epIn = (x, z) => EP_BOX && x > EP_BOX[0] && x < EP_BOX[2] && z > EP_BOX[1] && z < EP_BOX[3];
const epW = (x, z) => (epIn(x, z) && !innerAt(x, z) ? bil(EPW, epcols, eprows, (x - epx) / epc, (z - epz) / epc) : 0);
const epO = (x, z) => bil(EPO, epcols, eprows, (x - epx) / epc, (z - epz) / epc);
const epY = (x, z, y, w) => { const pu = puW(x, z); if (pu > 0) y = puY(x, z, y, pu); return y + (epO(x, z) - y) * w; };
const epRegion = (x, z) => (epW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -26000 - Math.round((epO(x, z) + 60) / 0.6));

''')
        for a_, b_ in (('?? puRegion(x, z)', '?? epRegion(x, z) ?? puRegion(x, z)'), ('MH_BOX, PU_BOX].filter', 'MH_BOX, PU_BOX, EP_BOX].filter'), ('puW(x, z));', 'puW(x, z), epW(x, z));')): assert h.count(a_) == 1, a_; h = h.replace(a_, b_)
        ins('  const pu = puW(x, z);\n  if (pu > 0) return puY(x, z, outerBaseY', '  const ep = epW(x, z);\n  if (ep > 0) return epY(x, z, outerBaseY(x, z, base), ep);\n'); ins('  const pu = puW(x, z);\n  if (pu > 0) return puY(x, z, groundBaseY', '  const ep = epW(x, z);\n  if (ep > 0) return epY(x, z, groundBaseY(x, z, base), ep) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n')
    h = re.sub(r'(epyeon_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [청구이편한세상]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    # ── 길 ── 갈림길(J4·J32·J34)과 바깥 길에 닿는 끝(A1·NC)만 횡단보도·신호를 게임에 맡긴다
    rd, SEG = [], []; KN = {r1_(D(*J4)): '', r1_(D(*J32)): 's', r1_(D(*J34)): 's', r1_(A1): '', r1_(NC): ''}
    for r in ROADS:
        for (a, b_, k), (w, sw) in zip(r.segs, r.W):
            f = ''; SEG.append((a, b_))
            for e, p in (('A', a), ('B', b_)):
                j = KN.get(tuple(p)); f += f', crosswalk{e}: false, signal{e}: false' if j is None else f', signal{e}: false' if j == 's' else ''
            cv = f', curve: {pr(k)}' if k else ''; rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}{cv}, sidewalk: {sw:g}, lanes: {r.lanes}{f} }}, {tag} {r.name}')
    N9 = (-1279.9, -919.6); M9 = (-1129.4, -849.5); OLD = [(A1, N9), (N9, M9), (W0, M9), (N9, NC), (NC, (-779, -1086.4)), ((-779, -1086.4), (-760.9, -1069.2)), ((-760.9, -1069.2), (-742.8, -1052)), ((-742.8, -1052), J36)]
    fr = lambda a, b_: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b_))); KS = {fr(*q) for q in OLD + SEG}; hit = []
    def rf(l):
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if q and frozenset(((float(q[1]), float(q[2])), (float(q[3]), float(q[4])))) in KS: hit.append(l); return None
        return None if tag in l and 'a: [' in l else l
    edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit))
    # ── 장소 ──
    CEN = json.load(open(os.path.join(HERE, 'centers.json')))
    def pl(i, name, g, c, ty, ex='', h=0., fl=1): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(h - ground_at(round(c[0], 1), round(c[1], 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
    FLR = {101: 17, 102: 17, 103: 16, 104: 17, 105: 20, 106: 18, 107: 15, 108: 16, 109: 18, 110: 17, 111: 14, 112: 17, 113: 17, 114: 17, 115: 17}; IDS = range(3500, 3520); add_ = [pl(3400 + int(k), f'청구이편한세상 {k}동', f'place_청구이편한세상{k}동', dl(k, 0, 0), '아파트', '', BASE[k], FLR[int(k)]) for k in FPR]
    add_ += [pl(3500, '청구이편한세상', 'place_청구이편한세상단지', (OX, OZ), '기타', 'noLabel: true, '), pl(3516, '청구이편한세상 정문', 'place_청구이편한세상정문', CEN['gate'], '기타'), pl(3517, '청구이편한세상 상가', 'place_청구이편한세상상가', CEN['shops'], '상가', '', 0, 2), pl(3518, '청구이편한세상 간판', 'place_청구이편한세상간판', (OX, OZ), '기타', 'noLabel: true, ')]
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q or int(q[1]) not in IDS: return l
        if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', pf, add_)
    # ── 채움 구역 ── 주택가 1의 가장자리를 새 길에 맞춘다
    ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'; r4s = substring(R_4.line, 0, R_4.line.project(Point(D(*J32)))).buffer(9.7)
    def ff(l):
        if tag in l or 'name: "청구이편한세상"' in l: return None
        if not re.match(r'\s*\{ name: "주택가 1", style: "town"', l): return l
        m = re.search(r'pts: (\[\[.*?\]\])', l); g = Polygon(json.loads(m[1])).buffer(0); n = g.union(R_36.buf(11)).union(R_32.buf(10)).union(R_4.buf(30).intersection(G_((594, 1048), (742, 720), (900, 700), (850, 1100), (640, 1069)))).difference(unary_union([SITE, OTH, R_C.buf(1), r4s, R_32.buf(.5), R_36.buf(.5), LineString([J36, (-672.8, -985.5)]).buffer(9.4)])).buffer(-1).buffer(1, join_style=2); G9 = sorted(geoms(n, 200), key=lambda q: -q.area); print('주택가 1', round(g.area), [round(q.area) for q in G9]); return l[:m.start(1)] + ring_(G9[0], .5) + l[m.end(1):] if abs(g.area - G9[0].area) > 5 else l
    edit('FILL_ZONES', ff, [f'  {{ name: "청구이편한세상", style: "empty", pts: {ring_(SITE)} }}, {tag}'])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); CW = [(R_C, (918, 1250), '101동 앞 청구로'), (R_C, (1240, 1230), '청구로1길 앞 청구로'), (R_4, (786, 876), '북서 모퉁이 청구로4길'), (R_4, (722, 1020), '정문 남쪽 청구로4길'), (R_36, (1342, 600), '상가 앞 다산로36길'), (R_36, (1484, 732), '산책로 앞 다산로36길'), (R_36, (1580, 834), '114동 앞 다산로36길')]
    cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {tag} {n}' for r, p, n in CW for q in [r.line.interpolate(r.line.project(Point(D(*p))))]]; ck = [re.match(r'\s*\{ x: [-\d.]+, z: [-\d.]+', l)[0].strip() for l in cw]; K = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l and not any(c in l for c in ck)]
    if K and not K[-1].rstrip().endswith(',') and '//' not in K[-1]: K[-1] += ','
    s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K + cw) + nl + s[e:]
    # 맵 에디터가 저장하면서 잃어버린 속성을 되살린다(청량리역 출구 번호, 회기 가는 길 건널다리 모양)
    for i_, n_ in ((3303, 4), (3304, 5)): s = re.sub(r'(\{ id: %d, (?:(?!exitNo)[^\n])*?line: "1호선")(?=[^\n]*\})(?![^\n]*exitNo)' % i_, r'\g<1>, exitNo: %d' % n_, s, count=1)
    s = re.sub(r'(\{ name: "청량리역~창동 선로 \(2선\)"(?:(?!bridgeStyle)[^\n])*?fence: "rail_chain", )(?=bridgeZones[^\n]*회기 가는 길)', r'\g<1>bridgeStyle: "girder", ', s, count=1)
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

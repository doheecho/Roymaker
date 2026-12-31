# 땅 높이 자료(prugio_ground_data.js)와 도로·장소·공원·나무를 게임에 넣는다. 다시 돌려도 된다(맵 에디터가 꼬리표를 지워도 번호·좌표로 예전 줄을 찾는다)
# 쓰는 법: python3 apply_map.py [버전]   (build.py·pack_all.sh 다음)
import gzip, base64, sys
from ground import *
from ground import _su, _sv
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270207a'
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
    t = '// 신당푸르지오 일대(단지·상가·동화동주민센터·예수소망교회·동화어린이공원·다산로36길 상가) 땅 높이 (tools/make_prugio/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 청구로·다산로36길 북쪽·공원 앞길 둘레(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const PRUGIO_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'prugio_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'PRUGIO_GROUND' not in h:
        def ins(a, new, after=False):
            global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
        ins('import { SDHD_GROUND as SD }', f'import {{ PRUGIO_GROUND as PU }} from "./prugio_ground_data.js?v={VER}"; // 신당푸르지오 일대(부지 안쪽 + 청구로·다산로36길 북쪽·공원 앞길 둘레)\n'); ins('const INNER_DATA = [', '["신당푸르지오", PU], ', True)
        ins('// 무학중·무학여고: 고산자로', '''// 신당푸르지오: 청구로·다산로36길 북쪽·동화어린이공원 앞길 둘레 높이. 신당현대 둘레 땅 위에 얹는다(다른 단지 부지 안에서는 비중 0)
const [pux, puz, puc, pucols, purows] = PU.o;
let PUO = null, PUW = null;
try { if (INNER.some((t) => t.name === "신당푸르지오")) [PUO, PUW] = await Promise.all([grid(PU.O, pucols), grid(PU.W, pucols)]); } catch (e) { console.warn("[신당푸르지오] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); PUO = null; }
const PU_BOX = PUO ? [pux, puz, pux + (pucols - 1) * puc, puz + (purows - 1) * puc] : null; // raw
const puIn = (x, z) => PU_BOX && x > PU_BOX[0] && x < PU_BOX[2] && z > PU_BOX[1] && z < PU_BOX[3];
const puW = (x, z) => (puIn(x, z) && !innerAt(x, z) ? bil(PUW, pucols, purows, (x - pux) / puc, (z - puz) / puc) : 0);
const puO = (x, z) => bil(PUO, pucols, purows, (x - pux) / puc, (z - puz) / puc);
const puY = (x, z, y, w) => y + (puO(x, z) - y) * w;
const puRegion = (x, z) => (puW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -25000 - Math.round((puO(x, z) + 60) / 0.6));

''')
        ins('return mhRegion(x, z) ?? ndRegion(x, z)', ''); h = h.replace('return mhRegion(x, z) ?? ndRegion(x, z)', 'return mhRegion(x, z) ?? puRegion(x, z) ?? ndRegion(x, z)'); h = h.replace('ND_BOX, MH_BOX].filter', 'ND_BOX, MH_BOX, PU_BOX].filter'); h = h.replace('ndW(x, z), mhW(x, z));', 'ndW(x, z), mhW(x, z), puW(x, z));')
        ins('  const nd = ndW(x, z);\n  if (nd > 0) return ndY(x, z, outerBaseY', '  const pu = puW(x, z);\n  if (pu > 0) return puY(x, z, outerBaseY(x, z, base), pu);\n'); ins('  const nd = ndW(x, z);\n  if (nd > 0) return ndY(x, z, groundBaseY', '  const pu = puW(x, z);\n  if (pu > 0) return puY(x, z, groundBaseY(x, z, base), pu) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n')
        assert 'PU_BOX].filter' in h and 'puW(x, z));' in h
    h = re.sub(r'((?:prugio|sdhd)_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [신당푸르지오]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    rd = [f'  {{ a: {pr(NC)}, b: {pr(NQ[0])}, width: 15, sidewalk: 10, crosswalkB: false, signalB: false }}, {tag} 다산로36길 북서쪽(예전 폭 그대로)']; SEG = [(NC, NQ[0])]
    for r in ROADS:
        for i, (a, b_, k) in enumerate(r.segs):
            w, sw = r.W[i]; last = i == len(r.segs) - 1; J = {r1_(JL)} if r is not R_C else set(); f = ''; SEG.append((a, b_))
            for e, p, end in (('A', a, i == 0), ('B', b_, last)):
                if tuple(p) in J or (end and r is R_C): continue
                f += f', crosswalk{e}: false, signal{e}: false'
            cv = '' if r is R_N else f', curve: {pr(k)}'; rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}{cv}, sidewalk: {sw:g}, lanes: {r.lanes}{f} }}, {tag} {r.name}')
    OLD = [((-942.4, -896), (-787.7, -915.3)), ((-737.7, -804.3), (-787.7, -915.3)), ((-714.7, -614.3), (-737.7, -804.3)), ((-1083.3, -1375.8), (-655.8, -969.3))]; fr = lambda a, b_: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b_))); KS = {fr(*q) for q in OLD + SEG}; hit = []
    def rf(l):
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if q and frozenset(((float(q[1]), float(q[2])), (float(q[3]), float(q[4])))) in KS: hit.append(l); return None
        return None if tag in l and 'a: [' in l else l
    edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit))
    CEN = json.load(open(os.path.join(HERE, 'centers.json'))); FIT = json.load(open(os.path.join(HERE, 'warp.json')))
    def pl(i, name, g, c, ty, ex='', h=0., fl=1): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(h - ground_at(round(c[0], 1), round(c[1], 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
    FLR = {'101': 21, '102': 25, '103': 20, '104': 25, '105': 10, '106': 22, '107': 21, '108': 20, '109': 20}; IDS = range(3400, 3416); add_ = [pl(3401 + i, f'신당푸르지오 {k}동', f'place_신당푸르지오{k}동', FIT[k]['at'], '아파트', '', FIT[k]['h'], FLR[k]) for i, k in enumerate(FIT)]
    add_ += [pl(3400, '신당푸르지오', 'place_신당푸르지오단지', (OX, OZ), '기타', 'noLabel: true, '), pl(3410, '신당푸르지오 상가', 'place_신당푸르지오상가', CEN['mall'], '상가'), pl(3411, '동화동주민센터', 'place_동화동주민센터', CEN['center'], '기타', '', 0, 4), pl(3412, '예수소망교회', 'place_예수소망교회', CEN['church'], '교회', '', 0, 4), pl(3413, '다산로36길 상가', 'place_다산로36길상가', CEN['shops'], '상가', 'noLabel: true, '), pl(3414, '신당푸르지오 간판', 'place_신당푸르지오간판', (OX, OZ), '기타', 'noLabel: true, ')]
    STP = {'02213': (511, 215, 1), '02214': (560, 290, -1), '02255': (690, 817, -1)}      # 정류장: 새 청구로 보도 위로
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if q and int(q[1]) in IDS:
            if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
            return None
        q = re.search(r'stopId: "(\d+)"', l)
        if not q or q[1] not in STP: return l
        x, y, sd = STP[q[1]]; d = R_C.line.project(Point(D(x, y))); c, e = [np.array(R_C.line.interpolate(d + v).coords[0]) for v in (0, 1)]; n = np.array((e[1] - c[1], c[0] - e[0])); n = n if (np.array(D(x, y)) - c) @ n > 0 else -n; u = c + n * (11 + 4.6); ang = degrees(atan2(-n[0], -n[1])); print('정류장', q[1], u, ang, l[60:150])
        l = re.sub(r'x: [-\d.]+, z: [-\d.]+', f'x: {r1(u[0])}, z: {r1(u[1])}', l, count=1); return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {r1(ang)}', l)
    edit('PLACES', pf, add_); ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
    edit('FILL_ZONES', lambda l: None if tag in l or '"신당푸르지오 일대' in l or 'pts: [[-725.4, -869.2]' in l else l, [f'  {{ name: "신당푸르지오 일대", style: "empty", pts: {ring_(g)} }}, {tag}' for g in geoms(SITE, 300)])
    pk = B_W.intersection(G_((300, 230), (300, -20), (620, -20), (612, 100), (560, 100), (548, 215), (548, 260), (300, 260))).buffer(-.8); pk = max(geoms(pk), key=lambda q: q.area)
    edit('PARKS', lambda l: None if tag in l or 'id: 3415,' in l else l, [f'  {{ id: 3415, name: "동화어린이공원", noPaint: true, pts: {ring_(pk)} }}, {tag}'])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); CW = [(R_C.line, D(389, 224), '교회 서쪽 청구로'), (R_C.line, D(718, 620), '102동 앞 청구로'), (R_N.line, D(850, 55), '공원 앞길 북쪽 다산로36길'), (R36L, D(1036, 238), '주민센터 앞 다산로36길'), (R36L, D(1255, 480), '정문 앞 다산로36길'), (R36L, D(1040, 790), '지하주차장 앞 다산로36길'), (R36L, D(1040, 880), '1초소 앞 다산로36길')]
    cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {tag} {n}' for l, p, n in CW for q in [l.interpolate(l.project(Point(p)))]]; ck = [re.match(r'\s*\{ x: [-\d.]+, z: [-\d.]+', l)[0].strip() for l in cw]; K = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l and not any(c in l for c in ck)]; s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K + cw) + nl + s[e:]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

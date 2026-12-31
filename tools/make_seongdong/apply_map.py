# 성동고 일대: 땅 높이 자료(seongdong_ground_data.js)와 도로·장소·공원·나무를 게임에 넣는다. 다시 돌려도 된다(맵 에디터가 꼬리표를 지워도 번호·좌표로 예전 줄을 찾는다)
# 쓰는 법: python3 apply_map.py [버전]   (build.py·pack_all.sh 다음)
import gzip, base64, sys
from ground import *
import layout as LY; _all, _n0 = LY._all, LY._n0; from layout import split
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270214a'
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
    t = '// 성동고 일대 땅 높이 (tools/make_seongdong/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길과 골목(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const SEONGDONG_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'seongdong_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'SEONGDONG_GROUND' not in h:
        def ins(a, new, after=False):
            global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
        ins('import { EPYEON_GROUND as EP }', f'import {{ SEONGDONG_GROUND as SG }} from "./seongdong_ground_data.js?v={VER}"; // 성동고·신당초·둘레 주택가(길로 나뉜 블록들 + 퇴계로·난계로·다산로42·44길·퇴계로88·90길 둘레)\n'); ins('const INNER_DATA = [', '["성동고", SG], ', True)
        ins('// 청구이편한세상: 청구로 서쪽', '''// 성동고 일대: 새 골목길과 옮긴 퇴계로 둘레 높이. 하이베르 둘레 땅 위에 얹는다(다른 단지 부지 안에서는 비중 0)
const [sgx, sgz, sgc, sgcols, sgrows] = SG.o;
let SGO = null, SGW = null;
try { if (INNER.some((t) => t.name === "성동고")) [SGO, SGW] = await Promise.all([grid(SG.O, sgcols), grid(SG.W, sgcols)]); } catch (e) { console.warn("[성동고] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); SGO = null; }
const SG_BOX = SGO ? [sgx, sgz, sgx + (sgcols - 1) * sgc, sgz + (sgrows - 1) * sgc] : null; // raw
const sgIn = (x, z) => SG_BOX && x > SG_BOX[0] && x < SG_BOX[2] && z > SG_BOX[1] && z < SG_BOX[3];
const sgW = (x, z) => (sgIn(x, z) && !innerAt(x, z) ? bil(SGW, sgcols, sgrows, (x - sgx) / sgc, (z - sgz) / sgc) : 0);
const sgO = (x, z) => bil(SGO, sgcols, sgrows, (x - sgx) / sgc, (z - sgz) / sgc);
const sgY = (x, z, y, w) => y + (sgO(x, z) - y) * w;
const sgRegion = (x, z) => (sgW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -28000 - Math.round((sgO(x, z) + 60) / 0.6));

''')
        for a_, b_ in (('?? epRegion(x, z)', '?? sgRegion(x, z) ?? epRegion(x, z)'), ('EP_BOX].filter', 'EP_BOX, SG_BOX].filter'), ('epW(x, z)', None)):
            if b_: assert h.count(a_) == 1, (a_, h.count(a_)); h = h.replace(a_, b_)
        i = h.index('export function hanjinWeight'); e = h.index('epW(x, z)', i); h = h[:e] + 'sgW(x, z), ' + h[e:]
        ins('  const ep = epW(x, z);\n  if (ep > 0) return epY(x, z, outerBaseY', '  const sg = sgW(x, z);\n  if (sg > 0) return sgY(x, z, outerBaseY(x, z, base), sg);\n'); ins('  const ep = epW(x, z);\n  if (ep > 0) return epY(x, z, groundBaseY', '  const sg = sgW(x, z);\n  if (sg > 0) return sgY(x, z, groundBaseY(x, z, base), sg) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n')
    h = re.sub(r'(seongdong_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [성동고]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    # ── 길 ── 난계로·퇴계로에 닿는 끝과 큰 네거리만 횡단보도를 두고, 신호는 퇴계로·난계로 큰 갈림길에만
    rd, SEG = [], []; RJ = lambda p: r1_(D(*p)); KN = {**{r1_(p): '' for p in (P1, P2, NK, PW, NE_, _n0[0], _n0[1])}, **{RJ(p): 's' for p in (J1, J2, J5, J6, J7, J8)}, r1_(P3): 's', NN: 's'}
    def cuts(r):                                          # 붉은 포장이 큰길 안까지 번지지 않게 큰길에 닿는 토막은 끝 18을 따로 나눈다
        for (a, b_, k), W9 in zip(r.segs, r.W):
            BG_ = {NE_, NN, r1_(P1)}
            if not r.ex or not ({a, b_} & BG_): yield (a, b_, k), W9, True; continue
            c = k or tuple((np.array(a) + b_) / 2); L9 = LineString([bz(a, b_, c, t) for t in np.linspace(0, 1, 30)]).length; t = 18 / L9 if a in BG_ else 1 - 18 / L9; m, c1, c2 = LY.split(a, b_, c, t); yield (a, m, c1), W9, a not in BG_; yield (m, b_, c2), W9, b_ not in BG_
    for r in ROADS:
        for (a, b_, k), (w, sw), red in cuts(r):
            f = ''; SEG.append((a, b_))
            for e, p in (('A', a), ('B', b_)):
                j = KN.get(tuple(p)); f += f', crosswalk{e}: false, signal{e}: false' if j is None else f', signal{e}: false' if j == 's' else ''
            cv = f', curve: {pr(k)}' if k else ''; sc = ', kind: "school"' if red and r.ex and (r is not R_90 or b_[1] < D(*J2)[1] + 1) and (r is not R_42 or a[0] > D(*J2)[0] - 1) else ''
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}{cv}, sidewalk: {sw:g}{sc}, lanes: {r.lanes}{f} }}, {tag} {r.name}')
    OA, OB, OC, OE = (-252.1, -1886.1), (-332.7, -1905.1), (-271.5, -1803.7), (-206.4, -1788.3); OJ, OT = (-188.1, -1479.7), (-141.8, -1471.4)
    OLD = [(_n0[0], _n0[1]), (NK, OA), (OA, OB), (OB, PW), ((-271.8, -1802.4), OA), (NE_, OE), (OE, OC), (OC, (-390.3, -1831.7)), ((-390.3, -1831.7), (-379.3, -1902)), H29[:2], (H50, OJ), (OJ, OT), (H44, OT), (OT, HE)]
    fr_ = lambda a, b_: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b_))); KS = {fr_(*q) for q in OLD + SEG}; hit = []
    def rf(l):
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if q and frozenset(((float(q[1]), float(q[2])), (float(q[3]), float(q[4])))) in KS: hit.append(l); return None
        if tag in l and 'a: [' in l: return None
        return l.replace('b: [-332.7, -1905.1]', f'b: {pr(P2)}').replace('a: [-332.7, -1905.1]', f'a: {pr(P2)}') if q else l      # 마장로 갈래는 옮긴 퇴계로 마디에 잇는다
    edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit), '/', len(OLD))
    # ── 장소 ──
    CEN = json.load(open(os.path.join(HERE, 'centers.json')))
    def pl(i, name, g, c, ty, ex='', h=0., fl=1): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(h - ground_at(round(c[0], 1), round(c[1], 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
    nl_ = 'noLabel: true, '; hc = D(*FA(40.5, -82)); hh_ = float(gha(*D(*FA(6, -90)))[0]) if SITE.contains(Point(D(*FA(6, -90)))) else float(outer(*D(*FA(6, -90)))[0]) + .45
    add_ = [pl(3740, '성동고 일대', 'place_성동고일대땅', (OX, OZ), '기타', nl_), pl(520, '성동고등학교', 'place_성동고등학교본관', CEN['school'], '학교', '', 0, 5), pl(519, '신당역하나은행', 'place_신영빌딩하나은행', hc, '사무실', '', hh_, 10), pl(3741, '서울신당초등학교', 'place_신당초등학교', CEN['sindang'], '학교', '', 0, 4), pl(3742, '중구보훈회관', 'place_중구보훈회관', CEN['boh'], '기타', '', 0, 5),
        pl(3743, '성동고 북쪽 상가', 'place_성동고북쪽상가', CEN['north'], '상가', nl_, 0, 5), pl(3744, '신당동 주택가 서쪽', 'place_신당동주택가서쪽', CEN['west'], '기타', nl_, 0, 4), pl(3745, '신당동 주택가 남쪽', 'place_신당동주택가남쪽', CEN['south'], '기타', nl_, 0, 4), pl(3746, '신당동 주택가 동쪽', 'place_신당동주택가동쪽', CEN['east'], '기타', nl_, 0, 4), pl(3747, '성동고 일대 간판', 'place_성동고일대간판', (OX, OZ), '기타', nl_)]
    IDS = {519, 520, *range(3740, 3748)}; STP = {1296: (-239.5, -1867.7), 1297: (-281.3, -1908.4), 1298: (-361.5, -1896.6)}
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q: return l
        i = int(q[1])
        if i in STP and f'x: {r1(STP[i][0])}, z: {r1(STP[i][1])}' in l:      # 옮긴 퇴계로를 따라 정류장도 같은 거리만큼
            p = np.array(STP[i]); o = min((LineString([a, b_]) for a, b_ in ((NK, OA), (OA, OB), (OB, (-400, -1913)))), key=lambda s_: s_.distance(Point(p))); q0 = np.array(o.interpolate(o.project(Point(p))).coords[0]); d = p - q0; t = min((x_.line for x_ in BIG), key=lambda s_: s_.distance(Point(p - d))); n = np.array(t.interpolate(t.project(Point(p - d))).coords[0]) + d; return l.replace(f'x: {r1(p[0])}, z: {r1(p[1])}', f'x: {r1(n[0])}, z: {r1(n[1])}')
        if i not in IDS: return l
        if i > 3000 and not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', pf, add_)
    # ── 채움 구역 ── 새로 만든 블록과 길만큼 주택가 1에서 뺀다
    ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'; extra = []
    def ff(l):
        if tag in l or 'name: "성동고 일대"' in l or 'name: "주택가 1 나머지"' in l: return None
        if not re.match(r'\s*\{ name: "주택가 1", style: "town"', l): return l
        m = re.search(r'pts: (\[\[.*?\]\])', l); g = Polygon(json.loads(m[1])).buffer(0); n = g.difference(unary_union([_all, SITE, OTH] + [q.buf(.5) for q in ROADS])).buffer(-1.5).buffer(1.5, join_style=2); G9 = sorted(geoms(n, 300), key=lambda q: -q.area); print('주택가 1', round(g.area), [round(q.area) for q in G9]); extra.extend(l[:m.start(1)].replace('주택가 1', '주택가 1 나머지') + ring_(q, .5) + l[m.end(1):].split('//')[0].rstrip().rstrip(',') + f', {tag}' for q in G9[1:]); return l[:m.start(1)] + ring_(G9[0], .5) + l[m.end(1):] if abs(g.area - G9[0].area) > 5 else l
    BL9 = [f'  {{ name: "성동고 일대", style: "empty", pts: {ring_(g)} }}, {tag}' for g in BLOCKS]
    i = s.index('export const FILL_ZONES = ['); edit("FILL_ZONES", ff, BL9)
    if extra: edit('FILL_ZONES', lambda l: l, extra) if not all(e in s for e in extra) else None
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    i = s.index('export const CROSSWALKS = ['); e = s.index('];', i); CW = [(R_90, FC(362, -330), '정보관 옆 퇴계로90길'), (R_90, FC(362, -222), '신당야학 앞'), (R_44E, FN(120, 3), '정문 동쪽 다산로44길'), (R_44E, FN(290, 3), '농구장 앞 다산로44길'), (R_42, FS(228, 351), '운동장 남쪽 다산로42길'), (R_42, FS(500, 346), '신당초 남문 앞'), (R_88, (655, 643), '신당오길'), (R_88G, FF(180, 6), '퇴계로88가길')]
    cw = [f'  {{ x: {r1(q.x)}, z: {r1(q.y)} }}, {tag} {n}' for r, p, n in CW for q in [r.line.interpolate(r.line.project(Point(D(*p))))]]; ck = [re.match(r'\s*\{ x: [-\d.]+, z: [-\d.]+', l)[0].strip() for l in cw]; K = [l for l in s[i:e].split(nl)[1:] if l.strip() and tag not in l and not any(c in l for c in ck)]
    if K and not K[-1].rstrip().endswith(',') and '//' not in K[-1]: K[-1] += ','
    s = s[:i] + nl.join(['export const CROSSWALKS = ['] + K + cw) + nl + s[e:]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

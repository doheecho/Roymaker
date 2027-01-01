# 서울숲푸르지오·달맞이근린공원: 땅 높이 자료(sforest_ground_data.js)와 도로·장소·공원·나무를 게임에 넣는다. 다시 돌리면 예전 줄([서숲푸])을 지우고 새로 넣는다
# 쓰는 법: python3 apply_map.py [버전]   (build.py·pack_all.sh 다음)
import gzip, base64, sys, random
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270305a'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45
BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6)); _rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_); BM &= ~(_rim & (OT - .45 < FL - .1))      # 가장자리 한 뼘은 길 높이 그대로
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
C_ = 2; b = unary_union([r.buf(FALL + 10) for r in ROADS] + [q.line.buffer(14) for q in PATHS] + [Point(CLR).buffer(30), TK.buffer(36)]).bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3; ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
ij = lambda x, z: (int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_)))
def ground_at(x, z):
    i, j = ij(x, z); return float(LO[i, j]) if 0 <= i < R2 and 0 <= j < C2 and BM[i, j] else float(outer(x, z)[0])
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    t = '// 서울숲푸르지오 1·2차와 달맞이근린공원 땅 높이 (tools/make_sforest/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길·단지 길·공원 산책로(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const SFOREST_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'sforest_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'SFOREST_GROUND' not in h:
        def ins(a, new, after=False):
            global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
        ins('import { SAMSUNG_GROUND as SR }', f'import {{ SFOREST_GROUND as SF }} from "./sforest_ground_data.js?v={VER}"; // 서울숲푸르지오 1·2차·달맞이근린공원(길로 나뉜 네 블록 + 금호로 남쪽·금호로1·3길·독서당로46길·단지 길·산책로 둘레)\n'); ins('const INNER_DATA = [', '["서울숲푸르지오", SF], ', True)
        ins('// 금호삼성래미안: 옮긴 금호로', '''// 서울숲푸르지오·달맞이근린공원: 금호로 남쪽·금호로1·3길·단지 길·산책로 둘레 높이. 금호삼성래미안 둘레 땅 위에 얹는다(다른 단지 부지 안에서는 비중 0)
const [sfx, sfz, sfc, sfcols, sfrows] = SF.o;
let SFO = null, SFW = null;
try { if (INNER.some((t) => t.name === "서울숲푸르지오")) [SFO, SFW] = await Promise.all([grid(SF.O, sfcols), grid(SF.W, sfcols)]); } catch (e) { console.warn("[서울숲푸르지오] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); SFO = null; }
const SF_BOX = SFO ? [sfx, sfz, sfx + (sfcols - 1) * sfc, sfz + (sfrows - 1) * sfc] : null; // raw
const sfIn = (x, z) => SF_BOX && x > SF_BOX[0] && x < SF_BOX[2] && z > SF_BOX[1] && z < SF_BOX[3];
const sfW = (x, z) => (sfIn(x, z) && !innerAt(x, z) ? bil(SFW, sfcols, sfrows, (x - sfx) / sfc, (z - sfz) / sfc) : 0);
const sfO = (x, z) => bil(SFO, sfcols, sfrows, (x - sfx) / sfc, (z - sfz) / sfc);
const sfY = (x, z, y, w) => { const q = srW(x, z); if (q > 0) y = srY(x, z, y, q); return y + (sfO(x, z) - y) * w; };
const sfRegion = (x, z) => (sfW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -30000 - Math.round((sfO(x, z) + 60) / 0.6));

''')
        for a_, b_ in (('?? srRegion(x, z)', '?? sfRegion(x, z) ?? srRegion(x, z)'), ('SR_BOX].filter', 'SR_BOX, SF_BOX].filter')): assert h.count(a_) == 1, (a_, h.count(a_)); h = h.replace(a_, b_)
        i = h.index('export function hanjinWeight'); e = h.index('srW(x, z)', i); h = h[:e] + 'sfW(x, z), ' + h[e:]
        ins('  const sr = srW(x, z);\n  if (sr > 0) return srY(x, z, outerBaseY', '  const sf = sfW(x, z);\n  if (sf > 0) return sfY(x, z, outerBaseY(x, z, base), sf);\n'); ins('  const sr = srW(x, z);\n  if (sr > 0) return srY(x, z, groundBaseY', '  const sf = sfW(x, z);\n  if (sf > 0) return sfY(x, z, groundBaseY(x, z, base), sf) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n')
    h = re.sub(r'(sforest_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [서숲푸]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K_[-1].split('//')[0].rstrip().endswith((',', '[')): q = K_[-1].split('//', 1); K_[-1] = q[0].rstrip() + ',' + (' //' + q[1] if len(q) > 1 else '')
        print(name, len(L), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
    # ── 길 ──
    fr_ = lambda a, b_: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b_)))
    OLD = [((-101, 1642), (-73.9, 1657.9)), ((-73.9, 1657.9), (-138.9, 1728.9)), ((-19.4, 1644.2), (-36.8, 1648.6)), ((-36.8, 1648.6), (-73.9, 1657.9)), ((-19.4, 1644.2), (-33.5, 1661.7)), (N3, (10, 1702)), DT1[:2], DT2[:2]]; KS = {fr_(*q) for q in OLD}; hit = []      # 단지 안을 지나던 옛 길과 나눈 뚝섬로·금호로 토막
    def rf(l):
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if q and fr_((q[1], q[2]), (q[3], q[4])) in KS: hit.append(l); return None
        return None if tag in l else l
    rd = []; CROSS = {(R_P.name, r1_(K)): 1, (R_3.name, r1_(N3)): 1, (R_KH.name, r1_(N3)): 2, (R_KH.name, r1_(K)): 1, (RG.name, r1_(PZ)): 1, (RH.name, r1_(JB)): 1, (R_1B.name, r1_(P3)): 1}      # 1 횡단보도만, 2 신호까지
    for r in ROADS:
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''
            for e, p in (('A', a), ('B', b_)): v = CROSS.get((r.name, tuple(p)), 0) if (e == 'A' and i == 0) or (e == 'B' and i == len(r.segs) - 1) else 0; f += ['', f', signal{e}: false', ''][v] if v else f', crosswalk{e}: false, signal{e}: false'
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {r.sw:g}, lanes: {r.lanes}{r.ex}{f} }}, {tag} {r.name}')
    for (A, B_, _c), M_0, (c1, c2) in ((DT1, JS, DC1), (DT2, JB, DC2)): rd += [f'  {{ a: {pr(A)}, b: {pr(M_0)}, width: 26, curve: {pr(c1)}, sidewalk: 4, lanes: 6, crosswalkB: false, signalB: false }}, {tag} 뚝섬로', f'  {{ a: {pr(M_0)}, b: {pr(B_)}, width: 26, curve: {pr(c2)}, sidewalk: 4, lanes: 6, crosswalkA: false, signalA: false }}, {tag} 뚝섬로']
    edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit))
    # ── 장소 ──
    def pl(i, name, g, c, ty, h_=0., fl=1, sc=S, ex=''): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(h_ - ground_at(round(float(c[0]), 1), round(float(c[1]), 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {sc:g}, terrain: "baked" }}, {tag}'
    nl_ = 'noLabel: true, '; add_ = [pl(3800, '서울숲푸르지오 1차', 'place_서울숲푸르지오1차단지', D1O, '기타', ex=nl_), pl(3801, '서울숲푸르지오 2차', 'place_서울숲푸르지오2차단지', D2O, '기타', ex=nl_), pl(3802, '달맞이근린공원', 'place_달맞이근린공원', PO, '기타', .28, ex=nl_), pl(3803, '서울숲푸르지오 간판', 'place_서울숲푸르지오간판', (OX, OZ), '기타', ex=nl_)]
    add_ += [pl((3710 if k < 200 else 3630) + k, f"서울숲푸르지오 {k}동", f'place_서울숲푸르지오{k}동', d['c'], '아파트', d['h'] + .02, d['F'], SB) for k, d in DONG.items()]; IDS = {int(re.search(r'id: (\d+)', l)[1]) for l in add_}
    STOP = {1739: (R_KH, None, 15.2), 1711: (R_KH, None, 15.2), 1788: (R_P, None, 6.6)}      # 옮긴 길의 정류장을 새 보도 위로
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q: return l
        i = int(q[1])
        if i in IDS and '서울숲푸르지오' not in l and '달맞이' not in l: raise SystemExit('번호 겹침: ' + l[:120])
        if i in IDS: return None
        if i in STOP and '버스정류장' in l:
            r, _, off = STOP[i]; m = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); p = np.array((float(m[1]), float(m[2]))); 
            if i == 1788: p = np.array((-14.0, 1660.0))
            t = np.clip(r.line.project(Point(p)), 8, r.L - 8); a, b_ = [np.array(r.line.interpolate(t + e).coords[0]) for e in (-1, 1)]; u = (b_ - a) / np.hypot(*(b_ - a)); n = np.array((-u[1], u[0])); c = (a + b_) / 2; n = n if (p - c) @ n > 0 else -n; c = c + n * off; print('정류장', i, p, '→', c.round(1)); l = l.replace(m[0], f'x: {r1(c[0])}, z: {r1(c[1])}', 1)
        return l
    edit('PLACES', pf, add_)
    ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "서울숲푸르지오", style: "empty", pts: {ring_(g)} }}, {tag}' for g in BLOCKS] + [f'  {{ name: "달맞이근린공원", style: "empty", pts: {ring_(PARK)} }}, {tag}'])
    _pg = max(geoms(PARKZ.difference(DONG[212]['ft'].buffer(8)).intersection(Polygon([N(*p) for p in ((400, 345), (830, 345), (830, 480), (400, 480))]))), key=lambda g: g.area)
    GREEN = unary_union([PARK, SITE]).buffer(16).buffer(-16).difference(unary_union([SITE.buffer(.6)] + [r.buf() for r in ROADS])); GREEN = max(geoms(GREEN), key=lambda g: g.intersection(PARK).area); print('공원', round(PARK.area), round(GREEN.area), GREEN.bounds)      # 공원과 단지 옹벽 사이 틈까지 풀밭
    edit('PARKS', lambda l: None if tag in l or 'name: "달맞이근린공원"' in l else l, [f'  {{ id: 15, name: "달맞이근린공원", fine: 4, pts: {ring_(GREEN)} }}, {tag}', f'  {{ id: 3805, name: "푸른어린이공원", noPaint: true, pts: {ring_(_pg)} }}, {tag}'])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1), Point(CLR).buffer(17), Point(ENT).buffer(11)] + [r.buf() for r in ROADS] + [q.line.buffer(4.5) for q in PATHS]); near = PARK.buffer(40); T2_ = [t for t in T9 if not no.contains(Point(t[:2]))]
    q_ = random.Random(61); g = PARK.buffer(-5).difference(unary_union([q.line.buffer(26) for q in PATHS] + [Point(CLR).buffer(24)])); b0 = g.bounds; near_ = [t for t in T2_ if near.contains(Point(t[:2]))]; N_ = []
    for _ in range(6000):
        t = (round(q_.uniform(b0[0], b0[2]), 1), round(q_.uniform(b0[1], b0[3]), 1))
        if len(N_) < 110 and g.contains(Point(t)) and all(hypot(t[0] - u[0], t[1] - u[1]) > 11 for u in N_ + near_): N_.append(t)
    if tag + ' 나무' not in s: T2_ += [list(t) for t in N_]
    print('나무', len(T9), len(T2_)); s = s[:m.start(1)] + json.dumps(T2_) + s[m.end(1):]; s = s.replace('export const TREES = ', f'{tag} 나무: 달맞이근린공원 숲 나무를 더했다{nl}export const TREES = ', 1) if tag + ' 나무' not in s else s
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

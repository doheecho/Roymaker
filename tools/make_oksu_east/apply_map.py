# 옥수역 동쪽 블록: 땅 높이 자료(oksu_east_ground_data.js)와 도로·장소·나무를 게임에 넣는다. 다시 돌리면 예전 줄([옥수동쪽])을 지우고 새로 넣는다
# 쓰는 법: python3 apply_map.py [버전]   (build.py·pack_all.sh 다음)
import gzip, base64, sys, random
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270324a'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45
BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6)); _rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_); BM &= ~(_rim & (OT - .45 < FL - .1))      # 가장자리 한 뼘은 길 높이 그대로
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
_ed = BF & ~shapely.contains_xy(SITE.buffer(-7), px_, pz_); _P = shapely.points(px_[_ed], pz_[_ed]); _q = shapely.line_interpolate_point(SITE.boundary, shapely.line_locate_point(SITE.boundary, _P)); LO[_ed] = np.minimum(LO[_ed], outer(shapely.get_x(_q), shapely.get_y(_q)) - .5)      # 밖이 낮은 옹벽 안쪽은 바깥 높이까지 파서 지형 삼각형이 벽 밖으로 비치지 않게
_sh = shapely.contains_xy(Polygon(SFP).buffer(4), px_, pz_) & BF; LO[_sh] = np.minimum(LO[_sh], -47.3)      # 어울림 상가 안(지붕마당 밑)은 1층 바닥 밑까지 판다
C_ = 2; b = unary_union([r.buf(FALL + 10) for r in ROADS] + []).bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3; ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
ij = lambda x, z: (int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_)))
def ground_at(x, z):
    i, j = ij(x, z); return float(LO[i, j]) if 0 <= i < R2 and 0 <= j < C2 and BM[i, j] else float(outer(x, z)[0])
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    t = '// 옥수역 동쪽 블록 땅 높이 (tools/make_oksu_east/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길·단지 길·(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const OKSU_EAST_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'oksu_east_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'OKSU_EAST_GROUND' not in h:
        def ins(a, new, after=False):
            global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
        ins('import { SFOREST_GROUND as SF }', f'import {{ OKSU_EAST_GROUND as OE }} from "./oksu_east_ground_data.js?v={VER}"; // 옥수역 동쪽(옥수현대·어울림·강변풍림아이원·미타사 주택가 블록 + 독서당로40·42길·단지 길 둘레)\n'); ins('const INNER_DATA = [', '["옥수동쪽", OE], ', True)
        ins('// 서울숲푸르지오·달맞이근린공원: 금호로 남쪽', """// 옥수역 동쪽 블록: 독서당로40·42길, 옥수현대·풍림 단지 길 둘레 높이
const [oex, oez, oec, oecols, oerows] = OE.o;
let OEO = null, OEW = null;
try { if (INNER.some((t) => t.name === "옥수동쪽")) [OEO, OEW] = await Promise.all([grid(OE.O, oecols), grid(OE.W, oecols)]); } catch (e) { console.warn("[옥수동쪽] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); OEO = null; }
const OE_BOX = OEO ? [oex, oez, oex + (oecols - 1) * oec, oez + (oerows - 1) * oec] : null; // raw
const oeIn = (x, z) => OE_BOX && x > OE_BOX[0] && x < OE_BOX[2] && z > OE_BOX[1] && z < OE_BOX[3];
const oeW = (x, z) => (oeIn(x, z) && !innerAt(x, z) ? bil(OEW, oecols, oerows, (x - oex) / oec, (z - oez) / oec) : 0);
const oeWo = (x, z) => (oeIn(x, z) ? bil(OEW, oecols, oerows, (x - oex) / oec, (z - oez) / oec) : 0); // 부지 안도 새 높이로 답한다
const oeO = (x, z) => bil(OEO, oecols, oerows, (x - oex) / oec, (z - oez) / oec);
const oeY = (x, z, y, w) => y + (oeO(x, z) - y) * w;
const oeRegion = (x, z) => (oeW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -43000 - Math.round((oeO(x, z) + 60) / 0.6));

""")
        for a_, b_ in (('pcRegion(x, z) ??', 'pcRegion(x, z) ?? oeRegion(x, z) ??'), ('_BOX].filter', '_BOX, OE_BOX].filter'), ('xw = Math.max(', 'xw = Math.max(oeW(x, z), ')): assert h.count(a_) == 1, (a_, h.count(a_)); h = h.replace(a_, b_)
        ins('  const pc = pcWo(x, z);\n', '  const oe = oeWo(x, z);\n  if (oe > 0) return oeY(x, z, base, oe);\n'); ins('  const pc = pcW(x, z);\n', '  const oe = oeW(x, z);\n  if (oe > 0) return oeY(x, z, groundBaseY(x, z, base), oe) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0);\n')
    h = re.sub(r'(oksu_east_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [옥수동쪽]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K_[-1].split('//')[0].rstrip().endswith((',', '[')): q = K_[-1].split('//', 1); K_[-1] = q[0].rstrip() + ',' + (' //' + q[1] if len(q) > 1 else '')
        print(name, len(L), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
    # ── 길 ── 동호대교 동쪽 고가 밑으로 어림해 놓았던 좁은 길 3토막을 지우고 실제 자리(독서당로40·42길)로
    fr_ = lambda a, b_: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b_)))
    KS = {fr_(*q) for q in (((-899.3, 2266.8), (-940.5, 2126)), ((-940.5, 2126), (-976.4, 1939.7)), ((-976.4, 1939.7), (-999.4, 1837.1)))}; hit = []
    def rf(l):
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\], width: 8,', l)
        if q and fr_((q[1], q[2]), (q[3], q[4])) in KS: hit.append(l); return None
        return None if tag in l else l
    rd = []; CROSS = {(R_42.name, r1_(N0)): 1, (R_40.name, r1_(NK1)): 1, (R_P.name, r1_(NK2)): 1, (R_H1.name, r1_(J1)): 1, (R_40.name, r1_(J1)): 1}      # 횡단보도만
    for r in ROADS:
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''
            for e, p in (('A', a), ('B', b_)): v = CROSS.get((r.name, tuple(p)), 0) if (e == 'A' and i == 0) or (e == 'B' and i == len(r.segs) - 1) else 0; f += f', signal{e}: false' if v else f', crosswalk{e}: false, signal{e}: false'
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {r.sw:g}, lanes: {r.lanes}{r.ex}{f} }}, {tag} {r.name}')
    edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit))
    # 동호대교 동쪽 차도: 기준 지도보다 4~6m 동쪽이라 독서당로42길을 덮던 마디를 제자리 쪽(서쪽)으로
    for a_, b_ in (('b: [-999.4, 1837.1], width: 14, curve: [-986.4, 1787.5]', 'b: [-1006.4, 1837.1], width: 14, curve: [-993.4, 1787.5]'), ('a: [-999.4, 1837.1], b: [-995.4, 1912.3], width: 14', 'a: [-1006.4, 1837.1], b: [-1002.4, 1912.3], width: 14'), ('a: [-995.4, 1912.3], b: [-988.4, 1986.8], width: 14, curve: [-992.9, 1949.7]', 'a: [-1002.4, 1912.3], b: [-992.9, 1986.8], width: 14, curve: [-999.4, 1949.7]'), ('a: [-988.4, 1986.8], b: [-976.5, 2059.7], width: 14, curve: [-984, 2023.9]', 'a: [-992.9, 1986.8], b: [-976.5, 2059.7], width: 14, curve: [-986.3, 2023.9]')):
        assert s.count(a_) + s.count(b_) == 1, a_; s = s.replace(a_, b_)
    # ── 장소 ──
    MV = VER
    def pl(i, name, g, c, ty, h_=0., fl=1, ex=''): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(h_ - ground_at(round(float(c[0]), 1), round(float(c[1]), 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", ver: "{MV}" }}, {tag}'
    nl_ = 'noLabel: true, '; add_ = [pl(5200, '옥수동 주택가 땅', 'place_옥수동주택가땅', D1, '기타', ex=nl_), pl(5201, '옥수현대아파트 단지', 'place_옥수현대아파트단지', D2, '기타', ex=nl_), pl(5202, '옥수어울림·강변풍림 단지', 'place_옥수어울림풍림단지', D3, '기타', ex=nl_), pl(5203, '독서당로42길 주택가', 'place_옥수동주택가', D1, '기타', ex=nl_), pl(5204, '미타사', 'place_옥수미타사', D1, '기타', ex=nl_), pl(5205, '옥수현대아파트 상가', 'place_옥수현대상가', D2, '기타', ex=nl_), pl(5206, '옥수어울림 상가', 'place_옥수어울림상가', D3, '기타', ex=nl_), pl(5207, '옥수동 간판', 'place_옥수동쪽간판', (OX, OZ), '기타', ex=nl_)]
    FM = dict(H=('옥수현대아파트', 5210), U=('옥수어울림', 5220), P=('옥수강변풍림아이원', 5230)); DG = {}
    for k, d in DONG.items():
        if k[0] in FM: nm, i0 = FM[k[0]]; no = int(k[1:]); DG[k] = (i0 + no - 100, f'{nm} {no}동', f'place_{nm}{no}동', f'texShare: "oksu{k[0]}", ')
        else: DG[k] = {'S101': (5240, '동인샤인빌아파트', 'place_옥수동인샤인빌', ''), 'E101': (5241, '옥수이테크빌아파트', 'place_옥수이테크빌', '')}[k]
        i, nm, g, ex = DG[k]; add_.append(pl(i, nm, g, d['c'], '아파트', d['h'] + .02, d['F'], ex))
    IDS = {int(re.search(r'id: (\d+)', l)[1]) for l in add_}
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q or tag in l: return None if q else l
        i = int(q[1])
        if i in IDS: raise SystemExit('번호 겹침: ' + l[:120])
        if i == 660: l = re.sub(r', ver: "\w+"', '', l).replace('terrain: "baked"', 'terrain: "baked", ver: "20270326a"')      # 어림 상가를 뗀 옥수역 모델
        if i == 1806:                                     # 옥수역 버스정류장: 새 독서당로40길 서쪽 보도 위로
            p = np.array((-909.5, 2208.7)); t = R_40.line.project(Point(p)); a, b_ = [np.array(R_40.line.interpolate(t + e).coords[0]) for e in (-1, 1)]; u = (b_ - a) / np.hypot(*(b_ - a)); n = np.array((-u[1], u[0])); c = (a + b_) / 2; n = n if (p - c) @ n > 0 else -n; c = c + n * (R_40.w / 2 + R_40.sw + 1.6); l = re.sub(r'x: [-\d.]+, z: [-\d.]+', f'x: {r1(c[0])}, z: {r1(c[1])}', l, count=1); print('정류장', c.round(1))
        return l
    edit('PLACES', pf, add_)
    ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "옥수동쪽", style: "empty", pts: {ring_(g)} }}, {tag}' for g in (BIG, PLAZA, CORNER)])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([BIG.buffer(1)] + [r.buf() for r in ROADS]); T2_ = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2_)); s = s[:m.start(1)] + json.dumps(T2_) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['neighborhood3d.js'] = F['neighborhood3d.js'].replace('/place_(옥수역|', '/place_(옥수|', 1); F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

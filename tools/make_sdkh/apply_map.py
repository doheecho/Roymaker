# 신당KCC스위첸·신당파인힐하나유보라: 땅 높이 자료(sdkh_ground_data.js)와 도로·장소를 게임에 넣는다. 다시 돌려도 된다
# 쓰는 법: python3 apply_map.py [버전]   (build.py·pack_all.sh 다음)
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270328a'; tag = '// [신당KCC·유보라]'
def cm(A): D9 = np.round(A * 100).astype(np.int32); D9 = np.hstack([D9[:, :1], np.diff(D9, axis=1)]); return base64.b64encode(gzip.compress(D9.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45
BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6)); _rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_); BM &= ~(_rim & (OT - .45 < FL - .1))      # 가장자리 한 뼘은 길 높이 그대로
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
C_ = 2; b = unary_union([r.buf(FALL + 10) for r in ROADS]).bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3; ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
_ij = lambda x, z: (int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_)))
ground_at = lambda x, z: float(LO[_ij(x, z)]) if BM[_ij(x, z)] else float(outer(x, z)[0])
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    t = '// 신당KCC스위첸·신당파인힐하나유보라 땅 높이 (tools/make_sdkh/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 난계로10길 둘레(raw 2) O=길 높이, W=비중. edge/rings: 부지 둘레\nexport const SDKH_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'sdkh_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'SDKH_GROUND' not in h:
        def ins(a, new, after=False):
            global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
        def sub(a, c):
            global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, c)
        ins('import { DDP_GROUND as DP }', f'import {{ SDKH_GROUND as KH }} from "./sdkh_ground_data.js?v={VER}"; // 신당KCC스위첸·하나유보라·난계로변 주택(부지 안쪽 + 난계로10길 둘레)\n'); ins('const INNER_DATA = [', '["신당KCC유보라", KH], ', True)
        ins('// DDP: 둘레 길 높이', '''// 신당KCC스위첸·하나유보라: 두 단지 사이 난계로10길 높이. 둘레의 다른 땅 위에 얹는다(단지 부지 안에서는 비중 0)
const [khx, khz, khc, khcols, khrows] = KH.o;
let KHO = null, KHW = null;
try { if (INNER.some((t) => t.name === "신당KCC유보라")) [KHO, KHW] = await Promise.all([grid(KH.O, khcols), grid(KH.W, khcols)]); } catch (e) { console.warn("[신당KCC유보라] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); KHO = null; }
const KH_BOX = KHO ? [khx, khz, khx + (khcols - 1) * khc, khz + (khrows - 1) * khc] : null; // raw
const khIn = (x, z) => KH_BOX && x > KH_BOX[0] && x < KH_BOX[2] && z > KH_BOX[1] && z < KH_BOX[3];
const khW = (x, z) => (khIn(x, z) && !innerAt(x, z) ? bil(KHW, khcols, khrows, (x - khx) / khc, (z - khz) / khc) : 0);
const khO = (x, z) => bil(KHO, khcols, khrows, (x - khx) / khc, (z - khz) / khc);
const khY = (x, z, y) => { const w = khW(x, z); return w > 0 ? y + (khO(x, z) - y) * w : y; };
const khRegion = (x, z) => (khW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -38000 - Math.round((khO(x, z) + 60) / 0.6));

''')
        ins('if (!geumbukInside(x, z)) return ', 'khRegion(x, z) ?? ', True); ins('].filter(Boolean); // 단지별', ', KH_BOX'); ins('const xw = Math.max(', 'khW(x, z), ', True)
        sub('const y = hanjinOuterY0(x, z, base), hs', 'const y = khY(x, z, hanjinOuterY0(x, z, base)), hs'); sub('const y = hanjinGroundY0(x, z, base), hs', 'const y = khY(x, z, hanjinGroundY0(x, z, base)) - (khW(x, z) > 0 && INNER.some((q) => q.outline(x, z)) ? 0.1 : 0), hs')
    h = re.sub(r'(sdkh_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    # ── 길 ──
    w_, sw_, ln_ = WSR; rd = [f'  {{ a: {pr(JN)}, b: [220.6, -1828.5], width: {w_}, sidewalk: {sw_:g}, lanes: {ln_} }}, {tag} 왕십리로(난계로~왕십리로39길, 차도 넓힘)']
    for r in (R10, R39):
        n = len(r.segs)
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''.join(f', crosswalk{e}: false, signal{e}: false' for e, c in (('A', i > 0), ('B', True)) if c); f += ', signalA: false' if i == 0 else ''
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, curve: {pr(k)}, sidewalk: {r.sw:g}, lanes: {r.lanes}, {r.ex if i else ""}{f.lstrip(", ")} }}, {tag} {r.name}')
    rd.append(f'  {{ a: {pr(R39.segs[-1][1])}, b: [277.9, -1590.3], width: {R39.w:g}, curve: [241.5, -1594.5], sidewalk: {R39.sw:g}, lanes: 2, crosswalkA: false, signalA: false, crosswalkB: false, signalB: false }}, {tag} 왕십리로39길')
    for n, a, b_, w in GATES: rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}, sidewalk: 0, townGate: true }}, {tag} {n}')
    OLD = [((-82.7, -1846.1), (220.6, -1828.5)), ((195.7, -1829.9), (233.3, -1627.6)), ((277.9, -1590.3), (233.3, -1627.6))]; KS = {frozenset(q) for q in OLD}; hit = []
    def rf(l):
        if tag in l and 'a: [' in l: return None
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if q and frozenset(((float(q[1]), float(q[2])), (float(q[3]), float(q[4])))) in KS: hit.append(l); return None
        return l
    edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit))
    # ── 장소 ──
    CEN = json.load(open(os.path.join(HERE, 'centers.json')))
    def pl(i, name, g, c, ty, ex='', h=0., fl=1): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(h - ground_at(round(float(c[0]), 1), round(float(c[1]), 1)), 2):g}, {ex}model: "models/place_{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", ver: "{VER}" }}, {tag}'
    FLR = dict(HN101=20, HN102=20, HN103=20, HN104=20, HN105=18, HN106=18, KCC101=15, KCC102=13, KCC103=16)      # GLB 높이에서 어림한 층수
    add_ = [pl(4900 + i, f'신당파인힐하나유보라 {k[2:]}동' if k[0] == 'H' else f'신당KCC스위첸 {k[3:]}동', f'신라파인힐하나유보라{k[2:]}' if k[0] == 'H' else f'신당KCC스위첸{k[3:]}', (REG0[k]['x'], REG0[k]['z']), '아파트', '', BASE[k], FLR[k]) for i, k in enumerate(FPR)]
    nl_ = 'noLabel: true, '; add_ += [pl(4910, '신당파인힐하나유보라 단지', '신당파인힐하나유보라단지', (OX, OZ), '기타', nl_), pl(4911, '신당파인힐하나유보라 상가', '신당파인힐하나유보라상가', CEN['mall'], '상가', '', 0, 3), pl(4912, '난계로 415번지 주택', '난계로415번지주택', CEN['houses'], '기타', nl_), pl(4913, '신당KCC스위첸 단지', '신당KCC스위첸단지', (OX, OZ), '기타', nl_), pl(4914, '신당KCC스위첸·하나유보라 간판', '신당KCC하나유보라간판', (OX, OZ), '기타', nl_)]
    u = np.array([220.6 + 82.7, -1828.5 + 1846.1]); u /= np.hypot(*u); v = np.array([-u[1], u[0]])      # v = 남쪽
    def stop(x, side): q = np.array(JN) + u * ((x - JN[0]) / u[0]) + v * side * (w_ / 2 + 2.2); return f'x: {r1(q[0])}, z: {r1(q[1])}'
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q: return l
        i = int(q[1])
        if i in (439, 1295): return re.sub(r'x: [-\d.]+, z: [-\d.]+', stop(83.5, 1) if i == 439 else stop(111.5, -1), l, count=1)
        if not 4900 <= i < 4920: return l
        if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', pf, add_)
    ring_ = lambda g, t=.5: '[' + ', '.join(pr(c) for c in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
    edit('FILL_ZONES', lambda l: None if tag in l or 'name: "신당파인힐하나유보라"' in l or 'name: "신당KCC스위첸"' in l else l, [f'  {{ name: "{n}", style: "empty", pts: {ring_(g)} }}, {tag}' for n, g in (('신당파인힐하나유보라', A_), ('신당KCC스위첸', B_))])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1), R10.buf(), R39.buf(), WS.buffer(w_ / 2 + .5)]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
    if '|신당파인힐' not in F['neighborhood3d.js']: a = '그랜드하얏트|신라호텔|국립극장|'; assert F['neighborhood3d.js'].count(a) == 1; F['neighborhood3d.js'] = F['neighborhood3d.js'].replace(a, a + '신당파인힐|신라파인힐|신당KCC|난계로415번지|')
    [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

# 불암산 힐링타운: 땅 높이 자료(buramsan_ground_data.js)와 장소·공원·공원 이벤트·도로를 게임에 넣는다. 다시 돌려도 된다
# 쓰는 법: python3 apply_map.py [버전]   (build.py·압축 다음. run.sh가 한꺼번에 한다)
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270328a'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = 1.0; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45
BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6)); _rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_); BM &= ~(_rim & (OT - .45 < FL - .1))      # 가장자리 한 뼘은 길 높이 그대로
_dp = np.zeros(px_.shape); _dp[BF] = shapely.distance(SITE.boundary, shapely.points(px_[BF], pz_[BF])); LO = np.where(_dp > 7, minimum_filter(np.where(BF, FL, 999), 9), minimum_filter(np.where(BF, FL, 999), 5)); LO = np.where(LO > 900, FL, LO) - .6 - 1.2 * np.clip((_dp - 4) / 8, 0, 1)      # 안쪽일수록 더 깊이(땅 메시가 거칠어 오목한 비탈에서 비치지 않게)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
ground_at = lambda x, z: lowat(x, z) if BM[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))] else float(outer(x, z)[0])
NM, VAR, IDN, FN = '불암산 힐링타운', 'BURAMSAN_GROUND', 'BURAM', 'buramsan_ground_data'; tag = '// [불암산]'; import roads as RO
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=rings[0], rings=rings[1:])
    t = f'// {NM} 땅 높이 (tools/make_buramsan/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. edge/rings: 부지 둘레\nexport const {VAR} = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + FN + '.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if VAR not in h:
        a = 'import { SAMSUNG_GROUND as SR }'; assert h.count(a) == 1; h = h.replace(a, f'import {{ {VAR} as {IDN} }} from "./{FN}.js?v={VER}"; // {NM}(부지 안쪽만)\n' + a); a = 'const INNER_DATA = ['; assert h.count(a) == 1; h = h.replace(a, a + f'["{NM}", {IDN}], ')
    h = re.sub(FN + r'\.js\?v=\w+', FN + '.js?v=' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    CEN = json.load(open(os.path.join(HERE, f'centers_{SITEK}.json'))); ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
    def pl(i, name, g, c, ty, ex='', fl=1): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(-ground_at(round(c[0], 1), round(c[1], 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
    lab = lambda i, name, c, ty='공원': f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])} }}, {tag} 이름표만'
    cen = lambda n: next((d['g'].centroid.x, d['g'].centroid.y) for d in PD if d['n'] == n); nl_ = 'noLabel: true, '; pk = lambda i, n, g: f'  {{ id: {i}, name: "{n}", noPaint: true, noBike: true, pts: {ring_(g)} }}, {tag}'
    B_ = lambda q, f=F: D(*f(q)[0])
    add_ = [pl(7600, '불암산 힐링타운', 'place_불암산힐링타운', CEN['park'], '공원', nl_), pl(7601, '불암산아트포레 갤러리', 'place_불암산아트포레갤러리', CEN['gal'], '공원'), pl(7602, '불암산 나비정원', 'place_불암산나비정원', CEN['bf'], '공원', '', 2), pl(7603, '카페포레스트', 'place_불암산카페포레스트', CEN['cafe'], '공원'), pl(7604, '불암산 산림치유센터', 'place_불암산산림치유센터', CEN['heal'], '공원'),
            pl(7605, '불암산 유아숲체험장', 'place_불암산유아숲체험장', CEN['kids'], '공원'), pl(7606, '불암산 피크닉장', 'place_불암산피크닉장', CEN['pic'], '공원'), lab(7607, '불암산 철쭉동산', B_((380, 800), B)), lab(7608, '불암산 힐링타운 주차장', cen('주차장')), pl(7609, '동북선 공사장 가림막', 'place_동북선공사장가림막', CEN['gong'], '기타', nl_)]
    PK = [pk(7620, '불암산 힐링타운', BLOCKS[0])]; PID = {7620}; IDS = set(range(7600, 7610))
    # 공원 이벤트(친구 만나기) 자리: 시설마다 하나. 번호, 이름, 장소, 반지름(raw)
    TRG = [('park_buramsan_gallery', '불암산아트포레 갤러리', 7601, 24), ('park_buramsan_butterfly', '불암산 나비정원', 7602, 36), ('park_buramsan_cafe', '카페포레스트', 7603, 28), ('park_buramsan_healing', '불암산 산림치유센터', 7604, 40), ('park_buramsan_kids', '불암산 유아숲체험장', 7605, 36), ('park_buramsan_picnic', '불암산 피크닉장', 7606, 36), ('park_buramsan_azalea', '불암산 철쭉동산', 7607, 45), ('park_buramsan_parking', '불암산 힐링타운 주차장', 7608, 30)]
    tp = ROOT + 'data/world3d_triggers.json'; t = open(tp, encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; t = re.sub(r',?\s*\{[^{}]*"park_buramsan_\w+"[^{}]*\}', '', t); m = list(re.finditer(r'\{ "kind": "park"[^{}]*\}', t))[-1]; t = t[:m.end()] + ''.join(f',{n2}    {{ "kind": "park", "id": "{a}", "name": "{b_}", "place3dId": {c}, "radiusRaw": {r} }}' for a, b_, c, r in TRG) + t[m.end():]; json.loads(t); open(tp, 'w', encoding='utf8', newline='').write(t)
    # 도로: 한글비석로를 기준 지도 자리로 옮기고 한글비석로12길을 새로 놓는다
    rd = lambda a, b, w, sw, ln, c, cv=None: f'  {{ a: {pr(a)}, b: {pr(b)}, width: {w}, ' + (f'curve: {pr(cv)}, ' if cv else '') + f'sidewalk: {sw}, lanes: {ln} }}, {tag} {c}'; GO = {frozenset(tuple(map(float, q)) for q in e) for e in RO.GONE}
    def rf(l): q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l); return None if tag in l or q and frozenset(((float(q[1]), float(q[2])), (float(q[3]), float(q[4])))) in GO else l
    edit('ROAD_SEGMENTS', rf, [rd(a, b, RO.MW, RO.MS, 6, '한글비석로', c) for a, c, b in RO.MAIN] + [rd(a, b, RO.NW, RO.NS, 2, '한글비석로12길', c) for a, c, b in RO.NEW])
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q or int(q[1]) not in IDS: return l
        if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', pf, add_); edit('PARKS', lambda l: None if (q := re.match(r'\s*\{ id: (\d+),', l)) and int(q[1]) in PID else l, PK)
    zn = '불암산 힐링타운'; edit('FILL_ZONES', lambda l: None if f'name: "{zn}"' in l else l, [f'  {{ name: "{zn}", style: "empty", pts: {ring_(g)} }}, {tag}' for g in BLOCKS])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = SITE.buffer(1); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

# 무학봉·대현산: 땅 높이 자료(mh_·dh_park_ground_data.js)와 장소·공원·나무를 게임에 넣는다. 다시 돌려도 된다
# 쓰는 법: SITEK=mh(또는 dh, gh) python3 apply_map.py [버전]   (build.py·pack_all.sh 다음)
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270305a'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45
BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6)); _rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_); BM &= ~(_rim & (OT - .45 < FL - .1))      # 가장자리 한 뼘은 길 높이 그대로
_dp = np.zeros(px_.shape); _dp[BF] = shapely.distance(SITE.boundary, shapely.points(px_[BF], pz_[BF])); LO = np.where(_dp > 7, minimum_filter(np.where(BF, FL, 999), 9), minimum_filter(np.where(BF, FL, 999), 5)); LO = np.where(LO > 900, FL, LO) - .6 - 1.2 * np.clip((_dp - 4) / 8, 0, 1)      # 안쪽일수록 더 깊이(땅 메시가 거칠어 오목한 비탈에서 비치지 않게)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
ground_at = lambda x, z: lowat(x, z) if BM[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))] else float(outer(x, z)[0])
NM, VAR, IDN, FN = dict(mh=('무학봉공원', 'MUHAKBONG_GROUND', 'MB', 'muhakbong_ground_data'), dh=('대현산공원', 'DAEHYEONSAN_GROUND', 'DS', 'daehyeonsan_ground_data'), gh=('응봉근린공원', 'GEUMHOSAN_GROUND', 'GK9', 'geumhosan_ground_data'))[SITEK]; tag = dict(mh='// [무학봉]', dh='// [대현산]', gh='// [금호산]')[SITEK]
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=rings[0], rings=rings[1:])
    t = f'// {NM} 땅 높이 (tools/make_sanpark/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. edge/rings: 부지 둘레\nexport const {VAR} = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + FN + '.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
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
    cen = lambda n: next((d['g'].centroid.x, d['g'].centroid.y) for d in PD if d['n'] == n); nl_ = 'noLabel: true, '; pk = lambda i, n, g: f'  {{ id: {i}, name: "{n}", noPaint: true, pts: {ring_(g)} }}, {tag}'
    if SITEK == 'mh':
        main, yard, oul = sorted(BLOCKS, key=lambda g: g.centroid.y); main = max(BLOCKS, key=lambda g: g.area); oul = max(BLOCKS, key=lambda g: g.centroid.y); yard = next(g for g in BLOCKS if g is not main and g is not oul); cut = Polygon([(-50, -1600), (30, -1600), (30, -1300), (-50, -1300)])
        add_ = [pl(3780, '무학봉 공원 땅', 'place_무학봉공원', (OX, OZ), '공원', nl_), lab(3781, '무학봉', cen('정상')), lab(3782, '무학봉근린공원', cen('근린공원 마당')), lab(3783, '난계로소공원', cen('난계로소공원')), lab(3784, '어울림소공원', cen('어울림 마당'))]
        PK = [pk(2970, '무학봉근린공원', max(geoms(main.difference(cut)), key=lambda q: q.area)), pk(2971, '난계로소공원', max(geoms(main.intersection(cut)), key=lambda q: q.area)), pk(2972, '무학봉근린공원 흙마당', yard), pk(2945, '어울림소공원', oul)]; PID = {2945, 2970, 2971, 2972}; IDS = set(range(3780, 3785))
    elif SITEK == 'gh':
        add_ = [pl(7310, '응봉근린공원 땅', 'place_응봉근린공원', (OX, OZ), '공원', nl_), pl(7311, '금호터널 입구 막음', 'place_금호터널입구막음', (OX, OZ), '공원', nl_), lab(7312, '응봉근린공원', (-1030, 330)), lab(7313, '금호산', cen('금호산 정상')), lab(7314, '응봉근린공원 배드민턴장', cen('배드민턴장 마당'), '체육관')]
        main = max(BLOCKS, key=lambda g: g.area); PK = [pk(7310 + i, '응봉근린공원', g) for i, g in enumerate(sorted(BLOCKS, key=lambda g: -g.area))]; PID = {7310, 7311, 7312}; IDS = set(range(7310, 7315))
    else:
        add_ = [pl(3785, '대현산 땅', 'place_대현산', (OX, OZ), '공원', nl_), lab(3786, '큰매봉', cen('큰매봉 정상')), lab(3787, '대현산', cen('서쪽 빈터')), pl(3788, '대현산체육관', 'place_대현산체육관', CEN['gym'], '체육관', '', 2), pl(3789, '대현산 공영주차장', 'place_대현산공영주차장', CEN['park'], '주차장', '', 3), pl(3790, '대현산 숲속책쉼터', 'place_대현산숲속책쉼터', CEN['book'], '도서관')]
        PK = [pk(973, '대현산', BLOCKS[0])]; PID = {973}; IDS = set(range(3785, 3791))
        DUP = [((677, 305), (649.4, 291.5)), ((649.4, 291.5), (609.9, 294.3)), ((609.9, 294.3), (544.5, 286.5))]; KS = {frozenset(q) for q in DUP}      # 독서당로63길 동쪽과 겹쳐 놓인 옛 길
        def rf(l): q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l); return None if q and frozenset(((float(q[1]), float(q[2])), (float(q[3]), float(q[4])))) in KS else l
        edit('ROAD_SEGMENTS', rf, [])
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q or int(q[1]) not in IDS: return l
        if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', pf, add_); edit('PARKS', lambda l: None if (q := re.match(r'\s*\{ id: (\d+),', l)) and int(q[1]) in PID else l, PK)
    zn = dict(mh='무학봉 공원', dh='대현산 공원', gh='응봉근린공원(금호산)')[SITEK]; edit('FILL_ZONES', lambda l: None if f'name: "{zn}"' in l else l, [f'  {{ name: "{zn}", style: "empty", pts: {ring_(g)} }}, {tag}' for g in BLOCKS])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = SITE.buffer(1); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

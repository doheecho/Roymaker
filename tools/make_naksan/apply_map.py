# 낙산구간: 땅 높이 자료(naksan_ground_data.js)와 장소·공원·성곽(FENCES)·나무를 게임에 넣는다. 다시 돌려도 된다
# 쓰는 법: python3 apply_map.py [버전]   (build.py·압축 다음. run.sh가 한꺼번에 한다)
import gzip, base64, sys
from layout import *
from layout import _ed
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270324a'
def cm(A, q=2): D_ = np.round(A * 100 / q).astype(np.int32) * q; D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = 1.; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_); NT = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); NT[m] = nat(px_[m], pz_[m])
FL = np.zeros(px_.shape); FL[m] = rim_(px_[m], pz_[m]); FL[BF] = TF(px_[BF], pz_[BF]); _dp = np.zeros(px_.shape); _dp[BF] = shapely.distance(_ed, shapely.points(px_[BF], pz_[BF]))
BM = BF & ((_dp > 3.2) | (NT > FL - .6)); BM &= ~(BF & (_dp < 1.1) & (NT < FL - .1))      # 가장자리 한 뼘은 원래 땅 높이 그대로
_w = np.where(BF, FL, 999); LO = np.where(_dp > 7, minimum_filter(_w, 7), minimum_filter(_w, 5)); LO = np.where(LO > 900, FL, LO) - .6 - 1.2 * np.clip((_dp - 4) / 8, 0, 1)      # 안쪽일수록 더 깊이(땅 메시가 거칠어 오목한 비탈에서 비치지 않게)
ij = lambda x, z: (int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_)))
def lowat(x, z):                                        # 게임과 같은 방식(네 점 사이)으로 읽은 낮춘 땅
    u, v = ((x - OX) / S - T0) / Q_, ((z - OZ) / S - S0) / Q_; c, r = int(u), int(v); p, q = u - c, v - r; G = np.round(LO * 50) / 50; return float((G[r, c] * (1 - p) + G[r, c + 1] * p) * (1 - q) + (G[r + 1, c] * (1 - p) + G[r + 1, c + 1] * p) * q)
ground_at = lambda x, z: lowat(x, z) if BM[ij(x, z)] else float(nat(x, z)[0])
NM, VAR, IDN, FN, tag = '낙산공원', 'NAKSAN_GROUND', 'NK', 'naksan_ground_data', '// [낙산]'
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(r.coords)[:-1]] for g in geoms(SITE) for r in (g.exterior, *g.interiors)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(np.where(m, LO, 0)), J=cm(np.where(m, FL - .45, 0)), edge=rings[0], rings=rings[1:])
    t = f'// 한양도성 낙산구간(흥인지문공원~낙산공원~창경궁로) 땅 높이 (tools/make_naksan/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. edge/rings: 부지 둘레\nexport const {VAR} = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + FN + '.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB', C2, R2)
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if VAR not in h:
        a = 'import { SAMSUNG_GROUND as SR }'; assert h.count(a) == 1; h = h.replace(a, f'import {{ {VAR} as {IDN} }} from "./{FN}.js?v={VER}"; // 한양도성 낙산구간 공원(부지 안쪽만)\n' + a); a = 'const INNER_DATA = ['; assert h.count(a) == 1; h = h.replace(a, a + f'["{NM}", {IDN}], ')
    h = re.sub(FN + r'\.js\?v=\w+', FN + '.js?v=' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    CEN = json.load(open(os.path.join(HERE, 'centers.json'))); ring_ = lambda g, t=1.: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'; V = VER
    def pl(i, name, g, c, ty, ex='', fl=1): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(-ground_at(round(c[0], 1), round(c[1], 1)), 2):g}, {ex}model: "models/{g}.glb", ver: "{V}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
    lab = lambda i, name, c, ty='공원': f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])} }}, {tag} 이름표만'
    cen = lambda n: next((d['g'].centroid.x, d['g'].centroid.y) for d in PD if d['n'] == n); nl_ = 'noLabel: true, noBox: true, '; gp = {n: p for n, p in GATES}
    add_ = [pl(6200 + i, n, f'place_{n.replace(" ", "")}', CEN[k], '공원', nl_) for i, (k, n) in enumerate((('hi', '흥인지문공원 땅'), ('ih', '낙산성곽길 땅'), ('ns', '낙산공원 땅'), ('nb', '낙산성곽 북쪽 땅')))] + [pl(6204, '한양도성박물관', 'place_한양도성박물관', CEN['mus'], '기타', '', 4),
            lab(6205, '흥인지문공원', (-2089.3, -3050.5)), lab(6206, '낙산정', cen('낙산정')), lab(6207, '낙산공원', cen('중앙광장')), lab(6208, '낙산전시관', HALL.centroid.coords[0], '기타'), lab(6209, '낙산 정상', cen('낙산 정상')), lab(6210, '놀이광장', cen('놀이광장')), lab(6211, '제1전망광장', cen('제1전망광장')), lab(6212, '제2전망광장', cen('제2전망광장')), lab(6213, '제3전망광장', cen('제3전망광장')),
            lab(6214, '한양도성 순성길(이화마을)', (-2174.8, -4042.6)), lab(6215, '한양도성 순성길(장수마을)', (-2176.8, -4640.9)), lab(6216, '한양도성 순성길(369마을)', (-2515.2, -5638)), lab(6217, '한양도성 순성길(한성대입구역)', (-2744.1, -5716.1))]
    # 공원 구역: 이름으로 공원이라고 알아보게 한다. 바닥은 GLB가 그리므로 noPaint
    bz_ = lambda a, e: box(-4000, a, -1000, e); big = lambda g: max(geoms(g), key=lambda q: q.area); ins, out_ = SITE.intersection(INP), SITE.difference(INP)
    PKS = [(6230, '흥인지문공원', ins.intersection(bz_(-3300, -2800))), (6231, '한양도성 순성길', SITE.intersection(bz_(-3980, -3300))), (6232, '흥인지문공원', out_.intersection(bz_(-3300, -2800))), (6233, '낙산공원', ins.intersection(bz_(-4962, -3980))), (6234, '낙산공원', out_.intersection(bz_(-4962, -3980))), (6235, '한양도성 순성길', SITE.intersection(bz_(-5900, -4962)))]
    PK = [f'  {{ id: {i}, name: "{n}", noPaint: true, noBike: true, pts: {ring_(big(g))} }}, {tag}' for i, n, g in PKS]; PID = {i for i, *_ in PKS}; IDS = set(range(6200, 6218))
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q or int(q[1]) not in IDS: return l
        if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', pf, add_)
    def kf(l):
        q = re.match(r'\s*\{ id: (\d+),(?: name: "([^"]*)")?', l)
        if not q or int(q[1]) not in PID: return l
        if q[2] not in {n for _, n, _ in PKS}: raise SystemExit('공원 번호 겹침: ' + l[:120])
    edit('PARKS', kf, PK)
    # 성곽: 이 구간(x −2900~−1950, z −5800~−2900)에 있던 토막을 새 줄로 바꾼다. 북 → 남, 왼쪽(innerSide 1)이 성 안
    def ff(l):
        q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\]', l); return None if q and '"hanyang_wall"' in l and -2900 < float(q[1]) < -1950 and -5800 < float(q[2]) < -2900 else l
    edit('FENCES', ff, [f'  {{ a: {pr(a)}, b: {pr(b)}, type: "hanyang_wall", innerSide: 1{", gate: true" if g else ""} }}, {tag}' for a, b, g in SEGS])
    edit('FILL_ZONES', lambda l: None if f'name: "{NM}"' in l else l, [f'  {{ name: "{NM}", style: "empty", pts: {ring_(g)} }}, {tag}' for g in BLOCKS])
    m9 = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m9.group(1)); no = SITE.buffer(1); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m9.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m9.group(1)) + s[m9.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

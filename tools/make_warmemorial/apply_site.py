# apply_map.py가 불러 쓴다: 땅 자료(warmemorial_ground_data.js)·모델·이름표·자동 채움 구역·버전
import gzip
from ground import *
from scipy.ndimage import minimum_filter
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
SU_ = unary_union(SITE); bx = SU_.bounds; Q_ = 1.4; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SU_, px_, pz_)
def floors(x, z):                                        # 걷는 높이: 계단과 회랑 바닥까지
    h = ghv(x, z); P = shapely.points(x, z)
    for s in STAIR + AST:
        m = shapely.contains(Polygon(s[:4]).buffer(.4), P)
        if m.any(): a, d = np.array(s[0]), np.array(s[3]) - np.array(s[0]); t = np.clip(((x[m] - a[0]) * d[0] + (z[m] - a[1]) * d[1]) / (d @ d), 0, 1); h[m] = s[4] + (s[5] - s[4]) * t + LIFT
    m = shapely.contains(unary_union([UB(s * 67.6 - 5.3, -62, s * 67.6 + 5.3, 50) for s in (-1, 1)]), P); h[m] = PL + LIFT + .5 * S; return h
FL = np.zeros(px_.shape); m = shapely.contains_xy(SU_.buffer(8), px_, pz_); FL[m] = floors(px_[m], pz_[m]); GR0 = np.zeros(px_.shape); GR0[m] = ghv(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; BM = shapely.contains_xy(SU_.buffer(-3.2), px_, pz_) | (BF & (OT > GR0 - .6))
LO = minimum_filter(np.where(BF, GR0, 99), 7) - .7; LO = np.where(LO > 50, GR0 - .7, LO)
DP_ = shapely.contains_xy(SU_.buffer(-16), px_, pz_); LD = minimum_filter(np.where(BF, GR0, 99), 45) - 2.5; LO = np.where(DP_, np.minimum(LO, LD), LO)      # 게임 땅 메시는 성겨서 연못과 광장 사이를 비스듬히 잇는다: 안쪽은 넉넉히 내린다
def lowat(x, z): return float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))]) if SU_.contains(Point(x, z)) else float(outer(x, z)[0])
rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SU_)]
o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=rings[0], rings=rings[1:])
t_ = '// 전쟁기념관·삼각지 땅 높이 (tools/make_warmemorial/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\nexport const WARMEMORIAL_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'warmemorial_ground_data.js', 'w', encoding='utf8').write(t_); print('땅 자료 KB', len(t_) // 1024)
h_ = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in h_ else '\n'
if 'WARMEMORIAL_GROUND' not in h_: h_ = h_.replace('import { MUHAK_GROUND as MH }', f'import {{ WARMEMORIAL_GROUND }} from "./warmemorial_ground_data.js?v={VER}"; // 전쟁기념관·삼각지(길로 나뉜 블록들){n2}import {{ MUHAK_GROUND as MH }}', 1).replace('const INNER_DATA = [', 'const INNER_DATA = [["전쟁기념관", WARMEMORIAL_GROUND], ', 1)
h_ = re.sub(r'warmemorial_ground_data\.js\?v=\w+', f'warmemorial_ground_data.js?v={VER}', h_); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h_)
for fn, pat in (('index.html', r'(neighborhood3d\.js\?v=)\w+'), ('neighborhood3d.js', r'(map_data\.js\?v=)\w+'), ('neighborhood3d.js', r'(hanjin_ground\.js\?v=)\w+')): q = open(ROOT + fn, encoding='utf8', newline='').read(); q, k = re.subn(pat, r'\g<1>' + VER, q); print(fn, k); open(ROOT + fn, 'w', encoding='utf8', newline='').write(q)
GV = 'a1'; yy = round(0 - lowat(OX, OZ), 2)
MODELS = [('land', '전쟁기념관', '바닥'), ('street', '전쟁기념관_나무와길', '나무와 길가'), ('museum', '전쟁기념관_본관', '본관'), ('gallery', '전쟁기념관_회랑', '회랑'), ('monument', '전쟁기념관_광장', '광장과 기념물'), ('exhibits', '전쟁기념관_야외전시장', '야외전시장'), ('west', '전쟁기념관_서쪽', '서쪽 건물'), ('strip', '전쟁기념관_한강대로', '한강대로 상가'), ('tri', '전쟁기념관_삼각지동쪽', '삼각지 동쪽 동네'), ('mong', '전쟁기념관_용산초', '용산초 둘레'), ('towers', '전쟁기념관_아파트', '아파트'), ('signs', '전쟁기념관_간판', '간판')]
add += [f'  {{ id: {ID0 + i}, name: "전쟁기념관 일대 {n}", floors: 1, type: "기타", x: {OX:g}, z: {OZ:g}, y: {yy:g}, model: "models/place_{f}.glb", ver: "{GV}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked", noBox: true, noLabel: true }}, {TAG}' for i, (k, f, n) in enumerate(MODELS)]
hn = lambda n: next(h['g'] for h in HS if h['n'] == n or h['k'] == n); cc = lambda g: (g.representative_point().x, g.representative_point().y)
LB = [('전쟁기념관', '박물관', UR(0, -80)), ('6·25전쟁 조형물', '기타', UR(0, 102)), ('형제의 상', '기타', UR(-93, 101)), ('전쟁기념관 평화의광장', '기타', UR(0, 0)), ('전쟁기념관 야외전시장', '기타', UR(112, 20)), ('전쟁기념관 어린이박물관', '박물관', UR(121, -136)), ('로얄파크컨벤션', '기타', D(2285, 830)), ('용산파크자이', '아파트', D(1400, 960)), ('용산월드마크센트럴', '아파트', D(1430, 680)), ('베르디움프렌즈', '아파트', D(949, 1272)), ('삼각맨션', '아파트', D(1620, 2180)), ('국방레스텔', '숙박', cc(hn('국방레스텔'))), ('서울지방보훈청', '사무실', cc(hn('bohun'))), ('삼각지파출소', '기타', cc(hn('police'))), ('우리은행 삼각지지점', '은행', cc(hn('우리은행'))), ('드림디포 용산점', '상가', cc(hn('드림디포'))), ('몽탄', '음식점', cc(hn('몽탄'))), ('남산돈까스', '음식점', cc(hn('남산돈까스'))), ('서울용산초등학교', '학교', D(1258, 1373)), ('삼각지성당', '교회', cc(hn('삼각지성당'))), ('삼각지교회', '교회', cc(hn('삼각지교회'))), ('삼각지어린이공원', '공원', D(2260, 1860))]
add += [f'  {{ id: {ID0 + 30 + j}, name: "{n}", floors: 1, type: "{t}", x: {r1(p[0])}, z: {r1(p[1])}, noBox: true }}, {TAG}' for j, (n, t, p) in enumerate(LB)]
RB2 = unary_union([r.line.buffer(r.w / 2 + r.sw + 4) for r in ROADS]); rail = LineString([(-7320, 2900), (-7342, 3060), (-7366, 3250), (-7400, 3390), (-7455, 3510), (-7525, 3625), (-7600, 3712), (-7690, 3800)]).buffer(40)
FILL = [('용리단길', 'town', 3, 5, [(1180, 2700), (1700, 2700), (2270, 2735), (2250, 3120), (900, 3120), (560, 2990), (830, 2690), (1010, 2480), (1120, 2690)]), ('한강로 서쪽', 'town', 4, 7, [(700, 1770), (840, 1830), (1060, 1960), (1230, 2070), (1010, 2290), (850, 2490), (560, 2680), (150, 2780), (160, 2200), (420, 1800)])]
edit('FILL_ZONES', lambda l: None if TAG in l else l, [f'  {{ name: "전쟁기념관 {i + 1}", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(1).exterior.coords)[:-1]) + f'] }}, {TAG}' for i, g in enumerate(geoms(SU_, 60))] + [f'  {{ name: "{n}", style: "{st}", shops: true, floors: [{a}, {b}], pts: [' + ', '.join(pr(q) for q in list(Polygon(g.exterior).simplify(1).exterior.coords)[:-1]) + f'] }}, {TAG}' for n, st, a, b, Q in FILL for g in geoms(G_(*Q).difference(unary_union([RB2, rail, SU_.buffer(4)])), 900)])

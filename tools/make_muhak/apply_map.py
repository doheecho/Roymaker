# 무학중·무학여고 블록의 땅 높이 자료(muhak_ground_data.js)와 도로·장소를 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
import gzip, base64
from ground import *
from scipy.ndimage import minimum_filter
ID0 = 3230                                               # 장소 번호 3230~3231
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m])
OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6))
LO = minimum_filter(np.where(BF, FL, 99), 13) - .6; LO = np.where(LO > 50, FL - .6, LO)
C_ = 2; zone = unary_union([r.line.buffer(r.w / 2 + r.sw + r.fall + 6) for r in ROADS] + [SITE.buffer(8)]); b = zone.bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3
ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
OLD = ['[701.9, -481.6], b: [746.2', '[746.2, -507.7], b: [796.2', '[796.2, -534.5], b: [855', '[855, -566.1], b: [867.9', '[867.9, -572], b: [867.9', '[867.9, -572], b: [919', '[919, -590.2], b: [978.7', '[978.7, -605.4], b: [1054.8', '[1054.8, -624.8], b: [1265.9', '[1265.9, -675.7], b: [1349.6',      # 행당로
       '[1350.8, -677.2], b: [1349.6', '[1358.2, -558], b: [1350.8', '[1364.8, -450.6], b: [1358.2', '[1364.8, -450.6], b: [1387', '[1387, -233.1], b: [1407', '[1265.9, -675.7], b: [1358.2',      # 고산자로·17길
       '[1294.2, -333.1], b: [975.6', '[975.6, -485], b: [885.5', '[885.5, -507.5], b: [795.3', '[795.3, -500.4], b: [746.2', '[885.5, -507.5], b: [855', '[975.6, -485], b: [993.7', '[993.7, -551.2], b: [978.7', '[1294.2, -333.1], b: [1343.2', '[1343.2, -226.7], b: [1387',      # 8길·골목
       '[1199.7, -271.1], b: [1294.2', '[1131.7, -265.5], b: [1199.7', '[892.4, -411.7], b: [868.7', '[868.7, -434.6], b: [859.7', '[859.7, -449.2], b: [851.2', '[851.2, -472.8], b: [843.2', '[843.2, -494.8], b: [831.7', '[831.7, -509.3], b: [796.2']      # 신성교회 옆길·6길 들머리
MOVE = {'350': -478., '351': -559.}                      # 육교 계단 발치와 겹치는 정류장은 길을 따라 옮긴다(z)
NOSIG = ('무학', '행당로8길', '행당로 안쪽', '행당역 이음길', '행당로6길', '신성', '독서당로')
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    s = '// 무학중·무학여고 블록 땅 높이 (tools/make_muhak/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길(raw 2) O=길 높이, W=비중. edge/rings: 길로 나뉜 블록들의 둘레\nexport const MUHAK_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'muhak_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [무학]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    rd = []
    for a, b_, k, w, sw, ln in HD:
        f = ''.join(f', crosswalk{e}: false, signal{e}: false' for e, p in (('A', a), ('B', b_)) if p == J['AL']); rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w:g}, sidewalk: {sw:g}, lanes: {ln}{f} }}, {tag} 행당로')
    for r in ROADS:
        n = len(r.segs); small = r.name.startswith(NOSIG)
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''
            for e in 'AB':
                inner = i > 0 if e == 'A' else i < n - 1; p = a if e == 'A' else b_
                if inner and not isinstance(r, Given): f += f', crosswalk{e}: false, signal{e}: false'
                elif r.w < 8 and not inner: f += f', crosswalk{e}: false, signal{e}: false'
                elif small: f += f', signal{e}: false'
                elif r.name.startswith('고산자로') and np.hypot(p[0] - J['G17'][0], p[1] - J['G17'][1]) < 1: f += f', crosswalk{e}: false, signal{e}: false'      # 육교로 건너는 곳
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, {"" if k is None else f"curve: {pr(k)}, "}sidewalk: {r.sw:g}, {r.ex}lanes: {r.lanes}{f} }}, {tag} {r.name}')
    hit = [0] * len(OLD)
    def old(l):
        if tag in l: return None
        for j, q in enumerate(OLD):
            if 'a: ' + q in l: hit[j] += 1; return None
        return l
    edit('ROAD_SEGMENTS', old, rd); print('지운 예전 길', sum(hit), '/', len(OLD))
    pl = lambda i, name, g, ty, ex='': f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {OX:g}, z: {OZ:g}, y: {round(-lowat(OX, OZ), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: 1.56, terrain: "baked" }}, {tag}'
    add = [pl(ID0, '무학중학교·무학여자고등학교', 'place_무학중무학여고', '학교', 'noLabel: true, '), pl(ID0 + 1, '무학중·무학여고 앞 간판', 'place_무학간판', '기타', 'noLabel: true, ')]
    GS_ = [r for r in ROADS if r.name.startswith('고산자로')]; line = LineString(np.vstack([np.array(r.line.coords)[(0 if i == 0 else 1):] for i, r in enumerate(GS_)]))
    def place(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if tag in l: return None
        if q and int(q[1]) in (ID0, ID0 + 1): raise SystemExit('번호 겹침: ' + l[:120])
        if q and int(q[1]) in (350, 351, 355, 356, 357, 358, 1604, 1733, 1741, 1742, 1743, 1744):      # 고산자로 정류장: 새 보도의 차도 쪽 끝으로
            x, z = [float(v) for v in re.search(r' x: ([-\d.]+), z: ([-\d.]+)', l).groups()]; d = line.project(Point(x, z if q[1] not in MOVE else MOVE[q[1]])); p, a, b_ = [np.array(line.interpolate(v).coords[0]) for v in (d, max(0, d - 2), min(line.length, d + 2))]; u = (b_ - a) / np.hypot(*(b_ - a)); n = np.array((-u[1], u[0])); sd = 1 if (np.array((x, z)) - p) @ n > 0 else -1; c = p + n * sd * 17.5; print('정류장', q[1], (x, z), '→', c.round(1))
            return re.sub(r' x: [-\d.]+, z: [-\d.]+', f' x: {r1(c[0])}, z: {r1(c[1])}', l, count=1)
        return l
    edit('PLACES', place, add)
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "무학중·무학여고", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(.6).exterior.coords)[:-1]) + f'] }}, {tag}' for g in geoms(SITE, 60)])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T if not no.contains(Point(t[:2]))]; print('나무', len(T), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)

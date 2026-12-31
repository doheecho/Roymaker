# 동대문 현대아울렛·평화시장 일대의 땅 높이 자료(dongdaemun_ground_data.js)와 도로·장소를 게임에 넣는다. 다시 돌리면 예전 줄([동대문])을 지우고 새로 넣는다
import gzip
from ground import *
from scipy.ndimage import minimum_filter
ID0 = 3640; TAG = "// [동대문]"                          # 장소 번호 3640~3649
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = 1.0; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m])
OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6))
LO = minimum_filter(np.where(BF, FL, 99), 11) - .6; LO = np.where(LO > 50, FL - .6, LO)
def lowat(x, z): assert SITE.contains(Point(x, z)), (x, z); return float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
OLD = ['[-2127.8, -2250.5], b: [-2075.3', '[-2007.5, -2551.7], b: [-2004.2', '[-3026.5, -2131.9], b: [-2878.6', '[-2878.6, -2128.1], b: [-2516.4', '[-2516.4, -2043.4], b: [-2267.5', '[-2026.3, -2421.5], b: [-2083.3',
       '[-2547.6, -2575.4], b: [-2413.1', '[-2413.1, -2602.7], b: [-2211.9']      # 뒤의 둘: 버스 노선 도로를 한꺼번에 넣을 때 생긴, 청계천 물 위로 겹쳐 지나가던 길
DROP = (524, 525, 546, 3023, 3024)                       # 예전 두타몰·동현아·평화시장·apm·굿모닝시티
STOPS = (1311, 1312, 1449, 1451, 1452)
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=rings[0], rings=rings[1:])
    s = '// 동대문 현대아울렛·평화시장 일대 땅 높이 (tools/make_dongdaemun/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. edge/rings: 길로 나뉜 블록들의 둘레\nexport const DONGDAEMUN_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'dongdaemun_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    OWN = [r for r in ROADS if not getattr(r, 'keep', False)]; rd = []; mine = {tuple(r1(v) for p in g[:2] for v in p) for r in OWN for g in r.segs}
    for r in OWN:
        n = len(r.segs)
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''
            for e in 'AB':
                inner = i > 0 if e == 'A' else i < n - 1
                if inner or r.w < 8.2: f += f', crosswalk{e}: false, signal{e}: false'
                elif r.w < 16: f += f', signal{e}: false'
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, {"" if k is None else f"curve: {pr(k)}, "}sidewalk: {r.sw:g}, {r.ex}lanes: {r.lanes}{f} }}, {TAG} {r.name}')
    hit = [0] * len(OLD)
    def old(l):
        if TAG in l: return None
        q = re.search(r'a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)      # 맵 에디터가 주석을 지운 뒤에도 좌표로 찾는다
        if q and q.groups() in mine: return None
        for j, t in enumerate(OLD):
            if 'a: ' + t in l: hit[j] += 1; return None
        return l
    edit('ROAD_SEGMENTS', old, rd); print('지운 예전 길', sum(hit), '/', len(OLD))
    C_ = json.load(open(os.path.join(HERE, 'centers.json'))); F_ = json.load(open(os.path.join(HERE, 'fit_places.json')))
    pl = lambda i, name, g, ty, x, z, base, ex='': f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {x:g}, z: {z:g}, y: {round(base - lowat(x, z), 2):g}, {ex}model: "models/place_동대문_{g}.glb", rotationDeg: 0, scaleRatio: {S}, terrain: "baked" }}, {TAG}'
    N = 'noLabel: true, '; add = [pl(ID0, '평화시장', '평화동화상가', '상가', *C_['tong'], 0), pl(ID0 + 1, '동대문 패션타운 광장', '패션타운광장', '기타', *C_['plaza'], 0, N), pl(ID0 + 2, '국립중앙의료원', '국립중앙의료원', '병원', *C_['med'], 0), pl(ID0 + 3, '을지로43길 상가', '을지로43길상가', '상가', *C_['south'], 0, N), pl(ID0 + 4, '훈련원공원', '훈련원공원방산', '기타', *C_['west'], 0), pl(ID0 + 5, '동대문 간판', '간판', '기타', *C_['tong'], 0, N)] + [pl(ID0 + 6 + i, nm, g, '상가', F_[g][0], F_[g][2], F_[g][1]) for i, (nm, g) in enumerate((('현대시티아울렛', '현대시티아울렛'), ('두타몰', '두타몰밀리오레'), ('굿모닝시티', '굿모닝시티'), ('헬로apm', '헬로apm')))]
    big = [(r.line, r.w) for r in ROADS if r.w > 30] + [(KEEP[0][0], 16)] + [(KEEP[1][0], 26)]
    def place(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if TAG in l: return None
        if not q: return l
        i = int(q[1])
        if i in DROP: return None
        if ID0 <= i < ID0 + 10:
            if 'place_동대문_' in l: return None
            raise SystemExit('번호 겹침: ' + l[:120])
        if i in STOPS:                                   # 정류장: 새 보도의 차도 쪽 끝으로
            x, z = [float(v) for v in re.search(r' x: ([-\d.]+), z: ([-\d.]+)', l).groups()]; line, w = min(big, key=lambda t: t[0].distance(Point(x, z))); d = min(max(line.project(Point(x, z)), 16), line.length - 16); p, a, b_ = [np.array(line.interpolate(v).coords[0]) for v in (d, d - 2, d + 2)]; u = (b_ - a) / np.hypot(*(b_ - a)); n = np.array((-u[1], u[0])); sd = 1 if (np.array((x, z)) - p) @ n > 0 else -1; c = p + n * sd * (w / 2 + 2.4); print('정류장', i, (x, z), '→', c.round(1))
            return re.sub(r' x: [-\d.]+, z: [-\d.]+', f' x: {r1(c[0])}, z: {r1(c[1])}', l, count=1)
        return l
    edit('PLACES', place, add)
    zone = lambda l: None if TAG in l or 'name: "동대문 평화시장' in l else l
    edit('FILL_ZONES', zone, [f'  {{ name: "동대문 평화시장 {i + 1}", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(.8).exterior.coords)[:-1]) + f'] }}, {TAG}' for i, g in enumerate(geoms(SITE, 60))])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T if not no.contains(Point(t[:2]))]; print('나무', len(T), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)

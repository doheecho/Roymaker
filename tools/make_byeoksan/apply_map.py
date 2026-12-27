# 벽산아파트 땅 높이 자료(byeoksan_ground_data.js)와 도로·장소를 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, T1, S1 = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((T1 - T0) / Q_) + 1, int((S1 - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_); BM = shapely.contains_xy(SITE.buffer(-1.8), px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); FL[~m] = 0
OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6))      # 바깥이 더 높은 가장자리: 둘레선까지 땅을 내린다(땅이 안쪽 벽 앞으로 나오지 않게)
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
C_ = 2; zone = unary_union([ALLB.buffer(FALL), SITE]); b = zone.bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3
ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    s = '// 금호동 벽산아파트 땅 높이 (tools/make_byeoksan/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 단지 안 I=GLB 바로 밑, J=걷는 바닥. o: 단지 안 도로와 둘레(raw 2) O=길 높이, W=비중. edge/rings: 도로로 나뉜 블록들의 둘레\nexport const BYEOKSAN_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'byeoksan_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [벽산]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]; print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    OLD = json.load(open(os.path.join(HERE, 'drop_roads.json'))); key = lambda a, b: f'a: [{a[0]:g}, {a[1]:g}], b: [{b[0]:g}, {b[1]:g}]'; drop = {key(*q) for q in OLD}; narrow = ('a: [76.1, 198.4], b: [62.5, 81.2]', 'a: [76.1, 198.4], b: [146.8, 402.9]')
    def road(l):
        if tag in l or any(k in l for k in drop): return None
        return l.replace('sidewalk: 15', 'sidewalk: 10') if any(k in l for k in narrow) else l
    rd = [f'  {{ a: {pr(a)}, b: {pr(b_)}, width: 25, curve: {pr(k)}, sidewalk: 10, lanes: 6 }}, {tag} 난계로(독서당로51길 앞에서 나눔)' for a, b_, k in SPLIT]
    for r in ROADS:
        if r.new:
            for i, (a, b_, k) in enumerate(r.segs):
                mid = lambda e: (i > 0 if e == 'A' else i < len(r.segs) - 1); f = ''.join(f', crosswalk{e}: false, signal{e}: false' if mid(e) else f', signal{e}: false' for e in 'AB'); one = r.name in ('난계로 옆길',)
                rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, ' + (f'curve: {pr(k)}, ' if k is not None else '') + f'sidewalk: {r.sw:g}, lanes: {1 if one else 2}, swStyle: "{"twotone" if r.name in ("독서당로55길", "독서당로55길2", "독서당로55길3", "독서당로51길", "독서당로55길 남쪽", "난계로 옆길") else "red"}"{f} }}, {tag} {r.name}')
    edit('ROAD_SEGMENTS', road, rd)
    edit('TERRAIN_SHAPES', lambda l: None if (q := re.search(r'"논골 후문길 (\d+)"', l)) and int(q[1]) > 13 else l, [])
    # 건물: 기존 번호는 그대로 두고 자리·높이만 옮긴다. terrain "baked" = 모델 높이를 그대로 쓴다(y = 바닥 − 그 자리 땅)
    pad = lambda k: next(PADS[n][1] for n, g in PADG.items() if g.buffer(3).contains(foot(k).representative_point()))
    def pl(i, name, g, x, z, y, rot=0, sc=S, ex=''): return f'  {{ id: {i}, name: "{name}", floors: 1, type: "아파트", x: {r1(x)}, z: {r1(z)}, y: {round(y, 2):g}, {ex}model: "models/{g}.glb", rotationDeg: {rot:g}, scaleRatio: {sc:g}, terrain: "baked" }}, {tag}'
    ID = {'501': 75, '502': 76, '503': 77, '505': 78, '201': 770, '301': 771, '303': 772, '305': 773}
    add = [pl(ID[k], f'벽산아파트 {k}동', f'place_금호동벽산{k}', *PL[k], pad(k) + .02 - lowat(*PL[k])) for k in PL]
    add.append(pl(774, '금호벽산아파트', 'place_금호벽산단지', OX, OZ, -lowat(OX, OZ), ex='noLabel: true, '))
    MALL = json.load(open(os.path.join(HERE, 'mall.json'))); add.append(pl(775, '벽산하이피아프라자', 'place_벽산하이피아상가', *MALL['o'], MALL['y'] - lowat(*MALL['o']), MALL['rot'], S).replace('"아파트"', '"기타"'))
    for i, name, g, ty in ((776, '금호힐', 'place_금호힐', '아파트'), (777, '새마을금고', 'place_금호로새마을금고', '은행'), (778, '금호연풍교회', 'place_금호연풍교회', '교회'), (779, '트리니엘어학원', 'place_트리니엘', '학원')):
        c = json.load(open(os.path.join(HERE, 'shops_at.json')))[g]; add.append(pl(i, name, g, c[0], c[1], c[2] - lowat(c[0], c[1])).replace('"아파트"', f'"{ty}"'))
    BL = json.load(open(os.path.join(HERE, 'west.json')))    # 난계로 쪽 공공건물
    for i, name, g, x, z, y, rot, sc, ty in BL: add.append(pl(i, name, g, x, z, y - lowat(x, z), rot, sc).replace('"아파트"', f'"{ty}"'))
    ids = {re.search(r'id: (\d+)', l)[1] for l in add}
    edit('PLACES', lambda l: None if tag in l or (re.match(r'\s*\{ id: (\d+),', l) and re.match(r'\s*\{ id: (\d+),', l)[1] in ids) else l, add)
    BUS = json.load(open(os.path.join(HERE, 'bus.json')))                              # 정류장: 번호 → (px, 도로 이름) — 도로 옆 보도 바깥쪽으로 붙인다
    def bus(l):
        m = re.match(r'\s*\{ id: (\d+),', l)
        if not m or m[1] not in BUS: return l
        qx, qz = BUS[m[1]]; P = Point(qx, qz); r = min(ROADS, key=lambda r: r.line.distance(P)); d = r.line.project(P); c, c2 = r.line.interpolate(d), r.line.interpolate(d + 1); c0 = r.line.interpolate(max(0, d - 1)); t = np.array((c2.x - c0.x, c2.y - c0.y)); t /= np.hypot(*t); n = np.array((-t[1], t[0])); n = n if (qx - c.x) * n[0] + (qz - c.y) * n[1] > 0 else -n; q = np.array((c.x, c.y)) + n * (r.w / 2 + r.sw - 1.0)
        # 의자가 길을 보게: 기존 정류장(난계로 256: 길 동쪽, 112.5°)과 같은 규칙 → 바깥 방향 n의 각
        rot = degrees(atan2(-n[1], n[0])) + BUSROT; l = re.sub(r'x: [-\d.]+, z: [-\d.]+', f'x: {r1(q[0])}, z: {r1(q[1])}', l, 1); return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {round((rot + 180) % 360 - 180, 1):g}', l, 1)
    BUSROT = -90
    edit('PLACES', bus, [])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); hard = unary_union([SITE] + [r.buf(1) for r in ROADS]); T2 = [t for t in T if not hard.contains(Point(t[:2]))]; s = s[:m.start(1)] + json.dumps(T2) + s[m.end(1):]; print('나무', len(T), len(T2))
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)

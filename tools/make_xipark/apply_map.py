# 신금호파크자이 땅 높이 자료(xipark_ground_data.js)와 도로·장소를 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
import gzip, base64
from ground import *
from scipy.ndimage import minimum_filter
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m])
OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6))
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
C_ = 2; zone = unary_union([r.line.buffer(r.w / 2 + r.sw + FALL + 18) for r in ROADS] + [LOT.buffer(10)]); b = zone.bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3
ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
if __name__ == '__main__':
    ring = [[round(X(x), 2), round(Z(y), 2)] for x, y in list(SITE.exterior.coords)[:-1]]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=ring)
    s = '// 신금호파크자이 땅 높이 (tools/make_xipark/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 단지 안 I=GLB 바로 밑, J=걷는 바닥. o: 매봉18길 등 둘레 길(raw 2) O=길 높이, W=비중. edge: 단지 둘레\nexport const XIPARK_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'xipark_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [파크자이]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    key = lambda a, b: f'a: [{a[0]:g}, {a[1]:g}], b: [{b[0]:g}, {b[1]:g}]'; drop = {key(*q) for q in json.load(open(os.path.join(HERE, 'drop_roads.json')))}; rd = []
    for r in ROADS:
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''.join(f', crosswalk{e}: false, signal{e}: false' if (i > 0 if e == 'A' else i < len(r.segs) - 1) or r.w < 6 else f', signal{e}: false' for e in 'AB')
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, curve: {pr(k)}, sidewalk: {r.sw:g}, {r.opt}{f} }}, {tag} {r.name}')
    rd.append(f'  {{ a: [-577.3, -258], b: {pr((-601.6, D(1290, 808)[1]))}, width: 16.4, sidewalk: 3, lanes: 2, crosswalkB: false, signalA: false, signalB: false }}, {tag} 정문 앞(보도를 끊는 짧은 길)')
    edit('ROAD_SEGMENTS', lambda l: None if tag in l or any(k in l for k in drop) else l, rd)
    pad = lambda k: next(PADS[n][1] for n, g in PADG.items() if g.buffer(3).contains(foot(k).representative_point()))
    pl = lambda i, name, g, x, z, y, sc=S, ty='아파트', ex='': f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(x)}, z: {r1(z)}, y: {round(y - lowat(x, z), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {sc:g}, terrain: "baked" }}, {tag}'
    kd = json.load(open(os.path.join(HERE, 'kid.json'))); add = [pl(980 + i, f'신금호파크자이 {k}동', f'place_신금호파크자이{k}', *PL[k], pad(k) + .02, SB) for i, k in enumerate(sorted(PL))]
    add += [pl(990, '신금호파크자이', 'place_신금호파크자이단지', OX, OZ, 0, ex='noLabel: true, '), pl(991, '신금호파크자이 간판', 'place_신금호파크자이간판', OX, OZ, 0, ty='기타', ex='noLabel: true, '), pl(992, '구립신금호자이어린이집', 'place_구립신금호자이어린이집', kd['x'], kd['z'], kd['KY'], ty='학교')]
    gy = float(road_ow(CX, CZ)[0][0]) if 0 else float(outer(CX, CZ)[0]); add.append(f'  {{ id: 993, name: "금호중앙교회", floors: 1, type: "교회", x: {r1(CX)}, z: {r1(CZ)}, y: {round(CY + .47 - gy, 2):g}, model: "models/place_금호중앙교회.glb", rotationDeg: {CR:g}, scaleRatio: {CS:g}, terrain: "baked" }}, {tag}')
    ids = {re.search(r'id: (\d+)', l)[1] for l in add}
    for l in s.split(nl):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if q and q[1] in ids and tag not in l: raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', lambda l: None if tag in l else l, add)
    BUS = {'297': (1083, 455, 1), '301': (703, 498, 0), '302': (695, 446, 1), '299': (416, 773, 1), '300': (441, 798, 0), '298': (240, 1800, 0)}      # 매봉18길 정류장: 새 길 옆 보도로 옮긴다
    def bus(l):
        m = re.match(r'\s*\{ id: (\d+),', l)
        if not m or m[1] not in BUS: return l
        qx, qz = D(*BUS[m[1]][:2]); P = Point(qx, qz); r = RD['매봉18길']; d = r.line.project(P); c, c0, c2 = [r.line.interpolate(v) for v in (d, max(0, d - 1), d + 1)]; t = np.array((c2.x - c0.x, c2.y - c0.y)); t /= np.hypot(*t); n = np.array((-t[1], t[0])); n = n if (qx - c.x) * n[0] + (qz - c.y) * n[1] > 0 else -n; q = np.array((c.x, c.y)) + n * (r.w / 2 + r.sw - .6)
        rot = degrees(atan2(-n[1], n[0])) - 90; l = re.sub(r'x: [-\d.]+, z: [-\d.]+', f'x: {r1(q[0])}, z: {r1(q[1])}', l, 1); return re.sub(r'rotationDeg: [-\d.]+', f'rotationDeg: {round((rot + 180) % 360 - 180, 1):g}', l, 1)
    edit('PLACES', bus, [])
    no = unary_union([SITE] + [r.line.buffer(r.w / 2 + r.sw) for r in ROADS] + [l.buffer(h) for l, h in KEEP])
    WOOD = G_((330, 800), (560, 540), (560, 700), (458, 830), (458, 1845), (670, 1840), (672, 1960), (480, 2040), (350, 1990), (230, 1890), (216, 1600), (320, 1300)); CHUR = G_((655, 1838), (985, 1799), (992, 1948), (812, 1958), (660, 2015))
    _road = unary_union([r.line.buffer(r.w / 2 + r.sw + .5) for r in ROADS] + [l.buffer(h + .5) for l, h in KEEP]); GREEN = unary_union([SITE.buffer(18).intersection(G_((300, 380), (1240, 380), (1240, 520), (700, 640), (500, 860), (300, 900))), CHUR.intersection(box(-900, 0, CW(11, 0)[0], 200)), G_((655, 1832), (965, 1798), (965, 1826), (655, 1856))])
    pk = [f'  {{ id: {i}, name: "매봉산 숲", pts: [' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(.5).exterior.coords)[:-1]) + f'] }}, {tag}' for i, g in enumerate(sorted(geoms(unary_union([WOOD.difference(SITE), GREEN]).difference(unary_union([_road, SITE.buffer(.2), LOT.buffer(-1.0)])).buffer(-.5).buffer(.5), 60), key=lambda g: -g.area)[:9], 990)]; edit('PARKS', lambda l: None if tag in l else l, pk)
    Zf = unary_union([SITE.buffer(1), WOOD, CHUR]).buffer(3).buffer(-3); zf = Polygon(max(geoms(Zf), key=lambda g: g.area).exterior).simplify(.8); edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "신금호파크자이·금호중앙교회", style: "empty", pts: [' + ', '.join(pr(v) for v in list(zf.exterior.coords)[:-1]) + f'] }}, {tag}'])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); hard = unary_union([no.buffer(.6), CHUR]); T2 = [t for t in T if not hard.contains(Point(t[:2]))]
    import random; q_ = random.Random(61); g = WOOD.difference(no.buffer(3)).buffer(-1); b0 = g.bounds; N_ = []
    for _ in range(9000):
        t = (round(q_.uniform(b0[0], b0[2]), 1), round(q_.uniform(b0[1], b0[3]), 1))
        if len(N_) < 190 and g.contains(Point(t)) and all(hypot(t[0] - u[0], t[1] - u[1]) > 9 for u in N_): N_.append(t)
    T2 += [list(t) for t in N_ if all(hypot(t[0] - u[0], t[1] - u[1]) > 6 for u in T2)]
    s = s[:m.start(1)] + json.dumps(T2) + s[m.end(1):]; print('나무', len(T), len(T2)); open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)

# 래미안금호하이리버 땅 높이 자료(hiriver_ground_data.js)와 도로·장소를 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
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
LO[shapely.contains_xy(PARKG.buffer(1), px_, pz_)] -= .7      # 게임이 공원 다각형에 까는 잔디가 GLB 잔디 위로 비치지 않게
for q in [(OX, OZ)] + [PL[k][:2] for k in DONG] + [D(*v[:2]) for v in GATE.values()]: k_ = np.hypot(px_ - q[0], pz_ - q[1]) < 5; LO[k_] = LO[k_].min()      # 장소 원점 둘레는 평평하게(단 경계에 걸리면 모델이 가라앉는다)
C_ = 2; zone = unary_union([r.line.buffer(r.w / 2 + r.sw + FALL + 18) for r in ROADS]); b = zone.bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3
ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
if __name__ == '__main__':
    ring = [[round(X(x), 2), round(Z(y), 2)] for x, y in list(SITE.exterior.coords)[:-1]]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=ring)
    s = '// 래미안금호하이리버 땅 높이 (tools/make_hiriver/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 단지 안 I=GLB 바로 밑, J=걷는 바닥. o: 무수막길 등 둘레 길(raw 2) O=길 높이, W=비중. edge: 단지 둘레\nexport const HIRIVER_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'hiriver_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [하이리버]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    key = lambda a, b: f'a: [{a[0]:g}, {a[1]:g}], b: [{b[0]:g}, {b[1]:g}]'; drop = set(); rd = []
    for r in ROADS:
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''.join(f', crosswalk{e}: false, signal{e}: false' if (i > 0 if e == 'A' else i < len(r.segs) - 1) or r.w < 6 else f', signal{e}: false' for e in 'AB')
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, curve: {pr(k)}, sidewalk: {r.sw:g}, {r.opt}{f} }}, {tag} {r.name}')
    g0, g1 = D(609, 507), D(830, 1378)                  # 정문·후문 앞: 보도를 끊는 짧은 길
    rd += [f'  {{ a: [-47.8, 401.3], b: {pr(g0)}, width: 14.8, sidewalk: 2.6, lanes: 2, crosswalkB: false, signalA: false, signalB: false }}, {tag} 정문 앞', f'  {{ a: {pr(RD["무수막길"].line.interpolate(RD["무수막길"].line.project(Point(D(822, 1400)))).coords[0])}, b: {pr(g1)}, width: 9.8, sidewalk: 2.6, lanes: 2, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }}, {tag} 후문 앞']
    edit('ROAD_SEGMENTS', lambda l: None if tag in l or any(k in l for k in drop) else l, rd)
    pad = lambda k: TN if k in ('101', '102') else TB if k in ('109', '110') else TM
    pl = lambda i, name, g, x, z, y, sc=S, ty='아파트', ex='', ro=0: f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(x)}, z: {r1(z)}, y: {round(y - lowat(x, z), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: {r1(ro)}, scaleRatio: {sc:g}, terrain: "baked" }}, {tag}'
    M_ = 'place_래미안금호하이리버'; add = [pl(1000 + i, f'래미안금호하이리버 {k}동', M_ + k, PL[k][0], PL[k][1], pad(k) + .1, SB, ro=PL[k][2]) for i, k in enumerate(DONG)]
    add += [pl(1010, '래미안금호하이리버', M_ + '단지', OX, OZ, 0, ex='noLabel: true, '), pl(1011, '래미안금호하이리버 간판', M_ + '간판', OX, OZ, 0, ty='기타', ex='noLabel: true, ')]
    for i, (n, (gx_0, gy_0, t)) in enumerate(GATE.items()): p = D(gx_0, gy_0); add.append(pl(1012 + i, f'래미안금호하이리버 {n}', M_ + n, *p, float(gha(*p)[0]), ty='기타', ro=t))
    ids = {re.search(r'id: (\d+)', l)[1] for l in add}
    for l in s.split(nl):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if q and q[1] in ids and tag not in l: raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', lambda l: None if tag in l else l, add)
    no = unary_union([SITE] + [r.line.buffer(r.w / 2 + r.sw) for r in ROADS] + [l.buffer(h) for l, h in KEEP])
    park = Polygon(max(geoms(PARKG.buffer(-.3)), key=lambda g: g.area).exterior).simplify(.4); edit('PARKS', lambda l: None if tag in l else l, [f'  {{ id: 1000, name: "금동어린이공원", pts: [' + ', '.join(pr(v) for v in list(park.exterior.coords)[:-1]) + f'] }}, {tag}'])
    zf = Polygon(SITE.buffer(1).exterior).simplify(.8); edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "래미안금호하이리버·금동어린이공원", style: "empty", pts: [' + ', '.join(pr(v) for v in list(zf.exterior.coords)[:-1]) + f'] }}, {tag}'])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); hard = unary_union([SITE] + [r.line.buffer(r.w / 2 + r.sw) for r in ROADS]).buffer(.6); T2 = [t for t in T if not hard.contains(Point(t[:2]))]
    s = s[:m.start(1)] + json.dumps(T2) + s[m.end(1):]; print('나무', len(T), len(T2)); open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)

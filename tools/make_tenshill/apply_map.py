# 텐즈힐 1단지 땅 높이 자료(tenshill_ground_data.js)와 도로·장소를 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
import gzip, base64
from ground import *
from scipy.ndimage import minimum_filter
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m])
OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6))
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
C_ = 2; zone = unary_union([r.line.buffer(r.w / 2 + r.sw + FALL + 18) for r in ROADS]); b = zone.bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3
ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
def ground_at(x, z): return lowat(x, z) if shapely.contains_xy(SITE.buffer(-3.2), x, z) else float(outer(x, z)[0])
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    s = '// 텐즈힐 1단지 땅 높이 (tools/make_tenshill/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 단지 안 I=GLB 바로 밑, J=걷는 바닥. o: 단지 길 둘레(raw 2) O=길 높이, W=비중. edge/rings: 길로 나뉜 네 블록의 둘레\nexport const TENSHILL_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'tenshill_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [텐즈힐]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    key = lambda a, b: f'a: [{a[0]:g}, {a[1]:g}], b: [{b[0]:g}, {b[1]:g}]'; drop = {key(*q[0]) for q in SPLIT}; rd = []
    for (a, b_), j, ex in SPLIT: rd += [f'  {{ a: {pr(a)}, b: {pr(J[j])}, {ex} }}, {tag} 큰길을 단지 길 앞에서 나눔', f'  {{ a: {pr(J[j])}, b: {pr(b_)}, {ex} }}, {tag} 큰길을 단지 길 앞에서 나눔']
    for r in ROADS:
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''.join(f', crosswalk{e}: false, signal{e}: false' if (i > 0 if e == 'A' else i < len(r.segs) - 1) else f', signal{e}: false' for e in 'AB')
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, curve: {pr(k)}, sidewalk: {r.sw:g}, lanes: {r.lanes}{f} }}, {tag} {r.name}')
    edit('ROAD_SEGMENTS', lambda l: None if tag in l or any(k in l for k in drop) else l, rd)
    LB = {'116+117': '116_117'}
    pl = lambda i, name, g, x, z, y, sc=S, ty='아파트', ex='', rot=0: f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(x)}, z: {r1(z)}, y: {round(y - ground_at(round(x, 1), round(z, 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: {rot:g}, scaleRatio: {round(sc, 4):g}, terrain: "baked" }}, {tag}'
    ks = sorted(k for k in PL if k[0].isdigit()); sc = lambda k: S * (1 if k in STRETCH else SC[k]); add = [pl(1020 + i, '텐즈힐 ' + k.replace('+', '·') + '동', 'place_텐즈힐' + LB.get(k, k), *PL[k], BASE0[k] + .02, sc(k), rot=ROT[k]) for i, k in enumerate(ks)]
    add += [pl(1041, '서울숭신초등학교', 'place_숭신초', *PL['숭신초'], BASE0['숭신초'], sc('숭신초'), '학교'), pl(1042, '청계열린교회', 'place_청계열린교회', *PL['청계열린교회'], BASE0['청계열린교회'], sc('청계열린교회'), '교회')]
    add += [pl(1043 + i, n, 'place_텐즈힐' + k, *PL[k], float(outer(*PL[k])[0]) + .12, sc(k), '기타', 'noLabel: true, ', ROT[k]) for i, (k, n) in enumerate((('정문', '텐즈힐 정문'), ('후문', '텐즈힐 후문')))]
    add += [pl(1045, '텐즈힐 1단지', 'place_텐즈힐단지', OX, OZ, 0, ex='noLabel: true, '), pl(1046, '텐즈힐 상가 간판', 'place_텐즈힐간판', OX, OZ, 0, ty='기타', ex='noLabel: true, ')]
    ids = {re.search(r'id: (\d+)', l)[1] for l in add}
    for l in s.split(nl):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if q and q[1] in ids and tag not in l: raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', lambda l: None if tag in l else l, add)
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "텐즈힐 1단지", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(.8).exterior.coords)[:-1]) + f'] }}, {tag}' for g in geoms(SITE)])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T if not no.contains(Point(t[:2]))]; print('나무', len(T), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)

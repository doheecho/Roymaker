# 왕십리풍림아이원 땅 높이 자료(pungnim_ground_data.js)와 도로·장소를 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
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
C_ = 2; zone = unary_union([r.line.buffer(r.w / 2 + r.sw + r.fall + 18) for r in ROADS]); b = zone.bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3
ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
def ground_at(x, z): return lowat(x, z) if shapely.contains_xy(SITE.buffer(-3.2), x, z) else float(outer(x, z)[0])
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    s = '// 왕십리풍림아이원 땅 높이 (tools/make_pungnim/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 단지 안 I=GLB 바로 밑, J=걷는 바닥. o: 단지 길 둘레(raw 2) O=길 높이, W=비중. edge/rings: 단지 둘레\nexport const PUNGNIM_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'pungnim_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [풍림]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    cv = lambda k: f', curve: {pr(k)}' if k else ''; rd = []
    for r in ROADS:
        if not r.new: continue
        for i, (a, b_, k) in enumerate(r.segs):
            j = [r is MH and tuple(np.round(q, 1)) == XJ for q in (a, b_)]; e_ = [i == 0 or j[0], i == len(r.segs) - 1 or j[1]]
            f = ''.join('' if e_[n] and not (r is MH and j[n]) else f', crosswalk{e}: false, signal{e}: false' for n, e in enumerate('AB')); f += ''.join(f', signal{e}: false' for e in 'AB' if f'signal{e}' not in f)
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}{cv(k)}, sidewalk: {r.sw:g}, lanes: {r.lanes}{f} }}, {tag} {r.name}')
    GT = {}
    for n, L, a in (('북문', MAIN[0], A), ('정문', FE[0], (234.9, -693.3))):
        q = next(p for p in sorted((L.interpolate(t).coords[0] for t in np.arange(0, L.length, .5)), key=lambda p: dist(p, a)) if SITE.buffer(-2).contains(Point(p))); GT[n] = (a, tuple(q)); rd.append(f'  {{ a: {pr(a)}, b: {pr(q)}, width: 12, townGate: true }}, {tag} {n}')
    rd += [f'  {{ a: [225.6, -682.1], b: [234.9, -693.3], width: 11, curve: [230.4, -687.3], sidewalk: 4, crosswalkB: false, signalB: false }}, {tag} 난계로4길을 정문에서 나눔', f'  {{ a: [234.9, -693.3], b: [243.2, -706.2], width: 11, curve: [239.2, -699.3], sidewalk: 4, crosswalkA: false, signalA: false }}, {tag} 난계로4길을 정문에서 나눔']
    drop = ['a: [225.6, -682.1], b: [243.2, -706.2]', 'a: [-18, -865.5], b: ', 'a: [132.4, -828.6], b: ', 'a: [231.2, -903.1], b: ', 'a: [190.1, -912.1], b: ', 'a: [109.7, -1164.5], b: [203.1', 'a: [203.1, -1014.7], b: [308.6', 'a: [308.6, -976.4], b: ', 'a: [396.6, -1012.7], b: ']
    edit('ROAD_SEGMENTS', lambda l: None if tag in l or any(k in l for k in drop) else l, rd)
    pl = lambda i, name, g, x, z, y, sc=S, ty='아파트', ex='', rot=0: f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(x)}, z: {r1(z)}, y: {round(y - ground_at(round(x, 1), round(z, 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: {rot:g}, scaleRatio: {round(sc, 4):g}, terrain: "baked" }}, {tag}'
    NB = json.load(open(os.path.join(HERE, 'newb.json'))); add = [pl(1080 + i, f'왕십리풍림아이원 {k}동', 'place_왕십리풍림아이원' + k, *PL[k], PADH[k] + .02, SCY, rot=ROT[k]) for i, k in enumerate(sorted(PL))]
    add += [pl(1099, '풍림아이원 간판', 'place_풍림아이원간판', OX, OZ, 0, ty='기타', ex='noLabel: true, ')] + [pl(1095, '왕십리풍림아이원', 'place_풍림아이원단지', OX, OZ, 0, ex='noLabel: true, ')] + [pl(1096 + i, n, 'place_' + g, *NB[k][0], NB[k][1], ty=t) for i, (k, n, g, t) in enumerate((('상가동', '풍림아이원 상가동', '풍림아이원상가동', '기타'), ('아이원어린이집', '아이원어린이집', '아이원어린이집', '기타'), ('풍림휘트니스센터', '풍림휘트니스센터', '풍림휘트니스센터', '기타')))]
    ids = {re.search(r'id: (\d+)', l)[1] for l in add}
    for l in s.split(nl):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if q and q[1] in ids and tag not in l: raise SystemExit('번호 겹침: ' + l[:120])
    MV = {522: (-14, -982), 1810: (199.5, -888.5), 1811: (306, -967)}
    def pf(l):
        if tag in l or re.search(r'model: "models/place_풍림아이원1\d\d\.glb"', l): return None
        q = re.match(r'\s*\{ id: (\d+),', l)
        if q and int(q[1]) in MV: x, z = MV[int(q[1])]; l = re.sub(r'x: [-\d.]+, z: [-\d.]+', f'x: {x:g}, z: {z:g}', l, count=1)
        return l
    edit('PLACES', pf, add)
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "왕십리풍림아이원", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(SITE.exterior).simplify(.8).exterior.coords)[:-1]) + f'] }}, {tag}'])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS if r.new]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    # 차 길(town_lanes.js): 북문 → 106동 앞 → 가운뎃길 → 정문, 가운뎃길 → 윗마당 주차장
    cu = lambda L, a, b: [tuple(p) for p in substring(L, L.project(Point(a)), L.project(Point(b))).simplify(.25).coords]
    j1, j2 = D(862, 780), D(862, 958); m_ = cu(MAIN[0], GT['북문'][1], D(880, 750)); g_ = cu(GF[0], D(862, 775), D(862, 940)); e_ = cu(FE[0], D(900, 966), GT['정문'][1]); w_ = cu(FW[0], D(840, 952), D(575, 951))
    ln = [m_ + g_ + [j2], [j2] + e_, [j2] + w_ + D_((556, 975), (585, 1022), (650, 1034), (740, 1034), (760, 1060), (760, 1225))]
    t = open(ROOT + 'town_lanes.js', encoding='utf8').read(); t = '\n'.join(l for l in t.split('\n') if 'town: "pungnim"' not in l); k = t.rindex('];'); t = t[:k] + ''.join('  { town: "pungnim", pts: [' + ', '.join(pr(p) for p in q) + '] },\n' for q in ln) + t[k:]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8').write(t)

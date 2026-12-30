# 대현산배수지공원 땅 높이 자료(daehyun_ground_data.js)와 장소를 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
import gzip, base64
from ground import *
from scipy.ndimage import minimum_filter
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m])
OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6))
BM |= BF & shapely.contains_xy(SDH.buffer(5), px_, pz_)      # 신당현대 비탈과 맞닿은 자리는 끝까지 땅을 내린다(원래 땅이 이음매로 솟지 않게)
LO = minimum_filter(np.where(BF, FL, 99), 7) - .6; LO = np.where(LO > 50, FL - .6, LO); _n9 = shapely.contains_xy(SDH.buffer(7), px_, pz_) & BF; LO[_n9] = np.minimum(LO[_n9], outer_sd(px_[_n9], pz_[_n9]) - 1.6)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
if __name__ == '__main__':
    ring = lambda g: [[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=ring(SITE), rings=[])
    s = '// 대현산배수지공원 땅 높이 (tools/make_daehyun/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 공원 안 I=GLB 바로 밑, J=걷는 바닥. edge: 공원 둘레\nexport const DAEHYUN_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'daehyun_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [대현산]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    add = [f'  {{ id: {2980 + i}, name: "{n}", floors: 1, type: "공원", x: {ORG[k][0]:g}, z: {ORG[k][1]:g}, y: {round(-lowat(*ORG[k]), 2):g}, noLabel: true, model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S}, terrain: "baked"{", ver: " + chr(34) + "b" + chr(34) if k == "mono" else ""} }}, {tag}' for i, (n, g, k) in enumerate((('대현산배수지공원 북쪽', 'place_대현산배수지공원북', '북'), ('대현산배수지공원 남쪽', 'place_대현산배수지공원남', '남'), ('대현산배수지공원 모노레일', 'place_대현산모노레일', 'mono')))]
    for l in s.split(nl):
        q = re.match(r'\s*\{ id: (298[0-2]),', l)
        if q and tag not in l: raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', lambda l: None if tag in l else l, add)
    # 공원 구역(둘레길을 도는 자전거·행인, 공원 이벤트)은 조깅로 안쪽으로 맞춘다
    pk = Polygon(UPL).simplify(2.5); P = '[' + ', '.join(pr(v) for v in list(pk.exterior.coords)[:-1]) + ']'
    edit('PARKS', lambda l: re.sub(r'pts: \[\[.*\]\]', 'noPaint: true, pts: ' + P, l.replace('noPaint: true, ', '')) if '"대현산배수지공원"' in l else l, [])
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "대현산배수지공원", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(SITE.exterior).simplify(.8).exterior.coords)[:-1]) + f'] }}, {tag}'])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); T2 = [t for t in T9 if not SITE.buffer(1).contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)

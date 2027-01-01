# 땅 높이 자료(ssapt_ground_data.js)와 입구·장소·단지 안 차 길을 게임에 넣는다. 다시 돌려도 된다(번호·좌표로 예전 줄을 찾는다)
# 쓰는 법: python3 apply_map.py 버전 [모델판]   (apply_roads.py → natural.json → build.py → pack_all.sh 다음)
import gzip, base64, sys
from ground import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else ''; MV = sys.argv[2] if len(sys.argv) > 2 else 'a1'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45
BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6)); _rim = BF & ~shapely.contains_xy(SITE.buffer(-1.1), px_, pz_); BM &= ~(_rim & (OT - .45 < FL - .1))      # 가장자리 한 뼘은 길 높이 그대로
_dp = np.zeros(px_.shape); _dp[BF] = shapely.distance(SITE.boundary, shapely.points(px_[BF], pz_[BF])); LO = np.where(_dp > 7, minimum_filter(np.where(BF, FL, 999), 9), minimum_filter(np.where(BF, FL, 999), 5)); LO = np.where(LO > 900, FL, LO) - .6 - 1.2 * np.clip((_dp - 4) / 8, 0, 1)      # 안쪽일수록 더 깊이(땅 메시가 거칠어 비탈에서 비치지 않게)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
ground_at = lambda x, z: lowat(x, z) if BM[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))] else float(outer(x, z)[0])
tag = '// [신당삼성]'
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=rings[0], rings=rings[1:])
    t = '// 신당동 삼성아파트 땅 높이 (tools/make_ssapt/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. edge/rings: 부지 둘레\nexport const SSAPT_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'ssapt_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'SSAPT_GROUND' not in h:
        a = 'import { SAMSUNG_GROUND as SR }'; assert h.count(a) == 1; h = h.replace(a, f'import {{ SSAPT_GROUND as SA }} from "./ssapt_ground_data.js?v={VER}"; // 신당동 삼성아파트(부지 안쪽만)\n' + a); a = 'const INNER_DATA = ['; assert h.count(a) == 1; h = h.replace(a, a + '["신당삼성", SA], ')
    h = re.sub(r'ssapt_ground_data\.js\?v=\w+', 'ssapt_ground_data.js?v=' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    # 입구 세 곳. 북동쪽 입구가 청구로와 만나는 자리에는 마디가 없어 그 토막을 둘로 나눈다
    NE = (-749.0, -791.4)
    def inn(a, far, d=.1):                              # 큰길 마디 a에서 단지 안 점 far로 갈 때 부지 가장자리에서 d만큼 들어간 점(입구 포장이 단지 바닥과 겹치지 않게)
        l = LineString([a, D(*far)]); q = l.intersection(SITE); q = min(geoms_l(q), key=lambda g: l.project(Point(g.coords[0]))); return R1(l.interpolate(min(l.project(Point(c)) for c in q.coords) + d).coords[0])
    geoms_l = lambda q: [g for g in getattr(q, 'geoms', [q]) if g.geom_type == 'LineString' and g.length > 1]
    GT = [((-1050.8, -683.7), inn((-1050.8, -683.7), (120, 1533)), 19, '정문'), ((-736.7, -670.3), inn((-736.7, -670.3), (1530, 1494)), 20, '후문'), (NE, inn(NE, (1500, 750)), 15, '북동쪽 입구')]; print('입구', [(g[1], [round(v) for v in P_(*g[1])]) for g in GT])
    old = 'a: [-749.7, -810.1], b: [-748.3, -772.6]'; fl = ', crosswalkA: false, crosswalkB: false, signalA: false, signalB: false'
    gk = lambda a, b: f'a: {pr(a)}, b: {pr(b)}'; add_ = [f'  {{ {gk(a, b)}, width: {w}, sidewalk: 0, townGate: true }}, {tag} {n}' for a, b, w, n in GT]; cut = [f'  {{ {gk(a, b)}, width: 22, sidewalk: 8.5, lanes: 4{fl} }}, {tag} 청구로(북동쪽 입구에서 나눔)' for a, b in (((-749.7, -810.1), NE), (NE, (-748.3, -772.6)))]; ks = [l.split(', b:')[0] for l in add_] + [l.split(', width')[0] for l in cut]
    edit('ROAD_SEGMENTS', lambda l: None if old in l or any(l.startswith(k) and ('townGate' in l or k in ks[3:]) for k in ks) else l, add_ + cut)
    def pl(i, name, g, c, ty, ex='', h=0., fl=1): return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(c[0])}, z: {r1(c[1])}, y: {round(h - ground_at(round(c[0], 1), round(c[1], 1)), 2):g}, {ex}model: "models/{g}.glb", ver: "{MV}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
    P = [pl(4700, '신당동 삼성아파트 단지', 'place_신당삼성아파트단지', (OX, OZ), '기타', 'noLabel: true, ')] + [pl(4600 + int(k), f'신당삼성 {k}동', f'place_신당삼성아파트{k}동', (round(g.centroid.x, 1), round(g.centroid.y, 1)), '아파트', '', BASE[k], blds.B[k][1]).replace('terrain: "baked" }', 'terrain: "baked", texShare: "ssapt" }') for k, g in sorted(FP.items())]
    P += [pl(4718, '신당동 삼성아파트 간판', 'place_신당삼성아파트간판', (OX, OZ), '기타', 'noLabel: true, ')] + [f'  {{ id: {i}, name: "{n}", floors: 1, type: "{t}", x: {r1(c.x)}, z: {r1(c.y)} }}, {tag} 이름표만' for i, n, t, c in ((4719, '신당동 삼성아파트 상가', '상가', MW.centroid), (4720, 'GS25 신당삼성점', '편의점', ME.centroid), (4721, '신당동 삼성아파트 관리사무소', '기타', HALL.centroid))]
    IDS = range(4700, 4722)
    def pf(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q or int(q[1]) not in IDS: return l
        if not any(f'name: "{q[2]}"' in a for a in P): raise SystemExit('번호 겹침: ' + l[:120])
    edit('PLACES', pf, P); ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
    edit('FILL_ZONES', lambda l: None if '"신당동 삼성아파트"' in l else l, [f'  {{ name: "신당동 삼성아파트", style: "empty", pts: {ring_(SITE)} }}, {tag}'])
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    # 단지 안 차 길
    def dense(names, a=None, b=None):
        L = []
        for n in names: c = list(LN[n][3].coords) if n in LN else D_(*n); L += c
        l = LineString(L); c = np.array(l.coords)
        for _ in range(2): c = np.vstack([c[:1], *[[p * .75 + q * .25, p * .25 + q * .75] for p, q in zip(c, c[1:])], c[-1:]])
        l = LineString(c); k = max(2, round(l.length / 9)); q = [l.interpolate(i / k, normalized=True).coords[0] for i in range(k + 1)]; q[0] = a or q[0]; q[-1] = b or q[-1]; return q
    gw, ge = GT[0][1], GT[1][1]; n1, n2, n3, n4, n5 = (R1(D(*p)) for p in ((530, 1712), (770, 1262), (1275, 1535), (950, 2190), (1295, 2356)))
    TL = [dense([(P_(*gw), (120, 1533), (250, 1600), (380, 1664), (530, 1712))], gw, n1), dense(['가운데길'], n1, n2), dense(['윗길'], n2, n3), dense([((1275, 1535), (1360, 1530), (1450, 1508), P_(*ge))], n3, ge), dense([((1275, 1535), (1236, 1562), (1150, 1772), (1075, 1935), (1010, 2080), (950, 2190))], n3, n4), dense([((950, 2190), (1050, 2222), (1180, 2285), (1295, 2356))], n4, n5), dense([((1295, 2356), (1250, 2480), (1190, 2515), (1080, 2465), (950, 2395), (850, 2310), (900, 2240), (950, 2190))], n5, n4)]
    t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); nt = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(nt) if 'town: "ssapt"' not in l]; i = max(j for j, l in enumerate(L) if l.strip().startswith('];')); L[i - 1] += '' if L[i - 1].rstrip().endswith((',', '[')) or '//' in L[i - 1] else ','
    L[i:i] = [f'  {{ town: "ssapt", pts: [{", ".join(pr(p) for p in q)}] }},' for q in TL]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(nt.join(L))
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground|town_lanes)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

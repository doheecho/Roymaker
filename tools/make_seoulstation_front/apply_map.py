# 땅 자료(seoulstation_ground_data.js)와 도로·장소·성곽을 게임에 넣는다. 다시 돌리면 예전 줄([서울역앞])을 지우고 새로 넣는다
import gzip
from ground import *
from shapely.ops import unary_union
from scipy.ndimage import minimum_filter
ID0 = 3960; TAG = '// [서울역앞]'; VER = '20270313b'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = 1.4; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(SITE.buffer(8), px_, pz_); FL[m] = gha(px_[m], pz_[m]); OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; BM = shapely.contains_xy(SITE.buffer(-3.2), px_, pz_) | (BF & (OT > FL - .6))
LO = minimum_filter(np.where(BF, FL, 99), 7) - .7; LO = np.where(LO > 50, FL - .7, LO)
def lowat(x, z): return float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))]) if SITE.contains(Point(x, z)) else float(outer(x, z)[0])
MID = 'models/asset_중앙차로정류장.glb'; deg = lambda dx, dz: round(degrees(atan2(dx, dz)), 1)
def curb(road, t, sd):                                     # 길가 정류장: 길이 비율 t, 진행(a→b) 오른쪽이면 1
    r = RD[road]; d = r.L * t; p, a, b = [np.array(r.line.interpolate(v).coords[0]) for v in (d, d - 1, d + 1)]; u = (b - a) / np.hypot(*(b - a)); n = np.array((-u[1], u[0])) * sd; return p, n, r
STOPS = {}
for i, road, t, sd in ((1423, '세종대로 4', .35, 1), (1425, '세종대로 2', .5, -1), (1424, '후암로 4', .5, 1), (1479, '후암로 2', .6, -1)): p, n, r = curb(road, t, sd); q = p + n * (r.w / 2 + 2.4); STOPS[i] = (q, deg(*-n), None, None)
p, n, r = curb('세종대로 3', .5, 1); STOPS[1416] = (p + n * r.w / r.lanes * 1.5, deg(*-n), MID, None)      # 중앙차로(남행)
STOPS[1492] = (np.array(D(657.5, 330)), -90, None, 'flat')
for i, q, rot in ((1412, (556.9, 309), 90), (1413, (611.2, 256), -90), (1414, (585.4, 252), -90), (1415, (586.4, 309), -90)): STOPS[i] = (np.array(D(*q)), rot, MID, 'isl')
WALLS = [[(1180 + px / 2.129, 1230 + py / 2.129) for px, py in ((292, 366), (300, 428), (338, 478), (420, 525), (500, 560), (600, 602), (680, 657), (760, 720), (830, 770), (900, 774), (1025, 742))]]      # 위성 캡처(폭 1736) 좌표
WR = [[(.7490626 * x + .0194041 * y - 7520.68, -.018757 * x + .7482645 * y - 1180.01) for x, y in W] for W in WALLS]
# 블록 둘레 빈 땅: 게임의 자동 낮은 건물로 채운다
FILL = [('동자동', 3, 7, [(800, 662), (940, 674), (1090, 690), (1130, 760), (1000, 790), (780, 790), (775, 682)]), ('회현동', 3, 6, [(1135, -20), (1220, -88), (1290, -60), (1330, 135), (1195, 160), (1152, 60)]), ('남대문시장', 3, 7, [(1050, -560), (1230, -560), (1225, -150), (1135, -110), (1102, -200), (1062, -340)]), ('후암동', 3, 5, [(1140, 400), (1200, 378), (1330, 480), (1330, 640), (1145, 640)])]
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=rings[0], rings=rings[1:])
    s = '// 서울역 앞(서울스퀘어~숭례문~후암로) 땅 높이 (tools/make_seoulstation_front/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\nexport const SEOULSTATION_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'seoulstation_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in h else '\n'
    if 'SEOULSTATION_GROUND' not in h: h = h.replace('import { MUHAK_GROUND as MH }', f'import {{ SEOULSTATION_GROUND }} from "./seoulstation_ground_data.js?v={VER}"; // 서울역 앞(서울스퀘어~숭례문~후암로, 길로 나뉜 블록들){nl}import {{ MUHAK_GROUND as MH }}', 1).replace('const INNER_DATA = [', 'const INNER_DATA = [["서울역앞", SEOULSTATION_GROUND], ', 1)
    h = re.sub(r'seoulstation_ground_data\.js\?v=\w+', f'seoulstation_ground_data.js?v={VER}', h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K_[-1].rstrip().endswith((',', '[')) and '//' not in K_[-1]: K_[-1] += ','
        print(name, len(L), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
    rd = []; mine = {tuple(r1(v) for p in g[:2] for v in p) for r in ROADS for g in r.segs}
    for r in ROADS:
        n = len(r.segs)
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''; ex = r.ex
            for e in 'AB':
                inner = i > 0 if e == 'A' else i < n - 1
                if inner or r.w < 10 or (r.name in ('퇴계로 서행 1', '퇴계로 동행 3') and e == ('A' if '서행' in r.name else 'B')): f += f', crosswalk{e}: false, signal{e}: false'
                elif r.w < 13 or r.sw == 0: f += f', signal{e}: false'
            if r.name == '남산육교' and n == 2: ex = 'bridge: true, ' + ex.replace('noPier: true, elevA: 2, elevB: 2, ', 'deckA: %s, deckB: %s, ' % ((r1(outer(*a)[0] + .1), '-10') if i == 0 else ('-10', r1(outer(*b_)[0] + .1))))
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}, {"" if k is None else f"curve: {pr(k)}, "}{f"sidewalk: {r.sw:g}, " if r.sw else ""}{ex}lanes: {r.lanes}{f} }}, {TAG} {r.name}')
    OLD = '''-6835.3, -938.6|-6841.7, -908.8 -6841.7, -908.8|-6913.5, -732.9 -6913.5, -732.9|-7027.2, -576.1 -7027.2, -576.1|-7103.8, -342.8 -7103.8, -342.8|-7143, -262 -7143, -262|-7146.5, -239.3 -7146.5, -239.3|-7157, -170 -7157, -170|-7156, 20 -7156, 20|-7151, 250 -7151, 250|-7166, 430 -7166, 430|-7196, 620 -7196, 620|-7207.4, 715.4
-6467.5, -562.1|-6599.3, -499.7 -6599.3, -499.7|-6731.2, -437.3 -6731.2, -437.3|-6863, -374.8 -6863, -374.8|-6957.7, -338.3 -7079.4, 144.2|-7113.6, 335.6 -7113.6, 335.6|-7147.9, 527 -7147.9, 527|-7207.4, 715.4 -7061.4, 126.4|-7030.7, 19 -6566.5, 201.4|-6630.2, 194.1 -6630.2, 194.1|-6734.8, 182 -6734.8, 182|-6881, 150.4
-6881, 150.4|-6896.9, 138.2 -6896.9, 138.2|-6999.4, 59.8 -6999.4, 59.8|-7030.7, 19 -6559.6, 259.5|-6566.5, 201.4 -7032.1, -13.7|-7030.7, -142.6 -7030.7, -142.6|-7029.8, -233 -7061.4, 126.4|-7079.4, 144.2 -7032.1, -13.7|-7030.7, 19 -7218.4, -525|-7218.4, -525 -7212.5, -488.5|-7289.8, -880.4'''
    OLD += ' -6773.4, -912.2|-6874.8, -695.3 -6874.8, -695.3|-7027.2, -576.1 -6635.7, -1029.8|-6470.8, -1088.3'      # 삼성본관 작업이 임시로 이어 둔 세종대로, 둘로 나눈 남대문로
    OK_ = {tuple(re.findall(r'-?[\d.]+', t)) for t in re.findall(r'-?[\d.]+, -?[\d.]+\|-?[\d.]+, -?[\d.]+', OLD)}; hit = [0]
    def old(l):
        if TAG in l: return None
        q = re.search(r'a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
        if q and q.groups() in mine: return None
        if q and q.groups() in OK_: hit[0] += 1; return None
        return l
    edit('ROAD_SEGMENTS', old, rd); print('지운 예전 길', hit[0], '/', len(OK_))
    C_ = json.load(open(os.path.join(HERE, 'centers.json'))); N = 'noLabel: true, '
    pl = lambda i, name, g, ty, x, z, ex='', y=None: f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {x:g}, z: {z:g}, y: {round(0 - lowat(x, z), 2) if y is None else y:g}, {ex}model: "models/place_서울역앞_{g}.glb", rotationDeg: 0, scaleRatio: {S}, terrain: "baked", ver: "d1" }}, {TAG}'
    add = [pl(ID0, '서울역버스환승센터', '환승센터', '기타', *C_['cen'], N), f'  {{ id: {ID0 + 1}, name: "서울로7017", floors: 1, type: "기타", x: -7010, z: -328, noBox: true }}, {TAG}', pl(ID0 + 2, '세브란스빌딩 블록', '세브란스그랜드센트럴', '사무실', *C_['sev'], N), pl(ID0 + 3, '숭례문 남쪽 블록', '숭례문남쪽', '상가', *C_['north'], N), pl(ID0 + 4, '세종대로 서쪽 상가', '세종대로서쪽', '상가', *C_['west'], N), pl(ID0 + 5, '메트로타워 블록', '메트로타워남산', '사무실', *C_['toe'], N), pl(ID0 + 6, '후암로 블록', '후암로', '사무실', *C_['huam'], N), pl(ID0 + 7, '서울역 앞 간판', '간판', '기타', *C_['cen'], N)]
    LB = dict(sev='세브란스빌딩', shn='신한라이프', mrz='메리츠 강북타워', sjm='서중물류', hjt='한진택배', gs='에너지플러스 서울로', manu='호텔마누', gcp='그랜드센트럴', hw='한화생명빌딩', mt='메트로타워', ct='서울시티타워', sk='SK남산그린빌딩', ch='남대문교회', fi='한국재정정보원', lg='LG서울역빌딩', tt='T타워', tp='남산트라팰리스', cj='CJ그룹')
    for j, (k, nm) in enumerate(LB.items()): c = B[k].representative_point(); add.append(f'  {{ id: {ID0 + 10 + j}, name: "{nm}", floors: 1, type: "{"숙박" if k == "manu" else "교회" if k == "ch" else "사무실"}", x: {r1(c.x)}, z: {r1(c.y)}, noBox: true }}, {TAG}')
    def place(l):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if TAG in l: return None
        if not q: return l
        i = int(q[1]); setk = lambda l, k, v: re.sub(rf'\b{k}: [^,}}]+', f'{k}: {v}', l, count=1) if re.search(rf'\b{k}: ', l) else re.sub(r'(\bz: [-\d.]+)', rf'\1, {k}: {v}', l, count=1)
        if ID0 <= i < ID0 + 40:
            if 'place_서울역앞_' in l or i >= ID0 + 10 or i == ID0 + 1: return None
            raise SystemExit('번호 겹침 ' + l[:90])
        if i == 767:                                     # 서울스퀘어·남대문경찰서(주인 GLB): 실제 자리·크기로
            x, z = SQXZ; l = l.replace('"새 건물"', '"서울스퀘어"').replace('type: "아파트"', 'type: "사무실"'); [l := setk(l, k, v) for k, v in (('x', x), ('z', z), ('scaleRatio', 1.5), ('y', round(SQY - lowat(x, z), 2)))]; return l if 'terrain:' in l else re.sub(r' *\},', ', rotationDeg: 0, terrain: "baked" },', l, count=1)
        if i == 538: x, z = C_['gate']; return f'  {{ id: 538, name: "숭례문", floors: 15, type: "기타", x: {x:g}, z: {z:g}, y: {round(0 - lowat(x, z), 2):g}, model: "models/place_서울역앞_숭례문.glb", rotationDeg: 0, scaleRatio: {S}, terrain: "baked", ver: "d1" }},'      # 새로 만든 숭례문(예전 것은 models/place_숭례문.glb)
        if i in STOPS:
            (x, z), rot, mdl, kind = STOPS[i]; l = setk(setk(setk(l, 'x', r1(x)), 'z', r1(z)), 'rotationDeg', rot)
            if mdl: l = re.sub(r'model: "[^"]+"', f'model: "{mdl}"', l)
            if kind: l = setk(l, 'y', round(float((ISLH if kind == 'isl' else OUT)(x, z)[0]) - (.3 if kind == 'isl' else 0) - lowat(x, z), 2))
            return l
        return l
    SQXZ = (-6972.0, -128.0)
    edit('PLACES', place, add)
    zone = lambda l: None if TAG in l or 'name: "서울역앞 ' in l else l
    RB = unary_union([r.line.buffer(r.w / 2 + 14) for r in RD.values()]); fz = lambda Q: list(max(geoms(Polygon([D(*q) for q in Q]).difference(RB)), key=lambda g: g.area).simplify(1).exterior.coords)[:-1]      # 길 위로 포장이 덮이지 않게
    edit('FILL_ZONES', zone, [f'  {{ name: "서울역앞 {i + 1}", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(1).exterior.coords)[:-1]) + f'] }}, {TAG}' for i, g in enumerate(geoms(SITE, 60))] + [f'  {{ name: "서울역앞 채움 {n}", style: "office", floors: [{f0}, {f1}], pts: [' + ', '.join(pr(q) for q in fz(Q)) + f'] }}, {TAG}' for n, f0, f1, Q in FILL])
    wk = {tuple(r1(v) for p in (a, b) for v in p) for W in WR for a, b in zip(W, W[1:])}; fen = lambda l: None if TAG in l or ((q := re.search(r'a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)) and q.groups() in wk) else l
    edit('FENCES', fen, [f'  {{ a: {pr(a)}, b: {pr(b)}, type: "hanyang_wall", innerSide: {sd} }}, {TAG}' for W, sd in zip(WR, (1, 1)) for a, b in zip(W, W[1:])])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T if not no.contains(Point(t[:2]))]; print('나무', len(T), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)

# 왕십리자이 땅 높이 자료(wxi_ground_data.js)와 도로·장소를 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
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
C_ = 2; zone = unary_union([r.line.buffer(r.w / 2 + r.sw + r.fall + 18) for r in ROADS] + [ZB.buffer(6)]); b = zone.bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3
ox_, oz_ = np.meshgrid(gx + C_ * np.arange(nc), gz + C_ * np.arange(nr)); O, W = [a.reshape(nr, nc) for a in road_ow(ox_.ravel(), oz_.ravel())]; O = np.where(minimum_filter(-W, 5) < -.001, O, 0)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
def ground_at(x, z): return lowat(x, z) if shapely.contains_xy(SITE.buffer(-3.2), x, z) else float(outer(x, z)[0])
if __name__ == '__main__':
    rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
    o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rings[0], rings=rings[1:])
    s = '// 왕십리자이 땅 높이 (tools/make_wxi/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 단지 안 I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길과 금호베스트빌·스위첸·어울림소공원 터(raw 2) O=높이, W=비중. edge: 단지 둘레\nexport const WXI_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'wxi_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [왕십리자이]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
        print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
    cv = lambda k: f', curve: {pr(k)}' if k else ''; rd = []; NODE = {A: 1, J0: 1, CN: 1, HN_: 0, VN: 0, BSN: 0, SWJ: 0, XJ: 0, W31: 0}      # 1 = 횡단보도를 두는 마디
    for a, b_, k in () if '난계로를 샛길 앞에서 나눔' in s else (NGa, NGb): rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: 25{cv(k)}, sidewalk: 10, lanes: 6 }}, {tag} 난계로를 정문 앞에서 나눔')
    for r in ROADS:
        for i, (a, b_, k) in enumerate(r.segs):
            f = ''.join('' if (NODE.get(tuple(p)) and (r in (NB, M7) or tuple(p) == CN)) else f', crosswalk{e}: false' for e, p in zip('AB', (a, b_))) + ', signalA: false, signalB: false'
            rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}{cv(k)}, sidewalk: {r.sw:g}, {r.ex}lanes: {r.lanes}{f} }}, {tag} {r.name}')
    for a, b_, k in cut((A, (404., -1020.5), (363., -1025.)), SWJ)[1:]: rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: 15{cv(k)}, sidewalk: 5, lanes: 2, signalA: false, signalB: false }}, {tag} 무학봉길 동(스위첸 앞에서 나눔)')
    q = next(tuple(p) for p in (LANES['GATEL'][0].interpolate(t).coords[0] for t in np.arange(0, 60, .5)) if SITE.buffer(-2).contains(Point(p))); rd.append(f'  {{ a: {pr(GN)}, b: {pr(q)}, width: 15, townGate: true }}, {tag} 정문'); GI = q
    drop = ['a: [341, -1000], b: [404, -1020.5]', 'a: [109.7, -1164.5], b: ', 'a: [203.1, -1014.7], b: ', 'a: [196, -924.5], b: [206.5', 'a: [7.8, -1302.8], b: [77.4', 'a: [77.4, -1280.2], b: ', 'a: [221.8, -1330.6], b: ', 'a: [365.1, -1332.7], b: ', 'a: [127.7, -1254.3], b: ', 'a: [-54.1, -1005.7], b: [-17, -1194.5]']
    edit('ROAD_SEGMENTS', lambda l: None if tag in l or any(k in l for k in drop) else l, rd)
    pl = lambda i, name, g, x, z, y, sc=S, ty='아파트', ex='', rot=0: f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(x)}, z: {r1(z)}, y: {round(y - ground_at(round(x, 1), round(z, 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: {rot:g}, scaleRatio: {round(sc, 4):g}, terrain: "baked" }}, {tag}'
    ID0 = 2930; add = [pl(ID0 + i, f'왕십리자이 {k}동', 'place_왕십리자이' + k, *PL[k], PADH[k] + .02, SCY, rot=ROT[k]) for i, k in enumerate(sorted(PL))]
    add += [pl(ID0 + 7, '왕십리자이', 'place_왕십리자이단지', OX, OZ, 0, ex='noLabel: true, '), pl(ID0 + 8, '왕십리자이 간판', 'place_왕십리자이간판', OX, OZ, 0, ty='기타', ex='noLabel: true, '), pl(ID0 + 9, '왕십리자이 정문', 'place_왕십리자이정문', *GATE[0], GATE[1] - .1, S * .98, ty='기타', ex='noLabel: true, ', rot=-88), pl(522, '왕도교회', 'place_왕도교회', CH['x'], CH['z'], CH['y'], CH['sc'], ty='교회', rot=CH.get('rot', 0))]
    ids = {re.search(r'id: (\d+)', l)[1] for l in add} - {'522'}
    for l in s.split(nl):
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if q and q[1] in ids and tag not in l: raise SystemExit('번호 겹침: ' + l[:120])
    BUS = {434: D(1205, 742), 1810: None, 1812: None}     # 버스정류장 자리(보도 위)
    def pf(l):
        if tag in l or 'models/place_왕십리자이_0' in l: return None
        q = re.match(r'\s*\{ id: (\d+),', l)
        if q and q[1] == '522': return None
        if q and int(q[1]) in MV: x, z = MV[int(q[1])]; l = re.sub(r'x: [-\d.]+, z: [-\d.]+', f'x: {x:g}, z: {z:g}', l, count=1)
        return l
    MV = {1812: R1(D(1432, 432))}
    edit('PLACES', pf, add)
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "{n}", style: "empty", pts: [' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(.8).exterior.coords)[:-1]) + f'] }}, {tag}' for n, g in (('왕십리자이', SITE), ('금호베스트빌·스위첸·어울림소공원 터', ZB))])
    hole = unary_union([r.buf(1.5) for r in ROADS] + [KEEP[1][0].buffer(15), KEEP[2][0].buffer(13)] + [g.buffer(1) for n, g, _ in PADG if n != '어울림소공원']); GR = [('어울림소공원', G_((1555, 770), (1700, 768), (1692, 800), (1676, 850), (1690, 905), (1655, 925), (1590, 900), (1520, 860), (1480, 815), (1552, 835))), ('무학봉 비탈', G_((1705, 715), (1722, 690), (1800, 632), (1850, 612), (1920, 590), (1862, 690), (1862, 780), (1840, 785), (1838, 768), (1700, 766)))]; pk = [(2945 + i, n, max(geoms(g.difference(hole)), key=lambda q: q.area)) for i, (n, g) in enumerate(GR)]
    pk.append((2947, '왕십리자이 상가 모서리', Polygon([(30.5, -1300.3), (33.7, -1296), (34.7, -1288.6), (25.1, -1291.9), (22.7, -1296), (23.8, -1300.4)])))
    ring = lambda g: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(.6).exterior.coords)[:-1]) + ']'
    edit('PARKS', lambda l: None if tag in l else l, [f'  {{ id: {i}, name: "{n}", fine: true, pts: {ring(g)} }}, {tag}' for i, n, g in pk]); edit('GROUND_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "{n} 터", kind: "dirt", pts: {ring(max(geoms(g.difference(unary_union([r.buf(.5) for r in ROADS]))), key=lambda q: q.area))} }}, {tag}' for n, g, _ in PADG if n != '어울림소공원'])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS] + [g for _, g, _ in PADG]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    # 차 길(town_lanes.js): 정문 → 회차로 한 바퀴 → 101동 주차장, 회차로 → 붉은 내리막길 → 아래 마당 주차장
    cu = lambda L, a, b: [tuple(p) for p in substring(L, L.project(Point(a)), L.project(Point(b))).simplify(.25).coords]
    rr = (RO + RI_) / 2; on = lambda t: (RC[0] + rr * cos(t), RC[1] + rr * sin(t)); an = lambda p: atan2(p[1] - RC[1], p[0] - RC[0]); g0, n0, d0 = an(D(1345, 764)), an(D(1395, 722)), an(D(1393, 780)); arcp = lambda t0, t1, n=9: [on(t0 + (t1 - t0) * i / n) for i in range(n + 1)]
    n1 = n0 if n0 > g0 - 2 * pi else n0; n1 = n0 + (0 if n0 < g0 else -2 * pi) if abs(n0 - g0) > pi else n0; J1 = on(g0); Jn = on(n0); Jd = on(d0); w_ = lambda a, b: (a, a + ((b - a + pi) % (2 * pi) - pi))
    GL, NLn, RL, RM = [LANES[k][0] for k in ('GATEL', 'NL', 'RED', 'RAMP')]
    ln = [cu(GL, GI, D(1338, 767)) + [J1], arcp(*w_(g0, d0), 8), arcp(*w_(d0, n0), 8), arcp(*w_(n0, g0), 10), [Jn] + cu(NLn, D(1397, 712), D(1414, 546)), [Jd] + cu(RL, D(1399, 786), D(1452, 1006)) + cu(RM, D(1448, 1010), D(1404, 1039))]
    for i, j, p in ((1, 0, J1), (2, 0, Jd), (3, 0, Jn), (1, -1, Jd), (2, -1, Jn), (3, -1, J1)): ln[i][j] = p
    t = open(ROOT + 'town_lanes.js', encoding='utf8').read(); t = '\n'.join(l for l in t.split('\n') if 'town: "wxi"' not in l); k = t.rindex('];'); t = t[:k] + ''.join('  { town: "wxi", pts: [' + ', '.join(pr(p) for p in q) + '] },\n' for q in ln) + t[k:]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8').write(t)

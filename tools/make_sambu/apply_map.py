# 서울숲삼부 블록 땅 높이 자료(sambu_ground_data.js)와 도로·지형·장소·공원을 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
import gzip, base64, sys
from ground import *; from ground import _cap
from scipy.ndimage import minimum_filter
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = ALLP.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(ALLP, px_, pz_)
FL = np.zeros(px_.shape); m = shapely.contains_xy(ALLP.buffer(6), px_, pz_); FL[m] = gha(px_[m], pz_[m])
OT = np.full(px_.shape, -99.); OT[BF] = outer(px_[BF], pz_[BF]) + .45; IN_ = ALLP.buffer(-3.2); BM = shapely.contains_xy(IN_, px_, pz_) | (BF & (OT > FL - .6))
LO = minimum_filter(np.where(BF, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
lowat = lambda x, z: float(LO[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))])
def ground_at(x, z): return lowat(x, z) if shapely.contains_xy(IN_, x, z) else float(outer(x, z)[0])
rg = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in SITES]
o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=rg[0], rings=rg[1:])
o['holes'] = [[[round(float(v), 1) for v in p] for p in list(h.exterior.coords)[:-1]] for _, h in HOLES]
s = '// 서울숲삼부·왕십리역 광장·행당마을마당 땅 높이 (tools/make_sambu/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. edge: 단지 블록 둘레, rings: 북쪽 광장\nexport const SAMBU_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'sambu_ground_data.js', 'w', encoding='utf8').write(s); print('땅 자료 KB', len(s) // 1024)
VER = '20270134a'; h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'SAMBU_GROUND' not in h: h = h.replace('import { GEUMBUK_GROUND as B }', f'import {{ SAMBU_GROUND }} from "./sambu_ground_data.js?v={VER}"; // 서울숲삼부 단지·왕십리역 광장·행당마을마당\nimport {{ GEUMBUK_GROUND as B }}', 1); i = h.index(']];', h.index('const INNER_DATA')); h = h[:i] + '], ["서울숲삼부", SAMBU_GROUND' + h[i:]; open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [서울숲삼부]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
cv = lambda k: f', curve: {pr(k)}' if k else ''; rd = []; cross = {tuple(R1(J)), tuple(R1(PZ)), tuple(R1(G0)), tuple(R1(KN)), tuple(R1(JN)), tuple(R1(P0))}; sig = {tuple(R1(J)), tuple(R1(PZ)), tuple(R1(KN)), tuple(R1(JN))}
for r in ALLR:
    for a, b_, k in r.segs:
        cw = lambda p: tuple(R1(p)) in cross and not (r is RW2 and True) and not (r.name.startswith('왕십리광장로 2') and tuple(R1(p)) != tuple(R1(PZ))); f = ''.join('' if cw(p) else f', crosswalk{e}: false' for e, p in zip('AB', (a, b_))) + ''.join('' if tuple(R1(p)) in sig else f', signal{e}: false' for e, p in zip('AB', (a, b_)))
        rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}{cv(k)}, sidewalk: {r.sw:g}, {r.ex}lanes: {r.lanes}{f} }}, {tag} {r.name}')
EB = (2085.5, -616.8); hb = round(n1(*EB) + 7, 2); print('철길 건너 다리', TOP, '→', hb, '철길 땅', round(n1(2062, -627), 2))
rd.append(f'  {{ a: {pr(JN)}, b: {pr(AB)}, width: 30, sidewalk: 6, lanes: 6, crosswalkB: false, signalA: false, signalB: false }}, {tag} 철길 앞')
rd.append(f'  {{ a: {pr(AB)}, b: {pr(EB)}, width: 30, sidewalk: 6, lanes: 6, elevA: 1, elevB: 1, deckA: {TOP}, deckB: {hb}, railing: true, noPier: true, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }}, {tag} 철길 위 고가')
GI = (1784.5, -855.0); rd.append(f'  {{ a: {pr(G0)}, b: {pr(GI)}, width: 15, townGate: true }}, {tag} 서울숲삼부 정문')
rd += [f'  {{ a: [1640.1, -735.8], b: {pr(KN)}, width: 20, sidewalk: 10, lanes: 4 }}, {tag} 고산자로10길 쪽', f'  {{ a: [1241.6, -1212.7], b: {pr(W5)}, width: 13, sidewalk: 4, lanes: 2 }}, {tag} 고산자로 옆길로', f'  {{ a: {pr(PZ)}, b: [1854.3, -1271.3], width: 24, sidewalk: 3, lanes: 5 }}, {tag} 왕십리광장로 북', f'  {{ a: [1854.3, -1271.3], b: [1869.8, -1408.9], width: 24, sidewalk: 3, lanes: 5 }}, {tag} 왕십리광장로 북']
# 굴·고가 램프: 상판 높이를 직접 정한 길(tunnel: 높이가 다른 길과 마디를 잇지 않는다)
def under(a, b, h0, h1, w, k=None, sw=0, ln=2, ow='', nm=''): return f'  {{ a: {pr(a)}, b: {pr(b)}, width: {w:g}{cv(k)}, sidewalk: {sw:g}, {ow}lanes: {ln}, elevA: 1, elevB: 1, deckA: {round(h0, 2):g}, deckB: {round(h1, 2):g}, tunnel: true, noPier: true, noWall: "LR", noLamp: true, crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }}, {tag} {nm}'
def flat(a, b, w, k=None, sw=0, ln=2, ow='', nm='', ex=''): return f'  {{ a: {pr(a)}, b: {pr(b)}, width: {w:g}{cv(k)}, sidewalk: {sw:g}, {ow}lanes: {ln}, {ex}crosswalkA: false, crosswalkB: false, signalA: false, signalB: false }}, {tag} {nm}'
U1, U2 = UN['남서쪽'], UN['북동쪽']; SG_ = '성동지하차도'
rd += [flat(SW0, A1, 14.4, sw=0, ln=4, nm=SG_ + ' 들머리'), under(A1, M1, U1['h0'], U1['h1'], 14.4, sw=1, ln=4, nm=SG_), under(M1, M2, U1['h1'], U2['h1'], 14.4, J, 1, 4, nm=SG_ + ' 굴'), under(M2, A2, U2['h1'], U2['h0'], 14.4, sw=1, ln=4, nm=SG_), flat(A2, NE0, 14.4, ln=4, nm=SG_ + ' 들머리')]
rd += [f'  {{ a: {pr(a)}, b: {pr(b)}, width: 5, kind: "walk" }}, {tag} 고산자로 보도' for a, b in SWALK]
_hs = chain([tuple(HP - HPU * 3), tuple(HP + HPU * 13), (2010, -711.5), (2036, -721), (2054, -727), EN]); _d = [0] + [min(HDT.project(Point(g[1])), HDT.length) for g in _hs]; rd += [under(a, b, HDH(_d[i]), HDH(_d[i + 1]), 9, k, .9, nm='행당지하차도') for i, (a, b, k) in enumerate(_hs)]
for r, J_ in ((NRP, NRJ), (SRP, SRJ)): rd += [(flat(a, b, 5, k, ln=1, ow='oneway: 1, ', nm=r.name) if max(J_[i][1], J_[i + 1][1]) <= STN + .01 else under(a, b, J_[i][1], J_[i + 1][1], 5, k, ln=1, ow='oneway: 1, ', nm=r.name)) for i, (a, b, k) in enumerate(r.segs)]
rd += [under(KP, (1967, -988), FLY, FLY, 8, nm='주차장 2층 입구')] + [flat(a, b, 8, k, nm='남측 주차장 들어가는 길') for a, b, k in BRP] + [under(a, b, h0, h1, 8, nm='남측 주차장 지하') for a, b, h0, h1 in BRI]
rd += [under(b - u * 3, b + u * 24, h1 + 3 * (h0 - h1) / L, h1, 8, nm=f'서울숲삼부 지하주차장 {k}') for k, (a, b, u, L, w, h0, h1) in RH.items()]
OLD = '''1413.7,-1006.5>1452,-1047.6 1452,-1047.6>1544.8,-1147.2 1544.8,-1147.2>1616.1,-1153.2 1616.1,-1153.2>1744.6,-1164.1 1744.6,-1164.1>1870,-1174.7 1870,-1174.7>1854.3,-1271.3 1854.3,-1271.3>1869.8,-1408.9 1602.4,-1322.9>1544.8,-1147.2 1870,-1174.7>1882.1,-1121.9 1882.1,-1121.9>1908,-1078.7 1908,-1078.7>1923.3,-1042.7 1923.3,-1042.7>1932.3,-987.1 1932.3,-987.1>1936.6,-960.7
1544.8,-1147.2>1576.3,-1102.6 1576.3,-1102.6>1767.6,-831.8 1767.6,-831.8>1781.7,-814.8 1893.7,-716>1958.2,-680.1 1958.2,-680.1>2014.3,-650.3 2014.3,-650.3>2085.5,-616.8 1936.6,-960.7>1985.2,-851.9 1985.2,-851.9>2011.5,-726.5 2011.5,-726.5>2023.1,-634.8 2023.1,-634.8>2047.9,-438.4 1576.3,-1102.6>1616.1,-1153.2 1640.1,-735.8>1781.7,-814.8 1781.7,-814.8>1893.7,-716 1241.6,-1212.7>1452,-1047.6'''.split()
OLD = {tuple(tuple(float(v) for v in p.split(',')) for p in q.split('>')) for q in OLD}; NEW = {tuple(tuple(float(v) for v in re.search(k + r': \[([-\d.]+), ([-\d.]+)\]', l).groups()) for k in 'ab') for l in rd}; hit = 0      # 지도 편집기가 뒤 설명을 지워도 좌표로 옛 줄을 찾는다
def rf(l):
    global hit; q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if tag in l: return None
    if q: k = tuple(float(v) for v in q.groups()); k = (k[:2], k[2:]); x = (k in OLD or k[::-1] in OLD or k in NEW); hit += x; return None if x else l
    return l
edit('ROAD_SEGMENTS', rf, rd); print('지운 옛 도로', hit, '/', len(OLD))
NM = '|'.join(('왕십리광장로 터', '왕십리로 오르막', '왕십리광장로 오르막', '왕십리로 남쪽 내리막', '왕십리로 철길 앞 교차로', '성동지하차도', '행당지하차도 동쪽'))
edit('TERRAIN_SHAPES', lambda l: None if tag in l or re.search(rf'name: "(?:{NM})', l) else l, ['  { name: "%s", %spts: [%s] }, %s' % (n, f'edgeWalls: "{e}", ' if e else 'walls: false, ' if n.startswith('성동지하차도') else '', ', '.join(f'[{r1(p[0])}, {r1(p[1])}, {p[2]:g}]' for p in P), tag) for n, P, e in SHAPES])
def pl(i, name, g, x, z, y, sc=S, ty='아파트', ex='', rot=0): return f'  {{ id: {i}, name: "{name}", floors: 1, type: "{ty}", x: {r1(x)}, z: {r1(z)}, y: {round(y - ground_at(round(x, 1), round(z, 1)), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: {rot:g}, scaleRatio: {round(sc, 4):g}, terrain: "baked" }}, {tag}'
IDS = {'101': 529, '102': 530, '103': 531, '104': 532, '105': 533, '107': 534, '106': 535, '스시도쿠': 528, '블루라군': 536, '서울숲삼부상가': 537}
add = [pl(IDS[k], f'서울숲삼부 {k}동', f'place_서울숲삼부{k}', x, z, HB[k] + .03, sc, rot=r) for k, (x, z, r, sc) in APT.items()] + [pl(IDS[k], {'서울숲삼부상가': '서울숲삼부상가'}.get(k, k), f'place_{k}', x, z, HB[k] + .03, sc, ty='상가' if k == '서울숲삼부상가' else '식당', rot=r) for k, (x, z, r, sc) in SHP.items()]
add += [pl(3020, '서울숲삼부 단지', 'place_서울숲삼부단지', OX, OZ, 0, ex='noLabel: true, '), pl(3021, '왕십리로 상가', 'place_왕십리로상가', OX, OZ, 0, ty='상가', ex='noLabel: true, '), pl(3022, '왕십리로 상가 간판', 'place_왕십리로상가간판', OX, OZ, 0, ty='기타', ex='noLabel: true, ')]; ids = {re.search(r'id: (\d+)', l)[1] for l in add}
STOP = {407: (RG1, -1), 408: (RG1, -1), 1264: (RG1, -1), 1704: (RG1, 1), 1265: (RG2, -1), 1266: (RW1, 1), 1267: (RW1, -1), 1268: (RW3, 1), 1269: (RW3, -1), 1270: (RS, 1), 1271: (RS, -1)}      # 버스정류장: 길, 왼쪽(+1)/오른쪽(−1) 보도 위
def stop(i, x, z):
    r, sg = STOP[i]; d = r.line.project(Point(x, z)); d = r.line.project(Point(1873, -1148)) if i == 1265 else d; a, b = r.line.interpolate(d - .5), r.line.interpolate(d + .5); u = np.array((b.x - a.x, b.y - a.y)); u /= np.hypot(*u); c = np.array(r.line.interpolate(d).coords[0]); w = r.w / 2 + min(3.2, r.sw * .5); cs = [c + np.array((u[1], -u[0])) * w * t for t in (1, -1)]; return R1(min(cs, key=lambda p: dist(p, (x, z))) if i != 1265 else min(cs, key=lambda p: p[0]))
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if tag in l or not q: return None if tag in l else l
    i = int(q[1])
    if q[1] in ids:
        if i >= 3000 and '삼부' not in l and '왕십리로상가' not in l: raise SystemExit('번호 겹침: ' + l[:120])
        return None
    if i in STOP: v = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); x, z = stop(i, float(v[1]), float(v[2])); return l[:v.start()] + f'x: {x:g}, z: {z:g}' + l[v.end():]
    return l
edit('PLACES', pf, add); ring = lambda g, t=.6: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
fz = [('서울숲삼부 블록', SITE), ('왕십리역 북쪽 광장', NPL), ('왕십리광장로 갈림길', Polygon([(1899, -1078), (1916, -1079), (1932, -1044), (1943, -976), (1958, -976), (1992, -858), (2036, -704), (2041, -655), (2024, -628), (1978, -640), (1950, -668), (1990, -712), (1960, -850), (1930, -930), (1908, -1010)]))]
fz.append(('행당지하차도 동쪽 입구', Polygon([(2062, -775), (2086, -775), (2094, -738), (2098, -712), (2100, -690), (2072, -690), (2063, -712)])))
edit('FILL_ZONES', lambda l: None if tag in l or re.search('"(?:' + '|'.join(n for n, _ in fz) + ')"', l) else l, [f'  {{ name: "{n}", style: "empty", pts: {ring(g, .8)} }}, {tag}' for n, g in fz])
big = lambda g: max(geoms(g.buffer(-.8).buffer(.8)), key=lambda q: q.area); bl = unary_union([g.buffer(2) for g in (*SF.values(), *STF.values())]); sq = big(SITE.difference(unary_union([COMP.buffer(1), STRIP.buffer(1), bl])).intersection(Polygon([(1580, -1170), (1890, -1170), (1905, -1075), (1897, -1066), (1776, -1055), (1760, -1062), (1700, -1090), (1640, -1105), (1590, -1088)]))); md = big(SITE.difference(unary_union([COMP.buffer(1), IR.buffer(IRW / 2 + .5), _cap.buffer(1), STRIP.buffer(1)])).intersection(Polygon([(1785, -845), (1812, -834), (1862, -799), (1925, -758), (1984, -719), (1990, -690), (1880, -690), (1770, -800)])))
PK = [(3025, '왕십리역 광장', sq), (3026, '왕십리역 광장', NPL), (3027, '행당마을마당', md)]; edit('PARKS', lambda l: None if tag in l or re.search(r'id: (3025|3026|3027),', l) else l, [f'  {{ id: {i}, name: "{n}", noPaint: true, pts: {ring(g)} }}, {tag}' for i, n, g in PK]); print('공원', [(n, round(g.area)) for _, n, g in PK])
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([ALLP.buffer(1), fz[2][1]] + [r.buf() for r in ALLR]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# 단지 안 차 길: 정문 → 104동 앞 → 102·104동 사이 / 정문 → 107동 옆 → 106동 앞 / 정문 → 행당지하차도 앞길
IRq = [tuple(p) for p in substring(IR, 8, IR.length - 12).simplify(.3).coords]; IRq[-1] = tuple(HP - HPU * 3); GA, GB = RH['A'], RH['B']; N1, N2, N3 = (1801.8, -900), (1800, -918), (1777.4, -983.5)
ln = [[GI, (1794, -866), (1801, -884), N1], [N1, (1801.6, -908), N2], [N2, (1840, -917.5), (1884, -921)], [N2, (1796, -929), (1784, -941), (1777.5, -953), (1778, -972), N3], [N3, (1776.5, -1000), (1774, -1024), (1766, -1034), (1752, -1026), (1736, -1022)], [(1736, -1022), (1716, -1034), (1700, -1052), (1686, -1070)], [GI, (1784.5, -848), (1788.5, -841.5)] + IRq[1:],
      [N1, tuple(GB[0]), tuple(GB[1] - GB[2] * 3)], [N3, tuple(GA[0]), tuple(GA[1] - GA[2] * 3)]]
t = open(ROOT + 'town_lanes.js', encoding='utf8').read(); t = '\n'.join(l for l in t.split('\n') if 'town: "sambu"' not in l); k = t.rindex('];'); t = t[:k] + ''.join('  { town: "sambu", pts: [' + ', '.join(pr(p) for p in q) + '] },\n' for q in ln) + t[k:]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8').write(t)
if len(sys.argv) > 1:                                    # 버전 올리기: python3 apply_map.py 20270134a
    v = sys.argv[1]; F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js', 'hanjin_ground.js')}; F['index.html'] = re.sub(r'((?:neighborhood3d\.js)\?v=)\w+', r'\g<1>' + v, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|town_lanes|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + v, F['neighborhood3d.js']); F['hanjin_ground.js'] = re.sub(r'(sambu_ground_data\.js\?v=)\w+', r'\g<1>' + v, F['hanjin_ground.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

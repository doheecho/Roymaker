"""map_data.js에 경복궁 자리를 넣는다(여러 번 돌려도 된다). 표시: 줄 끝 주석 [경복궁]"""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import layout as Y
from ground import base, stream_line
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../map_data.js'); TAG = '// [경복궁]'
r1 = lambda v: round(v, 1) + 0.0; pt = lambda p, h=None: '[' + ', '.join(f'{v:g}' for v in (r1(p[0]), r1(p[1])) + ((round(h, 2),) if h is not None else ())) + ']'
L = open(F, encoding='utf8').read().split('\n')
def section(name):
    a = next(i for i, l in enumerate(L) if l.startswith(f'export const {name} = [')); b = next(i for i in range(a, len(L)) if L[i].startswith('];')); return a, b
def drop(name, f):
    a, b = section(name); L[a + 1:b] = [l for l in L[a + 1:b] if not f(l)]
def add(name, rows): a, b = section(name); L[b:b] = rows

# ── 장소 ──
ids = {int(m[1]) for l in L for m in [re.match(r'\s*\{ id: (\d+),', l)] if m}; old = {}
for l in L:
    m = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if m and TAG in l: old[m[2]] = int(m[1])
free = iter(i for i in range(700, 2000) if i not in ids or i in old.values()); used = set(old.values())
def nid(n):
    if n in old: return old[n]
    while True:
        i = next(free)
        if i not in used: used.add(i); return i
rows = {}
def place(i, name, x, z, model=None, rot=None, extra='', note='', sr=None):
    s = f'  {{ id: {i}, name: "{name}", floors: 3, type: "", x: {r1(x):g}, z: {r1(z):g}'
    if model: s += f', model: "models/{model}.glb", rotationDeg: {round(rot, 2):g}, scaleRatio: {sr or Y.S:g}'
    rows[i] = s + extra + ' }, ' + TAG + note
def mdl(n, f): return ('valued/' if f else '') + f'place_경복궁_{Y.SWAP.get(n, n)}'
REACH = {'사정문': 6, '양의문': 6, '사정문행각': 3, '근정문행각우': 5, '흥례문동행각': 4, '흥례문서행각': 4, '사정전동행각': 4}      # 긴 행각의 쪽문은 문 앞뒤 몇 m만 통로로 친다
dr = lambda n: f', doorReach: {REACH[n]}' if n in REACH else ''
for n, i, x, z, a, f, *k in Y.B: place(i or nid(n), n, *Y.L2R(x, z), mdl(n, f), a - Y.AX, dr(n), sr=k and round(k[0], 3) or None)
for n, i, x, z, a, f in Y.BR: place(i or nid(n), n, x, z, mdl(n, f), a, ', doorsOpen: true' if n == '영추문' else '', ' 문짝이 열린 채로 내보내진 모델' if n == '영추문' else '')
for i, (n, x, z) in Y.LABEL_ONLY.items(): place(i, n, *Y.L2R(x, z), note=' 이름표만(같은 행각 모델이 이미 서 있다)')
bk = ', terrain: "baked"'; nl = ', noLabel: true, noBox: true' + bk
for i, (n, f, x, z, a, sr, h) in Y.HG.items():
    q = Y.L2R(x, z); place(i, n, *q, mdl(f, ''), a - Y.AX, f', y: {h - Y.pad(x, z):g}, noBox: true' + bk + dr(f), sr=sr)
for n, (x, z, a) in Y.NEW.items(): place(nid(n), n, *Y.L2R(x, z), 'place_경복궁_' + n, a - Y.AX, nl, ' tools/make_gyeongbok')
place(nid('품계석'), '품계석', *Y.L2R(1.2, 100), 'place_경복궁_품계석', -Y.AX, nl)
q = Y.L2R(*Y.GF_C); place(601, '경회루', *q, 'place_경복궁_경회루', -Y.AX, note=' 배율은 경회루바닥면 난간 안에 들어가게 맞춤', sr=1.5)
place(nid('경회루바닥면'), '경회루바닥면', *Y.L2R(*Y.GF_O), 'place_경복궁_경회루바닥면', -Y.AX, f', y: {Y.GF_Y - Y.H_BED:.2f}' + nl, sr=Y.GF_S)
gc = Y.L2R(1.0, (Y.GEUM[2] + Y.GEUM[3]) / 2); gy = f', y: {Y.H_GJM - Y.H_GEUM:g}'
place(nid('영제교'), '영제교', *gc, 'place_경복궁_영제교', -Y.AX, f', y: {Y.H_GJM - Y.H_GEUM + .1 - 2.7 * 1.56:.2f}' + bk, ' 모델 상판이 원점보다 2.7m 위라 그만큼 내렸다'); place(nid('금천'), '금천', *gc, 'place_경복궁_금천', -Y.AX, gy + nl)
place(nid('경회지'), '경회지', *Y.L2R(*Y.GF_C), 'place_경복궁_경회지', -Y.AX, nl); place(nid('향원지'), '향원지', *Y.HISLE[:2], 'place_경복궁_향원지', 0, nl)
place(nid('북쪽물길'), '북쪽물길', *Y.STREAM_O[:2], 'place_경복궁_북쪽물길', 0, f', y: {Y.STREAM_O[2] - base(*Y.STREAM_O[:2]):.2f}' + nl)
place(nid('향원정'), '향원정', *Y.HISLE[:2], 'place_경복궁_향원정', -Y.AX, note=' 섬 위(북쪽 계단이 취향교 쪽)')
kx, kz, ku, _, ky = Y.chwi(); place(nid('취향교'), '취향교', kx, kz, 'place_경복궁_취향교', math.degrees(math.atan2(*ku)), f', y: {ky - Y.HY_BED:.2f}' + bk, ' 돌 교대가 있는 +Z 끝이 북쪽 물가')
import sites as ST
for n, (o_, _) in ST.DAM.items(): place(nid(n), n, *Y.L2R(*o_), 'place_경복궁_' + n, -Y.AX, (', doorReach: 1.3' if n == '동궁담' else '') + nl, ' tools/make_gyeongbok')
q = 13.9 * 1.56; place(nid('취향교문'), '취향교문', kx + ku[0] * q, kz + ku[1] * q, 'place_경복궁_취향교문', math.degrees(math.atan2(*ku)), ', doorReach: 1.4' + nl, ' 북쪽 끝 일각문과 목책(통로가 다리 위까지 가면 물에 빠진다)')
for n, (pad, rings) in ST.SITES.items():
    P = pad or [q for r in rings for q in r]; c = (sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)); place(nid('터 ' + n) if ('터 ' + n) in old else nid(n + ' 터'), n + ' 터', *Y.L2R(*c), f'place_경복궁_터_{n.replace(chr(183), "")}', -Y.AX, ', noBox: true' + bk, ' 기단 윤곽만(건물 GLB가 오면 바꾼다)')
place(nid('경복궁 주차장'), '경복궁 주차장', *Y.L2R(*ST.PARK_O), 'place_경복궁_주차장', -Y.AX, ', noBox: true' + bk)
for n, P in ST.MUSEUM.items(): place(nid(n), n, *Y.L2R(sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P)), note=' 자리만(회색 바닥). 나중에 GLB를 넣는다')
gone = set(rows) | {621}; a, b = section('PLACES'); keep = [l for l in L[a + 1:b] if not ((m := re.match(r'\s*\{ id: (\d+),', l)) and (int(m[1]) in gone or TAG in l))]
L[a + 1:b] = keep + [rows[k] for k in sorted(rows)]
for i, l in enumerate(L):
    if re.match(r'\s*\{ id: 605, name: "경회루"', l): L[i] = l.replace('name: "경회루"', 'name: "국립현대미술관"')

# ── 성곽 ── 문 성벽 끝(모델 m) → raw
GX = {'광화문': ((-75.8, -1.6), (75.8, -1.6)), '건춘문': ((-2, 20.7), (-2, -20.7)), '영추문': ((-17.9, 2.5), (17.9, 2.5)), '신무문': ((19.1, 2.6), (-17.5, 2.6))}
GP = {n: (*Y.L2R(x, z), a - Y.AX) for n, i, x, z, a, f, *_ in Y.B}; GP.update({n: (x, z, a) for n, i, x, z, a, f in Y.BR})
def gate_end(k):
    n, s = k[:3], k[3]; x, z, a = GP[n]; u, v = GX[n]['WE'.find(s) if s in 'WE' else 'NS'.find(s)]; c, q = math.cos(math.radians(a)), math.sin(math.radians(a)); return (x + Y.S * (c * u + q * v), z + Y.S * (-q * u + c * v))
roads = []; curbs = []     # (길 가운데 선, 보도 바깥까지) · (길 가운데 선, 차도 가장자리까지)
a, b = section('ROAD_SEGMENTS')
for l in L[a + 1:b]:
    m = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\], width: ([\d.]+)', l)
    if not m or 'palace' in l: continue
    A, B, w = (float(m[1]), float(m[2])), (float(m[3]), float(m[4])), float(m[5]); c = re.search(r'curve: \[([-\d.]+), ([-\d.]+)\]', l); C = (float(c[1]), float(c[2])) if c else ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
    if max(A[0], B[0]) < -7100 or min(A[0], B[0]) > -5950 or min(A[1], B[1]) > -3500 or max(A[1], B[1]) < -5250: continue
    sw = re.search(r'sidewalk: ([\d.]+)', l); roads.append(([tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * q + t * t * r for p, q, r in zip(A, C, B)) for t in [k / 60 for k in range(61)]], w / 2 + (float(sw[1]) if sw else 5)))
    if '"walk"' not in l: curbs.append((roads[-1][0], w / 2, roads[-1][1]))
CEN = (-6530, -4380); moved = 0
def push(p):      # 보도에 걸리는 점은 궁 안쪽으로 민다
    global moved
    for _ in range(40):
        bad = None
        for P, w in roads:
            d, q = min((math.dist(p, q), q) for q in P)
            if d < w + 3.4: bad = (w + 3.4 - d, q)
        if not bad: return p
        d, q = bad; l = math.dist(p, q) or 1; s = 1 if (p[0] - q[0]) * (CEN[0] - q[0]) + (p[1] - q[1]) * (CEN[1] - q[1]) > 0 else -1; p = (p[0] + s * (p[0] - q[0]) / l * min(d, 1) , p[1] + s * (p[1] - q[1]) / l * min(d, 1)); moved = max(moved, bad[0])
    return p
W = []
for w in Y.WALLS:
    P = [gate_end(q) if isinstance(q, str) else push(q) for q in w]
    for p, q in zip(P, P[1:]): W.append(f'  {{ a: {pt(p)}, b: {pt(q)}, type: "gyeongbok_wall" }}, {TAG}')
drop('FENCES', lambda l: 'gyeongbok_wall' in l); add('FENCES', W); print('성곽', len(W), '토막, 보도 때문에 민 거리 최대', round(moved, 1))

# ── 어도·바닥 ──
drop('ROAD_SEGMENTS', lambda l: 'kind: "palace"' in l)
add('ROAD_SEGMENTS', [f'  {{ a: {pt(Y.L2R(1.1, z0))}, b: {pt(Y.L2R(1.1, z1))}, width: 12.4, kind: "palace" }}, {TAG}' for z0, z1 in ((444, 291), (265, 230.5), (212.5, 155.5), (129.5, 59))])
rect = lambda x0, x1, z0, z1: '[' + ', '.join(pt(Y.L2R(*p)) for p in ((x0, z1), (x1, z1), (x1, z0), (x0, z0))) + ']'
drop('GROUND_ZONES', lambda l: re.search('광화문 앞마당|흥례문 앞마당|근정전 조정|' + re.escape(TAG), l))
Z = [('광화문 안마당', 'dirt', -83, 88, 287, 451), ('흥례문 마당 남쪽', 'dirt', -75.5, 80.5, 232.5, 271.5), ('흥례문 마당 북쪽', 'dirt', -75.5, 80.5, 147, 210.5), ('근정전 조정(박석)', 'bakseok', -75.5, 81, -57, 134.5),
     ('사정전 마당', 'dirt', -70, 75.5, -117, -70.5), ('강녕전 마당', 'dirt', -70, 76, -197, -127), ('교태전 마당', 'dirt', -28, 34, -229, -212),
     ('자선당 마당', 'dirt', 108, 150, -78, -62), ('비현각 마당', 'dirt', 174, 210, -84, -66), ('동궁 남쪽 마당', 'dirt', 100, 210, -20, 60), ('자경전 마당', 'dirt', 110, 172, -290, -275), ('흥복전 마당', 'dirt', -34, 14, -352, -330), ('경회루 앞길', 'dirt', -260, -105, -106, -92), ('향원지 남쪽 길', 'dirt', -90, 20, -596, -590)]
add('GROUND_ZONES', [f'  {{ name: "{n}", kind: "{k}"{'' if k == 'bakseok' else ', noPaint: true'}, pts: {rect(*q)} }}, {TAG}' for n, k, *q in Z])

# ── 땅 높이 구역 ──
T = []
def shape(n, P, h=None, walls=None): T.append(f'  {{ name: "{n}"' + (f', h: {h:g}' if h is not None else '') + (', walls: false' if walls is False else '') + ', pts: [' + ', '.join(pt(p[:2], p[2] if len(p) > 2 else None) for p in P) + f'] }}, {TAG}')
def offs(P, d):       # 바깥으로 d
    n = len(P); ar = sum(P[i][0] * P[(i + 1) % n][1] - P[(i + 1) % n][0] * P[i][1] for i in range(n)); s = 1 if ar > 0 else -1; N = []
    for i in range(n): a, b = P[i], P[(i + 1) % n]; l = math.dist(a[:2], b[:2]) or 1; N.append(((b[1] - a[1]) / l * s, -(b[0] - a[0]) / l * s))
    o = []
    for i in range(n): m, q = N[i - 1], N[i]; k = max(.4, 1 + m[0] * q[0] + m[1] * q[1]); o.append((P[i][0] + (m[0] + q[0]) * d / k, P[i][1] + (m[1] + q[1]) * d / k))
    return o
def dens(P, st=45):
    o = []
    for a, b in zip(P, P[1:] + P[:1]):
        n = max(1, math.ceil(math.dist(a[:2], b[:2]) / st)); o += [tuple(p + (q - p) * i / n for p, q in zip(a, b)) for i in range(n)]
    return o
def skirt(n, P, d, skip=lambda p: False):     # 둘레 비탈: 안쪽 = 정한 높이, 바깥 = 원래 지형
    P = dens(P); O = offs(P, d)
    for i in range(len(P)):
        j = (i + 1) % len(P)
        if skip(P[i]) and skip(P[j]): continue
        shape(n + ' 둘레 비탈', [P[i], P[j], (*O[j], base(*O[j])), (*O[i], base(*O[i]))], walls=False)
for n, P, d in [(n + ' 터', p, 12) for n, (p, _) in ST.SITES.items() if p] + [(n, p, 16) for n, p in ST.MUSEUM.items()] + [('주차장', ST.PARK, 10)]:
    h = ST.level(P); hp = [(*Y.L2R(*q), h) for q in P]; skirt('경복궁 ' + n, hp, d); shape('경복궁 ' + n, [q[:2] for q in hp], h)
gx0, gx1 = -80, 82; zf = 551
# 광화문 앞 평지는 사직로 보도 안쪽까지, 거기서 차도 가장자리까지(보도 폭)는 원래 땅으로 내려가는 완만한 비탈.
# 평지가 차도까지 넘어가면 길바닥이 찢어지고, 보도 앞에서 뚝 끊으면 광장이 턱이 되어 못 올라간다.
def zend(x, k, add):
    z = 470
    while z < 600 and all(math.dist(Y.L2R(x, z), q) > c[k] + add for c in curbs for q in c[0]): z += .5
    return z
FX = [gx0 + (gx1 - gx0) * i / 18 for i in range(19)]; front = [(x, zend(x, 2, -.3)) for x in FX]; curb = [(x, zend(x, 1, 1.2)) for x in FX]; print('광화문 앞 평지 끝', [round(z) for _, z in front[::3]], [round(z) for _, z in curb[::3]])
add('GROUND_ZONES', [f'  {{ name: "광화문 앞 광장 둘레", kind: "dirt", pts: [' + ', '.join(pt(Y.L2R(*q)) for q in [(gx0, 472), *front, (gx1, 472)]) + f'] }}, {TAG}'])     # 광장 모델과 보도 사이 틈
lp = lambda x, z, h: (*Y.L2R(x, z), h)
block = [lp(gx0, front[0][1], Y.H_GATE), lp(gx0, 470, Y.H_GATE), lp(-97, 470, Y.H_GATE), lp(-97, 448, Y.H_GATE), lp(-97, 287, Y.H_HR), lp(-97, 143, Y.H_GJM), lp(-89, 143, Y.H_GJ), lp(-89, -66, Y.H_GJ), lp(-83, -66, Y.H_SJ), lp(-83, -121, Y.H_GN), lp(-83, -200, Y.H_GN), lp(-90, -200, Y.H_GT), lp(-90, -267, Y.H_GT), lp(60, -267, Y.H_GT), lp(60, -200, Y.H_GT), lp(89, -200, Y.H_GN), lp(89, -66, Y.H_SJ), lp(95, -66, Y.H_GJ), lp(95, 143, Y.H_GJ), lp(101, 143, Y.H_GJM), lp(101, 287, Y.H_HR), lp(101, 448, Y.H_GATE), lp(101, 470, Y.H_GATE), lp(gx1, 470, Y.H_GATE), lp(gx1, front[-1][1], Y.H_GATE)]
for n, P in (('경복궁 동궁', [lp(95.2, -5, Y.H_DG), lp(95.2, -116, Y.H_DG), lp(220, -116, Y.H_DG), lp(220, -5, Y.H_DG), lp(220, 60, Y.H_DS), lp(95.2, 60, Y.H_DS)]), ('경복궁 소주방', [lp(91.5, -133, Y.H_SO), lp(91.5, -187, Y.H_SO), lp(208, -187, Y.H_SO), lp(208, -133, Y.H_SO)]),
             ('경복궁 생물방', [lp(134, -188, Y.H_SM), lp(134, -233, Y.H_SM), lp(208, -233, Y.H_SM), lp(208, -188, Y.H_SM)]), ('경복궁 자경전', [lp(96, -260, Y.H_JG), lp(96, -348, Y.H_JG), lp(188, -348, Y.H_JG), lp(188, -260, Y.H_JG)])): skirt(n, P, 14)
skirt('경복궁 마당', block, 22, skip=lambda p: Y.R2L(*p[:2])[1] > min(front[0][1], front[-1][1]) - 1)
bank = offs(Y.POND, 9); bank[1] = (Y.L2R(-83, Y.R2L(*bank[1])[1])); bank[2] = Y.L2R(-83, Y.R2L(*bank[2])[1]); bankh = [(*p, Y.H_POND) for p in bank]
skirt('경복궁 경회지', bankh, 18, skip=lambda p: Y.R2L(*p[:2])[0] > -84)
shape('경복궁 경회지 둑', bank, Y.H_POND)
shape('경복궁 광화문 앞', [Y.L2R(*p) for p in ((-97, 448), (101, 448), (101, 470), (gx1, 470), *reversed(front), (gx0, 470), (-97, 470))], Y.H_GATE)
for (x0, z0), (x1, z1), (_, c0), (_, c1) in zip(front, front[1:], curb, curb[1:]):
    shape('경복궁 광화문 앞 비탈', [lp(x0, z0, Y.H_GATE), lp(x1, z1, Y.H_GATE), lp(x1, c1, base(*Y.L2R(x1, c1))), lp(x0, c0, base(*Y.L2R(x0, c0)))], walls=False)
for n, x0, x1, z0, z1, h in Y.PADS:
    if isinstance(h, tuple): shape(n, [lp(x0, z0, h[0]), lp(x1, z0, h[0]), lp(x1, z1, h[1]), lp(x0, z1, h[1])])
    else: shape(n, [Y.L2R(*p) for p in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))], h)
hx, hz, ha = Y.HB; hc, hs = math.cos(math.radians(ha)), math.sin(math.radians(ha)); HL = lambda u, v: (hx + hc * u + hs * v, hz - hs * u + hc * v)
hp = [(*Y.L2R(*HL(*q)), Y.H_HB) for q in ((-49, -50), (45, -50), (45, 50), (-49, 50))]; skirt('경복궁 흥복전', hp, 14); shape('경복궁 흥복전 마당', [q[:2] for q in hp], Y.H_HB)
shape('경복궁 연못 경회지 물', offs(Y.POND, .4), Y.H_BED); shape('경복궁 연못 경회루 섬', [Y.L2R(*p) for p in ((Y.GF_R[0], Y.GF_R[1]), (Y.GF_R[2], Y.GF_R[1]), (Y.GF_R[2], Y.GF_R[3]), (Y.GF_R[0], Y.GF_R[3]))], Y.H_ISLE)
g = Y.GEUM; shape('경복궁 금천', [Y.L2R(*p) for p in ((g[0] - .4, g[2] - .4), (g[1] + .4, g[2] - .4), (g[1] + .4, g[3] + .4), (g[0] - .4, g[3] + .4))], Y.H_GEUM)
hb = offs(Y.HPOND, 7); skirt('경복궁 향원지', [(*p, Y.HY_BANK) for p in hb], 26); shape('경복궁 향원지 둑', hb, Y.HY_BANK); shape('경복궁 연못 향원지 물', offs(Y.HPOND, .4), Y.HY_BED)
x, z, r = Y.HISLE; shape('경복궁 연못 향원정 섬', [(x + math.cos(i / 20 * 6.2832) * (r - .8), z + math.sin(i / 20 * 6.2832) * (r - .8)) for i in range(20)], Y.HY_ISLE)
for n, L_ in (('경복궁 경회지 물가 계단', Y.STAIRS_P), ('경복궁 향원지 물가 계단', Y.STAIRS_H)):
    for p, n_, w, l, h0, h1 in L_:
        t = (-n_[1], n_[0]); q = lambda u, v, h: (p[0] + t[0] * u + n_[0] * v, p[1] + t[1] * u + n_[1] * v, h); shape(n, [q(-w / 2, -.6, h0), q(w / 2, -.6, h0), q(w / 2, l, h1), q(-w / 2, l, h1)])
x0 = Y.GF_R[0]; shape('경복궁 경회루 섬 물가 계단', [lp(x0 + .3, Y.GF_C[1] - 3, Y.H_ISLE), lp(x0 + .3, Y.GF_C[1] + 3, Y.H_ISLE), lp(x0 - 5, Y.GF_C[1] + 3, Y.H_BED + .1), lp(x0 - 5, Y.GF_C[1] - 3, Y.H_BED + .1)])
S = stream_line()[::1]; w = Y.STREAM_W / 2 + .3; E = []
for i, (x, z, h) in enumerate(S): a, b = S[max(0, i - 1)], S[min(len(S) - 1, i + 1)]; l = math.dist(a[:2], b[:2]); n = (-(b[1] - a[1]) / l, (b[0] - a[0]) / l); E.append(((x + n[0] * w, z + n[1] * w, h - Y.STREAM_D), (x - n[0] * w, z - n[1] * w, h - Y.STREAM_D)))
for p, q in zip(E, E[1:]): shape('경복궁 물길', [p[0], q[0], q[1], p[1]])
def const(name, note, rows):      # map_data.js에 통째로 다시 쓰는 배열
    if any(l.startswith(f'export const {name} = [') for l in L): a, b = section(name); L[a + 1:b] = rows
    else: a, b = section('WATERS'); L[b + 1:b + 1] = ['', *note, f'export const {name} = [', *rows, '];']
pc = 'deep: "#2f6a63", shallow: "#5f9484"'
const('PONDS', ['// 연못 — 강처럼 물결치고 헤엄칠 수 있는 물. level = 수면 높이(우리집 기준 raw m), 물 밑바닥은 TERRAIN_SHAPES가 판다.'],
      [f'  {{ name: "{n}", level: {h:g}, {pc}, pts: [' + ', '.join(pt(p) for p in P) + f'] }}, {TAG}' for n, h, P in (('경회지', Y.H_WATER, offs(Y.POND, .1)), ('향원지', Y.HY_WATER, offs(Y.HPOND, .1)))])
const('GROUND_SPLATS', ['// 땅 무늬 지도 — 그림(mask)의 초록 안쪽 땅을 마사토로, 빨강은 잔디로 칠한다. box = 그림이 덮는 네모 [x0, z0, x1, z1](raw)'],
      [f'  {{ name: "경복궁", mask: "img/ground/gyeongbok.png", box: [{", ".join(f"{v:g}" for v in Y.SPLAT)}] }}, {TAG}'])
drop('TERRAIN_SHAPES', lambda l: TAG in l); add('TERRAIN_SHAPES', T); print('땅 구역', len(T), '장소', len(rows))
open(F, 'w', encoding='utf8').write('\n'.join(L))

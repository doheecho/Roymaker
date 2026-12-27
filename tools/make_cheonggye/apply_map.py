# 청계벽산아파트 단지를 map_data.js(와 town_lanes.js)에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
# 땅 높이는 cheonggye_ground_data.js(이 스크립트가 만든다) → hanjin_ground.js가 읽는다
# 쓰는 법: python3 tools/make_cheonggye/apply_map.py
import re, os
from ground import *
ROOT = os.path.join(HERE, '../../'); r1 = lambda v: f'{round(v, 1):g}'
pt = lambda x, y, h=None: '[' + ', '.join([*(r1(v) for v in px2raw(x, y)), *([] if h is None else [f'{round(h, 2):g}'])]) + ']'
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
def seg(name): i = s.index(f'export const {name} = ['); return i, s.index(f'{nl}];', i)
def edit(name, drop, add):
    global s; i, e = seg(name); L = s[i:e].split(nl); K_ = [l for l in L if not drop(l)]; print(name, '지움', len(L) - len(K_), '넣음', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
site_raw = Polygon([px2raw(*p) for p in SITE.exterior.coords]); inner = site_raw.buffer(6)
# ── 단지 땅 격자 ── low = 모델 바닥 밑(둘레 2.5m에서 가장 낮은 바닥 − 0.6), floor = 걷는 바닥
import gzip, base64
def cm(A): D = np.round(A * 100).astype(np.int16); D = np.hstack([D[:, :1], np.diff(D.astype(np.int32), axis=1).astype(np.int16)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9)).decode()
bx = SITE.bounds; T0, S0, T1, S1 = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; NC, NR = T1 - T0 + 1, S1 - S0 + 1
P2 = lambda t, s_: (t / K + C[0], s_ / K + C[1])
FL = np.array([[gh(*P2(T0 + i, S0 + j)) for i in range(NC)] for j in range(NR)]); from scipy.ndimage import minimum_filter
INN = np.array([[SITE.buffer(4).contains(Point(P2(T0 + i, S0 + j))) for i in range(NC)] for j in range(NR)]); LO = minimum_filter(np.where(INN, FL, 99), 5) - .6; LO = np.where(LO > 50, FL - .6, LO)
C2, R2 = (NC - 1) * 2 + 1, (NR - 1) * 2 + 1; pr = [prepared.prep(SITE.buffer(v)) for v in (0, -1.5)]; BF, BM = [np.array([[q_.contains(Point(P2(T0 + i / 2, S0 + j / 2))) for i in range(C2)] for j in range(R2)]) for q_ in pr]
JF = np.array([[gh(*P2(T0 + i / 2, S0 + j / 2)) for i in range(C2)] for j in range(R2)]) - .45; LO2 = np.array([[LO[min(NR - 1, (j + 1) // 2), min(NC - 1, (i + 1) // 2)] for i in range(C2)] for j in range(R2)]); LO2 = np.minimum(LO2, minimum_filter(JF + .45, 7) - .6)
import json as J_
open(ROOT + 'cheonggye_ground_data.js', 'w', encoding='utf8').write('// 청계벽산아파트 단지 안쪽 땅 높이 (tools/make_cheonggye/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i: 단지 GLB 바로 밑 높이(모델 0.5m), m: 단지 안/밖(모델 0.5m). J: 단지 바닥(걷고 달리는 면). 바깥 땅은 게임 지형 그대로다\nexport const CHEONGGYE_GROUND = ' + J_.dumps(dict(i=[T0, S0, .5, C2, R2], m=[T0, S0, .5, C2, R2], fit=[PLACE[0], PLACE[1], S], F=bits(BF), M=bits(BM), I=cm(LO2), J=cm(JF), edge=[[round(X(x), 2), round(Z(y), 2)] for x, y in list(SITE.exterior.coords)[:-1]]), separators=(',', ':')) + ';\n')
u, v = -T0 * 2, -S0 * 2; YOFF = round(BASE - float(LO2[v, u]), 2); print('원점 땅', LO2[v, u], 'y', YOFF)
i, e = seg('PLACES'); old = re.search(r'\{ id: (\d+),[^\n]*place_청계벽산아파트\.glb', s[i:e]); pid = int(old.group(1)) if old else 426; old2 = re.search(r'\{ id: (\d+),[^\n]*place_청계벽산상가\.glb', s[i:e]); pid2 = int(old2.group(1)) if old2 else max(map(int, re.findall(r'\{ id: (\d+),', s[i:e]))) + 1
edit('PLACES', lambda l: 'place_청계벽산' in l, [f'  {{ id: {pid}, name: "청계벽산아파트", floors: 1, type: "기타", x: {PLACE[0]}, z: {PLACE[1]}, y: {YOFF}, model: "models/place_청계벽산아파트.glb", rotationDeg: 0, scaleRatio: {S}, terrain: "baked" }}, // 단지 전체(101~110동·주차장·놀이터·관리사무소) — tools/make_cheonggye',
    f'  {{ id: {pid2}, name: "청계벽산상가", floors: 1, type: "기타", x: {PLACE[0]}, z: {PLACE[1]}, y: {YOFF}, noLabel: true, model: "models/place_청계벽산상가.glb", rotationDeg: 0, scaleRatio: {S}, terrain: "baked" }}, // 상가 세 곳(위 단지와 같은 자리) — 간판 그림은 cheonggye_shop_editor.html에서 바꾼다'])
E0 = px2raw(578, 980); ON = (826.6, -2422.4)
gate = f'  {{ a: [{r1(ON[0])}, {r1(ON[1])}], b: [{r1(E0[0])}, {r1(E0[1])}], width: 14, sidewalk: 0, townGate: true }}, // 청계벽산아파트 정문'
N1 = px2raw(1472, 430); _q = lambda t: tuple((1 - t) ** 2 * p + 2 * t * (1 - t) * c + t * t * q for p, c, q in zip((1095.9, -2622.5), (1159.1, -2649.5), (1209.1, -2689.1))); OR = min((_q(t / 200) for t in range(201)), key=lambda p: hypot(p[0] - N1[0] - 2, p[1] - N1[1]))
rear = f'  {{ a: [{r1(OR[0])}, {r1(OR[1])}], b: [{r1(N1[0])}, {r1(N1[1])}], width: 11, sidewalk: 0, townGate: true }}, // 청계벽산아파트 후문(청계천로)'
def inroad(l):
    if '청계벽산아파트' in l: return True
    if 'townGate' in l and re.search(r'b: \[(844|850|11[34]\d(\.\d)?), -2(4[234]|6[0-9])\d', l): return True   # 맵에디터로 저장해 주석이 사라진 옛 출입구
    m = re.search(r'a: \[(-?[\d.]+), (-?[\d.]+)\], b: \[(-?[\d.]+), (-?[\d.]+)\], width: ([\d.]+)', l)
    if not m: return False
    a, b, c, d, w = map(float, m.groups()); return w <= 6 and LineString([(a, b), (c, d)]).intersection(inner).length > 5
edit('ROAD_SEGMENTS', inroad, [gate, rear])
edit('TERRAIN_SHAPES', lambda l: 'name: "청계벽산 ' in l, [])
edit('FILL_ZONES', lambda l: 'name: "청계벽산' in l, [f'  {{ name: "청계벽산아파트", style: "empty", pts: [{", ".join(pt(*p) for p in list(SITE.simplify(1).exterior.coords)[:-1])}] }},'])
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# 단지 안 차 길
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(nl) if 'town: "cheonggye"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];')); add_ = []
def lane(*ps): add_.append('  { town: "cheonggye", pts: [' + ', '.join(pt(*p) if len(p) == 2 else f'[{r1(p[0])}, {r1(p[1])}]' for p in ps) + '] },')
samp = lambda k, a, b, st=22: [tuple(R[k].at(d)[0]) for d in np.linspace(a, b, max(2, int(abs(b - a) / st)))]
def D_(k, x, y): return R[k].line.project(Point(x, y))
J1 = R['gate'].at(D_('gate', 990, 851))[0]; J2 = R['gate'].at(D_('gate', 1404, 752))[0]; J3 = R['mid'].at(D_('mid', 1018, 1040))[0]; J4 = R['east'].at(D_('east', 1402, 957))[0]
g0 = [(E0[0], E0[1], 0)] + samp('gate', 60, D_('gate', 990, 851) - 12) + [J1]; lane(*g0); lane(J1, *samp('gate', D_('gate', 990, 851) + 12, D_('gate', 1404, 752) - 12), J2)
lane(J1, *samp('mid', D_('mid', *J1) + 12, D_('mid', *J3) - 12), J3); lane(J3, at(1200, 1050), at(1380, 1050), J4); lane(J2, *samp('east', D_('east', *J2) + 10, D_('east', *J4) - 10), J4)
rr = [(N1[0], N1[1], 0), (1438, 474), (1424, 545), (1402, 590), (1388, 636), (1396, 690)]; lane(*rr, J2)
L[e:e] = add_; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(nl.join(L)); print('차 길', len(add_))

# 금호센트럴자이·하이리버 2단지·주민센터 블록과 둘레 새 도로를 게임에 넣는다. 다시 돌리면 예전 줄을 지우고 새로 넣는다
# 땅 높이는 xi_ground_data.js(이 스크립트가 만든다) → hanjin_ground.js가 읽는다
# 쓰는 법: python3 tools/make_xi/apply_map.py
import gzip, base64
from ground import *
from scipy.ndimage import minimum_filter
VER = '20270104a'; r1 = lambda v: f'{round(v, 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9)).decode()
# ── 단지 안 ── low = 모델 바닥 밑, floor = 걷는 바닥(보도 턱 .45를 뺀 값)
bx = SITE.bounds; T0, S0, T1, S1 = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = (T1 - T0) * 2 + 1, (S1 - S0) * 2 + 1
P2 = lambda i, j: ((T0 + i / 2) * S + OX, (S0 + j / 2) * S + OZ)
FL = np.array([[gh(*P2(i, j)) for i in range(C2)] for j in range(R2)]); BF, BM = [np.array([[q_.contains(Point(P2(i, j))) for i in range(C2)] for j in range(R2)]) for q_ in (prepared.prep(SITE), prepared.prep(SITE.buffer(-1.8)))]
LO = minimum_filter(np.where(BF, FL, 99), 7) - .6; LO = np.where(LO > 50, FL - .6, LO)
# ── 단지 밖 ── 새 도로 폭 안은 도로 높이, 멀어지면 원래 지형(비중 W)
C_ = 2; al = unary_union([r.buf() for r in ROADS]); zone = unary_union([al.buffer(FALL), SITE]); b = zone.bounds; gx, gz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - gx) / C_) + 3, int((b[3] - gz) / C_) + 3
O = np.zeros((nr, nc)); W = np.zeros((nr, nc))
for j in range(nr):
    for i in range(nc): O[j, i], W[j, i] = road_ow(gx + i * C_, gz + j * C_)
json.dump(dict(gx=gx, gz=gz, c=C_, nc=nc, nr=nr, O=O.round(3).tolist(), W=W.round(3).tolist()), open('/tmp/xi_out.json', 'w'))
def bg(A, x, z): u, v = (x - gx) / C_, (z - gz) / C_; i, j = int(u), int(v); p, q_ = u - i, v - j; return (A[j, i] * (1 - p) + A[j, i + 1] * p) * (1 - q_) + (A[j + 1, i] * (1 - p) + A[j + 1, i + 1] * p) * q_
outer = lambda x, z: nat(x, z) + (bg(O, x, z) - nat(x, z)) * bg(W, x, z)
E = []
for d in np.arange(0, EDGE.length, 3): p = EDGE.interpolate(d); E.append((edge_h(p.x, p.y) - .45 - outer(p.x, p.y), round(p.x), round(p.y)))
print('둘레 어긋남', sorted(E)[:4], sorted(E)[-4:], 'rms', round(float(np.sqrt(np.mean([e[0] ** 2 for e in E]))), 3))
for r in ROADS: print(r.name, '길이', round(r.d[-1]), '최대 경사 %', round(max(abs(outer(*r.line.interpolate(d + 4).coords[0]) - outer(*r.line.interpolate(d).coords[0])) / 4 for d in np.arange(0, r.d[-1] - 4, 4)) * 100, 1))
if __name__ == '__main__' and '-n' not in __import__('sys').argv:
    open(ROOT + 'xi_ground_data.js', 'w', encoding='utf8').write('// 금호센트럴자이·하이리버 2단지·주민센터 블록 땅 높이 (tools/make_xi/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 단지 안(모델 0.5m) I=GLB 바로 밑, J=걷는 바닥. o: 단지 밖 새 도로 둘레(raw 2) O=길 높이, W=비중\nexport const XI_GROUND = ' + json.dumps(dict(i=[T0, S0, .5, C2, R2], m=[T0, S0, .5, C2, R2], o=[gx, gz, C_, nc, nr], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=[[round(X(x), 2), round(Z(y), 2)] for x, y in list(SITE.exterior.coords)[:-1]]), separators=(',', ':')) + ';\n')
    YOFF = round(BASE - float(LO[-S0 * 2, -T0 * 2]), 2); print('y', YOFF)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
    def seg(name): i = s.index(f'export const {name} = ['); return i, s.index(f'{nl}];', i)
    def edit(name, drop, add):
        global s; i, e = seg(name); L = s[i:e].split(nl); K_ = [l for l in L if not drop(l)]; print(name, '지움', len(L) - len(K_), '넣음', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
    tag = '// [자이블록]'
    row = lambda i, n, g, x, nt: f'  {{ id: {i}, name: "{n}", floors: 1, type: "기타", x: {OX}, z: {OZ}, y: {YOFF}, {x}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S}, terrain: "baked" }}, {tag} {nt}'
    edit('PLACES', lambda l: tag in l or 'place_금호센트럴자이10' in l or '{ id: 433,' in l, [row(433, '금호센트럴자이', 'place_금호센트럴자이하이리버', '', '101~104동 + 하이리버 201·202동 + 주민센터·금옥소공원 — tools/make_xi'), row(239, '금호센트럴자이상가', 'place_금호센트럴자이상가', 'noLabel: true, ', '상가 앞면과 간판(위와 같은 자리) — 간판은 geumhoxi_shop_editor.html에서 바꾼다')])
    old = ('a: [-341, 334], b: [-483.6, 227.3]', 'a: [-238, 342.6], b: [-341, 334]', 'a: [-182.5, 442.1], b: [-238, 342.6]', 'a: [-216.5, 546.3], b: [-182.5, 442.1]', 'a: [-159.1, 228.2], b: [7.4, 301.6]')
    A_, B__, C0 = [np.array(v) for v in (KEEP[1][0], KEEP[1][1], KEEP[1][2])]; c1, c2 = A_ + (C0 - A_) * JT, C0 + (B__ - C0) * JT
    rd = [f'  {{ a: {pr(A_)}, b: {pr(J0)}, width: 30, curve: {pr(c1)}, sidewalk: 10 }}, {tag} 금호로(삼거리에서 둘로 나눔)', f'  {{ a: {pr(J0)}, b: {pr(B__)}, width: 30, curve: {pr(c2)}, sidewalk: 10 }}, {tag}']
    for n, sg, w, sw, ln, kd, _ in NEW:
        for a, b_, k in sg: rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {w}, ' + (f'curve: {pr(k)}, ' if k else '') + f'sidewalk: {sw}, lanes: {ln}' + (f', kind: "{kd}"' if kd else '') + f' }}, {tag} {n}')
    g0 = GR.interpolate(17); rd.append(f'  {{ a: {pr(GATE)}, b: {pr((g0.x, g0.y))}, width: 14, sidewalk: 0, townGate: true }}, {tag} 자이 정문')
    q0 = RD['금호로 남쪽'].line.interpolate(RD['금호로 남쪽'].line.project(PE0))
    edit('ROAD_SEGMENTS', lambda l: tag in l or any(o in l for o in old), rd)
    edit('PARKS', lambda l: '"금옥소공원"' in l, [])
    edit('FILL_ZONES', lambda l: tag in l, [f'  {{ name: "금호센트럴자이 블록", style: "empty", pts: [{", ".join(pr(p) for p in list(SITE.simplify(1).exterior.coords)[:-1])}] }}, {tag}'])
    # 옛 채움 아파트는 금호로 남쪽 길 동쪽으로만
    m = re.search(r'(name: "채움 금호동 가운데 아파트".*?pts: )\[\[.*?\]\](?= \})', s); Pz = Polygon([[-190, 430], [-60, 420], [110, 560], [130, 700], [-30, 680], [-190, 600]]).difference(unary_union([SITE.buffer(3)] + [r.buf(3) for r in ROADS])); Pz = max(geoms(Pz), key=lambda g: g.area).simplify(1.5).buffer(0); s = s[:m.start()] + m.group(1) + '[' + ', '.join(pr(p) for p in list(Pz.exterior.coords)[:-1]) + ']' + s[m.end():]
    print('채움', round(Pz.area))
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m.group(1)); hard = unary_union([SITE] + [r.line.buffer(r.w / 2 + r.sw) for r in ROADS]); T2 = [t for t in T if not hard.contains(Point(t[:2]))]; s = s[:m.start(1)] + json.dumps(T2) + s[m.end(1):]; print('나무', len(T), len(T2))
    open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(nl) if 'town: "geumhoxi"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];'))
    L.insert(e, '  { town: "geumhoxi", pts: [' + ', '.join(pr((q_.x, q_.y)) for q_ in [GR.interpolate(d) for d in np.linspace(17, GR.length - 6, 6)]) + '] },'); open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(nl.join(L))

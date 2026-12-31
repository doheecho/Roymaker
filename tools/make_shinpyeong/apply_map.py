#!/usr/bin/env python3
# 신평화패션타운 블록을 게임에 넣는다: 땅 높이 자료, 도로·장소·정류장·자동 채움. 다시 돌려도 된다
#   python3 apply_map.py [버전]
import gzip, base64, sys, re
from ground import *
VER = sys.argv[1] if len(sys.argv) > 1 else '20270208a'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B_: base64.b64encode(gzip.compress(np.packbits(B_.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
bx = SITE.bounds; Q_ = .75; T0, S0, Tn, Sn = floor(X(bx[0])) - 2, floor(Z(bx[1])) - 2, ceil(X(bx[2])) + 2, ceil(Z(bx[3])) + 2; C2, R2 = int((Tn - T0) / Q_) + 1, int((Sn - S0) / Q_) + 1
px_, pz_ = np.meshgrid((T0 + Q_ * np.arange(C2)) * S + OX, (S0 + Q_ * np.arange(R2)) * S + OZ); BF = shapely.contains_xy(SITE, px_, pz_); FL = gha(px_.ravel(), pz_.ravel()).reshape(px_.shape)
LO = FL - .6                                             # 땅 메시는 GLB 바닥보다 조금 아래. 걷는 바닥 J = FL - .45
ground_at = lambda x, z: gh(x, z) - (.6 if BF[int(round(((z - OZ) / S - S0) / Q_)), int(round(((x - OX) / S - T0) / Q_))] else .45)
rings = [[[round(X(x), 2), round(Z(y), 2)] for x, y in list(g.exterior.coords)[:-1]] for g in geoms(SITE)]
o = dict(i=[T0, S0, Q_, C2, R2], m=[T0, S0, Q_, C2, R2], fit=[OX, OZ, S], F=bits(BF), M=bits(BF), I=cm(LO), J=cm(FL - .45), edge=rings[0], rings=rings[1:])
t = '// 신평화패션타운 블록 땅 높이 (tools/make_shinpyeong/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. 단이 없어 모두 원래 지형을 따른다. edge/rings: 부지 둘레\nexport const SHINPYEONG_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'shinpyeong_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'SHINPYEONG_GROUND' not in h:
    a = 'import { SDHD_GROUND as SD }'; assert h.count(a) == 1; h = h.replace(a, f'import {{ SHINPYEONG_GROUND }} from "./shinpyeong_ground_data.js?v={VER}"; // 신평화패션타운 블록(부지 안쪽만)\n' + a); a = 'const INNER_DATA = ['; assert h.count(a) == 1; h = h.replace(a, a + '["신평화", SHINPYEONG_GROUND], ')
h = re.sub(r'(shinpyeong_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; tag = '// [신평화]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
# ── 도로 ── 청계천로 남쪽 한 토막은 마장로1길에서 나눈다
CG = 'width: 16, sidewalk: 5.6, oneway: 1, lanes: 3, bikeLane: "L"'; rd = [f'  {{ a: {pr(CGA)}, b: {pr(N1)}, {CG} }}, {tag} 청계천로 남쪽(마장로1길 서쪽)', f'  {{ a: {pr(N1)}, b: {pr(CGB)}, {CG} }}, {tag} 청계천로 남쪽(마장로1길 동쪽)']; SEG = [(CGA, N1), (N1, CGB), (MNA, M2), (M2, MNB)]
MQ = 'sidewalk: 5, oneway: 1, lanes: 2'; rd += [f'  {{ a: {pr(MNA)}, b: {pr(M2)}, width: 12, curve: {pr(MC1)}, {MQ}, crosswalkB: false, signalB: false }}, {tag} 마장로 북쪽 차로(DDP 블록 길을 M2에서 나눔)', f'  {{ a: {pr(M2)}, b: {pr(MNB)}, width: 12, curve: {pr(MC2)}, {MQ}, crosswalkA: false, signalA: false }}, {tag} 마장로 북쪽 차로(DDP 블록 길을 M2에서 나눔)']
NODE = {r1_(p) for p in (E9, N1, J3)}                # 큰길끼리 만나는 마디만 신호등·횡단보도를 둔다
for r in ROADS:
    big = r.name.startswith('마장로')
    for i, (a, b_, k) in enumerate(r.segs):
        f = ''; SEG.append((a, b_))
        for e, p in (('A', a), ('B', b_)):
            if not (big and r1_(p) in NODE): f += f', crosswalk{e}: false, signal{e}: false'
        cv = f', curve: {pr(k)}' if k else ''; rd.append(f'  {{ a: {pr(a)}, b: {pr(b_)}, width: {r.w:g}{cv}, sidewalk: {r.sw:g}, {r.ex}lanes: {r.lanes}{f} }}, {tag} {r.name}')
OLD = [(CGA, CGB), ((-2009.5, -2606.6), (-1845.5, -2596.3)), (MNA, MNB)]
fr = lambda a, b_: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b_))); KS = {fr(*q) for q in OLD + SEG}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and frozenset(((float(q[1]), float(q[2])), (float(q[3]), float(q[4])))) in KS: hit.append(l); return None
    return None if tag in l and 'a: [' in l else l
edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit))
# ── 장소 ── 예전 남평화상가(544, 블록 전체를 흉내 낸 모델)를 대신한다
CEN = json.load(open(os.path.join(HERE, 'centers.json')))
def pl(i, name, g, c, ty, ex='', fl=1): x, z = round(c[0], 1), round(c[1], 1); return f'  {{ id: {i}, name: "{name}", floors: {fl}, type: "{ty}", x: {r1(x)}, z: {r1(z)}, y: {round(-ground_at(x, z), 2):g}, {ex}model: "models/{g}.glb", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
add_ = [pl(3700, '신평화 블록 바닥', 'place_신평화블록', (OX, OZ), '기타', 'noLabel: true, '), pl(3701, '신평화패션타운', 'place_신평화패션타운', CEN['sp'], '상가', '', 4), pl(3702, '남평화상가', 'place_남평화상가_수협', CEN['np'], '상가', '', 4), pl(3703, '맥스타일', 'place_맥스타일', CEN['mx'], '상가', '', 24), pl(3704, '제일평화시장', 'place_제일평화시장', CEN['je'], '상가', '', 9), pl(3705, '광희패션몰·벨포스트', 'place_광희패션몰_벨포스트', CEN['kh'], '상가', '', 7), pl(3706, '신평화 블록 간판', 'place_신평화블록간판', (OX, OZ), '기타', 'noLabel: true, ')]
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if q and int(q[1]) == 544: return None
    if q and 3700 <= int(q[1]) <= 3706:
        if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
        return None
    return l
edit('PLACES', pf, add_)
ring_ = lambda g, t=.8: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
edit('FILL_ZONES', lambda l: None if tag in l or 'name: "신평화 블록"' in l else l, [f'  {{ name: "신평화 블록", style: "empty", pts: {ring_(BOUND)} }}, {tag}'])
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); no = unary_union([SITE.buffer(1)] + [r.buf() for r in ROADS]); T2 = [t for t in T9 if not no.contains(Point(t[:2]))]; print('나무', len(T9), len(T2)); s = s[:m.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m.group(1)) + s[m.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); F['neighborhood3d.js'] = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js']); [open(ROOT + n, 'w', encoding='utf8', newline='').write(q) for n, q in F.items()]

# 도로·장소·운동장 아이들 자리를 게임 코드에 넣는다(한 번만): python3 apply.py 출력폴더/place.json
import os, re, sys, json
from layout import *
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../..'); rd = lambda f: open(os.path.join(R, f), encoding='utf8', newline='').read()
def wr(f, s): open(os.path.join(R, f), 'w', encoding='utf8', newline='').write(s)
s = rd('map_data.js'); L = s.split('\n')
def sub(a, b):
    k = [i for i, l in enumerate(L) if l.startswith(a)]; assert len(k) == 1, (a, k); L[k[0]] = b if isinstance(b, str) else None; return k[0]
# 행당로: 실제 폭(차도 15m·보도 5m)과 자리로
sub('  { a: [82.9, -200.6], b: [-7.9, -205],', '  { a: [82.9, -200.6], b: [-7.9, -201], width: 24, sidewalk: 8, signalA: false },')
sub('  { a: [-51.2, -205.2], b: [-64.3, -172.8],', '  { a: [-65.5, -200.8], b: [-64.3, -172.8], width: 15, sidewalk: 10, lanes: 2 },')
sub('  { a: [-7.9, -205], b: [-51.2, -205.2],', '  { a: [-7.9, -201], b: [-65.5, -200.8], width: 24, sidewalk: 8 },')
i = sub('  { a: [-51.2, -205.2], b: [-187.9, -203.3],', '  { a: [-65.5, -200.8], b: [-104, -201.8], width: 26, sidewalk: 8 },'); L[i:i + 1] = [L[i], '  { a: [-104, -201.8], b: [-141, -202.6], width: 28, sidewalk: 10 },', '  { a: [-141, -202.6], b: [-187.9, -203.3], width: 30, sidewalk: 15 },']
# 난계로: 북문길과 만나는 마디를 실제 자리로(곡선은 그대로 이어지게 나눔)
sub('  { a: [30.2, -555.1], b: [-13.2, -627.4],', '  { a: [21, -574.9], b: [-13.2, -627.4], width: 25, curve: [6.9, -602.5], sidewalk: 10, lanes: 6 },')
sub('  { a: [44.4, -527.7], b: [30.2, -555.1],', '  { a: [44.4, -527.7], b: [21, -574.9], width: 25, curve: [31.4, -551.3], sidewalk: 10, lanes: 6 },')
# 골목길
q = ', crosswalkA: false, crosswalkB: false, signalA: false, signalB: false },'; n = lambda v: f'{v:g}'; pt = lambda p: f'[{n(p[0])}, {n(p[1])}]'
def seg(P, w, ex): return [f'  {{ a: {pt(a)}, b: {pt(b)}, width: {n(w)}, {ex(a, b)}lanes: 1{q}' for a, b in zip(P, P[1:])]
i0 = next(i for i, l in enumerate(L) if l.startswith('  { a: [-51.2, -205.2], b: [-55.7, -227]')); i1 = next(i for i, l in enumerate(L) if l.startswith('  { a: [-147, -556.4], b: [-181, -556.2]')); assert i1 - i0 == 22, i1 - i0
r1 = [(-65.5, -200.8)] + R1[1:]; L[i0:i1 + 1] = seg(r1, 7, lambda a, b: 'kind: "school", ' + ('paving: "block", ' if min(a[1], b[1]) < -272 else '')) + seg(NB[::-1], 9, lambda a, b: 'kind: "school", ')
i0 = next(i for i, l in enumerate(L) if l.startswith('  { a: [45, -482], b: [51, -456]')); i1 = next(i for i, l in enumerate(L) if l.startswith('  { a: [-23, -420.5], b: [-37, -429]')); assert i1 - i0 == 21, i1 - i0
L[i0:i1 + 1] = seg(R5, 6.5, lambda a, b: '') + seg(R3, 6, lambda a, b: '') + seg(R5M, 6, lambda a, b: '')
i = next(i for i, l in enumerate(L) if l.startswith('  { id: 638,')); L[i] = L[i].replace('ver: "t1"', 'ver: "u1"'); PY = json.load(open(sys.argv[1]))['y']; p = lambda d, k, f: f'  {{ id: {d}, name: "", floors: 1, type: "기타", x: -10, z: -390, y: {PY}, model: "models/place_{f}.glb", ver: "u1", rotationDeg: 0, scaleRatio: 1.56, terrain: "baked" }}, // [금북초] {k}'
ids = set(re.findall(r'\{ id: (\d+),', s)); assert not {'6381', '6382'} & ids; L[i + 1:i + 1] = [p(6381, '골목 집·가게', '금북초골목'), p(6382, '간판·출입문 표식', '금북초간판')]
wr('map_data.js', '\n'.join(L))
# 운동장 아이들: 옛 운동장 좌표 → 실제 자리(운동장 네 귀로 맞춘 아핀 변환)
t = rd('neighborhood3d.js')
def rep(a, b, c=1): global t; assert t.count(a) == c, (a, t.count(a)); t = t.replace(a, b)
rep('  const toWX = (lx) => (GB_ORIGIN_X + lx) * W;\n  const toWZ = (lz) => (GB_ORIGIN_Z + lz) * W;', '  // 옛 모델의 운동장 좌표(lx, lz)를 스카이뷰에 맞춘 운동장 자리로 옮긴다(8~11° 돌고 0.8배로 줄었다)\n  const toWX = (lx, lz) => (-115.05 + (lx - GB_FIELD_CX) * 0.765 + (lz - GB_FIELD_CZ) * 0.135) * W;\n  const toWZ = (lx, lz) => (-427.91 - (lx - GB_FIELD_CX) * 0.135 + (lz - GB_FIELD_CZ) * 0.765) * W;')
rep('toWX(GB_FIELD_CX)', 'toWX(GB_FIELD_CX, GB_FIELD_CZ)'); rep('toWZ(GB_FIELD_CZ)', 'toWZ(GB_FIELD_CX, GB_FIELD_CZ)'); rep('toWX(a.lx)', 'toWX(a.lx, a.lz)'); rep('toWZ(a.lz)', 'toWZ(a.lx, a.lz)')
rep('toWX(ball.lx), bwz = toWZ(ball.lz)', 'toWX(ball.lx, ball.lz), bwz = toWZ(ball.lx, ball.lz)'); rep('toWX(bball.lx), bbwz = toWZ(bball.lz)', 'toWX(bball.lx, bball.lz), bbwz = toWZ(bball.lx, bball.lz)')
rep('/ WORLD_SCALE + 69, (z + pz * offset * lightSide) / WORLD_SCALE + 323) < 10)', '/ WORLD_SCALE + 67, (z + pz * offset * lightSide) / WORLD_SCALE + 341) < 10)')
wr('neighborhood3d.js', t); print('ok')

# 땅 높이(kookmin_ground_data.js)·도로·장소·차 길을 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import sys, re, gzip, base64
from terrain import *
from scipy.ndimage import minimum_filter
VER = sys.argv[1] if len(sys.argv) > 1 else '20270426a'; tag = '// [국민대]'; ID = 6700
def cm(A_): D = np.round(A_ * 100).astype(np.int32); D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
# ── 부지 안 땅: I = GLB 바닥 밑으로 내린 땅, J = 걷는 바닥. 둘레는 원래 지형 그대로 ──
lx, lz = GX, GZ; BF = inside(SITE); FL = FG * S; OT = nat(lx.ravel(), lz.ravel()).reshape(lx.shape) * S
_st = inside(STRIP) & ~inside(PADS['welf'][0].buffer(1.2)); FL = np.where(_st, OT, FL); rim = BF & ~inside(SITE.buffer(-1.)); BM = BF & ~(rim & (OT - .45 < FL - .1))
LO = minimum_filter(np.where(BF, FL, 999.), 5) - .7; LO = np.where(LO > 900, FL - .7, LO)
def ground_at(x, z): j, i = int(round((z - OZ) / S - Z0)), int(round((x - OX) / S - X0)); return float(LO[j, i])
o = dict(i=[X0, Z0, 1, NX, NZ], m=[X0, Z0, 1, NX, NZ], fit=[OX, OZ, S], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), edge=[[round(x, 2), round(y, 2)] for x, y in list(SITE.exterior.coords)[:-1]])
t = '// 국민대학교 땅 높이 (tools/make_kookmin/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// i/m: 부지 안 I=GLB 바로 밑, J=걷는 바닥. edge: 부지 둘레\nexport const KOOKMIN_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'
open(ROOT + 'kookmin_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료 KB', len(t) // 1024)
h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
if 'KOOKMIN_GROUND' not in h:
    for a, n in (('import { GANGDONG_GROUND as GN }', f'import {{ KOOKMIN_GROUND as KM }} from "./kookmin_ground_data.js?v={VER}"; // 국민대학교(부지 안쪽만)\n'), ('const INNER_DATA = [', None)): assert h.count(a) == 1, a; h = h.replace(a, n + a if n else a + '["국민대학교", KM], ')
h = re.sub(r'(kookmin_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
# ── map_data.js ──
s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'; P_ = lambda p: pr(raw(p))
def edit(name, add, fn=lambda l: l):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L if tag not in l) if k is not None]
    if add and not K_[-1].rstrip().endswith((',', '[')) and '//' not in K_[-1]: K_[-1] += ','
    print(name, len(L), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
NOX = 'crosswalkA: false, crosswalkB: false, signalA: false, signalB: false'; rd = []
def road(P, w, sw, lanes, n, ex=''):
    for a, c in zip(P, P[1:]): rd.append(f'  {{ a: {P_(a)}, b: {P_(c)}, width: {w:g}, sidewalk: {sw:g}, lanes: {lanes}{ex} }}, {tag} {n}')
road(JR, JW * S, JSW * S, 8, '정릉로'); JX = min(JR, key=lambda p: dist(p, U(3985, -2165))); R9b = [JX] + R9[1:]; G2n = min(range(len(R9b)), key=lambda i: dist(R9b[i], U(4132, 348))); road(R9b, R9W * S, R9S * S, 2, '정릉로9길')
def edgept(n0, k, end): L = RL[k]; p = L.interpolate(0 if not end else L.length); x = LineString([n0, p]).intersection(SITE.exterior); x = min(getattr(x, 'geoms', [x]), key=lambda q: q.distance(p)) if not x.is_empty else p; return x.x, x.y
NG = min(JR, key=lambda p: dist(p, U(-1000, -25))); G1 = edgept(NG, 'gate', False); NR = R9b[G2n]; G2 = edgept(NR, 'rgate', True)
for a, c, w, n in ((NG, G1, 15, '정문'), (NR, G2, 12, '후문')): rd.append(f'  {{ a: {P_(a)}, b: {P_(c)}, width: {w}, sidewalk: 0, townGate: true }}, {tag} {n} 들머리')
OLD = [((-4195.7, -9822.4), (-3885.1, -9624.1)), ((-4195.7, -9822.4), (-4477.3, -9920.2)), ((-3885.1, -9624.1), (-3189.3, -9297.4))]; hit = [0]
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q:
        a, c = (float(q[1]), float(q[2])), (float(q[3]), float(q[4]))
        if any((dist(a, x) < .5 and dist(c, y) < .5) or (dist(a, y) < .5 and dist(c, x) < .5) for x, y in OLD): hit[0] += 1; return None
    return l
edit('ROAD_SEGMENTS', rd, rf); print('걷어 낸 옛 정릉로', hit[0], '(처음 한 번만 3)')
yy = round(0 - ground_at(OX, OZ), 2); mdl = lambda i, n: f'  {{ id: {i}, name: "{n} 모델", floors: 1, type: "학교", x: {OX:g}, z: {OZ:g}, y: {yy:g}, noLabel: true, noBox: true, model: "models/place_{n}.glb", ver: "{VER[-4:]}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}'
MD = ['국민대학교_땅', '국민대학교_시설', '국민대학교_나무', '국민대학교_북악관조형관', '국민대학교_국제관경영관', '국민대학교_도서관공학관', '국민대학교_복지관미래관', '국민대학교_과학관생활관']
LB = [('국민대학교', U(-812, 348), 1), ('북악관', None, 15), ('조형관', None, 6), ('본부관', None, 5), ('법학관', None, 6), ('형설관', None, 5), ('경상관', None, 5), ('국제관', None, 4), ('콘서트홀', None, 3), ('경영관', None, 5), ('체육관', None, 3), ('예술관', None, 5), ('미래관', None, 7), ('종합복지관', None, 3), ('공학관', None, 5), ('산학협력관', None, 4), ('성곡도서관', '도서관', 4), ('글로벌센터', None, 4), ('과학관', None, 5), ('생활관', None, 4), ('평생교육실기관', '평생교육', 3)]
add = [mdl(ID + i, n) for i, n in enumerate(MD)]
for i, (n, k, fl) in enumerate(LB): p = k if isinstance(k, tuple) else BD[k or n].representative_point().coords[0]; p = raw(p); add.append(f'  {{ id: {ID + 10 + i}, name: "{n if i == 0 else "국민대 " + n}", floors: {fl}, type: "학교", x: {r1(p[0])}, z: {r1(p[1])}, noBox: true }}, {tag} 이름표만(모델은 {ID}~{ID + len(MD) - 1})')
p = raw(U(490, 50)); add.append(f'  {{ id: {ID + 31}, name: "국민대 대운동장", floors: 1, type: "학교", x: {r1(p[0])}, z: {r1(p[1])}, noBox: true }}, {tag} 이름표만')
IDS = set(range(ID, ID + 40)); moved = []
JL, RL9 = LineString(JR), LineString(R9b); near_ = lambda L, p: np.array(L.interpolate(L.project(Point(p))).coords[0])
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), name', l)
    if q and int(q[1]) in IDS: raise SystemExit('번호 겹침: ' + l[:120])
    m = re.search(r'x: (-?[\d.]+), z: (-?[\d.]+)', l)
    if 'asset_버스정류장' in l and m:                           # 정류장을 새 보도 위로
        p = raw2((float(m[1]), float(m[2])))
        for L, w, sw in ((JL, JW, JSW), (RL9, R9W, R9S)):
            d = L.distance(Point(p)); want = w / 2 + sw * .55
            if d < w / 2 + 9 and abs(d - want) > .7 and 2 < L.project(Point(p)) < L.length - 2: c = near_(L, p); v = (np.array(p) - c) / max(d, 1e-6); n = raw(c + v * want); moved.append((q[1], round(abs(d - want), 1))); return l.replace(m[0], f'x: {r1(n[0])}, z: {r1(n[1])}')
    return l
edit('PLACES', add, pf); print('옮긴 정류장(m)', moved)
rg = lambda g, t=.5: '[' + ', '.join(P_(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'; RBUF = unary_union([JL.buffer(JW / 2 + JSW + .5), RL9.buffer(R9W / 2 + R9S + .5), SITE.buffer(1.5)]); ZN = [('국민대학교', 'empty', SITE)]
for n, g in (('정릉로9길 동쪽', PG(W('3650,-560 3900,-870 4350,-830 4560,-300 4520,-180 4050,-420 3930,-20 3600,60'))), ('국민대 생활관 남쪽', PG(W('3150,-1650 3640,-1440 3760,-1250 4000,-1550 4010,-1980 3500,-1830'))), ('국민대 건너편', PG(W('-1750,-40 -1250,-190 -750,-400 -300,-620 20,-800 -300,-760 -1100,-660 -1800,-640')))):
    for q in (lambda g: getattr(g, 'geoms', [g]))(g.difference(RBUF)):
        if q.area > 300: ZN.append((n, 'town', q))
edit('FILL_ZONES', [f'  {{ name: "{n}", style: "{st}", ' + ('floors: [2, 4], ' if st == 'town' else '') + f'pts: {rg(g)} }}, {tag}' for n, st, g in ZN])
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m_[1]); no = RBUF; T2 = [q for q in T9 if not no.contains(Point(raw2(q[:2])))]; print('나무', len(T9), len(T2)); s = s[:m_.start(1)] + (json.dumps(T2) if len(T9) != len(T2) else m_[1]) + s[m_.end(1):]
open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
# ── 캠퍼스 안 차 길: 정문 → 아랫길 → 체육관 앞 → 후문 / 정문 → 도서관 갈림 ──
q_ = lambda k, rev=False, a=0, b=0: (lambda L: [tuple(L.interpolate(d).coords[0]) for d in np.linspace(a, L.length - b, max(2, round((L.length - a - b) / 6)))][::-1 if rev else 1])(RL[k])
LANES = [[G1] + q_('gate', a=2, b=4) + q_('low', a=4, b=3) + q_('gym', True, 3, 3) + q_('rgate', a=3, b=2) + [G2], [G1] + q_('gate', a=2, b=4) + q_('up', a=4, b=3) + q_('curl', a=3, b=3) + q_('low', a=RL['low'].project(Point(U(2296, -323))) + 2, b=3) + q_('gym', True, 3, 3) + q_('rgate', a=3, b=2) + [G2]]
t = open(ROOT + 'town_lanes.js', encoding='utf8', newline='').read(); n2 = '\r\n' if '\r\n' in t else '\n'; L = [l for l in t.split(n2) if 'town: "kookmin"' not in l]; e = max(i for i, l in enumerate(L) if l.startswith('];')); L[e:e] = ['  { town: "kookmin", pts: [' + ', '.join(P_(p) for p in w) + '] },' for w in LANES]; open(ROOT + 'town_lanes.js', 'w', encoding='utf8', newline='').write(n2.join(L))
F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); f = re.sub(r'((?:map_data|hanjin_ground|town_lanes)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
if '"kookmin"' not in f: f, c = re.subn(r'(const QUIET_TOWNS = new Set\(\[[^\]]*)\]', r'\1, "kookmin"]', f); assert c == 1
if '|국민대학교' not in f: a = '|국립극장|'; assert f.count(a) == 1; f = f.replace(a, a + '국민대학교|')
F['neighborhood3d.js'] = f; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]

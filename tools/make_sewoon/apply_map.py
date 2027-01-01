# 세운상가군을 게임에 넣는다(다시 돌려도 된다): python3 apply_map.py [버전]
import sys; from layout import *
VER = sys.argv[1] if len(sys.argv) > 1 else '20270314s'; tag = '// [세운상가]'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'; rd_ = lambda f: open(ROOT + f, encoding='utf8', newline='').read()
def wr(f, t): open(ROOT + f, 'w', encoding='utf8', newline='').write(t)
s = rd_('map_data.js'); nl = '\r\n' if '\r\n' in s else '\n'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
off = lambda e: f', crosswalk{e}: false, signal{e}: false'
rows, SEG = [], []
def row(a, b, w, sw, ex, nm): SEG.append((a, b)); rows.append(f'  {{ a: {pr(a)}, b: {pr(b)}, width: {w:g}, sidewalk: {sw:g}, {ex} }}, {tag} {nm}')
MID = {JW, JE, EW, EE, MW, ME, TW, TE}
for nm, p, ow in SIDE:
    for a, b in zip(p, p[1:]): row(a, b, 9, 2, f'oneway: {ow}, lanes: 1, noLamp: true' + off('A') + off('B'), nm)
def chain(nm, p, w, sw, ex):
    for a, b in zip(p, p[1:]): row(a, b, w, sw, ex + (off('A') if a in MID else '') + (off('B') if b in MID else ''), nm)
chain('마른내로', MAIN['마른내로'], 18, 6, 'lanes: 4'); chain('충무로', MAIN['충무로'], 18, 5, 'lanes: 4')
chain('종로', [(-4413.4, -2751.8), JW, JE, (-3643.4, -2806.7)], 36, 8, 'lanes: 8'); chain('을지로', [(-4071.7, -2058.1), EW, EE, (-3699.6, -2080.3)], 24, 8, 'lanes: 6'); chain('퇴계로', [(-4208.8, -1128.6), TW, TE, (-3772.5, -1255.1)], 30, 10, 'lanes: 6'); chain('창경궁로', [(-3562.1, -1725.), MX, (-3549.9, -1538.9)], 19, 5, 'oneway: 1, lanes: 4')
OLD = [((-4413.4, -2751.8), (-4039.9, -2776.8)), ((-4039.9, -2776.8), (-4014.6, -2778.5)), ((-4014.6, -2778.5), (-3935.3, -2784.5)), ((-3935.3, -2784.5), (-3643.4, -2806.7)), ((-4071.7, -2058.1), (-3946.2, -2065.6)), ((-3946.2, -2065.6), (-3699.6, -2080.3)), ((-4208.8, -1128.6), (-3864.3, -1228.5)), ((-3864.3, -1228.5), (-3772.5, -1255.1)), ((-3562.1, -1725.), (-3549.9, -1538.9))]
fr = lambda a, b: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in b))); KS = {fr(*q) for q in OLD + SEG}; hit = []
def rf(l):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]', l)
    if q and fr((q[1], q[2]), (q[3], q[4])) in KS: hit.append(l); return None
    return l
edit('ROAD_SEGMENTS', rf, rows); print('지운 도로', len(hit), '/', len(OLD))
C = json.load(open(HERE + '/centers.json')); ID = 4000
NM = [('north', '세운상가', 'place_세운상가', '상가', 8, 0), ('mid', '청계·대림상가', 'place_세운_청계대림상가', '상가', 12, 0), ('sam', '삼풍상가·호텔PJ', 'place_세운_삼풍PJ', '상가', 14, 0), ('south', '인현·진양상가', 'place_세운_인현진양상가', '상가', 17, 0), ('alleyN', '세운상가 골목 북쪽', 'place_세운_골목북', '기타', 3, 1), ('alleyS', '세운상가 골목 남쪽', 'place_세운_골목남', '기타', 3, 1), ('signs', '세운상가 간판', 'place_세운_간판', '기타', 1, 1)]
pl = [f'  {{ id: {ID + i}, name: "{n}", floors: {f}, type: "{t}", x: {C[k][0]}, z: {C[k][1]}, y: {round(-nat(*C[k]), 2):g}, ' + ('noLabel: true, ' if h else '') + f'model: "models/{g}.glb", ver: "{VER[-5:]}", rotationDeg: 0, scaleRatio: {S:g}, terrain: "baked" }}, {tag}' for i, (k, n, g, t, f, h) in enumerate(NM)]
def pf(l):
    q = re.match(r'\s*\{ id: (\d+), .*?model: "([^"]*)"', l)
    if q and 'place_세운' in q[2]: return None
    q = re.match(r'\s*\{ id: (\d+),', l)
    if q and ID <= int(q[1]) < ID + len(NM): raise SystemExit('번호 겹침: ' + l[:120])
    return l
edit('PLACES', pf, pl)
ring = lambda g: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(.8).exterior.coords)[:-1]) + ']'; fld = Qs(40, 300, -2750, -2460).intersection(Polygon([(-3960, -2762), (-3698, -2772), (-3688, -2508), (-3945, -2464)])).difference(RB); Z_ = unary_union([ALL, fld.buffer(.1), Polygon([(-4161, -2374), (-4000, -2374), (-4000, -2194), (-4161, -2194)]).difference(RB), Polygon([(-3840, -1782), (-3766, -1784), (-3760, -1696), (-3836, -1694)])]).difference(RB)
edit('FILL_ZONES', lambda l: None if 'name: "세운상가 블록"' in l else l, [f'  {{ name: "세운상가 블록", style: "empty", pts: {ring(g)} }}, {tag}' for g in geoms(Z_, 40)]); wr('map_data.js', s)
# ── 데크 위를 걷는 행인 길 ──
g = rd_('glb_walks.js'); W = json.load(open(HERE + '/walks.json')); F = {k: f for k, _, f, *_ in NM}; A, B = '  // [세운상가 시작]', '  // [세운상가 끝]'; g = re.sub(re.escape(A) + r'.*?' + re.escape(B) + r'\r?\n', '', g, flags=re.S); n2 = '\r\n' if '\r\n' in g else '\n'
t = n2.join([A] + [f'  "{F[k]}.glb": [' + n2 + n2.join(f'    {{ name: "{q["name"]}", kind: "{q["kind"]}", w: {q["w"]:g}, pts: {json.dumps(q["pts"], separators=(",", ":"))} }},' for q in L) + n2 + '  ],' for k, L in W.items()] + [B]) + n2
h = 'export const GLB_WALKS = {' + n2; assert h in g; wr('glb_walks.js', g.replace(h, h + t, 1))
n = rd_('neighborhood3d.js'); wr('neighborhood3d.js', re.sub(r'((?:map_data|glb_walks)\.js\?v=)\w+', r'\g<1>' + VER, n)); i = rd_('index.html'); wr('index.html', re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, i))

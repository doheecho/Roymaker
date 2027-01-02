# 땅 높이 자료(walkerhill_ground_data.js)와 도로·장소·나무를 게임에 넣는다. 다시 돌려도 된다: python3 apply_map.py [버전]
import gzip, base64, sys, re
from layout import *
VER = sys.argv[1] if len(sys.argv) > 1 else '20270333a'; tag = '// [워커힐]'; etag = '// [워커힐 강변북로]'
def cm(A_): D = np.round(A_ * 20).astype(np.int32) * 5; D = np.hstack([D[:, :1], np.diff(D, axis=1)]); return base64.b64encode(gzip.compress(D.astype('<i2').tobytes(), 9, mtime=0)).decode()
rd = lambda p: open(ROOT + p, encoding='utf8', newline='').read()
def wr(p, t): open(ROOT + p, 'w', encoding='utf8', newline='').write(t)
o = dict(o=[GX, GZ, CELL, NX, NZ], O=cm(np.where(W > 0, H, 0)), W=cm(W))
t = '// 워커힐 일대(호텔·더글라스하우스·골프클럽·애스톤하우스·아차산로) 땅 높이 (tools/make_walkerhill/apply_map.py로 만든 파일 — 손으로 고치지 않는다)\n// o: 네모 [x, z, 칸, 가로, 세로](raw), O: 높이, W: 비중(0이면 원래 지형)\nexport const WALKERHILL_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; wr('walkerhill_ground_data.js', t); print('땅 자료 KB', len(t) // 1024)
h = rd('hanjin_ground.js')
if 'WALKERHILL_GROUND' not in h:
    def ins(a, new, after=False):
        global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
    ins('import { DDP_GROUND as DP }', f'import {{ WALKERHILL_GROUND as WK }} from "./walkerhill_ground_data.js?v={VER}"; // 워커힐 일대(호텔 언덕·아차산로 비탈 전체)\n')
    ins('// DDP: 둘레 길 높이', '''// 워커힐: 호텔 언덕·단지 길·아차산로 높이를 통째로 정한다(건물은 터 위에 하나씩 놓여서 부지 안쪽 자료가 없다). 멀어지면 원래 지형으로 돌아간다
const [wkx, wkz, wkc, wkcols, wkrows] = WK.o;
let WKO = null, WKW = null;
try { [WKO, WKW] = await Promise.all([grid(WK.O, wkcols), grid(WK.W, wkcols)]); } catch (e) { console.warn("[워커힐] 땅 데이터를 못 읽어 원래 지형을 쓴다", e); WKO = null; }
const WK_BOX = WKO ? [wkx, wkz, wkx + (wkcols - 1) * wkc, wkz + (wkrows - 1) * wkc] : null; // raw
const wkW = (x, z) => (WK_BOX && x > WK_BOX[0] && x < WK_BOX[2] && z > WK_BOX[1] && z < WK_BOX[3] ? bil(WKW, wkcols, wkrows, (x - wkx) / wkc, (z - wkz) / wkc) : 0);
const wkO = (x, z) => bil(WKO, wkcols, wkrows, (x - wkx) / wkc, (z - wkz) / wkc);
const wkRegion = (x, z) => (wkW(x, z) <= 0.02 ? null : -40000 - Math.round((wkO(x, z) + 60) / 0.9));

''')
    ins('if (!geumbukInside(x, z)) return ', 'wkRegion(x, z) ?? ', True); ins('].filter(Boolean); // 단지별', ', WK_BOX'); ins('export function hanjinWeight(x, z) {\n', '  const wk = wkW(x, z);\n  if (wk > 0) return wk;\n', True)
    for f in ('hanjinOuterY1', 'hanjinGroundY1'): ins(f'function {f}(x, z, base) {{\n', '  const wk = wkW(x, z);\n  if (wk > 0) return base + (wkO(x, z) - base) * wk;\n', True)
h = re.sub(r'(walkerhill_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); wr('hanjin_ground.js', h)
# ── map_data.js ──
s = rd('map_data.js'); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
def edit(name, fn, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K = [k for k in (fn(l) for l in L) if k is not None]
    if add and not K[-1].rstrip().endswith((',', '[')) and '//' not in K[-1]: K[-1] += ','
    print(name, len(L), '→', len(K), '+', len(add)); s = s[:i] + nl.join(K + add) + s[e:]
AB = re.compile(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\]'); fr = lambda a, b: frozenset((tuple(map(float, a)), tuple(map(float, b))))
out = []
for r in ROADS:
    off = 'crosswalkA: false, crosswalkB: false, signalA: false, signalB: false, ' if r.key not in ACH else ''
    for i, (a, b, k) in enumerate(r.segs):
        c = off or ('signalA: false, signalB: false, ' + ('crosswalkA: false, ' if r.key == 'AM' and i == 0 else '') + ('crosswalkA: false, crosswalkB: false, ' if r.key == 'AN' else ''))
        out.append(f'  {{ a: {pr(a)}, b: {pr(b)}, width: {r.w:g}' + (f', curve: {pr(k)}' if k else '') + f', sidewalk: {r.sw:g}, {r.ex}{c}lanes: {r.lanes} }}, {tag} {r.name}')
OLDF = os.path.join(HERE, 'old_roads.json')      # 지운 옛 길과 옮기기 전 강변북로(다시 돌릴 때 기준)
def in_old(a, b):        # 호텔 위를 질러가던 옛 워커힐로 두 가닥
    P = [(11300, 1215), (11650, 950), (12050, 150), (12380, -680)]; q = [(11649.8, 950), (11708.3, 791.6), (11766.8, 633.2), (11826.7, 475.3), (11894.6, 320.6), (11963.1, 166.3), (12025, 9.3), (12073.7, -152.4), (12122.2, -314.2), (12165.2, -477.4), (12201, -642.5), (12236.7, -807.5), (12275.4, -971.9), (12333.7, -1130.3), (12393.9, -1288.1), (12455.2, -1445.5), (12545.5, -1587.6)]
    k = fr(a, b); return any(k == fr(x, y) for L in (P, q) for x, y in zip(L, L[1:]))
DX = PchipInterpolator([-440, -340, -220, -100, 0, 160, 300, 412.3], [0, 2.5, 5, 7.5, 8.8, 4.5, 2, 0])      # 강변북로를 스카이뷰 자리로 옮기는 만큼(raw, 동쪽)
dx = lambda z: float(DX(z)) if -440 < z < 412.3 else 0.
if os.path.exists(OLDF): OLD = json.load(open(OLDF))
else:
    OLD = dict(gone=[], express=[])
    i = s.index('export const ROAD_SEGMENTS = ['); e = s.index(f'{nl}];', i)
    for l in s[i:e].split(nl):
        q = AB.match(l)
        if not q: continue
        a, b = (float(q[1]), float(q[2])), (float(q[3]), float(q[4]))
        if in_old(a, b): OLD['gone'].append(l)
        elif 'kind: "expressway"' in l and 12050 < a[0] < 12450 and min(a[1], b[1]) < 412.3 and max(a[1], b[1]) > -440 and (dx(a[1]) or dx(b[1])): OLD['express'].append(l)
    json.dump(OLD, open(OLDF, 'w'), ensure_ascii=False, indent=0)
print('지운 옛 길', len(OLD['gone']), '옮긴 강변북로 토막', len(OLD['express']))
mv = lambda m: f'{m[1]}: [{r1(float(m[2]) + dx(float(m[3])))}, {m[3]}]'
ex = [re.sub(r'(a|b|curve): \[([-\d.]+), ([-\d.]+)\]', mv, l.split(' //')[0].rstrip()) + ('' if l.split(' //')[0].rstrip().endswith(',') else ',') + ' ' + etag for l in OLD['express']]
kill = {fr(*[(q[1], q[2]), (q[3], q[4])]) for l in OLD['gone'] + OLD['express'] for q in [AB.match(l)]}; mine = {fr(*[(q[1], q[2]), (q[3], q[4])]) for l in out + ex for q in [AB.match(l)]}
def rf(l):
    if (tag in l or etag in l) and 'a: [' in l: return None
    q = AB.match(l); return None if q and fr((q[1], q[2]), (q[3], q[4])) in kill | mine else l
edit('ROAD_SEGMENTS', rf, out + ex)
# 아차산로와 강변북로 사이: 물로 잘못 파여 있던 만을 둑 비탈로 메운다
WB = [(12142, 345), (12143, 264), (12119, 222), (12111, 196), (12111, 182), (12122, 113), (12160, 5), (12192, -58), (12211, -88), (12240, -110), (12283, -128), (12299, -138), (12311, -151), (12319, -172)]; EB_ = [(12341, -152), (12320, -75), (12294, 0), (12270, 75), (12245, 150), (12217, 225), (12192, 300), (12176, 350)]
edit('TERRAIN_SHAPES', lambda l: None if 'name: "워커힐 아래 둑 비탈"' in l else l, ['  { name: "워커힐 아래 둑 비탈", walls: false, pts: [' + ', '.join(pr(p) for p in WB) + ', ' + ', '.join(f'[{p[0]}, {p[1]}, -48]' for p in EB_) + f'] }}, {tag}'])
# ── 장소 ── build.py가 쓴 places.json: [[이름, 파일, x, z, 높이, 종류, 층], …], 이름표: [[이름, x, z, 종류, 층], …]
PF = os.path.join(HERE, 'places.json'); PJ = json.load(open(PF)) if os.path.exists(PF) else dict(models=[], labels=[]); add_ = []
for i, (n, f, x, z, y, _) in enumerate(PJ['models']): add_.append(f'  {{ id: {7630 + i}, name: "{n}", floors: 1, type: "기타", x: {r1(x)}, z: {r1(z)}, y: {round(y - g1(x, z), 2):g}, noLabel: true, model: "models/place_{f}.glb", ver: "{VER[-4:]}", rotationDeg: 0, scaleRatio: 1.56, terrain: "baked" }}, {tag}')
for i, (n, x, z, ty, fl) in enumerate(PJ['labels']): add_.append(f'  {{ id: {7670 + i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(x)}, z: {r1(z)} }}, {tag} 이름표만')
def pf(l):
    if tag in l and 'id: ' in l: return None
    q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
    if q and 7630 <= int(q[1]) < 7710:
        if not any(f'name: "{q[2]}"' in a for a in add_): raise SystemExit('번호 겹침: ' + l[:120])
        return None
    return l
edit('PLACES', pf, add_)
# ── 나무 ── 길·건물·마당을 피해 비탈에만, 성기게
rng = np.random.default_rng(7); TF = os.path.join(HERE, 'trees.json'); prev = {tuple(q) for q in json.load(open(TF))} if os.path.exists(TF) else set()
no = unary_union([r.buf(5) for r in ROADS] + [g.buffer(6) for g, _ in PADS]); SITE = PG((11560, 190), (11560, -240), (11640, -320), (11730, -400), (11660, -560), (11720, -720), (11790, -730), (11850, -900), (12050, -960), (12180, -950), (12290, -1020), (12370, -1000), (12420, -900), (12330, -690), (12250, -600), (12060, -380), (12110, -180), (12100, -60), (12050, 200), (12000, 340), (11900, 350), (11780, 400), (11700, 330)).buffer(0); LOWER = PG((12120, 90), (12150, 0), (12200, -60), (12270, -110), (12300, -250), (12320, -400), (12350, -530), (12290, -530), (12150, -400), (12130, -300), (12195, -200), (12200, -80))
pts = []; gr = {}
def put(x, z, gap):
    k = (int(x // 30), int(z // 30))
    if any(hypot(x - a, z - b) < gap for i in (-1, 0, 1) for j in (-1, 0, 1) for a, b in gr.get((k[0] + i, k[1] + j), ())) or no.contains(Point(x, z)): return
    gr.setdefault(k, []).append((x, z)); pts.append((round(float(x), 1), round(float(z), 1)))
for r in ROADS:          # 길가 한 줄
    if r.key in ('RR', 'RC', 'FA', 'LA'): continue
    for d in np.arange(12, r.L - 8, 24):
        for sgn in (-1, 1):
            if r.key in ACH and sgn > 0: continue
            p = side(r, d, sgn * (r.w / 2 + r.sw + (6.5 if r.key not in ACH else 8)))[0]
            if SITE.contains(Point(p)) or LOWER.contains(Point(p)): put(*p, 18)
for g, gap, n in ((SITE, 19.5, 9000), (LOWER, 20, 2600)):
    b = g.bounds
    for x, z in rng.uniform((b[0], b[1]), (b[2], b[3]), (n, 2)):
        if g.contains(Point(x, z)): put(x, z, gap)
m_ = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = [q for q in json.loads(m_[1]) if tuple(q[:2]) not in prev and not no.contains(Point(q[:2]))]; json.dump(pts, open(TF, 'w'), separators=(',', ':')); print('나무', len(json.loads(m_[1])), '→', len(T9), '+', len(pts)); s = s[:m_.start(1)] + json.dumps(T9 + [list(p) for p in pts]) + s[m_.end(1):]
wr('map_data.js', s)
wr('index.html', re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, rd('index.html'))); f = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, rd('neighborhood3d.js'))
if '|그랜드워커힐' not in f: a = '|벽산평창|'; f = f.replace('벽산평창|워커힐|', '벽산평창|'); assert f.count(a) == 1; f = f.replace(a, a + '그랜드워커힐|비스타워커힐|워커힐|더글라스하우스|애스톤하우스|')
wr('neighborhood3d.js', f)
# ── 땅 무늬: 흐린 위성사진 대신 잔디·흙·포장 ── R = 잔디(1)/흙(0), G = 칠하는 세기, B = 회색 포장
import cv2
from PIL import Image
Q = 1.5; mx0, mz0, mx1, mz1 = 11470, -1180, 12620, 640; nw, nh = int((mx1 - mx0) / Q), int((mz1 - mz0) / Q); P2 = lambda g: [np.int32(np.round([((x - mx0) / Q, (z - mz0) / Q) for x, z in q.exterior.coords])) for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon']
R_, G_, B_ = [np.zeros((nh, nw), np.float32) for _ in range(3)]; area = unary_union([REGION.buffer(-14), LOWER.buffer(6), PG(*WB, *EB_).buffer(4), PG((12505, -950), (12540, -950), (12575, -1040), (12600, -1120), (12540, -1150), (12515, -1040))]).difference(PG((11200, 500), (11940, 500), (11940, 1400), (11200, 1400))); cv2.fillPoly(G_, P2(area), .5); cv2.fillPoly(G_, P2(unary_union([b.buffer(9) for b in B.values()] + [r.buf(5) for r in ROADS]).intersection(area)), .8); G_ = cv2.GaussianBlur(G_, (0, 0), 9)
nz = cv2.resize(np.random.default_rng(3).random((nh // 26, nw // 26)).astype(np.float32), (nw, nh), interpolation=cv2.INTER_CUBIC); nz2 = cv2.resize(np.random.default_rng(4).random((nh // 9, nw // 9)).astype(np.float32), (nw, nh), interpolation=cv2.INTER_CUBIC); R_ = np.clip(1.05 - np.clip((nz * .65 + nz2 * .35 - .58) * 3.2, 0, .85), 0, 1)
PV = [PG((11752, -128), (11770, -120), (11768, -190), (11766, -200), (11756, -160)), Point(11923, -95).buffer(32), PG((11868, -100), (11958, -100), (11964, 70), (11952, 100), (11930, 92), (11908, 56), (11880, 20), (11874, -50)), PG((12040, -415), (12082, -398), (12064, -300), (12024, -300)), PG((11958, -292), (11985, -298), (12005, -276), (11975, -262)), PG((12120, -560), (12150, -575), (12176, -536), (12157, -512)), PG((11752, 108), (11772, 100), (11800, 112), (11786, 130), (11762, 143)), PG((11742, 308), (11800, 262), (11852, 262), (11872, 284), (11860, 308), (11800, 306)), PG((11562, 178), (11560, 150), (11612, 98), (11640, 92), (11646, 185)), PG((11622, -607), (11650, -622), (11656, -598), (11626, -575)), PG((12182, -405), (12250, -398), (12250, -380), (12225, -360), (12216, -302), (12178, -306)), PG((11812, -205), (11790, -190), (11786, -130), (11820, -95), (11838, -100), (11822, -170)), PG((12240, -972), (12262, -960), (12272, -925), (12232, -932)), PG((11945, -940), (11920, -900), (12030, -945))]
PV = [g if i in (1, 2) else g.buffer(-3.5) for i, g in enumerate(PV)]
for g in PV[:-1]: cv2.fillPoly(R_, P2(g), 0); cv2.fillPoly(B_, P2(g), 1)
for g in PV[:-1]: cv2.fillPoly(G_, P2(g), 1)
im = Image.fromarray(np.uint8(np.clip(np.dstack([R_, G_, B_]), 0, 1) * 255)); os.makedirs(ROOT + 'img/ground', exist_ok=True); im.save(ROOT + 'img/ground/walkerhill.webp', lossless=True, method=6); print('땅 무늬 KB', os.path.getsize(ROOT + 'img/ground/walkerhill.webp') // 1024, im.size)
s = rd('map_data.js'); edit('GROUND_SPLATS', lambda l: None if tag in l or 'name: "워커힐"' in l else l, [f'  {{ name: "워커힐", mask: "img/ground/walkerhill.webp", box: [{mx0}, {mz0}, {mx1}, {mz1}] }}, {tag}']); wr('map_data.js', s)
# ── 강 자료: 메운 만을 물·둔치 윤곽에서 도려낸다(tools/make_rivers.py·make_riverside를 다시 돌리면 되살아나니 그 뒤에 이 스크립트를 한 번 더) ──
r0 = rd('river_data.js'); nl2 = '\r\n' if '\r\n' in r0 else '\n'; L = r0.split(nl2); cut_ = 0
for i, l in enumerate(L):
    if not (l.startswith('{"n":"한강"') and '12188.7,20.6,' in l and '12143.8,184.4,' in l): continue
    tail = ',' if l.rstrip().endswith(',') else ''; q = json.loads(l.rstrip().rstrip(',')); p = [tuple(q['p'][k:k + 3]) for k in range(0, len(q['p']), 3)]; ew = list(q.get('ew', '')); n = len(p); ix = {v[:2]: k for k, v in enumerate(p)}
    a, b = ((12338.8, -133.9), (12302.6, -133.9)) if q['k'] == 'b' else ((12172.1, 343.5), (12338.8, -133.9)); a, b = ix[a], ix[b]; step = [(a + k) % n for k in range(1, (b - a) % n)]
    if (12188.7, 20.6) not in {p[k][:2] for k in step}: raise SystemExit('강 조각 차례가 다르다')
    if ew: ew[a] = '1' if q['k'] == 'b' else '1'
    q['p'] = [c for k, v in enumerate(p) if k not in step for c in v]
    if ew: q['ew'] = ''.join(c for k, c in enumerate(ew) if k not in step)
    L[i] = json.dumps(q, ensure_ascii=False, separators=(',', ':')) + tail; cut_ += 1
print('고친 강 조각', cut_)
if cut_:
    wr('river_data.js', nl2.join(L))
    for n in ('neighborhood3d.js', 'map_editor.html'): wr(n, re.sub(r'(river_data\.js\?v=)\w+', r'\g<1>' + VER, rd(n)))

# 서울숲 일대: 땅 높이 자료(seoulsup_ground_data.js)와 도로·장소·공원·정류장·차 길을 게임에 넣는다. 다시 돌리면 예전 줄([서울숲])을 지우고 새로 넣는다
# 쓰는 법: python3 apply_map.py [버전]   — GLB를 만든 다음. 좌표는 모두 coord.py를 거쳐 브이월드 기준 raw로 쓴다
import gzip, base64, sys
VER = sys.argv[1] if len(sys.argv) > 1 else '20270401a'; sys.argv = sys.argv[:1]
from zone import *; from land import GARDEN, T_, CULTLOT, LAWN
from struct_ import holes
import houses, land
from scipy.ndimage import minimum_filter
ORG = json.load(open(os.path.join(land.OUT, '_org.json'))); tag = '// [서울숲]'
def cm(A): D_ = np.round(A * 100).astype(np.int32); D_ = np.hstack([D_[:, :1], np.diff(D_, axis=1)]); return base64.b64encode(gzip.compress(D_.astype('<i2').tobytes(), 9, mtime=0)).decode()
bits = lambda B: base64.b64encode(gzip.compress(np.packbits(B.astype(np.uint8).ravel()).tobytes(), 9, mtime=0)).decode()
vpoly = lambda g: affinity.affine_transform(g, [1.0050455, -4.14986425e-4, 4.16744656e-4, 1.00930369, 2.06093442, -14.4775411]); SV_ = vpoly(SITE); BV = vpoly(BIG)
# ── 부지 안(raw 2 간격) ──
Q = 2; b = SV_.bounds; T0, S0 = int(b[0] // 2) * 2 - 6, int(b[1] // 2) * 2 - 6; C2, R2 = int((b[2] - T0) / Q) + 5, int((b[3] - S0) / Q) + 5; gx, gz = np.meshgrid(T0 + Q * np.arange(C2), S0 + Q * np.arange(R2)); BF = shapely.contains_xy(SV_, gx, gz); near = shapely.contains_xy(SV_.buffer(5), gx, gz)
k_ = v2k(np.stack([gx[near], gz[near]], -1)); FL = np.full(gx.shape, -48.0); FL[near] = np.concatenate([TIN.at(k_[i:i + 200000, 0], k_[i:i + 200000, 1]) for i in range(0, len(k_), 200000)]) + UP; OT = np.full(gx.shape, -99.); OT[near] = H(k_[:, 0], k_[:, 1])
BM = shapely.contains_xy(SV_.buffer(-3.4), gx, gz) | (BF & (OT > FL - .3)); LO = minimum_filter(np.where(near, FL, 99), 3) - .6; LO = np.where(LO > 50, FL - .6, LO); pk = shapely.contains_xy(vpoly(unary_union(POND + [MIRROR]).buffer(2)), gx, gz); LO[pk] -= 2.2
def ground_at(x, z): j, i = (x - T0) / Q, (z - S0) / Q; assert j == int(j) and i == int(i), (x, z); i, j = int(i), int(j); return float(LO[i, j]) if BM[i, j] else float(H(*[np.array([v]) for v in v2k((x, z))])[0])
# ── 둘레 길(raw 3 간격) ──
C_ = 3; b = BV.buffer(14).bounds; ox, oz = floor(b[0]), floor(b[1]); nc, nr = int((b[2] - ox) / C_) + 2, int((b[3] - oz) / C_) + 2; ax, az = np.meshgrid(ox + C_ * np.arange(nc), oz + C_ * np.arange(nr)); d = shapely.distance(BV, shapely.points(ax, az)); W = np.clip(1 - d / 6, 0, 1); m = d < 14; q = v2k(np.stack([ax[m], az[m]], -1)); O = np.zeros(ax.shape); O[m] = H(q[:, 0], q[:, 1])
if __name__ == '__main__':
    rg = [[[round(x, 1), round(y, 1)] for x, y in list(Polygon(g.exterior).simplify(.25).exterior.coords)[:-1]] for g in geoms(SV_, 60)]; HL = [[[round(x, 1), round(y, 1)] for x, y in list(vpoly(h).exterior.coords)[:-1]] for h in holes()]
    o = dict(i=[T0, S0, Q, C2, R2], m=[T0, S0, Q, C2, R2], o=[ox, oz, C_, nc, nr], fit=[0, 0, 1], F=bits(BF), M=bits(BM), I=cm(LO), J=cm(FL - .45), O=cm(O), W=cm(W), edge=rg[0], rings=rg[1:], holes=HL)
    t = '// 서울숲·강변북로·성수동 일대 땅 높이 (tools/make_seoulsup/apply_map.py로 만든 파일 — 손으로 고치지 않는다). 좌표는 브이월드 기준 raw\n// i/m: 부지 안(raw 2) I=GLB 바로 밑, J=걷는 바닥. o: 둘레 길(raw 3) O=높이, W=비중. edge/rings: 부지 둘레, holes: 지하차도·무지개터널 어귀로 뚫는 땅\nexport const SEOULSUP_GROUND = ' + json.dumps(o, separators=(',', ':')) + ';\n'; open(ROOT + 'seoulsup_ground_data.js', 'w', encoding='utf8').write(t); print('땅 자료', len(t) // 1024, 'KB')
    h = open(ROOT + 'hanjin_ground.js', encoding='utf8', newline='').read()
    if 'SEOULSUP_GROUND' not in h:
        def ins(a, new, after=False):
            global h; assert h.count(a) == 1, (h.count(a), a); h = h.replace(a, a + new if after else new + a)
        ins('import { PYEONGCHANG_GROUND as PC }', f'import {{ SEOULSUP_GROUND as SU }} from "./seoulsup_ground_data.js?v={VER}"; // 서울숲·강변북로·성수동 서쪽(길로 나뉜 부지 안쪽 + 길 둘레)\n'); ins('const INNER_DATA = [', '["서울숲", SU], ', True)
        ins('// 평창동: 새로 놓은 평창문화로와', '''// 서울숲: 강변북로·성수대교 북단·뚝섬로·광나루로·왕십리로와 공원 둘레 높이. 범위를 벗어나면 원래 지형으로 돌아간다
const [sux, suz, suc, sucols, surows] = SU.o;
let SUO = null, SUW = null;
try { if (INNER.some((t) => t.name === "서울숲")) [SUO, SUW] = await Promise.all([grid(SU.O, sucols), grid(SU.W, sucols)]); } catch (e) { console.warn("[서울숲] 둘레 땅 데이터를 못 읽어 원래 지형을 쓴다", e); SUO = null; }
const SU_BOX = SUO ? [sux, suz, sux + (sucols - 1) * suc, suz + (surows - 1) * suc] : null; // raw
const suIn = (x, z) => SU_BOX && x > SU_BOX[0] && x < SU_BOX[2] && z > SU_BOX[1] && z < SU_BOX[3];
const suWo = (x, z) => (suIn(x, z) ? bil(SUW, sucols, surows, (x - sux) / suc, (z - suz) / suc) : 0);
const suW = (x, z) => (suIn(x, z) && !innerAt(x, z) ? suWo(x, z) : 0);
const suO = (x, z) => bil(SUO, sucols, surows, (x - sux) / suc, (z - suz) / suc);
const suY = (x, z, y, w) => y + (suO(x, z) - y) * w;
const suRegion = (x, z) => (suW(x, z) <= 0.02 || INNER.some((t) => t.inside(x, z)) ? null : -42000 - Math.round((suO(x, z) + 60) / 0.6));

''')
        ins('if (!geumbukInside(x, z)) return ', 'suRegion(x, z) ?? ', True); ins('].filter(Boolean); // 단지별', ', SU_BOX'); ins('const xw = Math.max(', 'suW(x, z), ', True); ins('SAMBU_GROUND.holes || []', '[...(', False); h = h.replace('[...(SAMBU_GROUND.holes || []', '[...(SAMBU_GROUND.holes || []), ...(SU.holes || [])]', 1)
        ins('export function hanjinOuterY(x, z, base) {', ' { const su = suWo(x, z); if (su > 0) return suY(x, z, base, su); }', True); ins('export function hanjinGroundY(x, z, base) {', ' { const su = suW(x, z); if (su > 0) return suY(x, z, base, su) - (INNER.some((q) => q.outline(x, z)) ? 0.1 : 0); }', True)
    h = re.sub(r'(seoulsup_ground_data\.js\?v=)\w+', r'\g<1>' + VER, h); open(ROOT + 'hanjin_ground.js', 'w', encoding='utf8', newline='').write(h)
    s = open(ROOT + 'map_data.js', encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'; r1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{r1(p[0])}, {r1(p[1])}]'
    def edit(name, fn, add):
        global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); K_ = [k for k in (fn(l) for l in L) if k is not None]
        if add and not K_[-1].split('//')[0].rstrip().endswith((',', '[')): q = K_[-1].split('//', 1); K_[-1] = q[0].rstrip() + ',' + (' //' + q[1] if len(q) > 1 else '')
        print(name, len(L), '→', len(K_), '+', len(add)); s = s[:i] + nl.join(K_ + add) + s[e:]
    # ── 지울 옛 도로(old_roads.json: 만들기 전에 뽑아 둔 양 끝 좌표) ──
    fr = lambda a, c: frozenset((tuple(round(float(v), 1) for v in a), tuple(round(float(v), 1) for v in c))); OLD = json.load(open(os.path.join(HERE, 'old_roads.json'))); KS = {fr(*q) for q in OLD}; dead = {tuple(p) for q in OLD for p in q}; rx = re.compile(r'(\s*\{ a: )\[([-\d.]+), ([-\d.]+)\](, b: )\[([-\d.]+), ([-\d.]+)\]')
    LV = [LineString(k2v(np.array(r.line.coords))) for r in R]; ends = [k2v(p) for r in R for p in (r.line.coords[0], r.line.coords[-1])]; CUT = {id(r): [] for r in R}; i0 = s.index('export const ROAD_SEGMENTS'); i1 = s.index(f'{nl}];', i0); SNAP = {}
    alive = [m for l in s[i0:i1].split(nl) if tag not in l and (m := rx.match(l)) and fr((m[2], m[3]), (m[5], m[6])) not in KS]; AE = {(float(a), float(b_)) for m in alive for a, b_ in ((m[2], m[3]), (m[5], m[6]))}
    for p in sorted(AE & dead):                            # 지운 길에 붙어 있던 남는 길 끝 → 새 길로 옮겨 붙인다
        q = np.array(p)
        if min(np.hypot(*(q - e)) for e in ends) < 14: continue
        j = min((j for j, r in enumerate(R) if r.mode == '' or r.mode == 'deck'), key=lambda j: LV[j].distance(Point(p))); dd = LV[j].distance(Point(p)); c = LV[j].interpolate(LV[j].project(Point(p))); print('  남는 길 끝', p, R[j].name, round(dd, 1))
        if dd < 40: SNAP[p] = (c.x, c.y); CUT[id(R[j])].append(R[j].line.project(Point(v2k((c.x, c.y)))))
    for r in R:                                            # 새 길끼리: 남의 중간에 닿는 끝 → 그 자리에서 나눈다
        for p in (r.line.coords[0], r.line.coords[-1]):
            for w in R:
                if w is not r and w.mode == r.mode == '' or (w is not r and w.mode == r.mode): x = w.line.project(Point(p)); (w.line.distance(Point(p)) < 3 and 14 < x < w.L - 14 and CUT[id(w)].append(x))
    def split(r):                                          # 2차 곡선 토막을 자른다
        o = []; acc = 0
        for a, b_, k in r.segs:
            l = LineString(bez(a, b_, k, 40)); ts = sorted({round(x - acc, 1) for x in CUT[id(r)] if 7 < x - acc < l.length - 7}); acc += l.length; cur = (np.array(a), np.array(k if k else (np.add(a, b_) / 2)), np.array(b_)); t0 = 0
            for t in ts:
                f = t / l.length; u = (f - t0) / (1 - t0); A, C, B_ = cur; p, q_ = A + (C - A) * u, C + (B_ - C) * u; M_ = p + (q_ - p) * u; o.append((A, M_, p if k else None)); cur = (M_, q_, B_); t0 = f
            o.append((cur[0], cur[2], cur[1] if k else None))
        return o
    rd = []; JN_ = [np.array(k2v(c)) for c in ends for c in []]
    for r in R:
        G_ = split(r); n = len(G_)
        for i, (a, b_, k) in enumerate(G_):
            f = ''
            if r.mode:
                da, db = [float(r.f(np.array([r.line.project(Point(p))]))[0]) for p in (a, b_)]; f += f', elevA: 1, elevB: 1, deckA: {r1(da)}, deckB: {r1(db)}'
            if r.mode == 'tunnel': f += ', noWall: "LR", tunnel: true, noPier: true, noLamp: true'
            if i == 0 and r.nodeA: f += f', nodeA: {pr(k2v(r.nodeA))}'
            if i == n - 1 and r.nodeB: f += f', nodeB: {pr(k2v(r.nodeB))}'
            for e, ok in (('A', i == 0 and 'A' in r.cross), ('B', i == n - 1 and 'B' in r.cross)): f += '' if ok else f', crosswalk{e}: false, signal{e}: false'
            ex = (', ' + r.ex.strip().rstrip(',')) if r.ex.strip() else ''
            rd.append(f'  {{ a: {pr(k2v(a))}, b: {pr(k2v(b_))}, width: {r.w:g}' + (f', curve: {pr(k2v(k))}' if k is not None else '') + f', sidewalk: {r.sw:g}, lanes: {max(1, r.lanes)}{ex}{f} }}, {tag} {r.name}')
    hit = []
    def rf(l):
        if tag in l: return None
        q = rx.match(l)
        if not q: return l
        a, b_ = (float(q[2]), float(q[3])), (float(q[5]), float(q[6]))
        if fr(a, b_) in KS: hit.append(1); return None
        if (a in SNAP or b_ in SNAP): return f'{q[1]}{pr(SNAP.get(a, a))}{q[4]}{pr(SNAP.get(b_, b_))}' + l[q.end():]
        return l
    edit('ROAD_SEGMENTS', rf, rd); print('지운 도로', len(hit), '/', len(KS))
    # ── 장소 ──
    add_ = []; ID0 = 5600; names = sorted(ORG)
    import subprocess                                    # 모델 파일이 그대로인 것은 예전 ver를 지킨다(휴대폰이 다시 받지 않게)
    _ch = subprocess.run(['git', '-c', 'core.quotepath=off', 'status', '--porcelain', '--', 'models'], cwd=ROOT, capture_output=True, text=True).stdout + subprocess.run(['git', '-c', 'core.quotepath=off', 'diff', '--name-only', 'origin/main', '--', 'models'], cwd=ROOT, capture_output=True, text=True).stdout; OV = {m[1]: m[2] for m in re.finditer(r'model: "models/place_([^"]+)\.glb"[^\n]*ver: "(\w+)"', s)}; ver_ = lambda n: VER[-5:] if f'place_{n}.glb' in _ch or n not in OV else OV[n]
    LBL = [(*q, '아파트' if re.search(r'\d+동|[AB]동', q[0]) else '학교' if '학교' in q[0] else '공원' if '공원' in q[0] and '주차장' not in q[0] and '체육' not in q[0] else '상가' if '트리마제 상가' == q[0] or '디타워' in q[0] else '기타') for f in ('labels_towers.json', 'labels_park.json') for q in json.load(open(os.path.join(HERE, f)))]; cen = {n.replace(' ', ''): (n, fl, ty) for n, _, _, fl, ty in LBL}
    for i, n in enumerate(names):
        x, z = ORG[n]; yy = round(D0 - ground_at(x, z), 2); add_.append(f'  {{ id: {ID0 + i}, name: "{n}", floors: 1, type: "기타", x: {x:g}, z: {z:g}, y: {yy:g}, noLabel: true, noBox: true, model: "models/place_{n}.glb", rotationDeg: 0, scaleRatio: {SV:g}, terrain: "baked", ver: "{ver_(n)}" }}, {tag}')
    i = 5700
    for n, x, z, fl, ty in LBL + [(q[0], q[1], q[2], 2, '식당' if q[3] in 'cf' else '편의점' if q[3] == 'v' else '상가') for q in houses.SH if q[0] in houses.LABEL]: p = k2v((x, z)); add_.append(f'  {{ id: {i}, name: "{n}", floors: {fl}, type: "{ty}", x: {r1(p[0])}, z: {r1(p[1])}, noBox: true }}, {tag} 이름표만'); i += 1
    IDS = set(range(ID0, ID0 + len(names))) | set(range(5700, i)); print('장소 번호', ID0, ID0 + len(names) - 1, 5700, i - 1); assert len(names) < 100
    SW_ = [(r, l) for r, l in zip(R, LV) if r.sw >= 4]
    def pf(l):
        if tag in l: return None
        q = re.match(r'\s*\{ id: (\d+), name: "([^"]*)"', l)
        if not q: return l
        if int(q[1]) in IDS: raise SystemExit('번호 겹침: ' + l[:140])
        if '버스정류장' in l:
            m = re.search(r'x: ([-\d.]+), z: ([-\d.]+)', l); p = np.array((float(m[1]), float(m[2])))
            if BV.buffer(25).contains(Point(p)):
                r, ln = min(SW_, key=lambda a: abs(a[1].distance(Point(p)) - a[0].w / 2 - 2)); t = np.clip(ln.project(Point(p)), 12, ln.length - 12); a, b_ = [np.array(ln.interpolate(t + e).coords[0]) for e in (-1, 1)]; u = (b_ - a) / np.hypot(*(b_ - a)); n = np.array((-u[1], u[0])); c = (a + b_) / 2; n = n if (p - c) @ n > 0 else -n; c = c + n * (r.w / 2 + r.sw - 1.3); mr = re.search(r'rotationDeg: ([-\d.]+)', l); o_ = float(mr[1]); th = -degrees(atan2(u[1], u[0])); th = min((th + 180 * k for k in range(-3, 4)), key=lambda v: abs(v - o_)); 
                if np.hypot(*(c - p)) > 16: return l
                print('정류장', q[1], p, '→', c.round(1), o_, round(th, 1), r.name); l = l.replace(m[0], f'x: {r1(c[0])}, z: {r1(c[1])}', 1).replace(mr[0], f'rotationDeg: {r1(th)}', 1)
        return l
    edit('PLACES', pf, add_); ring_ = lambda g, t=1.2: '[' + ', '.join(pr(v) for v in list(Polygon(g.exterior).simplify(t).exterior.coords)[:-1]) + ']'
    edit('FILL_ZONES', lambda l: None if tag in l else l, [f'  {{ name: "서울숲 일대", style: "empty", pts: {ring_(BV, 2)} }}, {tag}'])
    SP = PARK.union(ECO).buffer(3).buffer(-3); edit('PARKS', lambda l: None if tag in l else l, [f'  {{ id: {5770 + i_}, name: "{n}", noPaint: true, pts: {ring_(vpoly(max(geoms(g, 1), key=lambda q: q.area)), 2)} }}, {tag}' for i_, (n, g) in enumerate((('서울숲', SP), ('뚝섬유수지공원', WET)))])
    m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T9 = json.loads(m.group(1)); T2_ = [t for t in T9 if not BV.contains(Point(t[:2]))]; print('나무', len(T9), len(T2_)); s = s[:m.start(1)] + (json.dumps(T2_) if len(T2_) != len(T9) else m.group(1)) + s[m.end(1):]; open(ROOT + 'map_data.js', 'w', encoding='utf8', newline='').write(s)
    import struct as _st                                 # 스카이뷰 목록에 모델 범위를 미리 적어 둔다(테두리 거리로 불러오게). 그림은 푸시 뒤 자동 작업이 그린다
    fj = ROOT + 'img/skyview/skyview.json'; J = json.load(open(fj, encoding='utf8'))
    for n in names:
        d = open(f'{land.OUT}/{n}.glb', 'rb').read(); g_ = json.loads(d[20:20 + _st.unpack('<I', d[12:16])[0]]); A = [g_['accessors'][p['attributes']['POSITION']] for m_ in g_['meshes'] for p in m_['primitives']]; lo, hi = [f([a_[k] for a_ in A], 0) for f, k in ((np.min, 'min'), (np.max, 'max'))]; J.setdefault(f'models/place_{n}.glb', dict(file=f'img/skyview/place_{n}.webp', hash='')).update(minX=round(lo[0], 3), minZ=round(lo[2], 3), width=round(hi[0] - lo[0], 3), depth=round(hi[2] - lo[2], 3))
    open(fj, 'w', encoding='utf8').write(json.dumps(J, ensure_ascii=False, indent=1) + ('\n' if open(fj, encoding='utf8').read().endswith('\n') else ''))
    F = {n: open(ROOT + n, encoding='utf8', newline='').read() for n in ('index.html', 'neighborhood3d.js')}; F['index.html'] = re.sub(r'(neighborhood3d\.js\?v=)\w+', r'\g<1>' + VER, F['index.html']); f = re.sub(r'((?:map_data|hanjin_ground)\.js\?v=)\w+', r'\g<1>' + VER, F['neighborhood3d.js'])
    if '|서울숲(?!푸)' not in f: a = '|평창문화로|크래스빌|'; assert f.count(a) == 1; f = f.replace(a, '|평창문화로|서울숲(?!푸)|갤러리아포레|트리마제|아크로서울|디타워서울|언더스탠드|성수|성동구민|국민은행서울숲|뚝|무지개터널|응봉교교차로|강변북로|SK주유소|크래스빌|')
    a = '    if (place.terrain === "baked" && place.noBox && place.noLabel) return;'; f = f.replace(a, '    if (!place.model && place.noBox) return; // 이름표만 있는 가게·동(건물은 블록 GLB가 그린다)\n' + a, 1) if '이름표만 있는 가게·동' not in f else f
    F['neighborhood3d.js'] = f; [open(ROOT + n, 'w', encoding='utf8', newline='').write(v) for n, v in F.items()]

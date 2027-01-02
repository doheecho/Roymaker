# 버스정류장: 서울시 정류소 위치표 자리로 옮기고, 지도 안에 없던 정류장을 모두 넣는다. "// [정류소]" 줄은 지우고 다시 만든다
import json, re, sys, os, math, collections, subprocess, numpy as np; from shapely.geometry import LineString, Point; from shapely.strtree import STRtree
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + '/../..'); W_ = '/home/claude/w/'; sys.path.insert(0, W_); from osm import O
S = open(ROOT + '/map_data.js', encoding='utf8', newline='').read(); S = '\n'.join(l for l in S.split('\n') if '// [정류소]' not in l); open('/tmp/_st.mjs', 'w').write(S); subprocess.run(['node', '-e', "import('/tmp/_st.mjs').then(m=>require('fs').writeFileSync('/tmp/_st.json',JSON.stringify({R:m.ROAD_SEGMENTS,P:m.PLACES})))"], check=True); D = json.load(open('/tmp/_st.json')); R, P = D['R'], D['P']
OFF = json.load(open(W_ + 'stops.json'))['S']; f1 = lambda v: f'{round(float(v), 1):g}'
def line(r):
    a, b = np.array(r['a'], float), np.array(r['b'], float)
    if not r.get('curve'): return LineString([a, b])
    c = np.array(r['curve'], float); t = np.linspace(0, 1, 13)[:, None]; return LineString(a * (1 - t) ** 2 + c * 2 * t * (1 - t) + b * t * t)
RL = [(i, line(r)) for i, r in enumerate(R) if r.get('kind') not in ('bike', 'walk', 'palace') and not r.get('bore') and not r.get('tunnel') and not r.get('townGate') and not r.get('ramp') and r['width'] >= 6 and math.dist(r['a'], r['b']) > 1 and not (r.get('kind') == 'expressway' and not r.get('sidewalk'))]; RT = STRtree([g for _, g in RL]); EXL = [(i, line(r)) for i, r in enumerate(R) if r.get('kind') == 'expressway' and math.dist(r['a'], r['b']) > 1]; ET = STRtree([g for _, g in EXL])
OL = [LineString(w['g']) for w in O['hw'] if len(w['g']) > 1 and w['b'] != 't']; OT = STRtree(OL); OL_O = [w['o'] for w in O['hw'] if len(w['g']) > 1 and w['b'] != 't']
def near(tree, ls, p, rad, face=None):
    best = None
    for k in tree.query(Point(p).buffer(rad)):
        i, g = ls[k]; r = R[i]; s = g.project(Point(p)); q = np.array(g.interpolate(s).coords[0]); e = np.array(g.interpolate(min(g.length, s + .5)).coords[0]) - np.array(g.interpolate(max(0, s - .5)).coords[0]); e /= np.hypot(*e) + 1e-9; v = np.array(p) - q; d = np.hypot(*v); half = r['width'] / 2
        if d - half > rad - 30: continue
        n = np.array([-e[1], e[0]]); side = 1 if v @ n >= 0 else -1; sc = max(d - half, -4) + (0 if .5 < s < g.length - .5 else 3)
        if r.get('elevA', 0) > 3 or r.get('deckA') is not None: sc += 10
        if face is not None:
            if abs(n @ face) < .75: sc += 14
            elif (n * side) @ face > 0 and d < 7: side = -side              # 길 가운데 가까이 찍힌 정류장은 전에 서 있던 쪽
        if best is None or sc < best[0]: best = (sc, i, q, n * side, half, d, e)
    return best
rotof = lambda f: round(math.degrees(math.atan2(f[0], f[1])), 1)
def put(p, typ, face=None, central_ok=True):
    b = near(RT, RL, p, 75, face)
    if b and b[5] - b[4] > 22 and (x := near(ET, EXL, p, 60, face)) and x[0] < 8: b = x
    if b and b[5] - b[4] < 24:
        sc, i, q, n, half, d, e = b; r = R[i]; L = r.get('lanes') or 0
        if typ == '중앙차로' and not r.get('oneway') and L >= 6: o = r['width'] / L * 1.5; c = q + n * o; return c, rotof(-n), 'mid', i
        c = q + n * (half + 2.5); return c, rotof(-n), 'edge', i
    if b and b[5] - b[4] < 45: return np.array(p), rotof(-b[3]), 'near', b[1]
    k = OT.query_nearest(Point(p)); g = OL[k[0]]; s = g.project(Point(p)); q = np.array(g.interpolate(s).coords[0]); v = np.array(p) - q; d = np.hypot(*v)
    if d < 1: e = np.array(g.interpolate(min(g.length, s + .5)).coords[0]) - np.array(g.interpolate(max(0, s - .5)).coords[0]); v = np.array([-e[1], e[0]])
    v /= np.hypot(*v) + 1e-9; return (q + v * 6 if d < 6 else np.array(p)), rotof(-v), 'far', -1
G = [p for p in P if p['type'] == '버스정류장']; cnt = collections.Counter(); mvd = []; rep = {}; taken = []; FIXID = {'041008': '04108', '060250': '06250'}
def free(c, rot):
    u = np.array([math.cos(math.radians(rot)), -math.sin(math.radians(rot))])
    for k in (0, 1, -1, 2, -2, 3, -3):
        q = c + u * 9 * k
        if all(abs(q[0] - a) + abs(q[1] - b) > 8 for a, b in taken[-1:] + [t for t in taken if abs(t[0] - c[0]) < 40 and abs(t[1] - c[1]) < 40]): return q
    return c
seen = set(); dupdel = set()
for p in G:
    sid = str(p.get('stopId') or ''); z = sid.zfill(5); o = OFF.get(z); rot = math.radians(p.get('rotationDeg') or 0); face = np.array([math.sin(rot), math.cos(rot)]); pos = np.array([p['x'], p['z']])
    if not sid or not o: cnt['표에 없음(길만 따라감)'] += 1; taken.append(tuple(pos)); continue
    if z in seen: dupdel.add(p['id']); cnt['겹쳐서 뺀 것'] += 1; continue
    seen.add(z); off = np.array(o[:2]); b = near(RT, RL, pos, 60, face); d0 = np.hypot(*(pos - off))
    if p.get('y') is not None and d0 < 30: cnt['높이를 손으로 맞춘 것(그대로)'] += 1; taken.append(tuple(pos)); continue
    if d0 < 10 and b and -1 < b[5] - b[4] < 7: cnt['이미 맞음'] += 1; taken.append(tuple(pos)); continue
    c, r, how, i = put(off, o[3], face if d0 < 60 else None); c = free(c, r); taken.append(tuple(c)); mvd.append(np.hypot(*(c - pos)) / 1.56); cnt['옮김 ' + how] += 1; rep[p['id']] = (c, r, how)
def ln(l):
    m = re.match(r'\s*\{ id: (\d+), ', l)
    if not m: return l
    i = int(m[1])
    if i in dupdel: return None
    if i in rep: c, r, how = rep[i]; l = re.sub(r'\bx: -?[\d.]+, z: -?[\d.]+', f'x: {f1(c[0])}, z: {f1(c[1])}', l, count=1); l = re.sub(r'rotationDeg: -?[\d.]+', f'rotationDeg: {r:g}', l, count=1); l = re.sub(r', y: -?[\d.]+', '', l); l = re.sub(r'asset_(버스정류장|중앙차로정류장)', 'asset_' + ('중앙차로정류장' if how == 'mid' else '버스정류장'), l)
    return l
i0 = S.index('export const PLACES'); i1 = S.index('\n];', i0); blk = [x for x in map(ln, S[i0:i1].split('\n')) if x is not None]
B = (-32700, 20400, -24300, 10500); ar = np.array([[*r['a'], *r['b']] for r in R]); add = []; nid = 20001; gap = []; names = {}
for z, (x, zz, nm, typ) in sorted(OFF.items()):
    if z in seen or typ == '한강선착장' or not (-32700 < x < 15900 and -21900 < zz < 10300): continue
    c, r, how, i = put((x, zz), typ); c = free(c, r); taken.append(tuple(c)); cnt['새로 ' + how] += 1; gap.append(math.dist(c, (x, zz)) / 1.56)
    add.append(f'  {{ id: {nid}, name: "", floors: 1, type: "버스정류장", x: {f1(c[0])}, z: {f1(c[1])}, model: "models/asset_{"중앙차로정류장" if how == "mid" else "버스정류장"}.glb", rotationDeg: {r:g}, stopId: "{z}" }}, // [정류소]'); nid += 1
if not blk[-1].rstrip().endswith(',') and blk[-1].lstrip().startswith('{'): blk[-1] += ','
S = S[:i0] + '\n'.join(blk + add) + S[i1:]; open(ROOT + '/map_data.js', 'w', encoding='utf8', newline='').write(S)
import csv; known = {r['stopId'].zfill(5) for r in csv.DictReader(open(ROOT + '/busstops.csv', encoding='utf-8-sig')) if r.get('stopId')}; ing = set(seen) | {re.search(r'stopId: "(\d+)"', l)[1] for l in add}; json.dump({z: v[2] for z, v in sorted(OFF.items()) if z in ing and z not in known}, open(ROOT + '/busstop_names.json', 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(dict(cnt)); print('옮긴 거리 m', np.percentile(mvd, [50, 90, 99, 100]).round(1), '새 정류장과 공식 자리 차이 m', np.percentile(gap, [50, 90, 99, 100]).round(1), '새로', len(add))

# 지하철역 출입구(같은 모양을 돌려쓰는 것)를 공개 지도의 실제 출입구 자리로. 도로 가장자리에서 떨어진 정도는 지금과 같게 둔다
import json, re, sys, os, math, subprocess, numpy as np; from shapely.geometry import LineString, Point; from shapely.strtree import STRtree
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + '/../..'); W_ = '/home/claude/w/'; sys.path.insert(0, W_); from osm import O
S = open(ROOT + '/map_data.js', encoding='utf8', newline='').read(); open('/tmp/_ex.mjs', 'w').write(S); subprocess.run(['node', '-e', "import('/tmp/_ex.mjs').then(m=>require('fs').writeFileSync('/tmp/_ex.json',JSON.stringify({R:m.ROAD_SEGMENTS,P:m.PLACES})))"], check=True); D = json.load(open('/tmp/_ex.json')); R = D['R']
def line(r):
    a, b = np.array(r['a'], float), np.array(r['b'], float)
    if not r.get('curve'): return LineString([a, b])
    c = np.array(r['curve'], float); t = np.linspace(0, 1, 13)[:, None]; return LineString(a * (1 - t) ** 2 + c * 2 * t * (1 - t) + b * t * t)
RL = [(r, line(r)) for r in R if r.get('kind') not in ('bike', 'walk', 'palace', 'expressway') and not r.get('bore') and not r.get('tunnel') and not r.get('townGate') and not r.get('ramp') and not (r.get('elevA') or 0) > 3 and r['width'] >= 8 and math.dist(r['a'], r['b']) > 1]; RT = STRtree([g for _, g in RL])
def near(p, big=False):
    b = None
    for k in RT.query(Point(p).buffer(90)):
        r, g = RL[k]; s = g.project(Point(p)); q = np.array(g.interpolate(s).coords[0]); e = np.array(g.interpolate(min(g.length, s + .5)).coords[0]) - np.array(g.interpolate(max(0, s - .5)).coords[0]); e /= np.hypot(*e) + 1e-9; v = np.array(p) - q; n = np.array([-e[1], e[0]]); n = n if v @ n >= 0 else -n; sc = abs(np.hypot(*v) - r['width'] / 2 - 4) - r['width'] * .25
        if b is None or sc < b[0]: b = (sc, q, n, r['width'] / 2, v @ n)
    return b
ang = lambda n: math.degrees(math.atan2(n[0], n[1])); EX = [w for w in O['rw'] if w.get('k') == 'subway_entrance']; EP = np.array([w['p'] for w in EX]); ST = [w for w in O['rw'] if w.get('k') == 'station']; GEN = re.compile(r'신금호역5|왕십리역3|상왕십리역2|행당역4')
nm = lambda s: re.sub(r'\(.*?\)|역$|\s', '', s or ''); used = set(); rep = {}
def near_exits(c, st): d = np.hypot(*(EP - c).T); return [(d[i], i) for i in np.argsort(d)[:40] if d[i] < 420 and i not in used]
for p in D['P']:
    if p['type'] != '지하철역' or not GEN.search(p['model']) or p.get('exitNo'): continue      # exitNo가 있는 것은 이미 영상에 맞춰 놓은 것
    c = np.array([p['x'], p['z']]); s0 = [w for w in ST if nm(w['n']) == nm(p.get('station'))]; cand = []
    for d, i in near_exits(c, p.get('station')):
        e = EP[i]; own = min((math.dist(w['p'], e) for w in s0), default=1e9); oth = min((math.dist(w['p'], e) for w in ST if nm(w['n']) != nm(p.get('station'))), default=1e9)
        if own > oth or own > 520: continue
        cand.append((d, i))
    if not cand: print('못 찾음', p['id'], p['name'], p.get('line')); continue
    a = near(c); 
    if not a: print('옆길 없음', p['id'], p['name']); continue
    best = None
    for d, i in cand:
        b = near(EP[i])
        if not b or b[4] - b[3] > 40: continue
        sc = d + (0 if b[2] @ a[2] > .7 else 25)
        if best is None or sc < best[0]: best = (sc, i, b)
    if not best: print('출구 옆길 없음', p['id'], p['name']); continue
    _, i, b = best; used.add(i); off = a[4] - a[3]; off = off if 1 < off < 16 else 6.5; off = min(24, max(off, b[4] - b[3])); n = b[1] + b[2] * (b[3] + off); r = ((p.get('rotationDeg') or 0) + ang(b[2]) - ang(a[2]) + 540) % 360 - 180; mv = math.dist(n, c) / 1.56; print(p['id'], p['name'], p.get('line'), '출구', EX[i].get('r') or EX[i].get('n'), '이동 m', round(mv, 1), '실제 출구와 m', round(math.dist(n, EP[i]) / 1.56, 1), '돌림', round(r - (p.get('rotationDeg') or 0), 1)); rep[p['id']] = (n, r)
def ln(l):
    m = re.match(r'\s*\{ id: (\d+), ', l)
    if not m or int(m[1]) not in rep or "지하철역" not in l: return l
    n, r = rep[int(m[1])]; l = re.sub(r'\bx: -?[\d.]+, z: -?[\d.]+', f'x: {n[0]:.1f}, z: {n[1]:.1f}', l, count=1); return re.sub(r'rotationDeg: -?[\d.]+', f'rotationDeg: {r:.1f}', l, count=1) if 'rotationDeg' in l else re.sub(r'(model: "[^"]+")', rf'\1, rotationDeg: {r:.1f}', l, count=1)
if not os.environ.get('DRY'): open(ROOT + '/map_data.js', 'w', encoding='utf8', newline='').write('\n'.join(ln(l) for l in S.split('\n')))

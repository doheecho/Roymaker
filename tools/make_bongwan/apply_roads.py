# 길만 다시 놓는다: map_data.js의 `[삼성본관]` 도로·바닥 구역 줄을 layout.py대로 바꾼다. 서울시청·서울역앞 작업이 가져간 길(OTHER)은 건드리지 않는다
import re, json
from layout import *
TAG = '// [삼성본관]'; MD = ROOT + 'map_data.js'; s = open(MD, encoding='utf8', newline='').read(); nl = '\r\n' if '\r\n' in s else '\n'
g1 = lambda v: f'{round(float(v), 1):g}'; pr = lambda p: f'[{g1(p[0])}, {g1(p[1])}]'
OTHER = {(r1(NE), r1(J1)), (r1(J3), r1(JS)), (r1(JS), r1(S0)), (r1(J2), r1(E0))}
SIG = {r1(p) for p in (J1, J2, J3, JMS, JMN, J12N, JW, J7, J7S)}; MID = {r1(p) for p in (X1, X2, X3, X4, JS, J1N, JM, J11, J1W, JX, JP, XC, XB, N1)}; KEEP0 = {r1(p) for p in (E0, W0)}
def swap(name, add):
    global s; i = s.index(f'export const {name} = ['); e = s.index(f'{nl}];', i); L = s[i:e].split(nl); at_ = next(k for k, l in enumerate(L) if TAG in l); K = [l for l in L if TAG not in l]
    L2 = K[:at_] + [a + f' {TAG}{t}' for a, t in add] + K[at_:]; last = L2[-1]
    for k, l in enumerate(L2[1:-1], 1):
        b, c, m = l.partition(' //')
        if b.rstrip().endswith('}'): L2[k] = b.rstrip() + ',' + c + m
    s = s[:i] + nl.join(L2) + s[e:]; print(name, len(L), '→', len(L2))
rows = []
for v in SEG:
    if (v['a'], v['b']) in OTHER: continue
    f = ''
    for e in 'ab':
        p = v[e]
        if p in MID: f += f', crosswalk{e.upper()}: false, signal{e.upper()}: false'
        elif p not in SIG and p not in KEEP0: f += f', signal{e.upper()}: false'
    rows.append((f'  {{ a: {pr(v["a"])}, b: {pr(v["b"])}, width: {v["w"]:g}' + (f', curve: {pr(v["k"])}' if v['k'] else '') + f', sidewalk: {v["sw"]:g}, lanes: {v["lanes"]}{f} }},', ' ' + v['name']))
swap('ROAD_SEGMENTS', rows)
ring = lambda g: '[' + ', '.join(pr(p) for p in list(Polygon(g.exterior).simplify(.8).exterior.coords)[:-1]) + ']'
off = [l.split(' //')[0].rstrip().rstrip(',') + ',' for l in s.split(nl) if TAG in l and 'style: "office"' in l]
swap('FILL_ZONES', [(f'  {{ name: "삼성본관 일대", style: "empty", pts: {ring(g)} }},', '') for g in SITE] + [(l, '') for l in off])
from shapely import contains_xy
m = re.search(r'export const TREES = (\[.*?\]\]);', s, re.S); T = json.loads(m[1]); no = unary_union([RB] + SITE); T2 = [t for t in T if not contains_xy(no, *t[:2])]
if len(T) != len(T2): s = s[:m.start(1)] + json.dumps(T2) + s[m.end(1):]
print('나무', len(T), '→', len(T2)); open(MD, 'w', encoding='utf8', newline='').write(s)

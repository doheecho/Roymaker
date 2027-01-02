# 부지와 맞닿는 큰길(map_data.js에서 읽어 roads.json으로): [a, b, 굽은 점, 길 가운데에서 보도 끝까지]
import re, json, os
H = os.path.dirname(os.path.abspath(__file__)); s = open(H + '/../../map_data.js', encoding='utf8').read(); s = s[s.index('export const ROAD_SEGMENTS'):]; s = s[:s.index('\n];')]; o = []
for l in s.split('\n'):
    q = re.match(r'\s*\{ a: \[([-\d.]+), ([-\d.]+)\], b: \[([-\d.]+), ([-\d.]+)\], width: ([\d.]+)', l)
    if not q: continue
    a, b, w = (float(q[1]), float(q[2])), (float(q[3]), float(q[4])), float(q[5]); x = sorted((a[0], b[0])); z = sorted((a[1], b[1]))
    if x[1] < -3000 or x[0] > -1900 or z[1] < -5800 or z[0] > -2900: continue
    c = re.search(r'curve: \[([-\d.]+), ([-\d.]+)\]', l); k = re.search(r'sidewalk: ([\d.]+)', l); o.append([a, b, [float(c[1]), float(c[2])] if c else None, w / 2 + (float(k[1]) if k else 0)])
json.dump(o, open(H + '/roads.json', 'w')); print(len(o), '토막')

# 둘레 도로(만들 때의 map_data.js) → roads_jc.json. 동국대 들어가는 길은 새로 놓는다
import re, json
from px import D
R1 = lambda p: [round(p[0], 1), round(p[1], 1)]
J = [-2697.2, -367.0]; NEW = [J] + [R1(D(*q)) for q in ((1600, 1063), (1500, 1060), (1376, 1056), (1290, 1048), (1185, 1036), (1053, 1017))]; NW, NS = 13, 4
if __name__ == '__main__':
    L = open('../../map_data.js', encoding='utf8').read().split('\n'); o = []
    for l in L:
        m = re.match(r'\s*\{ a: (\[.*?\]), b: (\[.*?\]), width: ([\d.]+)', l)
        if not m or '// [장충단]' in l: continue
        a, b = eval(m[1]), eval(m[2]); c = re.search(r'curve: (\[.*?\])', l); s = re.search(r'sidewalk: ([\d.]+)', l)
        if all(-3200 < p[0] < -2450 and -950 < p[1] < 60 for p in (a, b)): o.append([a, b, eval(c[1]) if c else None, float(m[3]) / 2 + (float(s[1]) if s else 0)])
    o += [[a, b, None, NW / 2 + NS] for a, b in zip(NEW, NEW[1:])]; json.dump(o, open('roads_jc.json', 'w')); print(len(o))

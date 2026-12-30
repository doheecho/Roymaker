# 동 GLB 밑면 윤곽 → 스카이뷰 지붕 윤곽에 겹침이 가장 큰 자리·각도·배율 찾기 → fit.json, foot.json. python3 fit.py 삼각형폴더
import sys, json, os, numpy as np, shapely
from math import *
from shapely.geometry import Polygon, MultiPoint
from shapely.ops import unary_union
from shapely import affinity
from scipy.optimize import minimize
from px import D_
H = os.path.dirname(os.path.abspath(__file__))
RF = {'101': [[(1305, 591), (1318, 575), (1330, 570), (1352, 549), (1350, 541), (1367, 528), (1392, 505), (1418, 500), (1428, 531), (1404, 539), (1394, 543), (1371, 566), (1374, 571), (1352, 592), (1338, 599), (1325, 610)], [(1293, 552), (1319, 563), (1309, 588), (1283, 575)]],
      '102': [[(1257, 743), (1281, 771), (1302, 755), (1378, 694), (1356, 670), (1304, 717), (1285, 735), (1275, 742)], [(1243, 705), (1270, 718), (1262, 741), (1234, 729)]],
      '103': [[(1225, 902), (1246, 932), (1258, 928), (1346, 854), (1325, 829), (1272, 874)], [(1212, 864), (1238, 874), (1230, 900), (1202, 889)]],
      '104': [[(1368, 877), (1393, 857), (1437, 910), (1449, 931), (1457, 949), (1483, 926), (1503, 948), (1455, 978)]],
      '105': [[(1243, 1072), (1269, 1050), (1305, 1093), (1315, 1103), (1329, 1121), (1357, 1092), (1375, 1113), (1326, 1155), (1283, 1114)]],
      '106': [[(1399, 1094), (1419, 1076), (1440, 1100), (1452, 1102), (1515, 1051), (1534, 1072), (1446, 1143), (1430, 1129)]],
      '107': [[(1525, 973), (1545, 955), (1592, 1000), (1673, 998), (1673, 1026), (1581, 1028), (1559, 1010)]]}
FT, FIT = {}, {}
for k, q in RF.items():
    t = np.fromfile(f'{sys.argv[1]}/{k}.f32', np.float32).reshape(-1, 3, 3); y = t[:, :, 1]; t = t[(y.min(1) < 30) & (y.max(1) > 14)]
    g = unary_union([MultiPoint([(a, b) for a, b in u]).convex_hull.buffer(.06) for u in np.unique(np.round(t[:, :, [0, 2]], 2), axis=0)]).buffer(.9).buffer(-.9); g = max(g.geoms if hasattr(g, 'geoms') else [g], key=lambda v: v.area); g = Polygon(g.exterior).simplify(.25)
    R = unary_union([Polygon(D_(*r)).buffer(.3) for r in q]); c = R.centroid; c0 = g.centroid
    def put(v): return affinity.translate(affinity.rotate(affinity.scale(g, v[3], v[3], origin=c0), v[2], origin=c0), v[0] - c0.x, v[1] - c0.y)
    best = None
    for a in range(-180, 180, 15):
        r = minimize(lambda v: -put(v).intersection(R).area / put(v).union(R).area, (c.x, c.y, a, 1.5), method='Nelder-Mead', options=dict(initial_simplex=[(c.x, c.y, a, 1.5), (c.x + 6, c.y, a, 1.5), (c.x, c.y + 6, a, 1.5), (c.x, c.y, a + 8, 1.5), (c.x, c.y, a, 1.4)], maxiter=160))
        if best is None or r.fun < best.fun: best = r
    v = best.x; s, th = v[3], v[2]; A = radians(th); o = (v[0] - s * (cos(A) * c0.x - sin(A) * c0.y), v[1] - s * (sin(A) * c0.x + cos(A) * c0.y))      # 원점이 가는 곳
    FIT[k] = dict(x=round(o[0], 2), z=round(o[1], 2), rot=round(-th, 1), sc=round(s, 3)); FT[k] = [[round(a, 2), round(b, 2)] for a, b in g.exterior.coords]; print(k, FIT[k], '겹침', round(-best.fun, 3), 'y', round(float(y.min()), 1), round(float(y.max()), 1))
FIT = {k: {a: float(b) for a, b in v.items()} for k, v in FIT.items()}; json.dump(FIT, open(H + '/fit.json', 'w')); json.dump(FT, open(H + '/foot.json', 'w'), separators=(',', ':'))

# 나무: 숲(약 9m 간격), 주차장 녹지띠, 광장 나무띠, 연못가 나무밭. python3 trees.py 가 세 덩어리로 나눠 저장한다
from kit2 import *
import north, park
rt = random.Random(77); PTS = []
BLD = unary_union([N(*q) for q in (((1421.5, 890), (1482, 890), (1482, 1046), (1421.5, 1046)), ((1072, 1262), (1124, 1302), (1100, 1330), (1046, 1300)), ((1046, 1296), (1090, 1338), (1064, 1376), (1014, 1340)), ((1110, 1305), (1178, 1330), (1166, 1346), (1112, 1332)), ((1402, 1098), (1416, 1098), (1414, 1140), (1402, 1140)), ((1431, 1078), (1458, 1078), (1458, 1138), (1430, 1138)), ((1476, 505), (1491, 505), (1490, 590), (1476, 590)))] + [circ(984, 1134.5, 34), circ(1055, 1054, 19), circ(1297, 1233, 18), circ(1095, 868, 20), circ(1307, 1214, 7), circ(1477.5, 320.5, 8), circ(1501, 608, 9), circ(1078, 1026, 4), circ(1092, 1014, 4), circ(1062, 1178, 4), circ(1050, 1205, 4)])
HARD = unary_union([g for m, g in ZN if m not in ('grass', 'forest', 'soil', 'lawn')]); NO = unary_union([HARD.buffer(2.2), BLD.buffer(3), POND.buffer(4), north.DKS.buffer(7), ring_(6), RB.buffer(3), unary_union([g.buffer(6) for g in HOLES])] + [line_(z_, 4, 1, 2) for z_ in (park.ZZ,)] + [Point(D(x, y)).buffer(26) for x, y in (TS[:2], TN[:2])] + [tun.buf(4)])
def ok(p, d): return all((p[0] - q[0]) ** 2 + (p[1] - q[1]) ** 2 > d * d for q in PTS[-4000:])
def scatter(g, sp, kinds, s=(.85, 1.15), keep=1., free=None):        # sp = 실제 m 간격
    g = g.intersection(SU).difference(NO if free is None else free); q = shapely.prepared.prep(g); st = sp * S; b = g.bounds
    if g.is_empty: return
    for i in range(int((b[2] - b[0]) / st) + 2):
        for j in range(int((b[3] - b[1]) / st) + 2):
            p = (b[0] + (i + (j % 2) * .5 + rt.uniform(-.27, .27)) * st, b[1] + (j + rt.uniform(-.27, .27)) * st)
            if q.contains(Point(p)) and rt.random() < keep and ok(p, sp * .62 * S): PTS.append((*p, rt.choices([k for k, w in kinds], [w for k, w in kinds])[0], rt.uniform(*s)))
def rowt(g, sp, k, s, n=1):                                          # 길쭉한 띠에 한 줄(또는 두 줄)
    for q in geoms(g, 10):
        r = list(q.minimum_rotated_rectangle.exterior.coords); a, b, c, d = [np.array(v) for v in r[:4]]
        if np.hypot(*(b - a)) > np.hypot(*(c - b)): a, b, c, d = b, c, d, a                            # a-b 짧은 변
        for w in ([.5] if n == 1 else [.27, .73]):
            p0, p1 = a + (b - a) * w, d + (c - d) * w; l = np.hypot(*(p1 - p0)); m = max(1, round(l / (sp * S)))
            for i in range(m): p = p0 + (p1 - p0) * (i + .5) / m; q.buffer(1).contains(Point(p)) and PTS.append((p[0], p[1], k, rt.uniform(*s)))
for a, b in STRIPS: rowt(Nl([a, b], 3.0, 2, 1).intersection(SU), 10, 'round', (.58, .72))
for g in MALL: rowt(g, 9, 'round', (.9, 1.1), 2)
GROVE = [((1181, 1023), (1198, 1021), (1200, 1039), (1183, 1042)), ((1201, 1024), (1231, 1022), (1231, 1038), (1203, 1041)), ((1234, 1016), (1252, 1018), (1254, 1040), (1234, 1037)), ((1189, 1050), (1243, 1046), (1244, 1056), (1191, 1060)), ((1296, 1036), (1301, 1038), (1299, 1054), (1292, 1052)), ((1306, 1032), (1324, 1040), (1320, 1054), (1303, 1046)), ((1322, 1050), (1347, 1068), (1342, 1076), (1318, 1060)), ((1350, 1066), (1368, 1082), (1360, 1096), (1344, 1078)), ((1298, 1062), (1342, 1090), (1338, 1100), (1296, 1070)), ((1118, 1090), (1160, 1062), (1163, 1068), (1122, 1098)), ((1106, 1060), (1118, 1066), (1112, 1080), (1104, 1074)), ((1090, 1100), (1106, 1092), (1112, 1104), (1096, 1112)), ((1126, 1044), (1146, 1030), (1156, 1040), (1136, 1058)), ((1354, 1058), (1372, 1062), (1376, 1076), (1358, 1070)), ((1374, 1080), (1396, 1078), (1400, 1106), (1378, 1104)), ((1414, 1106), (1430, 1122), (1426, 1140), (1414, 1142))]
for q in GROVE: scatter(N(*q), 8.5, [('round', 5), ('ginkgo', 1)], (.8, 1.05), free=unary_union([HARD.buffer(1), BLD, RB.buffer(2)]))
FR = unary_union([g for m, g in ZN if m == 'forest']); W_ = N((820, 860), (1120, 860), (1120, 1100), (900, 1160), (820, 1160))
scatter(FR.intersection(W_), 10, [('round', 6), ('pine', 3), ('maple', 1)], (.9, 1.25)); scatter(FR.difference(W_), 9.6, [('round', 7), ('pine', 2), ('maple', 1), ('ginkgo', .6)], (.9, 1.25))
E1 = N((1504, 395), (1520, 395), (1518, 600), (1516, 870), (1498, 876), (1508, 800), (1506, 690), (1499, 650), (1500, 560)); scatter(E1, 8.5, [('round', 5), ('meta', 1)], (.9, 1.2))
ST2 = ST_.difference(unary_union([g.buffer(8) for g in FUTP] + [AUX_T.buffer(14), MINI.buffer(8)])); scatter(ST2, 11.5, [('round', 6), ('pine', 2), ('ginkgo', 1), ('maple', 1)], (.8, 1.1), .85)
GAR = N((1000, 1100), (1090, 1100), (1110, 1130), (1084, 1236), (1020, 1262), (930, 1180), (960, 1160)); scatter(GAR, 13, [('round', 5), ('maple', 3)], (.65, .9), .7)
WG = N((905, 1060), (1120, 1060), (1120, 980), (1150, 1020), (1100, 1110), (1000, 1100), (900, 1180)); scatter(WG, 11, [('round', 5), ('pine', 2), ('maple', 1)], (.8, 1.1), .8)
scatter(N((1060, 860), (1130, 862), (1230, 845), (1290, 868), (1400, 882), (1482, 892), (1484, 1060), (1100, 990), (1060, 930)), 11, [('round', 5), ('ginkgo', 2)], (.75, 1.), .8)
scatter(PARK_.difference(unary_union([LAWN.buffer(10), UNI.buffer(20), BEACH.buffer(60), N((1236, 1010), (1310, 1020), (1300, 1090), (1230, 1080))])).intersection(N((840, 1230), (900, 1230), (1000, 1262), (1130, 1362), (1040, 1380), (860, 1260))), 11, [('round', 5), ('pine', 2)], (.9, 1.2)); scatter(N((1385, 1060), (1484, 1060), (1484, 1210), (1385, 1230)), 10, [('round', 6), ('ginkgo', 1)], (.9, 1.15))
def part(p): x, y = PX(p[0], p[1]); return 'trees_n' if y < 870 or (x > 1126 and y < 850) else 'trees_w' if x < 1130 else 'trees_s'
BU = {'trees_n': [], 'trees_w': [], 'trees_s': []}
for a, b in STRIPS[::1]:                                              # 띠 끝 관목
    for t in (.06, .94): q = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); BU['trees_s' if q[0] > 1130 else 'trees_w'].append(D(*q))
for t in np.linspace(.06, .94, 34):                                   # 메트로폴리스길 가운데 화단
    for w in (.34, .66): p, q = lp(MW[0], MW[3], t), lp(ME[0], ME[3], t); v = lp(p, q, w); any(g.contains(Point(D(*v))) for m, g in ZN if m == 'plaza') or BU['trees_w'].append(D(*v))
if __name__ == '__main__':
    import collections; print('나무', len(PTS), collections.Counter(p[2] for p in PTS))
    for nm, kr in (('trees_n', '경기장 둘레 나무'), ('trees_w', '평화의공원 서쪽 나무'), ('trees_s', '평화의공원 남쪽 나무')):
        M_.clear(); rq.seed(5)
        for p in PTS:
            if part(p) == nm: tree(p[0], p[1], p[2], p[3])
        for p in BU[nm]: bush(p[0], p[1], .8)
        PROP['leaf'] = {}; print(nm, save(HERE + f'/build/{nm}.glb', kr))

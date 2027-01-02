# 월드컵경기장·평화의공원 배치와 땅 높이. 모든 자리는 스카이뷰 px → raw, 높이는 raw(1m ≈ 1 raw)
import shapely
from shapely.geometry import box, MultiPoint, MultiPolygon
from shapely import affinity as AF
from roads import *
from scipy.ndimage import distance_transform_edt, gaussian_filter
OX, OZ = [round(v, 1) for v in D(1366.5, 707)]           # 원점 = 경기장 한가운데
G_ = lambda *q: Polygon(D_(*q)).buffer(0)
def geoms(g, a=1.5): return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def smooth(P, closed=False, n=8):                        # px 점들을 지나는 부드러운 선(Catmull-Rom)
    P = np.array(P, float); Q = np.vstack([P[-1], P, P[:2]]) if closed else np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; t = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(o + ([] if closed else [P[-1:]]))
C1 = lambda *q: [(900 + x / 2, 250 + y / 2) for x, y in q]      # 두 배로 키운 그림 두 장의 좌표
C2 = lambda *q: [(900 + x / 2, 800 + y / 2) for x, y in q]
blob_ = lambda q, n=8: Polygon(D_(*smooth(q, True, n))).buffer(0)
line_ = lambda q, w, n=8, cap=1: LineString(D_(*smooth(q, False, n))).buffer(w * S / 2, cap_style=cap)      # w = 실제 m
circ = lambda x, y, r, n=48: Polygon([(D(x, y)[0] + r * S * cos(i * 2 * pi / n), D(x, y)[1] + r * S * sin(i * 2 * pi / n)) for i in range(n)])     # r = 실제 m
# ── 경기장 축: 긴 축(운동장 길이)이 남북에서 17.7° 기울어 있다. (u 동쪽, v 남쪽) 미터 ──
AL = radians(17.7); _c, _s = cos(AL), sin(AL)
def UV(u, v): return OX + S * (u * _c - v * _s), OZ + S * (u * _s + v * _c)
def UVi(x, z): a, b = (np.asarray(x, float) - OX) / S, (np.asarray(z, float) - OZ) / S; return a * _c + b * _s, -a * _s + b * _c
sgp = lambda v, p: copysign(abs(v) ** p, v)
sel = lambda a, b, n, t: (a * sgp(cos(t), 2 / n), b * sgp(sin(t), 2 / n))      # 네모에 가까운 타원
RING_A, RING_B = 139.5, 152.                             # 2층 바닥(데크) 바깥 둘레: 304 × 279m 타원
ring_ = lambda da=0, n=144: Polygon([UV((RING_A + da) * cos(i * 2 * pi / n), (RING_B + da) * sin(i * 2 * pi / n)) for i in range(n)])
RING = ring_()
GS, DKH = -44.3, 5.8                                     # 경기장 둘레 1층 바닥(raw), 데크 높이(모델 m)
PLN = GS + DKH * S                                       # 북쪽 광장 = 데크와 같은 높이(-35.25)
# ── 부지: 길로 나뉜 땅 ──
RB = unary_union([r.buf() for r in LAND] + [und.buf()] + [Point(D(*p[:2])).buffer(r) for p, r in ((C, 44), (N1, 27), (PN, 27), (PS, 27), (S1, 28), (X5, 34), (X8, 26))])
ST_ = G_((1292, 528), (1310, 512), (1345, 500), (1372, 470), (1386, 430), (1396, 385), (1408, 352), (1440, 318), (1452, 306), (1462, 300), (1478, 297), (1500, 312), (1516, 322), (1528, 342), (1527, 382), (1519, 430), (1516, 560), (1514, 700), (1510, 800), (1508, 868), X5[:2], (1330, 863), (1193, 804), C[:2], PN[:2], N1[:2])
PARK_ = G_(C[:2], (1193, 804), (1330, 863), X5[:2], (1492, 1060), X7[:2], (1440, 1216), (1390, 1231), (1340, 1246), (1290, 1268), (1240, 1297), (1190, 1322), (1135, 1350), (1085, 1368), (1040, 1368), (995, 1350), (955, 1318), (915, 1282), (880, 1250), (866, 1222), (868, 1190), (881, 1152), (908, 1108), (930, 1066), (950, 1012), S1[:2], PS[:2])
SITE = [g for g in geoms(unary_union([g.buffer(-.4).buffer(.4).simplify(.25) for g in (ST_.difference(RB), PARK_.difference(RB))]), 400)]
SU = unary_union(SITE)
STAD = [g for g in SITE if g.centroid.y < D(1300, 850)[1] and g.centroid.x > D(1180, 700)[0]]
# ── 난지연못 ──
POND = blob_([(1114, 1130), (1118, 1122), (1126, 1113), (1140, 1100), (1156, 1088), (1172, 1079), (1190, 1072.5), (1212, 1069), (1235, 1068.5), (1244, 1078), (1256, 1085), (1268, 1088.5), (1280, 1089), (1292, 1086), (1300, 1082.5), (1312, 1090), (1326, 1101), (1340, 1115), (1350, 1126), (1354, 1133), (1346, 1140), (1336, 1142), (1327, 1138), (1318, 1137.5), (1308, 1142), (1299, 1146), (1292, 1142), (1288, 1137), (1278, 1137), (1268, 1135), (1260, 1136), (1252, 1132), (1244, 1128), (1234, 1122), (1226, 1116.5), (1216, 1115.5), (1204, 1115), (1194, 1112), (1188, 1106), (1180, 1102.5), (1172, 1104), (1164, 1110), (1148, 1116), (1140, 1123), (1132, 1129), (1126, 1138), (1118, 1146), (1107, 1151), (1102, 1147), (1106, 1139)], 5)
POND_L = -44.0                                            # 물 높이
GP = -43.6                                                # 공원 바닥
# ── 불광천·홍제천 물길 (px, py, 물 높이, 물 반폭 m, 둔치 반폭 m) ──
SB_ = [(1602, 186, -50.3, 6, 22), (1583, 212, -50.4, 6, 22), (1562, 256, -50.5, 6, 22), (1555.5, 320, -50.6, 6, 24), (1553, 393, -50.8, 6, 25), (1547.5, 500, -51, 6, 25), (1544.5, 607, -51.2, 6, 25), (1535, 760, -51.4, 6, 24), (1531, 870, -51.6, 6, 23), (1523, 957, -51.8, 6, 20), (1521.5, 1040, -51.9, 6, 20), (1518, 1140, -52.1, 7, 19), (1515, 1185, -52.2, 7, 18), (1500, 1226, -52.4, 9, 18)]
HJ_ = [(1690, 1170, -51.8, 6, 16), (1600, 1204, -52, 7, 17), (1545, 1226, -52.2, 8, 18), (1500, 1240, -52.4, 10, 22), (1420, 1268, -52.9, 11, 26), (1350, 1305, -53.5, 12, 28), (1290, 1343, -54, 12, 28), (1230, 1376, -54.6, 13, 28), (1180, 1402, -55.1, 13, 26), (1130, 1432, -55.6, 13, 26), (1088, 1452, -56.1, 14, 26), (1056, 1480, -56.7, 16, 26), (1018, 1508, -57.1, 20, 28)]
# ── 땅 높이 격자 T ──
TC = 7; TX0, TZ0, TX1, TZ1 = -20900, -3960, -14950, -400; TNX, TNZ = int((TX1 - TX0) / TC) + 1, int((TZ1 - TZ0) / TC) + 1
_x, _z = np.meshgrid(TX0 + TC * np.arange(TNX), TZ0 + TC * np.arange(TNZ))
ss_ = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
def mask(g): return shapely.contains_xy(g, _x, _z)
def dist_to(g): return shapely.distance(g, shapely.points(_x, _z)) if False else distance_transform_edt(~mask(g)) * TC
def along(L, x=_x, z=_z):                                 # 선까지 거리와 그 자리 높이
    ln = LineString(L[:, :2]); b = ln.bounds; m = (x > b[0] - 140) & (x < b[2] + 140) & (z > b[1] - 140) & (z < b[3] + 140); d = np.full(x.shape, 999.); h = np.zeros(x.shape); p = shapely.points(x[m], z[m]); t = shapely.line_locate_point(ln, p); cum = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(L[:, :2], axis=0).T))]); d[m] = shapely.distance(ln, p); h[m] = np.interp(t, cum, L[:, 2]); return d, h
THW, TTOP = 36 / 2 + 1.6, 19.                            # 월드컵터널 반폭(벽 안쪽)과 어귀 벽 높이(raw)
_tb = lambda w, a, c: Polygon([tuple(tun.at(t)[:2] + np.array((-tun.tan(t)[1], tun.tan(t)[0])) * k) for t, k in ((a, -w), (a, w), ((a + c) / 2, w), (c, w), (c, -w), ((a + c) / 2, -w))]).buffer(0)
TMO, TMR = [[_tb(w, *q) for q in ((0, n), (tun.len - n, tun.len))] for w, n in ((THW + 1.5, 40), (THW + 11, 46))]      # 어귀 안쪽: 땅 메시를 뚫고(TMO) 흙 지붕(TMR)은 GLB가 덮는다
def build():
    T = nat(_x, _z).reshape(_x.shape); W = np.zeros(T.shape)
    def pad(m, h, r):                                      # m 안은 h, 밖 r까지 원래 땅으로
        nonlocal T, W
        d = distance_transform_edt(~m) * TC; w = 1 - ss_(d / r); T = T * (1 - w) + h * w; W = np.maximum(W, w)
    # 넓은 바탕: 부지와 길 사이 땅을 고른다
    pad(mask(PARK_.buffer(4)), GP, 30)
    low = unary_union([ST_, G_((1126, 755), (1245, 588), (1292, 524), (1345, 560), (1500, 560), (1512, 860), (1497, 881), (1330, 857))]).intersection(G_((1100, 560), (1520, 560), (1520, 900), (1100, 900)))
    pad(mask(low), GS, 26)
    # 공원 남쪽 숲의 낮은 둔덕
    for x, y, r, h in ((1180, 1225, 60, 3.2), (1275, 1180, 46, 2.0), (1100, 1210, 40, 1.6), (1390, 1190, 44, 1.8), (1010, 1030, 40, 1.8), (1120, 895, 24, 1.4)):
        a, b = D(x, y); d = np.hypot(_x - a, _z - b) / (r * 2.08); T += h * (1 - ss_(d)) * (d < 1)
    # 북쪽 광장·보조경기장·풋살장
    pl = blob_(C1((1000, 482), (1040, 478), (1090, 492), (1126, 512), (1150, 540), (1190, 540), (1200, 600), (1190, 650), (1176, 690), (1150, 700), (1120, 690), (1080, 720), (1000, 700), (930, 690), (880, 690), (836, 668), (808, 640), (822, 602), (858, 580), (905, 590), (950, 578), (975, 550)))
    pad(mask(pl.difference(ring_(-2))), PLN, 15)
    ea = np.array([(*D(1478, 600), PLN), (*D(1487, 640), PLN - 2), (*D(1492, 690), GS + 2.6), (*D(1494, 740), GS)]); d, h = along(ea); w = 1 - ss_((d - 14) / 14); T = T * (1 - w) + h * w       # 동쪽 벽돌길이 광장에서 내려간다
    pad(mask(blob_(C1((1020, 275), (1160, 300), (1175, 345), (1135, 490), (1070, 490), (985, 470), (975, 440), (990, 330)))), PLN + .6, 16)
    pad(mask(G_((1452, 312), (1500, 318), (1512, 335), (1508, 390), (1490, 405), (1452, 392), (1446, 350))), -40.6, 14)
    ea = np.array([(*D(1500, 388), -40.4), (*D(1502, 440), PLN + .4), (*D(1496, 500), PLN)]); d, h = along(ea); w = 1 - ss_((d - 7) / 9); T = T * (1 - w) + h * w
    # 길: 폭 안은 길 높이, 밖은 26 raw에 걸쳐 둘레 땅으로
    for r in [q for q in LAND] :
        d, h = along(r.L); k = r.w / 2 + r.sw + 2; hill = 34; w = 1 - ss_((d - k) / hill); T = T * (1 - w) + h * w; W = np.maximum(W, w)
    for r in LAND:                                          # 길끼리 서로 덮은 가장자리를 마지막으로 바로잡는다
        d, h = along(r.L); m = d < r.w / 2 + r.sw + 1; T[m] = h[m]
    # 지하차도·고속화도로 밑: 상판보다 낮게
    for r in DECK:
        if 'tunnel' in r.ex: continue
        d, h = along(r.L); k = r.w / 2 + 3; c = h - (9 if r.name == '내부순환로' else 1.0); w = 1 - ss_((d - k) / 26); near = h < -41.5; T = np.where(d < k + 26, T * (1 - w) + np.minimum(T, c) * w, T)
        m = (d < k) & near & (T < c - .2); T = np.where(m & ~_wet, c, T)
    m = mask(und.buf(2)); T[m] = np.where(along(und.L)[0][m] < 99, G, T[m])
    # 물길: 바닥, 둔치, 비탈
    for Q in (SB_, HJ_):
        A = np.array([(*D(x, y), l) for x, y, l, a, b in Q]); d, l = along(spline(A)); _, a = along(spline(np.array([(*D(x, y), a) for x, y, _l, a, b in Q]))); _, b = along(spline(np.array([(*D(x, y), b) for x, y, _l, a, b in Q])))
        a, b = a * S, b * S; h = np.where(d < a, l - 1.6, np.where(d < a + 5, l - 1.6 + (d - a) / 5 * 2.7, l + 1.1)); w = 1 - ss_((d - b) / 17); m = d < b + 17; T = np.where(m, np.minimum(T, T * (1 - w) + h * w), T); T = np.where(d < b, h, T); W = np.maximum(W, np.where(m, np.maximum(w, .01), 0))
    LV = spline(np.array([(*D(x, y), -44.9) for x, y in ((1577, 392), (1569, 500), (1566, 607), (1557, 760), (1552, 880))])); d, h = along(LV); m = d < 40; T[m] = np.maximum(T, h - np.maximum(0, d - 7) * .62)[m]       # 불광천 동쪽 둑
    for r in LAND:                                          # 물길이 길을 깎은 자리는 길 높이로 되돌린다(물가는 가파른 비탈)
        d, h = along(r.L); k = r.w / 2 + r.sw + 2; w = 1 - ss_((d - k) / 10); w = np.where(_wet, w, 0); T = np.maximum(T, T * (1 - w) + h * w)
    m = mask(ring_(-1)); T[m] = np.minimum(T[m], PLN - 1.6)                       # 데크 밑으로
    pad(mask(Polygon([UV(*sel(47, 72, 4.2, i * 2 * pi / 96)) for i in range(96)])), GS - 2.4, 10)      # 운동장은 1층보다 조금 낮다
    # 월드컵터널 위: 어귀 벽 높이까지 흙을 쌓는다(굴 안으로 땅이 비치지 않게)
    ln = LineString(tun.L[:, :2]); b = ln.bounds; m = (_x > b[0] - 90) & (_x < b[2] + 90) & (_z > b[1] - 90) & (_z < b[3] + 90); p = shapely.points(_x[m], _z[m]); t = shapely.line_locate_point(ln, p); d = shapely.distance(ln, p); h = np.interp(t, tun.cum, tun.L[:, 2]) + TTOP - .6 - np.maximum(0, d - THW - 8) * .6; T[m] = np.where((((t > 30) & (t < tun.len - 30)) | ((t > 3) & (t < tun.len - 3) & (d > THW + 9))) & (d < 88), np.maximum(T[m], h), T[m])
    # 연못
    m = mask(POND); d = distance_transform_edt(m) * TC; T = np.where(m, POND_L - .9 - np.minimum(d / 9, 1.5), T)
    e = np.minimum.reduce([_x - TX0, TX1 - _x, _z - TZ0, TZ1 - _z]); F = ss_(e / 90); N = nat(_x, _z).reshape(T.shape); return N + (T - N) * F, F
_wet = np.zeros(_x.shape, bool)
for _Q in (SB_, HJ_): _wet |= mask(LineString(D_(*[q[:2] for q in _Q])).buffer(66))
T, W = build(); LIFT = .45
def ghv(x, z):
    x, z = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(z, float)); return map_coordinates(T, [(z - TZ0) / TC, (x - TX0) / TC], order=1, mode='nearest') + LIFT
gh = lambda x, z: float(ghv(x, z)[0]); gha = ghv
X = lambda x: (x - OX) / S
Z = lambda z: (z - OZ) / S
Y = lambda h: h / S
if __name__ == '__main__':
    print('원점', OX, OZ, '부지', [(round(g.area), [round(v) for v in PX(*g.centroid.coords[0])]) for g in SITE], '격자', TNX, TNZ)
    from PIL import Image
    v = np.clip((T + 58) / 30, 0, 1); im = np.dstack([v * 255, v * 255, v * 255]).astype(np.uint8); im[mask(SU)] = im[mask(SU)] // 2 + np.array([0, 90, 0], np.uint8); im[mask(RB)] = im[mask(RB)] // 2 + np.array([90, 90, 0], np.uint8); Image.fromarray(im).save('/home/claude/w/T.png')
    for n, r in RD.items():
        d = [gh(*r.at(t)[:2]) - LIFT - r.at(t)[2] for t in np.linspace(0, r.len, 9)]; print(n, r.kind, [round(v, 1) for v in d])

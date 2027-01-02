# 평화의공원: 서울에너지드림센터, 별자리광장과 메트로폴리스길, 유니세프광장과 돌 물가, 시장 건물, 작업장, 테니스장, 놀이터, 주차장
from kit2 import *
from north import lot, rows, stalls, tent, court, V
M_.clear(); rq.seed(21)
P0 = (GP + LIFT) / S
# ── 시장(마포농수산물시장) ──
ix = lambda *q: N(*q)
b1, b2 = N((1421.5, 895), (1479, 895), (1479, 1029), (1421.5, 1029)), N((1440, 952), (1478, 952), (1478, 1028.5), (1440, 1028.5))
yb = gy(1450, 960) - .05; walls('facade', b1, yb - .5, yb + 8.4, '#d5dade'); flat('metal', b1.difference(b2), yb + 8.4, '#c5d0d9'); walls('metal', b2, yb + 8.4, yb + 10.4, '#dbe3e8'); flat('metal', b2, yb + 10.4, '#d9e2e8')
M_['metal'][2][:] = [np.stack([u[:, 0], u[:, 1]], 1) for u in M_['metal'][2]]
walls('paint', b1.buffer(.25), yb + 7.9, yb + 8.75, '#8fa4b4'); walls('paint', b1.buffer(-.1), yb + 8.2, yb + 8.75, '#8fa4b4', out=False)
f = fr(1450.2, 962, 0); f.y = yb; W2, H2 = 1.33336 * 57.5 / 2, 1.33336 * 134 / 2
for i in range(12):
    b = -H2 + 9 + i * 14.4
    for a, fc in ((-W2 - .05, 'w'), (W2 + .05, 'e')): box_('win', f, a - .03, a + .03, b - 5.4, b + 5.4, .2, 3.6, faces=fc); box_('win', f, a - .03, a + .03, b - 5.4, b + 5.4, 5, 6.6, faces=fc)
    box_('paint', f, -W2 - 2.6, -W2, b - 6, b + 6, 3.9, 4.1, '#3d7f5a')
    box_('paint', f, -W2 + 6, -W2 + 8, b - .5, b + .5, 8.4, 9.3, '#a9b4bb')
for a in np.linspace(-W2 + 6, W2 - 6, 5): box_('win', f, a - 4.6, a + 4.6, -H2 - .08, -H2 - .02, .2, 3.8, faces='n'); box_('win', f, a - 4.6, a + 4.6, H2 + .02, H2 + .08, .2, 3.8, faces='s')
hall(1469, 1038, 0, 20, 17, 5, roof='roofc'); box_('metalw', fr(1436, 1034, 0, 4.2), -18, 18, -3, 3, 0, .2)
# ── 작업장 두 동 ──
def shed(Q, h, roof, wc='#e2e2dd', rc='#ffffff', dots=False):
    g = N(*Q); y = P0; walls('facade', g, y - .5, y + h, wc); flat(roof, g.buffer(.3), y + h + .1, rc); walls('paint', g.buffer(.3), y + h - .4, y + h + .1, '#b9beBe'.lower())
    if dots:
        b = g.bounds
        for i in range(int((b[2] - b[0]) // 9) + 1):
            for j in range(int((b[3] - b[1]) // 9) + 1):
                p = Point(b[0] + i * 9 + (j % 2) * 4.5, b[1] + j * 9)
                if g.buffer(-3).contains(p): box_('paint', Fr(X(p.x), Z(p.y), .65, y + h + .1), -.5, .5, -.5, .5, 0, .6, '#4a4d50')
shed([(1072, 1268), (1089, 1281), (1068, 1308.5), (1051, 1295)], 8, 'metalw', rc='#dfe6e6'); shed([(1089, 1281), (1115, 1300), (1097, 1326), (1070.5, 1306)], 7.4, 'roofc', dots=True); shed([(1110, 1310), (1115, 1313), (1106, 1325), (1101, 1321)], 4, 'roofc')
shed([(1046, 1301), (1063, 1313), (1036, 1350), (1019, 1337)], 8, 'metalw', rc='#dfe6e6'); shed([(1060, 1318), (1086, 1339), (1063, 1371), (1037, 1350)], 7.4, 'roofc', dots=True); shed([(1081, 1347), (1086, 1350), (1076, 1362), (1072, 1358)], 4, 'roofc')
for i, (px, py, l) in enumerate(((1045, 1308.5, 9), (1050, 1314, 26), (1051, 1319, 17), (1049, 1323.5, 14), (1039, 1328, 27), (1035.5, 1332.5, 28), (1032, 1337.5, 28))): g = Fr(*xz(px, py), .09, P0 + 8.4); q = (g(-l / 2, 1.5, 0), g(l / 2, 1.5, 0), g(l / 2, -1.5, 1.1), g(-l / 2, -1.5, 1.1)); quad('solar', *q); quad('paint', q[1], q[0], q[3], q[2], '#c9cdcf')
shed([(1157, 1320), (1172, 1333), (1166, 1340), (1150, 1326)], 3.6, 'metal', rc='#b7c7ab'); hall(1129, 1327, .65, 15, 20, 4, roof='grass', wc='#b7ada0'); hall(1122, 1314, .65, 6, 12, 3, roof='roofc')
for px, py, a in ((1092, 1322, .65), (1095, 1324.5, .65), (1118, 1328, .65), (1115, 1331, .65), (1094, 1368, -.7), (1108, 1337, 0)): car(*D(px, py), a)
# ── 서울에너지드림센터: 비스듬히 벌어지는 흰 건물 ──
c0 = np.array(xz(985.5, 1135.5)); yd = gy(985.5, 1135.5); rot = -.06
def ngon(r, n, a0, y, sq=1): return [(c0[0] + r * cos(a0 + i * 2 * pi / n), y, c0[1] + r * sin(a0 + i * 2 * pi / n)) for i in range(n)]
OUT = [np.array(xz(*p)) for p in ((981.5, 1112.5), (998.5, 1117), (1007, 1131), (1003, 1148.5), (987.5, 1157), (972, 1153), (962, 1137), (967, 1122))]; n_ = 8
LOW = [c0 + (p - c0) * (.70 if i % 2 else .80) for i, p in enumerate(OUT)]; HI = [yd + (15.2 if i % 2 else 14.0) for i in range(n_)]; MID = [c0 + (p - c0) * .99 for p in OUT]; MY = [yd + (5.2 if i % 2 else 8.4) for i in range(n_)]
v3 = lambda p, y: (p[0], y, p[1])
for i in range(n_):
    j = (i + 1) % n_; A, B, C_, E_, F_, H_ = v3(LOW[i], yd - .3), v3(LOW[j], yd - .3), v3(MID[j], MY[j]), v3(MID[i], MY[i]), v3(OUT[j] * .97 + c0 * .03, HI[j]), v3(OUT[i] * .97 + c0 * .03, HI[i])
    up = i % 2 == 0
    for q in ((A, C_, E_), (A, B, C_)) if up else ((A, B, E_), (B, C_, E_)): tri('facw', *q[::-1]); tri('facw', *q)
    for q in ((E_, C_, H_), (C_, F_, H_)) if up else ((E_, C_, F_), (E_, F_, H_)): tri('facw', *q[::-1]); tri('facw', *q)
    # 세로 살이 있는 어두운 창
    L2 = lambda a, b, t: tuple(a[k] + (b[k] - a[k]) * t for k in range(3)); o = np.array(((A[0] + B[0]) / 2 - c0[0], 0, (A[2] + B[2]) / 2 - c0[1])); o = o / np.linalg.norm(o) * .12
    a, b, c, d = [tuple(np.array(p) + o) for p in (L2(L2(E_, H_, .22), L2(C_, F_, .22), .12), L2(L2(E_, H_, .22), L2(C_, F_, .22), .88), L2(L2(E_, H_, .66), L2(C_, F_, .66), .88), L2(L2(E_, H_, .66), L2(C_, F_, .66), .12))]; both('louv', a, b, c, d); a, b, c, d = [tuple(np.array(p) + o) for p in (L2(A, B, .2), L2(A, B, .8), L2(L2(A, E_, .5), L2(B, C_, .5), .8), L2(L2(A, E_, .5), L2(B, C_, .5), .2))]; both('win', a, b, c, d)
PROP['facw'] = dict(rough=.6); tx('louv', pavers(['#3c4a55', '#33414c'], '#8d9aa3', 12, 2, a=3), (4, 4), rough=.4)
RF = [v3(OUT[i] * .97 + c0 * .03, HI[i]) for i in range(n_)]; cen = (c0[0], yd + 14, c0[1]); [tri('paint', RF[(i + 1) % n_], RF[i], cen, '#eceeec') for i in range(n_)]
g = Fr(*c0, rot, yd + 15.3)
for i in range(7): b = -18.5 + i * 5.4; w = 20 if i not in (2, 3, 4) else None; [quad('solar', g(a0, b + 4.9, 0), g(a1, b + 4.9, 0), g(a1, b, .5), g(a0, b, .5)) for a0, a1 in (((-20, 20),) if w else ((-20, -7), (7, 20)))]
for a in (-20, -7, 7, 20): box_('paint', g, a - .15, a + .15, -18.5, 19, -1.6, -.05, '#cfd3d3')
for px, py, l in ((937, 1164, 9), (937, 1170, 19), (933, 1177, 20)): g = Fr(*xz(px, py), -.1, gy(px, py)); quad('solar', g(-l / 2, 1.8, .6), g(l / 2, 1.8, .6), g(l / 2, -1.8, 2.3), g(-l / 2, -1.8, 2.3)); quad('paint', g(l / 2, 1.8, .6), g(-l / 2, 1.8, .6), g(-l / 2, -1.8, 2.3), g(l / 2, -1.8, 2.3), '#b9bec0'); [bar(g(a, b, 0), g(a, b, h), .14, '#a9afb1') for a in np.linspace(-l / 2 + 1, l / 2 - 1, 4) for b, h in ((1.5, .7), (-1.5, 2.1))]
for px, py in ((947, 1148), (950, 1152), (953, 1149)): car(*D(px, py), rq.uniform(0, 3))
# ── 별자리광장 ──
y = gy(*STAR); walls('paint', circ(*STAR, 7), y - .1, y + .5, '#f1efe9'); flat('white', circ(*STAR, 7), y + .5); walls('slate', circ(*STAR, 9.6), y - .1, y + .14); flat('slate', circ(*STAR, 9.6).difference(circ(*STAR, 7)), y + .14)
g = fr(1071, 1061.5, .95); box_('tent', g, -6, 6, -7, 7, 3.3, 3.5, '#f3f2ec'); [bar(g(a, b, 0), g(a, b, 3.3), .18, '#d9dbd9') for a in (-5.6, 5.6) for b in (-6.5, 0, 6.5)]
tx('granw', pavers(['#e6e3da', '#dfdcd3'], '#bfbbb0', 2, 4, a=3), (3, 4))
for px, py, a in ((1133.5, 1009.5, .95), (1149.5, 1018.5, .95)): g = fr(px, py, a); box_('granw', g, -1.7, 1.7, -.55, .55, -.2, 5.4); box_('paint', g, -1.9, 1.9, -.7, .7, 5.4, 5.7, '#8f8b80')       # 공원 어귀 돌기둥
# 놀이터(둥근 마당)
def play(px, py, cols, r=7):
    f = fr(px, py, .4)
    for a, b in ((-1.5, -1.5), (1.5, -1.5), (1.5, 1.5), (-1.5, 1.5)): bar(f(a, b, 0), f(a, b, 3.4), .16, cols[0])
    box_('paint', f, -1.6, 1.6, -1.6, 1.6, 1.5, 1.62, cols[1], 'nsewtb'); T_ = [f(a, b, 3.4) for a, b in ((-1.9, -1.9), (1.9, -1.9), (1.9, 1.9), (-1.9, 1.9))]; [tri('paint', T_[(i + 1) % 4], T_[i], f(0, 0, 4.9), cols[2]) for i in range(4)]; [tri('paint', T_[i], T_[(i + 1) % 4], f(0, 0, 4.9), cols[2]) for i in range(4)]
    for s in (-.5, .5): quad('paint', f(1.6, s, 1.6), f(4.8, s, .3), f(4.8, s, .6), f(1.6, s, 1.95), cols[3]); quad('paint', f(4.8, s, .3), f(1.6, s, 1.6), f(1.6, s, 1.95), f(4.8, s, .6), cols[3])
    both('paint', f(1.6, .5, 1.6), f(4.8, .5, .3), f(4.8, -.5, .3), f(1.6, -.5, 1.6), cols[3])
    for i in range(6): bar(f(-1.6 - (5 - i) * .28, -.5, .25 * (i + 1)), f(-1.6 - (5 - i) * .28, .5, .25 * (i + 1)), .08, cols[0])
def dome(px, py, r, col, n=8):
    x, y, z = pt(px, py); R_ = [[(x + r * cos(a) * sin(b), y + r * .9 * cos(b), z + r * sin(a) * sin(b)) for a in np.arange(n) * 2 * pi / n + (k % 2) * pi / n] for k, b in enumerate((.35, .95, 1.55))]
    for k in range(3): [bar(R_[k][i], R_[k][(i + 1) % n], .07, col, n=3) for i in range(n)]
    for k in range(2): [(bar(R_[k][i], R_[k + 1][i], .07, col, n=3), bar(R_[k][i], R_[k + 1][(i + (1 if k % 2 else -1)) % n], .07, col, n=3)) for i in range(n)]
play(1052, 1050, ['#3f7f9f', '#e9b53c', '#58a8a0', '#e8622e']); dome(1046, 1060, 3.2, '#5fb0a6'); play(1061, 1057, ['#8a5a9c', '#7fb34a', '#e07a3f', '#3f8fc0']); play(1297, 1232, ['#6a8f4a', '#e9b53c', '#c9574a', '#3f8fc0']); dome(1303, 1240, 3, '#d98a3a'); tent(1307, 1214, 5, 4.6, 8, '#a9dedb')
# 비둘기 모래마당 대신 놀이터(북서쪽 모래밭)
play(1092, 866, ['#6a8f4a', '#d9a53c', '#4a8fb0', '#e8622e']); hall(1102, 872, .6, 3.4, 3.4, 2.6, roof='metalw', win=False)
# ── 연못가 ──
f = N(*[PX(*p) for p in list(line_([(1111.5, 1127.5), (1129, 1142.5)], 3.0, 2, 2).exterior.coords)[:-1]]); flat('timber', f, P0 + .1); flat('timber', f, P0 - .3, up=False); walls('timber', f, P0 - .3, P0 + .1)
for s in (-1, 1): a, b = np.array(xz(1111.5, 1127.5)), np.array(xz(1129, 1142.5)); d = (b - a) / np.hypot(*(b - a)); nn = np.array((-d[1], d[0])) * 1.45 * s; rail2([(*(a + nn),)[0:1] + (P0 + .1,) + (*(a + nn),)[1:], (*(b + nn),)[0:1] + (P0 + .1,) + (*(b + nn),)[1:]], glass=False, col='#8a6a4a')
ZZ = [(1268, 1158), (1270, 1150), (1282, 1146), (1284, 1150), (1290, 1148), (1291, 1154), (1304, 1147)]; f = line_(ZZ, 2.2, 1, 2); flat('timber', f.segmentize(9), lambda x, z: ghv(x, z) / S + .3); walls('timber', f.segmentize(9), lambda p: gh(p[0] * S + OX, p[1] * S + OZ) / S - .1, lambda p: gh(p[0] * S + OX, p[1] * S + OZ) / S + .3)
f = N((1298, 1146), (1303, 1142), (1308, 1147), (1303, 1152)); flat('timber', f, lambda x, z: ghv(x, z) / S + .32)
# 물가 낮은 난간과 걸터앉는 돌턱, 벤치, 등
EP = POND.buffer(1.6 * S).exterior; t = 0; seg = []
while t < EP.length:
    p = EP.interpolate(t); inside = PROM.buffer(6).contains(p) and not BEACH.buffer(6).contains(p)
    if inside: seg.append((X(p.x), P0, Z(p.y)))
    if (not inside or t + 5 >= EP.length) and len(seg) > 1: rail2(seg, .95, glass=False, col='#7e878b'); seg = []
    elif not inside: seg = []
    t += 5
for dd in (6, 12): walls('stone2', BEACH.buffer(-dd).intersection(BEACH), P0 - .1, P0 + .02)
tx('stone2', noise('#d3ccbd', 5), (4, 4)); tx('granl', pavers(['#d6d1c6', '#cfcabf', '#dcd8ce'], '#b7b2a6', 5, 5), (4, 4))
for off, st in ((8, 26), (29, 30)):
    L = POND.buffer(off * S).exterior
    for t in np.arange(0, L.length, st * S):
        p = L.interpolate(t)
        if p.y < D(0, 1112)[1] and p.x > D(1095, 0)[0] and not UNI.contains(p) and RB.distance(p) > 6: lamp(p.x, p.y, 4.6); a = atan2(p.y - POND.centroid.y, p.x - POND.centroid.x) + pi / 2; q = PX(p.x + 9 * cos(a), p.y + 9 * sin(a)); bench(*q, a)
for px, py in ((1269, 1031), (1281, 1035), (1255, 1060), (1281, 1066)): g = fr(px, py); box_('granw', g, -1.6, 1.6, -1.6, 1.6, -.1, .5); bush(*D(px, py), 1.1, y=gy(px, py) + .45)
for t in np.linspace(.03, .97, 9):
    for M1_, M2_, s in ((MW[0], MW[3], -1), (ME[0], ME[3], 1)): q = (M1_[0] + (M2_[0] - M1_[0]) * t + s * 2.9, M1_[1] + (M2_[1] - M1_[1]) * t + s * 2.1); lamp(*D(*q), 4.6, ang=2.2); bench(q[0] + 2, q[1] - 2.9, 2.2)
for q in ((1078, 1058), (1100, 1066), (1110, 1052), (1066, 1094), (1085, 1100), (1122, 1028), (1140, 1016)): lamp(*D(*q), 5)
# ── 테니스장, 잔디마당 정자, 공원 안 작은 건물 ──
def ten(px, py):
    o = D(px, py); c = lambda u, v: PX(o[0] + S * u, o[1] + S * v)
    for w in (5.48, 4.11): [strip(c(s * w, -11.9), c(s * w, 11.9), .09) for s in (-1, 1)]
    for v, w in ((-11.9, 5.48), (11.9, 5.48), (-6.4, 4.11), (6.4, 4.11)): strip(c(-w, v), c(w, v), .09)
    strip(c(0, -6.4), c(0, 6.4), .09); a, b = pt(*c(-6.3, 0)), pt(*c(6.3, 0)); both('net', a, b, (b[0], b[1] + 1, b[2]), (a[0], a[1] + 1, a[2])); [bar(q, (q[0], q[1] + 1.1, q[2]), .1, '#e9ebe9') for q in (a, b)]; bar((a[0], a[1] + 1, a[2]), (b[0], b[1] + 1, b[2]), .07, '#f4f5f2')
ten(1333.5, 1207); ten(1346, 1207); e = qpx(TEN.buffer(.6)); fence(e + e[:1], 3.6)
hall(1407, 1121, .06, 7, 22, 3.6, roof='metal', rc='#a9c0d2'); hall(1409, 1104, 0, 8, 10, 3, roof='metal', rc='#8fb59a'); hall(1443, 1092, .03, 24, 26, 6.5, roof='metal', rc='#8cb89a', gable=1.4); hall(1442, 1098, .03, 11, 13, 8, roof='metalw'); hall(1444, 1131, .05, 23, 11, 4, roof='roofc')
hall(999, 1248, .75, 7, 9, 3, roof='metalw'); hall(1274, 897, 0, 8, 10, 3.2, roof='metalw'); hall(1391, 899, 0, 7, 11, 3.4, roof='metal', rc='#e08f97')
for px, py, a in ((1062, 1178, .7), (1050, 1205, .3), (956, 1184, 1.2), (962, 1196, .2), (1078, 1026, .2), (1092, 1014, 0)): f = fr(px, py, a); hh = 2.9; [bar(f(x, z, 0), f(x, z, hh), .16, '#8a6a4a') for x in (-2, 2) for z in (-2, 2)]; Q = [f(a_, b_, hh) for a_, b_ in ((-2.7, -2.7), (2.7, -2.7), (2.7, 2.7), (-2.7, 2.7))]; [(tri('paint', Q[(i + 1) % 4], Q[i], f(0, 0, hh + 1.5), '#8d7a62'), tri('paint', Q[i], Q[(i + 1) % 4], f(0, 0, hh + 1.5), '#8d7a62')) for i in range(4)]; box_('timber', f, -1.9, 1.9, -1.9, 1.9, .05, .42)
# ── 피크닉장: 숲 속 나무 탁자 ──
def picnic(px, py, a):
    f = fr(px, py, a); box_('timber', f, -.95, .95, -.38, .38, .7, .78, faces='nsewtb'); [box_('timber', f, -.95, .95, s * .78 - .14, s * .78 + .14, .4, .46, faces='nsewtb') for s in (-1, 1)]
    for x in (-.65, .65): [bar(f(x, s * .8, 0), f(x, s * .22, .72), .09, '#6b5238') for s in (-1, 1)]; bar(f(x, -.8, .38), f(x, .8, .38), .07, '#6b5238')
for px, py, a in ((1156, 1266, .2), (1163, 1262, -.3), (1171, 1261, .4), (1179, 1265, 0), (1158, 1273, .6), (1166, 1270, -.1), (1175, 1271, .3), (1183, 1271, .8), (1167, 1278, 0), (1131, 1257, .2), (1138, 1259, -.4), (1138, 1291, .5), (1144, 1294, 0)): picnic(px, py, a)
# ── 주차장 ──
def rowbetween(s0, s1, kind, occ):                                     # 나란한 녹지띠 두 줄 사이: 양쪽에 차를 세운다
    (a0, b0), (a1, b1) = s0, s1; A0, B0, A1, B1 = [np.array(xz(*p)) for p in (a0, b0, a1, b1)]; l = np.hypot(*(B0 - A0)); w = np.hypot(*((A1 + B1) / 2 - (A0 + B0) / 2))
    for (A, B), o in (((A0, B0), 1), ((A1, B1), -1)):
        d = (B - A) / np.hypot(*(B - A)); n = np.array((d[1], -d[0])); n = n if n @ ((A1 + B1) / 2 - (A0 + B0) / 2) * o > 0 else -n
        if kind == 'car':
            k = int((l - 2) / 2.5)
            for i in range(k + 1): p = A + d * (1 + i * 2.5) + n * 1.7; q = p + n * 4.8; strip(PX(p[0] * S + OX, p[1] * S + OZ), PX(q[0] * S + OX, q[1] * S + OZ), .1)
            for i in range(k):
                if rq.random() < occ: p = A + d * (2.25 + i * 2.5) + n * 4.2; car(p[0] * S + OX, p[1] * S + OZ, atan2(n[1], n[0]) + (pi if rq.random() < .3 else 0))
        elif o > 0:
            m = (A0 + A1) / 2; e = (B0 + B1) / 2; d2 = (e - m) / np.hypot(*(e - m)); k = int(np.hypot(*(e - m)) / 13.5)
            for i in range(k):
                if rq.random() < occ: p = m + d2 * (7 + i * 13.5) + n * rq.choice([-3.2, 3.2]) * (w > 14); car(p[0] * S + OX, p[1] * S + OZ, atan2(d2[1], d2[0]), 'bus')
k0 = 0
for L in LOTS:
    q = STRIPS[k0:k0 + L['n'] + 1]; k0 += L['n'] + 1; [rowbetween(a, b, 'car' if L['t'] == 'car' else 'bus', .3 if L['t'] == 'car' else .55) for a, b in zip(q, q[1:])]
for a, b in (((1109, 879), (1123, 906)), ((1118, 875), (1132, 903)), ((1100, 894), (1108, 912))): lot(a, b, (3.6, -1.7), 11, .5)
for i in range(4): lot((1090 + i * 9, 926 + i * 1.5), (1097 + i * 9, 946 + i * 2), (3.7, -1.3), 9, .55)
for i in range(5): car(*D(1146 + i * 1.5, 922 + i * 8.5), .35, 'bus')
for a, b, t in (((1361, 903), (1357, 920), .6), ((1371, 902), (1366, 922), .6), ((1381, 904), (1377, 920), .5)): lot(a, b, (3.9, 1), 10, t)
for i in range(3): lot((1350 + i * 7, 928 + i * 8), (1383 - i * 3, 944 + i * 9), (-1.4, 3.5), 16, .5)
for i in range(4):
    for j in range(3): car(*D(1351 + i * 9 + j * 6.3, 1030 + i * 2.2 - j * 10.6), -1.03, 'bus')
for a, b in (((1388, 905), (1388, 1036)), ((1408, 905), (1408, 1030))): lot(a, b, (3.9, 0) if a[0] > 1400 else (3.9, 0), 60, .6)
for i, (px, py) in enumerate(((1345, 1008), (1338, 1018), (1346, 1020))): car(*D(px, py), .4)
for g in MALL:                                                        # 광장 나무띠 경계
    walls('stone2', g, P0 - .1, P0 + .35); flat('stone2', g.difference(g.buffer(-.5 * S)), P0 + .35); walls('stone2', g.buffer(-.5 * S), P0 - .1, P0 + .35, out=False)
if __name__ == '__main__': print(save(HERE + '/build/park.glb', '평화의공원'))

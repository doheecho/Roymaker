# 경기장 둘레: 남쪽 다리와 태양광 지붕, 북쪽 광장, 보조경기장, 풋살장, 불광천 건너는 다리, 주차장
from kit2 import *
G0 = (GS + LIFT) / S; YD = G0 + DKH
V = lambda q, y: (X(D(*q)[0]), y, Z(D(*q)[1]))
# ── 남쪽 다리: 월드컵로를 건너 평화의공원으로 ──
Wo = [(1307.5, 806), (1306, 822), (1296, 862), (1288, 893), (1282, 922)]; Eo = [(1338, 939), (1342, 922), (1351, 888), (1364, 838), (1369, 820), (1371, 808)]
HOLE1 = N((1329, 818), (1347, 821.5), (1331.5, 887), (1314, 880)); HOLE2 = N((1308, 892), (1327, 897), (1325, 907), (1306, 902))
import stadium_ring as SR
DKS = N(*Wo, *Eo).difference(SR.RING_IN).difference(HOLE1).difference(HOLE2)
tx('dk', pavers(['#cfc8b8', '#c8c1b1', '#d5cebf'], '#aaa393', 3, 3, a=3), (4.5, 4.5)); flat('dk', DKS, YD + .01); flat('conc', DKS, YD - 1.3, '#d0d0cc', up=False); walls('panel2', DKS, YD - 1.3, YD + .01); tx('panel2', pavers(['#c9cbca', '#c4c6c5'], '#a2a5a5', 3, 2, a=2), (6, 3))
def rl(q, flipcol='#c3c8ca'): rail2([V(p, YD) for p in q])
rl(Wo[1:]); rl(Eo[:5]); rl([(1329, 818), (1347, 821.5), (1331.5, 887), (1314, 880), (1329, 818)]); rl([(1308, 892), (1327, 897), (1325, 907), (1306, 902), (1308, 892)])
for (a, b) in (((1317, 815), (1299, 884)), ((1311, 822), (1294, 884)), ((1351, 826), (1335, 889)), ((1359, 830), (1344, 889))):     # 바닥등
    for t in np.linspace(.03, .97, 12): x, y, z = V((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), YD); box_('paint', Fr(x, z, .24, y), -.35, .35, -.35, .35, 0, .42, '#4b4f52')
for q in ((1300, 832), (1318, 835), (1343, 842), (1359, 846), (1290.5, 872), (1310, 876), (1333, 882), (1349, 886)):                    # 다리 기둥(차도 밖)
    if RB.buffer(-6).contains(Point(D(*q))): continue
    x, y, z = pt(*q); cyl(x, z, y - .2, YD - 1.3, 1.0, n=10, col='#c4c5c2', cap=False)
# 다리 남쪽 밑: 지하철역 쪽 건물, 계단, 태양광 지붕
BSE = N((1291, 895), (1346, 909), (1338, 939), (1282, 922)).difference(HOLE2); walls('win2', BSE, G0 - .4, YD - 1.3); tx('win2', (lambda im: im)(pavers(['#6f818b', '#677983', '#778994'], '#c9cdcd', 4, 2, a=2)), (8, 5), rough=.35)
A_, B_ = np.array(V((1282, 922), YD)), np.array(V((1338, 939), YD)); e = B_ - A_; L_ = np.hypot(e[0], e[2]); ang = atan2(e[2], e[0]); f = Fr((A_[0] + B_[0]) / 2, (A_[2] + B_[2]) / 2, ang)
import stadium_ring
gb = gy(1306, 938); k = round((YD - gb) / .165); dh = (YD - gb) / k
for i in range(k):
    y = YD - i * dh; b0 = i * .33; w = L_ / 2 - 2; quad('stone2', f(-w, b0 + .33, y - dh), f(w, b0 + .33, y - dh), f(w, b0 + .33, y), f(-w, b0 + .33, y), '#d8d2c4'); quad('stone2', f(-w, b0 + .33, y), f(w, b0 + .33, y), f(w, b0, y), f(-w, b0, y))
tx('stone2', noise('#d3ccbd', 5), (4, 4)); R_ = k * .33
for a in (-L_ / 2 + 2, L_ / 2 - 2): both('panel2', f(a, 0, gb - .3), f(a, R_, gb - .3), f(a, R_, gb), f(a, 0, YD))
for a in np.linspace(-L_ / 2 + 2, L_ / 2 - 2, 7): bar(f(a, 0, YD + .95), f(a, R_, gb + .95), .07, '#a9b0b2'); [bar(f(a, R_ * t, YD + (gb - YD) * t), f(a, R_ * t, YD + (gb - YD) * t + .95), .05, '#a9b0b2') for t in (0, .33, .66, 1)]
y0, y1 = YD + 4.4, YD + 3.2; q = [f(-L_ / 2, 8.2, y1), f(L_ / 2, 8.2, y1), f(L_ / 2, -1.2, y0), f(-L_ / 2, -1.2, y0)]; quad('solar', *q); quad('paint', q[1], q[0], q[3], q[2], '#e3e6e6'); [bar(a, b, .32, '#dfe2e2') for a, b in zip(q, q[1:] + q[:1])]
for a in np.linspace(-L_ / 2 + 2, L_ / 2 - 2, 7): bar(f(a, -.6, YD), f(a, -.6, y0 - .1), .28, '#dfe2e2'); bar(f(a, -.6, YD + 2.6), f(a, 7.6, y1 - .05), .18, '#dfe2e2'); bar(f(a, -1.2, y0 - .15), f(a, 8.2, y1 - .15), .2, '#dfe2e2')
# ── 북쪽 광장 ──
PY = (PLN + LIFT) / S
for a, b in (((1350, 575), (1364.5, 574)), ((1367, 574), (1388, 572.5))):       # 유리 온실 같은 지붕창
    p, q = np.array(xz(*a)), np.array(xz(*b)); d = q - p; l = np.hypot(*d); g = Fr(*((p + q) / 2), atan2(d[1], d[0]), PY); box_('win', g, -l / 2, l / 2, -3, 3, 0, 2.3); [quad('railg', *c, '#bcd0d8') for c in ((g(-l / 2, 3, 2.3), g(l / 2, 3, 2.3), g(l / 2, 0, 3.6), g(-l / 2, 0, 3.6)), (g(l / 2, -3, 2.3), g(-l / 2, -3, 2.3), g(-l / 2, 0, 3.6), g(l / 2, 0, 3.6)))]; [(bar(g(t, 3, 2.3), g(t, 0, 3.6), .1, '#e8eaea'), bar(g(t, -3, 2.3), g(t, 0, 3.6), .1, '#e8eaea')) for t in np.linspace(-l / 2, l / 2, max(3, int(l / 2)))]
NG = N((1391, 567), (1416.5, 573), (1409, 600), (1384, 594)); flat('dk', NG, PY + .06)
for r0 in (3, 6, 9): flat('gran2', rect(1421, 503, AUX_A, r0 * 2, r0 * 2).difference(rect(1421, 503, AUX_A, r0 * 2 - 1.1, r0 * 2 - 1.1)), lambda x, z: ghv(x, z) / S + .03, '#6d7073')
TEX['gran2'] = (webp(noise('#ffffff', 5, 64)), (4, 4)); PROP['gran2'] = {}
AW = smooth([(1464.5, 513), (1455, 520), (1449, 530), (1445.5, 543), (1445, 555), (1449, 566)], n=5); a = [pt(*p) for p in AW]            # 둥근 흰 벽
for p, q in zip(a, a[1:]): d = np.array((q[2] - p[2], 0, p[0] - q[0])); d = d / np.linalg.norm(d) * .5; p, q = np.array(p) - (0, .3, 0), np.array(q) - (0, .3, 0); h = np.array((0, 1.5, 0)); both('paint', p, q, q + h, p + h, '#e9e8e3'); both('paint', p + d, q + d, q + d + h, p + d + h, '#e9e8e3'); both('paint', p + h, q + h, q + d + h, p + d + h, '#f3f2ee')
for i in range(6): c = [(1456 + i * 3.6, 545 - i * .5), (1457.5 + i * 3.4, 556)]; p, q = pt(*c[0]), pt(*c[1]); both('stone2', p, q, (q[0], q[1] + .42, q[2]), (p[0], p[1] + .42, p[2])); w = (q[2] - p[2], p[0] - q[0]); l = hypot(*w); w = (w[0] / l * 1.0, w[1] / l * 1.0); both('stone2', (p[0], p[1] + .42, p[2]), (q[0], q[1] + .42, q[2]), (q[0] + w[0], q[1] + .42, q[2] + w[1]), (p[0] + w[0], p[1] + .42, p[2] + w[1]))
a, b = (1484, 513), (1483, 583); p, q = np.array(xz(*a)), np.array(xz(*b)); l = np.hypot(*(q - p)); yg = max(gy(1484, v) for v in range(513, 584, 6)); g = Fr(*((p + q) / 2), atan2((q - p)[1], (q - p)[0]) - pi / 2, yg)     # 긴 유리 회랑
G = np.array([[g(3.9 * sin(t), b_, 3.5 + 1.5 * cos(t) - 0) for t in np.linspace(-1.35, 1.35, 9)] for b_ in np.linspace(-l / 2, l / 2, 24)]); sheet('railg', G, '#9fb8c2'); sheet('railg', G, '#9fb8c2', flip=True)
for b_ in np.linspace(-l / 2, l / 2, 17):
    c = [g(3.9 * sin(t), b_, 3.5 + 1.5 * cos(t)) for t in np.linspace(-1.35, 1.35, 7)]; [bar(u, v, .14, '#dde2e4') for u, v in zip(c, c[1:])]
    for s in (-1, 1): x, y, z = g(s * 3.75, b_, 0); cyl(x, z, Y(gh(x * S + OX, z * S + OZ)) - .2, yg + 3.9, .13, n=6, col='#dde2e4', cap=False)
# 흰 천막과 작은 건물들
def tent(px, py, r, h, n=12, col='#f6f5f0'):
    x, y, z = pt(px, py)
    for i in range(n): a, b = i * 2 * pi / n, (i + 1) * 2 * pi / n; P1, P2 = (x + r * cos(a), y + h * .55, z + r * sin(a)), (x + r * cos(b), y + h * .55, z + r * sin(b)); M1, M2 = (x + r * .4 * cos(a), y + h * .74, z + r * .4 * sin(a)), (x + r * .4 * cos(b), y + h * .74, z + r * .4 * sin(b)); quad('tent', P2, P1, M1, M2, col); tri('tent', M2, M1, (x, y + h, z), col); i % 2 == 0 and bar((P1[0], y, P1[2]), P1, .12, '#dfe2e2')
tent(1477.5, 320.5, 6, 6); tent(1501, 608, 7, 5.5); hall(1477, 451, AUX_A, 6.4, 18, 3.2, roof='metalw'); hall(1504, 583, .1, 10, 5, 3, roof='metalw')
for i in range(4): tent(1473.2 - i * 1.7, 464 + i * 5, 3.2, 3.6, 8)
f = fr(1486, 604, .75); box_('roofc', f, -3, 3, -9, 9, 3.2, 3.6, '#ffffff'); [bar(f(a, b, 0), f(a, b, 3.2), .2, '#d8d9d6') for a in (-2.6, 2.6) for b in (-8, 0, 8)]
# ── 보조경기장과 풋살장 ──
def court(px, py, ang, w, l, kind):
    def c(u, v): o = D(px, py); return PX(o[0] + S * (u * cos(ang) - v * sin(ang)), o[1] + S * (u * sin(ang) + v * cos(ang)))
    L = lambda a, b: strip(c(*a), c(*b)); w2, h = w / 2, l / 2; cr = 9.15 if kind == 'foot' else 3
    for a, b in (((-w2, -h), (w2, -h)), ((w2, -h), (w2, h)), ((w2, h), (-w2, h)), ((-w2, h), (-w2, -h)), ((-w2, 0), (w2, 0))): L(a, b)
    q = [(cr * cos(i * pi / 12), cr * sin(i * pi / 12)) for i in range(25)]; [L(a, b) for a, b in zip(q, q[1:])]
    for s in (-1, 1):
        for a, b in (((20.16, 16.5), (9.16, 5.5)) if kind == 'foot' else ((6.5, 6),)): L((-a, s * h), (-a, s * (h - b))); L((a, s * h), (a, s * (h - b))); L((-a, s * (h - b)), (a, s * (h - b)))
        gw, gh_ = (7.32, 2.44) if kind == 'foot' else (3.2, 2.1); F = lambda u, v, y, s=s: (lambda t: (t[0], t[1] + y, t[2]))(pt(*c(u, s * (h + v))))
        for a in (-gw / 2, gw / 2): bar(F(a, 0, 0), F(a, 0, gh_), .1, '#ffffff'); bar(F(a, 0, gh_), F(a, 1.3, 0), .05, '#e6e8e8')
        bar(F(-gw / 2, 0, gh_), F(gw / 2, 0, gh_), .1, '#ffffff'); both('net', F(-gw / 2, 1.3, 0), F(gw / 2, 1.3, 0), F(gw / 2, 0, gh_), F(-gw / 2, 0, gh_))
    return c
c = court(*AUXC, AUX_A, 68, 105, 'foot'); e = qpx(rect(*AUXC, AUX_A, 84, 124)); fence(e + e[:1], 5)
for u, v in ((-44, -40), (-44, 40), (44, -40), (44, 40)):             # 조명탑
    x, y, z = pt(*c(u, v)); cyl(x, z, y, y + 21, .3, .18, 8, '#c6cbcd', cap=False); g = Fr(x, z, AUX_A, y + 21); s = -1 if u > 0 else 1; box_('paint', g, -.25, .25, -2.2, 2.2, -1.4, 1.4, '#3c4145'); box_('lamp', g, s * .26, s * .27, -2, 2, -1.2, 1.2, '#f6f3e6', 'ew')
PROP['lamp'] = dict(glow=.4)
F = lambda u, v, y=0: (lambda t: (t[0], yst + y, t[2]))(pt(*c(u, v)))
yst = max(gy(*c(-50, v)) for v in (-30, 0, 30))                       # 서쪽 관람석과 흰 천막
for i in range(6):
    u0, u1 = -44.6 - i * .95, -45.55 - i * .95; h = .45 * (i + 1); q = lambda u, v, y: F(u, v, y)
    quad('conc', q(u0, -40, h - .45), q(u0, 40, h - .45), q(u0, 40, h), q(u0, -40, h), '#d9d8d2')if 0 else both('conc', q(u0, -40, h - .45), q(u0, 40, h - .45), q(u0, 40, h), q(u0, -40, h), '#d9d8d2'); both('conc', q(u0, -40, h), q(u0, 40, h), q(u1, 40, h), q(u1, -40, h), '#c9c8c2')
    for v in range(-38, 38, 3): both('paint', q(u0 - .25, v, h + .38), q(u0 - .25, v + 2.6, h + .38), q(u0 - .65, v + 2.6, h + .38), q(u0 - .65, v, h + .38), '#3f6fa8')
both('facade', F(-50.3, -40, -1), F(-50.3, 40, -1), F(-50.3, 40, 3.8), F(-50.3, -40, 3.8)); [both('facade', F(-44.6, v, -1), F(-50.3, v, -1), F(-50.3, v, 2.7), F(-44.6, v, .1)) for v in (-40, 40)]
T5 = np.linspace(-21, 21, 31); G = np.array([[F(u, v, 6.2 - (u + 51) * .12 + (abs(((v + 21) / 8.4) % 1 - .5) * 2) * 1.1 - .9 * (1 - ((u + 47) / 5) ** 2) * .5) for u in (-52, -49, -46, -43)] for v in T5]); sheet('tent', G, '#f7f6f2', smooth=False)
for v in np.linspace(-21, 21, 6): bar(F(-50.4, v), F(-50.4, v, 7), .2, '#dfe2e2'); bar(F(-50.4, v, 3.6), F(-43.5, v, 6.2), .12, '#dfe2e2')
g = FUT[0]
for s in (-1, 1): o = D(g[0], g[1]); court(*PX(o[0] + S * s * 11 * cos(g[2]), o[1] + S * s * 11 * sin(g[2])), g[2], 19.5, 40, 'futsal')
court(*FUT[1][:3], 15, 23, 'futsal')
for g in FUT: e = qpx(rect(g[0], g[1], g[2], g[3] + 1.5, g[4] + 1.5)); fence(e + e[:1], 4)
court(1200.5, 745.5, radians(-5), 40, 44, 'futsal'); e = qpx(rect(1200.5, 745.5, radians(-5), 49, 51)); fence(e + e[:1], 3.5)
# ── 불광천 건너는 보행 다리 ──
a, b = np.array(V((1513, 605), 0)), np.array(V((1566, 607), 0)); ya, yb = gy(1513, 605), gy(1566, 607); d = b - a; l = np.hypot(d[0], d[2]); g = Fr(a[0], a[2], atan2(d[2], d[0])); n = 16; top = max(ya, yb, Y(-44)); H = [ya + (yb - ya) * t + 1.6 * sin(pi * t) + max(0, top - (ya + yb) / 2 - 1.2) * sin(pi * t) for t in np.linspace(0, 1, n + 1)]
for s, m in ((0, 'timber'), (.5, 'paint')): G = np.array([[g(l * i / n, w, H[i] + .05 - s) for w in (-2, 2)] for i in range(n + 1)]); sheet(m, G, '#ffffff' if not s else '#dfe3e4', flip=not s)
for w in (-2, 2): sheet('paint', np.array([[g(l * i / n, w, H[i] - .5), g(l * i / n, w, H[i] + .1)] for i in range(n + 1)]), '#f0f1ef', flip=w > 0); sheet('paint', np.array([[g(l * i / n, w, H[i] - .5), g(l * i / n, w, H[i] + .1)] for i in range(n + 1)]), '#f0f1ef', flip=w < 0); rail2([g(l * i / n, w, H[i] + .05) for i in range(n + 1)], glass=False, col='#eef0ef')
for t in (.3, .7): x, _, z = g(l * t, 0, 0); cyl(x, z, Y(gh(x * S + OX, z * S + OZ)) - 1, H[round(t * n)] - .4, .6, n=10, col='#cfd2d1', cap=False)
# ── 경기장 둘레 주차장 ──
def rows(c0, c1, ang, n, occ=.6, kind='car', gap=2.5):               # px 선 c0→c1 위에 차를 나란히(차 방향 ang, 모델 각)
    for i in range(n):
        t = (i + .5) / n; q = (c0[0] + (c1[0] - c0[0]) * t, c0[1] + (c1[1] - c0[1]) * t)
        if rq.random() < occ: car(*D(*q), ang + (pi if rq.random() < .3 else 0), kind)
def stalls(c0, c1, dep, n):                                          # 주차선: c0→c1, 깊이 dep(px 벡터)
    for i in range(n + 1): t = i / n; q = (c0[0] + (c1[0] - c0[0]) * t, c0[1] + (c1[1] - c0[1]) * t); strip(q, (q[0] + dep[0], q[1] + dep[1]), .1, .05)
def lot(c0, c1, dep, n, occ=.55, kind='car'): stalls(c0, c1, dep, n); rows((c0[0] + dep[0] / 2, c0[1] + dep[1] / 2), (c1[0] + dep[0] / 2, c1[1] + dep[1] / 2), atan2(dep[1], dep[0]), n, occ, kind)
if __name__ == '__main__':
    for o in (0, 9): lot((1462 + o * .9, 792 + o), (1490 + o * .6, 764 + o * 1.2), (2.9, 2.9), 16)
    lot((1471, 822), (1496, 795), (-3, -3), 15); lot((1503, 748), (1503, 815), (-4, 0), 34, .4); lot((1229, 700), (1229, 742), (4, 0), 21, .5); lot((1245, 697), (1246, 745), (4, 0), 24, .5); lot((1237, 651), (1262, 615), (2.6, 2.6), 20, .4); rows((1452, 645 + 105), (1462, 735), 2.2, 2, 1, 'bus'); rows((1250, 680), (1250, 690), .0, 2, 1, 'bus')
    lot((1508.5, 356), (1508.5, 379), (4, 0), 12, .6); lot((1519.5, 356), (1519.5, 379), (-4, 0), 12, .6); rows((1415, 592), (1449, 603), .5, 9, .8); rows((1420, 578), (1446, 588), .52, 2, 1, 'bus')
    hall(1259.5, 708, 0, 6, 42, 3.2, roof='metal', rc='#5d8fc0', wc='#e6e9ea'); hall(1283, 604, -.75, 7, 22, 3.2, roof='metal', rc='#8fae9c')
    for r_ in (15, 10.5): flat('granl', circ(1440.5, 836, r_).difference(circ(1440.5, 836, r_ - .7)), G0 + .42); walls('stone2', circ(1440.5, 836, r_), G0 - .2, G0 + .42); walls('stone2', circ(1440.5, 836, r_ - .7), G0 - .2, G0 + .42, out=False)
    for px, py in ((1380, 532), (1400, 548), (1430, 560), (1452, 590), (1470, 630), (1370, 560), (1345, 556), (1396, 510), (1450, 515), (1318, 556)): lamp(*D(px, py), 6)
    for px, py, a in ((1402, 545, .3), (1411, 543, -.2), (1352, 568, .1), (1372, 567, .1), (1384, 567, 0), (1438, 520, .2), (1446, 528, .2)): bench(px, py, a)
    print(save(HERE + '/build/north.glb', '월드컵경기장_북쪽과다리'))

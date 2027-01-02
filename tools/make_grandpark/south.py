# 남쪽·바깥: 아트센터·축구장·구의문·놀이터, 어린이회관·1975씨어터·다빈치뮤지엄·수영장, 학교·유니버설아트센터, 북문 건물
from kit import *
import random
def edge(g, k): q = list(g.exterior.coords)[:-1]; a, b = np.array(q[k % len(q)]), np.array(q[(k + 1) % len(q)]); yw, o = outward(g, a, b); return a, b, yw, o
def toward(g, p):                                       # p(m)를 보는 변
    best = None
    for i in range(len(g.exterior.coords) - 1):
        a, b, yw, o = edge(g, i); m = (a + b) / 2; d = np.array(p) - m; L_ = np.hypot(*(b - a)); s = (d @ o) / (np.hypot(*d) + 1e-6) + min(1, L_ / 20) * .6
        if best is None or s > best[0]: best = (s, a, b, yw, o)
    return best[1:]
def label_(k, g, p, y, off=.15, **kw): a, b, yw, o = toward(g, p); m = (a + b) / 2 + o * off; put_sign(k, (m[0], y, m[1]), yw, **kw); return a, b, yw, o
def park():
    M = Mesh(); r = random.Random(21)
    # 아트센터: 부채꼴 흰 지붕과 붉은 톱니 처마
    g = BL['artc']; y = YB('artc'); M.prism('paint', None, g.buffer(-2), y - .5, y + 7.5, '#f0efea'); band(M, 'glass', g.buffer(-2), y + .5, y + 3.2); M.prism('paint', None, g, y + 7.5, y + 10.4, '#c9453a'); M.poly('paint', g, y + 7.5, False, '#d9d6cf'); ex = list(g.exterior.coords)
    for a, b in zip(ex, ex[1:]):
        a, b = np.array(a), np.array(b); L_ = np.hypot(*(b - a)); n = max(1, round(L_ / 4)); _, o = outward(g, a, b)
        for i in range(n): p = [a + (b - a) * (i + k) / n + o * .06 for k in (0, .5, 1)]; M.tri('paint2', [(p[0][0], y + 7.5, p[0][1]), (p[2][0], y + 7.5, p[2][1]), (p[1][0], y + 10.3, p[1][1])], np.zeros((3, 2)), '#dfe1dd')
    c = g.centroid.coords[0]; rf = g.buffer(.3)
    for a, b in zip(list(rf.exterior.coords), list(rf.exterior.coords)[1:]): M.tri('memb', [(b[0], y + 10.4, b[1]), (a[0], y + 10.4, a[1]), (c[0], y + 12.6, c[1])])
    g = BL['artx']; M.prism('paint', 'conc', g, y - .5, y + 4.2, '#efeae0'); band(M, 'glass', g, y + .6, y + 2.8); cap(M, g, y + 4.2, .2, .5)
    word('s_art', '어린이대공원 아트센터', (255, 255, 255), 'do-hyeon.ttf', bg=(196, 62, 52), name='아트센터'); label_('s_art', g.buffer(-2), L(*D((320, 330))[0]), y + 5.4, h=1.5)
    # 축구장: 철망, 흰 관람막, 조명탑
    q = [L(*p) for p in Z4((594, 96), (727, 57), (811, 262), (670, 315))]; fence(M, q, YG, 3.4, 'net', True, '#4b5a52', 5); a, b = np.array(L(*Z4((604, 150))[0])), np.array(L(*Z4((640, 250))[0])); u = (b - a) / np.hypot(*(b - a)); v = np.array((u[1], -u[0])); dg = degrees(atan2(u[1], u[0]))
    for k in range(5): p = a + (b - a) * (k + .5) / 5 + v * 1.2; y = YG(*p); M.box('memb', p, 9.6, 4.2, y + 3.1, y + 3.3, dg); [M.box('seat', p + v * (s * 1. - .6), 9.4, .7, y, y + .45 + .4 * (s + 1), dg) for s in (-1, 0, 1)]; [M.cyl('paint', p + u * s * 4.6 + v * q_, .06, y, y + 3.1, 5, col='#dcdfe0', cap=False) for s in (-1, 1) for q_ in (-1.9, 1.9)]
    for p in Z4((598, 100), (722, 62), (806, 260), (672, 310)): x, z = L(*p); y = YG(x, z); M.cyl('paint', (x, z), .28, y - .4, y + 19, 8, .16, '#aab0b4', cap=False); M.box('paint', (x, z), 3.2, .3, y + 18.4, y + 20, 30, '#e6e9ea')
    # 구의문: 붉은 벽돌 화분길, 문, 주차장 건물
    a, b = np.array(L(*Z4((700, 566))[0])), np.array(L(*Z4((754, 704))[0])); u = (b - a) / np.hypot(*(b - a)); v = np.array((-u[1], u[0])); dg = degrees(atan2(u[1], u[0])); L_ = np.hypot(*(b - a))
    for s in (-1, 1):
        for k in range(5): p = a + u * L_ * (k + .5) / 5 + v * s * 4.6; y = YG(*p); M.box('rbrick', p, L_ / 5 - 2, 1.7, y - .4, y + .75, dg, top='soil')
    c = np.array(L(*Z4((694, 548))[0])); y = YG(*c); G2 = Mesh(); [G2.box('rbrick', (0, s * 7), 1.6, 1.6, -.5, 5) for s in (-1, 1)]; G2.box('paint', (0, 0), .7, 16.4, 4.4, 6, 0, '#3f6e56'); G2.box('copper', (0, 0), 3, 18, 6, 6.4); M.merge(G2, (c[0], y, c[1]), dg); word('s_gui', '어린이대공원 구의문', (255, 246, 214), 'do-hyeon.ttf', name='구의문'); p = c + u * .4; put_sign('s_gui', (p[0], y + 5.2, p[1]), degrees(atan2(u[0], u[1])), h=.95)
    g = BL['guim']; y = YB('guim'); M.prism('winb', None, g, y - .5, y + 7.6); M.prism('paint', 'paint', g.buffer(.3, join_style=2), y + 7.2, y + 8, '#eef0f0'); M.poly('solar', big(g.buffer(-6)), y + 8.1); g = BL['sev2']; y = YB('sev2'); M.prism('glass', 'conc', g, y - .5, y + 4); cap(M, g, y + 4, .6, .7, '#e4e0d6')
    # 꿈틀꿈틀정원놀이터: 미끄럼틀·그네·그물산
    for i, p in enumerate(Z3((912, 128), (946, 112), (984, 124), (1012, 136), (936, 146), (980, 150))):
        x, z = L(*p); y = YG(x, z); cs = ('#e9574a', '#f2c23c', '#4a90d0', '#58a860')
        if i % 3 == 0:
            T = Mesh(); [T.cyl('paint', (a_, b_), .09, 0, 4.2, 6, col=cs[i % 4], cap=False) for a_ in (-1, 1) for b_ in (-1, 1)]; T.box('wood', (0, 0), 2.2, 2.2, 1.8, 1.95); T.cyl('paint', (0, 0), 1.9, 4, 5.4, 4, .05, cs[(i + 1) % 4], sm=False); T.quad('paint2', (1, 1.95, -.5), (1, 1.95, .5), (4.2, .25, .5), (4.2, .25, -.5), np.zeros((4, 2)), cs[(i + 2) % 4]); [T.bar('paint', (1, 2.2, s), (4.2, .5, s), .07, cs[(i + 2) % 4], 5) for s in (-.5, .5)]; [T.box('paint', (-1.1 - k * .28, 0), .28, 1, 0, 1.6 - k * .4, 0, '#c9a05a') for k in range(4)]
        elif i % 3 == 1: T = Mesh(); [T.bar('paint', (s * 2.4, 0, q_), (s * 2.4, 2.9, 0), .07, cs[i % 4]) for s in (-1, 1) for q_ in (-1, 1)]; T.bar('paint', (-2.4, 2.9, 0), (2.4, 2.9, 0), .07, cs[i % 4]); [(T.box('paint', (k, 0), .5, .25, .5, .56, 0, '#33383c'), [T.bar('paint', (k + e, .55, 0), (k + e, 2.9, 0), .015, '#9aa0a4', 3) for e in (-.22, .22)]) for k in (-1.2, 1.2)]
        else: T = Mesh(); P = [(3 * cos(t), 0, 3 * sin(t)) for t in np.linspace(0, 2 * pi, 7)]; T.bar('paint', (0, 0, 0), (0, 4.4, 0), .1, '#5a6066', 7); [T.bar('paint', p_, (0, 4.2, 0), .035, '#d8432f', 4) for p_ in P]; [T.tube('paint', [(p_[0] * k, 4.2 * (1 - k), p_[2] * k) for p_ in P], .03, '#d8432f', 3) for k in (.3, .55, .8)]
        M.merge(T, (x, y, z), r.uniform(0, 360))
    x, z = L(*Z3((834, 66))[0]); y = YG(x, z); [M.cyl('gran', L(*Z3(p)[0]), R_, YG(*L(*Z3(p)[0])) - .1, YG(*L(*Z3(p)[0])) + .45, 14) for p, R_ in (((800, 40), 2.6), ((818, 52), 3.4), ((852, 84), 2.4))]
    w, hw = WAT['wp']; c = w.centroid.coords[0]; hw /= S; M.prism('gran', 'gran', w.buffer(1).difference(w), hw - .3, hw + .4); M.cyl('paint', c, .5, hw, hw + 2.6, 10, .35, '#4a90d0'); M.cyl('paint', c, 2.2, hw + 2.6, hw + 3.2, 12, .2, '#f2c23c'); [M.bar('jet', (c[0] + 2 * cos(t), hw + 2.6, c[1] + 2 * sin(t)), (c[0] + 2.6 * cos(t), hw, c[1] + 2.6 * sin(t)), .07) for t in np.linspace(0, 2 * pi, 10, endpoint=False)]
    word('s_play', '꿈틀꿈틀정원놀이터', (255, 255, 250), 'jua.ttf', bg=(86, 150, 76), name='꿈틀꿈틀정원놀이터'); x, z = L(*Z3((890, 104))[0]); y = YG(x, z); M.box('wood', (x, z), 7.4, .3, y + 1.1, y + 2.4, -14); [M.box('wood', (x + s * 3, z - s * .75), .25, .25, y - .2, y + 1.2) for s in (-1, 1)]; a_ = radians(-14); put_sign('s_play', (x - sin(a_) * .2, y + 1.75, z + cos(a_) * .2), 14, h=.95)
    g = BL['sea7']; y = YB('sea7'); M.prism('memb', 'memb', g, y + 3.1, y + 3.5); M.poly('memb', g, y + 3.1, False); M.prism('glass', None, g.buffer(-2.2), y - .4, y + 3.1)
    for n in ('sprout',): g = BL[n]; y = YB(n); M.prism('wood', 'slate', g, y - .4, y + 3.8); band(M, 'glass', g, y + .8, y + 2.6); cap(M, g, y + 3.8, .8, .5, '#5d5448')
    a, b = L(1310, 1480), L(1440, 1620); [(lamp(M, *L(*p)), bench(M, L(*p)[0] + 1.6, L(*p)[1] + 1.2, r.uniform(0, 180))) for p in ((1180, 1440), (1260, 1470), (1330, 1480), (1420, 1560), (1480, 1640), (1560, 1660), (1700, 1660), (1800, 1700), (1860, 1760), (1910, 1840), (1950, 1920), (1000, 1400), (960, 1560), (1040, 1640), (1200, 1690), (1330, 1700), (1840, 1200), (1830, 1330), (1870, 1440), (1700, 1250), (1400, 1180), (1200, 1130), (1000, 1160), (880, 860), (1090, 830), (1260, 840), (1480, 870), (1620, 930), (1240, 1000), (1380, 1006))]
    # 북문 쪽 관리동
    for n, h in (('n1', 6), ('n2', 7)): g = BL[n]; y = YB(n); M.prism('winb', 'conc', g, y - .5, y + h); cap(M, g, y + h, .2, .6)
    # 숲 쉼터: 포시즌가든 꽃밭, 맨발공원 정자
    for i in range(9): x, z = L(*Z1((742 + (i % 3) * 42, 452 + (i // 3) * 17))[0]); [M.ico((x + r.uniform(-7, 7), YG(x, z) + .25, z + r.uniform(-2.6, 2.6)), (.7, .45, .7), c_, r.randrange(1 << 30)) for c_ in r.choices(['#e8b93c', '#d85a78', '#b46ac0', '#e98a4a', '#f2eee0', '#7aa64a'], k=12)]
    for p in Z1((1010, 420), (925, 340)): x, z = L(*p); y = YG(x, z); [M.cyl('paint', (x + 2.2 * a_, z + 2.2 * b_), .13, y, y + 2.7, 6, col='#7a5a3c', cap=False) for a_ in (-1, 1) for b_ in (-1, 1)]; T = Mesh(); hroof(T, (0, 0), 7, 7, 2.7, 1.8, 0, 'thatch', .1, .6, 6, 3, und=None); M.merge(T, (x, y, z)); M.box('wood', (x, z), 4, 4, y, y + .45)
    return M
def hall():
    M = Mesh()
    # 어린이회관: 콘크리트 한옥풍 — 큰 둥근 기둥, 난간 발코니, 기와지붕 셋
    g = BL['hall']; y = YB('hall'); q = np.array(g.exterior.coords)[:4]; c = np.array(g.centroid.coords[0]); ln = [(np.hypot(*(q[(i + 1) % 4] - q[i])), i) for i in range(4)]; i0 = max(ln)[1]; u = (q[(i0 + 1) % 4] - q[i0]) / ln[i0][0]; dg = degrees(atan2(u[1], u[0])); v = np.array((-u[1], u[0]))
    if (np.array(L(*C((820, 330))[0])) - c) @ v < 0: u, v, dg = -u, -v, dg + 180           # +v = 남쪽 마당
    LU, WD = ln[i0][0], min(ln)[0]; T = Mesh(); CR = '#e2ddd0'
    T.box('gran', (0, 0), LU, WD, -.8, 1.1); [T.box('gran', (0, WD / 2 + .3 + k * .42), 34, .9, -1, 1.1 - (k + 1) * .18) for k in range(6)]; T.box('glass', (0, -4), LU - 12, WD - 18, 1.1, 5.2); T.box('paint', (0, -2), LU - 2, WD - 8, 5.2, 6.3, 0, CR); T.box('winr', (0, -4), LU - 12, WD - 18, 6.3, 13.4); T.box('paint', (0, -2), LU - 4, WD - 10, 13.4, 14.6, 0, CR)
    for x in np.linspace(-LU / 2 + 3, LU / 2 - 3, 10): [T.cyl('paint', (x, z_), .8, 1.1, 13.4, 12, .72, CR, cap=False) for z_ in (WD / 2 - 5.5, -WD / 2 + 4)]
    for z_ in (-WD / 2 + 8, 0, WD / 2 - 8): [T.cyl('paint', (s * (LU / 2 - 3), z_), .8, 1.1, 13.4, 12, .72, CR, cap=False) for s in (-1, 1)]
    for s_, l_ in (((0, WD / 2 - 6.2), LU - 3),): [T.box('paint', (s_[0] + k, s_[1]), .22, .22, 6.3, 7.3, 0, '#f0ece0') for k in np.arange(-l_ / 2, l_ / 2, .75)]; T.box('paint', s_, l_, .4, 7.25, 7.5, 0, '#f0ece0')
    hroof(T, (0, -2), LU + 3, WD - 4, 14.7, 6.4, 0, 'rtile', 1.4); [hroof(T, (s * (LU / 2 - 13), 1), 22, WD - 1, 17.2, 5.6, 0, 'rtile', 1.5) or T.box('paint', (s * (LU / 2 - 13), 1), 16, WD - 7, 14.6, 17.4, 0, CR) for s in (-1, 1)]
    M.merge(T, (c[0], y, c[1]), dg); word('s_hall', '어린이회관', (62, 58, 50), 'nanum-myeongjo-800.ttf', name='육영재단 어린이회관'); p = c + v * (WD / 2 - 7 + .15); put_sign('s_hall', (p[0], y + 5.8, p[1]), degrees(atan2(v[0], v[1])), h=.95); M.poly('mark', PM(Z3((560, 400), (564, 394), (610, 418), (606, 424))), lambda w: hgt(w[:, 0], w[:, 1]) / S + .05)
    # 1975씨어터
    g = BL['th75']; y = YB('th75'); q = np.array(g.exterior.coords)[:4]; ln = [(np.hypot(*(q[(i + 1) % 4] - q[i])), i) for i in range(4)]; i0 = max(ln)[1]; u = (q[(i0 + 1) % 4] - q[i0]) / ln[i0][0]; v = np.array((-u[1], u[0])); dg = degrees(atan2(u[1], u[0])); c = np.array(g.centroid.coords[0])
    if (np.array(L(*C((500, 330))[0])) - c) @ v < 0: u, v, dg = -u, -v, dg + 180
    LU, WD = ln[i0][0], min(ln)[0]; T = Mesh(); T.box('gran', (0, 0), LU, WD, -.8, .9); T.box('winw', (0, 0), LU - 9, WD - 9, .9, 11.4); T.box('paint', (0, 0), LU - 6, WD - 6, 11.4, 12.8, 0, CR); [T.cyl('paint', (x, s * (WD / 2 - 2.6)), .7, .9, 12, 12, .64, CR, cap=False) for x in np.linspace(-LU / 2 + 3, LU / 2 - 3, 8) for s in (-1, 1)]; hroof(T, (0, 0), LU + 3, WD + 3, 12.9, 8, 0, 'rtile', 1.8); M.merge(T, (c[0], y, c[1]), dg); word('s_th', '티켓링크 1975씨어터', (250, 250, 250), 'do-hyeon.ttf', bg=(188, 40, 48), name='1975씨어터'); p = c + v * (WD / 2 - 2.9 + .2); put_sign('s_th', (p[0], y + 12.1, p[1]), degrees(atan2(v[0], v[1])), h=1.2)
    # 본다빈치뮤지엄: 주황 천막 지붕
    g = BL['dav']; y = YB('dav'); q = [np.array(p) for p in list(g.exterior.coords)[:4]]; ln = [np.hypot(*(q[(i + 1) % 4] - q[i])) for i in range(4)]; i0 = int(np.argmax(ln)); a, b, c_, d_ = [q[(i0 + k) % 4] for k in range(4)]; M.prism('paint', None, g, y - .5, y + 6, '#efece4'); N = 5
    for i in range(N):
        for k in range(8):
            s0, s1 = k / 8, (k + 1) / 8; f = lambda w, e: (a + (b - a) * (i + w) / N) * (1 - e) + (d_ + (c_ - d_) * (i + w) / N) * e; h = lambda w: y + 6 + 3.4 * sin(pi * w); V = lambda w, e: (f(w, e)[0], h(w), f(w, e)[1]); M.quad('dav', V(s0, 1), V(s1, 1), V(s1, 0), V(s0, 0), [(s0 * 2, 0), (s1 * 2, 0), (s1 * 2, 2), (s0 * 2, 2)])
            for e in (0, 1): M.quad('paint2', (f(s0, e)[0], y + 5.9, f(s0, e)[1]), (f(s1, e)[0], y + 5.9, f(s1, e)[1]), V(s1, e), V(s0, e), np.zeros((4, 2)), '#e8722e')
    word('s_dav', '본다빈치뮤지엄', (255, 255, 255), 'do-hyeon.ttf', bg=(54, 48, 60), name='본다빈치뮤지엄'); label_('s_dav', g, L(*A((380, 800))[0]), y + 4.3, h=1.5)
    # 수영장·낮은 건물들
    w, hw = WAT['swim']; hw /= S; M.prism('gran', 'gran', w.buffer(1.1).difference(w), hw - .6, hw + .5); [parasol(M, *L(*p), c_, r=2) for p, c_ in zip(C((1150, 410), (1180, 404), (1215, 400), (1255, 408), (1290, 424), (1330, 434), (1368, 450), (1130, 440), (1135, 540), (1190, 552), (1250, 562)), ['#f4f2ea', '#4a90d0', '#f2c23c'] * 4)]; x, z = L(*C((1352, 486))[0]); M.box('wood', (x, z), 9, 9, hw, hw + 1.2, 6)
    for a, b in ((C((1130, 585))[0], C((1230, 590))[0]), (C((1240, 592))[0], C((1380, 596))[0])): a, b = np.array(L(*a)), np.array(L(*b)); m = (a + b) / 2; yy = YG(*m); M.box('paint', m, np.hypot(*(b - a)), 6, yy - .4, yy + 3.4, 2, '#f2f0ea'); M.box('paint', m, np.hypot(*(b - a)) + 1, 7, yy + 3.4, yy + 3.8, 2, '#3f9c8c')
    T = Mesh(); cs = ('#e9574a', '#f2c23c', '#4a90d0'); x, z = L(*C((1310, 440))[0]); yy = YG(x, z); [T.tube('paint', [(3 * cos(t + k), 6.5 - t * .95, 3 * sin(t + k)) for t in np.linspace(0, 6.3, 20)], .55, cs[k], 7) for k in (0, 2)]; T.cyl('paint', (0, 0), .5, -.3, 7.6, 10, col='#dfe3e6'); M.merge(T, (x, yy, z))
    g = BL['klc']; y = YB('klc'); M.prism('winr', 'conc', g, y - .5, y + 10.5); cap(M, g, y + 10.5, .1, .8)
    for n in ('geun', 'geun2'): g = BL[n]; y = YB(n); q = np.array(g.exterior.coords)[:4]; u = q[1] - q[0]; l1 = np.hypot(*u); l2 = np.hypot(*(q[2] - q[1])); dg = degrees(atan2(u[1], u[0])); T = Mesh(); sw = l2 > l1; a_, b_ = max(l1, l2), min(l1, l2); T.box('gran', (0, 0), a_, b_, -.5, .5); T.box('paint', (0, 0), a_ - 3, b_ - 3, .5, 3.6, 0, '#f0eadb'); [T.cyl('paint', (x_, s * (b_ / 2 - 1.2)), .2, .5, 3.7, 7, col='#7c4a30', cap=False) for x_ in np.linspace(-a_ / 2 + 1.4, a_ / 2 - 1.4, 7) for s in (-1, 1)]; hroof(T, (0, 0), a_ + 2.5, b_ + 2.5, 3.8, 3.6, 0, 'rtile', .8); M.merge(T, (*g.centroid.coords[0][:1], y, g.centroid.coords[0][1]), dg + (90 if sw else 0))
    for p, w_, d_, h_, c_ in ((Z3((442, 262))[0], 20, 15, 5, '#3f78b8'), (Z3((20, 200))[0], 14, 50, 4, '#9fd0c0')): x, z = L(*p); y = YG(x, z); M.box('paint', (x, z), w_, d_, y - .5, y + h_, 30, '#e4e2da'); M.box('paint', (x, z), w_ + 1, d_ + 1, y + h_, y + h_ + .5, 30, c_)
    # 회관 진입로 문
    x, z = L(*C((925, 498))[0]); y = YG(x, z); [M.box('gran', (x + s * 7.5, z + s * 1), 1.6, 1.6, y - .4, y + 3.2) for s in (-1, 1)]; word('s_hallg', '육영재단 어린이회관', (250, 248, 240), 'noto-sans-kr-900.ttf', bg=(84, 92, 86), name='어린이회관 입구'); M.box('gran', (x + 12.5, z + 1.8), 8, .8, y - .4, y + 2, 6); put_sign('s_hallg', (x + 12.45, y + 1.2, z + 2.27), -6, h=.8)
    return M
def school():
    M = Mesh(); CU = '#6fa48c'
    for n, h, mw, rf in (('uni1', 25, 'winw', 'copper'), ('uni2', 17, 'winw', 'copper'), ('uni3', 14, 'winw', 'copper'), ('uni4', 12, 'winw', 'copper'), ('uni5', 9, 'winw', 'copper'), ('sch4', 13, 'winr', 'copper'), ('sch5', 10, 'winr', 'copper'), ('sch1', 15.5, 'winr', 'copper'), ('sch2', 17, 'winr', 'copper'), ('sch3', 15, 'winr', 'conc'), ('inuri', 11, 'winb', 'conc')): g = BL[n]; y = YB(n); M.prism(mw, rf, g, y - .6, y + h); cap(M, g, y + h, .35, 1., '#d8d2c2')
    g = BL['uni1']; y = YB('uni1'); M.prism('winw', 'copper', g.buffer(-7, join_style=2), y + 25, y + 31); cap(M, g.buffer(-7, join_style=2), y + 31, .3, .9, '#d8d2c2')
    g = BL['uni2']; y = YB('uni2'); a, b, yw, o = toward(g, L(*G((60, 90))[0])); u = (b - a) / np.hypot(*(b - a)); L_ = np.hypot(*(b - a)); dg = degrees(atan2(u[1], u[0])); m = (a + b) / 2; M.box('gran', m + o * 4, 34, 8, y - .8, y + .8, dg); M.box('paint', m + o * 4, 34, 8, y + 12, y + 14.4, dg, '#e6e0d0'); [M.cyl('paint', m + u * k + o * 7, .75, y + .8, y + 12, 12, .68, '#e8e2d2', cap=False) for k in np.linspace(-15, 15, 7)]; [M.box('gran', m + o * (8.4 + k * .8), 30, 1, y - 2.5, y + .8 - (k + 1) * .28, dg) for k in range(7)]; word('s_uni', '유니버설아트센터', (92, 74, 48), 'nanum-myeongjo-800.ttf', name='유니버설아트센터'); p = m + o * 8.1; put_sign('s_uni', (p[0], y + 13.2, p[1]), yw, h=1.4)
    for k, n, t, p, c in (('s_sch1', 'sch1', '경복초등학교', G((-30, 300))[0], (38, 84, 140)), ('s_sch2', 'sch2', '선화예술중학교', G((110, 420))[0], (120, 40, 60)), ('s_sch3', 'sch3', '선화예술고등학교', G((40, 440))[0], (120, 40, 60)), ('s_inu', 'inuri', '아이누리관', G((20, 560))[0], (60, 110, 70))): word(k, t, c, 'noto-sans-kr-900.ttf', name=t); g = BL[n]; label_(k, g, L(*p), YB(n) + 13.3 if n != 'inuri' else YB(n) + 9.6, h=1.3, off=.42)
    sq = [L(*p) for p in ((2285, 970), (2374, 941), (2421, 1068), (2333, 1102))]; fence(M, sq, YG, 3., 'net', True, '#4b5a52', 6); [(M.cyl('paint', L(*p), .2, YG(*L(*p)) - .3, YG(*L(*p)) + 14, 7, .12, '#aab0b4', cap=False), M.box('paint', L(*p), 2.4, .3, YG(*L(*p)) + 13.4, YG(*L(*p)) + 14.6, 0, '#e6e9ea')) for p in ((2285, 970), (2421, 1068))]
    # 아차산역 4번 출구 쪽 버스정류장 그늘막과 화단은 게임 쪽 모델을 쓴다
    return M
PARTS = {'남쪽시설': park, '어린이회관': hall, '학교': school}
if __name__ == '__main__':
    import sys
    for n, f in PARTS.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        f().write(f'{sys.argv[1]}/b_{n}.glb')
    G_.write(f'{sys.argv[1]}/signs_s.glb'); json.dump(SIGNAME, open(f'{sys.argv[1]}/signs_s.json', 'w', encoding='utf8'), ensure_ascii=False)

# 서쪽: 정문·고객안내센터·음악분수·열린무대·환경연못, 상상나라·안전체험관·아리수나라·키즈오토파크, 꿈마루, 숲속의무대, 식물원
from kit import *
def gate():
    M = Mesh(); R_ = '#a5372a'; y = YB('gate'); T = Mesh()                           # 정문: 청록 기와, 붉은 기둥과 난간 (거리 쪽 = +z)
    T.box('gran', (0, 0), 31, 12.5, -.5, .12)
    for s in (-1, 1):
        T.box('paint', (s * 11.2, 0), 7.4, 9.4, .1, 4.4, 0, '#efe6d2'); T.box('danb', (s * 11.2, 0), 7.5, 9.5, 3.7, 4.45)
        for z_ in (4.78, -4.78): [T.box('paint', (s * 11.2 + k * 2.3, z_), 1.9, .12, .9, 3.3, 0, c) for k, c in ((-1, '#c8503c'), (0, '#3f6f88'), (1, '#c8503c'))]
    for x in np.linspace(-14.6, 14.6, 7):
        for z_ in (-5.2, 0, 5.2):
            if abs(x) < 7.4 and z_ == 0 and abs(x) > 1: continue
            T.cyl('paint', (x, z_), .36, 0, 7.3, 9, .33, R_); T.cyl('gran', (x, z_), .5, 0, .4, 8)
    T.box('danb', (0, 0), 30.6, 11.4, 4.4, 5.15); T.box('wood', (0, 0), 32.2, 13, 5.15, 5.35)
    rail(T, [(-16, -6.4), (16, -6.4), (16, 6.4), (-16, 6.4)], 5.35, 1.05, '#b23c2b', 1.8, 2, .07, True)
    T.box('glass', (0, 0), 28.6, 9.4, 5.3, 6.7); T.box('danb', (0, 0), 29.4, 10.4, 6.6, 7.4); hroof(T, (0, 0), 36, 17, 7.5, 5.2, 0, 'btile', 1.5)
    T.box('paint', (0, 5.5), 5.4, .25, 5.6, 7.1, 0, '#20231f'); M.merge(T, (*L(522, 1228)[:1], y, L(522, 1228)[1]), 112)
    c = np.array(L(522, 1228)); a = radians(112); v = np.array((-sin(a), cos(a))); yaw = degrees(atan2(v[0], v[1])); word('s_gate', '어린이대공원', (236, 206, 120), 'nanum-myeongjo-800.ttf', name='정문 현판'); p = c + v * 5.66; put_sign('s_gate', (p[0], y + 6.35, p[1]), yaw, h=.8)
    # 고객안내센터
    g = BL['info']; yi = YB('info'); M.prism('glass', 'conc', g.buffer(-1), yi - .4, yi + 3.4); M.prism('paint', 'conc', g, yi + 3.4, yi + 4.3, '#e6e2d8'); M.poly('paint', g, yi + 3.4, False, '#cfcabd'); M.poly('solar', g.buffer(-1.6), yi + 4.45)
    word('s_info', '고객안내센터', (60, 76, 92), name='고객안내센터'); x, z = L(566, 1288); put_sign('s_info', (x, yi + 3.85, z - .25), 180 + 1.5, h=.62)
    # 매점과 노란 파라솔
    c = L(*Z1((330, 812))[0]); ym = YB('mart'); M.box('paint', c, 10, 6, ym - .3, ym + 3, 0, '#f1efe8'); M.box('glass', (c[0], c[1] - 3.05), 8.6, .1, ym + .4, ym + 2.5); M.box('paint', c, 10.4, 6.4, ym + 3, ym + 3.4, 0, '#3c6b4e'); [parasol(M, *L(*p), '#f0b92e') for p in Z1((322, 826), (330, 828), (338, 826), (322, 800), (342, 804), (334, 798))]
    # 어린이대공원역 1번 출구 앞 붉은 벽돌 이름벽
    a, b = L(392, 1296), L(428, 1314); ga = LineString([a, b]).buffer(.35, cap_style=2); ya = YG(*a); M.prism('rbrick', 'gran', ga, ya - .5, ya + 2.9); word('s_wall', '서울어린이대공원', (244, 240, 230), 'noto-sans-kr-900.ttf', name='1번 출구 앞 벽돌벽 이름'); yw, o = outward(ga.buffer(-.1), a, b); yw, o = (yw, o) if o[1] < 0 else (yw + 180, -o); m = (np.array(a) + np.array(b)) / 2 + o * .42; put_sign('s_wall', (m[0], ya + 1.7, m[1]), yw, w=13)
    # 음악분수
    c = L(*FTN); y = WAT['ftn'][1] / S
    for r0, r1, h in ((12.6, 11.7, .5), (25.4, 24.9, .18)): g = Point(c).buffer(r0, 16).difference(Point(c).buffer(r1, 16)); M.prism('gran', 'gran', g, y - .4, y + h)
    for n_, r, h in ((6, 2.6, 7.5), (10, 5.4, 5.2), (16, 9.2, 3.2)): [M.cyl('jet', (c[0] + r * cos(t), c[1] + r * sin(t)), .1, y, y + h, 5, .42, cap=False) for t in np.linspace(0, 2 * pi, n_, endpoint=False)]
    [bench(M, c[0] + 21 * cos(t), c[1] + 21 * sin(t), degrees(t) + 90) for t in np.linspace(.2, 2 * pi + .2, 10, endpoint=False)]
    # 흰 그늘막과 긴 매대
    for p, w, d, dg in ((Z1((402, 740))[0], 13, 3.4, -18), (Z1((422, 771))[0], 21, 3.2, -9), (Z1((498, 805))[0], 27, 3.2, -3), (Z1((450, 727))[0], 9, 3, 15), (Z1((490, 750))[0], 3, 9, -15)):
        x, z = L(*p); y = YG(x, z); M.box('memb', (x, z), w, d, y + 2.7, y + 2.85, dg); a = radians(dg); [M.cyl('paint', (x + cos(a) * w * s * .45 - sin(a) * d * q * .4, z + sin(a) * w * s * .45 + cos(a) * d * q * .4), .05, y, y + 2.7, 5, col='#8a8f92', cap=False) for s in (-1, 0, 1) for q in (-1, 1)]
    # 열린무대
    x, z = L(*Z1((434, 822))[0]); y = YB('open'); T = Mesh(); T.box('wood', (0, 1), 19, 12, -.3, .8); N = 12; A_ = [pi * i / N for i in range(N + 1)]; f = lambda t, d: (-10.4 * cos(t) * (1 - .22 * d), .2 + 7.6 * sin(t) ** .8 * (1 - .42 * d), -7.5 + 14 * d)
    for i in range(N):
        for j in range(5): T.quad('memb', f(A_[i], j / 5), f(A_[i + 1], j / 5), f(A_[i + 1], (j + 1) / 5), f(A_[i], (j + 1) / 5))
    T.tube('paint', [f(t, 0) for t in A_], .16, '#c8cccf'); T.tri('memb', [p for i in range(N) for p in (f(A_[i], 1), f(A_[i + 1], 1), (0, .2, 6.5))]); M.merge(T, (x, y, z), 8); word('s_open', '열린무대', (52, 92, 132), 'jua.ttf', name='열린무대'); put_sign('s_open', (x - 1.1, y + 7.9, z - 7.9), 172, h=.9)
    # 환경연못: 나무다리와 육각 정자, 작은 공룡 조형
    hw = WAT['env'][1] / S
    for br in (BRG, BRG2): l = LM(br); M.prism('wood', 'wood', l.buffer(1.2, cap_style=2).intersection(WAT['env'][0].buffer(3)), hw + .25, hw + .55); [rail(M, [tuple(q) for q in l.parallel_offset(1.1, s).coords], hw + .55, .95, '#7a5a3c', 2.4) for s in ('left', 'right')]
    x, z = L(690, 1124); y = YB('heema'); [M.cyl('paint', (x + 3.6 * cos(t), z + 3.6 * sin(t)), .2, y, y + 3.4, 7, col='#8a5a3a') for t in np.linspace(0, 2 * pi, 6, endpoint=False)]; M.cyl('wood', (x, z), 5, y - .4, y + .35, 6, sm=False); proof(M, (x, z), 6, y + 3.4, 2.6, 6, 0, 'rtile', .6, 'dan', 4, 3)
    for p, k in (((905, 1075), 1), (Z1((581, 383))[0], 0), (A((1094, 420))[0], 2), (A((982, 366))[0], 3)): statue(M, *L(*p), 20 * k, 1.9, 2.6 if k != 3 else 2.1)
    rows = [((430, 1235), (500, 1200)), ((600, 1225), (760, 1260)), ((620, 1310), (900, 1330)), ((770, 1100), (900, 1130)), ((900, 1120), (960, 1240))]
    for a, b in rows:
        a, b = np.array(L(*a)), np.array(L(*b)); n = max(2, int(np.hypot(*(b - a)) / 18)); [lamp(M, *(a + (b - a) * i / n)) for i in range(n + 1)]
    return M
def sangsang():
    M = Mesh(); g = BL['sang']; y = YB('sang'); M.prism('glassg', None, g.buffer(-2.2, join_style=2), y - .5, y + 4.6); M.prism('panels', 'panel', g, y + 4.6, y + 17); M.poly('panel', g, y + 4.6, False); cap(M, g, y + 17, .1, .9, '#737d86')
    gl = PM(Z1((392, 400), (446, 420), (420, 512), (362, 502))); M.prism('glass', 'panel', gl.buffer(.5).intersection(g.buffer(1.2)), y + 4, y + 13.2); M.poly('lawn', PM(Z1((440, 400), (466, 408), (436, 490), (412, 484))), y + 17.45); M.poly('solar', PM(Z1((366, 440), (392, 446), (380, 486), (352, 480))), y + 17.5)
    t = L(*Z1((372, 470))[0]); M.box('louver', t, 9, 9, y + .2, y + 19.5, 12); a, b = np.array(L(*Z1((306, 512))[0])), np.array(L(*Z1((436, 536))[0])); u = (b - a) / np.hypot(*(b - a)); dg = degrees(atan2(u[1], u[0])); m = (a + b) / 2; v = np.array((-u[1], u[0])); W_ = np.hypot(*(b - a)); M.box('paint', m - v * 1, W_ + 4, 9, y + 4.3, y + 4.75, dg, '#dedbd2'); [M.cyl('paint', m + u * W_ * k + v * 2.2, .22, y - .2, y + 4.3, 8, col='#d6d3ca') for k in np.linspace(-.48, .48, 9)]
    yw = degrees(atan2(v[0], v[1])); word('s_sang', '서울상상나라', (250, 250, 248), 'jua.ttf', name='서울상상나라'); p = m - v * 4.3 + u * 2; M.box('glass', p - v * 1.2 + u * 3, 34, 2.4, y + 4.75, y + 13, dg); M.box('louver', p - v * .9 - u * 18.5, 7, 4, y + 4.75, y + 20, dg); M.box('paint', p + v * .1 + u * 12, 13, .3, y + 8.6, y + 12.4, dg, '#d8b88a'); p = p + v * .25; put_sign('s_sang', (p[0], y + 6.6, p[1]), yw, h=1.9); word('s_sang2', '자연놀이', (120, 82, 56), 'yeon-sung.ttf', name='상상나라 벽 안내막'); p = p + u * 12 + v * .1; put_sign('s_sang2', (p[0], y + 10.5, p[1]), yw, h=1.6)
    ed = [np.array(L(*q)) for q in Z1((318, 500), (352, 440))]; o = outward(g, *ed)[1]; r = __import__('random').Random(3)
    for _ in range(16): k, h = r.random(), r.uniform(6, 16); q = ed[0] + (ed[1] - ed[0]) * k + o * .06; c = r.choice(['#e87aa6', '#f0c23c', '#7cc05a', '#58a8d8', '#f09048']); s = r.uniform(.5, 1.1); uu = (ed[1] - ed[0]) / np.hypot(*(ed[1] - ed[0])); [M.tri('paint2', [(q[0], y + h, q[1]), tuple((q[0] + uu[0] * s * cos(a0), y + h + s * sin(a0), q[1] + uu[1] * s * cos(a0))), tuple((q[0] + uu[0] * s * cos(a0 + .8), y + h + s * sin(a0 + .8), q[1] + uu[1] * s * cos(a0 + .8)))], np.zeros((3, 2)), c) for a0 in np.linspace(0, 2 * pi, 5, endpoint=False)]
    # 광나루안전체험관
    g = BL['safe']; y = YB('safe'); M.prism('panel', 'conc', g, y - .5, y + 14); [band(M, 'glass', g, y + h, y + h + 1.7, .06) for h in (2, 6.4, 10.4)]; cap(M, g, y + 14, .2, .9, '#6d747a'); c = L(*Z1((317, 342))[0]); M.cyl('glassg', c, 8.6, y + 14, y + 16.2, 20, 8.6); M.dome('glassg', c, 8.6, y + 16.2, 2.2, 20, 3)
    a, b = np.array(L(*Z1((330, 232))[0])), np.array(L(*Z1((280, 360))[0])); yw, o = outward(g, a, b); p = a + (b - a) * .42 + o * .3; dg = degrees(atan2(*(b - a)[::-1])); M.box('paint', p, 26, .25, y + 7.9, y + 10.3, dg, '#cfd6da'); word('s_safe', '광나루안전체험관', (30, 92, 156), name='광나루안전체험관'); put_sign('s_safe', (*(p + o * .2)[:1], y + 9.1, (p + o * .2)[1]), yw, h=1.5)
    g = BL['fire']; y = YB('fire'); M.prism('rbrick', 'conc', g, y - .4, y + 9); band(M, 'glass', g, y + 5.4, y + 7.4); a, b = np.array(L(*Z1((318, 206))[0])), np.array(L(*Z1((326, 228))[0])); yw, o = outward(g, a, b); p = (a + b) / 2 + o * .2; word('s_fire', '119 능동', (255, 255, 255), bg=(200, 40, 34), name='능동119안전센터'); put_sign('s_fire', (p[0], y + 8.2, p[1]), yw, w=8); [M.box('paint', p + (b - a) / np.hypot(*(b - a)) * k + o * .02, 3.4, .1, y, y + 3.8, degrees(atan2(*(b - a)[::-1])), '#d8d4ca') for k in (-3, 3)]
    # 아리수나라: 잎 모양 낮은 집
    g = big(BL['ari'].buffer(3).buffer(-3)); y = YB('ari'); M.prism('glassg', None, g.buffer(-1), y - .4, y + 3.3); M.prism('paint', None, g, y + 3.3, y + 4, '#f2f2ee'); M.poly('paint', g, y + 3.3, False, '#dcdcd6'); M.poly('lawn', g.buffer(-.6), y + 4.02); M.poly('paint', g.difference(g.buffer(-.6)), y + 4, True, '#f2f2ee'); [(M.cyl('paint', L(*p), r, y + 4, y + 4.5, 12, col='#f2f2ee'), M.dome('glassg', L(*p), r * .85, y + 4.5, r * .5, 12, 3)) for p, r in zip(Z1((397, 270), (413, 291), (426, 322)), (2.4, 4.4, 3))]; word('s_ari', '아리수나라', (40, 120, 190), 'jua.ttf', name='아리수나라'); a, b = [np.array(L(*p)) for p in Z1((392, 300), (430, 338))]; yw, o = outward(g, a, b); p = (a + b) / 2 + o * 1.2; put_sign('s_ari', (p[0], y + 4.6, p[1]), yw, h=1.3)
    # 키즈오토파크: 작은 도로와 신호등
    for n, h, c in (('kids1', 4.6, '#f4f3ee'), ('kids2', 5.2, '#f4f3ee')): g = BL[n]; y = YB(n); M.prism('paint', 'conc', g, y - .4, y + h, c); band(M, 'glass', g, y + 1, y + 2.9); cap(M, g, y + h, .25, .6, '#c8402f' if n == 'kids2' else '#3f79a8')
    word('s_kids', '키즈오토파크', (224, 74, 48), 'jua.ttf', name='키즈오토파크'); x, z = L(*Z1((563, 226))[0]); put_sign('s_kids', (x - 9.9, YB('kids2') + 4.1, z + 1.3), -98, h=1.3)
    lp = Polygon([L(*p) for p in Z1((452, 214), (500, 236), (526, 252), (500, 262), (462, 250), (440, 232))]).buffer(3); rd = lp.exterior.buffer(1.6); M.poly('asph', rd, lambda v: hgt(v[:, 0], v[:, 1]) / S + .06); M.poly('mark', lp.exterior.buffer(.08), lambda v: hgt(v[:, 0], v[:, 1]) / S + .09)
    for p, c in zip(Z1((456, 222), (492, 244), (520, 262), (470, 262)), ('#d84a3a', '#e8b830', '#3f8fc8', '#58a860')): x, z = L(*p); y = YG(x, z); M.cyl('paint', (x + 2.2, z), .05, y, y + 2.2, 5, col='#50565a', cap=False); M.box('paint', (x + 2.2, z), .3, .25, y + 1.6, y + 2.4, 0, '#2c3032'); M.box('paint', (x, z), 2, 1.1, y + .25, y + .7, 30, c); M.box('glass', (x, z), 1, .95, y + .7, y + 1.15, 30)
    return M
def kkum():
    M = Mesh(); T = Mesh(); y = YB('kkum'); LU, WD = 82, 21; cc = BL['kkum'].centroid.coords[0]; O_ = '#7a3a26'; BLU = '#2d55b0'       # 꿈마루: 노출콘크리트 판 두 장과 쌍기둥, 정면 = +z
    T.box('conc', (0, 0), LU - 3, WD - 2, -.6, .1); T.box('glass', (-6, -2), 50, 11, 0, 4.3); T.box('rawc', (0, -6.5), LU - 10, 5, 0, 4.3)
    [T.cyl('rubble', (x, 6.4), r, -.4, 4.2, 14) for x, r in ((-22, 4.6), (8, 4.2), (24, 5.4))]; T.cyl('paint', (24, 6.4), 5.55, 3.1, 4.3, 14, col=O_); T.box('paint', (-34, 3), 5, 12, 0, 8.2, 0, O_); T.box('paint', (36, -4), 6, 8, 0, 9, 0, O_)
    for y0, y1, e in ((4.3, 6.1, 1.6), (9.1, 11.2, 0)): T.box('rawc', (0, 0), LU + e * 2, WD + e * 2, y0 + .25, y1 - .2); [T.box('rawc', (x, 0), .5, WD + e * 2 - .6, y0 - .55, y0 + .3) for x in np.linspace(-LU / 2 + 2, LU / 2 - 2, 22)]
    T.box('glass', (6, -1.5), 58, 12, 6, 9); T.box('rbrick', (22, 1), 14, 9, 6, 9); [T.box('paint', (0, s * (WD / 2 + .6)), LU - 2, .5, 7, 7.55, 0, BLU) for s in (1, -1)]
    for x in (-27, -1, 27):
        for k in (-1.3, 1.3): [T.box('rawc', (x + k, s * (WD / 2 + 1.9)), 1.7, 1.5, -.5, 12.6) for s in (1, -1)]
    [T.box('paint', (x, WD / 2 + 2.72), 1.7, .2, 2, 11, 0, '#4a7a34') for x in (-28.3, -25.7)]
    for i in range(3): T.box('solar', (-33 + i * 1.5 + 13 * 0, -5.5 + i * 5.2), 0.01, .01, 11, 11.02)
    for i in range(3): T.poly('solar', box(-38, -8.6 + i * 6, 2, -4.2 + i * 6), lambda v, i=i: 11.25 + (v[:, 1] + 8.6 - i * 6) * .22)
    T.poly('lawn', box(8, -8, 38, 8).difference(box(14, -4, 32, 4)), 11.12); T.box('paint', (5, -3), 3, 3, 11, 14.4, 0, '#f0efea'); M.merge(T, (cc[0], y, cc[1]), 40.6)
    a = radians(40.6); u, v = np.array((cos(a), sin(a))), np.array((-sin(a), cos(a))); yw = degrees(atan2(v[0], v[1])); word('s_kkum', '꿈마루', (246, 246, 242), 'gothic-a1-900.ttf', name='꿈마루'); p = np.array(cc) + v * (WD / 2 + .1) + u * 13; put_sign('s_kkum', (p[0], y + 10.3, p[1]), yw, h=1.15); word('s_cafe', 'CAFE', (244, 240, 232), 'montserrat-800.ttf', name='꿈마루 카페'); p = np.array(cc) + v * 12.1 + u * 24; put_sign('s_cafe', (p[0], y + 3.7, p[1]), yw, h=.8)
    x, z = L(*A((935, 395))[0]); yy = YG(x, z); M.box('gran', (x, z), 6, 6, yy - .2, yy + .25, 20); [M.box('paint', (x + k * 1.1, z), .55, .8, yy + .2, yy + h, 20, '#f4f4f0') for k, h in ((-1, 3.4), (1, 5.4))]; M.box('paint', (x, z), 2.7, .8, yy + .2, yy + .9, 20, '#f4f4f0')
    return M
def stage():
    M = Mesh(); hs = HF / S; c = FC; P_ = lambda r, t: (c[0] + r * cos(radians(t)), c[1] + r * sin(radians(t))); SEC = [(-88, -68), (-66, -47), (-45, -26), (-24, -4)]; yr = lambda r: (HF + RISE * np.clip((r - RS0) / (RS1 - RS0), 0, 1)) / S
    for i in range(18):                                 # 객석: 나무 긴 의자
        r = 17.2 + i * 2.25; y = yr(r)
        for a, b in SEC:
            n = max(2, int((b - a) * radians(1) * r / 4)); t = np.linspace(a, b, n + 1)
            for t0, t1 in zip(t, t[1:]):
                q = [P_(r, t0), P_(r, t1), P_(r + .75, t1), P_(r + .75, t0)]; V = lambda k, h: (q[k][0], h, q[k][1]); M.quad('seat', V(0, y + .48), V(1, y + .48), V(2, y + .48), V(3, y + .48)); M.quad('conc', V(1, y - .1), V(0, y - .1), V(0, y + .36), V(1, y + .36))
                M.quad('seat', V(1, y + .34), V(0, y + .34), V(0, y + .48), V(1, y + .48))
    t = np.linspace(-90, 0, 19); yt = yr(66)
    for t0, t1 in zip(t, t[1:]):                        # 객석 뒤 태양광 지붕
        q = [P_(59.5, t0), P_(59.5, t1), P_(68, t1), P_(68, t0)]; h = [3.4, 3.4, 5.4, 5.4]; V = lambda k, d=0: (q[k][0], yt + h[k] + d, q[k][1]); M.quad('solar', V(3), V(2), V(1), V(0), [(0, 0), (3, 0), (3, 4), (0, 4)]); M.quad('paint2', *[V(k, -.18) for k in range(4)], np.zeros((4, 2)), '#9aa2a8'); [M.cyl('paint', P_(r, t0), .13, yt - .8, yt + e, 6, col='#8b9398', cap=False) for r, e in ((60.5, 3.5), (67, 5.1))]
    g = BL['stage']; q = [np.array(L(*p)) for p in Z1((838, 797), (880, 836), (868, 886), (829, 902), (775, 856), (786, 812))]; h = [13.5, 13, 9, 9.5, 9, 12.5]; ctr = np.mean(q, 0); bd = []; NS = 8      # 막 지붕: 여섯 뿔
    for i in range(6):
        a, b, ha, hb = q[i], q[(i + 1) % 6], h[i], h[(i + 1) % 6]
        for k in range(NS): w = k / NS; e = 4 * w * (1 - w); p = a + (b - a) * w; p = p + (ctr - p) * .13 * e; bd.append((p[0], hs + ha + (hb - ha) * w - 1.7 * e, p[1]))
    top = np.array((ctr[0], hs + 17.5, ctr[1])); rg = lambda p, s: tuple(np.array(p) * (1 - s) + top * s - np.array((0, (top[1] - p[1]) * (s - s ** 1.9), 0))); n = len(bd)
    for i in range(n):
        for j in range(5):
            s0, s1 = j / 5, (j + 1) / 5; a, b = bd[i], bd[(i + 1) % n]; A_, B_, C__, D_ = rg(a, s0), rg(b, s0), rg(b, s1), rg(a, s1); M.quad('memb', A_, B_, C__, D_) if j < 4 else M.tri('memb', [A_, B_, tuple(top)])
    M.tube('paint', bd, .16, '#d6dade', 6, True); low = [(p[0], p[1] - 1.5, p[2]) for p in bd]; M.tube('paint', low, .1, '#c9ced2', 5, True)
    for i in range(0, n, 2): M.bar('paint', bd[i], low[(i + 1) % n], .06, '#c9ced2', 4); M.bar('paint', low[(i + 1) % n], bd[(i + 2) % n], .06, '#c9ced2', 4)
    for i in range(6): p = q[i] + (ctr - q[i]) * .05; M.cyl('paint', p, .3, hs - .4, hs + h[i], 9, .24, '#c9ced2', cap=False)
    sd = PM(Z1((822, 818), (862, 850), (846, 884), (800, 850))); M.prism('conc', 'wood', sd, hs - .5, hs + 1.15); bk = PM(Z1((800, 850), (846, 884), (836, 898), (784, 860))); M.prism('conc', 'conc', bk, hs - .4, hs + 7.6); M.prism('paint', None, PM(Z1((806, 847), (848, 878), (846, 882), (803, 851))), hs + 1.1, hs + 7.4, '#26282b')
    word('s_stage', '숲속의무대', (60, 92, 60), 'jua.ttf', name='숲속의무대'); a, b = [np.array(L(*p)) for p in Z1((806, 847), (848, 878))]; yw, o = outward(sd.union(bk).buffer(-.5), b, a); o = np.array((cos(radians(-45)), sin(radians(-45)))); yw = degrees(atan2(o[0], o[1])); p = (a + b) / 2 + o * .5; put_sign('s_stage', (p[0], hs + 6.6, p[1]), yw, h=1.3)
    return M
def botanic():
    M = Mesh(); y = YB('bot')
    def gh(a, b, c_, d_, n, he, hr, truss=True):        # 네 귀(px) 온실: a→b 가 박공 쪽, n칸
        a, b, c_, d_ = [np.array(p[:2]) for p in (a, b, c_, d_)]
        for i in range(n):
            f = lambda s, e: (a + (b - a) * (i + s) / n) * (1 - e) + (d_ + (c_ - d_) * (i + s) / n) * e; V = lambda s, e, h: (*f(s, e)[:1], y + h, f(s, e)[1])
            for s0, s1, h0, h1 in ((0, .5, he, hr), (.5, 1, hr, he)): M.quad('ghouse', V(s0, 1, h0), V(s1, 1, h1), V(s1, 0, h1), V(s0, 0, h0), [(0, 0), (1.3, 0), (1.3, 6), (0, 6)])
            for e in (0, 1): M.tri('ghouse', [V(0, e, he), V(1, e, he), V(.5, e, hr)], [(0, 0), (2, 0), (1, 1)]); M.quad('ghouse', V(0, e, -.3), V(1, e, -.3), V(1, e, he), V(0, e, he), [(0, 1), (2, 1), (2, 0), (0, 0)])
            for s in ((0,) if i else (0,)) + ((1,) if i == n - 1 else ()): M.quad('ghouse', V(s, 0, -.3), V(s, 1, -.3), V(s, 1, he), V(s, 0, he), [(0, 1), (6, 1), (6, 0), (0, 0)])
            if truss:
                for e in np.linspace(0, 1, 7): [M.bar('paint', V(s, e, he), V(.64 if s == 0 else .36, e, he + (hr - he) * 1.28), .09, '#7d858a', 4) for s in (0, 1)]; M.bar('paint', V(.25, e, (he + hr) / 2 + .6), V(.75, e, (he + hr) / 2 + .6), .06, '#7d858a', 4)
                M.bar('paint', V(.5, 0, hr + .15), V(.5, 1, hr + .15), .1, '#7d858a', 4)
    Q = lambda *q: [L(*p) for p in q]
    gh(*Q((1324, 1382), (1360, 1432), (1417, 1386), (1382, 1340)), 2, 4.6, 9); gh(*Q(*B((70, 675), (90, 664), (112, 704), (95, 714))), 1, 3.6, 6.6); gh(*Q((1385, 1357), (1413, 1393), (1434, 1377), (1408, 1342)), 3, 3.2, 4.9, False)
    for p, q_ in (((1311, 1419), 3.8), ((1324, 1421.5), 2), ((1310, 1433), 2.2)): c = L(*p); M.cyl('memb', c, q_, y - .3, y + 2, 14, q_, cap=False); M.dome('memb', c, q_, y + 2, q_ * .6, 14, 3)   # 흰 둥근 지붕 셋
    g = BL['botc']; M.prism('gbrick', 'conc', g, y - .5, y + 9); M.poly('solar', g.buffer(-1), y + 9.15); rail(M, [tuple(p) for p in list(g.buffer(-.4).exterior.coords)[:-1]], y + 9, 1.2, '#8f979b', 2.4, 3, .04, True); a, b = [np.array(L(*p)) for p in ((1349, 1424), (1306, 1456))]; yw, o = outward(g, a, b); u = (b - a) / np.hypot(*(b - a)); W_ = np.hypot(*(b - a)); dg = degrees(atan2(u[1], u[0]))
    for i in range(5): p = a + u * W_ * (i + .5) / 5 + o * .03; M.box('glass', p, W_ / 5 - 1.2, .2, y + 4.6, y + 7.7, dg); M.box('glass', p, W_ / 5 - 1.2, .2, y + .2, y + 3, dg)
    m = a + u * W_ * .5; M.box('paint', m + o * 1.2, 11, 2.4, y + 3.05, y + 3.5, dg, '#2f7a6a'); q = m + o * 2.5; M.bar('paint', (*(q - u * 7)[:1], y + 4.1, (q - u * 7)[1]), (*(q + u * 7)[:1], y + 4.1, (q + u * 7)[1]), .28, '#9a7440', 7); M.bar('paint', (*(q - u * 7)[:1], y + 5.3, (q - u * 7)[1]), (*(q + u * 7)[:1], y + 5.3, (q + u * 7)[1]), .28, '#9a7440', 7)
    lf = [(5.4 * s * sin(pi * w) ** .7 * .42, w) for s in (1,) for w in np.linspace(0, 1, 13)]; pts = [(-5.4 + 10.8 * w, 2.1 * sin(pi * w) ** .75) for w in np.linspace(0, 1, 13)] + [(5.4 - 10.8 * w, -1.7 * sin(pi * w) ** .75) for w in np.linspace(.08, .92, 11)]; qq = q + o * .35; V = lambda p: (qq[0] - u[0] * p[0], y + 4.9 + p[1], qq[1] - u[1] * p[0]); [M.tri('paint2', [V((0, 0)), V(pts[i]), V(pts[(i + 1) % len(pts)])], np.zeros((3, 2)), '#4f9c3a') for i in range(len(pts))]
    word('s_bot', '식물원', (236, 92, 150), 'jua.ttf', name='식물원 나뭇잎 간판'); put_sign('s_bot', (*(qq + o * .1)[:1], y + 4.9, (qq + o * .1)[1]), yw, h=2)
    # 종려나무 대신 화분, 돌로 만든 거인 대신 둥근 돌망태
    for i in range(6): p = a + u * W_ * (i + .5) / 6 + o * 3.4; M.cyl('rbrick', p, .7, y - .3, y + .6, 8); M.ico((p[0], y + 1.2, p[1]), (.8, .8, .8), '#5d8f3e', i)
    return M
PARTS = {'정문': gate, '상상나라': sangsang, '꿈마루': kkum, '숲속의무대': stage, '식물원': botanic}
if __name__ == '__main__':
    import sys
    for n, f in PARTS.items():
        if len(sys.argv) > 2 and n not in sys.argv[2:]: continue
        f().write(f'{sys.argv[1]}/b_{n}.glb')
    G_.write(f'{sys.argv[1]}/signs_w.glb'); json.dump(SIGNAME, open(f'{sys.argv[1]}/signs_w.json', 'w', encoding='utf8'), ensure_ascii=False)

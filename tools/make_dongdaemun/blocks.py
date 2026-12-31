# 현대·두타 광장, 국립중앙의료원, 장충단로13길 미싱상가, 을지로43길·을지로 상가 — build.py에서 exec
def trees(L, kinds=('round',), s=1): [tree(*D(*q), R0.choice(kinds), s) for q in L]
def parasol(q, c='#f2f2ee', r=1.5): p = D(*q); y = YG(*p); cyl('paint', X(p[0]), Z(p[1]), y, y + 2.5, .05, n=5, col='#c9cccd', cap=False); cyl('paint', X(p[0]), Z(p[1]), y + 2.2, y + 2.9, r, .1, 8, c)
def stand(q, ang, w, d, h, col, k=None, awn=None):        # 가판·안내소 (E)
    p = D(*q); f = Fr(p[0], p[1], ang); y = YG(*p); box3('paint', f, -w / 2, w / 2, -d / 2, d / 2, y - .2, y + h, col); awn and box3('paint', f, -w / 2 - .3, w / 2 + .3, -d / 2 - .8, d / 2 + .8, y + h, y + h + .14, awn, 'nsewtb')
    if k: a, b = f(-w / 2 + .1, d / 2 + .05, 0), f(w / 2 - .1, d / 2 + .05, 0); sign(k, (a[0], a[2]), (b[0], b[2]), y + h - .8, y + h - .1, 0)
def gate_sub(q, ang, L=9):                                # 지하철 출입구 캐노피
    p = D(*q); f = Fr(p[0], p[1], ang); y = YG(*p); box3('conc', f, -L / 2, L / 2, -2, 2, y - .1, y + .5, None, 'nsewt'); box3('paint', f, -L / 2 + .3, L / 2 - .3, -1.6, 1.6, y + .5, y + .52, '#2a2c2f', 't'); [box3('paint', f, a - .12, a + .12, b - .12, b + .12, y, y + 2.9, '#aeb4b8', 'nsew') for a in (-L / 2 + .4, 0, L / 2 - .4) for b in (-1.8, 1.8)]; box3('paint', f, -L / 2 - .4, L / 2 + .4, -2.3, 2.3, y + 2.9, y + 3.3, '#d5d9db', 'nsewtb')
def draw_plaza():
    yh, yd = Y(BY['hy']), Y(BY['dt'])
    # 루버 상자(지하 설비)와 지하광장 초록 지붕
    for a, h0, h1 in (('hlv', 3.2, 11),):
        for w in walls(B[a]): w.box('louvg', 0, w.L, -.3, 0, yh + h0, yh + h1, None, 'fk'); [w.box('paint', s, s + .35, -.8, -.45, yh - .3, yh + h0, '#b9b4a4', 'frlk') for s in (1, w.L - 1.4)]
        poly('paint', B[a], yh + h1 - .3, True, '#5a5e62'); poly('paint', B[a], yh + h0, False, '#4c4f52')
    R = B['hrf']; poly('paint', R, yh + 4.6, True, '#3f7a68'); poly('paint', R, yh + 3.9, False, '#cfd2d0')
    for w in walls(R): w.face('paint', 0, w.L, 0, yh + 3.9, yh + 4.6, None, '#2f6a5a')
    for q in along(R.buffer(-1.2).exterior, 9): cyl('paint', X(q[0]), Z(q[1]), yh - .3, yh + 3.9, .22, n=8, col='#c3c6c4', cap=False)
    ring = [tuple(p) for p in PIT.buffer(.25).exterior.coords]; fence(ring, 'signglass' if False else 'rail', 1.1, '#8d9498', H=np.full(len(ring), BY['hy']), post=.06)
    for i in range(18): p = np.array(D(1258, 592)) + (np.array(D(1232, 570)) - D(1258, 592)) * (i / 17); f = Fr(p[0], p[1], .72); z = yh - .2 - i * 3.55 / 18; box3('conc', f, -.3, .3, -2.2, 2.2, z - .5, z)      # 내려가는 계단
    for q, w_, h in (((1146, 512), 3, 5), ((1150, 520), 2.4, 3.6), ((1147, 412), 3, 4)): p = D(*q); f = Fr(p[0], p[1], .05); box3('conc', f, -w_ / 2, w_ / 2, -1.4, 1.4, yh - .2, yh + h); [box3('louvg', f, -w_ / 2 + .3, w_ / 2 - .3, s * 1.42 - .01, s * 1.42 + .01, yh + .5, yh + h - .8, None, 'n' if s < 0 else 's') for s in (1, -1)]
    w = Wall(D(1288, 566), D(1305, 566)); p = D(1262, 622); f = Fr(p[0], p[1], 0); y = YG(*p); box3('paint', f, -.9, .9, -.2, .2, y, y + 5.2, '#eef0f0'); a, b = f(-.8, .22, 0), f(.8, .22, 0); sign('hyp', (a[0], a[2]), (b[0], b[2]), y + .2, y + 5.1, 0)
    for q, a in (((1294, 562), 1.1), ((1300, 604), .95)):  p = D(*q); f = Fr(p[0], p[1], a); y = YG(*p); [box3('paint', f, i - .1, i + .1, j - .1, j + .1, y, y + 3.2, '#e2e4e4', 'nsew') for i in (-5, 5) for j in (-1.8, 1.8)]; box3('paint', f, -5.6, 5.6, -2.2, 2.2, y + 3.2, y + 3.45, '#eef0ef', 'nsewtb')
    [parasol(q) for q in ((1245, 618), (1255, 611), (1235, 625), (1262, 604), (1240, 520), (1252, 522))]
    # 두타: 두 동 사이 흰 몸체(활 모양 처마)와 유리 피라미드
    C = G_((1409, 372), (1435, 344), (1448.6, 344), (1449, 386), (1481, 386), (1481, 388), (1461.4, 411), (1457, 411), (1456, 394), (1444, 386), (1410, 387)); shell(C, yd, 42.5, 'wpan', roof='#e6e9ec', cap='#dfe3e6', par=.6, skirt=1)
    for w in walls(C):
        if w.L > 6 and w.n[0] < -.3: wins(w, yd + 36, 'bbld', w.L - 2, 2.2, 1, 1); w.box('conc', -.5, w.L + .5, 0, 2.6, yd + 39.5, yd + 40, None, 'frltb'); [bar('paint', w.P(s, .1, yd + 37.4), w.P(s, 2.4, yd + 39.6), .22, '#c9ced2') for s in np.arange(1, w.L, 3.2)]
    b0, b1, t0, t1 = D(1462, 446), D(1514, 389), D(1459, 412), D(1482, 388.5); y0, y1 = yd + 5.6, yd + 31; Q = [V3(b0, y0), V3(b1, y0), V3(t1, y1), V3(t0, y1)]; quad('pgl', *Q); quad('pgl', *Q[::-1])
    for a, b, k in ((b0, t0, 0), (t1, b1, 1)): c = V3(D(1457, 412) if k == 0 else D(1482, 386), y0); q = (V3(a, y0), V3(b, y1), c) if k == 0 else (V3(b, y0), V3(a, y1), c); uv = ((0, 4), (3, 0), (3, 4)); tri('pgl', *q, uv); tri('pgl', q[1], q[0], q[2], uv)
    for u in np.linspace(0, 1, 8): m = lambda a, b, y: V3((np.array(a) + (np.array(b) - a) * u), y); bar('paint', m(b0, b1, y0), m(t0, t1, y1), .32, '#dfe3e6')
    for v in np.linspace(0, 1, 6): bar('paint', *[tuple(np.array(V3(b, y0)) + (np.array(V3(t, y1)) - V3(b, y0)) * v) for b, t in ((b0, t0), (b1, t1))], .22, '#dfe3e6')
    w = Wall(b0, b1); w = w if w.n[0] > 0 else Wall(b1, b0); w.box('paint', 0, w.L, -.4, .3, yd + 4.6, yd + 5.7, '#2a2c30', 'frltbk'); w.sg('dta', w.L * .25, w.L * .75, .34, yd + 4.65, yd + 5.6); w.face('jglass' if 'jglass' in TX else 'paint', .3, w.L - .3, -2.6, yd - .2, yd + 4.6, None, '#33393f'); [w.box('paint', s - .3, s + .3, -.5, .1, yd - .3, yd + 4.6, '#d8743c', 'frlk') for s in (w.L * .42, w.L * .58)]
    D8 = [D(1470 + 11 * cos(t), 399 + 11 * sin(t)) for t in np.linspace(0, 2 * pi, 13)[:-1]]; shell(Polygon(D8), yd + 29.5, 10, 'bbld', roof='#c9cfd4', skirt=0, par=.3)
    y = Y(BY['hbx']); shell(B['hbx'], y, 3, 'conc'); stand((1301, 344), 0, 3, 2.6, 2.9, '#4a4238'); stand((1557, 376), 1.5, 6, 3, 2.9, '#dfe2e2', awn='#cfd4d4'); stand((1558, 398), 1.5, 4, 3, 2.7, '#d8c7a8')
    trees([(1155, 332), (1172, 330), (1188, 336), (1160, 344), (1290, 330), (1306, 335), (1312, 350)], ('round', 'pine')); trees([(1344 + (i % 2) * 14, 306 + i * 13) for i in range(17)], ('round', 'pine', 'round'), 1.05); trees([(1376, 316), (1384, 330), (1355, 536), (1375, 544), (1400, 550), (1430, 558), (1455, 560), (1416, 512), (1440, 512), (1468, 500), (1475, 520), (1580, 350), (1582, 375), (1583, 400), (1576, 425), (1566, 448), (1552, 470), (1535, 492), (1518, 512)], ('round', 'ginkgo', 'maple'), .95); trees([(1480, 575), (1470, 592), (1462, 615), (1450, 632)], ('round',), .8)
    [bush(*D(1186 + i * 5.2, 543 + i * 1.1), .8) for i in range(11)]; [bush(*D(1246 + i * 3, 562 + i * 4.6), .8) for i in range(8)]; [parasol(q) for q in ((1512, 408), (1520, 402), (1530, 400), (1540, 402), (1505, 418), (1522, 446), (1532, 450), (1526, 458), (1536, 442))]
    [car(*D(*q), 1.57) for q in ((1200, 332), (1207, 333), (1214, 332), (1262, 332), (1270, 344), (1402, 316), (1404, 346))]; gate_sub((1408, 660), .75) if BLK['plaza'].contains(Point(D(1408, 660))) else None
def pic3(w, k, s, wd, y0, h, o=.1): w.sg(k, max(.1, s), min(w.L - .1, s + wd), o, y0, y0 + h)
def longest(k, dx, dz): return max(walls(B[k]), key=lambda w: w.L * max(0, float(w.n @ (np.array((dx, dz)) / hypot(dx, dz)))) ** 3)
def draw_med():
    def body(k, h, mat, fl, win=('gwinb', 2.4, 1.7, 1.2), roofm='roofg', col=None, belt=None):
        y = Y(BY[k]); shell(B[k], y, h, mat, col, .8, None, '#d6d8d6', 3, roofm)
        for w in walls(B[k]):
            if w.L < 4: continue
            [wins(w, y + r, win[0], win[1], win[2], win[3], .5) for r in fl]; belt and [w.box('paint', 0, w.L, 0, .1, y + r - .25, y + r, belt, 'ftb') for r in fl]
        roofstuff(k, y + h); return y
    y = body('m1', 20, 'limes', (4.6, 8.3, 12, 15.8)); w = longest('m1', -1, 0); w.pic('pgl', w.L * .3, w.L * .7, .12, y + 5, y + 18); w.box('paint', .5, w.L - .5, 0, 3.4, y + 4.1, y + 4.4, '#8fc0ac', 'frltb'); p = D(803, 598); cyl('limes', X(p[0]), Z(p[1]), y - 2, y + 21.5, 4.6, n=20); disc(p, y + 21.4, 4.6, '#c9cdca'); w = longest('m1', 0, 1); pic3(w, 'nfun', 2, 5, y + 3, 3)
    y = body('m2', 27, 'wpan', (4.4, 7.8, 11.2, 14.6, 18, 21.4), ('gwinb', 2.6, 1.6, .9)); body('m3', 14, 'gtile', (.8, 4.6, 8.6, 11), ('gwinb', 2.2, 1.6, 1.4)); y = body('m4', 24, 'wpan', (4.2, 7.8, 11.4, 15, 18.6), col=None)
    y = body('m5', 15.5, 'wpan', (4.4, 8, 11.6), ('dwin', 2, 1.7, .9)); y = body('m6', 15.5, 'wpan', (.9, 4.6, 8.3, 11.7), ('dwin', 2.1, 1.7, .7), belt='#d9dcdc'); w = longest('m6', 0, 1); m = w.L * .5; w.box('wpan', m - 7, m + 7, 0, 4.5, y, y + 15.8, None, 'frlt'); wins(Wall((w.P(m - 7, 4.5, 0)[0] * S + OX, w.P(m - 7, 4.5, 0)[2] * S + OZ), (w.P(m + 7, 4.5, 0)[0] * S + OX, w.P(m + 7, 4.5, 0)[2] * S + OZ)), y + 4.8, 'dwin', 1.6, 7, 1.1, 0)
    [tri('wpan', *(q if s else q[::-1]), ((0, 1), (3, 1), (1.5, 0))) for s in (0, 1) for q in [[w.P(m - 7.3, 4.6, y + 16.4), w.P(m + 7.3, 4.6, y + 16.4), w.P(m, 4.6, y + 19)]]]; [quad('paint', *q, None, '#dfe1e0') for q in ((w.P(m - 7.3, 4.6, y + 16.4), w.P(m, 4.6, y + 19), w.P(m, -3, y + 19), w.P(m - 7.3, -3, y + 16.4)), (w.P(m, 4.6, y + 19), w.P(m + 7.3, 4.6, y + 16.4), w.P(m + 7.3, -3, y + 16.4), w.P(m, -3, y + 19)))]; w.box('paint', m - 6, m + 6, 4.5, 9, y + 3.8, y + 4.3, '#e6e8e8', 'frltb'); [w.box('paint', s - .2, s + .2, 8.4, 8.8, y - .4, y + 3.8, '#d5d8d8', 'frlk') for s in (m - 5.5, m + 5.5)]; pic3(w, 'nm1', m - 6, 12, y + 13, 1.6, 4.6); pic3(w, 'nem', 3, 5, y + 3, 2.2)
    y = body('m7', 13, 'wpan', (1, 4.6, 8.4), ('dwin', 1.8, 1.6, 1.2)); y = body('m8', 9, 'gtile', (1, 4.8), ('gwinb', 2.2, 1.6, 1)); y = body('m9', 7.5, 'gbrick' if 'gbrick' in TX else 'gtile', (1, 4.4), ('gwinb', 1.6, 1.4, 1.4), 'roofw')
    # 붉은 벽돌집들(을지로43길 쪽 옛 관사)
    for P4, h, r in (([(1046, 700), (1075, 706), (1066, 742), (1037, 735)], 6.2, 2.2), ([(1086, 744), (1108, 750), (1096, 786), (1074, 779)], 6.2, 2.2), ([(1052, 770), (1074, 776), (1064, 806), (1042, 800)], 5.6, 2)):
        P = G_(*P4); 
        if not P.within(AREA['med']): continue
        c = P.centroid; y = YG(c.x, c.y); shell(P, y, h, 'rbrick', par=0, skirt=2)
        for w in walls(P): w.L > 5 and [wins(w, y + z, 'nwin', 1.6, 1.3, 2.4, .9) for z in (0, 3)]
        gable(D_(*P4), y + h, r, 'redw' if 'redw' in TX else 'paint', 'rbrick'); [tree(*D(*np.add(np.mean(P4, 0), q)), 'pine', .8) for q in ((-26, 8), (20, 24)) if AREA['med'].contains(Point(D(*np.add(np.mean(P4, 0), q))))]
    # 장충단로13길 남쪽 2층 미싱상가 + 간판
    QK = ['q1', 'q2', 'q5', 'q3', 'q8', 'q4', 'q10', 'q7', 'q6', 'x3', 'q9', 'x2', 'x1', 'q12']; i = 0
    for k, ks, mat, h in (('sr1', QK[:6], 'gtile', 6.6), ('sr2', QK[6:14], 'gtile', 6.4), ('sr3', ['x2', 'x3', 'x4', 'x5'], 'dsid', 7), ('sr4', ['x5', 'q14', 'q9', 'q11'], 'gsid', 6.4), ('sr5', ['q11', 'x6', 'q13', 'q16', 'q15'], 'gsid', 6.8)):
        y = Y(BY[k]); shell(B[k], y, h, mat, roof='#8f9694', par=.4, skirt=2.5); w = longest(k, .2, -1); fronts(w, y, ks, h=2.6, awn=[['#c8a93a', '#7c4a5a', '#2f5a50', '#c8322f', '#3f6f8c'][i % 5], '#4a5a52'], bay=max(3.6, w.L / len(ks)), tex='stall' if i % 2 else None); wins(w, y + 3.5, 'dwin', 2.6, 1.6, 1.2, .5)
        w2 = longest(k, -.2, 1); wins(w2, y + 3.4, 'dwin', 1.8, 1.4, 2.4, .5); [blade(w, w.L * q, y + 3.7, kk, 2.2, .7) for q, kk in ((.3, ['q8', 'q7', 'x5', 'q9', 'q13'][i]),)] if False else None; i += 1
    for k, n, mat in (('sc1', 3, 'gsid'), ('sc2', 3, 'gsid'), ('sc3', 2, 'wtile')): bld(k, n, mat, keys=[['m10', 'm12', 'q15'], ['k14', 'm9']], awn=['#c8322f', '#3a3a3e'], bay=5)
    p = D(1086, 702); y = YG(*p)
    # 담: 39길 붉은 벽돌, 43길·41길 벽화 담, 을지로 쪽 낮은 돌담과 표지
    def wall(pts, h, m, cap='#8a8d8c', th=.3): L = LineString(D_(*pts)).segmentize(8); L = L.intersection(BLK['med'].buffer(.3)); [slab([tuple(p) for p in g.coords], ys([tuple(p) for p in g.coords]), h, m, th, cap=cap) for g in (L.geoms if hasattr(L, 'geoms') else [L]) if g.geom_type == 'LineString' and g.length > 2]
    wall([(700, 768), (716, 738), (740, 690), (762, 646)], 3, 'redw'); wall([(1090, 852), (1050, 846), (1000, 830), (950, 818)], 1.9, 'mural'); wall([(1106, 832), (1128, 798), (1150, 756)], 1.9, 'mural'); wall([(1164, 738), (1186, 700)], 2, 'rbrick'); wall([(650, 962), (690, 971), (730, 980), (790, 994)], 1.1, 'conc'); wall([(846, 1006), (884, 1014)], 1.3, 'conc'); wall([(884, 1010), (900, 960), (912, 905), (930, 852)], 1.6, 'conc')
    p, q = D(655, 958), D(676, 963); w = Wall(p, q); y = YG(*p); w.box('paint', 0, w.L, -.4, 0, y - .3, y + 2.4, '#3a4046', 'frltbk'); w.sg('nm3', .3, w.L - .3, .05, y + .4, y + 2.2)
    trees([(660 + i * 13, 950 + i * 3 - (i % 2) * 8) for i in range(10)] + [(690 + i * 7, 868 - i * 15) for i in range(6)] + [(800, 892), (815, 885), (826, 900), (1040, 832), (1062, 838), (1010, 806), (1030, 780), (1110, 780), (1125, 755), (1120, 715), (1052, 756), (968, 812), (982, 818), (770, 640), (784, 612)], ('round', 'ginkgo', 'pine', 'round'), 1.05)
    [car(*D(*q), a) for q, a in [((716 + i * 9, 905 + i * 2), 1.8) for i in range(8)] + [((712 + i * 9, 936 + i * 2), 1.8) for i in range(9)] + [((985, 690 + i * 14), .2) for i in range(6)] + [((900 + i * 14, 640 + i * 3), 1.8) for i in range(6)]]
def draw_south():
    # 을지로 스타벅스 건물(8층), 올리브영 건물(12층), 호텔 스테이인(10층)과 골목 상가
    y = Y(BY['s1']); shell(B['s1'], y, 30, 'gtile', roofm='roofw', roof=None, skirt=3); fl = [5 + 3.5 * i for i in range(7)]
    for w in walls(B['s1']):
        if w.L > 6: [(ribbon(w, y + r, 1.8, 2.4, 'cgl'), w.box('gtile', 0, w.L, 0, .5, y + r - 1.3, y + r - .15, None, 'ftb')) for r in fl]
    w = longest('s1', -.2, 1); fronts(w, y, ['st0', 'st2', 'st1'], h=3, sh=1, bay=w.L / 3, tex='shop4', col='#26282a'); [pic3(w, k, w.L * q, wd, y + fl[f] - 1.15, 1.0, .55) for k, q, wd, f in (('st3', .02, 9, 1), ('st5', .4, 7, 2), ('st10', .55, 13, 5), ('st8', .05, 9, 3), ('st7', .5, 8, 1), ('st6', .72, 8, 3), ('st4', .1, 9, 5), ('st9', .35, 8, 4))]; [blade(w, w.L - .4, y + 5 + i * 5, k, 4.4, 1) for i, k in enumerate(('stv1', 'stv2'))]
    y = Y(BY['s2']); shell(B['s2'], y, 44, 'jglassd' if 'jglassd' in TX else 'cgl', '#3a3f45', roofm='roofw', roof=None, cap='#e0c040', skirt=3)
    for w in walls(B['s2']):
        if w.L < 5: continue
        [ribbon(w, y + r, 2.2, 1.6, 'cgl') for r in np.arange(17, 41, 2.7)]; [w.box('paint', s - .3, s + .3, 0, .35, y + 15, y + 42, '#eef0f0', 'frlt') for s in np.linspace(.3, w.L - .3, max(2, round(w.L / 6)))]; w.box('paint', -.05, w.L + .05, 0, .3, y + 41, y + 44.6, '#e0b83c', 'frltb'); w.box('wpan', 0, w.L, 0, .25, y + 4, y + 8.5, None, 'frltb'); [ribbon(w, y + r, 1.7, 1.8, 'gwinb', s0=.8) for r in (4.9,)]
        if w.n[1] > .3 or w.n[0] > .3: w.box('paint', 0, w.L, 0, .4, y + 11.5, y + 14.6, '#27408c', 'frltb'); w.sg('ov4', .3, w.L - .3, .45, y + 11.6, y + 14.5); w.sg('ov3', .3, w.L - .3, .3, y + 9.6, y + 11.2); w.sg('ov2', .3, w.L - .3, .3, y + 7.2, y + 8.5); fronts(w, y, ['ov1'], h=3, sh=1, bay=99, tex='shop4', col='#7d8285')
    bld('s3', 10, 'limes', 3.2, 3.9, ['m12', 'stn', 'ddg', 'su'], ('gwinb', 1.6, 1.5, 1.2), vs=('gav', 'asv'), sides=2, up=((8, 'stn'),))
    for k, n, mat, ks, up, vs in (('s4', 4, 'dbrick', ['thai', 'gmm'], (), ()), ('s5', 5, 'gtile', ['brc', 'ddg'], ((3, 'su'),), ()), ('s6', 5, 'brown', ['mjk', 'gav'], (), ()), ('s7', 4, 'limes', ['yg', 'asv'], (), ()), ('s8', 6, 'gtile', ['brc', 'su'], ((4, 'su'),), ('gav',)), ('s9', 4, 'pinkt', ['hs', 'rb'], (), ()), ('s10', 5, 'wtile', ['cd', 'pj', 'yg', 'egg'], (), ('asv', 'gav')), ('s11', 3, 'dbrick', ['egg', 'gmm'], (), ())): bld(k, n, mat, keys=[ks, ks[::-1]], up=up, vs=vs, sides=2, awn=[None, '#c8322f', None], bay=6)
    # apm 둘레 상가
    for k, n, mat, ks, up, vs, aw in (('a1', 3, 'gtile', ['k1', 'k6', 'k1', 'k4'], ((2, 'k2'),), ('k3',), ['#e0a82c']), ('a2', 4, 'dsid', ['k15', 'k7'], (), ('k18',), None), ('a3', 5, 'cgl', ['m1', 'm3', 'm4', 'm5'], ((2, 'm7'), (4, 'm6')), ('m2',), None), ('a4', 4, 'gtile', ['m5', 'm11'], ((2, 'm9'), (4, 'm8')), (), None), ('a5', 3, 'wtile', ['m12', 'm13'], (), (), ['#c8322f']), ('a6', 4, 'rbrick', ['k11', 'k12', 'k8', 'k9'], ((2, 'k10'),), (), ['#33476a', '#2f8a72']), ('a7', 5, 'wtile', ['k15', 'k17', 'k16', 'k14'], ((2, 'k17'),), ('k22',), ['#d8b83c', '#c8322f']), ('a8', 4, 'gsid', ['k13', 'k25'], (), (), None), ('a9', 5, 'gtile', ['k20', 'k21', 'k24'], ((3, 'k23'),), ('k18',), None), ('a10', 5, 'limes', ['k19', 'k18', 'k19'], ((2, 'k18'),), ('k21',), None), ('a11', 4, 'dbrick', ['k26', 'k29', 'k28'], (), (), None), ('a12', 6, 'dsid', ['k27', 'k30', 'k26'], ((3, 'k30'),), ('k28',), None)): bld(k, n, mat, keys=[ks, ks[::-1]], up=up, vs=vs, sides=2, awn=aw, bay=5)
    # 굿모닝시티 둘레: 나무, 지하철 출입구, 버스정류장
    trees([(1118, 895), (1112, 920), (1106, 945), (1098, 965), (1088, 985), (1078, 1002), (1130, 875), (1144, 858), (1160, 838), (1176, 815)], ('round',), .85); trees([(1250, 948), (1262, 925), (1274, 900), (1286, 880), (1246, 985), (1215, 1010), (1185, 1035), (1390, 760), (1378, 784), (1364, 808), (1350, 834), (1336, 858)], ('pine', 'round', 'ginkgo'), .85)
    for q, a in (((1268, 960), .95), ((1190, 1062), -.2), ((1060, 1048), -.15)): BLK['good'].union(BLK['star']).contains(Point(D(*q))) and gate_sub(q, a)

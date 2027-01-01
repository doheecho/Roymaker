# 둘레 건물: 독서당인문아카데미센터·금호스포츠센터·펌프장, 금호로 북동 모퉁이 네 채, 리버마이다스빌, 금호제일감리교회, 성동구보훈회관 / 금호로 서쪽 주택가
def bld(g, y0, n, m, fh=3.0, roof='hsroof', par='wall', first=None, fh1=3.6, pr=1.0):      # 단순 건물: 층 무늬를 되풀이
    y1 = y0 + (fh1 if first else 0) + n * fh
    for q_ in geoms(g, .5):
        C = list(q_.exterior.coords)
        for a, b in zip(C, C[1:]):
            if dist(a, b) < .6: continue
            w = outw(a, b, q_); ya = y0 - .6; t = TX[m][1]; c = max(1, round(w.L / t[0]))
            if first: w.pic(first, 0, w.L, 0, y0, y0 + fh1, max(1, round(w.L / 7))); w.face('conc', 0, w.L, .01, ya, y0 + .1); ya = y0 + fh1
            z0 = y0 + (fh1 if first else 0); w.face(m, 0, w.L, 0, ya, y1, ((0, -(ya - z0) / fh / (t[1] / 2.85)), (c, -(ya - z0) / fh / (t[1] / 2.85)), (c, -(y1 - z0) / fh / (t[1] / 2.85)), (0, -(y1 - z0) / fh / (t[1] / 2.85))))
        top(roof, q_, y1); pr and parapet(q_, y1, pr, par, .2)
    return y1
def sides(g): C = list(g.exterior.coords); return [outw(a, b, g) for a, b in zip(C, C[1:]) if dist(a, b) > .6]
def side(g, dx, dz): return max(sides(g), key=lambda w: w.n @ np.array((dx, dz)) / hypot(dx, dz) + min(w.L, 20) * .004)
def near():
    PART[0] = '공공시설'; g = PUB['academy']; y = Y(PH_['academy']); low = g.buffer(-1.6, join_style=2); walls('dstrip', low, y - .6, y + 4.4); up = unary_union([g, affinity.translate(g, -2.6, -.6)]).convex_hull; walls('dstrip', up, y + 4.4, y + 13.2); top('hsroof', up, y + 13.2); parapet(up, y + 13.2, .6, 'gwalld'); [top('gwalld', up, y + 4.4)] and None
    C = list(up.exterior.coords)
    for w in sides(up): w.bot('gwalld', 0, w.L, -1.8, 0, y + 4.4)
    w = side(up, -1, -.3); w.pic('bglass', w.L * .42, w.L * .96, .12, y + 6.2, y + 10.6, 3); w.pic('bglass', w.L * .2, w.L * .8, .12, y + 11.2, y + 12.9, 3); wl = side(low, -1, -.3); wl.pic('bglass', wl.L * .06, wl.L * .7, .1, y + .5, y + 4, 2.4); lab(w, 'academy', w.L * .22, y + 10.2, 1.3, .2, w.L * .36); lab(w, 'acad2', w.L * .22, y + 9.2, .7, .2, w.L * .36)
    w = side(up, .2, -1); w.pic('bglass', w.L * .15, w.L * .9, .12, y + 6, y + 9.4, 2); lab(w, 'academy', w.L * .5, y + 10.2, 1.1, .2, w.L * .6); wl = side(low, .2, -1); wl.pic('sf_blu', wl.L * .2, wl.L * .8, .1, y + .4, y + 3.8); [wl.box('gran', .4, wl.L - .4, 0, 3.2 - j * .6, y - .6 + j * .2, y - .4 + j * .2, None, 'frlt') for j in range(4)]
    y = Y(PH_['sports']); m = PUB['sports']; walls('mwall', m, y - .5, y + 14); top('mwall', m, y + 14); parapet(m, y + 14, .5, 'gwalld'); w = side(m, -1, -.3); w.box('paint', .1, w.L - .1, 0, .12, y + 10.2, y + 11.6, '#4a5b6a', 'ftb'); lab(w, 'sports', w.L * .42, y + 12, 1.7, .16, 11); [cyl('paint', *w.P(s, .2, 0)[::2], y + 7, y + 13.2, .1, n=6, col='#c9cccc') for s in np.linspace(2, w.L - 2, 6)]; w = side(m, .35, -1); w.box('paint', .1, w.L - .1, 0, .12, y + 10.2, y + 11.6, '#4a5b6a', 'ftb')
    sp = rect(139, 1562, 42, 26, 20); top('paint', sp, y + 14.35, '#27324a'); [top('paint', rect(139 + (i - 2) * 7.6 * cos(radians(20)), 1562 + (i - 2) * 7.6 * sin(radians(20)), 6.6, 24, 20), y + 14.42, '#36486e') for i in range(5)]
    m = PUB['sportsw']; C = list(m.exterior.coords); a, b, c, d = [np.array(p) for p in C[:4]]; fr = Polygon([a, b, b + (c - b) * .52, a + (d - a) * .52]); walls('dstrip', fr, y - .5, y + 8); top('hsroof', fr, y + 8); w = side(fr, -1, -.3); w.pic('bglass', w.L * .45, w.L * .96, .1, y + .2, y + 3.4, 2)
    en = Polygon([a + (d - a) * .52, b + (c - b) * .52, c, d]); walls('dstrip', en, y - .5, y + 5.6, None); top('hsroof', en, y + 5.6); w = side(en, -1, -.3); w.pic('bglass', .3, w.L - .3, .1, y + .1, y + 3.9, 3); w.box('gwalld', w.L * .2, w.L * .86, 0, 2.2, y + 4, y + 5.9, None, 'frltb'); lab(w, 'sportsd', w.L * .53, y + 4.3, 1.3, 2.24, 7); m = PUB['sportss']; walls('dstrip', m, y - .5, y + 10.5); top('hsroof', m, y + 10.5)
    y = Y(PH_['pumpg']); bld(PUB['pump'], y, 3, 'villa3', 3.1, 'hsroof', 'conc'); g = PUB['pumpg']; walls('conc', g, y - .5, y + 5); top('groof', g, y + 5); fence(along(LineString(list(g.buffer(-.4).exterior.coords)), 5), 'prail', 1, None, [(y + 5) * S] * 99)
    P = along(LineString([(66, 1600), (60, 1618), (58, 1634), (66, 1646), (84, 1644), (118, 1632)]), 5); _rd = unary_union([r.buf(1) for r in SURF + RAMPS + [RM, RU]]); [fence([p, q], 'louvw', 1.9, None) for p, q in zip(P, P[1:]) if not _rd.intersects(LineString([F1(p), F1(q)]))]      # 길 위로는 울타리를 치지 않는다
    for i in range(7): car(*(np.array((124, 1484)) + np.array((6.6, 2.1)) * i), 1.25, None) if i % 3 != 1 else None
    for i in range(6): car(*(np.array((171, 1456)) + np.array((-2.3, 7.2)) * i), .3, None) if i % 4 != 2 else None
    # ── 금호로 북동 모퉁이 ──
    PART[0] = '독서당로 모퉁이'; g = NB['simmons']; y = Y(NH['simmons']); y1 = bld(g, y, 3, 'w_dark', 3.3, 'hsroof', 'bgst', 'sf_blk', 3.8); w = side(g, 0, -1); [w.box('bgst', s, s + .6, 0, .4, y, y1, None, 'frl') for s in np.linspace(0, w.L - .6, 5)]; lab(w, 'simmons', w.L * .35, y + 3.7, .8, .45, 5.5); lab(w, 'junghy', w.L * .74, y + 7.2, .9, .45, 4)
    g = NB['redb']; y = Y(NH['redb']); y1 = bld(g, y, 4, 'w_red', 3.0, 'hsroof', 'redb', 'sf_grey', 3.6); w = side(g, -1, .1); lab(w, 'norae', w.L * .5, y + 3.3, .7, .1, 4); g = NB['cream']; y = Y(NH['cream']); bld(g, y, 5, 'villa2', 3.0, 'hsroof', 'bgst')
    a, b = (207, 1207), (224, 1209); w = facing(a, b, (212, 1190)); yy = YG(215, 1208); [cyl('paint', *w.P(s, 0, 0)[::2], yy - .2, yy + 3.4, .08, n=6, col='#3a3d40') for s in (.3, w.L - .3)]; w.box('paint', .3, w.L - .3, -.1, .08, yy + 2.2, yy + 3.5, '#2b2d2f', 'frltbk'); lab(w, 'kpark', w.L / 2, yy + 2.3, 1, .12, w.L * .66); fence(along(LineString([(206, 1224), (207, 1209), (240, 1210), (261, 1210)]), 5), 'wire', 1.5, '#dfe2e3')
    [car(218 + i * 8.5, 1216, 1.5, None) for i in range(5) if i != 2]
    g = NB['midas']; y = Y(NH['midas']); y1 = bld(g, y, 1, 'gwall', 3.6, 'hsroof', 'gwall', 'sf_wh', 4.0, 0); g2 = g.buffer(-.8); n_ = 0
    for w in sides(g): w.face('gglass' if (w.n[1] < .3 and w.n[0] > -.8) else 'gwall', 0, w.L, .2, y1, y1 + 12)
    top('hsroof', g, y1 + 12); parapet(g, y1 + 12, 1, 'gwall'); tw = rect(304, 1177, 46, 24, 0); bld(tw, y1 + 12, 7, 'hsC', 2.9, 'hsroof', 'hsW'); tw2 = rect(292, 1171, 20, 16, 0); bld(tw2, y1 + 12, 9, 'hsCg', 2.9, 'hsroof', 'hsW'); w = side(g, 0, -1); lab(w, 'midas', w.L * .6, y1 + 9.6, 1.5, .26, 9); q = NB['midasb']; yb = Y(NH['midasb']); walls('conc', q, yb - .5, yb + 4); top('conc', q, yb + 4); parapet(q, yb + 4, .9, 'conc')
    # ── 금호제일감리교회: 주황 석재, 종탑, 파란 유리 탑 ──
    PART[0] = '금호제일감리교회'; g = NB['church']; y = Y(NH['church']); a = Polygon([(351, 1168), (372, 1158), (380, 1170), (380, 1201), (352, 1202)]); b_ = Polygon([(372, 1158), (388, 1150), (402, 1167), (390, 1180), (380, 1176)]); walls('orng', a, y - .6, y + 13); top('hsroof', a, y + 13); walls('orng', b_, y - .6, y + 10); top('hsroof', b_, y + 10); c_2 = Polygon([(380, 1176), (390, 1180), (390, 1200), (380, 1201)]); walls('bglass', c_2, y - .6, y + 11); top('hsroof', c_2, y + 11)
    w = side(a, -.4, -1); lab(w, 'church', w.L * .5, y + 10.4, 1.3, .1, w.L * .7); w = side(b_, .8, -.6); [w.box('paint', s, s + 1, 0, .05, y + 5.6, y + 7.6, '#27415c', 'f') for s in np.linspace(1.5, w.L - 2.5, 4)]; t_ = rect(396, 1160, 7, 6, 50); walls('wall', t_, y - .6, y + 21); top('wall', t_, y + 21); w = side(t_, .6, -.8); lab(w, 'churchv', w.L / 2, y + 9, 8, .08, 1.4); [w.box('paint', w.L / 2 + p, w.L / 2 + q, .0, .1, y + r, y + s, '#5a3a26', 'frlt') for p, q, r, s in ((-.12, .12, 17.4, 20.4), (-.8, .8, 19.1, 19.35))]
    g = NB['churchb']; y = Y(NH['churchb']); y1 = bld(g.difference(rect(366, 1210, 22, 18, 0)), y, 5, 'hsBb', 3.1, 'hsroof', 'brkg', pr=1); gt = rect(366, 1210, 20, 16, 0); walls('bglass', gt, y - .6, y + 22); top('hsroof', gt, y + 22); p = (X(366), Z(1210)); bar('paint', (p[0], y + 22, p[1]), (p[0], y + 26.4, p[1]), .22, '#f3f3f0'); bar('paint', (p[0] - 1.2, y + 25, p[1]), (p[0] + 1.2, y + 25, p[1]), .22, '#f3f3f0')
    P = along(LineString([(403, 1172), (404, 1196), (400, 1222), (388, 1238)]), 5)
    for p, r in zip(P, P[1:]):
        for s_, t_2 in ((p, r), (r, p)): w = Wall(s_, t_2); ya, yb = YG(*s_), YG(*t_2); w.face('brkg', 0, w.L, .15, min(ya, yb) - .3, max(ya, yb) + 1.9); w.top('conc', 0, w.L, -.2, .2, max(ya, yb) + 1.9)
    PART[0] = '성동구보훈회관'; g = NB['vet']; y = Y(NH['vet']); walls('gwall', g, y - .8, y + 18.5); top('hsroof', g, y + 18.5); parapet(g, y + 18.5, .8, 'gwall'); w = side(g, -.3, -1); w.face('dstrip', w.L * .42, w.L, .1, y + 3.2, y + 18.5); w.pic('sf_blk', w.L * .46, w.L - .2, .12, y, y + 3); [w.box('paint', s, s + 1.3, .1, .16, y + h, y + h + 1.7, '#8fb4bf', 'f') for s in (w.L * .56, w.L * .78) for h in (4.4, 7.7, 11, 14.3)]; lab(w, 'vet', w.L * .7, y + 3.3, .7, .2, 5); w = side(g, -1, .4); [w.box('paint', s, s + 1.5, 0, .05, y + h, y + h + 1, '#2f3b42', 'f') for s in (2, 5.6, 9) for h in (4.6, 7.7, 10.8, 13.9)]; top('paint', rect(443, 1144, 22, 15, -16), y + 19.4, '#2b3f63')
# ════════ 금호로 서쪽 주택가(바닥은 게임 땅, 건물마다 땅 높이에 맞춘다) ════════
_rw = ROADO.buffer(.6)
def west():
    PART[0] = '금호로 서쪽'; used_ = []
    def put(g, n, m, roof='groof', par='conc', first=None, pr=.9):
        C = np.array(g.exterior.coords); h = OUT(*C.T) ; y = Y(float(h.max())) - .05; ylow = Y(float(h.min())); walls('conc', g, ylow - 1.2, y + .05); used_.append(g); return y, bld(g, y, n, m, 2.9, roof, par, first, 3.4, pr)
    for x, z, l, w, a, n in ((60, 1218, 52, 11, 6, 5), (64, 1252, 40, 10, 10, 5)): g = rect(x, z, l, w, a).difference(_rw); y, y1 = put(g, n, 'hsCb', 'groof', 'bgst')
    lab(side(rect(60, 1218, 52, 11, 6), -1, 0), 'samsan', 3.5, y1 - 2, 1, .06, 3.2)
    g = rect(150, 1222, 34, 23, -70).difference(_rw); y, y1 = put(g, 7, 'hsCg', 'hsroof', 'gwall', 'sf_grey'); lab(side(g, 1, .2), 'yoyang', 7, y1 - 2.2, 1.1, .06, 7); g = rect(92, 1278, 40, 12, -24).difference(_rw); put(g, 2, 'villa3', 'hsroof', 'conc', 'sf_grey'); g = rect(126, 1262, 26, 11, 62).difference(_rw); put(g, 2, 'villa3', 'hsroof', 'wall', 'sf_blu')
    x, z = 118, 1311; C = rect(x, z, 26, 17, -18); y = Y(float(OUT(x, z)[0])); walls('paint', C, y + 5, y + 6.3, '#1f7f93'); top('paint', C, y + 6.3, '#e9eceb'); top('paint', C, y + 5, '#dfe3e3'); [w_.bot('paint', 0, w_.L, -5, 0, y + 5, '#dfe3e3') for w_ in sides(C)]; f = Fr(x, z, radians(18)); [cyl('paint', *f(i, j, 0)[::2], y - .6, y + 5, .22, n=8, col='#e3e6e6', cap=False) for i in (-5, 5) for j in (-2.6, 2.6)]; [box3('paint', f, i - .5, i + .5, j - .9, j + .9, y - .3, y + 1.9, '#1f9fae', 'nsewt') for i in (-5, 5) for j in (-.4,)]; [lab(w_, 'gscar', w_.L / 2, y + 5.1, 1.0, .05, 4) for w_ in sides(C)[:2]]; used_.append(C.buffer(7)); g = rect(132, 1334, 16, 9, 60).difference(_rw); put(g, 1, 'villa3', 'hsroof')
    blk = [Polygon([(0, 1147), (186, 1158), (176, 1196), (60, 1166), (4, 1170)]), Polygon([(40, 1186), (178, 1212), (160, 1260), (120, 1330), (20, 1215)]), Polygon([(-36, 1128), (4, 1140), (2, 1176), (-10, 1172)])]; q = random.Random(4); MM = ['villa1', 'villa2', 'villa3', 'villa4', 'villa1', 'villa2']
    for bi, B_ in enumerate(blk):
        B_ = B_.difference(_rw); ang = (4, 14, -60)[bi]; u = np.array((cos(radians(ang)), sin(radians(ang)))); v = np.array((-u[1], u[0])); c0 = np.array((B_.centroid.x, B_.centroid.y))
        for i in range(-9, 10):
            for j in range(-6, 7):
                c = c0 + u * i * 17.5 + v * j * 16; g = rect(*c, 14.2 + q.uniform(-1.5, 1.2), 12.4 + q.uniform(-1.4, 1.2), ang + q.uniform(-3, 3))
                if not B_.buffer(.8).contains(g) or any(g.distance(o) < 1.4 for o in used_): continue
                n = q.choice([2, 3, 3, 4, 4]); road = c[0] > 150 or c[1] < 1160; m = q.choice(MM); y, y1 = put(g, n, m, q.choice(['groof', 'groof', 'hsroof', 'groofc']), 'conc', q.choice(['sf_grey', 'sf_wh', 'sf_blu', 'sf_wood', 'sf_red']) if road else None); hr = rect(*(c + u * 3), 4.5, 4, ang); walls('conc', hr, y1, y1 + 2.4); top('groof', hr, y1 + 2.4); cyl('paint', X(c[0] - 4), Z(c[1] + 2), y1, y1 + 1.5, .7, n=9, col=q.choice(['#2f6fb0', '#e0c23a', '#d8d9d6']))

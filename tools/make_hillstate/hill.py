def lblob(x, y, z, rx, ry, rz, col):                       # 가벼운 잎 덩어리(면 20개)
    t = (1 + 5 ** .5) / 2; V = np.array([(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]) / hypot(1, t); Fc = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    P = V * np.array([R0.uniform(.8, 1.2) for _ in V])[:, None] * (rx, ry, rz) + (x, y, z); c = np.array(lin(col)); s = G.setdefault('leaf', ([], [], [], [], [])); o = len(s[0])
    for v, p in zip(V, P): s[0].append(tuple(p)); s[1].append(tuple(v)); s[2].append((p[0] / 2, p[2] / 2 + p[1] / 3)); s[3].append(tuple(c * (.7 + .45 * (v[1] * .5 + .5))))
    for f in Fc: s[4].extend((o + f[0], o + f[1], o + f[2]))
# 응봉산: 팔각정·정상 마당·나무 계단길·전망 데크·바위·개나리·인공암벽공원·놀이터
def pavilion(x, z, y0):                                   # 팔각정(두 층 단 위, 붉은 기둥, 기와지붕)
    cx, cz = X(x), Z(z); P = lambda r, i, y, k=8: (cx + r * cos((i + .5) * 2 * pi / k), y, cz + r * sin((i + .5) * 2 * pi / k))
    for r, a, b, m in ((7.4, -.6, .55, 'gran'), (6.3, .55, 1.1, 'gran')):
        for i in range(8): p, q = P(r, i, y0 + a), P(r, i + 1, y0 + a); up, uq = P(r, i, y0 + b), P(r, i + 1, y0 + b); quad(m, q, p, up, uq); tri(m, up, (cx, y0 + b, cz), uq, ((0, 0), (1, 1), (2, 0)))
    fl = y0 + 1.1
    for i in range(8):
        a, b = P(4.9, i, fl), P(4.9, i + 1, fl); cyl('paint', a[0], a[2], fl, fl + 4.2, .24, .22, 9, '#8a2f22'); cyl('paint', a[0], a[2], fl, fl + .3, .36, n=8, col='#b9b4a8')
        for y, h, c in ((fl + 3.5, .34, '#2f7f62'), (fl + 3.84, .26, '#c8503a'), (fl + 4.1, .3, '#2a5f9a')): bar('paint', (a[0], y + h / 2, a[2]), (b[0], y + h / 2, b[2]), h, c)
        if i not in (1, 5): [bar('paint', (a[0], fl + t, a[2]), (b[0], fl + t, b[2]), .1, '#8a2f22') for t in (.45, .95)]
        # 처마: 모퉁이가 살짝 들린 지붕
        K_ = 5; prof_ = [(7.6, 4.5), (5.6, 5.35), (3.6, 6.5), (1.7, 8.0), (.5, 9.0)]
        for (r0, h0), (r1, h1) in zip(prof_, prof_[1:]):
            for j in range(4):
                def q(r, h, t): u = P(r, i, 0), P(r, i + 1, 0); lift = (abs(t - .5) * 2) ** 3 * .55 * (r / 7.6) ** 3; return (u[0][0] * (1 - t) + u[1][0] * t, fl + h + lift, u[0][2] * (1 - t) + u[1][2] * t)
                A_, B_, C_, D_ = q(r0, h0, j / 4), q(r0, h0, (j + 1) / 4), q(r1, h1, (j + 1) / 4), q(r1, h1, j / 4); w = dist(A_, B_); quad('ktile', B_, A_, D_, C_, ((w / 3 * (j + 1), r0), (w / 3 * j, r0), (w / 3 * j, r1), (w / 3 * (j + 1), r1)))
                if r0 > 7: e0, e1 = P(4.7, i, 0), P(4.7, i + 1, 0); f = lambda t: (e0[0] * (1 - t) + e1[0] * t, fl + 4.35, e0[2] * (1 - t) + e1[2] * t); quad('paint', A_, B_, f((j + 1) / 4), f(j / 4), None, '#3f8f78'); bar('paint', A_, B_, .2, '#e6ddc8')
        a, b = P(7.55, i, fl + 5.05), P(.6, i, fl + 9); m_ = P(4.2, i, fl + 6.2); bar('paint', a, m_, .3, '#33363c'); bar('paint', m_, b, .3, '#33363c')
    cyl('paint', cx, cz, fl + 8.9, fl + 9.6, .5, .3, 8, '#33363c'); blob(cx, fl + 9.9, cz, .34, .5, .34, '#4a4d52')
    w = Wall((x - 1.6, z + 8.2), (x + 1.6, z + 8.2)); w = w if w.n[1] > 0 else Wall((x + 1.6, z + 8.2), (x - 1.6, z + 8.2)); lab(w, 'palg', w.L / 2, fl + 3.55, .7, .0, 1.8)
    for j in range(4): box3('gran', Fr(x, z, -pi / 2), 5.8 + j * .42, 6.3 + j * .42, -1.5, 1.5, y0 - .2, y0 + 1.1 - j * .27, None, 'nsewt')
def steps(L, d0, d1, w=3.4):                              # 나무 계단: 발판과 난간
    P = along(substring(L, d0, d1), 3.2)
    for sg in (1, -1):
        Q = []
        for i, p in enumerate(P): a, b = np.array(P[max(0, i - 1)]), np.array(P[min(len(P) - 1, i + 1)]); u = (b - a) / max(1e-6, np.hypot(*(b - a))); Q.append(tuple(np.array(p) + np.array((-u[1], u[0])) * sg * w / 2))
        fence(Q, 'wfence', 1.0, None, None, .07)
def hill():
    PART[0] = '응봉산'; pavilion(777, 1162, Y(PEAK)); steps(TD, 30, DL - 14); steps(TV, 4, TV.length - 4); E = along(LineString(list(Point(890, 1188).buffer(4.8).exterior.coords)), 3.4); fence([p for p in E if p[0] > 887], 'wfence', 1.05, None)
    P = along(LineString(list(TOP1.buffer(-1).exterior.coords)), 5); [fence([a, b], 'prail', 1.0, None) for a, b in zip(P, P[1:]) if (a[1] > 1168 and dist(a, (794, 1172)) > 7) or a[0] > 786 and dist(a, (794, 1172)) > 7]; P = along(LineString(list(TOP2.buffer(-1).exterior.coords)), 5); [fence([a, b], 'prail', 1.0, None) for a, b in zip(P, P[1:]) if a[0] < 704 and abs(a[1] - 1184) > 6 or a[1] > 1194]
    [bench(*q) for q in ((750, 1180, .4), (760, 1184, .2), (752, 1158, 1.3), (704, 1168, 1.4), (706, 1188, 0), (562, 1086, 1.2), (890, 1185, 0), (1064, 1056, 0))]
    for sg in (1, -1):                                    # 산길 가장자리 난간(바깥쪽)
        L = TR.parallel_offset(4.3, 'left' if sg > 0 else 'right'); Q = along(L if L.geom_type == 'LineString' else max(L.geoms, key=lambda q: q.length), 6)
        for a, b in zip(Q, Q[1:]):
            m = np.array(a) * .5 + np.array(b) * .5; t = TR.interpolate(TR.project(Point(m))); o = m + (m - np.array((t.x, t.y))) * 1.5
            if gh(*o) < gh(*m) - 1.6 and dist(a, b) < 9: fence([a, b], 'prail', .95, None)
    for d in np.arange(20, TL - 10, 46): a, b = TR.interpolate(d), TR.interpolate(d + 1); ilamp(a.x - (b.y - a.y) * 4.6, a.y + (b.x - a.x) * 4.6, 4.4)
    f = Fr(737, 1116, .25); y = YG(737, 1116); box3('siding', f, -2.2, 2.2, -4, 4, y - 1.2, y + 3, None, 'nsew'); q = [f(i, j, y + 3) for i, j in ((-2.8, 4.6), (2.8, 4.6), (2.8, -4.6), (-2.8, -4.6))]; quad('hsroof', *q); quad('conc', *q[::-1])      # 공중화장실
    # 입구 돌·안내판
    for (x, z, a) in ((572, 1060, .5), (1060, 1030, -.3)): f = Fr(x, z, a); y = YG(x, z); box3('rough', f, -.35, .35, -.9, .9, y - .3, y + 2.5, None, 'nsewt'); [lab(Wall(*[(p[0] * S + OX, p[2] * S + OZ) for p in (f(s * .36, s * .7, 0), f(s * .36, -s * .7, 0))]), 'eung', .7, y + .4, 1.9, .03, 1.3) for s in (1, -1)]
    # ── 인공암벽공원: 큰 암벽·보조 암벽·관리동·주차장 ──
    PART[0] = '응봉산'; y = Y(-13.6); f = Fr(902, 1052, 0); pr = [(-13, 0), (-12.4, 3), (-8, 4.2), (-3, 2.6), (3, 4.4), (8, 3), (13, 0)]
    for (a0, o0), (a1, o1) in zip(pr, pr[1:]):
        for s0, s1, k0, k1 in ((0, 5, .6, .9), (5, 10, .9, 1.25), (10, 15, 1.25, 1.5)): quad('holds', f(a1, -o1 * k0, y + s0), f(a0, -o0 * k0, y + s0), f(a0, -o0 * k1, y + s1), f(a1, -o1 * k1, y + s1))
    box3('wall', f, -13, 13, 0, 5, y - .5, y + 15, None, 'sew'); top('mwall', Polygon([(X_ * S + OX, Z_ * S + OZ) for X_, _, Z_ in (f(a, -o * 1.5, 0) for a, o in pr)] + [(p[0] * S + OX, p[2] * S + OZ) for p in (f(13, 5, 0), f(-13, 5, 0))]).buffer(0), y + 15); w = facing(tuple(np.array(f(-7, -5.8, 0)[::2]) * S + (OX, OZ)), tuple(np.array(f(7, -5.8, 0)[::2]) * S + (OX, OZ)), (902, 1000)); w.box('paint', 0, w.L, -.1, 0, y + 13.2, y + 14.8, '#2f6f52', 'frltbk'); lab(w, 'climb', w.L / 2, y + 13.3, 1.4, .03, 9)
    bld(rect(930, 1028, 15, 18, 0), Y(-13.6), 2, 'villa3', 3, 'hsroof', 'wall'); bld(rect(872, 1038, 11, 17, -24), Y(-13.6), 1, 'mwall', 3.6, 'mwall', 'wall', pr=0); [car(918 + i * 7.5, 1046, 1.57, None) for i in (0, 1, 3)]
    # ── 모험놀이장(신개나리공원 이름판) ──
    slide(1069, 1049, .6, '#3f9a5a', '#8f9699', '#e0a52a'); swing(1064, 1042, .2); w = facing((1052, 1066), (1062, 1068), (1046, 1090)); y = YG(1057, 1067); [w.box('wood', s, s + .18, -.1, .08, y - .3, y + 2.4, None, 'frltk') for s in (0, w.L - .18)]; w.box('wood', 0, w.L, -.08, .02, y + 1.0, y + 2.5, None, 'frltbk'); lab(w, 'gaenari', w.L / 2, y + 1.05, 1.35, .05, 4.6); v = facing((1052, 1066), (1062, 1068), (1060, 1040)); lab(v, 'gaenari', v.L / 2, y + 1.05, 1.35, .11, 4.6)
    for x, z in ((786, 972), (806, 972)): cyl('paint', X(x), Z(z), Y(3), Y(3) + 1.5, .05, n=5, col='#d9dcdd')
    fence([(796, 964), (794, 986)], 'wire', 1.5, '#d9dcdd')
    # 바위 덩이
    for g in RKS:
        b = g.bounds
        for _ in range(int(g.area / 34) + 2):
            p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
            if g.contains(Point(p)) and EB.buffer(-2).contains(Point(p)): r = R0.uniform(1.2, 2.8); blob(X(p[0]), YG(*p) + r * .1, Z(p[1]), r * 1.3, r * .7, r, R0.choice(['#a89b88', '#968a78', '#b5a996', '#8c8070']))
    # 나무: 북·서쪽은 숲, 남쪽 비탈은 개나리 / 시야를 막지 않게 정상 둘레는 비운다
    hl = EB.buffer(-3).difference(unary_union([TOP1.buffer(9), TOP2.buffer(6), *[g.buffer(1) for g in RKS]])); north = hl.intersection(Polygon([(420, 860), (1240, 860), (1240, 1060), (1060, 1120), (900, 1180), (800, 1150), (690, 1200), (620, 1300), (560, 1420), (300, 1560), (280, 1640), (380, 1440)]).buffer(0)); south = hl.difference(north)
    plant(north, 300, ['round', 'round', 'pine', 'ginkgo', 'round'], 13, (1.0, 1.5)); plant(south, 42, ['round', 'pine'], 20, (.8, 1.1))
    def gn(p): h = YG(*p); [lblob(X(p[0] + R0.uniform(-3, 3)), h + .5, Z(p[1] + R0.uniform(-3, 3)), R0.uniform(1.6, 2.9), R0.uniform(.9, 1.5), R0.uniform(1.6, 2.9), R0.choice(['#e8c52c', '#f0d244', '#dcb824', '#c9c43a'])) for _ in range(2)]
    plant(south.union(Polygon([(700, 1200), (860, 1196), (900, 1230), (700, 1260)]).intersection(hl)), 430, None, 7.5, fn=gn); plant(TR.buffer(11).intersection(hl), 70, None, 8, fn=gn)

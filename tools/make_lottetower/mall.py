# 쇼핑몰동: 북쪽 긴 건물(48m) + 콘서트홀(둥근 흰 지붕, 76m) + 시네마동(둥근 은빛 건물, 78m)
from layout import *
import mtex as X
HP, HN, HD, HE = 35., 48., 76., 78.                          # 잔디광장 쪽 낮은 몸통 · 북쪽 건물 · 콘서트홀 · 시네마동
NB = PG(ML_N); DM = PG(DOME); EN = PG(ENT)
def fix(P, B):
    a, b = np.array(P[len(P) // 2 - 1]), np.array(P[len(P) // 2]); d = b - a; m = (a + b) / 2 + A(-d[1], d[0]) / np.hypot(*d) * .6; return P[::-1] if B.contains(Point(m)) else P
def face_(P, tiers, st=6., o=0.):                             # tiers = [(재질, y0, y1, 색)]
    Q = resample(P, st) if o == 0 else off(resample(P, st), o); u = 0
    for a, b in zip(Q, Q[1:]):
        for m, y0, y1, c in tiers: wall(m, a, b, y0, y1, c, u)
        u += dist(a, b)
def patch(P, s0, s1, y0, y1, o=.45, m='silver', c='#ffffff'):  # 벽에서 튀어나온 판(굽은 벽도)
    L = LineString(P); Q = [L.interpolate(s).coords[0] for s in np.linspace(s0, s1, max(2, round((s1 - s0) / 5) + 1))]; R = off(Q, o); face_(R, [(m, y0, y1, c)], 1e9) if len(R) == 2 else [wall(m, a, b, y0, y1, c, s0 + i * 5) for i, (a, b) in enumerate(zip(R, R[1:]))]
    for y, up in ((y0, 0), (y1, 1)): [quad('recess', *((A(a[0], y, a[1]), A(b[0], y, b[1]), A(d[0], y, d[1]), A(c_[0], y, c_[1])) if up else (A(c_[0], y, c_[1]), A(d[0], y, d[1]), A(b[0], y, b[1]), A(a[0], y, a[1]))), '#7d8488') for a, b, c_, d in zip(R, R[1:], Q, Q[1:])]
    for i, r in ((0, 0), (-1, 1)): a, b = (Q[i], R[i]) if not r else (R[i], Q[i]); wall('recess', a, b, y0, y1, '#8b9297')
def fins(P, ss, y0, y1, w=.3, o=.35, c='#dfe4e8'):
    L = LineString(P)
    for s in ss: p = L.interpolate(s).coords[0]; a, b = L.interpolate(max(0, s - .3)).coords[0], L.interpolate(min(L.length, s + .3)).coords[0]; d = A(b[0] - a[0], b[1] - a[1]); d /= np.hypot(*d); q = (p[0] - d[1] * o / 2, p[1] + d[0] * o / 2); bar((q[0], y0, q[1]), (q[0], y1, q[1]), w, c, 'steel', h=o)
def north():
    P = fix(W('4453,3750 5778,4198'), NB); L = LineString(P).length                                      # 올림픽로 쪽(동 → 서)
    face_(P, [('shop', .0, 6.6, '#ffffff'), ('gold2', 7.4, 33.5, '#ffffff'), ('teal', 33.5, HN, '#ffffff')], 8); bd = band(P, 0, 2.2); prism(bd, 6.6, 7.4, '#dfe4e6', bot=True)
    ss = []; s = 3.
    while s < L - 2: ss.append(s); s += float(RND.choice([4.2, 8.4, 8.4, 12.6]))
    fins(P, ss, 7.4, HN)
    for s0, s1, y0, y1 in ((2, 12, 22, 33), (4, 30, 11.5, 21.5), (36, 62, 18, 30), (80, 106, 20.5, 32), (98, L - 1.5, 9.5, 20.5)): patch(P, s0, min(s1, L - .5), y0, y1)
    patch(P, 66, 78, 8, 33, .25, 'whitep'); 
    for p in (fix(W('5778,4198 5808,4142 5922,3922'), NB), fix(W('4453,3750 4460,3733 4596,3472'), NB)): face_(p, [('shop', 0, 6.6, '#ffffff'), ('gold2', 6.6, 33.5, '#ffffff'), ('teal', 33.5, HN, '#ffffff')], 30)
    face_(fix(W('5922,3922 5363,3740 4596,3472'), NB), [('whitep', 30, HN, '#ffffff')], 20)
    r = NB.buffer(-.8, join_style=2); walls('paint', r, HN - .8, HN + .6, '#d5dadd', out=False); flat('paint', NB.difference(r), HN + .6, '#eef1f2'); walls('paint', NB, HN, HN + .6, '#dfe4e7'); flat('roof', r, HN - .8)
    g = PG(FP((1203, 776), (1656, 584), (1690, 636), (1232, 838))); flat('glroof', g, HN + 1.4, '#9fb0bd', uvf=lambda x, z: ((x * cos(.33) - z * sin(.33)) / 24, 0)); walls('paint', g, HN - .8, HN + 1.4, '#c9d0d4')
    X.solar(FP((1355, 660), (1470, 610), (1482, 632), (1368, 688)), HN - .8); [box('paint', Fr(*F(x, y), -.39), -w / 2, w / 2, -2, 2, HN - .8, HN + h, '#b9c0c3') for x, y, w, h in ((1230, 730, 14, 1.6), (1290, 700, 8, 2.4), (1340, 690, 6, 3), (1510, 618, 9, 2.4), (1580, 590, 10, 2), (1630, 560, 12, 3))]
    # 유리 승강기 탑(서쪽 끝, 54m)
    f = Fr(*F(1172, 754), -.35); box('teal', f, -4, 4, -4, 4, 0, 53, '#dff0f0'); flat('glroof', Polygon([f(a, b)[[0, 2]] for a, b in ((-4, -4), (4, -4), (4, 4), (-4, 4))]), 53); [bar(f(a, b, 0), f(a, b, 53.3), .4, '#dfe6e8') for a in (-4, 4) for b in (-4, 4)]; [bar(f(-4, 4, y), f(4, 4, y), .18, '#dfe6e8') for y in range(5, 54, 6)]; [bar(f(-4, -4, y), f(4, -4, y), .18, '#dfe6e8') for y in range(5, 54, 6)]
def podium():
    P = fix(ML_C, MALL); face_(P, [('shop', 0, 6, '#ffffff'), ('teal', 6, HP, '#ffffff')], 4); L = LineString(P).length; fins(P, np.arange(2, L, 8.3), 6, HP, .45, .5, '#eef1f2')
    for i in range(26): s = RND.uniform(3, L - 9); y = 9 + int(RND.integers(0, 5)) * 5.; patch(P, s, s + 6, y, y + 2.2, .12, 'dark' if i % 2 else 'greyl')
    for p in (fix(ML_W, MALL),): face_(p, [('shop', 0, 6.5, '#ffffff'), ('gold2', 6.5, 30, '#ffffff'), ('teal', 30, HN, '#ffffff')], 12)
    inner = MALL.difference(unary_union([NB, EN.buffer(.1)])); flat('roof', inner.difference(DM.buffer(-1)), HP, '#c9b9a8'); walls('teal', unary_union([NB]), HP, HP + .1)
    Q = [p for p in P]; [both('clear', (a[0], HP, a[1]), (b[0], HP, b[1]), (b[0], HP + 1.2, b[1]), (a[0], HP + 1.2, a[1]), '#bcd3da') for a, b in zip(Q, Q[1:])]
    # 남쪽 얼굴: 유리 띠(35~48) · 금빛 살 · 은빛 판 · 처마
    S_ = fix(ML_S, MALL); L = LineString(S_).length; face_(S_, [('shop', 0, 5.8, '#ffffff'), ('gold2', 7, 30, '#ffffff'), ('teal', 30, HN + 1, '#ffffff')], 7); fins(S_, np.arange(4, L, 9), 30, HN, .4, .4, '#eef1f2'); prism(band(resample(S_, 7), 0, 3.4), 5.8, 7, '#d6dbdd', bot=True)
    for s0, s1, y0, y1 in ((L * .22, L * .62, 20, 30), (L * .5, L - 1, 9.5, 20), (4, L * .2, 8.5, 15)): patch(S_, s0, s1, y0, y1)
    w = on_curve(S_, 9.5, 0, .7); [text3(t, (lambda y: lambda u, v: w(u, v + y))(26.5 - i * 2.1), .95, .12, k=MB) for i, t in enumerate(('LOTTE WORLD MALL', 'LOTTE CINEMA', 'LOTTE DUTY FREE', 'LOTTE HI-MART', 'LOTTE CONCERT HALL'))]
def dome():
    O = FP((1343, 833), (1368, 808), (1400, 783), (1448, 748), (1500, 719), (1550, 702), (1597, 694), (1645, 698), (1687, 711), (1718, 733), (1740, 760), (1758, 790), (1773, 820), (1784, 845), (1793, 867), (1801, 888), (1801, 908), (1785, 922), (1753, 935), (1710, 952), (1667, 968), (1620, 987), (1580, 1002), (1540, 1014), (1508, 1023), (1500, 993), (1488, 965), (1473, 940), (1455, 916), (1433, 893), (1412, 872), (1387, 853), (1365, 842))
    O = np.array(O); n = 144; i0 = 24; PTS = np.array(resample(list(map(tuple, O)) + [tuple(O[0])], n=n)); LR = LineString(PTS); sS = LR.project(Point(O[i0])) / LR.length; cx, cz = F(1597, 852); rot = radians(-16); hole = lambda a, k=1.: (cx + (36.5 * k * cos(a) * cos(rot) - 28. * k * sin(a) * sin(rot)), cz + (36.5 * k * cos(a) * sin(rot) + 28. * k * sin(a) * cos(rot)))
    sE = LR.project(Point(O[16])) / LR.length; G, U = [], []; m = 15; sA = sE + (sS - sE) * .5; wA = (sS - sE) * .2      # 남쪽 아치 창 자리
    yb = []
    for i in range(n + 1):
        t = i / n; p = PTS[i]; a = atan2(-(p[0] - cx) * sin(rot) + (p[1] - cz) * cos(rot), (p[0] - cx) * cos(rot) + (p[1] - cz) * sin(rot)); a = atan2(sin(a) / 28. * 1., cos(a) / 36.5 * 1.); h = np.array(hole(a))
        if t >= sS: k = (t - sS) / (1 - sS); y0 = HP + 30 * max(0, sin(pi * k)) ** .55                       # 잔디광장 쪽 큰 아치
        else: y0 = HN - (HN - HP) * max(0, 1 - t / .05) if t < .05 else HN - (HN - HP) * max(0, 1 - (sS - t) / .06) if t > sS - .06 else HN; k = abs(t - sA) / wA; y0 += 15.5 * sqrt(max(0, 1 - k * k)) if k < 1 else 0
        yb.append(y0); g, u = [], []
        for j in range(m + 1):
            y = y0 + (HD - y0) * sin(pi / 2 * j / m); q = max(0, (y - 42) / (HD - 42)); q = 1 - sqrt(max(0, 1 - q ** 2.1)) if q < 1 else 1; x = p * (1 - q) + h * q; x = x + (x - np.array((cx, cz))) * .02 * sin(pi * q); g.append((x[0], y, x[1])); u.append((t * LR.length / 4, -(y - HP + q * 14) / 8))
        G.append(g); U.append(u)
    ccw = Polygon(PTS).exterior.is_ccw; sheet('slat', G, U, flip=not ccw)
    E = [A(*g[0]) for g in G]; [bar(a, b, .9, '#f4f5f4', h=1.1) for i, (a, b) in enumerate(zip(E, E[1:])) if i / n >= sS - .002 or abs((i + .5) / n - sA) < wA]
    # 큰 아치 안의 유리와 공연장 로비
    I = [i for i in range(n + 1) if i / n >= sS - 1e-6]
    for a, b in zip(I, I[1:]):
        p, q = [PTS[k] + (np.array((cx, cz)) - PTS[k]) / np.hypot(*(np.array((cx, cz)) - PTS[k])) * 2.5 for k in (a, b)]; ya, yb_ = yb[a] + .5, yb[b] + .5; v = [(p[0], HP, p[1]), (q[0], HP, q[1]), (q[0], yb_, q[1]), (p[0], ya, p[1])]; u0, u1 = a * LR.length / n, b * LR.length / n; uv = ((u0 / 9, -HP / 20), (u1 / 9, -HP / 20), (u1 / 9, -yb_ / 20), (u0 / 9, -ya / 20)); both('blueg', *v, '#ffffff', uv)
    J = [i for i in range(n + 1) if abs(i / n - sA) < wA * 1.05]
    for a, b in zip(J, J[1:]):
        p, q = [PTS[k] + (np.array((cx, cz)) - PTS[k]) / np.hypot(*(np.array((cx, cz)) - PTS[k])) * 5 for k in (a, b)]; both('whitep', (p[0], HN - 1, p[1]), (q[0], HN - 1, q[1]), (q[0], HN + 17, q[1]), (p[0], HN + 17, p[1])); m_ = [(p[0], HN + .2, p[1]), (q[0], HN + .2, q[1]), tuple(G[b][0]), tuple(G[a][0])]
        both('teal', (p[0] * .97 + PTS[a][0] * .03, HN, p[1] * .97 + PTS[a][1] * .03), (q[0] * .97 + PTS[b][0] * .03, HN, q[1] * .97 + PTS[b][1] * .03), (q[0] * .97 + PTS[b][0] * .03, HN + 7, q[1] * .97 + PTS[b][1] * .03), (p[0] * .97 + PTS[a][0] * .03, HN + 7, p[1] * .97 + PTS[a][1] * .03))
    flat('roof', Polygon([PTS[k] for k in J] + [tuple(PTS[k] + (np.array((cx, cz)) - PTS[k]) / np.hypot(*(np.array((cx, cz)) - PTS[k])) * 5.2) for k in J[::-1]]).buffer(0), HN + .1, '#dfe2e2')
    # 동쪽 어두운 살창
    K_ = [i for i in range(n + 1) if sE - .125 < i / n < sE - .03]; sheet('dark', [[tuple(A(*G[i][j]) + (A(G[i][j][0] - cx, 0, G[i][j][2] - cz) / 60)) for j in range(0, 8)] for i in K_], [[(i * .25, -j / 3) for j in range(8)] for i in K_], flip=not ccw)
    # 지붕: 가운데 둥근 옥상과 태양광, 트러스 고리
    T = np.linspace(0, 2 * pi, 49)[:-1]; rim = Polygon([hole(a) for a in T]); core = Polygon([hole(a, .86) for a in T]); walls('paint', rim, HD - 7, HD, '#aeb6ba', out=False); flat('roof', rim, HD - 7, '#7d8589'); walls('paint', core, HD - 7, HD - 3, '#d9dee0'); flat('roof', core, HD - 3, '#cfd4d5'); [bar((hole(a, .86)[0], HD - 3.6, hole(a, .86)[1]), (hole(a, 1)[0], HD - 1.6, hole(a, 1)[1]), .4, '#e9eced') for a in T]
    c2_ = core.buffer(-2); ax = A(cos(radians(-22)), sin(radians(-22))); d0 = np.array(F(1608, 850)); split = LineString([tuple(d0 + A(-ax[1], ax[0]) * 60), tuple(d0 - A(-ax[1], ax[0]) * 60)]).buffer(2.4); flat('solar', c2_.difference(split), HD - 2.3, uvf=lambda x, z: ((x * ax[0] + z * ax[1]) / 6, (-x * ax[1] + z * ax[0]) / 8)); walls('paint', c2_.difference(split), HD - 3, HD - 2.3, '#9aa2a6')
def ent():
    R = resample(ring(EN), n=120); L = LineString(R); N_ = 30; bw = L.length / N_; P = [L.interpolate(i * bw).coords[0] for i in range(N_)] + [L.interpolate(0).coords[0]]
    seg = lambda i: [L.interpolate(min(L.length, i * bw + k * bw / 4)).coords[0] for k in range(5)]; mid = [seg(i)[2] for i in range(N_)]; c = np.array(EN.centroid.coords[0]); nrm = [off([seg(i)[1], seg(i)[3]], 1)[0] for i in range(N_)]; nv = [np.array(nrm[i]) - np.array(seg(i)[1]) for i in range(N_)]
    Nn = [i for i in range(N_) if nv[i] @ A(-.33, -.94) > .955]; Sn = [i for i in range(N_) if nv[i] @ A(.33, .94) > .955]; En = [i for i in range(N_) if nv[i] @ A(.875, -.484) > .97][:1]; cen = lambda I: sorted(I, key=lambda i: LineString(seg(i)).centroid.distance(Point(np.mean([mid[k] for k in I], 0))))[:4]
    Nn, Sn = cen(Nn), cen(Sn); gl = {**{i: (0, 46) for i in Nn}, **{i: (0, 44) for i in Sn}}
    for i in range(N_):
        Q = seg(i); y = gl[i][1] if i in gl else 9.5; u = i * bw
        if i in En: face_(off(Q, -1.4), [('stair', 6, HE - 7, '#ffffff'), ('greyl', 0, 6, '#8b9197')], 2.3); y = HE - 7
        elif i in gl: q = off(Q, -1.8); [wall('teal', a, b, 6, y, '#dff2f0', u + k * 2.4) for k, (a, b) in enumerate(zip(q, q[1:]))]; [wall('shop', a, b, 0, 6, u0=u + k * 2.4) for k, (a, b) in enumerate(zip(q, q[1:]))]; [quad('recess', A(q[k][0], y, q[k][1]), A(q[k + 1][0], y, q[k + 1][1]), A(Q[k + 1][0], y, Q[k + 1][1]), A(Q[k][0], y, Q[k][1]), '#767d82') for k in range(4)]
        else: [wall('teal', a, b, 0, 9.5, '#cfe3e1', u + k * 2.4) for k, (a, b) in enumerate(zip(Q, Q[1:]))]
        while y < HE - .05:
            h = float(RND.choice([3.1, 4.2, 5.2, 6.4])); h = HE - y if HE - y - h < 2.4 else h; dk = RND.random() < .24; c_ = '#cdd0d6' if dk else ['#ffffff', '#f2f3f6', '#e8eaee'][int(RND.integers(0, 3))]; o = -.14 if dk else 0; q = off(Q, o) if o else Q
            for k, (a, b) in enumerate(zip(q, q[1:])): wall('entp', a, b, y + .22, y + h, c_, u + k * 2.4); wall('recess', a, b, y, y + .22, '#5d6369', u)
            y += h
        p = Q[0]; q = off(Q[:2], .2)[0]; bar((q[0], 0, q[1]), (q[0], HE, q[1]), .5, '#eceef0', h=.7)
    for I in (Nn, Sn):                                        # 유리벽 옆 세로 벽
        I = sorted(I, key=lambda i: (i - I[0] + N_ // 2) % N_); a, b = seg(I[0]), seg(I[-1]); y = gl[I[0]][1]; p, p2 = off(a, -1.8)[0], off(b, -1.8)[-1]; wall('recess', a[0], p, 0, y, '#9aa1a6'); wall('recess', p2, b[-1], 0, y, '#9aa1a6')
        ps = off(a, 1.6)[0], off(b, 1.6)[-1]; g = Polygon([a[1], b[3], off(b, 3.4)[3], off(a, 3.4)[1]]); prism(g, 6.2, 7.2, '#eef0f0', bot=True); w = on_wall(off(a, 3.4)[1], off(b, 3.4)[3], 6.38, .05); text3('LOTTE WORLD MALL', lambda u, v: w(u + .8, v), .62, .08); SLOTS.append(('emblem', lambda u, v, w=w: w(u - 5.3, v - .12), .85))
        s = L.project(Point(seg(I[1])[4])); RR = resample(ring(EN), n=120); cc = on_curve(RR, s, 62.5, .3); text3('LOTTE WORLD MALL', cc, 2.3, .5); SLOTS.append(('mark', lambda u, v, cc=cc: cc(u, v + 3.6), 7.))
        PL.append((I, seg))
    for i in En: a = seg(i); p, p2 = off(a, -3.8)[0], off(a, -3.8)[-1]; wall('recess', a[0], p, 0, HE, '#9aa1a6'); wall('recess', p2, a[-1], 0, HE, '#9aa1a6'); wall('recess', p, p2, 0, HE, '#7d858a')   # 동쪽 계단 홈의 옆·뒷벽
    flat('roof', EN.buffer(-3.2), HE - 2.2); R2 = EN.difference(EN.buffer(-3.2)); flat('paint', R2, HE, '#f0f2f2'); walls('paint', EN.buffer(-3.2), HE - 2.2, HE, '#c3c9cc', out=False)
    y = HE - 2.2; [X.solar(FP(*q), y) for q in (((1795, 490), (1880, 458), (1898, 515), (1812, 545)), ((1820, 553), (1900, 522), (1925, 572), (1842, 605)), ((1745, 545), (1795, 525), (1808, 580), (1762, 602)))]
    for x, z in ((1868, 642), (1890, 633), (1910, 625), (1932, 614), (1955, 604), (1882, 680), (1900, 672), (1922, 662), (1940, 655), (1965, 645), (1980, 638), (1952, 690), (1988, 672), (1992, 690), (1908, 712), (1830, 658)): X.cooler(*F(x, z), y, .95)
    box('paint', Fr(*F(1850, 727), -.35), -7, 7, -7, 7, y, y + 5, '#e9ecec'); box('paint', Fr(*F(2040, 620), 1.2), -10, 10, -3.5, 3.5, y, y + 4, '#e3e7e8'); [box('paint', Fr(*F(a, b), -.35), -4, 4, -2.5, 2.5, y, y + 2.4, '#8f979a') for a, b in ((1890, 770), (1925, 760), (1960, 745), (1985, 760), (2000, 725))]
    [bar((*F(1940 + k * 4, 440)[:1], y + 1, F(1940 + k * 4, 440)[1]), (*F(1985 + k * 4, 590)[:1], y + 1, F(1985 + k * 4, 590)[1]), .5, '#d9dedf') for k in range(6)]
PL, SLOTS = [], []
def link():                                                  # 콘서트홀 ↔ 시네마동 사이 유리 건물과 에비뉴엘 연결다리
    g = MALL.difference(unary_union([NB.buffer(.05), DM.buffer(-6), EN.buffer(.05)])); g = max(geoms(g.intersection(PG(LINK_E).buffer(2))), key=lambda q: q.area); r = ring(g); u = 0
    for a, b in zip(r, r[1:]):
        m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if dist(a, b) > .5 and not EN.buffer(.6).contains(m) and not NB.buffer(.6).contains(m): wall('shop', a, b, 0, 6, u0=u); wall('teal', a, b, 6, HN - 1, '#e6f4f3', u); u += dist(a, b)
    flat('roof', g, HN - 1, '#b3bdb4'); q = PG(FP((1698, 634), (1738, 616), (1800, 768), (1758, 786))); flat('glroof', q, HN + .8, '#9fb0bd'); walls('paint', q, HN - 1, HN + .8, '#c9d0d4')
    B = BRIDGE; f0, f1 = (np.array(B[0]) + B[3]) / 2, (np.array(B[1]) + B[2]) / 2; d = f1 - f0; l = np.hypot(*d); f = Fr(*((f0 + f1) / 2), atan2(d[1], d[0]))
    box('paint', f, -l / 2, l / 2, -4.6, 4.6, 15.8, 17, '#dfe4e6', 'nstb'); box('teal', f, -l / 2, l / 2, -4.4, 4.4, 17, 22, '#d9ecf0', 'ns'); box('paint', f, -l / 2, l / 2, -4.8, 4.8, 22, 23.2, '#eef1f2', 'nstb'); [bar(f(x, s * 4.5, 17), f(x, s * 4.5, 22), .25, '#eef1f2') for x in np.arange(-l / 2 + 3, l / 2, 4) for s in (-1, 1)]
    box('paint', f, -l / 2, l / 2, -3.6, 3.6, 9.6, 10.4, '#8d9599', 'nstb'); [both('clear', f(-l / 2, s * 3.5, 10.4), f(l / 2, s * 3.5, 10.4), f(l / 2, s * 3.5, 11.6), f(-l / 2, s * 3.5, 11.6), '#c9e0e6') for s in (-1, 1)]; [bar(f(x, s * 2, 15.8), f(x + 1.5, s * 3, 10.4), .12, '#4a5156') for x in (-6, 0, 6) for s in (-1, 1)]
def build(out): X.std(); PROP['recess'] = dict(rough=.8); walls('greyl', DM.buffer(-.4), 0, HN); north(); podium(); dome(); ent(); link(); save(f'{out}/mall.glb', '롯데월드몰_쇼핑몰동'); return SLOTS
if __name__ == '__main__': build(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/out')

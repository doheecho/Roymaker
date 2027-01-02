# 단지 땅(마당·옹벽·울타리·주차칸·나무)과 상가·교회·파출소·주차타워. build.py가 이어서 돌린다. 점은 sky px
_hd = open(os.path.join(HERE0, '../make_haengdang/build.py'), encoding='utf8').read(); exec(_hd[_hd.index('def ring(g):'):_hd.index('CY = [None]')])
SKEY = lambda p: next((k for k, v in LY_SITES.items() if any(g.buffer(2).contains(Point(p)) for g in v)), 'H'); LY_SITES = GR.SITES; ND = lambda x, y: P_(x, y)
def zone_mat(p, d):                                     # 옹벽 무늬: 로드뷰에서 본 자리마다
    x, y = P_(*p); k = SKEY(p)
    if k == 'A': return 'deckst' if x > 985 and y < 2112 else 'ivy' if y > 2150 and x > 900 else 'rbrick' if d < 3 else 'gblock'
    if k == 'H': return 'bblock' if R_D.line.distance(Point(p)) < 62 else 'gblock'
    return 'gblock'
FENCE = []
DSIDE = Polygon(DP((1380, 1380), (1500, 1470), (1560, 1552), (1700, 1590), (1800, 1620), (2500, 1500), (2500, 400), (1380, 700)))      # 대림2차·교회 쪽(현대와 GLB를 나눈다 — 게임은 모델 가운데까지의 거리로 불러온다)
def land(key):
    sites = LY_SITES['H' if key == 'D' else key]; S0 = unary_union(sites); skip = {'bldA', 'bldH', 'bldC', 'bldP'}
    for n, g, f, m in REG:
        if not S0.buffer(.5).contains(g.representative_point()): continue
        for g in geoms(g.intersection(DSIDE) if key == 'D' else g.difference(DSIDE), .3) if key in 'HD' else [g]: land1(key, n, g, f, m, skip)
def land1(key, n, g, f, m, skip):
        t = TX[m][1]
        for q_ in cells(g, 9):
            V, T = earcut(q_); h = f(V[:, 0], V[:, 1])
            for a, b, c in T:
                if (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b, c = c, b
                Q = [(X(V[i][0]), Y(h[i]), Z(V[i][1])) for i in (a, b, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q])
        for rg in [g.exterior, *g.interiors]:
            P = []; C = list(rg.coords)
            for a, b in zip(C, C[1:]): k = max(1, ceil(dist(a, b) / 3)); P += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(k)]
            P = np.array(P + [C[-1]]); A, B = P[:-1], P[1:]; L = np.hypot(*(B - A).T); ok = L > .03; A, B, L = A[ok], B[ok], L[ok]; N = np.c_[(B - A)[:, 1], -(B - A)[:, 0]] / L[:, None]; mid = (A + B) / 2
            N = np.where(shapely.intersects_xy(g.buffer(.01), *(mid + N * .08).T)[:, None], -N, N); e = .16; a2 = A + N * e + (mid - A) * .05; b2 = B + N * e + (mid - B) * .05
            out_ = ~shapely.contains_xy(SITE, *(mid + N * .3).T); ha, hb = f(*A.T), f(*B.T); oa, ob = gha(*a2.T), gha(*b2.T); ea, eb = outer(*A.T) + .45, outer(*B.T) + .45; oa = np.where(out_, outer(*a2.T) + .45, oa); ob = np.where(out_, outer(*b2.T) + .45, ob); run = 0
            for i in range(len(A)):
                w = L[i] / S; run += w; p, r_, n_ = A[i], B[i], N[i]; swap = n_[0] * (r_[1] - p[1]) - n_[1] * (r_[0] - p[0]) > 0
                def wall(mt, l0, l1, u0, u1, flip=False):
                    q = [(r_, l1, u1), (p, l0, u0)] if swap != flip else [(p, l0, u0), (r_, l1, u1)]
                    if flip: q0 = q; q = [((v[0] - n_[0] * 1.2, v[1] - n_[1] * 1.2), l, u + .25) for v, l, u in q]; quad('curb', V3(q[0][0], Y(q[0][2])), V3(q[1][0], Y(q[1][2])), V3(q0[1][0], Y(q[1][2])), V3(q0[0][0], Y(q[0][2])))
                    (a, al, au), (b, bl, bu) = q; t = TX[mt][1]; s0 = run / t[0]; s1 = (run + w) / t[0]; quad(mt, V3(a, Y(al)), V3(b, Y(bl)), V3(b, Y(bu)), V3(a, Y(au)), ((s0, -Y(al) / t[1]), (s1, -Y(bl) / t[1]), (s1, -Y(bu) / t[1]), (s0, -Y(au) / t[1])))
                if out_[i]:
                    rise = max(ea[i] - ha[i], eb[i] - hb[i])
                    if rise > .06: wall(zone_mat(p, rise) if rise > 1.2 else 'curb', ha[i] - .4, hb[i] - .4, max(ea[i], ha[i]) + .02, max(eb[i], hb[i]) + .02, True); rise > 1.6 and FENCE.append((key, tuple(p), tuple(r_), float(ea[i]), float(eb[i]), 1))
                    lo = (oa[i] - 1.1, ob[i] - 1.1)
                else: lo = (min(oa[i], ha[i]) - .3, min(ob[i], hb[i]) - .3)
                d = max(ha[i] - oa[i], hb[i] - ob[i])
                if d < .04: continue
                wall('curb' if d < 1.0 else zone_mat(p, d), lo[0], lo[1], ha[i], hb[i])
                if d > 1.5 and n not in skip and not FOOT.buffer(1).contains(Point(p)): FENCE.append((key, tuple(p - n_ * .35), tuple(r_ - n_ * .35), float(ha[i]), float(hb[i]), 0)); quad('curb', V3(p + n_ * .1, Y(ha[i]) + .12), V3(r_ + n_ * .1, Y(hb[i]) + .12), V3(r_ - n_ * .5, Y(hb[i]) + .12), V3(p - n_ * .5, Y(ha[i]) + .12)) if swap is False else quad('curb', V3(r_ + n_ * .1, Y(hb[i]) + .12), V3(p + n_ * .1, Y(ha[i]) + .12), V3(p - n_ * .5, Y(ha[i]) + .12), V3(r_ - n_ * .5, Y(hb[i]) + .12))
def fences(key):
    for k, a, b, ha, hb, up in FENCE:
        if k != key: continue
        x, y = P_(*a); m, h = ('mesh', 1.7) if key == 'A' and x < 905 else ('bfence', 1.1) if key == 'H' else ('wfence', 1.0) if key == 'D' else ('gfence', 1.2)
        t = TX[m][1]; w = dist(a, b) / S; u = (a[0] * .7 + a[1] * .7) / S; quad(m, V3(a, Y(ha)), V3(b, Y(hb)), V3(b, Y(hb) + h), V3(a, Y(ha) + h), ((u / t[0], 1), ((u + w) / t[0], 1), ((u + w) / t[0], 0), (u / t[0], 0)))
# ── 주차칸·차 ──
GATES = unary_union([g for n, g, f, m in reg if n == 'drive'])
def prow(a, b, p=.42, deep=5.0, pitch=2.45):            # a→b: 차 한가운데를 잇는 줄. 차는 줄과 직각으로 선다
    A, B = np.array(D(*a)), np.array(D(*b)); L = np.hypot(*(B - A)) / S; u = (B - A) / S / L; v = np.array((-u[1], u[0])); n = int(L / pitch); ang = atan2(v[1], v[0])
    for i in range(n + 1):
        c = A + u * i * pitch * S; q = [c + v * s * deep / 2 * S + u * e * .06 * S for s, e in ((-1, -1), (-1, 1), (1, 1), (1, -1))]
        if all(FOOT.distance(Point(t_)) > 1 for t_ in q): y = [YG(*t_) + .045 for t_ in q]; quad('paint', V3(q[0], y[0]), V3(q[1], y[1]), V3(q[2], y[2]), V3(q[3], y[3]), None, '#e9e9e4')
        if i < n and _q.random() < p:
            c = c + u * pitch / 2 * S
            if FOOT.distance(Point(c)) > 4 and GATES.distance(Point(c)) > 5 and SITE.contains(Point(c)): car(float(c[0]), float(c[1]), ang + (pi if _q.random() < .5 else 0))
ROWS = {'A': [((1022, 1705), (1004, 1865)), ((991, 1930), (963, 2085)), ((1042, 1790), (1030, 1900)), ((1014, 1990), (1008, 2060)), ((962, 2212), (1034, 2168)), ((985, 2143), (1030, 2140)), ((845, 2240), (815, 2195))],
 'H': [((1385, 1560), (1337, 1655)), ((1357, 1552), (1322, 1630)), ((1425, 1562), (1382, 1665)), ((1298, 1600), (1268, 1660)), ((1484, 1605), (1440, 1695)), ((1398, 1765), (1322, 1848)), ((1135, 1895), (1080, 1958)), ((1484, 1705), (1385, 1835)), ((1556, 1640), (1528, 1722)), ((1478, 1838), (1385, 1932)), ((1262, 1932), (1130, 1988)), ((1115, 1760), (1085, 1800)), ((1225, 1745), (1250, 1710)),
       ((1700, 1290), (1628, 1495)), ((1728, 1300), (1660, 1500)), ((1785, 1085), (1745, 1205)), ((1808, 1100), (1772, 1215)), ((1612, 1300), (1548, 1470)), ((1705, 1040), (1645, 1200)), ((1862, 775), (1775, 925)), ((1822, 845), (1760, 950))],
 'B': [((1660, 875), (1660, 965)), ((1702, 875), (1702, 935)), ((1652, 702), (1735, 700)), ((1645, 797), (1738, 797)), ((1795, 675), (1855, 648)), ((1900, 632), (1950, 610)), ((2030, 590), (2092, 560)), ((1990, 540), (2040, 500))]}
# ── 나무 ── 9m 간격, 창·길을 가리지 않게
TPT = []
def scatter(g, n, kinds=('round', 'round', 'ginkgo', 'pine', 'maple'), gap=14.5, sc=(.8, 1.15), off=5):
    g = g.difference(NOT); k = 0
    for _ in range(n * 30):
        if g.is_empty or k >= n: break
        b = g.bounds; p = (_q.uniform(b[0], b[2]), _q.uniform(b[1], b[3]))
        if g.contains(Point(p)) and all(dist(p, q) > gap for q in TPT): TPT.append(p); tree(*p, _q.choice(kinds), _q.uniform(*sc)); k += 1
    return k
bush_ = lambda p, r=None: bush(*p, r or _q.uniform(.6, .95))
NOT = unary_union([FOOT.buffer(7), GATES.buffer(3)] + [g.buffer(1.5) for n, g, f, m in reg if n in ('lot', 'play', 'plaza', 'drive') or n.startswith('bld')])
def hedge(a, b, h=.9): P = along(L_(a, b), 1.6 * S); [blob(X(p[0]), YG(*p) + h * .45, Z(p[1]), .95, h * .62, .8, _q.choice(['#4f7a38', '#5f8a3c', '#57823a'])) for p in P]
def slab(P, y0, y1, m='paint', col='#e8e6e0', roof='conc'): return mass(Polygon(DP(*P)), m, y0, y1, roof, .5, '#d6d3cb')
def booth(x, y, ang, rc='#4f6f84', s=1.0): f = Fr(*D(x, y), ang); g = YG(*D(x, y)); box3('paint', f, -1.3 * s, 1.3 * s, -1.1 * s, 1.1 * s, g - .6, g + 2.5, '#eceae4', 'nsew'); [box3('paint', f, -1.0 * s, 1.0 * s, b_ - .03, b_ + .03, g + 1, g + 2.1, '#3a4c55', 'ns') for b_ in (-1.1 * s, 1.1 * s)]; box3('paint', f, -1.6 * s, 1.6 * s, -1.4 * s, 1.4 * s, g + 2.5, g + 2.72, rc, 'nsewtb')
def pav(x, y, ang, w=3, d=3, rc='#3f7f68'):              # 기와지붕 정자·경로당 지붕
    f = Fr(*D(x, y), ang); g = YG(*D(x, y)); [cyl('paint', f(a, b, 0)[0], f(a, b, 0)[2], g - .2, g + 2.6, .1, n=6, col='#8a5a44', cap=False) for a in (-w + .3, w - .3) for b in (-d + .3, d - .3)]; box3('paint', f, -w + .1, w - .1, -d + .1, d - .1, g - .2, g + .35, '#a98a6a', 'nsewt'); roof4(f, w + .7, d + .7, g + 2.6, 1.5, rc)
def roof4(f, w, d, y, h, rc):
    k = max(0, w - d); R_ = [(-k, 0), (k, 0)]; C_ = [(-w, d), (w, d), (w, -d), (-w, -d)]
    for (a, b, q, r_) in ((0, 1, R_[1], R_[0]), (2, 3, R_[0], R_[1])): quad('paint', f(*C_[a], y), f(*C_[b], y), f(*q, y + h), f(*r_, y + h), None, rc)
    for (a, b, q) in ((1, 2, R_[1]), (3, 0, R_[0])): tri('paint', f(*C_[a], y), f(*C_[b], y), f(*q, y + h), ((0, 0),) * 3, rc)
    box3('paint', f, -w, w, -d, d, y - .18, y, '#dfe3df', 'nsewb')
def barrier(x, y, ang, L=4.2): f = Fr(*D(x, y), ang); g = YG(*D(x, y)); box3('paint', f, -.25, .25, -.2, .2, g - .2, g + 1.1, '#e8a02c', 'nsewt'); bar('paint', f(0, 0, g + .95), f(0, L, g + .95), .07, '#f2f2f0'); [bar('paint', f(0, k, g + .95), f(0, k + .4, g + .95), .09, '#d8433a') for k in np.arange(.8, L - .3, 1.1)]
def wsg(k, part, w, c, y, h, o=.1, wd=None): v = btex.SG[k]; wd = wd or h * v[0] / v[1]; sgn(k, part, w.P(c, o, y), w.n, wd, h)
def face_to(W_, x, y): c = D(x, y); return max(W_, key=lambda w: w.L * max(0, float(np.dot(w.n, np.array((X(c[0]), Z(c[1]))) - w.P(w.L / 2, 0, 0)[::2])) / (1e-6 + np.hypot(*(np.array((X(c[0]), Z(c[1]))) - w.P(w.L / 2, 0, 0)[::2])))))
# ══ 1. 응봉동 신동아 ══
if 'land' in WHAT:
    land('A'); fences('A'); [prow(*r_) for r_ in ROWS['A']]
    _sd = min(('left', 'right'), key=lambda v: R_59.line.parallel_offset(8, v).distance(Point(D(980, 1950))))
    w_ = [q for q in along(substring(R_59.line, .22, .46, normalized=True).parallel_offset(R_59.hw + .12, _sd), 11)]      # 주차장 옹벽의 창(지하층)
    for a, b in zip(w_, w_[1:]):
        c = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if unary_union(LY_SITES['A']).distance(Point(c)) > 1.5: continue
        u = np.array(b) - a; u = u / np.hypot(*u); k = 1.25 * S; w = Wall(tuple(np.array(c) - u * k), tuple(np.array(c) + u * k)); w = w if np.dot(w.n, np.array((X(R_59.line.interpolate(R_59.line.project(Point(c))).x), Z(R_59.line.interpolate(R_59.line.project(Point(c))).y))) - w.P(w.L / 2, 0, 0)[::2]) > 0 else Wall(tuple(np.array(c) + u * k), tuple(np.array(c) - u * k))
        lo, hi_ = Y(float(outer(*c)[0])), Y(float(GR.AD(np.array([c[0]]), np.array([c[1]]))[0]))
        [w.pic('swin', 0, w.L, .1, y, y + 1.5) for y in (hi_ - 2.5, hi_ - 5.4) if y > lo + 2.2]
    x, z = X(D(916, 1901)[0]), Z(D(916, 1901)[1]); g = YG(*D(916, 1901))      # 옛 보일러 굴뚝
    for i in range(8): cyl('paint', x, z, g - 1 + i * 6, g + 5 + i * 6, 1.5 - i * .05, 1.45 - i * .05, 12, '#c8503f' if i in (5, 7) else '#eeece6', i == 7)
    pav(1076, 1722, .5, 3.6, 3.0); slide(*D(890, 2205), .5); swing(*D(925, 2178), .5); booth(1066, 2160, .4); barrier(1073, 2150, -.5)
    f = Fr(*D(1118, 2168), .55); g = YG(*D(1118, 2168)); [blob(*f(a, b, g + .5), s * 1.3, s, s, c) for a, b, s, c in ((-1.8, 0, .8, '#77746e'), (0, 0, 1.15, '#6b6862'), (1.9, .1, .75, '#827f78'))]; n9 = np.array((sin(.55), cos(.55))); sgn('Astone', '신동아 입구', (*[f(0, 1.15, g + .35)[i] for i in (0, 1, 2)],), n9, 2.7, 1.1)
    f = Fr(*D(1084, 2122), 1.2); g = YG(*D(1084, 2122)); box3('paint', f, -.5, .5, -.08, .08, g - .3, g + 3.4, '#2f62b8', 'nsewt'); sgn('Agate', '신동아 입구', f(0, .1, g + .4), np.array((sin(1.2), cos(1.2))), .95, 2.9)
    SA = [g for n, g, f, m in REG if n == 'free' and unary_union(LY_SITES['A']).contains(g.representative_point())]; print('나무 A', sum(scatter(g, 34) for g in SA))
    [lamp(*D(x, y)) for x, y in ((1032, 1750), (1018, 1880), (1008, 1975), (875, 2165), (1000, 2160))]
    outc('land_A', 'SindongaA_Land', 930, 2000)
if 'shops' in WHAT:
    P = list(GR.SANGA_A.exterior.coords)[:-1]; y0, y1 = Y(-13.2), Y(-2); W_ = mass(GR.SANGA_A, 'paint', y0 - 1, y1, 'asphalt', .9, '#8a5f50')
    for w in W_: w.face('rbrick', 0, w.L, .03, y0 + 3.0, y1 + .9); w.face('paint', 0, w.L, .035, y0 + 2.75, y0 + 3.05, None, '#cfc4b4')
    fa = face_to(W_, 1060, 2160); n = max(2, int(fa.L / 4.2)); [fa.pic('store', fa.L / n * i + .15, fa.L / n * (i + 1) - .15, .06, y0, y0 + 2.7) for i in range(n)]; [fa.pic('swin', fa.L / n * i + .5, fa.L / n * (i + 1) - .5, .06, y0 + 3.9, y0 + 5.3) for i in range(n)]
    fb = face_to(W_, 1100, 2095); [fb.pic('swin', s, s + 2.2, .06, y0 + 3.9, y0 + 5.3) for s in np.arange(.8, max(1, fb.L - 2.4), 3)]
    wsg('zion', '시온성교회·신동아 상가', fa, fa.L * .5, y1 - .55, 1.35); wsg('zion', '시온성교회·신동아 상가', fb, fb.L / 2, y1 - .5, 1.0, .1, min(5.2, fb.L * .9)); [wsg(k, '시온성교회·신동아 상가', fa, fa.L * c, y0 + 2.72, .62) for k, c in (('ashop1', .18), ('ashop2', .5), ('ashop3', .82))]
    c9 = D(1012, 2106); [bar('paint', (X(c9[0]), y1 + .5, Z(c9[1])), (X(c9[0]), y1 + 5, Z(c9[1])), .14, '#e9ebec'), bar('paint', (X(c9[0]) - .9, y1 + 3.9, Z(c9[1])), (X(c9[0]) + .9, y1 + 3.9, Z(c9[1])), .14, '#e9ebec')]
    outc('sangaA', 'SindongaA_Shops', 1008, 2104)
    g9 = Polygon(DP((1062, 2158), (1084, 2155), (1104, 2184), (1092, 2194), (1068, 2180))); lo = min(float(gha(*p)[0]) for p in g9.exterior.coords); y0 = Y(lo); W_ = mass(g9, 'paint', y0 - 1.5, y0 + 9.6, 'roofA', .8, '#cfc5bb')
    for w in W_: w.face('paint', 0, w.L, .02, y0 - 1.5, y0 + 10.4, None, '#d3c9c0'); w.face('paint', 0, w.L, .035, y0 - 1.5, y0 + 2.6, None, '#eceae6'); [w.pic('swin', w.L * q - .85, w.L * q + .85, .06, y0 + j * 3.1 + 1.2, y0 + j * 3.1 + 2.5) for q in ((.28, .72) if w.L > 6 else (.5,)) for j in (0, 1, 2) if w.L > 2.6]
    w = face_to(W_, 1130, 2200); w.pic('store', .4, min(w.L - .3, 4.6), .08, y0, y0 + 2.6); w.box('paint', .2, min(w.L - .1, 4.8), 0, 1.4, y0 + 2.7, y0 + 3.5, '#2a56a8', 'frltb'); wsg('police', '응봉파출소', w, min(w.L / 2, 2.5), y0 + 2.75, .7, 1.45)
    outc('police', 'EungbongPolice', 1084, 2174)
# ══ 2. 금호현대 · 대림2차 ══
if 'land' in WHAT:
    land('H'); fences('H'); [prow(*r_) for r_ in ROWS['H'][:13]]
    W_ = mass(GR.CARE, 'paint', Y(.5) - 1, Y(1.5) + 3.4, 'roofA', .6, '#e9e6de'); [w.pic('swin', w.L / 2 - 1.2, w.L / 2 + 1.2, .05, Y(1.5) + 1, Y(1.5) + 2.5) for w in W_ if w.L > 4]; W_ = mass(GR.MGR, 'paint', Y(-6) - 1, Y(-2) + 3.6, 'roofH', .5, '#f2f1ec'); [w.pic('swin', w.L / 2 - 1, w.L / 2 + 1, .05, Y(-2) + 1, Y(-2) + 2.4) for w in W_ if w.L > 3]
    slide(*D(1232, 1862), .4); swing(*D(1268, 1872), -.4); booth(1350, 1662, 1.1, '#8a8378'); booth(1102, 1806, .8, '#8a8378'); booth(1092, 1984, .3, '#8a8378')
    SH = [g for n, g, f, m in REG if n == 'free' and unary_union(LY_SITES['H']).contains(g.representative_point())]; print('나무 H', sum(scatter(g.difference(DSIDE), 50) for g in SH))
    [lamp(*D(x, y)) for x, y in ((1345, 1555), (1300, 1660), (1450, 1640), (1230, 1760), (1400, 1790), (1160, 1900), (1510, 1700), (1420, 1860), (1290, 1960))]
    for a, b in (((1205, 2066), (1310, 1997)),): hedge((1190, 2058), (1180, 2046))
    outc('land_H', 'Hyundai_Land', 1330, 1750)
    land('D'); fences('D'); [prow(*r_) for r_ in ROWS['H'][13:]]; slide(*D(1622, 1560), 1.1); slide(*D(1940, 795), .9)
    f = Fr(*D(1968, 802), 1.0); g = YG(*D(1988, 815)); c = D(1972, 812); f = Fr(*c, 1.0); g = Y(float(outer(*D(1998, 812))[0])) + .5; box3('rbrick', f, -1.9, 1.9, -1.5, 1.5, g - 1, g + 1.0, None, 'nsew'); box3('paint', f, -1.9, 1.9, -1.5, 1.5, g + 1, g + 2.4, '#3a4c55', 'nsew'); box3('paint', f, -2.1, 2.1, -1.7, 1.7, g + 2.3, g + 2.7, '#eceae4', 'nsewb'); roof4(f, 2.6, 2.2, g + 2.75, 1.3, '#2f5f9a')
    SH = [g for n, g, f, m in REG if n == 'free' and unary_union(LY_SITES['H']).contains(g.representative_point())]; gd = [g for n, g, f, m in REG if n == 'garden']; print('나무 D', sum(scatter(g.intersection(DSIDE), 24) for g in SH) + sum(scatter(g, 12, ('pine', 'round', 'maple')) for g in gd))
    [lamp(*D(x, y)) for x, y in ((1710, 1250), (1650, 1430), (1640, 1290), (1790, 1060), (1860, 940), (1800, 870))]; outc('land_D', 'Daerim_Land', 1775, 1120)
if 'shops' in WHAT:
    y0 = Y(-19.6); FHs = 3.3; W_ = mass(GR.SANGA_H, 'paint', y0 - 1, y0 + FHs * 4, 'roofH', 1.0, '#d9d2c4'); [w.face('paint', 0, w.L, .02, y0 - 1, y0 + FHs * 4 + 1, None, '#d6cdbd') for w in W_]
    fr_ = [w for w in W_ if w.L > 12 and np.dot(w.n, np.array((X(D(1300, 2120)[0]), Z(D(1300, 2120)[1]))) - w.P(w.L / 2, 0, 0)[::2]) > 0]; fr_.sort(key=lambda w: w.P(0, 0, 0)[0]); wl, wr = fr_[0], fr_[-1]; part = '현대종합상가'
    for w, seed in ((wl, 1), (wr, 2)):
        n = max(3, int(w.L / 4.4)); z_ = w.L / n
        for i in range(n):
            w.pic('store', z_ * i + .2, z_ * (i + 1) - .2, .06, y0, y0 + 2.6)
            for j in (1, 2, 3): w.pic('swin', z_ * (i + .5) - 1.15, z_ * (i + .5) + 1.15, .06, y0 + FHs * j + .75, y0 + FHs * j + 2.35)
        w.box('paint', 0, w.L, 0, .9, y0 + 2.62, y0 + 2.75, '#8a8378', 'frltb')
    core = Wall(tuple(np.array((wl.P(wl.L, 0, 0)[0] * S + OX, wl.P(wl.L, 0, 0)[2] * S + OZ))), tuple(np.array((wr.P(0, 0, 0)[0] * S + OX, wr.P(0, 0, 0)[2] * S + OZ)))) if dist(wl.P(wl.L, 0, 0), wr.P(0, 0, 0)) > .5 else None
    t9 = 7.0; s0 = .2; w = wr; w.box('paint', s0, s0 + t9, 0, .7, y0 + 2.6, y0 + FHs * 4 + 2.6, '#d2c8b8', 'frltk'); [w.face('paint', s0 + .5, s0 + t9 - .5, .73, y0 + FHs * j + 1.9, y0 + FHs * j + 2.5, None, '#3a4448') for j in (2, 3)]; [w.face('paint', s0 + .2, s0 + t9 - .2, .74, y0 + 3.7 + k * .28, y0 + 3.85 + k * .28, None, '#6b5f52') for k in range(5)]; w.box('paint', s0 - .3, s0 + t9 + .3, 0, 2.2, y0 + 2.55, y0 + 3.45, '#d9d6cc', 'frltb')
    wsg('hsg', part, w, s0 + t9 / 2, y0 + FHs * 4 + .9, .95, .76); wsg('hsg2', part, w, s0 + t9 / 2, y0 + 2.7, .62, 2.26); wsg('inc', part, w, s0 + t9 / 2, y0 + FHs * 3 + 1.05, .7, .76); wsg('inte', part, w, s0 + t9 / 2, y0 + FHs * 3 + .45, .45, .76); wsg('sauna', part, w, s0 + t9 / 2, y0 + FHs * 2 + .2, .85, .76); wsg('cu', part, w, s0 + t9 / 2, y0 + FHs * 2 + 1.2, .5, .76)
    L = w.L; rest = L - s0 - t9; at9 = lambda q: s0 + t9 + rest * q; wsg('sdfc', part, w, at9(.42), y0 + FHs * 4 - .45, 1.35); wsg('kkum', part, w, at9(.3), y0 + FHs * 3 - .25, .8); wsg('root', part, w, at9(.3), y0 + FHs * 2 - .3, .72); wsg('cu', part, w, at9(.75), y0 + FHs * 2 - .25, .45); wsg('papa', part, w, at9(.13), y0 + 2.7, .8, .95); wsg('hair', part, w, at9(.36), y0 + 2.75, .7, .95); wsg('mega', part, w, at9(.64), y0 + 2.68, 1.05, .95); wsg('smg', part, w, at9(.9), y0 + 2.7, .9, .95)
    w.box('paint', at9(.5), at9(.78), .9, 1.6, y0 + 2.2, y0 + 2.7, '#f7d417', 'frltb'); w = wl; L = w.L
    wsg('prism', part, w, L * .7, y0 + FHs * 4 - .5, .85); wsg('eng', part, w, L * .72, y0 + FHs * 3 - .3, .62); wsg('yeong', part, w, L * .38, y0 + FHs * 3 + .8, 1.5, .09); wsg('suhak', part, w, L * .62, y0 + FHs * 2 + .8, 1.5, .09); wsg('top', part, w, L * .36, y0 + 2.68, .95, .95); wsg('donga', part, w, L * .8, y0 + 2.7, .85, .95); wsg('hall', part, w, L * .1 + 1.2, y0 + 2.7, .75, .95, 3.6)
    for i in range(6): a, b = D(1236 + i * .8, 2107 + i * 1.1), D(1296 + i * .8, 2070 + i * 1.1); yy = y0 - i * .16; q = Wall(a, b); q = q if np.dot(q.n, (0, 1)) > 0 else Wall(b, a); q.box('conc', 0, q.L, -.6, .0, yy - 1, yy, None, 'frlt')
    for x, y in ((1240, 2098), (1326, 2045)): f = Fr(*D(x, y), .55); g = YG(*D(x, y)); box3('conc', f, -2.0, 2.0, -.6, .6, g - .3, g + 1.0, None, 'nsewt'); [bush(D(x, y)[0] + e, D(x, y)[1] - e * .6, .55) for e in (-2, 0, 2)]
    f = Fr(*D(1225, 2092), .55); g = YG(*D(1225, 2092)); cyl('paint', f(0, 0, 0)[0], f(0, 0, 0)[2], g, g + 2.5, .06, n=5, col='#3a3d40'); roof4(f, 1.9, 1.9, g + 2.5, .55, '#2f6a58')
    outc('sangaH', 'HyundaiShops', 1265, 2042)
    c9 = CHURCH = GR.CHURCH; y0 = Y(-22.6); W_ = mass(c9, 'paint', y0 - 1, y0 + 8.2, 'roofA', 0); part = '천성교회'
    for w in W_: w.face('hex', 0, w.L, .05, y0 - 1.5, y0 + 2.9); w.face('rubst', 0, w.L, .04, y0 + 2.9, y0 + 7.4); w.face('paint', 0, w.L, .04, y0 + 7.4, y0 + 10.2, None, '#eef0f1'); w.back('paint', 0, w.L, -.25, y0 + 8.2, y0 + 10.2, '#dfe2e4'); w.top('paint', 0, w.L, -.25, .04, y0 + 10.2, '#e3e6e8'); w.L > 12 and [w.pic('swin', w.L * .62 + i * 1.5, w.L * .62 + i * 1.5 + 1.1, .08, y0 + 4.2, y0 + 5.7) for i in range(3)]
    up = Polygon(DP((1932, 716), (1966, 696), (2016, 716), (2004, 766), (1990, 764))); W2 = mass(up, 'grayp', y0 + 8.2, y0 + 23, 'roofA', .9, '#8f9aa4')
    for w in W2:
        if w.L > 9: [w.pic('swin', w.L * (.18 + .2 * i), w.L * (.18 + .2 * i) + 2.2, .06, y0 + 11 + 3.4 * j, y0 + 12.7 + 3.4 * j) for i in (0, 1) for j in (0, 1, 2)]; w.face('paint', w.L * .66, w.L * .94, .07, y0 + 9, y0 + 22, None, '#6f8fa8'); [w.face('paint', w.L * .66, w.L * .94, .09, y0 + 9 + k * 1.3, y0 + 9.12 + k * 1.3, None, '#dfe5e9') for k in range(11)]
    w = W2[0]; w = min(W2, key=lambda w: w.P(w.L / 2, 0, 0)[0]); w.face('rbrick', 0, min(w.L, 3.4), .08, y0 + 8.2, y0 + 25)
    fa = face_to(W_, 2040, 800); wsg('chun', part, fa, fa.L * .5, y0 + 8.1, 1.25)
    tx, tz = D(2072, 682); f = Fr(tx, tz, .5)          # 막돌 종탑 + 흰 철골
    for a, r0, r1, y_, h_ in ((0, 4.0, 3.2, -1, 6), (-.6, 2.6, 2.0, 5, 4.6), (-.9, 1.9, 1.5, 9.6, 3.2)):
        C_ = [f(a - r0, r0 * .8, 0), f(a + r0, r0 * .8, 0), f(a + r0, -r0 * .8, 0), f(a - r0, -r0 * .8, 0)]; C2 = [f(a - r1, r1 * .8, 0), f(a + r1, r1 * .8, 0), f(a + r1, -r1 * .8, 0), f(a - r1, -r1 * .8, 0)]
        for i in range(4): p, q = C_[i], C_[(i + 1) % 4]; p2, q2 = C2[i], C2[(i + 1) % 4]; quad('rubst', (p[0], y0 + y_, p[2]), (q[0], y0 + y_, q[2]), (q2[0], y0 + y_ + h_, q2[2]), (p2[0], y0 + y_ + h_, p2[2]))
        quad('conc', *[(p[0], y0 + y_ + h_, p[2]) for p in C2])
    for a in (-1.1, 1.1):
        for b in (-1.1, 1.1): bar('paint', f(a + 2.2, b, y0 - 1), f(a + 2.2, b, y0 + 24), .22, '#f1f3f3')
    for j in range(8): y_ = y0 + 2 + j * 2.9; [bar('paint', f(1.1, b, y_), f(3.3, -b, y_ + 2.9), .1, '#eef0f0') for b in (-1.1, 1.1)]; [bar('paint', f(1.1, b, y_), f(3.3, b, y_), .1, '#eef0f0') for b in (-1.1, 1.1)]
    bar('paint', f(2.2, 0, y0 + 24), f(2.2, 0, y0 + 31), .2, '#f4f5f5'); bar('paint', f(.7, 0, y0 + 28.4), f(3.7, 0, y0 + 28.4), .2, '#f4f5f5')
    A_, B_ = D(2068, 686), D(2018, 722); n = 9          # 종탑에서 본당으로 건너가는 흰 격자 지붕틀
    for i in range(n + 1):
        p = np.array(A_) + (np.array(B_) - A_) * i / n; v = np.array((.45, .9)) * 4.2
        for s in (-1, 0, 1): q = p + v * s * S * .8; yy = y0 + 16 - i * .35; i < n and [bar('paint', V3(q, yy + e), V3(q + (np.array(B_) - A_) / n, yy - .35 + e), .11, '#f4f5f5') for e in (0, 1.1)]; bar('paint', V3(q, yy), V3(q, yy + 1.1), .08, '#f4f5f5')
        [bar('paint', V3(p - v * S * .8, y0 + 16 - i * .35 + e), V3(p + v * S * .8, y0 + 16 - i * .35 + e), .09, '#f4f5f5') for e in (0, 1.1)]
    outc('church', 'ChunsungChurch', 1996, 730)
# ══ 3. 행당동 신동아 ══
if 'land' in WHAT:
    land('B'); fences('B'); [prow(*r_) for r_ in ROWS['B']]; slide(*D(1690, 612), .2); swing(*D(1722, 608), .1); booth(2140, 588, .5); barrier(2132, 552, 1.1); booth(1738, 852, .9); pav(1592, 620, .3, 2.6, 2.6)
    yt = Y(hp(outer, 1803, 533)) + .2; W_, P = ring(GR.TOWERP)      # 주차타워: 골판 난간 2단 + 옥상 주차장
    for w in W_:
        for j in range(3): w.face('corrug', 0, w.L, .05, yt + j * 2.9 + (-.6 if j == 0 else 0), yt + j * 2.9 + 1.15); w.back('corrug', 0, w.L, -.05, yt + j * 2.9, yt + j * 2.9 + 1.15)
        [w.box('paint', s, s + .3, -.3, 0, yt - 1, yt + 6.9, '#e6e8e8', 'frlk') for s in np.arange(0, w.L, 6)]; w.face('paint', 0, w.L, -.9, yt - 1, yt + 5.8, None, '#4a4c4e')
    for j in (1, 2): flat_('conc', GR.TOWERP, yt + j * 2.9 + .05); flat_('paint', GR.TOWERP, yt + j * 2.9 - .2, '#8f9294')
    w = face_to(W_, 1850, 480); w.face('paint', 2, 8, .09, yt, yt + 2.6, None, '#2b2d30'); wsg('bpark', '행당 신동아 주차장', w, 5, yt + 2.95, .85, .12)
    for i in range(8): p = D(1830 + 15 * i, 556 - 7.6 * i); kit.YG, _o = (lambda a, b: yt + 5.85), kit.YG; car(*p, radians(62)); kit.YG = _o
    f = Fr(*D(2150, 590), .35); g = YG(*D(2150, 590)); box3('gblock', f, -2.4, 2.4, -.3, .3, g - .5, g + 1.6, None, 'nsewt'); sgn('bgate', '행당 신동아 입구', f(0, .33, g + .5), np.array((sin(.35), cos(.35))), 4.2, .8)
    SB = [g for n, g, f, m in REG if n == 'free' and unary_union(LY_SITES['B']).contains(g.representative_point())]; print('나무 B', sum(scatter(g, 40) for g in SB)); [lamp(*D(x, y)) for x, y in ((1680, 720), (1640, 790), (1680, 950), (1850, 670), (2050, 600), (2085, 420))]
    outc('land_B', 'SindongaB_Land', 1830, 680)

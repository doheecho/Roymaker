# 에비뉴엘동: 꺾인 금속판 외벽 두 날개 + 가운데 유리벽, 위쪽 비늘판 띠(간판), 옥상 정원
from layout import *
import mtex as X
T0, T1, T2, T3 = 7., 49., 61.5, 46.
STRIP = PG(AV_IN + AV_IN2[::-1]); BODY = unary_union([AVENUEL, STRIP.buffer(.05)]).buffer(0); BODY = max(geoms(BODY), key=lambda g: g.area)
ATR = PG(FP((560, 1000), (668, 1046), (846, 1130), (880, 1116), (950, 1158), (935, 1214), (860, 1203), (832, 1192), (652, 1135), (560, 1110))).intersection(BODY)
_p = sorted(geoms(BODY.difference(ATR)), key=lambda g: -g.area)[:2]; NW, SW = sorted(_p, key=lambda g: g.centroid.y)
rev = lambda P: P[::-1]
PN = rev(AV_N); PE = rev(AV_E[:3]); PS = rev(AV_S); PF = rev(rev(AV_F)[1:]) if False else AV_F[:3]                 # 밖에서 보아 왼→오른쪽: 북벽 동→서, 서남벽 남→북? 아래 fix가 맞춘다
def fix(P):                                                 # 몸통 밖에서 보아 왼→오른쪽이 되게
    a, b = np.array(P[len(P) // 2 - 1]), np.array(P[len(P) // 2]); d = b - a; m = (a + b) / 2 + A(-d[1], d[0]) / np.hypot(*d) * .5; return P[::-1] if BODY.contains(Point(m)) else P
def lower():
    for P in (AV_N, AV_S): X.facets(resample(fix(P), 2.5), T0, T1)
    X.facets(resample(fix(AV_E[:3]), 2.5), T0, T1, 4.9)
    for P in (AV_N, AV_S, AV_E[:3]):                          # 1층: 그물판 + 진열창
        P = fix(P); L = LineString(P); u = 0
        for a, b in zip(resample(P, 4.4), resample(P, 4.4)[1:]): wall('hexm', a, b, 0, T0, u0=u); u += dist(a, b)
        n = int(L.length // 17)
        for i in range(n): s = L.length * (i + .5) / n; Q = resample([L.interpolate(s + k).coords[0] for k in (-4.5, -1.5, 1.5, 4.5)], 3); Q = off(Q, .16); u = (i % 4) * 6; [wall('shop', a, b, .2, 5.4, u0=u + 2.9 * k) for k, (a, b) in enumerate(zip(Q, Q[1:]))]; [bar((p[0], .1, p[1]), (p[0], 5.5, p[1]), .16, '#b9ad94') for p in (Q[0], Q[-1])]; bar((Q[0][0], 5.5, Q[0][1]), (Q[-1][0], 5.5, Q[-1][1]), .2, '#b9ad94')
def upper():
    for P, c0, c1 in ((AV_N, 5, 0), (AV_S, 5, 0)):           # 물러난 비늘판 띠(두께 5m)
        P = fix(P); L = LineString(P); at = L.project(Point(AV_AT[0] if P[0] in AV_N or P[-1] in AV_N else AV_AT[-1])); s0, s1 = (c0, L.length) if at < L.length / 2 else (0, L.length - c0); Q = [L.interpolate(s).coords[0] for s in np.arange(s0, s1 + .01, (s1 - s0) / round((s1 - s0) / 3))]
        g = band(Q, -3, -8); walls('shingle', g, T1 - .5, T2); flat('roof', g, T2, '#dfe3e5'); BAND.append((Q, -3))
    a, b = AV_F[0], AV_F[1]; c = AV_F[2]; d = np.array(c) - np.array(b); d /= np.hypot(*d); n = A(-d[1], d[0]); n = n if BODY.contains(Point(*(np.array(b) + d * 9 + n * 4))) else -n; p = np.array(AV_F[0]) + d * 1.5; q = p + d * 36; g = Polygon([p + n * 2, q + n * 2, q + n * 7, p + n * 7]); walls('shingle', g, T3, T2); flat('roof', g, T2, '#dfe3e5'); BAND.append(((p + n * 2, q + n * 2), 0))
BAND = []
def atrium():
    P = fix(AV_AT); u = 0
    for a, b in zip(resample(P, 3), resample(P, 3)[1:]): wall('blueg', a, b, 0, T3 + 1, u0=u); u += dist(a, b)
    Q = resample(P, 3); [bar((a[0], T3 + 1.1, a[1]), (b[0], T3 + 1.1, b[1]), .7, '#dfe3e6', h=1.) for a, b in zip(Q, Q[1:])]
    for g in (NW, SW):                                       # 아트리움 쪽으로 드러난 날개 옆벽
        for r in [ring(g)]:
            for a, b in zip(r, r[1:]):
                m = Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                if ATR.buffer(.3).contains(m): wall('whitep', a, b, T3 - 2, T1 + .6)
                elif dist(a, b) > .5 and min(m.distance(Point(p)) for p in (AV_AT[0], AV_AT[-1])) < 9 and m.distance(ATR) < 6: wall('greyl', a, b, 0, T1, '#8b9197')
    flat('glroof', ATR.buffer(.3), T3 + .4)
    # 정문 금빛 처마와 문
    g = PG(FP((637, 1036), (673, 1047), (655, 1131), (615, 1122))); prism(g, 7.2, 8.8, '#f2e6c8', 'goldp', bot=True); r = ring(g); [bar((x, 0, z), (x, 7.2, z), .5, '#c9a557', 'gold') for x, z in FP((640, 1042), (620, 1117))]
    Q = resample(off(P, .3), 2.4); [wall('goldp' if i % 2 else 'shop', a, b, .1, 4.2, u0=i * 2.4) for i, (a, b) in enumerate(zip(Q, Q[1:]))]
def south():                                                 # 남쪽 얼굴: 회색 띠 + 유리, 세로 살, 흰 판, 어두운 이음부
    P = AV_F; a, b = np.array(P[0]), np.array(P[2]); d = b - a; L = np.hypot(*d); d /= L; n = A(-d[1], d[0]); n = -n if BODY.contains(Point(*(a + d * L / 2 + n))) else n; f = lambda s, o=0: tuple(a + d * s + n * o); lr = lambda s0, s1, o=0: (f(s0, o), f(s1, o)) if (n[1] * d[0] - n[0] * d[1]) > 0 else (f(s1, o), f(s0, o))
    def W_(m, s0, s1, y0, y1, o=.0, c='#ffffff'): p, q = lr(s0, s1, o); wall(m, p, q, y0, y1, c, u0=s0)
    k0, k1 = L * .56, L * .62
    W_('shop', 0, k0, 0, 7); W_('office', 0, k0, 7, 38); W_('greyl', 0, k0, 38, T3); W_('office', k0 * .45, k0, 33, 42, .05); W_('stair', k0, k1, 0, T3, 0, '#d8dcdd'); W_('whitep', k1, L, 5, T3 + 1); W_('shop', k1, L, 0, 5)
    for s in np.arange(0, k0, 8.2): p = f(s, .2); bar((p[0], 7, p[1]), (p[0], 38, p[1]), .35, '#e8ebec')
    r = [AV_F[2], AV_F[3]]; r = fix(r); wall('dark', r[0], r[1], 0, T3 - 2)
    g = PG(FP((804.7, 1442.6), (862.6, 1407), (887, 1457), (830, 1491.6))); prism(g, 6.4, 7.6, '#f2e6c8', 'goldp', bot=True); c = list(g.exterior.coords)[:-1]; [bar((x * .97 + g.centroid.x * .03, 0, z * .97 + g.centroid.y * .03), (x * .97 + g.centroid.x * .03, 6.4, z * .97 + g.centroid.y * .03), .35, '#c9a557', 'gold') for x, z in c]
    c0, c1 = np.array(F(818, 1467)), np.array(F(874, 1430)); z_ = [c0 + (c1 - c0) * t for t in (.08, .36, .5, .78, .92)]; [bar((z_[i][0], 7.6 + (5 if i % 2 else 0), z_[i][1]), (z_[i + 1][0], 7.6 + (5 if (i + 1) % 2 else 0), z_[i + 1][1]), .35, '#e0cf8f', 'gold') for i in range(4)]
    global SOUTH; SOUTH = (lr, L)
def inner():                                                 # 잔디광장·타워 쪽 안벽
    r = ring(BODY); S_ = [LineString(P).buffer(.8) for P in (AV_N, AV_S, AV_E[:3], AV_F[:4], AV_AT)]; u = 0
    for a, b in zip(r, r[1:]):
        for p, q in zip(resample([a, b], 6), resample([a, b], 6)[1:]):
            m = Point((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); l = dist(p, q)
            if any(s.contains(m) for s in S_) or ATR.buffer(.2).contains(m) or (m.distance(ATR) < 6 and min(m.distance(Point(p)) for p in (AV_AT[0], AV_AT[-1])) < 9): continue
            if Polygon(TOWER).distance(m) < 6: wall('dark', p, q, 0, T3 - 2, u0=u)
            else: wall('shop', p, q, 0, 7, u0=u); wall('office', p, q, 7, 16, u0=u); wall('whitep', p, q, 16, 30, '#f3ebe8', u); wall('office', p, q, 30, 37, u0=u); wall('whitep', p, q, 37, T3 + 1, '#f3ebe8', u)
            u += l
def roofs():
    for g, y in ((NW, T1 - 1.2), (SW, T3 - .5)): flat('roof', g, y); R = g.difference(g.buffer(-.9)); walls('paint', g.buffer(-.9), y, y + 1.3, '#d5d9db', out=False); flat('paint', R, y + 1.3, '#e2e6e8')
    y = T1 - 1.2
    for q in (((845, 905), (895, 882), (905, 905), (850, 930)), ((925, 860), (1002, 828), (1018, 862), (935, 893)), ((880, 935), (968, 893), (972, 903), (885, 948)), ((900, 982), (935, 960), (941, 972), (903, 998))): X.solar(FP(*q), y)
    flat('grassr', PG(FP((748, 952), (862, 925), (903, 1014), (850, 1045), (836, 1090), (720, 1045), (765, 1010))).intersection(NW), y + .25); [prism(PG(FP(*q)).intersection(NW), y, y + h, '#e6e9ea') for q, h in ((((702, 1015), (745, 960), (768, 1015), (712, 1038)), 3.5), (((765, 1072), (830, 1045), (840, 1085), (812, 1099)), 4), (((846, 1036), (900, 1016), (880, 1035), (855, 1053)), 3))]
    y = T3 - .5; flat('grassr', PG(FP((752, 1227), (818, 1215), (850, 1340), (790, 1370), (775, 1290))).intersection(SW), y + .25); [flat('grassr', PG(FP(*q)).intersection(SW), y + .25, '#c9d77c') for q in (((686, 1270), (730, 1250), (765, 1332), (722, 1345)), ((738, 1352), (765, 1338), (782, 1375), (757, 1388)))]; prism(PG(FP((672, 1255), (722, 1232), (732, 1250), (680, 1271))).intersection(SW), y, y + 4, '#e6e9ea')
    for i in range(3): X.cooler(*F(668 + i * 12, 1175 + i * 22), y, .7)
    for q in ((868, 1268), (895, 1300), (885, 1330)): f = Fr(*F(*q), -.3); box('paint', f, -3, 3, -2, 2, y, y + 2.8, '#9fa7aa')
def signs():
    (QN, kn), (QS, ks), (pf, qf) = BAND[0], BAND[1], BAND[2][0]
    C = off(QN, kn); L = LineString(C); at = L.project(Point(*AV_AT[0])); s = L.length - 20.5 if at > L.length / 2 else 24
    text3('LOTTE WORLD MALL', on_curve(C, s, 53.6, .25), 2.6, .5); SLOTS.append(('emblem', on_curve(C, s - 21.4, 52.9, .3), 3.8))
    a, b = (pf, qf) if not BODY.contains(Point(*(np.array([pf[0], pf[1]]) + A(-(qf - pf)[1], (qf - pf)[0]) / np.hypot(*(qf - pf)) * 5))) else (qf, pf); w = on_wall(a, b, 53.6, .25); text3('LOTTE WORLD MALL', lambda u, v: w(u + 1.6, v), 2.0, .45); SLOTS.append(('emblem', lambda u, v: w(u - 15.2, v - .5), 3.0))
    g = FP((612, 1122), (634, 1036)); w2 = on_wall(*(g if A(*(np.array(g[1]) - np.array(g[0])))[1] < 0 else g[::-1]), 7.5, .12); a, b = g; d = np.array(b) - np.array(a); text3('AVENUEL', on_wall(a, b, 7.45, .25) if on_wall(a, b, 7, 0)(0, 0)[1][0] < 0 else on_wall(b, a, 7.45, .25), .85, .12, '#fff3d0', '#8d6c2c', 'gold', k=MS, sp=.1)
    a, b = FP((830, 1491.6), (887, 1457)); ww = on_wall(a, b, 6.65, .12); ww = ww if ww(0, 0)[1][2] > 0 else on_wall(b, a, 6.65, .12); text3('AVENUEL', ww, .75, .1, '#fff3d0', '#8d6c2c', 'gold', k=MS, sp=.1)
    for P, names in ((AV_N, ['BOTTEGA VENETA', 'VAN CLEEF & ARPELS', 'HERMES', 'LOUIS VUITTON', 'DIOR', 'TIFFANY & CO.']), (AV_S, ['CHANEL', 'BVLGARI', 'CARTIER', 'PIAGET', 'CHAUMET'])):
        P = fix(P); L = LineString(P); n = int(L.length // 17); [text3(names[i % len(names)], on_curve(P, L.length * (i + .5) / n, 5.85, .2), .42, .05, '#e9dfc8', '#6b614a', 'paint', k=MS, sp=.06) for i in range(n)]
SLOTS = []
def build(out): X.std(); PROP['recess'] = dict(rough=.8); lower(); upper(); atrium(); south(); inner(); roofs(); signs(); save(f'{out}/avenuel.glb', '롯데월드몰_에비뉴엘동'); return SLOTS
if __name__ == '__main__': build(sys.argv[1] if len(sys.argv) > 1 else '/home/claude/work/out')

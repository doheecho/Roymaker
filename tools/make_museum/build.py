# 국립중앙박물관 GLB: python3 build.py 출력폴더 → land(땅·시설) main(본관) forest(숲) hangeul(한글박물관) relic(석탑·정자) signs(간판)
import sys
from kit import *
# ══ 땅 ══
CELL = dict(floor=8, lawn=6, drive=5, walk=5, isl=5, plaza=30, deck=40, podi=40, lpl=7, bld=60, fan=4, npl=8, ring=6, ter=4, prom=7, lowp=6, mall=6, hanp=12, dramp=5, path=4, soil=14, gard=20, lawn2=40, canop=6)
for n, g, f, m in REG: n != 'bld' and flat(m, g, f, CELL.get(n, 5))
flat('gran', GST, lambda x, z: P0 + (DK - P0) * np.clip(((A1(x) - GA[0]) * gu[0] + (A1(z) - GA[1]) * gu[1]) / GLn, 0, 1) - .1, 4); flat('gran', FAN, lambda x, z: fFAN(x, z) - .32, 3)      # 계단 틈으로 땅이 비치지 않게 받치는 밑판
EGS = []
for n, g, f, m in REG: EGS += [(a, b, o, f, n) for a, b, o in edge(g, 5 if n in ('floor', 'lawn') else 3)]
A_, B_, O_ = (np.array([e[i] for e in EGS]) for i in range(3)); T_ = (B_ - A_); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); pa, pb = A_ + O_ * .14 + T_ * .05, B_ + O_ * .14 - T_ * .05; ga, gb = vf(gha, pa), vf(gha, pb); mid = (A_ + B_) / 2; outs = ~shapely.contains_xy(SITE, *(mid + O_ * .14).T)
POLB = POND.buffer(.6); shapely.prepare(POLB); inp = shapely.contains_xy(POLB, *(mid + O_ * .5).T); CB = CITY.buffer(.5); shapely.prepare(CB); incity = shapely.contains_xy(CB, *(mid + O_ * .8).T)
WM = dict(wat='gwall', ring='gslab', lpl='gwall', lawn='gwall', drive='gran', plaza='gwall', podi='gwall', deck='wallst', dramp='wallst', fan='gwall', fstep='gran', gst='gran', prom='gwall', ter='gwall', rter='gwall', lowp='gwall', npl='gran', belly='gran'); PARA = ('plaza', 'podi', 'deck', 'dramp', 'fan', 'prom', 'rter'); par = []
for i, (a, b, o, f, n) in enumerate(EGS):
    ha, hb = float(f(*a)[0]), float(f(*b)[0])
    if inp[i]: ga[i] = gb[i] = WL - 3.2
    drop = min(ha - ga[i], hb - gb[i])
    if abs(ga[i] - gb[i]) > .8: ga[i] = gb[i] = min(ga[i], gb[i])      # 단차가 갈라지는 자리: 낮은 쪽까지 내려 틈을 막는다
    da, db = ha - ga[i], hb - gb[i]; mt = WM.get(n, 'gran' if max(abs(da), abs(db)) < .8 else 'rock')
    if max(da, db) > .015: M.quad(mt, V(*a, ha), V(*b, hb), V(*b, min(hb, gb[i]) - .3), V(*a, min(ha, ga[i]) - .3))
    elif outs[i] and min(da, db) < -.1: M.quad(mt, V(*a, ga[i]), V(*b, gb[i]), V(*b, hb - .1), V(*a, ha - .1))
    if n in PARA and drop > 1.3 and not inp[i] and not incity[i]: par.append((a, b, o, ha, hb))
for a, b, o, ha, hb in par: u = b - a; c = (a + b) / 2 - o * .28; M.box('gslab', (X(c[0]), Z(c[1])), u, np.hypot(*u) / 2 / S + .02, .17, min(ha, hb) / S - .2, ha / S + .95, y1b=hb / S + .95)      # 돌난간
for a, b, o in edge(POND, 4):                            # 못가 경계석
    if PENI.buffer(1).contains(Point((a + b) / 2 + o)): continue
    u = b - a; c = (a + b) / 2 + o * .5; M.box('gran', (X(c[0]), Z(c[1])), u, np.hypot(*u) / 2 / S + .02, .28, RW / S - .2, RW / S + .18)
for a, b, o in edge(POND, 3):                            # 반도 쪽은 자연석
    if PENI.buffer(1).contains(Point((a + b) / 2 + o)): c = (a + b) / 2 + o * .3; M.ico(V(*c, RW - .5), .75, '#8f897c', int(abs(a[0] * 7 + a[1] * 3)) % 997, .7, 'rockc')
for g, y in ((MORAN, NG - .35), (MIR, -43.0), (LOT1, -44.3), (LOT2, -44.3)): flat('water', g, C(y), 0)      # 작은 못
for g, y, k in ((LOT1, -44.27, 90), (MORAN, NG - .32, 16), (LOT2, -44.27, 10)):      # 연잎
    bb = g.buffer(-1.2).bounds; n = 0
    while n < k:
        p = (rnd.uniform(bb[0], bb[2]), rnd.uniform(bb[1], bb[3]))
        if g.buffer(-1).contains(Point(p)): n += 1; flat('lily', Point(p).buffer(rnd.uniform(.5, 1.1), 2), C(y + .01 * (n % 3)), 0, ('#5d8f4c', '#6c9a50', '#4f8045')[n % 3])
# ══ 차선·횡단보도·주차 칸 ══
def strip(L, w, f, col, lift=.05, s=3., T=M, m='paint'):
    P = npts(L, s); n = len(P) - 1; D_ = [P[min(i + 1, n)] - P[max(i - 1, 0)] for i in range(n + 1)]; Q = [np.array((-d[1], d[0])) / np.hypot(*d) * w / 2 for d in D_]
    for i in range(n): a, b = P[i], P[i + 1]; T.quad(m, *[V(*p, float(f(*p)[0]) + lift) for p in (a + Q[i], b + Q[i + 1], b - Q[i + 1], a - Q[i])], col=col)
WHT, YEL = '#e9e8e2', '#dba63a'
def dash(L, w, f, col, on=4., off=6.): [strip(substring(L, d, min(d + on, L.length)), w, f, col) for d in np.arange(2, L.length - 2, on + off)]
strip(substring(NRD, 20, NRD.length - 8), .25, fNRD, YEL); dash(substring(ENT, 16, ENT.length - 14), .25, fENT, WHT); dash(substring(ENTW, 8, ENTW.length - 14), .25, fENTW, WHT); dash(substring(WRK, 30, WRK.length - 26), .25, fWRK, WHT)
def zebra(c, d, w, n=7, ln=5.5, col=WHT):               # c px, d 길 방향, w 길 폭(raw)
    c = np.array(R(*c)); d = np.array(d, float) / np.hypot(*d); v = np.array((-d[1], d[0]))
    for i in range(n): p = c + v * w * ((i + .5) / n - .5); strip([tuple(p - d * ln / 2), tuple(p + d * ln / 2)], w / n * .55, gha, col, .06, 9)
zebra((652, 945), (.25, 1), 10, col=YEL); zebra((609, 955), (.25, 1), 9, col=YEL); zebra((631, 1149), (-.4, 1), 10, col=YEL); zebra((603, 1139), (-.3, 1), 9, col=YEL); zebra((1044, 139), (1, .04), 7, 5, col=YEL); zebra((728, 222), (-.35, 1), 7, 5); zebra((722, 246), (-.35, 1), 7, 5, col=YEL); zebra((577, 1280), (-.35, 1), 11); zebra((555, 1262), (-.35, 1), 10)
bu = np.array((.58, -.815)); blu = np.array((-.31, .95))      # 버스 주차 칸
CARC = ('#eceff0', '#d9dbdc', '#24272b', '#8b9096', '#f4f5f5', '#35506f', '#7c2a2a', '#3a3d41')
PF = [(-2.18, .34), (-2.24, .68), (-2.1, .93), (-1.45, 1.0), (-.85, 1.43), (.55, 1.46), (1.35, 1.0), (2.05, .86), (2.24, .62), (2.2, .34)]; HW = lambda y: .89 if y < .96 else .87 if y < 1.1 else .66
def wheel(Q, a, b, r):
    e = .1 if b > 0 else -.1; R_ = [(a + r * cos(t), r + r * sin(t)) for t in np.linspace(0, 2 * pi, 11)]
    for (a0, h0), (a1, h1) in zip(R_, R_[1:]): M.quad('paint', Q(a0, b - e, h0), Q(a1, b - e, h1), Q(a1, b + e, h1), Q(a0, b + e, h0), col='#17191b'); M.tri('paint', [Q(a, b + e, r), Q(a0, b + e, h0), Q(a1, b + e, h1)], col='#17191b'); M.tri('paint', [Q(a, b + e * 1.1, r), Q(a + (a0 - a) * .6, b + e * 1.1, r + (h0 - r) * .6), Q(a + (a1 - a) * .6, b + e * 1.1, r + (h1 - r) * .6)], col='#b4b9be')
def car(p, d, i):
    p = np.array(p, float); d = np.array(d, float) / np.hypot(*d); y = gh(*p) / S + .03; c = CARC[i % 8]; n = np.array((-d[1], d[0])); cc = np.array((X(p[0]), Z(p[1]))); Q = lambda a, b, h: (cc[0] + d[0] * a + n[0] * b, y + h, cc[1] + d[1] * a + n[1] * b)
    for k_, ((a0, h0), (a1, h1)) in enumerate(zip(PF, PF[1:])): w0, w1 = HW(h0), HW(h1); M.quad('paint', Q(a0, w0, h0), Q(a1, w1, h1), Q(a1, -w1, h1), Q(a0, -w0, h0), col='#222b33' if k_ in (3, 5) else c)
    for e in (-1, 1):
        lo = [Q(a, e * .89, h) for a, h in PF[:4] + PF[6:]]; [M.tri('paint', [lo[0], lo[k_], lo[k_ + 1]], col=c) for k_ in range(1, len(lo) - 1)]; M.quad('paint', *[Q(a, e * HW(h), h) for a, h in (PF[3], PF[6], PF[5], PF[4])], col='#222b33'); [wheel(Q, a, e * .8, .33) for a in (-1.35, 1.38)]; M.box('paint', cc + d * 2.2 + n * e * .62, d, .03, .2, y + .62, y + .76, col='#f6f3e4'); M.box('paint', cc - d * 2.2 + n * e * .64, d, .03, .18, y + .72, y + .86, col='#a8222a')
def bus(p, d, c, c2='#f2f2ee'):
    p = np.array(p, float); d = np.array(d, float) / np.hypot(*d); y = gh(*p) / S + .03; n = np.array((-d[1], d[0])); cc = np.array((X(p[0]), Z(p[1]))); Q = lambda a, b, h: (cc[0] + d[0] * a + n[0] * b, y + h, cc[1] + d[1] * a + n[1] * b); BX = lambda q, hx, hz, y0, y1, col: M.box('paint', q, d, hx, hz, y + y0, y + y1, col=col)
    BX(cc, 5.5, 1.24, .42, 1.5, c); BX(cc, 5.5, 1.24, 1.5, 2.7, '#222c34'); BX(cc, 5.5, 1.24, 2.7, 3.25, c); BX(cc - d * .5, 3.4, .95, 3.25, 3.45, c2); [BX(cc + n * e * 1.25 + d * a, .07, .015, 1.5, 2.7, c) for e in (-1, 1) for a in (-3.9, -2.2, -.5, 1.2, 2.9)]; BX(cc + d * 5.51, .012, 1.1, 1.25, 2.75, '#1b242b'); [BX(cc + d * 5.52 + n * e * .9, .015, .2, .7, .92, '#f6f1dd') for e in (-1, 1)]; [BX(cc - d * 5.51 + n * e * .95, .015, .16, .8, 1.25, '#a3232a') for e in (-1, 1)]; [BX(cc + n * e * 1.26, 4.2, .01, .85, 1.0, c2) for e in (-1, 1)]; [wheel(Q, a, b, .5) for a in (-3.3, 3.5) for b in (-1.16, 1.16)]
BUS = c7((470, 142), (452, 160), (445, 190), (428, 242), (414, 290), (405, 315), (392, 335), (390, 370), (378, 392), (368, 420), (360, 445), (355, 470), (346, 495), (338, 520), (328, 545), (280, 535), (270, 562), (208, 735), (203, 765), (188, 785), (280, 770), (265, 795), (255, 815), (250, 848), (238, 872), (222, 890), (210, 902), (182, 892)); BC = ('#e6b93c',) * 4 + ('#c8392f', '#eef0ef', '#2d6fb4', '#eef0ef', '#c8392f', '#c8392f', '#c8392f', '#c8392f', '#e6b93c', '#e6b93c', '#e6b93c', '#e6b93c', '#e6b93c', '#e6b93c', '#e6b93c', '#e6b93c', '#d9dcdc', '#eef0ef', '#c8392f', '#8fbf9a', '#c8392f', '#c8392f', '#2d6fb4', '#e6b93c')
for i, (p, c) in enumerate(zip(BUS, BC)):
    q = np.array(R(*p))
    if i % 2 == 0 or i in (5, 9, 23): bus(q, (-.42, -.91), c)
for i in range(46):                                      # 칸 금
    t = i / 45; q = np.array(R(560 - 130 * t + (16 if t > .55 else 0), 128 + 455 * t)); e = q + np.array((.42, .91)) * 15
    if BLOT.buffer(-2).contains(LineString([q, e])) and not any(g.buffer(1).intersects(LineString([q, e])) for g in BISL): strip([tuple(q), tuple(e)], .18, fBLOT, WHT, .05, 8)
for i, x in enumerate(np.arange(1310, 1660, 17)): rnd.rand() < .72 and car(np.array(R(x, 172 + (x - 1310) * .056)), (1, .07), i)
for i, x in enumerate(np.arange(1420, 1560, 18)): rnd.rand() < .6 and car(np.array(R(x, 159 + (x - 1420) * .06)), (1, .07), i + 3)
for i, (p, d) in enumerate((((1642, 350), (0, 1)), ((1655, 350), (0, 1)), ((1680, 308), (1, 0)), ((575, 655), (1, .4)), ((578, 668), (1, .4)))): car(np.array(R(*p)), d, i + 2)
# 지하주차장 어귀·업무용주차장 어귀(열린마당 밑): 검은 굴
for q, d, w, h in ((R(775, 764), (1, .05), 6.4, 3.4), (R(1099.5, 716), (1, 0), 7.4, 3.8)):
    q = np.array(q); d = np.array(d) / np.hypot(*d); n = np.array((-d[1], d[0])); y = gh(*(q - d * 3)) / S; c = np.array((X(q[0]), Z(q[1]))); M.box('paint', c + d * .9, d, .05, w / 2, y - .6, y + h, col='#0d0e10'); M.box('gwall', c + d * .8, d, .9, w / 2 + .8, y + h, y + h + 1.1); [M.box('gwall', c + d * .8 + n * e * (w / 2 + .4), d, .9, .4, y - .6, y + h) for e in (-1, 1)]
    M.box('paint', c - d * .12, d, .02, w / 2 - .4, y + h + .25, y + h + .8, col='#d9a62c')
c = np.array(R(608, 714)); M.box('paint', (X(c[0]), Z(c[1])), (1, 0), 1.9, 1.1, gh(*c) / S, gh(*c) / S + 2.7, col='#dfe2e2'); M.box('glassd', (X(c[0]), Z(c[1])), (1, 0), 1.93, 1.13, gh(*c) / S + 1.0, gh(*c) / S + 2.1)      # 주차 안내소
# 버스 승강장 긴 지붕
prism(M, CANO, (gh(*R(700, 200)) + 4.2 * S) if 0 else -37.9 + 4.3 * S, -37.9 + 4.75 * S, 'paint', 'paint', col='#eef0f0', tcol='#f3f4f3'); flat('paint', CANO, C(-37.9 + 4.3 * S), 0, '#d5d8d8', False)
for p, q in zip(np.linspace((712, 165), (660, 365), 14), range(14)): c = R(*p); M.bar('paint', V(*c, gh(*c)), V(*c, -37.9 + 4.3 * S), .09, '#c6cacb', 6)
exec(compile(open(os.path.join(HERE, 'main_hall.py'), encoding='utf8').read(), 'main_hall.py', 'exec'))
exec(compile(open(os.path.join(HERE, 'around.py'), encoding='utf8').read(), 'around.py', 'exec'))
if __name__ == '__main__':
    O = sys.argv[1]; os.makedirs(O, exist_ok=True)
    ext = [V(*R(560, 60), -40), V(*R(2100, 900), -40)]
    for m_ in (M, B, F, H_, E_, G): pass
    [m_.write(f'{O}/{n}.glb') for n, m_ in (('land', M), ('main', B), ('forest', F), ('hangeul', H_), ('relic', E_), ('signs', G))]

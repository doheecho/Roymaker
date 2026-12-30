# 왕십리자이 땅·옹벽·101동 밑 상가·주차장 입구·울타리·조경·배롱소공원 만들기 — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import kit, btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(btex.MASKS); OUTD = sys.argv[1]
_rd = lambda p: open(os.path.join(HERE, p), encoding='utf8').read(); _src = _rd('../make_byeoksan/build.py'); _ten = _rd('../make_tenshill/build.py'); _pun = _rd('../make_pungnim/build.py')
_sign0 = sign; SQ = []; PART = ['단지']; PLACED = []
_cut = lambda a, b, s=_src: s[s.index(a):s.index(b, s.index(a) + 5)]
exec(_cut('def spot(', "exec(_ten", _pun)); exec(_ten[_ten.index('def sign('):_ten.index('V3 = lambda')])
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
# ── 땅과 자동 옹벽 ──
M7Z = M7.line.buffer(27); MHZ = MH.buffer(17).intersection(G_((1600, 990), (1800, 900), (1800, 1200), (1600, 1200))); CHZ = unary_union([CHG, CHA]).buffer(3); LOWZ = LOW.buffer(2); TOPZ = unary_union([DECK, FRONT]).buffer(2)
def wm(p):
    q = Point(p)
    return 'dgst' if CHZ.contains(q) or TOPZ.contains(q) else 'brickw' if M7Z.contains(q) or MHZ.contains(q) else 'xiwall' if LOWZ.contains(q) and p[1] > D(1500, 1000)[1] and p[0] > D(1440, 1100)[0] else 'gst'
_g = _cut('def ground():', 'def apron():'); _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = (n in ('base', 'play', 'court', 'stair', 'under', 'isl', 'terr') or (n in ('walk', 'lawn') and FLAT(g, f)))").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)")
def FLAT(g, f): c = np.array(g.exterior.coords); v = np.ravel(f(c[:, 0], c[:, 1])); return np.ptp(v) < .02
exec(_g); exec(_cut('def along(', 'def rims():')); exec(_cut('def strip(', 'def flyover():')); exec(_cut('class Wall:', 'def recess(', _ten)); exec(_cut('def pavil(', 'pavil(1572', _ten)); exec(_cut('def bench(', 'def snap(', _ten)); exec(_cut('def srail(', 'for a, b_, w, h0, h1, r in STAIRS', _pun)); exec(_cut('def ring(m)', 'SWC, GW0', _pun)); exec(_cut('def cross(L, f, s', 'for n, ss in', _pun)); exec(_cut('def recyc(', 'recyc(860', _pun))
SEG = lambda L: max((lambda q: q.geoms if hasattr(q, 'geoms') else [q])(L.intersection(SITE.buffer(.8))), key=lambda t: t.length)
LANES = {n: (SEG(L), f) for n, (L, f) in LANES.items()}
ground()
for n, g, f, m in REG:                                   # 구역 사이 실금 메우기
    if n in ('lot', 'walk', 'lawn', 'base', 'play', 'court') and FLAT(g, f):
        V, T9 = earcut(g.buffer(.14, join_style=2)); h = float(np.ravel(f(*g.representative_point().coords[0]))[0]) - .035; t = TX[m][1]
        for a, b_, c in T9:
            if (V[b_][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b_][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b_, c = c, b_
            Q = [(X(V[i][0]), Y(h), Z(V[i][1])) for i in (a, b_, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q])
# ── 단 끝 난간: 안쪽이 1.5 넘게 높은 자리 ──
SKIPR = unary_union([Polygon([D(a[0] - 11, min(a[1], b_[1]) - 4), D(a[0] + 11, min(a[1], b_[1]) - 4), D(a[0] + 11, max(a[1], b_[1]) + 4), D(a[0] - 11, max(a[1], b_[1]) + 4)]) for a, b_, *_ in STAIRS] + [foot(k).buffer(1) for k in PL] + [L.buffer(W_ - .8) for L, _ in LANES.values()])
for n in ('lot', 'walk', 'lawn', 'drive', 'plaza', 'terr', 'tier', 'base'):
    for r in [r for r in REG if r[0] == n and r[1].area > 12]:
        if n == 'base' and not CHZ.contains(r[1].centroid): continue
        l = LineString(r[1].exterior.coords); P = np.array(along(l, 2.4)); T_ = np.gradient(P, axis=0); N_ = np.c_[T_[:, 1], -T_[:, 0]]; N_ /= np.hypot(*N_.T)[:, None] + 1e-9; ins = shapely.contains_xy(r[1], *(P + N_ * .4).T); N_[ins] *= -1; q = P + N_ * 1.6; h = r[2](*(P - N_ * .3).T); low = (h - gha(*q.T) > 1.5) & (h - gha(*(P + N_ * .5).T) > 1.2) & ~shapely.contains_xy(SKIPR, *P.T) & shapely.contains_xy(SITE.buffer(-1.2), *P.T); i = 0
        while i < len(P) - 1:
            if low[i] and low[i + 1]:
                j = i
                while j < len(P) - 1 and low[j + 1]: j += 1
                fence([tuple(p) for p in (P - N_ * .35)[i:j + 1]], 'hfence' if n == 'tier' else 'bfence', 1.4 if n == 'tier' else 1.15, None, h[i:j + 1]); i = j
            i += 1
for a, b_, w, h0, h1, r in STAIRS: srail(a, b_, w, h0, h1)
# ── 길 위 그림 ──
ORD = ['GATEL', 'NL', 'RED', 'RAMP']; RNDZ = Point(RC).buffer(RO + .3)
for n in ORD:
    L, f = LANES[n]; K = L.difference(RNDZ)
    for o, w_, c in ((0, .2, '#d8a92c'), (-W_ + .9, .16, '#e6e8e6'), (W_ - .9, .16, '#e6e8e6')):
        if n == 'RAMP' and o: continue
        q = (K.parallel_offset(abs(o), 'left' if o < 0 else 'right') if o else K)
        for k in (q.geoms if hasattr(q, 'geoms') else [q]): k.length > 3 and strip('paint', k, w_, .04, 2.2, 0, f, c)
hump = lambda n, t: cross(*LANES[n], LANES[n][0].length * t, 3.4, '#d8b02c', 8)
[hump('RED', t) for t in (.12, .34, .6, .93)]; [hump('NL', t) for t in (.4, .72)]; [cross(*LANES[n], LANES[n][0].length * t) for n, t in (('NL', .47), ('GATEL', .1), ('GATEL', .42), ('RED', .97))]
def circ(c, r, h, w, col): P = [(c[0] + r * cos(t), c[1] + r * sin(t)) for t in np.linspace(0, 2 * pi, 49)]; strip('paint', LineString(P), w, .045, 2, 0, lambda x, z: np.full(np.shape(x), h), col)
circ(RC, RI_ + 1.0, P1, .22, '#d8a92c'); circ(RC, RO - 1.4, P1, .16, '#e6e8e6')
for i in range(6): t = i / 6; a, b_ = D(1310 + 22 * t, 775 - 17 * t + 4), D(1326 + 20 * t, 779 - 15 * t + 4); bar('paint', V3(a, Y(P1) + .02), V3(b_, Y(P1) + .02), .14, '#d8a92c')
c = V3(tuple(RC), Y(P1 + .4)); [blob(c[0] + 2.4 * cos(t), c[1] + .5, c[2] + 2.4 * sin(t), .9, .7, .9, '#6d9a43') for t in np.linspace(0, 2 * pi, 8)[:-1]]; blob(c[0], c[1] + 1.8, c[2], 1.0, 1.9, 1.0, '#5f8b3e')      # 회차로 가운데 둥근 토피어리
[quad('conc', *(lambda P, Q: (V3(P, Y(P1) - .1), V3(Q, Y(P1) - .1), V3(Q, Y(P1 + .4) + .05), V3(P, Y(P1 + .4) + .05)))((RC[0] + (RI_ + .1) * cos(t1), RC[1] + (RI_ + .1) * sin(t1)), (RC[0] + (RI_ + .1) * cos(t0), RC[1] + (RI_ + .1) * sin(t0)))) for t0, t1 in zip(np.linspace(0, 2 * pi, 33), np.linspace(0, 2 * pi, 33)[1:])]
# ── 101동 밑 상가 앞면 ──
PART[0] = '101동 상가'; SV = D_(*SHOPV); y = Y(TS_); yt = Y(TD); FZ = 3.15                 # 1층 유리 높이
wN, wNE, wC, wW = Wall(SV[3], SV[2]), Wall(SV[4], SV[3]), None, Wall(SV[2], SV[1]); wS = Wall(SV[1], SV[0]); SHOPW = [wN, wW, wS]
for w in SHOPW: w.face('dgst', 0, w.L, .06, y - 2.5, yt); w.box('paint', 0, w.L, .06, .42, y + FZ, y + FZ + .95, '#33363b', 'frltb'); w.face('band', -.05, w.L + .05, .3, y + FZ + .95, yt + .1); w.top('conc', -.05, w.L + .05, 0, .3, yt + .1); w.bot('paint', 0, w.L, .06, .42, y + FZ, '#25272a')
wNE.face('band', 0, wNE.L, .2, yt - 1.6, yt + .1); wNE.top('conc', 0, wNE.L, 0, .2, yt + .1)
def awn(w, s0, s1, y0, col, d=1.5):                      # 차양
    a, b_, c, e = w.P(s0, d, y0 - .55), w.P(s1, d, y0 - .55), w.P(s1, .43, y0), w.P(s0, .43, y0); quad('paint', a, b_, c, e, None, col); quad('paint', e, c, b_, a, None, '#5a5450'); quad('paint', w.P(s0, d, y0 - .8), w.P(s1, d, y0 - .8), b_, a, None, col); [tri('paint', *q, ((0, 0),) * 3, col) for q in ((w.P(s0, .43, y0 - .55), a, e), (b_, w.P(s1, .43, y0 - .55), c))]
L = wN.L; wN.pic('pkwin', .5, 2.2, .09, y, y + 2.9); wN.pic('f_dae', 2.6, L * .48, .09, y, y + 2.95); awn(wN, 2.6, L * .48, y + 3.05, '#b9322e'); wN.pic('f_pila', L * .52, L - .5, .09, y, y + 2.95); wN.sg('dae', 3.4, L * .46, .45, y + FZ + .14, y + FZ + .84); wN.sg('pila', L * .53, L - .4, .45, y + FZ + .14, y + FZ + .84); wN.sg('blank2', .1, 2.9, .45, y + FZ + .14, y + FZ + .84)
# 난계로 쪽: 살롱드헤어 · 부동산 | CU
L = wW.L; m = L; wW.pic('f_salon', .5, L * .46, .09, y, y + 2.95); wW.sg('salon', .5, L * .46, .45, y + FZ + .14, y + FZ + .84); wW.pic('f_realty', L * .5, L - .9, .09, y, y + 2.98); wW.sg('realty', L * .5, L - .3, .45, y + FZ + .12, y + FZ + .86); wW.box('paint', L - .8, L - .1, .06, .3, y, y + 2.95, '#f2c42e', 'frlt'); wW.sg('realv', L - .78, L - .12, .33, y + .1, y + 2.85)
L = wS.L; e = L - 5.2; wS.pic('f_cu', .4, e - .3, .09, y, y + 2.95); awn(wS, .3, e * .5, y + 3.05, '#5b3a78', 1.7); awn(wS, e * .5, e, y + 2.95, '#5b3a78', 1.4); wS.sg('cu', 1.4, e - .8, .45, y + FZ + .2, y + FZ + .78); wS.pic('f_lob', e + .5, L - .6, .09, y, y + 2.8); wS.sg('blank3', L - 4, L - 1, .45, y + FZ + .14, y + FZ + .84)
q = Wall(D(1360, 455), D(1330, 475)); q.sg('xi1', 1, q.L - 1, .3, yt + .5, yt + 2.0); [bar('paint', q.P(s, .1, yt), q.P(s, .1, yt + 1.5), .07, '#4a4d52') for s in np.linspace(2.4, q.L - 2.4, 4)]
_w = Wall(D(1354, 458), D(1346, 463)); wNE.sg('nosmk', wNE.L * .55, wNE.L * .55 + 5, .3, yt + .35, yt + 1.15)
k = Wall(D(1288, 571), D(1280.5, 567)) ; bx = D(1281, 590); kb = Wall((bx[0] - 1.3, bx[1] - 3.2), (bx[0] - 2.6, bx[1] + 1.2)); kb = Wall(kb and (bx[0] - 1.5, bx[1] - 2.6), (bx[0] - 3.0, bx[1] + 1.6)); g_ = YG(bx[0] - 2.4, bx[1]); kb.box('paint', 0, kb.L, -1.9, 0, g_ - .4, g_ + 2.75, '#1f56a8', 'frltk'); kb.pic('f_atm', .06, kb.L - .06, .03, g_ + .05, g_ + 2.2); kb.sg('mg', .1, kb.L - .1, .05, g_ + 2.22, g_ + 2.68)
for px, py in ((1316, 470), (1300, 497), (1296, 524)): c = D(px, py); [blob(X(c[0]) + R0.uniform(-1.6, 1.6), Y(TS_) + .5, Z(c[1]) + R0.uniform(-1.6, 1.6), .9, .6, .9, R0.choice(['#4f7a38', '#5f8a3c'])) for _ in range(4)]
# ── 101동 남쪽: 필로티와 입구 ──
PART[0] = '101동 앞마당'
def skirt(P, m, h0, h1, off=.07, pic=None, every=9):     # 단 옆벽을 따라 그림을 이어 붙인다(P: 바깥에서 왼→오른, raw)
    for a, b_ in zip(P, P[1:]):
        w = Wall(a, b_)
        if w.L < .4: continue
        n = max(1, round(w.L / every)); [w.pic(m, w.L * i / n, w.L * (i + 1) / n, off, Y(h0), Y(h1)) for i in range(n)]
_te = [r for r in REG if r[0] == 'terr']; TB = unary_union([r[1].buffer(.05) for r in _te]); F1 = foot('101').buffer(4.6, join_style=2); s0, s1 = [LineString(F1.exterior.coords).project(Point(D(*p))) for p in ((1346, 612), (1408, 548))]; ln = LineString(F1.exterior.coords); a, b_ = sorted((s0, s1)); LN = substring(ln, a, b_) if b_ - a < ln.length / 2 else LineString(list(substring(ln, b_, ln.length).coords)[:-1] + list(substring(ln, 0, a).coords)); Q = [tuple(p) for p in LN.simplify(.4).coords]; Q = Q if Q[0][0] < Q[-1][0] else Q[::-1]; Q9 = Q
skirt(Q, 'pilo', PN1, PN1 + 4.1)
LW = max((Wall(a, b_) for a, b_ in zip(Q, Q[1:])), key=lambda w: w.L)
for i, t in enumerate((.25, .8)): c = LW.L * t; h = Y(PN1); LW.box('dgst', c - 3.2, c - 2.6, .05, .5, h, h + 3.4, None, 'frlt'); LW.box('dgst', c + 2.6, c + 3.2, .05, .5, h, h + 3.4, None, 'frlt'); LW.box('dgst', c - 3.2, c + 3.2, .05, .55, h + 2.65, h + 3.5, None, 'frltb'); LW.sg('l101' if i == 0 else 'kid', c - 2.6, c + 2.6, .58, h + 2.78, h + 3.38)
def garage(k, label=True):                               # 지하주차장 입구: 지붕판 + 간판띠 + 어두운 안쪽
    a, b_, u, v, h, top = UND[k]; w = Wall(a - v, a + v); w = w if np.dot(w.n, -u) > 0 else Wall(a + v, a - v); y0, y1 = Y(h), Y(top); dp = dist(a, b_) / S; H_ = 2.75
    w.top('grass', -.1, w.L + .1, -dp - .1, .05, y1 + .02); w.bot('paint', 0, w.L, -dp, 0, y0 + H_ + .6, '#1a1b1d'); w.face('paint', 0, w.L, -dp + .15, y0 - .1, y1, None, '#0d0e0f'); w.rt('paint', .04, -dp, 0, y0 - .1, y1, '#2a2b2e'); w.lt('paint', w.L - .04, -dp, 0, y0 - .1, y1, '#2a2b2e')
    w.box('paint', -.5, w.L + .5, -.3, .35, y0 + H_, y0 + H_ + 1.25, '#33363b', 'frltbk'); w.face('gst', -.5, w.L + .5, .05, y0 + H_ + 1.25, y1 + .02) if y1 > y0 + H_ + 1.3 else None; [w.box('dgst', s, s + .5, -.3, .3, y0 - .3, y0 + H_, None, 'frlk') for s in (-.5, w.L)]
    label and w.sg('pout', .3, w.L - .3, .38, y0 + H_ + .08, y0 + H_ + .6); c = w.L / 2; w.box('paint', c - .1, c + .1, .3, .6, y0, y0 + 1.5, '#1b1c1f', 'frltk')
    for s in (-1, 1): p, q = w.P(c, .45, y0 + .95), w.P(c + s * (w.L / 2 - .5), .45, y0 + .95); bar('paint', p, q, .08, '#e8e9e6'); [bar('paint', tuple(np.add(p, np.multiply(np.subtract(q, p), t))), tuple(np.add(p, np.multiply(np.subtract(q, p), t + .12))), .09, '#c93a30') for t in (.3, .6, .86)]
    return w
garage('north'); PART[0] = '주차장 입구'; GW = garage('street'); GW.sg('xi4', .4, GW.L - .4, .38, Y(GF_ + .1) + 3.4, Y(GF_ + .1) + 3.95)
# 무학봉길 입구 오른쪽 계단실 탑, 왼쪽·오른쪽 긴 벽의 주차장 창
TWR = D_((1597, 1086), (1618, 1066), (1610, 1056), (1588, 1076)); cc = np.mean(TWR, axis=0); TWW = [Wall(b_, a) for a, b_ in zip(TWR, TWR[1:] + TWR[:1])]
for w in TWW:
    w = w if np.dot(w.n, np.array((X(cc[0]), Z(cc[1]))) - w.a) < 0 else Wall(*[((v[0] * S + OX), (v[1] * S + OZ)) for v in (w.a + w.u * w.L, w.a)]); w.face('xiwall', 0, w.L, 0, Y(GF_) - 3, Y(P0) + 3.2); w.box('conc', -.05, w.L + .05, -.3, .06, Y(P0) + 3.2, Y(P0) + 3.4, None, 'frltbk')
    if w.n[1] > .3 and w.L > 9: w.pic('f_lob', w.L * .55, w.L * .55 + 2.2, .05, Y(GF_), Y(GF_) + 2.5); [w.pic('pkwin', w.L * .4, w.L * .4 + 2.3, .05, Y(GF_) + t, Y(GF_) + t + 1.3) for t in (4.0, 7.6)]
quad('conc', *[V3(p, Y(P0) + 3.2) for p in (TWR if Polygon(TWR).exterior.is_ccw else TWR[::-1])][::-1]); quad('conc', *[V3(p, Y(P0) + 3.2) for p in (TWR if Polygon(TWR).exterior.is_ccw else TWR[::-1])])
WIN = 0
for g in [r[1] for r in REG if r[0] in ('walk', 'lawn') and FLAT(r[1], r[2]) and abs(float(np.ravel(r[2](*r[1].representative_point().coords[0]))[0]) - P0) < .1]:       # 아래 마당 옹벽에 2.6m 넘게 드러난 자리마다 창
    C = list(g.simplify(.3).exterior.coords)
    for a, b_ in zip(C, C[1:]):
        w = Wall(a, b_)
        if w.L < 5 or a[1] < D(1500, 980)[1] and a[0] < D(1530, 1000)[0]: continue
        mid = (np.array(a) + b_) / 2; nn = w.n if not g.contains(Point(mid + w.n * .5)) else -w.n
        if not np.allclose(nn, w.n): w = Wall(b_, a)
        n = int(w.L // 6.2)
        for i in range(n):
            s = w.L * (i + .5) / n; p = w.P(s, .9, 0); q = (p[0] * S + OX, p[2] * S + OZ); lo = float(gha(*q)[0]) if SITE.contains(Point(q)) else float(outer(*q)[0]); hh = (P0 - lo) / S
            if hh > 2.7 and not any(dist(q, UND['street'][0]) < 11 for _ in (0,)): WIN += 1; t = Y(P0) - 2.1; w.pic('pkwin', s - 1.25, s + 1.25, .06, t, t + 1.25); hh > 5.4 and w.pic('pkwin', s - 1.25, s + 1.25, .06, t - 2.9, t - 1.65)
print('주차장 창', WIN)
q = Wall(D(1563, 1128), D(1582, 1114)); yy = YG(*D(1570, 1120)); PLACED.append(LineString(D_((1563, 1128), (1582, 1114))).buffer(2)); q.box('dgst', 0, q.L, -.9, 0, yy - 1, yy + 1.6, None, 'frltk'); q.sg('xi3', .6, q.L - 1.6, .05, yy + .4, yy + 1.35); q.box('paint', q.L - .1, q.L + .5, -.2, .2, yy - 1, yy + 2, '#1b1c1f', 'frltk'); q.sg('ppole', q.L - .08, q.L + .48, .23, yy + .2, yy + 1.9)
# ── 103동 남쪽 벽: 주민공동시설 유리 ──
PART[0] = '주민공동시설'; w = Wall(D(1292, 921), D(1354, 870)); h = Y(P0); w.face('gst', 0, w.L, .06, h, Y(T103) + .05); n = 5; [w.pic('f_comm', w.L * i / n + .3, w.L * (i + 1) / n - .3, .1, h + .1, h + 3.3) for i in range(n)]; w.box('gst', 0, w.L, .05, .4, h + 3.3, h + 3.65, None, 'frltb'); w.sg('comm', w.L * .3, w.L * .7, .14, h + 3.75, h + 4.7)
# ── 104동 남쪽 필로티·입구 ──
PART[0] = '104동'; c1 = [D(1456, 981), D(1500, 951)]; w = Wall(D(1452, 981), D(1504, 948)) if 0 else None
a, b_ = [np.array(p) for p in D_((1366, 879), (1456, 988))]
# ── 정문 옆 셔틀 정류장, 재활용장, 경비, 안내판 ──
def shelter(px, py, ang, L=5.2, W=2.6): px, py = spot(px, py, 3.6); f = Fr(*D(px, py), ang); y = YG(*D(px, py)); PLACED.append(Point(D(px, py)).buffer(4)); [box3('gst', f, a, a + .5, b_, b_ + .5, y - .3, y + 2.5) for a, b_ in ((-L / 2, -W / 2), (L / 2 - .5, -W / 2), (-L / 2, W / 2 - .5), (L / 2 - .5, W / 2 - .5))]; box3('band', f, -L / 2 - .2, L / 2 + .2, -W / 2 - .2, W / 2 + .2, y + 2.5, y + 3.3, None, 'nsewtb'); q = [f(-L / 2 + .5, -W / 2 + .1, y), f(L / 2 - .5, -W / 2 + .1, y), f(L / 2 - .5, -W / 2 + .1, y + 2.5), f(-L / 2 + .5, -W / 2 + .1, y + 2.5)]; quad('signpan', *q, ((0, 1), (2, 1), (2, 0), (0, 0))); box3('wood', f, -1.6, 1.6, -.7, -.3, y + .42, y + .5, None, 'nsewtb')
shelter(1262, 770, .6); recyc(1386, 636, pi / 2); recyc(1440, 1046, .6)
def pole(k, px, py, ang, w=.9, h=1.5, up=.5): px, py = spot(px, py, 1.1, .9); f = Fr(*D(px, py), ang); y = YG(*D(px, py)); [bar('paint', f(a, 0, y - .2), f(a, 0, y + up + h), .07, '#33363b') for a in (-w / 2, w / 2)]; [sign(k, (f(-w / 2 * s, .05 * s, 0)[0], f(0, .05 * s, 0)[2] if 0 else f(-w / 2 * s, .05 * s, 0)[2]), (f(w / 2 * s, .05 * s, 0)[0], f(w / 2 * s, .05 * s, 0)[2]), y + up, y + up + h, .02) for s in (1, -1)]; box3('paint', f, -w / 2, w / 2, -.04, .04, y + up, y + up + h, '#3a3d42')
pole('drv', 1420, 672, .2); PART[0] = '배롱소공원'; pole('park', 1415, 1226, 0, 1.5, .95, .7); PART[0] = '단지'
# ── 둘레 울타리 ──
eh = lambda P: edgeh(*np.array(P).T)
exec(_cut('def pfence(', 'SWC, GW0', _pun))
def gwall(L):                                            # 난계로 쪽 유리 방음벽: 낮은 화강석 턱 + 유리 3m
    P = along(L, 3 * S); H = eh(P); wall2(P, H, 'dgst', -.5, .55, .35)
    for i, (a, b_) in enumerate(zip(P, P[1:])): q = [V3(a, Y(H[i]) + .5), V3(b_, Y(H[i + 1]) + .5), V3(b_, Y(H[i + 1]) + 3.5), V3(a, Y(H[i]) + 3.5)]; uv = ((0, 1), (1, 1), (1, 0), (0, 0)); quad('signgls', *q, uv); quad('signgls', *q[::-1], uv[::-1])
    bar('paint', V3(P[-1], Y(H[-1])), V3(P[-1], Y(H[-1]) + 3.55), .12, '#a8bcbe')
gwall(seg((1277, 598), (1240, 690), (1196, 786), 1.0))
HF = lambda *q, m=1.0: pfence(seg(*q, m), 'hfence', 1.5, 2.0)
HF((1172, 852), (1172, 905), (1175, 968)); HF((1176, 1048), (1172, 1090), (1196, 1142)); HF((1400, 432), (1430, 452), (1462, 492)); HF((1450, 520), (1430, 600), (1424, 644)); HF((1424, 668), (1420, 740), (1566, 912), m=1.6); HF((1590, 921), (1660, 950), (1728, 975), m=1.6); HF((1722, 1030), (1680, 1066), (1622, 1112), m=1.4)
def shrub(a, mid, b_, m, cols=('#4f7a38', '#5f8a3c', '#456b30', '#6d9a43')): L = seg(a, mid, b_, m); P = along(L, 2.6); [blob(X(p[0]), Y(h) + .4, Z(p[1]), R0.uniform(.6, .9), R0.uniform(.4, .6), .5, R0.choice(cols)) for p, h in zip(P, eh(P))]
shrub((1424, 700), (1450, 810), (1566, 912), .7); shrub((1590, 921), (1660, 950), (1728, 975), .7)
NPARKF = seg((1262, 1183), (1390, 1250), (1560, 1150), .9)
def curb(L, side, a, b_, m, h, st, skip=()):              # 차도 옆 은색 난간
    s0, s1 = sorted(L.project(Point(D(*t))) for t in (a, b_)); K = substring(L, s0, s1)
    for p in skip: K = K.difference(Point(D(*p[:2])).buffer(p[2]))
    for k in (K.geoms if hasattr(K, 'geoms') else [K]):
        if k.length > 6: P = along(k, st * S); pfence(k, m, h, st, H=OUT(*np.array(P).T))
def off(l, d): a, b_ = l.parallel_offset(d, 'left'), l.parallel_offset(d, 'right'); return a if a.distance(SITE) < b_.distance(SITE) else b_
curb(off(NAN, 13.4), 0, (1290, 470), (1185, 1120), 'srail', .95, 2.0, [(1176, 822, 22), (1180, 1005, 12), (1225, 760, 9)]); curb(off(M7.line, 7.3), 0, (1455, 520), (1770, 975), 'srail', .95, 2.0, [(1430, 655, 9), (1583, 918, 9)]); curb(off(NB.line, 7.3), 0, (1330, 425), (1465, 480), 'srail', .95, 2.0, [(1404, 440, 8)]); curb(off(MH, 8.3), 0, (1215, 1190), (1745, 1040), 'srail', .95, 2.0, [(1397, 1240, 10), (1612, 1125, 17), (1290, 1225, 6)])
q = Wall(D(1196, 1141), D(1222, 1163)); yy = Y(float(edgeh(*D(1206, 1146))[0])); q.sg('xi2', 1, q.L - 1, -1.5, yy + 1.0, yy + 2.5); [bar('paint', q.P(s, -1.62, yy - .6), q.P(s, -1.62, yy + 2.3), .08, '#5a5d62') for s in np.linspace(2.5, q.L - 2.5, 4)]
# 붉은 내리막길 옆 낮은 화강석 난간벽(104동 쪽)과 가드레일
L, f = LANES['RED']
for d, a, b_ in ((W_ + 2.6, .16, .82), (-(W_ + .9), .1, .8)):
    l = substring(L, L.length * a, L.length * b_).parallel_offset(abs(d), 'left' if d < 0 else 'right'); P = [p for p in along(l, 3)]; P = [p for p in P if SITE.contains(Point(p)) and not any(foot(k).buffer(.8).contains(Point(p)) for k in PL)]
    if len(P) > 2 and l.length: H = f(*np.array(P).T); wall2(P, H, 'gst', -1.6, .75, .3); [bar('paint', V3(p, Y(h) + 1.12), V3(q, Y(k) + 1.12), .09, '#3f4247') for p, q, h, k in zip(P, P[1:], H, H[1:])]; [bar('paint', V3(p, Y(h) + .7), V3(p, Y(h) + 1.12), .06, '#3f4247') for p, h in zip(P, H)]
# ── 램프 지붕(둥근 반투명 덮개): 아래 마당 주차장 입구 ──
RC2 = [(1408, 1040), (1394, 1036), (1382, 1024), (1376, 1008), (1378, 992), (1388, 980)]; L = LineString([tuple(p) for p in curvy([(*p, 0) if i in (0, 5) else p for i, p in enumerate(RC2)], 6)[0].coords]); P = np.array(along(L, 3)); T_ = np.gradient(P, axis=0); T_ /= np.hypot(*T_.T)[:, None]; N_ = np.c_[-T_[:, 1], T_[:, 0]]; hw, y0 = 3.9 * S, Y(P0)
for i in range(len(P) - 1):
    for j in range(8):
        t0, t1 = pi * j / 8, pi * (j + 1) / 8; g = lambda k, t: V3(P[k] - N_[k] * hw * cos(t), y0 + 1.5 + 1.5 * sin(t)); q = [g(i, t0), g(i, t1), g(i + 1, t1), g(i + 1, t0)]; c = '#8f979b' if i % 2 else '#a3abae'; quad('paint', *q, None, c); quad('paint', *q[::-1], None, '#6d7478')
    for s in (-1, 1): a, b_ = P[i] + N_[i] * hw * s, P[i + 1] + N_[i + 1] * hw * s; q = [V3(a, y0 - .2), V3(b_, y0 - .2), V3(b_, y0 + 1.5), V3(a, y0 + 1.5)]; quad('gst', *q); quad('gst', *q[::-1])
a, b_ = P[0] - N_[0] * (hw + .8), P[0] + N_[0] * (hw + .8); w = Wall(a, b_); w = w if np.dot(w.n, -T_[0]) > 0 else Wall(b_, a); w.face('paint', .6, w.L - .6, .02, y0 - .4, y0 + 2.7, None, '#101112'); w.box('paint', 0, w.L, -.5, .5, y0 + 2.6, y0 + 3.6, '#33363b', 'frltbk'); [w.box('dgst', s, s + .8, -.5, .5, y0 - .4, y0 + 2.6, None, 'frlk') for s in (0, w.L - .8)]; w.sg('pout', .5, w.L - .5, .53, y0 + 2.8, y0 + 3.4); e = V3(P[-1], 0); PLACED.append(L.buffer(hw + 1.5))
# ── 놀이터·운동장·의자·정자 ──
PLACED += [Point(D(*p)).buffer(4.5) for p in ((1330, 950), (1345, 936), (1523, 1002), (1272, 660))]; slide(*D(1330, 952), .4); swing(*D(1347, 935), .9); slide(*D(1521, 1002), -.8, '#e08a3a', '#8a5a34', '#eceeec'); slide(*D(1270, 660), -1.0, '#c9654f', '#7a5a44', '#c8a878'); swing(*D(1314, 974), .2)
y = Y(P0) + .06; Q = [(1391.5, 992), (1407, 975), (1426, 994), (1411, 1012)]; [bar('paint', V3(D(*a), y), V3(D(*b_), y), .07, '#eef0ec') for a, b_ in zip(Q, Q[1:] + Q[:1])]; a, b_ = D(1399.2, 983.5), D(1418.5, 1003); [bar('paint', V3(p, y), V3(p, y + 1.5), .08, '#5a5f64') for p in (a, b_)]; bar('paint', V3(a, y + 1.45), V3(b_, y + 1.45), .05, '#eef0ec')
C = D_((1390, 992), (1407, 973), (1428, 994), (1411, 1014)); [bar('paint', V3(p, y), V3(p, y + 3.4), .1, '#5d7480') for p in C]
for px, py in ((1338, 818), (1350, 812), (1362, 812), (1356, 830)): f = Fr(*D(px, py), px % 3); y = YG(*D(px, py)); [bar('paint', f(a, 0, y), f(a, 0, y + 1.5), .09, '#5a6d74') for a in (-.7, .7)]; bar('paint', f(-.7, 0, y + 1.5), f(.7, 0, y + 1.5), .09, '#5a6d74'); box3('paint', f, -.12, .12, -.3, .3, y, y + 1.7, '#eef1f3', 'nsewt')
for p in ((1372, 975), (1520, 1072), (1300, 1052)): pavil(*spot(*p, 4))
for px, py, a in ((1300, 940, .8), (1318, 1006, -.8), (1372, 1096, -.9), (1500, 1026, -.4), (1610, 1050, 0), (1340, 640, 0), (1300, 628, .2), (1560, 1032, 0), (1380, 1192, .5), (1414, 1192, -.5)): bench(*spot(px, py, 1.2, 1), a)
# 배롱소공원: 벽돌 화단, 퍼걸러, 돌담
c = PKC; PLACED.append(Point(c).buffer(5.2)); q = [(c[0] + 5 * cos(t), c[1] + 5 * sin(t)) for t in np.linspace(0, 2 * pi, 21)]; y = Y(PKH); [quad('rbrick', V3(b_, y - .2), V3(a, y - .2), V3(a, y + .5), V3(b_, y + .5)) or quad('rbrick', V3(a, y - .2), V3(b_, y - .2), V3(b_, y + .5), V3(a, y + .5)) or tri('grass', V3(a, y + .48), V3(b_, y + .48), V3(c, y + .6), ((0, 0), (.3, 0), (.1, .3))) or tri('grass', V3(b_, y + .48), V3(a, y + .48), V3(c, y + .6), ((0, 0), (.3, 0), (.1, .3))) for a, b_ in zip(q, q[1:])]; [blob(X(c[0]) + R0.uniform(-2, 2), y + .8, Z(c[1]) + R0.uniform(-2, 2), .7, .5, .7, R0.choice(['#b9a35a', '#7a9a4a', '#c95f8a', '#5f8a3c'])) for _ in range(9)]
f = Fr(*D(1414, 1183), .6); y = YG(*D(1412, 1186)); PLACED.append(Point(D(1414, 1183)).buffer(5)); [cyl('paint', *f(a, b_, 0)[::2], y - .4, y + 2.5, .1, n=6, col='#5a3328', cap=False) for a in (-3, 0, 3) for b_ in (-1.1, 1.1)]; [bar('paint', f(a, -1.6, y + 2.6), f(a, 1.6, y + 2.6), .12, '#6a3d2f') for a in np.linspace(-3.4, 3.4, 9)]; [bar('paint', f(-3.6, b_, y + 2.48), f(3.6, b_, y + 2.48), .14, '#4f2c22') for b_ in (-1.1, 1.1)]
for t0, t1 in ((-.9, .2), (2.4, 3.4)): P = [(c[0] + 12.6 * cos(t), c[1] + 12.6 * sin(t)) for t in np.linspace(t0, t1, 9)]; wall2(P, gha(*np.array(P).T), 'gst', -.3, .75, .5)
# 계단 옆 벽돌 단, 무학봉7길·무학봉길 모서리 자전거 거치대
for i in range(6): p = D(1749 + i * 2.2, 986 + i * 2.6); y = YG(*p); [bar('paint', (X(p[0]) - .3, y + a, Z(p[1])), (X(p[0]) + .3, y + b_, Z(p[1])), .06, '#8fa8a0') for a, b_ in ((.0, .75), (.75, .0))]
bench(1757, 1008, .6)
# ── 나무: 적당히 ──
BAD = unary_union([foot(k).buffer(4) for k in PL] + [CHZ] + [r[1].buffer(1.4) for r in REG if r[0] in ('drive', 'lot', 'stair', 'path', 'play', 'court', 'gate', 'plaza', 'under', 'yard', 'corner', 'terr')] + [r[1].buffer(.9) for r in REG if r[0] == 'walk'] + [Polygon(TWR).buffer(3), *PLACED]); TT_ = []
exec(_cut('def plant(', 'I_ = SITE', _pun)); I_ = SITE.buffer(-3.2); DK = DECK.buffer(-2)
plant(DK, 9, ['pine', 'maple', 'round', 'pine'], 9, (.7, .95)); plant(I_.intersection(M7.line.buffer(33)), 46, ['pine', 'ginkgo', 'round', 'pine'], 9, (.6, .85)); plant(I_.intersection(G_((1262, 1160), (1400, 1165), (1590, 1100), (1600, 1160), (1400, 1260), (1250, 1210))), 26, ['pine', 'round', 'maple', 'pine'], 9, (.65, .95)); plant(I_.intersection(G_((1700, 960), (1770, 960), (1770, 1020), (1690, 1060))), 9, ['pine', 'pine', 'round'], 7, (.8, 1.1)); plant(I_.intersection(G_((1170, 1040), (1290, 1040), (1290, 1160), (1170, 1160))), 20, ['pine', 'round', 'pine'], 9, (.7, 1)); plant(I_.intersection(LOW), 42, ['round', 'maple', 'round', 'pine', 'ginkgo'], 11, (.6, .9)); plant(I_.intersection(G_((1170, 590), (1420, 590), (1420, 950), (1170, 950))), 40, ['round', 'round', 'pine', 'maple'], 10, (.6, .9)); print()
KD = I_.difference(BAD)
for i in range(260):
    p = (R0.uniform(*SITE.bounds[::2]), R0.uniform(*SITE.bounds[1::2]))
    if shapely.contains_xy(KD, *p): [bush(p[0] + R0.uniform(-2, 2), p[1] + R0.uniform(-2, 2), R0.uniform(.45, .75), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#c9647f' if i % 6 == 0 else '#5f8a3c'])) for _ in range(3)]
DRV = unary_union([L.buffer(W_ + .2, cap_style=2) for L, _ in LANES.values()] + [RNDZ] + [r[1] for r in REG if r[0] == 'lot'])
for n, (L, f) in LANES.items():
    for k in range(1, int(L.length // 34) + 1): p, q = L.interpolate(k * 34 - 12), L.interpolate(k * 34 - 11); n_ = np.array((-(q.y - p.y), q.x - p.x)) * (1 if k % 2 else -1); c = np.array((p.x, p.y)) + n_ * (W_ + 1.4); shapely.contains_xy(SITE.buffer(-1), *c) and not DRV.contains(Point(c)) and not any(foot(q_).contains(Point(c)) for q_ in PL) and lamp(*c)
for px, py in ((1290, 930), (1290, 1010), (1352, 1075), (1408, 1125), (1490, 1120), (1545, 1035), (1640, 1050), (1380, 1215), (1300, 1176), (1480, 1172)): lamp(*D(*spot(px, py, .8, 1)))
save(os.path.join(OUTD, 'danji.glb'), 'WangsimniXi'); G.clear()
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUTD, 'signs.glb'), 'WangsimniXiSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))
for f in sorted(os.listdir(OUTD)): print(f, round(os.path.getsize(os.path.join(OUTD, f)) / 1e6, 2), 'MB')

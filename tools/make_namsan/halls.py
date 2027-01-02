# 안중근의사기념관 · 남산도서관 · 한양도성 유적전시관 (build.py가 이어서 읽는다)
def frame(L, P): a = atan2(P[1][1] - P[0][1], P[1][0] - P[0][0]); return L.fr(*P[0], a), dist(P[0], P[1]) / S, dist(P[1], P[2]) / S
# ── 안중근의사기념관: 단지동맹 12인을 뜻하는 유리 상자 12개 ──
L = LC['ahn']; M = L.M; f, W_, D_ = frame(L, AHN); y = F_ / S; g = 1.5; bw, bd = (W_ - 3 * g) / 4, (D_ - 2 * g) / 3; H = 9.6
box(M, 'conc', f, -.6, W_ + .6, -.6, D_ + .6, y - .6, y + .12); box(M, 'dglass', f, 1.2, W_ - 1.2, 1.2, D_ - 1.2, y + .1, y + 6.6, '#33474a', 'nsewt')
for i in range(4):
    for j in range(3):
        a0, b0 = i * (bw + g), j * (bd + g); m = 'uclear' if (i, j) == (3, 0) else 'ugl'; u_ = lambda w: [(0, 1), (w / 4.2, 1), (w / 4.2, 0), (0, 0)]
        box(M, m, f, a0, a0 + bw, b0, b0 + bd, y + .5, y + H, None, 'nsew', dict(n=u_(bw), s=u_(bw), e=u_(bd), w=u_(bd))); box(M, 'conc', f, a0 - .05, a0 + bw + .05, b0 - .05, b0 + bd + .05, y, y + .5, None, 'nsew')
        box(M, 'paint', f, a0 - .08, a0 + bw + .08, b0 - .08, b0 + bd + .08, y + H, y + H + .28, '#eef1ef', 'nsewt')
        if (i, j) in ((0, 0), (1, 0), (2, 0), (0, 2)): box(M, 'dglass', f, a0 + .7, a0 + bw - .7, b0 + .7, b0 + bd - .7, y + H + .28, y + H + .36, '#4f8fc4', 't')
        for k in (1, 2): a = a0 + bw * k / 3; box(M, 'paint', f, a - .03, a + .03, b0 - .05, b0 + bd + .05, y + .5, y + H, '#e3ebe8', 'ns')
sgn(L, 's_ahn', f, 3 * (bw + g) + 2.3, -.12, y + H - 2, -1); sgn(L, 's_ahn', L.fr(*AHN[1], atan2(AHN[2][1] - AHN[1][1], AHN[2][0] - AHN[1][0])), 2.4, -.12, y + H - 2.2, -1)
e = L.fr(*AHN[1], atan2(AHN[2][1] - AHN[1][1], AHN[2][0] - AHN[1][0])); a = bd + g + bd / 2                       # 동쪽 입구
box(M, 'paint', e, a - 2.6, a + 2.6, -2.2, .2, y + 3.0, y + 3.3, '#5b6263'); box(M, 'dglass', e, a - 2.2, a + 2.2, -.3, .1, y + .1, y + 3.0, '#a9c4c6', 'nsew'); [box(M, 'paint', e, a + s_ * 2.5 - .1, a + s_ * 2.5 + .1, -2.1, -1.9, y, y + 3.0, '#5b6263', 'nsew') for s_ in (-1, 1)]
def ring(L, x, z, a, y, r, col):                        # 초승달 꼴 조각
    f = L.fr(x, z, a); n = 30; t = [radians(-235 + 290 * i / n) for i in range(n + 1)]; w = [.1 + .52 * sin(pi * i / n) for i in range(n + 1)]; P = [(f(r * cos(v), 0, y + r + .25 + r * sin(v)), q) for v, q in zip(t, w)]
    for (p, a_), (q, b_) in zip(P, P[1:]): bar(L.M, 'bronze', p, np.array(q) + (np.array(q) - p) * .25, (a_ + b_) / 2, col)
c_ = (-6031, 146); y = T / S; box(M, 'gran', L.fr(*c_, .4), -.7, .7, -.5, .5, y, y + .9); ring(L, *c_, .4, y + .8, 1.75, '#6b5644')
for i in range(3): p = [np.array(v, float) for v in ((-6052 + i * 11, 152 + i * 4.6), (-6046 + i * 11, 154.5 + i * 4.6))]; n_ = np.array((9.2, -21.5)) * .45; L.M.up('gran', [L.P(*q, T + .08) for q in (p[0], p[1], p[1] + n_, p[0] + n_)])
rail(L, [(-6064, 158), (-6006, 183)], lambda x, z: T, m='metal', col='#8f9598', pw=.06, rails=(1., .5))
# 생각을 새긴 돌(글자 없는 어록비)과 산책 벤치
for p, a in (((-5996, 142), .5), ((-5990, 150), .8), ((-5987, 160), 1.1)): fr_ = L.fr(*p, a); box(M, 'rock', fr_, -.9, .9, -.28, .28, y - .1, y + 1.9 + Q.uniform(-.3, .4)); box(M, 'gran', fr_, -1.2, 1.2, -.5, .5, y - .1, y + .2)
# ── 남산도서관 ── 위층으로 갈수록 밖으로 나오는 흰 발코니 띠, 벽돌 1층, 올리브색 지붕띠
L = LC['lib']; M = L.M; f, W_, D_ = frame(L, LIB); y = L_ / S; F1, FH = 4.3, 3.75; WH = '#ece9e0'
box(M, 'bbrick', f, 5.2, W_ - 4.4, 3, D_ - 5.2, y, y + F1, None, 'nsew'); box(M, 'lglass', f, 9, W_ - 9, D_ - 5.22, D_ - 5.15, y + 1.2, y + 3.2, None, 's')
for a in np.arange(6.5, W_ - 5, 6.1): c = f(a, D_ - 4.3, 0); cyl(M, 'paint', c[0], c[2], y, y + F1, .34, n=10, col='#6b4636')
for k in range(4):
    i_ = 3.6 - .9 * k; y0 = y + F1 + FH * k; b0 = 1.2; r_ = lambda q: (i_ + q, W_ - i_ - q, b0 + q, D_ - i_ - q)
    a0, a1, c0, c1 = r_(0); box(M, 'paint', f, a0, a1, c0, c1, y0 - .38, y0, WH)                                # 바닥판
    for q in ((a0, a1, c1 - .22, c1), (a0, a1, c0, c0 + .22), (a0, a0 + .22, c0, c1), (a1 - .22, a1, c0, c1)): box(M, 'paint', f, *q, y0, y0 + 1.05, WH, 'nsewt')
    g0, g1, h0, h1 = r_(2.1); box(M, 'lglass', f, g0, g1, h0, h1, y0, y0 + FH - .38, None, 'nsew', {s_: [(0, 1), (w / 9.6, 1), (w / 9.6, 0), (0, 0)] for s_, w in (('n', g1 - g0), ('s', g1 - g0), ('e', h1 - h0), ('w', h1 - h0))})
    for a in np.arange(a0 + 3, a1 - 2, 6.1):
        for b in (c1 - .9, c0 + .9): c = f(a, b, 0); cyl(M, 'paint', c[0], c[2], y0, y0 + FH - .38, .3, n=8, col='#7a5140', top=False)
    for b in np.arange(c0 + 6, c1 - 3, 6.1):
        for a in (a0 + .9, a1 - .9): c = f(a, b, 0); cyl(M, 'paint', c[0], c[2], y0, y0 + FH - .38, .3, n=8, col='#7a5140', top=False)
yr = y + F1 + FH * 4; OL = '#a29a74'; box(M, 'paint', f, 0, W_, 0, D_, yr - .38, yr + 1.75, OL, 'nsew'); box(M, 'paint', f, 0, W_, 0, D_, yr - .4, yr - .38, WH, 'b'); box(M, 'groof', f, .3, W_ - .3, .3, D_ - .3, yr + 1.3, yr + 1.35, None, 't')
for q in ((0, W_, D_ - .3, D_), (0, W_, 0, .3), (0, .3, 0, D_), (W_ - .3, W_, 0, D_)): box(M, 'paint', f, *q, yr + 1.3, yr + 1.76, OL, 'nsewt')
pc = ((-5908 + 5917) / S, (281 - 282) / S); box(M, 'paint', Fr(pc[0], pc[1], atan2(LIB[1][1] - LIB[0][1], LIB[1][0] - LIB[0][0])), -6.5, 6.5, -5, 5, yr + 1.3, yr + 4.9, '#dcd8cc', 'nsew'); box(M, 'groof', Fr(pc[0], pc[1], atan2(LIB[1][1] - LIB[0][1], LIB[1][0] - LIB[0][0])), -6.7, 6.7, -5.2, 5.2, yr + 4.9, yr + 5.2)
sgn(L, 's_lib', f, W_ - 19, D_ + .03, yr + .0, 1, 15)
a0, b0 = W_ - 4.2, D_ - 8.4; box(M, 'dglass', f, a0, a0 + 3.6, b0, b0 + 3.6, y, yr - .4, '#8fb4bb', 'nsew'); [box(M, 'paint', f, a0 + p, a0 + p + .12, b0 - .04, b0 + 3.64, y, yr - .4, '#dfe4e4', 'ns') for p in (0, 1.74, 3.48)]; [box(M, 'paint', f, a0 - .04, a0 + 3.64, b0 - .04, b0 + 3.64, y + q, y + q + .14, '#dfe4e4', 'nsew') for q in np.arange(1.9, yr - y - 1, 1.9)]      # 유리 승강기탑
A0, A1, B0, B1 = W_ + .6, W_ + 16.6, .8, 13.6                                                                    # 세로살 별관
box(M, 'conc', f, A0, A1, B0, B1, y, y + 4.6, None, 'nsew'); box(M, 'paint', f, A0 - .6, A1 + 1.2, B0 - .8, B1 + 1.2, y + 4.6, y + 5.3, WH); box(M, 'dglass', f, A0, A1 + .5, B0, B1 + .5, y + 5.3, y + 11.6, '#50605f', 'nsew'); box(M, 'paint', f, A0 - .6, A1 + 1.2, B0 - .8, B1 + 1.2, y + 11.6, y + 12.7, WH); box(M, 'troof', f, A0 - .4, A1 + 1, B0 - .6, B1 + 1, y + 12.7, y + 12.76, None, 't')
for a in np.arange(A0, A1 + 1.1, .95): [box(M, 'paint', f, a - .13, a + .13, b, b + .75, y + 5.3, y + 11.6, WH, 'nsew') for b in (B1 + .45, B0 - .7)]
for b in np.arange(B0, B1 + 1.1, .95): box(M, 'paint', f, A1 + .45, A1 + 1.2, b - .13, b + .13, y + 5.3, y + 11.6, WH, 'nsew')
box(M, 'paint', f, 23, 38, -15, .9, y, y + 8.2, '#e9e6de', 'nsewt'); box(M, 'lglass', f, 24, 37, -15.06, -15, y + 1.2, y + 3.4, None, 'n'); box(M, 'lglass', f, 24, 37, -15.06, -15, y + 5, y + 7.2, None, 'n'); box(M, 'paint', f, 22.8, 38.2, -15.2, .9, y + 8.2, y + 8.6, '#cfccc2', 'nsewt')
C0, C1, G0, G1 = W_ - 1.2, W_ + 14.6, 17.8, 31; HD = 4.2                                                            # 2층 바깥 마당(남산하늘뜰)과 책등 벽
box(M, 'conc', f, C0, C1, G0, G1, y, y + HD, None, 'nsew'); box(M, 'deckg', f, C0, C1, G0, G1, y + HD, y + HD + .06, None, 't')
M.poly('books', [f(C0 + 1.6, G1 + .05, y + 1.5), f(C0 + 13.6, G1 + .05, y + 1.5), f(C0 + 13.6, G1 + .05, y + 3.8), f(C0 + 1.6, G1 + .05, y + 3.8)], [(0, 1), (1, 1), (1, 0), (0, 0)]); box(M, 'paint', f, C0 + 5.6, C0 + 14, G1 - .1, G1 + .02, y + HD + 1.0, y + HD + 1.12, '#9aa0a2'); sgn(L, 's_lib2', f, C0 + 6, G1 + .04, y + HD + 1.1, 1, 7.5); [box(M, 'paint', f, a - .05, a + .05, G1 - .1, G1, y + HD, y + HD + 1.1, '#9aa0a2') for a in (C0 + 6, C0 + 9.8, C0 + 13.6)]
for q in ((C0 + .3, C0 + 1.4, G0 + 1, G1 - .5), (C0 + 3, C1 - .4, G1 - 1.3, G1 - .4), (C1 - 1.4, C1 - .4, G0 + 4, G1 - 1.4)): box(M, 'wood', f, *q, y + HD, y + HD + .55)
for a, b in [(C0 + .85, v) for v in np.arange(G0 + 2, G1 - 1, 1.5)] + [(v, G1 - .85) for v in np.arange(C0 + 4, C1 - 1, 1.6)] + [(C1 - .9, v) for v in np.arange(G0 + 5, G1 - 2, 1.5)]: c = f(a, b, 0); blob(M, c[0], y + HD + .9, c[2], .6, .55, Q.choice(('#7c9a52', '#a78a4c', '#8a5f6e', '#5f8048')), Q)
for a in (C0 + 5, C0 + 8.5): box(M, 'wood', f, a, a + 2.2, G0 + 6, G0 + 6.9, y + HD + .68, y + HD + .76); [box(M, 'paint', f, a + p, a + p + .08, G0 + 6.1, G0 + 6.8, y + HD, y + HD + .68, '#9aa0a2', 'nsew') for p in (.1, 2)]; [box(M, 'wood', f, a, a + 2.2, b, b + .35, y + HD + .4, y + HD + .46) for b in (G0 + 5.2, G0 + 7.3)]
n_ = 24                                                                                                            # 마당으로 오르는 계단
for i in range(n_): a = C1 + .2 - i * .6; h_ = HD * (i + 1) / n_; box(M, 'gran', f, a - .6, a, B1 + 1.7, G0, y, y + h_, None, 'et')
box(M, 'deckg', f, C0, C1 - 14.2, B1 + 1.7, G0, y + HD, y + HD + .06, None, 't'); box(M, 'conc', f, C0, C1 - 14.2, B1 + 1.7, G0, y, y + HD, None, 'nsew')
box(M, 'dglass', f, C1 + .2, C1 + .28, G0, G1, y + HD, y + HD + 1.1, '#b9cfd2', 'ew'); box(M, 'dglass', f, C0, C1, G1 - .2, G1 - .12, y + HD, y + HD + 1.0, '#b9cfd2', 'ns')
box(M, 'paint', f, C0 - 8, C0, D_ - 7.6, D_ - 1.5, y + 3.2, y + 3.45, '#dfe4e4'); [box(M, 'paint', f, a, a + .14, D_ - 1.8, D_ - 1.66, y, y + 3.2, '#9aa0a2', 'nsew') for a in (C0 - 7.8, C0 - 4, C0 - .3)]; box(M, 'dglass', f, C0 - 7, C0 - 1.4, D_ - 6, D_ - 5.9, y, y + 3.1, '#9fc0c2', 'ns')      # 현관
for i in range(21): c = np.array(LIB[3]) + (np.array(LIB[2]) - LIB[3]) * (i / 20) + np.array((-.48, .88)) * 7.5; SB.contains(Point(c)) and shrub(L, *c, 1.05, Q.choice(('#4f7340', '#5c8148', '#47683a')))
for i in range(13): c = np.array((-5903.5, 335)) + np.array((-2.6, 4.2)) * i; shrub(L, *c, .9, Q.choice(('#4f7340', '#5c8148')))
th_ = atan2(40, 89)                                                                                                # 주차 칸
for i in range(15): p = np.array((-5900, 219.5)) + np.array((cos(th_), sin(th_))) * 4.2 * i; stripe(L, p, p + np.array((-sin(th_), cos(th_))) * 8, .2, L_ + .05)
for i in (1, 2, 4, 6, 7, 9, 12): p = np.array((-5900, 219.5)) + np.array((cos(th_), sin(th_))) * 4.2 * (i + .5) + np.array((-sin(th_), cos(th_))) * 4.2; car(L, *p, th_ + pi / 2, L_, Q.choice(CARC))
# ── 한양도성 유적전시관 ── 골진 반투명 지붕, 흰 철골, 발굴된 성벽과 흙비탈, 관람 데크
L = LC['exh']; M = L.M; WP = '#eef0ef'
def canopy(q, n, hn=7.6, hs=4.8):                       # q = 북서, 북동, 남동, 남서(raw). 북쪽이 높은 외쪽지붕
    NW, NE, SE, SW = [np.array(p, float) for p in q]; fl = lambda p: float(fCAN(*p)[0]); pt = lambda p, h: np.array(L.P(*p, fl(p) + h * S))
    for i in range(n + 1):
        t = i / n; a, b = NW + (NE - NW) * t, SW + (SE - SW) * t; A, B = pt(a, hn), pt(b, hs); a2, b2 = a + (b - a) * .1, b + (a - b) * .1
        for p, h in ((a2, hn - .35), (b2, hs + .05)): c = L.P(*p, fl(p)); cyl(M, 'paint', c[0], c[2], c[1] - .3, c[1] + h, .15, n=8, col=WP, top=False)
        bar(M, 'paint', A - (0, .22, 0), B - (0, .22, 0), .18, WP, .4)
        m0 = pt(a + (b - a) * .1, 2.6 + 2.6); bar(M, 'paint', m0, A + (B - A) * .32 - (0, .3, 0), .1, WP)
        if i < n:
            a1, b1 = NW + (NE - NW) * (i + 1) / n, SW + (SE - SW) * (i + 1) / n; A1_, B1_ = pt(a1, hn), pt(b1, hs); wl = np.linalg.norm(A1_ - A); dl = np.linalg.norm(B - A)
            M.poly('roofc', [B, B1_, A1_, A], [(0, dl / 4.8), (wl / 4.8, dl / 4.8), (wl / 4.8, 0), (0, 0)])
            for v in (.02, .25, .5, .75, .98): bar(M, 'paint', A + (B - A) * v - (0, .08, 0), A1_ + (B1_ - A1_) * v - (0, .08, 0), .1, WP)
canopy(CANO[0], 5); canopy([CANO[1][0], CANO[1][1], CANO[1][2], CANO[1][3]], 14)
def stones(L, line, hf, d0, d1, hmin, hmax, w, m='stone', N=3.1):           # 성벽 유적: 들쭉날쭉한 큰 돌 2~4켜
    l = line; d = d0
    while d < d1:
        c, e = l.interpolate(d), l.interpolate(d + .5); a = atan2(e.y - c.y, e.x - c.x); H_ = Q.uniform(hmin, hmax); h = 0; f = L.fr(c.x, c.y, a); b = hf(c.x, c.y) / S
        while h < H_: t = Q.uniform(.45, .72); k = 0.; ln = N / S; cut_ = Q.uniform(.35, .65) * ln; [box(L.M, m, f, p0 + .02, p1 - .02, -w / 2 + Q.uniform(-.06, .06), w / 2 + Q.uniform(-.08, .08), b + h - (.3 if h == 0 else 0), b + h + t - .02, Q.choice(('#ffffff', '#f0e4cf', '#e2d6c2', '#d8cdbb'))) for p0, p1 in ((0, cut_), (cut_, ln))]; h += t
        d += N
hg = lambda x, z: float(GB.gha(x, z)[0])
wl_ = LineString([(-5886, 133), (-5852, 128.5), (-5742, 184)]); stones(L, wl_, hg, 4, wl_.length - 2, .9, 2.3, 1.5)
nb = 22                                                                                                          # 성벽 뒤 흙비탈
for i in range(nb):
    d = [6 + (wl_.length - 10) * (i + k) / nb for k in (0, 1)]; r_ = []
    for v in d: c, e = wl_.interpolate(v), wl_.interpolate(v + .5); u = np.array((e.x - c.x, e.y - c.y)); u /= np.hypot(*u); nn = np.array((u[1], -u[0])); h = hg(c.x, c.y); r_.append([L.P(*(np.array((c.x, c.y)) + nn * o), h + k_ * S) for o, k_ in ((.9, 1.2), (4.5, 1.9 + .25 * sin(v)), (8.5, 2.3 + .2 * cos(v * .7)), (11.3, -.1))])
    for k in range(3): M.poly('earth', [r_[0][k], r_[1][k], r_[1][k + 1], r_[0][k + 1]])
    if i == 0: M.poly('earth', [r_[0][k] for k in range(4)] + [(r_[0][0][0], r_[0][3][1], r_[0][0][2])])
    if i == nb - 1: M.poly('earth', ([r_[1][k] for k in range(4)] + [(r_[1][0][0], r_[1][3][1], r_[1][0][2])])[::-1])
dk = curve([(-5896, 147), (-5886, 143.5), (-5853, 139), (-5800, 164), (-5748, 190), (-5738, 196)]); nd = 26                  # 관람 데크(바닥에서 0.35m)
dh = lambda x, z: float(fCAN(x, z)[0]) + .45
for i in range(nd): d = [dk.length * (i + k) / nd for k in (0, 1)]; pp = [np.array(dk.interpolate(v).coords[0]) for v in d]; u = (pp[1] - pp[0]) / np.hypot(*(pp[1] - pp[0])); nn = np.array((-u[1], u[0])) * 2.1; q = [pp[0] - nn, pp[0] + nn, pp[1] + nn, pp[1] - nn]; hh = [dh(*pp[0]), dh(*pp[1])]; M.up('deckg', [L.P(*q[0], hh[0]), L.P(*q[1], hh[0]), L.P(*q[2], hh[1]), L.P(*q[3], hh[1])]); [M.poly('deckg', [L.P(*q[a], h1_ - .7), L.P(*q[b], h2_ - .7), L.P(*q[b], h2_), L.P(*q[a], h1_)]) for a, b, h1_, h2_ in ((3, 0, hh[1], hh[0]), (1, 2, hh[0], hh[1]))]
rail(L, list(dk.parallel_offset(2.0, 'left').coords)[3:-3], dh, m='metal', col='#6f7577', pw=.06, rails=(1., .75, .5, .25))
_x = [RUIN.project(p.l.intersection(RUIN).centroid) for p in PB if p.n in ('전시관 고리', '성벽 가로길')]; _c = [8] + sorted(_x) + [RUIN.length + 1]      # 산책로가 지나는 자리는 비운다
for _a, _b in zip(_c, _c[1:]): stones(L, RUIN, hg, _a + (0 if _a == 8 else 5), _b - 5, .7, 1.7, 1.3)
y = 57.4 / S; c = (L.X(-5827), L.Z(113)); n_ = 24                                                                     # 분수대 터
for r0, r1, h0, h1 in ((9.2, 8.6, -.1, .55), (3.0, 2.6, -.1, .8)):
    for i in range(n_): a, b = 2 * pi * i / n_, 2 * pi * (i + 1) / n_; p = lambda r, t, h: (c[0] + r * cos(t), y + h, c[1] + r * sin(t)); M.poly('gran', [p(r0, b, h0), p(r0, a, h0), p(r0, a, h1), p(r0, b, h1)]); M.poly('gran', [p(r0, a, h1), p(r1, a, h1), p(r1, b, h1), p(r0, b, h1)]); M.poly('gran', [p(r1, a, h0), p(r1, b, h0), p(r1, b, h1), p(r1, a, h1)])
cyl(M, 'gran', *c, y, y + 1.5, .5, .35, 10); board(L, -5841, 103, 'b_fount', (-5838, 92)); board(L, -5762, 158, 'b_jos', (-5750, 160)); board(L, -5900, 117, 'b_exh', (-5912, 100), T)
fj = L.fr(-5770.5, 137, atan2(-4, 19)); [cyl(M, 'conc', *fj(a, b, 0)[::2], 58.8 / S, 58.8 / S + .16, .62, n=12, col='#d9d4c8') for a in (-4.4, -1.5, 1.5, 4.4) for b in (-4.4, 0, 4.4)]; rail(L, [(-5786, 127), (-5765, 122.5), (-5755.5, 143.5), (-5777, 152), (-5786, 127)], lambda x, z: 58.8, m='metal', col='#6f7577', pw=.05, rails=(1.,))
for p, a in (((-5845, 96), .1), ((-5806, 105), .5), ((-5722, 142), .5), ((-5690, 226), -.6), ((-5630, 222), .5)): bench(L, *p, a)
for d in (30, 75, 120, 165, 210, 255, 300, 345, 395): P_ = [p for p in PB if p.n == '전시관 윗길'][0]; c_, e_ = P_.l.interpolate(d), P_.l.interpolate(d + .5); u = np.array((e_.x - c_.x, e_.y - c_.y)); u /= np.hypot(*u); lamp(L, c_.x + u[1] * 4.6, c_.y - u[0] * 4.6)

# 따로 넣는 건물 네 개(build.py가 불러 쓴다): 후문 문주·이암요양원·왕십리중앙교회·왕십리도선동주민센터. 저장할 때 건물 가운데를 원점으로 옮긴다
AT_ = {}
def out(name, c, h):                                     # c = raw 가운데, h = raw 바닥 높이
    x, z, y = X(c[0]), Z(c[1]), Y(h)
    for s in G.values(): s[0][:] = [(p[0] - x, p[1] - y, p[2] - z) for p in s[0]]
    AT_[name] = (round(c[0], 1), round(c[1], 1), h); save(os.path.join(OUTD, name + '.glb'), name); G.clear()
def lab(w, k, s0, s1, o, y0, y1): v = btex.b.SIGNS[k]; h = min(y1 - y0, (s1 - s0) * v[1] / v[0]); b_ = h * v[0] / v[1]; m, n = (s0 + s1) / 2, (y0 + y1) / 2; p, r = w.P(m - b_ / 2, o, 0), w.P(m + b_ / 2, o, 0); _sign0(k, (p[0], p[2]), (r[0], r[2]), n - h / 2, n + h / 2, 0)
def roof(P, y, m='conc', col=None):
    V, T_ = earcut(Polygon(P))
    for a, b_, c in T_:
        if (V[b_][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b_][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0: b_, c = c, b_
        tri(m, *[V3(V[i], y) for i in (a, b_, c)], [(V[i][0] / 8, V[i][1] / 8) for i in (a, b_, c)], col)
def sides(P):                                            # 시계(화면) 방향 점 → 바깥 벽들
    P = list(P); g = Polygon(P); R = []
    for a, b_ in zip(P, P[1:] + P[:1]):
        w = Wall(a, b_); m = w.P(w.L / 2, .3, 0)
        R.append(w if not g.contains(Point(m[0] * S + OX, m[2] * S + OZ)) else Wall(b_, a))
    return R
# ════ 후문 문주(마장로 쪽) — 밖에서 보아 왼쪽이 경비실, 오른쪽이 둥근 다리 ════
g = GR.line.interpolate(GR.line.project(Point(D(684, 1186)))); r = GR.line.interpolate(GR.line.project(Point(D(684, 1160)))); n = np.array((g.x - r.x, g.y - r.y)); n /= np.hypot(*n); u = np.array((n[1], -n[0])); c = np.array((g.x, g.y)); y = Y(float(OUT(*(c + u * 14))[0])) - .1
w = Wall(tuple(c - u * 19.2), tuple(c + u * 14.6)); L = w.L; DP = 3.4; H1, H2 = 5.0, 6.5; R_ = 1.9
def arcbar(s0, s1, y1, r, m, o0, o1, t, left=False):      # ㄱ자로 둥글게 꺾인 띠: 기둥(s1 쪽) + 들보
    P = [(s0, y1)] + [(s1 - r + r * sin(a), y1 - r + r * cos(a)) for a in np.linspace(0, pi / 2, 8)] + [(s1, 0)]; I_ = [(s0, y1 - t)] + [(s1 - r + (r - t) * sin(a), y1 - r + (r - t) * cos(a)) for a in np.linspace(0, pi / 2, 8)] + [(s1 - t, 0)]
    f = (lambda s: L_g - s) if left else (lambda s: s)
    for i in range(len(P) - 1):
        a, b_, c_1, d = P[i], P[i + 1], I_[i + 1], I_[i]; q = lambda o: [w.P(f(p[0]), o, y + p[1]) for p in (d, c_1, b_, a)]; F, K2 = q(o1), q(o0)
        if left: F, K2 = F[::-1], K2[::-1]
        quad(m, *F, None); quad(m, *K2[::-1]); e = [(3, 2), (1, 0)] if not left else [(0, 1), (2, 3)]
        for p, r_ in e: quad('grand', F[p], F[r_], K2[r_], K2[p]) if not left else quad('grand', F[r_], F[p], K2[p], K2[r_]); quad('grand', K2[p], K2[r_], F[r_], F[p]) if not left else quad('grand', K2[r_], K2[p], F[p], F[r_])
L_g = L; bs, be = 1.4, 6.6                               # 경비실 자리
arcbar(4.0, L, H2, R_ + .5, 'gran', -DP, 0, 1.45); arcbar(4.0, L - 1.5, H1 + .06, R_ - .3, 'grand', -DP + .6, -.6, .5)
for k, (h, rr, t, o) in enumerate(((H2 + 1.1, 2.7, .5, .35), (H2 + .55, 2.3, .5, .2), (H2 + .02, 1.9, 1.4, .08))): L_g = L; arcbar(L - 8.6 + k * .5, L - .1 - k * .28, h, rr, 'grand' if k < 2 else 'gran', -DP - .1, o, t, True)
w.box('brownp', bs, be, -DP + .3, -.25, y + 2.7, y + H1 + .1, None, 'frltbk'); w.box('grand', bs - .2, be + .3, -DP + .1, -.05, y - .4, y + 2.75, None, 'frltk'); w.pic('shop4', be - 2.6, be - .5, -.02, y + .9, y + 2.0); lab(w, 'info', be - 3.4, be + .1, .0, y + 2.1, y + 2.6); lab(w, 'jm', be - 4.6, be - 3.5, .0, y + 1.3, y + 2.1); w.pic('shop4', bs + .4, be - 1, -DP + .08, y + .9, y + 2.0)
lab(w, 'gate', be + 2.6, L - 2.4, .06, y + H1 + .2, y + H2 - .15); _b = Wall(tuple(c + u * 14.6 + n * -DP * S), tuple(c - u * 19.2 + n * -DP * S))
for k in range(3):                                       # 경비실 옆 물결 아치
    r1 = 3.4 - k * .5; P = [w.P(-.1 - r1 * sin(a), -DP / 2 - .3, y + r1 * cos(a) + .1) for a in np.linspace(0, pi / 2, 9)]; Q = [w.P(-.1 - (r1 - .42) * sin(a), -DP / 2 - .3, y + (r1 - .42) * cos(a) + .1) for a in np.linspace(0, pi / 2, 9)]; sh = np.array((w.n[0] * 1.6, 0, w.n[1] * 1.6))
    for i in range(8):
        a, b_, c_1, d = P[i], P[i + 1], Q[i + 1], Q[i]; up = lambda p: tuple(np.array(p) + sh * (1 - k * .2)); m = 'gran' if k % 2 else 'grand'; quad(m, up(a), up(b_), up(c_1), up(d)); quad(m, d, c_1, b_, a); quad('grand', b_, up(b_), up(a), a); quad('grand', a, up(a), up(b_), b_); quad('grand', d, up(d), up(c_1), c_1); quad('grand', c_1, up(c_1), up(d), d)
for s in (L + .8, L - 3.4, be + 1.4): p = w.P(s, 1.6, 0); cyl('paint', p[0], p[2], y - .1, y + .85, .13, n=8, col='#26282b')
out('후문', c, y * S)
# ════ 이암요양원 ════
y = Y(HN); F = 3.7; x0, x1, y0_, y1_ = 322, 459, 1088, 1138; T5 = 5 * F + .6
tw = [(322, 1090), (346, 1090), (346, 1116), (322, 1116)]; bd = [(346, 1088), (459, 1088), (459, 1138), (340, 1138), (340, 1116), (346, 1116)]
for i, w in enumerate(sides(D_(*tw))):                   # 서쪽 황토색 벽돌 탑
    w.face('ochre', 0, w.L, 0, y - .8, y + T5); [w.box('paint', 0, w.L, -.05, .05, y + h, y + h + .35, '#ddd6c8', 'ftb') for h in (F, 2 * F, 3 * F, 4 * F)]; w.box('paint', -.1, w.L + .1, -.3, .12, y + T5, y + T5 + .3, '#cfc8ba')
    if abs(w.n[0]) > .7 and w.n[0] < 0:
        for f_ in range(2, 5): recess(w, .8, w.L - .8, 1.3, y + f_ * F + .4, y + f_ * F + 3.1, 'ochre'); w.face('ribbon', .8, w.L - .8, -1.3, y + f_ * F + .4, y + f_ * F + 3.1); w.box('paint', .8, w.L - .8, -.05, .05, y + f_ * F + .4, y + f_ * F + 1.4, '#3f8f86', 'ft')
        for f_ in (0, 1): w.face('gwall', .8, w.L - .8, .06, y + f_ * F + .6, y + f_ * F + 3.2)
    if w.n[1] > .7: lab(w, 'nurs', w.L / 2 - .6, w.L / 2 + .6, .1, y + 7.5, y + 15)
roof(D_(*tw), y + T5 + .05)
for w in sides(D_(*bd)):                                 # 본체: 베이지 돌띠 + 띠창, 넓은 처마
    w.face('beige', 0, w.L, 0, y - .8, y + T5)
    if w.L > 8:
        [w.face('ribbon', 1.2, w.L - 1.2, .05, y + f_ * F + 1.3, y + f_ * F + 2.8, ((0, 1), (w.L / 9, 1), (w.L / 9, 0), (0, 0))) for f_ in ((3, 4) if w.n[1] > .7 else (0, 1, 2, 3, 4))]
        if w.n[1] > .7:                                  # 마장로 쪽 정면: 왼쪽 콘크리트 날개벽, 가운데 큰 유리, 검은 현관
            w.face('gwall', .3, 9.2, .06, y + .4, y + 4.4 * F); [w.box('concr', s, s + .75, 0, .9, y - .6, y + 4.7 * F - i * .5, None, 'frlt') for i, s in enumerate((.1, 2.9, 5.7, 8.5))]; w.face('gwall', 12, w.L - 7, .07, y + .3, y + 2.75 * F); w.box('grand', w.L - 14, w.L - 8.6, 0, 2.4, y - .3, y + 5.4, None, 'frltb'); w.pic('shop4', w.L - 13.4, w.L - 9.2, 2.45, y, y + 2.9); lab(w, 'nursh', w.L - 13.4, w.L - 9.2, 2.46, y + 3.2, y + 4.1)
    w.box('paint', -.1, w.L + .1, -.3, .06, y + T5, y + T5 + .9, '#8f8a80', 'f')
for w in sides(D_((338, 1080), (467, 1080), (467, 1146), (338, 1146))): w.box('concr', 0, w.L, -.5, 0, y + T5 + .9, y + T5 + 1.45, None, 'frltbk')
_e = D_((338, 1080), (467, 1080), (467, 1146), (338, 1146)); roof(_e, y + T5 + 1.4); a = [V3(p, y + T5 + .92) for p in _e]; quad('concr', a[0], a[1], a[2], a[3])
for px in (356, 384, 412, 440): bar('paint', V3(D(px, 1138), y + T5 - .3), V3(D(px, 1146), y + T5 + 1.0), .14, '#8f8a80')
for px, py, a in ((358, 1146, 0), (370, 1147, 0), (344, 1147, 0), (384, 1147, 0)): blob(*V3(D(px, py), y + .3), 1.6, .7, 1.0, '#a39a8b'); blob(*V3(D(px + 4, py), y + .8), 1.2, .8, 1.0, '#5f8a3c')
out('이암요양원', D(390, 1113), HN)
# ════ 왕십리중앙교회 ════ q0 서쪽(24길 쪽 위) … 시계 방향
y = Y(HCH); N0, N1, S1, S0 = D_(*CHU); T_c = 27.0
wN, wE, wS, wW = Wall(N1, N0), Wall(S1, N1), Wall(S0, S1), Wall(N0, S0); L = wN.L; LE = wE.L; eb = 9.5             # eb: 동쪽 흰 상자 길이
# 동쪽 1층은 유리로 물러나고 위는 떠 있는 흰 상자
for w, a, b_ in ((wN, 0, eb), (wE, 0, LE), (wS, wS.L - eb, wS.L)): w.face('wpanel', a, b_, 0, y + 4.2, y + 19.5); w.back('wpanel', a, b_, -.3, y + 19, y + 19.5); w.pic('signglass', a, b_, 0, y + 19.5, y + 20.6, round((b_ - a) / 2.2))
wE.pic('gwall', .8, LE - .8, -1.8, y, y + 4.2); wE.bot('wpanel', 0, LE, -eb, 0, y + 4.2); wE.top('conc', 0, LE, -1.8, 0, y + .02); wN.pic('gwall', 1.8, eb, -1.0, y, y + 4.2); wS.pic('gwall', wS.L - eb, wS.L - 1.8, -1.0, y, y + 4.2); wE.top('conc', 0, LE, -eb, 0, y + 19.3); lab(wE, 'chw', 1.0, 9.0, .1, y + 5.0, y + 6.2)
wN.face('gwall', 5.6, 7.4, .05, y + 5.4, y + 19.4); wN.box('paint', 1.6, 5.0, .02, .2, y + 6.4, y + 10.4, '#c9ccce', 'frltb'); wN.face('wpanel', 1.8, 4.8, .22, y + 6.6, y + 10.2)
# 가운데 몸통: 갈색 판, 24길 쪽은 비스듬한 흰 띠와 유리
for w, a, b_ in ((wN, eb, L), (wS, 0, wS.L - eb), (wW, 0, wW.L)): w.face('brownp', a, b_, -.35, y - .5, y + 24)
wE.face('brownp', 0, LE, -eb - .02, y + 19.3, y + 24); roof([tuple(np.array(p)) for p in (N0, tuple(np.array(N0) + (np.array(N1) - N0) * (1 - eb / L)), tuple(np.array(S0) + (np.array(S1) - S0) * (1 - eb / L)), S0)], y + 24)
wN.face('gwall', eb - 1, L - 5, -.3, y, y + 9.6)
def pl(w, P, o, m, col=None): poly(w, P, o, y, m, col)
pl(wN, [(5.4, 0), (8.6, 0), (L - 2.0, 10.6), (L, 10.6), (L, 14.4), (L - 3.6, 14.4)], .12, 'wpanel'); pl(wN, [(6.6, 2.4), (5.0, 1.2), (L - 3.9, 14.6), (L, 14.6), (L, 16.0), (L - 4.4, 16.0)], .06, 'gwall'); pl(wN, [(L - 13.6, 18.6), (L - 10.2, 10.6), (L - 4.6, 16.0), (L, 16.0), (L, T_c + 1), (L - 9.2, T_c + 1)], .2, 'wpanel')
[wN.face('ribbon', L - 8.6 + i * .3, L - 3.4, .26, y + 21.2 + i * 2.2, y + 22.6 + i * 2.2, ((0, 1), (.7, 1), (.7, 0), (0, 0))) for i in range(3)]; wN.face('brownp', L - 5.6, L, .02, y + 4.0, y + 10.6); wN.face('ribbon', L - 4.4, L - 1.2, .06, y + 7.2, y + 8.2, ((0, 1), (.5, 1), (.5, 0), (0, 0))); wN.pic('shop4', L - 5.2, L - .6, .02, y, y + 3.2)
wW.face('wpanel', 0, 3.0, .1, y + 10.6, y + 14.4); wW.face('gwall', 0, 3.0, .12, y + 14.6, y + 16); wW.face('brownp', 0, 6, .02, y - .4, y + T_c - 2); [wW.face('ribbon', 1.0, 4.4, .06, y + h, y + h + .9, ((0, 1), (.5, 1), (.5, 0), (0, 0))) for h in (6.6, 12, 17, 21.5)]
wW.box('wpanel', 6.0, wW.L + .2, -7.5, .5, y - .6, y + T_c + .6, None, 'frltk'); wW.box('wpanel', 6.0, 6.6, -7.5, .5, y + T_c + .6, y + T_c + 2.2, None, 'frltk')      # 남서쪽 흰 탑
p = wW.P(8.0, -2.4, 0); [box3('paint', Fr(p[0] * S + OX, p[2] * S + OZ, -radians(20)), *q, '#c8452e', 'nsewtb') for q in ((-.16, .16, -.16, .16, y + T_c, y + T_c + 6.4), (-1.3, 1.3, -.16, .16, y + T_c + 4.0, y + T_c + 4.32))]
c_ = [wE.P(LE + .3, 1.6, 0), wE.P(-.3, 1.6, 0), wE.P(-.3, -eb - 6, 0), wE.P(LE + .3, -eb - 6, 0)]; h0, h1 = y + 24.4, y + 25.8      # 옥상 갈색 틀 지붕
for a, b_ in zip(c_, c_[1:] + c_[:1]):
    A2, B2 = [np.array((p[0], 0, p[2])) for p in (a, b_)]; q = lambda h, k=0: (tuple(A2 + (0, h, 0)), tuple(B2 + (0, h, 0))); (e0, e1), (f0, f1) = q(h0), q(h1); quad('brownp', e0, e1, f1, f0); quad('brownp', e1, e0, f0, f1)
for h, fl in ((h1, 0), (h0, 1)): qd = [(p[0], h, p[2]) for p in c_]; quad('lattice', *(qd if fl else qd[::-1])); quad('lattice', *(qd[::-1] if fl else qd))
for s in (.6, LE * .5, LE - .6): bar('paint', wE.P(s, -.6, y + 19.3), wE.P(s, 1.0, h0), .3, '#6e4644'); bar('paint', wE.P(s, -.6, h0 - 1.5), wE.P(s, -3.6, y + 19.3), .22, '#6e4644')
f = wW.P(2.5, 3.4, 0)                                    # 서쪽 지하 계단 지붕(파란 글씨 판)
wW.box('paint', .4, 6.0, 1.2, 4.0, y - .3, y + 1.3, '#d99a78', 'frltk'); wW.box('paint', .4, 6.0, 4.0, 4.05, y + .35, y + .6, '#5f8a4a', 'f'); [wW.box('paint', s, s + .08, 1.2, 1.28, y + 1.3, y + 2.6, '#8a8f94', 'frlk') for s in (.4, 3.2, 5.9)]; [quad('paint', *(wW.P(s, o, y + 2.6 + .5 * sin(pi * (o - 1) / 3.2)) for s, o in q)) for i in range(6) for q in ([(.2, 1 + i * .55), (.2, 1 + (i + 1) * .55), (6.2, 1 + (i + 1) * .55), (6.2, 1 + i * .55)], [(6.2, 1 + i * .55), (6.2, 1 + (i + 1) * .55), (.2, 1 + (i + 1) * .55), (.2, 1 + i * .55)])]; lab(wW, 'chwb', .5, 3.0, 4.1, y + 1.5, y + 2.1)
out('왕십리중앙교회', D(891, 460), HCH)
# ════ 왕십리도선동주민센터 ════
y = Y(HG); base = [(738, 1113), (795, 1111), (795, 1197), (738, 1199)]; strip_ = [(795, 1111), (811, 1111), (811, 1217), (795, 1217)]
for w in sides(D_(*base)): w.face('wbig', 0, w.L, 0, y - .6, y + 10.2); n = int(w.L // 3.2); g_ = w.L / n; [(w.pic('winc', i * g_ + .8, i * g_ + 1.9, .05, y + h, y + h + 1.7)) for i in range(n) for h in (1.1, 5.2) if (i * 7 + int(h)) % 4]; w.face('ribbon', .6, w.L - .6, -.9, y + 10.2, y + 12.2, ((0, 1), (w.L / 9, 1), (w.L / 9, 0), (0, 0))); w.top('conc', 0, w.L, -1, 0, y + 10.2)
up = [(733, 1108), (795, 1106), (795, 1204), (733, 1206)]
for w in sides(D_(*up)): w.face('hexw', 0, w.L, 0, y + 12.2, y + 23.6); w.box('paint', 0, w.L, -.3, .06, y + 23.6, y + 23.9, '#d9dbdb'); w.back('wbig', 0, w.L, -.3, y + 22.9, y + 23.6)
a = [V3(p, y + 12.2) for p in D_(*up)]; quad('wbig', *a); roof(D_(*up), y + 23.0, 'grass')
for w in sides(D_(*strip_)):
    w.face('wbig', 0, w.L, 0, y - .6, y + 19.5); w.back('wbig', 0, w.L, -.3, y + 18.8, y + 19.5); w.box('paint', 0, w.L, -.3, .06, y + 19.5, y + 19.8, '#d9dbdb')
    if w.L > 20:                                         # 마장로19길 쪽: 세로 틈창, 물결처럼 휜 흰 벽, 간판
        for i in range(9): s = 7 + i * 3.3; w.pic('winc', s, s + .9, .05, y + 4.8, y + 9.4, 1)
        m = 16; P = [(1 + (w.L - 9) * i / m, .5 + .9 * sin(i / m * 2 * pi * 1.4) ** 2) for i in range(m + 1)]
        for (s0, o0), (s1, o1) in zip(P, P[1:]): quad('wbig', w.P(s0, o0, y + 11), w.P(s1, o1, y + 11), w.P(s1, o1, y + 20.6), w.P(s0, o0, y + 20.6)); quad('wbig', w.P(s1, o1, y + 11), w.P(s0, o0, y + 11), w.P(s0, o0, y + 20.6), w.P(s1, o1, y + 20.6))
        for i in range(0, m, 2): s0, o0 = P[i]; [w.face('gwall', s0 + .5, s0 + 1.5, o0 + .12, y + h, y + h + 2.2) for h in (12.4, 16.4)]
        lab(w, 'gu', 9, 17.5, .1, y + 3.7, y + 4.7); lab(w, 'kids', w.L - 11, w.L - 5, .1, y + 3.1, y + 3.8); w.pic('shop4', 1.0, 7.4, .06, y, y + 2.9, 2); w.box('paint', .6, 8, 0, 1.6, y + 2.95, y + 3.15, '#e4e6e6'); w.box('paint', w.L - 4, w.L - 2.2, .2, 1.4, y - .2, y + 2.4, '#2f7ac8', 'frlt'); lab(w, 'kiosk', w.L - 3.9, w.L - 2.3, 1.43, y + .1, y + 2.3)
    if w.n[1] > .7: w.pic('shop4', .8, w.L - .8, .06, y, y + 2.9)
roof(D_(*strip_), y + 19.0); st = [(797, 1194), (811.6, 1194), (811.6, 1218), (797, 1218)]
for w in sides(D_(*st)): w.face('gwall', 0, w.L, .12, y + 4.6, y + 25.6); w.box('paint', 0, w.L, -.2, .16, y + 25.6, y + 25.9, '#e4e7e8'); [w.box('paint', s - .08, s + .08, .1, .2, y + 4.6, y + 25.6, '#e4e7e8', 'frl') for s in (.1, w.L - .1)]; w.n[1] > .7 and [lab(w, k, .3, w.L - .3, .2, y + h, y + h + .7) for k, h in (('lib', 9.6), ('day', 13.4), ('old', 17.2))]; w.n[0] > .7 and [lab(w, k, .4, w.L - .4, .2, y + h, y + h + .8) for k, h in (('lib', 9.6), ('day', 13.4), ('old', 17.2))]
roof(D_(*st), y + 25.4)
an = [(743, 1199), (772, 1199), (768, 1236), (741, 1234)]; A3 = D_(*an); hN, hS = 11.4, 7.6      # 남서쪽 사선 지붕 별관
for i, w in enumerate(sides(A3)):
    if w.n[1] > .7: w.face('wbig', 0, w.L, 0, y - .6, y + .8); w.face('gwall', 0, w.L, .02, y + .8, y + hS); lab(w, 'gu2', 1, w.L - 1, .1, y + hS - 1.2, y + hS - .4)
    elif w.n[1] < -.7: continue
    else: lo = w.a[1] > w.P(w.L, 0, 0)[2]; h = (hS, hN) if lo else (hN, hS); t = TX['wbig'][1]; quad('wbig', w.P(0, 0, y - .6), w.P(w.L, 0, y - .6), w.P(w.L, 0, y + h[1]), w.P(0, 0, y + h[0]), ((0, .1), (w.L / t[0], .1), (w.L / t[0], -h[1] / t[1]), (0, -h[0] / t[1])))
quad('paint', V3(A3[3], y + hS), V3(A3[2], y + hS), V3(A3[1], y + hN), V3(A3[0], y + hN), None, '#cfd3d4')
f = Fr(*D(782, 1238), 0); g_ = y; [cyl('paint', *f(a, 0, 0)[::2], g_ - .3, g_ + 7.5, .05, n=6, col='#d9dcde') for a in (0, 1.6, 3.2)]; [box3('paint', f, a + .05, a + 1.2, -.02, .02, g_ + 6.4, g_ + 7.3, c, 'nsewtb') for a, c in ((0, '#f4f4f2'), (1.6, '#4a8a4a'), (3.2, '#3f6fc0'))]
c = D(756, 1246); f = Fr(*c); g_ = Y(float(OUT(*c)[0])); box3('paint', f, -.6, .6, -.1, .1, g_, g_ + 2.1, '#2f3338', 'nsewt'); [(lambda p, r: _sign0('pole', (p[0], p[2]), (r[0], r[2]), g_ + .1, g_ + 2.08, 0))(f(-s * .6, s * .12, 0), f(s * .6, s * .12, 0)) for s in (1, -1)]
out('주민센터', D(774, 1168), HG); json.dump(AT_, open(os.path.join(HERE2, 'bldg_at.json'), 'w'), ensure_ascii=False, indent=0)

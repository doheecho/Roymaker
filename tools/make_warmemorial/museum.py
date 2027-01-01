# 전쟁기념관 본관·회랑·광장·앞뜰 기념물. 배치는 스카이뷰, 겉모습은 로드뷰(이태원로·주차장)와 공개 사진
from mk import *
ST_, ST2, STD, COP, GLB_ = '#d9cfbf', '#cfc5b4', '#a89f90', '#86a898', ['#4f6f80', '#5f8090', '#42606e', '#6f919d']
Y0 = Y(PL + LIFT)
def stone(w, a, b, y0, y1, col=ST_, tile=(1.5, .75), o=0): w.f('v_st', a, b, o, y0, y1, col, tile)
def strip(w, y0, y1, bay=5.2, dep=.9, s0=0, s1=None):     # 지붕 밑 띠창: 안으로 들어간 유리 + 짧은 기둥
    s1 = w.L if s1 is None else s1; n = max(1, round((s1 - s0) / bay)); st = (s1 - s0) / n; P = w.P
    quad('v_pl', P(s0, 0, y0), P(s1, 0, y0), P(s1, -dep, y0), P(s0, -dep, y0), None, L3(ST2)); quad('v_pl', P(s0, -dep, y1), P(s1, -dep, y1), P(s1, 0, y1), P(s0, 0, y1), None, L3(ST2, .6)); [quad('v_pl', P(s, o0, y0), P(s, o1, y0), P(s, o1, y1), P(s, o0, y1), None, L3(ST2, .8)) for s, o0, o1 in ((s0, 0, -dep), (s1, -dep, 0))]
    for i in range(n):
        a, b = s0 + i * st, s0 + (i + 1) * st; m = 3; [w.gl(a + (b - a) * j / m, a + (b - a) * (j + 1) / m, -dep, y0, y1, pick(GLB_)) for j in range(m)]; frame(w, a, b, -dep, y0, y1, '#3f4a50', .08, m, (y0 + (y1 - y0) * .62,))
    for i in range(1, n): c = P(s0 + i * st, -.35, 0); cyl('v_pl', c[0], c[2], y0, y1, .42, n=14, col=ST_, cap=False); w.box('v_pl', s0 + i * st - .6, s0 + i * st + .6, -.9, .12, y0 - .55, y0, ST2, 'frltb')
def crown(w, y0, y1, holes=True):                        # 윗벽 + 작은 네모 구멍 줄
    stone(w, 0, w.L, y0, y1); w.box('v_pl', -.15, w.L + .15, 0, .22, y1 - .45, y1, ST2, 'frltb'); w.box('v_pl', 0, w.L, 0, .12, y0, y0 + .3, ST2, 'frltb')
    if holes: n = max(1, round(w.L / 3.0)); [w.box('v_pl', w.L * (i + .5) / n - .4, w.L * (i + .5) / n + .4, .02, .1, y1 - 1.45, y1 - .75, STD, 'frltb') for i in range(n)]
def fins(w, y0, yb, yt):                                 # 앞면 아래: 촘촘한 세로 돌기둥과 그 사이 좁은 창
    w.f('v_st', 0, w.L, -.7, y0, yb, '#9c9486', (1.5, .75)); n = max(2, round(w.L / 1.9)); st = w.L / n
    for i in range(n + 1): c = i * st; w.box('v_st', max(0, c - .42), min(w.L, c + .42), -.7, 0, y0 + .9, yb, vary(ST_, .03), 'frl', (1.5, .75))
    for i in range(n): c = (i + .5) * st; w.gl(c - .32, c + .32, -.66, y0 + 2.2, yb - 1.1, pick(GLB_))
    w.box('v_st', 0, w.L, -.7, .25, y0 - 1.2, y0 + .9, ST2, 'frlt', (1.5, .75)); stone(w, 0, w.L, yb, yt); w.box('v_pl', 0, w.L, 0, .18, yb - .1, yb + .35, ST2, 'frltb')
def rust(w, y0, y1): w.f('v_rk', 0, w.L, .12, y0 - 1.4, y1, '#cfc4b2'); [w.box('v_pl', 0, w.L, .12, .2, y0 + k * 1.05, y0 + k * 1.05 + .07, '#8f8677', 'fb') for k in range(int((y1 - y0) / 1.05) + 1)]; w.box('v_pl', 0, w.L, 0, .3, y1, y1 + .3, ST2, 'frltb')
def wing(g, H, front=(0, 1), low_=8.2, tight=None):      # 전시동 한 채
    for w in Ws(g, 1):
        w.y0 = Y0; d = w.n[0] * sin(AL) * front[1] + w.n[1] * cos(AL) * front[1]
        if d > .8: fins(w, Y0, Y0 + 11.2, Y0 + 13.1)
        else: rust(w, Y0, Y0 + low_); stone(w, 0, w.L, Y0 + low_, Y0 + 13.1)
        strip(w, Y0 + 13.1, Y0 + 16.4); crown(w, Y0 + 16.4, Y0 + H)
    parapet(g, Y0 + H, .7, ST2, .5, fcol='#a9a59b')
def hole(g, y, d=5): flat('paint', g, y + .05, '#23282b'); [w.box('v_pl', 0, w.L, -.35, .35, y, y + .7, ST2, 'fkrlt') for w in Ws(g)]; [w.f('v_gl', .2, w.L - .2, -.1, y - .01, y + .0, '#33444c') for w in Ws(g)]
def saw(u0, v0, u1, v1, n, y, along='v'):                # 톱니 천창
    f = UF(0, 0)
    for i in range(n):
        if along == 'v': a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; m = a + (b - a) * .3; Q = lambda p, q, h: f(p, q, y + h); lo, hi = v0, v1
        else: a, b = v0 + (v1 - v0) * i / n, v0 + (v1 - v0) * (i + 1) / n; m = a + (b - a) * .3; Q = lambda p, q, h: f(q, p, y + h); lo, hi = u0, u1
        S_ = [(Q(a, lo, .3), Q(a, hi, .3), Q(m, hi, 2.3), Q(m, lo, 2.3), 'v_gl', '#8fa9ae'), (Q(m, lo, 2.3), Q(m, hi, 2.3), Q(b, hi, .3), Q(b, lo, .3), 'v_pl', '#a39a7f')]
        for p0, p1, p2, p3, m_, c in S_: q = (p0, p1, p2, p3); nn = np.cross(np.subtract(p1, p0), np.subtract(p2, p0)); quad(m_, *(q if nn[1] > 0 else q[::-1]), None, L3(c))
        for e, s in ((lo, 1), (hi, -1)): t3 = [Q(a, e, .3), Q(m, e, 2.3), Q(b, e, .3)]; tri('v_pl', *t3, ((0, 0),) * 3, L3(ST2)); tri('v_pl', *t3[::-1], ((0, 0),) * 3, L3(ST2))
def flagpole(p, y, h, i, side=0, big=1.0):               # 깃대와 깃발
    x, z = p; cyl('paint', x, z, y, y + h, .07 * big, .04 * big, 7, '#e6e8ea', False); ball('paint', (x, y + h + .08, z), .12 * big, '#d8b04a', 6, 3); L, H_ = 2.1 * big, 1.35 * big; u0, v0 = (i % 6) / 6, (i // 6 % 4) / 4; n = 4; a = AL + .35 + side; q = random.Random(i * 7 + side)
    P = [(x + cos(a) * L * j / n + .12 * big * sin(j * 1.7 + i) * sin(a), z - sin(a) * L * j / n + .16 * big * sin(j * 1.7 + i) * cos(a), -.10 * big * j) for j in range(n + 1)]
    for j in range(n):
        A_, B_ = P[j], P[j + 1]; yt = y + h - .1; e = [(A_[0], yt - H_ + A_[2], A_[1]), (B_[0], yt - H_ + B_[2], B_[1]), (B_[0], yt + B_[2], B_[1]), (A_[0], yt + A_[2], A_[1])]; uu = [(u0 + j / n / 6, v0 + .25), (u0 + (j + 1) / n / 6, v0 + .25), (u0 + (j + 1) / n / 6, v0), (u0 + j / n / 6, v0)]; quad('flags', *e, uu); quad('flags', *e[::-1], uu[::-1])
def museum():
    H = 20.
    # 네 날개(북서·남서·북동·남동)와 가운데 낮은 지붕
    NW, SW, NE, SE_ = UB(-72, -143, -17, -117.2), UB(-72, -90, -19.6, -64), UB(19, -143, 72.5, -127), UB(19, -84, 73, -67)
    for g in (NW, SW, NE, SE_): wing(g, H)
    for g, h in ((UB(-72, -117.2, -15, -90), 18.5), (UB(19, -127, 41, -84), 18.5), (UB(41, -127, 76, -88), 19.2)):
        for w in Ws(g, 1): rust(w, Y0, Y0 + 8.2); stone(w, 0, w.L, Y0 + 8.2, Y0 + h)
        parapet(g, Y0 + h, .6, ST2, .4, fcol='#b4b6b2' if g.area < 2e3 else '#a9a59b')
    saw(-53, -115, -23, -93, 5, Y0 + 18.5); saw(21, -125, 39, -86, 7, Y0 + 18.5, 'u'); hole(UB(54, -112.5, 63, -103), Y0 + 19.2)
    for u, v in ((-52, -132), (-31, -132), (-51, -84), (-30, -84)): hole(UB(u - 2.4, v - 5, u + 2.4, v + 5), Y0 + H)
    # 서쪽 사무동(큰 격자 유리창 6층)과 입구 차양
    g = UB(-81.5, -112.5, -58.5, -90.5); yA = Y(float(gh(*UR(-84, -101)))); HA = Y0 + 22
    for w in Ws(g, 2):
        w.y0 = yA; d = w.n[0]; rust(w, yA, yA + 1.2); nb = max(1, round(w.L / 5.6)); stone(w, 0, w.L, yA + 1.5, yA + 5.2)
        punch(w, yA + 5.2, 5, (HA - 1.4 - yA - 5.2) / 5, nb, 4.5, 2.75, .5, .35, ST_, (1.5, .75), ['#7fa9a8', '#6c9698', '#8fb8b4', '#5f8890'], '#e9ecea', 4, (.5,)); crown(w, HA - 1.4, HA)
    parapet(g, HA, .7, ST2, .5); hut(UB(-76, -109, -69, -94), HA, 2.6, '#c9c4b8'); f = UF(-92, -101)
    yc = yA + 4.3; box3('v_pl', f, -8.5, 10.5, -9, 9, yc, yc + .9, L3('#3f454a'), 'nsewtb'); [cyl('v_pl', *(lambda p: (p[0], p[2]))(f(a, b, 0)), yA - 1, yc, .45, n=14, col='#d3cabb', cap=False) for a in (-7.2,) for b in (-7.4, 7.4)]; w = toward(Ws(g), (-cos(AL), sin(AL)), 10); lobby(w, yA + .02, yA + 4.2, .06, 3, w.L - 3, 2.2, (2.6,), door=(.35, .65))
    # 가운데: 사각 몸체 → 둥근 북 → 낮은 돔
    g = UB(-15.5, -121, 15, -90.5)
    for w in Ws(g): stone(w, 0, w.L, Y0, Y0 + 22.5); crown(w, Y0 + 19.6, Y0 + 22.5)
    parapet(g, Y0 + 22.5, .8, ST2, .5); c = UR(0, -105); x, z = X(c[0]), Z(c[1]); cyl('v_pl', x, z, Y0 + 22.5, Y0 + 24.2, 13.4, n=48, col=ST2); cyl('v_pl', x, z, Y0 + 24.2, Y0 + 26.6, 12.4, n=48, col='#5d6a6e', cap=False)
    for i in range(24): a = i * pi / 12; cyl('v_pl', x + 12.5 * cos(a), z + 12.5 * sin(a), Y0 + 24.2, Y0 + 26.6, .34, n=8, col=ST_, cap=False)
    cyl('v_pl', x, z, Y0 + 26.6, Y0 + 27.6, 13.3, n=48, col=ST_, cap=False); flat('v_pl', UC(0, -105, 13.3).difference(UC(0, -105, 9.6)), Y0 + 27.6, '#cfcabd'); cyl('v_pl', x, z, Y0 + 27.6, Y0 + 28.3, 9.9, n=48, col='#b9bdb2', cap=False)
    n = 48; loft('v_pl', [[(x + cos(i * 2 * pi / n) * r, Y0 + y, z - sin(i * 2 * pi / n) * r) for i in range(n)] for r, y in ((9.9, 28.3), (9.2, 29.6), (7.6, 30.9), (5.2, 31.9), (2.6, 32.5), (1.2, 32.6))], '#8d978c'); [bar('v_pl', (x + cos(a) * 9.7, Y0 + 28.6, z + sin(a) * 9.7), (x + cos(a) * 5.2, Y0 + 32.0, z + sin(a) * 5.2), .16, L3('#a3aba0')) for a in np.arange(0, 2 * pi, pi / 12)]; cyl('v_pl', x, z, Y0 + 32.5, Y0 + 33.2, 1.3, n=18, col='#c9c6ba'); flagpole((x, z), Y0 + 33.2, 7, 0, big=1.6)
    # 앞 현관: 두 돌탑 사이에 배 모양 구리 차양
    yT = Y0 + 25
    for u0, u1 in ((-20, -10.8), (10, 19.2)):
        g = UB(u0, -92, u1, -57)
        for w in Ws(g):
            w.y0 = Y0; rust(w, Y0, Y0 + 3); stone(w, 0, w.L, Y0 + 3, yT - 2.6); crown(w, yT - 2.6, yT); n = 4 if w.L < 12 else 9; [(w.box('v_pl', w.L * (i + .5) / n - .6, w.L * (i + .5) / n + .6, 0, .12, yT - 4.9, yT - 3.5, ST2, 'frltb'), w.gl(w.L * (i + .5) / n - .42, w.L * (i + .5) / n + .42, .14, yT - 4.7, yT - 3.7, '#33444c')) for i in range(n)]
        parapet(g, yT, .6, ST2, .5)
    f = UF(-.4, 0); n = 14; m = 10; P_ = lambda i, j: (lambda s, t: f(-10.2 + 20.4 * s, -74 + 18.5 * t + 1.6 * (1 - (2 * s - 1) ** 2) * t, Y0 + 9.2 + 9.4 * (1 - sqrt(max(0, 1 - t ** 2))) + 1.5 * (2 * s - 1) ** 2 * t))(i / n, j / m)
    for i in range(n):
        for j in range(m): q = (P_(i, j), P_(i + 1, j), P_(i + 1, j + 1), P_(i, j + 1)); quad('v_pl', *q, None, L3(COP, .82)); quad('v_pl', *[(p[0], p[1] + .5, p[2]) for p in q[::-1]], None, L3('#9fb9ad'))
    [[bar('v_pl', P_(i, j), P_(i, j + 1), .14, L3('#6d9182')) for j in range(m)] for i in range(0, n + 1)]; E_ = [P_(i, m) for i in range(n + 1)]; [quad('v_pl', a, b, (b[0], b[1] + 1.5, b[2]), (a[0], a[1] + 1.5, a[2]), None, L3('#dfe3da')) for a, b in zip(E_, E_[1:])]
    box3('v_st', f, -10.4, 10.4, -76, -72, Y0 + 18.4, yT, L3(ST_), 'nst'); box3('v_st', f, -10.4, 10.4, -72.2, -57.6, Y0 + 20.6, Y0 + 22.2, L3(ST_), 'nsewtb'); w = Wall(*[(p[0], p[2]) for p in (f(-10.2, -73.9, 0), f(10.2, -73.9, 0))]); curtain(w, Y0, 3, 3.3, 1.7, [(1, GLB_, 1)], '#3a4448', rd=.14, md=.16, lit=0); doors(w, 7, Y0, .15, 2.8, 4); doors(w, 13.4, Y0, .15, 2.8, 4)
    w = Wall(*[(p[0], p[2]) for p in (f(-10.2, -57.5, 0), f(10.2, -57.5, 0))]); put('wmName', w, .5, Y0 + 20.9, W=7.4, o=.1, shop='전쟁기념관', deep=3)
    w1 = UG((-10.4, -57.5), (9.6, -57.5), (9.6, -56.2), (-10.4, -56.2)); flat('gran', UB(-10.4, -76, 9.6, -57.5), Y0 + .05)
    for u in (-27, -23.5, 22.5, 26): f2 = UF(u, -58.6); pipe('paint', f2(0, 0, Y0), f2(0, 0, Y0 + 9), .09, .06, 7, '#dfe2e4')
    # 앞쪽 낮은 테라스와 동쪽 굽은 벽
    for g in (UB(-61, -64, -20, -53.5), UB(19.2, -67, 73, -54)): [(stone(w, 0, w.L, Y0 - .6, Y0 + 4.6), w.box('v_pl', -.1, w.L + .1, 0, .2, Y0 + 4.3, Y0 + 4.9, ST2, 'frltb')) for w in Ws(g)]; flat('v_pl', g, Y0 + 4.6, '#77787a'); [w.box('v_pl', 0, w.L, -.35, .0, Y0 + 4.6, Y0 + 5.5, ST_, 'fkt') for w in Ws(g)]
    P = [(72.6 + 9.0 * sin(pi * t) + 2.6 * t, -139 + 60 * t) for t in np.linspace(0, 1, 15)]; Q = [(u - 1.0, v) for u, v in P]; g = UG(*P, *Q[::-1]); g = max(geoms(g), key=lambda q: q.area); [(stone(w, 0, w.L, Y0 - .8, Y0 + 12.5), w.box('v_pl', 0, w.L, 0, .12, Y0 + 11.9, Y0 + 12.5, ST2, 'frltb'), w.L > 2 and w.gl(w.L / 2 - .5, w.L / 2 + .5, .05, Y0 + 2, Y0 + 9, '#6d8b95')) for w in Ws(g)]; flat('v_pl', g, Y0 + 12.5, '#e9e7df')
    # 호국추모실(뒤쪽 둥근 건물)
    g = UB(-18, -179, 16, -143)
    for w in Ws(g): rust(w, Y0, Y0 + 6); stone(w, 0, w.L, Y0 + 6, Y0 + 13); crown(w, Y0 + 11, Y0 + 13, False)
    parapet(g, Y0 + 13, .6, ST2, .5); g = UB(-4.5, -150, 6, -121); [w.f('v_gl', 0, w.L, 0, Y0 + 8, Y0 + 15.5, '#9fb0b4') for w in Ws(g)]; flat('v_gl', g, Y0 + 15.5, '#a9b6b8'); x, z = X(UR(-.6, -160)[0]), Z(UR(-.6, -160)[1]); n = 44
    for r0, r1, y in ((14.4, 13.5, 16.2),): cyl('v_pl', x, z, Y0 + 13, Y0 + y, r0, n=n, col=ST_, cap=False); flat('v_pl', UC(-.6, -160, r0).difference(UC(-.6, -160, r1)), Y0 + y, '#eeece4'); loft('v_pl', [[(x + cos(i * 2 * pi / n) * r, yy, z + sin(i * 2 * pi / n) * r) for i in range(n)] for r, yy in ((r1, Y0 + y), (r1, Y0 + 13.1))], '#c9c2b4', False)
    loft('v_pl', [[(x + cos(i * 2 * pi / n) * r, Y0 + yy, z - sin(i * 2 * pi / n) * r) for i in range(n)] for r, yy in ((9.6, 13.1), (9.4, 14.2), (4.2, 16.8), (4.2, 17.6), (3.0, 17.6), (2.9, 16.9))], '#5d6260'); cyl('v_gl', x, z, Y0 + 16.9, Y0 + 17.2, 2.9, n=20, col='#dfe8ea')
    # 지붕 위 참전국 깃발: 앞면을 따라 한 줄
    for s in (-1, 1): [flagpole((X(UR(s * (22.5 + 4.6 * i), -64.8 if s < 0 else -67.8)[0]), Z(UR(s * (22.5 + 4.6 * i), -64.8 if s < 0 else -67.8)[1])), Y0 + 20.6, 5.2, 1 + (i + (11 if s > 0 else 0)) % 23) for i in range(11)]
def gallery(s):                                          # 회랑: 전사자명비가 늘어선 기둥 복도 + 네모 정자 셋
    u0, u1 = s * 67.6 - 4.9, s * 67.6 + 4.9; f = UF(s * 67.6, 0); y = Y0 + .5; yb = Y(WL) - .6; g = UB(u0 - .6, -62, u1 + .6, 50)
    for w in Ws(g): w.y0 = yb; w.f('v_st', 0, w.L, 0, yb, y, ST2, (1.5, .75)); w.box('v_pl', 0, w.L, 0, .25, y - .3, y, ST_, 'frltb')
    flat('gran', g, y); N = 24; V = [v for v in np.arange(-49.5, 38.5, 3.9) if abs(v - .6) > 5.6]
    for v in V:
        for e in (-1, 1):
            a = e * 4.15; box3('v_st', f, a - .75, a + .75, v - .6, v + .6, y, y + 9.2, L3(vary(ST_, .03)), 'nsew'); box3('v_pl', f, a - .95, a + .95, v - .8, v + .8, y, y + .8, L3(ST2), 'nsewt'); box3('v_pl', f, a - .9, a + .9, v - .75, v + .75, y + 8.6, y + 9.2, L3(ST2), 'nsewb')
            m = v + 1.95
            if min(abs(m - q) for q in (-57, .6, 44)) > 6.3:      # 기둥 사이 검은 명비
                box3('v_pl', f, a - .32, a + .32, m - .95, m + .95, y, y + .7, L3('#5d5b58'), 'nsewt'); box3('paint', f, a - .14, a + .14, m - .85, m + .85, y + .7, y + 3.5, '#1f2023', 'nst')
                for d in (1, -1): q = [f(a + .15 * d, m + .85 * d, y + .7), f(a + .15 * d, m - .85 * d, y + .7), f(a + .15 * d, m - .85 * d, y + 3.5), f(a + .15 * d, m + .85 * d, y + 3.5)]; quad('names', *q, ((0, 1), (1, 1), (1, 0), (0, 0)))
    for a0, a1, v0, v1, yy0, yy1, c in ((-5.1, 5.1, -52, 39, y + 9.2, y + 10.9, ST_), (-5.5, 5.5, -52, 39, y + 10.9, y + 11.5, ST2)): box3('v_st', f, a0, a1, v0, v1, yy0, yy1, L3(c), 'nsewtb')
    flat('v_pl', UB(u0 - .3, -52, u1 + .3, 39), y + 11.52, '#a7a08c'); [bar('v_pl', f(-3.5 * e, v, y + 11.6), f(3.5 * e, v + 13, y + 11.6), .22, L3('#d8cba9')) for v, e in ((-50, 1), (-37, -1), (-24, 1), (8, 1), (21, -1))]
    for vc in (-57, .6, 44):
        for a in (-1, 1):
            for b in (-1, 1):
                box3('v_st', f, a * 4.5 - .8, a * 4.5 + .8, vc + b * 4.5 - .8, vc + b * 4.5 + .8, y, y + 12.2, L3(ST_), 'nsew'); [cyl('v_pl', *(lambda p: (p[0], p[2]))(f(p_, vc + q_, 0)), y, y + 10.4, .48, n=16, col=vary('#e0d6c4', .02), cap=False) for p_, q_ in ((a * 2.9, b * 4.7), (a * 4.7, b * 2.9))]
        box3('v_st', f, -5.3, 5.3, vc - 5.3, vc + 5.3, y + 10.4, y + 13.4, L3(ST_), 'nsewb'); box3('v_pl', f, -5.7, 5.7, vc - 5.7, vc + 5.7, y + 13.4, y + 14.0, L3(ST2), 'nsewtb')
        for r_ in (0, pi / 2): f3 = f.sub(0, vc, r_); ac = [(-4.9, y + 14.0)] + [(4.9 * -cos(t), y + 14.0 + 1.7 * sin(t)) for t in np.linspace(.18, pi - .18, 12)] + [(4.9, y + 14.0)]; [prism('v_st', f3, ac, b - .35, b + .35, ST_) for b in (-5.0, 5.0)]
        q = f(0, vc, 0); cyl('v_pl', q[0], q[2], y + 14, y + 14.5, 3.6, n=30, col='#dcd6c8'); cyl('v_gl', q[0], q[2], y + 14.5, y + 14.7, 2.9, 2.2, 30, '#6d8086'); ball('paint', f(0, vc, y + 9.9), .35, '#f0e2b8', 8, 4)
    w = None; [lamp_(f(0, v, y + 9)) for v in (-40, -25, -10, 15, 30)]
def lamp_(p): cyl('paint', p[0], p[2], p[1] - .5, p[1], .3, .12, 8, '#f2e6c2')
def plaza():
    x, z = X(UR(0, 0)[0]), Z(UR(0, 0)[1]); n = 72; y = Y0 + .03; R_ = 42.
    for i in range(n):
        a, b = i * 2 * pi / n, (i + 1) * 2 * pi / n; pt = lambda t, r=R_: (x + r * cos(t), y, z - r * sin(t)); uv = lambda t: (.5 + .5 * cos(t + AL * 0), .5 - .5 * sin(t)); tri('disc', pt(a), pt(b), (x, y, z), (uv(a), uv(b), (.5, .5)))
    # 광장 둘레: 연못 쪽은 계단식 화단, 난간
    for i in range(96):
        a = i * 2 * pi / 96; m = a + pi / 96; u, v = 45 * cos(m), 45 * sin(m); 
        if not (v > 17 and abs(u) > 13.5): continue
        for k in range(5):
            r0, r1 = 42 + k * 1.25, 42 + (k + 1) * 1.25; yt = Y0 - .05 - k * .34; q = [(r * cos(t), r * sin(t)) for r, t in ((r0, a), (r0, a + pi / 48), (r1, a + pi / 48), (r1, a))]; p = [(X(UR(*w_)[0]), yt, Z(UR(*w_)[1])) for w_ in q]; quad('v_pl', *(p if np.cross(np.subtract(p[1], p[0]), np.subtract(p[2], p[0]))[1] > 0 else p[::-1]), None, L3('#c9bfa4' if k % 2 else '#b9ae92')); e = [(p[3][0], yt - .9, p[3][2]), (p[2][0], yt - .9, p[2][2]), p[2], p[3]]; quad('v_pl', *e, None, L3('#a79d84')); quad('v_pl', *e[::-1], None, L3('#a79d84'))
        if i % 2 == 0: p = UR(44.6 * cos(m), 44.6 * sin(m)); blob(X(p[0]), Y0 - .4, Z(p[1]), .9, .5, .9, rr.choice(['#5f8a3c', '#6d9a43', '#54783a']))
    for a0, a1 in ((.16, .42), (pi - .42, pi - .16)):    # 참전비(검은 돌) 늘어선 둘레
        pass
    for s in (-1, 1):
        for i in range(15): a = (-.10 - i * .062) if s > 0 else (pi + .10 + i * .062); f = UF(40.2 * cos(a), 40.2 * sin(a), -a + pi / 2); box3('paint', f, -.55, .55, -.3, .3, Y0, Y0 + .5, '#55534f', 'nsewt'); box3('paint', f, -.45, .45, -.16, .16, Y0 + .5, Y0 + 2.3, '#1d1e21', 'nsewt')
    # 분수·물가 벽
    for g in geoms(PONDS, 1): ring_wall(g, Y(WL + LIFT) - .5, None, '#c9c1b2', .45)
    g = POOL; flat('v_gl', g, Y0 + .35, '#5fb0bc'); [w.box('v_pl', -.3, w.L + .3, -.1, .5, Y0 - .1, Y0 + .6, '#d9d3c6', 'fkrlt') for w in Ws(g)]
    for u, v in ((-52, 36), (-40, 46), (-28, 56), (-72, 60), (-55, 60), (30, 52), (42, 44), (55, 38), (60, 60), (74, 58)): p = UR(u, v); cyl('paint', X(p[0]), Z(p[1]), Y(WL + LIFT), Y(WL + LIFT) + .25, .5, n=10, col='#8fa0a4')
    for s in (-1, 1): [box3('v_pl', UF(s * 67.6, 52 + i * 1.9), -1.1, 1.1, -.7, .7, Y(WL) - .3, Y(WL + LIFT) + .35, L3('#d5cdbd'), 'nsewt') for i in range(10)]
    for s in (-1, 1):                                     # 다리 양옆 화단과 나무 긴의자
        for i in range(6): f = UF(s * 8.6, 46 + i * 4.3); box3('v_pl', f, -1.0, 1.0, -1.3, 1.3, Y0, Y0 + .55, L3('#8a5a3c' if i % 2 else '#cfc7b8'), 'nsewt'); i % 2 or blob(f.o[0], Y0 + 1.1, f.o[1], .95, .8, 1.1, '#54783a')
def ring_wall(g, y0, y1, col, t=.4):                     # 연못 둘레 벽(위는 땅 높이)
    for a, b in edges(g):
        L = dist(a, b); n = max(1, round(L / 6))
        for i in range(n):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n); q = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n); u = ((q[0] - p[0]) / (L / n), (q[1] - p[1]) / (L / n)); nx = (-u[1], u[0]); h = lambda s: max(Y(float(base(s[0] * S + OX, s[1] * S + OZ)[0]) + LIFT), y0) + .28; hp, hq = h((p[0] + nx[0] * .8, p[1] + nx[1] * .8)), h((q[0] + nx[0] * .8, q[1] + nx[1] * .8)); o = lambda s, d, y: (s[0] + nx[0] * d, y, s[1] + nx[1] * d)
            quad('v_rk', o(q, 0, y0), o(p, 0, y0), o(p, 0, hp), o(q, 0, hq), None, L3(col, .85)); quad('v_pl', o(q, 0, hq), o(p, 0, hp), o(p, t, hp), o(q, t, hq), None, L3(col)); quad('v_pl', o(p, t, hp - .6), o(q, t, hq - .6), o(q, t, hq), o(p, t, hp), None, L3(col, .92))
# ── 사람 모양 청동상 ──
def soldier(f, a, b, y, k=1., rot=0., pose=0, col='#4c5a4e', rifle=True):
    g = f.sub(a, b, rot); c = lambda v, j=1: L3(col, j); P = lambda p, q, h: g(p * k, q * k, y + h * k)
    for s, d in ((-.13, .22 if pose != 2 else .05), (.13, -.18 if pose != 2 else .05)): pipe('v_pl', P(d, s, .05), P(d * .3, s, .5), .085 * k, .09 * k, 6, col); pipe('v_pl', P(d * .3, s, .5), P(0, s * .8, .95), .1 * k, .12 * k, 6, col); box3('v_pl', g.sub(d * k, s * k), -.1 * k, .2 * k, -.07 * k, .07 * k, y, y + .12 * k, c(1, .85), 'nsewt')
    L_ = .22 if pose == 1 else .06; loft('v_pl', [[P(L_ * t + cos(i * pi / 3) * rx, sin(i * pi / 3) * rz, h) for i in range(6)] for t, rx, rz, h in ((0, .15, .2, .9), (.4, .15, .21, 1.12), (.9, .17, .25, 1.42), (1, .08, .1, 1.54))][::1], col); ball('v_pl', P(L_ + .02, 0, 1.66), .12 * k, col, 7, 4); ball('v_pl', P(L_ + .0, 0, 1.69), .17 * k, L3(col, .85), 8, 3, .85, 0)
    for s in (-1, 1): e = P(L_ + .16, s * .3, 1.18); h_ = P(L_ + .38, s * (.02 if s > 0 else .14), 1.16 + (.12 if pose == 1 else 0)); pipe('v_pl', P(L_ * .9, s * .25, 1.42), e, .065 * k, .06 * k, 5, col); pipe('v_pl', e, h_, .055 * k, .045 * k, 5, col)
    if rifle: pipe('v_pl', P(L_ + .1, .12, 1.02), P(L_ + .78, -.18, 1.36), .03 * k, .018 * k, 5, L3(col, .7))
    box3('v_pl', g.sub((L_ - .26) * k, 0), -.1 * k, .08 * k, -.18 * k, .18 * k, y + 1.02 * k, y + 1.44 * k, c(1, .9), 'nsewtb')
def tower():
    yp = Y(TW + LIFT); f = UF(0, 102)
    # 타원 고리와 비탈 무대
    for r0, r1, v0, y0, y1, c in ((21.5, 20.3, 0, -.1, 1.15, '#d5cec0'),):
        n = 72; A_ = [(r0 * cos(t), r0 * .52 * sin(t)) for t in np.linspace(0, 2 * pi, n + 1)]; B_ = [(r1 * cos(t), r1 * .50 * sin(t)) for t in np.linspace(0, 2 * pi, n + 1)]
        for i in range(n):
            if abs(A_[i][0]) < 10.5: continue
            p, q, r, s = A_[i], A_[i + 1], B_[i + 1], B_[i]; quad('v_st', f(*q, yp + y0), f(*p, yp + y0), f(*p, yp + y1), f(*q, yp + y1), None, L3(c)); quad('v_st', f(*s, yp + y0), f(*r, yp + y0), f(*r, yp + y1), f(*s, yp + y1), None, L3(c, .9)); quad('v_pl', f(*p, yp + y1), f(*s, yp + y1), f(*r, yp + y1), f(*q, yp + y1), None, L3('#e9e4d8'))
    for s in (-1, 1):                                     # 상징탑 양옆 호국군상
        n = 16
        for i in range(n):
            t0, t1 = -.95 + 1.9 * i / n, -.95 + 1.9 * (i + 1) / n; q = lambda t, r: (s * r * cos(t), r * sin(t) * .82); hh = lambda r: yp + .5 + (r - 8.4) * .34
            p = [q(t0, 8.4), q(t1, 8.4), q(t1, 13.6), q(t0, 13.6)]; e = [f(*a_, hh(8.4 if j < 2 else 13.6)) for j, a_ in enumerate(p)]; quad('v_rk', *(e if np.cross(np.subtract(e[1], e[0]), np.subtract(e[2], e[0]))[1] > 0 else e[::-1]), None, L3('#6a6c68'))
            for j, k in ((0, 1), (1, 2), (2, 3), (3, 0)): a_, b_ = f(*p[j], yp - .2), f(*p[k], yp - .2); z = [a_, b_, e[k], e[j]]; quad('v_rk', *z, None, L3('#77786f')); quad('v_rk', *z[::-1], None, L3('#77786f'))
        q = random.Random(4 + s)
        for i in range(19):
            t = -.84 + 1.68 * (i % 10) / 9 + q.uniform(-.05, .05); r = (9.4 if i < 10 else 11.9) + q.uniform(-.4, .4); a, b = s * r * cos(t), r * sin(t) * .82; soldier(f, a, b, yp + .48 + (r - 8.4) * .34, 1.55 * q.uniform(.94, 1.08), (0 if s > 0 else pi) + q.uniform(-.7, .7), q.choice([0, 1, 1, 0]), q.choice(['#4c5a4e', '#46534a', '#53605a', '#5a5a48']), q.random() < .8)
    # 6·25탑: 청동검·보리 씨앗 모양, 안쪽은 금빛
    PR = [(0, 1.75, 1.25), (1.2, 1.8, 1.3), (5, 2.15, 1.6), (9.5, 2.45, 1.85), (12.2, 2.35, 1.8), (12.9, 2.6, 2.0), (16, 2.72, 2.1), (19, 2.6, 2.0), (19.6, 2.4, 1.85), (23, 2.15, 1.65), (26.5, 1.6, 1.25), (29.4, .85, .7), (31.2, .12, .1)]; cyl('v_st', f.o[0], f.o[1], yp, yp + .5, 4.6, n=36, col='#d8d2c5'); cyl('v_st', f.o[0], f.o[1], yp + .5, yp + .95, 3.5, n=36, col='#cfc8ba'); yb = yp + .95
    for s in (-1, 1):
        g_ = .42; R_ = []
        for h, a, b in PR: w = min(1, a / .6); R_.append([f(s * (g_ * w + a * sin(t)), b * -cos(t) * s, yb + h) for t in np.linspace(0, pi, 11)])
        c = ['#54705e', '#4d6a58', '#5c7866']
        for j, (A_, B_) in enumerate(zip(R_, R_[1:])):
            for i in range(10): e = [A_[i], A_[i + 1], B_[i + 1], B_[i]]; m = np.mean(e, 0); nn = np.cross(np.subtract(e[1], e[0]), np.subtract(e[2], e[0])); o = np.dot(nn, (m[0] - f.o[0], 0, m[2] - f.o[1])); quad('v_pl', *(e if o > 0 else e[::-1]), None, L3(c[(j + i) % 3]))
            e = [A_[0], A_[-1], B_[-1], B_[0]]; quad('v_pl', *e, None, L3('#d8a02e')); quad('v_pl', *e[::-1], None, L3('#d8a02e'))
    n = 20; loft('v_pl', [[f(.34 * min(1, a) * cos(i * 2 * pi / 8), .34 * sin(i * 2 * pi / 8), yb + h) for i in range(8)] for h, a, b in PR], '#e0aa38')
    # WMoK 글자 조형물
    def letter(k): 
        W_ = lambda q: Polygon(q)
        return dict(W=W_([(0, 2.6), (.7, 2.6), (1.0, .95), (1.5, 2.3), (2.1, 2.3), (2.6, .95), (2.9, 2.6), (3.6, 2.6), (3.0, 0), (2.2, 0), (1.8, 1.25), (1.4, 0), (.6, 0)]), M=W_([(0, 0), (.3, 2.6), (1.0, 2.6), (1.6, 1.3), (2.2, 2.6), (2.9, 2.6), (3.2, 0), (2.5, 0), (2.35, 1.35), (1.85, .25), (1.35, .25), (.85, 1.35), (.7, 0)]), o=Point(1.1, 1.0).buffer(1.0).difference(Point(1.1, 1.0).buffer(.45)), K=W_([(0, 0), (0, 2.6), (.75, 2.6), (.75, 1.6), (1.9, 2.6), (2.9, 2.6), (1.45, 1.35), (3.0, 0), (2.0, 0), (.75, 1.05), (.75, 0)]))[k]
    fl = UF(9.5, 127.6, 0); x_ = -6.4; yL = Y(gh(*UR(9.5, 129))) + .05
    for k, wd in (('W', 3.8), ('M', 3.4), ('o', 2.3), ('K', 3.1)):
        p = AF.translate(letter(k), x_, yL); [prism('v_pl', fl, AF.scale(p, 1 - .1 * j, 1 - .1 * j, origin=(x_ + wd / 2, yL)), .28 * j, .28 * (j + 1), '#e2602c' if j % 2 else '#4a4d50') for j in range(4)][:0]; prism('v_pl', fl, p, 1.0, 1.35, '#4a4d50', '#e2602c'); [prism('v_pl', fl, AF.scale(p, 1 - .07 * j, 1 - .09 * j, origin=(x_ + wd / 2, yL)), 1.0 - .24 * j - .18, 1.0 - .24 * j, '#e2602c' if j % 2 else '#3c3f42', '#e2602c') for j in range(4)]; x_ += wd
def brothers():
    f = UF(-93, 101); y = Y(gh(*UR(-93, 88))); R_ = 8.6; n = 28; q = random.Random(9)
    for lo, hi, ht in ((0, 1, 0),):                       # 갈라진 화강암 돔
        for i in range(n):
            a0, a1 = i * 2 * pi / n, (i + 1) * 2 * pi / n
            if i in (6, 7) : continue
            for j in range(6):
                t0, t1 = j * (pi / 2 - .28) / 6, (j + 1) * (pi / 2 - .28) / 6; P = lambda a, t: f(R_ * cos(t) * cos(a), R_ * cos(t) * sin(a), y + .2 + 5.1 * sin(t)); e = [P(a0, t0), P(a1, t0), P(a1, t1), P(a0, t1)]; m = np.cross(np.subtract(e[1], e[0]), np.subtract(e[2], e[0])); o = m @ np.subtract(np.mean(e, 0), (f.o[0], y, f.o[1])); quad('v_rk', *(e if o > 0 else e[::-1]), None, L3(vary('#9a948a' if (i + j) % 3 else '#a9a298', .09))); quad('v_rk', *(e[::-1] if o > 0 else e), None, L3('#6a655d'))
    cyl('v_rk', f.o[0], f.o[1], y + 4.9, y + 5.35, 2.8, n=18, col='#8f897f'); [cyl('v_pl', *(lambda p: (p[0], p[2]))(f(9.6 * cos(a), 9.6 * sin(a), 0)), y, y + .45, .22, n=6, col='#55534f') for a in np.arange(0, 2 * pi, pi / 8)]
    soldier(f, -.55, 0, y + 5.35, 3.15, 0, 1, '#46534a', False); soldier(f, 1.35, .1, y + 5.35, 2.8, pi, 1, '#3e4a44', False); pipe('v_pl', f(-.9, .9, y + 7.2), f(-1.9, .9, y + 9.6), .07, .05, 6, '#39443d')
    signf('wmStele', f.sub(-9.5, 31, .9), 0, .36, y + 3.0, 2.3, '전쟁기념관', (0, 1)); g = f.sub(-9.5, 31, .9); ys = gy(g); prism('v_pl', g, [(-1.35, ys + .7), (1.35, ys + .7), (1.0 + .5, ys + 4.6), (0, ys + 5.2), (-1.5, ys + 4.6)], -.3, .3, '#55565a'); box3('v_pl', g, -2.3, 2.3, -.9, .9, ys - .4, ys + .75, L3('#cfcac0'), 'nsewt'); SQ[-1] = SQ[-1][:2] + (ys + 2.9,) + SQ[-1][3:]
def others():
    f = UF(85, 104); y = gy(f); q = random.Random(5)      # 광개토대왕릉비(복제)
    box3('v_pl', f, -2.4, 2.4, -2.4, 2.4, y - .3, y + .7, L3('#bdb8ac'), 'nsewt'); loft('v_rk', [[f((.95 + q.uniform(-.1, .1)) * s * cos(a) * 1.25, (.95 + q.uniform(-.1, .1)) * s * sin(a) * 1.25, y + .7 + h) for a in (pi / 4, pi / 2 * .85 + .2, 3 * pi / 4, pi * .98, 5 * pi / 4, 3 * pi / 2, 7 * pi / 4, 2 * pi)][::1] for h, s in ((0, 1), (2, 1.04), (4.2, .98), (5.8, .93), (6.4, .72))], '#6e6f6c')
    f = UF(76, 104); y = gy(f); cyl('v_pl', f.o[0], f.o[1], y, y + 1.1, 2.6, 2.2, 20, '#77746c')      # 평화의 시계탑: 시계를 든 두 소녀
    [pipe('v_pl', f(.8 * cos(a), .8 * sin(a), y + 1.1), f(.5 * cos(a + .9), .5 * sin(a + .9), y + 3.2), .22, .16, 7, '#8a6a3a') for a in np.arange(0, 6.2, .9)]; cyl('v_pl', f.o[0], f.o[1], y + 3.1, y + 3.4, 1.5, n=16, col='#6a5a3c')
    for s in (-1, 1): soldier(f, s * .55, 0, y + 3.4, 1.55, 0 if s > 0 else pi, 2, '#7a6238', False); pipe('v_pl', f(s * 1.35, -.07, y + 5.9), f(s * 1.35, .07, y + 5.9), .62, .62, 16, '#e9e2cc'); [bar('paint', f(s * 1.35, .1, y + 5.9), f(s * 1.35 + .35 * cos(t), .1, y + 5.9 + .35 * sin(t)), .05, '#2a2a2a') for t in (1.2, 2.9)]
    for u, v in ((67, 116), (60, 112)): f = UF(u, v); y = gy(f); box3('v_pl', f, -1.3, 1.3, -1.3, 1.3, y - .2, y + .5, L3('#d3cdc0'), 'nsewt'); cyl('v_pl', f.o[0], f.o[1], y + .5, y + 2.4, .5, .35, 10, '#8f8a7e'); ball('v_pl', f(0, 0, y + 2.9), .55, '#5f6a5e', 9, 5)

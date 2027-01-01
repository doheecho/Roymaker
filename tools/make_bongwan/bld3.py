# 세종대로 쪽 세 건물: 삼성본관빌딩·태평로빌딩·부영태평빌딩(옛 삼성생명). 공개 사진과 스카이뷰 지붕 모양을 보고 만들었다
from bld import *
kit.TX['mediaboard'] = (open(os.path.join(HERE, '../../img/mediaboard/1.webp'), 'rb').read(), (1, 1))      # 게임이 img/mediaboard/1~6.webp 가운데 아무거나 골라 바꾼다
DP = lambda *q: Polygon(D_(*q)).buffer(0)
def rr(g, r): return max(geoms(g.buffer(-r * S).buffer(r * S, quad_segs=7), 0), key=lambda q: q.area).simplify(.05)
# ══ 삼성본관빌딩: 흰 콘크리트 격자 한 칸마다 비스듬히 깎인 깊은 창 ══
def precast(w, y0, nf, fh, bay, glf, ST='#f1f0ec', dp=.62, last=True):
    n = max(1, round(w.L / bay)); st = w.L / n; P = w.P; m0, m1, a0, a1, e = .27, .27, .4, .36, .2; z = ((0, 0),) * 4; sh = [L3(ST, k) for k in (.74, .9, .62, 1.0)]
    for j in range(nf):
        y = y0 + j * fh; w.f('v_pl', 0, w.L, 0, y, y + a0, ST); w.f('v_pl', 0, w.L, 0, y + fh - a1, y + fh, ST)
        for i in range(n):
            s = i * st; p, q, u, v = s + m0, s + st - m1, y + a0, y + fh - a1; w.f('v_pl', s, p, 0, u, v, ST); w.f('v_pl', q, s + st, 0, u, v, ST)
            A, B_, C_, D2 = P(p, 0, u), P(q, 0, u), P(q, 0, v), P(p, 0, v); a, b, c, d = P(p + e, -dp, u + e), P(q - e, -dp, u + e), P(q - e, -dp, v - e), P(p + e, -dp, v - e)
            quad('paint', A, a, d, D2, z, sh[0]); quad('paint', b, B_, C_, c, z, sh[1]); quad('paint', d, c, C_, D2, z, sh[2]); quad('paint', A, B_, b, a, z, sh[3])
            if last and j == nf - 1: w.f('paint', p + e, q - e, -dp, u + e, v - e, '#4f5355'); [w.box('paint', p + e, q - e, -dp, -dp + .1, yy, yy + .06, '#a9aaa6', 'ftb') for yy in np.arange(u + e + .15, v - e, .24)]; continue
            w.gl(p + e, q - e, -dp, u + e, v - e, pick(glf(j))); w.box('paint', p + e, q - e, -dp, -dp + .05, u + e, u + e + .07, '#3a3d3f', 'ft'); r = rq.random()
            if r < .42: w.f('paint', p + e + .04, q - e - .04, -dp + .02, v - e - (v - u - 2 * e) * rq.uniform(.25, 1), v - e, rq.choice(['#8f8a7c', '#a19b8b', '#7d7a70', '#b3ad9c']))
        if not LITE: w.f('paint', 0, w.L, .012, y - .022, y + .022, '#77756f')
    if not LITE: [w.f('paint', max(0, i * st - .022), min(w.L, i * st + .022), .012, y0, y0 + nf * fh, '#77756f') for i in range(n + 1)]
def samsung():
    ST = '#f1f0ec'; LM = '#d9d5cb'; g = B['main']; y = by_('main0'); y0 = low(B['main0']); yb = y + 11.4; nf = 24; fh = 3.66; H = yb + nf * fh; W = Ws(g); E1, S1 = toward(W, E_, 30), toward(W, S_, 20)
    for w in W:
        precast(w, yb, nf, fh, 2.77, lambda j: ['#5a564c', '#6a6558', '#4d4b45'] if j < 7 else ['#434a50', '#4f565b', '#383f45', '#5d6468']); w.f('v_pl', 0, w.L, 0, H, H + .9, ST); w.box('v_pl', -.02, w.L + .02, -.5, .06, H + .9, H + 1.1, ST, 'frltbk')
        w.box('v_pl', 0, w.L, -.3, .04, yb - .5, yb, '#cfcdc6', 'ftb')
    flat('v_pl', g, H + .2, '#8fae98'); c = (g.centroid.x, g.centroid.y); a = -atan2(E1.u[1], E1.u[0]); f = Fr(*c, a)
    box3('v_st', f, -17.5, 17.5, -11.5, 11.5, H + .2, H + 3.8, L3('#d8d2c6'), 'nsew'); box3('v_pl', f, -17.5, 17.5, -11.5, 11.5, H + 3.6, H + 3.8, L3('#c66a52'), 't'); mark('court', c, H + 3.85, 22, 32, a + pi / 2); [ahu(f, k, -16.5, H + .2, 4, 2, 2) for k in (-14, -7, 0, 7, 14)]; [ahu(f, k, 16.5, H + .2, 3.4, 2, 1.8) for k in (-12, -4, 6)]; box3('v_lv', f, -22, -19, -6, 8, H + .2, H + 2.4, L3('#9aa0a0'), 'nsewt'); mast(*f(15, 10, 0)[::2], H + 3.8)
    [bar('paint', w.P(s, -1.2, H + .2), w.P(s, -1.2, H + 1.9), .06, '#b9bdbd') for w in W for s in np.arange(1, w.L, 3)]; [bar('paint', w.P(1.2, -1.2, H + k), w.P(w.L - 1.2, -1.2, H + k), .05, '#b9bdbd') for w in W for k in (1.1, 1.9)]      # 창 닦는 곤돌라 난간
    # 아래 세 층: 안으로 들어간 짙은 유리 로비, 굵은 흰 기둥, 흰 격자 바로 밑의 초록빛 유리 띠
    i = off(g, -2.4); flat('v_pl', g, yb - .5, '#c9c5bb', False)
    for w in Ws(i): lobby(w, y0, yb - 2.9, 0, bay=1.85, ys=(y + 3, y + 5.9), col='#4a4a47', door=(.5,) if w.L > 20 else (), tint='#98958a'); curtain(w, yb - 2.9, 1, 2.4, 1.85, [(2.4, ['#8fb0a8', '#9dbcb2', '#7fa098'], 1)], '#8d9291', rd=.1, md=.1, vent=0, lit=0)
    for w in W:
        m = round(w.L / 8.3); [w.box('v_pl', max(0, w.L * k / m - .75), min(w.L, w.L * k / m + .75), -1.5, 0, y0, yb - .5, ST, 'frlk') for k in range(m + 1)]
    # 세종대로 쪽: 앞으로 나온 유리 홀. 쇠 세로 살 두 줄씩, 비스듬한 유리 지붕, 가운데 청동 현관
    dp = 4.0; w = E1; L = w.L; hh = y + 8.2; q = w.sub(.2, L - 6.5, dp); pw = lambda a, b: Wall((a[0], a[2]), (b[0], b[2])); cA, cB = q.L * .44, q.L * .64
    for s0, s1 in ((0, cA), (cB, q.L)): z = q.sub(s0, s1); lobby(z, y0, hh - .5, 0, bay=2.6, ys=(y + 2.7, y + 5.4), col='#5d625f', tint='#a5aaa0', md=.1, mw=.07)
    e0 = pw(w.P(.2, 0, 0), w.P(.2, dp, 0)); e1 = pw(w.P(L - 6.5, dp, 0), w.P(L - 6.5, 0, 0)); [lobby(t, y0, hh - .5, 0, bay=2, ys=(y + 2.7, y + 5.4), col='#5d625f', tint='#a5aaa0') for t in (e0, e1)]
    for s in np.arange(0, q.L + .1, 2.6 if q.L else 1):
        if cA + .2 < s < cB - .2: continue
        for d in (-.16, .16): q.box('paint', s + d - .05, s + d + .05, .1, .62, y - .4, hh + .7, '#8d9390', 'frlkt')
        for yy in (y + 2.7, y + 5.4): q.box('paint', s - .16, s + .16, .25, .45, yy - .06, yy + .06, '#6f7573', 'ftb')
    ga = [w.P(.2, 0, yb - .9), w.P(L - 6.5, 0, yb - .9), w.P(L - 6.5, dp + 1.1, hh), w.P(.2, dp + 1.1, hh)]; quad('v_gl', ga[3], ga[2], ga[1], ga[0], None, L3('#a9c2bd')); dn = lambda p: (p[0], p[1] - .08, p[2]); quad('v_gl', dn(ga[0]), dn(ga[1]), dn(ga[2]), dn(ga[3]), None, L3('#8da7a2'))
    for s in np.arange(.2, L - 6.4, 2.6): bar('paint', w.P(s, 0, yb - .85), w.P(s, dp + 1.1, hh + .05), .12, '#a7adab')
    w.box('paint', .1, L - 6.4, dp + 1.0, dp + 1.2, hh - .15, hh + .12, '#8d9390', 'frltbk')
    z = q.sub(cA, cB, -1.6); lobby(z, y0, y + 4.4, 0, bay=1.5, ys=(y + 2.6,), col='#6d5a42', door=(.2, .8), tint='#c9b48e'); revolve(z, z.L / 2, y, .5, 1.6, 2.7, '#b39a72'); curtain(z, y + 4.4, 1, hh - .5 - y - 4.4, 1.5, [(1, ['#5f6a66', '#6b7671'], 1)], '#6d6a62', vent=0, lit=0); q.box('v_pl', cA - .3, cB + .3, -1.6, 2.2, y + 4.1, y + 4.55, '#7a6548', 'frltb'); q.box('paint', cA - .3, cB + .3, 2.2, 2.26, y + 4.05, y + 4.6, '#a48a62', 'ftb')
    for s in (cA, cB): q.box('v_pl', s - .3, s + .3, -1.6, .2, y0, hh - .5, '#8d8a80', 'frl')
    steps(q.sub(cA - 1, cB + 1, 2.2), 0, cB - cA + 2, y + .02, 2, .45, .14)
    # 남쪽(숭례문 쪽)과 모퉁이: 미색 돌 낮은 동. 길 쪽은 납작한 돌기둥이 늘어선다
    yp = y + 9.2; dS = 4.3; w = S1; c0 = w.sub(0, w.L - 3.2, dS); TL = (1.15, .72)
    k_ = round(c0.L / 2.9); st = c0.L / k_; c0.y0 = y0; c0.f('v_st', 0, c0.L, 0, yp - 2.1, yp, LM, TL); c0.box('v_pl', -.05, c0.L + .05, 0, .12, yp - 2.25, yp - 2.05, '#b9b4a8', 'frltb'); [c0.box('v_pl', i * st - .42 if i else 0, min(c0.L, i * st + .42), -1.0, .18, y0, yp - 2.2, LM, 'frl') for i in range(k_ + 1)]
    bk = c0.sub(0, c0.L, -1.0); lobby(bk, y0, yp - 2.2, 0, bay=st / 2, ys=(y + 3,), col='#3f4240', tint='#7f837c'); c0.box('v_pl', 0, c0.L, -1, 0, yp - 2.25, yp - 2.2, '#a9a498', 'b')
    we = pw(w.P(0, 0, 0), w.P(0, dS, 0)); we.y0 = y0; we.f('v_st', 0, dS, 0, y0, yp, LM, TL)
    bx = [w.P(w.L - 3.2, dS + .9, 0), w.P(w.L + 4.6, dS + .9, 0), w.P(w.L + 4.6, -2.0, 0), w.P(w.L - .1, -2.0, 0)]      # 모퉁이 돌덩이
    for a_, b_ in zip(bx, bx[1:]): v = pw(a_, b_); v.y0 = y0; v.f('v_st', 0, v.L, 0, y0, yp + .5, LM, (1.3, .8)); v.box('paint', 0, v.L, 0, .02, yp - .95, yp - .87, '#77736a', 'f'); v.box('v_pl', -.06, v.L + .06, -.4, .08, yp + .5, yp + .68, '#c9c4b8', 'frltbk')
    v = pw(w.P(w.L - 3.2, 0, 0), bx[0]); v.y0 = y0; v.f('v_st', 0, v.L, 0, y0, yp + .5, LM, (1.3, .8)); pt = lambda p: (p[0] * S + OX, p[2] * S + OZ); flat('v_pl', Polygon([pt(p) for p in (w.P(-.02, -.5, 0), w.P(-.02, dS, 0), w.P(w.L - 3.2, dS, 0), w.P(w.L - 3.2, -.5, 0))]), yp, '#b9b6ac'); flat('v_pl', Polygon([pt(p) for p in (*bx, w.P(w.L - 3.2, -.5, 0))]), yp + .5, '#b9b6ac')
    f = Fr(*pt(w.P(w.L + 1.2, 2.2, 0)), 0); ahu(f, 0, 0, yp + .5, 2.4, 1.4, 1.2)
    for s in np.linspace(3, q.L - 2, 7):                       # 현관 앞 돌 화분
        if cA - 2 < s < cB + 2: continue
        p = q.P(s, 2.6, 0); cyl('v_pl', p[0], p[2], y - .4, y + .45, .75, .95, 14, '#bcb8ad'); blob(p[0], y + .75, p[2], .95, .5, .95, rq.choice(['#7ba046', '#d8b23a', '#c85a5a']))
    stand('mnP', D(1052, 35), E_, 3.9, '삼성본관', y=.5, col='#ddd8cc', back=False, pad=.34)      # 이 블록에 하나뿐인 표지석(주인이 준 로고). 로고가 짙은 갈색이라 돌은 밝게
# ══ 태평로빌딩: 갈회색 화강석에 네모 창, 위아래 둥근 유리, 꼭대기 둥근 테 ══
def taepyeong():
    ST = '#aca193'; DK = '#8f8677'; LT = '#b9ae9f'; g = B['tpr']; y = by_('tpr'); y0 = low(g); yb = y + 17.5; fh = 3.85; nf = 23; t = off(g, -1.3); W = Ws(t); H = yb + nf * fh; GLS = ['#3f7f94', '#4f90a4', '#356c80', '#62a2b4', '#2b5a6c']
    for w in Ws(g):                                               # 줄눈 깊은 아래 네 층
        m = round(w.L / 7.2); st = w.L / m; w.y0 = y0
        for j in range(int((yb - 1.6 - y0) / 1.05)): a = y0 + j * 1.05; [w.box('v_pl', s0, s1, -.2, .22, a + .08, a + 1.05, vary(DK, .06), 'frltb') for k in range(m + 1) for s0, s1 in [(max(0, k * st - 1.75), min(w.L, k * st + 1.75))]]
        [w.f('paint', max(0, k * st - 1.76), min(w.L, k * st + 1.76), -.05, y0, yb - 1.6, '#4a453c') for k in range(m + 1)]
        for k in range(m):
            p, q = k * st + 1.75, (k + 1) * st - 1.75; z = w.sub(p, q, -.9); ln = [(y0, y + 5.4), (y + 6.6, y + 11), (y + 12.2, y + 15.4)]
            for n_, (a, b) in enumerate(ln):
                w.reveal(p, q, -.9, -.1, a, b, DK)
                if n_ == 0: lobby(z, a, b, .02, bay=1.3, ys=(y + 2.9,), col='#26292b', door=(.5,) if k == m // 2 else (), tint='#9a958a')
                else: c = 3; [z.gl(z.L * i / c, z.L * (i + 1) / c, .02, a, b, rq.choice(['#2a3d46', '#33505c', '#40616d'])) for i in range(c)]; frame(z, 0, z.L, .02, a, b, '#2b3033', .07, c, [a + (b - a) * v for v in (.33, .66)])
            [w.box('v_pl', p - .05, q + .05, -.5, .1, a, b, DK, 'ftb') for a, b in ((y + 5.4, y + 6.6), (y + 11, y + 12.2), (y + 15.4, yb - 1.5))]; w.box('v_pl', (p + q) / 2 - .6, (p + q) / 2 + .6, .1, .45, y + 5.3, y + 6.9, LT)
        w.box('v_pl', -.35, w.L + .35, -.3, .55, yb - 1.55, yb - .95, '#9a9080'); w.box('v_pl', -.6, w.L + .6, -.3, .85, yb - .95, yb - .45, '#857b6c'); w.box('v_pl', -.1, w.L + .1, -1.5, .15, yb - .45, yb, ST)
    flat('v_pl', g, yb, '#8a8273')
    def win(w, k0, k1, s0, s1, m): st = (s1 - s0) / m; punch(w, yb + k0 * fh, k1 - k0, fh, m, min(2.65, st - 1.15), 2.45, .72, .34, ST, (st / 2, fh / 2), GLS, '#2f3638', 2, s0=s0, s1=s1, silc=LT, rim='#8d8475')
    for w in W:
        ew = abs(w.n[0]) > .8; E1 = w.n[0] > .8
        if not ew:                                                 # 옆면: 창 세 줄 · 짙게 파인 발코니 한 줄 · 창 세 줄
            n = 7; st = w.L / n; a, b = 3 * st + .5, 4 * st - .5; win(w, 0, nf, 0, 3 * st, 3); win(w, 0, nf, 4 * st, w.L, 3); w.y0 = yb; w.f('v_st', 3 * st, a, 0, yb, H, ST, (st / 2, fh / 2)); w.f('v_st', b, 4 * st, 0, yb, H, ST, (st / 2, fh / 2)); w.reveal(a, b, -1.6, 0, yb, H, DK); w.f('paint', a, b, -1.6, yb, H, '#262a2c')
            for j in range(nf): yy = yb + j * fh; w.box('v_pl', a, b, -1.5, -.08, yy - .12, yy + .14, LT, 'ftb'); w.gl(a + .25, b - .25, -1.56, yy + .3, yy + 2.7, '#3f5660'); w.box('paint', a, b, -.16, -.1, yy + .95, yy + 1.03, '#6f736f', 'ftb'); [w.box('paint', u - .02, u + .02, -.15, -.11, yy + .14, yy + .95, '#6f736f', 'frl') for u in np.arange(a + .2, b, .5)] if not LITE else 0
            continue
        n = 8; st = w.L / n; a, b = 2 * st, 6 * st; lo = 6 if E1 else 0; win(w, 0, nf, 0, a, 2); win(w, 0, nf, b, w.L, 2); win(w, lo, nf - 6, a, b, 4)
        for c0, c1, k in [(H - 6 * fh, H + 3.4, 7)] + ([(yb, yb + 6 * fh, 6)] if E1 else []):      # 둥근 유리 기둥
            w.reveal(a, b, -3, 0, c0, min(c1, H), DK); w.f('paint', a, b, -3, c0, min(c1, H), '#262e32'); top = k == 7
            for z in arcw(w, a + .25, b - (.25 if top else 3.1), -2.8, 3.2 if top else 2.5, 14): curtain(z, c0, k, (c1 - c0) / k, 2, [(.5, ['#2b5870', '#356880'], 0), (1.65, ['#3a7c9a', '#4a90ae', '#5ba2be', '#2f6a86'], 1), (1.65, ['#3a7c9a', '#4a90ae', '#5ba2be', '#2f6a86'], 1)], '#7f9aa6', rd=.05, rh=.05, md=.05, vent=0, lit=.02)
            if top: [z.box('paint', 0, z.L, .0, .14, c1 - 2.3 + q * .32, c1 - 2.18 + q * .32, '#59656a', 'ftb') for z in arcw(w, a + .25, b - .25, -2.72, 3.2, 14) for q in range(7)]
            else: [(w.box('v_pl', b - 3.0, b, -2.8, -.1, c0 + j * fh - .2, c0 + j * fh + .2, DK, 'frltb'), w.box('paint', b - 3.0, b, -.2, -.14, c0 + j * fh + .2, c0 + j * fh + 1.15, '#8fa5ae', 'fk')) for j in range(1, 6)]
    for w in W:
        for s0, s1 in (((0, w.L / 4), (w.L * 3 / 4, w.L)) if abs(w.n[0]) > .8 else ((0, w.L),)): w.y0 = H; w.f('v_st', s0, s1, 0, H, H + 2.2, ST, (1.9, 1.1)); w.box('v_pl', s0, s1, -.4, .18, H + 2.2, H + 2.6, LT, 'frltbk')
    flat('v_pl', t, H + 1, '#7f9b87'); c = (g.centroid.x, g.centroid.y); R = 14.2; cx, cz = X(c[0]), Z(c[1]); cyl('v_st', cx, cz, H + 1, H + 4.2, 10.5, n=36, col='#968c7e', cap=False); flat('v_pl', Point(c).buffer(10.5 * S, 9), H + 4.2, '#6f9a80'); mark('heli', c, H + 4.3, 12, 12, .38)
    for k, (r, yy, th) in enumerate(((R, H + 5.2, .32), (R + 1.5, H + 4.6, .2), (R + 2.7, H + 4.0, .2), (R - 1.2, H + 5.6, .2))): [bar('paint', (cx + cos(q) * r, yy, cz + sin(q) * r), (cx + cos(q + pi / 30) * r, yy, cz + sin(q + pi / 30) * r), th, '#c3c7c8') for q in np.arange(0, 2 * pi - .01, pi / 30)]
    [(bar('paint', (cx + cos(q) * (R - 1.4), H + 5.7, cz + sin(q) * (R - 1.4)), (cx + cos(q) * (R + 2.8), H + 3.9, cz + sin(q) * (R + 2.8)), .18, '#aeb3b4'), bar('paint', (cx + cos(q) * (R - .8), H + 1, cz + sin(q) * (R - .8)), (cx + cos(q) * (R - .8), H + 5.4, cz + sin(q) * (R - .8)), .2, '#aeb3b4')) for q in np.arange(0, 2 * pi, pi / 12)]
    w = toward(Ws(g), E_, 30); m = w.L / 2; w.box('paint', m - 3.1, m + 3.1, 0, 3, y + 3.5, y + 3.85, '#26292b'); put('tpE', w, .5, y + 3.95, W=5.4, o=3.0, shop='태평로빌딩', deep=3); steps(w.sub(m - 9, m + 9, .25), 0, 18, y + .02, 7, .42, .15); [(lambda p: (cyl('v_pl', p[0], p[2], y - .9, y + .35, .55, .95, 14, '#a9a399'), blob(p[0], y + .8, p[2], .95, .7, .95, '#5f8a3c')))(w.P(m + s, 2.6, 0)) for s in (-7.6, 7.6)]
# ══ 부영태평빌딩: 붉은 화강석 띠와 검은 유리 띠. 높은 동 + 광장 쪽 둥근 낮은 동 + 굽은 미디어보드 + 젖빛 유리 전시관 ══
def bytaepyeong():
    RD, PK, GLS = '#ab7769', '#c4a59a', ['#2a3138', '#353f47', '#20272c', '#45525c', '#3a3230']; y = by_('bt0'); y0 = low(B['bt0'])
    T = rr(DP((603, 178), (770, 101), (808, 183), (641, 260)), 7.5); body = DP((630, 200), (770, 130), (800, 150), (842, 236), (838, 285), (795, 305), (652, 262)); DR_ = Point(D(811, 260)).buffer(41 * .448, quad_segs=14); U = rr(unary_union([T.buffer(-.01), body, DR_]), 3)
    f1 = 5.4; fh = 4.0; y1 = y + f1; n1 = 7; HM = y1 + n1 * fh; n2 = 15; HT = HM + n2 * fh; MC = '#33201c'
    ribbon(U, y1, n1, fh, 1.75, .2, RD, (1.5, .875), GLS, 1.5, MC, inn=.25, gk=1.3); flat('v_pl', off(U, .2).difference(T).difference(DR_), HM + .1, '#a8745f'); U2 = off(U, .2)
    for w in Ws(U2):                                               # 낮은 동 옥상 난간(높은 동·둥근 동이 아닌 곳)
        m = w.P(w.L / 2, 0, 0); m = Point(m[0] * S + OX, m[2] * S + OZ)
        if not T.buffer(1).contains(m) and not DR_.buffer(1).contains(m): w.y0 = HM; w.f('v_st', 0, w.L, 0, HM, HM + 1.5, RD, (1.5, .875)); w.box('v_pl', 0, w.L, -.4, .08, HM + 1.5, HM + 1.68, PK, 'ftbk')
    # 둥근 동 꼭대기: 두 층 높이 검은 유리 → 붉은 돌띠 → 밝은 돌난간, 옥상 정원
    Q = DR_.simplify(.05); HB = HM + 7.4; band(Q, HM, HM + 1.3, .2, RD, tile=(1.5, .875), inn=.3, yb=HM)
    for w in Ws(off(Q, -.1)): curtain(w, HM + 1.3, 2, (HB - HM - 1.3) / 2, 1.5, [(1, ['#1d2226', '#262c31', '#15191c'], 1)], '#121517', rd=.05, md=.1, mw=.07, vent=0, lit=0)
    band(Q, HB, HB + 1.9, .25, RD, tile=(1.5, .95), inn=.5, yb=HB); flat('v_pl', off(Q, -.3), HB + 1.5, '#9a8f7c'); o = off(Q, .1)
    for w in Ws(o): m = max(1, round(w.L / 1.2)); [w.box('v_pl', w.L * (k + .12) / m, w.L * (k + .88) / m, -.28, 0, HB + 1.9, HB + 2.9, '#d3cfc6', 'frlk') for k in range(m)]; w.box('v_pl', 0, w.L, -.34, .06, HB + 2.9, HB + 3.1, '#dcd8cf', 'ftbk')
    gc = Q.centroid; [blob(X(gc.x + cos(a) * r), HB + 2.0, Z(gc.y + sin(a) * r), rq.uniform(1, 1.7), rq.uniform(.7, 1.2), rq.uniform(1, 1.7), rq.choice(['#6f9440', '#8aa84a', '#c9b13a', '#557a36'])) for a, r in [(rq.uniform(0, 2 * pi), rq.uniform(5, 14)) for _ in range(20)]]
    tr_ = [D(*p) for p in ((742, 268), (760, 276), (700, 262), (826, 205), (822, 188))]; [blob(X(p[0]), HM + .8, Z(p[1]), 1.5, .9, 1.3, rq.choice(['#6f9440', '#8aa84a'])) for p in tr_ if U.buffer(-2).contains(Point(p)) and not T.buffer(2).contains(Point(p))]
    # 높은 동
    ribbon(T, HM, n2, fh, 1.75, .2, RD, (1.5, .875), GLS, 1.5, MC, inn=.25, gk=1.35); band(T, HT, HT + 1.5, .2, RD, tile=(1.5, .875), inn=.3, yb=HT); ht = HT + 7.1
    for w in Ws(off(T, -.1)): curtain(w, HT + 1.5, 2, 2.8, 1.5, [(1, ['#1b2024', '#242a2f', '#14181b'], 1)], '#101315', rd=.05, md=.1, mw=.07, vent=0, lit=0)
    band(T, ht, ht + 3.4, .25, RD, tile=(1.5, 1.13), inn=.5, yb=ht); flat('v_pl', off(T, -.3), ht + 2.2, '#86a88c'); [quad('v_pl', (b[0], ht + 2.2, b[1]), (a[0], ht + 2.2, a[1]), (a[0], ht + 3.4, a[1]), (b[0], ht + 3.4, b[1]), None, L3(RD, .8)) for a, b in edges(off(T, -.3))]
    an = atan2(77, 167); f = Fr(T.centroid.x, T.centroid.y, an); R0_ = ht + 2.2; q = f(2, 0, 0); cyl('v_pl', q[0], q[2], R0_, R0_ + 2, 10, n=28, col='#8fb397'); mark('heli', (q[0] * S + OX, q[2] * S + OZ), R0_ + 2.06, 13, 13, an); [box3('v_lv', f, a - 3, a + 3, b - 2.5, b + 2.5, R0_, R0_ + 2.2, L3('#8d9295'), 'nsewt') for a, b in ((-21, 1), (18, 6), (21, -5))]; bar('paint', f(13, -3, R0_), f(13, -3, R0_ + 4.3), .4, '#e9ece9'); bar('paint', f(13, -3, R0_ + 4.1), f(18, -3, R0_ + 4.1), .3, '#e9ece9')
    w = toward(Ws(off(T, .2)), (.42, .91), 20); put('btR', w, .4, HT + 2.3, W=24, o=.45, shop='부영태평빌딩', deep=4)      # 검은 유리 띠 위 글자(주인이 준 그림)
    # 1층: 분홍 화강석 벽, 둥근 동 모퉁이는 초록빛 유리 가게
    flat('v_pl', U, y1, '#b39888', False); b1 = off(U, -.5); sea = D(905, 262)
    for w in Ws(b1):
        w.y0 = y0; m = w.P(w.L / 2, 0, 0); m = (m[0] * S + OX, m[2] * S + OZ); onD = DR_.buffer(1).contains(Point(m)); g_ = w.n[0] * .93 + w.n[1] * .1
        if onD and .25 < g_: lobby(w, y0, y + 3.9, -.25, bay=1.5, ys=(y + 2.7,), col='#8d9a96', door=(.5,) if g_ > .85 and w.L > 1.9 else (), tint='#b9d4ca'); w.f('v_st', 0, w.L, 0, y + 3.9, y1, PK, (1.5, .9)); w.box('v_pl', 0, w.L, -.25, .02, y + 3.85, y + 3.95, PK, 'ftb'); continue
        if w.L < 6: w.f('v_st', 0, w.L, 0, y0, y1, PK, (1.5, .9)); continue
        m = max(1, round(w.L / 7.5)); st = w.L / m; w.f('v_st', 0, w.L, 0, y + 4.3, y1, PK, (1.5, .9))
        for k in range(m): a, b = k * st + .8, (k + 1) * st - .8; w.f('v_st', k * st, a, 0, y0, y + 4.3, PK, (1.5, .9)); w.f('v_st', b, (k + 1) * st, 0, y0, y + 4.3, PK, (1.5, .9)); w.reveal(a, b, -.7, 0, y0, y + 4.3, PK); lobby(w.sub(a, b, -.7), y0, y + 4.3, 0, bay=1.5, ys=(y + 2.8,), col='#4d4642', door=(.5,) if k == m // 2 else (), tint='#c9bba9')
    cw = toward(Ws(Point(D(811, 260)).buffer(40.4 * .448, quad_segs=3)), (.95, .1), 3); board('cu', cw, .5, y + 4.15, .74, '부영태평빌딩', th=.55, o=.1, col='#4a2468')
    # 굽은 미디어보드: 밑은 비운 유리 벽, 비스듬한 유리 살과 현관
    KP = [D(*p) for p in ((890, 258), (874, 244), (860, 227), (849, 207), (841, 186), (836, 164), (834, 140))]; l = LineString(KP); K_ = 34; C_ = [l.interpolate(k / K_, True) for k in range(K_ + 1)]
    c3 = np.array([(p.x, p.y) for p in C_]); c3[1:-1] = (c3[:-2] + c3[2:] + 2 * c3[1:-1]) / 4; c3[1:-1] = (c3[:-2] + c3[2:] + 2 * c3[1:-1]) / 4; Q_ = [pl(p) for p in c3]; A = [Wall(a, b) for a, b in zip(Q_, Q_[1:])]; Lm = sum(w.L for w in A); yA, yB_ = y + 4.5, y + 12.4; ln = .9
    nv = [np.array(A[max(0, i - 1)].n) + np.array(A[min(K_ - 1, i)].n) for i in range(K_ + 1)]; nv = [v / np.hypot(*v) for v in nv]; pp = lambda i, o, yy: (Q_[i][0] + nv[i][0] * (o + ln * (yy - yA) / (yB_ - yA)), yy, Q_[i][1] + nv[i][1] * (o + ln * (yy - yA) / (yB_ - yA))); s = 0
    for i, w in enumerate(A):
        u0, u1 = s / Lm, (s + w.L) / Lm; s += w.L; quad('mediaboard', pp(i, .12, yA + .25), pp(i + 1, .12, yA + .25), pp(i + 1, .12, yB_ - .2), pp(i, .12, yB_ - .2), ((u0, 1), (u1, 1), (u1, 0), (u0, 0)))
        for a, b in ((yA, yA + .25), (yB_ - .2, yB_)): quad('paint', pp(i, .16, a), pp(i + 1, .16, a), pp(i + 1, .16, b), pp(i, .16, b), None, L3('#3a4044'))
        for k in range(5): a, b = yA + (yB_ - yA) * k / 5, yA + (yB_ - yA) * (k + 1) / 5; quad('v_gl', pp(i + 1, -.25, a), pp(i, -.25, a), pp(i, -.25, b), pp(i + 1, -.25, b), None, vary('#a9b6bb', .05)); bar('paint', pp(i, -.27, a), pp(i + 1, -.27, a), .06, '#7f8a90')
        quad('paint', pp(i, .16, yB_), pp(i + 1, .16, yB_), pp(i + 1, -.27, yB_), pp(i, -.27, yB_), None, L3('#8d979c')); quad('paint', pp(i, -.27, yA), pp(i + 1, -.27, yA), pp(i + 1, .16, yA), pp(i, .16, yA), None, L3('#6d757a')); i % 2 == 0 and bar('paint', pp(i, -.28, yA), pp(i, -.28, yB_), .06, '#7f8a90')
    for i, r in ((0, 1), (K_, 0)): P_ = [pp(i, .16, yA), pp(i, -.27, yA), pp(i, -.27, yB_), pp(i, .16, yB_)]; quad('paint', *(P_ if r == 0 else P_[::-1]), None, L3('#6d757a')); quad('paint', *(P_[::-1] if r == 0 else P_), None, L3('#6d757a'))
    md = K_ * .46
    for i in range(K_ + 1):                                        # 남쪽 절반: 비스듬한 유리·쇠 살, 북쪽 절반: 유리 현관
        w = A[min(i, K_ - 1)]; t = 0 if i < K_ else w.L
        if i % 2 == 0: w.box('v_gl', t - .05, t + .05, -1.1, .1, y - .8, yA, '#a9bdb8', 'frlk'); w.box('paint', t - .08, t + .08, .1, .22, y - .8, yA, '#8d9497', 'frlk')
    for i, w in enumerate(A):
        if i < md: z = w.sub(0, w.L, -3.0); z.y0 = y0; z.f('v_st', 0, z.L, 0, y0, yA, PK, (1.5, .9)) if i % 7 not in (3, 4) else lobby(z, y0, yA, 0, bay=1.3, ys=(y + 2.6,), col='#54595c', tint='#a9b9b2')
        else: z = w.sub(0, w.L, -.9); lobby(z, y0, yA, 0, bay=1.3, ys=(y + 2.6,), col='#3a3f42', door=(.5,) if i % 3 == 1 else (), tint='#b9ab98')
    for i in (int(md) + 2, int(md) + 7, int(md) + 12): w = A[i]; w.box('v_pl', -1.9, w.L + 1.9, .2, 1.7, y + 3.0, y + 3.22, '#dfe2e2', 'frltbk')
    roof = Polygon([tuple(p) for p in c3] + [D(800, 130), D(795, 160), D(820, 235), D(850, 262)]).buffer(0).difference(U.buffer(.3)); [(flat('v_gl', q, yA + .5, '#b9c8cc'), flat('v_pl', q, yA, '#c9c8c2', False)) for q in geoms(roof, 3)]
    # 광장 바닥의 검은 돌 줄무늬
    A0, A1, B0, B1 = [np.array(D(*p)) for p in ((880, 158), (913, 178), (864, 216), (897, 236))]
    for i in range(14):
        t = i / 13; a, b = A0 + (B0 - A0) * t, A1 + (B1 - A1) * t; n_ = np.array([-(b - a)[1], (b - a)[0]]) / np.hypot(*(b - a)) * .42 * S; E_2 = [a + (b - a) * k / 5 for k in range(6)]
        for p, q in zip(E_2, E_2[1:]): R_ = [p - n_, q - n_, q + n_, p + n_]; V = [(X(r[0]), YG(*r) + .05, Z(r[1])) for r in R_]; V = V if np.cross(np.subtract(V[1], V[0]), np.subtract(V[2], V[0]))[1] > 0 else V[::-1]; SITEU_.contains(Polygon(R_)) and quad('v_pl', *V, None, L3('#4b4c4d'))
    # 젖빛 유리 전시관: 밖으로 기운 굽은 벽, 살이 촘촘한 유리 지붕
    g = B['woo'].buffer(-2.2).buffer(2.2, 5).simplify(.25); y = by_('woo'); y0 = low(g); R_ = ring(g); n = len(R_); W = [Wall(R_[i], R_[(i + 1) % n]) for i in range(n)]; top = []; HG = y + 8.8; lean = 1.1
    for i in range(n): v = np.array(W[i - 1].n) + np.array(W[i].n); v /= max(.5, np.hypot(*v)); top.append((R_[i][0] + v[0] * lean, R_[i][1] + v[1] * lean))
    dr = max(range(n), key=lambda i: W[i].n[0] * .95 - W[i].n[1] * .25 + min(W[i].L, 5) * .05)
    for i, w in enumerate(W):
        a, b, c_, d_2 = np.array(R_[i]), np.array(R_[(i + 1) % n]), np.array(top[(i + 1) % n]), np.array(top[i]); m = max(1, round(w.L / 1.6)); at2 = lambda s, t, o=0: (lambda p: (p[0] + w.n[0] * o, y0 + (HG - y0) * t, p[1] + w.n[1] * o))((a + (b - a) * s) * (1 - t) + (d_2 + (c_ - d_2) * s) * t)
        for k in range(m):
            for j in range(7): quad('v_pl', at2(k / m, j / 7), at2((k + 1) / m, j / 7), at2((k + 1) / m, (j + 1) / 7), at2(k / m, (j + 1) / 7), None, vary(rq.choice(['#b4beb2', '#abb6a9', '#bcc6ba', '#a5b1a5']), .04))
            bar('paint', at2(k / m, 0, .03), at2(k / m, 1, .03), .05, '#8a958f')
        [bar('paint', at2(0, j / 7, .03), at2(1, j / 7, .03), .05, '#8a958f') for j in range(1, 8)]; bar('v_pl', at2(0, 1), at2(1, 1), .3, '#b9c0bc')
        if i == dr: z = w.sub(0, w.L, .25); lobby(z, y0, y + 3.3, 0, s0=max(0, w.L / 2 - 2.6), s1=min(w.L, w.L / 2 + 2.6), bay=1.2, ys=(y + 2.5,), col='#1f2325', door=(.5,), tint='#8a968f'); z.box('paint', max(0, w.L / 2 - 2.8), min(w.L, w.L / 2 + 2.8), -.3, .9, y + 3.3, y + 3.6, '#1f2325')
    tp = Polygon([(p[0] * S + OX, p[1] * S + OZ) for p in top]).buffer(0); flat('v_gl', tp, HG - .5, '#cfdcdc'); b = tp.bounds; an = .32; cc = tp.centroid
    for d_, st in ((an, 1.5), (an + pi / 2, 3)):
        for k in range(-24, 25):
            o_ = np.array((-sin(d_), cos(d_))) * k * st * S + (cc.x, cc.y); v = np.array((cos(d_), sin(d_))) * 90; h = LineString([tuple(o_ - v), tuple(o_ + v)]).intersection(tp)
            for s_ in getattr(h, 'geoms', [h]):
                if s_.geom_type == 'LineString' and s_.length > 1: p, q = s_.coords[0], s_.coords[-1]; bar('paint', (X(p[0]), HG - .42, Z(p[1])), (X(q[0]), HG - .42, Z(q[1])), .09 if st < 2 else .16, '#f1f4f3')
SITEU_ = unary_union(SITE)

# 퍼시픽타워·서소문로 쪽·서쪽 건물들과 골목의 작은 집
from bld3 import *
def pacific():
    ST = '#e8e5df'; GLS = ['#3f6688', '#4d7699', '#33566f', '#5b87aa', '#2b4558']; g = B['pac']; y = by_('pac'); y0 = low(g); yb = y + 15.4; t = off(g, -2.2); fh = 3.85; nf = 17; H = yb + nf * fh
    for w in Ws(t):
        n = round(w.L / 3.05); st = w.L / n; punch(w, yb, nf, fh, n, 1.75, 1.8, 1.0, .5, ST, (st / 2, fh / 4), GLS, '#42494e', 1, blind=.2, silc='#e9e3d8'); w.y0 = H; c = n // 2
        w.box('v_pl', -.1, w.L + .1, 0, .22, H, H + .5, ST, 'frltb')
        for i in range(n):                                        # 꼭대기: 두 층 높이 긴 창, 가운데는 위가 트인 이빨 모양
            s = i * st; mid = abs(i - (n - 1) / 2) < n * .28; h = H + (7.4 if mid else 8.6); p, q = s + st / 2 - .55, s + st / 2 + .55; w.f('v_st', s, p, 0, H + .5, H + 8.6, ST, (st / 2, fh / 4)); w.f('v_st', q, s + st, 0, H + .5, H + 8.6, ST, (st / 2, fh / 4)); w.f('v_st', p, q, 0, H + .5, H + 1.6, ST, (st / 2, fh / 4)); w.reveal(p, q, -.6, 0, H + 1.6, h, ST); w.f('paint', p, q, -.6, H + 1.6, h - (1.6 if mid else 0), '#3a4349')
            if not mid: w.f('v_st', p, q, 0, h - 1.4, h, ST, (st / 2, fh / 4))
            for k in range(3): w.box('paint', p, q, -.6, -.45, H + 2.6 + k * 1.4, H + 2.7 + k * 1.4, '#7d8588', 'ftb')
        [w.box('v_pl', s0, s1, -.5, .2, H + 8.6, H + 9.1, ST, 'frltbk') for s0, s1 in ((-.1, w.L * .22), (w.L * .78, w.L + .1))]
    flat('v_pl', t, H + 5, '#7f9b87'); f = Fr(g.centroid.x, g.centroid.y, -atan2(toward(Ws(g), (.51, .86), 30).u[1], toward(Ws(g), (.51, .86), 30).u[0])); [box3('v_gl' if k else 'v_st', f, a - 4, a + 4, b - 3, b + 3, H + 5, H + 7.5, L3(c), 'nsewt') for a, b, c, k in ((-8, -8, '#bcd6dd', 1), (-3, 9, '#a9cbe0', 1), (8, -6, '#b9b2a6', 0))]; mast(*f(4, 2, 0)[::2], H + 5, 10)
    for w in Ws(g):                                               # 네 층 높이 돌 기단: 큰 세로 홈과 벽기둥
        n = 9 if w.L > 40 else 7; st = w.L / n; main_ = w.n[1] > .7 and w.L > 40; w.y0 = y0; ent = (3, 5) if main_ else None
        w.f('v_st', 0, w.L, 0, y + 12.2, yb - 1.1, ST, (1.55, .8))
        for i in range(n):
            s = i * st; p, q = s + st * .24, s + st * .76
            if ent and ent[0] <= i <= ent[1]:
                if i == ent[0]: a, b = 3 * st + .6, 6 * st - .6; w.f('v_st', 3 * st, a, 0, y0, y + 12.2, ST, (1.55, .8)); w.f('v_st', b, 6 * st, 0, y0, y + 12.2, ST, (1.55, .8)); w.reveal(a, b, -2.4, 0, y0, y + 12.2, ST); z = w.sub(a, b, -2.4); lobby(z, y0, y + 12.2, 0, bay=1.7, ys=(y + 3, y + 6.2, y + 9.2), col='#4a4037', door=(.25, .75), tint='#a89c8a'); revolve(z, z.L / 2, y, .3, 1.5)
                continue
            w.f('v_st', s, p, 0, y0, y + 12.2, ST, (1.55, .8)); w.f('v_st', q, s + st, 0, y0, y + 12.2, ST, (1.55, .8)); w.reveal(p, q, -.8, 0, y0, y + 12.2, ST); z = w.sub(p, q, -.8); shopfront(z, 0, z.L, y + .05, 3.6, OFF_[i % 4], '#2b2d2f', .02); z.f('v_st', 0, z.L, 0, y0, y + .05, ST, (1.55, .8))
            for a in (y + 3.65, y + 7.9): z.f('v_st', 0, z.L, 0, a, a + 1.9, '#c6beb0', (1.55, .8)); z.gl(0, z.L, -.08, a + 1.9, a + 4.25, pick(GLS)); frame(z, 0, z.L, -.08, a + 1.9, a + 4.25, '#3a4044', .07, 2)
        w.box('v_pl', -.3, w.L + .3, -.3, .4, yb - 1.1, yb - .6, '#cfc7b9'); w.box('v_pl', -.7, w.L + .7, -2.4, .8, yb - .6, yb, '#dcd5c8', 'frltbk'); w.box('v_pl', -.05, w.L + .05, 0, .18, y - .2, y + .7, '#b9b2a6', 'frlt') if not main_ else 0
    w = toward(Ws(g), (-.51, -.86), 30); c = w.L / 2; pts = [(x, 5.4 + 1.6 * (1 - (x / 8.5) ** 2) - (x / 8.5) ** 4 * .8) for x in np.linspace(-8.5, 8.5, 15)]      # 새 날개처럼 휜 현관 지붕
    for (x0, h0), (x1, h1) in zip(pts, pts[1:]):
        A_, B_, C_, D2 = w.P(c + x0, .1, y + h0 + .6), w.P(c + x1, .1, y + h1 + .6), w.P(c + x1, 6.4, y + h1), w.P(c + x0, 6.4, y + h0); quad('paint', D2, C_, B_, A_, None, L3('#4a4744')); dn = lambda p: (p[0], p[1] - .28, p[2]); quad('paint', dn(A_), dn(B_), dn(C_), dn(D2), None, L3('#6a5a48')); quad('paint', dn(D2), dn(C_), C_, D2, None, L3('#2f2d2b'))
    [w.box('paint', c + x - .14, c + x + .14, 4.9, 5.2, y + 5.1, y + 5.3, '#fff0c8', 'b') for x in (-3, -1, 1, 3)]; [cyl('paint', *w.P(c + s, 5.4, 0)[::2], y - .4, y + 5.6, .12, n=10, col='#4a4744') for s in (-6.4, 6.4)]
    [(lambda p: (cyl('v_pl', p[0], p[2], y - .4, y + .6, .55, .62, 12, '#b98a4a'), blob(p[0], y + 1.5, p[2], .75, 1.1, .75, '#3f6a35')))(w.P(c + s, 7.2, 0)) for s in (-7.5, -4.5, 4.5, 7.5)]
def cityhall2():
    GLS = ['#4f80a2', '#5b8db0', '#6b9cbd', '#44718f', '#80adca']; g = B['city']; y = by_('city'); y0 = low(g); yb = y + 9.4; nf = 18; fh = 4.0; H = yb + nf * fh; W = Ws(g); fr = toward(W, (-.44, -.9), 30)
    for w in W:
        n = max(1, round(w.L / 10)) if w.L > 20 else 1; st = w.L / n
        curtain(w, yb, nf, fh, 1.65, [(.7, ['#33566f', '#3a607b'], 0), (.28, ['#5b8db0'], 1), (2.5, GLS, 1), (.5, GLS, 1)], '#284a63', rd=.07, md=.05, mw=.04, mul='#31566f', vent=.01)
        for i in range(n + 1): s = i * st; w.box('paint', max(0, s - .22), min(w.L, s + .22), 0, .24, yb, H, '#2c4558', 'frl')
        w.box('v_pl', 0, w.L, -.3, .5, yb - .5, yb, '#dfe3e4', 'frltb')
    i = off(g, -.35); flat('v_pl', g, yb - .5, '#c9cdce', False)
    for w in Ws(i): lobby(w, y0, yb - .5, 0, bay=1.6, ys=(y + 3.2, y + 5.6), col='#3d5c56', door=(.18, .82) if w.L > 30 else (.5,) if w.L > 12 else (), tint='#8fb0a6')
    flat('v_pl', g, H, '#8c9496'); o = off(g, .2)                  # 꼭대기를 덮는 기울어진 살 지붕
    f = wf(fr, fr.L / 2); dp = 29; sl = lambda b: H + 6.6 + b * -.075
    for a in np.linspace(-fr.L / 2 - .3, fr.L / 2 + .3, 15): bar('paint', f(a, .6, sl(.6)), f(a, -dp, sl(-dp)), .3, '#e3e6e6')
    for b in np.linspace(.6, -dp, 16): bar('paint', f(-fr.L / 2 - .3, b, sl(b)), f(fr.L / 2 + .3, b, sl(b)), .22, '#cfd4d5')
    bar('paint', f(-fr.L / 2 - .5, .7, sl(.7)), f(fr.L / 2 + .5, .7, sl(.7)), .9, '#eef0f0'); bar('paint', f(-fr.L / 2 - .5, -dp, sl(-dp)), f(fr.L / 2 + .5, -dp, sl(-dp)), .7, '#eef0f0')
    for a in (-fr.L / 2, fr.L / 2): bar('paint', f(a, .2, H), f(a, .2, sl(0)), .7, '#eef0f0'); bar('paint', f(a, -dp + .5, H), f(a, -dp + .5, sl(-dp)), .6, '#e3e6e6'); bar('paint', f(a, .7, sl(.7)), f(a, -dp, sl(-dp)), .6, '#eef0f0')
    hut(AF.scale(i, .55, .55), H, 4.2, '#9aa3a6', lv=True); [ahu(f, a, -4.5, H, 3.4, 2, 2) for a in (-13, -6, 6, 13)]
    cy = y + 5.9; w = fr; L = w.L                                  # 길 쪽 유리 차양: 흰 철골 + 유리
    for s in np.linspace(1, L - 1, 13): bar('paint', w.P(s, 0, cy + .9), w.P(s, 4.6, cy - .1), .2, '#eef0f0')
    quad('v_gl', w.P(.6, 4.6, cy + .02), w.P(L - .6, 4.6, cy + .02), w.P(L - .6, 0, cy + 1.05), w.P(.6, 0, cy + 1.05), None, L3('#b9d4da')); quad('v_gl', w.P(L - .6, 4.6, cy), w.P(.6, 4.6, cy), w.P(.6, 0, cy + 1.02), w.P(L - .6, 0, cy + 1.02), None, L3('#9fbcc4')); w.box('paint', .4, L - .4, 4.5, 4.9, cy - .35, cy + .25, '#f1f3f3', 'frltbk')
    z = toward(Ws(i), (-.44, -.9), 30); letters('ctE', z, .55, y + 3.5, 8.8, '서소문2청사', o=.75, deep=4); revolve(z, z.L * .55, y, .6, 1.55, 2.7, '#c6c9ca'); put('ctP', z, .17, y + 3.3, W=6.2, o=.6, shop='서소문2청사', deep=3); steps(w.sub(1, L * .45, .3), 0, L * .45 - 1, y + .02, 4, .4, .14, '#bdb9b0')
    # 앞마당의 흰 나무 모양 조형물
    p = w.P(L - 3.5, 6.2, 0); rr = random.Random(5); yy = y - .3; cyl('paint', p[0], p[2], yy, yy + 2.6, .26, .17, 10, '#f4f6f7', False); cyl('v_pl', p[0], p[2], yy - .1, yy + .25, 1.5, n=20, col='#c9ccca')
    def br(a, d, l, k):
        e = tuple(a[m] + d[m] * l for m in range(3)); bar('paint', a, e, .05 + k * .035, '#f4f6f7')
        if k == 0: cyl('paint', e[0], e[2], e[1] - .12, e[1] + .12, .13, n=8, col='#dfe6ff'); return
        for _ in range(3): a_, t_ = rr.uniform(0, 2 * pi), rr.uniform(.35, .8); v = np.array(d) + np.array((cos(a_) * t_, rr.uniform(-.1, .3), sin(a_) * t_)); v /= np.linalg.norm(v); br(e, tuple(v), l * rr.uniform(.6, .8), k - 1)
    for a_ in np.arange(0, 2 * pi, 2 * pi / 5): v = np.array((cos(a_) * .55, 1, sin(a_) * .55)); v /= np.linalg.norm(v); br((p[0], yy + 2.4, p[2]), tuple(v), 1.5, 3)
def ena():
    LG = '#c9c6c1'; DG = '#5f6468'; GLS = ['#5f9cc4', '#70adcf', '#4f8ab2', '#86bcd8', '#a3cbdc']; g = B['ena']; y = by_('ena'); y0 = low(g); W = Ws(g); fr = toward(W, (-.36, -.93), 30); fh = 3.9; HP = y + 6 + 7 * fh; H = y + 6 + 18 * fh; t = off(g, -2.2)
    f = wf(fr, 0); box_ = Polygon([(lambda p: (p[0] * S + OX, p[2] * S + OZ))(f(a, b, 0)) for a, b in ((-1, 1), (fr.L * .6, 1), (fr.L * .6, -13), (-1, -13))]).buffer(0); pod = max(geoms(g.intersection(box_), 0), key=lambda q: q.area)      # 앞으로 나온 아홉 층 돌 상자
    for w in Ws(t):
        if abs(w.n[1]) > .7 or w.L < 20: curtain(w, y + 6, 18, fh, 1.5, [(1.15, ['#8fa5b0', '#9db1ba'], 0), (2.1, GLS, 1), (.65, ['#a9bac2'], 0)], '#c3ccd0', rd=.16, rh=.1, md=.05, mul='#8d9ca4')
        else: curtain(w, y + 6, 18, fh, 1.5, [(1.15, ['#8fa5b0', '#9db1ba'], 0), (2.1, GLS, 1), (.65, ['#a9bac2'], 0)], '#c3ccd0', rd=.16, rh=.1, md=.05, mul='#8d9ca4', s0=w.L * .24); w.box('v_st', 0, w.L * .24, -.2, .5, y + 6, H + 3, DG, 'frltb', (1.5, .975)); w.box('v_st', w.L * .52, w.L * .6, 0, .5, y + 6, H + 2, LG, 'frlt', (1.5, .975))
    w = toward(Ws(t), (-.36, -.93), 20); w.box('v_st', w.L * .86, w.L, -.2, .7, y + 6, H + 3, DG, 'frltb', (1.5, .975)); [q.box('v_pl', -.1, q.L + .1, -.5, .35, H, H + 1.6, LG, 'frltbk') for q in Ws(t)]; flat('v_pl', t, H + .2, '#8d9292'); roofkit(t, H + .2, 4, .4, 3.6, LG, 2, seed=4)
    for w in Ws(pod):
        w.y0 = y + 6
        if w.L < 8: w.f('v_st', 0, w.L, 0, y + 6, HP, LG, (1.5, .975)); continue
        for j in range(7):
            a = y + 6 + j * fh; wide = w.n[1] < -.7; s0, s1 = (w.L * .3, w.L * .94) if wide else (w.L * .18, w.L * .82); ya, yb = a + 1.1, a + 3.0; w.f('v_st', 0, w.L, 0, a, ya, LG, (1.5, .975)); w.f('v_st', 0, w.L, 0, yb, a + fh, LG, (1.5, .975)); w.f('v_st', s1, w.L, 0, ya, yb, LG, (1.5, .975)); n = round((s1 - s0) / 1.5); w.reveal(s0, s1, -.3, 0, ya, yb, LG); [w.gl(s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n, -.3, ya, yb, pick(GLS)) for i in range(n)]; frame(w, s0, s1, -.3, ya, yb, '#7f8a90', .06, n, (ya + .6,))
            p, q = w.L * .1, w.L * .1 + 1.5
            if wide: w.f('v_st', 0, p, 0, ya, yb, LG, (1.5, .975)); w.f('v_st', q, s0, 0, ya, yb, LG, (1.5, .975)); w.reveal(p, q, -.3, 0, ya, yb, LG); w.gl(p, q, -.3, ya, yb, pick(GLS)); frame(w, p, q, -.3, ya, yb, '#7f8a90', .06, 2); j % 2 == 0 and w.box('v_lv', w.L * .2, w.L * .2 + 1.4, 0, .1, ya - .5, yb + .3, '#c3c9cb')
            else: w.f('v_st', 0, s0, 0, ya, yb, LG, (1.5, .975))
        w.box('v_pl', -.1, w.L + .1, -.5, .15, HP, HP + 1.2, LG, 'frltbk')
    flat('v_pl', pod, HP + .1, '#8f9a86'); [blob(X(p.x), HP + .8, Z(p.y), 1, .8, 1, '#6d9a43') for p in [off(pod, -1.6).exterior.interpolate(k, True) for k in np.linspace(.05, .95, 8)]]
    for w in W: w.y0 = y0; w.box('v_st', 0, w.L, -.3, .05, y + 5.0, y + 6, '#4d5154', 'frltb', (1.5, 1)); n = max(1, round(w.L / 6)); z = w.sub(0, w.L, -.5); lobby(z, y0, y + 5, 0, bay=1.5, ys=(y + 3.3,), col='#33383b', door=(.5,) if w.L > 8 else (), tint='#c9cfce'); [w.box('v_st', max(0, w.L * i / n - .4), min(w.L, w.L * i / n + .4), -.5, .1, y0, y + 5, '#4d5154', 'frl', (.8, 1)) for i in range(n + 1)]
    flat('v_pl', g.difference(pod), y + 6, '#8d9292');
def yuwon():
    BK = '#2a2c2f'; GLS = ['#8a8f90', '#9d9a8d', '#6f7a80', '#b3a98f', '#5b666d', '#a8b4ba']; g = B['yuwon']; y = by_('yuwon'); y0 = low(g); t = off(g, -1.2).buffer(-4.2 * S).buffer(4.2 * S, quad_segs=1); yb = y + 9; fh = 3.6; nf = 14; H = yb + nf * fh
    for w in Ws(t):
        n = round(w.L / 3.0); st = w.L / n
        for i in range(n):
            a, b = i * st + .5, (i + 1) * st - .5
            for j in range(nf): z = yb + j * fh; w.gl(a, (a + b) / 2, -.35, z + 1.0, z + fh, pick(GLS)); w.gl((a + b) / 2, b, -.35, z + 1.0, z + fh, pick(GLS)); w.f('paint', a, b, -.33, z, z + 1.0, '#34373a'); w.box('paint', a, b, -.35, -.25, z + .95, z + 1.05, '#54585b', 'ftb')
            w.box('paint', (a + b) / 2 - .05, (a + b) / 2 + .05, -.35, -.2, yb, H, '#3a3d40', 'frl')
        [w.box('v_pl', max(0, i * st - .5), min(w.L, i * st + .5), -.35, .3, yb, H + 2.6, BK, 'frl') for i in range(n + 1)]; w.f('paint', 0, w.L, -.3, H, H + 2.6, '#232527'); w.box('v_pl', -.1, w.L + .1, -.7, .35, H + 2.6, H + 3.1, BK, 'frltbk')
    flat('v_pl', t, H + .8, '#8d9290'); roofkit(t, H + .8, 3, .45, 3.6, '#4a4d50', 1, seed=6); flat('v_pl', g, yb, '#55595b')
    for w in Ws(g):
        w.y0 = y0; w.box('v_pl', -.05, w.L + .05, -.3, .2, yb - 1.6, yb, '#3a3d40', 'frltb'); m = max(1, round(w.L / 6)); st = w.L / m
        for i in range(m): z = w.sub(i * st + .45, (i + 1) * st - .45, -.4); shopfront(z, 0, z.L, y + .05, 3.4, OFF_[i % 4], '#1f2123'); z.f('v_pl', 0, z.L, 0, y0, y + .05, '#4a4d50'); z.box('paint', 0, z.L, 0, .15, y + 3.45, y + 4.4, '#33363a', 'ftb'); z.gl(0, z.L, .02, y + 4.4, yb - 1.6, '#56636a'); frame(z, 0, z.L, .02, y + 4.4, yb - 1.6, '#1f2123', .08, 3)
        [w.box('v_st', max(0, i * st - .45), min(w.L, i * st + .45), -.4, .1, y0, yb - 1.6, '#4a4d50', 'frl', (.9, .9)) for i in range(m + 1)]
def punched(k, n, fh, bay, ww, wh, col, gls, rim, seed, f1=5.2, base='#6f6a64', nx=2, dep=.35, tile=None, crown=0, fr='#4a5054'):      # 돌벽에 창이 뚫린 건물 한 채
    g = B[k]; y = by_(k); y0 = low(g); H = y + f1 + (n - 1) * fh; gg = g.simplify(1.2)
    for w in Ws(gg, 1.5): m = max(1, round(w.L / bay)); st = w.L / m; punch(w, y + f1, n - 1, fh, m, min(ww, st - .5), wh, .95, dep, col, tile or (st / 2, fh / 4), gls, fr, nx, silc=rim) if w.L > 2.4 else (setattr(w, 'y0', y + f1), w.f('v_st', 0, w.L, 0, y + f1, H, col, tile or (1.5, fh / 4)))
    ground_(gg, y, y0, f1, base); parapet(gg, H, 1.3 + crown, rim); band(gg, H + 1 + crown, H + 1.3 + crown, .2, rim, 'v_pl'); roofkit(gg, H, 4, .42, 3.6, rim, 2, seed=seed); return gg, y, H, Ws(gg, 1.5)
def ground_(g, y, y0, f1, base, seed=0, cu=None):                          # 1층: 가게와 기둥
    for w in Ws(g):
        w.y0 = y0; m = max(1, round(w.L / 6)); st = w.L / m; w.box('v_pl', -.05, w.L + .05, -.2, .3, y + f1 - .45, y + f1, '#c6c1b7', 'frltb'); w.f('v_st', 0, w.L, 0, y + 3.5, y + f1 - .45, base, (1.5, .8))
        for i in range(m): a, b = i * st + .45, (i + 1) * st - .45; w.reveal(a, b, -.5, 0, y0, y + 3.5, base); z = w.sub(a, b, -.5); shopfront(z, 0, z.L, y + .05, 3.45, 0 if cu is not None and dist(cu.a, w.a) < .1 and i == int(.3 * m) else OFF_[(i + seed) % 4]); z.f('v_pl', 0, z.L, 0, y0, y + .05, '#8d8982')
        for i in range(m + 1): a, b = max(0, i * st - .45), min(w.L, i * st + .45); w.f('v_st', a, b, 0, y0, y + 3.5, base, (1.5, .8))
def glassy(k, n, fh, rows, rail, rim, seed, f1=5.6, base='#565a5d', bay=1.5, **kw):      # 유리 건물 한 채
    g = B[k].simplify(1.2); y = by_(k); y0 = low(g); H = y + f1 + (n - 1) * fh
    for w in Ws(g): curtain(w, y + f1, n - 1, fh, bay, rows, rail, **kw)
    ground_(g, y, y0, f1, base, seed); parapet(g, H, 1.3, rim); roofkit(g, H, 4, .42, 3.8, rim, 2, seed=seed); return g, y, H, Ws(g)
def west():
    # 이마트 본사·KB국민은행: 로드뷰처럼 하늘이 비치는 푸른 유리판, 남동쪽 좁은 면만 짙은 청록 유리
    SKY_ = ['#86aede', '#8db4e2', '#94bae6', '#7fa8da', '#9cc0e9']; DKG = ['#25413f', '#2e4d4a', '#1d3534', '#3a5b57', '#466a66', '#9fb3ad']
    for k, nfl, seed in (('kb', 14, 11), ('emart', 18, 12)):
        g = B[k].simplify(1.2); y = by_(k); y0 = low(g); fh = 4.0; H = y + 5.6 + (nfl - 1) * fh
        for w in Ws(g):
            if w.n[1] > .6: curtain(w, y + 5.6, nfl - 1, fh, 1.5, [(1.1, ['#1b2f2e', '#213836'], 0), (2.9, DKG, 1)], '#3d5452', rd=.1, rh=.1, md=.06, mul='#2c4240', vent=.01, lit=.12)
            else: curtain(w, y + 5.6, nfl - 1, fh, 1.35, [(1.3, SKY_, 1), (1.35, SKY_, 1), (1.35, SKY_, 1)], '#9fbce0', rd=.02, rh=.025, md=.02, mw=.025, vent=0, lit=0)
        ground_(g, y, y0, 5.6, '#565a5d', seed, toward(Ws(g), S_, 10) if k == 'emart' else None); [(w.box('v_gl', 0, w.L, -.06, .05, H, H + 1.3, '#8db4e2', 'fk'), w.box('paint', -.03, w.L + .03, -.2, .08, H + 1.3, H + 1.42, '#c3d3e6', 'frltb')) for w in Ws(g)]; flat('v_pl', g, H, '#8d9492'); roofkit(g, H, 4, .42, 3.4, '#a9b4c0', 2, seed=seed); W = Ws(g)
        if k == 'emart': w = toward(W, (.84, -.5), 15); letters('emE', w, .8, H - 3.9, 9, '이마트 본사', o=.35, deep=4, rail='#8fb0da'); board('cu', toward(W, S_, 10), .3, y + 4.15, .8, '이마트 본사')
    # 에스원: 층마다 겹줄이 도는 짙은 유리, 위로 들린 지붕판
    g = B['s1'].simplify(1.2); y = by_('s1'); y0 = low(g); fh = 3.9; H = y + 5.6 + 18 * fh
    for w in Ws(g):
        nb = w.n[0] > .7; GLS = ['#7fa6cc', '#8fb4d6', '#9dc0de', '#6f97be'] if nb else ['#1f3a40', '#28464c', '#1a3035', '#32555c', '#3f6a6e']; GT = ['#6fc0c6', '#86d0d2', '#5aaab4']
        for j in range(18): curtain(w, y + 5.6 + j * fh, 1, fh, 1.6, [(1.15, ['#7f9fc0'] if nb else ['#1a2a2e', '#22353a'], 1), (2.75, GT if j > 13 and not nb else GLS, 1)], '#2a3236', rd=0, md=.05, mw=.045, mul='#3a474b', lit=.05 if nb else .16); z = y + 5.6 + j * fh; [w.box('paint', 0, w.L, 0, .3, z + e, z + e + .12, '#8f9a9c', 'frltb') for e in (-.05, .22)]
        w.f('paint', 0, w.L, -2, H, H + 4.2, '#2c3336'); m = max(1, round(w.L / 5)); [w.box('v_pl', w.L * i / m - .2, w.L * i / m + .2, -.5, -.1, H, H + 4.2, '#8f9a9c', 'frlk') for i in range(m + 1)]
    flat('v_pl', g, H, '#7f8683'); band(g, H + 4.2, H + 5.2, .9, '#cfcac0', 'v_pl', inn=3); flat('v_pl', off(g, -3), H + 5, '#8d9190'); ground_(g, y, y0, 5.6, '#3a4043', 2)
    # HSBC: 회색 돌띠 + 거울 띠창
    g = B['hsbc'].simplify(1.2); y = by_('hsbc'); y0 = low(g); ST = '#c6c5c2'; fh = 4.0; yb = y + 5.6; H = yb + 15 * fh; ribbon(g, yb, 15, fh, 1.85, .25, ST, (1.5, .925), ['#4f6a88', '#6583a2', '#7d9bb8', '#3f566f', '#93aec6'], 1.5, '#4f565c', inn=.3, tr=(.72,), gk=1.3); o = off(g, .25)
    for w in Ws(o): w.y0 = H; w.f('v_st', 0, w.L, 0, H, H + 1.2, ST, (1.5, 1)); w.box('v_lv', .6, w.L - .6, -.1, .02, H + 1.2, H + 3.6, '#8d9194', 'f'); w.f('v_st', 0, .6, 0, H + 1.2, H + 3.6, ST, (1.5, 1)); w.f('v_st', w.L - .6, w.L, 0, H + 1.2, H + 3.6, ST, (1.5, 1)); w.f('v_st', 0, w.L, 0, H + 3.6, H + 8.2, '#c6c2bb', (1.5, 1.15))
    flat('v_pl', o, H + 7, '#8f9a80'); flat('v_pl', o.difference(off(g, -.3)), H + 8.2, '#c6c2bb'); [quad('v_pl', (b[0], H + 7, b[1]), (a[0], H + 7, a[1]), (a[0], H + 8.2, a[1]), (b[0], H + 8.2, b[1]), None, L3(ST, .8)) for a, b in edges(off(g, -.3))]; roofkit(g, H + 7, 3, .36, 3, '#bdb9b2', 2, seed=14); ground_(g, y, y0, 5.6, '#8f8b84', 1); W = Ws(o)
    for d in ((.84, -.5), (.5, .84)): w = toward(W, d, 10); s, Wd, h = letters('hsR', w, .36, H + 4.5, 8.4, 'HSBC빌딩', o=.4, deep=4); put('hsL', w, (s + Wd / 2 + 2.1) / w.L, H + 4.6, W=2.7, o=.4, shop='HSBC빌딩', deep=3); put('hsK', w, (s + Wd / 2 + 6) / w.L, H + 4.6, W=4.2, o=.4, shop='HSBC빌딩', deep=4)
def small():
    g, y, H, W = punched('hana', 14, 3.8, 3.5, 2.7, 1.85, '#9c6d5d', ['#3a4f60', '#4b6273', '#5d7688', '#2f4150'], '#a87f70', 15, base='#5f4a42')
    g, y, H, W = punched('jumin', 6, 3.5, 3.0, 2.3, 1.7, '#e9e8e3', ['#4a6474', '#5b7888', '#6f8d9c'], '#d5d6d2', 16, 4.5, '#8f958f', fr='#e3e6e6'); w = toward(W, (.84, .5), 6); board('jmE', w, .5, y + 3.55, .85, '소공동주민센터', o=.32)
    g = B['church'].simplify(1); y = by_('church'); y0 = low(g); BR = '#a06553'; HC = y + 11.5                 # 서소문교회: 붉은 벽돌, 뾰족창, 종탑
    def gothic(w, s, a, h, b=.55, o=.03): w.f('v_gl', s - b, s + b, o, a, a + h, '#5f7f9a'); tri('v_gl', w.P(s - b, o, a + h), w.P(s + b, o, a + h), w.P(s, o, a + h + 1.1), ((0, 0),) * 3, L3('#5f7f9a')); [w.box('paint', s + d - .05, s + d + .05, o, o + .1, a, a + h, '#e6ddd0', 'frl') for d in (-b, 0, b)]; w.box('v_pl', s - b - .1, s + b + .1, 0, .2, a - .18, a, '#d9cfc0'); [bar('paint', w.P(s + d * b, o + .05, a + h), w.P(s, o + .05, a + h + 1.1), .12, '#e6ddd0') for d in (-1, 1)]; w.box('paint', s - b, s + b, o, o + .07, a + h * .5, a + h * .5 + .08, '#e6ddd0', 'ftb')
    for w in Ws(g): w.y0 = y0; w.f('v_bk', 0, w.L, 0, y0, HC, BR); m = max(1, round(w.L / 4)); [w.box('v_bk', w.L * i / m - .25, w.L * i / m + .25, 0, .35, y0, HC - 1, BR, 'frlt') for i in range(1, m)]; w.L > 3 and [gothic(w, w.L * (i + .5) / m, y + 3.4, 4.6) for i in range(m)]
    parapet(g, HC, .9, '#b9654c'); c = g.representative_point(); q = Fr(c.x - 18, c.y + 2, .2); box3('v_bk', q, -2.3, 2.3, -2.3, 2.3, y, y + 19, L3(BR), 'nsew'); box3('v_pl', q, -2.6, 2.6, -2.6, 2.6, y + 19, y + 19.5, L3('#d9cfc0'), 'nsewtb'); [box3('v_lv', q, *z, y + 14.5, y + 17.8, L3('#8d6a5a'), 'nsew') for z in ((-.8, .8, -2.34, 2.34), (-2.34, 2.34, -.8, .8))]; A_ = [q(a, b, y + 19.5) for a, b in ((-2.4, 2.4), (2.4, 2.4), (2.4, -2.4), (-2.4, -2.4))]; [tri('paint', A_[j], A_[(j + 1) % 4], q(0, 0, y + 27), ((0, 0),) * 3, '#4f6f66') for j in range(4)]; bar('paint', q(0, 0, y + 27), q(0, 0, y + 29.8), .2, '#eef0f1'); bar('paint', q(-.8, 0, y + 28.9), q(.8, 0, y + 28.9), .2, '#eef0f1'); w = toward(Ws(g), S_, 6); doors(w, w.L / 2, y, .05, 2.7, 2, '#5a3a2a', 1.1)
    LN = unary_union([v['line'] for v in SEG]); LW = list(SG.LOWS); PAL = dict(brick=['#a06a58', '#a97462', '#8f5f50'], beige=['#d6c8ae', '#ccbca0', '#dccfb9'], white=['#e9e7e1', '#dfe0dc', '#f0eee8'], grey=['#a9acab', '#999d9e', '#b5b6b2'], hotel=['#cfcac0', '#bfb9ae'])
    KIND = {'CU': 'mart', '파리바게뜨': 'bakery', '가배도': 'cafe', '슬로우캘리': 'cafe', '그릭팩토리': 'cafe', '누구나홀딱반한닭': 'pub', '히바리': 'pub', 'ENA스위트호텔': 'office', '선교교육관': 'office'}
    AW = ['#8f2f2a', '#2f5a48', '#33415a', '#b8862f', '#5a3f30']; r = random.Random(21)
    ALLF = [l[3] for l in LOW] + list(B.values())
    for j, (n, f_, m, g) in enumerate(LOW):
        y = by_('L%d' % j); y0 = low(g); fh = 3.25; H = y + 3.7 + (f_ - 1) * fh; col = r.choice(PAL[m]); tile = (1.5, 1.08) if f_ > 5 else (1.1, .55); mm = 'v_bk' if m == 'brick' else 'v_st'; W = Ws(g)
        def sc(w): q = w.P(w.L / 2, 1.5, 0); return LN.distance(Point(q[0] * S + OX, q[2] * S + OZ)) - min(w.L, 9) * .5
        def shut(w): return any(o is not g and o.distance(Point((lambda q: (q[0] * S + OX, q[2] * S + OZ))(w.P(w.L * t, d, 0)))) < .3 for t in (.3, .5, .7) for d in (.6, 1.6, 2.6) for o in ALLF)      # 옆집에 막힌 벽
        fr = min([w for w in W if w.L > 2.5 and not shut(w)] or [w for w in W if w.L > 2.5], key=sc); rib = f_ >= 5 and r.random() < .55; rimc = r.choice([None, '#d8d4ca', '#8a867c', '#e6e3da']); belt = m in ('beige', 'hotel', 'white') or r.random() < .4; quoin = f_ >= 6 and r.random() < .7; beltc = r.choice(['#cfcabf', '#dad6cc', '#b9b4a8']); GLS = ['#6a8290', '#7a93a0', '#8ba5b0', '#5c7482', '#9cb4bd']; fc = r.choice(['#3a3d40', '#e6e8e8', '#5a5f63'])
        for w in W:
            w.y0 = y + 3.7; road = sc(w) < sc(fr) + 6
            near = w.P(w.L / 2, .7, 0); near = Point(near[0] * S + OX, near[2] * S + OZ); tight = any(o is not g and o.contains(near) for o in ALLF)
            if w.L < 2 or tight: w.f(mm, 0, w.L, 0, y + 3.7, H, col, tile)
            elif road and rib:
                for k in range(f_ - 1): a = y + 3.7 + k * fh; w.f(mm, 0, w.L, 0, a, a + .95, col, tile); w.f(mm, 0, w.L, 0, a + 2.75, a + fh, col, tile); w.f(mm, 0, .35, 0, a + .95, a + 2.75, col, tile); w.f(mm, w.L - .35, w.L, 0, a + .95, a + 2.75, col, tile); w.reveal(.35, w.L - .35, -.2, 0, a + .95, a + 2.75, col); q = max(1, round((w.L - .7) / 1.4)); z = (w.L - .7) / q; [w.gl(.35 + i * z, .35 + (i + 1) * z, -.2, a + .95, a + 2.75, pick(GLS)) for i in range(q)]; frame(w, .35, w.L - .35, -.2, a + .95, a + 2.75, fc, .06, q, (a + 2.25,)); w.box('v_pl', 0, w.L, 0, .12, a + .8, a + .95, '#c9c5bb', 'frltb')
            else: q = max(1, round(w.L / 3.1)); ww = min(1.9, w.L / q - .6); ww > .5 and punch(w, y + 3.7, f_ - 1, fh, q, ww, 1.5, 1.0, .18, col, tile, GLS, fc, 2, silc='#d2cec4', skip=None, blind=.3, m=mm, rim=rimc)
            if w.L > 2 and not tight and belt: [w.box('v_pl', -.02, w.L + .02, 0, .1, y + 3.7 + k * fh - .1, y + 3.7 + k * fh + .1, beltc, 'frltb') for k in range(1, f_ - 1)]
            if w.L > 5 and not tight and quoin: [w.box('v_pl', a, b, 0, .14, y + 3.7, H + .8, beltc, 'frl') for a, b in ((0, .55), (w.L - .55, w.L))]
            if road and w.L > 2.5:
                nb = max(1, round((w.L - .5) / 5)); sb = (w.L - .5) / nb; PC = {'mart': 0, 'cafe': 1, 'food': 2, 'pub': 3, 'office': 4, 'bakery': 5}; k0 = PC[KIND.get(n, 'food' if f_ < 8 else 'office')]
                for b_ in range(nb):
                    a, b = .25 + b_ * sb + (.18 if b_ else 0), .25 + (b_ + 1) * sb - (.18 if b_ < nb - 1 else 0); shopfront(w, a, b, y + .05, 2.75, k0 if b_ == nb // 2 or n in KIND else r.choice([1, 2, 3, 4, 5]), r.choice(['#2e3134', '#3a2a20', '#55585b', '#8d9194'])); b_ < nb - 1 and w.box(mm, b, b + .36, 0, .16, y0, y + 3.6, col, 'frl', tile)
                w.box('v_pl', .1, w.L - .1, 0, .2, y + 3.55, y + 3.7, '#c9c5bb', 'frltb'); w.box('paint', .25, w.L - .25, 0, .1, y + 2.82, y + 3.5, r.choice(['#3a3d40', '#4a443c', '#6a6d6e', '#8a8478']), 'frltb')
                w.y0 = y0; w.f(mm, 0, w.L, 0, y0, y + .05, '#8f8b83', (1, .5)); w.f(mm, 0, .25, 0, y, y + 3.7, col, tile); w.f(mm, w.L - .25, w.L, 0, y, y + 3.7, col, tile); w.f(mm, .25, w.L - .25, 0, y + 2.8, y + 3.7, col, tile)
            elif tight: w.y0 = y0; w.f(mm, 0, w.L, 0, y0, y + 3.7, col, tile)
            else: w.y0 = y0; w.f(mm, 0, w.L, 0, y0, y + 3.7, col, tile); w.L > 4 and doors(w, w.L * .3, y, .02, 2.2, 1, '#6a6f73'); w.L > 3 and aircon(w, w.L * .65, y + 2.2)
            if not road and not tight and w.L > 4: [aircon(w, r.uniform(.3, w.L - 1.3), y + 3.9 + k * fh) for k in range(f_ - 1) if r.random() < .45]; x = w.L - .2; w.box('paint', x - .06, x + .06, .02, .16, y0, H, '#9a9d9e', 'frl')
            w.box('v_pl', -.06, w.L + .06, -.3, .14, H + .8, H + 1.02, '#d2cec4', 'frltbk')
        parapet(g, H, .85, col, .3, floor='v_pl', fcol=r.choice(['#7f9b87', '#9aa09c', '#8d9a8a'])); i = off(g, -.8); c = i.centroid
        if i.area > 60: f = Fr(c.x, c.y, -atan2(fr.u[1], fr.u[0])); box3('v_st', f, -1.7, 1.7, -1.5, 1.2, H, H + 2.6, L3(col), 'nsewt'); q = f(2.9, .2, 0); cyl('v_pl', q[0], q[2], H + .5, H + 1.9, .75, n=14, col=r.choice(['#2f6fb0', '#e6c23a', '#d5d8d8'])); ahu(f, -3.2, 0, H, 1.1, .5, 1.0, '#dcdedd')
        if n == '만족오향족발': put('mjV', fr, .93, y + 3.95, h=2.7, o=.4, shop='골목 가게', deep=3)
        if n in LW or n == 'CU': h = .82 if f_ < 7 else 1.0; board('lw%d' % LW.index(n) if n != 'CU' else 'cu', fr, .5, y + 2.86, h, '골목 가게', th=.22, lamp_=f_ < 6); (f_ < 5 and fr.L > 4) and awning(fr, .4, fr.L - .4, y + 2.25, AW[j % 5], .95) if j % 3 == 0 else 0

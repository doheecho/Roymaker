# 평화시장 서관·동관, 두 관 사이 문(DEWM)과 다리, 통일상가길, 을지상가, 구민회관, 동화상가 — build.py에서 exec (E 좌표, 높이 m)
def ball(p, r, col='#eceaf2', n=10, k=5):
    P = lambda i, j: (p[0] + r * sin(pi * j / k) * cos(2 * pi * i / n), p[1] - r * cos(pi * j / k), p[2] - r * sin(pi * j / k) * sin(2 * pi * i / n))
    [quad('paint', P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1), None, col) for i in range(n) for j in range(k)]
def facing(k, dx, dz, lo=2): d = np.array((dx, dz)) / hypot(dx, dz); return sorted((w for w in walls(B[k]) if w.n @ d > .75 and w.L > lo), key=lambda w: -w.L)
def rail_(w, y, o=.05, h=1.0, col='#3d4246'): [w.box('paint', 0, w.L, o - .03, o + .03, y + q, y + q + .06, col, 'fkt') for q in (h, h * .55)]; [w.box('paint', s, s + .06, o - .03, o + .03, y, y + h, col, 'fkrl') for s in np.linspace(0, w.L - .06, max(2, int(w.L / 2.2)))]
def ribbon(w, y, h=1.95, bay=1.75, tex='pwin', but=(), s0=.4, s1=None):      # 촘촘한 띠창(사이 흰 살)
    s1 = w.L - .4 if s1 is None else s1; n = max(1, round((s1 - s0) / bay)); st = (s1 - s0) / n
    for i in range(n):
        a = s0 + i * st
        if not any(p < a + st * .5 < q for p, q in but): w.pic(tex, a + .1, a + st - .1, .05, y, y + h)
def shedbox(e, y, h, col, roof=None):                     # 옥상 가건물 (E 네모)
    x0, y0, x1, y1 = e; c = D((x0 + x1) / 2, (y0 + y1) / 2); f = Fr(c[0], c[1], -.012); a, b = (x1 - x0) * .6867 / S / 2, (y1 - y0) * .6766 / S / 2; box3('paint', f, -a, a, -b, b, y, y + h, col, 'nsew'); r = .7
    p = lambda i, j, z: f(i * (a + .2), j * (b + .2), z); rc = '#5b94c0' if roof == 'blue' else roof or col
    quad('paint', p(-1, 1, y + h), p(1, 1, y + h), p(1, 0, y + h + r), p(-1, 0, y + h + r), None, rc); quad('paint', p(1, -1, y + h), p(-1, -1, y + h), p(-1, 0, y + h + r), p(1, 0, y + h + r), None, rc)
    [tri('paint', *(q if s > 0 else q[::-1]), ((0, 0),) * 3, col) for s in (1, -1) for q in [[f(s * a, b, y + h), f(s * a, -b, y + h), f(s * a, 0, y + h + r)]]]
def roofboard(p, q, y, k, h, both=False, back='#3f454b'):  # 옥상 입간판: p→q 바깥에서 보아 왼→오른(E)
    a, b = D(*p), D(*q); w = Wall(a, b); w.box('paint', 0, w.L, -.35, 0, y, y + h, back, 'frltbk'); w.sg(k, 0, w.L, .05, y, y + h); [bar('paint', w.P(s, -.3, y), w.P(s, -2, y - .2), .1, '#6a6f73') for s in (1, w.L / 2, w.L - 1)]
def bridge(p, q, wd, y0, y1, mat, belt=None, roof='#cfc8b4', arch=0, col=None):      # 길 위 연결통로: p→q(E) 가운데 선
    a, b = np.array(D(*p)), np.array(D(*q)); u = (b - a) / dist(a, b); n = np.array((-u[1], u[0])) * wd / 2 * S
    for s in (1, -1):
        c, d = (a + n * s, b + n * s) if s > 0 else (b + n * s, a + n * s); w = Wall(c, d); m = c + (d - c) / 2 + np.array((-(d - c)[1], (d - c)[0])) * .001
        if (np.array((w.n[0], w.n[1])) @ (n * s)) < 0: w = Wall(d, c)
        w.face(mat, 0, w.L, 0, y0, y1, ((0, 1), (1, 1), (1, 0), (0, 0)) if mat in ('stgl', 'ggl') else None, col); belt and w.box('paint', 0, w.L, 0, .12, y0 - .9, y0, belt, 'ftb')
    P = Polygon([a + n, b + n, b - n, a - n]); poly('paint', P, y0 - (.9 if belt else 0), False, '#4c4f53')
    if arch:
        K = [(cos(t), sin(t)) for t in np.linspace(0, pi, 7)]
        for (c0, s0), (c1, s1) in zip(K, K[1:]): quad('paint', V3(a + n * c0 * 1.04, y1 + s0 * arch), V3(b + n * c0 * 1.04, y1 + s0 * arch), V3(b + n * c1 * 1.04, y1 + s1 * arch), V3(a + n * c1 * 1.04, y1 + s1 * arch), None, roof); quad('paint', V3(a + n * c1 * 1.04, y1 + s1 * arch), V3(b + n * c1 * 1.04, y1 + s1 * arch), V3(b + n * c0 * 1.04, y1 + s0 * arch), V3(a + n * c0 * 1.04, y1 + s0 * arch), None, roof)
    else: poly('paint', P, y1, True, roof)
    return a, b, n
NKEYS = ['h1', 'c8', 'h2', 'c10', 'h7', 'h6', 'c1', 'c2', 'h9', 'c3', 'c12', 'h11', 'h3', 'c4', 'h4', 'h10', 'c13', 'c5', 'h8', 'c9', 'h12', 'c6', 'c14', 'c15', 'c11', 'h5', 'c16', 'c7']
PH = 13.8
def pyh(k, off):                                          # 평화시장 한 동
    y = Y(BY[k]); shell(B[k], y, PH, 'alu', roof=None, roofm='roofg', par=.75, cap='#e6e9ec', skirt=3.4); i = off; bays = [D(480, 268)] if k == 'pw' else [D(1303, 252)]
    for w in facing(k, 0, -1, 4):                         # 청계천로 쪽
        if PXY(((w.a + w.u * w.L / 2)[0] * S + OX, (w.a + w.u * w.L / 2)[1] * S + OZ))[0] > 1546 or (abs(w.n[0]) > .25 and w.L < 20): continue
        but = [(s - 2.6, s + 2.6) for b in bays for s in [float((np.array((X(b[0]), Z(b[1]))) - w.a) @ w.u)] if 3 < s < w.L - 3]
        for r in (5.9, 9.9): ribbon(w, y + r, 1.95, but=but)
        [w.box('paint', 0, w.L, 0, .06, y + r, y + r + .07, '#b9c0c7', 'ft') for r in (5.6, 8.9, 12.6)]
        n = max(1, round(w.L / 5.2)); st = w.L / n
        for j in range(n):
            c = (j + .5) * st
            if any(p < c < q for p, q in but): continue
            fronts(w, y, [NKEYS[i % len(NKEYS)]], h=2.6, sh=.95, awn=[['#24443c', 'S', '#24443c', '#2c4a40'][i % 4]], s0=j * st, s1=(j + 1) * st, bay=9, tex=['stall', 'shop1', 'stall', 'shop3'][i % 4], col=['#26282b', '#d9dbdc', '#3a3c40'][i % 3]); i += 1
            if j % 3 == 1: w.box('paint', c - .85, c + .85, 0, .5, y + 4.15, y + 5.25, '#e8b02c' if j % 12 != 7 else '#232323', 'frltb'); w.sg('plan' if j % 12 != 7 else 'parr', c - .8, c + .8, .54, y + 4.2, y + 5.2)
        for p, q in but:                                  # 베이지 큰 그림판 기둥과 11 GATE
            w.box('beige', p, q, 0, 1.0, y + 3.9, y + PH + .4, None, 'frltb'); w.sg('pban', p + .9, q - .9, 1.05, y + 5.2, y + PH); w.box('paint', p, q, 0, 1.2, y + 2.8, y + 3.9, '#2f241d', 'frltb'); w.sg('pg11' if k == 'pe' else 'pg2', p + .2, q - .2, 1.25, y + 2.85, y + 3.85); w.pic('shop4', p + .2, q - .2, .08, y + .05, y + 2.8)
    for w in facing(k, 0, 1, 4):                          # 뒷길(동관) / 공사터(서관)
        for r in (5.9, 9.9): ribbon(w, y + r, 1.9, 3.3 if k == 'pe' else 4.2)
        if k == 'pw': continue
        n = max(1, round(w.L / 6)); st = w.L / n; keys = ['b1', 'b2', 'b3', 'b4', 'b9', 'b10', 'b7', 'b6', 'b5', 'b8']
        for j in range(n): fronts(w, y, [keys[(i + j) % 10] if (i + j) % 3 else None], h=2.6, awn=[['#7c8f88', '#2f7a68', 'S', '#9a4a4a'][j % 4]], s0=j * st, s1=(j + 1) * st, bay=9, tex=['drape', 'stall', 'drape'][j % 3], col='#4a4c50')
        i += n
def gatefront(k, y):                                      # 두 관 사이 문 옆: 빗면과 길 쪽 벽의 가게와 GATE
    for w in walls(B[k]):
        m = PXY(((w.a + w.u * w.L / 2)[0] * S + OX, (w.a + w.u * w.L / 2)[1] * S + OZ))
        if not (995 < m[0] < 1050) or w.L < 3 or abs(w.n[0]) < .25 or abs(w.n[1]) > .8: continue
        ks = (['h14', 'pg5'] if k == 'pw' else ['pg10', 'h13']) if w.n[1] < -.2 else ['h14', 'h13', 'c11', 't11']; fronts(w, y, ks, h=2.7, awn=['#2f7a68', '#3a62a0', '#a8323a'], bay=max(3.2, w.L / 4) if w.n[1] > -.2 else w.L / 2, tex='stall', col='#1f1f21'); [ribbon(w, y + r, 1.95) for r in ((9.9,) if w.n[1] < -.2 else (5.9, 9.9))]
_aw = awning
def awning(w, s0, s1, y, col, d=1.5):                     # 'S' = 초록·흰 줄무늬 천
    if col != 'S': return _aw(w, s0, s1, y, col, d)
    a, b_, c, e = w.P(s0, .06, y), w.P(s1, .06, y), w.P(s1, d, y - .5), w.P(s0, d, y - .5); u = (s1 - s0) / 4; uv = ((0, 1), (u, 1), (u, 0), (0, 0)); quad('awns', e, c, b_, a, uv); quad('awns', a, b_, c, e, uv); w.face('awns', s0, s1, d, y - .8, y - .5, ((0, 1), (u, 1), (u, .5), (0, .5)))
def lane(w, y, keys, lamps=True, h=2.7, up=2.1):          # 통일상가길: 간판띠 + 파란 둥근 차양 + 세로살 담 + 공 모양 등
    fronts(w, y, keys, h=h, sh=1.0, bay=5.2, tex='stall', col='#1f3f5c'); yy = y + h + 1.0
    K = [(1.5 * sin(t), .75 * (cos(t) - 1) + .75) for t in np.linspace(0, pi / 2, 5)]
    for (o0, z0), (o1, z1) in zip(K, K[1:]): q = (w.P(0, .3 + o1, yy + z1), w.P(w.L, .3 + o1, yy + z1), w.P(w.L, .3 + o0, yy + z0), w.P(0, .3 + o0, yy + z0)); uv = ((0, .8), (w.L / 6, .8), (w.L / 6, .1), (0, .1)); quad('bcan', *q, uv); quad('bcan', *q[::-1], uv[::-1])
    w.box('paint', 0, w.L, 1.72, 1.84, yy - .12, yy + .06, '#c9ced3', 'ftbk'); w.box('galv', 0, w.L, 0, .55, yy + .55, yy + .55 + up, None, 'frltb')
    for s in np.arange(4.5, w.L - 2, 9.5) if lamps else (): bar('paint', w.P(s, .5, yy + 2), w.P(s, 1.9, yy + 2.1), .06, '#8d9499'); p = w.P(s, 1.9, yy + 1.65); ball(p, .36)
def oldb(k, H, mat, col=None, roofm='roofg', ln=None, ww=1.9, keys=None, fl=(6.6, 10.0, 13.2), tex='cgl', belt=None):      # 통일상가의 낡은 5층짜리들
    y = Y(BY[k]); shell(B[k], y, H, mat, col, .7, None, '#d3d6d2', 3, roofm); yt = y + H
    for w in walls(B[k]):
        if w.L < 3.5: continue
        [wins(w, y + r, tex, ww, 1.45, 1.3, .2, .8, w.L - .8) for r in fl if r + 2 < H]; belt and [w.box('paint', 0, w.L, 0, .08, y + r - .7, y + r - .35, belt, 'ftb') for r in fl]
        if ln and w.n @ np.array(ln) > .8 and w.L > 4: lane(w, y, keys)
    return y, yt
def draw_tong():
    pyh('pw', 0); pyh('pe', 9); yw, ye = Y(BY['pw']), Y(BY['pe']); tw, te = yw + PH + .1, ye + PH + .1
    for e, c in (((432, 277, 457, 293), 'blue'), ((643, 283, 668, 299), 'blue'), ((730, 275, 745, 294), 'blue'), ((793, 277, 817, 294), 'blue'), ((976, 268, 990, 280), 'blue'), ((476, 275, 505, 289), '#d8dbdc'), ((222, 274, 232, 287), '#d8dbdc'), ((689, 282, 713, 298), '#2c2e31')): shedbox(e, tw, 2.6, '#cfd6da', c)
    for e, c in (((1187, 265, 1225, 280), 'blue'), ((1274, 266, 1299, 286), 'blue'), ((1300, 256, 1314, 275), 'blue'), ((1412, 253, 1436, 268), 'blue'), ((1545, 242, 1563, 257), '#e2e4e4'), ((1354, 263, 1376, 270), '#e2ddd0'), ((1380, 266, 1396, 272), '#e2ddd0'), ((1046, 268, 1122, 284), '#c9cccd')): shedbox(e, te, 2.6, '#cfd6da', c)
    [ctower(D(*q), t, 2) for q, t in (((419, 285), tw), ((428, 285), tw), ((620, 291), tw), ((834, 289), tw), ((842, 289), tw), ((1165, 273), te), ((1451, 259), te))]
    gatefront('pw', yw); gatefront('pe', ye)
    # 옥상 간판과 세로 간판
    roofboard((262, 271.5), (230, 271.8), tw - 2.2, 'pblue', 4.6); roofboard((612, 270), (572, 270), tw + .5, 'pmk', 3.9); roofboard((1098, 264.3), (1052, 266.8), tw + .6, 'pred', 5.2); roofboard((1492, 241.5), (1452, 243.8), te + .6, 'pmk', 3.9); roofboard((1130, 295.5), (1212, 291.6), te + .7, 'pwh', 3.6)
    for k, x, y in (('pw', 300, yw), ('pe', 1500, ye)):
        w = max(facing(k, 0, -1), key=lambda w: w.L) if k == 'pe' else next(w for w in facing(k, 0, -1) if abs((np.array((X(D(x, 270)[0]), Z(D(x, 270)[1]))) - w.a) @ w.u - w.L / 2) < w.L / 2); s = float((np.array((X(D(x, 260)[0]), Z(D(x, 260)[1]))) - w.a) @ w.u); w.box('paint', s - .8, s + .8, 0, .7, y + 4.3, y + 13.2, '#1c1c1e', 'frltb'); w.sg('pv', s - .75, s + .75, .75, y + 4.4, y + 13.1)
    # 동쪽 끝: 베이지 유리판, 큰 그림판 둘, 13·12·14 GATE
    for w in walls(B['pe']):
        mx = PXY(((w.a + w.u * w.L / 2)[0] * S + OX, (w.a + w.u * w.L / 2)[1] * S + OZ))
        if mx[0] < 1546: continue
        w.box('beige', 0, w.L, 0, .25, ye + 4.1, ye + PH + .8, None, 'frlt')
        if w.L > 8: w.sg('pban', w.L * .52, w.L * .95, .32, ye + 4.6, ye + 9.4) if w.n[0] > .3 and w.n[1] < -.2 else w.sg('peast', w.L * .1, w.L * .9, .32, ye + 8, ye + 13)
        fronts(w, ye, ['h15', 'pg12'] if w.n[1] < -.2 else ['pg14', 'pgate', 'pg13'], h=2.8, awn=['#2f9fc8', None] if w.n[1] < -.2 else None, bay=w.L / (2 if w.n[1] < -.2 else 3), tex='stall' if w.L > 10 else 'shop4', col='#1f1f21')
    # 두 관 사이 문: 콘크리트 기둥문, 색색 그림판, 양옆 빗면의 큰 그림판
    p, q = D(1006.5, 273), D(1027.5, 272); w = Wall(q, p); y0 = min(yw, ye); L = w.L; op = 4.9
    for s0, s1 in ((0, 2.3), (L - 2.3, L)): w.box('conc', s0, s1, -3.4, 0, y0 + op, y0 + PH - .2, None, 'frltbk')
    w.box('conc', 0, L, -3.4, 0, y0 + PH - 1.6, y0 + PH, None, 'frltbk'); w.box('conc', 2.3, L - 2.3, -3.4, -.5, y0 + op, y0 + PH - 1.6, None, 'fbk'); w.pic('mosaic', 2.6, L - 2.6, -.42, y0 + op + 1.4, y0 + PH - 2.0); w.sg('dew2', .6, L - .6, .06, y0 + PH - 1.1, y0 + PH - .3); w.sg('dew', L * .24, L * .76, -.6, y0 + PH + .1, y0 + PH + 2.0); w.box('paint', 0, L, -.05, .3, y0 + op, y0 + op + 1.1, '#26282a', 'frltb'); w.sg('pbig', L * .3, L * .7, .34, y0 + op + .05, y0 + op + 1.05)
    for s in (1.15, L - 1.15):                            # 둥근 벽감 넷
        for yy in (y0 + 6.3, y0 + 9.3): w.pic('paint', s - .7, s + .7, .03, yy, yy + 1.7); w.face('paint', s - .7, s + .7, .04, yy, yy + 1.7, None, '#5cc0c4'); [tri('paint', w.P(s, .04, yy + 1.7), w.P(s + .7 * cos(a), .04, yy + 1.7 + .7 * sin(a)), w.P(s + .7 * cos(b), .04, yy + 1.7 + .7 * sin(b)), ((0, 0),) * 3, '#5cc0c4') for a, b in zip(np.linspace(0, pi, 7), np.linspace(0, pi, 7)[1:])]; w.box('paint', s - .22, s + .22, .04, .4, yy, yy + 1.0, '#d8743c' if s < 2 else '#2f5a9c', 'frlt'); ball(w.P(s, .24, yy + 1.25), .23, '#e8c2a0')
    for k, c in (('pw', (1003, 270)), ('pe', (1036, 269))):
        w = min((w for w in walls(B[k]) if w.L > 3 and w.n[1] < -.2 and abs(w.n[0]) > .2), key=lambda w: dist(w.a + w.u * w.L / 2, (X(D(*c)[0]), Z(D(*c)[1]))), default=None)
        if w: w.sg('pban', .2, w.L - .2, .3, yw + 5, yw + 9.6)
    # 다리 셋: 까만 유리(새마을금고·평화시장), 초록 유리, 색유리(통일상가)
    a, b, n = bridge((1005, 289), (1029, 288), 3.4, y0 + 6.2, y0 + 8.6, 'jglass' if 'jglass' in TX else 'paint', '#8d9296', '#2c2f34', 1.5, '#23262b')
    w = Wall(a + n, b + n); w = w if w.n[1] > 0 else Wall(b + n, a + n); w.box('paint', .4, w.L - .4, .02, .14, y0 + 5.3, y0 + 6.4, '#3c5570', 'frltb'); w.sg('pcl', .6, w.L - .6, .18, y0 + 5.35, y0 + 6.35); w.box('paint', .2, w.L - .2, .02, .14, y0 + 6.5, y0 + 7.6, '#2f5fb0', 'frltb'); w.sg('mgb', .3, w.L - .3, .18, y0 + 6.55, y0 + 7.55)
    bridge((1006, 304), (1028, 303.5), 3, y0 + 9.6, y0 + 12.2, 'ggl', '#c3c8ca', '#7fb8a0', .8)
    a, b, n = bridge((1006, 402), (1031, 401), 3.4, y0 + 6.3, y0 + 9.4, 'stgl', '#e8ecf0', '#cfc8b4', .8)
    for s in (1, -1): w = Wall(a + n * s, b + n * s); w = w if w.n[1] * s > 0 else Wall(b + n * s, a + n * s); w.sg('ton', .3, w.L - .3, .16, y0 + 5.42, y0 + 6.28)
    # 통일상가 (길 서쪽 A·B동)
    oldb('t4', 16, 'dbrick', ln=(1, 0), keys=['t2', 't7', 't5', 't13', 't12', 't3'], belt='#8a8f4a'); oldb('t5', 15.5, 'mint', ln=(1, 0), keys=['t10', 't1', 't7', 't12', 't4', 't8']); oldb('t1', 12, 'mint', '#fff'); oldb('t0', 12.5, 'dbrick', roofm='redw'); oldb('t3', 15.5, 'mint'); y, yt = oldb('t2', 16.5, 'skyb', roofm='roofw')
    w = facing('t5', 1, 0)[0]; blade(w, w.L * .35, Y(BY['t5']) + 8.5, 'mgv', 4.2, 1.1)
    for e, h, c in (((880, 336, 893, 345), 2.4, 'blue'), ((919, 340, 926, 350), 2.2, 'blue'), ((953, 325, 966, 341), 2.4, 'blue'), ((971, 304, 985, 330), 2.6, '#8d7d78'), ((987, 316, 1005, 331), 2.4, 'blue'), ((986, 334, 1004, 347), 2.4, '#e0d9c4'), ((992, 350, 1005, 368), 2.5, 'blue'), ((900, 369, 1003, 376), 2.4, 'blue'), ((925, 384, 940, 407), 2.4, 'blue'), ((950, 410, 972, 424), 2.4, 'blue'), ((957, 396, 972, 407), 2.3, 'blue'), ((982, 424, 1005, 436), 2.3, 'blue')): shedbox(e, Y(BY['t4']) + 15.8, h, '#b9c8ce', c)
    # 통일연쇄·을지상가: 낡은 흰 5층, 1층 청록 차양 + 노란 받침
    for k, h, ks in (('tn', 17, ['e1', 'e4', 'e5', 'e2']), ('ej', 17.5, ['e3', 'ejr', 'e1', 'e2', 'e5'])):
        y = Y(BY[k]); shell(B[k], y, h, 'oldw', roofm='roofw', roof=None, par=.8, skirt=3.2, cap='#cfcfca')
        for w in walls(B[k]):
            if w.L < 5: continue
            [wins(w, y + r, 'dwin', 2.1, 1.7, 1.5, .1) for r in (4.9, 8.1, 11.3, 14.4)]
            if w.n[0] > .7: fronts(w, y, ks, h=2.7, sh=.9, bay=6, col='#7a8c88'); [w.box('paint', s, s + .14, 0, 1.5, y + 3.7, y + 4.0, '#c8c02a', 'frltb') for s in np.arange(1, w.L, 2.6)]; q = (w.P(0, 1.7, y + 3.75), w.P(w.L, 1.7, y + 3.75), w.P(w.L, 0, y + 4.35), w.P(0, 0, y + 4.35)); quad('paint', *q, None, '#3fbfa8'); quad('paint', *q[::-1], None, '#3fbfa8'); k == 'ej' and w.sg('ejb', w.L * .35, w.L * .35 + 4.6, .14, y + 4.6, y + 6.7)
        roofstuff(k, y + h, 7)
    w = max(facing('ej', 1, 0), key=lambda w: w.L); y = Y(BY['shd']); shell(B['shd'], y, 2.9, 'paint', '#7d8a80', .1, '#39424a', skirt=1.5)
    for w in facing('shd', 1, 0, 4): fronts(w, y, ['gsd', None, 'q2', None], h=2.1, sh=.7, awn=['#2f7a5a', '#2f6fc0'], bay=5, tex='stall')
    # 구민회관: 분홍 타일, 남쪽 박공 현관과 높은 기둥
    y = Y(BY['gm']); shell(B['gm'], y, 17, 'pinkt', roofm='roofw', roof=None, par=.8, skirt=3)
    for w in walls(B['gm']):
        if w.n[1] < .8 and w.L > 8: [wins(w, y + r, 'gwinb', 1.0, 2.0, 5.5, .4) for r in (4, 10)]
    w = max(facing('gm', 0, 1), key=lambda w: w.L); L = w.L; m = L / 2; tri('pinkt', w.P(0, .06, y + 17.4), w.P(L, .06, y + 17.4), w.P(m, .06, y + 21), ((0, 1), (L / 2.6, 1), (L / 5.2, 0))); tri('pinkt', w.P(L, -.6, y + 17.4), w.P(0, -.6, y + 17.4), w.P(m, -.6, y + 21), ((0, 1), (L / 2.6, 1), (L / 5.2, 0))); [quad('paint', *q, None, '#cbb4a2') for q in ((w.P(0, .06, y + 17.4), w.P(m, .06, y + 21), w.P(m, -.6, y + 21), w.P(0, -.6, y + 17.4)), (w.P(m, .06, y + 21), w.P(L, .06, y + 17.4), w.P(L, -.6, y + 17.4), w.P(m, -.6, y + 21)))]
    cc = w.P(m, .1, y + 18.6); T0 = [tuple(np.array(cc) + np.array((w.u[0] * cos(t), sin(t), w.u[1] * cos(t))) * .95) for t in np.linspace(0, 2 * pi, 17)]; [tri('paint', T0[i], T0[i + 1], cc, ((0, 0),) * 3, '#8fb3cc') for i in range(16)]
    w.face('jglass' if 'jglass' in TX else 'paint', 3.2, L - 3.2, .08, y + .1, y + 13.6, None, '#2e3236'); [w.box('pinkt', s - .55, s + .55, .05, 1.3, y, y + 13.8, None, 'frl') for s in np.linspace(4.2, L - 4.2, 5)]; w.box('pinkt', 2.6, L - 2.6, .05, 1.5, y + 13.6, y + 14.8, None, 'frltb'); w.sg('gmn', m - 8, m + 8, .12, y + 15.1, y + 16.5)
    zz = [3.4 + (L - 6.8) * i / 6 for i in range(7)]; [(quad('paint', *Q, None, '#5a5652'), quad('paint', *Q[::-1], None, '#6d6862')) for i in range(6) for ya, yb in [((4.4, 5.8) if i % 2 == 0 else (5.8, 4.4))] for Q in [[w.P(zz[i], 4.2, y + ya), w.P(zz[i + 1], 4.2, y + yb), w.P(zz[i + 1], .2, y + yb), w.P(zz[i], .2, y + ya)]]]; [w.box('paint', s - .15, s + .15, 3.7, 4, y - .4, y + 4.5, '#b9a797', 'frlk') for s in zz[::2]]
    for k, h in (('ga', 9), ('gh_', 12)):
        y = Y(BY[k]); shell(B[k], y, h, 'pinkt', roofm='roofg', roof=None, skirt=3)
        for w in walls(B[k]): w.L > 5 and [wins(w, y + r, 'gwinb', 2.2, 1.7, .5, .6) for r in np.arange(.6, h - 2.5, 3.8)]
    y = Y(BY['nh']); shell(B['nh'], y, 17.5, 'limes', roofm='roofg', roof=None, skirt=3)
    for w in walls(B['nh']):
        if w.n[0] > .7: w.pic('bbld', .3, w.L - .3, .08, y + 4, y + 17.6, 2); fronts(w, y, ['d9', 'x3'], h=2.6, col='#2f9a6a')
        elif w.L > 5: [wins(w, y + r, 'gwinb', 2.3, 1.9, 1.3, .4) for r in (4.4, 7.7, 11, 14.2)]
    # 동화상가: 북쪽 절반(통일 C동)은 서쪽이 흰 벽·벽돌, 동쪽과 남쪽은 파란 판 + 노란 띠
    dh = {k: Y(BY[k]) for k in ('dh1', 'dh2')}; H = 18.6
    for k in dh:
        y = dh[k]; shell(B[k], y, H if k == 'dh2' else H - .3, 'bluep', roofm='roofg', roof=None, par=.7, cap='#d9b45a', skirt=3.2)
        for w in walls(B[k]):
            m = PXY(((w.a + w.u * w.L / 2)[0] * S + OX, (w.a + w.u * w.L / 2)[1] * S + OZ))
            if w.L < 3 or (abs(m[1] - 440) < 4 and abs(w.n[1]) > .8): continue
            if k == 'dh1' and w.n[0] < -.7:
                w.box('oldw' if m[1] < 370 else 'dbrick', 0, w.L, 0, .12, y + 3, y + H, None, 'frl'); [w.box('paint', 0, w.L, .1, .2, y + r, y + r + .5, '#c9b43a', 'ftb') for r in ((5.6, 9, 12.4, 15.8) if m[1] >= 370 else ())]; [ribbon(w, y + r, 1.5, 2.2, 'cgl') for r in (7, 10.4, 13.8)]; lane(w, y, ['t3', 't9', 't8', 't7', 't6', 't11']); blade(w, w.L * .5, y + 8.5, 't14', 3.6, 1); continue
            for r in (4.6, 8.1, 11.6, 15.1): ribbon(w, y + r, 1.85, 1.7, 'gwinb'); [w.box('paint', 0, w.L, 0, .1, y + r + d, y + r + d + .32, '#e0b24e', 'ftb') for d in (-.5, 1.95)]
            west = w.n[0] < -.7; ks = ['d3', 'd4', 'd8', 'd1'] if west else ['d10', 'd6', 't9', 'd9'] if w.n[1] > .7 else ['d5', 'd6', 'd7', 'd2', 'd9', 'd8', 'd4', 'd11'] if w.n[0] > .7 else ['d6', 'd5']
            w.box('paint', 0, w.L, 0, .16, y + 3.6, y + 4.4, '#e0b24e' if west else '#d5d8da', 'frltb'); fronts(w, y, ks, h=2.6, sh=.9, awn=['#3f9f86', '#6fa8d8'] if west else None, bay=5.4, tex=None if w.n[1] > .7 else 'stall' if west else 'shutter', col='#dfe2e4')
            if w.L > 20 and w.n[0] > .7: w.sg('dfind', w.L * .12, w.L * .12 + 9, .14, y + 10.2, y + 11.5)
            if w.n[1] > .7: w.sg('dfind', 1, 8, .14, y + 10.2, y + 11.5); w.box('paint', w.L - 1.6, w.L - .4, 0, .5, y + 5, y + 17, '#2c3a7a', 'frltb'); w.sg('dv', w.L - 1.55, w.L - .45, .54, y + 5.2, y + 16.8)
    t1, t2 = dh['dh1'] + H, dh['dh2'] + H; w = Wall(D(1114.5, 420), D(1109, 330)); w.sg('dtop', w.L * .1, w.L * .7, -1, t1 + .8, t1 + 4); [bar('paint', w.P(s, -1.1, t1), w.P(s, -1.1, t1 + 4), .1, '#6a6f73') for s in np.linspace(w.L * .1, w.L * .7, 6)]
    [cyl('paint', X(D(*q)[0]), Z(D(*q)[1]), t2, t2 + 2.4, 2.6, 2.4, 16, '#e6e8e8') for q in ((1058, 520), (1058, 546), (1060, 566))]
    for e, c, t in (((1042, 339, 1066, 352), 'blue', t1), ((1033, 338, 1052, 370), '#8f9a9c', t1), ((1088, 377, 1101, 397), 'blue', t1), ((1043, 422, 1074, 438), 'blue', t1), ((1074, 514, 1107, 545), 'blue', t2), ((1098, 560, 1119, 592), 'blue', t2), ((1066, 570, 1074, 586), 'blue', t2)): shedbox(e, t, 2.7, '#c3cfd4', c)
    # 구민회관 마당: 나무, 세운 차, 간판 기둥, 초록 공 울타리
    for q in ((822, 470), (830, 455), (840, 440), (805, 495), (800, 515), (852, 470), (850, 500), (866, 535), (985, 508), (997, 508), (872, 556), (890, 560), (915, 556), (935, 560), (955, 566), (975, 566), (992, 568), (835, 385), (845, 372), (855, 390), (960, 560)): tree(*D(*q), R0.choice(['round', 'pine', 'round', 'ginkgo']), .85)
    [bush(*D(*q), 1.0) for q in ((880, 562), (900, 566), (925, 570), (945, 572), (965, 576), (985, 578), (842, 400), (838, 415), (832, 428), (826, 440), (818, 455))]; [car(*D(*q), a) for q, a in (((856, 452), 1.7), ((858, 470), 1.7), ((848, 430), 1.9), ((842, 505), .2))]
    fence([D(*q) for q in ((987, 517), (1011, 519), (1006, 558), (988, 554), (987, 517))], 'gfen', 4, '#3f9a5a')
    p = D(806, 543); f = Fr(p[0], p[1], .2); y = YG(*p); [box3('paint', f, a, a + .8, -.12, .12, y, y + 3.4, '#dfe3e6') for a in (-1.6, -.4, .8)]; [sign(k, tuple(np.array(f(a + .03, .14, 0))[[0, 2]]), tuple(np.array(f(a + .77, .14, 0))[[0, 2]]), y + .3, y + 3.3, 0) for a, k in ((-1.6, 'gcv'), (-.4, 'gpv'))]

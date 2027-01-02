# 광희중학교(주황 벽돌·회색 금속 지붕·둥근 지붕 체육관)와 서울응봉초등학교(짙은 붉은 벽돌) — build.py가 이어서 돌린다
def sch(k, m, nf, fh, win, roof='groof', par=.8, cap='#cfcac0', ex=(), skirt=None, ww=5.4):      # 학교 건물 한 채: 벽기둥 사이 층마다 넓은 창
    g = BLD[k]; y = Y(BH[k]) + .15; H = nf * fh; yb = Y(min(float(v) for v in gha(*np.array(g.exterior.coords).T))) - 1.5; W_ = mass(g, m, yb, y + H, roof, par, cap)
    for w in W_:
        if w.L < 3.4 or any(w.n @ (np.array(e, float) / np.hypot(*e)) > .9 for e in ex): continue
        q = Point(w.P(w.L / 2, 1.2, 0)[0] * S + OX, w.P(w.L / 2, 1.2, 0)[2] * S + OZ)
        if any(BLD[j].contains(q) for j in BLD if j != k): continue
        n = max(1, int((w.L - .8) // (ww + 1))); u = (w.L - .8) / n
        for f in range(nf):
            for i in range(n): a = .4 + i * u + .5; b_ = .4 + (i + 1) * u - .5; band(w, win, a, b_, y + f * fh + .95, y + f * fh + fh - .55, .06, max(1, round((b_ - a) / 6.4)))
            w.box('paint', 0, w.L, 0, .1, y + f * fh - .12, y + f * fh + .1, cap, 'ftb')
        for i in range(n + 1): s_ = .4 + i * u; w.box(m, max(0, s_ - .4), min(w.L, s_ + .4), 0, .22, yb, y + H, None, 'frl')
    return W_, y, H
# ── 광희중 ──
PART[0] = '광희중학교'
for k, nf in (('gwest', 4), ('geast', 4)): W_, y, H = sch(k, 'ghb', nf, 3.5, 'ws_b', 'groofc', .1, '#d9cdb8'); hipr('mroof', BLD[k], y + H + .1, 2.8, .9); k == 'gwest' and (tx_(fcl(W_, 1, 0), 'ghms', fcl(W_, 1, 0).L * .5, y + 10.7, .85, .3), tx_(fcl(W_, -1, 0), 'ghms', fcl(W_, -1, 0).L * .6, y + 10.7, .85, .3))
W_, y, H = sch('glink', 'ghb', 4, 3.5, 'ws_b', 'groof', .9, '#d9cdb8'); c = BLD['glink'].centroid; f = Fr(c.x, c.y, .5); box_(f, -2.6, 2.6, -2.4, 2.4, y + H, y + H + 3.4, 'ghb'); q = f(6.2, 4.6, 0); cyl('gtow', q[0], q[2], y - .5, y + H + 2, 2.1, n=14); e = fcl(W_, 1, .2); e.box('paint', e.L * .2, e.L * .8, 0, 3.0, y + 3.1, y + 3.4, '#b9bcbe', 'frltb'); e.pic('sf_grey', e.L * .25, e.L * .75, .3, y, y + 2.9, 2); [e.box('paint', e.L * t - .16, e.L * t + .16, 2.5, 2.8, y - .5, y + 3.1, '#c9cccd', 'frlk') for t in (.24, .76)]
g = BLD['ggym']; y = Y(BH['ggym']) + .1; yb = y - 3; H = 9.5; W_ = mass(g, 'ghb', yb, y + H, 'groofc', 0, '#d9cdb8'); R = list(g.minimum_rotated_rectangle.exterior.coords)[:4]; R = R if dist(R[0], R[1]) > dist(R[1], R[2]) else R[1:] + R[:1]; vault('oroof', R, y + H, 3.4, .5, 12, 'ghb')      # 체육관
for w in W_:
    if w.L < 5: continue
    n = max(2, int(w.L // 6)); u = w.L / n; [(band(w, 'ws_g', i * u + .7, (i + 1) * u - .7, y + 5.4, y + 8.2, .06, 1), band(w, 'ws_g', i * u + .9, (i + 1) * u - .9, y + .9, y + 2.9, .06, 1), w.box('ghb', i * u - .35 if i else 0, i * u + .35, 0, .35, yb, y + H, None, 'frlt')) for i in range(n)]; w.box('paint', 0, w.L, 0, .4, y + H - .2, y + H + .25, '#e2d6be', 'frltb'); w.box('paint', 0, w.L, 0, .2, y + 4.0, y + 4.25, '#e2d6be', 'ftb')
for p, q_, s in ((R[1], R[2], 1), (R[3], R[0], 1)):      # 둥근 박공 테두리와 세로 유리
    w = fw(p, q_, (2 * np.array(p) - np.array(R[0] if p is R[1] else R[2]))); L = w.L; A_ = [(L * t, y + H + 3.4 * (1 - (2 * t - 1) ** 2) ** .75) for t in np.linspace(0, 1, 13)]; [quad('paint', w.P(a, .3, h_ - .5), w.P(b_, .3, h2 - .5), w.P(b_, .3, h2 + .15), w.P(a, .3, h_ + .15), None, '#e2d6be') for (a, h_), (b_, h2) in zip(A_, A_[1:])]; w.box('gtow', L * .1, L * .3, 0, .3, y + .5, y + H + .8, None, 'frltb')
for k, nf, rf in (('gann', 3, 'whroof'), ('gan1', 3, 'groof'), ('gan2', 2, 'groof')): W_, y, H = sch(k, 'ghb', nf, 3.5, 'ws_w' if k == 'gann' else 'ws_b', rf, .9, '#d9cdb8'); c = BLD[k].centroid; f = Fr(c.x, c.y, .5); box_(f, -2, 2, -2, 2, y + H, y + H + 2.4, 'ghb'); [box_(f.sub(5 + i * 1.5, 2), -.5, .5, -.35, .35, y + H, y + H + 1.0, 'paint', '#dfe1e1') for i in range(3)]; k == 'gan1' and (lambda p: (cyl('gtow', p[0], p[2], y - .5, y + H + 1.4, 1.9, n=14), cyl('paint', p[0], p[2], y + H + 1.4, y + H + 1.6, 2.1, n=14, col='#8f9aa2')))(fcl(W_, 1, -.4).P(fcl(W_, 1, -.4).L * .2, .4, 0))
a, b_ = np.array(D(1451, 1180)), np.array(D(1472, 1212)); w = Wall(a, b_); f = Fr(*((a + b_) / 2), -atan2(b_[1] - a[1], b_[0] - a[0])); hl = dist(a, b_) / S / 2; yy = Y(-37) + 3.6; box_(f, -hl, hl, -1.3, 1.3, yy, yy + .3, 'paint', '#c9ccce', 'nsewtb'); box_(f, -hl, hl, -1.2, 1.2, yy + .3, yy + 2.7, 'gtow', None, 'nsewt')      # 별관 구름다리
def post(x, y_, h=2.6, s=.55, m='gran1'): c = D(x, y_); f = Fr(*c, .3); g = YG(*c); box_(f, -s, s, -s, s, g - .8, g + h, m); box_(f, -s - .12, s + .12, -s - .12, s + .12, g + h, g + h + .22, 'paint', '#8f8a82', 'nsewtb'); return f, g
def gate2(a, b_, k=None, h=1.5): P = [tuple(p) for p in np.linspace(D(*a), D(*b_), 5)]; two(P, 'accg', h, None, [float(gha(*p)[0]) for p in P])
# 광희중 정문(북쪽 62길)과 옆문
for c0, c1, k in (((1414, 808), (1441, 802), 'ghgate'), ((1204, 1196), (1201, 1221), None)):
    f, g = post(*c0); post(*c1)
    if k: w = fw(tuple(np.array(D(*c0)) + (-.55 * S, -.57 * S)), tuple(np.array(D(*c0)) + (.55 * S, -.57 * S)), D(c0[0], c0[1] - 60)); w.sg(k, .2, w.L - .2, .1, g + .5, g + 2.4)
    gate2(tuple(np.array(c0) + (np.array(c1) - c0) * .08), tuple(np.array(c0) + (np.array(c1) - c0) * .55))
booth(1428, 800, .1, '#5f6a70', 'ghb'); out('gwanghui', 'GwanghuiMiddle', (D(1420, 1080)))
# ── 응봉초 ──
PART[0] = '서울응봉초등학교'; M_ = {}
for k, nf, rf, fh in (('enb', 3, 'groof', 3.5), ('ene', 4, 'groof', 3.5), ('emid', 4, 'groof', 3.5), ('eso', 4, 'groof', 3.5)): M_[k] = sch(k, 'ebb', nf, fh, 'ws_w', rf, .9, '#b9a99a')
for k, q in (('enb', ((1318, 1322), (1330, 1308), (1374, 1332), (1364, 1354))), ('ene', ((1356, 1400), (1362, 1390), (1426, 1428), (1412, 1452))), ('eso', ((1300, 1512), (1306, 1499), (1376, 1524), (1362, 1548)))): _, y, H = M_[k]; g = G_(*q).intersection(BLD[k].buffer(-.5)); g = max(geoms(g), key=lambda v: v.area); hipr('gmroof', g.minimum_rotated_rectangle.intersection(BLD[k].buffer(-.3)), y + H + .9, 1.5, .1)
W_, y, H = M_['emid']; w = max((w for w in W_ if w.n[0] < -.5), key=lambda w: w.L); w.box('ebb', w.L * .3, w.L * .7, -.3, .25, y + H - .2, y + H + 2.0, None, 'frltk'); tx_(w, 'ebs', w.L * .5, y + H + .5, 1.15, .32); w.box('paint', w.L * .4, w.L * .6, 0, 3.2, y + 3.1, y + 3.4, '#b9bcbe', 'frltb'); w.pic('sf_grey', w.L * .42, w.L * .58, .3, y, y + 2.9); [w.box('paint', w.L * t - .15, w.L * t + .15, 2.7, 3.0, y - .5, y + 3.1, '#c9cccd', 'frlk') for t in (.41, .59)]
W_, y, H = M_['enb']; w = fcl(W_, -.3, 1); tx_(w, 'mark', w.L * .5, y + H - 2.0, 1.5, .3)
g = BLD['ehall']; y = Y(BH['ehall']) + .1; W_ = mass(g, 'ebb', y - 3, y + 6.8, 'groofc', 0, '#b9a99a'); R = list(g.minimum_rotated_rectangle.exterior.coords)[:4]; R = R if dist(R[0], R[1]) > dist(R[1], R[2]) else R[1:] + R[:1]; vault('whroof', R, y + 6.8, 1.7, .5, 10, 'white'); p = (np.array(R[0]) + R[3]) / 2 if min(R[0][0], R[3][0]) < min(R[1][0], R[2][0]) else (np.array(R[1]) + R[2]) / 2; cyl('ebb', X(p[0]), Z(p[1]), y - 3, y + 6.8, dist(R[1], R[2]) / S / 2 - .15, n=18); cyl('whroof', X(p[0]), Z(p[1]), y + 6.8, y + 8.3, dist(R[1], R[2]) / S / 2 + .3, 1.2, n=18)
for w in W_:
    if w.L > 6: n = max(1, int(w.L // 6.4)); u = w.L / n; [band(w, 'ws_w', i * u + .6, (i + 1) * u - .6, y + a, y + a + 1.9, .06, 1) for i in range(n) for a in (.9, 4.2)]
g = BLD['egym']; y = Y(BH['egym']) + .1; W_ = mass(g, 'ebb', y - 3, y + 7.6, 'groofc', 0, '#d8d0c0'); R = list(g.minimum_rotated_rectangle.exterior.coords)[:4]; R = R if dist(R[0], R[1]) > dist(R[1], R[2]) else R[1:] + R[:1]; vault('broof', R, y + 7.6, 2.0, .6, 10, 'white')
for w in W_:
    if w.L > 6: n = max(1, int(w.L // 6)); u = w.L / n; [band(w, 'ws_w', i * u + .7, (i + 1) * u - .7, y + 4.4, y + 6.7, .06, 1) for i in range(n)]; w.box('paint', 0, w.L, 0, .15, y + 3.4, y + 3.65, '#d8d0c0', 'ftb'); w.box('paint', 0, w.L, 0, .35, y + 7.4, y + 7.85, '#eef0f0', 'frltb')
# 정문: 살구빛 화강석 기둥과 아치 문, 접이식 교문, 현수막 틀
ga_, gb_ = D(1199, 1232), D(1184, 1276); u = np.array(gb_) - ga_; GL_ = np.hypot(*u); u = u / GL_; n_ = np.array((u[1], -u[0])); n_ = n_ if n_ @ (np.array(D(1300, 1300)) - ga_) > 0 else -n_; at3 = lambda s, d=0: tuple(np.array(ga_) + u * s * GL_ + n_ * d * S)
g0 = float(gha(*at3(.5, 1))[0]); gz = Y(g0); F3 = lambda s, d=0: Fr(*at3(s, d), -atan2(u[1], u[0]))
for s, h, k in ((.02, 2.3, .7), (.98, 2.3, .7)): f = F3(s, .6); box_(f, -k, k, -.5, .5, gz - 1, gz + h, 'pbrick'); box_(f, -k - .15, k + .15, -.65, .65, gz + h, gz + h + .25, 'paint', '#b9a08c', 'nsewtb')
f = F3(.52, .6); [box_(f, a, b_, -.9, .9, gz - 1, gz + 2.9, 'pbrick') for a, b_ in ((-2.0, -1.1), (1.1, 2.0))]; box_(f, -2.0, 2.0, -.9, .9, gz + 2.3, gz + 3.1, 'pbrick', None, 'nsewtb'); [(tri('pbrick', f(-2.1, b_, gz + 3.1), f(2.1, b_, gz + 3.1), f(0, b_, gz + 4.1), ((0, 0), (1.6, 0), (.8, .5))), tri('pbrick', f(2.1, b_, gz + 3.1), f(-2.1, b_, gz + 3.1), f(0, b_, gz + 4.1), ((0, 0), (1.6, 0), (.8, .5)))) for b_ in (-.9, .9)]; [_up('paint', [f(a, -1.0, gz + 3.1), f(a, 1.0, gz + 3.1), f(0, 1.0, gz + 4.15), f(0, -1.0, gz + 4.15)], None, '#a8907c') for a in (-2.2, 2.2)]
w = fw(at3(.49, .6 - .92), at3(.55, .6 - .92), at3(.5, -30)); tx_(w, 'mark', w.L / 2, gz + 3.05, .8, .02); w = fw(at3(.415, -.33), at3(.44, -.33), at3(.5, -30)); w.sg('ebgate', 0, w.L, .05, gz + .6, gz + 2.2)
for s0, s1 in ((.07, .40), (.64, .94)): P = [at3(s, .6) for s in np.linspace(s0, s1, 5)]; two(P, 'accg', 1.7, None, [g0] * 5)
wb = fw(at3(.6, 4), at3(1.0, 4), at3(.5, -30)); [wb.box('paint', s - .09, s + .09, -.09, .09, gz - .5, gz + 5.6, '#c9ced2', 'frlk') for s in (.1, wb.L - .1)]; bd(wb, 'ebban', .2, wb.L - .2, gz + 4.9, gz + 5.5, .1, True, '#dfe5ea'); bd(wb, 'ebban2', .2, wb.L - .2, gz + 3.9, gz + 4.75, .1, True, '#efe9d2')
c = D(1196, 1288); f = Fr(*c, .5); g9 = YG(*c); box_(f, -2.2, 2.2, -1.5, 1.5, g9 - .8, g9 + 2.9, 'pbrick'); box_(f, -2.6, 2.6, -1.9, 1.9, g9 + 2.9, g9 + 3.15, 'paint', '#8f8a82', 'nsewtb'); [box_(f, -1.6, 1.6, b_, b_ + .03, g9 + 1, g9 + 2.1, 'paint', '#3a4a50', 'ns') for b_ in (-1.53, 1.5)]
out('eungbong', 'EungbongElementary', (D(1320, 1420)))

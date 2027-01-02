# 난계로변(415번지) 집과 작은 건물. 자리는 지도 건물 윤곽, 겉모습은 로드뷰 2025.07, 뒷면·높이는 어림
PART[0] = '난계로변'
TO = (20, 470)                                          # 안길 쪽
def house(P, nf, m, roof='groof', fh=2.9, win='hwin', par=.7, hip=False, tank=True, base=None, door=True, skip=()):
    g = G_(*P).buffer(-.25, join_style=2).intersection(YD.buffer(3)); c = g.centroid; y = Y(h1(hL, (c.x, c.y)) + .05 if base is None else base); H = nf * fh
    if hip: W_, _ = ring(g); [w.face(m, 0, w.L, 0, y - .4, y + H) for w in W_]; hipr('htile', g, y + H, 1.5, .45)
    else: W_ = mass(g, m, y - .4, y + H, roof, par)
    if par and not hip:
        for w in W_: w.box('paint', -.03, w.L + .03, 0, .06, y + H + par - .16, y + H + par, '#d2cdc2', 'frltb')
    for i, w in enumerate(W_):
        if i in skip or w.L < 2.4: continue
        n = max(1, int(w.L // 3.3)); wd = min(1.75, w.L / n * .55); lane = w is facing(W_, TO)
        for f in range(nf):
            for j in range(n):
                s = (j + .5) * w.L / n
                if f == 0 and lane and door and j == n // 2: w.pic('hdoor', s - .5, s + .5, .05, y + .05, y + 2.1); w.box('paint', s - .8, s + .8, 0, .7, y + 2.25, y + 2.35, '#7d8285', 'frltb'); continue
                w.pic(win, s - wd / 2, s + wd / 2, .05, y + f * fh + .95, y + f * fh + 2.2); w.box('paint', s - wd / 2 - .08, s + wd / 2 + .08, 0, .12, y + f * fh + .85, y + f * fh + .95, '#d8d4ca', 'frltb')
            if _q.random() < .4: s = _q.uniform(.8, w.L - .8); w.box('paint', s - .4, s + .4, .05, .4, y + f * fh + .15, y + f * fh + .7, '#dfe1e0', 'frltb')
    if tank and not hip:
        f = Fr(c.x, c.y, _q.uniform(.3, .6)); box3(m, f, -1.5, .9, -1.2, 1.1, y + H, y + H + 2.2, None, 'nsew'); box3('paint', f, -1.6, 1.0, -1.3, 1.2, y + H + 2.2, y + H + 2.32, '#a9a69d'); p = f(2.0, .2, 0); g.buffer(-1.2).contains(Point(p[0] * S + OX, p[2] * S + OZ)) and cyl('paint', p[0], p[2], y + H, y + H + 1.3, .6, n=10, col=_q.choice(['#3f7fc4', '#d8c23a', '#2f62a0']))
    return W_, y, H, g
# ── 피부과 건물(베이지 타일 4층): 안길 쪽 1층 육개장집, 큰길 쪽 ──
W_, y, H, g = house(((-26, 297), (31, 300), (52, 361), (20, 378)), 4, 'btile', 'croof', 3.5, 'hwint', .9, door=False, skip=(0, 1, 2, 3))
for w in W_:
    if w.L < 2: continue
    for f in (1, 2, 3): band(w, 'pgl3', .6, w.L - .6, y + f * 3.5 + .9, y + f * 3.5 + 2.5, .05); w.box('paint', .5, w.L - .5, 0, .1, y + f * 3.5 + .78, y + f * 3.5 + .9, '#8f8677', 'frltb')
w = facing(W_, TO); band(w, 'pglass', .6, w.L - .6, y, y + 2.7, .05); w.box('paint', .3, w.L - .3, .05, 1.3, y + 2.65, y + 2.8, '#c0272d', 'frltb'); w.box('paint', .3, w.L - .3, 1.2, 1.3, y + 2.3, y + 2.8, '#c0272d', 'fk'); bdl(w, 'yuk', w.L * .5, y + 2.95, 1.0, .3); bdl(w, 'derm', w.L * .45, y + 9.3, 1.15, .2, '#26356e'); tx_(w, 'dermw', w.L * .5, y + 8.2, .55, .08)
p = w.P(w.L - .6, .35, 0); cyl('paint', p[0], p[2], y, y + H, .16, n=8, col='#b9bdbf')
w = facing(W_, (0, 200)); band(w, 'pglass', .5, w.L - .5, y, y + 2.7, .05); bdl(w, 'derm', w.L / 2, y + 9.3, .95, .2, '#26356e')
# ── 나로헤어·소곱창 건물(회색 4층) ──
W_, y, H, g = house(((40, 301), (121, 306), (116, 344), (62, 363), (45, 334)), 4, 'gtil', 'croof', 3.4, 'hwin', .9, door=False, skip=(0, 1))
w = facing(W_, (80, 200)); L_w = w.L
for f in (1, 2, 3): band(w, 'pgl3', .5, L_w - .5, y + f * 3.4 + .8, y + f * 3.4 + 2.4, .05)
bdl(w, 'naro', L_w * .42, y + 2 * 3.4 - .55, 1.15, .22, '#dcdedf'); w.box('paint', .2, L_w * .28, 0, .12, y, y + 2.6, '#8a8f92', 'frl'); w.face('shut', .3, L_w * .27, .13, y, y + 2.55); bdl(w, 'youth', L_w * .15, y + 2.75, .95, .2, '#e6eaf2'); band(w, 'pglass', L_w * .32, L_w * .68, y, y + 2.6, .05); bdl(w, 'gop', L_w * .5, y + 2.72, 1.05, .22, '#17171a'); tx_(w, 'gopv', L_w * .3, y + .7, 1.7, .1); band(w, 'pglass', L_w * .72, L_w - .2, y, y + 2.6, .05); bdl(w, 'bhc', L_w * .85, y + 2.75, .85, .22, '#1f1d1a')
# ── 415-5: 유리 창 4층 ──
W_, y, H, g = house(((29, 396), (85, 368), (100, 395), (44, 423)), 4, 'gtil', 'croof', 3.1, 'hwint', .8, door=False, tank=False); w = facing(W_, TO)
for f in (0, 1, 2, 3): band(w, 'tealg' if f < 3 else 'pgl3', w.L * .1, w.L * .9, y + f * 3.1 + .8, y + f * 3.1 + 2.6, .07)
bdl(w, 'oppa', w.L / 2, y + 2.72, .8, .22, '#c8242c'); rail_([(lambda q: (q[0] * S + OX, q[2] * S + OZ))(w.P(s, .5, 0)) for s in np.linspace(.3, w.L - .3, 4)], 'krail', 1.0, [(y + 9.3) * S] * 4); w.box('conc', .2, w.L - .2, 0, .7, y + 9.15, y + 9.3, None, 'frltb')
# ── 나머지 집 ──
house(((96, 361), (128, 347), (139, 374), (107, 390)), 3, 'hbr2', 'groof'); house(((125, 389), (142, 381), (157, 414), (140, 423)), 2, 'wren', 'croof', tank=False); W_, y, H, g = house(((92, 419), (126, 403), (142, 437), (112, 453)), 2, 'hbr', 'broof', par=.25, tank=False)
W_, y, H, g = house(((56, 437), (84, 425), (94, 451), (67, 465)), 3, 'wren', 'croof', 2.7, tank=False, door=False, skip=range(9)); [w.face('wlouv', .1, w.L - .1, .22, y + .6, y + H + .6) for w in W_]; [w.face('paint', s - .25, s + .25, .24, y + 2.4 + f * 2.7, y + 4.3 + f * 2.7, None, '#2b2f31') for w in W_ if w.L > 4 for s in (w.L * .3, w.L * .5, w.L * .7) for f in (0, 1)]; w = facing(W_, TO); tx_(w, 'dob', w.L / 2, y + 1.9, .4, .28)
W_, y, H, g = house(((71, 471), (100, 457), (112, 481), (84, 497)), 2, 'hbr2', hip=True); w = facing(W_, TO); w.box('wren', -2.4, w.L * .55, .9, 1.1, y - .2, y + 2.3, None, 'frltk'); bdl(w, 'banj', w.L * .1, y + 1.5, .66, 1.16, '#d9b82a', .05)
house(((105, 454), (134, 441), (147, 463), (118, 479)), 2, 'hbr3', 'croof'); house(((146, 441), (174, 425), (187, 449), (158, 465)), 2, 'wren', 'groof'); house(((151, 481), (189, 458), (209, 489), (167, 512)), 3, 'btile', 'croof')
house(((94, 517), (140, 493), (152, 514), (112, 537)), 2, 'hbr', hip=True); W_, y, H, g = house(((115, 558), (160, 533), (177, 563), (135, 583)), 2, 'hbr', 'groof', par=.5); c = g.centroid; f = Fr(c.x, c.y, .5); [blob(*(lambda q: (q[0], y + H + .5, q[2]))(f(a, b_, 0)), .6, .5, .6, _q.choice(['#6d9a43', '#4f7a38', '#c9a03c'])) for a, b_ in ((-2.6, 2), (-1.6, 2.4), (2.6, -1.9), (3.1, -.7))]
W_, y, H, g = house(((140, 595), (169, 580), (183, 605), (158, 621)), 1, 'gren', 'broof', 3.2, 'hwind', .2, tank=False); w = facing(W_, (100, 640)); w.face('shut', .5, min(w.L - .5, 4.2), .06, y, y + 2.5); bdl(w, 'song', w.L / 2, y + 2.55, .6, .2, '#dfe2e5')
house(((173, 577), (186, 571), (204, 612), (189, 611)), 1, 'wren', 'croof', 2.8, par=.2, tank=False); house(((169, 673), (196, 671), (197, 714), (169, 716)), 2, 'hbr2', hip=True)
# ── 안길 가의 36524 프린트 가게와 주차 안내소 ──
def booth(x, y_, a, l, d_, h, k=None):
    f = Fr(*D(x, y_), a); y = Y(h1(hL, D(x, y_))); box3('hmet', f, -l / 2, l / 2, -d_ / 2, d_ / 2, y - .3, y + h, None, 'nsewt'); box3('paint', f, -l / 2 - .15, l / 2 + .15, -d_ / 2 - .15, d_ / 2 + .15, y + h, y + h + .14, '#e9b62a' if k else '#c9ccce')
    for s in (-1, 1): box3('paint', f, -l / 2 + .3, l / 2 - .3, s * d_ / 2 - .02, s * d_ / 2 + .02, y + .9, y + 2.0, '#4d5f63', 'ns')
    if k: p, q = f(-.9, d_ / 2 + .05, 0), f(.9, d_ / 2 + .05, 0); sign(k, (p[0], p[2]), (q[0], q[2]), y + h + .15, y + h + 1.45, 0); box3('paint', f, -.95, .95, d_ / 2 - .1, d_ / 2 + .03, y + h + .1, y + h + 1.5, '#c99a22')
booth(8, 386, -1.03, 6.4, 2.0, 2.5, 'print'); booth(36, 440, -1.03, 3.0, 1.9, 2.4)
# 전봇대
for x, y_ in ((14, 372), (60, 462), (112, 552), (144, 626)):
    c = D(x, y_); cx, cz = X(c[0]), Z(c[1]); y = Y(h1(hL, c)); cyl('paint', cx, cz, y - .3, y + 9.5, .17, .12, 8, '#a5a6a3'); cyl('paint', cx, cz, y + .5, y + 2.0, .19, .19, 8, '#e0b82c', False); bar('paint', (cx - .9, y + 8.6, cz), (cx + .9, y + 8.6, cz), .09, '#7d8183'); cyl('paint', cx + .4, cz, y + 7.2, y + 8.1, .24, n=8, col='#8b9093')
# 정문 옆 어린이보호구역 표지
p = D(150, 742); cx, cz = X(p[0]), Z(p[1])
out('houses', 'NangyeHouses', YD.centroid.coords[0]); print('houses')

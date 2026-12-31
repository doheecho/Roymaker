# 정문 문주와 다산로36길 상가 두 동 (build.py가 이어서 돌린다)
# ── 정문: 분홍갈색 돌 문주(폭 24m), 검은 기둥 넷, 유리 경비실, 차단기 ──
PART[0] = '정문'; w = fw((803, 950), (775, 1014), (740, 975)); L = w.L; y = Y(float(np.mean([hp(gha, x, z) for x, z in ((800, 955), (789, 982), (778, 1010))]))); y0 = y - 1.2; H = 4.35; T_ = 5.75
w.box('epst', 0, 3.0, -2.2, 1.8, y0, y + T_, None, 'frltk'); w.box('epst', L - 3.0, L, -2.2, 1.8, y0, y + T_, None, 'frltk')
n = 14; ss = np.linspace(3.0, L - 3.0, n + 1); ar = lambda s: .32 * sin(pi * (s - 3) / (L - 6))         # 살짝 휘어진 지붕보
for a, b_ in zip(ss, ss[1:]):
    ya, yb = y + H + ar(a), y + H + ar(b_); t = TX['epst'][1]; u0, u1 = a / t[0], b_ / t[0]
    quad('epst', w.P(a, 1.8, ya), w.P(b_, 1.8, yb), w.P(b_, 1.8, y + T_), w.P(a, 1.8, y + T_), ((u0, -ya / t[1]), (u1, -yb / t[1]), (u1, -(y + T_) / t[1]), (u0, -(y + T_) / t[1]))); quad('epst', w.P(b_, -2.2, yb), w.P(a, -2.2, ya), w.P(a, -2.2, y + T_), w.P(b_, -2.2, y + T_), ((u1, -yb / t[1]), (u0, -ya / t[1]), (u0, -(y + T_) / t[1]), (u1, -(y + T_) / t[1])))
    quad('wceil', w.P(a, -2.2, ya), w.P(b_, -2.2, yb), w.P(b_, 1.8, yb), w.P(a, 1.8, ya))
w.top('paint', 0, L, -2.25, 1.85, y + T_, '#8f6f67'); w.box('paint', -.05, L + .05, 1.75, 1.9, y + T_ - .22, y + T_ + .04, '#8f6f67', 'frlt')
for s in (4.6, 6.4, L - 6.6, L - 4.4):
    for o in (1.2, -1.6): p = w.P(s, o, 0); (s in (4.6, L - 6.6) or o > 0) and cyl('paint', p[0], p[2], y - 1.2, y + H + .3, .2, n=12, col='#2f2e2e')
tx_(w, 'epg', L * .5, y + H + .52, .72, 1.86); w2 = L - 1.5; bd(w, 'epn', L - 2.7, L - .4, y + 1.9, y + 1.9 + 2.3 / 3, 1.9); lab(w, 'cg', L - 1.55, y + 2.8, .44, 1.84)
w.box('epst', L - 5.6, L - 3.0, -2.0, .6, y - 1, y + .8, None, 'frlk'); w.box('paint', L - 5.5, L - 3.0, -1.9, .5, y + .8, y + H + .1, '#5d7473', 'frlk'); [w.box('paint', L - 5.55 + i * .62, L - 5.47 + i * .62, .5, .56, y + .8, y + H + .1, '#2f2e2e', 'frl') for i in range(5)]
w.box('eslat', 3.0, 3.3, -9, 1.0, y - 1, y + 1.7, None, 'frlt')
for i, s in enumerate((8.2, 12.2, 16.2)):               # 차단기 섬
    f = lambda a, o, h: w.P(s + a, o, h); gy = lambda o: Y(gh(*(lambda q: (q[0] * S + OX, q[2] * S + OZ))(w.P(s, o, 0)))); g = gy(-5); w.box('gran', s - .35, s + .35, -7.5, -3.2, g - .5, g + .16, None, 'frltk'); w.box('paint', s - .18, s + .18, -5.2, -4.8, g + .1, g + 1.15, '#e2b52c', 'frltk'); bar('paint', f(0, -4.7, g + 1.0), f(3.3, -4.7, g + 1.02), .09, '#e9e9e6'); [bar('paint', f(.5 + j * .9, -4.7, g + 1.0), f(.9 + j * .9, -4.7, g + 1.005), .1, '#d8433a') for j in range(3)]
out('gate', 'EpyeonGate', D(789, 982))
# 문패벽(남서·북서 모퉁이)은 단지 간판과 같은 식
# ── 다산로36길 상가 ──
PART[0] = '단지 상가'; Dm = GR.DP * KP / S; F1 = 3.5; YT = Y(T3); YR = YT + 3.55; tup = lambda v: tuple(float(q) for q in v)
def shopblock(a, b_, yf, items, ups, ends):
    w = Wall(D(*b_), D(*a)); assert w.n @ -_un > 0; L = w.L; y = Y(yf); f1 = YT - y
    w.face('epst', 0, L, 0, y - 1, YR + .7); w.back('epst', 0, L, -Dm, YT - .3, YR + .7); w.lt('epst', 0, -Dm, 0, y - 1, YR + .7); w.rt('epst', L, -Dm, 0, y - 1, YR + .7); w.top('groofc', 0, L, -Dm, 0, YR); w.top('paint', -.05, L + .05, -.3, .3, YR + .72, '#8f6f67')
    w.box('epst', 0, L, 0, .28, YR + .02, YR + .7, None, 'frltb'); w.box('epst', 0, L, 0, .22, y + 2.95, YT + .55, None, 'frltb'); w.back('epst', .1, L - .1, -.3, YR, YR + .7); w.face('epst', .1, L - .1, -Dm + .25, YR, YR + .7); [w.box('paint', L * t - 1, L * t + 1, -Dm * .7, -Dm * .4, YR, YR + .9, '#d9dbda', 'frltk') for t in (.2, .45, .7)]
    band(w, 'w_gold', .7, L - .7, YT + .55, YR - .12, .1); u = L / sum(i[2] for i in items); s = 0
    for k, m, wd, aw in items:                         # 왼→오른(길에서 보아)
        s1 = s + u * wd; w.box('epst' if k == 'park' else 'bkst', s - .2, s + .2, 0, .3, y - .6, y + 2.98, None, 'frl')
        if k == 'park':
            w.box('garaged', s + .3, s1 - .3, 0, .06, y - .1, y + 2.35, None, 'f'); w.box('paint', s + .25, s1 - .25, 0, .3, y + 2.35, y + 2.95, '#2b2a2a', 'frltb'); lab(w, 'park', (s + s1) / 2, y + 2.38, .5, .33); w.box('paint', s + .3, s + .55, .1, .4, y, y + 1.1, '#e2b52c', 'frlt'); bar('paint', w.P(s + .5, .3, y + 1.0), w.P(s1 - 1.2, .3, y + 1.0), .09, '#e9e9e6')
        else:
            w.pic(m, s + .28, s1 - .28, .06, y - .05, y + 2.3, 1); w.box('paint', s + .2, s1 - .2, 0, .5, y + 2.3, y + 2.38, '#5a5553', 'frltb'); bd(w, k, s + .25, s1 - .25, y + 2.42, y + 3.12 if k != 'yagu' else y + 3.2, .34)
            if aw: awn(w, s + .3, s1 - .3, y + 2.3, 1.3, aw, .3)
            if k == 'veg': [box3('wood', Fr(*(lambda q: (q[0] * S + OX, q[2] * S + OZ))(w.P(s + .8 + i * .9, 1.0, 0)), atan2(-w.u[1], w.u[0])), -.4, .4, -.35, .35, y - .1, y + .45, None, 'nsew') or [blob(*w.P(s + .6 + i * .9 + j * .2, .8 + j * .15, y + .5), .2, .14, .2, _q.choice(['#d8433a', '#f0a23c', '#6d9a43', '#e9d24a'])) for j in range(3)] for i in range(4)]
        s = s1
    w.box('epst', L - .2, L + .02, 0, .3, y - .6, y + 2.98, None, 'frl')
    for k, t, kind in ups:
        if kind == 'l': v = btex.b.SIGNS[k]; h = .58; bw = h * v[0] / v[1]; w.sg(k, L * t - bw / 2, L * t + bw / 2, .36, YR + .08, YR + .08 + h, False)
        elif kind == 'g': v = btex.b.SIGNS[k]; h = .95; bw = h * v[0] / v[1]; w.sg(k, L * t - bw / 2, L * t + bw / 2, .15, YT + .75, YT + .75 + h, False)
        else: proj(w, k, L * t, y + 2.9, .8, .8, '#e9e9ee')
    bk = Wall(w.P(L, -Dm, 0)[::2], w.P(0, -Dm, 0)[::2]) if 0 else Wall(tuple(np.array(w.P(L, -Dm, 0)[::2]) * S + (OX, OZ)), tuple(np.array(w.P(0, -Dm, 0)[::2]) * S + (OX, OZ))); nb = int(L // 5)      # 뒷면(단지 쪽): 문과 창
    for i in range(nb): c = (i + .5) * L / nb; bk.pic('w_low', c - 1.5, c + 1.5, .05, YT + (.05 if i % 3 == 1 else .9), YT + 2.4, 1 if i % 3 == 1 else 1)
    bk.box('epstd', 0, L, 0, .08, YT + 2.75, YT + 3.05, None, 'fb')
    return w, L, y
# 북쪽 동: 길에서 보아 왼쪽(동)부터 빈 가게·형제야채·축산·슈퍼키친·Kikit·야구장·명성부동산
wa, La, ya = shopblock(SA0, SA1, YSA, [('emp1', 'sf_wh', 1.1, None), ('veg', 'sf_red', 1.1, '#c98a6a'), ('chuk', 'sf_wood', 1.1, '#1f7a66'), ('super', 'sf_wh', 1.1, None), ('kikit', 'sf_wh', 1.1, None), ('yagu', 'sf_blk', 1.2, '#3a3a3c'), ('ms', 'sf_grey', 1.0, None)], [('yoga', .24, 'l'), ('piano', .5, 'l'), ('pila', .82, 'l'), ('pilaw', .86, 'g'), ('pv3', .56, 'p')], None)
e = Wall(wa.P(La, 0, 0)[::2], wa.P(La, 0, 0)[::2] - wa.n) if 0 else fw(tup(SA0 + _un * GR.DP), tup(SA0), tuple(SA0 + (-40, -34))); y = ya; e.box('bkst', 0, e.L, 0, .12, y - 1.2, YR + .7, None, 'frlt'); e.pic('sf_grey', e.L * .3, e.L - .6, .16, y - .05, y + 2.2, 1); bd(e, 'choro', e.L * .28, e.L - .5, y + 2.5, y + 3.3, .3); awn(e, e.L * .3, e.L - .6, y + 2.35, 1.2, '#1f7a5a', .3); proj(e, 'chorop', e.L * .16, y + 2.0, .7, .7, '#6fa83c')
# 남쪽 동: 왼쪽(동)부터 온정·쏘도몰·동명부동산·헤어살롱·빈 유리·주차장
wb, Lb, yb = shopblock(SB0, SB1, YSB, [('onj', 'sf_blk', 1, None), ('ssodo', 'sf_wh', .9, '#3a3f9c'), ('dm', 'sf_red', 1, '#c8232c'), ('hair', 'sf_wh', 1, None), ('emp2', 'sf_grey', 1, None), ('park', None, 1.5, None)], [('cloth', .13, 'g'), ('jiap', .36, 'g'), ('laund', .86, 'g'), ('pv1', .6, 'p'), ('pv2', .985, 'p')], None)
for i in range(4): p = wb.P(.12, .3 + .0 * i, 0); cyl('paint', p[0] - wb.u[0] * .4, p[2] - wb.u[1] * .4, yb + .2 + i * 1.6, yb + 1.75 + i * 1.6, .28, n=8, col='#b9bec1')
# 가운데 계단: 두 동을 잇는 지붕(나무 천장)과 난간
c0, c1 = tup(SB0), tup(SA1); w = Wall(D(*c0), D(*c1)); L = w.L; w.box('epst', 0, L, -Dm, .28, YR + .02, YR + .7, None, 'fkt'); w.bot('wceil', 0, L, -Dm, .28, YR + .02)
for s in (0, L): (w.rt if s == 0 else w.lt)('bkst', s, -Dm, 0, Y(YSB) - 1, YR + .02)
a, b_ = tuple(SC - _un * 1), tuple(SC + _un * 26); stair_rails(a, b_, 7.4, (-3.4, 0, 3.4), eo(*SC), T3, '#4a4846')
out('shops', 'EpyeonShops', D(*tup((SA1 + SB0) / 2 + _un * 6)))

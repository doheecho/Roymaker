# 서울대림아파트 상가(아이온수영장 성동점)·응봉동 주민센터·노선상가·파리바게뜨 상가 — 2026년 7월 로드뷰 기준 (build.py가 이어서 돌린다)
_h = rd_('../make_samsung/houses.py'); _h = _h[_h.index('def strips('):_h.index('def sp(nm):')]; exec(_h)
def fcl(F_, u, v): t = np.array((u, v), float); t = t / np.hypot(*t); return max(F_, key=lambda w: w.n @ t + min(w.L, 8) * .02)
def wins(w, m, y, hs, h=1.4, ww=1.7, gap_=3.0, s0=.8, s1=None, o=.05, p=1.0, r=None):      # 낱창 줄
    s1 = s1 or w.L - .8; n = max(1, int((s1 - s0) / gap_)); u = (s1 - s0) / n
    for a in hs:
        for i in range(n):
            if p < 1 and r.random() > p: continue
            c = s0 + (i + .5) * u; w.pic(m, c - ww / 2, c + ww / 2, o, y + a, y + a + h)
def ac(w, s, y0, o=.05): w.box('paint', s - .42, s + .42, o, o + .36, y0, y0 + .62, '#dfe1e1', 'frltb'); w.box('paint', s - .25, s + .25, o + .36, o + .37, y0 + .08, y0 + .54, '#8a8f92', 'f')
def stand(w, k, c, y0, wd, h, o=.3): w.box('paint', c - wd / 2 - .05, c + wd / 2 + .05, 0, o - .05, y0 - .25, y0 - .05, '#b9b6ae', 'frltb'); tx_(w, k, c, y0, h, o)      # 받침 위 입체 글자처럼 얹힌 간판
# ── 아이온수영장 성동점(대림종합상가): 흰 타일 4층(독서당로 쪽은 3층), 파란 세로띠 탑 ──
PART[0] = '서울대림아파트 상가'; g = BLD['aion']; y = Y(-21.4); f4 = 3.3; H = 4 * f4 + .3; yb = Y(-26); lv = [i * f4 for i in range(5)]
W_ = mass(g, 'wtile', yb, y + H, 'groof', .95, '#d9dad6'); r = random.Random(3)
def gy(w, t=.5): p = w.P(w.L * t, .6, 0); return YG(p[0] * S + OX, p[2] * S + OZ)
wl = max((w for w in W_ if w.n[0] < -.5 and w.n[1] < 0), key=lambda w: w.L); L = wl.L; yg = gy(wl)      # 독서당로 쪽 긴 벽(왼쪽 = 북)
for w in W_:
    if w.L < 3: continue
    G9 = [gy(w, t) for t in (.1, .5, .9)]; fs = [v for v in lv[:4] if y + v + .7 > max(G9) - .2]; wins(w, 'hwC', y, [v + 1.0 for v in fs], 1.45, 1.6, 2.9, .7, None, .05)
    for v in lv[1:4]: w.box('paint', 0, w.L, 0, .04, y + v - .05, y + v + .05, '#c3c5c1', 'ft')
fy1 = next(v for v in lv if y + v > yg - 1.6); wl.pic('sf_red', L * .74, L * .97, .09, yg + .1, yg + 2.5); wl.pic('sf_wh', L * .5, L * .72, .09, yg + .1, yg + 2.5); wl.pic('sf_grey', L * .05, L * .26, .09, yg - .2, yg + 2.3); bd(wl, 'fun', L * .52, L * .68, yg + 2.55, yg + 3.3, .2); bd(wl, 'upo', L * .3, L * .46, yg + 2.55, yg + 3.3, .2)
stand(wl, 'ari', L * .82, y + lv[3] - .55, 4.4, .75); bd(wl, 'pt', L * .04, L * .3, y + lv[2] - .5, y + lv[2] + .45, .2); wl.sg('mug', L * .06, L * .24, .1, y + lv[2] + .85, y + lv[2] + 2.5); stand(wl, 'x_w', L * .58, y + H - 1.0, 4, .6); stand(wl, 'x_g', L * .88, yg + 2.6, 3.6, .6); [ac(wl, L * t, yg + .1) for t in (.28, .49)]
# 현관: 안으로 들어간 어두운 2·3층 띠창, 파란 글씨 차양
wd = min((w for w in W_ if w.n[0] < -.3 and w is not wl and 4 < w.L < 14), key=lambda w: abs(w.L - 8), default=wl); ye = gy(wd); k = wd.L; wd.box('wtile', -.4, k + .4, 0, 2.4, ye + 3.1, ye + 5.0, None, 'frltb'); tx_(wd, 'dept', k * .5, ye + 3.65, min(.95, k * .13), 2.46); wd.pic('sf_blk', .4, k - .4, .1, ye, ye + 3.0, 2); [band(wd, 'wlow', .2, k - .2, a, a + 1.6, .08) for a in (ye + 5.4, ye + 8.3)]; tx_(wd, 'dang', k * .25, ye + 8.5, 1.1, .12)
q = wd.P(k * .5, 2.6, 0); cyl('paint', q[0] , q[2], ye - .2, ye + .7, .9, n=8, col='#7a3a2c'); blob(q[0], ye + 1.7, q[2], 1.1, 1.2, 1.1, '#4f7a38')
T_ = G_((1354, 213), (1335, 240), (1357, 257), (1376, 230)).difference(_cut.buffer(.2)); T_ = max(geoms(T_), key=lambda v: v.area); tw = mass(T_, 'wtile', yb, y + 18.2, 'groofc', .8, '#d9dad6')      # 탑
for w in tw:
    if w.L < 5 or w.n[0] > .2: continue
    yt = gy(w); [w.box('bglass', w.L * a, w.L * a + 1.3, 0, .1, yt + 1.4, y + 17.2, None, 'frltb') for a in (.14, .66)]; c = w.L * .14 + 1.3 + (w.L * .52 - 1.3) / 2
    if w.n[0] < -.5: stand(w, 'x_w', c, y + 14.0, 3.2, .6); stand(w, 'bosu', c, y + 10.4, 3.4, .68); stand(w, 'x_g', c, yt + 3.6, 3.4, .66); [ac(w, w.L * t, yt + 2.3) for t in (.3, .44)]
# 고산자로 쪽과 북쪽 끝: 인테리어 가게 간판 세 줄, 영어카페 노란 나무벽, 아이온수영장
for w, ks in ((fcl(W_, .3, -1), ('saehwa', 'hamo', 'yejeon')),):
    [stand(w, k_, w.L * .68, y + lv[3 - i] + 1.15 if i else y + H - 1.3, min(4.6, w.L * .5), .72) for i, k_ in enumerate(ks)]; w.sg('suaek', w.L * .28, w.L * .28 + 1.5, .1, y + lv[1] + 1.0, y + lv[1] + 2.4); w.box('paint', w.L * .2, w.L * .2 + .14, 0, .14, y, y + H + .6, '#8a4a34', 'frl')
we = max((w for w in W_ if w.n[0] > .75), key=lambda w: w.L); L = we.L; ye = gy(we); we.box('wood' if 0 else 'yelp', .4, L * .55, 0, .14, ye - .3, ye + 2.9, None, 'frlt'); we.pic('sf_wood', .9, L * .5, .18, ye, ye + 2.3); awn(we, .3, L * .56, ye + 2.5, 1.0, '#3a3430', .4); bd(we, 'engcafe', .6, L * .52, ye + 3.0, ye + 3.8, .3); stand(we, 'danyang', L * .35, y + lv[3] - .35, 3, .6); we.sg('dosu', L * .7, L * .7 + 1.5, .1, y + lv[1] + 1.0, y + lv[1] + 2.4)
wa = max((w for w in W_ if w.n[0] > .5 and w is not we), key=lambda w: w.L); L = wa.L; ya = gy(wa); bd(wa, 'aion', .4, L - .4, y + lv[2] + .0, y + lv[2] + 1.5, .22); wa.pic('sf_blu', L * .2, L * .8, .1, ya, ya + 2.7); proj(wa, 'aionv', L - .5, y + lv[2] + 1.9, 4.2); awn(wa, L * .15, L * .85, ya + 2.7, 1.3, '#2f6fb0', .4)
c = g.centroid; f = Fr(c.x, c.y, .9); box_(f, -3, 2, -2, 2, y + H, y + H + 2.8, 'wtile'); box_(f, 4, 6.2, -1.1, 1.1, y + H, y + H + 1.6, 'paint', '#3f7fc4'); [box_(f.sub(-6 - i * 1.5, 3), -.5, .5, -.3, .3, y + H, y + H + .9, 'paint', '#dfe1e1') for i in range(4)]
bx = D(1368, 262); f = Fr(*D(1372, 205), .2)
out('aion', 'EungbongAion', (g.centroid.x, g.centroid.y))
# ── 응봉동 주민센터: 흰 가로 판 3층 + 주황 ㄱ자 틀 + 짙은 회색 북쪽 몸 ──
PART[0] = '응봉동 주민센터'; g = BLD['jumin']; y = Y(BH['jumin']) + .1; W_ = mass(g, 'mpan', Y(-16), y + 11.2, 'groofc', .5, '#c9ccce'); w = max((w for w in W_ if w.n[0] < -.5), key=lambda w: w.L); L = w.L
w.box('dpan', 0, L * .26, 0, .7, y - .5, y + 12.6, None, 'frlt'); [w.pic('wlow', .6, L * .26 - .5, .74, y + a, y + a + 1.7) for a in (4.3, 7.8)]; w.sg('juminv', .5, L * .26 - .4, .76, y + .5, y + 3.3)
w.box('olouv', L * .3, L, 0, .5, y + 3.1, y + 4.3, None, 'frltb'); w.box('olouv', L - 1.7, L, 0, .5, y - .5, y + 7.6, None, 'frltb'); w.pic('sf_grey', L * .32, L - 2.0, .1, y, y + 3.0, 3); [band(w, 'wlow', L * .34, L - 2.2, y + a, y + a + 1.7, .08) for a in (4.8,)]; wins(w, 'hwA', y, (8.3,), 1.5, 1.5, 3.2, L * .32, L - .5); tx_(w, 'jumin', L * .74, y + 10.2, .72, .12)
s = fcl(W_, .2, 1); s.box('olouv', 0, min(1.4, s.L * .3), 0, .3, y - .5, y + 7.6, None, 'frltb'); wins(s, 'hwA', y, (4.9, 8.3), 1.5, 1.4, 3.6, 1.8); wins(fcl(W_, 1, .4), 'hwA', y, (1.2, 4.9, 8.3), 1.4, 1.6, 3.4); hipr('brroof', g.buffer(-3), y + 11.25, 1.3, 0)
q = w.P(L * .45, 1.7, 0); [cyl('paint', *(lambda v: (v[0], v[2]))(w.P(L * t, 1.9, 0)), y - .6, y + .8, .06, n=5, col='#c9ced2') for t in (.38, .44, .5, .56)]; flag(*P_(*(lambda v: (v[0] * S + OX, v[2] * S + OZ))(w.P(L * .29, 1.6, 0))), y - .3, 8)
out('jumin', 'EungbongJumin', (g.centroid.x, g.centroid.y))
# ── 노선상가: 1층 다섯 집(북 → 남), 벽돌 화분과 계단 ──
PART[0] = '노선상가'; g = BLD['nosun']; y = Y(BH['nosun']); W_ = mass(g, 'expc', Y(-17), y + 3.7, 'groof', .5, '#8d8a84'); w = max((w for w in W_ if w.n[0] < -.5), key=lambda w: w.L); L = w.L; cut_ = [0, .29, .41, .74, 1]
a, b_ = 0, L * .29; w.box('siding', a, b_, 0, .2, y, y + 4.3, None, 'frlt'); w.pic('sf_blk', a + .5, b_ - .4, .24, y, y + 2.4, 2); awn(w, a + .1, (a + b_) * .45, y + 2.5, 1.2, '#b08a5a', .4); bd(w, 'x_k', a + b_ * .3, b_ - .3, y + 3.0, y + 3.7, .3, True, '#3a322c'); tri('paint', w.P(b_ * .3, .26, y + 4.3), w.P(b_ * .95, .26, y + 4.3), w.P(b_ * .62, .26, y + 5.2), ((0, 0),) * 3, '#4a4038')
a, b_ = L * .29, L * .41; w.box('citl', a, b_, 0, .15, y + 2.5, y + 4.2, None, 'frlt'); w.pic('sf_wh', a + .2, b_ - .2, .1, y, y + 2.5)
a, b_ = L * .41, L * .74; w.pic('sf_wh', a + .2, b_ - .2, .1, y, y + 2.3, 3); awn(w, a, b_, y + 2.3, 1.0, '#6a4438', .3); bd(w, 'n_auto', a + .1, b_ - .1, y + 2.7, y + 4.3, .3, True, '#d9d2d2')
a, b_ = L * .74, L; w.box('paint', a, b_ + .1, 0, .22, y - .3, y + 4.4, '#45403c', 'frlt'); w.pic('sf_blk', a + .5, b_ - 1.3, .25, y, y + 2.4); awn(w, a + .3, b_ - 1.0, y + 2.4, 1.3, '#26242a', .45); bd(w, 'n_kyo', a + .3, b_ - .3, y + 3.2, y + 3.85, .3, True, '#3a3633')
for t0, t1 in ((.2, .33), (.52, .66), (.93, 1.0)): w.box('rbrick', L * t0, L * t1, 2.3, 4.3, Y(-17), y + .55, None, 'frltk'); [(lambda p: blob(p[0], y + .75, p[2], .7, .45, .7, R0.choice(['#5f8a3c', '#7a9a48'])))(w.P(L * (t0 + (t1 - t0) * k), 3.3, 0)) for k in (.2, .5, .8)]
bk = max((w for w in W_ if w.n[0] > .5), key=lambda w: w.L); wins(bk, 'hwG', y, (1.2,), 1.1, 1.3, 4.2)
E9 = [D(*p) for p in ((926, 1121), (950, 1131), (944, 1146), (920, 1136))]; g9 = Polygon(E9).intersection(RA); ye = Y(float(np.max(PF['nosun'](*np.array(E9).T)))) + .1; W9 = mass(g9, 'cpanel', ye - 1.5, ye + 3.5, 'groofc', .5, '#b9bcbc'); w = fcl(W9, -1, .5); w.pic('garaged', .4, w.L - .4, .05, ye, ye + 2.6); bd(w, 'eden', .1, w.L - .1, ye + 2.75, ye + 3.7, .25); w = fcl(W9, .4, 1); bd(w, 'x_y', .1, w.L - .1, ye + 2.75, ye + 3.7, .25); w.pic('sf_grey', .5, w.L - .5, .05, ye, ye + 2.4); proj(fcl(W9, -1, .5), 'x_r', .3, ye + .5, 2.4, .5)
out('nosun', 'EungbongNosun', (g.centroid.x, g.centroid.y))
# ── 파리바게뜨 상가: 회청색 잔타일 3층 ──
PART[0] = '파리바게뜨 상가'; g = BLD['paris']; y = Y(BH['paris']) - .5; lv = [0, 3.9, 7.0, 10.2]; W_ = mass(g, 'gytl', Y(-25), y + 10.2, 'whroof', .9, '#c9cdd0'); nw = sorted((w for w in W_ if w.n[1] < -.5 and w.L > 4), key=lambda w: -w.P(0, 0, 0)[0]); we, ww = nw[0], nw[-1]
for w in (we, ww): w.box('paint', 0, w.L, 0, .08, y + 3.9, y + 6.9, '#45494e', 'ft'); band(w, 'wgrn', .5, w.L - .5, y + 4.5, y + 6.0, .1); band(w, 'wgrn', .5, w.L - .5, y + 7.5, y + 9.2, .06)
L = we.L; we.pic('sf_blk', .2, L * .46, .1, y, y + 2.7); we.pic('sf_wh', L * .5, L - .2, .1, y, y + 2.7); we.box('paint', 0, L * .48, 0, .3, y + 2.8, y + 3.9, '#2a2422', 'frltb'); bd(we, 'yepunm', .3, L * .46, y + 2.9, y + 3.8, .34, True, '#2a2422'); bd(we, 'med', L * .5, L - .1, y + 2.75, y + 4.0, .34, True, '#e9f0ea'); we.sg('yak', L - 1.6, L - .6, .14, y + 1.2, y + 2.2); bd(we, 'fam', .2, L * .66, y + 4.9, y + 6.2, .3, True, '#26365f'); bd(we, 'stco', .1, L - .1, y + 8.9, y + 10.3, .3, True, '#dfe3e6'); we.sg('subj', .3, L * .8, .14, y + 7.5, y + 8.7)
L = ww.L; ww.box('paint', -.1, L + .1, 0, .35, y + 2.6, y + 4.1, '#2c2f33', 'frltb'); tx_(ww, 'pb', L * .5, y + 3.05, min(.72, L * .075), .42); ww.pic('sf_grey', .2, L - .2, .1, y, y + 2.6, 2); awn(ww, .1, L - .1, y + 2.35, 1.3, '#1f2f63', .35); bd(ww, 'sohn', .2, L - .2, y + 4.3, y + 6.0, .3, True, '#2a2826'); tx_(ww, 'yongin', L * .5, y + 9.5, min(.8, L * .085), .12)
sw = max((w for w in W_ if w.n[1] > .6), key=lambda w: w.L); L = sw.L; ys_ = gy(sw); [band(sw, 'wgrn', .6, L - .6, a, a + 1.6, .07) for a in (y + 7.3,)]; sw.box('paint', 0, L, 0, .1, y + 3.0, y + 6.6, '#55595e', 'ft'); band(sw, 'wgrn', L * .3, L - .6, y + 4.9, y + 5.9, .14); sw.pic('sf_grey', .6, L * .36, .14, ys_ + .1, ys_ + 2.7); awn(sw, .4, L * .38, ys_ + 2.6, 1.3, '#1f2f63', .4); tx_(sw, 'pbaw', L * .2, ys_ + 2.95, .32, 1.34); sw.pic('sf_blk', L * .44, L * .7, .14, ys_ - .2, ys_ + 2.4); [ac(sw, L * t, y + 3.5, .1) for t in (.5, .56, .8)]
e = fcl(W_, 1, 0); wins(e, 'hwA', y, (4.8, 7.6), 1.3, 1.5, 3.4); c = g.centroid; f = Fr(c.x, c.y, .2); box_(f, -2.4, 1.6, -1.6, 1.4, y + 10.2, y + 12.6, 'gytl'); [box_(f.sub(4 + i * 1.4, 1), -.5, .5, -.3, .3, y + 10.2, y + 11.1, 'paint', '#dfe1e1') for i in range(3)]
out('paris', 'EungbongParis', (g.centroid.x, g.centroid.y))

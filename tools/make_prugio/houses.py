# 상가동·동화동주민센터·예수소망교회·다산로36길 북쪽 상가 (build.py가 이어서 돌린다)
exec(_st[_st.index('def bshell('):_st.index('def roofbits(')])
def mk(k, *p): ST[k] = D_(*p); HB[k] = max(hp(gha, *q) for q in p[:2])
ST, HB = {}, {}
# ── 상가동: 길에서 보아 왼쪽(동)부터 건설·티나헤어·특집·세탁소 | 계단 | 부동산감도·쏠헤어·아이스크림·카페인24 ──
PART[0] = '상가동'; YT = Y(YPL); n8 = 4
for a, b_, yf, L4 in ((SP(SL, 0), SP(SL / 2, 0), YS2, (('const', 'sf_pur'), ('tina', 'sf_wood'), ('special', 'sf_blu'), ('laundry', 'sf_blk'))), (SP(SL / 2, 0), SP(0, 0), YS1, (('gamdo', 'sf_wh'), ('sol', 'sf_blk'), ('icecream', 'sf_red'), ('cafein', 'sf_wood')))):
    w = Wall(D(*a), D(*b_)); y = Y(yf); L = w.L; u = L / 4; assert w.n[0] > 0; w.face('mall', 0, L, 0, y - .8, YT + .5)
    for i, (k, m) in enumerate(L4):
        s = i * u; w.box('mall', s - .22, s + .22, 0, .35, y - .5, y + 2.75, None, 'frl'); w.pic(m, s + .3, s + u - .3, .05, y, y + 2.45, 1); w.box('paint', s + .1, s + u - .1, 0, .75, y + 2.45, y + 2.55, '#8a8d8e', 'frltb'); bd(w, k, s + .12, s + u - .12, y + 2.62, y + 3.55, .3)
        if k in ('icecream', 'cafein', 'sol', 'special'): awn(w, s + .15, s + u - .15, y + 2.2, 1.0, {'icecream': '#d8487f', 'cafein': '#8a3a24', 'sol': '#6a3a50', 'special': '#dfe6ea'}[k], .35)
        t = YT + (1.15 if i % 2 else .75) + (.35 if k in ('gamdo', 'tina') else 0)          # 들쭉날쭉한 돌판 파라펫
        w.box('mall', s + .15, s + u - .15, -.12, .4, y + 3.65, t, None, 'frltbk')
        if k in ('gamdo', 'tina'): [quad('mall', *Q_) for Q_ in ((w.P(s + .15, .4, t), w.P(s + u - .15, .4, t), w.P(s + .7, .4, t + .7), w.P(s + .15, .4, t + .9)), (w.P(s + .15, -.12, t + .9), w.P(s + .7, -.12, t + .7), w.P(s + u - .15, -.12, t), w.P(s + .15, -.12, t)))]
        q = w.P(s + u * .5, -1.4, 0); f = Fr(q[0] * S + OX, q[2] * S + OZ, atan2(-w.u[1], w.u[0])); i % 2 and [box3('paint', f, j * 1.1 - .45, j * 1.1 + .45, -.2, .2, YT + .02, YT + .85, '#dfe1e1') for j in (0, 1)]
    w.box('mall', L - .22, L + .22, 0, .35, y - .5, y + 2.75, None, 'frl'); w.top('grass', 0, L, -DP * KP / S, 0, YT)
    if yf == YS2: proj(w, 'laundv', u * 3.1, y + 3.0, 1.35, .3, '#f4d21f')
    else: bd(w, 'icev', u * 2 + .35, u * 2 + .85, y + .1, y + 2.3, .1)
e = Wall(D(*SP(SL, -DP)), D(*SP(SL, 0))); e = e if e.n @ _su > 0 else Wall(D(*SP(SL, 0)), D(*SP(SL, -DP))); y = Y(YS2); e.face('expc', 0, e.L, .02, y - 1.4, YT + 1.1); e.back('expc', 0, e.L, -.2, YT - .1, YT + 1.1); e.top('paint', 0, e.L, -.2, .02, YT + 1.1, '#b5b2ab')
for i, k in enumerate(('gv1', 'spv2', 'spv1')): bd(e, k, 1.0 + i * .95, 1.0 + i * .95 + .9, YT - 1.6, YT + .4, .16)
w_ = Wall(D(*SP(0, 0)), D(*SP(-15, 0))); w_ = w_ if w_.n[0] > 0 else Wall(D(*SP(-15, 0)), D(*SP(0, 0))); y = Y(YS1); w_.box('expc', 0, w_.L, -.3, .3, y - 2, YT + 1.0, None, 'frltk')
for i, k in enumerate(('spv1', 'spv2', 'spv3')): bd(w_, k, .4 + i * 1.02, .4 + i * 1.02 + .98, y + 2.3, y + 4.75, .42)
bd(w_, 'sash', .1, w_.L - .1, YT + 1.05, YT + 2.0, .3); w_.box('paint', .2, w_.L - .2, .2, .27, YT + 1.0, YT + 2.0, '#2f5f9a', 'k')
def drail(s0, s1, o=10.4): srail([SP(s0, o), SP(s1, o)], '#c9cdcf', 1.0, .07, 2.0)
_h = 2.9 / KP; drail(-3, SL * .27 - _h); drail(SL * .27 + _h, SL / 2 - 1); drail(SL / 2 + 1, SL * .73 - _h); drail(SL * .73 + _h, SL + 2)
p = SP(-6, 20); f = Fr(*D(*p), .8); g = YG(*D(*p)); box3('paint', f, -.06, .06, -.42, .42, g, g + 1.9, '#f3b3d0', 'nsewt')
for s in (1, -1): q, r = f(s * .08, s * .4, 0), f(s * .08, -s * .4, 0); sign('icea', (q[0], q[2]), (r[0], r[2]), g + .1, g + 1.85, 0)
out('mall', 'PrugioShops', D(*SP(SL / 2, -4)))
# ── 동화동주민센터: 4층 원통(검은 띠) + 3층 사각동(옥상정원) ──
PART[0] = '동화동주민센터'; y = Y(YMC); c = D(*CYL); r = CR * KP / S; cx, cz = X(c[0]), Z(c[1]); H = 14.6; n = 40; t = TX['ctile'][1]
A = [i * 2 * pi / n for i in range(n + 1)]; Pc = lambda a, r_, h: (cx + r_ * cos(a), h, cz + r_ * sin(a))
def ringw(m, r_, y0, y1, col=None): [quad(m, Pc(a, r_, y0), Pc(b_, r_, y0), Pc(b_, r_, y1), Pc(a, r_, y1), ((a * r_ / t[0], -y0 / t[1]), (b_ * r_ / t[0], -y0 / t[1]), (b_ * r_ / t[0], -y1 / t[1]), (a * r_ / t[0], -y1 / t[1])), col) for b_, a in zip(A, A[1:])]
ringw('ctile', r, y - 1, y + H); [ringw('paint', r + .04, y + h, y + h + .55, '#25262b') for h in (.1, 3.2, 6.4, 9.6)]; ringw('paint', r + .05, y + H - .55, y + H, '#25262b'); [(tri('groofc', Pc(a, r, y + H - .3), Pc(b_, r, y + H - .3), (cx, y + H - .3, cz), ((0, 0), (1, 0), (.5, 1)))) for a, b_ in zip(A, A[1:])]
[quad('ctile', Pc(a, r - .2, y + H - .4), Pc(b_, r - .2, y + H - .4), Pc(b_, r - .2, y + H), Pc(a, r - .2, y + H)) for a, b_ in zip(A, A[1:])]
for i, h in enumerate((1.4, 4.6, 7.9)):                 # 드문드문 작은 창
    for a in (-3.0 + i * .25, -1.9 - i * .2, -.75 + i * .2, 2.4): v = .62 / r; quad('w_cc', Pc(a + v, r + .05, y + h), Pc(a - v, r + .05, y + h), Pc(a - v, r + .05, y + h + 1.1), Pc(a + v, r + .05, y + h + 1.1), ((0, 1), (.67, 1), (.67, 0), (0, 0)))
csign('dong', c, r + .1, -1.75, 9.6, y + H - 2.0, 9.6 * 190 / 1500); csign('soop', c, r + .1, -2.2, 3.0, y + H - 3.7, 3.0 * 220 / 640); csign('mono', c, r + .1, -1.45, 4.2, y + H - 4.0, 4.2 * 220 / 760); [csign(k, c, r + .08, -1.75, 5.6, y + 1.0 + i * 1.02, 1.0) for i, k in enumerate(('ban3', 'ban2'))]
W_ = mass(MCM, 'ctile', y - 1, y + 10.2, 'grass', 1.0, '#8d8386', .3)
for w in W_:
    [w.box('paint', 0, w.L, 0, .05, y + h, y + h + .5, '#25262b', 'ft') for h in (3.2, 6.6, 9.9)]
    if w.L > 8 and w.n[1] < 0: [band(w, 'w_cc', 1.2, w.L - 1.0, y + h, y + h + 1.7, .06) for h in (1.2, 4.4, 7.7)]
    elif w.L > 8: [band(w, 'w_cc', 1.0, w.L - 1.0, y + h, y + h + 1.4, .06) for h in (4.6, 7.9)]
w = max(W_, key=lambda w: w.n @ np.array((.7, .72))); yy = Y(YYD); L = w.L; band(w, 'w_cc', .6, L - .6, y + 7.8, y + 9.3, .06)        # 마당 쪽 현관
w.box('gran', L * .18, L * .9, 0, 2.2, yy - .3, yy + .75, None, 'frlt'); [w.box('gran', L * .25, L * .6, 2.2, 2.2 + i * .32, yy - .2, yy + .75 - i * .25, None, 'frlt') for i in (1, 2)]; w.pic('sf_blk', L * .26, L * .62, .06, yy + .75, yy + 3.1, 1); w.box('ctile', L * .14, L * .94, 0, 2.4, yy + 3.2, yy + 4.3, None, 'frltb'); w.box('paint', L * .13, L * .95, 0, 2.45, yy + 4.3, yy + 4.5, '#25262b', 'frltb'); w.box('ctile', L * .8, L * .92, 1.6, 2.3, yy, yy + 3.2, None, 'frlk'); bd(w, 'dongs', L * .22, L * .78, yy + 3.3, yy + 4.2, 2.46)
for i in range(9): p = MCM.buffer(-1.6).exterior.interpolate(i / 9, normalized=True); blob(X(p.x), y + 10.7, Z(p.y), 1.0, .7, 1.0, _q.choice(['#6d9a43', '#5f8a3c', '#a5b84c']))
_P = list(MCM.exterior.coords); [quad('rail', V3(a, y + 11.2), V3(b_, y + 11.2), V3(b_, y + 12.1), V3(a, y + 12.1), ((0, 1), (dist(a, b_) / S / 4, 1), (dist(a, b_) / S / 4, 0), (0, 0))) for a, b_ in zip(_P, _P[1:])]
out('center', 'DonghwaCenter', D(938, 200))
# ── 예수소망교회: 서쪽으로 둥글게 흘러내리는 징크 지붕, 동쪽은 높은 돌벽, 청구로 쪽 종탑 ──
PART[0] = '예수소망교회'; NW_, NE_, SE_, SW_ = [np.array(D(*p)) for p in CHP]; y = Y(YC1); y2 = Y(YC2); H = y2 - y + 8.2; n = 18; hh = lambda t: 1.4 + (H - 1.4) * sin(pi / 2 * t) ** .75; tt = np.linspace(0, 1, n + 1) ** 1.6; sN, sS = dist(NW_, NE_) / S, dist(SW_, SE_) / S; ul = 0
for a, b_ in zip(tt, tt[1:]):
    Na, Nb, Sa, Sb = NW_ + (NE_ - NW_) * a, NW_ + (NE_ - NW_) * b_, SW_ + (SE_ - SW_) * a, SW_ + (SE_ - SW_) * b_; ha, hb = y + hh(a), y + hh(b_); T_ = TX['cstone'][1]; Lr = dist(Na, Sa) / S / TX['zinc'][1][0]; d = hypot(hb - ha, dist(Na, Nb) / S) / 4
    quad('cstone', V3(Sa, y - 1), V3(Sb, y - 1), V3(Sb, hb), V3(Sa, ha), ((a * sS / T_[0], (1 - 0) / T_[1]), (b_ * sS / T_[0], 1 / T_[1]), (b_ * sS / T_[0], -(hb - y) / T_[1]), (a * sS / T_[0], -(ha - y) / T_[1])))
    quad('cstone', V3(Nb, y - 1), V3(Na, y - 1), V3(Na, ha), V3(Nb, hb), ((-b_ * sN / T_[0], 1 / T_[1]), (-a * sN / T_[0], 1 / T_[1]), (-a * sN / T_[0], -(ha - y) / T_[1]), (-b_ * sN / T_[0], -(hb - y) / T_[1])))
    e_ = (Na - Sa) / np.hypot(*(Na - Sa)) * .45; quad('zinc', V3(Sa - e_, ha + .06), V3(Sb - e_, hb + .06), V3(Nb + e_, hb + .06), V3(Na + e_, ha + .06), ((0, ul + d), (0, ul), (Lr, ul), (Lr, ul + d))); ul += d; quad('paint', V3(Na + e_, ha - .1), V3(Nb + e_, hb - .1), V3(Sb - e_, hb - .1), V3(Sa - e_, ha - .1), None, '#5f6468')
w = Wall(NW_, SW_); w = w if w.n[0] < 0 else Wall(SW_, NW_); w.face('expc', 0, w.L, 0, y - 1, y + 1.45)
E_ = Wall(SE_, NE_); E_ = E_ if E_.n[0] > 0 else Wall(NE_, SE_); L = E_.L; E_.face('cstone', 0, L, 0, y - 1, y + H); E_.box('paint', L * .45, L * .92, 0, .05, y, y + 2.7, '#2a2c2e', 'f'); [band(E_, 'w_grid', L * a, L * b_, y + h, y + h + 1.3, .06) for h, a, b_ in ((4.2, .4, .94), (7.6, .2, .94), (H - 2.4, .1, .9))]; E_.box('expc', L * .4, L * .97, 0, .35, y + 2.8, y + 3.3, None, 'frltb')
N_ = Wall(NE_, NW_); N_ = N_ if N_.n[1] < 0 else Wall(NW_, NE_); hi = 0 if dist(N_.P(0, 0, 0)[::2], (X(NE_[0]), Z(NE_[1]))) < 1 else N_.L; sg_ = 1 if hi == 0 else -1; q = lambda s: hi + sg_ * s; pr_ = lambda a, b_: tuple(sorted((q(a), q(b_))))
N_.box('paint', *pr_(1.2, 9), 0, .06, y, y + 2.5, '#26282a', 'f'); N_.box('expc', *pr_(.8, 9.4), 0, .4, y + 2.6, y + 3.1, None, 'frltb'); N_.pic('w_grid', *pr_(1.6, 3.4), .07, y + 3.8, y + H - 2.2, .34); band(N_, 'w_grid', *pr_(5, 10), y + 4.4, y + 5.8, .06); bd(N_, 'chv', *pr_(3.8, 4.8), y + 3.6, y + 9.2, .12)
F__ = Wall(SW_, SE_); F__ = F__ if F__.n[1] > 0 else Wall(SE_, SW_); L = F__.L; tx_(F__, 'chg', L * .6, y2 + 4.2, .82); F__.box('expc', L * .3, L, 0, .8, y2 + 2.75, y2 + 3.15, None, 'frltb'); F__.pic('sf_wood', L * .52, L * .74, .06, y2, y2 + 2.6, 1); F__.pic('signstain', L * .36, L * .5, .06, y2 + .2, y2 + 2.5, 1); F__.pic('signstain', L * .77, L * .93, .06, y2 + .2, y2 + 2.5, 1); band(F__, 'w_grid', L * .7, L * .97, y2 + 5.4, y2 + 7.0, .06, .3)
p = SE_ + np.array((1.7, .3)); f = Fr(*p, -.2); box3('expc', f, -.75, .75, -.75, .75, y - .5, y2 + 13.4); cxx = f(0, 0, 0); T0_ = y2 + 13.4; box3('paint', f, -.12, .12, -.12, .12, T0_, T0_ + 2.4, '#f2f2ee'); box3('paint', f, -.75, .75, -.11, .11, T0_ + 1.4, T0_ + 1.64, '#f2f2ee', 'nsewtb')
bx_ = Fr(*D(620, 225), -.25); g = YG(*D(620, 225)); box3('paint', bx_, -1.1, 1.1, -.12, .12, g + .5, g + 1.7, '#3a3c3e', 'nsewtb'); [box3('paint', bx_, s - .05, s + .05, -.05, .05, g, g + .6, '#3a3c3e', 'nsew') for s in (-.9, .9)]; a_, b_ = bx_(-1.05, .14, 0), bx_(1.05, .14, 0); sign('chb', (a_[0], a_[2]), (b_[0], b_[2]), g + .6, g + 1.5, 0)
srail([(570, 209), (584, 212)], '#a8323a'); srail([(596, 215), (606, 217)], '#a8323a')
out('church', 'YesuSomangChurch', D(602, 170))
# ── 다산로36길 북쪽 상가 ──
SWD = np.array((-.7, .72)); gmin = lambda g: min(YG(*p) for p in list(g.exterior.coords)[:-1]); gfr = lambda w: Y(float(gha(*[np.array([v]) for v in (w.a + w.u * w.L / 2) * S + (OX, OZ)])[0]))
def bld(part, pts, nf, m, f1=3.6, fh=3.0, roof='groofc', bw='w_dark', par=.8, cap='#c9c6bf', win=True, ns=2.6):
    PART[0] = part; g = Polygon(D_(*pts)); W_ = ring(g)[0]; F = sorted((w for w in W_ if w.L > 3), key=lambda w: -(w.n @ SWD) * min(w.L, 12)); y = max(gfr(F[0]), gmin(g)); y0 = gmin(g) - 1; H = f1 + fh * (nf - 1); mass(g, m, y0, y + H, roof, par, cap); lv = [f1 + fh * i for i in range(nf)]
    for w in W_:
        if win and w.L > 3:
            for f in range(1, nf): n = max(1, int(w.L // 3.8)); [w.pic(bw, (j + .5) * w.L / n - ns / 2, (j + .5) * w.L / n + ns / 2, .05, y + lv[f - 1] + .75, y + lv[f - 1] + 2.25, 1) for j in range(n)] if ns * n < w.L else w.pic(bw, w.L * .2, w.L * .8, .05, y + lv[f - 1] + .75, y + lv[f - 1] + 2.25, 1)
    return W_, F, y, H, lv
# 헤어스타: 모서리를 깎은 붉은 벽돌 4층
W_, F, y, H, lv = bld('헤어스타 건물', ((850, 22), (880, -2), (902, 18), (900, 47), (879, 53)), 4, 'redb', cap='#5a3a30')
for w in W_: [w.box('paint', 0, w.L, 0, .08, y + h, y + h + .25, '#6e3a2c', 'ftb') for h in (lv[0] - .15, lv[1] - .1, lv[2] - .1, H + .5)]; 
for w in F[:2]: w.pic('sf_red', .4, w.L - .4, .06, y, y + 2.6, max(1, round(w.L / 5))); awn(w, .2, w.L - .2, y + 2.6, 1.0, '#a8242e', .4)
tx = bd(F[1], 'hstar', .3, min(3.2, F[1].L - .3), y + 2.7, y + 3.5, 1.05)
# 계경순대국
W_, F, y, H, lv = bld('계경순대국', ((912, 3), (940, -20), (955, 0), (925, 28)), 3, 'brnb', cap='#7a4a3a'); w = F[0]; [(u.pic('sf_grey', .3, u.L - .3, .06, y, y + 2.5, max(1, round(u.L / 5))), awn(u, .1, u.L - .1, y + 2.4, .9, '#3f6a4a', .3)) for u in F[:2]]; bd(w, 'soon', .3, w.L - .3, y + 2.75, y + 3.6, .2)
# 대성정육점·21세기: 붉은 벽돌 3층, 3층은 둥근 유리
W_, F, y, H, lv = bld('대성정육점·21세기 건물', ((905, 80), (940, 42), (968, 62), (935, 98), (912, 93)), 3, 'redb', cap='#5a3a30', win=False)
for w in W_:
    if w.L > 3: band(w, 'w_dark', w.L * .15, w.L * .85, y + lv[0] + .7, y + lv[0] + 2.2); w.box('paint', 0, w.L, 0, .5, y + lv[1] - .35, y + lv[1] + .55, '#7a4636', 'frltb'); w.box('paint', 0, w.L, 0, .12, y + lv[1] + .55, y + H - .1, '#31403e', 'f'); band(w, 'w_ava', .1, w.L - .1, y + lv[1] + .7, y + H - .2, .16)
w = F[0]; L = w.L; [(u.pic('sf_grey', .3, u.L - .3, .06, y, y + 2.4, max(1, round(u.L / 5)))) for u in F[:3]]; bd(w, 'meat', .1, L * .52 if L > 9 else L - .1, y + 2.6, y + 3.6, .22); u = F[1]; bd(w if L > 9 else u, 's21', L * .53 if L > 9 else .1, L - .1 if L > 9 else u.L - .1, y + 2.6, y + 3.6, .22)
# 부동산뱅크: 2층 벽돌
W_, F, y, H, lv = bld('부동산뱅크', ((940, 103), (968, 72), (978, 82), (955, 116)), 2, 'brnb', cap='#5a3a30'); w = F[0]; w.pic('sf_red', .3, w.L - .3, .06, y, y + 2.5, 1); bd(w, 'bank', .1, w.L - .1, y + 2.6, y + 3.6, .24); proj(w, 'bankv', .35, y + 3.8, 1.6, .15, '#c8232c')
# GS25: 노란 2층 기와지붕, 파란 천막
W_, F, y, H, lv = bld('GS25', ((957, 118), (972, 101), (1003, 131), (988, 152)), 2, 'ypl', par=.05, bw='w_old', fh=2.8, ns=1.5); hipr('giwa', D_((957, 118), (972, 101), (1003, 131), (988, 152)), y + H, 1.7, .6); w = F[0]; w.pic('sf_blu', .3, w.L - .3, .06, y, y + 2.5, 2); awn(w, .1, w.L - .1, y + 2.5, 1.5, '#2458a8', .5); bd(w, 'gs', w.L * .3, w.L * .7, y + 3.05, y + 3.7, .2)
# 금빛(하미르코스메틱): 흰 돌 6층, 위로 갈수록 물러난다, 1층 필로티
P_g = ((993, 153), (1048, 109), (1067, 130), (1016, 176)); PART[0] = '금빛'; g = Polygon(D_(*P_g)); W_ = ring(g)[0]; F = sorted((w for w in W_ if w.L > 3), key=lambda w: -(w.n @ SWD)); w = F[0]; y = gfr(w); yb0 = gmin(g) - 1; [u.face('gold', 0, u.L, 0, (y + 3.4) if u is w else yb0, y + 3.4 + 3.1 * 3 + .8) for u in W_]; flat_('groofc', g, y + 3.4 + 9.3)
L = w.L; [w.box('gold', s, s + .7, -.7, 0, yb0, y + 3.4, None, 'frlk') for s in (0, L * .33, L * .66, L - .7)]; w.face('garaged', 0, L, -3.5, yb0, y + 3.4); w.bot('paint', 0, L, -3.5, 0, y + 3.4, '#cfc9bb'); lab(w, 'gold', L * .5, y + 3.55, .62); w.box('paint', L * .1, L * .5, .1, .16, y + .9, y + 1.0, '#e8e8e4', 'frltb')
i_ = np.array(g.centroid.coords[0]); off = np.array(w.n) * -4.2; g2 = g.intersection(shapely.affinity.translate(g, *off)); W2 = mass(g2, 'gold', y + 3.4 + 9.3, y + 3.4 + 15.4, 'groofc', .9, '#d8d2c4')
for u in W_:
    if u.L > 6: [u.pic('w_grid', u.L * a, u.L * b_, .05, y + 4.3 + 3.1 * j + (.3 if j == 0 else 0), y + 6.4 + 3.1 * j, (b_ - a) * u.L / 5) for j in range(3) for a, b_ in ((.08, .62), (.7, .94))]
for u in W2: u.L > 6 and [u.pic('w_grid', u.L * .1, u.L * .9, .05, y + 13.3 + 3.0 * j, y + 15.2 + 3.0 * j, u.L / 6) for j in range(2)]
tx_(w, 'hamir', L * .35, y + 7.55, .62)
# 정담데이케어센터·파시온축구클럽: 1·2층 검은 돌, 위는 베이지
P_j = ((1032, 182), (1060, 158), (1110, 205), (1084, 236)); W_, F, y, H, lv = bld('정담데이케어·파시온축구클럽', P_j, 5, 'gold', f1=4.0, fh=3.1, cap='#b5aa98'); w = F[0]; L = w.L
for u in W_: u.box('dkst', -.08, u.L + .08, 0, .12, y - 1, y + 7.1, None, 'frltb')
[u.pic('w_grid', u.L * .08, u.L * .92, .14, y + 4.5, y + 6.6, u.L / 5) for u in F[:2]]; w.pic('sf_blk', .4, L - .4, .15, y, y + 2.8, max(1, round(L / 5))); awn(w, .2, L - .2, y + 2.7, 1.6, '#4a3a36', .5); w.box('paint', .1, L - .1, 0, .3, y + 3.25, y + 4.2, '#1f2022', 'frltb'); bd(w, 'soccer', L * .3, L * .85, y + 3.3, y + 4.15, .34); bd(w, 'jungw', L * .1, L * .5, y + 5.6, y + 6.3, .3); bd(w, 'jungd', L * .5, L * .97, y + 6.5, y + 8.2, .3)
# It's Me·신당현대부동산: 단층(파랑·노랑)
P_i = ((1080, 254), (1102, 237), (1122, 262), (1103, 278)); PART[0] = "IT's Me·신당현대부동산"; g = Polygon(D_(*P_i)); W_ = mass(g, 'tilew', gmin(g) - 1, gmin(g) + 3.6, 'groofc', .3); F = sorted(W_, key=lambda w: -(w.n @ SWD)); w = F[0]; L = w.L; y = gfr(w); w.box('paint', -.1, L * .6, 0, .7, y + 2.4, y + 3.9, '#2a4a9a', 'frltb'); w.box('paint', L * .6, L + .1, 0, .5, y + 2.4, y + 3.7, '#e8c02a', 'frltb'); bd(w, 'itsme', .2, L * .57, y + 2.5, y + 3.7, .74); bd(w, 'sdhd', L * .62, L - .1, y + 2.55, y + 3.5, .54); w.pic('sf_grey', .2, L * .58, .06, y, y + 2.4, 1); w.box('paint', L * .61, L, 0, .08, y, y + 2.4, '#e8c02a', 'frl'); w.pic('sf_wh', L * .65, L * .95, .1, y + .2, y + 2.2, .6); proj(w, 'sdhdv', L - .12, y + .3, 1.9, .5, '#f3f1ee')
# 뒷집들
for i, (P, nf, m) in enumerate((((1072, 132), (1096, 112), (1118, 162), (1092, 184)), 4, 'tilew') if 0 else q for q in ((((1076, 130), (1096, 113), (1118, 160), (1106, 184)), 4, 'tilew'), (((868, -32), (908, -34), (910, -12), (884, -10)), 3, 'redb'), (((986, 68), (1000, 66), (1034, 102), (1016, 124)), 3, 'greyb'), (((960, 14), (974, 6), (984, 36), (974, 52)), 2, 'brnb'), (((922, -30), (954, -30), (962, -8), (946, -18)), 2, 'tilew'), (((1115, 192), (1126, 187), (1141, 226), (1127, 233)), 3, 'brnb'))): bld('골목 집', P, nf, m, cap='#b5b0a6', ns=1.8)
[car(*D(x, y), a, c) for x, y, a, c in ((896, 76, 2.35, '#1d1f22'), (1026, 192, .8, None), (962, 142, .8, '#f1f2f2'))]
out('shops', 'Dasanro36Stores', D(990, 130))

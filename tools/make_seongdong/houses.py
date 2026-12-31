# 주택과 상가 (build.py가 이어서 돌린다): 지붕 모양·크기·색은 스카이뷰(houses.txt), 벽은 흔한 벽돌·타일 빌라. 특색 있는 가게와 모퉁이 건물은 아래 SP에서 따로 꾸민다
LN = unary_union([r_.line for r_ in TOWN + BIG + NAN] + [LineString(list(r[1].minimum_rotated_rectangle.exterior.coords)[:-1]) for r in REG if 0 and r[0] == 'drive'])
LANE = unary_union([r[1] for r in REG if r[0] in ('drive', 'lot')]); ROADA = unary_union([r_.buf(-r_.sw) for r_ in TOWN]); ALLH = unary_union([h['p'] for h in HS]); shapely.prepare(ALLH)
MAINR = unary_union([r_.line for r_ in (R_88, R_44W, R_44E, R_90, R_42, R_88N)])
rw = lambda w, s, o: (lambda q: (q[0] * S + OX, q[2] * S + OZ))(w.P(s, o, 0))
WIN = dict(redb='w_red', brnb='w_brn', dkbr='w_brn', bgtile='w_beige', beigew='w_beige', tilew='w_wht', white='w_wht', greyb='w_gry', gtile='w_gry', pinkt='w_pink', conc='w_conc', stoneb='w_beige', dkst='w_dark', obrick='w_red', wbrick='w_wht', cpanel='w_conc', tile='w_brn', grand='w_dark', gpan='w_gry', maroon='w_brn', pinkw='w_pink')
def front(W_):                                          # 길을 보는 벽부터: 앞 2m에 길·골목이 있고 넓은 순서
    def sc(w):
        p = Point(rw(w, w.L / 2, 1.2)); d = min(p.distance(ROADA), p.distance(LANE) + 1.5 if not LANE.is_empty else 99); return -d + min(w.L, 9) * .35 - (12 if ALLH.contains(p) else 0)
    return sorted((w for w in W_ if w.L > 1.6), key=sc, reverse=True) or W_
def house(h, m=None, f1=None, fh=2.85, r=None, win=True, par=None, nf=None, plain=False, cap=None, bw=None):
    r = r or random.Random(int(h['p'].centroid.x * 7 + h['p'].centroid.y * 13)); nf = nf or h['nf']; g = h['p']; rf = h['roof']; A = g.area / S / S
    m = m or (r.choice(['redb', 'redb', 'redb', 'brnb', 'brnb', 'bgtile', 'pinkt', 'tilew', 'greyb', 'gtile', 'dkbr']) if nf >= 4 else r.choice(['redb', 'redb', 'redb', 'brnb', 'brnb', 'bgtile', 'tilew', 'beigew', 'pinkt', 'conc']) if nf >= 2 else r.choice(['white', 'beigew', 'conc', 'redb']))
    W_ = ring(g)[0]; F = front(W_); w0 = F[0]; y = Y(float(gha(*rw(w0, w0.L / 2, .8))[0])); y0 = min(float(v) for v in gha(*np.array(g.exterior.coords).T)); y0 = min(Y(y0), y) - .8; f1 = f1 or (2.9 if nf < 4 else 3.1); H = f1 + fh * (nf - 1); lv = [0] + [f1 + fh * i for i in range(nf)]
    rect = len(ring(g)[1]) == 4 and g.area / g.minimum_rotated_rectangle.area > .93; pitched = rf in 'btr' or (nf <= 2 and rf in 'wk'); par = par if par is not None else 0 if pitched else .85
    mass(g, m, y0, y + H, dict(w='whroof', g='groof', c='groofc', b='blroof', k='slate', r='giwa', t='brroof')[rf], par, cap or r.choice(['#d8d5cc', '#c9c6bf', '#b9b4a8', '#8f5a48'] if m in ('redb', 'brnb') else ['#d8d5cc', '#c9c6bf']))
    if pitched:
        rm = dict(b=r.choice(['blroof2', 'blroof', 'blroof2']), t='brroof', r='giwa', w='corrg', k='slate')[rf]
        if rect and rf not in 'rt': P = ring(g)[1]; P = P if dist(P[0], P[1]) > dist(P[1], P[2]) else P[1:] + P[:1]; gable(rm, P, y + H, min(1.6, dist(P[1], P[2]) / S * .13), m, .3)
        else: hipr(rm, g, y + H, min(2.0, sqrt(A) * (.18 if rf in 'rt' else .1)), .35)
    if win:
        wt = bw or WIN.get(m, 'w_conc')
        for i, w in enumerate(W_):
            if w.L < 1.8: continue
            fr_ = w is w0; near_ = ALLH.contains(Point(rw(w, w.L / 2, 1.0)))
            if near_ and not fr_: continue
            n = max(1, int(w.L // (3.7 if fr_ else 4.6))); u = w.L / n; ww = min(2.3, u - .7)
            for f in range(nf):
                if f == 0 and (fr_ or (plain and w in F[:2])): continue
                for j in range(n):
                    if not fr_ and r.random() < .2: continue
                    k = (j + .5) * u; w.pic(wt, k - ww / 2, k + ww / 2, .05, y + lv[f] + .85, y + lv[f] + 2.2, 1)
            if m in ('redb', 'brnb', 'dkbr', 'pinkt', 'bgtile') and nf > 1 and (fr_ or r.random() < .5): [w.box('paint', 0, w.L, 0, .06, y + lv[f] - .13, y + lv[f] + .05, '#d6d1c5', 'ft') for f in range(1, nf + (par > 0))]
    if not pitched and A > 34:                          # 옥상: 계단실·물탱크·실외기
        c = g.representative_point(); a = -atan2(w0.u[1], w0.u[0]); f = Fr(c.x, c.y, a); k = min(1.5, sqrt(A) * .16); box3(m if r.random() < .5 else 'conc', f, -k, k * .8, -k, k * .7, y + H, y + H + 2.2, None, 'nsew'); box3('paint', f, -k - .1, k * .8 + .1, -k - .1, k * .7 + .1, y + H + 2.2, y + H + 2.35, '#c4c1b8', 'nsewt')
        q = f(k + 1.2, r.uniform(-1, 1), 0); pp = Point(q[0] * S + OX, q[2] * S + OZ); r.random() < .6 and g.buffer(-1.3).contains(pp) and cyl('paint', q[0], q[2], y + H, y + H + 1.35, .7, n=8, col=r.choice(['#3f7fc4', '#e0b23a', '#3f7fc4', '#d8d6ce']))
        for i in range(r.randint(0, 3)): q = f(-k - .8, -1.2 + i * 1.0, 0); g.buffer(-.8).contains(Point(q[0] * S + OX, q[2] * S + OZ)) and box3('paint', f.sub(-k - .8, -1.2 + i), -.4, .4, -.17, .17, y + H, y + H + .7, '#dfe1e1')
    return W_, F, y, H, lv, r
def door(w, s, y, r, col=None): w.box('paint', s - .62, s + .62, 0, .05, y - .1, y + 2.15, '#5d625f', 'frl'); w.box('paint', s - .5, s + .5, .05, .08, y, y + 2.05, col or r.choice(['#6a3a2a', '#3a4a4a', '#8a8f92', '#2f5a4a', '#7a7f82']), 'f'); w.box('paint', s - .8, s + .8, 0, .8, y + 2.3, y + 2.4, r.choice(['#7a8a8a', '#4a7a6a', '#8f5a48', '#b9bcbc']), 'frltb')
def deco(h, W_, F, y, H, lv, r):                        # 흔한 집 앞면: 문·계단창·발코니·셔터·작은 가게
    w = F[0]; L = w.L; nf = len(lv) - 1; main = Point(rw(w, L / 2, 1)).distance(MAINR) < 9; t = r.random()
    if L < 2.6: door(w, L / 2, y, r); return
    if nf >= 4 and t < .3:                               # 필로티 주차장
        w.box('garaged', .5, L - 1.9, 0, .04, y - .3, y + 2.5, None, 'f'); [w.box('paint', s - .22, s + .22, 0, .3, y - .6, y + 2.6, '#cfccc4', 'frl') for s in np.linspace(.4, L - 1.9, max(2, int(L // 4)))]; door(w, L - 1.0, y, r)
    elif main and t < .62 and nf >= 2:
        k = L * (1 if L < 6 else .74); w.pic(r.choice(['sf_grey', 'sf_wh', 'sf_wood', 'sf_blk', 'shutter', 'sf_blu']), .25, k - .25, .06, y, y + 2.3, max(1, round(k / 4))); s_ = 'g%d' % r.randint(1, 10); bd(w, s_, .3, min(k - .3, 5.2), y + 2.36, y + 3.0, .2, True, '#e2e2de'); r.random() < .5 and awn(w, .2, k - .2, y + 2.1, .9, r.choice(['#3f6a4a', '#a8323a', '#2f5fa0', '#8a8f92', '#d8c89a']), .25); k < L - 1.4 and door(w, (k + L) / 2, y, r)
    else:
        s = L * r.choice([.2, .5, .8]) if L > 5 else L * .3; s = min(max(s, .9), L - .9); door(w, s, y, r); [w.pic('w_dark', s - .5, s + .5, .05, y + lv[f] - .5, y + lv[f] + .7, .3) for f in range(1, nf)]
        for a, b_ in ((.3, s - 1.0), (s + 1.0, L - .3)):
            if b_ - a > 1.5: (w.pic('shutter', a, min(b_, a + 3), .05, y, y + 2.2, 3) if r.random() < .22 else w.pic(WIN.get('redb'), (a + b_) / 2 - min(1.1, (b_ - a) / 2), (a + b_) / 2 + min(1.1, (b_ - a) / 2), .05, y + .9, y + 2.1, 1) if 0 else w.pic('w_conc', (a + b_) / 2 - min(1.0, (b_ - a) / 2), (a + b_) / 2 + min(1.0, (b_ - a) / 2), .05, y + .9, y + 2.1, 1))
    if nf >= 2 and L > 5 and r.random() < .38:           # 발코니(난간벽)
        a, b_ = (L * .45, L - .3) if r.random() < .5 else (.3, L * .55)
        for f in range(1, nf): w.box('paint', a, b_, 0, .85, y + lv[f] - .12, y + lv[f], '#cfcbc0', 'frltb'); fence([rw(w, a, .82), rw(w, b_, .82)], 'rail', .95, None, [(y + lv[f]) * S] * 2); w.pic('wina', a + .2, b_ - .2, .07, y + lv[f] + .05, y + lv[f] + 2.2, max(1, round((b_ - a) / 3)))
    if r.random() < .4 and nf > 1: s = r.uniform(.6, L - .6); f = r.randint(1, nf - 1); w.box('paint', s - .4, s + .4, .06, .4, y + lv[f] + .1, y + lv[f] + .7, '#dfe1e1', 'frltb')
def strips(w, y, L, col, hs): [w.box('paint', 0, L, 0, .08, y + h, y + h + .22, col, 'ftb') for h in hs]
def shopf(w, m, k, col=None, s0=.2, s1=None, y=0, h=2.5, bh=.75, aw=True):      # 가게 앞: 유리문 + 간판 + 천막
    s1 = w.L - .2 if s1 is None else s1; w.pic(m, s0, s1, .19, y, y + h - .1, max(1, round((s1 - s0) / 4.5))); col and aw and awn(w, s0 - .1, s1 + .1, y + h - .1, 1.1, col, .3); k and bd(w, k, s0, s1, y + h + .12, y + h + .12 + bh, .24)
fcl = lambda F, u, v, f=FS: max(F, key=lambda w: (w.n @ (lambda d: d / np.hypot(*d))(np.array(D(*f(u, v))) - D(*f(0, 0)))) + min(w.L, 8) * .02)      # (u,v) 방향을 보는 벽
def sp(nm):
    def deco_(fn): SP[nm] = fn; return fn
    return deco_
SP = {}
E_, W9_, N_, S_ = (1, 0), (-1, 0), (0, -1), (0, 1)
@sp('hana')
def _(h): pass
@sp('star')
def _(h):      # STAR TOWER: 베이지 15층, 가운데 유리 세로띠, 아래는 병원·약국 간판
    W_, F, y, H, lv, r = house(h, 'gold', 4.4, 3.2, win=False, cap='#cfc4ae')
    for w in W_:
        if w.L > 6: [band(w, 'w_grid', .5, w.L * .4, y + lv[f] + .8, y + lv[f] + 2.4, .05) or band(w, 'w_grid', w.L * .6, w.L - .5, y + lv[f] + .8, y + lv[f] + 2.4, .05) for f in range(2, 15)]; w.pic('cwg', w.L * .43, w.L * .57, .1, y + 4, y + H, 1) if 0 else band(w, 'nglass', w.L * .43, w.L * .57, y + 4, y + H, .1)
    n = fcl(W_, *N_, FA); shopf(n, 'sf_grey', None, y=y, h=3.4); bd(n, 'st3', .5, n.L * .3, y + 3.5, y + 4.6, .3); bd(n, 'st1', n.L * .33, n.L * .62, y + 5.0, y + 6.3, .3); bd(n, 'st2', n.L * .66, n.L * .95, y + 5.0, y + 6.3, .3); tx_(n, 'star', n.L * .3, y + H - 1.2, 1.6); s = fcl(W_, .8, .7, FA); tx_(s, 'star', s.L * .5, y + H - 1.2, 1.4)
@sp('brick')
def _(h):
    W_, F, y, H, lv, r = house(h, 'redb', 3.8, 3.3, cap='#5a3a30', bw='w_dark'); n = fcl(W_, *N_, FA); shopf(n, 'sf_blk', None, y=y, h=3); tx_(n, 'brick', n.L * .5, y + 3.2, .95); e = fcl(W_, *E_, FA); tx_(e, 'brick', e.L * .4, y + 3.2, .95); shopf(e, 'sf_blk', None, y=y, h=2.8, s0=e.L * .5); sw_ = fcl(W_, -.6, .8, FA); [sw_.box('paint', 0, sw_.L, 0, .06, y - .3, y + H + .5, '#3f6a9a', 'f')]
@sp('jumin')
def _(h):      # 신당5동 주민센터: 흰 콘크리트 격자 5층, 옥상정원
    W_, F, y, H, lv, r = house(h, 'whroof', 3.8, 3.4, win=False, cap='#f0efea', par=1.0)
    for w in W_:
        if w.L < 2.5: continue
        n = max(1, round(w.L / 3.4)); band(w, 'nglass', .2, w.L - .2, y + .5, y + H - .2, .04); [w.box('paint', w.L * i / n - .16, w.L * i / n + .16, 0, .45, y - .4, y + H + .9, '#eeede8', 'frl') for i in range(n + 1)]; [w.box('paint', 0, w.L, 0, .4, y + lv[f] - .3, y + lv[f] + .25, '#eeede8', 'ftb') for f in range(1, 6)]
    flat_('grass', h['p'].buffer(-1.4 * S), y + H + .06); [blob(X(p.x), y + H + .5, Z(p.y), 1.0, .7, 1.0, r.choice(['#5f8a3c', '#6d9a43'])) for i in range(8) for p in [h['p'].buffer(-2.4 * S).exterior.interpolate(i / 8, normalized=True)]]; w = fcl(W_, *S_, FA); tx_(w, 'jumin', w.L / 2, y + 3.4, .8, .5); w = fcl(W_, *N_, FA); tx_(w, 'jumin', w.L / 2, y + 3.4, .8, .5)
@sp('super')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', plain=True); [(shopf(w, 'sf_wood', None, '#2f8a5a', y=y, h=2.4)) for w in W_ if w.L > 3]; w = fcl(W_, -.3, 1, FA); bd(w, 'super', .2, w.L - .2, y + 2.65, y + 3.5, .3)
@sp('ppopgi')
def _(h):
    W_, F, y, H, lv, r = house(h, 'cpanel', 3.3, 3.0, win=False); [(band(w, 'nglass', .4, w.L - .4, y + lv[f] + .8, y + lv[f] + 2.3, .05), w.box('paint', 0, w.L, 0, .06, y + lv[f] + .5, y + lv[f] + .72, '#2f6fd0', 'f')) for w in W_ if w.L > 3 for f in (1, 2, 3)]; w = fcl(W_, *S_, FA); shopf(w, 'sf_blu', 'ppopgi', None, y=y, s0=w.L * .4)
@sp('arista')
def _(h):      # ARISTA 12층: 흰 벽 + 파란 세로창, 아래 두 층 검은 돌, 모퉁이 카페
    W_, F, y, H, lv, r = house(h, 'whroof', 4.2, 3.2, win=False, cap='#e9e9e6')
    for w in W_:
        if w.L < 3: continue
        w.box('bkst', -.05, w.L + .05, 0, .15, y - 1, y + 7.2, None, 'frltb'); band(w, 'nglassd', .5, w.L - .5, y + 4.6, y + 6.8, .2); n = max(1, round(w.L / 3.4)); [w.pic('cwg', w.L * (i + .5) / n - .7, w.L * (i + .5) / n + .7, .05, y + 7.6, y + H - .3, .25) for i in range(n)]; [w.box('paint', 0, w.L, 0, .08, y + lv[f] - .1, y + lv[f] + .1, '#dededa', 'f') for f in range(3, 12)]
    n = fcl(W_, *N_, FN); w = fcl(W_, *W9_, FN); [shopf(q, 'sf_blk', 'cafe', None, y=y, h=3.0, s1=q.L * (.6 if q is n else .96)) for q in (n, w)]; tx_(n, 'arista', n.L * .5, y + H - 1.4, 1.2, .14); tx_(w, 'arista', w.L * .5, y + H - 1.4, 1.2, .14)
@sp('bokji')
def _(h):      # 중구종합복지센터 12층 회색 화강석, 가로 띠창
    W_, F, y, H, lv, r = house(h, 'granr', 4.4, 3.4, win=False, cap='#c9c8c2')
    for w in W_: w.L > 5 and [band(w, 'nglassd', 1.0, w.L - 1.0, y + lv[f] + .9, y + lv[f] + 2.3, .05) for f in range(1, 12)]
    n = fcl(W_, *N_, FN); n = max((w for w in W_ if w.n @ n.n > .9), key=lambda w: w.L); shopf(n, 'sf_grey', None, y=y, h=3.6, s0=n.L * .3, s1=n.L * .7); n.box('granr', n.L * .28, n.L * .72, 0, 3.0, y + 3.7, y + 4.4, None, 'frltb'); tx_(n, 'bokji', n.L * .5, y + H - 1.9, 1.6, .14); e = fcl(W_, *E_, FN); e = max((w for w in W_ if w.n @ e.n > .9), key=lambda w: w.L); e.sg('bokjiv', e.L * .5 - .9, e.L * .5 + .9, .14, y + H - 14.5, y + H - 2.5)
    f = Fr(*D(*FN(211, -112)), -radians(12)); g_ = YG(*D(*FN(211, -112)))      # 초록 둥근 천막 주차장 입구
    for a, b_ in zip(np.linspace(0, pi, 9), np.linspace(0, pi, 9)[1:]): q = [f(-3.6, -2.6 * cos(a), g_ + 2.2 + 1.3 * sin(a)), f(3.6, -2.6 * cos(a), g_ + 2.2 + 1.3 * sin(a)), f(3.6, -2.6 * cos(b_), g_ + 2.2 + 1.3 * sin(b_)), f(-3.6, -2.6 * cos(b_), g_ + 2.2 + 1.3 * sin(b_))]; quad('paint', *q, None, '#2f7a5a'); quad('paint', *q[::-1], None, '#3f8a68')
    [cyl('paint', *(lambda v: (v[0], v[2]))(f(a, b_, 0)), g_ - .2, g_ + 2.2, .08, n=6, col='#2f7a5a') for a in (-3.5, 3.5) for b_ in (-2.5, 2.5)]
@sp('arbre')
def _(h):      # 신당 아르브 18층: 아래 7층 회색(1~2층 주황 문틀), 위는 물러난 흰 탑
    W_, F, y, H, lv, r = house(h, 'cpanel', 4.6, 3.3, nf=7, win=False, cap='#b9bbbb')
    for w in W_:
        if w.L < 3: continue
        [band(w, 'nglassd', .6, w.L - .6, y + lv[f] + .8, y + lv[f] + 2.5, .05) for f in range(3, 7)]; k = max(1, round(w.L / 5.5)); [(w.box('paint', w.L * i / k + .25, w.L * (i + 1) / k - .25, 0, .3, y - .4, y + 7.4, '#d87a2e', 'frltb'), w.pic('sf_blk', w.L * i / k + .6, w.L * (i + 1) / k - .6, .33, y, y + 3.2, 1), w.pic('w_grid', w.L * i / k + .6, w.L * (i + 1) / k - .6, .33, y + 4.4, y + 7.0, 1)) for i in range(k)]; w.box('terral', 0, w.L, 0, .2, y + lv[2] + .5, y + lv[2] + 2.9, None, 'f')
    g = U_(FN, (262, -100), (312, -100), (346, -76), (322, -65), (265, -68)); H2 = lv[7] + 3.1 * 11; W2 = mass(g, 'whroof', y + lv[7], y + H2, 'groof', 1.0, '#eceeee')
    for w in W2: w.L > 5 and ([band(w, 'nglassd', .8, w.L * .45, y + lv[7] + .7 + 3.1 * i, y + lv[7] + 2.4 + 3.1 * i, .05) or band(w, 'nglassd', w.L * .55, w.L - .8, y + lv[7] + .7 + 3.1 * i, y + lv[7] + 2.4 + 3.1 * i, .05) for i in range(11)], w.box('paint', w.L * .47, w.L * .53, 0, .04, y + lv[7], y + H2, '#7d868c', 'f'))
    e = fcl(W_, .6, -.7, FN); bd(e, 'okp', .6, min(6, e.L - .5), y + 3.3, y + 4.2, .4); n = fcl(W_, *N_, FN); bd(n, 'sung', n.L * .1, n.L * .35, y + 3.3, y + 4.2, .4); tx_(n, 'arbre', n.L * .5, y + lv[7] - .9, 1.1, .14); w = max(W2, key=lambda w: w.n @ np.array((.8, -.5))); tx_(w, 'arbre', w.L * .5, y + H2 - 1.5, 1.4, .1)
@sp('glass')
def _(h):      # 둥근 모서리 유리 건물 5층
    W_, F, y, H, lv, r = house(h, 'gpan', 3.8, 3.4, win=False, cap='#eceeee')
    for w in W_: w.L > 1 and (w.n @ np.array((-.97, .2)) > -.2) and (band(w, 'cwg', .1, w.L - .1, y + .2, y + H - .3, .06, max(.3, w.L / 5.6)), [w.box('paint', 0, w.L, 0, .12, y + lv[f] - .15, y + lv[f] + .1, '#eceeee', 'ftb') for f in range(1, 6)])
@sp('barber')
def _(h): W_, F, y, H, lv, r = house(h, 'greyb'); w = fcl(W_, *S_, FN); shopf(w, 'sf_grey', 'barber', None, y=y, s1=w.L * .7); p = w.P(w.L * .74, .35, 0); [cyl('paint', p[0], p[2], y + 1.0 + i * .3, y + 1.3 + i * .3, .14, n=8, col=['#d8433a', '#f2f2f0', '#2f56a4'][i % 3]) for i in range(5)]; door(w, w.L - .9, y, r)
@sp('redhouse')
def _(h): h = dict(h, roof='r'); W_, F, y, H, lv, r = house(h, 'redb', plain=True); w = fcl(W_, *S_, FN); door(w, w.L * .5, y, r); w.pic('w_red', w.L * .1, w.L * .3, .05, y + .8, y + 2.1)
@sp('metal')
def _(h): W_, F, y, H, lv, r = house(h, 'redb'); w = fcl(W_, *S_, FN); shopf(w, 'shutter', 'metal', None, y=y)
@sp('jeonghak')
def _(h): W_, F, y, H, lv, r = house(h, 'greyb'); w = fcl(W_, *S_, FN); w.box('dkst', 0, w.L, 0, .1, y - .8, y + 3.0, None, 'frlt'); shopf(w, 'sf_blk', None, '#2f7fd0', y=y); bd(w, 'jh', .3, w.L - .3, y + 3.0, y + 5.0, .3)
@sp('purple')
def _(h): W_, F, y, H, lv, r = house(h, 'ctile', nf=4, cap='#8a7a9a', bw='w_dark'); w = fcl(W_, *S_, FN); w.box('maroon', 0, w.L, 0, .06, y - .6, y + 2.9, None, 'f'); w.pic('shutter', .3, w.L - .3, .1, y, y + 2.4, 4)
@sp('gop')
def _(h):      # 곱당: 분홍갈색 4층, 둥근 모서리, 아래 검은 타일
    W_, F, y, H, lv, r = house(h, 'pinkt', 3.6, 3.1, cap='#a88478', bw='w_dark'); [w.box('bkst', 0, w.L, 0, .12, y - 1, y + 3.4, None, 'ft') for w in W_ if w.L > 1]; w = fcl(W_, .8, -.55, FN); shopf(w, 'sf_blk', 'gop', None, y=y, h=2.6); proj(w, 'gopv', w.L * .85, y + 4.2, 2.6, .2, '#1c1c1e')
@sp('toktalk')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', plain=True); w = fcl(W_, -.6, -.7, FA); w.box('paint', 0, w.L, 0, .1, y - .6, y + 2.9, '#1f4434', 'frlt'); shopf(w, 'sf_wood', 'tok', None, y=y, h=2.3, bh=.55); bd(w, 'dsa', w.L * .1, w.L * .6, y + 3.4, y + 4.1, .3)
@sp('flower')
def _(h):
    W_, F, y, H, lv, r = house(h, 'tile', cap='#5a3a30', bw='w_wht')
    for w in (fcl(W_, *N_, FA), fcl(W_, *E_, FA)): shopf(w, 'sf_wh', 'flower', '#e79ab4', y=y)
    w = fcl(W_, *N_, FA)
    for i in range(12): p = w.P(.5 + i * min(1, w.L / 13), 1.2 + (i % 2) * .5, 0); cyl('paint', p[0], p[2], y - .2, y + .3, .2, n=6, col='#8a5a44'); blob(p[0], y + .6, p[2], .34, .3, .34, r.choice(['#c94f8f', '#5f8a3c', '#e8e4ea', '#d8b02c', '#c8323a']))
@sp('mapo')
def _(h):
    W_, F, y, H, lv, r = house(h, 'conc'); w = fcl(W_, *W9_, FC); shopf(w, 'sf_red', None, y=y, h=2.6); w.box('paint', 0, w.L, 0, .3, y + 2.65, y + 4.3, '#c8282a', 'frltb'); bd(w, 'mapo', w.L * .1, w.L * .9, y + 2.7, y + 4.25, .34); bd(w, 'jubang', .4, w.L * .45, y + 4.6, y + 5.4, .25); bd(w, 'podo', w.L * .5, w.L - .4, y + 4.6, y + 5.4, .25); s = fcl(W_, *S_, FC); shopf(s, 'sf_red', 'mapo', None, y=y, h=2.6, bh=1.2)
@sp('majak')
def _(h): W_, F, y, H, lv, r = house(h, 'stoneb', 3.6, 3.1, win=False); [band(w, 'nglass', .5, w.L - .5, y + lv[f] + .6, y + lv[f] + 2.6, .05) for w in W_ if w.L > 4 for f in range(1, 5) if not ALLH.contains(Point(rw(w, w.L / 2, 1)))]; w = fcl(W_, *W9_, FC); shopf(w, 'sf_wood', None, '#6a3a8a', y=y, h=2.7); bd(w, 'majak', .3, w.L - .3, y + 3.0, y + 4.7, .3); n = fcl(W_, *N_, FC); shopf(n, 'sf_wood', 'nanum', None, y=y, s1=n.L * .45, h=2.7)
@sp('gama')
def _(h): W_, F, y, H, lv, r = house(h, 'maroon', cap='#4a2a24', bw='w_wht'); [(shopf(w, 'sf_wh', 'gama', '#3f7fc4', y=y)) for w in (fcl(W_, *W9_, FC), fcl(W_, *S_, FC))]
@sp('bok')
def _(h): h = dict(h, roof='b'); W_, F, y, H, lv, r = house(h, 'beigew', 3.2, plain=True); w = fcl(W_, *N_, FC); shopf(w, 'sf_grey', 'bok', '#7a2f5a', y=y, s1=min(w.L * .3, 7)); bd(w, 'majae', w.L * .36, w.L * .58, y + 2.5, y + 3.2, .25); shopf(w, 'sf_wood', None, None, w.L * .34, w.L * .6, y=y); shopf(w, 'sf_red', 'donio', '#f0c12a', w.L * .64, w.L * .96, y=y)
@sp('red4')
def _(h): deco(h, *house(h, 'redb'))
@sp('redtile')
def _(h): W_, F, y, H, lv, r = house(h, 'tile', cap='#c8402e'); [shopf(w, 'sf_grey', None, '#8a8f92', y=y) for w in (fcl(W_, *E_, FC),)]
@sp('white3')
def _(h): W_, F, y, H, lv, r = house(h, 'tilew'); w = fcl(W_, *E_, FC); shopf(w, 'sf_wh', 'g8', '#d8c89a', y=y)
@sp('yahak')
def _(h):      # 신당야학(2층 자주 유리) + 도도헤어염색(노란 둥근 천막), 분홍 벽
    W_, F, y, H, lv, r = house(h, 'pinkw', 3.2, 3.2, win=False, par=.9, cap='#c98a9a')
    for w in (fcl(W_, *E_, FC), fcl(W_, .7, .7, FC), fcl(W_, *S_, FC)): w.box('paint', .15, w.L - .15, 0, .06, y + 3.5, y + 6.0, '#7a2f5a', 'f'); band(w, 'nglassd', .3, w.L - .3, y + 3.7, y + 5.8, .09); shopf(w, 'sf_wh', None, '#f2c62e', y=y)
    w = fcl(W_, *E_, FC); bd(w, 'sin', w.L * .1, w.L * .7, y + 4.0, y + 5.4, .2); bd(w, 'dodo', w.L * .1, w.L * .7, y + 2.75, y + 3.4, .3)
@sp('yuksik')
def _(h): W_, F, y, H, lv, r = house(h, 'brnb', cap='#5a3a30'); w = fcl(W_, *E_, FC); shopf(w, 'sf_blk', 'yuk', None, y=y); w = fcl(W_, *N_, FC); shopf(w, 'sf_blk', 'yuk', None, y=y, s0=w.L * .4); proj(w, 'yuj', .4, y + 3.4, 2.6)
@sp('sandol')
def _(h):      # 산돌교회: 검은 판 5층, 흰 십자가
    W_, F, y, H, lv, r = house(h, 'dpan', 3.8, 3.2, cap='#2f3336', bw='w_dark'); w = fcl(W_, *S_, FC); shopf(w, 'sf_grey', None, y=y, h=2.8); proj(w, 'sand', .6, y + 4.4, 3.8, .2, '#26282b'); p = w.P(w.L * .75, -.8, 0); box3('paint', Fr(p[0] * S + OX, p[2] * S + OZ, 0), -.1, .1, -.1, .1, y + H, y + H + 4.2, '#f4f4f0', 'nsewt'); f = Fr(p[0] * S + OX, p[2] * S + OZ, -atan2(w.u[1], w.u[0])); box3('paint', f, -.95, .95, -.1, .1, y + H + 2.7, y + H + 2.95, '#f4f4f0', 'nsewtb')
@sp('labri')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', cap='#5a3a30', bw='w_dark'); [(shopf(w, 'sf_wood', 'labri', '#2f6fc0', y=y, s1=min(w.L - .2, 7))) for w in (fcl(W_, *E_, FC), fcl(W_, *S_, FC))]; w = fcl(W_, *E_, FC); proj(w, 'word', w.L * .85, y + 4.2, .7, .1)
@sp('somang')
def _(h):
    W_, F, y, H, lv, r = house(h, 'bgtile', cap='#b9a88a')
    for w in W_:
        if w.L > 2.4 and not ALLH.contains(Point(rw(w, w.L / 2, 1))): w.box('paint', 0, w.L, 0, .2, y + 2.5, y + 3.4, '#f4d03a', 'frltb'); shopf(w, 'sf_wh', None, '#c8402e', y=y, h=2.4)
    for w in (fcl(W_, *W9_, FC), fcl(W_, -.6, .8, FC)): w.L > 2.6 and bd(w, 'somang', .2, w.L - .2, y + 2.55, y + 3.35, .26)
@sp('kimchi')
def _(h): W_, F, y, H, lv, r = house(h, 'beigew', 3.0, plain=True); w = fcl(W_, *S_, FC); shopf(w, 'sf_red', 'kimchi', '#c8322c', y=y, h=2.2, bh=.6)
@sp('church')
def _(h):      # 유리 커튼월 + 흰 타공판 5층, 1층 필로티
    W_, F, y, H, lv, r = house(h, 'whroof', 3.8, 3.4, win=False, cap='#eceeee'); [(band(w, 'cwg', w.L * .05, w.L * .62, y + 3.9, y + H - .4, .07, w.L * .57 / 5.6), w.pic('garaged', .6, w.L * .55, .05, y, y + 3.1), w.box('bkst', w.L * .62, w.L - .1, 0, .1, y - .8, y + 3.4, None, 'frlt'), [w.box('paint', w.L * .66 + i * 1.3, w.L * .66 + i * 1.3 + .4, 0, .04, y + 4.4, y + H - .8, '#c9cdd0', 'f') for i in range(int(w.L * .3 / 1.3))]) for w in W_ if w.L > 8]
    n = fcl(W_, *N_, FW); tx_(n, 'church', n.L * .82, y + 3.95, .8); w = fcl(W_, *W9_, FW); n.box('cwg', n.L * .2, n.L * .4, 0, 1.6, y + 4.0, y + 7.4, None, 'frltb'); p = n.P(n.L * .85, -1, 0); f = Fr(p[0] * S + OX, p[2] * S + OZ, -atan2(n.u[1], n.u[0])); box3('paint', f, -.1, .1, -.1, .1, y + H, y + H + 4.0, '#c8402e', 'nsewt'); box3('paint', f, -.9, .9, -.1, .1, y + H + 2.6, y + H + 2.85, '#c8402e', 'nsewtb')
@sp('stay')
def _(h): W_, F, y, H, lv, r = house(h, 'bgtile'); w = fcl(W_, *S_, FW); shopf(w, 'sf_grey', 'stay', None, y=y, s1=w.L * .55); door(w, w.L * .8, y, r)
@sp('bike')
def _(h): W_, F, y, H, lv, r = house(h, 'tilew', plain=True); w = fcl(W_, *W9_, FG); shopf(w, 'sf_grey', 'bike', '#4a9a8a', y=y)
@sp('br27')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', cap='#5a3a30'); [w.pic('shutter', .5, w.L - .5, .06, y, y + 2.5, 5) for w in (fcl(W_, *W9_, FG), fcl(W_, .3, -1, FG))]
@sp('chujin')
def _(h): W_, F, y, H, lv, r = house(h, 'gtile'); [(shopf(w, 'sf_blu', 'chu', '#2f6fc0', y=y, bh=1.2)) for w in (fcl(W_, *E_, FW), fcl(W_, *N_, FW))]
@sp('red5')
def _(h): deco(h, *house(h, 'tile', nf=5))
@sp('redv')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', cap='#8a3a2e'); deco(h, W_, F, y, H, lv, r)
@sp('hipbig')
def _(h): W_, F, y, H, lv, r = house(h, 'brnb', plain=True); deco(h, W_, F, y, H, lv, r)
@sp('roofg')
def _(h): W_, F, y, H, lv, r = house(h, 'tilew'); deco(h, W_, F, y, H, lv, r); [blob(X(p.x), y + H + .5, Z(p.y), .8, .6, .8, '#5f8a3c') for i in range(6) for p in [h['p'].buffer(-2).exterior.interpolate(i / 6, normalized=True)]]
@sp('cu')
def _(h):      # CU: 붉은갈색 벽돌 3층, 보라·연두 간판띠, 검은 천막
    W_, F, y, H, lv, r = house(h, 'dkbr', 3.3, 3.0, cap='#4a3028', bw='w_wht')
    for w in (fcl(W_, *W9_, FE), fcl(W_, -.7, -.7, FE), fcl(W_, *N_, FE)): w.pic('sf_pur', .15, w.L - .15, .08, y, y + 2.5, max(1, round(w.L / 4))); w.box('paint', 0, w.L, 0, .3, y + 2.6, y + 3.35, '#5f2a8a', 'frltb'); w.box('paint', 0, w.L, .3, .32, y + 2.6, y + 2.72, '#9ac83a', 'f'); w.L > 3 and bd(w, 'cu', w.L / 2 - 1.7, w.L / 2 + 1.7, y + 2.72, y + 3.3, .33, True, '#5f2a8a')
@sp('band4')
def _(h): W_, F, y, H, lv, r = house(h, 'cpanel', win=False); w = fcl(W_, *N_, FE); [(w.box('paint', .2, w.L * .74, 0, .05, y + lv[f] + .55, y + lv[f] + 2.45, '#7a2f4a', 'f'), band(w, 'nglassd', .4, w.L * .72, y + lv[f] + .75, y + lv[f] + 2.2, .08)) for f in (1, 2, 3)]; band(w, 'nglass', w.L * .78, w.L * .94, y + .1, y + H, .08); shopf(w, 'sf_grey', None, y=y, s1=w.L * .72); s = fcl(W_, *S_, FE); [s.pic('w_conc', s.L * t - 1.1, s.L * t + 1.1, .05, y + lv[f] + .8, y + lv[f] + 2.1) for t in (.2, .5, .8) for f in (1, 2, 3)]
@sp('ruby')
def _(h): W_, F, y, H, lv, r = house(h, 'cpanel', cap='#c9c8c2'); w = fcl(W_, *N_, FE); w.pic('garaged', .4, w.L * .6, .05, y, y + 2.6); shopf(w, 'sf_wood', 'jade', None, y=y, s0=w.L * .63, bh=.6); flat_('grass', h['p'].buffer(-3), y + H + .05)
@sp('yeonu')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', cap='#8a3a2e'); w = fcl(W_, *N_, FE); door(w, w.L * .5, y, r, '#3a4a4a'); awn(w, w.L * .5 - 1.3, w.L * .5 + 1.3, y + 2.4, 1.2, '#2f8a5a', .5); tx_(w, 'yeon', w.L * .5, y + 3.2, .6); [w.pic('w_red', w.L * t - 1.1, w.L * t + 1.1, .05, y + .8, y + 2.1) for t in (.17, .83)]
@sp('aq')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', cap='#d8d5cc'); w = fcl(W_, *E_, FE); shopf(w, 'sf_grey', 'jongju', None, y=y); tx_(w, 'aq', w.L * .5, y + H - .3, .8); n = fcl(W_, *N_, FE); shopf(n, 'sf_grey', 'jongju', None, y=y)
@sp('daemyung')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', plain=True); w = fcl(W_, *E_, FS); w.box('paint', 0, w.L, 0, .06, y - .6, y + 2.9, '#f1f1ee', 'f'); shopf(w, 'sf_blu', 'daem', None, y=y, s1=w.L * .5, h=2.3, bh=.6); shopf(w, 'sf_wh', 'swi', None, y=y, s0=w.L * .54, h=2.3, bh=.6)
@sp('gk')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', cap='#5a3a30'); w = fcl(W_, .6, .8, FS); shopf(w, 'sf_wood', 'gk', '#5a3a26', y=y); e = fcl(W_, *E_, FS); shopf(e, 'sf_wood', 'gk', None, y=y)
n_ = {}
for grp, nm, ttl, c9 in (('north', 'NorthStores', '퇴계로 상가', FN(180, -60)), ('west', 'WestHomes', '신당동 주택가 서쪽', FC(200, -160)), ('south', 'SouthHomes', '신당동 주택가 남쪽', FF(150, 120)), ('east', 'EastHomes', '신당동 주택가 동쪽', FE(280, 60))):
    for h in HS:
        if (h['g'] if h['g'] != 'sin' else 'east') != grp: continue
        PART[0] = ttl if not h['nm'] else {'mapo': '마포갈비', 'majak': '마작골', 'cu': 'CU 네거리', 'yahak': '신당야학', 'arbre': '신당 아르브', 'star': 'STAR TOWER'}.get(h['nm'], ttl)
        if h['nm'] in SP: SP[h['nm']](h)
        else: deco(h, *house(h))
    out(grp, nm, D(*c9))

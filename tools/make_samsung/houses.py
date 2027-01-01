# 주택과 상가 (build.py가 이어서 돌린다): 지붕 모양·크기·색은 스카이뷰(houses.txt), 벽은 흔한 벽돌·타일 빌라. 특색 있는 가게와 모퉁이 건물은 아래 SP에서 따로 꾸민다
LN = unary_union([r_.line for r_ in TOWN + BIG] + [LineString(list(r[1].minimum_rotated_rectangle.exterior.coords)[:-1]) for r in REG if 0 and r[0] == 'drive'])
LANE = unary_union([r[1] for r in REG if r[0] in ('drive', 'lot')]); ROADA = unary_union([r_.buf(-r_.sw) for r_ in TOWN + BIG]); ALLH = unary_union([h['p'] for h in HS]); shapely.prepare(ALLH)
NG = sum('g%d' % i in btex.b.SIGNS for i in range(1, 20)); MAINR = unary_union([r_.line for r_ in (R_G, R_D, R_DW, R_G2)])
rw = lambda w, s, o: (lambda q: (q[0] * S + OX, q[2] * S + OZ))(w.P(s, o, 0))
WIN = dict(redb='w_red', brnb='w_brn', dkbr='w_brn', bgtile='w_beige', beigew='w_beige', tilew='w_wht', white='w_wht', greyb='w_gry', gtile='w_gry', pinkt='w_pink', conc='w_conc', stoneb='w_beige', dkst='w_dark', obrick='w_red', wbrick='w_wht', cpanel='w_conc', tile='w_brn', grand='w_dark', gpan='w_gry', maroon='w_brn', pinkw='w_pink')
def front(W_):                                          # 길을 보는 벽부터: 앞 2m에 길·골목이 있고 넓은 순서
    def sc(w):
        p = Point(rw(w, w.L / 2, 1.2)); d = min(p.distance(ROADA), p.distance(LANE) + 1.5 if not LANE.is_empty else 99); return -d + min(w.L, 9) * .35 - (12 if ALLH.contains(p) else 0)
    return sorted((w for w in W_ if w.L > 1.6), key=sc, reverse=True) or W_
def street_y(h, W_, w0):                               # 1층 바닥: 큰길 쪽 앞면 땅의 높은 쪽(간판이 비탈에 묻히지 않게)
    V = [w for w in W_ if w.L > 2 and ((h['g'] == 'geumho' and w.n[0] < -.6) or (h['g'] == 'south' and w.n[1] > .6))] or [w0]; return Y(max(float(gha(*rw(w, w.L * t, .8))[0]) for w in V for t in (.08, .5, .92))) - .05
def house(h, m=None, f1=None, fh=2.85, r=None, win=True, par=None, nf=None, plain=False, cap=None, bw=None):
    r = r or random.Random(int(h['p'].centroid.x * 7 + h['p'].centroid.y * 13)); nf = nf or h['nf']; g = h['p']; rf = h['roof']; A = g.area / S / S
    m = m or (r.choice(['redb', 'redb', 'redb', 'brnb', 'brnb', 'bgtile', 'pinkt', 'tilew', 'greyb', 'gtile', 'dkbr']) if nf >= 4 else r.choice(['redb', 'redb', 'redb', 'brnb', 'brnb', 'bgtile', 'tilew', 'beigew', 'pinkt', 'conc']) if nf >= 2 else r.choice(['white', 'beigew', 'conc', 'redb']))
    W_ = ring(g)[0]; F = front(W_); w0 = F[0]; y = street_y(h, W_, w0); y0 = min(float(v) for v in gha(*np.array(g.exterior.coords).T)); y0 = min(Y(y0), y) - .8; f1 = f1 or (2.9 if nf < 4 else 3.1); H = f1 + fh * (nf - 1); lv = [0] + [f1 + fh * i for i in range(nf)]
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
        k = L * (1 if L < 6 else .74); w.pic(r.choice(['sf_grey', 'sf_wh', 'sf_wood', 'sf_blk', 'shutter', 'sf_blu']), .25, k - .25, .06, y, y + 2.3, max(1, round(k / 4))); s_ = 'g%d' % r.randint(1, NG); bd(w, s_, .3, min(k - .3, 5.2), y + 2.36, y + 3.0, .2, True, '#e2e2de'); r.random() < .5 and awn(w, .2, k - .2, y + 2.1, .9, r.choice(['#3f6a4a', '#a8323a', '#2f5fa0', '#8a8f92', '#d8c89a']), .25); k < L - 1.4 and door(w, (k + L) / 2, y, r)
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
GW, GE, SE_, WS = (-1, .25), (.7, -.7), (1, 0), (0, 1)       # 금호로 쪽, 안길(북쪽 쐐기) 쪽, 동쪽, 남쪽
bands = lambda w, m, lv, y, fs, a, b_, s0=.5, s1=None, o=.05: [band(w, m, s0, (s1 or w.L - .5), y + lv[f] + a, y + lv[f] + b_, o) for f in fs]
@sp('imart')
def _(h):      # 아이마트 안경: 분홍회색 벽돌 3층 + 검은 지붕층, 금색 세로판 간판
    W_, F, y, H, lv, r = house(dict(h, roof='c'), 'pinkt', 3.5, 3.0, nf=3, win=False, cap='#b9a8a4'); g = h['p'].buffer(-1.0); mass(g, 'dpan', y + H, y + H + 2.3, 'slate', .2, '#26242a')
    for w in (fcl(W_, *GW), fcl(W_, *GE)): bands(w, 'nglassd', lv, y, (1, 2), .6, 2.2); w.box('mustard', 0, w.L, 0, .22, y + 2.75, y + 4.0, None, 'frltb'); shopf(w, 'sf_wh', None, y=y, h=2.7); bd(w, 'imart', .15, w.L - .15, y + 2.8, y + 3.95, .28, True, '#b79a5c')
    w = fcl(W_, *GW); tx_(w, 'hanui', w.L * .3, y + lv[1] + 1.1, .7, .1); tx_(w, 'hanui', w.L * .72, y + lv[1] + 1.1, .7, .1); tx_(w, 'eng', w.L * .86, y + lv[2] + .7, 1.5, .1); w = fcl(W_, -.6, -.9); proj(w, 'imartv', .5, y + 6.2, 2.8); w = fcl(W_, *GE); [w.pic('w_gry', w.L * t - .9, w.L * t + .9, .08, y + lv[2] + .8, y + lv[2] + 2.0) for t in (.2,)]
@sp('nick')
def _(h):      # Nick Daddy: 흰 둥근틀 앞 + 옆 검은 문, 위는 분홍회색 돌
    W_, F, y, H, lv, r = house(dict(h, roof='c'), 'granr', 3.9, 3.0, cap='#c9bcb8', bw='w_dark'); w = fcl(W_, *GW); L = w.L; w.box('paint', .1, L * .66, 0, .3, y - .4, y + 3.9, '#f1eeec', 'frlt'); w.pic('sf_blk', .7, L * .66 - .6, .33, y + .1, y + 2.4); tx_(w, 'nick', L * .33, y + 2.75, .62, .36); w.box('paint', L * .68, L * .9, 0, .2, y + 2.4, y + 3.9, '#d9d2cc', 'frltb'); door(w, L * .79, y, r, '#1e1c1c'); fcl(W_, *GE).pic('w_dark', 1, 3.4, .05, y + .9, y + 2.2)
@sp('coffee')
def _(h):      # 함흥순대국(분홍 타일·보라 차양) + We Will COFFEE(붉은 벽돌·줄무늬 차양)
    W_, F, y, H, lv, r = house(dict(h, roof='c'), 'granr', 3.3, 3.0, win=False, cap='#8a3a34'); w = fcl(W_, *GW); L = w.L; m = L * .46; w.box('dkbr', m, L + .05, 0, .08, y - .6, y + H + .9, None, 'frt'); w.pic('w_dark', .6, m - .5, .05, y + lv[1] + .7, y + lv[1] + 2.2); w.pic('w_dark', m + .5, L - 2.2, .1, y + lv[1] + .6, y + lv[1] + 2.2)
    tx_(w, 'cof', L - 1.1, y + lv[1] + .7, 1.5, .14); shopf(w, 'sf_wood', None, '#5a3a7a', .1, m - .1, y, 2.5); bd(w, 'sundae', .15, m - .15, y + 2.55, y + 3.35, .22, True, '#a8501e'); w.sg('sundaev', m * .5 - .3, m * .5 + .3, .24, y + .3, y + 2.1); shopf(w, 'sf_blk', None, None, m + .1, L - .1, y, 2.5); awn(w, m + .05, L, y + 2.5, 1.2, '#b0506a', .35); w.sg('will', m + .1, L - .1, .24, y + 2.6, y + 3.1)
@sp('pizza')
def _(h): W_, F, y, H, lv, r = house(h, 'gpan', 3.1, 2.9, cap='#d8d5cc'); w = fcl(W_, *GW); shopf(w, 'sf_wood', None, '#d8d0be', y=y, h=2.4); bd(w, 'pizza', .2, w.L - .2, y + 2.5, y + 2.95, .25, True, '#ddd6c6'); [cyl('paint', *(lambda v: (v[0], v[2]))(w.P(.6 + i * .28, .5, 0)), y - .1, y + .3, .07, n=5, col='#2a3a2a') for i in range(6)]
@sp('interior')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', cap='#5a3a30', bw='w_wht'); w = fcl(W_, *GW); shopf(w, 'sf_blu', None, None, y=y, h=2.5); w.box('paint', .1, w.L - .1, 0, .3, y + 2.45, y + 2.62, '#e8c42e', 'frltb'); bd(w, 'ssint', .15, w.L - .15, y + 2.65, y + 3.6, .28, True, '#efe9e4')
@sp('ebada')
def _(h):      # 에바다교회 기도원 8층: 분홍 화강석 + 남색 유리벽, 원통 유리 승강기
    W_, F, y, H, lv, r = house(h, 'granr', 4.0, 3.1, win=False, cap='#c9b8b4'); w = fcl(W_, *GW); L = w.L; w.pic('bglass', L * .08, L * .66, .08, y + 4.3, y + H - .6, 1.4); [w.box('paint', L * .08, L * .66, .08, .12, y + lv[f] - .05, y + lv[f] + .08, '#3a4a6a', 'f') for f in range(2, 8)]
    p = w.P(L * .78, -.2, 0); cyl('bglass', p[0], p[2], y + 4.2, y + H + 1.2, 1.25, n=12); [cyl('paint', p[0], p[2], y + lv[f] - .1, y + lv[f] + .1, 1.3, n=12, col='#8a9aa8') for f in range(2, 8)]
    tx_(w, 'ebada', L * .38, y + lv[2] - .9, 1.15, .16); shopf(w, 'sf_blu', None, None, .3, L * .62, y, 2.8); bd(w, 'bedm', .3, L * .62, y + 2.9, y + 3.7, .24, True, '#f4f5f7'); w.pic('sf_grey', L * .68, L * .92, .1, y, y + 2.6)
    e = fcl(W_, *SE_); bands(e, 'nglassd', lv, y, range(1, 8), .8, 2.3, 1.0); bd(e, 'homsys', .4, e.L - .4, y + lv[1] + 2.4, y + lv[2] + .7, .25, True, '#4a90d0'); tx_(e, 'ebada', e.L * .5, y + lv[2] + 2.35, .9, .14); e.pic('garaged', .6, e.L * .6, .06, y, y + 2.9)
    for q in (fcl(W_, .2, -1), fcl(W_, .2, 1)): bands(q, 'nglassd', lv, y, range(2, 8), .9, 2.2, q.L * .2, q.L * .8)
@sp('wellee')
def _(h):      # STUDIO KINT(흰 2층 아치창) + WELLEÉ MARS(벽돌 1층 아치문, 검은 간판띠)
    W_, F, y, H, lv, r = house(dict(h, roof='c'), 'white', 3.4, 3.1, win=False, cap='#eceae4'); w = fcl(W_, *GW); L = w.L; w.box('rbrick' if 'rbrick' in TX else 'redb', 0, L, 0, .1, y - .6, y + 2.75, None, 'frt'); w.box('paint', -.05, L + .05, 0, .3, y + 2.75, y + 3.45, '#1a1a1c', 'frltb'); tx_(w, 'wellee', L * .45, y + 2.82, .55, .34); n = 3
    def arch(c, b_, y0, y1, m, o):                       # 아치 창
        ym = y1 - b_ * .55; quad(m, w.P(c - b_, o, y0), w.P(c + b_, o, y0), w.P(c + b_, o, ym), w.P(c - b_, o, ym), ((0, 1), (1, 1), (1, .35), (0, .35))); A = [(c + b_ * cos(t), ym + b_ * .55 * sin(t)) for t in np.linspace(0, pi, 9)]
        for (s0, h0), (s1, h1_) in zip(A, A[1:]): tri('paint', w.P(c, o, ym), w.P(s0, o, h0), w.P(s1, o, h1_), ((0, 0),) * 3, '#2b3036')
    for i in range(n): c = L * (i + .5) / n; b_ = min(1.25, L / n * .4); arch(c, b_ + .14, y + lv[1] + .5, y + lv[1] + 2.5, 'w_dark', .05); arch(c, b_ * .8, y + .0, y + 2.3, 'sf_blk', .13)
    bd(w, 'kint', L * .36, L * .7, y + lv[1] + 2.6, y + lv[1] + 3.1, .16, True, '#2f5f48'); w.box('paint', -.1, L + .1, 0, .3, y + H + .5, y + H + .8, '#efede8', 'frltb')
    [cyl('paint', *(lambda v: (v[0], v[2]))(w.P(.35, .25, 0)), y + 1 + i * .28, y + 1.28 + i * .28, .13, n=8, col=['#d8433a', '#f2f2f0', '#2f56a4'][i % 3]) for i in range(5)]
@sp('siloam')
def _(h): W_, F, y, H, lv, r = house(h, 'redb', 3.4, 3.0, win=False, cap='#7a3a34'); w = fcl(W_, *GW); L = w.L; w.box('paint', 0, L, 0, .12, y - .6, y + 3.1, '#7a8494', 'frt'); w.pic('sf_grey', .5, L * .45, .15, y, y + 2.3); w.pic('sf_blk', L * .52, L - .5, .15, y + .6, y + 2.2); tx_(w, 'siloam', L * .55, y + lv[1] + 1.75, .8, .12); w.sg('siloam2', L * .2, L * .48, .08, y + lv[1] + .1, y + lv[1] + 1.6); w.sg('siloam3', L * .54, L * .82, .08, y + lv[1] + .1, y + lv[1] + 1.6); [w.pic('w_blue', L * t - .9, L * t + .9, .05, y + lv[2] + .9, y + lv[2] + 2.2) for t in (.32, .7)]
@sp('tax')
def _(h):      # 세무회계사무소 6층: 분홍 화강석 + 가로 띠창
    W_, F, y, H, lv, r = house(h, 'granr', 3.8, 3.1, win=False, cap='#b9a8a8'); w = fcl(W_, *GW); L = w.L; [bands(q, 'nglassd', lv, y, range(2, 6), .9, 2.3, .8) for q in (w, fcl(W_, *SE_))]; w.box('cpanel', .8, L - .8, 0, .06, y + lv[1] + .3, y + lv[1] + 2.3, None, 'f'); tx_(w, 'tax', L * .42, y + lv[1] + 1.5, .7, .12); shopf(w, 'sf_grey', 'hy', None, .3, L * .55, y, 2.6, .9); shopf(w, 'sf_blk', 'tadis', None, L * .6, L - .3, y, 2.6, .9)
@sp('bath')
def _(h): W_, F, y, H, lv, r = house(h, 'gpan', 3.3, plain=True, win=False); w = fcl(W_, *GW); shopf(w, 'sf_wh', None, None, y=y, h=2.3); w.box('paint', 0, w.L, 0, .24, y + 2.3, y + 2.75, '#20242c', 'frltb'); bd(w, 'bath2', .1, w.L - .1, y + 2.3, y + 2.75, .28, True, '#20242c'); bd(w, 'bath', .1, w.L - .1, y + 2.8, y + 4.0, .3, True, '#3a4654')
@sp('anook')
def _(h): W_, F, y, H, lv, r = house(h, 'white', 3.4, plain=True, win=False); w = fcl(W_, *GW); shopf(w, 'sf_wh', None, '#d9b8c0', y=y, h=2.3); w.box('paint', 0, w.L, 0, .2, y + 2.6, y + 4.0, '#f3f1f1', 'frltb'); tx_(w, 'anook', w.L * .5, y + 2.75, 1.0, .24)
@sp('jeil')
def _(h):      # 제일학원 고등관: 회색 판 2층, 남색 문, 배너
    W_, F, y, H, lv, r = house(h, 'cpanel', 3.5, 3.1, win=False, cap='#b9bbbb'); w = fcl(W_, *GW); L = w.L; band(w, 'nglassd', L * .06, L * .9, y + lv[1] + .7, y + lv[1] + 2.3, .05); w.box('paint', L * .36, L * .54, 0, .5, y - .4, y + 3.3, '#27304a', 'frltb'); w.pic('sf_blk', L * .39, L * .51, .53, y, y + 2.3); tx_(w, 'jeil', L * .45, y + 2.5, .55, .55); w.sg('jeilb', .3, L * .34, .08, y + .5, y + 2.8); w.box('paint', L * .58, L * .94, 0, .06, y + .7, y + 2.8, '#eceef2', 'f'); bands(fcl(W_, *SE_), 'nglassd', lv, y, (1,), .8, 2.1)
@sp('brown4')
def _(h): W_, F, y, H, lv, r = house(h, 'dkbr', 3.5, 3.1, cap='#4a3028', bw='w_dark'); w = fcl(W_, *GW); L = w.L; w.box('cwg', L * .36, L * .6, 0, .12, y + 3.7, y + H + .2, None, 'frltb'); w.box('paint', 0, L, 0, .2, y + 2.8, y + 3.5, '#22263a', 'frltb'); shopf(w, 'sf_grey', None, y=y, h=2.6)
@sp('taeneung')
def _(h):      # 태능숯불갈비·미남손·하나은행 365: 붉은벽돌 3층 긴 건물
    W_, F, y, H, lv, r = house(h, 'redb', 3.6, 3.0, cap='#8a3a34', bw='w_dark'); w = max((q for q in W_ if q.n[0] < -.5), key=lambda q: q.L); L = w.L; [w.box('dkst', L * t - .5, L * t + .5, 0, .1, y + lv[1] + .2, y + H, None, 'frlt') for t in (.17, .25)]
    shopf(w, 'sf_grey', None, '#1e1e26', .2, L * .42, y, 2.5); w.box('paint', .2, L * .42, 0, .2, y + 2.6, y + 3.5, '#1e1c20', 'frltb'); bd(w, 'tn', .2, L * .42, y + 2.65, y + 3.45, .24, True, '#1e1c20'); shopf(w, 'sf_wh', 'minam', None, L * .44, L * .62, y, 2.5, 1.4); shopf(w, 'sf_sol', 'hanab', None, L * .64, L * .78, y, 2.5, .9); shopf(w, 'sf_wood', None, '#2a5a3a', L * .8, L - .3, y, 2.5); n = fcl(W_, 0, -1); shopf(n, 'sf_grey', None, '#1e1e26', y=y, h=2.5, s1=n.L * .5)
@sp('cu')
def _(h): W_, F, y, H, lv, r = house(dict(h, roof='c'), 'white', 3.3, 3.0, cap='#e2e0da', bw='w_dark'); w = fcl(W_, *GW); shopf(w, 'sf_pur', None, y=y, h=2.5); w.box('paint', 0, w.L, 0, .3, y + 2.6, y + 3.35, '#5f2a8a', 'frltb'); w.box('paint', 0, w.L, .3, .32, y + 2.6, y + 2.72, '#9ac83a', 'f'); bd(w, 'cu', w.L / 2 - 1.7, w.L / 2 + 1.7, y + 2.72, y + 3.3, .33, True, '#5f2a8a')
@sp('nore')
def _(h):      # 노래연습장: 흰 3층, 둥근 꼭대기와 원 장식
    W_, F, y, H, lv, r = house(h, 'white', 3.4, 3.0, cap='#e9e6e0', bw='w_dark'); w = fcl(W_, *GW); L = w.L
    for s0, s1 in zip(np.linspace(0, 1, 9), np.linspace(0, 1, 9)[1:]): f_ = lambda s: y + H + .85 + 1.5 * sin(pi * s); quad('paint', w.P(L * s0, .02, y + H), w.P(L * s1, .02, y + H), w.P(L * s1, .02, f_(s1)), w.P(L * s0, .02, f_(s0)), None, '#eae7e2'); quad('paint', w.P(L * s1, -.2, y + H), w.P(L * s0, -.2, y + H), w.P(L * s0, -.2, f_(s0)), w.P(L * s1, -.2, f_(s1)), None, '#dcd9d4')
    for s, yy, q_ in ((.4, y + H + .9, .55), (.18, y + H + .2, .3)): A = np.linspace(0, 2 * pi, 13); [tri('paint', w.P(L * s, .08, yy), w.P(L * s + q_ * cos(a), .08, yy + q_ * sin(a)), w.P(L * s + q_ * cos(b_), .08, yy + q_ * sin(b_)), ((0, 0),) * 3, '#b9a8a4') for a, b_ in zip(A, A[1:])]
    [w.box('paint', L - 1.1, L - .6, 0, .2, y + 4.6 + i * 1.1, y + 5.1 + i * 1.1, '#cbb8ae', 'frltb') for i in range(4)]; shopf(w, 'sf_blk', None, '#26242a', .2, L * .52, y, 2.5); w.pic('sf_red', L * .56, L - .3, .1, y, y + 2.5); bd(w, 'nore', L * .5, L - .1, y + 2.6, y + 4.4, .25, True, '#7a1a20'); w.sg('norev', L - 1.2, L - .5, .2, y + .1, y + 2.5)
@sp('gawi')
def _(h):      # 가위손·요거트퍼플·DIANA: 회색 화강석 5층
    W_, F, y, H, lv, r = house(h, 'gran1' if 0 else 'cpanel', 3.7, 3.1, cap='#a9a5a2', bw='w_blue'); w = fcl(W_, *GW); L = w.L; shopf(w, 'sf_grey', None, None, .2, L - .2, y, 2.6); awn(w, .1, L * .58, y + 2.55, 1.2, '#22264a', .35); bd(w, 'gawi', .2, L * .56, y + 2.85, y + 3.55, .2, True, '#232126'); tx_(w, 'yogurt', L * .76, y + 2.8, .8, .2); tx_(w, 'diana', L - 1.0, y + 2.9, 1.3, .3)
@sp('pizzahut')
def _(h): W_, F, y, H, lv, r = house(h, 'gpan', 3.6, 3.1, cap='#a9a5a2', bw='w_dark'); w = fcl(W_, *GW); w.box('paint', 0, w.L, 0, .25, y + 2.6, y + 3.7, '#22222a', 'frltb'); shopf(w, 'sf_red', None, y=y, h=2.6); bd(w, 'phut', .4, w.L - .4, y + 2.7, y + 3.6, .3, True, '#22222a')
@sp('yellow')
def _(h): W_, F, y, H, lv, r = house(h, 'cpanel', 3.6, 3.1, win=False, cap='#e0b82e'); w = fcl(W_, *GW); L = w.L; bands(w, 'nglassd', lv, y, range(1, 6), .7, 2.3, .5, L * .68); w.box('paint', L * .72, L - .2, 0, .35, y + 3.5, y + H + .9, '#e3bb2c', 'frltb'); w.sg('jeil4', .6, 3.4, .2, y + lv[2], y + lv[2] + 5.5); shopf(w, 'sf_grey', 'g3', None, .2, L * .68, y, 2.6); door(w, L * .86, y, r); bands(fcl(W_, *SE_), 'nglassd', lv, y, range(1, 6), .9, 2.2, 1)
@sp('bar')
def _(h):      # 코끼리당구장·Smooth Blues BAR·둘둘치킨·금수원
    W_, F, y, H, lv, r = house(h, 'cpanel', 3.9, 3.1, win=False, cap='#b9bac4'); w = max((q for q in W_ if q.n[0] < -.5), key=lambda q: q.L); L = w.L; bands(w, 'w_grid', lv, y, (1, 2, 3), .6, 2.0); bands(fcl(W_, *SE_), 'nglassd', lv, y, (1, 2, 3), .9, 2.2, 1)
    for i in range(7): c, A = L * .3 + i * L * .09, np.linspace(0, 2 * pi, 13); [tri('paint', w.P(c, .09, y + lv[2] + 1.3), w.P(c + .5 * cos(a), .09, y + lv[2] + 1.3 + .5 * sin(a)), w.P(c + .5 * cos(b_), .09, y + lv[2] + 1.3 + .5 * sin(b_)), ((0, 0),) * 3, '#22263a') for a, b_ in zip(A, A[1:])]
    bd(w, 'koki', L * .36, L * .92, y + lv[2] + 2.15, y + lv[3] + .35, .3, True, '#2a2830'); bd(w, 'blues', L * .34, L * .96, y + lv[1] + 2.1, y + lv[2] + .55, .25, True, '#dddde6'); bd(w, 'bbc', .1, L * .16, y + 2.5, y + 3.6, .3, True, '#4a3a2c'); w.pic('sf_wood', .1, L * .16, .1, y, y + 2.4)
    w.box('paint', L * .17, L * .47, 0, .2, y + 2.5, y + 3.9, '#1e1a1c', 'frltb'); shopf(w, 'sf_blk', None, '#1e1e28', L * .17, L * .47, y, 2.5); w.sg('dul', L * .18, L * .46, .24, y + 2.7, y + 3.7); shopf(w, 'sf_red', None, '#c8242c', L * .49, L - .1, y, 2.5); bd(w, 'gsw', L * .49, L - .1, y + 2.55, y + 3.85, .35, True, '#c8242c'); w.sg('gswp', L * .7, L * .78, .24, y + .1, y + 2.1); e = fcl(W_, *SE_); shopf(e, 'sf_grey', 'metal', '#2f5fc8', y=y, h=2.4, s1=e.L * .6, bh=.6)
@sp('yoga')
def _(h):      # 비자요가·쇼콜리디아·여일축산: 흰 판 4층
    W_, F, y, H, lv, r = house(h, 'whroof', 3.9, 3.1, win=False, cap='#e2e0dc'); w = fcl(W_, *GW); L = w.L; bands(w, 'nglass', lv, y, (1, 2, 3), .5, 2.2, .5, L - 1.2); tx_(w, 'choco', L * .42, y + lv[1] + 1.1, .95, .1); tx_(w, 'hatha', L * .22, y + lv[2] + 1.0, .9, .1); tx_(w, 'power', L * .58, y + lv[2] + 1.0, .9, .1); tx_(w, 'bija', L * .46, y + lv[2] + 2.3, 1.0, .3)
    w.pic('shutter', .3, L * .52, .08, y, y + 2.9, 3); [w.box('paint', .3, L * .52, .08, .1, y + 1.2 + i * .16, y + 1.36 + i * .16, c, 'f') for i, c in enumerate(('#4a90d0', '#f0b43a', '#d8433a'))]; shopf(w, 'sf_grey', None, '#e07a3a', L * .56, L - .2, y, 2.4); bd(w, 'yeoil', L * .56, L - .2, y + 2.5, y + 3.9, .26, True, '#f6f2f0'); proj(w, 'manv', L - .3, y + 5.6, 2.2); proj(w, 'yurim', L - .3, y + 4.0, 1.5); bands(fcl(W_, *SE_), 'nglassd', lv, y, (1, 2, 3), .9, 2.2, 1)
@sp('domino')
def _(h):      # 도미노피자·족발·Study Mate: 흰 4층 모퉁이
    W_, F, y, H, lv, r = house(h, 'whroof', 3.9, 3.1, win=False, cap='#eceeee')
    for w in (fcl(W_, *GW), fcl(W_, .1, 1)):
        L = w.L; bands(w, 'nglass', lv, y, (2, 3), .7, 2.2, .7, L - .7); w.box('wood', 0, L, 0, .15, y + lv[1] + .2, y + lv[2] + .3, None, 'frltb'); band(w, 'nglassd', .8, L - .8, y + lv[1] + .4, y + lv[1] + 2.0, .18); w.box('paint', 0, L, 0, .2, y + 2.7, y + lv[1] + .2, '#26304a', 'frltb'); shopf(w, 'sf_blu', None, y=y, h=2.7); bd(w, 'domino', .5, L - .5, y + 2.85, y + 3.85, .26, True, '#2a4fa0'); tx_(w, 'hanwoo', L * .55, y + lv[1] + 2.15, .85, .22); tx_(w, 'study', L * .45, y + lv[2] + 2.3, 1.1, .1)
@sp('parco')
def _(h):      # PARCO MUSUMAK: 비스듬한 회색 골판 지붕 가게, 뒤 붉은 벽돌 2층
    W_, F, y, H, lv, r = house(h, 'redb', 3.2, 2.9, cap='#d8cfc0', bw='w_wht'); w = fcl(W_, *GE); L = w.L; w.box('conc', 0, L, 0, .15, y - .5, y + 2.7, None, 'fr'); shopf(w, 'sf_grey', None, y=y, h=2.3); q = [w.P(-.2, 1.5, y + 2.5), w.P(L * .72, 1.5, y + 2.5), w.P(L * .72, .1, y + 3.9), w.P(-.2, .1, y + 3.9)]; quad('paint', *q, None, '#8f8a82'); quad('paint', *q[::-1], None, '#6a665f')
    v = btex.b.SIGNS['parco']; hh = .9; bb = min(L * .6, hh * v[0] / v[1]); hh = bb * v[1] / v[0]; f_ = lambda s, t: w.P(L * .35 + s, 1.5 - 1.4 * t + .04, y + 2.5 + 1.4 * t + .06); SLP.append(('parco', [f_(-bb / 2, .25), f_(bb / 2, .25), f_(bb / 2, .25 + hh / 1.98), f_(-bb / 2, .25 + hh / 1.98)])); bd(w, 'bouil', L * .76, L - .2, y + 2.5, y + 3.0, .25, True, '#5a5652'); w = fcl(W_, .8, .2); bd(w, 'hamp', .3, w.L - .3, y + 2.5, y + 3.3, .25, True, '#1e1c1c')
@sp('jeil3')
def _(h): W_, F, y, H, lv, r = house(h, 'greyb', cap='#8a8f92'); w = fcl(W_, 0, 1); proj(w, 'jeilb' if 0 else 'g1', .5, y + 3.4, .7); deco(h, W_, F, y, H, lv, r)
@sp('sink')
def _(h):      # 나나씽크공장: 주황 벽돌 3층 + 초록 천막
    W_, F, y, H, lv, r = house(h, 'obrick', 3.4, 3.0, cap='#c86a4a', bw='w_gry'); w = fcl(W_, 1, .2); shopf(w, 'sf_grey', None, '#2f9a86', y=y, h=2.6); tx_(w, 'nassi', w.L * .5, y + 3.0, .9, .12); proj(w, 'jeju', w.L - .4, y + 4.2, 2.8)
@sp('longred')
def _(h): W_, F, y, H, lv, r = house(h, 'brnb', cap='#6a4438', bw='w_wht'); w = fcl(W_, -1, -.2); shopf(w, 'sf_grey', None, '#2f9a86', y=y, h=2.4, s1=w.L * .6); door(w, w.L * .8, y, r)
@sp('whitebig')
def _(h): W_, F, y, H, lv, r = house(h, 'whroof', 3.4, 3.1, win=False, cap='#eceeee'); [(w.pic('w_dark', w.L * t - .8, w.L * t + .8, .05, y + lv[f] + .8, y + lv[f] + 2.0)) for w in W_ if w.L > 6 for f in range(1, 5) for t in (.25, .75)]; w = fcl(W_, 1, .3); w.pic('garaged', .6, w.L * .6, .06, y, y + 2.5)
@sp('noroo')
def _(h):      # 노루페인트 쐐기: 청회색 벽돌 3층, 검은 차양, 1층 초록 벽
    W_, F, y, H, lv, r = house(h, 'greyb', 3.3, 3.0, cap='#4a5058', bw='w_wht')
    for w in (fcl(W_, -.9, .6), fcl(W_, .5, -.9), fcl(W_, -.8, -.6)): w.box('dkbr', 0, w.L, 0, .08, y - .6, y + 2.6, None, 'frt'); awn(w, 0, w.L, y + 2.5, .9, '#26242a', .35)
    w = fcl(W_, -.9, .6); w.pic('sf_grey', w.L * .5, w.L - .4, .12, y, y + 2.2); w.sg('color', .2, w.L * .46, .14, y + .1, y + 2.3); bd(w, 'noroo', w.L * .1, w.L * .4, y + 3.1, y + 4.0, .2, True, '#3f9a5a')
@sp('brickv')
def _(h): deco(h, *house(h, 'brnb', cap='#5a3a30', bw='w_wht'))
@sp('gabal')
def _(h):      # 가발상담: 어두운 벽돌 4층, 파란 세로 간판
    W_, F, y, H, lv, r = house(h, 'dkbr', 3.3, 3.0, cap='#4a3028', bw='w_wht'); w = fcl(W_, .6, -.8); proj(w, 'gabal', w.L * .35, y + 5.0, 4.0, .3, '#2f86dc'); w.pic('shutter', .6, 3.4, .06, y, y + 2.2, 2); door(w, w.L * .6, y, r); s = fcl(W_, .5, .9); s.box('paint', 0, min(6, s.L), 0, .1, y - .6, y + 2.7, '#f0f0ee', 'frt'); s.pic('w_conc', 1, 3, .13, y + 1, y + 2.1)
@sp('samsang')
def _(h):      # 단지상가: 겨자색 2~3층, 휜 처마, 빽빽한 간판
    W_, F, y, H, lv, r = house(dict(h, roof='c'), 'mustard', 3.3, 2.9, win=False, cap='#a88f2e', par=.5); g = h['p'].buffer(1.3, join_style=2); flat_('paint', g, y + H + .62, '#b39a38'); [w.box('paint', 0, w.L, -.4, 0, y + H + .36, y + H + .62, '#a88f2e', 'fb') for w in ring(g)[0]]
    n = fcl(W_, -.7, -.75); e = fcl(W_, .75, -.65); n, e = sorted((n, e), key=lambda w: w.L)[0], sorted((n, e), key=lambda w: w.L)[1]; G_ty = 0
    L = e.L; [e.pic('w_gry', L * t - .8, L * t + .8, .05, y + lv[1] + .6, y + lv[1] + 1.8) for t in (.32, .56, .8)]; shopf(e, 'sf_grey', None, y=y, h=2.5, s0=.3, s1=L * .8); bd(e, 'scyber2', .1, L * .52, y + 2.6, y + 3.4, .3, True, '#eef0ee'); bd(e, 'sint', L * .55, L * .86, y + 2.6, y + 3.4, .3, True, '#d4d8dc'); bd(e, 'sdan', L * .42, L * .96, y + lv[1] + 2.0, y + lv[2] + 1.0, .25, True, '#f2d232'); proj(e, 'spiano', .3, y + lv[1] + 2.4, 3.4, .2, '#c83a66'); proj(e, 'swash', .3, y + lv[1] - .6, 2.9, .2, '#dfe6f2')
    L = n.L; bd(n, 'smart', .3, L - .3, y + lv[2] + .2, y + lv[2] + 2.3, .25, True, '#e0705a'); bd(n, 'scyber', .5, L - .5, y + lv[1] + 1.8, y + lv[2] + .1, .25, True, '#f3ede4'); bd(n, 'sdan', .5, L - .5, y + lv[1] - .1, y + lv[1] + 1.6, .25, True, '#f2d232'); bd(n, 'scyber2', .2, L - .2, y + 2.3, y + 3.1, .3, True, '#eef0ee'); w = fcl(W_, -.7, .7); [w.pic('w_gry', w.L * t - .7, w.L * t + .7, .05, y + lv[f] + .8, y + lv[f] + 1.9) for t in (.2, .5, .8) for f in (1, 2)]
@sp('nh')
def _(h):      # 제일학원·농협: 흰 돌판 7층, 남색 유리, 1층 은행 계단
    W_, F, y, H, lv, r = house(h, 'gpan', 4.4, 3.4, win=False, cap='#d0d3d1'); w = fcl(W_, .1, 1); L = w.L; k = L * .78
    w.box('bglass', .4, k, 0, .1, y + lv[1] + .1, y + lv[3] - .1, None, 'frltb'); w.sg('jeilw', .5, k - .1, .15, y + lv[1] + .25, y + lv[1] + 1.9); band(w, 'nglassd', .6, k * .5, y + lv[2] + .6, y + lv[2] + 2.7, .14); [band(w, 'nglassd', .6, k, y + lv[f] + .9, y + lv[f] + 2.4, .06) for f in (3, 4, 5, 6)]; w.sg('jeilq', .8, k - .2, .1, y + lv[5] + .8, y + lv[5] + 2.5); w.sg('jeilw', .6, k - .1, .1, y + lv[6] + .85, y + lv[6] + 2.45)
    w.box('bglass', k + .5, L - .4, 0, .12, y + 4.0, y + lv[3] + 1.8, None, 'frltb'); w.sg('jeilv', k + .5, L - .4, .17, y + 4.1, y + lv[3] + 1.6); w.pic('sf_blk', k + .7, L - .6, .1, y, y + 3.0); shopf(w, 'sf_sol', None, y=y + .9, h=2.6, s0=.4, s1=k - .2); w.box('paint', .3, k, 0, .3, y + 3.5, y + 4.3, '#2f8a4a', 'frltb'); bd(w, 'nh', .3, k * .7, y + 3.55, y + 4.25, .34, True, '#2f8a4a')
    [w.box('gran1', k * .62, k * .9, 0, 2.4 - i * .4, y + .9 - (i + 1) * .15 - .2, y + .9 - i * .15, None, 'frlt') for i in range(6)]; s = fcl(W_, -1, 0); bands(s, 'nglassd', lv, y, range(1, 7), .9, 2.4, 1); s.box('bglass', .5, s.L - .5, 0, .09, y + lv[1] + .1, y + lv[2] + .3, None, 'f'); s.sg('jeilw', .6, s.L - .6, .14, y + lv[1] + .9, y + lv[1] + 2.4); bands(fcl(W_, 0, -1), 'nglassd', lv, y, range(1, 7), .9, 2.2, 1)
@sp('yagu')
def _(h):      # 성동야구아카데미·무진주푸줏간: 주황 콘크리트 2층
    W_, F, y, H, lv, r = house(h, 'orng', 3.6, 3.2, cap='#c97a48', bw='w_dark'); w = fcl(W_, -.1, 1); L = w.L; tx_(w, 'yagu', L * .55, y + H - .35, 1.1, .4); w.box('paint', 0, L, 0, .25, y + 2.5, y + 3.7, '#1e1c1c', 'frltb'); bd(w, 'mujin', L * .1, L * .5, y + 2.6, y + 3.6, .42, True, '#1e1c1c'); shopf(w, 'sf_wood', None, '#d8506a', .2, L * .4, y, 2.4); shopf(w, 'sf_blk', None, None, L * .44, L * .7, y, 2.4); w.pic('shutter', L * .74, L - .4, .08, y, y + 2.3, 3); [w.box('orng', L * t, L * t + .5, 0, .35, y + 3.7, y + H + .5, None, 'frlt') for t in (0, .33, .66)]
@sp('atelier')
def _(h): W_, F, y, H, lv, r = house(h, 'tilew', 3.6, plain=True, win=False); w = fcl(W_, -.1, 1); shopf(w, 'sf_wood', 'atel', '#e9b93a', y=y, h=2.5)
SLP = []; KN = {'nh': '제일학원·농협', 'ebada': '에바다교회 기도원', 'yagu': '성동야구아카데미·무진주', 'samsang': '래미안 단지상가', 'imart': '아이마트 안경'}
for grp, nm, ttl, c9 in (('geumho', 'GeumhoStores', '금호로 상가', (360, 700)), ('alley', 'AlleyHomes', '독서당로51·55길 주택가', (450, 600))):
    for h in HS:
        if {'geumho': 'geumho', 'south': 'geumho', 'wedge': 'alley', 'alley': 'alley'}[h['g']] != grp: continue
        PART[0] = KN.get(h['nm'], ttl)
        if h['nm'] in SP: SP[h['nm']](h)
        else: deco(h, *house(h))
    for k, Q in SLP: m_, u0, v0, u1, v1 = CELL[k] if len(CELL[k]) == 5 else ('sign', *CELL[k]); quad(m_, *Q, ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLP.clear(); out(grp, nm, D(*c9))
# ── 하나아파트 ── 벽산단지 GLB에 있던 상자를 대신한다: 흰 벽 7층 + 짙은 난간 발코니, 1층 붉은 화강석과 주차장 입구
PART[0] = '하나아파트'; gh_ = unary_union([l.buffer(h + .5) for l, h in KEEP]); P9 = G_((491, 252), (523, 252), (525, 333), (518, 345), (500, 338), (491, 328)).difference(gh_); P9 = max(geoms(P9), key=lambda q: q.area).simplify(.5); A9 = G_((500, 250), (525, 250), (530, 362), (513, 352), (500, 342)).difference(gh_).difference(P9.buffer(.05)); W_, P_r = ring(P9); w = max((q for q in W_ if q.n[0] < 0), key=lambda q: q.L)
y = Y(float(np.median([nat(*rw(q, q.L / 2, .8))[0] for q in W_]))); y = Y(float(nat(*rw(w, w.L / 2, .8))[0])) + .1; y0 = min(Y(float(nat(*c)[0])) for c in P9.exterior.coords) - .8; nf, fh, f1 = 7, 2.85, 3.3; H = f1 + fh * (nf - 1); mass(P9, 'whroof', y + f1, y + H, 'groof', .9, '#d9d2c2')
for q in W_:
    q.face('maroon', 0, q.L, 0, min(y0, y - .8), y + f1); q.box('paint', 0, q.L, 0, .12, y + f1 - .1, y + f1 + .2, '#e2d8c4', 'frltb')
    if q.L < 3: continue
    if abs(q.n[0]) > .8:
        n = max(1, round(q.L / 8)); u = q.L / n
        for j in range(n):
            a, b_ = j * u + .5, (j + 1) * u - .5; quad('hn_b', q.P(a, .75, y + f1 + .2), q.P(b_, .75, y + f1 + .2), q.P(b_, .75, y + H), q.P(a, .75, y + H), ((0, (nf - 1) / 4), (1, (nf - 1) / 4), (1, 0), (0, 0))); [q.box('paint', s_, s_ + .01, 0, .75, y + f1 + .2, y + H, '#e6e4de', f_) for s_, f_ in ((a, 'l'), (b_ - .01, 'r'))]; q.top('paint', a, b_, 0, .75, y + H, '#d9d2c2'); q.bot('paint', a, b_, 0, .75, y + f1 + .2, '#b9b4a8')
    else: [q.pic('w_wht', q.L * t - .7, q.L * t + .7, .05, y + f1 + .8 + fh * i, y + f1 + 2.0 + fh * i) for i in range(nf - 1) for t in (.3, .7)]
L = w.L; [w.pic('garaged', L * t, L * t + 3.6, .06, y - .1, y + 2.5) for t in (.08, .62)]; w.pic('sf_grey', L * .42, L * .42 + 2, .06, y, y + 2.3); tx_(w, 'hana', L * .47, y + 2.5, .62, .14); tx_(max(W_, key=lambda q: q.n[1] + (q.L > 3)), 'hanaw', max(W_, key=lambda q: q.n[1] + (q.L > 3)).L / 2, y + H - .2, .8, .1)
for q in geoms(A9, 20): mass(q, 'granr', y0, y + 3.0, 'groofc', .6, '#c9b8b4')
c = P9.centroid; f = Fr(c.x, c.y, 0); box3('white', f, -2.2, 2.2, -3, 3, y + H, y + H + 2.6, None, 'nsew'); box3('paint', f, -2.5, 2.5, -3.3, 3.3, y + H + 2.6, y + H + 2.85, '#d9d2c2', 'nsewtb'); HANA = (c.x, c.y); out('hana', 'HanaApt', HANA)

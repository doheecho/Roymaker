# 주택가와 가게(build.py가 이어서 돌린다): 지붕 자리·색은 스카이뷰(houses.txt), 길가 집의 벽돌색·층수·간판은 2026년 7월 로드뷰
LANE = unary_union([r[1] for r in REG if r[0] in ('drive', 'lot')]); ROADA = unary_union([r_.buf(-r_.sw) for r_ in TOWN + BIG]); ALLH = unary_union([h['p'] for h in HS]); shapely.prepare(ALLH); MAINR = unary_union([r_.line for r_ in (R_62, R_2)])
HWS = ['hwA', 'hwA', 'hwB', 'hwC', 'hwG', 'hwN']; NG = 1; WIN = {}
_t = rd_('../make_samsung/houses.py'); _t = _t[_t.index('rw = lambda w'):_t.index('WIN = dict(')] + _t[_t.index('def front(W_):'):_t.index('def strips(')]
for a, b_ in (("'redb', 'redb', 'redb', 'brnb', 'brnb', 'bgtile', 'pinkt', 'tilew', 'greyb', 'gtile', 'dkbr'", "'hred', 'hred', 'hdbr', 'hdbr', 'hmix', 'citl', 'hora'"), ("'redb', 'redb', 'redb', 'brnb', 'brnb', 'bgtile', 'tilew', 'beigew', 'pinkt', 'conc'", "'hred', 'hred', 'hred', 'hdbr', 'hdbr', 'hmix', 'hold', 'citl'"), ("'white', 'beigew', 'conc', 'redb'", "'white', 'conc', 'hred'"), ("('redb', 'brnb')", "('hred', 'hdbr')"), ("('redb', 'brnb', 'dkbr', 'pinkt', 'bgtile')", "('hred', 'hdbr', 'hmix', 'hora')"), ("wt = bw or WIN.get(m, 'w_conc')", "wt = bw or r.choice(HWS)"), ("h['g'] == 'geumho' and w.n[0] < -.6", "False"), ("WIN.get('redb')", "'hwG'"), ("'w_conc', (a + b_)", "'hwG', (a + b_)"), ("w.pic('wina', a + .2, b_ - .2", "w.pic('hwB', a + .2, b_ - .2")): assert a in _t, a; _t = _t.replace(a, b_)
_t = _t.replace("s_ = 'g%d' % r.randint(1, NG); bd(w, s_, .3, min(k - .3, 5.2), y + 2.36, y + 3.0, .2, True, '#e2e2de'); ", ""); exec(_t)      # 이름을 모르는 가게에는 간판을 달지 않는다
ring_steps = lambda w, s, y, n=3: [w.box('conc', s - .8, s + .8, 0, 1.4 - i * .4, y - .6, y - (n - 1 - i) * .17 - .05 if 0 else y - i * .17, None, 'frlt') for i in range(n)]
def extras(W_, F, y, H, r):                              # 가스관·전선관·대문
    w = F[0]; r.random() < .7 and [w.box('paint', s, s + .07, 0, .09, y + .3, y + H, '#c23a2e' if r.random() < .5 else '#d8d4ca', 'frl') for s in (r.uniform(.2, .5),)]
    for w in F[1:3]: w.L > 4 and r.random() < .5 and ac(w, w.L * r.uniform(.25, .75), y + r.choice([2.6, 3.0, 5.6 if H > 7 else 2.8]))
SP = {}
def sp(nm):
    def d_(fn): SP[nm] = fn; return fn
    return d_
@sp('cu')
def _(h):      # CU: 흰 2층, 초록 창, 튀어나온 2층 발코니, 보라 간판
    W_, F, y, H, lv, r = house(h, 'white', 3.4, 3.2, nf=2, win=False, cap='#d9d6ce'); w = fcl(W_, -1, -.3); s = fcl(W_, -.4, 1)
    for q in (w, s): L = q.L; q.box('paint', -.1, L + .1, 0, .9, y + 2.9, y + 4.2, '#e9e7e0', 'frltb'); band(q, 'wgrn', .4, L - .4, y + 4.3, y + 6.0, .06)
    shopf(w, 'sf_pur', None, None, y=y, h=2.6); w.box('paint', 0, w.L, .9, .96, y + 3.0, y + 3.7, '#5f2a8a', 'f'); bd(w, 'cu', w.L / 2 - 1.6, w.L / 2 + 1.6, y + 3.0, y + 3.6, 1.05, True, '#5f2a8a'); awn(w, .1, w.L - .1, y + 2.5, 1.3, '#5f2a4a', .3)
@sp('merry')
def _(h):      # 메리베이: 주황 박공지붕 붉은 벽돌 2층, 1층 흰 벽 카페
    W_, F, y, H, lv, r = house(dict(h, roof='c'), 'hred', 2.9, 2.8, win=False, par=0, cap='#8f5a48'); P = ring(h['p'])[1]
    for w in W_: w.box('paint', 0, w.L, 0, .08, y - .8, y + 2.6, '#f0efec', 'fr'); w.box('hred', 0, w.L, 0, .5, y + 2.75, y + 3.15, None, 'frltb'); w.L > 4 and wins(w, 'hwB', y, (3.9,), 1.3, 1.6, 3.2)
    g = h['p'].minimum_rotated_rectangle; P = list(g.exterior.coords)[:4]; P = P if dist(P[0], P[1]) > dist(P[1], P[2]) else P[1:] + P[:1]; gable('orng' if 0 else 'tile', P, y + H, 2.3, 'hred', .5); [_up('paint', [V3(a, 0)] * 0, None) for a in ()]
    w = fcl(W_, -.6, 1); w.pic('sf_wood', .6, w.L * .6, .12, y, y + 2.3); awn(w, .4, w.L * .64, y + 2.25, .9, '#d8d0bc', .3); tx_(w, 'merry', w.L * .32, y + 2.62, .45, .56)
@sp('hair')
def _(h):      # 손소영헤어숍 줄: 누런 타일 2층, 초록 2층 창, 길 쪽 낮은 가게 둘
    W_, F, y, H, lv, r = house(dict(h, roof='g'), 'citl', 3.2, 3.0, win=False, cap='#b9b2a2'); w = fcl(W_, -.8, -.6); band(w, 'wgrn', .5, w.L - .5, y + 4.1, y + 5.6, .06); shopf(w, 'sf_wh', 'hair', '#3f8a86', y=y, h=2.3, bh=.6, s1=w.L * .6); w.pic('sf_grey', w.L * .64, w.L - .3, .1, y, y + 2.3); wins(fcl(W_, 1, .3), 'hwG', y, (1.0, 4.2), 1.2, 1.5, 3); wins(fcl(W_, -.5, 1), 'hwC', y, (4.2,), 1.3, 1.5, 3)
@sp('meori')
def _(h):      # 머리나라: 붉은 벽돌 3층, 넓은 은색 창, 세로 간판
    W_, F, y, H, lv, r = house(h, 'hred', 3.1, 3.0, win=False, cap='#8a4a3a'); w = fcl(W_, -1, -.5)
    for q in (w, fcl(W_, .4, 1), fcl(W_, 1, -.4)): [q.box('paint', 0, q.L, 0, .08, y + lv[f] - .12, y + lv[f] + .12, '#cfc8ba', 'ftb') for f in (1, 2)]; [band(q, 'wlow', .7, q.L - .7, y + lv[f] + .8, y + lv[f] + 2.3, .05) for f in (1, 2)]
    shopf(w, 'sf_red', None, '#8a3a34', y=y, h=2.4, s1=w.L * .55); proj(w, 'meori', w.L * .7, y + 3.2, 2.4, .2, '#f4f1ea'); q = fcl(W_, 1, -.4); q.pic('shutter', .5, 3.2, .06, y, y + 2.3, 2)
@sp('hakwon')
def _(h):      # 차수학·영어수학전문학원: 보라 2층 상가, 미술교습소
    W_, F, y, H, lv, r = house(dict(h, roof='w'), 'avap' if 0 else 'lgran', 3.3, 3.1, nf=2, win=False, cap='#a9a3c0', par=.9); w = fcl(W_, -.9, -.7); L = w.L; w.box('paint', 0, L, 0, .08, y + 3.1, y + H + .9, '#8f86b0', 'frt'); wins(w, 'hwA', y, (4.9,), 1.3, 1.5, 2.6, .4, None, .12); bd(w, 'engm', .1, L - .1, y + 4.0, y + 4.85, .3, True, '#2f4a8a'); bd(w, 'cha', .1, L - .1, y + 2.95, y + 3.95, .32, True, '#f2c82e'); w.pic('sf_wood', .3, L * .46, .1, y, y + 2.3); w.pic('sf_wh', L * .5, L - .3, .1, y, y + 2.3); bd(w, 'misul', L * .5, L - .2, y + 2.35, y + 2.9, .24, True, '#f0ece6'); wins(fcl(W_, .5, 1), 'hwA', y, (1.0, 4.4), 1.3, 1.5, 3)
@sp('fork')
def _(h):      # 갈림길 섬 집: 붉은 벽돌 2층 + 흰 박공, 1층 낡은 가게
    W_, F, y, H, lv, r = house(dict(h, roof='c'), 'hred', 2.9, 2.9, win=False, cap='#e9e6de'); w = fcl(W_, 1, -.3)
    for q in (w, fcl(W_, 0, -1), fcl(W_, 0, 1)): q.box('paint', -.1, q.L + .1, 0, .6, y + 2.75, y + 3.1, '#e3e0d8', 'frltb'); wins(q, 'hwB', y, (3.9,), 1.3, 1.5, 2.8)
    w.pic('shutter', .3, w.L * .5, .06, y, y + 2.3, 2); w.pic('sf_grey', w.L * .54, w.L - .3, .06, y, y + 2.3); awn(w, .1, w.L - .1, y + 2.3, 1.5, '#4a5a66', .4); q = fcl(W_, 0, -1); awn(q, .1, q.L * .8, y + 2.3, 1.3, '#a8323a', .4); q.pic('sf_grey', .4, q.L * .7, .06, y, y + 2.2)
@sp('jungbi')
def _(h): W_, F, y, H, lv, r = house(h, 'hdbr', 3.0, 2.9, cap='#8a7c70'); w = fcl(W_, -1, -.6); extras(W_, F, y, H, r); w.pic('garaged', .5, w.L * .5, .06, y - .2, y + 2.4); q = w.P(-1.4, 1.2, 0); f = Fr(q[0] * S + OX, q[2] * S + OZ, -atan2(w.u[1], w.u[0])); w2 = Wall(tuple(np.array(f(-.65, .1, 0))[[0, 2]] * S + (OX, OZ)), tuple(np.array(f(.65, .1, 0))[[0, 2]] * S + (OX, OZ))); w2 = w2 if w2.n @ w.n > 0 else Wall(tuple(np.array(f(.65, .1, 0))[[0, 2]] * S + (OX, OZ)), tuple(np.array(f(-.65, .1, 0))[[0, 2]] * S + (OX, OZ))); w2.box('paint', 0, w2.L, -.12, 0, y - 1, y + 3.3, '#e9e9e6', 'frltk'); w2.sg('car3', 0, w2.L, .03, y + 1.0, y + 3.2)
@sp('villat')
def _(h): W_, F, y, H, lv, r = house(h, 'hmix', 3.0, 2.85, cap='#b9ad9a', bw='hwB'); deco(h, W_, F, y, H, lv, r); extras(W_, F, y, H, r); w = fcl(W_, 0, 1); tx_(w, 'engb', w.L * .5, y + H - .1, .6, .1)
@sp('cue')
def _(h):      # CU 건물(응봉교 동쪽): 자주빛 회색 돌판 3층, 서쪽·북쪽이 길
    W_, F, y, H, lv, r = house(h, 'ctile', 3.5, 3.2, win=False, cap='#9a8a88'); w = max((w for w in W_ if w.n[0] < -.5), key=lambda w: w.L); L = w.L; [band(w, 'wlow', .6, L - .6, y + lv[f] + .8, y + lv[f] + 2.3, .06) for f in (1, 2)]; w.pic('sf_pur', .4, L * .45, .1, y, y + 2.7, 2); w.box('paint', .3, L * .47, 0, .3, y + 2.75, y + 3.6, '#4a2a78', 'frltb'); bd(w, 'cue', L * .1, L * .36, y + 2.8, y + 3.55, .34, True, '#4a2a78'); w.pic('sf_grey', L * .5, L - .6, .1, y, y + 2.6, 2); bd(w, 'x_b', .6, L * .34, y + lv[2] - .6, y + lv[2] + .5, .3); n = fcl(W_, 0, -1); wins(n, 'hwC', y, (4.3, 7.5), 1.4, 1.5, 2.6)
@sp('snack')
def _(h):      # 간식창고·국대점핑·축산백화점: 모자이크 벽돌 4층
    W_, F, y, H, lv, r = house(h, 'hmix', 3.4, 3.0, win=False, cap='#8a7a6a'); n = fcl(W_, -.1, -1); L = n.L; [wins(n, 'hwA', y, [lv[f] + .8 for f in (1, 2, 3)], 1.5, 2.3, 4.0, L * .3)]; n.box('paint', L * .22, L * .72, 0, .14, y - .2, y + 2.9, '#e9c61e', 'frlt'); n.pic('sf_grey', L * .28, L * .66, .17, y, y + 2.3); bd(n, 'snack', L * .2, L * .74, y + 2.55, y + 3.9, .3, True, '#f0cc1e'); n.pic('sf_red', L * .76, L - .1, .08, y, y + 2.3); bd(n, 'chuk', L * .75, L - .05, y + 2.55, y + 3.3, .25, True, '#26241f'); n.pic('sf_blk', .2, L * .19, .08, y, y + 2.3); bd(n, 'jeom', 0, L * .2, y + 2.5, y + 3.2, .26, True, '#f2cf1e')
    e = fcl(W_, 1, 0); wins(e, 'hwC', y, [v + .8 for v in lv[1:4]], 1.4, 1.4, 3.2); bd(e, 'jeom', e.L * .1, e.L * .6, y + 2.5, y + 3.3, .26, True, '#f2cf1e'); wins(fcl(W_, 0, 1), 'hwG', y, [v + .9 for v in lv[1:4]], 1.2, 1.4, 3.4)
@sp('simjae')
def _(h):      # 심재 응봉: 붉은 벽돌 2층 카페, 낮은 우진각지붕
    W_, F, y, H, lv, r = house(dict(h, roof='c'), 'hred', 3.4, 3.0, win=False, par=.3, cap='#8f8378'); hipr('slate', h['p'], y + H + .3, 1.2, .35); n = fcl(W_, 0, -1); w = fcl(W_, -1, 0)
    for q in (n, w): L = q.L; k = max(2, int(L // 3.4)); [(q.box('conc', L * (i + .5) / k - 1.15, L * (i + .5) / k + 1.15, 0, .1, y - .1, y + 2.75, None, 'f'), q.pic('sf_grey' if i % 2 else 'sf_wh', L * (i + .5) / k - 1.0, L * (i + .5) / k + 1.0, .13, y, y + 2.55)) for i in range(k)]; q.box('conc', 0, L, 0, .8, y - .8, y - .05, None, 'frlt'); wins(q, 'hwC', y, (4.4,), 1.4, 1.5, 3.2)
    tx_(n, 'simjae', n.L - .7, y + 2.2, 1.5, .16)
@sp('white4')
def _(h): W_, F, y, H, lv, r = house(h, 'wtile', 3.2, 3.0, cap='#9a3f38', bw='hwC'); w = fcl(W_, -.1, -1); w.pic('sf_grey', .3, w.L - .3, .08, y, y + 2.5); w.box('paint', 0, w.L, 0, .2, y + 2.5, y + 3.2, '#3a3d40', 'frltb'); q = fcl(W_, -1, 0); [proj(q, 'x_r', .3, y + 4 + i * 3.4, 2.6, .2) for i in (0, 1)]
@sp('dark')
def _(h): W_, F, y, H, lv, r = house(h, 'conc', 3.3, 2.8, cap='#5a5d60', bw='hwG'); s = fcl(W_, 0, 1); s.pic('garaged', .6, s.L * .4, .06, y - .1, y + 2.6); s.pic('sf_grey', s.L * .46, s.L * .8, .06, y, y + 2.5)
@sp('bhc')
def _(h): W_, F, y, H, lv, r = house(h, 'hold', 3.2, 2.9, cap='#8f8a80', bw='hwC'); n = fcl(W_, 0, -1); shopf(n, 'sf_wood', 'mania', '#8a2a24', y=y, h=2.4, s1=n.L * .9); wins(fcl(W_, -1, 0), 'hwC', y, [v + .8 for v in lv[1:3]], 1.4, 1.5, 3)
@sp('green4')
def _(h): W_, F, y, H, lv, r = house(h, 'hred', 3.2, 2.9, cap='#9a5a4a', bw='hwA'); n = fcl(W_, 0, -1); shopf(n, 'sf_sol', 'bhc', '#3a3430', y=y, h=2.4); e = fcl(W_, 1, -.4); door(e, e.L * .5, y, r); extras(W_, F, y, H, r)
@sp('ap')
def _(h): W_, F, y, H, lv, r = house(h, 'hold', 3.3, 2.9, cap='#8a8276', win=False, nf=2); n = fcl(W_, -.3, -1); L = n.L; n.pic('sf_blk', .3, L - .3, .1, y, y + 2.5, 2); n.box('dkbr', 0, L, 0, .25, y + 2.5, y + 3.2, None, 'frltb'); wins(n, 'hwC', y, (4.0,), 1.6, 2.0, 4.6); bd(n, 'apm', L * .55, L - .3, y + 2.55, y + 3.15, .3, True, '#2b3442'); s = fcl(W_, .3, 1); s.pic('garaged', .5, s.L * .6, .06, y - .3, y + 2.4)
@sp('gs25')
def _(h):      # GS25: 벽돌 2층 파란 지붕, 흰 1층
    W_, F, y, H, lv, r = house(dict(h, roof='c'), 'hred', 3.0, 2.8, win=False, par=0, cap='#c9c6bf'); g = h['p'].minimum_rotated_rectangle; P = list(g.exterior.coords)[:4]; P = P if dist(P[0], P[1]) > dist(P[1], P[2]) else P[1:] + P[:1]; gable('blroof', P, y + H, .9, 'hred', .4); w = fcl(W_, -.4, -1); [q.box('paint', 0, q.L, 0, .07, y - .6, y + 2.9, '#eceeee', 'fr') for q in W_]; [wins(q, 'hwB', y, (3.7,), 1.3, 1.5, 3) for q in W_ if q.L > 4]; w.pic('sf_blu', .4, w.L - .4, .1, y, y + 2.3, 2); w.box('paint', 0, w.L, 0, .3, y + 2.4, y + 3.1, '#2f86c8', 'frltb'); bd(w, 'gs', w.L * .3, w.L * .7, y + 2.45, y + 3.05, .34, True, '#2f86c8'); awn(w, .2, w.L - .2, y + 2.3, 1.2, '#2f6fb0', .3); q = w.P(.3, 1.6, 0); w2 = Wall((q[0] * S + OX, q[2] * S + OZ), tuple(np.array((q[0] * S + OX, q[2] * S + OZ)) + w.u * .8 * S)); w2.box('paint', 0, w2.L, -.25, 0, y - .3, y + 2.4, '#4f46b8', 'frltk'); w2.sg('gsv', .05, w2.L - .05, .03, y, y + 2.3)
def run_(gs, nm, c):
    for h in HS:
        if h['g'] not in gs: continue
        if h['nm'] in SP: PART[0] = {'cu': 'CU 응봉초점 자리', 'merry': '메리베이', 'hair': '손소영헤어숍', 'meori': '머리나라', 'hakwon': '차수학 건물', 'jungbi': '현대 3급정비', 'villat': '응봉빌라트', 'cue': '응봉교 동쪽 CU 건물', 'snack': '간식창고 건물', 'simjae': '심재', 'bhc': '치킨매니아', 'green4': 'BHC', 'ap': 'AP모터스', 'gs25': 'GS25', 'white4': '흰 4층 건물'}.get(h['nm'], '주택가'); SP[h['nm']](h)
        else: PART[0] = '주택가'; q = house(h); deco(h, *q); extras(q[0], q[1], q[2], q[3], q[5])
    out(nm, 'Eungbong' + nm.capitalize(), c)
run_(('south', 'wedge'), 'south', D(1080, 1460)); run_(('east',), 'east', D(1880, 830))

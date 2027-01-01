# ── 남쪽(아랫길·윗길 쪽) ── 윗길 바닥(H(10)) 아래는 분홍 화강석, 위는 흰 타일과 주차장 커튼월
CUR = [(742, 800), (826, 978), (1066, 1158), (1340, 1478), (1562, 1822)]      # 커튼월 구간(px)
def strong(R, a, b, y0=H(-.6), y1=H(10.0), HO=()):       # 분홍돌 벽: 밝은 띠 넷
    holed(R, 'pg', a, b, y0, y1, list(HO)); hs = sorted({a, b, *[v for h in HO for v in h[:2]]})
    for p, q in zip(hs, hs[1:]):
        for v in (1.35, 2.85, 5.2, 7.0): y = H(v); any(h[0] - .01 < (p + q) / 2 < h[1] + .01 and h[2] < y + .4 and h[3] > y for h in HO) or R.face('pl', p, q, y, y + .42, .012)
def curtain(R, a, b):                                    # 칸 1.45m: 난간살 / 유리 / 가로살 / 유리 / 가로살 / 유리. 안에 흰 기둥과 바닥판이 비친다
    n = max(2, round((b - a) / 1.45)); D0 = H(10.25); reveal(R, 'wt', a, b, D0, D0 + 9.6, 2.6); R.face('paint', a, b, D0, D0 + 9.6, -2.6, 0, '#55595b'); [R.box('paint', x, x + .7, -2.2, -1.5, D0, D0 + 9.6, '#e2e3e0', 'frl') for x in np.arange(a + 2, b - 1, 7.2)]; [R.box('paint', a, b, -2.6, -.5, D0 + v, D0 + v + .35, '#c9cac7', 'ftb') for v in (3.4, 6.5)]
    for y0, y1, k in ((0, .7, 'r'), (.75, 3.15, 'g'), (3.2, 4.9, 'l'), (4.95, 6.15, 'g'), (6.2, 7.9, 'l'), (7.95, 9.35, 'g')):
        if k == 'l': n2 = 8; [R.box('paint', a, b, -.3, -.14, D0 + y0 + (y1 - y0) * (i + .2) / n2, D0 + y0 + (y1 - y0) * (i + .2) / n2 + .07, '#eef0f0', 'ftb') for i in range(n2)]
        elif k == 'r': [R.box('paint', a, b, -.28, -.2, D0 + v, D0 + v + .06, '#eef0f0', 'ftb') for v in (.2, .42, .64)]
        else: R.face('gd' if y0 < 4 else 'gl', a, b, D0 + y0, D0 + y1, -.42); R.box('paint', a, b, -.42, -.3, D0 + (y0 + y1) / 2 - .03, D0 + (y0 + y1) / 2 + .03, WH_, 'ftb') if y0 < 4 else None
        R.box('paint', a, b, -.44, -.24, D0 + y1 - .02, D0 + y1 + .07, WH_, 'ftb')
    [R.box('paint', x - .045, x + .045, -.44, -.12, D0, D0 + 9.6, WH_, 'frl') for x in np.linspace(a, b, n + 1)]; R.box('wt', a - .15, b + .15, 0, .1, D0 + 9.6, D0 + 9.8, None, 'frltb'); R.box('pls', a, b, 0, .12, H(9.95), D0, None, 'ftb')
def eavearm(R, x): w = R.at(x); [beam('paint', w.P(w.c0, a[0], a[1]), w.P(w.c0, b[0], b[1]), .14, .16, '#b4b9bb') for a, b in (((.02, YU - 1.5), (.55, YU - 1.5)), ((.5, YU - 1.5), (.62, YU - .5)), ((.6, YU - .5), (1.3, YU + .15)))]
def upper(R, a, b, cs=(), wins=True):                    # 윗길 위쪽 벽
    hs = [(p, q, H(10.25), H(19.85)) for p, q in cs]; sq = [(x - .55, x + .55, H(21.9), H(23.1)) for p, q in cs for x in np.arange(p + 2.2, q - 1, 5.4)] if wins else []; free = []; x = a
    for p, q in [*sorted(cs), (b, b)]: p - x > 4 and free.append((x, p)); x = max(x, q)
    lw = [(u + .5, v - .5, H(y), H(y + 1.3)) for p, q in free for u, v in spans(p + .8, q - .8, 5.2) for y in (12.3, 16.1, 19.9) if v - u > 3.2] if wins else []
    holed(R, 'wt', a, b, H(10), YU + .5, hs + sq + lw); [curtain(R, p, q) for p, q in cs]; [sqwin(R, *h, 1, (), 'gl', .3, ST_) for h in sq]; [sqwin(R, *h, 3, (), 'gl', .25, WH_) for h in lw]
    R.box('paint', a, b, 0, .16, H(9.55), H(9.95), BR_, 'frltb'); [eavearm(R, x) for x in np.arange(a + 2.5, b - 1, 5.6)]
R = RR['Sc']; SX = lambda px: smid(R, px)
def pxs(R, a, b): u, v = smid(R, a), smid(R, b); return min(u, v), max(u, v)
SH = [(1447, 5.0, 'gimb', '#f3efe2'), (1414, 5.0, 'style', None), (1381, 5.4, 'solm', None), (1346, 6.0, 'sams', None), (1566, 6.8, 'hanna', '#ef7d2b'), (1724, 8.0, 'tenn', None), (1775, 6.2, None, None), (1822, 6.4, 'kit', None), (1100, 6.6, 'deal', None), (1152, 6.6, 'yoga', None), (925, 6.0, 'mar', None), (850, 6.4, 'goldspa', None), (780, 6.0, 'domae', None), (1880, 6.0, None, None), (1935, 6.0, None, None)]
ENT = [(1248, 9.0, '103'), (880, 5.0, '102'), (1990, 6.0, '105'), (1490, 4.6, '104')]
PART[0] = '상가 아랫길'
def canopy(R, a, b, y=H(4.35)):                          # 은색 팔과 당김줄에 매단 유리 차양
    for x in np.linspace(a + .3, b - .3, max(2, round((b - a) / 2) + 1)): w = R.at(x); c = w.c0; beam('paint', w.P(c, 0, y + .12), w.P(c, 1.9, y - .12), .07, .16, '#b9bec0'); beam('paint', w.P(c, .02, y + 1.15), w.P(c, 1.55, y - .02), .035, .035, '#c9cdcf'); cyl('paint', w.raw(c, .03), y + 1.05, y + 1.25, .07, .07, 8, '#b9bec0')
    for w, p, q, s in R.cut(a, b): A = [w.P(p, 1.95, y + .03), w.P(q, 1.95, y + .03), w.P(q, .05, y + .28), w.P(p, .05, y + .28)]; quad('clr', *A); quad('clr', A[1], A[0], A[3], A[2])
    [R.box('paint', a, b, o, o + .06, y + .12 - .12 * o, y + .2 - .12 * o, '#cdd2d4', 'ftkb') for o in (.6, 1.25, 1.88)]
def downS(R, a, b, shops, ents):                         # 윗길 아래 벽 + 가게
    HO = []
    for px, wd, k, aw in shops: c = smid(R, px); a + wd / 2 < c < b - wd / 2 and HO.append((c - wd / 2, c + wd / 2, H(.28), H(3.6)))
    for px, wd, n in ents: c = smid(R, px); HO.append((c - wd / 2, c + wd / 2, H(-.1), H(4.6)))
    vents = [(x, x + 2.6, H(6.3), H(8.3)) for x in np.arange(a + 4, b - 4, 9.5)]; strong(R, a, b, HO=HO + vents); [(reveal(R, 'pls', *h, .2), louver(R, *h, -.18, .17, .12)) for h in vents]
    for px, wd, k, aw in shops:
        c = smid(R, px)
        if not a + wd / 2 < c < b - wd / 2: continue
        p, q = c - wd / 2, c + wd / 2
        if k == 'hanna':                                  # 한나식빵: 주황 천막, 빵 사진 시트 다섯, 나무 문
            shopw(R, p, q, H(.28), H(3.6), col='#8b5a36', door=False); wq = R.at(c); [sign(f'bread{i}', wq, wq.c0 - wd / 2 + .8 + i * 1.28 + (1.0 if i > 2 else 0), H(.5), -.2, None, None, .01) for i in range(4)]; R.box('paint', p + 3.95, p + 4.9, -.33, -.15, H(.28), H(2.9), '#7a4a2a', 'frlt'); R.face('shop', p + 4.1, p + 4.75, H(.45), H(2.7), -.14); sign('hannadoor', wq, wq.c0 - wd / 2 + 4.42, H(2.95), -.1)
            for w, u, v, s in R.cut(p - .2, q + .2): quad('paint', w.P(u, 1.5, H(3.25)), w.P(v, 1.5, H(3.25)), w.P(v, .05, H(4.25)), w.P(u, .05, H(4.25)), None, aw); w.box('paint', u, v, 1.47, 1.5, H(2.95), H(3.25), aw, 'fk')
            [beam('paint', R.P(x, 1.5, H(3.27)), R.P(x, .05, H(4.27)), .05, .05, '#c9621c') for x in np.linspace(p - .2, q + .2, 8)]; sign(k, R, c, H(4.45), .1); canopy(R, p - .4, q + .4, H(5.6)); w_ = R.at(q + 1.0); [acunit(w_, w_.c0, H(.3) + v, .12, .95, 1.1) for v in (0, 1.1)]
        else:
            shopw(R, p, q, H(.28), H(3.6)); k and sign(k, R, c, H(3.72), .2); canopy(R, p - .3, q + .3, H(5.0))
        if k in ('sams', 'solm'): sign(k + 'ban', R, p - .55, H(.5), .1)
        if k == 'sams': sign('samswin', R, c + .9, H(.9), -.2, None, None, .01)
    for px, wd, n in ents:                               # 동 출입구: 안으로 들어간 어두운 홈, 금색 번호
        c = smid(R, px); p, q = c - wd / 2, c + wd / 2; reveal(R, 'pgd', p, q, H(-.1), H(4.6), 2.2); R.face('pgd', p, q, H(-.1), H(4.6), -2.2); R.face('shop', c - 1.6, c + 1.6, H(0), H(3.0), -2.17); frame(R, c - 1.6, c + 1.6, H(0), H(3.0), 4, (.76,), -2.17, .12, .08, '#b08d4a'); R.box('pgd', c - 2.0, c + 2.0, -2.2, -1.7, H(3.05), H(4.0), None, 'frltb'); v = R.at(c); text3(Wall(v.raw(0, -1.7), v.raw(v.L, -1.7)), n, 'CZ', v.c0, H(3.2), .85, .08, '#d8b35a', '#9a7a34'); R.box('pls', p - .35, q + .35, 0, .18, H(4.6), H(5.0), None, 'frltb'); [R.box('pls', x - .3, x + .3, 0, .18, H(-.3), H(4.6), None, 'frl') for x in (p - .05, q + .05)]
for cc, R in RUN:                                        # 아랫길을 따라 선 벽 전체
    if cc == 'Sc':
        cs = []
        for a, b in CUR: x0, x1 = sorted((P_(*R.raw(0))[0], P_(*R.raw(R.L))[0])); a, b = max(a, x0 + 3), min(b, x1 - 3); u, v = pxs(R, a, b) if b - a > 20 else (0, 0); v - u > 5 and cs.append((u, v))
        in_ = lambda px: min(abs(P_(*w.p)[0] - px) for w in R.ws) < 400 and abs(P_(*R.raw(smid(R, px)))[0] - px) < 5
        downS(R, 0, R.L, [s for s in SH if in_(s[0])], [e for e in ENT if in_(e[0])]); upper(R, 0, R.L, cs)
    elif cc == 'Sp': upper(R, 0, R.L, [(.3, R.L - .3)], False); R.face('pg', 0, R.L, H(5.2), H(10)); R.box('pls', 0, R.L, 0, .15, H(5.0), H(5.3), None, 'ftb')
    elif cc == 'Sd': downS(R, 0, R.L, [(2055, 8.0, 'gdr2', None)], []); R.box('paint', 0, R.L, 0, .16, H(9.55), H(9.95), BR_, 'frltb'); HO = [(p + .5, q - .5, H(11.6), H(20.4)) for p, q in spans(.8, R.L - .8, 7)]; s4 = [(x - .6, x + .6, H(22.4), H(23.8)) for x in np.linspace(2, R.L - 2, 4)]; holed(R, 'pg', 0, R.L, H(10), YU + .9, HO + s4); [sqwin(R, *h, 3, (.2, .4, .6, .8), 'gl') for h in HO]; [sqwin(R, *h, 2, (.5,), 'gl') for h in s4]; R.box('pls', 0, R.L, 0, .35, YU + .4, YU + .9, None, 'frltb')
    elif cc == 'Sa':                                     # 서쪽 끝: 넓은 어두운 입구와 루버, 위는 창 없는 흰 타일벽
        L = R.L; c = L * .5; op = (max(.9, c - 6.5), min(L - .9, c + 6.5), H(-.1), H(4.3)); lv = [(p + .4, q - .4, H(6.0), H(8.5)) for p, q in spans(.8, L - .8, 5.6)]; strong(R, 0, L, HO=[op] + lv); [(reveal(R, 'pls', *h, .2), louver(R, *h, -.18, .18, .12, '#9a8f80')) for h in lv]; shopw(R, *op, 1.8, k=3, col='#55504c'); upper(R, 0, L, (), False); R.box('paint', 0, L, 0, .22, H(10.3), H(10.55), BR_, 'frltb')
        [(R.box('paint', x - .45, x + .45, .1, .14, H(1.0), H(3.3), cl, 'frlk')) for x, cl in ((op[0] + 1, '#f2cf3a'), (op[0] + 2.3, '#f5f5f2'), (op[1] - 2.3, '#f2cf3a'), (op[1] - 1, '#f5f5f2'))]
    elif cc == 'Sb':                                     # 1층이 물러난 회랑 위: 흰 판 처마, 분홍돌, 타일
        R.box('wt', 0, R.L, 0, .12, H(4.45), H(5.1), None, 'frltb'); strong(R, 0, R.L, H(5.1)); u, v = pxs(R, 560, 700); upper(R, 0, R.L, [(u + 1, v - 1)] if v - u > 9 else []); n = max(2, round(R.L / 12)); [(lambda w: pcol(w.raw(w.c0, -.95), atan2(w.u[1], w.u[0]), 1.6, 1.6, H(-.3), H(4.5), [H(.7), H(1.75), H(2.8), H(3.85)]))(R.at(x)) for x in np.linspace(1.2, R.L - 1.2, n)]
flat('ceil', ARC, H(4.5), down=True, cell=16); AW = inward(ARC)
for w in AW:
    R_ = Run([w]); HO = [(p + .7, q - .7, H(.45), H(3.7)) for p, q in spans(.3, w.L - .3, 6.4)] if w.L > 5 else []; holed(R_, 'pg', 0, w.L, H(0), H(4.5), HO); [shopw(R_, *h) for h in HO]; [w.face('pl', 0, .7 if HO else w.L, H(v), H(v) + .4, .012) for v in (1.2, 2.7)]
AR = max(AW, key=lambda w: w.L); sign('goldspa', AR, AR.L * .3, H(3.75), .12, None, .7); sign('mar', AR, AR.L * .7, H(3.75), .12, None, .7)
# ── 남북 통로(이마트·GS25) ──
yc = YF + 4.75; flat('ceil', PASS, yc, down=True, cell=16); _pw = PASS.bounds; _pc = (_pw[0] + _pw[2]) / 2
for x_, d_ in ((_pw[0], 1), (_pw[2], -1)):
    a, b = (x_, _pw[1] + .1), (x_, _pw[3] - .1); w = Wall(b, a) if d_ > 0 else Wall(a, b); w = w if w.n[0] * d_ > 0 else Wall(w.q, w.p); R_ = Run([w]); HO = [(p + .5, q - .5, H(.35), H(3.75)) for p, q in spans(.5, w.L - .5, 8)]; holed(R_, 'pg', 0, w.L, H(.1), yc, HO); [shopw(R_, *h) for h in HO]; R_.box('pl', 0, w.L, 0, .06, H(4.0), H(4.9), None, 'ftb')
    for i, k in enumerate(('gs', 'roy', 'em_in', 'attic') if d_ > 0 else ('em_in', 'realty', 'admin', 'seminar')): j = min(i * 2, len(HO) - 1); j = len(HO) - 1 - j if d_ < 0 else j; sign(k, w, (HO[j][0] + HO[j][1]) / 2, H(4.0), .2)
for z in np.linspace(_pw[1] + 9, _pw[3] - 7, 7):
    for x_ in (_pw[0] + 6.5, _pw[2] - 6.5): pcol((x_, z), 0, .95, .95, H(.1), yc, [H(1.0), H(2.2), H(3.4)])
    for x_ in (_pc - 2.5, _pc + 2.5): post('paint', (x_, z), 0, 1.5, .3, yc - .08, yc - .01, '#fff8e6', 'bfrlk')
R = RR['EM']; w = R.at(R.L / 2, R.L); v = Wall(w.raw(0, -6.5), w.raw(w.L, -6.5)); v.face('pg', 0, v.L, yc, H(9.1), 0, 0, None, None, YB); flat('sof', PASS.intersection(Polygon([w.raw(-1, .5), w.raw(w.L + 1, .5), w.raw(w.L + 1, -6.5), w.raw(-1, -6.5)])), H(9.1), down=True); [Wall(w.raw(s, 0), w.raw(s, -6.5)).face('pg', 0, 6.5, yc, H(9.1)) if s < 1 else Wall(w.raw(s, -6.5), w.raw(s, 0)).face('pg', 0, 6.5, yc, H(9.1)) for s in (.05, w.L - .05)]      # 이마트 쪽 높은 입구
[sign('tennban', RUN[i][1], smid(RUN[i][1], 1752), H(5.55), .08, None, None, .02) for i in [next(i for i, (c, q) in enumerate(RUN) if c == 'Sc' and P_(*q.raw(q.L / 2))[0] > 1682)]]
PART[0] = '이마트'; sign('em_wall', v, v.L * .3, H(5.35), .12, 8.0, 2.7); sign('em_brand', v, v.L * .76, H(5.35), .12, 6.3, 2.7)
[pcol(R.raw(x, -.7), atan2(w.u[1], w.u[0]), 1.3, 1.3, H(-.2), H(8.7), [H(a) for a in (1.0, 2.8, 4.6, 6.4)]) for x in (.9, R.L * .5, R.L - .9)]; vl = [n for n, q in RUN if n == 'Sp']
R = RR['Sp']; [R.box('paint', a, b, -.35, -.25, H(4.75), H(5.2), '#4d3a2c', 'frltkb') for a, b in ((0, R.L),)]; [beam('paint', R.P(R.L / 2 + 6.6 * cos(t), -.2, H(3.5) + 1.3 * sin(t)), R.P(R.L / 2 + 6.6 * cos(t + .15), -.2, H(3.5) + 1.3 * sin(t + .15)), .1, .1, '#5a4130') for t in np.arange(0, pi, .157)]
# ── 난계로 쪽 ── 북쪽부터: 밋밋한 벽, 큰 창 두 쌍, 기둥 현관이 튀어나온 가운데, 창 한 쌍, 간판탑
R = RR['E']; L = R.L; PART[0] = '난계로 쪽'; f = lambda a: L - a      # a = 북쪽 끝에서 잰 m
pc = f(26.0); PW = 13.6; rng = lambda a, b: (f(b), f(a)); pr_ = [rng(10.2, 14.8), rng(15.2, 18.6)]; sp_ = [rng(34.2, 38.8)]; g1 = [rng(9.6, 18.8), rng(33.6, 40.2)]; sm_ = [(x - .6, x + .6, H(22.6), H(24.0)) for x in (f(11), f(13.6), f(16.6), f(34.6), f(36.5), f(38.4))]
big_ = [(a, b, H(11.8), H(20.8)) for a, b in pr_ + sp_]; low_ = [(a, b, H(.3), H(3.7)) for a, b in g1]; mid_ = [(a + .3, b - .3, H(5.9), H(10.0)) for a, b in g1]; holed(R, 'pg', 0, L, H(-.6), YU + .9, big_ + low_ + mid_ + sm_ + [(pc - PW / 2, pc + PW / 2, H(0), H(9.6))])
[sqwin(R, *h, 4, (.2, .4, .6, .8), 'gl') for h in big_]; [sqwin(R, *h, 2, (.5,), 'gl') for h in sm_]; [shopw(R, *h) for h in low_]; [sqwin(R, *h, max(3, round((h[1] - h[0]) / 1.5)), (.22, .8), 'gl', .25, '#4a4644') for h in mid_]
for a, b, d, t in ((4.2, 4.9, .16, 'pls'), (10.6, 11.0, .2, 'pls'), (21.3, 21.6, .14, 'pls'), (25.6, 26.1, .28, 'pls'), (28.5, 29.3, .5, 'pls')): R.box(t, 0, L, 0, d, H(a), H(b), None, 'frltb')
p0, p1 = pc - PW / 2, pc + PW / 2; V = R.at(pc, PW); F_ = Wall(V.raw(0, .9), V.raw(PW, .9)); Rf = Run([F_])      # 가운데 돌출부(현관 위): 세로홈 벽기둥 셋, 창 두 묶음, 활 모양 돌림
bw = [(1.5, 6.1, H(12.4), H(20.6)), (7.5, 12.1, H(12.4), H(20.6))]; bs = [(x - .5, x + .5, H(22.6), H(23.9)) for x in (2.2, 3.8, 5.4, 8.2, 9.8, 11.4)]; holed(Rf, 'pg', 0, PW, H(9.6), YU + 1.3, bw + bs); [sqwin(Rf, *h, 4, (.2, .4, .6, .8), 'gl') for h in bw]; [sqwin(Rf, *h, 2, (.5,), 'gl') for h in bs]; [F_.box('pg', a, a + .001, -.9, 0, H(9.6), YU + 1.3, None, 'rl') for a in (0, PW)]
for x in (.7, 6.8, 12.9):
    F_.box('pls', x - .55, x + .55, 0, .3, H(11.2), H(21.2), None, 'frl'); [F_.box('pgd', x - .4 + i * .2, x - .3 + i * .2, .3, .33, H(12.2), H(20.2), None, 'frl') for i in range(5)]; F_.box('pls', x - .68, x + .68, 0, .42, H(11.2), H(11.9), None, 'frltb'); F_.box('pls', x - .7, x + .7, 0, .42, H(20.9), H(21.4), None, 'frltb')
    for s in (-1, 1): q = F_.raw(x + s * .5, .36); a0_ = atan2(F_.u[1], F_.u[0]); [beam('paint', F_.P(x + s * (.5 + .22 * cos(t)), .36, H(20.55) + .22 * sin(t) + .1), F_.P(x + s * (.5 + .22 * cos(t + .6)), .36, H(20.55) + .22 * sin(t + .6) + .1), .22, .1, LT) for t in np.arange(0, 6, .6)]
for a, b in ((1.25, 6.35), (7.25, 12.35)):
    m0 = (a + b) / 2; r_ = (b - a) / 2
    for i in range(12): t0, t1 = pi * i / 12, pi * (i + 1) / 12; beam('pls', F_.P(m0 + r_ * cos(t0), .12, H(21.2) + .95 * sin(t0) + .2), F_.P(m0 + r_ * cos(t1), .12, H(21.2) + .95 * sin(t1) + .2), .36, .28)
for a, b, d in ((10.9, 11.25, .25), (24.6, 25.1, .25), (26.0, 26.5, .3), (28.9, 29.7, .6)): F_.box('pls', -.1, PW + .1, -.3, d, H(a), H(b), None, 'frltb')
PO = 3.4; G0 = Wall(V.raw(0, PO), V.raw(PW, PO)); [pcol(V.raw(x, PO - .7), atan2(V.u[1], V.u[0]), 1.3, 1.3, H(-.3), H(8.4), [H(a) for a in (.8, 2.4, 4.0, 5.6, 7.2)]) for x in (.7, 4.75, 8.85, PW - .7)]; G0.box('pg', 0, PW, -PO - .2, 0, H(8.4), H(10.2), None, 'frlb'); G0.box('pls', -.15, PW + .15, -PO, .2, H(10.2), H(10.6), None, 'frltb'); G0.box('pls', -.08, PW + .08, -.5, .1, H(8.4), H(8.75), None, 'frltb'); text3(G0, '베네치아메가몰', 'G9', PW / 2 + .6, H(8.95), 1.15, .16, '#e9ecee', '#9da2a5'); sign('m_va', G0, PW / 2 - 4.6, H(8.9), .1, 1.4, .95)
I_ = Wall(V.raw(0, -.5), V.raw(PW, -.5)); RI = Run([I_]); I_.face('pgd', 0, PW, H(-.2), H(8.6)); shopw(RI, .5, PW - .5, H(0), H(3.6), .01, k=1); [sign('redwin', I_, x, H(4.3), .06, 4.0, 3.7) for x in (2.6, 6.8, 11.0)]; [I_.box('paint', x - .06, x + .06, 0, .16, H(4.0), H(8.2), '#3c2a24', 'frl') for x in (.5, 4.7, 8.9, 13.1)]; quad('gran', V.P(0, PO, H(0) + .28), V.P(PW, PO, H(0) + .28), V.P(PW, -.5, H(0) + .28), V.P(0, -.5, H(0) + .28), ((0, 0), (2.8, 0), (2.8, .8), (0, .8)))
b_ = f(40.3); HC = [(.5, 2.0, H(.3), H(3.6))]; [R.box('paint', x, x + .1, .06, .2, H(4.6), H(11.0), '#4a4d50', 'frltb') for x in (.25, 4.55)]
for i, k in enumerate(('t1', 't2', 't3', 't4', 't5', 't6', 't7', 't8')): sign(k, R, 2.4, H(10.3) - i * .78 - (.24 if i > 3 else 0), .2)
for k, a, y, kw in (('pari', 14.2, 3.85, {}), ('pari2', 14.2, 2.9, dict(o=-.1)), ('maeiran', 11.4, 10.1, {}), ('yukhoe', 17.0, 10.1, {}), ('kalbiwin', 14.2, 6.3, dict(o=-.1)), ('kim', 35.4, 3.85, {}), ('dent3', 37.0, 10.0, {}), ('kyung2', 5.0, 5.2, {}), ('ads', 5.0, 1.2, {})): sign(k, R, f(a), H(y), kw.get('o', .2))
sign('m_pb', R, f(14.2) + 4.6, H(3.9), .24, .8, .8); sign('woori', G0, 3.6, H(7.3), .06, 5.0, .8); sign('em_e', G0, PW - 3.6, H(7.3), .06, 5.0, .8); sign('m_woori', G0, .6, H(7.35), .1, .7, .7); text3(R, 'tempo coffee', 'NU', 6.9, H(4.95), .8, .14, '#ffffff', '#c9cccd', .1, 0, 3.6)
# 나무 가로살 발코니(북쪽 벽 위)
[R.box('paint', f(9.0), f(1.2), .1, .18, H(7.0) + i * .2, H(7.0) + i * .2 + .11, '#9a6a45', 'frltb') for i in range(12)]; [R.box('paint', x, x + .1, 0, .12, H(6.9), H(9.5), '#6d4a30', 'frl') for x in np.linspace(f(9.0), f(1.3), 5)]
# ── 윗길에서 상가로 들어가는 문루 두 곳 ── 벽에서 아랫길 위를 건너 나온 분홍 3층 문
PART[0] = '아파트'; yd = YD; BRG = []
for px, hw in GATE_S:
    R = RR['Sc']; s0 = min(((abs(P_(*q.raw(smid(q, px)))[0] - px), i) for i, (c, q) in enumerate(RUN) if c == 'Sc'))[1]; R = RUN[s0][1]; x0 = smid(R, px); V = R.at(x0, 10.6); GW = V.L; DP = 7.4; F_ = Wall(V.raw(0, DP), V.raw(GW, DP)); Rf = Run([F_]); d = lambda v: yd + v; c = GW / 2
    F_.face('pg', 0, GW, d(-1.1), d(0)); ho = [(c - 3.5, c + 3.5, d(0), d(3.4))] + [(c + s * 1.75 - 1.5, c + s * 1.75 + 1.5, d(a), d(b)) for s in (-1, 1) for a, b in ((5.5, 6.9), (8.1, 9.8), (11.6, 14.1))]; holed(Rf, 'pg', 0, GW, d(0), d(15.0), ho)
    for h in ho[1:]:
        reveal(Rf, 'pg', *h, .55); vrail(Rf, h[0], h[1], h[2], .85, -.3); Rf.box('pls', h[0] - .15, h[1] + .15, 0, .12, h[2] - .2, h[2], None, 'frltb'); Rf.box('pls', h[0] - .15, h[1] + .15, 0, .1, h[3], h[3] + .18, None, 'frltb'); [Rf.box('pls', x - .18, x + .18, -.55, -.1, h[2], h[3], None, 'frl') for x in ((h[0] + h[1]) / 2,)]
    F_.face('paint', .4, GW - .4, d(5.2), d(14.4), -3.0, 0, '#3a302c'); F_.face('pgd', .4, GW - .4, d(-.1), d(3.6), -6.2)
    for y in (5.2, 7.9, 11.2): F_.box('conc', .4, GW - .4, -3.0, -.5, d(y) - .25, d(y), None, 'ftb')
    for s, rv in ((0, 1), (GW, -1)): v = Wall(V.raw(0, 0), V.raw(0, DP)) if rv > 0 else Wall(V.raw(GW, DP), V.raw(GW, 0)); v.face('pg', 0, v.L, d(-1.1), d(15.0), 0, 0, None, None, YB); [v.box('pls', 0, v.L, 0, t, d(a), d(b), None, 'frltb') for a, b, t in ((3.5, 3.9, .15), (4.75, 5.1, .2), (10.4, 10.8, .15))]; Rv = Run([v]); [(reveal(Rv, 'pg', *h, .02), v.face('gd', h[0], h[1], h[2], h[3], .02), frame(Rv, *h, 2, (.5,), .02, .08, .08, WH_)) for h in ((2.6, 4.8, d(6), d(9)), (2.6, 4.8, d(11.6), d(14)))]
    reveal(Rf, 'pgd', c - 3.5, c + 3.5, d(0), d(3.4), 6.2); F_.box('pgd', c - .35, c + .35, -6.2, -.4, d(0), d(3.4), None, 'frl')
    F_.box('pl', -.08, GW + .08, -.4, .14, d(3.5), d(4.85), None, 'frltb'); F_.box('pls', -.15, GW + .15, -.4, .24, d(4.85), d(5.1), None, 'frltb'); text3(F_, '롯데캐슬 베네치아', 'G7', c + .5, d(3.82), .68, .1, '#ffffff', '#b9bcbe', .14); sign('m_gate', F_, c - 3.35, d(3.72), .18, .95, .85)
    for x in (.55, c, GW - .55): F_.box('pls', x - .42, x + .42, 0, .16, d(5.1), d(15.0), None, 'frl')
    for a, b, t in ((10.4, 10.75, .24), (15.0, 15.4, .3), (15.4, 15.9, .6)): F_.box('pls', -t, GW + t, -.6, t, d(a), d(b), None, 'frltb')
    a, b, y0, y1 = -.6, GW + .6, d(15.9), d(18.4); tri('pg', F_.P(a, .3, y0), F_.P(b, .3, y0), F_.P(c, .3, y1), ((0, .33), (1.6, .33), (.8, 0))); [beam('pls', F_.P(p, .35, y0 + .25), F_.P(c, .35, y1 + .3), .75, .32) for p in (a, b)]; F_.box('pgd', c - .5, c + .5, .3, .34, d(16.35), d(17.35), None, 'f'); panel(F_, c - .65, c + .65, d(16.2), d(17.5), .3, .14, .1)
    for p, q in ((a, c), (c, b)): h0, h1_ = (y0, y1) if p == a else (y1, y0); quad('paint', F_.P(p, .6, h0 + .28), F_.P(q, .6, h1_ + .28), F_.P(q, -DP, h1_ + .28), F_.P(p, -DP, h0 + .28), None, '#b9a399')
    for p, q in ((0, 0),): tri('pg', F_.P(b, -DP, y0), F_.P(a, -DP, y0), F_.P(c, -DP, y1), ((0, .33), (1.6, .33), (.8, 0)))
    for i, x in enumerate(np.linspace(c - 3.0, c + 3.0, 5)): q = F_.raw(x, 1.2); cyl('paint', q, d(0), d(.95), .07, .07, 10, '#c9cdcf')
    sign('gatenote', F_, GW - .9, d(.9), .06, 1.2, 1.8); floortext('정문', F_.raw(c, 3.0), atan2(F_.u[1], F_.u[0]), .8, '#f2cf3a') if False else None
    br = Polygon([V.raw(0, 0), V.raw(0, 20), V.raw(GW, 20), V.raw(GW, 0)]).difference(POD).difference(SLAB).intersection(MAIN).difference(R_U.buf(.2)); bb = [g for g in geoms(br, 3) if g.distance(Point(V.raw(GW / 2, 3))) < 12]
    for g in bb: flat('gran', g, yd + .01, cell=10); flat('conc', g, yd - 1.05, down=True)
# ── 처마·옥상 ── 얇은 은회색 금속 처마: 앞이 둥글게 처지고 벽과 사이가 벌어진다
EO = ('NB0', 'NB1', 'TW', 'TE', 'HM', 'EM', 'Sa', 'Sb', 'Sc', 'Sp')
for cc, R in RUN:
    if cc not in EO: continue
    o1, y0 = (2.6, YU + 1.05) if cc in ('TW', 'TE', 'HM', 'EM', 'NB0', 'NB1') else (1.7, YU + .35); prof = [(-.4, y0 + .62), (o1 * .55, y0 + .62), (o1 * .9, y0 + .5), (o1, y0 + .28), (o1 * .94, y0 + .02), (o1 * .55, y0 - .02), (-.4, y0 + .1)]; cs = ['#dfe3e4', '#d9dddf', '#cdd2d4', '#b9bec0', '#878c8e', '#74797b']
    N_ = [w.n for w in R.ws]; jt = [N_[0]] + [(a + b) / np.linalg.norm(a + b) / max(.5, np.linalg.norm(a + b) / 2) for a, b in zip(N_, N_[1:])] + [N_[-1]]      # 꺾이는 자리를 이어 붙인다
    for i, w in enumerate(R.ws):
        q = lambda e, o, y: (lambda p, j: (X(p[0] + jt[j][0] * o * S), y, Z(p[1] + jt[j][1] * o * S)))(w.q if e else w.p, i + e); [quad('paint', q(0, b[0], b[1]), q(1, b[0], b[1]), q(1, a[0], a[1]), q(0, a[0], a[1]), None, c_) for a, b, c_ in zip(prof, prof[1:], cs)]
    for e, j, w in ((0, 0, R.ws[0]), (1, -1, R.ws[-1])): p = w.q if e else w.p; P = [(X(p[0] + jt[j][0] * o * S), y, Z(p[1] + jt[j][1] * o * S)) for o, y in prof]; [tri('paint', *((P[0], P[k], P[k + 1]) if s_ else (P[0], P[k + 1], P[k])), None, '#a5aaac') for k in range(1, 6) for s_ in (0, 1)]
    R.box('paint', 0, R.L, -.25, -.02, YU + .2, y0 + .1, '#3c3f41', 'f'); [R.box('paint', x - .05, x + .05, -.05, .05, YU + .1, y0 + .1, '#b9bec0', 'frl') for x in np.arange(1, R.L, 2.8)]
for w in walls(POD): w.back('wt', 0, w.L, YU, YU + 1.3, -.35); w.box('wt', 0, w.L, -.36, 0, YU + 1.2, YU + 1.35, None, 'tf')
YG_ = YU + .3; flat('roofc', POD.buffer(-.3), YU + .1, cell=30); _gr = POD.buffer(-4.5).difference(TALL.buffer(3.5)); flat('grass', _gr, YG_, cell=14)
for l, w in ((L_((420, 840), (560, 820), (700, 860), (800, 920), (960, 900), (1020, 940)), 2), (L_((900, 620), (960, 700), (980, 800), (1020, 900)), 2), (L_((1290, 560), (1330, 660), (1380, 760), (1450, 860), (1518, 940)), 2), (L_((1700, 600), (1760, 690), (1740, 800), (1680, 900), (1540, 930)), 2), (L_((1860, 640), (1960, 690), (2040, 760), (2080, 900)), 2)): flat('chk', l.buffer(w, join_style=1).intersection(_gr), YG_ + .05)
for c, r_ in (((1000, 790), 7), ((1400, 720), 7), ((1740, 690), 6), ((680, 930), 5)): flat('chk', Point(D(*c)).buffer(r_ + 2).intersection(_gr), YG_ + .06); flat('tile', Point(D(*c)).buffer(r_ - 2).intersection(_gr), YG_ + .08)
_in = POD.buffer(-2.2).exterior; PL = [tuple(_in.interpolate(s).coords[0]) for s in np.arange(0, _in.length, 4)]; PL.append(PL[0]); _ng = [i for i, p in enumerate(PL) if TALL.distance(Point(p)) > 1.5 and not box(*VAULT.buffer(14).bounds).contains(Point(p))]
for i in _ng:                                            # 옥상 가장자리 화단: 울타리와 늘어진 덩굴
    if (i + 1) in _ng and i + 1 < len(PL): hedge([PL[i], PL[i + 1]], 1.3, 1.9 + .35 * sin(i * 1.7), lambda x, z: YG_)
    i % 4 == 0 and tree(PL[i], YG_, _r.uniform(5, 6.5), 'op'[i % 8 == 0])
_k = 0; b = POD.bounds
for _ in range(900):
    p = Point(_r.uniform(b[0], b[2]), _r.uniform(b[1], b[3]))
    if _gr.buffer(-2.5).contains(p): tree((p.x, p.y), YG_, _r.uniform(5, 7), 'oopr'[_k % 4], 17); _k += 1
# ── 북쪽·모서리 간판 ──
def sgp(k, cc, px, py, y, o=.2, **kw): R = RR[cc]; sign(k, R, smid(R, px, py), H(y), o, **kw)
PART[0] = '북쪽 가게'; R = RR['C1']; f = lambda v: R.L * v; c1 = lambda px, py: smid(R, px, py)
for k, px, py, y, o in (('realty', 300, 920, 3.75, .2), ('admin', 290, 990, 3.75, .2), ('ibkbar', 320, 890, 4.55, .14), ('dent1', 292, 940, 8.9, .05), ('pila', 288, 975, 4.45, .25), ('dentbar', 350, 1062, 3.75, .2), ('food1', 290, 985, 5.75, .14), ('food1', 300, 920, 5.75, .14)): sign(k, R, c1(px, py), H(y), o)
text3(R, '베네치아메가몰', 'G9', c1(296, 1018), H(4.4), 1.05, .2, '#ffffff', '#b5b8ba', .22); sign('m_va', R, c1(296, 1018) - 4.6, H(4.3), .32, 1.5, 1.05); sign('m_ibk', R, c1(320, 890) - 2.9, H(4.4), .2); text3(R, 'IBK기업은행 청계7가', 'NK', c1(320, 890) + .6, H(4.62), .5, .05, '#ffffff', '#d0d4dd', .15)
for k, px, py, y in (('spaban', 312, 1034, .6), ('bowlban', 306, 1024, .6), ('ibkad1', 330, 880, .6), ('ibkad2', 345, 867, .6)): sign(k, R, c1(px, py), H(y), .06, None, None, .02)
sign('gate05', R, c1(300, 1008), H(3.1), .3)
for k, cc, px, y in (('domae', 'NB0', 520, 3.75), ('alice', 'NB0', 470, 3.75), ('comp', 'PW', 578, 3.75), ('cu', 'PW', 618, 3.75), ('manna', 'TW', 760, 4.5), ('gdr1', 'TW', 850, 4.5), ('ghfit', 'TW', 975, 4.5), ('styles', 'TE', 1262, 4.5), ('lee', 'TE', 1345, 4.5), ('leewin', 'TE', 1345, 1.2), ('seminar', 'TE', 1520, 11.3), ('shabu', 'PE', 1745, 3.75), ('sbux', 'PE', 1818, 3.75), ('kyung1', 'PE', 1725, 10.35), ('attic', 'PE', 1800, 10.35), ('kit', 'NB1', 1888, 3.75), ('deal', 'NB1', 1945, 3.75), ('yoga', 'NB1', 1880, 9.9), ('dent2', 'NB1', 1950, 9.9), ('kal', 'C2', 2010, 3.75), ('em_gate', 'C2', 2052, 3.72), ('pharm', 'C2', 2080, 3.75), ('gdr2', 'C2', 2040, 9.6)): sgp(k, cc, px, None, y, .62 if cc in ('TW', 'TE') and y < 9 and k != 'leewin' else -1.4 if k == 'leewin' else .22)
sgp('goldspa', 'PW', 600, None, 10.4, .15); sgp('gate04', 'HM', 660, None, 4.3, .1); _b = RR['PE'].L / round(RR['PE'].L / 6.6); sign('shabudoor', RR['PE'], _b * (int(smid(RR['PE'], 1700) / _b) + .5), H(.4), -.1, _b - 1.1, 3.05, .1)
for i, px in enumerate((1865, 1905, 1950)): sgp(f'skin{i}', 'NB1', px, None, 6.4, .02, th=.02)
R = RR['C2']; cc_ = smid(R, 2072, 618); text3(R, '베네치아메가몰', 'G9', cc_ + .8, H(27.0), 1.9, .3, '#f2f4f5', '#a9adaf', .05); sign('m_va', R, cc_ - 7.6, H(26.9), .2, 2.6, 1.8); R = RR['C1']; cc_ = c1(300, 910); text3(R, '베네치아메가몰', 'G9', cc_ + .8, H(27.0), 1.9, .3, '#f2f4f5', '#a9adaf', .05); sign('m_va', R, cc_ - 7.6, H(26.9), .2, 2.6, 1.8)
# 북서 이마트 표지탑: 여섯모 상자 여덟 단
PART[0] = '북서 표지탑'; p = D(268, 905); y = g_(*p); cyl('paint', p, y - .1, y + .75, 1.35, 1.35, 6, '#1c1c1e')
for j, (k, h) in enumerate((('p_va', .95), ('p_ibk', .95), ('p_spa2', .95), ('p_dent', .95), ('p_golf', .95), ('p_spa', .95), ('p_em', .95))):
    yy = y + .8 + j * 1.02; cyl('paint', p, yy, yy + 1.0, 1.25, 1.25, 6, SG[k]['bg']); cyl('paint', p, yy + .96, yy + 1.03, 1.3, 1.3, 6, '#c9ccce')
    for i in range(6): a = pi / 3 * i + pi / 6; sign(k, cw((p[0] + 1.085 * cos(a) * S, p[1] + 1.085 * sin(a) * S), a - pi / 2, 1.25), .625, yy + .08, .02, 1.2, .8, .01)
for i in range(6): a = pi / 3 * i + pi / 6; sign('p_base', cw((p[0] + 1.17 * cos(a) * S, p[1] + 1.17 * sin(a) * S), a - pi / 2, 1.3), .65, y + .12, .02, 1.25, .45, .01)

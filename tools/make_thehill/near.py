# 한남더힐 둘레 건물: 대사관 쪽 블록(독서당로29길~독서당로)과 코트빌라 쪽(독서당로35길). 거리뷰(2026년 6·9월)를 보고 만든다
# 모두 원점 (OX, OZ), y 0 = raw 0. SG(이름, 벽 틀, 가운데 u, 아래 y, 높이, 튀어나온 만큼)에 간판 자리를 모은다
import random
from layout import *; from bld import *
SG = []; T_ = {}
def start(k): T_[k] = Mesh(); return T_[k]
def loc_(k): w, f, h = NB[k]; return cw([np.array((X(p[0]), Z(p[1]))) for p in w]), f, h / S
def nrm(G, d): return G.n @ unit(d) > .72
def body(M, Q, y0, H, m, fn, base=2.):                   # 변마다 fn(G, i) → 창 목록 [(종류, u0, u1, y0, y1, 난간)]. 창 없는 벽은 그대로
    for i, (a, b) in enumerate(zip(Q, Q[1:] + Q[:1])):
        G = Fr(M, a, b, y0); W = fn(G, i) or []; mm = m; G.wall(mm, 0, G.L, -base, H, [w[1:5] for w in W]); [G.win(w[0], *w[1:5], .2, rail=w[5] if len(w) > 5 else None, r=R_) for w in W]
R_ = random.Random(5)
def grid(G, kind, w, h, gap, F, fh, y=.9, off=1., rail=None, skip0=False): n = int((G.L - 2 * off + gap) // (w + gap)); s = (G.L - n * w - (n - 1) * gap) / 2; return [(kind, s + i * (w + gap), s + i * (w + gap) + w, f * fh + y, f * fh + y + h, rail) for f in range(1 if skip0 else 0, F) for i in range(max(0, n))]
def roof(M, Q, y, top='conc', h=.7, m='paint', col='#e6e3dc'): flat(M, top, Q, y); parapet(M, Q, y, h, .28, m, col)
def boxes(M, Q, y, n=3, seed=1):                         # 옥상 실외기·계단탑
    r = random.Random(seed); a, b, c, d = Q[0], Q[1], Q[2], Q[3 % len(Q)]
    for i in range(n): s, t = r.uniform(.25, .75), r.uniform(.25, .75); p = (a * (1 - s) + b * s) * (1 - t) + (d * (1 - s) + c * s) * t; ibox(M, p, b - a, r.uniform(.5, 1.0), r.uniform(.4, .8), y, y + r.uniform(.8, 1.5), 'paint', '#c6c9cb')
# ══ 말레이시아대사관과 옆집들 ══
M = start('embassy'); Q, F, y = loc_('b_mal'); H = 9.6
body(M, Q, y, H, 'bkc', lambda G, i: grid(G, 'w3' if nrm(G, (1, 0)) or nrm(G, (0, 1)) else 'w2', 2.6, 1.6, 1.1, 3, 3.1, 1.0, 1.4))
Qo = inset(Q, -1.5); q2 = inset(Q, 5.5); yt = y + H; V = lambda p, h: (p[0], h, p[1])      # 회색 골판 모임지붕, 가운데는 옥상 마당
for a, b, c, d in zip(Qo, Qo[1:] + Qo[:1], q2[1:] + q2[:1], q2): L = np.hypot(*(b - a)) / 2.4; M.quad('zinc', V(a, yt - .5), V(b, yt - .5), V(c, yt + 2.6), V(d, yt + 2.6), uv=((0, 3), (L, 3), (L * .7, 0), (L * .3, 0))); Fr(M, a, b).q('paint', 0, np.hypot(*(b - a)), yt - .85, yt - .5, 0, '#77797d')
flat(M, 'paint', Qo, yt - .85, False, '#a9a69f'); [Fr(M, b, a).q('conc', 0, np.hypot(*(b - a)), yt + .2, yt + 2.6) for a, b in zip(q2, q2[1:] + q2[:1])]; flat(M, 'copper', q2, yt + .2); ibox(M, sum(q2) / 4, q2[1] - q2[0], 4.2, 3.6, yt + .2, yt + 2.3, 'paint', '#eef0ee')
for i in range(4): G = Fr(M, Q[i], Q[(i + 1) % 4], y); [G.box('paint', u - .18, u + .18, 0, H - .9, 0, .22, '#e9e4d8', 'flr') for u in np.arange(3.4, G.L - 2, 7.2)]
p = (Q[2] + Q[3]) / 2; fl = np.array(c2((1996, 596))); fl = np.array((X(fl[0]), Z(fl[1])))
for k_, c_ in ((0, '#c8202c'), (2.2, '#1d3d8f')): M.bar('metal', (fl[0] - 3 - k_, y - .5, fl[1] - 1), (fl[0] - 3 - k_, y + 9, fl[1] - 1), .05, '#e8eaec', 5); M.quad('paint', (fl[0] - 3 - k_, y + 7.6, fl[1] - 1), (fl[0] - 1.5 - k_, y + 7.4, fl[1] - .8), (fl[0] - 1.5 - k_, y + 8.6, fl[1] - .8), (fl[0] - 3 - k_, y + 8.8, fl[1] - 1), col=c_)
Q, F, y = loc_('b_villa'); body(M, Q, y, 9.4, 'paint', lambda G, i: grid(G, 'w2', 1.8, 1.5, 1.2, 3, 3., .9)); roof(M, Q, y + 9.4, 'paint', .8); ibox(M, sum(Q) / len(Q), Q[1] - Q[0], 2.6, 2.2, y + 9.4, y + 12, 'paint', '#f2f2ef'); [Fr(M, a, b, y).box('paint', .2, 1.1, 0, 9.4, 0, .1, '#4f8fb8', 'flr') for a, b in zip(Q, Q[1:])][:0]
Q, F, y = loc_('b_deck'); body(M, Q, y, 6.2, 'bkt', lambda G, i: grid(G, 'w2', 1.9, 1.5, 1.6, 2, 3., .9)); gable(M, Q, y + 6.2, 1.9, 'slate', .7, hip=3)
def pergola(c0, u, hx, hz, y, n, col='#6e6a66'):
    u = unit(u); v = np.array((-u[1], u[0])); c0 = np.array((X(c2(c0)[0]), Z(c2(c0)[1])))
    for s in (-1, 1):
        for t in (-1, 1): p = c0 + u * hx * s + v * hz * t; M.bar('paint', (p[0], y, p[1]), (p[0], y + 2.9, p[1]), .09, col, 4)
    for i in range(n): p = c0 + u * hx * (2 * i / (n - 1) - 1); ibox(M, p, v, hz + .4, .07, y + 2.9, y + 3.1, 'paint', col)
pergola((1885, 660), (1, -.3), 8, 3.2, 2.6 / S, 18); pergola((1912, 640), (.25, 1), 7, 3.6, 4.2 / S, 14, '#8a8e92')
# ══ 리플레이스 한남: 크림색 가는 벽돌, 구멍 벽돌, 넓은 유리 ══
M = start('replace')
def perfb(G, u0, u1, y0, y1): [G.q('glsd', u0 + .12 + i * .46, u0 + .4 + i * .46, y0 + .1 + j * .42, y0 + .36 + j * .42, .03) for i in range(int((u1 - u0) / .46)) for j in range(int((y1 - y0) / .42))]
for k, hh in (('b_r1', 7.0), ('b_r2', 10.4), ('b_r3', 11.2), ('b_r4', 11.0)):
    Q, F, y = loc_(k)
    def fn(G, i, k=k, hh=hh):
        W = []
        if nrm(G, (-1, 0)) or nrm(G, (-.8, .5)): W = [('cw', 1.2, G.L * .42, 4.2, 7.2), ('band', G.L * .55, G.L - 1.4, hh - 2.6, hh - 1.5)]
        elif nrm(G, (0, 1)): W = [('shop', G.L * .2, G.L * .5, .2, 3.2), ('w3', G.L * .58, G.L - 1.6, 4.6, 6.6)]
        elif nrm(G, (1, 0)): W = [] if k == 'b_r3' else [('w2', 2, 4, 4.4, 6.2), ('w1', G.L - 3, G.L - 2, 4.4, 6.2)]
        elif G.L > 9: W = [('fs', G.L * .3, G.L * .7, 4.2, 6.8)]
        return [w for w in W if w[2] - w[1] > .5 and w[4] < hh - .5]
    body(M, Q, y, hh, 'bkc', fn); roof(M, Q, y + hh, 'zincl', .5, 'bkc', None); boxes(M, Q, y + hh, 4, len(k) + int(hh))
    for a, b in zip(Q, Q[1:] + Q[:1]):
        G = Fr(M, a, b, y)
        if (nrm(G, (-1, 0)) or nrm(G, (-.8, .5))) and G.L > 9: perfb(G, G.L * .6, G.L * .6 + 4.2, .9, 3.4)
        if nrm(G, (1, 0)) and k in ('b_r2', 'b_r3') and G.L > 8: M.quad('mural', G.p(.1, -1.2, .04), G.p(G.L - .1, -1.2, .04), G.p(G.L - .1, 3.4, .04), G.p(.1, 3.4, .04), uv=((0, 1), (1, 1), (1, 0), (0, 0)))
        if k == 'b_r4' and nrm(G, (-.8, .6)): G.box('paint', 1.0, G.L - 1.2, 1.6, hh - .6, 0, .12, '#f4f3f0'); SG.append(('s_ad', G, G.L * .5 - .1, 2.2, hh - 3.4, .14))
        if k == 'b_r3' and nrm(G, (0, 1)): G.box('paint', -.3, G.L * .7, 3.4, 3.75, 0, 3.4, '#e9e5dd', 'flrtb')
        if k == 'b_r3' and nrm(G, (-1, 0)): SG.append(('s_rep', G, G.L * .26, 2.2, .5, .05))
# ══ 독서당로 앞줄 ══
M = start('shops'); Q, F, y = loc_('b_cafe')             # 모퉁이 흰 건물: 1층 유리 가게, 위는 흰 판
def fn(G, i): return ([('shop', .5 + j * 3.3, 3.6 + j * 3.3, .25, 3.5) for j in range(int((G.L - 1) // 3.3))] if not nrm(G, (-.7, -.7)) else []) + ([('w2', G.L - 3, G.L - 1.4, 8, 9.7)] if nrm(G, (.7, .7)) else [])
body(M, Q, y, 11.4, 'st', fn); roof(M, Q, y + 11.4, 'zincl', .5)
for a, b in zip(Q, Q[1:] + Q[:1]):
    G = Fr(M, a, b, y); G.box('paint', 0, G.L, 3.7, 3.95, 0, .25, '#f2f2f0')
    if nrm(G, (.7, .7)) or nrm(G, (-.7, .7)): SG.append(('s_cafe', G, G.L * .5, 9.3, 1.1, .05))
    if nrm(G, (.7, .7)): [G.box('deck', .5 + i * 3, 2.6 + i * 3, .0, .45, 1.6, 2.2) for i in range(3)]
Q, F, y = loc_('b_scaf'); body(M, Q, y, 13.2, 'dstone', lambda G, i: grid(G, 'cw', 3.4, 2.6, .5, 4, 3.3, .35, .6)); roof(M, Q, y + 13.2, 'copper', .6); boxes(M, Q, y + 13.2, 3, 2)
Q, F, y = loc_('b_style')                                # 얼룩무늬 돌 띠 + 유리 띠 5층, 옥상 철골 틀
for a, b in zip(Q, Q[1:] + Q[:1]):
    G = Fr(M, a, b, y); front = nrm(G, (.75, .65)); G.q('dstone', 0, G.L, -2, .6)
    for f in range(4): n = max(1, round(G.L / 2.6)); [G.glass('fs' if f else 'shop', G.L * j / n, G.L * (j + 1) / n, f * 3.5 + .6, f * 3.5 + 3.0, -.15 if front else 0, r=R_) for j in range(n)]; G.box('marb' if front else 'dstone', 0, G.L, f * 3.5 + 3.0, f * 3.5 + 4.1, -.2, .12, None, 'flrtb')
    for j in range(7): M.bar('paint', G.p(G.L * j / 6, 15, 0), G.p(G.L * j / 6, 18, 0), .07, '#3c3e40', 4)
    M.bar('paint', G.p(0, 18, 0), G.p(G.L, 18, 0), .09, '#3c3e40', 4)
    if front: SG.append(('s_style', G, G.L * .5, 3.2, .62, .16)); G.box('conc', G.L * .08, G.L * .45, -.6, .55, 0, .3, '#9a9a98')
flat(M, 'deck', Q, y + 14.9); ibox(M, sum(Q) / 4, Q[1] - Q[0], 3, 2.4, y + 14.9, y + 17.6, 'dstone')
Q, F, y = loc_('b_brick')                                # 벽돌 틀에 큰 유리
def fn(G, i): return ([('cw', 1.2 + j * (G.L - 2.4) / 3, 1.2 + (j + 1) * (G.L - 2.4) / 3, 3.4 + f * 3.4, 6.7 + f * 3.4) for j in range(3) for f in (0, 1)] + [('w1', 2 + j * 3.1, 2.7 + j * 3.1, .8, 2.4) for j in range(int((G.L - 3) // 3.1))]) if nrm(G, (.9, .3)) or nrm(G, (.3, .9)) else grid(G, 'w2', 1.7, 1.5, 2., 3, 3.3)
body(M, Q, y, 11.2, 'bkb', fn); roof(M, Q, y + 11.2, 'deck', .9, 'bkb', None, ); boxes(M, Q, y + 11.2, 3, 4)
Q, F, y = loc_('b_grap')                                 # 콘크리트 벽 + 청록 유리, 붉은 세로 현수막
def fn(G, i): return [('cw', .8 + j * (G.L - 1.6) / 7, .8 + (j + 1) * (G.L - 1.6) / 7, 2.9 + f * 3.3, 6.1 + f * 3.3) for j in range(7) for f in range(3)] if nrm(G, (-.2, 1)) else grid(G, 'w2', 1.8, 1.4, 2.4, 4, 3.3) if nrm(G, (.2, -1)) else []
body(M, Q, y, 13.6, 'concw', fn); roof(M, Q, y + 13.6, 'conc', .7); I = inset(Q, 5); slab(M, I, y + 13.6, y + 16.4, 'paint', 'deck', '#6a6c6e', False)
for a, b in zip(Q, Q[1:] + Q[:1]):
    G = Fr(M, a, b, y)
    if nrm(G, (1, .2)): [(G.box('paint', u - .75, u + .75, 3.0, 12.6, 0, .08, '#c9261f'), SG.append(('s_grap', G, u, 7.2, 1.0, .1))) for u in (2.2, G.L - 2.2)]; G.box('paint', G.L * .3, G.L * .7, -.3, 3.0, 0, .05, '#2b2c2e', 'f')
Q, F, y = loc_('b_red')                                  # 빨간 바깥계단이 달린 좁은 흰 건물
for a, b in zip(Q, Q[1:] + Q[:1]):
    G = Fr(M, a, b, y); long_ = G.L > 12; G.q('paint', 0, G.L, -2, 3.4, -.6 if not long_ else 0, '#a8302a')
    hs = [('w3', G.L * .1 + j * 5, G.L * .1 + j * 5 + 2.6, 4.6 + f * 3.3, 6.4 + f * 3.3) for j in range(int(G.L * .8 // 5)) for f in range(3)] if long_ else [('fs', .7, G.L - .7, 3.9 + f * 3.3, 6.5 + f * 3.3, 'bar') for f in range(3)]; G.wall('paint', 0, G.L, 3.4, 14, [h[1:5] for h in hs], 0, '#f6f5f2'); [G.win(*h[:5], .3, rail=h[5] if len(h) > 5 else None, rc='#b43a32', r=R_) for h in hs]
    if nrm(G, (-.7, .6)) or nrm(G, (-.8, .5)) and not long_:
        for f in range(3): yy = 3.4 + f * 3.3; G.box('paint', .2, G.L - .2, yy, yy + .16, 0, 2.2, '#a8302a', 'flrtb'); G.rail(.2, G.L - .2, yy + .16, 1.0, 2.15, 'bar', '#a8302a'); M.quad('paint', G.p(.3, yy, 2.2), G.p(1.4, yy, 2.2), G.p(G.L - .4, yy + 3.3, 1.1), G.p(G.L - 1.5, yy + 3.3, 1.1), col='#8f2822')
    if not long_: G.glass('shop', .3, G.L - .3, 0, 2.9, -.55)
roof(M, Q, y + 14, 'paint', .6)
c = np.array((X(c2((1748, 922))[0]), Z(c2((1748, 922))[1]))); ibox(M, c, (.6, 1), 1.9, 1.2, y - .4, y + 2.3, 'paint', '#b3332c'); G = Fr(M, c + (-1.6, .5), c + (-.4, 2.4), y); 
# ══ 서울독일학교와 안마당 ══
M = start('dsc'); Q, F, y = loc_('b_dsc'); body(M, Q, y, 10.4, 'zincl', lambda G, i: grid(G, 'w3', 2.8, 1.7, 1.2, 3, 3.3)); roof(M, Q, y + 10.4, 'zincl', .5); ibox(M, sum(Q) / 4, Q[1] - Q[0], 2.6, 3, y + 10.4, y + 11, 'gls'); G = [Fr(M, a, b, y) for a, b in zip(Q, Q[1:] + Q[:1])]; [(SG.append(('s_dsc', g, g.L * .5, 3.0, .6, .05)), g.box('paint', .5, g.L - .5, 2.7, 2.9, 0, 2.2, '#d7d9da')) for g in G if nrm(g, (0, 1))]
Q, F, y = loc_('b_green'); body(M, Q, y, 7.2, 'bkr', lambda G, i: grid(G, 'w2', 1.9, 1.5, 1.4, 2, 3.3)); roof(M, Q, y + 7.2, 'paint', .6); flat(M, 'paint', inset(Q, .35), y + 7.26, True, '#3f9c84'); boxes(M, Q, y + 7.2, 2, 6)
Q, F, y = loc_('b_cont'); body(M, Q, y, 3.2, 'paint', lambda G, i: grid(G, 'w2', 1.6, 1.1, 1.4, 1, 3., 1.)); roof(M, Q, y + 3.2, 'zincl', .1)
# ══ 코트빌라: 긴 3층, 회색 박공 ══
M = start('court'); Q, F, y = loc_('a_court')
body(M, Q, y, 9.6, 'bkb', lambda G, i: grid(G, 'fs' if nrm(G, (-.35, 1)) else 'w2', 2.8 if nrm(G, (-.35, 1)) else 1.6, 1.9 if nrm(G, (-.35, 1)) else 1.4, 1.5, 3, 3.1, .5 if nrm(G, (-.35, 1)) else .9, 1.2, 'bar' if nrm(G, (-.35, 1)) else None))
for w in (((1572, 127), (1587, 103), (1700, 146), (1689, 173)), ((1642, 155), (1690, 140), (1761, 174), (1751, 196))): q = cw([np.array((X(c2(p)[0]), Z(c2(p)[1]))) for p in w]); gable(M, q, y + 9.6, 3.0, 'zinc', .9, hip=2)
for t in (.16, .4, .62, .86): a = np.array((1583, 107)) * (1 - t) + np.array((1756, 176)) * t; p = np.array((X(c2(a)[0]), Z(c2(a)[1]))); ibox(M, p, (1, .41), 1.9, 1.6, y - 2, y + 12.2, 'bkb', None, 'zinc')
# ══ 독서당로35길: 단독주택·식당·빌라 ══
M = start('gil35'); Q, F, y = loc_('a_pool'); body(M, Q, y, 4.2, 'paint', lambda G, i: grid(G, 'cw', 3.2, 2.8, .4, 1, 3.3, .4, .8) if nrm(G, (1, 0)) else []); roof(M, Q, y + 4.2, 'paint', .4)
Q, F, y = loc_('a_u'); body(M, Q, y, 6.4, 'conc', lambda G, i: grid(G, 'fs' if nrm(G, (.7, .6)) or nrm(G, (0, 1)) else 'w1', 3 if nrm(G, (.7, .6)) or nrm(G, (0, 1)) else .9, 2.2, 1.2, 2, 3.1, .5)); flat(M, 'zincl', inset(Q, -.9), y + 6.9); slab(M, inset(Q, -.9), y + 6.4, y + 6.88, 'paint', 'zincl', '#8d9196'); 
Q, F, y = loc_('a_hip'); body(M, Q, y, 6.2, 'stb', lambda G, i: grid(G, 'w3' if nrm(G, (0, 1)) else 'w2', 2.7 if nrm(G, (0, 1)) else 1.6, 1.7, 1.5, 2, 3.1)); gable(M, Q, y + 6.2, 3.4, 'slate', 1.5, hip=7)
Q, F, y = loc_('a_dark'); body(M, Q, y, 6.6, 'st', lambda G, i: grid(G, 'w2', 1.8, 1.5, 1.8, 2, 3.2)); gable(M, Q, y + 6.6, 1.1, 'zinc', .6)
Q, F, y = loc_('a_sol'); body(M, Q, y, 7., 'conc', lambda G, i: grid(G, 'w3', 2.7, 1.8, 1.6, 2, 3.3)); roof(M, Q, y + 7, 'paint', .5); u = unit(Q[1] - Q[0]); v = unit(Q[3] - Q[0]); [M.quad('solar', *[(p[0], y + 7.3 + dy, p[1]) for p, dy in ((Q[0] + u * (1.5 + i * 2.1) + v * (1.6 + j * 2.3), .1), (Q[0] + u * (3.2 + i * 2.1) + v * (1.6 + j * 2.3), .1), (Q[0] + u * (3.2 + i * 2.1) + v * (3.2 + j * 2.3), .7), (Q[0] + u * (1.5 + i * 2.1) + v * (3.2 + j * 2.3), .7))][::-1]) for i in range(5) for j in range(3)]
Q, F, y = loc_('a_hul')                                  # 윌로뜨 쪽: 흰 벽 + 큰 유리벽, 옥상 잔디
def fn(G, i): return [('cw', .8 + j * 3.3, 4.0 + j * 3.3, .5 + f * 3.7, 4.0 + f * 3.7) for j in range(int((G.L - 1.6) // 3.3)) for f in range(3)] if nrm(G, (0, 1)) else grid(G, 'w3', 2.6, 1.7, 1.8, 3, 3.6)
body(M, Q, y, 11.6, 'paint', fn); roof(M, Q, y + 11.6, 'conc', .7); c = np.array((X(c2((1799, 377))[0]), Z(c2((1799, 377))[1]))); ibox(M, c, (1, 0), 6.3, 5.6, y + 11.6, y + 11.75, 'turf'); ibox(M, c - (16, 1), (1, 0), 3.2, 5, y + 11.6, y + 14.4, 'paint', '#f3f3f0')
Q, F, y = loc_('a_cap')                                  # 카펠라: 베이지 돌 덩어리, 가로로 긴 남색 창, 길가로 뻗은 낮은 돌담
def fn(G, i): return [('fs', G.L * .16, G.L * .84, 4.4 + f * 3.6, 6.8 + f * 3.6) for f in (0, 1, 2)] if nrm(G, (.85, .55)) else [('fs', G.L * .52, G.L * .92, 8.0 + f * 3.6, 10.2 + f * 3.6) for f in (0, 1)] if nrm(G, (.5, .85)) or nrm(G, (.5, -.85)) else []
body(M, Q, y, 15.6, 'stb', fn); roof(M, Q, y + 15.6, 'conc', .8, 'stb', None); ibox(M, sum(Q) / 4, Q[1] - Q[0], 4, 3, y + 15.6, y + 17.4, 'hedge')
wl = [np.array((X(c2(p)[0]), Z(c2(p)[1]))) for p in ((1834, 403), (1868, 402), (1903, 386), (1900, 366))]
for a, b in zip(wl, wl[1:]):
    G = Fr(M, a, b, y); G.box('stb', 0, G.L, -3.5, 4.6, -.5, 0, None, 'flrtk')
    if G is not None and abs(G.a[0] - wl[1][0]) < .01: SG.append(('s_cap', G, G.L * .62, 2.6, 1.0, .05))
Q, F, y = loc_('a_char')                                 # 찰리 빅레드하우스: 갈색 벽돌 2층, 넓은 처마 기와
body(M, Q, y, 6.3, 'bkb', lambda G, i: grid(G, 'w3', 2.6, 1.5, 2.0, 2, 3.0)); gable(M, Q, y + 6.3, 2.6, 'slate', 1.3, ecol='#efe9df'); G = [Fr(M, a, b, y) for a, b in zip(Q, Q[1:] + Q[:1])]; [(g.box('deck', .4, g.L - .4, 0, 2.9, 0, .1, None, 'f'), SG.append(('s_play', g, g.L * .42, 3.2, 2.5, .08))) for g in G if nrm(g, (1, 0))]
Q, F, y = loc_('a_ann'); body(M, Q, y, 5.6, 'bkr', lambda G, i: grid(G, 'w2', 1.7, 1.4, 1.6, 2, 2.8)); gable(M, Q, y + 5.6, 1.7, 'tile', .8)
ar = [np.array((X(c2(p)[0]), Z(c2(p)[1]))) for p in ((1731, 420), (1738, 402))]; G = Fr(M, ar[0], ar[1], hp_ if 0 else 18.6 / S)      # 빨간 문틀
G = Fr(M, G.b, G.a, 18.6 / S) if G.n[0] < 0 else G; m_ = G.L / 2; [G.box('paint', m_ + s * 1.3 - .22, m_ + s * 1.3 + .22, -.5, 2.5, -.4, .4, '#b5382f', 'flrtk') for s in (-1, 1)]; M.tri('paint', [G.p(m_ - 1.7, 2.4, .42), G.p(m_ + 1.7, 2.4, .42), G.p(m_, 3.8, .42)], col='#b5382f'); M.tri('paint', [G.p(m_ + 1.7, 2.4, -.42), G.p(m_ - 1.7, 2.4, -.42), G.p(m_, 3.8, -.42)], col='#b5382f'); [M.quad('paint', G.p(m_ + s * 1.7, 2.4, .42), G.p(m_ + s * 1.7, 2.4, -.42), G.p(m_, 3.8, -.42), G.p(m_, 3.8, .42), col='#9c2f27') for s in (-1, 1)]; SG.append(('s_char', G, m_, 2.45, .62, .45))
NAMES = dict(embassy='말레이시아대사관', replace='리플레이스한남', shops='독서당로상가', dsc='서울독일학교', court='코트빌라', gil35='독서당로35길')
if __name__ == '__main__':
    import sys
    for k, m in T_.items(): m.write(f'{sys.argv[1]}/n_{k}.glb')
    print(len(SG), '간판')

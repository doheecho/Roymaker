# 고층 아파트: 용산월드마크센트럴·용산파크자이·베르디움프렌즈. 윤곽은 스카이뷰, 색과 창 모양은 로드뷰. 높이는 층수로 어림
from mk import *
from landm import TOW
from town import flagpole_
import town
def skin(w, tex, yb, H, s0=0, s1=None, col='#ffffff'):   # 층이 맞는 창 무늬
    s1 = w.L if s1 is None else s1; tw, th = kit.TX[tex][1]; n = max(.25, round((s1 - s0) / tw * 4) / 4); w.f(tex, s0, s1, 0, yb, H, col, None, ((0, 0), (n, 0), (n, -(H - yb) / th), (0, -(H - yb) / th)))
def tower_(g, nf, fh, tex, tex2, line, corner, y, first=6.5, pads=True, crown_=5.0, ln=.16, accent=None, glaz=None, pod=None):
    g = g.simplify(.6); W = Ws(g); yb = y + first; H = yb + nf * fh; y0 = low(g)
    for w in W:
        w.y0 = y0; w.f('v_st', 0, w.L, 0, y0, yb, pod or '#cdbfae', (1.4, .7)); w.box('v_pl', -.1, w.L + .1, 0, .35, yb - .4, yb, line, 'frltb')
        if w.L < 2.2: w.f('v_pl', 0, w.L, 0, yb, H, corner); continue
        big = w.L > 7; skin(w, tex if big else tex2, yb, H)
        for j in range(1, nf + 1): z = yb + j * fh; w.box('paint', 0, w.L, 0, ln, z - .11, z + .11, line, 'ftb')
        for c in (0, w.L): w.box('v_pl', max(0, c - .45), min(w.L, c + .45), 0, .22, yb, H, corner, 'frl')
        m = max(1, round(w.L / 4.8)) if big else 1
        for i in range(1, m): c = w.L * i / m; w.box('paint', c - .14, c + .14, 0, .2, yb, H, line, 'frl')
        if big:                                          # 실외기실 루버와 살짝 나온 베란다 난간
            for i in range(m):
                a, b = w.L * i / m + .3, w.L * (i + 1) / m - .3
                if i % 2 == 0: [w.f('v_lv', a, a + .9, .03, yb + j * fh + .35, yb + j * fh + 2.5, '#a9b0b0') for j in range(nf)]
                elif glaz: [w.box('v_gl', a, b, .16, .2, yb + j * fh + .12, yb + j * fh + 1.1, glaz, 'f') for j in range(nf)]
        if accent: s = w.L * .5; w.L > 9 and w.box('v_pl', s - .9, s + .9, 0, .3, yb, H + 2, accent, 'frl')
        lobby(w, y + .05, y + 3.6, .05, .8, w.L - .8, 2.4, (2.7,), door=(.5,) if w.L > 8 else ()) if w.L > 6 else None
    parapet(g, H, 1.5, corner, .4, fcol='#8f9a94'); i = off(g, -2.4); q = AF.scale(i, .62, .62); q = q.intersection(i); q = max(geoms(q, 0), key=lambda t: t.area); [w.f('v_lv', 0, w.L, 0, H, H + crown_, '#b9c0c0') for w in Ws(q)]; flat('v_pl', q, H + crown_, '#7d837f'); c = q.centroid; r = min(7.5, sqrt(q.area) / S * .52)
    if pads: cyl('v_pl', X(c.x), Z(c.y), H + crown_, H + crown_ + .7, r, n=28, col='#8fa39a'); q2 = (X(c.x), Z(c.y)); [tri('paint', (q2[0] + r * .98 * cos(a), H + crown_ + .73, q2[1] - r * .98 * sin(a)), (q2[0] + r * .98 * cos(a + pi / 12), H + crown_ + .73, q2[1] - r * .98 * sin(a + pi / 12)), (q2[0], H + crown_ + .73, q2[1]), ((0, 0),) * 3, '#3f7f5a') for a in np.arange(0, 2 * pi - .01, pi / 12)]; f = Fr(c.x, c.y, .1); [box3('paint', f, a0, a1, b0, b1, H + crown_ + .74, H + crown_ + .77, '#f4f4f0', 't') for a0, a1, b0, b1 in ((-1.9, -1.2, -2.2, 2.2), (1.2, 1.9, -2.2, 2.2), (-1.2, 1.2, -.35, .35))]; P = [(q2[0] + r * .8 * cos(a), H + crown_ + .78, q2[1] + r * .8 * sin(a)) for a in np.linspace(0, 2 * pi, 29)]; [bar('paint', p, s, .22, '#f4f4f0') for p, s in zip(P, P[1:])]
    [cyl('paint', *(lambda p: (p[0], p[2]))(Wall(a, b).P(.3, -.3, 0)), H + 1.5, H + 3.2, .05, n=5, col='#c83a2a') for a, b in edges(g)[::3]]; return W, yb, H, y0
def podium(g, y, h, col='#cbb5a2', shops=(), nsh=4):     # 아파트 아래 상가 띠
    for w in Ws(g, .4):
        w.y0 = low(g); w.f('v_st', 0, w.L, 0, low(g), y, '#a3978a', (1.4, .7))
        if w.L > 5: m = max(1, round(w.L / 7.5)); st = w.L / m; [(shopfront(w, i * st + .5, (i + 1) * st - .5, y + .05, 3.1, i + int(w.L), '#4a4f52'), w.box('v_st', max(0, i * st - .5), i * st + .5, 0, .25, y, y + h, col, 'frl', (1.4, .7)), w.f('v_st', i * st + .5, (i + 1) * st - .5, 0, y + 3.15, y + 4.4, col, (1.4, .7)), [w.gl(i * st + .5 + k * (st - 1) / 4, i * st + .5 + (k + 1) * (st - 1) / 4, -.0, y + 4.4, y + h - 1.1, pick(['#5f8a8c', '#6f9a9a', '#4f787c'])) for k in range(4)], frame(w, i * st + .5, (i + 1) * st - .5, 0, y + 4.4, y + h - 1.1, '#e3e6e4', .08, 4), w.f('v_st', i * st, (i + 1) * st, 0, y + h - 1.1, y + h, col, (1.4, .7))) for i in range(m)]; w.box('v_st', w.L - .5, w.L, 0, .25, y, y + h, col, 'frl', (1.4, .7))
        else: w.f('v_st', 0, w.L, 0, y, y + h, col, (1.4, .7))
        w.box('v_pl', -.1, w.L + .1, 0, .3, y + h - .35, y + h, '#e3dccf', 'frltb')
    parapet(g, y + h, 1.0, col, .35, fcol='#7f9a72')
def worldmark():
    LN, CO = '#8d9297', '#50545a'
    for j in (0, 1):
        g = TOW[j]; y = ygm(g); W, yb, H, y0 = tower_(g, 37, 3.1, 'v_wm', 'v_wm', LN, CO, y, 8.0, accent='#3a3e44', pod='#b9ad9c', crown_=4.5); w = toD_(W, (0, 1)); k = put('wm', w, .5, H - 9, W=6.5, o=.35, shop='용산월드마크센트럴', deep=3)
    g = G_((1412, 588), (1462, 580), (1482, 770), (1432, 778)); podium(g, ygm(g), 5.2, '#b9ad9c')
    c = D(1368, 738); f = Fr(*c, 0); y = YG(*c); n = 22                                   # 들머리의 둥근 나무 살 벽
    for i in range(n + 1): a = -.3 + (pi + .6) * i / n; p = f(6.5 * cos(a), 6.5 * sin(a), 0); box3('paint', Fr(p[0] * S + OX, p[2] * S + OZ, -a), -.14, .14, -.32, .32, y, y + 4.6, '#9a6a3e', 'nsewt')
    P = [f(6.95 * cos(a), 6.95 * sin(a), y + 2.4 + 1.3 * sin(a * 3)) for a in np.linspace(.1, pi - .1, 26)]; [bar('paint', a, b, .22, '#d8b04a') for a, b in zip(P, P[1:])]; signf('wm', f, 0, 7.15, y + 1.2, 3.4, '용산월드마크센트럴', (0, 1)); cyl('v_pl', f.o[0], f.o[1], y + 4.6, y + 5.0, 6.9, n=30, col='#5a4a3c')
toD_ = lambda W, d: toward(W, d, 4)
def parkxi():
    LN, CO = '#e6ebe9', '#dfe5e3'
    for j, nf in ((2, 34), (3, 34), (4, 34), (5, 32)):
        g = TOW[j]; y = ygm(g); W, yb, H, y0 = tower_(g, nf, 3.0, 'v_xi', 'v_xiw', LN, CO, y, 8.2, pod='#cbb5a2', glaz='#a9cfc6', crown_=5); [put('xiL', w, .5, H - 6.5, W=min(9, w.L * .8), o=.4, shop='용산파크자이', deep=3) for w in sorted(W, key=lambda w: -w.L)[:2]]
    g = TOW[6]; y = ygm(g); W = Ws(g); H = y + 5 + 18 * 3.3
    for w in W: w.f('v_st', 0, w.L, 0, low(g), y, '#a3978a', (1.4, .7)); w.L > 4 and shopfront(w, .4, w.L - .4, y + .05, 3.4, int(w.L)); w.f('v_st', 0, w.L, 0, y + 3.5, y + 5, '#cbb5a2', (1.4, .7)); w.f('v_st', 0, .4, 0, y, y + 3.5, '#cbb5a2'); w.f('v_st', w.L - .4, w.L, 0, y, y + 3.5, '#cbb5a2'); curtain(w, y + 5, 18, 3.3, 1.5, [(.9, ['#8fb5ae', '#9cc0b8'], 0), (2.4, ['#5f8f90', '#6f9f9c', '#4f7f82'], 1)], '#dfe5e3', rd=.12, md=.08)
    parapet(g, H, 1.4, '#dfe5e3'); hut(AF.scale(g, .4, .4), H, 4, '#cfd5d3')
    pg = G_((1240, 905), (1380, 935), (1425, 1020), (1420, 1095), (1465, 1085), (1500, 1146), (1470, 1158), (1330, 1108), (1180, 1046), (1190, 990), (1310, 985), (1325, 950)); pg = pg.intersection(unary_union(SITE).buffer(-3)).difference(unary_union([TOW[2].buffer(.3), TOW[3].buffer(.3)])); pg = max(geoms(pg), key=lambda q: q.area); podium(pg, ygm(pg, 50), 8.0); W = Ws(pg); w = max(W, key=lambda w: w.L if w.n[1] > .5 else 0); board('xiB', w, .2, ygm(pg, 50) + 3.3, .8, '자이부동산')
def verdium():
    for h in HS:
        if h['k'] != 'verdA': continue
        g = h['g'].simplify(1.2); y = ygm(g); W, yb, H, y0 = tower_(g, 33, 2.85, 'v_ve', 'v_ve', '#f2f1ec', '#e9e8e3', y, 9.0, pod='#d9d6ce', accent='#4a4f55', crown_=4.5, ln=.12); w = max(W, key=lambda w: w.L); put('verd', w, .5, yb - 1.8, W=min(10, w.L * .5), o=.4, shop='베르디움프렌즈', deep=3); w2 = [w for w in W if w.L > 9][:3]; 
        x, z = PXY(g.centroid.coords[0]); x > 900 and board('emart24', max(W, key=lambda w: w.L), .15, y + 3.8, .9, '이마트24')
def towers(): worldmark(); parkxi(); verdium()
PARTS = dict(towers=towers)

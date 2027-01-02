# 기념관 서쪽·북동쪽 건물: 로얄파크컨벤션·매점·카페와 편의점·어린이박물관
from mk import *
def conv():
    g = G_((2205, 705), (2358, 697), (2368, 955), (2212, 958)); y = ygm(g); y0 = low(g); H = y + 15; r = random.Random(8); C_ = '#d9d6ce'
    for w in Ws(g):
        w.y0 = y0; w.f('v_st', 0, w.L, 0, y0, y + 3.9, '#b9b4aa', (1.6, .8)); last = 0; s = 1.2
        while s < w.L - 1.5:                              # 들쭉날쭉한 세로 창
            b = r.choice([.35, .5, .8]); z0 = y + 4.4 + r.uniform(0, 3); z1 = H - 1.2 - r.uniform(0, 3.2); w.f('v_pl', last, s, 0, y + 3.9, H, C_); w.f('v_pl', s, s + b, 0, y + 3.9, z0, C_); w.f('v_pl', s, s + b, 0, z1, H, C_); w.reveal(s, s + b, -.45, 0, z0, z1, C_); w.gl(s, s + b, -.45, z0, z1, pick(['#3f525c', '#4f646e'])); last = s + b; s = last + r.uniform(.9, 3.4)
        w.f('v_pl', last, w.L, 0, y + 3.9, H, C_); w.box('v_pl', -.05, w.L + .05, 0, .18, y + 3.75, y + 3.95, '#8f8b82', 'frltb'); [w.box('v_pl', 0, w.L, 0, .03, y + v, y + v + .05, '#bdb9b0', 'f') for v in (7.5, 11.2)]
    parapet(g, H, .8, C_, .4, fcol='#b4b7b4'); W = Ws(g); hut(AF.scale(g, .3, .4), H, 3, '#c4c6c2', lv=True); [ahu(Fr(*D(2290, 760 + i * 40), 0), 0, 0, H) for i in range(4)]
    e, n, s = toward(W, (1, 0), 8), toward(W, (0, -1), 8), toward(W, (0, 1), 8); lobby(e, y + .02, y + 3.6, .06, e.L * .35, e.L * .62, 2, (2.6,), door=(.5,)); e.box('v_pl', e.L * .32, e.L * .65, 0, 3.4, y + 3.6, y + 4.1, '#55595c', 'frltb'); [cyl('v_pl', *(lambda p: (p[0], p[2]))(e.P(e.L * t, 3.0, 0)), y - .2, y + 3.6, .2, n=10, col='#8d9193', cap=False) for t in (.34, .485, .63)]
    lobby(n, y + .02, y + 3.6, .06, n.L * .3, n.L * .7, 2, (2.6,), door=(.5,)); put('rpC', e, .5, H - 1.9, W=13, o=.2, shop='로얄파크컨벤션', deep=3); put('rpC', n, .5, H - 1.9, W=12, o=.2, shop='로얄파크컨벤션', deep=3); put('rpP', s, .5, y + 5.2, W=13, o=.12, shop='로얄파크컨벤션')
def shop_():
    g = G_((2352, 1040), (2426, 1040), (2426, 1138), (2352, 1138)); y = ygm(g); y0 = low(g)
    for w in Ws(g): w.y0 = y0; w.f('v_bk', 0, w.L, 0, y0, y + .1, '#8f5a46', (1, .5)); shopfront(w, 1.0, w.L - 1.0, y + .05, 2.7, int(w.L), '#5a4a3c'); w.f('v_bk', 0, 1.0, 0, y, y + 3.6, '#a0664e', (1, .5)); w.f('v_bk', w.L - 1, w.L, 0, y, y + 3.6, '#a0664e', (1, .5)); w.f('v_pl', 1, w.L - 1, 0, y + 2.75, y + 3.6, '#e3ddd0')
    flat('v_pl', off(g, .9), y + 3.6, '#8a8f8c', False); [w.box('v_pl', -.02, w.L + .02, -.3, 0, y + 3.55, y + 3.95, '#5f6a66', 'frltb') for w in Ws(off(g, .9))]; flat('v_pl', off(g, .9), y + 3.95, '#7f9a90'); w = toward(Ws(g), (0, 1), 6); board('gift', w, .5, y + 2.85, .65, '기념품점')
def cafe():                                              # 땅에서 비스듬히 올라온 잔디 지붕, 나무 살 벽
    P = [D(2420, 1250), D(2495, 1248), D(2500, 1370), D(2440, 1372)]; g = Polygon(P); y = ygm(g); y0 = low(g); z = [y + 4.2, y + 6.2, y + 6.0, y + 3.6]
    for i, w in enumerate([Wall(pl(P[i]), pl(P[(i + 1) % 4])) for i in range(4)]):
        if np.dot(w.n, np.subtract(w.P(w.L / 2, 0, 0)[::2], pl(g.centroid.coords[0]))) < 0: w = Wall(w.b, w.a); a, b = z[(i + 1) % 4], z[i]
        else: a, b = z[i], z[(i + 1) % 4]
        n = max(2, int(w.L / .42)); quad('v_gl', w.P(0, 0, y), w.P(w.L, 0, y), w.P(w.L, 0, b), w.P(0, 0, a), None, L3('#50646a')); w.f('v_pl', 0, w.L, .02, y0, y + .25, '#8f8b83')
        if i in (1, 3): [w.box('paint', w.L * k / n, w.L * k / n + .12, .06, .3, y + (2.7 if .3 < k / n < .7 else .2), a + (b - a) * k / n, '#a5744a', 'frl') for k in range(n)]
        else: [w.box('paint', w.L * k / 6 - .06, w.L * k / 6 + .06, .02, .16, y, a + (b - a) * k / 6, '#4a4d50', 'frl') for k in range(7)]
        i in (1, 3, 2) and doors(w, w.L / 2, y, .08, 2.4, 2)
    o = [p for p in list(off(g, .8).exterior.coords)[:-1]]; O4 = [min(o, key=lambda q: dist(q, p)) for p in P]; T_ = [(X(p[0]), h + .1, Z(p[1])) for p, h in zip(O4, z)]; q = T_ if np.cross(np.subtract(T_[1], T_[0]), np.subtract(T_[2], T_[0]))[1] > 0 else T_[::-1]; up = [(p[0], p[1] + .55, p[2]) for p in q]; quad('grass', *up, [(p[0] / 4, p[2] / 4) for p in up], '#ffffff'); quad('v_pl', *q[::-1], None, L3('#c9b394')); [quad('v_pl', a, b, d, c, None, L3('#dfdbd0')) for a, b, c, d in zip(q, q[1:] + q[:1], up, up[1:] + up[:1])]
    W = Ws(g); w = toward(W, (1, 0), 6); board('cafeB', w, .22, y + 2.85, .75, '봉스디', o=.32); board('cu', w, .78, y + 2.85, .75, 'CU 전쟁기념관점', o=.32)
    for i in range(6):                                   # 파라솔 자리
        p = D(2516 + (i % 2) * 22, 1262 + i * 20); x_, z_ = X(p[0]), Z(p[1]); yy = YG(*p); cyl('paint', x_, z_, yy, yy + 2.5, .05, n=6, col='#e9e9e6'); loft('paint', [[(x_ + cos(a) * r_, yy + h, z_ - sin(a) * r_) for a in np.arange(0, 2 * pi - .01, pi / 4)] for r_, h in ((1.35, 2.15), (.05, 2.75))], ['#e8e2d2', '#c8523e', '#3f7f6a'][i % 3], False); loft('paint', [[(x_ + cos(a) * r_, yy + h, z_ + sin(a) * r_) for a in np.arange(0, 2 * pi - .01, pi / 4)] for r_, h in ((1.35, 2.14), (.05, 2.74))], '#b9b4a8', False); cyl('paint', x_, z_, yy + .68, yy + .74, .55, n=12, col='#d9d4c8'); [cyl('paint', x_ + .95 * cos(a), z_ + .95 * sin(a), yy, yy + .45, .2, n=8, col='#8a5f3c') for a in (.4, 2.5, 4.6)]
def kids():
    P = [(95.6, -121), (99.5, -121), (110, -132.5), (131.7, -132.5), (143, -122), (152, -121)]; O_ = [(95.6, -113)]; Q = LineString(P); I = Q.parallel_offset(8.6, 'right') if 0 else Q.parallel_offset(8.6, 'left'); cand = [LineString(P).parallel_offset(8.6, s) for s in ('left', 'right')]; I = min(cand, key=lambda l: l.centroid.y); q = list(I.coords); q = q if dist(q[0], P[0]) < dist(q[-1], P[0]) else q[::-1]; g = UG(*P, *q[::-1]); g = max(geoms(g), key=lambda t: t.area); y = ygm(g); y0 = low(g); H = y + 5.2; CC = ['#e8603a', '#f0b02e', '#4fa89a', '#3f7fb0', '#8ab84a']
    for w in Ws(g, .4):
        w.y0 = y0; p = w.P(w.L / 2, 1, 0); u, v = R2UV(p[0] * S + OX, p[2] * S + OZ); front = float(LineString(P).distance(Point(float(u), float(v)))) < 3; w.f('v_pl', 0, w.L, 0, y0, y + .1, '#9a958a')
        if front and w.L > 4: lobby(w, y + .05, y + 3.5, .03, .6, w.L - .6, 2, (2.6,), door=(.5,) if w.L > 15 else ()); [w.box('v_pl', s, s + .5, 0, .3, y, y + 3.6, CC[i % 5], 'frl') for i, s in enumerate(np.linspace(.1, w.L - .6, max(2, round(w.L / 4))))]; w.f('v_pl', 0, w.L, 0, y + 3.5, H, '#f2f1ec')
        else: w.f('v_pl', 0, w.L, 0, y + .1, H, '#e6e2d8'); [w.gl(s, s + 1.2, .02, y + 1.4, y + 2.8, '#5f7480') for s in np.arange(1, w.L - 2, 4)]
        w.box('v_pl', -.1, w.L + .1, 0, .3, H - .5, H + .6, '#f6f5f0', 'frltb')
    flat('v_pl', g, H, '#8fae7a'); f = toward(Ws(g), (sin(AL), cos(AL)), 12); put('kidM', f, .5, y + 3.75, W=8, o=.35, shop='어린이박물관', deep=3)
    # 놀이마당: 미끄럼 놀이대와 낮은 색 언덕
    a = UR(114, -113); slide_ = kit.slide; slide_(*a, .3); b = UR(133, -100); kit.swing(*b, 1.1); [(lambda p, c, r: blob_(X(p[0]), YG(*p), Z(p[1]), r, c))(UR(u, v), c, r) for u, v, c, r in ((119, -103, '#e8603a', 1.7), (125, -106, '#f0b02e', 1.3), (121, -111, '#3f9ab0', 1.5), (128, -112, '#8ab84a', 1.1))]; p = UR(138, -110); x_, z_ = X(p[0]), Z(p[1]); yy = YG(*p); [cyl('paint', x_ + 2.6 * cos(t), z_ + 2.6 * sin(t), yy, yy + 3, .09, n=7, col=CC[i]) for i, t in enumerate(np.arange(0, 6.2, 2 * pi / 5))]; loft('paint', [[(x_ + cos(t) * r_, yy + h, z_ - sin(t) * r_) for t in np.arange(0, 2 * pi - .01, pi / 5)] for r_, h in ((3.2, 3.0), (.1, 4.5))], '#e8603a', False)
def blob_(x, y, z, r, c): ball('v_pl', (x, y - .1, z), r, c, 14, 5, .6, 0)
def west_(): conv(); shop_(); cafe(); kids()
PARTS = dict(west=west_)

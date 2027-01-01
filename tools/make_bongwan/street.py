# 마당·돌담·연못·길가 시설: 로드뷰의 상공회의소 앞마당(성곽 같은 돌담, 둥근 연못, 불투명 유리벽, 경사로, 자전거 대여소)과 길가
from bld2 import *
SITEU = unary_union(SITE); FPB = FP.buffer(2); PC = D(497, 777); stair = Polygon(D_((352, 752), (432, 722), (446, 760), (366, 790)))
DRV = unary_union([LineString([f(*p) for p in q]).buffer(w) for f, w, q in DR]); BAD = unary_union([FP.buffer(5), DRV.buffer(2), stair.buffer(3), Point(PC).buffer(21), CS]); TREES = []
def plant(pts, kinds, k=(.9, 1.1)):                     # 나무 규칙: 공용 나무(잎 20면, 덩어리 2개·소나무 3단), 서로 9m
    for p in pts:
        q = Point(p)
        if SITEU.buffer(-2).contains(q) and not BAD.contains(q) and all(dist(p, t) > 9 * S for t in TREES): TREES.append(tuple(p)); tree(*p, rq.choice(kinds), rq.uniform(*k))
def hedge(P, w=1.1, h=.75, col='#6d9a3f'):              # 깎은 울타리: 20면 덩어리를 이어 놓는다
    l = LineString(P)
    for s in np.arange(0, l.length + .1, 1.5 * S):
        p = l.interpolate(s).coords[0]
        if not SITEU.buffer(-2).contains(Point(p)) or FP.buffer(1.5).contains(Point(p)): continue
        blob(X(p[0]), YG(*p) + h * .5, Z(p[1]), w * rq.uniform(.95, 1.15), h * .72, w * rq.uniform(.95, 1.15), rq.choice([col, '#7ba648', '#5f8b3a']))
def cobra(p, d, h=8.4, r=2.6, col='#85888a'):           # 길 쪽으로 둥글게 굽은 회색 가로등
    x, z, y = X(p[0]), Z(p[1]), YG(*p); d = np.array(d, float) / hypot(*d); cyl('paint', x, z, y - .2, y + .5, .2, n=10, col=col); cyl('paint', x, z, y + .5, y + h - 1.4, .11, .08, 10, col, False); P = [(x + d[0] * r * (1 - cos(a)), y + h - 1.4 + 1.5 * sin(a), z + d[1] * r * (1 - cos(a))) for a in np.linspace(0, pi / 2, 8)]; [bar('paint', a, b, .13, col) for a, b in zip(P, P[1:])]
    e = P[-1]; g = (e[0] + d[0] * .95, e[1] + .04, e[2] + d[1] * .95); bar('paint', e, g, .24, '#a9adaf'); bar('paint', (e[0] + d[0] * .25, e[1] - .11, e[2] + d[1] * .25), (g[0] - d[0] * .1, g[1] - .11, g[2] - d[1] * .1), .17, '#fff6dc')
def bollard(p, col='#4d5052'): x, z, y = X(p[0]), Z(p[1]), YG(*p); cyl('paint', x, z, y - .1, y + .85, .075, n=10, col=col); cyl('paint', x, z, y + .66, y + .74, .08, n=10, col='#e6e8e8', cap=False)
NEAR = unary_union([g.buffer(.1) for g in SITE])
def along(name, sd, offm, step, h0=8):                  # 길 이름의 보도 쪽 점들과 길 안쪽 방향
    o = []
    for v in SEG:
        if v['name'] != name: continue
        l = v['line'].parallel_offset(v['w'] / 2 + offm * S, 'right' if sd > 0 else 'left'); l = max(getattr(l, 'geoms', [l]), key=lambda g: g.length)
        for s in np.arange(h0, l.length - h0, step * S):
            p = l.interpolate(s)
            if CW.buffer(.2).contains(p): continue
            if NEAR.distance(p) > 9: continue
            q = v['line'].interpolate(v['line'].project(p)); o.append(((p.x, p.y), (q.x - p.x, q.y - p.y)))
    return o
def bike(f, y, col='#f1f3f2'):                          # 초록 바퀴 대여 자전거
    for a in (-.52, .52):
        P = [f(a + .32 * cos(t), 0, y + .34 + .32 * sin(t)) for t in np.linspace(0, 2 * pi, 15)]; [bar('paint', p, q, .045, '#2f3234') for p, q in zip(P, P[1:])]; [bar('paint', f(a + .3 * cos(t), 0, y + .34 + .3 * sin(t)), f(a - .3 * cos(t), 0, y + .34 - .3 * sin(t)), .012, '#b9bdbe') for t in (0, pi / 3, 2 * pi / 3)]; bar('paint', f(a - .2, 0, y + .7), f(a + .2, 0, y + .7), .07, '#2f9a5a')
    [bar('paint', f(*p), f(*q), .05, col) for p, q in (((-.52, 0, y + .34), (-.1, 0, y + .36)), ((-.1, 0, y + .36), (-.2, 0, y + .85)), ((-.1, 0, y + .36), (.4, 0, y + .72)), ((.52, 0, y + .34), (.4, 0, y + 1.02)), ((-.52, 0, y + .34), (-.2, 0, y + .7)))]; box3('paint', f, -.34, -.08, -.07, .07, y + .86, y + .93, '#26282a', 'nsewtb'); bar('paint', f(.36, -.26, y + 1.05), f(.36, .26, y + 1.05), .035, '#2f3234'); box3('paint', f, .45, .75, -.17, .17, y + .78, y + 1.0, '#e9ecec', 'nsewb')
def scooter(f, y, c): box3('paint', f, -.7, .35, -.16, .16, y + .3, y + .62, c, 'nsewtb'); box3('paint', f, -.65, .05, -.14, .14, y + .62, y + .76, '#1f2123', 'nsewt'); bar('paint', f(.35, 0, y + .5), f(.6, 0, y + 1.05), .14, c); bar('paint', f(.56, -.3, y + 1.08), f(.56, .3, y + 1.08), .05, '#2f3234'); box3('paint', f, -1.1, -.62, -.22, .22, y + .76, y + 1.2, '#26282a', 'nsewtb'); [(lambda P: [bar('paint', p, q, .13, '#1b1c1e') for p, q in zip(P, P[1:])])([f(a + .22 * cos(t), 0, y + .24 + .22 * sin(t)) for t in np.linspace(0, 2 * pi, 10)]) for a in (-.6, .68)]
def panel(p, ang, w, h, y0, c, post='#8f9496', back='#dfe2e2'): f = Fr(*p, ang); y = YG(*p); bar('paint', f(0, 0, y - .1), f(0, 0, y + y0 + h), .06, post); box3('paint', f, -w / 2, w / 2, .04, .09, y + y0, y + y0 + h, c, 'nsewtb'); return f, y
def stonewall():                                        # 성곽 같은 돌담: 돌 한 장씩 다듬어 쌓는다. 켜는 땅을 따라 계단식으로 내려간다
    HC = .78; top = Y(TERH + LIFT); C5 = ['#d6cab4', '#cdc0a8', '#ddd2bd', '#c6b89e', '#d2c4aa', '#d9ccb2']; ext = orient(TER, -1).exterior; P = [tuple(p) for p in np.array(ext.segmentize(6 * S).coords)]; nc = 9
    for k in range(-1, nc):
        x = -rq.uniform(0, 1.2)
        for a, b in zip(P, P[1:]):
            if dist(a, b) < .1 or stair.distance(LineString([a, b])) < .5: continue
            w = Wall(pl(a), pl(b)); u = np.subtract(b, a) / dist(a, b); n = np.array((-u[1], u[0])) * 1.2; s = 0 if x < 0 else x; s = 0
            while s < w.L - .01:
                l = rq.uniform(1.05, 2.3); e = s + l if w.L - s - l > .6 else w.L; m = np.array(a) + u * (s + e) / 2 * S + n; g = Y(gh(*m))
                if top - g < .75: s = e; continue
                y1 = top + .8 - (k + 1) * HC; cap = sin(TER.exterior.project(Point(m)) * .05) > .35 if k == -1 else True
                if k == -1: y1 = top + .8; 
                y0 = y1 - HC
                if not (k == -1 and not cap) and y1 > g - .1:
                    o = rq.uniform(0, .05); c = vary(rq.choice(C5), .06); z0 = max(y0, g - .35); q = .035; w.f('v_rk', s + q, e - q, o + .05, z0 + q, y1 - q, c, j=rq.uniform(0, 9)); w.box('paint', s + .008, e - .008, -.5 if k < 1 else -.1, o + .015, z0, y1 - .012, L3(c, .78), 'rl' + ('tbk' if k < 1 else ''))
                    for A_, B_, C_, D2 in (((s + .008, o + .015, y1 - .012), (s + q, o + .05, y1 - q), (e - q, o + .05, y1 - q), (e - .008, o + .015, y1 - .012)), ((s + q, o + .05, z0 + q), (s + .008, o + .015, z0), (e - .008, o + .015, z0), (e - q, o + .05, z0 + q)), ((s + .008, o + .015, z0), (s + q, o + .05, z0 + q), (s + q, o + .05, y1 - q), (s + .008, o + .015, y1 - .012)), ((e - q, o + .05, z0 + q), (e - .008, o + .015, z0), (e - .008, o + .015, y1 - .012), (e - q, o + .05, y1 - q))): up = C_[2] > y1 - .1 and A_[2] > y1 - .1; quad('paint', w.P(*A_), w.P(*B_), w.P(*C_), w.P(*D2), None, L3(c, .95 if up else .7))
                s = e
    for a, b in zip(P, P[1:]):                              # 돌 사이로 보이는 어두운 속
        if dist(a, b) < .1 or stair.distance(LineString([a, b])) < .5: continue
        u = np.subtract(b, a) / dist(a, b); n = np.array((-u[1], u[0])) * 1.2; ha, hb = Y(gh(*(a + n))), Y(gh(*(b + n)))
        if top - min(ha, hb) < .75: continue
        A, B2 = pl(a), pl(b); quad('paint', (A[0], ha - .4, A[1]), (B2[0], hb - .4, B2[1]), (B2[0], top, B2[1]), (A[0], top, A[1]), None, '#8d816c')
def yard():
    stonewall(); ytop = Y(TERH + LIFT); c0, c1 = np.array(D(392, 734)), np.array(D(412, 790)); u = (c1 - c0) / hypot(*(c1 - c0)); f = Fr(*(c0 - u * 3), atan2(u[0], u[1])); ybot = Y(gh(*(c0 + u * 16))); n = max(3, ceil((ytop - ybot) / .14)); rh = (ytop - ybot) / n
    for j in range(n): t, b0, b1 = ytop - j * rh, 1.2 + j * .5, 1.2 + (j + 1) * .5; c = vary('#d8d3c8', .03); quad('v_pl', f(-7, b1, t), f(7, b1, t), f(7, b0, t), f(-7, b0, t), None, c); quad('v_pl', f(-7, b1, t - rh), f(7, b1, t - rh), f(7, b1, t), f(-7, b1, t), None, L3('#bdb8ac')); quad('paint', f(-7, b1 - .01, t + .006), f(7, b1 - .01, t + .006), f(7, b1 - .07, t + .006), f(-7, b1 - .07, t + .006), None, '#8f8b82')
    ln = 1.2 + n * .5
    for s in (-7.5, 7.5): box3('v_rk', f, s - .45, s + .45, 0, ln, ybot - .6, ytop + .9, L3('#d2c6ae'), 'nsewt'); [(bar('paint', f(s, b, ytop + .9), f(s, b, ytop + 1.85), .05, '#aab4b6')) for b in np.arange(.4, ln, 1.3)]; bar('paint', f(s, .3, ytop + 1.85), f(s, ln - .2, ytop + 1.85), .07, '#c3cbcc'); box3('v_gl', f, s - .012, s + .012, .4, ln - .3, ytop + .98, ytop + 1.75, '#cfe6e0', 'ew')
    # 둥근 연못: 검은 돌 테, 물, 둘레 턱
    c = PC; g0 = Y(gh(*c)); ring_ = lambda r: Point(c).buffer(r * S, 20)
    for r0, r1, a, b, col in ((11.9, 11.2, g0 - .5, g0 + .95, '#2f3234'), (12.9, 11.8, g0 - .5, g0 + .42, '#45484a')): [w.f('v_pl', 0, w.L, 0, a, b, col) for w in Ws(ring_(r0))]; flat('v_pl', ring_(r0).difference(ring_(r1)), b, L3(col, 1.25))
    flat('v_gl', ring_(11.25), g0 + .9, '#4f6168'); [blob(X(c[0] + 7 * S * cos(t)), g0 + .9, Z(c[1] + 7 * S * sin(t)), .6, .35, .5, '#8d8a82') for t in (.5, 2.2)]
    # 불투명 유리벽(가운데 드나드는 틈, 오른쪽 끝은 비스듬)
    a, b = np.array(D(556, 800)), np.array(D(668, 688)); w = Wall(pl(a), pl(b)); w = w if w.n[0] > 0 else Wall(pl(b), pl(a)); N_ = 12; st = w.L / N_
    for i in range(N_):
        if i in (5, 6): w.box('paint', i * st, (i + 1) * st, -.1, .1, YG(*a) + 2.9, YG(*a) + 3.3, '#8fa9a6', 'frltbk'); continue
        y = YG(*((a * (1 - (i + .5) / N_) + b * (i + .5) / N_) if w.a == pl(a) else (b * (1 - (i + .5) / N_) + a * (i + .5) / N_))) - .2; h = y + 3.4 * (1 if i < N_ - 1 else .55); P = w.P; s0, s1 = i * st + .03, (i + 1) * st - .03; h2 = h if i < N_ - 2 else h - 1.5 if i == N_ - 1 else h
        for q in (((s0, y), (s1, y), (s1, h2), (s0, h if i < N_ - 1 else y + 3.4)),): A_ = [P(s, .05, v) for s, v in q]; B_ = [P(s, -.05, v) for s, v in q][::-1]; quad('v_gl', *A_, None, L3('#c6e6de')); quad('v_gl', *B_, None, L3('#b4d8d0'))
        w.box('paint', i * st - .05, i * st + .05, -.12, .12, y - .1, y + 3.45, '#8fa9a6', 'frltbk'); w.box('v_pl', i * st, (i + 1) * st, -.18, .18, y - .2, y + .25, '#9a9c98', 'frltbk')
    # 나무 데크 위 벤치, 난간 경사로
    for i in range(7): p = np.array(D(566, 640)) + np.array((.8, -.6)) * i * 6.5; TER.contains(Point(p)) and (lambda f, y: (box3('v_pl', f, -1.5, 1.5, -.35, .35, y + .38, y + .46, L3('#4f4a45'), 'nsewtb'), box3('v_pl', f, -1.3, -1.0, -.3, .3, y, y + .38, L3('#8d8a84'), 'nsew'), box3('v_pl', f, 1.0, 1.3, -.3, .3, y, y + .38, L3('#8d8a84'), 'nsew')))(Fr(*p, .9), YG(*p))
    for t in np.arange(0, 2 * pi, pi / 5): p = np.array(c) + np.array((cos(t), sin(t))) * 27; SITEU.contains(Point(p)) and not stair.buffer(6).contains(Point(p)) and box3('v_pl', Fr(*p, -t), -.25, .25, -1.1, 1.1, YG(*p) - .2, YG(*p) + .45, L3('#55585a'), 'nsewt')
    # 자전거 대여소, 은색 접이문, 줄 볼라드, 안내판
    l = LineString(D_((560, 846), (606, 812), (660, 766), (706, 716)))
    for i, s in enumerate(np.arange(4, l.length - 2, 2.1)):
        p = l.interpolate(s).coords[0]
        if not SITEU.contains(Point(p)): continue
        f = Fr(*p, 2.3); y = YG(*p); box3('paint', f, .95, 1.12, -.1, .1, y - .1, y + .85, '#8d9294', 'nsewt'); box3('paint', f, .94, 1.13, -.11, .11, y + .68, y + .8, '#2f9a5a', 'nsewt'); rq.random() < .6 and bike(f, y)
    p = l.interpolate(2).coords[0]; f, y = panel(p, .7, .7, 1.9, .2, '#f2f4f3'); box3('paint', f, -.35, .35, .1, .11, y + 1.7, y + 2.1, '#2f9a5a', 's')
    for k, (a, b) in enumerate(((D(330, 806), D(356, 800)), (D(426, 786), D(440, 778)))):
        for i in range(12 if k == 0 else 6): t = i / (12 if k == 0 else 6); p = (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t); q = pl(p); y = YG(*p); dx = (b[0] - a[0]) / dist(a, b) * .34; dz = (b[1] - a[1]) / dist(a, b) * .34; P = [(q[0] - dx * cos(v), y + .55 + .42 * sin(v), q[1] - dz * cos(v)) for v in np.linspace(0, pi, 9)]; P = [(P[0][0], y, P[0][2])] + P + [(P[-1][0], y, P[-1][2])]; [bar('paint', m, o, .05, '#d5d9da') for m, o in zip(P, P[1:])]
    f, y = panel(D(440, 806), .5, 1.1, .8, .95, '#2f7fd0'); box3('paint', f, -.5, .5, .091, .095, y + 1.52, y + 1.7, '#f2f6fa', 's'); [box3('paint', f, -.1, .45, .091, .095, y + 1.38 - i * .1, y + 1.42 - i * .1, '#dbe9f6', 's') for i in range(4)]; box3('paint', f, -.48, -.16, .091, .095, y + 1.05, y + 1.42, '#f2f6fa', 's')
    for p in D_((318, 826), (334, 836), (352, 846)): x, z = pl(p); y = YG(*p); cyl('paint', x, z, y, y + .08, .22, n=14, col='#2f3234'); [cyl('paint', x, z, y + .08 + i * .15, y + .23 + i * .15, .035, n=8, col='#e0b62a' if i % 2 else '#26282a', cap=False) for i in range(6)]
    ex = TER.exterior; s = ex.project(Point(D(330, 790)))
    TER.exterior and [(lambda p: None)(0)]
def garden():
    for g in SITE:
        if g is CS or g.area < 9000: continue
        r = max(geoms(g.buffer(-5), 0), key=lambda q: q.area).exterior; big = [v['line'] for v in SEG if v['name'] in ('세종대로', '서소문로', '칠패로')]; plant([tuple(r.interpolate(s).coords[0]) for s in np.arange(8, r.length, 26) if min(l.distance(r.interpolate(s)) for l in big) < 45], ('ginkgo', 'round'))
    plant(D_((560, 560), (600, 585), (648, 600), (700, 620), (640, 640), (590, 690), (545, 725), (480, 716), (455, 820), (400, 846), (520, 838), (345, 830), (300, 806), (660, 622)), ('pine',), (1.0, 1.25)); plant(D_((690, 520), (715, 545), (745, 535), (770, 500), (790, 440), (810, 390), (830, 340), (640, 505), (560, 470), (850, 320), (775, 555)), ('pine', 'pine', 'round'), (.95, 1.2))
    plant(D_((30, 500), (90, 610), (150, 680), (215, 740), (480, 690), (540, 640), (590, 600)), ('pine', 'round', 'maple'), (.8, 1)); plant(D_((705, -95), (745, -110), (775, -85), (700, -50), (845, -285), (880, -270), (580, 290), (620, 275), (660, 295), (700, 330)), ('round', 'ginkgo', 'maple'), (.8, 1.05))
    for i_ in range(70): p = D(rq.uniform(20, 720), rq.uniform(440, 820)); q = Point(p); (TER.buffer(-3).contains(q) and not FPB.buffer(3).contains(q) and not stair.buffer(4).contains(q)) and bush(*p, rq.uniform(.6, 1.05))
    w = toward(Ws(B['shin'].simplify(.5)), S_, 30)
    for s0, s1 in ((2, w.L * .46), (w.L * .88, w.L - 1)): A, B_ = w.P(s0, 4.2, 0), w.P(s1, 4.2, 0); w.box('v_pl', s0 - .5, s1 + .5, 2.9, 5.5, by_('shin') - 1, by_('shin') + .3, '#c9c4ba', 'frlt'); [blob(*(lambda p: (p[0], by_('shin') + .75, p[2]))(w.P(s, 4.2, 0)), 1.1, .75, 1.1, rq.choice(['#7ba648', '#6d9a3f', '#8db352'])) for s in np.arange(s0 + .6, s1, 1.4)]
    hedge(D_((640, 590), (690, 575), (742, 585))); hedge(D_((700, 540), (760, 556))); hedge(D_((560, 866), (610, 826), (668, 782)), 1.0, .6)
def roads():
    for n, sd, st in (('세종대로7길', -1, 44), ('세종대로9길', 1, 44), ('세종대로', 1, 60)):      # 게임 길의 가로등 사이에 로드뷰의 굽은 가로등을 드문드문
        for p, d in along(n, sd, .8, st, 30): (not FP.buffer(1.5).contains(Point(p)) and not CS.contains(Point(p))) and cobra(p, d, 9.6 if n == '세종대로' else 7.6, 3 if n == '세종대로' else 2.2)
    for n, sd in (('세종대로9길', 1), ('세종대로9길', -1), ('삼성본관 남쪽 길', -1)):
        for p, d in along(n, sd, .55, 5.5, 10): not FP.buffer(1).contains(Point(p)) and bollard(p)
    for p, a in (((262, 350), .6), ((232, 290), 1.2), ((338, 388), 0), ((430, 378), -.2), ((893, 520), 1.5), ((1012, -460), 1.5), ((410, 440), 1.4)): SITEU.buffer(-2.5).contains(Point(D(*p))) and not FP.buffer(2).contains(Point(D(*p))) and car(*D(*p), a)
    c = ['#e9ecee', '#2b2d30', '#b8302a', '#33507f', '#8f9496']
    for i in range(6): p = np.array(D(300, 340)) + np.array((.55, .83)) * i * 1.9; SITEU.contains(Point(p)) and not FPB.contains(Point(p)) and scooter(Fr(*p, -.3 + rq.uniform(-.1, .1)), YG(*p), c[i % 5])
    for q, t in ((D(168, 640), '30'), (D(470, 455), '30')): q = shapely.ops.nearest_points(SITEU.buffer(-.9), Point(q))[0].coords[0]; f, y = panel(q, .8, .05, .1, 2.2, '#8f9496'); [(lambda T: [tri('paint', T[0], T[k], T[k + 1], ((0, 0),) * 3, c_) for k in range(1, 15)])([f(r * cos(a), o, y + 2.6 + r * sin(a)) for a in np.linspace(0, 2 * pi, 17)[:-1]]) for r, o, c_ in ((.36, .1, '#d8302f'), (.27, .11, '#f6f7f7'))]; [box3('paint', f, a, b, .115, .12, y + u, y + v, '#1f2123', 's') for a, b, u, v in ((-.17, -.04, 2.72, 2.76), (-.07, -.03, 2.46, 2.76), (-.16, -.04, 2.6, 2.63), (-.17, -.04, 2.46, 2.5), (.03, .07, 2.46, 2.76), (.13, .17, 2.46, 2.76), (.03, .17, 2.72, 2.76), (.03, .17, 2.46, 2.5))]
    # 전봇대와 늘어진 전선(뒷골목)
    for q in (((-40, 300), (40, 205), (120, 128), (210, 60)), ((420, -8), (520, -4), (610, -18)), ((655, -150), (590, -182), (530, -250))):
        T_ = []
        for p in D_(*q):
            p = shapely.ops.nearest_points(SITEU.buffer(-.7).difference(FP.buffer(.6)), Point(p))[0].coords[0]; x, z = pl(p); y = YG(*p); cyl('v_pl', x, z, y - .3, y + 9.5, .17, .11, 10, '#b5b2aa', False); bar('paint', (x - .9, y + 8.8, z), (x + .9, y + 8.8, z), .09, '#7d8183'); cyl('paint', x + .35, z, y + 7.2, y + 8.1, .24, n=10, col='#9a9fa1'); T_.append((x, y, z))
        for a, b in zip(T_, T_[1:]):
            for o, h in ((-.8, 8.85), (0, 8.85), (.8, 8.85), (.1, 6.4)): P = [(a[0] + (b[0] - a[0]) * t + o, a[1] + (b[1] - a[1]) * t + h - 2.6 * t * (1 - t), a[2] + (b[2] - a[2]) * t) for t in np.linspace(0, 1, 7)]; [bar('paint', m, n, .03, '#26282a') for m, n in zip(P, P[1:])]
    w = max((w for w in Ws(B['bt0'].simplify(.5)) if w.n[0] > .8), key=lambda w: w.L)
    for i in range(13):                                       # 부영태평 앞 광장의 어두운 줄무늬
        s = w.L * (.12 + i * .062); q = [w.P(s + a, b, 0) for a, b in ((0, 20), (1.1, 20), (1.1, 9), (0, 9))]; R_ = [(p[0] * S + OX, p[2] * S + OZ) for p in q]; SITEU.buffer(-3).contains(Polygon(R_)) and quad('v_pl', *[(p[0], YG(*r) + .04, p[2]) for p, r in zip(q, R_)], None, L3('#7d7c79'))
def subway():
    for n, p in ((8, (1215, -600)), (9, (455, -268))):
        g = at(D(*p)) or min(SITE, key=lambda q: q.distance(Point(D(*p)))); q = g.buffer(-5).difference(FP.buffer(4)); q = shapely.ops.nearest_points(q, Point(D(*p)))[0].coords[0]; f = Fr(*q, .42); y = YG(*q); [box3('v_st', f, *z, y - .5, y + 1, L3('#c9c6c0'), 'nsewt') for z in ((-4, 4, -1.9, -1.6), (-4, 4, 1.6, 1.9), (3.7, 4, -1.9, 1.9))]; box3('paint', f, -4, 3.7, -1.6, 1.6, y, y + .03, '#26292b', 't')
        for i in range(9): box3('v_pl', f, -4 + i * .42, -3.58 + i * .42, -1.6, 1.6, y + .03, y + .05, L3('#%02x%02x%02x' % ((150 - i * 13,) * 3)), 't')
        box3('v_gl', f, -4, 4, -1.78, -1.74, y + 1, y + 2.9, '#9fb9be', 'ns'); box3('v_gl', f, -4, 4, 1.74, 1.78, y + 1, y + 2.9, '#9fb9be', 'ns'); box3('paint', f, -4.4, 4.4, -2.3, 2.3, y + 3.1, y + 3.32, '#7f8f96', 'nsewtb'); box3('v_gl', f, -4.2, 4.2, -2.1, 2.1, y + 3.33, y + 3.36, '#a9c3ca', 't'); [bar('paint', f(a, b, y), f(a, b, y + 3.1), .13, '#aab2b6') for a in (-3.8, -1.2, 1.4, 3.8) for b in (-1.75, 1.75)]
        nn = np.subtract(f(0, -1, 0), f(0, 0, 0)); [SQ.append(('x%d' % n, *(lambda v: (v[0], y + 2.35, v[2]))(f(0, -2.34 * s, 0)), 1.6, .76, nn[0] * s, nn[2] * s, '시청역 출구')) for s in (1, -1)]

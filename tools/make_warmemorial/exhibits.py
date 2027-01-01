# 야외전시장: 비행기·전차·대포·미사일·함정·헬리콥터. 자리와 방향, 크기는 스카이뷰에서 잰 것
from mk import *
HD = lambda N, T: degrees(atan2(N[1] - T[1], N[0] - T[0]))
GR_ = '#2a2d30'
def wheel(f, a, b, y, r=.4, w=.25): pipe('paint', f(a, b - w / 2, y + r), f(a, b + w / 2, y + r), r, r, 12, '#1d1f21'); pipe('paint', f(a, b - w / 2 - .01, y + r), f(a, b + w / 2 + .01, y + r), r * .5, r * .5, 8, '#9a9ea0')
def half(m, f, P, y, t, col, di=0., s=(1, -1), b0=0):    # 좌우 날개: P = (a, b) 반쪽 윤곽, di = 끝으로 갈수록 올라가는 비율
    for k in s: slab(m, [f(a, k * b, y + (b - b0) * di) for a, b in P], t, col)
def fin(m, f, P, t, col, b=0.): prism(m, f.sub(0, b), P, -t / 2, t / 2, col)
def roundel(f, a, b, y, r):                              # 태극 무늬 표지
    for c, q in (('#f4f4f2', 1.0),): flat_disc(f, a, b, y, r * q, c)
    flat_disc(f, a, b, y + .012, r * .8, '#c8242c'); flat_disc(f, a, b, y + .024, r * .8, '#23408f', pi)
def flat_disc(f, a, b, y, r, c, t0=0): n = 12 if t0 == 0 and c == '#f4f4f2' else 6; T = 2 * pi if n == 12 else pi; P = [f(a + r * cos(t0 + T * i / n), b - r * sin(t0 + T * i / n), y) for i in range(n + 1)]; [tri('paint', *(lambda q: q if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1] > 0 else q[::-1])([f(a, b, y), P[i], P[i + 1]]), ((0, 0),) * 3, c) for i in range(n)]
def star(f, a, b, y, r, s=1):                            # 미군 표지: 푸른 원 + 흰 별 + 흰 막대
    flat_disc(f, a, b, y, r, '#f4f4f2'); [flat_disc(f, a, b, y + .01, r * .92, '#23305a', t) for t in (0, pi)]; P = [f(a + (r * .9 if i % 2 == 0 else r * .36) * cos(i * pi / 5), b + (r * .9 if i % 2 == 0 else r * .36) * sin(i * pi / 5), y + .02) for i in range(10)]; [tri('paint', *(lambda q: q if np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[1] > 0 else q[::-1])([f(a, b, y + .02), P[i], P[(i + 1) % 10]]), ((0, 0),) * 3, '#f6f6f4') for i in range(10)]
def gear(f, L, n_=(-.15, 0), m=((-.55, 1.2), (-.55, -1.2)), h=1.4, r=.38):
    y = gy(f)
    for t, b in (n_, *m): bar('paint', f(t * L, b, y + r), f(t * L, b, y + h + .6), .13, '#c9cccd'); wheel(f, t * L, b, y, r if t != n_[0] else r * .8)
def frame_(N, T): return PF(*N, HD(N, T)), hypot(N[0] - T[0], N[1] - T[1]) / 4
def prop(f, a, b, y, r, n=3, c='#33363a'): ball('paint', f(a, b, y), .22, '#9a9ea0', 8, 4, 1, -.5); [bar('paint', f(a + .05, b, y), f(a + .05, b + r * cos(t), y + r * sin(t)), .13, c) for t in np.arange(0, 2 * pi, 2 * pi / n) + .5]
# ── B-52D ──
def b52():
    N, T = (3309, 1487), (3461, 1615); f, L = frame_(N, T); y = gy(f) + 1.2; c, c2, K_ = '#8fa09f', '#869796', '#26282b'
    body('v_pl', f, [(0, .25, .3, 2.0), (-1.2, .95, 1.1, 2.1), (-3.5, 1.35, 1.75, 2.35), (-7, 1.5, 1.95, 2.4), (-26, 1.5, 1.95, 2.4), (-36, 1.25, 1.6, 2.6), (-44, .8, 1.1, 2.95), (-47.6, .55, .7, 3.15), (-L, .12, .2, 3.2)], c, 16, y)
    body('v_pl', f, [(0.02, .2, .25, 1.95), (-1.25, .97, 1.12, 2.08)], K_, 16, y); [box3('paint', f, -4.3, -2.6, b - .55, b + .55, y + 3.75, y + 4.12, '#1c2a33', 'nsewt') for b in (0,)]; prism('v_pl', f, [(-4.2, y + 3.7), (-2.2, y + 3.45), (-3.0, y + 4.25), (-4.6, y + 4.35), (-6, y + 4.25)], -.8, .8, c)
    # 날개(스카이뷰의 꼭짓점)
    Q = lambda p: (lambda d: ((d[0] * cos(-AL) * 0 + 0, 0)))(p)
    wg = [(-10.6, 1.0), (-28.3, 27.6), (-31.0, 28.2), (-20.5, 1.2)]
    for s in (1, -1):
        slab('v_pl', [f(a, s * b, y + 4.0 - b * .055) for a, b in wg], .55, c2); slab('v_pl', [f(a, s * b, y + 4.02 - b * .055 + .01) for a, b in ((-10.8, 1.0), (-28.3, 27.3), (-28.9, 27.4), (-12.0, 1.0))], .6, '#7c8c8b')
        for t, l in ((.33, 1), (.62, 1)):                 # 두 개씩 묶인 엔진
            a0, b0 = -10.6 - 17.7 * t, 1 + 26.6 * t; ye = y + 2.35 - b0 * .055; prism('v_pl', f.sub(0, s * b0), [(a0 + 2.6, ye + .2), (a0 - 2.8, ye + 1.3), (a0 - 3.8, ye + 1.3), (a0 + .2, ye - .2)], -.14, .14, c2)
            for d in (-.62, .62): body('v_pl', f.sub(a0 + 3.6, s * (b0 + d)), [(0, .5, .5, 0), (-.9, .62, .62, 0), (-3.2, .6, .6, 0), (-5.2, .36, .36, 0)], '#9aa6a5', 12, ye); pipe('paint', f(a0 + 3.62, s * (b0 + d), ye), f(a0 + 3.3, s * (b0 + d), ye), .42, .36, 12, '#1d1f21'); pipe('paint', f(a0 - 1.55, s * (b0 + d), ye), f(a0 - 2.1, s * (b0 + d), ye), .3, .22, 10, '#3a3d40')
        b0 = 22.5; a0 = -10.6 - 17.7 * .81; body('v_pl', f.sub(a0 + 4.4, s * b0), [(0, .05, .05, 0), (-1.5, .5, .5, 0), (-6, .55, .55, 0), (-9.5, .08, .08, 0)], c, 12, y + 1.9); prism('v_pl', f.sub(0, s * b0), [(a0 + 1, y + 2.3), (a0 - 2, y + 3.0), (a0 - 3, y + 3.0), (a0 - 1.5, y + 2.3)], -.1, .1, c)
        bar('paint', f(-25.5, s * 24.2, y - 1.0), f(-25.5, s * 24.2, y + 2.6), .16, '#c9cccd'); wheel(f, -25.5, s * 24.2, y - 1.2, .4); half('v_pl', f, [(-39.5, .6), (-44.6, 7.8), (-46.4, 7.9), (-45.2, .5)], y + 3.2, .28, c2, 0, (s,))
    fin('v_pl', f, [(-35.5, y + 4.0), (-38.8, y + 5.2), (-43.8, y + 12.6), (-46.8, y + 12.6), (-46.2, y + 4.0)], .5, c); [bar('paint', f(-46.0, 0, y + 5 + i * 2), f(-44.9, 0, y + 5.1 + i * 2), .07, '#5f6d6c') for i in range(4)]
    for a in (-13.5, -27.5):
        for b in (-.95, .95): bar('paint', f(a, b, y - 1), f(a, b, y + 1), .3, '#c4c8c9'); [wheel(f, a + d, b + e, y - 1.2, .62, .3) for d in (-.0,) for e in (-.3, .3)]
    w = 1; q = f(-16, 1.53, 0); signf('usaf', f, -17, 1.52, y + 2.6, 5.6, '전쟁기념관 전시물', (0, 1)); signf('usaf', f, -17, -1.52, y + 2.6, 5.6, '전쟁기념관 전시물', (0, -1)); star(f, -24.2, 20, y + 4.0 - 20 * .055 + .32, 1.5)
# ── 수송기 ──
def transport(N, T, span, c, L=None, wy=4.0, boom=False, tex='v_pl', eng=2, ht=1.2, white=False, rnd=(1.55, 1.75)):
    f, L_ = frame_(N, T); L = L or L_; y = gy(f) + ht; W = span / 2; rw, rh = rnd; c2 = L3(c, .94)
    wa = -L * .30
    if boom:                                              # C-119: 굵은 몸통 + 두 가닥 꼬리
        body(tex, f, [(0, .5, .6, 1.6), (-1.0, 1.35, 1.5, 1.9), (-3, 1.75, 2.0, 2.1), (-15.5, 1.75, 2.0, 2.1), (-17.2, 1.2, 1.5, 2.3), (-17.9, .4, .6, 2.6)], c, 14, y); wy = 4.1; wa = -5.5
        for s in (1, -1):
            body(tex, f.sub(-3.0, s * 4.4), [(0, .8, .8, 0), (-.5, .95, .95, 0), (-5, .9, .95, 0), (-10, .5, .6, .15), (-L + 4.2, .3, .4, .35), (-L + 3.0, .1, .2, .4)], c, 12, y + 3.1); prop(f, -2.8, s * 4.4, y + 3.1, 2.2, 4); fin(tex, f, [(-L + 4.5, y + 2.0), (-L + 3.6, y + 6.6), (-L + 1.2, y + 6.8), (-L + .4, y + 2.2)], .22, c, s * 4.4)
        slab(tex, [f(-L + 3.8, -4.6, y + 3.6), f(-L + 3.8, 4.6, y + 3.6), f(-L + 1.2, 4.6, y + 3.6), f(-L + 1.2, -4.6, y + 3.6)], .22, c2)
    else:
        body(tex, f, [(0, .25, .3, 1.5), (-.9, 1.0, 1.05, 1.75), (-2.6, rw, rh, 2.0), (-L * .58, rw, rh, 2.0), (-L * .8, rw * .6, rh * .68, 2.5), (-L * .96, .2, .4, 3.0), (-L, .08, .15, 3.1)], c, 16, y); half(tex, f, [(-L * .84, .2), (-L * .87, span * .18), (-L * .93, span * .19), (-L * .95, .2)], y + 3.2, .2, c2); fin(tex, f, [(-L * .70, y + 3.4), (-L * .82, y + 4.3), (-L * .88, y + 7.6), (-L * .955, y + 7.7), (-L * .98, y + 3.0)], .28, c)
        for s in (1, -1): body(tex, f.sub(wa + 2.6, s * W * .30), [(0, .75, .75, 0), (-.5, .9, .9, 0), (-3.4, .8, .85, 0), (-6, .2, .3, .1)], c, 12, y + wy - .25); prop(f, wa + 2.75, s * W * .30, y + wy - .25, 2.0, 4 if L > 20 else 3)
    half(tex, f, [(wa + .8, 0), (wa + .5, W * .35), (wa - .6, W), (wa - 2.2, W), (wa - 3.9, W * .35), (wa - 4.1, 0)], y + wy, .42, c2, .02); [box3('paint', f, -2.3, -1.25, b - .5, b + .5, y + 2.6 + (.3 if boom else 0), y + 3.35 + (.3 if boom else 0), '#1f2c34', 'nsewt') for b in (-.62, .62)]; prism(tex, f, [(-3.4, y + 3.3), (-1.0, y + 3.0), (-1.7, y + 3.75), (-3.6, y + 4.0)], -1.05, 1.05, c)
    [(box3('paint', f, a - .2, a + .2, s * (rw + .0) - .05, s * (rw + .0) + .05, y + 2.25, y + 2.65, '#22303a', 'ns')) for a in np.arange(-L * .2, -L * .6, -1.7) for s in (1, -1)]; gear(f, L, (-.08, 0), ((-.38, 2.2), (-.38, -2.2)), ht + .4, .55); roundel(f, wa - 1.9, W * .72, y + wy + .22 + W * .72 * .02, .95); roundel(f, wa - 1.9, -W * .72, y + wy + .22 + W * .72 * .02, .95); return f, y
# ── 전투기 ──
def jet(N, T, c, span, L=None, sweep=35, tex='v_pl', r=.62, delta=False, nose='#2a2d30', bubble=True, twin=False, stripe=None, ht=1.1, star_=False):
    f, L_ = frame_(N, T); L = L or L_; y = gy(f) + ht; W = span / 2; k = tan(radians(sweep)); c2 = L3(c, .95); ra = -L * .36; rc = L * (.36 if delta else .24); tc = rc * (.18 if delta else .55)
    body(tex, f, [(0, .05, .05, .95), (-L * .06, r * .5, r * .5, 1.0), (-L * .16, r * .85, r * 1.0, 1.1), (-L * .3, r * (1.5 if twin else 1.05), r * 1.2, 1.15), (-L * .7, r * (1.5 if twin else 1.05), r * 1.15, 1.15), (-L * .92, r * (1.15 if twin else .7), r * .75, 1.2), (-L, r * (.95 if twin else .5), r * .55, 1.25)], c, 14, y); nose and body('paint', f, [(.02, .05, .05, .95), (-L * .062, r * .52, r * .52, 1.0)], nose, 12, y)
    half(tex, f, [(ra, r * .8), (ra - W * k, W), (ra - W * k - tc, W), (ra - rc, r * .8)], y + .85, .16, c2, -.01); half(tex, f, [(-L * .80, r * .5), (-L * .80 - W * .42 * k, W * .46), (-L * .80 - W * .42 * k - L * .06, W * .46), (-L * .94, r * .5)], y + 1.3, .1, c2, -.15 if twin else 0); fin(tex, f, [(-L * .66, y + 1.7), (-L * .74, y + 2.0), (-L * .87, y + 1.2 + L * .22), (-L * .96, y + 1.2 + L * .22), (-L * .95, y + 1.6)], .16, c)
    body('v_gl', f.sub(-L * .15, 0), [(0, .1, .1, 0), (-L * .04, .36, .5, 0), (-L * .10, .4, .55, 0), (-L * .17, .12, .15, .1)], '#31434e', 10, y + 1.1 + r * .8); [pipe('paint', f(-L * .99, b, y + 1.25), f(-L * 1.03, b, y + 1.25), r * .5, r * .42, 10, '#4a4d50') for b in ((-.45, .45) if twin else (0,))]
    if twin: [box3(tex, f, -L * .42, -L * .27, s * r * 1.55 - .22, s * r * 1.55 + .22, y + .65, y + 1.65, L3(c, .9), 'nsewtb') for s in (1, -1)]
    if stripe: [slab('paint', [f(ra - W * k * t - .05, s * W * t, y + .95), f(ra - W * k * (t + .1), s * W * (t + .1), y + .95), f(ra - W * k * (t + .1) - tc * 1.2, s * W * (t + .1), y + .95), f(ra - W * k * t - tc * 1.2, s * W * t, y + .95)], .02, stripe) for s in (1, -1) for t in (.45,)]
    gear(f, L, (-.18, 0), ((-.56, 1.1), (-.56, -1.1)), ht, .33); (star if star_ else roundel)(f, ra - W * k * .7 - tc * .6, W * .7, y + .95, .5); roundel(f, ra - W * k * .7 - tc * .6, -W * .7, y + .95, .5)
# ── 프로펠러 훈련기·정찰기 ──
def light(N, T, span, c, L=None, high=False, tip='#c83a2a', r=.5, ht=.55):
    f, L_ = frame_(N, T); L = L or L_; y = gy(f) + ht; W = span / 2; wa = -L * .2; body('v_pl', f, [(0, .25, .3, 1.0), (-.25, r * .9, r, 1.0), (-1.3, r, r * 1.1, 1.0), (-L * .45, r, r * 1.15, 1.05), (-L * .8, r * .45, r * .55, 1.2), (-L, .08, .15, 1.3)], c, 12, y); tip and body('paint', f, [(.03, .24, .3, 1.0), (-.26, r * .93, r * 1.03, 1.0), (-.9, r * 1.02, r * 1.08, 1.0)], tip, 12, y); prop(f, .15, 0, y + 1.0, 1.15, 2 if L < 8.5 else 3)
    yw = y + (1.85 if high else .62); half('v_pl', f, [(wa, 0), (wa - .05, W * .9), (wa - .3, W), (wa - 1.15, W), (wa - 1.55, 0)], yw, .18, c, 0 if high else .05); tip and half('paint', f, [(wa - .02, W * .84), (wa - .25, W + .03), (wa - 1.2, W + .03), (wa - 1.22, W * .84)], yw + (0 if high else .05 * W * .0), .2, tip, 0 if high else .05); high and [bar('paint', f(wa - .6, s * .4, y + .6), f(wa - .6, s * W * .45, yw), .09, c) for s in (1, -1)]
    half('v_pl', f, [(-L * .84, .05), (-L * .86, span * .17), (-L * .95, span * .17), (-L * .97, .05)], y + 1.35, .1, c); fin('v_pl', f, [(-L * .80, y + 1.4), (-L * .9, y + 2.5), (-L * .99, y + 2.5), (-L, y + 1.1)], .1, tip or c); body('v_gl', f.sub(-L * .2, 0), [(0, .15, .1, 0), (-.5, .38, .42, 0), (-L * .22, .38, .42, 0), (-L * .3, .1, .1, 0)], '#33454f', 10, y + 1.55); gear(f, L, (-.93, 0), ((-.18, 1.0), (-.18, -1.0)), .5, .3); [roundel(f, wa - .75, s * W * .62, yw + .11 + (0 if high else .05 * W * .62), .42) for s in (1, -1)]
# ── 전차·장갑차·대포·트럭 ──
GN = ['#56603c', '#4c5638', '#606a46', '#5a5a3c']
def tank(x, y_, d, L=6.4, W=3.1, c=None, tex='v_pl', gun=4.2, tur='round', el=.08, turn=0):
    f = PF(x, y_, d); y = gy(f); c = c or rq.choice(GN); h = L / 2
    for s in (1, -1):                                     # 궤도와 바퀴
        b = s * (W / 2 - .28); prism('paint', f, [(-h + .1, y + .55), (-h + .75, y), (h - .9, y), (h, y + .6), (h - .35, y + .95), (-h + .3, y + .95)], b - .27, b + .27, '#33352f'); [pipe('paint', f(a, b + s * .2, y + .42), f(a, b + s * .31, y + .42), .36, .36, 10, L3(c, .85)) for a in np.linspace(-h + 1.05, h - 1.15, 5)]; box3(tex, f, -h + .1, h - .1, b - .34, b + .34, y + .98, y + 1.06, L3(c), 'nsewtb')
    prism(tex, f, [(-h + .1, y + .5), (h - .5, y + .45), (h - .05, y + .85), (h - 1.3, y + 1.4), (-h + .2, y + 1.4)], -W / 2 + .55, W / 2 - .55, c); g = f.sub(.15, 0, radians(turn))
    if tur == 'round': loft(tex, [[g(cos(i * 2 * pi / 14) * r * 1.15, sin(i * 2 * pi / 14) * r, y + hh) for i in range(14)][::-1] for r, hh in ((1.05, 1.38), (1.12, 1.62), (.98, 1.95), (.6, 2.18))], c)
    elif tur == 'box': prism(tex, g, [(-1.3, y + 1.4), (1.1, y + 1.4), (.85, y + 2.1), (-1.25, y + 2.1)], -.95, .95, c)
    if tur: p0, p1 = g(.9, 0, y + 1.75), g(.9 + gun, 0, y + 1.75 + gun * el); box3(tex, g, .8, 1.35, -.34, .34, y + 1.52, y + 2.0, L3(c, .9), 'nsewtb'); pipe('paint', p0, p1, .1, .075, 8, L3(c, .9)); pipe('paint', g(.55 + gun, 0, y + 1.75 + gun * el * .92), g(.95 + gun, 0, y + 1.75 + gun * el), .14, .14, 8, L3(c, .7)); q = g(-.35, .4, 0); cyl('paint', q[0], q[2], y + 2.05, y + 2.35, .3, n=10, col=L3(c, .8)); pipe('paint', g(-.2, .4, y + 2.5), g(.9, .4, y + 2.55), .035, .03, 5, '#2b2d28')
    else: box3(tex, f, -h + .4, h - 1.5, -W / 2 + .5, W / 2 - .5, y + 1.4, y + 2.1, L3(c), 'nsewt'); q = f(.5, .3, 0); cyl('paint', q[0], q[2], y + 2.1, y + 2.5, .4, n=10, col=L3(c, .8)); pipe('paint', f(.6, .3, y + 2.45), f(1.9, .3, y + 2.5), .05, .04, 6, '#2b2d28')
def gun(x, y_, d, L=4.5, c=None, el=.35, r=.1):           # 끌고 다니는 대포
    f = PF(x, y_, d); y = gy(f); c = c or rq.choice(GN); [pipe('paint', f(0, s * .85 - .13, y + .55), f(0, s * .85 + .13, y + .55), .55, .55, 12, '#26282a') for s in (1, -1)]; [pipe('paint', f(0, s * .85 - .14, y + .55), f(0, s * .85 + .14, y + .55), .3, .3, 8, L3(c)) for s in (1, -1)]; bar('paint', f(0, -.85, y + .55), f(0, .85, y + .55), .16, L3(c)); [bar('paint', f(0, s * .25, y + .6), f(-2.9, s * .8, y + .15), .17, L3(c)) for s in (1, -1)]; slab('v_pl', [f(.45, -.95, y + .7), f(.45, .95, y + .7), f(.15, .95, y + 1.65), f(.15, -.95, y + 1.65)], .06, c, (.9, .2, 0)); box3('paint', f, -.9, .5, -.17, .17, y + .85, y + 1.2, L3(c, .9), 'nsewtb'); pipe('paint', f(-.9, 0, y + 1.05), f(L * .8, 0, y + 1.1 + L * .8 * el), r * 1.3, r, 9, L3(c, .95)); pipe('paint', f(L * .74, 0, y + 1.1 + L * .74 * el), f(L * .8 + .1, 0, y + 1.1 + L * .82 * el), r * 1.7, r * 1.7, 9, L3(c, .8))
def truck(x, y_, d, c='#4a5238', tarp='#5f6748'):
    f = PF(x, y_, d); y = gy(f); box3('paint', f, -3.1, 3.1, -1.0, 1.0, y + .7, y + 1.0, '#33362c', 'nsewtb'); box3('paint', f, 1.9, 3.1, -.8, .8, y + 1.0, y + 1.75, c, 'nsewt'); box3('paint', f, .6, 1.9, -1.05, 1.05, y + 1.0, y + 2.3, c, 'nsewt'); box3('paint', f, 1.9, 1.93, -.85, .85, y + 1.8, y + 2.2, '#1f2b31', 'e'); prism('v_pl', f.sub(0, 0, pi / 2), [(-1.1, y + 1.0), (1.1, y + 1.0), (1.1, y + 2.4), (.6, y + 2.8), (-.6, y + 2.8), (-1.1, y + 2.4)], -3.1, .45, tarp); [wheel(f, a, s * .85, y, .5, .3) for a in (-2.3, -1.2, 2.3) for s in (1, -1)]
def missile(x, y_, d, L, r, c, el=0., fins=4, launcher='#56603c', nose='#c83a2a', h=1.4, tail=.9):
    f = PF(x, y_, d); y = gy(f) + h; t = lambda a: y + (a + L / 2) * tan(radians(el)); up = lambda a, b, dy=0: f(a * cos(radians(el)) - (L / 2) * (cos(radians(el)) - 1) * 0, b, t(a) + dy)
    n = 12; R = [(-L / 2, r), (L / 2 - r * 5, r), (L / 2 - r * 2, r * .62), (L / 2, .03)]; loft('v_pl', [[up(a, -cos(i * 2 * pi / n) * q, sin(i * 2 * pi / n) * q) for i in range(n)] for a, q in R], c); loft('paint', [[up(a, -cos(i * 2 * pi / n) * q, sin(i * 2 * pi / n) * q) for i in range(n)] for a, q in ((L / 2 - r * 2, r * .64), (L / 2 + .03, .04))], nose)
    for a0, sp, ch in ((-L / 2 + .1, tail, .9), (L * .1, tail * .7, .6)):
        for b, v in ((1, 0), (-1, 0), (0, 1), (0, -1)): q = [up(a0 + ch * 1.3, b * r * .9, v * r * .9), up(a0 + ch * .5, b * (r + sp), v * (r + sp)), up(a0, b * (r + sp), v * (r + sp)), up(a0, b * r * .9, v * r * .9)]; quad('v_pl', *q, None, L3(c)); quad('v_pl', *q[::-1], None, L3(c))
    if launcher: y0 = gy(f); box3('paint', f, -L * .32, L * .18, -.5, .5, y0, y0 + .4, L3(launcher), 'nsewt'); [bar('paint', f(a, s * .3, y0 + .3), up(a, 0, -r), .14, L3(launcher, .85)) for a in (-L * .25, L * .12) for s in (1, -1)]
def heli(x, y_, d, L=12.5, c='#56603c', big=False):       # 헬리콥터
    f = PF(x, y_, d); y = gy(f) + .55; k = L / 12.5; body('v_pl', f, [(4.0 * k, .1, .15, .8), (3.4 * k, .75 * k, .7 * k, .85), (1.6 * k, 1.15 * k, 1.1 * k, 1.1), (-1.4 * k, 1.15 * k, 1.1 * k, 1.15), (-3.0 * k, .5 * k, .6 * k, 1.5), (-7.6 * k, .18 * k, .24 * k, 1.9), (-8.2 * k, .1, .5 * k, 2.2)], c, 12, y); body('v_gl', f, [(4.02 * k, .1, .1, 1.0), (3.35 * k, .7 * k, .62 * k, 1.12), (2.0 * k, 1.02 * k, .78 * k, 1.45)], '#2f414b', 12, y); box3('v_pl', f, -1.6 * k, 1.2 * k, -.5 * k, .5 * k, y + 2.1 * k, y + 2.75 * k, L3(c, .9), 'nsewt'); q = f(0, 0, 0); cyl('paint', q[0], q[2], y + 2.7 * k, y + 3.25 * k, .12, n=8, col='#3a3d3a')
    for i in range(4 if big else 2): t = .6 + i * 2 * pi / (4 if big else 2); e = (cos(t) * 7 * k, sin(t) * 7 * k); m = (-sin(t) * .2, cos(t) * .2); slab('paint', [f(m[0], m[1], y + 3.2 * k), f(e[0] + m[0], e[1] + m[1], y + 3.0 * k), f(e[0] - m[0], e[1] - m[1], y + 3.0 * k), f(-m[0], -m[1], y + 3.2 * k)], .06, '#2c2f2c')
    fin('v_pl', f, [(-7.4 * k, y + 1.9 * k), (-8.1 * k, y + 3.5 * k), (-8.7 * k, y + 3.5 * k), (-8.3 * k, y + 1.9 * k)], .14, c); [bar('paint', f(-8.3 * k, .22, y + 3.3 * k), f(-8.3 * k + cos(t) * 1.2 * k, .22, y + 3.3 * k + sin(t) * 1.2 * k), .1, '#2c2f2c') for t in (.5, .5 + pi)]; half('v_pl', f, [(-5.6 * k, .1), (-5.7 * k, 1.3 * k), (-6.3 * k, 1.3 * k), (-6.4 * k, .1)], y + 1.8 * k, .07, c)
    for s in (1, -1): pipe('paint', f(-2.0 * k, s * 1.15, y - .5), f(2.6 * k, s * 1.15, y - .5), .06, .06, 6, '#2f322e'); [bar('paint', f(a * k, s * 1.15, y - .5), f(a * k, s * .6, y + .4), .07, '#2f322e') for a in (-1.2, 1.4)]
# ── 참수리 357호정 ──
def ship():
    f = UF(83.2, 45, -pi / 2); y = Y(WL + LIFT) - .5; c, c2 = '#8d969b', '#7f898e'; L = 18.4                         # 뱃머리 남쪽
    ST = [(-L, 3.3, 3.0), (-L * .5, 3.45, 3.1), (0, 3.4, 3.3), (L * .45, 2.7, 3.7), (L * .8, 1.3, 4.25), (L, .08, 4.7)]
    R = [[f(a, -w, y + h), f(a, -w * .82, y), f(a, w * .82, y), f(a, w, y + h)] for a, w, h in ST]
    for A_, B_ in zip(R, R[1:]): [quad('v_pl', *(lambda q: q)((A_[i], B_[i], B_[i + 1], A_[i + 1])) if 0 else (B_[i], A_[i], A_[i + 1], B_[i + 1]), None, L3(c if i != 1 else c2)) for i in range(3)]; quad('v_pl', A_[0], B_[0], B_[3], A_[3], None, L3('#6f787d')); quad('v_pl', A_[3], B_[3], B_[0], A_[0], None, L3('#6f787d'))
    quad('v_pl', *R[0], None, L3(c)); quad('v_pl', *R[0][::-1], None, L3(c)); [railing([(lambda p: (p[0], p[2]))(f(a, s * (w - .15), 0)) for a, w, h in ST[:4]], y + 3.15, .9, '#c9ced0', 1.8, 2) for s in (1, -1)]
    yd = y + 3.1; box3('v_pl', f, -7.5, 5.2, -2.2, 2.2, yd, yd + 2.2, L3('#a3abaf'), 'nsewt'); prism('v_pl', f, [(-2.2, yd + 2.2), (4.6, yd + 2.2), (3.5, yd + 4.5), (-2.2, yd + 4.5)], -1.9, 1.9, '#a8b0b4'); w_ = Wall(*[(p[0], p[2]) for p in (f(3.9, 1.7, 0), f(3.9, -1.7, 0))]); [box3('paint', f, 3.86, 4.06, b, b + .75, yd + 3.15, yd + 3.95, '#1f2a30', 'nsewt') for b in (-1.7, -.85, 0, .85)]; [box3('paint', f, a, a + .8, -1.93, 1.93, yd + 3.2, yd + 3.9, '#1f2a30', 'ns') for a in (-1.6, -.4, .8, 2.0)]
    q = f(-3.6, 0, 0); [bar('paint', f(-3.6 + a, b, yd + 2.2), f(-3.6, 0, yd + 9.5), .12, '#b3babd') for a, b in ((-.9, -.8), (-.9, .8), (.9, 0))]; [bar('paint', f(-3.6, -1.5 + .3 * i, yd + 6.3 + i), f(-3.6, 1.5 - .3 * i, yd + 6.3 + i), .09, '#b3babd') for i in range(3)]; pipe('paint', f(-3.6, 0, yd + 8.0), f(-3.6, 0, yd + 8.5), .8, .8, 12, '#d9dddf'); flagpole_(f(-3.6, 0, yd + 9.5))
    for a, k in ((9.0, 1.0), (-11.2, .85), (-15.3, .8)):   # 함포
        h = yd + (.55 if a > 0 else 0); p = f(a, 0, 0); cyl('v_pl', p[0], p[2], h - .6, h + .35, 1.15 * k, n=14, col=c2); g = f.sub(a, 0, 0 if a > 0 else pi); prism('v_pl', g, [(-1.0 * k, h + .35), (1.0 * k, h + .35), (.6 * k, h + 1.7 * k), (-.9 * k, h + 1.7 * k)], -.85 * k, .85 * k, '#99a2a6'); [pipe('paint', g(.7 * k, b, h + 1.05), g(3.4 * k, b, h + 1.5), .08, .06, 7, '#4a5054') for b in (-.28, .28)]
    [signf('ship', f, L * .52, s * 2.62, y + 2.1, 2.6, '전쟁기념관 전시물', (-.12, s)) for s in (1, -1)]
    # 배 둘레 나무 데크(ㄷ자)와 난간
    yk = Y(PL + LIFT) - .05
    for u0, v0, u1, v1 in ((78.2, 22, 80.6, 68.5), (86.0, 22, 89.2, 68.5), (78.2, 22, 89.2, 25)): g = UB(u0, v0, u1, v1); flat('v_pl', g, yk, '#9a7a58'); [w.f('v_pl', 0, w.L, 0, yk - 1.6, yk, '#7d6248') for w in Ws(g)]
    railing([pl(p) for p in U_((80.5, 68.4), (80.5, 25.1), (86.1, 25.1), (86.1, 68.4))], yk, 1.05, '#c3c8ca', 2.0, 3); box3('v_pl', f.sub(0, -4.0), -2.2, 2.2, -1.3, 1.2, yk, yk + .05, L3('#8f7050'), 'nsewt')
def flagpole_(p): import museum; museum.flagpole((p[0], p[2]), p[1], 2.4, 0, big=.6)
def boat(u, v, r, L=7.5, c='#8d969b'):
    f = UF(u, v, r); y = gy(f) + .5; ST = [(-L / 2, 1.1, 1.0), (0, 1.25, 1.1), (L * .32, .8, 1.3), (L / 2, .05, 1.6)]; R = [[f(a, -w, y + h), f(a, -w * .55, y), f(a, w * .55, y), f(a, w, y + h)] for a, w, h in ST]
    for A_, B_ in zip(R, R[1:]): [quad('v_pl', B_[i], A_[i], A_[i + 1], B_[i + 1], None, L3(c)) for i in range(3)]; quad('v_pl', A_[3], B_[3], B_[0], A_[0], None, L3('#6b6f70'))
    quad('v_pl', *R[0], None, L3(c)); quad('v_pl', *R[0][::-1], None, L3(c)); box3('v_pl', f, -1.5, .8, -.7, .7, y + 1, y + 2.0, L3('#a9b0b3'), 'nsewt'); box3('paint', f, .8, .84, -.6, .6, y + 1.5, y + 1.9, '#1f2a30', 'e'); [box3('v_pl', f, a, a + .3, -1.0, 1.0, y - .5, y + .15, L3('#b9b3a6'), 'nsewt') for a in (-2, 1.5)]
def plate(x, y_, d): f = PF(x, y_, d); y = gy(f); bar('paint', f(0, 0, y), f(0, 0, y + .9), .06, '#8f9496'); slab('paint', [f(-.35, -.2, y + .85), f(.35, -.2, y + .85), f(.35, .25, y + 1.1), f(-.35, .25, y + 1.1)], .04, '#2f5f4f')
def air():
    b52(); W_, CM = '#e9ebe9', '#ffffff'
    transport((3284, 912), (3318, 972), 22, W_, 13.3, wy=3.3, ht=.9, rnd=(1.0, 1.2)); transport((3416, 1068), (3500, 1126), 33.5, CM, tex='camoA', wy=4.1); transport((3408, 1235), (3482, 1310), 33.3, CM, 26.3, tex='camoA', boom=True); transport((3408, 1354), (3472, 1414), 32.9, '#dfe3e5', 23.3, wy=1.6, rnd=(1.5, 1.85))
    jet((3477, 921), (3497, 966), W_, 8.1, 14.4, 30, r=.5, twin=True, nose='#2a2d30'); jet((3388, 966), (3449, 1014), CM, 11.7, 19.2, 50, tex='camoA', r=.85, twin=True, nose='#1e2022'); jet((3463, 983), (3503, 1010), W_, 11.3, 11.6, 37, r=.68, nose=None, stripe='#e0b030'); jet((3397, 1161), (3424, 1206), '#e4e6e4', 9.0, 12.9, 52, r=.68, nose='#b8302a')
    light((3437, 1040), (3449, 1070), 11, '#e6e4da', 7.9, True, tip=None); light((3438, 1188), (3474, 1222), 19, '#5d6b52', 12.6, True, tip=None, r=.75, ht=.8); light((3407, 1440), (3436, 1463), 10.5, W_, 9); light((3446, 1440), (3472, 1464), 11, W_, 8.6); light((3303, 1568), (3329, 1580), 9.6, W_, 7.9); light((3390, 1629), (3390, 1596), 12, '#cfd4d5', 8.6, tip=None); light((3430, 1530), (3464, 1558), 11.6, '#eceae2', 10.4, tip='#a8502f')
    # 날개 밑 연료통·폭탄 받침
    for x, y_ in ((3462, 1510),): truck(x, y_, 60, '#2f3f6a', '#33477a')
def land_():
    for x, y_, d, k in ((3316, 1228, -90, dict(tex='camoT', c='#ffffff', gun=5)), (3316, 1318, -90, dict(gun=5.2, c='#5b6443')), (3318, 1407, -90, dict(gun=4.6, c='#4a6a5a')), (3292, 1183, -48, dict(tur=None, tex='camoT', c='#ffffff')), (3339, 1184, -130, dict(tur=None)), (3284, 1307, -90, dict(tur=None, L=6.8, c='#5f6348')), (3347, 1306, -90, dict(tur='box', c='#4f4a38', gun=3.2)), (3288, 1370, -75, dict(tex='camoT', c='#ffffff')), (3314, 1364, -90, dict(tur='box', gun=6, tex='camoT', c='#ffffff')), (3346, 1372, -105, dict(gun=4.4)), (3348, 1224, -90, dict(tur='box', L=5.2, W=2.6, gun=2.6)), (3282, 1394, -90, dict(tur=None, L=5, W=2.5)), (3350, 1400, -90, dict(tur='box', L=5.6, gun=3.4))): tank(x, y_, d, **k)
    for x, y_, d, k in ((3295, 1098, 185, dict(L=6)), (3293, 1120, 180, dict(L=8, r=.14)), (3296, 1137, 172, dict(L=5.5)), (3290, 1240, 60, {}), (3302, 1248, 80, {}), (3344, 1238, -110, dict(L=5.5)), (3331, 1256, -80, {}), (3288, 1216, 20, dict(L=3)), (3276, 1094, 90, dict(L=3))): gun(x, y_, d, **k)
    for y_ in (1099, 1119, 1139): truck(3340, y_, 182)
    f = PF(3294, 1241, 20); y = gy(f); [bar('paint', f(a, b, y), f(a, b, y + 2.9), .09, '#4a5238') for a in (-2.6, 2.6) for b in (-2.2, 2.2)]; [slab('v_pl', [f(-3, 0, y + 3.5), f(3, 0, y + 3.5), f(3, s * 2.7, y + 2.8), f(-3, s * 2.7, y + 2.8)], .05, '#4f6a5c') for s in (1, -1)]
    # 미사일·로켓
    missile(3314, 1040, -82, 12.2, .42, '#3f4a44', 0, h=1.6, tail=1.1, nose='#2a2d2c'); missile(3338, 1066, -62, 8.6, .3, '#5b634c', 12); missile(3341, 1033, 35, 5.2, .22, '#3c4040', 8); missile(3291, 1068, -62, 8, .28, '#e6e7e3', 28); missile(3331, 966, -30, 4.6, .24, '#4a545c', 40); missile(3331, 993, -40, 4.2, .2, '#3f474c', 30); missile(3275, 990, 40, 4.0, .18, '#555a58', 25); missile(3297, 998, 20, 4.4, .24, '#8a8378', 20); missile(3313, 1000, -70, 5.6, .5, '#eef0ee', 0, h=1.1, tail=.5); missile(3316, 1608, -88, 11.5, .36, '#5a6660', 4, h=1.3)
    for i in range(6): missile(3264 + i * 2.6, 1070, -90, 4.6, .15, '#4a5240', 35, launcher=None, h=.9, tail=.25)
    f = PF(3264, 1070, 0); y = gy(f); box3('paint', f, -1, 4.4, -1.4, 1.6, y, y + .8, '#4a5240', 'nsewt'); f = PF(3265, 1031, 0); y = gy(f); box3('v_pl', f, -1.6, 1.6, -1.6, 1.6, y, y + 2.6, L3('#eceae4'), 'nsewt'); box3('v_pl', f, -2.0, 2.0, -2.0, 2.0, y + 2.6, y + 2.75, L3('#f4f2ec'), 'nsewtb'); doors(Wall(*[(p[0], p[2]) for p in (f(-1.6, 1.6, 0), f(1.6, 1.6, 0))]), 1.6, y, .03, 2.2, 1)
    for u, v, d, L, b in ((107, -143, 20, 11, False), (113, -153, -20, 11, False), (137, -143, -30, 15, True), (144, -131, 60, 10, False)): x, y_ = UP(u, v); heli(x, y_, d, L, rq.choice(GN), b)
    heli(*UP(122, -143), -40, 11.5, '#5a6446')
    for x, y_ in ((3300, 960), (3310, 1078), (3275, 1160), (3302, 1215), (3302, 1305), (3302, 1395), (3386, 1000), (3386, 1040), (3386, 1110), (3388, 1190), (3388, 1260), (3390, 1370), (3394, 1452), (3436, 1470), (3330, 1480), (3298, 1560), (3372, 1640)): plate(x, y_, 90)
def exhibits(): air(); land_(); ship(); boat(84.2, -20, .2); boat(84.2, -9.5, .1, 6.6, '#5f6a4a')
PARTS = dict(exhibits=exhibits)

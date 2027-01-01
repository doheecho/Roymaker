# 상가 가게 앞모습. 로드뷰(2026년)에서 본 차례와 생김새대로 한 집씩 만든다 — build.py가 불러 쓴다
# 자리표: a = 바깥에서 보아 왼→오른(m), b = 바깥쪽(+)·안쪽(−)(m), y = 가게 바닥에서 높이(m)
import stex
class Shop:
    def __init__(s, p, r, y0, pg, off=0.): s.pg = pg; a, b = np.array(p, float), np.array(r, float); u = (b - a) / np.hypot(*(b - a)); a = a + nrm(u) * off * S; s.f = Fr(*a, -atan2(u[1], u[0])); s.W = dist(p, r) / S; s.y = y0
    def P(s, a, b, y): return s.f(a, b, s.y + y)
    def B(s, a0, a1, b0, b1, y0, y1, col=None, m='paint', faces='nsewt'): box3(m, s.f, a0, a1, b0, b1, s.y + y0, s.y + y1, col, faces)
    def Q(s, m, a0, a1, b, y0, y1, col=None, uv=None): quad(m, s.P(a0, b, y0), s.P(a1, b, y0), s.P(a1, b, y1), s.P(a0, b, y1), uv, col)
    def room(s, k, a0, a1, b, y0, y1, c=(0, 0, 1, 1)):      # 유리: 안이 들여다보이는 그림
        m, u0, v0, u1, v1 = stex.ROOMS[(s.pg, k)]; U = lambda t: u0 + (u1 - u0) * t; V_ = lambda t: v0 + (v1 - v0) * t; s.Q(m, a0, a1, b, y0, y1, None, ((U(c[0]), V_(c[3])), (U(c[2]), V_(c[3])), (U(c[2]), V_(c[1])), (U(c[0]), V_(c[1]))))
    def D(s, k, a0, a1, b, y0, y1=None):                 # 유리 글씨·포스터(고정)
        k = f'{s.pg}{k}' if f'{s.pg}{k}' in CELL else k; p, q = s.f(a0, b, 0), s.f(a1, b, 0); z = CELL[k]
        if y1 is None: y1 = y0 + (a1 - a0) * s.asp(k)
        _sign0(k, (p[0], p[2]), (q[0], q[2]), s.y + y0, s.y + y1, .0)
    def asp(s, k): D_ = stex.decos(btex.b)[s.pg - 1]; v = D_[k[1:] if k[0].isdigit() and k[1:] in D_ else k]; return v[1] / v[0]
    def S_(s, k, a0, a1, b, y0, h=None):                 # 바꿀 수 있는 간판(가운데 맞춤, 비율 유지)
        v = btex.b.SIGNS[k]; w = a1 - a0; h_ = w * v[1] / v[0]
        if h and h_ > h: h_ = h; w = h * v[0] / v[1]
        c = (a0 + a1) / 2; p, q = s.f(c - w / 2, b, 0), s.f(c + w / 2, b, 0); sign(k, (p[0], p[2]), (q[0], q[2]), s.y + y0, s.y + y0 + h_, .0); return h_
    def win(s, k, a0, a1, b, y0, y1, n=2, fr='#e9eae8', t=.05, top=None, c=(0, 0, 1, 1), sill=None, bot=0):      # 창틀 + 안 그림. top: 가로대 높이, bot: 아래 막음판 높이
        s.room(k, a0, a1, b, y0 + bot, y1, c); d = .07
        for i in range(n + 1): x = a0 + (a1 - a0) * i / n; x = min(max(x, a0 + t / 2), a1 - t / 2); s.B(x - t / 2, x + t / 2, b - .02, b + d, y0, y1, fr, faces='sew')
        for y in [y0, y1 - t] + ([top] if top else []): s.B(a0, a1, b - .02, b + d * .92, y, y + t, fr, faces='st' + ('b' if y > y0 else ''))
        if sill: s.B(a0 - .03, a1 + .03, b, b + .16, y0 - .08, y0, sill)
        if bot: s.Q('paint', a0, a1, b + .01, y0, y0 + bot, '#d9dcdb')
    def door(s, k, a0, a1, b, y1=2.1, fr='#e9eae8', n=1, c=(.3, .1, .7, 1), h='#c9cdcf', t=.07, film=None, side=1):      # 유리문
        for i in range(n):
            x0, x1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; s.room(k, x0, x1, b, .04, y1, c); [s.B(x, x + t, b - .02, b + .06, 0, y1, fr, faces='sew') for x in (x0, x1 - t)]; s.B(x0 + t, x1 - t, b - .02, b + .06, 0, .12, fr, faces='st'); s.B(x0 + t, x1 - t, b - .02, b + .06, y1 - t, y1, fr, faces='sb')
            if film: s.Q('paint', x0 + t, x1 - t, b + .01, .12, film[0], film[1])
            x = x1 - t - .05 if (side if n == 1 else (1 if i == 0 else -1)) > 0 else x0 + t + .05; s.B(x - .018, x + .018, b + .08, b + .115, .75, 1.45, h, faces='nsewtb')
    def ac(s, a, b=.28, y=0., w=.82, col='#e6e6e2', legs=1):      # 실외기
        if legs: [s.B(x - .06, x + .06, b - .14, b + .14, y, y + .12, '#d9d9d4') for x in (a + .14, a + w - .14)]; y += .12
        s.B(a, a + w, b - .16, b + .16, y, y + .58, col); [s.B(a + .03, a + w - .03, b + .16, b + .185, y + .05 + i * .075, y + .085 + i * .075, mul_(col, .74), faces='stb') for i in range(7)]
    def rack(s, a, b=.75, col='#ece7d6'):                 # 전단지 꽂이
        for x in (a, a + .42): bar('paint', s.P(x, b + .16, 0), s.P(x, b - .1, 1.16), .03, col); bar('paint', s.P(x, b - .34, 0), s.P(x, b - .1, 1.1), .025, col)
        for i in range(6): t = (i + 1) / 7; bar('paint', s.P(a, b + .16 - .26 * t, 1.16 * t), s.P(a + .42, b + .16 - .26 * t, 1.16 * t), .022, col)
        for y, k in ((.84, 'fly1'), (.5, 'fly2')):
            z = CELL['1' + k]; p = [s.P(a + .04, b + .16 - .26 * y / 1.16 + .02, y), s.P(a + .38, b + .16 - .26 * y / 1.16 + .02, y), s.P(a + .38, b + .16 - .26 * (y + .34) / 1.16 + .02, y + .34), s.P(a + .04, b + .16 - .26 * (y + .34) / 1.16 + .02, y + .34)]; quad(z[0], *p, ((z[1], z[4]), (z[3], z[4]), (z[3], z[2]), (z[1], z[2])))
    def pot(s, a, b, r=.17, h=.34, col='#3f6f78', H=.5, g='#4f7a38'):      # 화분
        x, _, z = s.P(a, b, 0); cyl('paint', x, z, s.y, s.y + h, r * .78, r, n=8, col=col); blob(x, s.y + h + H * .5, z, r * 1.5, H * .6, r * 1.5, g)
    def mat(s, a0, a1, b0, b1, col='#2f7d52', y=.0): s.B(a0, a1, b0, b1, y, y + .025, col)
    def stand(s, k, a, b=.7, w=.5, h=1.15, col='#1c1e20', legs=.15):      # 세움 간판
        s.B(a, a + w, b - .04, b + .02, legs, h, col); [s.B(x, x + .04, b - .2, b + .12, 0, legs, col) for x in (a + .02, a + w - .06)]; s.D(k, a + .02, a + w - .02, b + .03, legs + .02, h - .02)
    def lamp3(s, xs, y, b0=0., out=.42, col='#15171a'):      # 간판 위 갈고리 등
        for x in xs: bar('paint', s.P(x, b0, y), s.P(x, b0 + out, y + .16), .03, col); p = s.P(x, b0 + out, 0); cyl('paint', p[0], p[2], s.y + y + .02, s.y + y + .15, .09, .03, n=6, col=col); cyl('paint', p[0], p[2], s.y + y + .015, s.y + y + .022, .07, n=6, col='#ffe9b8')
    def post(s, a0, a1, b0, b1, y0, y1, m='stone1', col=None): s.B(a0, a1, b0, b1, y0, y1, col, m)
    def banner(s, k, a, b, w=.5, y=.12, h=None): h = h or w * s.asp(k); s.B(a, a + w, b - .03, b, y, y + h, '#e2e2de', faces='nsewt'); s.D(k, a + .01, a + w - .01, b + .012, y + .01, y + h - .01)
    def bench(s, a0, a1, b): s.B(a0, a1, b - .18, b + .18, .38, .44, None, 'wood'); [s.B(x, x + .05, b - .15, b + .15, 0, .38, '#2a2c2e') for x in (a0 + .08, a1 - .13)]
mul_ = lambda c, k: '#%02x%02x%02x' % tuple(max(0, min(255, int(int(c[i:i + 2], 16) * k))) for i in (1, 3, 5))
# ── 1차 상가 ──
MF = 4.15                                                # 1층 높이(간판 띠 위 끝)
def jamb(s, a0, a1, d=.85, h=2.6, m='stone1', col=None, fl='gran'):      # 안으로 들어간 가게 앞: 옆벽·천장·바닥
    s.Q(m, a0, a1, -d, 0, h, col); quad(m, s.P(a0, 0, 0), s.P(a0, -d, 0), s.P(a0, -d, h), s.P(a0, 0, h), None, col); quad(m, s.P(a1, -d, 0), s.P(a1, 0, 0), s.P(a1, 0, h), s.P(a1, -d, h), None, col); quad('paint', s.P(a0, -d, h), s.P(a1, -d, h), s.P(a1, 0, h), s.P(a0, 0, h), None, '#8f8d88'); quad(fl, s.P(a0, 0, .03), s.P(a1, 0, .03), s.P(a1, -d, .03), s.P(a0, -d, .03))
def sh_hansung(s):                                       # 흰 벽 + 노란 집 모양 틀
    W = s.W; Y_ = '#eab82c'; s.B(0, W, -.3, .04, 0, MF, '#f1f1ed', faces='sew'); s.B(0, W, .0, .05, MF - .03, MF + .03, '#d9d9d4')
    x0, x1, h = .2, W - .2, 3.25; c = W / 2; fr = lambda A_, B_: bar('paint', A_, B_, .2, Y_); [s.B(x - .1, x + .1, .0, .24, 0, h, Y_) for x in (x0, x1)]; t_ = .25; ap = MF - .08
    for q in ([(x0 - .1, h), (c, ap), (c, ap - t_), (x0 + .1, h - .07)], [(c, ap), (x1 + .1, h), (x1 - .1, h - .07), (c, ap - t_)]):
        a_, b_, c_, d_ = q; quad('paint', s.P(d_[0], .24, d_[1]), s.P(c_[0], .24, c_[1]), s.P(b_[0], .24, b_[1]), s.P(a_[0], .24, a_[1]), None, Y_); quad('paint', s.P(a_[0], .24, a_[1]), s.P(b_[0], .24, b_[1]), s.P(b_[0], .04, b_[1]), s.P(a_[0], .04, a_[1]), None, mul_(Y_, 1.05)); quad('paint', s.P(d_[0], .04, d_[1]), s.P(c_[0], .04, c_[1]), s.P(c_[0], .24, c_[1]), s.P(d_[0], .24, d_[1]), None, mul_(Y_, .8))
    s.S_('hs', x0 + .14, x1 - .14, .1, 2.11, 1.46); s.B(c - .62, c + .62, .0, .1, 0, 2.08, '#f6f6f3', faces='sewt'); s.door('rhs', c - .52, c + .52, .1, 1.98, '#fbfbf9', c=(.3, .1, .7, 1), h='#dfe2e3'); s.D('hs_d', c - .36, c + .36, .175, 1.02); s.D('hs_w', c - .42, c + .42, .175, .28); s.B(c - .7, c + .7, .05, .5, 0, .07, None, 'gran')
def sh_daewoo(s):                                        # 크림 벽 + 남색 아치
    W = s.W; N_ = '#1d3e49'; d = .9; oh = 2.5; r = W / 2 - .12; c = W / 2; e = (MF - .2 - oh) / r; n = 18; T_ = [pi * i / n for i in range(n + 1)]; A_ = [(c - r * cos(t), oh + r * e * sin(t)) for t in T_]
    jamb(s, .32, W - .32, d, oh, 'stone1')
    for i in range(n):                                   # 아치 바깥 크림 벽, 아치 안 남색, 두께
        (a0, h0), (a1, h1_) = A_[i], A_[i + 1]; s.Q('paint', a0, a1, .04, 0, 0, None) if 0 else quad('paint', s.P(a0, .04, h0), s.P(a1, .04, h1_), s.P(a1, .04, MF), s.P(a0, .04, MF), None, '#ece8dc'); quad('paint', s.P(a0, .16, oh), s.P(a1, .16, oh), s.P(a1, .16, h1_), s.P(a0, .16, h0), None, N_); quad('paint', s.P(a0, .04, h0), s.P(a0, .22, h0), s.P(a1, .22, h1_), s.P(a1, .04, h1_), None, mul_(N_, 1.25)); k = .9; I0, I1 = [(c + (x - c) * k, oh + (y - oh) * k) for x, y in ((a0, h0), (a1, h1_))]; quad('paint', s.P(I0[0], .22, I0[1]), s.P(I1[0], .22, I1[1]), s.P(a1, .22, h1_), s.P(a0, .22, h0), None, mul_(N_, 1.12))
    [s.B(a, b, -.05, .04, 0, MF, '#ece8dc', faces='sew') for a, b in ((0, .12), (W - .12, W))]; [s.B(a, a + .2, -.1, .22, 0, oh, N_) for a in (.12, W - .32)]; s.B(.12, W - .12, -.1, .16, oh - .02, oh + .01, N_, faces='sb')
    s.S_('dw', .5, W - .5, .19, oh + .12, 1.0); b = -d + .04; m = W - 1.28; s.win('rdw', .36, m, b, .05, oh - .02, 1, '#eef0ee', .06, 2.02, (0, 0, .75, 1)); s.Q('paint', .42, m - .05, b + .015, .1, 1.05, '#b7cbc8'); s.door('rdw', m, W - .36, b, 2.04, '#eef0ee', film=(1.0, '#b7cbc8')); s.room('rdw', m, W - .36, b, 2.06, oh, (.5, 0, 1, .3)); s.D('dw_g', .5, m - .12, b + .09, 1.2, 1.86); s.D('dw_d', m + .13, W - .5, b + .09, 1.18, 1.62)
    s.ac(.42, -.32); s.pot(1.5, -.2, .15, .3, '#3f6f78', .55); s.pot(1.82, -.1, .16, .32, '#3f6f78', .5, '#5f8a3c'); s.rack(2.1, .3)
def sh_geo(s):                                           # 크림색 틀 + 주황 지붕
    W = s.W; C_ = '#efe0b4'; d = .9; oh = 2.62; jamb(s, .28, W - .28, d, oh, 'paint', '#dccfa8'); s.B(0, W, -.1, .1, oh, MF - .04, C_, faces='sewtb'); s.B(.06, W - .06, .1, .16, MF - .2, MF - .1, mul_(C_, 1.05), faces='sewtb'); s.B(.06, W - .06, .1, .16, oh + .02, oh + .08, mul_(C_, 1.05), faces='sewtb'); [s.B(a, a + .28, -.1, .1, 0, oh, C_) for a in (0, W - .28)]; [s.B(a, a + .07, .1, .16, .0, MF - .1, mul_(C_, 1.05)) for a in (.06, W - .13)]
    s.S_('geo', .2, W - .2, .17, oh + .18, 1.18); b = -d + .04; m = W - 1.14; s.B(.32, .74, -.5, -.44, .55, 2.45, '#b9262b'); s.D('gs_v', .34, .72, -.425, .58, 2.42); s.win('rgs', .8, m, b, .05, oh - .02, 1, '#f0e2b2', .07, 2.1, (0, 0, .7, 1)); s.Q('paint', .87, m - .06, b + .015, .1, .8, '#c6d6d0'); s.D('city', .95, m - .1, b + .07, .12, .74); s.door('rgs', m, W - .32, b, 2.1, '#f0e2b2', film=(.95, '#c6d6d0'), h='#a8432f'); s.room('rgs', m, W - .32, b, 2.12, oh, (.5, 0, 1, .3)); s.D('gs_g', .96, m - .1, b + .09, 1.0, 1.56); s.D('gs_d', m + .1, W - .42, b + .09, 1.36)
    s.ac(.34, -.24, w=.86); s.pot(1.42, -.35, .17, .3, '#efefec', .35); s.rack(1.0, .34); s.mat(m - .3, W - .3, -.75, -.1)
def sh_jung(s):                                          # 검은 문틀 + 금색 글자, 짙은 유리
    W = s.W; K_ = '#1c1f23'; d = 1.0; oh = 2.68; jamb(s, .26, W - .26, d, oh, 'paint', '#23262a', 'gran'); s.B(0, W, -.1, .12, oh, MF - .04, K_, faces='sewtb'); [s.B(a, a + .26, -.1, .12, 0, oh, K_) for a in (0, W - .26)]; [s.B(a, a + .02, .12, .135, oh + .05, MF - .1, '#2a2e33', faces='sew') for a in (.1, W - .12)]
    s.S_('jung', .32, W - .32, .135, oh + .42, .8); s.D('jh_s', W - .98, W - .4, .13, oh + .1); s.lamp3((W * .3, W * .5, W * .7), MF - .02, .05); b = -d + .05; m = W * .52
    s.win('rjh', .3, W - .3, b, .1, oh - .06, 1, '#2a2522', .06, 2.14, (0, 0, 1, 1)); s.door('rjh', m + .06, W - .46, b + .03, 2.14, '#2a2522', c=(.45, .1, .85, 1), h='#8a6a3a'); [s.B(x, x + .05, b, b + .09, .1, 2.16, '#2a2522', faces='sew') for x in (m, .3)]
    s.D('jh_box', m + .2, W - .44, b + .2, 2.2); s.B(m + .18, W - .42, b + .02, b + .195, 2.18, 2.54, '#c9ced0'); s.D('jh_n', m + .3, m + .56, b + .13, 1.2); s.D('jh_n', m + .72, m + .94, b + .13, 1.3)
    s.B(.34, 1.3, b + .1, b + .56, .0, .58, '#17191b'); [s.B(.36, 1.28, b + .56, b + .585, .06 + i * .08, .1 + i * .08, '#34383c', faces='stb') for i in range(6)]; s.stand('jh_m', m - .16, -.18, .44, 1.12); s.mat(m + .1, W - .3, -.7, -.15, '#2a2c2e'); s.B(.0, W, .0, .42, 0, .06, None, 'gran')
def sh_happy(s):                                         # 흰 간판 + 파란 안내판 유리
    W = s.W; oh = 2.62; d = .9; jamb(s, .14, W - .14, d, oh, 'stone1'); s.B(0, W, -.1, .06, oh - .02, MF - .1, '#d9dad8', faces='sewtb'); s.B(.05, W - .05, .06, .2, oh + .02, MF - .14, '#f2f2ef', faces='sewtb'); s.S_('hp', .07, W - .07, .215, oh + .06, 1.3); [s.B(a, a + .14, -.1, .06, 0, oh, None, 'stone1') for a in (0, W - .14)]
    b = -d + .04; m = W - 1.2; s.win('rhp', .3, m, b, .05, oh - .02, 1, '#9fa5a8', .06, 2.08, (0, 0, .7, 1)); s.D('hp_b', .36, m - .05, b + .05, .1, 1.24); s.D('hp_s', .42, 1.0, b + .09, 1.32); s.door('rhp', m, W - .3, b, 2.08, '#9fa5a8', h='#8a3a2a'); s.room('rhp', m, W - .3, b, 2.1, oh, (.5, 0, 1, .3)); s.D('hp_v', m + .28, m + .56, b + .09, .32, 1.94); s.D('hp_t', m + .1, W - .4, b + .1, 1.06)
    s.ac(.3, -.3, w=.8); s.pot(.42, -.72, .14, .3, '#7a7f83', .4); s.rack(1.3, .25, '#e6d9a8'); s.mat(m, W - .25, -.72, -.1); s.B(m - .1, W - .05, .02, .62, 0, .05, '#cfd3d6'); s.B(m - .1, W - .05, .62, .72, 0, .035, '#f0c52a')
def sh_cu(s):                                            # CU: 보라 간판, 넓은 유리, 자동문, 바깥 의자
    W = s.W; oh = 2.75; d = .55; jamb(s, .2, W - .2, d, oh, 'stone1'); s.B(0, W, -.1, .1, oh, MF - .04, '#d6d2ca', faces='sewtb'); [s.B(a, a + .2, -.1, .1, 0, oh, None, 'stone1') for a in (0, W - .2)]; h = (W - .3) * 131 / 1000; s.B(.12, W - .12, .1, .28, oh + .14, oh + .2 + h, '#5b2a84', faces='sewtb'); s.S_('cu', .15, W - .15, .295, oh + .17)
    b = -d + .04; m = W * .42; s.win('cush', .22, m, b, .05, oh - .02, 3, '#d9dcdd', .06, 2.2); s.door('cuct', m, m + 1.9, b + .02, 2.2, '#8f979b', 2, (.25, .1, .75, 1)); s.room('cuct', m, m + 1.9, b, 2.2, oh, (.2, 0, .8, .25)); s.win('cuco', m + 1.9, W - .22, b, .05, oh - .02, 3, '#d9dcdd', .06, 2.2); [s.D('cu_st', a0, a1, b + .085, 1.0) for a0, a1 in ((.26, m - .03), (m + 1.93, W - .26))]; s.D('auto', m + .75, m + 1.15, b + .1, 1.5)
    [s.D(k, a, a + .5, b + .09, .18) for k, a in (('cu_p1', .5), ('cu_p2', 1.3), ('cu_p3', m + 2.15), ('cu_p1', m + 2.95))]; s.B(m - .6, m - .05, .05, .55, 0, 1.0, '#5b2a84'); s.D('cu_p2', m - .5, m - .12, .565, .2, .9); s.mat(m + .1, m + 1.8, -.4, .3, '#3a3d40')
    for a in (W - 1.9, 1.3): tbl(s, a, .95)
def tbl(s, a, b, col='#e9e9e6', c2='#5b2a84'):            # 바깥 탁자·의자·파라솔
    x, _, z = s.P(a, b, 0); cyl('paint', x, z, s.y + .68, s.y + .72, .42, n=10, col=col); cyl('paint', x, z, s.y, s.y + .68, .04, n=6, col='#8f979b')
    for da in (-.68, .68): s.B(a + da - .2, a + da + .2, b - .2, b + .2, .4, .44, c2); s.B(a + da + (.17 if da > 0 else -.2), a + da + (.2 if da > 0 else -.17), b - .2, b + .2, .44, .85, c2); [s.B(a + da + i - .015, a + da + i + .015, b + j - .015, b + j + .015, 0, .4, '#9aa0a3', faces='nsew') for i in (-.17, .17) for j in (-.17, .17)]
def sh_mlobby(s):                                        # 건물 현관
    W = s.W; oh = 2.75; jamb(s, .3, W - .3, .9, oh, 'stone1'); s.B(0, W, -.1, .12, oh, MF - .04, None, 'gdark', 'sewtb'); [s.B(a, a + .3, -.1, .12, 0, oh, None, 'gdark') for a in (0, W - .3)]; s.door('rlob', W / 2 - .95, W / 2 + .95, -.84, 2.2, '#5d6468', 2); s.win('rlob', .32, W - .32, -.86, 2.2, oh, 3, '#5d6468', .05, None, (0, 0, 1, .3)); [s.room('rlob', a0, a1, -.86, .05, 2.2, (.0, 0, .3, 1)) for a0, a1 in ((.32, W / 2 - .95), (W / 2 + .95, W - .32)) if a1 - a0 > .05]; s.D('dir1', .02 + .28 * 0, .3, .135, 1.1, 1.52); s.B(.0, W, .0, .5, 0, .08, None, 'gran')
def sh_service(s):                                       # 뒤쪽: 셔터·환기창·문
    W = s.W; s.B(0, W, -.1, .0, 0, MF, None, 'stone1', 's'); n = 16; x1 = W * .62; [s.B(.3, x1, .0, .03, .05 + i * .16, .05 + i * .16 + .13, '#8f9698', faces='stb') for i in range(n)]; s.B(.22, x1 + .08, .0, .12, 2.62, 2.9, '#5d6468', faces='sewtb'); [s.B(a, a + .08, 0, .06, 0, 2.62, '#5d6468') for a in (.22, x1)]; s.D('park1', .8, x1 - .5, .075, 3.05); s.B(x1 + .5, x1 + 1.4, .0, .05, 0, 2.1, '#6a7074'); s.B(x1 + 1.24, x1 + 1.3, .05, .1, .95, 1.1, '#c9cdcf'); [s.B(x1 + .5, x1 + 1.4, .0, .05, 2.5 + i * .11, 2.56 + i * .11, '#777d80', faces='stb') for i in range(6)]
def sh_corner(p, r, i, y0):                              # 둥근 모서리 1층: 노란 띠 아래 안으로 들어간 유리
    O_ = np.array(LY.M1O); e = lambda q, d: O_ + (q - O_) * (1 + d * S / LY.M1R); R = lambda m, d0, h0, d1, h1_, col=None: quad(m, V3(e(p, d0), y0 + h0), V3(e(r, d0), y0 + h0), V3(e(r, d1), y0 + h1_), V3(e(p, d1), y0 + h1_), None, col)
    R('paint', .1, 2.84, .1, MF + .02, '#f0bd2a'); R('paint', .1, 2.78, .1, 2.84, '#c9982a'); R('paint', .1, MF + .02, -.1, MF + .03, '#d9a826'); R('paint', -.6, 2.78, .1, 2.78, '#8f8d88'); R('gran', -.46, 0, -.46, .32); R('gran', -.46, .32, -.64, .32); R('gran', .55, .07, -.5, .07); R('gran', .55, -.2, .55, .07)
    s = Shop(e(p, -.58), e(r, -.58), y0, 1); W = s.W; k = i % 3; s.win('rhs' if k else 'rdw', 0, W, 0, .32, 2.78, 1, '#8f979b', .05, 2.2, (.1 + .28 * k, 0, .38 + .28 * k, 1))
    if i % 2 == 0: s.D('yad', .1, W - .1, .1, 1.0, 1.0 + (W - .2) * .72)
    else: s.D('rad', .1, W - .1, .1, .5, .5 + (W - .2) * .48)
M1A, M1B, M1C, M1D = LY.M1P; M1O, M1R = LY.M1O, LY.M1R
def mall1():
    y0 = Y(GR.MY) + .02; FF = 3.3; ht = MF + .05 + 5 * FF; Hm = y0 + ht; A_, B_, C_, D_ = [np.array(p) for p in (M1A, M1B, M1C, M1D)]; O_ = np.array(M1O); arc = [np.array(p) for p in LY.M1ARC]      # arc: C → B (바깥에서 왼→오른)
    # 1층: 북쪽 다섯 집
    L = dist(B_, A_) / S; u = unit(B_, A_); ws = [2.42, 3.5, 3.6, 3.5, 3.45]; k = (L - .55) / sum(ws); v = 0.
    for w, fn in zip(ws, (sh_hansung, sh_daewoo, sh_geo, sh_jung, sh_happy)): p, r = B_ + u * v * S, B_ + u * (v + w * k) * S; fn(Shop(p, r, y0, 1)); v += w * k
    bx('stone1', B_ + u * v * S + nrm(u) * .15, A_ + nrm(u) * .15, .5, y0 - .8, y0 + MF + .05)
    for i in range(len(arc) - 1): sh_corner(arc[i], arc[i + 1], i, y0)
    L2 = dist(D_, C_) / S; u2 = unit(D_, C_); v = 0.; ws = [5.0, 3.0, 8.0]; k = L2 / sum(ws)
    for w, fn in zip(ws, (sh_service, sh_mlobby, sh_cu)): fn(Shop(D_ + u2 * v * S, D_ + u2 * (v + w * k) * S, y0, 1)); v += w * k
    # 서쪽(정문 쪽) 벽: 회색 돌판 + 세로 주름 + 흰 판넬, 둥근 창, 큰 네모 구멍
    W_ = Shop(A_, D_, y0, 1); w = W_.W; W_.Q('stone1', 0, w * .46, 0, -.9, ht); W_.B(w * .46, w * .54, -.1, .14, -.9, ht, None, 'beig', 'sew'); [W_.B(w * .46 + .03 + i * .2, w * .46 + .12 + i * .2, .14, .26, -.9, ht, '#5d5f63', faces='sew') for i in range(5)]
    a0, a1, hy = w * .6, w * .86, ht - 3.9; PW = '#e9e7e1'
    for p, q, yy0, yy1 in ((w * .54, a0, 3.6, ht), (a1, w, 3.6, ht), (a0, a1, 3.6, hy), (a0, a1, hy + 2.9, ht)): W_.Q('paint', p, q, 0, yy0, yy1, PW)
    W_.Q('stone1', w * .54, w, 0, -.9, 3.6); W_.Q('paint', a0, a1, -1.6, hy, hy + 2.9, '#a8715a'); quad('paint', W_.P(a0, 0, hy), W_.P(a0, -1.6, hy), W_.P(a0, -1.6, hy + 2.9), W_.P(a0, 0, hy + 2.9), None, '#c98a6a'); quad('paint', W_.P(a1, -1.6, hy), W_.P(a1, 0, hy), W_.P(a1, 0, hy + 2.9), W_.P(a1, -1.6, hy + 2.9), None, '#8f5f4c'); quad('paint', W_.P(a0, 0, hy), W_.P(a1, 0, hy), W_.P(a1, -1.6, hy), W_.P(a0, -1.6, hy), None, '#c9c4ba'); quad('paint', W_.P(a0, -1.6, hy + 2.9), W_.P(a1, -1.6, hy + 2.9), W_.P(a1, 0, hy + 2.9), W_.P(a0, 0, hy + 2.9), None, '#8f8a82'); W_.B(a0, a1, -.06, -.02, hy, hy + 1.05, '#4a4e52')
    [W_.B(w * .54, w, .0, .015, 4.2 + j * FF - .03, 4.2 + j * FF, '#b9b6ae', faces='stb') for j in range(5)]
    for j in range(4):
        y = 5.0 + j * FF; [(W_.B(a - .05, a + .6, .0, .05, y - .05, y + 1.05, '#f4f4f1'), W_.Q('bcurt', a, a + .55, .055, y, y + 1., None, ((.01, .15), (.11, .15), (.11, .01), (.01, .01)))) for a in (w * .6, w * .6 + .75)]; W_.Q('bcurt', w * .88, w * .97, .02, y - .7, y + 2.3, None, ((0, .45), (.125, .45), (.125, 0), (0, 0)))
        [W_.Q('bcurt', w * (.06 + .13 * i), w * (.06 + .13 * i) + 1.2, .02, y, y + 1.6, None, ((0, .25), (.16, .25), (.16, 0), (0, 0))) for i in range(3)]
    c = W_.P(w * .24, .03, ht - 1.6); R_ = .95; f = W_.f
    for r_, col, o in ((R_ + .14, '#d9d6ce', .02), (R_, '#33566f', .04)):
        P_ = [W_.P(w * .24 + r_ * cos(t), o, ht - 1.6 + r_ * sin(t)) for t in np.linspace(0, 2 * pi, 19)]; M_0 = W_.P(w * .24, o, ht - 1.6); [tri('paint', P_[i], P_[i + 1], M_0, ((0, 0),) * 3, col) for i in range(18)]
    W_.B(w * .24 - .04, w * .24 + .04, .04, .07, ht - 1.6 - R_, ht - 1.6 + R_, '#d9d6ce'); W_.B(w * .24 - R_, w * .24 + R_, .04, .07, ht - 1.64, ht - 1.56, '#d9d6ce')
    W_.B(w * .2, w * .2 + 1.0, .0, .06, 0, 2.1, '#6a7074'); [W_.B(w * .62 + i * 1.5, w * .62 + i * 1.5 + 1.1, .0, .06, 2.1, 2.8, '#777d80') for i in range(2)]; [W_.ac(w * .62 + i * 1.1, .3) for i in range(3)]; x, _, z = W_.P(w * .575, .12, 0); cyl('paint', x, z, y0 - .5, Hm, .07, n=6, col='#c9b04a')
    # 위층: 북쪽·모서리 파란 유리, 남쪽은 반은 유리 반은 판넬
    def cw(p, r, a0=0., tex='bcurt', y_=MF + .05, sz=(7.2, 6.6)): w_ = dist(p, r) / S; quad(tex, V3(p, y0 + y_), V3(r, y0 + y_), V3(r, Hm), V3(p, Hm), ((a0 / sz[0], 0), ((a0 + w_) / sz[0], 0), ((a0 + w_) / sz[0], -(ht - y_) / sz[1]), (a0 / sz[0], -(ht - y_) / sz[1]))); return a0 + w_
    cw(B_, A_); a0 = 0.
    for i in range(len(arc) - 1): a0 = cw(arc[i], arc[i + 1], a0)
    m_ = D_ + (C_ - D_) * .48; cw(m_, C_); cw(D_, m_, 0, 'bewin', MF + .05, (7.2, 3.3)); bx('beig', m_ - u2 * .5 + nrm(u2) * .3, m_ + u2 * .5 + nrm(u2) * .3, .5, y0 + MF, Hm)
    for p, r, t0, t1 in ((B_, A_, 0, 1), (m_, C_, 0, 1)):      # 유리 벽 가로·세로 띠(입체)
        q = Shop(p, r, y0, 1); [q.B(0, q.W, 0, .07, y, y + .07, '#2c3b45', faces='stb') for y in np.arange(MF + .05, ht, FF)]; [q.B(x - .03, x + .03, 0, .07, MF + .05, ht, '#2c3b45', faces='sew') for x in np.arange(0, q.W + .1, 1.8)]
    q = Shop(B_, A_, y0, 1); q.S_('m1c', .6, q.W * .97, .09, MF + .95, 1.0); q.D('tel', q.W * .2, q.W * .2 + 5.6, .1, MF + .22, MF + .72); q.S_('m1d', .6, q.W * .5, .09, MF + 4.2, .95)
    cc = len(arc) // 2; q = Shop(arc[cc - 2], arc[cc + 2], y0, 1, .75); q.S_('eden', .1, q.W - .1, .0, MF + 1.1, .6); q.B(.1, q.W - .1, -.08, -.03, MF + .98, MF + 1.04, '#3a3f44'); q = Shop(arc[cc - 3], arc[cc + 1], y0, 1, 1.9); q.S_('mall1', .0, q.W, .1, ht + .45, .75)
    _r = [A_, D_, *arc]; [(lambda q: q.B(-.05, q.W + .05, -1.3, .03, MF - .06, MF + .07, '#4a565e', faces='stb'))(Shop(_r[i], _r[(i + 1) % len(_r)], y0, 1)) for i in range(1, len(_r))]
    # 꼭대기 처마
    V_ = [A_, D_, *arc, ]; E_ = [.25, .25] + [1.9] * len(arc); n = len(V_); cen = sum(V_) / n; o = []; i_ = []
    for i in range(n):
        a, b_, c_ = V_[i - 1], V_[i], V_[(i + 1) % n]; n1, n2 = nrm(unit(a, b_)), nrm(unit(b_, c_)); m = n1 + n2; m = m / np.hypot(*m); m = m / max(.55, m @ n1); o.append(b_ + m * E_[i]); i_.append(b_ - m * 1.6)
    for i in range(n):
        j = (i + 1) % n; q = (V_[i], V_[j], o[i], o[j], i_[i], i_[j]); quad('paint', V3(q[0], Hm), V3(q[1], Hm), V3(q[3], Hm + .05), V3(q[2], Hm + .05), None, '#a79d8f'); quad('beig', V3(q[2], Hm + .05), V3(q[3], Hm + .05), V3(q[3], Hm + 1.5), V3(q[2], Hm + 1.5)); quad('beig', V3(q[2], Hm + 1.5), V3(q[3], Hm + 1.5), V3(q[5], Hm + 1.9), V3(q[4], Hm + 1.9)); quad('paint', V3(q[5], Hm + .6), V3(q[4], Hm + .6), V3(q[4], Hm + 1.9), V3(q[5], Hm + 1.9), None, '#c9c1b4'); tri('paint', V3(q[4], Hm + .6), V3(q[5], Hm + .6), V3(cen, Hm + .6), ((0, 0),) * 3, '#5f7a58')      # 옥상은 위성사진처럼 초록
    t = Shop(A_, D_, Hm + .6, 1); t.B(1.5, t.W - 1.5, -4.2, -.8, 0, 2.6, None, 'beig'); [t.ac(3 + i * 1.3, -5.5, w=1.0) for i in range(4)]
# ── 2차 상가 (금호로) ──
def sh2(s, H, fn, lob=0):                                 # 한 집: 바닥 화강석, 뒤 벽. H = 위 띠 아래 높이
    s.H = H; s.B(0, s.W, -.1, 1.0 if not lob else .1, -.6, .0, None, 'gran', 'st'); fn(s)
def s_gs(s):
    W, H = s.W, s.H; s.B(.15, W - .15, .55, .8, H - .62, H - .02, '#eef1f2', faces='sewtb'); s.S_('gs', .17, W - .17, .815, H - .6, .58); h = H - .66; m = W * .44; s.win('gssh', .15, m, .1, .05, h, 3, '#d9dcdd', .06, 2.05); s.door('gssh', m, m + 1.5, .12, 2.05, '#8f979b', 2, (.3, .1, .7, 1)); s.room('gssh', m, m + 1.5, .1, 2.05, h, (.3, 0, .7, .2)); s.win('gsco', m + 1.5, W - .15, .1, .05, h, 3, '#d9dcdd', .06, 2.05); [s.D('gs_st', a, b, .185, .95) for a, b in ((.2, m - .03), (m + 1.53, W - .2))]; [s.D(k, a, a + .46, .19, .16) for k, a in (('gs_p1', .4), ('gs_p2', 1.2), ('gs_p1', m + 1.8), ('gs_p2', m + 2.5))]; s.D('atm', m + 1.62, m + 2.1, .19, 1.55); s.mat(m + .05, m + 1.45, .25, .85, '#3a3d40'); tbl(s, 1.3, 1.25, c2='#2f8fc8')
def s_salon(s):
    W, H = s.W, s.H; s.B(.12, W - .12, .3, .5, H - .62, H - .06, '#26272a', faces='sewtb'); s.S_('salon', .3, W - .3, .515, H - .6, .52); h = H - .64; m = W - 1.2; s.B(.1, W - .1, .0, .1, 0, h, '#2c2d30', faces='s'); s.win('rsal', .2, m, .12, .45, h, 2, '#2c2d30', .06, None, bot=0); s.B(.15, m, .1, .2, 0, .45, '#3a3634'); s.door('rsal', m + .05, W - .18, .12, 2.05, '#2c2d30', h='#c9a24a'); s.room('rsal', m + .05, W - .18, .11, 2.05, h, (.6, 0, 1, .2)); s.D('sl_w', .5, m - .4, .2, .95); s.pot(.3, .6, .16, .32, '#e9e6df', .6); s.pot(W - .25, .6, .14, .3, '#e9e6df', .5); s.stand('po_b', m - .55, .75, .46, .95, '#e9e6df')
def s_sea(s):
    W, H = s.W, s.H; s.B(.08, W - .08, .3, .48, H - .64, H - .06, '#1b1d20', faces='sewtb'); s.S_('sea', .25, W - .25, .495, H - .62, .54); h = H - .66; s.B(.1, W - .1, .0, .12, 0, h, None, 'wood', 's'); m = W - 1.35; s.win('rjp', .3, m, .13, .8, h - .08, 3, '#4a3020', .07); s.B(.2, m + .05, .12, .22, 0, .78, None, 'wood'); s.door('rjp', m + .15, W - .25, .13, 2.05, '#4a3020', c=(.1, .1, .5, 1), h='#c9a24a', t=.13); s.D('se_w', .5, m - .4, .22, 1.05); [lantern(s, a, .62, H - .95) for a in (.5, 1.1, W - .35)]; s.B(.3, 1.1, .4, .75, 0, .5, None, 'wood'); s.stand('ha_b', .25, 1.15, .9, .6, '#e9e2d8')
def lantern(s, a, b, y): x, _, z = s.P(a, b, 0); cyl('paint', x, z, s.y + y - .16, s.y + y, .09, .14, n=8, col='#e9dcc0', cap=False); cyl('paint', x, z, s.y + y, s.y + y + .16, .14, .09, n=8, col='#e9dcc0'); cyl('paint', x, z, s.y + y + .16, s.y + y + .2, .05, n=6, col='#1c1a18')
def s_haru(s):
    W, H = s.W, s.H; s.B(.0, W, .25, .42, H - .72, H - .04, '#2a2422', faces='sewtb'); s.S_('haru', .15, W - .15, .435, H - .68, .6); h = H - .72; s.B(.0, W, .0, .1, 0, h, '#2b2523', faces='s'); m = W - 1.3; [s.B(a, a + .16, .1, .36, 0, h, None, 'wood') for a in (.02, m - .1, W - .18)]; s.win('rjp', .22, m - .12, .12, .6, h, 2, '#1d1a19', .05); s.B(.2, m - .1, .1, .2, 0, .58, '#4a3424'); s.door('rjp', m + .1, W - .2, .12, 2.05, '#5d3f29', c=(.5, .1, .9, 1), h='#c9a24a', t=.1); s.room('rjp', m + .1, W - .2, .11, 2.05, h, (.5, 0, .9, .15)); s.D('ha_w', .45, m - .4, .2, 1.2); s.banner('ha_b', .25, .9, 1.7, .25); s.pot(W - .2, .7, .16, .34, '#3a3734', .6)
def s_lobA(s):                                           # 현관 계단(단지로 올라간다): 기둥 등간판, 고동색 안내판, 양옆 유리문
    W, H = s.W, s.H; sw = LY.SHW / S / 2 + .12; c = W / 2; s.post(.0, .62, .0, 1.06, -.6, H, 'gdark'); s.B(.06, .56, 1.06, 1.2, H - .58, H - .08, '#dfe6ec'); s.D('disc1', .07, .55, 1.215, H - .57, H - .09); x = s.P(.31, 1.14, 0); s.D('disc2', .07, .55, 1.1, H - 1.14, H - .66); s.banner('foods', .1, 1.1, .42, .3)
    for a0, a1, ca in ((.66, c - sw, (.0, 0, .45, 1)), (c + sw, W - .3, (.5, 0, 1, 1))): s.win('rlob', a0, a1, .1, .05, H, max(1, round((a1 - a0) / .75)), '#7f868a', .06, 2.15, ca); s.B(a0 + .5, a0 + .55, .2, .24, .8, 1.5, '#c9cdcf')
    s.B(c - sw - .05, c + sw + .05, .05, .22, H - .62, H - .25, '#8a3a24', faces='sewtb'); s.D('lob_r', c - sw + .05, c + sw - .05, .235, H - .6, H - .28); s.B(c - sw - .05, c + sw + .05, .05, .16, H - .06, H, '#4a4f53', faces='sb'); [s.B(x - .05, x + .05, .0, .2, 0, H, '#7f868a') for x in (c - sw - .02, c + sw + .02)]; s.banner('yban', .72, .5, .44, .5); s.D('dir2', c + sw + .12, c + sw + .9, .2, .95); s.stand('po_a', W - .62, .95, .5, 1.1, '#e9e9e6'); s.post(W - .3, W, .0, .9, -.6, H)
def s_pru(s):                                            # 겨자색 푸르지오부동산
    W, H = s.W, s.H; M_ = '#dca535'; s.B(0, W, .0, .12, 0, H, M_, faces='s'); s.B(.0, W, .12, .7, H - .98, H, M_, faces='sewtb'); [s.B(a, a + .22, .12, .7, 0, H - .96, M_) for a in (0, W - .22)]; s.S_('pru', .12, W - .12, .715, H - .78, .76); s.D('pr_h', W * .3, W * .78, .716, H - .96, H - .78); h = H - 1.0; m = W - 1.14; s.win('rsf', .26, m, .14, .06, h, 1, '#e6c878', .06, None, (0, .05, .7, .95)); s.Q('paint', .32, m - .05, .155, .12, .95, '#b9dccb'); s.door('rsf', m, W - .24, .14, min(2.08, h), '#e6c878', film=(.95, '#b9dccb')); s.D('pr_g', .4, m - .25, .22, .98); s.D('pr_v', m + .32, m + .62, .23, .3, 1.84); s.ac(.3, .5, w=.72); s.rack(1.15, 1.1)
def s_sfr(s):                                            # 하늘색 서울숲부동산
    W, H = s.W, s.H; s.B(0, W, .0, .1, 0, H, None, 'stone1', 's'); s.B(.08, W - .08, .1, .42, H - .78, H - .2, '#2f86c0', faces='sewtb'); s.S_('sfr', .1, W - .1, .435, H - .76, .55); h = H - .8; m = W - 1.16; s.win('rsf', .14, m, .12, .05, h, 2, '#eef1f2', .06, None, (0, 0, .75, 1)); s.Q('paint', .2, m - .05, .135, .1, .8, '#2358b4'); s.D('sf_b', .24, m - .08, .2, .4, .76); s.D('sf_g', .3, m - .2, .2, .9); s.door('rsf', m, W - .14, .12, min(2.08, h), '#eef1f2', film=(.8, '#2358b4')); s.Q('fly' if 0 else 'paint', .2, .2, .2, 0, 0, None) if 0 else None; s.pot(.3, .6, .16, .34, '#e9e9e6', .6); s.ac(m - 1.0, .5, w=.72)
def s_from(s):                                           # 프롬하츠커피: 검은 두 칸
    W, H = s.W, s.H; s.B(0, W, .0, .08, 0, H, None, 'stone1', 's'); K_ = '#24272c'; z = [(.55, W * .47), (W * .53, W - .75)]
    for j, (a0, a1) in enumerate(z):
        s.B(a0, a1, .08, .3, H - .62, H - .08, K_, faces='sewtb'); [s.B(a, a + .1, .08, .28, 0, H - .6, K_) for a in (a0, a1 - .1)]; c = (a0 + a1) / 2; s.D('fr_s', c - .85, c + .85, .315, H - .58, H - .14); s.lamp3((c,), H - .06, .3, .34); h = H - .64; w = a1 - a0
        if j == 0: s.win('rcfa', a0 + .1, a1 - .1, .1, .42, h, 3, K_, .07, 2.05); s.B(a0 + .1, a1 - .1, .1, .2, 0, .4, K_); s.Q('paint', a0 + .18, a0 + .1 + (w - .2) / 3 - .06, .135, 1.0, 2.0, '#d9dcd8'); s.D('fr_w', a0 + .1 + (w - .2) / 3 + .2, a1 - .5, .18, .62)
        else: q = (w - .2) / 4; s.win('rcfb', a0 + .1, a0 + .1 + q, .1, .05, h, 1, K_, .07, 2.05, (0, 0, .3, 1)); s.door('rcfb', a0 + .1 + q, a0 + .1 + 3 * q, .12, 2.07, K_, 2, (.2, .1, .8, 1), h='#c69a62'); s.room('rcfb', a0 + .1 + q, a0 + .1 + 3 * q, .1, 2.07, h, (.2, 0, .8, .16)); s.win('rcfb', a1 - .1 - q, a1 - .1, .1, .05, h, 1, K_, .07, 2.05, (.7, 0, 1, 1)); s.B(a0 + q, a1 - q, .3, 1.15, 0, .1, None, 'gran')
    m = (z[0][1] + z[1][0]) / 2; s.banner('fr_p', m - .22, .2, .44, .35); [(x, cyl('paint', x[0], x[2], s.y + 1.9, s.y + 2.12, .07, n=6, col='#1c1e20')) for x in (s.P(.28, .16, 0), s.P(W - .36, .16, 0))]; s.banner('fr_m', W - .68, .2, .56, .9); s.S_('from', .6, W - .6, s.bo, H + .34, .56); tbl(s, z[0][0] + 1.0, 1.05, '#b98d5c', '#24272c'); tbl(s, z[0][0] + 2.9, 1.05, '#b98d5c', '#24272c'); s.pot(z[1][0] + .1, .7, .18, .36, '#24272c', .7); s.pot(z[1][1] - .1, .7, .18, .36, '#24272c', .7)
def s_gold(s):                                           # 성진·금나라부동산
    W, H = s.W, s.H; s.B(0, W, .0, .08, 0, H, None, 'stone1', 's'); s.B(.0, .44, .1, .62, 0, H - .1, '#e9b62b'); s.D('gd_v', .07, .37, .635, .3, 2.0); a0, a1 = .62, W - .95; s.B(a0, a1, .1, .42, H - .98, H - .14, '#d98a2c', faces='sewtb'); s.S_('gold', a0 + .05, a1 - .05, .435, H - .95, .78); h = H - 1.0; m = a1 - 1.0; s.win('rsf', a0, m, .12, .05, h, 2, '#dfe4e5', .05, None, (0, .05, .8, 1)); s.Q('paint', a0 + .06, m - .05, .135, .1, .8, '#cfe0e2'); s.D('gd_g', a0 + .2, m - .2, .2, .92); s.door('rsf', m, a1, .12, min(2.05, h), '#dfe4e5', film=(.8, '#cfe0e2')); s.D('gd_r', m + .36, m + .64, .2, .4, 1.8); s.banner('nail', W - .86, .2, .4, .3); s.banner('po_a', W - .42, .2, .4, 1.1); s.banner('po_b', W - .42, .2, .4, .45); s.ac(a0 + .1, .5, w=.72); s.rack(a0 + 1.1, 1.05)
def s_lobB(s):                                           # 둘째 현관: 유리 양문 둘
    W, H = s.W, s.H; s.post(.0, .4, .0, .95, -.6, H, 'gdark'); s.post(W - .5, W, .0, .95, -.6, H); s.B(.4, W - .5, .0, .12, 0, H, '#cfccc4', faces='s'); q = (W - .9 - 1.2) / 4; x0 = .4 + .35; s.door('rlob', x0, x0 + 2 * q + .1, .14, 2.12, '#d9dcdc', 2); s.door('rlob', x0 + 2 * q + .3, x0 + 4 * q + .4, .14, 2.12, '#d9dcdc', 2, (.4, .1, .9, 1)); s.D('lob_g', x0 + .3, x0 + 4 * q - .1, .2, 2.24, 2.5); s.B(.4, W - .5, .12, .9, H - .1, H, '#8f8d88', faces='sb'); s.banner('yban', .05, .99, .3, .5); s.banner('po_a', W - .46, .99, .42, 1.0); s.D('dir2', W - .47, W - .03, .97, 1.62, 2.2); s.pot(.7, .6, .17, .34, '#7a7f83', .6)
def s_acad(s):                                           # 학원: 창 아래 자주·남색 띠
    W, H = s.W, s.H; s.B(0, W, .0, .08, 0, H, None, 'stone1', 's'); h = H - .2; m = W / 2; [s.win('rsf', a0, a1, .1, .75, h, 2, '#8f979b', .05, None, (0, 0, 1, .8)) for a0, a1 in ((.15, m - .05), (m + .05, W - .15))]; [s.Q('paint', a0, a1, .125, .8, h - .05, '#4a5a5e') if 0 else None for a0, a1 in ((.2, m - .1),)]; s.D('ac_p', .15, m - .02, .2, .76, 1.16); s.D('ac_b', m + .02, W - .15, .2, .76, 1.16); [s.D('ac_w', a, a + m - .6, .2, 1.26) for a in (.35, m + .25)]; s.B(.1, W - .1, .08, .2, 0, .74, None, 'gran'); s.banner('po_b', .2, .95, .5, .1); s.ac(m - .4, .5, w=.8)
def s_mateo(s):                                          # 마테오견문록: 나무 벽, 양문, 마름모 유리
    W, H = s.W, s.H; D_, L_ = '#6a3f25', '#84522f'; s.B(0, W, .0, .12, 0, H, D_, faces='s'); s.B(0, W, .12, .62, H - .86, H, L_, faces='sewtb'); s.B(-.02, W + .02, .12, .72, H - .08, H + .02, D_, faces='sewtb'); s.B(0, W, .12, .68, H - .92, H - .84, D_, faces='sewtb'); c = W / 2; s.S_('mateo', c - 1.5, c + 1.5, .635, H - .8, .68); h = H - .94
    for a in (.0, c - 1.42, c + 1.18, W - .24): s.B(a, a + .24, .12, .56, 0, h, L_); s.B(a + .05, a + .19, .56, .59, .3, h - .25, D_); s.B(a - .02, a + .26, .12, .6, 0, .22, D_)
    s.room('rmat', c - .8, c + .8, .13, .5, 1.95, (.15, .1, .85, .85)); dh = min(2.12, h)
    for i, k in ((-1, 'mt_d'), (1, 'mt_t')):
        a0, a1 = (c - .8, c - .01) if i < 0 else (c + .01, c + .8); [s.B(p, q, .13, .21, y0, y1, L_) for p, q, y0, y1 in ((a0, a0 + .14, 0, dh), (a1 - .14, a1, 0, dh), (a0 + .14, a1 - .14, 0, .52), (a0 + .14, a1 - .14, dh - .24, dh))]; s.B(a0 + .2, a1 - .2, .21, .235, .12, .4, D_); s.B(a0 + .2, a1 - .2, .21, .235, dh - .19, dh - .07, D_); s.D(k, a0 + .15, a1 - .15, .145, .54, dh - .26); x = a1 - .07 if i < 0 else a0 + .07; s.B(x - .025, x + .025, .21, .27, .8, 1.3, '#d9b04a')
    [(s.room('rmat', a, a + .3, .2, .4, h - .2, (.0, 0, .25, 1)), s.D('mt_w', a, a + .3, .21, .4, h - .2), s.B(a - .03, a + .33, .12, .19, .34, h - .14, D_, faces='st')) for a in (c - 1.16, c + .86)]
    for a0, a1 in ((.28, c - 1.46), (c + 1.46, W - .28)): s.win('rmat', a0, a1, .14, .62, h - .1, 2, L_, .07, None); s.B(a0, a1, .12, .3, 0, .62, L_); [s.B(a0 + .08 + i * (a1 - a0) / 2, a0 + (i + 1) * (a1 - a0) / 2 - .08, .3, .325, .1, .5, D_) for i in range(2)]; n = 2; [s.D('mt_w', a0 + .08 + i * (a1 - a0) / 2, a0 + (i + 1) * (a1 - a0) / 2 - .08, .225, .72, h - .2) for i in range(n)]
    s.stand('mt_b', c - 1.55, .95, .5, 1.0, '#6a3f25'); [s.pot(a, .85, .18, .4, '#3a2a20', .7) for a in (.25, W - .25)]; [lantern(s, a, .78, H - 1.1) for a in (c - 1.28, c + 1.3)]; s.B(c - 1.0, c + 1.0, .2, 1.15, 0, .1, None, 'gran')
SH2 = [(s_gs, 6.2, 0), (s_salon, 3.4, 0), (s_sea, 3.6, 0), (s_haru, 3.8, 0), (s_lobA, 6.2, 1), (s_pru, 3.6, 0), (s_sfr, 3.9, 0), (s_from, 9.4, 0), (s_gold, 5.0, 0), (s_lobB, 5.6, 1), (s_acad, 4.4, 0), (s_mateo, 6.6, 0)]      # 금호로에서 보아 왼쪽(남)부터
def row2(at, kn, s0, s1, TOP):
    tot = sum(w for _, w, _ in SH2); k = (s1 - s0) / tot; v = s1; BO = .98; n_ = len(SH2); ends = []      # BO: 기둥·위 띠가 벽에서 나온 깊이(m)
    for i, (fn, w, lob) in enumerate(SH2):
        a, b = v, v - w * k; v = b; p, r = at(a), at(b); u = unit(p, r); n = nrm(u); g = [Y(h1(outer, q + n * 2) + .45) for q in (p, r)]; y0 = max(g) + .1; H = TOP - y0 - .6; s = Shop(p, r, y0, 2, .05); s.bo = BO + .09
        sh2(s, H, fn, lob); s.B(0, s.W, -.1, BO, H, TOP - y0 + .55, None, 'stone1', 'stb'); s.B(0, s.W, BO, BO + .06, TOP - y0 + .36, TOP - y0 + .6, None, 'gran', 'stb'); s.B(0, s.W, BO, BO + .03, H, H + .1, '#8e8b86', faces='stb'); [s.B(-.24, .24, -.1, BO + .02, -.7, H, None, 'stone1')] if fn not in (s_lobA,) and i else None
        if i == 0: s.B(-.3, .18, -.1, BO + .02, -.7, H + .9, None, 'stone1')
        if i == n_ - 1: s.B(s.W - .18, s.W + .3, -.1, BO + .02, -.7, H + .9, None, 'stone1')
        if fn is s_lobA: s.S_('gate2', .5, s.W - .5, BO + .08, H + .36, .62)
        quad('paint', s.P(0, .05, H - .001), s.P(s.W, .05, H - .001), s.P(s.W, BO, H - .001), s.P(0, BO, H - .001), None, '#9a978f')
        [s.Q('paint', x - .25, x + .25, .0, 0, 0) if 0 else s.B(x - .28, x + .28, .55, .72, H - .03, H - .005, '#fff3d0', faces='b') for x in np.arange(1.2, s.W - .6, 2.2)]
    # 길가 난간(로드뷰의 은색 난간)
    d = s0 + 2
    while d < s1 - 3:
        if all(abs(d + 1.6 - c) > 5 for c in (LY.SHS,)):
            q = [at(d) + kn(d) * -6.3, at(d + 3) + kn(d + 3) * -6.3]; q = [np.array(t) for t in q]; y = [Y(h1(outer, t) + .45) for t in q]; c = '#b9bec1'; [cyl('paint', X(t[0]), Z(t[1]), h - .1, h + .82, .035, n=6, col=c, cap=False) for t, h in zip(q, y)]; [bar('paint', V3(q[0], y[0] + hh), V3(q[1], y[1] + hh), .06, c) for hh in (.82, .42)]
        d += 3.4

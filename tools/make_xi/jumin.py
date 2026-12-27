# 금호2,3가동주민센터 — build.py가 이어서 실행한다(본체 GLB). 거리뷰 사진 4장으로 잡은 배치
# 자리표 jf: a = 건물 긴 방향(−15 주차장 입구 쪽 … +14 놀이터 쪽), b = 앞(+, 무수막18길)·뒤(−, 금호로 공원). 높이 0 = 앞마당
def jb(m, a0, a1, b0, b1, y0, y1, col=None, faces='nsewt'): box3(m, jf, a0, a1, b0, b1, yl + y0, yl + y1, col, faces)
def jq(m, side, at, u0, u1, y0, y1, col=None, uv=None):     # 벽면에 평행한 면. side s/n: at=b, u=a / w/e: at=a, u=b (u0<u1)
    if side == 's': P = [jf(u0, at, yl + y0), jf(u1, at, yl + y0), jf(u1, at, yl + y1), jf(u0, at, yl + y1)]
    elif side == 'n': P = [jf(u1, at, yl + y0), jf(u0, at, yl + y0), jf(u0, at, yl + y1), jf(u1, at, yl + y1)]
    elif side == 'w': P = [jf(at, u0, yl + y0), jf(at, u1, yl + y0), jf(at, u1, yl + y1), jf(at, u0, yl + y1)]
    else: P = [jf(at, u1, yl + y0), jf(at, u0, yl + y0), jf(at, u0, yl + y1), jf(at, u1, yl + y1)]
    quad(m, *P, uv, col)
SG_ = dict(s=1, n=-1, w=-1, e=1); FRM = '#b9bfc2'
def jbar(side, at, u0, u1, y0, y1, d, col): lo, hi = sorted((at, at + SG_[side] * d)); jb('paint', *((u0, u1, lo, hi) if side in 'sn' else (lo, hi, u0, u1)), y0, y1, col, 'nsewtb')
_uv = random.Random(9)
def win(side, at, u0, u1, y0, y1, nx=1, ny=1, fr=.09, d=.07, m='jglass'):   # 창틀(둘레 네 막대) + 유리(칸 무늬는 텍스처)
    x, y = _uv.randrange(8), _uv.randrange(8); q = SG_[side] * .025; jq(m, side, at + q, u0, u1, y0, y1, None, ((x / 8, (y + ny) / 8), ((x + nx) / 8, (y + ny) / 8), ((x + nx) / 8, y / 8), (x / 8, y / 8)))
    for a in ((u0 - fr, u1 + fr, y0 - fr, y0), (u0 - fr, u1 + fr, y1, y1 + fr), (u0 - fr, u0, y0, y1), (u1, u1 + fr, y0, y1)): jbar(side, at, *a, d, FRM)
# ── 덩어리 ── T 탑(흰 석재) / G 계단실 유리 / M 고동색 나무벽 / E 흰 벽 + 나무 띠
T0_, T1_, M0, M1, E1_ = -15.05, -9.9, -6.3, .45, 14.2; LOWB = -3.4; HB, HM, HR, HF = 12.6, 16.2, 17.5, 19.6
jb('jstone', T0_, T1_, 1.9, 7.0, 0, HF, None, 'nst'); jb('jstone', T0_, T1_, 1.9, 7.0, LOWB, 0, None, 'nse'); jb('jstone', T0_, T1_, -6.7, -3.1, LOWB, HR, None, 'nst'); jb('jstone', T0_ + .3, T1_, -3.1, 1.9, .9, HR, None, 't')
jq('jstone', 'e', T1_, 1.9, 7.0, 0, HF); jq('jstone', 'e', T1_, -6.7, 1.9, 0, HR); jq('jstone', 'w', T0_, 1.9, 7.0, LOWB, HF); jq('jstone', 'w', T0_, -6.7, -3.1, LOWB, HR); jq('jwood', 'w', T0_ + .3, -3.1, 1.9, .9, HR); jq('jstone', 's', -3.1, T0_, T0_ + .3, .9, HR); jq('jstone', 'n', 1.9, T0_, T0_ + .3, .9, HR)
for s_, b in (('s', 6.1), ('n', -6.0)): y0 = 3.3 if s_ == 's' else -1.0; jq('jpanel', s_, b, T1_, M0, 14.5, HM); win(s_, b, T1_ + .08, M0 - .08, y0, 14.4, 3, 8 if s_ == 's' else 8)
jb('jpanel', T1_, M0, -6.0, 6.1, HM - .1, HM, None, 't'); jb('jwood', M0, M1, -6.75, 6.85, 4.4, HM, None, 'nsewb'); jb('jwood', M0, M1, -6.75, 5.0, LOWB, 4.4, None, 'nw')
jb('jconc', M1, E1_, -6.4, 7.05, LOWB, HB, None, 'nsew'); jb('jwood', M1, E1_, -6.5, 7.15, HB, HM, None, 'nsewb'); jb('jroof', M0, E1_, -6.5, 6.85, HM - .1, HM + .02, None, 't')
for a, b, c, d in ((M0, E1_, 6.95, 7.2), (M0, E1_, -6.8, -6.55), (E1_ - .2, E1_ + .02, -6.55, 6.95), (M0, M0 + .2, -6.55, 6.95)): jb('paint', a, b, c, d, HM, HM + .28, '#6d4f45')
for a, b, c, d in ((T0_, T1_, 6.8, 7.02), (T0_, T1_, 1.9, 2.1), (T0_, T0_ + .2, 1.9, 7), (T1_ - .2, T1_, 1.9, 7)): jb('jstone', a, b, c, d, HF, HF + .45)
# ── 앞면(남쪽, 무수막18길) ──
for k, a in enumerate((-14.45, -13.55, -14.0)): win('s', 7.0, a, a + .42, 15.4 - k * 4.1, 18.6 - k * 4.1, 1, 2)
for y in (15.7, 11.6, 7.6): win('s', 7.0, -11.1, -10.45, y, y + .62)
for i in range(3): a = -5.45 + i * 2.2; win('s', 6.85, a, a + 1.12, 13.7, 14.75)
for i in range(3): a = 1.3 + i * 2.35; win('s', 7.15, a, a + 1.12, 13.7, 14.75)
win('s', 7.15, 8.9, 12.9, 13.65, 14.8, 4)
for y in (10.7, 7.4): [win('s', 6.85, -5.55 + i * 1.28, -5.03 + i * 1.28, y, y + .52, fr=.07) for i in range(5)]
win('s', 7.05, 1.15, 8.35, 7.3, 12.15, 6, 6); win('s', 7.05, 1.5, 8.6, 4.85, 6.6, 6); win('s', 7.05, 9.8, 13.0, 4.95, 6.35, 4); win('s', 7.05, 1.5, 8.6, 1.75, 2.95, 6); win('s', 7.05, 1.5, 6.6, .15, 1.45, 4); jq('paint', 's', 7.09, 1.5, 6.6, .85, 1.0, '#3f86b8')
for y in (10.4, 7.6, 1.75): [win('s', 7.05, 9.9 + i * 1.15, 10.4 + i * 1.15, y, y + .5, fr=.07) for i in range(3)]
for a, y in ((-3.1, 15.2), (-2.0, 15.2), (-1.7, 8.5), (-.6, 8.5)): jbar('s', 6.85, a, a + .16, y, y + .16, .3, '#4a3a35')
jbar('s', 7.05, 3.6, 6.0, 12.25, 12.6, .28, '#e9ebea')                       # 전광판 틀
# 작은도서관: 나무벽 밑 유리벽(안으로 들어감), 스테인리스 기둥
jq('paint', 'w', M1 - .01, 5.0, 7.05, 0, 4.4, '#b7b8b8'); win('s', 5.0, M0 + .5, M1 - .1, 3.45, 4.3, 4, m='jglassd'); win('s', 5.0, M0 + .5, M1 - .1, 1.75, 2.5, 4); win('s', 5.0, M0 + .5, M1 - .1, .05, 1.65, 8, 1); jq('paint', 's', 5.06, M0 + .5, M1 - .1, .92, 1.1, '#3f86b8')
jq('jconc', 's', 4.98, M0, M1, 0, 4.4); c_ = jf(M0 + .05, 6.45, 0); n_ = 18
for i in range(n_):                                      # 번쩍이는 기둥: 세로 띠마다 밝기를 달리한다
    P = lambda k: (c_[0] + cos(k * 2 * pi / n_) * .42, c_[2] - sin(k * 2 * pi / n_) * .42); u, v = P(i), P(i + 1); quad('paint', (u[0], yl, u[1]), (v[0], yl, v[1]), (v[0], yl + 4.4, v[1]), (u[0], yl + 4.4, u[1]), None, ('#e9edef', '#9aa2a6', '#c9cfd2', '#6f777b', '#dfe4e6', '#aab1b5')[i % 6])
jq('paint', 'w', M0, 5.0, 6.85, 4.4, 4.5, '#4a3a35')
# 현관: 유리 계단실 밑으로 들어간 문
jb('paint', T1_, M0, 4.2, 6.3, 3.05, 3.3, '#8d8a92', 'sb'); jq('paint', 's', 4.2, T1_, M0, 0, 3.05, '#4d565b'); jq('jstone', 'e', T1_ + .01, 4.2, 6.1, 0, 3.05)
for i in range(4): win('s', 4.24, T1_ + .12 + i * .87, T1_ + .88 + i * .87, .06, 2.25, 1, 1, .05, .05, 'jglassd')
win('s', 4.24, T1_ + .12, M0 - .12, 2.4, 2.98, 4, 1, .05, .05, 'jglassd'); jq('paint', 's', 4.33, T1_ + .1, M0 - .1, 1.0, 1.14, '#3f86b8'); jb('paint', T1_, M0 + .5, 6.15, 6.95, 2.45, 3.3, '#8f8c95', 'nsewtb')
# ── 뒷면(북쪽, 금호로·공원) ──
for a in (12.4, 10.0, 7.45, 4.75, 1.9): win('n', -6.5, a - .55, a + .55, 13.35, 14.45)
for a in (-.6, -2.75, -4.95): win('n', -6.75, a - .6, a + .6, 13.35, 14.5)
for y in (10.35, 7.1, 3.85): [win('n', -6.75, -1.0 - i * 1.05, -.52 - i * 1.05, y, y + .5, fr=.07) for i in range(5)]
for y in (9.75, 6.75, 3.75):
    win('n', -6.4, 1.85, 8.7, y, y + 2.55, 5, 3)
    for i in range(3): win('n', -6.4, 10.6 + i * 1.05, 11.08 + i * 1.05, y + 1.0, y + 1.5, fr=.07); jbar('n', -6.4, 10.75 + i * 1.05, 10.9 + i * 1.05, y + 1.95, y + 2.1, .28, '#57504e')
    jbar('n', -6.4, 5.2, 10.1, y - .32, y - .14, .35, '#8f9090')
for a, b in ((M1 + .1, -6.5), (M0 + .75, -6.75)) : jbar('n', b, a, a + .13, 0, 15.9, .13, '#3a2a26')
for a in (-.2, -2.1, -3.2, -4.4): jbar('n', -6.75, a, a + .16, 15.0, 15.16, .32, '#4a3a35')
for y in (15.0, 11.9, 8.8, 5.7, 2.6): [win('n', -6.7, a, a + .8, y, y + .8) for a in (-14.2, -11.7)]
# ── 주차장 쪽(서쪽) 옆면 ──
for k in range(4): win('w', T0_ + .3, -2.4 + (k % 2) * 1.3, -1.95 + (k % 2) * 1.3, 14.6 - k * 3.1, 15.3 - k * 3.1, fr=.06); win('w', T0_ + .3, .55, 1.0, 13.2 - k * 3.1, 13.9 - k * 3.1, fr=.06)
for k, b in enumerate((5.9, 5.0, 5.9, 5.0)): win('w', T0_, b - .2, b + .2, 14.6 - k * 4, 17.6 - k * 4, 1, 2)
# ── 동쪽 옆면 ──
for y in (13.6, 9.6, 6.2, 2.8): [win('e', E1_, b, b + 1.2, y, y + 1.1, 2) for b in (-4.6, -.6, 3.6)]
# ── 옥상: 난간·사이렌·국기봉·화단·실외기 ──
rl = lambda P, y, c='#a9adb0': [(bar('paint', jf(*p, yl + y + .95), jf(*q_, yl + y + .95), .06, c), bar('paint', jf(*p, yl + y + .5), jf(*q_, yl + y + .5), .04, c), [bar('paint', jf(p[0] + (q_[0] - p[0]) * t, p[1] + (q_[1] - p[1]) * t, yl + y), jf(p[0] + (q_[0] - p[0]) * t, p[1] + (q_[1] - p[1]) * t, yl + y + .95), .05, c) for t in np.linspace(0, 1, max(2, int(hypot(q_[0] - p[0], q_[1] - p[1]) / 1.4)))]) for p, q_ in zip(P, P[1:])]
rl([(T1_ - .2, -3.2), (T1_ - .2, -6.5), (T0_ + .2, -6.5), (T0_ + .2, -3.2)], HR, '#a79a78'); rl([(M0 + 5, 6.5), (E1_ - .5, 6.5), (E1_ - .5, -6.1), (E1_ - 5, -6.1)], HM + .2)
c_ = jf(-12.5, 0, 0); jb('jpanel', -13.6, -11.4, -1.0, 1.0, HR, HR + 2.4); cyl('paint', c_[0], c_[2], yl + HR + 2.4, yl + HR + 6, .09, n=6, col='#a8adb0')
for i in range(4): jb('paint', -12.95, -12.05, -.45, .45, yl * 0 + HR + 3.3 + i * .62, HR + 3.8 + i * .62, '#8f9294', 'nsewtb')
for i, c in enumerate(('#f2f2f0', '#e9ecf2', '#f0efe8')): p = jf(-9.2 + i * .95, 5.6, 0); cyl('paint', p[0], p[2], yl + HM, yl + HM + 5, .05, n=5, col='#c9ced1', cap=False); f_ = [jf(-9.2 + i * .95 + s, 5.6, yl + HM + y) for s, y in ((0, 3.9), (.75, 3.7), (.75, 4.7), (0, 4.9))]; quad('paint', *f_, None, c); quad('paint', *f_[::-1], None, c)
jb('paint', -4, 13.4, 5.2, 6.4, HM, HM + .4, '#5d4940')
for i in range(9): p = jf(-3.4 + i * 2, 5.8, 0); blob(p[0], yl + HM + .75, p[2], .8, .6, .6, GREENS[i % 5])
for a in (3, 6.2, 9.4): jb('paint', a, a + 1.9, -4.4, -2.6, HM, HM + 1.3, '#b9bcbc')
# ════ 지하주차장 입구(서쪽) — 바닥 경사는 ground.py의 jramp ════
JD = -3.0; jb('paint', T0_ + .02, -8, -2.95, 1.85, -.22, -.1, '#8b8a87', 'b'); jq('paint', 'w', -8.02, -2.95, 1.85, JD, -.1, '#0d0d0f')
jq('paint', 's', -2.93, T0_, -8, JD, -.15, '#a9a9a6'); jq('paint', 'n', 1.83, T0_, -8, JD, -.15, '#a9a9a6')
for i in range(16):                                       # 오른쪽 벽 노랑·검정 빗금
    a = T0_ + .3 + i * .4; e = .28; P = [jf(a, 1.8, yl + JD + .15), jf(a - .2, 1.8, yl + JD + .15), jf(a - .2 + e, 1.8, yl + JD + 1.25), jf(a + e, 1.8, yl + JD + 1.25)]; quad('paint', *P, None, '#d9a21c'); quad('paint', *[jf(a + .2, 1.81, yl + JD + .15), jf(a, 1.81, yl + JD + .15), jf(a + e, 1.81, yl + JD + 1.25), jf(a + .2 + e, 1.81, yl + JD + 1.25)], None, '#1c1c1c')
jb('jpanel', T0_ - .42, T0_ + .3, -3.35, 2.15, -.12, 1.0, None, 'nswtb'); [jbar('w', T0_ - .42, b - .02, b + .02, -.1, .98, .02, '#8d959b') for b in (-1.5, .35)]
for b0, b1 in ((-3.35, -2.95), (1.85, 2.15)): jb('jstone', T0_ - .06, T0_ + .3, b0, b1, JD - .3, -.1)
for i in range(12): jb('paint', T0_ - .32, T0_ - .22, -2.9 + i * .39, -2.9 + (i + 1) * .39, -1.02, -.9, '#f2f2ee' if i % 2 else '#1d1d1f', 'nsewtb')      # 높이 제한 막대
[bar('paint', jf(T0_ - .27, b, yl - .9), jf(T0_ - .27, b, yl - .12), .03, '#55585a') for b in (-1.6, .5)]
rmp = lambda a: (jramp_h(*(lambda p: (p[0] * S + OX, p[2] * S + OZ))(jf(a, -.5, 0))) - LOT) / S
for b0, b1 in ((-3.2, -2.95), (1.85, 2.1)):              # 노란 턱 + 낮은 석재 담
    for i in range(6): a = -17.25 + i * .37; jb('paint', a, a + .37, b0, b1, rmp(a + .2) - .4, rmp(a + .45) + .2, '#d3a321' if (i + (b0 > 0)) % 4 else '#4a4433')
for b0, b1, h in ((-3.7, -3.25, -1.75), (2.15, 2.6, -.75)): jb('jstone', -17.3, T0_, b0, b1, -3.2, h); jb('paint', -17.35, T0_, b0 - .05, b1 + .05, h, h + .07, '#c9c7c2')
for b, h in ((-3.48, -1.68), (2.38, -.68)):              # 출차주의 등(간판 면은 shops.py)
    jb('paint', -17.15, -16.65, b - .25, b + .25, h + .25, h + 1.45, '#d5d8da'); p = jf(-16.9, b, 0); cyl('paint', p[0], p[2], yl + h, yl + h + .25, .06, n=6, col='#9a9ea1'); cyl('paint', p[0], p[2], yl + h + 1.45, yl + h + 1.75, .15, .1, 8, '#c0282a')
for a in np.arange(-17.2, -15.2, .3): bar('paint', jf(a, -3.48, yl - 1.7), jf(a, -3.48, yl - .75), .04, '#b9bec1') if abs(a + 16.9) > .3 else None
for i in range(24): jb('paint', -17.55, -17.25, -2.85 + i * .195, -2.75 + i * .195, rmp(-17.4) - .05, rmp(-17.4) + .03, '#26272a', 't')       # 배수 트렌치
p = jf(-16.4, 1.45, 0); q_ = jf(-16.8, 1.75, 0); bar('paint', (p[0], yl + rmp(-16.4), p[2]), (q_[0], yl + rmp(-16.4) + 1.25, q_[2]), .13, '#8c8f91')
for a, b, r in ((-16.6, 3.15, .55), (-15.6, 3.1, .6), (-16.1, 2.9, .5)): p = jf(a, b, 0); blob(p[0], yl - .8 + r * .7, p[2], r * 1.1, r, r * .9, '#4f7a42')
# 계단 난간(주차장 옆 → 앞마당)
rl([(-16.3, 4.4), (-16.3, 7.8)], -.55, '#a7acaf')
# ════ 앞마당 ════
ygj = lambda a, b: Y(gh(*jw(a, b))); jt = lambda P, col, dy=.05, m='paint': quad(m, *[jf(a, b, ygj(a, b) + dy) for a, b in P], None, col)
for i in range(15): b = 6.7 + i * .6; b < 15.6 and [jt([(-8.4 + j * .3, b + .56), (-8.12 + j * .3, b + .56), (-8.12 + j * .3, b), (-8.4 + j * .3, b)], '#d9ad3c') for j in (0, 1)]
for i in range(7): [jt([(-7.7 + i * .6, 15.0 + j * .3), (-7.14 + i * .6, 15.0 + j * .3), (-7.14 + i * .6, 14.72 + j * .3), (-7.7 + i * .6, 14.72 + j * .3)], '#d9ad3c') for j in (0, 1)]
jt([(-8.9, 8.6), (-7.3, 8.6), (-7.3, 7.6), (-8.9, 7.6)], '#4a4b4d', .06)
KA, KB_ = -12.4, 13.2; yl0 = yl; KY = yl = max(ygj(KA + u, KB_ + v) for u in (-1.3, 1.3) for v in (-.8, .8)) - .06                                   # 무인민원발급창구 부스
jb('paint', KA - 1.35, KA + 1.35, KB_ - .85, KB_ + .85, 0, .22, '#d8dadb'); jb('paint', KA - 1.25, KA + 1.25, KB_ - .75, KB_ + .7, .2, 2.95, '#e6e8e9'); jb('paint', KA - 1.4, KA + 1.4, KB_ - .85, KB_ + .85, 2.95, 3.1, '#f1f2f2')
P_k = [(-1.4, 3.1), (-1.15, 3.32), (1.15, 3.32), (1.4, 3.1)]
for (u, y), (v, z) in zip(P_k, P_k[1:]): quad('paint', jf(KA + u, KB_ + .85, yl + y), jf(KA + v, KB_ + .85, yl + z), jf(KA + v, KB_ - .85, yl + z), jf(KA + u, KB_ - .85, yl + y), None, '#f1f2f2')
for s_, at in (('s', KB_ + .85), ('n', KB_ - .85)): Q = [jf(KA + u, at, yl + y) for u, y in P_k]; Q = Q if s_ == 's' else Q[::-1]; quad('paint', *Q, None, '#e3e5e6')
for u in (-1.1, .05): win('s', KB_ + .7, KA + u, KA + u + 1.05, .35, 2.2, 1, 1, .05, .05, 'jglassd')
win('e', KA + 1.25, KB_ - .6, KB_ + .55, .35, 2.2, 1, 1, .05, .05, 'jglassd'); win('w', KA - 1.25, KB_ - .6, KB_ + .55, .35, 2.2, 1, 1, .05, .05, 'jglassd'); jq('paint', 's', KB_ + .78, KA + .3, KA + .85, 1.2, 1.95, '#f2f3f3')
yl = yl0
def tub(a, b, w=1.5, l=.8):                             # 고동색 화분
    global yl; yl = ygj(a, b) - .03
    jb('paint', a - w / 2, a + w / 2, b - l / 2, b + l / 2, 0, .62, '#7d5241'); jb('paint', a - w / 2 - .08, a + w / 2 + .08, b - l / 2 - .08, b + l / 2 + .08, .55, .7, '#5d3b30'); jb('paint', a - w / 2 + .05, a + w / 2 - .05, b - l / 2 + .05, b + l / 2 - .05, .68, .72, '#8a7555', 't')
    for i in range(6): jbar('s', b + l / 2, a - w / 2 + .1 + i * w / 6, a - w / 2 + .16 + i * w / 6, .02, .55, .02, '#5f3d31')
    yl = yl0
tub(-9.9, 15.3); tub(-2.2, 14.5); tub(9.6, 13.6)
jb('paint', -4.6, -3.9, 5.5, 6.05, 0, 1.25, '#4f9c8c'); jb('paint', -4.65, -3.85, 5.45, 6.1, 1.25, 1.35, '#d9dcdc'); jq('paint', 's', 6.07, -4.5, -4.0, .75, 1.1, '#e8ecec'); jb('paint', -.95, -.2, 5.5, 6.05, 0, 1.05, '#e6e6e2'); jq('paint', 's', 6.07, -.85, -.3, .12, .85, '#e3ae1f')
for y0, y1, b0, b1 in ((.42, .5, 5.7, 6.15), (.62, .95, 5.6, 5.68)): jb('paint', -3.4, -1.4, b0, b1, y0, y1, '#a9743f', 'nsewtb')
for a in (-3.2, -1.65): jb('paint', a, a + .08, 5.6, 6.1, 0, .62, '#3b3b3d')
rk = random.Random(3)                                   # 바위 두른 화단
jt([(2.2, 11.3), (7.6, 11.0), (7.9, 8.9), (2.6, 8.8)], '#5c4f3c', .12)
for a, b in [(2.2 + i * .62, 11.35 - i * .03) for i in range(10)] + [(2.6 + i * .62, 8.75) for i in range(9)] + [(2.15, 9.4), (2.1, 10.3), (7.95, 9.5), (7.9, 10.3)]: r = rk.uniform(.28, .42); jb('paint', a - r, a + r, b - r * .7, b + r * .7, -.05, r * 1.2, rk.choice(['#8d8a84', '#7d7a75', '#9a968e']))
for a, b, r in ((3.6, 10.1, 1.25), (5.2, 10.0, 1.1), (6.7, 9.9, 1.2)): p = jf(a, b, 0); blob(p[0], yl + .95, p[2], r * 1.15, r * .75, r * .95, rk.choice(['#4f7a42', '#5a8350', '#466f3f']))
p = jf(6.8, 14.3, 0); cyl('paint', p[0], p[2], yl - .1, yl + 4.6, .07, n=8, col='#a3a8ab')

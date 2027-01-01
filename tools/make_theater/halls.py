# 극장 건물 넷(해오름·달오름·하늘극장·박물관)과 뒤채. 한국관광공사·국립극장 누리집·거리뷰 사진에서 잰 비례. build.py가 exec로 읽는다
# 면(Side): a→b를 바깥에서 볼 때 왼→오른쪽. s = a에서 잰 m, d = 바깥쪽이 +(m), y = 광장 바닥에서 잰 m
h_ = lambda m: t0 + m * S
class Side:
    def __init__(s, a, b, y0=None, T_=B): s.a, s.b = np.array(a, float), np.array(b, float); v = s.b - s.a; s.L = np.hypot(*v) / S; s.u = v / np.hypot(*v); s.o = np.array((-s.u[1], s.u[0])); s.y0 = t0 if y0 is None else y0; s.T = T_
    def xz(s, q, d=0.): return s.a + s.u * q * S + s.o * d * S
    def p(s, q, d, y): return V(*s.xz(q, d), s.y0 + y * S)
    def quad(s, m, A, B_, C_, D, col=None, uv=None, T_=None): (T_ or s.T).quad(m, s.p(*A), s.p(*B_), s.p(*C_), s.p(*D), uv=uv, col=col)
    def face(s, m, s0, s1, d, y0, y1, col=None, uv=None, T_=None): s.quad(m, (s0, d, y0), (s1, d, y0), (s1, d, y1), (s0, d, y1), col, uv, T_)
    def box(s, m, s0, s1, d0, d1, y0, y1, col=None, back=False, T_=None):      # d0 안쪽, d1 바깥쪽
        q = lambda *k: s.quad(m, *k, col, None, T_); q((s0, d1, y0), (s1, d1, y0), (s1, d1, y1), (s0, d1, y1)); q((s0, d0, y0), (s0, d1, y0), (s0, d1, y1), (s0, d0, y1)); q((s1, d1, y0), (s1, d0, y0), (s1, d0, y1), (s1, d1, y1)); q((s0, d1, y1), (s1, d1, y1), (s1, d0, y1), (s0, d0, y1)); q((s0, d0, y0), (s1, d0, y0), (s1, d1, y0), (s0, d1, y0))
        if back: q((s1, d0, y0), (s0, d0, y0), (s0, d0, y1), (s1, d0, y1))
    def loft(s, m, rings, col=None, cap=True):           # rings: [[(s, d, y)...]...] 아래→위. 점은 위에서 볼 때 바깥 면이 드러나게 s+ → d- 차례
        for lo, hi in zip(rings, rings[1:]):
            n = len(lo)
            for i in range(n): j = (i + 1) % n; s.quad(m, lo[i], lo[j], hi[j], hi[i], col)
        if cap: r = rings[-1]; [s.T.tri(m, [s.p(*r[0]), s.p(*r[i]), s.p(*r[i + 1])], col=col) for i in range(1, len(r) - 1)]
    def sign(s, k, c, d, y, h, n=3, th=.13, lean=0., w=None):      # 두께가 있는 입체 글자: 같은 그림을 겹쳐 세운다
        w = w or h * SA[k]
        for i in range(n): e = d + th * i / max(1, n - 1); G.quad(k, s.p(c - w / 2, e, y), s.p(c + w / 2, e, y), s.p(c + w / 2, e + lean, y + h), s.p(c - w / 2, e + lean, y + h), uv=((0, 1), (1, 1), (1, 0), (0, 0)), col=None if i == n - 1 else '#8f8b84')
def rect(c, d, hw, hd, y): return [(c - hw, d + hd, y), (c + hw, d + hd, y), (c + hw, d - hd, y), (c - hw, d - hd, y)]
def disc(c, d, r, y, n=16): return [(c + r * cos(t), d + r * sin(t), y) for t in np.linspace(pi / 2 + pi, pi / 2 - pi, n, endpoint=False) + pi / n]
def eave(sd, n, yb, yt, lean, dep, ring, yc, m='rib', deep=0., flat=(.17, .33)):      # 물결처럼 꺾인 처마: 밖으로 나온 면과 들어간 면이 번갈아 n번
    L, w = sd.L, sd.L / (n + 1); P = [(0., 0.)]
    for k in range(n): c = w * (k + 1); P += [(c - flat[1] * w, -dep), (c - flat[0] * w, 0.), (c + flat[0] * w, 0.), (c + flat[1] * w, -dep)]
    P.append((L, 0.)); sq = lambda q, e: e + q * (L - 2 * e) / L; e1 = lean; D1 = '#cfc8ba'; D2 = '#b3ab9b'
    top = [(q, d, yt) for q, d in P]; lip = [(sq(q, .12), d - .12, yb + .1) for q, d in P]; bot = [(sq(q, e1), d - e1, yb) for q, d in P]; bt2 = [(sq(q, e1 + .25), d - e1 - .25, yb - .1) for q, d in P]; inn = [(sq(q, ring), -ring, yc) for q, d in P]; cap = [(sq(q, 1.5), -1.5, yt) for q, d in P]
    for i in range(len(P) - 1):
        L0 = np.hypot(P[i + 1][0] - P[i][0], P[i + 1][1] - P[i][1]); u0 = P[i][0] / 2.4; u1 = u0 + L0 / 2.4; H = (yt - yb) / 2.4
        sd.quad(m, bot[i], bot[i + 1], top[i + 1], top[i], None, ((u0, H), (u1, H), (u1, 0), (u0, 0))); sd.quad('conc', top[i], top[i + 1], cap[i + 1], cap[i], '#c9c2b2'); sd.quad(m, bt2[i], bt2[i + 1], bot[i + 1], bot[i], D1); sd.quad('colc', inn[i], inn[i + 1], bt2[i + 1], bt2[i], D1)
    sd.face('conc', .5, L - .5, -1.5, yt - 1.0, yt, '#bdb5a5'); sd.quad('conc', (L - 1.5, -1.5, yt), (1.5, -1.5, yt), (1.5, -1.5, yt - 1.), (L - 1.5, -1.5, yt - 1.), '#bdb5a5')
    if deep: sd.quad('colc', (ring + deep, -ring - deep, yc), (L - ring - deep, -ring - deep, yc), (L - ring, -ring, yc), (ring, -ring, yc), D2)
    return w
def column(sd, c, d, y0, y1):                           # 해오름 기둥: 넓은 판에 앞으로 나온 심이 붙고, 위로 갈수록 넓어진다
    for hw0, hw1, f0, f1, bk in ((.46, .62, .12, .16, .5), (.2, .25, .5, .62, .1)):
        sd.loft('colc', [[(c - h, d + f, y), (c + h, d + f, y), (c + h, d - bk, y), (c - h, d - bk, y)] for h, f, y in ((hw0, f0, y0), (hw1, f1, y1 - 1.1))], None, False)
    sd.loft('colc', [[(c - h, d + f, y), (c + h, d + f, y), (c + h, d - b_, y), (c - h, d - b_, y)] for h, f, b_, y in ((.66, .66, .5, y1 - 1.1), (.8, .8, .6, y1 - .75), (1.15, 1.2, 1.0, y1))], '#cbc4b6', False)
def glaze(sd, s0, s1, d, y0, y1, hs, vs, mat='glasst', hc='#aab6be', vc='#2c3236', hh=.13, hd=.2):      # 유리 한 칸: 가로 창살은 밝고 굵게, 세로 창살은 가늘고 어둡게
    sd.face(mat, s0, s1, d, y0, y1); H = y1 - y0
    for f in hs: sd.box('paint', s0, s1, d - .05, d + hd, y1 - f * H - hh / 2, y1 - f * H + hh / 2, hc)
    for f in vs: c = s0 + (s1 - s0) * f; sd.box('paint', c - .035, c + .035, d - .04, d + .09, y0, y1, vc)
    sd.box('paint', s0, s1, d - .06, d + .1, y1 - .12, y1, vc); sd.box('paint', s0, s1, d - .06, d + .1, y0, y0 + .14, vc)
HS = (.15, .212, .28, .437, .508, .578, .741, .812, .885); HV = (.22, .78)
def pier(sd, c, d, h, w0=.85, w1=.56, y=-.2): sd.loft('granp', [rect(c, d, w0, w0 * .8, y), rect(c, d, w1, w1 * .8, h)], None, False)      # 1층: 아래가 넓은 돌기둥
# ══ 해오름극장 ══
HP = [np.array(p) for p in N((3433, 385.6), (3359, 457.7), (3283, 377.9), (3356, 305.8))]; YT, YB, YC, DK = 24.2, 21.0, 20.2, 5.0
SW, FR, NE, BK = (Side(HP[i], HP[(i + 1) % 4]) for i in range(4)); nF, nS = 14, 13
W_ = eave(FR, nF, YB, YT, 1.25, .68, 3.5, YC, deep=12); eave(SW, nS, YB, YT, 1.25, .68, 3.5, YC, deep=12); eave(NE, nS, YB, YT, 1.25, .68, 3.5, YC, deep=12)
gd = -W_ - .32                                          # 유리는 기둥 바로 뒤
for k in range(nF): column(FR, W_ * (k + 1), -W_, DK, YC)
for k in range(1, nF - 2): glaze(FR, W_ * (k + 1) + .45, W_ * (k + 2) - .45, gd, DK, YC - .1, HS, HV); FR.face('paint', W_ * (k + 2) - .45, W_ * (k + 2) + .45, gd, DK, YC, '#3a3f42')
for s_ in (SW, NE):
    w = s_.L / (nS + 1); near = (lambda q: s_.L - q) if s_ is SW else (lambda q: q)      # near(0) = 앞 모서리
    for k in range(1, nS): column(s_, near(w * (k + 1)), -w, DK, YC)
    for k in range(1, nS - 1):
        a, b = sorted((near(w * (k + 1) + .45), near(w * (k + 2) - .45)))
        if k <= 4: glaze(s_, a, b, gd, DK, YC - .1, HS, HV)
        else:                                           # 무대 옆: 붉은 타일 벽과 작은 창, 위쪽은 밝은 판
            s_.face('redbr', a, b, gd, DK, YC)
            for y_ in (8.0, 13.2): s_.box('paint', (a + b) / 2 - .75, (a + b) / 2 + .75, gd, gd + .1, y_, y_ + .95, '#d8d8d2'); [s_.face('glassd', (a + b) / 2 + e - .31, (a + b) / 2 + e + .31, gd + .12, y_ + .12, y_ + .83) for e in (-.36, .36)]
            if k in (5, 6): s_.box('paint', a, b, gd, gd + .25, 13.0 if k == 5 else 15.2, YC - .2, '#b9b6ad')
        c = near(w * (k + 2)); s_.face('paint', c - .45, c + .45, gd, DK, YC, '#3a3f42')
    # 모서리를 파낸 자리의 꺾인 유리
    q = near(2 * w); A_s, B_s = (q, gd), (q, -2 * w); k0 = B if s_ is SW else B
    for (e0, e1) in ((gd, -2 * w),):
        o0, o1 = ((q, e1), (q, e0)) if s_ is NE else ((q, e0), (q, e1)); s_.quad('glasst', (o0[0], o0[1], DK), (o1[0], o1[1], DK), (o1[0], o1[1], YC), (o0[0], o0[1], YC)); [s_.box('paint', q - .1, q + .1, e1, e0, YC - .1 - f * (YC - DK), YC + .03 - f * (YC - DK), '#aab6be') for f in HS]
for q in (2 * W_, FR.L - 2 * W_): FR.quad('glasst', (q, -2 * W_, DK), (q, gd, DK), (q, gd, YC), (q, -2 * W_, YC)); [FR.box('paint', q - .1, q + .1, -2 * W_, gd, YC - .1 - f * (YC - DK), YC + .03 - f * (YC - DK), '#aab6be') for f in HS]
# 로비 안쪽: 바닥 켜, 나무 벽, 긴 조명
RI = lambda e: (e, FR.L - e)
for y_ in (DK, 10.4, 15.2): dq = 12.5 if y_ == DK else 8.0; FR.box('conc', 2 * W_, FR.L - 2 * W_, -15.5, -dq if y_ > DK else gd, y_ - .35, y_, '#cfc8b8'); y_ > DK and (FR.box('paint', 2 * W_, FR.L - 2 * W_, -dq, -dq + .06, y_ - .35, y_ + .1, '#f4efdf'), FR.box('glassg', 2 * W_, FR.L - 2 * W_, -dq, -dq + .04, y_ + .1, y_ + 1.1))
FR.face('woodw', 2 * W_, FR.L - 2 * W_, -15.5, DK, YC); [FR.box('paint', 2 * W_ + 1, FR.L - 2 * W_ - 1, -11, -10.8, y_, y_ + .12, '#fff6df') for y_ in (9.7, 14.5, 19.3)]; [FR.box('conc', q - .45, q + .45, -12.4, -11.6, DK, YC, '#b3aa98') for q in np.linspace(3 * W_, FR.L - 3 * W_, 5)]
for s_ in (SW, NE): w = s_.L / (nS + 1); a, b = (2 * w, 7 * w) if s_ is NE else (s_.L - 7 * w, s_.L - 2 * w); s_.face('woodw', a, b, -12.5, DK, YC); [s_.box('conc', a, b, -12.5, -8.5, y_ - .35, y_, '#cfc8b8') for y_ in (10.4, 15.2)]; s_.box('conc', a, b, -12.5, gd, DK - .35, DK, '#cfc8b8')
# 2층 테라스: 처마보다 5.8m 나온 난간벽, 가운데 37m는 은색 금속판과 유리 난간
TD, C0 = 5.8, FR.L / 2; M0, M1 = C0 - 18.5, C0 + 18.5
FR.quad('gran', (-.6, TD, DK), (FR.L + .6, TD, DK), (FR.L + .6, -2 * W_, DK), (-.6, -2 * W_, DK)); FR.quad('conc', (-.6, -W_ - 2, 3.3), (FR.L + .6, -W_ - 2, 3.3), (FR.L + .6, TD, 3.3), (-.6, TD, 3.3), '#a59a86')
for a, b in ((-.6, M0), (M1, FR.L + .6)): FR.box('rib', a, b, TD - .35, TD, 3.1, 5.9, back=True)
for q in (-.6, FR.L + .25): FR.box('rib', q, q + .35, -W_, TD, 3.1, 5.9, back=True)
FR.box('metalp', M0, M1, TD - .4, TD + .85, 3.0, 5.05, back=True); FR.box('metalp', C0 - 12.9, C0 + 12.9, TD + .8, TD + 1.5, 3.0, 4.05, '#dfe3e6'); FR.quad('paint', (M0, TD - .4, 3.0), (M1, TD - .4, 3.0), (M1, TD + 1.5, 3.0), (M0, TD + 1.5, 3.0), '#8c9196')
FR.face('glassg', M0 + .1, M1 - .1, TD + .6, 5.05, 6.85); [FR.box('paint', q - .02, q + .02, TD + .56, TD + .64, 5.05, 6.85, '#9fb6b4') for q in np.linspace(M0 + .1, M1 - .1, 26)]; [FR.quad('glassg', (q, -W_ + 1.0, 5.05), (q, TD + .6, 5.05), (q, TD + .6, 6.85), (q, -W_ + 1.0, 6.85)) for q in (M0 + .1, M1 - .1)]
for q0, q1, y_, e in ((C0 - 18.4, C0 - 6.5, 8.35, 0), (C0 + 6.9, C0 + 18.6, 8.35, 0), (C0 - 8.9, C0 + 9.5, 9.0, .25)):      # 테라스 위 살대 차양: 가운데가 한 단 높다
    FR.box('paint', q0, q1, -W_ + 3.3 + e, -W_ + 3.45 + e, y_ - .1, y_ + .22, '#6f6a61', back=True); FR.box('paint', q0, q1, -W_ + .7, -W_ + .85, y_ - .1, y_ + .22, '#6f6a61'); [FR.box('paint', q - .05, q + .05, -W_ + .7, -W_ + 3.5 + e, y_ - .28, y_ + .12, '#7d776c') for q in np.arange(q0, q1 + .01, .6)]; [FR.box('paint', q - .09, q + .09, -W_ + 2.2, -W_ + 2.4, y_ - .36, y_ - .26, '#ffdf9a') for q in np.arange(q0 + 1, q1, 1.8)]
# 1층: 짙은 유리, 자동문, 돌기둥 두 줄
g1 = -W_ - 1.2; FR.face('glassd', 1, FR.L - 1, g1, 0, 3.3); FR.face('lobby', 1, FR.L - 1, g1 - 2.2, -.2, 3.3, '#cdbf9f'); FR.box('paint', 1, FR.L - 1, g1 - .05, g1 + .12, 2.45, 2.58, '#8d9396'); [FR.box('paint', q - .04, q + .04, g1 - .05, g1 + .12, 0, 3.3, '#8d9396') for q in np.arange(1, FR.L - .9, 1.5)]
for c, hw in ((C0, 4.2), (C0 - 9.4, 2.4), (C0 + 9.4, 2.4)):      # 앞으로 나온 방풍실과 여닫이문
    FR.box('glassg', c - hw, c + hw, g1, g1 + 2.6, 0, 3.1); FR.box('paint', c - hw, c + hw, g1, g1 + 2.7, 2.5, 2.66, '#c8cdd0'); FR.box('paint', c - hw, c + hw, g1, g1 + 2.7, 3.02, 3.14, '#c8cdd0')
    for q in np.linspace(c - hw, c + hw, int(hw * 2 / 1.05) + 1): FR.box('paint', q - .035, q + .035, g1 + 2.56, g1 + 2.68, 0, 3.1, '#c8cdd0'); q < c + hw - .5 and FR.box('paint', q + .9, q + .94, g1 + 2.68, g1 + 2.76, .8, 1.5, '#e6e9ea')
for q in (-14.13, -4.71, 4.71, 14.13): pier(FR, C0 + q, TD - .9, 3.1)
for q in np.arange(-28.26, 28.3, 9.42): pier(FR, C0 + q, 0.6, 3.3); abs(q) > 20 and pier(FR, C0 + q, TD - 1.4, 3.3)
for s_ in (SW, NE):
    a, b = (0, s_.L - 1) if s_ is SW else (1, s_.L); w = s_.L / (nS + 1); s_.box('rib', a, b, -w + .2, -w + 1.5, 3.0, 5.35); s_.quad('gran', (a, -w + .3, DK), (b, -w + .3, DK), (b, gd, DK), (a, gd, DK)); s_.face('glassd', a, b, -w - .9, 0, 3.2); s_.face('lobby', a, b, -w - 2.4, -.2, 3.2, '#a89c84'); [s_.box('paint', q - .04, q + .04, -w - .95, -w - .8, 0, 3.2, '#8d9396') for q in np.arange(a + .5, b, 1.5)]; [pier(s_, q, -w + .6, 3.1) for q in np.arange(w * 1.5, s_.L - 1, w * 2)]
NE.box('paint', 9.2, 15.6, -W_ + 1.5, -W_ + 1.58, 3.15, 3.2, '#3a3f42'); NE.sign('s_hae2', 11.0, -W_ + 1.53, 3.75, .95)
# 지붕: 태양광 11줄, 피뢰침, 설비
roofp(B, Polygon(HP), h_(YT - .95), 'conc', '#eeebe4'); BK.face('rib', 0, BK.L, 0, 0, YT); BK.face('conc', BK.L, 0, -.4, YT - 1, YT)
for k in range(11): c = FR.xz(4.3 + k * 6.2, -17.5); panel(B, c, FR.o, 13.4 * S, 1.3 * S, h_(YT - .45), .6)
for q, e in ((.25, -.25), (FR.L / 2, -.8), (FR.L - .25, -.25)): B.bar('steel', FR.p(q, e, YT), FR.p(q - .35, e, YT + 3.5), .035, n=5)
prism(B, AUD, h_(YT - 1), h_(26.4), 'towerc', 'conc', tcol='#a99d88'); prism(B, FLY, h_(8), h_(31), 'towerc', 'conc', tcol='#d9d6cd'); wall(LineString(list(FLY.exterior.coords)), .7, .6, C(h_(31)), 'towerc', 14, T_=B)
TWR = Side(*N((3391.5, 294), (3364.6, 320))) if Polygon(FLY).exterior.distance(Point(N((3378, 307))[0])) < 2 else None
TWR = TWR if (TWR.xz(5, 3) - np.array(FLY.centroid.coords[0])) @ TWR.o > (TWR.xz(5, 0) - np.array(FLY.centroid.coords[0])) @ TWR.o and not FLY.contains(Point(TWR.xz(TWR.L / 2, 1))) else Side(*N((3364.6, 320), (3391.5, 294)))
TWR.sign('s_logo', TWR.L * .245, .12, 27.0, 3.5, 3, .25, w=4.67); TWR.sign('s_roof', TWR.L * .66, .12, 27.2, 2.75, 4, .28)
TW2 = Side(*N((3364.6, 320), (3417.5, 378))); TW2 = TW2 if not FLY.contains(Point(TW2.xz(TW2.L / 2, 1))) else Side(*N((3417.5, 378), (3364.6, 320)))
for q in (4.0, TW2.L - 4): [TW2.box('paint', q - .45, q + .45, .02, .1, y_, y_ + .9, '#26292b') for y_ in (26.8, 29.0)]
# 처마 글자(오른쪽)와 테라스 글자
lean_ = 1.25 * 1.5 / 3.2; FR.sign('s_roof', C0 + 23.2, -.3, 21.95, 1.55, 4, .22, .35); FR.sign('s_logo', C0 + 17.9, -.3, 21.9, 2.3, 3, .22, .5); FR.sign('s_hae', C0 + .05, TD + .88, 4.25, .62); FR.sign('s_yun', C0 - 8.9, TD + .88, 4.3, .52)
# ══ 달오름극장·뒤채 ══ 원반 머리를 얹은 둥근 기둥이 둘씩 선다
DP_ = [np.array(p) for p in N((3344.4, 315.4), (3302, 272), (3345.4, 228.8), (3395.4, 279.8))]; BP_ = [DP_[3]] + [np.array(p) for p in N((3413.6, 261.5), (3479, 329.8), (3456, 359.6))]
dT, dB, dC, dK, RI_ = 15.8, 13.2, 12.5, 3.7, 3.7; DH = (.08, .16, .25, .34, .55, .64, .73, .82, .91)
def rcol(sd, c, d, y0, y1, r=.46): sd.loft('colc', [disc(c, d, r * 1.06, y0), disc(c, d, r, y1 - .6)], '#efe2cf', False); sd.loft('colc', [disc(c, d, r * 1.25, y1 - .62, 8), disc(c, d, r * 2.9, y1 - .28, 8), disc(c, d, r * 2.9, y1, 8)], '#d8c7ac', False); [sd.loft('paint', [disc(c, d, r * 1.07, y), disc(c, d, r * 1.07, y + .05)], '#8f7d66', False) for y in np.arange(y0 + 1.5, y1 - 1, 1.5)]
def round_hall(sd, n, corner0, corner1, glass=True, pair=True, cafe=True):
    L, gdD = sd.L, -RI_ - 1.5; w = eave(sd, n, dB, dT, .9, .5, 2.2, dC, deep=10, flat=(.2, .31)); cs = [w * (k + 1) for k in range(n)]
    for c in cs: [rcol(sd, c + e, -RI_, dK, dC) for e in ((-.85, .85) if pair else (0,))]
    if corner1: rcol(sd, L - RI_, -RI_, dK, dC)
    a, b = (RI_ + 1.5 if corner0 else .5), (L - RI_ - 1.5 if corner1 else L - .5); ks = np.linspace(a, b, max(2, round((b - a) / 3.25)) + 1)
    for q0, q1 in zip(ks, ks[1:]):
        if glass: glaze(sd, q0, q1, gdD, dK, dC, DH, (.0, .5), 'glasst', hh=.1, hd=.14)
        else: sd.face('redbr', q0, q1, gdD, dK, dC); [sd.box('paint', (q0 + q1) / 2 - .8, (q0 + q1) / 2 + .8, gdD, gdD + .08, y_, y_ + 1.3, '#d8d5cb') or [sd.face('glassd', (q0 + q1) / 2 + e - .35, (q0 + q1) / 2 + e + .35, gdD + .1, y_ + .12, y_ + 1.18) for e in (-.38, .38)] for y_ in (5.4, 9.2)]
    if glass: sd.face('woodw', a, b, gdD - 5, dK, dC, '#f0d9b0'); [sd.box('conc', a, b, gdD - 5, gdD - .8, y_ - .3, y_, '#d9d2c2') for y_ in (7.9,)]; [sd.box('paint', a, b, gdD - 2, gdD - 1.9, y_, y_ + .1, '#fff0cc') for y_ in (7.3, 12.0)]
    sd.quad('gran', (0, -.9, dK), (L, -.9, dK), (L, gdD - 5, dK), (0, gdD - 5, dK)); sd.box('rib', 1.2 if corner0 else 0, L - 1.2 if corner1 else L, -1.5, -1.2, 2.3, 4.75, back=True); sd.quad('conc', (0, gdD, 2.4), (L, gdD, 2.4), (L, -1.2, 2.4), (0, -1.2, 2.4), '#a59a86')
    gl = 'glassg' if cafe else 'redbr'; sd.face(gl, 1, L - 1, -RI_ - .2, 0, 2.4); cafe and (sd.face('lobby', 1, L - 1, -RI_ - 2.5, -.2, 2.4, '#e2cda2'), [sd.box('paint', q - .05, q + .05, -RI_ - .25, -RI_ - .1, 0, 2.4, '#4a4640') for q in np.arange(1, L - .9, 1.6)]); [pier(sd, q, -RI_ + .5, 2.4, .6, .5) for q in np.arange(3.2, L, 6.5)]
    return w
D0, D1, D2_ = (Side(DP_[i], DP_[i + 1]) for i in range(3)); round_hall(D0, 5, False, True); round_hall(D1, 5, True, True); round_hall(D2_, 6, True, False, False, False, False)
D1.sign('s_dal', D1.L * .74, -.55, 14.0, 1.5, 4, .2, .3); roofp(B, DAL, h_(dT - .9), 'conc', '#e6e6e6'); prism(B, DALR, h_(dT - 1), h_(19.4), 'towerc', 'conc', tcol='#f0f0ee')
K0, K1 = Side(BP_[0], BP_[1]), Side(BP_[1], BP_[2]); round_hall(K0, 2, False, True, False, False, False); round_hall(K1, 8, True, False, False, False, False); roofp(B, BAK, h_(dT - .9), 'grass', '#8d8a78'); Side(BP_[2], BP_[3]).face('redbr', 0, Side(BP_[2], BP_[3]).L, 0, 0, dT)
prism(B, ANX, t0, h_(9.6), 'redbr', 'turf', tcol='#a9b89a'); prism(B, ANX.buffer(.6, join_style=2), h_(9.6), h_(11.0), 'rib', cap=False); flat('conc', ANX.buffer(.6, join_style=2), C(h_(9.6)), 0, '#a59a86', up=False, T_=B)
def ring_sides(poly, y0=None):                          # 윤곽의 변마다 바깥을 보는 Side
    c = np.array(shapely.geometry.polygon.orient(poly).exterior.coords); o = []
    for a, b in zip(c, c[1:]):
        if np.hypot(*(b - a)) < 1: continue
        q = Side(a, b, y0); q = q if not poly.contains(Point(q.xz(q.L / 2, .3))) else Side(b, a, y0); o.append(q)
    return o
def winrow(sd, d, y0, y1, pitch=3.2, w=.75, rows=1):    # 길쭉한 창 줄
    n = max(1, int(sd.L / pitch))
    for k in range(n):
        c = sd.L * (k + .5) / n
        for r in range(rows): a, b = y0 + (y1 - y0) * r / rows + .15, y0 + (y1 - y0) * (r + 1) / rows - .15; sd.box('paint', c - w - .1, c + w + .1, d, d + .09, a - .1, b + .1, '#c9c2b0'); [sd.face('glassd', c + e - w / 2 + .05, c + e + w / 2 - .05, d + .11, f0, f1) for e in (-w / 2, w / 2) for f0, f1 in ((a, (a + b) / 2 - .03), ((a + b) / 2 + .03, b))]
for s_ in ring_sides(ANX): s_.L > 8 and winrow(s_, .02, 1.2, 8.8, rows=2)
for p, hx, hz in ((N((3452, 340))[0], 5, 3), (N((3462, 333))[0], 4, 2.2)): B.box('metal', (X(p[0]), Z(p[1])), (1, -1), hx, hz, h_(dT - 1) / S, h_(dT + 2.4) / S, col='#9fb4c4')
# ══ 하늘극장: 둥근 금속 지붕, 팔각 머리 기둥, 유리블록 벽 ══
cx, cz = SKC; R0 = 30.8 / S; HPt = lambda r, t, y: V(cx + r * S * cos(t), cz + r * S * sin(t), h_(y))
def lathe(m, prof, n=72, col=None, uvk=None):
    acc = 0.
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        l = hypot(r1 - r0, y1 - y0)
        for i in range(n): a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; B.quad(m, HPt(r0, b, y0), HPt(r0, a, y0), HPt(r1, a, y1), HPt(r1, b, y1), uv=None if not uvk else ((i / uvk, acc), ((i + 1) / uvk, acc), ((i + 1) / uvk, acc + l / 2.4), (i / uvk, acc + l / 2.4)), col=col)
        acc += l / 2.4
RW, BH = R0 - 3.3, 4.2                                  # 유리블록 벽의 반지름, 아래 콘크리트 벽 높이
lathe('conc', [(RW + .7, -.3), (RW + .7, BH)], col='#c4bdb0'); lathe('conc', [(RW + .7, BH), (RW - .2, BH)], col='#b5aea0')
lathe('paint', [(RW - .1, 9.35), (R0 - 1.6, 9.2), (R0 - .5, 9.25)], col='#9aa2ab'); lathe('seam', [(R0 - .5, 9.25), (R0 - .12, 9.45), (R0, 9.8), (R0 - .1, 10.15), (R0 - .45, 10.4)], uvk=4, col='#c2cad4'); lathe('seam', [(R0 - .45, 10.4), (R0 - 4, 11.0), (R0 - 7.5, 11.5), (R0 - 9.6, 11.75)], uvk=4); lathe('seam', [(R0 - 9.6, 11.75), (R0 - 9.6, 12.45)], col='#9aa4b0', uvk=4); lathe('seam', [(R0 - 9.6, 12.45), (R0 - 13, 13.0), (1.8, 13.55)], uvk=6, col='#d6dee6'); lathe('paint', [(1.8, 13.55), (1.8, 14.1), (0., 14.3)], 24, '#5a626b')
for a in np.linspace(0, 2 * pi, 37)[:-1]: B.bar('metal', HPt(R0 - .5, a, 10.45), HPt(R0 - 9.5, a, 11.82), .06, '#b9c3cd', 4)
NB = 18
for i in range(NB):
    a0, a1 = 2 * pi * i / NB, 2 * pi * (i + 1) / NB; p0, p1 = (np.array((cx + RW * S * cos(a), cz + RW * S * sin(a))) for a in (a0, a1)); q = Side(p0, p1); q = q if (q.o @ (p0 - np.array(SKC))) > 0 else Side(p1, p0); L = q.L
    q.face('paint', 0, L, 0, BH, 9.35, '#8ba0a4'); q.box('lattice', .05, L - .05, 0, .12, 8.3, 9.3); q.box('paint', .05, L - .05, 0, .16, 8.16, 8.3, '#5f7f86')
    g0, g1_ = (L * .2, L * .8) if i % 2 else (L * .3, L * .7); q.face('gblock', g0, g1_, .06, BH + .25, 8.16); [q.box('paint', e - .05, e + .05, 0, .17, BH + .2, 8.2, '#54757c') for e in np.linspace(g0, g1_, 4 if i % 2 else 3)]; [q.box('paint', g0, g1_, 0, .15, y_, y_ + .09, '#54757c') for y_ in (BH + .2, 6.2)]; c = (g0 + g1_) / 2 + .5; q.box('paint', c - .35, c + .35, .05, .13, 6.9, 7.45, '#dfe6e4')
    [q.box('paint', e - .02, e + .02, 0, .05, BH, 8.2, '#73898e') for e in (L * .1, L * .9)]
    a = a0; c0 = np.array((cx, cz)) + np.array((cos(a), sin(a))) * (RW + .55) * S; k = Side(c0 - q.u, c0 + q.u); k.loft('colc', [disc(k.L / 2, 0, .42, BH - .2), disc(k.L / 2, 0, .42, 7.5)], '#9aa6ad', False); k.loft('conc', [disc(k.L / 2, 0, .5, 7.45, 8), disc(k.L / 2, 0, .95, 7.75, 8), disc(k.L / 2, 0, .95, 8.3, 8)], '#b3b4b0', True); k.loft('colc', [disc(k.L / 2, 0, .7, 8.3), disc(k.L / 2, 0, .74, 9.3)], '#8d99a1', False)
# 광장 쪽 앞벽: 검은 간판 띠, 색 상자, 타일 벽, 화단
dv = np.array(N((3250, 342))[0]) - SKC; dv /= np.hypot(*dv); fc = np.array(SKC) + dv * (RW + 1.9) * S; fu = np.array((-dv[1], dv[0])); SK = Side(fc - fu * 9 * S, fc + fu * 9 * S); SK = SK if SK.o @ dv > 0 else Side(fc + fu * 9 * S, fc - fu * 9 * S)
SK.box('conc', 0, 18, -5.5, 0, -.3, 4.2, '#c9c2b4'); SK.box('paint', -.3, 18.3, -5.6, .18, 4.2, 5.25, '#171617'); SK.face('s_sky', .3, 9.75, .2, 4.22, 5.23, None, ((0, 1), (1, 1), (1, 0), (0, 0)), G)
SK.box('granp', 2.2, 17.6, 0, .9, -.2, .95, '#c9c4ba'); SK.box('paint', 8.9, 17.4, 0, .1, 1.1, 3.5, '#4a4f55'); SK.face('s_mural', 9.0, 17.3, .12, 1.2, 3.4, None, ((0, 1), (1, 1), (1, 0), (0, 0)), G)
for q, y_, z_, c in ((1.9, 2.6, .62, '#d9a93c'), (4.0, 3.1, .34, '#34477e'), (5.6, 1.75, .52, '#2b2a72'), (2.4, 1.35, .34, '#1d7a5e'), (4.1, 1.05, .56, '#a3202c'), (8.2, 3.45, .5, '#d9a93c'), (11.6, 3.6, .3, '#4a2340'), (14.6, 3.6, .34, '#b02634')): SK.box('paint', q - z_ / 2 - .05, q + z_ / 2 + .05, 0, .22, y_ - .05, y_ + z_ + .05, '#8b8f90'); SK.box('paint', q - z_ / 2, q + z_ / 2, .2, .26, y_, y_ + z_, c)
for q, w, h, k in ((1.9, 2.2, 2.9, 's_b1'), (6.4, 1.75, 3.15, 's_b2'), (13.2, 4.4, 3.2, 's_b3')): SK.face(k, q - w / 2, q + w / 2, -.22, 5.35, 5.35 + h, None, ((0, 1), (1, 1), (1, 0), (0, 0)), G)
# ══ 정자 건물 둘·광장 작은 건물 둘 ══
for g in (EG1, EG2): y = float(np.ravel(fPARK(0, g.centroid.y))[0]); prism(B, g.buffer(-2.2), y, y + 5.4, 'glassd', cap=False); prism(B, g.buffer(-5), y, y + 5.4, 'lobby', cap=False); [s_.box('paint', -.04, .04, 0, .1, 0, 5.4 / S, '#8d9396') for s_ in ring_sides(g.buffer(-2.2), y)]; prism(B, g, y + 5.4, y + 6.6, 'metalp', 'conc', tcol='#dcdcd8'); flat('conc', g, C(y + 5.4), 0, '#c9c8c2', up=False, T_=B)
for g, h in ((PAV1, 4.4), (PAV2, 3.6)):
    prism(B, g, T, h_(h), 'granp' if g is PAV1 else 'glassd', 'conc'); g is PAV2 and prism(B, g.buffer(-3), T, h_(h), 'lobby', cap=False)
    for s_ in ring_sides(g, T): [s_.box('paint', q - .04, q + .04, 0, .1, 0, h, '#5a5f63') for q in np.arange(0, s_.L + .1, 1.5)] if g is PAV2 else winrow(s_, .02, .6, 3.6, 2.6)
prism(B, PAV2.buffer(1.1, join_style=2), h_(3.6), h_(4.1), 'metalp', 'conc'); flat('conc', PAV2.buffer(1.1, join_style=2), C(h_(3.6)), 0, '#c9c8c2', up=False, T_=B)
# ══ 공연예술박물관(별관) ══ 크림색 처마가 기둥마다 아래로 내려오고, 뒤는 붉은 벽돌과 세로 창
mh = lambda m: TM + m * S; ms = [np.array(p) for p in N((3327.9, 133.0), (3204.7, 141.5))]; u = (ms[1] - ms[0]) / np.hypot(*(ms[1] - ms[0])); MP = PG((3272, 135), (3259.5, 135), (3259.5, 151.5), (3272, 151.5))
MF = Side(ms[0], ms[1], TM); nM = 15; wM = MF.L / nM; mT, mB = 10.6, 8.3; core = MUS.difference(LineString([ms[0] - u * 9, ms[1] + u * 9]).buffer(3.0 * S, cap_style=2)); core = big(core)
prism(B, core, TM - .2, mh(mB + .2), 'redbr', 'conc', tcol='#e6dfd0'); prism(B, MUSB, TM - .2, mh(8.6), 'redbr', 'conc', tcol='#c9cac9'); flat('conc', MUS, C(mh(mB + .1)), 0, '#8f8570', up=False, T_=B); flat('conc', MUS.buffer(.7, join_style=2), C(mh(mT - .25)), 0, '#e6dfd0', T_=B)
def dovetail(s_, n, mat='cream'):                       # 처마: 기둥마다 사다리꼴로 내려온다
    w = s_.L / n; s_.box(mat, -.45, s_.L + .45, -.1, .45, mB + .55, mT, back=True); s_.box('paint', -.5, s_.L + .5, -.2, .6, mT, mT + .14, '#8fb4bd'); s_.quad('conc', (0, -.1, mB + .55), (s_.L, -.1, mB + .55), (s_.L, .45, mB + .55), (0, .45, mB + .55), '#a89e80')
    for k in range(n + 1): c = k * w; a, b, y0, y1 = .48, .8, mB - .25, mB + .56; s_.quad(mat, (c - a, .45, y0), (c + a, .45, y0), (c + b, .45, y1), (c - b, .45, y1)); s_.quad(mat, (c - a, -.1, y0), (c - a, .45, y0), (c - b, .45, y1), (c - b, -.1, y1), '#cfc7a4'); s_.quad(mat, (c + a, .45, y0), (c + a, -.1, y0), (c + b, -.1, y1), (c + b, .45, y1), '#cfc7a4'); s_.quad(mat, (c - a, -.1, y0), (c + a, -.1, y0), (c + a, .45, y0), (c - a, .45, y0), '#a89e80')
dovetail(MF, nM)
for s_ in ring_sides(MUS, TM): (s_.o @ MF.o < .9 and s_.L > 4) and dovetail(s_, max(1, round(s_.L / wM)))
for s_ in ring_sides(core, TM):
    front = s_.o @ MF.o > .95 and s_.L > 30
    if front: MW = s_
    elif s_.L > 4: n = max(1, round(s_.L / 2.65)); [(s_.box('conc', s_.L * (k + .5) / n - .95, s_.L * (k + .5) / n + .95, 0, .1, 0, mB, '#b1a78f'), s_.box('conc', s_.L * (k + .5) / n - 1.1, s_.L * (k + .5) / n - .9, 0, .3, 0, mB, '#9d937c'), s_.box('conc', s_.L * (k + .5) / n + .9, s_.L * (k + .5) / n + 1.1, 0, .3, 0, mB, '#9d937c'), [s_.face('glassd', s_.L * (k + .5) / n - .7, s_.L * (k + .5) / n + .7, .14, a_, b_) for a_, b_ in ((.9, 3.3), (5.0, 7.2))], [s_.box('paint', s_.L * (k + .5) / n + e - .03, s_.L * (k + .5) / n + e + .03, .1, .2, a_, b_, '#b98b54') for e in (-.7, 0, .7) for a_, b_ in ((.9, 3.3), (5.0, 7.2))]) for k in range(n)]
off = float((MW.a - MF.a) @ MF.u / S); dW = float((MW.a - MF.a) @ MF.o / S); E0, E1 = 6, 9      # 가운데 세 칸이 입구
for k in range(nM + 1):
    for e in ((-.55, .55) if k in (E0, E1) else (0,)): MF.loft('colc', [disc(min(max(k * wM + e, .5), MF.L - .5), -.45, .36, -.2), disc(min(max(k * wM + e, .5), MF.L - .5), -.45, .33, mB + .2)], '#d2c8b0', False)
for k in range(nM):
    if E0 <= k < E1: continue
    for c in (k * wM + wM * .27, k * wM + wM * .73):     # 세로 창: 황토색 틀, 아래는 창살
        if not (off + .9 < c < off + MW.L - .9): continue
        MF.box('conc', c - .68, c + .68, dW, dW + .1, 0, mB, '#b1a78f'); [MF.box('conc', c + e - .11, c + e + .11, dW, dW + .36, 0, mB, '#9d937c') for e in (-.74, .74)]
        for a_, b_, n_ in ((.9, 3.3, 9), (5.0, 7.2, 1)): MF.face('glassd', c - .56, c + .56, dW + .14, a_, b_); [MF.box('paint', c + e - .03, c + e + .03, dW + .1, dW + .2, a_, b_, '#b98b54') for e in (-.56, 0, .56)]; [MF.box('paint', c - .59, c + .59, dW + .1, dW + .2, y_ - .03, y_ + .03, '#b98b54') for y_ in (a_, (a_ + b_) / 2, b_)]; n_ > 1 and [MF.box('paint', q - .015, q + .015, dW + .24, dW + .27, a_ + .1, b_ - .1, '#d6d2c6') for q in np.linspace(c - .5, c + .5, n_)]
a, b = E0 * wM + .9, E1 * wM - .9; dE = -.95; MF.box('cream', a - 1.6, b + 1.6, dW, dE + .45, 3.0, 5.15, back=False); MF.face('glassg', a, b, dE, 5.15, mB + .2); MF.face('paint', a, b, dE - .5, 5.15, mB + .2, '#b4c0c2'); [MF.box('paint', q - .04, q + .04, dE - .04, dE + .08, 5.15, mB + .2, '#3c4143') for q in np.linspace(a, b, 7)]; [MF.box('paint', a, b, dE - .04, dE + .08, y_, y_ + .07, '#3c4143') for y_ in (6.5, 7.3)]
MF.face('glassd', a, b, dE - .5, 0, 3.0); MF.face('lobby', a, b, dE - 1.6, 0, 3.0, '#9a9484'); [MF.box('paint', q - .04, q + .04, dE - .55, dE - .4, 0, 3.0, '#8d9396') for q in np.linspace(a, b, 10)]; MF.box('paint', a, b, dE - .55, dE - .4, 2.2, 2.3, '#8d9396')
for q in (E0 * wM, E1 * wM): MF.box('paint', q - .5, q + .5, -.16, -.1, 2.0, 7.6, '#c9ced0')
[MF.face('s_b4', q - .46, q + .46, -.07, 2.05, 7.55, None, ((0, 1), (1, 1), (1, 0), (0, 0)), G) for q in (E0 * wM, E1 * wM)]; MF.sign('s_mus', (a + b) / 2 - 1.0, .47, 9.15, 1.05, 4, .2); MF.sign('s_byeol', 7.5 * wM, dE + .47, 3.6, .95, 4, .16)
prism(B, PG((3279, 107), (3250, 108), (3250.5, 118), (3279.6, 117)), mh(mT - .3), mh(mT + 2.2), 'metalp', 'conc', tcol='#f2f1ec')
for x0, x1, z in ((3320.5, 3290, 121), (3270, 3211, 127)): [panel(B, np.array(((-x0 - x1) / 2, z + k * 4.3)), (1, .045), (x0 - x1) / 2, 1.9, mh(mT + .6), .5) for k in (-1, 0, 1)]
# ══ 하늘자리 ══
prism(B, MECH, 40.2, 40.4 + 8 * S, 'glassd', 'grass', tcol='#8f8c78'); prism(B, MECH.buffer(-3), 40.2, 40.4 + 8 * S, 'lobby', cap=False); prism(B, MECH2, 40.2, 40.4 + 10 * S, 'towerc', 'turf'); wall(LineString(list(MECH.exterior.coords)), 1.3, 1.6, C(40.4 + 8 * S), 'metalp', 14, T_=B); prism(B, MECH.buffer(.5, join_style=2), 40.4 + 3.7 * S, 40.4 + 4.3 * S, 'metalp', 'paint')
for s_ in ring_sides(MECH, 40.4): [s_.box('paint', q - .05, q + .05, 0, .14, 0, 8, '#e1e0da') for q in np.arange(0, s_.L + .1, 1.6)]

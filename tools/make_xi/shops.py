# 금호로 쪽 상가·자이안센터 앞벽과 간판 — build.py가 이어서 실행한다. 좌표 s = 앞벽을 따라 서→동→(모퉁이)→남 거리(모델 m)
FL = N_IN.exterior; a0, a1 = FL.project(Point(R_(850, 455))), FL.project(Point(R_(1592, 893))); W1 = substring(FL, min(a0, a1), max(a0, a1)); 
if W1.length > FL.length / 2: W1 = LineString([*substring(FL, max(a0, a1), FL.length).coords, *substring(FL, 0, min(a0, a1)).coords[1:]])
if Point(W1.coords[0]).distance(Point(R_(850, 455))) > 30: W1 = LineString(W1.coords[::-1])
LS = W1.length / S; sx = lambda px, py=0: W1.project(Point(R_(px, py))) / S
def nrm(s): a, b = W1.interpolate(max(0, s * S - .3)), W1.interpolate(min(W1.length, s * S + .3)); L = hypot(b.x - a.x, b.y - a.y); return ((b.y - a.y) / L, -(b.x - a.x) / L)
def at3(s, o, y, n=None): p = W1.interpolate(s * S); n = n or nrm(s); return (X(p.x) + n[0] * o, y, Z(p.y) + n[1] * o)
gy = lambda s: (lambda p: Y(edge_h(p.x, p.y)))(W1.interpolate(s * S))
def wq(m, s0, s1, y0, y1, o=.05, col=None, uv=None):      # 앞벽에 붙는 면(밖에서 보아 왼쪽 = s1)
    n = nrm((s0 + s1) / 2); y0 = y0 if isinstance(y0, tuple) else (y0, y0); y1 = y1 if isinstance(y1, tuple) else (y1, y1); quad(m, at3(s1, o, y0[1], n), at3(s0, o, y0[0], n), at3(s0, o, y1[0], n), at3(s1, o, y1[1], n), uv, col)
def wb(m, s0, s1, y0, y1, o0, o1, col=None):              # 앞벽에 붙는 상자
    n = nrm((s0 + s1) / 2); f = Fr(OX, OZ); p = at3(s1, 0, 0, n); q_ = at3(s0, 0, 0, n); L = hypot(q_[0] - p[0], q_[2] - p[2]); f.o = (p[0], p[2]); f.c, f.s = (q_[0] - p[0]) / L, -(q_[2] - p[2]) / L; box3(m, f, 0, L, o0, o1, y0, y1, col, 'nsewtb'); return f
SLOT = {}; SHOP = '금호로 상가'; import signs as shopsigns
def sgn(k, s, w, h, y, o=.12, shop=None, frame=None):     # 앞벽 간판: 가운데 s, 바닥 y
    n = nrm(s); p0, p1 = at3(s + w / 2, o, 0, n), at3(s - w / 2, o, 0, n); put(k, p0, p1, n, w, h, y, shop)
def put(k, p0, p1, n, w, h, y, shop=None):
    m, u0, v0, u1, v1 = CELL[k]; quad(m, (p0[0], y, p0[2]), (p1[0], y, p1[2]), (p1[0], y + h, p1[2]), (p0[0], y + h, p0[2]), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    nm = ' '.join(' '.join(t[0].split()) for t in shopsigns.S[k][3]).replace('GS 25', 'GS25')[:26]; c = CELL2[k]
    SLOT.setdefault(k, dict(name=nm, shop=shop or SHOP, cell=list(c), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(float(v), 2) for v in ((p0[0] + p1[0]) / 2, y + h / 2, (p0[2] + p1[2]) / 2, *n)])
def fsign(k, f, a, b, w, h, y, side, shop=None):           # 자리표 f의 면에 붙이는 간판. side: 'w'=−a, 'e'=+a, 's'=+b, 'n'=−b 를 바라봄
    d = dict(s=((-1, 0), (0, 1)), n=((1, 0), (0, -1)), w=((0, -1), (-1, 0)), e=((0, 1), (1, 0)))[side]; (ax, bx), (na, nb) = d; p0, p1 = f(a + ax * w / 2, b + bx * w / 2, 0), f(a - ax * w / 2, b - bx * w / 2, 0); z = f(0, 0, 0); q_ = f(na, nb, 0); put(k, p0, p1, (q_[0] - z[0], q_[2] - z[2]), w, h, y, shop)
# ── 바탕 벽(석재) + 윗난간 ──
TOPW = YD + .95; N = int(LS / 4)
for i in range(N):
    a, b = LS * i / N, LS * (i + 1) / N; wq('gstone', a, b, (gy(a) - .5, gy(b) - .5), TOPW, .03, uv=None); n = nrm((a + b) / 2)
    quad('curb', at3(b, .12, TOPW, n), at3(a, .12, TOPW, n), at3(a, -.35, TOPW, n), at3(b, -.35, TOPW, n)); quad('gstone', at3(a, -.35, YD - .1, n), at3(b, -.35, YD - .1, n), at3(b, -.35, TOPW, n), at3(a, -.35, TOPW, n)); quad('rail', at3(b, -.1, TOPW, n), at3(a, -.1, TOPW, n), at3(a, -.1, TOPW + .8, n), at3(b, -.1, TOPW + .8, n), ((0, 1), (1, 1), (1, 0), (0, 0)))
    wb('paint', a, b, YD - .32, YD - .12, 0, .12, '#a09b95')
def col(s, w=.8, o=.55): wb('gstone', s - w / 2, s + w / 2, gy(s) - .4, TOPW + .5, 0, o); wb('paint', s - w / 2 - .25, s + w / 2 + .25, TOPW + .5, TOPW + .66, -.3, o + .25, '#4c4a49')
def step(s0, s1, b, dep=1.1):                             # 가게 바닥까지 오르는 계단
    g_ = min(gy(s0), gy(s1)); n = ceil((b - g_) / .17); 
    for i in range(n): wb('curb', s0, s1, g_ - .3, b - i * .17, 0, .28 + (i + 1) * min(.28, dep / max(1, n)))
def bay(px0, px1, two=True, glass='front', bandc='#8f8672'):
    s0, s1 = sx(px0, 520), sx(px1, 520); b = max(gy(s0), gy(s1)) + .08; H_ = YD - b; col(s0); wq('paint', s0 + .4, s1 - .4, b, b + 2.85, .06, '#1c1d1f'); wq(glass, s0 + .5, s1 - .5, b + .05, b + 2.7, .1, uv=((0, 1), ((s1 - s0) / 6, 1), ((s1 - s0) / 6, 0), (0, 0)))
    wb('paint', s0 + .4, s1 - .4, b + 2.85, b + 3.6, 0, .34, bandc)
    if two and H_ > 5.4: y1 = min(b + 6.2, YD - .5); wq('paint', s0 + .4, s1 - .4, b + 3.6, y1, .06, '#17181a'); wq(glass, s0 + .5, s1 - .5, b + 3.7, y1 - .15, .1, uv=((0, 1), ((s1 - s0) / 6, 1), ((s1 - s0) / 6, 0), (0, 0))); wb('paint', s0 + .4, s1 - .4, b + 3.6, b + 4.4, .3, .33, '#7f9690')
    return s0, s1, b, H_
mid = lambda t: (t[0] + t[1]) / 2
# ── 서쪽(공원 옆) → 동쪽 ──
SHOP = '금호로 상가(서쪽)'
for px in (862, 884): s = sx(px, 440); wq('paint', s, s + 2.2, gy(s) + 1.0, gy(s) + 2.0, .08, '#b9b4a6'); wq('paint', s + .1, s + 2.1, gy(s) + 1.1, gy(s) + 1.9, .1, '#4e6367')
A = bay(905, 930, False); wq('paint', A[0] + .5, A[1] - .5, A[2], A[2] + 2.7, .12, '#141416'); sgn('bdsv', A[0] + 1.3, .8, 2.7, A[2] + .1, .6); sgn('pyeonan', mid(A) + .1, 4.9, .7, A[2] + 3.8, .2)
B = bay(930, 958, False); sgn('gumhobest', mid(B), min(6.4, B[1] - B[0] - .8), 1.0, B[2] + 3.72, .2); sgn('gumhobestv', B[0] + .9, .7, 2.7, B[2], .6); sgn('jaibds', B[1] - 2.5, 3.5, .6, B[2] + 2.93, .4); sgn('gumhobestw', B[0] + 2.2, 2.3, .4, B[2] + 2.3, .16); sgn('gonga', B[1] - 1.25, 1.36, 1.9, B[2] + .12, .18); sgn('gongb', B[1] - 2.75, 1.36, 1.9, B[2] + .12, .18)
C_ = bay(958, 1000, False); sgn('essel', mid(C_), 6.6, 1.15, C_[2] + 3.72, .2); sgn('essel2', C_[1] - 3.4, 4.7, .72, C_[2] + 2.87, .4); sgn('jonghap', C_[0] + 2.4, 3.2, .62, C_[2] + 2.9, .4); sgn('careroom', C_[0] + .02, .76, 3.1, C_[2] + .1, .6)
for i, k in enumerate(('esselw3', 'esselw2', 'esselw1')): sgn(k, mid(C_) - .2 + i * 1.75, 1.6, 1.45, C_[2] + .15, .16)
D_ = bay(1000, 1046, True); sgn('ttuk', D_[0] + 1.1, .85, 3.5, D_[2] + .1, .62); sgn('salon', D_[0] + 1.1, .85, 2.6, D_[2] + 3.7, .62); sgn('ttuk2', mid(D_) + 1, 4.2, .74, D_[2] + 2.86, .4); sgn('salon2', mid(D_) + 1.4, 5.4, 1.05, YD - .2, .2)
ES = bay(1046, 1084, False); wq('paint', ES[0] + .5, ES[1] - .5, ES[2], ES[2] + 2.8, .13, '#101113'); sgn('nail', ES[0] + 1, .75, 2.4, ES[2] + .2, .62)
# 비스듬한 계단(1층 → 2층)
s0, s1 = ES[0] + 2, ES[1] - .8; n = 12
for i in range(n): a = s0 + (s1 - s0) * i / n; wb('curb', a, a + (s1 - s0) / n, ES[2] - .4, ES[2] + 2.6 * (n - i) / n, .14, 1.1)
step(ES[0] + .5, ES[1] - .5, ES[2])
SHOP = '금호로 상가(동쪽)'
E1 = bay(1084, 1130, True); wq('paint', E1[0] + .6, E1[1] - .6, E1[2], E1[2] + 2.75, .12, '#17181b')
for i in range(3): a = E1[0] + 1 + i * (E1[1] - E1[0] - 2) / 3; wq('front', a, a + (E1[1] - E1[0] - 2) / 3 - .25, E1[2] + .1, E1[2] + 2.6, .15, uv=((0, 1), (.5, 1), (.5, 0), (0, 0)))
w = E1[1] - E1[0]; sgn('anycar', mid(E1), min(9, w - 1.2), 1.05, E1[2] + 2.72, .42); sgn('anycar2', mid(E1), min(6.4, w - 3), .72, E1[2] + 3.82, .42); sgn('anycarv', E1[0] + .02, .72, 2.9, E1[2] - .1, .6); sgn('maroni', E1[1] - 3.7, 6.2, 2.7, TOPW - 2.9, .2)
G1 = bay(1130, 1158, True); sgn('engineoil', G1[0] + .02, .74, 2.9, G1[2] + .1, .6); sgn('gs25', mid(G1), min(6, G1[1] - G1[0] - .8), .95, G1[2] + 2.76, .42)
EN = bay(1158, 1192, True, bandc='#8d8472'); sgn('speech', mid(EN), min(7, EN[1] - EN[0] - 1), .8, EN[2] + 2.83, .42); sgn('midam', mid(EN), 4.2, .85, EN[2] + 4.0, .37); sgn('pharm', mid(EN) - .6, 5.6, 1.05, YD - .25, .2); sgn('kairos', EN[0] + .02, .74, 2.9, EN[2] + .3, .6); step(EN[0] + .5, EN[1] - .5, EN[2], 1.3)
ME = bay(1192, 1232, True); sgn('meat', mid(ME), min(6, ME[1] - ME[0] - 1), .9, ME[2] + 2.78, .42); sgn('refill', mid(ME) + .2, 4.4, .56, ME[2] + 2.18, .36); sgn('meatv', ME[0] + .02, .74, 3.8, ME[2] + .4, .6); sgn('jl', mid(ME) + .6, 4, .8, ME[2] + 4.0, .37); sgn('clinic', mid(ME), min(8.4, ME[1] - ME[0] - .6), 1.0, YD - .25, .2)
for i in range(4): a = ME[0] + 1 + i * (ME[1] - ME[0] - 2) / 4; wq('paint', a, a + 1.7, ME[2] + .2, ME[2] + 1.3, .14, ('#a5453a', '#b8614c', '#8f3a35', '#c27a5c')[i])
JH = bay(1232, 1262, True); sgn('jhair', mid(JH), min(5, JH[1] - JH[0] - 1), .8, JH[2] + 2.83, .42); col(JH[1])
# ── 정류장 뒤 석재벽 + 계단 ──
for px in (1290, 1322): s = sx(px, 540); g_ = gy(s); wq('paint', s, s + 5.4, g_ + 3.4, YD - 1.6, .07, '#3b3432'); wq('bandwin', s + .3, s + 5.1, YD - 3.4, YD - 1.9, .1, uv=((0, 1), (.74, 1), (.74, 0), (0, 0))); col(s - .6, .9)
# ── 자이안센터: 띠창 세 줄 ──
SHOP = '자이안센터·정문'; s0, s1 = sx(1352, 580), sx(1534, 660); n = round((s1 - s0) / 5.6)
for i in range(n):
    a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
    for k in range(4):
        y = YD - 2.35 - k * 2.95
        if y < max(gy(a), gy(b)) + .5: continue
        wq('bandwin', a, b, y, y + 1.5, .09, uv=((0, 1), (1, 1), (1, 0), (0, 0))); wb('paint', a, b, y - .38, y - .2, 0, .1, '#a8a39c')
    if i % 3 == 0: col(a, .7, .3)
# ── 모퉁이 붉은 벽돌 건물(데크 위로 한 층 솟음) ──
def prism(P, y0, y1, m, roof='gstone', cap=True):
    pl = Polygon(P); Q = list(pl.exterior.coords)[:-1]; Q = Q if Polygon(Q).exterior.is_ccw else Q[::-1]                # raw(z 아래) ccw → 밖에서 왼→오른
    for a, b in zip(Q, Q[1:] + Q[:1]): p, r = V3(a, 0), V3(b, 0); y_ = [min(y0(*b), y0(*a))] if callable(y0) else [y0]; quad(m, (r[0], y_[0], r[2]), (p[0], y_[0], p[2]), (p[0], y1, p[2]), (r[0], y1, r[2]))
    V, Tt = earcut(pl); t = TX[roof][1]
    for a, b, c in Tt:
        P3 = [V[i] for i in (a, b, c)]
        if (P3[1][0] - P3[0][0]) * (P3[2][1] - P3[0][1]) - (P3[1][1] - P3[0][1]) * (P3[2][0] - P3[0][0]) > 0: P3 = P3[::-1]
        tri(roof, *[(X(v[0]), y1, Z(v[1])) for v in P3], [(X(v[0]) / t[0], Z(v[1]) / t[1]) for v in P3])
KP = G_((1536, 560), (1680, 560), (1680, 742), (1592, 742), (1536, 706)).intersection(SITE.buffer(-.45, join_style=2)); TK = YD + 3.1; g0 = lambda x, z: Y(edge_h(x, z)) - .5
prism(list(KP.exterior.coords), g0, TK, 'brickh', 'gstone'); P = list(KP.exterior.coords); P = P if KP.exterior.is_ccw else P[::-1]
for a, b in zip(P, P[1:]):
    L = hypot(b[0] - a[0], b[1] - a[1]) / S
    if L < 2: continue
    f = Fr(*a, -atan2(b[1] - a[1], b[0] - a[0])); s_ = 1 if not KP.buffer(.1).contains(Point((a[0] + b[0]) / 2 + (b[1] - a[1]) / L * -.3, (a[1] + b[1]) / 2 + (b[0] - a[0]) / L * .3)) else -1
    bs = lambda o: (0, o) if s_ > 0 else (-o, 0)
    for k in range(5): y = TK - .3 - k * 3.0; y > Y(edge_h(*a)) and box3('paint', f, 0, L, *bs(.14), y, y + .22, '#8e8a86')
    if not SITE.buffer(-6).contains(Point((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)):
        for k in range(5):
            y = TK - 2.3 - k * 3.0
            if y > max(Y(edge_h(*a)), Y(edge_h(*b))) + 1:
                for j in range(max(1, int(L / 6))): u = (j + .5) * L / max(1, int(L / 6)); box3('paint', f, u - .55, u + .55, *bs(.12), y, y + 1.3, '#d5d2cc'); box3('paint', f, u - .45, u + .45, *bs(.16), y + .1, y + 1.2, '#58727a')
# 모퉁이 남쪽(금호로 내리막 쪽): 유리 계단실 · 검은 안쪽벽 · 흰 자이안센터 벽
c0 = sx(1592, 742); wq('bstone', c0 + .3, c0 + 9, gy(c0 + 9) - .5, YD + .6, .14); wq('front', c0 + 1.4, c0 + 6.4, YD - 4.6, YD - 1.9, .2); wq('front', c0 + 1.4, c0 + 6.4, YD - 8, YD - 5.6, .2)
wq('paint', c0 + .3, c0 + 9, gy(c0 + 5) + .1, gy(c0 + 5) + 2.6, .18, '#151517'); wb('lstone', c0 + 1, c0 + 9, gy(c0 + 5) - .5, gy(c0 + 5) + .7, .2, 1.5)
w0, w1 = c0 + 8.6, min(LS - 6, c0 + 27); wb('wstone', w0, w1, YD - 5.2, YD + 1.7, .1, 1.0); wq('paint', w0, w1, gy(w0) - .2, YD - 5.2, .12, '#2b2a2b')
for i in range(5): a = w0 + .8 + i * (w1 - w0 - 1) / 5; wq('front', a, a + 2.6, YD - 8.2, YD - 5.7, .18)
sgn('xi', w0 + 2.4, 3.2, 2.0, YD - 1.6, 1.06); sgn('xicenter', w0 + 8, 6.6, 1.1, YD - .3, 1.06); sgn('kids', w0 + 9.5, 7.2, .95, YD - 6.2, .3)
# ── 정문·주차장·하이리버·공원 간판(본체 GLB의 구조물에 붙는다) ──
fsign('xigate', gf, -.95, -6.2, 2.4, 1.2, yg + 5.22, 'w'); fsign('xigate2', gf, -.95, -.9, 7.4, 1.25, yg + 5.2, 'w'); fsign('pinout', pf, -.95, 0, 8.6, .8, ye + 3.6, 'w'); fsign('pinout2', GD, 0, .95, 8.4, .75, yd + 3.07, 's')
SHOP = '하이리버·공원'; fsign('hrp', PF, -.32, 0, 7.4, .85, yp + 2.95, 'w'); fsign('hrgate', WGF[0], 0, .09, 2.4, .34, WGF[1] + 1.25, 's'); fsign('hrgate', WGF[0], 0, -.09, 2.4, .34, WGF[1] + 1.25, 'n')
p = R_(1462, 1212); hy = Y(edge_h(*p)); f = Fr(*p, radians(65)); bar('paint', f(0, 0, hy - .2), f(0, 0, hy + 4.4), .14, '#6f8f96'); fsign('hrsign', f, 1.2, .05, 2.4, .75, hy + 3.5, 's'); fsign('hrsign', f, 1.2, -.05, 2.4, .75, hy + 3.5, 'n')
p = R_(672, 352); hy = Y(gh(*p)); f = Fr(*p, radians(20)); [bar('paint', f(a, 0, hy - .2), f(a, 0, hy + 1.9), .12, '#5b3d2a') for a in (-1.6, 1.6)]; fsign('park', f, 0, .07, 3.4, .68, hy + 1.1, 's'); fsign('park', f, 0, -.07, 3.4, .68, hy + 1.1, 'n')
# ── 주민센터(성동고딕) ──
SHOP = '주민센터'; js = lambda k, a, b, w, h, y, side: fsign(k, jf, a, b, w, h, yl + y, side)
js('jmgate', T1_ + 2.05, 6.97, 4.1, .8, 2.47, 's'); js('jmroof', 7.2, -6.62, 8.6, .99, 14.85, 'n'); js('jmlogoa', 12.35, -6.62, 1.32, 1.03, 14.82, 'n'); js('jmkiosk', KA, KB_ + .74, 2.2, .37, 2.42 + KY - yl, 's')
js('jmbook', (M0 + M1) / 2 + .2, 5.1, 6.0, .88, 2.55, 's'); js('jmvisit', 1.05, 7.12, 1.1, .55, 3.2, 's'); js('jmlogoc', 1.05, 7.12, .6, .54, 3.8, 's'); js('jmbanner', T1_ + 1.8, 6.25, 1.05, 4.56, 6.6, 's')
js('jmheight', T0_ - .34, -.55, 2.5, .44, -.88, 'w')
for b, h in ((-3.48, -1.68), (2.38, -.68)): [js('jmexit', a_, b_, .42, 1.08, h + .31, s_) for a_, b_, s_ in ((-17.16, b, 'w'), (-16.9, b + .26, 's'), (-16.9, b - .26, 'n'))]
SLOT['jmlogoa']['name'] = '성동구 로고(옥상)'; SLOT['jmlogoc']['name'] = '로고 자리(동주민센터)'
save(os.path.join(OUT, 'shops.glb'), 'GeumhoXiShops'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '앞벽 길이', round(LS, 1))

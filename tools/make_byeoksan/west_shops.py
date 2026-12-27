# 상가 길 건너(난계로·독서당로55길·독서당로51길 사이): 금호힐, 새마을금고, 금호연풍교회(+브런치카페·태광빌딩·수미 건물), 트리니엘
# 건물마다 GLB 하나. 바닥은 길 경사를 따라가고(가게 칸마다 그 자리 땅 높이), 윗층은 수평이다
AT = {}
class Wall:                                             # 밖에서 보아 왼쪽 p → 오른쪽 q 벽. u = 왼쪽 끝에서 m, y = 모델 높이
    def __init__(s, p, q): s.p = np.array((X(p[0]), Z(p[1]))); s.q = np.array((X(q[0]), Z(q[1]))); s.L = float(np.hypot(*(s.q - s.p))); s.d = (s.q - s.p) / s.L; s.n = np.array((-s.d[1], s.d[0]))
    def pt(s, u, y, o=0): v = s.p + s.d * u + s.n * o; return (float(v[0]), float(y), float(v[1]))
    def quad(s, m, u0, u1, y0, y1, o=.05, col=None, uv=None): quad(m, s.pt(u0, y0, o), s.pt(u1, y0, o), s.pt(u1, y1, o), s.pt(u0, y1, o), uv, col)
    def pic(s, m, *a, **k): s.quad(m, *a, uv=((0, 1), (1, 1), (1, 0), (0, 0)), **k)
    def sign(s, k, u0, u1, y0, y1, o=.1, back=None):
        if back: s.box('paint', u0, u1, y0, y1, 0, o - .02, back)
        a, b = s.pt(u0, 0, 0), s.pt(u1, 0, 0); sign(k, (a[0], a[2]), (b[0], b[2]), y0, y1, o)
    def box(s, m, u0, u1, y0, y1, o0, o1, col=None):     # 벽에서 튀어나온 상자(앞·옆·위·아래)
        P = lambda u, y, o: s.pt(u, y, o); quad(m, P(u0, y0, o1), P(u1, y0, o1), P(u1, y1, o1), P(u0, y1, o1), None, col); quad(m, P(u0, y0, o0), P(u0, y0, o1), P(u0, y1, o1), P(u0, y1, o0), None, col); quad(m, P(u1, y0, o1), P(u1, y0, o0), P(u1, y1, o0), P(u1, y1, o1), None, col); quad(m, P(u0, y1, o1), P(u1, y1, o1), P(u1, y1, o0), P(u0, y1, o0), None, col); quad(m, P(u0, y0, o0), P(u1, y0, o0), P(u1, y0, o1), P(u0, y0, o1), None, col)
    def g(s, u0, u1): return max(Y(gh((s.pt(u, 0, .6)[0]) * S + OX, (s.pt(u, 0, .6)[2]) * S + OZ)) for u in (u0, u1))      # 그 자리 땅
    def vsign(s, k, u, y0, y1, w=.9, o=.12):             # 벽에서 직각으로 나온 세로 간판(양면)
        s.box('paint', u - .1, u + .1, y0, y1, o, o + w, '#d8d8d6'); a, b = s.pt(u, 0, o), s.pt(u, 0, o + w); sign(k, (a[0], a[2]), (b[0], b[2]), y0, y1, .12); sign(k, (b[0], b[2]), (a[0], a[2]), y0, y1, .12)
    def shop(s, k, u0, u1, h=3.0, sh=.85, awn=None, door='shopf', stone=None):      # 가게 한 칸: 유리 + 간판 + 차양
        y = s.g(u0, u1); s.quad(door, u0 + .12, u1 - .12, y, y + h, .06); s.sign(k, u0, u1, y + h, y + h + sh, .22, '#4a4743') if k else None
        if awn: quad('paint', s.pt(u0 + .1, y + h - .5, 1.5), s.pt(u1 - .1, y + h - .5, 1.5), s.pt(u1 - .1, y + h, .2), s.pt(u0 + .1, y + h, .2), None, awn); quad('paint', s.pt(u1 - .1, y + h - .5, 1.5), s.pt(u0 + .1, y + h - .5, 1.5), s.pt(u0 + .1, y + h, .2), s.pt(u1 - .1, y + h, .2), None, awn); s.quad('paint', u0 + .1, u1 - .1, y + h - .8, y + h - .5, 1.5, awn)
        return y
    def wins(s, us, y, w=1.9, h=1.5, m='gwin', o=.07): [s.pic(m, u - w / 2, u + w / 2, y, y + h, o) for u in us]
def body(ps, y0, y1, m, roof='conc', par=.9, cap='#a5a3a0'):       # px 다각형(위에서 시계 방향으로 봐서 벽이 밖을 본다) → 벽 목록
    Q = [R_(*p) for p in ps]; Q = Q if not Polygon(Q).exterior.is_ccw else Q[::-1]; W_ = [Wall(b, a) for a, b in zip(Q, Q[1:] + Q[:1])]; V, T = earcut(Polygon(Q)); c = Polygon(Q).centroid
    for i, w in enumerate(W_):
        if (w.pt(w.L / 2, 0, 1)[0] - X(c.x)) * w.n[0] + (w.pt(w.L / 2, 0, 1)[2] - Z(c.y)) * w.n[1] < 0: W_[i] = w = Wall(tuple(w.q * S + (OX, OZ)), tuple(w.p * S + (OX, OZ)))
        w.quad(m, 0, w.L, y0, y1 + par, 0); 
        if par: w.quad('paint', w.L, 0, y1, y1 + par, -.25, '#9a9893'); quad('paint', w.pt(0, y1 + par, .06), w.pt(w.L, y1 + par, .06), w.pt(w.L, y1 + par, -.3), w.pt(0, y1 + par, -.3), None, cap)
    for a, b, c_ in T:
        if (V[b][0] - V[a][0]) * (V[c_][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c_][0] - V[a][0]) > 0: b, c_ = c_, b
        P = [V3(V[i], y1) for i in (a, b, c_)]; t = TX[roof][1]; tri(roof, *P, [(v[0] / t[0], v[2] / t[1]) for v in P])
    return W_
def side(W_, dx, dz): return max(W_, key=lambda w: (w.n[0] * dx + w.n[1] * dz) * (1 if w.L > 1.5 else .5))       # 그쪽을 보는 벽
def done(name, ps):
    c = Polygon([R_(*p) for p in ps]).centroid; y = Y(gh(c.x, c.y)); o = (X(c.x), y, Z(c.y)); AT[name] = [round(c.x, 1), round(c.y, 1), round(gh(c.x, c.y), 2)]; ox_, oz_, oy_ = X(AT[name][0]), Z(AT[name][1]), Y(AT[name][2])
    for m, s in G.items(): s[0][:] = [(v[0] - ox_, v[1] - oy_, v[2] - oz_) for v in s[0]]
    save(os.path.join(OUT, name + '.glb'), name); G.clear(); keep_signs(name.replace('place_', ''))
lo = lambda ps: min(Y(gh(*R_(*p))) for p in ps) - 1.2
hi = lambda ps: max(Y(gh(*R_(*p))) for p in ps)
# ════ 금호힐 오피스텔: 석재 2층 + 흰 5층, 북서쪽 모퉁이 높은 탑 ════
A = [(1034, 1025), (1071, 1014), (1086, 1083), (1044, 1092)]; b = lo(A); y1 = hi(A); B2 = y1 + 8.6; TP = B2 + 14.6
body(A, b, B2, 'bstone', par=.5); IN = [(1035, 1026.5), (1070, 1016), (1085, 1082), (1045, 1090.5)]; W_ = body(IN, B2 + .3, TP, 'white')
_a, _b, _c, _d = [np.array(R_(*p)) for p in A]; ux = (_b - _a) / np.hypot(*(_b - _a)); uz = (_d - _a) / np.hypot(*(_d - _a)); tw = [_a - ux * .5 - uz * .5, _a + ux * 7.6 * S - uz * .5, _a + ux * 7.6 * S + uz * 8.4 * S, _a + uz * 8.4 * S - ux * .5]
def inv(q): from scipy.optimize import fsolve; return tuple(fsolve(lambda v: np.array(R_(*v)) - q, (1040, 1030)))
Tw = body([inv(q) for q in tw], b, TP + 6.2, 'white'); LW = body(A, b, B2, 'bstone', par=0) if 0 else None
tn, tww = side(Tw, 0, -1), side(Tw, -1, 0)
for w in (tn, tww):
    w.quad('bstone', 0, w.L, b, B2, .05); c = w.L / 2; w.quad('twin', c - .6, c + .6, B2 - 4, TP + 1.4, .09); w.box('white', c + 1.6, c + 3.2, B2 + 1, TP - .5, 0, .18); w.quad('paint', c + 1.8, c + 3.0, B2 + 1.6, TP - 1, .2, '#55585c'); w.sign('gh', w.L / 2 - 2.9, w.L / 2 + 2.9, TP + 3.9, TP + 5.6, .12); w.sign('ghe', w.L / 2 - 2.0, w.L / 2 + 2.0, TP + 3.0, TP + 3.8, .12); w.wins([1.3], TP + 1.2, .8, .8, 'kwin')
wW, wE, wS, wN = side(W_, -1, 0), side(W_, 1, 0), side(W_, 0, 1), side(W_, 0, -1)
def upper(w, us, lv):
    for k in range(5):
        y = B2 + 1.2 + k * 2.75; w.wins(us, y, 2.0, 1.45, 'gwin')
        for u in lv: w.box('paint', u - .62, u + .62, y - .2, y + 1.9, 0, .14, '#c6c8cb'); w.pic('louv', u - .5, u + .5, y - .1, y + 1.8, .16)
upper(wW, [u for u in np.arange(2.2, wW.L - 9.5, 3.1)], [u for u in (3.75, 9.95, 16.15) if u < wW.L - 9]) if (wW.pt(0, 0)[2] > wW.pt(wW.L, 0)[2]) else upper(wW, [u for u in np.arange(10.5, wW.L - 1, 3.1)], [u for u in (12.05, 18.25, 24.4) if u < wW.L - 1])
upper(wE, np.arange(2.5, wE.L - 1.5, 3.1), (4.05, 13.35, 22.65)); wS.wins([3, 8, 13], B2 + 7, 1.2, 1.2)
P_L = lambda A: [Wall(a, b_) for a, b_ in A]
BW = body(A, B2 - .02, B2, 'bstone', par=0); fW, fE = side(BW, -1, 0), side(BW, 1, 0); south = fW.pt(0, 0)[2] > fW.pt(fW.L, 0)[2]; U = lambda u: u if not south else fW.L - u           # u = 북쪽 끝에서
def fw(a, c): return sorted((U(a), U(c)))
g0 = fW.g(*fw(8, 12)); fW.box('paint', *fw(8.6, 12.2), g0, g0 + 3.6, 0, .35, '#2a2c2f'); fW.quad('louv', *fw(9.1, 11.7), g0, g0 + 2.6, .37); fW.sign('ghp', *fw(8.7, 12.1), g0 + 2.75, g0 + 3.45, .4)
for i, (a, c, k) in enumerate(((13, 18, 'rentp'), (18.4, 23.4, 'rentp'), (23.8, 27.6, 'meat'))): y = fW.g(*fw(a, c)); fW.quad('shopf', *fw(a, c), y, y + 3.1, .06); fW.sign(k, *fw(a + .8, c - .8), y + 1.0, y + 2.0, .12)
y = fW.g(*fw(28.6, 32)); fW.quad('paint', *fw(28.4, 32.4), y - .6, y + 2.3, .07, '#141516'); fW.sign('psign', *fw(29.8, 30.8), y + 2.4, y + 3.3, .1); [fW.box('paint', *fw(a, a + .15), y, y + 1.0, .1, 3.2, '#8d8f90') for a in (28.2, 32.5)]
for a, c in ((13, 19.6), (20.2, 26.2), (26.8, 31.8)): fW.quad('white', *fw(a, c), B2 - 3.6, B2 - .7, .06); fW.quad('twin', *fw(a + .3, c - .3), B2 - 2.7, B2 - 1.5, .09)
fW.sign('mirw', *fw(20.6, 25.6), B2 - 2.75, B2 - 1.4, .14); fW.sign('mir', *fw(15.5, 24.5), B2 - .55, B2 + .35, .2); fW.vsign('mirv', U(1.2), B2 + .8, B2 + 5.4); fW.vsign('han', U(1.2), B2 - 5, B2 + .2)
n = max(1, int(fE.L // 5.4)); ks = ['c947', 'chorok', 'rentp', 'c947', 'rentp', 'chorok'][:n]
for i in range(n): u = .6 + i * (fE.L - 1.2) / n; w5 = (fE.L - 1.2) / n; fE.shop(('c947', 'chorok')[i % 2] if i in (1, 2) else None, u + .2, u + w5 - .2, 3.0, .8); fE.quad('twin', u + .5, u + w5 - .5, B2 - 2.9, B2 - 1.2, .07)
done('place_금호힐', A)
# ════ 새마을금고: 파란 유리 + 은색 가로 날개, 북쪽 은색 판에 세로 글씨 ════
A1 = [(1045, 1106), (1071, 1101), (1075, 1121), (1050, 1126)]; A2 = [(1071, 1101), (1088, 1098), (1090, 1104), (1094, 1104), (1097, 1119), (1075, 1121)]; b = lo(A1 + A2); g1 = hi(A1[:1] + A1[3:]); F1 = g1 + 4.2; T1 = F1 + 20.5
W2 = body(A2, b, F1 + 14, 'blueg'); W1 = body(A1, b, T1, 'blueg')
for W_, top in ((W1, T1), (W2, F1 + 14)):
    for w in W_:
        for y in np.arange(F1 + 3.3, top, 3.3): w.box('paint', 0, w.L, y - .1, y + .1, 0, .28, '#c3c8cc')
        w.quad('paint', 0, w.L, b, F1, .04, '#2b2d30')
wf, wn, ws = side(W1, -1, 0), side(W1, 0, -1), side(W1, 0, 1); half = wn.L * .62; fr = wn.pt(0, 0)[0] < wn.pt(wn.L, 0)[0]; a, c = (0, half) if fr else (wn.L - half, wn.L)
wn.box('white', a, c, F1, T1 + 2.2, 0, .3); wn.sign('mgv', a + 1.6, a + 4.6, F1 + 3, T1 - .6, .36, None); wf.box('paint', 0, wf.L, T1 - 1.6, T1 + 2.0, 0, .3, '#26282b'); wf.sign('mg', .8, wf.L - .8, T1 - .9, T1 + 1.2, .36)
g = wf.g(0, wf.L); wf.shop(None, .6, wf.L * .45, 3.0); wf.shop(None, wf.L * .5, wf.L - .6, 3.0); wf.sign('atm', wf.L * .62, wf.L * .62 + 2.2, g + .4, g + 2.8, .16); wf.box('paint', -.3, wf.L + .3, F1 - 1.0, F1 + .2, 0, .8, '#1c1e20'); wf.sign('mgb', .2, wf.L - .2, F1 - .85, F1 + .05, .86); wf.sign('led', .2, wf.L - .2, F1 - 1.25, F1 - 1.0, .7)
[wf.box('conc', -.2, wf.L + .2, g - 1.2, g - .12 - i * .16, .3 + i * .32, .62 + i * .32) for i in range(3)]
wf.sign('study2', 1, 7, F1 + 4.3, F1 + 5.1, .34); wf.sign('pila', 1, 8, F1 + 2.0, F1 + 2.85, .34); w = side(W2, 0, -1); w.sign('dog', 1, min(w.L - .5, 7.5), F1 + .6, F1 + 1.6, .34)
done('place_금호로새마을금고', A1)
# ════ 금호연풍교회: 갈색 가로 널 4층, 가운데 큰 아치 ════
A = [(1051, 1134), (1080, 1128), (1100, 1206), (1084, 1217), (1061, 1193)]; b = lo(A); FL = [Y(gh(*R_(*p))) for p in A]; F1 = FL[0] + 4.0 + max(0, FL[4] - FL[0]) * .55; TP = F1 + 11.2
W_ = body(A, b, TP, 'siding'); wf, ws = side(W_, -1, 0), side(W_, -.6, .8)
for w in (wf, ws):
    for y in (F1 + 3.5, F1 + 7.0, F1 + 9.9): w.quad('paint', 0, w.L, y, y + .22, .04, '#4a2f3c')
n_ = wf.pt(0, 0)[2] < wf.pt(wf.L, 0)[2]; U = lambda a, c: (a, c) if n_ else (wf.L - c, wf.L - a); L = wf.L; ac = L * .54; ar = 3.5
for k in range(3): wf.wins([sum(U(u, u)) / 2 for u in (2.4, 6.4, 10.2) if u < ac - ar - 1.6] + [sum(U(u, u)) / 2 for u in (ac + ar + 2.3, ac + ar + 5.4, ac + ar + 8.3) if u < L - 1], F1 + .9 + k * 3.45, 1.9, 1.6, 'gwin' if k < 2 else 'kwin')
ay0 = F1 + .2; at_ = F1 + 9.6; a, c = U(ac - ar, ac + ar); wf.sign('stain', a, c, ay0, at_, .1); m_ = (a + c) / 2
for i in range(18):
    t0, t1 = pi * i / 18, pi * (i + 1) / 18; p = lambda t_, r: wf.pt(m_ - cos(t_) * r, at_ - ar + sin(t_) * r, .5); q = lambda t_, r: wf.pt(m_ - cos(t_) * r, at_ - ar + sin(t_) * r, 0); quad('conc', p(t0, ar), p(t1, ar), p(t1, ar + .6), p(t0, ar + .6)) if 0 else quad('conc', p(t0, ar + .6), p(t0, ar), p(t1, ar), p(t1, ar + .6)); quad('conc', q(t0, ar + .6), p(t0, ar + .6), p(t1, ar + .6), q(t1, ar + .6))
for s in (-1, 1): wf.box('conc', m_ + s * (ar + .3) - .3, m_ + s * (ar + .3) + .3, F1 - 3.6, at_ - ar, 0, .5)
wf.box('conc', a, c, F1 - .1, F1 + .15, 0, 1.1); [bar('paint', wf.pt(a, F1 + .3 + j * .4, 1.05), wf.pt(c, F1 + .3 + j * .4, 1.05), .06, '#8f9294') for j in range(3)]; [bar('paint', wf.pt(u, F1 + .1, 1.05), wf.pt(u, F1 + 1.1, 1.05), .04, '#8f9294') for u in np.linspace(a, c, 15)]
y = wf.g(a, c); wf.quad('paint', a, c, y, y + 2.6, .06, '#1e1512'); wf.sign('ypd', a + .3, c - .3, y + 2.6, y + 3.5, .16)
z = L - .4; wf.sign('yp', *U(z - 8.4, z), TP + .02, TP + .95, .16); wf.sign('eng', *U(1.2, 8.6), F1 + 6.1, F1 + 6.95, .14); wf.sign('soon', *U(1.6, 7.6), F1 + 9.6 + .4, F1 + 11.4, .14); wf.sign('some', *U(2.2, 7.6), F1 + 2.65, F1 + 3.6, .14); wf.vsign('somev', sum(U(.5, .5)) / 2, F1 + .3, F1 + 5.2); wf.vsign('ypv', sum(U(L - .5, L - .5)) / 2, F1 + 1.2, F1 + 7.2)
e = ac - ar - .7; [wf.shop(k, *U(e * i / 3 + .05, e * (i + 1) / 3 - .05), 2.7, .8, aw) for i, (k, aw) in enumerate((('clean', '#d9d9d4'), ('jyd', None), ('elin', '#e2dfd6')))]; s0 = ac + ar + .7; e = L - s0; [wf.shop(k, *U(s0 + e * i / 3 + .05, s0 + e * (i + 1) / 3 - .05), 2.7, .8, aw) for i, (k, aw) in enumerate((('nissi', None), ('sunine', '#7fb09a'), ('phone', None)))]
w_ = ws.pt(0, 0)[0] < ws.pt(ws.L, 0)[0]; U2 = lambda a, c: (a, c) if w_ else (ws.L - c, ws.L - a); e = ws.L
for k in range(3): ws.wins([sum(U2(e * f_, e * f_)) / 2 for f_ in (.17, .5, .83)], F1 + .9 + k * 3.45, 1.8, 1.5, 'gwin' if k < 2 else 'kwin')
[ws.shop(k, *U2(e * i / 3 + .05, e * (i + 1) / 3 - .05), 2.6, .85) for i, k in enumerate(('phone', 'bsb', 'ssal'))]; ws.vsign('bsbv', sum(U2(e - .3, e - .3)) / 2, F1 - .6, F1 + 1.6)
q = Polygon([R_(*p) for p in A]).centroid; cx, cz = X(q.x) - 4, Z(q.y); bar('paint', (cx, TP, cz), (cx, TP + 3.6, cz), .2, '#e9e4d6'); bar('paint', (cx, TP + 2.5, cz - 1), (cx, TP + 2.5, cz + 1), .2, '#e9e4d6'); box3('siding', Fr(q.x + 6, q.y - 14), -3, 3, -2.4, 2.4, TP, TP + 2.8)
# 태광빌딩(뒤쪽 연두 타일), PC방 간판이 걸린 골목
T_ = [(1106, 1182), (1118, 1170), (1157, 1201), (1141, 1226), (1122, 1212)]; b = lo(T_); g = hi(T_); W_ = body(T_, b, g + 12, 'gbrick')
for w in W_:
    for k in range(4): w.wins(np.arange(2, w.L - 1, 3.6), g + 1 + k * 3, 1.8, 1.4, 'gwin' if k else 'kwin')
w = side(W_, -.7, .7); w.sign('tk', .5, min(5, w.L), g + 3, g + 4, .12)
# 브런치카페: 밝은 돌판 + 검은 유리 가로 띠
C = [(1104, 1230), (1116, 1217), (1131, 1229), (1120, 1243)]; b = lo(C); g = hi(C); W_ = body(C, b, g + 9.4, 'lgran', par=1.2); w = side(W_, -.6, .8); L = w.L
w.quad('twin', 1.2, L - .3, g + 4.6, g + 9.2, .06); [w.box('conc', 1.0, L - .2, g + 4.5 + j * 1.15, g + 4.7 + j * 1.15, 0, .3) for j in range(5)]; fl_ = w.pt(0, 0)[0] < w.pt(L, 0)[0]; y = w.shop(None, .3, L - .3, 2.9, awn='#4a45a8'); w.sign('bru', .3, L * .72, y + 3.0, y + 4.5, .3, '#c9c6be')
p0, p1 = R_(1087, 1219), R_(1103, 1231); w = Wall(p0, p1); g = Y(gh(*p1)); w.box('paint', 0, w.L, g + 3.4, g + 4.9, -.2, 0, '#2c2a2b'); w.sign('pc', .1, w.L - .1, g + 3.45, g + 4.85, .05)
# 수미 건물
D_ = [(1122, 1244), (1133, 1231), (1140, 1238), (1131, 1252)]; b = lo(D_); g = hi(D_); W_ = body(D_, b, g + 12.6, 'lgran', par=.3, cap='#47555a'); w = side(W_, -.6, .8)
for k in range(1, 4): w.wins(np.linspace(1.5, w.L - 1.5, 2), g + .9 + k * 3.05, 1.7, 1.5, 'kwin')
w.shop(None, .2, w.L - .2, 2.7, awn='#33518f'); w.vsign('sumi', w.L - .5, g + 5, g + 9.4, 1.1)
done('place_금호연풍교회', A)
# ════ 트리니엘: 밝은 화강석 4층, 1층 거친 돌 + 초록 차양 ════
A = [(1138, 1259), (1152, 1241), (1168, 1254), (1171, 1284), (1167, 1282)]; b = lo(A); g = hi(A[:1]); F1 = g + 4.2; TP = F1 + 9.6; W_ = body(A, b, TP, 'lgran'); w = side(W_, -.6, .8); L = w.L; w_ = w.pt(0, 0)[0] < w.pt(L, 0)[0]; U = lambda a, c: (a, c) if w_ else (L - c, L - a)
for v in W_: v.quad('rough', 0, v.L, b, F1, .06); v.quad('conc', 0, v.L, F1, F1 + .15, .12)
for k in range(3):
    y = F1 + 1.0 + k * 3.15; w.wins([sum(U(L * f_, L * f_)) / 2 for f_ in (.14, .72)], y, 2.6, 1.5, 'kwin'); w.wins([sum(U(L * .43, L * .43)) / 2], y, 3.8, 1.5, 'kwin'); w.wins([sum(U(L * .92, L * .92)) / 2], y, 1.2, 1.4, 'kwin')
    for v in W_:
        if v is not w and v.L > 5: v.wins(np.arange(2.4, v.L - 1.5, 3.8), y, 1.8, 1.4, 'kwin')
def bay(a, c, k=None, h=2.7):
    y = w.g(*U(L * a, L * c)); w.quad('shopf', *U(L * a, L * c), y, y + h, .12); w.quad('paint', *U(L * a, L * c), y, y + .95, .14, '#26282d'); u0, u1 = U(L * a, L * c); col = '#6cbb4a'
    quad('paint', w.pt(u0, y + h - .55, 1.5), w.pt(u1, y + h - .55, 1.5), w.pt(u1, y + h + .05, .15), w.pt(u0, y + h + .05, .15), None, col); quad('paint', w.pt(u1, y + h - .55, 1.5), w.pt(u0, y + h - .55, 1.5), w.pt(u0, y + h + .05, .15), w.pt(u1, y + h + .05, .15), None, '#5aa53c'); w.quad('paint', u0, u1, y + h - .85, y + h - .55, 1.5, '#7cc85a')
    if k: n = len(k); [w.sign(q, u0 + (u1 - u0) * i / n + .1, u0 + (u1 - u0) * (i + 1) / n - .1, y + 1.0, y + 2.1, .2) for i, q in enumerate(k if w_ else k[::-1])]
    return y
y = bay(.02, .3); w.sign('tri', *U(-.1, L * .31), y + 2.75, y + 4.75, .5, '#26282b'); bay(.34, .66, ['art', 'face']); bay(.7, .86); bay(.89, .98); w.vsign('triv', sum(U(L - .3, L - .3)) / 2, F1 + 2.2, F1 + 6.6, 1.0)
done('place_트리니엘', A)
json.dump(AT, open(os.path.join(HERE, 'shops_at.json'), 'w'), ensure_ascii=False); print(AT)

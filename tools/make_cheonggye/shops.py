# 북쪽 상가(청계천로·무학로 모퉁이)와 서남쪽 상가(무학로) — build.py가 마지막에 실행한다
from shopsigns import shop_atlas, S as SIGNS
SLOT, _c = {}, shop_atlas()[1]; SHOP = '북쪽 상가'
def slot(k, w, h, p, n):                               # 간판 편집기용: 자리·실제 크기·보는 방향
    t = ''.join(q[0] for q in SIGNS[k][3]) if len(SIGNS[k][3]) > 2 and SIGNS[k][1] > 200 else ' '.join(q[0] for q in SIGNS[k][3][:2]); s = SLOT.setdefault(k, dict(name=' '.join(t.split()), shop=SHOP, cell=list(_c[k]), w=round(w, 2), h=round(h, 2), at=[])); s['at'].append([round(float(v), 2) for v in (*p, *n)])
class Wall:                                            # 벽면 자리표: s = 바깥에서 보아 왼쪽부터 m, e = 바깥으로
    def __init__(s, p0, p1): s.a = np.array(p0, float); d = np.array(p1, float) - s.a; s.L = np.linalg.norm(d); s.d = d / s.L; s.n = np.array((-s.d[1], s.d[0]))
    def p(s, a, y, e=0): q = s.a + s.d * a + s.n * e; return (q[0], y, q[1])
    def q(s, m, a, b, y0, y1, e=0, col=None, uv=None): quad(m, s.p(a, y0, e), s.p(b, y0, e), s.p(b, y1, e), s.p(a, y1, e), uv, col)
    def sg(s, k, a, b, y0, y1, e=.05, back='#4a4c50'):
        q0, q1 = s.a + s.d * a, s.a + s.d * b; sign(k, tuple(q0), tuple(q1), y0, y1, e); slot(k, b - a, y1 - y0, s.p((a + b) / 2, (y0 + y1) / 2), s.n)
        if e > .1: s.bx(a, b, y0, y1, 0, e - .02, back)
    def bx(s, a, b, y0, y1, e0, e1, col, m='paint'):
        P = s.p; quad(m, P(a, y0, e1), P(b, y0, e1), P(b, y1, e1), P(a, y1, e1), None, col); quad(m, P(a, y1, e1), P(b, y1, e1), P(b, y1, e0), P(a, y1, e0), None, col); quad(m, P(a, y0, e0), P(b, y0, e0), P(b, y0, e1), P(a, y0, e1), None, col)
        quad(m, P(a, y0, e0), P(a, y0, e1), P(a, y1, e1), P(a, y1, e0), None, col); quad(m, P(b, y0, e1), P(b, y0, e0), P(b, y1, e0), P(b, y1, e1), None, col)
    def awn(s, a, b, y, col, e=1.5, dr=.55):
        for f in (0, 1): z = [s.p(a, y - dr, e), s.p(b, y - dr, e), s.p(b, y, .05), s.p(a, y, .05)]; quad('paint', *(z if not f else z[::-1]), None, col)
        s.q('paint', a, b, y - dr - .22, y - dr, e, col)
    def win(s, a, b, y0, y1, n=2, col='#5b7d80'): s.q('paint', a - .07, b + .07, y0 - .07, y1 + .07, .03, '#d9dad6'); [s.q('paint', a + (b - a) * i / n + .03, a + (b - a) * (i + 1) / n - .03, y0, y1, .05, col) for i in range(n)]
def roofcap(P, y, m='roofg', col='#d0c6c0', h=.7):
    E, T = earcut(Polygon(P))
    for t in T:
        z = [E[j] for j in t]
        if (z[1][0] - z[0][0]) * (z[2][1] - z[0][1]) - (z[1][1] - z[0][1]) * (z[2][0] - z[0][0]) > 0: z = z[::-1]
        tri(m, *[(v[0], y, v[1]) for v in z], [(v[0] / 12, v[1] / 12) for v in z])
    parapet(P, y, col, h)
def bike(f, a, y, c):
    for b in (-.52, .52): O = [f(a, b + .32 * cos(t), y + .34 + .32 * sin(t)) for t in np.linspace(0, 2 * pi, 8)]; [bar('paint', O[i], O[i + 1], .04, '#1c1d1f') for i in range(7)]
    for p, q in (((-.52, .34), (.05, .8)), ((.05, .8), (.52, .34)), ((-.1, .4), (.3, .95)), ((-.1, .4), (-.2, .95))): bar('paint', f(a, p[0], y + p[1]), f(a, q[0], y + q[1]), .045, c)
    bar('paint', f(a - .22, .32, y + .98), f(a + .22, .32, y + .98), .035, '#333')
# ── 북쪽 상가 ──
px = [(630, 541), (882, 541), (882, 588), (630, 626)]; Q = [(X(a), Z(b)) for a, b in px]; y0 = Y(-45.3); HB = 10.6; yt = y0 + HB
N = Wall(Q[1], Q[0]); Ws = Wall(Q[0], Q[3]); So = Wall(Q[3], Q[2]); Ea = Wall(Q[2], Q[1]); L = N.L; F_y = lambda v: y0 + v
for w in (Ws, So, Ea): w.q('tilep', 0, w.L, y0 - 1.6, yt)
N.q('tilep', 0, L, y0 - 1.6, y0); N.q('tilep', 0, L, y0, yt)
for a, b in ((7.2, 20.5), (30, 50.5)): N.q('tileb', a, b, y0 + 9.0, yt, .03)
def steps(a, b, w, tops, N=N, side='b', y0=y0):                               # 계단꼴 유리벽
    n = round((b - a) / w); w = (b - a) / n
    for i in range(n):
        k = min(i, n - 1 - i) if side == 'b' else i if side == 'l' else n - 1 - i; h = tops[min(k, len(tops) - 1)]; u = i * w / 4.4; N.q('glass', a + i * w, a + (i + 1) * w, y0 + 4.5, y0 + h, .06, None, ((u, h / 4.4), (u + w / 4.4, h / 4.4), (u + w / 4.4, 4.5 / 4.4), (u, 4.5 / 4.4)))
        N.q('paint', a + i * w - .03, a + (i + 1) * w + .03, y0 + h, y0 + h + .1, .08, '#36465f')
        if k < len(tops): N.q('paint', a + (i + (0 if i == k and side != 'r' else 1)) * w - .05, a + (i + (0 if i == k and side != 'r' else 1)) * w + .05, y0 + 4.5, y0 + h + .1, .085, '#36465f')
steps(1.6, 21.4, 1.65, [6.4, 7.6, 8.4, 8.9]); steps(23.6, 28.2, 1.5, [8.7]); steps(29.6, 50.6, 1.6, [6.4, 7.6, 8.4, 9.0])
N.q('paint', 14, 21.4 - 4.95, y0 + 7.6, y0 + 8.85, .1, '#eceaf0'); [N.q('paint', 14.05 + i * .8, 14.75 + i * .8, y0 + 7.68 + j * .6, y0 + 8.2 + j * .6, .11, '#f7f6f9') for i in range(3) for j in range(2)]
for i in range(11): N.q('paint', 9 + i * .5, 9.32 + i * .5, y0 + 6.55 + .02 * i, y0 + 7.25 + .02 * i, .1, '#ece9f3' if i % 3 else '#4a4568')
# 1층: 가게(동→서)  (왼, 오른, 앞면, 차양색, 간판, 간판 높이)
for a, b, m, aw, sg, h in ((0, 4.5, 'front', '#3f7f5c', 'samsung', 1.0), (4.5, 9, 'front', '#2f6b4f', 'dongduk', 1.0), (9, 18, 'front', '#a9aeb0', 'wilo', 1.0), (18, 23, 'shutter', '#a9aeb0', None, 0), (24, 27.6, 'shutter', None, 'kyungdong', 1.0), (27.9, 32, 'front', None, 'hyundai', 1.0), (32, 35, 'front', None, 'dr', 1.0), (35.1, 40.4, 'front', '#d8d6cf', 'dukke', 1.2), (40.5, 46, 'front', '#3f8fb0', 'bike', 1.0), (46.1, L, 'front', '#4a4144', 'gs', 1.05)):
    N.q(m, a + .1, b - .1, y0, y0 + 3.3, .02); N.bx(a - .14, a + .14, y0, y0 + 3.4, 0, .12, '#a89b95')
    if aw: N.awn(a + .1, b - .1, y0 + 3.3, aw, 1.7)
    if sg: N.sg(sg, a + .05, b - .05, y0 + 3.35, y0 + 3.35 + h, .28)
N.q('tilep', 23, 24, y0, y0 + 3.3, .02); N.bx(L - .14, L, y0, y0 + 3.4, 0, .12, '#a89b95')
for k, a, b, v0, v1 in (('jw', 1.3, 6.4, 9.35, 9.95), ('gunwoong', 8, 12.6, 9.4, 10.1), ('higen', 14.2, 19.2, 9.55, 10.5), ('wilo2', 14.8, 18.8, 8.95, 9.5), ('lascala', 23.2, 28.8, 9.3, 9.9), ('white', 30.6, 35.8, 9.4, 10.35), ('segwang', 36.6, 42.4, 9.35, 10.1), ('golf', 43.6, 50.4, 9.15, 10.5)): N.sg(k, a, b, y0 + v0, y0 + v1, .14 if k in ('higen', 'white') else .1)
Ws.q('front', .4, 8.5, y0, y0 + 3.3, .02); Ws.awn(.3, 8.6, y0 + 3.3, '#4a4144', 1.2); Ws.sg('gs', .3, 8.6, y0 + 3.35, y0 + 4.4, .28); Ws.sg('golf2', 2.6, 7.4, y0 + 6.7, y0 + 8.1, .1); Ws.sg('pink', 2.6, 7.4, y0 + 5.6, y0 + 6.45, .12)
for v in (5.2, 7.6): Ws.win(9.6, 10.6, y0 + v, y0 + v + 1.3, 1, '#2f3b40')
Ws.sg('gsv', .25, 1.15, y0 + 4.7, y0 + 7.4, .5); Ws.sg('churchv', .25, 1.2, y0 + 7.6, yt + .7, .5)
for i in range(3): Ws.bx(9.2 + i * 1.1, 10.1 + i * 1.1, y0 + .3 + (i % 2) * 1.1, y0 + 1.1 + (i % 2) * 1.1, 0, .4, '#dfe0de')
for i in range(int(So.L / 5)):                          # 뒤쪽(일방통행길): 초록 차양 창
    for v in (4.6, 7.8): a = 1.4 + i * 5; So.win(a, a + 2, y0 + v, y0 + v + 1.2, 2, '#23423f'); So.awn(a - .1, a + 2.1, y0 + v + 1.7, '#5fae9f', .6, .3)
for v in range(6): So.q('paint', So.L * .3, So.L * .42, y0 + 3.6 + v * 1.1, y0 + 4.1 + v * 1.1, .02, '#b3a3bd'); Ea.q('paint', 1.5, 7.5 - v * .4, y0 + 3.6 + v * 1.1, y0 + 4.1 + v * 1.1, .02, '#b3a3bd')
So.sg('parking', 3, 7, y0 + 2.6, y0 + 3.5, .1); So.q('shutter', 3, 9, y0 - .6, y0 + 2.4, .03)
roofcap(Q, yt)
f = Fr(664, 598, ANG); box3('tilep', f, -2.6, 2.6, -2.2, 2.2, yt, yt + 2.4, mt='conc'); f2 = f; yb = yt + 2.4   # 교회 첨탑
P = lambda r, y: [f2(-r, r, y), f2(r, r, y), f2(r, -r, y), f2(-r, -r, y)]
for (r0, h0), (r1, h1) in (((1.35, 0), (1.35, 1.7)), ((1.35, 1.7), (.16, 12))):
    a, b = P(r0, yb + h0), P(r1, yb + h1); [quad('paint', a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i], None, '#8a6a5e') for i in range(4)]
c = f2(0, 0, 0); bar('paint', (c[0], yb + 12, c[2]), (c[0], yb + 14.4, c[2]), .14, '#e9e9e6'); bar('paint', f2(-.55, 0, yb + 13.5), f2(.55, 0, yb + 13.5), .14, '#e9e9e6')
# 가게 앞 물건·천막·자전거
g = lambda s_, e: (lambda q: (q[0] / K + C[0], q[2] / K + C[1]))(N.p(s_, 0, e)); yy = lambda s_, e: YG(*g(s_, e))
for s0 in (24.4, 27.4):
    for u in (0, 2.9):
        for e in (1.3, 4): bar('paint', N.p(s0 + u, yy(s0, e), e), N.p(s0 + u, yy(s0, e) + 2.2, e), .06, '#d8dadb')
    t = N.p(s0 + 1.45, yy(s0, 2.6) + 3.1, 2.65); z = [N.p(s0 + u, yy(s0, 2.6) + 2.2, e) for u, e in ((-.1, 4.1), (3, 4.1), (3, 1.2), (-.1, 1.2))]
    for i in range(4): tri('paint', z[i], z[(i + 1) % 4], t, ((0, 0),) * 3, '#2f55a8'); tri('paint', z[(i + 1) % 4], z[i], t, ((0, 0),) * 3, '#24427f')
for i in range(42): s0, e = R0.choice([(R0.uniform(1, 22), R0.uniform(.5, 2.6)), (R0.uniform(24.6, 33.5), R0.uniform(.5, 2.8)), (R0.uniform(46.5, 50), R0.uniform(.4, 1.2))]); r = R0.uniform(.25, .5); y = yy(s0, e); N.bx(s0 - r, s0 + r, y, y + R0.uniform(.35, 1), e - r, e + r, R0.choice(['#b08a5c', '#c29a68', '#a67f52', '#3f62a8', '#8f979c', '#b9bec2', '#d8c9a8', '#a8483a']))
fb = Fr(0, 0, 0); fb.o = (N.p(41, 0, 1.4)[0], N.p(41, 0, 1.4)[2]); fb.c, fb.s = N.d[0], -N.d[1]
for i in range(8): bike(fb, i * .6, yy(41 + i * .6, 1.4), ['#2f8f5a', '#222428', '#d8d9da', '#2f8f5a', '#3f62a8', '#c7452f', '#222428', '#2f8f5a'][i])
for a, v in ((612, 548), (618, 575), (612, 600), (700, 529), (760, 529), (820, 529)): x, z = X(a), Z(v); cyl('paint', x, z, YG(a, v), YG(a, v) + .9, .08, n=7, col='#2b2c2e')
for a, v in ((602 + 6, 632), (612, 655)): tree(a, v, 'ginkgo', .8)
# ── 북동쪽 청계벽산상가 ──
SHOP = '북동쪽 청계벽산상가'
Q = [(X(a), Z(b)) for a, b in ((1212, 468), (1408, 393), (1428, 443), (1230, 508))]; yE = Y(-43.9); yt = yE + HB; E_ = Wall(Q[1], Q[0]); Ew = Wall(Q[0], Q[3]); Es = Wall(Q[3], Q[2]); Ee = Wall(Q[2], Q[1]); L = E_.L; q_ = L / 44
for w in (Ew, Es, Ee): w.q('tilep', 0, w.L, yE - 1.6, yt)
E_.q('tilep', 0, L, yE - 1.6, yE); E_.q('tilep', 0, L, yE, yt)
for a, b in ((11.5, 31), (36, 43)): E_.q('tileb', a * q_, b * q_, yE + 9.0, yt, .03)
steps(1.4 * q_, 6.4 * q_, 1.2, [5.8, 6.6, 7.6, 8.6], E_, 'r', yE); steps(7.6 * q_, 10.4 * q_, 1.4, [8.3], E_, 'b', yE); steps(11.6 * q_, 31 * q_, 1.6, [6.4, 7.6, 8.4, 9.0], E_, 'b', yE); steps(32.2 * q_, 35 * q_, 1.4, [8.7], E_, 'b', yE); steps(36 * q_, 43 * q_, 1.4, [8.9, 8.4, 7.4, 6.2][::-1], E_, 'r', yE)
for a, b, m, aw, sg_ in ((0, 7, 'front', None, None), (7, 10.8, 'front', None, 'bsangga'), (10.8, 16, 'shutter', '#3f7f5c', None), (16, 20, 'front', '#3a78c0', 'helmet'), (20, 27.5, 'front', '#4d8f6a', 'kangwon'), (27.5, 31.5, 'front', '#4d8f6a', 'ppi'), (31.5, 35, 'front', '#4a4644', 'yfood'), (35, 39, 'front', None, 'logr'), (39, 44, 'shutter', None, 'kitu')):
    a *= q_; b *= q_; E_.q(m, a + .1, b - .1, yE, yE + 3.3, .02); E_.bx(max(0, a - .14), a + .14, yE, yE + 3.4, 0, .12, '#8d7f7a')
    if aw: E_.awn(a + .1, b - .1, yE + 3.3, aw, 1.6)
    if sg_: E_.sg(sg_, a + .05, b - .05, yE + 3.35, yE + 4.45, .28)
E_.bx(.1, 6.8 * q_, yE, yE + .5, .1, 2.6, '#4a3b36'); E_.bx(.1, 6.8 * q_, yE + .5, yE + 2.5, .1, 2.55, '#8d8d88'); [E_.bx(.1 + i * 1.32, .2 + i * 1.32, yE + .5, yE + 2.5, 2.5, 2.62, '#4a3b36') for i in range(6)]; E_.awn(0, 6.9 * q_, yE + 3.2, '#7a4652', 3.0, .7); E_.sg('don', 1.4, 5.6, yE + 3.45, yE + 4.4, .2)
for k, a, b, v0, v1 in (('super', 7.4, 10.6, 9.0, 9.6), ('elim', 11.8, 15, 9.35, 9.9), ('bbds', 15.2, 18.8, 9.35, 9.9), ('sungyang', 19.6, 24.4, 9.35, 10.05), ('pvc', 24.8, 29, 9.2, 10.3), ('won', 31.6, 35.2, 9.1, 10.2), ('cole', 36.4, 42.8, 9.35, 10.05)): E_.sg(k, a * q_, b * q_, yE + v0, yE + v1, .14 if k in ('pvc', 'won') else .1)
for k, a, v0, h in (('wonv', .05, 6.6, 3.2), ('sejong', 6.5, 6.8, 3.2), ('pvcv', 31, 6.4, 3.4)): E_.sg(k, a * q_, a * q_ + .85, yE + v0, yE + v0 + h, .6)
for i in range(int(Es.L / 5)):
    for v in (4.6, 7.8): a = 1.4 + i * 5; Es.win(a, a + 2, yE + v, yE + v + 1.2, 2, '#23423f'); Es.awn(a - .1, a + 2.1, yE + v + 1.7, '#5fae9f', .6, .3)
for v in (4.6, 7.8): Ew.win(3, 4.6, yE + v, yE + v + 1.2); Ee.win(3, 4.6, yE + v, yE + v + 1.2)
Es.q('shutter', 5, 9, yE - .8, yE + 2.4, .03); roofcap(Q, yt)
f2 = Fr(1330, 447, atan2(75, 196)); yb = yt; f2box = box3('tilep', f2, -2.2, 2.2, -2, 2, yt, yt + 1.6, mt='conc'); yb += 1.6
a, b = P(1.15, yb), P(.12, yb + 10.5); [quad('paint', a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i], None, '#a3a9a8') for i in range(4)]; bar('paint', f2(0, 0, yb + 10.5), f2(0, 0, yb + 12.4), .12, '#8f9698'); bar('paint', f2(-.45, 0, yb + 11.7), f2(.45, 0, yb + 11.7), .12, '#8f9698')
ge = lambda s_, e: (lambda q: (q[0] / K + C[0], q[2] / K + C[1]))(E_.p(s_, 0, e))
for i in range(5):
    for j in range(5 - i % 2): E_.bx(11.2 * q_, 15.6 * q_, yE + .1 + i * .42, yE + .46 + i * .42, .5 + j * .3, .76 + j * .3, '#e8e8e4' if (i + j) % 3 else '#cfd4d6')
for i in range(26): s0, e = R0.uniform(20.5, 32) * q_, R0.uniform(.5, 1.9); y = YG(*ge(s0, e)); p = E_.p(s0, 0, e); (blob(p[0], y + .3, p[2], .5, .35, .42, '#e9eaea') if i % 3 else E_.bx(s0 - .35, s0 + .35, y, y + R0.uniform(.4, .9), e - .3, e + .3, R0.choice(['#b08a5c', '#c29a68', '#a67f52'])))
for i in range(3): p = E_.p((36 + i * 1.2) * q_, 0, 1.4); y = YG(*ge((36 + i * 1.2) * q_, 1.4)); cyl('paint', p[0], p[2], y + .68, y + .74, .32, col='#b99a6a'); cyl('paint', p[0], p[2], y, y + .68, .05, n=5, col='#333')
for s0 in (4, 12, 20, 28, 36, 42): p = E_.p(s0 * q_, 0, 3.1); y = YG(*ge(s0 * q_, 3.1)); cyl('paint', p[0], p[2], y, y + .9, .08, n=7, col='#5a6066')
tree(1424, 398, 'ginkgo', .7)
# ── 서남쪽 상가(무학로): 북→남 ──
SHOP = '서남쪽 상가'
def west(P, fl, fh, m1, m2): Q = [(X(a), Z(b)) for a, b in P]; y = Y(nat(P[0][0], (P[0][1] + P[3][1]) / 2) + .45); return Q, y, y + fl * fh, Wall(Q[0], Q[3]), Wall(Q[3], Q[2]), Wall(Q[2], Q[1]), Wall(Q[1], Q[0])
Q, y0, yt, Wn, Ws2, We, Wq = west([(573, 1188), (593, 1186), (593, 1286), (573, 1286)], 3, 3.3, 0, 0); L = Wn.L
for w in (Ws2, We, Wq): w.q('oldwall', 0, w.L, y0 - 2, yt)
Wn.q('oldwall', 0, L, y0 - 2, y0 + 3.2); Wn.q('stonew', 0, L, y0 + 3.2, y0 + 6.4); Wn.q('conc', 0, L, y0 + 6.4, yt, .0); Wn.bx(0, L, yt - .5, yt, 0, .3, '#cfc4b2')
for a, b, m, aw, sg in ((0, 6, 'front', '#2c3170', 'emart'), (6, 11.4, 'front', None, 'dental'), (11.4, 14.6, 'front', '#cf5a34', 'cafe'), (14.6, 19, 'front', '#f2c23a', 'luck'), (19, L, 'shutter', '#5a8f86', None)):
    b = min(b, L); Wn.q(m, a + .08, b - .08, y0, y0 + 3.2, .02); Wn.bx(a - .1, a + .1, y0, y0 + 3.2, 0, .12, '#8d8983')
    if aw: Wn.awn(a + .08, b - .08, y0 + 3.0, aw, 1.2, .5)
    if sg: Wn.sg(sg, a + .05, b - .05, y0 + 3.05, y0 + 4.1, .3)
for s0 in (6.15, 9.7): Wn.sg('bdsv', s0, s0 + .62, y0 + .3, y0 + 2.8, .1)
for i in range(6): a = .8 + i * 3.3; Wn.win(a, a + 2.3, y0 + 4.5, y0 + 5.7, 2, '#c9cdcc'); (Wn.sg('dentalw', a + .2, a + 2.1, y0 + 4.75, y0 + 5.35, .08) if i < 3 else 0)
for i in range(3): Wn.win(1 + i * 6.6, 5.4 + i * 6.6, y0 + 7.2, y0 + 8.6, 4, '#8fa3a0')
for i in range(4): We.win(1.5 + i * 5, 3.3 + i * 5, y0 + 4.5, y0 + 5.7); We.win(1.5 + i * 5, 3.3 + i * 5, y0 + 7.4, y0 + 8.6)
roofcap(Q, yt)
Wn.bx(6.1, 6.7, y0, y0 + 1.3, 1.6, 2.1, '#cf2f2f')
Q, y0, yt, Wn, Ws2, We, Wq = west([(573, 1292), (593, 1292), (593, 1364), (573, 1364)], 2, 3.5, 0, 0); L = Wn.L
for w in (Ws2, We, Wq): w.q('oldwall', 0, w.L, y0 - 2, yt)
Wn.q('oldwall', 0, L, y0 - 2, yt); Wn.bx(0, L, yt - .7, yt - .1, 0, .45, '#c3c6c4')
Wn.q('front', .1, 3.9, y0, y0 + 2.8, .02); Wn.q('front', 11, L - .3, y0 + .9, y0 + 2.7, .02)
for i in range(6): Wn.q('paint', 4.05 + i * 1.12, 5.1 + i * 1.12, y0 + .1, y0 + 2.75, .04, '#22365a')
Wn.sg('woorimw', 4.2, 6.2, y0 + 1.2, y0 + 2.2, .08); Wn.awn(.1, 10.8, y0 + 3.0, '#7d3f4c', 1.0, .4); Wn.sg('kwang', .5, 3.8, y0 + 3.05, y0 + 3.65, .18); Wn.sg('woorim', 4.8, 9.6, y0 + 3.05, y0 + 3.7, .18)
for i in range(4): a = .9 + i * 3.6; Wn.win(a, a + 2.5, y0 + 4.5, y0 + 5.7, 3, '#4f6f6c')
for i in range(3): We.win(1.5 + i * 4.5, 3.5 + i * 4.5, y0 + 4.4, y0 + 5.6)
roofcap(Q, yt)
f = Fr(586, 1378, ANG); y = max(YG(576, 1380), YG(596, 1376)); box3('paint', f, -3, 3, -1.2, 1.2, y + .15, y + 1.2, '#3a5ba6', 'nsew'); box3('paint', f, -3, 3, -1.2, 1.2, y + 1.2, y + 2.6, '#b9c6e2', 'nsew'); box3('paint', f, -3.2, 3.2, -1.35, 1.35, y + 2.6, y + 3.3, '#2c4488', 'nsewtb')
cw = Wall((lambda p: (p[0], p[2]))(f(-3, 1.2, 0)), (lambda p: (p[0], p[2]))(f(3, 1.2, 0))); sign('patrol', (lambda p: (p[0], p[2]))(f(-3.1, 1.36, 0)), (lambda p: (p[0], p[2]))(f(3.1, 1.36, 0)), y + 2.62, y + 3.3, .02); slot('patrol', 6.2, .68, cw.p(3, y + 2.96), cw.n)
cw.win(.7, 1.7, y + 1.3, y + 2.2, 2, '#4a5a60'); cw.win(2.7, 4, y + 1.3, y + 2.2, 2, '#4a5a60'); cw.q('paint', 4.6, 5.5, y + .3, y + 2.4, .03, '#9fb0d4'); cw.sg('patrol2', .5, 3.7, y + .5, y + 1.0, .03)
for h in (.3, .42): cw.q('paint', 0, 6, y + h, y + h + .06, .02, '#eef1f6')

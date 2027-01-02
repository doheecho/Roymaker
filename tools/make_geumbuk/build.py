# 금북초 앞 골목(행당로1길·3길·5길)과 행당로 상가 — python3 build.py 출력폴더 그림폴더   (자리 layout.py, 높이 ground.py, 그림 art.py, 무늬 tex.py)
import sys, os, json
H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H_); sys.path.append(os.path.join(H_, '../make_xi'))
import kit; from kit import *; import tex, shapely
OUTD, ART = sys.argv[1:3]; os.makedirs(OUTD, exist_ok=True); TX.update(tex.textures()); MASK.update(()); INFO = json.load(open(ART + '/info.json')); RT = random.Random(11)
for k, (w, h, a) in INFO.items(): TX['i_' + k] = (open(f'{ART}/{k}.webp', 'rb').read(), (1, 1)); a and MASK.add('i_' + k)
GM, GS = {}, {}                                           # 건물, 간판(따로 저장)
def on(g): kit.G = g; globals()['G'] = g
on(GM)
for fn in ('quad', 'tri'):                                # kit의 G를 바꿔 끼울 수 있게
    def wrap(f): return lambda *a, **q: f(*a, **q)
    globals()[fn] = wrap(getattr(kit, fn))
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
geoms = lambda g: [q for q in (getattr(g, 'geoms', [g])) if q.geom_type == 'Polygon' and q.area > .02]
class Wall:
    def __init__(w, p, r): w.a, b = np.array((X(p[0]), Z(p[1]))), np.array((X(r[0]), Z(r[1]))); w.L = float(np.hypot(*(b - w.a))); w.u = (b - w.a) / w.L; w.n = np.array((-w.u[1], w.u[0]))
    def P(w, s, o, y): q = w.a + w.u * s + w.n * o; return (float(q[0]), float(y), float(q[1]))
    def g(w, s, o=.9): q = w.P(s, o, 0); return Y(gh(q[0] * S + OX, q[2] * S + OZ))      # 벽 앞 땅 높이(모델 m)
    def face(w, m, s0, s1, o, y0, y1, uv=None, col=None): t = TX.get(m, (0, (1, 1)))[1]; quad(m, w.P(s0, o, y0), w.P(s1, o, y0), w.P(s1, o, y1), w.P(s0, o, y1), uv or ((s0 / t[0], -y0 / t[1]), (s1 / t[0], -y0 / t[1]), (s1 / t[0], -y1 / t[1]), (s0 / t[0], -y1 / t[1])), col)
    def pic(w, m, s0, s1, o, y0, y1, n=1): quad(m, w.P(s0, o, y0), w.P(s1, o, y0), w.P(s1, o, y1), w.P(s0, o, y1), ((0, 1), (n, 1), (n, 0), (0, 0)))
    def back(w, m, s0, s1, o, y0, y1, col=None): quad(m, w.P(s1, o, y0), w.P(s0, o, y0), w.P(s0, o, y1), w.P(s1, o, y1), None, col)
    def top(w, m, s0, s1, o0, o1, y, col=None): quad(m, w.P(s0, o1, y), w.P(s1, o1, y), w.P(s1, o0, y), w.P(s0, o0, y), None, col)
    def bot(w, m, s0, s1, o0, o1, y, col=None): quad(m, w.P(s0, o0, y), w.P(s1, o0, y), w.P(s1, o1, y), w.P(s0, o1, y), None, col)
    def rt(w, m, s, o0, o1, y0, y1, col=None, uv=None): quad(m, w.P(s, o1, y0), w.P(s, o0, y0), w.P(s, o0, y1), w.P(s, o1, y1), uv, col)
    def lt(w, m, s, o0, o1, y0, y1, col=None, uv=None): quad(m, w.P(s, o0, y0), w.P(s, o1, y0), w.P(s, o1, y1), w.P(s, o0, y1), uv, col)
    def box(w, m, s0, s1, o0, o1, y0, y1, col=None, f='frltb'):
        'f' in f and w.face(m, s0, s1, o1, y0, y1, None, col); 'r' in f and w.rt(m, s1, o0, o1, y0, y1, col); 'l' in f and w.lt(m, s0, o0, o1, y0, y1, col); 't' in f and w.top(m, s0, s1, o0, o1, y1, col); 'b' in f and w.bot(m, s0, s1, o0, o1, y0, col); 'k' in f and w.back(m, s0, s1, o0, y0, y1, col)
def im(w, k, s0, s1, o, y0, y1, fit=True):               # 그림 한 장(간판 GLB로). fit: 네모 안에 비율대로
    r = INFO[k][0] / INFO[k][1]
    if fit: W_, H1_ = s1 - s0, y1 - y0; h = min(H1_, W_ / r); b = h * r; c, m = (s0 + s1) / 2, (y0 + y1) / 2; s0, s1, y0, y1 = c - b / 2, c + b / 2, m - h / 2, m + h / 2
    on(GS); w.pic('i_' + k, s0, s1, o, y0, y1); on(GM); return s0, s1, y0, y1
def board(w, k, s0, s1, y0, h=None, d=.14, col='#3a3c40'):      # 뒤판 있는 네모 간판
    h = h or (s1 - s0) * INFO[k][1] / INFO[k][0]; w.box('paint', s0 - .03, s1 + .03, 0, d, y0 - .03, y0 + h + .03, col); im(w, k, s0, s1, d + .015, y0, y0 + h, False); return h
def proj(w, k, s, wd, y0, h=None, o=.18, th=.16, col='#d5d6d6', k2=None):      # 벽에서 튀어나온 간판(양면)
    h = h or wd * INFO[k][1] / INFO[k][0]; w.box('paint', s - th / 2, s + th / 2, o, o + wd, y0, y0 + h, col, 'ftbk'); on(GS); w.rt('i_' + k, s + th / 2 + .01, o, o + wd, y0, y0 + h, None, ((0, 1), (1, 1), (1, 0), (0, 0))); w.lt('i_' + (k2 or k), s - th / 2 - .01, o, o + wd, y0, y0 + h, None, ((0, 1), (1, 1), (1, 0), (0, 0))); on(GM); [w.box('paint', s - .03, s + .03, 0, o, y0 + h * f, y0 + h * f + .05, '#8a8d90', 'rltb') for f in (.25, .75)]
def aw(w, s0, s1, y, d, drop, vh=.28, col='#2f6a60', k=None, sp=.78, side=True):      # 차양: 비탈 + 앞 늘어짐. 그림 k는 비탈·늘어짐에 나눠 입힌다
    a, b, c, e = w.P(s0, .03, y), w.P(s1, .03, y), w.P(s1, d, y - drop), w.P(s0, d, y - drop); c2, e2 = w.P(s1, d, y - drop - vh), w.P(s0, d, y - drop - vh); quad('paint', a, b, c, e, None, col); quad('paint', c2, e2, e, c, None, col)
    if k: on(GS); q = .012; f = lambda p: (p[0] + w.n[0] * q, p[1] + q, p[2] + w.n[1] * q); quad('i_' + k, f(e), f(c), f(b), f(a), ((0, sp), (1, sp), (1, 0), (0, 0))); quad('i_' + k, f(e2), f(c2), f(c), f(e), ((0, 1), (1, 1), (1, sp), (0, sp))); on(GM)
    else: quad('paint', e, c, b, a, None, col); quad('paint', e2, c2, c, e, None, col)
    if side:
        for s, p, q_, r in ((s0, a, e, e2), (s1, b, c, c2)): m = (r[0] - w.n[0] * d, r[1], r[2] - w.n[1] * d); m = (p[0], r[1], p[2]); [tri('paint', *t_, ((0, 0),) * 3, col) for t_ in ((p, q_, r), (r, q_, p), (p, r, m), (m, r, p))]
def poly(m, P, y, col=None, up=True):
    t = TX[m][1] if m in TX else (1, 1)
    for g in geoms(P):
        for T in shapely.constrained_delaunay_triangles(g).geoms:
            E_ = list(T.exterior.coords)[:3]; n = (E_[1][0] - E_[0][0]) * (E_[2][1] - E_[0][1]) - (E_[1][1] - E_[0][1]) * (E_[2][0] - E_[0][0]); E_ = E_ if (n < 0) == up else E_[::-1]; tri(m, *[V3(p, y) for p in E_], [(X(p[0]) / t[0], Z(p[1]) / t[1]) for p in E_], col)
def walls(P):
    q = list(shapely.geometry.polygon.orient(P, 1).exterior.coords)[:-1]; o = []
    for a, b in zip(q, q[1:] + q[:1]):
        if dist(a, b) < .4: continue
        w = Wall(a, b); m = (np.array(a) + b) / 2; o.append(w if not P.contains(Point(m + w.n * .2)) else Wall(b, a))
    return o
def face_(ws, dx, dz, k=0): d = np.array((dx, dz)) / hypot(dx, dz); return sorted(ws, key=lambda w: -(w.L * max(0, w.n @ d - .45)))[k]
def shell(P, y0, h, mat, par=.7, roof='grn', cap='#d9d7d0', col=None, skirt=None):      # 벽 + 난간벽 + 지붕
    ws = walls(P); top = y0 + h
    for w in ws:
        lo = min(w.g(s, .3) for s in np.linspace(0, w.L, 4)) - .8; w.face(mat, 0, w.L, 0, lo, top + par, None, col)
        if skirt: w.face(skirt, 0, w.L, .03, lo, y0 + .1)
        w.back(mat, 0, w.L, -.16, top, top + par, col); w.top('paint', 0, w.L, -.2, .05, top + par, cap); w.face('paint', 0, w.L, .05, top + par - .14, top + par, None, cap)
    poly(roof, P, top + .02); return ws
def wins(w, y, t='wa', ww=1.6, hh=1.3, gap=1.7, s0=.7, s1=None, sill=.9, sl='#e4e2dc', o=.04):      # 창 한 줄(밑틀 포함)
    s1 = w.L - .7 if s1 is None else s1; L = s1 - s0
    if L < ww * .85: return
    n = max(1, int((L + gap) / (ww + gap))); st = L / n
    for i in range(n): c = s0 + st * (i + .5); w.pic(t, c - ww / 2, c + ww / 2, o, y + sill, y + sill + hh); sl and w.box('paint', c - ww / 2 - .08, c + ww / 2 + .08, 0, .12, y + sill - .09, y + sill, sl, 'ft')
def bay(w, s0, s1, y, hh=1.35, t='wt', d=.45):           # 튀어나온 베란다 창 + 흰 콘크리트 띠
    n = max(1, round((s1 - s0) / 2)); w.pic(t, s0, s1, d, y + .85, y + .85 + hh, n); w.rt(t, s1, 0, d, y + .85, y + .85 + hh); w.lt(t, s0, 0, d, y + .85, y + .85 + hh); [w.box('paint', s0 - .1, s1 + .1, 0, d + .1, a, a + .2, '#e2e0da') for a in (y + .65, y + .85 + hh)]
def ac(w, s, y): w.box('paint', s, s + .85, .05, .4, y, y + .62, '#dcdcd8', 'rltb'); w.pic('ac', s, s + .85, .405, y, y + .62)
def pipe(w, s, y0, y1, c='#9a3a38'): w.box('paint', s, s + .07, .03, .1, y0, y1, c, 'frl')
def door(w, s, y, m='dr', wd=1.0, h=2.1): w.pic(m, s, s + wd, .05, y + .02, y + h)
H = {}
def house(k, P, n, mat, roof='grn', d=(-1, 0), fh=2.85, win='wa', bays=False, hut=None, base=None, skip=(), y=None, par=.7, g=None, skirt=None):
    """집 한 채: 윤곽 P(raw), 층수 n, 문 쪽 d. 1층 바닥은 문 앞 땅 높이, 비탈 아래쪽에는 반지하·아래층 창이 드러난다"""
    P = Polygon(P).buffer(0); ws = walls(P); f = face_(ws, *d); y = max(f.g(s) for s in np.linspace(.2, f.L - .2, 5)) + .05 if y is None else y; g = g or fh; h = g + (n - 1) * fh; ws = shell(P, y, h, mat, par, roof, skirt=skirt); f = face_(ws, *d); H[k] = (ws, y, f, h)
    lw = sorted(ws, key=lambda w: -w.L)
    for w in ws:
        if w.L < 1.9: continue
        gr = max(w.g(s) for s in np.linspace(.3, w.L - .3, 4)); lo = -int(max(0, (y - min(w.g(s) for s in np.linspace(.3, w.L - .3, 4))) // fh)) - 1
        for i in range(lo, n):
            yy = y + (g + (i - 1) * fh if i > 0 else i * fh)
            if yy + .75 < gr or (i == 0 and w is f and base is not None): continue
            if bays and i > 0 and w is f and w.L > 4: bay(w, .7, min(w.L - .7, .7 + max(2.4, w.L * .45)), yy); wins(w, yy, win, 1.3, 1.25, 1.5, w.L * .55 + .6)
            elif not (w is f and i > 0 and i in skip): wins(w, yy, win if i >= 0 else 'wd', 1.5 if i >= 0 else 1.2, 1.25 if i >= 0 else .8, 1.9 + (.9 if w not in lw[:2] else 0))
        if w in lw[:2] and mat in ('brr', 'brd', 'brm', 'brp'): [w.box('paint', 0, w.L, 0, .08, y + g + (i - 1) * fh - .1, y + g + (i - 1) * fh + .08, '#d9d6ce', 'ft') for i in range(1, n + 1)]
    if base is None: door(f, min(f.L - 1.2, .5) if f.L > 1.8 else .1, y); f.L > 3 and f.box('paint', .3, 1.7, 0, .7, y + 2.25, y + 2.36, '#5f6a62')
    for w in [w for w in lw if w is not f][:2]: w.L > 2.5 and (ac(w, RT.uniform(.5, w.L - 1.4), y + (n - 1) * fh + .05), pipe(w, w.L - .35, y - .5, y + h - .4))
    if (hut if hut is not None else P.area > 110):
        c = P.buffer(-3).representative_point() if P.buffer(-3).area > 2 else P.centroid; a = atan2(-ws[0].u[1], ws[0].u[0]); q = Fr(c.x, c.y, a); m2 = mat if mat in ('brr', 'brd', 'brm') and RT.random() < .5 else 'wht'; box3(m2, q, -1.6, 1.6, -1.3, 1.3, y + h, y + h + 2.3, None, 'nsew'); box3('paint', q, -1.8, 1.8, -1.5, 1.5, y + h + 2.3, y + h + 2.44, '#cfcdc6', 'nsewtb'); z = q(2.5, .3, 0); P.buffer(-.8).contains(Point(z[0] * S + OX, z[2] * S + OZ)) and cyl('paint', z[0], z[2], y + h, y + h + 1.2, .55, n=8, col=RT.choice(['#e0c23a', '#4a7ab8', '#c9ced2']))
    return H[k]
def pot(x, z, r=.28, c=None, h=.7): y = Y(gh(x, z)); cyl('paint', X(x), Z(z), y, y + .38, r * .8, r, 7, c or RT.choice(['#e9e6df', '#2f4a8a', '#8a4a3a', '#3a3c40'])); blob(X(x), y + .38 + h * .45, Z(z), r * 1.3, h * .55, r * 1.3, RT.choice(['#4f7f3c', '#5f8a3c', '#3f6f3a']))
def wpot(w, s, o=.45, **q): p = w.P(s, o, 0); pot(p[0] * S + OX, p[2] * S + OZ, **q)
def stand(w, k, s, o, wd, ang=0):                        # 세워 둔 배너(A형 간판)
    h = wd * INFO[k][1] / INFO[k][0]; y = w.g(s, o) + .12; w.box('paint', s - wd / 2 - .03, s + wd / 2 + .03, o - .05, o, y - .12, y + h + .04, '#26282b', 'frltbk'); im(w, k, s - wd / 2, s + wd / 2, o + .012, y, y + h, False)
def tend(x, z, r=1): return Y(gh(x, z))
exec(open(H_ + '/shops.py', encoding='utf8').read()); exec(open(H_ + '/alley.py', encoding='utf8').read())
# 저장 — 그림 재질은 가장자리만 잘라내는 방식(MASK)
def unshare(): [s for s in ()]
on(GM); save(OUTD + '/alley.glb', 'GeumbukAlley'); on(GS); kit.G = GS; save(OUTD + '/signs.glb', 'GeumbukSigns'); print('안 쓴 그림', sorted(set(INFO) - {k[2:] for k in GS})); json.dump(dict(y=-round(float(samp(gmesh(), OX, OZ)), 2)), open(OUTD + '/place.json', 'w'))
json.dump({k: dict(c=[(v[2].a[0] + v[2].u[0] * v[2].L / 2) * S + OX, v[1] * S, (v[2].a[1] + v[2].u[1] * v[2].L / 2) * S + OZ], n=[float(v[2].n[0]), float(v[2].n[1])], L=v[2].L, h=v[3]) for k, v in H.items()}, open(OUTD + '/fronts.json', 'w'))

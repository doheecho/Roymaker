# 입체 입면 도구: 벽 하나를 (s 왼→오른, o 바깥쪽, y 높이) 미터 좌표로 다룬다. 창은 유리·창틀·멀리언·창대를 모두 입체로 만든다
from kit import *
import kit, inspect, io, os
from shapely.geometry.polygon import orient
import rtex
_sv = inspect.getsource(kit.save).replace("m in ('paint', 'leaf', 'canopyg'): at_", "m in ('paint', 'leaf', 'canopyg') or m.startswith('v_'): at_").replace("if m == 'canopyg':", "if m == 'v_gl': M['pbrMetallicRoughness']['roughnessFactor'] = .42\n        if m.startswith(('v_lob', 'v_shop', 'shopsign')): M.update(emissiveFactor=[.34, .32, .29] if m[0] == 'v' else [.4, .4, .4], emissiveTexture=dict(index=len(J['textures']) - 1))\n        if m == 'mediaboard': M.update(emissiveFactor=[.55, .55, .55], emissiveTexture=dict(index=len(J['textures']) - 1))\n        if m == 'canopyg':")
exec(_sv)
kit.TX.update(rtex.build()); rq = random.Random(77)
pl = lambda p: (X(p[0]), Z(p[1]))
def ring(g): return [pl(p) for p in list(orient(Polygon(g.exterior), -1).exterior.coords)[:-1]]
def edges(g): P = ring(g); return [(a, b) for a, b in zip(P, P[1:] + P[:1]) if dist(a, b) > .05]
LC = {}
def L3(c, k=1):
    if not isinstance(c, str): return tuple(min(1, v * k) for v in c)
    if (c, k) not in LC: LC[c, k] = tuple(min(1, v * k) for v in lin(c))
    return LC[c, k]
def vary(c, a=.07): k = rq.uniform(1 - a, 1 + a); return tuple(min(1, v * k) for v in L3(c))
_MC = {}
def pick(cs, a=.38, sat=.64, li=1.7):                   # 유리색: 판마다 조금만 다르게, 사진처럼 회색빛을 섞어 부드럽게
    k = tuple(cs)
    if k not in _MC: _MC[k] = (np.mean([L3(c) for c in cs], 0), [np.array(L3(c)) for c in cs])
    m, L = _MC[k]; c = m * (1 - a) + rq.choice(L) * a; g = c.mean(); return tuple(float(min(1, (g + (v - g) * sat) * li)) for v in c)
BLIND = ['#9fb0b6', '#a9b6b8', '#b3bcba', '#94a6ad']
LITE = bool(os.environ.get('LITE'))                       # LITE=1: 편집기 배경용 가벼운 모델(게임에는 쓰지 않는다)
if LITE: bar = lambda *a, **k: None
class Wall:
    def __init__(s, a, b): s.a, s.b = a, b; s.L = dist(a, b); s.u = ((b[0] - a[0]) / s.L, (b[1] - a[1]) / s.L); s.n = (-s.u[1], s.u[0]); s.h = (a[0] * .37 + a[1] * .61) % 40; s.y0 = 0
    def P(s, t, o, y): return (s.a[0] + s.u[0] * t + s.n[0] * o, y, s.a[1] + s.u[1] * t + s.n[1] * o)
    def sub(s, t0, t1, o=0): p, q = s.P(t0, o, 0), s.P(t1, o, 0); return Wall((p[0], p[2]), (q[0], q[2]))
    def uv(s, m, s0, s1, y0, y1, tile, j=0):
        if m == 'v_st': tw, th = (tile or (1.2, .8)); tw *= 4; th *= 4; return ((s0 / tw, (s.y0 - y0) / th), (s1 / tw, (s.y0 - y0) / th), (s1 / tw, (s.y0 - y1) / th), (s0 / tw, (s.y0 - y1) / th))
        tw, th = kit.TX[m][1] if m in kit.TX else (1, 1); h = s.h + j; return (((s0 + h) / tw, -y0 / th), ((s1 + h) / tw, -y0 / th), ((s1 + h) / tw, -y1 / th), ((s0 + h) / tw, -y1 / th))
    def f(s, m, s0, s1, o, y0, y1, col='#ffffff', tile=None, uv=None, j=0):
        if LITE and m == 'paint' and min(s1 - s0, y1 - y0) < 3: return
        if s1 - s0 > .004 and y1 - y0 > .004: quad(m, s.P(s0, o, y0), s.P(s1, o, y0), s.P(s1, o, y1), s.P(s0, o, y1), uv or s.uv(m, s0, s1, y0, y1, tile, j), L3(col))
    def box(s, m, s0, s1, o0, o1, y0, y1, col='#ffffff', fc='frltb', tile=None):
        if LITE and min(s1 - s0, y1 - y0) < .3: return
        c = L3(col); P = s.P; sd = lambda: ((0, 0), ((o1 - o0) / 4, 0), ((o1 - o0) / 4, (y0 - y1) / 4), (0, (y0 - y1) / 4)); tp = ((s0 / 4, 0), (s1 / 4, 0), (s1 / 4, (o1 - o0) / 4), (s0 / 4, (o1 - o0) / 4)); m2 = 'v_pl' if m == 'v_st' else m
        if 'f' in fc: s.f(m, s0, s1, o1, y0, y1, c, tile)
        if 'r' in fc: quad(m2, P(s1, o1, y0), P(s1, o0, y0), P(s1, o0, y1), P(s1, o1, y1), sd(), c)
        if 'l' in fc: quad(m2, P(s0, o0, y0), P(s0, o1, y0), P(s0, o1, y1), P(s0, o0, y1), sd(), c)
        if 't' in fc: quad(m2, P(s0, o1, y1), P(s1, o1, y1), P(s1, o0, y1), P(s0, o0, y1), tp, c)
        if 'b' in fc: quad(m2, P(s0, o0, y0), P(s1, o0, y0), P(s1, o1, y0), P(s0, o1, y0), tp, c)
        if 'k' in fc: s.f(m, s0, s1, o0, y0, y1, c) if 0 else quad(m2, P(s1, o0, y0), P(s0, o0, y0), P(s0, o0, y1), P(s1, o0, y1), tp, c)
    def gl(s, s0, s1, o, y0, y1, c, k=1.25): s.f('v_gl', s0, s1, o, y0, y1, L3(c, k), None, None, rq.uniform(-.35, .35))
    def pic(s, m, s0, s1, o, y0, y1, u0=0, u1=1): s.f(m, s0, s1, o, y0, y1, (1, 1, 1), None, ((u0, 1), (u1, 1), (u1, 0), (u0, 0)))
    def reveal(s, s0, s1, o0, o1, y0, y1, col, sill=None):
        if LITE: return
        c = L3(col, .82); P = s.P; z = ((0, 0),) * 4; quad('paint', P(s0, o0, y0), P(s0, o0, y1), P(s0, o1, y1), P(s0, o1, y0), z, c); quad('paint', P(s1, o1, y0), P(s1, o1, y1), P(s1, o0, y1), P(s1, o0, y0), z, c); quad('paint', P(s0, o1, y0), P(s1, o1, y0), P(s1, o0, y0), P(s0, o0, y0), z, L3(sill or col)); quad('paint', P(s0, o0, y1), P(s1, o0, y1), P(s1, o1, y1), P(s0, o1, y1), z, L3(col, .62))
    def vent(s, s0, s1, o, y, h, c='#8e979a'):                   # 밖으로 젖혀 연 창
        if LITE: return
        P = s.P; a, b = P(s0, o, y + h), P(s1, o, y + h); d, e = P(s1, o + h * .5, y + .12), P(s0, o + h * .5, y + .12); quad('v_gl', e, d, b, a, None, L3('#9fb4bd')); quad('paint', d, e, a, b, None, L3(c)); [bar('paint', p, q, .05, c) for p, q in ((e, d), (a, e), (b, d))]
_cyl0 = kit.cyl
def cyl(m, x, z, y0, y1, r0, r1=None, n=8, col=None, cap=True):      # 굵은 기둥은 매끈하게
    if n < 14: return _cyl0(m, x, z, y0, y1, r0, r1, n, col, cap)
    r1 = r0 if r1 is None else r1; s = G.setdefault(m, ([], [], [], [], [])); o = len(s[0]); c = L3(col or '#ffffff'); tw, th = kit.TX[m][1] if m in kit.TX else (1, 1); k = max(1, round(2 * pi * r0 / tw)) if m in kit.TX else 1
    for i in range(n + 1): a = i * 2 * pi / n; s[0].extend(((x + cos(a) * r0, y0, z - sin(a) * r0), (x + cos(a) * r1, y1, z - sin(a) * r1))); s[1].extend(((cos(a), 0, -sin(a)),) * 2); s[2].extend(((i / n * k, -y0 / th), (i / n * k, -y1 / th))); s[3].extend((c, c))
    for i in range(n): q = o + 2 * i; s[4].extend((q, q + 2, q + 3, q, q + 3, q + 1))
    if cap: [tri(m, (x + cos(i * 2 * pi / n) * r1, y1, z - sin(i * 2 * pi / n) * r1), (x + cos((i + 1) * 2 * pi / n) * r1, y1, z - sin((i + 1) * 2 * pi / n) * r1), (x, y1, z), ((0, 0),) * 3, c) for i in range(n)]
def Ws(g, mn=.05): return [Wall(a, b) for a, b in edges(g) if dist(a, b) > mn]
def toward(W, d, mn=3): d = np.array(d, float) / hypot(*d); return max((w for w in W if w.L > mn), key=lambda w: w.n[0] * d[0] + w.n[1] * d[1] + min(w.L, 30) * .004)
def flat(m, g, y, col='#ffffff', up=True):
    w, h = kit.TX[m][1] if m in kit.TX else (1, 1)
    for q in geoms(g, .01):
        for t in shapely.constrained_delaunay_triangles(q).geoms:
            P = [(X(a), y, Z(b)) for a, b in list(t.exterior.coords)[:3]]
            if (np.cross(np.subtract(P[1], P[0]), np.subtract(P[2], P[0]))[1] < 0) == up: P = P[::-1]
            tri(m, *P, [(p[0] / w, p[2] / h) for p in P], L3(col))
off = lambda g, m: max(geoms(g.buffer(m * S, join_style=2, mitre_limit=3), 0) or [g], key=lambda q: q.area)
def band(g, y0, y1, out, col, m='v_st', tile=None, top=True, bot=True, inn=.5, yb=0):      # 건물을 도는 띠(밖으로 out)
    a, b = off(g, out), off(g, -inn)
    for w in Ws(a): w.y0 = yb; w.f(m, 0, w.L, 0, y0, y1, col, tile)
    r = a.difference(b); m2 = 'v_pl' if m == 'v_st' else m; top and flat(m2, r, y1, L3(col)); bot and flat(m2, r, y0, L3(col, .7), False)
# ── 입면 ──
def frame(w, p, q, o, ya, yb, c, e=.06, nx=1, ys=(), d=.07):      # 창틀과 세로살·가로살
    if LITE: return
    for u0, u1, v0, v1 in ((p, p + e, ya, yb), (q - e, q, ya, yb), (p, q, ya, ya + e), (p, q, yb - e, yb)): w.f('paint', u0, u1, o + d, v0, v1, c)
    for i in range(1, nx): u = p + (q - p) * i / nx; w.box('paint', u - e / 2, u + e / 2, o, o + d, ya, yb, c, 'frl')
    for v in ys: w.box('paint', p, q, o, o + d, v - e / 2, v + e / 2, c, 'ftb')
def punch(w, y0, nf, fh, n, ww, wh, sill, dep, col, tile, gl, fr, nx=2, ys=(), s0=0, s1=None, skip=None, m='v_st', blind=.14, silc=None, rim=None):      # 뚫린 창
    s1 = w.L if s1 is None else s1; st = (s1 - s0) / n; w.y0 = y0
    for j in range(nf):
        a, b = y0 + j * fh + sill, y0 + j * fh + sill + wh; w.f(m, s0, s1, 0, y0 + j * fh, a, col, tile); w.f(m, s0, s1, 0, b, y0 + (j + 1) * fh, col, tile); last = s0
        for i in range(n):
            if skip and skip(i, j): continue
            p = s0 + st * (i + .5) - ww / 2; q = p + ww; w.f(m, last, p, 0, a, b, col, tile); last = q; w.reveal(p, q, -dep, 0, a, b, col, silc); w.gl(p, q, -dep, a, b, pick(gl)); frame(w, p, q, -dep, a, b, fr, .06, nx, [a + wh * v for v in ys])
            if rq.random() < blind: u = rq.randrange(nx); w.f('paint', p + ww * u / nx + .05, p + ww * (u + 1) / nx - .05, -dep + .02, b - wh * rq.uniform(.25, .8), b - .05, rq.choice(BLIND))
            if rim: [w.box('paint', u0, u1, 0, .09, v0, v1, rim, 'frltb') for u0, u1, v0, v1 in ((p - .14, p, a - .14, b + .14), (q, q + .14, a - .14, b + .14), (p, q, b, b + .14), (p, q, a - .14, a))]
        w.f(m, last, s1, 0, a, b, col, tile)
def curtain(w, y0, nf, fh, bay, rows, rail, o=0, s0=0, s1=None, rd=.1, rh=.06, md=.07, mw=.05, vent=.012, mul=None, n=None, lit=.1):      # 유리벽. rows = 층 아래부터 (높이, 색들, 유리인가)
    s1 = w.L if s1 is None else s1; n = n or max(1, round((s1 - s0) / bay)); st = (s1 - s0) / n; tot = sum(r[0] for r in rows); mul = mul or rail; y1 = y0 + nf * fh
    for j in range(nf):
        y = y0 + j * fh
        for h, cs, v in rows:
            h = h * fh / tot
            if v:
                for i in range(n):
                    w.gl(s0 + i * st, s0 + (i + 1) * st, o, y, y + h, pick(cs)); r = rq.random()
                    if r < vent: w.vent(s0 + i * st + .05, s0 + (i + 1) * st - .05, o + .04, y + .1, min(.8, h * .4))
                    elif r < vent + lit: w.f('paint', s0 + i * st + .04, s0 + (i + 1) * st - .04, o + .012, y + h * rq.uniform(.3, .75), y + h, rq.choice(BLIND))
            else: w.f('v_gl', s0, s1, o + .004, y, y + h, L3(pick(cs), 1.15))
            if rd: w.box('paint', s0, s1, o, o + rd, y - rh / 2, y + rh / 2, rail, 'ftb')
            y += h
    rd and w.box('paint', s0, s1, o, o + rd, y1 - rh / 2, y1 + rh / 2, rail, 'ftb')
    if md: [w.box('paint', max(s0, s0 + i * st - mw / 2), min(s1, s0 + i * st + mw / 2), o, o + md, y0, y1, mul, 'frl') for i in range(n + 1)]
def ribbon(g, y0, nf, fh, sp, out, col, tile, gl, bay, mul, inn=.35, tr=(), m='v_st', gk=1.25, vent=.01, top=True):      # 돌띠 + 들어간 띠창이 건물을 돈다. sp 돌띠 높이(층 아래쪽)
    gi = off(g, -inn); E = Ws(gi)
    for j in range(nf):
        y = y0 + j * fh; band(g, y, y + sp, out, col, m, tile, inn=inn + .1, yb=y); a, b = y + sp, y + fh
        for w in E:
            n = max(1, round(w.L / bay)); st = w.L / n
            for i in range(n):
                w.gl(i * st, (i + 1) * st, 0, a, b, pick(gl), gk); w.box('paint', i * st - .035, i * st + .035, 0, .08, a, b, mul, 'frl'); r = rq.random()
                if r < .13: w.f('paint', i * st + .05, (i + 1) * st - .05, .015, b - (b - a) * rq.uniform(.2, .6), b, rq.choice(BLIND))
                elif r < .13 + vent: w.vent(i * st + .05, (i + 1) * st - .05, .05, a + .1, .7)
            [w.box('paint', 0, w.L, 0, .07, a + (b - a) * t - .03, a + (b - a) * t + .03, mul, 'ftb') for t in tr]
def lobby(w, y0, y1, o=0, s0=0, s1=None, bay=2.4, ys=(), col='#5f676b', door=(), mw=.09, md=.14, tint='#ffffff', dh=2.5):      # 안이 비치는 유리 로비
    s1 = w.L if s1 is None else s1; n = max(1, round((s1 - s0) / bay)); st = (s1 - s0) / n; u = (w.h % 20) / 20
    w.f('v_lob', s0, s1, o, y0, y1, tint, None, ((u + s0 / 20, 1), (u + s1 / 20, 1), (u + s1 / 20, max(0, 1 - (y1 - y0) / 8)), (u + s0 / 20, max(0, 1 - (y1 - y0) / 8))))
    for i in range(n + 1): c = s0 + i * st; w.box('paint', max(s0, c - mw / 2), min(s1, c + mw / 2), o, o + md, y0, y1, col, 'frl')
    for y in (*ys, y1 - .1, y0 + .05): w.box('paint', s0, s1, o, o + md * .8, y - .05, y + .05, col, 'ftb')
    for t in door: c = s0 + (s1 - s0) * t; doors(w, c, y0, o + md * .7, dh)
def doors(w, c, y, o, h=2.5, n=2, col='#2f3336', wd=.95):          # 유리 여닫이문
    a, b = c - wd * n / 2, c + wd * n / 2; w.f('v_lob', a, b, o + .01, y, y + h, '#d9e0e0', None, ((.1, 1), (.22, 1), (.22, .7), (.1, .7)))
    for i in range(n + 1): w.box('paint', a + i * wd - .05, a + i * wd + .05, o, o + .09, y, y + h, col, 'frl')
    w.box('paint', a - .05, b + .05, o, o + .1, y + h, y + h + .12, col, 'ftbrl'); w.f('paint', a, b, o + .05, y, y + .12, col)
    for i in range(n): q = a + i * wd + (wd - .2 if i % 2 == 0 else .2); w.box('paint', q - .02, q + .02, o + .09, o + .15, y + .8, y + 1.7, '#d5d9db', 'frltb')
def revolve(w, c, y, o, r=1.5, h=2.6, col='#b9bdbf'):              # 회전문
    p = w.P(c, o, 0); N = 16; Q = lambda i, rr, yy: (p[0] + cos(i * 2 * pi / N) * rr, yy, p[2] - sin(i * 2 * pi / N) * rr)
    for i in range(N): quad('v_lob', Q(i, r, y), Q(i + 1, r, y), Q(i + 1, r, y + h), Q(i, r, y + h), ((.1 + i * .02, 1), (.12 + i * .02, 1), (.12 + i * .02, .7), (.1 + i * .02, .7)), L3('#c9d2d0')); i % 4 == 0 and bar('paint', Q(i, r + .02, y), Q(i, r + .02, y + h), .09, col)
    cyl('paint', p[0], p[2], y + h, y + h + .7, r + .12, n=20, col=col); cyl('paint', p[0], p[2], y, y + .06, r + .12, n=20, col='#8d9193')
def pilasters(w, y0, nf, fh, n, pw, pd, col, rows, gl_, rail, belt='#77797a', s0=0, s1=None, grp=2, bh=.35, bd=.28, nx=2, tile=(1.2, .9), first=True, o=0, md=.16):      # 돌기둥 사이 창(상공회의소): grp층마다 굵은 처마선
    s1 = w.L if s1 is None else s1; st = (s1 - s0) / n; y1 = y0 + nf * fh; w.y0 = y0; tot = sum(r[0] for r in rows)
    for i in range(n + 1): c = s0 + i * st; a, b = max(s0, c - pw / 2), min(s1, c + pw / 2); w.box('v_st', a, b, o, o + pd, y0, y1, vary(col, .04), 'frl', tile)
    for i in range(n):
        p, q = s0 + i * st + pw / 2, s0 + (i + 1) * st - pw / 2; g = (q - p) / nx
        for k in range(1, nx): w.box('paint', p + k * g - .05, p + k * g + .05, o, o + md, y0, y1, '#9a9d9b', 'frl')
        for j in range(nf):
            y = y0 + j * fh
            for h, cs, v in rows:
                h = h * fh / tot
                for k in range(nx):
                    (w.gl if v else lambda a, b, oo, c0, c1, cc: w.f('v_gl', a, b, oo, c0, c1, L3(cc, 1.15)))(p + k * g, p + (k + 1) * g, o, y, y + h, pick(cs))
                    if v and rq.random() < .22: w.f('paint', p + k * g + .05, p + (k + 1) * g - .05, o + .012, y + h * rq.uniform(.1, .7), y + h, rq.choice(BLIND))
                    elif v and rq.random() < .03: w.vent(p + k * g + .06, p + (k + 1) * g - .06, o + .04, y + .08, .6)
                w.box('paint', p, q, o, o + .08, y - .04, y + .04, rail, 'ftb'); y += h
    for j in range(0 if first else grp, nf + 1, grp): y = y0 + j * fh; w.box('paint', s0, s1, o, o + pd + bd, y - bh / 2, y + bh / 2, belt, 'frltb'); w.box('paint', s0, s1, o, o + pd + bd * .5, y - bh * .5 - .16, y - bh / 2, '#8f9190', 'fb')
def shopfront(w, s0, s1, y, h, k, fr='#2e3134', o=.04, door=.5, base=.35, bc='#77736b'):      # 가게 앞: 안 그림 + 문틀 + 유리문 + 걸레받이
    n = max(2, round((s1 - s0) / 1.5)); st = (s1 - s0) / n; d = min(n - 1, int(n * door)); w.pic(f'v_shop{k % 6}', s0, s1, o, y, y + h, 0, min(1, (s1 - s0) / 5))
    for i in range(n + 1): c = s0 + i * st; w.box('paint', max(s0, c - .045), min(s1, c + .045), o, o + .1, y, y + h, fr, 'frl')
    w.box('paint', s0, s1, o, o + .11, y + h - .1, y + h, fr, 'ftb'); w.box('paint', s0, s1, o, o + .08, y + h * .76, y + h * .76 + .06, fr, 'ftb')
    for i in range(n): i != d and w.box('v_pl', s0 + i * st, s0 + (i + 1) * st, o, o + .09, y, y + base, bc, 'ft')
    c = s0 + (d + .8) * st; w.box('paint', c - .02, c + .02, o + .1, o + .16, y + .8, y + 1.6, '#d9dcde', 'frltb'); w.box('v_pl', s0 + d * st - .1, s0 + (d + 1) * st + .1, o, o + .55, y - .1, y + .05, '#b9b5ac', 'frlt')
def awning(w, s0, s1, y, c, d=1.1): P = w.P; a, b, e, f = P(s0, .05, y + .6), P(s1, .05, y + .6), P(s1, d, y), P(s0, d, y); quad('paint', f, e, b, a, None, L3(c)); quad('paint', e, f, a, b, None, L3(c, .6)); w.box('paint', s0, s1, d - .03, d, y - .22, y, c, 'fk'); [bar('paint', P(t, .05, y), P(t, d, y), .04, '#8d9194') for t in (s0 + .05, s1 - .05)]
def aircon(w, s, y): w.box('paint', s, s + .85, .1, .45, y, y + .65, '#dcdedd', 'frltb'); w.f('paint', s + .1, s + .6, .455, y + .1, y + .55, '#7d8285'); [w.f('paint', s + .1, s + .6, .46, y + .1 + i * .11, y + .13 + i * .11, '#c9cccc') for i in range(4)]; w.box('paint', s, s + .85, 0, .4, y - .06, y, '#9a9d9e', 'fb')
def ledge(w, s0, s1, y, h, d, col, m='v_pl', fc='frltb'): w.box(m, s0, s1, 0, d, y, y + h, col, fc)
# ── 옥상 ──
def parapet(g, y, h, col, t=.4, m='v_pl', floor='v_pl', fcol='#8f9390'):
    i = off(g, -t); flat(floor, i, y, fcol); [w.f(m, 0, w.L, 0, y, y + h, col) for w in Ws(g)]; flat('v_pl', g.difference(i), y + h, col); [quad('paint', (b[0], y, b[1]), (a[0], y, a[1]), (a[0], y + h, a[1]), (b[0], y + h, b[1]), None, L3(col, .8)) for a, b in edges(i)]
def ctower(x, z, y, r=2.1, h=2.6): cyl('v_pl', x, z, y, y + h, r, n=20, col='#dcdcd6', cap=False); cyl('v_pl', x, z, y + h, y + h + .5, r * 1.02, r * .86, 20, '#cfcfc8', False); cyl('paint', x, z, y + h - .2, y + h - .1, r * .9, n=20, col='#3b3e40'); cyl('paint', x, z, y + h - .1, y + h + .12, .3, n=10, col='#a9acac'); [bar('paint', (x, y + h, z), (x + cos(a) * r * .84, y + h, z + sin(a) * r * .84), .22, '#9a9ea0') for a in np.arange(0, 2 * pi, pi / 3)]
def ahu(f, a, b, y, w=3, d=1.6, h=1.7, c='#d9dbd8'): box3('v_pl', f, a - w / 2, a + w / 2, b - d / 2, b + d / 2, y + .25, y + h, L3(c), 'nsewt'); [box3('paint', f, a - w / 2 + .2 + i * w / 3, a - w / 2 + w / 3 - .05 + i * w / 3, b + d / 2, b + d / 2 + .03, y + .5, y + h - .3, '#7c8183', 's') for i in range(3)]; box3('paint', f, a - w / 2, a + w / 2, b - d / 2, b + d / 2, y, y + .25, '#6f7375', 'nsew'); q = f(a + w * .2, b, 0); cyl('paint', q[0], q[2], y + h, y + h + .25, .55, n=12, col='#5d6163')
def duct(f, a0, b0, a1, b1, y): bar('v_pl', f(a0, b0, y + .5), f(a1, b1, y + .5), .7, L3('#c3c6c4'))
def hut(g, y, h, col, tile=(1.6, .9), lv=False): [w.f('v_lv' if lv else 'v_st', 0, w.L, 0, y, y + h, col, tile) for w in Ws(g)]; flat('v_pl', g, y + h, '#9a9d9a'); [w.box('paint', -.1, w.L + .1, -.05, .12, y + h - .25, y + h + .1, '#b9bbb8', 'frltb') for w in Ws(g)]
def mast(x, z, y, h=9): cyl('paint', x, z, y, y + h * .6, .09, .07, 6, '#d9dcdd', False); cyl('paint', x, z, y + h * .6, y + h, .05, .02, 5, '#d8452f', False)
def railing(P, y, h=1.1, col='#aab0b2', step=1.6, k=3):
    for a, b in zip(P, P[1:]):
        L = dist(a, b); n = max(1, round(L / step)); [bar('paint', (a[0] + (b[0] - a[0]) * i / n, y, a[1] + (b[1] - a[1]) * i / n), (a[0] + (b[0] - a[0]) * i / n, y + h, a[1] + (b[1] - a[1]) * i / n), .05, col) for i in range(n + 1)]; [bar('paint', (a[0], y + h * (j + 1) / k, a[1]), (b[0], y + h * (j + 1) / k, b[1]), .045, col) for j in range(k)]
def mark(m, c, y, w, h, ang): f = Fr(c[0], c[1], ang); quad(m, f(-w / 2, h / 2, y), f(w / 2, h / 2, y), f(w / 2, -h / 2, y), f(-w / 2, -h / 2, y), ((0, 1), (1, 1), (1, 0), (0, 0)))

# 세운상가군 모델 — python3 build.py 출력폴더 → north·mid·sam·south·around·signs .glb, centers.json, shop_slots.json, walks.json
import sys
import kit; from kit import *
OUT_ = sys.argv[1]; os.makedirs(OUT_, exist_ok=True); CEN, WALK = {}, {}
CP = dict(north=(-3980, -2560), mid=(-3955, -2230), sam=(-3925, -1860), south=(-3895, -1440), alleyN=(-3970, -2540), alleyS=(-3900, -1640), signs=(-3940, -2000))      # 기준점(5raw 격자 위)
def done(k, root):
    cx, cz = CP[k][0] / S, CP[k][1] / S
    for g in G.values(): g[0][:] = [(p[0] - cx, p[1], p[2] - cz) for p in g[0]]
    save(f'{OUT_}/{k}.glb', root, G); CEN[k] = CP[k]; G.clear()
V = lambda u, z, y: V3(P(u, z), y)
def UV(m, *q): t = TX[m][1] if m in TX else (1, 1); return [(a / t[0], b / t[1]) for a, b in q]
def top(m, u0, u1, z0, z1, y, col=None, down=False, d=12):      # 가로 누운 띠. y = 함수(z) 또는 숫자
    f = y if callable(y) else (lambda z: y); n = max(1, ceil((z1 - z0) / d)) if callable(y) else max(1, ceil((z1 - z0) / 120)); zs = np.linspace(z0, z1, n + 1)
    for a, b in zip(zs, zs[1:]):
        q = [(u0, b), (u1, b), (u1, a), (u0, a)]; p = [V(u, z, f(z)) for u, z in q]; t = UV(m, *[(u / S, z / S) for u, z in q]); quad(m, *(p[::-1] if down else p), t[::-1] if down else t, col)
def side(s, z0, z1, u): return Wall(P(u, z1), P(u, z0)) if s > 0 else Wall(P(-u, z0), P(-u, z1))      # s = +1 동쪽을 보는 벽, -1 서쪽
def end(s, u0, u1, z): return Wall(P(u0, z), P(u1, z)) if s > 0 else Wall(P(u1, z), P(u0, z))             # s = +1 남쪽을 보는 벽, -1 북쪽
def rib(m, s, z0, z1, u, y0, y1, d=12, col=None):        # 높이가 z를 따라 바뀌는 세로 면(s 쪽을 본다)
    n = max(1, ceil((z1 - z0) / d)); zs = np.linspace(z0, z1, n + 1); t = TX[m][1] if m in TX else (1, 1)
    for a, b in zip(zs, zs[1:]):
        l, r = (b, a) if s > 0 else (a, b); U = u if s > 0 else -u; h = (y1(l) - y0(l)) / t[1]; ul, ur = (-l / S / t[0], -r / S / t[0]) if s > 0 else (l / S / t[0], r / S / t[0]); quad(m, V(U, l, y0(l)), V(U, r, y0(r)), V(U, r, y1(r)), V(U, l, y1(l)), ((ul, .998), (ur, .998), (ur, .998 - min(h, .996) if TX.get(m, (0, 0, 0))[2] else .998 - h), (ul, .998 - min(h, .996) if TX.get(m, (0, 0, 0))[2] else .998 - h)), col)
def two(m, z0, z1, u, h, y=DK, s=1):                     # 난간: 부호 붙은 u, 양쪽에서 보인다
    rib(m, 1, z0, z1, u, y, lambda z: y(z) + h); rib(m, -1, z0, z1, -u, y, lambda z: y(z) + h)
def cap(m, u0, u1, z, h, y=None): y = DK(z) if y is None else y; [end(s, u0, u1, z).face(m, 0, abs(u1 - u0) / S, y, y + h, v0=y) for s in (1, -1)]
def col(p, r, y0, y1, c, n=8): cyl('paint', p, y0, y1, r, r, n, c, False)
GY = lambda u, z: yg(P(u, z))
# ── 보행데크 ── STAIR: (쪽, 위 끝 z, 내려가는 방향)
STAIR = {'north': [(-1, -2636, -1), (1, -2500, -1)], 'mid': [(-1, -2352, 1), (1, -2130, -1)], 'sam': [(-1, -2008, -1), (1, -1800, -1)], 'south': [(1, -1560, -1), (-1, -1440, 1), (-1, -1272, -1), (1, -1290, -1)]}
def gaps(pt, s): return sorted([tuple(sorted((z, z - d * 4))) for q, z, d in STAIR[pt] if q == s])
def rails(m, pt, s, z0, z1, h, u=35):
    a = z0
    for g0, g1 in gaps(pt, s) + [(z1, z1)]:
        if g0 > a + .5: two(m, a, min(g0, z1), s * u, h)
        a = max(a, g1)
def slab(s, u0, u1, z0, z1, mt, ms, mb, th=.45, beam=.95, step=9.4, hole=()):
    a, b = (u0, u1) if s > 0 else (-u1, -u0); zz = [z0] + [v for h in hole for v in h] + [z1]
    for i in range(0, len(zz), 2): top(mt, a, b, zz[i], zz[i + 1], DK); top(mb, a, b, zz[i], zz[i + 1], lambda z: DK(z) - th, None, True)
    for h0, h1 in hole:                                  # 아래로 빛이 드는 네모 구멍: 길 쪽 반만 뚫는다
        m = (u0 + u1) / 2 - 1; c, d = (u0, m) if s > 0 else (-m, -u0); top(mt, c, d, h0, h1, DK); top(mb, c, d, h0, h1, lambda z: DK(z) - th, None, True); e, f = (u1 - 3, u1) if s > 0 else (-u1, -u1 + 3); top(mt, e, f, h0, h1, DK); top(mb, e, f, h0, h1, lambda z: DK(z) - th, None, True)
        two('railW', h0, h1, s * m, 1.1); two('railW', h0, h1, s * (u1 - 3), 1.1); q = sorted((s * m, s * (u1 - 3))); cap('railW', *q, h0, 1.1); cap('railW', *q, h1, 1.1)
    for u, q in ((u1, s), (u0, -s)): rib(ms, q, z0, z1, u if q == s else -u, lambda z: DK(z) - beam, lambda z: DK(z) + .04) if q == s else rib(ms, q, z0, z1, -u0, lambda z: DK(z) - beam, lambda z: DK(z))
    for z, q in ((z0, -1), (z1, 1)): w = end(q, a, b, z); w.face(ms, 0, w.L, DK(z) - beam, DK(z))
    for z in np.arange(z0 + step / 2, z1, step):
        w = end(1, a, b, z); w.box(ms, .1, w.L - .1, -.2, .2, DK(z) - beam, DK(z) - th, None, 'fkb')
def stair(pt, s, zt, d, tr='conc', rl='railW', u0=35, u1=39.6):
    yt = DK(zt); a, b = (u0, u1) if s > 0 else (-u1, -u0); top('deckp', a, b, *sorted((zt, zt - d * 4)), DK); top(tr, a, b, *sorted((zt, zt - d * 4)), lambda z: DK(z) - .4, None, True)
    z_, u_ = zt - d * 4, s * u1; rib(tr, s, *sorted((zt, z_)), u1, lambda z: DK(z) - .4, DK); two(rl, *sorted((zt, z_)), u_, 1.1); cap(rl, a, b, z_, 1.1); w = end(-d, a, b, z_); w.face(tr, 0, w.L, DK(z_) - .4, DK(z_))
    run = .29 * S; yb = GY(s * 37, zt + d * 20); n = ceil((yt - yb) / .168); r = (yt - yb) / n; L = []
    for i in range(n):
        z0_, z1_ = zt + d * run * i, zt + d * run * (i + 1); y = yt - r * (i + 1); w = end(d, a, b, z0_); w.face(tr, 0, w.L, y, y + r); top(tr, a, b, *sorted((z0_, z1_)), y)
    zb = zt + d * run * n; f = lambda z: yt + (yb - yt) * (z - zt) / (zb - zt); e = sorted((zt, zb)); top(tr, a, b, *e, lambda z: f(z) - .42, None, True, 99)
    for U, q in ((u1, s), (u0, -s)): rib(tr, q, *e, U if q == s else -U, lambda z: f(z) - .42, lambda z: f(z) + .05, 99); two(rl, *e, s * U, 1.1, f)
    for z in (zt - d * 2, zt + d * run * n * .45): yk = min(DK(z), f(z) if (z - zt) * d > 0 else 99) - .42; [col(P(s * u, z), .16, GY(s * u, z) - .5, yk, '#5d6066' if tr == 'steel' else '#d5d6d2') for u in (35.8, 38.8)]
    WALK.setdefault(pt, []).append((f'{"동" if s > 0 else "서"}쪽 계단 {int(-zt)}', 'stairs', 2., [(s * 32, zt - d * 2, None), (s * 37.3, zt - d * 2, None), (s * 37.3, zt, None), (s * 37.3, zb, yb)]))
def walk(pt, name, pts, w=2.4, kind='deck'): WALK.setdefault(pt, []).append((name, kind, w, [(u, z, None) for u, z in pts]))
def line(u, z0, z1, n=None): n = n or max(2, int(abs(z1 - z0) / 14) + 1); return [(u, z) for z in np.linspace(z0, z1, n)]
def piers(s, z0, z1, u, r, c, step=18.7, sq=None):
    for z in np.arange(z0 + 5, z1 - 2, step):
        y0, y1 = GY(s * u, z) - .6, DK(z) - .9
        if sq: post(sq, P(s * u, z), 0, .75, .75, y0, y1, None, 'frlk')
        else: col(P(s * u, z), r, y0, y1, c, 10)
def elevator(s, z, u=37.5):
    p = P(s * u, z); y0, y1 = GY(s * u, z), DK(z) + 3.6; w = cw(p, 0, 2.6)
    for a in (-1.3, 1.3):
        for b in (-1.3, 1.3): q = (p[0] + a * S, p[1] + b * S); col(q, .09, y0 - .4, y1, '#5e6c76', 5)
    for an in (0, pi / 2, pi, -pi / 2): q = (p[0] - sin(an) * 1.3 * S, p[1] + cos(an) * 1.3 * S); v = cw(q, an, 2.6); v.face('elev', 0, 2.6, y0, y1)
    w.box('paint', -.1, 2.7, -1.4, 1.4, y1, y1 + .25, '#7b868d', 'frltkb'); w.box('paint', .4, 2.2, -.9, .9, y0 + 3.2, y0 + 5.4, '#d9dcdd', 'frltkb')
    a, b = sorted((s * 35, s * (u - 1.9))); b > a and (top('steel', a, b, z - 2, z + 2, DK), top('steel', a, b, z - 2, z + 2, lambda q: DK(q) - .3, None, True))
# ── 상가 몸체 ──
def shopfront(s, z0, z1, u, f2, y2, rec=1.2, cl='#cfc8b4', k0=0):      # 1층 가게 + 2층 벽(데크까지). y2(z) = 2층 윗선
    n = max(1, round((z1 - z0) / S / 6)); zs = np.linspace(z0, z1, n + 1)
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        m = (a + b) / 2; g = GY(s * u, m); w = side(s, a, b, u - rec * S); w.face('shop', 0, w.L, g - .5, g + 3.9, u0=((i + k0) * 7 % 6) * 6, v0=g - .1); w = side(s, a, b, u); c = y2(m); w.face(f2, 0, w.L, g + 3.9, c, u0=(i % 2) * 6, v0=g + 3.9)
        q = (u - rec * S, u) if s > 0 else (-u, -u + rec * S); top('paint', *q, a, b, g + 3.9, '#bdb7a6', True)
        post('paint', P(s * (u - .5), a), 0, .65, .65, g - .6, g + 3.9, cl, 'frlk')
def strip_shop(s, u0, u1, z, tex2, y2, rec=1.0):          # 끝벽(남·북) 1·2층
    w = end(s, u0, u1, z); g = min(GY(u0, z), GY(u1, z)); w.face('shop', 0, w.L, g - .5, g + 3.9, u0=6, v0=g - .1); w.face(tex2, 0, w.L, g + 3.9, y2, v0=g + 3.9)
def block(u, z0, z1, y0, y1, tex, roof, par=.8, ends=True, v0=None, pc='#cfcabc'):      # 네모 몸체 + 난간벽
    v0 = y0 if v0 is None else v0
    for s in (1, -1): w = side(s, z0, z1, u); w.face(tex, 0, w.L, y0, y1, v0=v0)
    if ends: [(lambda w: w.face(tex, 0, w.L, y0, y1, v0=v0))(end(s, -u, u, z)) for s, z in ((1, z1), (-1, z0))]
    top(roof, -u, u, z0, z1, y1)
    if par:
        for s in (1, -1): side(s, z0, z1, u).box('paint', 0, (z1 - z0) * 1.0031 / S, -.25, .04, y1, y1 + par, pc, 'ftk'); z = z1 if s > 0 else z0; w = end(s, -u, u, z); w.box('paint', 0, w.L, -.25, .04, y1, y1 + par, pc, 'ftk')
def core(u, z, a, b, y, h, c='#d5d1c5', tank=False):      # 옥탑
    w = cw(P(u, z), 0, a); w.box('paint', 0, a, -b / 2, b / 2, y, y + h, c, 'frltk'); w.box('paint', a * .4, a * .4 + 1, b / 2, b / 2 + .03, y, y + 2.1, '#5b6166', 'f'); tank and cyl('paint', P(u + 9, z + 4), y + .8, y + 3, 1.3, 1.3, 10, '#4f86b8')
def mall(k, f2, tex, roof, z_ends=(1, 1), setb=5):
    z0, z1, n, lo, up = BL[k]; zm = (z0 + z1) / 2; D_ = DK(zm); yp = D_ + 7.5; H = yp + 3 * (n - 4); L = (z1 - z0) / S
    for s in (1, -1):
        shopfront(s, z0, z1, lo, f2, lambda z: DK(z), k0=int(s > 0) * 3 + len(k)); m = max(1, round(L / 12)); zs = np.linspace(z0, z1, m + 1)
        for i, (a, b) in enumerate(zip(zs, zs[1:])): c = DK((a + b) / 2); w = side(s, a, b, lo); w.face('f34', 0, w.L, c - .3, yp, u0=i * 4, v0=c)
        side(s, z0, z1, lo).box('paint', 0, L * 1.003, 0, .5, yp - .25, yp, '#c9c4b4', 'ftb')
    for s, z, on in ((-1, z0, z_ends[0]), (1, z1, z_ends[1])):
        strip_shop(s, -lo, lo, z, f2, DK(z)); w = end(s, -lo, lo, z); w.face('f34' if on else f2, 0, w.L, DK(z), yp, v0=DK(z))
    top('rfC', -lo, lo, z0, z1, yp); [side(s, z0, z1, lo).box('paint', 0, L, -.2, 0, yp, yp + .9, '#cfcabc', 'ftk') for s in (1, -1)]
    block(up, z0 + setb, z1 - setb, yp, H, tex, roof); return D_, yp, H
# ━━ 1. 북쪽: 다시세운광장 + 세운상가 ━━
kit.PART[0] = '세운상가'; z0, z1 = -2750, -2674; ya = lambda z: max(GY(-20, z), GY(20, z)) + 3.3 * max(0, (z - z0 - 8) / (z1 - z0 - 8)); yt = ya(z1)
top('plz', -19.5, 17, z0, z1, ya); top('plz', -19.5, 17, z1, -2663, yt)
for s, u in ((-1, 19.5), (1, 17)): U = s * u; rib('conc', s, z0, -2663, u, lambda z: GY(U, z) - .6, lambda z: ya(z) if z < z1 else yt); two('railW', z0 + 26, -2663, U, 1.1, lambda z: ya(min(z, z1)))
w = end(-1, -19.5, 17, z0); w.face('conc', 0, w.L, GY(0, z0) - .6, ya(z0))
yd = DK(-2650); n = ceil((yd - yt) / .168); r = (yd - yt) / n; ru = .29 * S; zs0 = -2650 - ru * n
top('plz', -19.5, 17, -2663, zs0, yt) if zs0 > -2663 else None
for i in range(n): z = zs0 + ru * i; y = yt + r * (i + 1); w = end(-1, -9, 9, z); w.face('conc', 0, w.L, y - r, y); top('plz', -9, 9, z, z + ru, y)
fs = lambda z: yt + (yd - yt) * (z - zs0) / (-2650 - zs0)
for s in (1, -1): rib('conc', s, zs0, -2650, 9, lambda z: GY(s * 9, z) - .5, lambda z: fs(z) + .05, 99); two('railW', zs0, -2650, s * 9, 1.1, fs); u0, u1 = (9, 17) if s > 0 else (-19.5, -9); w = end(1, u0, u1, max(zs0, -2663)); w.face('conc', 0, w.L, GY(u0, -2660) - .6, yt); cap('railW', u0, u1, max(zs0, -2663), 1.1, yt)
two('railW', zs0, -2650, 0, 1.0, fs)
w = end(-1, -19.5, 17, z0); post('conc', P(-14, z0 + 5), pi, 5.6, .5, GY(-14, z0) - .3, GY(-14, z0) + 1.5); sign('plaza', cw(P(-14, z0 + 4.55), pi, 5.6), 2.8, GY(-14, z0) + .35, .03)
for z in range(-2738, -2674, 15): tree(P(-31.5, z), GY(-31.5, z) - .2, 4.2); post('paint', P(-31.5, z), 0, 1.5, 1.5, GY(-31.5, z) - .3, GY(-31.5, z) + .12, '#8c877e', 'frltk')
for z in range(-2728, -2680, 15): [post('wood', P(u, z), pi / 2, 3, .55, ya(z) - .3, ya(z) + .45) for u in (-13, 11)]
slab(1, -35, 35, -2650, -2634, 'deckp', 'wmet', 'wmet'); [two('railW', -2650, -2634, s * 35, 1.1) for s in (1,)]; cap('railW', -35, -9, -2650, 1.1); cap('railW', 9, 35, -2650, 1.1); [col(P(u, z), .3, GY(u, z) - .5, DK(z) - .9, '#dcdedb', 10) for u in (-33.5, -12, 12, 33.5) for z in (-2648, -2636)]
cap('railW', -20, 20, -2634, 1.1)
two('railW', -2640, -2634, -35, 1.1) if 0 else None
D_, yp, H = mall('sewoon', 'f2b', 'f_sewoon', 'rfC')
for s in (1, -1):                                         # 옛 콘크리트 데크 + 새 흰 철골 데크
    slab(s, 20, 31.7, -2634, -2464, 'deckp', 'conc', 'conc'); slab(s, 31.7, 35, -2634, -2464, 'deckp', 'wmet', 'wmet', .4, .8); rails('railW', 'north', s, -2634, -2464, 1.1); piers(s, -2634, -2464, 31.5, .4, None, 18.7, 'conc'); piers(s, -2634, -2464, 34.4, .2, '#dcdedb')
    a, b = (20, 29) if s < 0 else (20, 35); cap('railW', *sorted((s * a, s * b)), -2464, 1.1)
    for i, z in enumerate(np.arange(-2590, -2478, 17)):   # 메이커스 큐브
        if any(g0 - 6 < z < g1 + 6 for g0, g1 in gaps('north', s)) or i % 4 == 3: continue
        w = side(s, z - 4.6, z + 4.6, 35); y = DK(z); w.box('paint', 0, w.L, -2.9, -.25, y, y + 2.9, '#e9eae7', 'frltk'); w.back('elev', .4, w.L - .4, y + .15, y + 2.6, -2.93); w.face('lobby', .4, w.L - .4, y + .9, y + 2.5, -.22)
w = end(-1, -14, 14, -2631); g = GY(0, -2631); w.box('lobby', 0, w.L, -7, 0, g - .5, DK(-2631) - .9, None, 'frl'); w.box('lobby', 0, w.L, -7, 0, DK(-2631), yp + 3.4, None, 'frlt', 'rfW'); w.box('paint', -.3, w.L + .3, -7, .5, yp + 1.5, yp + 3.5, '#75797d', 'frltb'); sign('maker', w, w.L / 2, yp + 1.65, .54)
p = P(11.5, -2624.5); post('paint', p, 0, 3.2, 3.0, yp + 3.4, yp + 16.5, '#4b4636', 'frltk'); [sign('tower', cw((p[0] - sin(a) * 1.53 * S, p[1] + cos(a) * 1.53 * S), a, 3.0), 1.5, yp + 5.4, .05) for a in (pi, -pi / 2, pi / 2)]
for u in (-13, 13): two('railD', -2612, -2476, u, 1.1, lambda z: H + .05)      # 서울옥상
top('wood', -13, 13, -2612, -2560, H + .07); [cap('railD', -13, 13, z, 1.1, H) for z in (-2612, -2476)]; core(5, -2540, 7, 5, H, 3.2); core(-5, -2500, 6, 5, H, 3.2, tank=True); w = cw(P(0, -2608), pi, 10); w.box('wood', 0, 10, -5, 0, H, H + 1.2, None, 'frltk'); [w.box('wood', 2, 8, -5 - .6 * i, -5 - .6 * (i - 1), H, H + 1.2 - .3 * i, None, 'rltk') for i in range(1, 4)]; w = cw(P(0, -2560), 0, 6); w.box('paint', 0, 6, 0, .3, H, H + 2, '#3b3c40', 'frltk'); sign('roofd', w, 3, H + .6, .34)
top('lobby', -4, 4, -2590 + 40, -2490, H + .5) if 0 else None
w = end(-1, -17, 17, -2615); sign('sroof', w, 8, H - 2.5, .12)
for s, z in ((-1, -2474), (1, -2474)): w = cw((P(s * 31.5, z)[0], P(s * 31.5, z)[1] + .48 * S), 0, 1); sign('ent', w, .5, GY(s * 31.5, z) + 2.0, .02)
w = end(1, -20, 20, -2468); sign('park', w, w.L / 2, GY(0, -2468) + 4.3, .12)
for i, (s, z, k) in enumerate(((-1, -2600, 's3'), (-1, -2570, 's6'), (-1, -2540, 's15'), (-1, -2512, 's2'), (1, -2590, 's3'), (1, -2550, 's6'), (1, -2510, 's15'))): w = side(s, z - 8, z + 8, 20); sign(k, w, w.L / 2, GY(s * 20, z) + 2.95, .05)
[stair('north', *q) for q in STAIR['north']]; elevator(-1, -2585)
for s in (1, -1): walk('north', f'세운상가 {"동" if s > 0 else "서"}쪽 데크', line(s * 24.5, -2642, -2470))
walk('north', '세운상가 앞 데크', line(0, -2642, -2642, 2) and [(-33, -2642), (-16, -2642), (0, -2642), (16, -2642), (33, -2642)]); WALK['north'].append(('다시세운광장', 'plaza', 3, [(0, z, ya(z) if z < z1 else yt) for z in np.linspace(z0 + 1, zs0, 8)])); WALK['north'].append(('광장 계단', 'stairs', 3, [(-4.5, zs0, yt), (-4.5, -2650, yd), (-4.5, -2642, None)]))
done('north', 'SewoonNorth')
# ━━ 2. 청계·대림상가 + 다시세운보행교 ━━
slab(-1, 29, 35, -2464, -2376, 'deckp', 'wmet', 'wmet', .5, 1.15); two('railW', -2464, -2376, -35, 1.15); two('railW', -2464, -2376, -29, 1.15)      # 청계천 위 다리
for z in (-2461, -2377):                                  # 길 양옆에 다리를 벌린 흰 기둥
    for u in (-22, -37.5): post('wmet', P(u, z), 0, .9, 1.1, GY(u, z) - .8, DK(z) - 1.1, None, 'frlk')
    w = end(1, -38, -21.5, z); w.box('wmet', 0, w.L, -.55, .55, DK(z) - 2.0, DK(z) - 1.1, None, 'frltkb')
walk('mid', '다시세운보행교', line(-32, -2468, -2372), 2.2)
D_, yp, H1 = mall('cheonggye', 'f2b', 'f_daerim', 'rfW', (1, 0), 4); H2 = mall('daerim', 'f2c', 'f_daerim', 'rfG', (0, 1), 4)[2]
for s in (1, -1):
    slab(s, 20, 31.7, -2376, -2088, 'deckp', 'conc', 'conc'); slab(s, 31.7, 35, -2376, -2088, 'deckp', 'wmet', 'wmet', .4, .8); rails('railW', 'mid', s, -2376, -2088, 1.1); piers(s, -2376, -2088, 31.5, .4, None, 18.7, 'conc'); piers(s, -2376, -2088, 34.4, .2, '#dcdedb')
    cap('railW', *sorted((s * 20, s * (29 if s < 0 else 35))), -2376, 1.1); cap('railW', *sorted((s * 20, s * 29)), -2088, 1.1)
    for i, z in enumerate(np.arange(-2330, -2100, 17)):
        if any(g0 - 6 < z < g1 + 6 for g0, g1 in gaps('mid', s)) or i % 4 == 1: continue
        w = side(s, z - 4.6, z + 4.6, 35); y = DK(z); w.box('paint', 0, w.L, -2.9, -.25, y, y + 2.9, '#e9eae7' if i % 3 else '#6c8fa0', 'frltk'); w.back('elev', .4, w.L - .4, y + .15, y + 2.6, -2.93); w.face('lobby', .4, w.L - .4, y + .9, y + 2.5, -.22)
    walk('mid', f'청계·대림상가 {"동" if s > 0 else "서"}쪽 데크', line(s * 24.5, -2372, -2092))
slab(1, -20, 20, -2376, -2363, 'deckp', 'conc', 'conc'); cap('railW', -20, 20, -2376, 1.1); [post('conc', P(u, -2374), 0, .8, .8, GY(u, -2374) - .5, DK(-2374) - .9, None, 'frlk') for u in (-16, -5, 5, 16)]
w = end(-1, -20, 20, -2362); sign('cg', w, w.L / 2, yp - 2.0, .1); w = end(-1, -20, 20, -2376); sign('burim', w, 21, DK(-2376) - 1.5 + .2, .08, 5.4, 1.15)
w = end(1, -20, 20, -2092); sign('dl', w, w.L / 2, DK(-2092) + 5.3, .1)
for z, h in ((-2335, H1), (-2305, H1)): w = cw(P(0, z), 0, 7); w.box('lobby', 0, 7, -7, 7, h, h + 1.3, None, 'frlkt')
core(0, -2250, 10, 9, H2, 5); core(4, -2150, 8, 12, H2, 4.5, tank=True); core(-5, -2110, 6, 5, H2, 3)
for s, z, k in ((-1, -2350, 'burim'), (-1, -2310, 'academy'), (-1, -2268, 's6'), (-1, -2210, 's3'), (-1, -2160, 's15'), (-1, -2115, 'oz'), (1, -2345, 's15'), (1, -2300, 'academy'), (1, -2240, 's6'), (1, -2180, 's2'), (1, -2120, 'oz')): w = side(s, z - 8, z + 8, 20); sign(k, w, w.L / 2, GY(s * 20, z) + 2.95, .05, min(btex.SG[k][3], 5.6), .95)
[stair('mid', *q) for q in STAIR['mid']]; elevator(1, -2340); done('mid', 'SewoonMid')
# ━━ 3. 삼풍상가·호텔 PJ + 검은 철골 보행교 ━━
def truss(s, z0, z1, pt):
    slab(s, 29, 35, z0, z1, 'wood', 'steel', 'steel', .3, .7, 4.7); rails('truss', pt, s, z0, z1, 3.15); two('truss', z0, z1, s * 29, 3.15)
    a, b = (28.6, 35.4) if s > 0 else (-35.4, -28.6)
    for z in np.arange(z0 + 2, z1, 9.4): w = end(1, a, b, z); w.box('paint', 0, w.L, -.1, .1, DK(z) + 3.1, DK(z) + 3.28, '#44464c', 'fktb')
    for u in (29, 35): beam('paint', V(s * u, z0, DK(z0) + 3.3), V(s * u, z1, DK(z1) + 3.3), .22, .22, '#44464c') if abs(z1 - z0) < 60 else [beam('paint', V(s * u, q0, DK(q0) + 3.3), V(s * u, q1, DK(q1) + 3.3), .22, .22, '#44464c') for q0, q1 in zip(np.linspace(z0, z1, 12), np.linspace(z0, z1, 12)[1:])]
def podium(k, tex, stone, yr):                            # 1층 회랑 + 돌벽 + 넓은 처마
    z0, z1, n, lo, up = BL[k]; L = (z1 - z0) / S
    for s in (1, -1):
        m = round(L / 6); zs = np.linspace(z0, z1, m + 1)
        for i, (a, b) in enumerate(zip(zs, zs[1:])):
            q = (a + b) / 2; g = GY(s * lo, q); w = side(s, a, b, lo - 2.4); w.face('shop', 0, w.L, g - .5, g + 4.2, u0=(2 if i % 3 else 4) * 6, v0=g); c = (lo - 2.4, lo) if s > 0 else (-lo, -lo + 2.4); top('paint', *c, a, b, g + 4.2, '#7f8589', True); post(stone, P(s * (lo - .7), a), 0, 1.1, 1.0, g - .6, yr, None, 'frlk'); w = side(s, a, b, lo); w.face(tex, 0, w.L, g + 4.2, yr, u0=i * 6, v0=g + 4.2)
        w = side(s, z0 - 2, z1 + 2, lo); w.box('wmet', 0, w.L, -.5, 3.1, yr, yr + .7, None, 'frltkb')
    for s, z in ((-1, z0), (1, z1)): w = end(s, -lo, lo, z); g = GY(0, z); w.face('shop', 0, w.L, g - .6, g + 4.2, u0=12, v0=g); w.face(tex, 0, w.L, g + 4.2, yr, v0=g + 4.2)
    top('rfC', -lo, lo, z0, z1, yr + .6)
G0 = GY(0, -1960); YR = G0 + 19; z0, z1, n, lo, up = BL['sampung']; podium('sampung', 'f_sam', 'stG', YR); HS = YR + 3.1 * (n - 5); block(up, z0 + 8, z1 - 6, YR + .6, HS, 'f_sam', 'rfC', .9, pc='#dfe4e7'); core(0, -1990, 12, 10, HS, 4.5); core(0, -1905, 20, 7, HS, 2.6, '#8f979c')
w = end(-1, -20, 20, -2036); w.box('wmet', -1, w.L + 1, 0, 3, G0 + 4.6, G0 + 5.2, None, 'frltb'); sign('scb', w, w.L * .5, G0 + 5.5, .1); w = end(-1, -17, 17, -2028); sign('sp', w, w.L / 2, HS - 2.4, .1)
for s, z, k in ((-1, -1990, 'yumi'), (-1, -1976, 'yak'), (-1, -1945, 'sb'), (1, -1990, 'sb'), (1, -1950, 'yak')): w = side(s, z - 6, z + 6, 17.6); sign(k, w, w.L / 2, GY(s * 20, z) + 3.1, .1, None, .8)
for s in (1, -1): w = end(1, -19, 19, -1866) if s > 0 else end(-1, -19, 19, -1890)
block(19, -1890, -1866, GY(0, -1878) - .5, GY(0, -1878) + 8, 'stG', 'rfC', .9)
z0, z1, n, lo, up = BL['pj']; G1 = GY(0, -1784); YQ = G1 + 19; podium('pj', 'f_pj', 'stD', YQ); HP = YQ + 15
block(up + 3, z0 + 6, z1 - 3, YQ + .6, YQ + 5.5, 'louvB', 'rfC', .3, pc='#2e3033'); block(up, z0 + 8, z1 - 8, YQ + 5.5, HP, 'f_pjw', 'rfG', .8, pc='#e6e9e9'); core(0, -1835, 12, 8, HP, 4, '#e2e5e5'); cyl('paint', P(-10, -1846), HP, HP + .3, 3.2, 3.2, 16, '#8a8f92')
w = end(1, -20, 20, -1702); g = GY(0, -1702); w.face('stD', 0, w.L, g + 4.2, YQ, .02); w.box('paint', -2, w.L + 2, 0, 4.2, g + 5.0, g + 5.9, '#63666a', 'frltb'); [w.box('stD', s, s + 1.3, 2.2, 3.5, g - .5, g + 5.0, None, 'frlk') for s in (.3, 7.6, 16.5, 24)]
w.box('pjg', .6, 16.2, 0, .35, g + 5.9, g + 16.6, None, 'frlt'); w.box('louvB', -.3, w.L + .3, 0, .8, g + 16.6, YQ + 5.4, None, 'frltb'); w.box('louvB', 25.2, w.L + .3, 0, .8, g + 5.9, g + 16.6, None, 'frl'); sign('pjb', w, 20.7, g + 6.1, .2, 8.6, 10.2); [w.box('conc', 9 + 0, 16, .1 - .3 * i, .4 - .3 * i, g - .5, g + .15 * (i + 1), None, 'ftrl') for i in range(1)]
sign('pjm', w, 11.5, g + 6.0, 4.3, 2.6, 2.6); sign('pjt', w, 11.5, g + 5.05, 4.26, 5.2, .8); sign('pizza', w, 5, g + 3.1, .12); [sign('ppk', w, c, g + 1.4, 3.56, 1.1, 1.3) for c in (17.1, 24.6)]; w = end(1, -15, 15, -1710); sign('pjn', w, w.L / 2, HP - 3.1, .1, 9, 1.5)
for s, z, k in ((1, -1716, 'bobae'), (-1, -1730, 'pizza')): w = side(s, z - 6, z + 6, 17.6); sign(k, w, w.L / 2, GY(s * 20, z) + 3.1, .1)
for s in (1, -1):
    truss(s, -2088, -1652, 'sam')
    for z in (-2084, -2040, -2018, -1992, -1966, -1940, -1914, -1888, -1862, -1836, -1810, -1784, -1758, -1732, -1706, -1694, -1644): [col(P(s * u, z), .26, GY(s * u, z) - .6, DK(z) - .6, '#4b4d54', 10) for u in (32, 34.6)]
    walk('sam', f'삼풍·PJ {"동" if s > 0 else "서"}쪽 보행교', line(s * 32, -2092, -1646), 2.2)
slab(1, -35, 35, -1652, -1640, 'wood', 'steel', 'steel', .3, .8, 30); cap('truss', -29, 29, -1652, 3.15); [two('truss', -1652, -1640, s * 35, 3.15) for s in (1, -1)]; [col(P(u, -1645), .28, GY(u, -1645) - .6, DK(-1645) - .6, '#565860', 10) for u in (-17, 17)]; walk('sam', '마른내로 앞 보행교', [(u, -1646) for u in (-32, -16, 0, 16, 32)], 2.2)
[stair('sam', s, z, d, 'steel', 'railD') for s, z, d in STAIR['sam']]; elevator(-1, -1960); elevator(1, -1850)
for s, z in ((-1, -1925), (1, -1740)):                     # 지하도 출입구 덮개
    p = P(s * 39, z); y = GY(s * 39, z); w = cw(p, -pi / 2, 9); w.box('conc', 0, 9, -1.5, 1.5, y - .4, y + 1.0, None, 'frltk'); w.box('elev', 0, 9, -1.5, 1.5, y + 1, y + 2.5, None, 'frlk'); w.box('paint', -.3, 9.3, -1.8, 1.8, y + 2.5, y + 2.7, '#c9cfd2', 'frltkb')
done('sam', 'SampungPJ')
# ━━ 4. 인현·진양상가 ━━
D_, yp, H = mall('inhyeon', 'f2c', 'f_cream', 'rfW'); w = end(-1, -16, 16, -1627); sign('sin', w, w.L / 2, H - 2.2, .1); core(0, -1590, 8, 26, H, 3.6, '#4f8fc4'); core(4, -1545, 6, 5, H, 3, tank=True)
w = end(-1, -20, 20, -1632); g = GY(0, -1632); sign('ibk', w, 9, g + 3.1, .1); sign('ihs', w, 7.5, g + 5.4, .1, 7, 1.2); sign('golf', w, 14.6, g + 5.4, .1); sign('ads', w, 21.3, g + 5.4, .1, 5.6); sign('dp', w, 21.5, g + 3.3, .1, 5.2, 1.1)
D3, yp3, H3 = mall('jinyang', 'f2b', 'f_cream', 'rfW', (1, 0), 4); H4 = mall('jinyang2', 'f2b', 'f_cream', 'rfG', (0, 1), 4)[2]; core(0, -1470, 8, 24, H3, 4); core(3, -1410, 7, 6, H3, 3, tank=True); core(0, -1330, 9, 9, H4, 4.5); core(0, -1280, 6, 5, H4, 3)
HO = {1: [(-1595, -1586), (-1480, -1471), (-1400, -1391)], -1: [(-1570, -1561), (-1500, -1491), (-1380, -1371), (-1330, -1321)]}
for s in (1, -1):
    slab(s, 20, 35, -1640, -1256, 'deckp', 'creamc', 'creamc', .4, 1.0, 9.4, HO[s]); rails('railW', 'south', s, -1640, -1256, 1.1); piers(s, -1640, -1256, 33.6, .4, None, 18.8, 'creamc'); cap('railW', *sorted((s * 20, s * 35)), -1256, 1.1)
    walk('south', f'인현·진양상가 {"동" if s > 0 else "서"}쪽 데크', line(s * 22.6, -1636, -1260), 1.8)
slab(1, -20, 20, -1640, -1633, 'deckp', 'creamc', 'creamc', .4, .9, 30)
w = end(1, -20, 20, -1262); g = GY(0, -1262); sign('jy', w, w.L / 2, DK(-1262) - 2.4, .1); sign('jyp', w, w.L / 2, DK(-1262) + 5.2, .1); sign('flower', w, w.L / 2, DK(-1262) + 3.4, .1); [sign('room', cw((P(s * 33.6, -1262.8)[0], P(s * 33.6, -1262.8)[1] + .45 * S), 0, 1.3), .65, GY(s * 33.6, -1262) + 1.8, .02, .7, 2.6) for s in (1, -1)]
for s, z, k in ((-1, -1600, 's18'), (-1, -1560, 's14'), (-1, -1490, 's16'), (-1, -1430, 's13'), (-1, -1360, 's13'), (-1, -1300, 'jy'), (1, -1600, 's16'), (1, -1550, 's14'), (1, -1480, 's13'), (1, -1420, 'flower'), (1, -1350, 's13'), (1, -1290, 'jy')): w = side(s, z - 8, z + 8, 20); sign(k, w, w.L / 2, GY(s * 20, z) + 2.95, .05, min(8, btex.SG[k][3]), .95)
[stair('south', *q) for q in STAIR['south']]; done('south', 'InhyeonJinyang')
# ━━ 5. 양옆 골목 건물과 바닥 ━━
import cv2
R_ = np.random.default_rng(11); SKY = cv2.imread(os.environ.get('SKY', '/home/claude/sw/sky.jpg')); f_ = 2252 / 1400; K_ = 1.26 / f_; RC = os.path.join(HERE, 'roofs.json'); RJ = json.load(open(RC)) if SKY is None else {}; kit.PART[0] = '골목 가게'
def roofcol(p):
    key = f'{p[0]:.0f},{p[1]:.0f}'
    if SKY is None: return RJ[key]
    x, y = int((p[0] + 3998) / K_ + 588 * f_), int((p[1] + 2062) / K_ + 671 * f_); a = SKY[y - 5:y + 6, x - 5:x + 6].reshape(-1, 3); c = np.median(a, 0)[::-1]
    if a.size == 0 or c[0] > 215 and c[2] < 130 or c.max() - c.min() > 120: c = np.array((138, 140, 140))
    c = np.clip((c - 90) * 1.15 + 118, 62, 226).astype(int); RJ[key] = '#%02x%02x%02x' % tuple(int(v) for v in c); return RJ[key]
NO = unary_union([RB.buffer(1)]); HS_ = Polygon([(-4159, -2372), (-4008, -2372), (-4008, -2196), (-4159, -2196)]); KD = Polygon([(-3882, -2048), (-3840, -2050), (-3836, -1996), (-3878, -1994)]); PR = Polygon([(-3836, -1778), (-3770, -1780), (-3764, -1700), (-3832, -1698)]); FIELD = Qs(42, 300, -2746, -2462).intersection(Polygon([(-3960, -2760), (-3700, -2770), (-3690, -2510), (-3945, -2466)])).difference(RB.buffer(1))
SIGS = [f's{i}' for i in range(1, 19)]; si = [0]
def lot(s, u0, u1, z0, z1, face=True):
    a, b = (u0, u1) if s > 0 else (-u1, -u0); q = Q(a, b, z0, z1)
    if q.intersects(NO) or any(q.intersects(v.buffer(2)) for v in (HS_, KD, PR, FIELD)): return
    c = P((a + b) / 2, (z0 + z1) / 2); n = int(R_.choice([1, 2, 2, 3, 3, 4] if u0 < 60 else [1, 1, 2, 2, 3])); g = min(yg(p) for p in q.exterior.coords) - .2; h = g + .4 + 3.3 * n + .5; t = f'h{R_.integers(5)}'; rc = roofcol(c)
    for w in walls(q):
        o_ = Point(w.raw(w.L / 2, 5)); front = face and (w.n[0] * s < -.7) or RB.buffer(6).contains(o_); w.face(t, 0, w.L, g - .6, h, v0=g + .4)
        if front: w.face('shop', .15, w.L - .15, g, g + 3.5, .04, u0=int(R_.integers(6)) * 6, v0=g); w.box('paint', .2, w.L - .2, .04, 1.2, g + 2.75, g + 2.85, ['#3a62a8', '#b8433a', '#c9c2b2', '#3f7f5c'][R_.integers(4)], 'frltb'); si[0] += 1; k = SIGS[si[0] * 7 % 18]; sign(k, w, w.L / 2, g + 2.95, .1, min(btex.SG[k][3], w.L - .5), .85)
    flat('paint', q, h, rc); [w.box('paint', 0, w.L, -.15, .03, h, h + .45, '#a9a59b', 'ftk') for w in walls(q)]
    if R_.random() < .45: post('paint', c, 0, 2.2, 2.2, h, h + 2.3, '#c5c0b4', 'frltk')
for s in (1, -1):
    for a, b in BLK:
        for u0, d, fc in ((W0 + .5, 20, True), (W0 + 25, 22, False)):
            z = a + 2
            while z < b - 5: l = float(R_.uniform(10, 17)); lot(s, u0, u0 + d + float(R_.uniform(-3, 2)), z, min(z + l, b) - .5, fc); z += l + (5 if R_.random() < .12 else 0)
for s in (1, -1):                                         # 데크 바깥 보도 블록
    for a, b in BLK:
        for z in np.arange(a, b, 12):
            q = Qs(*sorted((0, s * 42.4)), z, min(z + 12, b)).difference(NO.buffer(-2.3)).difference(HS_).difference(Qs(-19.5, 17, -2750, -2640)).difference(FIELD)
            for g in geoms(q, 2): flat('pav', g, lambda x, y: np.array([yg(p) + .02 for p in zip(x, y)]))
for g in geoms(FIELD): flat('dirt', g, lambda x, y: np.array([yg(p) - .1 for p in zip(x, y)]), cell=24); fence(list(g.exterior.coords), 'wmet', 2.6, lambda x, z: yg((x, z)) - .2)      # 세운4구역 빈터
def tower(g, n, tex, roof, k, sides, hp=0):
    y = min(yg(p) for p in g.exterior.coords) - .3; h = y + 1 + 3 * n
    for w in walls(g): w.face('stG', 0, w.L, y - .5, y + 7); w.face(tex, 0, w.L, y + 7, h, v0=y + 7); w.box('paint', 0, w.L, -.3, .04, h, h + 1.2, '#dfe2e2', 'ftk')
    flat(roof, g, h); c = g.centroid.coords[0]; post('paint', c, 0, 8, 7, h, h + 4, '#d9dcdc', 'frltk')
    for w in walls(g):
        if w.n[0] * sides > .7 and w.L > 12: sign(k, w, w.L / 2, h - 3, .1); return
tower(Polygon([(-4159, -2364), (-4012, -2366), (-4010, -2330), (-4050, -2328), (-4156, -2324)]), 26, 'twr', 'rfC', 'hill', 1); tower(Polygon([(-4056, -2300), (-4018, -2300), (-4015, -2200), (-4053, -2198)]), 26, 'twr', 'rfC', 'hill', 1); flat('pav', unary_union([HS_, box(-4010, -2372, -3975, -2196).difference(Qs(-42.4, 60, -2400, -2180))]).buffer(.05).difference(NO.buffer(-2.3)), lambda x, y: np.array([yg(p) for p in zip(x, y)]), cell=20)
tower(KD, 15, 'f_sam', 'rfC', 'kukdo', -1); tower(PR, 26, 'twr', 'rfC', 'pru', -1)
if SKY is not None: json.dump(RJ, open(RC, 'w'))
_all = {m: [np.array(v) for v in g] for m, g in G.items()}
for k, q in (('alleyN', lambda z: z < -2070), ('alleyS', lambda z: z >= -2070)):      # 을지로를 경계로 나눈다
    G.clear()
    for m, g in _all.items():
        t = q(g[0][:, 2].reshape(-1, 3).mean(1) * S).repeat(3)
        if t.any(): G[m] = tuple([tuple(v) for v in a[t]] for a in g)
    done(k, 'Sewoon' + k)
# ━━ 간판 ━━
SLOT = {}; cx, cz = CP['signs'][0] / S, CP['signs'][1] / S
for k, L in SQ.items():
    n, x, y, w, h = CELL[k]; u0, v0, u1, v1 = x / 1024, y / 1024, (x + w) / 1024, (y + h) / 1024; L = [(a - cx, b, c - cz, *q) for a, b, c, *q in L]
    for a, b, c, bw, bh, nx, nz in L: tx, tz = nz * bw / 2, -nx * bw / 2; quad(f'shopsign{n}', (a - tx, b, c - tz), (a + tx, b, c + tz), (a + tx, b + bh, c + tz), (a - tx, b + bh, c - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    q = L[0]; SLOT[k] = dict(name=' '.join(btex.SG[k][0].split()), shop=btex.SG[k][5], cell=list(CELL[k]), w=btex.SG[k][3], h=btex.SG[k][4], at=[[round(float(v), 2) for v in (a, b + bh / 2, c, nx, nz)] for a, b, c, bw, bh, nx, nz in L])
save(f'{OUT_}/signs.glb', 'SewoonSigns', G, {f'shopsign{i}': (p, 2) for i, p in enumerate(PAGES)}); CEN['signs'] = CP['signs']
json.dump(CEN, open(f'{HERE}/centers.json', 'w')); json.dump(SLOT, open(f'{HERE}/shop_slots.json', 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SG) - set(SQ))
W = {k: [dict(name=n, kind=kd, w=w, pts=[[round(float(v), 2) for v in (P(u, z)[0] / S - CP[k][0] / S, DK(z) if y is None else y, P(u, z)[1] / S - CP[k][1] / S)] for u, z, y in p]) for n, kd, w, p in L] for k, L in WALK.items()}; json.dump(W, open(f'{HERE}/walks.json', 'w'), ensure_ascii=False)

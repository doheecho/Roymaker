# 데크·난간·계단을 놓는 도우미(축 좌표 u, z)
import kit; from kit import *
WALK = {}
CP = dict(north=(-3980, -2560), mid=(-3955, -2230), sam=(-3925, -1860), south=(-3895, -1440), alleyN=(-3970, -2540), alleyS=(-3900, -1640), signs=(-3940, -2000))      # 기준점(5raw 격자 위)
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
        two('barW', h0, h1, s * m, 1.1); two('barW', h0, h1, s * (u1 - 3), 1.1); q = sorted((s * m, s * (u1 - 3))); cap('barW', *q, h0, 1.1); cap('barW', *q, h1, 1.1)
    for u, q in ((u1, s), (u0, -s)): rib(ms, q, z0, z1, u if q == s else -u, lambda z: DK(z) - beam, lambda z: DK(z) + .04) if q == s else rib(ms, q, z0, z1, -u0, lambda z: DK(z) - beam, lambda z: DK(z))
    for z, q in ((z0, -1), (z1, 1)): w = end(q, a, b, z); w.face(ms, 0, w.L, DK(z) - beam, DK(z))
    for z in np.arange(z0 + step / 2, z1, step):
        w = end(1, a, b, z); w.box(ms, .1, w.L - .1, -.2, .2, DK(z) - beam, DK(z) - th, None, 'fkb')
def stair(pt, s, zt, d, tr='concG', rl='barW', u0=35, u1=39.6):
    yt = DK(zt); a, b = (u0, u1) if s > 0 else (-u1, -u0); top('deckp', a, b, *sorted((zt, zt - d * 4)), DK); top(tr, a, b, *sorted((zt, zt - d * 4)), lambda z: DK(z) - .4, None, True)
    z_, u_ = zt - d * 4, s * u1; rib(tr, s, *sorted((zt, z_)), u1, lambda z: DK(z) - .4, DK); two(rl, *sorted((zt, z_)), u_, 1.1); cap(rl, a, b, z_, 1.1); w = end(-d, a, b, z_); w.face(tr, 0, w.L, DK(z_) - .4, DK(z_))
    run = .29 * S; yb = GY(s * 37, zt + d * 20); n = ceil((yt - yb) / .168); r = (yt - yb) / n; L = []
    for i in range(n):
        z0_, z1_ = zt + d * run * i, zt + d * run * (i + 1); y = yt - r * (i + 1); w = end(d, a, b, z0_); w.face(tr, 0, w.L, y, y + r); top(tr, a, b, *sorted((z0_, z1_)), y)
    zb = zt + d * run * n; f = lambda z: yt + (yb - yt) * (z - zt) / (zb - zt); e = sorted((zt, zb)); top(tr, a, b, *e, lambda z: f(z) - .42, None, True, 99)
    for U, q in ((u1, s), (u0, -s)): rib(tr, q, *e, U if q == s else -U, lambda z: f(z) - .42, lambda z: f(z) + .05, 99); two(rl, *e, s * U, 1.1, f)
    for z in (zt - d * 2, zt + d * run * n * .45): yk = min(DK(z), f(z) if (z - zt) * d > 0 else 99) - .42; [col(P(s * u, z), .16, GY(s * u, z) - .5, yk, '#5d6066' if tr == 'aluD' else '#d5d6d2') for u in (35.8, 38.8)]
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
    for an in (0, pi / 2, pi, -pi / 2): q = (p[0] - sin(an) * 1.3 * S, p[1] + cos(an) * 1.3 * S); v = cw(q, an, 2.6); v.face('glass', 0, 2.6, y0, y1)
    w.box('paint', -.1, 2.7, -1.4, 1.4, y1, y1 + .25, '#7b868d', 'frltkb'); w.box('paint', .4, 2.2, -.9, .9, y0 + 3.2, y0 + 5.4, '#d9dcdd', 'frltkb')
    a, b = sorted((s * 35, s * (u - 1.9))); b > a and (top('aluD', a, b, z - 2, z + 2, DK), top('aluD', a, b, z - 2, z + 2, lambda q: DK(q) - .3, None, True))

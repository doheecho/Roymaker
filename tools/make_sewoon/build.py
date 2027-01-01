# 세운상가군 만들기: python3 build.py 출력폴더. 사진(거리뷰 61장 + 하늘 사진)에서 읽은 자리·색·창호·간판을 그대로 옮긴다
import sys
from fac import *
OUT_ = sys.argv[1] if len(sys.argv) > 1 else '/tmp/sewoon'; ONLY = sys.argv[2].split(',') if len(sys.argv) > 2 else None; os.makedirs(OUT_, exist_ok=True); CEN = {}
def done(k, root):
    cx, cz = CP[k][0] / S, CP[k][1] / S
    for g in G.values(): g[0][:] = [(p[0] - cx, p[1], p[2] - cz) for p in g[0]]
    (ONLY is None or k in ONLY) and save(f'{OUT_}/{k}.glb', root, G); CEN[k] = CP[k]; G.clear()
W_, K_ = '#f2f2ee', '#1c1c1e'
# ── 데크 아래 모습 ──
def under(s, z0, z1, u0=20, u1=33, c='#4a4d50', lamp=14):      # 전선 받침 두 줄 + 등
    for u in (u0 + 4.2, u0 + 6.2):
        for a, b in zip(np.arange(z0 + 2, z1 - 8, 12), np.arange(z0 + 14, z1 + 4, 12)): b = min(b, z1 - 1); beam('paint', V(s * u, a, DK(a) - 1.0), V(s * u, b, DK(b) - 1.0), .32, .08, c)
    for z in np.arange(z0 + 6, z1 - 2, lamp): p = P(s * (u0 + 5.2), z); w = cw(p, pi / 2, 1.3); w.box('led', 0, 1.3, -.05, .05, DK(z) - 1.16, DK(z) - 1.08, None, 'fkb'); w.box('paint', 0, 1.3, -.07, .07, DK(z) - 1.08, DK(z) - 1.0, '#c9cccc', 'fklrt')
    tube(V(s * (u0 + 8), z0 + 1, DK(z0) - 1.0), V(s * (u0 + 8), z1 - 1, DK(z1) - 1.0), .07, '#8a5a4a')
def light_hole(s, z, u, a=2.6, b=1.5):                   # 천장 네모 구멍: 빛 드는 판 + 철살
    y = DK(z) - .46; w = cw(P(s * u, z), 0, b); q = [w.P(0, -a / 2, y), w.P(b, -a / 2, y), w.P(b, a / 2, y), w.P(0, a / 2, y)]; quad('led', *q); [beam('paint', w.P(0, o, y - .02), w.P(b, o, y - .02), .06, .05, '#55585a') for o in np.linspace(-a / 2, a / 2, 6)]
def walk2(s, z0, z1, y_=3.55, u0=31.2, u1=34.9):          # 데크 밑 2층 옆 보행로: 은색 밑판 + 흰 H형강 두 단 + 쌍살 난간
    f = lambda z: GY(s * 33, z) + y_; a, b = (u0, u1) if s > 0 else (-u1, -u0); top('deckp', a, b, z0, z1, f); top('soffS', a, b, z0, z1, lambda z: f(z) - .42, None, True)
    for u, q in ((u1, s), (u0, -s)): rib('alu', q, z0, z1, u if q == s else -u, lambda z: f(z) - .5, lambda z: f(z) + .06); two('barW', z0, z1, s * u, 1.05, f); [beam('paint', V(s * u, c, f(c) + 1.1), V(s * u, d, f(d) + 1.1), .07, .07, '#d9dbd8') for c, d in zip(np.linspace(z0, z1, 9), np.linspace(z0, z1, 9)[1:])]
    for z, q in ((z0, -1), (z1, 1)): w = end(q, a, b, z); w.face('alu', 0, w.L, f(z) - .5, f(z) + .04); cap('barW', a, b, z, 1.05, f(z)); [w.box('paint', w.L / 6 * i, w.L / 6 * (i + .5), 0, .015, f(z) - .48, f(z) - .1, '#f0c020' if i % 2 == 0 else K_, 'f') for i in range(6)]
def shoulder(s, z, u, w_=.95, c='concW', out=1.1):        # 윗부분이 어깨처럼 벌어진 콘크리트 기둥
    g, t = GY(s * u, z) - .6, DK(z) - .72; post(c, P(s * u, z), 0, w_, w_ * .8, g, t, None, 'frlk'); p = end(1, *sorted((s * (u - 3.2), s * u)), z)
    a, b = (p.L, 0) if s < 0 else (0, p.L); y = t
    for o, q in ((w_ * .4, 1), (-w_ * .4, -1)):
        A, B, C = (V3(p.raw(x, o), v) for x, v in ((b, y), (a, y), (b, y - 1.9))); tri(c, A, B, C); tri(c, A, C, B)
    quad(c, V3(p.raw(a, w_ * .4), y), V3(p.raw(a, -w_ * .4), y), V3(p.raw(b, -w_ * .4), y - 1.9), V3(p.raw(b, w_ * .4), y - 1.9)); quad(c, V3(p.raw(a, -w_ * .4), y), V3(p.raw(a, w_ * .4), y), V3(p.raw(b, w_ * .4), y - 1.9), V3(p.raw(b, -w_ * .4), y - 1.9)); pipe(cw(P(s * u, z), 0 if s > 0 else 0, w_), w_ * .8, g, t, w_ * .4 + .1, .07, '#b9bab4')
def deckC(pt, s, z0, z1, mat='concG', edge='concW', walk_=True, wood=None, hole=True):      # 옛 콘크리트 데크(보 2.5m 간격) + 바깥 흰 철골 띠
    slab(s, 20, 35, z0, z1, 'deckp', edge, mat, .42, .95, 3.9); rib('alu', s, z0, z1, 35.15, lambda z: DK(z) - .5, lambda z: DK(z) + .12); rails('barW', pt, s, z0, z1, 1.1); under(s, z0, z1)
    for z in np.arange(z0 + 6, z1 - 3, 18.7): shoulder(s, z, 32.2)
    hole and [light_hole(s, z, 25.5) for z in np.arange(z0 + 26, z1 - 20, 47)]
    for g0, g1 in gaps(pt, s): pass
def planter(u, z, l=3, c='#8d6b52'): w = cw(P(u, z), pi / 2, l); y = DK(z); w.box('wood', 0, l, -.35, .35, y, y + .55, None, 'frlkt'); [blob(*[v for v in w.P(a, 0, y + .4)], .36, .62, pick(GRN)) for a in np.arange(.4, l, .7)]
def bench(u, z, l=2.2): w = cw(P(u, z), pi / 2, l); y = DK(z); w.box('wood', 0, l, -.24, .24, y + .36, y + .45, None, 'frlktb'); [w.box('paint', a, a + .1, -.2, .2, y, y + .36, '#4b4e52', 'frlk') for a in (.15, l - .25)]
def cube(s, z, i):                                       # 메이커스 큐브: 데크 바깥쪽 유리 상자 가게
    w = side(s, z - 4.6, z + 4.6, 34.6); y = DK(z); c = [None, '#5a6066', None, '#9fb4be'][i % 4]; w.box('hotW', 0, w.L, -2.9, 0, y, y + 2.95, c, 'rltk'); [Wall(w.raw(*a), w.raw(*b_)).face('dark' if 0 else 'louv', .7, 2.2, y + .9, y + 2.3, .02) for a, b_ in (((0, -2.9), (0, 0)), ((w.L, 0), (w.L, -2.9)))]; w.face('hotW', 0, w.L, y, y + .8, 0, col=c); w.face('hotW', 0, w.L, y + 2.5, y + 2.95, 0, col=c); win(w, 'dark', 0, w.L, y + .8, y + 2.5, 0); q = Wall(w.raw(w.L, -2.93), w.raw(0, -2.93)); shop(q, pick(['cafe', 'print', 'led', 'glass']), .2, w.L - .2, y + .05, y + 2.5, .02); q.box('paint', 0, w.L, 0, .55, y + 2.55, y + 2.67, '#4b4f53', 'frltb')
# ── 데크 위 옆면 ── 3·4층 가게와 5층 띠창
def upper(s, z0, z1, u, yt, kinds, col='concW', w4='al4', w5=None, bay=8.0, y5=None, sgs=(), rec=.25, pil=.6, ps='concW', br=None, ac_=.5):
    n = max(1, round((z1 - z0) / S / bay)); zs = np.linspace(z0, z1, n + 1); zs = zs[::-1] if s > 0 else zs
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        w = side(s, min(a, b), max(a, b), u); L = w.L; D = DK((a + b) / 2); A, B = pil / 2, L - pil / 2; M = (A + B) / 2; H = [(A + .1, B - .1, D + .1, D + 2.75, None)]; y4 = D + 4.35; e = (y5 or yt) - .7
        H += [(A + .25, M - .12, y4, min(y4 + 1.45, e), w4), (M + .12, B - .25, y4, min(y4 + 1.45, e), w4)]
        if y5: H += [(A + .25, M - .12, y5 + .9, y5 + 2.0, w5), (M + .12, B - .25, y5 + .9, y5 + 2.0, w5)]
        holes(w, br or col, A, B, D - .3, yt, H[1:] + [(H[0][0], H[0][1], H[0][2], H[0][3])], rec, col=None, rm=col); shop(w, kinds[i % len(kinds)], H[0][0], H[0][1], H[0][2], H[0][3], -rec)
        for v in (D + 3.55, y4 - .35) + ((y5 + .25, y5 + 2.45) if y5 else ()): w.box(col, 0, L, 0, .07, v, v + .16, None, 'ftb')
        w.box(ps, -pil / 2, pil / 2, -.3, .22, D - .3, yt + .25, None, 'frlt'); i == n - 1 and w.box(ps, L - pil / 2, L + pil / 2, -.3, .22, D - .3, yt + .25, None, 'frlt')
        sgs and sgs[i % len(sgs)] and sg(sgs[i % len(sgs)], w, M, D + 2.85, .18, B - A - .4, .7)
        for m in (A + 1, M - 1, M + 1, B - 1): RW.random() < ac_ and ac(w, m, y4 - .72, 0)
        pipe(w, B - .12, D, yt, .1, .05, '#bcbdb6')
def par(u, z0, z1, y, h=.9, m='concW', t=.25):            # 옥상 난간벽
    [side(s, z0, z1, u).box(m, 0, side(s, z0, z1, u).L, -t, .05, y, y + h, None, 'ftk') for s in (1, -1)]; [end(s, -u, u, z).box(m, 0, end(s, -u, u, z).L, -t, .05, y, y + h, None, 'ftk') for s, z in ((1, z1), (-1, z0))]
def roofstuff(u, z0, z1, y, n=10):                       # 옥상 살림: 실외기 줄, 물탱크, 환기통
    for _ in range(n):
        a, z = float(RW.uniform(-u + 3, u - 3)), float(RW.uniform(z0 + 5, z1 - 5)); k = RW.integers(4)
        if k == 0: cyl('paint', P(a, z), y + .5, y + 2.4, .9, .9, 12, '#4f86b8'); post('paint', P(a, z), 0, 1.6, 1.6, y, y + .5, '#9a9a94', 'frlk')
        elif k == 1: w = cw(P(a, z), pick([0, pi / 2]), 3); [ac(w, .5 + i, y + .15, 0, False) for i in range(3)]
        elif k == 2: cyl('paint', P(a, z), y, y + .9, .22, .22, 8, '#b9bcbc'); cyl('paint', P(a, z), y + .9, y + 1.1, .36, .1, 8, '#a5a8a8')
        else: post('paint', P(a, z), 0, 1.6, 1.1, y, y + .9, '#c6c8c4', 'frltk')
def antenna(u, z, y):                                    # 통신 안테나
    for i in range(3): p = P(u + i * 2.2, z); cyl('paint', p, y, y + 4.2, .05, .05, 6, '#c9cbcb'); [post('paint', (p[0] + cos(a) * .35 * S, p[1] + sin(a) * .35 * S), a, .28, .14, y + 2.4, y + 4.1, '#e9ebeb', 'frltkb') for a in (0, 2.1, 4.2)]
def proj(k, s, u, z, y, mw=9, o=.06):                    # 벽에서 튀어나온 양면 간판(길 따라 걸으며 보인다)
    W, H = btex.SG[k][3:5]; f = min(1, mw / W); c = (u + W * f * S / 2 + .15); p = P(s * c, z); g = GY(s * u, z) + y
    for a in (0, pi): sign(k, cw(p, a, W * f), W * f / 2, g, o, W * f, H * f)
    w = cw(p, 0, W * f); [w.box('paint', -.35 if s > 0 else W * f, .0 if s > 0 else W * f + .35, -.03, .03, v, v + .05, '#6d6a67', 'fktb') for v in (g + .3, g + H * f - .3)]
def chord(pts, h, w_, y0, c='#4c4e56', m='aluD'):        # H형강: 가운데판 + 위아래 날개
    for a, b in zip(pts, pts[1:]): A, B = V(*a, DK(a[1]) + y0 + h), V(*b, DK(b[1]) + y0 + h); beam(m, A, B, w_ * .45, h); beam(m, A, B, w_, .07); beam(m, (A[0], A[1] - h + .07, A[2]), (B[0], B[1] - h + .07, B[2]), w_, .07)
def truss(pts, skip=(), glass=()):                       # 공중보행로 한쪽 면: 아래·위 H형강 + 1.1m마다 기운 각재 + 안쪽 세로살 난간
    L = LineString(pts); chord(pts, .42, .3, 2.5); R = np.random.default_rng(int(abs(pts[0][0] * 7 + pts[0][1]))); n = int(L.length / S / 1.1); lean = .5; st = 1.1 * S
    for i in range(n + 1):
        d = i * st
        if any(a - .5 < L.interpolate(d).y < b + .5 and abs(L.interpolate(d).x) > 34 for a, b in skip): continue
        k = .95 if R.random() < .72 else (-.95 if R.random() < .6 else 0); a, b = L.interpolate(min(max(d - k * S / 2, 0), L.length)), L.interpolate(min(max(d + k * S / 2, 0), L.length)); strut('aluD', V(a.x, a.y, DK(a.y) + .03), V(b.x, b.y, DK(b.y) + 2.52), .15, .1)
# 둥근 철골 기둥 + 사각 밑판
def rcol(u, z, r=.25, t=.75, c='#50535b', lean=0): a = P(u, z); g = GY(u, z); tube(V(u + lean, z, g - .4), V(u, z, DK(z) - t), r, c, 12); post('paint', P(u + lean, z), 0, .8, .8, g - .3, g + .06, '#6a6c70', 'frlkt')
ALLON = ONLY is None
def part(k): return ALLON or k in ONLY
for _f in ('p1.py', 'p2.py', 'p3.py', 'p4.py', 'p4b.py', 'p5.py'): os.path.exists(f'{HERE}/{_f}') and exec(compile(open(f'{HERE}/{_f}', encoding='utf8').read(), _f, 'exec'))

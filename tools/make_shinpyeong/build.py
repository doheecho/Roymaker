# 신평화패션타운 블록 모델 — python3 build.py 출력폴더 → danji·sp·np·mx·je·kh·signs .glb (공통 함수는 make_haengdang/build.py 앞부분을 쓴다)
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
_hd = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_haengdang/build.py'), encoding='utf8').read(); exec(_hd[:_hd.index("exec(open(os.path.join(HERE, 'landmarks.py')")])
E = D; _q = random.Random(7)
# ── 도우미 ──
raw = lambda p: (p[0] * S + OX, p[2] * S + OZ)
def yg(w, s, o=.6): return Y(gh(*raw(w.P(s, o, 0))))                                       # 벽 앞 땅 높이(모델 m)
def so(w, x, y=None): p = D(x, y if y is not None else 0); return float(np.clip((np.array((X(p[0]), Z(p[1]))) - w.a) @ w.u, 0, w.L))
def RW(k): g = B[k] if isinstance(k, str) else k; return ring(g)[0]
def face_(W_, d, at=None):                              # 방향(동 e·서 w·남 s·북 n)을 보는 벽 가운데 긴 것(at px에 가까운 것)
    v = np.array(dict(e=(1, 0), w=(-1, 0), s=(0, 1), n=(0, -1))[d]); c = [w for w in W_ if w.n @ v > .75]
    if at: q = np.array((X(D(*at)[0]), Z(D(*at)[1]))); return min(c, key=lambda w: np.hypot(*(w.a + w.u * np.clip((q - w.a) @ w.u, 0, w.L) - q)))
    return max(c, key=lambda w: w.L)
def top0(k): return Y(float(np.mean(gha(*np.array(B[k].exterior.coords).T))))
def body(g, m, y1, par=.9, roof='groof', cap='#c4c1ba', y0=None, only=None):            # 몸통. m = 무늬 또는 벽마다 고르는 함수
    W_, P = ring(g); g2 = Polygon(P)
    for w in W_:
        mm = m(w) if callable(m) else m; b0 = y0 if y0 is not None else min(yg(w, 0), yg(w, w.L), yg(w, w.L / 2)) - 1.2; mm and w.face(mm, 0, w.L, 0, b0, y1 + par)
        if par: w.back(mm or 'conc', .1, w.L - .1, -.3, y1, y1 + par); w.top('paint', 0, w.L, -.3, .04, y1 + par, cap)
    flat_(roof, g2, y1); return W_
def fins(w, s0, s1, y0, y1, st=.9, d=.35, col='#aeaca9', t=.1, o=0):
    n = max(1, round((s1 - s0) / st)); [w.box('paint', s0 + (s1 - s0) * i / n - t / 2, s0 + (s1 - s0) * i / n + t / 2, o, o + d, y0, y1, col, 'frl') for i in range(n + 1)]
def strips(w, s0, s1, ys_, h=1.0, m='strip', o=.05): [band(w, m, s0, s1, y, y + h, o) for y in ys_]
def bill(w, k, s0, s1, y0, y1, o=.35, fr='#c9cbce'): w.box('paint', s0 - .18, s1 + .18, 0, o - .03, y0 - .18, y1 + .18, fr, 'frltb'); w.sg(k, s0, s1, o, y0, y1, False)
def rbox(P, y, h, m='conc', col=None, roof=None): W_, Q = ring(G_(*P)); [w.face(m, 0, w.L, 0, y, y + h, None, col) for w in W_]; flat_(roof or m, Polygon(Q), y + h, col if (roof or m) == 'paint' else None)
def quadb(m, a, b_, c, d, col=None, col2=None): quad(m, a, b_, c, d, None, col); quad(m, d, c, b_, a, None, col2 or col)
def shops(w, s0, s1, bw_, sg=(), tex=('stall0', 'stall1', 'stall2'), aw=None, h=2.9, sh=1.15, yt=None, so_=.75, d=1.9, o=.06, fill='paint', fc='#8f8b86', seed=0, spl=None):
    # 가게 줄: 칸마다 제자리 땅에 맞춰 세운다. aw = 차양 색(또는 목록), yt = 간판 위 끝 높이
    n = max(1, round((s1 - s0) / bw_)); u = (s1 - s0) / n; r = random.Random(seed); sg = list(sg)
    for i in range(n):
        a, b_ = s0 + i * u, s0 + (i + 1) * u; y = min(yg(w, a), yg(w, b_)); yh = y + h; t = yt or yh + sh + .15; w.pic(r.choice(tex), a + .08, b_ - .08, o, y - .1, yh, max(1, round(u / 5)) if tex[0].startswith('stall') else 1); w.box('paint', a - .08, a + .08, 0, .2, y - .3, yh, '#6d6a66', 'frl')
        w.box('paint', a, b_, 0, so_ - .06, yh, t, fc, 'frltb'); k = sg[i % len(sg)] if sg else None
        if k: bd(w, k, a + .06, b_ - .06, yh + .06, yh + .06 + sh, so_, True)
        c = aw[i % len(aw)] if isinstance(aw, (list, tuple)) else aw
        if c: awn(w, a, b_, yh - .55, d, c, .55)
def louvs(w, s0, s1, ys_, h, wd, gap, m='louv'):
    n = max(1, int((s1 - s0 + gap) // (wd + gap))); u = (s1 - s0) / n; [w.pic(m, s0 + u * i + (u - wd) / 2, s0 + u * i + (u + wd) / 2, .05, y, y + h, 1) for y in ys_ for i in range(n)]
def csign(k, cx, cz, r, a, wd, y0, h):                  # 둥근 벽 글씨: 모델 좌표 중심, a = 글씨 가운데 방향(화면 각)
    z = CELL[k]; m = 'sign' if len(z) == 4 else z[0]; u0, v0, u1, v1 = z[-4:]; n = 12; t = wd / r; A = [a + t / 2 - t * i / n for i in range(n + 1)]; P = [(cx + r * cos(q), cz + r * sin(q)) for q in A]
    for i in range(n): p, q = P[i], P[i + 1]; a_, b_ = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; quad(m, (p[0], y0, p[1]), (q[0], y0, q[1]), (q[0], y0 + h, q[1]), (p[0], y0 + h, p[1]), ((a_, v1), (b_, v1), (b_, v0), (a_, v0)))
def disc(w, s, y, r, col, o=.06, n=14): P = [w.P(s + r * cos(-2 * pi * i / n), o, y + r * sin(-2 * pi * i / n)) for i in range(n)][::-1]; [tri('paint', P[0], P[i], P[i + 1], ((0, 0),) * 3, col) for i in range(1, n - 1)]
def units(P, y, n=2): [(tower_cool(*p, y, 1.7, 2.0)) for p in P]
def vent(px, py, y, a=0, w_=3.0, col='#dcdcd8'): f = Fr(*D(px, py), a); box3('paint', f, -w_ / 2, w_ / 2, -w_ / 2, w_ / 2, y, y + 1.9, col); p = f(0, 0, 0); cyl('paint', p[0], p[2], y + 1.9, y + 2.1, w_ * .4, n=12, col='#3a3d40')
def scooter(px, py, a, col): f = Fr(*D(px, py), a); y = YG(*D(px, py)); [cyl_x(f, q, y) for q in (-.6, .6)]; box3('paint', f, -.75, .1, -.16, .16, y + .4, y + .75, col); box3('paint', f, -.8, -.35, -.22, .22, y + .78, y + 1.15, '#26282b'); box3('paint', f, .45, .6, -.2, .2, y + .3, y + 1.0, col); box3('paint', f, .4, .5, -.32, .32, y + 1.0, y + 1.06, '#26282b')
def cyl_x(f, q, y):
    P = [(q + .27 * cos(t), .27 + .27 * sin(t)) for t in np.linspace(0, 2 * pi, 9)[:-1]]
    for s in (1, -1): V = [f(a, s * .07, y + b_) for a, b_ in P]; V = V if s > 0 else V[::-1]; [tri('paint', V[0], V[j], V[j + 1], ((0, 0),) * 3, '#1b1c1e') for j in range(1, 7)]
exec(open(os.path.join(HERE, 'bldg.py'), encoding='utf8').read())
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
out('signs', 'ShinpyeongSigns'); json.dump(CEN, open(os.path.join(HERE, 'centers.json'), 'w')); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', sorted(set(btex.SHOPC) - set(SLOT)))

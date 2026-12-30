# 무학중학교·무학여고·둘레 상가와 주택가 — python3 build.py 출력폴더   (좌표·높이는 layout.py, ground.py)
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi')); sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_byeoksan'))
from kit import *; import btex, shapely.ops
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('bfence', 'wire', 'snd', 'brail', 'urail', 'gfen', 'wpick', 'krail', 'fan', 'trel')); OUTD = sys.argv[1]; os.makedirs(OUTD, exist_ok=True)
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _ten = open(os.path.join(HERE, '../make_tenshill/build.py'), encoding='utf8').read()
# 간판은 모아 두었다가 간판 GLB 하나로 낸다(편집기에서 이미지로 바꿀 수 있게)
_sign0 = sign; SQ = []; GRP = ['']
def sign(k, p0, p1, y0, y1, off=.05):
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([GRP[0], k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1])])
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
def wm(p):                                                # 옹벽 무늬
    px, py = PXY(p); return 'ivy' if px > 1440 and py > 764 else 'cwall2' if px > 1440 or py > 420 else 'pstone'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('field', 'walk', 'bld', 'hill')").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)").replace("- .3, min(ob[i], hb[i]) - .3", "- 1.8, min(ob[i], hb[i]) - 1.8")
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_src[_src.index('def strip('):_src.index('def flyover():')]); exec(_ten[_ten.index('class Wall:'):_ten.index('# ── 상가 밑동(118~121동 아래)')])
ground()
def poly(m, P, y, up=True, col=None):                     # 평평한 다각형(raw 좌표)
    t = TX[m][1] if m in TX else (1, 1)
    for g in geoms(P, .05):
        E, T_ = earcut(g)
        for a, b, c in T_:
            if ((E[b][0] - E[a][0]) * (E[c][1] - E[a][1]) - (E[b][1] - E[a][1]) * (E[c][0] - E[a][0]) > 0) == up: b, c = c, b
            tri(m, *[V3(E[i], y) for i in (a, b, c)], [(X(E[i][0]) / t[0], Z(E[i][1]) / t[1]) for i in (a, b, c)], col)
def walls(P):                                             # 바깥을 보는 벽 목록
    q = [tuple(p) for p in list(P.exterior.coords)[:-1]]; o = []
    for a, b_ in zip(q, q[1:] + q[:1]):
        if dist(a, b_) < .35: continue
        w = Wall(a, b_); m = (np.array(a) + b_) / 2; o.append(w if not P.contains(Point(m + w.n * .25)) else Wall(b_, a))
    return o
def shell(P, y, h, mat, col=None, par=.6, roof='#b9b8b2', cap='#d5d4cf', skirt=1.6, roofm='paint'):
    top = y + h
    for w in walls(P): w.face(mat, 0, w.L, 0, y - skirt, top + par, None, col); w.back('paint', 0, w.L, -.2, top, top + par, '#a9a8a2'); w.top('paint', 0, w.L, -.24, .04, top + par, cap)
    poly(roofm, P, top + .02, True, roof if roofm == 'paint' else None); return walls(P)
def face_(ws, dx, dz, k=0):                               # (dx, dz) 쪽을 보는 벽 가운데 k번째로 긴 벽
    d = np.array((dx, dz)) / hypot(dx, dz); return sorted((w for w in ws if w.n @ d > .55), key=lambda w: -w.L)[k]
def wins(w, y, tex='nwin', ww=1.6, hh=1.4, gap=1.7, sill=1.0, s0=.7, s1=None, o=.05, n=None):      # 창 한 줄
    s1 = w.L - .7 if s1 is None else s1; L = s1 - s0
    if L < ww * .8: return
    n = n or max(1, int((L + gap) / (ww + gap))); st = L / n
    for i in range(n): c = s0 + st * (i + .5); w.pic(tex, c - ww / 2, c + ww / 2, o, y + sill, y + sill + hh)
def band(w, y0, y1, m, s0=0, s1=None, o=.14, col=None): w.box(m, s0, w.L if s1 is None else s1, 0, o, y0, y1, col, 'frltb')
def awning(w, s0, s1, y, col, d=1.2):
    a, b_, c, e = w.P(s0, .06, y), w.P(s1, .06, y), w.P(s1, d, y - .5), w.P(s0, d, y - .5); quad('paint', e, c, b_, a, None, col); quad('paint', a, b_, c, e, None, col); w.face('paint', s0, s1, d, y - .75, y - .5, None, col); w.back('paint', s0, s1, d, y - .75, y - .5, col)
SHOPT = ['shop1', 'shop2', 'shop3', 'shop4', 'shop0']
def shop(w, s0, s1, y, k=None, h=2.55, sh=.95, bg=None, awn=None, tex=None, i=0, pil=None):      # 1층 가게: 유리 + 간판띠 + 차양
    w.pic(tex or SHOPT[(i + int(s0 * 3)) % 4], s0 + .12, s1 - .12, .06, y + .08, y + h, max(1, round((s1 - s0) / 5)))
    if pil: [w.box('paint', s - .14, s + .14, 0, .16, y - .3, y + h, pil, 'frl') for s in (s0, s1)]
    if bg: w.box('paint', s0 + .04, s1 - .04, 0, .22, y + h, y + h + sh, bg, 'frltb')
    if k: w.sg(k, s0 + .12, s1 - .12, .26, y + h + .04, y + h + sh - .04)
    if awn: awning(w, s0 + .06, s1 - .06, y + h - .02, awn)
def edge(blk, a, b_, d, st=3.0):                          # 부지 둘레선에서 안으로 d(raw) 들인 선 가운데 px a → b 토막
    R_ = max(geoms(blk.buffer(-d, join_style=2)), key=lambda g: g.area).exterior; L = LineString(R_.coords); p, q = [L.project(Point(D(*v))) for v in (a, b_)]; lo, hi = min(p, q), max(p, q); c = [tuple(v) for v in substring(L, lo, hi).coords]
    if hi - lo > L.length / 2: c = [tuple(v) for v in substring(L, hi, L.length).coords] + [tuple(v) for v in substring(L, 0, lo).coords]
    if dist(c[0], D(*a)) > dist(c[-1], D(*a)): c = c[::-1]
    return along(LineString(c), st)
def two(m, a, b_, y0a, y0b, y1a, y1b, u0=0, col=None):    # 양면 띠(raw 점, 모델 높이)
    t = TX[m][1] if m in TX else (1, 1); w = dist(a, b_) / S; h = max(y1a - y0a, y1b - y0b); uv = ((u0 / t[0], 1), ((u0 + w) / t[0], 1), ((u0 + w) / t[0], 0), (u0 / t[0], 0))
    quad(m, V3(a, y0a), V3(b_, y0b), V3(b_, y1b), V3(a, y1a), uv, col); m in MASK or quad(m, V3(b_, y0b), V3(a, y0a), V3(a, y1a), V3(b_, y1b), (uv[1], uv[0], uv[3], uv[2]), col); return u0 + w
def slab(P, H0, h, m, th=.25, col=None, cap='#8a4a38', capm='paint'):      # 두께 있는 담: P 선, H0 바닥(raw 배열), h 높이(m)
    u = 0
    for i in range(len(P) - 1):
        a, b_ = np.array(P[i]), np.array(P[i + 1]); n = np.array((-(b_ - a)[1], (b_ - a)[0])) / dist(a, b_) * th / 2 * S; ya, yb = Y(H0[i]), Y(H0[i + 1]); t = TX[m][1] if m in TX else (1, 1); w = dist(a, b_) / S
        for s in (1, -1):
            p, q = (a + n * s, b_ + n * s); E = [(p, ya, u), (q, yb, u + w)]; E = E if s < 0 else E[::-1]; E = E if (E[1][0] - E[0][0]) @ np.array((n[1], -n[0])) * s >= 0 else E[::-1]; (e0, l0, u0), (e1, l1, u1) = E; quad(m, V3(e0, l0 - 1.2), V3(e1, l1 - 1.2), V3(e1, l1 + h), V3(e0, l0 + h), ((u0 / t[0], (h + 1.2) / t[1]), (u1 / t[0], (h + 1.2) / t[1]), (u1 / t[0], 0), (u0 / t[0], 0)), col)
        Q = [V3(a - n * 1.2, ya + h), V3(a + n * 1.2, ya + h), V3(b_ + n * 1.2, yb + h), V3(b_ - n * 1.2, yb + h)]; quad(capm, *Q, None, cap); quad(capm, *Q[::-1], None, cap); u += w
OH = lambda P: OUT(np.array([p[0] for p in P]), np.array([p[1] for p in P]))
def barrel(P, y, rise, col, n=8, ov=.4, gm=None, gcol=None, under='#8d9296'):      # 네 점 P(px순, 0-1 짧은 변)의 둥근 지붕. 용마루는 0-1 가운데 → 2-3 가운데
    p = [np.array(v, float) for v in P]; ax = (p[3] - p[0]) / dist(p[0], p[3]); f0 = lambda t: p[0] + (p[1] - p[0]) * t - ax * ov * S; f1 = lambda t: p[3] + (p[2] - p[3]) * t + ax * ov * S; hh = lambda t: y + rise * sin(pi * t) ** .8 if 0 < t < 1 else y
    for i in range(n):
        a, b_ = i / n, (i + 1) / n; Q = [V3(f0(a), hh(a)), V3(f0(b_), hh(b_)), V3(f1(b_), hh(b_)), V3(f1(a), hh(a))]; c = np.cross(np.subtract(Q[1], Q[0]), np.subtract(Q[3], Q[0])); Q = Q if c[1] > 0 else Q[::-1]; quad('paint', *Q, None, col); quad('paint', *[(q[0], q[1] - .12, q[2]) for q in Q[::-1]], None, under)
        if gm:
            for g0, g1 in ((lambda t: p[0] + (p[1] - p[0]) * t, 0), (lambda t: p[3] + (p[2] - p[3]) * t, 1)):
                E = [V3(g0(a), y - .05), V3(g0(b_), y - .05), V3(g0(b_), hh(b_) - .1), V3(g0(a), hh(a) - .1)]; quad(gm, *E, None, gcol); quad(gm, *E[::-1], None, gcol)
def funnel(w, s, y, a, h, col, ix=.12, iy=.2, iw=.42, ih=.5):      # 깔때기 창: 색 네모 안쪽으로 비스듬한 네 면 + 작은 창
    r = np.array(lin(col)); o0, o1 = .05, .05; A = [(s, y), (s + a, y), (s + a, y + h), (s, y + h)]; I = [(s + a * ix, y + h * iy), (s + a * (ix + iw), y + h * iy), (s + a * (ix + iw), y + h * (iy + ih)), (s + a * ix, y + h * (iy + ih))]
    for i, k in enumerate((1.25, .8, .55, .95)): j = (i + 1) % 4; quad('paint', w.P(A[i][0], o0, A[i][1]), w.P(A[j][0], o0, A[j][1]), w.P(I[j][0], o1, I[j][1]), w.P(I[i][0], o1, I[i][1]), None, tuple(np.minimum(r * k, 1)))
    w.pic('swin', I[0][0], I[1][0], .07, I[0][1], I[2][1])
TEAL, PURP, GRY, YEL, NAVY = '#3f9a96', '#6a6390', '#8f8f96', '#c9c58a', '#3a5a86'
exec(open(os.path.join(HERE, 'schools.py'), encoding='utf8').read())
exec(open(os.path.join(HERE, 'streets.py'), encoding='utf8').read())
save(os.path.join(OUTD, 'danji.glb'), 'MuhakBlock')
# ── 간판 모음 ──
G.clear(); SLOT = {}
for pt, k, x, y, z, w, h, nx, nz in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUTD, 'signs.glb'), 'MuhakSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', sorted(set(btex.SHOPC) - set(SLOT)))

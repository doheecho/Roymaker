# 래미안신당하이베르 땅·옹벽·터널·주차장·상가·커뮤니티·문주·조경 — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import btex
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('bfence', 'wire', 'snd')); OUTD = sys.argv[1]
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read(); _ten = open(os.path.join(HERE, '../make_tenshill/build.py'), encoding='utf8').read()
_sign0 = sign; SQ = []; PART = ['']
exec(_ten[_ten.index('def sign('):_ten.index('V3 = lambda')])           # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
# ── 바닥과 벽: 공용 ground()를 쓰고, 벽 무늬만 자리마다 고른다 ──
NWALL = unary_union([LOW.buffer(3), R90.line.buffer(26)]).difference(BX(100, 900, 500, 1100)); CSTR = BX(1431, 1700, 985, 1175).intersection(MR.buf(5)); ROCK = BERM.buffer(-.1).intersection(BX(1380, 1700, 60, 700)); RKL = R90.buf(1.3).boundary.buffer(1.2).intersection(BX(1375, 1700, 95, 700))
_SR = G_(*SOL).buffer(1.0); _LW = UPW.union(STAIR).union(BLK['p']).buffer(1.5)
def wm(p): q = Point(p); return 'cstripe' if _SR.contains(q) else 'conc' if _LW.contains(q) else 'nstone' if RKL.contains(q) else 'swall' if NWALL.contains(q) else 'cstripe' if CSTR.contains(q) else 'gran'
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('walk', 'lawn', 'court', 'stair', 'play', 'bld', 'land', 'garden', 'terr')").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)").replace("- .3, min(ob[i], hb[i]) - .3", "- 1.8, min(ob[i], hb[i]) - 1.8")
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_src[_src.index('def strip('):_src.index('def flyover():')])
ground()
exec(_ten[_ten.index('class Wall:'):_ten.index('# ── 상가 밑동(118~121동 아래)')])
def w_lab(w, k, y, top, s=None, o=.36): v = btex.b.SIGNS[k]; h = min(top * .72, w.L * v[1] / v[0]); b = h * v[0] / v[1]; c = w.L / 2 if s is None else s; p, q = w.P(c - b / 2, o, 0), w.P(c + b / 2, o, 0); _sign0(k, (p[0], p[2]), (q[0], q[2]), y + (top - h) / 2, y + (top + h) / 2, 0)
def lab(w, k, s0, s1, o, y0, y1): p, q = w.P(s0, o, 0), w.P(s1, o, 0); _sign0(k, (p[0], p[2]), (q[0], q[2]), y0, y1, 0)
def poly(m, P, y, up=True, col=None):                    # 평평한 다각형(raw 좌표)
    t = TX[m][1] if m in TX else (1, 1)
    for g in geoms(P, .2):
        V, T_ = earcut(g)
        for a, b, c in T_:
            if ((V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) > 0) == up: b, c = c, b
            tri(m, *[V3(V[i], y) for i in (a, b, c)], [(X(V[i][0]) / t[0], Z(V[i][1]) / t[1]) for i in (a, b, c)], col)
# ── 터널: 가운데 마당이 큰길 위를 덮는 지붕(두께 1m)과 양쪽 입구 ──
yp = Y(PZ); IST = [g for g in ISL]; poly('paver', TUN, yp); poly('conc', TUN, yp - 1.0, False)
for r in np.linspace(.08, .92, 7):                       # 터널 천장등
    L0 = MR.line.intersection(TUN); c = L0.interpolate(r, normalized=True); f = Fr(c.x, c.y); box3('paint', f, -1.6, 1.6, -.12, .12, yp - 1.12, yp - 1.02, '#eef6f4', 'nsewb')
def portal(p, r, k, posts=True):                         # p→r: 입구 앞에서 보아 왼→오른(px)
    w = Wall(D(*p), D(*r)); L = w.L; rd = float(np.ravel(MR.h(*D((p[0] + r[0]) / 2, (p[1] + r[1]) / 2)))[0]); yb = Y(rd) + 3.55; w.box('grand', -.4, L + .4, -.7, .12, yb, yp + .5, None, 'frltbk'); lab(w, k, L * .3, L * .92, .16, yb + .25, yb + .25 + L * .62 * 110 / 760)
    for i in range(4):
        for s in (1.2, L - 1.2) if posts else (): w.box('paint', s - .08, s + .08, -1.6 - i * 5, -1.45 - i * 5, Y(rd) - .5, yp - 1.0, '#7fd8d4', 'frlk')
    fence([D(*p), D(*r)], 'bfence', 1.15, None, [PZ + .7, PZ + .7]); return w
portal((1427, 1174), (1427, 1100), 'ptun'); portal((1013, 1074), (1013, 1150), 'ptun')
# ── 난간: 옆이 1.8 넘게 낮은 단의 가장자리 ──
SKIPR = unary_union([LineString([STA - STU * 6, STA + STU * 3.5]).buffer(9, cap_style=2), TUN.buffer(1.2), *[foot(k, 'base').buffer(2.4) for k in BB], ELV.buffer(3), G_((848, 690), (945, 716), (945, 660), (848, 660)), G_((620, 1000), (650, 1000), (650, 1030), (620, 1030)), L_((1590, 117), (1850, 121)).buffer(3.4), G_((345, 980), (430, 980), (430, 1030), (345, 1030))])
def rims():
    U = unary_union([r[1] for r in REG if r[0] in ('yard', 'terr', 'lawn', 'walk', 'free', 'path', 'garden', 'court', 'play', 'pw')])
    done = []
    for n, g, f, m in REG:
        if n not in ('yard', 'terr', 'lawn', 'walk', 'free', 'path', 'pw', 'court'): continue
        for ring in [g.exterior, *g.interiors]:
            P = np.array(along(ring, 4)); T_ = np.gradient(P, axis=0); l = np.hypot(*T_.T); l[l == 0] = 1; N = np.c_[T_[:, 1], -T_[:, 0]] / l[:, None]; ins = shapely.intersects_xy(g, *(P + N * .6).T); N = np.where(ins[:, None], -N, N); A = P - N * .55; h = f(*A.T); O_ = P + N * 1.3; o = gha(*O_.T); out = ~shapely.intersects_xy(SITE, *O_.T); o = np.where(out, outer(*O_.T) + .45, o); low = (h - o > 1.8) & ~shapely.intersects_xy(SKIPR, *P.T); i = 0
            while i < len(P) - 1:
                if low[i] and low[i + 1]:
                    j = i
                    while j < len(P) - 1 and low[j + 1]: j += 1
                    fence([tuple(p) for p in A[i:j + 1]], 'bfence', 1.2, None, h[i:j + 1]); i = j
                i += 1
rims()
# ── 옹벽 그림: 벽 바로 앞(4cm)에 색 띠·주차장 창을 덧댄다. fn(s, 벽 높이, 전체 길이) → [(무늬, 아래, 위)] (m) ──
def wallrun(line, side, fn, st=2.6, off=.06, thr=1.8):   # line은 아래쪽 땅과 위쪽 마당의 경계(raw), side = +1이면 진행 방향 오른쪽이 아래
    P = np.array(along(line, st)); s = 0
    for a, b in zip(P, P[1:]):
        d = b - a; l = np.hypot(*d); n = np.array((-d[1], d[0])) / l * side; m = (a + b) / 2; lo = float(gha(*(m + n * 1.0))[0]); hi = float(gha(*(m - n * 1.2))[0]); w = l / S
        if hi - lo > thr:
            B, T = Y(lo), Y(hi); p, q = (a, b) if side > 0 else (b, a); s0 = s if side > 0 else s + w; s1 = s + w if side > 0 else s
            for mt, e0, e1 in fn(s, w, T - B):
                f0, f1 = (e0 if callable(e0) else (lambda _, v=e0: v)), (e1 if callable(e1) else (lambda _, v=e1: v)); k = off * (1 + .5 * (mt in ('louv', 'shopw'))); A_, B_ = p + n * k * S, q + n * k * S; t = TX[mt][1]
                y00, y01, y10, y11 = f0(s0), f1(s0), f0(s1), f1(s1)
                if y01 - y00 < .02 and y11 - y10 < .02: continue
                pic = mt in ('shopw',); uv = ((0, 1), (.6, 1), (.6, 0), (0, 0)) if pic else ((s0 / t[0], -y00 / t[1]), (s1 / t[0], -y10 / t[1]), (s1 / t[0], -y11 / t[1]), (s0 / t[0], -y01 / t[1])); uv = uv if side > 0 or pic else tuple((1 - u, v) for u, v in uv); quad(mt, V3(A_, B + y00), V3(B_, B + y10), V3(B_, B + y11), V3(A_, B + y01), uv)
        s += w
def wline(poly_, clip): g = poly_.boundary.intersection(BLK['n'].buffer(-1.5)).intersection(clip); g = shapely.line_merge(g) if g.geom_type != 'LineString' else g; return sorted(getattr(g, 'geoms', [g]), key=lambda q: -q.length)
zig = lambda s, p=23, a=.6: a * np.interp((s % p) / p, [0, .35, .5, .85, 1], [0, 0, 1, 1, 0])
def side_of(L):                                          # 아래쪽이 오른쪽(+1)인지
    p, q = L.interpolate(L.length / 2), L.interpolate(L.length / 2 + 1); n = np.array((-(q.y - p.y), q.x - p.x)); a, b = [float(gha(p.x + e * n[0] * 1.5, p.y + e * n[1] * 1.5)[0]) for e in (1, -1)]; return 1 if a < b else -1
def f115(s, w, H): return [('teal', .35, lambda u: .35 + .16 * H + zig(u, 31, .5)), ('navy', lambda u: .35 + .16 * H + zig(u, 31, .5), lambda u: .38 * H + zig(u, 31, .7)), ('teal', lambda u: .70 * H + zig(u, 27, .4), lambda u: .82 * H + zig(u, 27, .4))]
def f88(s, w, H): return [('navy', 1.1, lambda u: .34 * H + zig(u, 40, .9)), ('teal', lambda u: .60 * H + zig(u, 34, .3), lambda u: .71 * H + zig(u, 34, .5))]
def f88p(s, w, H):                                       # 주차장 창 두 줄
    i = int(s / w) % 5; m = ('louv', 'shopw', 'louv', None, 'louv')[i]; k = min(H, 9) / 9
    return [('navy', 3.9 * k, 5.15 * k), ('teal', 4.3 * k, 4.8 * k)] + ([(m, 2.75 * k, 3.85 * k), (m, 5.2 * k, 6.35 * k)] if m else [('swall', 2.75 * k, 3.85 * k)])
def f90(s, w, H): return [('navy', 0, lambda u: .42 * H + zig(u, 36, .5))] + ([('louv', .42 * H + .3, .42 * H + 1.25)] if 26 < s < 60 else [])
for L0 in wline(LOW.union(ELV.buffer(.1)), BX(1500, 1960, 60, 700).union(BX(955, 1700, 560, 800))):
    if L0.length < 14: continue
    cuts = [(BX(1590, 1900, 60, 145), f115), (BX(1560, 1700, 145, 330), f88), (BX(1380, 1700, 330, 700), f88p), (BX(955, 1380, 560, 800), f90)]
    for bx_, fn in cuts:
        g = L0.intersection(bx_); g = shapely.line_merge(g) if g.geom_type != 'LineString' else g
        for q in getattr(g, 'geoms', [g]):
            if q.geom_type == 'LineString' and q.length > 6: wallrun(q, side_of(q), fn)
# 90길 삼거리~102동 뒤: 화강석 + 남색 띠 + 청록 결무늬
for g in (L_((966, 662), (964, 690), (938, 705)), L_((700, 727), (770, 700), (848, 696))):
    wallrun(g, side_of(g), lambda s, w, H: [('gshade', .9, lambda u: 2.0 + zig(u, 22, .5)), ('tealr', .62 * H, .9 * H)], off=.08)
# ── 골목 엘리베이터 탑(유리)과 계단 난간 ──
_p = [np.array(p) for p in list(ELV.exterior.coords)[:4]]; y0, y1 = Y(ho(915, 666)), Y(EY) + 4.4
for a, b in zip(_p, _p[1:] + _p[:1]):
    w = Wall(b, a); w = w if not ELV.contains(Point((np.array(a) + b) / 2 + np.array((w.n[0], w.n[1])) * .5)) else Wall(a, b); w.face('lift', 0, w.L, .1, y0 - .4, y1); w.box('paint', -.1, w.L + .1, -.1, .22, y1, y1 + .16, '#2a2e34'); [w.box('paint', s - .07, s + .07, .08, .2, y0 - .4, y1, '#23272c', None and '' or 'frl') for s in (0, w.L)]
poly('paint', ELV.buffer(.25), y1 + .16, True, '#3a3f45')
w = Wall(D(868.5, 699.9), D(880.5, 699.3)); w.box('gran', 0, w.L, -.12, .12, Y(ho(872, 690)) - .5, Y(ho(862, 668) + 4.2) - .06, None, 'frltbk')   # 계단참 옆 틈 막이
w = Wall(_p[0], _p[1]); w = w if w.n[1] < 0 else Wall(_p[1], _p[0]); w.box('paint', .5, w.L - .5, .1, 1.5, y0 + 2.5, y0 + 2.62, '#30343a', 'frltb'); w.face('paint', .8, w.L - .8, .14, y0 + .05, y0 + 2.2, None, '#7f98a6')
def srail(a, b, w, h0, h1, m='bfence'):
    a, b = np.array(D(*a)), np.array(D(*b)); u = (b - a) / dist(a, b); v = np.array((-u[1], u[0])); k = max(2, round(dist(a, b) / 3))
    for s in (-1, 1): fence([tuple(a + (b - a) * i / k + v * s * w / 2) for i in range(k + 1)], m, 1.0, None, [h0 + (h1 - h0) * i / k for i in range(k + 1)])
srail((862, 672), (862, 700), 4.4, ho(862, 668), ho(862, 668) + 4.2); srail((876, 707), (936, 699), 3.6, ho(862, 668) + 4.2, EY); srail((1592, 116.5), (1846, 121), 3.3, -25.9, -17.0)
# ── 상가 앞면(다산로36가길): 1층 유리 + 짙은 판 + 2층 띠창 + 짙은 판 + 화강석 ──
y = Y(SHF); HY = Y(YA) - y; SH = [tuple(p) for p in SHL.coords]
def recess(w, s0, s1, d, y0, y1, m='gran', floor='conc'): w.rt(m, s0, -d, 0, y0, y1); w.lt(m, s1, -d, 0, y0, y1); w.top(floor, s0, s1, -d, 0, y0); w.bot('paint', s0, s1, -d, 0, y1, '#4a4644')
F1, F2, F3, F4 = 2.75, 3.85, 5.65, 6.45
def shopbay(w, s0, s1, k1, k2, i, win='shopw', big=False):
    b0, b1 = s0 + .06, s1 - .06; w.pic(f'shop{i % 5}', b0, b1, .06, y, y + F1, max(1, (s1 - s0) / 5)); w.box('dpan', s0, s1, 0, .22, y + F1, y + F2, None, 'frltb'); w.pic(win, b0, b1, .06, y + F2, y + F3, max(1, (s1 - s0) / 5.4)); w.box('dpan', s0, s1, 0, .2, y + F3, y + F4, None, 'frltb'); w.box('paint', b0, b1, .05, .14, y + F2 + 1.02, y + F2 + 1.1, '#2a292d')
    if k1: w.sg(k1, b0 + .25, b1 - .25, .28, y + F1 + .06, y + F2 - .04)
    if k2:
        for (k, a, e) in k2: w.sg(k, s0 + a * (s1 - s0), s0 + e * (s1 - s0), .1 if k in ('gswin', 'susun', 'emath', 'sherpa', 'mirae', 'pianow', 'design', 'hana2') else .26, y + (F2 + .08 if k in ('gswin', 'susun', 'emath', 'sherpa', 'mirae', 'pianow', 'design', 'hana2') else F3 + .02), y + (F3 - .08 if k in ('gswin', 'susun', 'emath', 'sherpa', 'mirae', 'hana2') else F2 + .8 if k in ('pianow', 'design') else F4 - .02))
def col_(w, s0, s1, o=.5, top=None): w.box('gran', s0, s1, 0, o, y - 1.2, y + (top or HY), None, 'frlt')
PART[0] = '상가 서쪽 모퉁이'
W_ = [Wall(a, b) for a, b in zip(SH[::-1], SH[::-1][1:])]        # 바깥에서 보아 왼(동)→오른(서·남)
print('상가 벽', [(i, round(w.L, 1)) for i, w in enumerate(W_)], '높이', round(HY, 2), '바깥쪽', [tuple(np.round(w.n, 2)) for w in W_])
# W_: 0 (850,697)-(770,700) … 3 (640,752)-(612,763) 주차장 입구 옆, 4 (612,763)-(600,768), 5 (600,768)-(470,822), 6 (470,822)-(345,878), 7~ 모퉁이
w = W_[2]; g_ = Y(ho(668, 728)); w.box('gran', 1.0, 1.5, -.1, .5, g_ - 1, g_ + 3.6, None, 'frlt'); recess(w, 1.6, 6.4, 2.2, g_ - .2, g_ + 2.7); w.face('paint', 1.6, 6.4, -2.2, g_ - .3, g_ + 2.7, None, '#15161a'); w.face('paint', 1.6, 6.4, .05, g_ - .3, g_ + 2.7, None, '#1d1e22'); PART[0] = '상가 동쪽 벽'
for k, a, e, h0, h1 in (('bella', 1.7, 4.6, 3.3, 4.05), ('hana2', 4.8, 6.2, 2.85, 3.5), ('mirae', 6.3, 8.0, 2.85, 3.4), ('kim', .1, 1.0, 2.0, 2.5)): w.sg(k, a, e, .1, g_ + h0, g_ + h1)
# 상가 주차장 입구(차 굴)
w = Wall(D(645, 750), D(607, 766)); L = w.L; g_ = Y(ho(620, 735)); PART[0] = '상가 주차장 입구'
w.box('gran', -.55, .05, -1, .55, g_ - 1, g_ + 6.4, None, 'frlt'); w.box('gran', L - .05, L + .55, -1, .55, g_ - 1, g_ + 6.4, None, 'frlt'); w.box('gran', -.55, L + .55, -1, .55, g_ + 5.9, g_ + 6.4, None, 'frltb'); w.face('paint', 0, L, .08, g_ - .5, g_ + 2.6, None, '#141518'); w.pic('shopw', 0, L, .12, g_ + 3.2, g_ + 5.1, 1.4); w.box('louv2', 0, L, 0, .3, g_ + 5.1, g_ + 5.9, None, 'frltb'); w.box('dpan', 0, L, 0, .3, g_ + 2.6, g_ + 3.2, None, 'frltb'); lab(w, 'only', .5, L - .5, .34, g_ + 2.45, g_ + 2.45 + (L - 1) / 6)
[w.box('paint', s, s + .16, .1, 2.2, g_ - .1, g_ + .22, '#e2b52c') for s in (.15, L - .31)]
w = W_[4]; col_(w, 0, w.L, .1)
w = W_[5]; L = w.L; PART[0] = '상가 가운데'; n = 6; bw = (L - .2) / n
for i, (k1, k2) in enumerate([('jjim', [('hana3', .1, .95)]), ('voice', [('design', .1, .9)]), ('seojun', []), ('yeon', [('piano', .05, .95), ('pianow', .1, .9)]), ('pasta', []), ('maum', [('nail', .1, .9)])]): shopbay(w, .1 + i * bw, .1 + (i + 1) * bw, k1, k2, i)
w.sg('voicew', .1 + bw + .3, .1 + 2 * bw - .3, .1, y + .2, y + 1.9, False)
w = W_[6]; L = w.L; bw = (L - 3.4) / 4; PART[0] = '상가 서쪽'
for i, (k1, k2) in enumerate([(None, [('mirae', .06, .96)]), ('mind', [('sherpa', .05, .48), ('emath', .52, .95)]), ('dream', [('susun', .1, .5)])]): shopbay(w, i * bw, (i + 1) * bw, k1, k2, i + 2)
s = 3 * bw; col_(w, s, s + .5, .7, HY); col_(w, s + 2.9, s + 3.4, .7, HY); recess(w, s + .5, s + 2.9, 1.6, y, y + 2.6); w.face('paint', s + .5, s + 2.9, .03, y - .3, y + 2.6, None, '#2c2b2d'); w.box('gran', s + .5, s + 2.9, 0, .25, y + 2.6, y + F2, None, 'frltb'); w.pic('shopw', s + .5, s + 2.9, .06, y + F2, y + F3, .5); w.box('louv2', s + .5, s + 2.9, 0, .3, y + F4 + .1, y + HY - .1, None, 'frltb'); w.box('dpan', s + .5, s + 2.9, 0, .2, y + F3, y + F4 + .1, None, 'frltb'); w.sg('hana1', s + .55, s + 2.85, .26, y + F3 + .08, y + F4); w.sg('hana2', s + .7, s + 2.7, .1, y + F2 + .5, y + F3 - .1); w.sg('hanav', s + 2.95, s + 3.35, .75, y + 2.7, y + 4.6)
PART[0] = 'GS25 모퉁이'; shopbay(w, s + 3.4, L, 'sinsang', [('gswin', .02, .98)], 1)
for j, w in enumerate(W_[7:-1]): shopbay(w, 0, w.L, None, [('gswin', .0, 1.0)] if j < 2 else [], j + 3); 
W_[7].sg('gs25', 0, W_[7].L, .3, y + F3 + .06, y + F4 - .04); w = W_[8]; w.sg('gs25', 0, w.L, .3, y + F3 + .06, y + F4 - .04)
w = W_[-1]; [w.sg(k, a, e, .12, Y(YA) - h1, Y(YA) - h0) for k, a, e, h0, h1 in (('maumw', .4, 3.0, .25, 1.3), ('dreamw', 3.1, 5.9, .25, 1.5))]
# 후문 쪽 상가 벽(안내 간판판)과 경비실
PART[0] = '후문 쪽 벽'; w = Wall(D(398, 984), D(420, 1002)) if False else W_[-1]; [w.sg(k, a, e, .13, Y(YA) - h1, Y(YA) - h0) for k, a, e, h0, h1 in (('gsv', 6.2, 7.0, .3, 4.0), ('dirh', 7.1, 9.0, .3, 1.05), ('dirm', 7.1, 9.0, 1.1, 1.85), ('dirp', 7.1, 9.0, 1.9, 2.65), ('dirl', 7.1, 9.0, 2.7, 3.4), ('dirg', 7.1, 9.0, 3.45, 4.1), ('mumm', 3.4, 5.4, 1.7, 2.4))]
rl = [tuple(p) for p in np.array(along(L_((598, 757), (470, 810), (405, 838)), 3))]; fence(rl, 'bfence', 1.0, None, [max(float(OUT(*p)[0]), SHF) + .02 for p in rl])      # 상가 앞 낮은 마당 난간
# ── P3 주차장 앞면(큰길가): 열린 주차장 + 화강석 띠 ──
P3 = [D(*p) for p in P3F]; FW = [Wall(a, b) for a, b in zip(P3, P3[1:])]; yd = Y(PD)
for i, w in enumerate(FW):
    g0, g1 = [Y(float(OUT(*q)[0])) for q in (P3[i], P3[i + 1])]; g_ = min(g0, g1); t_ = max(g0, g1)
    if i < 2:
        w.face('paint', 0, w.L, .1, g_ - .4, t_ + 2.55, None, '#1a1b1f'); w.box('gran', 0, w.L, -.3, .35, t_ + 2.45, yd + .3, None, 'frltb')
        for s in np.arange(.4, w.L, 5.2): w.box('paint', s, s + .55, .05, .3, g_ - .4, t_ + 2.45, '#d9d6cc', 'frl')
        for s in np.arange(1.6, w.L - 1.5, 2.7):
            if not (i == 0 and 7.4 < s < 13): c = R0.choice(CARC); w.box('paint', s, s + 1.75, .12, .2, g_ + .25, g_ + .95, c, 'frlt'); w.box('paint', s + .15, s + 1.6, .12, .17, g_ + .95, g_ + 1.5, '#39454c', 'frlt')
        if i == 0: w.box('grand', 6.6, 14.2, .3, .5, t_ + 2.5, t_ + 3.75, None, 'frltb'); lab(w, 'p3', 7.0, 13.8, .54, t_ + 2.62, t_ + 3.6); [w.box('paint', s, s + .2, .1, .7, g_ - .1, g_ + .3, '#e2b52c') for s in (7.2, 13.3)]
        fence([tuple(np.array(P3[i]) + (np.array(P3[i + 1]) - P3[i]) * e + np.array(w.n) * .8) for e in np.linspace(*((0, .28) if i == 0 else (.0, 1)), 6)], 'bfence', 1.0, None, [g_ * S + (t_ - g_) * S * e for e in np.linspace(0, 1, 6)])
    else: w.face('gshade', 0, w.L, .06, g_ + .5, g_ + 1.3); w.box('gran', 0, w.L, -.3, .12, yd - .3, yd + .3, None, 'frlt')
# ── 커뮤니티센터(113동 앞)·어린이집(112동 앞) 앞면 ──
CW = [Wall(D(*a), D(*b)) for a, b in zip(CWL, CWL[1:])]; yt = Y(TE)
for i, w in enumerate(CW):
    a, b = [Y(float(gha(D(*q)[0] - 1.5, D(*q)[1])[0])) for q in (CWL[i], CWL[i + 1])]; g_ = max(a, b); H = yt - g_
    w.face('gshade', 0, w.L, .05, g_ + 2.75, g_ + 3.35)
    if i in (0, 1, 4, 5):
        n = max(1, round(w.L / 5)); d = w.L / n
        for j in range(n): w.box('paint', j * d + .35, (j + 1) * d - .35, .02, .1, g_ + .7, g_ + 2.6, '#23282a', 'frltb'); w.pic('shopw', j * d + .45, (j + 1) * d - .45, .12, g_ + .8, g_ + 2.5)
w = CW[2]; g_ = Y(float(gha(D(1720, 850)[0] - 2.5, D(1720, 850)[1])[0])); L = w.L; w.box('gshade', -.6, L + .6, 0, .45, g_ + 2.7, yt + .4, None, 'frltb'); w.pic('shop4', L * .2, L * .75, .1, g_, g_ + 2.55); lab(w, 'comm', L * .08, L * .92, .5, g_ + 3.3, g_ + 3.3 + L * .84 * 80 / 760); lab(w, 'gym', .1, L * .17, .12, g_ + 1.6, g_ + 2.1); w.box('paint', -.4, L + .4, .4, 1.6, g_ + 2.58, g_ + 2.72, '#3a3c42')
w = CW[4]; g_ = Y(float(gha(D(1708, 950)[0] - 2.5, D(1708, 950)[1])[0])); [lab(w, f'kid{i}', w.L * .1 + i * w.L * .135, w.L * .1 + i * w.L * .135 + .9, .14, g_ + 2.68, g_ + 3.58) for i in range(6)]; w.box('paint', 0, w.L, .02, .09, g_, g_ + .7, '#c98a3a', 'frlt')
# ── 문주: 화강석 틀 + 옥빛 유리 띠 ──
def gate(p, r, k, h=4.6, guard=None):                    # p→r(px): 단지로 들어가며 보아 왼→오른
    w = Wall(D(*p), D(*r)); L = w.L; g0, g1 = Y(float(outer(*D(*p))[0]) + .45), Y(float(outer(*D(*r))[0]) + .45); y_ = max(g0, g1); w.box('grand', -.9, 0, -1.1, .5, min(g0, g1) - .8, y_ + h + .95, None, 'frltk'); w.box('grand', L, L + .9, -1.1, .5, min(g0, g1) - .8, y_ + h + .95, None, 'frltk'); w.box('grand', -.9, L + .9, -1.1, .5, y_ + h, y_ + h + .95, None, 'frltbk')
    c = '#9fdcdb'; w.box('paint', -.72, L + .72, .5, .58, y_ + h + .14, y_ + h + .74, c, 'frltb'); w.box('paint', L + .22, L + .72, .5, .58, y_ + .2, y_ + h + .2, c, 'frltb'); w.box('paint', -.72, -.22, .5, .58, y_ + .2, y_ + h + .2, c, 'frltb'); lab(w, k, L * .3, L * .3 + 7.4, .3, y_ + h + .95, y_ + h + 1.85); p_, q_ = w.P(L * .3, .3, 0), w.P(L * .3 + 7.4, .3, 0)
    if guard is not None: s = guard; e = -1 if s < L / 2 else 1; a, b = (s, s + 3.6); w.box('grand', a, b, -3.2, -.2, y_ - .8, y_ + 2.9, None, 'frltk'); w.pic('shopw', a + .3, b - .3, -.14, y_ + 1.0, y_ + 2.2, .6); w.box('paint', a - .25, b + .25, -3.5, .2, y_ + 2.9, y_ + 3.05, '#3a3b3e'); lab(w, 'secu', a + .4, b - .4, -.12, y_ + 2.3, y_ + 2.75)
    return w
gate((1958, 686), (1958, 594), 'raemian'); gate((404, 973), (386, 1043), 'raemian')
for px, py, a in ((1925, 583, 0), (438, 984, .25)):      # 경비실(길 밖 부지)
    f = Fr(*D(px, py), a); y_ = Y(float(outer(*D(px, py))[0]) + .45); box3('grand', f, -1.9, 1.9, -1.4, 1.4, y_ - 1.2, y_ + 2.9, None, 'nsewt'); box3('paint', f, -2.2, 2.2, -1.7, 1.7, y_ + 2.9, y_ + 3.05, '#3a3b3e', 'nsewtb'); s_ = 1; box3('shopw', f, -1.5, 1.5, 1.4, 1.46, y_ + .95, y_ + 2.2, None, 's'); p_, q_ = f(-1.3, 1.5, 0), f(1.3, 1.5, 0); _sign0('secu', (p_[0], p_[2]), (q_[0], q_[2]), y_ + 2.35, y_ + 2.78, 0)
# ── 난계로 쪽 방음 유리 울타리와 산울타리 ──
NGE = unary_union([l.buffer(h + 1.7) for l, h in KEEP]).boundary
for b in ('n', 's'):
    g = NGE.intersection(BLK[b]); g = shapely.line_merge(g) if g.geom_type == 'MultiLineString' else g
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type != 'LineString' or q.length < 16: continue
        P = [p for p in along(q, 3.4) if not BX(1800, 2010, 560, 716).contains(Point(p)) and D(0, 112)[1] < p[1] < D(0, 1010)[1]]
        if len(P) > 3: fence(P, 'snd', 2.2, None); [bush(p[0], p[1] - 0, .55, R0.choice(['#4f6f35', '#5a7a3c', '#466430'])) for p in along(LineString(P).parallel_offset(1.0, 'left' if LineString(P).parallel_offset(1.0, 'left').distance(KEEP[1][0]) < LineString(P).distance(KEEP[1][0]) else 'right'), 1.7)]
# ── 동 입구 띠지붕(드러난 돌 기단 쪽) ──
def lobby(px, py, ang, k, w_=5.2, h=2.7):
    c = D(px, py); f = Fr(*c, ang); y_ = YG(*c); [box3('grand', f, a, a + .7, -.4, 1.1, y_ - .4, y_ + h, None, 'nsew') for a in (-w_ / 2, w_ / 2 - .7)]; box3('grand', f, -w_ / 2 - .3, w_ / 2 + .3, -.4, 1.4, y_ + h, y_ + h + .62, None, 'nsewtb'); box3('paint', f, -w_ / 2 + .7, w_ / 2 - .7, -.3, -.05, y_, y_ + h, '#1b1c1f', 's'); p, q = f(-1.7, 1.44, 0), f(1.7, 1.44, 0); _sign0(k, (p[0], p[2]), (q[0], q[2]), y_ + h + .06, y_ + h + .58, 0)
# ── 조형물·놀이터·코트·정자·주차·재활용장 ──
x0, z0 = [f(v) for f, v in zip((X, Z), D(662, 960))]; g_ = Y(GD); h_ = 0
for i, r in enumerate((.85, .8, .72, .78, .66, .6)): blob(x0 + (.3 if i % 2 else -.25), g_ + h_ + r * .8, z0 + (.2 if i % 3 else -.2), r, r * .92, r, '#dfe4e8'); h_ += r * 1.25
blob(x0 - 2.6, g_ + .7, z0 + 2.2, .9, .8, .9, '#d5dade')
slide(*D(908, 952), .4); swing(*D(885, 930), .9); slide(*D(1218, 1020), .2); swing(*D(1244, 1048), .7); slide(*D(1790, 126), 0); slide(*D(1130, 1318), 0); swing(*D(1160, 1322), .1); slide(*D(515, 1155), .4)
for i, (c_, h) in enumerate((('#7ab83c', 1.7), ('#e8a02c', 3.3))): f = Fr(*D(1648 + i * 12, 612 + i * 3), .3); y_ = YG(*D(1648 + i * 12, 612)); box3('paint', f, -.45, .45, -.4, .4, y_ - .2, y_ + h, c_, 'nsewt')
def loop(P, y, col='#f1f2ee', t=.07): [bar('paint', V3(P[i], y), V3(P[(i + 1) % len(P)], y), t, col) for i in range(len(P))]
for k, (g, h) in TEN.items(): q = list(g.exterior.coords)[:4]; c = np.mean(q, axis=0); y_ = Y(h) + .03; loop([tuple(c + (np.array(p) - c) * .8) for p in q], y_); a, b = [(np.array(q[i]) + np.array(q[i + 1])) / 2 for i in (0, 2)]; bar('paint', V3(c + (a - c) * .8, y_), V3(c + (b - c) * .8, y_), .07, '#f1f2ee'); fence(along(LineString([*q, q[0]]), 5), 'wire', 2.6, '#3f6a50', None, .09)
exec(_ten[_ten.index('def pavil('):_ten.index('pavil(1572')]); exec(_ten[_ten.index('def bench('):_ten.index('def snap(')])
pavil(750, 958); pavil(1160, 790); pavil(1470, 1378); pavil(1300, 745); pavil(1828, 140)
for px, py, a in ((1108, 1052, pi / 2), (1290, 930, 0), (1395, 1040, pi / 2), (1210, 1112, pi), (820, 900, 0), (700, 980, pi / 2), (1742, 180, 0), (1380, 1376, 0), (1040, 748, .3), (655, 1000, 0)): bench(px, py, a)
def recyc(px, py, ang=0):
    c_ = D(px, py); f = Fr(*c_, ang); y = YG(*c_); [cyl('paint', *f(a, b, 0)[::2], y - .3, y + 2.6, .08, n=6, col='#3a3c3e', cap=False) for a in (-3.4, 0, 3.4) for b in (-1.4, 1.4)]; box3('paint', f, -3.8, 3.8, -1.8, 1.8, y + 2.6, y + 2.8, '#26282a', 'nsewtb'); [box3('paint', f, a, a + 1.0, -1.1, -.1, y, y + 1.15, c, 'nsewt') for a, c in ((-3.2, '#3f7ab0'), (-2.0, '#4f9a57'), (-.8, '#d9a92e'), (.5, '#b8483c'), (1.8, '#8d9396'))]; p, q = f(-2.4, 1.83, 0), f(2.4, 1.83, 0); _sign0('recyc', (p[0], p[2]), (q[0], q[2]), y + 1.75, y + 2.6, 0)
recyc(1100, 742, .1); recyc(1410, 730, .5); recyc(1690, 300, pi / 2); recyc(1560, 1300, .2)
for px, py, a in ((1150, 752, .1), (1172, 755, .1), (1330, 742, -.2), (1500, 676, -.4), (1700, 960, pi / 2), (1540, 1000, 1.3)): car(*D(px, py), a)
w = Wall(D(1572, 1118), D(1610, 1090)) if False else None
def banner(k, a, b, dy=.15): p, q = D(*a), D(*b); y_ = YG(*p) + dy; _sign0(k, (X(p[0]), Z(p[1])), (X(q[0]), Z(q[1])), y_, y_ + dist(p, q) / S * btex.b.SIGNS[k][1] / btex.b.SIGNS[k][0], 0)
# ── 201동: 주차 칸, 태양광 지붕 ──
_a, _b = np.array(D(262, 1262)), np.array(D(346, 1369)); _u = (_b - _a) / dist(_a, _b); _v = np.array((-_u[1], _u[0])); n = int(dist(_a, _b) / 3.9)      # 칸 폭 2.5m
for i in range(n + 1):
    p, q = _a + _u * 3.9 * i, _a + _u * 3.9 * i + _v * 7.2
    if PK2.buffer(-.2).contains(LineString([p, q])): bar('paint', V3(p, YG(*p) + .03), V3(q, YG(*q) + .03), .09, '#f1f2ee')
    if i % 3 != 1 and i < n and PK2.buffer(-1).contains(Point(p + _u * 1.95 + _v * 3.6)): car(*(p + _u * 1.95 + _v * 3.6), atan2(_v[1], _v[0]))
# 지하주차장 입구: 짙은 문틀(OUT P IN)과 휘어 내려가는 길을 덮은 지붕
_s = G_(*SOL); y0_ = Y(Y201); y_ = y0_ + 3.0; _rf = _s.buffer(.9); poly('paint', _rf, y_ + .2, True, '#4d4a4a'); poly('paint', _rf, y_, False, '#8a6a58'); _q = [tuple(p) for p in along(_rf.exterior, 2.2)]
for a, b in zip(_q, _q[1:]): quad('paint', V3(a, y_), V3(b, y_), V3(b, y_ + .24), V3(a, y_ + .24), None, '#e6e4e0'); quad('paint', V3(b, y_), V3(a, y_), V3(a, y_ + .24), V3(b, y_ + .24), None, '#e6e4e0')
for g in [LineString([(_s.bounds[0], z), (_s.bounds[2], z)]).intersection(_s) for z in np.arange(_s.bounds[1] + 1.2, _s.bounds[3], 2.4)] + [LineString([(x, _s.bounds[1]), (x, _s.bounds[3])]).intersection(_s) for x in np.arange(_s.bounds[0] + 1.2, _s.bounds[2], 1.8)]:
    for q in getattr(g, 'geoms', [g]):
        if q.geom_type == 'LineString' and q.length > .5: c = list(q.coords); bar('paint', V3(c[0], y_ + .21), V3(c[-1], y_ + .21), .05, '#8d8784')
_dr = G_((340, 1405), (400, 1365), (412, 1398), (374, 1436)); _rr = [p for p in along(_s.buffer(.7).exterior, 3)]
for i, (a, b) in enumerate(zip(_rr, _rr[1:])):           # 옆면: 낮은 난간벽 + 기둥 + 갈색 살
    if _dr.contains(Point(a)) or _dr.contains(Point(b)): continue
    bar('paint', V3(a, y0_ - .1), V3(a, y_), .12, '#d9d6d2'); bar('paint', V3(a, y0_ + 1.05), V3(b, y0_ + 1.05), .07, '#5a443a'); bar('paint', V3(a, y0_ + 2.1), V3(b, y0_ + 2.1), .07, '#5a443a')
    m_ = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2); bar('paint', V3(m_, y0_), V3(m_, y0_ + 1.05), .05, '#5a443a')
w = Wall(D(402, 1386), D(366, 1421)); L = w.L; [w.box('paint', a, b, -.9, .5, y0_ - .5, y_ + .75, '#2b2728', 'frltk') for a, b in ((-.5, .5), (L - .5, L + .5))]; w.box('paint', .5, L - .5, -.9, .5, y_ - .45, y_ + .75, '#2b2728', 'ftbk'); lab(w, 'opin', .6, .6 + (L - 1.2), .54, y_ - .3, y_ - .3 + (L - 1.2) * 100 / 760)
w = Wall(D(519, 1399), D(533, 1426)); w = w if w.n[0] < 0 else Wall(D(533, 1426), D(519, 1399)); w.box('paint', -.3, w.L + .3, -.2, .1, y0_ - 4.4, y_, '#17181b', 'fk')      # 내려간 끝 = 지하 1층 입구
def prism(m, w, P, o0, o1, col=None):                    # 벽면 좌표 (s, y) 다각형을 두께로 뽑는다
    V, T_ = earcut(Polygon(P)); Q = [tuple(v) for v in V]
    for o, up in ((o1, True), (o0, False)):
        for a, b, c in T_:
            if ((Q[b][0] - Q[a][0]) * (Q[c][1] - Q[a][1]) - (Q[b][1] - Q[a][1]) * (Q[c][0] - Q[a][0]) > 0) != up: b, c = c, b
            tri(m, *[w.P(Q[i][0], o, Q[i][1]) for i in (a, b, c)], [(Q[i][0] / 2, -Q[i][1] / 2) for i in (a, b, c)], col)
    A_ = Polygon(P).exterior.is_ccw; R_ = P if A_ else P[::-1]
    for a, b in zip(R_, R_[1:] + R_[:1]): quad(m, w.P(a[0], o1, a[1]), w.P(a[0], o0, a[1]), w.P(b[0], o0, b[1]), w.P(b[0], o1, b[1]), None, col)
# 201동 문주: 한쪽이 높게 꺾인 화강석 틀
w = Wall(D(247, 1192), D(204, 1229)); L = w.L; g_ = min(YG(*D(247, 1192)), YG(*D(204, 1229))) - .5; t_ = g_ + .5
prism('gran', w, [(-1.0, g_), (0, g_), (0, t_ + 3.3), (L * .26, t_ + 3.3), (L * .4, t_ + 3.95), (L, t_ + 3.95), (L, g_), (L + 1.7, g_), (L + 1.7, t_ + 4.75), (L * .38, t_ + 4.75), (L * .24, t_ + 4.05), (-1.0, t_ + 4.05)], -.9, .9)
def zebra(a, b, wd, n, dy=.035):                         # 횡단보도: a→b(px) 방향으로 흰 띠 n줄
    a, b = np.array(D(*a)), np.array(D(*b)); u = (b - a) / dist(a, b); v = np.array((-u[1], u[0])) * wd / 2; st = dist(a, b) / n
    for i in range(n):
        p, q = a + u * st * i, a + u * st * (i + .5); K_ = [p - v, q - v, q + v, p + v]; K_ = K_ if (K_[1][0] - K_[0][0]) * (K_[2][1] - K_[0][1]) - (K_[1][1] - K_[0][1]) * (K_[2][0] - K_[0][0]) < 0 else K_[::-1]; quad('paint', *[V3(k, YG(*k) + dy) for k in K_], None, '#f1f2ee')
zebra((186, 1207), (229, 1170), 4.5, 7); zebra((352, 1392), (384, 1364), 4.2, 6)
for (a, b) in (((228, 1212), (290, 1290)), ((290, 1290), (366, 1386))): bar('paint', V3(D(*a), YG(*D(*a)) + .0), V3(D(*b), YG(*D(*b)) + .0), .09, '#e2b52c')
# 울타리: 주차장·골목 쪽 검은 철책과 산울타리, 공원 쪽 산울타리와 난간
HGC = ['#4f6f35', '#5a7a3c', '#466430']
def hedge(P, r=.62): [bush(p[0], p[1], r, R0.choice(HGC)) for p in P]
def side(R, o, s0, s1, st=3.0): return [p for p in along(shapely.ops.substring(R.line, s0, s1).parallel_offset(o, 'left'), st)]
def edge(R, sg, s0, s1, blk, no=None):                   # 길 R을 따라 부지 안쪽으로 난간 + 산울타리
    for off, kind in ((R.w / 2 + R.sw + (1.3 if blk == 'p' else .9), 0), (R.w / 2 + R.sw + (.75 if blk == 'p' else 2.3), 1)):
        P = side(R, off * sg, s0, s1, 3.0 if kind == 0 else 1.9); run = []
        for p in P + [None]:
            if p is not None and BLK[blk].contains(Point(p)) and not (no is not None and no.contains(Point(p))): run.append(p); continue
            if len(run) > 1:                             # 부지가 길보다 낮으면 옹벽 윗면(길 높이)에 세운다
                hh = [max(float(gha(*q)[0]), float(outer(*q)[0]) + .66) for q in run]
                if kind == 0: fence(run, 'bfence', 1.15, None, hh)
                else: [blob(X(q[0]), Y(v) + .3, Z(q[1]), .72, .5, .72, R0.choice(HGC)) for q, v in zip(run, hh)]
            run = []
_L = KR.line; _sg = 1 if BLK['s'].contains(Point(side(KR, 12, _L.length * .4, _L.length * .6)[1])) else -1
edge(KR, _sg, 6, _L.length, 's', STAIR.buffer(3)); edge(KR, -_sg, 0, _L.length, 'p', PKS.buffer(3.4)); edge(LR, -_sg, 0, LR.L * .45, 'p')
_G2 = RD['다산로36길']; _sg2 = 1 if BLK['s'].contains(Point(side(_G2, 12, _G2.L * .4, _G2.L * .6)[1])) else -1; edge(_G2, _sg2, 4, _G2.L - 3, 's', G_((140, 1170), (225, 1120), (270, 1200), (214, 1250)).union(G_((250, 1130), (310, 1070), (384, 1138), (330, 1170))))
# 큰 계단: 은색 난간 넷, 옆 콘크리트 벽
for o, m in ((-4.9, 1), (-1.6, 0), (1.6, 0), (4.9, 1)):
    v = np.array((-STU[1], STU[0])) * o; h0, h1 = Y(float(LR.h(*STA)) + .45), Y(float(uh(*STB))); a, b = STA + v, STB + v
    for k in (.95, .6): bar('paint', V3(a, h0 + k), V3(b, h1 + k), .06, '#c3c8cc')
    for e in np.linspace(0, 1, 6): p = a + (b - a) * e; y = h0 + (h1 - h0) * e; bar('paint', V3(p, y - .1), V3(p, y + 1.0), .07, '#c3c8cc')
# 앞길 주차 칸과 차
for i, s in enumerate(np.arange(0, UR.L, 3.9)):
    p = UR.line.interpolate(s); r = UR.line.interpolate(min(UR.L, s + .5)); u = np.array((r.x - p.x, r.y - p.y))
    if np.hypot(*u) < .1: continue
    u /= np.hypot(*u); n = np.array((-u[1], u[0])); p = np.array((p.x, p.y)); n = n if UL.contains(Point(p + n * 10)) else -n; a, b = p + n * (UR.w / 2 + UR.sw + .4), p + n * (UR.w / 2 + UR.sw + 7)
    if not UL.contains(LineString([a, b])): continue
    bar('paint', V3(a, YG(*a) + .01), V3(b, YG(*b) + .01), .09, '#f1f2ee'); c = p + n * (UR.w / 2 + UR.sw + 3.7) + u * 1.95
    if UL.contains(Point(c).buffer(2)) and not BX(745, 775, 1300, 1560).contains(Point(c)) and R0.random() < .42: car(*c, atan2(n[1], n[0]))
# 학원 건물(노란 모서리 3층)
_f = Fr(*D(703, 1377), 0); y_ = Y(YAC); h_ = 22.3 / S / 2; box3('paint', _f, -h_, h_, -h_, h_, y_ - 2.5, y_ + 10.2, '#ece7dc', 'nsew'); box3('paint', _f, -h_ - .15, h_ + .15, -h_ - .15, h_ + .15, y_ + 10.2, y_ + 10.8, '#6b4a3c', 'nsewt')
for a in (-1, 1):
    for b in (-1, 1): box3('paint', _f, *sorted((a * (h_ + .12), a * (h_ - 1.2))), *sorted((b * (h_ + .12), b * (h_ - 1.2))), y_ - 2.4, y_ + 10.25, '#e8b93a', 'nsew')
for a, b, n_ in (((-h_, h_), (h_, h_), 0), ((h_, h_), (h_, -h_), 0), ((h_, -h_), (-h_, -h_), 0), ((-h_, -h_), (-h_, h_), 0)):
    p, q = _f(*a, 0), _f(*b, 0); w = Wall((p[0] * S + OX, p[2] * S + OZ), (q[0] * S + OX, q[2] * S + OZ)); [w.pic('shopw', 1.8, w.L - 1.8, .07, y_ + z, y_ + z + 1.6, 3) for z in (.9, 4.2, 7.5)]
# 공원 놀이터
slide(*D(330, 1615), .5); swing(*D(312, 1658), .2); pavil(120, 1560); bench(205, 1520, .3); bench(175, 1610, 1.2)
# ── 나무: 큰길 쪽 소나무, 마당 활엽수, 옹벽 앞 화단 ──
av = unary_union([foot(k, 'base').buffer(4.2) for k in BB] + [r[1].buffer(1.5) for r in REG if r[0] in ('stair', 'path', 'play', 'court', 'front', 'walk', 'nook', 'pw', 'drive', 'land', 'cfront', 'lot', 'ramp')] + [UL.buffer(2), UPW, STAIR.buffer(3), ACA.buffer(4), G_(*SOL).buffer(3)] + [ELV.buffer(4), SHL.buffer(2.6), L_(*CWL).buffer(3)]); T = []
def plant(poly_, n, kinds, gap, s=(.8, 1.1), y=None):
    b = poly_.bounds; k = 0; poly_ = poly_.difference(av); shapely.prepare(poly_)
    if poly_.is_empty: return
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly_, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
I = SITE.buffer(-2.6); K_ = ['round', 'round', 'round', 'pine', 'pine', 'ginkgo']
plant(LOW.buffer(-2.4), 34, ['pine', 'pine', 'round'], 9, (.75, 1.0)); plant(I.intersection(BX(290, 640, 800, 1010)), 12, ['round', 'pine'], 9, (.7, .95)); plant(unary_union(ISL).buffer(-1.5), 14, K_, 8, (.7, .95)); plant(DECK.buffer(-3), 14, K_, 9, (.65, .9)); plant(TERR.buffer(-3.5), 18, ['pine', 'pine', 'round'], 9, (.8, 1.05)); plant(I.intersection(BX(560, 1720, 1210, 1420)), 60, ['pine', 'round', 'round', 'ginkgo'], 9, (.8, 1.1)); plant(I.intersection(BX(1500, 1720, 940, 1120)), 14, ['pine', 'pine', 'round'], 8, (.8, 1.05)); plant(I, 70, K_, 11, (.7, 1.0))
plant(I.intersection(BX(120, 640, 1080, 1520)), 46, ['pine', 'round', 'round', 'pine'], 8, (.7, 1.0)); plant(BLK['s'].buffer(-3).intersection(BX(560, 1700, 1230, 1520)), 95, ['round', 'pine', 'round', 'pine', 'round'], 9, (.85, 1.2)); plant(BLK['p'].buffer(-3), 22, ['pine', 'pine', 'round'], 9, (.8, 1.1))      # 201동 둘레, 남쪽 숲, 공원
b0 = SITE.bounds
for i in range(150):
    p = (R0.uniform(*b0[::2]), R0.uniform(*b0[1::2]))
    if shapely.contains_xy(I.difference(av), *p): [bush(p[0] + R0.uniform(-2.2, 2.2), p[1] + R0.uniform(-2.2, 2.2), R0.uniform(.5, .8), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#c9647f' if i % 4 == 0 else '#5f8a3c'])) for _ in range(3)]
for px, py in ((1100, 940), (1400, 940), (1100, 1095), (1395, 1112), (1240, 1160), (1000, 742), (1220, 770), (1440, 720), (1690, 545), (1690, 420), (1720, 185), (760, 895), (850, 1010), (620, 960), (1200, 1376), (1000, 1326), (1590, 1290), (1720, 1010), (1722, 780), (800, 1225), (350, 1180), (505, 1218), (262, 1290)): shapely.contains_xy(SITE, *D(px, py))  and lamp(*D(px, py))
save(os.path.join(OUTD, 'danji.glb'), 'Hyver'); G.clear()
exec(_ten[_ten.index('SLOT = {}'):].replace("'TenshillSigns'", "'HyverSigns'"))

# 텐즈힐 1단지 땅·상가·연결다리·근린상가·주차장 입구·조경 만들기 — python3 build.py 출력폴더
import sys, os
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_xi'))
from kit import *; import btex; from ground import _edN, _edE
_t, _c = btex.textures(); TX.update(_t); CELL.update(_c); MASK.update(('bfence', 'wire')); OUTD = sys.argv[1]
_src = open(os.path.join(HERE, '../make_byeoksan/build.py'), encoding='utf8').read()
_sign0 = sign; SQ = []; PART = ['']
def sign(k, p0, p1, y0, y1, off=.05):                   # 바꿀 수 있는 간판은 모아서 간판 GLB 하나로
    if k not in btex.SHOPC: return _sign0(k, p0, p1, y0, y1, off)
    d = np.array(p1) - np.array(p0); w = float(np.linalg.norm(d)); d = d / w; n = (-d[1], d[0]); SQ.append([k, float((p0[0] + p1[0]) / 2 + n[0] * off), float(y0), float((p0[1] + p1[1]) / 2 + n[1] * off), w, float(y1 - y0), float(n[0]), float(n[1]), PART[0]])
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
def ys(P): return gha([p[0] for p in P], [p[1] for p in P])
NAT = unary_union([L_((1175, 535), (1620, 665)).buffer(16), L_((1620, 690), (1890, 745)).buffer(18), L_((1890, 745), (1888, 1440)).buffer(16), L_((1012, 690), (1040, 1165)).buffer(1), L_((1555, 700), (1530, 815)).buffer(14)]); NATW = NAT.union(L_((1175, 535), (1596, 652)).buffer(24))
_g = _src[_src.index('def ground():'):_src.index('def apron():')]; _g = _g[:_g.index("    vb = ")] + _g[_g.index("    for n, g, f, m in REG:"):]
_g = _g.replace("flat = n in ('lot', 'walk', 'lawn', 'slab', 'pave', 'play', 'tennis')", "flat = n in ('walk', 'lawn', 'court', 'stair', 'play', 'sand', 'pod', 'base', 'sunk', 'deckend')").replace("mt == 'pstone'", "mt != 'curb'").replace("'pstone' if ea[i] - ha[i] > 1.2", "wm(p) if ea[i] - ha[i] > 1.2").replace("else 'vblock' if vb.contains(Point(p)) else 'pstone'", "else wm(p)")
wm = lambda p: 'nstone' if NATW.contains(Point(p)) else 'gran'
exec(_g); exec(_src[_src.index('def along('):_src.index('def rims():')]); exec(_src[_src.index('def strip('):_src.index('def flyover():')])
def rims():                                              # 둘레 난간: 밖이 1.6 넘게 낮거나 높은 자리
    for g in geoms(SITE):
        E_ = LineString(g.exterior.coords); P = np.array(along(LineString(max(geoms(g.buffer(-.9)), key=lambda t: t.area).exterior.coords), 4)); h = ys(P); q = [E_.interpolate(E_.project(Point(p))) for p in P]; o = np.array([(2 * c.x - p[0], 2 * c.y - p[1]) for c, p in zip(q, P)]); oh = outer(*(P + (o - P) * 1.6).T) + .45; low = (h - oh > 1.6) & ~shapely.intersects_xy(SKIPR, *P.T); i = 0
        while i < len(P) - 1:
            if low[i] and low[i + 1]:
                j = i
                while j < len(P) - 1 and low[j + 1]: j += 1
                fence([tuple(p) for p in P[i:j + 1]], 'bfence', 1.2, None, h[i:j + 1]); i = j
            i += 1
SKIPR = unary_union([MALLG.buffer(8), DKG.buffer(1), *[g.buffer(3) for g in PODG.values()], P116.buffer(1.5), PSCH.buffer(1), PCH.buffer(1)])
ground(); rims(); BNK = unary_union([r[1] for r in REG if r[0] == 'bank']).buffer(-1.2); shapely.prepare(BNK)
# ── 벽 자리표: s = 바깥에서 보아 왼→오른(m), o = 바깥쪽(m), y = 높이(모델 m) ──
class Wall:
    def __init__(w, p, r): w.a, b = np.array((X(p[0]), Z(p[1]))), np.array((X(r[0]), Z(r[1]))); w.L = float(np.hypot(*(b - w.a))); w.u = (b - w.a) / w.L; w.n = np.array((-w.u[1], w.u[0]))
    def P(w, s, o, y): q = w.a + w.u * s + w.n * o; return (float(q[0]), float(y), float(q[1]))
    def face(w, m, s0, s1, o, y0, y1, uv=None, col=None): t = TX.get(m, (0, (1, 1)))[1]; quad(m, w.P(s0, o, y0), w.P(s1, o, y0), w.P(s1, o, y1), w.P(s0, o, y1), uv or ((s0 / t[0], -y0 / t[1]), (s1 / t[0], -y0 / t[1]), (s1 / t[0], -y1 / t[1]), (s0 / t[0], -y1 / t[1])), col)
    def pic(w, m, s0, s1, o, y0, y1, n=1): quad(m, w.P(s0, o, y0), w.P(s1, o, y0), w.P(s1, o, y1), w.P(s0, o, y1), ((0, 1), (n, 1), (n, 0), (0, 0)))
    def back(w, m, s0, s1, o, y0, y1, col=None): quad(m, w.P(s1, o, y0), w.P(s0, o, y0), w.P(s0, o, y1), w.P(s1, o, y1), None, col)
    def top(w, m, s0, s1, o0, o1, y, col=None): quad(m, w.P(s0, o1, y), w.P(s1, o1, y), w.P(s1, o0, y), w.P(s0, o0, y), None, col)
    def bot(w, m, s0, s1, o0, o1, y, col=None): quad(m, w.P(s0, o0, y), w.P(s1, o0, y), w.P(s1, o1, y), w.P(s0, o1, y), None, col)
    def rt(w, m, s, o0, o1, y0, y1, col=None): quad(m, w.P(s, o1, y0), w.P(s, o0, y0), w.P(s, o0, y1), w.P(s, o1, y1), None, col)      # 오른쪽을 보는 면
    def lt(w, m, s, o0, o1, y0, y1, col=None): quad(m, w.P(s, o0, y0), w.P(s, o1, y0), w.P(s, o1, y1), w.P(s, o0, y1), None, col)
    def box(w, m, s0, s1, o0, o1, y0, y1, col=None, f='frltb'):
        if 'f' in f: w.face(m, s0, s1, o1, y0, y1, None, col)
        if 'r' in f: w.rt(m, s1, o0, o1, y0, y1, col)
        if 'l' in f: w.lt(m, s0, o0, o1, y0, y1, col)
        if 't' in f: w.top(m, s0, s1, o0, o1, y1, col)
        if 'b' in f: w.bot(m, s0, s1, o0, o1, y0, col)
        if 'k' in f: w.back(m, s0, s1, o0, y0, y1, col)
    def sg(w, k, s0, s1, o, y0, y1, fit=True):           # 네모 안에 비율대로
        v = btex.b.SIGNS[k]; W_, H_ = s1 - s0, y1 - y0; r = v[0] / v[1]
        if fit: h = min(H_, W_ / r); b = h * r; c, m = (s0 + s1) / 2, (y0 + y1) / 2; s0, s1, y0, y1 = c - b / 2, c + b / 2, m - h / 2, m + h / 2
        a, b = w.P(s0, o, 0), w.P(s1, o, 0); sign(k, (a[0], a[2]), (b[0], b[2]), y0, y1, 0)
def recess(w, s0, s1, d, y0, y1, m='gran', floor='conc'): w.rt(m, s0, -d, 0, y0, y1); w.lt(m, s1, -d, 0, y0, y1); w.top(floor, s0, s1, -d, 0, y0); w.bot('paint', s0, s1, -d, 0, y1, '#4a4644')
# ── 상가 밑동(118~121동 아래): 1층 가게 + 루버 간판띠 + 2층 열린 복도 ──
def bay(w, s0, s1, y, kind, k1, k2, i):
    c0, c1 = s0 + .48, s1 - .48
    if kind == 'blank': w.face('gran', c0, c1, 0, y - .6, y + 10.6); w.box('louv2', c0 + .4, c0 + 1.6, -.02, .05, y + 3.4, y + 3.8, None, 'frltb'); k2 = None; return
    # 1층
    if kind == 'entry': w.face('grand', c0, c1, .06, y + 2.9, y + 4.9); w.sg(k1, c0 + .5, c1 - .5, .14, y + 3.35, y + 3.95); recess(w, c0, c1, 1.2, y, y + 2.9, 'grand'); w.pic('shop4', c0, c1, -1.2, y, y + 2.9)
    elif kind == 'arch':
        w.face('gran', c0, c1, 0, y + 2.9, y + 5.05); m = (c0 + c1) / 2
        for a, b in ((c0, m - .3), (m + .3, c1)): recess(w, a, b, 3, y, y + 2.9, 'gran', 'paver'); w.face('paint', a, b, -3, y, y + 2.9, None, '#24272a')
        w.face('gran', m - .3, m + .3, 0, y - .6, y + 2.9); k1 and w.sg(k1, c0 + .2, c1 - .2, .06, y + 3.6, y + 4.4)
    else:
        recess(w, c0, c1, .45, y, y + 3); w.pic('shutter' if kind == 'shut' else f'shop{i % 5}', c0, c1, -.45, y, y + 3); w.box('paint', c0, c1, -.45, .42, y + 3, y + 3.13, '#6d7472'); w.box('louv2', c0, c1, -.05, .1, y + 3.13, y + 4.25, None, 'frlt'); w.face('gran', c0, c1, 0, y + 4.25, y + 5.05)
        if k1: v = btex.b.SIGNS[k1]; (w.box('paint', *(lambda m, b: (m - b, m + b))((c0 + c1) / 2, min((c1 - c0) / 2, .53 * v[0] / v[1] * .99)), .1, .3, y + 3.2, y + 4.23, '#d5d5d0' if v[2][1] in 'cdef' else '#33373a') if v[2] else None); w.sg(k1, c0 - .1, c1 + .1, .32, y + 3.17, y + 4.26)
        if k1 == 'wel': w.sg('welw', c0 + .7, c1 - .3, -.4, y + .05, y + 1.35, False)
    w.face('gran', c0, c1, 0, y - .6, y)
    # 2층
    recess(w, c0, c1, 1.9, y + 4.7, y + 7.7); w.face('inner', c0, c1, -1.9, y + 4.7, y + 7.7); w.pic('winc', c0 + .6, c0 + 2.2, -1.85, y + 5.2, y + 7.2)
    if kind == 'entry' and not k2: pass
    if k2 and k2[:3] == 'sec': w.face('paint', c0, c1, -.12, y + 5.05, y + 7.7, None, '#c6c9cc'); w.sg(k2, c0, c1, .02, y + 5.05, y + 6.1, False); u = {'sec1': 'secw1', 'sec4': 'secw2', 'sec2': 'secw1', 'sec3': 'secw2'}[k2]; w.sg(u, c0 + .05, c1 - .05, -.06, y + 6.2, y + 7.65, False)
    elif k2: w.sg(k2, c0, c1, .03, y + 5.05, y + 6.12, False); w.back('paint', c0, c1, .0, y + 5.05, y + 6.1, '#6f1d1c')
    else: w.pic('signglass', c0, c1, .02, y + 5.05, y + 6.1, 2)
    w.box('paint', c0, c1, -.03, .06, y + 6.1, y + 6.17, '#d7dada'); w.box('louv2', c0, c1, -.05, .1, y + 7.7, y + 8.3, None, 'frltb'); w.face('gran', c0, c1, 0, y + 8.3, y + 10.6)
E_ = None
UNITS = {'121': [('shop', 'salad', E_), ('shop', 'whiaro', E_), ('shop', 'tile', E_), ('entry', 'h156', E_), ('blank', E_, E_), ('shop', 'aejung', E_), ('shop', 'krunchy', E_), ('shop', 'bon', E_)],
         '120': [('shop', 'eleph', 'sec1'), ('shop', 'white', 'sec2'), ('shop', 'soda', 'sec3'), ('shop', 'aloha', 'sec4'), ('shut', E_, 'mp1'), ('shop', 'susu', 'mp2'), ('entry', 'h155', 'mp3'), ('blank', E_, E_), ('shop', 'yoa', 'mp1')],
         '119': [('shop', 'pureun', 'mw1'), ('shop', 'jang', 'mw2'), ('shop', 'ice', 'mw1'), ('shop', 'blow', 'mw2'), ('shop', 'shell', 'mw1'), ('shop', 'gold', 'mw2'), ('entry', 'h154', 'mw3'), ('blank', E_, E_), ('shop', 'milk', 'mw1'), ('shop', 'kei', 'mw2'), ('shop', 'wel', 'mw1')],
         '118': [('shop', 'ilil', 'good'), ('shut', E_, E_), ('entry', 'h153', E_), ('shop', 'ediya', 'soma'), ('shop', 'frank', 'soma'), ('shop', 'chef', 'read1'), ('shop', E_, 'read2'), ('shut', E_, E_), ('arch', 'yupo', E_)]}
TOPS = {'120': [('mpt', 4, 6)], '119': [('mwt', 4, 6)], '118': [('goodt', 0, 1), ('somat', 3, 5), ('readt', 5, 7)]}
for k, q in POD.items():
    PART[0] = {'121': '텐즈힐156 (121동)', '120': '텐즈힐155 (120동)', '119': '텐즈힐154 (119동)', '118': '텐즈힐153 (118동)'}[k]; Q = D_(*q); w = Wall(Q[0], Q[3]); y = Y(FL1[k]); U = UNITS[k]; n = len(U); bw = w.L / n; w.box('paint', -.35, w.L + .35, -.4, .5, y + 10.4, y + 10.65, '#8d8c8f')
    for i, (kind, k1, k2) in enumerate(U): bay(w, i * bw, (i + 1) * bw, y, kind, k1, k2, i + int(k))
    for i in range(n + 1): s = i * bw; w.box('grand', max(0, s - .5), min(w.L, s + .5), -.1, .24, y - .6, y + 8.3, None, 'frl'); w.box('gran', max(0, s - .5), min(w.L, s + .5), -.1, .16, y + 8.3, y + 10.4, None, 'frl'); 0 < i < n and i % 2 == 0 and (lambda p: cyl('paint', p[0], p[2], y, y + 10.4, .07, n=6, col='#a9acae', cap=False))(w.P(s + .62, .1, 0))
    for t, a, b in TOPS.get(k, []): w.sg(t, a * bw + .3, b * bw - .3, .3, y + 7.72, y + 8.45)
    for a, b in ((Q[2], Q[1]), (Q[1], Q[0]), (Q[3], Q[2])): v = Wall(a, b); v.face('gran', 0, v.L, 0, y - .6, y + 10.4); v.box('paint', 0, v.L, -.3, .35, y + 10.4, y + 10.65, '#8d8c8f')
    a = [V3(p, y + 10.6) for p in Q]; quad('conc', a[3], a[2], a[1], a[0]) 
PART[0] = '연결다리'
# ── 2층 연결다리: 화강석 위아래 들보 + 유리 난간 + 네모 기둥 ──
for k, q in BRG.items():
    Q = D_(*q); a_, b_ = k.split('-'); y0, y1 = Y(FL1[a_]), Y(FL1[b_]); w, v = Wall(Q[0], Q[3]), Wall(Q[2], Q[1]); L = w.L; n = 3 if L > 12 else 1
    def band(W_, h0, h1, m, o=0, ya=y0, yb=y1): t = TX[m][1]; quad(m, W_.P(0, o, ya + h0), W_.P(W_.L, o, yb + h0), W_.P(W_.L, o, yb + h1), W_.P(0, o, ya + h1), ((0, h1 / t[1]), (W_.L / t[0], h1 / t[1]), (W_.L / t[0], h0 / t[1]), (0, h0 / t[1])))
    for W_, ya, yb in ((w, y0, y1), (v, y1, y0)):
        for h0, h1 in ((3.75, 4.9), (7.5, 8.35)): band(W_, h0, h1, 'gran', .1, ya, yb); quad('gran', W_.P(W_.L, -.25, yb + h0), W_.P(0, -.25, ya + h0), W_.P(0, -.25, ya + h1), W_.P(W_.L, -.25, yb + h1)); quad('gran', W_.P(0, .1, ya + h1), W_.P(W_.L, .1, yb + h1), W_.P(W_.L, -.25, yb + h1), W_.P(0, -.25, ya + h1))
        for i in range(max(2, n * 2)): m = max(2, n * 2); s0, s1 = i * W_.L / m, (i + 1) * W_.L / m; f = lambda s: ya + (yb - ya) * s / W_.L; quad('signglass', W_.P(s0, 0, f(s0) + 4.9), W_.P(s1, 0, f(s1) + 4.9), W_.P(s1, 0, f(s1) + 6), W_.P(s0, 0, f(s0) + 6), ((0, 1), (1, 1), (1, 0), (0, 0))); bar('paint', W_.P(s0, 0, f(s0) + 6), W_.P(s1, 0, f(s1) + 6), .07, '#c9cccd'); bar('paint', W_.P(s1, 0, f(s1) + 4.9), W_.P(s1, 0, f(s1) + 7.5), .06, '#9ea2a4')
        for i in range(n + 1): s = min(max(i * W_.L / n, .4), W_.L - .4); h = f(s); p = W_.P(s, 0, 0); g = Y(gh(p[0] * S + OX, p[2] * S + OZ)); W_.box('gran', s - .38, s + .38, -.55, .2, g - .5, h + 8.3, None, 'frlk')
    c = [w.P(0, 0, 0), w.P(L, 0, 0), v.P(0, 0, 0), v.P(v.L, 0, 0)]; h4 = lambda h: [(c[0][0], y0 + h, c[0][2]), (c[1][0], y1 + h, c[1][2]), (c[2][0], y1 + h, c[2][2]), (c[3][0], y0 + h, c[3][2])]
    for h, up in ((4.75, 1), (3.8, 0), (8.3, 1), (7.55, 0)): q4 = h4(h); quad('conc', *(q4 if up else q4[::-1]))
# ── 근린상가(텐즈힐151, 5층): 남서쪽 모서리가 오목한 유리벽 ──
PART[0] = '텐즈힐151 상가'; y = Y(MF); FH = [0, 4.3, 7.9, 11.5, 15.1, 18.7]; HT = 20.0; M_ = D_(*MALL)
def mfloor(w, a, b, cols, first=None, tex=('wina', 'winb')):      # 화강석 벽 + 층마다 창 + 간판띠
    w.face('gran', a, b, 0, y - 1.2, y + .0); w.face('gran', a, b, 0, y + 4.1, y + HT)
    for c0, c1, t in cols:
        for f in (1, 2, 3, 4): w.pic(t, c0, c1, .04, y + FH[f] + 1.05, y + FH[f] + 2.75); w.box('paint', c0 - .05, c1 + .05, .0, .1, y + FH[f] + .97, y + FH[f] + 1.05, '#c9cccd')
ws = Wall(M_[3], M_[2]); L = ws.L; mfloor(ws, 0, L, [(1.6, 6.8, 'wina'), (9.4, L - 1.3, 'winb')])
for i in range(5): s0, s1 = [(.3, 5.3), (5.6, 10.0), (10.3, 16.0), (16.3, L - .3), (0, 0)][i]; i < 4 and (recess(ws, s0, s1, .4, y, y + 3.0), ws.pic(f'shop{(2, 0, 3, 1)[i]}', s0, s1, -.4, y, y + 3.0, 1 + (i > 1) * .5))
for s in (0, 5.3, 10.0, 16.0, L - .3): ws.box('grand', s, s + .3, 0, .12, y - 1.2, y + 3.1, None, 'frl')
ws.box('paint', 0, L, 0, .5, y + 3.0, y + 3.14, '#6d7472'); [ws.box('louv2', .3, L - .2, 0, .16, y + h, y + h + 1.05, None, 'frltb') for h in (3.14, FH[1] + 2.85, FH[2] + 2.85)]; ws.box('louv2', 1.6, 6.8, 0, .16, y + FH[3] + 2.85, y + FH[3] + 3.6, None, 'frltb')
for k, a, b in (('glass', .2, 5.4), ('meister', 5.6, 10.1), ('paris', 10.3, 16.1), ('gs25', 16.4, L - .3)): ws.sg(k, a, b, .3, y + 3.18, y + 4.15)
for k, a, b in (('dent', .3, 5.4), ('muem', 5.6, 10.2), ('det', 10.6, 15.2), ('phar', 15.3, L - .3)): ws.sg(k, a, b, .28, y + FH[1] + 2.95, y + FH[1] + 3.8)
for k, a, b in (('once', .3, 5.6), ('sol', 5.7, 10.2), ('music', 10.6, 15.2), ('kiddent', 15.4, L - .3)): ws.sg(k, a, b, .28, y + FH[2] + 2.95, y + FH[2] + 3.8)
ws.sg('dentw', 1.7, 6.7, .09, y + FH[1] + 1.12, y + FH[1] + 2.7, False); ws.sg('muemw', 1.7, 6.7, .09, y + FH[3] + 1.12, y + FH[3] + 2.7, False)
ws.box('paint', -.05, .85, .3, 1.2, y + 3.0, y + 4.0, '#e9ebec', 'frltbk'); ws.sg('glassb', 0, .8, 1.22, y + 3.05, y + 3.95)
we = Wall(M_[2], M_[1]); mfloor(we, 0, we.L, [(2, 7.2, 'wina'), (9.4, 14.6, 'wina'), (17, 21.6, 'wina')]); we.face('gran', 0, we.L, 0, y, y + 4.1); [(we.pic(f'shop{i}', s, s + 4.6, .05, y + .2, y + 3.0)) for i, s in enumerate((2, 9.6))]
wn = Wall(M_[1], M_[0]); mfloor(wn, 0, wn.L, [(3, 8.2, 'wina'), (12, 17.2, 'wina'), (22, 26.6, 'wina')]); wn.face('gran', 0, wn.L, 0, y, y + 4.1)
wq = Wall(M_[0], M_[8]); mfloor(wq, 0, wq.L, [(1.9, 5.7, 'wina')]); recess(wq, 1.9, 6.0, .3, y, y + 2.9); wq.pic('shop1', 1.9, 6.0, -.3, y, y + 2.9); wq.face('gran', 0, 1.9, 0, y, y + 4.1); wq.face('gran', 6.0, wq.L, 0, y, y + 4.1); wq.face('gran', 1.9, 6.0, 0, y + 2.9, y + 4.1); wq.sg('center', .1, wq.L - .05, .14, y + 3.1, y + 4.0); wq.sg('centerw', .25, 1.65, .08, y + .5, y + 2.6); wq.sg('piano', .4, 6.1, .12, y + FH[2] + 2.8, y + FH[2] + 3.55)
CV = [Wall(M_[i], M_[i + 1]) for i in range(8, 8)] or [Wall(a, b) for a, b in zip([M_[8], M_[7]][:0], [])]
arc = M_[3:9][::-1]; arc = [M_[8], M_[7], M_[6], M_[5], M_[4], M_[3]]      # 북서 → 남동(바깥에서 왼 → 오른)
SG = [Wall(a, b) for a, b in zip(arc, arc[1:])]; tot = sum(w.L for w in SG); s_ = 0
for i, w in enumerate(SG):
    edge = i in (0, len(SG) - 1); w.face('gran', 0, w.L, 0, y - 1.2, y + .05); w.pic('shop4' if i % 2 else 'shop0', 0, w.L, 0, y, y + 3.0); w.box('paint', 0, w.L, 0, .6, y + 3.0, y + 3.14, '#8c9295'); w.box('louv2', 0, w.L, 0, .14, y + 3.14, y + 4.2, None, 'frltb')
    for f in range(1, 5): w.pic('cwall', 0, w.L, .02, y + FH[f] - .1, y + FH[f + 1] - .1)
    w.face('lgran2', 0, w.L, .05, y + FH[5] - .1, y + HT + .3); w.top('lgran2', 0, w.L, -.4, .05, y + HT + .3); w.back('lgran2', 0, w.L, -.4, y + HT - .6, y + HT + .3)
    if edge: a, b = (0, .8) if i == 0 else (w.L - .8, w.L); w.box('gran', a, b, 0, .12, y - 1, y + HT + .2, None, 'frl')
print('곡면 칸', [round(w.L, 1) for w in SG], '남쪽', round(ws.L, 1), '동쪽', round(we.L, 1), '북쪽', round(wn.L, 1), '서쪽', round(wq.L, 1))
for i, k in enumerate(('khan', 'bright', 'medi', 'medi', 'yupo2')): i != 3 and SG[i].sg(k, .9 if i == 0 else .1, SG[i].L - (.1 if i < 4 else .9), .3, y + 3.2, y + 4.15)
SG[0].sg('hanw', .95, SG[0].L - .05, .1, y + FH[1] + .2, y + FH[1] + 1.5); SG[1].sg('leadin', .05, SG[1].L - .05, .1, y + FH[1] + .2, y + FH[1] + 1.9); SG[2].sg('leadt', .1, SG[2].L - .1, .3, y + FH[1] + 2.7, y + FH[1] + 3.4); SG[2].sg('vlab', .05, SG[2].L - .05, .1, y + FH[2] + .3, y + FH[2] + 2); SG[3].sg('smart', .1, SG[3].L - .1, .1, y + FH[2] + .2, y + FH[2] + 2.3); SG[3].sg('cham', .1, SG[3].L - .1, .1, y + FH[3] + .9, y + FH[3] + 2.1); SG[4].sg('cello', .3, SG[4].L - 1, .1, y + 1.2, y + 2.4); SG[4].sg('h151', SG[4].L - 1.0, SG[4].L + .1, .5, y + FH[4] - 2.4, y + HT - .4)
_mp = Polygon(M_); V_, T_ = earcut(_mp)
for a, b, c in T_:
    if (V_[b][0] - V_[a][0]) * (V_[c][1] - V_[a][1]) - (V_[b][1] - V_[a][1]) * (V_[c][0] - V_[a][0]) > 0: b, c = c, b
    tri('conc', *[V3(V_[i], y + HT - .5) for i in (a, b, c)], [(V_[i][0] / 12, V_[i][1] / 12) for i in (a, b, c)])
for w in (ws, we, wn, wq): w.box('lgran2', 0, w.L, -.3, .08, y + HT, y + HT + .3); w.back('lgran2', 0, w.L, -.3, y + HT - .6, y + HT + .3)
_f = Fr(*D(958, 1236), radians(-3)); box3('lgran2', _f, -4, 4, -3, 3, y + HT - .5, y + HT + 2.6); box3('paint', _f, 5.5, 8, -2, 0, y + HT - .5, y + HT + .9, '#b9bdbf'); box3('paint', _f, 5.5, 8, .6, 2.6, y + HT - .5, y + HT + .9, '#b9bdbf')
PART[0] = '365코너'; b_ = D(905, 1244); _w = Wall((b_[0] - 3.4, b_[1] - 3.6), (b_[0] + 2.6, b_[1] + 2.4)); g_ = YG(*b_); _w.box('paint', 0, _w.L, -2.2, 0, g_, g_ + 2.5, '#d9dcde', 'frltk'); _w.pic('shop4', .3, _w.L - .3, .03, g_ + .1, g_ + 2.0); _w.sg('mg365', .2, _w.L - .2, .06, g_ + 2.02, g_ + 2.48)
# ── 상가주차장 입구(118동과 상가 사이): 둥근 지붕 ──
def bx(m, p, r, d, y0, y1, col=None, faces='nsewtb'): a, b = np.array(p, float), np.array(r, float); f = Fr(*a, -atan2(b[1] - a[1], b[0] - a[0])); box3(m, f, 0, dist(a, b) / S, -d / S, 0, y0, y1, col, faces)
def portal(a, b, y0, h, d=6, lab=None, top=1.0, m='gran', wing=1.6):      # a→b(raw, 바깥에서 왼→오른): 굴 입구
    w = Wall(a, b); y = Y(y0); L = w.L; w.box(m, -wing, 0, -d, .25, y - .6, y + h + top, None, 'frlt'); w.box(m, L, L + wing, -d, .25, y - .6, y + h + top, None, 'frlt'); w.box(m, -wing, L + wing, -d, .3, y + h, y + h + top, None, 'frltb'); w.face('paint', 0, L, -d, y - .6, y + h, None, '#101112'); w.lt('paint', L, -d, 0, y - .6, y + h, '#26282a'); w.rt('paint', 0, -d, 0, y - .6, y + h, '#26282a'); w.box('paint', .1, L - .1, -.05, .35, y + h - .28, y + h, '#e5bb2c')
    q = [w.P(s, .4, 0) for s in (0, L)]; _sign0('height', *[(p[0], p[2]) for p in q], y + h - .27, y + h - .02, 0); lab and w_lab(w, lab, y + h, top); return w
def w_lab(w, k, y, top): v = btex.b.SIGNS[k]; h = min(top * .72, w.L * v[1] / v[0]); b = h * v[0] / v[1]; p, q = w.P(w.L / 2 - b / 2, .36, 0), w.P(w.L / 2 + b / 2, .36, 0); _sign0(k, (p[0], p[2]), (q[0], q[2]), y + (top - h) / 2, y + (top + h) / 2, 0)
_q = D_(*PARKR); yr = Y(RY)
def arch(P, z0, z1, h0, h1, n=8):                         # px 서→동을 따라 반원 지붕
    for (a, b) in zip(P, P[1:]):
        for i in range(n):
            t0, t1 = pi * i / n, pi * (i + 1) / n; f = lambda x, t: V3(D(x, z0 + (z1 - z0) * (1 - cos(t)) / 2), yr + h0 + h1 * sin(t)); c = '#7d8486' if i % 2 else '#8b9294'; quad('paint', f(a, t0), f(a, t1), f(b, t1), f(b, t0), None, c); quad('paint', f(a, t1), f(a, t0), f(b, t0), f(b, t1), None, '#4c5052')
arch(list(np.linspace(912, 992, 9)), 1172, 1199, 1.9, 2.0)
for z in (1172.6, 1198.6): v = Wall(D(998, z), D(908, z)); v.face('gran', 0, v.L, 0, yr - 4, yr + 1.95); v.back('gran', 0, v.L, -.3, yr - 4, yr + 1.95)
v = Wall(D(908, 1172), D(908, 1199)); v.face('gran', 0, v.L, 0, yr - 4, yr + 3.2); v = Wall(D(955, 1199), D(955, 1172)); v.face('paint', 0, v.L, 0, yr - 4.5, yr + 2.6, None, '#141516')
w = Wall(D(999, 1199), D(999, 1172)); w.box('gran', 0, w.L, -.5, .1, yr + 2.5, yr + 3.7, None, 'frltbk'); w_lab(w, 'parkin', yr + 2.5, 1.2); [w.box('gran', a, b, -.5, .1, yr - .5, yr + 2.5, None, 'frlk') for a, b in ((0, .8), (w.L - .8, w.L))]; q = [w.P(s, .15, 0) for s in (1.2, w.L - 1.2)]; _sign0('height', *[(p[0], p[2]) for p in q], yr + 2.2, yr + 2.48, 0)
# ── 녹지 다리(P4): 서쪽길 위를 건너는 화강석 다리 ──
yt = Y(TDK); dk = D_(*DKP); wn_, ws_ = Wall(dk[1], dk[0]), Wall(dk[3], dk[2])
for w, sd in ((wn_, 'N'), (ws_, 'S')):
    w.box('gran', 0, w.L, -.4, .15, yt - 1.9, yt + .55, None, 'frltk'); r = A1.w / 2 / S + .2
    for i in range(round(w.L / 2.4)): m = round(w.L / 2.4); w.pic('signglass', i * w.L / m, (i + 1) * w.L / m, 0, yt + .55, yt + 1.6)
    c = A1.line.interpolate(A1.line.project(Point(D(1067, 868 if sd == 'N' else 916)))); m = float((np.array((X(c.x), Z(c.y))) - w.a) @ w.u); w.box('paint', m - 4.8, m + 4.8, .15, .32, yt - 1.98, yt - 1.7, '#e5bb2c'); p, q = w.P(m - 3.8, .2, 0), w.P(m + 3.8, .2, 0); _sign0('p4', (p[0], p[2]), (q[0], q[2]), yt - 1.45, yt + .05, 0)
    for s0, s1 in ((0, m - 5.6), (m + 5.6, w.L)): s1 > s0 and w.box('gran', s0, s1, -1.2, .12, Y(-40.5), yt - 1.9, None, 'frl')
a = [V3(p, yt - .02) for p in dk]; quad('grass', a[3], a[2], a[1], a[0]); b = [V3(p, yt - 1.9) for p in dk]; quad('conc', *b)
for px in (1044, 1088): v = Wall(D(px, 914), D(px, 870)) if px == 1088 else Wall(D(px, 870), D(px, 914)); v.face('gran', 0, v.L, 0, Y(-41), yt - 1.8)
wv = Wall(D(1036, 915), D(1036, 867)); [blob(*V3(D(x, y_), yt + .4), 1.1, .7, 1.1, R0.choice(['#5f8a3c', '#4f7a38'])) for x, y_ in ((1050, 874), (1062, 875), (1074, 876), (1086, 877), (1048, 909), (1062, 910), (1076, 911), (1086, 912))]
# ── 101동 뒤 지하주차장 입구(P1): 동쪽에서 들어간다 ──
portal(D(1822, 1452), D(1822, 1430), -38.6, 3.0, 5, 'p1', 1.0)
# ── 땅에 묻힌 피트니스센터 마당 ──
w = Wall(D(1641, 960), D(1643, 908)); yf = Y(TS); w.box('grand', -3, w.L + .5, -1.5, .3, yf - .2, yf + 4.0, None, 'frlt'); w.pic('fitg', 1.4, w.L - 1.4, .36, yf + .1, yf + 2.7, 3); w.box('louv2', 1, w.L - 1, .3, .42, yf + 2.75, yf + 3.6); w_lab(w, 'fit', yf + 2.72, 1.0)
c = SUNK.buffer(-5).intersection(BX(1664, 1700, 900, 965)); [tri('water', *[V3(V[i], yf + .06) for i in t], [(V[i][0] / 5, V[i][1] / 5) for i in t]) for V, T in [earcut(geoms(c)[0])] for t in [(a, b, d) if (V[b][0] - V[a][0]) * (V[d][1] - V[a][1]) - (V[b][1] - V[a][1]) * (V[d][0] - V[a][0]) < 0 else (a, d, b) for a, b, d in T]]
fence(along(LineString(SUNK.buffer(1.1, join_style=2).exterior.coords).difference(L_((1684, 990), (1694, 1012)).buffer(9)), 4) if LineString(SUNK.buffer(1.1, join_style=2).exterior.coords).difference(L_((1684, 990), (1694, 1012)).buffer(9)).geom_type == 'LineString' else along(max(LineString(SUNK.buffer(1.1, join_style=2).exterior.coords).difference(L_((1684, 990), (1694, 1012)).buffer(9)).geoms, key=lambda t: t.length), 4), 'bfence', 1.2, None)
def srail(a, b, w, h0, h1, m='bfence'):                  # 계단 손잡이
    a, b = np.array(D(*a)), np.array(D(*b)); u = (b - a) / dist(a, b); v = np.array((-u[1], u[0])); k = max(2, round(dist(a, b) / 3))
    for s in (-1, 1): P = [tuple(a + (b - a) * i / k + v * s * w / 2) for i in range(k + 1)]; fence(P, m, 1.0, None, [h0 + (h1 - h0) * i / k for i in range(k + 1)])
srail((1688, 975), (1688, 1008), 5.4, TS, ho(1696, 1008)); srail((1236, 1316), (1252, 1320), 7, SW, ho(1254, 1330))
# ── 코트·놀이터·시설물 ──
def loop(P, y, col='#f1f2ee', t=.07): [bar('paint', V3(P[i], y), V3(P[(i + 1) % len(P)], y), t, col) for i in range(len(P))]
for k, (g, h) in TEN.items():
    q = list(g.exterior.coords)[:4]; c = np.mean(q, axis=0); y = Y(h) + .03; loop([tuple(c + (np.array(p) - c) * .8) for p in q], y); a, b = [(np.array(q[i]) + np.array(q[i + 1])) / 2 for i in (0, 2)]; bar('paint', V3(c + (a - c) * .8, y), V3(c + (b - c) * .8, y), .07, '#f1f2ee'); fence(along(LineString([*q, q[0]]), 5), 'wire', 3.2, '#3f6a50', None, .09)
slide(*D(1052, 722), .3); slide(*D(1284, 822), .5); swing(*D(1272, 860), .4); slide(*D(1596, 1032), -.3); swing(*D(1616, 1020), .6); slide(*D(1484, 1248), .2); swing(*D(1492, 1262), .2); slide(*D(1595, 1296), 1.4)
def pavil(px, py):
    c = D(px, py); f = Fr(*c); y = YG(*c); [cyl('paint', *f(a, b, 0)[::2], y - .2, y + 2.6, .11, n=6, col='#5a4436', cap=False) for a in (-1.8, 1.8) for b in (-1.8, 1.8)]; T_ = f(0, 0, y + 3.7); Q = [f(a, b, y + 2.55) for a, b in ((-2.6, 2.6), (2.6, 2.6), (2.6, -2.6), (-2.6, -2.6))]
    for i in range(4): tri('paint', Q[i], Q[(i + 1) % 4], T_, ((0, 0),) * 3, '#6a4c3b'); tri('paint', Q[(i + 1) % 4], Q[i], T_, ((0, 0),) * 3, '#54392c')
    box3('wood', f, -1.3, 1.3, -.4, .4, y + .35, y + .45, None, 'nsewtb')
pavil(1572, 962); pavil(1420, 940); pavil(1262, 700); pavil(1760, 1158); pavil(1480, 1200)
def bench(px, py, a=0): f = Fr(*D(px, py), a); y = YG(*D(px, py)); box3('wood', f, -.9, .9, -.22, .22, y + .4, y + .47, None, 'nsewtb'); box3('wood', f, -.9, .9, .2, .25, y + .55, y + .9, None, 'nsewtb'); [box3('paint', f, s - .04, s + .04, -.2, .25, y, y + .85, '#2b2c2d', 'nsew') for s in (-.75, .75)]
def snap(px, py, m):                                     # 길에 걸치지 않게 블록 안쪽으로
    p = Point(D(px, py)); g = SITE.buffer(-m).difference(unary_union([r[1].buffer(1.5) for r in REG if r[0] in ('drive', 'path', 'play', 'court', 'gym', 'sunk', 'deckend', 'stair')] + [foot(k, 'base').buffer(3.5) for k in PL if k not in ('정문', '후문')] + [PLOT])); q = g.boundary.interpolate(g.boundary.project(p)) if not g.contains(p) else p; return (q.x, q.y)
PLOT = unary_union(list(PODG.values())).buffer(8)
def recyc(px, py, ang=0):                                # 재활용장
    c_ = snap(px, py, 5); f = Fr(*c_, ang); y = YG(*c_); [cyl('paint', *f(a, b, 0)[::2], y - .3, y + 2.6, .08, n=6, col='#3a3c3e', cap=False) for a in (-3.4, 0, 3.4) for b in (-1.4, 1.4)]; box3('paint', f, -3.8, 3.8, -1.8, 1.8, y + 2.6, y + 2.8, '#26282a', 'nsewtb'); [box3('paint', f, a, a + 1.0, -1.1, -.1, y, y + 1.15, c, 'nsewt') for a, c in ((-3.2, '#3f7ab0'), (-2.0, '#4f9a57'), (-.8, '#d9a92e'), (.5, '#b8483c'), (1.8, '#8d9396'))]; p, q = f(-2.4, 1.83, 0), f(2.4, 1.83, 0); _sign0('recyc', (p[0], p[2]), (q[0], q[2]), y + 1.75, y + 2.6, 0)
recyc(1022, 1012, pi / 2); recyc(1200, 706, -.3); recyc(1732, 1010, pi / 2); recyc(1728, 1200, pi / 2); recyc(1096, 850, pi / 2)
for px, py, a in ((1126, 696, 0), (1668, 858, 0), (1690, 1118, 0)): c_ = snap(px, py, 2.2); f = Fr(*c_, a); y = YG(*c_); [cyl('paint', *f(s, 0, 0)[::2], y - .2, y + 2.3, .05, n=5, col='#4a4d50', cap=False) for s in (-1, 1)]; p, q = f(-1.0, .06, 0), f(1.0, .06, 0); _sign0('board', (p[0], p[2]), (q[0], q[2]), y + .8, y + 2.15, 0); _sign0('board', (q[0], q[2]), (p[0], p[2]), y + .8, y + 2.15, .12)
q = RDD.interpolate(4); t = RDD.interpolate(8); u = np.array((t.x - q.x, t.y - q.y)) / 4; v = np.array((-u[1], u[0]))
for s in (-3.2, -1.1, 1.1, 3.2): p = np.array((q.x, q.y)) + v * s; g_ = YG(*p); cyl('paint', X(p[0]), Z(p[1]), g_ - .1, g_ + .8, .09, n=7, col='#e07a26'); cyl('paint', X(p[0]), Z(p[1]), g_ + .5, g_ + .62, .1, n=7, col='#f3f3ee')
w = Wall(D(1288, 1329), D(1330, 1340)); yq = Y(TSCH) ; w_lab(w, 'elem', yq + .6, 1.2)
for px, py, a in ((1130, 806, .2), (1760, 874, pi), (1868, 1360, pi / 2), (1120, 1007, pi)): car(*D(px, py), a)
# 상가 앞 화단: 관목 울타리·소나무·벤치
FR = L_((1003, 566), (966, 672), (960, 688), (924, 801), (908, 866), (901, 1016), (898, 1030), (897, 1180)); hb = [r[1] for r in REG if r[0] == 'bed']; HB = unary_union(hb).buffer(-.9); shapely.prepare(HB); av = unary_union([foot(k, 'base').buffer(4) for k in PL if k not in ('정문', '후문')] + [g.buffer(3) for g in PODG.values()] + [MALLG.buffer(3), PARKRG.buffer(2.5), DKG.buffer(2), *[Polygon(D_(*q)).buffer(4) for q in BRG.values()]] + [r[1].buffer(1.6) for r in REG if r[0] in ('drive', 'side', 'stair', 'path', 'play', 'court', 'sand', 'gym', 'front', 'shopw', 'sunk', 'walk')]); T = []
for off, st, r_ in ((10.6, 1.9, .62), (24, 2.2, .6)):
    for p in along(FR.parallel_offset(off, 'left'), st):
        if shapely.contains_xy(HB, *p): bush(*p, r_, R0.choice(['#5a6b3a', '#6a7040', '#4f6236', '#74603a']))
def plant(poly, n, kinds, gap, s=(.8, 1.1)):
    b = poly.bounds; k = 0; poly = poly.difference(av); shapely.prepare(poly)
    for _ in range(n * 40):
        if k >= n: break
        p = (R0.uniform(b[0], b[2]), R0.uniform(b[1], b[3]))
        if not shapely.contains_xy(poly, *p) or any(abs(p[0] - q[0]) < gap and dist(p, q) < gap for q in T): continue
        T.append(p); k += 1; tree(*p, R0.choice(kinds), R0.uniform(*s))
av0 = av; av = PARKRG; plant(unary_union(hb).buffer(-2), 30, ['pine', 'pine', 'pine', 'round'], 11, (.95, 1.3)); av = av0
for i in range(9): p = FR.parallel_offset(12, 'left').interpolate((i + .6) / 9.4, normalized=True); q = FR.interpolate(FR.project(p)); shapely.contains_xy(unary_union(hb), p.x, p.y) and (lambda f, y: (box3('wood', f, -.22, .22, -.9, .9, y + .4, y + .47, None, 'nsewtb'), box3('wood', f, -.28, -.22, -.9, .9, y + .5, y + .85, None, 'nsewtb'), [box3('paint', f, -.25, .2, s - .04, s + .04, y, y + .82, '#2b2c2d', 'nsew') for s in (-.75, .75)]))(Fr(p.x, p.y, -atan2(q.y - p.y, q.x - p.x)), YG(p.x, p.y))
for px, py, a in ((1452, 912, 0), (1440, 868, pi), (1602, 1066, 0), (1480, 1290, 0), (1240, 862, 1.2), (1580, 1070, 0), (1350, 1062, 0), (1420, 1088, 0)): bench(px, py, a)
I = SITE.buffer(-2.6); K_ = ['round', 'round', 'round', 'pine', 'pine', 'ginkgo', 'ginkgo', 'maple']
plant(I.intersection(NAT), 80, ['pine', 'round', 'pine', 'round', 'ginkgo'], 8, (.8, 1.05)); plant(I.intersection(BLK['c']).intersection(BX(1440, 1700, 1130, 1420)), 46, K_, 9, (.8, 1.1)); plant(I.intersection(BLK['c']).intersection(BX(1060, 1420, 860, 1100)), 46, K_, 9.5, (.8, 1.1)); plant(I, 240, K_, 9.5, (.7, 1.05))
for i in range(120):                                     # 철쭉·회양목 무더기
    p = (R0.uniform(*b0[::2]), R0.uniform(*b0[1::2]))
    if shapely.contains_xy(I.difference(av), *p): [bush(p[0] + R0.uniform(-2.4, 2.4), p[1] + R0.uniform(-2.4, 2.4), R0.uniform(.5, .8), R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#c9647f' if i % 4 == 0 else '#5f8a3c'])) for _ in range(3)]
for ed, n in ((_edN, 84), (_edE, 34)):                   # 자연석 위 덤불(24길·무학로 가)
    for i in range(n):
        p = ed.interpolate((i + R0.random()) / n, normalized=True); e = LineString(SITE_B); q = e.interpolate(e.project(p)); c = np.array(Point(D(1500, 1000)).coords[0]) - (q.x, q.y); c = np.array((q.x, q.y)) + c / np.hypot(*c) * R0.uniform(2.2, 9)
        shapely.contains_xy(BNK, *c) and bush(*c, R0.uniform(.7, 1.25), R0.choice(['#5f8a3c', '#4f7a38', '#6d9a43', '#557f3a']))
for (L, f), w in PATHS:
    for k in range(1, int(L.length // 34) + 1): p, q = L.interpolate(k * 34 - 12), L.interpolate(k * 34 - 11); n = np.array((-(q.y - p.y), q.x - p.x)); c = np.array((p.x, p.y)) + n * (w / 2 + 1.6); shapely.contains_xy(I, *c) and not av.buffer(-1.8).contains(Point(c)) and lamp(*c)
save(os.path.join(OUTD, 'danji.glb'), 'Tenshill1'); G.clear()
# ── 간판 모음 ──
SLOT = {}
for k, x, y, z, w, h, nx, nz, pt in SQ:
    tx, tz = nz * w / 2, -nx * w / 2; m, u0, v0, u1, v1 = CELL[k]; quad(m, (x - tx, y, z - tz), (x + tx, y, z + tz), (x + tx, y + h, z + tz), (x - tx, y + h, z - tz), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
    SLOT.setdefault(k, dict(name=btex.sname(k), shop=pt, cell=list(btex.SHOPC[k]), w=round(w, 2), h=round(h, 2), at=[]))['at'].append([round(v, 2) for v in (x, y + h / 2, z, nx, nz)])
save(os.path.join(OUTD, 'signs.glb'), 'TenshillSigns'); json.dump(SLOT, open(os.path.join(HERE, 'shop_slots.json'), 'w'), ensure_ascii=False); print('간판', len(SLOT), '안 쓴 간판', set(btex.SHOPC) - set(SLOT))

# 외벽 도구: 뚫린 창(문얼굴 깊이 있음), 실외기·방범창·배관·차양, 글자 윤곽을 세운 입체 글자
from base import *
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
RW = np.random.default_rng(23); pick = lambda L: L[int(RW.integers(len(L)))]
def win(w, k, a, b, y0, y1, o=0, i=None):                # 창 그림 한 칸
    L = btex.WIN[k]; x, y, W, H = L[int(RW.integers(len(L))) if i is None else i % len(L)]; u0, u1, v0, v1 = (x + .5) / btex.WP, (x + W - .5) / btex.WP, (y + .5) / btex.WH, (y + H - .5) / btex.WH; quad('win', w.P(a, o, y0), w.P(b, o, y0), w.P(b, o, y1), w.P(a, o, y1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
def shop(w, k, a, b, y0, y1, o=0):                       # 가게 안 그림(6m가 한 칸, 넓으면 이어 붙인다)
    x, y, W, H = btex.SHOP[k]; n = max(1, round((b - a) / 7.5)); d = (b - a) / n; f = min(1, max(.45, d / 5.2))
    for i in range(n): q = (1 - f) * W * ((i * .37 + a * .13) % 1); u0, u1, v0, v1 = (x + q + 1) / btex.SP, (x + q + W * f - 1) / btex.SP, (y + 1) / btex.SP, (y + H - 1) / btex.SP; quad('shop', w.P(a + i * d, o, y0), w.P(a + i * d + d, o, y0), w.P(a + i * d + d, o, y1), w.P(a + i * d, o, y1), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
def fill(w, k, a, b, y0, y1, o):
    if k is None: return
    if k in btex.WIN:
        W, H = btex.WIN[k][0][2:]; n = max(1, round((b - a) / (y1 - y0) / (W / H))); [win(w, k, a + (b - a) * i / n, a + (b - a) * (i + 1) / n, y0, y1, o) for i in range(n)]
    elif k in btex.SHOP: shop(w, k, a, b, y0, y1, o)
    else: w.face(k, a, b, y0, y1, o, v0=0)
def holes(w, m, a, b, y0, y1, H, rec=.16, o=0, rm=None, col=None, sill=None):      # 벽 [a,b]×[y0,y1]에서 H=[(s0,s1,y0,y1,창)]를 뚫는다
    ys = sorted({y0, y1, *[v for h in H for v in h[2:4] if y0 < v < y1]}); pend = {}
    def fl(k): s0, s1 = k; w.face(m, s0, s1, pend[k][0], pend[k][1], o, col=col, v0=0)
    for c, d in zip(ys, ys[1:]):
        cut = sorted((max(a, h[0]), min(b, h[1])) for h in H if h[2] < d - 1e-6 and h[3] > c + 1e-6); sp, x = [], a
        for p, q in cut: p > x + 1e-4 and sp.append((x, p)); x = max(x, q)
        b > x + 1e-4 and sp.append((x, b)); new = {}
        for k in sp: new[k] = (pend[k][0], d) if k in pend else (c, d)
        for k in pend:
            if k not in new: fl(k)
        pend = new
    for k in pend: fl(k)
    r = rm or m
    for p, q, c, d, *k in H:
        n = o - rec; A = lambda s, v, y: w.P(s, v, y); t = TX[r][1] if r in TX else (1, 1); uv = lambda l: ((0, 0), (rec / t[0], 0), (rec / t[0], l / t[1]), (0, l / t[1])); cc = col if r == m else None
        quad(r, A(p, o, c), A(p, n, c), A(p, n, d), A(p, o, d), uv(d - c), cc); quad(r, A(q, n, c), A(q, o, c), A(q, o, d), A(q, n, d), uv(d - c), cc); quad(r, A(p, o, c), A(q, o, c), A(q, n, c), A(p, n, c), uv(q - p), cc); quad(r, A(p, n, d), A(q, n, d), A(q, o, d), A(p, o, d), uv(q - p), cc)
        k and fill(w, k[0], p, q, c, d, n)
        if sill: w.box('paint', p - .06, q + .06, o, o + .07, c - .09, c, sill, 'frltb')
def grid(a, b, n, ww, y0, h, wy, wh, rows, k):          # 창 자리 표: n칸 × rows층
    d = (b - a) / n; return [(a + d * (i + .5) - ww / 2, a + d * (i + .5) + ww / 2, y0 + h * j + wy, y0 + h * j + wy + wh, k(i, j) if callable(k) else k) for j in range(rows) for i in range(n)]
def strut(m, a, b, w, h, col=None, f='lrtb'):           # 모델 좌표 두 점을 잇는 각재(기운 기둥도 된다)
    a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d = d / L; s = np.cross(d, (0, 1, 0)) if abs(d[1]) < .999 else np.array((1., 0, 0)); s /= np.linalg.norm(s); u = np.cross(s, d); s, u = s * w / 2, u * h / 2; t = TX[m][1] if m in TX else (1, 1); q = lambda k: ((0, k / t[1]), (L / t[0], k / t[1]), (L / t[0], 0), (0, 0))
    'r' in f and quad(m, a + s - u, b + s - u, b + s + u, a + s + u, q(h), col); 'l' in f and quad(m, b - s - u, a - s - u, a - s + u, b - s + u, q(h), col); 't' in f and quad(m, a + s + u, b + s + u, b - s + u, a - s + u, q(w), col); 'b' in f and quad(m, a - s - u, b - s - u, b + s - u, a + s - u, q(w), col); 'e' in f and (quad(m, a - s - u, a + s - u, a + s + u, a - s + u, None, col), quad(m, b + s - u, b - s - u, b - s + u, b + s + u, None, col))
def tube(a, b, r, c='#8c8f90', n=6):                    # 모델 좌표 두 점을 잇는 둥근 관
    a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); s = np.cross(d, (0, 1, 0)) if abs(d[1]) < .99 else np.array((1., 0, 0)); s /= np.linalg.norm(s); u = np.cross(s, d); R = [(s * cos(t) + u * sin(t)) * r for t in np.linspace(0, 2 * pi, n + 1)]
    for p, q in zip(R, R[1:]): quad('paint', a + p, b + p, b + q, a + q, None, c)
def ac(w, s, y, o=0, br=True, k=1.0):                    # 실외기
    a, b, h, d = s - .43 * k, s + .43 * k, .62 * k, .32; w.box('paint', a, b, o + .05, o + d, y, y + h, '#d6d4c8', 'rltb'); quad('ac', w.P(a, o + d, y), w.P(b, o + d, y), w.P(b, o + d, y + h), w.P(a, o + d, y + h))
    br and [strut('paint', w.P(x, o, y - .32), w.P(x, o + d + .05, y - .02), .035, .035, '#8d8f8d') for x in (a + .08, b - .08)]
def cage(w, a, b, y0, y1, o=0, d=.3):                    # 은색 방범창 상자
    f = lambda *q: quad('cage', *q[:4], ((0, .99), (q[4] / 1.3, .99), (q[4] / 1.3, .01), (0, .01))); A = w.P; f(A(a, o + d, y0), A(b, o + d, y0), A(b, o + d, y1), A(a, o + d, y1), b - a); f(A(a, o, y0), A(a, o + d, y0), A(a, o + d, y1), A(a, o, y1), d); f(A(b, o + d, y0), A(b, o, y0), A(b, o, y1), A(b, o + d, y1), d); w.box('paint', a - .03, b + .03, o, o + d + .03, y1, y1 + .04, '#c3c7c7', 'frltb')
def pipe(w, s, y0, y1, o=.1, r=.05, c='#a5a8a6'): cyl('paint', w.raw(s, o), y0, y1, r, r, 6, c, False)
def hp(w, a, b, y, o=.1, r=.035, c='#6d7172'): tube(w.P(a, o, y), w.P(b, o, y), r, c, 5)
def awn(w, a, b, y, d, h, c, c2=None):                   # 천막 차양(기운 천 + 앞 늘어뜨림, 줄무늬)
    n = max(1, round((b - a) / .6)) if c2 else 1
    for i in range(n):
        p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n; k = c2 if i % 2 else c; A = (w.P(p, d, y - h), w.P(q, d, y - h), w.P(q, .02, y), w.P(p, .02, y)); quad('paint', *A, None, k); quad('paint', A[1], A[0], A[3], A[2], None, k); B = (w.P(p, d, y - h - .22), w.P(q, d, y - h - .22), A[1], A[0]); quad('paint', *B, None, k); quad('paint', B[1], B[0], B[3], B[2], None, k)
    for s, e in ((a, 1), (b, -1)): q = (w.P(s, .02, y), w.P(s, .02, y - h), w.P(s, d, y - h)); tri('paint', *q, None, c); tri('paint', *q[::-1], None, c)
def sg(k, w, c, y, o=.1, mw=99, mh=99): W, H = btex.SG[k][3:5]; f = min(1, mw / W, mh / H); sign(k, w, c, y, o, W * f, H * f); return H * f
# ── 입체 글자 ── 글꼴 윤곽을 그대로 세운다
FC = {}
class _Pen(BasePen):
    def __init__(p, gs): super().__init__(gs); p.C = []; p.c = []
    def _moveTo(p, a): p.c = [a]
    def _lineTo(p, a): p.c.append(a)
    def _curveToOne(p, a, b, c): z = p.c[-1]; p.c += [tuple((1 - t) ** 3 * z[i] + 3 * (1 - t) ** 2 * t * a[i] + 3 * (1 - t) * t * t * b[i] + t ** 3 * c[i] for i in (0, 1)) for t in (.25, .5, .75, 1)]
    def _qCurveToOne(p, a, c): z = p.c[-1]; p.c += [tuple((1 - t) ** 2 * z[i] + 2 * (1 - t) * t * a[i] + t * t * c[i] for i in (0, 1)) for t in (.34, .67, 1)]
    def _closePath(p): len(p.c) > 2 and p.C.append(p.c); p.c = []
    _endPath = _closePath
def glyph(f, ch):
    path, idx = (f if isinstance(f, tuple) else (f, 0))
    if (path, idx) not in FC: t = TTFont(path, fontNumber=idx); FC[path, idx] = (t, t.getBestCmap(), t.getGlyphSet(), t['head'].unitsPerEm, {})
    t, cm, gs, em, mem = FC[path, idx]
    if ch not in mem:
        n = cm.get(ord(ch), cm.get(32)); p = _Pen(gs); gs[n].draw(p); g = Polygon()
        for c in sorted((Polygon(c).buffer(0) for c in p.C), key=lambda q: -q.area): g = g.difference(c) if g.contains(c.representative_point()) else g.union(c)
        mem[ch] = (shapely.affinity.scale(g.simplify(em * .006), 1 / em, 1 / em, origin=(0, 0)), gs[n].width / em)
    return mem[ch]
import shapely.affinity
def extr(w, g, x, y, o, d, c, f=None, back=False):       # 도형(폭·높이 m)을 벽 앞 o에서 두께 d로
    f = f or (lambda a, b: (x + a, y + b)); A = lambda p, v: w.P(f(*p)[0], v, f(*p)[1]); dk = '#%02x%02x%02x' % tuple(int(int(c[i:i + 2], 16) * .62) for i in (1, 3, 5))
    for q in geoms(g, 1e-5):
        V, T = earcut(q)
        for a, b, e in T:
            if (V[b][0] - V[a][0]) * (V[e][1] - V[a][1]) - (V[e][0] - V[a][0]) * (V[b][1] - V[a][1]) < 0: b, e = e, b
            tri('paint', A(V[a], o + d), A(V[b], o + d), A(V[e], o + d), None, c); back and tri('paint', A(V[a], o), A(V[e], o), A(V[b], o), None, dk)
        q = orient(q, 1)
        for r in [q.exterior, *q.interiors]:
            P_ = list(r.coords); [quad('paint', A(a, o), A(b, o), A(b, o + d), A(a, o + d), None, dk) for a, b in zip(P_, P_[1:])]
def letters(w, t, f, h, c, y, o, d, col, mw=None, sx=1, sp=0, back=False, arc=None):      # c = 가운데(m). h = 글자 크기(em, m). col = 색 또는 글자마다 색
    G_ = [glyph(f, ch) for ch in t]; W = sum(a for _, a in G_) * h * sx + sp * h * (len(t) - 1); k = min(1, mw / W) if mw else 1; h *= k; W *= k; x = -W / 2; n = 0
    for ch, (g, a) in zip(t, G_):
        cc = col if isinstance(col, str) else col[n % len(col)]; q = shapely.affinity.scale(g, h * sx, h, origin=(0, 0))
        if arc: R = arc; m = x + a * h * sx / 2; an = m / R; fn = lambda p, r, an=an, m=a * h * sx / 2: (c + (R + r) * sin(an) + (p - m) * cos(an), y + (R + r) * cos(an) - R - (p - m) * sin(an)); extr(w, q, 0, 0, o, d, cc, fn, back)
        else: extr(w, q, c + x, y, o, d, cc, None, back)
        x += a * h * sx + sp * h; n += 1
    return W
FN = {k: getattr(btex, k) for k in ('HAN', 'DO', 'JUA', 'GUGI', 'MYEONG', 'BRUSH', 'SONG', 'PAC', 'CINZ', 'ARCH', 'BK', 'BD') if hasattr(btex, k)}
# ── 1·2층 옆면 ── 칸마다 기둥, 물러난 가게, 간판, 2층 벽·창·실외기·배관
STY = dict(sewoon=dict(c='concW', f='brickO', wk='d2', foot=None, panel=True), cheong=dict(c='concW', f='brickO', wk='w2g', foot='#1f3f7a'), inhyeon=dict(c='mint', c2='beamC', f='brickD', wk='w2g', foot='#1b1b1c', shelf='mint'), jinyang=dict(c='concW', f='spray', wk='al4', foot=None, stripe=True))
def low(sty, s, z0, z1, u, kinds, sgs, rec=.7, top_y=DK, bay=6.0, skip=()):
    q = STY[sty]; n = max(1, round((z1 - z0) / S / bay)); zs = np.linspace(z0, z1, n + 1)
    if s > 0: zs = zs[::-1]                               # 바깥에서 보아 왼쪽부터
    for i, (a, b) in enumerate(zip(zs, zs[1:])):
        lo, hi = min(a, b), max(a, b); w = side(s, lo, hi, u); L = w.L; g = GY(s * u, (a + b) / 2); T = top_y((a + b) / 2) - .05; cw_ = .75; k = kinds[i % len(kinds)]; f1 = g + 4.05
        w.box(q['c'], -cw_ / 2, cw_ / 2, -.5, .12, g - .6, g + 3.6 if q.get('c2') else T, None, 'frl'); q.get('c2') and w.box(q['c2'], -cw_ / 2, cw_ / 2, -.5, .12, g + 3.6, T, None, 'frl')
        q['foot'] and w.box('paint', -cw_ / 2 - .01, cw_ / 2 + .01, -.5, .135, g - .6, g + (1.2 if sty == 'cheong' else .18), q['foot'], 'frl')
        if i == n - 1: w.box(q['c'], L - cw_ / 2, L + cw_ / 2, -.5, .12, g - .6, T, None, 'frl')
        # 1층
        A, B = cw_ / 2, L - cw_ / 2; w.face('concG', A, B, g - .6, g + .12, -rec + .02, v0=0); shop(w, k, A, B, g + .12, g + 2.95, -rec); w.box('paint', A, B, -rec, -rec + .12, g + .02, g + .32, '#55585a', 'ft')
        quad('paint', w.P(A, -rec, g + 2.95), w.P(B, -rec, g + 2.95), w.P(B, 0, g + 2.95), w.P(A, 0, g + 2.95), None, '#8f8a7e'); w.face('concG' if sty != 'inhyeon' else 'mint', A, B, g + 2.95, f1, 0, v0=0)
        sk = sgs[i % len(sgs)] if sgs else None; h = sg(sk, w, L / 2, g + 3.0, .16, B - A - .1, 1.05) if sk else 0
        if RW.random() < .45 and sty != 'jinyang': awn(w, A + .1, B - .1, g + 2.98, 1.0, .35, pick(['#3b6ea8', '#a8433a', '#4f7a5a', '#8a8d8c']), '#e6e4dc' if RW.random() < .4 else None)
        RW.random() < .5 and w.box('led', A + .8, A + 2.0, -.3, -.2, g + 2.84, g + 2.9, None, 'fb')
        if q.get('shelf'): w.box('mint', 0, L, 0, .8, f1, f1 + .12, None, 'fb', 'mint'); w.face('mint', 0, L, f1 + .12, f1 + .13); quad('mint', w.P(0, .8, f1 + .12), w.P(L, .8, f1 + .12), w.P(L, 0, f1 + .12), w.P(0, 0, f1 + .12))
        # 2층
        y0, yw = f1, f1 + 1.05; yh = min(T - .45, yw + 1.5); W2 = (B - A) / 2
        if sty == 'jinyang':
            holes(w, 'spray', A, B, y0, T, [(A + .35, B - .35, yw - .2, yh, 'al4')] if i % 3 != 1 else [(A + 1.6, B - 1.6, yw - .1, yh, 'dark')], .14); [w.box('concG', A, B, 0, .05, y, y + .09, None, 'ftb') for y in np.arange(y0 + .1, yw - .3, .22)]
        else: holes(w, q['f'], A, B, y0, T, [(A + .25, A + W2 - .2, yw, yh, q['wk']), (A + W2 + .2, B - .25, yw, yh, q['wk'])], .13, sill='#cfccc0')
        w.box(q.get('c2', q['c']), A, B, 0, .1, T - .4, T, None, 'fb')
        if q.get('panel') and i % 3 != 2:                  # 실외기 가리는 타공판이 비스듬히 줄선다
            m = int((B - A) / .85); [strut('perf', w.P(A + .5 + .85 * j, .55, y0 + .1), w.P(A + .5 + .85 * j, .55, T - .7), .7, .03) for j in range(m)]; [ac(w, A + .9 + 1.7 * j, y0 + .25, 0, False) for j in range(3)]; w.box('paint', A, B, .3, .62, y0, y0 + .08, '#7d8184', 'fltb')
        else:
            for j in range(int(RW.integers(1, 4))): ac(w, A + .7 + j * 1.35 + RW.random() * .3, f1 + .14 if q.get('shelf') else y0 + .25, .12 if q.get('shelf') else 0, not q.get('shelf'), 1)
        pipe(w, B - .1, g + .1, T, .16, .055, '#b9bab4'); i % 2 and pipe(w, A + .1, y0, T, .1, .03, '#3f4244'); hp(w, 0, L, T - .55, .2); hp(w, 0, L, T - .68, .16, .02, '#2d2f31')
        if i % 4 == 1: w.box('paint', -.25, .2, .12, .3, g + 1.3, g + 1.9, '#9ea3a3', 'frltb')

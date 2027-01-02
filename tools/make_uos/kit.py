# 모양 만들기 도구(make_lottetower/kit.py에서 옴): 재질마다 점·면을 모아 GLB 하나로 저장한다. 좌표 = 로컬 m(x 동, y 위, z 남)
import io, json, math, os, random, struct, glob
import numpy as np, shapely
from math import *
from PIL import Image, ImageDraw, ImageFilter
from shapely.geometry import Polygon, LineString, Point, MultiPolygon
from shapely.ops import unary_union
from scipy.ndimage import gaussian_filter
import mapbox_earcut as earcut
rq = random.Random(7); M_ = {}; TEX = {}; PROP = {}
A = lambda *v: np.array(v, float)
def hx(c):
    if not isinstance(c, str): return tuple(c)
    c = c.lstrip('#'); return tuple((lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)(int(c[i:i + 2], 16) / 255) for i in (0, 2, 4))
def vary(c, a=.06): k = rq.uniform(1 - a, 1 + a); return tuple(min(1, v * k) for v in hx(c))
def put(m, P, N, U, C, I):
    s = M_.setdefault(m, [[], [], [], [], [], 0]); P = np.asarray(P, np.float32); s[0].append(P); s[1].append(np.asarray(N, np.float32)); s[2].append(np.asarray(U, np.float32)); s[3].append(np.asarray(C, np.float32)); s[4].append(np.asarray(I, np.uint32).ravel() + s[5]); s[5] += len(P)
tsz = lambda m: TEX[m][1] if m in TEX else (1., 1.)
def quad(m, a, b, c, d, col='#ffffff', uv=None):           # 밖에서 보아 왼아래·오른아래·오른위·왼위
    a, b, c, d = [np.asarray(v, float) for v in (a, b, c, d)]; n = np.cross(c - a, d - b); l = np.linalg.norm(n)
    if l < 1e-9: return
    if uv is None: t = tsz(m); w, h = np.linalg.norm(b - a) / t[0], np.linalg.norm(c - b) / t[1]; uv = ((0, h), (w, h), (w, 0), (0, 0))
    C = [hx(v) for v in col] if isinstance(col, list) else (hx(col),) * 4
    put(m, (a, b, c, d), (n / l,) * 4, uv, C, (0, 1, 2, 0, 2, 3))
def quv(m, a, b, c, d, u0, u1, y0, y1, col='#ffffff'):      # 무늬 좌표를 m로 준다(u 오른쪽, y 위)
    t = tsz(m); quad(m, a, b, c, d, col, ((u0 / t[0], -y0 / t[1]), (u1 / t[0], -y0 / t[1]), (u1 / t[0], -y1 / t[1]), (u0 / t[0], -y1 / t[1])))
def tri(m, a, b, c, col='#ffffff', uv=None):
    a, b, c = [np.asarray(v, float) for v in (a, b, c)]; n = np.cross(b - a, c - a); l = np.linalg.norm(n)
    if l > 1e-9: put(m, (a, b, c), (n / l,) * 3, uv or ((0, 0), (1, 0), (.5, 1)), (hx(col),) * 3, (0, 1, 2))
def both(m, a, b, c, d, col='#ffffff', uv=None): quad(m, a, b, c, d, col, uv); quad(m, b, a, d, c, col, uv and (uv[1], uv[0], uv[3], uv[2]))
def sheet(m, G, uv, col='#ffffff', flip=False, smooth=True):  # G[i][j] 점 격자(i 오른쪽, j 위), uv[i][j]
    G = np.asarray(G, float); a, b, _ = G.shape; uv = np.asarray(uv, float)
    i, j = np.meshgrid(np.arange(a - 1), np.arange(b - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); p, q, r, s = i * b + j, (i + 1) * b + j, (i + 1) * b + j + 1, i * b + j + 1
    I = np.stack([p, q, r, p, r, s], 1) if not flip else np.stack([p, r, q, p, s, r], 1); I = I.reshape(-1, 3)
    c = np.broadcast_to(np.asarray(hx(col) if isinstance(col, (str, tuple)) else col, float), G.shape).reshape(-1, 3); Q = G.reshape(-1, 3); fn = np.cross(Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]])
    if smooth: n = np.zeros_like(Q); [np.add.at(n, I[:, k], fn) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12; put(m, Q, n, uv.reshape(-1, 2), c, I)
    else: n = fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12); k = I.ravel(); put(m, Q[k], np.repeat(n, 3, 0), uv.reshape(-1, 2)[k], c[k], np.arange(len(k)))
class Fr:                                                  # 자리표: (x, z), ang = 위에서 보아 시계 방향. a 오른쪽(동), b 앞(남)
    def __init__(s, x, z, ang=0, y=0): s.x, s.z, s.c, s.s, s.y = x, z, cos(ang), sin(ang), y
    def __call__(s, a, b, y=0): return A(s.x + a * s.c - b * s.s, s.y + y, s.z + a * s.s + b * s.c)
def box(m, f, a0, a1, b0, b1, y0, y1, col='#ffffff', faces='nsewt', mt=None, ct=None):
    p = f
    if 's' in faces: quad(m, p(a0, b1, y0), p(a1, b1, y0), p(a1, b1, y1), p(a0, b1, y1), col)
    if 'n' in faces: quad(m, p(a1, b0, y0), p(a0, b0, y0), p(a0, b0, y1), p(a1, b0, y1), col)
    if 'e' in faces: quad(m, p(a1, b1, y0), p(a1, b0, y0), p(a1, b0, y1), p(a1, b1, y1), col)
    if 'w' in faces: quad(m, p(a0, b0, y0), p(a0, b1, y0), p(a0, b1, y1), p(a0, b0, y1), col)
    if 't' in faces: quad(mt or m, p(a0, b1, y1), p(a1, b1, y1), p(a1, b0, y1), p(a0, b0, y1), ct or col)
    if 'b' in faces: quad(m, p(a0, b0, y0), p(a1, b0, y0), p(a1, b1, y0), p(a0, b1, y0), col)
W0 = Fr(0, 0)
def bar(a, b, w, col='#cccccc', m='paint', n=4, h=None):
    a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d)
    if l < 1e-6: return
    d /= l; r = np.cross(d, (0, 1, 0)); k = np.linalg.norm(r); r = A(1, 0, 0) if k < 1e-3 else r / k; v = np.cross(r, d); q = w / 2 * (1.4142 if n == 4 else 1); g = (h or w) / w
    R = [r * cos(pi / n + i * 2 * pi / n) * q + v * sin(pi / n + i * 2 * pi / n) * q * g for i in range(n)]
    for i in range(n): p, s = R[i], R[(i + 1) % n]; quad(m, a + s, a + p, b + p, b + s, col)
def cyl(x, z, y0, y1, r0, r1=None, n=10, col='#cccccc', m='paint', cap=True):
    r1 = r0 if r1 is None else r1; T = np.linspace(0, 2 * pi, n + 1); G = np.array([[(x + cos(t) * r0, y0, z - sin(t) * r0), (x + cos(t) * r1, y1, z - sin(t) * r1)] for t in T]); t_ = tsz(m); k = max(1, round(2 * pi * r0 / t_[0]))
    sheet(m, G, [[(i * k / n, -y0 / t_[1]), (i * k / n, -y1 / t_[1])] for i in range(n + 1)], col)
    if cap and r1 > .01: [tri(m, (x, y1, z), (x + cos(a) * r1, y1, z - sin(a) * r1), (x + cos(b) * r1, y1, z - sin(b) * r1), col) for a, b in zip(T, T[1:])]
def geoms(g, a=.05):
    if g is None or g.is_empty: return []
    return [q for q in (g.geoms if hasattr(g, 'geoms') else [g]) if q.geom_type == 'Polygon' and q.area > a]
def flat(m, g, y, col='#ffffff', up=True, seg=None, uvf=None):          # 다각형(로컬 m)을 눕힌다. y = 높이 또는 (x, z) → 높이
    t = tsz(m)
    for q in geoms(g):
        q = q.segmentize(seg) if seg else q
        if seg:
            T = np.array([list(v.exterior.coords)[:3] for v in shapely.constrained_delaunay_triangles(q).geoms])[:, :, :2]; V = T.reshape(-1, 2); I = np.arange(len(V)).reshape(-1, 3)
        else:
            R = [np.array(r.coords)[:-1, :2] for r in [q.exterior, *q.interiors]]; V = np.vstack(R); I = earcut.triangulate_float64(V, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3).astype(int)
        if not len(I): continue
        a, b, c = V[I[:, 0]], V[I[:, 1]], V[I[:, 2]]; s = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); I = np.where(((s < 0) == up)[:, None], I, I[:, ::-1])
        yy = np.array([y(*p) for p in V], float) if callable(y) else np.full(len(V), float(y)); P = np.c_[V[:, 0], yy, V[:, 1]]
        if callable(y): fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); N = np.zeros_like(P); [np.add.at(N, I[:, k], fn) for k in range(3)]; N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
        else: N = np.tile((0, 1 if up else -1, 0), (len(V), 1))
        U = np.array([uvf(*p) for p in V]) if uvf else V / t; put(m, P, N, U, np.tile(hx(col), (len(V), 1)), I)
ring = lambda g: list(shapely.geometry.polygon.orient(g, -1).exterior.coords)          # 밖에서 보아 왼→오른쪽으로 도는 순서(x 동, z 남이라 부호가 뒤집힌다)
def wall(m, a, b, y0, y1, col='#ffffff', u0=0): L = dist(a, b); quv(m, (a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), u0, u0 + L, y0, y1, col); return u0 + L   # a→b 밖에서 보아 왼→오른쪽
def walls(m, g, y0, y1, col='#ffffff', out=True):
    for q in geoms(g):
        q = shapely.geometry.polygon.orient(q, -1)
        for R in [q.exterior, *q.interiors]:
            P = [p[:2] for p in R.coords]; P = P if out else P[::-1]; u = 0
            for a, b in zip(P, P[1:]):
                if dist(a, b) < .01: continue
                f = (lambda p, v: v(*p) if callable(v) else v); L = dist(a, b); t = tsz(m); ya, yb, za, zb = f(a, y0), f(b, y0), f(a, y1), f(b, y1)
                quad(m, (a[0], ya, a[1]), (b[0], yb, b[1]), (b[0], zb, b[1]), (a[0], za, a[1]), col, ((u / t[0], -ya / t[1]), ((u + L) / t[0], -yb / t[1]), ((u + L) / t[0], -zb / t[1]), (u / t[0], -za / t[1]))); u += L
def prism(g, y0, y1, col='#ffffff', m='paint', top=None, ct=None, bot=False): walls(m, g, y0, y1, col); flat(top or m, g, y1, ct or col); bot and flat(m, g, y0, col, False)
# 꺾은선을 st m 간격으로 다시 찍는다
def resample(P, st=None, n=None): L = LineString(P); n = n or max(1, round(L.length / st)); return [L.interpolate(L.length * i / n).coords[0] for i in range(n + 1)]
def smoothline(P, k=3):
    q = np.array(P, float)
    for _ in range(k): a = q[:-1] * .75 + q[1:] * .25; b = q[:-1] * .25 + q[1:] * .75; q = np.vstack([q[:1], np.stack([a, b], 1).reshape(-1, 2)[1:-1], q[-1:]])
    return q
def smoothring(P, k=2):
    q = np.array(P, float); q = q[:-1] if np.allclose(q[0], q[-1]) else q
    for _ in range(k): r = np.roll(q, -1, 0); q = np.stack([q * .75 + r * .25, q * .25 + r * .75], 1).reshape(-1, 2)
    return q
# ── 입체 글자(글꼴 윤곽 → 다각형). 글꼴은 공개 글꼴(OFL) ──
from fontTools.ttLib import TTFont
from fontTools.pens.recordingPen import DecomposingRecordingPen
FD = os.environ.get('FONT_DIR', '/home/claude/nm/node_modules/@fontsource'); _F = {}
def font(k):
    if k not in _F: f = TTFont(f'{FD}/{k}', fontNumber=0) if not k.startswith('/') else TTFont(k, fontNumber=3 if k.endswith('.ttc') else 0); _F[k] = (f, f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm)
    return _F[k]
MB = 'montserrat/files/montserrat-latin-800-normal.woff2'; MS = 'montserrat/files/montserrat-latin-600-normal.woff2'; KR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def glyphs(s, k=MB, sp=0.):                                 # 글자 하나하나의 다각형(높이 1em)과 전체 폭
    f, gs, cm, em = font(k); x = 0; out = []
    for ch in s:
        g = gs[cm.get(ord(ch), cm.get(32))]; pen = DecomposingRecordingPen(gs); g.draw(pen); cs, cur = [], []
        for op, a in pen.value:
            if op == 'moveTo': cur = [a[0]]
            elif op == 'lineTo': cur.append(a[0])
            elif op == 'qCurveTo':
                p0 = cur[-1]; pts = list(a)
                for i in range(len(pts) - 1): c = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2); cur += [((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * c[0] + t * t * e[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * c[1] + t * t * e[1]) for t in (.33, .67, 1)]; p0 = e
            elif op == 'curveTo': p0 = cur[-1]; cur += [tuple((1 - t) ** 3 * p0[j] + 3 * t * (1 - t) ** 2 * a[0][j] + 3 * t * t * (1 - t) * a[1][j] + t ** 3 * a[2][j] for j in (0, 1)) for t in (.25, .5, .75, 1)]
            elif op in ('closePath', 'endPath'): len(cur) > 2 and cs.append(cur)
        G = None
        for c in sorted((Polygon(c).buffer(0) for c in cs), key=lambda p: -p.area): G = c if G is None else (G.difference(c) if G.contains(c.representative_point()) else G.union(c))
        if G is not None and not G.is_empty: out.append(shapely.affinity.translate(shapely.affinity.scale(G, 1 / em, 1 / em, origin=(0, 0)), x, 0))
        x += g.width / em + sp
    return out, x - sp
def text3(s, pos, h, dp=.3, col='#c8202c', side='#8d1620', m='red', k=MB, sp=0., cap=.7, sx=1., center=True):    # pos(u, y) → (점, 바깥 법선). h = 대문자 높이
    G, w = glyphs(s, k, sp); e = h / cap; u0 = -w * e * sx / 2 if center else 0
    for g in G:
        for q in geoms(g, 1e-5):
            q = shapely.geometry.polygon.orient(q); R = [np.array(r.coords)[:-1] for r in [q.exterior, *q.interiors]]; V = np.vstack(R); I = earcut.triangulate_float64(V, np.cumsum([len(r) for r in R]).astype(np.uint32)).reshape(-1, 3)
            PN = [pos(u0 + v[0] * e * sx, v[1] * e) for v in V]; P = np.array([p + n * dp for p, n in PN]); N = np.array([n for _, n in PN]); f = np.cross(P[I[0, 1]] - P[I[0, 0]], P[I[0, 2]] - P[I[0, 0]]); put(m, P, N, np.zeros((len(P), 2)), np.tile(hx(col), (len(P), 1)), I if f @ N[0] > 0 else I[:, ::-1])
            for r in R:
                B = [pos(u0 + v[0] * e * sx, v[1] * e) for v in r]
                for (p, n), (p2, n2) in zip(B, B[1:] + B[:1]): quad(m, p, p2, p2 + n2 * dp, p + n * dp, side)
    return w * e * sx
def on_wall(a, b, y, off=.05):                               # 곧은 벽 a→b(밖에서 왼→오른쪽) 가운데에 붙는 글자 자리
    a, b = A(a[0], 0, a[1]), A(b[0], 0, b[1]); d = (b - a) / np.linalg.norm(b - a); n = np.cross(d, (0, 1, 0)); c = (a + b) / 2 + n * off; return lambda u, v: (c + d * u + A(0, y + v, 0), n)
def on_curve(P, s0, y, off=.05):                             # 굽은 벽 꺾은선 P(왼→오른쪽)의 s0 m 자리를 가운데로
    L = LineString(P)
    def f(u, v):
        s = s0 + u; c = min(max(s, .7), L.length - .7); p, q, r = [np.array(L.interpolate(c + k).coords[0]) for k in (-.6, 0, .6)]; q = q + (r - p) / 1.2 * (s - c); d = A(r[0] - p[0], 0, r[1] - p[1]); d /= np.linalg.norm(d); n = np.cross(d, (0, 1, 0)); return A(q[0], y + v, q[1]) + n * off, n
    return f
# ── 무늬 ──
_r = RND = np.random.default_rng(3)
def webp(im, q=90): b = io.BytesIO(); (im if im.mode == 'RGBA' else im.convert('RGB')).save(b, 'WEBP', quality=q, method=5); return b.getvalue()
def tx(k, im, size=(1, 1), q=90, **p): TEX[k] = (webp(im, q), size); PROP[k] = p
rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
def noise(c, a, z=256, bl=0, big=0, zy=None):
    zy = zy or z; n = _r.normal(0, a, (zy, z, 1)) * np.ones(3); n = gaussian_filter(n, (bl, bl, 0), mode='wrap') * (1 + bl * 2.2) if bl else n
    if big: n = n + gaussian_filter(_r.normal(0, 1, (zy, z)), 18, mode='wrap')[..., None] * big * 40
    return Image.fromarray(np.uint8(np.clip(rgb(c) + n, 0, 255)))
def grain(im, a=3): v = np.asarray(im, float); return Image.fromarray(np.uint8(np.clip(v + _r.normal(0, a, v.shape[:2] + (1,)), 0, 255)))
def pavers(cols, joint, nx, ny, z=256, brick=False, a=4, zy=None, jw=1):
    zy = zy or z; im = noise(cols[0], a, z, zy=zy); d = ImageDraw.Draw(im); w, h = z / nx, zy / ny
    for j in range(ny):
        for i in range(-1, nx + 1): o = (w / 2 if brick and j % 2 else 0); d.rectangle((i * w + o, j * h, (i + 1) * w + o - 1, (j + 1) * h - 1), fill=str(_r.choice(cols)), outline=joint, width=jw)
    return grain(im, a)
# ── 나무(.claude/CLAUDE.md 규칙: 종류 5가지 이내, 잎은 20면 덩어리 2개, 소나무는 원뿔 3단) ──
_t = (1 + 5 ** .5) / 2; ICO = np.array([(-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1)]) / sqrt(1 + _t * _t)
ICF = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
def blob(x, y, z, rx, ry, rz, col, m='leaf'):
    P = ICO * (1 + np.array([rq.uniform(-.12, .12) for _ in range(12)]))[:, None] * (rx, ry, rz); n = ICO / (rx, ry, rz); n /= np.linalg.norm(n, axis=1, keepdims=True); c = np.array(hx(col)) * (.66 + .5 * (ICO[:, 1:2] * .5 + .5)); uv = np.stack([ICO[:, 0], ICO[:, 2]], 1); put(m, P + (x, y, z), n, uv, np.clip(c, 0, 1), ICF)
GRN = ['#7ea64a', '#6d9a43', '#8db352', '#5f8b3e', '#83a550']
def tree(x, z, k='round', s=1., y=0):
    s *= rq.uniform(.88, 1.15)
    if k in ('round', 'maple'):
        h = 6.8 * s; cyl(x, z, y - .3, y + h * .55, .19 * s, .12 * s, 5, '#6b5a49', cap=False); c = rq.choice(['#94503f', '#864338', '#a05c44']) if k == 'maple' else rq.choice(GRN); a = rq.uniform(0, 6.28)
        blob(x, y + h * .66, z, 2.3 * s, 1.9 * s, 2.3 * s, c); blob(x + .7 * s * cos(a), y + h * .88, z + .7 * s * sin(a), 1.5 * s, 1.3 * s, 1.5 * s, c)
    else:                                                    # 키 큰 소나무(롯데월드타워 앞 장송): 줄기가 길고 잎은 위쪽 원뿔 3단
        h = 12.5 * s; lean = (rq.uniform(-.6, .6), rq.uniform(-.6, .6)); c = rq.choice(['#4d7a45', '#456f45', '#55803f']); bar((x, y - .3, z), (x + lean[0], y + h * .82, z + lean[1]), .3 * s, '#8a5a40', n=5); x += lean[0] * .8; z += lean[1] * .8
        for r, a, b in ((2.5, .6, .8), (2.0, .72, .92), (1.3, .84, 1.02)):
            t = rq.random() * 6; P = [(x + r * s * cos(i * 2 * pi / 5 + t), y + h * a, z - r * s * sin(i * 2 * pi / 5 + t)) for i in range(5)]
            for i in range(5): tri('leaf', P[i], P[(i + 1) % 5], (x, y + h * b, z), c); tri('leaf', P[(i + 1) % 5], P[i], (x, y + h * (a + .03), z), '#33502f')
def bush(x, z, r=.8, col=None, y=0): blob(x, y + r * .45, z, r * 1.25, r * .8, r * 1.25, col or rq.choice(['#5f8a3c', '#6d9a43', '#4f7a38', '#5b7a35']))
# ── 저장 ──
ORG = {}                                                     # 모델 이름 → 원점(로컬 m x, z)
def save(path, root, org=None):
    if org is None: P = np.concatenate([v for s in M_.values() for v in s[0]]); org = (round(float(P[:, 0].min() + P[:, 0].max()) / 2, 1), round(float(P[:, 2].min() + P[:, 2].max()) / 2, 1))
    ORG[root] = org
    for s in M_.values(): s[0][:] = [v - np.array((org[0], 0, org[1]), np.float32) for v in s[0]]
    J = dict(asset=dict(version='2.0', generator='make_uos'), extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp'], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=root, children=[])], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[], textures=[], images=[], samplers=[dict(wrapS=10497, wrapT=10497, minFilter=9987, magFilter=9729)]); B = bytearray(); nt = 0
    def view(b, tg=None):
        while len(B) % 4: B.append(0)
        v = dict(buffer=0, byteOffset=len(B), byteLength=len(b)); tg and v.update(target=tg); B.extend(b); J['bufferViews'].append(v); return len(J['bufferViews']) - 1
    def acc(a, t, ct, tg): a = np.ascontiguousarray(a); d = dict(bufferView=view(a.tobytes(), tg), componentType=ct, count=len(a), type=t); t == 'VEC3' and d.update(min=a.min(0).tolist(), max=a.max(0).tolist()); J['accessors'].append(d); return len(J['accessors']) - 1
    for m, s in M_.items():
        p = PROP.get(m, {}); M = dict(name=m, pbrMetallicRoughness=dict(metallicFactor=p.get('metal', 0), roughnessFactor=p.get('rough', .85)))
        if m in TEX: J['images'].append(dict(bufferView=view(TEX[m][0]), mimeType='image/webp', name=m)); J['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); M['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(J['textures']) - 1)
        if p.get('alpha'): M.update(alphaMode=p['alpha']); p['alpha'] == 'MASK' and M.update(alphaCutoff=.45)
        if 'op' in p: M['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, p['op']]
        if p.get('two'): M['doubleSided'] = True
        if p.get('glow'): g = p['glow']; M['emissiveFactor'] = list(g) if isinstance(g, (list, tuple)) else [g] * 3; m in TEX and M.update(emissiveTexture=dict(index=len(J['textures']) - 1))
        J['materials'].append(M); P, N, U, C, I = [np.concatenate(s[i]) for i in range(5)]; at = dict(POSITION=acc(P, 'VEC3', 5126, 34962), NORMAL=acc(N, 'VEC3', 5126, 34962))
        if m in TEX: at['TEXCOORD_0'] = acc(U, 'VEC2', 5126, 34962)
        at['COLOR_0'] = acc(C, 'VEC3', 5126, 34962); nt += len(I) // 3; J['meshes'].append(dict(name=m, primitives=[dict(attributes=at, indices=acc(I, 'SCALAR', 5125, 34963), material=len(J['materials']) - 1)])); J['nodes'].append(dict(name=m, mesh=len(J['meshes']) - 1)); J['nodes'][0]['children'].append(len(J['nodes']) - 1)
    while len(B) % 4: B.append(0)
    [J.pop(k) for k in ('textures', 'images') if not J[k]]; J['buffers'] = [dict(byteLength=len(B))]; js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
    os.makedirs(os.path.dirname(path) or '.', exist_ok=True); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(B)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B)); print(os.path.basename(path), '삼각형', nt, '재질', len(M_), f'{os.path.getsize(path) / 1e6:.2f}MB'); M_.clear()
for k, c in dict(paint=dict(rough=.75), red=dict(rough=.45, glow=(.10, .008, .01)), steel=dict(rough=.4, metal=.35), lamp=dict(rough=.4, glow=.7), gold=dict(rough=.35, metal=.45, glow=(.05, .035, .008)), clear=dict(alpha='BLEND', op=.3, rough=.1, two=True), leaf=dict(rough=.9), line=dict(rough=.9)).items(): PROP[k] = c
def off(P, d):                                               # 밖에서 보아 왼→오른쪽 꺾은선을 바깥(+)·안쪽(-)으로 d m 옮긴다
    P = np.array(P, float); t = np.gradient(P, axis=0) if len(P) > 2 else np.tile(P[1] - P[0], (2, 1)); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12; return [tuple(p) for p in P + np.c_[-t[:, 1], t[:, 0]] * d]
band = lambda P, a, b: Polygon(off(P, a) + off(P, b)[::-1]).buffer(0)

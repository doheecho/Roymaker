# 모양 만들기 도구: 재질마다 점·면을 모아 GLB 하나로 저장한다. 좌표는 모델 m(원점 = 경기장 한가운데, y = raw 높이 / 1.56)
import io, re, struct, random, json
from ground import *
from PIL import Image, ImageDraw, ImageFilter, ImageFont
rq = random.Random(11); M_ = {}
def hx(c):
    if not isinstance(c, str): return tuple(c)
    c = c.lstrip('#'); return tuple((lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)(int(c[i:i + 2], 16) / 255) for i in (0, 2, 4))
def vary(c, a=.06): k = rq.uniform(1 - a, 1 + a); return tuple(min(1, v * k) for v in hx(c))
WHITE = (1., 1., 1.)
def put(m, P, Nn, UVv, C, I):
    s = M_.setdefault(m, [[], [], [], [], [], 0]); s[0].append(np.asarray(P, np.float32)); s[1].append(np.asarray(Nn, np.float32)); s[2].append(np.asarray(UVv, np.float32)); s[3].append(np.asarray(C, np.float32)); s[4].append(np.asarray(I, np.uint32) + s[5]); s[5] += len(P)
TEX = {}                                                   # 재질 → (그림 바이트, (가로 m, 세로 m))
PROP = {}                                                  # 재질 → 빛·투명 설정
def tsz(m): return TEX[m][1] if m in TEX else (1., 1.)
def quad(m, a, b, c, d, col='#ffffff', uv=None):           # a b c d = 바깥에서 보아 왼아래·오른아래·오른위·왼위
    a, b, c, d = map(np.asarray, (a, b, c, d)); n = np.cross(c - a, d - b); l = np.linalg.norm(n)
    if l < 1e-9: return
    if uv is None: t = tsz(m); w, h = np.linalg.norm(b - a) / t[0], np.linalg.norm(c - b) / t[1]; uv = ((0, h), (w, h), (w, 0), (0, 0))
    put(m, (a, b, c, d), (n / l,) * 4, uv, (hx(col),) * 4, (0, 1, 2, 0, 2, 3))
def tri(m, a, b, c, col='#ffffff', uv=((0, 0),) * 3):
    a, b, c = map(np.asarray, (a, b, c)); n = np.cross(b - a, c - a); l = np.linalg.norm(n)
    if l > 1e-9: put(m, (a, b, c), (n / l,) * 3, uv, (hx(col),) * 3, (0, 1, 2))
def sheet(m, G, col='#ffffff', uv=None, flip=False, smooth=True, closed=False):      # G[i][j] 점 격자를 매끈한 면으로(i 둘레, j 단면)
    G = np.asarray(G, float); A, B, _ = G.shape
    if smooth:
        du = (np.roll(G, -1, 0) - np.roll(G, 1, 0)) if closed else np.gradient(G, axis=0); dv = np.gradient(G, axis=1); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True) + 1e-12; n = -n if flip else n
    t = tsz(m)
    if uv is None:
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[:, B // 2], axis=0), axis=1))]); v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(G[0], axis=0), axis=1))]); uv = np.stack(np.meshgrid(s / t[0], -v / t[1], indexing='ij'), -1)
    c = np.broadcast_to(np.asarray(hx(col) if isinstance(col, (str, tuple)) else col, float), G.shape)
    i, j = np.meshgrid(np.arange(A - (0 if closed else 1)), np.arange(B - 1), indexing='ij'); i, j = i.ravel(), j.ravel(); i2 = (i + 1) % A; p, q, r, s_ = i * B + j, i2 * B + j, i2 * B + j + 1, i * B + j + 1
    I = np.stack([p, q, r, p, r, s_], 1) if not flip else np.stack([p, r, q, p, s_, r], 1)
    if smooth: put(m, G.reshape(-1, 3), n.reshape(-1, 3), np.asarray(uv).reshape(-1, 2), c.reshape(-1, 3), I.ravel()); return
    P = G.reshape(-1, 3)[I.ravel()].reshape(-1, 3, 3); nn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(nn, axis=1, keepdims=True); nn = nn / (l + 1e-12); put(m, P.reshape(-1, 3), np.repeat(nn, 3, 0), np.asarray(uv).reshape(-1, 2)[I.ravel()], c.reshape(-1, 3)[I.ravel()], np.arange(len(P) * 3))
def both(m, a, b, c, d, col='#ffffff', uv=None): quad(m, a, b, c, d, col, uv); quad(m, b, a, d, c, col, uv and (uv[1], uv[0], uv[3], uv[2]))
class Fr:                                                  # 작은 자리표: (x, z) 모델 자리, ang = 화면에서 시계 방향으로 돈 각. a 오른쪽(동), b 아래쪽(남)
    def __init__(s, x, z, ang=0, y=0): s.x, s.z, s.c, s.s, s.y = x, z, cos(ang), sin(ang), y
    def __call__(s, a, b, y): return (s.x + a * s.c - b * s.s, s.y + y, s.z + a * s.s + b * s.c)
def fr(px, py, ang=0, dy=0): x, z = D(px, py); return Fr(X(x), Z(z), ang, Y(gh(x, z)) + dy)
def box_(m, f, a0, a1, b0, b1, y0, y1, col='#ffffff', faces='nsewt', mt=None, ct=None):
    p = f
    if 's' in faces: quad(m, p(a0, b1, y0), p(a1, b1, y0), p(a1, b1, y1), p(a0, b1, y1), col)
    if 'n' in faces: quad(m, p(a1, b0, y0), p(a0, b0, y0), p(a0, b0, y1), p(a1, b0, y1), col)
    if 'e' in faces: quad(m, p(a1, b1, y0), p(a1, b0, y0), p(a1, b0, y1), p(a1, b1, y1), col)
    if 'w' in faces: quad(m, p(a0, b0, y0), p(a0, b1, y0), p(a0, b1, y1), p(a0, b0, y1), col)
    if 't' in faces: quad(mt or m, p(a0, b1, y1), p(a1, b1, y1), p(a1, b0, y1), p(a0, b0, y1), ct or col)
    if 'b' in faces: quad(m, p(a0, b0, y0), p(a1, b0, y0), p(a1, b1, y0), p(a0, b1, y0), col)
def bar(a, b, w, col='#cccccc', m='paint', n=4):           # 가는 막대
    a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d)
    if l < 1e-6: return
    d /= l; r = np.cross(d, (0, 1, 0)); k = np.linalg.norm(r); r = np.array((1., 0, 0)) if k < 1e-3 else r / k; v = np.cross(r, d); h = w / 2 * (1.414 if n == 4 else 1)
    R = [r * cos(pi / n + i * 2 * pi / n) * h + v * sin(pi / n + i * 2 * pi / n) * h for i in range(n)]
    for i in range(n): p, q = R[i], R[(i + 1) % n]; quad(m, a + q, a + p, b + p, b + q, col)
def cyl(x, z, y0, y1, r0, r1=None, n=10, col='#cccccc', m='paint', cap=True):
    r1 = r0 if r1 is None else r1; A = [(cos(i * 2 * pi / n), sin(i * 2 * pi / n)) for i in range(n)]; G = np.array([[(x + a * r0, y0, z + b * r0), (x + a * r1, y1, z + b * r1)] for a, b in A]); k = max(1, round(2 * pi * r0 / tsz(m)[0])); uv = np.array([[(i / n * k, 0), (i / n * k, -(y1 - y0) / tsz(m)[1])] for i in range(n)]); sheet(m, G, col, uv, True, n > 6, True)
    if cap and r1 > .01: [tri(m, (x, y1, z), (x + b[0] * r1, y1, z + b[1] * r1), (x + a[0] * r1, y1, z + a[1] * r1), col) for a, b in zip(A, A[1:] + A[:1])]
def flat(m, g, y, col='#ffffff', up=True, seg=None):       # raw 다각형을 판판하게. y = 모델 높이 또는 (x, z raw) → 높이
    w, h = tsz(m); g = g.segmentize(seg) if seg else g
    for q in geoms(g, .01):
        T_ = np.array([list(t.exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(q).geoms])[:, :, :2]
        if len(T_): mesh_xy(m, T_, y, col, up)
def mesh_xy(m, T_, y, col='#ffffff', up=True):
    w, h = tsz(m); x, z = T_[..., 0], T_[..., 1]; yy = np.asarray(y(x.ravel(), z.ravel())).reshape(x.shape) if callable(y) else np.full(x.shape, float(y)); P = np.stack([(x - OX) / S, yy, (z - OZ) / S], -1); n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); bad = (n[:, 1] < 0) == up; P[bad] = P[bad][:, ::-1]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); l = np.linalg.norm(n, axis=1, keepdims=True); ok = l[:, 0] > 1e-9; P, n = P[ok], (n / (l + 1e-12))[ok]
    put(m, P.reshape(-1, 3), np.repeat(n, 3, 0), (P[..., [0, 2]] / (w, h)).reshape(-1, 2), np.broadcast_to(hx(col), (len(P) * 3, 3)), np.arange(len(P) * 3))
def walls(m, g, y0, y1, col='#ffffff', out=True, uvh=None):       # raw 다각형 둘레를 세운 벽
    for q in geoms(g, .01):
        for R_, o in [(shapely.geometry.polygon.orient(q).exterior, out)] + [(h, out) for h in shapely.geometry.polygon.orient(q).interiors]:
            P = [(X(a), Z(b)) for a, b in R_.coords]; s = 0; t = tsz(m)
            for a, b in zip(P, P[1:]):
                l = dist(a, b)
                if l < .01: continue
                f = (lambda p: y0(p) if callable(y0) else y0); h = (lambda p: y1(p) if callable(y1) else y1); uv = ((s / t[0], -f(a) / t[1]), ((s + l) / t[0], -f(b) / t[1]), ((s + l) / t[0], -h(b) / t[1]), (s / t[0], -h(a) / t[1])); s += l
                v = [(a[0], f(a), a[1]), (b[0], f(b), b[1]), (b[0], h(b), b[1]), (a[0], h(a), a[1])]
                if o: v = [v[1], v[0], v[3], v[2]]; uv = (uv[1], uv[0], uv[3], uv[2])
                quad(m, *v, col, uv)
def prism(g, y0, y1, col='#ffffff', m='paint', top=None, ct=None, bot=False): walls(m, g, y0, y1, col); flat(top or m, g, y1, ct or col); bot and flat(m, g, y0, col, False)
def rect(px, py, ang, w, l): return Polygon(_rect(px, py, ang, w, l))
def _rect(px, py, ang, w, l): o = D(px, py); c, s = cos(ang), sin(ang); return [(o[0] + S * (u * c - v * s), o[1] + S * (u * s + v * c)) for u, v in ((-w / 2, -l / 2), (w / 2, -l / 2), (w / 2, l / 2), (-w / 2, l / 2))]
# ── 무늬 ──
_r = np.random.default_rng(3)
def webp(im, q=86): b = io.BytesIO(); im.convert('RGB').save(b, 'WEBP', quality=q, method=5); return b.getvalue()
def tx(k, im, size, q=86, **p): TEX[k] = (webp(im, q), size); PROP[k] = p
def noise(c, a, z=256, bl=0, big=0):
    n = _r.normal(0, a, (z, z, 1)) * np.ones(3); n = gaussian_filter(n, (bl, bl, 0), mode='wrap') * (1 + bl * 2.2) if bl else n
    if big: n = n + gaussian_filter(_r.normal(0, 1, (z, z)), 18, mode='wrap')[..., None] * big * 40
    return Image.fromarray(np.uint8(np.clip(np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) + n, 0, 255)))
def pavers(cols, joint, nx, ny, z=256, brick=False, a=4):
    im = noise(cols[0], a, z); d = ImageDraw.Draw(im); w, h = z / nx, z / ny
    for j in range(ny):
        for i in range(-1, nx + 1): o = (w / 2 if brick and j % 2 else 0); d.rectangle((i * w + o, j * h, (i + 1) * w + o - 1, (j + 1) * h - 1), fill=_r.choice(cols), outline=joint)
    A = np.asarray(im, float) + _r.normal(0, a, (z, z, 1)); return Image.fromarray(np.uint8(np.clip(A, 0, 255)))
tx('grass', noise('#6f8a48', 15, bl=.8, big=.25), (9, 9)); tx('forest', noise('#55693a', 17, bl=1, big=.35), (10, 10)); tx('lawn', noise('#88a357', 10, bl=.8, big=.2), (11, 11)); tx('soil', noise('#64703f', 20, bl=1.2), (5, 5)); tx('dirt', noise('#c9ad7e', 9, bl=.7), (6, 6)); tx('sand', noise('#dcc294', 7, bl=.5), (6, 6)); tx('clay', noise('#c07a52', 6), (6, 6)); tx('asph', noise('#62656a', 8), (6, 6)); tx('conc', noise('#a9a7a1', 5, bl=.5), (6, 6))
tx('brick', pavers(['#b06a4e', '#a86248', '#b87458', '#9f5c44'], '#8d5240', 8, 16, brick=True), (2.4, 2.4)); tx('paver', pavers(['#c3b7a2', '#bbae98', '#cabfab'], '#a79b86', 6, 6), (3, 3)); tx('plaza', pavers(['#b3a895', '#aea28e', '#b9ae9b', '#a89d8a'], '#958b79', 4, 4), (4.8, 4.8)); tx('granl', pavers(['#d6d1c6', '#cfcabf', '#dcd8ce'], '#b7b2a6', 5, 5), (4, 4)); tx('gran', pavers(['#b9b5ac', '#b2aea5'], '#98948b', 5, 5), (4, 4)); tx('slate', pavers(['#5b5f63', '#54585c'], '#45484b', 4, 4), (3, 3)); tx('white', noise('#eceae4', 3), (4, 4)); tx('deckw', pavers(['#9a7b5a', '#8f7152', '#a58564'], '#6f563c', 1, 14), (3, 2.1))
def turf(a, b, z=256, n=2): im = np.zeros((z, z, 3)); im[:] = [int(a[i:i + 2], 16) for i in (1, 3, 5)]; im[:, z // 2:] = [int(b[i:i + 2], 16) for i in (1, 3, 5)]; return Image.fromarray(np.uint8(np.clip(im + _r.normal(0, 5, (z, z, 1)), 0, 255)))
tx('turf', turf('#3f8a4c', '#398246'), (22, 22)); tx('turf2', noise('#2f7350', 5), (6, 6)); tx('pitch', turf('#4f9440', '#458638'), (11.7, 11.7))
def stroke(): im = noise('#eeeeee', 9, 128); return im
tx('leaf', stroke(), (2, 2))
# ── 나무(.claude/CLAUDE.md 규칙: 종류 5가지 이내, 잎 덩어리는 20면체 2개, 소나무는 원뿔 3단) ──
_t = (1 + 5 ** .5) / 2; ICO = np.array([(-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1)]) / sqrt(1 + _t * _t)
ICF = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
def blob(x, y, z, rx, ry, rz, col, m='leaf'):
    P = ICO * (1 + np.array([rq.uniform(-.15, .15) for _ in range(12)]))[:, None] * (rx, ry, rz); n = ICO / (rx, ry, rz); n /= np.linalg.norm(n, axis=1, keepdims=True); c = np.array(hx(col)) * (.68 + .5 * (ICO[:, 1:2] * .5 + .5)); uv = np.stack([P[:, 0] + P[:, 2], P[:, 1]], 1) / 2 + rq.random(); put(m, P + (x, y, z), n, uv, c, ICF.ravel())
GRN = ['#7ea64a', '#6d9a43', '#8db352', '#5f8b3e', '#83a550']
def tree(x, z, k='round', s=1., y=None):                    # x, z = raw
    y = Y(gh(x, z)) if y is None else y; x, z = X(x), Z(z); s *= rq.uniform(.88, 1.15)
    if k in ('round', 'maple'):
        h = 7.4 * s; cyl(x, z, y - .3, y + h * .55, .2 * s, .12 * s, 5, '#6b5a49', cap=False); c = rq.choice(['#b5533b', '#c98a3c', '#a8483a']) if k == 'maple' else rq.choice(GRN); a = rq.uniform(0, 6.28); blob(x, y + h * .68, z, 2.7 * s, 2.1 * s, 2.7 * s, c); blob(x + 1.3 * s * cos(a), y + h * .5, z + 1.3 * s * sin(a), 1.9 * s, 1.5 * s, 1.9 * s, c)
    elif k == 'ginkgo': h = 10 * s; cyl(x, z, y - .3, y + h * .5, .18 * s, .12 * s, 5, '#6b5a49', cap=False); c = rq.choice(['#a3bb4c', '#8fb04a', '#79a045']); blob(x, y + h * .42, z, 2.0 * s, 2.2 * s, 2.0 * s, c); blob(x, y + h * .74, z, 1.3 * s, 2.7 * s, 1.3 * s, c)
    elif k == 'meta':                                       # 메타세쿼이아
        h = 15 * s; cyl(x, z, y - .3, y + h * .5, .24 * s, .12 * s, 5, '#7a5a44', cap=False); c = rq.choice(['#6f9448', '#63883f', '#7a9c4f']); blob(x, y + h * .38, z, 1.9 * s, 3.6 * s, 1.9 * s, c); blob(x, y + h * .7, z, 1.2 * s, 4.2 * s, 1.2 * s, c)
    else:
        h = 8.6 * s; cyl(x, z, y - .3, y + h * .5, .18 * s, .12 * s, 5, '#7a5a44', cap=False); c = rq.choice(['#4d7a45', '#456f45', '#5a8350'])
        for r, a, b in ((2.0, .28, .62), (1.55, .5, .82), (1.0, .72, 1.02)):
            t = rq.random() * 6; P = [(x + r * s * cos(i * 2 * pi / 5 + t), y + h * a, z + r * s * sin(i * 2 * pi / 5 + t)) for i in range(5)]
            for i in range(5): tri('leaf', P[(i + 1) % 5], P[i], (x, y + h * b, z), c, ((0, 0), (1, 0), (.5, 1)))
def bush(x, z, r=.8, col=None, y=None): blob(X(x), (Y(gh(x, z)) if y is None else y) + r * .45, Z(z), r * 1.25, r * .8, r * 1.25, col or rq.choice(['#5f8a3c', '#6d9a43', '#4f7a38']))
def lamp(x, z, h=5.2, two=True, col='#c8ccce', ang=0):
    y = Y(gh(x, z)); x, z = X(x), Z(z); cyl(x, z, y, y + h, .075, .05, 6, col, cap=False)
    for s in ((1, -1) if two else (1,)): e = (x + s * cos(ang) * 1.1, y + h + .25, z + s * sin(ang) * 1.1); bar((x, y + h - .15, z), e, .07, col); blob(e[0], e[1] - .06, e[2], .34, .1, .2, '#f4f2ea', 'paint')
CARC = ['#f1f2f2', '#f1f2f2', '#e6e7e8', '#25272a', '#1d1f22', '#8c9196', '#62676c', '#274a7e', '#a9adb0', '#7a2a2a']
def car(x, z, ang, kind='car'):                             # ang = 차가 보는 방향(화면 시계 방향, 0 = 동쪽)
    f = Fr(X(x), Z(z), ang, Y(gh(x, z)) + .02)
    if kind == 'bus':
        c = rq.choice(['#e9ebec', '#dfe3e6', '#4f7fb5', '#c9d4da', '#e6c94a', '#e9ebec']); box_('paint', f, -5.6, 5.6, -1.22, 1.22, .45, 3.3, c); box_('paint', f, -5.63, 5.63, -1.25, 1.25, 1.55, 2.65, '#22292e', 'nsew')
        for a in (-3.6, 3.7): box_('paint', f, a - .5, a + .5, -1.24, 1.24, 0, .95, '#17181a', 'nsew')
        return
    c = rq.choice(CARC); L, W_ = 2.2, .9; h = 1.45 if rq.random() < .6 else 1.7; box_('paint', f, -L, L, -W_, W_, .3, .88, c); A = [(-L * .8, -W_), (L * .45, -W_), (L * .45, W_), (-L * .8, W_)]; B = [(-L * .55, -W_ * .8), (L * .12, -W_ * .8), (L * .12, W_ * .8), (-L * .55, W_ * .8)]
    for i in range(4): a, b, p, q = A[i], A[(i + 1) % 4], B[i], B[(i + 1) % 4]; quad('paint', f(*b, .88), f(*a, .88), f(*p, h), f(*q, h), '#232b31')
    quad('paint', f(*B[3], h), f(*B[2], h), f(*B[1], h), f(*B[0], h), c)
    for a in (-L * .62, L * .62): box_('paint', f, a - .3, a + .3, -W_ - .01, W_ + .01, 0, .6, '#17181a', 'nsew')
# ── 저장 ──
def save(path, root):
    J = dict(asset=dict(version='2.0', generator='make_worldcup'), extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp'], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=root, children=[])], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[], buffers=[]); B = bytearray(); nt = 0
    def view(b, tg=None):
        while len(B) % 4: B.append(0)
        v = dict(buffer=0, byteOffset=len(B), byteLength=len(b)); tg and v.update(target=tg); B.extend(b); J['bufferViews'].append(v); return len(J['bufferViews']) - 1
    def acc(a, t, ct, tg): a = np.ascontiguousarray(a); d = dict(bufferView=view(a.tobytes(), tg), componentType=ct, count=len(a), type=t); t == 'VEC3' and d.update(min=a.min(0).tolist(), max=a.max(0).tolist()); J['accessors'].append(d); return len(J['accessors']) - 1
    for m, s in M_.items():
        p = PROP.get(m, {}); M = dict(name=m, pbrMetallicRoughness=dict(metallicFactor=p.get('metal', 0), roughnessFactor=p.get('rough', .85)))
        if m in TEX: png = p.get('png'); J['images'].append(dict(bufferView=view(TEX[m][0]), mimeType='image/png' if png else 'image/webp', name=m)); J['textures'].append(dict(sampler=0, source=len(J['images']) - 1) if png else dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); M['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(J['textures']) - 1)
        if p.get('alpha'): M.update(alphaMode=p['alpha']); p['alpha'] == 'MASK' and M.update(alphaCutoff=.45)
        if 'op' in p: M['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, p['op']]
        if p.get('two'): M['doubleSided'] = True
        if p.get('glow'): M['emissiveFactor'] = [p['glow']] * 3; m in TEX and M.update(emissiveTexture=dict(index=len(J['textures']) - 1))
        J['materials'].append(M); P, Nn, U, C, I = [np.concatenate(s[i]) for i in range(5)]; at = dict(POSITION=acc(P, 'VEC3', 5126, 34962), NORMAL=acc(Nn, 'VEC3', 5126, 34962))
        if m in TEX: at['TEXCOORD_0'] = acc(U, 'VEC2', 5126, 34962)
        if m not in TEX or C.min() < .999: at['COLOR_0'] = acc(C, 'VEC3', 5126, 34962)
        nt += len(I) // 3; J['meshes'].append(dict(name=m, primitives=[dict(attributes=at, indices=acc(I, 'SCALAR', 5125, 34963), material=len(J['materials']) - 1)])); J['nodes'].append(dict(name=m, mesh=len(J['meshes']) - 1)); J['nodes'][0]['children'].append(len(J['nodes']) - 1)
    while len(B) % 4: B.append(0)
    J['buffers'] = [dict(byteLength=len(B))]; J = {k: v for k, v in J.items() if v != []}
    if 'images' not in J: J.pop('extensionsUsed'); J.pop('extensionsRequired'); J.pop('samplers', 0)
    j = json.dumps(J, ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B)); return nt, sorted(((len(np.concatenate(s[4])) // 3, m) for m, s in M_.items()), reverse=True)[:8]

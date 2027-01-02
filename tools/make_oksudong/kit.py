# 모양·무늬·GLB 쓰기 공통 도구. 좌표 = 로컬 m(x 동, y 위, z 남). 벽 좌표 = (u 밖에서 볼 때 왼→오른쪽, y, w 바깥쪽)
import io, json, struct, random, os, numpy as np
from math import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; FK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; FS = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def font(s, f=FB): return ImageFont.truetype(f, int(s), index=1)
def hx(c):
    if not isinstance(c, str): return tuple(c)
    c = c.lstrip('#'); c = ''.join(q * 2 for q in c) if len(c) == 3 else c; return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def lin(c): return tuple((v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in hx(c))
def shade(c, k): return tuple(int(max(0, min(255, v * k))) for v in hx(c))
# ── 무늬 ── TEX[이름] = (그림 함수, (가로 m, 세로 m)), MAT[이름] = 옵션
TEX, MAT, IMG = {}, {}, {}
def tex(n, size=(1, 1), rough=.9, metal=0., alpha=None, two=False, emis=None, q=86):
    def w(f): TEX[n] = (f, size); MAT[n] = dict(rough=rough, metal=metal, alpha=alpha, two=two, emis=emis, q=q); return f
    return w
def plain(n, rough=.85, metal=0., alpha=None, two=False, emis=None): MAT[n] = dict(rough=rough, metal=metal, alpha=alpha, two=two, emis=emis, q=0)
def image(n):
    if n not in IMG: IMG[n] = TEX[n][0]()
    return IMG[n]
def noise(w, h, base, amp, seed=1, blur=0, mono=True):
    r = np.random.RandomState(seed); a = r.randn(h, w, 1 if mono else 3)
    if blur:
        k = np.asarray(Image.fromarray(np.uint8(np.clip(a[..., 0] * 40 + 128, 0, 255))).resize((w, h)), float); k = np.tile(k, (3, 3)); k = np.asarray(Image.fromarray(np.uint8(k)).filter(ImageFilter.GaussianBlur(blur)), float)[h:2 * h, w:2 * w, None]; a = (k - k.mean()) / (k.std() + 1e-6)
    return np.clip(np.array(hx(base), float)[None, None] + a * amp, 0, 255)
def im(a): return Image.fromarray(np.uint8(np.clip(a, 0, 255)))
def mix(*A): return sum(A) / len(A)
# ── 메시 ──
class Mesh:
    def __init__(s, o=(0., 0., 0.)): s.g = {}; s.o = np.array(o, float)
    def add(s, m, P, uv, c, idx):                         # P: n×3, uv: n×2, c: 색 하나 또는 n개(선형 0~1)
        g = s.g.setdefault(m, [[], [], [], [], [], 0]); n = len(P); P = np.asarray(P, float); idx = np.asarray(idx).reshape(-1, 3)
        N = np.cross(P[idx[:, 1]] - P[idx[:, 0]], P[idx[:, 2]] - P[idx[:, 0]]); nn = np.zeros((n, 3)); [np.add.at(nn, idx[:, k], N) for k in range(3)]; l = np.linalg.norm(nn, axis=1, keepdims=True); nn = nn / np.where(l > 1e-12, l, 1)
        c = np.asarray(c, float); c = np.tile(c, (n, 1)) if c.ndim == 1 else c
        g[0].append(P); g[1].append(nn); g[2].append(np.asarray(uv, float).reshape(-1, 2)); g[3].append(c[:, :3]); g[4].append(idx + g[5]); g[5] += n
    def tris(s): return sum(sum(len(i) for i in g[4]) for g in s.g.values())
    def save(s, f, name=None):
        js = dict(asset=dict(version='2.0', generator='oksudong'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(mesh=0, name=name or 'm')], meshes=[dict(primitives=[])], accessors=[], bufferViews=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], buffers=[dict(byteLength=0)], extensionsUsed=[], extensionsRequired=[]); B = bytearray()
        def view(b, t=None):
            while len(B) % 4: B.append(0)
            v = dict(buffer=0, byteOffset=len(B), byteLength=len(b)); B.extend(b)
            if t: v['target'] = t
            js['bufferViews'].append(v); return len(js['bufferViews']) - 1
        def acc(a, t, ct, tgt, norm=False, mm=False):
            d = dict(bufferView=view(a.tobytes(), tgt), componentType=ct, count=len(a), type=t)
            if norm: d['normalized'] = True
            if mm: d['min'] = [float(v) for v in a.min(0)]; d['max'] = [float(v) for v in a.max(0)]
            js['accessors'].append(d); return len(js['accessors']) - 1
        for m, g in s.g.items():
            P = (np.concatenate(g[0]) - s.o).astype('<f4'); N = np.concatenate(g[1]).astype('<f4'); U = np.concatenate(g[2]).astype('<f4'); K_ = np.concatenate(g[3]); I = np.concatenate(g[4]).ravel().astype('<u4' if len(P) > 65535 else '<u2')
            col = np.hstack([np.clip(K_ * 255 + .5, 0, 255), np.full((len(K_), 1), 255)]).astype('u1'); o = MAT[m]; pbr = dict(roughnessFactor=o['rough'], metallicFactor=o['metal']); mt = dict(name=m, pbrMetallicRoughness=pbr)
            at = dict(POSITION=acc(P, 'VEC3', 5126, 34962, mm=True), NORMAL=acc(N, 'VEC3', 5126, 34962), COLOR_0=acc(col, 'VEC4', 5121, 34962, True))
            if m in TEX:
                at['TEXCOORD_0'] = acc(U, 'VEC2', 5126, 34962); b = io.BytesIO(); I_ = image(m); lossless = o['q'] > 99; I_.save(b, 'PNG') if o['q'] == 101 else I_.save(b, 'WEBP', quality=o['q'], lossless=lossless, method=6); png = o['q'] == 101
                js['images'].append(dict(bufferView=view(b.getvalue()), mimeType='image/png' if png else 'image/webp', name=m)); k = len(js['images']) - 1; js['textures'].append(dict(sampler=0, source=k) if png else dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=k)))); pbr['baseColorTexture'] = dict(index=len(js['textures']) - 1)
                if not png and 'EXT_texture_webp' not in js['extensionsUsed']: js['extensionsUsed'].append('EXT_texture_webp'); js['extensionsRequired'].append('EXT_texture_webp')
                if o['emis']: mt['emissiveTexture'] = dict(index=pbr['baseColorTexture']['index'])
            if o['emis']: mt['emissiveFactor'] = [o['emis']] * 3
            if o['alpha'] == 'mask': mt['alphaMode'] = 'MASK'; mt['alphaCutoff'] = .45
            elif o['alpha']: mt['alphaMode'] = 'BLEND'; pbr['baseColorFactor'] = [1, 1, 1, o['alpha']]
            if o['two']: mt['doubleSided'] = True
            js['materials'].append(mt); js['meshes'][0]['primitives'].append(dict(attributes=at, indices=acc(I, 'SCALAR', 5125 if I.dtype == '<u4' else 5123, 34963), material=len(js['materials']) - 1))
        while len(B) % 4: B.append(0)
        js['buffers'][0]['byteLength'] = len(B)
        for k in ('textures', 'images', 'extensionsUsed', 'extensionsRequired'):
            if not js[k]: del js[k]
        j = json.dumps(js, ensure_ascii=False, separators=(',', ':')).encode(); j += b' ' * ((4 - len(j) % 4) % 4); open(f, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B))
        return s.tris(), os.path.getsize(f)
W1 = (1., 1., 1.)
def _c(c): return W1 if c is None else lin(c) if isinstance(c, str) else c
def ts(m): return TEX[m][1] if m in TEX else (1, 1)
class Frame:
    """자리 틀: 원점 o(x, y, z), 오른쪽 방향 r(x, z). 앞 = 밖(오른쪽에서 왼쪽으로 90° 돌린 반대)"""
    def __init__(s, M, o, r):
        l = hypot(*r); s.M, s.o, s.r = M, np.array(o, float), np.array((r[0] / l, r[1] / l)); s.n = np.array((-s.r[1], s.r[0]))      # z가 남쪽이므로 밖에서 볼 때 왼→오른쪽 r이면 앞쪽은 (-rz, rx)
    def p(s, u, y, w=0.): return (s.o[0] + s.r[0] * u + s.n[0] * w, s.o[1] + y, s.o[2] + s.r[1] * u + s.n[1] * w)
    def sub(s, u, y=0., w=0.): q = s.p(u, y, w); return Frame(s.M, q, tuple(s.r))
    def rot(s, deg, u=0., y=0., w=0.): a = radians(deg); r = s.r; return Frame(s.M, s.p(u, y, w), (r[0] * cos(a) - r[1] * sin(a), r[0] * sin(a) + r[1] * cos(a)))
    def quad(s, m, a, b, c, d, uv=None, col=None): s.M.add(m, [s.p(*a), s.p(*b), s.p(*c), s.p(*d)], uv if uv is not None else [(0, 1), (1, 1), (1, 0), (0, 0)], _c(col), [(0, 1, 2), (0, 2, 3)])
    def face(s, m, u0, u1, y0, y1, w=0., uv=None, col=None, u_=0., y_=0.):      # 앞을 보는 네모. uv 없으면 무늬 크기대로(y 아래부터)
        t = ts(m)
        if uv is None: a, b, c, d = (u0 - u_) / t[0], (u1 - u_) / t[0], -(y0 - y_) / t[1], -(y1 - y_) / t[1]; uv = [(a, c), (b, c), (b, d), (a, d)]
        elif len(uv) == 4 and not hasattr(uv[0], '__len__'): a, b, c, d = uv; uv = [(a, d), (b, d), (b, c), (a, c)]      # (왼, 오른, 위, 아래)
        s.quad(m, (u0, y0, w), (u1, y0, w), (u1, y1, w), (u0, y1, w), uv, col)
    def box(s, m, u0, u1, y0, y1, w0, w1, col=None, f='flrt', mt=None):
        t = ts(m)
        def q(a, b, c, d, lu, lv, mm=m): k = ts(mm); s.quad(mm, a, b, c, d, [(0, lv / k[1]), (lu / k[0], lv / k[1]), (lu / k[0], 0), (0, 0)], col)
        L, H_, D = u1 - u0, y1 - y0, w1 - w0
        if 'f' in f: q((u0, y0, w1), (u1, y0, w1), (u1, y1, w1), (u0, y1, w1), L, H_)
        if 'b' in f: q((u1, y0, w0), (u0, y0, w0), (u0, y1, w0), (u1, y1, w0), L, H_)
        if 'l' in f: q((u0, y0, w0), (u0, y0, w1), (u0, y1, w1), (u0, y1, w0), D, H_)
        if 'r' in f: q((u1, y0, w1), (u1, y0, w0), (u1, y1, w0), (u1, y1, w1), D, H_)
        if 't' in f: q((u0, y1, w1), (u1, y1, w1), (u1, y1, w0), (u0, y1, w0), L, D, mt or m)
        if 'd' in f: q((u0, y0, w0), (u1, y0, w0), (u1, y0, w1), (u0, y0, w1), L, D)
    def cyl(s, m, u, w, y0, y1, r0, r1=None, n=10, col=None, cap=True):
        r1 = r0 if r1 is None else r1; A = [2 * pi * i / n for i in range(n + 1)]; P = [s.p(u + cos(a) * r0, y0, w + sin(a) * r0) for a in A] + [s.p(u + cos(a) * r1, y1, w + sin(a) * r1) for a in A]; t = ts(m); L_ = 2 * pi * max(r0, r1)
        s.M.add(m, P, [(i / n * L_ / t[0], (y1 - y0) / t[1]) for i in range(n + 1)] + [(i / n * L_ / t[0], 0) for i in range(n + 1)], _c(col), [q for i in range(n) for q in ((i, n + 2 + i, i + 1), (i, n + 1 + i, n + 2 + i))])
        if cap and r1 > .01: s.M.add(m, [s.p(u, y1, w)] + P[n + 1:], [(0, 0)] + [(cos(a) * r1 / t[0], sin(a) * r1 / t[1]) for a in A], _c(col), [(0, i + 2, i + 1) for i in range(n)])
    def bar(s, m, a, b, t, col=None):                     # 두 점을 잇는 네모 막대
        a, b = np.array(a, float), np.array(b, float); d = (b - a) / max(np.linalg.norm(b - a), 1e-6); u = np.cross(d, (0, 1, 0)); u = np.array((1., 0, 0)) if np.linalg.norm(u) < .1 else u / np.linalg.norm(u); v = np.cross(u, d); h = t / 2
        Q = [(-u - v) * h, (u - v) * h, (u + v) * h, (-u + v) * h]; P = [s.p(*(a + q)) for q in Q] + [s.p(*(b + q)) for q in Q]; I = []
        for i in range(4): j = (i + 1) % 4; I += [(i, i + 4, j + 4), (i, j + 4, j)]
        F = np.array(I); s.M.add(m, [P[k] for f in F for k in f], [(0, 0)] * (len(F) * 3), _c(col), np.arange(len(F) * 3).reshape(-1, 3))
def poly_top(M, m, g, y, col=None, uvo=(0, 0)):           # 누운 다각형(위를 봄). y = 수 또는 함수(x, z)
    from ground import tris, geoms
    t = ts(m)
    for q in geoms(g, .01):
        V, T = tris(q)
        if not len(T): continue
        Y = np.full(len(V), y) if not callable(y) else y(V[:, 0], V[:, 1]); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; s_ = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); T = np.where((s_ > 0)[:, None], T[:, [0, 2, 1]], T)
        M.add(m, np.column_stack([V[:, 0], Y, V[:, 1]]), np.column_stack([(V[:, 0] - uvo[0]) / t[0], (V[:, 1] - uvo[1]) / t[1]]), _c(col), T)
def ring_walls(M, m, g, y0, y1, col=None, skip=None):     # 다각형 둘레 벽(밖을 봄)
    from ground import geoms
    from shapely.geometry.polygon import orient
    for q in geoms(g, .01):
        q = orient(q, 1.)
        for R_ in [q.exterior] + list(q.interiors):
            C_ = list(R_.coords)
            for a, b in zip(C_, C_[1:]):
                if hypot(b[0] - a[0], b[1] - a[1]) < .02: continue
                F = wall(M, b, a, y0); F.face(m, 0, F.L, 0, y1 - y0, col=col)
def wall(M, a, b, y=0.):                                  # a→b: 밖에서 볼 때 왼→오른쪽
    F = Frame(M, (a[0], y, a[1]), (b[0] - a[0], b[1] - a[1])); F.L = hypot(b[0] - a[0], b[1] - a[1]); return F
# ── 나무(.claude/CLAUDE.md 나무 규칙: 덩어리 2개 20면체, 소나무 원뿔 3단 5면) ──
_t = (1 + 5 ** .5) / 2; ICV = np.array([(-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1)]) / hypot(1, _t)
ICF = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
def blob(M, x, y, z, rx, ry, rz, c0, c1, r): a = r.random() * 6.3; V = ICV @ np.array([(cos(a), 0, sin(a)), (0, 1, 0), (-sin(a), 0, cos(a))]); k = (V[:, 1:2] + 1) / 2; M.add('leaf', V * (rx, ry, rz) + (x, y, z), V[:, :2] * .5 * rx, np.array(lin(c0)) * (1 - k) + np.array(lin(c1)) * k, ICF)
GREENS = ('#6f8f3e', '#7a9a44', '#5f8438', '#86a04c', '#64883f')
def tree(M, x, y, z, h, rd, r, kind='round'):
    F = Frame(M, (x, y, z), (1, 0)); c = r.choice(GREENS) if kind == 'round' else {'gink': '#d8b03c', 'fall': r.choice(('#b5532f', '#c98a3a', '#d98fa6'))}.get(kind, '#4f6f38')
    if kind == 'pine':
        F.cyl('bark', 0, 0, -.4, h * .5, h * .024, h * .016, 5, cap=False)
        for a, b, k in ((.34, .66, 1), (.54, .84, .8), (.72, 1, .56)): q = r.random() * 6; F.M.add('leaf', [F.p(cos(q + i * 1.2566) * rd * k, h * a, sin(q + i * 1.2566) * rd * k) for i in range(5)] + [F.p(0, h * b, 0)], [(i * .4, 0) for i in range(5)] + [(1, 1)], np.array([lin('#2f4a2c')] * 5 + [lin('#5f8048')]), [(i, 5, (i + 1) % 5) for i in range(5)] + [(0, 1, 2), (0, 2, 3), (0, 3, 4)])
        return
    F.cyl('bark', 0, 0, -.4, h * .58, h * .022, h * .013, 5, cap=False); blob(M, x, y + h * .62, z, rd, rd * .84, rd, shade(c, .5), c, r); blob(M, x + rd * .24, y + h * .86, z - rd * .18, rd * .7, rd * .6, rd * .7, shade(c, .66), shade(c, 1.14), r)
def shrub(M, x, y, z, rd, h, r, c=None): c = c or r.choice(('#5d7f38', '#6b8a3f', '#4f7236')); blob(M, x, y + h * .42, z, rd, h * .58, rd, shade(c, .5), c, r)
# ── 세워 둔 차 ──
CARC = ('#f2f3f2', '#e8eae9', '#c9cdd0', '#8d9298', '#3b3e43', '#202226', '#2b3a55', '#7b2b2b', '#f4f4f2', '#55595e')
def car(M, x, y, z, a, r):
    F = Frame(M, (x, y, z), (cos(a), sin(a))); c = r.choice(CARC); L_, W_ = r.uniform(4.3, 4.8), 1.8; suv = r.random() < .45; H_ = 1.62 if suv else 1.42; b = .92 if suv else .82; u = L_ / 2; w = W_ / 2
    F.box('carp', -u, u, .28, b, -w, w, c, 'flrtb'); F.box('dark', -u + .1, u - .1, .12, .3, -w + .08, w - .08, '#17181a', 'flrb')
    p0, p1 = (-u + (.1 if suv else .55), u - 1.25), (-u + (.45 if suv else 1.2), u - 2.0); k = w - .16
    B = [(p0[0], b, w - .04), (p0[1], b, w - .04), (p1[1], H_, k), (p1[0], H_, k)]; D_ = [(v[0], v[1], -v[2]) for v in B]
    F.quad('carg', *B, col='#2a3238'); F.quad('carg', D_[1], D_[0], D_[3], D_[2], col='#2a3238'); F.quad('carg', B[1], D_[1], D_[2], B[2], col='#39444c'); F.quad('carg', D_[0], B[0], B[3], D_[3], col='#2f383f'); F.quad('carp', B[3], B[2], D_[2], D_[3], col=c)
    for ux in (-u + .85, u - .85):
        for s_ in (1, -1): F.quad('dark', *[(ux + s_ * q[0], q[1], s_ * (w + .01)) for q in ((-.32, .02), (.32, .02), (.32, .64), (-.32, .64))], col='#1b1c1e')
    for s_ in (1, -1): F.quad('carp', *[(u + .01, q[1], -s_ * q[0]) for q in ((w - .5, .55), (w - .1, .55), (w - .1, .72), (w - .5, .72))][:: s_], col='#dfe6ea'); F.quad('carp', *[(-u - .01, q[1], s_ * q[0]) for q in ((w - .42, .55), (w - .08, .55), (w - .08, .75), (w - .42, .75))][:: s_], col='#a3262a')
plain('carp', .35, .2); plain('carg', .2, .1); plain('dark', .9); plain('paint', .85); plain('metal', .45, .5); plain('steel', .5, .35); plain('line', .8); plain('conc0', .92); plain('lamp', .4, emis=.0)

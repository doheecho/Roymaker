# 모양 만들기 도구: 재질별로 사각형·삼각형을 모아 GLB로 쓴다. 좌표는 모델 m(x 동, y 위, z 남), 원점 = raw (OX, OZ, D0)
import struct, io, random
import mapbox_earcut as earcut
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from ground import *
FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; FK = '/usr/share/fonts/opentype/noto/NotoSansCJK-Black.ttc'; FM = '/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc'; FS = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def font(p, s): return ImageFont.truetype(p, int(s), index=1)
TEX = {}                                                  # 이름 → (그림, (가로 m, 세로 m))
PROP = {}                                                 # 이름 → dict(rough, metal, alpha, emis, two)
def hx(c): c = c.lstrip('#'); c = ''.join(q * 2 for q in c) if len(c) == 3 else c; return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
def lin(c):
    if isinstance(c, str): c = [v / 255 for v in hx(c)]
    return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)
def mul(c, k): r, g, b = hx(c); return '#%02x%02x%02x' % tuple(int(max(0, min(255, v * k))) for v in (r, g, b))
class Mesh:
    def __init__(s, seed=1): s.G = {}; s.r = random.Random(seed)
    def _g(s, m): return s.G.setdefault(m, [[], [], [], [], 0])      # 위치·법선·uv·색 조각, 꼭짓점 수(사각형은 네 점씩)
    def quads(s, m, P, uv=None, col=None):                # P: (n,4,3) 반시계, uv: (n,4,2)
        P = np.asarray(P, np.float32).reshape(-1, 4, 3)
        if not len(P): return
        n = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); l = np.linalg.norm(n, axis=1); k = l > 1e-7; P, n, l = P[k], n[k], l[k]
        if not len(P): return
        n = n / l[:, None]; g = s._g(m)
        if uv is None:
            tw, th = TEX[m][1] if m in TEX else (1, 1); a = np.linalg.norm(P[:, 1] - P[:, 0], axis=1) / tw; b = np.linalg.norm(P[:, 2] - P[:, 1], axis=1) / th; z = np.zeros_like(a); uv = np.stack([np.stack([z, b], 1), np.stack([a, b], 1), np.stack([a, z], 1), np.stack([z, z], 1)], 1)
        else: uv = np.broadcast_to(np.asarray(uv, np.float32), (len(k), 4, 2))[k]
        c = np.array(lin(col) if isinstance(col, str) else (col or (1, 1, 1)), np.float32); g[0].append(P.reshape(-1, 3)); g[1].append(np.repeat(n, 4, 0).astype(np.float32)); g[2].append(np.asarray(uv, np.float32).reshape(-1, 2)); g[3].append(np.broadcast_to(c, (len(P) * 4, 3)).astype(np.float32)); g[4] += len(P) * 4
    def q(s, m, a, b, c, d, col=None, uv=None): s.quads(m, [(a, b, c, d)], None if uv is None else [uv], col)
    def tris(s, m, T, uv=None, col=None, nrm=None):       # T: (n,3,3) → 점 셋을 사각형(마지막 점 겹침)으로
        T = np.asarray(T, np.float32).reshape(-1, 3, 3)
        if not len(T): return
        n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1); k = l > 1e-9; T, n, l = T[k], n[k], l[k]
        if not len(T): return
        t = s.G.setdefault(m + '|t', [[], [], [], [], 0]); n = np.repeat(n / l[:, None], 3, 0) if nrm is None else np.asarray(nrm, np.float32).reshape(-1, 3, 3)[k].reshape(-1, 3)
        uv = np.zeros((len(T) * 3, 2), np.float32) if uv is None else np.asarray(uv, np.float32).reshape(-1, 3, 2)[k].reshape(-1, 2); c = np.array(lin(col) if isinstance(col, str) else (col or (1, 1, 1)), np.float32) if not isinstance(col, np.ndarray) else np.repeat(np.repeat(col[None], 1, 0), len(T) * 3, 0)
        t[0].append(T.reshape(-1, 3)); t[1].append(n.astype(np.float32)); t[2].append(uv); t[3].append(np.broadcast_to(c, (len(T) * 3, 3)).astype(np.float32)); t[4] += len(T) * 3
    # ── 다각형(raw 좌표) 바닥 ──
    def flat(s, m, g, y, col=None, up=True, rot=0., loc=False):      # 평평한 면. loc=True면 모델 m 좌표
        tw, th = TEX[m][1] if m in TEX else (1, 1); cs, sn = cos(rot), sin(rot)
        for p in geoms(g, .002):
            rings = [np.array(p.exterior.coords)[:-1]] + [np.array(i.coords)[:-1] for i in p.interiors]; V = np.vstack(rings)[:, :2]; idx = earcut.triangulate_float64(V, np.cumsum([len(r) for r in rings]).astype(np.uint32)).reshape(-1, 3)
            if not len(idx): continue
            if not loc: V = np.c_[X(V[:, 0]), Z(V[:, 1])]
            yy = np.full(len(V), y) if np.isscalar(y) else y(V[:, 0] * S + OX, V[:, 1] * S + OZ); W = np.c_[V[:, 0], yy, V[:, 1]]; T = W[idx]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])[:, 1]; f = (n < 0) if up else (n > 0); T[f] = T[f][:, ::-1]; u = np.stack([(T[..., 0] * cs - T[..., 2] * sn) / tw, (T[..., 0] * sn + T[..., 2] * cs) / th], -1); s.tris(m, T, u, col)
    def wall(s, m, pts, y0, y1, col=None, closed=False, out=True, uvh=True):      # 세로 벽(모델 m). 점이 시계 반대(위에서 보아)면 바깥을 본다
        P = [tuple(p[:2]) for p in pts]; P = P + [P[0]] if closed else P; tw, th = TEX[m][1] if m in TEX else (1, 1); d = 0; Q_, U = [], []
        for a, b in zip(P, P[1:]):
            l = hypot(b[0] - a[0], b[1] - a[1])
            if l < 1e-4: continue
            ya, yb = (y0, y0) if np.isscalar(y0) else (y0(*a), y0(*b)); ta, tb = (y1, y1) if np.isscalar(y1) else (y1(*a), y1(*b)); q = [(a[0], ya, a[1]), (b[0], yb, b[1]), (b[0], tb, b[1]), (a[0], ta, a[1])]; u = [(d / tw, -ya / th), ((d + l) / tw, -yb / th), ((d + l) / tw, -tb / th), (d / tw, -ta / th)]; d += l
            if not out: q, u = q[::-1], u[::-1]
            Q_.append(q); U.append(u)
        s.quads(m, Q_, U, col)
    def prism(s, mw, mt, g, y0, y1, cw=None, ct=None, loc=True, bottom=False):    # 기둥꼴(다각형을 y0~y1로 세움)
        for p in geoms(g, .01):
            p = shapely.geometry.polygon.orient(p, -1); f = (lambda c: c) if loc else (lambda c: [(X(x), Z(z)) for x, z in c]); s.wall(mw, f(list(p.exterior.coords)[:-1]), y0, y1, cw, closed=True)
            for i in p.interiors: s.wall(mw, f(list(i.coords)[:-1]), y0, y1, cw, closed=True)
            s.flat(mt, p, y1, ct, loc=loc)
            if bottom: s.flat(mt, p, y0, ct, up=False, loc=loc)
    def box(s, m, c, u, l, w, y0, y1, col=None, top=None, faces='nsewt', v0=None):        # 가운데 c(x,z), 길이 방향 단위벡터 u
        u = np.array(u, float); n = np.array((-u[1], u[0])); c = np.array(c, float); q = lambda a, b, y: (c[0] + u[0] * a + n[0] * b, y, c[1] + u[1] * a + n[1] * b); A, B = l / 2, w / 2; F = []
        if 's' in faces: F.append((q(-A, B, y0), q(A, B, y0), q(A, B, y1), q(-A, B, y1)))
        if 'n' in faces: F.append((q(A, -B, y0), q(-A, -B, y0), q(-A, -B, y1), q(A, -B, y1)))
        if 'e' in faces: F.append((q(A, B, y0), q(A, -B, y0), q(A, -B, y1), q(A, B, y1)))
        if 'w' in faces: F.append((q(-A, -B, y0), q(-A, B, y0), q(-A, B, y1), q(-A, -B, y1)))
        s.quads(m, F, None, col)
        if 't' in faces: s.quads(top or m, [(q(-A, B, y1), q(A, B, y1), q(A, -B, y1), q(-A, -B, y1))], None, col)
        if 'b' in faces: s.quads(m, [(q(-A, -B, y0), q(A, -B, y0), q(A, B, y0), q(-A, B, y0))], None, col)
    def bar(s, m, a, b, w, col=None, h=None):             # 네모 막대
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d)
        if l < 1e-6: return
        d /= l; r = np.cross(d, (0, 1, 0)); k = np.linalg.norm(r); r = np.array((1., 0, 0)) if k < 1e-3 else r / k; v = np.cross(r, d); w2, h2 = w / 2, (h or w) / 2; q = [r * w2 + v * h2, -r * w2 + v * h2, -r * w2 - v * h2, r * w2 - v * h2]; s.quads(m, [(a + q[i], a + q[(i + 1) % 4], b + q[(i + 1) % 4], b + q[i]) for i in range(4)], None, col)
    def cyl(s, m, x, z, y0, y1, r0, r1=None, n=8, col=None, cap=True):
        r1 = r0 if r1 is None else r1; t = np.linspace(0, 2 * pi, n + 1); P = lambda r, y: np.c_[x + np.cos(t) * r, np.full(n + 1, y), z - np.sin(t) * r]; a, b = P(r0, y0), P(r1, y1); s.quads(m, np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1), None, col)
        if cap and r1 > .02: s.tris(m, np.stack([b[:-1], b[1:], np.broadcast_to((x, y1, z), (n, 3))], 1), None, col)
    def ribbon(s, m, line, w, y, col=None, lift=0., th=0., o=0.):      # 선을 따라가는 띠(line: 모델 m LineString, y: 높이 함수(거리) 또는 수)
        L = line.length; n = max(1, int(L / 2.5)); d = np.unique(np.r_[np.linspace(0, L, n + 1), [line.project(Point(p)) for p in line.coords]]); P = np.array([line.interpolate(v).coords[0][:2] for v in d]); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; N = np.c_[-t[:, 1], t[:, 0]]; yy = (np.full(len(d), y) if np.isscalar(y) else np.asarray(y(d), float)) + lift; R_, L_ = P + N * (o + w / 2), P + N * (o - w / 2); tw, tl = TEX[m][1] if m in TEX else (1, 1); f = lambda Q, k=0: np.c_[Q[:, 0], yy + k, Q[:, 1]]; a, b = f(R_), f(L_)
        uv = np.stack([np.c_[np.full(len(d) - 1, w / tw), d[:-1] / tl], np.c_[np.full(len(d) - 1, w / tw), d[1:] / tl], np.c_[np.zeros(len(d) - 1), d[1:] / tl], np.c_[np.zeros(len(d) - 1), d[:-1] / tl]], 1); s.quads(m, np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1), uv, col)
        if th: c_, e = f(R_, -th), f(L_, -th); s.quads(m, np.stack([c_[:-1], c_[1:], a[1:], a[:-1]], 1), None, col); s.quads(m, np.stack([e[1:], e[:-1], b[:-1], b[1:]], 1), None, col); s.quads(m, np.stack([e[:-1], e[1:], c_[1:], c_[:-1]], 1), None, col)
    # ── 나무(저장소 나무 규칙: 20면 덩어리 2개, 소나무·메타세쿼이아는 옆 5면 원뿔) ──
    def blob(s, x, y, z, rx, ry, rz, col):
        j = np.array([1 + s.r.uniform(-.16, .16) for _ in range(12)])[:, None]; P = ICO_V * j * (rx, ry, rz) + (x, y, z); T = P[ICO_F]; n = ICO_V[ICO_F]; c = np.array(lin(col)); sh = (.66 + .5 * (ICO_V[:, 1] * .5 + .5))[ICO_F].reshape(-1, 1); t = s.G.setdefault('leaf|t', [[], [], [], [], 0]); t[0].append(T.reshape(-1, 3).astype(np.float32)); t[1].append(n.reshape(-1, 3).astype(np.float32)); t[2].append((T.reshape(-1, 3)[:, [0, 1]] / 2).astype(np.float32)); t[3].append((c * sh).astype(np.float32)); t[4] += 60
    def tree(s, x, z, y, k='round', h=8., col=None):      # x, z 모델 m
        r = s.r; h *= r.uniform(.85, 1.2)
        if k in ('round', 'maple', 'cherry'): c = col or {'round': r.choice(GREENS), 'maple': r.choice(['#b0562f', '#a8472f', '#c07a35']), 'cherry': '#e9b9c6'}[k]; s.cyl('paint', x, z, y - .2, y + h * .5, .022 * h + .05, .014 * h + .03, 5, '#6b5a49', False); a = r.uniform(0, 6.28); s.blob(x, y + h * .68, z, h * .33, h * .29, h * .33, c); s.blob(x + cos(a) * h * .15, y + h * .52, z + sin(a) * h * .15, h * .24, h * .2, h * .24, mul(c, .93))
        elif k == 'ginkgo': c = col or r.choice(['#a3bb4c', '#8fb04a', '#79a045']); s.cyl('paint', x, z, y - .2, y + h * .45, .22, .13, 5, '#6b5a49', False); s.blob(x, y + h * .42, z, h * .2, h * .21, h * .2, c); s.blob(x, y + h * .72, z, h * .135, h * .28, h * .135, c)
        else:
            c = col or (r.choice(['#4d7a45', '#456f45', '#5a8350']) if k == 'pine' else r.choice(['#6f9a4a', '#7ba350', '#658f45'])); s.cyl('paint', x, z, y - .2, y + h * .5, .2, .12, 5, '#7a5a44', False); tw = r.random() * 6
            for rr, a, b in (((.235, .3, .62), (.18, .5, .82), (.12, .72, 1.02)) if k == 'pine' else ((.17, .16, .62), (.13, .42, .86), (.085, .68, 1.06))):
                t = np.arange(6) * 2 * pi / 5 + tw; P = np.c_[x + rr * h * np.cos(t), np.full(6, y + h * a), z - rr * h * np.sin(t)]; top = (x, y + h * b, z); s.tris('leaf', [(P[i], P[i + 1], top) for i in range(5)], [((0, 0), (1, 0), (.5, 1))] * 5, c); s.tris('leaf', [(P[i + 1], P[i], (x, y + h * a + .1, z)) for i in range(5)], None, mul(c, .6))
    def bush(s, x, z, y, r=.8, col=None): s.blob(x, y + r * .42, z, r * 1.25, r * .8, r * 1.25, col or s.r.choice(['#5f8a3c', '#6d9a43', '#4f7a38']))
    def save(s, path, root):
        J = dict(asset=dict(version='2.0', generator='make_seoulsup'), extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp'], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=root, children=[])], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[], buffers=[]); B = bytearray(); tot = 0
        def view(b, tg=None):
            while len(B) % 4: B.append(0)
            v = dict(buffer=0, byteOffset=len(B), byteLength=len(b)); tg and v.update(target=tg); B.extend(b); J['bufferViews'].append(v); return len(J['bufferViews']) - 1
        def acc(a, t, ct, tg, norm=False): a = np.ascontiguousarray(a); d = dict(bufferView=view(a.tobytes(), tg), componentType=ct, count=len(a), type=t); t == 'VEC3' and ct == 5126 and d.update(min=a.min(0).tolist(), max=a.max(0).tolist()); norm and d.update(normalized=True); J['accessors'].append(d); return len(J['accessors']) - 1
        for m in sorted({k.split('|')[0] for k in s.G}, key=lambda k: (PROP.get(k, {}).get('alpha') == 'BLEND', k)):
            A = [s.G.get(m), s.G.get(m + '|t')]; V = [[], [], [], []]; I = []; o = 0
            for j, g in enumerate(A):
                if not g or not g[4]: continue
                for i in range(4): V[i].append(np.concatenate(g[i]))
                if j == 0: b = np.arange(0, g[4], 4, dtype=np.uint32)[:, None]; I.append((b + np.array([[0, 1, 2, 0, 2, 3]], np.uint32)).ravel() + o)
                else: I.append(np.arange(g[4], dtype=np.uint32) + o)
                o += g[4]
            if not I: continue
            P, N, U, C_ = [np.concatenate(v) for v in V]; I = np.concatenate(I); pr = PROP.get(m, {}); M = dict(name=m, pbrMetallicRoughness=dict(metallicFactor=pr.get('metal', 0), roughnessFactor=pr.get('rough', .88)))
            if m in TEX:
                b = io.BytesIO(); TEX[m][0].save(b, 'WEBP', quality=90); J['images'].append(dict(bufferView=view(b.getvalue()), mimeType='image/webp', name=m)); J['textures'].append(dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); M['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(J['textures']) - 1)
            if pr.get('alpha'): M.update(alphaMode=pr['alpha']); pr['alpha'] == 'MASK' and M.update(alphaCutoff=.45)
            if 'op' in pr: M['pbrMetallicRoughness']['baseColorFactor'] = [1, 1, 1, pr['op']]
            if pr.get('two'): M['doubleSided'] = True
            if pr.get('emis'): M['emissiveFactor'] = [pr['emis']] * 3; m in TEX and M.update(emissiveTexture=dict(M['pbrMetallicRoughness']['baseColorTexture']))
            J['materials'].append(M); at = dict(POSITION=acc(P, 'VEC3', 5126, 34962), NORMAL=acc(N, 'VEC3', 5126, 34962))
            if m in TEX: at['TEXCOORD_0'] = acc(U, 'VEC2', 5126, 34962)
            if C_.min() < .999: at['COLOR_0'] = acc(np.c_[np.round(np.clip(C_, 0, 1) * 65535), np.full(len(C_), 65535)].astype(np.uint16), 'VEC4', 5123, 34962, True)
            J['meshes'].append(dict(name=m, primitives=[dict(attributes=at, indices=acc(I, 'SCALAR', 5125, 34963), material=len(J['materials']) - 1)])); J['nodes'].append(dict(name=m, mesh=len(J['meshes']) - 1)); J['nodes'][0]['children'].append(len(J['nodes']) - 1); tot += len(I) // 3
        while len(B) % 4: B.append(0)
        if not J['images']: [J.pop(k) for k in ('images', 'textures', 'samplers', 'extensionsUsed', 'extensionsRequired')]
        J['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(J, ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B)); print(os.path.basename(path), f'{len(B) / 1e6:.1f}MB', '삼각형', tot, flush=True)
_t = (1 + 5 ** .5) / 2; ICO_V = np.array([(-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1)]) / hypot(1, _t)
ICO_F = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
GREENS = ['#7ea64a', '#6d9a43', '#8db352', '#5f8b3e', '#9cbb4e']
# ══ 무늬 ══
RS = np.random.RandomState(7)
def _noise(n, s, seed=0): a = np.random.RandomState(seed).randn(n, n); return nd.gaussian_filter(a, s, mode='wrap') * (s * 3.5 if s else 1)
def _im(a): return Image.fromarray(np.uint8(np.clip(a, 0, 255)))
def _base(n, c, amps, seed): a = np.ones((n, n, 3)) * np.array(hx(c) if isinstance(c, str) else c, float); return a + sum(_noise(n, s, seed + i)[..., None] * k for i, (s, k) in enumerate(amps))
def tex(k, im, size, **p): TEX[k] = (im, size); PROP[k] = p
def _grass(seed, c, c2):
    a = _base(1024, c, [(0, 9), (1.2, 7), (40, 10)], seed); r = np.random.RandomState(seed); im = _im(a); d = ImageDraw.Draw(im)
    for _ in range(9000): x, y = r.randint(0, 1024, 2); t = r.randint(-26, 30); q = [max(0, min(255, v + t)) for v in hx(c2)]; d.line((x, y, x + r.randint(-4, 5), y - r.randint(4, 12)), fill=tuple(q), width=1)
    return im
tex('grass', _grass(3, '#6f8f4a', '#7c9c52'), (7, 7)); tex('forest', _grass(5, '#5d6e3c', '#6d7f45'), (8, 8))
def _sand(c, seed): a = _base(1024, c, [(0, 7), (2, 5), (60, 7)], seed); r = np.random.RandomState(seed); im = _im(a); d = ImageDraw.Draw(im); [d.point((x, y), fill=tuple(int(v * k) for v in hx(c))) for x, y, k in zip(r.randint(0, 1024, 9000), r.randint(0, 1024, 9000), r.uniform(.72, 1.08, 9000))]; return im
tex('path', _sand('#cdbb9a', 11), (8, 8)); tex('dirt', _sand('#b89f7a', 12), (8, 8)); tex('asphalt', _im(_base(1024, '#55575a', [(0, 8), (1.5, 5), (70, 5)], 14)), (8, 8)); tex('conc', _im(_base(1024, '#b9b6ae', [(0, 4), (3, 4), (80, 7)], 15)), (8, 8))
def _pav(c, w, h, off, seed, joint='#8d8a84', n=1024, var=9, dark=0.):
    r = random.Random(seed); im = _im(_base(n, c, [(0, 4), (30, 3)], seed)); ov = np.asarray(im, float).copy(); 
    for j in range(0, n, h):
        o = (j // h % 2) * off
        for i in range(-w, n + w, w):
            t = r.uniform(-var, var) - (34 if r.random() < dark else 0); x0, x1 = (i + o), (i + o + w); 
            for a, b in ((x0, x1), (x0 + n, x1 + n)) if x0 < 0 else ((x0, x1),): ov[j:j + h, max(0, a):max(0, min(n, b))] += t
    im = _im(ov); d = ImageDraw.Draw(im); [d.line((0, y, n, y), fill=hx(joint), width=2) for y in range(0, n, h)]; [d.line((x + (j // h % 2) * off, j, x + (j // h % 2) * off, j + h), fill=hx(joint), width=2) for j in range(0, n, h) for x in range(0, n + 1, w)]; return im
tex('paver', _pav('#b7b2a8', 128, 64, 64, 21), (4.8, 4.8)); tex('paverg', _pav('#a3a5a4', 64, 64, 0, 22, '#7d7f7e', dark=.12), (4.8, 4.8)); tex('paverr', _pav('#a4604c', 64, 32, 32, 23, '#7c4a3c'), (3.2, 3.2)); tex('granite', _pav('#cfcbc2', 256, 128, 128, 24, '#a29e95'), (9.6, 9.6)); tex('deck', _pav('#9a7350', 1024, 42, 0, 25, '#5f452e', var=14), (4, 4)); tex('lot', _pav('#a8a7a2', 256, 256, 0, 26, '#8b8a86', var=5), (8, 8)); tex('grasscrete', _pav('#8f9a80', 64, 64, 32, 27, '#6f7a5a', dark=.3), (4, 4))
def _brick(c, seed, joint='#b9aa98', bw=64, bh=24, var=20, n=1024, mix=()):
    r = random.Random(seed); im = Image.new('RGB', (n, 1008 if bh == 24 else n), hx(joint)); d = ImageDraw.Draw(im); H_ = im.size[1]
    for j in range(0, H_, bh):
        for i in range(-bw, n + bw, bw): o = (j // bh % 2) * bw // 2; t = r.uniform(-var, var); b = hx(r.choice(mix)) if mix and r.random() < .45 else hx(c); d.rectangle((i + o + 2, j + 2, i + o + bw - 2, j + bh - 2), fill=tuple(int(max(0, min(255, v + t))) for v in b))
    return _im(np.asarray(im, float) + np.random.RandomState(seed).randn(H_, n, 1) * 5)
BR = dict(br_red=('#a5503a', '#b7a595', ['#8f4230', '#b25d44']), br_org=('#b9623c', '#c2ae98', ['#a85632', '#c87048']), br_brn=('#7f5442', '#9c8b7c', ['#6d4536', '#8d6350']), br_drk=('#54423c', '#80746c', ['#463733', '#62504a']), br_tan=('#b79a78', '#a8977f', ['#a88a68', '#c4a988']), br_wht=('#d9d5cb', '#c4bfb4', ['#cfcabf', '#e2dfd6']), br_gry=('#8b8a87', '#a9a7a2', ['#7c7b79', '#989693']))
for i, (k, (c, j, mx)) in enumerate(BR.items()): tex(k, _brick(c, 40 + i, j, mix=mx), (3.4, 3.35))
tex('stucco', _im(_base(512, '#e9e7e1', [(0, 5), (1.5, 4), (60, 4)], 61)), (4, 4)); tex('pconc', _im(_base(1024, '#a9a8a4', [(0, 4), (4, 4), (90, 8)], 62)), (6, 6))
def _panel(c, w, h, seed, j='#8f9397', n=1024, var=4): a = _pav(c, w, h, 0, seed, j, n, var); return a
tex('panelw', _panel('#e6e8e8', 256, 128, 63, '#b9bdbf'), (6, 6)); tex('paneld', _panel('#4b4f55', 256, 128, 64, '#33363a'), (6, 6)); tex('tilew', _pav('#dfe3e4', 32, 32, 0, 65, '#b6bcbe', var=7), (3.2, 3.2)); tex('stone', _pav('#b3ab9b', 170, 85, 85, 66, '#857d6f', var=14), (5, 5))
def _rubble(seed): 
    r = np.random.RandomState(seed); P = r.rand(90, 2) * 512; y, x = np.mgrid[0:512, 0:512]; o1 = np.full((512, 512), 1e9); o2 = o1.copy(); k = np.zeros((512, 512), int)
    for i, p in enumerate(P):
        dx = np.abs(x - p[0]); dy = np.abs(y - p[1]); d = np.hypot(np.minimum(dx, 512 - dx), np.minimum(dy, 512 - dy) * 1.3); m = d < o1; o2 = np.where(m, o1, np.minimum(o2, d)); k[m] = i; o1 = np.minimum(o1, d)
    t = r.randint(-26, 22, 90)[k]; a = np.stack([150 + t, 142 + t, 128 + t], -1).astype(float); a[(o2 - o1) < 6] = (92, 88, 78); return _im(a + r.randn(512, 512, 1) * 5)
tex('rubble', _rubble(5), (3.2, 3.2)); tex('roofg', _im(_base(512, '#5f8f74', [(0, 5), (3, 5), (50, 9)], 71)), (6, 6)); tex('roofw', _im(_base(512, '#c9c9c4', [(0, 5), (3, 6), (50, 10)], 72)), (6, 6))
def _ribs(c, n=256, k=32, seed=1): a = np.ones((n, n, 3)) * np.array(hx(c), float); t = np.cos(np.arange(n) * 2 * pi / k); a *= (1 + .1 * t)[None, :, None]; return _im(a + np.random.RandomState(seed).randn(n, n, 1) * 3)
tex('metal', _ribs('#ffffff'), (2.4, 2.4)); tex('tile', _ribs('#ffffff', 256, 64, 3), (1.6, 1.6))
# 유리: 하늘과 구름이 비친 그림(색은 꼭짓점 색으로)
def _glass():
    n = 1024; A = sum(_noise(n, s, 80 + i) * s ** .15 for i, s in enumerate((90, 45, 22, 11))); A = (A - A.mean()) / A.std(); c = np.clip(A * .35 + .2, 0, 1)[..., None]; g = (.5 - .5 * np.cos(np.linspace(0, 2 * pi, n)))[:, None, None]; sky = np.array([176, 205, 232]) * (1 - g * .22); return _im(sky * (1 - c * .7) + np.array([250, 252, 255]) * c * .7)
tex('glass', _glass(), (40, 40), rough=.28)
tex('water', _im(_base(512, '#5c7f7a', [(2, 5), (8, 7), (40, 8)], 90)), (12, 12), rough=.15)
def _inside(seed, wall, floor, ceil, goods):              # 가게 안 그림
    r = random.Random(seed); W_, H_ = 768, 448; im = Image.new('RGB', (W_, H_), hx(wall)); d = ImageDraw.Draw(im); hy, fy = 120, 360; d.rectangle((0, 0, W_, hy), fill=hx(ceil)); d.rectangle((0, fy, W_, H_), fill=hx(floor))
    for _ in range(16): x = r.uniform(0, W_); y = r.uniform(20, hy - 10); d.ellipse((x - 9, y - 4, x + 9, y + 4), fill=(255, 250, 226))
    for i in range(4): x = 20 + i * 190 + r.uniform(-20, 20); d.rectangle((x, 175, x + 150, 345), fill=hx(mul(wall, .7))); [[d.rectangle((x + 8 + u * 20, 185 + v * 38, x + 22 + u * 20, 212 + v * 38), fill=hx(r.choice(goods))) for u in range(7)] for v in range(4)]
    d.rectangle((W_ * .3, 290, W_ * .68, 385), fill=hx(mul(floor, .62))); d.rectangle((W_ * .29, 282, W_ * .69, 292), fill=hx('#e6ded0'))
    for i in range(4): x = W_ * .34 + i * 62; d.line((x, 0, x, 150), fill=(40, 38, 36), width=2); d.ellipse((x - 14, 145, x + 14, 173), fill=(255, 224, 160))
    im = im.filter(ImageFilter.GaussianBlur(1.3)); g = Image.new('RGB', im.size, (178, 200, 214)); im = Image.blend(im, g, .13); d = ImageDraw.Draw(im); d.polygon([(40, 0), (150, 0), (20, H_), (0, H_), (0, 120)], fill=(176, 190, 198)); return im
for i, q in enumerate([(1, '#7a5a3e', '#5a4636', '#3f332a', ['#e8d8b8', '#c8a070', '#8a5a3a', '#d8403a', '#f0f0ea']), (2, '#e6e2d6', '#c9c4b8', '#f4f2ea', ['#d8403a', '#f0c030', '#3a8ad0', '#4aa85a', '#e8a0b0']), (3, '#3a3834', '#55504a', '#26241f', ['#c8b890', '#e8e4da', '#9a7a50', '#6a8a6a']), (4, '#d4c4ac', '#a88e6e', '#efe8da', ['#5a7a5a', '#c86a4a', '#e8d0a0', '#7a5a8a', '#f4f0e8'])]): tex(f'shop{i}', _inside(*q), (5, 3), rough=.4)
TEX['paint'] = (Image.new('RGB', (4, 4), (255, 255, 255)), (1, 1)); TEX.pop('paint'); PROP['paint'] = dict(rough=.8); PROP['leaf'] = dict(rough=.95); PROP['metalp'] = dict(rough=.45, metal=.35)

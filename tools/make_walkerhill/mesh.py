# 작은 GLB 만들기 도구. 좌표는 게임 raw로 받고 쓸 때 모델 원점 기준 m(raw/1.56)로 바꾼다. 재질 하나 = 메시 하나
import json, struct, sys, os, numpy as np, mapbox_earcut as ec, random
from math import *
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from shapely.geometry import Polygon
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_theater')); import importlib.util
_s = importlib.util.spec_from_file_location('tmesh', os.path.join(os.path.dirname(os.path.abspath(__file__)), '../make_theater/mesh.py')); tm = importlib.util.module_from_spec(_s); _s.loader.exec_module(tm)
S = 1.56; V = lambda *a: np.array(a, float)
hexc = lambda h: [(int(h[i:i + 2], 16) / 255) ** 2.2 for i in (1, 3, 5)]
def panel(w, h, c0, c1, line, nx, ny, lw=3, var=8, seed=1):        # 유리 커튼월 한 장: 칸마다 조금씩 다른 빛
    im = Image.new('RGB', (w, h)); d = ImageDraw.Draw(im); r = random.Random(seed)
    for j in range(ny):
        for i in range(nx): t = (i + j) / (nx + ny) * .5 + r.random() * .5; k = r.randint(-var, var); d.rectangle((i * w // nx, j * h // ny, (i + 1) * w // nx, (j + 1) * h // ny), fill=tuple(int(a + (b - a) * t) + k for a, b in zip(c0, c1)))
    for i in range(nx + 1): d.rectangle((i * w // nx - lw // 2, 0, i * w // nx + lw // 2, h), fill=line)
    for j in range(ny + 1): d.rectangle((0, j * h // ny - lw // 2, w, j * h // ny + lw // 2), fill=line)
    return im
def frit():                                                       # 비스타 아래쪽 물방울 무늬 유리
    im = panel(256, 256, (128, 190, 202), (166, 214, 222), (86, 128, 138), 2, 2, 3, 4, 5); d = ImageDraw.Draw(im)
    for j in range(16):
        for i in range(16): x, y = i * 16 + 8 + (j % 2) * 8, j * 16 + 8; d.ellipse((x - 4, y - 4, x + 4, y + 4), fill=(62, 132, 156))
    return im
def seam(c, d_, n=8): im = tm.noise(128, c, 3, 9); d = ImageDraw.Draw(im); [d.line((k, 0, k, 128), fill=d_, width=2) for k in range(0, 128, 128 // n)]; return im
def net(c, a, line): im = Image.new('RGBA', (64, 64), c + (a,)); d = ImageDraw.Draw(im); [d.line((k, 0, k, 64), fill=c + (line,)) for k in range(0, 64, 8)]; [d.line((0, k, 64, k), fill=c + (line,)) for k in range(0, 64, 8)]; return im
def water(): im = tm.noise(128, (88, 176, 206), 9, 4, 3); return im
def stripes(): im = Image.new('RGB', (128, 128), (122, 118, 112)); d = ImageDraw.Draw(im); [d.rectangle((k, 0, k + 20, 128), fill=(214, 206, 192)) for k in range(6, 128, 43)]; d.line((0, 64, 128, 64), fill=(160, 152, 140)); return im
def pave(c, j, n=4): im = tm.noise(128, c, 5, 21); d = ImageDraw.Draw(im); [(d.line((k, 0, k, 128), fill=j), d.line((0, k, 128, k), fill=j)) for k in range(0, 128, 128 // n)]; return im
# 이름: (그림, 무늬 한 장 크기 m, 거칠기, 금속, 겉모양)
TEX = dict(brick=(tm.bricks((168, 84, 54), (150, 122, 104), 5), 2.1, .9, 0), rbrick=(tm.bricks((150, 66, 48), (128, 100, 88), 6), 2.1, .9, 0), stone=(tm.stone(), 3, .95, 0), conc=(tm.conc(), 3, .9, 0), granite=(pave((206, 201, 192), (176, 170, 160), 2), 2.4, .85, 0), beige=(pave((196, 184, 164), (172, 160, 140), 4), 4, .9, 0),
    vglass=(panel(512, 512, (132, 190, 200), (186, 226, 230), (86, 128, 138), 4, 4, 5, 6), 8, .18, .25), bglass=(panel(512, 512, (76, 128, 176), (122, 176, 214), (48, 76, 100), 4, 4, 5, 6, 3), 8, .18, .25), frit=(frit(), 4, .3, .1), dglass=(panel(256, 256, (58, 72, 84), (108, 130, 142), (150, 150, 146), 2, 1, 6, 6, 8), 3, .25, .2), aglass=(panel(256, 256, (122, 164, 186), (172, 204, 216), (70, 82, 90), 2, 3, 4, 6, 9), 6, .2, .2),
    striproof=(stripes(), 12, .8, .1), seamw=(seam((226, 227, 224), (200, 202, 200)), 6, .7, .1), seamb=(seam((88, 74, 62), (66, 54, 46)), 4, .85, .05), seamg=(seam((98, 102, 106), (78, 82, 86)), 4, .8, .1), seamr=(seam((158, 84, 66), (128, 64, 50)), 3, .85, 0), teal=(seam((140, 196, 190), (118, 172, 166)), 5, .8, 0), greenf=(tm.noise(128, (118, 142, 92), 5, 31), 5, .95, 0),
    solar=(tm.solar(), 3, .3, .2), water=(water(), 9, .08, .1), deck=(pave((196, 166, 138), (168, 138, 112), 8), 4, .9, 0), pav=(pave((168, 164, 156), (144, 140, 132), 4), 4, .95, 0), rpav=(pave((168, 104, 82), (142, 86, 68), 8), 3, .95, 0), asph=(tm.noise(128, (84, 84, 86), 5, 12), 6, .97, 0), lawn=(tm.noise(128, (112, 138, 70), 9, 15, 1), 5, 1, 0), dry=(tm.noise(128, (176, 164, 112), 8, 16, 1), 5, 1, 0), turf=(tm.noise(128, (74, 112, 74), 5, 17), 6, 1, 0), dnet=(tm.noise(128, (52, 66, 72), 4, 18), 6, 1, 0),
    gnet=(net((30, 150, 104), 120, 200), 4, 1, 0), wnet=(net((226, 232, 238), 34, 92), 4, 1, 0), wood=(seam((132, 92, 62), (104, 70, 46), 8), 2, .9, 0))
class M:
    def __init__(s, o): s.o = V(*o); s.g = {}; s.extra = {}
    def _m(s, m): return s.g.setdefault(m, [[], [], [], [], []])
    def poly(s, m, P, uv=None, n=None, col=None):    # 볼록 다각형(바깥에서 볼 때 반시계)
        P = [np.asarray(p, float) for p in P]; g = s._m(m); nn = np.cross(P[1] - P[0], P[2] - P[0]) if n is None else np.asarray(n, float); nn = nn / (np.linalg.norm(nn) + 1e-12); k = len(g[0]); t = TEX[m][1] if m in TEX else 1
        if uv is None:
            u = np.array((nn[2], 0, -nn[0])) if abs(nn[1]) < .9 else V(1, 0, 0); u = u / (np.linalg.norm(u) + 1e-9); v = np.cross(nn, u) if abs(nn[1]) < .9 else V(0, 0, 1); v = v if abs(nn[1]) >= .9 else (v if v[1] > 0 else -v); uv = [((p @ u) / S / t, -(p @ v) / S / t if abs(nn[1]) < .9 else (p @ v) / S / t) for p in P]
        g[0] += [(p - s.o) / S for p in P]; g[1] += [nn] * len(P); g[2] += list(uv); g[3] += [i for j in range(1, len(P) - 1) for i in (k, k + j, k + j + 1)]; g[4] += [hexc(col) if isinstance(col, str) else (col or (1, 1, 1))] * len(P)
    def quad(s, m, a, b, c, d, **k): s.poly(m, (a, b, c, d), **k)
    def flat(s, m, poly, y, up=True, col=None, f=None):   # 수평면(f를 주면 높이 함수)
        for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
            if g.geom_type != 'Polygon' or g.area < .05: continue
            rings = [list(g.exterior.coords)[:-1]] + [list(i.coords)[:-1] for i in g.interiors]; P = np.array([p[:2] for r in rings for p in r], float); e = np.cumsum([len(r) for r in rings]).astype(np.uint32)
            for t in ec.triangulate_float64(P, e).reshape(-1, 3):
                a, b, c = P[t]; cw = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0
                if cw == up: b, c = c, b
                s.poly(m, [V(q[0], y if f is None else f(*q), q[1]) for q in (a, b, c)], col=col)
    def walls(s, m, poly, y0, y1, col=None, skip=(), y0f=None):
        for ring in [poly.exterior] + list(poly.interiors):
            c = list(ring.coords); c = c if Polygon(ring).exterior.is_ccw == (ring is poly.exterior) else c[::-1]
            for i, (p, q) in enumerate(zip(c, c[1:])):
                if i in skip: continue
                s.quad(m, V(q[0], y0, q[1]), V(p[0], y0, p[1]), V(p[0], y1, p[1]), V(q[0], y1, q[1]), col=col)
    def prism(s, wm, rm, poly, y0, y1, col=None, rcol=None, para=0, pm='paint', pcol='#d8d5cd'):
        for g in (poly.geoms if hasattr(poly, 'geoms') else [poly]):
            s.walls(wm, g, y0, y1, col); s.flat(rm, g, y1, col=rcol or (None if rm in TEX else col))
            if para:                       # 난간벽
                i = g.buffer(-.55, join_style=2); r = g.buffer(.15, join_style=2).difference(i)
                for q in (r.geoms if hasattr(r, 'geoms') else [r]): s.walls(pm, q, y1 - .3, y1 + para, pcol); s.flat(pm, q, y1 + para, col=pcol)
    def box(s, m, c, u, L, D, y0, y1, col=None, bot=False):       # c 가운데(x,z), u 긴 쪽 방향
        u = V(*u) / np.hypot(*u); n = V(-u[1], u[0]); c = V(*c); q = [c + u * a * L / 2 + n * b * D / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; g = Polygon(q); s.walls(m, g, y0, y1, col); s.flat(m, g, y1, col=col)
        if bot: s.flat(m, g, y0, up=False, col=col)
    def bar(s, m, a, b, r, col=None, n=5, r2=None):
        a, b = V(*a), V(*b); d = b - a; d /= np.linalg.norm(d) + 1e-9; x = np.cross(d, V(0, 1, 0)); x = V(1, 0, 0) if np.linalg.norm(x) < .01 else x / np.linalg.norm(x); y = np.cross(d, x); r2 = r if r2 is None else r2
        k = [(cos(t) * x + sin(t) * y) for t in np.linspace(0, 2 * pi, n + 1)]
        for p, q in zip(k, k[1:]): s.poly(m, (a + p * r, b + p * r2, b + q * r2, a + q * r) if np.cross(b + p * r2 - a - p * r, b + q * r2 - a - p * r) @ (p + q) > 0 else (a + q * r, b + q * r2, b + p * r2, a + p * r), col=col)
    def hip(s, m, poly4, y0, h, over=1.2, inset=None, col=None):   # 네모 모임지붕
        P = [V(*p) for p in list(poly4.buffer(over, join_style=2).exterior.coords)[:-1]]
        if not Polygon(P).exterior.is_ccw: P = P[::-1]
        if len(P) != 4: P = [V(*p) for p in list(poly4.minimum_rotated_rectangle.buffer(over, join_style=2).exterior.coords)[:-1]]; P = P if Polygon(P).exterior.is_ccw else P[::-1]
        if np.hypot(*(P[1] - P[0])) < np.hypot(*(P[2] - P[1])): P = P[1:] + P[:1]
        w = np.hypot(*(P[2] - P[1])); L = np.hypot(*(P[1] - P[0])); u = (P[1] - P[0]) / L; k = w / 2 if inset is None else inset; A, B = (P[0] + P[3]) / 2 + u * k, (P[1] + P[2]) / 2 - u * k; T = lambda p, y: V(p[0], y, p[1]); a, b = T(A, y0 + h), T(B, y0 + h); q = [T(p, y0) for p in P]
        for f in ((q[1], q[0], a, b), (q[3], q[2], b, a), (q[2], q[1], b), (q[0], q[3], a)): s.poly(m, f, col=col)
        s.flat('paint', Polygon(P), y0, up=False, col='#cfc8ba'); s.walls('paint', Polygon(P), y0 - .5, y0, col='#8a7a68')
    def write(s, path):
        J = dict(asset=dict(version='2.0', generator='walkerhill'), scene=0, scenes=[dict(nodes=[])], nodes=[], meshes=[], materials=[], accessors=[], bufferViews=[], buffers=[]); B = bytearray(); tx = {}
        def view(b, tgt=None):
            while len(B) % 4: B.append(0)
            J['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **(dict(target=tgt) if tgt else {}))); B.extend(b); return len(J['bufferViews']) - 1
        def acc(a, ct, ty, tgt, mm=False): J['accessors'].append(dict(bufferView=view(a.tobytes(), tgt), componentType=ct, count=len(a), type=ty, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}))); return len(J['accessors']) - 1
        nt = 0
        for m, (p, n, uv, ix, c) in s.g.items():
            p, n, uv, ix, c = np.array(p, np.float32), np.array(n, np.float32), np.array(uv, np.float32), np.array(ix, np.uint32), np.array(c, np.float32); nt += len(ix) // 3; im = s.extra.get(m) or (TEX[m][0] if m in TEX else None); r, me = (TEX[m][2], TEX[m][3]) if m in TEX else ((.35, .7) if m == 'steel' else (.25, .25) if m == 'chrome' else (.85, 0))
            pb = dict(baseColorFactor=[1, 1, 1, 1], roughnessFactor=r, metallicFactor=me); mt = dict(name=m, pbrMetallicRoughness=pb); A = dict(POSITION=acc(p, 5126, 'VEC3', 34962, True), NORMAL=acc(n, 5126, 'VEC3', 34962))
            if im is not None:
                J.setdefault('images', []).append(dict(bufferView=view(tm.png(im)), mimeType='image/png')); J.setdefault('samplers', [dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)]); J.setdefault('textures', []).append(dict(sampler=0, source=len(J['images']) - 1)); pb['baseColorTexture'] = dict(index=len(J['textures']) - 1); A['TEXCOORD_0'] = acc(uv, 5126, 'VEC2', 34962)
                if im.mode == 'RGBA': mt['doubleSided'] = True; mt.update(dict(alphaMode='BLEND') if m in ('gnet', 'wnet') else dict(alphaMode='MASK', alphaCutoff=.4))
            if not m.startswith('s_') and (c.min() < .999): A['COLOR_0'] = acc(c, 5126, 'VEC3', 34962)
            J['materials'].append(mt); J['meshes'].append(dict(name=m, primitives=[dict(attributes=A, indices=acc(ix, 5125, 'SCALAR', 34963), material=len(J['materials']) - 1)])); J['nodes'].append(dict(name=m, mesh=len(J['meshes']) - 1)); J['scenes'][0]['nodes'].append(len(J['nodes']) - 1)
        while len(B) % 4: B.append(0)
        J['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
        open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x4E4942) + bytes(B)); print(os.path.basename(path), '삼각형', nt, '%.2fMB' % ((28 + len(j) + len(B)) / 1e6))
class Wall:
    """건물 한 변. 바깥에서 볼 때 왼쪽 끝에서 오른쪽으로 u(raw), 위로 y, 바깥으로 d"""
    def __init__(s, m, p, q): s.m = m; s.p, s.q = V(*p), V(*q); s.L = np.hypot(*(s.q - s.p)); s.u = (s.q - s.p) / s.L; s.n = V(-s.u[1], s.u[0])      # p가 왼쪽, q가 오른쪽
    def at(s, u, y, d=0): w = s.p + s.u * u + s.n * d; return V(w[0], y, w[1])
    def face(s, mat, u0, u1, y0, y1, d=.08, col=None, uv=None): s.m.quad(mat, s.at(u0, y0, d), s.at(u1, y0, d), s.at(u1, y1, d), s.at(u0, y1, d), col=col, uv=uv)
    def box(s, mat, u0, u1, y0, y1, d0, d1, col=None, under=True):
        s.face(mat, u0, u1, y0, y1, d1, col); A = s.at
        s.m.quad(mat, A(u0, y0, d0), A(u0, y0, d1), A(u0, y1, d1), A(u0, y1, d0), col=col); s.m.quad(mat, A(u1, y0, d1), A(u1, y0, d0), A(u1, y1, d0), A(u1, y1, d1), col=col); s.m.quad(mat, A(u0, y1, d1), A(u1, y1, d1), A(u1, y1, d0), A(u0, y1, d0), col=col)
        if under: s.m.quad(mat, A(u0, y0, d0), A(u1, y0, d0), A(u1, y0, d1), A(u0, y0, d1), col=col)
def sides(m, poly):      # 다각형의 모든 변을 바깥에서 본 Wall로
    c = list(poly.exterior.coords); c = c if poly.exterior.is_ccw else c[::-1]; return [Wall(m, q, p) for p, q in zip(c, c[1:])]

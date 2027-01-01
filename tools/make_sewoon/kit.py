# 면을 모아 GLB로 쓰는 작은 도구. 좌표: 모델 m (X, Y, Z 함수는 layout.py), 벽은 바깥에서 보아 왼(p) → 오른(q)
import numpy as np, io, json, struct
from math import *
from layout import *
import btex, signs
btex.SG = signs.SG
from shapely.geometry.polygon import orient
TX = btex.tex(); PAGES, CELL = signs.atlas(); G = {}
lin = lambda c: tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in (int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)))
def tri(m, a, b, c, uv=None, col=None):
    n = np.cross(np.subtract(b, a), np.subtract(c, a)); l = np.linalg.norm(n)
    if l < 1e-9: return
    g = G.setdefault(m, ([], [], [], [])); n = tuple(n / l); C = lin(col) if col else (1, 1, 1); uv = uv or ((0, 0),) * 3
    for p, t in zip((a, b, c), uv): g[0].append(p); g[1].append(n); g[2].append(t); g[3].append(C)
def quad(m, a, b, c, d, uv=None, col=None):              # 왼아래, 오른아래, 오른위, 왼위(앞에서 보아)
    uv = uv or ((0, 1), (1, 1), (1, 0), (0, 0)); tri(m, a, b, c, (uv[0], uv[1], uv[2]), col); tri(m, a, c, d, (uv[0], uv[2], uv[3]), col)
V3 = lambda p, y: (X(p[0]), y, Z(p[1]))
class Wall:                                              # raw 두 점. s = 왼쪽에서 잰 m, o = 앞으로 나온 m
    def __init__(w, p, q): w.p, w.q = np.array(p, float), np.array(q, float); w.L = float(np.hypot(*(w.q - w.p))) / S; w.u = (w.q - w.p) / S / max(w.L, 1e-9); w.n = np.array((-w.u[1], w.u[0]))
    def P(w, s, o, y): r = w.p + (w.u * s + w.n * o) * S; return (X(r[0]), y, Z(r[1]))
    def raw(w, s, o=0): r = w.p + (w.u * s + w.n * o) * S; return (float(r[0]), float(r[1]))
    def face(w, m, s0, s1, y0, y1, o=0, u0=0, col=None, fit=None, v0=None):      # fit=(가로 장수) 무늬를 딱 맞춤, v0 = 무늬 바닥 높이
        t = TX[m][1] if m in TX else (1, 1); ua, ub = (0, fit) if fit else ((u0 + s0) / t[0], (u0 + s1) / t[0]); vb = y0 if v0 is None else v0; quad(m, w.P(s0, o, y0), w.P(s1, o, y0), w.P(s1, o, y1), w.P(s0, o, y1), ((ua, 1 - (y0 - vb) / t[1]), (ub, 1 - (y0 - vb) / t[1]), (ub, 1 - (y1 - vb) / t[1]), (ua, 1 - (y1 - vb) / t[1])), col)
    def back(w, m, s0, s1, y0, y1, o=0, col=None): t = TX[m][1] if m in TX else (1, 1); quad(m, w.P(s1, o, y0), w.P(s0, o, y0), w.P(s0, o, y1), w.P(s1, o, y1), ((s1 / t[0], 1), (s0 / t[0], 1), (s0 / t[0], 1 - (y1 - y0) / t[1]), (s1 / t[0], 1 - (y1 - y0) / t[1])), col)
    def box(w, m, s0, s1, o0, o1, y0, y1, col=None, f='frltkb', m2=None):      # f 앞 r 오른 l 왼 t 위 b 밑 k 뒤
        A = lambda s, o, y: w.P(s, o, y); t = TX[m][1] if m in TX else (1, 1); h = (y1 - y0) / t[1]
        uv = lambda l: ((0, 1), (l / t[0], 1), (l / t[0], 1 - h), (0, 1 - h)); uu = lambda l, k: ((0, 0), (l / t[0], 0), (l / t[0], k / t[1]), (0, k / t[1]))
        if 'f' in f: quad(m, A(s0, o1, y0), A(s1, o1, y0), A(s1, o1, y1), A(s0, o1, y1), uv(s1 - s0), col)
        if 'k' in f: quad(m, A(s1, o0, y0), A(s0, o0, y0), A(s0, o0, y1), A(s1, o0, y1), uv(s1 - s0), col)
        if 'r' in f: quad(m, A(s1, o1, y0), A(s1, o0, y0), A(s1, o0, y1), A(s1, o1, y1), uv(o1 - o0), col)
        if 'l' in f: quad(m, A(s0, o0, y0), A(s0, o1, y0), A(s0, o1, y1), A(s0, o0, y1), uv(o1 - o0), col)
        if 't' in f: quad(m2 or m, A(s0, o1, y1), A(s1, o1, y1), A(s1, o0, y1), A(s0, o0, y1), uu(s1 - s0, o1 - o0), col)
        if 'b' in f: quad(m2 or m, A(s0, o0, y0), A(s1, o0, y0), A(s1, o1, y0), A(s0, o1, y0), uu(s1 - s0, o1 - o0), col)
def cw(p, ang, w): u = np.array((cos(ang), sin(ang))) * w * S / 2; return Wall(np.array(p) - u, np.array(p) + u)      # 가운데 p(raw), 앞면 가로 방향 ang(라디안, 0 = 남쪽을 봄), 폭 w
def post(m, p, ang, a, b, y0, y1, col=None, f='frltk', m2=None): w = cw(p, ang, a); w.box(m, 0, a, -b / 2, b / 2, y0, y1, col, f, m2)
def ring(g): return [tuple(q) for q in orient(Polygon(g.exterior), -1).exterior.coords]
def walls(g): P = ring(g); return [Wall(a, b) for a, b in zip(P, P[1:]) if dist(a, b) > .03]
def flat(m, g, y, col=None, down=False, cell=0):         # y: 숫자(모델 m) 또는 raw 점 배열 → m
    t = TX[m][1] if m in TX else (1, 1)
    for q0 in geoms(g, .004):
        for q in (cells(q0, cell) if cell else [q0]):
            V, T_ = earcut(q); H = np.full(len(V), y) if not callable(y) else y(V[:, 0], V[:, 1])
            for a, b, c in T_:
                if ((V[b][1] - V[a][1]) * (V[c][0] - V[a][0]) - (V[b][0] - V[a][0]) * (V[c][1] - V[a][1]) < 0) != down: b, c = c, b
                Q = [(X(V[i][0]), float(H[i]), Z(V[i][1])) for i in (a, b, c)]; tri(m, *Q, [(v[0] / t[0], v[2] / t[1]) for v in Q], col)
def cyl(m, p, y0, y1, r, r1=None, n=10, col=None, cap=True, bot=False):      # p raw, 반지름 m
    r1 = r if r1 is None else r1; x, z = X(p[0]), Z(p[1]); A = np.linspace(0, 2 * pi, n + 1); t = TX[m][1] if m in TX else (1, 1); f = lambda a, r_, y: (x + r_ * cos(a), y, z + r_ * sin(a))
    for i, (a, b) in enumerate(zip(A, A[1:])):
        l = r * (b - a) / t[0]; h = (y1 - y0) / t[1]; quad(m, f(b, r, y0), f(a, r, y0), f(a, r1, y1), f(b, r1, y1), ((-l * (i + 1), 1), (-l * i, 1), (-l * i, 1 - h), (-l * (i + 1), 1 - h)), col)
        if cap and r1 > .01: tri(m, (x, y1, z), f(b, r1, y1), f(a, r1, y1), None, col)
        if bot: tri(m, (x, y0, z), f(a, r, y0), f(b, r, y0), None, col)
def beam(m, a, b, w, h, col=None):                       # 모델 좌표 두 점을 잇는 각재(윗변 높이가 점 높이)
    a, b = np.array(a, float), np.array(b, float); d = b - a; u = np.array((-d[2], 0, d[0])); l = np.hypot(u[0], u[2])
    if l < 1e-6: return
    u = u / l * w / 2; k = np.array((0, h, 0)); L = np.linalg.norm(d); t = TX[m][1] if m in TX else (1, 1); q = L / t[0]; v = h / t[1]
    F = lambda p, s, y: tuple(p + s * u - y * k)
    quad(m, F(a, 1, 1), F(b, 1, 1), F(b, 1, 0), F(a, 1, 0), ((0, v), (q, v), (q, 0), (0, 0)), col); quad(m, F(b, -1, 1), F(a, -1, 1), F(a, -1, 0), F(b, -1, 0), ((0, v), (q, v), (q, 0), (0, 0)), col)
    quad(m, F(a, 1, 0), F(b, 1, 0), F(b, -1, 0), F(a, -1, 0), ((0, .2), (q, .2), (q, 0), (0, 0)), col); quad(m, F(a, -1, 1), F(b, -1, 1), F(b, 1, 1), F(a, 1, 1), ((0, .2), (q, .2), (q, 0), (0, 0)), col); quad(m, F(a, -1, 1), F(a, 1, 1), F(a, 1, 0), F(a, -1, 0), None, col); quad(m, F(b, 1, 1), F(b, -1, 1), F(b, -1, 0), F(b, 1, 0), None, col)
def fence(P, m, h, y, two=True):                         # P raw 점들, y(x,z) → m
    s = 0; t = TX[m][1]
    for a, b in zip(P, P[1:]):
        l = dist(a, b) / S; ya, yb_ = y(*a), y(*b); A, B = V3(a, ya), V3(b, yb_); C, D__ = V3(b, yb_ + h), V3(a, ya + h); uv = ((s / t[0], .999), ((s + l) / t[0], .999), ((s + l) / t[0], .001), (s / t[0], .001)); quad(m, A, B, C, D__, uv); two and quad(m, B, A, D__, C, (uv[1], uv[0], uv[3], uv[2])); s += l
def pts(l, step=4.0): n = max(1, ceil(l.length / step)); return [tuple(l.interpolate(l.length * i / n).coords[0]) for i in range(n + 1)]
_r = np.random.default_rng(8)
_t = (1 + 5 ** .5) / 2; ICO = np.array([(-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1)]) / hypot(1, _t)
ICF = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def blob(x, y, z, r, h, col, n=7):                       # 잎 덩어리는 20면(나무 규칙: .claude/CLAUDE.md)
    V = ICO * _r.uniform(.88, 1.08, (12, 1)) * (r, h / 2, r) + (x, y + h / 2, z); [tri('leaf', *(tuple(V[i]) for i in f), None, col) for f in ICF]
GRN = ['#4f7a3a', '#5b8641', '#477036', '#638d47']
def tree(p, y, h=6, kind='o'):
    x, z = X(p[0]), Z(p[1]); c = GRN[_r.integers(4)]
    if kind == 'p':                                       # 소나무: 굽은 줄기 + 납작한 잎 덩이
        cyl('paint', p, y, y + h * .62, .16, .1, 5, '#8a5a3f', False); [blob(x + a * h * .16, y + h * b, z + e * h * .16, h * q, h * .2, ['#3f6a3c', '#466f3a'][i % 2], 6) for i, (a, b, e, q) in enumerate(((0, .72, 0, .25), (.9, .55, .3, .2), (-.8, .5, -.5, .2)))]
    elif kind == 'c': blob(x, y + .1, z, h * .2, h, ['#4c7a3c', '#5a8a3f'][_r.integers(2)], 6)
    else: cyl('paint', p, y, y + h * .45, .14, .1, 5, '#7c664f', False); blob(x, y + h * .35, z, h * .3, h * .62, c); blob(x + h * .13, y + h * .3, z - h * .1, h * .22, h * .42, c, 6)
def hedge(P, w, h, y, col='#56803a'): [beam('leaf', (X(a[0]), y(*a) + h, Z(a[1])), (X(b[0]), y(*b) + h, Z(b[1])), w, h, col) for a, b in zip(P, P[1:])]
SQ = {}; PART = ['']
def sign(k, w, c, y0, o=.1, W_=None, H_=None):           # 벽 w의 c(m)를 가운데로 간판 k
    bw, bh = W_ or btex.SG[k][3], H_ or btex.SG[k][4]; q = w.P(c, o, y0); SQ.setdefault(k, []).append((q[0], y0, q[2], bw, bh, float(w.n[0]), float(w.n[1])))
    if btex.SG[k][2]: w.box('paint', c - bw / 2, c + bw / 2, 0, o - .012, y0, y0 + bh, '#6d6a67', 'frltb')
def _tx(im, kind):
    b = io.BytesIO(); im.save(b, 'PNG', optimize=True) if kind else im.convert('RGB').save(b, 'JPEG', quality=93); return b.getvalue(), 'image/png' if kind else 'image/jpeg'
def save(path, root, M=None, imgs=None):
    M = M if M is not None else G; J = dict(asset=dict(version='2.0', generator='make_sewoon'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=root, children=[])], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[]); B = bytearray()
    def bv(d, tg=None):
        while len(B) % 4: B.append(0)
        J['bufferViews'].append({k: v for k, v in dict(buffer=0, byteOffset=len(B), byteLength=len(d), target=tg).items() if v is not None}); B.extend(d); return len(J['bufferViews']) - 1
    def acc(a, t): q = dict(bufferView=bv(a.astype('<f4').tobytes(), 34962), componentType=5126, count=len(a), type=t); t == 'VEC3' and q.update(min=[float(v) for v in a.min(0)], max=[float(v) for v in a.max(0)]); J['accessors'].append(q); return len(J['accessors']) - 1
    n = 0
    for m in sorted(M):
        P, N_, U, C = [np.array(v, np.float64) for v in M[m]]; mt = dict(name=m, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.88)); im = (imgs or {}).get(m) or (TX[m][0::2] if m in TX else None)
        if im: d, mi = _tx(*im); J['images'].append(dict(name=m, mimeType=mi, bufferView=bv(d))); J['textures'].append(dict(sampler=0, source=len(J['images']) - 1)); mt['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(J['textures']) - 1); im[1] == 1 and mt.update(alphaMode='MASK', alphaCutoff=.5); im[1] == 2 and mt.update(alphaMode='BLEND')
        if m in ('win', 'glass'): mt['pbrMetallicRoughness']['roughnessFactor'] = .22
        if m in ('alu', 'aluD', 'hotW'): mt['pbrMetallicRoughness']['roughnessFactor'] = .5
        if m == 'shop' and im: mt.update(emissiveFactor=[.42, .42, .42], emissiveTexture=dict(index=len(J['textures']) - 1))
        if m == 'led': mt.update(emissiveFactor=[.95, .95, .9])
        at = dict(POSITION=acc(P, 'VEC3'), NORMAL=acc(N_, 'VEC3'))
        if im: at['TEXCOORD_0'] = acc(U, 'VEC2')
        if m in ('paint', 'leaf') or np.abs(C - 1).max() > .01: at['COLOR_0'] = acc(C, 'VEC3')
        J['materials'].append(mt); J['meshes'].append(dict(name=m, primitives=[dict(attributes=at, material=len(J['materials']) - 1)])); J['nodes'].append(dict(name=m, mesh=len(J['meshes']) - 1)); J['nodes'][0]['children'].append(len(J['nodes']) - 1); n += len(P) // 3
    while len(B) % 4: B.append(0)
    J['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(J, ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x4E4942) + bytes(B)); print(os.path.basename(path), '삼각형', n, round((28 + len(j) + len(B)) / 1e6, 2), 'MB')

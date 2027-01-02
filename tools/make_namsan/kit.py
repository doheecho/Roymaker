# 작은 모델 도구: 면을 재질별로 모아 GLB로 쓴다. 단위는 미터(raw / 1.56), y는 raw 높이 / 1.56
import json, struct, io, random, numpy as np
from math import *
from PIL import Image
lin = lambda h: tuple(((c / 255) / 12.92 if c / 255 <= .04045 else ((c / 255 + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) for i in (1, 3, 5)))
class Mesh:
    def __init__(s): s.g = {}
    def b(s, m): return s.g.setdefault(m, dict(p=[], n=[], u=[], c=[], i=[]))
    def poly(s, m, pts, uv=None, col=None, nrm=None):                 # 볼록 다각형(반시계 = 앞면)
        b = s.b(m); P = np.asarray(pts, float); o = len(b['p'])
        if nrm is None:
            n = np.cross(P[1] - P[0], P[2] - P[0])
            if len(P) > 3 and np.linalg.norm(n) < 1e-9: n = np.cross(P[2] - P[0], P[3] - P[0])
            l = np.linalg.norm(n); n = n / l if l > 1e-12 else np.array((0, 1, 0)); N = [n] * len(P)
        else: N = nrm
        if uv is None: uv = autouv(P, N[0], m)
        b['p'] += [tuple(p) for p in P]; b['n'] += [tuple(n) for n in N]; b['u'] += [tuple(u) for u in uv]; b['c'] += [col or '#ffffff'] * len(P)
        for k in range(1, len(P) - 1): b['i'] += [o, o + k, o + k + 1]
    def up(s, m, pts, col=None, down=False):                        # 누운 면: 늘 위(또는 아래)를 보게
        P = np.asarray(pts, float); n = np.cross(P[1] - P[0], P[2] - P[0]); s.poly(m, pts if (n[1] > 0) != down else list(pts)[::-1], None, col)
    def tri_arr(s, m, P, N, U, I, col='#ffffff'):
        b = s.b(m); o = len(b['p']); b['p'] += list(map(tuple, P)); b['n'] += list(map(tuple, N)); b['u'] += list(map(tuple, U)); b['c'] += [col] * len(P); b['i'] += [int(o + k) for k in np.ravel(I)]
    def tris(s): return sum(len(b['i']) // 3 for b in s.g.values())
TEX = {}                                                             # 이름: (그림, 한 장 너비 m, 높이 m, 거칠기, 옵션)
COLS = {}                                                            # 무늬 없는 재질: 이름 → (거칠기, 금속, 투명도)
def autouv(P, n, m):
    w, h = TEX[m][1:3] if m in TEX else (1, 1)
    if abs(n[1]) > .7: return [(p[0] / w, p[2] / h) for p in P]
    t = np.array((n[2], 0, -n[0])); t = t / (np.linalg.norm(t) or 1)
    return [(float(p @ t) / w, -p[1] / h) for p in P]
class Fr:                                                            # 바닥 좌표틀: 원점(미터), a축 방향 각(x→-z가 +)
    def __init__(s, x, z, a=0): s.x, s.z, s.c, s.s = x, z, cos(a), sin(a)
    def __call__(s, a, b, y): return (s.x + a * s.c - b * s.s, y, s.z + a * s.s + b * s.c)
def box(M, m, f, a0, a1, b0, b1, y0, y1, col=None, faces='nsewtb', uvs=None):
    a0, a1, b0, b1, y0, y1 = min(a0, a1), max(a0, a1), min(b0, b1), max(b0, b1), min(y0, y1), max(y0, y1); p = f
    F = dict(s=[p(a0, b1, y0), p(a1, b1, y0), p(a1, b1, y1), p(a0, b1, y1)], n=[p(a1, b0, y0), p(a0, b0, y0), p(a0, b0, y1), p(a1, b0, y1)], e=[p(a1, b1, y0), p(a1, b0, y0), p(a1, b0, y1), p(a1, b1, y1)], w=[p(a0, b0, y0), p(a0, b1, y0), p(a0, b1, y1), p(a0, b0, y1)], t=[p(a0, b1, y1), p(a1, b1, y1), p(a1, b0, y1), p(a0, b0, y1)], b=[p(a0, b0, y0), p(a1, b0, y0), p(a1, b1, y0), p(a0, b1, y0)])
    for k in faces: M.poly(m, F[k], (uvs or {}).get(k), col)
def bar(M, m, p, q, w, col=None, h=None):                             # 두 점 사이 네모 막대
    p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d)
    if L < 1e-6: return
    d /= L; s = np.cross(d, (0, 1, 0)); s = s / np.linalg.norm(s) if np.linalg.norm(s) > 1e-6 else np.array((1., 0, 0)); u = np.cross(s, d); h = (h or w) / 2; w = w / 2
    c = [(-w, -h), (w, -h), (w, h), (-w, h)]; A = [p + s * a + u * b for a, b in c]; B = [q + s * a + u * b for a, b in c]
    for i in range(4): j = (i + 1) % 4; M.poly(m, [A[i], A[j], B[j], B[i]], None, col)
    M.poly(m, [A[3], A[2], A[1], A[0]], None, col); M.poly(m, B, None, col)
def cyl(M, m, x, z, y0, y1, r0, r1=None, n=8, col=None, top=True, a0=0., bot=False):
    r1 = r0 if r1 is None else r1; w, h = TEX[m][1:3] if m in TEX else (1, 1)
    for i in range(n):
        a, b = a0 + 2 * pi * i / n, a0 + 2 * pi * (i + 1) / n; P = [(x + r0 * cos(b), y0, z + r0 * sin(b)), (x + r0 * cos(a), y0, z + r0 * sin(a)), (x + r1 * cos(a), y1, z + r1 * sin(a)), (x + r1 * cos(b), y1, z + r1 * sin(b))]; k = (r0 - r1) / max(abs(y1 - y0), 1e-6); N = [(cos(t), k, sin(t)) for t in (b, a, a, b)]
        M.poly(m, P, [(t * max(r0, r1) / w, -y / h) for t, y in ((b, y0), (a, y0), (a, y1), (b, y1))], col, N)
    if top and r1 > .01: M.poly(m, [(x + r1 * cos(a0 - 2 * pi * i / n), y1, z + r1 * sin(a0 - 2 * pi * i / n)) for i in range(n)], None, col)
    if bot: M.poly(m, [(x + r0 * cos(a0 + 2 * pi * i / n), y0, z + r0 * sin(a0 + 2 * pi * i / n)) for i in range(n)], None, col)
_ph = (1 + 5 ** .5) / 2; _iv = np.array([(-1, _ph, 0), (1, _ph, 0), (-1, -_ph, 0), (1, -_ph, 0), (0, -1, _ph), (0, 1, _ph), (0, -1, -_ph), (0, 1, -_ph), (_ph, 0, -1), (_ph, 0, 1), (-_ph, 0, -1), (-_ph, 0, 1)], float) / sqrt(1 + _ph ** 2)
_it = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def blob(M, x, y, z, rx, ry, col, R, m='leaf'):                        # 20면 잎 덩어리
    a = R.uniform(0, 6.28); b = M.b(m); o = len(b['p']); ou = R.random()
    for v in _iv:
        p = (v[0] * cos(a) - v[2] * sin(a), v[1], v[0] * sin(a) + v[2] * cos(a)); j = R.uniform(.86, 1.14); k = .62 + .5 * (p[1] * .5 + .5)
        b['p'].append((x + p[0] * rx * j, y + p[1] * ry * j, z + p[2] * rx * j)); b['n'].append(p); b['u'].append((atan2(p[2], p[0]) * rx / 4 + ou, p[1] * ry / 2 + ou)); b['c'].append((col, k))
    for t in _it: b['i'] += [o + i for i in t]
def ball(M, m, x, y, z, rx, ry, rz, col, a=0, n=8, k=5):               # 둥근 덩어리(조각상용)
    b = M.b(m); o = len(b['p'])
    for j in range(k + 1):
        t = pi * j / k
        for i in range(n): f = 2 * pi * i / n; v = (sin(t) * cos(f), cos(t), sin(t) * sin(f)); q = (v[0] * rx, v[1] * ry, v[2] * rz); b['p'].append((x + q[0] * cos(a) - q[2] * sin(a), y + q[1], z + q[0] * sin(a) + q[2] * cos(a))); nn = (v[0] / rx, v[1] / ry, v[2] / rz); l = sqrt(sum(c * c for c in nn)); nn = [c / l for c in nn]; b['n'].append((nn[0] * cos(a) - nn[2] * sin(a), nn[1], nn[0] * sin(a) + nn[2] * cos(a))); b['u'].append((0, 0)); b['c'].append(col)
    for j in range(k):
        for i in range(n): p, q = o + j * n + i, o + j * n + (i + 1) % n; b['i'] += [p, q, q + n, p, q + n, p + n]
def save(M, path, name):
    bufs, views, accs, mats, imgs, texs, prims = [], [], [], [], [], [], []; off = [0]
    def view(b, t=None): b += b'\0' * (-len(b) % 4); views.append(dict(buffer=0, byteOffset=off[0], byteLength=len(b), **({'target': t} if t else {}))); bufs.append(b); off[0] += len(b); return len(views) - 1
    nodes, meshes = [], []
    for m, g in M.g.items():
        if not g['i']: continue
        P = np.array(g['p'], np.float32); N = np.array(g['n'], np.float32); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); U = np.array(g['u'], np.float32); I = np.array(g['i'], np.uint32); cache = {}
        def cc(c):
            if c not in cache: q = lin(c[0]) if isinstance(c, tuple) else lin(c); k = c[1] if isinstance(c, tuple) else 1; cache[c] = tuple(v * k for v in q)
            return cache[c]
        C = np.array([cc(c) for c in g['c']], np.float32); flat = bool((C > .999).all())
        # 같은 꼭짓점 합치기
        K = np.round(np.hstack([P * 2000, N * 200, U * 2000, C * 500])).astype(np.int64); _, ix, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); P, N, U, C = P[ix], N[ix], U[ix], C[ix]; I = inv.ravel()[I].astype(np.uint32)
        def acc(A, t, ct, tg, mm=False): accs.append(dict(bufferView=view(A.tobytes(), tg), componentType=ct, count=len(A) if t != 'SCALAR' else A.size, type=t, **(dict(min=A.min(0).tolist(), max=A.max(0).tolist()) if mm else {}))); return len(accs) - 1
        at = dict(POSITION=acc(P, 'VEC3', 5126, 34962, True), NORMAL=acc(N, 'VEC3', 5126, 34962)); tx = m in TEX
        if tx: at['TEXCOORD_0'] = acc(U, 'VEC2', 5126, 34962)
        if not flat: at['COLOR_0'] = acc(np.hstack([C, np.ones((len(C), 1), np.float32)]), 'VEC4', 5126, 34962)
        pb = dict(metallicFactor=0, roughnessFactor=.9); md = dict(name=m, pbrMetallicRoughness=pb)
        if tx:
            im, _, _, ro, op = (TEX[m] + ({},))[:5] if len(TEX[m]) < 5 else TEX[m]; pb['roughnessFactor'] = ro; b = io.BytesIO(); im.save(b, 'PNG', optimize=True); imgs.append(dict(bufferView=view(b.getvalue()), mimeType='image/png', name=m)); texs.append(dict(source=len(imgs) - 1, sampler=1 if op.get('clamp') else 0)); pb['baseColorTexture'] = dict(index=len(texs) - 1)
            if op.get('double'): md['doubleSided'] = True
            if op.get('mask'): md['alphaMode'] = 'MASK'; md['alphaCutoff'] = .5
            if op.get('blend'): md['alphaMode'] = 'BLEND'; md['doubleSided'] = True
        else:
            ro, me, al = COLS.get(m, (.85, 0, 1)); pb['roughnessFactor'] = ro; pb['metallicFactor'] = me
            if al < 1: pb['baseColorFactor'] = [1, 1, 1, al]; md['alphaMode'] = 'BLEND'; md['doubleSided'] = True
        mats.append(md); meshes.append(dict(name=m, primitives=[dict(attributes=at, indices=acc(I, 'SCALAR', 5125, 34963), material=len(mats) - 1)])); nodes.append(dict(mesh=len(meshes) - 1, name=f'{name}_{m}'))
    j = dict(asset=dict(version='2.0', generator='make_namsan'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, accessors=accs, bufferViews=views, buffers=[dict(byteLength=off[0])])
    if imgs: j.update(images=imgs, textures=texs, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497), dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)])
    t = json.dumps(j, ensure_ascii=False, separators=(',', ':')).encode(); t += b' ' * (-len(t) % 4); b = b''.join(bufs)
    open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(t) + len(b)) + struct.pack('<II', len(t), 0x4E4F534A) + t + struct.pack('<II', len(b), 0x004E4942) + b); print(path.split('/')[-1], '삼각형', M.tris(), '크기', round((28 + len(t) + len(b)) / 1e6, 2), 'MB')

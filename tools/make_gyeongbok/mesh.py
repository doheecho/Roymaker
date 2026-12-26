"""재질마다 삼각형을 모아 GLB로 쓰는 작은 도구. 좌표는 모델 m, y가 위."""
import json, math, struct, io, random
import numpy as np
from PIL import Image

def lin(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]

class Mesh:
    def __init__(s, mats): s.m, s.g = mats, {}          # mats: 이름 → dict(tex=PIL, t=(가로 m, 세로 m), rough, metal, alpha, col, two)
    def _s(s, k): return s.g.setdefault(k, dict(p=[], n=[], u=[], c=[], i=[]))
    def quad(s, k, a, b, c, d, uv=None, col=None):       # 바깥에서 보아 반시계
        A, B, C, D = map(np.asarray, (a, b, c, d)); n = np.cross(C - A, D - B); l = np.linalg.norm(n)
        if l < 1e-9: return
        n = n / l; g = s._s(k); o = len(g['p'])
        if uv is None:
            t = s.m[k].get('t', (1, 1)); w = np.linalg.norm(B - A) / t[0]; h = np.linalg.norm(D - A) / t[1]; uv = [(0, 0), (w, 0), (w, h), (0, h)]
        cc = lin(col) if col else (1, 1, 1)
        for q, t in zip((a, b, c, d), uv): g['p'].append(q); g['n'].append(n); g['u'].append((t[0], 1 - t[1])); g['c'].append(cc)
        g['i'] += [o, o + 1, o + 2] + ([o, o + 2, o + 3] if np.linalg.norm(D - C) > 1e-6 else [])
    def tri(s, k, a, b, c, col=None, uv=None): s.quad(k, a, b, c, c, uv or [(0, 0), (1, 0), (1, 1), (1, 1)], col)
    def out(s, k, q, cen, col=None, uv=None):            # 가운데 cen에서 바깥을 보게
        A, B, C, D = map(np.asarray, q); n = np.cross(C - A, D - B)
        if np.dot(n, (A + B + C + D) / 4 - np.asarray(cen)) >= 0: s.quad(k, *q, uv, col)
        else: s.quad(k, q[1], q[0], q[3], q[2], uv and [uv[1], uv[0], uv[3], uv[2]], col)
    def box(s, k, x0, x1, y0, y1, z0, z1, col=None, faces='nsewt', top=None):
        F = {'s': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'n': [(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)],
             'e': [(x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)], 'w': [(x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)],
             't': [(x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)], 'b': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)]}
        for f in faces: s.quad(top if f == 't' and top else k, *F[f], None, col)
    def obox(s, k, c, f, lf, lr, y0, y1, col=None, faces='nsewt', taper=1):   # 방향 f(앞)로 돌린 상자. taper = 윗면 비율
        r = (-f[1], f[0]); C = (c[0], (y0 + y1) / 2, c[1])
        P = lambda a, b, y, t: (c[0] + (f[0] * lf * a + r[0] * lr * b) / 2 * t, y, c[1] + (f[1] * lf * a + r[1] * lr * b) / 2 * t)
        q = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        for i in range(4):
            a, b = q[i], q[(i + 1) % 4]; s.out(k, [P(*a, y0, 1), P(*b, y0, 1), P(*b, y1, taper), P(*a, y1, taper)], C, col)
        if 't' in faces: s.out(k, [P(*v, y1, taper) for v in q], C, col)
        if 'b' in faces: s.out(k, [P(*v, y0, 1) for v in q], C, col)
    def cyl(s, k, c, y0, y1, r0, r1=None, n=8, col=None, cap=False, sm=True):
        r1 = r0 if r1 is None else r1; g = s._s(k); o = len(g['p']); t = s.m[k].get('t', (1, 1)); cc = lin(col) if col else (1, 1, 1)
        for i in range(n + 1):
            a = i / n * 2 * math.pi; x, z = math.cos(a), math.sin(a)
            for r, y in ((r0, y0), (r1, y1)): g['p'].append((c[0] + x * r, y, c[1] + z * r)); g['n'].append((x, 0, z)); g['u'].append((i / n * 2 * math.pi * r0 / t[0], 1 - (y - y0) / t[1])); g['c'].append(cc)
        for i in range(n): b = o + i * 2; g['i'] += [b, b + 1, b + 2, b + 1, b + 3, b + 2]
        if cap:
            for i in range(n):
                p = lambda j: (c[0] + math.cos(j / n * 2 * math.pi) * r1, y1, c[1] + math.sin(j / n * 2 * math.pi) * r1); s.tri(k, p(i + 1), p(i), (c[0], y1, c[1]), col)
    def bar(s, k, A, B, w, h, col=None):
        A, B = np.array(A, float), np.array(B, float); u = B - A; u /= np.linalg.norm(u); r = np.array([-u[2], 0, u[0]]); l = np.linalg.norm(r); r = np.array([1, 0, 0]) if l < 1e-3 else r / l; v = np.cross(r, u)
        q = lambda P, a, b: tuple(P + r * a * w / 2 + v * b * h / 2); c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]; M = (A + B) / 2
        for i in range(4): a, b = c[i], c[(i + 1) % 4]; s.out(k, [q(A, *a), q(A, *b), q(B, *b), q(B, *a)], M, col)
        for P in (A, B): s.out(k, [q(P, *a) for a in c], M, col)
    def poly(s, k, ring, y, holes=(), col=None):         # 윗면(다각형)
        import cv2  # noqa
        T = s.m[k].get('t', (1, 1))
        for tri in triangulate(ring, holes):
            a, b, c = tri
            if (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]) > 0: b, c = c, b
            Y = y if callable(y) else (lambda p: y); P = [(p[0], Y(p), p[1]) for p in (a, b, c)]; U = [(p[0] / T[0], p[1] / T[1]) for p in (a, b, c)]
            s.quad(k, P[0], P[1], P[2], P[2], [U[0], U[1], U[2], U[2]], col)
    def wall(s, k, a, b, y0, y1, col=None, side=1, u0=0):  # a→b 세로 면. side=1: 진행 방향 오른쪽(+n)을 본다
        t = s.m[k].get('t', (1, 1)); L = math.dist(a, b); f = lambda y, i: y[i] if isinstance(y, tuple) else y
        P = [(a[0], f(y0, 0), a[1]), (b[0], f(y0, 1), b[1]), (b[0], f(y1, 1), b[1]), (a[0], f(y1, 0), a[1])]
        U = [(u0 / t[0], 0), ((u0 + L) / t[0], 0), ((u0 + L) / t[0], (P[2][1] - P[1][1]) / t[1]), (u0 / t[0], (P[3][1] - P[0][1]) / t[1])]
        # 윗선에 무늬를 맞춘다
        if side < 0: P = [P[1], P[0], P[3], P[2]]; U = [U[1], U[0], U[3], U[2]]
        s.quad(k, *P, U, col)
    def save(s, path, name='Gyeongbok'):
        bufs, views, acc, prims, mats, imgs, tex = [], [], [], [], [], [], []; off = 0
        def add(b, tgt=None):
            nonlocal off; b += b'\0' * (-len(b) % 4); views.append(dict(buffer=0, byteOffset=off, byteLength=len(b), **({'target': tgt} if tgt else {}))); bufs.append(b); off += len(b); return len(views) - 1
        tri = 0; nodes = []; meshes = []; ic = {}
        for k, g in s.g.items():
            if not g['i']: continue
            M = s.m[k]; P = np.array(g['p'], 'f4'); I = np.array(g['i'], 'u4'); tri += len(I) // 3
            at = {}
            for nm, ar, ty in (('POSITION', P, 'VEC3'), ('NORMAL', np.array(g['n'], 'f4'), 'VEC3'), ('TEXCOORD_0', np.array(g['u'], 'f4'), 'VEC2'), ('COLOR_0', np.array(g['c'], 'f4'), 'VEC3')):
                if nm == 'TEXCOORD_0' and 'tex' not in M: continue
                if nm == 'COLOR_0' and np.allclose(ar, 1): continue
                acc.append(dict(bufferView=add(ar.tobytes(), 34962), componentType=5126, count=len(ar), type=ty, **({'min': P.min(0).tolist(), 'max': P.max(0).tolist()} if nm == 'POSITION' else {}))); at[nm] = len(acc) - 1
            acc.append(dict(bufferView=add(I.tobytes(), 34963), componentType=5125, count=len(I), type='SCALAR'))
            pbr = dict(roughnessFactor=M.get('rough', .9), metallicFactor=M.get('metal', 0), baseColorFactor=[*(lin(M['col']) if 'col' in M else (1, 1, 1)), M.get('alpha', 1)])
            if 'tex' in M:
                key = id(M['tex'])
                if key not in ic:
                    b = io.BytesIO(); im = M['tex']; im.save(b, 'PNG') if im.mode == 'RGBA' else im.save(b, 'JPEG', quality=90)
                    imgs.append(dict(bufferView=add(b.getvalue()), mimeType='image/png' if im.mode == 'RGBA' else 'image/jpeg')); tex.append(dict(source=len(imgs) - 1, sampler=0)); ic[key] = len(tex) - 1
                pbr['baseColorTexture'] = dict(index=ic[key])
            mats.append(dict(name=k, pbrMetallicRoughness=pbr, **({'alphaMode': 'BLEND'} if M.get('alpha', 1) < 1 else {}), **({'alphaMode': 'MASK', 'alphaCutoff': .5} if M.get('mask') else {}), **({'doubleSided': True} if M.get('two') else {})))
            meshes.append(dict(name=k, primitives=[dict(attributes=at, indices=len(acc) - 1, material=len(mats) - 1)])); nodes.append(dict(name=f'{name}_{k}', mesh=len(meshes) - 1))
        J = dict(asset=dict(version='2.0', generator='make_gyeongbok'), scene=0, scenes=[dict(nodes=list(range(len(nodes))))], nodes=nodes, meshes=meshes, materials=mats, accessors=acc, bufferViews=views, buffers=[dict(byteLength=off)])
        if tex: J.update(images=imgs, textures=tex, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)])
        j = json.dumps(J, ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); B = b''.join(bufs)
        open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + B)
        print(path.split('/')[-1], f'삼각형 {tri}', f'재질 {len(mats)}', f'{(28 + len(j) + len(B)) / 1e6:.1f}MB')

def triangulate(ring, holes=()):
    """구멍 있는 다각형 → 삼각형(귀 자르기, 구멍은 다리로 이음)"""
    ar = lambda P: sum(P[i][0] * P[(i + 1) % len(P)][1] - P[(i + 1) % len(P)][0] * P[i][1] for i in range(len(P)))
    P = [tuple(p) for p in ring]; P = P if ar(P) > 0 else P[::-1]
    for h in sorted(holes, key=lambda h: -max(p[0] for p in h)):
        h = [tuple(p) for p in h]; h = h if ar(h) < 0 else h[::-1]; k = max(range(len(h)), key=lambda i: h[i][0]); h = h[k:] + h[:k]; a = h[0]
        def ok(i):
            b = P[i]
            for Q in (P, h):
                for j in range(len(Q)):
                    c, d = Q[j], Q[(j + 1) % len(Q)]
                    if a in (c, d) or b in (c, d): continue
                    o = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
                    if o(a, b, c) * o(a, b, d) < 0 and o(c, d, a) * o(c, d, b) < 0: return False
            return True
        i = min((i for i in range(len(P)) if ok(i)), key=lambda i: math.dist(P[i], a)); P = P[:i + 1] + h + [a] + P[i:]
    T = []; cr = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); g = 0
    while len(P) > 3 and g < 5000:
        n = len(P); g += 1; done = False
        for i in range(n):
            a, b, c = P[i - 1], P[i], P[(i + 1) % n]
            if cr(a, b, c) <= 1e-12: continue
            if any(p not in (a, b, c) and cr(a, b, p) >= -1e-12 and cr(b, c, p) >= -1e-12 and cr(c, a, p) >= -1e-12 for p in P): continue
            T.append((a, b, c)); P.pop(i); done = True; break
        if not done: P.pop(min(range(n), key=lambda i: abs(cr(P[i - 1], P[i], P[(i + 1) % n]))))
    if len(P) == 3: T.append(tuple(P))
    return T

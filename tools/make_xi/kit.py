# 기본 그리기 함수 — tools/make_cheonggye의 build.py·props.py에서 가져왔다(좌표만 raw 기준)
import sys, struct, json, random
from ground import *
ANG = 0; K = 1 / S; C = (OX, OZ); R0 = random.Random(5)
TX, CELL = {}, {}
MASK = {"rail", "fence", "gfence", "sign"}; TWO = MASK
G = {}
def lin(c): c = c.lstrip('#'); c = c if len(c) == 6 else ''.join(q * 2 for q in c); return [(lambda v: v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)(int(c[i:i + 2], 16) / 255) for i in (0, 2, 4)]
def quad(m, a, b, c, d, uv=None, col=None):
    x = (c[0] - a[0], c[1] - a[1], c[2] - a[2]); y = (d[0] - b[0], d[1] - b[1], d[2] - b[2]); n = (x[1] * y[2] - x[2] * y[1], x[2] * y[0] - x[0] * y[2], x[0] * y[1] - x[1] * y[0]); l = sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
    if l < 1e-6: return
    n = (n[0] / l, n[1] / l, n[2] / l)
    if uv is None:
        t = TX[m][1] if m in TX else (1, 1); w = dist(a, b) / t[0]; h = dist(b, c) / t[1]; uv = ((0, h), (w, h), (w, 0), (0, 0))
    s = G.setdefault(m, ([], [], [], [], [])); o = len(s[0]); s[0].extend((a, b, c, d)); s[1].extend((n,) * 4); s[2].extend(uv); s[3].extend((lin(col) if isinstance(col, str) else col or (1, 1, 1),) * 4); s[4].extend((o, o + 1, o + 2, o, o + 2, o + 3))
def tri(m, a, b, c, uv, col=None):
    x = np.subtract(b, a); y = np.subtract(c, a); n = np.cross(x, y); l = np.linalg.norm(n)
    if l < 1e-9: return
    s = G.setdefault(m, ([], [], [], [], [])); o = len(s[0]); s[0].extend((a, b, c)); s[1].extend((tuple(n / l),) * 3); s[2].extend(uv); s[3].extend((lin(col) if isinstance(col, str) else col or (1, 1, 1),) * 3); s[4].extend((o, o + 1, o + 2))
class Fr:                                              # 자리표: a 앞(동), b 오른쪽(남) — 모델 m
    def __init__(s, px, py, ang=ANG): s.o = (X(px), Z(py)); s.c, s.s = cos(ang), sin(ang); s.ang = ang
    def __call__(s, a, b, y): return (s.o[0] + a * s.c + b * s.s, y, s.o[1] - a * s.s + b * s.c)
    def sub(s, a, b, t=0): f = Fr(0, 0, s.ang + t); p = s(a, b, 0); f.o = (p[0], p[2]); return f
def box3(m, f, a0, a1, b0, b1, y0, y1, col=None, faces='nsewt', mt=None):
    p = f
    if 's' in faces: quad(m, p(a0, b1, y0), p(a1, b1, y0), p(a1, b1, y1), p(a0, b1, y1), None, col)
    if 'n' in faces: quad(m, p(a1, b0, y0), p(a0, b0, y0), p(a0, b0, y1), p(a1, b0, y1), None, col)
    if 'e' in faces: quad(m, p(a1, b1, y0), p(a1, b0, y0), p(a1, b0, y1), p(a1, b1, y1), None, col)
    if 'w' in faces: quad(m, p(a0, b0, y0), p(a0, b1, y0), p(a0, b1, y1), p(a0, b0, y1), None, col)
    if 't' in faces: quad(mt or m, p(a0, b1, y1), p(a1, b1, y1), p(a1, b0, y1), p(a0, b0, y1), None, col)
    if 'b' in faces: quad(m, p(a0, b0, y0), p(a1, b0, y0), p(a1, b1, y0), p(a0, b1, y0), None, col)
def bar(m, A_, B_, w, col=None):                       # 가는 막대(네모 단면)
    a, b = np.array(A_), np.array(B_); d = b - a; l = np.linalg.norm(d)
    if l < 1e-6: return
    d /= l; r = np.cross(d, (0, 1, 0)); n = np.linalg.norm(r); r = np.array((1, 0, 0)) if n < 1e-3 else r / n; v = np.cross(r, d); h = w / 2; q = [r * h + v * h, -r * h + v * h, -r * h - v * h, r * h - v * h]
    for i in range(4): p, s = q[i], q[(i + 1) % 4]; quad(m, tuple(a + p), tuple(a + s), tuple(b + s), tuple(b + p), None, col)
def cyl(m, x, z, y0, y1, r0, r1=None, n=8, col=None, cap=True):
    r1 = r0 if r1 is None else r1; P = lambda i, r, y: (x + cos(i * 2 * pi / n) * r, y, z - sin(i * 2 * pi / n) * r)
    for i in range(n):
        quad(m, P(i, r0, y0), P(i + 1, r0, y0), P(i + 1, r1, y1), P(i, r1, y1), None, col)
        if cap: tri(m, P(i, r1, y1), P(i + 1, r1, y1), (x, y1, z), ((0, 0),) * 3, col)
def sign(k, p0, p1, y0, y1, off=.05):                  # p0→p1 = 바깥에서 보아 왼→오른(모델 x,z)
    d = np.array(p1) - np.array(p0); d /= np.linalg.norm(d); n = (-d[1], d[0]); a, b = (p0[0] + n[0] * off, p0[1] + n[1] * off), (p1[0] + n[0] * off, p1[1] + n[1] * off); z = CELL[k]; u0, v0, u1, v1 = z[-4:]
    quad('sign' if len(z) == 4 else z[0], (a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1]), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
def decal(k, px, py, ang, w, l, dy=.05):               # 바닥 글씨. 가는 쪽 = ang(px, 라디안 화면 기준 오른쪽 0)
    c, s = cos(ang), sin(ang); u0, v0, u1, v1 = CELL[k]; f = lambda a, b: (lambda x, y: (X(x), Y(gh(x, y)) + dy, Z(y)))(px + (c * a - s * b) / K, py + (s * a + c * b) / K)
    quad('sign', f(-l / 2, -w / 2), f(-l / 2, w / 2), f(l / 2, w / 2), f(l / 2, -w / 2), ((u0, v1), (u1, v1), (u1, v0), (u0, v0)))
YG = lambda x, y: Y(gh(x, y))
CARC = ['#f1f2f2', '#f1f2f2', '#e6e7e8', '#25272a', '#1d1f22', '#8c9196', '#62676c', '#274a7e', '#a9adb0', '#7a2a2a']
def car(px, py, ang, col=None):                        # ang = 화면(y 아래) 진행 방향
    y = YG(px, py) + .03; f = Fr(px, py, -ang); c = col or R0.choice(CARC); L, W = 2.2, .9; t = R0.random(); hr = 1.45 if t < .6 else 1.72; van = t > .88
    pr = [(-L, .35), (L, .35), (L, .72), (L * .52, .92), (L * .22, hr), (-L * .62, hr), (-L * .9, .98), (-L, .9)] if not van else [(-L, .35), (L, .35), (L, .95), (L * .75, 1.1), (L * .5, 1.9), (-L * .96, 1.9), (-L, 1.0), (-L, .9)]
    gl = {3, 5} if not van else {3, 5}
    for i in range(len(pr)):
        p, q = pr[i], pr[(i + 1) % len(pr)]; w = W if i not in (3, 4, 5) else W * .93
        quad('paint', f(p[0], w, y + p[1]), f(p[0], -w, y + p[1]), f(q[0], -w, y + q[1]), f(q[0], w, y + q[1]), None, '#1f2a30' if i in gl else c)
    for s in (1, -1):
        for a, b, cc in (((0, 1, 2, 3, 6, 7), 0, c), ((3, 4, 5, 6), 0, '#2a363c')):
            z = [f(pr[i][0], s * W, y + pr[i][1]) for i in a]; [tri('paint', *(lambda T: T if s > 0 else T[::-1])([z[0], z[j], z[j + 1]]), ((0, 0),) * 3, cc) for j in range(1, len(z) - 1)]
        for x in (-L * .62, L * .62):
            P = [f(x + .33 * cos(t), s * (W + .02), y + .33 + .33 * sin(t)) for t in np.linspace(0, 2 * pi, 9)[:-1]]; [tri('paint', *(lambda T: T if s > 0 else T[::-1])([P[0], P[j], P[j + 1]]), ((0, 0),) * 3, '#17181a') for j in range(1, 7)]
ICO = None
def ico():
    global ICO
    if ICO is None:
        t = (1 + 5 ** .5) / 2; V = [np.array(v) / hypot(1, t) for v in ((-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1))]
        Fc = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; m = {}
        def mid(a, b):
            k = (min(a, b), max(a, b))
            if k not in m: v = V[a] + V[b]; V.append(v / np.linalg.norm(v)); m[k] = len(V) - 1
            return m[k]
        T = [z for a, b, c in Fc for ab, bc, ca in [(mid(a, b), mid(b, c), mid(c, a))] for z in ((a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca))]; ICO = (np.array(V), T)
    return ICO
def blob(x, y, z, rx, ry, rz, col, low=False):          # 잎 덩어리(부드러운 음영)
    V, _ = ico(); T = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]   # 나무 규칙: 잎 덩어리는 20면(.claude/CLAUDE.md)
    j = np.array([1 + R0.uniform(-.17, .17) for _ in V])[:, None]; P = V * j * (rx, ry, rz) + (x, y, z); c = np.array(lin(col)); s = G.setdefault('leaf', ([], [], [], [], [])); ix = {}; ou, ov = R0.random(), R0.random()
    for t in T:
        n = np.abs(np.cross(P[t[1]] - P[t[0]], P[t[2]] - P[t[0]])); ax = int(np.argmax(n))
        for i in t:                                    # 넓은 면이 보는 축으로 무늬를 입힌다(늘어짐 방지)
            if (i, ax) not in ix:
                v, p = V[i], P[i]; ix[i, ax] = len(s[0]); q = v / np.array((rx, ry, rz)); q /= np.linalg.norm(q); a, b = [(p[2], p[1]), (p[0], p[2]), (p[0], p[1])][ax]
                s[0].append(tuple(p)); s[1].append(tuple(q)); s[2].append((a / 2 + ou, b / 2 + ov)); s[3].append(tuple(c * (.66 + .5 * (v[1] * .5 + .5))))
            s[4].append(ix[i, ax])
GREENS = ['#7ea64a', '#6d9a43', '#8db352', '#5f8b3e', '#9cbb4e']
def tree(px, py, kind=None, s=1):
    x, z = X(px), Z(py); y = YG(px, py); k = kind or R0.choices(['round', 'ginkgo', 'pine', 'maple'], [5, 3, 3, .4])[0]; s *= R0.uniform(.85, 1.2)
    if k in ('round', 'maple'): h = 7 * s; cyl('paint', x, z, y - .2, y + h * .55, .2 * s, .12 * s, 5, '#6b5a49', False); c = '#a04a3a' if k == 'maple' else R0.choice(GREENS); blob(x, y + h * .68, z, 2.7 * s, 2.1 * s, 2.7 * s, c); blob(x + 1.2 * s * R0.choice([-1, 1]), y + h * .52, z + .9 * s * R0.choice([-1, 1]), 1.8 * s, 1.4 * s, 1.8 * s, c)
    elif k == 'ginkgo': h = 10.5 * s; cyl('paint', x, z, y - .2, y + h * .5, .19 * s, .12 * s, 5, '#6b5a49', False); c = R0.choice(['#a3bb4c', '#8fb04a', '#79a045']); blob(x, y + h * .42, z, 2.1 * s, 2.2 * s, 2.1 * s, c); blob(x, y + h * .74, z, 1.35 * s, 2.7 * s, 1.35 * s, c)
    else:
        h = 8.5 * s; cyl('paint', x, z, y - .2, y + h * .5, .18 * s, .12 * s, 5, '#7a5a44', False); c = R0.choice(['#4d7a45', '#456f45', '#5a8350'])
        for r, a, b in ((2.0, .28, .62), (1.55, .5, .82), (1.0, .72, 1.02)):
            n = 5; tw = R0.random(); P = [(x + r * s * R0.uniform(.8, 1.1) * cos(i * 2 * pi / n + tw), y + h * a, z - r * s * R0.uniform(.8, 1.1) * sin(i * 2 * pi / n + tw)) for i in range(n)]; [tri('leaf', P[i], P[(i + 1) % n], (x, y + h * b, z), ((0, 0), (r * .4, 0), (r * .2, r * .55)), c) for i in range(n)]; [tri('leaf', P[(i + 1) % n], P[i], (x, y + h * a + .1, z), ((0, 0), (1, 0), (.5, 1)), '#33502f') for i in range(n)]
def bush(px, py, r=.9, col=None): blob(X(px), YG(px, py) + r * .45, Z(py), r * 1.25, r * .8, r * 1.25, col or R0.choice(['#5f8a3c', '#6d9a43', '#4f7a38']))
def lamp(px, py, two=False):
    x, z = X(px), Z(py); y = YG(px, py); cyl('paint', x, z, y, y + .9, .1, n=6, col='#9ba0a3', cap=False); cyl('paint', x, z, y + .9, y + 5, .06, n=5, col='#b3b7ba')
    for s in ((1, -1) if two else (1,)): e = (x + s * 1.0, y + 5.0, z); bar('paint', (x, y + 4.8, z), e, .05, '#b3b7ba'); cyl('paint', e[0], e[2], y + 4.92, y + 5.05, .42, .2, 7, '#55595c'); blob(e[0], y + 4.7, z, .28, .3, .28, '#f4f1e4')
def slide(px, py, ang=0, c1='#d8433a', c2='#2f55b0', c3='#f0c02e'):   # 복합 놀이대
    f = Fr(px, py, ang); y = YG(px, py)
    for cx, h, rc in ((0, 1.5, c1), (3.4, 1.2, '#2f8f7c')):
        for a in (-.8, .8):
            for b in (-.8, .8): p = f(cx + a, b, 0); cyl('paint', p[0], p[2], y, y + h + 2, .07, n=5, col=c2, cap=False)
        box3('paint', f, cx - .85, cx + .85, -.85, .85, y + h, y + h + .1, '#4c70c4', 'nsewtb'); T_ = f(cx, 0, y + h + 2.9); Q = [f(cx + a, b, y + h + 1.95) for a, b in ((-1.05, 1.05), (1.05, 1.05), (1.05, -1.05), (-1.05, -1.05))]; [tri('paint', Q[i], Q[(i + 1) % 4], T_, ((0, 0),) * 3, rc) for i in range(4)]; [tri('paint', Q[(i + 1) % 4], Q[i], T_, ((0, 0),) * 3, rc) for i in range(4)]
        for s in (1, -1): b = .86 * s; q = [f(cx - .75, b, y + h + .1), f(cx + .75, b, y + h + .1), f(cx + .75, b, y + h + .8), f(cx - .75, b, y + h + .8)]; quad('paint', *q, None, c3); quad('paint', *q[::-1], None, c3)
    box3('paint', f, .85, 2.55, -.5, .5, y + 1.3, y + 1.42, '#c8a02a', 'nsewtb')
    for b0, l, c, x0, h in ((-.35, 3.2, c1, -.9, 1.5), (-.35, 2.8, '#2f9a66', 4.25, 1.2)):
        s = -1 if x0 < 0 else 1; A_, B_ = [f(x0, b, y + h + .1) for b in (b0, b0 + .7)], [f(x0 + s * l, b, y + .2) for b in (b0, b0 + .7)]
        for q in ([A_[0], A_[1], B_[1], B_[0]], [B_[0], B_[1], A_[1], A_[0]]): quad('paint', *q, None, c)
        for j in (0, 1): u = (0, .28, 0); q = [A_[j], B_[j], tuple(np.add(B_[j], u)), tuple(np.add(A_[j], u))]; quad('paint', *q, None, c); quad('paint', *q[::-1], None, c)
def swing(px, py, ang=0):
    f = Fr(px, py, ang); y = YG(px, py)
    for a in (-1.8, 1.8): [bar('paint', f(a, b, y), f(a, 0, y + 2.3), .07, '#3a9a8b') for b in (-.8, .8)]
    bar('paint', f(-1.8, 0, y + 2.3), f(1.8, 0, y + 2.3), .08, '#c9ccce')
    for a in (-.8, .8): [bar('paint', f(a + d, 0, y + 2.3), f(a + d, 0, y + .5), .025, '#8a8f92') for d in (-.22, .22)]; box3('paint', f, a - .26, a + .26, -.13, .13, y + .45, y + .52, '#2c3d8f', 'nsewtb')
def save(path, root='CheonggyeByucksan'):
    J = dict(asset=dict(version='2.0', generator='make_xi'), extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp'], scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=root, children=[])], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[], buffers=[]); B = bytearray(); by = {}
    def view(b, tg=None): 
        while len(B) % 4: B.append(0)
        v = dict(buffer=0, byteOffset=len(B), byteLength=len(b)); tg and v.update(target=tg); B.extend(b); J['bufferViews'].append(v); return len(J['bufferViews']) - 1
    def acc(a, t, ct, tg): a = np.ascontiguousarray(a); v = view(a.tobytes(), tg); d = dict(bufferView=v, componentType=ct, count=len(a), type=t); t == 'VEC3' and d.update(min=a.min(0).tolist(), max=a.max(0).tolist()); J['accessors'].append(d); return len(J['accessors']) - 1
    for m, s in G.items():
        gl = m in ('front', 'bandwin', 'jglass', 'jglassd'); M = dict(name=m, pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=.85 if not gl else .6)); at_ = {}
        if m in TX: png = m.startswith('shopsign'); J['images'].append(dict(bufferView=view(TX[m][0]), mimeType='image/png' if png else 'image/webp', name=m)); J['textures'].append(dict(sampler=0, source=len(J['images']) - 1) if png else dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=len(J['images']) - 1)))); M['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(J['textures']) - 1)
        if m.startswith(('sign', 'shopsign')): M.update(alphaMode='BLEND')
        elif m in MASK: M.update(alphaMode='MASK', alphaCutoff=.45, doubleSided=True)
        if m == 'canopyg': M.update(doubleSided=True); M['pbrMetallicRoughness']['roughnessFactor'] = .4
        J['materials'].append(M); P = np.array(s[0], np.float32); at_ = dict(POSITION=acc(P, 'VEC3', 5126, 34962), NORMAL=acc(np.array(s[1], np.float32), 'VEC3', 5126, 34962))
        if m in TX: at_['TEXCOORD_0'] = acc(np.array(s[2], np.float32), 'VEC2', 5126, 34962)
        if m in ('paint', 'leaf', 'canopyg'): at_['COLOR_0'] = acc(np.array(s[3], np.float32), 'VEC3', 5126, 34962)
        i = acc(np.array(s[4], np.uint32), 'SCALAR', 5125, 34963); by[m] = len(s[4]) // 3; J['meshes'].append(dict(name=m, primitives=[dict(attributes=at_, indices=i, material=len(J['materials']) - 1)])); J['nodes'].append(dict(name=m, mesh=len(J['meshes']) - 1)); J['nodes'][0]['children'].append(len(J['nodes']) - 1)
    while len(B) % 4: B.append(0)
    J['buffers'] = [dict(byteLength=len(B))]; j = json.dumps(J, ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); open(path, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(B)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(B), b'BIN\0') + bytes(B)); print(path, len(B) // 1024, 'KB 삼각형', sum(by.values()), sorted(by.items(), key=lambda t: -t[1])[:12])

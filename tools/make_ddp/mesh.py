# 작은 GLB 만들기 도구: 재질별로 삼각형을 모아 한 파일로 쓴다. 좌표는 모델 m(raw/1.56)
import json, struct, io, numpy as np, random
from PIL import Image, ImageDraw, ImageFilter, ImageFont
def png(im): b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return b.getvalue()
def noise(n, base, amp, seed, blur=0):
    r = np.random.RandomState(seed); a = r.randn(n, n, 1)
    if blur: a = np.asarray(Image.fromarray(np.uint8(np.clip(a[..., 0] * 40 + 128, 0, 255))).filter(ImageFilter.GaussianBlur(blur)), float)[..., None]; a = (a - a.mean()) / (a.std() + 1e-6)
    return Image.fromarray(np.uint8(np.clip(np.array(base)[None, None] + a * amp, 0, 255)))
def tiles(n, w, h, cols, wts, seed, joint):            # 돌판 바닥(긴 판을 엇갈려 깐다)
    r = random.Random(seed); im = noise(n, (0, 0, 0), 0, seed); d = ImageDraw.Draw(im)
    for j in range(0, n, h):
        o = (j // h % 2) * w // 2
        for i in range(-w, n + w, w): c = r.choices(cols, wts)[0]; t = r.randint(-5, 5); d.rectangle((i + o, j, i + o + w - 1, j + h - 1), fill=tuple(v + t for v in c), outline=joint)
    a = np.asarray(im, float); a[:, :w // 2] = a[:, :w // 2]; return Image.fromarray(np.uint8(np.clip(a + np.random.RandomState(seed).randn(n, n, 1) * 3, 0, 255)))
def skylight():
    im = Image.new('RGB', (256, 256), (62, 66, 72)); d = ImageDraw.Draw(im)
    for i in range(0, 256, 16): d.rectangle((0, i, 256, i + 5), fill=(132, 136, 140))
    for i in range(0, 256, 64): d.rectangle((i, 0, i + 5, 256), fill=(172, 175, 178))
    return im
def stone():
    im = Image.new('RGB', (256, 256), (86, 80, 70)); d = ImageDraw.Draw(im); r = random.Random(4); y = 0
    while y < 256:
        h = r.randint(22, 34); x = -r.randint(0, 30)
        while x < 256: w = r.randint(28, 58); t = r.randint(-16, 14); d.rounded_rectangle((x + 1, y + 1, x + w - 2, y + h - 2), 5, fill=(158 + t, 150 + t, 134 + t)); x += w
        y += h
    return im.filter(ImageFilter.GaussianBlur(.6))
def conc():
    im = noise(256, (196, 189, 176), 4, 3); d = ImageDraw.Draw(im); [d.line((0, y, 256, y), fill=(178, 171, 158)) for y in (0, 128)]; [d.line((x, 0, x, 256), fill=(174, 167, 154)) for x in (0,)]; return im
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def text(s, w, h, bg, fg, size, sub=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, size, index=1); d.text((w / 2, h / 2 if not sub else h * .4), s, font=f, fill=fg, anchor='mm')
    if sub: d.text((w / 2, h * .76), sub, font=ImageFont.truetype(FONT, int(size * .42), index=1), fill=fg, anchor='mm')
    return im
def parkboard():
    im = Image.new('RGB', (768, 192), (52, 55, 58)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 170, 192), fill=(30, 96, 190)); d.text((85, 96), 'P', font=ImageFont.truetype(FONT, 150, index=1), fill='white', anchor='mm'); d.text((465, 70), '공영주차장 동대문', font=ImageFont.truetype(FONT, 62, index=1), fill='white', anchor='mm'); d.text((465, 142), '입구 In   제한높이 1.9m', font=ImageFont.truetype(FONT, 38, index=1), fill='white', anchor='mm'); return im
def metal():                                            # 소방서 은색 마름모 판
    im = noise(256, (170, 173, 174), 3, 7); d = ImageDraw.Draw(im); [d.line((k, 0, k + 256, 256), fill=(140, 143, 145), width=1) for k in range(-256, 256, 32)]; [d.line((k + 256, 0, k, 256), fill=(150, 153, 155), width=1) for k in range(-256, 256, 64)]; return im
W_, G1, G2, G3 = (226, 225, 220), (202, 201, 197), (168, 168, 167), (112, 114, 118)
MAT = {  # 이름: (그림, 그림 한 장이 덮는 m, 색, 거칠기, 금속, 양면, 빛남)
    'pvw': (lambda: tiles(256, 64, 32, [W_, G1], [8, 3], 1, (200, 199, 194)), 7.2, '#ffffff', .85, 0, 0), 'pvg': (lambda: tiles(512, 64, 32, [W_, G1, G2, G3], [5, 5, 3, 2], 2, (176, 176, 172)), 11, '#ffffff', .85, 0, 0),
    'gran': (lambda: noise(128, (206, 204, 198), 6, 5), 3, '#ffffff', .85, 0, 1), 'conc': (conc, 8, '#ffffff', .8, 0, 1), 'grass': (lambda: noise(256, (104, 128, 62), 12, 6, 1), 9, '#ffffff', 1, 0, 0),
    'dirt': (lambda: noise(256, (176, 134, 92), 9, 8, 1), 8, '#ffffff', 1, 0, 0), 'asph': (lambda: noise(128, (84, 85, 87), 5, 9), 5, '#ffffff', .95, 0, 0), 'skyl': (skylight, 12, '#ffffff', .35, .3, 0),
    'stone': (stone, 6, '#ffffff', .95, 0, 1), 'metal': (metal, 7, '#ffffff', .45, .25, 1), 'paint': (None, 1, '#ffffff', .7, 0, 1), 'glass': (None, 1, '#39545c', .15, .3, 1), 'glassc': (None, 1, '#a9d6cf', .1, .1, 1, .42), 'bush': (None, 1, '#ffffff', 1, 0, 0), 'steel': (None, 1, '#c9ccce', .35, .6, 1),
    's_yg': (lambda: text('이간수문전시장', 640, 200, (196, 189, 176), (44, 44, 42), 74, 'Yigansumun Exhibition Hall'), 0, '#ffffff', .8, 0, 0), 's_mem': (lambda: text('동대문운동장기념관', 768, 150, (56, 58, 60), (238, 236, 230), 78), 0, '#ffffff', .8, 0, 0), 's_park': (parkboard, 0, '#ffffff', .6, 0, 0),
    's_pk': (lambda: text('P  주차장', 512, 160, (88, 92, 96), (245, 245, 245), 84), 0, '#ffffff', .6, 0, 0), 's_119': (lambda: text('을지로 119안전센터', 768, 120, (30, 32, 34), (240, 240, 238), 66), 0, '#ffffff', .6, 0, 0), 's_park2': (lambda: text('동대문역사문화공원', 640, 110, (206, 204, 198), (90, 88, 82), 58), 0, '#ffffff', .8, 0, 0)}
hexc = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; lin = lambda c: [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
class Mesh:
    def __init__(s): s.D = {}
    def tri(s, m, P, uv=None, col=None, N=None):        # P: (n*3, 3)
        P = np.asarray(P, float).reshape(-1, 3); n = len(P); k = MAT[m][1]
        if N is None: t = P.reshape(-1, 3, 3); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9); N = np.repeat(f, 3, 0)
        if uv is None:                                  # 면이 보는 쪽에 따라 세 방향 투영
            a = np.abs(N); k = k or 1; h = np.hypot(N[:, 0], N[:, 2]); tx = np.where(h[:, None] > 1e-6, np.stack([-N[:, 2], N[:, 0]], 1) / np.maximum(h, 1e-6)[:, None], (1, 0)); up = a[:, 1] > .6
            uv = np.where(up[:, None], P[:, [0, 2]], np.stack([(P[:, [0, 2]] * tx).sum(1), -P[:, 1]], 1)) / k
        c = np.broadcast_to(lin(hexc(col)) if isinstance(col, str) else (1, 1, 1) if col is None else col, (n, 3)); s.D.setdefault(m, []).append((P, N, np.asarray(uv, float), c))
    def quad(s, m, a, b, c, d, uv=None, col=None): s.tri(m, [a, b, c, a, c, d], uv=None if uv is None else [uv[i] for i in (0, 1, 2, 0, 2, 3)], col=col)
    def box(s, m, c, u, hx, hz, y0, y1, col=None, y1b=None):      # 가운데 c(x,z), 앞쪽 방향 u, 반폭 hx(u쪽)·hz(옆)
        u = np.array(u, float) / np.hypot(*u); v = np.array((-u[1], u[0])); q = [np.array(c) + u * a * hx + v * b * hz for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; y1b = y1 if y1b is None else y1b; t = [y1, y1b, y1b, y1]; V = lambda i, y: (q[i][0], y, q[i][1])
        for i in range(4): j = (i + 1) % 4; s.quad(m, V(j, y0), V(i, y0), V(i, t[i]), V(j, t[j]), col=col)
        s.quad(m, V(3, t[3]), V(2, t[2]), V(1, t[1]), V(0, t[0]), col=col); s.quad(m, V(0, y0), V(1, y0), V(2, y0), V(3, y0), col=col)
    def bar(s, m, a, b, r, col=None, n=5):
        a, b = np.array(a, float), np.array(b, float); w = b - a; w /= np.linalg.norm(w); u = np.cross(w, (0, 1, 0) if abs(w[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(w, u); q = [u * np.cos(t) * r + v * np.sin(t) * r for t in np.linspace(0, 2 * np.pi, n + 1)]
        for i in range(n): s.quad(m, a + q[i], a + q[i + 1], b + q[i + 1], b + q[i], col=col)
    def blob(s, c, r, col, seed=0, squash=.8, m='bush', nu=7, nv=4):
        R = np.random.RandomState(seed); V = []
        for j in range(nv + 1):
            t = np.pi * j / nv; V.append([np.array(c) + r * (1 + .16 * R.rand()) * np.array((np.sin(t) * np.cos(p), np.cos(t) * squash, np.sin(t) * np.sin(p))) for p in np.linspace(0, 2 * np.pi, nu, endpoint=False)])
        L = np.array(lin(hexc(col)))
        for j in range(nv):
            for i in range(nu):
                a, b, d, e = V[j][i], V[j][(i + 1) % nu], V[j + 1][(i + 1) % nu], V[j + 1][i]; T = [a, b, d, a, d, e]; N = np.array([(p - c) / np.linalg.norm(p - c) for p in T]); s.tri(m, T, col=np.array([L * (.62 + .5 * (n[1] * .5 + .5)) for n in N]), N=N, uv=np.zeros((6, 2)))
    def write(s, path):
        B = bytearray(); bv, ac, im, tx, ms, pr = [], [], [], [], [], []
        def view(b, tgt=None): 
            while len(B) % 4: B.append(0)
            bv.append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **({'target': tgt} if tgt else {}))); B.extend(b); return len(bv) - 1
        def acc(a, t, ct, mm=False): a = np.ascontiguousarray(a); ac.append(dict(bufferView=view(a.tobytes(), 34963 if t == 'SCALAR' else 34962), componentType=ct, count=len(a), type=t, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}))); return len(ac) - 1
        n = 0
        for m, L in s.D.items():
            P, N, U, C = (np.concatenate([l[i] for l in L]) for i in range(4)); K = np.round(np.hstack([P * 400, N * 50, U * 400, C * 100])).astype(np.int64); _, ix, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); n += len(P) // 3
            t = MAT[m]; q = dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=lin(hexc(t[2])) + [t[6] if len(t) > 6 else 1], roughnessFactor=t[3], metallicFactor=t[4]), doubleSided=bool(t[5]))
            if len(t) > 6: q['alphaMode'] = 'BLEND'
            if t[0]: im.append(dict(bufferView=view(png(t[0]())), mimeType='image/png')); tx.append(dict(source=len(im) - 1, sampler=0)); q['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(tx) - 1)
            ms.append(q); at = dict(POSITION=acc(P[ix].astype('<f4'), 'VEC3', 5126, True), NORMAL=acc(N[ix].astype('<f4'), 'VEC3', 5126)); 
            if t[0]: at['TEXCOORD_0'] = acc(U[ix].astype('<f4'), 'VEC2', 5126)
            if np.ptp(C, axis=0).max() > 0 or C.min() < .999: at['COLOR_0'] = acc(C[ix].astype('<f4'), 'VEC3', 5126)
            pr.append(dict(name=m, primitives=[dict(attributes=at, indices=acc(inv.ravel().astype('<u4'), 'SCALAR', 5125), material=len(ms) - 1)]))
        J = dict(asset=dict(version='2.0', generator='make_ddp'), scene=0, scenes=[dict(nodes=list(range(len(pr))))], nodes=[dict(mesh=i, name=p['name']) for i, p in enumerate(pr)], meshes=pr, materials=ms, textures=tx, images=im, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], bufferViews=bv, accessors=ac, buffers=[dict(byteLength=len(B))]); [J.pop(k) for k in ('textures', 'images') if not J[k]]
        j = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
        while len(B) % 4: B.append(0)
        open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); print(path, '삼각형', n, round((len(j) + len(B)) / 1e6, 2), 'MB')

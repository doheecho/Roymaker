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
def stone():
    im = Image.new('RGB', (256, 256), (86, 80, 70)); d = ImageDraw.Draw(im); r = random.Random(4); y = 0
    while y < 256:
        h = r.randint(22, 34); x = -r.randint(0, 30)
        while x < 256: w = r.randint(28, 58); t = r.randint(-16, 14); d.rounded_rectangle((x + 1, y + 1, x + w - 2, y + h - 2), 5, fill=(158 + t, 150 + t, 134 + t)); x += w
        y += h
    return im.filter(ImageFilter.GaussianBlur(.6))
def conc():
    im = noise(256, (216, 210, 198), 4, 3); d = ImageDraw.Draw(im); [d.line((0, y, 256, y), fill=(178, 171, 158)) for y in (0, 128)]; [d.line((x, 0, x, 256), fill=(174, 167, 154)) for x in (0,)]; return im
FONT = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'
def text(s, w, h, bg, fg, size, sub=None):
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONT, size, index=1); d.text((w / 2, h / 2 if not sub else h * .4), s, font=f, fill=fg, anchor='mm')
    if sub: d.text((w / 2, h * .76), sub, font=ImageFont.truetype(FONT, int(size * .42), index=1), fill=fg, anchor='mm')
    return im
def blocks(w, h, c, joint, seed, rough=5):              # 화강석 쌓기(옹벽)
    im = noise(256, c, rough, seed); d = ImageDraw.Draw(im); r = random.Random(seed)
    for j in range(0, 256, h):
        for i in range(-w, 256 + w, w): o = (j // h % 2) * w // 2 + r.randint(-5, 5); d.line((i + o, j, i + o, j + h), fill=joint, width=2)
        d.line((0, j, 256, j), fill=joint, width=2)
    return im
def bricks(c, joint, seed, w=32, h=16):
    im = Image.new('RGB', (256, 256), joint); d = ImageDraw.Draw(im); r = random.Random(seed)
    for j in range(0, 256, h):
        for i in range(-w, 256 + w, w): t = r.randint(-14, 12); o = (j // h % 2) * w // 2; d.rectangle((i + o + 1, j + 1, i + o + w - 2, j + h - 2), fill=tuple(v + t for v in c))
    return im
def flag():                                             # 널돌(모양이 제각각인 판석)
    r = np.random.RandomState(8); P = r.rand(46, 2) * 256; y, x = np.mgrid[0:256, 0:256]; D = np.min([[np.hypot((x - p[0] + a) , (y - p[1] + b)) for a in (-256, 0, 256) for b in (-256, 0, 256)] for p in P], axis=1); o = np.sort(D, 0); k = np.argmin(D, 0); t = r.randint(-16, 14, 46)[k]; a = np.stack([196 + t, 192 + t, 182 + t], -1); a[(o[1] - o[0]) < 3.2] = (150, 146, 138); return Image.fromarray(np.uint8(a))
def curtain():                                          # 짙은 유리 커튼월: 검은 창살
    im = noise(256, (54, 74, 84), 3, 4, 2); d = ImageDraw.Draw(im); a = np.asarray(im, float); a *= np.linspace(1.35, .8, 256)[:, None, None]; im = Image.fromarray(np.uint8(np.clip(a, 0, 255))); d = ImageDraw.Draw(im)
    for x in range(0, 256, 64): d.rectangle((x, 0, x + 5, 256), fill=(30, 33, 36))
    for y in (0, 64, 150, 210): d.rectangle((0, y, 256, y + 4), fill=(34, 38, 41))
    return im
def solar():
    im = Image.new('RGB', (128, 128), (36, 48, 78)); d = ImageDraw.Draw(im); [d.line((k, 0, k, 128), fill=(70, 84, 116)) for k in range(0, 128, 16)]; [d.line((0, k, 128, k), fill=(70, 84, 116)) for k in range(0, 128, 16)]; [d.rectangle(q, fill=(186, 192, 200)) for q in ((0, 0, 3, 128), (64, 0, 66, 128), (0, 0, 128, 3))]; return im
def board():                                            # 거푸집 무늬 콘크리트(세로 골)
    im = noise(256, (216, 208, 192), 5, 13); d = ImageDraw.Draw(im); [d.line((k, 0, k, 256), fill=(196, 187, 170)) for k in range(0, 256, 16)]; return im
def winband(): 
    im = noise(256, (222, 212, 192), 4, 15); d = ImageDraw.Draw(im); d.rectangle((0, 84, 256, 196), fill=(62, 78, 88)); [d.rectangle((k, 84, k + 5, 196), fill=(214, 208, 194)) for k in range(0, 256, 43)]; d.line((0, 250, 256, 250), fill=(170, 160, 140), width=3); return im
def mesh_f():                                           # 테니스장 짙은 그물
    im = Image.new('RGBA', (64, 64), (26, 34, 52, 190)); d = ImageDraw.Draw(im); [d.line((k, 0, k, 64), fill=(18, 24, 36, 235)) for k in range(0, 64, 8)]; [d.line((0, k, 64, k), fill=(18, 24, 36, 235)) for k in range(0, 64, 8)]; return im
MJ = '/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc'
def letters(s, w, h, fg, size, font=FONT):              # 바탕이 투명한 글자
    im = Image.new('RGBA', (w, h), fg + (0,)); ImageDraw.Draw(im).text((w / 2, h / 2), s, font=ImageFont.truetype(font, size, index=1), fill=fg + (255,), anchor='mm'); return im
def poster(t, sub, bg, fg, deco, w=640, h=360, seed=1): # 공연 안내판: 글자와 단순한 무늬만(실제 포스터 그림은 쓰지 않는다)
    im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); r = random.Random(seed)
    for i in range(5): R = h * (.9 - i * .16); d.ellipse((w * .8 - R / 2, h * .5 - R / 2, w * .8 + R / 2, h * .5 + R / 2), outline=deco, width=max(4, int(h * .02)))
    f = ImageFont.truetype(MJ, int(min(h * .26, w * .1)), index=1); d.text((w * .07, h * .42), t, font=f, fill=fg, anchor='lm'); d.text((w * .07, h * .7), sub, font=ImageFont.truetype(FONT, int(min(h * .1, w * .05)), index=1), fill=fg, anchor='lm'); d.rectangle((0, 0, w - 1, h - 1), outline=(150, 152, 155), width=7); return im
def tower(bg, fg, deco, t, sub):                        # 세로 현수막 탑
    w, h = 320, 860; im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im); 
    for i in range(9): y = h * .84 + i * 14; d.arc((-80 - i * 10, y - 120, w + 80 + i * 10, y + 200), 190, 350, fill=deco, width=7)
    f = ImageFont.truetype(MJ, 118, index=1); [d.text((w / 2, 110 + i * 126), c, font=f, fill=fg, anchor='mm') for i, c in enumerate(t)]; d.text((w / 2, h - 36), sub, font=ImageFont.truetype(FONT, 26, index=1), fill=fg, anchor='mm'); return im
W_ = (232, 226, 214)
MAT = {  # 이름: (그림, 그림 한 장이 덮는 m, 색, 거칠기, 금속, 양면, 빛남)
    'plz': (lambda: tiles(512, 64, 64, [W_, (224, 217, 203), (238, 233, 223)], [6, 3, 2], 2, (206, 199, 186)), 9.6, '#ffffff', .85, 0, 0), 'gran': (lambda: noise(128, (203, 199, 190), 6, 5), 3, '#ffffff', .85, 0, 1), 'conc': (conc, 8, '#ffffff', .85, 0, 1),
    'asph': (lambda: noise(128, (92, 92, 94), 5, 9), 5, '#ffffff', .95, 0, 0), 'brickr': (lambda: bricks((158, 104, 84), (120, 86, 74), 2), 3.2, '#ffffff', .95, 0, 0), 'brick': (lambda: bricks((178, 112, 74), (150, 130, 112), 5), 2.2, '#ffffff', .95, 0, 1), 'redp': (lambda: noise(128, (168, 88, 70), 6, 6), 4, '#ffffff', .95, 0, 0), 'stonep': (flag, 6, '#ffffff', .9, 0, 0),
    'turf': (lambda: noise(128, (70, 130, 62), 7, 11), 3, '#ffffff', 1, 0, 0), 'wood': (lambda: tiles(128, 128, 16, [(150, 118, 84), (138, 108, 78)], [1, 1], 4, (96, 74, 54)), 3, '#ffffff', .9, 0, 0), 'court': (lambda: noise(128, (70, 128, 184), 3, 12), 4, '#ffffff', .9, 0, 0), 'grass': (lambda: noise(256, (104, 126, 64), 11, 6, 1), 9, '#ffffff', 1, 0, 0), 'dry': (lambda: noise(256, (134, 126, 74), 13, 16, 1), 9, '#ffffff', 1, 0, 0), 'floor': (lambda: noise(256, (50, 62, 36), 10, 8, 1), 10, '#ffffff', 1, 0, 0),
    'gwall': (lambda: blocks(64, 32, (190, 180, 162), (128, 120, 106), 4, 9), 6.4, '#ffffff', .95, 0, 1), 'rock': (stone, 5, '#ffffff', .95, 0, 1), 'curt': (curtain, 6, '#ffffff', .22, .25, 1), 'board': (board, 5, '#ffffff', .9, 0, 1), 'solar': (solar, 2.6, '#ffffff', .3, .2, 1), 'band': (winband, 4.3, '#ffffff', .8, 0, 1), 'mesh': (mesh_f, 1.2, '#ffffff', .9, 0, 1, 'BLEND'),
    'paint': (None, 1, '#ffffff', .75, 0, 1), 'metal': (None, 1, '#aeb6c0', .45, .35, 1), 'glassc': (None, 1, '#a9d6cf', .1, .1, 1, .36), 'leaf': (None, 1, '#ffffff', 1, 0, 0), 'steel': (None, 1, '#c9ccce', .35, .6, 1)}
SIGN = {
    's_roof': (lambda: letters('국립극장', 900, 220, (246, 246, 242), 200), 0, '#ffffff', .6, 0, 1, 'MASK'), 's_wall': (lambda: letters('국립극장', 900, 240, (250, 250, 248), 215), 0, '#ffffff', .6, 0, 1, 'MASK'), 's_sky': (lambda: letters('하늘극장', 700, 170, (246, 246, 242), 150), 0, '#ffffff', .6, 0, 1, 'MASK'), 's_dal': (lambda: letters('달오름극장', 860, 170, (246, 246, 242), 150), 0, '#ffffff', .6, 0, 1, 'MASK'), 's_hae': (lambda: letters('해오름극장', 860, 170, (246, 246, 242), 150), 0, '#ffffff', .6, 0, 1, 'MASK'),
    's_mus': (lambda: letters('공연예술박물관', 1100, 170, (70, 62, 52), 140), 0, '#ffffff', .6, 0, 1, 'MASK'), 's_byeol': (lambda: letters('별별실감극장', 900, 170, (70, 62, 52), 130), 0, '#ffffff', .6, 0, 1, 'MASK'), 's_ten': (lambda: text('장충테니스장', 640, 150, (38, 74, 128), (250, 250, 246), 92), 0, '#ffffff', .7, 0, 1), 's_mon': (lambda: text('3·1독립운동기념탑', 1100, 150, (150, 152, 150), (34, 34, 32), 104), 0, '#ffffff', .8, 0, 1),
    's_t1': (lambda: tower((240, 232, 212), (48, 44, 70), (196, 96, 70), '국립극장', '해오름 · 달오름 · 하늘'), 0, '#ffffff', .8, 0, 1), 's_t2': (lambda: tower((52, 46, 92), (244, 238, 222), (226, 178, 84), '국립창극단', '레퍼토리시즌'), 0, '#ffffff', .8, 0, 1), 's_t3': (lambda: tower((44, 44, 48), (240, 238, 232), (150, 160, 176), '국립무용단', '레퍼토리시즌'), 0, '#ffffff', .8, 0, 1),
    's_p1': (lambda: poster('국립창극단', '국립극장 레퍼토리시즌', (184, 42, 50), (252, 246, 236), (226, 120, 104)), 0, '#ffffff', .6, 0, 1), 's_p2': (lambda: poster('국립무용단', '국립극장 레퍼토리시즌', (214, 72, 150), (255, 250, 252), (250, 176, 214), seed=2), 0, '#ffffff', .6, 0, 1), 's_p3': (lambda: poster('국립국악관현악단', '국립극장 레퍼토리시즌', (126, 168, 62), (250, 252, 240), (186, 212, 132), seed=3), 0, '#ffffff', .6, 0, 1), 's_p4': (lambda: poster('국립극장', '해오름 · 달오름 · 하늘', (244, 243, 240), (34, 34, 38), (200, 196, 188), seed=4), 0, '#ffffff', .6, 0, 1), 's_p5': (lambda: poster('완창판소리', '국립극장 하늘', (122, 174, 204), (26, 38, 62), (196, 224, 238), seed=5), 0, '#ffffff', .6, 0, 1)}
MAT.update(SIGN)
hexc = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; lin = lambda c: [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
_t = (1 + 5 ** .5) / 2; _l = (1 + _t * _t); _ICO = [((x * _t + y) / _l, (y * _t - x) / _l, z / _l ** .5) for x, y, z in ((-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1))]
_FACE = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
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
    def blob(s, c, r, col, seed=0, squash=.8, m='leaf', nu=7, nv=4):
        R = np.random.RandomState(seed); V = []
        for j in range(nv + 1):
            t = np.pi * j / nv; V.append([np.array(c) + r * (1 + .16 * R.rand()) * np.array((np.sin(t) * np.cos(p), np.cos(t) * squash, np.sin(t) * np.sin(p))) for p in np.linspace(0, 2 * np.pi, nu, endpoint=False)])
        L = np.array(lin(hexc(col)))
        for j in range(nv):
            for i in range(nu):
                a, b, d, e = V[j][i], V[j][(i + 1) % nu], V[j + 1][(i + 1) % nu], V[j + 1][i]; T = [a, b, d, a, d, e]; N = np.array([(p - c) / np.linalg.norm(p - c) for p in T]); s.tri(m, T, col=np.array([L * (.62 + .5 * (n[1] * .5 + .5)) for n in N]), N=N, uv=np.zeros((6, 2)))
    def ico(s, c, r, col, seed=0, squash=.84, m='leaf'):    # 나무 규칙: 잎 덩어리는 20면체
        R = np.random.RandomState(seed); tw = R.rand() * 6.28; ct, st = np.cos(tw), np.sin(tw); V = np.array([(x * ct - z * st, y, x * st + z * ct) for x, y, z in _ICO]); P = np.array(c) + V * (r, r * squash, r); L = np.array(lin(hexc(col))); I = np.array(_FACE).ravel(); s.tri(m, P[I], N=V[I], uv=np.zeros((60, 2)), col=L * (.66 + .5 * (V[I][:, 1:2] * .5 + .5)))
    def cone5(s, c, r, h, col, seed=0, m='leaf'):           # 소나무 원뿔: 옆 5면 + 밑면
        th = np.linspace(0, 2 * np.pi, 6) + seed * 1.7; L = np.array(lin(hexc(col))); c = np.array(c, float); q = [c + (r * np.cos(t), 0, r * np.sin(t)) for t in th]
        for a, b in zip(q, q[1:]): s.tri(m, [c + (0, h, 0), b, a], uv=np.zeros((3, 2)), col=np.array([L * 1.15, L * .8, L * .8])); s.tri(m, [c, a, b], uv=np.zeros((3, 2)), col=L * .45)
    def write(s, path):
        B = bytearray(); bv, ac, im, tx, ms, pr = [], [], [], [], [], []
        def view(b, tgt=None): 
            while len(B) % 4: B.append(0)
            bv.append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **({'target': tgt} if tgt else {}))); B.extend(b); return len(bv) - 1
        def acc(a, t, ct, mm=False): a = np.ascontiguousarray(a); ac.append(dict(bufferView=view(a.tobytes(), 34963 if t == 'SCALAR' else 34962), componentType=ct, count=len(a), type=t, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}))); return len(ac) - 1
        n = 0
        for m, L in s.D.items():
            P, N, U, C = (np.concatenate([l[i] for l in L]) for i in range(4)); K = np.round(np.hstack([P * 400, N * 50, U * 400, C * 100])).astype(np.int64); _, ix, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); n += len(P) // 3
            t = MAT[m]; q = dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=lin(hexc(t[2])) + [t[6] if len(t) > 6 and not isinstance(t[6], str) else 1], roughnessFactor=t[3], metallicFactor=t[4]), doubleSided=bool(t[5]))
            if len(t) > 6: q['alphaMode'] = t[6] if isinstance(t[6], str) else 'BLEND'
            if t[0]: im.append(dict(bufferView=view(png(t[0]())), mimeType='image/png')); tx.append(dict(source=len(im) - 1, sampler=0)); q['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(tx) - 1)
            if m.startswith('s_') and t[0]: q.update(emissiveTexture=dict(index=len(tx) - 1), emissiveFactor=[.38] * 3)
            ms.append(q); at = dict(POSITION=acc(P[ix].astype('<f4'), 'VEC3', 5126, True), NORMAL=acc(N[ix].astype('<f4'), 'VEC3', 5126)); 
            if t[0]: at['TEXCOORD_0'] = acc(U[ix].astype('<f4'), 'VEC2', 5126)
            if np.ptp(C, axis=0).max() > 0 or C.min() < .999: at['COLOR_0'] = acc(C[ix].astype('<f4'), 'VEC3', 5126)
            pr.append(dict(name=m, primitives=[dict(attributes=at, indices=acc(inv.ravel().astype('<u4'), 'SCALAR', 5125), material=len(ms) - 1)]))
        J = dict(asset=dict(version='2.0', generator='make_theater'), scene=0, scenes=[dict(nodes=list(range(len(pr))))], nodes=[dict(mesh=i, name=p['name']) for i, p in enumerate(pr)], meshes=pr, materials=ms, textures=tx, images=im, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], bufferViews=bv, accessors=ac, buffers=[dict(byteLength=len(B))]); [J.pop(k) for k in ('textures', 'images') if not J[k]]
        j = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
        while len(B) % 4: B.append(0)
        open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); print(path, '삼각형', n, round((len(j) + len(B)) / 1e6, 2), 'MB')

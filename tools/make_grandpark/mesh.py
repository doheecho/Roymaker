# 작은 GLB 만들기 도구: 재질별로 삼각형을 모아 한 파일로 쓴다. 단위는 모델 m(y는 위)
import json, struct, io, os, random, numpy as np
from math import *
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import mapbox_earcut as ec
VF = os.environ.get('GP_FONTS') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fonts/')
hexc = lambda s: tuple(int(s[i:i + 2], 16) / 255 for i in (1, 3, 5)); lin = lambda c: [((v + .055) / 1.055) ** 2.4 if v > .04045 else v / 12.92 for v in c]
def noise(n, base, amp, seed, blur=0, m=1):
    r = np.random.RandomState(seed); a = r.randn(n, n)
    if blur: q = np.tile(a, (3, 3)); q = np.asarray(Image.fromarray(np.uint8(np.clip(q * 40 + 128, 0, 255))).filter(ImageFilter.GaussianBlur(blur)), float)[n:2 * n, n:2 * n]; a = (q - q.mean()) / (q.std() + 1e-6)
    return Image.fromarray(np.uint8(np.clip(np.array(base)[None, None] + a[..., None] * amp, 0, 255)))
def mix(im, im2, k): return Image.blend(im, im2, k)
def spots(im, cols, n, r0, r1, seed):
    d = ImageDraw.Draw(im); r = random.Random(seed); w = im.width
    for _ in range(n):
        x, y, s, c = r.randrange(w), r.randrange(w), r.uniform(r0, r1), r.choice(cols)
        for a in (-w, 0, w):
            for b in (-w, 0, w):
                if -s < x + a < w + s and -s < y + b < w + s: d.ellipse((x + a - s, y + b - s, x + a + s, y + b + s), fill=c)
    return im
def bricks(c, joint, seed, w=32, h=16, n=256, v=13, off=True):
    im = Image.new('RGB', (n, n), joint); d = ImageDraw.Draw(im); r = random.Random(seed)
    for j in range(0, n, h):
        row = [r.randint(-v, v) for _ in range(n // w)]
        for i in range(-1, n // w + 1): t = row[i % (n // w)]; o = (j // h % 2) * w // 2 if off else 0; d.rectangle((i * w + o + 1, j + 1, i * w + o + w - 2, j + h - 2), fill=tuple(int(q + t) for q in c))
    return mix(im, noise(n, c, 14, seed), .18)
def grass(): return spots(spots(noise(256, (112, 140, 62), 9, 1, 2), [(100, 130, 54), (126, 152, 72), (134, 156, 80)], 900, 1, 3, 2), [(150, 166, 96), (92, 120, 48)], 400, .6, 1.4, 3)
def forest(): return spots(spots(noise(256, (88, 106, 52), 8, 4, 3), [(80, 100, 46), (98, 112, 56), (106, 108, 60), (74, 94, 42)], 700, 2, 6, 5), [(128, 116, 66), (112, 104, 56), (120, 134, 70)], 260, .7, 1.6, 6)
def asphalt(): return spots(noise(256, (92, 92, 94), 7, 7), [(108, 108, 110), (78, 78, 80)], 1200, .5, 1.3, 8)
def pathm(): return spots(noise(256, (128, 116, 108), 8, 9), [(146, 130, 120), (110, 98, 92), (150, 120, 108)], 1400, .5, 1.4, 10)
def granite(): return mix(bricks((196, 194, 188), (150, 148, 142), 11, 64, 64, v=8), noise(256, (196, 194, 188), 12, 12), .3)
def sand(): return spots(noise(256, (206, 180, 134), 7, 13, 1), [(222, 198, 152), (186, 160, 116)], 500, .6, 1.6, 14)
def play(): return spots(noise(256, (158, 160, 158), 5, 15, 2), [(148, 150, 148), (170, 172, 170)], 300, 1, 4, 16)
def turf():
    im = noise(256, (52, 122, 62), 6, 17); d = ImageDraw.Draw(im, 'RGBA'); d.rectangle((0, 0, 256, 127), fill=(255, 255, 255, 14)); return im
def water():
    a = noise(256, (66, 92, 84), 7, 18, 7); return mix(a, noise(256, (88, 116, 108), 9, 19, 3), .35)
def pool(): 
    im = noise(256, (78, 176, 214), 8, 20, 5); d = ImageDraw.Draw(im, 'RGBA'); [d.line((0, k, 256, k), fill=(255, 255, 255, 40)) for k in range(0, 256, 32)]; [d.line((k, 0, k, 256), fill=(255, 255, 255, 40)) for k in range(0, 256, 32)]; return im
def planks(c=(138, 104, 70), n=8, seed=21):
    im = Image.new('RGB', (256, 256), c); d = ImageDraw.Draw(im); r = random.Random(seed); h = 256 // n
    for j in range(n): t = r.randint(-16, 14); d.rectangle((0, j * h, 256, j * h + h - 2), fill=tuple(v + t for v in c)); d.line((0, j * h + h - 1, 256, j * h + h - 1), fill=tuple(int(v * .5) for v in c))
    return mix(im, noise(256, c, 16, seed), .2)
def conc(c=(188, 184, 176)): 
    im = noise(256, c, 5, 22, 4); d = ImageDraw.Draw(im); [d.line((0, y, 256, y), fill=tuple(int(v * .86) for v in c)) for y in (0, 128)]; d.line((0, 0, 0, 256), fill=tuple(int(v * .86) for v in c)); return im
def rawconc():                                          # 꿈마루: 물때 낀 노출콘크리트
    a = np.asarray(noise(256, (164, 156, 142), 8, 23, 3), float); r = np.random.RandomState(24); z = np.asarray(Image.fromarray(np.uint8(r.rand(5, 48) * 255)).resize((256, 256), 3), float) / 255 - .5; im = Image.fromarray(np.uint8(np.clip(a + z[..., None] * 46, 0, 255))); d = ImageDraw.Draw(im); [d.line((x, 0, x, 256), fill=(138, 130, 118)) for x in range(0, 256, 64)]; return im
def rubble(c=(156, 146, 128), joint=(96, 90, 80), seed=25):
    r = np.random.RandomState(seed); P = r.rand(64, 2) * 256; y, x = np.mgrid[0:256, 0:256]; D = np.min([[np.hypot(x - p[0] + a, y - p[1] + b) for a in (-256, 0, 256) for b in (-256, 0, 256)] for p in P], axis=1); o = np.sort(D, 0); k = np.argmin(D, 0); t = r.randint(-26, 24, 64)[k]; a = np.stack([c[i] + t for i in range(3)], -1).astype(float); a[(o[1] - o[0]) < 3.4] = joint; return Image.fromarray(np.uint8(np.clip(a, 0, 255))).filter(ImageFilter.GaussianBlur(.6))
def rockw(c=(206, 168, 142)):                           # 맹수마을 인조암
    a = np.asarray(noise(256, c, 12, 26, 9), float) + np.asarray(noise(256, (0, 0, 0), 0, 1), float); r = np.random.RandomState(27); z = np.asarray(Image.fromarray(np.uint8(np.tile(r.rand(14, 6), (1, 1)) * 255)).resize((256, 256), 3), float) / 255 - .5; return Image.fromarray(np.uint8(np.clip(a + z[..., None] * 58 + r.randn(256, 256, 1) * 5, 0, 255)))
def rtile(c=(96, 101, 106), seed=28):                     # 기와: 세로 골, 가로 겹침
    im = Image.new('RGB', (256, 256), c); a = np.asarray(im, float); x = np.arange(256) / 32 % 1; k = np.where(x < .45, 34 * np.sin(x / .45 * pi), -22); y = np.arange(256) / 32 % 1; a = a + k[None, :, None] - np.where(y > .88, 18, 0)[:, None, None]; r = np.random.RandomState(seed); a += r.randint(-7, 7, (8, 8)).repeat(32, 0).repeat(32, 1)[..., None]; return Image.fromarray(np.uint8(np.clip(a, 0, 255)))
def dan():                                              # 단청 처마 밑: 녹색 바탕 서까래
    im = Image.new('RGB', (256, 256), (46, 92, 84)); d = ImageDraw.Draw(im)
    for i in range(0, 256, 32): d.rectangle((i + 4, 0, i + 20, 256), fill=(64, 122, 108)); d.rectangle((i + 4, 200, i + 20, 222), fill=(186, 74, 58)); d.rectangle((i + 4, 226, i + 20, 236), fill=(222, 196, 120)); d.ellipse((i + 7, 238, i + 17, 250), fill=(232, 226, 206))
    return im
def danb():                                             # 창방·평방 띠
    im = Image.new('RGB', (256, 64), (58, 112, 100)); d = ImageDraw.Draw(im)
    for i in range(0, 256, 64): d.rectangle((i, 8, i + 12, 56), fill=(184, 72, 56)); d.rectangle((i + 14, 8, i + 18, 56), fill=(226, 204, 140)); d.ellipse((i + 30, 18, i + 56, 46), fill=(206, 140, 96)); d.ellipse((i + 37, 25, i + 49, 39), fill=(58, 86, 130))
    d.line((0, 4, 256, 4), fill=(232, 226, 206), width=3); d.line((0, 60, 256, 60), fill=(232, 226, 206), width=3); return im
def glass(c=(92, 128, 140), fr=(66, 72, 76), nx=4, ny=4, seed=29):
    a = np.asarray(noise(256, c, 4, seed, 6), float) * np.linspace(1.22, .84, 256)[:, None, None]; im = Image.fromarray(np.uint8(np.clip(a, 0, 255))); d = ImageDraw.Draw(im); r = random.Random(seed)
    for j in range(ny):
        for i in range(nx): t = r.randint(-16, 18); x, y = i * 256 // nx, j * 256 // ny; d.rectangle((x + 3, y + 3, x + 256 // nx - 3, y + 256 // ny - 3), fill=tuple(int(v + t) for v in im.getpixel((x + 10, y + 10)))); d.line((x + 8, y + 256 // ny - 12, x + 256 // nx - 12, y + 10), fill=tuple(min(255, int(v + t + 20)) for v in im.getpixel((x + 10, y + 10))), width=3)
    [d.rectangle((i * 256 // nx - 3, 0, i * 256 // nx + 2, 256), fill=fr) for i in range(nx + 1)]; [d.rectangle((0, j * 256 // ny - 3, 256, j * 256 // ny + 2), fill=fr) for j in range(ny + 1)]; return im
def panels(c=(150, 158, 166), nx=8, ny=4, seed=30, slit=False):
    im = noise(256, c, 3, seed, 4); d = ImageDraw.Draw(im); r = random.Random(seed)
    for i in range(nx): t = r.randint(-7, 7); d.rectangle((i * 256 // nx + 1, 0, (i + 1) * 256 // nx - 1, 256), fill=tuple(v + t for v in c)); d.line((i * 256 // nx, 0, i * 256 // nx, 256), fill=tuple(int(v * .78) for v in c))
    if ny: [d.line((0, j * 256 // ny, 256, j * 256 // ny), fill=tuple(int(v * .8) for v in c)) for j in range(ny)]
    if slit: [d.rectangle((x, y, x + 9, y + h), fill=(52, 62, 72)) for x, y, h in ((28, 30, 90), (92, 96, 120), (150, 20, 110), (214, 120, 100))]
    return im
def winwall(c=(216, 208, 192), g=(70, 88, 98), nx=4, ny=3, seed=31, wf=.62, hf=.55):   # 창이 줄지은 벽(한 칸 = 한 층)
    im = noise(256, c, 4, seed, 3); d = ImageDraw.Draw(im); w, h = 256 / nx, 256 / ny
    for j in range(ny):
        for i in range(nx): x0, y0 = (i + .5 - wf / 2) * w, (j + .5 - hf / 2) * h; d.rectangle((x0 - 3, y0 - 3, x0 + w * wf + 3, y0 + h * hf + 3), fill=tuple(int(v * .82) for v in c)); d.rectangle((x0, y0, x0 + w * wf, y0 + h * hf), fill=g); d.line((x0 + w * wf / 2, y0, x0 + w * wf / 2, y0 + h * hf), fill=(200, 200, 196), width=3); d.polygon([(x0 + 2, y0 + h * hf * .7), (x0 + w * wf * .4, y0 + 2), (x0 + 2, y0 + 2)], fill=tuple(min(255, v + 26) for v in g))
    return im
def solar():
    im = Image.new('RGB', (128, 128), (38, 50, 82)); d = ImageDraw.Draw(im); [d.line((k, 0, k, 128), fill=(74, 88, 120)) for k in range(0, 128, 16)]; [d.line((0, k, 128, k), fill=(74, 88, 120)) for k in range(0, 128, 16)]; [d.rectangle(q, fill=(190, 196, 204)) for q in ((0, 0, 3, 128), (64, 0, 66, 128), (0, 0, 128, 3))]; return im
def stripes(cols, n=256):
    im = Image.new('RGB', (n, 32), cols[0]); d = ImageDraw.Draw(im); w = n / len(cols); [d.rectangle((i * w, 0, (i + 1) * w - 1, 32), fill=c) for i, c in enumerate(cols)]; return im
def fencet(c=(70, 110, 70)):                            # 철망 담: 살만 남기고 비운다
    im = Image.new('RGBA', (128, 128), c + (0,)); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 3, 128), fill=c + (255,)) for x in range(0, 128, 12)]; [d.rectangle((0, y, 128, y + 4), fill=c + (255,)) for y in (2, 60, 120)]; return im
def netm(c=(60, 64, 70)):
    im = Image.new('RGBA', (128, 128), c + (0,)); d = ImageDraw.Draw(im); [d.line((k, 0, k + 128, 128), fill=c + (255,), width=3) for k in range(-128, 128, 32)]; [d.line((k, 128, k + 128, 0), fill=c + (255,), width=3) for k in range(-128, 128, 32)]; return im
def thatch(): 
    im = noise(256, (150, 134, 100), 14, 32); d = ImageDraw.Draw(im); r = random.Random(33)
    for _ in range(900): x, y = r.randrange(256), r.randrange(256); t = r.randint(-34, 34); d.line((x, y, x + r.randint(-3, 3), y + r.randint(14, 36)), fill=(150 + t, 134 + t, 100 + t))
    return im
def gabion():
    im = rubble((140, 144, 142), (64, 66, 66), 34); d = ImageDraw.Draw(im); [d.line((k, 0, k, 256), fill=(188, 192, 194), width=2) for k in range(0, 256, 26)]; [d.line((0, k, 256, k), fill=(188, 192, 194), width=2) for k in range(0, 256, 26)]; return im
def membrane():
    im = noise(256, (238, 238, 234), 2, 35, 6); d = ImageDraw.Draw(im); [d.line((k, 0, k, 256), fill=(216, 216, 212), width=2) for k in range(0, 256, 64)]; return im
def seats(): return planks((112, 78, 62), 6, 36)
def copper(): return panels((96, 150, 128), 8, 0, 37)
# 이름: (무늬, 한 장의 크기 m, 색, 거칠기, 금속, 양면, 투명)
MAT = dict(lawn=(grass, 5, '#ffffff', .95, 0, 0), forest=(forest, 6, '#ffffff', .97, 0, 0), path=(pathm, 4, '#ffffff', .95, 0, 0), brick=(lambda: bricks((158, 82, 66), (120, 72, 62), 40), 2.4, '#ffffff', .9, 0, 0), gran=(granite, 4, '#ffffff', .8, 0, 0), asph=(asphalt, 4, '#ffffff', .95, 0, 0), lane=(asphalt, 4, '#d8d8dc', .95, 0, 0),
    sand=(sand, 4, '#ffffff', .97, 0, 0), conc=(conc, 6, '#ffffff', .88, 0, 0), turf=(turf, 14, '#ffffff', .95, 0, 0), water=(water, 16, '#ffffff', .12, .1, 0), pool=(pool, 6, '#ffffff', .1, 0, 0), track=(None, 1, '#a8543f', .9, 0, 0), wood=(planks, 1.6, '#ffffff', .85, 0, 1), soil=(lambda: noise(256, (122, 92, 64), 10, 41, 1), 4, '#ffffff', .97, 0, 0), rubber=(None, 1, '#4f9a7c', .9, 0, 0), play=(play, 7, '#ffffff', .9, 0, 0),
    mark=(None, 1, '#f2f2ee', .8, 0, 0), ymark=(None, 1, '#e2b43a', .8, 0, 0), curb=(None, 1, '#b9b6ae', .85, 0, 0), leaf=(None, 1, '#ffffff', .9, 0, 0), paint=(None, 1, '#ffffff', .75, 0, 0), paint2=(None, 1, '#ffffff', .75, 0, 1), metal=(None, 1, '#ffffff', .4, .5, 0), glassf=(None, 1, '#bfe0ea', .06, .1, 1, .34), jet=(None, 1, '#eef8ff', .2, 0, 1, .5),
    rawc=(rawconc, 6, '#ffffff', .9, 0, 0), rubble=(rubble, 3, '#ffffff', .95, 0, 0), rockw=(rockw, 5, '#ffffff', .95, 0, 0), rtile=(rtile, 2.4, '#ffffff', .8, 0, 0), btile=(lambda: rtile((104, 158, 158), 42), 2.4, '#ffffff', .7, 0, 0), dan=(dan, 2.6, '#ffffff', .8, 0, 1), danb=(danb, 2.4, '#ffffff', .8, 0, 0), glass=(glass, 5, '#ffffff', .15, .2, 0), glassg=(lambda: glass((110, 168, 166), (150, 170, 172), 5, 5, 43), 6, '#ffffff', .15, .2, 0), ghouse=(lambda: glass((142, 166, 166), (88, 94, 98), 8, 4, 44), 5, '#ffffff', .2, .1, 1),
    panel=(panels, 6, '#ffffff', .5, .3, 0), panels=(lambda: panels((132, 142, 152), 8, 0, 45, True), 8, '#ffffff', .5, .3, 0), louver=(lambda: planks((96, 72, 56), 16, 46), 3, '#ffffff', .8, 0, 0), winw=(winwall, 10.5, '#ffffff', .85, 0, 0), winb=(lambda: winwall((198, 172, 138), (66, 80, 88), 3, 2, 47), 8, '#ffffff', .85, 0, 0), winr=(lambda: winwall((214, 212, 204), (82, 104, 116), 4, 3, 48, .8, .6), 10.5, '#ffffff', .85, 0, 0), solar=(solar, 2, '#ffffff', .3, .3, 1), dav=(lambda: stripes([(232, 112, 48)] * 7 + [(244, 240, 232)]), 12, '#ffffff', .7, 0, 1),
    fence=(fencet, 2, '#ffffff', .7, 0, 1, 'MASK'), net=(netm, 2, '#ffffff', .7, 0, 1, 'MASK'), cage=(lambda: netm((70, 84, 110)), 1.6, '#ffffff', .6, 0, 1, 'MASK'), thatch=(thatch, 3, '#ffffff', .97, 0, 1), gabion=(gabion, 2.4, '#ffffff', .95, 0, 0), memb=(membrane, 8, '#ffffff', .6, 0, 1), seat=(seats, 1.2, '#ffffff', .85, 0, 0), copper=(copper, 5, '#ffffff', .7, 0, 1), rbrick=(lambda: bricks((166, 76, 56), (190, 176, 160), 49), 1.6, '#ffffff', .9, 0, 0), gbrick=(lambda: bricks((150, 140, 122), (176, 168, 152), 50, v=22), 1.8, '#ffffff', .92, 0, 0), adobe=(lambda: noise(256, (202, 138, 74), 10, 51, 2), 5, '#ffffff', .95, 0, 0), slate=(lambda: panels((84, 88, 92), 8, 0, 52), 5, '#ffffff', .7, .1, 1))
_t = (1 + sqrt(5)) / 2; _ICO = [np.array(v) / sqrt(1 + _t * _t) for v in ((-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1))]
_FACE = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def tris(poly):
    rings = [list(poly.exterior.coords)[:-1]] + [list(k.coords)[:-1] for k in poly.interiors]; V = np.array([p[:2] for r in rings for p in r], np.float64); e = np.cumsum([len(r) for r in rings]).astype(np.uint32); return V, ec.triangulate_float64(V, e).reshape(-1, 3)
class Mesh:
    def __init__(s): s.D = {}
    def tri(s, m, P, uv=None, col=None, N=None):
        P = np.asarray(P, float).reshape(-1, 3); T = P.reshape(-1, 3, 3); n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); l = np.linalg.norm(n, axis=1); ok = l > 1e-9
        if not ok.all():
            kk = np.repeat(ok, 3); P = P[kk]; uv = None if uv is None else np.asarray(uv)[kk]; N = None if N is None else np.asarray(N)[kk]; col = np.asarray(col)[kk] if col is not None and np.ndim(col) == 2 else col; T = P.reshape(-1, 3, 3); n = n[ok]; l = l[ok]
        if not len(P): return
        fn = np.repeat(n / l[:, None], 3, 0); N = fn if N is None else np.asarray(N, float)
        if uv is None:
            z = MAT[m][1]; ax = np.argmax(np.abs(fn), 1); uv = np.where((ax == 1)[:, None], P[:, [0, 2]], np.where((ax == 0)[:, None], np.stack([P[:, 2], -P[:, 1]], 1), np.stack([P[:, 0], -P[:, 1]], 1))) / z
        if col is None: col = np.ones((len(P), 3))
        elif isinstance(col, str): col = np.tile(lin(hexc(col)), (len(P), 1))
        else: col = np.broadcast_to(np.asarray(col, float), (len(P), 3))
        s.D.setdefault(m, []).append((P, N, np.asarray(uv, float), np.array(col)))
    def quad(s, m, a, b, c, d, uv=None, col=None): s.tri(m, [a, b, c, a, c, d], None if uv is None else [uv[i] for i in (0, 1, 2, 0, 2, 3)], col)
    def poly(s, m, g, y, up=True, col=None, uv=None):   # 수평면(y가 함수면 기운 면)
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            if q.geom_type != 'Polygon' or q.area < .005: continue
            v, t = tris(q); h = y(v) if callable(y) else np.full(len(v), y); P = np.stack([v[:, 0], h, v[:, 1]], 1)[t]; n = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])[:, 1]; b = n < 0 if up else n > 0; P[b] = P[b][:, ::-1]; P = P.reshape(-1, 3); s.tri(m, P, None if uv is None else uv(P), col)
    def wall(s, m, pts, y0, y1, closed=False, col=None, sz=None, ccw=True):     # 윤곽을 따라 선 벽. u = 둘레 길이, v = 높이
        p = np.array(pts, float); z = sz or MAT[m][1]; u = 0
        if closed and np.hypot(*(p[0] - p[-1])) > 1e-6: p = np.vstack([p, p[:1]])
        A = .5 * np.sum(p[:-1, 0] * p[1:, 1] - p[1:, 0] * p[:-1, 1]); p = p[::-1] if closed and (A > 0) == (not ccw) else p
        for a, b in zip(p, p[1:]):
            l = np.hypot(*(b - a)); f = lambda q, k: float(k(q[0], q[1])) if callable(k) else k; ya, yb, ta, tb = f(a, y0), f(b, y0), f(a, y1), f(b, y1)
            s.quad(m, (b[0], yb, b[1]), (a[0], ya, a[1]), (a[0], ta, a[1]), (b[0], tb, b[1]), [((u + l) / z, -yb / z), (u / z, -ya / z), (u / z, -ta / z), ((u + l) / z, -tb / z)], col); u += l
    def prism(s, mw, mt, g, y0, y1, col=None, tcol=None, sz=None):
        for q in (g.geoms if hasattr(g, 'geoms') else [g]):
            s.wall(mw, list(q.exterior.coords), y0, y1, True, col, sz)
            for r in q.interiors: s.wall(mw, list(r.coords), y0, y1, True, col, sz, ccw=False)
            if mt: s.poly(mt, q, y1, True, tcol if tcol is not None else col)
    def box(s, m, c, w, d, y0, y1, deg=0, col=None, top=None):
        a = radians(deg); u, v = np.array((cos(a), sin(a))), np.array((-sin(a), cos(a))); q = [np.array(c) + u * w / 2 * i + v * d / 2 * j for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; V = lambda k, y: (q[k][0], y, q[k][1]); z = MAT[m][1]
        for i in range(4): j = (i + 1) % 4; l = (w, d)[i % 2]; s.quad(m, V(j, y0), V(i, y0), V(i, y1), V(j, y1), [(l / z, -y0 / z), (0, -y0 / z), (0, -y1 / z), (l / z, -y1 / z)], col)
        s.quad(top or m, V(3, y1), V(2, y1), V(1, y1), V(0, y1), [(0, 0), (w / z, 0), (w / z, d / z), (0, d / z)], col); s.quad(m, V(0, y0), V(1, y0), V(2, y0), V(3, y0), col=col)
    def cyl(s, m, c, r, y0, y1, n=10, r2=None, col=None, cap=True, sm=True):
        r2 = r if r2 is None else r2; t = np.linspace(0, 2 * pi, n + 1); z = MAT[m][1]
        for i in range(n):
            a, b = t[i], t[i + 1]; p = lambda q, R, y: (c[0] + R * cos(q), y, c[1] + R * sin(q)); N = [np.array((cos(q), (r - r2) / max(.01, y1 - y0), sin(q))) for q in (b, a, a, b)]; N = [k / np.linalg.norm(k) for k in N]; P = [p(b, r, y0), p(a, r, y0), p(a, r2, y1), p(b, r2, y1)]; w = r * 2 * pi / n
            s.tri(m, [P[k] for k in (0, 1, 2, 0, 2, 3)], [((i + 1) * w / z, -y0 / z), (i * w / z, -y0 / z), (i * w / z, -y1 / z)] + [((i + 1) * w / z, -y0 / z), (i * w / z, -y1 / z), ((i + 1) * w / z, -y1 / z)], col, [N[k] for k in (0, 1, 2, 0, 2, 3)] if sm else None)
            if cap and r2 > .01: s.tri(m, [(c[0], y1, c[1]), p(b, r2, y1), p(a, r2, y1)], col=col)
    def dome(s, m, c, r, y0, h, n=14, k=5, col=None):
        R = lambda j: (r * cos(j * pi / 2 / k), y0 + h * sin(j * pi / 2 / k))
        for j in range(k): (ra, ya), (rb, yb) = R(j), R(j + 1); s.cyl(m, c, ra, ya, yb, n, max(rb, 0), col, cap=False)
    def bar(s, m, a, b, r, col=None, n=5):
        a, b = np.array(a, float), np.array(b, float); w = b - a; L = np.linalg.norm(w)
        if L < 1e-4: return
        w /= L; u = np.cross(w, (0, 1, 0) if abs(w[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(w, u); q = [u * np.cos(t) + v * np.sin(t) for t in np.linspace(0, 2 * np.pi, n + 1)]
        for i in range(n): P = [a + q[i] * r, a + q[i + 1] * r, b + q[i + 1] * r, b + q[i] * r]; N = [q[i], q[i + 1], q[i + 1], q[i]]; s.tri(m, [P[k] for k in (0, 1, 2, 0, 2, 3)], np.zeros((6, 2)) if MAT[m][0] is None else None, col, [N[k] for k in (0, 1, 2, 0, 2, 3)])
    def tube(s, m, P, r, col=None, n=6, closed=False):
        P = [np.array(p, float) for p in P]; P = P + P[:1] if closed else P
        for a, b in zip(P, P[1:]): s.bar(m, a, b, r, col, n)
    def ico(s, c, r, col, seed=0, squash=.84, m='leaf', shade=True):
        R = np.random.RandomState(seed); tw = R.rand() * 6.28; ct, st = np.cos(tw), np.sin(tw); V = np.array([(x * ct - z * st, y, x * st + z * ct) for x, y, z in _ICO]); rr = np.array(r if np.ndim(r) else (r, r * squash, r), float); P = np.array(c) + V * rr; L = np.array(lin(hexc(col))); I = np.array(_FACE).ravel(); s.tri(m, P[I], N=V[I], uv=np.zeros((60, 2)), col=L * (.66 + .5 * (V[I][:, 1:2] * .5 + .5)) if shade else L * np.ones((60, 1)))
    def cone5(s, c, r, h, col, seed=0, m='leaf'):
        th = np.linspace(0, 2 * np.pi, 6) + seed * 1.7; L = np.array(lin(hexc(col))); c = np.array(c, float); q = [c + (r * np.cos(t), 0, r * np.sin(t)) for t in th]
        for a, b in zip(q, q[1:]): s.tri(m, [c + (0, h, 0), b, a], uv=np.zeros((3, 2)), col=np.array([L * 1.15, L * .8, L * .8])); s.tri(m, [c, a, b], uv=np.zeros((3, 2)), col=L * .45)
    def trunk(s, c, r, h, col='#6b5540'):
        t = np.linspace(0, 2 * pi, 5); p = lambda a, R, y: (c[0] + R * cos(a), c[1] + y, c[2] + R * sin(a))
        for a, b in zip(t, t[1:]): s.quad('paint', p(b, r, -.3), p(a, r, -.3), p(a, r * .6, h), p(b, r * .6, h), np.zeros((4, 2)), col)
    def sign(s, m, c, w, h, yaw, tilt=0):               # 글자판: 가운데 c, 보는 쪽 방향 yaw(0 = +z 남쪽을 봄, 90 = +x 동쪽)
        a = radians(yaw); r = np.array((cos(a), 0, -sin(a))) * w / 2; u = np.array((0, h / 2, 0)); c = np.array(c, float); s.quad(m, c - r - u, c + r - u, c + r + u, c - r + u, [(0, 1), (1, 1), (1, 0), (0, 0)])
    def merge(s, o, c=(0, 0, 0), deg=0, k=1.):
        a = radians(deg); R = np.array([[cos(a), 0, -sin(a)], [0, 1, 0], [sin(a), 0, cos(a)]])
        for m, L in o.D.items():
            for P, N, U, C in L: s.D.setdefault(m, []).append((P @ R.T * k + np.array(c), N @ R.T, U, C))
    def count(s): return sum(len(l[0]) // 3 for L in s.D.values() for l in L)
    def write(s, path):
        B = bytearray(); bv, ac, im, tx, ms, pr = [], [], [], [], [], []
        def view(b, tgt=None):
            while len(B) % 4: B.append(0)
            bv.append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **({'target': tgt} if tgt else {}))); B.extend(b); return len(bv) - 1
        def acc(a, t, ct, mm=False): a = np.ascontiguousarray(a); ac.append(dict(bufferView=view(a.tobytes(), 34963 if t == 'SCALAR' else 34962), componentType=ct, count=len(a), type=t, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}))); return len(ac) - 1
        n = 0
        for m, L in s.D.items():
            P, N, U, C = (np.concatenate([l[i] for l in L]) for i in range(4)); KK = np.round(np.hstack([P * 400, N * 50, U * 400, C * 100])).astype(np.int64); _, ix, inv = np.unique(KK, axis=0, return_index=True, return_inverse=True); n += len(P) // 3
            t = MAT[m]; al = t[6] if len(t) > 6 else None; q = dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=lin(hexc(t[2])) + [1 if al is None or isinstance(al, str) else al], roughnessFactor=t[3], metallicFactor=t[4]), doubleSided=bool(t[5]))
            if al: q['alphaMode'] = al if isinstance(al, str) else 'BLEND'
            if al == 'MASK': q['alphaCutoff'] = .35
            if t[0]: b = io.BytesIO(); t[0]().save(b, 'PNG', optimize=True); im.append(dict(name=m, bufferView=view(b.getvalue()), mimeType='image/png')); tx.append(dict(source=len(im) - 1, sampler=0)); q['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(tx) - 1)
            if m.startswith('s_') and t[0]: q.update(emissiveTexture=dict(index=len(tx) - 1), emissiveFactor=[.3] * 3)
            ms.append(q); at = dict(POSITION=acc(P[ix].astype('<f4'), 'VEC3', 5126, True), NORMAL=acc(N[ix].astype('<f4'), 'VEC3', 5126))
            if t[0]: at['TEXCOORD_0'] = acc(U[ix].astype('<f4'), 'VEC2', 5126)
            if np.ptp(C, axis=0).max() > 0 or C.min() < .999: at['COLOR_0'] = acc(C[ix].astype('<f4'), 'VEC3', 5126)
            pr.append(dict(name=m, primitives=[dict(attributes=at, indices=acc(inv.ravel().astype('<u4'), 'SCALAR', 5125), material=len(ms) - 1)]))
        J = dict(asset=dict(version='2.0', generator='make_grandpark'), scene=0, scenes=[dict(nodes=list(range(len(pr))))], nodes=[dict(mesh=i, name=p['name']) for i, p in enumerate(pr)], meshes=pr, materials=ms, textures=tx, images=im, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], bufferViews=bv, accessors=ac, buffers=[dict(byteLength=len(B))]); [J.pop(k) for k in ('textures', 'images') if not J[k]]
        j = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
        while len(B) % 4: B.append(0)
        open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); print(os.path.basename(path), '삼각형', n, round((len(j) + len(B)) / 1e6, 2), 'MB')
# ── 한옥 지붕 ──
def hroof(M, c, L_, W, y0, rise, deg, mt='rtile', lift=.9, gable=.32, nu=18, nv=7, over=0., und='dan'):
    # 팔작지붕 비슷한 면: 처마 직사각형 L_×W, 처마 높이 y0, 용마루까지 rise. 모서리 처마가 lift만큼 들린다
    a = radians(deg); e1, e2 = np.array((cos(a), sin(a))), np.array((-sin(a), cos(a))); hl, hw = L_ / 2, W / 2; rl = hl - hw * (1 - gable)      # 용마루 반길이
    prof = lambda t: rise * (t ** 1.28); lf = lambda u, v: lift * (abs(u) / hl) ** 5 * (abs(v) / hw) ** 5 + lift * .0
    P3 = lambda u, v, y: (c[0] + e1[0] * u + e2[0] * v, y, c[1] + e1[1] * u + e2[1] * v); z = MAT[mt][1]
    def H(u, v): t = min(1 - abs(v) / hw, max(0, (hl - abs(u)) / (hl - rl)) if abs(u) > rl else 1); return y0 + prof(max(0, t)) + lf(u, v)
    for sg in (1, -1):                                  # 앞뒤 면
        for j in range(nv):
            v0, v1 = hw * (1 - j / nv), hw * (1 - (j + 1) / nv); ex = lambda v: rl + (hl - rl) * abs(v) / hw
            for i in range(nu):
                q = []
                for (k, v) in ((i, v0), (i + 1, v0), (i + 1, v1), (i, v1)): u = ex(v) * (2 * k / nu - 1); q.append((P3(u * sg, v * sg, y0 + prof(1 - v / hw) + lf(u, v)), (u / z, v / z)))
                M.quad(mt, q[1][0], q[0][0], q[3][0], q[2][0], [q[k][1] for k in (1, 0, 3, 2)])
                if j == 0 and und: M.quad(und, *[P3(u * sg, v * sg, y0 - .12 - dy + lf(u, hw) * (1 if v == hw else 0)) for (u, v, dy) in ((ex(hw) * (2 * i / nu - 1), hw, 0), (ex(hw) * (2 * (i + 1) / nu - 1), hw, 0), ((ex(hw) - 1.9) * (2 * (i + 1) / nu - 1), hw - 1.9, .0), ((ex(hw) - 1.9) * (2 * i / nu - 1), hw - 1.9, .0))])
        for j in range(nv):                             # 옆면
            t0, t1 = j / nv, (j + 1) / nv; n2 = max(4, nu // 2)
            for i in range(n2):
                q = []
                for (k, t) in ((i, t0), (i + 1, t0), (i + 1, t1), (i, t1)): v = hw * (1 - t) * (2 * k / n2 - 1); u = hl - (hl - rl) * t; q.append((P3(u * sg, v * sg, y0 + prof(t) + lf(u, v)), (v / z, u / z)))
                M.quad(mt, q[0][0], q[1][0], q[2][0], q[3][0], [k[1] for k in q])
                if j == 0 and und: M.quad(und, *[P3(u * sg, v * sg, y0 - .12 + (lf(hl, v) if u == hl else 0)) for (u, v) in ((hl, hw * (2 * (i + 1) / n2 - 1)), (hl, hw * (2 * i / n2 - 1)), (hl - 1.9, (hw - 1.9) * (2 * i / n2 - 1)), (hl - 1.9, (hw - 1.9) * (2 * (i + 1) / n2 - 1)))])
    top = y0 + rise; M.bar('paint', P3(-rl - .2, 0, top + .12), P3(rl + .2, 0, top + .12), .28, '#3d4144', 6)
    for sg in (1, -1):
        M.bar('paint', P3(rl * sg, 0, top + .1), P3((rl + .5) * sg, 0, top + .75), .24, '#3d4144', 5)
        for s2 in (1, -1):
            pts = [P3((rl + (hl - rl) * (1 - t)) * sg, hw * (1 - t) * s2, y0 + prof(t) + lf(hl * (1 if t == 0 else (rl + (hl - rl) * (1 - t)) / hl), hw * (1 - t)) + .1) for t in np.linspace(0, 1, 7)]; M.tube('paint', pts, .17, '#45494c', 5)
def proof(M, c, R, y0, rise, n=8, deg=22.5, mt='rtile', lift=1.1, und='dan', k=7, m2=6, Ri=0.):      # 다각 지붕(팔각당)
    z = MAT[mt][1]; V = lambda i, r: (r * cos(radians(deg + 360 / n * i)), r * sin(radians(deg + 360 / n * i)))
    for i in range(n):
        for j in range(k):
            t0, t1 = j / k, (j + 1) / k; f = lambda t: Ri + (R - Ri) * (1 - t)
            for q_ in range(m2):
                q = []
                for s_, t in ((q_, t0), (q_ + 1, t0), (q_ + 1, t1), (q_, t1)): w = s_ / m2; a, b = V(i, f(t)), V(i + 1, f(t)); x, zz = a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w; lf = lift * (abs(2 * w - 1) ** 4) * (1 - t) ** 2.2; q.append(((c[0] + x, y0 + rise * t ** 1.3 + lf, c[1] + zz), (w * f(t) * 2 * sin(pi / n) / z, f(t) / z)))
                M.quad(mt, q[1][0], q[0][0], q[3][0], q[2][0], [q[g][1] for g in (1, 0, 3, 2)])
                if j == 0 and und:
                    o = []
                    for s_, rr in ((q_, R), (q_ + 1, R), (q_ + 1, R - 3.), (q_, R - 3.)): w = s_ / m2; a, b = V(i, rr), V(i + 1, rr); o.append((c[0] + a[0] + (b[0] - a[0]) * w, y0 - .15 + (lift * abs(2 * w - 1) ** 4 if rr == R else -.4), c[1] + a[1] + (b[1] - a[1]) * w))
                    M.quad(und, *o)
        pts = [(c[0] + V(i, Ri + (R - Ri) * (1 - t))[0], y0 + rise * t ** 1.3 + lift * (1 - t) ** 2.2 + .12, c[1] + V(i, Ri + (R - Ri) * (1 - t))[1]) for t in np.linspace(0, 1, 8)]; M.tube('paint', pts, .2, '#3d4144', 5)

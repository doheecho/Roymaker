# 땅·벽 무늬(글씨·상표 없음)
import io, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
def noise(im, k, s, b=1):
    a = np.asarray(im.convert('RGB'), float); r = np.random.default_rng(s); n = r.normal(0, k, a.shape[:2])
    if b > 1: h, w = a.shape[:2]; n = np.asarray(Image.fromarray(r.normal(0, 90, (h // (b * 4), w // (b * 4))).clip(-127, 127).astype(np.int8).astype(np.int16) + 128).convert('L').resize((w, h), 3), float); n = (n - 128) / 90 * k
    return Image.fromarray((a + n[..., None]).clip(0, 255).astype(np.uint8))
def blocks(w, h, r, c, base, cs, g=3, sh=.5, s=1):
    q = random.Random(s); im = Image.new('RGB', (w, h), hx(base)); d = ImageDraw.Draw(im); bw, bh = w / c, h / r
    for j in range(r):
        for i in range(-1, c + 1): x = (i + (sh if j % 2 else 0)) * bw; col = hx(q.choice(cs)); d.rectangle((x + g / 2, j * bh + g / 2, x + bw - g / 2, j * bh + bh - g / 2), fill=col)
        if sh and j % 2: d.rectangle((0, j * bh + g / 2, bw * sh - g / 2, j * bh + bh - g / 2), fill=col)
    return im
f = lambda c, w=256: Image.new('RGB', (w, w), hx(c))
def stones(s=5, cs=('#a9a49b', '#98938b', '#b7b1a6', '#8b867e', '#c2bcb0'), bg='#4a4a40'):
    q = Image.new('RGB', (512, 512), hx(bg)); d = ImageDraw.Draw(q); r = random.Random(s)
    for j in range(4):
        x = -r.uniform(0, 60)
        while x < 512:
            a = r.uniform(80, 170); c = hx(r.choice(cs)); y = j * 128; P = [(x + a * .1, y + 14 + r.uniform(0, 14)), (x + a * .5, y + 4), (x + a * .94, y + 14 + r.uniform(0, 14)), (x + a, y + 70), (x + a * .9, y + 116), (x + a * .4, y + 124), (x + a * .06, y + 112), (x, y + 60)]
            for k in (0, -512, 512): d.polygon([(u + k, v) for u, v in P], fill=c); d.line([(P[0][0] + k + a * .3, P[0][1] + 10), (P[4][0] + k - a * .2, P[4][1] - 20)], fill=tuple(int(v * .84) for v in c), width=3)
            x += a
    return noise(noise(q, 8, 31), 7, 32, 4)
def rail(col, n, top=2, w=512, h=256):
    q = Image.new('RGBA', (w, h), (*col, 0)); d = ImageDraw.Draw(q); [d.rectangle((0, y, w, y + 12), fill=(*col, 255)) for y in ((2, h - 26) if top == 2 else (2, 110, h - 60))]; [d.rectangle((x, 8, x + 7, h), fill=(*col, 255)) for x in np.linspace(4, w - 12, n)]; return q
def textures():
    T = {}
    T['grass'] = noise(noise(f('#6f8f45', 512), 9, 1), 13, 2, 6), [7, 7]; T['paver'] = noise(blocks(512, 512, 12, 6, '#8f8d88', ['#b9b7b1', '#c3c1bb', '#aeaca6', '#cbc9c3', '#b4b2ab'], 3, .5, 3), 4, 3), [3.6, 3.6]; T['asphalt'] = noise(noise(f('#505255', 512), 8, 4), 5, 5, 6), [6, 6]
    T['conc'] = noise(noise(f('#a5a39d', 512), 5, 6), 6, 7, 8), [5, 5]; T['sand'] = noise(noise(f('#d8c69d', 512), 6, 8), 6, 9, 8), [8, 8]; T['gran'] = noise(blocks(512, 512, 4, 2, '#8f867c', ['#c2b7aa', '#bcb1a4', '#c8bdb0'], 3, 0, 1), 5, 10), [3.6, 3.4]; T['curb'] = noise(f('#b9b6b0'), 5, 11), [2, 2]
    q = Image.new('RGB', (512, 512)); d = ImageDraw.Draw(q); r = random.Random(3)
    for j in range(8):
        for i in range(8): c = r.choice(['#d9d4c6', '#cfcabc', '#e0dbce']) if (i + j) % 2 else r.choice(['#5b5b58', '#666662', '#52524f']); d.rectangle((i * 64, j * 64, i * 64 + 63, j * 64 + 63), fill=hx(c))
    T['check'] = noise(q, 5, 12), [3.2, 3.2]                 # 난계로 바둑판 보도
    T['rubber'] = noise(noise(f('#5f9b93', 512), 7, 13), 5, 14, 6), [5, 5]; q = f('#8a6647'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 3), fill=hx('#5a4230')) for y in range(0, 256, 32)]; T['wood'] = noise(noise(q, 8, 15), 7, 16, 3), [1.6, 1.6]
    T['nstone'] = stones(), [5.2, 4.2]; T['wallc'] = noise(noise(blocks(512, 512, 2, 2, '#8b8984', ['#b3b0aa', '#aeaba5'], 4, 0, 4), 5, 17), 8, 18, 6), [6, 5]; T['brick'] = noise(blocks(512, 512, 24, 8, '#6d4a3c', ['#a05a43', '#94503c', '#ab664d', '#8b4a38'], 3, .5, 5), 6, 19), [2, 1.8]; T['brownb'] = noise(blocks(512, 512, 24, 8, '#5a4a40', ['#8a6a55', '#7c5c4a', '#96755e', '#735545'], 3, .5, 6), 6, 20), [2, 1.8]
    q = f('#7b8084'); d = ImageDraw.Draw(q); [d.rectangle((0, y, 256, y + 5), fill=hx('#5b6063')) for y in range(0, 256, 20)]; T['shutter'] = noise(q, 3, 21), [2, 1.6]
    q = Image.new('RGB', (256, 256), hx('#3f7fb0')); d = ImageDraw.Draw(q); [d.rectangle((x + 10, 12, x + 118, 244), fill=hx('#2b3a44')) for x in (0, 128)]; d.polygon([(14, 16), (70, 16), (14, 160)], fill=hx('#40535f')); T['win'] = q, [1, 1]
    T['leaf'] = noise(noise(f('#ffffff'), 20, 22), 26, 23, 4), [2, 2]
    T['urail'] = rail((168, 170, 170), 5, 3), [2.4, 1.05]; T['krail'] = rail((52, 52, 54), 14), [2.4, 1.3]; q = Image.new('RGBA', (256, 256), (70, 72, 70, 0)); d = ImageDraw.Draw(q); [d.rectangle((x, 20, x + 13, 256), fill=(92, 86, 78, 255) if (x // 32) % 2 else (52, 50, 47, 255)) for x in range(0, 256, 32)]; [d.rectangle((0, y, 256, y + 9), fill=(46, 45, 43, 255)) for y in (34, 214)]; T['wfence'] = q, [1.9, 1.5]
    o = {}
    for k, (im, s) in T.items(): u = io.BytesIO(); im.save(u, 'WEBP', quality=86, method=4, exact=True); o[k] = (u.getvalue(), s)
    return o

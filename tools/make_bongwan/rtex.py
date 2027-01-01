# 입체 입면에 쓰는 무늬: 하늘이 비치는 유리, 돌판(줄눈), 로비·가게 안. 이름이 v_로 시작하면 면마다 색을 곱한다
import io, random, numpy as np
from math import pi
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
OUT = {}
def put(k, im, size, q=90): b = io.BytesIO(); im.convert('RGB').save(b, 'WEBP', quality=q, method=5); OUT[k] = (b.getvalue(), size)
def clouds(n, seed, oct_=6):
    r = np.random.default_rng(seed); A = np.zeros((n, n))
    for o in range(oct_): s = n / (4 * 2 ** o); A += gaussian_filter(r.normal(0, 1, (n, n)), (s * .55, s), mode='wrap') * s * .5 ** (o * .15)
    A -= A.mean(); return A / A.std()
def grain(n, seed, a=9, big=90):
    r = np.random.default_rng(seed); return gaussian_filter(r.normal(0, 1, (n, n)), .8, mode='wrap') * a + gaussian_filter(r.normal(0, 1, (n, n)), 34, mode='wrap') * big
G = lambda A: Image.fromarray(np.repeat(np.clip(A, 0, 255)[..., None], 3, 2).astype(np.uint8))
def build():
    n = 1024; c = np.clip(clouds(n, 5) * .5 + .15, 0, 1)[..., None]; g = np.linspace(0, 1, n)[:, None, None]; g = .5 - .5 * np.cos(2 * pi * g); im = (np.array([182, 203, 226]) * (1 - g * .2) + np.array([10, 8, 2]) * g) * (1 - c * .72) + np.array([250, 252, 255]) * c * .72
    b = np.clip(clouds(n, 9)[..., None] * .5, 0, 1) * .18; put('v_gl', Image.fromarray(np.clip(im * (1 - b), 0, 255).astype(np.uint8)), (40, 40), 88)
    put('v_pl', G(247 + grain(512, 3, 9, 60)), (5, 5), 88)                       # 줄눈 없는 돌·콘크리트
    r = np.random.default_rng(8); A = 232 + grain(512, 8, 12, 60)          # 벽돌 쌓기(반 장씩 어긋남)
    for j in range(10):
        y = int(j * 51.2); o = 64 * (j % 2)
        for i in range(-1, 5): x0, x1 = max(0, i * 128 + o), min(512, i * 128 + o + 128); x1 > x0 and A[y:y + 52, x0:x1].__iadd__(r.uniform(-26, 10))
        A[y:y + 5] = 205
        for i in range(5): x = i * 128 + o; A[y:y + 52, max(0, x):x + 5] = 205
    put('v_bk', G(A), (.92, .72), 90)
    r = np.random.default_rng(4); A = 249 + grain(1024, 4, 11, 50)        # 돌판: 한 장 = 4×4판
    for j in range(4):
        for i in range(4): A[j * 256:j * 256 + 256, i * 256:i * 256 + 256] += r.uniform(-12, 2)
    for k in range(4): A[k * 256:k * 256 + 5] = 148; A[:, k * 256:k * 256 + 4] = 156; A[k * 256 + 5:k * 256 + 8] += 9
    put('v_st', G(A), (1, 1), 90)
    A = 226 + grain(1024, 6, 22, 130); q = np.random.default_rng(7); A += gaussian_filter(q.normal(0, 1, (1024, 1024)), 3, mode='wrap') * 60; put('v_rk', G(A), (3.2, 3.2), 88)      # 거칠게 다듬은 성돌
    im = Image.new('RGB', (512, 512), (232, 232, 232)); d = ImageDraw.Draw(im); [(d.rectangle((0, y + 22, 512, y + 31), fill=(112, 114, 116)), d.line((0, y + 1, 512, y + 1), fill=(255, 255, 255), width=3)) for y in range(0, 512, 32)]; put('v_lv', im, (3.2, 3.2))      # 루버
    def room(w, h, ceil, wall, floor, lights, seed):
        rr = random.Random(seed); im = Image.new('RGB', (w, h), hx(wall)); d = ImageDraw.Draw(im); hy = int(h * .3); fy = int(h * .8); [d.line((0, y, w, y), fill=tuple(int(a * (1 - y / hy * .35)) for a in hx(ceil))) for y in range(hy)]; [d.line((0, y, w, y), fill=tuple(int(a * (.7 + .3 * (y - fy) / (h - fy))) for a in hx(floor))) for y in range(fy, h)]
        for _ in range(lights): x = rr.uniform(0, w); y = rr.uniform(6, hy * .9); s = 6 + y / hy * 16; d.ellipse((x - s, y - s * .3, x + s, y + s * .3), fill=(255, 250, 230))
        return im, d, rr, hy, fy
    im, d, rr, hy, fy = room(2048, 1024, '#dcd8cc', '#8f8a80', '#bdb8ac', 90, 2)
    for x in range(0, 2048, 256): d.rectangle((x + 96, hy, x + 150, fy + 30), fill=hx('#85827c')); d.rectangle((x + 96, hy, x + 112, fy + 30), fill=hx('#9f9c95'))
    for x in (180, 1500): d.rectangle((x, fy - 110, x + 300, fy + 10), fill=hx('#a08c74')); d.rectangle((x, fy - 118, x + 300, fy - 104), fill=hx('#e2dccf'))
    for x in (620, 1010, 1240): d.rectangle((x, fy - 46, x + 90, fy + 14), fill=hx('#4f565c')); d.rectangle((x, fy - 84, x + 18, fy), fill=hx('#434a50'))
    for x in (860, 1180, 400): d.ellipse((x, fy - 120, x + 70, fy - 30), fill=hx('#5f7f4a')); d.rectangle((x + 22, fy - 40, x + 50, fy + 12), fill=hx('#c9c4ba'))
    im = im.filter(ImageFilter.GaussianBlur(1.6)); c = Image.fromarray(np.clip(np.asarray(Image.fromarray((np.clip(clouds(512, 12) * .5 + .3, 0, 1) * 255).astype(np.uint8)).resize((2048, 1024))).astype(np.float32)[..., None] * np.array([.55, .7, .8]), 0, 255).astype(np.uint8)); put('v_lob', Image.blend(im, c, .1), (20, 1), 88)
    GOODS = ['#d8403a', '#f0c030', '#3a8ad0', '#4aa85a', '#f0f0ea', '#e8803a', '#8a4aa0', '#2f3a4a', '#e8a0b0']
    for k, (ce, wa, fl, kind) in enumerate([('#f4f2ea', '#e6e2d6', '#c9c4b8', 'mart'), ('#4a3a2c', '#7a5a3e', '#5a4636', 'cafe'), ('#e9eef0', '#f2f4f4', '#dfe3e4', 'clinic'), ('#3a2e28', '#8a3a2a', '#4a3a30', 'food')]):
        W_, H_ = 1024, 640; im, d, rr, hy, fy = room(W_, H_, ce, wa, fl, 26, 20 + k); z = lambda v: int(v * .73)
        if kind == 'mart':
            for x in range(20, W_, 170):
                d.rectangle((x, hy + 14, x + 146, fy + 16), fill=hx('#8d9094'))
                for y in range(hy + 22, fy - 20, 46): [d.rectangle((x + 6 + i * 12, y + rr.uniform(3, 14), x + 15 + i * 12, y + 37), fill=hx(rr.choice(GOODS))) for i in range(11)]; d.rectangle((x, y + 37, x + 146, y + 42), fill=hx('#e9ebec'))
        elif kind in ('cafe', 'food'):
            d.rectangle((W_ * .52, fy - 110, W_ * .96, fy + 16), fill=hx('#3a2a20' if kind == 'cafe' else '#c8a070'))
            for i in range(5): x = W_ * .54 + i * 82; d.rectangle((x, hy + 16, x + 72, hy + 84), fill=hx('#1f1f20'), outline=hx('#c8b890'), width=3); [d.line((x + 8, hy + 28 + j * 11, x + rr.uniform(30, 60), hy + 28 + j * 11), fill=hx('#e9e2d0'), width=3) for j in range(5)]
            for i in range(5): x = 50 + i * 96; d.ellipse((x, fy - 56, x + 70, fy - 41), fill=hx('#b88a5a')); d.line((x + 35, fy - 44, x + 35, fy + 8), fill=hx('#222222'), width=6); d.line((x + 35, 0, x + 35, hy + 30), fill=hx('#222222'), width=2); d.ellipse((x + 16, hy + 26, x + 54, hy + 56), fill=hx('#ffdf9a'))
        else: d.rectangle((W_ * .2, fy - 95, W_ * .75, fy + 16), fill=hx('#ffffff'), outline=hx('#9ac4b8'), width=5); [d.rectangle((44 + i * 132, hy + 22, 146 + i * 132, hy + 110), fill=hx(rr.choice(['#d4e8e4', '#e8eef4', '#f4e8dc']))) for i in range(7)]
        im = im.filter(ImageFilter.GaussianBlur(1.2)); im = Image.blend(im, Image.new('RGB', (W_, H_), (150, 176, 190)), .16); put(f'v_shop{k}', im, (1, 1), 88)
    return OUT
if __name__ == '__main__': build(); print({k: len(v[0]) // 1024 for k, v in OUT.items()})

# 입체 입면에 쓰는 무늬: 하늘이 비치는 유리, 돌판(줄눈), 로비·가게 안. 이름이 v_로 시작하면 면마다 색을 곱한다
import io, os, random, numpy as np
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
    # 로비·가게 안: interior.cjs가 작은 3D 방을 찍은 그림(img/in_*.webp) + 유리에 비친 옅은 하늘
    I = lambda n: Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'img', 'in_%s.webp' % n)).convert('RGB')
    c = (np.clip(clouds(512, 12) * .5 + .3, 0, 1) * 255).astype(np.uint8)
    for k, (n_, size) in enumerate([('lobby', (20, 1))] + [(n_, (1, 1)) for n_ in ('mart', 'cafe', 'food', 'pub', 'office', 'bakery')]):
        im = I(n_); q = np.asarray(Image.fromarray(c).resize(im.size)).astype(np.float32)[..., None] * np.array([.6, .74, .84]); put('v_lob' if k == 0 else f'v_shop{k - 1}', Image.fromarray(np.clip(np.asarray(im) * (.82 if k == 0 else .9) + q * .1, 0, 255).astype(np.uint8)), size, 90)
    return OUT
if __name__ == '__main__': build(); print({k: len(v[0]) // 1024 for k, v in OUT.items()})

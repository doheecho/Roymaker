# 부영태평빌딩 미디어보드 그림(직접 그린 풍경 여섯 장): python3 media.py → img/mediaboard/1~6.webp. 게임이 아무거나 골라 20초마다 바꾼다
import numpy as np, os
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import gaussian_filter, zoom
W, H = 2048, 400; OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../img/mediaboard'); os.makedirs(OUT, exist_ok=True)
C = lambda s: np.array([int(s[i:i + 2], 16) for i in (1, 3, 5)], float)
def noise(r, sx, sy, o=5):
    a = np.zeros((H, W)); k = 1
    for i in range(o): a += gaussian_filter(r.standard_normal((H, W)), (sy / 2 ** i, sx / 2 ** i), mode='wrap') * k * np.sqrt(sx * sy) / 2 ** i; k *= .55
    return (a - a.min()) / (a.max() - a.min())
def ridge(r, base, amp, sm):
    v = np.zeros(W); k = 1.; s = sm
    for _ in range(6): n = gaussian_filter(r.standard_normal(W), s, mode='wrap'); v += n / n.std() * k; k *= .45; s = max(1, s / 2.2)
    return base - amp * (v - v.min()) / (v.max() - v.min())
def sky(st):
    y = np.linspace(0, 1, H)[:, None]; P = [p for p, _ in st]; return np.stack([np.interp(y[:, 0], P, [C(c)[i] for _, c in st]) for i in range(3)], 1)[:, None, :].repeat(W, 1)
def mix(a, b, t): t = np.clip(t, 0, 1)[..., None]; return a * (1 - t) + b * t
yy, xx = np.mgrid[0:H, 0:W].astype(float)
def mount(im, line, top, bot, r, tex=.25, haze=None):
    m = np.clip(yy - line[None, :], 0, 1); d = np.clip((yy - line[None, :]) / 130, 0, 1); n = noise(r, 9, 5, 3) - .5; c = mix(np.broadcast_to(C(top), im.shape), np.broadcast_to(C(bot), im.shape), d) * (1 + n * tex * 2)[..., None]; return mix(im, c, m)
def trees(im, r, line, lo, cols, n, smin, smax):
    p = Image.fromarray(np.clip(im, 0, 255).astype('uint8')); g = ImageDraw.Draw(p)
    for y in np.sort(r.random(n)) ** 1.1:
        x = r.integers(0, W); a = line[x]; yb = a + (lo - a) * y; s = smin + (smax - smin) * y; c = C(cols[r.integers(len(cols))]) * r.uniform(.72, 1.15); g.ellipse((x - s, yb - s * 1.25, x + s, yb + s * .8), fill=tuple(int(min(255, v * .7)) for v in c)); g.ellipse((x - s * .8, yb - s * 1.3, x + s * .45, yb + s * .1), fill=tuple(int(min(255, v)) for v in c))
    return np.asarray(p, float)
def water(im, wl, r, tint, dark=.25, rip=7):
    o = im.copy(); h = H - wl; n = noise(r, 40, 1.4, 3) - .5
    for k in range(h): s = np.clip(wl - 1 - k * 1.0 + 0 * xx[0], 0, H - 1).astype(int); dx = (xx[0] + n[wl + k] * rip * (1 + k / 18) * 4).astype(int) % W; o[wl + k] = im[s, dx]
    t = np.zeros((H, W)); t[wl:] = dark + .25 * np.linspace(0, 1, h)[:, None]; o = mix(o, np.broadcast_to(C(tint), o.shape), t); o[wl:] += (n[wl:, :, None]) * 34; return o
def clouds(im, r, c, lo, hi, k=1, sx=90, sy=18): n = noise(r, sx, sy); t = np.clip((n - .48) * 3.2, 0, 1) * np.clip((hi - yy) / (hi - lo + 1), 0, 1) * k; return mix(im, np.broadcast_to(C(c), im.shape), t)
def disc(im, x, y, r_, c, glow=0):
    d = np.hypot(xx - x, yy - y); im = mix(im, np.broadcast_to(C(c), im.shape), np.exp(-np.maximum(0, d - r_) / max(1, glow)) * .75) if glow else im; return mix(im, np.broadcast_to(C(c), im.shape), np.clip(r_ - d + .5, 0, 1))
def autumn(r):
    im = clouds(sky([(0, '#2f86cf'), (.6, '#a9d6ee'), (1, '#dfeef2')]), r, '#ffffff', 0, 230); im = mount(im, ridge(r, 190, 120, 150), '#5f86a8', '#8fb0c4', r, .1); l = ridge(r, 215, 130, 200); im = mount(im, l, '#6d7a3a', '#a8642a', r); im = trees(im, r, l, 262, ['#d8531f', '#e8912a', '#c23a1c', '#f0b93a', '#7f8a35', '#4f7038'], 5200, 2.5, 9); return water(im, 262, r, '#1b5f8f', .22)
def sunset(r):
    im = sky([(0, '#35478f'), (.35, '#c8627a'), (.55, '#f79a4a'), (.68, '#ffd37a'), (1, '#ffe0a0')]); im = clouds(im, r, '#f7b08a', 0, 250, .8, 150, 9); im = disc(im, 1430, 232, 34, '#fff3c8', 70); im = mount(im, ridge(r, 262, 70, 220), '#6a4a6a', '#8a5a6a', r, .08); im = water(im, 258, r, '#5a3f74', .2); g = np.exp(-((xx - 1430) / (30 + (yy - 258).clip(0) * .7)) ** 2) * (yy > 258) * (.35 + .65 * (noise(r, 20, 1.2, 2) > .5)); return mix(im, np.broadcast_to(C('#ffe9a8'), im.shape), g * .8)
def aurora(r):
    im = sky([(0, '#060d2c'), (.6, '#12305a'), (1, '#1d4a6a')]); s = r.random((H, W)) > .9992; im = im + gaussian_filter(s * 900., .7)[..., None]; n = np.zeros((H, W))
    for k in range(4): b = 150 + 50 * np.sin(xx / r.uniform(120, 260) + r.uniform(0, 6)) + r.uniform(-40, 30); t = np.clip((b - yy) / r.uniform(110, 170), 0, 1); n = (1 - t) * (yy < b) * (.55 + .45 * np.sin(xx / r.uniform(5, 11) + 3 * np.sin(xx / 90))) * np.exp(-((xx - r.uniform(200, 1850)) / 520) ** 2); im += n[..., None] * C(['#3cf0a0', '#54e8c8', '#9a6af0', '#42f08a'][k]) * .85
    im = mount(im, ridge(r, 250, 120, 130), '#dfe9f4', '#5f7fa8', r, .3); return water(im, 275, r, '#0c2140', .25)
def canola(r):
    im = clouds(sky([(0, '#2b8fe0'), (.55, '#a8dcf6'), (1, '#e8f6fa')]), r, '#ffffff', 0, 220, 1, 120, 30); im = mount(im, ridge(r, 205, 60, 260), '#5f9a8a', '#7fb08a', r, .1); im = mount(im, ridge(r, 225, 25, 300), '#3f8a3a', '#6aa83f', r, .2); p = Image.fromarray(np.clip(im, 0, 255).astype('uint8')); g = ImageDraw.Draw(p)
    for y in np.sort(r.random(26000)): Yv = 228 + y ** 1.5 * 172; s = .8 + 5.5 * y ** 1.4; x = r.integers(0, W); c = C(['#ffd91f', '#ffe55a', '#f4c400', '#c8c41f', '#7fa82a'][min(4, int(r.random() ** .8 * 5))]); g.ellipse((x - s, Yv - s, x + s, Yv + s), fill=tuple(int(v) for v in c * r.uniform(.85, 1)))
    return np.asarray(p, float)
def city(r):
    im = sky([(0, '#0b1238'), (.5, '#3a2f74'), (.75, '#c85f8a'), (1, '#f4a06a')]); p = Image.fromarray(np.clip(im, 0, 255).astype('uint8')); g = ImageDraw.Draw(p)
    for l, (a, b, c, lit) in enumerate(((110, 200, '#4a3f78', .25), (150, 240, '#2a2858', .4), (190, 262, '#14173a', .55))):
        x = -20
        while x < W:
            w = int(r.integers(26, 84)); t = int(r.integers(a, b)); g.rectangle((x, t, x + w, 280), fill=c); r.random() < .3 and g.line((x + w // 2, t - 22, x + w // 2, t), fill=c, width=2)
            for yv in range(t + 6, 276, 8):
                for xv in range(x + 4, x + w - 4, 7):
                    if r.random() < lit: g.rectangle((xv, yv, xv + 3, yv + 4), fill=['#ffe2a0', '#ffd07a', '#bfe4ff', '#fff6d8'][r.integers(4)])
            x += w + int(r.integers(0, 10))
    return water(np.asarray(p, float), 280, r, '#141a44', .2, 9)
def planet(r):
    im = sky([(0, '#f6a81f'), (.5, '#fbc85a'), (.8, '#ffe7a8'), (1, '#fff2cf')]); im = clouds(im, r, '#fff0c0', 0, 260, .6, 160, 12); l = ridge(r, 230, 150, 260) + np.linspace(-40, 130, W); im = mount(im, np.minimum(l, 262), '#4f7a3a', '#2f5f4a', r, .3); im = trees(im, r, np.minimum(l, 262), 264, ['#3f7a35', '#5a9a3f', '#2f6a3f', '#8a7fc8', '#6a8f35'], 3600, 2, 8); im = water(im, 262, r, '#1a8f8a', .3)
    cx, cy, R = 1600, 190, 150; d = np.hypot(xx - cx, yy - cy); n = noise(r, 26, 18); z = np.sqrt(np.clip(1 - (d / R) ** 2, 0, 1)); e = np.where((n > .55)[..., None], C('#4f8a4a'), C('#1f62b8')); cl = np.clip((noise(r, 30, 9) - .52) * 5, 0, 1); e = mix(e, np.broadcast_to(C('#ffffff'), e.shape), cl) * (.35 + .75 * np.clip(z * .8 + (cx - xx) / R * .35, 0, 1))[..., None]; return mix(im, e, np.clip(R - d + .5, 0, 1))
for i, f in enumerate((planet, autumn, sunset, canola, aurora, city), 1):
    im = Image.fromarray(np.clip(f(np.random.default_rng(i * 7)), 0, 255).astype('uint8')); im.save(f'{OUT}/{i}.webp', quality=86, method=6)
if __name__ == '__main__':
    S = Image.new('RGB', (W, H * 6 + 50)); [S.paste(Image.open(f'{OUT}/{i + 1}.webp'), (0, i * (H + 10))) for i in range(6)]; S.resize((1400, S.height * 1400 // W)).save('/home/claude/w/media.jpg')

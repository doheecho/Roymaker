# 무늬는 금호삼성래미안 것을 같이 쓰고, 철쭉밭·데크·검은 나무판·온실 유리·갤러리 벽화와 안내판 글자를 더한다(벽화는 새로 그린 무늬)
import os, io, importlib.util, random
from math import *
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
H_ = os.path.dirname(os.path.abspath(__file__)); _s = importlib.util.spec_from_file_location('sm_btex', os.path.join(H_, '../make_samsung/btex.py')); T5 = importlib.util.module_from_spec(_s); _s.loader.exec_module(T5); b, N, R_ = T5.b, T5.N, T5.R_
B_ = lambda a, c='', bg='#2c2f31', fg='#f6f4ee', f='g9': (900, 260, bg, [N(a, fg, min(.86, len(a) * .105), f, cy=.5 if not c else .38)] + ([N(c, '#e8a04a', min(.8, len(c) * .06), 'g7', cy=.78)] if c else []), [])
W_ = lambda t, fg, w=1200, h=190, f='g9': (w, h, None, [N(t, fg, .95, f)], [])
LIST = lambda t, L: (520, 760, '#2c2f31', [N(t, '#f0953a', .78, 'g9', cy=.12)] + [N(s, '#f1f1ec', min(.8, len(s) * .088), 'g7', cy=.3 + i * .115) for i, s in enumerate(L)], [])
MAPS = [('p', '#8fb36a', [(.04, .2), (.5, .14), (.96, .3), (.95, .9), (.3, .94), (.05, .75)]), ('p', '#e58cc0', [(.24, .5), (.42, .4), (.46, .66), (.28, .74)]), ('l', '#f3ead2', .025, [(.08, .3), (.3, .36), (.46, .4), (.5, .62), (.62, .7), (.72, .8), (.9, .84)]), ('l', '#f3ead2', .02, [(.1, .86), (.24, .84), (.34, .8), (.5, .62)]), ('e', '#c8402e', .3, .33, .03), ('e', '#3f78b8', .46, .36, .03), ('e', '#e8a02c', .58, .6, .03), ('e', '#7a4ac0', .68, .74, .03), ('e', '#2f8f7c', .9, .8, .03)]
b.SIGNS = {'gal': (1300, 150, None, [N('불암산아트포레', '#d9dcdc', .6, 'g9', .31), N('The GALLERY', '#d9dcdc', .34, 'mo6', .82)], []), 'bf': (1000, 330, None, [N('불암산나비정원', '#f4f5f4', .94, 'g9', cy=.3), N('Buramsan Butterfly Garden', '#f4f5f4', .94, 'mo6', cy=.76)], []),
 'bill': (1200, 620, '#9fcbe8', [N('불암산 힐링타운', '#2a2a2c', .72, 'mjb', cy=.24), N('철쭉동산 나들이', '#8a2468', .5, 'mjb', cy=.44)], [('p', '#5f8f52', [(0, .72), (.2, .6), (.42, .66), (.66, .54), (1, .66), (1, 1), (0, 1)]), ('p', '#dc5fa8', [(0, .84), (.3, .74), (.62, .8), (1, .74), (1, 1), (0, 1)]), ('p', '#c8419a', [(0, .94), (.4, .88), (1, .9), (1, 1), (0, 1)])]),
 'cafe': LIST('노원정원지원센터', ['카페포레스트', '홈가드닝 샵', '정원지원실', '반려식물학교', '반려식물병원']), 'cafew': W_('카페포레스트 4rest', '#f4f2ea'), 'cafeh': W_('# 노원 카페 포레스트', '#fbfbf6', 1300, 170), 'heal': W_('불암산 산림치유센터', '#f2f2ee', 1300, 180), 'bang': W_('책쉼터 방긋', '#3a3a3c', 800, 190, 'jua'),
 'kids': B_('불암산 유아숲체험장', '', '#7a5230', '#fdf6e0', 'jua'), 'kgar': B_('어린이 정원', '', '#7a5230', '#fdf6e0', 'jua'), 'pic': B_('불암산 피크닉장', '', '#5a3d26', '#f3e6c8'), 'cheol': B_('불암산 철쭉동산', '', '#8a2468', '#fdf0f8'), 'town': B_('불암산 힐링타운', '나비정원 · 철쭉동산 · 산림치유센터'), 'park': (900, 260, '#2f6fb0', [N('P', '#fbfbf8', .13, 'mo6', .13), N('불암산 힐링타운 주차장', '#fbfbf8', .7, 'g9', .6)], []),
 'trail': B_('전망대 가는 길', '', '#5a3d26', '#f3e6c8'), 'pond': B_('생태 연못', '', '#3c5a3a', '#f3f1e4'), 'wc': (500, 170, '#2f6fb0', [N('화장실', '#fbfbf8', .7, 'g9')], []), 'map': (600, 420, '#e9e4d4', [N('불암산 힐링타운 안내도', '#3a3632', .74, 'g8', cy=.07)], MAPS), 'welc': (500, 180, '#a5743f', [N('Welcome', '#fdf3d8', .8, 'jua')], [])}
b.SIGNS = {k: (int(v[0] * .8), int(v[1] * .8), *v[2:]) for k, v in b.SIGNS.items()}; b.SIGN2 = {}; b.FIXED = set(b.SIGNS); SHOPC = b.SHOPC; sname = lambda k: k
def _w(im, q=86): o = io.BytesIO(); im.convert('RGB').save(o, 'WEBP', quality=q); return o.getvalue()
def _noise(n, sc, amp, seed):                           # 이어 붙여도 티 안 나는 얼룩
    r = np.random.default_rng(seed); a = np.zeros((n, n))
    for s in sc: g = r.normal(size=(s, s)); g = np.pad(g, ((0, 1), (0, 1)), 'wrap'); i = np.linspace(0, s, n, endpoint=False); k = i.astype(int); f = i - k; f = f * f * (3 - 2 * f); u = g[k][:, k] * (1 - f)[None] + g[k][:, k + 1] * f[None]; v = g[k + 1][:, k] * (1 - f)[None] + g[k + 1][:, k + 1] * f[None]; a += u * (1 - f)[:, None] + v * f[:, None]
    return a / max(1e-6, a.std()) * amp
def _base(n, c, amp, seed, sc=(8, 16, 64)): a = np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float); return Image.fromarray(np.clip(a + _noise(n, sc, amp, seed)[..., None], 0, 255).astype(np.uint8))
def _wrap(d, n, x, y, r, c): [d.ellipse((x + i - r, y + j - r, x + i + r, y + j + r), fill=c) for i in (-n, 0, n) for j in (-n, 0, n) if -r < x + i < n + r and -r < y + j < n + r]
def azalea():
    n = 1024; r = random.Random(3); im = _base(n, '#5f7f3c', 12, 1); d = ImageDraw.Draw(im); M = _noise(n, (5, 9, 16, 28), 1, 7)
    for _ in range(9000): x, y = r.uniform(0, n), r.uniform(0, n); _wrap(d, n, x, y, r.uniform(2, 5), r.choice(['#4f7034', '#6f9244', '#7fa350', '#466530']))
    for _ in range(34000):
        x, y = r.uniform(0, n - 1), r.uniform(0, n - 1)
        if M[int(y), int(x)] > r.uniform(-1.5, 1.3): _wrap(d, n, x, y, r.uniform(1.6, 3.6), r.choice(['#d65aa8', '#e37fbe', '#c43f94', '#ea9ccd', '#b8348a']))
    return im
def planks(c, k, n=256, seed=1, vert=False, gap='#2a2622', amp=7):
    r = random.Random(seed); im = _base(n, c, amp, seed, (4, 32, 128)); d = ImageDraw.Draw(im, 'RGBA'); w = n / k
    for i in range(k): v = r.randint(-16, 16); d.rectangle((0, i * w, n, (i + 1) * w), fill=(255, 255, 255, v) if v > 0 else (0, 0, 0, -v)); d.line((0, i * w, n, i * w), fill=gap, width=2); x = r.uniform(0, n); d.line((x, i * w, x, (i + 1) * w), fill=gap, width=1)
    return im.rotate(90) if vert else im
def bricks(c, nx, ny, n=512, seed=1, amp=14, gap=(60, 60, 60, 150)):
    r = random.Random(seed); im = _base(n, c, 6, seed); d = ImageDraw.Draw(im, 'RGBA'); w, h = n / nx, n / ny
    for j in range(ny):
        for i in range(-1, nx + 1): x = (i + (j % 2) * .5) * w; v = r.randint(-amp * 2, amp * 2); v = v if 0 <= i < nx - 1 else 0; d.rectangle((x, j * h, x + w, j * h + h), fill=(255, 255, 255, v) if v > 0 else (0, 0, 0, -v), outline=gap)
    return im
def panes(nx, ny, c0, c1, fr, n=256, lw=6, seed=4):
    r = random.Random(seed); im = Image.new('RGB', (n, n), c0); d = ImageDraw.Draw(im); w, h = n / nx, n / ny; f = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
    for i in range(nx):
        for j in range(ny): t = r.random(); d.rectangle((i * w, j * h, i * w + w, j * h + h), fill=tuple(int(v) for v in f(c0) * (1 - t) + f(c1) * t)); d.polygon([(i * w, j * h + h * .8), (i * w + w * .7, j * h), (i * w + w, j * h), (i * w, j * h + h)], fill=tuple(int(min(255, v + 10)) for v in f(c0) * (1 - t) + f(c1) * t)); d.rectangle((i * w - lw / 2, j * h - lw / 2, i * w + w + lw / 2, j * h + h + lw / 2), outline=fr, width=lw)
    return im
def mural():                                            # 갤러리 접이문 일곱 짝: 큰 꽃잎·물결 모양(새 그림)
    W, H = 1120, 420; im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im); r = random.Random(12); w = W / 7; P = ['#c3322e', '#8fae62', '#c3322e', '#8fae62', '#b72c34', '#9ab468', '#c3322e']; Q = ['#f2b632', '#35b1c0', '#f2a27c', '#7c1f2c', '#f6d58a']
    for i in range(7):
        x = i * w; t = Image.new('RGB', (int(w), H), P[i]); e = ImageDraw.Draw(t)
        for j in range(4): cx, cy, a = r.uniform(.1, .9) * w, (j + .5) * H / 4 + r.uniform(-20, 20), r.uniform(0, 6.28); R = r.uniform(34, 62); e.polygon([(cx + R * (1 + .28 * sin(3 * k + a)) * cos(k) * .8, cy + R * (1 + .28 * cos(2 * k + a)) * sin(k)) for k in np.linspace(0, 2 * pi, 40)], fill=Q[(i * 2 + j) % 5])
        for j in range(3): cx, a = r.uniform(.2, .8) * w, r.uniform(0, 6); e.line([(cx + 30 * sin(k / 46 + a), k) for k in range(0, H, 8)], fill=Q[(i + j * 2 + 1) % 5], width=4)
        for j in range(5): cx, cy, R = r.uniform(10, w - 10), r.uniform(10, H - 10), r.uniform(4, 11); e.ellipse((cx - R, cy - R, cx + R, cy + R), fill='#4a141c')
        im.paste(t, (int(x), 0)); d.rectangle((x, 0, x + w, H - 1), outline='#f4f4f0', width=9)
    return im
def textures():
    t, c = T5.textures(); r = lambda im, w, h, q=86: (_w(im, q), [w, h])
    t.update(azalea=r(azalea(), 15, 15, 72), bgpv=r(_base(512, '#c8ab8f', 9, 11, (6, 90, 200)), 6, 6), deck=r(planks('#77736c', 14), 2.1, 2.1), deckw=r(planks('#8d7863', 14, seed=3), 2.1, 2.1), bwood=r(planks('#4a4748', 16, n=512, seed=5, vert=True, gap='#1c1b1c', amp=9), 2.6, 2.6), gbrk=r(bricks('#a7a59f', 8, 16, seed=6, amp=8), 3.2, 3.2), plaza=r(bricks('#c9c7c0', 12, 12, seed=8, amp=7, gap=(90, 90, 90, 70)), 3.6, 3.6), dkbk=r(bricks('#6f6e6d', 7, 22, seed=9, amp=15, gap=(40, 40, 42, 120)), 2.8, 2.8),
             ghw=r(panes(2, 2, '#9fc0c4', '#d5e4e2', '#eef1ef'), 2.4, 3.2), ghr=r(panes(2, 4, '#c3d6da', '#e6efee', '#f6f8f7', lw=8), 2.4, 4), solar=r(panes(3, 2, '#26364e', '#31435e', '#8f979f', lw=5), 3.3, 3.6), mural=r(mural(), 1, 1), fgl=r(panes(1, 2, '#3f6478', '#86aebe', '#e9ecea', lw=8), 1.5, 3)); return t, c
MASKS = T5.MASKS

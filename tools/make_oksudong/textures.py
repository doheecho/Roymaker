# 무늬 그림: 바닥·옹벽·외벽(아파트마다 한 세대 × 두 층)·집 벽. 로드뷰에서 본 색과 창 배치를 따라 그린다
from kit import *
D = ImageDraw.Draw
# ── 바닥 ──
@tex('ground', (7, 7), .97)
def _(): a = mix(noise(256, 256, '#56663a', 16, 3, 9), noise(256, 256, '#5d5a3c', 13, 5, 3)); return im(a + np.random.RandomState(2).randn(256, 256, 1) * 9)
@tex('lawn', (5, 5), .96)
def _(): return im(mix(noise(256, 256, '#6f8746', 13, 7, 7), noise(256, 256, '#64793f', 9, 9, 2)) + np.random.RandomState(4).randn(256, 256, 1) * 8)
@tex('asph', (8, 8), .96)
def _(): return im(mix(noise(256, 256, '#54565a', 9, 11, 14), noise(256, 256, '#4c4e52', 7, 12, 1)) + np.random.RandomState(6).randn(256, 256, 1) * 5)
@tex('deck', (6, 6), .93)
def _(): i = im(mix(noise(256, 256, '#b3b1ab', 9, 13, 10), noise(256, 256, '#a9a79f', 5, 14, 1))); d = D(i); [d.line((k, 0, k, 256), fill=(150, 148, 142)) for k in (0, 128)]; [d.line((0, k, 256, k), fill=(150, 148, 142)) for k in (0, 128)]; return i
@tex('pave', (2.4, 2.4), .94)
def _():
    i = im(noise(256, 256, '#8d8780', 3, 15)); d = D(i); r = random.Random(3)
    for y in range(0, 256, 16):
        for x in range(-32, 256, 32): o = (y // 16 % 2) * 16; c = r.choice(('#a39a90', '#9c938a', '#aaa198', '#a8887a')); d.rectangle((x + o + 1, y + 1, x + o + 30, y + 14), fill=shade(c, r.uniform(.94, 1.05)))
    return i
@tex('plaza', (4, 4), .9)
def _():
    i = im(noise(256, 256, '#b4aa9c', 3, 17)); d = D(i); r = random.Random(5)
    for y in range(0, 256, 32):
        for x in range(0, 256, 32): d.rectangle((x + 1, y + 1, x + 30, y + 30), fill=shade(r.choice(('#b9ae9f', '#aea394', '#c2b8aa', '#a8705c') if (x + y) % 128 == 0 else ('#b9ae9f', '#aea394', '#c2b8aa')), r.uniform(.95, 1.04)))
    return i
@tex('sand', (5, 5), .98)
def _(): return im(mix(noise(256, 256, '#cbb189', 9, 19, 8), noise(256, 256, '#c2a67c', 6, 20, 1)))
@tex('urethane', (4, 4), .9)
def _(): return im(noise(128, 128, '#a5533f', 6, 21, 1))
@tex('turf', (14, 7), .95)
def _(): a = noise(256, 128, '#4c7a40', 5, 23, 1); a[:, 128:] *= 1.13; return im(a)
@tex('track', (6, 6), .97)
def _(): return im(mix(noise(256, 256, '#d6bd93', 8, 25, 9), noise(256, 256, '#cdb388', 5, 26, 1)))
@tex('park', (5, 5), .96)
def _(): return im(mix(noise(256, 256, '#7c8c4e', 10, 27, 6), noise(256, 256, '#8f8a66', 9, 28, 9)))
@tex('bark', (1, 2), .95)
def _(): a = noise(64, 128, '#6a5644', 12, 29, 1); a[:, ::9] *= .75; return im(a)
@tex('leaf', (1, 1), .93)
def _(): return im(mix(noise(128, 128, '#f4f6ee', 24, 31, 2), noise(128, 128, '#ffffff', 20, 32, 5)) + 6)
# ── 옹벽·담 ──
def stain(a, k, seed):
    r = np.random.RandomState(seed); h, w = a.shape[:2]; s = np.zeros((1, w)); 
    for _ in range(w // 9): x = r.randint(w); s[0, max(0, x - r.randint(1, 7)):x + r.randint(1, 7)] += r.rand()
    return a * (1 - k * np.clip(s, 0, 1)[..., None] * np.linspace(1, .35, h)[:, None, None])
@tex('rwall', (4, 3), .93)
def _(): i = im(stain(mix(noise(512, 384, '#a7a296', 7, 33, 16), noise(512, 384, '#9e998d', 5, 34, 1)), .22, 3)); d = D(i); [d.line((0, y, 512, y), fill=(128, 123, 113), width=3) for y in (0, 128, 256)]; [d.line((x, 128 * k, x, 128 * k + 128), fill=(128, 123, 113), width=3) for k in range(3) for x in ((0, 256) if k % 2 else (128, 384))]; return i
@tex('stone', (2.6, 2.6), .95)
def _():                                                  # 견치석: 마름모로 쌓은 돌
    i = im(noise(256, 256, '#77736a', 5, 35)); d = D(i); r = random.Random(8)
    for y in range(-32, 288, 32):
        for x in range(-64, 320, 64):
            o = (y // 32 % 2) * 32; c = shade(r.choice(('#8f8a7e', '#9a9488', '#857f74', '#a29b8b')), r.uniform(.92, 1.06)); d.polygon([(x + o + 32, y - 28), (x + o + 61, y), (x + o + 32, y + 28), (x + o + 3, y)], fill=c)
    return i.filter(ImageFilter.GaussianBlur(.5))
@tex('rubble', (3, 3), .96)
def _():                                                  # 막돌 붙임(극동그린·삼성 상가 아래 벽)
    r = np.random.RandomState(12); P = r.rand(70, 2) * 256; y, x = np.mgrid[0:256, 0:256]; Dm = np.min([[np.hypot(x - p[0] + a, (y - p[1] + b) * 1.3) for a in (-256, 0, 256) for b in (-256, 0, 256)] for p in P], axis=1); o = np.sort(Dm, 0); k = np.argmin(Dm, 0); t = r.randint(-22, 20, 70)[k]; a = np.stack([158 + t, 146 + t, 124 + t], -1).astype(float); a[(o[1] - o[0]) < 3.4] = (84, 78, 68); return im(a + r.randn(256, 256, 1) * 6)
@tex('flute', (2, 2), .9)
def _(): a = noise(128, 128, '#c9bfa6', 3, 37, 2); a *= (1 - .17 * (np.arange(128) % 16 < 5))[None, :, None]; return im(a)
@tex('curb', (3, .3), .9)
def _(): i = im(noise(128, 32, '#a9a69f', 6, 39)); D(i).line((0, 0, 0, 32), fill=(118, 115, 108)); return i
def bars(w, h, col, n, top=.08, rails=(0, .46, .94)):
    i = Image.new('RGBA', (w, h), hx(col) + (0,)); d = D(i); c = hx(col) + (255,)
    for k in range(n): x = (k + .5) * w / n; d.rectangle((x - w * .009, h * .04, x + w * .009, h), fill=c)
    for q in rails: d.rectangle((0, h * q, w, h * q + h * .065), fill=c)
    for x in (0,): d.rectangle((x, 0, x + w * .03, h), fill=c)
    return i
for _n, _cc in (('rail_y2', '#f4f2ec'), ('rail_g', '#4f8f6c'), ('rail_w', '#c9cecf'), ('rail_d', '#4a4d50'), ('rail_y', '#a8d23c')): (lambda n, c: tex(n, (2, 1.1), .6, .2, 'mask', True)(lambda: bars(128, 64, c, 14)))(_n, _cc)
@tex('mesh', (2, 2), .6, .2, 'mask', True)
def _():
    i = Image.new('RGBA', (128, 128), (104, 128, 112, 0)); d = D(i)
    for k in range(-128, 256, 10): d.line((k, 0, k + 128, 128), fill=(104, 128, 112, 255), width=1); d.line((k + 128, 0, k, 128), fill=(104, 128, 112, 255), width=1)
    d.rectangle((0, 0, 127, 4), fill=(96, 120, 104, 255)); d.rectangle((0, 0, 3, 127), fill=(96, 120, 104, 255)); return i
@tex('woodf', (3, 1.9), .9)
def _():                                                  # 한림말길 111동 나무 울타리(단풍잎 무늬)
    i = im(noise(192, 128, '#6f5a49', 5, 41)); d = D(i); [d.rectangle((x, 0, x + 1, 128), fill=(74, 58, 46)) for x in range(0, 192, 7)]; d.rectangle((0, 0, 192, 5), fill=(96, 78, 62)); [d.line((70, 44 + 9 * k, 124, 26 + 9 * k), fill=(140, 74, 50), width=3) for k in range(4)]; d.regular_polygon((58, 58, 11), 5, fill=(146, 72, 46)); return i
# ── 지붕 ──
@tex('roof_g', (5, 5), .92)
def _(): return im(mix(noise(256, 256, '#62957f', 9, 43, 12), noise(256, 256, '#5a8c77', 5, 44, 1)))
@tex('roof_n', (5, 5), .92)
def _():
    i = im(mix(noise(256, 256, '#3f9670', 8, 45, 12), noise(256, 256, '#3a8c68', 4, 46, 1))); d = D(i); r = random.Random(4)
    for k in range(7): x, y = r.randint(0, 256), r.randint(0, 256); d.line([(x + 40 * j, y + r.randint(-14, 14)) for j in range(5)], fill=(104, 196, 160), width=2)
    return i
@tex('roof_w', (5, 5), .85)
def _(): return im(mix(noise(128, 128, '#dedfdb', 7, 47, 8), noise(128, 128, '#d4d5d0', 4, 48, 1)))
@tex('roof_r', (4, 4), .9)
def _():
    i = im(noise(256, 256, '#a2553f', 6, 49, 3)); d = D(i); [d.line((0, y, 256, y), fill=(126, 62, 46), width=2) for y in range(0, 256, 16)]; [d.line((x, 0, x, 256), fill=(150, 78, 58)) for x in range(0, 256, 32)]; return i
@tex('roof_c', (5, 5), .93)
def _(): return im(mix(noise(128, 128, '#a5a299', 9, 51, 8), noise(128, 128, '#9a978e', 6, 52, 1)))
@tex('tile', (1.6, 1.4), .6)
def _():                                                  # 주황 기와(극동 현관 지붕, 한남하이츠)
    a = np.zeros((128, 128, 3)); x = np.arange(128); w = .72 + .28 * np.abs(np.sin(x / 128 * pi * 5)); y = np.arange(128); v = .8 + .2 * ((y % 32) / 32); a[:] = np.array((226, 88, 48)); return im(a * w[None, :, None] * v[:, None, None])
@tex('vtile', (2.4, 2.4), .85)
def _():
    i = im(noise(256, 256, '#a8624e', 7, 53, 4)); d = D(i); r = random.Random(5)
    for y in range(0, 256, 21):
        for x in range(0, 256, 16): d.rectangle((x + 1, y + 1, x + 14, y + 19), fill=shade('#ab6552', r.uniform(.86, 1.1)))
        d.line((0, y, 256, y), fill=(112, 60, 46), width=2)
    return i
@tex('acbox', (.8, .65), .6)
def _(): i = Image.new('RGB', (64, 52), (222, 223, 219)); d = D(i); d.ellipse((7, 5, 47, 45), fill=(128, 130, 130)); [d.ellipse((7 + k, 5 + k, 47 - k, 45 - k), outline=(168, 170, 168)) for k in (0, 6, 12)]; d.line((54, 4, 54, 46), fill=(160, 160, 158)); return i
# ── 창 그리기 ──
GL_T = ('#4f8d8f', '#5c9a9a', '#477f84', '#6aa6a2'); GL_D = ('#39464c', '#46545a', '#2f3a40', '#526168'); GL_B = ('#5b93b4', '#6ea4c0', '#4c84a6', '#82b2c8')
class Cv:
    """외벽 그림판: ppm = 1m에 몇 px, y는 아래에서 위로(층 바닥 기준)"""
    def __init__(s, W, H, base, ppx, ppy, seed=1, amp=3): s.W, s.H, s.x, s.y = W, H, ppx, ppy; s.i = im(mix(noise(round(W * ppx), round(H * ppy), base, amp * 1.6, seed, 14), noise(round(W * ppx), round(H * ppy), base, amp, seed + 1))); s.d = D(s.i); s.r = random.Random(seed)
    def R(s, x0, x1, y0, y1, c, k=1.): s.d.rectangle((x0 * s.x, (s.H - y1) * s.y, x1 * s.x - 1, (s.H - y0) * s.y - 1), fill=shade(c, k))
    def grad(s, x0, x1, y0, y1, c0, c1): a, b = int((s.H - y1) * s.y), int((s.H - y0) * s.y); [s.d.line((x0 * s.x, j, x1 * s.x - 1, j), fill=tuple(int(u + (v - u) * (j - a) / max(1, b - a)) for u, v in zip(hx(c0), hx(c1)))) for j in range(a, b)]
    def sash(s, x0, x1, y0, y1, n=2, fr='#e6e6e0', gl=GL_T, t=.06, cur=.35, sh=True):
        if sh: s.R(x0 - .05, x1 + .05, y0 - .08, y1 + .05, '#6f6a60', .9)
        s.R(x0, x1, y0, y1, fr); w = (x1 - x0 - t) / n
        for k in range(n):
            a, b = x0 + t + k * w, x0 + (k + 1) * w; g = s.r.choice(gl); s.grad(a, b, y0 + t, y1 - t, shade(g, 1.18), shade(g, .78))
            if s.r.random() < cur: c = s.r.choice(('#d9d5c8', '#c9c2ae', '#b8c4c4', '#a8a090')); s.grad(a, a + (b - a) * s.r.uniform(.4, 1), y0 + t, y1 - t, c, shade(c, .7))
            else: p = [((a + (b - a) * u) * s.x, (s.H - (y0 + (y1 - y0) * v)) * s.y) for u, v in ((.1, .1), (.42, .1), (.9, .9), (.58, .9))]; s.d.polygon(p, fill=shade(g, 1.28))
    def rail(s, x0, x1, y0, h, c, n=None, solid=None):
        if solid: s.R(x0, x1, y0, y0 + h, solid)
        n = n or int((x1 - x0) / .16); [s.R(x0 + (k + .5) * (x1 - x0) / n - .018, x0 + (k + .5) * (x1 - x0) / n + .018, y0, y0 + h, c) for k in range(n)]; s.R(x0, x1, y0 + h - .07, y0 + h, c, 1.12); s.R(x0, x1, y0, y0 + .06, c, .85)
    def ac(s, x, y): s.R(x, x + .82, y, y + .66, '#d9dad6'); s.d.ellipse(((x + .1) * s.x, (s.H - y - .6) * s.y, (x + .62) * s.x, (s.H - y - .08) * s.y), fill=(120, 122, 122), outline=(160, 160, 158)); s.R(x - .05, x + .9, y - .07, y, '#777')
    def line(s, y, c, t=.05): s.R(0, s.W, y, y + t, c)
FAC = {}                                                   # 이름 → (세대 폭, 층 높이, 튀어나온 칸 [(x0, x1)…], 벽색)
NF = 4                                                     # 무늬 한 장에 담는 층수
def fac(n, W, FH, base, pops=(), px=(1024, 1024), seed=1, amp=2.4, q=86):
    def w(f):
        FAC[n] = (W, FH, pops, base)
        def g():
            c = Cv(W, FH * NF, base, px[0] / W, px[1] / (FH * NF), seed, amp)
            for k in range(NF): f(c, k * FH)
            return c.i
        tex(n, (W, FH * NF), .8, q=q)(g); return f
    return w
# 옥수극동: 흰 벽, 청록 유리 + 금색 난간, 에어컨
@fac('kd_f', 11.2, 2.75, '#e9e6db', ((.35, 4.25), (6.95, 10.85)), seed=61)
def _(c, y):
    for a, b in ((.35, 4.25), (6.95, 10.85)):
        c.R(a, b, y + .02, y + 2.75, '#d8d4c6'); c.sash(a + .12, b - .12, y + .42, y + 2.42, 4, c.r.choice(('#e8e8e4', '#5b4b3c', '#4b4640')), c.r.choice((GL_T, GL_T, GL_D)), cur=.3); c.rail(a + .1, b - .1, y + .3, .95, '#b08f35'); c.R(a, b, y + 2.58, y + 2.75, '#c9c4b4')
    for a in (4.55, 5.75): c.sash(a, a + .95, y + .95, y + 2.25, 2, '#ececea', GL_T)
    c.ac(*(c.r.choice(((4.5, y + .15), (5.8, y + .15)))))
@fac('kd_b', 11.2, 2.75, '#ddd6c6', seed=62)
def _(c, y):
    for a, w_, s_ in ((.7, 1.5, 1.15), (3.0, .8, 1.45), (4.5, 1.3, 1.15), (6.5, 1.3, 1.15), (8.3, .8, 1.45), (9.3, 1.4, 1.15)): c.sash(a, a + w_, y + s_, y + 2.25, 2, '#dfe0dc', GL_D)
    c.line(y, '#c4bcaa', .05)
    if c.r.random() < .7: c.ac(5.95, y + .3)
@fac('kd_s', 2.6, 2.75, '#dccfae', seed=63, px=(256, 1024))
def _(c, y): c.sash(.5, 2.1, y + 1.5, y + 2.15, 2, '#8a7d66', GL_D, cur=0); c.line(y, '#cbbd9b', .05)
@fac('kd_c', 8, 2.75, '#b9a98c', seed=64)                  # 복도 안쪽 벽(그늘)
def _(c, y):
    c.grad(0, 8, y, y + 2.75, '#8f826c', '#a89a80')
    for a in (.4, 4.4): c.R(a, a + .95, y, y + 2.05, '#a8661f'); c.R(a + .08, a + .87, y + .1, y + 1.95, '#c47d2c'); c.sash(a + 1.4, a + 2.9, y + .95, y + 2.05, 2, '#9a948a', GL_D, cur=.5)
# 옥수삼성: 베이지 세로골 벽, 푸른 유리, 흰 난간
@fac('ss_f', 11.6, 2.8, '#cfc6ae', ((.3, 6.1), (7.2, 11.1)), seed=65)
def _(c, y):
    for x in np.arange(0, 11.6, .14): c.R(x, x + .045, y, y + 2.8, '#b9b098')
    for a, b in ((.3, 6.1), (7.2, 11.1)): c.R(a, b, y, y + 2.8, '#dcd5c2'); c.sash(a + .1, b - .1, y + .35, y + 2.5, 6 if b - a > 5 else 4, '#dfe3e2', (GL_B + GL_T), cur=.22); c.rail(a + .05, b - .05, y + .2, 1.0, '#e4e6e2'); c.R(a, b, y + 2.62, y + 2.8, '#c8bfa9')
@fac('ss_b', 11.6, 2.8, '#cbc2aa', seed=66)
def _(c, y):
    for x in np.arange(0, 11.6, .14): c.R(x, x + .045, y, y + 2.8, '#b7ae96')
    for a, w_, s_ in ((.8, 1.2, 1.2), (2.9, 1.6, 1.0), (5.4, .8, 1.5), (7.0, 1.6, 1.0), (9.6, 1.2, 1.2)): c.sash(a, a + w_, y + s_, y + 2.3, 2, '#e6e6e2', GL_D)
@fac('ss_s', 2.8, 2.8, '#d8d0bb', seed=67, px=(256, 1024))
def _(c, y): c.sash(.55, 2.25, y + 1.2, y + 2.1, 2, '#9ba3a5', GL_B, cur=0)
@fac('ss_c', 8, 2.8, '#b3a88f', seed=68)
def _(c, y):
    c.grad(0, 8, y, y + 2.8, '#857b66', '#a3987f')
    for a in (.4, 4.4): c.R(a, a + .95, y, y + 2.1, '#5e6d74'); c.R(a + .08, a + .87, y + .1, y + 2, '#74858c'); c.sash(a + 1.4, a + 2.9, y + .95, y + 2.05, 2, '#a3a39b', GL_D, cur=.5)
# 극동그린: 밝은 회색(위)·밤색(아래 5층), 청록 유리
def _green(c, y, k):
    w = '#d3cfca' if k else '#a08d80'; c.R(0, 12.4, y, y + 2.8, w)
    for a, b in ((.3, 4.3), (4.9, 7.3), (7.9, 11.9)): c.R(a, b, y, y + 2.8, shade(w, 1.06)); c.sash(a + .1, b - .1, y + .35, y + 2.45, 4 if b - a > 3 else 2, '#b9bcba', GL_T, cur=.25); c.rail(a + .05, b - .05, y + .25, .95, '#8d9492'); c.R(a, b, y + 2.58, y + 2.8, shade(w, .88))
    c.ac(7.35, y + .2)
fac('gr_f', 12.4, 2.8, '#d3cfca', ((.3, 4.3), (7.9, 11.9)), seed=69)(lambda c, y: _green(c, y, 1)); fac('gr_l', 12.4, 2.8, '#a08d80', ((.3, 4.3), (7.9, 11.9)), seed=70)(lambda c, y: _green(c, y, 0))
@fac('gr_b', 12.4, 2.8, '#d0ccc6', seed=71)
def _(c, y):
    for a, w_, s_ in ((.9, 1.5, 1.0), (3.4, .8, 1.5), (5.2, 2.0, 1.0), (8.3, .8, 1.5), (10, 1.5, 1.0)): c.sash(a, a + w_, y + s_, y + 2.3, 2, '#e8e8e4', GL_B)
    c.line(y, '#bcb7b0', .05)
@fac('gr_s', 2.6, 2.8, '#c2b9ae', seed=72, px=(256, 1024))
def _(c, y): c.sash(.6, 2.0, y + 1.2, y + 2.1, 2, '#e5e5e1', GL_B, cur=0)
# 한남하이츠아파트: 살구빛 베이지, 짙은 유리와 검은 난간, 흰 세로기둥
@fac('hh_f', 12.0, 2.75, '#ccb08a', ((.5, 5.6), (6.4, 11.5)), seed=73)
def _(c, y):
    for a, b in ((.5, 5.6), (6.4, 11.5)): c.R(a, b, y, y + 2.75, '#bda27c'); c.sash(a + .1, b - .1, y + .4, y + 2.45, 5, c.r.choice(('#8b8378', '#dfdfda', '#55504a')), GL_D + GL_T, cur=.3); c.rail(a + .05, b - .05, y + .28, .95, '#34363a'); c.R(a, b, y + 2.55, y + 2.75, '#b2966f')
@fac('hh_b', 12.0, 2.75, '#c9ae88', seed=74)
def _(c, y):
    for a, w_, s_ in ((.8, 1.4, 1.0), (3, .8, 1.4), (4.6, 1.5, 1.0), (6.9, 1.5, 1.0), (9, .8, 1.4), (10.2, 1.3, 1.0)): c.sash(a, a + w_, y + s_, y + 2.2, 2, '#e6e5df', GL_D)
    c.line(y, '#b89c75', .05)
@fac('hh_s', 2.6, 2.75, '#e3ddd0', seed=75, px=(256, 1024))
def _(c, y): c.sash(.7, 1.9, y + 1.3, y + 2.1, 2, '#e9e9e5', GL_B, cur=0)
@fac('hh_c', 8, 2.75, '#a99878', seed=76)
def _(c, y):
    c.grad(0, 8, y, y + 2.75, '#85765d', '#a08f71')
    for a in (.4, 4.4): c.R(a, a + .95, y, y + 2.05, '#b98a36'); c.sash(a + 1.4, a + 2.9, y + .95, y + 2.05, 2, '#a39c8e', GL_D, cur=.5)
# 옥수하이츠: 상아색, 세로로 이어진 승강기 탑
@fac('oh_f', 11.4, 2.75, '#e4dfd3', ((.4, 5.2), (6.2, 11.0)), seed=77)
def _(c, y):
    for a, b in ((.4, 5.2), (6.2, 11.0)): c.R(a, b, y, y + 2.75, '#d3ccbd'); c.sash(a + .1, b - .1, y + .4, y + 2.45, 4, c.r.choice(('#e9e9e5', '#7b6f60')), GL_T + GL_D, cur=.3); c.rail(a + .05, b - .05, y + .28, .95, '#a08a5c'); c.R(a, b, y + 2.56, y + 2.75, '#c6bfae')
    c.ac(5.28, y + .2)
@fac('oh_b', 11.4, 2.75, '#dcd3c2', seed=78)
def _(c, y):
    for a, w_ in ((.6, 1.7), (3.1, 1.1), (4.9, 1.6), (7.2, 1.6), (9.4, 1.4)): c.sash(a, a + w_, y + .95, y + 2.2, 2, '#eceae4', GL_B)
    c.line(y, '#c98a52' if c.r.random() < .5 else '#cfc4b0', .05)
@fac('oh_s', 3.0, 2.75, '#efece4', seed=79, px=(256, 1024))
def _(c, y): c.sash(1.0, 2.0, y + 1.2, y + 2.0, 1, '#c9c9c4', GL_D, cur=0)
# 시범아파트(5층, 1970년대): 동마다 색이 다른 낡은 벽
for _n, _b2, _w2 in (('sb_y', '#cfcb9c', '#efece0'), ('sb_p', '#d9977d', '#f0e6dc')):
    def _mk(b, w):
        def f(c, y):
            for a in (.3, 5.0): c.R(a, a + 4.3, y + .05, y + 2.6, w); c.sash(a + .1, a + 4.2, y + .95, y + 2.35, 5, c.r.choice(('#e9e9e5', '#a8a49a')), GL_T + GL_D, cur=.4); c.R(a, a + 4.3, y + .1, y + .9, b, c.r.uniform(.92, 1.05)); c.line(y, '#a8a48c', .06)
        return f
    fac(_n + 'f', 9.6, 2.7, _b2, ((.3, 4.6), (5.0, 9.3)), seed=81, amp=5)(_mk(_b2, _w2))
@fac('sb_b', 9.6, 2.7, '#d2c9b2', seed=83, amp=6)
def _(c, y):
    for a, w_ in ((.7, 1.5), (3.2, 1.0), (5.4, 1.0), (7.4, 1.5)): c.sash(a, a + w_, y + 1, y + 2.15, 2, '#dcdcd6', GL_D)
@fac('sb_s', 2.8, 2.7, '#e2dccb', seed=84, px=(256, 1024), amp=5)
def _(c, y): c.R(.5, 2.3, y + 1.0, y + 2.2, '#4a4a46'); c.R(.5, 2.3, y + 1.0, y + 1.35, '#cfc8b6'); c.line(y + 2.4, '#b9b2a0', .05)
# 한남하이츠(빌라): 크림색 미장, 방범창 · 옆벽은 누런 돌
@fac('vh_f', 10.0, 2.8, '#dcd8b8', ((.6, 4.6),), seed=85)
def _(c, y):
    c.R(.6, 4.6, y, y + 2.8, '#e6e2c8'); c.sash(.8, 4.4, y + .6, y + 2.4, 4, '#5a4f42', GL_D, cur=.3); c.rail(.75, 4.45, y + .45, .8, '#6a5a48')
    c.sash(5.4, 7.0, y + .95, y + 2.2, 2, '#6a5c4c', GL_D); c.sash(7.9, 9.3, y + .95, y + 2.2, 2, '#6a5c4c', GL_D); c.ac(7.05, y + .5)
@fac('vh_b', 10.0, 2.8, '#d6d2b2', seed=86)
def _(c, y):
    for a, w_ in ((.8, 1.6), (3.2, .9), (5.6, .9), (7.4, 1.6)): c.sash(a, a + w_, y + 1, y + 2.15, 2, '#6a5c4c', GL_D); c.rail(a, a + w_, y + 1, 1.15, '#8a8276', 8)
@tex('ystone', (2.4, 2.4), .95)
def _():
    i = im(noise(256, 256, '#9c8c66', 5, 87)); d = D(i); r = random.Random(9); y = 0
    while y < 256:
        h = r.randint(12, 26); x = -r.randint(0, 30)
        while x < 256: w = r.randint(22, 58); d.rounded_rectangle((x + 1, y + 1, x + w - 2, y + h - 2), 4, fill=shade(r.choice(('#d8c79a', '#cdb888', '#e2d4ac', '#c4ad7c', '#b9a67e')), r.uniform(.92, 1.07))); x += w
        y += h
    return i.filter(ImageFilter.GaussianBlur(.5))
@fac('go_f', 10.6, 2.8, '#eeeeea', ((.4, 5.0), (5.6, 10.2)), seed=88)
def _(c, y):
    for a, b in ((.4, 5.0), (5.6, 10.2)): c.sash(a + .1, b - .1, y + .4, y + 2.45, 4, '#e6e6e2', GL_T, cur=.3); c.rail(a + .05, b - .05, y + .28, .95, '#9aa3a3')
@tex('plainw', (4, 5.5), .88)
def _(): i = im(stain(mix(noise(256, 352, '#f1f0ea', 4, 89, 16), noise(256, 352, '#eceae3', 3, 90, 1)), .1, 7)); d = D(i); [d.line((0, y, 256, y), fill=(216, 213, 204)) for y in (0, 176)]; d.line((0, 0, 0, 352), fill=(222, 219, 210)); return i
# ── 집 벽 ──
def brick(n, c, j, seed, size=(1.76, 1.28)):
    @tex(n, size, .92)
    def _():
        i = im(noise(256, 256, j, 4, seed)); d = D(i); r = random.Random(seed)
        for y in range(16):
            for x in range(-1, 9): o = (y % 2) * 16; d.rectangle((x * 32 + o + 1, y * 16 + 1, x * 32 + o + 30, y * 16 + 14), fill=shade(c, r.uniform(.82, 1.14)))
        return i
brick('br_r', '#9c4f3c', '#8f8378', 91); brick('br_b', '#6b4636', '#5d5149', 92); brick('br_o', '#b87452', '#a3978a', 93); brick('br_g', '#8d8880', '#7b766e', 94); brick('br_y', '#c4aa82', '#a89a86', 95)
@tex('tilew', (1.6, 1.6), .6)
def _(): i = im(noise(128, 128, '#dedcd2', 3, 96)); d = D(i); [d.line((0, k, 128, k), fill=(182, 178, 166)) for k in range(0, 128, 8)]; [d.line((k, 0, k, 128), fill=(182, 178, 166)) for k in range(0, 128, 16)]; return i
@tex('gran', (2.4, 2.4), .7)
def _(): i = im(noise(256, 256, '#b8aea0', 9, 97)); d = D(i); [d.line((0, k, 256, k), fill=(134, 125, 113), width=2) for k in (0, 85, 170)]; [d.line((k, 0, k, 256), fill=(140, 131, 119), width=2) for k in (0, 128)]; return i
@tex('dgran', (2.4, 2.4), .55)
def _(): i = im(noise(256, 256, '#55565a', 6, 98)); d = D(i); [d.line((0, k, 256, k), fill=(38, 39, 42), width=2) for k in (0, 64, 128, 192)]; [d.line((k, j * 64, k, j * 64 + 64), fill=(38, 39, 42), width=2) for j in range(4) for k in ((0, 128) if j % 2 else (64, 192))]; return i
@tex('stucco', (3, 3), .92)
def _(): return im(stain(mix(noise(256, 256, '#f0eee8', 4, 99, 12), noise(256, 256, '#e8e6df', 4, 100, 1)), .1, 11))
@tex('metalp', (2, 2), .55, .25)
def _(): a = noise(128, 128, '#e8eaea', 2, 101, 2); a *= (1 - .2 * (np.arange(128) % 32 < 3))[None, :, None]; return im(a)
# 창·문 그림 모음(집과 가게가 같이 쓴다): 4 × 4 칸
WIN = {}
@tex('win', (1, 1), .45, .05, q=90)
def _():
    i = Image.new('RGB', (1024, 1024), (90, 90, 88)); r = random.Random(7)
    def cell(k, f): x, y = k % 4 * 256, k // 4 * 256; c = Cv(1, 1, '#808080', 256, 256, 200 + k, 0); f(c); i.paste(c.i, (x, y))
    for k, (fr, gl, n) in enumerate((('#eeeeea', GL_D, 2), ('#eeeeea', GL_T, 2), ('#54504a', GL_D, 2), ('#e9e9e5', GL_B, 2), ('#eeeeea', GL_D, 4), ('#5a5148', GL_T, 4))): cell(k, lambda c: c.sash(0, 1, 0, 1, n, fr, gl, .05, .4, False))
    def grille(c): c.sash(0, 1, 0, 1, 2, '#eeeeea', GL_D, .05, .5, False); c.rail(0, 1, 0, 1, '#d8d8d4', 9)
    def door(col):
        def f(c): c.R(0, 1, 0, 1, '#4a4744'); c.R(.07, .93, 0, .95, col); c.R(.16, .84, .5, .86, shade(col, .8)); c.R(.16, .84, .08, .42, shade(col, .86)); c.R(.8, .86, .44, .5, '#d8c27a')
        return f
    def gdoor(c): c.R(0, 1, 0, 1, '#3c4044'); [c.grad(a, a + .44, .04, .94, '#7fa0a8', '#3f545c') for a in (.04, .52)]; c.R(.43, .46, .35, .65, '#ddd'); c.R(.54, .57, .35, .65, '#ddd')
    def shut(c): c.R(0, 1, 0, 1, '#9a9a96'); [c.R(0, 1, k / 16, k / 16 + .012, '#6e6e6a') for k in range(16)]
    def shop(warm):
        def f(c):
            c.R(0, 1, 0, 1, '#34373a'); c.grad(.03, .97, .05, .96, '#d9c9a2' if warm else '#a9b8ba', '#5e5240' if warm else '#4d5a5e')
            for _ in range(7): a = c.r.uniform(.05, .85); c.R(a, a + c.r.uniform(.05, .13), .06, c.r.uniform(.2, .55), c.r.choice(('#7a5a3c', '#8a8d8c', '#c0a070', '#5c4a3a', '#b55a42')))
            [c.R(a - .012, a + .012, .04, .97, '#3a3d40') for a in (.03, .345, .66, .97)]; c.R(0, 1, .76, .785, '#3a3d40')
        return f
    for k, f in ((6, grille), (7, door('#7a4a34')), (8, door('#56707c')), (9, gdoor), (10, shut), (11, shop(True)), (12, shop(False)), (13, lambda c: (c.R(0, 1, 0, 1, '#b8bab6'), c.ac(.09, .17))), (14, lambda c: c.sash(0, 1, 0, 1, 1, '#eeeeea', GL_D, .07, .3, False)), (15, lambda c: (c.R(0, 1, 0, 1, '#5b6064'), [c.grad(.04 + .24 * k, .25 + .24 * k, .05, .95, '#6f93a0', '#33464e') for k in range(4)]))): cell(k, f)
    return i
WK = dict(w2=0, t2=1, d2=2, b2=3, w4=4, t4=5, gr=6, door=7, doorb=8, gdoor=9, shut=10, shop=11, shopc=12, ac=13, w1=14, curt=15)
def wuv(k, n=1): i = WK[k]; x, y = i % 4 / 4, i // 4 / 4; e = .002; return (x + e, x + .25 - e, y + e, y + .25 - e)
if __name__ == '__main__':
    import sys; ns = [n for n in TEX if not sys.argv[1:] or any(a in n for a in sys.argv[1:])]; W = 300; S_ = Image.new('RGB', (W * 7, (len(ns) // 7 + 1) * 210), (200, 60, 200)); d = D(S_)
    for k, n in enumerate(ns): i = image(n).convert('RGBA'); i.thumbnail((W - 6, 190)); S_.paste(i, (k % 7 * W, k // 7 * 210), i); d.text((k % 7 * W, k // 7 * 210 + 192), n, font=font(14), fill=(255, 255, 255))
    S_.save('/home/claude/w/tex.jpg')

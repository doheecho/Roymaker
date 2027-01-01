# 로드뷰 사진을 보고 만든 사실적인 외벽 무늬 그리기(서울숲푸르지오·힐스테이트 서울숲리버가 함께 쓴다). 치수는 모두 m
import random, numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
K = 84                                                   # 1m = 84px(두 배로 그려 줄인다)
hx = lambda c: tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else tuple(c)
mul = lambda c, k: tuple(max(0, min(255, int(v * k))) for v in hx(c))
mix = lambda a, b, t: tuple(int(x * (1 - t) + y * t) for x, y in zip(hx(a), hx(b)))
def mottle(im, seed, lo=4, hi=2.2, streak=3):            # 얼룩 + 잔 알갱이 + 빗물 자국(위아래·좌우가 이어진다)
    a = np.asarray(im, float); h, w = a.shape[:2]; r = np.random.default_rng(seed)
    def low(n, m, s): g = r.normal(0, 1, (n, m)); g = np.pad(g, ((0, 1), (0, 1)), mode='wrap'); return np.asarray(Image.fromarray(g.astype('f4')).resize((w, h), Image.BICUBIC)) * s
    return Image.fromarray(np.clip(a + (low(5, 5, lo) + low(1, max(6, w // 26), streak) + r.normal(0, hi, (h, w)))[:, :, None], 0, 255).astype('u1'))
class Pn:
    def __init__(s, w, h, c, seed=0): s.w, s.h, s.k = w, h, K * 2; s.im = Image.new('RGB', (round(w * s.k), round(h * s.k)), hx(c)); s.d = ImageDraw.Draw(s.im); s.q = random.Random(seed); s.c = hx(c); s.seed = seed
    def R(s, x0, y0, x1, y1, c): s.d.rectangle((x0 * s.k, y0 * s.k, x1 * s.k - 1, y1 * s.k - 1), fill=hx(c))      # y는 위에서 아래로
    def grooves(s, step, y0=0, y1=None, x0=0, x1=None, g=.022, dk=.66, lt=1.07):      # 가로 판넬 줄눈
        y = y0; x1 = s.w if x1 is None else x1
        while y < (s.h if y1 is None else y1) - .01: s.R(x0, y, x1, y + g, mul(s.c, dk)); s.R(x0, y + g, x1, y + g + .012, mul(s.c, lt)); y += step
    def vj(s, xs, c=None, g=.02): [s.R(x, 0, x + g, s.h, c or mul(s.c, .72)) for x in xs]
    def glass(s, x0, y0, x1, y1, tint, kind=None):       # 유리 한 장: 위는 하늘이 비치고 아래는 어둡다. kind: curtain/screen/dark/blind
        q, k = s.q, s.k; X0, Y0, X1, Y1 = [int(v * k) for v in (x0, y0, x1, y1)]
        if X1 - X0 < 3 or Y1 - Y0 < 3: return
        kind = kind or q.choices(['plain', 'curtain', 'dark', 'blind', 'screen'], [5, 2.2, 2, 1, 1.2])[0]; t = mix(tint, '#20302f' if kind == 'dark' else '#dfe9e6', q.uniform(.45, .6) if kind == 'dark' else q.uniform(0, .18)); H, W_ = Y1 - Y0, X1 - X0; v = np.linspace(1.2, .74, H)[:, None, None] * np.array(t, float)[None, None]; a = np.repeat(v, W_, 1); e = q.uniform(-.2, 1.1) * W_; sl = q.uniform(.25, .6); xx, yy = np.meshgrid(np.arange(W_), np.arange(H)); m = ((xx + yy * sl > e) & (xx + yy * sl < e + W_ * q.uniform(.25, .6))); a[m] *= 1.1
        if kind in ('curtain', 'blind'):
            c = np.array(hx(q.choice(['#d8d6cc', '#cfd5d0', '#dcd3c0', '#b9c4c2'])), float); hh = int(H * (1 if kind == 'curtain' else q.uniform(.3, .8))); ww = W_ if kind == 'blind' else int(W_ * q.uniform(.35, .9)); f = .9 + .1 * np.sin(np.arange(ww) / (k * .012)) if kind == 'curtain' else np.ones(ww); a[:hh, :ww] = a[:hh, :ww] * .42 + c * f[None, :, None] * .5
        if kind == 'screen': a = a * .55 + np.array((92, 98, 98)) * .45; a[::4] *= .93
        a[:max(2, int(H * .05))] *= .62; a[:, :max(2, int(k * .012))] *= .7; s.im.paste(Image.fromarray(np.clip(a, 0, 255).astype('u1')), (X0, Y0))
    def win(s, x0, y0, x1, y1, n=2, fr='#eceeec', tint='#4f8f88', f=.045, split=None, sill=True, kinds=None, rat=None):
        s.R(x0 - .05, y0 - .06, x1 + .05, y1 + .03, mul(s.c, .55)); s.R(x0 - .02, y0, x1 + .02, y1, fr); rat = rat or [1] * n; T = sum(rat); x = x0
        for i in range(n):
            e = x + (x1 - x0) * rat[i] / T
            for a, b in ([(y0, y1)] if not split else [(y0, split), (split, y1)]): s.R(x + .008, a + .008, e - .008, b - .008, mul(fr, .82)); s.glass(x + f, a + f, e - f, b - f, tint, kinds[i] if kinds else None)
            x = e
        if sill: s.R(x0 - .08, y1 + .02, x1 + .08, y1 + .09, mul(s.c, 1.1)); s.R(x0 - .08, y1 + .09, x1 + .08, y1 + .15, mul(s.c, .6))
    def rail(s, x0, x1, y0, y1, c='#dfe0dc', step=.11, w=.02, curl=False):
        x = x0 + step / 2
        while x < x1: s.R(x + .012, y0, x + w + .014, y1, mul(c, .5)); s.R(x, y0, x + w, y1, c); x += step
        for y, h in ((y0, .05), (y0 + .13, .03), (y1 - .04, .04)): s.R(x0, y + h, x1, y + h + .02, mul(c, .5)); s.R(x0, y, x1, y + h, c)
        [s.R(x, y0, x + .05, y1, c) for x in (x0, x1 - .05)]
        if curl:
            x = x0 + step
            while x < x1 - step: s.d.ellipse(((x - .03) * s.k, (y0 + .17) * s.k, (x + .05) * s.k, (y0 + .3) * s.k), outline=hx(c), width=3); x += step * 2
    def louv(s, x0, y0, x1, y1, c='#4b4a47', fr=None, step=.075):
        fr and s.R(x0 - .05, y0 - .05, x1 + .05, y1 + .05, fr); s.R(x0, y0, x1, y1, mul(c, .5)); y = y0 + .01
        while y < y1 - .03: s.R(x0, y, x1, y + .035, c); y += step
    def done(s, lo=3, hi=2, st=2.2): return mottle(s.im.resize((round(s.w * K), round(s.h * K)), Image.LANCZOS), s.seed, lo, hi, st)
def stack(fn, rows, cols=1):                             # 층마다 다른 그림을 쌓는다(맨 위 = 첫 줄)
    I = [[fn(j * 7 + i) for i in range(cols)] for j in range(rows)]; w, h = I[0][0].size; M = Image.new('RGB', (w * cols, h * rows)); [M.paste(I[j][i], (i * w, j * h)) for j in range(rows) for i in range(cols)]; return M
def speck(im, seed, amt=9, cols=None):                   # 화강석 알갱이
    a = np.asarray(im, float); r = np.random.default_rng(seed); g = r.normal(0, 1, a.shape[:2]); g = gaussian_filter(g, .7, mode='wrap'); return Image.fromarray(np.clip(a + (g * amt * 1.7)[:, :, None], 0, 255).astype('u1'))
def stone(w, h, bw, bh, cols, joint, seed, off=True, g=.012, amt=5, k=K):       # 돌판 붙임
    q = random.Random(seed); im = Image.new('RGB', (round(w * k), round(h * k)), hx(joint)); d = ImageDraw.Draw(im); nx, ny = round(w / bw), round(h / bh)
    for j in range(ny):
        for i in range(-1, nx + 1):
            o = (j % 2) * .5 if off else 0; c = mul(q.choice(cols), q.uniform(.985, 1.015)); x0, x1 = (i + o) * w / nx, (i + 1 + o) * w / nx
            if i == -1: q2 = c
            if i == nx and off: continue
            d.rectangle((x0 * k + g * k, j * h / ny * k + g * k, x1 * k - g * k, (j + 1) * h / ny * k - g * k), fill=c)
    if off:                                              # 좌우 이음
        for j in range(1, ny, 2): c = mul(q.choice(cols), 1); [d.rectangle((a * k + (g * k if a >= 0 else 0), j * h / ny * k + g * k, b * k - g * k, (j + 1) * h / ny * k - g * k), fill=c) for a, b in ((-w / nx / 2, w / nx / 2), (w - w / nx / 2, w + w / nx / 2))]
    return mottle(speck(im, seed, amt), seed + 1, 3, 1, 2)
def brick(w, h, cols, joint, seed, bw=.23, bh=.075, bands=None):      # 벽돌(실제 크기). bands: 밝은 벽돌 줄
    q = random.Random(seed); k = K * 1.15; im = Image.new('RGB', (round(w * k), round(h * k)), hx(joint)); d = ImageDraw.Draw(im); nx, ny = round(w / bw), round(h / bh)
    for j in range(ny):
        row = [mul(q.choice(bands if bands and j % 10 == 4 else cols), q.uniform(.88, 1.1)) for _ in range(nx)]; o = (j % 2) * .5
        for i in range(-1, nx): d.rectangle(((i + o) * w / nx * k + 1, j * h / ny * k + 1, (i + 1 + o) * w / nx * k - 1, (j + 1) * h / ny * k - 1), fill=row[i % nx])
    return mottle(im, seed, 4, 4, 2)
TERRA = ['#a77866', '#a17262', '#ad7e6c', '#9c6d5d']; MIXB = ['#8f5b46', '#7a4939', '#a46f54', '#5d3a30', '#c29a74', '#b5865f', '#8a5240', '#6b4336']
# ════ 서울숲푸르지오 ════ 한 장 = 2칸 × 4층(칸 폭 4.1, 층 2.9)
def prugio(two):
    T = {}; CW, FH = 4.1, 2.9; G1 = '#4f9a90'; seed = [0]
    def sheet(fn, c, base=None, rows=4):
        M = None
        for j in range(rows):
            for i in range(2):
                seed[0] += 1; p = Pn(CW, FH, c, seed[0] * 13 + j * 5 + i)
                if base is not None: t = base; W_, H_ = p.im.size; x0, y0 = int(i * CW * K) % t.width, int(j * FH * K) % t.height; tt = Image.new('RGB', (W_ // 2, H_ // 2)); [tt.paste(t, (a * t.width - x0, b * t.height - y0)) for a in (0, 1, 2) for b in (0, 1, 2)]; p.im.paste(tt.resize((W_, H_)), (0, 0)); p.d = ImageDraw.Draw(p.im)
                fn(p, i, j); im = p.done(*((3, 2, 2.2) if base is None else (0, 0, 0))); M = M or Image.new('RGB', (im.width * 2, im.height * rows)); M.paste(im, (i * im.width, j * im.height))
        return M
    if not two:
        C = '#d9d4c9'; BK = '#d8d4ca'; tg = stone(CW * 2, FH * 2, 1.37, .725, TERRA, '#6d4a3e', 3, False, .01, 7); tb = brick(CW, FH, MIXB, '#a08a78', 5)
        def liv(p, i, j): p.R(0, FH - .32, CW, FH, mul(p.c, 1.02)) if p.c == hx(C) else None; p.R(0, FH - .05, CW, FH, mul(p.c, .7)); p.win(.16, .14, CW - .16, FH - .34, 4, '#dfe3df', G1, .04, None, False, ['screen', None, None, 'screen'] if p.q.random() < .6 else None, [.85, 1.15, 1.15, .85]); p.rail(.14, CW - .14, FH - 1.5, FH - .33, '#d9dbd7', .115, .022, True)
        def bed(p, i, j):
            p.R(0, FH - .05, CW, FH, mul(p.c, .7)); p.win(.2, .16, 3.05, FH - .36, 3, '#dfe3df', G1, .04, None, False, None, [.8, 1.2, .8]); p.rail(.18, 3.07, FH - 1.45, FH - .35, '#d9dbd7', .115, .022, True); p.louv(3.3, .2, 3.95, FH - .45, '#57534d', '#cfcac0')
        def back(p, i, j):
            p.grooves(.725) if p.c == hx(BK) else None
            if i == 0: p.win(.9, .78, 3.05, 2.05, 2, '#eceeea', G1); p.R(3.5, .4, 3.56, FH, mul(p.c, .93)); p.R(3.3, 1.5, 3.42, 1.58, '#8d8a84')
            else: p.win(.75, .78, 2.7, 2.05, 2, '#eceeea', G1); p.win(3.15, 1.25, 3.85, 1.62, 2, '#eceeea', G1, .03)
        def stair(p, i, j): p.grooves(.725) if p.c == hx(BK) else None; p.win(1.25, 1.1, 2.85, 2.1, 2, '#eceeea', G1); p.R(1.25, 2.16, 2.85, 2.5, mul(p.c, .93))
        for n, f, c in (('liv', liv, C), ('bed', bed, C), ('back', back, BK), ('stair', stair, BK)):
            b_ = tg
            if n in ('back', 'stair'): b_ = tb
            T[n] = sheet(f, c); T[n + 'b'] = sheet(f, '#a17262' if n in ('liv', 'bed') else '#8a6352', b_, 2).resize((int(CW * 2 * K), int(FH * 4 * K))) if 0 else sheet(f, '#a17262', b_, 4)
        # 옆벽: 1장 = 11m × 4층. 오른쪽에 층마다 네모 틀 안 물결 홈
        W_, H_ = 11, FH * 4; p = Pn(W_, H_, '#d4cfc4', 77); p.grooves(.725, 0, None, 0, None, .03, .7)
        for j in range(4):
            p.R(0, j * FH, W_, j * FH + .05, mul(p.c, .55)); x0, x1, y0, y1 = 8.1, 10.4, j * FH + .14, (j + 1) * FH - .12; p.R(x0, y0, x1, y1, mul(p.c, .98)); q = random.Random(j)
            for t in range(7):
                a = x0 - .2 + t * .42; L = [((a + u * 1.0 + .22 * np.sin(u * 5 + t * .5 + j)) * p.k, (y1 - u * (y1 - y0)) * p.k) for u in np.linspace(0, 1, 22)]; L = [(min(max(x, x0 * p.k), x1 * p.k), y) for x, y in L]; p.d.line([(x + 7, y + 5) for x, y in L], fill=mul(p.c, .62), width=10); p.d.line(L, fill=mul(p.c, 1.09), width=9)
            for a, b, c, d in ((x0, y0, x1, y0 + .05), (x0, y1 - .05, x1, y1), (x0, y0, x0 + .05, y1), (x1 - .05, y0, x1, y1)): p.R(a, b, c, d, mul(p.c, .72))
        T['side'] = p.done().resize((1024, 1080), Image.LANCZOS); q_ = Pn(W_, H_, '#d4cfc4', 78); q_.grooves(.725, 0, None, 0, None, .03, .7); [q_.R(0, j * FH, W_, j * FH + .05, mul(q_.c, .55)) for j in range(4)]; T['sidep'] = q_.done().resize((700, 740), Image.LANCZOS)
        T['sideb'] = brick(8, 8, MIXB, '#a08a78', 9, bands=['#c8a27c', '#bf9872', '#d0ad88']).resize((1400, 1400), Image.LANCZOS) if 0 else brick(4, 4, MIXB, '#a08a78', 9, bands=['#c8a27c', '#bf9872', '#d0ad88']); T['terra'] = stone(4.2, 3.2, 1.4, .8, TERRA, '#6d4a3e', 4, True, .008, 8)
        p = Pn(4.1, 2.9, '#9c6d5d', 60); t = T['terra'].resize((int(4.2 * p.k), int(3.2 * p.k))).crop((0, 0, *p.im.size)); p.im.paste(t, (0, 0)); p.d = ImageDraw.Draw(p.im); p.R(.45, .95, 3.65, 2.9, '#1c1b1b'); p.R(.45, .95, 3.65, 1.15, '#3f6a55'); p.R(.5, 1.5, 3.6, 2.0, '#262524'); p.R(.9, 2.15, 2.6, 2.75, '#34383b'); p.R(1.15, 1.9, 2.3, 2.2, '#2a2f33'); p.R(1.0, 2.35, 1.2, 2.43, '#7d3a34'); T['pilo'] = p.done(0, 1, 0)
    else:
        C = '#e9e9e5'; G2 = '#4d8f8b'; gs = stone(CW * 2, FH * 2, 1.03, .58, ['#a2a1a0', '#9b9a9a', '#a8a7a5', '#949394'], '#77777a', 3, False, .01, 6)
        def liv(p, i, j): p.win(.3, .32, CW - .3, FH - .5, 4, '#f1f3f0', G2, .04, FH - 1.35, True, None, [.8, 1.2, 1.2, .8]); p.R(0, FH - .05, CW, FH, mul(p.c, .78))
        def bed(p, i, j): p.win(.55, .3, 1.75, FH - .45, 2, '#f1f3f0', G2, .04, FH - 1.2); p.win(2.35, .75, 3.6, 1.95, 2, '#f1f3f0', G2); p.R(0, FH - .05, CW, FH, mul(p.c, .8))
        def back(p, i, j): p.win(.6, .85, 1.5, 1.9, 2, '#f1f3f0', G2); p.win(1.95, .85, 2.75, 1.9, 2, '#f1f3f0', G2); p.R(0, 0, CW, .03, mul(p.c, .84)); p.louv(3.2, 1.1, 3.75, 1.9, '#b9bab6') if i else None
        def stair(p, i, j): p.win(1.3, .9, 2.8, 2.1, 2, '#f1f3f0', G2); p.R(0, 0, CW, .03, mul(p.c, .84))
        for n, f in (('liv', liv), ('bed', bed), ('back', back), ('stair', stair)): T[n] = sheet(f, C); T[n + 'b'] = sheet(f, '#9c9b9b', gs)
        p = Pn(11, FH * 4, '#e6e6e2', 90); p.grooves(.97, 0, None, 0, None, .014, .86, 1.02); [p.R(0, j * FH, 11, j * FH + .03, mul(p.c, .8)) for j in range(4)]; T['side'] = p.done(3, 2, 3).resize((900, 950), Image.LANCZOS)
        p = Pn(11, FH * 4, '#c2c5c4', 91); q = random.Random(7); [p.R(0, y, 11, y + .012, mul(p.c, .85)) for y in np.arange(0, FH * 4, .97)]      # 중간: 세로 조각 무늬(회색·흰색·옅은 녹회색)
        for i in range(16):
            y = -q.uniform(0, 2)
            while y < FH * 4: h = q.uniform(.9, 2.1); c = q.choice(['#eceeec', '#dfe3e1', '#a8b0ae', '#8f9a98', '#c2c5c4', '#c2c5c4']); p.R(i * 11 / 16 + .12, y, (i + 1) * 11 / 16 - .12, y + h, c); y += h + q.uniform(.15, .6)
        T['sidem'] = p.done().resize((900, 950), Image.LANCZOS)
        im = stone(8, 8, 1.0, .5, ['#a2a1a0', '#9b9a9a', '#a8a7a5', '#949394'], '#77777a', 5, False, .01, 6, 128); d = ImageDraw.Draw(im); q = random.Random(3)
        for _ in range(46): x, y, h = q.uniform(0, 7.8), q.uniform(0, 6.6), q.uniform(.7, 1.3); d.rectangle((x * 128, y * 128, (x + .11) * 128, (y + h) * 128), fill=hx('#d7d8d6')); d.rectangle(((x + .11) * 128, y * 128, (x + .14) * 128, (y + h) * 128), fill=hx('#6f7072'))
        T['sidebd'] = im; T['sideb'] = stone(8, 8, 1.0, .5, ['#a2a1a0', '#9b9a9a', '#a8a7a5', '#949394'], '#77777a', 6, False, .01, 6)
    return T
# ════ 힐스테이트 ════ 이름 → (그림, [폭, 높이]). 세 층(8.55m)이 한 장
def hill(F=2.85):
    T = {}; W, GL, GM, NV, DG, TP = '#e8e9eb', '#b9b9b5', '#8f9397', '#2f3358', '#66696f', '#918d86'; G = '#4f8f94'; B = '#7f9fa3'; sd = [200]
    SG = ['#a8a3a0', '#a5a09d', '#aca7a4', '#a19c99']; SGD = ['#77777b', '#717175', '#7d7d81', '#6b6b70']
    def sh(nm, w, c, fn, rows=3, base=None, g=.57, dk=.74, size=None):
        t = base and stone(round(w / 1.2 + .3) * 1.2 if 0 else w, F, w / max(1, round(w / 1.2)), F / 5, base, mul(base[0], .66), sd[0], False, .009, 4)
        def one(j): sd[0] += 1; p = Pn(w, F, c, sd[0]); (p.im.paste(t.resize(p.im.size), (0, 0)), setattr(p, 'd', ImageDraw.Draw(p.im))) if t else p.grooves(g, 0, None, 0, None, .018, dk); fn(p); return p.done(*((1, 1.2, 1) if c == NV else (2.2, 2, 2) if not t else (1, 1, 1)))
        im = stack(one, rows); T[nm] = (im if not size else im.resize(size, Image.LANCZOS)), [w, F * rows]
    nil = lambda p: None; fr = '#eef0f0'
    def A(p): p.win(.35, .55, 2.0, 2.25, 2, fr, G); p.rail(.33, 2.02, 1.5, 2.27, '#c9ccce', .11, .018); p.win(2.45, .42, 5.7, 2.35, 4, fr, G, .04, 1.45, True, None, [.9, 1.1, 1.1, .9]); p.rail(2.43, 5.72, 1.5, 2.37, '#c9ccce', .11, .018)
    def Bb(p): p.win(.35, .62, 1.95, 2.0, 2, fr, G); p.rail(.33, 1.97, 1.45, 2.03, '#c9ccce', .11, .018); p.R(2.25, .1, 3.3, F - .1, '#62656a'); p.win(2.35, .62, 3.2, 1.75, 1, fr, G, .04, None, False)
    def Cc(p): p.win(.55, .72, 1.35, 1.95, 2, fr, G); p.win(1.75, .72, 2.35, 1.35, 1, fr, G, .035); p.R(1.5, 2.2, 1.58, 2.28, '#85888b')
    def Cg(p): p.win(.5, .72, 2.1, 1.95, 2, fr, G); p.R(2.35, 2.2, 2.43, 2.28, '#85888b')
    def Lv(p): p.win(.35, .72, 1.5, 1.95, 2, fr, G); p.louv(1.8, .75, 2.75, 1.95, '#c9ccce', '#f0f1f1')
    def Nn(p): p.win(.85, .72, 1.5, 1.85, 2, fr, G); p.R(2.0, 1.5, 2.06, 1.56, '#9fa2b8')
    def Kk(p): p.R(1.0, .35, 2.2, 2.35, '#3f4a52'); [p.glass(1.04 + i * .29, .4 + j * .48, 1.3 + i * .29, .84 + j * .48, '#7fa0b4', 'plain') for i in range(4) for j in range(4)]
    def Rb(p): p.R(0, .62, p.w, 1.95, mul(p.c, .58)); n = 4; [p.glass(i * p.w / n + .04, .68, (i + 1) * p.w / n - .04, 1.9, B, p.q.choice(['plain', 'plain', 'dark', 'blind', 'curtain'])) for i in range(n)]; [p.R(i * p.w / n - .03, .62, i * p.w / n + .03, 1.95, '#c3c6c7') for i in range(n + 1)]; [p.R(0, y, p.w, y + .05, '#c3c6c7') for y in (.62, 1.92)]; p.R(0, 1.97, p.w, 2.05, mul(p.c, 1.1))
    for s, (c1, c2) in dict(W=(W, W), G=(GL, GL)).items(): pass
    sh('hsA', 6, W, A); sh('hsB', 3.5, GL, Bb); sh('hsC', 2.9, W, Cc); sh('hsCg', 2.9, GM, Cg); sh('hsL', 3.1, W, Lv); sh('hsN', 2.4, NV, Nn, 3, None, .43, .62); sh('hsNp', 2.4, NV, nil, 1, None, .43, .62); sh('hsW', 3, W, nil, 1, None, .57, .8); sh('hsG', 3, GM, nil, 1, None, .57, .8); sh('hsK', 3.2, DG, Kk, 3, None, .57, .78); sh('hsD', 3, DG, nil, 1, None, .57, .78); sh('hsT', 3, TP, nil, 1, None, .57, .8); sh('hsCt', 2.9, TP, Cg)
    sh('hsR', 6, W, Rb); sh('hsRt', 6, TP, Rb); sh('hsRn', 6, NV, Rb, 3, None, .43, .62)
    sh('hsAb', 6, SG[0], A, 3, SG); sh('hsBb', 3.5, SG[1], Bb, 3, SG); sh('hsCb', 2.9, SG[0], Cc, 3, SG); sh('hsS', 3, SG[0], nil, 1, SG); sh('hsSd', 3, SGD[0], nil, 1, SGD); sh('hsKb', 3.2, SGD[0], Kk, 3, SGD)
    def Pb(p): [p.win(x, .9, x + .42, 1.9, 1, fr, G, .04) for x in (.7, 1.6, 2.5)]; p.win(3.9, .8, 4.9, 1.9, 2, fr, G)
    def Dk(p): p.R(0, 0, p.w, .32, '#26282a'); [p.glass(i * .8 + .05, .36, (i + 1) * .8 - .03, F - .04, '#4d5f63', p.q.choice(['dark', 'dark', 'plain', 'screen'])) for i in range(4)]
    sh('hsPb', 6, '#a3a3a6', Pb, 3, ['#a4a3a6', '#a1a0a3', '#a7a6a9', '#9e9da0']); sh('hsP', 3, '#a3a3a6', nil, 1, ['#a4a3a6', '#a1a0a3', '#a7a6a9', '#9e9da0']); sh('w_dark', 3.2, '#17191b', Dk)
    PG = ['#b3b2b4', '#b0afb1', '#b6b5b7', '#adacae']; T['gwall'] = stone(7.2, 4.8, 1.2, .6, PG, '#7e7d80', 70, True, .008, 5), [7.2, 4.8]; T['gwalld'] = stone(4.8, 3.6, 1.2, .9, ['#4c4d50', '#525356', '#47484b'], '#2e2f31', 71, False, .007, 13), [4.8, 3.6]
    im = Pn(8, 4, '#8fc2bd', 72); [im.glass(i + .03, j * 1.333 + .03, i + .97, j * 1.333 + 1.3, '#63ada8', 'plain') for i in range(8) for j in range(3)]; T['gglass'] = im.done(1, 1, 1), [8, 4]
    im = Pn(8, 4, '#22384a', 73); [im.glass(i + .02, j * 2 + .03, i + .98, j * 2 + 1.97, '#2f6f98', im.q.choice(['plain'] * 7 + ['dark'])) for i in range(8) for j in range(2)]; T['bglass'] = im.done(1, 1, 1), [8, 4]
    im = Pn(4, 4, '#54605f', 74); [im.glass(i * .5 + .02, j * .5 + .02, i * .5 + .48, j * .5 + .48, '#6f8f8d', im.q.choice(['plain', 'dark', 'plain'])) for i in range(8) for j in range(8)]; T['cglass'] = im.done(1, 1, 1), [4, 4]
    im = Pn(8, 8, '#69686a', 75); x = 0
    while x < 8: im.R(x, 0, x + .17, 8, '#33363c'); x += im.q.choice([.5, .62, .75])
    [im.R(0, y, 8, y + .02, '#4a494b') for y in range(0, 8, 1)]; T['dstrip'] = speck(im.done(5, 2, 3), 8, 6), [8, 8]
    im = Pn(6, 6, '#e9eae8', 76); [im.R(x, 0, x + .03, 6, '#c9cbca') for x in np.arange(0, 6, .5)]; T['mwall'] = im.done(2, 1, 4), [6, 6]
    # 상가: 1층 가게 앞(5.6 × 3.8), 2층 난간 창(5.6 × 3)
    for i, (fr_, c, lit) in enumerate([('#2b2d2f', '#39423f', '#d9c79a'), ('#c9ccce', '#55676a', '#e2dac6'), ('#3a322b', '#4a4238', '#d8b98a'), ('#1f2123', '#3a4648', '#cfd6d2'), ('#8d8f90', '#4e5c60', '#efe3c4')]):
        p = Pn(5.6, 3.8, '#1d1f21', 300 + i); q = p.q; p.R(0, 0, 5.6, .55, mul(fr_, .9)); n = 5; dr = q.choice([1, 3])
        for j in range(n):
            a, b = j * 5.6 / n + .05, (j + 1) * 5.6 / n - .05; p.R(a - .05, .5, b + .05, 3.8, fr_); p.glass(a, .6, b, 3.68, mix(c, lit, .28), 'plain')
            X0, X1, Y0, Y1 = [int(v * p.k) for v in (a, b, .6, 3.68)]; ar = np.asarray(p.im.crop((X0, Y0, X1, Y1)), float); yy = np.linspace(0, 1, ar.shape[0])[:, None, None]; gl = np.exp(-((yy - .22) / .2) ** 2) * .5; ar = ar * (1 - gl) + np.array(hx(lit)) * gl; p.im.paste(Image.fromarray(np.clip(ar, 0, 255).astype('u1')), (X0, Y0))
            for _ in range(4): w_, h_ = q.uniform(.12, .4), q.uniform(.3, 1.1); x = q.uniform(a, b - w_); p.R(x, 3.66 - h_, x + w_, 3.66, mix(c, q.choice(['#a88a62', '#6d7f84', '#b9b3a6', '#54493d']), .45))
            if j == dr: p.R(a + .02, 2.2, a + .07, 2.9, '#d8dadb'); p.R(a, 1.25, b, 1.31, fr_)
            p.R(a, .6, b, .68, mul(fr_, .5))
        T[f'sf{i}'] = p.done(0, 1.5, 0), [5.6, 3.8]
    p = Pn(5.6, 3, '#2c3033', 320); [p.glass(i * .93 + .05, .12, (i + 1) * .93 - .02, 2.9, '#5f7f82') for i in range(6)]; [p.R(i * .93 - .02, 0, i * .93 + .05, 3, '#c6c9ca') for i in range(7)]; [p.R(0, y, 5.6, y + .06, '#c6c9ca') for y in (.06, .85, 2.9)]; T['w_up'] = p.done(0, 1, 0), [5.6, 3]; [T.__setitem__(a_, T[b_]) for a_, b_ in (('sf_grey', 'sf4'), ('sf_blk', 'sf3'), ('sf_wh', 'sf1'), ('sf_wood', 'sf2'), ('sf_blu', 'sf1'), ('sf_red', 'sf0'))]
    # 둘레 건물
    p = Pn(6, 6, '#c67a45', 330); [p.R(x, 0, x + .03, 6, '#8d5530') for x in np.arange(0, 6, 1.0)]; [p.R(0, y, 6, y + .03, '#8d5530') for y in np.arange(0, 6, .75)]; T['orng'] = speck(p.done(7, 2, 5), 3, 4), [6, 6]
    T['brkg'] = brick(4, 4, ['#a08478', '#94796e', '#ab9085', '#86695f', '#b59c90'], '#aaa29a', 331), [4, 4]; T['brkb'] = brick(4, 4, ['#8b7767', '#7d6a5b', '#98846f', '#6f5d50'], '#5f574f', 332), [4, 4]; T['bgst'] = stone(4.8, 4.8, 1.2, .8, ['#d3c6ae', '#d9ccb5', '#ccbfa7'], '#a3977f', 333, True, .01, 4), [4.8, 4.8]
    T['wgran'] = stone(6, 4.8, 1.2, .8, ['#dedddb', '#d7d6d4', '#e3e2e0'], '#a9a8a6', 334, True, .009, 5), [6, 4.8]
    for n_, c, tint in (('nbwin', '#dcdcda', '#4f8088'), ('nbgry', '#9a9a9c', '#52777d'), ('nbbei', '#cfc0a4', '#4d6a70')):
        def nw(p, tint=tint): p.R(0, 0, p.w, .02, mul(p.c, .75)); p.win(.75, .85, 2.45, 2.15, 2, '#4a4d50' if n_ != 'nbgry' else '#e6e8e8', tint)
        sh(n_, 3.2, c, nw, 3, None, 1.4, .85)
    def bw(p): p.win(.9, .8, 2.5, 2.1, 1, '#3d3530', '#56676c', .09)
    b_ = T['brkg'][0]; sd[0] += 1; P_ = []
    for j in range(3): p = Pn(3.2, F, '#8f685d', 400 + j); t = b_.crop((0, 0, int(3.2 * b_.width / 4), int(F * b_.height / 4))).resize(p.im.size); p.im.paste(t, (0, 0)); p.d = ImageDraw.Draw(p.im); bw(p); P_.append(p.done(0, 0, 0))
    M = Image.new('RGB', (P_[0].width, P_[0].height * 3)); [M.paste(v, (0, j * v.height)) for j, v in enumerate(P_)]; T['nbbrk'] = M, [3.2, F * 3]; T['w_red'] = T['nbbrk']; T['redb'] = T['brkg']
    return T
if __name__ == '__main__':
    import sys
    for nm, T in (('p', prugio(0)), ('d', prugio(1)), ('h', {k: v[0] for k, v in hill().items()})):
        P = Image.new('RGB', (2100, 1700), (50, 50, 50)); x = y = 0
        for k, im in T.items():
            im = im.copy(); im.thumbnail((340, 410)) if nm != 'h' else im.thumbnail((225, 260)); P.paste(im, (x, y)); ImageDraw.Draw(P).text((x + 4, y + 4), k, fill='red'); x += 345 if nm != 'h' else 230
            if x > 1900: x = 0; y += 415 if nm != 'h' else 270
        P.save(f'/home/claude/w/fac_{nm}.jpg', quality=88)

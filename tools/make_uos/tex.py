# 무늬. 모두 그려서 만든 것이고 지도·로드뷰 그림은 쓰지 않았다
from kit import *
R_ = RND; ci = lambda c, k: tuple(int(min(255, max(0, v * k))) for v in rgb(c))
def brick(base, mortar, var=.16, n=512, rows=36, cols=12, dark=.06):       # 2.7 m × 2.7 m
    im = Image.new('RGB', (n, n), mortar); d = ImageDraw.Draw(im); h, w = n / rows, n / cols
    for j in range(rows):
        for i in range(-1, cols + 1): x = i * w + (w / 2 if j % 2 else 0); k = R_.uniform(1 - var, 1 + var) * (.62 if R_.random() < dark else 1); d.rectangle((x + 1, j * h + 1, x + w - 1.6, (j + 1) * h - 1.2), fill=ci(base, k))
    return grain(im, 3)
def panel(c, j, nx, ny, n=512, var=.03, lw=2, off=False):
    im = Image.new('RGB', (n, n), c); d = ImageDraw.Draw(im); w, h = n / nx, n / ny
    for b in range(ny):
        for a in range(-1, nx + 1): x = a * w + (w / 2 if off and b % 2 else 0); d.rectangle((x, b * h, x + w, (b + 1) * h), fill=ci(c, R_.uniform(1 - var, 1 + var)), outline=j, width=lw)
    return grain(im, 2)
def win(fr, glass, cols, n=256, h=224, split=None, curtain=.5, lw=10):      # 창 하나. cols 칸, split = 가로 살 자리(0~1)
    im = Image.new('RGB', (n, h), fr); d = ImageDraw.Draw(im); w = (n - lw) / cols; ys = [0] + ([split] if split else []) + [1]
    for i in range(cols):
        for a, b in zip(ys, ys[1:]):
            x0, x1, y0, y1 = i * w + lw, (i + 1) * w, a * (h - lw) + lw, b * (h - lw)
            for y in range(int(y0), int(y1)): t = y / h; d.line((x0, y, x1, y), fill=ci(glass, 1.12 - .3 * t))
            if R_.random() < curtain: d.rectangle((x0, y0, x1, y0 + (y1 - y0) * R_.uniform(.2, .6)), fill=ci('#d9dcd6', R_.uniform(.8, .98)))
            d.polygon([(x0, y1), (x0 + (x1 - x0) * .5, y0), (x0 + (x1 - x0) * .7, y0), (x0 + (x1 - x0) * .2, y1)], fill=ci(glass, 1.1))
    return grain(im.filter(ImageFilter.GaussianBlur(.5)), 2)
def curt(line, cells, nx, ny, n=512, lw=5, sp=None, spc=None):               # 유리 벽. sp = 띠(층 사이 판)가 되는 줄
    im = Image.new('RGB', (n, n), line); d = ImageDraw.Draw(im); w, h = n / nx, n / ny
    for j in range(ny):
        for i in range(nx): c = ci(str(R_.choice(cells)), R_.uniform(.93, 1.07)) if not (sp and j % sp == sp - 1) else ci(spc, R_.uniform(.97, 1.03)); d.rectangle((i * w + lw / 2, j * h + lw / 2, (i + 1) * w - lw / 2, (j + 1) * h - lw / 2), fill=c)
    return grain(im, 2)
def std():
    b = dict(rough=.9)
    tx('brickO', brick('#b87352', '#a3836e'), (2.7, 2.7), 82, **b); tx('brickR', brick('#ab6049', '#9a7160', .1), (2.7, 2.7), 82, **b); tx('brickB', brick('#94604f', '#ab978a', .18), (2.7, 2.7), 82, **b); tx('brickD', brick('#6e4a3c', '#8f8276', .26, dark=.16), (2.7, 2.7), 82, **b)
    im = Image.new('RGB', (512, 512), '#a55f4a'); d = ImageDraw.Draw(im)                          # 배봉관 세로 골 타일
    for x in range(0, 512, 16): d.rectangle((x, 0, x + 4, 512), fill='#8a4c3a'); d.rectangle((x + 9, 0, x + 12, 512), fill='#b8705a')
    [d.line((0, y, 512, y), fill='#7c4535', width=3) for y in range(0, 512, 64)]; tx('tileR', grain(im, 4), (2.4, 2.4), 82, rough=.7)
    tx('stone', panel('#d9d6cd', '#b9b5aa', 4, 8), (4.8, 4.8), 84, rough=.8); tx('stoneG', panel('#c9ccca', '#a5a9a7', 4, 6, off=True), (4.8, 4.8), 84, rough=.75); tx('panelW', panel('#eef0f0', '#c6caca', 4, 4, var=.012), (6, 6), 84, rough=.5, metal=.08); tx('panelB', panel('#c3ccd3', '#9aa5ad', 4, 5, var=.02), (6, 6), 84, rough=.45, metal=.2)
    tx('beige', panel('#cdbfa6', '#a8987e', 2, 4, var=.02), (4.4, 3.4), 84, rough=.85); tx('cream', noise('#e9e6da', 4, 256, 1, .3), (6, 6), 80, rough=.9); tx('white', noise('#f1f1ec', 3, 256, 1, .2), (6, 6), 80, rough=.85); tx('zinc', panel('#55595c', '#3e4245', 4, 2, var=.05), (4, 4), 84, rough=.5, metal=.25)
    im = panel('#a9a8a2', '#8e8d87', 3, 3, var=.05, lw=2); d = ImageDraw.Draw(im); [d.ellipse((x - 4, y - 4, x + 4, y + 4), fill='#6f6e69') for x in range(42, 512, 85) for y in range(42, 512, 85)]; tx('conc', grain(im.filter(ImageFilter.GaussianBlur(.7)), 5), (5.4, 5.4), 82, rough=.9)
    im = noise('#a39f96', 7, 512, 1, .5); d = ImageDraw.Draw(im); [d.line((0, y, 512, y), fill='#8b877f', width=2) for y in range(0, 512, 20)]; tx('form', grain(im, 5), (3.2, 3.2), 82, rough=.95)   # 송판 무늬 콘크리트
    im = Image.new('RGB', (512, 512), '#6b4231'); d = ImageDraw.Draw(im); [d.rectangle((x + 1, 0, x + 30, 512), fill=ci('#764936', R_.uniform(.75, 1.2))) for x in range(0, 512, 32)]; tx('wood', grain(im.filter(ImageFilter.GaussianBlur(.6)), 7), (2.4, 3), 82, rough=.85)
    im = Image.new('RGB', (512, 512), '#8d877b'); d = ImageDraw.Draw(im)                          # 거친 돌 옹벽
    for j in range(16):
        for i in range(-1, 9): x = i * 64 + (j % 2) * 32; d.rectangle((x + 2, j * 32 + 2, x + 62, j * 32 + 30), fill=ci('#aea795', R_.uniform(.8, 1.14)))
    tx('rock', grain(im.filter(ImageFilter.GaussianBlur(1.2)), 9), (3.2, 3.2), 82, rough=1)
    tx('slate', panel('#7d868c', '#68717a', 8, 16, var=.07, off=True), (4, 4), 82, rough=.8); tx('copper', panel('#a9bda6', '#8ba18c', 8, 1, var=.05, lw=4), (6, 6), 84, rough=.7); tx('browna', panel('#5c4a44', '#4a3b36', 3, 6, var=.05), (6, 6), 84, rough=.6, metal=.1)
    tx('wT', win('#5d6a6e', '#7fb0ad', 3), rough=.25, glow=.07); tx('wD', win('#3b4044', '#5f7682', 2), rough=.22, glow=.06); tx('wB', win('#dfe3e4', '#8fabc4', 2, split=.72), rough=.22, glow=.08); tx('wK', win('#24282b', '#6c7f86', 3, split=.3), rough=.22, glow=.06); tx('wS', win('#2f3436', '#57717a', 1, 96, 96, curtain=.2, lw=6), rough=.25, glow=.05)
    tx('curT', curt('#cfd8d8', ['#7fa9ad', '#8ab4b6', '#749da3', '#95bcbc'], 6, 8, sp=4, spc='#a9c4c3'), (9, 7.2), 84, rough=.2, glow=.08); tx('curB', curt('#3d4a55', ['#4f7f95', '#5b8ca0', '#467489', '#6797a8'], 6, 8, sp=4, spc='#34424c'), (9, 7.2), 84, rough=.2, glow=.07); tx('curD', curt('#596063', ['#3f5058', '#4a5c64', '#38474f'], 5, 4, lw=7), (7.5, 4), 84, rough=.2, glow=.05); tx('curW', curt('#f0f3f3', ['#a8c6cb', '#b7d1d4', '#98bac1'], 6, 6, lw=7), (9, 9), 84, rough=.2, glow=.1)
    im = Image.new('RGB', (512, 256), '#3e4446'); d = ImageDraw.Draw(im)                          # 1층 유리문·로비
    for i in range(4): x = i * 128; d.rectangle((x + 5, 42, x + 123, 250), fill=['#8d9a98', '#a7aa9f', '#7f8e90', '#99a19c'][i]); d.rectangle((x + 5, 6, x + 123, 36), fill='#6f8288'); d.rectangle((x + 20, 150, x + 60, 250), fill='#6b6a62'); d.line((x + 64, 42, x + 64, 250), fill='#3e4446', width=4)
    tx('lobby', grain(im.filter(ImageFilter.GaussianBlur(1)), 3), (8, 4), 84, rough=.25, glow=.14)
    im = Image.new('RGB', (64, 256), '#8f9698'); d = ImageDraw.Draw(im); [d.rectangle((0, y, 64, y + 9), fill='#c4c9ca') for y in range(0, 256, 16)]; tx('louv', im, (1, 3), 84, rough=.6, metal=.2)
    tx('roofC', noise('#c9c9c3', 7, 256, 1, .5), (14, 14), 78, rough=1); tx('roofG', noise('#5d9a80', 6, 256, 1, .4), (14, 14), 78, rough=.95); tx('groof', noise('#7b8a4b', 15, 256, 1, .4), (8, 8), 80, rough=1); tx('deck', grain(Image.fromarray(np.uint8(np.clip(np.repeat(np.repeat(RND.normal(1, .09, (16, 1, 1)), 16, 0), 256, 1) * rgb('#8d6a50') * np.where((np.arange(256) % 16 < 1)[:, None, None], .55, 1), 0, 255))), 5), (2.4, 2.4), 82, rough=.9)
    im = Image.new('RGB', (256, 256), '#c7cdd1'); d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4): d.rectangle((i * 64 + 2, j * 64 + 2, i * 64 + 61, j * 64 + 61), fill='#26324a'); d.line((i * 64 + 31, j * 64, i * 64 + 31, j * 64 + 63), fill='#3b4a66')
    tx('solar', im, (4, 6.4), 84, rough=.3)
def ground():
    g = dict(rough=.97)
    tx('asph', noise('#5f6163', 8, 256, big=.15), (7, 7), 78, **g); tx('grass', noise('#7c9650', 14, 256, .8, .35), (11, 11), 78, **g); tx('woodl', noise('#6b7342', 17, 256, 1, .55), (11, 11), 78, **g); tx('soil', noise('#a8906c', 10, 256, 1, .3), (8, 8), 78, **g)
    tx('pvL', pavers(['#cfcbc1', '#d6d2c8', '#c7c3b9'], '#aeaa9f', 8, 8, 256, True, 3), (4, 4), 82, **g); tx('pvD', pavers(['#77797a', '#6e7071', '#818384'], '#5f6162', 8, 8, 256, True, 3), (4, 4), 82, **g); tx('pvR', pavers(['#a5654f', '#b0705a', '#985a46', '#a86a50'], '#7f5243', 8, 16, 256, True, 4), (2.4, 2.4), 82, **g); tx('pvP', pavers(['#d3cfc6', '#dad6cd', '#c9c5bb', '#bfc0bb'], '#b0aca2', 4, 4, 256, False, 3), (6, 6), 82, **g); tx('pvC', pavers(['#c8c2b4', '#d0cabd'], '#b5afa1', 2, 2, 256, False, 4), (5, 5), 80, **g)
    im = Image.new('RGB', (64, 256)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 64, 128), fill='#6c8b4c'); d.rectangle((0, 128, 64, 256), fill='#617f45'); tx('turf', grain(im, 7), (4, 12.6), 80, **g); tx('trk', noise('#4a7fb5', 6, 256, 1, .2), (6, 6), 78, rough=.9); tx('crtG', noise('#6f9a7c', 5, 256, 1, .2), (8, 8), 78, rough=.9); tx('crtR', noise('#a5674e', 6, 256, 1, .25), (8, 8), 78, rough=.9); tx('curb', noise('#bcbab2', 5, 128), (2, 2), 78, **g)
    im = noise('#4d6252', 5, 256, 2, .5); tx('water', im, (12, 12), 82, rough=.12, metal=.15, glow=.02)
    im = Image.new('RGB', (256, 256), '#d9e2e2'); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 3, 256), fill='#9fb0b0') for x in range(0, 256, 32)]; [d.rectangle((0, y, 256, y + 2), fill='#aebcbc') for y in range(0, 256, 64)]; tx('ghouse', grain(im, 3), (4, 4), 82, rough=.25, glow=.06)

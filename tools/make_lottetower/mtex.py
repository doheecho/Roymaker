# 에비뉴엘동·쇼핑몰동이 같이 쓰는 무늬
from kit import *
def grid(n, m, bg, line, cells, lw=3, zx=512, zy=512, var=.05, top=None):   # n×m 칸 유리·판
    im = Image.new('RGB', (zx, zy), line); d = ImageDraw.Draw(im); w, h = zx / n, zy / m
    for j in range(m):
        for i in range(n): c = rgb(str(RND.choice(cells))) * RND.uniform(1 - var, 1 + var); d.rectangle((i * w + lw / 2, j * h + lw / 2, (i + 1) * w - lw / 2 - 1, (j + 1) * h - lw / 2 - 1), fill=tuple(int(min(255, v)) for v in c)); top and d.rectangle((i * w + lw / 2, j * h + lw / 2, (i + 1) * w - lw / 2 - 1, j * h + h * top[0]), fill=top[1])
    return im
def std():
    n = 512; im = Image.new('RGB', (n, n), '#e3e6e9'); d = ImageDraw.Draw(im)                        # 에비뉴엘 꺾인 판: 5 × 4 쪽, 점선 이음
    for i in range(1, 5): d.line((i * n // 5, 0, i * n // 5, n), fill='#c3c8cc', width=2)
    for i in range(1, 4): [d.line((x, i * n // 4, x + 7, i * n // 4), fill='#b9b3ac', width=2) for x in range(0, n, 12)]
    d.rectangle((0, 0, n - 1, n - 1), outline='#cdd2d6', width=3); tx('facet', grain(im, 2), (5, 4.2), rough=.5, metal=.12, glow=.03)
    im = Image.new('RGB', (n, n), '#c5cacd'); d = ImageDraw.Draw(im)                                # 위쪽 비늘판: 어긋난 긴 네모
    for j in range(8):
        for i in range(-1, 3): x = i * 256 + (j % 2) * 128; c = tuple(int(v * RND.uniform(.96, 1.03)) for v in (226, 230, 233)); d.rectangle((x + 2, j * 64 + 5, x + 252, j * 64 + 62), fill=c); d.rectangle((x + 2, j * 64, x + 252, j * 64 + 5), fill='#9aa1a6'); d.rectangle((x - 2, j * 64, x + 2, j * 64 + 64), fill='#a9afb3')
    tx('shingle', grain(im, 2), (7.2, 9), rough=.5, metal=.1, glow=.03)
    im = Image.new('RGB', (n, n), '#a9a294'); d = ImageDraw.Draw(im)                                # 1층 살구빛 금속 그물판
    for y in range(0, n, 16):
        for x in range((y // 16 % 2) * 8, n + 16, 16): d.polygon([(x + 5 * cos(a), y + 7 * sin(a)) for a in (pi / 6 + k * pi / 3 for k in range(6))], outline='#8e8778')
    for x in (0, 256): d.rectangle((x, 0, x + 6, n), fill='#77736a')
    d.rectangle((0, 0, n, 5), fill='#77736a'); tx('hexm', im, (4.4, 7), rough=.55, metal=.15)
    tx('teal', grain(grid(8, 8, '', '#55707a', ['#a2b9bd', '#9cb4b9', '#a8bfc2', '#96afb5'], 4, var=.03), 2), (12, 12), rough=.25, metal=.1, glow=.12)
    tx('dark', grain(grid(6, 8, '', '#1f2a31', ['#3c4f5c', '#35485a', '#43586a'], 5), 2), (9, 16), rough=.22, metal=.15, glow=.05)
    tx('blueg', grain(grid(6, 10, '', '#3a4a58', ['#61798f', '#6a8399', '#587086'], 3), 2), (9, 20), rough=.2, metal=.2, glow=.06)
    im = grid(6, 4, '', '#dfe6e8', ['#7fa3b4', '#8bb0be', '#92b8c4', '#739aae'], 6, top=(.2, '#b9cdd2')); tx('office', grain(im, 2), (9, 18), rough=.25, glow=.10)
    im = Image.new('RGB', (n, n), '#8d8266'); d = ImageDraw.Draw(im)                                # 쇼핑몰 금빛 가로 살
    for j in range(16): c = ['#a59a78', '#b3a883', '#8f8774', '#a89c86', '#9a8f80'][int(RND.integers(0, 5))]; d.rectangle((0, j * 32 + 4, n, j * 32 + 31), fill=c); d.rectangle((0, j * 32, n, j * 32 + 4), fill='#5f5a4c')
    for x in (0, 170, 341): d.rectangle((x, 0, x + 2, n), fill='#6f6956')
    tx('gold2', grain(im, 2), (9, 11), rough=.55, metal=.15, glow=.03)
    im = Image.new('RGB', (n, n)); d = ImageDraw.Draw(im)                                           # 은빛 얼룩 판
    for j in range(16):
        for i in range(8): v = int(RND.choice([176, 184, 192, 200, 208])); d.rectangle((i * 64, j * 32, i * 64 + 63, j * 32 + 31), fill=(v, v + 3, v + 8)); d.line((i * 64, j * 32, i * 64 + 63, j * 32), fill=(v - 26, v - 23, v - 18))
    tx('silver', grain(im, 2), (12, 11), rough=.45, metal=.25, glow=.03)
    im = Image.new('RGB', (n, n), '#c9ccd3'); d = ImageDraw.Draw(im)                                # 엔터동 은빛 판(잔 세로줄)
    for y in range(0, n, 32): d.line((0, y, n, y), fill='#b2b6be', width=1)
    for x in range(0, n, 64): d.line((x, 0, x, n), fill='#b6bac1', width=1)
    tx('entp', grain(im, 2), (8, 8), rough=.42, metal=.25, glow=.02)
    im = Image.new('RGB', (64, n), '#eef0f0'); d = ImageDraw.Draw(im)                               # 콘서트홀 지붕 흰 가로 살
    for y in range(0, n, 64): d.rectangle((0, y, 64, y + 9), fill='#7f868a'); d.rectangle((0, y + 9, 64, y + 14), fill='#c3c8ca'); d.rectangle((0, y + 58, 64, y + 64), fill='#ffffff')
    tx('slat', im, (4, 8), rough=.55, glow=.05, two=True)
    im = Image.new('RGB', (1024, 512), '#6b6a64'); d = ImageDraw.Draw(im)                           # 가게 유리(24m × 7m)
    for i in range(4):
        x = i * 256; d.rectangle((x + 8, 60, x + 248, 512), fill=['#e9dcbd', '#dfe3df', '#f0e3c6', '#d8d2c2'][i]); d.rectangle((x + 8, 60, x + 248, 130), fill='#4c5960'); [d.rectangle((x + 20 + k * 44, int(RND.integers(230, 330)), x + 48 + k * 44, 500), fill=str(RND.choice(['#a98f6a', '#8a8f92', '#b7a58a', '#6f6a66', '#c7b9a0']))) for k in range(5)]; [d.rectangle((x + 8 + k * 80, 60, x + 12 + k * 80, 512), fill='#575a5a') for k in range(4)]; d.rectangle((x + 8, 480, x + 248, 512), fill='#8d8a82')
    im = im.filter(ImageFilter.GaussianBlur(2.2)); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 7, 512), fill='#5f6262') for x in range(0, 1024, 128)]; d.rectangle((0, 126, 1024, 134), fill='#5f6262')
    tx('shop', im, (24, 7), rough=.3, glow=.30)
    im = Image.new('RGB', (n, n), '#e4e6e6'); d = ImageDraw.Draw(im); [d.line((x, 0, x, n), fill='#c9cccd', width=2) for x in range(0, n, 64)]; [d.line((0, y, n, y), fill='#c9cccd', width=2) for y in range(0, n, 102)]; tx('whitep', grain(im, 2), (8, 8), rough=.6, glow=.03)
    im = Image.new('RGB', (n, n), '#7d8587'); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 9, n), fill='#a5adb0') for x in range(0, n, 32)]; d.rectangle((0, 0, n, 6), fill='#5f6668'); tx('greyl', im, (6, 8), rough=.6)
    im = Image.new('RGB', (n, n), '#4c5358'); d = ImageDraw.Draw(im); [(d.rectangle((0, y, n, y + 30), fill='#b6babc'), d.rectangle((0, y + 30, n, y + 36), fill='#8b9194')) for y in range(0, n, 64)]; tx('stair', im, (6, 32), rough=.6)
    im = Image.new('RGB', (n, n), '#9ba0a2'); tx('roof', grain(noise('#a3a8a9', 5, 256, big=.1), 3), (12, 12), rough=.95)
    im = Image.new('RGB', (256, 256), '#c7cdd1'); d = ImageDraw.Draw(im)
    for i in range(4):
        for j in range(4): d.rectangle((i * 64 + 2, j * 64 + 2, i * 64 + 60, j * 64 + 61), fill='#26324a'); d.line((i * 64 + 31, j * 64, i * 64 + 31, j * 64 + 63), fill='#3b4a66')
    tx('solar', im, (6, 8), rough=.3)
    tx('grassr', noise('#6a7d45', 14, bl=.8, big=.25), (8, 8), rough=1); tx('glroof', grain(grid(4, 1, '', '#dfe6ea', ['#324a60', '#2d4459', '#39536b'], 10), 2), (24, 24), rough=.25, glow=.05)
    im = Image.new('RGB', (256, 256), '#cbb789'); d = ImageDraw.Draw(im); [d.rectangle((0, y, 256, y + 3), fill='#a8925f') for y in range(0, 256, 32)]; tx('goldp', im, (4, 4), rough=.45, metal=.15, glow=.06)
def facets(P, y0, y1, pitch=5., rows=10, col='#ffffff'):       # 꺾인 판 외벽. P = 밖에서 보아 왼→오른쪽 꺾은선
    L = LineString(P); n = max(2, round(L.length / pitch)); ys = np.linspace(y0, y1, rows + 1); ss = np.linspace(0, L.length, n + 1); gv, gh = .36, .25; hh = (y1 - y0) / rows
    def pos(s, y, o):
        s = min(max(s, 0), L.length); a, b = [np.array(L.interpolate(min(max(s + k, 0), L.length)).coords[0]) for k in (-.5, .5)]; d = (b - a) / max(1e-6, np.hypot(*(b - a))); p = np.array(L.interpolate(s).coords[0]); return A(p[0] - d[1] * o, y, p[1] + d[0] * o)
    sheet('recess', [[pos(s, y, -.55) for y in (y0, y1)] for s in np.linspace(0, L.length, n * 2 + 1)], np.zeros((n * 2 + 1, 2, 2)), '#8b9196')
    for i in range(n):
        for j in range(rows):
            def c(a, b):                                       # a: 0 왼 1 오른, b: 0 아래 1 위
                even = (i + a + j + b) % 2 == 0; s, y, o = ss[i + a], ys[j + b], .12
                if even: y += (gh if b == 0 else -gh) if 0 < j + b < rows else 0; o = .62 if b == 0 else .02     # 위·아래로 벌어지는 꼭짓점: 위 판의 아래 모서리가 나온다
                else: s += gv if a == 0 else -gv; o = .3 if a == 0 else .1                                    # 옆으로 벌어지는 꼭짓점
                return pos(s, y, o)
            bl, br, tr, tl = c(0, 0), c(1, 0), c(1, 1), c(0, 1); q = vary(col, .018)
            if (i + j) % 2 == 0: tri('facet', bl, br, tr, q, ((0, 1), (1, 1), (1, 0))); tri('facet', bl, tr, tl, q, ((0, 1), (1, 0), (0, 0)))
            else: tri('facet', bl, br, tl, q, ((0, 1), (1, 1), (0, 0))); tri('facet', br, tr, tl, q, ((1, 1), (1, 0), (0, 0)))
            m = (bl + br + tr + tl) / 4; iw = pos((ss[i] + ss[i + 1]) / 2, 0, -.55) - pos((ss[i] + ss[i + 1]) / 2, 0, .2); iw[1] = 0
            quad('recess', bl + iw, br + iw, br, bl, '#6d747a'); quad('recess', bl, tl, tl + iw, bl + iw, '#9aa1a6'); quad('recess', br + iw, tr + iw, tr, br, '#9aa1a6')
def solar(px, y, tilt=.5): g = Polygon(px); flat('solar', g, y + tilt); walls('paint', g, y, y + tilt, '#8f979b')
def cooler(x, z, y, s=1.): f = Fr(x, z, -.4); box('paint', f, -2.3 * s, 2.3 * s, -2.3 * s, 2.3 * s, y, y + 2.6 * s, '#9da39f'); cyl(x, z, y + 2.6 * s, y + 3.3 * s, 1.8 * s, 1.8 * s, 14, '#b4b9b5', cap=False); flat('paint', Point(x, z).buffer(1.75 * s, 4), y + 2.9 * s, '#33383a'); [bar((x - cos(a) * 1.6 * s, y + 3.05 * s, z - sin(a) * 1.6 * s), (x + cos(a) * 1.6 * s, y + 3.05 * s, z + sin(a) * 1.6 * s), .32, '#c8ccc8') for a in (.4, 1.45, 2.5)]

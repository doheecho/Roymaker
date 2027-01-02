# 무늬: 외벽·창·바닥·운동장
from kit import *
from mtex import grid
def _tile(c, j, nx, ny, a=4, var=.03, z=512, brick=False, jw=2):
    im = Image.new('RGB', (z, z), j); d = ImageDraw.Draw(im); w, h = z / nx, z / ny; C = rgb(c)
    for r in range(ny):
        for i in range(-1, nx + 1): o = w / 2 if brick and r % 2 else 0; v = C * RND.uniform(1 - var, 1 + var); d.rectangle((i * w + o + jw / 2, r * h + jw / 2, (i + 1) * w + o - jw / 2, (r + 1) * h - jw / 2), fill=tuple(int(min(255, k)) for k in v))
    return grain(im, a)
def _win(frame, gl, blind, nx=3, tr=.24, z=(768, 384), lw=12):       # 3.6m 폭 창 묶음: 세로 살·위 칸·블라인드
    im = Image.new('RGB', z, frame); d = ImageDraw.Draw(im); w = z[0] / nx
    for i in range(nx):
        c = rgb(str(RND.choice(gl))); x0, x1 = i * w + lw / 2, (i + 1) * w - lw / 2; yy = np.linspace(0, 1, 24)
        for k, t in enumerate(yy): d.rectangle((x0, k * z[1] / 24, x1, (k + 1) * z[1] / 24), fill=tuple(int(min(255, v * (1.28 - .5 * t))) for v in c))
        if RND.random() < .3: h = RND.uniform(.25, .45) * z[1]; d.rectangle((x0, 0, x1, h), fill=blind); [d.line((x0, y, x1, y), fill='#8f9a9c', width=1) for y in range(0, int(h), 10)]
    d.rectangle((0, 0, z[0], lw * .7), fill=frame); d.rectangle((0, z[1] - lw * .7, z[0], z[1]), fill=frame)
    if tr: d.rectangle((0, z[1] * tr, z[0], z[1] * tr + lw * .6), fill=frame)
    return im.filter(ImageFilter.GaussianBlur(.6))
def _curt(bg, line, cells, nx, ny, lw=5, z=512): return grain(grid(nx, ny, '', line, cells, lw, z, z, .07), 2)
def std():
    for k, c, j, nx, ny, br in (('beige', '#d9cdbb', '#b9ad9c', 5, 8, 0), ('pink', '#dcc8bc', '#c3afa3', 6, 14, 0), ('cream', '#e3dccf', '#c9c1b2', 5, 8, 0), ('white', '#eceae5', '#cfccc5', 4, 5, 0), ('salmon', '#d8a894', '#bf907d', 8, 20, 0), ('granite', '#64676b', '#4a4d51', 4, 8, 1), ('sand', '#cdbba4', '#ab9a86', 5, 8, 0)): tx(k, _tile(c, j, nx, ny, 4, .035, brick=bool(br)), (4.5, 3.6), rough=.85)
    for k, c, j in (('brick', '#a86352', '#8b5447'), ('brickd', '#8a5247', '#6f443b'), ('bricko', '#cc8565', '#b07357')): tx(k, _tile(c, j, 12, 32, 7, .10, brick=True, jw=2), (2.9, 2.6), rough=.9)
    tx('win', _win('#e6e7e6', ['#4c6a7c', '#3d5a6e', '#587789', '#456074'], '#a9b3b2'), (3.6, 2), rough=.25, glow=.06)
    tx('wing', _win('#dfe5e2', ['#3f7a78', '#4a8a86', '#35696c', '#57958e'], '#9fb3ab'), (3.6, 2), rough=.22, glow=.07)
    tx('wind', _win('#3c4146', ['#2f4352', '#3b5162', '#273947', '#456073'], '#77807f', tr=0), (3.6, 2), rough=.22, glow=.05)
    tx('winb', _win('#cfd3d6', ['#3f5f86', '#4d709a', '#365377', '#5c80a8'], '#a6b1ba', nx=2, tr=.3), (3., 2), rough=.25, glow=.06)
    tx('curt', _curt('', '#c9d2d6', ['#7fa9bb', '#8cb5c4', '#9bc2cd', '#709aae', '#a9cad2'], 4, 4), (6, 6), rough=.18, metal=.1, glow=.12)
    tx('curtb', _curt('', '#9fb0c0', ['#3e6f9e', '#4d7fae', '#356391', '#5b8dba', '#2f5883'], 4, 5), (5, 6.5), rough=.16, metal=.15, glow=.08)
    tx('curtg', _curt('', '#6f8683', ['#44736f', '#4b7b76', '#3e6b68', '#52827b'], 4, 4, 9), (6, 6), rough=.18, metal=.1, glow=.08)
    tx('curtw', _curt('', '#f1f4f4', ['#9dbfc8', '#a6c6cd', '#95b8c2', '#adcad0'], 4, 4, 12), (4.8, 6), rough=.2, glow=.12)
    im = Image.new('RGB', (512, 512), '#33383d'); d = ImageDraw.Draw(im); [(d.rectangle((i * 64 + 4, j * 64 + 4, i * 64 + 59, j * 64 + 59), fill=str(RND.choice(['#4b5a66', '#42515d', '#55646f'])))) for i in range(8) for j in range(8)]; tx('space', im, (12, 12), rough=.3, metal=.2, glow=.03)
    tx('roof', grain(noise('#a9a69f', 6, 256, big=.16), 3), (11, 11), rough=.95); tx('roofw', grain(noise('#d5d4cf', 4, 256, big=.08), 2), (9, 9), rough=.9)
    im = Image.new('RGB', (256, 256), '#8f969b'); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 3, 256), fill='#7b8287') for x in range(0, 256, 32)]; tx('metal', grain(im, 2), (4, 4), rough=.5, metal=.2)
    im = Image.new('RGB', (256, 256), '#4aa3dc'); d = ImageDraw.Draw(im); [d.rectangle((x, 0, x + 3, 256), fill='#3a8fc6') for x in range(0, 256, 32)]; tx('blueroof', grain(im, 3), (5, 5), rough=.5)
    im = Image.new('RGB', (256, 256), '#c7cdd1'); d = ImageDraw.Draw(im); [(d.rectangle((i * 64 + 2, j * 64 + 2, i * 64 + 60, j * 64 + 61), fill='#22304a')) for i in range(4) for j in range(4)]; tx('solar', im, (6, 8), rough=.3)
    tx('asph', grain(noise('#5d6063', 9, 256, big=.10), 5), (7, 7), rough=.97)
    im = pavers(['#c9bda8', '#d3c8b4', '#bfb39e'], '#a59a88', 4, 4, 512, a=4); d = ImageDraw.Draw(im); [d.line((a, 0, a + 512, 512), fill='#8f8b86', width=26) for a in (-512, 0)]; [d.line((a, 512, a + 512, 0), fill='#8f8b86', width=26) for a in (-512, 0)]; tx('plaza', im, (7.5, 7.5), rough=.9)
    tx('pave', pavers(['#b9b4aa', '#c2bdb3', '#afaaa0'], '#948f86', 6, 12, 256, brick=True, a=4), (2.4, 2.4), rough=.92)
    tx('ipave', pavers(['#a5685a', '#b0705f', '#996055', '#a98a7c'], '#835248', 8, 16, 256, brick=True, a=6), (2.4, 2.4), rough=.92)
    tx('terr', pavers(['#d0c3ad', '#d8ccb8', '#c8baa3'], '#8d8475', 1, 4, 256, a=4, jw=5), (3.2, 6.4), rough=.92)
    tx('grass', noise('#6f8f45', 15, 256, bl=.7, big=.22), (7, 7), rough=1); tx('forest', noise('#5b6f3c', 18, 256, bl=.9, big=.38), (10, 10), rough=1); tx('shrub', noise('#58783a', 24, 256, bl=1.3, big=.3), (4, 4), rough=1)
    im = Image.new('RGB', (512, 512), '#77736b'); d = ImageDraw.Draw(im)
    for r in range(8):
        for i in range(-1, 8): w = 74; x = i * w + (r % 2) * 37 + int(RND.integers(-8, 8)); v = int(RND.integers(128, 178)); d.rounded_rectangle((x + 3, r * 64 + 3, x + w - 2, r * 64 + 61), 12, fill=(v, v - 4, v - 12))
    tx('rubble', grain(im, 7), (4.6, 4), rough=.95)
    tx('step', _tile('#c2bbaf', '#a8a196', 3, 1, 5), (3, 3), rough=.9); tx('conc', grain(noise('#b7b4ac', 5, 256, big=.1), 3), (6, 6), rough=.95)
    tx('track', grain(noise('#a8503d', 8, 256, big=.05), 5), (5, 5), rough=.95); tx('cgreen', grain(noise('#6fa07c', 5, 128), 3), (4, 4), rough=.9)
    # 운동장: 긴 변 1024px, KMU 둥근 글자
    N, M2 = 2048, 1344; im = Image.new('RGB', (N, M2)); d = ImageDraw.Draw(im)
    for i in range(16): d.rectangle((i * N // 16, 0, (i + 1) * N // 16, M2), fill='#3f6f42' if i % 2 else '#467848')
    L = dict(fill=None, outline='#e9efe6', width=8); d.rectangle((40, 40, N - 40, M2 - 40), **L); d.line((N / 2, 40, N / 2, M2 - 40), fill='#e9efe6', width=8); d.ellipse((N / 2 - 190, M2 / 2 - 190, N / 2 + 190, M2 / 2 + 190), **L)
    for s in (0, 1):
        for w, h in ((300, 800), (120, 420)): d.rectangle((40, M2 / 2 - h / 2, 40 + w, M2 / 2 + h / 2) if not s else (N - 40 - w, M2 / 2 - h / 2, N - 40, M2 / 2 + h / 2), **L)
    f = ImageFont.truetype(KR, 150); d.ellipse((N / 2 - 170, M2 / 2 - 170, N / 2 + 170, M2 / 2 + 170), fill='#3c6a40', outline='#eef2ea', width=34); d.text((N / 2, M2 / 2), 'KMU', font=f, fill='#eef2ea', anchor='mm'); tx('turf', grain(im, 5), (1, 1), q=86, rough=.95)
    im = Image.new('RGB', (1024, 640), '#3f78b8'); d = ImageDraw.Draw(im); L['width'] = 7; d.rectangle((24, 24, 1000, 616), **L); d.line((512, 24, 512, 616), fill='#e9efe6', width=7); d.ellipse((442, 250, 582, 390), **L)
    for s in (0, 1): x = (lambda v: 1024 - v if s else v); d.rectangle(tuple(sorted((x(24), x(230))))[:1] + (220,) + tuple(sorted((x(24), x(230))))[1:] + (420,), **L); d.arc((x(70) - 250, 70, x(70) + 250, 570), 90 if s else 270, 270 if s else 90, fill='#e9efe6', width=7)
    tx('hoop', grain(im, 3), (1, 1), rough=.9)
    im = Image.new('RGB', (1024, 1024), '#c3a27a'); d = ImageDraw.Draw(im)
    for i in range(4): x = i * 256 + 46; d.rectangle((x, 90, x + 164, 934), outline='#efe7da', width=5); d.rectangle((x + 20, 90, x + 144, 934), outline='#efe7da', width=4); d.line((x, 512, x + 164, 512), fill='#3a4a3c', width=9); d.line((x + 20, 300, x + 144, 300), fill='#efe7da', width=4); d.line((x + 20, 724, x + 144, 724), fill='#efe7da', width=4); d.line((x + 82, 300, x + 82, 724), fill='#efe7da', width=4)
    tx('clay', grain(im, 6), (1, 1), rough=.95)
    # 글자판
    def sign(k, w, h, bg, rows, sz=(1, 1), **p):
        im = Image.new('RGB', (w, h), bg); d = ImageDraw.Draw(im)
        for t, y, s, c in rows: d.text((w / 2, y * h), t, font=ImageFont.truetype(KR, s), fill=c, anchor='mm')
        tx(k, im, sz, **p)
    sign('ban1', 512, 620, '#1f3a8c', (('국민대학교', .46, 74, '#ffffff'), ('KOOKMIN UNIVERSITY', .58, 32, '#dfe6f5')), rough=.6, glow=.05)
    sign('ban2', 512, 620, '#1f3a8c', (('KMU', .46, 130, '#ffffff'), ('KOOKMIN UNIVERSITY', .62, 32, '#dfe6f5')), rough=.6, glow=.05)
    sign('gsign', 1024, 160, '#55585c', (('국 민 대 학 교', .5, 96, '#f1efe8'),), rough=.7, glow=.04); sign('csign', 768, 96, '#7b8087', (('Concert Hall', .46, 62, '#ffffff'),), rough=.5, glow=.06)
    im = Image.new('RGB', (256, 512), '#2c4fa0'); d = ImageDraw.Draw(im); d.rectangle((0, 0, 256, 70), fill='#e9ecf2'); d.text((128, 200), 'KMU', font=ImageFont.truetype(KR, 84), fill='#fff', anchor='mm'); d.text((128, 300), '국민대학교', font=ImageFont.truetype(KR, 40), fill='#fff', anchor='mm'); tx('flag', im, (1, 1), rough=.8, glow=.04, two=True)
from PIL import ImageFont

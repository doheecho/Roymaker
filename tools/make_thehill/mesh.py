# GLB 쓰는 도구(make_theater/mesh.py에서 가져옴)와 한남더힐 무늬. 좌표는 모델 m(raw / 1.56)
import json, struct, io, os, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); FB = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'; FR = '/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc'; FL_ = '/usr/share/fonts/opentype/noto/NotoSansCJK-Light.ttc'
def png(im): b = io.BytesIO(); im.save(b, 'PNG', optimize=True); return b.getvalue()
_IM = {}
def img(m):                                             # 같은 무늬는 한 번만 그린다
    if m not in _IM: _IM[m] = MAT[m][0]()
    return _IM[m]
def noise(n, base, amp, seed, blur=0, w=None):
    r = np.random.RandomState(seed); a = r.randn(n, w or n, 1)
    if blur: a = np.asarray(Image.fromarray(np.uint8(np.clip(a[..., 0] * 40 + 128, 0, 255))).filter(ImageFilter.GaussianBlur(blur)), float)[..., None]; a = (a - a.mean()) / (a.std() + 1e-6)
    return Image.fromarray(np.uint8(np.clip(np.array(base)[None, None] + a * amp, 0, 255)))
def stain(im, seed, amt=10):                            # 돌·콘크리트의 옅은 얼룩
    a = np.asarray(im, float); h, w = a.shape[:2]; r = np.random.RandomState(seed); z = np.asarray(Image.fromarray(np.uint8(r.rand(h // 64 + 2, w // 24 + 2) * 255)).resize((w, h), 3), float) / 255 - .5; return Image.fromarray(np.uint8(np.clip(a + z[..., None] * amt, 0, 255)))
def panels(c, j, pw, ph, seed, amp=4, n=512, off=0, lw=2, var=5):      # 석재 판: 줄눈
    im = stain(noise(n, c, amp, seed), seed, 8); d = ImageDraw.Draw(im, 'RGBA'); r = random.Random(seed)
    for k, y in enumerate(range(0, n, ph)):
        for x in range(-pw, n + pw, pw): t = r.randint(-var, var); o = off * (k % 2); d.rectangle((x + o, y, x + o + pw, y + ph), fill=(255, 255, 255, t * 3) if t > 0 else (0, 0, 0, -t * 3)); d.rectangle((x + o, y, x + o + lw - 1, y + ph), fill=j)
        d.rectangle((0, y, n, y + lw - 1), fill=j)
    return im
def rustic(c=(188, 172, 150), seed=4, n=512):           # 거친 화강석 쌓기
    im = noise(n, c, 9, seed, 1); d = ImageDraw.Draw(im, 'RGBA'); r = random.Random(seed); y = 0; H = [64, 52, 70, 58, 66, 60, 74, 68]
    for h in H:
        x = -r.randint(0, 80)
        while x < n:
            w = r.randint(90, 190); t = r.randint(-26, 22); d.rectangle((x, y, x + w, y + h), fill=(255, 240, 220, t * 2) if t > 0 else (40, 30, 20, -t * 2)); d.line((x + 2, y + 3, x + w - 3, y + 3), fill=(255, 250, 240, 90), width=3); d.line((x + 2, y + h - 3, x + w - 3, y + h - 3), fill=(60, 48, 36, 110), width=4); d.line((x, y, x, y + h), fill=(92, 78, 62, 230), width=3); x += w
        d.line((0, y, n, y), fill=(92, 78, 62, 230), width=3); y += h
    return im
def ledger(seed=7, n=512):                              # 남쪽 길가의 갈색 쌓기돌 담
    im = Image.new('RGB', (n, n), (70, 58, 46)); d = ImageDraw.Draw(im); r = random.Random(seed); y = 0
    for h in [34, 22, 40, 26, 30, 44, 24, 36, 28, 42, 32, 26, 38, 30, 60]:
        x = -r.randint(0, 60)
        while x < n: w = r.randint(50, 170); t = r.randint(-24, 22); d.rectangle((x + 1, y + 1, x + w - 2, y + h - 2), fill=(150 + t, 124 + t, 96 + t)); d.line((x + 2, y + 2, x + w - 3, y + 2), fill=(186 + t, 160 + t, 130 + t)); x += w
        y += h
    return stain(im, seed, 24)
def brickt(c, j, seed, w=64, h=20, n=512, var=14):
    im = Image.new('RGB', (n, n), j); d = ImageDraw.Draw(im); r = random.Random(seed)
    for k, y in enumerate(range(0, n + 1, h)):
        for x in range(-w, n + w, w): t = r.randint(-var, var); o = k % 2 * w // 2; d.rectangle((x + o + 1, y + 1, x + o + w - 3, y + h - 3), fill=tuple(max(0, min(255, v + t)) for v in c))
    return im.resize((n, n)) if n % h == 0 else im.crop((0, 0, n, n - n % (2 * h))).resize((n, n), 2)
def cob(seed=3, n=512):                                 # 단지 찻길: 회녹색 돌판 + 따뜻한 색 띠
    im = Image.new('RGB', (n, n), (150, 152, 146)); d = ImageDraw.Draw(im); r = random.Random(seed)
    for k, y in enumerate(range(0, n, 32)):
        for x in range(-64, n + 64, 64): t = r.randint(-9, 9); o = k % 2 * 32; c = (164, 168, 162) if (y // 32) % 16 < 14 else (200, 182, 156); d.rectangle((x + o + 1, y + 1, x + o + 62, y + 30), fill=tuple(v + t for v in c))
    return stain(im, seed, 12)
def pave(seed=5, n=512, cols=((196, 186, 172), (184, 176, 164), (172, 166, 158)), j=(150, 142, 130)):
    im = Image.new('RGB', (n, n), j); d = ImageDraw.Draw(im); r = random.Random(seed)
    for k, y in enumerate(range(0, n, 32)):
        for x in range(-64, n + 64, 64): c = r.choice(cols); t = r.randint(-6, 6); o = k % 2 * 32; d.rectangle((x + o + 1, y + 1, x + o + 62, y + 30), fill=tuple(v + t for v in c))
    return im
def stripe(a=(226, 222, 212), b=(168, 166, 160), n=512, k=4, seed=8):      # 줄무늬 광장 바닥
    im = noise(n, a, 4, seed); d = ImageDraw.Draw(im, 'RGBA'); w = n // k
    for i in range(k): d.rectangle((i * w, 0, i * w + w * .34, n), fill=b + (255,))
    for y in range(0, n, 64): d.line((0, y, n, y), fill=(140, 136, 128, 120), width=2)
    return im
def seam(c, d1, d2, step=64, n=256, seed=6):            # 거멀접기 지붕
    im = noise(n, c, 2.5, seed); d = ImageDraw.Draw(im); [(d.rectangle((x, 0, x + 2, n), fill=d1), d.line((x + 4, 0, x + 4, n), fill=d2)) for x in range(0, n, step)]; return stain(im, seed, 10)
def perf(n=512):                                        # 더줌아트센터: 구멍 뚫린 흰 판
    im = noise(n, (243, 245, 248), 2, 9); d = ImageDraw.Draw(im); r = random.Random(3)
    for j in range(0, n, 16):
        for i in range(0, n, 16):
            if r.random() < .84: w = 9 if (i // 16 + j // 16) % 3 else 5; d.ellipse((i + 3, j + 5, i + 3 + w, j + 10), fill=(196, 202, 211))
    for k in (0, 256): d.rectangle((k, 0, k + 3, n), fill=(196, 200, 206)); d.rectangle((0, k, n, k + 3), fill=(196, 200, 206))
    return im
def camo(n=512):                                        # 주차장 지붕: 노랑·검정 나뭇잎꼴 얼룩
    im = Image.new('RGB', (n, n), (222, 218, 150)); d = ImageDraw.Draw(im); r = random.Random(12)
    for _ in range(150): x, y = r.randint(0, n), r.randint(0, n); c = r.choice([(40, 42, 40), (40, 42, 40), (236, 232, 200), (150, 154, 112)]); a = r.randint(14, 40); [d.polygon([(x + dx, y + dy), (x + a + dx, y - a * .6 + dy), (x + 2 * a + dx, y + dy), (x + a + dx, y + a * .5 + dy)], fill=c) for dx in (-n, 0) for dy in (-n, 0)]
    return im
def mural(n=1024, h=256):                               # 리플레이스 동쪽 담: 색면 벽화(색과 도형만)
    im = Image.new('RGB', (n, h), (52, 140, 176)); d = ImageDraw.Draw(im); r = random.Random(5); C = [(246, 206, 72), (232, 84, 122), (150, 176, 226), (240, 130, 70), (92, 70, 150), (238, 226, 200), (70, 178, 168)]
    for i in range(18): x = i * 60; d.polygon([(x, h), (x + r.randint(20, 90), r.randint(0, 60)), (x + r.randint(90, 180), h)], fill=C[i % 7])
    for i in range(5): x = 90 + i * 200; q = r.randint(34, 60); d.ellipse((x - q, 120 - q, x + q, 120 + q), fill=C[(i * 3 + 1) % 7])
    for i in range(7): d.line((i * 160, r.randint(0, h), i * 160 + 190, r.randint(0, h)), fill=C[(i * 2) % 7], width=14)
    for y in range(0, h, 16): d.line((0, y, n, y), fill=(0, 0, 0), width=1) if 0 else None
    return im
# ── 창 ── 그림 한 장(2048×1024)에 모은 창들. WIN[이름] = [(u0, v0, u1, v1)…]
WIN = {}
def windows():
    W, H = 2048, 1024; im = Image.new('RGB', (W, H), (40, 46, 50)); d = ImageDraw.Draw(im, 'RGBA'); r = random.Random(7); FRM = (58, 62, 66)
    def glass(x, y, w, h, v, warm=0):                   # 유리: 위는 하늘, 아래는 실내. v = 커튼 모양
        for i in range(h): t = i / h; c = [int(a + (b - a) * t) for a, b in zip((126, 168, 184), (44, 66, 74))]; d.line((x, y + i, x + w, y + i), fill=tuple(c))
        if v == 1: [d.rectangle((x + q, y, x + q + 7, y + h), fill=(214, 210, 198, 170 - k % 2 * 40)) for k, q in enumerate(range(0, int(w * .34), 8))]
        if v == 2: [d.rectangle((x, y + q, x + w, y + q + 5), fill=(206, 204, 196, 150)) for q in range(0, int(h * .46), 9)]
        if v == 3: d.rectangle((x, y, x + w, y + h), fill=(20, 92, 92, 70)); [d.rectangle((x + w - q - 7, y, x + w - q, y + h), fill=(56, 128, 122, 150 - k % 2 * 50)) for k, q in enumerate(range(0, int(w * .5), 8))]
        d.polygon([(x + w * .1, y), (x + w * .42, y), (x + w * .12, y + h), (x - 0, y + h), (x, y + h * .4)], fill=(255, 255, 255, 26))
    def win(name, x, y, w, h, n, v, fr=FRM, rows=(), t=7):
        glass(x, y, w, h, v); d.rectangle((x, y, x + w - 1, y + h - 1), outline=fr, width=t); [d.rectangle((x + w * i / n - t / 2, y, x + w * i / n + t / 2, y + h), fill=fr) for i in range(1, n)]; [d.rectangle((x, y + h * q - t / 2, x + w, y + h * q + t / 2), fill=fr) for q in rows]; WIN.setdefault(name, []).append(((x + .5) / W, (y + .5) / H, (x + w - .5) / W, (y + h - .5) / H))
    for i in range(6): win('w3', i * 340, 0, 330, 200, 3, i % 4)
    for i in range(8): win('w2', i * 220, 210, 210, 200, 2, i % 4)
    for i in range(3): win('w1', 1770 + i * 90, 210, 84, 200, 1, (i + 1) % 3)
    for i in range(6): win('fs', i * 300, 420, 290, 200, 4, [0, 1, 0, 3, 2, 1][i], t=6)      # 거실 통창
    for i in range(3): win('tall', i * 190, 630, 180, 380, 3, [0, 1, 3][i], rows=(.34, .67))
    for i in range(2): win('strip', 580 + i * 150, 630, 140, 380, 2, 0, rows=(.25, .5, .75), t=8)      # 계단실 유리 띠(짙은 청록)
    for i in range(3): win('band', 890 + i * 300, 630, 290, 90, 4, i, t=6)
    for i in range(3): win('cw', 890 + i * 300, 730, 290, 280, 4, 0, (150, 156, 160), rows=(.28, .78), t=5)      # 밝은 창살 유리벽
    win('door', 1800, 630, 120, 190, 2, 0, (70, 72, 74)); win('shop', 1800, 830, 240, 190, 4, 0, (44, 46, 48), rows=(.2,)); win('wh', 1930, 630, 110, 190, 2, 1, (222, 222, 218))
    return im.filter(ImageFilter.GaussianBlur(.5))
def slat():                                             # 흰 세로살 울타리(살 사이는 투명)
    im = Image.new('RGBA', (256, 128), (232, 230, 224, 0)); d = ImageDraw.Draw(im); [(d.rectangle((x, 0, x + 15, 128), fill=(232, 230, 224, 255)), d.rectangle((x + 13, 0, x + 15, 128), fill=(190, 188, 182, 255))) for x in range(0, 256, 32)]; d.rectangle((0, 96, 256, 104), fill=(206, 204, 198, 255)); d.rectangle((0, 22, 256, 30), fill=(206, 204, 198, 255)); return im
def iron():                                             # 검은 쇠 울타리
    im = Image.new('RGBA', (256, 128), (38, 36, 36, 0)); d = ImageDraw.Draw(im); [d.rectangle((x, 6, x + 5, 128), fill=(38, 36, 36, 255)) for x in range(0, 256, 32)]; [d.rectangle((0, y, 256, y + 6), fill=(38, 36, 36, 255)) for y in (10, 34, 112)]; return im
def netf():
    im = Image.new('RGBA', (64, 64), (40, 70, 52, 0)); d = ImageDraw.Draw(im); [(d.line((k, 0, k + 64, 64), fill=(40, 70, 52, 255), width=3), d.line((k, 64, k + 64, 0), fill=(40, 70, 52, 255), width=3)) for k in (-64, -32, 0, 32)]; return im
def digits():                                           # 동 번호 0~9
    im = Image.new('RGBA', (1280, 160), (108, 108, 110, 0)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FB, 150, index=1); [d.text((i * 128 + 64, 82), str(i), font=f, fill=(108, 108, 110, 255), anchor='mm') for i in range(10)]; return im
SA = {}
def word(k, s, fg, px=150, font=FB, sub=None, bg=None, pad=10, sp=0, h2=.45):      # 글자 그림(바탕 없으면 투명)
    def f():
        F = ImageFont.truetype(font, px, index=1); w = int(sum(F.getlength(c) + sp for c in s)); F2 = ImageFont.truetype(font, int(px * h2), index=1); w2 = int(F2.getlength(sub)) if sub else 0; W = max(w, w2) + 2 * pad; H = int(px * 1.16 + (px * h2 * 1.3 if sub else 0)) + 2 * pad
        im = Image.new('RGBA', (W, H), (bg + (255,)) if bg else fg + (0,)); d = ImageDraw.Draw(im); x = (W - w) / 2
        for c in s: d.text((x, pad + px * .56), c, font=F, fill=fg + (255,), anchor='lm'); x += F.getlength(c) + sp
        if sub: d.text((W / 2, pad + px * 1.16 + px * h2 * .55), sub, font=F2, fill=fg + (255,), anchor='mm')
        return im if not bg else im.convert('RGB')
    SA[k] = (lambda q: q.width / q.height)(f()); return (f, 0, '#ffffff', .6, 0, 1, 'MASK') if not bg else (f, 0, '#ffffff', .6, 0, 1)
def hill():                                             # 단지 이름 글자(보통 글꼴. 로고 그림은 간판 편집기에서 넣는다)
    im = Image.new('RGBA', (1024, 360), (92, 94, 98, 0)); d = ImageDraw.Draw(im); d.text((250, 90), 'Hannam', font=ImageFont.truetype(FR, 92, index=1), fill=(92, 94, 98, 255), anchor='lm'); d.text((512, 240), 'THE HILL', font=ImageFont.truetype(FB, 210, index=1), fill=(92, 94, 98, 255), anchor='mm'); return im
MAT = {  # 이름: (그림, 그림 한 장이 덮는 m, 색, 거칠기, 금속, 양면, 투명)
    'st': (lambda: panels((236, 233, 226), (212, 207, 198, 255), 256, 64, 1, var=2), 4.8, '#ffffff', .82, 0, 0), 'stc': (lambda: panels((236, 225, 207), (208, 195, 176, 255), 171, 86, 2, off=0, var=2), 4.2, '#ffffff', .82, 0, 0), 'stg': (lambda: panels((178, 178, 176), (140, 140, 138, 255), 171, 86, 3, off=85), 4.2, '#ffffff', .85, 0, 0), 'stb': (lambda: panels((222, 211, 192), (192, 179, 158, 255), 256, 86, 12, amp=5, var=2), 4.2, '#ffffff', .85, 0, 0),
    'win': (windows, 0, '#ffffff', .16, .1, 0), 'digit': (digits, 0, '#ffffff', .6, 0, 1, 'MASK'), 'copper': (lambda: seam((166, 206, 206), (130, 172, 174), (196, 228, 227)), 2.4, '#ffffff', .55, .1, 0), 'navy': (lambda: seam((66, 86, 120), (44, 60, 90), (98, 120, 152), 32), 2, '#ffffff', .45, .2, 0), 'zinc': (lambda: seam((112, 114, 120), (82, 84, 90), (140, 142, 148)), 2.4, '#ffffff', .6, .1, 0), 'zincl': (lambda: seam((186, 190, 194), (150, 154, 158), (210, 214, 218)), 2.4, '#ffffff', .55, .1, 0),
    'groof': (lambda: stain(noise(256, (112, 110, 72), 15, 13, 1), 13, 40), 7, '#ffffff', 1, 0, 0), 'slate': (lambda: brickt((112, 116, 122), (72, 74, 78), 15, 42, 32, 512, 10), 4, '#ffffff', .85, 0, 0), 'tile': (lambda: brickt((172, 92, 66), (110, 56, 42), 16, 42, 32, 512, 14), 4, '#ffffff', .85, 0, 0),
    'rock': (rustic, 5.2, '#ffffff', .95, 0, 1), 'ledger': (ledger, 3.4, '#ffffff', .95, 0, 1), 'gran': (lambda: panels((204, 200, 192), (168, 162, 152, 255), 256, 128, 17, amp=7), 3.6, '#ffffff', .85, 0, 1), 'green': (lambda: panels((150, 166, 158), (116, 130, 124, 255), 256, 43, 18, amp=6, off=128), 3.2, '#ffffff', .9, 0, 1), 'cblock': (lambda: panels((176, 172, 162), (122, 118, 110, 255), 171, 64, 19, amp=8, off=85, lw=4), 3.6, '#ffffff', .95, 0, 1), 'conc': (lambda: panels((206, 202, 194), (182, 178, 170, 255), 256, 256, 20, amp=5), 6, '#ffffff', .9, 0, 1), 'concw': (lambda: panels((196, 192, 182), (150, 146, 136, 255), 256, 128, 31, amp=8, lw=4), 6, '#ffffff', .95, 0, 1),
    'bkc': (lambda: brickt((222, 212, 194), (178, 168, 150), 21, 128, 16, 512, 9), 2.6, '#ffffff', .9, 0, 0), 'bkb': (lambda: brickt((122, 84, 66), (150, 136, 120), 22), 2, '#ffffff', .9, 0, 0), 'bkr': (lambda: brickt((160, 84, 62), (134, 104, 88), 23), 2, '#ffffff', .9, 0, 0), 'bkt': (lambda: brickt((206, 176, 132), (150, 128, 100), 24), 2, '#ffffff', .9, 0, 0), 'marb': (lambda: stain(noise(512, (164, 158, 152), 20, 25, 3), 25, 60), 4, '#ffffff', .5, 0, 0), 'scaf': (lambda: panels((214, 186, 136), (150, 126, 90, 255), 86, 86, 26, amp=9, lw=5), 4, '#ffffff', .95, 0, 1), 'dstone': (lambda: panels((84, 86, 90), (60, 62, 66, 255), 256, 86, 27, amp=5), 3.6, '#ffffff', .6, 0, 0),
    'cob': (cob, 7.2, '#ffffff', .95, 0, 0), 'cobd': (lambda: pave(6, cols=((150, 150, 146), (136, 136, 134)), j=(110, 110, 106)), 3.6, '#ffffff', .95, 0, 0), 'pave': (pave, 4.2, '#ffffff', .95, 0, 0), 'stripe': (stripe, 9, '#ffffff', .9, 0, 0), 'stripe2': (lambda: stripe((186, 184, 176), (150, 150, 146), k=2, seed=9), 12, '#ffffff', .9, 0, 0), 'redp': (lambda: pave(10, cols=((178, 128, 110), (168, 118, 102), (186, 140, 122)), j=(136, 98, 86)), 3.6, '#ffffff', .95, 0, 0), 'asph': (lambda: noise(256, (98, 98, 100), 6, 9), 6, '#ffffff', .96, 0, 0),
    'turf': (lambda: noise(256, (96, 122, 64), 9, 11, 1), 6, '#ffffff', 1, 0, 0), 'grass': (lambda: noise(256, (96, 116, 62), 12, 6, 1), 9, '#ffffff', 1, 0, 0), 'dry': (lambda: noise(256, (140, 136, 84), 12, 16, 1), 8, '#ffffff', 1, 0, 0), 'hedge': (lambda: noise(256, (84, 104, 50), 17, 28, 1), 4, '#ffffff', 1, 0, 0), 'floor': (lambda: noise(256, (62, 74, 42), 11, 8, 1), 10, '#ffffff', 1, 0, 0), 'sand': (lambda: noise(128, (214, 194, 150), 7, 29), 4, '#ffffff', 1, 0, 0), 'rub': (lambda: noise(128, (110, 158, 186), 5, 30), 4, '#ffffff', .95, 0, 0), 'court': (lambda: noise(128, (72, 88, 72), 4, 12), 4, '#ffffff', .95, 0, 0), 'courtr': (lambda: noise(128, (160, 104, 86), 5, 32), 4, '#ffffff', .95, 0, 0), 'deck': (lambda: seam((158, 104, 82), (116, 74, 58), (176, 122, 98), 32), 1.6, '#ffffff', .9, 0, 0),
    'perf': (perf, 3.6, '#ffffff', .45, .1, 1), 'camo': (camo, 12, '#ffffff', .8, 0, 1), 'mural': (mural, 0, '#ffffff', .9, 0, 1), 'solar': (lambda: seam((40, 54, 92), (150, 158, 176), (60, 76, 120), 64), 2.4, '#ffffff', .25, .3, 0),
    'slat': (slat, 0, '#ffffff', .8, 0, 1, 'MASK'), 'iron': (iron, 0, '#ffffff', .6, .2, 1, 'MASK'), 'net': (netf, 0, '#ffffff', .8, 0, 1, 'MASK'),
    'gls': (None, 1, '#9cc4cc', .06, .2, 1, .34), 'glsd': (None, 1, '#26353a', .08, .3, 0), 'paint': (None, 1, '#ffffff', .75, 0, 1), 'metal': (None, 1, '#aeb6c0', .4, .5, 1), 'leaf': (None, 1, '#ffffff', 1, 0, 0), 'lamp': (None, 1, '#fff2cf', .4, 0, 1), 'water': (None, 1, '#5d8288', .05, .3, 0)}
MATK = lambda m: MAT[m][1]
hexc = lambda h: [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]; lin = lambda c: [v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c]
_t = (1 + 5 ** .5) / 2; _l = (1 + _t * _t); _ICO = [((x * _t + y) / _l, (y * _t - x) / _l, z / _l ** .5) for x, y, z in ((-1, _t, 0), (1, _t, 0), (-1, -_t, 0), (1, -_t, 0), (0, -1, _t), (0, 1, _t), (0, -1, -_t), (0, 1, -_t), (_t, 0, -1), (_t, 0, 1), (-_t, 0, -1), (-_t, 0, 1))]
_FACE = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
class Mesh:
    def __init__(s): s.D = {}
    def tri(s, m, P, uv=None, col=None, N=None):        # P: (n*3, 3)
        P = np.asarray(P, float).reshape(-1, 3); n = len(P); k = MAT[m][1]
        if N is None: t = P.reshape(-1, 3, 3); f = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]); f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9); N = np.repeat(f, 3, 0)
        if uv is None:                                  # 면이 보는 쪽에 따라 세 방향 투영
            a = np.abs(N); k = k or 1; h = np.hypot(N[:, 0], N[:, 2]); tx = np.where(h[:, None] > 1e-6, np.stack([-N[:, 2], N[:, 0]], 1) / np.maximum(h, 1e-6)[:, None], (1, 0)); up = a[:, 1] > .6
            uv = np.where(up[:, None], P[:, [0, 2]], np.stack([(P[:, [0, 2]] * tx).sum(1), -P[:, 1]], 1)) / k
        c = np.broadcast_to(lin(hexc(col)) if isinstance(col, str) else (1, 1, 1) if col is None else col, (n, 3)); s.D.setdefault(m, []).append((P, N, np.asarray(uv, float), c))
    def quad(s, m, a, b, c, d, uv=None, col=None): s.tri(m, [a, b, c, a, c, d], uv=None if uv is None else [uv[i] for i in (0, 1, 2, 0, 2, 3)], col=col)
    def box(s, m, c, u, hx, hz, y0, y1, col=None, y1b=None):      # 가운데 c(x,z), 앞쪽 방향 u, 반폭 hx(u쪽)·hz(옆)
        u = np.array(u, float) / np.hypot(*u); v = np.array((-u[1], u[0])); q = [np.array(c) + u * a * hx + v * b * hz for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; y1b = y1 if y1b is None else y1b; t = [y1, y1b, y1b, y1]; V = lambda i, y: (q[i][0], y, q[i][1])
        for i in range(4): j = (i + 1) % 4; s.quad(m, V(j, y0), V(i, y0), V(i, t[i]), V(j, t[j]), col=col)
        s.quad(m, V(3, t[3]), V(2, t[2]), V(1, t[1]), V(0, t[0]), col=col); s.quad(m, V(0, y0), V(1, y0), V(2, y0), V(3, y0), col=col)
    def bar(s, m, a, b, r, col=None, n=5):
        a, b = np.array(a, float), np.array(b, float); w = b - a; w /= np.linalg.norm(w); u = np.cross(w, (0, 1, 0) if abs(w[1]) < .9 else (1, 0, 0)); u /= np.linalg.norm(u); v = np.cross(w, u); q = [u * np.cos(t) * r + v * np.sin(t) * r for t in np.linspace(0, 2 * np.pi, n + 1)]
        for i in range(n): s.quad(m, a + q[i], a + q[i + 1], b + q[i + 1], b + q[i], col=col)
    def blob(s, c, r, col, seed=0, squash=.8, m='leaf', nu=7, nv=4):
        R = np.random.RandomState(seed); V = []
        for j in range(nv + 1):
            t = np.pi * j / nv; V.append([np.array(c) + r * (1 + .16 * R.rand()) * np.array((np.sin(t) * np.cos(p), np.cos(t) * squash, np.sin(t) * np.sin(p))) for p in np.linspace(0, 2 * np.pi, nu, endpoint=False)])
        L = np.array(lin(hexc(col)))
        for j in range(nv):
            for i in range(nu):
                a, b, d, e = V[j][i], V[j][(i + 1) % nu], V[j + 1][(i + 1) % nu], V[j + 1][i]; T = [a, b, d, a, d, e]; N = np.array([(p - c) / np.linalg.norm(p - c) for p in T]); s.tri(m, T, col=np.array([L * (.62 + .5 * (n[1] * .5 + .5)) for n in N]), N=N, uv=np.zeros((6, 2)))
    def ico(s, c, r, col, seed=0, squash=.84, m='leaf'):    # 나무 규칙: 잎 덩어리는 20면체
        R = np.random.RandomState(seed); tw = R.rand() * 6.28; ct, st = np.cos(tw), np.sin(tw); V = np.array([(x * ct - z * st, y, x * st + z * ct) for x, y, z in _ICO]); P = np.array(c) + V * (r, r * squash, r); L = np.array(lin(hexc(col))); I = np.array(_FACE).ravel(); s.tri(m, P[I], N=V[I], uv=np.zeros((60, 2)), col=L * (.66 + .5 * (V[I][:, 1:2] * .5 + .5)))
    def cone5(s, c, r, h, col, seed=0, m='leaf'):           # 소나무 원뿔: 옆 5면 + 밑면
        th = np.linspace(0, 2 * np.pi, 6) + seed * 1.7; L = np.array(lin(hexc(col))); c = np.array(c, float); q = [c + (r * np.cos(t), 0, r * np.sin(t)) for t in th]
        for a, b in zip(q, q[1:]): s.tri(m, [c + (0, h, 0), b, a], uv=np.zeros((3, 2)), col=np.array([L * 1.15, L * .8, L * .8])); s.tri(m, [c, a, b], uv=np.zeros((3, 2)), col=L * .45)
    def write(s, path):
        B = bytearray(); bv, ac, im, tx, ms, pr = [], [], [], [], [], []
        def view(b, tgt=None): 
            while len(B) % 4: B.append(0)
            bv.append(dict(buffer=0, byteOffset=len(B), byteLength=len(b), **({'target': tgt} if tgt else {}))); B.extend(b); return len(bv) - 1
        def acc(a, t, ct, mm=False): a = np.ascontiguousarray(a); ac.append(dict(bufferView=view(a.tobytes(), 34963 if t == 'SCALAR' else 34962), componentType=ct, count=len(a), type=t, **(dict(min=a.min(0).tolist(), max=a.max(0).tolist()) if mm else {}))); return len(ac) - 1
        n = 0
        for m, L in s.D.items():
            P, N, U, C = (np.concatenate([l[i] for l in L]) for i in range(4)); K = np.round(np.hstack([P * 400, N * 50, U * 400, C * 100])).astype(np.int64); _, ix, inv = np.unique(K, axis=0, return_index=True, return_inverse=True); n += len(P) // 3
            t = MAT[m]; q = dict(name=m, pbrMetallicRoughness=dict(baseColorFactor=lin(hexc(t[2])) + [t[6] if len(t) > 6 and not isinstance(t[6], str) else 1], roughnessFactor=t[3], metallicFactor=t[4]), doubleSided=bool(t[5]))
            if len(t) > 6: q['alphaMode'] = t[6] if isinstance(t[6], str) else 'BLEND'
            if len(t) > 6 and t[6] == 'MASK': q['alphaCutoff'] = .35
            if t[0]: im.append(dict(bufferView=view(png(img(m))), mimeType='image/png', name=m)); tx.append(dict(source=len(im) - 1, sampler=0)); q['pbrMetallicRoughness']['baseColorTexture'] = dict(index=len(tx) - 1)
            if m.startswith('s_') and t[0]: q.update(emissiveTexture=dict(index=len(tx) - 1), emissiveFactor=[.3] * 3)
            ms.append(q); at = dict(POSITION=acc(P[ix].astype('<f4'), 'VEC3', 5126, True), NORMAL=acc(N[ix].astype('<f4'), 'VEC3', 5126)); 
            if t[0]: at['TEXCOORD_0'] = acc(U[ix].astype('<f4'), 'VEC2', 5126)
            if np.ptp(C, axis=0).max() > 0 or C.min() < .999: at['COLOR_0'] = acc(C[ix].astype('<f4'), 'VEC3', 5126)
            pr.append(dict(name=m, primitives=[dict(attributes=at, indices=acc(inv.ravel().astype('<u4'), 'SCALAR', 5125), material=len(ms) - 1)]))
        J = dict(asset=dict(version='2.0', generator='make_thehill'), scene=0, scenes=[dict(nodes=list(range(len(pr))))], nodes=[dict(mesh=i, name=p['name']) for i, p in enumerate(pr)], meshes=pr, materials=ms, textures=tx, images=im, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=10497, wrapT=10497)], bufferViews=bv, accessors=ac, buffers=[dict(byteLength=len(B))]); [J.pop(k) for k in ('textures', 'images') if not J[k]]
        j = json.dumps(J, separators=(',', ':'), ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4)
        while len(B) % 4: B.append(0)
        open(path, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B)); print(path, '삼각형', n, round((len(j) + len(B)) / 1e6, 2), 'MB')
